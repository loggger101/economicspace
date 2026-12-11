//! The pre-filter's second stage in Rust (calc 1.49.6, after M4 of
//! RATIO_SEARCH.md): `_closes_carrying_its_own_stage`, with `_pass1_cascade`
//! and `_ep_stage_floor` under it, line for line.
//!
//! `Prefilter(cfg)` holds the config reads (one per body: calc builds it in
//! `evaluate_asteroid`, inside which the config cannot change);
//! `.closes(...)` answers True, False, or None where Python must answer (an
//! input that is not an exact float, the payload solver's own fallback, a
//! division Python would raise on).  None costs time and never a decision.

use crate::{py_div, py_exp, py_max, solve, Outcome};
use pyo3::exceptions::PyTypeError;
use pyo3::prelude::*;
use pyo3::types::{PyBool, PyDict, PyFloat, PyTuple};

/// The config fields the second stage reads.
struct Cfg {
    g0: f64,
    model_tank_mass: bool,
    model_low_thrust_time: bool,
    size_ep_on_flown_load: bool,
    model_propellant_boiloff: bool,
    damp_sizing_loop: bool,
    station_keeping_floor_yr: f64,
    mining_hardware_kg: f64,
    return_vehicle_dry_kg: f64,
    ep_target_thrust_yr: f64,
}

#[pyclass(frozen, module = "es_core")]
pub(crate) struct Prefilter {
    c: Option<Cfg>,
}

fn fx(v: &Bound<'_, PyAny>) -> Option<f64> {
    v.downcast_exact::<PyFloat>().ok().map(|f| f.value())
}

/// A config number as Python's arithmetic uses it: a float, or an int it
/// converts exactly (|n| < 2**53).
fn num(v: &Bound<'_, PyAny>) -> Option<f64> {
    if let Some(f) = fx(v) {
        return Some(f);
    }
    let n: i64 = v.downcast_exact::<pyo3::types::PyInt>().ok()?.extract().ok()?;
    if n.abs() < (1i64 << 53) { Some(n as f64) } else { None }
}

fn fo(v: &Bound<'_, PyAny>) -> Option<Option<f64>> {
    if v.is_none() { Some(None) } else { fx(v).map(Some) }
}

/// `(viable, m_outbound_prop, m_return_prop, k_ret, r_ret)` of a solve, or
/// None where the solver falls back to Python.
fn cascade(o: Outcome) -> (bool, f64, f64, f64, f64) {
    match o {
        Outcome::Infeasible { r_ret, .. } => (false, 0.0, 0.0, 1.0, r_ret),
        Outcome::Isru { m_outbound_prop, k, r_ret, .. } => (true, m_outbound_prop, 0.0, k, r_ret),
        Outcome::Full { m_outbound_prop, m_return_prop, k, r_ret, .. } => (true, m_outbound_prop, m_return_prop, k, r_ret),
    }
}

