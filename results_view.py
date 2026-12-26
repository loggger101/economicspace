# -*- coding: utf-8 -*-
"""The dashboard's Results page: a results file ranked, charted and drilled into.

`ui.py` draws it for the run on disk.  On its own it opens any results file, a
full run's archive included, compressed or not:

    py -m streamlit run results_view.py -- PATH.csv.gz [CATALOG.csv]

It is given its paths and imports nothing of the pipeline, so it reads a file
wherever the file is, whatever release wrote it.  A column the file lacks reads
as absent.
"""

from __future__ import annotations

import json
import os
import sys
from typing import Any, Dict, Iterable, Optional, Tuple

import pandas as pd
import streamlit as st

NA = "n/a"

# The radius the model flies to Mars at, spacemission's `A_MARS_AU`.  Typed
# because this page runs without it; tests/test_results_view.py holds the two
# together.
A_MARS_AU = 1.523_679


@st.cache_data(show_spinner="Loading profitability catalog …")
def load_results(path: str, token: float) -> pd.DataFrame:
    """Read the profitability catalog and add the ranking column.

    `cost_revenue_ratio` is computed here rather than read, because Stage 4 does
    not write it. spacemission's CLAUDE.md is emphatic that this, and not
    `profit_usd`, is the ranking to use: revenue sits orders of magnitude below cost in most
    configurations, so profit is approximately -cost and ranking by it
    degenerates into a Δv table wearing a profit label.
    """
    # `designation` as text from the start: a capped run whose sample is all
    # numbered bodies would otherwise infer an int column, and one blank would
    # make it float ("69260.0"), which joins nothing in `orbit_elements`.
    df = pd.read_csv(path, low_memory=False, dtype={"designation": str})
    if {"gross_value_usd", "total_cost_usd"} <= set(df.columns):
        gross = pd.to_numeric(df["gross_value_usd"], errors="coerce")
        cost = pd.to_numeric(df["total_cost_usd"], errors="coerce")
        df["cost_revenue_ratio"] = (cost / gross).where(gross > 0)
    else:
        df["cost_revenue_ratio"] = float("nan")
    return df


@st.cache_data(show_spinner=False)
def _taxonomy_counts(path: str, mtime: float) -> Dict[str, int]:
    """`spectral_type_source` value counts from the catalog, for the provenance panel.

    Reads ONE column of a file that runs to gigabytes, which is what makes this
    cheap enough to do on every page render. `mtime` is a cache-key argument as
    in `_read_name_column`.
    """
    try:
        col = pd.read_csv(path, usecols=["spectral_type_source"], low_memory=False)
    except Exception:
        return {}
    return (col["spectral_type_source"].fillna("unknown").astype(str)
            .value_counts().to_dict())


# `spectral_type_source` labels that rest on a PUBLISHED class.  Everything
# else the catalog writes -- `albedo`, `albedo_assumed`, `orbit` (new in data
# contract 1.4.0: an untyped body from the Trojans out is typed D),
# `gaia_placeholder` (1.13.0: a four-class model's reading of a Gaia DR4
# spectrum, cross-validated at 76.5%, pending DR4's own taxonomy) and
# `unknown` -- is an INFERENCE, and counting any of them as measured is what this panel did
# with `albedo_assumed` until master v1.36.0: it reported ~95% of the taxonomy
# measured when ~11% is.
_TAXONOMY_MEASURED = ("source", "tholen")


def render_provenance(catalog: str) -> None:
    """How much of this catalog's taxonomy was MEASURED rather than inferred.

    Most of it is inferred, on every full catalog: a spectrum exists for about
    one body in nine, and the rest take a class from albedo or from orbit.
    That is a property of the population, not a fault, so the panel reports it
    rather than raising an alarm.  The alarm this used to carry, for a source
    that failed soft and inflated the catalog with guesses, is the catalog
    builder's to raise now: an AsteroidCatalog release that lost a source is
    refused before it is published, and Stage 1 installs nothing else.
    """
    if not os.path.exists(catalog):
        return
    counts = _taxonomy_counts(catalog, os.path.getmtime(catalog))
    if not counts:
        return

    total = sum(counts.values()) or 1
    measured = sum(counts.get(k, 0) for k in _TAXONOMY_MEASURED) / total

    with st.expander(f"Catalog provenance: {measured:.0%} of taxonomy "
                     f"measured, {1 - measured:.0%} inferred"):
        st.dataframe(
            pd.DataFrame(sorted(counts.items(), key=lambda kv: -kv[1]),
                         columns=["spectral_type_source", "asteroids"]),
            use_container_width=True, hide_index=True,
        )
        st.caption(
            "`source` and `tholen` rest on a spectrum. `albedo` and "
            "`albedo_assumed` infer a class from brightness, `orbit` types a "
            "body from the Trojans outward as D, `gaia_placeholder` is a "
            "placeholder model's reading of a Gaia DR4 spectrum (counted as "
            "inferred until DR4 publishes its own classes), and `unknown` is "
            "neither. "
            "Filter on `spectral_type_source` before treating a class as a "
            "measurement."
        )


