//! M2 of RATIO_SEARCH.md: `_mission_cost_prologue` in Rust (master v1.92.0).
//!
//! The N-independent half of the cost cascade, line for line, in the order
//! Python evaluates it: the same operations on the same operands in the same
//! order, so every slot is the same float.  It is NOT wired into a run yet:
//! `es_core.mission_cost_prologue(**kw)` exists for the replay
//! (`rust/es_core/verify_prologue.py`), which holds all 43 slots of every
//! captured call to Python's own answer, bit for bit and type for type.  M3's
//! evaluator calls `prologue` directly.
//!
//! Its inputs are the values Python's function reads AFTER its own `float()`
//! and `.get()` conversions, which the replay's adapter (`prologue_inputs`)
//! applies exactly as the function does.  Anything it does not reproduce is
//! handed back (`None`), never approximated:
//!   * `charge_faa_event_fee` (off by default): the fee is not ported;
//!   * `rig_trips` absent (Python would derive it from the ops table);
//!   * a `**` Python would raise on, or a zero divisor;
//!   * a NaN in any float slot (NaN payloads are not portable);
//!   * `model_repeat_manifest` with a cascade lacking `m_at_asteroid` or
//!     `m_tank_outbound` (Python raises KeyError).

use crate::{py_div, py_max, py_min};

extern "C" {
    /// The C runtime's `pow`, which is what CPython's float `**` calls.
    /// Declared rather than `f64::powf`, which LLVM may fold or rewrite.
    fn pow(x: f64, y: f64) -> f64;
}

/// CPython's `float.__pow__` for the cases this module can reach, else None
/// (a raise in Python, or a case not worth porting: a base that is not a
/// positive finite float, a non-finite exponent, an overflow).
pub(crate) fn py_pow(x: f64, y: f64) -> Option<f64> {
    if y == 0.0 {
        return Some(1.0);
    }
    if x == 1.0 {
        return Some(1.0);
    }
    if !(x.is_finite() && y.is_finite()) || x <= 0.0 {
        return None;
    }
    let r = unsafe { pow(x, y) };
    // CPython raises when `pow` sets ERANGE on a non-zero result, which a C
    // runtime may do for a subnormal one; refuse those too (asking Python).
    if r.is_finite() && (r == 0.0 || r.abs() >= f64::MIN_POSITIVE) { Some(r) } else { None }
}

/// `_ops_cost_constants(ops_df)`, in its order.
#[derive(Clone, Copy, Debug)]
pub struct Ops {
    pub hw_per_kg: f64,
    pub life_yr: f64,
    pub salvage: f64,
    pub max_trips_raw: f64,
    pub lander_per_kg: f64,
    pub capsule_earth_per_kg: f64,
    pub berthing_per_kg: f64,
    pub power_per_w: f64,
    pub rtg_per_w: f64,
    pub ep_drive_per_kw: f64,
    pub tank_per_kg: f64,
    pub ops_per_year: f64,
    pub tps_per_kg: f64,
    pub recovery_earth: f64,
    pub licensing_earth: f64,
    pub recovery_depot: f64,
    pub licensing_depot: f64,
    pub liability_cost: f64,
    pub launch_ins_raw: f64,
    pub nre_total: f64,
    pub autonomy_nre_total: f64,
    pub wacc_rate: f64,
}

