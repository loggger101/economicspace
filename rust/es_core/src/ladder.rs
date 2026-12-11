//! Opt-in Rust port of the programme / fleet ladder inside
//! `modules/calc.py::_evaluate_combo_at_ratio` (prototype).
//!
//! The ladder prices every rung `full=False` and keeps the best key; Python
//! then re-prices the WINNER in full (`best_priced[0] is None`), so the only
//! thing this has to reproduce is the CHOICE: `(best_n, best_f, best_w,
//! priced_count)`.  Every number in the output row is still Python's.
//!
//! calc 1.49.1: the choice comes back with the winning rung's `total_cost`
//! and `g`, the two floats the ladder compared it on, so calc's key-only
//! search (`_cand_key`) needs no Python re-price of a rung this ladder already
//! priced (and verify.py check 8 does not count that rung twice).
//!
//! Choosing identically needs each rung's `total_cost` and `g` bit-exact,
//! because `_objective_key` tuples are compared with a strict `>`.  So:
//!   * `_mission_cost_tail(totals_only=True)` is ported line for line;
//!   * the memoised helpers are called back (`calendar`, `learning`,
//!     `mining_rel`, `refine`), each at most once per key per call;
//!   * a rung whose market answer is not trivial (elasticity, or a capacity
//!     ceiling that binds and is not pruned) is priced by calling Python's own
//!     `_price_programme(n, f, w, full=False)`, and Rust's `total_cost` is
//!     checked against the one it returns, bit for bit;
//!   * the capacity "does anything bind" test, the incumbent rung bound and
//!     the key comparison run here.
//! `cap_by_programme`'s memo semantics are kept: a rung priced twice skips the
//! bound the second time, exactly as Python's cached entry does.
//!
//! calc 1.49.2 (M1 of RATIO_SEARCH.md): a capped rung on a hold that is not
//! engineered (the default, `price_engineered_hold`) is sold HERE, by
//! spacevalue's own `capped_sale_value` over the same `sale_terms`, instead of
//! calling Python's `_price_programme` back.  An engineered hold, an
//! elasticity market, a NaN price, a non-exact input or a NaN answer still
//! calls back.  Every native sale's value goes to `sale_hook` (verify.py
//! check 8 audits every capped sale against the rung ceiling).
//!
//! Anything uncertain returns FALLBACK and the Python ladder runs: a non-exact
//! type, a zero divisor, a NaN key (tuple comparison of NaN depends on object
//! identity in CPython), a self-check mismatch, a Python local that would be
//! unbound.

use crate::helpers;
use crate::{py_div, py_max, py_min};
use spacevalue_cargo_core as core;
use pyo3::exceptions::PyTypeError;
use pyo3::prelude::*;
use pyo3::types::{PyBool, PyDict, PyFloat, PyInt, PyList, PyString, PyTuple};
use std::collections::HashMap;
use std::hash::{BuildHasherDefault, Hasher};

/// The ladder's maps are keyed by small integers and float bit patterns, and
/// no code iterates them, so the default SipHash (a defence against hostile
/// keys, about a tenth of a native search in a profile) is replaced by the
/// multiply-rotate hash rustc uses.  A hash decides where a key lives, never
/// what it maps to: no number can move.
#[derive(Default, Clone, Copy)]
pub(crate) struct Fx(u64);

impl Fx {
    #[inline(always)]
    fn add(&mut self, w: u64) {
        self.0 = (self.0.rotate_left(5) ^ w).wrapping_mul(0x51_7c_c1_b7_27_22_0a_95);
    }
}

impl Hasher for Fx {
    #[inline(always)]
    fn finish(&self) -> u64 {
        self.0
    }
    fn write(&mut self, bytes: &[u8]) {
        for chunk in bytes.chunks(8) {
            let mut b = [0u8; 8];
            b[..chunk.len()].copy_from_slice(chunk);
            self.add(u64::from_le_bytes(b));
        }
    }
    #[inline(always)]
    fn write_u64(&mut self, i: u64) {
        self.add(i);
    }
    #[inline(always)]
    fn write_i64(&mut self, i: i64) {
        self.add(i as u64);
    }
    #[inline(always)]
    fn write_usize(&mut self, i: usize) {
        self.add(i as u64);
    }
}

pub(crate) type FxMap<K, V> = HashMap<K, V, BuildHasherDefault<Fx>>;

/// M8: the native key's maps, kept between calls and cleared rather than
/// built and grown from empty each time. A cleared map answers every lookup
/// as a new one does, and nothing here iterates these maps, so no answer
/// can move. At most four sets are kept; each holds the capacity of the
/// largest ladder it has served.
#[derive(Default)]
struct Scratch {
    cal: FxMap<i64, (f64, f64)>,
    lc: FxMap<i64, f64>,
    pm: FxMap<(i64, i64), f64>,
    caps: FxMap<(i64, i64), Cap>,
}

thread_local! {
    static SCRATCH: std::cell::RefCell<Vec<Scratch>> = const { std::cell::RefCell::new(Vec::new()) };
}

fn scratch_take() -> Scratch {
    match SCRATCH.with(|v| v.borrow_mut().pop()) {
        Some(mut s) => {
            s.cal.clear();
            s.lc.clear();
            s.pm.clear();
            s.caps.clear();
            s
        }
        None => Scratch::default(),
    }
}

fn scratch_put(s: Scratch) {
    SCRATCH.with(|v| {
        let mut v = v.borrow_mut();
        if v.len() < 4 {
            v.push(s);
        }
    });
}
use std::sync::atomic::{AtomicU64, Ordering::Relaxed};
use std::sync::Mutex;

/// The ladder's helpers, remembered ACROSS calls (one `run` is one ladder).
///
/// `_learning_curve_cached(n, rate)`, `_calendar_multipliers_cached(m,
/// cadence, wacc)` and `_mining_reliability_cached(n, p_first, alpha,
/// p_mature, f)` are pure functions of their arguments (none reads the
/// config), so the float Python returned for a key IS the answer for that
/// key, and remembering it is bit-identical by construction.  Before this,
/// the memo lived for one `run`, and every ladder asked Python again for
/// every rung: about a tenth of beneficiated search, measured.
///
/// Keys hold the float arguments as BIT PATTERNS, which equals Python's
/// `lru_cache` key equality only for non-zero, non-NaN floats (0.0 == -0.0
/// and NaN != NaN in Python), so any other argument skips this memo and the
/// callback answers as before.  An int argument skips it too (`1 == 1.0`
/// shares a cache slot in Python).  Bounded: a full map is cleared, which only
/// evicts.
#[derive(Default)]
struct SharedMemo {
    lc: FxMap<(i64, u64), f64>,
    cal: FxMap<(i64, u64, u64), (f64, f64)>,
    pm: FxMap<(i64, i64, u64, u64, u64, u64), f64>,
    hits: u64,
}

const SHARED_MEMO_MAX: usize = 1 << 16;

/// The bits of `v` when it may key the shared memo, else None.
fn memo_bits(v: &Bound<'_, PyAny>) -> Option<u64> {
    let f = v.downcast_exact::<PyFloat>().ok()?.value();
    if f == 0.0 || f.is_nan() {
        return None;
    }
    Some(f.to_bits())
}

/// The plant for native capped sales: one ulp in every value (gate only).
#[inline(always)]
fn planted_capped(v: f64) -> f64 {
    #[cfg(feature = "planted_capped_defect")]
    {
        return f64::from_bits(v.to_bits() ^ 1);
    }
    #[allow(unreachable_code)]
    v
}

#[inline(always)]
fn planted_hit(v: f64) -> f64 {
    #[cfg(feature = "planted_memo_defect")]
    {
        return f64::from_bits(v.to_bits() ^ 1);
    }
    #[allow(unreachable_code)]
    v
}

/// What a DONE answer carries, in order.  calc.py reads by the same tuple and
/// checks it at import (`_ES_LADDER_ANSWER`), as it checks the loop's
/// `STATE_NAMES`: a build whose answer differs was built from another calc.py.
pub const ANSWER_NAMES: [&str; 7] = [
    "best_n", "best_f", "best_w", "priced_count", "total_cost", "g", "native_sale",
];

pub const KIND_FALLBACK: u8 = 0;
pub const KIND_DONE: u8 = 2;

const PROLOGUE_LEN: usize = 43;