HEADLINE_COLUMNS = [
    "designation", "name", "spectral_type", "cost_revenue_ratio",
    "concentration_ratio", "beneficiation", "vehicle", "propellant",
    "delivery_arch", "aerocapture_return", "isru_return", "rendezvous_apsis",
    "max_payload_kg", "gross_value_usd", "total_cost_usd", "profit_usd",
    "mission_duration_yr", "dv_out_m_s", "dv_ret_m_s", "diameter_km",
    "semi_major_axis_au", "is_neo", "viable",
    # Present only in a catalog built by Stage 1 v1.2.0 or later, and dropped
    # silently by `_render_table` when they are not. Listed here rather than
    # left to the "119 more available" expander because how well an orbit is
    # known is a property of the RANKING, not a detail of one row: the top of
    # this table is 3.1x enriched in bodies whose orbits are provisional.
    "orbit_condition_code", "observation_arc_days", "n_observations",
]


def render_results(df: pd.DataFrame, catalog: str) -> None:
    """The four headline metrics, then the table, charts and drilldown.

    ⚠️  `cost_revenue_ratio` is computed HERE, by `load_results`; it is not a
    column the pipeline writes. The objective Stage 4 actually ranks on is
    `total_cost_usd / gross_value_usd`, and a harness that went looking for a
    column by this name is entry 7 in the table of
    harness bugs in spacemission's `verify.py`.
    """
    ranked = df.dropna(subset=["cost_revenue_ratio"]).sort_values("cost_revenue_ratio")
    n_viable = int(df["viable"].sum()) if "viable" in df.columns else None

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Asteroids evaluated", f"{len(df):,}")
    c2.metric("Viable missions", NA if n_viable is None else f"{n_viable:,}")
    if not ranked.empty:
        best = ranked.iloc[0]
        c3.metric("Best cost / revenue", f"{best['cost_revenue_ratio']:,.2f}×",
                  help="Lower is better. 1.0 is breakeven.")
        c4.metric("Best target",
                  _body_name(best),
                  help=f"{best.get('spectral_type', '?')}-type, "
                       f"{best.get('vehicle', '?')} / {best.get('propellant', '?')}")

    if n_viable == 0:
        st.info(
            "**Zero viable missions is the correct answer**, not a regression. "
            "A default run produces zero, and so does every other combination "
            "currently in the model. Rank by cost/revenue to see how close the "
            "best target gets.",
            icon="ℹ️",
        )

    tab_table, tab_charts, tab_drill = st.tabs(
        ["📊 Ranked table", "📈 Charts", "🔎 One asteroid"])
    with tab_table:
        _render_table(ranked)
    with tab_charts:
        _render_charts(ranked)
    with tab_drill:
        _render_drilldown(ranked, catalog)


def _search_mask(view: pd.DataFrame, needle: str) -> pd.Series:
    """Case-insensitive substring match over designation and name.

    regex=False throughout: designations carry regex metacharacters, so
    "(1) Ceres" against a regex engine is either a wrong match or a raise. The
    mask is built on `view.index` so a missing column cannot misalign it.
    """
    mask = pd.Series(False, index=view.index)
    for col in ("designation", "name"):
        if col in view.columns:
            mask |= (view[col].astype(str).str.lower()
                     .str.contains(needle, regex=False, na=False))
    return mask


def _render_table(ranked: pd.DataFrame) -> None:
    """The ranked results table, with the spectral-type, search and top-N filters.

    Ranked ascending by cost/revenue rather than by `profit_usd`, and the
    caption says why: revenue sits far below cost in most configurations, so a
    profit ranking is a Delta-v table in disguise. The row search passes
    `regex=False`, the same trap the pipeline's own lookup helpers hit, because
    designations carry regex metacharacters.
    """
    st.caption(
        "Ranked by **cost / revenue**, ascending: lower is better, 1.0 is "
        "breakeven. Not by `profit_usd`, because revenue is far below cost in "
        "most configurations, so a profit ranking is a Δv table in disguise."
    )

    f1, f2, f3 = st.columns([2, 2, 1])
    types = (sorted(ranked["spectral_type"].dropna().astype(str).unique())
             if "spectral_type" in ranked.columns else [])
    picked = f1.multiselect("Spectral type", types, default=[])
    search = f2.text_input("Search designation / name", "",
                           placeholder="e.g. Bennu, 7753, Wilson")
    top_n = int(f3.number_input("Show top", min_value=5, max_value=5_000,
                                value=50, step=25))

    view = ranked
    if picked:
        view = view[view["spectral_type"].astype(str).isin(picked)]
    if search.strip():
        view = view[_search_mask(view, search.strip().lower())]

    headline = [c for c in HEADLINE_COLUMNS if c in view.columns]
    extra = [c for c in view.columns if c not in headline]
    with st.expander(f"Columns  ({len(headline)} shown, {len(extra)} more available)"):
        chosen = st.multiselect("Displayed columns", headline + extra,
                                default=headline)
    cols = chosen or headline

    st.dataframe(
        view[cols].head(top_n), use_container_width=True, hide_index=True,
        column_config={
            "cost_revenue_ratio": st.column_config.NumberColumn(
                "cost/rev", format="%.2f×",
                help="total_cost_usd / gross_value_usd. Lower is better."),
            "gross_value_usd": st.column_config.NumberColumn("gross $", format="$%.3g"),
            "total_cost_usd": st.column_config.NumberColumn("cost $", format="$%.3g"),
            "profit_usd": st.column_config.NumberColumn("profit $", format="$%.3g"),
            "max_payload_kg": st.column_config.NumberColumn("payload kg", format="%.0f"),
            "concentration_ratio": st.column_config.NumberColumn("conc", format="%.1f×"),
        },
    )
    st.caption(f"{len(view):,} rows match, showing {min(top_n, len(view)):,}.")
    st.download_button(
        "⬇️  Download filtered rows as CSV",
        view[cols].to_csv(index=False).encode("utf-8"),
        file_name="profitability_filtered.csv", mime="text/csv",
    )