/// Everything the prologue reads, after Python's own conversions.
#[derive(Clone, Copy, Debug)]
pub struct In {
    pub ops: Ops,
    // the mass cascade (`float(...)`, `.get(..., default)` already applied)
    pub m_launch: f64,
    pub m_outbound_prop: f64,
    pub m_return_prop: f64,
    pub refinery_kg: f64,
    pub isru_plant_kg: f64,
    pub m_dry_return: f64,
    pub m_tank_return: f64,
    pub m_tank_outbound: f64,
    pub m_tps: f64,
    /// `mass_cascade["m_at_asteroid"]` and `["m_tank_outbound"]` as the repeat
    /// manifest indexes them (None: the key is absent)
    pub m_at_asteroid_strict: Option<f64>,
    pub m_tank_outbound_strict: Option<f64>,
    // the vehicle and propellant
    pub usd_per_kg_to_leo: f64,
    pub tanker_flights: i64,
    pub list_price_usd: f64,
    pub cost_per_kg_prop: f64,
    // the call's own arguments
    pub mission_duration_yr: f64,
    pub processing_power_w: f64,
    pub stay_yr: f64,
    pub isru_return: bool,
    pub ep_power_w: f64,
    pub power_is_rtg: bool,
    pub cadence_yr: Option<f64>,
    pub rig_trips: (i64, i64, Option<i64>),
    pub plant_rated_per_w: f64,
    pub ep_rated_per_w: f64,
    // the destination
    pub needs_lander: bool,
    pub returns_to_earth: bool,
    // the config
    pub charge_insurance: bool,
    pub charge_tanker_flights: bool,
    pub escape_direct_launch: bool,
    pub charge_faa_event_fee: bool,
    pub isru_processing_usd_per_kg: f64,
    pub mining_hardware_kg: f64,
    pub nre_recurring_overlap_fraction: f64,
    pub contingency_fraction: f64,
    pub apply_wacc_compounding: bool,
    pub model_repeat_manifest: bool,
    pub model_learning_curve: bool,
    pub learning_curve_rate: f64,
    pub model_programme_calendar: bool,
    pub nre_amortization_missions: i64,
    pub model_rig_calendar_cadence: bool,
}

/// The 43-slot tuple `_mission_cost_prologue` returns, by position.
pub struct Out {
    pub f: [f64; 43],
    pub tanker_flights: i64,
    pub return_prop_is_ongoing: bool,
    pub rig_trips: (i64, i64, Option<i64>),
    pub model_programme_calendar: bool,
    pub nre_amortization_missions: i64,
    pub model_rig_calendar_cadence: bool,
    pub repeat_saved: Option<(f64, f64, f64)>,
}

/// The slots of `Out::f` that hold a float (the rest are typed fields).
pub const FLOAT_SLOTS: [usize; 36] = [
    0, 1, 3, 4, 6, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22,
    23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38,
];

#[inline(always)]
fn planted(v: f64) -> f64 {
    #[cfg(feature = "planted_prologue_defect")]
    {
        return f64::from_bits(v.to_bits() ^ 1);
    }
    #[allow(unreachable_code)]
    v
}