fn exact_f(v: &Bound<'_, PyAny>) -> Option<f64> {
    v.downcast_exact::<PyFloat>().ok().map(|f| f.value())
}
fn exact_b(v: &Bound<'_, PyAny>) -> Option<bool> {
    v.downcast_exact::<PyBool>().ok().map(|b| b.is_true())
}
/// An exact Python int (not bool) that fits comfortably: counts here are
/// rungs, fleets and trips, never near 2**53.
fn exact_i(v: &Bound<'_, PyAny>) -> Option<i64> {
    let n: i64 = v.downcast_exact::<PyInt>().ok()?.extract().ok()?;
    if n.abs() < (1 << 40) { Some(n) } else { None }
}

/// The fields of `_mission_cost_prologue`'s tuple that the totals read.
pub(crate) struct Pro {
    launch_cost: f64,
    outbound_prop_cost: f64,
    return_prop_cost: f64,
    return_prop_is_ongoing: bool,
    mining_rig_cost_total: f64,
    rig_trips: Option<(i64, i64, Option<i64>)>,
    life_yr: f64,
    salvage: f64,
    capsule_base: f64,
    power_base: f64,
    ep_base: f64,
    ep_kw: f64,
    tank_base: f64,
    tank_mass: f64,
    tps_base: f64,
    tps_mass: f64,
    licensing_cost: f64,
    liability_cost: f64,
    launch_ins_pct: f64,
    nre_base: f64,
    autonomy_nre_total: f64,
    cont: f64,
    mult_upfront: f64,
    mult_ongoing: f64,
    mult_end: f64,
    ongoing_with_cont: f64,
    end_with_cont: f64,
    cadence: f64,
    stay_yr: f64,
    calendar_on: bool,
    rig_ages_waiting: bool,
    repeat_saved: Option<(f64, f64, f64)>,
    /// slots 10 (the learning-curve rate) and 31 (the WACC), the native
    /// helpers' arguments; None when not exactly a float
    lc_rate: Option<f64>,
    wacc: Option<f64>,
}

fn read_pro(t: &Bound<'_, PyTuple>) -> PyResult<Option<Pro>> {
    if t.len() != PROLOGUE_LEN {
        return Err(PyTypeError::new_err(format!(
            "ProgrammeLadder: prologue has {} fields, es_core reads {}; rebuild es_core",
            t.len(), PROLOGUE_LEN)));
    }
    let g = |i: usize| t.get_item(i);
    macro_rules! f { ($i:expr) => { match exact_f(&g($i)?) { Some(v) => v, None => return Ok(None) } } }
    macro_rules! b { ($i:expr) => { match exact_b(&g($i)?) { Some(v) => v, None => return Ok(None) } } }
    let rt = g(7)?;
    let rig_trips = if rt.is_none() {
        None
    } else {
        let Ok(tt) = rt.downcast_exact::<PyTuple>() else { return Ok(None) };
        if tt.len() != 3 { return Ok(None); }
        let (Some(a), Some(b2)) = (exact_i(&tt.get_item(0)?), exact_i(&tt.get_item(1)?)) else { return Ok(None) };
        let c = tt.get_item(2)?;
        let cap = if c.is_none() { None } else { match exact_i(&c) { Some(v) => Some(v), None => return Ok(None) } };
        Some((a, b2, cap))
    };
    let rs = g(42)?;
    let repeat_saved = if rs.is_none() {
        None
    } else {
        let Ok(tt) = rs.downcast_exact::<PyTuple>() else { return Ok(None) };
        if tt.len() != 3 { return Ok(None); }
        match (exact_f(&tt.get_item(0)?), exact_f(&tt.get_item(1)?), exact_f(&tt.get_item(2)?)) {
            (Some(a), Some(b2), Some(c)) => Some((a, b2, c)),
            _ => return Ok(None),
        }
    };
    // Field order is `_mission_cost_prologue`'s return, which the tail unpacks.
    Ok(Some(Pro {
        launch_cost: f!(0),
        outbound_prop_cost: f!(3),
        return_prop_cost: f!(4),
        return_prop_is_ongoing: b!(5),
        mining_rig_cost_total: f!(6),
        rig_trips,
        life_yr: f!(8),
        salvage: f!(9),
        capsule_base: f!(11),
        power_base: f!(12),
        ep_base: f!(13),
        ep_kw: f!(14),
        tank_base: f!(15),
        tank_mass: f!(16),
        tps_base: f!(17),
        tps_mass: f!(18),
        licensing_cost: f!(21),
        liability_cost: f!(22),
        launch_ins_pct: f!(23),
        nre_base: f!(24),
        autonomy_nre_total: f!(25),
        cont: f!(26),
        mult_upfront: f!(28),
        mult_ongoing: f!(29),
        mult_end: f!(30),
        ongoing_with_cont: f!(33),
        end_with_cont: f!(35),
        cadence: f!(36),
        stay_yr: f!(37),
        calendar_on: b!(39),
        rig_ages_waiting: b!(41),
        repeat_saved,
        lc_rate: exact_f(&g(10)?),
        wacc: exact_f(&g(31)?),
    }))
}

/// Callbacks into calc.py's memoised helpers, each asked once per key here.
struct Cbs<'a, 'py> {
    /// None (M3e's native key): nothing to call back, so an answer only
    /// Python could give refuses the ladder instead
    calendar: Option<&'a Bound<'py, PyAny>>,
    learning: Option<&'a Bound<'py, PyAny>>,
    mining_rel: Option<&'a Bound<'py, PyAny>>,
    price: Option<&'a Bound<'py, PyAny>>,
    cal_memo: FxMap<i64, (f64, f64)>,
    lc_memo: FxMap<i64, f64>,
    pm_memo: FxMap<(i64, i64), f64>,
    /// The cross-call memo, when it could be taken, and this ladder's keys
    /// into it: (rate), (cadence, wacc), (p_first, alpha, p_mature).
    shared: Option<std::sync::MutexGuard<'a, SharedMemo>>,
    lc_key: Option<u64>,
    cal_key: Option<(u64, u64)>,
    pm_key: Option<(u64, u64, u64)>,
    /// M3e: the helpers' own arguments (exact floats), so a memo miss is
    /// answered natively by `helpers.rs` instead of calling Python back; None
    /// (absent or not exact), a native refusal or a NaN answer calls back.
    /// `audit` calls back as well and holds the two answers to the same bits.
    lc_rate: Option<f64>,
    cal_args: Option<(f64, f64)>,
    pm_args: Option<(f64, f64, f64)>,
    fleet_ladder: Option<Vec<i64>>,
    audit: bool,
    /// [answered natively, answered by Python, native/Python mismatches,
    ///  native answers held to Python's and found equal (audit)]
    helper_stats: [u64; 4],
    /// `rung_hook` given: the total of every rung this ladder priced WITHOUT
    /// calling Python's `_price_programme` (whose own `_mission_cost_tail`
    /// verify.py check 8 already sees), in pricing order.  Handed to the hook
    /// only when the ladder succeeds; a fallback reruns every rung in Python.
    rungs: Option<Vec<f64>>,
    /// `sale_hook` given: the value of every capped sale this ladder made
    /// itself (before reliability), in pricing order, for check 8's audit of
    /// capped sales; Python's own sales reach check 8 through its wrappers.
    sales: Option<Vec<f64>>,
}

impl Cbs<'_, '_> {
    /// A rung total nothing in Python computed: remember it for the hook.
    #[inline(always)]
    fn rust_only(&mut self, total: f64) {
        #[cfg(feature = "planted_hook_defect")]
        {
            // the plant: about half the Rust-only rungs never reach check 8
            if total.to_bits() & 1 == 1 {
                return;
            }
        }
        if let Some(v) = self.rungs.as_mut() {
            v.push(total);
        }
    }
}

type Step<T> = PyResult<Option<T>>;

