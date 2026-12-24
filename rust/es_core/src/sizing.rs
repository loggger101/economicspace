//! Opt-in Rust port of the coupled sizing loop inside
//! `modules/calc.py::_evaluate_combo_at_ratio` (prototype).
//!
//! Same contract as the solver port: bit-identity with the Python loop, or a
//! FALLBACK that makes calc.py run its own, untouched loop instead.  The loop
//! is the `while passes < pass_limit:` block; everything before it (the
//! inputs) and after it (the settle-up, pricing, programmes) stays Python.
//!
//! How it hands back:
//!   (KIND_FALLBACK,)              run the Python loop; nothing was decided
//!   (KIND_REFUSE,)                the loop's `return None`
//!   (KIND_DONE, state)            the loop ended (converged, or out of passes);
//!                                 calc.py assigns `state` and skips its loop
//!   (KIND_REFIT_FEED, state, a)   `return _refit_to_feed_budget(*a)`
//!   (KIND_REFIT_PLANT, state, a)  `return _refit_to_plant_ceiling(*a)`
//! The refits recurse into `_evaluate_combo_at_ratio`, so Python makes them,
//! after assigning `state` (the closures read `return_dry_kg`,
//! `structure_frac_eff` and `damped_here`).
//!
//! FALLBACK, never a guess, whenever Python would do something this cannot
//! reproduce bit for bit: an argument that is not an exact float (or, where
//! the value only ever meets a float operand, an exact int within 2**53), a
//! division by zero (Python raises), `math.exp` overflowing (raises),
//! `math.log` of a non-positive number (raises), a callback returning
//! anything but the exact types the Python code would carry, and any NaN in
//! the state handed back (NaN sign is not portable; see lib.rs).
//!
//! The knapsack (`_hold_refining`, and `_cargo_water_kg`'s concentrating
//! branch) is called back into Python, unless `cargo=(refinery, phases,
//! recovery)` is given and reads exactly: then spacevalue's own Rust crate
//! (`spacevalue_cargo_core`) answers it here, with no crossing.  Inputs it
//! cannot read exactly leave the callbacks in charge; both are correct.

use crate::{exact_small_int, py_div, py_exp, py_max, py_min, solve, to_dict, Outcome};
use spacevalue_cargo_core as svc;
use pyo3::exceptions::PyTypeError;
use pyo3::prelude::*;
use pyo3::types::{PyBool, PyDict, PyFloat, PyList, PyString, PyTuple};
use std::sync::atomic::{AtomicU64, Ordering::Relaxed};

pub const KIND_FALLBACK: u8 = 0;
pub const KIND_REFUSE: u8 = 1;
pub const KIND_DONE: u8 = 2;
pub const KIND_REFIT_FEED: u8 = 3;
pub const KIND_REFIT_PLANT: u8 = 4;

/// v1.28.0 constants, asserted equal to calc's at construction.
const DAMP_MIN_STEP: f64 = 1.0 / 1024.0;
const DAMP_EXTRA_PASSES: u32 = 36;

// Float inputs, by the name calc.py passes them under (`name=name`).
const F_NAMES: [&str; 49] = [
    "leo_cap", "isp_s_val", "dv_out_m_s", "dv_ret_stored", "dv_ret_eff",
    "tps_frac", "tank_frac", "structure_frac", "structure_frac_eff",
    "mineable_kg", "throughput_cap_kg", "window_wait_yr", "stay_est_yr",
    "outbound_yr", "boiloff_pct", "boiloff_factor", "eff_used", "ep_w_per_kg",
    "ppu_kg_per_kw", "thruster_kg_per_n", "ep_target_thrust_yr",
    "isru_feed_per_kg_prop", "isru_water_per_kg_prop", "isru_process_wh_per_kg",
    "isru_plant_rate", "refinery_rate", "target_ratio", "dig_wh", "benef_wh",
    "containment_per_kg", "water_wh", "plant_w_per_kg", "rtg_max_power_w",
    "mining_hardware_kg", "return_vehicle_dry_kg", "station_keeping_floor_yr",
    "mine_rate_kg_per_day", "ice_frac",
    // the loop's state, as calc.py initialised it
    "power_system_kg", "ep_system_kg", "refinery_kg", "isru_feed_kg",
    "isru_prop_kg", "containment_frac", "ep_power_watts", "ep_thrust_yr",
    "ep_thrust_n", "processing_power_watts", "ep_ret_share",
];
// Names whose value only ever meets a float operand (or goes through a
// comparison that is exact for |n| <= 2**53), so an exact int is converted.
// Everything else must be an exact float: it can be carried into the state
// unchanged, and an int there would be a different Python type.
#[cfg_attr(not(test), allow(dead_code))] // the authority `slot` is generated from; held to it by slot_tests
const F_INT_OK: [&str; 19] = [
    "leo_cap", "isp_s_val", "tank_frac", "boiloff_pct", "eff_used",
    "ep_w_per_kg", "ppu_kg_per_kw", "thruster_kg_per_n", "isru_plant_rate",
    "refinery_rate", "target_ratio", "dig_wh", "benef_wh", "containment_per_kg",
    "water_wh", "plant_w_per_kg", "rtg_max_power_w", "mining_hardware_kg",
    "return_vehicle_dry_kg",
];
const B_NAMES: [&str; 19] = [
    "models_boiloff", "is_electric", "isru", "beneficiate", "power_is_rtg",
    "damp", "relax", "carry_ep_home", "model_isru_feed_budget",
    "size_ep_on_flown_load", "model_raw_excavation_power",
    "model_water_liberation", "model_volatile_containment",
    "refit_rtg_ceiling", "has_refinery", "has_phases", "separate_ep",
    "hold_one", "hold_two",
];
// Non-float inputs.
const O_PAYLOAD_CAP: &str = "payload_cap_kg";
const O_HOLD_REFINING: &str = "hold_refining";
const O_CARGO_WATER: &str = "cargo_water";
const O_CARGO: &str = "cargo";

/// Where a keyword goes: one `match` (generated from F_NAMES, F_INT_OK and
/// B_NAMES, which stay the authority; `slot_matches_tables` holds the two
/// together) instead of a linear search of each table for every keyword.
#[derive(Clone, Copy, PartialEq, Debug)]
enum Slot {
    /// (index into F_NAMES, an exact int is accepted)
    F(usize, bool),
    /// index into B_NAMES
    B(usize),
    Cap,
    Hold,
    Water,
    Cargo,
}

fn slot(name: &str) -> Option<Slot> {
    Some(match name {
        "leo_cap" => Slot::F(0, true),
        "isp_s_val" => Slot::F(1, true),
        "dv_out_m_s" => Slot::F(2, false),
        "dv_ret_stored" => Slot::F(3, false),
        "dv_ret_eff" => Slot::F(4, false),
        "tps_frac" => Slot::F(5, false),
        "tank_frac" => Slot::F(6, true),
        "structure_frac" => Slot::F(7, false),
        "structure_frac_eff" => Slot::F(8, false),
        "mineable_kg" => Slot::F(9, false),
        "throughput_cap_kg" => Slot::F(10, false),
        "window_wait_yr" => Slot::F(11, false),
        "stay_est_yr" => Slot::F(12, false),
        "outbound_yr" => Slot::F(13, false),
        "boiloff_pct" => Slot::F(14, true),
        "boiloff_factor" => Slot::F(15, false),
        "eff_used" => Slot::F(16, true),
        "ep_w_per_kg" => Slot::F(17, true),
        "ppu_kg_per_kw" => Slot::F(18, true),
        "thruster_kg_per_n" => Slot::F(19, true),
        "ep_target_thrust_yr" => Slot::F(20, false),
        "isru_feed_per_kg_prop" => Slot::F(21, false),
        "isru_water_per_kg_prop" => Slot::F(22, false),
        "isru_process_wh_per_kg" => Slot::F(23, false),
        "isru_plant_rate" => Slot::F(24, true),
        "refinery_rate" => Slot::F(25, true),
        "target_ratio" => Slot::F(26, true),
        "dig_wh" => Slot::F(27, true),
        "benef_wh" => Slot::F(28, true),
        "containment_per_kg" => Slot::F(29, true),
        "water_wh" => Slot::F(30, true),
        "plant_w_per_kg" => Slot::F(31, true),
        "rtg_max_power_w" => Slot::F(32, true),
        "mining_hardware_kg" => Slot::F(33, true),
        "return_vehicle_dry_kg" => Slot::F(34, true),
        "station_keeping_floor_yr" => Slot::F(35, false),
        "mine_rate_kg_per_day" => Slot::F(36, false),
        "ice_frac" => Slot::F(37, false),
        "power_system_kg" => Slot::F(38, false),
        "ep_system_kg" => Slot::F(39, false),
        "refinery_kg" => Slot::F(40, false),
        "isru_feed_kg" => Slot::F(41, false),
        "isru_prop_kg" => Slot::F(42, false),
        "containment_frac" => Slot::F(43, false),
        "ep_power_watts" => Slot::F(44, false),
        "ep_thrust_yr" => Slot::F(45, false),
        "ep_thrust_n" => Slot::F(46, false),
        "processing_power_watts" => Slot::F(47, false),
        "ep_ret_share" => Slot::F(48, false),
        "models_boiloff" => Slot::B(0),
        "is_electric" => Slot::B(1),
        "isru" => Slot::B(2),
        "beneficiate" => Slot::B(3),
        "power_is_rtg" => Slot::B(4),
        "damp" => Slot::B(5),
        "relax" => Slot::B(6),
        "carry_ep_home" => Slot::B(7),
        "model_isru_feed_budget" => Slot::B(8),
        "size_ep_on_flown_load" => Slot::B(9),
        "model_raw_excavation_power" => Slot::B(10),
        "model_water_liberation" => Slot::B(11),
        "model_volatile_containment" => Slot::B(12),
        "refit_rtg_ceiling" => Slot::B(13),
        "has_refinery" => Slot::B(14),
        "has_phases" => Slot::B(15),
        "separate_ep" => Slot::B(16),
        "hold_one" => Slot::B(17),
        "hold_two" => Slot::B(18),
        O_PAYLOAD_CAP => Slot::Cap,
        O_HOLD_REFINING => Slot::Hold,
        O_CARGO_WATER => Slot::Water,
        O_CARGO => Slot::Cargo,
        _ => return None,
    })
}

