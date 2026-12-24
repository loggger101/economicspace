# -*- coding: utf-8 -*-
"""Release verification harness for the asteroid profitability pipeline.

Run this before and after any change to Stage 4.  It is the checks every
release in versions.md argues from, written down once instead of rebuilt from
memory each time:

    1. bit-identity    four cells, column by column and by hash, vs a baseline
    2. prune on/off    the pre-filter agrees with the unpruned search
    3. serial/parallel a worker sees what its parent sees
    4. mass ledger     hardware_total_kg == rig + plant + ep, exactly
    5. never-worse     beneficiated <= raw, and searched <= N = 1
    6. stage 2 tables  the judgement tables still produce the numbers on disk
    7. market ceilings a capacity ceiling may only ever cost you, never pay
    8. bounds          the combo bound holds on every solve and rung, and the
                       rung ceiling on every market-capped sale

Typical use.  The ORDER matters: the baseline must be captured before the first
edit, exactly as every release note in versions.md says it was.

    py verify.py baseline           # on a clean tree, BEFORE editing
    ...make the change...
    py verify.py check              # bit-identity + every invariant

Other entry points:

    py verify.py check --skip prune parallel  # ~5 min: 1 and 4 to 8
    py verify.py check --cells raw benef      # a subset
    py verify.py invariants                   # 4 to 8 only; needs no baseline
    py verify.py baseline --tag 1.17.6        # keep several around

SCOPE.  Checks 1-5, 7 and 8 cover STAGE 4; check 6 covers STAGE 2's judgement
TABLES.
Nothing here ever re-runs Stages 1-3 -- deliberately, because a run at a moved
pin installs a different catalog, a different price release or different fuel
quotes, any of which moves the inputs underneath the comparison.  Check 6
instead recomputes the pinned spacevalue's table functions against the values
stored in the installed Stage 2 table, which needs no network and says the
release on disk is what the pinned package computes.

Both of those are checked elsewhere, and this file is still not their
evidence.  Stage 3's validate() lives in spacecost, whose own suite holds
transportation 1.12.1's propellant-flag fix (it had been checked once by hand
under `-W error::FutureWarning`).  Stage 1 is `verify_stage1.py`,
which checks the pinned catalog release against this pipeline's data contract
and the catalog on disk against that release's bytes; the build itself is
verified in AsteroidCatalog before it is published.  If you change Stage 1 or
Stage 3, run those.

BUDGET.  A full `check` builds ~20 cells and takes roughly HALF AN HOUR on the
reference machine.  Most of that is check 2, because turning the pre-filter off
is what v1.14.1 and v1.17.4 exist to avoid -- an unpruned cell runs the whole
search.  Iterate with `--skip prune parallel` (~5 min, and it still catches any
change to any number: it turns off 2 and 3 and leaves 1 and 4 to 8 running),
then run the full set once before committing.  A
verification you will not run is worse than a slow one.

WHY THIS FILE EXISTS
--------------------
Every release so far wrote these checks from scratch and threw them away, and
CLAUDE.md records what that cost: a harness bug nearly every time, several of
which produced conclusions that were written down before being caught.  COUNT
THE LIST; the number is deliberately not written here, because it was written
here as "eleven" and went stale the next time one was added, which is the
counts-in-prose failure this repo catalogues everywhere else.

  v1.15.0   two cells recorded as "cislunar" that ran against earth_surface
            prices, because CALC_CONFIG defaults to earth_surface while the
            on-disk Stage 2 catalog is whatever destination was last built
  v1.15.0   a brute-force sweep truncated at N = 24 read as a counter-example
            to the very thing it was truncating
  v1.17.1   a parquet round trip rendered None as nan, so three identical
            object columns compared as different -- "a broken checker looks
            exactly like a broken release"
  v1.17.3   only pipeline_version stripped before hashing, so midnight falling
            mid-run made catalog_date differ, and that read as a defect
            confined to the beneficiation path
  v1.17.4   ImportError: No module named master -- a harness that loads the
            pipeline through spec_from_file_location never puts it in
            sys.modules, so _spawn_environment cannot pin it and every worker
            tries to rebuild the parent from a module it cannot import
  v1.17.5   KeyError on mining_hardware_kg -- the rig is a CONFIG CONSTANT and
            not an output column, so the mass-ledger identity as CLAUDE.md
            states it does not run verbatim against the CSV
  1.17.7    cost_revenue_ratio -- there is no such column; the objective is
            total_cost_usd / gross_value_usd
  1.17.7    median improvement quoted as median(1/r - 1) = 74.0%, where
            CLAUDE.md's committed convention is median(1 - r) = 42.5%
  1.17.7    column_diff compared two Series directly, so pandas aligned them on
            the index LABEL -- and build_profitability_catalog returns rows
            SORTED by the objective, so a live frame's index is scrambled while
            the same frame re-read from CSV has a fresh RangeIndex.  Every float
            column read as differing while the file hashed identical.  Found by
            this file on the first run it was written for, and the reason both
            a hash AND a column diff are reported: when they disagree, the hash
            is the one that is right.
  1.17.7    pd.read_csv without float_precision="round_trip".  The default C
            parser is a FAST float reader that is not correctly rounded, so a
            baseline read back came out one ULP off what was written --
            119898.18458829961 -> 119898.1845882996.  Same symptom as the row
            above (64 of 139 columns DIFFER against four byte-identical
            hashes) and a completely different cause, so it had to be
            diagnosed twice.  Neither the default nor "high" round-trips.
  1.17.7    the empty string compared as different from NaN.  An all-empty
            object column (payload_mix, payload_dominant_phase on a raw cell)
            writes as bare commas and reads back as float64-of-NaN, so a live
            "" met a nan.  A CSV cannot represent that difference, so the hash
            cannot see it either -- and a comparator stricter than the artefact
            it compares reports failures that do not exist.

  1.21.0    a baseline labelled "the new default" that was entirely
            `elasticity`.  `run_cell` resets four config fields explicitly and
            takes the rest from CELLS, and `market_model` is in neither -- so a
            harness that ran one cell with market_model="elasticity" left the
            live config there, and every later run_cell(m, name) in the same
            process inherited it silently.  This is trap 1 exactly, one field
            along: a config field nothing resets is whatever the last run left.
            The tell was internal contradiction, not an error -- check 7
            reporting 66 rows bound by a ceiling beside a frame whose MINIMUM
            clearing fraction was 1.0000, which cannot both be true of one
            population.  Fixed by resetting `market_model` from the DATACLASS
            default beside the other four.

  1.22.0    `col.dtype == object` on pandas 3.0.  A plain text column now reads
            back as an Arrow-backed StringDtype, so that test is False and
            every text column fell through to the numeric comparison: five
            reported as DIFFER (thrust_scaling, isru_feed_material, name,
            payload_mix, payload_dominant_phase) beside MATCHING hashes.  A
            fourth cause of the same symptom, and the first the ENVIRONMENT
            introduced rather than the author.  Test dtype.kind in "OU", or the
            dtype's name, never == object.
  1.22.0    a build compared against one carrying an EXTRA output column.  A
            release that ADDS a column cannot be verified by hashing the whole
            frame against the previous build: the frame is a column wider by
            construction, so the hash is guaranteed to differ and says nothing.
            All four cells reported DIFFER on a configuration later proved
            identical on 142 of 142 SHARED columns.  Hash the shared set and
            NAME it.
  1.22.0    a runtime ratio measured across a session rather than interleaved.
            The old build's cells were timed first and the new build's after,
            and the same all-flags-restored cell later re-measured 68 s against
            the 42 s that pass had recorded -- 1.6x drift on identical work, in
            the direction of the session clock.  The 1.4-2.0x "slowdown" it
            produced was published and retracted.  Interleave both builds in
            ONE process, as v1.17.4 and v1.17.6 did, or publish nothing.

Traps 9, 10, 11 and the pandas-3 dtype trap are four DIFFERENT causes of one
identical symptom: columns reported as DIFFER beside a byte-identical hash.
Each had to be found separately, because fixing one moved the count and nothing
else.  That is the argument for the whole file.

Each is defended against below, at the line that would otherwise reproduce it,
or, for the comparison itself (traps 9 to 12 and the pandas-3 dtype trap),
in `samebytes.frames`, where it moved on 2026-10-25 beside planted tests.
⚠️  AND THE RESET LIST IS PART OF THE CONTRACT, NOT HOUSEKEEPING.  Trap 12
was a config field that had no reset because nothing had ever varied it.  When
a release makes a config field something a cell can differ on, it belongs in
`run_cell`'s explicit resets, or the next harness inherits it.

Add to that list rather than starting a twelfth harness.
"""

from __future__ import annotations

import argparse
import contextlib
import dataclasses
import io
import json
import math
import os
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

