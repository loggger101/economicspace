//! Opt-in Rust port of `modules/calc.py::max_return_payload_kg` (prototype).
//!
//! The contract is BIT-IDENTITY with the Python function, not "close enough":
//! the same floats, the same value types (the refusal cascade's `0` masses are
//! Python ints, not floats), the same dict key order, and the same exceptions.
//!
//! How that is kept honest:
//!   * Every float expression is written in the same order and association as
//!     the Python source, with no FMA and no fast-math (rustc contracts nothing
//!     unless asked; Cargo.toml asks for nothing).
//!   * `f64::exp` on x86_64-pc-windows-msvc calls the C runtime's `exp`, the
//!     same function CPython's `math.exp` calls.  `exp_matches_python` in
//!     `verify_rust.py` checks that bitwise rather than assuming it.
//!   * The fast path takes ONLY exact `float` arguments or exact `int`s within
//!     +/-2**53 (never numpy scalars, never bool), an exact `bool` for
//!     `isru_return`, all passed by the keyword names calc.py uses.  Anything else -- a positional call, an int, a numpy
//!     scalar, an unknown keyword, a denominator that is exactly zero -- is
//!     handed to the original Python function untouched, so every odd case
//!     behaves exactly as it always did, exceptions included.
//!   * A result containing any NaN is recomputed by Python
//!     (`Outcome::has_nan`): NaN sign and payload are not portable.

mod combo_loop;
mod cost;
mod csv_out;
mod dv;
mod records;
mod evaluator;
mod frame;
mod prefilter;
mod helpers;
mod ladder;
mod sizing;

use pyo3::intern;
use pyo3::prelude::*;
use pyo3::types::{PyBool, PyDict, PyFloat, PyInt, PyTuple};

/// The masses the Python solver returns.  `None` from `solve` means "fall
/// back to Python"; it is never a modelling answer.
pub(crate) enum Outcome {
    /// `_infeasible(r_out, r_ret)`: ints for the masses, as in Python.
    Infeasible { r_out: f64, r_ret: f64 },
    Isru {
        m_payload_max: f64,
        r_out: f64,
        r_ret: f64,
        base_launch: f64,
        m_outbound_prop: f64,
        m_at_asteroid: f64,
        m_tps: f64,
        k: f64,
        k_out: f64,
    },
    Full {
        m_payload_max: f64,
        r_out: f64,
        r_ret: f64,
        m_launch: f64,
        m_outbound_prop: f64,
        m_return_prop: f64,
        m_at_asteroid: f64,
        m_tps: f64,
        m_dry_return: f64,
        m_tank_return: f64,
        m_tank_outbound: f64,
        k: f64,
        k_out: f64,
    },
}

/// M9: every Rust allocation in this module (es_core's and the linked
/// spacevalue knapsack's) goes to mimalloc, not the process heap.  Python
/// objects still come from Python's allocator; nothing allocated here is
/// freed anywhere else.
#[global_allocator]
static GLOBAL: mimalloc::MiMalloc = mimalloc::MiMalloc;

/// M11: a dict key as a Python string, made (interned) once per name and
/// thread and kept for the life of the process.  `get_item(&str)` built and
/// hashed a new string for every lookup, a large share of the cost of
/// parsing a handle and a candidate.  The key spells the same name, so every
/// lookup finds exactly what it found before.
/// Found by the name's address and length (the callers pass literals),
/// and the bytes compared before a hit is taken, so a different string that
/// happens to sit at a cached address is simply a miss.
pub(crate) fn pykey<'py>(py: Python<'py>, n: &str) -> Bound<'py, pyo3::types::PyString> {
    type Keys = ladder::FxMap<(usize, usize), (Box<str>, std::mem::ManuallyDrop<Py<pyo3::types::PyString>>)>;
    thread_local! {
        static KEYS: std::cell::RefCell<Keys> = std::cell::RefCell::new(Keys::default());
    }
    let at = (n.as_ptr() as usize, n.len());
    KEYS.with(|k| {
        let mut k = k.borrow_mut();
        if let Some((name, s)) = k.get(&at) {
            if &**name == n {
                return s.bind(py).clone();
            }
        }
        let s = pyo3::types::PyString::intern(py, n);
        k.insert(at, (n.into(), std::mem::ManuallyDrop::new(s.clone().unbind())));
        s
    })
}

/// `a == b` for names: equal lengths, then the same address (the hot path's
/// names are one set of `'static` literals, so most matches stop here), then
/// the first byte, then the bytes. Answers exactly as `a == b` does.
#[inline(always)]
pub(crate) fn same(a: &str, b: &str) -> bool {
    let (x, y) = (a.as_bytes(), b.as_bytes());
    x.len() == y.len() && (x.as_ptr() == y.as_ptr() || (x.first() == y.first() && x == y))
}

/// Python's two-argument `max(a, b)`: `a` unless `b > a`.
#[inline(always)]
pub(crate) fn py_max(a: f64, b: f64) -> f64 {
    if b > a {
        b
    } else {
        a
    }
}
/// Python's `min(a, b)`: `a` unless `b < a`.
#[inline(always)]
pub(crate) fn py_min(a: f64, b: f64) -> f64 {
    if b < a {
        b
    } else {
        a
    }
}

/// Python's `max(0.0, x)`: the first argument unless the second is strictly
/// greater.  NaN and -0.0 both come back as 0.0, as they do in CPython.
#[inline(always)]
fn py_max0(x: f64) -> f64 {
    if x > 0.0 {
        x
    } else {
        0.0
    }
}

/// `math.exp`: raises OverflowError when a FINITE argument overflows.
/// `None` is that raise.  `exp(inf)` is inf and does not raise, in both.
#[inline(always)]
pub(crate) fn py_exp(x: f64) -> Option<f64> {
    let e = x.exp();
    if e.is_infinite() && x.is_finite() {
        None
    } else {
        Some(e)
    }
}

/// Division as Python does it, except that a zero divisor (Python raises
/// ZeroDivisionError) returns `None` so the caller falls back to Python and
/// lets it raise.
#[inline(always)]
pub(crate) fn py_div(a: f64, b: f64) -> Option<f64> {
    if b == 0.0 {
        None
    } else {
        Some(a / b)
    }
}

#[allow(clippy::too_many_arguments)]
pub(crate) fn solve(
    g0: f64,
    leo_capacity_kg: f64,
    isp_s: f64,
    dv_out_m_s: f64,
    dv_ret_m_s: f64,
    hardware_kg: f64,
    dry_return_kg: f64,
    tps_frac: f64,
    isru_return: bool,
    structure_frac: f64,
    tank_frac: f64,
) -> Option<Outcome> {
    let refuse = Outcome::Infeasible { r_out: 0.0, r_ret: 0.0 };
    if !isp_s.is_finite() || isp_s <= 0.0 {
        return Some(refuse);
    }
    if !(dv_out_m_s.is_finite() && dv_ret_m_s.is_finite()) {
        return Some(refuse);
    }
    if dv_out_m_s < 0.0 || dv_ret_m_s < 0.0 {
        return Some(refuse);
    }
    if !leo_capacity_kg.is_finite() || leo_capacity_kg <= 0.0 {
        return Some(refuse);
    }

    // r_out = math.exp(dv_out_m_s / (isp_s * G0_M_S2)), then r_ret likewise;
    // either OverflowError -> _infeasible() with zeros.
    let r_out = match py_exp(py_div(dv_out_m_s, isp_s * g0)?) {
        Some(v) => v,
        None => return Some(refuse),
    };
    let r_ret = match py_exp(py_div(dv_ret_m_s, isp_s * g0)?) {
        Some(v) => v,
        None => return Some(refuse),
    };
    let s = 1.0 + tps_frac;
    let f = py_max0(structure_frac);
    let t = py_max0(tank_frac);
    // g = s * (1.0 + f) - 1.0 is computed in Python but never read.

    if t * (r_ret - 1.0) >= 1.0 || t * (r_out - 1.0) >= 1.0 {
        return Some(Outcome::Infeasible { r_out, r_ret });
    }
    let k = py_div(1.0, 1.0 - t * (r_ret - 1.0))?;
    let k_out = py_div(1.0, 1.0 - t * (r_out - 1.0))?;
    let launch_budget = py_div(leo_capacity_kg, k_out * r_out)?;

    if isru_return {
        let denom_isru = k * s * (1.0 + f) - 1.0;
        let base_launch = (hardware_kg + k * s * dry_return_kg) * k_out * r_out;
        if base_launch > leo_capacity_kg {
            return Some(Outcome::Infeasible { r_out, r_ret });
        }
        let m_payload_max = if denom_isru > 0.0 {
            let launch_max =
                py_div(launch_budget - hardware_kg - k * s * dry_return_kg, denom_isru)?;
            py_max0(launch_max)
        } else {
            f64::INFINITY
        };
        return Some(Outcome::Isru {
            m_payload_max,
            r_out,
            r_ret,
            base_launch,
            m_outbound_prop: base_launch - (hardware_kg + k * s * dry_return_kg),
            m_at_asteroid: hardware_kg + k * s * dry_return_kg,
            m_tps: tps_frac * dry_return_kg,
            k,
            k_out,
        });
    }

    let denom = k * s * r_ret * (1.0 + f) - 1.0;
    let bracket = launch_budget - hardware_kg - k * s * dry_return_kg * r_ret;
    if bracket <= 0.0 || denom <= 0.0 {
        return Some(Outcome::Infeasible { r_out, r_ret });
    }
    let m_payload_max = py_div(bracket, denom)?;
    if m_payload_max <= 0.0 {
        return Some(Outcome::Infeasible { r_out, r_ret });
    }

    let m_dry_return = dry_return_kg + f * m_payload_max;
    let m_tps = tps_frac * (m_payload_max + m_dry_return);
    let m_after_return = k * s * (m_payload_max * (1.0 + f) + dry_return_kg);
    let m_return_prop = m_after_return * (r_ret - 1.0);
    let m_tank_return = t * m_return_prop;
    let m_at_asteroid = hardware_kg + m_dry_return + m_tps + m_tank_return + m_return_prop;
    let m_outbound_prop = m_at_asteroid * k_out * (r_out - 1.0);
    #[cfg(not(feature = "planted_defect"))]
    let m_tank_outbound = t * m_outbound_prop;
    // A deliberate one-ulp error, built only by `verify_rust.py --plant` to
    // prove the differential check can see the smallest possible drift.
    #[cfg(feature = "planted_defect")]
    let m_tank_outbound = f64::from_bits((t * m_outbound_prop).to_bits() ^ 1);
    let m_launch = m_at_asteroid + m_tank_outbound + m_outbound_prop;

    Some(Outcome::Full {
        m_payload_max,
        r_out,
        r_ret,
        m_launch,
        m_outbound_prop,
        m_return_prop,
        m_at_asteroid,
        m_tps,
        m_dry_return,
        m_tank_return,
        m_tank_outbound,
        k,
        k_out,
    })
}