impl<'a, 'py> Cbs<'a, 'py> {
    fn calendar(&mut self, m: i64) -> Step<(f64, f64)> {
        if let Some(v) = self.cal_memo.get(&m) {
            return Ok(Some(*v));
        }
        let skey = self.cal_key.map(|(c, w)| (m, c, w));
        if let (Some(k), Some(sh)) = (skey, self.shared.as_mut()) {
            if let Some(&(a, b)) = sh.cal.get(&k) {
                sh.hits += 1;
                let v = (planted_hit(a), b);
                self.cal_memo.insert(m, v);
                return Ok(Some(v));
            }
        }
        let nat = self.cal_args.and_then(|(c, w)| helpers::calendar_multipliers(m, c, w))
            .filter(|(a, b)| !a.is_nan() && !b.is_nan());
        let (a, b) = match nat {
            Some(v) if !self.audit => {
                self.helper_stats[0] += 1;
                v
            }
            _ => {
                let Some(cf) = self.calendar else { return Ok(None) };
                let r = cf.call1((m,))?;
                let Ok(t) = r.downcast_exact::<PyTuple>() else { return Ok(None) };
                if t.len() != 2 { return Ok(None); }
                let (Some(a), Some(b)) = (exact_f(&t.get_item(0)?), exact_f(&t.get_item(1)?)) else { return Ok(None) };
                if let Some((na, nb)) = nat {
                    if na.to_bits() != a.to_bits() || nb.to_bits() != b.to_bits() {
                        self.helper_stats[2] += 1;
                        return Ok(None);
                    }
                    self.helper_stats[3] += 1;
                }
                self.helper_stats[1] += 1;
                (a, b)
            }
        };
        self.cal_memo.insert(m, (a, b));
        if let (Some(k), Some(sh)) = (skey, self.shared.as_mut()) {
            if sh.cal.len() >= SHARED_MEMO_MAX { sh.cal.clear(); }
            sh.cal.insert(k, (a, b));
        }
        Ok(Some((a, b)))
    }
    fn learning(&mut self, n: i64) -> Step<f64> {
        if let Some(v) = self.lc_memo.get(&n) {
            return Ok(Some(*v));
        }
        let skey = self.lc_key.map(|r| (n, r));
        if let (Some(k), Some(sh)) = (skey, self.shared.as_mut()) {
            if let Some(&v) = sh.lc.get(&k) {
                sh.hits += 1;
                let v = planted_hit(v);
                self.lc_memo.insert(n, v);
                return Ok(Some(v));
            }
        }
        let nat = self.lc_rate.and_then(|r| helpers::learning_curve_factor(n, r)).filter(|v| !v.is_nan());
        let v = match nat {
            Some(v) if !self.audit => {
                self.helper_stats[0] += 1;
                v
            }
            _ => {
                let Some(cf) = self.learning else { return Ok(None) };
                let Some(v) = exact_f(&cf.call1((n,))?) else { return Ok(None) };
                if nat.is_some_and(|nv| nv.to_bits() != v.to_bits()) {
                    self.helper_stats[2] += 1;
                    return Ok(None);
                }
                if nat.is_some() { self.helper_stats[3] += 1; }
                self.helper_stats[1] += 1;
                v
            }
        };
        self.lc_memo.insert(n, v);
        if let (Some(k), Some(sh)) = (skey, self.shared.as_mut()) {
            if sh.lc.len() >= SHARED_MEMO_MAX { sh.lc.clear(); }
            sh.lc.insert(k, v);
        }
        Ok(Some(v))
    }
    fn mining_rel(&mut self, n: i64, f: i64) -> Step<f64> {
        if let Some(v) = self.pm_memo.get(&(n, f)) {
            return Ok(Some(*v));
        }
        let skey = self.pm_key.map(|(a, b, c)| (n, f, a, b, c, 0u64));
        if let (Some(k), Some(sh)) = (skey, self.shared.as_mut()) {
            if let Some(&v) = sh.pm.get(&k) {
                sh.hits += 1;
                let v = planted_hit(v);
                self.pm_memo.insert((n, f), v);
                return Ok(Some(v));
            }
        }
        let nat = self.pm_args.and_then(|(pf, a, pm)| helpers::mining_success_probability(n, pf, a, pm, f))
            .filter(|v| !v.is_nan());
        let v = match nat {
            Some(v) if !self.audit => {
                self.helper_stats[0] += 1;
                v
            }
            _ => {
                let Some(cf) = self.mining_rel else { return Ok(None) };
                let Some(v) = exact_f(&cf.call1((n, f))?) else { return Ok(None) };
                if nat.is_some_and(|nv| nv.to_bits() != v.to_bits()) {
                    self.helper_stats[2] += 1;
                    return Ok(None);
                }
                if nat.is_some() { self.helper_stats[3] += 1; }
                self.helper_stats[1] += 1;
                v
            }
        };
        self.pm_memo.insert((n, f), v);
        if let (Some(k), Some(sh)) = (skey, self.shared.as_mut()) {
            if sh.pm.len() >= SHARED_MEMO_MAX { sh.pm.clear(); }
            sh.pm.insert(k, v);
        }
        Ok(Some(v))
    }
    /// Python's `_price_programme(n, f, w, full=False)` -> (total_cost, g).
    fn price(&self, n: i64, f: i64, w: Option<i64>) -> Step<(f64, f64)> {
        let Some(cf) = self.price else { return Ok(None) };
        let r = cf.call1((n, f, w))?;
        let Ok(t) = r.downcast_exact::<PyTuple>() else { return Ok(None) };
        if t.len() < 3 || !t.get_item(0)?.is_none() { return Ok(None); }
        let (Some(tc), Some(g)) = (exact_f(&t.get_item(1)?), exact_f(&t.get_item(2)?)) else { return Ok(None) };
        Ok(Some((tc, g)))
    }
}

macro_rules! tryo {
    ($e:expr) => { match $e { Some(v) => v, None => return Ok(None) } };
}
macro_rules! tryc {
    ($e:expr) => { match $e? { Some(v) => v, None => return Ok(None) } };
}

fn rig_age(campaigns: i64, stay: f64, cadence: f64, ages_waiting: bool) -> f64 {
    if ages_waiting {
        stay + (campaigns - 1) as f64 * cadence
    } else {
        campaigns as f64 * stay
    }
}

/// `_mission_cost_tail(pro, n, per_ship, totals_only=True, fleet_ships=f)`.
fn tail_total(p: &Pro, n_in: i64, per_ship: Option<i64>, fleet: i64, cb: &mut Cbs) -> Step<f64> {
    let n = n_in.max(1);
    let mut rig_terminal_value = 0.0f64;
    let mut msr = n;
    let mut short_rigs: i64 = 0;
    let mut short_rig_value: Option<f64> = None;
    if let Some((trips, _cal_cap, trip_cap)) = p.rig_trips {
        msr = match per_ship {
            None => n.min(trips),
            Some(w) => w.min(trips).max(1),
        };
        if p.calendar_on {
            short_rigs = fleet * msr - n;
            if !(0 < short_rigs && short_rigs < fleet) {
                short_rigs = 0;
            }
        }
        if n > 1 {
            let mut life_used = tryo!(py_div(rig_age(msr, p.stay_yr, p.cadence, p.rig_ages_waiting), p.life_yr));
            let duty = if p.rig_ages_waiting { trip_cap } else { Some(trips) };
            if trip_cap.is_some() {
                let d = tryo!(duty);
                life_used = py_max(life_used, tryo!(py_div(msr as f64, d as f64)));
            }
            life_used = py_min(1.0, life_used);
            rig_terminal_value = p.mining_rig_cost_total * (1.0 - life_used) * p.salvage;
            if short_rigs != 0 {
                let mut su = tryo!(py_div(rig_age(msr - 1, p.stay_yr, p.cadence, p.rig_ages_waiting), p.life_yr));
                if trip_cap.is_some() {
                    let d = tryo!(duty);
                    su = py_max(su, tryo!(py_div((msr - 1) as f64, d as f64)));
                }
                su = py_min(1.0, su);
                short_rig_value = Some(p.mining_rig_cost_total * (1.0 - su) * p.salvage);
            }
        }
    }
    // the cache-miss branch (the cache only memoises it)
    let div = msr.max(1) as f64;
    let mut mining_rig_cost = (p.mining_rig_cost_total - rig_terminal_value) / div;
    let mut rig_gross_share = p.mining_rig_cost_total / div;
    let mut rig_credit_share = rig_terminal_value / div;
    let (mut cal_cost, mut cal_credit) = (1.0f64, 1.0f64);
    if p.calendar_on && msr > 1 {
        (cal_cost, cal_credit) = tryc!(cb.calendar(msr));
    }
    if short_rigs != 0 {
        // Python reads `short_rig_value`, unbound unless n > 1: never guess.
        let srv = tryo!(short_rig_value);
        let full_rigs = fleet - short_rigs;
        let credits_full = full_rigs as f64 * rig_terminal_value;
        let credits_short = short_rigs as f64 * srv;
        let credits = credits_full + credits_short;
        rig_gross_share = fleet as f64 * p.mining_rig_cost_total / n as f64;
        rig_credit_share = credits / n as f64;
        mining_rig_cost = rig_gross_share - rig_credit_share;
        let _rtv = credits / fleet as f64;
        if cal_cost != 1.0 || cal_credit != 1.0 {
            let (cost_full, credit_full) = (cal_cost, cal_credit);
            let (cost_short, credit_short) = tryc!(cb.calendar(msr - 1));
            cal_cost = ((full_rigs * msr) as f64 * cost_full
                        + (short_rigs * (msr - 1)) as f64 * cost_short)
                / n as f64;
            if credits > 0.0 {
                cal_credit = tryo!(py_div(
                    cal_cost * (tryo!(py_div(credits_full * credit_full, cost_full))
                                + tryo!(py_div(credits_short * credit_short, cost_short))),
                    credits));
            }
        }
    }
    let (mut launch_cost, mut outbound_prop_cost, mut tank_base) =
        (p.launch_cost, p.outbound_prop_cost, p.tank_base);
    if let Some((r0, r1, r2)) = p.repeat_saved {
        if n > 1 {
            let first_flights = fleet;   // fleet_ships is always passed by the ladder
            let repeat_share = 1.0 - first_flights as f64 / n as f64;
            launch_cost -= repeat_share * r0;
            outbound_prop_cost -= repeat_share * r1;
            tank_base -= repeat_share * r2;
        }
    }
    let lc = tryc!(cb.learning(n));
    let capsule_cost = p.capsule_base * lc;
    let power_system_cost = p.power_base * lc;
    let ep_system_cost = if p.ep_kw > 0.0 { p.ep_base * lc } else { 0.0 };
    let tank_cost = if p.tank_mass > 0.0 { tank_base * lc } else { 0.0 };
    let hardware_cost = mining_rig_cost + capsule_cost + power_system_cost
        + ep_system_cost + tank_cost;
    let heat_shield_cost = if p.tps_mass > 0.0 { p.tps_base * lc } else { 0.0 };
    let book = p.mining_rig_cost_total + capsule_cost + power_system_cost
        + ep_system_cost + tank_cost + heat_shield_cost;
    let launch_insurance_cost = p.launch_ins_pct * (launch_cost + book);
    let nre_cost = p.nre_base / n as f64;
    let autonomy_nre_cost = p.autonomy_nre_total / n as f64;
    let upfront_lines = launch_cost + outbound_prop_cost + hardware_cost + heat_shield_cost
        + p.licensing_cost + p.liability_cost + launch_insurance_cost
        + nre_cost + autonomy_nre_cost
        + (if p.return_prop_is_ongoing { 0.0 } else { p.return_prop_cost });
    let mut upfront_with_cont = upfront_lines * p.cont;
    let mut end_with_cont = p.end_with_cont;
    if p.mult_upfront != p.mult_end && rig_credit_share != 0.0 {
        upfront_with_cont += rig_credit_share * p.cont;
        end_with_cont -= rig_credit_share * p.cont;
    }
    let mut total_cost = upfront_with_cont * p.mult_upfront
        + p.ongoing_with_cont * p.mult_ongoing
        + end_with_cont * p.mult_end;
    if cal_cost != 1.0 || cal_credit != 1.0 {
        let programme_upfront = nre_cost + autonomy_nre_cost + rig_gross_share;
        total_cost += (programme_upfront * (cal_cost - 1.0) * p.mult_upfront
                       - rig_credit_share * (cal_credit - 1.0) * p.mult_end)
            * p.cont;
    }
    #[cfg(feature = "planted_ladder_defect")]
    {
        total_cost = f64::from_bits(total_cost.to_bits() ^ 1);
    }
    Ok(Some(total_cost))
}