# Local: the working-tree guard every harness here runs first, a shim over
# samebytes.tree bound to this repository.  One shim rather than a copied
# call because every harness needs it and a second copy of a check is the
# defect this repo catalogues oftenest.
import tree_check
# The run comparison and the baseline's provenance, from samebytes:
# tree_check's import above has installed the pinned tag
# (modules/_runtime.py) or refused.
from samebytes import frames as _frames  # noqa: E402
from samebytes import provenance as _sb_provenance  # noqa: E402

REPO = os.path.dirname(os.path.abspath(__file__))


# -----------------------------------------------------------------------------
# LOADING THE PIPELINE
# -----------------------------------------------------------------------------

# The launcher to name in a printed instruction.  `py` is the Windows launcher
# and does not exist anywhere else, so a hint that says it is wrong advice on
# the host that most needs the hint.  Not shared between files on purpose: the
# four modules each run standalone, and this is one expression, not a
# manifest.
_PY = "py" if os.name == "nt" else os.path.basename(sys.executable)

def load_master():
    """Import master.py in the one way the worker pool tolerates.

    MUST be `import master` by name with the repo on sys.path.  Loading it
    through spec_from_file_location("master", path) + exec_module works
    perfectly in serial and then fails in the pool: the module never lands in
    sys.modules under its own __name__, so _spawn_environment's `own` resolves
    to None, `pin` is False, and every worker executes THIS FILE as __main__
    instead -- that is, re-runs the whole verification once per worker.  The
    assert is what turns that into a failure rather than a mystery.
    """
    if REPO not in sys.path:
        sys.path.insert(0, REPO)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        import master as m
    assert sys.modules.get("master") is m and m.__spec__ is not None, (
        "master must be imported BY NAME with the repo on sys.path -- see "
        "_spawn_environment in calc.py"
    )
    return m


# -----------------------------------------------------------------------------
# CELLS
# -----------------------------------------------------------------------------
# The four cells every release in versions.md is verified on, at the caps it uses.
# Beneficiated cells run at 150 rows because they are 6.4x raw at N = 1 and 8.1x
# with the search on (calc v1.22.0; the ratios are
# master.MEASURED_CELL_SECONDS'; this comment is the only place verify.py
# restates them); raw at 400.
CELLS: Dict[str, Dict[str, Any]] = {
    "raw":          dict(use_beneficiation=False, optimise_programme_scale=False,
                         eval_row_cap=400),
    "raw+search":   dict(use_beneficiation=False, optimise_programme_scale=True,
                         eval_row_cap=400),
    "benef":        dict(use_beneficiation=True,  optimise_programme_scale=False,
                         eval_row_cap=150),
    "benef+search": dict(use_beneficiation=True,  optimise_programme_scale=True,
                         eval_row_cap=150),
}

# BOTH of these come out before hashing, and the second is the one that has
# already cost a release.  pipeline_version is obvious.  catalog_date is stamped
# from the wall clock, so a run that straddles midnight disagrees with itself --
# and a full beneficiated cell is ~10 h, so a full-catalog 2x2 CANNOT be run
# inside one calendar date.  Any comparison of those cells hits this.
PROVENANCE = ("pipeline_version", "catalog_date")

DESTINATION = "cislunar"      # what the on-disk Stage 2 catalog is priced for

# Where a harness-built cell is allowed to land.  See `run_cell`: the model
# WRITES its catalog as a side effect, and the live one is somebody's
# finished run rather than scratch space.
_SCRATCH = os.path.join(REPO, ".verify", "scratch")

# Config fields `run_cell` puts back to their declared default before every
# cell.  `CELLS` names four fields; anything a caller varies through
# `**override` and this list does not name is inherited by the NEXT cell in the
# same process.  See the trap note in `run_cell`.
RESET_FIELDS = (
    "market_model",              # v1.21.0
    "model_reliability",         # v1.22.0
    "model_learning_curve",      # v1.22.0
    "apply_wacc_compounding",    # v1.22.0
    "sell_surplus_at_discount",  # v1.22.0
    "surplus_price_fraction",    # v1.22.0
    "model_mineral_phases",      # v1.24.0: the phase walk is A/B'd against the four fractions
    "model_refinery",            # v1.25.0: the flown refinery is A/B'd against the price deduction
    "model_detailed_phases",     # v1.26.0: the detailed phases are A/B'd against comp_phases
    "repair_settled_overshoot",  # v1.27.0: the settle-up repair is A/B'd against the refusal
    "damp_sizing_loop",          # v1.28.0: the damped loop is A/B'd against the pass-2 refusal
    "model_isru_processing",     # v1.32.0: ISRU energy and plant are A/B'd against none
    "isru_processing_usd_per_kg",  # v1.32.0: the retired $50/kg is A/B'd against 0.0
    "prune_dominated_combos",    # v1.41.0: check 2 builds every cell with the bound off
    "prune_dominated_rungs",     # v1.42.0: and with the rung bound off
    # v1.45.0: the General_Research method flags.  Sixteen are on by default
    # and their release is verified by building every cell with them off, so
    # each one is a field a cell can differ on; the three still off are listed
    # for the same reason.
    "model_raw_excavation_power", "offer_both_apsides",
    "model_rig_calendar_cadence", "reclose_volume_capped_hold",
    "model_market_wave_clock", "model_body_resource_budget",
    "model_isru_feed_budget", "refit_rtg_ceiling",
    "search_concentration_past_purity", "relax_oscillating_sizing",
    "gate_surface_escape", "model_cargo_volume", "model_launch_liquid_volume",
    "model_return_coast_boiloff", "model_repeat_manifest",
    "price_engineered_hold",
    "model_rated_array_cost", "size_ep_on_flown_load", "carry_ep_home",
    "search_ep_layout", "finish_settle_repairs",   # v1.50.0
)


def _declared_default(config, field: str):
    """The dataclass DEFAULT for `field`, not whatever the instance now holds.

    `run_cell` mutates the live config, so "put it back" has to mean "back to
    what the class declares", and reading the instance would just return the
    value the previous cell left there.
    """
    for f in dataclasses.fields(type(config)):
        if f.name == field:
            return f.default
    raise AttributeError("no config field named %r" % field)


def run_cell(m, name: str, *, workers: int = 1, **override):
    """Build one profitability cell and return the frame.

    delivery_destination is set EXPLICITLY.  CALC_CONFIG defaults to
    earth_surface while the on-disk Stage 2 catalog is whatever destination was
    last built, so importing calc and calling straight off gives a mismatched
    run that prices the cargo at one place and pays to deliver it to another.
    destination_check() shouts on STDOUT -- exactly where a harness that filters
    output is least likely to be listening -- so the shout is asserted on rather
    than hoped for.
    """
    spec = dict(CELLS[name])
    spec.update(override)

    C = m.CALC_CONFIG
    # 🚨  AND THE CELL IS WRITTEN SOMEWHERE THE PIPELINE DOES NOT KEEP ITS
    # ANSWER.  `build_profitability_catalog` does not only RETURN a frame, it
    # writes `<output_dir>/profitability_catalog.csv` as a side effect -- so a
    # harness that leaves `output_dir` alone replaces the live Stage 4 catalog
    # with whatever capped cell it just built, every time it runs one.  This
    # file builds about twenty of them per `check`.
    #
    # What that costs is not the file, which regenerates, but the RUN behind
    # it: the catalog on disk after a campaign is a full-catalog cell that took
    # hours, and spacesheet's `worked_calculation.py` with no `--catalog`, the
    # dashboard, and `preflight()`'s destination test all read exactly that
    # file.  Overwriting it with a 400-row stride sample leaves every one of
    # them answering about the sample, and nothing says so.
    #
    # ⚠️  `input_dir` is a SEPARATE field and is deliberately not touched:
    # Stage 4 reads its gigabytes of inputs through that one, and redirecting it
    # would make every cell here fail to load rather than fail to save.  This
    # is the narrowest possible redirection -- one field, one side effect.
    C.output_dir = _SCRATCH
    os.makedirs(_SCRATCH, exist_ok=True)
    C.delivery_destination    = DESTINATION
    C.eval_row_sampling       = "stride"
    C.parallel_workers        = workers
    C.prune_infeasible_combos = True
    # TRAP #13, and it is #1 in this file's header one field along.  `CELLS`
    # does not name `market_model`, so before calc v1.21.0 there was nothing to
    # reset and every field a cell cared about was in the spec.  There is now:
    # a harness that runs one cell with `market_model="elasticity"` and the
    # next with the plain default leaves the SECOND run in elasticity too,
    # because nothing here puts it back.  That is not hypothetical -- it
    # produced a `.verify` baseline labelled "the new default" that was
    # entirely elasticity, and the tell was a check reporting 66 bound rows
    # beside a frame whose minimum clearing was 1.0000.
    #
    # Read off the dataclass rather than typed, so the reset cannot drift from
    # the default the way a literal would; `--market-model` in run_pipeline.py
    # resolves its own default the same way and for the same reason.
    #
    # v1.22.0 adds four more for the same reason, and the rule is the one that
    # entry states: a field joins this list the moment a cell can DIFFER on
    # it.  All four are things a harness now A/Bs -- the release that flipped
    # them was itself verified by running each cell with them restored -- so
    # leaving them out would leak exactly the way `market_model` did.
    for _field in RESET_FIELDS:
        setattr(C, _field, _declared_default(C, _field))
    for k, v in spec.items():
        setattr(C, k, v)

    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        df = m.build_profitability_catalog(C)
    if "MISMATCH" in buf.getvalue():
        raise AssertionError(
            f"destination mismatch in cell {name!r}: the Stage 2 catalog on "
            f"disk is not priced for {DESTINATION}"
        )
    return df