impl Outcome {
    /// Any NaN among the outputs.  NaN *payloads and signs* are not portable
    /// between CPython and Rust: LLVM treats float addition as commutative,
    /// and on x86 which NaN survives `a + b` depends on operand order, so
    /// the Rust result can carry +NaN where Python's carries -NaN.  Such
    /// calls go to Python, which keeps even NaN bits identical.
    pub(crate) fn has_nan(&self) -> bool {
        match *self {
            Outcome::Infeasible { r_out, r_ret } => r_out.is_nan() || r_ret.is_nan(),
            Outcome::Isru {
                m_payload_max, r_out, r_ret, base_launch, m_outbound_prop,
                m_at_asteroid, m_tps, k, k_out,
            } => [m_payload_max, r_out, r_ret, base_launch, m_outbound_prop,
                  m_at_asteroid, m_tps, k, k_out].iter().any(|v| v.is_nan()),
            Outcome::Full {
                m_payload_max, r_out, r_ret, m_launch, m_outbound_prop,
                m_return_prop, m_at_asteroid, m_tps, m_dry_return,
                m_tank_return, m_tank_outbound, k, k_out,
            } => [m_payload_max, r_out, r_ret, m_launch, m_outbound_prop,
                  m_return_prop, m_at_asteroid, m_tps, m_dry_return,
                  m_tank_return, m_tank_outbound, k, k_out]
                .iter().any(|v| v.is_nan()),
        }
    }
}

/// Build the dict with the same keys, in the same order, with the same value
/// types as the Python function.
pub(crate) fn to_dict<'py>(py: Python<'py>, o: Outcome) -> PyResult<Bound<'py, PyDict>> {
    let d = PyDict::new(py);
    match o {
        Outcome::Infeasible { r_out, r_ret } => {
            d.set_item(intern!(py, "max_payload_kg"), 0.0f64)?;
            d.set_item(intern!(py, "viable"), false)?;
            d.set_item(intern!(py, "r_out"), r_out)?;
            d.set_item(intern!(py, "r_ret"), r_ret)?;
            for key in [
                intern!(py, "m_launch"),
                intern!(py, "m_outbound_prop"),
                intern!(py, "m_return_prop"),
                intern!(py, "m_at_asteroid"),
                intern!(py, "m_tps"),
                intern!(py, "m_dry_return"),
                intern!(py, "m_tank_return"),
                intern!(py, "m_tank_outbound"),
            ] {
                d.set_item(key, 0i64)?;
            }
        }
        Outcome::Isru {
            m_payload_max,
            r_out,
            r_ret,
            base_launch,
            m_outbound_prop,
            m_at_asteroid,
            m_tps,
            k,
            k_out,
        } => {
            d.set_item(intern!(py, "max_payload_kg"), m_payload_max)?;
            d.set_item(intern!(py, "viable"), true)?;
            d.set_item(intern!(py, "r_out"), r_out)?;
            d.set_item(intern!(py, "r_ret"), r_ret)?;
            d.set_item(intern!(py, "m_launch"), base_launch)?;
            d.set_item(intern!(py, "m_outbound_prop"), m_outbound_prop)?;
            d.set_item(intern!(py, "m_return_prop"), 0.0f64)?;
            d.set_item(intern!(py, "m_at_asteroid"), m_at_asteroid)?;
            d.set_item(intern!(py, "m_tps"), m_tps)?;
            d.set_item(intern!(py, "m_tank_return"), 0.0f64)?;
            d.set_item(intern!(py, "m_tank_outbound"), 0.0f64)?;
            d.set_item(intern!(py, "k_ret"), k)?;
            d.set_item(intern!(py, "k_out"), k_out)?;
        }
        Outcome::Full {
            m_payload_max,
            r_out,
            r_ret,
            m_launch,
            m_outbound_prop,
            m_return_prop,
            m_at_asteroid,
            m_tps,
            m_dry_return,
            m_tank_return,
            m_tank_outbound,
            k,
            k_out,
        } => {
            d.set_item(intern!(py, "max_payload_kg"), m_payload_max)?;
            d.set_item(intern!(py, "viable"), true)?;
            d.set_item(intern!(py, "r_out"), r_out)?;
            d.set_item(intern!(py, "r_ret"), r_ret)?;
            d.set_item(intern!(py, "m_launch"), m_launch)?;
            d.set_item(intern!(py, "m_outbound_prop"), m_outbound_prop)?;
            d.set_item(intern!(py, "m_return_prop"), m_return_prop)?;
            d.set_item(intern!(py, "m_at_asteroid"), m_at_asteroid)?;
            d.set_item(intern!(py, "m_tps"), m_tps)?;
            d.set_item(intern!(py, "m_dry_return"), m_dry_return)?;
            d.set_item(intern!(py, "m_tank_return"), m_tank_return)?;
            d.set_item(intern!(py, "m_tank_outbound"), m_tank_outbound)?;
            d.set_item(intern!(py, "k_ret"), k)?;
            d.set_item(intern!(py, "k_out"), k_out)?;
        }
    }
    Ok(d)
}

const N_ARGS: usize = 10;
const NAMES: [&str; N_ARGS] = [
    "leo_capacity_kg",
    "isp_s",
    "dv_out_m_s",
    "dv_ret_m_s",
    "hardware_kg",
    "dry_return_kg",
    "tps_frac",
    "isru_return",
    "structure_frac",
    "tank_frac",
];
const TPS: usize = 6;
const ISRU: usize = 7;

/// An exact Python `int` (not bool) with |n| <= 2**53, as the f64 it equals.
///
/// Every place the solver uses an argument, it meets a float operand (or goes
/// through `float()`), and CPython converts an int to float before mixed
/// arithmetic; below 2**53 that conversion is exact, so the f64 here is the
/// very operand Python computes with.  Above it, int-vs-float COMPARISONS are
/// exact in Python but not after conversion, so those calls go to Python.
pub(crate) fn exact_small_int(v: &Bound<'_, PyAny>) -> Option<f64> {
    const LIM: i64 = 1 << 53;
    let n: i64 = v.downcast_exact::<PyInt>().ok()?.extract().ok()?;
    if (-LIM..=LIM).contains(&n) {
        Some(n as f64)
    } else {
        None
    }
}

/// Read the keyword-only fast path.  `None` means "not a call the fast path
/// is sure it reproduces exactly"; the caller then defers to Python.
fn read_fast_args(
    args: &Bound<'_, PyTuple>,
    kwargs: Option<&Bound<'_, PyDict>>,
) -> Option<([f64; N_ARGS], bool)> {
    if !args.is_empty() {
        return None;
    }
    let kwargs = kwargs?;
    // Python defaults: tps_frac=0.0, isru_return=False, structure_frac=0.0,
    // tank_frac=0.0.  The six required ones have no default.
    let mut vals = [0.0f64; N_ARGS];
    let mut seen = [false; N_ARGS];
    let mut isru = false;
    for (k, v) in kwargs.iter() {
        let name: &str = k.downcast_exact::<pyo3::types::PyString>().ok()?.to_str().ok()?;
        let i = NAMES.iter().position(|n| *n == name)?;
        if i == ISRU {
            isru = v.downcast_exact::<PyBool>().ok()?.is_true();
        } else if let Ok(fl) = v.downcast_exact::<PyFloat>() {
            vals[i] = fl.value();
        } else if i == TPS {
            // The ISRU branch returns `tps_frac * dry_return_kg` as is: two
            // ints there make a Python int, which the f64 path cannot be.
            return None;
        } else {
            vals[i] = exact_small_int(&v)?;
        }
        seen[i] = true;
    }
    if !seen[..6].iter().all(|s| *s) {
        return None;
    }
    Some((vals, isru))
}

/// A callable that answers exactly like `fallback` (the Python solver), with
/// the common case computed in Rust.
#[pyclass(frozen)]
struct Solver {
    fallback: Py<PyAny>,
    g0: f64,
    fast: std::sync::atomic::AtomicU64,
    slow: std::sync::atomic::AtomicU64,
}

#[pymethods]
impl Solver {
    #[new]
    fn new(fallback: Py<PyAny>, g0: f64) -> Self {
        Solver {
            fallback,
            g0,
            fast: std::sync::atomic::AtomicU64::new(0),
            slow: std::sync::atomic::AtomicU64::new(0),
        }
    }

    #[pyo3(signature = (*args, **kwargs))]
    fn __call__<'py>(
        &self,
        py: Python<'py>,
        args: &Bound<'py, PyTuple>,
        kwargs: Option<&Bound<'py, PyDict>>,
    ) -> PyResult<Bound<'py, PyAny>> {
        use std::sync::atomic::Ordering::Relaxed;
        if let Some((v, isru)) = read_fast_args(args, kwargs) {
            if let Some(o) = solve(
                self.g0, v[0], v[1], v[2], v[3], v[4], v[5], v[6], isru, v[8], v[9],
            ) {
                if !o.has_nan() {
                    self.fast.fetch_add(1, Relaxed);
                    return Ok(to_dict(py, o)?.into_any());
                }
            }
        }
        self.slow.fetch_add(1, Relaxed);
        self.fallback.bind(py).call(args, kwargs)
    }

    /// (fast-path calls, Python-fallback calls) since construction.
    fn counts(&self) -> (u64, u64) {
        use std::sync::atomic::Ordering::Relaxed;
        (self.fast.load(Relaxed), self.slow.load(Relaxed))
    }

    #[getter]
    fn __wrapped__(&self, py: Python<'_>) -> Py<PyAny> {
        self.fallback.clone_ref(py)
    }
}

/// `exp` exactly as the solver calls it, for `verify_rust.py`'s bitwise
/// comparison against `math.exp`.
#[pyfunction]
fn exp_many(xs: Vec<f64>) -> Vec<f64> {
    xs.into_iter().map(f64::exp).collect()
}

/// `ln` exactly as the sizing loop calls it (boil-off), for the same check
/// against `math.log`.
#[pyfunction]
fn log_many(xs: Vec<f64>) -> Vec<f64> {
    xs.into_iter().map(f64::ln).collect()
}

/// Whether this build carries a deliberate one-ulp defect (in the solver,
/// or in the sizing loop's damping blend).
#[pyfunction]
fn planted_defect() -> bool {
    cfg!(feature = "planted_defect") || cfg!(feature = "planted_loop_defect")
        || cfg!(feature = "planted_ladder_defect")
        || cfg!(feature = "planted_memo_defect")
        || cfg!(feature = "planted_knapsack_defect")
        || cfg!(feature = "planted_hook_defect")
        || cfg!(feature = "planted_helper_defect")
        || cfg!(feature = "planted_sec_m3e")
        || cfg!(feature = "planted_sec_m3f")
        || cfg!(feature = "planted_search_defect")
        || cfg!(feature = "planted_prefilter_defect")
        || cfg!(feature = "planted_bound_defect")
        || cfg!(feature = "planted_loop_skip")
        || cfg!(feature = "planted_records_defect")
        || cfg!(feature = "planted_prep_defect")
        || cfg!(feature = "planted_link_defect")
        || cfg!(feature = "planted_layout_defect")
        || cfg!(feature = "planted_aim_defect")
        || cfg!(feature = "planted_optional_defect")
        || cfg!(feature = "planted_body_defect")
        || cfg!(feature = "planted_dv_defect")
        || cfg!(feature = "planted_capped_defect")
        || cfg!(feature = "planted_prologue_defect")
        || cfg!(feature = "planted_sec_m3a")
        || cfg!(feature = "planted_sec_m3b")
        || cfg!(feature = "planted_sec_m3c1")
        || cfg!(feature = "planted_sec_m3c2a")
        || cfg!(feature = "planted_sec_m3c2b")
        || cfg!(feature = "planted_sec_m3d")
        || cfg!(feature = "planted_csv_defect")
}