impl Prefilter {
    #[allow(clippy::too_many_arguments)]
    fn closes_native(
        &self, leo: f64, sc: (f64, Option<f64>, Option<f64>, f64, f64, f64), ops: &[f64; 12],
        solar_w_per_kg: f64, structure_frac: f64, window_wait_yr: f64,
        dv_out_m_s: f64, dv_ret_m_s: f64, tps_frac: f64, isru: bool,
    ) -> Option<bool> {
        let c = self.c.as_ref()?;
        let (dv_penalty, thr_eff_row, thr_kgpn_row, tank_frac0, isp, boiloff_pct) = sc;
        let tank_frac = if c.model_tank_mass { tank_frac0 } else { 0.0 };
        if !(c.model_low_thrust_time && dv_penalty > 1.0) {
            return Some(true);
        }
        if c.size_ep_on_flown_load {
            return Some(true);
        }
        // `_pass1_cascade`
        let dv_out = dv_out_m_s * dv_penalty;
        let dv_ret = dv_ret_m_s * dv_penalty;
        let mut dv_ret_eff = dv_ret;
        if c.model_propellant_boiloff && boiloff_pct > 0.0 && !isru {
            let outbound_yr = py_max(0.5, 0.000_23 * dv_out);
            let stay_est_yr = c.station_keeping_floor_yr + window_wait_yr;
            // an OverflowError is caught: no conclusion (True)
            let Some(boiloff_factor) = py_exp(boiloff_pct / 100.0 * (outbound_yr + stay_est_yr) * 365.25)
                else { return Some(true) };
            // a ZeroDivisionError is not: Python raises
            let Some(r_ret_raw) = py_exp(py_div(dv_ret, isp * c.g0)?) else { return Some(true) };
            let r_ret_eff = 1.0 + (r_ret_raw - 1.0) * boiloff_factor;
            if !(r_ret_eff.is_finite() && r_ret_eff > 0.0) {
                return Some(true);
            }
            dv_ret_eff = isp * c.g0 * crate::sizing::py_log(r_ret_eff)?;
        }
        let pass1 = solve(c.g0, leo, isp, dv_out, dv_ret_eff, c.mining_hardware_kg,
                          c.return_vehicle_dry_kg, tps_frac, isru, structure_frac, tank_frac)?;
        let (viable, m_out, m_ret, k_ret, r_ret) = cascade(pass1);
        if !viable {
            return Some(false);
        }
        // `_ep_stage_floor`, through `_ep_device_consts(True, ...)`
        let floor_basis = c.damp_sizing_loop && !isru;
        let (ep_eff, ep_kg_per_kw, ppu_only) = (ops[3], ops[4], ops[6]);
        let eff_used = thr_eff_row.unwrap_or(ep_eff);
        let (thruster_kg_per_n, ppu_kg_per_kw) = match thr_kgpn_row {
            Some(v) => (v, ppu_only),
            None => (0.0, ep_kg_per_kw),
        };
        let (b_out, b_ret) = if floor_basis {
            (m_out, k_ret * (1.0 + tps_frac) * c.return_vehicle_dry_kg * (r_ret - 1.0))
        } else {
            (m_out, m_ret)
        };
        // `_ep_stage_kg`
        let m = b_out + b_ret;
        let t_yr = c.ep_target_thrust_yr;
        let ep_power_w = if t_yr <= 0.0 || m <= 0.0 {
            0.0
        } else {
            let ve = isp * c.g0;
            let seconds = t_yr * 365.25 * 24.0 * 3600.0;
            py_div(m * ve * ve, 2.0 * eff_used * seconds)?
        };
        let ep_thrust_n = if t_yr <= 0.0 || m <= 0.0 || isp <= 0.0 {
            0.0
        } else {
            let seconds = t_yr * 365.25 * 24.0 * 3600.0;
            py_div(m * (isp * c.g0), seconds)?
        };
        let array_kg = if solar_w_per_kg > 0.0 { py_div(ep_power_w, solar_w_per_kg)? } else { 0.0 };
        let ppu_kg = ep_power_w / 1000.0 * ppu_kg_per_kw;
        let thruster_kg = ep_thrust_n * thruster_kg_per_n;
        let mut ep_kg = array_kg + ppu_kg + thruster_kg;
        #[cfg(feature = "planted_prefilter_defect")]
        {
            ep_kg *= 0.5;
        }
        if floor_basis {
            ep_kg = py_max(0.0, ep_kg - 0.01 * py_max(ep_kg, 1.0));
        }
        if ep_kg <= 0.0 {
            return Some(true);
        }
        let o = solve(c.g0, leo, isp, dv_out_m_s * dv_penalty, dv_ret_eff, c.mining_hardware_kg + ep_kg,
                      c.return_vehicle_dry_kg, tps_frac, isru, structure_frac, tank_frac)?;
        Some(cascade(o).0)
    }
}