/// The knapsack's inputs, read once per `run`: `(refinery, phases, recovery)`
/// exactly as calc's two callbacks close over them.
#[derive(Debug)]
pub(crate) struct Native {
    phases: Vec<(String, f64, f64)>,
    refinery: Option<(Vec<(String, f64)>, f64)>,
    recovery: f64,
    /// `svc::by_price`'s permutation of `phases`, sorted once (M7): the
    /// same stable sort on the same prices, so the same order
    order: Vec<usize>,
    /// each phase's refinery rate, as `hold`'s lookup finds it by name (M7)
    rates: Vec<f64>,
    /// `rates` in `order`'s order: `rates_o[j]` is `rates[order[j]]` (M10)
    rates_o: Vec<f64>,
}

fn read_native(v: &Bound<'_, PyAny>) -> Option<Native> {
    if v.is_none() {
        return None;
    }
    let t = v.downcast_exact::<PyTuple>().ok()?;
    if t.len() != 3 {
        return None;
    }
    let r = t.get_item(0).ok()?;
    let refinery = if r.is_none() {
        None
    } else {
        let rt = r.downcast_exact::<PyTuple>().ok()?;
        if rt.len() != 2 {
            return None;
        }
        let d = rt.get_item(0).ok()?;
        let d = d.downcast_exact::<PyDict>().ok()?;
        let mut m = Vec::with_capacity(d.len());
        for (k, val) in d.iter() {
            let k = k.downcast_exact::<PyString>().ok()?.to_str().ok()?.to_owned();
            m.push((k, val.downcast_exact::<PyFloat>().ok()?.value()));
        }
        Some((m, rt.get_item(1).ok()?.downcast_exact::<PyFloat>().ok()?.value()))
    };
    let p = t.get_item(1).ok()?;
    let mut phases = Vec::new();
    if !p.is_none() {
        let l = p.downcast_exact::<PyList>().ok()?;
        for it in l.iter() {
            let pt = it.downcast_exact::<PyTuple>().ok()?;
            if pt.len() != 3 {
                return None;
            }
            let name = pt.get_item(0).ok()?.downcast_exact::<PyString>().ok()?.to_str().ok()?.to_owned();
            let frac = pt.get_item(1).ok()?.downcast_exact::<PyFloat>().ok()?.value();
            let price = pt.get_item(2).ok()?.downcast_exact::<PyFloat>().ok()?.value();
            if price.is_nan() {
                return None; // the price sort needs a strict weak order
            }
            phases.push((name, frac, price));
        }
    }
    let recovery = t.get_item(2).ok()?.downcast_exact::<PyFloat>().ok()?.value();
    // M7: the order `svc::by_price` gives, as indices (a stable sort on the
    // same key); the prices are not NaN (refused above), so it cannot panic
    let mut order: Vec<usize> = (0..phases.len()).collect();
    order.sort_by(|&a, &b| (-phases[a].2).partial_cmp(&(-phases[b].2)).unwrap());
    // M7: the rate `hold`'s scan would find for each phase: the first key
    // equal to its name, else 0.0
    let rates: Vec<f64> = phases.iter().map(|(name, _, _)| match &refinery {
        Some((m, _)) => m.iter().find(|(k, _)| k == name).map(|(_, v)| *v).unwrap_or(0.0),
        None => 0.0,
    }).collect();
    let rates_o = order.iter().map(|&i| rates[i]).collect();
    Some(Native { phases, refinery, recovery, order, rates, rates_o })
}

/// The ordered phase table (`_PHASE_ORDER_CACHE`'s list), built once a run.
struct NativeView<'a> {
    n: &'a Native,
    ordered: Vec<svc::Phase<'a>>,
}

impl<'a> NativeView<'a> {
    fn new(n: &'a Native) -> Self {
        // M7: the handle's order, not a sort per call (`svc::by_price`'s)
        let ordered = n.order.iter().map(|&i| {
            let (name, f, p) = &n.phases[i];
            svc::Phase { name: name.as_str(), frac: *f, price: *p }
        }).collect();
        NativeView { n, ordered }
    }
    /// `_hold_refining(refinery, phases, p, f, beneficiate, recovery)`.
    fn hold(&self, p: f64, f: f64, beneficiate: bool) -> Step<(f64, Option<f64>)> {
        let r = match &self.n.refinery {
            None => svc::hold_refining(None, &self.ordered, p, f, beneficiate, self.n.recovery),
            Some((m, raw)) => {
                // M7: a phase's name is the handle's own string, so its address
                // finds its rate; any other name scans as before
                // M10: the knapsack asks for its mix's phases in the order it
                // walked them, which is `ordered`'s, so each ask looks on from
                // where the last one was found. `ordered[j]` is the handle's own
                // string for phase `order[j]`, so an address match there is
                // exactly the match the scan below finds, at `rates[order[j]]`
                let cur = std::cell::Cell::new(0usize);
                let per = |name: &str| -> f64 {
                    let mut j = cur.get();
                    while j < self.ordered.len() {
                        let o = self.ordered[j].name;
                        if o.as_ptr() == name.as_ptr() && o.len() == name.len() {
                            cur.set(j + 1);
                            return self.n.rates_o[j];
                        }
                        j += 1;
                    }
                    for (i, (k, _, _)) in self.n.phases.iter().enumerate() {
                        if k.as_ptr() == name.as_ptr() && k.len() == name.len() {
                            return self.n.rates[i];
                        }
                    }
                    m.iter().find(|(k, _)| k == name).map(|(_, v)| *v).unwrap_or(0.0)
                };
                svc::hold_refining(Some((&per, *raw)), &self.ordered, p, f, beneficiate, self.n.recovery)
            }
        };
        Ok(r.filter(|(wh, w)| !wh.is_nan() && !w.is_some_and(|v| v.is_nan())))
    }
    /// `float(optimal_payload_mix(p, f, phases, recovery, want_phase="water"))`.
    fn water(&self, p: f64, f: f64) -> Step<f64> {
        match svc::optimal_payload_mix::<svc::CapsVec>(p, f, &self.ordered, self.n.recovery,
                                                         Some("water"), None, 0.0) {
            svc::MixOut::Want(v) if !v.is_nan() => Ok(Some(v)),
            _ => Ok(None),
        }
    }
}

/// What `run` hands back as `state`, in this order.  calc.py unpacks by the
/// same tuple and asserts it at import.
pub const STATE_NAMES: [&str; 24] = [
    "power_system_kg", "ep_system_kg", "refinery_kg", "isru_feed_kg",
    "isru_prop_kg", "stay_est_yr", "containment_frac", "structure_frac_eff",
    "ep_power_watts", "ep_thrust_n", "ep_thrust_yr", "processing_power_watts",
    "boiloff_factor", "dv_ret_eff", "converged", "damped_here",
    "carried_ep_kg", "return_dry_kg", "hardware_est_kg", "cascade",
    "trial_payload", "r_ret", "hold_water", "ep_ret_share",
];

macro_rules! idx {
    ($name:expr) => {{
        const I: usize = {
            let mut i = 0;
            loop {
                if konst_eq(F_NAMES[i], $name) {
                    break i;
                }
                i += 1;
            }
        };
        I
    }};
}