/// The keywords `mission_cost_prologue` reads (M2; the replay's adapter,
/// `verify_prologue.prologue_inputs`, builds exactly these).
const PRO_F: [&str; 25] = [
    "m_launch", "m_outbound_prop", "m_return_prop", "refinery_kg", "isru_plant_kg",
    "m_dry_return", "m_tank_return", "m_tank_outbound", "m_tps", "usd_per_kg_to_leo",
    "list_price_usd", "cost_per_kg_prop", "mission_duration_yr", "processing_power_w",
    "stay_yr", "ep_power_w", "plant_rated_per_w", "ep_rated_per_w",
    "isru_processing_usd_per_kg", "mining_hardware_kg", "nre_recurring_overlap_fraction",
    "contingency_fraction", "learning_curve_rate", "m_at_asteroid_strict",
    "m_tank_outbound_strict",
];
const PRO_B: [&str; 13] = [
    "isru_return", "power_is_rtg", "needs_lander", "returns_to_earth", "charge_insurance",
    "charge_tanker_flights", "escape_direct_launch", "charge_faa_event_fee",
    "apply_wacc_compounding", "model_repeat_manifest", "model_learning_curve",
    "model_programme_calendar", "model_rig_calendar_cadence",
];

/// `_mission_cost_prologue` in Rust, for the replay only (M2 of
/// RATIO_SEARCH.md; nothing in a run calls it yet).  Keywords are the values
/// the Python reads after its own conversions; returns its 43-slot tuple, or
/// None for a hand-back (`cost.rs` lists them).  A keyword of the wrong exact
/// type is a hand-back too, never a conversion.
#[pyfunction]
#[pyo3(signature = (**kwargs))]
fn mission_cost_prologue<'py>(py: Python<'py>, kwargs: Option<&Bound<'py, PyDict>>) -> PyResult<Bound<'py, PyAny>> {
    use pyo3::exceptions::PyTypeError;
    let kw = kwargs.ok_or_else(|| PyTypeError::new_err("mission_cost_prologue takes keywords"))?;
    let none = || Ok(py.None().into_bound(py));
    for (k, _) in kw.iter() {
        let name = k.downcast_exact::<pyo3::types::PyString>()?.to_cow()?.into_owned();
        let known = PRO_F.contains(&name.as_str()) || PRO_B.contains(&name.as_str())
            || ["ops", "tanker_flights", "cadence_yr", "rig_trips", "nre_amortization_missions"].contains(&name.as_str());
        if !known {
            return Err(PyTypeError::new_err(format!("mission_cost_prologue: unknown input {name:?}")));
        }
    }
    let Some(x) = cost_in(kw)? else { return none() };
    let Some(o) = cost::prologue(&x) else { return none() };
    prologue_tuple(py, &o)
}

/// `cost::In` from `mission_cost_prologue`'s keywords; None where an input is
/// not exactly the type Rust reads (the caller then asks Python).
pub(crate) fn cost_in<'py>(kw: &Bound<'py, PyDict>) -> PyResult<Option<cost::In>> {
    use pyo3::exceptions::PyTypeError;
    let none = || Ok(None);
    let get = |n: &str| -> PyResult<Bound<'py, PyAny>> {
        kw.get_item(crate::pykey(kw.py(), n))?.ok_or_else(|| PyTypeError::new_err(format!("mission_cost_prologue: missing {n:?}")))
    };
    let fx = |v: &Bound<'py, PyAny>| v.downcast_exact::<PyFloat>().ok().map(|f| f.value());
    let bx = |v: &Bound<'py, PyAny>| v.downcast_exact::<PyBool>().ok().map(|b| b.is_true());
    let ix = |v: &Bound<'py, PyAny>| -> Option<i64> {
        let n: i64 = v.downcast_exact::<PyInt>().ok()?.extract().ok()?;
        if n.abs() < (1i64 << 53) { Some(n) } else { None }
    };
    macro_rules! f { ($n:expr) => { match fx(&get($n)?) { Some(v) => v, None => return none() } } }
    macro_rules! fo { ($n:expr) => { { let v = get($n)?; if v.is_none() { None } else { match fx(&v) { Some(x) => Some(x), None => return none() } } } } }
    macro_rules! b { ($n:expr) => { match bx(&get($n)?) { Some(v) => v, None => return none() } } }
    let ops_t = get("ops")?;
    let Ok(ops_t) = ops_t.downcast_exact::<PyTuple>() else { return none() };
    if ops_t.len() != 22 { return none(); }
    let mut ov = [0.0f64; 22];
    for (i, slot) in ov.iter_mut().enumerate() {
        match fx(&ops_t.get_item(i)?) { Some(v) => *slot = v, None => return none() }
    }
    let ops = cost::Ops {
        hw_per_kg: ov[0], life_yr: ov[1], salvage: ov[2], max_trips_raw: ov[3],
        lander_per_kg: ov[4], capsule_earth_per_kg: ov[5], berthing_per_kg: ov[6],
        power_per_w: ov[7], rtg_per_w: ov[8], ep_drive_per_kw: ov[9], tank_per_kg: ov[10],
        ops_per_year: ov[11], tps_per_kg: ov[12], recovery_earth: ov[13],
        licensing_earth: ov[14], recovery_depot: ov[15], licensing_depot: ov[16],
        liability_cost: ov[17], launch_ins_raw: ov[18], nre_total: ov[19],
        autonomy_nre_total: ov[20], wacc_rate: ov[21],
    };
    let rt = get("rig_trips")?;
    if rt.is_none() { return none(); }
    let Ok(rt) = rt.downcast_exact::<PyTuple>() else { return none() };
    if rt.len() != 3 { return none(); }
    let (Some(r0), Some(r1)) = (ix(&rt.get_item(0)?), ix(&rt.get_item(1)?)) else { return none() };
    let r2v = rt.get_item(2)?;
    let r2 = if r2v.is_none() { None } else { match ix(&r2v) { Some(v) => Some(v), None => return none() } };
    let Some(tanker_flights) = ix(&get("tanker_flights")?) else { return none() };
    let Some(nre_n) = ix(&get("nre_amortization_missions")?) else { return none() };
    let model_learning_curve = b!("model_learning_curve");
    // the learning-curve rate is a passthrough slot only when the curve is on
    let lc = get("learning_curve_rate")?;
    let learning_curve_rate = if model_learning_curve { match fx(&lc) { Some(v) => v, None => return none() } } else { fx(&lc).unwrap_or(1.0) };
    let x = cost::In {
        ops,
        m_launch: f!("m_launch"), m_outbound_prop: f!("m_outbound_prop"),
        m_return_prop: f!("m_return_prop"), refinery_kg: f!("refinery_kg"),
        isru_plant_kg: f!("isru_plant_kg"), m_dry_return: f!("m_dry_return"),
        m_tank_return: f!("m_tank_return"), m_tank_outbound: f!("m_tank_outbound"),
        m_tps: f!("m_tps"), m_at_asteroid_strict: fo!("m_at_asteroid_strict"),
        m_tank_outbound_strict: fo!("m_tank_outbound_strict"),
        usd_per_kg_to_leo: f!("usd_per_kg_to_leo"), tanker_flights,
        list_price_usd: f!("list_price_usd"), cost_per_kg_prop: f!("cost_per_kg_prop"),
        mission_duration_yr: f!("mission_duration_yr"),
        processing_power_w: f!("processing_power_w"), stay_yr: f!("stay_yr"),
        isru_return: b!("isru_return"), ep_power_w: f!("ep_power_w"),
        power_is_rtg: b!("power_is_rtg"), cadence_yr: fo!("cadence_yr"),
        rig_trips: (r0, r1, r2),
        plant_rated_per_w: f!("plant_rated_per_w"), ep_rated_per_w: f!("ep_rated_per_w"),
        needs_lander: b!("needs_lander"), returns_to_earth: b!("returns_to_earth"),
        charge_insurance: b!("charge_insurance"),
        charge_tanker_flights: b!("charge_tanker_flights"),
        escape_direct_launch: b!("escape_direct_launch"),
        charge_faa_event_fee: b!("charge_faa_event_fee"),
        isru_processing_usd_per_kg: f!("isru_processing_usd_per_kg"),
        mining_hardware_kg: f!("mining_hardware_kg"),
        nre_recurring_overlap_fraction: f!("nre_recurring_overlap_fraction"),
        contingency_fraction: f!("contingency_fraction"),
        apply_wacc_compounding: b!("apply_wacc_compounding"),
        model_repeat_manifest: b!("model_repeat_manifest"),
        model_learning_curve, learning_curve_rate,
        model_programme_calendar: b!("model_programme_calendar"),
        nre_amortization_missions: nre_n,
        model_rig_calendar_cadence: b!("model_rig_calendar_cadence"),
    };
    Ok(Some(x))
}

/// `_mission_cost_prologue`'s tuple from the native prologue's answer.
fn prologue_tuple<'py>(py: Python<'py>, o: &cost::Out) -> PyResult<Bound<'py, PyAny>> {
    let fl = |i: usize| -> PyResult<Bound<'py, PyAny>> { Ok(o.f[i].into_pyobject(py)?.into_any()) };
    let rig = PyTuple::new(py, [
        o.rig_trips.0.into_pyobject(py)?.into_any(), o.rig_trips.1.into_pyobject(py)?.into_any(),
        match o.rig_trips.2 { Some(v) => v.into_pyobject(py)?.into_any(), None => py.None().into_bound(py) },
    ])?.into_any();
    let rep = match o.repeat_saved {
        Some((a, b2, c)) => PyTuple::new(py, [a, b2, c])?.into_any(),
        None => py.None().into_bound(py),
    };
    let mut items: Vec<Bound<'py, PyAny>> = Vec::with_capacity(43);
    for i in 0..43 {
        items.push(match i {
            2 => o.tanker_flights.into_pyobject(py)?.into_any(),
            5 => PyBool::new(py, o.return_prop_is_ongoing).to_owned().into_any(),
            7 => rig.clone(),
            39 => PyBool::new(py, o.model_programme_calendar).to_owned().into_any(),
            40 => o.nre_amortization_missions.into_pyobject(py)?.into_any(),
            41 => PyBool::new(py, o.model_rig_calendar_cadence).to_owned().into_any(),
            42 => rep.clone(),
            _ => fl(i)?,
        });
    }
    Ok(PyTuple::new(py, items)?.into_any())
}

