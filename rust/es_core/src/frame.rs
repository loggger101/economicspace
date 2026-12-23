//! M3f of RATIO_SEARCH.md: one candidate's key, natively, end to end.
//!
//! `eval_frame` is `_evaluate_combo_at_ratio(key_only=True)` from the handles
//! to the key: M3a's loop inputs, the loop (M3b), the exits after it, the
//! settle-up (M3c), the delivered value and the mission shape (M3d), the cost
//! prologue and the programme choice (M3e).  Every repair Python makes by
//! calling itself again is a call of `eval_frame` here with the arguments
//! the section asked for:
//!   * a plain recursion returns the child's answer;
//!   * a tried one (`Next1::Try`) returns the child's answer when it is not
//!     None, else goes on with the continuation the section computed;
//!   * the relax pair evaluates both children and keeps the first maximum
//!     by `selection_key`, as `max(..., key=...)` does.
//! Anything a section could not reproduce hands the WHOLE candidate back by
//! reason, child frames included: Python then evaluates it from the top, so
//! a hand-back costs time and never a number.
//!
//! The inputs are the dicts calc's `_m3f_handles` builds (`run`, `body`,
//! `combo`, `extra`, `s1`, `s2`), parsed ONCE into `Parsed` by an
//! `M3fHandle` (calc 1.49.4: reading them on every frame was most of a
//! frame's cost), and per candidate the `cand` dict.  A child frame differs
//! from its parent only in its own arguments (`Args`).

use crate::{cost, evaluator, helpers, ladder, sizing};
use pyo3::exceptions::PyTypeError;
use pyo3::prelude::*;
use pyo3::types::{PyBool, PyDict, PyFloat, PyInt, PyList, PyTuple};

/// `_cand_key`'s fields.
#[derive(Clone, Copy, Debug)]
pub(crate) struct Key {
    pub profit: f64,
    pub gross: f64,
    pub total: f64,
    pub settle_repairs: i64,
    pub sizing_damped: i64,
    pub payload: f64,
    pub target_ratio: f64,
    pub beneficiate: bool,
    /// calc 1.49.16: the frame that priced it, by its own arguments, and
    /// whether a frame above it marks the answer `volume_fits = False`
    pub link: Args,
    pub unfit: bool,
}

/// A frame's own arguments: `payload_cap_kg`, `_repair_depth`,
/// `_damped_steps`, `_relax`, `_resize_load`, `_ep_layout`.
#[derive(Clone, Copy, Debug)]
pub(crate) struct Args {
    pub cap: Option<f64>,
    pub depth: i64,
    pub damped: i64,
    pub relax: Option<bool>,
    pub resize: bool,
    pub layout: u8,
}

impl Args {
    // `eval_frame_inner` hands every child its own layout, whatever is here
    fn of(r: &evaluator::Recurse) -> Args {
        Args { cap: r.0, depth: r.1, damped: r.2, relax: r.3, resize: r.4, layout: 0 }
    }
    /// A settle-up repair: `_solved_under` and its kin pass `_relax=None`.
    fn settle(r: &evaluator::Recurse) -> Args {
        Args { cap: r.0, depth: r.1, damped: r.2, relax: None, resize: r.4, layout: 0 }
    }
}

/// `Ok(Some(key))`, `Ok(None)` (Python returns None) or `Err(why)`.
pub(crate) type Ans = Result<Option<Key>, &'static str>;

/// The dicts a handle is parsed from.
pub(crate) struct Handles<'py> {
    pub run: Bound<'py, PyDict>,
    pub body: Bound<'py, PyDict>,
    pub combo: Bound<'py, PyDict>,
    pub extra: Bound<'py, PyDict>,
    pub s1: Bound<'py, PyDict>,
    pub s2: Bound<'py, PyDict>,
}

/// One event check 8 sees of a Python frame: a frame's non-None answer (its
/// payload and gross), or a ladder (`ladder::LadderTrace`).
#[derive(Debug, Clone)]
pub(crate) enum Ev {
    Solve(f64, f64),
    Ladder(ladder::LadderTrace),
}

/// Counters, per candidate, and check 8's trace when asked for.
#[derive(Default)]
pub(crate) struct Tally {
    pub frames: u64,
    pub trace: Option<Vec<Ev>>,
}

/// Python's recursion never runs longer than this in practice (the repairs
/// stop at `max_settle_repairs`); a frame past it hands back.
const MAX_FRAMES: u64 = 512;

/// calc's `_LOAD_RESIZE_TRIES`: how many smaller loads the resize tries.
pub(crate) const LOAD_RESIZE_TRIES: usize = 4;

pub(crate) fn selection_key(k: &Option<Key>, on_profit: bool) -> (f64, f64) {
    match k {
        None => (f64::NEG_INFINITY, f64::NEG_INFINITY),
        Some(k) => {
            // `float(result.get(...) or 0.0)`: a zero gross or total reads 0.0
            let gross = if k.gross == 0.0 { 0.0 } else { k.gross };
            let cost = if k.total == 0.0 { 0.0 } else { k.total };
            if on_profit {
                (0.0, k.profit)
            } else if k.profit > 0.0 {
                (1.0, k.profit)
            } else if gross <= 0.0 {
                (-1.0, -cost)
            } else {
                (0.0, -(cost / gross))
            }
        }
    }
}

/// calc's `_firm_key`, less its `selection_key`: an answer the last repair
/// rescued comes behind the rest in a choice made inside a repair.
fn firm(k: &Option<Key>, repair_depth: i64) -> bool {
    cfg!(feature = "planted_firm_defect")
        || repair_depth == 0
        || k.as_ref().is_some_and(|k| k.settle_repairs <= evaluator::EXACT_REPAIRS)
}

/// Everything a candidate reads that does not vary with it, parsed once from
/// the handles (calc 1.49.4, the second M3f round): the dict reads, the exact
/// type checks and the cargo table were most of a frame's cost.  A value that
/// is not of the type Python's arithmetic would see makes the whole handle
/// inexact, and every candidate on it hands back.
#[derive(Clone, Debug)]
pub(crate) struct Parsed {
    r: evaluator::Run,
    bd: evaluator::Body,
    c: evaluator::Combo,
    // the loop's passthrough keywords (`m3b_core`'s order) and the exits'
    pass_f: [(&'static str, f64); 7],
    pass_b: [(&'static str, bool); 9],
    relax_osc: bool,
    // L1: what a combo shares with its body's other combos is held once
    native: Option<std::sync::Arc<sizing::Native>>,
    hold_ben: std::sync::Arc<Py<PyAny>>,
    hold_raw: std::sync::Arc<Py<PyAny>>,
    water_ben: std::sync::Arc<Py<PyAny>>,
    water_raw: std::sync::Arc<Py<PyAny>>,
    // M3c1
    density_gcm3: Option<f64>,
    fairing_m3: f64,
    feed_budget: bool,
    reclose: bool,
    // M3c2a
    has_refinery: bool,
    has_phases: bool,
    water_lib: bool,
    contain: bool,
    carry_ep_home: bool,
    ice_frac: f64,
    rvd: f64,
    // M3c2b
    mhk: f64,
    mine_rate: f64,
    floor: f64,
    rtg_max: f64,
    raw_ex: bool,
    refit_rtg: bool,
    flown: bool,
    g0: f64,
    rtol: f64,
    rep_over: bool,
    liquid: bool,
    rho: f64,
    // M3d
    bulk_value: f64,
    max_dur: f64,
    synodic: f64,
    life_yr: f64,
    max_trips: f64,
    spf: f64,
    cargo_vol: bool,
    windows: bool,
    svc_life: bool,
    cal_cad: bool,
    trip_lim: bool,
    has_markets: bool,
    sell: bool,
    rel: bool,
    market_mode: String,
    dens5: std::sync::Arc<Vec<(String, f64)>>,
    phases5: std::sync::Arc<Vec<(String, f64, f64, f64, String)>>,
    /// `phases5` as the ladder reads it, (name, price), built once a handle (M7)
    phases2: std::sync::Arc<Vec<(String, f64)>>,
    relt: (f64, f64, f64, f64, f64),
    // M3e: the prologue's fixed keywords, parsed; the dials
    cin: Option<cost::In>,
    on_profit: bool,
    rated_on: bool,
    ep_w: f64,
    base_w: f64,
    oversize: f64,
    dials: helpers::ProgrammeDials,
    budget: bool,
    body_kg: Option<f64>,
    price_engineered_hold: bool,
    prune_dominated_rungs: bool,
    growth: bool,
    wave_clock: bool,
    bound_rel: f64,
    // M4: `evaluate_combo`'s own dials (None: not exact, `search` hands back)
    search: Option<Search>,
    // M5b: the combo bound's config reads (None: not exact, `bound` hands back)
    p1: crate::prefilter::P1,
    bound_applies: Option<bool>,
}

impl Parsed {
    /// `Ok(Ok(parsed))`, `Ok(Err(why))` when a value is not exact, or a
    /// TypeError naming a missing key (a handle built by another calc.py).
    pub(crate) fn from_dicts<'py>(h: &Handles<'py>) -> PyResult<Result<Parsed, &'static str>> {
        let get = |d: &Bound<'py, PyDict>, n: &str| -> PyResult<Bound<'py, PyAny>> {
            d.get_item(crate::pykey(d.py(), n))?.ok_or_else(|| PyTypeError::new_err(format!("m3f: missing {n:?}")))
        };
        let fx = |v: &Bound<'py, PyAny>| v.downcast_exact::<PyFloat>().ok().map(|f| f.value());
        let num = |v: &Bound<'py, PyAny>| -> Option<f64> {
            if let Ok(f) = v.downcast_exact::<PyFloat>() { return Some(f.value()); }
            let n: i64 = v.downcast_exact::<PyInt>().ok()?.extract().ok()?;
            if n.abs() < (1i64 << 53) { Some(n as f64) } else { None }
        };
        let bx = |v: &Bound<'py, PyAny>| v.downcast_exact::<PyBool>().ok().map(|b| b.is_true());
        let ix = |v: &Bound<'py, PyAny>| -> Option<i64> {
            let n: i64 = v.downcast_exact::<PyInt>().ok()?.extract().ok()?;
            if n.abs() < (1i64 << 53) { Some(n) } else { None }
        };
        macro_rules! nx { ($v:expr) => { match $v { Some(v) => v, None => return Ok(Err("not_exact")) } } }
        let Some((r, bd, c)) = crate::read_rbc(&h.run, &h.body, &h.combo)? else { return Ok(Err("not_exact")) };
        let e = |n: &str| get(&h.extra, n);
        let mut pass_f = [("", 0.0f64); 7];
        for (i, n) in ["ep_target_thrust_yr", "rtg_max_power_w", "mining_hardware_kg", "return_vehicle_dry_kg",
                       "station_keeping_floor_yr", "mine_rate_kg_per_day", "ice_frac"].into_iter().enumerate() {
            pass_f[i] = (n, nx!(num(&e(n)?)));
        }
        let mut pass_b = [("", false); 9];
        for (i, n) in ["carry_ep_home", "model_isru_feed_budget", "size_ep_on_flown_load",
                       "model_raw_excavation_power", "model_water_liberation", "model_volatile_containment",
                       "refit_rtg_ceiling", "has_refinery", "has_phases"].into_iter().enumerate() {
            pass_b[i] = (n, nx!(bx(&e(n)?)));
        }
        let pf = |n: &str| pass_f.iter().find(|(k, _)| crate::same(k, n)).map(|(_, v)| *v).unwrap_or(f64::NAN);
        let pb = |n: &str| pass_b.iter().find(|(k, _)| crate::same(k, n)).map(|(_, v)| *v).unwrap_or(false);
        let relax_osc = nx!(bx(&e("relax_oscillating_sizing")?));
        let native = sizing::native_from(&e("cargo")?).map(std::sync::Arc::new);
        let g1 = |n: &str| get(&h.s1, n);
        let dens = g1("density_gcm3")?;
        let density_gcm3 = if dens.is_none() { None } else { Some(nx!(fx(&dens))) };
        let g2 = |n: &str| get(&h.s2, n);
        let bk = g2("body_kg")?;
        let p = Parsed {
            hold_ben: std::sync::Arc::new(e("hold_refining_ben")?.unbind()),
            hold_raw: std::sync::Arc::new(e("hold_refining_raw")?.unbind()),
            water_ben: std::sync::Arc::new(e("cargo_water_ben")?.unbind()),
            water_raw: std::sync::Arc::new(e("cargo_water_raw")?.unbind()),
            density_gcm3,
            fairing_m3: nx!(fx(&g1("fairing_m3")?)),
            feed_budget: nx!(bx(&g1("model_isru_feed_budget")?)),
            reclose: nx!(bx(&g1("reclose_volume_capped_hold")?)),
            has_refinery: pb("has_refinery"), has_phases: pb("has_phases"),
            water_lib: pb("model_water_liberation"), contain: pb("model_volatile_containment"),
            carry_ep_home: pb("carry_ep_home"), ice_frac: pf("ice_frac"),
            rvd: pf("return_vehicle_dry_kg"),
            mhk: pf("mining_hardware_kg"), mine_rate: pf("mine_rate_kg_per_day"),
            floor: pf("station_keeping_floor_yr"), rtg_max: pf("rtg_max_power_w"),
            raw_ex: pb("model_raw_excavation_power"), refit_rtg: pb("refit_rtg_ceiling"),
            flown: pb("size_ep_on_flown_load"),
            g0: nx!(fx(&get(&h.run, "g0")?)),
            rtol: nx!(fx(&g1("launch_capacity_rtol")?)),
            rep_over: nx!(bx(&g1("repair_settled_overshoot")?)),
            liquid: nx!(bx(&g1("model_launch_liquid_volume")?)),
            rho: nx!(fx(&g1("density_kg_per_L")?)),
            bulk_value: nx!(fx(&g1("bulk_value_per_kg")?)),
            max_dur: nx!(fx(&g1("max_mission_duration_yr")?)),
            synodic: nx!(fx(&g1("synodic_yr")?)),
            life_yr: nx!(fx(&g1("life_yr")?)),
            max_trips: nx!(fx(&g1("max_trips_raw")?)),
            spf: nx!(fx(&g1("surplus_price_fraction")?)),
            cargo_vol: nx!(bx(&g1("model_cargo_volume")?)),
            windows: nx!(bx(&g1("model_launch_windows")?)),
            svc_life: nx!(bx(&g1("model_rig_service_life")?)),
            cal_cad: nx!(bx(&g1("model_rig_calendar_cadence")?)),
            trip_lim: nx!(bx(&g1("model_rig_trip_limit")?)),
            has_markets: nx!(bx(&g1("has_markets")?)),
            sell: nx!(bx(&g1("sell_surplus_at_discount")?)),
            rel: nx!(bx(&g1("model_reliability")?)),
            market_mode: g1("market_mode")?.extract()?,
            dens5: std::sync::Arc::new(g1("phase_density")?.extract()?),
            phases5: std::sync::Arc::new(g1("phases")?.extract()?),
            phases2: Default::default(),
            relt: g1("reliability")?.extract()?,
            cin: crate::cost_in(&h.s2)?,
            on_profit: nx!(bx(&g2("on_profit")?)),
            rated_on: nx!(bx(&g2("model_rated_array_cost")?)),
            ep_w: nx!(fx(&get(&h.body, "solar_w_per_kg")?)),
            base_w: nx!(fx(&get(&h.body, "ops")?.get_item(2)?)),
            oversize: nx!(fx(&g2("array_oversize_factor")?)),
            dials: helpers::ProgrammeDials {
                nre_amortization_missions: nx!(ix(&g2("nre_amortization_missions")?)),
                model_programme_calendar: nx!(bx(&g2("model_programme_calendar")?)),
                optimise_programme_scale: nx!(bx(&g2("optimise_programme_scale")?)),
                max_fleet_ships: nx!(ix(&g2("max_fleet_ships")?)),
                programme_search_steps: nx!(ix(&g2("programme_search_steps")?)),
                single_mission: false,
            },
            budget: nx!(bx(&g2("model_body_resource_budget")?)),
            body_kg: if bk.is_none() { None } else { Some(nx!(fx(&bk))) },
            price_engineered_hold: nx!(bx(&g2("price_engineered_hold")?)),
            prune_dominated_rungs: nx!(bx(&g2("prune_dominated_rungs")?)),
            growth: nx!(bx(&g2("model_reliability_growth")?)),
            wave_clock: nx!(bx(&g2("model_market_wave_clock")?)),
            bound_rel: nx!(fx(&g2("bound_rel")?)),
            search: Search::from_dict(&h.s2)?,
            p1: crate::prefilter::P1 {
                g0: r.g0, model_tank_mass: r.model_tank_mass,
                model_propellant_boiloff: r.model_propellant_boiloff,
                station_keeping_floor_yr: r.station_keeping_floor_yr,
                mining_hardware_kg: pf("mining_hardware_kg"),
                return_vehicle_dry_kg: pf("return_vehicle_dry_kg"),
                ep_target_thrust_yr: pf("ep_target_thrust_yr"),
            },
            bound_applies: bx(&g2("combo_bound_applies")?),
            r, bd, c, pass_f, pass_b, relax_osc, native,
        };
        let mut p = p;
        p.phases2 = std::sync::Arc::new(p.phases5.iter().map(|(n, _f, pr, _m, _k)| (n.clone(), *pr)).collect());
        Ok(Ok(p))
    }