/// `_objective_key(profit, gross, cost, config, on_profit)`.
#[inline(always)]
fn objective_key(profit: f64, gross: f64, cost: f64, on_profit: bool) -> (f64, f64) {
    if on_profit {
        return (0.0, profit);
    }
    if profit > 0.0 {
        return (1.0, profit);
    }
    if gross <= 0.0 {
        return (-1.0, -cost);
    }
    (0.0, -(cost / gross))
}
/// CPython tuple `>` / `<=` for NaN-free pairs: first unequal element decides.
#[inline(always)]
fn key_gt(a: (f64, f64), b: (f64, f64)) -> bool {
    if a.0 != b.0 { a.0 > b.0 } else { a.1 > b.1 }
}
#[inline(always)]
fn key_le(a: (f64, f64), b: (f64, f64)) -> bool {
    if a.0 != b.0 { a.0 <= b.0 } else { a.1 <= b.1 }
}
fn key_nan(a: (f64, f64)) -> bool {
    a.0.is_nan() || a.1.is_nan()
}

struct In<'a> {
    gross_base: f64,
    rung_gross_ub: f64,
    max_n: f64,
    mission_duration_yr: f64,
    cadence_yr: f64,
    p_launch: f64,
    p_cruise: f64,
    p_first: f64,
    model_reliability: bool,
    model_reliability_growth: bool,
    saturation_applies: bool,
    capacity_applies: bool,
    model_market_wave_clock: bool,
    rung_bound: bool,
    on_profit: bool,
    n_floor: i64,
    /// shadow only: every Rust-priced rung is priced by Python too and
    /// both total_cost and g must match bit for bit
    audit: bool,
    market_pool: Vec<(f64, f64)>,
    programmes: Vec<(i64, i64, Option<i64>)>,
    /// M1: `sale_terms` (kg, price, annual market kg, market key) and the
    /// clamped surplus fraction, when a capped rung may be sold natively:
    /// given, exact, no NaN price, and the hold not engineered.  None: call
    /// back for every capped rung, as before.  M10: borrowed from the
    /// key's input when it has them, owned when read off Python.
    native_sale: Option<(std::borrow::Cow<'a, [(f64, f64, f64, String)]>, f64)>,
}

enum Cap {
    /// "nothing binds": g is `gross_base`, pre-reliability
    Plain,
    /// Python priced it (and holds the entry in its own memo)
    Py,
    /// sold here (M1): `capped_sale_value`'s (value, unsold kg, surplus kg),
    /// the value pre-reliability
    Native(f64, f64, f64),
}

struct Rung {
    total: f64,
    g: f64,
    /// M1: the capped sale this rung was priced with when it was made here
    sale: Option<(f64, f64, f64)>,
}