/// M3a of RATIO_SEARCH.md, for the replay only (`verify_sections.py`):
/// `_evaluate_combo_at_ratio` from its first line to the sizing loop's call.
/// Four dicts, the handles and the candidate (`evaluator.rs` names their
/// fields); answers `("refuse",)`, `("handback", reason)` or
/// `("loop", {keyword: value})`.  A field of the wrong exact type is a
/// hand-back (`not_exact`), never a conversion.
/// M3's four handles from their dicts, by the exact-type rules (None: a
/// field of the wrong exact type, a hand-back `not_exact`).
#[allow(clippy::type_complexity)]
fn read_handles<'py>(
    run: &Bound<'py, PyDict>, body: &Bound<'py, PyDict>,
    combo: &Bound<'py, PyDict>, cand: &Bound<'py, PyDict>,
) -> PyResult<Option<(evaluator::Run, evaluator::Body, evaluator::Combo, evaluator::Cand)>> {
    let Some((r, bd, c)) = read_rbc(run, body, combo)? else { return Ok(None) };
    let Some(x) = read_cand(cand)? else { return Ok(None) };
    Ok(Some((r, bd, c, x)))
}

/// `_ep_layout` as `Cand::layout`: None, "free", "one" or "two"; anything else is None.
pub(crate) fn layout_code(v: &Bound<'_, PyAny>) -> Option<u8> {
    if v.is_none() {
        return Some(0);
    }
    match v.extract::<String>().ok()?.as_str() {
        "one" => Some(evaluator::ONE),
        "two" => Some(evaluator::TWO),
        "free" => Some(evaluator::FREE),
        _ => None,
    }
}

/// The candidate's own arguments, each of the type Python's arithmetic sees.
fn read_cand<'py>(cand: &Bound<'py, PyDict>) -> PyResult<Option<evaluator::Cand>> {
    use pyo3::exceptions::PyTypeError;
    let item = |d: &Bound<'py, PyDict>, n: &str| -> PyResult<Bound<'py, PyAny>> {
        d.get_item(crate::pykey(d.py(), n))?.ok_or_else(|| PyTypeError::new_err(format!("m3a_loop_inputs: missing {n:?}")))
    };
    let fx = |v: &Bound<'py, PyAny>| v.downcast_exact::<PyFloat>().ok().map(|f| f.value());
    let bx = |v: &Bound<'py, PyAny>| v.downcast_exact::<PyBool>().ok().map(|b| b.is_true());
    macro_rules! f { ($d:expr, $n:expr) => { match fx(&item($d, $n)?) { Some(v) => v, None => return Ok(None) } } }
    macro_rules! fo { ($d:expr, $n:expr) => { { let v = item($d, $n)?; if v.is_none() { None } else { match fx(&v) { Some(x) => Some(x), None => return Ok(None) } } } } }
    macro_rules! b { ($d:expr, $n:expr) => { match bx(&item($d, $n)?) { Some(v) => v, None => return Ok(None) } } }
    macro_rules! bo { ($d:expr, $n:expr) => { { let v = item($d, $n)?; if v.is_none() { None } else { match bx(&v) { Some(x) => Some(x), None => return Ok(None) } } } } }
    Ok(Some(evaluator::Cand {
        dv_out_m_s: f!(cand, "dv_out_m_s"), dv_ret_m_s: f!(cand, "dv_ret_m_s"),
        aero: bo!(cand, "aero"), tps_frac: fo!(cand, "tps_frac"), isru: b!(cand, "isru"),
        power_rtg: b!(cand, "power_rtg"), target_ratio: f!(cand, "target_ratio"),
        beneficiate: bo!(cand, "beneficiate"), dv_capture_m_s: f!(cand, "dv_capture_m_s"),
        relax: b!(cand, "relax"),
        layout: match cand.get_item("layout")? {
            None => 0,
            Some(v) => match layout_code(&v) { Some(n) => n, None => return Ok(None) },
        },
    }))
}

/// The per-run, per-body and per-combo handles, each value of the type
/// Python's arithmetic sees.
fn read_rbc<'py>(
    run: &Bound<'py, PyDict>, body: &Bound<'py, PyDict>, combo: &Bound<'py, PyDict>,
) -> PyResult<Option<(evaluator::Run, evaluator::Body, evaluator::Combo)>> {
    use pyo3::exceptions::PyTypeError;
    let (run, body, combo) = (run.clone(), body.clone(), combo.clone());
    let item = |d: &Bound<'py, PyDict>, n: &str| -> PyResult<Bound<'py, PyAny>> {
        d.get_item(crate::pykey(d.py(), n))?.ok_or_else(|| PyTypeError::new_err(format!("m3a_loop_inputs: missing {n:?}")))
    };
    let fx = |v: &Bound<'py, PyAny>| v.downcast_exact::<PyFloat>().ok().map(|f| f.value());
    let bx = |v: &Bound<'py, PyAny>| v.downcast_exact::<PyBool>().ok().map(|b| b.is_true());
    macro_rules! f { ($d:expr, $n:expr) => { match fx(&item($d, $n)?) { Some(v) => v, None => return Ok(None) } } }
    macro_rules! b { ($d:expr, $n:expr) => { match bx(&item($d, $n)?) { Some(v) => v, None => return Ok(None) } } }
    let ops_t = item(&body, "ops")?;
    let Ok(ops_t) = ops_t.downcast_exact::<PyTuple>() else { return Ok(None) };
    if ops_t.len() != 12 { return Ok(None); }
    let mut ops = [0.0f64; 12];
    for (i, slot) in ops.iter_mut().enumerate() {
        match fx(&ops_t.get_item(i)?) { Some(v) => *slot = v, None => return Ok(None) }
    }
    let r = evaluator::Run {
        model_tank_mass: b!(&run, "model_tank_mass"), uses_tps: b!(&run, "uses_tps"),
        heat_shield_frac_of_payload: f!(&run, "heat_shield_frac_of_payload"),
        model_isru_processing: b!(&run, "model_isru_processing"),
        use_beneficiation: b!(&run, "use_beneficiation"),
        model_low_thrust_time: b!(&run, "model_low_thrust_time"),
        model_propellant_boiloff: b!(&run, "model_propellant_boiloff"),
        model_return_coast_boiloff: b!(&run, "model_return_coast_boiloff"),
        station_keeping_floor_yr: f!(&run, "station_keeping_floor_yr"),
        damp_sizing_loop: b!(&run, "damp_sizing_loop"),
        separate_ep_units: b!(&run, "separate_ep_units"),
        search_ep_layout: b!(&run, "search_ep_layout"),
        max_settle_repairs: {
            let v = item(&run, "max_settle_repairs")?;
            match v.downcast_exact::<PyInt>().ok().and_then(|n| n.extract().ok()) { Some(n) => n, None => return Ok(None) }
        },
        refinery_throughput: f!(&run, "refinery_throughput"),
        isru_plant_throughput: f!(&run, "isru_plant_throughput"),
        water_wh: f!(&run, "water_wh"), g0: f!(&run, "g0"),
        water_kg_per_kg_hydrolox: f!(&run, "water_kg_per_kg_hydrolox"),
    };
    let bd = evaluator::Body {
        mineable_kg: f!(&body, "mineable_kg"), throughput_cap_kg: f!(&body, "throughput_cap_kg"),
        structure_frac: f!(&body, "structure_frac"), window_wait_yr: f!(&body, "window_wait_yr"),
        ops, solar_w_per_kg: f!(&body, "solar_w_per_kg"),
        plant_w_per_kg_solar: f!(&body, "plant_w_per_kg_solar"),
        has_refinery: b!(&body, "has_refinery"),
    };
    let Some(c) = read_combo(&combo)? else { return Ok(None) };
    Ok(Some((r, bd, c)))
}

/// `read_rbc`'s combo (L1: also what `Parsed::with_combo` parses again).
pub(crate) fn read_combo<'py>(combo: &Bound<'py, PyDict>) -> PyResult<Option<evaluator::Combo>> {
    use pyo3::exceptions::PyTypeError;
    let item = |d: &Bound<'py, PyDict>, n: &str| -> PyResult<Bound<'py, PyAny>> {
        d.get_item(crate::pykey(d.py(), n))?.ok_or_else(|| PyTypeError::new_err(format!("m3a_loop_inputs: missing {n:?}")))
    };
    let fx = |v: &Bound<'py, PyAny>| v.downcast_exact::<PyFloat>().ok().map(|f| f.value());
    macro_rules! f { ($d:expr, $n:expr) => { match fx(&item($d, $n)?) { Some(v) => v, None => return Ok(None) } } }
    macro_rules! fo { ($d:expr, $n:expr) => { { let v = item($d, $n)?; if v.is_none() { None } else { match fx(&v) { Some(x) => Some(x), None => return Ok(None) } } } } }
    Ok(Some(evaluator::Combo {
        leo_cap: f!(combo, "leo_cap"), dv_penalty: f!(combo, "dv_penalty"),
        thruster_eff_row: fo!(combo, "thruster_eff_row"),
        thruster_kg_per_n_row: fo!(combo, "thruster_kg_per_n_row"),
        tank_frac: f!(combo, "tank_frac"), isp_s_val: f!(combo, "isp_s_val"),
        boiloff_pct: f!(combo, "boiloff_pct"), isru_ratio: fo!(combo, "isru_ratio"),
        isru_water_per_kg_prop: f!(combo, "isru_water_per_kg_prop"),
        isru_processing_wh: fo!(combo, "isru_processing_wh"),
    }))
}

#[pyfunction]
fn m3a_loop_inputs<'py>(
    py: Python<'py>, run: Bound<'py, PyDict>, body: Bound<'py, PyDict>,
    combo: Bound<'py, PyDict>, cand: Bound<'py, PyDict>,
) -> PyResult<Bound<'py, PyAny>> {
    use pyo3::exceptions::PyTypeError;
    let back = |why: &str| -> PyResult<Bound<'py, PyAny>> {
        Ok(PyTuple::new(py, ["handback".into_pyobject(py)?.into_any(),
                              why.into_pyobject(py)?.into_any()])?.into_any())
    };
    let Some((r, bd, c, x)) = read_handles(&run, &body, &combo, &cand)? else { return back("not_exact") };
    match evaluator::to_loop(&r, &bd, &c, &x) {
        evaluator::Exit::Refuse => Ok(PyTuple::new(py, ["refuse"])?.into_any()),
        evaluator::Exit::HandBack(why) => back(why),
        evaluator::Exit::Loop(li) => {
            let d = PyDict::new(py);
            for (k, v) in li.f {
                #[cfg(feature = "planted_sec_m3a")]
                let v = if k == "dv_ret_stored" { f64::from_bits(v.to_bits() ^ 1) } else { v };
                d.set_item(k, v)?;
            }
            for (k, v) in li.b {
                d.set_item(k, v)?;
            }
            Ok(PyTuple::new(py, ["loop".into_pyobject(py)?.into_any(), d.into_any()])?.into_any())
        }
    }
}

/// How `m3b_core` ends before the loop's answer is read: Python returns
/// None, or the input is not one Rust reproduces (the reason, counted).
pub(crate) enum Pre {
    Refuse,
    HandBack(&'static str),
}

/// The replay entries' rendering of a `Pre`: ("pre", ("refuse",)) or
/// ("pre", ("handback", why)).
fn pre_tuple<'py>(py: Python<'py>, p: Pre) -> PyResult<Bound<'py, PyAny>> {
    let s = |v: &str| -> PyResult<Bound<'py, PyAny>> { Ok(v.into_pyobject(py)?.into_any()) };
    let inner = match p {
        Pre::Refuse => PyTuple::new(py, [s("refuse")?])?,
        Pre::HandBack(why) => PyTuple::new(py, [s("handback")?, s(why)?])?,
    };
    Ok(PyTuple::new(py, [s("pre")?, inner.into_any()])?.into_any())
}