# -----------------------------------------------------------------------------
# COMPARING TWO RUNS
# -----------------------------------------------------------------------------
# Each of these is one call into `samebytes.frames`, where the comparison moved
# with its rules on 2026-10-25: CRLF text, BOTH provenance columns dropped,
# column order kept, columns compared by position, "" == NaN == None, text by
# dtype kind, `float_precision="round_trip"`.  Each rule is written down there
# beside a test that plants the bug it answers (traps 9 to 12 and the pandas-3
# dtype trap in this file's header).  The names stay because the checks below,
# `cmd_baseline` and `cmd_check` call them.
def _comparable(df):
    """The frame with both PROVENANCE columns removed and column order untouched."""
    return _frames.comparable(df, PROVENANCE)


def _csv(df) -> str:
    """The canonical CRLF text a cell hashes to; a baseline file IS these bytes."""
    return _frames.canonical_csv(df, PROVENANCE)


def cell_hash(df) -> str:
    """First 16 hex digits of the sha256 of `_csv(df)`, the width versions.md quotes."""
    return _frames.frame_hash(df, PROVENANCE)


def column_diff(a, b) -> Tuple[int, int, List[str]]:
    """(identical, compared, differing) over the shared non-provenance columns, by position."""
    return _frames.column_diff(a, b, PROVENANCE)


def _read_baseline(pd, path):
    """A baseline cell read back without losing the last bit of any float.

    `samebytes.frames.read_exact`: `float_precision="round_trip"`, because the
    default C parser is not correctly rounded (trap 10).  COMPARISONS ONLY:
    load_all_catalogs keeps the default parser, which is deterministic and is
    why bit-identity holds at all; changing it there would move every number.
    `pd` is kept in the signature for the callers.
    """
    return _frames.read_exact(path)


def shared_line(df, old, sha16: str):
    """Check 1's second line when the build and its baseline carry different
    columns, or None when they carry the same ones.

    A release that adds a column differs from its baseline's hash by
    construction (header trap "an EXTRA output column"), so check 1 still says
    DIFFER and this line is what such a release is argued from: the hash over
    the columns both carry, and the columns that are not shared, named.  It is
    computed only when the baseline re-reads to its own recorded hash, because
    a shared hash over a re-read that is not exact compares what the reader
    made of the file, not the file.
    """
    shared, added, gone = _frames.shared_columns(df, old, PROVENANCE)
    if not added and not gone:
        return None
    named = "; added %s" % ",".join(added) if added else ""
    named += "; gone %s" % ",".join(gone) if gone else ""
    if cell_hash(old) != sha16:
        return ("shared hash NOT COMPUTED: the baseline does not re-read to "
                "its own hash%s" % named)
    new_h, old_h, cols = _frames.shared_hash(df, old, PROVENANCE)
    return "%d shared columns | %s vs %s | %s%s" % (
        len(cols), new_h, old_h, "MATCH" if new_h == old_h else "DIFFER", named)

# -----------------------------------------------------------------------------
# THE FIVE CHECKS
# -----------------------------------------------------------------------------
def check_mass_ledger(m, frames: Dict[str, Any]) -> bool:
    """hardware_total_kg == mining_hardware_kg + power_system_kg + ep_system_kg
    + refinery_kg + isru_plant_kg.

    calc v1.32.0 adds the ISRU plant, on the rig beside the refinery; a frame
    older than that has no `isru_plant_kg` column and contributes nothing.

    calc v1.25.0 adds the refinery plant, which flies with the rig; a frame
    older than that has no `refinery_kg` column and the identity is the
    three-term one it always was.  A plant priced and not flown -- or flown
    and not reported -- is exactly the defect this check exists to catch, and
    it fails the identity either way.

    The rig is a CONFIG CONSTANT, not an output column.  The identity as
    CLAUDE.md states it raises KeyError if run verbatim against the CSV, which
    is what happened on v1.17.5's first attempt.
    """
    rig = m.CALC_CONFIG.mining_hardware_kg
    ok = True
    for name, df in frames.items():
        if df.empty:
            # Not "nothing to check" -- these cells evaluate 150-400 rows at
            # cislunar, so an empty one IS the regression. Passing quietly here
            # would hide it behind a check that looks like it ran.
            print(f"  {name:13s} NO ROWS -- the cell produced nothing  FAIL")
            ok = False
            continue
        refinery = (df["refinery_kg"] if "refinery_kg" in df.columns
                    else 0.0)
        # calc v1.32.0: the ISRU plant flies with the rig the same way.
        isru_plant = (df["isru_plant_kg"] if "isru_plant_kg" in df.columns
                      else 0.0)
        err = float((df["hardware_total_kg"] - rig
                     - df["power_system_kg"] - df["ep_system_kg"]
                     - refinery - isru_plant).abs().max())
        good = err < 1e-6
        ok &= good
        print(f"  {name:13s} max |error| {err:.9f} kg  {'OK' if good else 'FAIL'}")
    return ok


def _ratio(df):
    """The objective this project ranks on.

    There is no cost_revenue_ratio column.  Rank by
    total_cost_usd / gross_value_usd: ranking by profit_usd degenerates into a
    pure cost ranking, which is a delta-v table wearing a profit label.
    """
    return df["total_cost_usd"] / df["gross_value_usd"]


# Both never-worse comparisons join two cells on `designation`, so the two
# sides must be sampled at the SAME cap or the join is a subset of the smaller
# one and the counts mean nothing.  The bit-identity cells above deliberately
# do not share a cap (beneficiated is the slower, so it runs at 150), which is why
# this check runs its own.  400 is the cap the committed figures use.
NEVER_WORSE_CAP = 400


def check_never_worse(m) -> bool:
    """Both invariants: beneficiated <= raw, and searched <= N = 1.

    "median improvement" is median(1 - searched/unsearched) -- the fractional
    REDUCTION in the ratio.  median(1/r - 1) is a different number for the same
    result (42.5% against 74.0%) and is not the convention the committed
    figures use.
    """
    cap = dict(eval_row_cap=NEVER_WORSE_CAP)
    side = {name: run_cell(m, name, **cap)
            for name in ("raw", "benef", "raw+search", "benef+search")}

    ok = True
    pairs = (("benef",        "raw",   "benef <= raw"),
             ("raw+search",   "raw",   "search <= N=1"),
             ("benef+search", "benef", "search <= N=1 (benef)"))
    for lo, hi, label in pairs:
        a, b = side[hi], side[lo]
        if a.empty or b.empty:
            which = "hi" if a.empty else "lo"
            print(f"  {label:22s} SKIPPED -- the {which} cell is empty  FAIL")
            ok = False
            continue
        j = (a[["designation"]].assign(r_hi=_ratio(a))
             .merge(b[["designation"]].assign(r_lo=_ratio(b)), on="designation"))
        if j.empty:
            print(f"  {label:22s} SKIPPED -- the two cells share no "
                  f"designation  FAIL")
            ok = False
            continue
        r = j["r_lo"] / j["r_hi"]
        worse = int((r > 1 + 1e-12).sum())
        ok &= worse == 0
        print(f"  {label:22s} pairs {len(j):5d} | max {r.max():.6f} | "
              f"worse {worse} | declined {int((r == 1.0).sum()):4d} | "
              f"median +{(1 - r).median() * 100:.1f}%")
    return ok