const fn konst_eq(a: &str, b: &str) -> bool {
    let (a, b) = (a.as_bytes(), b.as_bytes());
    if a.len() != b.len() {
        return false;
    }
    let mut i = 0;
    while i < a.len() {
        if a[i] != b[i] {
            return false;
        }
        i += 1;
    }
    true
}

fn b_idx(name: &str) -> usize {
    B_NAMES.iter().position(|n| *n == name).unwrap()
}

/// Python's `min(a, b, c)`: left to right, first minimal wins.
#[inline(always)]
fn py_min3(a: f64, b: f64, c: f64) -> f64 {
    py_min(py_min(a, b), c)
}

/// `math.log`: ValueError (here None) for x <= 0, NaN in -> NaN out.
#[inline(always)]
pub(crate) fn py_log(x: f64) -> Option<f64> {
    if x <= 0.0 {
        None
    } else {
        Some(x.ln())
    }
}

/// `spacevalue.cargo.refinery_plant_kg`.
#[inline(always)]
fn refinery_plant_kg(hold_kg: f64, stay_yr: f64, rate: f64) -> Option<f64> {
    if hold_kg <= 0.0 || stay_yr <= 0.0 || rate <= 0.0 {
        return Some(0.0);
    }
    py_div(hold_kg, stay_yr * rate)
}

struct Cascade {
    o: Outcome,
}

impl Cascade {
    fn viable(&self) -> bool {
        !matches!(self.o, Outcome::Infeasible { .. })
    }
    fn max_payload(&self) -> f64 {
        match self.o {
            Outcome::Infeasible { .. } => 0.0,
            Outcome::Isru { m_payload_max, .. } | Outcome::Full { m_payload_max, .. } => {
                m_payload_max
            }
        }
    }
    fn r_out(&self) -> f64 {
        match self.o {
            Outcome::Infeasible { r_out, .. }
            | Outcome::Isru { r_out, .. }
            | Outcome::Full { r_out, .. } => r_out,
        }
    }
    fn r_ret(&self) -> f64 {
        match self.o {
            Outcome::Infeasible { r_ret, .. }
            | Outcome::Isru { r_ret, .. }
            | Outcome::Full { r_ret, .. } => r_ret,
        }
    }
    /// `float(cascade.get("k_ret", 1.0))`
    fn k_ret(&self) -> f64 {
        match self.o {
            Outcome::Infeasible { .. } => 1.0,
            Outcome::Isru { k, .. } | Outcome::Full { k, .. } => k,
        }
    }
    fn k_out(&self) -> f64 {
        match self.o {
            Outcome::Infeasible { .. } => 1.0,
            Outcome::Isru { k_out, .. } | Outcome::Full { k_out, .. } => k_out,
        }
    }
    /// `float(cascade.get("m_outbound_prop", 0.0))`, `... "m_return_prop" ...`;
    /// the refusal cascade's are int 0, which float() makes 0.0.
    fn props(&self) -> (f64, f64) {
        match self.o {
            Outcome::Infeasible { .. } => (0.0, 0.0),
            Outcome::Isru { m_outbound_prop, .. } => (m_outbound_prop, 0.0),
            Outcome::Full { m_outbound_prop, m_return_prop, .. } => {
                (m_outbound_prop, m_return_prop)
            }
        }
    }
}

pub(crate) struct In {
    f: [f64; F_NAMES.len()],
    b: [bool; B_NAMES.len()],
    payload_cap: Option<f64>,
}

/// The loop's live state; `Option` where Python's local may be unassigned.
struct State {
    power_system_kg: f64,
    ep_system_kg: f64,
    refinery_kg: f64,
    isru_feed_kg: f64,
    isru_prop_kg: f64,
    stay_est_yr: f64,
    containment_frac: f64,
    structure_frac_eff: f64,
    ep_power_watts: f64,
    ep_thrust_n: f64,
    ep_thrust_yr: f64,
    processing_power_watts: f64,
    boiloff_factor: f64,
    dv_ret_eff: f64,
    converged: bool,
    damped_here: u32,
    carried_ep_kg: f64,
    return_dry_kg: f64,
    hardware_est_kg: f64,
    cascade: Option<Cascade>,
    trial_payload: Option<f64>,
    r_ret: Option<f64>,
    hold_water: Option<Option<f64>>,
    // `separate_ep_units`: the return unit's share of ep_system_kg
    ep_ret_share: f64,
    // knapsack evaluations (hold or cargo water) this run answered in Rust,
    // and those it called back into Python for; bookkeeping only
    knap_native: u64,
    knap_callback: u64,
}

impl State {
    fn has_nan(&self) -> bool {
        let fs = [
            self.power_system_kg, self.ep_system_kg, self.refinery_kg,
            self.isru_feed_kg, self.isru_prop_kg, self.stay_est_yr,
            self.containment_frac, self.structure_frac_eff, self.ep_power_watts,
            self.ep_thrust_n, self.ep_thrust_yr, self.processing_power_watts,
            self.boiloff_factor, self.dv_ret_eff, self.carried_ep_kg,
            self.return_dry_kg, self.hardware_est_kg,
            self.trial_payload.unwrap_or(0.0), self.r_ret.unwrap_or(0.0),
            self.hold_water.flatten().unwrap_or(0.0), self.ep_ret_share,
        ];
        fs.iter().any(|v| v.is_nan())
            || self.cascade.as_ref().map(|c| c.o.has_nan()).unwrap_or(false)
    }
}

enum Exit {
    Fallback,
    Refuse,
    Done,
    RefitFeed(f64, f64, f64),
    RefitPlant(f64, f64, f64),
}

/// What a callback-or-Rust step can produce: a value, or "give up and let
/// Python run the loop" (`Ok(None)`), or a real exception (`Err`).
type Step<T> = PyResult<Option<T>>;

macro_rules! tryf {
    ($e:expr) => {
        match $e {
            Some(v) => v,
            None => return Ok(Exit::Fallback),
        }
    };
}
macro_rules! tryc {
    ($e:expr) => {
        match $e? {
            Some(v) => v,
            None => return Ok(Exit::Fallback),
        }
    };
}

/// `_ep_stage_kg`, from the two propellant loads it reads off a cascade.
/// Returns (ep_system_kg, ep_power_w, ep_thrust_n, ep_thrust_yr).
fn ep_stage(g0: f64, m_out: f64, m_ret: f64, x: &In) -> Option<(f64, f64, f64, f64)> {
    let t_yr = x.f[idx!("ep_target_thrust_yr")];
    let m = m_out + m_ret;
    let (kg, w, n) = ep_leg(g0, m, t_yr, x)?;
    let ep_thrust_yr = if m > 0.0 { t_yr } else { 0.0 };
    Some((kg, w, n, ep_thrust_yr))
}

/// One electric unit burning `m` kg in `t_yr`: (kg, power_w, thrust_n).
/// `ep_power_required_w`, `ep_thrust_required_n`, then array + PPU +
/// thruster, in `_ep_stage_kg`'s order (and `_ep_units_kg`'s, which spells
/// the same sum out per leg).
fn ep_leg(g0: f64, m: f64, t_yr: f64, x: &In) -> Option<(f64, f64, f64)> {
    let isp = x.f[idx!("isp_s_val")];
    let eff = x.f[idx!("eff_used")];
    let ep_w_per_kg = x.f[idx!("ep_w_per_kg")];
    // ep_power_required_w
    let ep_power_w = if t_yr <= 0.0 || m <= 0.0 {
        0.0
    } else {
        let ve = isp * g0;
        let seconds = t_yr * 365.25 * 24.0 * 3600.0;
        py_div(m * ve * ve, 2.0 * eff * seconds)?
    };
    // ep_thrust_required_n
    let ep_thrust_n = if t_yr <= 0.0 || m <= 0.0 || isp <= 0.0 {
        0.0
    } else {
        let seconds = t_yr * 365.25 * 24.0 * 3600.0;
        py_div(m * (isp * g0), seconds)?
    };
    let array_kg = if ep_w_per_kg > 0.0 { py_div(ep_power_w, ep_w_per_kg)? } else { 0.0 };
    let ppu_kg = ep_power_w / 1000.0 * x.f[idx!("ppu_kg_per_kw")];
    let thruster_kg = ep_thrust_n * x.f[idx!("thruster_kg_per_n")];
    Some((array_kg + ppu_kg + thruster_kg, ep_power_w, ep_thrust_n))
}

/// `math.sqrt`: ValueError (here None) for x < 0; NaN in -> NaN out.  Both
/// are correctly rounded (IEEE 754), so the bits agree.
#[inline(always)]
fn py_sqrt(x: f64) -> Option<f64> {
    if x < 0.0 {
        None
    } else {
        Some(x.sqrt())
    }
}