/// M3a and M3b from the handles: the loop's answer and the exits' inputs,
/// or how it ended before them (`Pre`) when M3a did not reach the loop.
#[allow(clippy::type_complexity)]
fn m3b_core<'py>(
    py: Python<'py>, run: &Bound<'py, PyDict>, body: &Bound<'py, PyDict>,
    combo: &Bound<'py, PyDict>, cand: &Bound<'py, PyDict>, extra: &Bound<'py, PyDict>,
) -> PyResult<Result<(sizing::Ran, evaluator::After, evaluator::LoopIn), Pre>> {
    use pyo3::exceptions::PyTypeError;
    let _ = py;
    let Some((r, bd, c, x)) = read_handles(run, body, combo, cand)? else { return Ok(Err(Pre::HandBack("not_exact"))) };
    let li = match evaluator::to_loop(&r, &bd, &c, &x) {
        evaluator::Exit::Refuse => return Ok(Err(Pre::Refuse)),
        evaluator::Exit::HandBack(why) => return Ok(Err(Pre::HandBack(why))),
        evaluator::Exit::Loop(li) => li,
    };
    let item = |n: &str| -> PyResult<Bound<'py, PyAny>> {
        extra.get_item(crate::pykey(extra.py(), n))?.ok_or_else(|| PyTypeError::new_err(format!("m3b_after_loop: missing {n:?}")))
    };
    // a float, or an exact int the loop accepts in that slot (as SizingLoop.run does)
    let num = |v: &Bound<'py, PyAny>| -> Option<f64> {
        if let Ok(f) = v.downcast_exact::<PyFloat>() { return Some(f.value()); }
        let n: i64 = v.downcast_exact::<PyInt>().ok()?.extract().ok()?;
        if n.abs() < (1i64 << 53) { Some(n as f64) } else { None }
    };
    let bx = |v: &Bound<'py, PyAny>| v.downcast_exact::<PyBool>().ok().map(|b| b.is_true());
    let mut f = li.f.clone();
    for n in ["ep_target_thrust_yr", "rtg_max_power_w", "mining_hardware_kg", "return_vehicle_dry_kg",
              "station_keeping_floor_yr", "mine_rate_kg_per_day", "ice_frac"] {
        match num(&item(n)?) { Some(v) => f.push((n, v)), None => return Ok(Err(Pre::HandBack("not_exact"))) }
    }
    let mut b = li.b.clone();
    for n in ["carry_ep_home", "model_isru_feed_budget", "size_ep_on_flown_load",
              "model_raw_excavation_power", "model_water_liberation", "model_volatile_containment",
              "refit_rtg_ceiling", "has_refinery", "has_phases"] {
        match bx(&item(n)?) { Some(v) => b.push((n, v)), None => return Ok(Err(Pre::HandBack("not_exact"))) }
    }
    let capv = item("payload_cap_kg")?;
    let cap = if capv.is_none() { None } else { match capv.downcast_exact::<PyFloat>() { Ok(v) => Some(v.value()), Err(_) => return Ok(Err(Pre::HandBack("not_exact"))) } };
    let Some(input) = sizing::in_from_names(&f, &b, cap) else { return Ok(Err(Pre::HandBack("loop_inputs"))) };
    let native = sizing::native_from(&item("cargo")?);
    let ran = sizing::run_native(r.g0, &input, native.as_ref(), &item("hold_refining")?, &item("cargo_water")?)?;
    let get_f = |name: &str| f.iter().find(|(k, _)| crate::same(k, name)).map(|(_, v)| *v).unwrap_or(f64::NAN);
    let relaxv = item("relax_arg")?;
    let relax = if relaxv.is_none() { None } else { match bx(&relaxv) { Some(v) => Some(v), None => return Ok(Err(Pre::HandBack("not_exact"))) } };
    let ints = |n: &str| -> PyResult<Option<i64>> { Ok(item(n)?.downcast_exact::<PyInt>().ok().and_then(|i| i.extract().ok())) };
    let (Some(depth), Some(damped)) = (ints("repair_depth")?, ints("damped_steps")?) else { return Ok(Err(Pre::HandBack("not_exact"))) };
    let (Some(resize), Some(relax_osc)) = (bx(&item("resize_load")?), bx(&item("relax_oscillating_sizing")?)) else { return Ok(Err(Pre::HandBack("not_exact"))) };
    let a = evaluator::After {
        relax_oscillating_sizing: relax_osc, repair_depth: depth, max_repairs: r.max_settle_repairs, damped_steps: damped, relax,
        resize_load: resize, payload_cap: cap, mining_hardware_kg: get_f("mining_hardware_kg"),
        rtg_max_power_w: get_f("rtg_max_power_w"), station_keeping_floor_yr: get_f("station_keeping_floor_yr"),
        throughput_cap_kg: get_f("throughput_cap_kg"), mineable_kg: get_f("mineable_kg"),
        window_wait_yr: get_f("window_wait_yr"), isru_plant_rate: get_f("isru_plant_rate"),
    };
    Ok(Ok((ran, a, li)))
}

/// M3b of RATIO_SEARCH.md, for the replay only: M3a's loop inputs, the loop
/// called natively (`sizing::run_native`), and the exits after it.  `extra`
/// holds the loop's passthrough keywords (config and context reads), the
/// knapsack's `cargo` and its two callbacks, and what the exits read.
/// Answers `(kind, state, refit_args, next)`, `next` being `("refuse",
/// why)`, `("recurse", [(cap, depth, damped, relax, resize), ...])`,
/// `("continue", hardware_total_kg)` or `("handback", why)`; or
/// `("pre", m3a_answer)` when M3a did not reach the loop.
#[pyfunction]
fn m3b_after_loop<'py>(
    py: Python<'py>, run: Bound<'py, PyDict>, body: Bound<'py, PyDict>,
    combo: Bound<'py, PyDict>, cand: Bound<'py, PyDict>, extra: Bound<'py, PyDict>,
) -> PyResult<Bound<'py, PyAny>> {
    let s = |v: &str| -> PyResult<Bound<'py, PyAny>> { Ok(v.into_pyobject(py)?.into_any()) };
    let item = |n: &str| -> PyResult<Bound<'py, PyAny>> {
        extra.get_item(crate::pykey(extra.py(), n))?.ok_or_else(|| pyo3::exceptions::PyTypeError::new_err(format!("m3b_after_loop: missing {n:?}")))
    };
    let (ran, a, _li) = match m3b_core(py, &run, &body, &combo, &cand, &extra)? {
        Ok(v) => v,
        Err(p) => return pre_tuple(py, p),
    };
    let next = match evaluator::after_loop(&ran, &a) {
        evaluator::Next::Refuse(why) => PyTuple::new(py, [s("refuse")?, s(why)?])?.into_any(),
        evaluator::Next::HandBack(why) => PyTuple::new(py, [s("handback")?, s(why)?])?.into_any(),
        evaluator::Next::Continue { hardware_total_kg } => {
            #[cfg(feature = "planted_sec_m3b")]
            let hardware_total_kg = f64::from_bits(hardware_total_kg.to_bits() ^ 1);
            PyTuple::new(py, [s("continue")?, hardware_total_kg.into_pyobject(py)?.into_any()])?.into_any()
        }
        evaluator::Next::Recurse(v) => {
            let items: Vec<Bound<'py, PyAny>> = v.into_iter().map(|(cap, d, dm, rl, rz)| -> PyResult<Bound<'py, PyAny>> {
                let capo = match cap { Some(x) => x.into_pyobject(py)?.into_any(), None => py.None().into_bound(py) };
                let rlo = match rl { Some(x) => PyBool::new(py, x).to_owned().into_any(), None => py.None().into_bound(py) };
                Ok(PyTuple::new(py, [capo, d.into_pyobject(py)?.into_any(), dm.into_pyobject(py)?.into_any(),
                                     rlo, PyBool::new(py, rz).to_owned().into_any()])?.into_any())
            }).collect::<PyResult<_>>()?;
            PyTuple::new(py, [s("recurse")?, pyo3::types::PyList::new(py, items)?.into_any()])?.into_any()
        }
    };
    let args = match ran.args {
        Some((p, q, w)) => PyTuple::new(py, [p, q, w])?.into_any(),
        None => py.None().into_bound(py),
    };
    let kind = ran.kind;
    let unset = item("unset")?;
    let state = ran.state_py(py, &unset)?;
    Ok(PyTuple::new(py, [kind.into_pyobject(py)?.into_any(), state.into_any(), args, next])?.into_any())
}