    /// L1 of COMBO_LOOP.md: this body's handle for another (vehicle,
    /// propellant, ISRU) combo, as `from_dicts` would parse it from the same
    /// `run`, `body` and `extra` and the combo's `combo`, `s1` and `s2`.
    /// Those differ from this handle's in what `_m3f_combo_dicts` adds and in
    /// nothing else, so only that is parsed again: the combo (`read_combo`),
    /// `s1`'s fairing and propellant density, and `s2`'s cost inputs
    /// (`cost_in`, which reads the combo's four).  Everything else is this
    /// handle's, shared.
    pub(crate) fn with_combo<'py>(&self, combo: &Bound<'py, PyDict>, s1: &Bound<'py, PyDict>,
                                  s2: &Bound<'py, PyDict>) -> PyResult<Result<Parsed, &'static str>> {
        let get = |d: &Bound<'py, PyDict>, n: &str| -> PyResult<Bound<'py, PyAny>> {
            d.get_item(crate::pykey(d.py(), n))?.ok_or_else(|| PyTypeError::new_err(format!("m3f: missing {n:?}")))
        };
        let fx = |v: &Bound<'py, PyAny>| v.downcast_exact::<PyFloat>().ok().map(|f| f.value());
        macro_rules! nx { ($v:expr) => { match $v { Some(v) => v, None => return Ok(Err("not_exact")) } } }
        let Some(c) = crate::read_combo(combo)? else { return Ok(Err("not_exact")) };
        let fairing_m3 = nx!(fx(&get(s1, "fairing_m3")?));
        let rho = nx!(fx(&get(s1, "density_kg_per_L")?));
        let cin = crate::cost_in(s2)?;
        let mut p = self.clone();
        p.c = c;
        p.fairing_m3 = fairing_m3;
        p.rho = rho;
        p.cin = cin;
        Ok(Ok(p))
    }
}

/// One frame; with a trace, its non-None answer is recorded as Python's
/// `solve` wrapper in check 8 records every frame's (a parent returning its
/// child's answer is recorded twice, as there).
pub(crate) fn eval_frame(py: Python<'_>, p: &Parsed, x0: &evaluator::Cand, args: Args, t: &mut Tally) -> PyResult<Ans> {
    let ans = eval_frame_inner(py, p, x0, args, t)?;
    if let (Some(tr), Ok(Some(k))) = (t.trace.as_mut(), &ans) {
        tr.push(Ev::Solve(k.payload, k.gross));
    }
    Ok(ans)
}

/// The names `After` reads off the loop's inputs, in `get_f`'s order (M10).
const AFTER_F: [&str; 7] = ["mining_hardware_kg", "rtg_max_power_w", "station_keeping_floor_yr",
                            "throughput_cap_kg", "mineable_kg", "window_wait_yr", "isru_plant_rate"];