/// `_ep_units_kg` (calc 1.47.0, `separate_ep_units`, rc-246): two units, one
/// per leg, or the one shared stage flown home, whichever costs less launch
/// mass; `hold_one` and `hold_two` (calc 1.50.0) hold the choice for the whole
/// solve.  `m_out`, `m_ret` are the loads it reads off its cascade argument
/// (`dict(cascade, **flown)` on the flown-load path), `k_ret`, `r_ret` that
/// cascade's.  Returns (ep_system_kg, ep_power_w, ep_thrust_n, ep_thrust_yr,
/// return_share).
#[allow(clippy::too_many_arguments)]
fn ep_units(
    g0: f64, m_out: f64, m_ret: f64, k_ret: f64, r_ret: f64,
    tps: f64, tank: f64, isru: bool, x: &In,
) -> Option<(f64, f64, f64, f64, f64)> {
    let total_t = x.f[idx!("ep_target_thrust_yr")];
    if m_out <= 0.0 || m_ret <= 0.0 || total_t <= 0.0 {
        let (kg, w, n, yr) = ep_stage(g0, m_out, m_ret, x)?;
        // `1.0 if m_out <= 0.0 < m_ret else 0.0`
        return Some((kg, w, n, yr, if m_out <= 0.0 && 0.0 < m_ret { 1.0 } else { 0.0 }));
    }
    let w_ret = 1.0 + tps
        + ((tank + (if isru { 0.0 } else { 1.0 })) * k_ret * (1.0 + tps) * (r_ret - 1.0));
    let a_out = py_sqrt(m_out)?;
    let a_ret = py_sqrt(w_ret * m_ret)?;
    let t_out = py_div(total_t * a_out, a_out + a_ret)?;
    let t_ret = total_t - t_out;
    let (out_kg, out_w, out_n) = ep_leg(g0, m_out, t_out, x)?;
    let (ret_kg, ret_w, ret_n) = ep_leg(g0, m_ret, t_ret, x)?;
    let total_kg = out_kg + ret_kg;
    let (shared_kg, shared_w, shared_n, shared_yr) = ep_stage(g0, m_out, m_ret, x)?;
    let (hold_one, hold_two) = (x.b[b_idx("hold_one")], x.b[b_idx("hold_two")]);
    if hold_one || (!hold_two && w_ret * shared_kg <= out_kg + w_ret * ret_kg) {
        return Some((shared_kg, shared_w, shared_n, shared_yr, 1.0));
    }
    let share = if total_kg > 0.0 { py_div(ret_kg, total_kg)? } else { 0.0 };
    Some((total_kg, out_w + ret_w, out_n + ret_n, total_t, share))
}

/// `_flown_propellant_kg` -> (m_outbound_prop, m_return_prop).
#[allow(clippy::too_many_arguments)]
fn flown_prop(
    payload_kg: f64, hardware_kg: f64, return_dry_kg: f64, structure_frac: f64,
    tps_frac: f64, tank_frac: f64, c: &Cascade, isru: bool,
) -> (f64, f64) {
    let k_ret = c.k_ret();
    let k_out = c.k_out();
    let after = k_ret * (1.0 + tps_frac) * (payload_kg * (1.0 + structure_frac) + return_dry_kg);
    let return_prop = after * (c.r_ret() - 1.0);
    let dry = return_dry_kg + structure_frac * payload_kg;
    let out_load = hardware_kg + dry + tps_frac * (payload_kg + dry)
        + tank_frac * return_prop + (if isru { 0.0 } else { return_prop });
    (out_load * k_out * (c.r_out() - 1.0), return_prop)
}

fn blend(base: &[f64; 7], target: &[f64; 7], step: f64) -> [f64; 7] {
    let mut out = [0.0; 7];
    for i in 0..7 {
        out[i] = base[i] + step * (target[i] - base[i]);
    }
    #[cfg(feature = "planted_loop_defect")]
    {
        out[0] = f64::from_bits(out[0].to_bits() ^ 1);
    }
    out
}

fn call_cargo_water(cb: &Bound<'_, PyAny>, p: f64, f: f64) -> Step<f64> {
    let r = cb.call1((p, f))?;
    Ok(r.downcast_exact::<PyFloat>().ok().map(|v| v.value()))
}

fn call_hold_refining(cb: &Bound<'_, PyAny>, p: f64, f: f64) -> Step<(f64, Option<f64>)> {
    let r = cb.call1((p, f))?;
    let Ok(t) = r.downcast_exact::<PyTuple>() else { return Ok(None) };
    if t.len() != 2 {
        return Ok(None);
    }
    let Ok(wh) = t.get_item(0)?.downcast_exact::<PyFloat>().map(|v| v.value()) else {
        return Ok(None);
    };
    let w = t.get_item(1)?;
    if w.is_none() {
        return Ok(Some((wh, None)));
    }
    match w.downcast_exact::<PyFloat>() {
        Ok(v) => Ok(Some((wh, Some(v.value())))),
        Err(_) => Ok(None),
    }
}