#[pymethods]
impl Prefilter {
    /// `cfg`: the config fields above by name, and `g0`.  A value of the
    /// wrong type makes every answer None (Python's).
    #[new]
    fn new(cfg: Bound<'_, PyDict>) -> PyResult<Self> {
        let get = |n: &str| -> PyResult<Bound<'_, PyAny>> {
            cfg.get_item(n)?.ok_or_else(|| PyTypeError::new_err(format!("Prefilter: missing {n:?}")))
        };
        let bx = |v: &Bound<'_, PyAny>| v.downcast_exact::<PyBool>().ok().map(|b| b.is_true());
        let c = (|| -> PyResult<Option<Cfg>> {
            Ok(Some(Cfg {
                g0: match fx(&get("g0")?) { Some(v) => v, None => return Ok(None) },
                model_tank_mass: match bx(&get("model_tank_mass")?) { Some(v) => v, None => return Ok(None) },
                model_low_thrust_time: match bx(&get("model_low_thrust_time")?) { Some(v) => v, None => return Ok(None) },
                size_ep_on_flown_load: match bx(&get("size_ep_on_flown_load")?) { Some(v) => v, None => return Ok(None) },
                model_propellant_boiloff: match bx(&get("model_propellant_boiloff")?) { Some(v) => v, None => return Ok(None) },
                damp_sizing_loop: match bx(&get("damp_sizing_loop")?) { Some(v) => v, None => return Ok(None) },
                station_keeping_floor_yr: match num(&get("station_keeping_floor_yr")?) { Some(v) => v, None => return Ok(None) },
                mining_hardware_kg: match num(&get("mining_hardware_kg")?) { Some(v) => v, None => return Ok(None) },
                return_vehicle_dry_kg: match num(&get("return_vehicle_dry_kg")?) { Some(v) => v, None => return Ok(None) },
                ep_target_thrust_yr: match num(&get("ep_target_thrust_yr")?) { Some(v) => v, None => return Ok(None) },
            }))
        })()?;
        Ok(Prefilter { c })
    }

    /// `_closes_carrying_its_own_stage(leo, sizing_consts, ops, ...)` minus
    /// its `config`: True, False, or None (ask Python).
    #[allow(clippy::too_many_arguments)]
    fn closes(
        &self, leo: Bound<'_, PyAny>, sizing_consts: Bound<'_, PyAny>, ops: Bound<'_, PyAny>,
        solar_w_per_kg: Bound<'_, PyAny>, structure_frac: Bound<'_, PyAny>,
        window_wait_yr: Bound<'_, PyAny>, dv_out_m_s: Bound<'_, PyAny>, dv_ret_m_s: Bound<'_, PyAny>,
        tps_frac: Bound<'_, PyAny>, isru: Bound<'_, PyAny>,
    ) -> Option<bool> {
        let sct = sizing_consts.downcast_exact::<PyTuple>().ok()?;
        if sct.len() != 6 {
            return None;
        }
        let it = |i: usize| sct.get_item(i).ok();
        let sc = (fx(&it(0)?)?, fo(&it(1)?)?, fo(&it(2)?)?, fx(&it(3)?)?, fx(&it(4)?)?, fx(&it(5)?)?);
        let opt = ops.downcast_exact::<PyTuple>().ok()?;
        if opt.len() != 12 {
            return None;
        }
        let mut o = [0.0f64; 12];
        for (i, slot) in o.iter_mut().enumerate() {
            *slot = fx(&opt.get_item(i).ok()?)?;
        }
        let isru = isru.downcast_exact::<PyBool>().ok()?.is_true();
        self.closes_native(fx(&leo)?, sc, &o, fx(&solar_w_per_kg)?, fx(&structure_frac)?,
                           fx(&window_wait_yr)?, fx(&dv_out_m_s)?, fx(&dv_ret_m_s)?, fx(&tps_frac)?, isru)
    }
}