def _render_charts(ranked: pd.DataFrame) -> None:
    """Altair charts over the ranked rows: the distribution and the trade-offs.

    Altair ships with Streamlit, so this adds no requirement. The row slider is
    clamped rather than trusted: a slider whose min exceeds its max, or whose
    value sits below its min, raises outright, and with fewer than 50 rows there
    is nothing to choose anyway.
    """
    if ranked.empty:
        st.info("Nothing to chart.")
        return

    import altair as alt          # ships with streamlit; no new requirement

    # A slider whose min exceeds its max, or whose value sits below its min,
    # raises. With fewer than 50 rows there is nothing to choose anyway.
    total = len(ranked)
    if total > 50:
        n = st.slider("Chart the best N targets", 50, min(5_000, total),
                      min(500, total), step=50)
    else:
        n = total
    view = ranked.head(n)

    st.markdown("##### Cost/revenue against outbound Δv")
    st.caption(
        "Accessibility and value are only loosely coupled: the ranking responds "
        "to composition too, which is the whole reason Δv is per-asteroid. A "
        "vertical stripe here means Δv has collapsed to one value and "
        "`use_per_asteroid_dv` is off."
    )
    if {"dv_out_m_s", "cost_revenue_ratio"} <= set(view.columns):
        st.altair_chart(
            alt.Chart(view).mark_circle(size=45, opacity=0.55).encode(
                x=alt.X("dv_out_m_s:Q", title="Δv outbound (m/s)",
                        scale=alt.Scale(zero=False)),
                y=alt.Y("cost_revenue_ratio:Q",
                        title="cost / revenue (lower better)",
                        scale=alt.Scale(type="log")),
                color=alt.Color("spectral_type:N", title="type"),
                tooltip=[c for c in ("designation", "name", "spectral_type",
                                     "cost_revenue_ratio", "vehicle",
                                     "propellant", "max_payload_kg")
                         if c in view.columns],
            ).interactive().properties(height=380),
            use_container_width=True,
        )

    left, right = st.columns(2)

    with left:
        st.markdown("##### Best cost/revenue by spectral type")
        if "spectral_type" in view.columns:
            by_type = (
                view.groupby(view["spectral_type"].astype(str))
                .agg(best=("cost_revenue_ratio", "min"),
                     count=("cost_revenue_ratio", "size"))
                .reset_index().rename(columns={"spectral_type": "type"})
            )
            # A DOT plot, not bars, and the reason is a bug this chart shipped
            # with: a bar is drawn from an implicit zero baseline, log(0) is
            # -inf, so `mark_bar` on a log scale renders an axis, a legend, five
            # labels and NO BARS. The spread here runs from ~18x to ~1e5, which
            # is exactly the range that needs a log axis, so the mark is what
            # gives way. Size carries the population behind each best, which a
            # bar could not show at all.
            st.altair_chart(
                alt.Chart(by_type).mark_circle(opacity=0.85).encode(
                    x=alt.X("best:Q", title="best cost/revenue (lower better)",
                            scale=alt.Scale(type="log")),
                    y=alt.Y("type:N", sort="x", title=None),
                    size=alt.Size("count:Q", title="targets"),
                    tooltip=["type", "best", "count"],
                ).properties(height=340),
                use_container_width=True,
            )
            st.caption(
                "One dot per spectral type at its best target. The dot is "
                "sized by how many targets of that type the run evaluated, so "
                "a large dot far right is a well-sampled type that simply does "
                "not pay, and a small dot on the left is one good body rather "
                "than a good class."
            )

    with right:
        st.markdown("##### What the architecture search chose")
        st.caption("If every row picks the same option, the search is costing "
                   "runtime and buying nothing.")
        picks = [
            {"axis": axis, "choice": str(choice), "n": int(count)}
            for col, axis in (("vehicle", "Vehicle"),
                              ("propellant", "Propellant"),
                              ("aerocapture_return", "Aerocapture"),
                              ("isru_return", "ISRU"),
                              ("rendezvous_apsis", "Rendezvous apsis"))
            if col in view.columns
            for choice, count in view[col].astype(str).value_counts().items()
        ]
        if picks:
            st.altair_chart(
                alt.Chart(pd.DataFrame(picks)).mark_bar().encode(
                    x=alt.X("n:Q", stack="normalize", title="share of targets"),
                    y=alt.Y("axis:N", title=None),
                    color=alt.Color("choice:N", title="choice"),
                    tooltip=["axis", "choice", "n"],
                ).properties(height=340),
                use_container_width=True,
            )


