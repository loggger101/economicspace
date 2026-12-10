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
//! The inputs are the dicts the replay entries read (`run`, `body`, `combo`,
//! `cand`, `extra`, `s1`) plus `s2`: the cost prologue's fixed keywords and
//! the programme choice's dials.  A child frame differs from its parent only
//! in `cand["relax"]` and five `extra` entries (`Args`).

use crate::{cost, evaluator, helpers, ladder, sizing};
use pyo3::exceptions::PyTypeError;
use pyo3::prelude::*;
use pyo3::types::{PyBool, PyDict, PyFloat, PyInt};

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
}

/// A frame's own arguments: `payload_cap_kg`, `_repair_depth`,
/// `_damped_steps`, `_relax`, `_resize_load`.
#[derive(Clone, Copy, Debug)]
pub(crate) struct Args {
    pub cap: Option<f64>,
    pub depth: i64,
    pub damped: i64,
    pub relax: Option<bool>,
    pub resize: bool,
}

impl Args {
    fn of(r: &evaluator::Recurse) -> Args {
        Args { cap: r.0, depth: r.1, damped: r.2, relax: r.3, resize: r.4 }
    }
    /// A settle-up repair: `_solved_under` and its kin pass `_relax=None`.
    fn settle(r: &evaluator::Recurse) -> Args {
        Args { cap: r.0, depth: r.1, damped: r.2, relax: None, resize: r.4 }
    }
}

/// `Ok(Some(key))`, `Ok(None)` (Python returns None) or `Err(why)`.
pub(crate) type Ans = Result<Option<Key>, &'static str>;

/// The handles one candidate is evaluated from.
pub(crate) struct Handles<'py> {
    pub run: Bound<'py, PyDict>,
    pub body: Bound<'py, PyDict>,
    pub combo: Bound<'py, PyDict>,
    pub cand: Bound<'py, PyDict>,
    pub extra: Bound<'py, PyDict>,
    pub s1: Bound<'py, PyDict>,
    pub s2: Bound<'py, PyDict>,
}

/// Counters, per call of `key`.
#[derive(Default)]
pub(crate) struct Tally {
    pub frames: u64,
}

/// Python's recursion never runs deeper than this in practice (the repairs
/// stop at `_repair_depth >= 3`); a frame past it hands back.
const MAX_FRAMES: u64 = 256;

