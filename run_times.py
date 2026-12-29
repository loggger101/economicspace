# -*- coding: utf-8 -*-
"""How long a full run takes: the one place these numbers live.

Every figure is a wall clock that was measured, at the release and on the
catalog it names, and `runtimes/` has the log of the run that took it.  Nothing
in the model reads one.  They moved here from spacemission's `calc.py` in master
v1.108.1, so that a new measurement is not a release of the model.

Standard library only and nothing printed: the launcher menu reads this before
anything is installed, and spaceruns' tests read `timed_cells`.
"""
import json
from typing import Dict, Optional, Tuple

# Wall clock for all thirty-two cells of run12: every destination at both ore
# states and both programme settings, full 1,596,882-row catalog
# (`data-2026-12-03`), six physical cores / 12 workers, calc 1.49.10 at master
# 1.99.9, Stage 4 in Rust with the catalog cache on, measured 2026-12-19/20 in
# one unattended 16-hour run.  The per-cell records are in `runtimes/`, and
# `verify_docs.py` check 9 holds every cell here to them.  The same table is in
# README.md, "What a first run costs", and check 9 holds every cell of that to
# this dict.
#
# 🚨  EVERY user-facing quote of these figures DERIVES from here: the --help text
# and run banner in run_pipeline.py, the MASTER CONFIG READY banner in
# master.py, the sidebar estimate in ui.py and the launcher menu's hours.
# They used to be five hand-copied literals, and they went stale together: the
# superseded 1.16.0 figures ("~7x" beneficiation, "~3x" the programme search)
# were still being PRINTED TO THE USER ON EVERY RUN three releases after the
# measurement that retired them.  A banner is the most-read copy of a number in
# this project and was the least checked.  Re-measure, edit here, and every
# consumer moves with it.
#
# 🚨  CISLUNAR IS NOT THE CHEAPEST DESTINATION TO RUN.  `lunar_surface` is
# cheaper on all four cells (0.73x to 0.88x of cislunar in this campaign), and
# the span away from cislunar on the default cell is 0.73x to 2.27x, so a
# destination factor is a RANGE THAT STRADDLES ONE, not a penalty.  This
# comment said otherwise until 2026-09-15; the claim was a summary nobody
# re-derived and it had spread to six files.  Derive it from this table (see
# `dest_cost_span`) rather than typing it again.
#
# The campaigns this replaced (run10 at calc 1.48.0, Rust before the native
# search; the 2026-09 seven-destination one at calc 1.21.2, Python) are in
# versions.md with their figures; a ratio between two campaigns is a
# cross-release ratio and is not one this table answers.
MEASURED_DEST_CALC = "1.49.10"         # the release the campaign below ran at
MEASURED_DEST_SECONDS: Dict[str, Tuple[int, int, int, int]] = {
    # destination: (raw N=1, raw searched, benef N=1, benef + searched)
    # Ordered cheapest-default-cell first, which is NOT the delivery-cost order.
    "lunar_surface": (   366,    382,  1_385,  1_507),
    "cislunar":      (   418,    445,  1_767,  2_052),
    "earth_surface": (   504,    581,  2_287,  2_710),
    "geo":           (   505,    534,  3_049,  3_118),
    "mars_surface":  (   525,    568,  2_549,  3_241),
    "leo":           (   548,    555,  2_896,  3_287),
    "gto":           (   622,    674,  3_359,  4_144),
    "mars_orbit":    (   624,    674,  4_235,  4_660),
}

# The four cislunar cells, by (use_beneficiation, optimise_programme_scale),
# AT THE CURRENT RELEASE: what a run costs today, which is what every banner
# needs.  Check 9 reads them from the run's log in `runtimes/` rather than
# trusting these four digits.
#
# 🚨  NEVER DERIVE THIS FROM THE CISLUNAR ROW ABOVE, OR THAT ROW FROM THIS.
# The row above belongs to a campaign (every destination at one release),
# these four to whichever release last measured the cislunar cells.  They
# agree at calc 1.49.10 only because one campaign (run12) measured both; the
# next cislunar re-measurement moves these and must leave the campaign alone.
#
# The shape, which is what the two banner ratios print:
#
#     ratio                       calc 1.21.2   calc 1.22.0   calc 1.48.0   calc 1.49.8   calc 1.49.10
#                                                               (Rust)        (native loop) (CSV, cache)
#     beneficiation, searched        3.42x         8.11x          7.92x         3.79x         4.61x
#     programme search, raw          3.05x         1.96x          1.03x         1.10x         1.06x
#     both on, against raw N = 1    10.43x        15.89x          8.19x         4.19x         4.91x
#
# ⚠️  THE COLUMNS ARE DIFFERENT RELEASES MEASURED IN DIFFERENT SESSIONS, so
# the table says what each release cost, not what moved the shape between
# them (versions.md, "Runtime: NOT measured", scores what a cross-session
# ratio is worth).  The programme search costing almost nothing on raw ore
# at 1.48.0 is consistent with the rung bound (calc 1.42.0) and the ladder
# running in Rust, and was not separately measured.
#
# ⚠️  AT 1.49.8 A CELL HAS A FIXED SERIAL COST THAT SHAPES THESE RATIOS: about
# 47 s loading the catalog before the pool starts and about 130 s after the
# last chunk (the parent building, sorting and writing the result frame),
# timed from the run11 logs.  That is about a third of a raw cell and under a
# tenth of a beneficiated one, so the beneficiation ratio fell mostly because
# the per-row work fell, and partly because a fixed cost now sits on both
# sides of it.  calc 1.49.9 (the native CSV writer) and 1.49.10 (the catalog
# cache, on in run12) cut that fixed cost: the raw cell lost 113 s and the
# default cell 169 s against 1.49.8, so the beneficiation ratio ROSE again
# because the raw side shrank more.  The fixed cost was not re-timed.
MEASURED_CELL_CALC = "1.49.10"         # the release these four were measured at
MEASURED_CELL_SECONDS: Dict[Tuple[bool, bool], int] = {
    (False, False):     418,   # ore, one mission
    (False, True):      445,   # ore, searched
    (True,  False):   1_767,   # concentrate, N = 1
    (True,  True):    2_052,   # both <- DEFAULT ON
}
MEASURED_CELL_ROWS = 1_596_882   # catalog the cells above were measured on