_COST_LEDGER = [
    ("launch_cost_usd", "Launch"),
    ("outbound_prop_cost_usd", "Outbound propellant"),
    ("return_prop_cost_usd", "Return propellant"),
    ("hardware_cost_usd", "Spacecraft hardware"),
    ("mining_rig_cost_usd", "Mining rig (amortised)"),
    ("capsule_cost_usd", "Return capsule"),
    ("power_system_cost_usd", "Power system"),
    ("ep_system_cost_usd", "Electric propulsion stage"),
    ("heat_shield_cost_usd", "Heat shield"),
    ("recovery_cost_usd", "Recovery"),
    ("ops_cost_usd", "Operations"),
    ("liability_cost_usd", "Liability"),
    ("licensing_cost_usd", "Licensing"),
    ("launch_insurance_cost_usd", "Launch insurance"),
    ("nre_cost_usd", "NRE"),
    ("autonomy_nre_cost_usd", "Autonomy NRE"),
    ("contingency_cost_usd", "Contingency"),
    ("rig_terminal_value_usd", "Rig terminal value (credit)"),
]

_MASS_CASCADE = [
    ("m_launch_kg", "Launch mass"),
    ("m_outbound_prop_kg", "Outbound propellant"),
    ("m_at_asteroid_kg", "Mass at asteroid"),
    ("hardware_total_kg", "Hardware total"),
    ("power_system_kg", "Power system"),
    ("ep_system_kg", "Electric propulsion system"),
    ("m_return_prop_kg", "Return propellant"),
    ("m_dry_return_kg", "Return vehicle dry"),
    ("tps_mass_kg", "Thermal protection"),
    ("max_payload_kg", "Payload delivered"),
]

_MODEL_TERMS = [
    # v1.21.0 keeps these three apart on purpose: the first is a PRICE
    # multiplier and moves only under `market_model = "elasticity"`, the second
    # is the share of the load that cleared a quantity ceiling under
    # `capacity_cap`, and the third is the payload capacity that earned
    # nothing. One column meaning two things by mode is the ambiguity the
    # model's own comments warn about.
    ("saturation_multiplier", "Market saturation multiplier (price)"),
    ("market_clearing_fraction", "Market clearing fraction (quantity)"),
    ("unsold_payload_kg", "Payload that earned nothing (kg)"),
    ("surplus_payload_kg", "Payload sold past a ceiling, at a discount (kg)"),
    ("p_success", "Overall mission reliability"),
    ("p_mining", "Mining reliability (programme mean)"),
    ("learning_curve_factor", "Learning curve factor"),
    ("boiloff_factor", "Cryogenic boil-off factor"),
    ("wacc_multiplier", "WACC multiplier (weighted)"),
    ("missions_sharing_rig", "Missions sharing the rig"),
    ("synodic_period_yr", "Synodic period (yr)"),
    ("launch_window_wait_yr", "Launch-window wait (yr)"),
    ("water_liberated_kg", "Water liberated (kg)"),
    ("ep_power_w", "EP power (W)"),
    ("processing_power_w", "Processing power (W)"),
]


def _cell(row: pd.Series, key: str, default: Any = None) -> Any:
    """One value off a result row, with NaN normalised to `default`.

    Both halves matter: a column absent from an older catalog and a column
    present but null must read the same way, or the drilldown renders `nan` for
    a field the run simply never computed.
    """
    value = row.get(key, default)
    return default if pd.isna(value) else value


def _body_name(row: pd.Series) -> str:
    """What to call this body: its name, or its designation, as most have no name."""
    return str(_cell(row, "name") or _cell(row, "designation") or NA)


def _numeric_table(row: pd.Series, fields: Iterable[Tuple[str, str]],
                   columns: Tuple[str, str], fmt: str) -> None:
    """Two-column table of labelled numbers pulled off one result row."""
    data = [(label, float(_cell(row, key, 0.0)))
            for key, label in fields if key in row.index]
    st.dataframe(
        pd.DataFrame(data, columns=list(columns)),
        use_container_width=True, hide_index=True,
        column_config={columns[1]: st.column_config.NumberColumn(format=fmt)},
    )


# The elements a picture of an orbit needs. Stage 4 carries only
# `semi_major_axis_au` through to the profitability catalog, so the rest are
# read back out of the Stage 1 catalog on demand.
_ELEMENT_COLUMNS = ["designation", "semi_major_axis_au", "eccentricity",
                    "inclination_deg", "longitude_asc_node_deg",
                    "arg_perihelion_deg"]

# HOW WELL THE ORBIT ABOVE IS KNOWN, which catalog v1.2.0 added and which no
# catalog built before it carries. Optional for exactly that reason: a catalog
# CSV written by an older Stage 1 has none of these columns, and naming a
# missing column in `usecols` is a ValueError rather than a NaN.
#
# It earns a panel of its own because of what the starred-repos audit found:
# the top 30 of this ranking runs 43.3% at condition code 5 or worse against
# 13.9% of the population, a 3.1x enrichment at p = 8.3e-05, and the effect
# disappears further down the ranking. Selecting the extreme of a ranking
# derived from noisy elements preferentially selects the bodies whose fit
# errors flatter them, so a rank-1 result with U = 7 is a different kind of
# claim from a rank-1 result with U = 0.
_ORBIT_QUALITY_COLUMNS = ["orbit_condition_code", "observation_arc_days",
                          "n_observations"]