/// One rung, as `_price_programme(n, f, w, full=False, incumbent)`; `None`
/// is the rung bound's skip.  `Err`/`Ok(None)` at the outer level is fallback.
fn price_rung(
    x: &In, terms: Option<&[core::SaleTerm<'_>]>, p: &Pro, n: i64, fleet: i64, w: Option<i64>,
    incumbent: Option<(f64, f64)>,
    cb: &mut Cbs, caps: &mut FxMap<(i64, i64), Cap>, stats: &mut [u64; 7],
) -> Step<Option<Rung>> {
    let total = tryc!(tail_total(p, n, w, fleet, cb));
    let mut ps = 1.0f64;
    if x.model_reliability {
        let pm = if x.model_reliability_growth { tryc!(cb.mining_rel(n, fleet)) } else { x.p_first };
        ps = py_max(0.0, py_min(1.0, x.p_launch * x.p_cruise * pm));
    }
    if x.saturation_applies {
        stats[2] += 1;
        let (tc, g) = tryc!(cb.price(n, fleet, w));
        if tc.to_bits() != total.to_bits() {
            stats[5] += 1;
            return Ok(None);
        }
        return Ok(Some(Some(Rung { total, g, sale: None })));
    }
    let mut g = x.gross_base;
    let mut native_sale: Option<(f64, f64, f64)> = None;
    if x.capacity_applies {
        match caps.get(&(n, fleet)) {
            Some(Cap::Plain) => {}
            Some(Cap::Native(v, u, sk)) => {
                g = *v;
                native_sale = Some((*v, *u, *sk));
            }
            Some(Cap::Py) => {
                let (tc, gp) = tryc!(cb.price(n, fleet, w));
                if tc.to_bits() != total.to_bits() {
                    stats[5] += 1;
                    return Ok(None);
                }
                return Ok(Some(Some(Rung { total, g: gp, sale: None })));
            }
            None => {
                let window = if x.model_market_wave_clock {
                    let waves = match w {
                        Some(v) if v != 0 => v,
                        _ => (tryo!(py_div(n as f64, fleet as f64))).ceil() as i64,
                    };
                    tryo!(py_div(x.mission_duration_yr + (waves - 1) as f64 * x.cadence_yr, n as f64))
                } else {
                    // spacevalue.cargo._delivery_window_yr
                    let nn = n.max(1);
                    let ff = fleet.max(1);
                    let first = py_max(0.0, x.mission_duration_yr);
                    let steady = py_max(0.0, x.cadence_yr) / ff as f64;
                    (first + (nn - 1) as f64 * steady) / nn as f64
                };
                let binds = x.market_pool.iter().any(|&(kg, mkt)| kg > mkt * window);
                if !binds {
                    caps.insert((n, fleet), Cap::Plain);
                    stats[3] += 1;
                } else {
                    if let Some(inc) = incumbent {
                        let ub = x.rung_gross_ub * ps;
                        let k = objective_key(ub - total, ub, total, x.on_profit);
                        if key_nan(k) {
                            return Ok(None);
                        }
                        if key_le(k, inc) {
                            if x.audit {
                                // the skip rests on Rust's total_cost: check it
                                let (tc, _gp) = tryc!(cb.price(n, fleet, w));
                                if tc.to_bits() != total.to_bits() {
                                    stats[5] += 1;
                                    return Ok(None);
                                }
                            } else {
                                // Python's ladder prices a skipped rung's tail
                                // too, before its bound skips it
                                cb.rust_only(total);
                            }
                            stats[4] += 1;
                            return Ok(Some(None));
                        }
                    }
                    // M1: sold here, as `_capped_sale_value(sale_terms, window,
                    // surplus_frac)` would sell it, when that is the branch
                    // Python takes and every input is exact.
                    let native = match (terms, &x.native_sale) {
                        (Some(t), Some((_, surplus))) => {
                            let (v, u, sk) = core::capped_sale_value(t, window, *surplus);
                            if v.is_nan() || u.is_nan() || sk.is_nan() { None } else { Some((planted_capped(v), u, sk)) }
                        }
                        _ => None,
                    };
                    if let Some((v, u, sk)) = native {
                        stats[6] += 1;
                        if let Some(s) = cb.sales.as_mut() {
                            s.push(v);
                        }
                        caps.insert((n, fleet), Cap::Native(v, u, sk));
                        native_sale = Some((v, u, sk));
                        g = v;
                    } else {
                        stats[2] += 1;
                        let (tc, gp) = tryc!(cb.price(n, fleet, w));
                        if tc.to_bits() != total.to_bits() {
                            stats[5] += 1;
                            return Ok(None);
                        }
                        caps.insert((n, fleet), Cap::Py);
                        return Ok(Some(Some(Rung { total, g: gp, sale: None })));
                    }
                }
            }
        }
    }
    if x.model_reliability {
        g *= ps;
    }
    if x.audit {
        let (tc, gp) = tryc!(cb.price(n, fleet, w));
        if tc.to_bits() != total.to_bits() || gp.to_bits() != g.to_bits() {
            stats[5] += 1;
            return Ok(None);
        }
    } else {
        cb.rust_only(total);
    }
    Ok(Some(Some(Rung { total, g, sale: native_sale })))
}

/// `ProgrammeLadder.run`'s keywords: the required ones, then the optional
/// reliability constants `mining_rel` closes over (absent: no cross-call memo).
const RUN_REQUIRED: [&str; 24] = [
    "prologue", "programmes", "gross_base", "rung_gross_ub", "max_n",
    "mission_duration_yr", "cadence_yr", "p_launch", "p_cruise", "p_first",
    "model_reliability", "model_reliability_growth", "saturation_applies",
    "capacity_applies", "model_market_wave_clock", "rung_bound", "on_profit",
    "n_floor", "market_pool", "calendar", "learning", "mining_rel", "price",
    "refine",
];
const RUN_OPTIONAL: [&str; 8] = ["rel_alpha", "p_mature", "rung_hook",
                                 "sale_terms", "surplus_frac", "engineered", "sale_hook",
                                 "fleet_ladder"];

/// A keyword's slot in `Got` (generated from the two tables above, which stay
/// the authority; `run_input_matches_tables` holds them together).
fn run_input(name: &str) -> Option<usize> {
    Some(match name {
        "prologue" => 0,
        "programmes" => 1,
        "gross_base" => 2,
        "rung_gross_ub" => 3,
        "max_n" => 4,
        "mission_duration_yr" => 5,
        "cadence_yr" => 6,
        "p_launch" => 7,
        "p_cruise" => 8,
        "p_first" => 9,
        "model_reliability" => 10,
        "model_reliability_growth" => 11,
        "saturation_applies" => 12,
        "capacity_applies" => 13,
        "model_market_wave_clock" => 14,
        "rung_bound" => 15,
        "on_profit" => 16,
        "n_floor" => 17,
        "market_pool" => 18,
        "calendar" => 19,
        "learning" => 20,
        "mining_rel" => 21,
        "price" => 22,
        "refine" => 23,
        "rel_alpha" => 24,
        "p_mature" => 25,
        "rung_hook" => 26,
        "sale_terms" => 27,
        "surplus_frac" => 28,
        "engineered" => 29,
        "sale_hook" => 30,
        "fleet_ladder" => 31,
        _ => return None,
    })
}

/// `run`'s keywords by slot, read once per call; indexed by name like the
/// map it replaces (a missing required name has already been refused).
struct Got<'py> {
    v: [Option<Bound<'py, PyAny>>; 32],
}

impl<'py> std::ops::Index<&str> for Got<'py> {
    type Output = Bound<'py, PyAny>;
    fn index(&self, name: &str) -> &Self::Output {
        self.v[run_input(name).expect("a ProgrammeLadder input name")].as_ref()
            .expect("a required ProgrammeLadder input")
    }
}

impl<'py> Got<'py> {
    fn get(&self, name: &str) -> Option<&Bound<'py, PyAny>> {
        self.v[run_input(name)?].as_ref()
    }
}

/// The ladder: programmes[0], programmes[1:], then the refinement pass.
/// Returns (best_n, best_f, best_w, priced_count, best total_cost, best g)
/// or None for fallback.
fn run_ladder(
    x: &In, p: &Pro, cb: &mut Cbs, refine: Option<&Bound<'_, PyAny>>, stats: &mut [u64; 7],
) -> Step<(i64, i64, Option<i64>, i64, f64, f64, Option<(f64, f64, f64)>)> {
    // M8: the caps map comes from the pool and goes back to it on every exit
    let mut sc = scratch_take();
    let mut caps = std::mem::take(&mut sc.caps);
    let out = run_ladder_in(x, p, cb, refine, stats, &mut caps);
    sc.caps = caps;
    scratch_put(sc);
    out
}

fn run_ladder_in(
    x: &In, p: &Pro, cb: &mut Cbs, refine: Option<&Bound<'_, PyAny>>, stats: &mut [u64; 7],
    caps: &mut FxMap<(i64, i64), Cap>,
) -> Step<(i64, i64, Option<i64>, i64, f64, f64, Option<(f64, f64, f64)>)> {
    // borrowed once per ladder from the owned terms in `x`
    let owned_terms: Option<Vec<core::SaleTerm<'_>>> = x.native_sale.as_ref().map(|(t, _)| {
        t.iter().map(|(kg, price, mkt, key)| core::SaleTerm { kg: *kg, price: *price, mkt: *mkt, key: key.as_str() }).collect()
    });
    let terms = owned_terms.as_deref();
    let (mut best_n, mut best_f, mut best_w) = x.programmes[0];
    let first = tryo!(tryc!(price_rung(x, terms, p, best_n, best_f, best_w, None, cb, caps, stats)));
    let mut best_key = objective_key(first.g - first.total, first.g, first.total, x.on_profit);
    let (mut best_total, mut best_g, mut best_sale) = (first.total, first.g, first.sale);
    if key_nan(best_key) {
        return Ok(None);
    }
    let mut priced: i64 = 1;
    let rung = |inc: (f64, f64)| if x.rung_bound { Some(inc) } else { None };
    for &(n, f, w) in &x.programmes[1..] {
        let cand = tryc!(price_rung(x, terms, p, n, f, w, rung(best_key), cb, caps, stats));
        priced += 1;
        let Some(c) = cand else { continue };
        let key = objective_key(c.g - c.total, c.g, c.total, x.on_profit);
        if key_nan(key) {
            return Ok(None);
        }
        if key_gt(key, best_key) {
            best_key = key;
            (best_n, best_f, best_w) = (n, f, w);
            (best_total, best_g, best_sale) = (c.total, c.g, c.sale);
        }
    }
    // `if len(programmes) > 1:` -- always, here: calc.py only calls with >1.
    // M3e: `_fleet_refinement_cached(best_f, fleet_ladder)` natively when the
    // ladder was given (it is the UNFILTERED one, so it is passed, not derived)
    let nat = cb.fleet_ladder.as_ref().filter(|l| !l.is_empty())
        .and_then(|l| helpers::fleet_refinement(best_f, l, l[0], l[l.len() - 1]));
    let fleets = match nat {
        Some(v) if !x.audit => {
            cb.helper_stats[0] += 1;
            v
        }
        _ => {
            let Some(refine) = refine else { return Ok(None) };
            let fl = refine.call1((best_f,))?;
            let Ok(fl) = fl.downcast_exact::<PyList>() else { return Ok(None) };
            let mut fleets = Vec::with_capacity(fl.len());
            for it in fl.iter() {
                fleets.push(tryo!(exact_i(&it)));
            }
            if nat.as_ref().is_some_and(|v| *v != fleets) {
                cb.helper_stats[2] += 1;
                return Ok(None);
            }
            if nat.is_some() { cb.helper_stats[3] += 1; }
            cb.helper_stats[1] += 1;
            fleets
        }
    };
    for f in fleets {
        let Some(w) = best_w else { return Ok(None) };   // fleet * None raises in Python
        let n = f * w;
        if n < x.n_floor || (n as f64) > x.max_n {
            continue;
        }
        let cand = tryc!(price_rung(x, terms, p, n, f, best_w, rung(best_key), cb, caps, stats));
        priced += 1;
        let Some(c) = cand else { continue };
        let key = objective_key(c.g - c.total, c.g, c.total, x.on_profit);
        if key_nan(key) {
            return Ok(None);
        }
        if key_gt(key, best_key) {
            best_key = key;
            (best_n, best_f) = (n, f);
            (best_total, best_g, best_sale) = (c.total, c.g, c.sale);
        }
    }
    Ok(Some((best_n, best_f, best_w, priced, best_total, best_g, best_sale)))
}

