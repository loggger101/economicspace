//! calc.py's programme helpers, ported line for line (M3e of RATIO_SEARCH.md).
//!
//! Each function returns what its Python twin returns, bit for bit, or None
//! where Python would raise (an overflowing `**`, a zero divisor, `round` of
//! inf) or where an input falls outside what was ported (a non-positive or
//! non-finite `**` base or exponent).  A None means "ask Python": the caller
//! calls the Python helper back, so a refusal costs time and never a number.
//!
//! CPython semantics these lean on (each one has bitten a port before):
//!   * `float ** x` is the C runtime's `pow` (`crate::cost::py_pow`), and
//!     `int ** float` converts the int first;
//!   * `sum()` over floats is Neumaier-compensated (`py_sum`); a plain `+=`
//!     loop is not;
//!   * `max(a, b)` returns `a` unless `b > a` (`py_max`);
//!   * `round(x)` rounds half to even and returns an int;
//!   * int true division of ints below 2**53 is one correctly rounded divide.
//!
//! `verify_helpers.py` holds every function here to calc's over a grid that
//! includes every argument the 2026-12 campaign reached.

use crate::cost::py_pow;
use crate::evaluator::py_sum;
use crate::sizing::py_log;
use crate::{py_div, py_max};

/// The plant (feature `planted_helper_defect`): one ulp of every learning-
/// curve factor, so the replay is proven able to see a one-ulp drift here.
#[inline(always)]
fn planted(v: f64) -> f64 {
    #[cfg(feature = "planted_helper_defect")]
    {
        return f64::from_bits(v.to_bits() ^ 1);
    }
    #[allow(unreachable_code)]
    v
}

/// Python's `round(x)` for a float, as an int; None where it raises or the
/// int would pass 2**53.
fn py_round(x: f64) -> Option<i64> {
    if !x.is_finite() {
        return None;
    }
    let r = x.round_ties_even();
    if r.abs() >= 9_007_199_254_740_992.0 {
        return None;
    }
    Some(r as i64)
}

/// Python's `math.ceil(a / b)` for ints (true division first); None where
/// Python raises.
fn ceil_div(a: i64, b: i64) -> Option<i64> {
    if b == 0 {
        return None;
    }
    let q = (a as f64) / (b as f64);
    if !q.is_finite() || q.abs() >= 9_007_199_254_740_992.0 {
        return None;
    }
    Some(q.ceil() as i64)
}

/// `learning_curve_factor(n_units, rate)`.
pub fn learning_curve_factor(n_units: i64, rate: f64) -> Option<f64> {
    let n = n_units.max(1);
    if n == 1 || rate >= 1.0 || rate <= 0.0 {
        return Some(1.0);
    }
    let b = py_log(rate)? / py_log(2.0)?;
    let mut terms = Vec::with_capacity(n as usize);
    for k in 1..=n {
        terms.push(py_pow(k as f64, b)?);
    }
    let s = py_sum(&terms);
    Some(planted(s / n as f64))
}

/// `programme_calendar_multipliers(missions_per_ship, cadence_yr, wacc)`.
pub fn calendar_multipliers(missions_per_ship: i64, cadence_yr: f64, wacc: f64) -> Option<(f64, f64)> {
    let w = missions_per_ship.max(1);
    if w == 1 || wacc <= 0.0 || cadence_yr <= 0.0 {
        return Some((1.0, 1.0));
    }
    let y = py_pow(1.0 + wacc, cadence_yr)?;
    if y <= 1.0 {
        return Some((1.0, 1.0));
    }
    let wf = w as f64;
    let cost = py_div(py_pow(y, wf)? - 1.0, (y - 1.0) * wf)?;
    let credit = py_div(1.0 - py_pow(y, -wf)?, (1.0 - py_div(1.0, y)?) * wf)?;
    Some((cost, credit))
}

/// `mining_success_probability(n_missions, p_first, alpha, p_mature, fleet_ships)`.
pub fn mining_success_probability(
    n_missions: i64, p_first: f64, alpha: f64, p_mature: f64, fleet_ships: i64,
) -> Option<f64> {
    let n = n_missions.max(1);
    let f = fleet_ships.max(1);
    let q_first = py_max(0.0, 1.0 - p_first);
    let q_floor = py_max(0.0, 1.0 - p_mature);
    let mut total = 0.0f64;
    for i in 0..n {
        let k = i / f * f + 1;
        let q = if alpha > 0.0 { q_first * py_pow(k as f64, -alpha)? } else { q_first };
        total += 1.0 - py_max(q, q_floor);
    }
    Some(total / n as f64)
}