@st.cache_resource(show_spinner=False)
def orbital_module():
    """`orbital.py` beside this file, or None if it cannot be imported.

    Imported rather than restated, because that file already carries an
    `elements_to_state` adapted from skyfield with the attribution recorded in
    CITATIONS.md. A second copy of the same rotation
    would be one more thing to keep in step, and the ATTRIBUTION would be on
    the copy nobody reads. It sat in `research/starred-repos/` until that
    audit became its own repository, and is found by name, with this
    file's directory on `sys.path`.
    """
    try:
        import orbital                               # noqa: PLC0415
        return orbital
    except Exception:
        return None


@st.cache_data(show_spinner="Reading orbital elements ...")
def orbit_elements(path: str, mtime: float,
                   designations: Tuple[str, ...]) -> pd.DataFrame:
    """The elements for the given bodies, out of the Stage 1 catalog.

    Six columns of the catalog CSV take seconds to read, so it is filtered to the
    bodies actually on screen and cached on the file's mtime. `mtime` is a
    cache key and is not read in the body, as in `_read_name_column`.
    """
    try:
        # The header first, because `usecols` raises on a column the file does
        # not have, and the orbit-quality trio only exists in a catalog built
        # by Stage 1 v1.2.0 or later.
        available = set(pd.read_csv(path, nrows=0).columns)
        wanted_cols = [c for c in _ELEMENT_COLUMNS + _ORBIT_QUALITY_COLUMNS
                       if c in available]
        if not set(_ELEMENT_COLUMNS) <= available:
            return pd.DataFrame(columns=_ELEMENT_COLUMNS)
        df = pd.read_csv(path, usecols=wanted_cols, low_memory=False,
                         dtype={"designation": str})
    except Exception:
        return pd.DataFrame(columns=_ELEMENT_COLUMNS)
    wanted = df["designation"].isin(set(designations))
    return df.loc[wanted].drop_duplicates("designation").reset_index(drop=True)


def _ellipse(orbital, a_au: float, e: float, i_deg: float,
             raan_deg: float, argp_deg: float, label: str) -> pd.DataFrame:
    """One closed orbit as 361 ecliptic points, in AU.

    `elements_to_state` is called with `a` in AU rather than km: the shape of
    the conic is `p / (1 + e cos nu)` and scales with `a`, so the position comes
    back in whatever unit went in. Only the VELOCITY it also returns would care
    about mu, and nothing here reads it.
    """
    import numpy as np                              # noqa: PLC0415
    nu = np.linspace(0.0, 2.0 * np.pi, 361)
    r, _v = orbital.elements_to_state(
        a_au, e, np.radians(i_deg), np.radians(raan_deg),
        np.radians(argp_deg), nu)
    return pd.DataFrame({"x": r[0], "y": r[1], "z": r[2],
                         "body": label, "step": range(len(nu))})


def _orbit_kind(body: str, target: str) -> str:
    """Which of the two roles a drawn orbit plays: target, or reference.

    Drives a dash pattern rather than only a colour, so which line is the
    subject survives a colour-blind reader, a light theme and a greyscale
    screenshot. Colour alone had Mars and the asteroid within one hue of each
    other at a two-pixel stroke.
    """
    return "target" if body == target else "reference"


def _render_orbit_quality(e_row: pd.Series) -> None:
    """How well this body's orbit is actually known, when the catalog says.

    Delta-v comes from a, e and i; the whole economic ranking comes from
    Delta-v. So a cost/revenue ratio quoted to six figures against a 32-day
    observation arc is a different claim from the same figure against a
    70-year one, and until Stage 1 v1.2.0 the catalog carried nothing that
    could tell the two apart.

    Says so plainly when the columns are absent rather than rendering nothing,
    because "this catalog cannot answer that" is the answer, and a silent gap
    reads as a clean bill of health.
    """
    if "orbit_condition_code" not in e_row.index:
        st.caption(
            "This catalog carries no orbit-quality columns, so how well the "
            "elements above are known is unknown. Stage 1 v1.2.0 added "
            "`orbit_condition_code`, `observation_arc_days` and "
            "`n_observations`; a catalog built before it, like the one on "
            "disk here, predates them."
        )
        return

    def _number(key):
        """One orbit-quality field as a float, or None if it is not one.

        Stage 1 coerces all three to numeric, so a non-numeric MPC code arrives
        as NaN and `pd.isna` is enough. Read defensively anyway: no catalog on
        this machine has these columns yet, so this branch has never run
        against real data, and a drilldown that raises is a worse answer than
        one that says it does not know.
        """
        value = e_row.get(key)
        try:
            return None if pd.isna(value) else float(value)
        except (TypeError, ValueError):
            return None

    code = _number("orbit_condition_code")
    arc = _number("observation_arc_days")
    obs = _number("n_observations")

    cols = st.columns(3)
    cols[0].metric("Orbit condition code U",
                   NA if code is None else str(int(code)),
                   help="MPC orbit uncertainty, 0 = well determined, "
                        "9 = barely constrained.")
    cols[1].metric("Observation arc",
                   NA if arc is None else f"{arc:,.0f} days")
    cols[2].metric("Observations", NA if obs is None else f"{obs:,.0f}")
    known = None if code is None else int(code)

    if known is not None and known >= 5:
        st.warning(
            f"**U = {known}: this orbit is provisional.** Delta-v comes from "
            "a, e and i, and the ranking comes from Delta-v, so a body this "
            "poorly determined can be flattered by its own fit errors. "
            "The starred-repos audit measured the top 30 of this ranking at "
            "43.3% U >= 5 against 13.9% of the population, and the enrichment "
            "vanishes further down, which is the signature of a winner's "
            "curse rather than a bad catalog.",
            icon="⚠️",
        )