#[pyclass(frozen)]
pub struct ProgrammeLadder {
    audit: bool,
    /// The cross-call helper memo; off only to measure what it is worth.
    use_memo: bool,
    /// M3e's native helpers; off (every helper called back, as before) only
    /// to measure what they are worth (`ladder_ab.py --helpers`).
    native_helpers: bool,
    fast: AtomicU64,
    slow: AtomicU64,
    memo: Mutex<SharedMemo>,
    // [fast ladders, fallbacks, python-priced rungs, plain rungs, bound skips,
    //  self-check misses, capped rungs sold here (M1)]
    stats: [AtomicU64; 7],
    /// M3e: helper answers [native, Python, mismatches and agreements under audit]
    helpers: [AtomicU64; 4],
}

#[pymethods]
impl ProgrammeLadder {
    #[new]
    #[pyo3(signature = (audit=false, memo=true, native_helpers=true))]
    fn new(audit: bool, memo: bool, native_helpers: bool) -> Self {
        ProgrammeLadder {
            audit,
            use_memo: memo,
            native_helpers,
            fast: AtomicU64::new(0),
            slow: AtomicU64::new(0),
            memo: Mutex::new(SharedMemo::default()),
            stats: Default::default(),
            helpers: Default::default(),
        }
    }

    #[pyo3(signature = (**kwargs))]
    fn run<'py>(&self, py: Python<'py>, kwargs: Option<&Bound<'py, PyDict>>) -> PyResult<Bound<'py, PyTuple>> {
        let kw = kwargs.ok_or_else(|| PyTypeError::new_err("ProgrammeLadder.run takes keywords"))?;
        let mut got = Got { v: Default::default() };
        for (k, v) in kw.iter() {
            let name = k.downcast_exact::<PyString>()?.to_cow()?;
            let Some(i) = run_input(&name) else {
                return Err(PyTypeError::new_err(format!("ProgrammeLadder.run: unknown input {name:?}")));
            };
            got.v[i] = Some(v);
        }
        let missing: Vec<&str> = RUN_REQUIRED.iter().enumerate()
            .filter(|(i, _)| got.v[*i].is_none()).map(|(_, n)| *n).collect();
        if !missing.is_empty() {
            return Err(PyTypeError::new_err(format!("ProgrammeLadder.run: missing inputs {missing:?}")));
        }
        let fallback = |s: &Self| {
            s.slow.fetch_add(1, Relaxed);
            s.stats[1].fetch_add(1, Relaxed);
            PyTuple::new(py, [KIND_FALLBACK])
        };
        macro_rules! f { ($n:expr) => { match exact_f(&got[$n]) { Some(v) => v, None => return fallback(self) } } }
        macro_rules! b { ($n:expr) => { match exact_b(&got[$n]) { Some(v) => v, None => return fallback(self) } } }
        let Ok(pt) = got["prologue"].downcast_exact::<PyTuple>() else { return fallback(self) };
        let Some(pro) = read_pro(pt)? else { return fallback(self) };
        let Ok(pl) = got["programmes"].downcast_exact::<PyList>() else { return fallback(self) };
        let mut programmes = Vec::with_capacity(pl.len());
        for it in pl.iter() {
            let Ok(t) = it.downcast_exact::<PyTuple>() else { return fallback(self) };
            if t.len() != 3 { return fallback(self); }
            let (Some(n), Some(fl)) = (exact_i(&t.get_item(0)?), exact_i(&t.get_item(1)?)) else { return fallback(self) };
            let wv = t.get_item(2)?;
            let w = if wv.is_none() { None } else { match exact_i(&wv) { Some(v) => Some(v), None => return fallback(self) } };
            programmes.push((n, fl, w));
        }
        if programmes.len() < 2 {
            return fallback(self);
        }
        let Ok(mp) = got["market_pool"].downcast_exact::<PyTuple>() else { return fallback(self) };
        let mut market_pool = Vec::with_capacity(mp.len());
        for it in mp.iter() {
            let Ok(t) = it.downcast_exact::<PyTuple>() else { return fallback(self) };
            if t.len() != 2 { return fallback(self); }
            let (Some(a), Some(c)) = (exact_f(&t.get_item(0)?), exact_f(&t.get_item(1)?)) else { return fallback(self) };
            market_pool.push((a, c));
        }
        let Some(n_floor) = exact_i(&got["n_floor"]) else { return fallback(self) };
        // M1: the native capped sale's inputs, all optional; anything absent,
        // non-exact or NaN-priced, or an engineered hold, leaves it None and
        // every capped rung calls back as before.
        let native_sale = (|| -> PyResult<Option<(Vec<(f64, f64, f64, String)>, f64)>> {
            let (Some(st), Some(sf), Some(en)) = (got.get("sale_terms"), got.get("surplus_frac"), got.get("engineered")) else { return Ok(None) };
            if exact_b(en) != Some(false) { return Ok(None); }
            let Some(sf) = exact_f(sf) else { return Ok(None) };
            let Ok(l) = st.downcast_exact::<PyList>() else { return Ok(None) };
            let mut v = Vec::with_capacity(l.len());
            for it in l.iter() {
                let Ok(t) = it.downcast_exact::<PyTuple>() else { return Ok(None) };
                if t.len() != 4 { return Ok(None); }
                let (Some(kg), Some(pr), Some(mk)) = (exact_f(&t.get_item(0)?), exact_f(&t.get_item(1)?), exact_f(&t.get_item(2)?)) else { return Ok(None) };
                let k = t.get_item(3)?;
                let Ok(ks) = k.downcast_exact::<PyString>() else { return Ok(None) };
                if pr.is_nan() { return Ok(None); }
                v.push((kg, pr, mk, ks.to_str()?.to_owned()));
            }
            Ok(Some((v, sf)))
        })()?;
        let x = In {
            gross_base: f!("gross_base"),
            rung_gross_ub: f!("rung_gross_ub"),
            max_n: f!("max_n"),
            mission_duration_yr: f!("mission_duration_yr"),
            cadence_yr: f!("cadence_yr"),
            p_launch: f!("p_launch"),
            p_cruise: f!("p_cruise"),
            p_first: f!("p_first"),
            model_reliability: b!("model_reliability"),
            model_reliability_growth: b!("model_reliability_growth"),
            saturation_applies: b!("saturation_applies"),
            capacity_applies: b!("capacity_applies"),
            model_market_wave_clock: b!("model_market_wave_clock"),
            rung_bound: b!("rung_bound"),
            on_profit: b!("on_profit"),
            n_floor,
            audit: self.audit,
            market_pool,
            programmes,
            native_sale: native_sale.map(|(v, s)| (std::borrow::Cow::Owned(v), s)),
        };
        // The keys `calc.py`'s three lambdas pass besides the rung: prologue
        // fields 10 (lc rate), 36 (cadence) and 31 (wacc), and the reliability
        // constants.  Read as objects, so an int or a zero skips the memo.
        let lc_key = memo_bits(&pt.get_item(10)?);
        let cal_key = match (memo_bits(&pt.get_item(36)?), memo_bits(&pt.get_item(31)?)) {
            (Some(c), Some(w)) => Some((c, w)),
            _ => None,
        };
        let pm_key = match (memo_bits(&got["p_first"]),
                            got.get("rel_alpha").and_then(|v| memo_bits(v)),
                            got.get("p_mature").and_then(|v| memo_bits(v))) {
            (Some(a), Some(b), Some(c)) => Some((a, b, c)),
            _ => None,
        };
        // M3e: the same arguments as exact floats, for the native helpers
        let nh = self.native_helpers;
        let lc_rate = exact_f(&pt.get_item(10)?).filter(|_| nh);
        let cal_args = match (exact_f(&pt.get_item(36)?), exact_f(&pt.get_item(31)?)) {
            (Some(c), Some(w)) if nh => Some((c, w)),
            _ => None,
        };
        let pm_args = match (exact_f(&got["p_first"]),
                             got.get("rel_alpha").and_then(|v| exact_f(v)),
                             got.get("p_mature").and_then(|v| exact_f(v))) {
            (Some(a), Some(b), Some(c)) if nh => Some((a, b, c)),
            _ => None,
        };
        let fleet_ladder = match got.get("fleet_ladder").filter(|_| nh) {
            Some(v) => match v.downcast_exact::<PyList>() {
                Ok(l) => {
                    let mut out = Vec::with_capacity(l.len());
                    let mut ok = true;
                    for it in l.iter() {
                        match exact_i(&it) {
                            Some(i) => out.push(i),
                            None => { ok = false; break; }
                        }
                    }
                    if ok { Some(out) } else { None }
                }
                Err(_) => None,
            },
            None => None,
        };
        // verify.py check 8's hook (None, the default, collects nothing)
        let hook = got.get("rung_hook").filter(|h| !h.is_none());
        let sale_hook = got.get("sale_hook").filter(|h| !h.is_none());
        let mut cb = Cbs {
            calendar: Some(&got["calendar"]),
            learning: Some(&got["learning"]),
            mining_rel: Some(&got["mining_rel"]),
            price: Some(&got["price"]),
            cal_memo: FxMap::default(),
            lc_memo: FxMap::default(),
            pm_memo: FxMap::default(),
            // try_lock: a re-entrant call (a callback reaching another ladder)
            // simply runs without the shared memo.
            shared: if self.use_memo { self.memo.try_lock().ok() } else { None },
            lc_key,
            cal_key,
            pm_key,
            lc_rate,
            cal_args,
            pm_args,
            fleet_ladder,
            audit: self.audit,
            helper_stats: [0; 4],
            rungs: hook.as_ref().map(|_| Vec::new()),
            sales: sale_hook.as_ref().map(|_| Vec::new()),
        };
        let mut stats = [0u64; 7];
        let res = run_ladder(&x, &pro, &mut cb, Some(&got["refine"]), &mut stats)?;
        for (i, v) in cb.helper_stats.iter().enumerate() {
            self.helpers[i].fetch_add(*v, Relaxed);
        }
        // a helper mismatch is a self-check miss like any other
        self.stats[5].fetch_add(cb.helper_stats[2], Relaxed);
        for (i, v) in stats.iter().enumerate() {
            if i != 1 {
                self.stats[i].fetch_add(*v, Relaxed);
            }
        }
        let Some((bn, bf, bw, priced, btotal, bg, bsale)) = res else { return fallback(self) };
        if let (Some(h), Some(totals)) = (hook.as_ref(), cb.rungs.take()) {
            h.call1((PyList::new(py, totals)?,))?;
        }
        if let (Some(h), Some(sales)) = (sale_hook.as_ref(), cb.sales.take()) {
            h.call1((PyList::new(py, sales)?,))?;
        }
        self.fast.fetch_add(1, Relaxed);
        self.stats[0].fetch_add(1, Relaxed);
        let bw_obj: Bound<'py, PyAny> = match bw {
            Some(v) => v.into_pyobject(py)?.into_any(),
            None => py.None().into_bound(py),
        };
        let inner = PyTuple::new(py, [
            bn.into_pyobject(py)?.into_any(), bf.into_pyobject(py)?.into_any(),
            bw_obj, priced.into_pyobject(py)?.into_any(),
            btotal.into_pyobject(py)?.into_any(), bg.into_pyobject(py)?.into_any(),
            match bsale {
                Some((v, u, sk)) => PyTuple::new(py, [v, u, sk])?.into_any(),
                None => py.None().into_bound(py),
            },
        ])?;
        PyTuple::new(py, [KIND_DONE.into_pyobject(py)?.into_any(), inner.into_any()])
    }

    /// Names `run` accepts, the required then the optional, in slot order
    /// (calc.py holds them to its own list at import: a build that would
    /// refuse a keyword calc passes is not used).
    #[classattr]
    #[allow(non_snake_case)]
    fn INPUT_NAMES() -> Vec<&'static str> {
        RUN_REQUIRED.iter().chain(RUN_OPTIONAL.iter()).copied().collect()
    }

    /// Names of a DONE answer's fields, in order.
    #[classattr]
    #[allow(non_snake_case)]
    fn ANSWER_NAMES() -> Vec<&'static str> {
        ANSWER_NAMES.to_vec()
    }

    /// (ladders answered in Rust, ladders handed to Python).
    fn counts(&self) -> (u64, u64) {
        (self.fast.load(Relaxed), self.slow.load(Relaxed))
    }

    /// {fast, fallback, rungs_priced_by_python, rungs_plain, rungs_bound_skipped,
    ///  selfcheck_mismatch, rungs_capped_native}
    fn stats(&self) -> HashMap<&'static str, u64> {
        let names = ["fast", "fallback", "rungs_priced_by_python", "rungs_plain",
                     "rungs_bound_skipped", "selfcheck_mismatch", "rungs_capped_native"];
        let mut m: HashMap<&'static str, u64> =
            names.iter().zip(self.stats.iter()).map(|(n, v)| (*n, v.load(Relaxed))).collect();
        m.insert("memo_hits", self.memo.lock().map(|g| g.hits).unwrap_or(0));
        for (n, v) in ["helpers_native", "helpers_python", "helpers_mismatch", "helpers_compared"].iter().zip(self.helpers.iter()) {
            m.insert(*n, v.load(Relaxed));
        }
        m
    }
}