fn eval_frame_inner(py: Python<'_>, p: &Parsed, x0: &evaluator::Cand, args: Args, t: &mut Tally) -> PyResult<Ans> {
    t.frames += 1;
    if t.frames > MAX_FRAMES {
        return Ok(Err("depth"));
    }
    // a child frame differs from its parent only in its own arguments
    let recurse = |r: Args, t: &mut Tally| eval_frame(py, p, x0, Args { layout: args.layout, ..r }, t);
    if evaluator::splits_layout(&p.r, &p.c, &evaluator::Cand { layout: args.layout, ..*x0 }, p.flown) {
        // `search_ep_layout`: `max(..., key=selection_key)`, first maximum
        let mut best: Option<(Option<Key>, (f64, f64))> = None;
        for layout in [evaluator::FREE, evaluator::ONE, evaluator::TWO] {
            if cfg!(feature = "planted_layout_defect") && layout == evaluator::TWO {
                continue;
            }
            let k = match eval_frame(py, p, x0, Args { layout, ..args }, t)? {
                Ok(k) => k,
                Err(why) => return Ok(Err(why)),
            };
            let b = selection_key(&k, p.on_profit);
            if b.0.is_nan() || b.1.is_nan() {
                return Ok(Err("nan"));
            }
            if best.is_none_or(|(_, a)| if b.0 != a.0 { b.0 > a.0 } else { b.1 > a.1 }) {
                best = Some((k, b));
            }
        }
        return Ok(Ok(best.and_then(|(k, _)| k)));
    }
    let ben_arg = x0.beneficiate;
    // `if beneficiate is None: beneficiate = config.use_beneficiation`
    let ben = ben_arg.unwrap_or(p.r.use_beneficiation);
    // the knapsack callbacks close over `beneficiate`, so the handle carries both
    let (hold_cb, water_cb) = if ben { (&p.hold_ben, &p.water_ben) } else { (&p.hold_raw, &p.water_raw) };
    let (hold_cb, water_cb) = (hold_cb.bind(py), water_cb.bind(py));
    let mut x = *x0;
    x.relax = args.relax.unwrap_or(false);
    x.layout = args.layout;
    // M3a/M3b (`m3b_core`): the loop's inputs, the loop, the exits' inputs
    let li = match evaluator::to_loop(&p.r, &p.bd, &p.c, &x) {
        evaluator::Exit::Refuse => return Ok(Ok(None)),
        evaluator::Exit::HandBack(why) => return Ok(Err(why)),
        evaluator::Exit::Loop(li) => li,
    };
    let Some(input) = sizing::in_from_parts([&li.f, &p.pass_f], [&li.b, &p.pass_b], args.cap)
        else { return Ok(Err("loop_inputs")) };
    let ran = sizing::run_native(p.r.g0, &input, p.native.as_deref(), hold_cb, water_cb)?;
    // the first match in `to_loop`'s list, then the passthrough's
    let scan_f = |name: &str| li.f.iter().chain(p.pass_f.iter()).find(|(k, _)| crate::same(k, name))
        .map(|(_, v)| *v).unwrap_or(f64::NAN);
    // M10: `to_loop`'s list is one literal and the passthrough one array, so
    // each name's first place in the two is the same on every frame: found
    // once (`AFTER_AT`), checked by name on every read, scanned for otherwise
    static AFTER_AT: std::sync::OnceLock<[usize; AFTER_F.len()]> = std::sync::OnceLock::new();
    let at = AFTER_AT.get_or_init(|| {
        let mut at = [usize::MAX; AFTER_F.len()];
        for (j, n) in AFTER_F.iter().enumerate() {
            if let Some(i) = li.f.iter().chain(p.pass_f.iter()).position(|(k, _)| crate::same(k, n)) {
                at[j] = i;
            }
        }
        at
    });
    let get_f = |j: usize| {
        let name = AFTER_F[j];
        let i = at[j];
        let e = if i < li.f.len() { li.f.get(i) } else { p.pass_f.get(i.wrapping_sub(li.f.len())) };
        match e {
            Some((k, v)) if crate::same(k, name) => *v,
            _ => scan_f(name),
        }
    };
    let a = evaluator::After {
        relax_oscillating_sizing: p.relax_osc, repair_depth: args.depth, max_repairs: p.r.max_settle_repairs, damped_steps: args.damped,
        relax: args.relax, resize_load: args.resize, payload_cap: args.cap,
        mining_hardware_kg: get_f(0), rtg_max_power_w: get_f(1),
        station_keeping_floor_yr: get_f(2),
        throughput_cap_kg: get_f(3), mineable_kg: get_f(4),
        window_wait_yr: get_f(5), isru_plant_rate: get_f(6),
    };
    let on_profit = p.on_profit;

    // the exits after the loop
    match evaluator::after_loop(&ran, &a) {
        evaluator::Next::Refuse(_) => return Ok(Ok(None)),
        evaluator::Next::HandBack(why) => return Ok(Err(why)),
        evaluator::Next::Recurse(v) => {
            if v.len() == 1 {
                return recurse(Args::of(&v[0]), t);
            }
            // the relax pair: `max((a, b), key=_firm_key)`, first maximum
            let mut best: Option<Option<Key>> = None;
            for r in &v {
                let k = match recurse(Args::of(r), t)? {
                    Ok(k) => k,
                    Err(why) => return Ok(Err(why)),
                };
                let kk = selection_key(&k, on_profit);
                if kk.0.is_nan() || kk.1.is_nan() {
                    return Ok(Err("nan"));
                }
                best = Some(match best {
                    None => k,
                    Some(b) => {
                        let bk = selection_key(&b, on_profit);
                        let (kf, bf) = (firm(&k, args.depth), firm(&b, args.depth));
                        let gt = if kf != bf { kf } else if kk.0 != bk.0 { kk.0 > bk.0 } else { kk.1 > bk.1 };
                        if gt { k } else { b }
                    }
                });
            }
            return Ok(Ok(best.flatten()));
        }
        evaluator::Next::Continue { .. } => {}
    }

    let lf_scan = |n: &str| li.f.iter().find(|(k, _)| crate::same(k, n)).map(|(_, v)| *v);
    let lb_scan = |n: &str| li.b.iter().find(|(k, _)| crate::same(k, n)).map(|(_, v)| *v);
    // `to_loop`'s lists are fixed: read at the name's place when it is there
    let lf = |i: usize, n: &str| match li.f.get(i) { Some((k, v)) if crate::same(k, n) => Some(*v), _ => lf_scan(n) };
    let lb = |i: usize, n: &str| match li.b.get(i) { Some((k, v)) if crate::same(k, n) => Some(*v), _ => lb_scan(n) };
    // M3c1
    let (Some(isru), Some(beneficiate), Some(models_boiloff), Some(target_ratio)) =
        (lb(3, "isru"), lb(4, "beneficiate"), lb(1, "models_boiloff"), lf(25, "target_ratio")) else { return Ok(Err("m3a")) };
    let x1 = evaluator::Settle1 {
        density_gcm3: p.density_gcm3, fairing_m3: p.fairing_m3, throughput_cap_kg: a.throughput_cap_kg,
        mineable_kg: a.mineable_kg, isru, beneficiate, target_ratio, models_boiloff, payload_cap: a.payload_cap,
        repair_depth: a.repair_depth, damped_steps: a.damped_steps, resize_load: a.resize_load,
        model_isru_feed_budget: p.feed_budget, reclose_volume_capped_hold: p.reclose,
        isru_feed_kg: ran.isru_feed_kg, trial_payload: ran.trial_payload,
        return_dry_kg: ran.return_dry_kg, structure_frac_eff: ran.structure_frac_eff,
        damped_here: ran.damped_here as i64, max_payload_kg: ran.max_payload_kg,
        r_ret: ran.r_ret, r_out: ran.r_out,
    };
    let mut n1 = evaluator::settle1(&x1);
    let done = loop {
        match n1 {
            evaluator::Next1::Try(r, then, unfit) => {
                match recurse(Args::of(&r), t)? {
                    // an answer the last repair rescued does not stand in for
                    // the mission that goes on without this one (calc's `_exact`)
                    Ok(Some(k)) if k.settle_repairs <= evaluator::EXACT_REPAIRS =>
                        return Ok(Ok(Some(Key { unfit: k.unfit || unfit, ..k }))),
                    Ok(_) => n1 = *then,
                    Err(why) => return Ok(Err(why)),
                }
            }
            evaluator::Next1::Refuse => return Ok(Ok(None)),
            evaluator::Next1::HandBack(why) => return Ok(Err(why)),
            evaluator::Next1::Continue(d) => break d,
        }
    };
    let df = |n: &str| done.f.iter().find(|(k, _)| crate::same(k, n)).map(|(_, v)| *v).unwrap_or(f64::NAN);
    let m_payload = df("m_payload");
    let feed_kg = df("feed_kg");

    // M3c2a: the containment settle
    let Some(containment_per_kg) = lf(28, "containment_per_kg") else { return Ok(Err("m3a")) };
    let need = p.water_lib || (p.contain && containment_per_kg > 0.0);
    let Some((refine_wh, hold_water, cargo_water)) = sizing::hold_and_water(
        p.native.as_deref(), hold_cb, water_cb, p.has_refinery, p.has_phases,
        beneficiate, need, p.ice_frac, m_payload, feed_kg)? else { return Ok(Err("knapsack")) };
    let (k_ret, k_out) = ran.k_ret_out();
    let (Some(tps_frac), Some(tank_frac), Some(structure_frac), Some(fpp), Some(wpp), Some(separate_ep)) = (
        lf(5, "tps_frac"), lf(6, "tank_frac"), lf(7, "structure_frac"), lf(20, "isru_feed_per_kg_prop"),
        lf(21, "isru_water_per_kg_prop"), lb(0, "separate_ep")) else { return Ok(Err("m3a")) };
    let x2 = evaluator::Settle2a {
        m_payload, feed_kg, r_ret: df("r_ret"), k_ret, k_out, refine_wh, hold_water,
        cargo_water_kg: cargo_water, model_volatile_containment: p.contain, containment_per_kg,
        structure_frac, return_vehicle_dry_kg: p.rvd, ep_system_kg: ran.ep_system_kg,
        ep_ret_share: ran.ep_ret_share(), separate_ep, carry_ep_home: p.carry_ep_home, tps_frac, tank_frac,
        isru, isru_feed_per_kg_prop: fpp, isru_water_per_kg_prop: wpp,
        isru_prop_kg: ran.isru_prop_kg, isru_feed_kg: ran.isru_feed_kg,
        model_isru_feed_budget: p.feed_budget, throughput_cap_kg: a.throughput_cap_kg,
        mineable_kg: a.mineable_kg, return_dry_kg: ran.return_dry_kg,
        repair_depth: a.repair_depth, max_repairs: a.max_repairs, damped: a.damped_steps + ran.damped_here as i64,
        resize_load: a.resize_load,
    };
    let vals = match evaluator::settle2a(&x2) {
        evaluator::Next2::Refuse => return Ok(Ok(None)),
        evaluator::Next2::HandBack(why) => return Ok(Err(why)),
        evaluator::Next2::Recurse(r) => return recurse(Args::settle(&r), t),
        evaluator::Next2::Continue(vals, _hw) => vals,
    };
    let v2 = |n: &str| vals.iter().find(|(k, _)| crate::same(k, n)).map(|(_, v)| *v).unwrap_or(f64::NAN);

    // M3c2b: the plant settle
    let (Some(dig_wh), Some(benef_wh), Some(water_wh), Some(refinery_rate), Some(isru_plant_rate),
         Some(iproc), Some(plant_w), Some(isp), Some(dv_out), Some(leo_cap)) = (
        lf(26, "dig_wh"), lf(27, "benef_wh"), lf(29, "water_wh"), lf(24, "refinery_rate"), lf(23, "isru_plant_rate"),
        lf(22, "isru_process_wh_per_kg"), lf(30, "plant_w_per_kg"), lf(1, "isp_s_val"), lf(2, "dv_out_m_s"),
        lf(0, "leo_cap")) else { return Ok(Err("m3a")) };
    let (Some(rtg), Some(is_electric)) = (lb(5, "power_is_rtg"), lb(2, "is_electric")) else { return Ok(Err("m3a")) };
    let x3 = evaluator::Settle2b {
        m_payload, feed_kg, fairing_m3: p.fairing_m3, r_ret: df("r_ret"), r_out: df("r_out"),
        cargo_water_kg: v2("cargo_water_kg"), refine_wh: v2("refine_wh"),
        structure_frac_eff: v2("structure_frac_eff"), m_dry_return: v2("m_dry_return"),
        carried_ep_kg: v2("carried_ep_kg"), m_tps: v2("m_tps"), k_ret: v2("k_ret_c"),
        k_out: v2("k_out_c"), m_return_prop: v2("m_return_prop"),
        m_tank_return: v2("m_tank_return"), isru_prop_kg: v2("isru_prop_kg"),
        isru_feed_kg: v2("isru_feed_kg"), isru_water_kg: v2("isru_water_kg"),
        dig_wh, benef_wh, water_wh, refinery_rate, isru_plant_rate,
        isru_process_wh_per_kg: iproc, plant_w_per_kg: plant_w, power_is_rtg: rtg,
        isp_s_val: isp, dv_out_m_s: dv_out, dv_ret_eff: ran.dv_ret_eff(),
        tps_frac, tank_frac, leo_cap, is_electric, beneficiate, isru,
        ep_system_kg: ran.ep_system_kg, ep_thrust_n: ran.ep_thrust_n_yr().0,
        ep_thrust_yr: ran.ep_thrust_n_yr().1, mining_hardware_kg: p.mhk,
        mine_rate_kg_per_day: p.mine_rate, station_keeping_floor_yr: p.floor,
        model_raw_excavation_power: p.raw_ex, model_water_liberation: p.water_lib,
        rtg_max_power_w: p.rtg_max, refit_rtg_ceiling: p.refit_rtg,
        launch_capacity_rtol: p.rtol, repair_settled_overshoot: p.rep_over,
        model_launch_liquid_volume: p.liquid, size_ep_on_flown_load: p.flown,
        return_vehicle_dry_kg: p.rvd, density_kg_per_l: p.rho, g0: p.g0,
        repair_depth: a.repair_depth, max_repairs: a.max_repairs, damped: a.damped_steps + ran.damped_here as i64,
        resize_load: a.resize_load,
    };
    let vals3 = match evaluator::settle2b(&x3) {
        evaluator::Next2::Refuse => return Ok(Ok(None)),
        evaluator::Next2::HandBack(why) => return Ok(Err(why)),
        evaluator::Next2::Recurse(r) => return recurse(Args::settle(&r), t),
        evaluator::Next2::Continue(vals3, _) => vals3,
    };
    let v3 = |n: &str| vals3.iter().find(|(k, _)| crate::same(k, n)).map(|(_, v)| *v).unwrap_or(f64::NAN);

    // M3d: the delivered value and the mission shape
    let mix = if beneficiate && p.has_phases {
        match p.native.as_deref() {
            Some(nv) => sizing::full_mix(nv, m_payload, feed_kg),
            None => return Ok(Err("cargo")),
        }
    } else {
        Some(None)
    };
    let (Some(dv_out2), Some(is_el)) = (lf(2, "dv_out_m_s"), lb(2, "is_electric")) else { return Ok(Err("m3a")) };
    let mut x4 = evaluator::Shape {
        m_payload, feed_kg, beneficiate, has_phases: p.has_phases, mix,
        bulk_value_per_kg: p.bulk_value, bulk_density_kg_per_l: df("bulk_density_kg_per_L"),
        usable_return_m3: df("usable_return_m3"), return_volume_m3: df("return_volume_m3"),
        model_cargo_volume: p.cargo_vol, phase_density: &p.dens5,
        mining_yr: v3("mining_yr"), window_wait_yr: a.window_wait_yr,
        dv_out_m_s: dv_out2, dv_ret_m_s: li.dv_ret_m_s, is_electric: is_el,
        ep_thrust_yr: v3("ep_thrust_yr"), max_mission_duration_yr: p.max_dur,
        model_launch_windows: p.windows, synodic_yr: p.synodic,
        model_rig_service_life: p.svc_life, life_yr: p.life_yr, max_trips_raw: p.max_trips,
        model_rig_calendar_cadence: p.cal_cad, model_rig_trip_limit: p.trip_lim,
        market_mode: &p.market_mode, has_markets: p.has_markets,
        sell_surplus_at_discount: p.sell, surplus_price_fraction: p.spf,
        phases: &p.phases5, model_reliability: p.rel,
        reliability: p.relt, repair_depth: a.repair_depth, max_repairs: a.max_repairs,
        damped: a.damped_steps + ran.damped_here as i64, resize_load: a.resize_load,
    };
    let mut sh = match evaluator::shape(&mut x4) {
        evaluator::Next3::Refuse => return Ok(Ok(None)),
        evaluator::Next3::HandBack(why) => return Ok(Err(why)),
        // the phase-density volume cap: Python marks this answer as not fitting
        evaluator::Next3::Recurse(r) => return Ok(recurse(Args::settle(&r), t)?.map(|k| k.map(|k| Key { unfit: true, ..k }))),
        evaluator::Next3::Continue(sh) => sh,
    };
    // M7: moved into the ladder's input below rather than cloned; nothing
    // else reads them off `sh`
    let sale_terms = std::mem::take(&mut sh.sale_terms);
    let payload_mix = std::mem::take(&mut sh.payload_mix);
    let sf = |n: &str| sh.f.iter().find(|(k, _)| crate::same(k, n)).map(|(_, v)| *v);
    let sb = |n: &str| sh.b.iter().find(|(k, _)| crate::same(k, n)).map(|(_, v)| *v);

    // M3e: the cost prologue, the programme choice and the key
    let Some(rig) = sh.rig_trips else { return Ok(Err("rig_trips")) };
    let (Some(mission_duration_yr), Some(stay_yr), Some(cadence_yr), Some(gross_base),
         Some(p_launch), Some(p_cruise), Some(p_first), Some(rel_alpha), Some(p_mature),
         Some(surplus_frac)) = (
        sf("mission_duration_yr"), sf("stay_yr"), sf("cadence_yr"), sf("gross_base"),
        sf("p_launch"), sf("p_cruise"), sf("p_first"), sf("rel_alpha"), sf("p_mature"),
        sf("surplus_frac")) else { return Ok(Err("m3d")) };
    let (Some(capacity_applies), Some(saturation_applies)) = (sb("capacity_applies"), sb("saturation_applies"))
        else { return Ok(Err("m3d")) };
    // `cost_in` over the fixed keywords with this frame's set, as a dict
    // would carry them: an int slot past 2**53 is not exact
    let Some(mut cin) = p.cin else { return Ok(Err("prologue_inputs")) };
    let big = |n: i64| n.abs() >= (1i64 << 53);
    if big(rig.0) || big(rig.1) || rig.2.is_some_and(big) {
        return Ok(Err("prologue_inputs"));
    }
    cin.m_launch = v3("m_launch");
    cin.m_outbound_prop = v3("m_outbound_prop");
    cin.m_return_prop = v2("m_return_prop");
    cin.refinery_kg = v3("refinery_kg");
    cin.isru_plant_kg = v3("isru_plant_kg");
    cin.m_dry_return = v2("m_dry_return");
    cin.m_tank_return = v2("m_tank_return");
    cin.m_tank_outbound = v3("m_tank_outbound");
    cin.m_tps = v2("m_tps");
    cin.m_at_asteroid_strict = Some(v3("m_at_asteroid"));
    cin.m_tank_outbound_strict = Some(v3("m_tank_outbound"));
    cin.mission_duration_yr = mission_duration_yr;
    cin.processing_power_w = v3("processing_power_watts");
    cin.stay_yr = stay_yr;
    cin.ep_power_w = ran.ep_power_watts();
    cin.cadence_yr = Some(cadence_yr);
    cin.isru_return = isru;
    cin.power_is_rtg = rtg;
    cin.rig_trips = (rig.0, rig.1, rig.2);
    // the rated-array factors (calc 8173-8177): `base_w_per_kg` is `ctx.ops[2]`
    let (mut plant_rated, mut ep_rated) = (1.0f64, 1.0f64);
    if p.rated_on && p.ep_w > 0.0 {
        ep_rated = p.base_w / p.ep_w;
        if !rtg {
            plant_rated = ep_rated * p.oversize;
        }
    }
    cin.plant_rated_per_w = plant_rated;
    cin.ep_rated_per_w = ep_rated;
    let Some(out) = cost::prologue(&cin) else { return Ok(Err("prologue")) };
    let pro = ladder::Pro::from_out(&out);
    let x = ladder::ProgIn {
        dials: helpers::ProgrammeDials { single_mission: sh.market_mode == "single_mission", ..p.dials },
        model_body_resource_budget: p.budget, body_kg: p.body_kg,
        feed_kg, isru_feed_kg: v2("isru_feed_kg"), resize_load: a.resize_load,
        capacity_applies, saturation_applies, gross_base, m_payload,
        sale_terms, payload_mix,
        phases: p.phases2.clone(),
        beneficiate, price_engineered_hold: p.price_engineered_hold,
        prune_dominated_rungs: p.prune_dominated_rungs, on_profit,
        mission_duration_yr, cadence_yr, p_launch, p_cruise, p_first, rel_alpha, p_mature,
        model_reliability: p.rel, model_reliability_growth: p.growth,
        model_market_wave_clock: p.wave_clock,
        surplus_frac, bound_rel: p.bound_rel,
    };
    let mut lt = ladder::LadderTrace::default();
    let kn = ladder::key_native(&x, &pro, t.trace.as_ref().map(|_| &mut lt));
    if let (Some(tr), ladder::KeyNext::Key(..)) = (t.trace.as_mut(), &kn) {
        // Python prices the ceiling and runs the ladder only on this path
        tr.push(Ev::Ladder(lt));
    }
    match kn {
        ladder::KeyNext::Resize(over) => {
            // calc 1.49.4: `_refit_to_feed_budget(m_payload, isru_feed_kg,
            // target_ratio if beneficiate else 1.0, body_kg / n * (1.0 - 1e-9),
            // False)` for a spread of the rungs the body cannot feed, then
            // `max([_solved_again(payload_cap_kg, _repair_depth, _relax, False)]
            // + loads, key=_firm_key)`: the loads are evaluated first, and
            // the first maximum wins
            let Some(body_kg) = p.body_kg else { return Ok(Err("body_mass")) };
            let damped = a.damped_steps + ran.damped_here as i64;
            let fpp = if beneficiate { target_ratio } else { 1.0 };
            let (fuel, sfe, dry) = (v2("isru_feed_kg"), v2("structure_frac_eff"), ran.return_dry_kg);
            let step = std::cmp::max(1, over.len() / LOAD_RESIZE_TRIES);
            let mut cands: Vec<Option<Key>> = Vec::with_capacity(1 + over.len());
            let mut loads: Vec<Option<Key>> = Vec::new();
            for &n in over.iter().step_by(step) {
                let budget = body_kg / n as f64 * (1.0 - 1e-9);
                let den1 = m_payload * (1.0 + sfe) + dry;
                if den1 == 0.0 {
                    return Ok(Err("zero_div"));
                }
                let per_load = fuel / den1;
                let den2 = fpp + per_load * (1.0 + sfe);
                if den2 == 0.0 {
                    return Ok(Err("zero_div"));
                }
                let cap = (budget - per_load * dry) / den2;
                let k = if !(0.0 < cap && cap < m_payload) || a.repair_depth >= a.max_repairs {
                    None
                } else {
                    match recurse(Args { cap: Some(cap * evaluator::aim(a.repair_depth)), depth: a.repair_depth + 1, damped, relax: None, resize: false, layout: 0 }, t)? {
                        Ok(k) => k,
                        Err(why) => return Ok(Err(why)),
                    }
                };
                loads.push(k);
            }
            let again = match recurse(Args { cap: a.payload_cap, depth: a.repair_depth, damped, relax: a.relax, resize: false, layout: 0 }, t)? {
                Ok(k) => k,
                Err(why) => return Ok(Err(why)),
            };
            cands.push(again);
            cands.extend(loads);
            let mut best: Option<Key> = None;
            let mut best_k = (0.0f64, 0.0f64);
            let mut best_f = false;
            for (i, k) in cands.into_iter().enumerate() {
                let kk = selection_key(&k, on_profit);
                if kk.0.is_nan() || kk.1.is_nan() {
                    return Ok(Err("nan"));
                }
                let kf = firm(&k, args.depth);
                if i == 0 || (if kf != best_f { kf } else if kk.0 != best_k.0 { kk.0 > best_k.0 } else { kk.1 > best_k.1 }) {
                    best = k;
                    best_k = kk;
                    best_f = kf;
                }
            }
            Ok(Ok(best))
        }
        ladder::KeyNext::Refuse => Ok(Ok(None)),
        ladder::KeyNext::HandBack(why) => Ok(Err(why)),
        ladder::KeyNext::Key(total, gross, _n, _f, _w, _priced) => Ok(Ok(Some(Key {
            profit: gross - total, gross, total, settle_repairs: a.repair_depth,
            sizing_damped: a.damped_steps + ran.damped_here as i64, payload: m_payload,
            target_ratio, beneficiate, link: args, unfit: false,
        }))),
    }
}