def _render_orbit(row: pd.Series, catalog: str) -> None:
    """Where this body actually is, drawn from its own elements.

    The one thing the tables cannot show: two targets with the same Delta-v can
    be a nearly circular body just outside Earth's orbit and a steeply inclined
    one crossing it, and which of those you are looking at is the whole story
    of the mission. Technique from typpo/spacekit (MIT), which solves Kepler
    per body to draw a million at once; here it is one body at a time, so numpy
    and Altair are enough and no WebGL is needed.

    Earth and Mars are drawn as CIRCLES because that is what the model assumes:
    `A_MARS_AU` is a semi-major axis used as a circular orbit radius in
    `_asteroid_to_mars_dv_km_s`, and the Earth legs work in canonical units
    where Earth's orbit is the unit circle. A truer ellipse for either would
    make the picture disagree with the numbers beside it.
    """
    orbital = orbital_module()
    if orbital is None:
        return

    designation = str(_cell(row, "designation", "") or "")
    if not designation:
        return

    if not os.path.exists(catalog):
        st.caption("The orbit diagram needs the Stage 1 catalog, which is not "
                   "on disk. Everything above comes from the Stage 4 output.")
        return

    elements = orbit_elements(catalog, os.path.getmtime(catalog), (designation,))
    if elements.empty:
        st.caption(f"`{designation}` is not in the Stage 1 catalog on disk, so "
                   "there are no elements to draw. That happens when the "
                   "profitability catalog came from a different run.")
        return

    import altair as alt                             # noqa: PLC0415
    e_row = elements.iloc[0]
    a_au = float(e_row["semi_major_axis_au"])
    ecc = float(e_row["eccentricity"])
    inc = float(e_row["inclination_deg"])

    orbits = pd.concat([
        _ellipse(orbital, 1.0, 0.0, 0.0, 0.0, 0.0, "Earth"),
        _ellipse(orbital, A_MARS_AU, 0.0, 0.0, 0.0, 0.0, "Mars"),
        _ellipse(orbital, a_au, ecc, inc,
                 float(e_row["longitude_asc_node_deg"]),
                 float(e_row["arg_perihelion_deg"]), designation),
    ], ignore_index=True)
    orbits["kind"] = [_orbit_kind(b, designation) for b in orbits["body"]]

    # Perihelion is nu = 0 and aphelion nu = pi, which are steps 0 and 180 of
    # the 361 sampled above. Marking the one the search CHOSE is the point:
    # `rendezvous_apsis` is a decision the model makes per body AND per
    # destination, and as a word in a table it is invisible.
    target = orbits[orbits["body"] == designation].reset_index(drop=True)
    apsis = str(_cell(row, "rendezvous_apsis", "") or "").lower()
    marks = pd.DataFrame([
        {"x": target.loc[0, "x"], "y": target.loc[0, "y"],
         "z": target.loc[0, "z"], "point": "perihelion"},
        {"x": target.loc[180, "x"], "y": target.loc[180, "y"],
         "z": target.loc[180, "z"], "point": "aphelion"},
    ])
    # A STRING rather than the boolean this started as: the legend renders the
    # encoded values verbatim, so a boolean column labelled the two apsides
    # "true" and "false" under a heading of "rendezvous", which is a caption
    # nobody can read without the source.
    marks["role"] = [("met here" if p == apsis else "other apsis")
                     for p in marks["point"]]

    span = float(max(orbits[["x", "y"]].abs().to_numpy().max(),
                     A_MARS_AU)) * 1.1
    domain = [-span, span]

    def _plane(horiz: str, vert: str, title: str):
        """One projection of the three orbits, with the sun and the apsides."""
        line = alt.Chart(orbits).mark_line(strokeWidth=2).encode(
            x=alt.X(f"{horiz}:Q", title=f"{horiz.upper()} (AU)",
                    scale=alt.Scale(domain=domain, nice=False)),
            y=alt.Y(f"{vert}:Q", title=f"{vert.upper()} (AU)",
                    scale=alt.Scale(domain=domain, nice=False)),
            order="step:Q",
            color=alt.Color("body:N", title=None,
                            sort=["Earth", "Mars", designation],
                            scale=alt.Scale(
                                domain=["Earth", "Mars", designation],
                                range=["#4c78a8", "#9d6b53", "#e45756"])),
            strokeDash=alt.StrokeDash(
                "kind:N", legend=None,
                scale=alt.Scale(domain=["reference", "target"],
                                range=[[4, 3], [1, 0]])),
            tooltip=["body:N"],
        )
        sun = alt.Chart(pd.DataFrame([{"x": 0.0, "y": 0.0, "z": 0.0}])).mark_point(
            shape="circle", size=90, filled=True, color="#f5b301").encode(
            x=f"{horiz}:Q", y=f"{vert}:Q")
        apsides = alt.Chart(marks).mark_point(
            shape="diamond", filled=True, size=110).encode(
            x=f"{horiz}:Q", y=f"{vert}:Q",
            color=alt.Color("role:N", title="apsis",
                            scale=alt.Scale(domain=["met here", "other apsis"],
                                            range=["#f2f2f2", "#8c8c8c"])),
            tooltip=["point:N", "role:N"])
        # `resolve_scale(color="independent")` is load-bearing, not tidying.
        # Layered charts share a scale per channel by default, so the apsis
        # layer's explicit colour domain swallowed the orbit layer's:
        # "Earth", "Mars" and the designation were all off-domain, drew with no
        # colour at all, and the chart rendered as a sun and two diamonds with
        # the orbits invisible and no error anywhere.
        return (line + sun + apsides).resolve_scale(
            color="independent").properties(width=330, height=330, title=title)

    st.markdown("#### Where it is")
    left_panel, right_panel = st.columns(2)
    # Explicit equal width and height on a SHARED domain, rather than
    # use_container_width: an orbit drawn on unequal axes is a picture of a
    # different orbit, and the edge-on panel is legible at all only because it
    # shares the top-down panel's scale.
    with left_panel:
        st.altair_chart(_plane("x", "y", "Looking down on the ecliptic"))
    with right_panel:
        st.altair_chart(_plane("x", "z", "Edge on: the inclination"))

    st.caption(
        f"**a** {a_au:,.3f} AU  |  **e** {ecc:,.4f}  |  **i** {inc:,.2f} deg  "
        f"|  perihelion {a_au * (1 - ecc):,.3f} AU  |  aphelion "
        f"{a_au * (1 + ecc):,.3f} AU. A flat line in the right-hand panel is a "
        "body in the ecliptic; a tall one is the plane change the Delta-v model "
        "is charging for. The pale diamond is the apsis the architecture "
        "search chose to meet it at, which spacemission's CLAUDE.md is emphatic "
        "must stay a search and not a rule: at a = 0.6, e = 0.8 the old "
        "aphelion-if-above-1-AU rule cost 18.5 km/s outbound where perihelion "
        "needs 12.1."
    )
    _render_orbit_quality(e_row)

    st.caption(
        "Earth and Mars are circles at 1.000 and "
        f"{A_MARS_AU:,.3f} AU because that is what the Delta-v model "
        "assumes; a truer ellipse here would disagree with the numbers above. "
        "The node and the argument of perihelion are read from the Stage 1 "
        "catalog, which is the only place they survive."
    )