def check_market_cap(m) -> bool:
    """calc v1.21.0's invariants: a ceiling may only ever cost you (check 7).

    Two claims, and the first is the one worth having.

    ── CONSTRAINING MUST NEVER IMPROVE THE ANSWER ──────────────────────────
    `capacity_cap` clips each commodity at an allowance; `unbounded` is the
    same run with every allowance infinite.  For any FIXED programme the capped
    gross value is <= the uncapped one and the cost is identical, so the capped
    best-over-rungs can never beat the uncapped best-over-rungs.  The objective
    is cost/revenue, so capped >= unbounded, row by row.

    That is the mirror of check 5's argument and it catches the same class of
    bug.  Check 5 says widening a search must not make the reported answer
    worse; this says narrowing one must not make it better.  A violation means
    the ceilings are being applied to something other than what gets reported
    -- an allowance leaking into the cost side, or a rung priced under one set
    of caps and reported under another.

    ── AND THE COLUMNS MUST MEAN WHAT THEY SAY ────────────────────────────
    `saturation_multiplier` is a PRICE multiplier and must be exactly 1.0 in
    every model but `elasticity`; `market_clearing_fraction` is a share and
    must land in [0, 1] to within a tolerance the comment below earns;
    `unsold_payload_kg` and v1.22.0's `surplus_payload_kg` cannot be negative
    or exceed the payload, and must never both carry real mass on one row.
    Cheap, and it is what stops these columns quietly swapping meanings the way
    one overloaded column would have.
    """
    cap = dict(eval_row_cap=NEVER_WORSE_CAP)
    ok = True

    for name in ("raw+search", "benef+search"):
        capped = run_cell(m, name, market_model="capacity_cap", **cap)
        free   = run_cell(m, name, market_model="unbounded", **cap)
        if capped.empty or free.empty:
            print(f"  {name:14s} SKIPPED -- a cell came back empty  FAIL")
            ok = False
            continue
        j = (free[["designation"]].assign(r_free=_ratio(free))
             .merge(capped[["designation"]].assign(r_cap=_ratio(capped)),
                    on="designation"))
        if j.empty:
            print(f"  {name:14s} SKIPPED -- no shared designation  FAIL")
            ok = False
            continue
        # r_cap must be >= r_free: the ceiling can only ever cost you.
        r = j["r_free"] / j["r_cap"]
        better = int((r > 1 + 1e-9).sum())
        ok &= better == 0
        bound = int((capped["market_clearing_fraction"] < 1.0).sum())
        print(f"  {name:14s} pairs {len(j):5d} | max {r.max():.9f} | "
              f"cap beat unbounded on {better} | ceiling bound {bound} rows")

    for name in ("raw", "benef+search"):
        d = run_cell(m, name, market_model="capacity_cap", **cap)
        if d.empty:
            continue
        sat  = d["saturation_multiplier"]
        clr  = d["market_clearing_fraction"]
        uns  = d["unsold_payload_kg"]
        sur  = d["surplus_payload_kg"]
        # The clearing bound carries a TOLERANCE, and the first run of this
        # check is why.  It reported four rows "outside (0, 1]" whose value was
        # 1.0000000000000002: bodies where a ceiling binds by a hair, so the
        # reshape branch runs, the bounded knapsack re-walks to the same load,
        # and `cvalue / gross_base` lands one ULP over 1.0 because the walk
        # took a different route to the same answer.  Nothing in the model
        # moved.  That is trap #2 from this file's own header -- a comparator
        # stricter than the artefact it compares reports failures that do not
        # exist -- and it is the reason check 5 tests `r > 1 + 1e-12` rather
        # than `r > 1`.
        #
        # Zero IS admissible: a programme large enough that no commodity can be
        # placed sells nothing, which is the ceiling working rather than
        # failing.  It has not been observed at cislunar and would show as an
        # infinite cost/revenue ratio if it were.
        #
        # v1.22.0's two mass columns are EXCLUSIVE by construction: a kilogram
        # past a ceiling is either abandoned or discounted, never both, and
        # which one it is falls out of `sell_surplus_at_discount` for the whole
        # run.  Asserting it here is what stops the pair quietly collapsing
        # back into one overloaded column, which is the failure the two of them
        # exist to prevent.
        #
        # ⚠️  AND IT CARRIES A TOLERANCE, FOR THE SAME REASON THE CLEARING
        # BOUND ABOVE DOES.  On the beneficiated path `unsold` is a DIFFERENCE
        # OF TWO SUMS, the uncapped load's mass less the capped load's, and
        # with the surplus tier on those two are mathematically equal: the
        # allowance splits one phase's take across two tiers, and
        # `(x - a) + a` is not always `x` in floating point.  The first run of
        # this check found exactly that, on 2 of 158 rows, at
        # **3.638e-12 kg against a 24-tonne payload -- 1.5e-16 relative**, one
        # ULP.  A milligram floor is six orders of magnitude above the residue
        # and far below any mass this model can mean, and the alternative was
        # an epsilon inside the cost cascade, which this project does not do to
        # silence a checker.
        both = int(((uns > 1e-6) & (sur > 1e-6)).sum())
        bad  = {
            "saturation_multiplier != 1.0": int((sat != 1.0).sum()),
            "clearing outside [0, 1]":      int(((clr < 0) | (clr > 1 + 1e-9)).sum()),
            "unsold negative":              int((uns < 0).sum()),
            "unsold > payload":             int((uns > d["max_payload_kg"] + 1e-6).sum()),
            "surplus negative":             int((sur < 0).sum()),
            "surplus > payload":            int((sur > d["max_payload_kg"] + 1e-6).sum()),
            "unsold and surplus together":  both,
        }
        for label, n in bad.items():
            if n:
                print(f"  {name:14s} {label}: {n} rows  FAIL")
        ok &= not any(bad.values())
        print(f"  {name:14s} columns OK on {len(d)} rows")

    return ok


def check_stage2(m) -> bool:
    """Stage 2's judgement tables still produce the numbers on disk.

    Added after the second release running turned up an item the five Stage 4
    checks structurally could not see (transportation 1.12.1's propellant flag,
    then mineral_value 1.7.1's commodity classes).  Documenting that gap twice
    was the wrong answer; this closes it for the table half.

    Two things, and neither needs the network:

      RECOMPUTE.  Every row of the on-disk Stage 2 catalog, through the live
        `annual_market_kg` and `in_space_utility`, against the values stored in
        it.  This is the Stage 2 analogue of a four-cell hash: it is what says a
        judgement-table edit was inert, and it is the check to re-run after
        touching one.

      COVERAGE.  Which commodities fall through a silent default.  A name with
        no `_COMMODITY_CLASS` entry silently takes 15% of a destination's whole
        import budget; a name with no ANNUAL_WORLD_PRODUCTION_KG entry silently
        takes an UNLIMITED terrestrial market and can never saturate.  The
        first is now an import-time assert in the module, so it should always
        report zero; the second is reported because `nickel-iron` is a known,
        measured, deliberately-unfixed instance -- see CLAUDE.md.  A count that
        GROWS is the signal, not the count itself.
    """
    import pandas as pd

    path = os.path.join(m.MINERAL_CONFIG.output_dir,
                        m.MINERAL_CONFIG.catalog_filename)
    if not os.path.exists(path):
        # A check that cannot run never says it passed: this returned True,
        # and the verdict read ALL CHECKS PASSED over a check 6 that read
        # nothing.
        print(f"  no Stage 2 catalog at {path} -- NOT CHECKED  FAIL")
        return False

    d = _frames.read_exact(path)
    dest = str(d["delivery_destination"].iloc[0])
    bad = []
    for _, r in d.iterrows():
        name = str(r["name"])
        route = str(r["value_route"]) if pd.notna(r.get("value_route")) else None
        if float(r["annual_market_kg"]) != m.annual_market_kg(name, dest, route):
            bad.append((name, "annual_market_kg"))
        if "in_space_utility" in d.columns and \
                float(r["in_space_utility"]) != m.in_space_utility(name, dest):
            bad.append((name, "in_space_utility"))
    ok = not bad
    print(f"  recompute      {len(d):3d} rows at {dest:14s} "
          f"{'ALL IDENTICAL' if ok else str(len(bad)) + ' DIFFER: ' + str(bad[:4])}")

    names = {str(r["name"]) for r in m.MINERAL_REFERENCE}
    no_class = sorted(names - set(m._COMMODITY_CLASS))
    no_cap = sorted(n for n in names
                    if n not in m.ANNUAL_WORLD_PRODUCTION_KG)
    ok &= not no_class
    print(f"  unclassified   {len(no_class)} "
          f"{'(would silently take 15% of a depot) ' + str(no_class) if no_class else ''}")
    print(f"  uncapped       {len(no_cap)} take the unlimited terrestrial "
          f"default ({m._UNLIMITED_MARKET_KG:.0e} kg/yr)")

    # v1.21.2.  EVERY PHASE calc can put in a hold must resolve to a ceiling.
    # This is the defect v1.21.1 fixed, generalised so the next one cannot
    # happen: `asteroid_phase_table` appends the composition residual under a
    # name Stage 2 has no row for, `markets.get` missed, and it took the
    # infinite default -- priced, unbounded, and on 100% of bodies.  A phase
    # with no market is not a rounding error; under `capacity_cap` it is the
    # whole of a monotone-in-N objective.
    #
    # ⚠️  Tests the PHASE names, not the mineral names.  The block above checks
    # Stage 2's own rows, and the residual is not one of them -- which is
    # exactly how it slipped through for a release.
    markets = m.market_table(d)
    phase_names = set(m.FRACTION_TO_MINERAL.values()) | {m._RESIDUAL_PHASE}
    # calc v1.24.0: and every MINERAL PHASE the installed catalog may carry,
    # read off its own taxonomy.json.  Before this, a phase added upstream with
    # no Stage 2 row would have passed the check written to catch exactly it.
    phase_names |= set(getattr(m, "PHASE_GROUP", {}) or {})
    unbounded = sorted(p for p in phase_names
                       if m.phase_market_kg(markets, p) == float("inf"))
    ok &= not unbounded
    print(f"  phase ceilings {len(phase_names) - len(unbounded)}/{len(phase_names)} "
          f"payload phases resolve to a market"
          + (f"  *** UNBOUNDED: {unbounded} ***" if unbounded else ""))

    # And every phase's market KEY must name a real market, or the pooling in
    # `_capped_sale_value` and the knapsack caps would pool onto a key nothing
    # bounds.  Cheap, and it is the half an alias table can get wrong.
    keys = {m.phase_market_key(markets, p) for p in phase_names}
    stray, split = _market_key_faults(markets, keys)
    ok &= not stray and not split
    if stray:
        print(f"  phase ceilings *** alias points at no market: {stray} ***")
    if split:
        print(f"  phase ceilings *** one market, several ceilings: {split} ***")
    return ok


