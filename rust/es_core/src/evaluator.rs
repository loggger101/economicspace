//! M3 of RATIO_SEARCH.md: `_evaluate_combo_at_ratio` in Rust, one section at
//! a time.  Each step is replayed against Python's own values at its
//! boundary before the next starts (5.4.5); nothing here is wired into a run.
//!
//! M3a (master v1.93.0): everything from the evaluator's first line to the
//! sizing loop's call -- the per-row constants, ISRU feasibility, the power
//! source, the electric device, the tankage and boil-off flags, and the loop
//! set-up (the return-coast boil-off adjustment, the stay and outbound
//! estimates) -- producing the keywords `SizingLoop.run` is called with, or
//! the refusal Python returns before the loop.  The constants Python resolves
//! once per run, per body or per (vehicle, propellant) come in as handles
//! (`Run`, `Body`, `Combo`); what varies with the candidate is computed here.

use crate::{py_exp, py_max};

/// Per run: the config fields these sections read and three ops-table rows.
#[derive(Clone, Debug)]
pub struct Run {
    pub model_tank_mass: bool,
    pub uses_tps: bool,
    pub heat_shield_frac_of_payload: f64,
    pub model_isru_processing: bool,
    pub use_beneficiation: bool,
    pub model_low_thrust_time: bool,
    pub model_propellant_boiloff: bool,
    pub model_return_coast_boiloff: bool,
    pub station_keeping_floor_yr: f64,
    pub damp_sizing_loop: bool,
    pub separate_ep_units: bool,
    /// one stage and two are each solved to the end (calc 1.50.0)
    pub search_ep_layout: bool,
    /// how many settle repairs a candidate is given before it is refused
    pub max_settle_repairs: i64,
    /// `_ops_value` rows: refinery throughput, ISRU plant throughput, bound-water liberation
    pub refinery_throughput: f64,
    pub isru_plant_throughput: f64,
    pub water_wh: f64,
    pub g0: f64,
    pub water_kg_per_kg_hydrolox: f64,
}

/// Per asteroid: `AsteroidContext` fields and two facts about the body's cargo.
#[derive(Clone, Debug)]
pub struct Body {
    pub mineable_kg: f64,
    pub throughput_cap_kg: f64,
    pub structure_frac: f64,
    pub window_wait_yr: f64,
    /// `ctx.ops`, `_ops_sizing_constants`' twelve, in its order
    pub ops: [f64; 12],
    pub solar_w_per_kg: f64,
    pub plant_w_per_kg_solar: f64,
    pub has_refinery: bool,
}

/// Per (vehicle, propellant), and the ISRU answers that are per (body, propellant).
#[derive(Clone, Debug)]
pub struct Combo {
    pub leo_cap: f64,
    pub dv_penalty: f64,
    pub thruster_eff_row: Option<f64>,
    pub thruster_kg_per_n_row: Option<f64>,
    pub tank_frac: f64,
    pub isp_s_val: f64,
    pub boiloff_pct: f64,
    /// `isru_feed_kg_per_kg_propellant(...)`, as `float(...)`; None: no ISRU here
    pub isru_ratio: Option<f64>,
    /// the water baked out per kg of ISRU propellant, as the evaluator resolves it
    pub isru_water_per_kg_prop: f64,
    /// `float(propellant["isru_processing_wh_per_kg"])` when the row states one
    pub isru_processing_wh: Option<f64>,
}

/// The candidate: the evaluator's own arguments.
#[derive(Clone, Copy)]
pub struct Cand {
    pub dv_out_m_s: f64,
    pub dv_ret_m_s: f64,
    pub aero: Option<bool>,
    pub tps_frac: Option<f64>,
    pub isru: bool,
    pub power_rtg: bool,
    pub target_ratio: f64,
    pub beneficiate: Option<bool>,
    pub dv_capture_m_s: f64,
    pub relax: bool,
    /// `_ep_layout`: 0 is None, else `FREE`, `ONE` or `TWO`
    pub layout: u8,
}

/// calc's `_EXACT_REPAIRS` and `_LAST_AIM`: a repair past the first three
/// aims under the ceiling (`finish_settle_repairs`).
pub const EXACT_REPAIRS: i64 = 3;
const LAST_AIM: f64 = if cfg!(feature = "planted_aim_defect") { 0.985 } else { 0.99 };

pub fn aim(repair_depth: i64) -> f64 {
    if repair_depth >= EXACT_REPAIRS { LAST_AIM } else { 1.0 }
}

/// `_ep_layout`: one stage flown home, a unit per leg, or the lighter of each pass.
pub const ONE: u8 = 1;
pub const TWO: u8 = 2;
pub const FREE: u8 = 3;

/// Whether calc's frame splits into the three layouts rather than solving.
pub fn splits_layout(r: &Run, c: &Combo, x: &Cand, flown: bool) -> bool {
    r.separate_ep_units && r.search_ep_layout && r.model_low_thrust_time && c.dv_penalty > 1.0
        && x.layout == 0 && !(x.isru && !flown)
}