def _render_drilldown(ranked: pd.DataFrame, catalog: str) -> None:
    """One asteroid at a time: its mission, mass cascade, cost lines and payload.

    Capped at the top 300 rows, because the picker is a selectbox and the label
    for each entry is built eagerly; the full ranking is the table's job.
    """
    if ranked.empty:
        st.info("Nothing to drill into.")
        return

    top = ranked.head(300)
    labels = [
        f"{i + 1}.  {_body_name(row)}  "
        f"({row.get('spectral_type', '?')})  ·  {row['cost_revenue_ratio']:,.2f}×"
        for i, (_, row) in enumerate(top.iterrows())
    ]
    pick = st.selectbox("Target", range(len(labels)), format_func=lambda i: labels[i])
    row = top.iloc[pick]

    st.markdown(f"### {_body_name(row)}")

    m = st.columns(5)
    m[0].metric("cost / revenue", f"{row['cost_revenue_ratio']:,.2f}×")
    m[1].metric("Payload", f"{_cell(row, 'max_payload_kg', 0):,.0f} kg")
    m[2].metric("Gross value", f"${_cell(row, 'gross_value_usd', 0):,.0f}")
    m[3].metric("Total cost", f"${_cell(row, 'total_cost_usd', 0):,.0f}")
    m[4].metric("Duration", f"{_cell(row, 'mission_duration_yr', 0):,.1f} yr")

    left, right = st.columns(2)

    with left:
        st.markdown("#### Chosen architecture")
        st.dataframe(
            pd.DataFrame([
                ("Destination", _cell(row, "delivery_destination", NA)),
                ("Architecture", _cell(row, "delivery_arch", NA)),
                ("Vehicle", _cell(row, "vehicle", NA)),
                ("Propellant", f"{_cell(row, 'propellant', NA)}  "
                               f"(Isp {_cell(row, 'isp_s', 0):,.0f} s)"),
                ("Return mode", "aerocapture" if _cell(row, "aerocapture_return")
                                else "propulsive"),
                ("Return propellant", "ISRU (hydrolox, made on site)"
                 if _cell(row, "isru_return") else "brought from Earth"),
                ("Rendezvous apsis", _cell(row, "rendezvous_apsis", NA)),
                ("Electric propulsion", "yes" if _cell(row, "is_electric") else "no"),
                ("Beneficiation", f"{_cell(row, 'concentration_ratio', 0):,.2f}×"
                 if _cell(row, "beneficiation") else "declined"),
                ("Δv out / return", f"{_cell(row, 'dv_out_m_s', 0):,.0f} / "
                                    f"{_cell(row, 'dv_ret_m_s', 0):,.0f} m/s"),
            ], columns=["", "value"]),
            use_container_width=True, hide_index=True,
        )

        st.markdown("#### Payload mix")
        mix = str(_cell(row, "payload_mix", "") or "")
        if mix:
            rows = []
            for part in (p.strip() for p in mix.split(";")):
                if part:
                    phase, _, mass = part.rpartition(" ")
                    rows.append({"phase": phase, "mass": mass})
            st.dataframe(pd.DataFrame(rows), use_container_width=True,
                         hide_index=True)
            st.caption(
                f"Dominant phase: **{_cell(row, 'payload_dominant_phase', NA)}** "
                f"at {float(_cell(row, 'payload_dominant_frac', 0)):.1%} of the "
                "hold. The mix is a fractional knapsack over the phases actually "
                "present, not a shopping list."
            )
        else:
            st.caption("Flown as bulk material, so no beneficiation and no mix.")

        st.markdown("#### Composition")
        _numeric_table(
            row, [(k, k.replace("comp_", "").replace("_", " "))
                  for k in ("comp_metal_fraction", "comp_silicate_fraction",
                            "comp_carbon_fraction", "comp_ice_fraction",
                            "comp_pgm_enrichment")],
            ("fraction", "value"), "%.4g")
        st.caption("Composition fractions sum to less than 1.0. The "
                   "residual is valued at a bulk-silicate floor, not zero.")

    with right:
        st.markdown("#### Cost ledger")
        ledger = [(label, float(_cell(row, key, 0.0)))
                  for key, label in _COST_LEDGER if key in row.index]
        ledger_df = pd.DataFrame([lv for lv in ledger if abs(lv[1]) > 0],
                                 columns=["line", "usd"])
        total = float(_cell(row, "total_cost_usd", 0.0)) or 1.0
        ledger_df["share"] = ledger_df["usd"] / total
        st.dataframe(
            ledger_df.sort_values("usd", key=abs, ascending=False),
            use_container_width=True, hide_index=True,
            column_config={
                "usd": st.column_config.NumberColumn("USD", format="$%.4g"),
                "share": st.column_config.ProgressColumn(
                    "share of total", format="%.1f%%",
                    min_value=0.0, max_value=1.0),
            },
        )

        st.markdown("#### Mass cascade")
        _numeric_table(row, _MASS_CASCADE, ("component", "kg"), "%.1f")
        st.caption(
            "Every kilogram here should have a line in the ledger opposite. A "
            "mass that flies free is this codebase's signature bug: it is how "
            "the electric stage went unbilled until v1.10.0."
        )

        st.markdown("#### Model terms")
        _numeric_table(row, _MODEL_TERMS, ("term", "value"), "%.4g")

    st.divider()
    _render_orbit(row, catalog)

    with st.expander("Every column for this row"):
        st.dataframe(
            pd.DataFrame({"field": row.index, "value": row.astype(str).values}),
            use_container_width=True, hide_index=True, height=420,
        )