def _market_key_faults(markets, keys):
    """(stray, split) for the market keys calc pools a hold's sale by.

    A key is a market when a row is named for it or, since spacevalue's data
    contract 1.19.0, when rows name it in `market_id` (`markets.ids`): the
    in-space demand classes pool several commodities into one allowance.
    Pooling is bounded only if every row of one market carries one ceiling,
    because `phase_market_kg` reads the ceiling off whichever phase it is
    asked about; `split` names a market whose rows disagree.
    """
    if markets is None:
        return [], []
    ids = getattr(markets, "ids", {}) or {}
    pooled = set(ids.values())
    stray = sorted(k for k in keys if k not in markets and k not in pooled)
    ceilings: Dict[str, set] = {}
    for name, market in ids.items():
        if name in markets:
            ceilings.setdefault(market, set()).add(float(markets[name]))
    split = sorted(k for k, v in ceilings.items() if len(v) > 1)
    return stray, split


def check_prune(m, names: List[str],
                already: Optional[Dict[str, Any]] = None) -> bool:
    """The pre-filter must agree with the unpruned search, column for column.

    Required after ANY change to _combo_can_close, _combo_close_terms,
    _closes_with, _closes_carrying_its_own_stage or anything they read.  Those
    are two statements of the same algebra, kept adjacent on purpose; this is
    the diff that says so when they drift apart.

    `already` lets check 1 hand over the prune-ON cells it has just built --
    they are the same run with the same config, so rebuilding them would be
    four more catalog loads for four identical frames.  The prune-OFF side is
    always built here, and it is the slow half anyway: turning the pre-filter
    off is what v1.14.1 and v1.17.4 exist to avoid.
    """
    already = already or {}
    ok = True
    for name in names:
        on = already.get(name)
        if on is None:
            on = run_cell(m, name)
        off = run_cell(m, name, prune_infeasible_combos=False)
        m.CALC_CONFIG.prune_infeasible_combos = True
        same, total, diff = column_diff(_comparable(on), _comparable(off))
        h1, h2 = cell_hash(on), cell_hash(off)
        good = (h1 == h2) and not diff
        ok &= good
        print(f"  {name:13s} {same}/{total} identical | {h1} vs {h2} | "
              f"{'MATCH' if good else 'DIFFER ' + ','.join(diff[:4])}")
        # calc v1.41.0: and the combo bound must agree with the search that
        # runs every combo.  Same comparison, the other pruner switched off.
        off = run_cell(m, name, prune_dominated_combos=False)
        m.CALC_CONFIG.prune_dominated_combos = True
        same, total, diff = column_diff(_comparable(on), _comparable(off))
        h3 = cell_hash(off)
        good = (h1 == h3) and not diff
        ok &= good
        print(f"  {name:13s} bound off: {same}/{total} identical | {h1} vs {h3} | "
              f"{'MATCH' if good else 'DIFFER ' + ','.join(diff[:4])}")
        # calc v1.42.0: and the rung bound, the same way.
        off = run_cell(m, name, prune_dominated_rungs=False)
        m.CALC_CONFIG.prune_dominated_rungs = True
        same, total, diff = column_diff(_comparable(on), _comparable(off))
        h4 = cell_hash(off)
        good = (h1 == h4) and not diff
        ok &= good
        print(f"  {name:13s} rungs off: {same}/{total} identical | {h1} vs {h4} | "
              f"{'MATCH' if good else 'DIFFER ' + ','.join(diff[:4])}")
    return ok


# The planted defect check 8 must catch (since v1.42.0 also as a rung ceiling
# this much too low).  A cost floor this much too high was
# invisible to a 120-row output hash when the bound was designed (2026-11-05),
# and the per-rung test below reported 400,556 violations of it; that gap is
# why this check exists and why it must keep proving it can fail.
_PLANTED_FLOOR = 1.6