/// One (vehicle, propellant, ISRU) combo of one body, parsed: what calc's
/// search evaluates each of its candidates on (calc 1.49.4).
/// `M3fHandle(run, body, combo, extra, s1, s2)`; `.key(cand, cap=None,
/// depth=0, damped=0, relax=None, resize=True, trace=False)` answers as
/// `es_core.m3f_key` does.
#[pyclass(frozen, module = "es_core")]
pub(crate) struct M3fHandle {
    p: Result<Parsed, &'static str>,
}

impl M3fHandle {
    pub(crate) fn from_dicts(h: &Handles<'_>) -> PyResult<M3fHandle> {
        Ok(M3fHandle { p: Parsed::from_dicts(h)? })
    }

    /// The candidate `cand` (its own arguments and `layout`, as `read_cand` reads them)
    /// with the frame arguments given, as a Python answer.
    pub(crate) fn answer<'py>(&self, py: Python<'py>, cand: &Bound<'py, PyDict>, args: Args, trace: bool) -> PyResult<Bound<'py, PyAny>> {
        let mut t = Tally { frames: 0, trace: if trace { Some(Vec::new()) } else { None } };
        let ans: Ans = match (&self.p, crate::read_cand(cand)?) {
            (Err(why), _) => { t.frames = 1; Err(why) }
            (Ok(_), None) => { t.frames = 1; Err("not_exact") }
            (Ok(p), Some(x)) => eval_frame(py, p, &x, Args { layout: x.layout, ..args }, &mut t)?,
        };
        render(py, ans, t.frames, t.trace)
    }

    /// M4: `evaluate_combo(key_only=True)` for the candidate's other
    /// arguments in `cand` (its ratio and `beneficiate` are the search's).
    pub(crate) fn search_answer<'py>(&self, py: Python<'py>, cand: &Bound<'py, PyDict>, trace: bool) -> PyResult<Bound<'py, PyAny>> {
        let t = Tally { frames: 0, trace: if trace { Some(Vec::new()) } else { None } };
        let (ans, n, tr) = match (&self.p, crate::read_cand(cand)?) {
            (Err(why), _) => (Err(*why), 0, None),
            (Ok(_), None) => (Err("not_exact"), 0, None),
            (Ok(p), Some(x)) => match &p.search {
                None => (Err("not_exact"), 0, None),
                Some(sp) => {
                    let mut sv = Solver { py, p, x, t, candidates: 0 };
                    let a = search(&mut sv, sp)?;
                    (a, sv.candidates, sv.t.trace)
                }
            },
        };
        render(py, ans, n, tr)
    }
}