/// The loop, statement for statement.  Comments name the Python line it is.
fn run_loop(
    g0: f64, x: &In, st: &mut State,
    hold_cb: &Bound<'_, PyAny>, water_cb: &Bound<'_, PyAny>,
    native: Option<&NativeView<'_>>,
) -> PyResult<Exit> {
    let f = |n: usize| x.f[n];
    let bv = |n: &str| x.b[b_idx(n)];
    let isp = f(idx!("isp_s_val"));
    let tps = f(idx!("tps_frac"));
    let tank = f(idx!("tank_frac"));
    let sf = f(idx!("structure_frac"));
    let mineable = f(idx!("mineable_kg"));
    let thr_cap = f(idx!("throughput_cap_kg"));
    let window = f(idx!("window_wait_yr"));
    let target_ratio = f(idx!("target_ratio"));
    let floor_yr = f(idx!("station_keeping_floor_yr"));
    let mine_rate = f(idx!("mine_rate_kg_per_day"));
    let (isru, beneficiate, is_electric) = (bv("isru"), bv("beneficiate"), bv("is_electric"));
    let (damp, relax) = (bv("damp"), bv("relax"));
    let separate_ep = bv("separate_ep");
    let isru_plant_rate = f(idx!("isru_plant_rate"));
    let containment_per_kg = f(idx!("containment_per_kg"));

    let mut step = 1.0f64;
    let mut base: Option<[f64; 7]> = None;
    let mut target: Option<[f64; 7]> = None;
    let mut passes: u32 = 0;
    let mut pass_limit: u32 = 12;
    while passes < pass_limit {
        passes += 1;
        if bv("models_boiloff") {
            let hold_yr = f(idx!("outbound_yr")) + st.stay_est_yr;
            let bf = tryf!(py_exp(f(idx!("boiloff_pct")) / 100.0 * hold_yr * 365.25));
            let r_ret_raw = tryf!(py_exp(tryf!(py_div(f(idx!("dv_ret_stored")), isp * g0))));
            let r_ret_eff = 1.0 + (r_ret_raw - 1.0) * bf;
            st.boiloff_factor = bf;
            st.dv_ret_eff = isp * g0 * tryf!(py_log(r_ret_eff));
        }

        let plant_kg = if isru_plant_rate > 0.0 {
            tryf!(refinery_plant_kg(st.isru_prop_kg, st.stay_est_yr - window, isru_plant_rate))
        } else {
            0.0
        };
        st.hardware_est_kg = f(idx!("mining_hardware_kg")) + st.power_system_kg
            + st.ep_system_kg + st.refinery_kg + plant_kg;
        st.carried_ep_kg = if separate_ep {
            st.ep_system_kg * st.ep_ret_share
        } else if bv("carry_ep_home") {
            st.ep_system_kg
        } else {
            0.0
        };
        st.return_dry_kg = f(idx!("return_vehicle_dry_kg")) + st.carried_ep_kg;
        let o = tryf!(solve(
            g0, f(idx!("leo_cap")), isp, f(idx!("dv_out_m_s")), st.dv_ret_eff,
            st.hardware_est_kg - st.carried_ep_kg, st.return_dry_kg, tps, isru,
            st.structure_frac_eff, tank,
        ));
        st.cascade = Some(Cascade { o });
        let c = st.cascade.as_ref().unwrap();
        if !c.viable() {
            let Some(b0) = base else { return Ok(Exit::Refuse) };
            if !damp {
                return Ok(Exit::Refuse);
            }
            step *= 0.5;
            st.damped_here += 1;
            if step < DAMP_MIN_STEP {
                return Ok(Exit::Refuse);
            }
            if st.damped_here == 1 {
                pass_limit += DAMP_EXTRA_PASSES;
            }
            let t0 = tryf!(target);
            let v = blend(&b0, &t0, step);
            (st.power_system_kg, st.ep_system_kg, st.refinery_kg, st.isru_feed_kg,
             st.isru_prop_kg, st.stay_est_yr, st.containment_frac) =
                (v[0], v[1], v[2], v[3], v[4], v[5], v[6]);
            st.structure_frac_eff = sf + st.containment_frac;
            continue;
        }

        let mut new_ep_kg = 0.0;
        let mut new_ep_share = st.ep_ret_share;
        if is_electric && separate_ep {
            let (mo, mr) = c.props();
            let r = tryf!(ep_units(g0, mo, mr, c.k_ret(), c.r_ret(), tps, tank, isru, x));
            new_ep_kg = r.0;
            (st.ep_power_watts, st.ep_thrust_n, st.ep_thrust_yr) = (r.1, r.2, r.3);
            new_ep_share = r.4;
        } else if is_electric {
            let (mo, mr) = c.props();
            let r = tryf!(ep_stage(g0, mo, mr, x));
            new_ep_kg = r.0;
            (st.ep_power_watts, st.ep_thrust_n, st.ep_thrust_yr) = (r.1, r.2, r.3);
        }

        let mut trial_payload = py_min3(c.max_payload(), mineable,
                                        py_max(0.0, thr_cap - st.isru_feed_kg));
        if let Some(cap) = x.payload_cap {
            if trial_payload > cap {
                trial_payload = cap;
            }
        }
        st.trial_payload = Some(trial_payload);
        if trial_payload <= 0.0 {
            return Ok(Exit::Refuse);
        }
        let mut new_isru_feed = 0.0;
        let mut new_isru_prop = 0.0;
        if isru {
            let r_ret = c.r_ret();
            st.r_ret = Some(r_ret);
            new_isru_prop = (trial_payload + st.return_dry_kg
                             + st.structure_frac_eff * trial_payload)
                * (1.0 + tps) * (r_ret - 1.0);
            if bv("model_isru_feed_budget") {
                new_isru_prop *= c.k_ret();
            }
            new_isru_feed = new_isru_prop * f(idx!("isru_feed_per_kg_prop"));
            if new_isru_feed >= thr_cap || new_isru_feed >= mineable {
                if bv("model_isru_feed_budget") {
                    return Ok(Exit::RefitFeed(
                        trial_payload, new_isru_feed,
                        if beneficiate { target_ratio } else { 1.0 }));
                }
                return Ok(Exit::Refuse);
            }
        }

        if is_electric && bv("size_ep_on_flown_load") {
            let (mo, mr) = flown_prop(
                trial_payload, st.hardware_est_kg - st.carried_ep_kg, st.return_dry_kg,
                st.structure_frac_eff, tps, tank, c, isru);
            if separate_ep {
                // `_ep_units_kg(dict(cascade, **flown), ...)`: the flown
                // loads, the cascade's k_ret and r_ret
                let r = tryf!(ep_units(g0, mo, mr, c.k_ret(), c.r_ret(), tps, tank, isru, x));
                new_ep_kg = r.0;
                (st.ep_power_watts, st.ep_thrust_n, st.ep_thrust_yr) = (r.1, r.2, r.3);
                new_ep_share = r.4;
            } else {
                let r = tryf!(ep_stage(g0, mo, mr, x));
                new_ep_kg = r.0;
                (st.ep_power_watts, st.ep_thrust_n, st.ep_thrust_yr) = (r.1, r.2, r.3);
            }
        }

        let trial_feed = if beneficiate {
            py_min3(trial_payload * target_ratio,
                    py_max(0.0, thr_cap - new_isru_feed),
                    py_max(0.0, mineable - new_isru_feed))
        } else {
            trial_payload
        };
        // mining_duration_yr, then max(..., floor)
        let md = if mine_rate <= 0.0 {
            floor_yr
        } else {
            let dig_yr = tryf!(py_div(trial_feed + new_isru_feed, mine_rate * 365.25));
            py_max(floor_yr, dig_yr)
        };
        let trial_dur = py_max(md, floor_yr);

        let mut ppw = 0.0;
        if beneficiate || isru || bv("model_raw_excavation_power") {
            // processing_power_w
            let feed = trial_feed + new_isru_feed;
            let conc = if beneficiate { trial_payload } else { 0.0 };
            ppw = if trial_dur <= 0.0 {
                0.0
            } else {
                let e = f(idx!("dig_wh")) * py_max(feed, 0.0)
                    + f(idx!("benef_wh")) * py_max(conc, 0.0);
                tryf!(py_div(e, trial_dur * 365.25 * 24.0))
            };
        }
        let need_cargo_water = bv("model_water_liberation")
            || (bv("model_volatile_containment") && containment_per_kg > 0.0);
        let (trial_refine_wh, hold_water) = if bv("has_refinery") {
            match native {
                Some(nv) => {
                    st.knap_native += 1;
                    tryc!(nv.hold(trial_payload, trial_feed, beneficiate))
                }
                None => {
                    st.knap_callback += 1;
                    tryc!(call_hold_refining(hold_cb, trial_payload, trial_feed))
                }
            }
        } else {
            (0.0, None)   // `_hold_refining(None, ...)` is (0.0, None)
        };
        st.hold_water = Some(hold_water);
        let trial_cargo_water = if need_cargo_water {
            match hold_water {
                Some(w) => w,
                None => {
                    // _cargo_water_kg
                    if trial_payload <= 0.0 {
                        0.0
                    } else if beneficiate {
                        if !bv("has_phases") {
                            0.0
                        } else {
                            match native {
                                Some(nv) => {
                                    st.knap_native += 1;
                                    tryc!(nv.water(trial_payload, trial_feed))
                                }
                                None => {
                                    st.knap_callback += 1;
                                    tryc!(call_cargo_water(water_cb, trial_payload, trial_feed))
                                }
                            }
                        }
                    } else {
                        trial_payload * f(idx!("ice_frac"))
                    }
                }
            }
        } else {
            0.0
        };
        let mut new_containment_frac = 0.0;
        if bv("model_volatile_containment") && trial_payload > 0.0 {
            new_containment_frac = containment_per_kg
                * py_min(1.0, tryf!(py_div(trial_cargo_water, trial_payload)));
        }
        if trial_dur > 0.0 && bv("model_water_liberation") {
            let mut trial_water = if isru {
                new_isru_prop * f(idx!("isru_water_per_kg_prop"))
            } else {
                0.0
            };
            trial_water += trial_cargo_water;
            if trial_water > 0.0 {
                ppw += tryf!(py_div(f(idx!("water_wh")) * trial_water,
                                    trial_dur * 365.25 * 24.0));
            }
        }
        let mut new_refinery_kg = 0.0;
        if trial_refine_wh > 0.0 && trial_dur > 0.0 {
            ppw += tryf!(py_div(trial_refine_wh, trial_dur * 365.25 * 24.0));
            new_refinery_kg = tryf!(refinery_plant_kg(trial_payload, trial_dur,
                                                      f(idx!("refinery_rate"))));
        }
        let iproc = f(idx!("isru_process_wh_per_kg"));
        if iproc > 0.0 && trial_dur > 0.0 {
            ppw += tryf!(py_div(iproc * new_isru_prop, trial_dur * 365.25 * 24.0));
        }
        st.processing_power_watts = ppw;

        let new_power_kg;
        if ppw > 0.0 {
            if bv("power_is_rtg") && ppw > f(idx!("rtg_max_power_w")) {
                if bv("refit_rtg_ceiling") {
                    return Ok(Exit::RefitPlant(trial_payload, ppw, trial_dur));
                }
                return Ok(Exit::Refuse);
            }
            let pw = f(idx!("plant_w_per_kg"));
            new_power_kg = if pw > 0.0 { tryf!(py_div(ppw, pw)) } else { 0.0 };
        } else {
            new_power_kg = 0.0;
        }

        let new_stay_yr = trial_dur + window;
        let close = |n: f64, o: f64| (n - o).abs() <= 0.01 * py_max(n, 1.0);
        st.converged = close(new_power_kg, st.power_system_kg)
            && close(new_ep_kg, st.ep_system_kg)
            && close(new_isru_feed, st.isru_feed_kg)
            && close(new_stay_yr, st.stay_est_yr)
            && close(new_refinery_kg, st.refinery_kg)
            && (new_containment_frac - st.containment_frac).abs() <= 1e-4;
        let cur = [st.power_system_kg, st.ep_system_kg, st.refinery_kg, st.isru_feed_kg,
                   st.isru_prop_kg, st.stay_est_yr, st.containment_frac];
        let new = [new_power_kg, new_ep_kg, new_refinery_kg, new_isru_feed,
                   new_isru_prop, new_stay_yr, new_containment_frac];
        if damp || relax {
            base = Some(cur);
            target = Some(new);
        }
        let v = if st.converged || step == 1.0 {
            new
        } else {
            // Python would call _damp_blend(None, ...) and raise; unreachable
            // in practice (step < 1 only once damp or relax set base), but
            // never guessed at.
            let (Some(b0), Some(t0)) = (base, target) else { return Ok(Exit::Fallback) };
            blend(&b0, &t0, step)
        };
        (st.power_system_kg, st.ep_system_kg, st.refinery_kg, st.isru_feed_kg,
         st.isru_prop_kg, st.stay_est_yr, st.containment_frac) =
            (v[0], v[1], v[2], v[3], v[4], v[5], v[6]);
        st.structure_frac_eff = sf + st.containment_frac;
        st.ep_ret_share = new_ep_share;
        if st.converged {
            break;
        }
        if relax && st.damped_here == 0 {
            step = 0.5;
            st.damped_here += 1;
            pass_limit += DAMP_EXTRA_PASSES;
        }
    }
    Ok(Exit::Done)
}