/// `_mission_cost_prologue`, or None for a hand-back (see the module doc).
pub fn prologue(x: &In) -> Option<Out> {
    if x.charge_faa_event_fee {
        return None;
    }
    let o = x.ops;
    let (mut liability_cost, mut launch_ins_raw) = (o.liability_cost, o.launch_ins_raw);
    if !x.charge_insurance {
        liability_cost = 0.0;
        launch_ins_raw = 0.0;
    }
    let cost_per_kg_prop = x.cost_per_kg_prop;
    let mut launch_cost = x.m_launch * x.usd_per_kg_to_leo;

    let mut tanker_flights = x.tanker_flights;
    let escape_direct = x.escape_direct_launch;
    let tanker_cost = if x.charge_tanker_flights && escape_direct && tanker_flights > 0 {
        if tanker_flights.unsigned_abs() > (1u64 << 53) {
            return None;
        }
        tanker_flights as f64 * x.list_price_usd
    } else {
        tanker_flights = if !escape_direct { 0 } else { tanker_flights };
        0.0
    };
    launch_cost += tanker_cost;

    let outbound_prop_cost = x.m_outbound_prop * cost_per_kg_prop;
    let (return_prop_cost, return_prop_is_ongoing) = if x.isru_return {
        (x.m_return_prop * x.isru_processing_usd_per_kg, true)
    } else {
        (x.m_return_prop * cost_per_kg_prop, false)
    };

    let mining_rig_cost_total = (x.mining_hardware_kg + x.refinery_kg + x.isru_plant_kg) * o.hw_per_kg;

    let capsule_per_kg = if x.needs_lander {
        o.lander_per_kg
    } else if x.returns_to_earth {
        o.capsule_earth_per_kg
    } else {
        o.berthing_per_kg
    };
    let capsule_base = planted(x.m_dry_return * capsule_per_kg);
    let plant_per_w = if x.power_is_rtg { o.rtg_per_w } else { o.power_per_w };
    let power_base = py_max(0.0, x.processing_power_w) * plant_per_w * x.plant_rated_per_w;
    let ep_kw = py_max(0.0, x.ep_power_w) / 1000.0;
    let ep_base = if ep_kw > 0.0 {
        py_max(0.0, x.ep_power_w) * o.power_per_w * x.ep_rated_per_w + ep_kw * o.ep_drive_per_kw
    } else {
        0.0
    };
    let tank_mass = x.m_tank_return + x.m_tank_outbound;
    let tank_base = if tank_mass > 0.0 { tank_mass * o.tank_per_kg } else { 0.0 };
    let ops_cost = o.ops_per_year * x.mission_duration_yr;
    let tps_mass = x.m_tps;
    let tps_base = if tps_mass > 0.0 { tps_mass * o.tps_per_kg } else { 0.0 };
    let (recovery_cost, licensing_cost) = if x.returns_to_earth {
        (o.recovery_earth, o.licensing_earth)
    } else {
        (o.recovery_depot, o.licensing_depot)
    };
    let launch_ins_pct = launch_ins_raw / 100.0;
    let nre_overlap = py_min(py_max(x.nre_recurring_overlap_fraction, 0.0), 1.0);
    let nre_base = o.nre_total * (1.0 - nre_overlap);

    let ongoing_lines = ops_cost + if return_prop_is_ongoing { return_prop_cost } else { 0.0 };
    let end_lines = recovery_cost;
    let cont = 1.0 + x.contingency_fraction;
    let ongoing_with_cont = ongoing_lines * cont;
    let end_with_cont = end_lines * cont;
    let (wacc, mult_upfront, mult_ongoing, mult_end) = if x.apply_wacc_compounding {
        let w = o.wacc_rate;
        (w, py_pow(1.0 + w, x.mission_duration_yr)?,
         py_pow(1.0 + w, x.mission_duration_yr / 2.0)?, 1.0)
    } else {
        (0.0, 1.0, 1.0, 1.0)
    };
    let cadence = match x.cadence_yr {
        None => x.stay_yr,
        Some(c) => py_max(0.0, c),
    };
    let repeat_saved = if x.model_repeat_manifest {
        let m_at = x.m_at_asteroid_strict?;
        let m_tank_out = x.m_tank_outbound_strict?;
        let rig_share = py_div(x.mining_hardware_kg, m_at)?;
        let fuel_kg = rig_share * x.m_outbound_prop;
        let tank_kg = rig_share * m_tank_out;
        Some(((x.mining_hardware_kg + fuel_kg + tank_kg) * x.usd_per_kg_to_leo,
              fuel_kg * cost_per_kg_prop, tank_kg * o.tank_per_kg))
    } else {
        None
    };
    let lc_rate = if x.model_learning_curve { x.learning_curve_rate } else { 1.0 };

    let mut f = [0.0f64; 43];
    f[0] = launch_cost;
    f[1] = tanker_cost;
    f[3] = outbound_prop_cost;
    f[4] = return_prop_cost;
    f[6] = mining_rig_cost_total;
    f[8] = o.life_yr;
    f[9] = o.salvage;
    f[10] = lc_rate;
    f[11] = capsule_base;
    f[12] = power_base;
    f[13] = ep_base;
    f[14] = ep_kw;
    f[15] = tank_base;
    f[16] = tank_mass;
    f[17] = tps_base;
    f[18] = tps_mass;
    f[19] = ops_cost;
    f[20] = recovery_cost;
    f[21] = licensing_cost;
    f[22] = liability_cost;
    f[23] = launch_ins_pct;
    f[24] = nre_base;
    f[25] = o.autonomy_nre_total;
    f[26] = cont;
    f[27] = x.contingency_fraction;
    f[28] = mult_upfront;
    f[29] = mult_ongoing;
    f[30] = mult_end;
    f[31] = wacc;
    f[32] = ongoing_lines;
    f[33] = ongoing_with_cont;
    f[34] = end_lines;
    f[35] = end_with_cont;
    f[36] = cadence;
    f[37] = x.stay_yr;
    f[38] = x.mission_duration_yr;
    if FLOAT_SLOTS.iter().any(|&i| f[i].is_nan())
        || repeat_saved.is_some_and(|(a, b, c)| a.is_nan() || b.is_nan() || c.is_nan())
    {
        return None;
    }
    Some(Out {
        f,
        tanker_flights,
        return_prop_is_ongoing,
        rig_trips: x.rig_trips,
        model_programme_calendar: x.model_programme_calendar,
        nre_amortization_missions: x.nre_amortization_missions,
        model_rig_calendar_cadence: x.model_rig_calendar_cadence,
        repeat_saved,
    })
}