/// M3c1 of RATIO_SEARCH.md, for the replay only: M3a, M3b, then the settle-up
/// from the volume cap to the beneficiation mass balance (`evaluator::settle1`).
/// `s1` holds what it reads besides the loop: the body's `density_gcm3`
/// (`float()` or None), the vehicle's `fairing_m3` and two config flags.
/// Answers M3b's `(kind, state, args, next)` with `next` extended by
/// `("try", (cap, depth, damped, relax, resize), then)` for a repair whose
/// None lets the frame go on, and `("settled", {name: value})` for the locals
/// the containment settle reads.
#[pyfunction]
fn m3c1_settle<'py>(
    py: Python<'py>, run: Bound<'py, PyDict>, body: Bound<'py, PyDict>,
    combo: Bound<'py, PyDict>, cand: Bound<'py, PyDict>, extra: Bound<'py, PyDict>,
    s1: Bound<'py, PyDict>,
) -> PyResult<Bound<'py, PyAny>> {
    use pyo3::exceptions::PyTypeError;
    let s = |v: &str| -> PyResult<Bound<'py, PyAny>> { Ok(v.into_pyobject(py)?.into_any()) };
    let (ran, a, _li) = match m3b_core(py, &run, &body, &combo, &cand, &extra)? {
        Ok(v) => v,
        Err(p) => return pre_tuple(py, p),
    };
    let after = evaluator::after_loop(&ran, &a);
    let get = |n: &str| -> PyResult<Bound<'py, PyAny>> {
        s1.get_item(crate::pykey(s1.py(), n))?.ok_or_else(|| PyTypeError::new_err(format!("m3c1_settle: missing {n:?}")))
    };
    let fx = |v: &Bound<'py, PyAny>| v.downcast_exact::<PyFloat>().ok().map(|f| f.value());
    let bx = |v: &Bound<'py, PyAny>| v.downcast_exact::<PyBool>().ok().map(|b| b.is_true());
    let back = |why: &str| -> PyResult<Bound<'py, PyAny>> { Ok(PyTuple::new(py, [s("handback")?, s(why)?])?.into_any()) };
    fn rec<'py>(py: Python<'py>, r: &evaluator::Recurse) -> PyResult<Bound<'py, PyAny>> {
        let (cap, d, dm, rl, rz) = *r;
        let capo = match cap { Some(x) => x.into_pyobject(py)?.into_any(), None => py.None().into_bound(py) };
        let rlo = match rl { Some(x) => PyBool::new(py, x).to_owned().into_any(), None => py.None().into_bound(py) };
        Ok(PyTuple::new(py, [capo, d.into_pyobject(py)?.into_any(), dm.into_pyobject(py)?.into_any(),
                             rlo, PyBool::new(py, rz).to_owned().into_any()])?.into_any())
    }
    fn render<'py>(py: Python<'py>, n: evaluator::Next1) -> PyResult<Bound<'py, PyAny>> {
        let s = |v: &str| -> PyResult<Bound<'py, PyAny>> { Ok(v.into_pyobject(py)?.into_any()) };
        Ok(match n {
            evaluator::Next1::Refuse => PyTuple::new(py, [s("refuse")?, s("settle1")?])?.into_any(),
            evaluator::Next1::HandBack(why) => PyTuple::new(py, [s("handback")?, s(why)?])?.into_any(),
            evaluator::Next1::Try(r, then, _) => PyTuple::new(py, [s("try")?, rec(py, &r)?, render(py, *then)?])?.into_any(),
            evaluator::Next1::Continue(done) => {
                let d = PyDict::new(py);
                for (k, v) in done.f {
                    #[cfg(feature = "planted_sec_m3c1")]
                    let v = if k == "feed_kg" { f64::from_bits(v.to_bits() ^ 1) } else { v };
                    d.set_item(k, v)?;
                }
                for (k, v) in done.b { d.set_item(k, v)?; }
                PyTuple::new(py, [s("settled")?, d.into_any()])?.into_any()
            }
        })
    }
    let next = match after {
        evaluator::Next::Continue { .. } => {
            let dens = get("density_gcm3")?;
            let density_gcm3 = if dens.is_none() { None } else { match fx(&dens) { Some(v) => Some(v), None => return back("not_exact") } };
            let (Some(fairing_m3), Some(feed_budget), Some(reclose)) = (
                fx(&get("fairing_m3")?), bx(&get("model_isru_feed_budget")?),
                bx(&get("reclose_volume_capped_hold")?)) else { return back("not_exact") };
            let models_boiloff = bx(&get("models_boiloff")?).unwrap_or(false);
            let isru = bx(&get("isru")?).unwrap_or(false);
            let beneficiate = bx(&get("beneficiate")?).unwrap_or(false);
            let target_ratio = match fx(&get("target_ratio")?) { Some(v) => v, None => return back("not_exact") };
            let x = evaluator::Settle1 {
                density_gcm3, fairing_m3, throughput_cap_kg: a.throughput_cap_kg,
                mineable_kg: a.mineable_kg, isru, beneficiate, target_ratio, models_boiloff,
                payload_cap: a.payload_cap, repair_depth: a.repair_depth,
                damped_steps: a.damped_steps, resize_load: a.resize_load,
                model_isru_feed_budget: feed_budget, reclose_volume_capped_hold: reclose,
                isru_feed_kg: ran.isru_feed_kg, trial_payload: ran.trial_payload,
                return_dry_kg: ran.return_dry_kg, structure_frac_eff: ran.structure_frac_eff,
                damped_here: ran.damped_here as i64, max_payload_kg: ran.max_payload_kg,
                r_ret: ran.r_ret, r_out: ran.r_out,
            };
            render(py, evaluator::settle1(&x))?
        }
        evaluator::Next::Refuse(why) => PyTuple::new(py, [s("refuse")?, s(why)?])?.into_any(),
        evaluator::Next::HandBack(why) => back(why)?,
        evaluator::Next::Recurse(v) => {
            let items: Vec<Bound<'py, PyAny>> = v.iter().map(|r| rec(py, r)).collect::<PyResult<_>>()?;
            PyTuple::new(py, [s("recurse")?, pyo3::types::PyList::new(py, items)?.into_any()])?.into_any()
        }
    };
    Ok(next)
}