def measured_cell_provenance(current_version: str) -> str:
    """" (measured at calc X)" when the cells above are behind the running code.

    Empty when they are current, so a banner reads cleanly on the common path
    and grows a stamp exactly when the figure it prints stops belonging to the
    release printing it, which is `current_version`.  The rule is that a wall
    clock is only ever true of the release it names; a banner that quotes one
    without naming a release is relying on somebody having re-measured.
    """
    if current_version == MEASURED_CELL_CALC:
        return ""
    return " (measured at calc %s)" % MEASURED_CELL_CALC


def expected_cell_seconds(destination: str, beneficiated: bool = True,
                          search: bool = True) -> Optional[int]:
    """Best available wall clock for one cell, per destination.

    Cislunar comes from `MEASURED_CELL_SECONDS` (calc `MEASURED_CELL_CALC`) and
    every other destination from `MEASURED_DEST_SECONDS` (the campaign at
    calc `MEASURED_DEST_CALC`), because that is the newest measurement each
    one has.  This is
    what the launcher menus quote before somebody commits an afternoon.

    None for a destination that has never been run on the full catalog (`gto`
    from master v1.54.0 until the 2026-11/12 campaign): it has no row, by the rule that a row is added only
    once a cell is measured, and a KeyError here would crash the reader that
    asked instead of letting it say there is no figure.

    `solar_system` is a run of every place in space at once, and nobody has timed
    one: its figure is theirs added up, without the minutes its programmes take
    after that, which are the same for a big catalog and a small one.

    🚨  NEVER TAKE A RATIO OF TWO OF THESE.  Two destinations can come back
    from different releases, and a cross-release ratio is the arithmetic this
    project has failed at repeatedly.  `dest_cost_span` exists for that
    question and deliberately reads the campaign table alone, so every
    destination in it shares one release.
    """
    if destination == "solar_system":
        return sum(expected_cell_seconds(place, beneficiated, search)
                   for place in MEASURED_DEST_SECONDS if place != "earth_surface")
    if destination == "cislunar":
        return MEASURED_CELL_SECONDS[(bool(beneficiated), bool(search))]
    if destination not in MEASURED_DEST_SECONDS:
        return None
    i = (2 if beneficiated else 0) + (1 if search else 0)
    return MEASURED_DEST_SECONDS[destination][i]


def dest_cost_span(beneficiated: bool = True, search: bool = True,
                   base: str = "cislunar"):
    """What a cell costs at the other destinations, relative to `base`.

    Returns `((ratio, name), (ratio, name))` -- cheapest and dearest of every
    destination except `base`, on the cell named by the two flags.  On the
    default cell that is `((0.73, "lunar_surface"), (2.27, "mars_orbit"))`.

    ⚠️  THE LOW END IS BELOW ONE, and that is the whole reason this exists.
    The hand-typed `_DEST_FACTOR = (2.2, 3.0)` it replaced was introduced as
    "how much longer the others run", which assumes a penalty; `lunar_surface`
    is FASTER than cislunar on all four cells.  Callers that print this must
    say "span", not "slower".

    The NAMES come back with the ratios so a caller never has to re-derive
    which destination is which, which is how a second copy of this table would
    get started.
    """
    i = (2 if beneficiated else 0) + (1 if search else 0)
    ref = float(MEASURED_DEST_SECONDS[base][i])
    other = sorted((v[i] / ref, d)
                   for d, v in MEASURED_DEST_SECONDS.items() if d != base)
    return other[0], other[-1]


def beneficiation_cost_ratio(search: bool = False) -> float:
    """How much longer a beneficiated pass takes than a raw one, same search."""
    return (MEASURED_CELL_SECONDS[(True, search)]
            / MEASURED_CELL_SECONDS[(False, search)])


def programme_search_cost_ratio(beneficiated: bool = False) -> float:
    """How much longer the programme search takes than N = 1, same ore."""
    return (MEASURED_CELL_SECONDS[(beneficiated, True)]
            / MEASURED_CELL_SECONDS[(beneficiated, False)])


def cell_hours(destination: str, beneficiated: bool = True, search: bool = True) -> str:
    """`expected_cell_seconds` as the menu says it: "0.6 h at cislunar"."""
    return "%.1f h at %s" % (expected_cell_seconds(destination, beneficiated, search)
                             / 3600.0, destination)


def timed_cells(paths):
    """{(calc, destination, concentrated, searched): seconds} in these run logs.

    A run made for its results timed nothing, and its cells are left out.
    spaceruns' tests read its own records with this, so its name and what it
    returns are a contract (`tests/test_run_times.py`).
    """
    got = {}
    for path in paths:
        with open(path, encoding="utf-8") as fh:
            done = json.load(fh).get("done", [])
        for cell in done:
            if cell.get("rc") == 0 and cell.get("wall_s") is not None:
                got[cell["calc_version"], cell["destination"], cell["ore"] == "benef",
                    cell["search"] == "on"] = cell["wall_s"]
    return got