def page(results: str, catalog: str, run_record: Optional[str] = None,
         token: Optional[float] = None) -> None:
    """Show the results file at `results`, or say there is none.

    Reads the file rather than holding the last run's frame in memory, so the
    page is the same whether the run happened in this session or last week.
    `catalog` is the Stage 1 catalog, for the orbit and the provenance panel,
    which are left out without it.  `run_record` is what the dashboard writes
    beside a run.  `token` changes when the file does; its date, by default.
    """
    if not os.path.exists(results):
        st.info("No profitability catalog yet. Pick your stages in the sidebar "
                "and run the pipeline.", icon="📭")
        return

    df = load_results(results, os.path.getmtime(results) if token is None else token)
    if df.empty:
        st.warning("The profitability catalog is empty. Check the run log.")
        return

    if run_record and os.path.exists(run_record):
        with st.expander("What produced these numbers"):
            try:
                with open(run_record, encoding="utf-8") as fh:
                    manifest = json.load(fh)
            except (OSError, ValueError):
                manifest = {}
            st.write({k: manifest.get(k) for k in
                      ("written_at", "delivery_destination", "stages_run",
                       "versions")})
            changes = manifest.get("changes_from_defaults") or []
            st.markdown("**Config changed from the loaded defaults:**")
            st.code("\n".join(changes) if changes else "(none)", language="text")

    render_provenance(catalog)
    render_results(df, catalog)


def _standalone(argv) -> None:
    """The page on its own, for the file named on the command line."""
    st.set_page_config(page_title="Asteroid results", page_icon="🪐", layout="wide")
    if not argv:
        st.info("Name a results file: "
                "`streamlit run results_view.py -- PATH.csv.gz [CATALOG.csv]`")
        return
    st.title(os.path.basename(argv[0]))
    beside = os.path.join(os.path.dirname(os.path.abspath(argv[0])), "asteroid_catalog.csv")
    page(argv[0], argv[1] if len(argv) > 1 else beside)


if __name__ == "__main__":
    _standalone(sys.argv[1:])