/// What these sections hand the loop, by `SizingLoop.run`'s keyword.
pub struct LoopIn {
    pub f: Vec<(&'static str, f64)>,
    pub b: Vec<(&'static str, bool)>,
    /// the penalised return Δv (`dv_ret_m_s` after the penalty), which the
    /// mission duration reads (M3d); not a loop keyword
    pub dv_ret_m_s: f64,
}

pub enum Exit {
    /// Python returns None before the loop
    Refuse,
    /// not reproduced exactly: the reason, counted
    HandBack(&'static str),
    Loop(LoopIn),
}

pub fn to_loop(r: &Run, body: &Body, c: &Combo, x: &Cand) -> Exit {
    if c.leo_cap <= 0.0 {
        return Exit::Refuse;
    }
    let tank_frac = if r.model_tank_mass { c.tank_frac } else { 0.0 };
    let dv_penalty = c.dv_penalty;
    let dv_out_m_s = x.dv_out_m_s * dv_penalty;
    let dv_ret_m_s = x.dv_ret_m_s * dv_penalty;
    let aero = x.aero.unwrap_or(r.uses_tps);
    let tps_frac = if aero { x.tps_frac.unwrap_or(r.heat_shield_frac_of_payload) } else { 0.0 };

    let (mut isru_feed_per_kg_prop, mut isru_water_per_kg_prop) = (0.0, 0.0);
    if x.isru {
        let Some(ratio) = c.isru_ratio else { return Exit::Refuse };
        isru_feed_per_kg_prop = ratio;
        isru_water_per_kg_prop = c.isru_water_per_kg_prop;
    }
    let mut isru_process_wh_per_kg = 0.0;
    if x.isru && r.model_isru_processing {
        if let Some(wh) = c.isru_processing_wh {
            if wh.is_nan() {
                return Exit::Refuse;
            }
            isru_process_wh_per_kg = wh;
        }
    }
    let [dig_wh, benef_wh, _base_w_per_kg, ep_eff, ep_kg_per_kw, rtg_w_per_kg,
         ppu_only_kg_per_kw, _dark_frac_raw, _storage_wh_per_kg, _storage_eta,
         _baseline_dark_h, containment_per_kg] = body.ops;
    let ep_w_per_kg = body.solar_w_per_kg;
    let mut plant_w_per_kg = body.plant_w_per_kg_solar;
    let mut power_is_rtg = false;
    if x.power_rtg {
        if rtg_w_per_kg <= 0.0 {
            return Exit::Refuse;
        }
        plant_w_per_kg = rtg_w_per_kg;
        power_is_rtg = true;
    }
    let beneficiate = x.beneficiate.unwrap_or(r.use_beneficiation);
    let target_ratio = if beneficiate { x.target_ratio } else { 1.0 };
    let is_electric = r.model_low_thrust_time && dv_penalty > 1.0;
    // `_ep_device_consts`
    let (mut eff_used, mut thruster_kg_per_n, mut ppu_kg_per_kw) = (ep_eff, 0.0, ep_kg_per_kw);
    if is_electric {
        if let Some(e) = c.thruster_eff_row {
            eff_used = e;
        }
        if let Some(k) = c.thruster_kg_per_n_row {
            thruster_kg_per_n = k;
            ppu_kg_per_kw = ppu_only_kg_per_kw;
        }
    }
    let models_boiloff = r.model_propellant_boiloff && c.boiloff_pct > 0.0 && !x.isru;

    // the loop set-up
    let refinery_rate = if body.has_refinery { r.refinery_throughput } else { 0.0 };
    let isru_plant_rate = if isru_process_wh_per_kg > 0.0 { r.isru_plant_throughput } else { 0.0 };
    let isp_s_val = c.isp_s_val;
    let boiloff_pct = c.boiloff_pct;
    let mut dv_ret_stored = dv_ret_m_s;
    if r.model_return_coast_boiloff && r.model_propellant_boiloff && boiloff_pct > 0.0
        && x.dv_capture_m_s > 0.0
    {
        let ve = isp_s_val * r.g0;
        if ve == 0.0 {
            return Exit::HandBack("zero_div");
        }
        let cruise_yr = py_max(0.5, 0.000_23 * dv_ret_m_s);
        let Some(r_capture) = py_exp(x.dv_capture_m_s * dv_penalty / ve) else { return Exit::HandBack("overflow") };
        let Some(e_ret) = py_exp(dv_ret_m_s / ve) else { return Exit::HandBack("overflow") };
        let Some(e_boil) = py_exp(boiloff_pct / 100.0 * cruise_yr * 365.25) else { return Exit::HandBack("overflow") };
        if r_capture == 0.0 {
            return Exit::HandBack("zero_div");
        }
        let r_coast = e_ret / r_capture * (1.0 + e_boil * (r_capture - 1.0));
        let Some(lg) = crate::sizing::py_log(r_coast) else { return Exit::HandBack("domain") };
        dv_ret_stored = isp_s_val * r.g0 * lg;
    }
    let stay_est_yr = r.station_keeping_floor_yr + body.window_wait_yr;
    let outbound_yr = py_max(0.5, 0.000_23 * dv_out_m_s);

    let f = vec![
        ("leo_cap", c.leo_cap), ("isp_s_val", isp_s_val), ("dv_out_m_s", dv_out_m_s),
        ("dv_ret_stored", dv_ret_stored), ("dv_ret_eff", dv_ret_stored),
        ("tps_frac", tps_frac), ("tank_frac", tank_frac),
        ("structure_frac", body.structure_frac), ("structure_frac_eff", body.structure_frac),
        ("mineable_kg", body.mineable_kg), ("throughput_cap_kg", body.throughput_cap_kg),
        ("window_wait_yr", body.window_wait_yr), ("stay_est_yr", stay_est_yr),
        ("outbound_yr", outbound_yr), ("boiloff_pct", boiloff_pct),
        ("boiloff_factor", 1.0), ("eff_used", eff_used), ("ep_w_per_kg", ep_w_per_kg),
        ("ppu_kg_per_kw", ppu_kg_per_kw), ("thruster_kg_per_n", thruster_kg_per_n),
        ("isru_feed_per_kg_prop", isru_feed_per_kg_prop),
        ("isru_water_per_kg_prop", isru_water_per_kg_prop),
        ("isru_process_wh_per_kg", isru_process_wh_per_kg),
        ("isru_plant_rate", isru_plant_rate), ("refinery_rate", refinery_rate),
        ("target_ratio", target_ratio), ("dig_wh", dig_wh), ("benef_wh", benef_wh),
        ("containment_per_kg", containment_per_kg), ("water_wh", r.water_wh),
        ("plant_w_per_kg", plant_w_per_kg),
        ("power_system_kg", 0.0), ("ep_system_kg", 0.0), ("refinery_kg", 0.0),
        ("isru_feed_kg", 0.0), ("isru_prop_kg", 0.0), ("containment_frac", 0.0),
        ("ep_power_watts", 0.0), ("ep_thrust_yr", 0.0), ("ep_thrust_n", 0.0),
        ("processing_power_watts", 0.0), ("ep_ret_share", 0.0),
    ];
    let b = vec![
        ("separate_ep", r.separate_ep_units), ("models_boiloff", models_boiloff),
        ("is_electric", is_electric), ("isru", x.isru), ("beneficiate", beneficiate),
        ("power_is_rtg", power_is_rtg), ("damp", r.damp_sizing_loop), ("relax", x.relax),
        ("hold_one", x.layout == ONE), ("hold_two", x.layout == TWO),
    ];
    let _ = (aero, isru_water_per_kg_prop);
    Exit::Loop(LoopIn { f, b, dv_ret_m_s })
}

// ── M3b (master v1.94.0): the loop natively, and the exits after it ─────────

/// What the exits read besides the loop's own answer.
pub struct After {
    pub relax_oscillating_sizing: bool,
    pub repair_depth: i64,
    pub max_repairs: i64,
    pub damped_steps: i64,
    /// `_relax`: None, or the half-step flag a relax-pair child carries
    pub relax: Option<bool>,
    pub resize_load: bool,
    pub payload_cap: Option<f64>,
    pub mining_hardware_kg: f64,
    pub rtg_max_power_w: f64,
    pub station_keeping_floor_yr: f64,
    pub throughput_cap_kg: f64,
    pub mineable_kg: f64,
    pub window_wait_yr: f64,
    pub isru_plant_rate: f64,
}

/// One nested `_evaluate_combo_at_ratio` call the exits ask for:
/// `(payload_cap_kg, _repair_depth, _damped_steps, _relax, _resize_load)`.
pub type Recurse = (Option<f64>, i64, i64, Option<bool>, bool);

pub enum Next {
    Refuse(&'static str),
    Recurse(Vec<Recurse>),
    Continue { hardware_total_kg: f64 },
    HandBack(&'static str),
}

/// After the loop: its own refusal, the two refits, the viability and
/// damping refusals, the relax pair, else the hardware total the volume cap
/// reads.  Each is the Python's expression in the Python's order.
pub fn after_loop(ran: &crate::sizing::Ran, a: &After) -> Next {
    use crate::{py_div, py_min};
    if ran.kind == crate::sizing::KIND_FALLBACK {
        return Next::HandBack("loop_fallback");
    }
    if ran.nan {
        return Next::HandBack("nan");
    }
    let damped = a.damped_steps + ran.damped_here as i64;
    match ran.kind {
        k if k == crate::sizing::KIND_REFUSE => return Next::Refuse("loop"),
        k if k == crate::sizing::KIND_REFIT_FEED => {
            let (p, fuel, fpp) = ran.args.unwrap();
            let budget = py_min(a.throughput_cap_kg, a.mineable_kg);
            let dry = ran.return_dry_kg;
            let sfe = ran.structure_frac_eff;
            let Some(per_load) = py_div(fuel, p * (1.0 + sfe) + dry) else { return Next::HandBack("zero_div") };
            let Some(cap) = py_div(budget - per_load * dry, fpp + per_load * (1.0 + sfe)) else { return Next::HandBack("zero_div") };
            if !(0.0 < cap && cap < p) || a.repair_depth >= a.max_repairs {
                return Next::Refuse("refit_feed");
            }
            return Next::Recurse(vec![(Some(cap * aim(a.repair_depth)), a.repair_depth + 1, damped, None, a.resize_load)]);
        }
        k if k == crate::sizing::KIND_REFIT_PLANT => {
            let (p, watts, dig_yr) = ran.args.unwrap();
            if a.repair_depth >= a.max_repairs {
                return Next::Refuse("refit_plant");
            }
            let Some(s1) = py_div(a.rtg_max_power_w, watts) else { return Next::HandBack("zero_div") };
            let Some(s2) = py_div(a.station_keeping_floor_yr, dig_yr) else { return Next::HandBack("zero_div") };
            let scale = py_min(s1, s2);
            return Next::Recurse(vec![(Some(p * scale * (1.0 - 1e-9) * aim(a.repair_depth)), a.repair_depth + 1, damped, None, a.resize_load)]);
        }
        _ => {}
    }
    if !ran.viable {
        return Next::Refuse("not_viable");
    }
    if ran.damped_here > 0 && !ran.converged {
        return Next::Refuse("damped_not_converged");
    }
    if a.relax_oscillating_sizing && !ran.converged && a.relax.is_none() {
        return Next::Recurse(vec![
            (a.payload_cap, a.repair_depth, damped, Some(false), a.resize_load),
            (a.payload_cap, a.repair_depth, damped, Some(true), a.resize_load),
        ]);
    }
    let plant = if a.isru_plant_rate > 0.0 {
        match crate::sizing::refinery_plant_kg_pub(ran.isru_prop_kg, ran.stay_est_yr - a.window_wait_yr, a.isru_plant_rate) {
            Some(v) => v,
            None => return Next::HandBack("refinery_plant"),
        }
    } else {
        0.0
    };
    Next::Continue {
        hardware_total_kg: a.mining_hardware_kg + ran.power_system_kg + ran.ep_system_kg + ran.refinery_kg + plant,
    }
}

// ── M3c1 (master v1.95.0): the volume and throughput caps, the mass balance ─

/// What the first part of the settle-up reads besides the loop's state.
pub struct Settle1 {
    /// `float(asteroid_row["density_gcm3"])`, None when absent
    pub density_gcm3: Option<f64>,
    /// `vconsts[0]`
    pub fairing_m3: f64,
    pub throughput_cap_kg: f64,
    pub mineable_kg: f64,
    pub isru: bool,
    pub beneficiate: bool,
    pub target_ratio: f64,
    pub models_boiloff: bool,
    pub payload_cap: Option<f64>,
    pub repair_depth: i64,
    pub damped_steps: i64,
    pub resize_load: bool,
    pub model_isru_feed_budget: bool,
    pub reclose_volume_capped_hold: bool,
    // the loop's state
    pub isru_feed_kg: f64,
    pub trial_payload: Option<f64>,
    pub return_dry_kg: f64,
    pub structure_frac_eff: f64,
    pub damped_here: i64,
    /// `cascade["max_payload_kg"]`, `["r_ret"]`, `["r_out"]`
    pub max_payload_kg: f64,
    pub r_ret: f64,
    pub r_out: f64,
}

/// The locals the containment settle reads, in Python's names.
pub struct Settled1 {
    pub f: Vec<(&'static str, f64)>,
    pub b: Vec<(&'static str, bool)>,
}

pub enum Next1 {
    Refuse,
    /// a nested call whose answer, when not None, is the frame's; otherwise
    /// the frame goes on with `Settled1` (the two repairs here are of that kind);
    /// true for the volume reclose, whose answer Python marks as not fitting
    Try(Recurse, Box<Next1>, bool),
    Continue(Settled1),
    HandBack(&'static str),
}

/// From the volume cap to the beneficiation mass balance, in Python's order.
pub fn settle1(x: &Settle1) -> Next1 {
    use crate::{py_div, py_min};
    let d = match x.density_gcm3 {
        Some(v) if !v.is_nan() && v > 0.0 => v,
        _ => 2.0,
    };
    let bulk_density_kg_per_L = d;
    let fairing_m3 = x.fairing_m3;
    let usable_return_m3 = 0.25 * fairing_m3;
    let volume_capacity_kg = usable_return_m3 * 1000.0 * bulk_density_kg_per_L;
    let ore_throughput_kg = py_max(0.0, x.throughput_cap_kg - x.isru_feed_kg);
    let ore_mineable_kg = py_max(0.0, x.mineable_kg - x.isru_feed_kg);
    let ratio = if x.beneficiate { x.target_ratio } else { 1.0 };
    let damped = x.damped_steps + x.damped_here;
    // the ISRU feed budget: a refit tried, the frame goes on if it answers None
    let mut tried: Option<Recurse> = None;
    if x.model_isru_feed_budget && x.isru && x.repair_depth < EXACT_REPAIRS {
        let Some(tp) = x.trial_payload else { return Next1::HandBack("unset") };
        if tp * ratio + x.isru_feed_kg > py_min(x.throughput_cap_kg, x.mineable_kg) + 1e-6 {
            // `_refit_to_feed_budget(trial_payload, isru_feed_kg, ratio)`
            let budget = py_min(x.throughput_cap_kg, x.mineable_kg);
            let dry = x.return_dry_kg;
            let sfe = x.structure_frac_eff;
            let Some(per_load) = py_div(x.isru_feed_kg, tp * (1.0 + sfe) + dry) else { return Next1::HandBack("zero_div") };
            let Some(cap) = py_div(budget - per_load * dry, ratio + per_load * (1.0 + sfe)) else { return Next1::HandBack("zero_div") };
            if 0.0 < cap && cap < tp {
                tried = Some((Some(cap), x.repair_depth + 1, damped, None, x.resize_load));
            }
        }
    }
    let rest = settle1_rest(x, bulk_density_kg_per_L, fairing_m3, usable_return_m3,
                            volume_capacity_kg, ore_throughput_kg, ore_mineable_kg, damped);
    match tried {
        Some(r) => Next1::Try(r, Box::new(rest), false),
        None => rest,
    }
}

#[allow(clippy::too_many_arguments)]
fn settle1_rest(
    x: &Settle1, bulk_density_kg_per_L: f64, fairing_m3: f64, usable_return_m3: f64,
    volume_capacity_kg: f64, ore_throughput_kg: f64, ore_mineable_kg: f64, damped: i64,
) -> Next1 {
    use crate::py_min;
    let mut m_payload_demand = py_min(x.max_payload_kg, ore_mineable_kg);
    if let Some(cap) = x.payload_cap {
        if m_payload_demand > cap {
            m_payload_demand = cap;
        }
    }
    let volume_fits = m_payload_demand <= volume_capacity_kg;
    let mut throughput_fits = m_payload_demand <= ore_throughput_kg;
    let m_payload = if x.beneficiate {
        py_min(m_payload_demand, volume_capacity_kg)
    } else {
        py_min(py_min(m_payload_demand, volume_capacity_kg), ore_throughput_kg)
    };
    if m_payload <= 0.0 || m_payload.is_nan() {
        // `if m_payload <= 0: return None`; a NaN goes on in Python: hand back
        return if m_payload.is_nan() { Next1::HandBack("nan") } else { Next1::Refuse };
    }
    let mut reclose: Option<Recurse> = None;
    if x.reclose_volume_capped_hold && x.models_boiloff && !volume_fits
        && m_payload == volume_capacity_kg && x.repair_depth < EXACT_REPAIRS
    {
        reclose = Some((Some(volume_capacity_kg), x.repair_depth + 1, damped, None, x.resize_load));
    }
    let (feed_kg, concentration_ratio) = if x.beneficiate {
        let feed = py_min(py_min(m_payload * x.target_ratio, ore_throughput_kg), ore_mineable_kg);
        let feed = py_max(feed, m_payload);
        throughput_fits = feed <= ore_throughput_kg;
        (feed, if m_payload > 0.0 { feed / m_payload } else { 1.0 })
    } else {
        (m_payload, 1.0)
    };
    let return_volume_m3 = m_payload / bulk_density_kg_per_L / 1000.0;
    let done = Settled1 {
        f: vec![
            ("bulk_density_kg_per_L", bulk_density_kg_per_L), ("fairing_m3", fairing_m3),
            ("usable_return_m3", usable_return_m3), ("volume_capacity_kg", volume_capacity_kg),
            ("ore_throughput_kg", ore_throughput_kg), ("ore_mineable_kg", ore_mineable_kg),
            ("m_payload_demand", m_payload_demand), ("m_payload", m_payload),
            ("feed_kg", feed_kg), ("concentration_ratio", concentration_ratio),
            ("return_volume_m3", return_volume_m3), ("r_ret", x.r_ret), ("r_out", x.r_out),
        ],
        b: vec![("volume_fits", volume_fits), ("throughput_fits", throughput_fits)],
    };
    match reclose {
        Some(r) => Next1::Try(r, Box::new(Next1::Continue(done)), true),
        None => Next1::Continue(done),
    }
}

// ── M3c2a (master v1.95.0): the containment settle ─────────────────────────

pub struct Settle2a {
    pub m_payload: f64,
    pub feed_kg: f64,
    pub r_ret: f64,
    pub k_ret: f64,
    pub k_out: f64,
    pub refine_wh: f64,
    pub hold_water: Option<f64>,
    /// `_cargo_water_kg(...)` or the hold's water; 0.0 when not needed
    pub cargo_water_kg: f64,
    pub model_volatile_containment: bool,
    pub containment_per_kg: f64,
    pub structure_frac: f64,
    pub return_vehicle_dry_kg: f64,
    pub ep_system_kg: f64,
    pub ep_ret_share: f64,
    pub separate_ep: bool,
    pub carry_ep_home: bool,
    pub tps_frac: f64,
    pub tank_frac: f64,
    pub isru: bool,
    pub isru_feed_per_kg_prop: f64,
    pub isru_water_per_kg_prop: f64,
    pub isru_prop_kg: f64,
    pub isru_feed_kg: f64,
    pub model_isru_feed_budget: bool,
    pub throughput_cap_kg: f64,
    pub mineable_kg: f64,
    /// the loop's `return_dry_kg`, which the feed-budget refit reads
    pub return_dry_kg: f64,
    pub repair_depth: i64,
    pub max_repairs: i64,
    pub damped: i64,
    pub resize_load: bool,
}

pub enum Next2 {
    Refuse,
    Recurse(Recurse),
    Continue(Vec<(&'static str, f64)>, Option<f64>),
    HandBack(&'static str),
}

/// From the containment settle to the ISRU books, in Python's order.
pub fn settle2a(x: &Settle2a) -> Next2 {
    use crate::{py_div, py_min};
    let m_payload = x.m_payload;
    let mut containment_frac = 0.0;
    if x.model_volatile_containment && m_payload > 0.0 {
        let Some(q) = py_div(x.cargo_water_kg, m_payload) else { return Next2::HandBack("zero_div") };
        containment_frac = x.containment_per_kg * py_min(1.0, q);
    }
    let structure_frac_eff = x.structure_frac + containment_frac;
    let m_dry_return = x.return_vehicle_dry_kg + structure_frac_eff * m_payload;
    let m_containment_kg = containment_frac * m_payload;
    let carried_ep_kg = if x.separate_ep {
        x.ep_system_kg * x.ep_ret_share
    } else if x.carry_ep_home {
        x.ep_system_kg
    } else {
        0.0
    };
    let m_tps = x.tps_frac * (m_payload + m_dry_return + carried_ep_kg);
    let m_after_return = x.k_ret * (1.0 + x.tps_frac)
        * (m_payload * (1.0 + structure_frac_eff) + x.return_vehicle_dry_kg + carried_ep_kg);
    let m_return_prop = m_after_return * (x.r_ret - 1.0);
    let m_tank_return = x.tank_frac * m_return_prop;
    let (mut isru_prop_kg, mut isru_feed_kg) = (x.isru_prop_kg, x.isru_feed_kg);
    if x.isru {
        isru_prop_kg = m_return_prop;
        isru_feed_kg = isru_prop_kg * x.isru_feed_per_kg_prop;
        if x.model_isru_feed_budget {
            if isru_feed_kg + x.feed_kg > py_min(x.throughput_cap_kg, x.mineable_kg) + 1e-6 {
                // `return _refit_to_feed_budget(m_payload, isru_feed_kg, feed_kg / m_payload)`
                let Some(fpp) = py_div(x.feed_kg, m_payload) else { return Next2::HandBack("zero_div") };
                let budget = py_min(x.throughput_cap_kg, x.mineable_kg);
                let dry = x.return_dry_kg;
                let sfe = structure_frac_eff;
                let Some(per_load) = py_div(isru_feed_kg, m_payload * (1.0 + sfe) + dry) else { return Next2::HandBack("zero_div") };
                let Some(cap) = py_div(budget - per_load * dry, fpp + per_load * (1.0 + sfe)) else { return Next2::HandBack("zero_div") };
                if !(0.0 < cap && cap < m_payload) || x.repair_depth >= x.max_repairs {
                    return Next2::Refuse;
                }
                return Next2::Recurse((Some(cap * aim(x.repair_depth)), x.repair_depth + 1, x.damped, None, x.resize_load));
            }
        } else if isru_feed_kg + x.feed_kg > x.throughput_cap_kg + 1e-6 {
            return Next2::Refuse;
        }
    }
    let isru_water_kg = if x.isru { isru_prop_kg * x.isru_water_per_kg_prop } else { 0.0 };
    Next2::Continue(vec![
        ("cargo_water_kg", x.cargo_water_kg), ("refine_wh", x.refine_wh),
        ("containment_frac", containment_frac), ("structure_frac_eff", structure_frac_eff),
        ("m_dry_return", m_dry_return), ("m_containment_kg", m_containment_kg),
        ("carried_ep_kg", carried_ep_kg), ("m_tps", m_tps), ("k_ret_c", x.k_ret),
        ("k_out_c", x.k_out), ("m_after_return", m_after_return),
        ("m_return_prop", m_return_prop), ("m_tank_return", m_tank_return),
        ("isru_prop_kg", isru_prop_kg), ("isru_feed_kg", isru_feed_kg),
        ("isru_water_kg", isru_water_kg),
    ], x.hold_water)
}

// ── M3c2b (master v1.95.0): the plant settle ───────────────────────────────

pub struct Settle2b {
    // M3c1 and M3c2a
    pub m_payload: f64,
    pub feed_kg: f64,
    pub fairing_m3: f64,
    pub r_ret: f64,
    pub r_out: f64,
    pub cargo_water_kg: f64,
    pub refine_wh: f64,
    pub structure_frac_eff: f64,
    pub m_dry_return: f64,
    pub carried_ep_kg: f64,
    pub m_tps: f64,
    pub k_ret: f64,
    pub k_out: f64,
    pub m_return_prop: f64,
    pub m_tank_return: f64,
    pub isru_prop_kg: f64,
    pub isru_feed_kg: f64,
    pub isru_water_kg: f64,
    // M3a and the loop
    pub dig_wh: f64,
    pub benef_wh: f64,
    pub water_wh: f64,
    pub refinery_rate: f64,
    pub isru_plant_rate: f64,
    pub isru_process_wh_per_kg: f64,
    pub plant_w_per_kg: f64,
    pub power_is_rtg: bool,
    pub isp_s_val: f64,
    pub dv_out_m_s: f64,
    pub dv_ret_eff: f64,
    pub tps_frac: f64,
    pub tank_frac: f64,
    pub leo_cap: f64,
    pub is_electric: bool,
    pub beneficiate: bool,
    pub isru: bool,
    pub ep_system_kg: f64,
    pub ep_thrust_n: f64,
    pub ep_thrust_yr: f64,
    // the config and the propellant
    pub mining_hardware_kg: f64,
    pub mine_rate_kg_per_day: f64,
    pub station_keeping_floor_yr: f64,
    pub model_raw_excavation_power: bool,
    pub model_water_liberation: bool,
    pub rtg_max_power_w: f64,
    pub refit_rtg_ceiling: bool,
    pub launch_capacity_rtol: f64,
    pub repair_settled_overshoot: bool,
    pub model_launch_liquid_volume: bool,
    pub size_ep_on_flown_load: bool,
    pub return_vehicle_dry_kg: f64,
    pub density_kg_per_l: f64,
    pub g0: f64,
    pub repair_depth: i64,
    pub max_repairs: i64,
    pub damped: i64,
    pub resize_load: bool,
}

/// From the dig clock to the flown cascade, in Python's order.
pub fn settle2b(x: &Settle2b) -> Next2 {
    use crate::{py_div, py_min};
    let hours = |yr: f64| yr * 365.25 * 24.0;
    // mining_duration_yr(feed_kg + isru_feed_kg, config)
    let mining_yr = if x.mine_rate_kg_per_day <= 0.0 {
        x.station_keeping_floor_yr
    } else {
        let Some(dig) = py_div(x.feed_kg + x.isru_feed_kg, x.mine_rate_kg_per_day * 365.25) else { return Next2::HandBack("zero_div") };
        py_max(x.station_keeping_floor_yr, dig)
    };
    let mut processing_power_watts = 0.0;
    if x.beneficiate || x.isru || x.model_raw_excavation_power {
        // processing_power_w(feed + isru_feed, m_payload if beneficiate else 0.0, mining_yr, dig, benef)
        let conc = if x.beneficiate { x.m_payload } else { 0.0 };
        processing_power_watts = if mining_yr <= 0.0 {
            0.0
        } else {
            let e = x.dig_wh * py_max(x.feed_kg + x.isru_feed_kg, 0.0) + x.benef_wh * py_max(conc, 0.0);
            match py_div(e, hours(mining_yr)) { Some(v) => v, None => return Next2::HandBack("zero_div") }
        };
    }
    let mut water_kg = 0.0;
    if x.model_water_liberation {
        water_kg = x.isru_water_kg + x.cargo_water_kg;
    }
    if water_kg > 0.0 && mining_yr > 0.0 {
        processing_power_watts += x.water_wh * water_kg / hours(mining_yr);
    }
    let (mut refinery_power_watts, mut refinery_kg) = (0.0, 0.0);
    if x.refine_wh > 0.0 && mining_yr > 0.0 {
        refinery_power_watts = x.refine_wh / hours(mining_yr);
        processing_power_watts += refinery_power_watts;
        refinery_kg = match crate::sizing::refinery_plant_kg_pub(x.m_payload, mining_yr, x.refinery_rate) {
            Some(v) => v, None => return Next2::HandBack("refinery_plant") };
    }
    let (mut isru_process_power_watts, mut isru_plant_kg) = (0.0, 0.0);
    if x.isru_process_wh_per_kg > 0.0 && x.isru_prop_kg > 0.0 && mining_yr > 0.0 {
        isru_process_power_watts = x.isru_process_wh_per_kg * x.isru_prop_kg / hours(mining_yr);
        processing_power_watts += isru_process_power_watts;
        isru_plant_kg = match crate::sizing::refinery_plant_kg_pub(x.isru_prop_kg, mining_yr, x.isru_plant_rate) {
            Some(v) => v, None => return Next2::HandBack("refinery_plant") };
    }
    let power_system_kg = if processing_power_watts > 0.0 {
        if x.power_is_rtg && processing_power_watts > x.rtg_max_power_w {
            if !x.refit_rtg_ceiling || x.repair_depth >= x.max_repairs {
                return Next2::Refuse;
            }
            // `_refit_to_plant_ceiling(m_payload, processing_power_watts, mining_yr)`
            let Some(s1) = py_div(x.rtg_max_power_w, processing_power_watts) else { return Next2::HandBack("zero_div") };
            let Some(s2) = py_div(x.station_keeping_floor_yr, mining_yr) else { return Next2::HandBack("zero_div") };
            let cap = x.m_payload * py_min(s1, s2) * (1.0 - 1e-9);
            return Next2::Recurse((Some(cap * aim(x.repair_depth)), x.repair_depth + 1, x.damped, None, x.resize_load));
        }
        if x.plant_w_per_kg > 0.0 { processing_power_watts / x.plant_w_per_kg } else { 0.0 }
    } else {
        0.0
    };
    let hardware_total_kg = x.mining_hardware_kg + power_system_kg + x.ep_system_kg + refinery_kg + isru_plant_kg;
    // _downstream_of_hardware
    let m_at_asteroid = hardware_total_kg + x.m_dry_return + x.m_tps + x.m_tank_return
        + if x.isru { 0.0 } else { x.m_return_prop };
    let m_outbound_prop = m_at_asteroid * x.k_out * (x.r_out - 1.0);
    let m_tank_outbound = x.tank_frac * m_outbound_prop;
    let m_launch = m_at_asteroid + m_tank_outbound + m_outbound_prop;
    if m_launch > x.leo_cap * (1.0 + x.launch_capacity_rtol) {
        if x.repair_settled_overshoot && x.repair_depth < x.max_repairs {
            let Some(o) = crate::solve(
                x.g0, x.leo_cap, x.isp_s_val, x.dv_out_m_s, x.dv_ret_eff,
                hardware_total_kg - x.carried_ep_kg, x.return_vehicle_dry_kg + x.carried_ep_kg,
                x.tps_frac, x.isru, x.structure_frac_eff, x.tank_frac)
            else { return Next2::HandBack("solver") };
            let cap = match o {
                crate::Outcome::Infeasible { .. } => 0.0,
                crate::Outcome::Isru { m_payload_max, .. } | crate::Outcome::Full { m_payload_max, .. } => m_payload_max,
            };
            if 0.0 < cap && cap < x.m_payload {
                return Next2::Recurse((Some(cap * aim(x.repair_depth)), x.repair_depth + 1, x.damped, None, x.resize_load));
            }
        }
        return Next2::Refuse;
    }
    if x.model_launch_liquid_volume {
        let liquid_kg = m_outbound_prop + if x.isru { 0.0 } else { x.m_return_prop };
        let room_kg = x.fairing_m3 * 1000.0 * x.density_kg_per_l;
        if 0.0 < room_kg && room_kg < liquid_kg {
            if x.repair_depth >= x.max_repairs {
                return Next2::Refuse;
            }
            let sfe = x.structure_frac_eff;
            let per_kg_after = x.k_ret * (1.0 + x.tps_frac) * (1.0 + sfe);
            let per_kg_return = per_kg_after * (x.r_ret - 1.0);
            let per_kg_out = (sfe + x.tps_frac * (1.0 + sfe) + x.tank_frac * per_kg_return
                              + if x.isru { 0.0 } else { per_kg_return })
                * x.k_out * (x.r_out - 1.0);
            let per_kg_liquid = per_kg_out + if x.isru { 0.0 } else { per_kg_return };
            let Some(q) = py_div(liquid_kg - room_kg, per_kg_liquid) else { return Next2::HandBack("zero_div") };
            let cap = x.m_payload - q;
            if cap > 0.0 {
                return Next2::Recurse((Some(cap * (1.0 - 1e-9) * aim(x.repair_depth)), x.repair_depth + 1, x.damped, None, x.resize_load));
            }
            return Next2::Refuse;
        }
    }
    let mut ep_thrust_yr = x.ep_thrust_yr;
    if x.is_electric && x.size_ep_on_flown_load && x.ep_thrust_n > 0.0 {
        // ep_thrust_required_n(m_outbound_prop + m_return_prop, isp_s_val, 1.0) / ep_thrust_n
        let m = m_outbound_prop + x.m_return_prop;
        let req = if m <= 0.0 || x.isp_s_val <= 0.0 {
            0.0
        } else {
            m * (x.isp_s_val * x.g0) / (1.0 * 365.25 * 24.0 * 3600.0)
        };
        ep_thrust_yr = req / x.ep_thrust_n;
    }
    Next2::Continue(vec![
        ("mining_yr", mining_yr), ("processing_power_watts", processing_power_watts),
        ("water_kg", water_kg), ("refinery_power_watts", refinery_power_watts),
        ("refinery_kg", refinery_kg), ("isru_process_power_watts", isru_process_power_watts),
        ("isru_plant_kg", isru_plant_kg), ("power_system_kg", power_system_kg),
        ("hardware_total_kg", hardware_total_kg), ("m_at_asteroid", m_at_asteroid),
        ("m_outbound_prop", m_outbound_prop), ("m_tank_outbound", m_tank_outbound),
        ("m_launch", m_launch), ("ep_thrust_yr", ep_thrust_yr),
    ], None)
}

// ── M3d (master v1.95.0): the delivered value and the mission shape ────────

extern "C" {
    fn fmod(x: f64, y: f64) -> f64;
}

/// CPython's `float.__floordiv__` (`float_floor_div` through `_float_div_mod`):
/// None where Python raises (a zero divisor) or for a non-finite operand.
pub(crate) fn py_floordiv(vx: f64, wx: f64) -> Option<f64> {
    if wx == 0.0 || !vx.is_finite() || !wx.is_finite() {
        return None;
    }
    let m = unsafe { fmod(vx, wx) };
    let mut div = (vx - m) / wx;
    if m != 0.0 {
        if (wx < 0.0) != (m < 0.0) {
            div -= 1.0;
        }
    }
    if div != 0.0 {
        let mut fl = div.floor();
        if div - fl > 0.5 {
            fl += 1.0;
        }
        Some(fl)
    } else {
        Some(0.0f64.copysign(vx / wx))
    }
}

/// Python's built-in `sum()` over floats, started from the int 0, as CPython
/// 3.12+ computes it: the first term is `0 + x` (`0.0 + x`), the rest are
/// added with Neumaier's compensated summation, and the compensation is
/// added once at the end when it is non-zero and finite.  Plain addition
/// differs from it in the last place (M3d found it on the hold's volume).
pub(crate) fn py_sum(xs: &[f64]) -> f64 {
    let Some((first, rest)) = xs.split_first() else { return 0.0 };
    let mut f = 0.0 + *first;
    let mut c = 0.0f64;
    for &x in rest {
        let t = f + x;
        if f.abs() >= x.abs() {
            c += (f - t) + x;
        } else {
            c += (x - t) + f;
        }
        f = t;
    }
    if c != 0.0 && c.is_finite() {
        f += c;
    }
    f
}

/// `int(x)` of a float: truncation, None where Python raises or past 2**53.
fn py_int(x: f64) -> Option<i64> {
    if !x.is_finite() { return None; }
    let t = x.trunc();
    if t.abs() >= 9_007_199_254_740_992.0 { return None; }
    Some(t as i64)
}

pub struct Shape<'a> {
    pub m_payload: f64,
    pub feed_kg: f64,
    pub beneficiate: bool,
    pub has_phases: bool,
    /// the knapsack's answer when beneficiating with phases (`Some(None)`: the empty load)
    pub mix: Option<Option<(f64, f64, Vec<(String, f64)>, String, f64)>>,
    pub bulk_value_per_kg: f64,
    pub bulk_density_kg_per_l: f64,
    pub usable_return_m3: f64,
    pub return_volume_m3: f64,
    pub model_cargo_volume: bool,
    pub phase_density: &'a [(String, f64)],
    pub mining_yr: f64,
    pub window_wait_yr: f64,
    pub dv_out_m_s: f64,
    pub dv_ret_m_s: f64,
    pub is_electric: bool,
    pub ep_thrust_yr: f64,
    pub max_mission_duration_yr: f64,
    pub model_launch_windows: bool,
    pub synodic_yr: f64,
    pub model_rig_service_life: bool,
    pub life_yr: f64,
    pub max_trips_raw: f64,
    pub model_rig_calendar_cadence: bool,
    pub model_rig_trip_limit: bool,
    pub market_mode: &'a str,
    pub has_markets: bool,
    pub sell_surplus_at_discount: bool,
    pub surplus_price_fraction: f64,
    /// (name, frac, price, market kg, market key), in the phase table's order
    pub phases: &'a [(String, f64, f64, f64, String)],
    pub model_reliability: bool,
    /// `_ops_reliability_constants(ops_df)`: p_launch, mtbf_yr, p_first, alpha, p_mature
    pub reliability: (f64, f64, f64, f64, f64),
    pub repair_depth: i64,
    pub max_repairs: i64,
    pub damped: i64,
    pub resize_load: bool,
}

pub struct Shaped {
    pub f: Vec<(&'static str, f64)>,
    pub b: Vec<(&'static str, bool)>,
    pub payload_mix: Vec<(String, f64)>,
    pub dominant_phase: Option<String>,
    pub rig_trips: Option<(i64, i64, Option<i64>)>,
    pub sale_terms: Vec<(f64, f64, f64, String)>,
    pub market_mode: String,
}

pub enum Next3 {
    Refuse,
    Recurse(Recurse),
    Continue(Box<Shaped>),
    HandBack(&'static str),
}

pub fn shape(x: &mut Shape<'_>) -> Next3 {
    use crate::{py_div, py_exp, py_min};
    let (delivered, gross, payload_mix, dominant_phase, dominant_frac) = if x.beneficiate && x.has_phases {
        // M10: the knapsack's answer is moved out of `x`, not cloned
        match x.mix.take() {
            None => return Next3::HandBack("knapsack"),
            Some(None) => (0.0, 0.0, Vec::new(), None, 0.0),
            Some(Some((v, per, mix, dom, frac))) => (per, v, mix, Some(dom), frac),
        }
    } else {
        (x.bulk_value_per_kg, x.m_payload * x.bulk_value_per_kg, Vec::new(), None, 0.0)
    };
    let mut return_volume_m3 = x.return_volume_m3;
    let mut bulk_density = x.bulk_density_kg_per_l;
    if x.model_cargo_volume && !payload_mix.is_empty() && !x.phase_density.is_empty() {
        let mut terms = Vec::with_capacity(payload_mix.len());
        for (name, kg) in payload_mix.iter() {
            let d = x.phase_density.iter().find(|(n, _)| n == name).map(|(_, v)| *v).unwrap_or(bulk_density);
            let Some(t) = py_div(*kg, d) else { return Next3::HandBack("zero_div") };
            terms.push(t);
        }
        return_volume_m3 = py_sum(&terms) / 1000.0;
        let Some(q) = py_div(x.m_payload, return_volume_m3) else { return Next3::HandBack("zero_div") };
        bulk_density = q / 1000.0;
        if return_volume_m3 > x.usable_return_m3 {
            if x.repair_depth >= x.max_repairs {
                return Next3::Refuse;
            }
            let cap = x.m_payload * x.usable_return_m3 / return_volume_m3 * (1.0 - 1e-9);
            return Next3::Recurse((Some(cap * aim(x.repair_depth)), x.repair_depth + 1, x.damped, None, x.resize_load));
        }
    }
    let stay_yr = x.mining_yr + x.window_wait_yr;
    // asteroid_mission_duration_yr(dv_out, dv_ret, config, mining_yr=stay_yr)
    let outbound_yr = py_max(0.5, 0.000_23 * x.dv_out_m_s);
    let return_yr = py_max(0.5, 0.000_23 * x.dv_ret_m_s);
    let mut mission_duration_yr = py_max(1.0, outbound_yr + stay_yr + return_yr);
    if x.is_electric && x.ep_thrust_yr > 0.0 {
        mission_duration_yr = py_max(mission_duration_yr, x.ep_thrust_yr + stay_yr);
    }
    if mission_duration_yr > x.max_mission_duration_yr {
        return Next3::Refuse;
    }
    // campaign_cadence_yr(stay_yr, synodic_yr, config)
    let stay0 = py_max(0.0, stay_yr);
    let cadence_yr = if !x.model_launch_windows { stay0 } else { py_max(stay0, py_max(0.0, x.synodic_yr)) };
    // rig_trips_per_ship(ops_df, config, stay_yr, cadence_yr)
    let rig_trips = if !x.model_rig_service_life || stay_yr <= 0.0 {
        None
    } else {
        let Some(q) = py_floordiv(x.life_yr, stay_yr) else { return Next3::HandBack("floordiv") };
        let Some(qi) = py_int(q) else { return Next3::HandBack("overflow") };
        let mut calendar_cap = qi.max(1);
        if x.model_rig_calendar_cadence && cadence_yr != 0.0 && stay_yr <= x.life_yr {
            let Some(q2) = py_floordiv(x.life_yr - stay_yr, cadence_yr) else { return Next3::HandBack("floordiv") };
            let Some(q2i) = py_int(q2) else { return Next3::HandBack("overflow") };
            calendar_cap = 1 + q2i;
        }
        let mut trip_cap = None;
        if x.model_rig_trip_limit && x.max_trips_raw > 0.0 {
            let Some(r) = py_int(x.max_trips_raw) else { return Next3::HandBack("overflow") };
            trip_cap = Some(r.max(1));
        }
        let trips = match trip_cap { None => calendar_cap, Some(t) => calendar_cap.min(t) };
        Some((trips, calendar_cap, trip_cap))
    };
    let market_ready = mission_duration_yr > 0.0 && x.has_phases && x.has_markets;
    let saturation_applies = market_ready && x.market_mode == "elasticity";
    let capacity_applies = market_ready && x.market_mode == "capacity_cap";
    let surplus_frac = if x.sell_surplus_at_discount {
        py_min(1.0, py_max(0.0, x.surplus_price_fraction))
    } else {
        0.0
    };
    let mut sale_terms = Vec::new();
    if saturation_applies || capacity_applies {
        // M10: the names are borrowed (the mix's or the phase table's), not copied
        let sold: Vec<(&str, f64)> = if x.beneficiate && !payload_mix.is_empty() {
            payload_mix.iter().map(|(n, kg)| (n.as_str(), *kg)).collect()
        } else {
            let fracs: Vec<f64> = x.phases.iter().map(|p| p.1).collect();
            let frac_sum = py_sum(&fracs);
            if frac_sum > 0.0 {
                // a dict comprehension: a repeated name keeps its first place, last value
                let mut v: Vec<(&str, f64)> = Vec::new();
                for p in x.phases {
                    let kg = x.m_payload * p.1 / frac_sum;
                    match v.iter_mut().find(|(n, _)| *n == p.0) {
                        Some(e) => e.1 = kg,
                        None => v.push((p.0.as_str(), kg)),
                    }
                }
                v
            } else {
                Vec::new()
            }
        };
        for (phase, kg) in sold {
            let hit = x.phases.iter().find(|p| p.0 == phase);
            let price = hit.map(|p| p.2).unwrap_or(0.0);
            let Some(m) = x.phases.iter().find(|p| p.0 == phase) else { return Next3::HandBack("market_unknown") };
            sale_terms.push((kg, price, m.3, m.4.clone()));
        }
    }
    let (mut p_launch, mut p_cruise, mut p_first, mut rel_alpha, mut p_mature) = (1.0, 1.0, 1.0, 1.0, 1.0);
    if x.model_reliability {
        let (pl, mtbf, pf, al, pm) = x.reliability;
        p_launch = pl; p_first = pf; rel_alpha = al; p_mature = pm;
        p_cruise = if mtbf > 0.0 {
            match py_exp(-mission_duration_yr / mtbf) { Some(v) => v, None => return Next3::HandBack("overflow") }
        } else {
            1.0
        };
    }
    Next3::Continue(Box::new(Shaped {
        f: vec![
            ("delivered_value_per_kg", delivered), ("gross_value", gross),
            ("dominant_frac", dominant_frac), ("return_volume_m3", return_volume_m3),
            ("bulk_density_kg_per_L", bulk_density), ("stay_yr", stay_yr),
            ("mission_duration_yr", mission_duration_yr), ("cadence_yr", cadence_yr),
            ("surplus_frac", surplus_frac), ("p_launch", p_launch), ("p_cruise", p_cruise),
            ("p_first", p_first), ("rel_alpha", rel_alpha), ("p_mature", p_mature),
            ("gross_base", gross),
        ],
        b: vec![("market_ready", market_ready), ("saturation_applies", saturation_applies),
                ("capacity_applies", capacity_applies)],
        payload_mix, dominant_phase, rig_trips, sale_terms, market_mode: x.market_mode.to_string(),
    }))
}
