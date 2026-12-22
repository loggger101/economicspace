//! calc 1.49.17: a body's Delta-v options, `asteroid_dv_options` resolved to
//! the scalars `evaluate_asteroid` reads (`dv_resolved`), in one call.
//!
//! A run's constants and config reads are taken once (`DvOptions::new`).  Of
//! the legs `_transfer_legs_for_apsis` prices for every destination only the
//! ones this destination flies are computed; each is the same operations in
//! the same order, on the C runtime's own `cos` and `pow`, which are what
//! CPython calls.  `resolve` answers None, and Python does the work, for an
//! element that is not an exact float, for orbits the estimator cannot use
//! (the uniform fallback is Python's), and for a leg that does not close.
//! `dv_ab.py` holds it to Python over the catalog at every destination.

use crate::cost::py_pow;
use crate::{py_max, py_min};
use pyo3::exceptions::{PyKeyError, PyValueError};
use pyo3::prelude::*;
use pyo3::types::{PyDict, PyFloat, PyList, PyString, PyTuple};

extern "C" {
    fn cos(x: f64) -> f64;
}

/// `math.radians`: x * (pi / 180).
fn radians(x: f64) -> f64 {
    x * (std::f64::consts::PI / 180.0)
}

#[derive(Clone, Copy, PartialEq)]
enum Leg {
    EarthAero, EarthProp, LeoAero, LeoProp, GtoAero, GtoProp, GeoAero, GeoProp,
    CislunarProp, LunarProp, MarsOrbitAero, MarsOrbitProp, MarsSurfaceAero, MarsSurfaceProp,
}

impl Leg {
    fn of(name: &str) -> Option<Leg> {
        Some(match name {
            "ret_earth_surface_aero" => Leg::EarthAero,
            "ret_earth_surface_prop" => Leg::EarthProp,
            "ret_leo_aero" => Leg::LeoAero,
            "ret_leo_prop" => Leg::LeoProp,
            "ret_gto_aero" => Leg::GtoAero,
            "ret_gto_prop" => Leg::GtoProp,
            "ret_geo_aero" => Leg::GeoAero,
            "ret_geo_prop" => Leg::GeoProp,
            "ret_cislunar_prop" => Leg::CislunarProp,
            "ret_lunar_surface_prop" => Leg::LunarProp,
            "ret_mars_orbit_aero" => Leg::MarsOrbitAero,
            "ret_mars_orbit_prop" => Leg::MarsOrbitProp,
            "ret_mars_surface_aero" => Leg::MarsSurfaceAero,
            "ret_mars_surface_prop" => Leg::MarsSurfaceProp,
            _ => return None,
        })
    }

    fn mars(self) -> bool {
        matches!(self, Leg::MarsOrbitAero | Leg::MarsOrbitProp | Leg::MarsSurfaceAero | Leg::MarsSurfaceProp)
    }
}

/// The module's constants, by calc's own names.
struct Consts {
    v_earth: f64, mu_earth: f64, r_leo: f64, r_moon: f64, nrho: f64, deorbit: f64, trim: f64,
    nrho_to_surface: f64, geo_aero: f64, v_geo: f64, v_esc_geo: f64, v_esc_leo: f64, v_gto_p: f64,
    gto_to_geo: f64, cos_tilt: f64, a_mars: f64, mu_mars: f64, r_mars_park: f64, v_esc_1sol: f64,
    v_ell_1sol: f64, retroprop: f64, descent: f64, r_entry: f64, g_si: f64,
}

/// One apsis' geometry, priced for the flown legs only.
struct Legs { dv_out: f64, v_inf: f64, dv_match: f64, mars: Option<(f64, f64, f64)> }

#[pyclass(frozen, module = "es_core")]
pub(crate) struct DvOptions {
    k: Consts,
    modes: Vec<(bool, Leg)>,
    max_dv: f64,
    both: bool,
    frac: f64,
    /// (reference entry speed, exponent), None: the flat fraction
    scale: Option<(f64, f64)>,
    /// the default rotation period; None: the escape gate is off
    gate_period: Option<f64>,
    aphelion: Py<PyString>,
    perihelion: Py<PyString>,
}

impl DvOptions {
    /// `_leo_departure_dv_km_s`
    fn leo_departure(&self, v_inf: f64) -> f64 {
        let v_leo = (self.k.mu_earth / self.k.r_leo).sqrt();
        let v_esc = 2.0f64.sqrt() * v_leo;
        (v_esc * v_esc + v_inf * v_inf).sqrt() - v_leo
    }