/// An answer as Python reads it: ("key", {...}, n), ("none", n) or
/// ("handback", why, n), `n` the frames (or, for a search, the candidates)
/// Rust evaluated.  With a trace, a "key" or "none" answer carries check 8's
/// events last: ("solve", payload, gross) or ("ladder", ceiling or None,
/// [rung totals], [capped sale values]), in the order the frames finished.
/// A hand-back carries none: Python evaluates it again, wrappers and all.
fn render<'py>(py: Python<'py>, ans: Ans, n: u64, trace: Option<Vec<Ev>>) -> PyResult<Bound<'py, PyAny>> {
    let s = |v: &str| -> PyResult<Bound<'py, PyAny>> { Ok(v.into_pyobject(py)?.into_any()) };
    let nf = n.into_pyobject(py)?.into_any();
    let ev = match (trace, &ans) {
        (Some(tr), Ok(_)) => {
            let l = PyList::empty(py);
            for e in tr {
                match e {
                    Ev::Solve(pl, g) => l.append((s("solve")?, pl, g))?,
                    Ev::Ladder(lt) => l.append((s("ladder")?, lt.ceiling,
                                                PyList::new(py, lt.rungs)?, PyList::new(py, lt.sales)?))?,
                }
            }
            Some(l.into_any())
        }
        _ => None,
    };
    Ok(match ans {
        Err(why) => PyTuple::new(py, [s("handback")?, s(why)?, nf])?.into_any(),
        Ok(None) => match ev {
            Some(e) => PyTuple::new(py, [s("none")?, nf, e])?.into_any(),
            None => PyTuple::new(py, [s("none")?, nf])?.into_any(),
        },
        Ok(Some(k)) => {
            let d = key_dict(py, &k)?;
            match ev {
                Some(e) => PyTuple::new(py, [s("key")?, d.into_any(), nf, e])?.into_any(),
                None => PyTuple::new(py, [s("key")?, d.into_any(), nf])?.into_any(),
            }
        }
    })
}

/// A key as Python reads it (`render`'s, and L2's winner).
pub(crate) fn key_dict<'py>(py: Python<'py>, k: &Key) -> PyResult<Bound<'py, PyDict>> {
    let d = PyDict::new(py);
    #[cfg(feature = "planted_sec_m3f")]
    let k = &Key { payload: f64::from_bits(k.payload.to_bits() ^ 1), ..*k };
    d.set_item("profit_usd", k.profit)?;
    d.set_item("gross_value_usd", k.gross)?;
    d.set_item("total_cost_usd", k.total)?;
    d.set_item("settle_repairs", k.settle_repairs)?;
    d.set_item("sizing_damped", k.sizing_damped)?;
    d.set_item("max_payload_kg", k.payload)?;
    d.set_item("_target_ratio", k.target_ratio)?;
    d.set_item("_beneficiate", k.beneficiate)?;
    Ok(d)
}

/// The winner's key with `_link`, the arguments of the frame that priced it:
/// (`payload_cap_kg`, `_repair_depth`, `_damped_steps`, `_relax`,
/// `_resize_load`, unfit, `_ep_layout`).  calc evaluates that frame, not the chain above it.
pub(crate) fn linked_dict<'py>(py: Python<'py>, k: &Key) -> PyResult<Bound<'py, PyDict>> {
    let d = key_dict(py, k)?;
    let l = &k.link;
    // the plant: the mark `_check_winner` cannot see is lost
    let unfit = k.unfit && !cfg!(feature = "planted_link_defect");
    let layout = match l.layout { evaluator::ONE => Some("one"), evaluator::TWO => Some("two"), evaluator::FREE => Some("free"), _ => None };
    d.set_item("_link", (l.cap, l.depth, l.damped, l.relax, l.resize, unfit, layout))?;
    Ok(d)
}

/// What a combo adds to a body's handle that no body changes: calc's
/// `_m3f_combo_static`, parsed once a run (calc 1.49.15).  `with_combo` reads
/// the same entries out of the whole dicts.
pub(crate) struct ComboPrep {
    c: evaluator::Combo,
    fairing_m3: f64,
    rho: f64,
    usd_per_kg_to_leo: f64,
    tanker_flights: i64,
    list_price_usd: f64,
    cost_per_kg_prop: f64,
}

impl ComboPrep {
    /// `(combo, s1's own, s2's own)`; None where a value is not exact, whose
    /// handles Python builds.
    pub(crate) fn read<'py>(combo: &Bound<'py, PyDict>, s1: &Bound<'py, PyDict>, s2: &Bound<'py, PyDict>) -> PyResult<Option<Self>> {
        let get = |d: &Bound<'py, PyDict>, n: &str| -> PyResult<Option<f64>> {
            let v = d.get_item(n)?.ok_or_else(|| PyTypeError::new_err(format!("ComboPrep: missing {n:?}")))?;
            Ok(v.downcast_exact::<PyFloat>().ok().map(|f| f.value()))
        };
        macro_rules! f { ($d:expr, $n:expr) => { match get($d, $n)? { Some(v) => v, None => return Ok(None) } } }
        let Some(c) = crate::read_combo(combo)? else { return Ok(None) };
        // `cost_in`'s reading of an int: exact, and under 2**53
        let t = s2.get_item("tanker_flights")?.ok_or_else(|| PyTypeError::new_err("ComboPrep: missing tanker_flights"))?;
        let Some(tanker_flights) = t.downcast_exact::<PyInt>().ok().and_then(|n| n.extract::<i64>().ok())
            .filter(|n| n.abs() < (1i64 << 53)) else { return Ok(None) };
        let usd_per_kg_to_leo = f!(s2, "usd_per_kg_to_leo");
        #[cfg(feature = "planted_prep_defect")]
        let usd_per_kg_to_leo = f64::from_bits(usd_per_kg_to_leo.to_bits() + 1);
        Ok(Some(ComboPrep {
            c, fairing_m3: f!(s1, "fairing_m3"), rho: f!(s1, "density_kg_per_L"), usd_per_kg_to_leo,
            tanker_flights, list_price_usd: f!(s2, "list_price_usd"), cost_per_kg_prop: f!(s2, "cost_per_kg_prop"),
        }))
    }
}

impl M3fHandle {
    /// This body's handle for another combo, from its prep: `with_combo`
    /// without the dicts.  None (Python builds it) when this handle or its
    /// cost inputs did not parse.
    pub(crate) fn derive(&self, prep: &ComboPrep, isru_ratio: Option<f64>) -> Option<M3fHandle> {
        let base = self.p.as_ref().ok()?;
        let mut cin = base.cin?;
        cin.usd_per_kg_to_leo = prep.usd_per_kg_to_leo;
        cin.tanker_flights = prep.tanker_flights;
        cin.list_price_usd = prep.list_price_usd;
        cin.cost_per_kg_prop = prep.cost_per_kg_prop;
        let mut p = base.clone();
        p.c = prep.c.clone();
        p.c.isru_ratio = isru_ratio;
        p.fairing_m3 = prep.fairing_m3;
        p.rho = prep.rho;
        p.cin = Some(cin);
        Some(M3fHandle { p: Ok(p) })
    }

    /// calc 1.49.17: this run's handle for another body, `from_dicts` parsing
    /// only what `_m3f_body_dicts` reads off the body.  `t` is calc's
    /// `_native_body` tuple; `markets` maps a phase to its (ceiling, market).
    /// None (Python builds the body's handles) where a value is not exact.
    fn body_of(&self, t: &Bound<'_, PyTuple>, markets: &Bound<'_, PyDict>) -> PyResult<Option<Parsed>> {
        let Ok(base) = self.p.as_ref() else { return Ok(None) };
        if t.len() != 17 {
            return Err(PyTypeError::new_err("M3fHandle.with_body: 17 values"));
        }
        macro_rules! f { ($i:expr) => { match t.get_item($i)?.downcast_exact::<PyFloat>() { Ok(v) => v.value(), Err(_) => return Ok(None) } } }
        macro_rules! fo { ($i:expr) => { { let v = t.get_item($i)?; if v.is_none() { None } else { Some(f!($i)) } } } }
        let cargo = t.get_item(7)?;
        let cargo_t = cargo.downcast_exact::<PyTuple>()?;
        let has_refinery = !cargo_t.get_item(0)?.is_none();
        let phases = cargo_t.get_item(1)?;
        let phases = phases.downcast_exact::<PyList>()?;
        let mut p5 = Vec::with_capacity(phases.len());
        for it in phases.iter() {
            let (n, fr, pr): (Bound<'_, PyAny>, f64, f64) = it.extract()?;
            let Some(m) = markets.get_item(&n)? else { return Ok(None) };
            let (kg, key): (f64, String) = m.extract()?;
            p5.push((n.extract::<String>()?, fr, pr, kg, key));
        }
        let mut p = base.clone();
        p.bd.mineable_kg = f!(0);
        p.bd.throughput_cap_kg = f!(1);
        p.bd.structure_frac = f!(2);
        p.bd.window_wait_yr = f!(3);
        p.bd.solar_w_per_kg = f!(4);
        p.ep_w = p.bd.solar_w_per_kg;
        p.bd.plant_w_per_kg_solar = f!(5);
        p.bd.has_refinery = has_refinery;
        p.has_refinery = has_refinery;
        p.has_phases = !p5.is_empty();
        p.ice_frac = f!(6);
        for (k, v) in p.pass_f.iter_mut() {
            if *k == "ice_frac" { *v = p.ice_frac; }
        }
        for (k, v) in p.pass_b.iter_mut() {
            if *k == "has_refinery" { *v = has_refinery; }
            if *k == "has_phases" { *v = !p5.is_empty(); }
        }
        p.native = sizing::native_from(&cargo).map(std::sync::Arc::new);
        p.density_gcm3 = fo!(8);
        p.bulk_value = f!(9);
        // the plant: every body keeps the first one's synodic period
        let synodic = f!(10);
        if !cfg!(feature = "planted_body_defect") { p.synodic = synodic; }
        p.oversize = f!(11);
        p.body_kg = fo!(12);
        p.hold_ben = std::sync::Arc::new(t.get_item(13)?.unbind());
        p.hold_raw = std::sync::Arc::new(t.get_item(14)?.unbind());
        p.water_ben = std::sync::Arc::new(t.get_item(15)?.unbind());
        p.water_raw = std::sync::Arc::new(t.get_item(16)?.unbind());
        p.phases2 = std::sync::Arc::new(p5.iter().map(|(n, _f, pr, _m, _k)| (n.clone(), *pr)).collect());
        p.phases5 = std::sync::Arc::new(p5);
        Ok(Some(p))
    }

    /// L2 of COMBO_LOOP.md: `.bound(cand)` for a candidate already read.
    pub(crate) fn bound_native(&self, x: &evaluator::Cand) -> Option<(f64, f64)> {
        match &self.p {
            Ok(p) => p.bound(x),
            Err(_) => None,
        }
    }

    /// L2: `.search(cand)` for a candidate already read, untraced: the
    /// answer (`Err` a handback) and the candidates it evaluated.
    pub(crate) fn search_native(&self, py: Python<'_>, x: evaluator::Cand) -> PyResult<(Ans, u64)> {
        let p = match &self.p {
            Err(why) => return Ok((Err(*why), 0)),
            Ok(p) => p,
        };
        let Some(sp) = &p.search else { return Ok((Err("not_exact"), 0)) };
        let t = Tally { frames: 0, trace: None };
        let mut sv = Solver { py, p, x, t, candidates: 0 };
        let a = search(&mut sv, sp)?;
        Ok((a, sv.candidates))
    }

    /// Whether this handle parsed.
    pub(crate) fn is_parsed(&self) -> bool {
        self.p.is_ok()
    }

    /// L2: the selection objective this handle was parsed with.
    pub(crate) fn on_profit(&self) -> Option<bool> {
        self.p.as_ref().ok().map(|p| p.on_profit)
    }
}

#[pymethods]
impl M3fHandle {
    #[new]
    fn new<'py>(run: Bound<'py, PyDict>, body: Bound<'py, PyDict>, combo: Bound<'py, PyDict>,
                extra: Bound<'py, PyDict>, s1: Bound<'py, PyDict>, s2: Bound<'py, PyDict>) -> PyResult<Self> {
        M3fHandle::from_dicts(&Handles { run, body, combo, extra, s1, s2 })
    }