#[pyclass(frozen)]
pub struct SizingLoop {
    g0: f64,
    unset: Py<PyAny>,
    fast: AtomicU64,
    slow: AtomicU64,
    knap_native: AtomicU64,
    knap_callback: AtomicU64,
}

type Inputs<'py> = (In, Bound<'py, PyAny>, Bound<'py, PyAny>, Option<Native>);

fn read_inputs<'py>(kw: &Bound<'py, PyDict>) -> PyResult<Option<Inputs<'py>>> {
    let mut x = In { f: [0.0; F_NAMES.len()], b: [false; B_NAMES.len()], payload_cap: None };
    let mut seen_f = [false; F_NAMES.len()];
    let mut seen_b = [false; B_NAMES.len()];
    let mut seen_cap = false;
    let mut hold = None;
    let mut water = None;
    let mut native = None;
    let mut ok = true;
    for (k, v) in kw.iter() {
        let name = k.downcast_exact::<PyString>()?.to_cow()?;
        let name: &str = &name;
        match slot(name) {
            Some(Slot::F(i, int_ok)) => {
                seen_f[i] = true;
                if let Ok(fl) = v.downcast_exact::<PyFloat>() {
                    x.f[i] = fl.value();
                } else if int_ok {
                    match exact_small_int(&v) {
                        Some(val) => x.f[i] = val,
                        None => ok = false,
                    }
                } else {
                    ok = false;
                }
            }
            Some(Slot::B(i)) => {
                seen_b[i] = true;
                match v.downcast_exact::<PyBool>() {
                    Ok(bb) => x.b[i] = bb.is_true(),
                    Err(_) => ok = false,
                }
            }
            Some(Slot::Cap) => {
                seen_cap = true;
                if !v.is_none() {
                    match v.downcast_exact::<PyFloat>() {
                        Ok(fl) => x.payload_cap = Some(fl.value()),
                        Err(_) => ok = false,
                    }
                }
            }
            Some(Slot::Hold) => hold = Some(v),
            Some(Slot::Water) => water = Some(v),
            // Optional; unreadable means the callbacks answer, not a fallback.
            Some(Slot::Cargo) => native = read_native(&v),
            // A misspelt or stale name is a programming error, not data.
            None => return Err(PyTypeError::new_err(format!("SizingLoop.run: unknown input {name:?}"))),
        }
    }
    let missing: Vec<&str> = F_NAMES.iter().zip(seen_f).filter(|(_, s)| !s).map(|(n, _)| *n)
        .chain(B_NAMES.iter().zip(seen_b).filter(|(_, s)| !s).map(|(n, _)| *n))
        .chain((!seen_cap).then_some(O_PAYLOAD_CAP))
        .chain(hold.is_none().then_some(O_HOLD_REFINING))
        .chain(water.is_none().then_some(O_CARGO_WATER))
        .collect();
    if !missing.is_empty() {
        return Err(PyTypeError::new_err(format!("SizingLoop.run: missing inputs {missing:?}")));
    }
    if !ok {
        return Ok(None);
    }
    Ok(Some((x, hold.unwrap(), water.unwrap(), native)))
}

#[pymethods]
impl SizingLoop {
    #[new]
    fn new(g0: f64, unset: Py<PyAny>, damp_min_step: f64, damp_extra_passes: u32) -> PyResult<Self> {
        if damp_min_step.to_bits() != DAMP_MIN_STEP.to_bits()
            || damp_extra_passes != DAMP_EXTRA_PASSES
        {
            return Err(PyTypeError::new_err(
                "SizingLoop: calc's _DAMP_MIN_STEP / _DAMP_EXTRA_PASSES differ from es_core's"));
        }
        Ok(SizingLoop { g0, unset, fast: AtomicU64::new(0), slow: AtomicU64::new(0),
                        knap_native: AtomicU64::new(0), knap_callback: AtomicU64::new(0) })
    }

    /// Names of the state tuple, in order.
    #[classattr]
    #[allow(non_snake_case)]
    fn STATE_NAMES() -> Vec<&'static str> {
        STATE_NAMES.to_vec()
    }
    #[classattr]
    #[allow(non_snake_case)]
    fn INPUT_NAMES() -> Vec<&'static str> {
        F_NAMES.iter().chain(B_NAMES.iter()).copied()
            .chain([O_PAYLOAD_CAP, O_HOLD_REFINING, O_CARGO_WATER, O_CARGO]).collect()
    }

    #[pyo3(signature = (**kwargs))]
    fn run<'py>(&self, py: Python<'py>, kwargs: Option<&Bound<'py, PyDict>>) -> PyResult<Bound<'py, PyTuple>> {
        let kw = kwargs.ok_or_else(|| PyTypeError::new_err("SizingLoop.run takes keywords"))?;
        let fallback = |s: &Self| {
            s.slow.fetch_add(1, Relaxed);
            PyTuple::new(py, [KIND_FALLBACK])
        };
        let Some((x, hold_cb, water_cb, native)) = read_inputs(kw)? else { return fallback(self) };
        let view = native.as_ref().map(NativeView::new);
        let mut st = State {
            power_system_kg: x.f[idx!("power_system_kg")],
            ep_system_kg: x.f[idx!("ep_system_kg")],
            refinery_kg: x.f[idx!("refinery_kg")],
            isru_feed_kg: x.f[idx!("isru_feed_kg")],
            isru_prop_kg: x.f[idx!("isru_prop_kg")],
            stay_est_yr: x.f[idx!("stay_est_yr")],
            containment_frac: x.f[idx!("containment_frac")],
            structure_frac_eff: x.f[idx!("structure_frac_eff")],
            ep_power_watts: x.f[idx!("ep_power_watts")],
            ep_thrust_n: x.f[idx!("ep_thrust_n")],
            ep_thrust_yr: x.f[idx!("ep_thrust_yr")],
            processing_power_watts: x.f[idx!("processing_power_watts")],
            boiloff_factor: x.f[idx!("boiloff_factor")],
            dv_ret_eff: x.f[idx!("dv_ret_eff")],
            converged: false,
            damped_here: 0,
            carried_ep_kg: 0.0,
            return_dry_kg: 0.0,
            hardware_est_kg: 0.0,
            cascade: None,
            trial_payload: None,
            r_ret: None,
            hold_water: None,
            ep_ret_share: x.f[idx!("ep_ret_share")],
            knap_native: 0,
            knap_callback: 0,
        };
        let exit = run_loop(self.g0, &x, &mut st, &hold_cb, &water_cb, view.as_ref())?;
        // knapsack evaluations are counted only for runs Rust answers, so a
        // run that falls back (and is redone in Python) counts for neither
        let knap = (st.knap_native, st.knap_callback);
        let count_knap = |s: &Self| {
            s.knap_native.fetch_add(knap.0, Relaxed);
            s.knap_callback.fetch_add(knap.1, Relaxed);
        };
        let (kind, args) = match exit {
            Exit::Fallback => return fallback(self),
            Exit::Refuse => {
                self.fast.fetch_add(1, Relaxed);
                count_knap(self);
                return PyTuple::new(py, [KIND_REFUSE]);
            }
            Exit::Done => (KIND_DONE, None),
            Exit::RefitFeed(a, b, c) => (KIND_REFIT_FEED, Some((a, b, c))),
            Exit::RefitPlant(a, b, c) => (KIND_REFIT_PLANT, Some((a, b, c))),
        };
        if st.has_nan() || args.map(|(a, b, c)| a.is_nan() || b.is_nan() || c.is_nan()).unwrap_or(false) {
            return fallback(self);
        }
        let unset = self.unset.bind(py);
        let opt = |v: Option<f64>| -> PyResult<Bound<'py, PyAny>> {
            Ok(match v {
                Some(f) => PyFloat::new(py, f).into_any(),
                None => unset.clone(),
            })
        };
        let cascade = match st.cascade {
            Some(c) => to_dict(py, c.o)?.into_any(),
            None => unset.clone(),
        };
        let hold_water = match st.hold_water {
            None => unset.clone(),
            Some(None) => py.None().into_bound(py),
            Some(Some(w)) => PyFloat::new(py, w).into_any(),
        };
        let fl = |v: f64| PyFloat::new(py, v).into_any();
        let state = PyTuple::new(py, [
            fl(st.power_system_kg), fl(st.ep_system_kg), fl(st.refinery_kg),
            fl(st.isru_feed_kg), fl(st.isru_prop_kg), fl(st.stay_est_yr),
            fl(st.containment_frac), fl(st.structure_frac_eff), fl(st.ep_power_watts),
            fl(st.ep_thrust_n), fl(st.ep_thrust_yr), fl(st.processing_power_watts),
            fl(st.boiloff_factor), fl(st.dv_ret_eff),
            PyBool::new(py, st.converged).to_owned().into_any(),
            st.damped_here.into_pyobject(py)?.into_any(),
            fl(st.carried_ep_kg), fl(st.return_dry_kg), fl(st.hardware_est_kg),
            cascade, opt(st.trial_payload)?, opt(st.r_ret)?, hold_water,
            fl(st.ep_ret_share),
        ])?;
        self.fast.fetch_add(1, Relaxed);
        count_knap(self);
        match args {
            None => PyTuple::new(py, [kind.into_pyobject(py)?.into_any(), state.into_any()]),
            Some((a, b, c)) => PyTuple::new(py, [
                kind.into_pyobject(py)?.into_any(), state.into_any(),
                PyTuple::new(py, [a, b, c])?.into_any(),
            ]),
        }
    }

    /// (loops answered in Rust, loops handed back to Python) since construction.
    fn counts(&self) -> (u64, u64) {
        (self.fast.load(Relaxed), self.slow.load(Relaxed))
    }

    /// (knapsack evaluations answered in Rust, evaluations that called back
    /// into Python), over the runs Rust answered, since construction.
    fn knapsack_counts(&self) -> (u64, u64) {
        (self.knap_native.load(Relaxed), self.knap_callback.load(Relaxed))
    }
}