    /// `_cislunar_capture_dv_km_s`
    fn cislunar(&self, v_inf: f64) -> f64 {
        let k = &self.k;
        let v_leo = (k.mu_earth / k.r_leo).sqrt();
        let v_esc = 2.0f64.sqrt() * v_leo;
        let v_hyp = (v_esc * v_esc + v_inf * v_inf).sqrt();
        let a_ell = (k.r_leo + k.r_moon) / 2.0;
        let v_ell = (k.mu_earth * (2.0 / k.r_leo - 1.0 / a_ell)).sqrt();
        py_max(0.0, v_hyp - v_ell) + k.nrho
    }

    /// `_geo_capture_dv_km_s`
    fn geo(&self, v_inf: f64) -> f64 {
        let k = &self.k;
        let v = (k.v_esc_geo * k.v_esc_geo + v_inf * v_inf).sqrt();
        let direct = (v * v + k.v_geo * k.v_geo - 2.0 * v * k.v_geo * k.cos_tilt).sqrt();
        let v_leo = (k.v_esc_leo * k.v_esc_leo + v_inf * v_inf).sqrt();
        let oberth = (v_leo - k.v_gto_p) + k.gto_to_geo;
        if direct < oberth { direct } else { oberth }
    }

    /// `_gto_capture_dv_km_s`
    fn gto(&self, v_inf: f64) -> f64 {
        let k = &self.k;
        let v_leo = (k.v_esc_leo * k.v_esc_leo + v_inf * v_inf).sqrt();
        py_max(0.0, v_leo - k.v_gto_p)
    }

    /// `_asteroid_to_mars_dv_km_s`: (departure, circular capture, 1-sol capture)
    fn mars(&self, a: f64, i_deg: f64, r: f64) -> Option<(f64, f64, f64)> {
        let k = &self.k;
        let a_t = (r + k.a_mars) / 2.0;
        let v_t_at_ast_sq = 2.0 / r - 1.0 / a_t;
        let v_ast_sq = 2.0 / r - 1.0 / a;
        let v_t_at_mars_sq = 2.0 / k.a_mars - 1.0 / a_t;
        if py_min(py_min(v_t_at_ast_sq, v_ast_sq), v_t_at_mars_sq) <= 0.0 {
            return None;
        }
        let cos_i = unsafe { cos(radians(i_deg)) };
        let dep_sq = v_t_at_ast_sq + v_ast_sq - 2.0 * (v_t_at_ast_sq * v_ast_sq).sqrt() * cos_i;
        let depart = py_max(dep_sq, 0.0).sqrt() * k.v_earth;
        let v_mars = (1.0 / k.a_mars).sqrt();
        let v_inf = (v_t_at_mars_sq.sqrt() - v_mars).abs() * k.v_earth;
        let v_circ = (k.mu_mars / k.r_mars_park).sqrt();
        let v_esc = 2.0f64.sqrt() * v_circ;
        let capture = (v_esc * v_esc + v_inf * v_inf).sqrt() - v_circ;
        let one_sol = (k.v_esc_1sol * k.v_esc_1sol + v_inf * v_inf).sqrt() - k.v_ell_1sol;
        Some((depart, capture, one_sol))
    }

    /// `_transfer_legs_for_apsis`, outer None where Python answers None and
    /// inner None where `py_pow` will not say
    fn legs(&self, a: f64, i: f64, r: f64, want_mars: bool) -> Option<Option<Legs>> {
        if r <= 0.0 {
            return Some(None);
        }
        let a_t = (1.0 + r) / 2.0;
        let v_t_sq = 2.0 / 1.0 - 1.0 / a_t;
        if v_t_sq <= 0.0 {
            return Some(None);
        }
        let v_t = v_t_sq.sqrt();
        let cos_i = unsafe { cos(radians(i)) };
        let v_inf_sq = py_pow(v_t, 2.0)? + 1.0 - 2.0 * v_t * cos_i;
        let v_inf = py_max(v_inf_sq, 0.0).sqrt() * self.k.v_earth;
        let depart = self.leo_departure(v_inf);
        let v_t_at_target_sq = 2.0 / r - 1.0 / a_t;
        let v_ast_sq = 2.0 / r - 1.0 / a;
        if v_t_at_target_sq <= 0.0 || v_ast_sq <= 0.0 {
            return Some(None);
        }
        let dv_match = (v_ast_sq.sqrt() - v_t_at_target_sq.sqrt()).abs() * self.k.v_earth;
        Some(Some(Legs {
            dv_out: depart + dv_match, v_inf, dv_match,
            mars: if want_mars { self.mars(a, i, r) } else { None },
        }))
    }