    /// The reason every candidate on this handle hands back, or None.
    #[getter]
    fn inexact(&self) -> Option<&'static str> {
        self.p.as_ref().err().copied()
    }

    #[pyo3(signature = (cand, cap=None, depth=0, damped=0, relax=None, resize=true, trace=false))]
    #[allow(clippy::too_many_arguments)]
    fn key<'py>(&self, py: Python<'py>, cand: Bound<'py, PyDict>, cap: Option<f64>, depth: i64,
                damped: i64, relax: Option<bool>, resize: bool, trace: bool) -> PyResult<Bound<'py, PyAny>> {
        self.answer(py, &cand, Args { cap, depth, damped, relax, resize, layout: 0 }, trace)
    }

    /// M5b: `_combo_key_bound(...)[0]` for the combo arguments in `cand`, or
    /// None where Python must answer.
    fn bound(&self, cand: Bound<'_, PyDict>) -> PyResult<Option<(f64, f64)>> {
        let Ok(p) = &self.p else { return Ok(None) };
        let Some(x) = crate::read_cand(&cand)? else { return Ok(None) };
        Ok(p.bound(&x))
    }

    /// L1: whether this handle parsed (calc derives a body's other combos
    /// only from one that did).
    #[getter]
    fn parsed(&self) -> bool {
        self.p.is_ok()
    }

    /// L1: this body's handle for another combo (`Parsed::with_combo`); a
    /// handle that could not be parsed gives one that cannot either.
    fn with_combo(&self, combo: Bound<'_, PyDict>, s1: Bound<'_, PyDict>, s2: Bound<'_, PyDict>) -> PyResult<M3fHandle> {
        Ok(M3fHandle { p: match &self.p {
            Err(why) => Err(*why),
            Ok(p) => p.with_combo(&combo, &s1, &s2)?,
        } })
    }

    /// Every parsed field as text, floats as Rust prints them (shortest that
    /// reads back), for `body_ab.py`.  Callbacks print as pointers.
    fn fields(&self) -> String {
        match &self.p { Ok(p) => format!("{p:#?}"), Err(e) => format!("handback {e}") }
    }

    /// calc 1.49.17: `body_of` as a handle, or None.
    fn with_body(&self, body: Bound<'_, PyTuple>, markets: Bound<'_, PyDict>) -> PyResult<Option<M3fHandle>> {
        Ok(self.body_of(&body, &markets)?.map(|p| M3fHandle { p: Ok(p) }))
    }

    /// M4: the combo's whole ratio search; answers as `key` does, with the
    /// count of candidates evaluated where `key` gives frames.
    #[pyo3(signature = (cand, trace=false))]
    fn search<'py>(&self, py: Python<'py>, cand: Bound<'py, PyDict>, trace: bool) -> PyResult<Bound<'py, PyAny>> {
        self.search_answer(py, &cand, trace)
    }
}

// ── M4 of RATIO_SEARCH.md: the ratio search, one crossing per combo ─────────

/// `evaluate_combo`'s own dials, parsed with the handle (calc 1.49.4).
#[derive(Clone, Debug)]
pub(crate) struct Search {
    recovery: f64,
    max_ratio: f64,
    steps: i64,
    past_purity: bool,
    config_market_mode: String,
}

impl Search {
    fn from_dict<'py>(s2: &Bound<'py, PyDict>) -> PyResult<Option<Search>> {
        let get = |n: &str| -> PyResult<Bound<'py, PyAny>> {
            s2.get_item(crate::pykey(s2.py(), n))?.ok_or_else(|| PyTypeError::new_err(format!("m4: missing {n:?}")))
        };
        let fx = |v: &Bound<'py, PyAny>| v.downcast_exact::<PyFloat>().ok().map(|f| f.value());
        let (Some(recovery), Some(max_ratio)) = (fx(&get("beneficiation_recovery")?), fx(&get("max_concentration_ratio")?))
            else { return Ok(None) };
        let Ok(steps) = get("concentration_search_steps")?.downcast_exact::<PyInt>().map(|i| i.extract::<i64>()) else { return Ok(None) };
        let Ok(steps) = steps else { return Ok(None) };
        let Ok(past_purity) = get("search_concentration_past_purity")?.downcast_exact::<PyBool>().map(|b| b.is_true()) else { return Ok(None) };
        let config_market_mode: String = get("config_market_mode")?.extract()?;
        Ok(Some(Search { recovery, max_ratio, steps, past_purity, config_market_mode }))
    }
}

/// `key > best_key` on two selection keys, or None where a NaN makes the
/// tuple comparison something this port does not reproduce.
fn key_gt(a: (f64, f64), b: (f64, f64)) -> Option<bool> {
    if a.0.is_nan() || a.1.is_nan() || b.0.is_nan() || b.1.is_nan() {
        return None;
    }
    Some(if a.0 != b.0 { a.0 > b.0 } else { a.1 > b.1 })
}

const NO_KEY: (f64, f64) = (f64::NEG_INFINITY, f64::NEG_INFINITY);

/// `pow(step, 0.5)`, never `sqrt` (RATIO_SEARCH.md 5.5).  The plant moves it
/// one bit: `sqrt` differs from `pow(x, 0.5)` on about 0.05% of arguments
/// here (measured, 2 M draws), too rarely for a sample to catch, so the plan's
/// `sqrt` plant would be a check that cannot fail.
#[inline(never)]
fn half_power(step: f64) -> Option<f64> {
    let h = cost::py_pow(step, 0.5)?;
    #[cfg(feature = "planted_search_defect")]
    let h = f64::from_bits(h.to_bits() ^ 1);
    Some(h)
}

/// `saturation_ratio(phases or [], config.beneficiation_recovery,
/// config.max_concentration_ratio)`.
fn saturation_ratio(phases: &[(String, f64, f64, f64, String)], recovery: f64, cap: f64) -> f64 {
    if phases.is_empty() {
        return 1.0;
    }
    // `max(phases, key=lambda p: p[2])`: the first maximum by price
    let mut best = &phases[0];
    for ph in &phases[1..] {
        if ph.2 > best.2 {
            best = ph;
        }
    }
    let denom = best.1 * recovery;
    if denom <= 0.0 {
        return 1.0;
    }
    crate::py_max(1.0, crate::py_min(1.0 / denom, cap))
}

/// The search's candidates' own arguments, and their running count.
struct Solver<'a, 'py> {
    py: Python<'py>,
    p: &'a Parsed,
    x: evaluator::Cand,
    t: Tally,
    candidates: u64,
}

impl Solver<'_, '_> {
    /// `solve(r, b)`: one candidate, as `evaluate_combo`'s lambda calls it.
    fn solve(&mut self, r: f64, b: bool) -> PyResult<Ans> {
        let mut x = self.x;
        x.target_ratio = r;
        x.beneficiate = Some(b);
        self.t.frames = 0;
        self.candidates += 1;
        eval_frame(self.py, self.p, &x, Args { cap: None, depth: 0, damped: 0, relax: None, resize: true, layout: 0 }, &mut self.t)
    }
}

macro_rules! ask {
    ($e:expr) => { match $e? { Ok(v) => v, Err(why) => return Ok(Err(why)) } };
}
macro_rules! gt {
    ($a:expr, $b:expr) => { match key_gt($a, $b) { Some(v) => v, None => return Ok(Err("nan")) } };
}
macro_rules! pw {
    ($e:expr) => { match $e { Some(v) => v, None => return Ok(Err("pow")) } };
}

/// `evaluate_combo(key_only=True)`'s search, line for line: the unconcentrated
/// baseline, the geometric grid to the purity bound, one refinement around the
/// overall, unrepaired and undamped winners, then the ratios past purity.
fn search(s: &mut Solver<'_, '_>, sp: &Search) -> PyResult<Ans> {
    let on_profit = s.p.on_profit;
    let sk = |k: &Option<Key>| selection_key(k, on_profit);
    if !s.p.r.use_beneficiation {
        return s.solve(1.0, false);
    }
    let mut best = ask!(s.solve(1.0, false));
    let mut best_key = sk(&best);
    let mut best_r = 1.0f64;
    let mut old_found = matches!(best, Some(k) if k.settle_repairs == 0 && k.sizing_damped == 0);
    let mut old_key = if old_found { best_key } else { NO_KEY };
    let mut old_r = 1.0f64;
    // calc 1.50.0: a rung the last repair rescued is not a centre of theirs
    let exact = |k: &Key| k.settle_repairs <= evaluator::EXACT_REPAIRS;
    let mut ex_found = matches!(&best, Some(k) if exact(k));
    let mut ex_key = if ex_found { best_key } else { NO_KEY };
    let mut ex_r = 1.0f64;
    let mut und_found = matches!(&best, Some(k) if exact(k) && k.sizing_damped == 0);
    let mut und_key = if und_found { best_key } else { NO_KEY };
    let mut und_r = 1.0f64;
    let r_max = saturation_ratio(&s.p.phases5, sp.recovery, sp.max_ratio);
    if r_max.is_nan() {
        return Ok(Err("nan"));
    }
    if r_max > 1.0 {
        let n = sp.steps.max(2);
        let nm1 = (n - 1) as f64;
        let mut candidates = Vec::with_capacity(n as usize);
        for i in 0..n {
            candidates.push(pw!(cost::py_pow(r_max, i as f64 / nm1)));
        }
        for r in candidates {
            let res = ask!(s.solve(r, true));
            let key = sk(&res);
            if let Some(k) = res {
                if gt!(key, best_key) {
                    best_key = key;
                    best = res;
                    best_r = r;
                }
                if k.settle_repairs == 0 && k.sizing_damped == 0 && gt!(key, old_key) {
                    old_found = true;
                    old_key = key;
                    old_r = r;
                }
                if exact(&k) && gt!(key, ex_key) {
                    ex_found = true;
                    ex_key = key;
                    ex_r = r;
                }
                if exact(&k) && k.sizing_damped == 0 && gt!(key, und_key) {
                    und_found = true;
                    und_key = key;
                    und_r = r;
                }
            }
        }
        if best.is_some() && n > 2 {
            let step = pw!(cost::py_pow(r_max, 1.0 / nm1));
            if !ex_found {
                ex_r = best_r;
            }
            if !und_found {
                und_r = ex_r;
            }
            let mut centres = if old_found && old_r != und_r { vec![old_r, und_r] } else { vec![und_r] };
            for r in [ex_r, best_r] {
                if !centres.contains(&r) {
                    centres.push(r);
                }
            }
            for centre in centres {
                let h = pw!(half_power(step));
                for r in [centre / h, centre * h] {
                    if !(1.0 <= r && r <= r_max) {
                        continue;
                    }
                    let res = ask!(s.solve(r, true));
                    let key = sk(&res);
                    if res.is_some() && gt!(key, best_key) {
                        best_key = key;
                        best = res;
                    }
                }
            }
        }
    }
    // `_past_purity(best, best_key)`
    let top = sp.max_ratio;
    if !sp.past_purity || top <= r_max
        || !(sp.config_market_mode == "capacity_cap" || sp.config_market_mode == "unbounded") {
        return Ok(Ok(best));
    }
    let lo = crate::py_max(1.0, r_max);
    let n = sp.steps.max(2);
    let step = pw!(cost::py_pow(top / lo, 1.0 / (n - 1) as f64));
    let mut rs = Vec::with_capacity(n as usize);
    for i in 1..n {
        rs.push(lo * pw!(cost::py_pow(step, i as f64)));
    }
    let mut best_past: Option<f64> = None;
    let mut past_key = NO_KEY;
    let mut ex_past: Option<f64> = None;
    let mut ex_past_key = NO_KEY;
    for r in rs {
        let res = ask!(s.solve(r, true));
        let key = sk(&res);
        if res.is_some() && gt!(key, past_key) {
            best_past = Some(r);
            past_key = key;
        }
        if matches!(&res, Some(k) if exact(k)) && gt!(key, ex_past_key) {
            ex_past = Some(r);
            ex_past_key = key;
        }
        if res.is_some() && gt!(key, best_key) {
            best_key = key;
            best = res;
        }
    }
    let other = if best_past != ex_past { best_past } else { None };
    for bp in [ex_past, other].into_iter().flatten() {
        let h = pw!(half_power(step));
        for r in [bp / h, bp * h] {
            if lo <= r && r <= top {
                let res = ask!(s.solve(r, true));
                let key = sk(&res);
                if res.is_some() && gt!(key, best_key) {
                    best_key = key;
                    best = res;
                }
            }
        }
    }
    Ok(Ok(best))
}

// ── M5b: the combo bound (`_combo_key_bound`'s key) ─────────────────────────

const NO_BOUND: (f64, f64) = (f64::INFINITY, f64::INFINITY);
const NO_RESULT: (f64, f64) = (f64::NEG_INFINITY, f64::NEG_INFINITY);

