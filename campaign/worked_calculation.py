# -*- coding: utf-8 -*-
"""The worked-calculation document for the campaign's BEST cell, re-derived.

The document is a derivation of one cell: every equation, substitution and
result behind the best case on disk, in the order the model evaluates them.
This builds it.  ⚠️  A PAGE COUNT IS DELIBERATELY NOT STATED, here or in
`campaign/README.md`.  Both said "20-page" while the document rendered at
twelve, which is this repo's standing failure mode -- a number in prose that
nothing checks -- committed about the file that exists to avoid it.

WHY IT IS A SCRIPT AND NOT A DOCUMENT.  The first one was written by hand, for
2014 WE121 at 9.5435x, and it was stale nine hours later: it was compiled on
2026-09-10 against a campaign still in flight, and the beneficiated cislunar
cell finished on 09-11 at 6.6622x on a different body.  A hand-typed document
cannot survive that, and this repo already knows why -- a number spelled out in
prose is a number waiting to rot.  So every figure the document prints is
DERIVED here and none is typed, and the two searches that pick the cell are run
rather than quoted.

WHAT "INDEPENDENT" MEANS, precisely, because the document's footer claims it.
The chain below is written out from the equations rather than called: the
patched-conic transfer, the tankage closure, the mass cascade and its fixed
point, the electric stage, the eclipse-derated plant, the payload knapsack, the
clock, the capacity ceilings, the reliability product and the whole cost
cascade.  What it DOES read from `master` is reference data and table
accessors -- the config, `_ops_value`, `RARE_METAL_ELEMENTS`,
`_PHASE_MARKET_ALIAS` and the catalog loaders -- plus ONE deliberate borrowing
that is not data: the SHAPE of the programme ladder.  Nothing here calls
`max_return_payload_kg`, `_evaluate_combo_at_ratio`, `evaluate_combo`,
`optimal_payload_mix` or `mission_cost_usd`.

🚨  AND THIS PARAGRAPH SAID "never a solver ... or the programme ladder"
WHILE `programme_ladder` CALLED `_programme_ladder_cached`, twelve hundred
lines below, under its own docstring explaining why that is deliberate.  One
file disagreed with itself about its own independence, and the document's
FOOTER carried the same denial to every reader.  It also called the model's
night-side derate and its synodic period -- the plant and the clock, two of
the things that sentence NAMES as written out here.  Those two are written out
now; the remedy for the rest is the one this repo prescribes for a number that
nothing checks.  The claim is DERIVED: `BORROWED` is the register,
`model_borrows` walks this file's own AST against it, and the footer prints
what it finds, so a borrowing added tomorrow discloses itself rather than
waiting for somebody to remember a sentence.  `verify_docs.py` check 16 fails
on a borrow that is on no row, and on a row that matches no borrow.

That is what makes the check at the end worth running: two statements of one
model, compared column by column.  `--verify` runs it and prints nothing else.

THE SHAPE IS NO LONGER PINNED, AND THE PROSE IS DERIVED WITH IT.  This
paragraph used to say the opposite, and said it for a release after it stopped
being true: there was a `PINNED` cell constant, `main()` refused any other, and
the document's sentences were written for one beneficiated, propulsively
returned, solar-powered mission to a water-rich body.  Every destination and
every architecture the search can choose derives now -- aerocapture and its
heat shield, ISRU, chemical and electric propulsion, RTG power, raw ore as well
as concentrate -- and the opening sentence NAMES the vehicle, propellant,
return mode, propellant sourcing, power source and rendezvous apsis it found on
the row.  The constant is gone and so is the refusal.

WHAT THE GUARD REFUSES NOW is coverage rather than identity, and it is per
axis rather than one shape tuple, so a refusal names only the axes that
actually fail: an unknown destination, `model_rig_service_life` off (which
stops being a dial and becomes a different programme), a power source that is
neither solar nor RTG, and a fallback delta-v pair, which is not a geometry and
so has no transfer to write out.  A document that quietly describes the wrong
body is still the failure this file exists to prevent; what stops it is now the
derivation reading its terms off the ROW, every one of them with a compared
column behind it, rather than a constant somebody has to remember to move.

    py campaign/worked_calculation.py            # derive, check, write the HTML
    py campaign/worked_calculation.py --pdf      # and render it with Chrome
    py campaign/worked_calculation.py --verify   # derive and check, write nothing
    py campaign/worked_calculation.py --audit    # and audit the page for completeness
    py campaign/worked_calculation.py --cell X   # a named cell, guard bypassed
    py campaign/worked_calculation.py --sweep    # one mission per architecture
"""
import argparse
import csv
import gzip
import json
import math
import os
import re
import subprocess
import sys

import pandas as pd
import spacecost
import spacecost.delivery as _sd
# Comparison reads go through samebytes' `read_exact`: `float_precision=
# "round_trip"`, the one argument a comparison cannot do without.
from samebytes.frames import read_exact  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAMP = os.path.join(ROOT, "campaign")
LEDGER = os.path.join(CAMP, "results.csv")
sys.path.insert(0, ROOT)

# The live catalog a Stage 4 run leaves behind.  This is the DEFAULT source:
# "the best case of the run you just did" is the question this script answers,
# and the campaign archives are the special case rather than the normal one.
CATALOG = os.path.join(ROOT, "asteroid_pipeline", "profitability_catalog.csv")

# Physics the model fixes at import; restated here rather than imported so the
# derivation owns its own constants.
G0 = 9.80665
V_EARTH = 29.784
MU_EARTH = 398_600.4418
R_LEO = 6_378.14 + 200.0     # IERS 2010 equatorial radius + 200 km reference LEO (GR rc-356)
R_MOON = 384_400.0
# D_km = K_DIAMETER_KM / sqrt(p_V) * 10 ** (-H / 5) (Fowler and Chillemi
# 1992): 2 AU in km times 10 ** (-V_sun / 5), the Sun's V = -26.762, the
# constant JPL and the MPC use, and the one Stage 1 sizes a body with.
K_DIAMETER_KM = 1329.0
# The entry interface an Earth entry's speed is taken at, 125 km up: where
# calc 1.47.0 scales the heat shield (`tps_for_entry`, rc-134).
R_ENTRY_INTERFACE = 6_378.14 + 125.0
DV_NRHO = 0.450
# The capsule still has to come down: capture into LEO and then land is not
# the same manoeuvre as capture into LEO and stay there.
DV_LEO_DEORBIT = 0.100
# Periapsis raise that finishes an aerobraked capture.  It is a TRIM, which is
# what separates LEO from GEO below.
DV_AEROBRAKE_TRIM = 0.100
# NRHO down to the lunar surface: 0.730 to LLO, then 2.050 to the ground, and
# all of it propulsive because there is no air.  A row calc wrote before 1.30.0
# flew 1.870, the descent spacecost carried until v0.9.0, and is derived at it:
# see `dv_nrho_to_lunar_surface`.
DV_NRHO_TO_LUNAR_SURFACE = 0.730 + 2.050
_DV_NRHO_TO_LUNAR_SURFACE_BEFORE_1300 = 0.730 + 1.870
_FIRST_CALC_2050_DESCENT = (1, 30, 0)


# Mass below this is float residue rather than a measurement: see `walled` in
# `terms_in_force`, which is the one inference in this file that turns on it.
# Far above the ~1e-11 kg a cleared load leaves behind, far below any mass the
# model can mean.
UNSOLD_FLOOR_KG = 1e-6


def hours(years):
    """Hours in `years`, associated the way the model associates it.

    🚨  `y * 365.25 * 24.0` IS NOT `y * 8766.0`, AND THE DIFFERENCE IS REAL.
    Float multiplication does not associate: the model writes
    `duration_yr * 365.25 * 24.0`, which rounds twice, and a pre-multiplied
    8766.0 rounds once.  They disagree in the last bit on 28% of the durations
    this model produces, which is enough to move a power draw, an array mass
    and every cost downstream of it off bit-exact and into "agrees to 1e-16".
    That is still agreement, and it is not the standard this project argues
    its releases from.  One rounding is not more accurate than two here; it is
    just a different number, and the one that matters is the model's.
    """
    return (years * 365.25) * 24.0

# ── Geostationary orbit ──────────────────────────────────────────────────────
# Every quantity here belongs to the ORBIT rather than to any candidate, so it
# is resolved once.  An asteroid arrives near the ecliptic and GEO is
# equatorial, so a capture burn there buys 23.44 deg of plane change as well as
# the speed change, and that is the term intuition drops.  Sources as calc's
# copies: R_GEO is NASA-STD-8719.14C's 35,786 km nominal GEO altitude plus
# IERS 2010's 6,378.1366 km equatorial radius, rounded; 23.44 deg is the
# IERS 2010 J2000.0 obliquity, 23.4392794 deg, rounded (GR rc-600, rc-601).
R_GEO = 42_164.14
COS_ECLIPTIC_TILT = math.cos(math.radians(23.44))
V_GEO = math.sqrt(MU_EARTH / R_GEO)
V_ESC_GEO = math.sqrt(2.0) * V_GEO
V_LEO_CIRC = math.sqrt(MU_EARTH / R_LEO)
V_ESC_LEO = math.sqrt(2.0) * V_LEO_CIRC
A_GTO = (R_LEO + R_GEO) / 2.0
V_GTO_PERIGEE = math.sqrt(MU_EARTH * (2.0 / R_LEO - 1.0 / A_GTO))
V_GTO_APOGEE = math.sqrt(MU_EARTH * (2.0 / R_GEO - 1.0 / A_GTO))

# ── Mars ─────────────────────────────────────────────────────────────────────
# Sources as calc's copies: MU_MARS is JPL's MAR097 planetary GM to two
# decimals; A_MARS_AU is JPL TR 32-77's 1950.0 mean element; 3,396.2 km is
# NSSDCA's equatorial radius (GR rc-603, rc-654).
MU_MARS = 42_828.37
R_MARS_PARK = 3_396.2 + 200.0
A_MARS_AU = 1.523_679
# Terminal retropropulsion after an aeroentry, and the powered descent that
# replaces it when there is no atmospheric help.
DV_MARS_RETROPROP = 0.800
DV_MARS_POWERED_DESCENT = 4.100
# The 1-sol staging ellipse, 250 x 33,793 km altitude (NASA DRA 5.0,
# SP-2009-566, printed p. 22; GR rc-693).  A depot is captured
# into the way NRHO is: the burn only has to BIND the orbit, deep at
# periapsis where Oberth pays, and the apoapsis never comes down.
R_MARS_1SOL_PERI = 3_396.2 + 250.0
R_MARS_1SOL_APO = 3_396.2 + 33_793.0
A_MARS_1SOL = (R_MARS_1SOL_PERI + R_MARS_1SOL_APO) / 2.0
V_ESC_MARS_1SOL = math.sqrt(2.0 * MU_MARS / R_MARS_1SOL_PERI)
V_ELL_MARS_1SOL = math.sqrt(MU_MARS * (2.0 / R_MARS_1SOL_PERI - 1.0 / A_MARS_1SOL))


def circularise_at_geo(v_apogee):
    """One apogee burn that circularises at GEO and takes out the plane change.

    A law of cosines rather than a sum: a burn that changes speed and direction
    at once costs less than doing each separately, and adding them would
    overstate every GEO arrival in the model.
    """
    return math.sqrt(v_apogee * v_apogee + V_GEO * V_GEO
                     - 2.0 * v_apogee * V_GEO * COS_ECLIPTIC_TILT)


# Finishing a GTO-shaped capture, and flat in arrival speed because the apogee
# burn does not know how the spacecraft got to apogee.
DV_GTO_APOGEE_TO_GEO = circularise_at_geo(V_GTO_APOGEE)
# Aerocapture at Earth into an ellipse whose apogee is at GEO, then that same
# apogee burn.  ⚠️  NOT an aerobrake trim: at LEO drag can do the whole job and
# 100 m/s of residue finishes it, while at GEO drag can only lower the apogee
# and circularising is still 1.7 km/s of real burn.  Seventeen times the trim,
# so the two must not be conflated.
A_GEO_AEROCAPTURE = ((6_378.14 + 100.0) + R_GEO) / 2.0
DV_GEO_AEROCAPTURE_ARRIVAL = circularise_at_geo(
    math.sqrt(MU_EARTH * (2.0 / R_GEO - 1.0 / A_GEO_AEROCAPTURE)))


# The cruise-time fit, in years per m/s of delta-v.  Calibrated on CHEMICAL
# transfers, which is why an electric stage takes a thrust-time floor instead
# of this; see `mass_and_clock`.  The cases are spacecost's delta-v table
# durations as calc's mission-duration docstring lists them: 4,500 m/s 1.0
# yr, 6,500 1.5 and 8,500 2.0, 0.000222-0.000235 yr per m/s, with 10,500 m/s
# at 3.5 yr (0.00033) off the line.  Read off by eye, with no residual
# recorded, from durations that are themselves scenarios, so it is a
# scenario prior (GR rc-354, rc-463).  The 0.5-yr floor per leg in
# `mass_and_clock` is a separate judgement, not part of the fit, with no
# source of its own; it binds on a leg below 0.5 / 0.00023 = 2,174 m/s
# (GR rc-534).
TAU_CRUISE_FIT_YR_PER_M_S = 0.00023

# 🚨  THE CONSTANTS THE DERIVATION FIXES AT IMPORT, HANDED TO THE DOCUMENT
# RATHER THAN RETYPED IN IT.  Every one of these already appears in an
# expression above; what this dict adds is a NAME the renderer can print a
# value against, so a nomenclature table can be a view of the derivation
# instead of a second copy of it.  Nothing here is read by the derivation, and
# nothing may be added here that is not already defined above: a constant whose
# only definition is this dict is a number the model does not use.
PHYSICS = {
    "g0": G0,
    "mu_earth": MU_EARTH,
    "v_earth": V_EARTH,
    "r_leo": R_LEO,
    "r_moon": R_MOON,
    "dv_nrho": DV_NRHO,
    "dv_leo_deorbit": DV_LEO_DEORBIT,
    "dv_aerobrake_trim": DV_AEROBRAKE_TRIM,
    "dv_nrho_to_lunar_surface": DV_NRHO_TO_LUNAR_SURFACE,
    "r_geo": R_GEO,
    "v_geo": V_GEO,
    "mu_mars": MU_MARS,
    "a_mars_au": A_MARS_AU,
    "tau_fit": TAU_CRUISE_FIT_YR_PER_M_S,
}


def ledger_rows():
    """Every completed cell in `campaign/results.csv`, as dicts."""
    with open(LEDGER, newline="", encoding="utf-8") as fh:
        return [r for r in csv.DictReader(fh) if r.get("rc") == "0"]


def best_cell(rows):
    """The ledger row with the lowest objective, which is the campaign's best."""
    done = [r for r in rows if r.get("best_obj")]
    if not done:
        sys.exit("no completed cells in %s" % LEDGER)
    return min(done, key=lambda r: float(r["best_obj"]))


def _release_key(stamp):
    """A calc stamp as a sortable tuple, so "1.9.0" is older than "1.22.0".

    ⚠️  STRING ORDER IS NOT VERSION ORDER, and this repo has a module whose
    stamps run past .9: compared as text, "1.9.0" sorts ABOVE "1.22.0" and the
    selection would call the older model the newer one.  Anything unparseable
    sorts oldest rather than raising, because a stamp this cannot read is a
    reason to prefer a stamp it can.
    """
    parts = []
    for piece in str(stamp).split("."):
        try:
            parts.append(int(piece))
        except ValueError:
            return (-1,)
    return tuple(parts) or (-1,)


def candidate_sources(catalog_path):
    """Every finished result on disk, as (objective, kind, name) triples.

    🚨  THE DOCUMENT IS ABOUT ONE MISSION, so this exists to make "which one"
    a measurement rather than an accident of which file got passed in.  A
    seven-destination sweep leaves seven catalogs or twenty-eight archived
    cells behind, and every one of them has a best case; only the best of the
    best is worth a document, and the others are not runners-up in the same
    sense -- they are answers to different questions about different places.

    The live catalog is included because the normal case is "I just ran
    something"; the campaign ledger is included because the normal case for a
    SWEEP is that it went through the harness.  Both, so neither has to be
    remembered.
    """
    found = []
    if os.path.exists(catalog_path):
        try:
            row = run_winner(catalog_path)
            found.append((float(row["total_cost_usd"])
                          / float(row["gross_value_usd"]),
                          "catalog", catalog_path,
                          str(row.get("pipeline_version") or "?")))
        except SystemExit:
            pass
    if os.path.exists(LEDGER):
        for r in ledger_rows():
            if not r.get("best_obj"):
                continue
            archive = os.path.join(CAMP, "cells", "%s.csv.gz" % r["cell"])
            if os.path.exists(archive):
                found.append((float(r["best_obj"]), "cell", r["cell"],
                              r.get("calc_version") or "?"))
    return sorted(found)


def unseen_archives():
    """Re-measured archives this comparison deliberately cannot pick.

    🚨  A SELECTION THAT CANNOT SEE A FILE MUST SAY SO, AND THIS ONE DID NOT.
    `campaign/run_cell.py` archives a re-measurement under a name carrying its
    release -- `cislunar__benef__search-on__calc-1.22.0.csv.gz` -- precisely
    so that it can never be mistaken for one of the campaign's own cells, and
    `candidate_sources` looks only at the live catalog and at cells named in
    the LEDGER.  Both halves of that are right and the combination was silent:
    with a 2x2 re-measured, the best result on disk sat in a suffixed archive
    while the run announced a different cell as "the best case" and said
    nothing about the four files it had not looked at.

    ✅  LISTING IS NOT SELECTING, which is the distinction that makes this
    safe.  What was declined, for good reasons, was making the SELECTION glob
    this directory -- that would undo the property the suffix exists for.
    Telling the reader what is here, and which flag reaches it, takes nothing
    away from that.
    """
    cells = os.path.join(CAMP, "cells")
    if not os.path.isdir(cells):
        return []
    known = {r["cell"] for r in ledger_rows()} if os.path.exists(LEDGER) else set()
    out = []
    for name in sorted(os.listdir(cells)):
        if not name.endswith(".csv.gz"):
            continue
        if name[:-len(".csv.gz")] not in known:
            out.append(os.path.join("campaign", "cells", name))
    return out


PHASES_COL = "comp_phases"
DETAILED_COL = "comp_phases_detailed"


def phases_column(body):
    """Which phase column the body carries after `body_for_run`: one or none.

    calc v1.26.0 reads `comp_phases_detailed` when the run chose it and
    `comp_phases` otherwise, and `body_for_run` leaves the body holding only
    the column the ROW's run read, so this answers for the run.
    """
    if body is None:
        return None
    for col in (DETAILED_COL, PHASES_COL):
        if col in body:
            return col
    return None


def body_phases(body):
    """[(phase, mass fraction)] from the body's phase column, or None.

    Module 1's catalog data contract 1.7.0 (`comp_phases`) or 1.8.0
    (`comp_phases_detailed`), whichever `body_for_run` left; a body without
    either, or an Unknown-class body whose cell is empty, has none.  Zeros are
    dropped, as calc drops them.
    """
    col = phases_column(body)
    text = body.get(col) if col is not None else None
    if isinstance(text, str) and text:
        return [(str(k), float(v)) for k, v in json.loads(text).items()
                if float(v) > 0.0]
    return None


def run_phases(archived, body):
    """Whether the ROW was valued by its mineral phases (calc v1.24.0).

    A property of the RUN as much as of the body -- `model_mineral_phases` and
    the catalog's contract both decide it -- so calc writes it on the row as
    `mineral_phases`, and this reads it there rather than inferring it from the
    live config, which describes this process and not the run.  A row too old
    to carry the column was valued by the four fractions: that is the only
    model there was.  A row that says phases, on a body that has none, was run
    on a different catalog, and deriving it here would be about another body.
    """
    flag = archived.get("mineral_phases") if archived is not None else None
    if flag is None or (not isinstance(flag, str) and pd.isna(flag)):
        return False
    if isinstance(flag, str):
        flag = flag.strip().lower() in ("true", "1")
    if bool(flag) and body_phases(body) is None:
        sys.exit("this row was valued by its mineral phases, and the body in "
                 "the installed catalog carries none (`%s` is missing "
                 "or empty).\n  The row's run read a catalog at data contract "
                 "1.7.0 or later; install that release, or document a row "
                 "valued by the four coarse fractions."
                 % (phases_column(body) or PHASES_COL))
    return bool(flag)


def run_detailed(archived):
    """Whether the ROW's run read the DETAILED phases (calc v1.26.0).

    Read off the row's `detailed_phases`, for the reason `run_phases` is.  A
    row too old to carry the column read `comp_phases`: that was the only
    phase column there was.
    """
    flag = archived.get("detailed_phases") if archived is not None else None
    if flag is None or (not isinstance(flag, str) and pd.isna(flag)):
        return False
    if isinstance(flag, str):
        return flag.strip().lower() in ("true", "1")
    return bool(flag)


def body_for_run(archived, body):
    """The body holding ONLY the phase column the row's run read.

    calc reads `comp_phases_detailed` whenever a row carries it, which is
    right after `load_all_catalogs` has dropped whichever column the run did
    not choose.  The installed catalog carries both, so the body is trimmed
    here the same way, by the ROW's `detailed_phases`, never by the live
    config.  A detailed row on a body with no detailed column was run on a
    different catalog, and deriving it here would be about another body.
    """
    if body is None:
        return body
    if run_detailed(archived):
        if DETAILED_COL not in body:
            sys.exit("this row was valued by the DETAILED mineral phases, and "
                     "the installed catalog carries no `%s`.\n  The row's run "
                     "read a catalog at data contract 1.8.0 or later; install "
                     "that release." % DETAILED_COL)
        return body.drop(labels=[PHASES_COL], errors="ignore")
    return body.drop(labels=[DETAILED_COL], errors="ignore")


NET_PRICE_COL = "price_net_usd_per_kg"


# The calc method flags whose default moved to True in calc 1.45.0, which this
# derivation settles off the row's stamp (see `build`).
GR_FLAGS = ("model_raw_excavation_power", "model_rig_calendar_cadence",
            "model_market_wave_clock", "model_body_resource_budget",
            "model_cargo_volume", "model_repeat_manifest",
            "price_engineered_hold", "model_isru_feed_budget",
            "search_concentration_past_purity", "refit_rtg_ceiling",
            "relax_oscillating_sizing",
            # The other five of the sixteen, settled the same way.  Until
            # master v1.99.15 the derivation read the apsis flag off the live
            # config and modelled none of the other four, and the gto
            # beneficiated 2014 UV210 sized its return on a delta-v 23 m/s
            # short of the one its run's coast boil-off charged.
            "offer_both_apsides", "reclose_volume_capped_hold",
            "gate_surface_escape", "model_launch_liquid_volume",
            "model_return_coast_boiloff")


def run_calc_at_least(archived, version):
    """Whether the calc that wrote `archived` is `version` or later, read off
    the row's own `pipeline_version` stamp.  False when it cannot say."""
    if archived is None or not hasattr(archived, "get"):
        return False
    try:
        key = tuple(int(x) for x in str(archived.get("pipeline_version")).split("."))
    except (TypeError, ValueError):
        return False
    return key >= tuple(version)


def run_refinery(archived):
    """Whether the ROW's run flew the refinery (calc v1.25.0).

    Read off the row, for the reason `run_phases` is: the switch is a property
    of the run.  A flown refinery always has a plant (the hold is never empty
    on a row that exists), so a positive `refinery_kg` settles it, and a row
    too old to carry the column paid Stage 2's price deduction instead.
    """
    kg = archived.get("refinery_kg") if archived is not None else None
    return kg is not None and not pd.isna(kg) and float(kg) > 0.0


def gross_minerals(minerals):
    """The Stage 2 table as a flown-refinery run reads it.

    The model's `load_all_catalogs` does exactly this: the price column
    becomes the price BEFORE the refining deduction, and the net one is kept
    for the route choice.  Done here from the row's own run setting.

    ⚠️  A ROW THAT FLEW THE REFINERY CANNOT HAVE READ A TABLE WITHOUT THE
    GROSS PRICE, so a table missing the column is the wrong table, not a
    missing feature.  It happened on 2026-10-05: the v1.40.0 `mars_surface`
    cell read a 1.12.0 table replayed into its run directory, nothing under
    `campaign/stage2/` carried one, and `mineral_catalog_for` fell back to the
    2026-09-09 campaign table (1.9.0).  That used to be a bare `KeyError`;
    it is a refusal that says which table and what to freeze.
    """
    if "price_before_processing_usd_per_kg" not in minerals:
        ver = (str(minerals["pipeline_version"].iloc[0])
               if "pipeline_version" in minerals and len(minerals) else "?")
        sys.exit("this row flew the refinery (calc 1.25.0 or later), but the "
                 "Stage 2 table chosen for it is mineral_value %s, which "
                 "carries no price before the refining deduction.\n  The run "
                 "read a later table that is not on disk where this script "
                 "looks: freeze it as\n  campaign/stage2/mineral_value-<ver>/"
                 "mineral_value_catalog.<destination>.csv" % ver)
    table = minerals.copy()
    table[NET_PRICE_COL] = table["price_usd_per_kg"]
    table["price_usd_per_kg"] = table["price_before_processing_usd_per_kg"]
    return table


def body_water_fraction(body, phased):
    """The fraction of the body that is WATER, as spacevalue.cargo's _row_water_fraction.

    With phases, the water phase alone: an outer-belt body's ice is part CO2
    and ammonia, and hydrolox cannot be made from either.  Without, the ice
    fraction, which is what every row before calc v1.24.0 read.
    """
    if phased:
        return dict(body_phases(body)).get("water", 0.0)
    ice = body.get("comp_ice_fraction")
    return 0.0 if ice is None or pd.isna(ice) else float(ice)


def run_setting(archived, cfg, told=None):
    """Whether the RUN that produced this row had beneficiation on.

    🚨  THIS IS NOT THE SAME QUESTION AS "DID THIS MISSION CONCENTRATE",
    AND THE MODEL ASKS THE FIRST ONE.  `best_phase_usd_per_kg` is the PURITY
    BOUND the search was given -- the richest hold obtainable, 100% of the best
    phase present -- and calc writes it from `config.use_beneficiation`, not
    from what the winning candidate chose.  A raw run was never given a bound,
    so it reports the bulk value instead.

    🚨  SO A BODY THAT DECLINES TO CONCENTRATE INSIDE A BENEFICIATED RUN
    CARRIES A BOUND ITS OWN MISSION DOES NOT USE, and that is 15.8% of bodies,
    not a corner.  Reading the row's `beneficiation` column here derived the
    bulk value against a row holding the phase maximum: 61% out on 2021 TN102,
    which `--sweep` found on its first run because the DOCUMENT's subject is
    always the best case and the best case never declines.

    ⚠️  IT IS NOT RECOVERABLE FROM THE ROW, AND THAT WAS MEASURED RATHER
    THAN ASSUMED.  The same body run raw and run beneficiated-but-declining
    produces rows identical in 142 of 143 columns; the only one that differs is
    `best_phase_usd_per_kg` itself.  Inferring the flag from that column would
    be deciding the answer from the answer, which is the "check that cannot
    fail" shape this repo has now been caught by twice.

    ✅  THE FILE ANSWERS IT, AND THE FILE IS NOT THE ROW.  Three sources, in
    order: a row that DID concentrate settles it alone; a caller who knows says
    so (`--cell` reads the ledger's own `ore` column, which is the campaign's
    record of that run); and otherwise the catalog the row came from is asked,
    because a raw run's output contains no concentrating row anywhere.  The
    live config is the last resort and the weakest, since it describes this
    process rather than the run that wrote the file.

    Either way the check is the guard: a wrong answer here fails loudly on this
    one column instead of printing a confident wrong page.
    """
    if bool(archived["beneficiation"]):
        return True
    if told is not None:
        return bool(told)
    told = archived.attrs.get("run_beneficiated") if hasattr(archived, "attrs") \
        else None
    if told is not None:
        return bool(told)
    return bool(getattr(cfg, "use_beneficiation", False))


def terms_in_force(row, cfg):
    """Which optional cost terms the row being documented actually carries.

    🚨  READ OFF THE ROW, NOT OFF THE LIVE CONFIG, and that is the whole point.
    This script derives a document ABOUT one row, and that row was produced by
    whatever config was in force when it was written -- which is not
    necessarily what `CALC_CONFIG` holds now.  An archived calc 1.21.2 cell
    charges reliability, the learning curve and the cost of capital; a calc
    1.22.0 run charges none of them and sells the surplus past a ceiling.
    Deriving one against the other produces a document that disagrees with its
    own subject, and the check at the end would report it as a DIFFER on
    fifteen columns rather than as what it is.

    Each term has a diagnostic column that is exactly 1.0 (or absent) when the
    term is off, which is what makes this inferable at all:

      wacc         `wacc_multiplier_upfront` is 1.0 at a zero rate
      reliability  `p_success` is 1.0 when revenue is not discounted
      learning     `learning_curve_factor` is 1.0 when no curve is applied
      surplus      `surplus_payload_kg` does not exist before calc 1.22.0

    ⚠️  `learning_curve_factor` is ALSO 1.0 at N = 1 with the curve on, because
    the cumulative average of one unit is the first unit.  Reading that as
    "off" is harmless precisely because it is inert there: both readings
    produce the same arithmetic, which is why this infers rather than refuses.

    🚨  THE SURPLUS FLAG AND THE SURPLUS FRACTION ARE DIFFERENT QUESTIONS, AND
    ONLY ONE OF THEM HAS TO COME FROM THE CONFIG.  `sell_surplus_at_discount`
    defaults True since calc 1.22.0, so a `--no-surplus-sales` run -- the
    v1.21.0 hard wall, which is what every cell of the 2026-09 campaign was
    measured on -- is a row the live config would describe backwards.  The row
    settles it: `unsold_payload_kg` and `surplus_payload_kg` are EXCLUSIVE by
    construction, so mass past a ceiling landing in the first is positive proof
    the run abandoned it.  Where both are zero no ceiling bound and the two
    readings load the same hold, so either is correct.

    ⚠️  What is genuinely not recoverable is the FRACTION, because a mass does
    not carry the price it fetched.  That one still comes from the config, and
    it only matters on a row that actually sold a surplus.

    🚨  THE DIALS BELOW ARE STILL READ FROM THE LIVE CONFIG, AND THE REASON
    THAT IS SAFE IS NOT THAT THEY NEVER MOVE.  It is that every one of them has
    a column in the compared set, so a config that disagrees with the row
    fails the check loudly instead of producing a confident wrong document.
    The table is here because the safety is a property of `comparable()` rather
    than of this function, and deleting a column from there would quietly
    remove it:

      dial                        the column that catches a disagreement
      model_propellant_boiloff    boiloff_factor
      model_programme_calendar    programme_calendar_multiplier
      max_fleet_ships             programme_options_priced
      programme_search_steps      programme_options_priced
      concentration_search_steps  concentration_ratio
      demand_elasticity           saturation_multiplier
      surplus_price_fraction      surplus_payload_kg, market_clearing_fraction
      model_rig_trip_limit        rig_terminal_value_usd   <- see below
      every scalar (contingency,  whichever mass or cost it scales; none of
      rig mass, structure frac,   them is recoverable from a row, and every
      heat-shield frac, ...)      one of them moves a compared column

    Read from the ROW and therefore incapable of disagreeing: the destination,
    the market model, insurance, reliability, the learning curve, the cost of
    capital, the surplus flag, the programme search, `model_tank_mass` (via
    `tank_mass_frac`), `model_eclipse_power` (via `array_oversize_factor`),
    `model_launch_windows` (via `launch_window_wait_yr`),
    `model_water_liberation` (via `water_liberated_kg`, in `context`) and
    `model_low_thrust_time` (via `ep_thrust_yr`).  `model_rig_service_life` is
    refused by name, because off it is a different programme rather than a dial.

    🚨  `model_rig_trip_limit` IS THE ONE DIAL A ROW CANNOT SETTLE, and it is
    worth knowing why rather than looking for a column that would.  Off, the
    rig keeps its calendar bound and loses its duty-cycle one -- and wherever
    the calendar binds first, which is most rows, `trips_per_ship` comes out
    the same either way and `rig_trip_limit_binds` reads False in both cases.
    The two readings differ only in the SALVAGE credit, through
    `life_used_frac`, so `rig_terminal_value_usd` is what catches it.  Do not
    "fix" this by trying both and keeping whichever matches: that is fitting a
    model to a desired output, which this repo has already declined once.

    ⚠️  **A FLAG WHOSE DEFAULT HAS RECENTLY MOVED IS THE DANGEROUS ONE**, and
    that is the whole lesson of the surplus flag above: it was read from the
    config for one release while `sell_surplus_at_discount` defaulted False,
    which made config and row agree by luck.  calc 1.22.0 flipped it, and every
    hard-wall row -- the entire 2026-09 campaign, and any `--no-surplus-sales`
    run -- started being read backwards.  Measured on a 400-row hard-wall cell
    before the fix: **five columns DIFFER**, `gross_value_usd` among them, by
    0.93%.  **When a default moves in calc, re-ask which side of this line the
    flag is on.**
    """
    def col(name):
        """The row's value for `name`, or None when it has no such column."""
        if name not in row:
            return None
        value = row[name]
        return None if pd.isna(value) else float(value)

    wacc_mult = col("wacc_multiplier_upfront")
    # 🚨  THE MARKET MODEL IS ON THE ROW, so it is read rather than assumed.
    # Four values, and they are not degrees of one thing: `elasticity` bends
    # the price as a market fills, `capacity_cap` holds the price and clips the
    # quantity, and `single_mission` and `unbounded` bound nothing at all.
    # Deriving one against another moves the revenue on every row and the
    # objective with it, and the only column that would notice is
    # `saturation_multiplier`, which is identically 1.0 in three of the four.
    #
    # ⚠️  A ROW OLDER THAN THE COLUMN (calc 1.21.0) HAD ONE MARKET TERM, THE
    # DEMAND CURVE, behind `model_market_saturation`, on by default.  Any
    # `saturation_multiplier` but exactly 1.0 says the curve was asked: it is
    # below 1 where a market bent, and a last bit ABOVE it where none did and
    # the sale was summed phase by phase (2016 PN38 at earth_surface, 1 + 2^-52,
    # which a `< 1.0` test read as the term switched off).  Exactly 1.0 is
    # either the curve over markets too deep to notice or the term off, and
    # `build` asks the curve which.  Defaulting these to `capacity_cap`
    # derived the 2026-08 campaign's revenue 29-43% high.
    market_open = False
    if "market_model" in row and not pd.isna(row["market_model"]):
        market = str(row["market_model"])
    elif col("saturation_multiplier") is not None:
        market = "elasticity"
        market_open = col("saturation_multiplier") == 1.0
    else:
        market = "capacity_cap"
    # Insurance is two lines and either of them being non-zero is proof the
    # flag was on.  Absent columns mean a row too old to carry them, which is
    # the same thing as not charging them.
    liability = col("liability_cost_usd") or 0.0
    launch_ins = col("launch_insurance_cost_usd") or 0.0
    # Positive proof the run refused the sale rather than discounting it.
    #
    # 🚨  A MILLIGRAM FLOOR, AND A BARE `> 0.0` HERE IS A DEFECT WITH A
    # MEASURED BLAST RADIUS.  The knapsack subtracts what it sold from what it
    # loaded, so a load that cleared leaves one ULP rather than an exact zero:
    # up to 1.455e-11 kg on 1,891 rows of the cislunar beneficiated searched
    # cell.  The tempting reading is that this is harmless because a row with
    # residue sold no surplus.  It is not: **1,769 of those 1,891 rows carry a
    # REAL surplus above a milligram**, and all 1,891 are ceiling-bound.  So a
    # bare test declares those rows hard-walled, `surplus_frac` comes back 0.0,
    # and the derivation prices a load that actually sold a discounted tier as
    # though it had been abandoned -- which is this file's own
    # flipped-default failure arriving from the other side, and it was measured
    # there at five columns differing and `gross_value_usd` by 0.93%.
    #
    # ⚠️  The check at the end WOULD catch it, loudly, which is the argument
    # for the compared column set and not an argument for leaving this.  A
    # document nobody can build is better than a wrong one and worse than a
    # right one.  `verify.py` check 7 takes the same floor, for the same
    # residue, on the same two columns.
    walled = (col("unsold_payload_kg") or 0.0) > UNSOLD_FLOOR_KG
    p_succ = col("p_success")
    lc = col("learning_curve_factor")
    has_surplus_col = "surplus_payload_kg" in row

    return {
        "wacc": True if wacc_mult is None else wacc_mult != 1.0,
        "reliability": True if p_succ is None else p_succ != 1.0,
        "learning": True if lc is None else lc != 1.0,
        # Pre-1.22.0 rows have no such column and are therefore hard-wall rows.
        # ⚠️  AND ONLY WHERE A CEILING EXISTS TO BE PAST.  Three of the four
        # market models bound nothing, so there is no surplus for a second
        # price tier to apply to and reporting one would describe a mechanism
        # that did not run.
        "surplus_frac": (
            max(0.0, min(1.0, float(cfg.surplus_price_fraction)))
            if has_surplus_col and market == "capacity_cap" and not walled
            and getattr(cfg, "sell_surplus_at_discount", False)
            else 0.0),
        # Whether the run SEARCHED the programme, which the row records
        # directly: `programme_options_priced` is how many rungs were costed,
        # and 1 means the ladder never ran.  Without this the derivation
        # searches a ladder the run did not, picks an N the run did not fly,
        # and then disagrees with the row about eleven columns for a reason
        # that has nothing to do with arithmetic.
        "searched": (col("programme_options_priced") or 1.0) > 1.0,
        "n_fixed": int(col("programme_missions") or 1),
        "f_fixed": int(col("fleet_ships") or 1),
        "w_fixed": int(col("missions_per_ship") or 1),
        "market": market,
        # True where the multiplier is exactly 1.0 on a row older than the
        # market column; `build` settles it.
        "market_open": market_open,
        "market_named": ("market_model" in row
                         and not pd.isna(row["market_model"])),
        "insurance": liability > 0.0 or launch_ins > 0.0,
        "inferred_from_row": wacc_mult is not None,
        "stamp": (str(row["pipeline_version"])
                  if "pipeline_version" in row else "unknown"),
    }


def declared_default(cfg, field):
    """The dataclass default of `field`, read off the class, not typed."""
    import dataclasses
    for f in dataclasses.fields(cfg):
        if f.name == field:
            return (f.default if f.default is not dataclasses.MISSING
                    else f.default_factory())
    raise KeyError(field)


def calc_stamp(archived):
    """The row's calc release as a tuple, or None when it does not parse."""
    if archived is None or not hasattr(archived, "get"):
        return None
    try:
        return tuple(int(x) for x in
                     str(archived.get("pipeline_version")).split("."))
    except (TypeError, ValueError):
        return None


def old_mining_default(archived):
    """Whether the row's calc predates 1.23.0, when the depletion cap was 0.05.

    Only a stamp that PARSES counts: a row with no readable stamp says nothing
    about its release, and is derived at this process's value.
    """
    if archived is None or not hasattr(archived, "get"):
        return False
    try:
        key = tuple(int(x) for x in
                    str(archived.get("pipeline_version")).split("."))
    except (TypeError, ValueError):
        return False
    return key < (1, 23, 0)


def dials_in_force(C):
    """{field: (value, how)} for every calc dial this derivation SETTLED
    OFF THE ROW rather than reading from this process's config.

    ONE DEFINITION WITH TWO READERS.  `terms_in_force` and `context` already
    decide each of these from the row; the verification sheet's dial ledger
    has to print the value that was used and say how it is known, and a
    second copy of those inferences there would be a second opinion about
    which run the page describes.  A field absent from this dict was read
    from the config in `C["cfg"]`, and the ledger says so.

    The `how` strings name the column that settles each one, because "read
    off the row" is a claim a reader can only check by knowing which column.
    """
    terms = C["terms"]
    out = {
        "delivery_destination": (C["destination"], "the row's own "
                                 "<i>delivery_destination</i> column"),
        "pipeline_version": (terms["stamp"], "the row's own "
                             "<i>pipeline_version</i> stamp, the calc that "
                             "wrote it; not this file's"),
        "market_model": (terms["market"], "the row's <i>market_model</i> "
                         "column" if terms["market_named"] else
                         "<i>saturation_multiplier</i> on the row, which "
                         "this release's demand curve wrote; the "
                         "<i>market_model</i> column came with calc 1.21.0"),
        "charge_insurance": (terms["insurance"], "<i>liability_cost_usd</i> "
                             "and <i>launch_insurance_cost_usd</i> on the "
                             "row: either one non-zero means it was charged"),
        "model_reliability": (terms["reliability"], "<i>p_success</i> on the "
                              "row: exactly 1.0 means revenue was not "
                              "discounted"),
        "model_learning_curve": (terms["learning"], "<i>learning_curve_factor"
                                 "</i> on the row: exactly 1.0 means no curve "
                                 "was applied (and is also what one at N = 1 "
                                 "gives, where the two readings agree)"),
        "apply_wacc_compounding": (terms["wacc"], "<i>wacc_multiplier_upfront"
                                   "</i> on the row: exactly 1.0 means a zero "
                                   "rate"),
        "sell_surplus_at_discount": (terms["surplus_frac"] > 0.0,
                                     "<i>unsold_payload_kg</i> and "
                                     "<i>surplus_payload_kg</i> on the row, "
                                     "which are exclusive: mass in the first "
                                     "means the run abandoned it.  Where no "
                                     "ceiling bound, both readings load and "
                                     "sell the same hold"),
        "optimise_programme_scale": (terms["searched"],
                                     "<i>programme_options_priced</i> on the "
                                     "row: more than one rung priced means the "
                                     "ladder ran"),
        "use_beneficiation": (C["run_beneficiated"], "the run's setting, which "
                              "the row alone cannot carry: a row that "
                              "concentrated settles it, then the caller, then "
                              "the file it came from (a raw run has no "
                              "concentrating row anywhere)"),
        "model_mineral_phases": (C["phased"], "the row's <i>mineral_phases"
                                 "</i> column"),
        "model_detailed_phases": (C.get("phases_col") == DETAILED_COL,
                                  "the row's <i>detailed_phases</i> column"),
        "model_refinery": (C["refinery"], "<i>refinery_kg</i> on the row: a "
                           "flown refinery always has a plant"),
        "repair_settled_overshoot": (C["repair"], "on only where the row "
                                     "carries <i>settle_repairs</i> (calc "
                                     "1.27.0 and later) and the config "
                                     "allows it"),
        "damp_sizing_loop": (C["damp"], "on only where the row carries "
                             "<i>sizing_damped</i> (calc 1.28.0 and later) "
                             "and the config allows it"),
        "launch_capacity_rtol": (C["launch_rtol"], "the row's calc stamp: "
                                 "before 1.29.0 the test was strict, whatever "
                                 "the config says"),
        "model_launch_windows": (C["windows"], "<i>launch_window_wait_yr</i> "
                                 "on the row: a synodic period is never zero, "
                                 "so a zero wait means the term was off"),
        "model_water_liberation": (bool(C["cfg"].model_water_liberation),
                                   "<i>water_liberated_kg</i> on the row, "
                                   "less the ISRU feed's water "
                                   "(<i>isru_propellant_kg</i> times the "
                                   "feed ratio): anything left is the hold's "
                                   "water, baked only with the term on.  "
                                   "Where nothing is left both readings bake "
                                   "the same nothing"),
        "model_tank_mass": (C["tank_frac"] > 0.0, "<i>tank_mass_frac</i> on "
                            "the row"),
        "model_eclipse_power": (C["oversize"] != 1.0,
                                "<i>array_oversize_factor</i> on the row"),
        "model_low_thrust_time": (C["electric"], "<i>ep_thrust_yr</i> on the "
                                  "row: positive means an electric stage was "
                                  "sized"),
        "model_rig_trip_limit": (C["rig_trip_limit"], "<i>trips_per_ship</i> "
                                 "on the row: above Module 3's own maximum "
                                 "means the duty-cycle cap was not applied"),
        "model_isru_processing": (C["isru_processing"], "<i>isru_plant_kg</i> "
                                  "on the row: a charged ISRU plant is always "
                                  "positive.  Zero or absent (before calc "
                                  "1.32.0) is derived with no plant, which is "
                                  "what that run flew either way"),
        "isru_processing_usd_per_kg": (C["isru_opex"], C["isru_opex_how"]),
        # calc 1.47.0: each term adds a column, and an older row's run flew
        # without it whatever this process's config says.
        "separate_ep_units": (C["ep_units"], "on only where the row carries "
                              "<i>ep_return_unit_kg</i> (calc 1.47.0 and "
                              "later) and the config allows it; that column "
                              "is compared"),
        "search_ep_layout": (C["ep_search"], "the row's calc stamp, %s: the "
                             "flag dates from calc 1.50.0, and from it this "
                             "process's config is read" % terms["stamp"]),
        "finish_settle_repairs": (C["finish_repairs"], "the row's calc stamp, "
                                  "%s: the flag dates from calc 1.50.0, and "
                                  "from it this process's config is read"
                                  % terms["stamp"]),
        "scale_tps_with_entry_speed": (C["tps_scaled"], "on only where the "
                                       "row carries <i>tps_frac</i> (calc "
                                       "1.47.0 and later) and the config "
                                       "allows it; that column is compared"),
        "carry_ep_home": (C["carry_ep_home"], "the row's calc stamp, %s: "
                          "the flag dates from calc 1.39.0, and from it this "
                          "process's config is read, which "
                          "<i>ep_return_unit_kg</i> holds to the run where "
                          "the row carries it" % terms["stamp"]),
    }
    # calc v1.45.0: no column settles these, so the row's stamp does.
    for flag in GR_FLAGS:
        out[flag] = (C["gr"][flag], "the row's calc stamp, %s: before 1.45.0 "
                     "the default was off, and from it this process's config "
                     "is read, which the compared columns hold to the run"
                     % terms["stamp"])
    if C["cfg"].max_mining_fraction == 0.05 and C.get("mining_old_default"):
        out["max_mining_fraction"] = (
            0.05, "the row's calc stamp, %s: before 1.23.0 the default was "
            "0.05, and this derivation takes the run's default rather than "
            "this process's" % terms["stamp"])
    if terms["surplus_frac"] > 0.0:
        out["surplus_price_fraction"] = (
            terms["surplus_frac"], "this process's config, clamped to [0, 1]: "
            "a mass does not carry the price it fetched, so the fraction is "
            "not recoverable from the row; the compared columns "
            "<i>surplus_payload_kg</i> and <i>market_clearing_fraction</i> "
            "hold it to the run")
    if not terms["searched"]:
        out["nre_amortization_missions"] = (
            terms["n_fixed"], "<i>programme_missions</i> on the row: with the "
            "search off the programme is this fixed size")
    return out


def _rig_life_modelled(row):
    """Whether the run bounded the rig's life at all.

    ⚠️  WRITTEN OUT RATHER THAN `float(row.get(col) or 1) > 0`, because 0.0 is
    FALSY and that spelling reads "the calendar cap is zero" as "the column is
    absent" -- the guard failing open on precisely the row it exists to refuse.
    An absent column means a row too old to report it, which is a modelled rig.
    """
    if "rig_trips_calendar_cap" not in row:
        return True
    value = row["rig_trips_calendar_cap"]
    return bool(pd.isna(value)) or float(value) > 0


def row_destination(row):
    """Where the row being documented was delivering.

    Off the ROW, and off the live config only when the row predates the column.
    Everything destination-shaped keys on this: the return legs, the Stage 2
    prices and their market ceilings, the launch-window phasing, and three cost
    lines.  One answer, read once, so those cannot disagree with each other --
    which is exactly what they did until 2026-09-14.
    """
    import master
    if "delivery_destination" in row and not pd.isna(row["delivery_destination"]):
        return str(row["delivery_destination"])
    return str(master.CALC_CONFIG.delivery_destination)


# One entry, keyed on the file's identity rather than on its name: the default
# path asks for the same catalog twice, once to rank the sources and once to
# fetch the subject, and a full-catalog cell is 1.1 GB.
_WINNER_CACHE = {}


def run_winner(path, designation=None):
    """The best row of a Stage 4 output catalog, or a named one, with provenance.

    🚨  `--designation` USED TO READ THE FILE ITSELF, AND SO GOT A ROW
    WITH NO PROVENANCE ON IT.  Three things are properties of the FILE rather
    than of the row -- the evaluable population, its size, and whether the run
    had beneficiation on -- and `main` fetched a named row with a bare
    `read_csv`, which attaches none of them.  `run_setting` then fell through
    its file source to its LAST resort, the live config, whose
    `use_beneficiation` is True: so a named row out of a RAW catalog was
    derived against the beneficiated purity bound.  Measured on 2005 TH50 of
    `earth_surface__raw__search-on`, `best_phase_usd_per_kg` came out 5.28x
    the row's, and the page also told the reader the best case beat a
    population of zero.

    ⚠️  IT IS THE SAME DEFECT CLAUDE.md RECORDS FOR THE SURPLUS TIER -- a
    reader inferring a run from the live config -- in the one path that
    bypassed the machinery built to stop it.  The remedy is this repo's "one
    definition with two readers": the row is picked HERE either way, so
    whatever is attached to the winner is attached to a named row too and a
    caller cannot get one without the other.  It also removes a second read of
    a file this function had already loaded.

    🚨  READ ONCE PER FILE.  `candidate_sources` asks for the live
    catalog's best case in order to rank the sources, and then `main` asks the
    same question of the same file to get its subject: two pandas reads of
    1.1 GB to answer one question, which was most of the wall clock of a
    default run.  The memo is keyed on path, size and mtime, so a catalog
    rewritten between two calls in one process is read again rather than
    answered from a stale frame.

    ⚠️  NOT the first row.  The file is sorted by `profit_usd` descending and
    the project ranks on `total_cost_usd / gross_value_usd`; those are
    different questions, and README says so where it documents the column
    order.  The best CASE is the lowest ratio.
    """
    if not os.path.exists(path):
        sys.exit("no catalog at %s\nRun Stage 4 first, or pass --cell to "
                 "document an archived campaign cell instead." % path)
    stat = os.stat(path)
    key = (os.path.abspath(path), stat.st_size, stat.st_mtime_ns,
           designation)
    if key in _WINNER_CACHE:
        return _WINNER_CACHE[key]
    frame = read_exact(path, dtype={"designation": str})
    if not len(frame):
        sys.exit("%s has no rows" % path)
    usable = frame[frame["gross_value_usd"] > 0]
    if not len(usable):
        sys.exit("%s has no row with positive gross value" % path)
    if designation is None:
        ratio = usable["total_cost_usd"] / usable["gross_value_usd"]
        row = usable.loc[ratio.idxmin()]
    else:
        hit = frame[frame["designation"] == designation]
        if not len(hit):
            sys.exit("%s is not in %s" % (designation, path))
        row = hit.iloc[0]
    # Carried on the row rather than returned separately, so no caller's
    # signature changes and nothing has to remember to thread it.  "The best
    # case" is not a measurement until the page says what it beat.
    row.attrs["population"] = int(len(usable))
    row.attrs["rows"] = int(len(frame))
    row.attrs["source"] = os.path.basename(path)
    row.attrs["path"] = os.path.abspath(path)
    # ✅  THE FILE ANSWERS WHAT THE ROW CANNOT.  A run's `use_beneficiation`
    # is invisible in a row that declined to concentrate -- see `run_setting`
    # -- but a RAW run's catalog contains no concentrating row at all, and a
    # beneficiated one is mostly concentrating rows.  That is a property of the
    # file rather than of the row, and it costs nothing here because the frame
    # is already in memory.
    row.attrs["run_beneficiated"] = bool(frame["beneficiation"].astype(str)
                                         .str.lower().isin(["true", "1"]).any())
    _WINNER_CACHE[key] = row
    return row


def row_shape(archived):
    """The architecture axes a row carries, as the renderer branches on them.

    ONE DEFINITION WITH TWO READERS.  `context` needs it to decide what this
    cascade can express and the renderer branches its prose on it; `--sweep`
    needs the same answer about rows it has not derived yet, to find a covering
    set.  Two copies of "what shape is this mission" is the defect this repo
    catalogues first, so there is one and both call it.

    Every value is read off the ROW.  See `terms_in_force` for the same
    argument about the cost terms, and `row_destination` for the destination.
    """
    return dict(beneficiated=bool(archived["beneficiation"]),
                aero=bool(archived["aerocapture_return"]),
                isru=bool(archived["isru_return"]),
                power=str(archived["power_source"]),
                apsis=str(archived["rendezvous_apsis"]),
                # 🚨  TWO DIFFERENT QUESTIONS, AND ONLY ONE OF THEM IS THE
                # PROPELLANT.  A delta-v penalty above 1 marks an electric
                # row and is applied to the legs UNCONDITIONALLY, but whether
                # an electric STAGE is sized for it is `model_low_thrust_time`
                # as well.  With that flag off the model charges the penalty
                # and flies no array, no PPU and no thruster, and there is no
                # thrust-time floor on the duration.  `ep_thrust_yr` is the
                # model's own answer to "was a stage sized", so it is read
                # rather than re-derived from the propellant row.
                penalised=float(archived["dv_penalty_factor"]) > 1.0,
                electric=(float(archived["ep_thrust_yr"]) > 0.0
                          if "ep_thrust_yr" in archived
                          and not pd.isna(archived["ep_thrust_yr"])
                          else float(archived["dv_penalty_factor"]) > 1.0))


def archived_winner(cell, designation):
    """The winner's full row out of a gzipped cell archive.

    Streamed and matched on the raw line, because the archive is 350-500 MB
    compressed and is NOT sorted by the objective: the first row of
    `cislunar__benef__search-on` scores 1,266x.  Reading it with pandas costs
    several GB to answer one question about one row.
    """
    path = os.path.join(CAMP, "cells", "%s.csv.gz" % cell)
    if not os.path.exists(path):
        sys.exit("missing cell archive: %s\n"
                 "campaign/cells/ is gitignored; re-run the cell or copy it in."
                 % path)
    needle = "%s," % designation
    hits, total = [], 0
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        header = fh.readline()
        for line in fh:
            total += 1
            if needle in line:
                hits.append(line)
    frame = read_exact(_lines(header, hits), dtype={"designation": str})
    frame = frame[frame["designation"] == designation]
    if len(frame) != 1:
        sys.exit("expected one row for %s in %s, found %d"
                 % (designation, cell, len(frame)))
    row = frame.iloc[0]
    # Counted while streaming, which costs nothing: the loop above already
    # touches every line.  An archived cell holds evaluable rows only, so this
    # is the evaluable population and not the catalog.
    row.attrs["population"] = total
    row.attrs["rows"] = total
    row.attrs["source"] = os.path.basename(path)
    row.attrs["path"] = os.path.abspath(path)
    return row


def catalog_body(designation):
    """The Stage 1 catalog row for one body, streamed out of the full catalog CSV.

    🚨  `designation` IS READ AS A STRING, EXPLICITLY.  A numbered asteroid's
    designation looks like an integer, so when every line this streams back
    happens to be a numbered one, `read_csv` infers `int64` for the column and
    the `== "69260"` below matches nothing -- "expected one row, found 0" on a
    body that is right there.  It is the dtype-inferred-from-the-data trap this
    repo catalogues: it works on a slice containing one provisional
    designation and fails on a slice that does not.
    """
    return catalog_bodies([designation])[designation]


def catalog_bodies(designations, path=None, missing_ok=False):
    """The Stage 1 rows for SEVERAL bodies, in one pass over the full catalog CSV.

    🚨  A PASS PER BODY IS THE COST THAT DECIDES WHETHER A SWEEP IS AFFORDABLE.
    One document reads one body and the pass is the price of admission; a
    covering sweep reads eight, and eight passes over gigabytes is most of the
    run.  The file is streamed once and every needle is matched against the
    same line, which costs no more than the first body did.

    `catalog_body` is this with one designation, kept because a single lookup
    reads better at the call sites and because its docstring carries the dtype
    trap that applies to both.
    """
    path = path or os.path.join(ROOT, "asteroid_pipeline", "asteroid_catalog.csv")
    if not os.path.exists(path):
        sys.exit("missing %s; run_pipeline.py --check-inputs explains this" % path)
    wanted = [(str(d), "%s," % str(d)) for d in dict.fromkeys(designations)]
    hits = []
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        header = fh.readline()
        for line in fh:
            for _d, needle in wanted:
                if needle in line:
                    hits.append(line)
                    break
    # ⚠️  PARSED AS STAGE 4 PARSES IT, NOT AS A COMPARISON DOES.  The model
    # reads this file with `pd.read_csv(path, low_memory=False)`, whose C
    # parser can land a long decimal one unit in the last place from the
    # round-trip reading; the run spent ITS float.  `read_exact` is for the
    # archived row the page is compared with, which is the model's output.
    frame = pd.read_csv(_lines(header, hits), dtype={"designation": str},
                        low_memory=False)
    out = {}
    for des, _needle in wanted:
        hit = frame[frame["designation"] == des]
        if len(hit) != 1:
            if missing_ok:
                out[des] = None
                continue
            sys.exit("expected one catalog row for %s, found %d"
                     % (des, len(hit)))
        out[des] = hit.iloc[0]
    return out


# 🚨  THE CATALOG BUILD A RUN READ IS ON DISK FOR MOST RUNS, AND THE ROW ALONE
# CANNOT STAND IN FOR IT.  `body_as_the_run_read_it` takes the columns a row
# carries off the row, but a row carries fifteen of the body's columns and
# not its phase list: the calc 1.26.0 geo, leo and mars_surface cells and the
# 1.27.0 lunar_surface cell ran on `data-2026-09-29c`, whose X-complex and
# D-type phases carried the carbon AsteroidCatalog 1.10.0 later cut (Tagish
# Lake's 4.1 wt%), so their `bulk_value_usd_per_kg` came out 4.8e-5 to 6.3%
# off with every other column exact, and a 2026-09 mars_orbit body whose
# elements moved missed 40 columns.  Every catalog this repository replaced
# was kept: `asteroid_pipeline/_inputs_backup_<date>*` holds the build in
# force until <date>, as the CSV Stage 4 read or as the release's own parquet
# beside its manifest, which names the sha256 that parquet must have.  A run
# reads the build whose time in force covers its `catalog_date`, the newest
# first on a day two share, and only if the body there agrees with every
# body column the row recorded; otherwise the installed catalog and the row's
# columns, as before, and the page says the build is not on disk.
_BUILDS = {}


def _csv_build_date(path):
    """The `catalog_date` Stage 1 stamped into a catalog CSV, off its first row."""
    with open(path, encoding="utf-8", errors="replace") as fh:
        rows = list(csv.reader([fh.readline(), fh.readline()]))
    head, first = rows[0], rows[1]
    return first[head.index("catalog_date")] if "catalog_date" in head else None


def _parquet_matches(path, manifest):
    """Whether `path` is the bytes its release's manifest names."""
    import hashlib
    want = ((manifest.get("files") or {}).get("asteroid_catalog.parquet")
            or {}).get("sha256")
    if not want:
        return False
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            digest.update(chunk)
    return digest.hexdigest() == want


def catalog_builds():
    """[(path, built, until, label)]: every replaced Stage 1 build kept on
    disk, oldest first.  `built` is the build's own `catalog_date`, `until`
    the day the backup that holds it was taken, when the next one replaced
    it.  Two backups of one build keep the later day."""
    if "all" in _BUILDS:
        return _BUILDS["all"]
    import glob
    base = os.path.join(ROOT, "asteroid_pipeline")
    found = {}
    for folder in sorted(glob.glob(os.path.join(base, "_inputs_backup_*"))):
        day = re.match(r"_inputs_backup_(\d{4}-\d{2}-\d{2})",
                       os.path.basename(folder))
        if not day:
            continue
        manifest = {}
        man = os.path.join(folder, "catalog_manifest.json")
        if os.path.exists(man):
            with open(man, encoding="utf-8") as fh:
                manifest = json.load(fh)
        table = os.path.join(folder, "asteroid_catalog.csv")
        parquet = os.path.join(folder, "asteroid_catalog.parquet")
        if os.path.exists(table):
            path, built = table, _csv_build_date(table)
        elif os.path.exists(parquet) and manifest:
            if not _parquet_matches(parquet, manifest):
                sys.exit("%s is not the parquet its manifest names (sha256 "
                         "differs); remove it or restore the release's "
                         "bytes" % parquet)
            path, built = parquet, manifest.get("catalog_date")
        else:
            continue
        if not built:
            continue
        label = (manifest.get("release_tag")
                 if manifest.get("catalog_date") == built else None) \
            or "the %s build" % built
        held = found.get(built)
        if held is None or day.group(1) > held[2]:
            found[built] = (path, built, day.group(1), label)
    _BUILDS["all"] = sorted(found.values(), key=lambda b: b[1])
    return _BUILDS["all"]


def build_body(path, designation):
    """One body out of a kept build, parsed as Stage 4 parses its CSV, or
    None when the build has no such body.  A release's parquet holds the
    frame the CSV was written from, so the row is written out and read back
    through `read_csv` as Stage 4 read the CSV."""
    if path.endswith(".csv"):
        return catalog_bodies([designation], path, missing_ok=True)[designation]
    import io
    frame = pd.read_parquet(path, filters=[("designation", "==",
                                             str(designation))])
    if len(frame) != 1:
        return None
    back = pd.read_csv(io.StringIO(frame.to_csv(index=False)),
                       dtype={"designation": str}, low_memory=False)
    return back.iloc[0]


def body_agrees(archived, body):
    """Whether every body column the row recorded is this body's, exactly."""
    for col in archived.index:
        if col in _NOT_BODY or col not in body.index:
            continue
        value, held = archived[col], body[col]
        if value is None or (not isinstance(value, str) and pd.isna(value)):
            continue
        if isinstance(value, str) or isinstance(held, str):
            if str(held) != str(value):
                return False
        elif pd.isna(held) or float(held) != float(value):
            return False
    return True


def run_catalog(archived, designation):
    """(body, path, label) out of the build this row's run read, when the
    installed catalog postdates the run and that build is kept; else None."""
    manifest = os.path.join(ROOT, "asteroid_pipeline", "catalog_manifest.json")
    if (archived is None or not os.path.exists(manifest)
            or run_could_read(archived, manifest)):
        return None
    day = archived.get("catalog_date")
    if day is None or pd.isna(day):
        return None
    day = str(day)
    for path, built, until, label in reversed(catalog_builds()):
        if not built <= day <= until:
            continue
        body = build_body(path, designation)
        if body is not None and body_agrees(archived, body):
            return body, path, label
    return None


def _lines(header, rows):
    """A file-like over a header plus some matched lines, for `read_csv`."""
    import io
    return io.StringIO(header + "".join(rows))


def _table_date(path):
    """The `catalog_date` a stage stamped into a table, or None.

    A CSV carries it on every row; Stage 1's `catalog_manifest.json` carries it
    once, as the release's build date.
    """
    if path.endswith(".json"):
        try:
            with open(path, encoding="utf-8") as fh:
                return json.load(fh).get("catalog_date")
        except (OSError, ValueError):
            return None
    try:
        head = pd.read_csv(path, nrows=1)
    except (OSError, ValueError):
        return None
    if "catalog_date" not in head or pd.isna(head["catalog_date"].iloc[0]):
        return None
    return str(head["catalog_date"].iloc[0])


# 🚨  A RELEASE IS DATED BY ITS QUOTES, AND A RUN READS IT FROM ITS PIN.
# Since master v1.59.0 Stage 2's tables come from a published price release and
# Stage 3's are built from a recorded fuel snapshot, and both stamp the day the
# QUOTES were recorded as `catalog_date`, not the day the tables reached a run.
# master v1.75.0 republished the same `metals-2026-10-07` closes as
# `prices-2026-11-12` and rebuilt Stage 3 at spacecost v0.17.1 from the same
# `fuel-2026-10-17` snapshot, so the old and new tables carried one date and an
# archived 2026-10-31 row derived against the new ones (13 of 94 quantities
# DIFFERed).  The date a table became readable is the later of its own date
# and the day this repository first installed it, which these registers hold:
# a price release by its tag, live Stage 3 tables by the data contract they
# are stamped with (frozen sets under campaign/stage3/ keep their own dates).
# An installed release or live stamp that is not listed is a refusal, so the
# next repin cannot forget its line.
#
# ⚠️  A FROZEN STAGE 3 SET IS DATED BY ITS STAMP TOO.  master v1.86.0 froze
# the spacecost v0.17.1 tables as `campaign/stage3/spacecost-0.17.1/`, built
# from the same `fuel-2026-10-17` snapshot as `spacecost-0.14.0/`, so the two
# carry one `catalog_date` and a row from between the repins would have taken
# whichever sorts last.  A frozen set whose stamp is listed here is dated by
# the day that stamp came into force; an unlisted one keeps its own date.
PRICE_RELEASE_IN_FORCE = {
    "prices-2026-10-07": "2026-10-26",   # master v1.59.0
    "prices-2026-11-12": "2026-11-12",   # master v1.75.0
    "prices-2026-11-20": "2026-11-20",   # master v1.86.0
    "prices-2026-12-02b": "2026-12-08",  # master v1.89.0
}
TRANSPORT_STAMP_IN_FORCE = {
    "1.26.1": "2026-11-12",              # master v1.75.0, spacecost v0.17.1
    "1.28.0": "2026-11-20",              # master v1.86.0, spacecost v0.19.0
    "1.31.1": "2026-12-08",              # master v1.89.0, spacecost v0.23.0
    "1.32.0": "2026-12-22",              # master v1.100.0, spacecost v0.24.0
}


def _price_release_of(path):
    """The price release tag a Stage 2 table came from, or None.

    A table in the release cache sits under `<subdir>/<tag>/`; the live table
    is named by the manifest Stage 2 writes beside it.
    """
    import master
    cfg = master.MINERAL_CONFIG
    parent = os.path.basename(os.path.dirname(os.path.abspath(path)))
    grand = os.path.basename(os.path.dirname(os.path.dirname(os.path.abspath(path))))
    if grand == cfg.subdir and parent.startswith("prices-"):
        return parent
    if os.path.basename(path) == master.CALC_CONFIG.mineral_catalog_file:
        manifest = os.path.join(os.path.dirname(os.path.abspath(path)),
                                cfg.manifest_filename)
        try:
            with open(manifest, encoding="utf-8") as fh:
                return json.load(fh).get("release_tag")
        except (OSError, ValueError):
            return None
    return None


def _effective_date(path):
    """The first day a run could have read this table; see the registers above."""
    date = _table_date(path)
    live_stage3 = os.path.join(ROOT, "asteroid_pipeline",
                               _master_calc_config().transportation_subdir)
    if os.path.abspath(os.path.dirname(path)) == os.path.abspath(live_stage3):
        stamp = _table_stamp(path)[0]
        if stamp not in TRANSPORT_STAMP_IN_FORCE:
            sys.exit("the live Stage 3 tables are stamped %s, which "
                     "TRANSPORT_STAMP_IN_FORCE does not list.\n  Add the day "
                     "this repository first ran on them." % stamp)
        pinned = TRANSPORT_STAMP_IN_FORCE[stamp]
    elif _is_frozen_stage3_set(path):
        stamp = _table_stamp(path)[0]
        if stamp not in TRANSPORT_STAMP_IN_FORCE:
            return date
        pinned = TRANSPORT_STAMP_IN_FORCE[stamp]
    else:
        tag = _price_release_of(path) if path.endswith(".csv") else None
        if tag is None:
            return date
        if tag not in PRICE_RELEASE_IN_FORCE:
            sys.exit("price release %s is installed and PRICE_RELEASE_IN_FORCE "
                     "does not list it.\n  Add the day this repository first "
                     "pinned it." % tag)
        pinned = PRICE_RELEASE_IN_FORCE[tag]
    return pinned if date is None else max(date, pinned)


def _is_frozen_stage3_set(path):
    """True for a table in a `campaign/stage3/spacecost-*/` frozen set."""
    folder = os.path.dirname(os.path.abspath(path))
    return (os.path.basename(folder).startswith("spacecost-")
            and os.path.dirname(folder) == os.path.abspath(os.path.join(CAMP, "stage3")))


def _master_calc_config():
    """`master.CALC_CONFIG`, imported where it is needed."""
    import master
    return master.CALC_CONFIG


def _table_stamp(path):
    """`(pipeline_version, catalog_date)` a stage stamped into a table, or Nones."""
    try:
        head = pd.read_csv(path, nrows=1)
    except (OSError, ValueError):
        return None, None
    def cell(col):
        """The first row's value in `col` as text, or None if absent or blank."""
        if col not in head or pd.isna(head[col].iloc[0]):
            return None
        return str(head[col].iloc[0])
    return cell("pipeline_version"), cell("catalog_date")


def input_provenance(archived, manifest, minerals_path, minerals_from,
                     tdir, transport_from, vehicles_file):
    """Which catalog and which tables this page was priced from, in words.

    🚨  THE PAGE NAMED THE CODE AND NOT THE DATA, AND THE DATA IS WHAT MOVED.
    Both documents printed the calc stamp and the verification sheet the
    spacecost PIN, read out of `requirements.txt`; neither said which catalog
    the body came from.  The 2026-09-30 default cell found that the catalog's
    1.5.0 correction moved the median cislunar body by a third, more than
    every calc release since 1.22.0, so a page that does not name its catalog
    leaves out the input most likely to explain it.  And the pin describes
    THIS checkout, not the run: an archived 0.3.x cell would have been
    labelled v0.5.0.

    Each line is derived from the file the derivation actually read: the
    tables' own stamps, and Stage 1's manifest through `run_could_read`, so a
    row older than the installed release says so instead of borrowing its
    name.
    """
    rows = []
    if os.path.exists(manifest):
        with open(manifest, encoding="utf-8") as fh:
            m = json.load(fh)
        tag = m.get("release_tag", "?")
        if run_could_read(archived, manifest):
            rows.append(("Stage 1 catalog", "%s (data contract %s)"
                         % (tag, m.get("pipeline_version", "?"))))
        else:
            rows.append(("Stage 1 catalog", "an earlier release than %s, "
                         "which was installed after this run ended; the "
                         "body is read from %s" % (tag, tag)))
    for label, path, src, module in (
            ("Stage 2 table", minerals_path, minerals_from, "mineral_value"),
            ("Stage 3 tables", os.path.join(tdir, vehicles_file),
             transport_from, "transportation")):
        ver, date = _table_stamp(path)
        stamped = "%s %s, written %s" % (module, ver or "?", date or "?")
        # A frozen set is labelled by its directory, which for Stage 2 is
        # the stamp just printed: "mineral_value 1.12.0 ... frozen
        # mineral_value 1.12.0" said one version twice.
        where, _sep, frozen = src.partition(", frozen ")
        if frozen:
            rows.append((label, "%s, frozen in %s%s" % (
                stamped, where, "" if frozen == "%s %s" % (module, ver)
                else " (%s)" % frozen)))
        else:
            rows.append((label, "%s: %s" % (stamped, src)))
    return rows


def run_could_read(archived, path):
    """False when the row's run finished before this table was written.

    🚨  A LIVE TABLE IS ONLY EVIDENCE ABOUT A RUN THAT COULD HAVE READ IT.
    Until 2026-09-24 the live Stage 2 and Stage 3 tables were the ones every
    archived cell had been priced on, so "the live table, when it is for the
    right destination" was right by luck.  Adopting spacecost v0.4.0 rebuilt
    both, and from then on every archived cell was being derived against
    prices and a launch table it never saw: the pricing-model choice follows
    the TABLE's stamp, so nothing refused, and the page simply stopped being
    about the run it named.

    ✅  Causality answers it without looking at the answer.  A Stage 4 row
    carries the date its run ended (`catalog_date`), and a stage table carries
    the date it was written; a run cannot have read a file written after it
    finished.  Equal dates are ambiguous and are read as "could have", which is
    the old behaviour, and the compared columns remain the guard there.
    """
    row_date = archived.get("catalog_date") if archived is not None else None
    table_date = _effective_date(path)
    if row_date is None or pd.isna(row_date) or table_date is None:
        return True
    return str(row_date) >= table_date


# 🚨  WHERE A DATE CANNOT SAY WHICH TABLE A RUN READ, THE RUN'S RECORD DOES.
# A table carries the DATE it was written and no time, so a run that ended at
# 05:12 and a table re-priced that afternoon share one, and `run_could_read`
# reads an equal date as "could have" -- picking the newer table.  The
# lunar_surface calc 1.27.0 cell is that case: it ran 2026-10-06 01:29-05:12
# on mineral_value 1.12.2 and spacecost 0.5.0 (versions.md, "The full
# `lunar_surface` cell at this release"), and 1.13.0 and spacecost 0.6.0 were
# frozen the same day, so 2021 CX5 derived against them and DIFFERed by 1e-6 on
# every price.  Keyed by the archive's file name, since that is what a page
# names as its source; the dates still decide every row not listed here.
RUN_INPUTS = {
    "lunar_surface__benef__search-on__calc-1.27.0__spacecost-0.5.0.csv.gz":
        ("mineral_value-1.12.2", "spacecost-0.5.0"),
}


def recorded_inputs(archived):
    """(Stage 2 set, Stage 3 set) the run's own record names, or None."""
    attrs = getattr(archived, "attrs", None) or {}
    return RUN_INPUTS.get(attrs.get("source"))


def mineral_catalog_for(dest, archived=None):
    """The Stage 2 catalog priced for `dest`, and a note saying where it came from.

    🚨  A STAGE 2 CATALOG IS PRICED FOR ONE DESTINATION AND IS WRONG FOR EVERY
    OTHER, which is the same trap `preflight()` refuses a run over, arriving
    here from the other side.  Both halves of the file are destination-
    specific: `delivered_value_usd_per_kg` is what a kilogram fetches THERE,
    and `annual_market_kg` is ROUTED, so a commodity flown home is bounded by
    world production while the same commodity sold at a depot is bounded by
    that depot's import budget.  Reading the live catalog for an archived
    `geo` cell would price martian-depot ore at cislunar rates and bound it
    against cislunar ceilings, and nothing would raise.

    The live catalog is used when it says it is the right one AND the row's
    run could have read it (see `run_could_read`), because that is the normal
    case for "the run I just did".  Otherwise the campaign's frozen
    per-destination catalogs are the authority, and they are the ones the
    archived cells were actually measured against.  A destination with neither
    is a refusal rather than a substitution.
    """
    import master
    rec = recorded_inputs(archived)
    if rec:
        path = os.path.join(CAMP, "stage2", rec[0],
                            "mineral_value_catalog.%s.csv" % dest)
        if os.path.exists(path):
            return path, ("campaign/stage2/%s, the table this run's record "
                          "names" % rec[0])
    live = os.path.join(ROOT, "asteroid_pipeline",
                        master.CALC_CONFIG.mineral_catalog_file)
    if os.path.exists(live):
        head = pd.read_csv(live, nrows=1)
        if ("delivery_destination" in head
                and str(head["delivery_destination"].iloc[0]) == dest
                and run_could_read(archived, live)):
            return live, "the live Stage 2 catalog"
    # ✅  MORE THAN ONE FROZEN EPOCH, as Stage 3 has (`transport_tables_for`).
    # `campaign/stage2/` itself is the 2026-09-09 campaign set; each
    # `mineral_value-*` subdirectory is a later table frozen before the Stage 2
    # re-run that replaced it (`mineral_value-1.10.0/`, frozen 2026-09-29 when
    # 1.11.0 re-priced the live table).  A row reads the NEWEST set its run
    # could have read, and a row older than every set the oldest.
    root = os.path.join(CAMP, "stage2")
    name = "mineral_value_catalog.%s.csv" % dest
    sets = [(os.path.join(root, name), "campaign/stage2, frozen 2026-09-09")]
    if os.path.isdir(root):
        for sub in sorted(os.listdir(root)):
            if sub.startswith("mineral_value-"):
                sets.append((os.path.join(root, sub, name),
                             "campaign/stage2/%s, frozen %s"
                             % (sub, sub.replace("-", " "))))
    # ✅  AND THE PRICE RELEASES.  Since master v1.59.0 Stage 2 installs a
    # published spacevalue release and caches all of it, every destination,
    # under asteroid_pipeline/<subdir>/<tag>/.  A release is the same bytes on
    # every host, so a cached one is as good an authority as a frozen set.
    # Appended after the frozen sets so that, at an equal date, the release
    # wins: `prices-2026-10-07` and `mineral_value-1.15.0` are the same prices
    # under two stamps, and the release is what a run since then installed.
    cache = os.path.join(ROOT, "asteroid_pipeline", master.MINERAL_CONFIG.subdir)
    if os.path.isdir(cache):
        for tag in sorted(os.listdir(cache)):
            sets.append((os.path.join(cache, tag, name),
                         "price release %s" % tag))
    sets = [(p, label, _effective_date(p)) for p, label in sets if os.path.exists(p)]
    if sets:
        sets.sort(key=lambda st: st[2] or "")
        readable = [st for st in sets if run_could_read(archived, st[0])]
        # 🚨  A ROW OLDER THAN EVERY TABLE IS A REFUSAL, NOT THE OLDEST TABLE.
        # Stage 3 falls back to its oldest set on purpose (that set's date is
        # a refetch after the runs that read it); Stage 2's oldest set is the
        # 2026-09-09 pricing, and a 2026-08 campaign row priced at 2026-08-23
        # quotes that no file here keeps.  Falling back derived those rows'
        # revenue at the wrong epoch, 0.9% to 43% off, and named the table as
        # though the run had read it.
        if not readable:
            sys.exit("no Stage 2 table on disk is one this row's run could "
                     "have read.\n  the row's run ended %s; the oldest table "
                     "priced for %r was written %s (%s).\n  The prices it "
                     "sold at are not kept anywhere, so no derivation of it "
                     "can reproduce its revenue."
                     % (archived.get("catalog_date"), dest, sets[0][2],
                        sets[0][1]))
        chosen = readable[-1]
        return chosen[0], chosen[1]
    frozen = os.path.join(root, name)
    sys.exit("no Stage 2 catalog priced for %r.\n"
             "  the live catalog is priced for another destination, or was "
             "written after this run,\n  and there is no frozen one at\n  %s\n"
             "Run Stage 2 for that destination, or document a cell whose "
             "prices are on disk." % (dest, frozen))


def transport_tables_for(archived=None):
    """The directory holding the Module 3 tables this row's run read.

    ⚠️  THE HALF CLAUDE.md SAID NOTHING COVERED.  The Stage 3 tables are not
    per destination, so they never needed choosing -- until spacecost v0.4.0
    re-audited the launch table and Falcon Heavy (reusable side cores), the
    commonest vehicle in the campaign, went from 57 t to LEO to 30 t.  A run
    older than the live tables is derived against `campaign/stage3/`, the
    spacecost 0.3.x vehicles, propellants and ops the campaign flew; see
    `run_could_read`.  Three propellant prices in that set are the 2026-09-17
    refetch, which does not matter: the outbound price is recovered from the
    row anyway (`run_propellant_price`).

    ✅  AND THERE IS MORE THAN ONE FROZEN SET NOW, KEYED BY WHEN IT WAS
    WRITTEN.  `campaign/stage3/` itself is the 0.3.x epoch; each
    `spacecost-*` subdirectory is a later one (`spacecost-0.4.0/`, frozen when
    spacecost v0.5.0 was adopted on disk on 2026-09-28).  A row reads the NEWEST set its
    run could have read, which is the one that was live while it ran.  A row
    older than every set falls back to the oldest, which is what the 2026-09
    campaign cells need: their 0.3.x set carries the 2026-09-17 refetch date,
    after they ended.
    """
    import master
    cfg = master.CALC_CONFIG
    rec = recorded_inputs(archived)
    if rec and os.path.exists(os.path.join(CAMP, "stage3", rec[1],
                                           cfg.launch_vehicles_file)):
        return (os.path.join(CAMP, "stage3", rec[1]),
                "campaign/stage3/%s, the tables this run's record names"
                % rec[1])
    live = os.path.join(ROOT, "asteroid_pipeline", cfg.transportation_subdir)
    if run_could_read(archived, os.path.join(live, cfg.launch_vehicles_file)):
        return live, "the live Stage 3 tables"
    root = os.path.join(CAMP, "stage3")
    sets = [(root, "campaign/stage3, frozen spacecost 0.3.x")]
    if os.path.isdir(root):
        for sub in sorted(os.listdir(root)):
            if sub.startswith("spacecost-"):
                sets.append((os.path.join(root, sub),
                             "campaign/stage3/%s, frozen %s"
                             % (sub, sub.replace("-", " "))))
    sets = [(d, label, _effective_date(os.path.join(d, cfg.launch_vehicles_file)))
            for d, label in sets
            if os.path.exists(os.path.join(d, cfg.launch_vehicles_file))]
    if not sets:
        sys.exit("the live Stage 3 tables were written after this run ended, "
                 "and there is no frozen set under\n  %s" % root)
    sets.sort(key=lambda s: s[2] or "")
    readable = [s for s in sets
                if run_could_read(archived,
                                  os.path.join(s[0], cfg.launch_vehicles_file))]
    chosen = readable[-1] if readable else sets[0]
    return chosen[0], chosen[1]


def reference_tables(dest, archived=None):
    """Module 2's mineral catalog and Module 3's four tables, as loaded.

    Read through `master`'s own loader so the dtypes and the list-column
    parsing are the pipeline's, not a second opinion about them.  The mineral
    catalog is chosen by DESTINATION; see `mineral_catalog_for`.  Both it and
    the Module 3 tables are chosen by what the ROW's run could have read; see
    `run_could_read`.
    """
    import master
    cfg = master.CALC_CONFIG
    cfg.input_dir = os.path.join(ROOT, "asteroid_pipeline")
    tdir, transport_from = transport_tables_for(archived)
    minerals_path, minerals_from = mineral_catalog_for(dest, archived)
    for what, src in (("Stage 2", minerals_from), ("Stage 3", transport_from)):
        if "frozen" in src:
            print("  %s     %s: this run ended before the live tables were "
                  "written" % (what, src))
    # ⚠️  STAGE 1'S KEPT BUILDS ARE CHOSEN PER BODY, in `build` (see
    # `run_catalog`): the build the run read where a backup keeps it and the
    # body there agrees with the row.  This says when the installed release
    # postdates the run, so a page read from it is known to be the fallback.
    manifest = os.path.join(cfg.input_dir, "catalog_manifest.json")
    if os.path.exists(manifest) and not run_could_read(archived, manifest):
        with open(manifest, encoding="utf-8") as fh:
            release = json.load(fh).get("release_tag", "?")
        print("  Stage 1     %s was installed after this run ended: the body "
              "comes from the build the run read where one is kept, else "
              "from it with the row's own body columns" % release)
    return {
        # The file each path dial names, as THIS page found it: chosen by the
        # row's provenance, which is not always where the config points.
        "files": {
            "input_dir": cfg.input_dir,
            "asteroid_catalog_file": os.path.join(
                ROOT, "asteroid_pipeline", "asteroid_catalog.csv"),
            "mineral_catalog_file": minerals_path,
            "transportation_subdir": tdir,
            "launch_vehicles_file": os.path.join(tdir, cfg.launch_vehicles_file),
            "propellants_file": os.path.join(tdir, cfg.propellants_file),
            "operational_costs_file": os.path.join(
                tdir, cfg.operational_costs_file),
        },
        "minerals_from": minerals_from,
        "transport_from": transport_from,
        "provenance": input_provenance(archived, manifest, minerals_path,
                                       minerals_from, tdir, transport_from,
                                       cfg.launch_vehicles_file),
        "minerals": master._load_csv(minerals_path, "M2"),
        "vehicles": master._load_csv(
            os.path.join(tdir, cfg.launch_vehicles_file), "M3 vehicles"),
        "propellants": master._load_csv(
            os.path.join(tdir, cfg.propellants_file), "M3 propellants"),
        "ops": master._load_csv(
            os.path.join(tdir, cfg.operational_costs_file), "M3 ops"),
    }


# ----------------------------------------------------------------- pricing
def _yield_blend(yields, price, kappa, rare):
    """sum of yield x (enrichment, on a rare metal) x element price.

    The same walk, in the same order, as `_mineral_implied_value` (spacevalue.cargo): an
    element with no price is skipped, which is also what a NaN quote is.
    """
    total = 0.0
    for element, fraction in yields.items():
        p = price.get(element)
        if p is None or not math.isfinite(float(p)):
            continue
        share = float(fraction)
        if element in rare:
            share *= kappa
        total += share * float(p)
    return total


# How each mineral's refining energy was formed on the last `phase_table`
# call, for the page to show it as arithmetic: filled by `_refining_wh`.
_HOW = {}


def _refining_wh(mineral, table_yields, kwh, here, price, kappa, rare):
    """(Wh per kg as it is, Wh per kg taken apart, gross blend, net blend).

    `_yield_terms` and `_phase_terms` (spacevalue.cargo), written out: a mineral taken
    apart pays its own breakdown energy when any of its elements is refined
    HERE, plus each such element's; an element shipped home is refined on
    Earth.  The blends walk the yields in the same order as the model.
    """
    as_is = kwh.get(mineral, 0.0) * 1000.0 if here.get(mineral) else 0.0
    raw = table_yields.get(mineral)
    own = json.loads(raw) if isinstance(raw, str) and raw.strip() else {}
    gross = net = element_wh = 0.0
    any_here = False
    _HOW[mineral] = {"as_is_kwh": kwh.get(mineral, 0.0) if here.get(mineral)
                     else 0.0, "own_kwh": 0.0, "terms": []}
    net_price = price["__net__"]
    for element, fraction in own.items():
        p = price.get(element)
        if p is None or not math.isfinite(float(p)):
            continue
        share = float(fraction)
        if element in rare:
            share *= kappa
        gross += share * float(p)
        n = net_price.get(element)
        net += share * (float(n) if n is not None and math.isfinite(float(n))
                        else float(p))
        if here.get(element):
            any_here = True
            element_wh += float(fraction) * kwh.get(element, 0.0) * 1000.0
            _HOW[mineral]["terms"].append((element, float(fraction),
                                           kwh.get(element, 0.0)))
    if not own or gross <= 0:
        return as_is, None, None, None
    _HOW[mineral]["own_kwh"] = kwh.get(mineral, 0.0) if any_here else 0.0
    apart = (kwh.get(mineral, 0.0) * 1000.0 if any_here else 0.0) + element_wh
    return as_is, apart, gross, net


# calc v1.26.0: the phases no process separates, merged into the one product
# they are sold as.  Filled by `merge_inseparable` per derivation: {product:
# [(member, fraction, $/kg)]}, so the page can show what the blend is made of.
_MERGED = {}


def merge_inseparable(phases, wh):
    """The phase list with calc's inseparable phases sold as one product.

    Written out here rather than called: the three Fe-Ni alloys of the
    detailed phases are one metal concentrate, keyed by the product calc's
    `_INSEPARABLE` names, at the fraction-weighted mean of their values, and
    the refinery spends their fraction-weighted mean energy.  Summed in the
    phases' own order, as calc sums them, so the blend is the same double.
    A phase not in the table is its own product and passes through.
    """
    import master
    _MERGED.clear()
    order, members = [], {}
    for name, frac, value in phases:
        product = master._INSEPARABLE.get(name, name)
        if product not in members:
            order.append(product)
            members[product] = []
        members[product].append((name, frac, value))
    out = []
    for product in order:
        group = members[product]
        if len(group) == 1:
            out.append(group[0])
            continue
        frac = sum_fv = sum_fw = 0.0
        for name, f, v in group:
            frac += f
            sum_fv += f * v
        for name, f, v in group:
            sum_fw += f * wh.get(name, 0.0)
        out.append((product, frac, sum_fv / frac))
        if wh:
            wh[product] = sum_fw / frac
        _MERGED[product] = group
    return out


def phase_table(body, minerals, phased=False):
    """[(phase, mass fraction, $/kg)] for one body, derived from Module 2.

    The four taxonomy fractions priced separately rather than blended, plus the
    residual.  Module 1's fractions sum to less than 1 and the remainder is
    undifferentiated rock, valued at the silicate quote and drawing the silicate
    ceiling; pricing it as silicates and bounding it as something else is the
    defect calc v1.21.2 closed.

    `nickel-iron` is the one phase whose price is not a row lookup: it is an
    alloy, so it is the yield-weighted sum of its elements with the body's own
    PGM enrichment on the rare metals.

    `phased` (calc v1.24.0) walks the body's MINERAL PHASES instead, and each
    is worth the better of two prices: its own Stage 2 row, the mineral used
    as it is, and its yield blend, the mineral taken apart.  The fourth value
    returned records both for every phase that has yields, so the page can
    show which way each one went.  It is empty for the four-fraction walk,
    whose only yield-priced phase is the alloy, returned as before.
    """
    import master
    price = dict(zip(minerals["name"], minerals["price_usd_per_kg"]))
    kappa = float(body.get("comp_pgm_enrichment") or 1.0)
    yields = {}
    row = minerals[minerals["name"] == "nickel-iron"]
    if len(row):
        raw = row.iloc[0].get("yields_json")
        if isinstance(raw, str) and raw.strip():
            yields = json.loads(raw)

    alloy = 0.0
    for element, fraction in yields.items():
        if element not in price:
            continue
        share = float(fraction)
        if element in master.RARE_METAL_ELEMENTS:
            share *= kappa
        alloy += share * float(price[element])

    phases, total, ways = [], 0.0, {}
    _HOW.clear()
    # 🚨  PER DERIVATION, LIKE RATE_LOG.  `merge_inseparable` clears this, but
    # only a phased row reaches it, so a four-fraction row derived after a
    # detailed-phase one in the same process inherited the previous body's
    # merge: a sweep printed 2018 DT's kamacite and taenite on 2016 PN38.
    _MERGED.clear()
    # calc v1.25.0: with the refinery flown (`gross_minerals` was applied),
    # every phase also carries the energy the refinery spends on a kilogram
    # of it, by the route it is sold by, and the route is chosen on NET prices.
    refinery = NET_PRICE_COL in minerals.columns
    wh = {}
    if refinery:
        kwh = {str(n): (float(k) if pd.notna(k) else 0.0) for n, k in
               zip(minerals["name"], minerals["refining_kwh_per_kg"])}
        here = {str(n): r == "used in space" for n, r in
                zip(minerals["name"], minerals["value_route"])}
        price["__net__"] = dict(zip(minerals["name"], minerals[NET_PRICE_COL]))
        table_yields_all = dict(zip(minerals["name"], minerals["yields_json"]))
        rare_all = set(master.RARE_METAL_ELEMENTS)
    if phased and refinery:
        for mineral, frac in body_phases(body):
            as_is = price.get(mineral)
            as_is = (None if as_is is None or not math.isfinite(float(as_is))
                     else float(as_is))
            as_net = price["__net__"].get(mineral)
            as_net = (None if as_net is None or not math.isfinite(float(as_net))
                      else float(as_net))
            e_as_is, e_apart, gross, net = _refining_wh(
                mineral, table_yields_all, kwh, here, price, kappa, rare_all)
            if gross is None:
                if as_is is None:
                    continue
                value, energy, chosen = as_is, e_as_is, "as-is"
            elif as_net is None or net > as_net:
                value, energy, chosen = gross, e_apart, "refined"
            else:
                value, energy, chosen = as_is, e_as_is, "as-is"
            if gross is not None:
                ways[mineral] = {"yields": json.loads(table_yields_all[mineral]),
                                 "refined": gross, "as_is": as_is,
                                 "refined_net": net, "as_is_net": as_net,
                                 "chosen": chosen}
            wh[mineral] = energy
            _HOW.setdefault(mineral, {"as_is_kwh": 0.0, "own_kwh": 0.0,
                                      "terms": []})["route"] = chosen
            phases.append((mineral, frac, value))
            total += frac
    elif phased:
        table_yields = dict(zip(minerals["name"], minerals.get(
            "yields_json", pd.Series([None] * len(minerals)))))
        rare = set(master.RARE_METAL_ELEMENTS)
        for mineral, frac in body_phases(body):
            as_is = price.get(mineral)
            as_is = (None if as_is is None or not math.isfinite(float(as_is))
                     else float(as_is))
            raw = table_yields.get(mineral)
            own = json.loads(raw) if isinstance(raw, str) and raw.strip() else {}
            refined = None
            if own:
                blend = _yield_blend(own, price, kappa, rare)
                refined = blend if blend > 0 else as_is
            values = [v for v in (refined, as_is) if v is not None]
            if not values:
                continue
            value = max(values)
            if own:
                ways[mineral] = {
                    "yields": own, "refined": refined, "as_is": as_is,
                    "chosen": "refined" if (refined is not None
                                            and value == refined
                                            and refined != as_is) else "as-is",
                }
            phases.append((mineral, frac, value))
            total += frac
    else:
        for column, mineral in master.FRACTION_TO_MINERAL.items():
            frac = body.get(column)
            if frac is None or pd.isna(frac) or float(frac) <= 0:
                continue
            value = alloy if mineral == "nickel-iron" else float(price[mineral])
            if refinery:
                # The four-fraction rule: a mineral with yields is priced,
                # and so refined, by them.
                e_as_is, e_apart, gross, _net = _refining_wh(
                    mineral, table_yields_all, kwh, here, price, kappa,
                    rare_all)
                wh[mineral] = e_apart if gross is not None else e_as_is
                _HOW[mineral]["route"] = ("refined" if gross is not None
                                          else "as-is")
            phases.append((mineral, float(frac), value))
            total += float(frac)
    if phased:
        phases = merge_inseparable(phases, wh)
    if 0.0 < total < 1.0:
        phases.append((master._RESIDUAL_PHASE, 1.0 - total,
                       float(price["silicates"])))
        if refinery:
            # Sold as silicates, so it takes silicates' energy, as it is.
            wh[master._RESIDUAL_PHASE] = (kwh.get("silicates", 0.0) * 1000.0
                                          if here.get("silicates") else 0.0)
            _HOW[master._RESIDUAL_PHASE] = {
                "route": "as-is", "own_kwh": 0.0, "terms": [],
                "as_is_kwh": (kwh.get("silicates", 0.0)
                              if here.get("silicates") else 0.0)}
    price.pop("__net__", None)
    return phases, alloy, yields, ways, wh


# How close two statements of one quantity have to be before the difference
# is float association rather than a disagreement.  🚨  IT IS READ BY THREE
# THINGS -- the comparison below, the line the run prints, and the sentence in
# the document's footer -- and until 2026-09-17 it was TYPED into all three,
# so tightening it would have left the page claiming the old bound while the
# check enforced the new one.  The footer carries it out of `check()` now.
CLOSE_TOL = 1e-12


def taxonomy_fraction_span():
    """How far short of 1.0 Module 1's taxonomy fractions actually fall.

    🚨  THIS WAS TYPED INTO THE DOCUMENT AS "between 0.73 and 0.96", AND THE
    SAME PAIR OF DIGITS HAS ALREADY BEEN WRONG ONCE IN THIS REPO.  It read
    0.76-0.96 in CLAUDE.md and in seven places in code until 2026-09-15 --
    somebody had read the `C` row, which sums to exactly 0.76, and generalised
    it to the whole complex when `Cgh` sums to 0.73.  It was wrong at birth
    rather than gone stale, because nothing had ever executed it, and the
    correction then reached the docs and left the code copies standing, one of
    which this document RENDERED to a reader for a day.

    So it is computed.  The interval is a consequence, and what the page
    asserts is the PROPERTY behind it: every real class sums to strictly less
    than one, which is what guarantees there is a residual for the bulk
    silicate floor to catch.  An interval would go red the day somebody
    re-measures a taxonomy row, which is a legitimate act; the property would
    not.  AsteroidCatalog's `tests/test_traps.py` asserts the same property.

    `Unknown` is the deliberate exception -- all four fractions are `None`, so
    the residual is the whole body -- and is excluded rather than skipped
    quietly.
    """
    import master
    fields = [column[len("comp_"):] for column in master.FRACTION_TO_MINERAL]
    sums, absent = {}, []
    for name, row in master.TAXONOMY_COMPOSITION.items():
        values = [row.get(field) for field in fields]
        if any(v is None for v in values):
            absent.append(name)
            continue
        sums[name] = sum(float(v) for v in values)
    assert sums, "no taxonomy class carries a full set of fractions"
    low, high = min(sums.values()), max(sums.values())
    assert high < 1.0, (
        "a taxonomy class sums to %r, so it leaves no residual for the "
        "bulk-silicate floor: %s"
        % (high, [n for n, s in sums.items() if s >= 1.0]))
    return {
        "low": low, "high": high, "classes": len(sums),
        "at_low": sorted(n for n, s in sums.items() if s == low),
        "at_high": sorted(n for n, s in sums.items() if s == high),
        "unfractioned": sorted(absent),
    }


def market_ceilings(minerals):
    """(caps, alias, ids): kg/yr by market, the residual's alias, and each
    row's market.

    Stage 2 contract 1.19.0 added `market_id`: the commodities of one in-space
    demand class share one allowance, named by it.  `caps` carries each such
    market under its own name beside the rows, so a key `spacevalue.cargo`'s
    `phase_market_key` returns is always one `caps` holds.  A table without the
    column keeps a market per name, as calc read it before 1.46.0.
    """
    import master
    caps = dict(zip(minerals["name"], minerals["annual_market_kg"]))
    ids = {}
    if "market_id" in minerals.columns:
        ids = {str(n): str(m) for n, m in zip(minerals["name"],
                                              minerals["market_id"])
               if pd.notna(m)}
    split = {}
    for name, market in ids.items():
        if name in caps:
            split.setdefault(market, set()).add(float(caps[name]))
    split = {m: v for m, v in split.items() if len(v) > 1}
    if split:
        sys.exit("the Stage 2 table gives one market several ceilings: %r; "
                 "a pooled allowance has no single size" % split)
    for name, market in ids.items():
        if name in caps:
            caps.setdefault(market, caps[name])
    return caps, dict(master._PHASE_MARKET_ALIAS), ids


def knapsack(payload_kg, feed_kg, phases, recovery, caps=None, keys=None,
             surplus_frac=0.0):
    """The most valuable hold assemblable from this feed.

    A greedy fractional knapsack in descending price order, which is exact here
    because the phases are divisible and priced per kg.  Both honest bounds fall
    out of it rather than being imposed: you cannot load more of a phase than
    the processed feed contained, and once the hold is pure best-phase there is
    nothing better to add.

    `caps` is keyed by MARKET and is consumed as it is spent, so two phases
    selling into one market share one allowance.  Clipping the take and not the
    remaining hold is the whole point of the bounded form: the space a capped
    phase does not get stays available to the next one down.

    `surplus_frac` is calc 1.22.0's second price tier: what a kilogram past a
    ceiling fetches, as a fraction of the full price.  At 0.0 this is the
    v1.21.0 wall and not one float below differs from it.  Above 0.0 every
    phase enters the walk TWICE, once at full price bounded by its allowance
    and once at the discount bounded by what the feed has left, and the merged
    list is sorted by unit price like any other fractional knapsack.  Greedy
    stays exact because a two-step price schedule is two items rather than a
    clamp, and the interleaving is the point: a rich phase's discounted surplus
    can outrank a poor phase's full-price allowance, and where it does the
    optimal hold carries it instead.
    """
    tiers = []
    for name, frac, price in sorted(phases, key=lambda p: -p[2]):
        tiers.append((name, frac, price, True))
        if caps is not None and surplus_frac > 0.0:
            tiers.append((name, frac, price * min(1.0, surplus_frac), False))
    # Stable, so a phase's full-price tier still precedes its discounted one
    # when the fraction is exactly 1.0 and the two prices tie.
    tiers.sort(key=lambda t: -t[2])

    remaining, total, mix = float(payload_kg), 0.0, {}
    surplus, taken = 0.0, {}
    # The walk itself, recorded rung by rung so the document can show WHY each
    # phase took what it took.  Nothing below reads it: it is appended to and
    # never consulted, which is what makes it safe to add to a function every
    # release is argued from.  A hold table without the supply beside it is a
    # list of answers, and the two bounds -- you cannot load more of a phase
    # than the feed contained, and the hold fills -- are invisible without it.
    walk = []
    for name, frac, price, full in tiers:
        if remaining <= 0:
            walk.append({"phase": name, "price": price, "full": full,
                         "supply": float(feed_kg) * frac * recovery,
                         "available": 0.0, "allowance": None, "hold": 0.0,
                         "take": 0.0, "stopped": True})
            continue
        take = min(float(feed_kg) * frac * recovery - taken.get(name, 0.0),
                   remaining)
        step = {"phase": name, "price": price, "full": full,
                "supply": float(feed_kg) * frac * recovery,
                "available": (float(feed_kg) * frac * recovery
                              - taken.get(name, 0.0)),
                "allowance": None, "hold": remaining, "stopped": False}
        if full and caps is not None:
            key = (keys or {}).get(name, name)
            allowance = caps.get(key)
            if allowance is not None:
                step["allowance"] = allowance
                take = min(take, allowance)
                caps[key] = allowance - take
        # Recorded before the skip: a full tier whose allowance is spent takes
        # nothing, and if that went unrecorded its own surplus tier would be
        # read as the full one and clipped at the same exhausted allowance.
        taken[name] = taken.get(name, 0.0) + take
        step["take"] = take
        walk.append(step)
        if take <= 0:
            continue
        mix[name] = mix.get(name, 0.0) + take
        if not full:
            surplus += take
        total += take * price
        remaining -= take
    loaded = float(payload_kg) - remaining
    return {"mix": mix, "value": total, "loaded": loaded, "surplus": surplus,
            "walk": walk,
            "usd_per_kg": total / loaded if loaded > 0 else 0.0}


def raw_hold(payload_kg, phases, bulk):
    """The hold of a run-of-mine mission: the body's own proportions.

    Nothing is chosen here, which is the whole difference from the
    beneficiated case.  A raw mission digs what it flies and flies what it
    digs, so the mix is the composition scaled to the payload, and the phase
    fractions are normalised because they sum to less than 1:
    the residual is bulk silicate that the phase table prices separately.

    No `recovery` term appears, and that is not an omission.  Separation
    recovery is the fraction of a phase that reports to CONCENTRATE, and a
    mission that does not concentrate never pays it.

    ⚠️  THE VALUE IS THE PAYLOAD TIMES THE BODY'S BLEND, NOT A SUM OVER THE
    MIX.  calc prices a run-of-mine hold as `m_payload * bulk_value_per_kg`,
    the blend a running sum of fraction times price with the residual last
    (`asteroid_bulk_value_usd_per_kg`); only a market ceiling splits it by
    phase.  Summing the mix kilograms times their prices is the same number
    to the rounding and not to the bit.
    """
    frac_sum = sum(f for _n, f, _p in phases)
    if frac_sum <= 0:
        return {"mix": {}, "value": 0.0, "loaded": 0.0, "surplus": 0.0,
                "usd_per_kg": 0.0}
    mix = {n: payload_kg * f / frac_sum for n, f, _p in phases}
    value = payload_kg * bulk
    return {"mix": mix, "value": value, "loaded": float(payload_kg),
            "surplus": 0.0, "usd_per_kg": bulk}


def raw_sale(load, phases, caps, keys, surplus_frac):
    """What a run-of-mine hold actually sells, clipped per market.

    The hold is fixed, so unlike the beneficiated case there is nothing to
    optimise: each phase sells what it can inside its market's allowance, and
    what is past it either earns nothing or earns the discount, exactly as in
    the sale the model runs for raw cargo.

    Accumulated in the phase table's own order rather than by price, because
    that is the order the model's `_capped_sale_value` walks and floating-point
    addition is not associative.  The two have to agree to the last bit for the
    check at the end to mean anything.

    One market can pool phases at different prices (spacevalue v0.4.0, the
    in-space demand classes), and its allowance goes to the dearer phase
    first, as the model grants it: every grant is settled in price order
    before the sum, which keeps the hold's order.
    """
    price = {n: p for n, _f, p in phases}
    remaining = dict(caps)
    value = unsold = surplus = 0.0
    names = list(load["mix"])
    grants, offered = {}, {}
    order = sorted(names, key=lambda n: -price[n])
    for name in order:
        kg = load["mix"][name]
        key = keys.get(name, name)
        allowance = remaining.get(key, float("inf"))
        offered[name] = allowance
        grants[name] = allowance if kg > allowance else kg
        remaining[key] = 0.0 if kg > allowance else allowance - kg
    # Recorded and never read here, exactly as in `knapsack`: the document
    # needs to show which phase met its ceiling and by how much, and a sale
    # reported only by its total cannot say.  Listed in the order the
    # allowances were granted, so a pooled market draws down the page.
    walk = []
    for name in names:
        kg = load["mix"][name]
        allowance = offered[name]
        if kg > grants[name]:
            over = kg - grants[name]
            value += grants[name] * price[name]
            if surplus_frac > 0.0:
                value += over * price[name] * surplus_frac
                surplus += over
            else:
                unsold += over
            walk.append({"phase": name, "price": price[name], "hold": kg,
                         "allowance": allowance, "full": grants[name],
                         "over": over, "bound": True})
        else:
            value += kg * price[name]
            walk.append({"phase": name, "price": price[name], "hold": kg,
                         "allowance": allowance, "full": kg,
                         "over": 0.0, "bound": False})
    rank = {n: i for i, n in enumerate(order)}
    walk.sort(key=lambda s: rank[s["phase"]])
    return {"mix": dict(load["mix"]), "value": value, "loaded": load["loaded"],
            "surplus": surplus, "unsold": unsold, "walk": walk,
            "usd_per_kg": value / load["loaded"] if load["loaded"] else 0.0}


# -------------------------------------------------------------- rate ledger
# Every reference-table constant the derivation reads, recorded as it is read.
#
# 🚨  THE RATES ARE THE HALF A COLUMN AUDIT CANNOT SEE.  A column audit asks
# whether every quantity the model OUTPUT is on the page; it is silent about
# the constants that produced them, because a rate is an input and no output
# column names it.  A dig time with no rig throughput beside it, a power draw
# with none of its three energy rates, an electric stage with no per-newton
# figure: each is a number the page asks a reader to take on trust.
#
# ✅  SO THE LIST IS RECORDED RATHER THAN TYPED.  A hand-maintained list of
# rates to look for is a second copy of what the derivation reads, and this
# repo has a file full of what happens to second copies.  `val` and the two
# `Recorded` rows below log every constant they hand out, so the audit's list
# IS the derivation's list, and a rate added to the cascade tomorrow joins the
# audit with no edit here.
# Every reference-table read of the CURRENT derivation; the audit's list of
# rates to look for is this, rather than a list somebody maintains.
#
# 🚨  IT IS PER DOCUMENT, AND A SWEEP BUILDS SEVERAL IN ONE
# PROCESS.  Left to accumulate, mission two is audited against every rate
# mission one read as well as its own, and reports as incomplete a page that
# shows everything it actually used.  That is what made `--sweep --audit`
# disagree with a single `--audit` of the same row: the first mission came out
# clean and every one after it inherited the last one's reads.  `build` clears
# it, so "the rates this derivation read" means this one.
RATE_LOG = []


def record_rate(table, field, value):
    """Log one reference-table read, if it is a number worth showing."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return value
    # A zero rate has nothing to show and matches anything; see the same
    # exclusion in the column audit, and for the same reason.
    if number == number and number != 0.0:
        RATE_LOG.append((table, field, number))
    return value


class Recorded(object):
    """A reference-table row that logs which of its fields were read.

    ⚠️  IT MUST STAY A PROXY AND NOT A COPY.  `C["pro"]` and `C["veh"]` are
    read again in the cost cascade, hundreds of lines from here, and those
    reads are rates too -- `cost_usd_per_kg` and `usd_per_kg_to_leo` are two
    of the largest lines in the answer.  A dict snapshot taken at construction
    would record the fields this function happens to touch and miss those.
    """

    def __init__(self, row, table):
        """Wrap one row of `table`, which is named so the log can say where."""
        self._row = row
        self._table = table

    def __getitem__(self, field):
        """The field, logged.  This is the read the derivation mostly makes."""
        return record_rate(self._table, field, self._row[field])

    def get(self, field, default=None):
        """The field if the table carries it, logged; otherwise `default`.

        ⚠️  A DEFAULT IS NOT A RATE AND MUST NOT BE LOGGED AS ONE.  A column
        an older table does not have is a fallback this derivation chose, not
        a constant a reader could look up, so the miss returns before
        `record_rate` sees it.
        """
        if field not in self._row:
            return default
        return record_rate(self._table, field, self._row.get(field, default))

    def __contains__(self, field):
        """Membership, unlogged: asking is not reading."""
        return field in self._row

    def raw(self, field, default=None):
        """The field, UNLOGGED: asking what the table says is not using it.

        ⚠️  READING IS NOT SPENDING, AND THAT IS THE WHOLE RULE.
        `run_propellant_price` compares the table against the price the row was
        actually costed at, so it has to read the table even when it then
        declines to use it; logging that read would put a rate on the audit's
        list that no cost line on the page spends, which is the audit's own
        complaint about a rate a branch cannot use, arriving from the other
        side.  The value that IS used is logged, once, by the caller.  The
        other use is the run's own report, which names the propellant it
        substituted a price for -- a label, not a rate.

        ⚠️  SO REACH FOR `__getitem__` UNLESS YOU CAN SAY WHY THE READ IS
        NOT A USE.  This is a way past the rate audit, and an unexplained call
        is a rate that quietly stopped being checked.
        """
        return self._row.get(field, default)


# ------------------------------------------------- the price the RUN paid
def run_propellant_price(pro, archived, cfg=None):
    """($/kg the run was costed at, the table's figure if it has since moved).

    🚨  A STAGE 3 TABLE ON DISK IS NOT NECESSARILY THE ONE THE RUN READ,
    AND NOTHING ABOUT A REFETCHED PRICE LOOKS WRONG.  Every other architecture
    term this derivation needs is read off the ROW for exactly this reason --
    the tank fraction, the eclipse flag, the window wait, the ore setting --
    and the propellant price was the one input still taken from whatever
    `propellants.csv` happens to hold today.  Three of the live-priced
    propellants were refetched on 2026-09-17 and moved by up to 4.2%, so every
    archived chemical mission stopped reproducing: measured on
    `earth_surface__raw__search-on`, 2005 TH50 came out **7 columns DIFFER**,
    the two propellant lines by 1.660e-03 relative and five totals downstream
    of them by ~1.5e-08.

    ✅  AND THE PRICE WAS RECOVERABLE FROM THE ROW ALL ALONG.  A Stage 4
    output carries the cost and the mass, so their ratio IS the input:
    measured constant per propellant across a cell, and the round trip is
    bit-exact on 3,916 of 4,000 rows and inside 1e-12 on the other 84.  This
    is LESSONS.md's "an input you cannot recover from a backup may still be
    recoverable from an output that was priced with it", taken from a one-off
    rescue to the normal path.

    ⚠️  THE TABLE WINS WHEN THE TWO AGREE, and that is not a nicety.
    Recovering by division introduces a rounding the run never made, so
    snapping to the table's own float where nothing has moved is what keeps
    the unmoved cells bit-exact rather than merely close -- which is the
    standard this project argues its releases from.

    ⚠️  OUTBOUND, NEVER THE RETURN.  Propellant made on site is billed at
    `isru_processing_usd_per_kg` and not at the propellant's price at all, so
    the return pair recovers the wrong number on exactly the missions ISRU
    exists for.  The outbound leg is always bought.

    calc v1.45.0: under `model_repeat_manifest` the outbound line is billed
    net of the fuel the N - F repeat flights do not burn carrying a rig, so
    the mass the cost divides by is the billed one: the row's own F, N and
    arrival mass give the share, exactly as `cost` takes it off.
    """
    table_price = float(pro.raw("cost_usd_per_kg"))
    cost = archived.get("outbound_prop_cost_usd")
    mass = archived.get("m_outbound_prop_kg")
    used, moved = table_price, None
    if cost is not None and mass is not None:
        try:
            cost, mass = float(cost), float(mass)
        except (TypeError, ValueError):
            cost = mass = float("nan")
        # A row that bought no outbound propellant divides by zero and knows
        # nothing about the price; so does one too old to carry the columns.
        if mass > 0.0 and cost == cost and mass == mass:
            if (cfg is not None and run_calc_at_least(archived, (1, 45, 0))
                    and getattr(cfg, "model_repeat_manifest", False)):
                n = float(archived.get("programme_missions") or 1.0)
                f = float(archived.get("fleet_ships") or n)
                m_at = float(archived.get("m_at_asteroid_kg") or 0.0)
                if n > 1.0 and m_at > 0.0:
                    mass *= 1.0 - (1.0 - f / n) * (cfg.mining_hardware_kg / m_at)
            recovered = cost / mass
            if abs(recovered - table_price) > 1e-9 * max(1.0, abs(table_price)):
                used, moved = recovered, table_price
    # Logged ONCE, on the value actually spent.  See `Recorded.raw`.
    record_rate("M3 propellants", "cost_usd_per_kg", used)
    return used, moved


# ------------------------------------------------------- the night-side plant
def eclipse_derate(w_bare, dark_h, dark_fraction, storage_wh_per_kg,
                   storage_efficiency, baseline_dark_h):
    """(effective W/kg for a plant that spends half its time in shadow, oversize).

    🚨  THIS WAS CALLED OUT OF THE PIPELINE WHILE THE FOOTER TOLD THE READER
    THE PLANT WAS DERIVED HERE.  It is the single largest correction on the
    plant -- the battery term alone is about a third of it -- and the page
    already carried all six of its inputs, so what was borrowed was the
    arithmetic and nothing else.  See `model_borrows`.

    Both eclipse terms are proportional to the continuous draw P, so they
    collapse into one specific power the rest of the cascade can use exactly
    where it used the bare 1/r^2 figure:

        m_plant = P*oversize/w + P*dh/e_store = P * (oversize/w + dh/e_store)

    The array is oversized because sunlit hours run the load AND recharge the
    store, and the recharge is lossy.  The storage term is an INCREMENT: the
    60 W/kg system-level rating already carries a LEO-class battery, and
    Module 3 names how much (`Power-system row baseline dark period`), so only
    the excess is new mass.  Charging the whole dark period would buy that
    battery twice.

    ⚠️  WRITTEN TERM FOR TERM, NOT TIDIED.  Float multiplication does not
    associate, and this file argues its agreement in the last bit; the
    `(1 - f) + f/eta` over `(1 - f)` is the model's association and a cancelled
    version of it is a different number.  Same rule as `hours`.
    """
    w = float(w_bare)
    if w <= 0:
        return w, 1.0
    f = max(0.0, min(0.95, float(dark_fraction)))
    # Exactly 1.0 at f = 0: permanent sunlight, which is what a free-flying EP
    # array enjoys and why it never takes this term.
    if f <= 0.0:
        return w, 1.0
    eta = max(0.05, min(1.0, float(storage_efficiency)))
    oversize = ((1.0 - f) + f / eta) / (1.0 - f)
    kg_per_w = oversize / w
    if storage_wh_per_kg > 0:
        excess_h = max(0.0, float(dark_h) - max(0.0, float(baseline_dark_h)))
        kg_per_w += excess_h / float(storage_wh_per_kg)
    return (1.0 / kg_per_w if kg_per_w > 0 else w), oversize


# ------------------------------------------------------------------ context
# 🚨  WHICH DELIVERED-PRICE MODEL PRICED THIS ROW'S STAGE 2 TABLE.  spacecost
# v0.4.0 changed it twice at once: the LEO anchor moved from Falcon 9
# (reusable) to whatever the package's rule selects, and every stage a chain
# expends is now charged for being BUILT as well as launched.  A Stage 2 table
# stamped before mineral_value 1.10.0 was priced by the old model, and every
# campaign cell on disk reads one of those, so deriving its page with today's
# `delivered_cost_usd_per_kg` would print a launch cost the run never used.
# This is "an input read from the LIVE table is a term read from the wrong
# run", arriving for a whole pricing MODEL rather than one reference price.
#
# ⚠️  THE STAMP CHOOSES AND THE TABLE CHECKS.  `delivered_cost_usd_per_kg(dest,
# 4253.0, stage_hardware=False)` is spacecost's own documented way to reproduce
# a pre-v0.4.0 price bit for bit, so the legacy anchor is typed here; what keeps
# it honest is `check_delivery_pricing` below, which holds the chosen P_L to
# every `used in space` price the table actually carries and refuses on a miss.
_PRE_V040_LEO_USD_PER_KG = 4253.0      # Falcon 9 (reusable), spacecost 0.3.x
_FIRST_HARDWARE_STAGE2 = (1, 10, 0)    # mineral_value, the spacecost 0.4.0 repin
# ⚠️  AND THE ANCHOR'S PRICE MOVED ONCE MORE, UNDER THE SAME MODEL.  spacecost
# v0.8.0 topped Falcon Heavy (expendable)'s band with NASA's $178M, so its
# centre went $2,414 -> $2,555/kg.  Stage 2 moved to mineral_value 1.14.0 with
# it, and every table stamped 1.10.0-1.13.0 was priced at the old anchor.
# Typed for the same reason as the legacy one, and held to the table by
# `check_delivery_pricing` exactly as that one is.
_V040_TO_V070_LEO_USD_PER_KG = 2414.0  # Falcon Heavy (expendable), spacecost 0.4.0-0.7.0
_FIRST_V080_STAGE2 = (1, 14, 0)        # mineral_value, the spacecost 0.8.0 repin
# ⚠️  AND THEN THE LUNAR CHAIN.  spacecost v0.9.0 re-pinned the lunar descent
# (1,870 -> 2,050 m/s), so a lunar_surface table stamped before 1.15.0 was
# priced through the old chain.  spacecost keeps it reproducible as
# `burn_dv=CHAIN_BURN_DV_BEFORE_V090[dest]`, and the table check holds it.
_FIRST_V090_STAGE2 = (1, 15, 0)        # mineral_value, the spacecost 0.9.0 repin
# ⚠️  AND THE TUG'S FUEL.  spacecost v0.16.0 priced LOX at DLA's $0.37/kg where
# it had been $0.20, so the hydrolox tug burns $1.746/kg, was $1.600, and every
# in-space delivered price rose by its fuel.  Stage 2 moved to data contract
# 1.21.0 with it (spacevalue 0.7.0, master v1.75.0); every table stamped before
# that was priced at the old fuel, which spacecost keeps reproducible as
# `tug_fuel_usd_per_kg=TUG_PROPELLANT_USD_PER_KG_BEFORE_V0160`.
_FIRST_V0160_STAGE2 = (1, 21, 0)       # mineral_value, the spacecost 0.16.0+ repin
# ⚠️  AND THEN LOX AGAIN, AND THE MARS LANDING.  spacecost v0.21.0 priced LOX at
# DLA's FY2026 figure (General_Research rc-311), so the tug's hydrolox moved a
# third time, and v0.23.0 dropped the Mars surface chain's separate 800 m/s
# lander burn (the 0.30 entry-to-rover fraction already discards the descent
# stage, rc-981) and priced what an entry discards as a blend of the TPS,
# capsule and expendable-stage rows rather than all of it at the TPS row
# (rc-982).  Stage 2 moved to data contract 1.23.0 with both (spacevalue
# 0.9.0, master v1.89.0).  A table stamped 1.21.0-1.22.x was priced at the
# v0.16.0-v0.20.0 fuel, and a mars_surface table before 1.23.0 through the old
# chain at the old entry rate; spacecost keeps all three reproducible.
_FIRST_V0230_STAGE2 = (1, 23, 0)       # mineral_value, the spacecost 0.23.0 repin


def _stamp_key(stamp):
    """A dotted stamp as a comparable tuple, or None."""
    try:
        return tuple(int(x) for x in str(stamp).strip().split("."))
    except (AttributeError, ValueError):
        return None


def dv_nrho_to_lunar_surface(archived):
    """The NRHO-to-surface Delta-v the run that wrote `archived` flew.

    calc types it rather than reading a table, so the row's own calc stamp
    says which: before 1.30.0 the descent was 1,870 m/s.  A row whose stamp
    cannot be read is taken as current.
    """
    if (archived is not None and hasattr(archived, "get")
            and _stamp_key(archived.get("pipeline_version")) is not None
            and not run_calc_at_least(archived, _FIRST_CALC_2050_DESCENT)):
        return _DV_NRHO_TO_LUNAR_SURFACE_BEFORE_1300
    return DV_NRHO_TO_LUNAR_SURFACE


def delivery_pricing(minerals):
    """`(c_LEO, stage_hardware, label, burn_dv, tug_fuel, legs, entry)` for
    the model that priced `minerals`.  `burn_dv` is None unless the
    destination's chain has moved since the table was priced, as the lunar one
    did in spacecost v0.9.0; `tug_fuel` is None unless the tug's fuel price
    has, as it did in spacecost v0.16.0 and v0.21.0; `legs` and `entry` are
    None unless the whole chain and the entry rate have, as Mars surface's did
    in spacecost v0.23.0."""
    burn_dv = None
    tug_fuel = None
    legs = None
    entry = None
    if "delivery_destination" in minerals.columns and len(minerals):
        st = (str(minerals["pipeline_version"].iloc[0])
              if "pipeline_version" in minerals.columns else None)
        k = _stamp_key(st)
        if k is not None and k < _FIRST_V090_STAGE2:
            burn_dv = _sd.CHAIN_BURN_DV_BEFORE_V090.get(
                str(minerals["delivery_destination"].iloc[0]).strip())
        if k is not None and k < _FIRST_V0160_STAGE2:
            tug_fuel = _sd.TUG_PROPELLANT_USD_PER_KG_BEFORE_V0160
        elif k is not None and k < _FIRST_V0230_STAGE2:
            tug_fuel = _sd.TUG_PROPELLANT_USD_PER_KG_BEFORE_V0210
        dest = str(minerals["delivery_destination"].iloc[0]).strip()
        if (k is not None and k < _FIRST_V0230_STAGE2
                and dest in _sd.DELIVERY_CHAINS_BEFORE_V0230):
            legs = _sd.DELIVERY_CHAINS_BEFORE_V0230[dest]
            entry = _sd.ENTRY_SYSTEM_USD_PER_KG_BEFORE_V0230
    c_leo, hardware, label = _delivery_pricing(minerals)
    if burn_dv is not None:
        label += ("; and the chain's burns at %s m/s, as they were before "
                  "spacecost 0.9.0 re-pinned the lunar descent"
                  % " + ".join(format(dv, ",.0f") for dv in burn_dv))
    if tug_fuel is not None:
        label += ("; and the tug's hydrolox at $%.3f/kg, as it was before "
                  "spacecost %s repriced LOX"
                  % (tug_fuel, "0.16.0" if k < _FIRST_V0160_STAGE2 else "0.21.0"))
    if legs is not None:
        label += ("; and the chain with its separate lander burn, every kg an "
                  "entry discards at $%s, as they were before spacecost "
                  "0.23.0" % format(entry, ",.0f"))
    return c_leo, hardware, label, burn_dv, tug_fuel, legs, entry


def _delivery_pricing(minerals):
    """The anchor half of `delivery_pricing`: `(c_LEO, stage_hardware, label)`."""
    import master
    stamp = None
    if "pipeline_version" in minerals.columns and len(minerals):
        stamp = str(minerals["pipeline_version"].iloc[0]).strip()
    try:
        key = tuple(int(x) for x in stamp.split("."))
    except (AttributeError, ValueError):
        key = None
    if key is not None and key < _FIRST_HARDWARE_STAGE2:
        return (_PRE_V040_LEO_USD_PER_KG, False,
                "Stage 2 %s, priced before spacecost 0.4.0: Falcon 9 "
                "(reusable) to LEO, and no charge for building the stages "
                "the chain expends" % stamp)
    if key is not None and key < _FIRST_V080_STAGE2:
        return (_V040_TO_V070_LEO_USD_PER_KG, True,
                "Stage 2 %s, priced by spacecost 0.4.0-0.7.0: Falcon Heavy "
                "(expendable) at $%s/kg to LEO, before its band reached "
                "NASA's price, plus what the stages the chain expends cost to "
                "build" % (stamp, format(_V040_TO_V070_LEO_USD_PER_KG, ",.0f")))
    return (float(master._LEO_USD_PER_KG), True,
            "Stage 2 %s, priced over the delivery chains of the installed "
            "spacecost/delivery.py (version %s): %s to LEO, plus what the "
            "stages the chain expends cost to build"
            % (stamp or "(unstamped)", spacecost.__version__,
               spacecost.LEO_LAUNCH_VEHICLE))


def check_delivery_pricing(C):
    """Hold the chosen P_L to every `used in space` price the table carries.

    Stage 2 writes `terrestrial + utility * P_L - refining` for each commodity
    used at the destination, so the table itself says which launch cost it was
    priced at.  A model chosen by stamp that does not reproduce it is the wrong
    model, and a page derived on it would be about a different run.
    """
    for name, part in C["price_parts"].items():
        # A mineral priced off its element yields has no quote of its own
        # (NaN), and its price is not this formula; the elements carry it.
        if (not part["route"].startswith("used") or part["utility"] <= 0
                or not math.isfinite(part["terrestrial"])):
            continue
        implied = max(0.0, part["terrestrial"] + part["utility"] * C["p_l"]
                      - part["refining"])
        if abs(implied - part["delivered"]) > 1e-9 * max(1.0, part["delivered"]):
            sys.exit("the Stage 2 table was not priced at P_L = %.6f $/kg.\n"
                     "  %s: the table says %.6f $/kg, and %s gives %.6f.\n"
                     "  model chosen: %s"
                     % (C["p_l"], name, part["delivered"],
                        "terrestrial + utility * P_L - refining", implied,
                        C["pricing_label"]))


def context(body, archived, tables):
    """Everything about this body and architecture that no search varies.

    The searched CHOICES arrive from the archived row -- vehicle, propellant,
    rendezvous apsis, return mode, propellant sourcing, power source -- because
    the document explains the arithmetic GIVEN the architecture the search
    picked, and shows the two searches that picked it in section 9.  Everything
    those choices imply is derived here.
    """
    import master
    ops = tables["ops"]
    veh = tables["vehicles"]
    veh = Recorded(veh[veh["name"] == archived["vehicle"]].iloc[0],
                   "Module 3 vehicles")
    pro = tables["propellants"]
    pro = Recorded(pro[pro["name"] == archived["propellant"]].iloc[0],
                   "Module 3 propellants")

    shape = row_shape(archived)
    # PER AXIS, not one monolithic comparison.  The old guard tested the whole
    # shape tuple against a single supported shape, so a raw mission -- which
    # is what the quick and standard presets fly, and therefore the commonest
    # run anybody makes -- was refused with a message that named five axes as
    # wrong when only one of them was.  Each axis now says for itself whether
    # this cascade covers it, and the refusal names only the ones that do not.
    #
    # `beneficiated` takes both values as of 2026-09-14.  The other four are
    # genuinely not implemented here: aerocapture adds a TPS mass that is
    # hauled out and pushed back, ISRU rewrites where the return propellant
    # comes from, a radioisotope plant is sized on a different W/kg, and the
    # chemical case has no electric stage to solve for.
    # 🚨  THE DESTINATION IS A SHAPE AXIS TOO, AND IT WAS THE ONE NOBODY
    # NOTICED.  `_legs` used to hard-code the cislunar capture while `context`
    # read the destination off the LIVE config for the delivery ladder, the
    # delivered price and the synodic period.  Those disagreed silently: the
    # config said earth_surface, the geometry was cislunar, and the document
    # printed earth_surface at the top of a cislunar derivation.  It reproduced
    # the row only because the row WAS cislunar.  The destination now comes
    # from the row and drives the legs, the prices, the phasing and the cost
    # rates together, so there is one answer rather than three.
    dest = row_destination(archived)
    arch = master.DELIVERY_ARCHITECTURES.get(dest)
    unsupported = [
        name for name, ok in (
            # Every destination and every architecture the search can
            # choose derives now, so what is left here is the one case that is
            # not an architecture at all.
            ("delivery to %r" % dest, arch is not None),
            # 🚨  `model_rig_service_life` OFF IS NOT A DIAL, IT IS A
            # DIFFERENT PROGRAMME.  The rig stops being retired at all and one
            # of them serves the whole campaign, so `trips_per_ship` and the
            # calendar cap both come back 0 and the rig's amortisation, its
            # salvage credit and the whole `W < trips` structure stop meaning
            # what this cascade means by them.  The model itself warns when it
            # is combined with the programme search.  Refused by name rather
            # than approximated.
            ("rig service life not modelled", _rig_life_modelled(archived)),
            ("power source %r" % shape["power"],
             shape["power"] in ("solar", "rtg")),
            # A fallback delta-v pair rather than a real geometry, which the
            # model emits when a row's orbital elements do not close.  There is
            # no transfer to write out, so there is nothing to derive.
            ("rendezvous apsis %r" % shape["apsis"],
             shape["apsis"] in ("aphelion", "perihelion")),
        ) if not ok
    ]
    if unsupported:
        sys.exit("this derivation does not cover: %s\n"
                 "  row shape %r\n"
                 "Extend the cascade before pointing the document at it, or "
                 "pass --designation to document a body whose winning mission "
                 "this cascade can express."
                 % (", ".join(unsupported), shape))

    # A replaced config rather than a mutated global, the same construction
    # the programme ladder uses: the three destination reads below have to
    # agree with the row, and nothing else in the process should change.
    cfg = master.CALC_CONFIG
    if cfg.delivery_destination != dest:
        import dataclasses
        cfg = dataclasses.replace(cfg, delivery_destination=dest)
    # 🚨  THE DEPLETION CAP FOLLOWS THE ROW'S RELEASE, NOT THIS PROCESS.  calc
    # 1.23.0 moved `max_mining_fraction`'s default from 0.05 to 1.0, so a row
    # an older calc wrote ran at 0.05 unless somebody configured otherwise,
    # and every page about the 2026-09 campaign needed --max-mining-fraction
    # typed by hand -- one value per process, so no single sweep could hold
    # both the campaign and a current cell.  Read off the row's stamp, like
    # `launch_capacity_rtol`; a value set on the command line is not the
    # default and is left alone, and the compared columns still guard it.
    if (old_mining_default(archived)
            and cfg.max_mining_fraction == declared_default(cfg,
                                                            "max_mining_fraction")):
        import dataclasses
        cfg = dataclasses.replace(cfg, max_mining_fraction=0.05)
    benef = shape["beneficiated"]
    rows = set(ops["category"])

    def val(item, used=True):
        """One Module 3 row, or a failure.

        🚨  `used` IS WHAT THE PAGE'S OWN BRANCH ASKS, and it
        exists because the audit compares against what this derivation READ.
        A chemical mission reads the power-processing figure and can do nothing
        with it: no electric stage is sized, so no page shows it, and logging
        it as a rate would report the page incomplete for a number it has no
        business printing.  The rule is the one the `comp_group` false positive
        established -- share the page's condition rather than exempt the row --
        so the predicate here is the same shape flag the renderer branches on.

        `_ops_value` falls back to a default when the row is absent, which is
        silent and flattering: a renamed row would leave this document quietly
        computing on a constant the tables no longer hold.  A name that does
        not resolve is a finding, so it raises.
        """
        if item not in rows:
            sys.exit("Module 3 has no row named %r; the ops table was renamed "
                     "underneath this derivation." % item)
        value = master._ops_value(ops, item, default=float("nan"))
        return record_rate("Module 3 operations", item, value) if used else value

    a_au = float(body["semi_major_axis_au"])

    # Eclipse-derated specific power for the plant that stands on the body, and
    # the bare 1/r^2 figure for the array that never leaves sunlight.
    # 🚨  WITH calc's GUARD: a distance outside 0.1-100 AU falls back to the
    # 1 AU rating (`solar_specific_power_w_per_kg`) rather than producing
    # free power or none.  Without it a body at a = 806 AU (2025 NK497) got
    # 9e-5 W/kg, a two-billion-kilogram plant, and a refusal the run never
    # made.
    w_bare = (val("Power system specific mass") / (a_au * a_au)
              if 0.1 < a_au < 100.0 else val("Power system specific mass"))
    rot_h = body.get("rotation_period_h")
    rot_h = (float(rot_h) if rot_h is not None and not pd.isna(rot_h)
             else cfg.default_rotation_period_h)
    # ⚠️  A NIGHT IS HALF A ROTATION, UP TO A CEILING.  A slow rotator would
    # otherwise buy a storage bank sized for a week of darkness, so the model
    # clamps it; the clamp has an output column of its own, which is the
    # model's own statement that it is worth reporting.
    rot_measured = not pd.isna(body.get("rotation_period_h"))
    dark_clamped = rot_h / 2.0 > cfg.max_dark_period_h
    dark_h = min(rot_h / 2.0, cfg.max_dark_period_h)
    # 🚨  `model_eclipse_power` ZEROES THE DARK FRACTION, AND THE ROW SAYS SO.
    # With the flag off the plant takes the bare 1/r^2 figure and the oversize
    # factor is exactly 1.0, which is the one value it can never otherwise
    # reach: the Module 3 dark fraction is a positive constant and `dark_h` is
    # positive on every body.  So an oversize of 1.0 in the row IS the flag,
    # and reading it here is what stops the derivation flying roughly twice
    # the array the run did.
    row_oversize = archived.get("array_oversize_factor")
    eclipse_on = (True if row_oversize is None or pd.isna(row_oversize)
                  else float(row_oversize) != 1.0)
    # ⚠️  AND IT ZEROES THE REPORTED DARK PERIOD TOO, not only the fraction.
    # `dark_period_h` is a column and the document prints it in words, so a
    # derivation that kept quoting the body's rotation would describe a
    # night-side penalty the run did not take.
    if not eclipse_on:
        dark_h = 0.0
    w_plant, oversize = eclipse_derate(
        w_bare, dark_h,
        val("Eclipse / night-side dark fraction") if eclipse_on else 0.0,
        val("Energy storage usable specific energy"),
        val("Energy storage round-trip efficiency"),
        val("Power-system row baseline dark period"))

    # 🚨  `tank_mass_frac` IS A COLUMN, so `model_tank_mass` is a switch the
    # ROW settles and the config must not.  Turning it off is not a rounding:
    # it removes k_out and k_ret from the cascade entirely, and deriving a
    # tanked mission against an untanked row moved 48 of 85 quantities,
    # `campaign_cadence_yr` among them by 46%.  The Module 3 derivation is kept
    # as the fallback for a row too old to carry the column.
    row_tank = archived.get("tank_mass_frac")
    tank_frac = (float(row_tank) if row_tank is not None and not pd.isna(row_tank)
                 else (float(pro["tank_kg_per_L"]) / float(pro["density_kg_per_L"])
                       if cfg.model_tank_mass else 0.0))

    prop_usd_per_kg, prop_moved = run_propellant_price(pro, archived, cfg)

    row_wait = archived.get("launch_window_wait_yr")
    windows_on = (bool(cfg.model_launch_windows)
                  if row_wait is None or pd.isna(row_wait)
                  else float(row_wait) > 0.0)

    trip_cap_m3 = int(val("Mining rig maximum trips"))
    row_trips = archived.get("trips_per_ship")
    rig_trip_limit = not (row_trips is not None and not pd.isna(row_trips)
                          and trip_cap_m3 > 0 and float(row_trips) > trip_cap_m3)

    # calc v1.24.0: the WATER fraction; see `body_water_fraction`.
    ice_frac = body_water_fraction(body, run_phases(archived, body))
    isru_feed_per_kg = isru_water_per_kg = 0.0
    if shape["isru"]:
        material = str(pro.get("isru_feed_material") or "").strip().lower()
        feed_ratio = float(pro.get("isru_feed_kg_per_kg") or 0.0)
        if material == "regolith":
            isru_feed_per_kg = feed_ratio
        elif material == "water" and ice_frac > 0:
            isru_water_per_kg = feed_ratio
            isru_feed_per_kg = feed_ratio / (
                ice_frac * max(1e-6, min(1.0, cfg.beneficiation_recovery)))
        else:
            sys.exit("the row says it made %r on site, and Module 3 gives no "
                     "feed material this body can supply.\n"
                     "  material %r, ice fraction %g" % (
                         str(archived["propellant"]), material, ice_frac))
    # 🚨  `model_water_liberation` IS SETTLED BY THE ROW, NOT BY THIS PROCESS.
    # calc writes `water_liberated_kg` as the ISRU feed's water plus, only
    # with the flag on, the water in the hold.  The first is the row's own
    # `isru_propellant_kg` times the Module 3 ratio above, so anything past it
    # is the hold's water, and its presence is positive proof the flag was on.
    # Where there is none the two readings bake the same nothing and either is
    # right.  Read from the config, a run with the term off was derived with a
    # 29,585 kg bake it never paid for, and 39 columns DIFFERed.
    #
    # 🚨  THAT WAS THE RULE BEFORE CALC 1.35.0.  Since then the flag gates both
    # waters, so the column is all of them or none: any at all proves the flag
    # was on.  Read the old way, an ISRU mission whose hold is dry was taken
    # for a run with the term off, its sizing loop left the bake out of the
    # plant, and 2014 JB124 at mars_surface flew a lighter one than its run.
    # Where the row carries neither water nothing was asked, and the config
    # stands: other rungs of the search may carry some.
    row_lib = archived.get("water_liberated_kg")
    if row_lib is not None and not pd.isna(row_lib):
        row_isru = archived.get("isru_propellant_kg")
        row_isru = (0.0 if row_isru is None or pd.isna(row_isru)
                    else float(row_isru))
        if run_calc_at_least(archived, (1, 35, 0)):
            held = archived.get("cargo_water_kg")
            held = 0.0 if held is None or pd.isna(held) else float(held)
            liberation_on = (
                float(row_lib) > UNSOLD_FLOOR_KG
                if row_isru * isru_water_per_kg + held > UNSOLD_FLOOR_KG
                else bool(cfg.model_water_liberation))
        else:
            liberation_on = (float(row_lib) - row_isru * isru_water_per_kg
                             > UNSOLD_FLOOR_KG)
        if liberation_on != bool(cfg.model_water_liberation):
            import dataclasses
            cfg = dataclasses.replace(cfg, model_water_liberation=liberation_on)
    # The launch cost avoided, which is where an in-space price comes from.
    # Read as the leg chain rather than as one number so the document can show
    # the stage that produces it; one `burn` leg for a cislunar depot.
    # 🚨  `or []` WOULD DESTROY THE ONE DISTINCTION THAT MATTERS
    # HERE.  Module 2 keys on identity: `earth_surface` maps to None and avoids
    # no launch at all, `leo` maps to `[]` and avoids the whole LEO price with
    # nothing to fly above it.  Flattening the first into the second made the
    # Earth's surface price its non-existent chain at the LEO $/kg, which is what
    # `delivery_chain` and the renderer both test with `is not None`.
    legs = master._DELIVERY_LEGS.get(cfg.delivery_destination)
    pricing = delivery_pricing(tables["minerals"])
    # The whole chain the table was priced through, where it has been
    # replaced since (Mars surface before spacecost v0.23.0).
    if pricing[5] is not None:
        legs = list(pricing[5])
    # The chain the table was priced through, which is not the live one for a
    # lunar_surface table from before spacecost v0.9.0: its descent leg burns
    # what that release replaced.  Same legs, the old Delta-v in each burn.
    if legs and pricing[3] is not None:
        burns = iter(pricing[3])
        legs = [(("burn", float(next(burns))) + tuple(leg[2:]))
                if leg[0] == "burn" else leg for leg in legs]
    # 🚨  THE FOUR COLUMNS BEHIND EVERY PRICE IN THE PHASE TABLE, so the page
    # can show where a delivered price comes from instead of asserting it.
    # Stage 2 writes them all: a commodity USED at the destination is worth its
    # terrestrial quote PLUS its utility share of the launch cost avoided, less
    # what refining it on site costs; one flown HOME is worth its terrestrial
    # quote less the downleg, floored at zero.  Which of the two happened is
    # `value_route`, and it is the column that explains why ruthenium prices at
    # exactly zero beside rhodium at six figures.
    # 🚨  `earth_surface` HAS NONE OF THESE COLUMNS, AND THAT IS STRUCTURAL
    # RATHER THAN A STALE ARTIFACT.  A kilogram landed on Earth avoids no
    # launch, so Stage 2 writes no utility, no downleg and no route for it:
    # six of the seven destinations carry the five columns and the seventh
    # carries none.  Reading them unconditionally raised `KeyError` on the one
    # destination whose whole point is that the chain does not apply, which is
    # this repo's own "a column the file does not have" trap arriving in the
    # document.  An empty dict is the right answer there, and the renderer
    # already has a branch for a destination with no delivery legs.
    needed = ("terrestrial_price_usd_per_kg", "in_space_utility",
              "downleg_cost_usd_per_kg", "in_space_processing_usd_per_kg",
              "value_route", "price_usd_per_kg")
    price_parts = {}
    if all(column in tables["minerals"].columns for column in needed):
        for _i, m in tables["minerals"].iterrows():
            price_parts[str(m["name"])] = {
                "terrestrial": float(m["terrestrial_price_usd_per_kg"]),
                "utility": float(m["in_space_utility"]),
                "downleg": float(m["downleg_cost_usd_per_kg"]),
                "refining": float(m["in_space_processing_usd_per_kg"]),
                "route": str(m["value_route"]),
                "delivered": float(m["price_usd_per_kg"]),
                # calc v1.25.0: before the refining deduction, which is what
                # a flown refinery sells at.  Stage 2 >= 1.11.0 only.
                "gross": (float(m["price_before_processing_usd_per_kg"])
                          if "price_before_processing_usd_per_kg" in m
                          else float(m["price_usd_per_kg"])),
            }
    # The descent the run that wrote this row flew; see the constants block.
    dv_nrho_lunar = dv_nrho_to_lunar_surface(archived)
    return dict(
        cfg=cfg, body=body, veh=veh, pro=pro, ops=ops, val=val,
        minerals=tables["minerals"], legs=legs, price_parts=price_parts,
        physics=dict(PHYSICS, dv_nrho_to_lunar_surface=dv_nrho_lunar),
        dv_nrho_lunar=dv_nrho_lunar,
        leo_usd_per_kg=pricing[0], stage_hardware=pricing[1],
        pricing_label=pricing[2],
        hw_rates=dict(stage=dict(_sd.STAGE_HARDWARE_USD_PER_KG),
                      propellant=(_sd.TUG_PROPELLANT_USD_PER_KG
                                  if pricing[4] is None else pricing[4]),
                      entry=(_sd.ENTRY_SYSTEM_USD_PER_KG
                             if pricing[6] is None else pricing[6]),
                      # True where the entry rate is spacecost v0.23.0's
                      # blend of three rows rather than the TPS row alone.
                      entry_blend=(pricing[6] is None
                                   and hasattr(_sd, "MARS_EDL_TPS_SHARE"))),
        p_l=master.delivered_cost_usd_per_kg(
            cfg.delivery_destination, pricing[0], stage_hardware=pricing[1],
            burn_dv=pricing[3], tug_fuel_usd_per_kg=pricing[4],
            legs=pricing[5], entry_usd_per_kg=pricing[6]),
        a_au=a_au, e=float(body["eccentricity"]),
        inc=float(body["inclination_deg"]),
        rho=float(body["density_gcm3"]),
        H=float(body["absolute_magnitude_h"]),
        albedo=float(body["albedo_assumed_for_diameter"]),
        # None when the catalog has no measurement, which is what sends
        # `derive_body` down the H-and-albedo route.
        d_measured=(None if "diameter_km" not in body
                    or pd.isna(body["diameter_km"])
                    else float(body["diameter_km"])),
        # ⚠️  WHERE THE DIAMETER CAME FROM IS A STAGE 1 QUESTION, AND THE
        # COLUMN THAT ANSWERS IT IS NOT `diameter_km`.  Stage 1 writes its own
        # H-and-albedo derivation back INTO `diameter_km`, so that column is
        # populated on every row and `derive_body` takes the measured branch
        # on every body -- which is correct arithmetic and a useless answer to
        # "was this measured".  `diameter_source` is the one that knows.  It is
        # carried for the document alone; nothing derived reads it.
        d_source=(str(body["diameter_source"])
                  if "diameter_source" in body
                  and not pd.isna(body["diameter_source"]) else "unknown"),
        # The albedo a reader should be shown, which is NOT the one the
        # fallback derivation reads: `albedo_assumed_for_diameter` is
        # populated only where an albedo had to be assumed, so on a body with
        # a real measurement it is NaN and the page printed "nan".
        albedo_measured=(None if "albedo" not in body
                         or pd.isna(body["albedo"])
                         else float(body["albedo"])),
        isp=float(pro["isp_vac_s"]),
        ve=float(pro["isp_vac_s"]) * G0,
        dv_penalty=float(pro["dv_penalty_factor"]),
        # Module 3 tags an electric propellant with a delta-v penalty above 1,
        # which is what the model itself tests, so this is the same question
        # asked of the same column rather than a name test on the row.
        electric=shape["electric"],
        # The apsis the run FLEW, which `derive_dv` reads; see there.
        apsis=shape["apsis"],
        isru=shape["isru"],
        power_source=shape["power"],
        # 🚨  THE PROCESSING PLANT AND THE EP ARRAY DO NOT SHARE A FIGURE.
        # The plant stands on a rotating body and spends about half its time in
        # shadow, so it is the eclipse-derated one; a radioisotope source is
        # flat at about 5 W/kg wherever it is and takes neither the 1/r^2 nor
        # the night-side penalty.
        plant_w_per_kg=(val("RTG specific power") if shape["power"] == "rtg"
                        else w_plant),
        plant_usd_per_w=val("RTG (radioisotope power)" if shape["power"] == "rtg"
                            else "Power system (solar + battery)"),
        boiloff_pct=float(pro.get("boiloff_pct_per_day") or 0.0),
        # 🚨  THE PRICE THE RUN PAID, WHICH IS NOT ALWAYS THE PRICE ON
        # DISK.  Read off the row like every other term the run settled; see
        # `run_propellant_price`.  `prop_moved` is the table's own figure when
        # the two disagree, and None when they do not, so the run can say so.
        prop_usd_per_kg=prop_usd_per_kg, prop_moved=prop_moved,
        tank_frac=tank_frac,
        leo_cap=float(veh["payload_leo_kg"]),
        # A vehicle row with no fairing volume is flown at the model's
        # default, and the page has to say so rather than print a blank:
        # 37 of spacecost v0.4.0's 76 rows carry none, 34 of v0.5.0's.
        fairing_m3=(master.DEFAULT_FAIRING_VOLUME_M3
                    if pd.isna(veh["fairing_volume_m3"])
                    else float(veh["fairing_volume_m3"])),
        fairing_assumed=bool(pd.isna(veh["fairing_volume_m3"])),
        thruster_eff=float(pro["thruster_efficiency"]),
        thruster_kg_per_n=float(pro["thruster_kg_per_n"]),
        ppu_kg_per_kw=val("Power processing unit specific mass",
                          used=shape["electric"]),
        w_bare=w_bare, w_plant=w_plant, oversize=oversize, dark_h=dark_h,
        rot_h=rot_h, rot_measured=rot_measured, dark_clamped=dark_clamped,
        max_dark_h=cfg.max_dark_period_h,
        # Read off the ROW, like every other architecture choice: these are
        # what the search settled on, not what this derivation decided.
        thrust_scaling=(str(archived["thrust_scaling"])
                        if "thrust_scaling" in archived
                        and not pd.isna(archived["thrust_scaling"])
                        else "unknown"),
        storage_class=str(pro.get("storage_class")
                          or pro.get("propellant_storage_class") or "unknown"),
        arch_label=(str(archived["delivery_arch"])
                    if "delivery_arch" in archived
                    and not pd.isna(archived["delivery_arch"]) else ""),
        comp_group=(str(archived["comp_group"])
                    if "comp_group" in archived
                    and not pd.isna(archived["comp_group"]) else ""),
        # The 1 AU rating the 1/r^2 derating starts from, and the three storage
        # figures the night-side oversize is computed against.  All four are
        # Module 3 rows the page consumed silently: an oversize factor with
        # none of its inputs beside it is a number asking to be trusted.
        w_1au=val("Power system specific mass"),
        # 🚨  BOTH RATES ON EVERY ROW, NOT JUST THE ONE THIS MISSION FLEW.
        # `plant_w_per_kg` above is whichever source won, so the page could
        # say what this plant manages and not why the model chose it.  The
        # crossover distance is the whole argument -- solar falls as 1/r^2
        # and a radioisotope source does not, so they cross at
        # sqrt(w_solar / w_rtg) -- and it was TYPED into the prose as "3.46
        # AU", three releases away from either number it is made of.
        rtg_w_per_kg=val("RTG specific power"),
        dark_frac=val("Eclipse / night-side dark fraction") if eclipse_on else 0.0,
        storage_wh_per_kg=val("Energy storage usable specific energy"),
        storage_eff=val("Energy storage round-trip efficiency"),
        baseline_dark_h=val("Power-system row baseline dark period"),
        # ⚠️  DIG ENERGY IS TWO ROWS SINCE spacecost 0.19.0 (contract 1.28.0):
        # excavation, and the handling it had carried, priced on its own
        # (General_Research rc-027).  calc adds the handling row when the
        # tables carry it, in this order; older tables have none.
        dig_wh=(val("Drilling / excavation energy")
                + (val("Regolith handling & transfer energy")
                   if "Regolith handling & transfer energy" in rows else 0.0)),
        # The same rows apart, for the page to show each: read without
        # logging, since the sum above already logged them.
        dig_parts=[(name, val(name, used=False)) for name in
                   ("Drilling / excavation energy",
                    "Regolith handling & transfer energy") if name in rows],
        benef_wh=val("Beneficiation / on-site processing energy"),
        water_wh=val("Water liberation energy (bound water)"),
        contain_per_kg=val("Volatile cargo containment"),
        destination=dest,
        # The interval Module 1's taxonomy fractions actually span, and the
        # classes at each end.  Derived rather than quoted: see the docstring.
        frac_span=taxonomy_fraction_span(),
        # Which return leg this row flew.  Aerocapture is a TRADE rather than a
        # saving: it buys dv with a heat shield massing a fraction of the
        # returned stack, hauled out from Earth as dead mass and pushed back
        # through the return burn.  For a slow-arriving target the dv it saves
        # is small and the shield is not worth carrying, which is why the model
        # prices both and this reads which one won.
        # The architecture declares which leg each mode flies, so this reads
        # the table rather than assembling a name and hoping it exists.  A
        # destination with no atmosphere has no aero leg at all, and a row that
        # claimed one there would index None and fail loudly.
        return_leg=(arch["aero_leg"] if shape["aero"] else arch["prop_leg"]),
        aero=shape["aero"],
        tps_frac=(cfg.heat_shield_frac_of_payload if shape["aero"] else 0.0),
        arch=arch,
        # 🚨  THREE COST LINES ARE DECIDED BY THE DESTINATION, NOT BY THE
        # MISSION, and getting any of them from the wrong branch moves the
        # answer by more than most model terms do.  The vehicle that meets the
        # cargo is a $200k/kg LANDER at a surface base, a $150k/kg guided
        # re-entry capsule if it comes home, and a $60k/kg passive berthing
        # adapter at a depot.  An Earth return also pays a $15M recovery
        # campaign and the full launch-and-re-entry licence, where an in-space
        # delivery pays $2M of depot handover and the launch-only one.
        capsule_per_kg=val("Surface lander recurring cost"
                           if arch.get("needs_lander")
                           else "Return capsule recurring cost"
                           if arch["returns_to_earth"]
                           else "Berthing adapter recurring cost"),
        recovery_usd=val("Sample recovery operations"
                         if arch["returns_to_earth"]
                         else "Depot berthing & handover operations"),
        licensing_usd=val("FAA Part 450 licensing compliance"
                          if arch["returns_to_earth"]
                          else "FAA Part 450 licensing (launch only)"),
        tps_per_kg=val("Heat shield / TPS for Earth return"),
        beneficiated=benef,
        # A body property, resolved once: the raw branch of the cargo-water
        # question reads it directly.  Absent or NaN means no ice at all.
        ice_frac=ice_frac,
        # 🚨  WHAT A MISSION CAN MAKE ITS OWN PROPELLANT FROM IS A FACT ABOUT
        # THE PROPELLANT *AND* THE BODY, which is why it cannot be a config
        # flag.  Two feed materials exist.  "water" states water per kilogram
        # of propellant, so the REGOLITH to dig is that divided by the body's
        # ice fraction and the separation recovery -- a dry body therefore
        # cannot make hydrolox at any price.  "regolith" means the propellant
        # IS bulk rock, a mass driver's reaction mass, so the ratio is already
        # regolith per kilogram and no water is needed at all.
        isru_feed_per_kg_prop=isru_feed_per_kg,
        isru_water_per_kg_prop=isru_water_per_kg,
        # ⚠️  `model_rig_trip_limit` OFF LEAVES THE CALENDAR BOUND ALONE AND
        # DROPS THE DUTY-CYCLE ONE, and the row shows it: `trips_per_ship`
        # above Module 3's own maximum can only mean the cap was not applied.
        # Where the calendar binds first the two readings agree, so this is
        # inert exactly where it cannot be checked.
        rig_trip_limit=rig_trip_limit,
        # 🚨  `model_launch_windows` OFF IS NOT A SMALL DIAL.  The wait is half
        # a synodic period, which at Mars is over a year, and it lands in the
        # STAY -- so a derivation that adds one the run did not lengthens the
        # mission, can push it past `max_mission_duration_yr`, and then reports
        # that no concentration ratio closes a mission on a body that closes
        # fine.  A synodic period is never zero, so a zero wait in the row can
        # only mean the term was off.
        windows=windows_on,
        recovery=cfg.beneficiation_recovery,
        rate_kg_yr=cfg.mining_hardware_kg
        * cfg.mining_rate_kg_per_day_per_kg_rig * 365.25,
    )


def delivery_chain(C):
    """The launch cost avoided, leg by leg, with every stage's own arithmetic.

    This is where an in-space price comes from and it had been READ off
    `master` as a single number.  Reading it is not wrong; printing it is,
    because `p_L` is the largest term in every delivered price on the page and
    the document's whole claim is that its figures are derived rather than
    quoted.  So the chain is walked here as Module 2 walks it -- backwards from
    the payload, each leg multiplying up the mass the one above it demands --
    and the answer is compared against Module 2's own at the end.

        R  = exp(dv / (Isp g0))          rocket equation
        d  = delta (R - 1) / (1 - delta R)   stage dry mass per kg of payload
        m0 = R (1 + d)                   mass at the start of the leg

    An `edl` leg DIVIDES rather than multiplying: surviving 30% of entry mass
    means arriving with 1/0.30 kg for every kilogram that lands.

    🚨  AN EMPTY CHAIN IS NOT A MISSING ONE, AND `if C["legs"]`
    READ THEM AS THE SAME THING.  Module 2 distinguishes them by identity:
    `earth_surface` maps to None and avoids no launch at all, while `leo` maps
    to `[]` -- nothing to fly ABOVE LEO, and the launch TO LEO avoided in full.
    Walking an empty chain leaves the mass at 1.0, so the price is the
    LEO $/kg itself, which is why Module 2 returned the whole LEO price where
    this returned zero.  Found by `--sweep`, on the first `leo` mission this derivation had
    ever been pointed at: it is the model's most-used in-space destination and
    the assertion at the end of `build` refused every one of them.
    """
    hw_on, rates = C.get("stage_hardware", False), C.get("hw_rates") or {}
    mass, hardware, steps = 1.0, 0.0, []
    for leg in reversed(C["legs"] or []):
        before = mass
        if leg[0] == "edl":
            frac = float(leg[1])
            mass = mass / frac if frac > 0 else float("inf")
            hw = (mass - before) * rates["entry"] if hw_on else 0.0
            hardware += hw
            steps.append({"kind": "edl", "surviving": frac, "before": before,
                          "after": mass, "hw": hw})
            continue
        _kind, dv, isp, dry = leg
        r = math.exp(float(dv) / (float(isp) * G0))
        d = dry * (r - 1.0) / (1.0 - dry * r) if dry * r < 1.0 else float("inf")
        m0 = r * (1.0 + d)
        # v0.4.0: what the expended stage costs to BUILD, as spacecost's
        # `delivery_hardware_usd_per_kg` charges it, term for term and in the
        # same order, so the sum agrees to the last bit rather than to 1e-16.
        stage_dry = m0 / r - 1.0
        propellant = m0 - 1.0 - stage_dry
        hw = (before * (stage_dry * rates["stage"][dry]
                        + propellant * rates["propellant"])
              if hw_on else 0.0)
        hardware += hw
        mass *= m0
        steps.append({"kind": "burn", "dv": float(dv), "isp": float(isp),
                      "dry": float(dry), "ve": float(isp) * G0, "R": r, "d": d,
                      "m0": m0, "before": before, "after": mass,
                      "stage_dry": stage_dry, "propellant": propellant,
                      "hw": hw})
    launch = C["leo_usd_per_kg"] * mass if C["legs"] is not None else 0.0
    return {"steps": steps, "kg_in_leo": mass, "launch_usd_per_kg": launch,
            "hardware_usd_per_kg": hardware,
            "usd_per_kg": launch + hardware if hw_on else launch}


def derive_body(C):
    """Diameter, then the mass of a sphere of that size.

    🚨  A MEASURED DIAMETER WINS, and deriving one anyway is not a harmless
    second opinion.  `albedo_assumed_for_diameter` is only populated when an
    albedo had to be ASSUMED, so on a body that already has a measurement it
    is NaN, and the H-and-albedo route silently produces a NaN diameter, a NaN
    mass and a NaN mineable mass.  Nothing raises: the cascade simply fails
    every comparison it makes and the sweep reports that no concentration
    ratio closes, which is a true sentence about a body that closes fine.

    ⚠️  THE MODEL NEVER WORKS THE SPHERE OUT.  It reads the catalog's
    `estimated_mass_kg` (the mineable bound and the depletion bound), which
    Stage 1 sized as this sphere.  `mass` is the sphere, a check on Stage 1;
    `body_kg` is what the run read, and every bound below spends that.
    """
    measured = C.get("d_measured")
    if measured is not None and measured > 0:
        d_km, route = measured, "measured"
    else:
        d_km = K_DIAMETER_KM / math.sqrt(C["albedo"]) * 10.0 ** (-C["H"] / 5.0)
        route = "derived from H and albedo"
    r_m = d_km / 2.0 * 1000.0
    vol = 4.0 / 3.0 * math.pi * r_m ** 3
    mass = C["rho"] * 1000.0 * vol
    try:
        read = float(C["body"].get("estimated_mass_kg"))
    except (TypeError, ValueError):
        read = float("nan")
    body_kg = read if math.isfinite(read) and read > 0 else mass
    return dict(d_km=d_km, r_m=r_m, r3=r_m ** 3, vol=vol, mass=mass,
                body_kg=body_kg, mass_read=math.isfinite(read) and read > 0,
                diameter_route=route, diameter_source=C.get("d_source"),
                mineable=C["cfg"].max_mining_fraction * body_kg)


def _geo_capture(v_inf):
    """Propulsive capture into GEO, whichever of two routes is cheaper.

    Unlike the cislunar case NEITHER ALWAYS WINS, so both are priced:

      direct  meet GEO at its own radius and kill the hyperbolic excess and
              the plane change together, out where orbital speed is low.
              Cheap when the spacecraft arrives slowly.
      Oberth  capture at LEO perigee into a GTO-shaped ellipse, taking the
              benefit deep in the well, then circularise at apogee.  The
              perigee burn is efficient; the apogee burn is fixed however the
              spacecraft got there, which is why this route does not always
              win.

    That fixed apogee burn is the difference from a cislunar depot, which is
    captured into by BINDING an ellipse at 450 m/s.  GEO has to be
    CIRCULARISED into, which costs four times as much and does not fall with
    arrival speed.
    """
    direct = circularise_at_geo(math.sqrt(V_ESC_GEO * V_ESC_GEO
                                          + v_inf * v_inf))
    oberth = ((math.sqrt(V_ESC_LEO * V_ESC_LEO + v_inf * v_inf)
               - V_GTO_PERIGEE)
              + DV_GTO_APOGEE_TO_GEO)
    return direct if direct < oberth else oberth


def _gto_capture(v_inf):
    """Propulsive capture into a GTO depot: the Oberth route without its end.

    The depot IS the transfer ellipse, so the perigee burn that binds it is the
    whole capture and no apogee burn follows.  No plane change is charged: the
    depot sits in the 28.5 deg plane its customers are launched into, and an
    arrival can be targeted into any plane containing its asymptote.
    """
    return max(0.0, math.sqrt(V_ESC_LEO * V_ESC_LEO + v_inf * v_inf)
               - V_GTO_PERIGEE)


def _mars_legs(C, r_target):
    """The Mars return legs, which are a different journey and not a discount.

    DELIVERING TO MARS DOES NOT GO NEAR EARTH, so none of the Earth-side
    arithmetic applies to the return half. The heliocentric transfer runs from
    the asteroid's apsis to Mars' orbit, so the departure burn, the arrival
    v_infinity and the capture are three different numbers, and the apsis match
    burn that every Earth return pays does not appear at all. Approximating
    this off the Earth legs would erase the whole point: a main-belt body can
    be CHEAPER to deliver to Mars than to Earth.

    Returns None where the geometry does not close, which is what the
    destination's absence from the leg set then means.
    """
    a_t = (r_target + A_MARS_AU) / 2.0
    v_t_at_ast_sq = 2.0 / r_target - 1.0 / a_t
    v_ast_sq = 2.0 / r_target - 1.0 / C["a_au"]
    v_t_at_mars_sq = 2.0 / A_MARS_AU - 1.0 / a_t
    if min(v_t_at_ast_sq, v_ast_sq, v_t_at_mars_sq) <= 0:
        return None
    cos_i = math.cos(math.radians(C["inc"]))
    dv_dep_sq = (v_t_at_ast_sq + v_ast_sq
                 - 2.0 * math.sqrt(v_t_at_ast_sq * v_ast_sq) * cos_i)
    depart = math.sqrt(max(dv_dep_sq, 0.0)) * V_EARTH
    v_mars = math.sqrt(1.0 / A_MARS_AU)
    v_inf_mars = abs(math.sqrt(v_t_at_mars_sq) - v_mars) * V_EARTH
    v_circ = math.sqrt(MU_MARS / R_MARS_PARK)
    v_esc = math.sqrt(2.0) * v_circ
    capture = math.sqrt(v_esc * v_esc + v_inf_mars * v_inf_mars) - v_circ
    capture_1sol = (math.sqrt(V_ESC_MARS_1SOL * V_ESC_MARS_1SOL
                              + v_inf_mars * v_inf_mars)
                    - V_ELL_MARS_1SOL)
    return dict(
        v_inf_mars=v_inf_mars, mars_depart=depart,
        mars_capture=capture, mars_capture_1sol=capture_1sol,
        # The atmosphere absorbs the capture and most of the descent, leaving
        # terminal retropropulsion; paid for in heat-shield mass instead.
        ret_mars_surface_aero=depart + DV_MARS_RETROPROP,
        # All-propulsive: capture into low Mars orbit, then fly a lander down
        # against gravity with no help at all.  Brutal, and the reason nobody
        # plans a Mars mission this way.
        ret_mars_surface_prop=depart + capture + DV_MARS_POWERED_DESCENT,
        # A depot: nothing lands, so neither descent term applies.
        ret_mars_orbit_prop=depart + capture_1sol,
        # Aerocapture into the 1-sol ellipse and then a periapsis raise, which
        # Odyssey and MRO both flew.  Charged at the Earth aerobrake trim,
        # which is conservative here and far inside the departure burn's noise.
        ret_mars_orbit_aero=depart + DV_AEROBRAKE_TRIM,
        # What each Mars leg is MADE OF, for the document.  Nothing reads this
        # but the page; it is here rather than there because a breakdown
        # assembled beside the prose is a second opinion about the arithmetic,
        # and the two would drift the first time a leg changed.
        arrival={
            "ret_mars_surface_aero": [
                ("asteroid departure for Mars, plane change included", depart),
                ("terminal retropropulsion after aeroentry",
                 DV_MARS_RETROPROP)],
            "ret_mars_surface_prop": [
                ("asteroid departure for Mars, plane change included", depart),
                ("capture into low Mars orbit", capture),
                ("powered descent with no atmospheric help",
                 DV_MARS_POWERED_DESCENT)],
            "ret_mars_orbit_prop": [
                ("asteroid departure for Mars, plane change included", depart),
                ("capture into the 1-sol depot ellipse", capture_1sol)],
            "ret_mars_orbit_aero": [
                ("asteroid departure for Mars, plane change included", depart),
                ("periapsis raise out of the atmosphere",
                 DV_AEROBRAKE_TRIM)],
        },
    )


def _legs(C, r_target):
    """Departure and arrival legs for a rendezvous at one apsis.

    The outbound half is the same wherever the cargo is going: an ellipse from
    Earth's orbit out to the apsis, and a burn to match the target there.  What
    differs by destination is entirely what happens on ARRIVAL, and it differs
    by more than intuition suggests.  Every return leg this function can price
    is returned; `derive_dv` picks the one the row actually flew.

        cislunar, propulsive   capture only has to BIND the orbit, and the
                               burn takes the Oberth benefit at low perigee
        lunar surface          that capture, then NRHO to LLO to the ground,
                               entirely propulsive because there is no air
        LEO, propulsive        the deepest Earth destination, so it kills the
                               escape velocity as well as the excess
        LEO, aerobraked        drag does the whole job bar a 100 m/s trim
        GEO                    two capture geometries, neither always cheaper
        GTO                    bind the transfer ellipse at perigee, and stop
        earth surface, aero    direct entry: no capture burn AT ALL, the
                               arrival energy goes into a heat shield
        earth surface, prop    capture into LEO, then a deorbit burn
        Mars, either depot     a separate heliocentric transfer; see
                               `_mars_legs`, which shares none of this

    The keys are the model's own leg names, so `derive_dv` can index them with
    the same `ret_<destination>_<mode>` string the delivery architecture
    declares.  Spelling them any other way would need a translation table, and
    a translation table is a second opinion about which leg is which.
    """
    a_t = (1.0 + r_target) / 2.0
    v_t = math.sqrt(2.0 - 1.0 / a_t)
    cos_i = math.cos(math.radians(C["inc"]))
    v_inf_sq = v_t ** 2 + 1.0 - 2.0 * v_t * cos_i
    v_inf = math.sqrt(max(v_inf_sq, 0.0)) * V_EARTH
    v_leo = math.sqrt(MU_EARTH / R_LEO)
    v_esc = math.sqrt(2.0) * v_leo
    v_hyp = math.sqrt(v_esc * v_esc + v_inf * v_inf)
    a_ell = (R_LEO + R_MOON) / 2.0
    v_ell = math.sqrt(MU_EARTH * (2.0 / R_LEO - 1.0 / a_ell))
    match = abs(math.sqrt(2.0 / r_target - 1.0 / C["a_au"])
                - math.sqrt(2.0 / r_target - 1.0 / a_t)) * V_EARTH
    # Capture into LEO is the expensive one: it kills the escape velocity as
    # well as the hyperbolic excess.  It is the departure burn run backwards,
    # which is why one expression serves both.
    leo_capture = v_hyp - v_leo
    cislunar_capture = max(0.0, v_hyp - v_ell) + DV_NRHO
    geo_capture = _geo_capture(v_inf)
    gto_capture = _gto_capture(v_inf)
    legs = dict(a_t=a_t, v_t=v_t, cos_i=cos_i, v_inf_sq=v_inf_sq,
                v_inf_canon=math.sqrt(max(v_inf_sq, 0.0)), v_inf=v_inf,
                v_leo=v_leo, v_esc=v_esc, v_hyp=v_hyp, a_ell=a_ell,
                v_ell=v_ell, v_ast=math.sqrt(2.0 / r_target - 1.0 / C["a_au"]),
                v_tr=math.sqrt(2.0 / r_target - 1.0 / a_t),
                match=match, depart=v_hyp - v_leo,
                out=v_hyp - v_leo + match,
                leo_capture=leo_capture, geo_capture=geo_capture,
                gto_capture=gto_capture,
                cap=cislunar_capture,
                ret_cislunar_prop=match + cislunar_capture,
                ret_lunar_surface_prop=(match + cislunar_capture
                                        + C["dv_nrho_lunar"]),
                ret_leo_prop=match + leo_capture,
                ret_leo_aero=match + DV_AEROBRAKE_TRIM,
                ret_geo_prop=match + geo_capture,
                ret_geo_aero=match + DV_GEO_AEROCAPTURE_ARRIVAL,
                ret_gto_prop=match + gto_capture,
                ret_gto_aero=match + DV_AEROBRAKE_TRIM,
                ret_earth_surface_aero=match,
                ret_earth_surface_prop=match + leo_capture + DV_LEO_DEORBIT)
    legs["arrival"] = {
        "ret_cislunar_prop": [
            ("asteroid departure, apsis match burn", match),
            ("capture: bind the orbit at low perigee, then NRHO insertion",
             cislunar_capture)],
        "ret_lunar_surface_prop": [
            ("asteroid departure, apsis match burn", match),
            ("cislunar capture", cislunar_capture),
            ("NRHO to low lunar orbit to the surface, all propulsive",
             C["dv_nrho_lunar"])],
        "ret_leo_prop": [
            ("asteroid departure, apsis match burn", match),
            ("capture into LEO: the escape velocity as well as the excess",
             leo_capture)],
        "ret_leo_aero": [
            ("asteroid departure, apsis match burn", match),
            ("periapsis-raise trim after aerobraking", DV_AEROBRAKE_TRIM)],
        "ret_geo_prop": [
            ("asteroid departure, apsis match burn", match),
            ("capture into GEO, cheaper of the direct and Oberth routes",
             geo_capture)],
        "ret_geo_aero": [
            ("asteroid departure, apsis match burn", match),
            ("circularise at GEO after aerocapture",
             DV_GEO_AEROCAPTURE_ARRIVAL)],
        "ret_gto_prop": [
            ("asteroid departure, apsis match burn", match),
            ("capture: bind the GTO ellipse at low perigee", gto_capture)],
        "ret_gto_aero": [
            ("asteroid departure, apsis match burn", match),
            ("periapsis raise out of the atmosphere after aerocapture",
             DV_AEROBRAKE_TRIM)],
        "ret_earth_surface_aero": [
            ("asteroid departure, apsis match burn", match)],
        "ret_earth_surface_prop": [
            ("asteroid departure, apsis match burn", match),
            ("capture into LEO", leo_capture),
            ("deorbit burn: the capsule still has to come down",
             DV_LEO_DEORBIT)],
    }
    mars = _mars_legs(C, r_target)
    if mars is not None:
        arrival = dict(legs["arrival"])
        arrival.update(mars.pop("arrival"))
        legs.update(mars)
        legs["arrival"] = arrival
    return legs


def surface_escape(C):
    """calc v1.45.0 `gate_surface_escape`: what a surface load still lacks
    after the body's spin helps (m/s), as `surface_escape_shortfall_m_s`
    works it, or None where the row carries no mass or no size (calc reads
    that as zero, so no body is declined for want of them).

    A gate rather than a term: every offer whose return delta-v falls short
    of it is withdrawn, so the winner passed it, and the page shows the test
    it passed.  Spherical escape from the mean radius (D x 500, as calc
    writes it), less the equatorial speed at the body's period, the
    configured period where the catalog gives none."""
    import master
    body = C["body"]
    try:
        mass = float(body.get("estimated_mass_kg"))
        d_km = float(body.get("diameter_km"))
    except (TypeError, ValueError):
        return None
    if not (math.isfinite(mass) and math.isfinite(d_km)
            and mass > 0 and d_km > 0):
        return None
    radius = d_km * 500.0
    try:
        period = float(body.get("rotation_period_h"))
    except (TypeError, ValueError):
        period = float("nan")
    if not math.isfinite(period) or period <= 0:
        period = C["cfg"].default_rotation_period_h
    escape = math.sqrt(2.0 * master._G_SI * mass / radius)
    spin = 2.0 * math.pi * radius / (period * 3600.0)
    return dict(mass=mass, d_km=d_km, radius=radius, period=period,
                escape=escape, spin=spin, G=master._G_SI,
                shortfall=max(0.0, escape - spin))


def derive_dv(C):
    """Two-impulse patched conic at both apsides; the cheaper round trip wins.

    ⚠️  THE APSIS IS RESOLVED AGAINST THE ROUND TRIP ACTUALLY BEING FLOWN, not
    against a fixed Earth return.  The outbound leg is the same either way but
    the return is not, so a geometry that is poor for one destination or one
    return mode can be the best for another, and resolving it once for all of
    them would quietly fly the wrong transfer.
    """
    q_au = C["a_au"] * (1.0 - C["e"])
    big_q = C["a_au"] * (1.0 + C["e"])
    aph, peri = _legs(C, big_q), _legs(C, q_au)
    lam = C["dv_penalty"]
    key = C["return_leg"]
    ceiling = C["cfg"].max_dv_outbound_m_s

    def bounded(km_s, floor):
        """One leg in m/s, floored and clamped BEFORE the low-thrust penalty.

        🚨  THE ORDER IS LOAD-BEARING.  The model floors the raw leg at 3,000
        m/s outbound and 300 m/s on the return and THEN multiplies by the
        electric penalty, so a body whose return leg is under the floor comes
        out at 300 x lambda and not at its own value x lambda.  Applying the
        penalty first and never flooring gave 332.8 m/s where the row says
        450.0, which is exactly 300 x 1.5 -- a body cheap enough to arrive at
        that the floor is the whole answer.
        """
        return min(max(km_s * 1000.0, floor), ceiling)

    rounds = {"aphelion": bounded(aph["out"], 3000.0) + bounded(aph[key], 300.0),
              "perihelion": (bounded(peri["out"], 3000.0)
                             + bounded(peri[key], 300.0))}
    # 🚨  THE SMALLER ROUND TRIP IS A RULE ONLY WHEN THE SEARCH DOES NOT
    # PRICE BOTH.  With calc's `offer_both_apsides` on (a General_Research
    # method flag, default since calc 1.45.0) each return mode offers both
    # apsides and the MISSION search keeps the cheaper mission: two burns
    # flown by different stages at different masses do not order missions by
    # their sum.  The 2018 DT winner of the mars_surface raw cell met its
    # target at the apsis with the LARGER round trip, and taking the smaller
    # one moved 43 compared columns.  So the row's `rendezvous_apsis` is what
    # is flown; the rule is kept as `ruled`, and with the flag off it still
    # decides, so a row that disagrees with it there fails the comparison.
    ruled = ("aphelion" if rounds["aphelion"] <= rounds["perihelion"]
             else "perihelion")
    searched = bool(C["gr"]["offer_both_apsides"])
    flown = C.get("apsis") if searched and C.get("apsis") in rounds \
        else ruled
    chosen = aph if flown == "aphelion" else peri
    # The capture burn at the end of the return, as calc's offer carries it
    # (`asteroid_dv_options`): the leg less its departure burn, in m/s,
    # unpenalised.  `model_return_coast_boiloff` stores its fuel through
    # the cruise home.
    departure = chosen["mars_depart" if "mars" in key
                       else "ret_earth_surface_aero"]
    dv_capture = max(0.0, chosen[key] - departure) * 1_000.0
    return dict(q_au=q_au, Q_au=big_q, aph=aph, peri=peri,
                apsis=flown, ruled=ruled, both_offered=searched,
                dv_capture=dv_capture, departure_km=departure,
                aph_round=rounds["aphelion"] / 1000.0,
                peri_round=rounds["perihelion"] / 1000.0,
                # The three terms between a geometry and a flown leg, reported
                # so the page can show them IN ORDER.  Floor first, then the
                # penalty: a body cheap enough to arrive at pays the floor
                # times the penalty rather than its own value times it, and a
                # document that showed only the product could not say which.
                floor_out=3000.0, floor_ret=300.0, ceiling=ceiling,
                penalty=lam, r_target=(big_q if chosen is aph else q_au),
                raw_out=chosen["out"] * 1000.0,
                raw_ret=chosen[key] * 1000.0,
                # The legs as summed, in km/s: calc multiplies by 1000 inside
                # the floor (`asteroid_dv_options`), so the page shows that.
                raw_out_km=chosen["out"], raw_ret_km=chosen[key],
                floored_out=bounded(chosen["out"], 3000.0),
                floored_ret=bounded(chosen[key], 300.0),
                dv_out=lam * bounded(chosen["out"], 3000.0),
                dv_ret=lam * bounded(chosen[key], 300.0))


def tps_for_entry(C, DV):
    """The heat shield per kilogram returned, for the leg this row flew.

    calc 1.47.0 `scale_tps_with_entry_speed` (General_Research rc-134): an
    EARTH entry's shield is `heat_shield_frac_of_payload` at
    `tps_reference_entry_km_s`, scaled by its own entry speed to the power
    `tps_entry_speed_exponent`,

        v_e = sqrt(2 mu / r_ei + v_inf^2),   frac x (v_e / v_ref) ^ n,

    at the 125 km entry interface and the arrival v_infinity of the apsis
    flown.  A Mars entry keeps the flat fraction (CO2 at 5-7 km/s is a regime
    the two thickness points do not cover), as does a run that predates the
    term or turned it off; a propulsive return carries no shield at all.
    Returns the parts the page shows: `frac` is the one the cascade flies.
    """
    cfg = C["cfg"]
    flat = cfg.heat_shield_frac_of_payload
    out = dict(flat=flat, scaled=False, v_inf=None, v_esc_sq=None, v_e=None,
               mu=MU_EARTH, r_ei=R_ENTRY_INTERFACE,
               ref=cfg.tps_reference_entry_km_s,
               exponent=cfg.tps_entry_speed_exponent)
    if not C["aero"]:
        out["frac"] = 0.0
        return out
    out["frac"] = flat
    if not C["tps_scaled"] or "mars" in C["return_leg"]:
        return out
    v_inf = (DV["aph"] if DV["apsis"] == "aphelion" else DV["peri"])["v_inf"]
    if v_inf is None or not math.isfinite(v_inf) or v_inf < 0.0:
        return out
    v_esc_sq = 2.0 * MU_EARTH / R_ENTRY_INTERFACE
    v_e = math.sqrt(v_esc_sq + v_inf * v_inf)
    out.update(scaled=True, v_inf=v_inf, v_esc_sq=v_esc_sq, v_e=v_e,
               frac=flat * (v_e / cfg.tps_reference_entry_km_s)
               ** cfg.tps_entry_speed_exponent)
    return out


# ------------------------------------------------------- the mass cascade
def _ratios(C, dv_out, dv_ret):
    """Mass ratios and tankage closures for one pair of delta-vs.

    Rebuilt per pass rather than once, because boil-off makes the RETURN ratio
    a function of how long the propellant sits in the tank, and that depends on
    the stay, which depends on the payload the ratio is being solved for.

    `k = 1/(1 - t(R - 1))` is the cost of carrying your own tank, and k growing
    without bound is the tank failing to close: infeasible rather than merely
    expensive, which is the same condition Module 2 hits on delta*R >= 1.
    """
    t = C["tank_frac"]
    r_out = math.exp(dv_out / C["ve"])
    r_ret = math.exp(dv_ret / C["ve"])
    if t * (r_ret - 1.0) >= 1.0 or t * (r_out - 1.0) >= 1.0:
        return None
    k_out = 1.0 / (1.0 - t * (r_out - 1.0))
    k_ret = 1.0 / (1.0 - t * (r_ret - 1.0))
    return {"t": t, "R_out": r_out, "R_ret": r_ret,
            "k_out": k_out, "k_ret": k_ret,
            "budget": C["leo_cap"] / (k_out * r_out)}


def _cascade(C, R, hardware_kg, struct_frac, d0=None):
    """The closed-form payload solve, at one hardware mass and one f.

    `d0` is the dry mass that flies home besides the cargo and its structure:
    the return vehicle, and since calc 1.47.0 the part of the electric stage
    that flies home with it (`carried_ep`, `separate_ep_units`).  Hardware
    that flies home is in `d0` alone, never in `hardware_kg` as well.

    Working backward from arrival, with the return tank inside the post-burn
    mass and the outbound tank staged at the asteroid.

    TWO FORMS, AND THE DIFFERENCE IS ONE FACTOR OF R_ret.  Carrying the return
    propellant up from Earth means it is pushed through the outbound burn as
    dead mass, so it appears multiplied by the outbound mass ratio; making it
    at the asteroid means it never rides the outbound leg at all.  What does
    NOT drop out under ISRU is the return TANK: you can make propellant out
    there, not a pressure vessel, so the empty tank is launched either way.
    """
    t, k_ret, k_out = R["t"], R["k_ret"], R["k_out"]
    if d0 is None:
        d0 = C["cfg"].return_vehicle_dry_kg
    # s = 1 + tps_frac, and it multiplies the WHOLE returned stack rather than
    # adding to the structure fraction: the heat shield is sized on the payload
    # AND the dry return mass, because it is what the two of them arrive
    # behind.  At tps_frac = 0 it is exactly 1.0 and not one float below
    # differs from the propulsive case.
    s_tps = 1.0 + C["tps_frac"]
    if C["isru"]:
        denom = k_ret * s_tps * (1.0 + struct_frac) - 1.0
        bracket = R["budget"] - hardware_kg - k_ret * s_tps * d0
        if denom <= 0 or bracket <= 0:
            return None
        m_pay = bracket / denom
        dry = m_pay * (1.0 + struct_frac) + d0
        m_tps = C["tps_frac"] * dry
        m_after = k_ret * s_tps * dry
        m_rprop = m_after * (R["R_ret"] - 1.0)
        # The propellant is made there, so only the tank and the dry stack ride
        # the outbound leg.
        m_at = hardware_kg + d0 + struct_frac * m_pay + m_tps + t * m_rprop
    else:
        # In calc's association, k s R (1 + f) and k s d0 R: with a shield
        # (s > 1) the order moves the last bit, and a repair's ceiling is
        # this solve's payload.
        denom = k_ret * s_tps * R["R_ret"] * (1.0 + struct_frac) - 1.0
        bracket = R["budget"] - hardware_kg - k_ret * s_tps * d0 * R["R_ret"]
        if denom <= 0 or bracket <= 0:
            return None
        m_pay = bracket / denom
        dry = m_pay * (1.0 + struct_frac) + d0
        # 🚨  IN `max_return_payload_kg`'s GROUPING: the dry return mass is
        # formed first, d0 + f m, and the shield is tps (m + m_dry).  Summed
        # as hw + d0 + f m, the load sat one or two units in the last place
        # high on the gto raw winner 2014 UV210, and six electric-stage
        # columns with it.
        m_dry = d0 + struct_frac * m_pay
        m_tps = C["tps_frac"] * (m_pay + m_dry)
        m_after = k_ret * s_tps * dry
        m_rprop = m_after * (R["R_ret"] - 1.0)
        m_at = hardware_kg + m_dry + m_tps + t * m_rprop + m_rprop
    m_oprop = m_at * k_out * (R["R_out"] - 1.0)
    # 🚨  THE LOAD THE ELECTRIC STAGE IS SIZED ON IS NOT THE LOAD FLOWN, UNDER
    # ISRU.  calc's ISRU cascade returns a PLACEHOLDER -- the outbound
    # propellant of the EMPTY stack, (m_hw + k s d0)(k_out R_out - 1), and no
    # return propellant -- and `_ep_stage_kg` sizes the stage off exactly that
    # dict.  This used the real load, so every ISRU electric mission came out
    # with a stage several times too heavy and a different answer: 2016 YK at
    # `geo` DIFFERed on 62 columns and refused the run's own ratio outright.
    # Reproduced as the model associates it, and the page says so.
    # The two legs' loads as the stage sizing reads them, kept apart because
    # `separate_ep_units` sizes one unit per leg (`_ep_units`): under ISRU the
    # placeholder outbound load and NO return load, exactly as calc's cascade
    # dict carries them, so ISRU always flies the one stage.
    if C["isru"]:
        empty = hardware_kg + k_ret * s_tps * d0
        ep_out, ep_ret = empty * k_out * R["R_out"] - empty, 0.0
    else:
        ep_out, ep_ret = m_oprop, m_rprop
    m_prop_ep = ep_out + ep_ret
    # The one coefficient both branches turn on, reported rather than left for
    # a reader to reassemble.  `coef` is what multiplies the returning stack:
    # k_ret * s_tps, times R_ret when the return propellant is carried up from
    # Earth and not when it is made on site.  denom and bracket are then one
    # expression each in it, which is what makes the two branches one solve
    # rather than two, and it is the line the document shows.
    return dict(m_pay=m_pay, denom=denom, bracket=bracket, m_after=m_after,
                m_dry=(None if C["isru"] else m_dry),
                m_rprop=m_rprop, m_at=m_at, m_oprop=m_oprop, m_tps=m_tps,
                m_prop=m_oprop + m_rprop, m_prop_ep=m_prop_ep,
                ep_out=ep_out, ep_ret=ep_ret,
                s_tps=s_tps, d0=d0,
                struct_frac=struct_frac, hardware_kg=hardware_kg,
                coef=(k_ret * s_tps if C["isru"]
                      else k_ret * s_tps * R["R_ret"]))


def _ep_stage(C, m_prop):
    """Array, PPU and thruster for a stage that burns `m_prop` in t_burn.

    Three masses on two different quantities.  The array and the PPU scale with
    POWER; the thruster scales with THRUST, which owes nothing to efficiency,
    and that is the constraint a per-kW figure cannot express.

    All zero on a chemical stage.  A chemical mission flies impulsive burns, so
    there is no thrust time to size for and no power train to carry, and the
    zeros are what make the two shapes one code path rather than two.
    """
    if not C["electric"] or m_prop <= 0:
        return dict(power=0.0, thrust=0.0, array=0.0, ppu=0.0, thruster=0.0,
                    mass=0.0, thrust_yr=0.0)
    seconds = C["cfg"].ep_target_thrust_yr * 365.25 * 24.0 * 3600.0
    power = m_prop * C["ve"] * C["ve"] / (2.0 * C["thruster_eff"] * seconds)
    thrust = m_prop * C["ve"] / seconds
    # ⚠️  THE EP ARRAY TAKES THE BARE 1/r^2 FIGURE AND NOT THE ECLIPSE-DERATED
    # ONE.  It is in interplanetary cruise, in permanent sunlight; the
    # PROCESSING plant is the one standing in the body's shadow.  Using the
    # derated figure here would roughly double the array on every electric
    # mission in the model.
    array = power / C["w_bare"]
    ppu = power / 1000.0 * C["ppu_kg_per_kw"]
    thruster = thrust * C["thruster_kg_per_n"]
    return dict(power=power, thrust=thrust, array=array, ppu=ppu,
                thruster=thruster, mass=array + ppu + thruster,
                thrust_yr=C["cfg"].ep_target_thrust_yr)


def _ep_leg_unit(C, m_leg, t_leg_yr):
    """One electric unit that burns `m_leg` in `t_leg_yr` of thrusting.

    calc's `ep_power_required_w` and `ep_thrust_required_n` on one leg's own
    fuel and its own share of the thrust time, in the model's association:
    m ve ve / (2 eta t) and m ve / t, with t = y x 365.25 x 24 x 3600.  The
    shared stage (`_ep_stage`) writes its power as m ve^2; the two units are
    written as the model writes them, term for term.
    """
    if t_leg_yr <= 0 or m_leg <= 0:
        return dict(power=0.0, thrust=0.0, array=0.0, ppu=0.0, thruster=0.0,
                    mass=0.0, m=m_leg, t_yr=t_leg_yr)
    ve = C["isp"] * G0
    seconds = t_leg_yr * 365.25 * 24.0 * 3600.0
    power = m_leg * ve * ve / (2.0 * C["thruster_eff"] * seconds)
    thrust = m_leg * ve / seconds
    array = power / C["w_bare"] if C["w_bare"] > 0 else 0.0
    ppu = power / 1000.0 * C["ppu_kg_per_kw"]
    thruster = thrust * C["thruster_kg_per_n"]
    return dict(power=power, thrust=thrust, array=array, ppu=ppu,
                thruster=thruster, mass=array + ppu + thruster,
                m=m_leg, t_yr=t_leg_yr)


def _ep_units(C, cas, R, layout=None):
    """calc 1.47.0 `separate_ep_units` (General_Research rc-246): two electric
    units, one per leg, or the one shared stage flown home, whichever costs
    less launch mass.  calc's `_ep_units_kg`, term for term.

    The OUTBOUND unit burns the outbound fuel and stays at the body with the
    rig; the RETURN unit burns the return fuel and flies home.  They share the
    stage's thrust time, split t ~ sqrt(w m): a kilogram flown home costs

        w_ret = 1 + tps + (t + [no ISRU]) k_ret (1 + tps) (R_ret - 1)

    kilograms at launch, one left at the body costs 1.  The shared stage burns
    both legs and so flies home whole, at w_ret on all of its mass; it wins
    when w_ret x shared <= outbound unit + w_ret x return unit.  `share` is
    the part of the stage that flies home: 1.0 for the shared stage, the
    return unit's fraction of the pair otherwise.  With either leg empty, or
    no thrust time, it is the shared stage, flown home only if all of its
    fuel is the return leg's.  `layout` holds the choice for a whole solve
    (calc 1.50.0 `search_ep_layout`), "one" the shared stage, "two" the units;
    "free", like None, picks the lighter here.
    """
    m_out, m_ret = cas["ep_out"], cas["ep_ret"]
    total_t = C["cfg"].ep_target_thrust_yr
    shared = _ep_stage(C, cas["m_prop_ep"])
    shared["units"] = None
    if m_out <= 0.0 or m_ret <= 0.0 or total_t <= 0.0:
        shared["share"] = 1.0 if m_out <= 0.0 < m_ret else 0.0
        shared["w_ret"] = None
        return shared
    tps = C["tps_frac"]
    w_ret = 1.0 + tps + ((R["t"] + (0.0 if C["isru"] else 1.0))
                         * R["k_ret"] * (1.0 + tps) * (R["R_ret"] - 1.0))
    a_out = math.sqrt(m_out)
    a_ret = math.sqrt(w_ret * m_ret)
    t_out = total_t * a_out / (a_out + a_ret)
    t_ret = total_t - t_out
    out = _ep_leg_unit(C, m_out, t_out)
    ret = _ep_leg_unit(C, m_ret, t_ret)
    pair_kg = out["mass"] + ret["mass"]
    units = dict(out=out, ret=ret, a_out=a_out, a_ret=a_ret, w_ret=w_ret,
                 t_out=t_out, t_ret=t_ret,
                 # The shared stage it was weighed against, for the page.
                 shared={k: shared[k] for k in ("power", "thrust", "array",
                                                "ppu", "thruster", "mass")},
                 pair_kg=pair_kg, shared_cost=w_ret * shared["mass"],
                 pair_cost=out["mass"] + w_ret * ret["mass"])
    if (layout == "one" if layout in ("one", "two")
            else units["shared_cost"] <= units["pair_cost"]):
        shared.update(share=1.0, w_ret=w_ret, units=units, flew="shared")
        return shared
    thrust = out["thrust"] + ret["thrust"]
    return dict(power=out["power"] + ret["power"], thrust=thrust,
                array=out["array"] + ret["array"], ppu=out["ppu"] + ret["ppu"],
                # calc reports `thruster_kg` as the summed thrust times the
                # rate, not as the two units' thrusters added.
                thruster=thrust * C["thruster_kg_per_n"],
                mass=pair_kg, thrust_yr=total_t,
                share=(ret["mass"] / pair_kg if pair_kg > 0.0 else 0.0),
                w_ret=w_ret, units=units, flew="pair")


# The last guard the cascade refused on, for the message when every rung fails.
# Recorded rather than returned, so that `return None` stays one word at each
# of the nine sites that use it: a cascade that reported its own reason through
# its return value would have to be unpacked by every caller of every rung.
REFUSAL = []


def refuse(reason):
    """Record why the cascade could not close, and return the None it returns.

    🚨  THE MESSAGE WAS ABOUT THE WRONG THING.  When no rung of
    the ratio ladder closed, the derivation said "no concentration ratio closes
    a mission on this body" -- on a RAW row, where no ratio is involved and
    what actually refused was the launch stack against the vehicle's capacity.
    A refusal that names the wrong constraint sends the next reader to the
    wrong file.
    """
    REFUSAL.append(reason)
    return None


def refining_energy(C, payload, mix):
    """Wh the flown refinery spends on this hold (calc v1.25.0), or 0.0.

    A raw hold is the body's proportions, so it is the payload times the
    fraction-weighted energy per kilogram; a concentrated one is the knapsack's
    mix, each phase at its own energy, summed in the mix's own order.
    """
    if not C.get("refinery") or payload <= 0:
        return 0.0
    if mix is None:
        return payload * C["refine_raw_wh"]
    total = 0.0
    for name, kg in mix.items():
        total += kg * C["refine_wh"].get(name, 0.0)
    return total


def refinery_plant(C, hold, stay_yr):
    """The plant that puts `hold` through in `stay_yr`: Module 3's throughput
    per kilogram of plant, as `refinery_plant_kg` (spacevalue.cargo)."""
    rate = C.get("refinery_rate", 0.0)
    if hold <= 0 or stay_yr <= 0 or rate <= 0:
        return 0.0
    return hold / (stay_yr * rate)


def isru_plant(C, prop_kg, stay_yr):
    """calc v1.32.0: the plant that makes `prop_kg` of propellant in
    `stay_yr`, at Module 3's "ISRU propellant plant throughput".  The same
    formula as the refinery, `refinery_plant_kg`, at a different rate."""
    rate = C.get("isru_plant_rate", 0.0)
    if prop_kg <= 0 or stay_yr <= 0 or rate <= 0:
        return 0.0
    return prop_kg / (stay_yr * rate)


ISRU_OPEX_BEFORE_V132 = 50.0     # calc's flat $/kg until 1.32.0 retired it


def isru_processing_terms(C, archived):
    """calc v1.32.0's two ISRU settings, settled off the ROW.

    THE PLANT AND ITS ENERGY.  calc charges them only for a propellant Module 3
    says must be processed (hydrolox), and a charged plant is always positive,
    so `isru_plant_kg` > 0 on the row is positive proof the term ran.  A row
    with the column at 0.0 made nothing that needs processing or ran with
    `model_isru_processing` off, and a row without it predates the term; all
    three are derived with no plant, which is what each run flew.

    THE FLAT $/kg.  It was $50 until 1.32.0 retired it, and a mass does not
    carry its price, but `return_prop_cost_usd` over `m_return_prop_kg` does:
    on an ISRU row that line is the propellant made times the rate.  The
    recovered rate snaps to this process's config or to the old $50 where it
    agrees to 1e-9, because dividing introduces a rounding the run never made;
    otherwise it is used as recovered.  The page says which.
    """
    cfg = C["cfg"]
    row = archived if archived is not None else {}
    plant = row.get("isru_plant_kg") if hasattr(row, "get") else None
    on = (C["isru"] and plant is not None and not pd.isna(plant)
          and float(plant) > 0.0)
    C["isru_processing"] = on
    C["isru_wh"] = (float(C["pro"]["isru_processing_wh_per_kg"]) if on else 0.0)
    C["isru_plant_rate"] = (C["val"]("ISRU propellant plant throughput")
                            if on else 0.0)
    opex, how = float(cfg.isru_processing_usd_per_kg), "this process's config"
    if not C["isru"]:
        # A run older than 1.32.0 had $50 here, and it does not matter:
        # the rate bills propellant made on site, and this mission makes none.
        how += "; inert, because this mission makes no propellant on site"
    if C["isru"] and hasattr(row, "get"):
        cost, mass = row.get("return_prop_cost_usd"), row.get("m_return_prop_kg")
        if (cost is not None and mass is not None and not pd.isna(cost)
                and not pd.isna(mass) and float(mass) > 0):
            got = float(cost) / float(mass)
            for want, said in ((float(cfg.isru_processing_usd_per_kg),
                                "this process's config, which the row agrees with"),
                               (ISRU_OPEX_BEFORE_V132,
                                "calc's flat $50/kg, retired at 1.32.0; the row "
                                "was billed it")):
                if abs(got - want) <= 1e-9 * max(abs(want), 1.0):
                    opex, how = want, said
                    break
            else:
                opex, how = got, ("recovered from the row: <i>return_prop_cost_usd"
                                  "</i> over <i>m_return_prop_kg</i>")
    C["isru_opex"], C["isru_opex_how"] = opex, how


def repair_ceiling(rep):
    """The payload ceiling a repair priced the mission again under: the
    closed form at the settled hardware for an overshoot, and the repair's
    own closed form for the feed budget and the plant ceiling.  calc 1.50.0's
    last repair aims under it, at `aim` of it."""
    return repair_closed_form(rep) * rep["aim"]


def repair_closed_form(rep):
    """The payload that meets the ceiling a solve broke, before any aim."""
    return rep["refit"]["m_pay"] if "refit" in rep else rep["ceiling"]


def repair_chain(rep):
    """Every repair a solve was priced under, the first the model made
    first: each link's `prev` is the repair the solve it broke ran under."""
    chain = []
    while rep:
        chain.append(rep)
        rep = rep.get("prev")
    return chain[::-1]


def mass_and_clock(C, B, DV, ratio, cap=None, depth=0, attempt=None,
                   damped0=0, relax=None, resize=True, layout=None):
    """The coupled sizing loop, then the mission actually flown.

    Seven quantities in one ring: payload sets the feed, the feed sets the dig
    and the power, the power sets the array, the array is hardware, and hardware
    comes out of the payload; and separately the payload sets the water in the
    hold, which sets the sealed containment, which is payload-proportional and
    so folds into f.  ISRU adds an eighth, because propellant made on site is
    rock the same rig has to dig before any ore, and boil-off a ninth, because
    the stay decides how much of the return propellant is still there.  Fixed-
    point iteration solves the ring rather than assuming any leg of it away.

    TWO THINGS THE MODEL DOES THAT LOOK LIKE OVERSIGHTS AND ARE NOT, and both
    have to be reproduced or the launch mass comes out over the vehicle.  The
    cascade is NOT re-solved once the loop converges: the payload carried
    forward is the last one solved INSIDE the loop, at the previous pass's
    hardware.  And the electric stage is never re-sized after that either, so it
    is sized on a propellant load a couple of kilograms above the one the
    settled stack flies.  Only the plant, the seal and the ISRU books are
    settled.
    """
    cfg = C["cfg"]
    # calc 1.50.0 `search_ep_layout`: the lighter layout of each pass, one
    # shared stage throughout and one unit per leg throughout are three
    # missions, each solved and priced whole, and the best on the objective
    # flies (the first on a tie).  Under ISRU the stage is sized with no return
    # fuel, where all three are the same mission.
    if (C["electric"] and C["ep_units"] and C["ep_search"] and layout is None
            and not C["isru"]):
        pair = []
        for how in ("free", "one", "two"):
            m = mass_and_clock(C, B, DV, ratio, cap, depth, attempt, damped0,
                               relax, resize, how)
            got = priced_candidate(C, B, DV, ratio, m, resize)
            pair.append((got["ladder"]["best"]["obj"] if got
                         else float("inf"), got))
        won = min(pair, key=lambda p: p[0])[1]
        if won is None:
            return None
        won["M"]["layout_pair"] = [p[0] for p in pair]
        return won["M"]
    isru = C["isru"]
    # 🚨  ISRU IS EXEMPT FROM BOIL-OFF, and not as a kindness: the propellant
    # is made at the asteroid on departure rather than held in a tank from
    # launch, so there is no hold time for it to boil away over.
    models_boiloff = (cfg.model_propellant_boiloff and C["boiloff_pct"] > 0
                      and not isru)
    outbound_yr = max(0.5, TAU_CRUISE_FIT_YR_PER_M_S * DV["dv_out"])
    throughput = C["rate_kg_yr"] * cfg.max_mining_duration_yr
    phases = C["phases"]
    plant_kg = ep_kg = 0.0
    refinery_kg = 0.0            # calc v1.25.0, 0.0 unless the refinery flew
    isru_feed = isru_prop = 0.0
    struct = cfg.return_structure_frac_of_payload
    # 🚨  THE STAY IS IN THE CONVERGENCE TEST, AND LEAVING IT OUT COSTS A PASS.
    # It feeds nothing else unless the propellant boils off, so it reads like a
    # term that cannot matter -- and it does not matter to any VALUE, only to
    # WHEN the loop stops.  The model carries the last in-loop cascade rather
    # than re-solving at the settled hardware, so a loop that breaks one pass
    # early carries a different payload, and every mass downstream of it moves
    # by about a tenth of a percent.  Cislunar happened to agree;
    # `earth_surface` came out 0.06% over the vehicle and the cascade correctly
    # refused a mission the model flies.  Initialised exactly as the model
    # does, at the floor plus the wait.
    stay_est = cfg.station_keeping_floor_yr + DV["window_wait"]
    # calc v1.45.0 `model_return_coast_boiloff`: the fuel left after the
    # departure burn is B x what capture needs, so R = Rd (1 + B (Rc - 1)),
    # a storage ratio folded into the return delta-v the loop starts from.
    # The clock and every physical delta-v stay on `DV["dv_ret"]`.
    dv_ret_stored = DV["dv_ret"]
    coast = None
    if (C["gr"]["model_return_coast_boiloff"] and cfg.model_propellant_boiloff
            and C["boiloff_pct"] > 0 and DV["dv_capture"] > 0):
        cruise_yr = max(0.5, TAU_CRUISE_FIT_YR_PER_M_S * DV["dv_ret"])
        r_capture = math.exp(DV["dv_capture"] * C["dv_penalty"]
                             / (C["isp"] * G0))
        b_coast = math.exp(C["boiloff_pct"] / 100.0 * cruise_yr * 365.25)
        r_coast = (math.exp(DV["dv_ret"] / (C["isp"] * G0)) / r_capture
                   * (1.0 + math.exp(C["boiloff_pct"] / 100.0 * cruise_yr
                                     * 365.25) * (r_capture - 1.0)))
        dv_ret_stored = C["isp"] * G0 * math.log(r_coast)
        coast = dict(cruise_yr=cruise_yr, r_capture=r_capture,
                     b_coast=b_coast, r_coast=r_coast, stored=dv_ret_stored)
    dv_ret_eff = dv_ret_stored
    boiloff_factor = 1.0
    # The hold the LAST pass's boil-off was taken over, kept so the page can
    # write the factor out rather than assert it.
    hold_yr = boiloff_stay = 0.0
    passes, cas, ep, R = [], None, None, None
    # calc v1.28.0, `damp_sizing_loop`: a pass after the first that does not
    # close steps the state back toward the last one that did, halving the
    # step, instead of refusing.  Only for a run that did it: a row with no
    # `sizing_damped` column predates the damping, and its run refused here.
    # The containment fraction is carried as its own state, as the model
    # carries it, rather than recovered from `struct`, because the model
    # blends the fraction and `struct - f_str` is not always it to the bit.
    import master
    damp = bool(C.get("damp"))
    blends = damp or bool(relax)
    step, damped, settled = 1.0, 0, False
    base = target = None
    held_frac = 0.0
    backoffs = []
    i, limit = 0, 12
    # calc 1.47.0 `separate_ep_units`: the part of the electric stage that
    # flies home, as a share of it, from the pass that last sized it.  Not
    # blended: the model carries the share of the last pass that closed.
    # `carry_ep_home` (calc 1.39.0, off by default) flies all of it home, and
    # the units supersede it.  With neither, nothing flies home and every
    # expression below is the one-way stage's to the bit: `- 0.0`, `+ 0.0`.
    ep_share = 0.0
    d_ret = carried = 0.0

    def carried_kg(ep_mass):
        """The electric stage's mass that flies home, as calc writes it."""
        return (ep_mass * ep_share if C["ep_units"]
                else ep_mass if C["carry_ep_home"] else 0.0)

    def back_off(why):
        """Halve the step and blend back, or refuse as the model does."""
        nonlocal step, damped, limit, plant_kg, ep_kg, refinery_kg
        nonlocal isru_feed, isru_prop, stay_est, held_frac, struct
        if not damp or base is None:
            return refuse(why)
        step *= 0.5
        damped += 1
        if step < master._DAMP_MIN_STEP:
            return refuse(why + ", at every step the damped loop backs off to")
        if damped == 1:
            limit += master._DAMP_EXTRA_PASSES
        backoffs.append({"n": i, "hw_tried": hw_in, "why": why, "step": step})
        # Term by term, b + step (t - b): the model's own blend, written out.
        (plant_kg, ep_kg, refinery_kg, isru_feed, isru_prop, stay_est,
         held_frac) = tuple(b + step * (t - b) for b, t in zip(base, target))
        struct = cfg.return_structure_frac_of_payload + held_frac
        return False

    feed_budget = C["gr"]["model_isru_feed_budget"]
    # calc 1.50.0 `finish_settle_repairs`: past the third repair, one more is
    # tried and aims 1% under the ceiling, and it only ever stands in for a
    # refusal: the two repairs a mission can fly without take no answer it
    # rescued.
    last_repair = master._EXACT_REPAIRS + bool(C["finish_repairs"])
    aim = master._LAST_AIM if depth >= master._EXACT_REPAIRS else 1.0

    def stands(m):
        """Whether a repair the mission can do without gave an answer to fly
        in its place: one, and not one the last repair rescued."""
        if m is None or not C["finish_repairs"]:
            return m is not None
        got = priced_candidate(C, B, DV, ratio, m, resize)
        return got is not None and got["M"]["repairs"] <= master._EXACT_REPAIRS

    def refit_to_feed_budget(payload_kg, fuel_feed, feed_per_payload, f_str,
                             where):
        """calc v1.37.0 `model_isru_feed_budget`: the mission again, at the
        payload whose ore and fuel feed together fill the budget.  Fuel feed
        is linear in payload through the return stack, so that payload is a
        closed form."""
        budget = min(throughput, B["mineable"])
        # The loop's return dry mass, carried EP and all, as the model's
        # closure reads it at whichever site calls.
        dry = d_ret
        per_load = fuel_feed / (payload_kg * (1.0 + f_str) + dry)
        ceiling = ((budget - per_load * dry)
                   / (feed_per_payload + per_load * (1.0 + f_str)))
        if not 0.0 < ceiling < payload_kg or depth >= last_repair:
            return refuse("the ore and the ISRU feed together exceed what the "
                          "rig can dig or the body allows, and no smaller "
                          "payload fits")
        over = {"kind": "feed_budget", "where": where, "m_pay": payload_kg,
                "fuel_feed": fuel_feed, "feed_per_payload": feed_per_payload,
                "f_str": f_str, "budget": budget, "per_load": per_load,
                "ceiling": ceiling, "dry": dry, "aim": aim, "prev": attempt}
        return mass_and_clock(C, B, DV, ratio, ceiling * aim, depth + 1, over,
                              damped0 + damped, resize=resize,
                              layout=layout)

    def refit_to_plant_ceiling(payload_kg, watts, dig_yr, where):
        """calc v1.38.0 `refit_rtg_ceiling`: the mission again, at the
        payload the radioisotope ceiling allows.  Draw is proportional to
        payload on a floor stay; past the floor a bigger dig only takes
        longer, so the step goes to the floor first and the ceiling step
        follows.  The margin keeps a draw solved at the ceiling from failing
        on its own rounding."""
        if not C["gr"]["refit_rtg_ceiling"] or depth >= last_repair:
            return refuse("the radioisotope plant exceeds `rtg_max_power_w`")
        scale = min(cfg.rtg_max_power_w / watts,
                    cfg.station_keeping_floor_yr / dig_yr)
        ceiling = payload_kg * scale * (1.0 - 1e-9)
        over = {"kind": "rtg_ceiling", "where": where, "m_pay": payload_kg,
                "watts": watts, "dig_yr": dig_yr, "scale": scale,
                "p_max": cfg.rtg_max_power_w,
                "floor": cfg.station_keeping_floor_yr, "ceiling": ceiling,
                "aim": aim, "prev": attempt}
        return mass_and_clock(C, B, DV, ratio, ceiling * aim, depth + 1, over,
                              damped0 + damped, resize=resize,
                              layout=layout)

    while i < limit:
        i += 1
        if models_boiloff:
            # Folded into an EFFECTIVE return delta-v rather than bolted onto
            # the cascade: m_return_prop scales with (R_ret - 1), so inflating
            # that term by the boil-off factor is exactly
            # R_eff = 1 + (R_ret - 1) * k, and the closed form is untouched.
            hold_yr = outbound_yr + stay_est
            boiloff_stay = stay_est
            boiloff_factor = math.exp(C["boiloff_pct"] / 100.0 * hold_yr * 365.25)
            r_ret_raw = math.exp(dv_ret_stored / C["ve"])
            dv_ret_eff = C["ve"] * math.log(1.0 + (r_ret_raw - 1.0) * boiloff_factor)
        # calc v1.32.0: the ISRU plant, derived from the propellant made and
        # the stay rather than carried, so it moves and blends with them.
        iplant_in = (isru_plant(C, isru_prop, stay_est - DV["window_wait"])
                     if C.get("isru_plant_rate", 0.0) > 0 else 0.0)
        hw_in = (cfg.mining_hardware_kg + plant_kg + ep_kg + refinery_kg
                 + iplant_in)
        # Hardware that flies home is in the return dry mass and not in the
        # hardware the outbound leg delivers, so the solve carries it once.
        carried = carried_kg(ep_kg)
        d_ret = cfg.return_vehicle_dry_kg + carried
        R = _ratios(C, DV["dv_out"], dv_ret_eff)
        if R is None:
            if back_off("the tank cannot close: delta (R - 1) >= 1 on this propellant") is None:
                return None
            continue
        cas = _cascade(C, R, hw_in - carried, struct, d_ret)
        if cas is None:
            if back_off("the mass cascade does not converge at this hardware mass") is None:
                return None
            continue
        if C["electric"] and C["ep_units"]:
            ep = _ep_units(C, cas, R, layout)
            new_share = ep["share"]
        else:
            ep = _ep_stage(C, cas["m_prop_ep"])
            new_share = ep_share
        trial_pay = min(cas["m_pay"], B["mineable"],
                        max(0.0, throughput - isru_feed))
        # calc v1.27.0: a repair's payload ceiling; see the refusal below.
        if cap is not None and trial_pay > cap:
            trial_pay = cap
        if trial_pay <= 0:
            return refuse("no payload is left once the rig, the plant and the feed are paid")
        new_isru_prop = new_isru_feed = 0.0
        if isru:
            # Propellant made on site is dug before it is burnt, so it takes
            # its share of the rig's throughput ahead of any ore.  A rig that
            # cannot dig its own fuel in the time allowed does not fly.
            new_isru_prop = ((trial_pay + d_ret
                              + struct * trial_pay)
                             * (1.0 + C["tps_frac"]) * (R["R_ret"] - 1.0))
            # With the feed budget on, the loop's fuel carries the return
            # tank the settled fuel carries, so both books agree.
            if feed_budget:
                new_isru_prop *= R["k_ret"]
            new_isru_feed = new_isru_prop * C["isru_feed_per_kg_prop"]
            if new_isru_feed >= throughput or new_isru_feed >= B["mineable"]:
                if feed_budget:
                    return refit_to_feed_budget(
                        trial_pay, new_isru_feed,
                        ratio if C["beneficiated"] else 1.0, struct, "loop")
                return refuse("the ISRU feed alone exceeds what the rig can dig or the body allows")
        # A raw mission digs exactly what it flies: there is no feed above
        # the payload, so no ratio, and the hold is the body's own mix.
        trial_feed = (min(trial_pay * ratio,
                          max(0.0, throughput - new_isru_feed),
                          max(0.0, B["mineable"] - new_isru_feed))
                      if C["beneficiated"] else trial_pay)
        trial_dig = max((trial_feed + new_isru_feed) / C["rate_kg_yr"],
                        cfg.station_keeping_floor_yr)
        # 🚨  RAW WATER IS THE BODY'S ICE FRACTION, NOT THE HOLD'S WATER PHASE.
        # Concentrating lets the knapsack decide how much water to carry, and
        # it will leave water behind for a denser-value phase; not
        # concentrating means the cargo IS the body's composition, so the ice
        # fraction applies directly.  Deriving it from the phase mix instead
        # gave this body a water cargo the model does not fly, and therefore a
        # 194 kg solar plant the model does not launch -- which moved the
        # payload by 0.7% and every cost downstream of it.
        trial_mix = (knapsack(trial_pay, trial_feed, phases,
                              C["recovery"])["mix"]
                     if C["beneficiated"] else None)
        water = (trial_mix.get("water", 0.0)
                 if C["beneficiated"] else trial_pay * C["ice_frac"])
        # 🚨  A RAW, NON-ISRU MISSION SIZES NO PLANT FOR ITS DIG.  The model
        # calls `processing_power_w` only when beneficiating or making
        # propellant, so for run-of-mine ore the ONLY thing that can create a
        # draw is water liberation -- and a body with no ice therefore flies no
        # power system at all.  Charging the dig here gave one mission a 194 kg
        # plant the model never launches.  The dig still costs TIME, which is
        # what bounds the payload; it just does not cost watts.
        # calc v1.36.0 `model_raw_excavation_power`, on by default since
        # 1.45.0, ends that: every extracted kilogram charges the array.
        draw = 0.0
        if C["beneficiated"] or isru or C["gr"]["model_raw_excavation_power"]:
            draw += (C["dig_wh"] * (trial_feed + new_isru_feed)
                     + (C["benef_wh"] * trial_pay if C["beneficiated"] else 0.0)
                     ) / hours(trial_dig)
        liberated = 0.0
        if cfg.model_water_liberation:
            liberated = (new_isru_prop * C["isru_water_per_kg_prop"]
                         if isru else 0.0) + water
            if liberated > 0:
                draw += C["water_wh"] * liberated / hours(trial_dig)
        # calc v1.25.0: the refinery's draw over the same stay, and the plant
        # that puts the hold through in it.  A raw hold is the body's own
        # proportions; a concentrated one is the knapsack's mix.
        new_refinery = 0.0
        refine = refining_energy(C, trial_pay, trial_mix)
        if refine > 0 and trial_dig > 0:
            draw += refine / hours(trial_dig)
            new_refinery = refinery_plant(C, trial_pay, trial_dig)
        # calc v1.32.0: splitting the water and liquefying the gases.
        if C.get("isru_wh", 0.0) > 0 and trial_dig > 0:
            draw += C["isru_wh"] * new_isru_prop / hours(trial_dig)
        # A radioisotope plant is not expensive over the ceiling, it is
        # UNAVAILABLE: DOE's goal is 1.5 kg of Pu-238 a year by 2026, a third
        # of one MMRTG's fuel for the whole world.
        if C["power_source"] == "rtg" and draw > cfg.rtg_max_power_w:
            return refit_to_plant_ceiling(trial_pay, draw, trial_dig, "loop")
        new_plant = draw / C["plant_w_per_kg"] if draw > 0 else 0.0
        new_frac = C["contain_per_kg"] * min(1.0, water / trial_pay)
        new_stay = trial_dig + DV["window_wait"]
        passes.append({"n": i, "hw_in": hw_in, "f_used": struct,
                       "m_pay": cas["m_pay"], "ep": ep["mass"],
                       "plant": new_plant, "feed": trial_feed,
                       "dig": trial_dig, "water": water, "c_frac": new_frac,
                       "refinery": new_refinery,
                       "stay": new_stay, "isru_feed": new_isru_feed,
                       # calc v1.28.0: the state this pass was SOLVED at,
                       # and the step it was blended at (1.0 for a pass
                       # that took the previous pass's sizing whole).
                       "plant_in": plant_kg, "ep_in": ep_kg,
                       "refinery_in": refinery_kg,
                       "isru_plant_in": iplant_in, "step": step,
                       # calc 1.47.0: what flew home in this pass's solve,
                       # and the share the stage it sized will fly home.
                       "carried_in": carried, "d_ret": d_ret,
                       "share_in": ep_share, "share": new_share})
        # Five tests, in the model's own order and with its own tolerances:
        # three masses and the stay relative at 1%, the containment fraction
        # absolute at 1e-4 because it is a fraction and not a mass.
        settled = (abs(new_plant - plant_kg) <= 0.01 * max(new_plant, 1.0)
                   and abs(ep["mass"] - ep_kg) <= 0.01 * max(ep["mass"], 1.0)
                   and abs(new_isru_feed - isru_feed) <= 0.01 * max(new_isru_feed, 1.0)
                   and abs(new_stay - stay_est) <= 0.01 * max(new_stay, 1.0)
                   and abs(new_refinery - refinery_kg)
                   <= 0.01 * max(new_refinery, 1.0)
                   and abs(new_frac - held_frac) <= 1e-4)
        if blends:
            base = (plant_kg, ep_kg, refinery_kg, isru_feed, isru_prop,
                    stay_est, held_frac)
            target = (new_plant, ep["mass"], new_refinery, new_isru_feed,
                      new_isru_prop, new_stay, new_frac)
        if settled or step == 1.0:
            plant_kg, ep_kg = new_plant, ep["mass"]
            refinery_kg = new_refinery
            isru_feed, isru_prop = new_isru_feed, new_isru_prop
            stay_est = new_stay
            held_frac = new_frac
        else:
            # The model's blend, b + step (t - b), term by term.
            (plant_kg, ep_kg, refinery_kg, isru_feed, isru_prop, stay_est,
             held_frac) = tuple(b + step * (t - b)
                                for b, t in zip(base, target))
        struct = cfg.return_structure_frac_of_payload + held_frac
        ep_share = new_share
        if settled:
            break
        if relax and not damped:
            # A relaxed solve halves its step once, after the first pass
            # that did not settle, and gets the damped loop's extra passes.
            step = 0.5
            damped += 1
            limit += master._DAMP_EXTRA_PASSES
    # A damped loop must settle: a blend's stage was sized for neither of the
    # stacks it lies between, so the model refuses one that runs out of passes.
    if damped and not settled:
        return refuse("the damped sizing loop did not settle in its passes")
    # calc v1.38.0 `relax_oscillating_sizing`: a loop that ran out of passes
    # without settling is solved twice more from the top, once flying its
    # last pass as it always has and once at half steps, and the better
    # mission on the objective is the one priced.  The last pass stays in
    # the running because relaxing can fail where the update is too steep.
    if C["gr"]["relax_oscillating_sizing"] and not settled and relax is None:
        # Each is the whole candidate, its programme and any resized load
        # included (`priced_candidate`), as calc compares two full solves.
        pair = []
        for how in (False, True):
            m = mass_and_clock(C, B, DV, ratio, cap, depth, attempt,
                               damped0 + damped, how, resize=resize,
                               layout=layout)
            got = priced_candidate(C, B, DV, ratio, m, resize)
            pair.append((got["ladder"]["best"]["obj"] if got
                         else float("inf"), got))
        won = min(pair, key=lambda p: (rescued(p[1], depth), p[0]))[1]
        if won is None:
            return None
        won["M"]["relax_pair"] = [p[0] for p in pair]
        # Which solve ran out of passes (the repairs before it, plus one),
        # and which of the two was flown: a repair inside either re-solve
        # solves again with no relax rule, as calc's `_solved_under` does,
        # so the flown solve's own `relaxed` cannot say.
        won["M"]["relax_depth"] = depth
        won["M"]["relax_half"] = won is pair[1][1]
        return won["M"]

    # The mission actually flown: the loop's payload, capped by volume, with
    # the plant, the seal and the ISRU books re-settled on it and the stack
    # rebuilt underneath.  Propellant made on site comes off BOTH budgets
    # before any ore is loaded, which is the cost of ISRU and the part a flat
    # $/kg charge left out.
    vol_cap = 0.25 * C["fairing_m3"] * 1000.0 * C["rho"]
    # The ISRU feed the PAYLOAD was netted against is the loop's, and the one
    # reported below is re-settled on the stack actually flown; the page
    # shows both, so it keeps the first under its own name.
    isru_feed_loop, isru_prop_loop = isru_feed, isru_prop
    ore_throughput = max(0.0, throughput - isru_feed)
    ore_mineable = max(0.0, B["mineable"] - isru_feed)
    if (feed_budget and isru and depth < master._EXACT_REPAIRS
            and (trial_pay * (ratio if C["beneficiated"] else 1.0) + isru_feed)
            > min(throughput, B["mineable"]) + 1e-6):
        refit = refit_to_feed_budget(
            trial_pay, isru_feed, ratio if C["beneficiated"] else 1.0, struct,
            "before settling")
        if stands(refit):
            return refit
    demand = min(cas["m_pay"], ore_mineable)
    if cap is not None and demand > cap:
        demand = cap
    # ⚠️  THE THROUGHPUT CAP BOUNDS DIFFERENT THINGS IN THE TWO ORE STATES.
    # Concentrating means the rig digs FEED and flies product, so throughput
    # caps the feed below and not the payload here; not concentrating means the
    # two are the same rock and it caps the payload directly.
    m_pay = (min(demand, vol_cap) if C["beneficiated"]
             else min(demand, vol_cap, ore_throughput))
    if m_pay <= 0:
        return refuse("no payload is left once the rig, the plant and the feed are paid")
    # calc v1.45.0 `reclose_volume_capped_hold`: a hold the fairing clipped
    # is solved again with the volume as its ceiling, so the loop closes on
    # the payload flown.  Where that solve fails the clipped one stands.
    if (C["gr"]["reclose_volume_capped_hold"] and models_boiloff
            and not demand <= vol_cap and m_pay == vol_cap
            and depth < master._EXACT_REPAIRS):
        again = mass_and_clock(C, B, DV, ratio, vol_cap, depth + 1,
                               {"kind": "reclose", "m_pay": demand,
                                "vol_cap": vol_cap, "ceiling": vol_cap,
                                "aim": aim, "prev": attempt},
                               damped0 + damped, resize=resize,
                              layout=layout)
        if stands(again):
            return again
    feed = (max(min(m_pay * ratio, ore_throughput, ore_mineable), m_pay)
            if C["beneficiated"] else m_pay)
    load = (knapsack(m_pay, feed, phases, C["recovery"])
            if C["beneficiated"] else raw_hold(m_pay, phases, C["bulk"]))
    water = (load["mix"].get("water", 0.0) if C["beneficiated"]
             else m_pay * C["ice_frac"])
    c_frac = C["contain_per_kg"] * min(1.0, water / m_pay)
    f_eff = cfg.return_structure_frac_of_payload + c_frac

    d0 = cfg.return_vehicle_dry_kg
    m_dry = d0 + f_eff * m_pay
    # calc 1.47.0: the part of the settled electric stage that flies home.
    # Outside `m_dry`, which reports the return vehicle and its structure,
    # and inside everything that rides the return burn: the shield, the
    # post-burn mass and so the return fuel.  It is hardware, so the stage
    # is delivered whole in `hw` below and counted once.
    carried = carried_kg(ep["mass"])
    # The heat shield is sized on the stack it arrives behind, so it is
    # re-settled here on the payload the mission actually flies, exactly as
    # the plant and the seal are.  Zero on a propulsive return.
    m_tps = C["tps_frac"] * (m_pay + m_dry + carried)
    m_after = R["k_ret"] * (1.0 + C["tps_frac"]) * (
        m_pay * (1.0 + f_eff) + d0 + carried)
    m_rprop = m_after * (R["R_ret"] - 1.0)
    m_tank_ret = R["t"] * m_rprop
    if isru:
        # Settled at the payload actually flown, so the feed and the dig time
        # below describe the same mission the cost model prices.  ⚠️  The
        # re-check is against the rig's WHOLE throughput, not against the ore
        # budget computed above: that budget was netted off the LOOP's estimate
        # of the ISRU feed, and this is the settled one.
        isru_prop = m_rprop
        isru_feed = isru_prop * C["isru_feed_per_kg_prop"]
        if feed_budget:
            if isru_feed + feed > min(throughput, B["mineable"]) + 1e-6:
                return refit_to_feed_budget(m_pay, isru_feed, feed / m_pay,
                                            f_eff, "settled")
        elif isru_feed + feed > throughput + 1e-6:
            return refuse("the feed exceeds what the rig can dig in the time")
    isru_water = isru_prop * C["isru_water_per_kg_prop"] if isru else 0.0

    dig_yr = max((feed + isru_feed) / C["rate_kg_yr"],
                 cfg.station_keeping_floor_yr)
    draw = 0.0
    if C["beneficiated"] or isru or C["gr"]["model_raw_excavation_power"]:
        draw += (C["dig_wh"] * (feed + isru_feed)
                 + (C["benef_wh"] * m_pay if C["beneficiated"] else 0.0)
                 ) / hours(dig_yr)
    # Before calc 1.35.0 the flag gated the hold's water alone.
    liberated = (isru_water + water if cfg.model_water_liberation
                 else 0.0 if C["liberation_whole"] else isru_water)
    if liberated > 0:
        draw += C["water_wh"] * liberated / hours(dig_yr)
    refine = refining_energy(C, m_pay,
                             load["mix"] if C["beneficiated"] else None)
    refine_draw = refinery_kg = 0.0
    if refine > 0 and dig_yr > 0:
        refine_draw = refine / hours(dig_yr)
        draw += refine_draw
        refinery_kg = refinery_plant(C, m_pay, dig_yr)
    # calc v1.32.0: the ISRU plant and its draw, at the propellant made.
    isru_draw = isru_plant_kg = 0.0
    if C.get("isru_wh", 0.0) > 0 and isru_prop > 0 and dig_yr > 0:
        isru_draw = C["isru_wh"] * isru_prop / hours(dig_yr)
        draw += isru_draw
        isru_plant_kg = isru_plant(C, isru_prop, dig_yr)
    if C["power_source"] == "rtg" and draw > cfg.rtg_max_power_w:
        return refit_to_plant_ceiling(m_pay, draw, dig_yr, "settled")
    plant_kg = draw / C["plant_w_per_kg"] if draw > 0 else 0.0
    hw = (cfg.mining_hardware_kg + plant_kg + ep["mass"] + refinery_kg
          + isru_plant_kg)

    # Under ISRU only the empty tank rides the outbound leg; the propellant is
    # made at the far end.
    m_at = (hw + m_dry + m_tps + m_tank_ret
            + (0.0 if isru else m_rprop))
    m_oprop = m_at * R["k_out"] * (R["R_out"] - 1.0)
    m_tank_out = R["t"] * m_oprop
    m_launch = m_at + m_tank_out + m_oprop
    if m_launch > C["leo_cap"] * (1.0 + C.get("launch_rtol", 0.0)):
        # calc v1.27.0, `repair_settled_overshoot`: the settled plant made the
        # stack heavier than the one the closed form was solved at, so the
        # payload is re-solved at the settled hardware and the mission priced
        # again with that as its ceiling.  Only for a run that did it: a row
        # with no `settle_repairs` column predates the repair, and its run
        # refused here.
        if C.get("repair") and depth < last_repair:
            refit = _cascade(C, R, hw - carried, f_eff, d0 + carried)
            ceiling = refit["m_pay"] if refit else 0.0
            if 0.0 < ceiling < m_pay:
                # What the page needs to show the repair rather than assert
                # it: the attempt that overshot, and the solve at its hardware.
                over = {"m_pay": m_pay, "hw": hw, "f_eff": f_eff,
                        "m_launch": m_launch, "refit": refit,
                        "budget": R["budget"], "carried": carried,
                        "aim": aim, "prev": attempt}
                return mass_and_clock(C, B, DV, ratio, ceiling * aim, depth + 1, over,
                                      damped0 + damped, resize=resize,
                              layout=layout)
        return refuse("the launch stack exceeds the vehicle's capacity to LEO")
    # calc v1.45.0 `model_launch_liquid_volume`: the propellant loaded on
    # Earth must fit the fairing at its own density.  Both books are affine
    # in payload at this hardware, so the payload that fits is one step.
    if C["gr"]["model_launch_liquid_volume"]:
        liquid = m_oprop + (0.0 if isru else m_rprop)
        room = C["fairing_m3"] * 1000.0 * float(C["pro"]["density_kg_per_L"]
                                                or 0.0)
        if 0.0 < room < liquid:
            if depth >= last_repair:
                return refuse("the propellant does not fit the fairing and "
                              "the repair depth is spent")
            per_after = R["k_ret"] * (1.0 + C["tps_frac"]) * (1.0 + f_eff)
            per_return = per_after * (R["R_ret"] - 1.0)
            per_out = ((f_eff + C["tps_frac"] * (1.0 + f_eff)
                        + R["t"] * per_return
                        + (0.0 if isru else per_return))
                       * R["k_out"] * (R["R_out"] - 1.0))
            per_liquid = per_out + (0.0 if isru else per_return)
            fit = m_pay - (liquid - room) / per_liquid
            if not fit > 0.0:
                return refuse("no payload lets the propellant fit the fairing")
            over = {"kind": "liquid", "m_pay": m_pay, "liquid": liquid,
                    "room": room, "per_liquid": per_liquid, "fit": fit,
                    "f_eff": f_eff, "isru": isru, "per_after": per_after,
                    "per_return": per_return, "per_out": per_out,
                    "R_ret": R["R_ret"], "R_out": R["R_out"],
                    "k_ret": R["k_ret"], "k_out": R["k_out"], "t": R["t"],
                    "m_oprop": m_oprop,
                    "m_rprop": 0.0 if isru else m_rprop,
                    "ceiling": fit * (1.0 - 1e-9), "aim": aim, "prev": attempt}
            return mass_and_clock(C, B, DV, ratio, fit * (1.0 - 1e-9) * aim,
                                  depth + 1, over, damped0 + damped,
                                  resize=resize, layout=layout)

    stay = dig_yr + DV["window_wait"]
    t_out = max(0.5, TAU_CRUISE_FIT_YR_PER_M_S * DV["dv_out"])
    t_back = max(0.5, TAU_CRUISE_FIT_YR_PER_M_S * DV["dv_ret"])
    chem = t_out + stay + t_back
    # The delta-v-linear cruise estimate is calibrated to CHEMICAL transfers.
    # An electric stage thrusts for most of the trip instead, so its duration
    # is governed by burn time and not by an impulsive-transfer fit; a chemical
    # stage has no such floor, and applying one would lengthen every chemical
    # mission in the model by years.
    electric_floor = (ep["thrust_yr"] + stay) if ep["thrust_yr"] > 0 else 0.0
    duration = max(1.0, chem, electric_floor)
    if duration > cfg.max_mission_duration_yr:
        return refuse("the mission runs past `max_mission_duration_yr`")
    cadence = max(stay, DV["synodic"])
    rig_life = C["val"]("Mining rig service life")
    calendar_cap = max(1, int(rig_life // stay))
    # calc v1.36.0 `model_rig_calendar_cadence`: the rig ages while it waits
    # on windows, so W campaigns take stay + (W - 1) x cadence of its life.
    if (C["gr"]["model_rig_calendar_cadence"] and cadence
            and stay <= rig_life):
        calendar_cap = 1 + int((rig_life - stay) // cadence)
    trips = (min(calendar_cap, int(C["val"]("Mining rig maximum trips")))
             if C["rig_trip_limit"] else calendar_cap)
    # A raw hold stays at the body's density, the rock it is.  A concentrate
    # is measured phase by phase, unpacked, under `model_cargo_volume`.
    ret_vol = m_pay / C["rho"] / 1000.0
    if C["beneficiated"] and load["mix"] and C.get("phase_density"):
        ret_vol = sum(kg / C["phase_density"].get(name, C["rho"])
                      for name, kg in load["mix"].items()) / 1000.0
        # 🚨  AND A CONCENTRATE THAT OVERFILLS THE HOLD IS SOLVED AGAIN, at the
        # payload that fills it with a 1e-9 margin, one repair deeper: calc's
        # `model_cargo_volume` refit.  The rock's density sizes the volume
        # cap above; the concentrate's own phases can take more room than
        # that.  Without it the gto beneficiated 2014 UV210 flew 30,737 kg in
        # 29.731 m3 where its run, refit, flew 30,223 kg: 32 columns moved.
        usable = 0.25 * C["fairing_m3"]
        if ret_vol > usable:
            if depth >= last_repair:
                return refuse("the concentrate overfills the hold and the "
                              "repair depth is spent")
            ceiling = m_pay * usable / ret_vol * (1.0 - 1e-9)
            over = {"kind": "volume", "m_pay": m_pay, "ret_vol": ret_vol,
                    "usable": usable, "fairing": C["fairing_m3"],
                    "ceiling": ceiling, "aim": aim, "prev": attempt}
            return mass_and_clock(C, B, DV, ratio, ceiling * aim, depth + 1, over,
                                  damped0 + damped, resize=resize,
                              layout=layout)
    return {"R": R, "passes": passes, "cascade": cas, "ep": ep, "m_tps": m_tps,
            # calc 1.47.0: the stage's mass that flies home, and its share.
            "carried_ep": carried, "ep_share": ep_share,
            # The hardware the closed form was SOLVED at, which is the previous
            # pass's, against the hardware the stack actually flies.  The
            # difference is the whole of the launch-mass margin -- the loop does
            # not re-solve at its own fixed point -- and it is the one identity
            # on the page that checks the cascade against itself.
            "hw_solved": passes[-1]["hw_in"], "f_solved": passes[-1]["f_used"],
            "throughput": throughput, "vol_cap": vol_cap, "m_pay": m_pay,
            "feed": feed, "ratio": feed / m_pay, "load": load, "water": water,
            "c_frac": c_frac, "f_eff": f_eff, "m_containment": c_frac * m_pay,
            "plant": plant_kg, "draw": draw, "hw": hw, "m_dry": m_dry,
            "refinery": refinery_kg, "refine_draw": refine_draw,
            "isru_plant": isru_plant_kg, "isru_draw": isru_draw,
            "refine_wh": refine,
            "m_after": m_after, "m_rprop": m_rprop, "m_tank_ret": m_tank_ret,
            "m_at": m_at, "m_oprop": m_oprop, "m_tank_out": m_tank_out,
            "m_launch": m_launch, "ret_vol": ret_vol, "body_kg": B["body_kg"],
            "dig_yr": dig_yr, "stay": stay, "chem_fit": chem,
            "electric_floor": electric_floor, "duration": duration,
            "cadence": cadence, "calendar_cap": calendar_cap, "trips": trips,
            "t_out": t_out, "t_back": t_back, "isru_prop": isru_prop,
            "isru_feed": isru_feed, "isru_water": isru_water,
            "isru_feed_loop": isru_feed_loop,
            "isru_prop_loop": isru_prop_loop,
            "liberated": liberated, "boiloff_factor": boiloff_factor,
            "boiloff_hold_yr": hold_yr, "boiloff_stay_yr": boiloff_stay,
            "boiloff_outbound_yr": outbound_yr,
            "dv_ret_eff": dv_ret_eff, "repairs": depth, "payload_cap": cap,
            "repair": attempt, "resize": resize, "coast": coast,
            "dv_ret_stored": dv_ret_stored,
            # The return dry mass the loop closed on, electric stage and all:
            # what calc's resized loads read as `return_dry_kg`.
            "d_ret": d_ret,
            # calc v1.28.0: the back-offs this solve and any it was repaired
            # from took, and this solve's own, for the page.
            "damped": damped0 + damped, "backoffs": backoffs,
            # calc 1.50.0: the engine layout the whole solve was held to, None
            # where every pass picked its own.
            "layout": layout,
            # calc v1.38.0: None for a loop that settled natively, else which
            # of the two re-solves this is.
            "relaxed": relax}


# --------------------------------------------------------- periods and money
def derive_periods(C):
    """Orbital period, synodic period and the expected wait for a window.

    The counterintuitive part is worth restating where it is computed: a
    synodic period runs away as the body's period approaches the
    destination's, so a near-Earth body has windows YEARS apart while a
    main-belt one comes round every year and a half.  Accessibility in
    delta-v and accessibility in TIME pull against each other.
    """
    import master
    # A LOOKUP, not a computation: it reads `window_phasing_au` off the
    # destination's row in `DELIVERY_ARCHITECTURES`, which is the table where a
    # destination declares its own physical mission.  On the register as data.
    a_dest = master.window_phasing_au(C["cfg"].delivery_destination)
    t_ast = C["a_au"] ** 1.5
    t_dest = a_dest ** 1.5
    # 🚨  THE SYNODIC PERIOD WAS CALLED OUT OF THE PIPELINE, in the
    # function whose docstring restates why it is counterintuitive, under a
    # footer telling the reader the clock was derived here.  Both guards are
    # reproduced rather than assumed away: they are not decoration, and the
    # second one is the whole reason a near-destination body does not report an
    # infinite wait.  See `model_borrows`.
    if not (0.05 < C["a_au"] < 100.0) or a_dest <= 0:
        # Not a geometry this term can speak about; the model answers one year
        # rather than refusing, and so does this.
        synodic = 1.0
    else:
        denom = abs(1.0 / t_ast - 1.0 / t_dest)
        # A body whose period matches the destination's has windows that never
        # come round.  The cap stands in for a real mission accepting a worse
        # transfer rather than waiting forever, and it BINDS: it is the value
        # every co-orbital body in the catalog reports.
        synodic = 10.0 if denom <= 1e-9 else min(1.0 / denom, 10.0)
    return {"t_ast": t_ast, "t_dest": t_dest, "a_dest": a_dest,
            "synodic": synodic,
            "window_wait": 0.5 * synodic if C["windows"] else 0.0}


def revenue(C, M, n_missions, fleet, per_ship=None):
    """What one delivery of an N-mission programme actually sells.

    Constant prices and a bounded quantity: every kilogram inside a
    commodity's ceiling fetches the catalog quote and every kilogram past it
    fetches nothing, so no price moves and `saturation_multiplier` stays 1.0.

    The window is the point.  A bigger fleet delivers more often, so each
    delivery gets a shorter slice of the market's annual capacity, and past the
    point where the ceilings bite another ship adds its whole cost and only
    part of its revenue.  That is what turns the programme ladder over instead
    of letting it run to the fleet cap.

    A CONCENTRATED load can be reshaped and a raw one cannot, which is why the
    ceilings go INTO the knapsack rather than clipping its answer: a hold that
    caps out on carbon re-fills the freed space with the next phase down the
    price order instead of flying the excess unsold.
    """
    mode = C["terms"]["market"]
    # 🚨  TWO OF THE FOUR MODELS BOUND NOTHING, and that is a statement about
    # the model rather than a shortcut.  `unbounded` is labelled a diagnostic
    # because it sells any quantity at spot, which is the free lunch every
    # other mode exists to refuse; `single_mission` declines to ask the
    # question at all by pinning the programme at one mission.  Both therefore
    # take the uncapped hold, and neither has a window to compute.
    if mode in ("unbounded", "single_mission"):
        free = M["load"]
        return {"window": float("inf"), "allow": {}, "capped": free,
                "gross_base": free["value"], "surplus_frac": 0.0, "sat": 1.0,
                "clearing": 1.0, "unsold": 0.0, "surplus": 0.0, "mode": mode,
                "delivered": free["value"] / M["m_pay"] if M["m_pay"] else 0.0}
    window = ((M["duration"] + (n_missions - 1) * (M["cadence"] / fleet))
              / n_missions)
    # calc v1.37.0 `model_market_wave_clock`: the last wave sells at
    # T + (W - 1) x cadence, the span the cost calendar reports, and only the
    # capacity-cap sale reads it.
    if C["gr"]["model_market_wave_clock"] and mode == "capacity_cap":
        waves = per_ship or math.ceil(n_missions / fleet)
        window = (M["duration"] + (waves - 1) * M["cadence"]) / n_missions
    if mode == "elasticity":
        return _elastic_sale(C, M, fleet, window)
    caps, keys = {}, {}
    for name, _frac, _price in C["phases"]:
        key = C["market_keys"].get(name, name)
        keys[name] = key
        caps.setdefault(key, C["market_kg"].get(key, float("inf")) * window)
    frac = C["terms"]["surplus_frac"]
    if C["beneficiated"] and not C["gr"]["price_engineered_hold"]:
        capped = knapsack(M["m_pay"], M["feed"], C["phases"], C["recovery"],
                          caps=dict(caps), keys=keys, surplus_frac=frac)
    else:
        # calc v1.39.0 `price_engineered_hold`: a concentrated hold sells as
        # it was engineered, clipped per market like a raw one, instead of
        # being re-picked under the ceilings after the mission was sized.
        # Raw ore cannot be reshaped: the cargo is the body's own composition,
        # so a ceiling clips the sale rather than steering the hold.  That is
        # why this branch is a sale and the one above is a knapsack.
        capped = raw_sale(M["load"], C["phases"], caps, keys, frac)
    free = M["load"]
    # Two mass columns, and they are exclusive: mass past a ceiling is either
    # abandoned or discounted, never both.  Which one carries it is the run's
    # `sell_surplus_at_discount`, so the derivation reports whichever the row
    # it is documenting would have reported.
    # The beneficiated case measures loss as hold space the ceilings kept
    # empty; the raw case cannot, because the hold is unchanged and the loss is
    # in the SALE.  Each branch reports the one its own mechanism produces.
    #
    # 🚨  `sum(mix)` ON THE FREE SIDE AND `loaded` ON THE CAPPED SIDE, WHICH
    # LOOKS LIKE AN INCONSISTENCY AND IS THE MODEL'S OWN ARITHMETIC.  calc
    # subtracts `sum(payload_mix.values())` from the knapsack's `loaded_kg`,
    # and `loaded_kg` is `payload_kg - remaining`, an accumulated subtraction.
    # Those are two associations of one quantity, so when the ceilings keep no
    # hold space at all the difference is not 0.0 but one ULP: 1.455e-11 kg on
    # 1,891 rows of the cislunar beneficiated searched cell.
    #
    # Taking `free["loaded"]` on both sides is tidier, cancels exactly, and is
    # WRONG here for the reason this repo already wrote down about
    # `y * 365.25 * 24.0`: one rounding is not more accurate than two, it is a
    # different number, and the one that matters is the model's.  Matching the
    # association moves this column from "differs by 100%" -- 0.0 against a
    # residue is a relative error of 1.0 however small the residue -- to
    # bit-exact.
    #
    # 🚨  AND WHERE NO CEILING BINDS THE MODEL NEVER RUNS THE SUBTRACTION.
    # Its fast path pools the uncapped load by market, and when no pool is
    # past its allowance it reports the load whole, 0.0 unsold, without
    # calling the knapsack at all.  Taking the subtraction there anyway left
    # 1.455e-11 kg against the row's 0.0 on lunar 2005 QP87.  The test is the
    # model's, term for term: pooled kilograms against `market_kg * window`.
    pooled = {}
    for name, kg in free["mix"].items():
        key = keys.get(name, C["market_keys"].get(name, name))
        pooled[key] = kg + pooled[key] if key in pooled else kg
    binds = any(kg > caps.get(key, float("inf"))
                for key, kg in pooled.items())
    lost = (0.0 if not binds else capped["unsold"] if "unsold" in capped
            else max(0.0, sum(free["mix"].values()) - capped["loaded"]))
    if not binds:
        # ...AND REPORTS THE LOAD WHOLE: `(gross_base, 1.0, 0.0,
        # delivered_base, 0.0)`, so the sale's own sum is never the answer.
        # On a raw hold that sum is the mix summed phase by phase, and the
        # load's value is the payload times the body's blend: one number to
        # the rounding and two to the bit.
        capped = dict(capped, value=free["value"], unsold=0.0, surplus=0.0,
                      usd_per_kg=free["usd_per_kg"])
    return {"window": window, "allow": caps, "capped": capped, "mode": mode,
            "binds": binds, "pooled": pooled,
            # Which sale ran and on which clock, for the page to say so.
            "reshaped": bool(C["beneficiated"]
                             and not C["gr"]["price_engineered_hold"]),
            "waves": ((per_ship or math.ceil(n_missions / fleet))
                      if C["gr"]["model_market_wave_clock"] else None),
            "gross_base": free["value"], "surplus_frac": frac,
            "clearing": capped["value"] / free["value"] if free["value"] else 1.0,
            "unsold": lost, "surplus": capped.get("surplus", 0.0),
            "delivered": (free["usd_per_kg"] if not binds
                          else capped["value"] / M["m_pay"] if M["m_pay"]
                          else 0.0)}


def _elastic_sale(C, M, fleet, window):
    """The constant-elasticity demand curve, which is what `elasticity` prices.

        P / P0 = (1 + Q / Qm) ^ (-1/eps)

    Precious-metal demand is inelastic, so at the committed eps = 0.5 doubling
    world supply QUARTERS the price, which is why "return a tonne of platinum"
    was never the business a spot-price spreadsheet makes it look.

    🚨  THE RATE THAT MOVES A PRICE IS THE MARKET'S, NOT ONE PHASE'S SHARE OF
    IT.  Two phases selling into one market depress it together, so the
    quantities are POOLED per market key and each phase's revenue is then
    discounted at its market's multiplier.  Asking the curve per phase asks it
    twice about half the quantity each time, which is a strictly smaller
    haircut than the truth.

    ⚠️  And the quantity is the PROGRAMME's, not one mission's: what is on the
    market at once is the fleet, because one rig serves its campaigns back to
    back while F rigs put F payloads in flight concurrently.  Before v1.14.0
    this term read one mission, so a hundred-mission programme sold a hundred
    payloads at the price one payload commands.
    """
    free = M["load"]
    sold, price = free["mix"], {n: p for n, _f, p in C["phases"]}
    pooled = {}
    for phase, kg in sold.items():
        key = C["market_keys"].get(phase, phase)
        pooled[key] = pooled.get(key, 0.0) + kg
    mult, adj = {}, 0.0
    for phase, kg in sold.items():
        key = C["market_keys"].get(phase, phase)
        if key not in mult:
            mult[key] = saturation_multiplier(
                pooled[key] * fleet / M["duration"],
                C["market_kg"].get(key, 0.0), C["cfg"].demand_elasticity)
        adj += kg * price.get(phase, 0.0) * mult[key]
    capped = dict(free, value=adj,
                  usd_per_kg=adj / free["loaded"] if free["loaded"] else 0.0)
    return {"window": window, "allow": {}, "capped": capped,
            "gross_base": free["value"], "surplus_frac": 0.0,
            "mode": "elasticity", "multipliers": mult, "pooled": pooled,
            # ⚠️  THE TWO DIAGNOSTICS ARE NOT INTERCHANGEABLE AND THIS IS
            # WHERE THEY CROSS OVER.  A demand curve moves the PRICE, so the
            # haircut lands in `saturation_multiplier` and nothing goes
            # unsold: `market_clearing_fraction` is 1.0 because every kilogram
            # cleared, at a worse price.  A hard ceiling is the mirror image.
            # Reporting one where the model reports the other reads as a clean
            # result rather than a swapped one.
            "sat": adj / free["value"] if free["value"] else 1.0,
            "clearing": 1.0, "unsold": 0.0, "surplus": 0.0,
            "delivered": adj / M["m_pay"] if M["m_pay"] else 0.0}


def saturation_multiplier(delivered_kg_per_yr, annual_market_kg, elasticity):
    """The demand curve's price multiplier, 1.0 where the market shrugs."""
    if annual_market_kg <= 0 or delivered_kg_per_yr <= 0 or elasticity <= 0:
        return 1.0
    ratio = delivered_kg_per_yr / annual_market_kg
    if ratio <= 1e-9:
        return 1.0
    return (1.0 + ratio) ** (-1.0 / elasticity)


def reliability(C, M, n_missions, fleet=1):
    """Launch, cruise and mining, multiplied; costs are charged in full anyway.

    Only the mining term grows with the programme.  Launch vehicles are already
    mature and MTBF is a duration exposure rather than a heritage question, so
    neither of those learns.
    """
    val = C["val"]
    if not C["terms"]["reliability"]:
        # calc 1.22.0 default.  Revenue is not discounted, and the document
        # says which question that makes the answer to: what it costs IF IT
        # WORKS.  Every term is reported as 1.0 rather than omitted, so the
        # document's table has the same shape either way.
        return {"p_launch": 1.0, "p_cruise": 1.0, "mtbf": float("inf"),
                "p_mining": 1.0, "terms": [], "p_succ": 1.0, "off": True}
    p_launch = val("Launch vehicle reliability")
    mtbf = val("Spacecraft mean time between failures")
    q1 = 1.0 - val("Mining system first-of-kind success probability")
    alpha = val("Mining reliability growth exponent")
    q_max = val("Mining system mature success probability")
    p_cruise = math.exp(-M["duration"] / mtbf) if mtbf > 0 else 1.0
    # calc 1.35.0: heritage is what has FLOWN, and the F ships of one wave fly
    # together, so every one of them reads the first of its wave.
    wave = max(1, int(fleet or 1)) if C["heritage_waves"] else 1
    heritage = [i // wave * wave + 1 for i in range(n_missions)]
    # A running `+=`, as calc keeps it: `sum()` over floats is compensated
    # since CPython 3.12, and it put every old searched row's `p_mining` up to
    # 27 last bits off its column.
    terms, total = [], 0.0
    for k in heritage:
        q = q1 * (k ** -alpha) if alpha > 0 else q1
        terms.append(1.0 - max(q, 1.0 - q_max))
        total += terms[-1]
    p_mining = total / n_missions
    return {"p_launch": p_launch, "p_cruise": p_cruise, "mtbf": mtbf,
            "p_mining": p_mining, "terms": terms, "heritage": heritage,
            "wave": wave, "off": False,
            "p_succ": max(0.0, min(1.0, p_launch * p_cruise * p_mining))}


def cost(C, M, n_missions, per_ship, fleet=None):
    """The whole cost cascade for one mission of an N-mission programme.

    Four buckets and three multipliers.  Up-front money is compounded forward
    to the point of sale over the mission; ongoing money over half of it;
    end-of-mission money not at all, because it is paid there.

    The fourth term is the one a single mission never sees.  W campaigns on one
    rig are strictly sequential, so the three articles bought once at t = 0 and
    amortised across all of them are carried for the whole programme span, not
    for one mission duration.  It is written as a delta on top of the
    single-mission sum rather than as a rebuilt one, which is how the model
    keeps a W = 1 run bit-identical to the release before the term existed.
    """
    cfg, val = C["cfg"], C["val"]
    terms = C["terms"]
    # Wright's law, or exactly 1.0 when the run did not apply it.  1.0 is what
    # the model's own `learning_curve_factor` reports in that case, so the
    # check below compares like with like rather than skipping the column.
    lc = (sum(k ** math.log(cfg.learning_curve_rate, 2)
              for k in range(1, n_missions + 1)) / n_missions
          if terms["learning"] else 1.0)
    # calc v1.25.0: the refinery plant rides with the rig and is costed as it.
    # calc v1.32.0: the ISRU plant rides with the rig and is costed as it.
    rig_total = ((cfg.mining_hardware_kg + M.get("refinery", 0.0)
                  + M.get("isru_plant", 0.0))
                 * val("Mining payload recurring cost"))
    share = max(1, min(per_ship, M["trips"]))
    # 🚨  TWO WAYS TO USE UP A RIG, AND THE SECOND ONE IS GATED WITH THE CAP
    # THAT CREATES IT.  Crediting salvage on remaining calendar years while the
    # machine is mechanically finished would refund a worn-out rig, so the
    # binding utilisation is the larger of the two fractions -- but with
    # `model_rig_trip_limit` off there is no cycle cap and the calendar term
    # stands alone.  Taking the max unconditionally drove `used` to 1.0 and
    # zeroed a salvage credit the run actually collected.
    aged = C["gr"]["model_rig_calendar_cadence"]
    used = ((M["stay"] + (share - 1) * M["cadence"]) if aged
            else share * M["stay"]) / val("Mining rig service life")
    if C["rig_trip_limit"] and M["trips"] > 0:
        # Once elapsed time binds `trips`, it is no longer the duty life.
        duty = int(val("Mining rig maximum trips")) if aged else M["trips"]
        used = max(used, share / duty)
    used = min(1.0, used)
    terminal = (rig_total * (1.0 - used) * val("Rig salvage fraction")
                if n_missions > 1 else 0.0)
    rig_share = (rig_total - terminal) / share

    # Resolved once in `context`, off the ROW where the row knows better than
    # the table on disk.  Reading `C["pro"]["cost_usd_per_kg"]` here is what
    # made every archived chemical mission fail to reproduce.
    prop_cost = C["prop_usd_per_kg"]
    # Whether there is an electric stage to price at all, which is also whether
    # the page has anywhere to show the two rates that price it.
    has_ep = M["ep"]["power"] > 0.0
    # calc v1.39.0 `model_repeat_manifest`: F rigs serve N flights and stay
    # where they dig, so N - F flights leave the rig behind, and with it the
    # outbound fuel and tank that carried it, both linear in what arrives.
    repeat = {"share": 0.0, "first": n_missions, "rig_frac": 0.0,
              "fuel": 0.0, "tank": 0.0, "launch_usd": 0.0, "oprop_usd": 0.0,
              "tank_usd": 0.0}
    if C["gr"]["model_repeat_manifest"] and n_missions > 1:
        first = fleet if fleet is not None else math.ceil(n_missions / share)
        rig_frac = cfg.mining_hardware_kg / M["m_at"]
        fuel_kg = rig_frac * M["m_oprop"]
        tank_kg = rig_frac * M["m_tank_out"]
        repeat = {
            "share": 1.0 - first / n_missions, "first": first,
            "rig_frac": rig_frac, "fuel": fuel_kg, "tank": tank_kg,
            "launch_usd": ((cfg.mining_hardware_kg + fuel_kg + tank_kg)
                           * float(C["veh"]["usd_per_kg_to_leo"])),
            "oprop_usd": fuel_kg * prop_cost,
            "tank_usd": tank_kg * val("Propellant tank recurring cost")}
    lines = {
        # Subtracting 0.0 x 0.0 is exact, so one expression serves both.
        "launch": (M["m_launch"] * float(C["veh"]["usd_per_kg_to_leo"])
                   - repeat["share"] * repeat["launch_usd"]),
        "oprop": (M["m_oprop"] * prop_cost
                  - repeat["share"] * repeat["oprop_usd"]),
        # 🚨  PROPELLANT MADE ON SITE IS NOT BOUGHT ON EARTH, and it is not
        # paid for at year zero either: it is manufactured at the asteroid over
        # the mining duration, so it is an ONGOING line rather than an up-front
        # one and misses the full up-front compounding.
        # calc v1.32.0 retired the flat $/kg; the rate the RUN billed is
        # settled off the row by `isru_processing_terms`.
        "rprop": M["m_rprop"] * (C["isru_opex"] if C["isru"]
                                 else prop_cost),
        "rig": rig_share,
        # The vehicle that meets the cargo: a lander, a re-entry capsule or a
        # berthing adapter, resolved per destination in `context`.  Billed on
        # the return vehicle ACTUALLY FLOWN, whose dry mass grows with the
        # haul, rather than on the 500 kg base article.
        "capsule": M["m_dry"] * C["capsule_per_kg"] * lc,
        # The heat shield is the most literally per-mission article on the
        # vehicle -- it is consumed on entry and rebuilt for the next flight --
        # so the learning curve applies to it exactly as it does to the
        # capsule.  Zero on a propulsive return, and it sits OUTSIDE the
        # hardware subtotal because it is not hardware that comes home.
        "tps": M["m_tps"] * C["tps_per_kg"] * lc,
        # Priced off the source actually flown.  A radioisotope watt costs
        # 625 times a solar one, so charging the solar rate for a nuclear plant
        # would be exactly the asymmetry this codebase keeps finding: a mass in
        # the rocket equation with the wrong price in the ledger.
        "plant": M["draw"] * C["plant_usd_per_w"] * lc,
        # The EP array is priced at the SOLAR rate even on a radioisotope
        # mission, because nuclear heat runs the processing plant and the
        # thruster still flies panels.  Both rates are only rates for a page
        # that has an electric stage to show them on; see `val`.
        "ep": (M["ep"]["power"]
               * val("Power system (solar + battery)", used=has_ep)
               + M["ep"]["power"] / 1000.0
               * val("Electric propulsion system recurring cost",
                     used=has_ep)) * lc,
        "tank": (((M["m_tank_ret"] + M["m_tank_out"])
                  * val("Propellant tank recurring cost")
                  - repeat["share"] * repeat["tank_usd"]) * lc),
    }
    hardware = (lines["rig"] + lines["capsule"] + lines["plant"]
                + lines["ep"] + lines["tank"])
    ops = M["duration"] * val("Mission operations")
    ongoing_lines = ops + (lines["rprop"] if C["isru"] else 0.0)
    nre = (val("Spacecraft development (NRE)")
           * (1.0 - cfg.nre_recurring_overlap_fraction) / n_missions)
    autonomy = val("Autonomous mining control & AI (NRE)") / n_missions
    licensing = C["licensing_usd"]
    handover = C["recovery_usd"]
    # 🚨  UNDERWRITERS COVER THE REPLACEMENT COST OF THE LAUNCHED ASSET, not
    # the revenue it was going to earn, and that asset is EVERYTHING on the
    # rocket.  The rig enters at its full build cost rather than its amortised
    # share, because losing it on ascent destroys the whole unit however many
    # missions were meant to share it; everything else is per-mission already.
    # The heat shield is on the list too and is the one item whose cost line
    # sits outside the hardware subtotal, which is how it came to be flown
    # uninsured for two releases.
    liability = launch_ins = 0.0
    if terms["insurance"]:
        liability = val("Third-party liability insurance")
        book = (rig_total + lines["capsule"] + lines["plant"] + lines["ep"]
                + lines["tank"] + lines["tps"])
        launch_ins = val("Launch insurance") / 100.0 * (lines["launch"] + book)

    # 🚨  TERM BY TERM, IN THE MODEL'S OWN ORDER.  Four of these are
    # N-dependent and they are interleaved with the ones that are not, so no
    # prefix of this sum can be pre-added without re-associating it.  The two
    # zeros are third-party liability and launch insurance, which calc 1.20.0
    # took out of scope; they are kept as terms rather than deleted so that
    # turning `charge_insurance` back on is an edit to a value and not to the
    # shape of the sum.
    upfront_lines = (lines["launch"] + lines["oprop"] + hardware + lines["tps"]
                     + licensing + liability + launch_ins + nre + autonomy
                     + (0.0 if C["isru"] else lines["rprop"]))
    cont = 1.0 + cfg.contingency_fraction
    # A zero rate is not a special case anywhere below: the multipliers come
    # out at exactly 1.0, and the programme calendar block is already guarded
    # on `y > 1.0`, so it goes inert on its own.  That is the same structure
    # the model has, and it is why calc 1.22.0 could turn the cost of capital
    # off without touching the calendar term.
    wacc = val("Cost of capital (WACC)") if terms["wacc"] else 0.0
    mult_up = (1.0 + wacc) ** M["duration"]
    mult_on = (1.0 + wacc) ** (M["duration"] / 2.0)
    upfront = upfront_lines * cont
    ongoing = ongoing_lines * cont
    end = handover * cont
    total = upfront * mult_up + ongoing * mult_on + end

    y = (1.0 + wacc) ** M["cadence"]
    cal_cost = cal_credit = 1.0
    if cfg.model_programme_calendar and share > 1 and y > 1.0:
        cal_cost = (y ** share - 1.0) / ((y - 1.0) * share)
        cal_credit = (1.0 - y ** -share) / ((1.0 - 1.0 / y) * share)
    delta = 0.0
    if cal_cost != 1.0 or cal_credit != 1.0:
        programme_upfront = nre + autonomy + rig_total / share
        delta = ((programme_upfront * (cal_cost - 1.0)
                  - (terminal / share) * (cal_credit - 1.0)) * cont * mult_up)
    return {"lc": lc, "lines": lines, "hardware": hardware, "ops": ops,
            "nre": nre, "autonomy": autonomy, "licensing": licensing,
            "handover": handover, "liability": liability,
            "launch_ins": launch_ins, "rig_total": rig_total, "used": used,
            "repeat": repeat,
            "terminal": terminal, "rig_gross_share": rig_total / share,
            "rig_credit_share": terminal / share, "share": share,
            "upfront_lines": upfront_lines, "upfront": upfront,
            "ongoing": ongoing, "end": end, "wacc": wacc,
            "mult_up": mult_up, "mult_on": mult_on, "y": y,
            "cal_cost": cal_cost, "cal_credit": cal_credit,
            "programme_upfront": nre + autonomy + rig_total / share,
            "delta": delta, "total": total + delta,
            "contingency": cfg.contingency_fraction
            * (upfront_lines + ongoing_lines + handover),
            "span": M["duration"] + max(0, share - 1) * M["cadence"]}


def price_programme(C, M, n_missions, fleet, per_ship):
    """Revenue, reliability, cost and the objective at one rung of the ladder."""
    rev = revenue(C, M, n_missions, fleet, per_ship)
    rel = reliability(C, M, n_missions, fleet)
    cst = cost(C, M, n_missions, per_ship, fleet)
    expected = rev["capped"]["value"] * rel["p_succ"]
    return {"n": n_missions, "f": fleet, "w": per_ship, "rev": rev, "rel": rel,
            "cost": cst, "expected": expected,
            "obj": cst["total"] / expected if expected > 0 else float("inf")}


# ------------------------------------------------------------- the searches
def programme_ladder(C, M):
    """Every (N, F, W) the search prices, and the objective at each.

    The LADDER'S SHAPE is read from `master` and its VALUES are derived here.
    That split is deliberate: which programmes get priced is the search's
    structure, and reproducing it by hand would be a second opinion about what
    the search proposed rather than a check on what it concluded.

    F is a geometric ladder refined once around the winner; W is enumerated
    exhaustively, because it runs 1..trips and trips is at most five.  A
    dimension small enough to enumerate should be enumerated rather than
    argued about.
    """
    import dataclasses
    import master
    rig = (M["trips"], M["calendar_cap"],
           int(C["val"]("Mining rig maximum trips")) or None)
    # 🚨  THE LADDER FOLLOWS THE ROW, NOT THE LIVE CONFIG.  `_programme_ladder_cached`
    # reads `optimise_programme_scale` and `nre_amortization_missions`, and the
    # run being documented may have set either differently from whatever the
    # module holds now -- a `quick` preset run is N = 1 with no search, while
    # the module default searches.  Derived against the live config instead,
    # the ladder proposes programmes the run never priced, picks one, and then
    # disagrees with the row about eleven columns for a reason that is not
    # arithmetic.  A REPLACED config rather than a mutated one: the cache is
    # keyed on the values these functions read, so a copy is answered correctly
    # and the global is left alone.
    terms = C["terms"]
    cfg = C["cfg"]
    if (cfg.optimise_programme_scale != terms["searched"]
            or (not terms["searched"]
                and cfg.nre_amortization_missions != terms["n_fixed"])):
        cfg = dataclasses.replace(
            cfg, optimise_programme_scale=terms["searched"],
            nre_amortization_missions=(terms["n_fixed"]
                                       if not terms["searched"]
                                       else cfg.nre_amortization_missions))
    programmes, fleets = master._programme_ladder_cached(
        rig, cfg, master._market_mode(cfg))
    # calc v1.37.0 `model_body_resource_budget`: a programme takes
    # N x (feed + ISRU feed) from the body, so a rung over its whole mass is
    # not priced.  One mission always is.
    max_n = float("inf")
    over = []
    if C["gr"]["model_body_resource_budget"]:
        max_n = M["body_kg"] / (M["feed"] + M["isru_feed"])
        over = sorted({p[0] for p in programmes if p[0] > max_n})
        programmes = [p for p in programmes if p[0] == 1 or p[0] <= max_n]
    coarse = [price_programme(C, M, n, f, w) for n, f, w in programmes]
    best = min(coarse, key=lambda p: p["obj"])
    refine = []
    if len(programmes) > 1:
        n_floor = max(1, int(cfg.nre_amortization_missions))
        for fleet in master._fleet_refinement_cached(best["f"], fleets):
            if C["gr"]["model_body_resource_budget"] and not (
                    n_floor <= fleet * best["w"] <= max_n):
                continue
            refine.append(price_programme(C, M, fleet * best["w"], fleet,
                                          best["w"]))
    everything = coarse + refine
    return {"coarse": coarse, "refine": refine, "fleets": fleets,
            "max_n": max_n, "over": over,
            "best": min(everything, key=lambda p: p["obj"])}


def rescued(got, depth):
    """Whether a priced candidate closed only by the last repair, or not at all.

    calc's `_firm_key`: in a choice made inside a repair (`depth` past 0) such
    an answer comes behind any other, whatever its objective.
    """
    import master
    if depth == 0:
        return False
    return got is None or got["M"]["repairs"] > master._EXACT_REPAIRS


def priced_candidate(C, B, DV, ratio, M, resize=True):
    """{"M", "ladder"}: a solve's best programme, or a smaller load's.

    calc v1.37.0 `model_body_resource_budget`: a programme takes N x (feed +
    ISRU feed) from the body, and a rung over its whole mass is not priced.
    But a SMALLER load may fit it, so calc prices this load and a spread of
    those (`_LOAD_RESIZE_TRIES` of the rungs over the budget, every
    len // tries-th), each the payload whose feed fills body / N with a
    1e-9 margin, by the feed-budget closed form, solved one repair deeper and
    searching no further; the best on the objective is the candidate.  The
    2005 QP87 winner of the mars_surface beneficiated searched cell flew a
    29,231 kg load three times where the derivation, pricing only the full
    load, flew 45,059 kg twice at another ratio: 49 columns moved.
    """
    if M is None:
        return None
    if "_priced" in M:
        return M["_priced"]
    import master
    ladder = programme_ladder(C, M)
    best = {"M": M, "ladder": ladder}
    over = ladder["over"]
    if resize and M.get("resize", True) and over:
        f_str, dry = M["f_eff"], M["d_ret"]
        per = ratio if C["beneficiated"] else 1.0
        loads = []
        for n in over[::max(1, len(over) // master._LOAD_RESIZE_TRIES)]:
            budget = M["body_kg"] / n * (1.0 - 1e-9)
            per_load = M["isru_feed"] / (M["m_pay"] * (1.0 + f_str) + dry)
            ceiling = ((budget - per_load * dry)
                       / (per + per_load * (1.0 + f_str)))
            if (not 0.0 < ceiling < M["m_pay"] or M["repairs"]
                    >= master._EXACT_REPAIRS + bool(C["finish_repairs"])):
                continue
            aim = (master._LAST_AIM if M["repairs"] >= master._EXACT_REPAIRS
                   else 1.0)
            attempt = {"kind": "feed_budget", "where": "body_budget",
                       "n_over": n, "body_kg": M["body_kg"],
                       "m_pay": M["m_pay"], "fuel_feed": M["isru_feed"],
                       "feed_per_payload": per, "f_str": f_str,
                       "budget": budget, "per_load": per_load,
                       "ceiling": ceiling, "dry": dry, "aim": aim,
                       "prev": M.get("repair")}
            m2 = mass_and_clock(C, B, DV, ratio, ceiling * aim,
                                M["repairs"] + 1, attempt, M["damped"],
                                resize=False, layout=M.get("layout"))
            got = priced_candidate(C, B, DV, ratio, m2, False)
            if got is not None:
                loads.append(got)
        if loads:
            # The full load first, then the resized ones in rung order:
            # calc's `max` keeps the first best, and `min` here does too.
            tried = [best] + loads
            best = min(tried, key=lambda p: (rescued(p, M["repairs"]),
                                             p["ladder"]["best"]["obj"]))
            best["M"]["loads_tried"] = [
                (p["M"].get("repair") or {}).get("n_over") if p is not tried[0]
                else None for p in tried]
            best["M"]["loads_obj"] = [p["ladder"]["best"]["obj"]
                                      for p in tried]
            best["M"]["loads_pay"] = [p["M"]["m_pay"] for p in tried]
            # Everything the page needs to show each load rather than
            # assert it: the rung it was cut for, the body's share, the
            # ceiling the feed-budget closed form gave, the payload the
            # solve flew under it and the objective its programme reached.
            best["M"]["loads"] = [
                dict(rep=p["M"].get("repair") if p is not tried[0] else None,
                     m_pay=p["M"]["m_pay"], feed=p["M"]["feed"],
                     obj=p["ladder"]["best"]["obj"],
                     n=p["ladder"]["best"]["n"],
                     cost=p["ladder"]["best"]["cost"]["total"],
                     expected=p["ladder"]["best"]["expected"],
                     won=p is best)
                for p in tried]
    M["_priced"] = best
    return best


def concentration_sweep(C, B, DV):
    """How hard to concentrate, priced rather than assumed.

    Digging more feed raises the grade of the load, but the gain SATURATES once
    the hold is pure best-phase while the costs do not: every extra kilogram
    still costs dig time, which compounds through operations and the cost of
    capital, plus processing energy and the array mass to supply it.  So the
    value curve is concave and the cost curve is not, and the optimum is
    usually strictly interior.

    The baseline of not concentrating at all is priced too, which is what makes
    beneficiation an option rather than an obligation.  It is not the same as a
    ratio of 1.0: that would still pay the separation recovery loss and the
    array mass for no grade gain.
    """
    import master
    cfg = C["cfg"]
    best_frac = max(C["phases"], key=lambda p: p[2])[1]
    r_max = max(1.0, min(1.0 / (best_frac * C["recovery"]),
                         cfg.max_concentration_ratio))
    steps = max(2, int(cfg.concentration_search_steps))
    rungs = [("coarse", r_max ** (i / (steps - 1))) for i in range(steps)]
    # How each rung's ratio was made, so the page can work it out rather
    # than print it: in step with `priced` below.
    how = [dict(kind="coarse", i=i, n=steps - 1) for i in range(steps)]

    def at(ratio):
        """One point of the sweep: the cascade, then its own best programme,
        and the smaller loads the body's mass makes room for
        (`priced_candidate`)."""
        return priced_candidate(C, B, DV, ratio,
                                mass_and_clock(C, B, DV, ratio))

    del REFUSAL[:]
    priced = [(kind, r, at(r)) for kind, r in rungs]
    live = [p for p in priced if p[2]]
    # Where no rung closes there is nothing to refine around, and the model
    # goes on past the purity bound all the same: 618019 at lunar_surface
    # closes at 50 and nowhere below, and this stopped here and refused it.
    centres = []
    if live:
        best_r = min(live, key=lambda p: p[2]["ladder"]["best"]["obj"])[1]
        # calc v1.27.0: refine around the best UNREPAIRED rung as well, when it is
        # a different one, exactly as the model does; see its concentration
        # search.  Without a repair the two are the same rung.
        # calc v1.28.0: and around the best UNDAMPED rung, in the slot the overall
        # winner held, so a sweep that damped nothing walks v1.27.0's ratios.
        whole = [p for p in live
                 if not p[2]["M"]["repairs"] and not p[2]["M"]["damped"]]
        old_r = (min(whole, key=lambda p: p[2]["ladder"]["best"]["obj"])[1]
                 if whole else None)
        # calc 1.50.0: and neither of those two centres is a rung the last repair
        # rescued (it was refused before), nor is `ex_r`, the overall winner less
        # such rungs, refined around beside the overall one.
        exact = [p for p in live
                 if p[2]["M"]["repairs"] <= master._EXACT_REPAIRS]
        ex_r = (min(exact, key=lambda p: p[2]["ladder"]["best"]["obj"])[1]
                if exact else best_r)
        undamped = [p for p in exact if not p[2]["M"]["damped"]]
        und_r = (min(undamped, key=lambda p: p[2]["ladder"]["best"]["obj"])[1]
                 if undamped else ex_r)
        centres = ([old_r, und_r] if old_r is not None and old_r != und_r
                   else [und_r])
        for r in (ex_r, best_r):
            if r not in centres:
                centres.append(r)
    step = r_max ** (1.0 / (steps - 1))
    for centre in centres:
        for op, ratio in (("/", centre / step ** 0.5),
                          ("*", centre * step ** 0.5)):
            if 1.0 <= ratio <= r_max:
                priced.append(("refine", ratio, at(ratio)))
                how.append(dict(kind="refine", centre=centre, op=op,
                                step=step))
    # calc v1.38.0 `search_concentration_past_purity`: under ceilings more
    # feed can still buy the scarcer phases, so the search goes on from the
    # purity bound to `max_concentration_ratio`, on its own geometric grid,
    # and refines once around the best rung of that stretch.
    top = float(cfg.max_concentration_ratio)
    past_step = None
    if (C["gr"]["search_concentration_past_purity"] and top > r_max
            and C["terms"]["market"] in ("capacity_cap", "unbounded")):
        lo = max(1.0, r_max)
        past_step = (top / lo) ** (1.0 / (steps - 1))
        past = [("past", lo * past_step ** i) for i in range(1, steps)]
        past = [(kind, r, at(r)) for kind, r in past]
        priced.extend(past)
        how.extend(dict(kind="past", lo=lo, i=i, step=past_step)
                   for i in range(1, steps))
        live_past = [p for p in past if p[2]]
        if live_past:
            exact = [p for p in live_past
                     if p[2]["M"]["repairs"] <= master._EXACT_REPAIRS]
            for centre in dict.fromkeys(
                    min(some, key=lambda p: p[2]["ladder"]["best"]["obj"])[1]
                    for some in (exact, live_past) if some):
                for op, ratio in (("/", centre / past_step ** 0.5),
                                  ("*", centre * past_step ** 0.5)):
                    if lo <= ratio <= top:
                        priced.append(("past refine", ratio, at(ratio)))
                        how.append(dict(kind="refine", centre=centre, op=op,
                                        step=past_step))
    if not any(p[2] for p in priced):
        why = REFUSAL[-1] if REFUSAL else "the cascade refused without saying why"
        hauled = float(B["mineable"])
        row_pay = float(C["archived_payload"] or 0.0)
        hint = ""
        if row_pay and hauled > row_pay * 1.000001:
            # ⚠️  THE COMMONEST CAUSE IS A DIAL, NOT THE BODY.
            # `max_mining_fraction` went 0.05 -> 1.0 in calc 1.23.0 and is read
            # from the LIVE config, so a row written before that is re-derived
            # with a haul up to twenty times the one its run took -- and the
            # stack it builds then fails against the vehicle.  The row's own
            # payload against this derivation's depletion allowance is what
            # says so, and it costs nothing to check before blaming the body.
            hint = ("\n  This derivation allows %.0f kg to be mined and the "
                    "row hauled %.0f kg.\n  A run made before calc 1.23.0 "
                    "capped it at 5%% of the body: re-run with\n"
                    "  --max-mining-fraction 0.05 to derive it as that run "
                    "did." % (hauled, row_pay))
        sys.exit("no mission closes on this body at any concentration ratio.\n"
                 "  The cascade refused because %s.%s" % (why, hint))
    winner = min((p for p in priced if p[2]),
                 key=lambda p: p[2]["ladder"]["best"]["obj"])
    assert len(how) == len(priced)
    return {"r_max": r_max, "step": step, "rungs": priced, "winner": winner,
            "past_step": past_step, "top": top, "how": how,
            "centres": centres,
            "past_lo": max(1.0, r_max) if past_step is not None else None}


# ------------------------------------------------- the dial the row refutes
def mining_cap_note(C, B):
    """A line naming `max_mining_fraction` when the ROW disproves this one.

    🚨  THE CAP CAN BIND SILENTLY, AND THE LOUD HALF WAS THE ONLY
    HALF ANYBODY HAD SEEN.  When a too-LOOSE cap makes this derivation
    over-dig, the launch stack fails against the vehicle and
    `concentration_sweep` refuses with a hint naming the dial.  When it is too
    TIGHT the mission still closes: the derivation digs less, picks a different
    concentration ratio and a different fleet, and writes a confident document
    about a smaller mission.  Measured on a 158-row insurance cell swept with
    `--max-mining-fraction 0.05` against rows run at 1.0: 53 columns DIFFER,
    `feed_processed_kg` 117,405 against 209,809 and `fleet_ships` 3 against 5,
    with every MASS agreeing to 5.7e-05 -- which is the signature of a search
    that landed elsewhere rather than of arithmetic that went wrong.

    ✅  THE TEST IS ONE-SIDED, AND AIRTIGHT IN THAT DIRECTION.  An
    allowance ABOVE the haul proves nothing, because a cap that does not bind
    is supposed to sit above it -- which is why the refusal uses that only as a
    hint, after something else has already failed.  An allowance BELOW the haul
    is different in kind: the run being documented actually mined that much, so
    its own cap permitted it, and a cap permitting less is provably not the one
    that run used.

    ⚠️  ONE OVERRIDE, EVERY SOURCE.  `--max-mining-fraction`
    replaces the field on the live config, so a sweep mixing archived cells
    with cells built at the current default cannot be right for both at once.
    That is what this line is for: it names the row the dial is wrong for,
    instead of leaving fifty differing columns to be read as a defect.
    """
    # ⚠️  THE FEED, NOT THE PAYLOAD.  The allowance limits how much
    # regolith may be DUG; `archived_payload` is what comes HOME, and on a raw
    # mission those differ by orders of magnitude.  The first version of this
    # compared the allowance against the payload, so it never fired on the very
    # case it was written for: the numbers were 117,405 against 39,546 where
    # the comparison that matters was 117,405 against a feed of 209,809.
    # Measured, not reasoned about -- the body is 2,348,111 kg, 5% of it is
    # 117,405.5, and the derived feed came out 117,405.54, so the cap had bound
    # to the digit while the row had dug 8.9% of the body.
    row_feed = C.get("archived_feed")
    try:
        allowance = float(B["mineable"])
        dug = float(row_feed)
    except (TypeError, ValueError, KeyError):
        return ""
    if not (dug > 0.0 and allowance > 0.0):
        return ""
    # Equal is the ordinary case: the cap is exactly what bound that run too.
    if allowance >= dug * 0.999999:
        return ""
    return ("\n    max_mining_fraction is %g here, which allows %.0f kg of this "
            "body to be dug,\n    and the row records a feed of %.0f kg -- so "
            "the run that wrote it was\n    not capped the way this process "
            "is.  That alone re-picks the ratio and\n    the fleet, and every "
            "column downstream of them."
            % (C["cfg"].max_mining_fraction, allowance, dug))


# -------------------------------------------------------------- verification
def check(derived, archived):
    """Every derived quantity against the archived row, column by column.

    The document's footer quotes what this returns, so it is measured on every
    build rather than copied forward.  A pure float comparison is the right
    test here and a tolerance is the wrong one: these are two statements of the
    same arithmetic, so anything past the last bit or two is a finding.

    🚨  A QUANTITY THE ROW HAS NO COLUMN FOR IS SKIPPED, AND THE SKIP IS
    REPORTED RATHER THAN SWALLOWED.  Skipping is right -- a calc 1.21.2 archive
    has no `surplus_payload_kg`, and refusing over it would make every archived
    cell unverifiable -- but a silent skip is this repo's most-catalogued
    harness defect, and it is worse here than usual: the compared COUNT is the
    only thing the footer prints, so a column renamed upstream would quietly
    shrink the check while it still announced that everything agreed.  The
    names come back with the result and the caller prints them.
    """
    exact = close = 0
    worst, worst_name, bad, skipped, names = 0.0, "", [], [], []
    for name, ours in sorted(derived.items()):
        if name not in archived:
            skipped.append(name)
            continue
        names.append(name)
        theirs = float(archived[name])
        if ours == theirs:
            exact += 1
            continue
        rel = abs(ours - theirs) / max(abs(theirs), 1e-30)
        if rel > worst:
            worst, worst_name = rel, name
        if rel < CLOSE_TOL:
            close += 1
        else:
            bad.append((name, ours, theirs, rel))
    return {"n": exact + close + len(bad), "exact": exact, "close": close,
            "bad": bad, "worst": worst, "worst_name": worst_name,
            "skipped": skipped, "names": names, "tol": CLOSE_TOL}


def comparable(C, B, DV, M, P, ladder):
    """The derived quantities that have a named column in the archived row."""
    rev, rel, cst = P["rev"], P["rel"], P["cost"]
    return {
        # The model copies the catalog's mass onto the row; the sphere is
        # Stage 1's sizing, which the page shows beside it as a check.
        "diameter_km": B["d_km"], "estimated_mass_kg": B["body_kg"],
        "dv_out_m_s": DV["dv_out"], "dv_ret_m_s": DV["dv_ret"],
        "max_payload_kg": M["m_pay"], "feed_processed_kg": M["feed"],
        "concentration_ratio": M["ratio"], "cargo_water_kg": M["water"],
        "containment_frac": M["c_frac"], "m_containment_kg": M["m_containment"],
        "m_dry_return_kg": M["m_dry"], "m_return_prop_kg": M["m_rprop"],
        "tps_mass_kg": M["m_tps"],
        # calc 1.47.0; absent before it, and reported skipped then.
        "tps_frac": C["tps_frac"], "ep_return_unit_kg": M["carried_ep"],
        "m_tank_return_kg": M["m_tank_ret"], "m_at_asteroid_kg": M["m_at"],
        "m_outbound_prop_kg": M["m_oprop"], "m_tank_outbound_kg": M["m_tank_out"],
        "m_launch_kg": M["m_launch"], "power_system_kg": M["plant"],
        "processing_power_w": M["draw"], "ep_system_kg": M["ep"]["mass"],
        "ep_power_w": M["ep"]["power"], "ep_thrust_n": M["ep"]["thrust"],
        "hardware_total_kg": M["hw"], "mining_duration_yr": M["dig_yr"],
        # calc v1.25.0; absent before it, and reported skipped then.
        "refinery_kg": M["refinery"], "refinery_power_w": M["refine_draw"],
        # calc v1.32.0; absent before it, and reported skipped then.
        "isru_plant_kg": M["isru_plant"],
        "isru_processing_power_w": M["isru_draw"],
        # calc v1.27.0; absent before it, and reported skipped then.
        "settle_repairs": M["repairs"],
        # calc v1.28.0; absent before it, and reported skipped then.
        "sizing_damped": M["damped"],
        # The axes the cislunar cells could not exercise, each with a column of
        # its own so that turning one on is checked rather than assumed.  Every
        # one of them is exactly zero (or 1.0) on the mission shape that does
        # not use it, which is what makes them safe to compare on every row.
        "ep_thrust_yr": M["ep"]["thrust_yr"], "thruster_kg": M["ep"]["thruster"],
        "isru_propellant_kg": M["isru_prop"], "isru_feed_kg": M["isru_feed"],
        "water_liberated_kg": M["liberated"],
        "boiloff_factor": M["boiloff_factor"],
        # 🚨  THESE FOUR PIN SWITCHES RATHER THAN QUANTITIES, and they are the
        # answer to "what could make the document wrong without making it
        # fail".  `programme_options_priced` pins the LADDER's shape, so
        # `max_fleet_ships` and `programme_search_steps` cannot differ from the
        # run while the winner coincides -- which would print a table of rungs
        # the run never priced beside a correct answer.  The eclipse pair pins
        # `model_eclipse_power`, `max_dark_period_h` and the rotation fallback,
        # all of which the page states in words.  `tanker_cost_usd` pins the
        # orbital-refuelling charge, which this cascade does not express and
        # which would otherwise hide inside `launch_cost_usd`.
        "programme_options_priced": float(len(ladder["coarse"])
                                          + len(ladder["refine"])),
        "array_oversize_factor": C["oversize"],
        "dark_period_h": C["dark_h"],
        "tanker_cost_usd": 0.0,
        "return_volume_m3": M["ret_vol"], "tank_mass_frac": C["tank_frac"],
        "synodic_period_yr": DV["synodic"],
        "launch_window_wait_yr": DV["window_wait"],
        "mission_duration_yr": M["duration"],
        "campaign_cadence_yr": M["cadence"],
        "rig_trips_calendar_cap": M["calendar_cap"],
        "trips_per_ship": M["trips"], "programme_missions": P["n"],
        "fleet_ships": P["f"], "missions_per_ship": P["w"],
        "programme_span_yr": cst["span"],
        "market_clearing_fraction": rev["clearing"],
        "unsold_payload_kg": rev["unsold"],
        "surplus_payload_kg": rev["surplus"],
        "delivered_value_usd_per_kg": rev["delivered"],
        # 1.0 under every model but the demand curve, and this is asserted
        # against the row rather than assumed: `verify.py` check 7 holds the
        # same invariant from the other side.
        "saturation_multiplier": rev.get("sat", 1.0),
        "p_mining": rel["p_mining"], "p_success": rel["p_succ"],
        "gross_value_usd": P["expected"], "learning_curve_factor": cst["lc"],
        "launch_cost_usd": cst["lines"]["launch"],
        "outbound_prop_cost_usd": cst["lines"]["oprop"],
        "return_prop_cost_usd": cst["lines"]["rprop"],
        "capsule_cost_usd": cst["lines"]["capsule"],
        "power_system_cost_usd": cst["lines"]["plant"],
        "ep_system_cost_usd": cst["lines"]["ep"],
        "tank_cost_usd": cst["lines"]["tank"],
        "heat_shield_cost_usd": cst["lines"]["tps"],
        "hardware_cost_usd": cst["hardware"],
        "mining_rig_cost_usd": cst["lines"]["rig"],
        "rig_terminal_value_usd": cst["terminal"],
        "missions_sharing_rig": cst["share"], "ops_cost_usd": cst["ops"],
        "nre_cost_usd": cst["nre"], "autonomy_nre_cost_usd": cst["autonomy"],
        "licensing_cost_usd": cst["licensing"],
        "liability_cost_usd": cst["liability"],
        "launch_insurance_cost_usd": cst["launch_ins"],
        "recovery_cost_usd": cst["handover"],
        "contingency_cost_usd": cst["contingency"],
        "upfront_cost_usd": cst["upfront"], "ongoing_cost_usd": cst["ongoing"],
        "end_of_mission_cost_usd": cst["end"],
        "wacc_multiplier_upfront": cst["mult_up"],
        "wacc_multiplier_ongoing": cst["mult_on"],
        "programme_calendar_multiplier": cst["cal_cost"],
        "total_cost_usd": cst["total"],
        # 🚨  THE THREE SUMMARY COLUMNS, DERIVED RATHER THAN LEFT TO THE
        # READER.  `profit_usd` is the one the output CSV is SORTED by while
        # the project ranks on the ratio, which is a trap this module's own
        # `run_winner` exists to avoid -- so a document that shows the ratio
        # and not the profit leaves the reader unable to see why the file is
        # ordered as it is.  All three are one line each off quantities
        # already derived, and deriving them is what puts them in the check.
        "profit_usd": P["expected"] - cst["total"],
        "roi": ((P["expected"] - cst["total"]) / cst["total"]
                if cst["total"] > 0 else float("nan")),
        "usd_per_kg_cost": (cst["total"] / M["m_pay"] if M["m_pay"] > 0
                            else float("nan")),
        "bulk_value_usd_per_kg": C["bulk"],
        # The PURITY BOUND: the richest hold obtainable, which is 100% of the
        # best phase present.  A raw RUN was never given one, so the model
        # reports the bulk value instead of a bound that does not bind.
        # 🚨  THE CONDITION IS THE RUN'S SETTING, NOT THIS MISSION'S.  A
        # body that declines to concentrate inside a beneficiated run still
        # carries the bound its search was given; see `run_setting`, which is
        # where the measurement behind that sentence lives.  The model takes
        # the floor too, because a bound below the bulk value would not be one.
        "best_phase_usd_per_kg": (max([C["bulk"]] + [p[2] for p in C["phases"]])
                                  if C["run_beneficiated"] else C["bulk"]),
    }


# -------------------------------------------------------------------- driver
CHROME = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/usr/bin/google-chrome", "/usr/bin/chromium",
]


# Columns a Stage 4 row repeats from its Stage 1 row that are provenance
# rather than properties of the body, and so never stand in for it.
_NOT_BODY = ("designation", "pipeline_version", "catalog_date")


def body_as_the_run_read_it(archived, body):
    """The body with every column the ROW carries taken from the row, when the
    installed catalog postdates the run; and {column: installed value} for
    every column that moved.

    🚨  A RUN OLDER THAN THE INSTALLED CATALOG READ A DIFFERENT BODY, and the
    row is the only surviving record of it.  The 2026-09 campaign cells were
    run on the 2026-08-11 build, which is not on disk, so 2021 CX5 came out
    0.0644 km across from the installed release against the 0.0817 km its run
    used, and every page about those cells refused.  A body's diameter,
    density and composition are INPUTS the run recorded beside its answer,
    the same way a propellant price is recovered from the row's cost and mass
    (`run_propellant_price`), not outputs read back to fit it.  Only columns
    the row actually carries move, and the page names each one.
    """
    manifest = os.path.join(ROOT, "asteroid_pipeline", "catalog_manifest.json")
    if (body is None or not os.path.exists(manifest)
            or run_could_read(archived, manifest)):
        return body, {}
    body = body.copy()
    moved = {}
    for col in archived.index:
        if col in _NOT_BODY or col not in body.index:
            continue
        value = archived[col]
        if value is None or (not isinstance(value, str) and pd.isna(value)):
            continue
        old = body[col]
        same = (old == value) if isinstance(value, str) or isinstance(old, str)             else (not pd.isna(old) and float(old) == float(value))
        if not same:
            body[col] = value
            moved[col] = old
    if "diameter_km" in moved:
        # The row's diameter is a GIVEN, not a sizing from H and an albedo:
        # both renderers branch on this label (`diameter_from_h`).
        moved["diameter_source"] = body.get("diameter_source")
        body["diameter_source"] = "run_row"
    return body, moved


def build(archived, label, body=None, run_beneficiated=None):
    """Derive one winner end to end, and check it against its own row.

    `archived` is the row being documented, from wherever it came: a live
    Stage 4 catalog or a gzipped campaign archive.  The derivation does not
    care which, and deliberately: "the best case of this run" and "the best
    cell of that campaign" are the same question asked of different artefacts.
    """
    designation = str(archived["designation"])
    # The rate log belongs to THIS derivation; see RATE_LOG.
    del RATE_LOG[:]
    # `body` is passed in by `--sweep`, which reads every body it needs in ONE
    # pass over the full catalog rather than one pass each; see
    # `catalog_bodies`.  A single document still just asks for its own.
    if body is None:
        body = catalog_body(designation)
    # The build this row's run read, where it is kept; see `run_catalog`.
    kept = run_catalog(archived, designation)
    if kept is not None:
        body = kept[0]
        print("  Stage 1     the body is read from %s, the build this run "
              "read, kept at %s" % (kept[2], os.path.relpath(kept[1], ROOT)))
    # calc v1.26.0: the installed catalog carries both phase columns, and the
    # row's run read one.  Trimmed before anything reads the body.
    body = body_for_run(archived, body)
    body, body_from_row = body_as_the_run_read_it(archived, body)
    # The prices have to be chosen before anything is derived, and they are
    # chosen by the ROW's destination rather than by the config, for the same
    # reason the legs are.  See `mineral_catalog_for`.
    tables = reference_tables(row_destination(archived), archived)
    C = context(body, archived, tables)
    C["body_from_row"] = body_from_row
    C["mining_old_default"] = old_mining_default(archived)
    # Which Stage 2 and Stage 3 tables priced this page; see `run_could_read`.
    C["inputs_from"] = (tables["minerals_from"], tables["transport_from"])
    C["provenance"] = tables["provenance"]
    C["files"] = dict(tables["files"])
    if kept is not None:
        C["files"]["asteroid_catalog_file"] = kept[1]
        C["catalog_build"] = kept[2]
    source = (getattr(archived, "attrs", None) or {}).get("path")
    if source:
        C["files"]["output_filename"] = source
        C["files"]["output_dir"] = os.path.dirname(source)
    # Before anything is derived: what the ROW charges decides what the
    # derivation charges.  See `terms_in_force`.
    C["terms"] = terms_in_force(archived, C["cfg"])
    C["run_beneficiated"] = run_setting(archived, C["cfg"], run_beneficiated)
    # Only ever read to EXPLAIN a disagreement; the cascade derives both of
    # these itself and never consults them.  The feed is the one the mining cap
    # is comparable with -- the cap limits what may be DUG, and the payload is
    # what comes home.  See `mining_cap_note`.
    C["archived_payload"] = float(archived.get("max_payload_kg") or 0.0)
    C["archived_feed"] = float(archived.get("feed_processed_kg") or 0.0)
    C["phased"] = run_phases(archived, body)
    C["phases_col"] = phases_column(body)
    # calc v1.25.0: a flown refinery values every phase before Stage 2's
    # refining deduction; see `gross_minerals`.  `price_parts` above was read
    # off the table before the switch, so it still says what Stage 2 wrote.
    C["refinery"] = run_refinery(archived)
    # calc v1.27.0: whether the row's run trimmed an overshooting payload
    # rather than refusing it.  The column exists only from that release, so
    # an older row's run refused, whatever this process's config says.
    C["repair"] = (archived is not None and "settle_repairs" in archived
                   and bool(getattr(C["cfg"], "repair_settled_overshoot", False)))
    # calc v1.28.0: whether the row's run backed its sizing loop off rather
    # than refusing a pass that overshot.  The same rule as the repair: the
    # column exists only from that release.
    C["damp"] = (archived is not None and "sizing_damped" in archived
                 and bool(getattr(C["cfg"], "damp_sizing_loop", False)))
    # calc v1.29.0: how far over the vehicle a settled stack may land.  It
    # adds no column, so the row's own calc stamp says which test its run
    # used: before 1.29.0 the strict one, whatever this process's config says.
    C["launch_rtol"] = (float(getattr(C["cfg"], "launch_capacity_rtol", 0.0))
                        if run_calc_at_least(archived, (1, 29, 0)) else 0.0)
    # calc v1.45.0: the General_Research method flags moved to on by default.
    # None of them adds a column that settles it, so the row's calc stamp
    # does: before 1.45.0 the default was off, and from it this process's
    # config is read, which the compared columns hold to the run.
    C["gr"] = {f: (run_calc_at_least(archived, (1, 45, 0))
                   and bool(getattr(C["cfg"], f, False)))
               for f in GR_FLAGS}
    # calc 1.47.0, rc-246 and rc-134.  Each adds a column, so the row says
    # whether its run had the term: `ep_return_unit_kg` and `tps_frac`.  An
    # older row's run flew the one-way stage (or `carry_ep_home`'s, which
    # dates from calc 1.39.0 and is off by default) and the flat shield,
    # whatever this process's config says.  The compared columns
    # `ep_return_unit_kg` and `tps_frac` hold the config to a newer row.
    # calc 1.35.0: mining reliability grows per wave flown, not per mission
    # ordered.  No column, so the row's calc stamp says which its run read.
    C["heritage_waves"] = run_calc_at_least(archived, (1, 35, 0))
    C["ep_units"] = (archived is not None and "ep_return_unit_kg" in archived
                     and bool(getattr(C["cfg"], "separate_ep_units", False)))
    # calc 1.50.0: the layout solved to the end each way, and the last repair.
    # No column, so the row's calc stamp says whether its run had them.
    C["ep_search"], C["finish_repairs"] = (
        run_calc_at_least(archived, (1, 50, 0))
        and bool(getattr(C["cfg"], f, False))
        for f in ("search_ep_layout", "finish_settle_repairs"))
    C["liberation_whole"] = run_calc_at_least(archived, (1, 35, 0))
    C["carry_ep_home"] = (run_calc_at_least(archived, (1, 39, 0))
                          and bool(getattr(C["cfg"], "carry_ep_home", False)))
    C["tps_scaled"] = (archived is not None and "tps_frac" in archived
                       and bool(getattr(C["cfg"], "scale_tps_with_entry_speed",
                                        False)))
    isru_processing_terms(C, archived)
    if C["refinery"]:
        tables["minerals"] = gross_minerals(tables["minerals"])
        C["minerals"] = tables["minerals"]
        C["refinery_rate"] = C["val"]("In-space processing plant throughput")
    # calc v1.38.0 `model_cargo_volume`: each mineral's own density (kg/L),
    # for those the Stage 2 table states one for.
    C["phase_density"] = {}
    if C["gr"]["model_cargo_volume"] and "density_gcm3" in tables["minerals"]:
        rho = pd.to_numeric(tables["minerals"]["density_gcm3"], errors="coerce")
        C["phase_density"] = {
            name: float(r) for name, r in zip(tables["minerals"]["name"], rho)
            if math.isfinite(r) and r > 0}
    phases, alloy, yields, ways, refine_wh = phase_table(
        body, tables["minerals"], C["phased"])
    C["refine_wh"] = refine_wh
    C["refine_how"] = {n: dict(h) for n, h in _HOW.items()}
    C["refine_raw_wh"] = 0.0
    for name, frac, _price in phases:
        C["refine_raw_wh"] += frac * refine_wh.get(name, 0.0)
    caps, alias, market_ids = market_ceilings(tables["minerals"])
    C["phases"] = phases
    # calc v1.24.0: with phases, the alloy is one phase among several priced
    # from yields, and it may even be sold as it is.  `ways` holds every such
    # phase's two prices; the alloy block below is the four-fraction page's.
    C["ways"] = ways
    # calc v1.26.0: what each merged product is made of; see merge_inseparable.
    C["merged"] = {p: list(g) for p, g in _MERGED.items()}
    C["alloy"] = alloy if not C["phased"] else 0.0
    C["yields"] = yields if not C["phased"] else {}
    # The three things needed to reproduce the alloy price on the page.  It is
    # the only price in the model that is not a row lookup, so a document that
    # printed it and not its inputs would be asking to be trusted.
    import master as _m
    C["element_price"] = dict(zip(tables["minerals"]["name"],
                                  tables["minerals"]["price_usd_per_kg"]))
    C["rare_metals"] = set(_m.RARE_METAL_ELEMENTS)
    C["kappa"] = float(body.get("comp_pgm_enrichment") or 1.0)
    # ⚠️  A RUNNING `+=`, NOT `sum()`: spacevalue's
    # `asteroid_bulk_value_usd_per_kg` accumulates term by term, and `sum()`
    # over floats is compensated since CPython 3.12, which put this one ULP
    # off the row on 2018 DT (calc 1.49.10).
    C["bulk"] = 0.0
    for _n, f, p in phases:
        C["bulk"] += f * p
    # ⚠️  THE RESIDUAL'S MARKET FOLLOWS THE ROW'S RELEASE.  Before calc
    # 1.21.1 a phase with no Stage 2 row of its own (the composition residual,
    # `other (bulk silicate)`) sold into no ceiling at all; 1.21.1 gave it the
    # silicates ceiling as a COPY of its own; 1.21.2 pooled the two into one
    # allowance, which is what `alias` says today.  Deriving a 2026-08 raw row
    # with the pool put its demand-curve multiplier 11% low.
    stamp = calc_stamp(archived)
    C["residual_market"] = "pooled"
    if stamp is not None and stamp < (1, 21, 2):
        C["residual_market"] = "copy" if stamp >= (1, 21, 1) else "none"
        caps = dict(caps)
        for n, _f, _p in phases:
            if n not in caps and n in alias and stamp >= (1, 21, 1):
                caps[n] = caps.get(alias[n], float("inf"))
        alias = {}
    C["market_kg"] = caps
    # As `phase_market_key` resolves it: the phase's own row if it has one,
    # else its alias, and either way the market that row sells into.
    C["market_keys"] = {n: market_ids.get(k, k)
                        for n, k in ((n, n if n in caps else alias.get(n, n))
                                     for n, _f, _p in phases)}
    C["chain"] = delivery_chain(C)
    # ⚠️  DERIVED AND THEN HELD TO MODULE 2's OWN ANSWER.  Walking the chain
    # here is what lets the page show it; agreeing with `delivered_cost_usd_per_kg`
    # to the last bit is what says the walk is the model's and not a second
    # opinion about it.  A destination with no legs prices at zero on both
    # sides, which is the Earth's surface and not a failure.
    if abs(C["chain"]["usd_per_kg"] - C["p_l"]) > 1e-9 * max(1.0, C["p_l"]):
        sys.exit("the delivery chain derived here gives %.10f $/kg and "
                 "Module 2 gives %.10f; the leg walk has drifted from "
                 "`delivered_cost_usd_per_kg`."
                 % (C["chain"]["usd_per_kg"], C["p_l"]))
    check_delivery_pricing(C)
    B = derive_body(C)
    DV = derive_dv(C)
    # calc v1.45.0 `gate_surface_escape`, for the pages; see `surface_escape`.
    C["escape"] = (surface_escape(C) if C["gr"]["gate_surface_escape"]
                   else None)
    DV.update(derive_periods(C))
    # calc 1.47.0: the shield scales with the speed of the entry flown, so
    # it is known only once the apsis is.  See `tps_for_entry`.
    C["tps"] = tps_for_entry(C, DV)
    C["tps_frac"] = C["tps"]["frac"]
    sweep = concentration_sweep(C, B, DV)
    if (C["terms"]["market_open"] and
            abs(sweep["winner"][2]["ladder"]["best"]["rev"]["sat"] - 1.0)
            > 1e-9):
        # A row older than the market column whose multiplier is exactly 1.0,
        # and a curve that would have bent it: the run had the term off.
        C["terms"]["market"] = "unbounded"
        sweep = concentration_sweep(C, B, DV)
    _kind, ratio, won = sweep["winner"]
    M, ladder = won["M"], won["ladder"]
    P = ladder["best"]
    result = check(comparable(C, B, DV, M, P, ladder), archived)
    C["population"] = int(getattr(archived, "attrs", {}).get("population") or 0)
    return {"C": C, "B": B, "DV": DV, "M": M, "P": P, "ladder": ladder,
            "sweep": sweep, "ratio": ratio, "archived": archived,
            "check": result, "cell": label, "designation": designation,
            # 🚨  THE FOOTER'S OWN CLAIM, DERIVED.  It used to be a typed
            # sentence saying this file reads nothing from the model but
            # reference data, and that was false in four places.  Scanned off
            # this file's AST now, so a borrow added tomorrow discloses itself
            # on the next render whether or not anybody remembers the footer.
            "borrows": borrowed_shape(),
            "terms": C["terms"]}


def render_pdf(html_path, pdf_path, extra=(), wait_s=120.0):
    """Print the document with headless Chrome, which is what made the first.

    🚨  THE LAUNCHER RETURNS BEFORE THE PRINT LANDS, AND THE OLD FILE ANSWERED
    FOR THE NEW ONE.  On Windows `msedge.exe` hands the job to a child and
    exits, so the PDF appears a second or two after `subprocess.run` returns.
    This used to test `os.path.exists` at once: on a machine that had printed
    the document before, the PREVIOUS file passed that test and the run said
    "wrote" over a page it had not written; on a clean one it said nothing was
    written while the print was still on its way.  Found 2026-10-13 when a
    browser update made the hand-off slow enough to lose every race.  So the
    target is removed first and the file is waited for until it is complete:
    present, ending in `%%EOF`, and the same size on two looks.
    """
    import time
    exe = next((p for p in CHROME if os.path.exists(p)), None)
    if exe is None:
        print("  no Chrome or Edge found; the HTML is written, print it by hand")
        return False
    if os.path.exists(pdf_path):
        os.remove(pdf_path)
    subprocess.run([exe, "--headless", "--disable-gpu", "--no-sandbox",
                    "--no-pdf-header-footer"] + list(extra)
                   + ["--print-to-pdf=%s" % pdf_path, html_path],
                   check=True, capture_output=True)
    deadline, last = time.time() + wait_s, -1
    while time.time() < deadline:
        size = os.path.getsize(pdf_path) if os.path.exists(pdf_path) else -1
        if size > 0 and size == last:
            with open(pdf_path, "rb") as fh:
                fh.seek(max(0, size - 64))
                if b"%%EOF" in fh.read():
                    return True
        last = size
        time.sleep(0.5)
    print("  the browser did not finish %s within %.0f s" % (pdf_path, wait_s))
    return False


def pdf_pages(pdf_path):
    """How many pages a PDF has, counted off its page objects."""
    with open(pdf_path, "rb") as fh:
        return len(re.findall(rb"/Type\s*/Page[^s]", fh.read()))


def describe_terms(terms):
    """One line naming the optional terms the documented row carries."""
    on = [name for name, live in (("reliability", terms["reliability"]),
                                  ("learning curve", terms["learning"]),
                                  ("cost of capital", terms["wacc"]),
                                  ("insurance", terms["insurance"])) if live]
    if terms["surplus_frac"] > 0:
        on.append("surplus at %.0f%%" % (terms["surplus_frac"] * 100.0))
    return ", ".join(on) if on else "none (physics only)"


# ---------------------------------------------------------- completeness
# 🚨  A CHECK THAT THE NUMBERS ARE RIGHT IS NOT A CHECK THAT THE PAGE IS
# COMPLETE, and the two failures look identical from inside `check`: zero
# differing, every time.  A quantity that is never DISPLAYED is never compared
# either, so the check above is silent about anything the page leaves out --
# and it was silent about `hardware_cost_usd`, whose five components were all
# printed and whose sum was not, and about `profit_usd`, which is the column
# the output CSV is sorted by.
#
# ✅  SO COMPLETENESS IS MEASURED SEPARATELY, AND IT IS MEASURED HERE RATHER
# THAN FROM MEMORY.  This audit has been run by hand once per release and
# thrown away each time; on its last run it found cost lines rendering at two
# significant figures, a ceiling the page never mentioned, and text columns
# that decide how a number beside them should be read.  A check that finds
# defects on every run it is given and is then discarded is this repo's most
# expensive habit -- `verify.py`'s header is a list of what it has cost.  It
# is a subcommand now, and on its first run as one it found the zero-plant
# branch asserting a specific power whose three terms were nowhere on the
# page.
NUMBER = re.compile(r"-?\d[\d,]*(?:\.\d+)?(?:[eE][-+]?\d+)?")

# The page is allowed to change a number's UNIT and not its value: dollars
# render in millions, metres per second in kilometres, fractions as percent.
# ⚠️  EVERY SCALE ADDED HERE WEAKENS THE AUDIT, because each one is another
# chance for a column to match a number it has nothing to do with.  So the
# run prints how many columns each scale accounted for: a page that suddenly
# needs `percent` or `billions` for a dozen of them is matching by
# coincidence, and the tally is the only warning of that a clean run gives.
# ⚠️  `1e6` IS THE ONE THAT RUNS THE OTHER WAY, AND IT IS NOT A NEW
# LICENCE.  calc writes `gross_M$`, `cost_M$` and `profit_M$`, which are three
# columns the page already shows divided by a million; they matched only while
# `musd` happened to render those same three in millions, so making `musd` fall
# back to dollars on a small line took them off the page in the audit's eyes
# while the reader could see them perfectly.  The page is allowed to change a
# number's unit and not its value -- this is that sentence for a column that
# arrives already scaled.
SCALES = ((1.0, "as is"), (1e-6, "millions"), (1e-3, "thousands"),
          (1e-9, "billions"), (100.0, "percent"), (1e3, "x1000"),
          (1e6, "M$ column"))

# How tightly a page number has to pin a value before the match counts as
# evidence.  One percent is two significant figures, which every formatter on
# the page clears comfortably -- `fmt` shows at least one decimal, `prec`
# shows twelve significant figures, and `musd` scales its precision to the
# size of the line.  It is the bare integers that this excludes, and they are
# matched exactly or not at all.
RESOLUTION = 0.01

# Columns a complete page is not expected to print, each with its reason.
# ⚠️  ADD A ROW WHEN YOU HAVE READ THE FINDING AND DECIDED TO KEEP IT, never
# to quiet a red line you have not read.  Every row here is a claim that the
# page is better without the number, and each one was argued once.
NOT_SHOWN = {
    "catalog_date": "when the run happened, not what it computed",
}


def rendered_text(html_text):
    """The page as a reader sees it: tags out, entities back, one string.

    Tags become a space rather than nothing, so that two numbers in adjacent
    cells cannot be concatenated into a third number that appears on no part
    of the page.
    """
    import html as html_module
    text = re.sub(r"(?is)<(script|style).*?</\1>", " ", html_text)
    text = re.sub(r"<[^>]+>", " ", text)
    return html_module.unescape(text)


def page_numbers(text):
    """Every number the page shows, with the precision it was shown at.

    A number printed with `d` decimals states its value to within half of the
    last place, so each pair carries its own tolerance and the caller never
    has to guess one.  An exponential rendering carries its tolerance the same
    way: `1.234e-06` is precise to 0.0005e-06, not to 0.0005.
    """
    found = []
    for token in NUMBER.finditer(text):
        raw = token.group(0).replace(",", "").lower()
        try:
            value = float(raw)
        except ValueError:
            continue
        mantissa, marker, exponent = raw.partition("e")
        decimals = len(mantissa.partition(".")[2])
        half = 0.5 * (10.0 ** -decimals) * (10.0 ** (int(exponent) if marker
                                                     else 0))
        found.append((value, half))
    return found


def on_page(value, numbers, slack=0.0, scales=SCALES):
    """The scale at which the page shows `value`, or None if it does not.

    `slack` is the uncertainty in `value` ITSELF, which is zero for a float
    off the row and is not zero for a number recovered from a rounded string:
    `payload_mix` states its masses to the kilogram, so a hold of 98,618.4 kg
    reaches here as 98,618 and would miss a page that printed the true figure.
    The two tolerances add, in the units the comparison is made in.

    🚨  A MATCH IS ONLY EVIDENCE IF THE PAGE NUMBER IS PRECISE ENOUGH TO BE
    ONE, AND THE FIRST VERSION OF THIS FUNCTION WAS NOT.  Consistency with a
    rounding is the whole test, so a page printing a bare `0` was consistent
    with any cost in the model once the audit was allowed to look in billions,
    and a bare `3` with anything from 2.5 to 3.5 at six different scales.
    MEASURED RATHER THAN FEARED: every numeric column was moved by 31% and
    **99 of 100 still matched**, which is a check that reports clean and means
    nothing -- the exact failure this repo files under a diagnostic that
    agrees with itself perfectly.  A page number must now pin the value to
    within `RESOLUTION`, or print it exactly; the same perturbation now
    matches 3 of 100.

    ⚠️  `RESOLUTION` IS A RULE ABOUT THE PAGE'S PRECISION, NOT THE VALUE'S.
    It used to be tested against `half + slack`, so a small phase in
    `payload_mix` could never match: 43.6 kg of ammonia reaches here as "44kg",
    whose own rounding (0.5 kg) is already 1.1% of it, and the page printing
    43.6 to a tenth of a kilogram was refused for the column's coarseness
    rather than its own.  The page has to pin the figure; it cannot be asked
    to pin it more tightly than the column it is checked against states it.
    """
    for scale, name in scales:
        target = value * scale
        half_room = slack * abs(scale)
        for shown, half in numbers:
            gap = abs(target - shown)
            # Printed exactly, at whatever precision: an integer rendered as
            # an integer is the commonest case and carries no rounding at all.
            if gap <= abs(target) * 1e-12:
                return name
            if (gap <= (half + half_room) * (1.0 + 1e-9)
                    and half <= RESOLUTION * abs(target)):
                return name
    return None


def composite(word):
    """A text cell split into the words and numbers it is made of, or None.

    Returns None for a cell that is a single word, which is the ordinary case
    and wants the substring test instead.  A cell with digits in it is taken
    apart: `nickel-iron 98,618kg; silicates 40,785kg` becomes three names and
    three masses, each of which the page has to account for separately.
    """
    if not NUMBER.search(word):
        return None
    parts = []
    for piece in re.split(r"[;,]?\s+", word):
        piece = piece.strip()
        if not piece:
            continue
        number = NUMBER.match(piece)
        if number and number.group(0) not in ("-",):
            raw = number.group(0).replace(",", "")
            try:
                parts.append(("number", float(raw), len(raw.partition(".")[2])))
            except ValueError:
                parts.append(("word", piece, 0))
        else:
            # A trailing unit is not a word the page owes the reader: `98,618kg`
            # is one number wearing its unit, and the unit is on the page's own
            # column header rather than beside the figure.
            stripped = re.sub(r"^[^A-Za-z]*|[^A-Za-z)]*$", "", piece)
            if stripped:
                parts.append(("word", stripped, 0))
    return parts or None


def composite_part_on_page(part, text, numbers):
    """One piece of a composite cell: a word to find or a number to match."""
    kind, value, decimals = part
    if kind == "word":
        return value.lower() in text.lower()
    # 🚨  AS IT IS, AND AT NO OTHER SCALE.  A number inside a text cell
    # carries its unit with it (`44kg`) and the page prints it in that unit,
    # so the unit search has nothing to find -- and everything to lose, because
    # the cell's own rounding scales with it: 0.5 kg is +/-50 at the percent
    # scale, and 44 kg of ammonia matched an unrelated `$4,402.91` there.
    return on_page(value, numbers, slack=0.5 * (10.0 ** -decimals),
                   scales=SCALES[:1]) is not None


def audit_columns(row, text, numbers, skip=None):
    """Every column of the row against the rendered page.

    ⚠️  A ZERO MATCHES ANYTHING AND IS THEREFORE NOT EVIDENCE.  A raw mission
    carries a third of its ISRU and heat-shield columns at 0.0, and a page
    that happens to print a zero anywhere would let the audit congratulate
    itself on every one of them.  They are counted apart, and the summary
    quotes the non-zero total, which is the number that means something.
    """
    missing, shown, zeros, exempt = [], [], [], []
    skip = NOT_SHOWN if skip is None else skip
    for column in row.index:
        value = row[column]
        if column in skip:
            exempt.append(column)
            continue
        if value is None or (not isinstance(value, str) and pd.isna(value)):
            zeros.append(column)
            continue
        if isinstance(value, str):
            # A text column is a WORD the page has to say, and it usually
            # decides how a number beside it should be read: `thrust_scaling`
            # is what separates a conventional thruster's specific mass from a
            # replicated device's, and the figure alone does not say which.
            word = str(value).strip()
            if not word:
                zeros.append(column)
                continue
            if word.lower() in text.lower():
                shown.append((column, "verbatim"))
                continue
            if word.replace("_", " ").lower() in text.lower():
                shown.append((column, "words"))
                continue
            # 🚨  AND WHEN IT IS NOT A WORD AT ALL, TAKE IT APART.
            # `payload_mix` is three phase names and three masses in one cell,
            # and asking whether that whole string appears on the page asks
            # the wrong question: the page renders the same hold as a TABLE,
            # so the audit reports a gap that is a punctuation difference.  A
            # text column carrying digits is a sentence of numbers, and every
            # part of it is checked on its own -- a stronger test than the
            # substring above, because it holds the hold table to the row
            # phase by phase and kilogram by kilogram.
            # ⚠️  THE ORDER MATTERS AND IS NOT COSMETIC.  `pipeline_version`
            # is `1.22.0`, which a number-splitter reads as 1.22 and a version
            # is not a measurement; trying the whole string first means only
            # the cells that really are composites are ever taken apart.
            parts = composite(word)
            if parts:
                absent = [part for part in parts
                          if not composite_part_on_page(part, text, numbers)]
                if absent:
                    missing.append((column, "; ".join(str(p[1])
                                                      for p in absent)))
                else:
                    shown.append((column, "part by part"))
                continue
            missing.append((column, word))
            continue
        try:
            number = float(value)
        except (TypeError, ValueError):
            continue
        if number == 0.0:
            zeros.append(column)
            continue
        scale = on_page(number, numbers)
        if scale:
            shown.append((column, scale))
        else:
            missing.append((column, number))
    return {"missing": missing, "shown": shown, "zeros": zeros,
            "exempt": exempt}


def audit_rates(text, numbers):
    """Every reference-table constant the derivation read, against the page.

    🚨  ASK OF EVERY DISPLAYED NUMBER: COULD A READER REPRODUCE IT FROM WHAT
    IS ALSO ON THE PAGE?  Where the answer is no, the page is asking to be
    trusted, which is the one thing a worked calculation must never do.  A dig
    time cannot be checked without the rig's throughput, and a power draw
    cannot be checked without the three energy rates behind it.  Neither of
    those is an output column, so `audit_columns` cannot see either.
    """
    missing, shown = [], []
    seen = set()
    for table, field, value in RATE_LOG:
        if (table, field) in seen:
            continue
        seen.add((table, field))
        scale = on_page(value, numbers)
        if scale:
            shown.append((table, field, value, scale))
        else:
            missing.append((table, field, value))
    return {"missing": missing, "shown": shown}


# The factor the audit moves every number by to measure itself.  Not round,
# deliberately: 1.3 would land on a page that happens to print both a value
# and a third of it, and this audit exists because a plausible-looking
# coincidence is exactly what it is bad at telling from a real match.
PERTURBATION = 1.317


def discrimination(row, text, numbers):
    """How often the audit matches a number the page has never contained.

    🚨  A COMPLETENESS MATCHER THAT ACCEPTS ANY ROUNDING ACCEPTS EVERYTHING,
    and it looks identical to one that works: both print a clean line.  The
    first version of this audit matched **99 of 100** columns after every one
    of them had been moved by 31%, because a page printing a bare `0` is
    consistent with any cost in the model once six unit scales are allowed.
    So the audit measures itself, on every run, against the same page: move
    every number and count how many still find a home.  A few percent is the
    floor -- the page holds hundreds of numbers and some collision is
    inevitable -- and anything approaching the column count means the matcher
    has stopped discriminating and the clean line above it means nothing.

    ⚠️  THE NUMBERS INSIDE A TEXT COLUMN ARE MOVED TOO, because they go
    through `on_page` with a slack of their own and were never measured: the
    phase masses in `payload_mix` are where a loose tolerance would hide.
    Only the cells `audit_columns` takes apart are moved; one it finds
    verbatim (`2007 WU3`, `1.30.0`) is a word, not a measurement.
    """
    fake = row.copy()
    moved = composite_hits = 0
    lowered = text.lower()
    for column in row.index:
        value = row[column]
        if isinstance(value, str):
            word = value.strip()
            if (not word or word.lower() in lowered
                    or word.replace("_", " ").lower() in lowered):
                continue
            for kind, number, decimals in composite(word) or ():
                if kind == "number" and number != 0.0:
                    moved += 1
                    composite_hits += composite_part_on_page(
                        (kind, number * PERTURBATION, decimals), text, numbers)
            continue
        if value is None:
            continue
        try:
            number = float(value)
        except (TypeError, ValueError):
            continue
        if number == number and number != 0.0:
            fake[column] = number * PERTURBATION
            moved += 1
    out = audit_columns(fake, text, numbers)
    hits = composite_hits + sum(1 for column, _how in out["shown"]
                                if not isinstance(row[column], str))
    return hits, moved


def not_shown(row):
    """The columns this page is not expected to print, for THIS row.

    ⚠️  MOST OF IT IS A CONSTANT AND ONE ENTRY IS NOT, WHICH IS THE POINT.
    Whether the page owes the reader `comp_group` depends on the row: the
    header prints the taxonomy group only where it says something the spectral
    letter does not, so on a `D` / `D-type` body the column is deliberately
    absent and on an `M` / `X-complex` body it is deliberately there.  A flat
    exemption would cover both and stop checking the case that matters, so
    the question is asked of the renderer, which owns the rule.
    """
    import worked_calculation_doc
    out = dict(NOT_SHOWN)
    if worked_calculation_doc.group_restates_type(
            row.get("comp_group"), row.get("spectral_type")):
        out["comp_group"] = ("the spectral letter already says it; the header "
                             "drops a group that only restates the type")
    return out


# ──────────────────────────────────── what this derivation borrows
# 🚨  A PAGE THAT DERIVES EVERY FIGURE CAN STILL TYPE A CLAIM ABOUT
# ITSELF, AND THIS ONE DID.  The Verification footer told every reader that
# "the transfer, the tankage, the mass cascade and its fixed point, the
# electric stage, the plant, the knapsack, the clock, the ceilings and the
# whole cost cascade are written out from the equations here, not called out
# of the pipeline", and that "what it reads from the model is reference data
# and table accessors".  That was FALSE in four places, three of them inside
# things the same sentence NAMES:
#
#   the plant  -> `eclipse_effective_w_per_kg`, the night-side derate, whose
#                 battery term is about a third of the plant mass
#   the clock  -> `synodic_period_yr`, Kepler plus a cap that BINDS
#   the price  -> `delivered_cost_usd_per_kg`, printed in the substitution
#                 table three paragraphs below the chain that derives it
#   the ladder -> `_programme_ladder_cached`, which the module docstring also
#                 denied while `programme_ladder`'s own docstring, twelve
#                 hundred lines below, explained why it is deliberate
#
# The first two are written out now.  The third prints its own answer.  The
# fourth stays, because reproducing the search's SHAPE by hand would be a
# second opinion about what the search proposed rather than a check on what it
# concluded -- so it is DISCLOSED instead, which is the thing a footer denying
# it could never do.
#
# ⚠️  THE LESSON IS NARROWER THAN "DERIVE EVERYTHING" AND IS THE ONE THIS
# REPO KEEPS ARRIVING AT: a claim about a number rots exactly like the number,
# and nothing was checking this one because it carries no digit.  Check 14
# reads every digit reaching prose; it cannot read a sentence that asserts
# which functions a file calls.  So the sentence is DERIVED now, off the
# register below, by walking this file's own AST.  Add a borrow and the
# footer says so on the next render whether or not anybody edits it.

# Every attribute of `master` this file may touch, and what kind of borrowing
# it is.  ⚠️  `data` is a reference table, a config or an accessor into one:
# the footer's claim covers these and they need no disclosure.  `shape` is a
# DECISION borrowed on purpose, and the footer names every one of them.
#
# ⚠️  ADD A ROW WHEN YOU HAVE DECIDED TO BORROW, never to quiet a red line.
# A row nothing matches is a permission still being granted for a call
# somebody has since removed, which is how an allowlist stops being a decision
# -- the same rule `TYPED_OK` is under.
BORROWED = {
    "CALC_CONFIG": ("data", "the run's own config"),
    "DEFAULT_FAIRING_VOLUME_M3": (
        "data", "the fairing the model flies when a vehicle row gives none"),
    "DELIVERY_ARCHITECTURES": ("data", "the destination table"),
    "MINERAL_CONFIG": ("data", "where Stage 2 caches its price releases"),
    "FRACTION_TO_MINERAL": ("data", "composition column -> mineral name"),
    "RARE_METAL_ELEMENTS": ("data", "which elements price as rare metals"),
    "TAXONOMY_COMPOSITION": ("data", "Module 1's taxonomy fractions"),
    "_DELIVERY_LEGS": ("data", "the leg chain `delivery_chain` walks itself; Module 2 re-exports it from spacevalue, which takes it from spacecost.delivery"),
    "_LEO_USD_PER_KG": ("data", "the launch price, off spacecost's vehicle table"),
    "_PHASE_MARKET_ALIAS": ("data", "phase -> market key"),
    "_RESIDUAL_PHASE": ("data", "the name of the composition residual"),
    "_INSEPARABLE": (
        "shape", "which phases no process separates, so are sold as one product; the blend is priced here"),
    "_load_csv": ("data", "the CSV loader, so the tables are read as the run read them"),
    "_ops_value": ("data", "a row out of the operational table"),
    "window_phasing_au": ("data", "a lookup into DELIVERY_ARCHITECTURES"),
    "delivered_cost_usd_per_kg": (
        "data", "compared against this file's own chain, never printed"),
    "_market_mode": ("shape", "which market model the ladder is keyed on"),
    "_programme_ladder_cached": (
        "shape", "which (N, F, W) the search proposed; every value is priced here"),
    "_fleet_refinement_cached": (
        "shape", "the fleet refinement pass around the coarse winner"),
    "_DAMP_MIN_STEP": (
        "shape", "how far the damped sizing loop backs off before it refuses"),
    "_EXACT_REPAIRS": (
        "shape", "how many repairs aim at the ceiling itself; each is solved here"),
    "_LAST_AIM": (
        "data", "the share of the ceiling the repair after those aims at"),
    "_DAMP_EXTRA_PASSES": (
        "shape", "the passes the sizing loop is given once it has backed off"),
    "_G_SI": ("data", "the gravitational constant, for the surface-escape "
                      "gate"),
    "_LOAD_RESIZE_TRIES": (
        "shape", "how many of the rungs past the body's budget a smaller load "
                 "is tried for; each load is priced here"),
}


def model_borrows(path=None):
    """What this file takes from `master`, and anything not on the register.

    Walks the AST rather than grepping, so an alias (`import master as _m`) is
    followed and a `master` in a comment or a docstring is not counted.
    Returns `(borrows, findings)`: the first is what the footer discloses, the
    second is what a checker fails on.

    ⚠️  THE SECOND LIST HAS TWO HALVES AND BOTH ARE FINDINGS.  A call with
    no row is a borrowing nobody decided; a row with no call is a decision
    nobody has read since the call went away.
    """
    import ast
    if path is None:
        path = os.path.abspath(__file__)
    with open(path, encoding="utf-8") as handle:
        tree = ast.parse(handle.read())
    aliases = {a.asname or a.name for node in ast.walk(tree)
               if isinstance(node, ast.Import)
               for a in node.names if a.name == "master"}
    owner = {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for n in range(node.lineno, (node.end_lineno or node.lineno) + 1):
                owner.setdefault(n, node.name)
    seen = {}
    for node in ast.walk(tree):
        if (isinstance(node, ast.Attribute)
                and isinstance(node.value, ast.Name)
                and node.value.id in aliases):
            seen.setdefault(node.attr, []).append(
                (node.lineno, owner.get(node.lineno, "<module>")))
    findings = []
    for attr in sorted(seen):
        if attr not in BORROWED:
            where = ", ".join("%s:%d" % (fn, ln) for ln, fn in seen[attr])
            findings.append(
                (seen[attr][0][0], attr,
                 "borrowed from the model and on no register row (%s)" % where))
    for attr in sorted(set(BORROWED) - set(seen)):
        findings.append((0, attr, "on the register and borrowed nowhere: %s"
                         % BORROWED[attr][1]))
    borrows = {a: BORROWED[a] for a in seen if a in BORROWED}
    return borrows, findings


def borrowed_shape(path=None):
    """The `shape` borrows alone, as (name, why) pairs, for the footer.

    Sorted, because the footer is prose and prose that reorders itself between
    renders is a diff nobody can read.
    """
    borrows, _findings = model_borrows(path)
    return sorted((name, why) for name, (kind, why) in borrows.items()
                  if kind == "shape")


# ─────────────────────────────────────────────────── the typed-number lint
# 🚨  A NUMBER IN PROSE IS A NUMBER WAITING TO ROT, AND THIS DOCUMENT HAS
# ALREADY SHIPPED TWO.  The composition sentence asserted that Module 1's
# fractions "sum to between 0.73 and 0.96" and the power note that solar and a
# radioisotope source "cross near 3.46 AU"; both were correct on the day they
# were written, neither was ever executed, and the first pair had already been
# WRONG at birth elsewhere in this repo -- 0.76 for four years, because
# somebody read the `C` row and generalised it to the complex.  The document
# whose whole claim is that nothing in it is typed was rendering both to a
# reader.
#
# The remedy this repo prescribes for a number nothing checks is a checker or
# a deletion, never a correction.  Both of those became derivations; this is
# what stops the third one arriving.  It reads the renderer's own source and
# fails on any digit reaching PROSE -- `para`, `note` and a heading -- that is
# not on the register below.
#
# ⚠️  PROSE, NOT ARITHMETIC.  A `deriv` row exists to show `365.25 * 24 *
# 3600`, and an `eq` block exists to show the equation's own constants; a
# lint that flagged those would be asking the page to stop being a
# derivation.  The distinction is what the number is DOING: a substitution
# displays a constant the reader is meant to check, a sentence asserts one
# they are meant to believe.
PROSE_CALLS = ("para", "note")

# A digit that survives in prose, and why it is allowed to.  ⚠️  ADD A ROW
# WHEN YOU HAVE DECIDED TO KEEP THE NUMBER, never to quiet a red line.  Each
# row is a claim that the value cannot go stale -- because it is definitional,
# because it names something outside this model, or because it is symbolic.
TYPED_OK = {
    "1": "symbolic or a name: 1 AU, 1/r2, (R - 1), Module 1",
    "2": "symbolic or a name: the exponent in 1/r2, Stage 2",
    "1.0": "breakeven, which is what the ratio MEANS rather than a measurement",
    "1.5": "DOE's Pu-238 production goal, kg/yr: a fact about the world, not this model",
    "1.21": "calc 1.21.0, naming the release that shipped the hard ceiling",
    "2026": "the 2026-09 campaign, naming a measurement rather than making one",
}


def prose_numbers(path=None):
    """Every digit-bearing token the renderer writes into a SENTENCE.

    Walks the source rather than the page, because the page cannot tell a
    number that was derived from one that was typed -- they render
    identically, which is the whole difficulty.  A format string reaching
    `para` counts; its `%s` holes do not, because those are the derived half.
    """
    import ast
    if path is None:
        path = os.path.join(CAMP, "worked_calculation_doc.py")
    with open(path, encoding="utf-8") as handle:
        tree = ast.parse(handle.read())
    token = re.compile(r"(?<![\w.#-])\d[\d,]*(?:\.\d+)?(?![\w])")
    found, used = [], set()
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id in PROSE_CALLS):
            continue
        for inner in ast.walk(node):
            if not (isinstance(inner, ast.Constant)
                    and isinstance(inner.value, str)):
                continue
            for match in token.finditer(inner.value):
                word = match.group(0)
                if word in TYPED_OK:
                    used.add(word)
                    continue
                context = inner.value[max(0, match.start() - 60):
                                      match.end() + 60]
                found.append((inner.lineno, word,
                              " ".join(context.split())))
    # 🚨  AND A REGISTER ROW NOTHING MATCHES IS A ROW NOBODY READ.  The
    # register is a list of numbers the document has AGREED to keep typed, so
    # an entry with nothing behind it is a permission still being granted for
    # a sentence that has since been rewritten -- which is how an allowlist
    # quietly stops being a decision and starts being a way past the check.
    for word in sorted(set(TYPED_OK) - used):
        found.append((0, word, "on the register and in no sentence: %s"
                      % TYPED_OK[word]))
    return found


def audit_verdict(incomplete, typed):
    """The one-line verdict, naming which of the two complaints was raised."""
    if incomplete and typed:
        return "*** THE PAGE IS INCOMPLETE AND ASSERTS A TYPED NUMBER ***"
    if incomplete:
        return "*** THE PAGE IS INCOMPLETE ***"
    return "*** THE PAGE ASSERTS A NUMBER NOTHING DERIVES ***"


def report_audit(row, html_text, quiet=False):
    """Run the audit against the rendered page and print what it finds.

    `quiet` returns the counts and prints nothing, which is what `--sweep`
    needs: one line per mission rather than eight, with the detail a run away
    for any mission that reports a finding.

    Returns `(incomplete, typed)`, kept apart because they are different
    complaints and one message cannot carry both: a missing column or rate
    means the page does not SHOW something, and a typed number means it shows
    something it should not have been able to assert.  Folding them into one
    total made a prose finding print "THE PAGE IS INCOMPLETE" about a page
    that is complete.
    """
    say = (lambda *a: None) if quiet else print
    text = rendered_text(html_text)
    numbers = page_numbers(text)
    cols = audit_columns(row, text, numbers, skip=not_shown(row))
    rates = audit_rates(text, numbers)
    say("  page      %d numbers, %d distinct"
          % (len(numbers), len(set(n for n, _ in numbers))))
    say("  columns   %d of %d non-zero shown, %d zero or blank, %d not "
          "expected" % (len(cols["shown"]),
                        len(cols["shown"]) + len(cols["missing"]),
                        len(cols["zeros"]), len(cols["exempt"])))
    tally = {}
    for _column, how in cols["shown"] + [(t, h) for t, _f, _v, h
                                         in rates["shown"]]:
        tally[how] = tally.get(how, 0) + 1
    say("  matched   %s"
          % ", ".join("%s %d" % (how, n)
                      for how, n in sorted(tally.items(), key=lambda kv:
                                           -kv[1])))
    for column, value in cols["missing"]:
        say("     ! column not on the page  %-34s %r" % (column, value))
    say("  rates     %d of %d reference constants shown"
          % (len(rates["shown"]), len(rates["shown"]) + len(rates["missing"])))
    for table, field, value in rates["missing"]:
        say("     ! rate not on the page    %-34s %r  (%s)"
              % (field, value, table))
    hits, moved = discrimination(row, text, numbers)
    say("  matcher   %d of %d values still matched after moving every one "
          "by %.1f%%" % (hits, moved, (PERTURBATION - 1.0) * 100.0))
    typed = prose_numbers()
    say("  prose     %d typed number(s) in a sentence, %d on the register"
          % (len(typed), len(TYPED_OK)))
    for line, word, context in typed:
        where = ("line %d" % line) if line else "on the register, unused"
        say("     ! number typed in prose    %-10s %s: %s"
              % (word, where, context[:90]))
    return len(cols["missing"]) + len(rates["missing"]), len(typed)


# ---------------------------------------------------------------- the sweep
# The axes a document's PROSE branches on, plus the two that decide which
# cascade runs at all.  This is the coverage question, and it is not the same
# question as either audit: those ask whether ONE page is right and whole, this
# asks how much of the space of pages has ever been rendered.
SWEEP_AXES = ("dest", "beneficiated", "searched", "aero", "isru", "power",
              "apsis", "electric", "plant", "capture", "market", "terms")
# 🚨  AN AXIS IS A BRANCH THE PAGE TAKES, NOT A FACT ABOUT THE
# MISSION.  `plant` and `capture` were added when the renderer's own line
# coverage showed 28 lines no swept mission had ever rendered: the zero-plant
# section, which only a raw mission carrying no ice reaches, and the propulsive
# Earth or LEO return, which every aerocaptured mission skips.  Both were
# invisible to a cover built from `aero` and `beneficiated` alone, because
# those were satisfied by OTHER missions -- a raw ISRU mission covers "raw",
# and an aerocaptured LEO mission covers "leo".
#
# 🚨  AND `market` IS WHY THE SAME SWEEP COVERED DIFFERENT LINES
# TWICE RUNNING.  The sale section branches on the market MODEL, on whether a
# ceiling bound the load, and on whether the surplus past it sold -- none of
# which is an architecture, so two covers that both satisfied every
# architectural axis exercised different halves of it, and the second reported
# MORE uncovered lines than the first.  A coverage report that moves when
# nothing moved is a coverage report nobody can act on.


def sweep_signature(row):
    """A row's coverage signature: its shape, its destination and its size.

    Built on `row_shape` rather than beside it, so the axes a sweep covers are
    the axes the renderer branches on, by construction rather than by memory.

    🚨  THIS IS THE AUTHORITY AND `scan_shapes` IS AN
    OPTIMISATION.  The scan reads the same eight axes off raw CSV columns
    because parsing whole rows to sort them is what made the first sweep
    unaffordable, and two readings of one definition is exactly how a
    definition drifts.  So the sweep checks: every mission it derives has its
    scanned signature compared against this one, on the parsed row, and a
    disagreement is a failure rather than a curiosity.
    """
    sig = dict(row_shape(row))
    sig["dest"] = row_destination(row)
    sig["searched"] = float(row.get("programme_missions") or 1) > 1
    sig["plant"] = float(row.get("power_system_kg") or 0.0) > 0.0
    sig["capture"] = "%s/%s" % (sig["dest"], "aero" if sig["aero"] else "prop")
    # 🚨  THE OPTIONAL TERMS ARE BRANCHES, AND `terms_in_force`
    # IS THEIR LIST.  Insurance has a paragraph, a cost line and a rate of its
    # own; so do reliability, the learning curve and the cost of capital.  None
    # of them is an architecture, so a cover built from architectures alone
    # never asked for a page that charges any of them -- and every cell on disk
    # has all four switched off, which is why those sections had never rendered
    # at all.  With this axis a `--source` cell that charges one is picked.
    sig["terms"] = term_state(row)
    sig["market"] = market_state(
        str(row.get("market_model")
            or ("elasticity" if "saturation_multiplier" in row
                else "capacity_cap")),
        float(row.get("market_clearing_fraction") or 1.0),
        float(row.get("surplus_payload_kg") or 0.0),
        float(row.get("unsold_payload_kg") or 0.0))
    return tuple((k, sig[k]) for k in SWEEP_AXES)


def term_state(row):
    """Which optional cost terms a row carries, as the page branches on them.

    The same four `terms_in_force` infers, read the same way: each has a
    diagnostic column that sits at its inert value when the term is off.
    """
    def num(name, default):
        """One column as a float, with a default for absent or blank."""
        value = row.get(name)
        try:
            return float(value)
        except (TypeError, ValueError):
            return default

    return "%s%s%s%s" % (
        "i" if num("launch_insurance_cost_usd", 0.0) > 0.0 else "-",
        "r" if num("p_success", 1.0) < 1.0 else "-",
        "l" if num("learning_curve_factor", 1.0) != 1.0 else "-",
        "w" if num("wacc_multiplier_upfront", 1.0) != 1.0 else "-")


def market_state(mode, clearing, surplus_kg, unsold_kg):
    """How the load SOLD, as the sale section branches on it.

    Three questions, and the page reads differently for each answer: which
    market model priced it, whether a ceiling bound the load at all, and
    whether what was past the ceiling sold at a discount or was abandoned.
    The milligram floor is the one `verify.py` check 7 takes, because both mass
    columns are formed by subtraction and a hold the ceilings did not shrink
    leaves a ULP rather than a zero.
    """
    tail = ("surplus" if surplus_kg > 1e-6 else
            "unsold" if unsold_kg > 1e-6 else "whole")
    return "%s/%s/%s" % (mode, "bound" if clearing < 1.0 else "clear", tail)


def _sig_from_cells(cells, idx):
    """The signature of one CSV row, from raw cells by column index.

    ⚠️  THE REFERENCE IMPLEMENTATION, kept because `scan_shapes`
    was rewritten to read the same answer out of pandas and the two were
    compared on a real archive before the faster one was trusted.  A rewrite
    proved against nothing is a rewrite whose bugs look like data.  These are
    the same fields `row_shape` reads, taken as text.
    """
    def num(name, default=0.0):
        """One cell as a float, or `default` when it is blank or absent."""
        try:
            return float(cells[idx[name]]) if name in idx else default
        except (ValueError, IndexError):
            return default

    def flag(name):
        """One cell as a bool, the way a CSV spells one."""
        return str(cells[idx[name]]).strip().lower() in ("true", "1")

    return (("dest", cells[idx["delivery_destination"]]),
            ("beneficiated", flag("beneficiation")),
            ("searched", num("programme_missions", 1.0) > 1.0),
            ("aero", flag("aerocapture_return")),
            ("isru", flag("isru_return")),
            ("power", cells[idx["power_source"]]),
            ("apsis", cells[idx["rendezvous_apsis"]]),
            ("electric", (num("ep_thrust_yr") > 0.0 if "ep_thrust_yr" in idx
                          else num("dv_penalty_factor", 1.0) > 1.0)),
            ("plant", num("power_system_kg", 0.0) > 0.0),
            ("terms", "%s%s%s%s" % (
                "i" if num("launch_insurance_cost_usd", 0.0) > 0.0 else "-",
                "r" if num("p_success", 1.0) < 1.0 else "-",
                "l" if num("learning_curve_factor", 1.0) != 1.0 else "-",
                "w" if num("wacc_multiplier_upfront", 1.0) != 1.0 else "-")),
            ("market", market_state(
                cells[idx["market_model"]] if "market_model" in idx
                else "elasticity" if "saturation_multiplier" in idx
                else "capacity_cap",
                num("market_clearing_fraction", 1.0),
                num("surplus_payload_kg", 0.0),
                num("unsold_payload_kg", 0.0))),
            ("capture", "%s/%s" % (cells[idx["delivery_destination"]],
                                   "aero" if flag("aerocapture_return")
                                   else "prop")))


def scan_shapes(path, chunk_rows=250_000):
    """The cheapest mission of each distinct architecture in one Stage 4 output.

    🚨  PARSED BY pandas, NOT BY `csv.reader`.  The first version
    of this read every field of every row in Python to look at eight of them,
    and a five-source sweep was still scanning after forty minutes -- which
    makes a ritual of the command that exists to replace one.  This reads only
    the columns the axes need, in chunks, and reduces each chunk with a
    groupby: the architectures are what survive, so memory is the number of
    ARCHITECTURES rather than the number of rows either way.

    ⚠️  THE VALUES MUST BE THE ONES `_sig_from_cells` PRODUCES, not
    merely equivalent ones: a signature is a dict key, and `"True"` and `True`
    are different keys.  The two implementations were compared on a real
    archive before this one replaced the other.

    Returns `({signature: (objective, designation)}, any_beneficiated, rows)`.
    The second is the file's own answer to a question a declining row cannot
    settle about itself (see `run_setting`); the third is the evaluable
    population, counted here because the pass is already reading every row and
    the page quotes it.
    """
    need = ("designation", "total_cost_usd", "gross_value_usd",
            "delivery_destination", "beneficiation", "power_source",
            "rendezvous_apsis")
    optional = ("aerocapture_return", "isru_return", "dv_penalty_factor",
                "programme_missions", "ep_thrust_yr")
    head = pd.read_csv(path, nrows=0)
    for column in need:
        if column not in head.columns:
            # Not a skip.  A file without these is not a Stage 4 output, and a
            # sweep that quietly scanned nothing would print the same clean
            # line as one that scanned everything.
            sys.exit("%s has no %r column; it is not a Stage 4 catalog"
                     % (os.path.basename(path), column))
    optional = optional + ("power_system_kg", "market_model",
                           "saturation_multiplier",
                           "market_clearing_fraction", "surplus_payload_kg",
                           "unsold_payload_kg", "launch_insurance_cost_usd",
                           "p_success", "learning_curve_factor",
                           "wacc_multiplier_upfront")
    usecols = list(need) + [c for c in optional if c in head.columns]

    def truthy(frame, column):
        """One column as the bools a CSV spells, absent reading as False."""
        if column not in frame.columns:
            return pd.Series(False, index=frame.index)
        return frame[column].astype(str).str.strip().str.lower().isin(
            ("true", "1"))

    def number(frame, column, default):
        """One column as floats, with `default` for absent, blank or unparseable."""
        if column not in frame.columns:
            return pd.Series(default, index=frame.index, dtype=float)
        return pd.to_numeric(frame[column], errors="coerce").fillna(default)

    best, any_benef, rows = {}, False, 0
    reader = pd.read_csv(path, usecols=usecols, chunksize=chunk_rows,
                         low_memory=False, dtype={"designation": str})
    for chunk in reader:
        rows += len(chunk)
        value = number(chunk, "gross_value_usd", 0.0)
        cost = number(chunk, "total_cost_usd", 0.0)
        keep = value > 0.0
        if not keep.any():
            continue
        chunk = chunk[keep]
        benef = truthy(chunk, "beneficiation")
        any_benef = any_benef or bool(benef.any())
        axes = pd.DataFrame({
            "dest": chunk["delivery_destination"].astype(str),
        "plant": number(chunk, "power_system_kg", 0.0) > 0.0,
            "beneficiated": benef,
            "searched": number(chunk, "programme_missions", 1.0) > 1.0,
            "aero": truthy(chunk, "aerocapture_return"),
            "isru": truthy(chunk, "isru_return"),
            "power": chunk["power_source"].astype(str),
            "apsis": chunk["rendezvous_apsis"].astype(str),
            "electric": (number(chunk, "ep_thrust_yr", 0.0) > 0.0
                         if "ep_thrust_yr" in chunk.columns
                         else number(chunk, "dv_penalty_factor", 1.0) > 1.0),
        }, index=chunk.index)
        axes["capture"] = (axes["dest"] + "/"
                           + axes["aero"].map({True: "aero", False: "prop"}))
        mode = (chunk["market_model"].astype(str) if "market_model"
                in chunk.columns else pd.Series(
                    "elasticity" if "saturation_multiplier" in chunk.columns
                    else "capacity_cap", index=chunk.index))
        clearing = number(chunk, "market_clearing_fraction", 1.0)
        surplus = number(chunk, "surplus_payload_kg", 0.0)
        unsold = number(chunk, "unsold_payload_kg", 0.0)
        axes["market"] = [market_state(m, c, s_kg, u_kg) for m, c, s_kg, u_kg
                          in zip(mode, clearing, surplus, unsold)]
        flags = zip(number(chunk, "launch_insurance_cost_usd", 0.0) > 0.0,
                    number(chunk, "p_success", 1.0) < 1.0,
                    number(chunk, "learning_curve_factor", 1.0) != 1.0,
                    number(chunk, "wacc_multiplier_upfront", 1.0) != 1.0)
        axes["terms"] = ["".join(c if on else "-" for c, on
                                 in zip("irlw", row_flags))
                         for row_flags in flags]
        axes["_obj"] = (cost[keep] / value[keep])
        axes["_des"] = chunk["designation"].astype(str)
        winners = axes.loc[axes.groupby(list(SWEEP_AXES), dropna=False,
                                        observed=True)["_obj"].idxmin()]
        for _i, row in winners.iterrows():
            sig = tuple((axis, row[axis]) for axis in SWEEP_AXES)
            obj = float(row["_obj"])
            if sig not in best or obj < best[sig][0]:
                best[sig] = (obj, str(row["_des"]))
    return best, any_benef, rows


def rows_for(path, designations, population=None):
    """Full rows for several bodies out of one Stage 4 output, in ONE pass.

    🚨  ONE PASS PER SOURCE, NOT ONE PER MISSION.  `--sweep` picks
    its missions from a scan and then needs each winner's whole row.  Asking
    `archived_winner` for them re-streamed a 350-500 MB archive once per
    mission, and `catalog_row` re-streamed 1.1 GB, which is where the first
    sweep's forty minutes went: the scans themselves are seconds.

    `population` is attached to each row the way `archived_winner` attaches it,
    because the document quotes what its subject was the best OF.
    """
    opener = gzip.open if path.endswith(".gz") else open
    wanted = [(str(d), "%s," % str(d)) for d in dict.fromkeys(designations)]
    hits = []
    with opener(path, "rt", encoding="utf-8", errors="replace") as fh:
        header = fh.readline()
        for line in fh:
            for _d, needle in wanted:
                if needle in line:
                    hits.append(line)
                    break
    frame = read_exact(_lines(header, hits), dtype={"designation": str})
    out = {}
    for des, _needle in wanted:
        hit = frame[frame["designation"] == des]
        if len(hit) != 1:
            sys.exit("expected one row for %s in %s, found %d"
                     % (des, os.path.basename(path), len(hit)))
        row = hit.iloc[0]
        if population is not None:
            row.attrs["population"] = int(population)
            row.attrs["rows"] = int(population)
        row.attrs["source"] = os.path.basename(path)
        row.attrs["path"] = os.path.abspath(path)
        out[des] = row
    return out


def source_label(path):
    """A name for one Stage 4 output that another one cannot collide with.

    🚨  EVERY STAGE 4 CATALOG IS CALLED `profitability_catalog.csv`,
    so a sweep that keyed its sources by basename silently merged the live
    catalog with every `--source` cell: one entry survived, rows were fetched
    from whichever path won, and the architectures the other cells were passed
    in FOR came out of the wrong file.  The directory is what distinguishes
    them, so the label carries it.
    """
    parent = os.path.basename(os.path.dirname(os.path.abspath(path)))
    name = os.path.basename(path)
    if os.path.abspath(path) == os.path.abspath(CATALOG):
        return name
    return "%s/%s" % (parent, name)


def sweep_sources(extra=None):
    """Where architectures can be found, in the order that reaches most.

    The live catalog first, because it is the current release and the page
    people actually get; then the archived cells, ordered so that each new one
    reaches a DESTINATION none before it did, then an ore state or programme
    setting none before it did, and repeats last.  The ledger names all three
    per cell, so the spread is known before anything is opened -- which matters,
    because opening one costs a pass over 350-500 MB.
    """
    sources = []
    # ⚠️  NAMED SOURCES FIRST, because a caller who passes one is
    # asking for exactly it.  This is how a branch that NOTHING on disk reaches
    # gets rendered at all: three of the renderer's sections belong to terms
    # every archived cell has switched off -- insurance, the unbounded and
    # single-mission market models -- so the only way to exercise them is a
    # small cell run with them ON, written somewhere harmless and passed here.
    for path in (extra or []):
        if not os.path.exists(path):
            sys.exit("no Stage 4 output at %s" % path)
        sources.append(("catalog", source_label(path), path, open))
    if os.path.exists(CATALOG):
        sources.append(("catalog", source_label(CATALOG), CATALOG, open))
    rows = ledger_rows() if os.path.exists(LEDGER) else []
    ordered = sorted(rows, key=lambda r: (r.get("destination") or "",
                                          r.get("ore") or "",
                                          r.get("search") or ""))
    # ⚠️  THREE WAVES, BECAUSE A DESTINATION IS NOT THE ONLY
    # AXIS.  Ordering by new destination alone filled every slot a default
    # sweep has with the seven destinations' first cells, which are all
    # search-off -- so `searched` never appeared on disk and the sweep reported
    # a covered space it had not looked at.  A new ore state or programme
    # setting is worth a slot too, and anything left over is a repeat.
    seen_dest, seen_mode = set(), set()
    waves = []
    for r in ordered:
        archive = os.path.join(CAMP, "cells", "%s.csv.gz" % r["cell"])
        if not os.path.exists(archive):
            continue
        dest = r.get("destination") or ""
        mode = (r.get("ore") or "", r.get("search") or "")
        if dest not in seen_dest:
            wave, seen_dest = 0, seen_dest | {dest}
        elif mode not in seen_mode:
            wave = 1
        else:
            wave = 2
        seen_mode.add(mode)
        waves.append((wave, r["cell"], archive))
    for _wave, cell, archive in sorted(waves, key=lambda w: w[0]):
        sources.append(("cell", cell, archive, gzip.open))
    return sources


def sweep_candidates(max_sources, extra=None):
    """Every architecture the scanned sources hold, with its best mission.

    Returns the architectures, and per source what the scan learned about the
    file: its path, its evaluable population, and whether it is the output of a
    beneficiated run -- the one thing a declining row cannot say about itself.
    See `run_setting`.
    """
    found, about = {}, {}
    # 🚨  THE CAP IS ON WHAT WAS DISCOVERED, NEVER ON WHAT WAS
    # ASKED FOR.  `sweep_sources` puts named sources first and says, in as many
    # words, that "a caller who passes one is asking for exactly it" -- and a
    # plain `[:max_sources]` over the whole list then threw them away again.
    # With `--max-sources 1` and four `--source` arguments, three were silently
    # dropped and the sweep reported a clean cover of a space it had never
    # opened, which is the one failure mode a coverage tool has that matters.
    #
    # ✅  AND IT MAKES `--max-sources 0` MEAN SOMETHING USEFUL: sweep
    # the named sources and nothing else, which skips the pass over the 1.1 GB
    # live catalog and every 350-500 MB archive.  That is what turns the
    # optional-term sweep from a half-hour job into a cheap one.
    named = len(extra or [])
    sources = sweep_sources(extra)
    sources = sources[:named] + sources[named:named + max(0, max_sources)]
    for kind, name, path, _opener in sources:
        print("  scanning  %s" % name)
        shapes, any_benef, rows = scan_shapes(path)
        about[path] = {"path": path, "beneficiated": any_benef, "rows": rows,
                       "kind": kind, "label": name}
        for sig, (obj, des) in shapes.items():
            if sig not in found or obj < found[sig][0]:
                found[sig] = (obj, kind, path, des)
    return found, about


def cover(found, max_shapes):
    """The smallest set of missions that shows every axis value at least once.

    Greedy set cover over (axis, value) pairs, cheapest mission breaking ties,
    which keeps each entry the best mission of its kind rather than an
    arbitrary one.

    🚨  IT IS A COVER, NOT A SAMPLE.  Deriving every architecture on disk
    would be hundreds of documents; deriving one per axis VALUE is what answers
    "has this cascade ever run on an RTG mission at all", which is the question
    a hand-picked ritual of four shapes could not answer and never claimed to.
    """
    want = {}
    for sig in found:
        for axis, value in sig:
            want.setdefault(axis, set()).add(value)
    todo = {(axis, value) for axis, values in want.items() for value in values}
    chosen = []
    while todo and len(chosen) < max_shapes:
        def gain(item):
            """Sort key: most uncovered pairs first, cheapest mission on a tie."""
            return (-len([p for p in item[0] if p in todo]), item[1][0])
        sig, (obj, kind, name, des) = min(found.items(), key=gain)
        new = [p for p in sig if p in todo]
        if not new:
            break
        chosen.append((sig, obj, kind, name, des))
        todo -= set(new)
        del found[sig]
    return chosen, todo, want


def describe_signature(sig):
    """One line naming the architecture a swept mission flies."""
    d = dict(sig)
    return " | ".join([
        str(d["dest"]),
        "beneficiated" if d["beneficiated"] else "raw",
        "searched" if d["searched"] else "N = 1",
        "aerocapture" if d["aero"] else "propulsive",
        "ISRU" if d["isru"] else "propellant bought",
        "plant" if d["plant"] else "no plant",
        str(d["market"]),
        "terms " + str(d["terms"]),
        str(d["power"]),
        str(d["apsis"]),
        "electric" if d["electric"] else "chemical"])


def ore_of(path):
    """The ore state the campaign recorded for one archived cell, or None.

    Takes the archive PATH, because a sweep keys its sources by path: every
    Stage 4 catalog shares one basename and only the path tells two apart.

    The ledger is the only surviving statement of a run's `use_beneficiation`
    for an archived row that declined to concentrate; see `run_setting`.
    """
    cell = os.path.basename(path)
    for suffix in (".csv.gz", ".csv"):
        if cell.endswith(suffix):
            cell = cell[:-len(suffix)]
    led = next((r for r in ledger_rows() if r["cell"] == cell), None)
    if not led or not led.get("ore"):
        return None
    return led["ore"].strip().lower().startswith("benef")


def renderer_lines():
    """Every line of the renderer that COULD execute, from its own code objects.

    Read out of the compiled module rather than by parsing it, so a line that
    carries no code -- a blank, a comment, the continuation of an expression --
    is never counted as unrendered.  Every function and comprehension is a code
    object of its own, and they are walked recursively.

    ⚠️  THE MODULE'S OWN LINES ARE NOT IN IT, and leaving them in
    made every `def` and every module constant read as never rendered: they run
    at IMPORT, which is before any tracer is installed, so they would be 185
    findings that are nothing but the shape of the measurement.  The question
    is which lines of the renderer's FUNCTIONS have ever run.
    """
    import dis
    import io
    import worked_calculation_doc as doc
    top = compile(io.open(doc.__file__, encoding="utf-8").read(),
                  doc.__file__, "exec")
    # 🚨  A MODULE-LEVEL COMPREHENSION IS NOT A BRANCH.  It has a
    # code object of its own and it runs at import, so it can never be traced
    # and would sit in the report forever as one line nobody can cover.  A
    # comprehension INSIDE a function is wanted, and it arrives through its
    # parent, so the filter is only on what the module itself holds.
    inner = ("<genexpr>", "<listcomp>", "<dictcomp>", "<setcomp>")
    seen, todo = set(), [c for c in top.co_consts
                         if hasattr(c, "co_code") and c.co_name not in inner]
    while todo:
        code = todo.pop()
        for _offset, line in dis.findlinestarts(code):
            if line:
                seen.add(line)
        todo += [c for c in code.co_consts if hasattr(c, "co_code")]
    return seen


def render_traced(out, hit):
    """Render one document, recording which renderer lines ran.

    🚨  THE PAGE IS CODE, AND ITS BRANCHES ARE THE PROSE.  A
    section whose early return no mission has ever taken is a paragraph nobody
    has read in the shape it was written for -- the `leo` chain branch sat
    wrong for as long as it sat unrendered.  `settrace` costs a factor of ten
    on a render measured in milliseconds, which is nothing beside the pass over
    the archive that fetched the row.
    """
    import sys as _sys
    import worked_calculation_doc as doc
    path = doc.__file__

    def tracer(frame, event, _arg):
        """Record every line executed in the renderer, and keep tracing.

        A `call` counts as well as a `line`: since Python 3.11 a function's
        `def` line carries its RESUME instruction, so it is an executable line
        that no line event ever reports, and counting only lines reported every
        function in the file as one line short of rendered.
        """
        if frame.f_code.co_filename == path and event in ("call", "line"):
            hit.add(frame.f_lineno)
        return tracer

    _sys.settrace(tracer)
    try:
        return doc.document(out)
    finally:
        _sys.settrace(None)


def report_coverage(hit):
    """Name the renderer's branches that no swept mission rendered.

    ⚠️  GROUPED BY FUNCTION, because a bare list of line numbers
    is a number nobody acts on.  What is actionable is "this section has a
    branch nothing on disk takes", and the answer is either a mission that
    would take it or a branch that should not be there.
    """
    import ast
    import io
    import worked_calculation_doc as doc
    source = io.open(doc.__file__, encoding="utf-8").read()
    tree = ast.parse(source)
    owner, lines = {}, source.split("\n")
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for n in range(node.lineno, (node.end_lineno or node.lineno) + 1):
                owner[n] = node.name
    executable = renderer_lines()
    missed = sorted(executable - hit)
    by_fn = {}
    for line in missed:
        by_fn.setdefault(owner.get(line, "<module>"), []).append(line)
    print("\n  RENDERER COVERAGE")
    print("    %d of %d executable lines rendered by the missions above, "
          "%d never" % (len(executable & hit), len(executable), len(missed)))
    for fn, got in sorted(by_fn.items(), key=lambda kv: -len(kv[1])):
        first = got[0]
        text = lines[first - 1].strip() if first <= len(lines) else ""
        print("    %-22s %3d line(s), first at %d: %s"
              % (fn, len(got), first, text[:66]))
    return missed


def sweep(args):
    """Derive one mission per architecture on disk, and report the coverage.

    🚨  THIS WAS A HAND-RUN RITUAL, WHICH IS TO SAY A CHECK THAT DID NOT
    EXIST.  Every release of this document has been "VERIFIED on four mission
    shapes", picked by whoever wrote the release note, rebuilt from the
    previous note each time and thrown away after -- the habit `verify.py`'s
    own header is a list of the cost of, and the one `--audit` closed for the
    completeness question one release ago.  The shapes are FOUND now: every
    architecture on disk, the cheapest mission flying each, and a cover of the
    axis values between them.

    ⚠️  A SHAPE NOTHING ON DISK FLIES IS REPORTED, NOT PASSED OVER.  The
    interesting answer is usually the empty one -- a branch the renderer
    carries that no run has ever exercised is the "unreachable branch is not a
    verified branch" case exactly -- and a sweep that reported only what it
    derived would look identical whether the space was covered or nearly bare.
    """
    found, about = sweep_candidates(args.max_sources, args.source)
    if not found:
        sys.exit("nothing to sweep: no Stage 4 catalog and no archived cell.")
    chosen, uncovered, want = cover(dict(found), args.max_shapes)
    print("  found     %d architecture(s) across %d axes"
          % (len(found), len(want)))
    print("  covering  %d mission(s)\n" % len(chosen))

    bodies = catalog_bodies([des for _s, _o, _k, _n, des in chosen])
    # One pass per SOURCE for the chosen rows; see `rows_for`.
    per_source = {}
    for _sig, _obj, _kind, path, des in chosen:
        per_source.setdefault(path, []).append(des)
    rows = {}
    for path, wanted in per_source.items():
        meta = about[path]
        rows[path] = rows_for(meta["path"], wanted, population=meta["rows"])

    failures, audited, refused, hit = 0, 0, 0, set()
    # Axis values a mission actually DERIVED.  A refusal covers nothing: it is
    # the cover's claim that fails, not only the mission, and a coverage table
    # that counted refused missions reported values whose page never rendered.
    derived_values = set()
    for sig, obj, kind, path, des in chosen:
        label = "%s  %s" % (about[path]["label"], des)
        try:
            told = ore_of(path) if kind == "cell" else None
            out = build(rows[path][des], label, body=bodies[des],
                        run_beneficiated=(told if told is not None
                                          else about[path]["beneficiated"]))
        except SystemExit as exc:
            # ⚠️  A REFUSAL IS A RESULT.  `context` declines the shapes this
            # cascade does not cover, by name, and finding out which those are
            # is half of what a sweep is for -- so it is counted and reported
            # rather than ending the run.
            print("  %-52s REFUSED" % label)
            # ⚠️  THE WHOLE MESSAGE.  A refusal names the guard
            # that fired and, where the cause is a dial this process reads from
            # the live config rather than from the row, the flag that would
            # settle it -- and printing only the first line threw exactly that
            # away, on the rows where it is the difference between a defect and
            # a release boundary.
            for line in str(exc).splitlines():
                print("      %s" % line.strip())
            refused += 1
            continue
        derived_values |= set(sig)
        c = out["check"]
        # Rendered even without `--audit`, because the coverage question is
        # about the PAGE and a mission that is only derived renders nothing.
        html = render_traced(out, hit)
        # The scan said this row was one architecture; `row_shape` says what it
        # is.  See `sweep_signature`: the scan is a fast path, not a second
        # definition, and this is what keeps it honest.
        seen = sweep_signature(rows[path][des])
        if seen != sig:
            print("  %-52s *** SCAN AND ROW DISAGREE ***" % label)
            print("      scanned %s" % describe_signature(sig))
            print("      row     %s" % describe_signature(seen))
            failures += 1
        note = ""
        if args.audit:
            incomplete, typed = report_audit(rows[path][des], html, quiet=True)
            audited += 1
            note = ("  audit clean" if not (incomplete or typed)
                    else "  *** audit: %d incomplete, %d typed ***"
                    % (incomplete, typed))
            if incomplete or typed:
                failures += 1
        if c["bad"]:
            failures += 1
        print("  %-52s %8.3fx  %d quantities, %d DIFFER%s"
              % (label, obj, c["n"], len(c["bad"]), note))
        print("      %s" % describe_signature(sig))
        for nm, ours, theirs, rel in c["bad"]:
            print("      ! %-28s derived %r  row %r  rel %.3e"
                  % (nm, ours, theirs, rel))
        # ⚠️  A SWEEP IS WHERE THIS BITES, because one
        # `--max-mining-fraction` covers every source and archived cells and
        # current ones want different ones.  Named per mission, not once.
        if c["bad"]:
            note = mining_cap_note(out["C"], out["B"])
            if note:
                for line in note.strip("\n").splitlines():
                    print("      %s" % line.strip())

    report_coverage(hit)
    print("\n  COVERAGE, over what is on disk")
    never = {(a, v) for a, values in want.items() for v in values
             if (a, v) not in derived_values}
    for axis in SWEEP_AXES:
        values = sorted(str(v) for v in want.get(axis, ()))
        missing = sorted(str(v) for a, v in never if a == axis)
        print("    %-13s %-56s%s"
              % (axis, ", ".join(values) or "-",
                 "NOT DERIVED: " + ", ".join(missing) if missing else ""))
    print("\n  %d derived, %d audited, %d refused, %d failure(s)"
          % (len(chosen) - refused, audited, refused, failures))
    if never:
        print("  %d axis value(s) on disk went underived; raise --max-shapes, "
              "or read\n  the refusals above, which say what would derive them"
              % len(never))
    return 1 if (failures or refused or never) else 0


def main():
    """Derive the best case of a run, check it, and write the document."""
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    # ⚠️  `default=None` RATHER THAN THE PATH, so that "the user passed
    # --catalog" is a different state from "the user passed nothing".  With the
    # path as the default they are indistinguishable, and the auto-select below
    # then overrode an EXPLICIT --catalog whenever its value happened to equal
    # the default -- which is exactly the path anyone would type.  Found by a
    # sweep whose live-catalog job silently documented an archived cell.
    ap.add_argument("--catalog", default=None,
                    help="a Stage 4 output catalog (default: the last run's)")
    ap.add_argument("--cell",
                    help="a campaign cell archive instead of a live catalog")
    ap.add_argument("--designation",
                    help="document this body instead of the run's best case")
    ap.add_argument("--pdf", action="store_true", help="also render the PDF")
    ap.add_argument("--verify", action="store_true",
                    help="derive and check only; write nothing")
    ap.add_argument("--audit", action="store_true",
                    help="also audit the rendered page for completeness")
    ap.add_argument("--out", default=os.path.join(CAMP, "worked_calculation"),
                    help="output path without an extension")
    ap.add_argument("--sweep", action="store_true",
                    help="derive one mission per architecture on disk and "
                         "report the coverage; writes nothing")
    ap.add_argument("--max-sources", type=int, default=4, metavar="N",
                    dest="max_sources",
                    help="Stage 4 outputs to scan for architectures "
                         "(default: 4); each costs a streaming pass")
    ap.add_argument("--max-shapes", type=int, default=10, metavar="N",
                    dest="max_shapes",
                    help="missions to derive in a sweep (default: 10)")
    ap.add_argument("--max-mining-fraction", type=float, default=None,
                    metavar="F", dest="max_mining_fraction",
                    help="the depletion cap the RUN used, when it is not the "
                         "live default: calc moved it from 0.05 to 1.0 in "
                         "1.23.0, and a row written before that hauls less "
                         "than this derivation would")
    ap.add_argument("--source", action="append", metavar="CSV",
                    help="another Stage 4 output for --sweep to scan, ahead of "
                         "the live catalog; repeatable. A cell run with a term "
                         "no archived cell carries is how a sweep reaches the "
                         "page's branches for it")
    args = ap.parse_args()

    # ⚠️  A DIAL SET HERE IS SET FOR THE WHOLE PROCESS, which is
    # right for one document and right for a sweep of cells from one campaign,
    # and wrong for a sweep that mixes releases -- which is why the refusal
    # NAMES it rather than this guessing per row.
    if args.max_mining_fraction is not None:
        import master
        master.CALC_CONFIG.max_mining_fraction = args.max_mining_fraction

    # A sweep answers a different question from a document and shares only the
    # derivation, so it is dispatched before any of the source-picking below:
    # there is no single subject to pick.
    if args.sweep:
        return sweep(args)

    # Where the row comes from, and nothing else, is what `--cell` changes.
    # With neither flag, every source on disk is compared and the single best
    # mission wins; see `candidate_sources`.
    if not args.cell and args.catalog is None and not args.designation:
        args.catalog = CATALOG
        found = candidate_sources(args.catalog)
        if not found:
            sys.exit("nothing to document: no Stage 4 catalog at %s and no "
                     "completed campaign cell with an archive.\nRun Stage 4, "
                     "or pass --catalog." % args.catalog)
        # 🚨  RANK WITHIN ONE RELEASE, NOT ACROSS THEM.  Naming the release
        # on both lines was the previous fix and it was half of one: the
        # ordering still put a calc 1.21.2 cell and a 1.22.0 catalog in one
        # sort, and 4.5298x at the newer stamp came out "better" than 6.6622x
        # at the older, which is a cheaper MODEL rather than a better mission.
        # A reader who saw "best case" had no way to know the comparison was
        # between two models.  The newest release present wins the tie by
        # construction now, and every older one is named and set aside, which
        # is this repo's standing rule about wall clocks applied to objectives:
        # a figure is only ever true of the release it names.
        newest = max(found, key=lambda f: _release_key(f[3]))[3]
        aside = [f for f in found if f[3] != newest]
        found = [f for f in found if f[3] == newest]
        best_obj, kind, name, release = found[0]
        for older in sorted({f[3] for f in aside}, key=_release_key,
                            reverse=True):
            best_older = min(f[0] for f in aside if f[3] == older)
            print("  set aside %d result(s) at calc %s (best %.4fx), which is "
                  "a different model" % (sum(1 for f in aside if f[3] == older),
                                         older, best_older))
        if len(found) > 1:
            # ⚠️  NAME THE RELEASE ON BOTH LINES.  The ledger is a
            # single-release artifact by design and the live catalog is
            # whatever ran last, so this ranking routinely puts two different
            # models in one ordering: 4.5298x at calc 1.22.0 came out "best"
            # over 6.6622x at 1.21.2, which is not a better mission so much as
            # a cheaper model.  The comparison is still worth making -- it is
            # how you find the document's subject -- but it has to be legible
            # as what it is.  This repo's standing rule about wall clocks
            # applies unchanged to objectives: a figure is only ever true of
            # the release it names.
            print("  compared  %d finished result(s) at calc %s; best is %s "
                  "at %.4fx" % (len(found), release, name, best_obj))
            runner = found[1]
            print("  runner-up %s at %.4fx (calc %s)"
                  % (runner[2], runner[0], runner[3]))
        elif aside:
            print("  compared  1 result at calc %s; best is %s at %.4fx"
                  % (release, name, best_obj))
        missed = unseen_archives()
        if missed:
            print("  NOT compared: %d archive(s) under a release suffix, which"
                  " this\n                selection cannot pick by design. To"
                  " document one:" % len(missed))
            for path in missed:
                print("                  --catalog %s" % path)
        if kind == "cell":
            args.cell = name
        else:
            args.catalog = name

    if args.catalog is None:
        args.catalog = CATALOG
    if args.cell:
        if args.designation:
            winner = archived_winner(args.cell, args.designation)
        else:
            row = next((r for r in ledger_rows() if r["cell"] == args.cell),
                       None)
            if row is None:
                sys.exit("no completed ledger row for cell %r; pass "
                         "--designation to name the body yourself" % args.cell)
            winner = archived_winner(args.cell, row["winner"])
        label = args.cell
    else:
        # ⚠️  THROUGH `run_winner` EVEN WHEN A BODY IS NAMED.  This
        # re-read the catalog itself and handed `build` a row carrying none of
        # the file's provenance, so the derivation inferred the run's ore
        # setting from the LIVE CONFIG.  See `run_winner`.
        winner = run_winner(args.catalog, args.designation or None)
        label = os.path.basename(args.catalog)

    # ⚠️  THE LEDGER KNOWS WHAT THE ROW CANNOT SAY.  `--cell` names a cell
    # whose ore state the campaign recorded, which is the one place the run's
    # `use_beneficiation` survives for an archived row; see `run_setting`.
    told = None
    if args.cell:
        led = next((r for r in ledger_rows() if r["cell"] == args.cell), None)
        if led and led.get("ore"):
            told = led["ore"].strip().lower().startswith("benef")
    out = build(winner, label, run_beneficiated=told)
    terms = out["terms"]
    obj = float(winner["total_cost_usd"]) / float(winner["gross_value_usd"])
    print("  source    %s" % label)
    print("  best case %s at %.4fx  (calc %s)"
          % (out["designation"], obj, terms["stamp"]))
    print("  charging  %s" % describe_terms(terms))
    print("  market    %s" % terms["market"])
    # ⚠️  A SUBSTITUTED INPUT MUST SAY SO.  The propellant price comes off
    # the row when the Stage 3 table on disk has moved since the run, which is
    # the only reason an archived chemical mission reproduces at all -- and a
    # derivation that silently used a different input from the one the reader
    # can look up would be the quietest kind of wrong.  Silent when the table
    # still agrees, which is every run on an unmoved table.
    if out["C"]["prop_moved"] is not None:
        print("  propellant %s priced off the ROW at %.12g $/kg; the Stage 3 "
              "table on disk now says %.12g, so it has been refetched since "
              "this run"
              % (str(out["C"]["pro"].raw("name")),
                 out["C"]["prop_usd_per_kg"], out["C"]["prop_moved"]))
    c = out["check"]
    print("  derived   %d quantities: %d bit-exact, %d within %g, %d DIFFER"
          % (c["n"], c["exact"], c["close"], c["tol"], len(c["bad"])))
    print("  worst     %.3e relative  (%s)" % (c["worst"], c["worst_name"]))
    if c["skipped"]:
        print("  skipped   %d quantity(s) the row has no column for: %s"
              % (len(c["skipped"]), ", ".join(c["skipped"])))
    for name, ours, theirs, rel in c["bad"]:
        print("     ! %-32s derived %r  row %r  rel %.3e"
              % (name, ours, theirs, rel))
    if c["bad"]:
        print("\n*** THE DERIVATION AND THE MODEL DISAGREE ***")
        # ⚠️  THE FIRST HYPOTHESIS SHOULD BE A CONFIG DIAL, NOT A DEFECT.  Most
        # of what this derivation needs it reads off the row, but a handful of
        # dials are still read from the live config, and a run made with any of
        # them set differently lands here rather than in a wrong document.
        # `terms_in_force` lists them beside the column that catches each.
        print("    Before suspecting the model or this derivation: a dial read")
        print("    from the LIVE config may disagree with the run that made")
        print("    this row.  See the table in `terms_in_force` for which")
        print("    dials those are and which column catches each.")
        # The second suspect, and the one a price-shaped DIFFER points at: the
        # tables.  Named, because the choice between live and frozen is made
        # off a date, and an equal date is read as "could have read the live".
        print("    Or the inputs: priced from %s (Stage 2) and %s (Stage 3)."
              % out["C"].get("inputs_from", ("?", "?")))
        # One of those dials can be RULED IN rather than merely suspected, so
        # it is named outright instead of leaving the reader the whole table.
        note = mining_cap_note(out["C"], out["B"])
        if note:
            print(note.lstrip("\n"))
        return 1
    if args.verify and not args.audit:
        print("  OK  derivation reproduces the row")
        return 0

    # ⚠️  THE AUDIT NEEDS THE PAGE, so it is rendered even under `--verify`.
    # The two questions are different and the second one cannot be asked
    # without the answer to the first: `check` asks whether the numbers are
    # right, `report_audit` asks whether they are all there.
    import worked_calculation_doc
    html = worked_calculation_doc.document(out)
    incomplete, typed = (report_audit(winner, html) if args.audit else (0, 0))
    if args.verify:
        if incomplete or typed:
            print("\n%s" % audit_verdict(incomplete, typed))
            return 1
        print("  OK  derivation reproduces the row")
        return 0
    html_path = args.out + ".html"
    with open(html_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(html)
    print("  wrote     %s  (%d chars)" % (html_path, len(html)))
    if args.pdf and render_pdf(html_path, args.out + ".pdf"):
        print("  wrote     %s" % (args.out + ".pdf"))
    if incomplete or typed:
        print("\n%s" % audit_verdict(incomplete, typed))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
