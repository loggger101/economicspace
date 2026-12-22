//! L2 of COMBO_LOOP.md: `evaluate_asteroid`'s loop over (vehicle x
//! propellant x Delta-v option x ISRU x power source) in one call per body.
//!
//! The order, the caches and every comparison are the Python loop's (calc
//! 1.49.8).  Whatever Rust cannot answer exactly is asked of Python through
//! the callbacks, each of which runs exactly what the Python loop runs for
//! that combo (`_closes_stage2`, `_bound_key`, `evaluate_combo`, stage 1),
//! so a handback costs what it costs now, counts what it counts now and
//! raises what it raises now.

use pyo3::prelude::*;
use pyo3::types::{PyBool, PyDict, PyFloat, PyList, PyTuple};

use crate::evaluator::Cand;
use crate::frame::{self, M3fHandle, ComboPrep};
use crate::prefilter::{Prefilter, Sc};
use crate::{py_div, py_exp, py_max};

/// `_combo_close_terms`' answer: `None` (nothing closes) or the four
/// coefficients.
type Terms = Option<(bool, f64, f64, f64)>;

/// Stage 1's config reads, fixed for the run.
struct Stage1 {
    g0: f64,
    model_tank_mass: bool,
    model_propellant_boiloff: bool,
    station_keeping_floor_yr: f64,
    /// `max(0.0, float(config.return_structure_frac_of_payload))`
    f: f64,
    /// `float(config.return_vehicle_dry_kg)`
    d0: f64,
    /// `float(config.mining_hardware_kg)`
    hw: f64,
}

/// One propellant's constants, as the loop reads them off its dict.
struct Prop {
    /// the pre-filter's four (isp, dv_penalty, t, boiloff_pct): `None` when
    /// the propellant has none (pruned), `Some(None)` when they are not
    /// exact floats (stage 1 asks Python)
    pf: Option<Option<[f64; 4]>>,
    /// the sizing constants: `None` when absent (stage 2 skipped),
    /// `Some(None)` when not exact (stage 2 asks Python)
    sc: Option<Option<Sc>>,
}

/// The run's combo grid, parsed once per run (`_native_loop_grid`).
#[pyclass(frozen, module = "es_core")]
pub(crate) struct LoopGrid {
    /// per combo, in the run's order: (propellant index, LEO capacity, ok);
    /// the capacity is `None` when it is not an exact float (then every
    /// test that reads it asks Python)
    combos: Vec<(usize, Option<f64>, bool)>,
    props: Vec<Prop>,
    s1: Stage1,
    /// per combo, what its handles add to a body's (None: Python builds them)
    preps: Vec<Option<ComboPrep>>,
}

fn fx(v: &Bound<'_, PyAny>) -> Option<f64> {
    v.downcast_exact::<PyFloat>().ok().map(|f| f.value())
}

fn fo(v: &Bound<'_, PyAny>) -> Option<Option<f64>> {
    if v.is_none() { Some(None) } else { fx(v).map(Some) }
}

/// Python's tuple comparison of two two-float keys, `a <= b`.
fn tup_le(a: (f64, f64), b: (f64, f64)) -> bool {
    if a.0 != b.0 {
        return a.0 <= b.0;
    }
    if a.1 != b.1 {
        return a.1 <= b.1;
    }
    true
}

/// `a > b` for the same keys.
fn tup_gt(a: (f64, f64), b: (f64, f64)) -> bool {
    if a.0 != b.0 {
        return a.0 > b.0;
    }
    if a.1 != b.1 {
        return a.1 > b.1;
    }
    false
}