/// M3c2a of RATIO_SEARCH.md, for the replay only: M3a, M3b, M3c1, then the
/// containment settle (`evaluator::settle2a`).  `s1` as for `m3c1_settle`.
/// Answers `("settled2", {name: value}, hold_water)`, `("refuse", ...)`,
/// `("recurse", [args])`, `("handback", why)`, or `("tried", ...)` when
/// M3c1 tried a repair first (a frame that goes on after it is held to
/// the `then`), or `("pre", ...)`.
///
/// M3c2b: with `through_plant`, a frame that settles its containment goes on
/// through the plant settle (`evaluator::settle2b`) and answers
/// `("settled2b", {name: value}, actual_cascade, tag)` or its refusal or
/// recursion; `s1` then also holds the propellant's `density_kg_per_L`
/// (`float(... or 0.0)`) and three config fields.
#[pyfunction]
#[pyo3(signature = (run, body, combo, cand, extra, s1, through_plant=false, through_shape=false))]
fn m3c2a_settle<'py>(
    py: Python<'py>, run: Bound<'py, PyDict>, body: Bound<'py, PyDict>,
    combo: Bound<'py, PyDict>, cand: Bound<'py, PyDict>, extra: Bound<'py, PyDict>,
    s1: Bound<'py, PyDict>, through_plant: bool, through_shape: bool,
) -> PyResult<Bound<'py, PyAny>> {
    use pyo3::exceptions::PyTypeError;
    let s = |v: &str| -> PyResult<Bound<'py, PyAny>> { Ok(v.into_pyobject(py)?.into_any()) };
    let back = |why: &str| -> PyResult<Bound<'py, PyAny>> { Ok(PyTuple::new(py, [s("handback")?, s(why)?])?.into_any()) };
    let (ran, a, li) = match m3b_core(py, &run, &body, &combo, &cand, &extra)? {
        Ok(v) => v,
        Err(p) => return pre_tuple(py, p),
    };
    if !matches!(evaluator::after_loop(&ran, &a), evaluator::Next::Continue { .. }) {
        return Ok(PyTuple::new(py, [s("not_m3c2")?])?.into_any());
    }
    let get = |d: &Bound<'py, PyDict>, n: &str| -> PyResult<Bound<'py, PyAny>> {
        d.get_item(crate::pykey(d.py(), n))?.ok_or_else(|| PyTypeError::new_err(format!("m3c2a_settle: missing {n:?}")))
    };
    let fx = |v: &Bound<'py, PyAny>| v.downcast_exact::<PyFloat>().ok().map(|f| f.value());
    let num = |v: &Bound<'py, PyAny>| -> Option<f64> {
        if let Ok(f) = v.downcast_exact::<PyFloat>() { return Some(f.value()); }
        let n: i64 = v.downcast_exact::<PyInt>().ok()?.extract().ok()?;
        if n.abs() < (1i64 << 53) { Some(n as f64) } else { None }
    };
    let bx = |v: &Bound<'py, PyAny>| v.downcast_exact::<PyBool>().ok().map(|b| b.is_true());
    let lf = |n: &str| li.f.iter().find(|(k, _)| crate::same(k, n)).map(|(_, v)| *v);
    let lb = |n: &str| li.b.iter().find(|(k, _)| crate::same(k, n)).map(|(_, v)| *v);
    // M3c1, as m3c1_settle runs it
    let dens = get(&s1, "density_gcm3")?;
    let density_gcm3 = if dens.is_none() { None } else { match fx(&dens) { Some(v) => Some(v), None => return back("not_exact") } };
    let (Some(fairing_m3), Some(feed_budget), Some(reclose)) = (
        fx(&get(&s1, "fairing_m3")?), bx(&get(&s1, "model_isru_feed_budget")?),
        bx(&get(&s1, "reclose_volume_capped_hold")?)) else { return back("not_exact") };
    let (Some(isru), Some(beneficiate), Some(models_boiloff), Some(target_ratio)) =
        (lb("isru"), lb("beneficiate"), lb("models_boiloff"), lf("target_ratio")) else { return back("m3a") };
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
    let mut tried = false;
    while let evaluator::Next1::Try(_, then, _) = n1 {
        tried = true;
        n1 = *then;
    }
    let done = match n1 {
        evaluator::Next1::Continue(d) => d,
        _ => return Ok(PyTuple::new(py, [s("not_m3c2")?])?.into_any()),
    };
    let df = |n: &str| done.f.iter().find(|(k, _)| crate::same(k, n)).map(|(_, v)| *v).unwrap_or(f64::NAN);
    let m_payload = df("m_payload");
    let feed_kg = df("feed_kg");
    // the knapsack step, as the loop takes it
    let ex = |n: &str| get(&extra, n);
    let (Some(has_refinery), Some(has_phases), Some(water_lib), Some(contain), Some(carry_ep_home)) = (
        bx(&ex("has_refinery")?), bx(&ex("has_phases")?), bx(&ex("model_water_liberation")?),
        bx(&ex("model_volatile_containment")?), bx(&ex("carry_ep_home")?)) else { return back("not_exact") };
    let (Some(ice_frac), Some(rvd)) = (num(&ex("ice_frac")?), num(&ex("return_vehicle_dry_kg")?)) else { return back("not_exact") };
    let Some(containment_per_kg) = lf("containment_per_kg") else { return back("m3a") };
    let need = water_lib || (contain && containment_per_kg > 0.0);
    let native = sizing::native_from(&ex("cargo")?);
    let Some((refine_wh, hold_water, cargo_water)) = sizing::hold_and_water(
        native.as_ref(), &ex("hold_refining")?, &ex("cargo_water")?, has_refinery, has_phases,
        beneficiate, need, ice_frac, m_payload, feed_kg)? else { return back("knapsack") };
    let (k_ret, k_out) = ran.k_ret_out();
    let rvd = rvd;
    let (Some(tps_frac), Some(tank_frac), Some(structure_frac), Some(fpp), Some(wpp), Some(separate_ep)) = (
        lf("tps_frac"), lf("tank_frac"), lf("structure_frac"), lf("isru_feed_per_kg_prop"),
        lf("isru_water_per_kg_prop"), lb("separate_ep")) else { return back("m3a") };
    let x2 = evaluator::Settle2a {
        m_payload, feed_kg, r_ret: df("r_ret"), k_ret, k_out, refine_wh, hold_water,
        cargo_water_kg: cargo_water, model_volatile_containment: contain, containment_per_kg,
        structure_frac, return_vehicle_dry_kg: rvd, ep_system_kg: ran.ep_system_kg,
        ep_ret_share: ran.ep_ret_share(), separate_ep, carry_ep_home, tps_frac, tank_frac,
        isru, isru_feed_per_kg_prop: fpp, isru_water_per_kg_prop: wpp,
        isru_prop_kg: ran.isru_prop_kg, isru_feed_kg: ran.isru_feed_kg,
        model_isru_feed_budget: feed_budget, throughput_cap_kg: a.throughput_cap_kg,
        mineable_kg: a.mineable_kg, return_dry_kg: ran.return_dry_kg,
        repair_depth: a.repair_depth, max_repairs: a.max_repairs, damped: a.damped_steps + ran.damped_here as i64,
        resize_load: a.resize_load,
    };
    let tag = if tried { "tried" } else { "plain" };
    Ok(match evaluator::settle2a(&x2) {
        evaluator::Next2::Refuse => PyTuple::new(py, [s("refuse")?, s(tag)?])?.into_any(),
        evaluator::Next2::HandBack(why) => back(why)?,
        evaluator::Next2::Recurse((cap, d, dm, _rl, rz)) => {
            let capo = match cap { Some(x) => x.into_pyobject(py)?.into_any(), None => py.None().into_bound(py) };
            let r = PyTuple::new(py, [capo, d.into_pyobject(py)?.into_any(), dm.into_pyobject(py)?.into_any(),
                                      py.None().into_bound(py), PyBool::new(py, rz).to_owned().into_any()])?;
            PyTuple::new(py, [s("recurse")?, r.into_any(), s(tag)?])?.into_any()
        }
        evaluator::Next2::Continue(vals, _hw) if through_plant => {
            let v2 = |n: &str| vals.iter().find(|(k, _)| crate::same(k, n)).map(|(_, v)| *v).unwrap_or(f64::NAN);
            let (Some(dig_wh), Some(benef_wh), Some(water_wh), Some(refinery_rate), Some(isru_plant_rate),
                 Some(iproc), Some(plant_w), Some(isp), Some(dv_out), Some(leo_cap)) = (
                lf("dig_wh"), lf("benef_wh"), lf("water_wh"), lf("refinery_rate"), lf("isru_plant_rate"),
                lf("isru_process_wh_per_kg"), lf("plant_w_per_kg"), lf("isp_s_val"), lf("dv_out_m_s"),
                lf("leo_cap")) else { return back("m3a") };
            let (Some(rtg), Some(is_electric)) = (lb("power_is_rtg"), lb("is_electric")) else { return back("m3a") };
            let (Some(mhk), Some(mine_rate), Some(floor), Some(rtg_max)) = (
                num(&ex("mining_hardware_kg")?), num(&ex("mine_rate_kg_per_day")?),
                num(&ex("station_keeping_floor_yr")?), num(&ex("rtg_max_power_w")?)) else { return back("not_exact") };
            let (Some(raw_ex), Some(refit_rtg), Some(flown)) = (
                bx(&ex("model_raw_excavation_power")?), bx(&ex("refit_rtg_ceiling")?),
                bx(&ex("size_ep_on_flown_load")?)) else { return back("not_exact") };
            let Some(g0v) = fx(&get(&run, "g0")?) else { return back("not_exact") };
            let (Some(rtol), Some(rep_over), Some(liquid), Some(rho)) = (
                fx(&get(&s1, "launch_capacity_rtol")?), bx(&get(&s1, "repair_settled_overshoot")?),
                bx(&get(&s1, "model_launch_liquid_volume")?), fx(&get(&s1, "density_kg_per_L")?))
                else { return back("not_exact") };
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
                repair_depth: a.repair_depth, max_repairs: a.max_repairs, damped: a.damped_steps + ran.damped_here as i64,
                resize_load: a.resize_load,
            };
            match evaluator::settle2b(&x3) {
                evaluator::Next2::Refuse => PyTuple::new(py, [s("refuse")?, s(tag)?])?.into_any(),
                evaluator::Next2::HandBack(why) => back(why)?,
                evaluator::Next2::Recurse((cap, d, dm, _rl, rz)) => {
                    let capo = match cap { Some(x) => x.into_pyobject(py)?.into_any(), None => py.None().into_bound(py) };
                    let r = PyTuple::new(py, [capo, d.into_pyobject(py)?.into_any(), dm.into_pyobject(py)?.into_any(),
                                              py.None().into_bound(py), PyBool::new(py, rz).to_owned().into_any()])?;
                    PyTuple::new(py, [s("recurse")?, r.into_any(), s(tag)?])?.into_any()
                }
                evaluator::Next2::Continue(vals3, _) if through_shape => {
                    let v3 = |n: &str| vals3.iter().find(|(k, _)| crate::same(k, n)).map(|(_, v)| *v).unwrap_or(f64::NAN);
                    let g = |n: &str| get(&s1, n);
                    let (Some(bulk_value), Some(max_dur), Some(synodic), Some(life_yr), Some(max_trips),
                         Some(spf)) = (
                        fx(&g("bulk_value_per_kg")?), fx(&g("max_mission_duration_yr")?),
                        fx(&g("synodic_yr")?), fx(&g("life_yr")?), fx(&g("max_trips_raw")?),
                        fx(&g("surplus_price_fraction")?)) else { return back("not_exact") };
                    let (Some(cargo_vol), Some(windows), Some(svc_life), Some(cal_cad), Some(trip_lim),
                         Some(has_markets), Some(sell), Some(rel)) = (
                        bx(&g("model_cargo_volume")?), bx(&g("model_launch_windows")?),
                        bx(&g("model_rig_service_life")?), bx(&g("model_rig_calendar_cadence")?),
                        bx(&g("model_rig_trip_limit")?), bx(&g("has_markets")?),
                        bx(&g("sell_surplus_at_discount")?), bx(&g("model_reliability")?))
                        else { return back("not_exact") };
                    let market_mode: String = g("market_mode")?.extract()?;
                    let dens: Vec<(String, f64)> = g("phase_density")?.extract()?;
                    let phases5: Vec<(String, f64, f64, f64, String)> = g("phases")?.extract()?;
                    let relt: (f64, f64, f64, f64, f64) = g("reliability")?.extract()?;
                    let mix = if beneficiate && has_phases {
                        match native.as_ref() {
                            Some(nv) => sizing::full_mix(nv, m_payload, feed_kg),
                            None => return back("cargo"),
                        }
                    } else {
                        Some(None)
                    };
                    let (Some(dv_out2), Some(is_el)) = (lf("dv_out_m_s"), lb("is_electric")) else { return back("m3a") };
                    let mut x4 = evaluator::Shape {
                        m_payload, feed_kg, beneficiate, has_phases, mix,
                        bulk_value_per_kg: bulk_value, bulk_density_kg_per_l: df("bulk_density_kg_per_L"),
                        usable_return_m3: df("usable_return_m3"), return_volume_m3: df("return_volume_m3"),
                        model_cargo_volume: cargo_vol, phase_density: &dens,
                        mining_yr: v3("mining_yr"), window_wait_yr: a.window_wait_yr,
                        dv_out_m_s: dv_out2, dv_ret_m_s: li.dv_ret_m_s, is_electric: is_el,
                        ep_thrust_yr: v3("ep_thrust_yr"), max_mission_duration_yr: max_dur,
                        model_launch_windows: windows, synodic_yr: synodic,
                        model_rig_service_life: svc_life, life_yr, max_trips_raw: max_trips,
                        model_rig_calendar_cadence: cal_cad, model_rig_trip_limit: trip_lim,
                        market_mode: &market_mode, has_markets, sell_surplus_at_discount: sell,
                        surplus_price_fraction: spf, phases: &phases5, model_reliability: rel,
                        reliability: relt, repair_depth: a.repair_depth, max_repairs: a.max_repairs,
                        damped: a.damped_steps + ran.damped_here as i64, resize_load: a.resize_load,
                    };
                    match evaluator::shape(&mut x4) {
                        evaluator::Next3::Refuse => PyTuple::new(py, [s("refuse")?, s(tag)?])?.into_any(),
                        evaluator::Next3::HandBack(why) => back(why)?,
                        evaluator::Next3::Recurse((cap, d, dm, _rl, rz)) => {
                            let capo = match cap { Some(x) => x.into_pyobject(py)?.into_any(), None => py.None().into_bound(py) };
                            let r = PyTuple::new(py, [capo, d.into_pyobject(py)?.into_any(), dm.into_pyobject(py)?.into_any(),
                                                      py.None().into_bound(py), PyBool::new(py, rz).to_owned().into_any()])?;
                            PyTuple::new(py, [s("recurse")?, r.into_any(), s(tag)?])?.into_any()
                        }
                        evaluator::Next3::Continue(sh) => {
                            let d = PyDict::new(py);
                            for (k, v) in &sh.f {
                                #[cfg(feature = "planted_sec_m3d")]
                                let v = &(if *k == "mission_duration_yr" { f64::from_bits(v.to_bits() ^ 1) } else { *v });
                                d.set_item(*k, *v)?;
                            }
                            for (k, v) in &sh.b { d.set_item(*k, *v)?; }
                            let mixd = PyDict::new(py);
                            for (k, v) in &sh.payload_mix { mixd.set_item(k, *v)?; }
                            d.set_item("payload_mix", mixd)?;
                            d.set_item("dominant_phase", sh.dominant_phase.clone())?;
                            d.set_item("market_mode", sh.market_mode.clone())?;
                            let terms = pyo3::types::PyList::empty(py);
                            for (a1, b1, c1, k1) in &sh.sale_terms {
                                terms.append(PyTuple::new(py, [a1.into_pyobject(py)?.into_any(), b1.into_pyobject(py)?.into_any(),
                                                               c1.into_pyobject(py)?.into_any(), k1.into_pyobject(py)?.into_any()])?)?;
                            }
                            d.set_item("sale_terms", terms)?;
                            match sh.rig_trips {
                                None => {
                                    d.set_item("rig_trips", py.None())?;
                                    d.set_item("trips_per_ship", 0i64)?;
                                    d.set_item("rig_calendar_cap", 0i64)?;
                                    d.set_item("rig_trip_cap", py.None())?;
                                }
                                Some((t, c2, cap2)) => {
                                    d.set_item("rig_trips", (t, c2, cap2))?;
                                    d.set_item("trips_per_ship", t)?;
                                    d.set_item("rig_calendar_cap", c2)?;
                                    d.set_item("rig_trip_cap", cap2)?;
                                }
                            }
                            PyTuple::new(py, [s("shaped")?, d.into_any(), s(tag)?])?.into_any()
                        }
                    }
                }
                evaluator::Next2::Continue(vals3, _) => {
                    let d = PyDict::new(py);
                    for (k, v) in vals3 {
                        #[cfg(feature = "planted_sec_m3c2b")]
                        let v = if k == "m_launch" { f64::from_bits(v.to_bits() ^ 1) } else { v };
                        d.set_item(k, v)?;
                    }
                    PyTuple::new(py, [s("settled2b")?, d.into_any(), s(tag)?])?.into_any()
                }
            }
        }
        evaluator::Next2::Continue(vals, hw) => {
            let d = PyDict::new(py);
            for (k, v) in vals {
                #[cfg(feature = "planted_sec_m3c2a")]
                let v = if k == "m_tps" { f64::from_bits(v.to_bits() ^ 1) } else { v };
                d.set_item(k, v)?;
            }
            let hwo = match hw { Some(v) => v.into_pyobject(py)?.into_any(), None => py.None().into_bound(py) };
            PyTuple::new(py, [s("settled2")?, d.into_any(), hwo, s(tag)?])?.into_any()
        }
    })
}

/// M3f's replay entry: one candidate's key, natively, from the handles to
/// the key, every repair recursing natively (`frame::eval_frame`).  Answers
/// ("key", {...}, frames), ("none", frames) or ("handback", why, frames).
#[pyfunction]
#[allow(clippy::too_many_arguments)]
#[pyo3(signature = (run, body, combo, cand, extra, s1, s2, cap, depth, damped, relax, resize, trace=false))]
fn m3f_key<'py>(
    py: Python<'py>, run: Bound<'py, PyDict>, body: Bound<'py, PyDict>, combo: Bound<'py, PyDict>,
    cand: Bound<'py, PyDict>, extra: Bound<'py, PyDict>, s1: Bound<'py, PyDict>, s2: Bound<'py, PyDict>,
    cap: Option<f64>, depth: i64, damped: i64, relax: Option<bool>, resize: bool, trace: bool,
) -> PyResult<Bound<'py, PyAny>> {
    let h = frame::M3fHandle::from_dicts(&frame::Handles { run, body, combo, extra, s1, s2 })?;
    h.answer(py, &cand, frame::Args { cap, depth, damped, relax, resize, layout: 0, may_finish: true }, trace)
}