fn selection_key(k: &Option<Key>, on_profit: bool) -> (f64, f64) {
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

pub(crate) fn eval_frame<'py>(py: Python<'py>, h: &Handles<'py>, args: Args, t: &mut Tally) -> PyResult<Ans> {
    t.frames += 1;
    if t.frames > MAX_FRAMES {
        return Ok(Err("depth"));
    }
    let cand = h.cand.copy()?;
    cand.set_item("relax", args.relax.unwrap_or(false))?;
    let extra = h.extra.copy()?;
    extra.set_item("payload_cap_kg", args.cap)?;
    extra.set_item("relax_arg", args.relax)?;
    extra.set_item("repair_depth", args.depth)?;
    extra.set_item("damped_steps", args.damped)?;
    extra.set_item("resize_load", args.resize)?;
    // `if beneficiate is None: beneficiate = config.use_beneficiation`
    let ben = match cand.get_item("beneficiate")? {
        Some(v) if !v.is_none() => v.is_truthy()?,
        _ => match h.run.get_item("use_beneficiation")? { Some(v) => v.is_truthy()?, None => false },
    };
    // the knapsack callbacks close over `beneficiate`, so the handle carries both
    let (hk, wk) = if ben { ("hold_refining_ben", "cargo_water_ben") } else { ("hold_refining_raw", "cargo_water_raw") };
    if let (Some(hv), Some(wv)) = (h.extra.get_item(hk)?, h.extra.get_item(wk)?) {
        extra.set_item("hold_refining", hv)?;
        extra.set_item("cargo_water", wv)?;
    }
    let (ran, a, li) = match crate::m3b_core(py, &h.run, &h.body, &h.combo, &cand, &extra)? {
        Ok(v) => v,
        Err(crate::Pre::Refuse) => return Ok(Ok(None)),
        Err(crate::Pre::HandBack(why)) => return Ok(Err(why)),
    };
    let get = |d: &Bound<'py, PyDict>, n: &str| -> PyResult<Bound<'py, PyAny>> {
        d.get_item(n)?.ok_or_else(|| PyTypeError::new_err(format!("m3f: missing {n:?}")))
    };
    let fx = |v: &Bound<'py, PyAny>| v.downcast_exact::<PyFloat>().ok().map(|f| f.value());
    let num = |v: &Bound<'py, PyAny>| -> Option<f64> {
        if let Ok(f) = v.downcast_exact::<PyFloat>() { return Some(f.value()); }
        let n: i64 = v.downcast_exact::<PyInt>().ok()?.extract().ok()?;
        if n.abs() < (1i64 << 53) { Some(n as f64) } else { None }
    };
    let bx = |v: &Bound<'py, PyAny>| v.downcast_exact::<PyBool>().ok().map(|b| b.is_true());
    let on_profit = match bx(&get(&h.s2, "on_profit")?) { Some(v) => v, None => return Ok(Err("not_exact")) };

    // the exits after the loop
    match evaluator::after_loop(&ran, &a) {
        evaluator::Next::Refuse(_) => return Ok(Ok(None)),
        evaluator::Next::HandBack(why) => return Ok(Err(why)),
        evaluator::Next::Recurse(v) => {
            if v.len() == 1 {
                return eval_frame(py, h, Args::of(&v[0]), t);
            }
            // the relax pair: `max((a, b), key=selection_key)`, first maximum
            let mut best: Option<Option<Key>> = None;
            for r in &v {
                let k = match eval_frame(py, h, Args::of(r), t)? {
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
                        let gt = if kk.0 != bk.0 { kk.0 > bk.0 } else { kk.1 > bk.1 };
                        if gt { k } else { b }
                    }
                });
            }
            return Ok(Ok(best.flatten()));
        }
        evaluator::Next::Continue { .. } => {}
    }

    let lf = |n: &str| li.f.iter().find(|(k, _)| *k == n).map(|(_, v)| *v);
    let lb = |n: &str| li.b.iter().find(|(k, _)| *k == n).map(|(_, v)| *v);
    // M3c1
    let dens = get(&h.s1, "density_gcm3")?;
    let density_gcm3 = if dens.is_none() { None } else { match fx(&dens) { Some(v) => Some(v), None => return Ok(Err("not_exact")) } };
    let (Some(fairing_m3), Some(feed_budget), Some(reclose)) = (
        fx(&get(&h.s1, "fairing_m3")?), bx(&get(&h.s1, "model_isru_feed_budget")?),
        bx(&get(&h.s1, "reclose_volume_capped_hold")?)) else { return Ok(Err("not_exact")) };
    let (Some(isru), Some(beneficiate), Some(models_boiloff), Some(target_ratio)) =
        (lb("isru"), lb("beneficiate"), lb("models_boiloff"), lf("target_ratio")) else { return Ok(Err("m3a")) };
    let x1 = evaluator::Settle1 {
        density_gcm3, fairing_m3, throughput_cap_kg: a.throughput_cap_kg, mineable_kg: a.mineable_kg,
        isru, beneficiate, target_ratio, models_boiloff, payload_cap: a.payload_cap,
        repair_depth: a.repair_depth, damped_steps: a.damped_steps, resize_load: a.resize_load,
        model_isru_feed_budget: feed_budget, reclose_volume_capped_hold: reclose,
        isru_feed_kg: ran.isru_feed_kg, trial_payload: ran.trial_payload,
        return_dry_kg: ran.return_dry_kg, structure_frac_eff: ran.structure_frac_eff,
        damped_here: ran.damped_here as i64, max_payload_kg: ran.max_payload_kg,
        r_ret: ran.r_ret, r_out: ran.r_out,
    };
    let mut n1 = evaluator::settle1(&x1);
    let done = loop {
        match n1 {
            evaluator::Next1::Try(r, then) => {
                match eval_frame(py, h, Args::of(&r), t)? {
                    Ok(Some(k)) => return Ok(Ok(Some(k))),
                    Ok(None) => n1 = *then,
                    Err(why) => return Ok(Err(why)),
                }
            }
            evaluator::Next1::Refuse => return Ok(Ok(None)),
            evaluator::Next1::HandBack(why) => return Ok(Err(why)),
            evaluator::Next1::Continue(d) => break d,
        }
    };
    let df = |n: &str| done.f.iter().find(|(k, _)| *k == n).map(|(_, v)| *v).unwrap_or(f64::NAN);
    let m_payload = df("m_payload");
    let feed_kg = df("feed_kg");

    // M3c2a: the containment settle
    let ex = |n: &str| get(&extra, n);
    let (Some(has_refinery), Some(has_phases), Some(water_lib), Some(contain), Some(carry_ep_home)) = (
        bx(&ex("has_refinery")?), bx(&ex("has_phases")?), bx(&ex("model_water_liberation")?),
        bx(&ex("model_volatile_containment")?), bx(&ex("carry_ep_home")?)) else { return Ok(Err("not_exact")) };
    let (Some(ice_frac), Some(rvd)) = (num(&ex("ice_frac")?), num(&ex("return_vehicle_dry_kg")?)) else { return Ok(Err("not_exact")) };
    let Some(containment_per_kg) = lf("containment_per_kg") else { return Ok(Err("m3a")) };
    let need = water_lib || (contain && containment_per_kg > 0.0);
    let native = sizing::native_from(&ex("cargo")?);
    let Some((refine_wh, hold_water, cargo_water)) = sizing::hold_and_water(
        native.as_ref(), &ex("hold_refining")?, &ex("cargo_water")?, has_refinery, has_phases,
        beneficiate, need, ice_frac, m_payload, feed_kg)? else { return Ok(Err("knapsack")) };
    let (k_ret, k_out) = ran.k_ret_out();
    let (Some(tps_frac), Some(tank_frac), Some(structure_frac), Some(fpp), Some(wpp), Some(separate_ep)) = (
        lf("tps_frac"), lf("tank_frac"), lf("structure_frac"), lf("isru_feed_per_kg_prop"),
        lf("isru_water_per_kg_prop"), lb("separate_ep")) else { return Ok(Err("m3a")) };
    let x2 = evaluator::Settle2a {
        m_payload, feed_kg, r_ret: df("r_ret"), k_ret, k_out, refine_wh, hold_water,
        cargo_water_kg: cargo_water, model_volatile_containment: contain, containment_per_kg,
        structure_frac, return_vehicle_dry_kg: rvd, ep_system_kg: ran.ep_system_kg,
        ep_ret_share: ran.ep_ret_share(), separate_ep, carry_ep_home, tps_frac, tank_frac,
        isru, isru_feed_per_kg_prop: fpp, isru_water_per_kg_prop: wpp,
        isru_prop_kg: ran.isru_prop_kg, isru_feed_kg: ran.isru_feed_kg,
        model_isru_feed_budget: feed_budget, throughput_cap_kg: a.throughput_cap_kg,
        mineable_kg: a.mineable_kg, return_dry_kg: ran.return_dry_kg,
        repair_depth: a.repair_depth, damped: a.damped_steps + ran.damped_here as i64,
        resize_load: a.resize_load,
    };
    let vals = match evaluator::settle2a(&x2) {
        evaluator::Next2::Refuse => return Ok(Ok(None)),
        evaluator::Next2::HandBack(why) => return Ok(Err(why)),
        evaluator::Next2::Recurse(r) => return eval_frame(py, h, Args::settle(&r), t),
        evaluator::Next2::Continue(vals, _hw) => vals,
    };
    let v2 = |n: &str| vals.iter().find(|(k, _)| *k == n).map(|(_, v)| *v).unwrap_or(f64::NAN);

    // M3c2b: the plant settle
    let (Some(dig_wh), Some(benef_wh), Some(water_wh), Some(refinery_rate), Some(isru_plant_rate),
         Some(iproc), Some(plant_w), Some(isp), Some(dv_out), Some(leo_cap)) = (
        lf("dig_wh"), lf("benef_wh"), lf("water_wh"), lf("refinery_rate"), lf("isru_plant_rate"),
        lf("isru_process_wh_per_kg"), lf("plant_w_per_kg"), lf("isp_s_val"), lf("dv_out_m_s"),
        lf("leo_cap")) else { return Ok(Err("m3a")) };
    let (Some(rtg), Some(is_electric)) = (lb("power_is_rtg"), lb("is_electric")) else { return Ok(Err("m3a")) };
    let (Some(mhk), Some(mine_rate), Some(floor), Some(rtg_max)) = (
        num(&ex("mining_hardware_kg")?), num(&ex("mine_rate_kg_per_day")?),
        num(&ex("station_keeping_floor_yr")?), num(&ex("rtg_max_power_w")?)) else { return Ok(Err("not_exact")) };
    let (Some(raw_ex), Some(refit_rtg), Some(flown)) = (
        bx(&ex("model_raw_excavation_power")?), bx(&ex("refit_rtg_ceiling")?),
        bx(&ex("size_ep_on_flown_load")?)) else { return Ok(Err("not_exact")) };
    let Some(g0v) = fx(&get(&h.run, "g0")?) else { return Ok(Err("not_exact")) };
    let (Some(rtol), Some(rep_over), Some(liquid), Some(rho)) = (
        fx(&get(&h.s1, "launch_capacity_rtol")?), bx(&get(&h.s1, "repair_settled_overshoot")?),
        bx(&get(&h.s1, "model_launch_liquid_volume")?), fx(&get(&h.s1, "density_kg_per_L")?))
        else { return Ok(Err("not_exact")) };
    let x3 = evaluator::Settle2b {
        m_payload, feed_kg, fairing_m3, r_ret: df("r_ret"), r_out: df("r_out"),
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
        ep_thrust_yr: ran.ep_thrust_n_yr().1, mining_hardware_kg: mhk,
        mine_rate_kg_per_day: mine_rate, station_keeping_floor_yr: floor,
        model_raw_excavation_power: raw_ex, model_water_liberation: water_lib,
        rtg_max_power_w: rtg_max, refit_rtg_ceiling: refit_rtg,
        launch_capacity_rtol: rtol, repair_settled_overshoot: rep_over,
        model_launch_liquid_volume: liquid, size_ep_on_flown_load: flown,
        return_vehicle_dry_kg: rvd, density_kg_per_l: rho, g0: g0v,
        repair_depth: a.repair_depth, damped: a.damped_steps + ran.damped_here as i64,
        resize_load: a.resize_load,
    };
    let vals3 = match evaluator::settle2b(&x3) {
        evaluator::Next2::Refuse => return Ok(Ok(None)),
        evaluator::Next2::HandBack(why) => return Ok(Err(why)),
        evaluator::Next2::Recurse(r) => return eval_frame(py, h, Args::settle(&r), t),
        evaluator::Next2::Continue(vals3, _) => vals3,
    };
    let v3 = |n: &str| vals3.iter().find(|(k, _)| *k == n).map(|(_, v)| *v).unwrap_or(f64::NAN);

    // M3d: the delivered value and the mission shape
    let g = |n: &str| get(&h.s1, n);
    let (Some(bulk_value), Some(max_dur), Some(synodic), Some(life_yr), Some(max_trips), Some(spf)) = (
        fx(&g("bulk_value_per_kg")?), fx(&g("max_mission_duration_yr")?),
        fx(&g("synodic_yr")?), fx(&g("life_yr")?), fx(&g("max_trips_raw")?),
        fx(&g("surplus_price_fraction")?)) else { return Ok(Err("not_exact")) };
    let (Some(cargo_vol), Some(windows), Some(svc_life), Some(cal_cad), Some(trip_lim),
         Some(has_markets), Some(sell), Some(rel)) = (
        bx(&g("model_cargo_volume")?), bx(&g("model_launch_windows")?),
        bx(&g("model_rig_service_life")?), bx(&g("model_rig_calendar_cadence")?),
        bx(&g("model_rig_trip_limit")?), bx(&g("has_markets")?),
        bx(&g("sell_surplus_at_discount")?), bx(&g("model_reliability")?))
        else { return Ok(Err("not_exact")) };
    let market_mode: String = g("market_mode")?.extract()?;
    let dens5: Vec<(String, f64)> = g("phase_density")?.extract()?;
    let phases5: Vec<(String, f64, f64, f64, String)> = g("phases")?.extract()?;
    let relt: (f64, f64, f64, f64, f64) = g("reliability")?.extract()?;
    let mix = if beneficiate && has_phases {
        match native.as_ref() {
            Some(nv) => sizing::full_mix(nv, m_payload, feed_kg),
            None => return Ok(Err("cargo")),
        }
    } else {
        Some(None)
    };
    let (Some(dv_out2), Some(is_el)) = (lf("dv_out_m_s"), lb("is_electric")) else { return Ok(Err("m3a")) };
    let x4 = evaluator::Shape {
        m_payload, feed_kg, beneficiate, has_phases, mix,
        bulk_value_per_kg: bulk_value, bulk_density_kg_per_l: df("bulk_density_kg_per_L"),
        usable_return_m3: df("usable_return_m3"), return_volume_m3: df("return_volume_m3"),
        model_cargo_volume: cargo_vol, phase_density: dens5,
        mining_yr: v3("mining_yr"), window_wait_yr: a.window_wait_yr,
        dv_out_m_s: dv_out2, dv_ret_m_s: li.dv_ret_m_s, is_electric: is_el,
        ep_thrust_yr: v3("ep_thrust_yr"), max_mission_duration_yr: max_dur,
        model_launch_windows: windows, synodic_yr: synodic,
        model_rig_service_life: svc_life, life_yr, max_trips_raw: max_trips,
        model_rig_calendar_cadence: cal_cad, model_rig_trip_limit: trip_lim,
        market_mode, has_markets, sell_surplus_at_discount: sell,
        surplus_price_fraction: spf, phases: phases5.clone(), model_reliability: rel,
        reliability: relt, repair_depth: a.repair_depth,
        damped: a.damped_steps + ran.damped_here as i64, resize_load: a.resize_load,
    };
    let sh = match evaluator::shape(&x4) {
        evaluator::Next3::Refuse => return Ok(Ok(None)),
        evaluator::Next3::HandBack(why) => return Ok(Err(why)),
        evaluator::Next3::Recurse(r) => return eval_frame(py, h, Args::settle(&r), t),
        evaluator::Next3::Continue(sh) => sh,
    };
    let sf = |n: &str| sh.f.iter().find(|(k, _)| *k == n).map(|(_, v)| *v);
    let sb = |n: &str| sh.b.iter().find(|(k, _)| *k == n).map(|(_, v)| *v);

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
    let kw = h.s2.copy()?;
    for (k, v) in [("m_launch", v3("m_launch")), ("m_outbound_prop", v3("m_outbound_prop")),
                   ("m_return_prop", v2("m_return_prop")), ("refinery_kg", v3("refinery_kg")),
                   ("isru_plant_kg", v3("isru_plant_kg")), ("m_dry_return", v2("m_dry_return")),
                   ("m_tank_return", v2("m_tank_return")), ("m_tank_outbound", v3("m_tank_outbound")),
                   ("m_tps", v2("m_tps")), ("m_at_asteroid_strict", v3("m_at_asteroid")),
                   ("m_tank_outbound_strict", v3("m_tank_outbound")),
                   ("mission_duration_yr", mission_duration_yr),
                   ("processing_power_w", v3("processing_power_watts")), ("stay_yr", stay_yr),
                   ("ep_power_w", ran.ep_power_watts()), ("cadence_yr", cadence_yr),
                   ("plant_rated_per_w", 1.0), ("ep_rated_per_w", 1.0)] {
        kw.set_item(k, v)?;
    }
    kw.set_item("isru_return", isru)?;
    kw.set_item("power_is_rtg", rtg)?;
    kw.set_item("rig_trips", (rig.0, rig.1, rig.2))?;
    // the rated-array factors (calc 8173-8177): `base_w_per_kg` is `ctx.ops[2]`
    let (mut plant_rated, mut ep_rated) = (1.0f64, 1.0f64);
    let (Some(rated_on), Some(ep_w), Some(base_w), Some(oversize)) = (
        bx(&get(&h.s2, "model_rated_array_cost")?), fx(&get(&h.body, "solar_w_per_kg")?),
        fx(&get(&h.body, "ops")?.get_item(2)?), fx(&get(&h.s2, "array_oversize_factor")?))
        else { return Ok(Err("not_exact")) };
    if rated_on && ep_w > 0.0 {
        ep_rated = base_w / ep_w;
        if !rtg {
            plant_rated = ep_rated * oversize;
        }
    }
    let Some(mut cin) = crate::cost_in(&kw)? else { return Ok(Err("prologue_inputs")) };
    cin.plant_rated_per_w = plant_rated;
    cin.ep_rated_per_w = ep_rated;
    let Some(out) = cost::prologue(&cin) else { return Ok(Err("prologue")) };
    let pro = ladder::Pro::from_out(&out);
    let ix = |v: &Bound<'py, PyAny>| -> Option<i64> {
        let n: i64 = v.downcast_exact::<PyInt>().ok()?.extract().ok()?;
        if n.abs() < (1i64 << 53) { Some(n) } else { None }
    };
    macro_rules! f2 { ($n:expr) => { match fx(&get(&h.s2, $n)?) { Some(v) => v, None => return Ok(Err("not_exact")) } } }
    macro_rules! b2 { ($n:expr) => { match bx(&get(&h.s2, $n)?) { Some(v) => v, None => return Ok(Err("not_exact")) } } }
    macro_rules! i2 { ($n:expr) => { match ix(&get(&h.s2, $n)?) { Some(v) => v, None => return Ok(Err("not_exact")) } } }
    let bk = get(&h.s2, "body_kg")?;
    let x = ladder::ProgIn {
        dials: helpers::ProgrammeDials {
            nre_amortization_missions: i2!("nre_amortization_missions"),
            model_programme_calendar: b2!("model_programme_calendar"),
            optimise_programme_scale: b2!("optimise_programme_scale"),
            max_fleet_ships: i2!("max_fleet_ships"),
            programme_search_steps: i2!("programme_search_steps"),
            single_mission: sh.market_mode == "single_mission",
        },
        model_body_resource_budget: b2!("model_body_resource_budget"),
        body_kg: if bk.is_none() { None } else { match fx(&bk) { Some(v) => Some(v), None => return Ok(Err("not_exact")) } },
        feed_kg, isru_feed_kg: v2("isru_feed_kg"), resize_load: a.resize_load,
        capacity_applies, saturation_applies, gross_base, m_payload,
        sale_terms: sh.sale_terms.clone(), payload_mix: sh.payload_mix.clone(),
        phases: phases5.iter().map(|(n, _f, p, _m, _k)| (n.clone(), *p)).collect(),
        beneficiate, price_engineered_hold: b2!("price_engineered_hold"),
        prune_dominated_rungs: b2!("prune_dominated_rungs"), on_profit,
        mission_duration_yr, cadence_yr, p_launch, p_cruise, p_first, rel_alpha, p_mature,
        model_reliability: rel, model_reliability_growth: b2!("model_reliability_growth"),
        model_market_wave_clock: b2!("model_market_wave_clock"),
        surplus_frac, bound_rel: f2!("bound_rel"),
    };
    match ladder::key_native(&x, &pro) {
        ladder::KeyNext::Refuse => Ok(Ok(None)),
        ladder::KeyNext::HandBack(why) => Ok(Err(why)),
        ladder::KeyNext::Key(total, gross, _n, _f, _w, _priced) => Ok(Ok(Some(Key {
            profit: gross - total, gross, total, settle_repairs: a.repair_depth,
            sizing_damped: a.damped_steps + ran.damped_here as i64, payload: m_payload,
            target_ratio, beneficiate,
        }))),
    }
}