impl LoopGrid {
    /// `_combo_close_terms(pf, dv_out, dv_ret, tps, isru, window_wait_yr,
    /// config)`, the same operations in the same order; `Err(())` where
    /// Python would answer otherwise than a float could (the exponential
    /// overflowing, which returns `False` there).
    #[allow(clippy::too_many_arguments)]
    fn close_terms(&self, pf: [f64; 4], dv_out_m_s: f64, dv_ret_m_s: f64, tps_frac: f64,
                   isru: bool, window_wait_yr: f64) -> Result<Terms, ()> {
        let c = &self.s1;
        let [isp, dv_penalty, t0, boiloff_pct] = pf;
        let t = if c.model_tank_mass { t0 } else { 0.0 };
        let dv_out = dv_out_m_s * dv_penalty;
        let dv_ret = dv_ret_m_s * dv_penalty;
        if !(dv_out.is_finite() && dv_ret.is_finite()) {
            return Ok(None);
        }
        if dv_out < 0.0 || dv_ret < 0.0 {
            return Ok(None);
        }
        let ve = isp * c.g0;
        let (Some(a), Some(b)) = (py_div(dv_out, ve), py_div(dv_ret, ve)) else { return Err(()) };
        let Some(r_out) = py_exp(a) else { return Err(()) };
        let Some(mut r_ret) = py_exp(b) else { return Err(()) };
        if c.model_propellant_boiloff && boiloff_pct > 0.0 && !isru {
            let outbound_yr = py_max(0.5, 0.000_23 * dv_out);
            let hold_yr = outbound_yr + c.station_keeping_floor_yr + window_wait_yr;
            let Some(e) = py_exp(boiloff_pct / 100.0 * hold_yr * 365.25) else { return Err(()) };
            r_ret = 1.0 + (r_ret - 1.0) * e;
        }
        if !(r_out.is_finite() && r_ret.is_finite()) {
            return Ok(None);
        }
        if t * (r_ret - 1.0) >= 1.0 || t * (r_out - 1.0) >= 1.0 {
            return Ok(None);
        }
        let (Some(k), Some(k_out)) = (py_div(1.0, 1.0 - t * (r_ret - 1.0)), py_div(1.0, 1.0 - t * (r_out - 1.0)))
            else { return Err(()) };
        let s = 1.0 + tps_frac;
        let (f, d0, hw) = (c.f, c.d0, c.hw);
        if isru {
            return Ok(Some((true, (hw + k * s * d0) * k_out * r_out, 0.0, 0.0)));
        }
        let denom = k * s * r_ret * (1.0 + f) - 1.0;
        if denom <= 0.0 {
            return Ok(None);
        }
        Ok(Some((false, k_out * r_out, hw, k * s * d0 * r_ret)))
    }
}

/// `_closes_with(leo, terms)`; `None` where Python would raise.
fn closes_with(leo: f64, terms: (bool, f64, f64, f64)) -> Option<bool> {
    let (isru_form, a, b, c) = terms;
    if isru_form {
        return Some(a <= leo);
    }
    Some(py_div(leo, a)? - b - c > 0.0)
}

#[pymethods]
impl LoopGrid {
    /// calc 1.49.15: it takes calc's `_m3f_combo_static` per combo.  calc
    /// refuses a build without it.
    #[classattr]
    const TAKES_STATICS: bool = true;

    /// calc 1.49.16: the winner's key carries `_link` (`frame::linked_dict`).
    #[classattr]
    const LINKS_WINNER: bool = true;

    /// calc 1.50.0: `_link` ends with `_ep_layout`, which is searched.
    #[classattr]
    const SEARCHES_LAYOUT: bool = true;

    /// calc 1.49.17: `run` takes the body's handle derived from the run's
    /// (`M3fHandle.with_body`).
    #[classattr]
    const TAKES_BODY: bool = true;