#[cfg(test)]
mod slot_tests {
    use super::*;

    /// The generated match and the tables it was generated from agree on
    /// every name, both ways.
    #[test]
    fn slot_matches_tables() {
        for (i, n) in F_NAMES.iter().enumerate() {
            assert_eq!(slot(n), Some(Slot::F(i, F_INT_OK.contains(n))), "{n}");
        }
        for (i, n) in B_NAMES.iter().enumerate() {
            assert_eq!(slot(n), Some(Slot::B(i)), "{n}");
        }
        assert_eq!(slot(O_PAYLOAD_CAP), Some(Slot::Cap));
        assert_eq!(slot(O_HOLD_REFINING), Some(Slot::Hold));
        assert_eq!(slot(O_CARGO_WATER), Some(Slot::Water));
        assert_eq!(slot(O_CARGO), Some(Slot::Cargo));
        assert_eq!(slot("no_such_input"), None);
    }
}

// ── M3b of RATIO_SEARCH.md (master v1.94.0): the loop called from Rust ─────
// `evaluator.rs` builds the loop's inputs itself (M3a) and calls the loop
// here, with the starting state `SizingLoop.run` gives it; nothing else
// changes.  `Ran` is what the evaluator's exits read, and `state_py` the
// state in `SizingLoop.run`'s tuple, for the replay's comparison.

/// The loop's inputs from named values, every one `SizingLoop.run` requires;
/// None when a name is unknown or one is missing.
pub(crate) fn in_from_names(f: &[(&str, f64)], b: &[(&str, bool)], cap: Option<f64>) -> Option<In> {
    let mut x = In { f: [0.0; F_NAMES.len()], b: [false; B_NAMES.len()], payload_cap: cap };
    let mut seen_f = [false; F_NAMES.len()];
    let mut seen_b = [false; B_NAMES.len()];
    for (k, v) in f {
        match slot(k)? {
            Slot::F(i, _) => { x.f[i] = *v; seen_f[i] = true; }
            _ => return None,
        }
    }
    for (k, v) in b {
        match slot(k)? {
            Slot::B(i) => { x.b[i] = *v; seen_b[i] = true; }
            _ => return None,
        }
    }
    if seen_f.iter().all(|s| *s) && seen_b.iter().all(|s| *s) { Some(x) } else { None }
}

/// `in_from_names` over the frame's two lists of each kind (`to_loop`'s and
/// the passthrough), through a slot map computed once: the names come from
/// fixed lists, and matching each against `slot`'s table on every frame was
/// a tenth of a native search.  Each name is still checked against the map,
/// and any difference takes `in_from_names` itself.
pub(crate) fn in_from_parts(
    fs: [&[(&'static str, f64)]; 2], bs: [&[(&'static str, bool)]; 2], cap: Option<f64>,
) -> Option<In> {
    type Map = Option<(Vec<(&'static str, usize)>, Vec<(&'static str, usize)>)>;
    static IN_MAP: std::sync::OnceLock<Map> = std::sync::OnceLock::new();
    let map = IN_MAP.get_or_init(|| {
        let mut fm = Vec::new();
        let mut seen_f = [false; F_NAMES.len()];
        for (k, _) in fs[0].iter().chain(fs[1]) {
            match slot(k)? {
                Slot::F(i, _) => { fm.push((*k, i)); seen_f[i] = true; }
                _ => return None,
            }
        }
        let mut bm = Vec::new();
        let mut seen_b = [false; B_NAMES.len()];
        for (k, _) in bs[0].iter().chain(bs[1]) {
            match slot(k)? {
                Slot::B(i) => { bm.push((*k, i)); seen_b[i] = true; }
                _ => return None,
            }
        }
        if seen_f.iter().all(|s| *s) && seen_b.iter().all(|s| *s) { Some((fm, bm)) } else { None }
    });
    if let Some((fm, bm)) = map {
        if fm.len() == fs[0].len() + fs[1].len() && bm.len() == bs[0].len() + bs[1].len() {
            let mut x = In { f: [0.0; F_NAMES.len()], b: [false; B_NAMES.len()], payload_cap: cap };
            let mut ok = true;
            for ((k, v), (mk, i)) in fs[0].iter().chain(fs[1]).zip(fm) {
                if !crate::same(k, mk) { ok = false; break; }
                x.f[*i] = *v;
            }
            if ok {
                for ((k, v), (mk, i)) in bs[0].iter().chain(bs[1]).zip(bm) {
                    if !crate::same(k, mk) { ok = false; break; }
                    x.b[*i] = *v;
                }
            }
            if ok {
                return Some(x);
            }
        }
    }
    let f: Vec<(&str, f64)> = fs.concat();
    let b: Vec<(&str, bool)> = bs.concat();
    in_from_names(&f, &b, cap)
}

pub(crate) fn native_from(v: &Bound<'_, PyAny>) -> Option<Native> {
    read_native(v)
}

/// The loop's answer and the parts of its state the evaluator reads next.
pub(crate) struct Ran {
    pub kind: u8,
    pub args: Option<(f64, f64, f64)>,
    pub viable: bool,
    pub nan: bool,
    pub converged: bool,
    pub damped_here: u32,
    pub power_system_kg: f64,
    pub ep_system_kg: f64,
    pub refinery_kg: f64,
    pub isru_prop_kg: f64,
    pub stay_est_yr: f64,
    pub return_dry_kg: f64,
    pub structure_frac_eff: f64,
    // M3c1: what the first settle-up part reads
    pub isru_feed_kg: f64,
    pub trial_payload: Option<f64>,
    pub max_payload_kg: f64,
    pub r_ret: f64,
    pub r_out: f64,
    st: State,
}