/// `int(x)` of a float: None where Python raises or past 2**53.
fn py_int(x: f64) -> Option<i64> {
    if !x.is_finite() {
        return None;
    }
    let t = x.trunc();
    if t.abs() >= 9_007_199_254_740_992.0 {
        return None;
    }
    Some(t as i64)
}

impl Parsed {
    /// `_combo_key_bound(...)[0]` for the candidate's combo arguments in `x`
    /// (its Δv, aero, ISRU and shield fraction): the key no result of this
    /// combo can beat, line for line.  None where Python must answer.
    pub(crate) fn bound(&self, x: &evaluator::Cand) -> Option<(f64, f64)> {
        let p = self;
        if !p.bound_applies? {
            return Some(NO_BOUND);
        }
        let cin = p.cin.as_ref()?;
        let ops_c = &cin.ops;
        let (c, bd, r) = (&p.c, &p.bd, &p.r);
        let leo = c.leo_cap;
        if leo <= 0.0 {
            return Some(NO_RESULT);
        }
        let sc: crate::prefilter::Sc = (c.dv_penalty, c.thruster_eff_row, c.thruster_kg_per_n_row,
                                        c.tank_frac, c.isp_s_val, c.boiloff_pct);
        let dv_penalty = c.dv_penalty;
        let tank_frac = if r.model_tank_mass { c.tank_frac } else { 0.0 };
        let tps_frac = if x.aero == Some(true) {
            x.tps_frac.unwrap_or(r.heat_shield_frac_of_payload)
        } else {
            0.0
        };
        let d0 = p.rvd;
        let p1 = &p.p1;
        let Some((pass1, dv_ret_eff)) = crate::prefilter::pass1_cascade(
            p1, leo, sc, bd.structure_frac, bd.window_wait_yr, x.dv_out_m_s, x.dv_ret_m_s, tps_frac, x.isru)?
            else { return Some(NO_BOUND) };
        let (viable1, _mo, _mr, k_ret, r_ret) = crate::prefilter::cascade(&pass1);
        if !viable1 {
            return Some(NO_RESULT);
        }
        let (mut ep_kg, mut ep_w) = (0.0f64, 0.0f64);
        if r.model_low_thrust_time && dv_penalty > 1.0 && !p.flown {
            let (k, w) = crate::prefilter::ep_stage_floor(p1, &pass1, sc, &bd.ops, bd.solar_w_per_kg, tps_frac, !x.isru)?;
            ep_kg = crate::py_max(0.0, k - 0.01 * crate::py_max(k, 1.0));
            ep_w = crate::py_max(0.0, w);
        }
        let mut casc_payload = match pass1 {
            crate::Outcome::Full { m_payload_max, .. } | crate::Outcome::Isru { m_payload_max, .. } => m_payload_max,
            crate::Outcome::Infeasible { .. } => 0.0,
        };
        if ep_kg > 0.0 {
            let o = crate::solve(p1.g0, leo, c.isp_s_val, x.dv_out_m_s * dv_penalty, dv_ret_eff,
                                 p1.mining_hardware_kg + ep_kg, d0, tps_frac, x.isru, bd.structure_frac, tank_frac)?;
            casc_payload = match o {
                crate::Outcome::Full { m_payload_max, .. } | crate::Outcome::Isru { m_payload_max, .. } => m_payload_max,
                crate::Outcome::Infeasible { .. } => return Some(NO_RESULT),
            };
        }
        // `asteroid_mission_duration_yr(dv_out * pen, dv_ret * pen, mining_yr=stay_floor)`
        let stay_floor = r.station_keeping_floor_yr + bd.window_wait_yr;
        let outbound_yr = crate::py_max(0.5, 0.000_23 * (x.dv_out_m_s * dv_penalty));
        let return_yr = crate::py_max(0.5, 0.000_23 * (x.dv_ret_m_s * dv_penalty));
        let duration_floor = crate::py_max(1.0, outbound_yr + stay_floor + return_yr);
        if duration_floor > p.max_dur {
            return Some(NO_RESULT);
        }
        let density = match p.density_gcm3 {
            Some(d) if d > 0.0 => d,
            _ => 2.0,
        };
        let payload_ub = crate::py_min(crate::py_min(casc_payload, bd.mineable_kg), 0.25 * p.fairing_m3 * 1000.0 * density);
        let bulk = p.bulk_value;
        let prices: Vec<f64> = p.phases5.iter().map(|ph| ph.2).collect();
        let mut gross_ub;
        if bulk < 0.0 || !prices.iter().all(|&pr| pr >= 0.0) {
            // `max([0.0, bulk] + [p for p in prices if p == p])`
            let mut m = 0.0f64;
            for v in std::iter::once(bulk).chain(prices.iter().copied().filter(|v| !v.is_nan())) {
                if v > m {
                    m = v;
                }
            }
            gross_ub = payload_ub * m;
        } else {
            let mut per_kg = bulk;
            let fracs: Vec<f64> = p.phases5.iter().map(|ph| ph.1).collect();
            let frac_sum = evaluator::py_sum(&fracs);
            if frac_sum > 0.0 {
                let fp: Vec<f64> = p.phases5.iter().map(|ph| ph.1 * ph.2).collect();
                per_kg = crate::py_max(per_kg, evaluator::py_sum(&fp) / frac_sum);
            }
            gross_ub = payload_ub * per_kg;
            if r.use_beneficiation && !p.phases5.is_empty() && payload_ub > 0.0 {
                let feed_ub = crate::py_max(payload_ub, crate::py_min(bd.throughput_cap_kg, bd.mineable_kg));
                let (value, ..) = sizing::full_mix(p.native.as_deref()?, payload_ub, feed_ub)??;
                gross_ub = crate::py_max(gross_ub, value);
            }
        }
        gross_ub *= 1.0 + 1e-9;
        let price_leo = cin.usd_per_kg_to_leo;
        let prop_per_kg = cin.cost_per_kg_prop;
        let cont = 1.0 + cin.contingency_fraction;
        let rates = [price_leo, prop_per_kg, ops_c.hw_per_kg, ops_c.lander_per_kg,
                     ops_c.capsule_earth_per_kg, ops_c.berthing_per_kg, ops_c.power_per_w,
                     ops_c.ep_drive_per_kw, ops_c.tank_per_kg, ops_c.ops_per_year, ops_c.tps_per_kg,
                     ops_c.recovery_earth, ops_c.licensing_earth, ops_c.recovery_depot,
                     ops_c.licensing_depot, cin.isru_processing_usd_per_kg];
        let salvage = ops_c.salvage;
        if !rates.iter().all(|v| v.is_finite() && *v >= 0.0) || !(cont > 0.0) || !(0.0 <= salvage && salvage <= 1.0) {
            return Some(NO_BOUND);
        }
        let (r_out, k_out) = match pass1 {
            crate::Outcome::Full { r_out, k_out, .. } | crate::Outcome::Isru { r_out, k_out, .. } => (r_out, k_out),
            crate::Outcome::Infeasible { .. } => return None,
        };
        let shield = 1.0 + tps_frac;
        let return_prop = k_ret * shield * d0 * (r_ret - 1.0);
        let max_trips_raw = ops_c.max_trips_raw;
        let trips_cap_on = p.svc_life && p.trip_lim && max_trips_raw > 0.0;
        let mut rig_kg = cin.mining_hardware_kg;
        if cin.model_repeat_manifest {
            let n_cfg = cin.nre_amortization_missions.max(1);
            let cap = if trips_cap_on { py_int(max_trips_raw)?.max(1) } else { 0 };
            let share = if p.market_mode == "single_mission" {
                1.0
            } else if !p.dials.optimise_programme_scale {
                let num = if cap != 0 { (n_cfg as f64 / cap as f64).ceil() } else { 1.0 };
                num / n_cfg as f64
            } else if cap != 0 {
                1.0 / cap as f64
            } else {
                0.0
            };
            rig_kg = cin.mining_hardware_kg * share;
        }
        let at_asteroid = rig_kg + shield * d0 + tank_frac * return_prop + (if x.isru { 0.0 } else { return_prop });
        let outbound_prop = at_asteroid * k_out * (r_out - 1.0);
        let launch = price_leo * at_asteroid * (1.0 + k_out * (r_out - 1.0) * (1.0 + tank_frac));
        let capsule_per_kg = if cin.needs_lander {
            ops_c.lander_per_kg
        } else if cin.returns_to_earth {
            ops_c.capsule_earth_per_kg
        } else {
            ops_c.berthing_per_kg
        };
        let (recovery, licensing) = if cin.returns_to_earth {
            (ops_c.recovery_earth, ops_c.licensing_earth)
        } else {
            (ops_c.recovery_depot, ops_c.licensing_depot)
        };
        let mut rig_share = 0.0;
        if trips_cap_on {
            rig_share = cin.mining_hardware_kg * ops_c.hw_per_kg * (1.0 - salvage) / py_int(max_trips_raw)?.max(1) as f64;
        }
        let mut per_unit = 0.0;
        if !cin.model_learning_curve {
            let mut ep_rated = 1.0;
            if p.rated_on && p.ep_w > 0.0 {
                ep_rated = p.base_w / p.ep_w;
            }
            per_unit = d0 * capsule_per_kg
                + (if tps_frac > 0.0 { tps_frac * d0 * ops_c.tps_per_kg } else { 0.0 })
                + tank_frac * (outbound_prop + return_prop) * ops_c.tank_per_kg
                + ep_w * ops_c.power_per_w * ep_rated
                + ep_w / 1000.0 * ops_c.ep_drive_per_kw;
        }
        let lines = launch
            + outbound_prop * prop_per_kg
            + return_prop * (if x.isru { cin.isru_processing_usd_per_kg } else { prop_per_kg })
            + rig_share + per_unit
            + ops_c.ops_per_year * duration_floor
            + recovery + licensing
            + (if cin.charge_insurance && ops_c.liability_cost > 0.0 { ops_c.liability_cost } else { 0.0 });
        let cost_lb = cont * lines * (1.0 - 1e-9);
        #[cfg(feature = "planted_bound_defect")]
        let cost_lb = cost_lb * 1.6;
        let key = if p.on_profit {
            (0.0, gross_ub - cost_lb)
        } else if gross_ub - cost_lb > 0.0 {
            (1.0, gross_ub - cost_lb)
        } else if gross_ub > 0.0 {
            (0.0, -(cost_lb / gross_ub))
        } else {
            (-1.0, -cost_lb)
        };
        if payload_ub > 0.0 && gross_ub > 0.0 {
            if let Some(flown) = p.payload_bound(x, &pass1, sc, tps_frac, payload_ub, duration_floor)? {
                if flown.0 < key.0 || (flown.0 == key.0 && flown.1 < key.1) {
                    return Some(flown);
                }
            }
        }
        Some(key)
    }