    /// Whether the dicts still hold the very objects this grid was built from:
    /// `props`: (propellant, pre-filter constants, sizing constants);
    /// `vehicles`: (vehicle, its constants); the names they are stored under.
    #[staticmethod]
    fn current(props: Bound<'_, PyList>, vehicles: Bound<'_, PyList>, pf_key: Bound<'_, PyAny>,
               sizing_key: Bound<'_, PyAny>, vehicle_key: Bound<'_, PyAny>) -> PyResult<bool> {
        // `d.get(key) is want`, where None is also "absent"
        let holds = |d: &Bound<'_, PyAny>, key: &Bound<'_, PyAny>, want: &Bound<'_, PyAny>| -> PyResult<bool> {
            Ok(match d.downcast::<PyDict>()?.get_item(key)? {
                Some(v) => v.is(want),
                None => want.is_none(),
            })
        };
        for it in props.iter() {
            let t = it.downcast_into_exact::<PyTuple>()?;
            let d = t.get_item(0)?;
            if !holds(&d, &pf_key, &t.get_item(1)?)? || !holds(&d, &sizing_key, &t.get_item(2)?)? {
                return Ok(false);
            }
        }
        for it in vehicles.iter() {
            let t = it.downcast_into_exact::<PyTuple>()?;
            if !holds(&t.get_item(0)?, &vehicle_key, &t.get_item(1)?)? {
                return Ok(false);
            }
        }
        Ok(true)
    }

    /// `combos`: (propellant index, LEO capacity, ok) per combo in the run's
    /// order; `props`: (pre-filter constants or None, sizing constants or
    /// None) per propellant; `stage1`: (g0, model_tank_mass,
    /// model_propellant_boiloff, station_keeping_floor_yr, f, d0, hw);
    /// `statics`: calc's `_m3f_combo_static` per combo.
    #[new]
    fn new(combos: Bound<'_, PyList>, props: Bound<'_, PyList>, stage1: Bound<'_, PyTuple>,
           statics: Bound<'_, PyList>) -> PyResult<Self> {
        use pyo3::exceptions::PyTypeError;
        let bad = || PyTypeError::new_err("LoopGrid: malformed input");
        let mut cv = Vec::with_capacity(combos.len());
        for it in combos.iter() {
            let t = it.downcast_exact::<PyTuple>().map_err(|_| bad())?;
            let pi: usize = t.get_item(0)?.extract()?;
            let leo = fx(&t.get_item(1)?);
            let ok = t.get_item(2)?.downcast_exact::<PyBool>().map_err(|_| bad())?.is_true();
            cv.push((pi, leo, ok));
        }
        let mut pv = Vec::with_capacity(props.len());
        for it in props.iter() {
            let t = it.downcast_exact::<PyTuple>().map_err(|_| bad())?;
            let pf_o = t.get_item(0)?;
            let pf = if pf_o.is_none() {
                None
            } else {
                Some((|| {
                    let p = pf_o.downcast_exact::<PyTuple>().ok()?;
                    if p.len() != 4 { return None; }
                    Some([fx(&p.get_item(0).ok()?)?, fx(&p.get_item(1).ok()?)?,
                          fx(&p.get_item(2).ok()?)?, fx(&p.get_item(3).ok()?)?])
                })())
            };
            let sc_o = t.get_item(1)?;
            let sc = if sc_o.is_none() {
                None
            } else {
                Some((|| {
                    let p = sc_o.downcast_exact::<PyTuple>().ok()?;
                    if p.len() != 6 { return None; }
                    Some((fx(&p.get_item(0).ok()?)?, fo(&p.get_item(1).ok()?)?, fo(&p.get_item(2).ok()?)?,
                          fx(&p.get_item(3).ok()?)?, fx(&p.get_item(4).ok()?)?, fx(&p.get_item(5).ok()?)?))
                })())
            };
            pv.push(Prop { pf, sc });
        }
        if cv.iter().any(|c| c.0 >= pv.len()) {
            return Err(bad());
        }
        if stage1.len() != 7 {
            return Err(bad());
        }
        let g = |i: usize| -> PyResult<f64> { fx(&stage1.get_item(i)?).ok_or_else(bad) };
        let b = |i: usize| -> PyResult<bool> {
            Ok(stage1.get_item(i)?.downcast_exact::<PyBool>().map_err(|_| bad())?.is_true())
        };
        let s1 = Stage1 {
            g0: g(0)?, model_tank_mass: b(1)?, model_propellant_boiloff: b(2)?,
            station_keeping_floor_yr: g(3)?, f: g(4)?, d0: g(5)?, hw: g(6)?,
        };
        if statics.len() != cv.len() {
            return Err(bad());
        }
        let mut preps = Vec::with_capacity(cv.len());
        for it in statics.iter() {
            let t = it.downcast_exact::<PyTuple>().map_err(|_| bad())?;
            let d = |i: usize| -> PyResult<Bound<'_, PyDict>> { t.get_item(i)?.downcast_into_exact::<PyDict>().map_err(|_| bad()) };
            preps.push(ComboPrep::read(&d(0)?, &d(1)?, &d(2)?)?);
        }
        Ok(LoopGrid { combos: cv, props: pv, s1, preps })
    }

    /// One body's loop.  `isru_modes`: per propellant, the ISRU modes the
    /// loop flies; `dvs`: `dv_resolved`'s (index, dv_out, dv_ret, tps, aero,
    /// apsis, capture) per option; `power_rtg`: per power source, whether
    /// it is "rtg"; `ops`, `solar`, `structure`: stage 2's body reads.
    /// Callbacks: `handle(ci, isru)` -> M3fHandle; `stage1(ci, di, isru)`
    /// -> bool (Python's stage 1, run only where Rust cannot answer it);
    /// `stage2(ci, di, isru)` -> bool; `bound(ci, di, isru)` -> key;
    /// `combo(ci, di, isru, pm)` -> (result, key) or None.
    ///
    /// Returns (best_key, best, won, counts): `best` the winning result as
    /// `evaluate_combo` returns it, `won` (ci, di, isru, pm) or None, and
    /// counts (stage 2 in Rust, bounds in Rust, candidates searched in Rust,
    /// searches in Rust) for calc's banner.
    #[allow(clippy::too_many_arguments)]
    #[pyo3(signature = (isru_modes, dvs, power_rtg, bound_on, window_wait_yr, prefilter2, ops, solar,
                        structure, handle, stage1, stage2, bound, combo, isru_ratios, body_base))]
    fn run<'py>(
        &self, py: Python<'py>, isru_modes: Vec<Vec<bool>>, dvs: Bound<'py, PyList>, power_rtg: Vec<bool>,
        bound_on: bool, window_wait_yr: Bound<'py, PyAny>, prefilter2: Bound<'py, PyAny>,
        ops: Bound<'py, PyAny>, solar: Bound<'py, PyAny>, structure: Bound<'py, PyAny>,
        handle: Bound<'py, PyAny>, stage1: Bound<'py, PyAny>, stage2: Bound<'py, PyAny>,
        bound: Bound<'py, PyAny>, combo: Bound<'py, PyAny>, isru_ratios: Vec<Option<f64>>,
        body_base: Option<Bound<'py, M3fHandle>>,
    ) -> PyResult<Bound<'py, PyAny>> {
        use pyo3::exceptions::PyTypeError;
        if isru_modes.len() != self.props.len() || isru_ratios.len() != self.props.len() {
            return Err(PyTypeError::new_err("LoopGrid.run: isru_modes per propellant"));
        }
        // the Delta-v options: (dv_out, dv_ret, tps, aero, capture), each
        // None where a value is not exact (that option asks Python)
        let mut dv: Vec<Option<(f64, f64, f64, bool, f64)>> = Vec::with_capacity(dvs.len());
        for it in dvs.iter() {
            let t = it.downcast_exact::<PyTuple>().map_err(|_| PyTypeError::new_err("LoopGrid.run: dvs"))?;
            if t.len() != 7 {
                return Err(PyTypeError::new_err("LoopGrid.run: dvs"));
            }
            dv.push((|| {
                Some((fx(&t.get_item(1).ok()?)?, fx(&t.get_item(2).ok()?)?, fx(&t.get_item(3).ok()?)?,
                      t.get_item(4).ok()?.downcast_exact::<PyBool>().ok()?.is_true(), fx(&t.get_item(6).ok()?)?))
            })());
        }
        let wait = fx(&window_wait_yr);
        let pf2 = prefilter2.downcast_exact::<Prefilter>().ok().map(|p| p.get());
        let ops_n: Option<[f64; 12]> = (|| {
            let t = ops.downcast_exact::<PyTuple>().ok()?;
            if t.len() != 12 { return None; }
            let mut o = [0.0f64; 12];
            for (i, s) in o.iter_mut().enumerate() {
                *s = fx(&t.get_item(i).ok()?)?;
            }
            Some(o)
        })();
        let (solar_n, structure_n) = (fx(&solar), fx(&structure));

        let n_dv = dv.len();
        // the plant: a body's first Delta-v option is never flown (the last
        // ties the first on an airless destination, so skipping it is unfailable)
        let first_dv = if cfg!(feature = "planted_loop_skip") { 1 } else { 0 };
        // `close_terms_cache`, keyed (propellant, Delta-v option, ISRU)
        let mut terms_cache: Vec<Option<Terms>> = vec![None; self.props.len() * n_dv * 2];
        // the handles, per (combo, ISRU), as `_m3f_handle` caches them
        // calc 1.49.15: Python builds the first that parses, and every other is
        // derived from it and the combo's prep (`M3fHandle::derive`)
        enum Held<'py> { Py(Bound<'py, PyAny>), Rs(M3fHandle) }
        impl Held<'_> {
            fn get(&self) -> Option<&M3fHandle> {
                match self {
                    Held::Py(h) => h.downcast_exact::<M3fHandle>().ok().map(|x| x.get()),
                    Held::Rs(h) => Some(h),
                }
            }
        }
        let mut handles: Vec<Option<Held<'py>>> = (0..self.combos.len() * 2).map(|_| None).collect();
        let mut base: Option<usize> = None;
        // calc 1.49.17: the body's handle derived from the run's, on no combo
        // of its own: every combo's is derived from it.  None: Python builds one
        let body_base = body_base.as_ref().map(|h| h.get());
        macro_rules! hold {
            ($ci:expr, $isru:expr) => {{
                let (ci, isru) = ($ci, $isru);
                let slot = ci * 2 + isru as usize;
                if handles[slot].is_none() {
                    let ratio = if isru { isru_ratios[self.combos[ci].0] } else { None };
                    let derived = match (body_base.or_else(|| base.and_then(|b| handles[b].as_ref()).and_then(|h| h.get())), &self.preps[ci]) {
                        (Some(b), Some(prep)) if !isru || ratio.is_some() => b.derive(prep, ratio),
                        _ => None,
                    };
                    let held = match derived {
                        Some(h) => Held::Rs(h),
                        None => Held::Py(handle.call1((ci, isru))?),
                    };
                    if base.is_none() && held.get().map_or(false, |h| h.is_parsed()) {
                        base = Some(slot);
                    }
                    handles[slot] = Some(held);
                }
                handles[slot].as_ref().unwrap().get()
            }};
        }
        let mut best_key = (f64::NEG_INFINITY, f64::NEG_INFINITY);
        let mut best: Option<Bound<'py, PyAny>> = None;
        let mut won: Option<(usize, usize, bool, usize)> = None;
        let mut counts = [0u64; 4];

        // calc 1.49.12: pass 1 collects every slot that reaches the power
        // sources, with its bound, in loop order; nothing is searched yet.
        struct Slot { ci: usize, di: usize, isru: bool, pm: usize, rtg: bool, b: Option<(f64, f64)> }
        let mut slots: Vec<Slot> = Vec::new();
        for (ci, &(pi, leo, leo_ok)) in self.combos.iter().enumerate() {
            let prop = &self.props[pi];
            let modes = &isru_modes[pi];
            for di in first_dv..n_dv {
                for &isru in modes {
                    let Some(pf) = prop.pf else { continue };
                    if !leo_ok {
                        continue;
                    }
                    let native1 = match (pf, dv[di], wait, leo) {
                        (Some(pf), Some(d), Some(w), Some(leo)) => {
                            let slot = (pi * n_dv + di) * 2 + isru as usize;
                            let terms = match terms_cache[slot] {
                                Some(t) => Ok(t),
                                None => match self.close_terms(pf, d.0, d.1, d.2, isru, w) {
                                    Ok(t) => {
                                        terms_cache[slot] = Some(t);
                                        Ok(t)
                                    }
                                    Err(()) => Err(()),
                                },
                            };
                            match terms {
                                Ok(None) => Some(false),
                                Ok(Some(t)) => closes_with(leo, t),
                                Err(()) => None,
                            }
                        }
                        _ => None,
                    };
                    let pass1 = match native1 {
                        Some(v) => v,
                        None => stage1.call1((ci, di, isru))?.is_truthy()?,
                    };
                    if !pass1 {
                        continue;
                    }
                    if let Some(sc) = prop.sc {
                        let native2 = match (sc, pf2, &ops_n, dv[di], wait, leo, solar_n, structure_n) {
                            (Some(sc), Some(pf2), Some(o), Some(d), Some(w), Some(leo), Some(sw), Some(sf)) => {
                                pf2.closes_native(leo, sc, o, sw, sf, w, d.0, d.1, d.2, isru)
                            }
                            _ => None,
                        };
                        let pass2 = match native2 {
                            Some(v) => {
                                counts[0] += 1;
                                v
                            }
                            None => stage2.call1((ci, di, isru))?.is_truthy()?,
                        };
                        if !pass2 {
                            continue;
                        }
                    }
                    for (pm, &rtg) in power_rtg.iter().enumerate() {
                        // calc 1.49.14: the bound is each power source's own
                        let mut bkey: Option<(f64, f64)> = None;
                        if bound_on {
                            let native = match (hold!(ci, isru), dv[di]) {
                                (Some(hh), Some(d)) => hh.bound_native(&Cand {
                                    dv_out_m_s: d.0, dv_ret_m_s: d.1, aero: Some(d.3), tps_frac: Some(d.2),
                                    isru, power_rtg: rtg, target_ratio: 1.0, beneficiate: None,
                                    dv_capture_m_s: d.4, relax: false, layout: 0,
                                }),
                                _ => None,
                            };
                            bkey = Some(match native {
                                Some(k) => {
                                    counts[1] += 1;
                                    k
                                }
                                None => bound.call1((ci, di, isru, pm))?.extract::<(f64, f64)>()?,
                            });
                        }
                        slots.push(Slot { ci, di, isru, pm, rtg, b: bkey });
                    }
                }
            }
        }
        // the seed: the slot with the highest bound, the first of equals,
        // searched first so its key also prunes slots BEFORE its place
        // (calc's `evaluate_asteroid` says why the winner cannot move)
        let mut seed: Option<usize> = None;
        if bound_on {
            for (k, s) in slots.iter().enumerate() {
                if let Some(b) = s.b {
                    if seed.map_or(true, |q| tup_gt(b, slots[q].b.unwrap())) {
                        seed = Some(k);
                    }
                }
            }
        }
        // one slot's search: the native search where it answers, else Python's
        macro_rules! search_slot {
            ($s:expr) => {{
                let s = $s;
                let h = hold!(s.ci, s.isru);
                let mut answered: Option<(Option<Bound<'py, PyAny>>, (f64, f64))> = None;
                if let (Some(hh), Some(d), Some(on_profit)) = (h, dv[s.di], h.and_then(|x| x.on_profit())) {
                    let (ans, n) = hh.search_native(py, Cand {
                        dv_out_m_s: d.0, dv_ret_m_s: d.1, aero: Some(d.3), tps_frac: Some(d.2),
                        isru: s.isru, power_rtg: s.rtg, target_ratio: 1.0, beneficiate: None,
                        dv_capture_m_s: d.4, relax: false, layout: 0,
                    })?;
                    if let Ok(k) = ans {
                        counts[2] += n;
                        counts[3] += 1;
                        answered = Some(match k {
                            None => (None, (f64::NEG_INFINITY, f64::NEG_INFINITY)),
                            Some(k) => {
                                let key = frame::selection_key(&Some(k), on_profit);
                                (Some(frame::linked_dict(py, &k)?.into_any()), key)
                            }
                        });
                    }
                }
                match answered {
                    Some(a) => a,
                    None => {
                        let r = combo.call1((s.ci, s.di, s.isru, s.pm))?;
                        if r.is_none() {
                            (None, (f64::NEG_INFINITY, f64::NEG_INFINITY))
                        } else {
                            let t = r.downcast_exact::<PyTuple>()
                                .map_err(|_| PyTypeError::new_err("LoopGrid.run: combo answer"))?;
                            (Some(t.get_item(0)?), t.get_item(1)?.extract::<(f64, f64)>()?)
                        }
                    }
                }
            }};
        }
        let seeded = match seed {
            Some(k) => Some((k, search_slot!(&slots[k]))),
            None => None,
        };
        let seed_key = seeded.as_ref().map(|(_, (_, key))| *key);
        let mut seeded = seeded;
        for (k, s) in slots.iter().enumerate() {
            if bound_on {
                let b = s.b.unwrap();
                if tup_le(b, best_key) {
                    continue;
                }
                // before the seed's place, a bound strictly under its key loses to it
                if let (Some((q, _)), Some(sk)) = (&seeded, seed_key) {
                    if k < *q && tup_gt(sk, b) {
                        continue;
                    }
                }
            }
            let (result, key) = match &mut seeded {
                Some((q, a)) if *q == k => (a.0.take(), a.1),
                _ => search_slot!(s),
            };
            let Some(result) = result else { continue };
            if tup_gt(key, best_key) {
                best_key = key;
                best = Some(result);
                won = Some((s.ci, s.di, s.isru, s.pm));
            }
        }
        let bk = PyTuple::new(py, [best_key.0, best_key.1])?;
        let b = match best {
            Some(b) => b,
            None => py.None().into_bound(py),
        };
        let w = match won {
            Some(w) => w.into_pyobject(py)?.into_any(),
            None => py.None().into_bound(py),
        };
        Ok(PyTuple::new(py, [bk.into_any(), b, w, counts.into_pyobject(py)?.into_any()])?.into_any())
    }
}