/// `fleet_search_ladder(f_min, f_max, steps)`.
pub fn fleet_search_ladder(f_min: i64, f_max: i64, steps: i64) -> Option<Vec<i64>> {
    let f_min = f_min.max(1);
    let f_max = f_max.max(f_min);
    let steps = steps.max(2);
    if f_max - f_min + 1 <= steps {
        return Some((f_min..=f_max).collect());
    }
    let span = (f_max as f64) / (f_min as f64);
    let mut out: Vec<i64> = vec![f_min, f_max];
    for i in 0..steps {
        let e = (i as f64) / ((steps - 1) as f64);
        let v = py_round(f_min as f64 * py_pow(span, e)?)?;
        out.push(f_min.max(f_max.min(v)));
    }
    out.sort_unstable();
    out.dedup();
    Some(out)
}

/// `fleet_refinement(f_best, ladder, f_min, f_max)`.
pub fn fleet_refinement(f_best: i64, ladder: &[i64], f_min: i64, f_max: i64) -> Option<Vec<i64>> {
    let mut out: Vec<i64> = vec![f_best - 1, f_best + 1];
    let prev = ladder.iter().copied().filter(|&f| f < f_best).max();
    let nxt = ladder.iter().copied().filter(|&f| f > f_best).min();
    if let Some(p) = prev {
        out.push(py_round((p.checked_mul(f_best)? as f64).sqrt())?);
    }
    if let Some(q) = nxt {
        out.push(py_round((f_best.checked_mul(q)? as f64).sqrt())?);
    }
    out.retain(|f| f_min <= *f && *f <= f_max && !ladder.contains(f));
    out.sort_unstable();
    out.dedup();
    Some(out)
}

/// The config dials `programme_options` reads.
#[derive(Clone, Copy, Debug)]
pub struct ProgrammeDials {
    pub nre_amortization_missions: i64,
    pub model_programme_calendar: bool,
    pub optimise_programme_scale: bool,
    pub max_fleet_ships: i64,
    pub programme_search_steps: i64,
    pub single_mission: bool,
}

/// `programme_options(rig_trips, config, market_mode)`, `trips` being
/// `rig_trips[0]` (None when `rig_trips` is None).
pub fn programme_options(trips: Option<i64>, d: &ProgrammeDials) -> Option<Vec<(i64, i64, i64)>> {
    if d.single_mission {
        return Some(vec![(1, 1, 1)]);
    }
    let n_cfg = d.nre_amortization_missions.max(1);
    let Some(trips) = trips else { return Some(vec![(n_cfg, 1, n_cfg)]) };
    if !d.optimise_programme_scale {
        let f = ceil_div(n_cfg, trips)?.max(1);
        let w = if d.model_programme_calendar { trips.min(ceil_div(n_cfg, f)?) } else { n_cfg.min(trips) };
        return Some(vec![(n_cfg, f, w.max(1))]);
    }
    let f_min = ceil_div(n_cfg, trips)?.max(1);
    let f_max = f_min.max(d.max_fleet_ships);
    let ladder = fleet_search_ladder(f_min, f_max, d.programme_search_steps)?;
    if !d.model_programme_calendar {
        return Some(ladder.iter().map(|&f| (f * trips, f, trips)).collect());
    }
    let mut out = Vec::new();
    for &f in &ladder {
        for w in 1..=trips {
            if f * w >= n_cfg {
                out.push((f * w, f, w));
            }
        }
    }
    Some(out)
}

/// `_rung_gross_ceiling(gross_base, m_payload, sale_terms, payload_mix,
/// phases, reshape)`; `phases` is (name, price) in the phase table's order.
pub fn rung_gross_ceiling(
    gross_base: f64, m_payload: f64, sale_terms: &[(f64, f64, f64, String)],
    payload_mix: &[(String, f64)], phases: &[(String, f64)], reshape: bool, bound_rel: f64,
) -> Option<f64> {
    let mut pos = 0.0f64;
    let mut spread = 0.0f64;
    if reshape {
        let mut price: Vec<(&str, f64)> = Vec::new();
        for (name, p) in phases {
            if !price.iter().any(|(n, _)| n == name) {
                price.push((name.as_str(), *p));
            }
            if p.abs() > spread {
                spread = p.abs();
            }
        }
        spread *= m_payload;
        if price.len() == phases.len() {
            for (name, kg) in payload_mix {
                let p = price.iter().find(|(n, _)| n == name).map(|(_, v)| *v).unwrap_or(0.0);
                if p > 0.0 {
                    pos += kg * p;
                }
            }
        } else {
            // `max(p for ...)` raises on an empty table; first maximum on ties
            let mut it = phases.iter().map(|(_, p)| *p);
            let mut top = it.next()?;
            for p in it {
                top = py_max(top, p);
            }
            pos = m_payload * py_max(0.0, top);
        }
    } else {
        for (kg, p, _mkt, _key) in sale_terms {
            if *p > 0.0 {
                pos += kg * p;
            }
            spread += kg * p.abs();
        }
    }
    let top = if gross_base > pos { gross_base } else { pos };
    Some(top + bound_rel * (top.abs() + spread))
}