    /// `_payload_bound(...)[0]` (calc 1.49.14), line for line: the bound with
    /// its cost priced at the payload flown; calc's docstring is the proof.
    /// The outer None is a hand-back, the inner one no conclusion.
    fn payload_bound(&self, x: &evaluator::Cand, pass1: &crate::Outcome, sc: crate::prefilter::Sc,
                     tps_frac: f64, payload_ub: f64, duration_floor: f64) -> Option<Option<(f64, f64)>> {
        const REL: f64 = 1e-9;
        let slack = 1.0 + REL;
        let p = self;
        let cin = p.cin.as_ref()?;
        let o = &cin.ops;
        let (c, bd, r, p1) = (&p.c, &p.bd, &p.r, &p.p1);
        let recovery = p.search.as_ref()?.recovery;
        let (r_out, k_out) = match *pass1 {
            crate::Outcome::Full { r_out, k_out, .. } | crate::Outcome::Isru { r_out, k_out, .. } => (r_out, k_out),
            crate::Outcome::Infeasible { .. } => return None,
        };
        let (_v, m_out1, _mr, k_ret, r_ret) = crate::prefilter::cascade(pass1);
        let tank_frac = if r.model_tank_mass { c.tank_frac } else { 0.0 };
        let d0 = p.rvd;
        let mhk = p.mhk;
        let f = crate::py_max(0.0, bd.structure_frac);
        let grow = 1.0 + f;
        let ks = k_ret * (1.0 + tps_frac);
        let beta = ks * (r_ret - 1.0);
        let esc = k_out * (r_out - 1.0);
        let w = ks * r_ret;
        let home = ks * (if x.isru { 1.0 } else { r_ret });
        let per_payload = home * grow - 1.0;
        let base_home = home * d0;
        let budget = c.leo_cap * (1.0 + p.rtol) * slack / (k_out * r_out) - mhk - base_home;

        // the electric stage per kg of fuel
        let (mut e_kg, mut e_w, mut a, mut sized) = (0.0f64, 0.0f64, 0.0f64, 0.0f64);
        let (mut carried, mut root_a) = (0.0f64, 0.0f64);
        let mut units = 0;
        let mut both = false;
        let staged = r.model_low_thrust_time && c.dv_penalty > 1.0 && !p.flown;
        if staged {
            let (k, wt) = crate::prefilter::ep_stage_kg(p1, sc, &bd.ops, bd.solar_w_per_kg, 1.0)?;
            e_kg = k / slack;
            e_w = wt / slack;
            a = m_out1 / slack;
            if !x.isru {
                sized = beta;
                root_a = a.sqrt();
                if r.separate_ep_units {
                    units = 2;
                    if !(r.model_propellant_boiloff && c.boiloff_pct > 0.0)
                        && a * slack * slack * (w - 1.0) * (w - 1.0) < 4.0 * w * beta * d0
                    {
                        units = 1;
                    }
                } else if p.carry_ep_home {
                    units = 1;
                }
                if units == 1 {
                    carried = crate::py_max(0.0, 0.99 * (e_kg * (a + beta * d0)) - 0.01);
                    both = r.separate_ep_units && r.search_ep_layout;
                }
            }
        }
        let stage = |m: f64| -> (f64, f64) {
            let mut fuel = a + sized * (grow * m + d0 + carried);
            if units == 0 {
                return (e_kg * fuel, e_w * fuel);
            }
            let mut one = w * (e_kg * fuel);
            if both {
                fuel = a + sized * (grow * m + d0);
            }
            if units == 2 || both {
                let two = root_a + (w * (fuel - a)).sqrt();
                let two = e_kg * (two * two) / slack;
                if two < one {
                    one = two;
                }
            }
            (one, e_w * fuel)
        };

        // the plant
        let rate = p.mine_rate * 365.25;
        let stay_floor = r.station_keeping_floor_yr;
        let feed_floor = if rate > 0.0 { rate * stay_floor } else { f64::INFINITY };
        let feed_ub = crate::py_max(payload_ub, crate::py_min(bd.throughput_cap_kg, bd.mineable_kg));
        let (mut ep_rated, mut plant_rated) = (1.0f64, 1.0f64);
        if p.rated_on && bd.solar_w_per_kg > 0.0 {
            ep_rated = bd.ops[2] / bd.solar_w_per_kg;
            plant_rated = ep_rated * p.oversize;
        }
        let (plant_kg_w, mut plant_usd_w) = if x.power_rtg {
            (bd.ops[5], o.rtg_per_w)
        } else {
            (bd.plant_w_per_kg_solar, o.power_per_w * plant_rated)
        };
        let (mut dig_w, mut ben_w) = (0.0f64, 0.0f64);
        if stay_floor > 0.0 {
            dig_w = crate::py_max(0.0, bd.ops[0]) / (stay_floor * 365.25 * 24.0);
            if rate > 0.0 {
                ben_w = crate::py_max(0.0, bd.ops[1]) * rate
                    / (crate::py_max(feed_ub, feed_floor) * 365.25 * 24.0) / slack;
            }
        }
        if !(plant_usd_w >= 0.0) {
            plant_usd_w = 0.0;
        }
        let dig_raw = if x.isru || p.raw_ex { dig_w } else { 0.0 };
        let plant = |m: f64, feed: f64, conc: bool| -> f64 {
            let dug = if feed < feed_floor { feed } else { feed_floor };
            if conc { dig_w * dug + ben_w * m } else { dig_raw * dug }
        };
        let largest = |feed: f64, conc: bool| -> f64 {
            let stack = |m: f64| -> f64 {
                let mut kg = per_payload * m + stage(m).0;
                if plant_kg_w > 0.0 {
                    kg += plant(m, feed, conc) / plant_kg_w;
                }
                kg
            };
            if stack(payload_ub) <= budget {
                return payload_ub;
            }
            if stack(0.0) > budget {
                return 0.0;
            }
            let (mut lo, mut hi) = (0.0f64, payload_ub);
            for _ in 0..20 {
                let mid = 0.5 * (lo + hi);
                if stack(mid) > budget {
                    hi = mid;
                } else {
                    lo = mid;
                }
            }
            hi
        };

        // the cost floor
        let capsule_per_kg = if cin.needs_lander {
            o.lander_per_kg
        } else if cin.returns_to_earth {
            o.capsule_earth_per_kg
        } else {
            o.berthing_per_kg
        };
        let (recovery_usd, licensing) = if cin.returns_to_earth {
            (o.recovery_earth, o.licensing_earth)
        } else {
            (o.recovery_depot, o.licensing_depot)
        };
        let price_leo = cin.usd_per_kg_to_leo;
        let prop_per_kg = cin.cost_per_kg_prop;
        let ret_per_kg = if x.isru { cin.isru_processing_usd_per_kg } else { prop_per_kg };
        let cont = 1.0 + cin.contingency_fraction;
        let n_cfg = cin.nre_amortization_missions.max(1);
        let cap = if p.svc_life && p.trip_lim && o.max_trips_raw > 0.0 { py_int(o.max_trips_raw)?.max(1) } else { 0 };
        let single = p.market_mode == "single_mission";
        let searched = p.dials.optimise_programme_scale;
        let n_max = if single {
            1
        } else if !searched || !p.svc_life {
            n_cfg
        } else if cap != 0 {
            n_cfg.max(p.dials.max_fleet_ships) * cap
        } else {
            0
        };
        let mut rig_flown = 1.0f64;
        if cin.model_repeat_manifest && !single {
            rig_flown = if !searched {
                (if cap != 0 { (n_cfg as f64 / cap as f64).ceil() } else { 1.0 }) / n_cfg as f64
            } else if cap != 0 {
                1.0 / cap as f64
            } else {
                0.0
            };
        }
        let rig_kg = mhk * rig_flown;
        let mut rig_usd = 0.0;
        if n_max == 1 {
            rig_usd = mhk * o.hw_per_kg;
        } else if cap != 0 {
            rig_usd = mhk * o.hw_per_kg * (1.0 - o.salvage) / cap as f64;
        }
        let mut nre_usd = 0.0;
        if n_max != 0 && o.nre_total >= 0.0 && o.autonomy_nre_total >= 0.0 {
            let overlap = crate::py_min(crate::py_max(cin.nre_recurring_overlap_fraction, 0.0), 1.0);
            nre_usd = (o.nre_total * (1.0 - overlap) + o.autonomy_nre_total) / n_max as f64;
        }
        let fixed = rig_usd + nre_usd + recovery_usd + licensing
            + (if cin.charge_insurance && o.liability_cost > 0.0 { o.liability_cost } else { 0.0 });
        let mut duration_floor = duration_floor;
        if staged {
            duration_floor = crate::py_max(duration_floor, p1.ep_target_thrust_yr + stay_floor + bd.window_wait_yr);
            if duration_floor > p.max_dur * slack {
                return Some(Some(NO_RESULT));
            }
        }
        let launch_per_kg = price_leo * (1.0 + esc * (1.0 + tank_frac)) + esc * prop_per_kg;
        let built_once = !cin.model_learning_curve;
        let cost = |m: f64, feed: f64, conc: bool| -> f64 {
            let (stage_kg, stage_w) = stage(m);
            let plant_w = plant(m, feed, conc);
            let mut at_body = rig_kg + stage_kg + base_home + per_payload * m;
            if plant_kg_w > 0.0 {
                at_body += plant_w / plant_kg_w;
            }
            let ret_prop = beta * (grow * m + d0);
            let mut lines = at_body * launch_per_kg + ret_prop * ret_per_kg + fixed
                + o.ops_per_year * duration_floor;
            if feed > feed_floor {
                lines += o.ops_per_year * ((feed - feed_floor) / rate);
            }
            if built_once {
                lines += (d0 + f * m) * capsule_per_kg;
                lines += tps_frac * (grow * m + d0) * o.tps_per_kg;
                lines += tank_frac * (at_body * esc + ret_prop) * o.tank_per_kg;
                lines += stage_w * (o.power_per_w * ep_rated + o.ep_drive_per_kw / 1000.0);
                lines += plant_w * plant_usd_w;
            }
            let total = cont * lines * (1.0 - REL);
            #[cfg(feature = "planted_bound_defect")]
            let total = total * 1.6;
            total
        };

        // the corners
        let bulk = p.bulk_value;
        let table = &p.phases5;
        if bulk < 0.0 || !table.iter().all(|ph| ph.2 >= 0.0) {
            return Some(None);
        }
        let mut per_kg = bulk;
        let fracs: Vec<f64> = table.iter().map(|ph| ph.1).collect();
        let frac_sum = evaluator::py_sum(&fracs);
        if frac_sum > 0.0 {
            let fp: Vec<f64> = table.iter().map(|ph| ph.1 * ph.2).collect();
            per_kg = crate::py_max(per_kg, evaluator::py_sum(&fp) / frac_sum);
        }
        let (mut gain, mut ratio) = (f64::NEG_INFINITY, f64::INFINITY);
        let mut corner = |m: f64, feed: f64, gross: f64, conc: bool| {
            if m > 0.0 && gross > 0.0 {
                let total = cost(m, feed, conc);
                let gross = gross * slack;
                gain = crate::py_max(gain, gross - total);
                ratio = crate::py_min(ratio, total / gross);
            }
        };
        let payload_max = largest(0.0, false);
        let raw = crate::py_min(payload_max, bd.throughput_cap_kg);
        corner(raw, raw, raw * per_kg, false);
        if feed_floor < raw {
            corner(feed_floor, feed_floor, feed_floor * per_kg, false);
        }
        if r.use_beneficiation && !table.is_empty() {
            let mut order: Vec<usize> = (0..table.len()).collect();
            order.sort_by(|&i, &j| (-table[i].2).partial_cmp(&-table[j].2).unwrap_or(std::cmp::Ordering::Equal));
            let mut fill: Vec<(f64, f64, f64)> = Vec::with_capacity(order.len());
            let (mut share, mut value) = (0.0f64, 0.0f64);
            for &i in &order {
                let (q, pr) = (table[i].1, table[i].2);
                share += q * recovery;
                value += q * recovery * pr;
                fill.push((share, value, pr));
            }
            let mut feeds: Vec<f64> = Vec::with_capacity(fill.len() + 2);
            for (lo, hi) in [(0.0, crate::py_min(feed_floor, feed_ub)), (feed_floor, feed_ub)] {
                if hi <= lo {
                    continue;
                }
                let m_max = largest(lo, true);
                if m_max <= 0.0 {
                    continue;
                }
                feeds.clear();
                feeds.push(hi);
                if lo > 0.0 {
                    feeds.push(lo);
                }
                for &(share, _, _) in &fill {
                    if share > 0.0 && lo < m_max / share && m_max / share < hi {
                        feeds.push(m_max / share);
                    }
                }
                for &feed in &feeds {
                    let (mut below, mut below_v) = (0.0f64, 0.0f64);
                    for &(share, value, pr) in &fill {
                        if share * feed <= m_max {
                            corner(share * feed, feed, value * feed, true);
                            below = share;
                            below_v = value;
                            continue;
                        }
                        corner(m_max, feed, below_v * feed + (m_max - below * feed) * pr, true);
                        break;
                    }
                }
            }
        }
        if payload_max <= 0.0 {
            return Some(Some(NO_RESULT));
        }
        if ratio == f64::INFINITY {
            return Some(None);
        }
        Some(Some(if p.on_profit {
            (0.0, crate::py_max(gain, -cost(0.0, 0.0, false)))
        } else if gain > 0.0 {
            (1.0, gain)
        } else {
            (0.0, -ratio)
        }))
    }
}