/// M3e's replay entry: from Python's locals at the cost prologue's first line
/// to the candidate key, natively.  `pro_kw` is `mission_cost_prologue`'s
/// keywords (its two rated-array factors are replaced by the ones computed
/// here); `d` holds the rest.  Answers ("key", {...}), ("refuse",) or
/// ("handback", why).
#[pyfunction]
fn m3e_programme<'py>(py: Python<'py>, pro_kw: Bound<'py, PyDict>, d: Bound<'py, PyDict>) -> PyResult<Bound<'py, PyAny>> {
    use pyo3::exceptions::PyTypeError;
    let s = |v: &str| -> PyResult<Bound<'py, PyAny>> { Ok(v.into_pyobject(py)?.into_any()) };
    let back = |why: &str| -> PyResult<Bound<'py, PyAny>> { Ok(PyTuple::new(py, [s("handback")?, s(why)?])?.into_any()) };
    let get = |n: &str| -> PyResult<Bound<'py, PyAny>> {
        d.get_item(crate::pykey(d.py(), n))?.ok_or_else(|| PyTypeError::new_err(format!("m3e_programme: missing {n:?}")))
    };
    let fx = |v: &Bound<'py, PyAny>| v.downcast_exact::<PyFloat>().ok().map(|f| f.value());
    let bx = |v: &Bound<'py, PyAny>| v.downcast_exact::<PyBool>().ok().map(|b| b.is_true());
    let ix = |v: &Bound<'py, PyAny>| -> Option<i64> {
        let n: i64 = v.downcast_exact::<PyInt>().ok()?.extract().ok()?;
        if n.abs() < (1i64 << 53) { Some(n) } else { None }
    };
    macro_rules! f { ($n:expr) => { match fx(&get($n)?) { Some(v) => v, None => return back("not_exact") } } }
    macro_rules! b { ($n:expr) => { match bx(&get($n)?) { Some(v) => v, None => return back("not_exact") } } }
    macro_rules! i { ($n:expr) => { match ix(&get($n)?) { Some(v) => v, None => return back("not_exact") } } }
    // the rated-array cost factors (calc 8173-8177)
    let (mut plant_rated, mut ep_rated) = (1.0f64, 1.0f64);
    let ep_w = f!("ep_w_per_kg");
    if b!("model_rated_array_cost") && ep_w > 0.0 {
        ep_rated = f!("base_w_per_kg") / ep_w;
        let src: String = get("power_source")?.extract()?;
        if src == "solar" {
            plant_rated = ep_rated * f!("array_oversize_factor");
        }
    }
    let Some(mut cin) = cost_in(&pro_kw)? else { return back("prologue_inputs") };
    cin.plant_rated_per_w = plant_rated;
    cin.ep_rated_per_w = ep_rated;
    let Some(out) = cost::prologue(&cin) else { return back("prologue") };
    let pro = ladder::Pro::from_out(&out);
    let bk = get("body_kg")?;
    let x = ladder::ProgIn {
        dials: helpers::ProgrammeDials {
            nre_amortization_missions: i!("nre_amortization_missions"),
            model_programme_calendar: b!("model_programme_calendar"),
            optimise_programme_scale: b!("optimise_programme_scale"),
            max_fleet_ships: i!("max_fleet_ships"),
            programme_search_steps: i!("programme_search_steps"),
            single_mission: b!("single_mission"),
        },
        model_body_resource_budget: b!("model_body_resource_budget"),
        body_kg: if bk.is_none() { None } else { match fx(&bk) { Some(v) => Some(v), None => return back("not_exact") } },
        feed_kg: f!("feed_kg"), isru_feed_kg: f!("isru_feed_kg"), resize_load: b!("resize_load"),
        capacity_applies: b!("capacity_applies"), saturation_applies: b!("saturation_applies"),
        gross_base: f!("gross_base"), m_payload: f!("m_payload"),
        sale_terms: get("sale_terms")?.extract()?, payload_mix: get("payload_mix")?.extract()?,
        phases: std::sync::Arc::new(get("phases")?.extract()?), beneficiate: b!("beneficiate"),
        price_engineered_hold: b!("price_engineered_hold"),
        prune_dominated_rungs: b!("prune_dominated_rungs"), on_profit: b!("on_profit"),
        mission_duration_yr: f!("mission_duration_yr"), cadence_yr: f!("cadence_yr"),
        p_launch: f!("p_launch"), p_cruise: f!("p_cruise"), p_first: f!("p_first"),
        rel_alpha: f!("rel_alpha"), p_mature: f!("p_mature"),
        model_reliability: b!("model_reliability"),
        model_reliability_growth: b!("model_reliability_growth"),
        model_market_wave_clock: b!("model_market_wave_clock"),
        surplus_frac: f!("surplus_frac"), bound_rel: f!("bound_rel"),
    };
    Ok(match ladder::key_native(&x, &pro, None) {
        ladder::KeyNext::Refuse => PyTuple::new(py, [s("refuse")?])?.into_any(),
        ladder::KeyNext::HandBack(why) => back(why)?,
        // M3e's replay stops at the resize; M3f recurses on it
        ladder::KeyNext::Resize(_) => back("body_resize")?,
        ladder::KeyNext::Key(total, gross, n, fl, w, priced) => {
            let k = PyDict::new(py);
            k.set_item("profit_usd", gross - total)?;
            k.set_item("gross_value_usd", gross)?;
            k.set_item("total_cost_usd", total)?;
            k.set_item("best_n", n)?;
            k.set_item("best_f", fl)?;
            k.set_item("best_w", w)?;
            k.set_item("priced_count", priced)?;
            k.set_item("plant_rated_per_w", plant_rated)?;
            k.set_item("ep_rated_per_w", ep_rated)?;
            PyTuple::new(py, [s("key")?, k.into_any()])?.into_any()
        }
    })
}

/// M3e: calc.py's programme helpers, ported (`helpers.rs`).  Each returns
/// None where the port refuses (Python would raise, or the input is outside
/// what was ported); `verify_helpers.py` holds them to calc's.
#[pyfunction]
fn helper_learning_curve(n_units: i64, rate: f64) -> Option<f64> {
    helpers::learning_curve_factor(n_units, rate)
}

#[pyfunction]
fn helper_calendar(missions_per_ship: i64, cadence_yr: f64, wacc: f64) -> Option<(f64, f64)> {
    helpers::calendar_multipliers(missions_per_ship, cadence_yr, wacc)
}

#[pyfunction]
fn helper_mining_reliability(n: i64, p_first: f64, alpha: f64, p_mature: f64, fleet: i64) -> Option<f64> {
    helpers::mining_success_probability(n, p_first, alpha, p_mature, fleet)
}

#[pyfunction]
fn helper_fleet_search_ladder(f_min: i64, f_max: i64, steps: i64) -> Option<Vec<i64>> {
    helpers::fleet_search_ladder(f_min, f_max, steps)
}

#[pyfunction]
fn helper_fleet_refinement(f_best: i64, ladder: Vec<i64>, f_min: i64, f_max: i64) -> Option<Vec<i64>> {
    helpers::fleet_refinement(f_best, &ladder, f_min, f_max)
}

#[pyfunction]
#[allow(clippy::too_many_arguments)]
fn helper_programme_options(
    trips: Option<i64>, nre_amortization_missions: i64, model_programme_calendar: bool,
    optimise_programme_scale: bool, max_fleet_ships: i64, programme_search_steps: i64,
    single_mission: bool,
) -> Option<Vec<(i64, i64, i64)>> {
    helpers::programme_options(trips, &helpers::ProgrammeDials {
        nre_amortization_missions, model_programme_calendar, optimise_programme_scale,
        max_fleet_ships, programme_search_steps, single_mission,
    })
}

#[pyfunction]
#[allow(clippy::too_many_arguments)]
fn helper_rung_gross_ceiling(
    gross_base: f64, m_payload: f64, sale_terms: Vec<(f64, f64, f64, String)>,
    payload_mix: Vec<(String, f64)>, phases: Vec<(String, f64)>, reshape: bool, bound_rel: f64,
) -> Option<f64> {
    helpers::rung_gross_ceiling(gross_base, m_payload, &sale_terms, &payload_mix, &phases, reshape, bound_rel)
}

#[pymodule]
fn es_core(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_class::<Solver>()?;
    m.add_class::<sizing::SizingLoop>()?;
    m.add_class::<ladder::ProgrammeLadder>()?;
    m.add_function(wrap_pyfunction!(log_many, m)?)?;
    m.add_function(wrap_pyfunction!(csv_out::write_csv, m)?)?;
    m.add_function(wrap_pyfunction!(csv_out::float_reprs, m)?)?;
    m.add_function(wrap_pyfunction!(records::records_columns, m)?)?;
    m.add_function(wrap_pyfunction!(exp_many, m)?)?;
    m.add_function(wrap_pyfunction!(planted_defect, m)?)?;
    m.add_function(wrap_pyfunction!(mission_cost_prologue, m)?)?;
    m.add_function(wrap_pyfunction!(m3a_loop_inputs, m)?)?;
    m.add_function(wrap_pyfunction!(m3b_after_loop, m)?)?;
    m.add_function(wrap_pyfunction!(m3c1_settle, m)?)?;
    m.add_function(wrap_pyfunction!(m3c2a_settle, m)?)?;
    m.add_function(wrap_pyfunction!(m3e_programme, m)?)?;
    m.add_function(wrap_pyfunction!(m3f_key, m)?)?;
    m.add_class::<frame::M3fHandle>()?;
    m.add_class::<prefilter::Prefilter>()?;
    m.add_class::<combo_loop::LoopGrid>()?;
    m.add_class::<dv::DvOptions>()?;
    // the kinds of `m3f_key`'s check 8 events; calc refuses a build without them
    m.add("M3F_EVENTS", ("solve", "ladder"))?;
    // calc's `_LOAD_RESIZE_TRIES`, which the native body-budget resize repeats
    m.add("LOAD_RESIZE_TRIES", frame::LOAD_RESIZE_TRIES)?;
    m.add_function(wrap_pyfunction!(helper_learning_curve, m)?)?;
    m.add_function(wrap_pyfunction!(helper_calendar, m)?)?;
    m.add_function(wrap_pyfunction!(helper_mining_reliability, m)?)?;
    m.add_function(wrap_pyfunction!(helper_fleet_search_ladder, m)?)?;
    m.add_function(wrap_pyfunction!(helper_fleet_refinement, m)?)?;
    m.add_function(wrap_pyfunction!(helper_programme_options, m)?)?;
    m.add_function(wrap_pyfunction!(helper_rung_gross_ceiling, m)?)?;
    Ok(())
}