pub(crate) fn run_native(
    g0: f64, x: &In, native: Option<&Native>,
    hold_cb: &Bound<'_, PyAny>, water_cb: &Bound<'_, PyAny>,
) -> PyResult<Ran> {
    let view = native.map(NativeView::new);
    let mut st = State {
        power_system_kg: x.f[idx!("power_system_kg")],
        ep_system_kg: x.f[idx!("ep_system_kg")],
        refinery_kg: x.f[idx!("refinery_kg")],
        isru_feed_kg: x.f[idx!("isru_feed_kg")],
        isru_prop_kg: x.f[idx!("isru_prop_kg")],
        stay_est_yr: x.f[idx!("stay_est_yr")],
        containment_frac: x.f[idx!("containment_frac")],
        structure_frac_eff: x.f[idx!("structure_frac_eff")],
        ep_power_watts: x.f[idx!("ep_power_watts")],
        ep_thrust_n: x.f[idx!("ep_thrust_n")],
        ep_thrust_yr: x.f[idx!("ep_thrust_yr")],
        processing_power_watts: x.f[idx!("processing_power_watts")],
        boiloff_factor: x.f[idx!("boiloff_factor")],
        dv_ret_eff: x.f[idx!("dv_ret_eff")],
        converged: false,
        damped_here: 0,
        carried_ep_kg: 0.0,
        return_dry_kg: 0.0,
        hardware_est_kg: 0.0,
        cascade: None,
        trial_payload: None,
        r_ret: None,
        hold_water: None,
        ep_ret_share: x.f[idx!("ep_ret_share")],
        knap_native: 0,
        knap_callback: 0,
    };
    let exit = run_loop(g0, x, &mut st, hold_cb, water_cb, view.as_ref())?;
    let (kind, args) = match exit {
        Exit::Fallback => (KIND_FALLBACK, None),
        Exit::Refuse => (KIND_REFUSE, None),
        Exit::Done => (KIND_DONE, None),
        Exit::RefitFeed(a, b, c) => (KIND_REFIT_FEED, Some((a, b, c))),
        Exit::RefitPlant(a, b, c) => (KIND_REFIT_PLANT, Some((a, b, c))),
    };
    let nan = st.has_nan() || args.map(|(a, b, c)| a.is_nan() || b.is_nan() || c.is_nan()).unwrap_or(false);
    Ok(Ran {
        kind, args, nan,
        viable: st.cascade.as_ref().map(|c| c.viable()).unwrap_or(false),
        converged: st.converged, damped_here: st.damped_here,
        power_system_kg: st.power_system_kg, ep_system_kg: st.ep_system_kg,
        refinery_kg: st.refinery_kg, isru_prop_kg: st.isru_prop_kg,
        stay_est_yr: st.stay_est_yr, return_dry_kg: st.return_dry_kg,
        structure_frac_eff: st.structure_frac_eff,
        isru_feed_kg: st.isru_feed_kg, trial_payload: st.trial_payload,
        max_payload_kg: st.cascade.as_ref().map(|c| c.max_payload()).unwrap_or(f64::NAN),
        r_ret: st.cascade.as_ref().map(|c| c.r_ret()).unwrap_or(f64::NAN),
        r_out: st.cascade.as_ref().map(|c| c.r_out()).unwrap_or(f64::NAN),
        st,
    })
}

/// `spacevalue.cargo.refinery_plant_kg`, for the evaluator's hardware total.
pub(crate) fn refinery_plant_kg_pub(hold_kg: f64, stay_yr: f64, rate: f64) -> Option<f64> {
    refinery_plant_kg(hold_kg, stay_yr, rate)
}

impl Ran {
    /// The state as `SizingLoop.run` hands it back, with `unset` for a local
    /// Python's loop would leave unassigned.
    pub(crate) fn state_py<'py>(self, py: Python<'py>, unset: &Bound<'py, PyAny>) -> PyResult<Bound<'py, PyTuple>> {
        let st = self.st;
        let opt = |v: Option<f64>| -> Bound<'py, PyAny> {
            match v { Some(f) => PyFloat::new(py, f).into_any(), None => unset.clone() }
        };
        let cascade = match st.cascade {
            Some(c) => to_dict(py, c.o)?.into_any(),
            None => unset.clone(),
        };
        let hold_water = match st.hold_water {
            None => unset.clone(),
            Some(None) => py.None().into_bound(py),
            Some(Some(w)) => PyFloat::new(py, w).into_any(),
        };
        let fl = |v: f64| PyFloat::new(py, v).into_any();
        PyTuple::new(py, [
            fl(st.power_system_kg), fl(st.ep_system_kg), fl(st.refinery_kg),
            fl(st.isru_feed_kg), fl(st.isru_prop_kg), fl(st.stay_est_yr),
            fl(st.containment_frac), fl(st.structure_frac_eff), fl(st.ep_power_watts),
            fl(st.ep_thrust_n), fl(st.ep_thrust_yr), fl(st.processing_power_watts),
            fl(st.boiloff_factor), fl(st.dv_ret_eff),
            PyBool::new(py, st.converged).to_owned().into_any(),
            st.damped_here.into_pyobject(py)?.into_any(),
            fl(st.carried_ep_kg), fl(st.return_dry_kg), fl(st.hardware_est_kg),
            cascade, opt(st.trial_payload), opt(st.r_ret), hold_water,
            fl(st.ep_ret_share),
        ])
    }
}

/// M3c2a: the containment settle's knapsack step at the payload flown --
/// `_hold_refining`, then `_cargo_water_kg` when the water is needed and the
/// hold did not answer it -- taken exactly as the loop takes it on each pass.
/// `(refine_wh, hold_water, cargo_water_kg)`; None hands back.
#[allow(clippy::too_many_arguments)]
pub(crate) fn hold_and_water(
    native: Option<&Native>, hold_cb: &Bound<'_, PyAny>, water_cb: &Bound<'_, PyAny>,
    has_refinery: bool, has_phases: bool, beneficiate: bool, need_cargo_water: bool,
    ice_frac: f64, p: f64, f: f64,
) -> PyResult<Option<(f64, Option<f64>, f64)>> {
    let view = native.map(NativeView::new);
    let (refine_wh, hold_water) = if has_refinery {
        match view.as_ref() {
            Some(nv) => match nv.hold(p, f, beneficiate)? { Some(v) => v, None => return Ok(None) },
            None => match call_hold_refining(hold_cb, p, f)? { Some(v) => v, None => return Ok(None) },
        }
    } else {
        (0.0, None)
    };
    let cargo_water = if need_cargo_water {
        match hold_water {
            Some(w) => w,
            None => {
                if p <= 0.0 {
                    0.0
                } else if beneficiate {
                    if !has_phases {
                        0.0
                    } else {
                        let w = match view.as_ref() {
                            Some(nv) => nv.water(p, f)?,
                            None => call_cargo_water(water_cb, p, f)?,
                        };
                        match w { Some(v) => v, None => return Ok(None) }
                    }
                } else {
                    p * ice_frac
                }
            }
        }
    } else {
        0.0
    };
    Ok(Some((refine_wh, hold_water, cargo_water)))
}

impl Ran {
    /// `float(cascade.get("k_ret", 1.0))`, `float(cascade.get("k_out", 1.0))`
    pub(crate) fn k_ret_out(&self) -> (f64, f64) {
        match &self.st.cascade {
            Some(c) => (c.k_ret(), c.k_out()),
            None => (1.0, 1.0),
        }
    }
    pub(crate) fn ep_ret_share(&self) -> f64 { self.st.ep_ret_share }
}

impl Ran {
    /// M3c2b: the loop's `dv_ret_eff`, and its electric stage's thrust and time
    pub(crate) fn dv_ret_eff(&self) -> f64 { self.st.dv_ret_eff }
    pub(crate) fn ep_thrust_n_yr(&self) -> (f64, f64) { (self.st.ep_thrust_n, self.st.ep_thrust_yr) }
    /// M3f: the loop's last `ep_power_watts`, which the cost prologue reads.
    pub(crate) fn ep_power_watts(&self) -> f64 { self.st.ep_power_watts }
}

/// M3d: `optimal_payload_mix(m_payload, feed_kg, phases, recovery)` on the
/// body's own phases, through spacevalue's crate.  `Some(None)` is the empty
/// load (zero value, no mix, no dominant phase); `None` hands back (the
/// Python raises, or a NaN in the answer).
#[allow(clippy::type_complexity)]
pub(crate) fn full_mix(native: &Native, p: f64, f: f64) -> Option<Option<(f64, f64, Vec<(String, f64)>, String, f64)>> {
    let nv = NativeView::new(native);
    match svc::optimal_payload_mix::<svc::CapsVec>(p, f, &nv.ordered, native.recovery, None, None, 0.0) {
        svc::MixOut::Full(None) => Some(None),
        svc::MixOut::Full(Some(m)) => {
            if m.value_usd.is_nan() || m.usd_per_kg.is_nan() || m.dominant_frac.is_nan()
                || m.mix_kg.iter().any(|(_, v)| v.is_nan())
            {
                return None;
            }
            Some(Some((m.value_usd, m.usd_per_kg,
                       m.mix_kg.iter().map(|(n, v)| (n.to_string(), *v)).collect(),
                       m.dominant_phase.to_string(), m.dominant_frac)))
        }
        _ => None,
    }
}