#[cfg(test)]
mod run_input_tests {
    use super::*;

    /// The generated match and the two tables agree on every name.
    #[test]
    fn run_input_matches_tables() {
        for (i, n) in RUN_REQUIRED.iter().chain(RUN_OPTIONAL.iter()).enumerate() {
            assert_eq!(run_input(n), Some(i), "{n}");
        }
        assert_eq!(run_input("_unused"), None);
        assert_eq!(run_input("no_such_input"), None);
    }
}

// ── M3e (master v1.96.0): the programme choice and the key, all native ──────

impl Pro {
    /// The fields the totals read, straight from M2's native prologue (the
    /// slots `read_pro` reads off Python's tuple).
    pub(crate) fn from_out(o: &crate::cost::Out) -> Pro {
        let f = &o.f;
        Pro {
            launch_cost: f[0], outbound_prop_cost: f[3], return_prop_cost: f[4],
            return_prop_is_ongoing: o.return_prop_is_ongoing, mining_rig_cost_total: f[6],
            rig_trips: Some(o.rig_trips), life_yr: f[8], salvage: f[9], capsule_base: f[11],
            power_base: f[12], ep_base: f[13], ep_kw: f[14], tank_base: f[15], tank_mass: f[16],
            tps_base: f[17], tps_mass: f[18], licensing_cost: f[21], liability_cost: f[22],
            launch_ins_pct: f[23], nre_base: f[24], autonomy_nre_total: f[25], cont: f[26],
            mult_upfront: f[28], mult_ongoing: f[29], mult_end: f[30], ongoing_with_cont: f[33],
            end_with_cont: f[35], cadence: f[36], stay_yr: f[37],
            calendar_on: o.model_programme_calendar, rig_ages_waiting: o.model_rig_calendar_cadence,
            repeat_saved: o.repeat_saved,
            lc_rate: Some(f[10]), wacc: Some(f[31]),
        }
    }
}