    /// The return leg flown, km/s; None where the Mars transfer does not close.
    fn ret(&self, leg: Leg, l: &Legs) -> Option<f64> {
        let k = &self.k;
        let m = l.dv_match;
        Some(match leg {
            Leg::EarthAero => m,
            Leg::EarthProp => m + self.leo_departure(l.v_inf) + k.deorbit,
            Leg::LeoProp => m + self.leo_departure(l.v_inf),
            Leg::LeoAero | Leg::GtoAero => m + k.trim,
            Leg::CislunarProp => m + self.cislunar(l.v_inf),
            Leg::GeoProp => m + self.geo(l.v_inf),
            Leg::GeoAero => m + k.geo_aero,
            Leg::GtoProp => m + self.gto(l.v_inf),
            Leg::LunarProp => m + self.cislunar(l.v_inf) + k.nrho_to_surface,
            Leg::MarsSurfaceAero => l.mars?.0 + k.retroprop,
            Leg::MarsSurfaceProp => l.mars?.0 + l.mars?.1 + k.descent,
            Leg::MarsOrbitProp => l.mars?.0 + l.mars?.2,
            Leg::MarsOrbitAero => l.mars?.0 + k.trim,
        })
    }

    /// `tps_frac_for_entry`; None where `py_pow` will not say
    fn tps(&self, v_inf: f64) -> Option<f64> {
        let Some((reference, exponent)) = self.scale else { return Some(self.frac) };
        if !v_inf.is_finite() || v_inf < 0.0 {
            return Some(self.frac);
        }
        let v_esc_sq = 2.0 * self.k.mu_earth / self.k.r_entry;
        let v_e = (v_esc_sq + v_inf * v_inf).sqrt();
        Some(self.frac * py_pow(v_e / reference, exponent)?)
    }

    /// `surface_escape_shortfall_m_s`
    fn shortfall(&self, mass_kg: f64, diameter_km: f64, period_h: f64, default_period: f64) -> f64 {
        if !(mass_kg.is_finite() && diameter_km.is_finite() && mass_kg > 0.0 && diameter_km > 0.0) {
            return 0.0;
        }
        let radius_m = diameter_km * 500.0;
        let period = if !period_h.is_finite() || period_h <= 0.0 { default_period } else { period_h };
        let escape = (2.0 * self.k.g_si * mass_kg / radius_m).sqrt();
        let rotation = 2.0 * std::f64::consts::PI * radius_m / (period * 3600.0);
        py_max(0.0, escape - rotation)
    }
}

#[pymethods]
impl DvOptions {
    /// `consts`: calc's constants by name; `modes`: (aero, leg) in flown order.
    #[new]
    #[allow(clippy::too_many_arguments)]
    fn new(
        py: Python<'_>, consts: &Bound<'_, PyDict>, modes: Vec<(bool, String)>, max_dv: f64, both: bool,
        frac: f64, scale: Option<(f64, f64)>, gate_period: Option<f64>,
    ) -> PyResult<Self> {
        let g = |n: &str| -> PyResult<f64> {
            consts.get_item(n)?.ok_or_else(|| PyKeyError::new_err(n.to_string()))?.extract()
        };
        let k = Consts {
            v_earth: g("V_EARTH_KM_S")?, mu_earth: g("MU_EARTH_KM3_S2")?, r_leo: g("R_LEO_KM")?,
            r_moon: g("R_MOON_ORBIT_KM")?, nrho: g("DV_NRHO_INSERTION_KM_S")?,
            deorbit: g("DV_LEO_DEORBIT_KM_S")?, trim: g("DV_AEROBRAKE_TRIM_KM_S")?,
            nrho_to_surface: g("DV_NRHO_TO_LUNAR_SURFACE_KM_S")?,
            geo_aero: g("DV_GEO_AEROCAPTURE_ARRIVAL_KM_S")?, v_geo: g("_V_GEO_KM_S")?,
            v_esc_geo: g("_V_ESC_GEO_KM_S")?, v_esc_leo: g("_V_ESC_LEO_KM_S")?,
            v_gto_p: g("_V_GTO_PERIGEE_KM_S")?, gto_to_geo: g("_DV_GTO_APOGEE_TO_GEO_KM_S")?,
            cos_tilt: g("_COS_ECLIPTIC_TILT")?, a_mars: g("A_MARS_AU")?, mu_mars: g("MU_MARS_KM3_S2")?,
            r_mars_park: g("R_MARS_PARK_KM")?, v_esc_1sol: g("_V_ESC_MARS_1SOL_KM_S")?,
            v_ell_1sol: g("_V_ELL_MARS_1SOL_KM_S")?, retroprop: g("DV_MARS_RETROPROP_KM_S")?,
            descent: g("DV_MARS_POWERED_DESCENT_KM_S")?, r_entry: g("_R_ENTRY_INTERFACE_KM")?,
            g_si: g("_G_SI")?,
        };
        let modes = modes.into_iter()
            .map(|(aero, n)| Leg::of(&n).map(|l| (aero, l)).ok_or_else(|| PyValueError::new_err(format!("no leg {n}"))))
            .collect::<PyResult<Vec<_>>>()?;
        Ok(DvOptions {
            k, modes, max_dv, both, frac, scale, gate_period,
            aphelion: PyString::intern(py, "aphelion").unbind(),
            perihelion: PyString::intern(py, "perihelion").unbind(),
        })
    }