def check_bound(m, names: List[str], report: Optional[Dict[str, Dict[str, int]]] = None,
                **override) -> bool:
    """calc v1.41.0: the combo bound holds on every solve and every rung (check 8).

    `prune_dominated_combos` skips a (vehicle, propellant, Δv, ISRU, power)
    combo when `_combo_key_bound` says no result it could return beats the
    asteroid's incumbent.  That is exact only if the bound is ADMISSIBLE, and
    check 1 and check 2 cannot show that: a floor that is occasionally too
    tight drops a winner only when the combo it misjudges would have won, which
    a few hundred rows can easily never contain.  So this runs each cell with
    pruning OFF, every combo solved, and asserts the bound's three parts
    against everything the search produces beneath it:

      * every `_mission_cost_tail` total, which is every programme rung of
        every solve, at least the cost floor;
      * every `_evaluate_combo_at_ratio` result, nested repairs included, at
        most the payload and gross ceilings;
      * every combo's selection key at most its bound.

    And it must be able to FAIL: the same pass counts rungs under a floor
    `_PLANTED_FLOOR` times too high, and a pass where that planted floor is
    never violated is a check that could not have seen a real one, so it fails
    too.  Serial only: the wrappers live in this process.

    calc v1.42.0: the same pass runs with `prune_dominated_rungs` off, so
    every rung of every ladder is sold, and holds every market-capped sale
    (`optimal_payload_mix` with `caps`, and `_capped_sale_value`) to the
    `_rung_gross_ceiling` its solve priced just before its ladder.  The
    ceiling is reset at the start of every solve: a nested solve (a repair, a
    resized load) always runs before its parent prices the ceiling, never
    between the ceiling and the ladder.  A searched cell that sells nothing
    capped, or never breaks a ceiling `_PLANTED_FLOOR` times too low, fails.

    calc v1.49.14: `_payload_bound`'s floor is a function of the payload, so
    every solve's rungs are also held to the floor at the payload it flew.
    The cheapest rung since the last solve is the next solve's: a nested solve
    finishes before its parent's ladder, or flies less than its parent.
    """
    calc = sys.modules["modules.calc"]
    # The Rust ladder (ECONOMICSPACE_RUST=1, prototype) prices a rung's tail
    # itself unless a market ceiling binds, past the `_mission_cost_tail`
    # wrapper below, so without its hook this check would audit a subset and
    # still print green.  The hook hands every such total to `rust_rungs`, and
    # a searched cell whose Rust-priced rungs never break the planted floor
    # fails as blind.  The gate's check8_guard.py holds the rung, solve, ladder
    # and sale counts to Python mode's exactly.
    rust = getattr(calc, "_ES_LADDER", None) is not None
    # calc 1.49.4: a key-only candidate Rust evaluates whole (`m3f_key`)
    # runs none of the Python wrapped below; its frames' answers, ladders,
    # rungs and sales come through `_ES_FRAME_HOOK` instead.
    if rust and not (hasattr(calc, "_ES_LADDER_HOOK")
                     and hasattr(calc, "_ES_SALE_HOOK")
                     and hasattr(calc, "_ES_FRAME_HOOK")):
        print("\n*** NOT VERIFIED: this calc has no check 8 hook into the Rust "
              "ladder; run it with ECONOMICSPACE_RUST=0.")
        return False
    orig_ec = calc.evaluate_combo
    orig_tail = calc._mission_cost_tail
    orig_solve = calc._evaluate_combo_at_ratio
    orig_ceil = calc._rung_gross_ceiling
    orig_knap = calc.optimal_payload_mix
    orig_capped = calc._capped_sale_value
    stats = dict(combos=0, prunable=0, solves=0, rungs=0, key=0, cost=0,
                 gross=0, payload=0, planted=0, unbounded=0,
                 ladders=0, sales=0, ceiling=0, planted_ceiling=0,
                 rust_rungs=0, rust_planted=0, key_solves=0, rust_sales=0,
                 rust_solves=0, flown=0, flown_held=0, planted_flown=0)
    state = {"cur": None, "best": None, "ceil": None, "floor": None,
             "low": math.inf}

    def evaluate_combo(asteroid_row, vehicle, propellant, bulk_value_per_kg,
                       dv_out_m_s, dv_ret_m_s, ops_df, config, **kw):
        """The real `evaluate_combo`, with its bound priced first and held to it."""
        floors = []
        bound = calc._combo_key_bound(
            asteroid_row, vehicle, propellant, bulk_value_per_kg, dv_out_m_s,
            dv_ret_m_s, ops_df, config, kw.get("phases"), kw.get("aero"),
            kw.get("isru", False), kw.get("ctx"), kw.get("market_mode"),
            tps_frac=kw.get("tps_frac"), power_mode=kw.get("power_mode"),
            floors=floors)
        stats["combos"] += 1
        stats["unbounded"] += bound[0] == calc._NO_BOUND_KEY
        if state["best"] is not None and bound[0] <= state["best"]:
            stats["prunable"] += 1
        state["cur"] = bound
        state["floor"] = floors[0] if floors else None
        state["low"] = math.inf
        try:
            res = orig_ec(asteroid_row, vehicle, propellant, bulk_value_per_kg,
                          dv_out_m_s, dv_ret_m_s, ops_df, config, **kw)
        finally:
            state["cur"] = None
        key = calc.selection_key(res, config)
        if res is not None and key > bound[0]:
            stats["key"] += 1
        if state["best"] is None or key > state["best"]:
            state["best"] = key
        return res

    def rung(total) -> bool:
        """One programme rung's total against the floor; True if the planted
        floor catches it."""
        cur = state["cur"]
        if cur is None:
            return False
        stats["rungs"] += 1
        state["low"] = min(state["low"], total)
        stats["cost"] += total < cur[3]
        hit = total < cur[3] * _PLANTED_FLOOR
        stats["planted"] += hit
        return hit

    def flown(payload) -> None:
        """A solve's cheapest rung against the floor at the payload it flew."""
        low, state["low"] = state["low"], math.inf
        if state["floor"] is None or low == math.inf:
            return
        least = state["floor"](payload)
        stats["flown_held"] += 1
        stats["flown"] += low < least
        stats["planted_flown"] += low < least * _PLANTED_FLOOR

    def tail(*a, **k):
        """Every programme rung Python prices, against the floor."""
        out = orig_tail(*a, **k)
        rung(out["total_cost"] if isinstance(out, dict) else out)
        return out

    def rust_sales(values):
        """Every capped sale the Rust ladder made itself (calc 1.49.2,
        calc._ES_SALE_HOOK): `sale` holds each to the ceiling as it would a
        sale Python made."""
        for value in values:
            stats["rust_sales"] += 1
            sale(value)

    def rust_rungs(totals):
        """Every rung the Rust ladder priced alone (calc._ES_LADDER_HOOK)."""
        for total in totals:
            if state["cur"] is not None:
                stats["rust_rungs"] += 1
            stats["rust_planted"] += rung(total)

    def rust_frames(events):
        """A candidate Rust evaluated whole (calc._ES_FRAME_HOOK): what the
        wrappers here would have seen of its Python frames.  Each frame's
        answer is a solve; each ladder replaces the ceiling (a Python frame
        resets it as it starts and prices it just before its ladder) and
        hands over the rungs it priced and the capped sales it made."""
        cur = state["cur"]
        for ev in events:
            if ev[0] == "solve":
                if cur is not None:
                    stats["solves"] += 1
                    stats["key_solves"] += 1
                    stats["rust_solves"] += 1
                    stats["payload"] += float(ev[1]) > cur[1]
                    stats["gross"] += float(ev[2]) > cur[2]
                    flown(float(ev[1]))
            else:
                state["ceil"] = ev[1]
                stats["ladders"] += ev[1] is not None
                rust_rungs(ev[2])
                rust_sales(ev[3])

    def solve(*a, **k):
        """Every solve, nested repairs included, against both ceilings."""
        state["ceil"] = None
        res = orig_solve(*a, **k)
        cur = state["cur"]
        if cur is not None and res is not None:
            stats["solves"] += 1
            # calc 1.49.1: the search solves key-only; a CandKey carries both
            # fields read here.  The winner's full re-evaluation runs outside
            # any combo (`cur` is None), so it is not counted twice.
            stats["key_solves"] += bool(k.get("key_only"))
            stats["payload"] += float(res["max_payload_kg"]) > cur[1]
            stats["gross"] += float(res["gross_value_usd"]) > cur[2]
            flown(float(res["max_payload_kg"]))
        return res

    def ceiling(*a, **k):
        """The rung ceiling a solve prices before its ladder, remembered."""
        out = orig_ceil(*a, **k)
        state["ceil"] = out
        stats["ladders"] += 1
        return out

    def sale(value):
        """One market-capped sale against the ceiling and the planted one."""
        ceil = state["ceil"]
        if ceil is None:
            return
        stats["sales"] += 1
        stats["ceiling"] += value > ceil
        stats["planted_ceiling"] += ceil > 0 and value > ceil / _PLANTED_FLOOR

    def knap(*a, **k):
        """The real knapsack; a capped call is a rung's sale."""
        out = orig_knap(*a, **k)
        if k.get("caps") is not None:
            sale(float(out["value_usd"]))
        return out

    def capped(*a, **k):
        """The real raw capped sale."""
        out = orig_capped(*a, **k)
        sale(out[0])
        return out

    orig_ea = calc.evaluate_asteroid

    def evaluate_asteroid(*a, **k):
        """The real one, with the would-have-pruned incumbent reset per body."""
        state["best"] = None
        return orig_ea(*a, **k)

    ok = True
    calc.evaluate_combo, calc._mission_cost_tail = evaluate_combo, tail
    calc._evaluate_combo_at_ratio, calc.evaluate_asteroid = solve, evaluate_asteroid
    calc._rung_gross_ceiling, calc.optimal_payload_mix = ceiling, knap
    calc._capped_sale_value = capped
    if rust:
        orig_hook, calc._ES_LADDER_HOOK = calc._ES_LADDER_HOOK, rust_rungs
        orig_sale_hook, calc._ES_SALE_HOOK = calc._ES_SALE_HOOK, rust_sales
        orig_frame_hook, calc._ES_FRAME_HOOK = calc._ES_FRAME_HOOK, rust_frames
    try:
        for name in names:
            for k in stats:
                stats[k] = 0
            df = run_cell(m, name, prune_dominated_combos=False,
                          prune_dominated_rungs=False, **override)
            m.CALC_CONFIG.prune_dominated_combos = True
            m.CALC_CONFIG.prune_dominated_rungs = True
            bad = (stats["key"] + stats["cost"] + stats["gross"]
                   + stats["payload"] + stats["flown"])
            blind = stats["rungs"] == 0 or stats["planted"] == 0
            blind |= stats["flown_held"] == 0 or stats["planted_flown"] == 0
            # Rust mode: the rungs only the hook sees must be able to fail too
            # (a searched cell has a ladder for Rust to price)
            blind |= rust and "search" in name and stats["rust_planted"] == 0
            good = not df.empty and bad == 0 and not blind
            ok &= good
            print(f"  {name:13s} {stats['combos']:6d} combos, "
                  f"{stats['solves']:7d} solves ({stats['key_solves']} key-only), "
                  f"{stats['rungs']:8d} rungs | "
                  f"violations {bad} | planted x{_PLANTED_FLOOR} caught on "
                  f"{stats['planted']} rungs | prunable "
                  f"{100.0 * stats['prunable'] / max(1, stats['combos']):.1f}%"
                  f"{'' if good else '  FAIL'}"
                  + ("  (CHECK COULD NOT FAIL)" if blind else ""))
            print(f"  {name:13s} floor at the payload flown: {stats['flown_held']} "
                  f"solves held | violations {stats['flown']} | planted "
                  f"x{_PLANTED_FLOOR} caught on {stats['planted_flown']}")
            if rust:
                print(f"  {name:13s} Rust ladder:  {stats['rust_rungs']:8d} rungs "
                      f"priced in Rust alone, planted caught on "
                      f"{stats['rust_planted']} of them; "
                      f"{stats['rust_sales']} capped sales made in Rust; "
                      f"{stats['rust_solves']} solves in candidates Rust "
                      f"evaluated whole")
            # calc v1.42.0: the rung ceiling.  Only a searched cell has a
            # ladder, so only a searched cell can be blind to it.
            searched = "search" in name
            rblind = searched and (stats["ladders"] == 0 or stats["sales"] == 0
                                   or stats["planted_ceiling"] == 0)
            rgood = stats["ceiling"] == 0 and not rblind
            ok &= rgood
            print(f"  {name:13s} rung ceiling: {stats['ladders']:7d} ladders, "
                  f"{stats['sales']:8d} capped sales | violations "
                  f"{stats['ceiling']} | planted /{_PLANTED_FLOOR} caught on "
                  f"{stats['planted_ceiling']} sales"
                  f"{'' if rgood else '  FAIL'}"
                  + ("  (CHECK COULD NOT FAIL)" if rblind else ""))
            if report is not None:
                report[name] = dict(stats, ok=int(good and rgood))
    finally:
        if rust:
            calc._ES_LADDER_HOOK = orig_hook
            calc._ES_SALE_HOOK = orig_sale_hook
            calc._ES_FRAME_HOOK = orig_frame_hook
        calc.evaluate_combo, calc._mission_cost_tail = orig_ec, orig_tail
        calc._evaluate_combo_at_ratio, calc.evaluate_asteroid = orig_solve, orig_ea
        calc._rung_gross_ceiling, calc.optimal_payload_mix = orig_ceil, orig_knap
        calc._capped_sale_value = orig_capped
    return ok