/// Everything `_evaluate_combo_at_ratio` reads from the cost prologue's
/// result to the candidate key (8517-8650 of calc.py at calc 1.49.3).
pub(crate) struct ProgIn {
    pub dials: helpers::ProgrammeDials,
    pub model_body_resource_budget: bool,
    /// `float(asteroid_row.get("estimated_mass_kg"))`; None where that raises
    pub body_kg: Option<f64>,
    pub feed_kg: f64,
    pub isru_feed_kg: f64,
    pub resize_load: bool,
    pub capacity_applies: bool,
    pub saturation_applies: bool,
    pub gross_base: f64,
    pub m_payload: f64,
    pub sale_terms: Vec<(f64, f64, f64, String)>,
    pub payload_mix: Vec<(String, f64)>,
    /// (name, price), in the phase table's order
    pub phases: std::sync::Arc<Vec<(String, f64)>>,
    pub beneficiate: bool,
    pub price_engineered_hold: bool,
    pub prune_dominated_rungs: bool,
    pub on_profit: bool,
    pub mission_duration_yr: f64,
    pub cadence_yr: f64,
    pub p_launch: f64,
    pub p_cruise: f64,
    pub p_first: f64,
    pub rel_alpha: f64,
    pub p_mature: f64,
    pub model_reliability: bool,
    pub model_reliability_growth: bool,
    pub model_market_wave_clock: bool,
    pub surplus_frac: f64,
    pub bound_rel: f64,
}

/// What the programme choice ends in.
pub(crate) enum KeyNext {
    /// (total, gross, best_n, best_f, best_w, priced_count)
    Key(f64, f64, i64, i64, i64, i64),
    /// `if not programmes: return None`
    Refuse,
    /// the body-budget resize (calc 1.49.4, a recursion the caller makes):
    /// the rungs the body cannot feed at this load, sorted, unique
    Resize(Vec<i64>),
    /// anything only Python answers
    HandBack(&'static str),
}

#[cfg(feature = "planted_sec_m3e")]
fn planted_key(v: f64) -> f64 { f64::from_bits(v.to_bits() ^ 1) }
#[cfg(not(feature = "planted_sec_m3e"))]
#[inline(always)]
fn planted_key(v: f64) -> f64 { v }

/// The programme choice from the cost prologue to the key's (total, gross),
/// with no Python: the programme options, the body-resource budget, the rung
/// ceiling, then one rung priced or the ladder run, every helper native.
/// What one native key's ladder did, for verify.py check 8 (M3f): the rung
/// ceiling it priced (a searched capacity-capped ladder only), the total of
/// every rung it priced and the value of every capped sale it made, in
/// pricing order: what check 8's wrappers see of a Python frame.
#[derive(Default, Debug, Clone)]
pub(crate) struct LadderTrace {
    pub ceiling: Option<f64>,
    pub rungs: Vec<f64>,
    pub sales: Vec<f64>,
}

pub(crate) fn key_native(x: &ProgIn, pro: &Pro, tr: Option<&mut LadderTrace>) -> KeyNext {
    if x.saturation_applies {
        return KeyNext::HandBack("elasticity");
    }
    let trips = pro.rig_trips.map(|t| t.0);
    let Some(all) = helpers::programme_options(trips, &x.dials) else { return KeyNext::HandBack("options") };
    // `_programme_ladder_cached`'s fleet ladder: every option's fleet, BEFORE the budget filter
    let mut fleet_ladder: Vec<i64> = all.iter().map(|p| p.1).collect();
    fleet_ladder.sort_unstable();
    fleet_ladder.dedup();
    let mut programmes: Vec<(i64, i64, i64)> = all;
    let mut max_n = f64::INFINITY;
    if x.model_body_resource_budget {
        let Some(body_kg) = x.body_kg else { return KeyNext::HandBack("body_mass") };
        let Some(m) = py_div(body_kg, x.feed_kg + x.isru_feed_kg) else { return KeyNext::HandBack("zero_div") };
        max_n = m;
        if x.resize_load && programmes.iter().any(|p| (p.0 as f64) > max_n) {
            // `over = sorted({p[0] for p in programmes if p[0] > max_n})`
            let mut over: Vec<i64> = programmes.iter().map(|p| p.0).filter(|&n| (n as f64) > max_n).collect();
            over.sort_unstable();
            over.dedup();
            return KeyNext::Resize(over);
        }
        programmes.retain(|p| p.0 == 1 || (p.0 as f64) <= max_n);
        if programmes.is_empty() {
            return KeyNext::Refuse;
        }
    }
    let single = programmes.len() == 1;
    let engineered = x.beneficiate && !x.payload_mix.is_empty() && !x.price_engineered_hold;
    let (mut rung_gross_ub, mut rung_bound) = (0.0f64, false);
    if x.capacity_applies && !single {
        let Some(ub) = helpers::rung_gross_ceiling(x.gross_base, x.m_payload, &x.sale_terms,
                                                   &x.payload_mix, &x.phases, engineered, x.bound_rel)
            else { return KeyNext::HandBack("ceiling") };
        rung_gross_ub = ub;
        rung_bound = x.prune_dominated_rungs;
    }
    let ceiling = if x.capacity_applies && !single { Some(rung_gross_ub) } else { None };
    let mut market_pool: Vec<(f64, f64)> = Vec::new();
    if x.capacity_applies {
        let mut keys: Vec<&str> = Vec::new();
        for (kg, _p, mkt, key) in &x.sale_terms {
            match keys.iter().position(|k| *k == key.as_str()) {
                Some(i) => market_pool[i] = (kg + market_pool[i].0, *mkt),
                None => {
                    keys.push(key.as_str());
                    market_pool.push((*kg, *mkt));
                }
            }
        }
    }
    let native_sale = if !engineered && !x.sale_terms.iter().any(|t| t.1.is_nan()) {
        Some((std::borrow::Cow::Borrowed(&x.sale_terms[..]), x.surplus_frac))
    } else {
        None
    };
    let li = In {
        gross_base: x.gross_base, rung_gross_ub, max_n,
        mission_duration_yr: x.mission_duration_yr, cadence_yr: x.cadence_yr,
        p_launch: x.p_launch, p_cruise: x.p_cruise, p_first: x.p_first,
        model_reliability: x.model_reliability, model_reliability_growth: x.model_reliability_growth,
        saturation_applies: false, capacity_applies: x.capacity_applies,
        model_market_wave_clock: x.model_market_wave_clock, rung_bound, on_profit: x.on_profit,
        n_floor: x.dials.nre_amortization_missions.max(1), audit: false, market_pool,
        programmes: programmes.iter().map(|&(n, f, w)| (n, f, Some(w))).collect(),
        native_sale,
    };
    // M8: this call's maps, from the pool
    let mut sc = scratch_take();
    let mut cb = Cbs {
        calendar: None, learning: None, mining_rel: None, price: None,
        cal_memo: std::mem::take(&mut sc.cal), lc_memo: std::mem::take(&mut sc.lc),
        pm_memo: std::mem::take(&mut sc.pm),
        shared: None, lc_key: None, cal_key: None, pm_key: None,
        lc_rate: pro.lc_rate, cal_args: pro.wacc.map(|w| (pro.cadence, w)),
        pm_args: Some((x.p_first, x.rel_alpha, x.p_mature)),
        fleet_ladder: Some(fleet_ladder), audit: false, helper_stats: [0; 4],
        rungs: tr.as_ref().map(|_| Vec::new()), sales: tr.as_ref().map(|_| Vec::new()),
    };
    let mut stats = [0u64; 7];
    let why = if engineered && x.capacity_applies { "engineered" } else { "ladder" };
    let res = if single {
        let (n, f, w) = programmes[0];
        let terms: Option<Vec<core::SaleTerm<'_>>> = li.native_sale.as_ref().map(|(t, _)| {
            t.iter().map(|(kg, price, mkt, key)| core::SaleTerm { kg: *kg, price: *price, mkt: *mkt, key: key.as_str() }).collect()
        });
        match price_rung(&li, terms.as_deref(), pro, n, f, Some(w), None, &mut cb, &mut sc.caps, &mut stats) {
            Ok(Some(Some(r))) => Some((n, f, Some(w), 1i64, r.total, r.g)),
            _ => None,
        }
    } else {
        match run_ladder(&li, pro, &mut cb, None, &mut stats) {
            Ok(Some((n, f, w, priced, total, g, _sale))) => Some((n, f, w, priced, total, g)),
            _ => None,
        }
    };
    if let Some(t) = tr {
        t.ceiling = ceiling;
        t.rungs = cb.rungs.take().unwrap_or_default();
        t.sales = cb.sales.take().unwrap_or_default();
    }
    sc.cal = std::mem::take(&mut cb.cal_memo);
    sc.lc = std::mem::take(&mut cb.lc_memo);
    sc.pm = std::mem::take(&mut cb.pm_memo);
    drop(cb);
    scratch_put(sc);
    match res {
        Some((n, f, Some(w), priced, total, g)) => KeyNext::Key(planted_key(total), g, n, f, w, priced),
        _ => KeyNext::HandBack(why),
    }
}