    /// `dv_resolved` for one body, or None: Python resolves it.  `body` is
    /// (mass, diameter, period), read only under the escape gate.
    fn resolve<'py>(
        &self, py: Python<'py>, a: &Bound<'py, PyAny>, e: &Bound<'py, PyAny>, i: &Bound<'py, PyAny>,
        body: Option<Bound<'py, PyTuple>>,
    ) -> PyResult<Option<Bound<'py, PyList>>> {
        macro_rules! f { ($v:expr) => { match $v.downcast_exact::<PyFloat>() { Ok(v) => v.value(), Err(_) => return Ok(None) } } }
        let (a, e, i) = (f!(a), f!(e), f!(i));
        if !(a > 0.0) || !(0.0 <= e && e < 1.0) || !(0.0 <= i && i <= 180.0) {
            return Ok(None);
        }
        let shortfall = match (self.gate_period, body) {
            (None, _) => None,
            (Some(_), None) => return Ok(None),
            (Some(d), Some(b)) => {
                let (m, k, p) = (b.get_item(0)?, b.get_item(1)?, b.get_item(2)?);
                Some(self.shortfall(f!(m), f!(k), f!(p), d))
            }
        };
        let (big_q, q) = (a * (1.0 + e), a * (1.0 - e));
        let want_mars = self.modes.iter().any(|m| m.1.mars());
        let mut options: Vec<(bool, Legs)> = Vec::with_capacity(2);
        for (aphelion, r) in [(true, big_q), (false, q)] {
            let Some(legs) = self.legs(a, i, r, want_mars) else { return Ok(None) };
            let Some(legs) = legs else { continue };
            options.push((aphelion, legs));
            if (big_q - q).abs() < 1e-9 {
                break;
            }
        }
        let out = PyList::empty(py);
        for &(aero, leg) in &self.modes {
            // (dv_out, dv_ret, aphelion, capture, v_inf)
            let mut offers: Vec<(f64, f64, bool, f64, f64)> = Vec::with_capacity(2);
            for (aphelion, l) in &options {
                let Some(ret) = self.ret(leg, l) else { continue };
                let departure = if leg.mars() { l.mars.unwrap().0 } else { l.dv_match };
                offers.push((
                    py_min(py_max(l.dv_out * 1_000.0, 3_000.0), self.max_dv),
                    py_min(py_max(ret * 1_000.0, 300.0), self.max_dv),
                    *aphelion, py_max(0.0, ret - departure) * 1_000.0, l.v_inf,
                ));
            }
            if offers.is_empty() {
                return Ok(None); // the uniform fallback is Python's
            }
            if offers.len() == 2 && offers[1].0 + offers[1].1 < offers[0].0 + offers[0].1 {
                offers.swap(0, 1);
            }
            for (dv_out, dv_ret, aphelion, capture, v_inf) in offers.into_iter().take(if self.both { 2 } else { 1 }) {
                let tps = if !aero {
                    0.0
                } else if leg.mars() {
                    self.frac
                } else {
                    let Some(t) = self.tps(v_inf) else { return Ok(None) };
                    t
                };
                if shortfall.is_some_and(|s| !(dv_ret >= s)) {
                    continue;
                }
                let dv_out = if cfg!(feature = "planted_dv_defect") { dv_out.next_up() } else { dv_out };
                let label = if aphelion { &self.aphelion } else { &self.perihelion };
                out.append((out.len(), dv_out, dv_ret, tps, aero, label.bind(py), capture))?;
            }
        }
        Ok(Some(out))
    }
}