def check_parallel(m, names: List[str], workers: int = 8) -> bool:
    """Serial and parallel must be byte-identical.

    Required after any change to the search, and the check that catches a worker
    seeing different reference data from its parent -- module-level memos are
    PER PROCESS, and several are attached to the propellant and vehicle dicts
    that get pickled across the boundary.

    More workers is not always faster.  On a small cap the full catalog load
    and ~1.1 s per-worker startup dominate, and 8 workers regularly comes out
    SLOWER than serial.  The hash is what this check is for; the wall clock is
    not a result.
    """
    ok = True
    for name in names:
        t0 = time.perf_counter(); a = run_cell(m, name, workers=1)
        ta = time.perf_counter() - t0
        t0 = time.perf_counter(); b = run_cell(m, name, workers=workers)
        tb = time.perf_counter() - t0
        h1, h2 = cell_hash(a), cell_hash(b)
        good = h1 == h2
        ok &= good
        print(f"  {name:13s} serial {ta:6.1f}s | {workers}w {tb:6.1f}s | "
              f"{len(a):4d} rows | {h1} {'MATCH' if good else 'DIFFER'}")
    return ok


# -----------------------------------------------------------------------------
# BASELINE
# -----------------------------------------------------------------------------
# The paths whose content decides what a cell comes out as.  A baseline
# captured while any of these was modified may already contain the change it
# is supposed to predate, which is how check 1 comes to verify a change against
# itself and report MATCH.  Docs, harnesses and campaign scripts are NOT here:
# they cannot move a number, and failing on them would be the cry-wolf shape
# this repo records twice.
MODEL_PATHS = ("modules", "master.py")


def _provenance() -> Dict[str, Any]:
    """What tree this baseline was taken on, recorded at capture time.

    `cmd_baseline` cannot fail and says so, but it can WRITE DOWN enough for
    `cmd_check` to fail later, which is the only point at which the question
    matters.  Nothing is derived at check time: a baseline is compared against
    the tree it was taken on, not the tree reading it.

    `samebytes.provenance.git_state` asks, through `git diff` and never `git
    status` (LESSONS.md's "Google Drive makes the tree look dirty": `status`
    condemns files it never read).  `dirty_model` is its `dirty`, under the
    name every index.json already carries: None when git could not answer, []
    when it answered "clean", never one read as the other.
    """
    state = _sb_provenance.git_state(REPO, MODEL_PATHS)
    return {"sha": state["sha"], "branch": state["branch"],
            "dirty_model": state["dirty"]}


def _environment() -> Dict[str, Any]:
    """What interpreter and float-reaching libraries this baseline was built by.

    Until 2026-10-25 nothing recorded it, and requirements-lock.txt went seven
    weeks naming the other machine's environment while every baseline was being
    taken on this one; finding out which had produced them took a measurement.
    `samebytes.provenance.environment`: python, system, machine, host, numpy,
    pandas and pyarrow, the libraries the lock calls float-reaching.
    """
    return _sb_provenance.environment()


def report_provenance(index: Dict[str, Any], allow_dirty: bool) -> bool:
    """Print where a baseline came from; False when it cannot support check 1.

    THE FAILURE THIS CATCHES.  `cmd_baseline`'s own docstring says to run it on
    a clean tree BEFORE the first edit, because "a baseline captured afterwards
    verifies a change against itself".  That was a documented discipline with
    nothing behind it, and its failure is silent in the worst way: check 1
    prints MATCH on all four cells and the release note then argues from a
    hash that compared the change to itself.

    Three outcomes, kept distinct, as `_runtime.install()`'s pin guard keeps
    its own apart.  A baseline written before this field existed has no
    provenance and is reported as such rather than assumed good; a clean one is
    named; a baseline taken over a modified model path FAILS, and `--allow-
    dirty-baseline` is the escape for the case where the edit was unrelated.
    """
    meta = index.get("_meta", {})
    env = meta.get("environment")
    if env:
        print("  built by     python %s, numpy %s, pandas %s, pyarrow %s on %s"
              % tuple(env.get(k) for k in ("python", "numpy", "pandas",
                                           "pyarrow", "host")))
    if "provenance" not in meta:
        print("  provenance   not recorded (baseline predates this field)")
        return True
    prov = meta["provenance"] or {}
    sha, branch = prov.get("sha"), prov.get("branch")
    where = "%s (%s)" % (sha[:12], branch) if sha else "unknown commit"
    dirty = prov.get("dirty_model")
    if dirty is None:
        print("  provenance   %s, tree state unknown (git could not answer)"
              % where)
        return True
    if not dirty:
        print("  provenance   %s, model paths clean" % where)
        return True
    print("  provenance   %s, and %d MODEL PATH(S) WERE MODIFIED when it was "
          "taken:" % (where, len(dirty)))
    for f in dirty[:8]:
        print("                 %s" % f)
    if len(dirty) > 8:
        print("                 ... and %d more" % (len(dirty) - 8))
    if allow_dirty:
        print("  provenance   --allow-dirty-baseline given; continuing")
        return True
    print("  *** THIS BASELINE MAY ALREADY CONTAIN THE CHANGE IT PREDATES.")
    print("      Check 1 would be comparing the change against itself, and it")
    print("      would print MATCH. Re-take it on a clean tree:")
    print("          %s verify.py baseline --tag <tag>" % _PY)
    print("      or pass --allow-dirty-baseline if the edit above is unrelated.")
    return False


def baseline_dir(tag: str) -> str:
    """Directory holding one tagged baseline, under .verify/.

    Tagged rather than single, so several can sit side by side: a release is
    checked against the tag it branched from, and `run.bat verify` picks the
    newest on disk rather than defaulting to one that may not exist.
    """
    return os.path.join(REPO, ".verify", f"baseline-{tag}")


def _cell_file(d: str, name: str) -> str:
    """Path of one baselined cell inside a baseline directory.

    `+` becomes `_` because two of the four cell names carry one
    (`raw+search`, `benef+search`) and it is not a portable filename character.
    """
    return os.path.join(d, name.replace("+", "_") + ".csv")


def cmd_baseline(args) -> int:
    """Build each cell and write it, plus an index.json of hashes, under .verify.

    RUN THIS ON A CLEAN TREE, BEFORE THE FIRST EDIT. It is not a check and
    cannot fail; the whole value of the file it writes is that it records what
    the code did before you touched it, so a baseline captured afterwards
    verifies a change against itself. `index.json` also stamps the destination
    and the calc version, which is what lets `check` print
    "calc 1.17.7 -> 1.17.8" rather than comparing two unnamed runs.
    """
    m = load_master()
    d = baseline_dir(args.tag)
    os.makedirs(d, exist_ok=True)
    index: Dict[str, Any] = {}
    print(f"\nBaseline -> {d}\n")
    for name in args.cells:
        t0 = time.perf_counter()
        df = run_cell(m, name)
        text = _csv(df)
        with open(_cell_file(d, name), "w", encoding="utf-8", newline="") as f:
            f.write(text)
        h = cell_hash(df)
        index[name] = {"sha16": h, "rows": int(len(df)),
                       "cap": CELLS[name]["eval_row_cap"]}
        print(f"  {name:13s} {len(df):4d} rows | {h} | "
              f"{time.perf_counter() - t0:5.1f}s")
    index["_meta"] = {"destination": DESTINATION,
                      "calc_version": m.CALC_CONFIG.pipeline_version,
                      # Recorded HERE rather than derived at check time: the
                      # question is what tree this was taken on, and by the
                      # time anything reads it that tree is gone.
                      "provenance": _provenance(),
                      "environment": _environment()}
    with open(os.path.join(d, "index.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, indent=2)
    print(f"\nWrote {len(args.cells)} cells at calc "
          f"{index['_meta']['calc_version']}")
    # Said at capture as well as at check.  A baseline taken over a modified
    # model path is recoverable in the ten seconds after it is written and
    # expensive an hour later, when four cells have already printed MATCH.
    report_provenance(index, allow_dirty=True)
    return 0


def cmd_check(args) -> int:
    """Every check against a baseline, most-important first.

    The count is deliberately not spelled out: this docstring said SIX from
    the day check 7 landed, while `cmd_invariants` ten lines below said "4 to
    7" correctly, so one file disagreed with itself about its own size. Read
    the numbered sections the run prints.

    Check 1 is the one with a prerequisite, and its failure mode is the reason
    this function tracks `unchecked` rather than just `ok`: a cell absent from
    the baseline used to `continue` without touching `ok`, so a run against a
    missing or partial baseline printed hashes, compared NOTHING, and finished
    with ALL CHECKS PASSED. It now returns 1 and names the cells. **A check
    that cannot run must never say it passed.**

    Checks 2 and 3 are the slow half and are what `--skip prune parallel`
    turns off for the ~5 minute loop; 4 to 8 need no baseline and are also
    available on their own as `invariants`.

    The working-tree guard in `main()` runs before any of them and is not
    numbered, because it is a precondition rather than a check on the model:
    it asks whether this disk is serving what git holds. See tree_check.py.
    """
    import pandas as pd

    m = load_master()
    d = baseline_dir(args.tag)
    index: Dict[str, Any] = {}
    if os.path.isfile(os.path.join(d, "index.json")):
        with open(os.path.join(d, "index.json"), encoding="utf-8") as f:
            index = json.load(f)
    else:
        print(f"\n(no baseline at {d} -- check 1 will only report hashes)")

    ok = True
    # Cells check 1 could not compare. Tracked, because "not in baseline" used
    # to `continue` without touching `ok` -- so a check run against a missing
    # or partial baseline printed hashes, compared nothing, and finished with
    # ALL CHECKS PASSED. A verification that cannot run must never report that
    # it passed; that is worse than not running it at all.
    unchecked: List[str] = []
    frames: Dict[str, Any] = {}

    was = index.get("_meta", {}).get("calc_version", "?")
    print(f"\n1. BIT-IDENTITY vs baseline "
          f"(calc {was} -> {m.CALC_CONFIG.pipeline_version})")
    # Tracked separately from `ok` and reported beside `unchecked` below,
    # because it is the same kind of finding: not "a number moved" but "check 1
    # could not answer the question it appears to have answered".
    trustworthy = True
    if index:
        trustworthy = report_provenance(index, args.allow_dirty_baseline)
    for name in args.cells:
        df = run_cell(m, name)
        frames[name] = df
        h = cell_hash(df)
        if name not in index:
            print(f"  {name:13s} {len(df):4d} rows | {h} | NOT COMPARED "
                  f"(absent from baseline)")
            unchecked.append(name)
            continue
        old = _read_baseline(pd, _cell_file(d, name))
        same, total, diff = column_diff(_comparable(df), old)
        good = (h == index[name]["sha16"]) and not diff
        ok &= good
        print(f"  {name:13s} {same}/{total} identical | {h} | "
              f"{'MATCH' if good else 'DIFFER ' + ','.join(diff[:4])}")
        extra = shared_line(df, old, index[name]["sha16"])
        if extra:
            print(f"  {'':13s} {extra}")

    print("\n2. PRUNE ON vs OFF")
    if "prune" in args.skip:
        print("  (skipped)")
    else:
        ok &= check_prune(m, args.cells, already=frames)

    print("\n3. SERIAL vs PARALLEL")
    if "parallel" in args.skip:
        print("  (skipped)")
    else:
        searched = [c for c in args.cells if "search" in c]
        ok &= check_parallel(m, searched or args.cells[:1])

    print("\n4. MASS LEDGER")
    ok &= check_mass_ledger(m, frames)

    print("\n5. NEVER-WORSE")
    ok &= check_never_worse(m)

    print("\n6. STAGE 2 TABLES")
    ok &= check_stage2(m)

    # v1.21.2: check 7 used to run ONLY from `verify.py invariants`, so the
    # command every release is argued from -- this one -- never ran the market
    # ceiling invariant at all.  Nothing hid it; it was simply not in the list,
    # and the one release note that quotes a check 7 result got it by running
    # the other subcommand by hand.  Same shape as this repo's other
    # never-ran-at-all checks: the output looked complete because the numbering
    # stopped where the list did.
    print("\n7. MARKET CEILINGS")
    ok &= check_market_cap(m)
    print("\n8. BOUNDS (combo calc v1.41.0, rung calc v1.42.0)")
    ok &= check_bound(m, args.cells)

    if unchecked:
        print("\n*** NOT VERIFIED: check 1 compared nothing for %s."
              % ", ".join(unchecked))
        print("    Build a baseline on a CLEAN tree BEFORE editing:")
        print("        %s verify.py baseline --tag %s" % (_PY, args.tag))
        return 1
    if not trustworthy:
        print("\n*** NOT VERIFIED: the baseline was taken over a modified "
              "model path, so check 1 cannot mean what it says. See above.")
        return 1
    if not ok:
        print("\n*** FAILURES ABOVE ***")
        return 1
    # A skipped check is not a passed one, and this line is the one people
    # quote.  It printed ALL CHECKS PASSED under `--skip prune parallel` too,
    # beside two checks that never ran; the exit code stays 0 so the fast loop
    # is still usable, and the verdict says what it did not cover.
    skipped = {"prune": "2", "parallel": "3"}
    missed = [skipped[s] for s in ("prune", "parallel") if s in args.skip]
    if missed:
        print("\nALL CHECKS RUN PASSED -- check%s %s SKIPPED (--skip %s); "
              "drop --skip before a release"
              % ("s" if len(missed) > 1 else "", " and ".join(missed),
                 " ".join(s for s in ("prune", "parallel") if s in args.skip)))
    else:
        print("\nALL CHECKS PASSED")
    return 0


def cmd_invariants(args) -> int:
    """Checks 4 to 8 only -- no baseline needed, so this runs on any tree."""
    m = load_master()
    frames = {name: run_cell(m, name) for name in args.cells}
    print("\n4. MASS LEDGER")
    ok = check_mass_ledger(m, frames)
    print("\n5. NEVER-WORSE")
    ok &= check_never_worse(m)
    print("\n6. STAGE 2 TABLES")
    ok &= check_stage2(m)
    print("\n7. MARKET CEILINGS (calc v1.21.0)")
    ok &= check_market_cap(m)
    print("\n8. BOUNDS (combo calc v1.41.0, rung calc v1.42.0)")
    ok &= check_bound(m, args.cells)
    print("\n" + ("OK" if ok else "*** FAILURES ABOVE ***"))
    return 0 if ok else 1


def main(argv: Optional[List[str]] = None) -> int:
    """Dispatch `baseline` / `check` / `invariants`; returns the exit code.

    `--cells` and `--skip` exist for the edit loop rather than for a release:
    a release runs everything, and a verification you will not run is worse
    than a slow one.
    """
    p = argparse.ArgumentParser(
        description="Release verification harness (see the module docstring).")
    p.add_argument("command", choices=("baseline", "check", "invariants"))
    p.add_argument("--tag", default="head",
                   help="baseline name under .verify/ (default: head)")
    p.add_argument("--cells", nargs="+", default=list(CELLS),
                   choices=list(CELLS), metavar="CELL",
                   help="subset of: " + ", ".join(CELLS))
    p.add_argument("--skip", nargs="*", default=[], choices=("prune", "parallel"),
                   help="checks to skip while iterating")
    # The escape, and it is deliberately not a `--skip` value: those turn off a
    # check that would otherwise run, where this asserts something about the
    # baseline that the harness cannot see for itself -- that the model paths
    # modified when it was taken are unrelated to the change being verified.
    # Only the person who made the edit knows that, so it has to be said out
    # loud rather than defaulted.
    p.add_argument("--allow-dirty-baseline", action="store_true",
                   help="proceed even though the baseline was captured over a "
                        "modified modules/ or master.py (say so only if "
                        "that edit is unrelated to what you are verifying)")
    args = p.parse_args(argv)

    # Before any of the three, and it gates ALL of them including `baseline`:
    # a baseline captured off a tree that is not serving what git holds is a
    # poisoned reference that every later `check` is measured against, which is
    # the most expensive version of this failure rather than the cheapest.
    # It costs about half a second for the whole tree.  See tree_check.py.
    if not tree_check.assert_tree():
        print("")
        print("*** NOT VERIFIED *** - the working tree is not what "
              "git holds")
        return 1

    return {"baseline": cmd_baseline,
            "check": cmd_check,
            "invariants": cmd_invariants}[args.command](args)


if __name__ == "__main__":
    # The guard is load-bearing: check 3 starts a process pool, and on Windows a
    # worker rebuilds the parent by importing __main__.
    raise SystemExit(main())
