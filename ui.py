# -*- coding: utf-8 -*-
"""Streamlit front end for the asteroid profitability pipeline.

    pip install -r requirements-ui.txt
    py -m streamlit run ui.py

Three things it does:

    Configure   every field of all four config dataclasses, introspected at
                runtime so a new field appears without editing this file, with
                the module's own explanatory comment attached as help text.
    Run         any subset of the four stages, reusing the CSVs already on disk
                for the stages you skip. Stage 1 installs the pinned catalog
                release (a download the first time, a checksum after) and a full
                Stage 4 runs 12 min to 1.6 h depending on two flags (see below),
                so re-running Stage 4 alone against a cached catalog is the
                normal working loop.
    Inspect     the profitability catalog ranked by cost/revenue, charted, and
                drilled into one asteroid at a time (the spaceview package).

DELIBERATELY NOT IN `modules/`, which holds the four stage modules and nothing
else. This is a consumer of `master.py`, not a part of it.

ON THE THREE PRESETS. `run_pipeline.PRESETS` and `run_pipeline.apply_preset`
are imported rather than restated, so the "Quick sample" button here and
`run.bat quick` are the same run by construction. Importing that module is
side-effect free apart from its stdout reconfiguration; it does not import
master, and its own run is behind an `if __name__` guard.

ON MUTATING CONFIG INSTANCES. CLAUDE.md says to edit a field's default inside
the dataclass rather than mutating the instance, because mutation defeats having
one editable source of truth. A UI is the exception the MasterConfig docstring
already carves out: it documents setting a sub-config field on `MASTER_CONFIG`
as the supported way to drive the orchestrator. What the UI must not do is let the
two `delivery_destination` copies drift apart, so it renders one control and
writes it through the `MASTER_CONFIG.delivery_destination` property, which sets
both. Every run also drops a `ui_run_config.json` beside the outputs recording
exactly what produced them.
"""

from __future__ import annotations

import contextlib
import csv
import dataclasses
import inspect
import io
import json
import os
import re
import time
import traceback
from collections import deque
from datetime import datetime
from typing import Any, Dict, List, Optional, Sequence, Tuple

import pandas as pd
import streamlit as st

import run_pipeline
import run_times
import ui_meta
from ui_meta import FieldSpec
from spacemission import ready

# The Results page: spaceview, at the tag requirements-ui.txt pins.
ui_meta.have_installed("spaceview")
from spaceview.page import page as results_page  # noqa: E402

st.set_page_config(
    page_title="Asteroid pipeline",
    page_icon="🪐",
    layout="wide",
    initial_sidebar_state="expanded",
)

if "width" not in inspect.signature(st.altair_chart).parameters:
    st.error("This dashboard needs a newer Streamlit than %s. Close it, run "
             "`pip install -r requirements-ui.txt`, and start it again." % st.__version__)
    st.stop()

RUN_CONFIG_FILENAME = "ui_run_config.json"
NA = "n/a"

# The two sections, named once. They used to be matched with
# `page.endswith("Configure")`, i.e. on the tail of a string carrying a leading
# emoji and two spaces, which is a comparison that breaks the moment anyone
# edits the label.
PAGE_CONFIGURE = "Configure"
PAGE_RESULTS = "Results"
PAGES = [PAGE_CONFIGURE, PAGE_RESULTS]


# ═════════════════════════════════════════════════════════════════════════════
# PIPELINE IMPORT
# ═════════════════════════════════════════════════════════════════════════════

@st.cache_resource(show_spinner="Importing master.py …")
def load_pipeline():
    """Import master.py once per Streamlit session.

    Importing is side-effect free by design, since master.py guards its auto-run
    on `__name__ == "__main__"`, but it does print an installation banner and
    build the config singletons, so that output is swallowed here.
    """
    with contextlib.redirect_stdout(io.StringIO()):
        import master  # noqa: PLC0415  (deliberately late and cached)
    return master


try:
    master = load_pipeline()
except Exception as exc:                                   # pragma: no cover
    st.error(f"Could not import `master.py`: {exc}")
    st.code(traceback.format_exc())
    st.stop()

MASTER = master.MASTER_CONFIG

CONFIG_OBJECTS: Dict[str, Any] = {
    "catalog":   MASTER.catalog,
    "mineral":   MASTER.mineral,
    "transport": MASTER.transport,
    "calc":      MASTER.calc,
}

DESTINATIONS = sorted(master.DELIVERY_DESTINATIONS)

BUILDERS = {
    "catalog":   master.build_asteroid_catalog,
    "mineral":   master.build_mineral_value_catalog,
    "transport": master.build_transportation_catalog,
    "calc":      master.build_profitability_catalog,
}


@st.cache_data(show_spinner=False)
def field_specs() -> Dict[str, List[FieldSpec]]:
    """Introspect the four configs once; the dataclasses do not change at runtime.

    `market_model`'s legal values come from `master.MARKET_MODELS` rather than
    from a list in `ui_meta`, which scrapes module sources as text and must not
    import master. Add a market model in `calc.py` and the dropdown follows;
    spelling the four values out in the UI would be the second copy this repo
    keeps finding drifted.
    """
    runtime = {"market_model": list(getattr(master, "MARKET_MODELS", ()))}
    return {key: ui_meta.build_field_specs(obj, key, runtime)
            for key, obj in CONFIG_OBJECTS.items()}


SPECS = field_specs()
SPEC_INDEX: Dict[str, FieldSpec] = {
    f"{s.section_key}::{s.name}": s
    for specs in SPECS.values() for s in specs
}


# ═════════════════════════════════════════════════════════════════════════════
# STAGES
# ═════════════════════════════════════════════════════════════════════════════

@dataclasses.dataclass(frozen=True)
class Stage:
    """One pipeline stage as the UI sees it: its config key, number and blurb.

    `key` is the name of the sub-config on `MASTER_CONFIG`, so it is also what
    `ui_meta` keys its field specs by; the four Stage objects are the only place
    the UI states the stage order, and everything else derives from them.
    """

    key: str
    number: int
    label: str
    blurb: str

    def outputs(self) -> List[str]:
        """Files this stage writes, absolute, in the current output dir."""
        out = MASTER.output_dir
        if self.key == "catalog":
            # Two files where the catalog keeps its compositions apart.
            return [path for _setting, path, stage in ready.inputs(MASTER.calc)
                    if stage == 1]
        if self.key == "mineral":
            return [os.path.join(out, MASTER.mineral.catalog_filename)]
        if self.key == "transport":
            sub = os.path.join(out, MASTER.transport.subdir)
            return [os.path.join(sub, name) for name in (
                "launch_vehicles.csv", "propellants.csv",
                "delta_v_segments.csv", "operational_costs.csv",
                "storage_systems.csv")]
        return [os.path.join(out, MASTER.calc.output_filename)]

    def cache_status(self) -> Optional[Tuple[float, float]]:
        """(age_seconds, size_mb) if every output exists, else None."""
        paths = self.outputs()
        if not all(os.path.exists(p) for p in paths):
            return None
        newest = max(os.path.getmtime(p) for p in paths)
        return time.time() - newest, sum(os.path.getsize(p) for p in paths) / 1e6


def _cell_time(beneficiated, searched):
    """One measured cislunar cell as "12 min" or "1.6 h".

    ⚠️  DERIVED, NOT TYPED.  These four numbers were hand-written into five
    files at once and went stale together, and `MEASURED_CELL_SECONDS` in
    run_times.py is the single place they live now.  `_SECONDS_PER_ROW` further down
    this file already reads them; this blurb did not, which made ui.py the one
    file that both derived them and restated them.  Re-measure there and the
    sidebar moves with it.
    """
    seconds = run_times.MEASURED_CELL_SECONDS[(beneficiated, searched)]
    if seconds < 3600:
        return "%d min" % round(seconds / 60.0)
    return "%.1f h" % (seconds / 3600.0)


# The per-cell span between cislunar and the OTHER destinations, on the default
# cell, derived from `MEASURED_DEST_SECONDS` in run_times.py.
#
# 🚨  THIS WAS THE LAST HAND-TYPED RATIO IN THE PROJECT AND IT WAS ALSO WRONG.
# It read `(2.2, 3.0)` -- earth_surface and mars_orbit against cislunar -- under
# a sentence calling cislunar "the CHEAPEST destination" and the span a range
# "the others run longer".  `lunar_surface` runs the default cell in 7,253 s
# against cislunar's 9,878, so the low end of the real span is **0.73x**: the
# others do not all run longer, and one of the seven runs faster on all four
# cells.  The comment here used to say "if that table is ever machine-read,
# derive it"; it is machine-read now, so this derives.
# Read from run_times, like `_cell_time` and `_SECONDS_PER_ROW`: one
# definition with several readers is the whole point, and a private copy of the
# span here would be the second copy of exactly the table this replaced.
_DEST_LO, _DEST_HI = run_times.dest_cost_span(True, True)   # the default cell
# Counted rather than typed, and the destinations never run named: the picker
# offers every destination, and `gto` has no measured cell to quote.
_N_MEASURED = len(run_times.MEASURED_DEST_SECONDS)
_UNMEASURED = [d for d in master.DELIVERY_DESTINATIONS
               if d not in run_times.MEASURED_DEST_SECONDS]


STAGES = [
    Stage("catalog",   1, "Asteroid catalog",
          "Installs the pinned AsteroidCatalog release (JPL SBDB, SsODNet, "
          "NEOWISE and MP3C, merged and gated upstream): a ~140 MB download, "
          "sha256-checked, and nothing at all once that release is installed."),
    Stage("mineral",   2, "Mineral value",
          "Installs the pinned spacevalue price release's table FOR THE "
          "CHOSEN DESTINATION: recorded quotes, sha256-checked, and no "
          "download once the release is cached. Must be re-run whenever the "
          "destination changes."),
    Stage("transport", 3, "Transportation",
          "Launch vehicles, propellants (with storage class and tankage), Δv "
          "segments, ops costs, storage systems. Reference tables: fast, and "
          "rarely needs re-running, but it MUST be re-run after a v1.9.0 "
          "upgrade, or Stage 4 reads a propellants.csv with no tankage "
          "columns and silently flies every tank for free."),
    Stage("calc",      4, "Profitability",
          "The headline output, and the only stage whose runtime you choose. "
          "Measured on the full 1.58 M-row catalog at cislunar, 12 workers, "
          "calc %s: %s raw at N = 1, "
          "%s with optimise_programme_scale, %s with use_beneficiation, and "
          "%s with both, and both of those flags DEFAULT ON as of calc "
          "v1.17.0, so budget for the %s unless you turn one off. Destination "
          "changes that: the other %d measured destinations span %.2f-%.2fx "
          "cislunar on that cell (%s is FASTER, %s dearest), so the default "
          "elsewhere runs %.1f-%.1f h%s. Seconds with eval_row_cap set low. "
          "That span is the %d-destination campaign at calc %s, the only "
          "measurement of every destination at one release: read it as the "
          "shape of the difference, and re-measure before trusting a level "
          "at a newer release."
          % (run_times.MEASURED_CELL_CALC,
             _cell_time(False, False), _cell_time(False, True),
             _cell_time(True, False), _cell_time(True, True),
             _cell_time(True, True),
             _N_MEASURED - 1,
             _DEST_LO[0], _DEST_HI[0], _DEST_LO[1], _DEST_HI[1],
             run_times.MEASURED_CELL_SECONDS[(True, True)] * _DEST_LO[0] / 3600.0,
             run_times.MEASURED_CELL_SECONDS[(True, True)] * _DEST_HI[0] / 3600.0,
             (" (%s: never run on the full catalog, so no figure)"
              % ", ".join(_UNMEASURED)) if _UNMEASURED else "",
             _N_MEASURED, run_times.MEASURED_DEST_CALC)),
]


def cached_mineral_destination() -> Optional[str]:
    """Destination stamped into the mineral catalog already on disk.

    This is the guard that matters most for cached reuse: skipping Stage 2 after
    changing the destination pairs (say) cislunar prices with a Utah re-entry.
    Stage 4's own `destination_check()` catches it and shouts into the log, but
    by then you have paid for the run.
    """
    try:
        return ready.priced_for(MASTER.calc)
    except (OSError, ValueError, csv.Error):    # none there, or not a table
        return None


# ═════════════════════════════════════════════════════════════════════════════
# CONFIG WIDGETS
# ═════════════════════════════════════════════════════════════════════════════

def _help_for(spec: FieldSpec) -> str:
    """Tooltip for one config field: its name, then the module's own comment.

    The comment is scraped rather than paraphrased, on purpose. The premise of
    this repo is that a number without its reasoning attached gets "fixed" by
    the next person, so the dial shows the reasoning that is already next to the
    default in the source. A field with no comment says so, which is what
    `verify_docs.py` check 8 exists to prevent.
    """
    return f"`{spec.name}`\n\n{spec.help or 'No comment in the module source.'}"


def _seed(spec: FieldSpec) -> Any:
    """Ensure st.session_state[spec.key] holds a valid, correctly typed value.

    The widget key IS the storage key. Streamlit owns that slot and raises if
    anything writes to it after the widget exists, so the value is seeded before
    the widget is created and never assigned afterwards. That also means each
    field may be rendered exactly ONCE per run, because a duplicate key is an
    error, which is why a curated field appears as a live control on the Common
    tab and as a read-only mirror on its module tab.
    """
    key = spec.key
    if key not in st.session_state:
        st.session_state[key] = getattr(
            CONFIG_OBJECTS[spec.section_key], spec.name, spec.default)

    value = st.session_state[key]

    # Coerce to the type the widget will demand, so a float field seeded with an
    # int, or a stale value now outside its bounds, cannot blow up number_input.
    if spec.kind == "bool":
        st.session_state[key] = bool(value)
    elif spec.kind in ("int", "float") and spec.bounds:
        lo, hi, _ = spec.bounds
        cast = int if spec.kind == "int" else float
        st.session_state[key] = cast(min(max(cast(value or 0), lo), hi))
    elif spec.kind == "list":
        st.session_state[key] = list(value) if value else []
    elif spec.kind == "str" and value is None:
        st.session_state[key] = ""

    return st.session_state[key]


def render_field(spec: FieldSpec) -> None:
    """Render one config field as a live widget bound to st.session_state[spec.key]."""
    label = spec.name.replace("_", " ")
    help_text = _help_for(spec)

    if spec.kind == "readonly":
        # No _seed(): nothing reads these back, so claiming the session slot
        # would only risk colliding with a future live widget of the same name.
        current = getattr(CONFIG_OBJECTS[spec.section_key], spec.name, spec.default)
        st.text_input(label, value=str(current), disabled=True,
                      key=f"ro::{spec.key}", help=help_text)
        return

    value = _seed(spec)

    if spec.kind == "bool":
        st.checkbox(label, key=spec.key, help=help_text)

    elif spec.kind == "choice":
        options = spec.choices or []
        if not options:
            st.text_input(label, key=spec.key, help=help_text)
            return
        if value not in options:
            st.session_state[spec.key] = options[0]
        st.selectbox(label, options, key=spec.key, help=help_text)

    elif spec.kind == "list":
        # Anything already selected but absent from the discovered options (a
        # vehicle from a catalog not yet rebuilt, say) stays selectable.
        options = _list_options(spec.name)
        options = options + [c for c in value if c not in options]
        st.multiselect(label, options, key=spec.key,
                       help=help_text + "\n\nEmpty = no filter (all).")

    elif spec.kind in ("int", "float") and spec.bounds:
        lo, hi, step = spec.bounds
        cast = int if spec.kind == "int" else float
        st.number_input(
            label, min_value=cast(lo), max_value=cast(hi),
            step=cast(max(step, 1)) if spec.kind == "int" else float(step),
            format=None if spec.kind == "int" else "%.4f",
            key=spec.key, help=help_text)

    elif spec.kind in ("int", "float"):
        st.number_input(label, key=spec.key, help=help_text)

    else:
        st.text_input(label, key=spec.key, help=help_text,
                      type="password" if spec.secret else "default")


def render_mirror(spec: FieldSpec) -> None:
    """Read-only view of a curated field whose live control is on the Common tab.

    Keeps every field discoverable on its own module tab without instantiating a
    second widget for the same key. Reads only, never `_seed()`: the live widget
    already owns this session key, and Streamlit forbids writing to a key after
    its widget exists.
    """
    value = st.session_state.get(
        spec.key, getattr(CONFIG_OBJECTS[spec.section_key], spec.name, spec.default))
    shown = ", ".join(value) if isinstance(value, list) else str(value)
    st.text_input(spec.name.replace("_", " "), value=shown or "(all)",
                  disabled=True, key=f"mirror::{spec.key}",
                  help=f"{_help_for(spec)}\n\n**Set on the ⭐ Common tab.**")


@st.cache_data(show_spinner=False)
def _read_name_column(path: str, mtime: float) -> List[str]:
    """Sorted unique values of a reference CSV's name column, for a multiselect.

    `mtime` is not used in the body: it is part of the CACHE KEY, so editing the
    CSV on disk invalidates the cached list instead of serving a stale one for
    the life of the session. Returns [] on any failure, because a missing
    reference file should leave the picker empty rather than break the page.
    """
    try:
        df = pd.read_csv(path)
    except Exception:
        return []
    for col in ("name", "vehicle", "propellant"):
        if col in df.columns:
            return sorted(df[col].dropna().astype(str).unique().tolist())
    return []


def _list_options(name: str) -> List[str]:
    """Legal values for candidate_vehicles / candidate_propellants, if built."""
    filename = {"candidate_vehicles": "launch_vehicles.csv",
                "candidate_propellants": "propellants.csv"}.get(name)
    if not filename:
        return []
    path = os.path.join(MASTER.output_dir, MASTER.transport.subdir, filename)
    if not os.path.exists(path):
        return []
    return _read_name_column(path, os.path.getmtime(path))


def apply_config() -> List[str]:
    """Push session values onto the live config objects. Returns a change log."""
    changes: List[str] = []

    for section, specs in SPECS.items():
        target = CONFIG_OBJECTS[section]
        for spec in specs:
            if spec.kind == "readonly" or spec.key not in st.session_state:
                continue
            new = st.session_state[spec.key]
            # An empty multiselect means "no filter", which the config spells
            # None, not []: candidate_combos() reads None as "every vehicle".
            if spec.kind == "list" and not new:
                new = None
            old = getattr(target, spec.name, None)
            if old != new:
                changes.append(f"{section}.{spec.name}: {old!r} -> {new!r}")
            setattr(target, spec.name, new)

    # The destination is written LAST and through the master property, so it
    # cannot be left disagreeing between Stage 2 and Stage 4 by an ordinary
    # field write above.
    dest = st.session_state.get("destination", MASTER.delivery_destination)
    if MASTER.delivery_destination != dest:
        changes.append(
            f"delivery_destination: {MASTER.delivery_destination!r} -> {dest!r}")
    MASTER.delivery_destination = dest

    # apply() re-pushes output_dir into every sub-config and re-asserts the
    # destination across Stages 2 and 4.
    MASTER.apply()
    return changes


def effective(section: str, name: str) -> Any:
    """What a run started right now would use for one config field.

    Session state is the truth for anything the user has touched, because
    `apply_config()` does not push it onto the config objects until the run
    starts. Reading the config object alone made the sidebar summary contradict
    the Configure page the moment anyone edited a dial.
    """
    spec = SPEC_INDEX.get(f"{section}::{name}")
    if spec is not None and spec.key in st.session_state:
        return st.session_state[spec.key]
    return getattr(CONFIG_OBJECTS[section], name, None)


PRESET_LABELS = {
    "quick":    "Quick sample",
    "standard": "Standard",
    "full":     "Full run",
}


def preset_summary(name: str) -> str:
    """One line describing what a preset actually sets, read off run_pipeline.

    Built from the settings dict rather than from `blurb`, because the blurb is
    prose written for a `--help` epilog and this has to fit under a button.
    """
    s = run_pipeline.PRESETS[name]
    rows = "every row" if not s["rows"] else f"{s['rows']:,} rows"
    ore = "run-of-mine ore" if s["raw"] else "beneficiated"
    prog = "programme search" if s["search"] else "single mission"
    own = "rig, burn and load searched" if s["mission"] else "one rig and burn time"
    return f"{rows}, {ore}, {prog}, {own}"


def apply_run_preset(name: str) -> None:
    """Set the run-size dials to one of run_pipeline's three presets.

    Deliberately NOT called `apply_preset`: `run_pipeline.apply_preset` is the
    one that defines what a preset means, this one is the UI wrapper that also
    reconciles session state, and two functions of one name reading each other
    is how a reader ends up sure the mapping lives here.

    Runs at the TOP of a script run for the same reason `reset_config` does:
    it clears session keys, and a key Streamlit has already bound to a live
    widget is exactly the write it forbids. The sidebar button sets a flag and
    reruns.

    Which session keys to clear is DERIVED, by snapshotting every introspected
    field before and after and dropping the ones that moved, rather than by
    listing the fields `run_pipeline.apply_preset` happens to write today.
    Another field added there would otherwise be written onto the config and
    then immediately overwritten from a stale session value, which is a silent
    wrong answer rather than an error.
    """
    settings = dict(run_pipeline.PRESETS[name])
    settings.pop("blurb", None)

    before = {spec.key: getattr(CONFIG_OBJECTS[spec.section_key], spec.name, None)
              for specs in SPECS.values() for spec in specs}
    run_pipeline.apply_preset(MASTER, settings)

    for specs in SPECS.values():
        for spec in specs:
            now = getattr(CONFIG_OBJECTS[spec.section_key], spec.name, None)
            if now != before[spec.key]:
                st.session_state.pop(spec.key, None)
    MASTER.apply()


def reset_config() -> None:
    """Restore the dataclass defaults and drop every session override.

    Runs at the TOP of a script run, before any widget exists, because deleting
    a key Streamlit has already bound to a live widget is exactly the write it
    forbids. The sidebar button therefore sets a flag and reruns rather than
    resetting in place.
    """
    for section, specs in SPECS.items():
        defaults = {f.name: f.default
                    for f in dataclasses.fields(type(CONFIG_OBJECTS[section]))}
        for spec in specs:
            st.session_state.pop(spec.key, None)
            default = defaults.get(spec.name, dataclasses.MISSING)
            if default is not dataclasses.MISSING:
                setattr(CONFIG_OBJECTS[section], spec.name, default)
    st.session_state.pop("destination", None)
    MASTER.apply()


# ═════════════════════════════════════════════════════════════════════════════
# RUN EXECUTION
# ═════════════════════════════════════════════════════════════════════════════

def _fmt_duration(seconds: float) -> str:
    """Compact human duration: 12s, 3m 19s, 1h 04m."""
    seconds = max(0.0, float(seconds))
    if seconds < 60:
        return f"{seconds:.0f}s"
    if seconds < 3600:
        return f"{int(seconds // 60)}m {int(seconds % 60):02d}s"
    return f"{int(seconds // 3600)}h {int(seconds % 3600) // 60:02d}m"


def _stage_minutes(key: str) -> float:
    """Prior for how long a stage takes, in minutes.

    Used for the sidebar estimate and for weighting the overall progress bar,
    so the two can never disagree about which stage dominates a run.

    Measured on this repo rather than guessed. The first version charged Stages
    2 and 3 a flat 1.0 and 0.3 minutes when they actually finish in about two
    seconds and half a second, which made the overall bar leap to ~85% while
    Stage 4 was still reporting 25%, and produced an overall ETA that
    contradicted the stage ETA directly beneath it.
    """
    if key == "mineral":
        return 0.04              # ~2 s: a cached release, or eight small tables
    if key == "transport":
        return 0.01              # ~0.5 s: pure reference tables, no network

    # What an uncapped Stage 4 (`eval_row_cap = 0`, "every row") is costed as:
    # the catalog the measured cells below ran over, so a full run's estimate
    # IS the measured wall clock.  This used to be a typed 1_554_321 (JPL's
    # table on 2026-08-08), a second copy of a count `run_times` carries.  Never
    # `or 50_000`: that estimates the largest possible run as the smallest.
    _FULL_ROWS = run_times.MEASURED_CELL_ROWS

    if key == "catalog":
        # Stage 1 installs a pinned release: a download of 140 MB,
        # a decompress and two checksums the first time, and only a checksum
        # and the CSV read after that.  Neither depends on any dial, so this is
        # a flat prior for the cold case; the stage bar corrects it.
        return 1.5

    # Stage 4 is the long pole. `eval_row_cap` is an upper bound rather than a
    # count, so this overestimates when the catalog is smaller than the cap;
    # the stage bar self-corrects the moment the pipeline prints its first
    # "i / n evaluated" and the real n becomes known.
    #
    # 0 means "every row" here too, and against a v1.1.0 catalog that is ~1.55 M
    # rows rather than the 35,000 this used to assume.
    rows = st.session_state.get("cfg::calc::eval_row_cap",
                                MASTER.calc.eval_row_cap) or _FULL_ROWS
    benef = st.session_state.get("cfg::calc::use_beneficiation",
                                 MASTER.calc.use_beneficiation)
    # BOTH axes, because both default ON as of calc v1.17.0 and each costs
    # real time. Omitting the programme search once told the user 2.2 h for the
    # DEFAULT run against the 6.8 h then measured -- 3.1x low, and flatly
    # contradicted by this stage's own blurb four lines of sidebar away, which
    # already carried the right figure. A stale estimate beside a correct
    # sentence is the exact failure CLAUDE.md is written to catch. (Both
    # numbers are calc 1.16.0; the blurb and _SECONDS_PER_ROW now read the
    # measured cells off run_times rather than carrying a figure.)
    search = st.session_state.get("cfg::calc::optimise_programme_scale",
                                  MASTER.calc.optimise_programme_scale)

    # Seconds per row, read straight off `run_times.MEASURED_CELL_SECONDS` --
    # the four cislunar cells at the newest release that measured them
    # (run_times.MEASURED_CELL_CALC; the banner names it when it is behind),
    # not README's campaign table, which is `MEASURED_DEST_SECONDS`.  The two
    # agree about this cell only while one campaign measured both; see the
    # block above the constant.  12 workers, over
    # run_times.MEASURED_CELL_ROWS (the 1,596,882-row catalog those cells were
    # measured on; 1,596,878 of them carry positive mass, a 0.0003% difference
    # that does not matter to an estimate the stage bar replaces within a
    # minute).
    #
    # ⚠️  THIS COMMENT USED TO TABULATE THE FOUR SECONDS ITSELF, at the calc
    # 1.17.7 values (733 / 1,253 / 3,424 / 5,692), and went on doing so after
    # the constant it documents moved to 947 / 2,888 / 4,967 / 9,878.  A
    # comment that restates the values of the dict on the next line is a copy
    # like any other; the current figures are in `MEASURED_CELL_SECONDS` and
    # are deliberately not repeated here.
    #
    # The old pair of rates carried a beneficiated:raw ratio of 3.12x, taken
    # from a stride sample. The older release notes retire it by name -- and
    # THE SAMPLING RULE is precisely about not doing this. These four are
    # measured full runs, so they need no ratio at all.
    #
    # Updated 2026-08-24 from the calc 1.16.0 figures (1,307 / 3,890 / 9,300 /
    # 24,587 s). The previous comment here said this "reads HIGH" because five
    # performance-only releases had landed with no full-catalog run on any of
    # them; the 20-cell campaign supplied one, and they were worth 1.78x to
    # 4.32x -- so the default estimate was reading 4.3x high, not slightly.
    # Read from there rather than restated here. These four numbers used to
    # be typed into five files at once and went stale together; run_times.py's
    # MEASURED_CELL_SECONDS is the one place they live now.
    _CELL_ROWS = run_times.MEASURED_CELL_ROWS
    _SECONDS_PER_ROW = {k: v / _CELL_ROWS
                        for k, v in run_times.MEASURED_CELL_SECONDS.items()}
    # Measured at CISLUNAR, which is the second-cheapest destination to RUN and
    # not the cheapest: in the campaign at calc 1.49.10 `lunar_surface` takes
    # 0.73-0.88x these figures and every other destination 1.20-2.40x, so this
    # prior reads HIGH at lunar_surface and LOW at the other six rather than low
    # everywhere.  It does not try to model that, because it is a prior and the
    # stage bar replaces it with measured progress within the first minute; the
    # span itself is derived by `run_times.dest_cost_span` for the sidebar blurb,
    # where a user actually budgets.
    return rows * _SECONDS_PER_ROW[(bool(benef), bool(search))] / 60.0


# Progress signals the pipeline already emits. These are PARSED rather than
# added, because the pipeline is a library the UI drives and not a UI backend.
# The one exception is calc.py's report interval, which went from 10% to 1% so
# that a bar drawn off it advances more than ten times in twenty minutes.
_COUNT_RE = re.compile(r"([\d,]+)\s*/\s*([\d,]+)\s+evaluated")
_TQDM_PCT_RE = re.compile(r"(\d{1,3})%\|")
# The ASCII banner characters come first: the pipeline's own output is pure
# ASCII, and `#` is what the old full-block rule became. The box-drawing
# characters are kept so an archived log from before that change still
# filters correctly.
_RULE_ONLY_RE = re.compile(r"^[\s=#█▔▁─═*·.+-]*$")


class _RunView:
    """The loading screen: one overall bar, plus a live panel per stage.

    Overall progress is weighted by `_stage_minutes`, so a run that includes
    Stage 1 does not show 25% complete the instant the catalog download starts.
    The weights are priors, and the caption says so; the per-stage bars are the
    ones carrying real measured progress.
    """

    def __init__(self, stages: Sequence[Stage]):
        """Weight each selected stage by its prior duration, then paint at 0%.

        The weights are floored at 0.05 minutes so a stage with no prior cannot
        contribute zero and make the overall bar jump past it.
        """
        self.stages = list(stages)
        self.weights = [max(_stage_minutes(s.key), 0.05) for s in self.stages]
        self.total_weight = sum(self.weights) or 1.0
        self.t_start = time.monotonic()
        self.done_weight = 0.0
        self.index = 0
        self._bar = st.progress(0.0)
        self.paint(0.0)

    def expected_seconds(self) -> float:
        """Prior duration of the stage currently running, in seconds."""
        return self.weights[self.index] * 60.0

    def paint(self, stage_fraction: float,
              stage_eta: Optional[float] = None) -> None:
        """Repaint the overall bar for the running stage's progress.

        The remaining time is COMPOSED (this stage's own estimate, plus the
        priors for stages not yet started) rather than extrapolated from the
        overall fraction. Extrapolating made the overall bar contradict the
        stage bar sitting directly beneath it, because a stage whose prior is
        wrong throws the overall fraction off and the error is then amplified
        by dividing by it. Composing means the headline number is only ever as
        wrong as the stage estimate it is built from.
        """
        stage_fraction = min(max(stage_fraction, 0.0), 1.0)
        frac = min(max((self.done_weight
                        + self.weights[self.index] * stage_fraction)
                       / self.total_weight, 0.0), 1.0)
        elapsed = time.monotonic() - self.t_start

        if stage_eta is None:
            stage_eta = self.expected_seconds() * (1.0 - stage_fraction)
        remaining = stage_eta + sum(self.weights[self.index + 1:]) * 60.0

        bits = [f"**{self.index + 1} of {len(self.stages)}**",
                self.stages[self.index].label,
                f"{_fmt_duration(elapsed)} elapsed",
                f"~{_fmt_duration(remaining)} left"]
        try:
            self._bar.progress(frac, text="  ·  ".join(bits))
        except Exception:
            pass

    def finish_stage(self) -> None:
        """Bank the finished stage's weight and repaint at 0% of the next one."""
        self.done_weight += self.weights[self.index]
        self.paint(0.0)


class ProgressScan:
    """Parses a pipeline stage's console stream into progress state.

    Deliberately free of Streamlit so it can be exercised against real captured
    output without a browser; `_StageMonitor` supplies the rendering.

    The pipeline prints an unindented emoji header when it enters a phase, and
    indented lines beneath it for detail. That indentation alone separates
    "what is happening now" from "what just happened", so the UI needs no table
    of phase names, which would rot the first time a module was reworded.

    Two numeric signals give a determinate bar: Stage 4's "i / n evaluated" and
    tqdm's percentage during the Stage 1 downloads.

    Carriage returns are handled the way a terminal would. tqdm redraws its bar
    with `\\r` and no newline, so only the text after the last `\\r` is real.
    Without that the log becomes one enormous line of superimposed redraws, and
    the pending buffer grows without bound across a 500 MB download.
    """

    def __init__(self, tail_lines: int = 6):
        """Empty scan state. `tail_lines` is how much of the log the UI shows.

        `full` keeps everything for the run log, `tail` is a bounded deque for
        the live view, and `_pending` holds a partial line between `feed` calls.
        """
        self.full: List[str] = []
        self.tail = deque(maxlen=tail_lines)
        self.live = ""               # in-flight tqdm redraw, not yet a log line
        self.phase = ""
        self.done = 0.0
        self.total = 0.0
        self._pending = ""

    def feed(self, text: str) -> None:
        """Absorb a chunk of the stage's stdout. May be a partial line.

        Carriage returns are resolved the way a terminal would: tqdm redraws its
        bar with `\r` and no newline, so only the text after the LAST `\r` is
        real. Without that the log becomes one enormous line of superimposed
        redraws and `_pending` grows without bound across a 500 MB download.
        """
        self._pending += text.replace("\r\n", "\n")
        while "\n" in self._pending:
            line, self._pending = self._pending.split("\n", 1)
            self._record(line.rsplit("\r", 1)[-1])
        if "\r" in self._pending:
            self.live = self._pending = self._pending.rsplit("\r", 1)[-1]
            self._scan(self.live)

    def close(self) -> None:
        """Flush a final line that arrived without a trailing newline."""
        if self._pending.strip():
            self._record(self._pending.rsplit("\r", 1)[-1])
        self._pending = ""

    @property
    def display_lines(self) -> List[str]:
        """The log tail, plus the in-flight tqdm redraw if one is mid-line."""
        return list(self.tail) + ([self.live] if self.live else [])

    @property
    def log(self) -> str:
        """Everything the stage printed, one line per redraw-resolved line."""
        return "\n".join(self.full)

    def _record(self, line: str) -> None:
        """Commit one completed line to the log and the tail, and scan it."""
        self.live = ""
        self.full.append(line)
        self.tail.append(line)
        self._scan(line)

    def _scan(self, line: str) -> None:
        """Update phase and progress counts from one line of output.

        Two numeric signals give a determinate bar, Stage 4's "i / n evaluated"
        and tqdm's percentage. Everything else is a PHASE header, recognised by
        being unindented and containing letters, which is why the UI needs no
        table of phase names to rot the first time a module is reworded.
        """
        line = line.rstrip()
        if not line:
            return

        if match := _COUNT_RE.search(line):
            self.done = float(match.group(1).replace(",", ""))
            self.total = float(match.group(2).replace(",", ""))
            return
        if match := _TQDM_PCT_RE.search(line):
            self.done, self.total = float(match.group(1)), 100.0
            return

        # Unindented and containing letters means a phase header; a new phase
        # invalidates the counts the previous one was reporting.
        if (line[:1] not in (" ", "\t")
                and not _RULE_ONLY_RE.match(line)
                and re.search(r"[A-Za-z]", line)):
            self.phase = line.strip()
            self.done = self.total = 0.0


class _StageMonitor(io.TextIOBase):
    """Renders one stage's ProgressScan into a live bar, caption and log tail.

    Repaints are throttled: Stage 1 emits thousands of lines and a tqdm bar
    redraws far faster than a browser can usefully follow, so painting on every
    write would make the UI the bottleneck rather than the pipeline.
    """

    def __init__(self, view: _RunView, min_interval: float = 0.25):
        """Claim a progress bar and a log slot for one stage.

        `min_interval` is the repaint throttle in seconds: Stage 1 emits
        thousands of lines and a tqdm bar redraws far faster than a browser can
        follow, so an unthrottled paint makes the UI the bottleneck.
        """
        self._view = view
        self._scan = ProgressScan()
        self._bar = st.progress(0.0)
        self._log = st.empty()
        self._t0 = time.monotonic()
        self._last_paint = 0.0
        self._min_interval = min_interval

    def write(self, s: str) -> int:
        """TextIOBase hook: the stage's stdout arrives here and is repainted."""
        self._scan.feed(s)
        self._paint()
        return len(s)

    def flush(self) -> None:
        """No-op: there is no buffer to flush, `write` paints as it goes."""
        pass

    def finish(self) -> str:
        """Close the scan, force one last repaint, and return the whole log."""
        self._scan.close()
        self._paint(force=True)
        return self._scan.log

    def _paint(self, force: bool = False) -> None:
        """Repaint the stage bar, throttled to `_min_interval` unless forced.

        Where there is no count to read it creeps against the stage prior rather
        than showing a stalled 0%, capped short of full so it never claims to be
        finished when it does not know.
        """
        now = time.monotonic()
        if not force and now - self._last_paint < self._min_interval:
            return
        self._last_paint = now

        scan = self._scan
        elapsed = now - self._t0
        measured = scan.total > 0
        if measured:
            frac = min(max(scan.done / scan.total, 0.0), 1.0)
        else:
            # No count to read. Creep against the prior rather than show a
            # stalled 0%, capped short of full so it never claims to be done.
            expected = self._view.expected_seconds()
            frac = min(0.95, elapsed / expected) if expected > 0 else 0.0

        # Only extrapolate once there is enough of a sample for the rate to
        # mean anything; below that the number swings wildly between repaints.
        eta = (elapsed * (1 - frac) / frac
               if measured and frac > 0.03 and elapsed > 3 else None)

        bits = [scan.phase or "working"]
        if measured:
            bits.append(f"{scan.done:,.0f} / {scan.total:,.0f}  ({frac:.0%})")
        bits.append(f"{_fmt_duration(elapsed)} elapsed")
        if eta is not None:
            bits.append(f"~{_fmt_duration(eta)} left")
        elif not measured:
            bits.append("estimated")

        try:
            self._bar.progress(frac, text="  ·  ".join(bits))
            self._log.code("\n".join(scan.display_lines) or "…", language="text")
            self._view.paint(frac, eta)
        except Exception:
            pass      # placeholder gone mid-write; never kill the pipeline for it


def write_run_manifest(selected: List[str], changes: List[str]) -> str:
    """Record what produced the CSVs in the output dir.

    The pipeline stamps `pipeline_version` into every CSV, which identifies the
    CODE but not the CONFIG. Two runs of identical code at different
    destinations, or with beneficiation on and off, are indistinguishable from
    their outputs alone, and this project's documented failure mode is a number
    whose provenance nobody can reconstruct.  `source` is the git commit,
    which CITATIONS.md section 8 names beside `pipeline_version` and
    `catalog_date` (General_Research rc-777); Stage 4 also writes it to
    `profitability_catalog.manifest.json` for builds run without the UI.
    """
    from modules import _runtime  # noqa: PLC0415  (stdlib only; cheap)
    manifest = {
        "written_at": datetime.now().isoformat(timespec="seconds"),
        "source": _runtime.source_commit(),
        "stages_run": selected,
        "delivery_destination": MASTER.delivery_destination,
        "changes_from_defaults": changes,
        "versions": {
            "catalog": MASTER.catalog.pipeline_version,
            "mineral_value": MASTER.mineral.pipeline_version,
            "transportation": MASTER.transport.pipeline_version,
            "calc": MASTER.calc.pipeline_version,
        },
        "config": {
            section: {f.name: getattr(obj, f.name)
                      for f in dataclasses.fields(obj)}
            for section, obj in CONFIG_OBJECTS.items()
        },
    }
    path = os.path.join(MASTER.output_dir, RUN_CONFIG_FILENAME)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2, default=str)
    return path


def run_stages(selected_keys: Sequence[str]) -> None:
    """Execute the chosen stages in order, streaming each one's progress.

    Blocking by design. Streamlit runs the script in one thread, so the page is
    unresponsive until this returns; the loading screen exists to make that
    obvious and legible rather than to hide it. Running the pipeline on a
    worker thread would free the UI but needs every stage's prints marshalled
    back through a script-run context, which is a lot of machinery to avoid a
    wait the user deliberately asked for.
    """
    changes = apply_config()
    stages = [s for s in STAGES if s.key in selected_keys]
    logs: Dict[str, str] = {}
    st.session_state["run_error"] = None

    view = _RunView(stages)
    t_start = view.t_start

    for index, stage in enumerate(stages):
        view.index = index
        header = f"Stage {stage.number}: {stage.label}"
        with st.status(header, expanded=True) as status:
            monitor = _StageMonitor(view)
            t0 = time.monotonic()
            try:
                with contextlib.redirect_stdout(monitor), \
                     contextlib.redirect_stderr(monitor):
                    BUILDERS[stage.key](CONFIG_OBJECTS[stage.key])
            except Exception as exc:
                logs[stage.key] = monitor.finish() + "\n" + traceback.format_exc()
                status.update(label=f"{header} FAILED: {exc}", state="error")
                st.session_state["run_error"] = f"{header}: {exc}"
                st.session_state["run_logs"] = logs
                return
            logs[stage.key] = monitor.finish()
            status.update(
                label=f"{header} done in {_fmt_duration(time.monotonic() - t0)}",
                state="complete", expanded=False)
        view.finish_stage()

    st.session_state["run_logs"] = logs
    st.session_state["run_elapsed"] = time.monotonic() - t_start
    st.session_state["run_finished_at"] = datetime.now()
    st.session_state["run_manifest"] = write_run_manifest(
        list(selected_keys), changes)
    st.session_state["results_token"] = time.time()   # busts the results cache

    # Land on the answer. Someone who just pressed Run wants the output, and
    # leaving them on the Configure page meant a run finished with no visible
    # sign of it except a green line above the dials they had been editing.
    #
    # DEFERRED, like the reset and the presets, and for the same reason: the
    # section control is created in main() BEFORE this function is called, so
    # writing its key here is the write Streamlit forbids. main() reads the
    # flag at the top of the next run, before any widget exists.
    if "calc" in selected_keys:
        st.session_state["goto_results"] = True

    # The sidebar rendered its cache status BEFORE these stages wrote anything,
    # so it is now describing a state that no longer exists, most visibly still
    # warning about a destination mismatch this run just fixed. Rerun so it
    # re-reads the disk; the log is replayed from session state.
    st.rerun()


# ═════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═════════════════════════════════════════════════════════════════════════════

def _runtime_estimate(selected: Sequence[str]) -> str:
    """Rough wall-clock estimate, from the timings `master` records."""
    minutes = sum(_stage_minutes(k) for k in selected)
    if minutes < 1:
        return "under a minute"
    if minutes < 90:
        return f"~{minutes:.0f} min"
    return f"~{minutes / 60:.1f} h"


def render_sidebar() -> None:
    """Destination, stage selection, row caps, the runtime estimate and the run button.

    Two things here are deliberate and easy to undo by accident. The destination
    selectbox seeds from the CATALOG ON DISK rather than from the config
    default, because calc defaults to `earth_surface` while the catalog is
    almost always `cislunar`, and seeding from the config made a freshly-opened
    page disagree with its own data, mark Stage 2 stale, and turn the first
    click of "Run pipeline" into another destination's prices nobody asked for.
    And a cached stage defaults to OFF unless it is Stage 4, because Stages 1-3
    each write over the CSV a baseline may have been built on.
    """
    st.sidebar.title("🪐 Asteroid pipeline")

    # Covers both "not seeded yet" and "seeded with something no longer legal",
    # either of which makes selectbox raise rather than fall back.
    #
    # SEEDED FROM THE CATALOG ON DISK, not from the config default, and that is
    # the difference between opening this page and destroying your inputs.
    # calc's default is `earth_surface` while the catalog here is almost always
    # `cislunar`, so seeding from the config made the freshly-opened page
    # disagree with its own data -- which marks Stage 2 stale, forces it back
    # on, and makes the very first click of "Run pipeline" install another
    # destination's prices over the table every baseline on disk read.
    #
    # This is NOT the silent adoption run_pipeline.py deliberately refuses: the
    # value lands in a selectbox the user is looking at, under a caption saying
    # it matches the data on disk. Headless, the right answer is to refuse and
    # say so; here, it is to show the truth and let them change it.
    cached_dest = cached_mineral_destination()
    if st.session_state.get("destination") not in DESTINATIONS:
        st.session_state["destination"] = (
            cached_dest if cached_dest in DESTINATIONS
            else MASTER.delivery_destination)
    st.sidebar.selectbox(
        "Delivery destination", DESTINATIONS, key="destination",
        help="Sets Stage 2 pricing AND Stage 4 architecture together. They are "
             "meaningless apart, so the UI writes both through "
             "MASTER_CONFIG.delivery_destination. `solar_system` flies to every "
             "place in space in one run: each asteroid at its best one, then "
             "programmes to all of them in markets they share. It takes about as "
             "long as the seven runs it stands for, and some minutes more for "
             "the programmes.",
    )
    destination = st.session_state["destination"]
    # Derived, never stored: a flag set at seeding time would still be claiming
    # "preselected" after the user had picked something else.
    if cached_dest and destination == cached_dest:
        st.sidebar.caption(
            "Matches the catalog already on disk, so Stage 2 does not need "
            "re-pricing. Changing it will force one."
        )

    st.sidebar.divider()
    st.sidebar.subheader("How big a run")
    st.sidebar.caption(
        "The same three presets `run.bat` and `run.sh` offer, imported from "
        "`run_pipeline.py` so they cannot drift apart. Each one writes the row "
        "cap and the three big flags; everything else is left alone, and you "
        "can still edit any dial afterwards on the Configure page."
    )
    # Stacked rather than in three columns: a sidebar is ~250 px wide, and
    # three columns truncated the labels to "Quick ...", "Stand...", "Full run",
    # which is a menu that hides which option you are choosing.
    for name in ("quick", "standard", "full"):
        if st.sidebar.button(PRESET_LABELS[name], key=f"preset::{name}",
                             width="stretch",
                             help=run_pipeline.PRESETS[name]["blurb"]):
            # Deferred for the same reason the reset is: apply_run_preset
            # clears widget-bound session keys, which is only legal before the
            # widgets for this run exist. main() handles the flag on entry.
            st.session_state["preset_requested"] = name
            st.rerun()
        st.sidebar.caption(preset_summary(name))
    # 0 means "no cap", so it is spelled as a phrase rather than run through
    # the same pluralisation as a count: the first version of this line read
    # "every evaluated rows".
    cap = effective("calc", "eval_row_cap") or 0
    if not cap:
        rows = "every row"
    else:
        rows = f"{cap:,} evaluated row" + ("" if cap == 1 else "s")
    st.sidebar.divider()
    st.sidebar.caption(
        f"**Currently set to {rows}**, "
        + ("beneficiated" if effective("calc", "use_beneficiation")
           else "run-of-mine ore") + ", "
        + ("programme search" if effective("calc", "optimise_programme_scale")
           else "single mission") + ", "
        + ("rig, burn and load searched"
           if all(effective("calc", f) for f in run_pipeline.MISSION_SEARCHES)
           else "not every mission search on") + "."
    )

    st.sidebar.subheader("Stages to run")

    stale_mineral = bool(cached_dest and cached_dest != destination)
    selected: List[str] = []

    for stage in STAGES:
        status = stage.cache_status()
        if status:
            age_s, size_mb = status
            when = (f"{age_s / 3600:.1f} h ago" if age_s > 3600
                    else f"{age_s / 60:.0f} min ago")
            note = f"cached · {size_mb:.1f} MB · {when}"
            # Cached means REUSE, and only Stage 4 is exempt.
            #
            # Stages 1-3 write over the CSV on disk, so defaulting a cached one
            # to "on" made the first click of Run replace good data (with that
            # day's download, before master v1.59.0 pinned all three) -- and
            # this module's own docstring calls re-running Stage 4 against a
            # cached catalog "the normal working loop". The default now IS that
            # loop. Stage 4 is the whole point of pressing the button, so it
            # stays on.
            default = stage.key == "calc"
        else:
            note = "not built, must run"
            default = True

        # A cached mineral catalog priced for a different destination is not a
        # cache, it is a trap. Force the re-run rather than let Stage 4 pair
        # cislunar prices with a Utah re-entry.
        forced = stage.key == "mineral" and stale_mineral
        if forced:
            note = f"⚠️ cached for **{cached_dest}**, must re-run"

        skey = f"stage::{stage.key}"
        if skey not in st.session_state:
            st.session_state[skey] = default
        if forced:
            # Legal because the widget for this run does not exist yet, and it
            # keeps the box from displaying unchecked while it is about to run.
            st.session_state[skey] = True

        if st.sidebar.checkbox(f"**{stage.number}. {stage.label}**", key=skey,
                               help=stage.blurb, disabled=forced):
            selected.append(stage.key)
        st.sidebar.caption(note)

    if stale_mineral:
        st.sidebar.warning(
            f"Stage 2 is cached for **{cached_dest}** but you have selected "
            f"**{destination}**. Re-running it is forced, because skipping "
            "would price the cargo at one destination and fly it to another. "
            "It installs that destination's table from the pinned price "
            "release; see the caution below.",
            icon="⚠️",
        )

    # Stages 1-3 each write over the CSV already on disk, and spacemission's
    # verify.py compares with baselines built on those inputs, so replacing them
    # makes four cells stop reproducing -- which looks precisely like a code
    # regression and is not one.  Somebody did exactly that here on
    # 2026-08-23, running Stage 2 to look at a banner; CLAUDE.md carries the
    # write-up.  Since master v1.59.0 all three build from pins, so the danger
    # is a different destination or a moved pin rather than a live price.  The CLI
    # spells this out in run_pipeline.py's refusal, and the front door should
    # not be the quieter of the two.
    _FETCHES = {
        "catalog":   "installs the pinned catalog release over the one on disk "
                     "(a no-op when that release is already installed "
                     "with the same columns)",
        "mineral":   "installs the pinned price release's table for the "
                     "chosen destination over the one on disk",
        "transport": "rebuilds the reference tables from the recorded fuel "
                     "quotes",
    }
    refetch = [st_ for st_ in STAGES[:3]
               if st_.key in selected and st_.cache_status()]
    if refetch:
        lines = "\n".join("- **Stage %d** %s"
                          % (st_.number, _FETCHES[st_.key])
                          for st_ in refetch)
        st.sidebar.warning(
            "This overwrites data already on disk:\n\n" + lines +
            "\n\nAny baseline built on what is there now will "
            "stop reproducing if the result differs. Copy "
            "`asteroid_pipeline/*.csv` first if you may want to compare "
            "against them.",
            icon="🔄",
        )

    # Stage 4 reads what Stages 1-3 wrote, so a skipped upstream stage needs its
    # CSV already on disk.
    missing = [f"Stage {s.number} ({s.label})" for s in STAGES[:3]
               if "calc" in selected and s.key not in selected
               and not s.cache_status()]

    st.sidebar.divider()
    if missing:
        st.sidebar.error("Stage 4 needs input that is neither selected nor "
                         "cached: " + ", ".join(missing), icon="🚫")

    if st.sidebar.button("▶️  Run pipeline", type="primary",
                         width="stretch",
                         disabled=not selected or bool(missing)):
        st.session_state["run_requested"] = list(selected)
    if selected:
        st.sidebar.caption(f"Rough estimate: **{_runtime_estimate(selected)}**")

    st.sidebar.divider()
    st.sidebar.caption(f"Output dir\n\n`{MASTER.output_dir}`")
    if st.sidebar.button("↺  Reset config to defaults", width="stretch"):
        # Deferred: reset_config() deletes widget-bound keys, which is only
        # legal before those widgets exist. main() handles the flag on entry.
        st.session_state["reset_requested"] = True
        st.rerun()


# ═════════════════════════════════════════════════════════════════════════════
# PAGES
# ═════════════════════════════════════════════════════════════════════════════

def render_search_results(needle: str) -> None:
    """Every config field whose name or help text matches, across all four configs.

    Replaces the tabs rather than sitting above them, and that is a correctness
    requirement rather than a layout preference: the widget key IS the storage
    key, so rendering one field here AND on its tab in the same run is a
    duplicate-key error. Search mode and browse mode are exclusive.
    """
    hits = [spec
            for section in CONFIG_OBJECTS
            for spec in SPECS[section]
            if needle in spec.name.lower() or needle in (spec.help or "").lower()]

    if not hits:
        st.info(f"No config field matches `{needle}`. The search covers field "
                "names and the module comment attached to each one.", icon="🔍")
        return

    st.caption(
        f"**{len(hits)}** field{'' if len(hits) == 1 else 's'} match "
        f"`{needle}`, from every config at once. Clear the box to go back to "
        "the tabs."
    )
    for section in CONFIG_OBJECTS:
        found = [s for s in hits if s.section_key == section]
        if not found:
            continue
        st.markdown(f"##### {ui_meta.SECTION_LABELS[section]}")
        cols = st.columns(2)
        for i, spec in enumerate(found):
            with cols[i % 2]:
                render_field(spec)
        st.divider()


def render_config_page() -> None:
    """The Common tab plus one tab per config, every field introspected at runtime.

    Nothing here lists the fields: `ui_meta.build_field_specs` walks the
    dataclasses, so a field added to `CalcConfig` tomorrow appears without
    anyone editing this file. The only editorial step is which fields are
    curated onto the Common tab.
    """
    st.caption(
        "Every field of all four config dataclasses, introspected at runtime. "
        "Hover the ⓘ on any field for the module's own comment explaining it. "
        "Those comments are the real documentation for this model, and they are "
        "there to stop someone 'fixing' a result that only looks wrong."
    )

    needle = st.text_input(
        "Find a setting", "", placeholder="e.g. beneficiation, rtg, wacc, tank",
        help="Matches the field name AND the module comment behind it, across "
             "all four configs at once. While this box has anything in it the "
             "tabs below are replaced by the matches, which is also what keeps "
             "a field from being rendered twice.",
    ).strip().lower()

    if needle:
        render_search_results(needle)
        return

    tabs = st.tabs(["⭐ Common"] + [ui_meta.SECTION_LABELS[k] for k in CONFIG_OBJECTS])

    with tabs[0]:
        for title, blurb, fields in ui_meta.CURATED_GROUPS:
            st.markdown(f"##### {title}")
            if blurb:
                st.caption(blurb)
            cols = st.columns(3)
            for i, (section, name) in enumerate(fields):
                with cols[i % 3]:
                    if section == "__master__":
                        st.text_input(
                            "delivery destination", disabled=True,
                            value=st.session_state.get(
                                "destination", MASTER.delivery_destination),
                            key="destination_mirror",
                            help="Set in the sidebar. Writes Stage 2 pricing "
                                 "and Stage 4 architecture together.")
                    elif spec := SPEC_INDEX.get(f"{section}::{name}"):
                        render_field(spec)
            st.divider()

    for tab, section in zip(tabs[1:], CONFIG_OBJECTS):
        with tab:
            dials = [s for s in SPECS[section] if not s.is_path]
            paths = [s for s in SPECS[section] if s.is_path]

            for group, specs in ui_meta.group_specs(dials):
                st.markdown(f"##### {group}")
                cols = st.columns(2)
                for i, spec in enumerate(specs):
                    with cols[i % 2]:
                        # A curated field's live control is on the Common tab; a
                        # second widget sharing its key would be a duplicate-key
                        # error, so this tab shows a read-only mirror instead.
                        (render_mirror if spec.curated else render_field)(spec)
                st.divider()

            if paths:
                with st.expander("Paths and filenames"):
                    st.caption(
                        "`output_dir` is intentionally absent, because "
                        "`MasterConfig.apply()` overwrites every sub-config's "
                        "copy from the master and an edit here would be "
                        "silently discarded."
                    )
                    cols = st.columns(2)
                    for i, spec in enumerate(paths):
                        with cols[i % 2]:
                            render_field(spec)


def render_results_page() -> None:
    """The results on disk, drawn by spaceview."""
    here = MASTER.output_dir
    results_page(os.path.join(here, MASTER.calc.output_filename),
                 os.path.join(here, MASTER.catalog.catalog_filename),
                 os.path.join(here, RUN_CONFIG_FILENAME),
                 st.session_state.get("results_token"))


def render_getting_started() -> None:
    """The three steps, and the name of the file that opens this page.

    Expanded on a machine that has never produced a profitability catalog and
    collapsed afterwards, so it is a first-run guide rather than a permanent
    banner. The entry-point sentence is here and not only in README.md because
    somebody looking at this page is exactly the person who no longer needs to
    read a README, and the question "what did I open, and how do I open it
    again" is the one a dashboard cannot answer from outside itself.
    """
    results_path = os.path.join(MASTER.output_dir, MASTER.calc.output_filename)
    first_run = not os.path.exists(results_path)

    with st.expander("Start here: how this page works", expanded=first_run):
        a, b = st.columns([3, 2])
        with a:
            st.markdown(
                "**1. Pick where the material is sold.** The destination in "
                "the sidebar sets both the price of a kilogram and the "
                "architecture that delivers it. Changing it forces Stage 2 to "
                "re-run, which installs that destination's pinned prices.")
            st.markdown(
                "**2. Pick how big a run you want.** The three preset buttons "
                "are the ones the command line offers. **Quick sample** "
                "finishes in minutes and is the right first move; **Full "
                "run** is the model's own defaults and takes hours.")
            st.markdown(
                "**3. Press Run pipeline.** Stage 4 is ticked and Stages 1 to "
                "3 are not, because each of those three writes over the "
                "table it left on disk. Re-running Stage 4 "
                "against the catalogs already on disk is the normal loop.")
            st.markdown(
                "Results land on the **Results** tab and are read back from "
                "disk, so they survive closing this page.")
        with b:
            st.markdown("**Opening this dashboard again**")
            st.code("_START HERE.vbs", language="text")
            st.caption(
                "Double-click that file in the repository folder. It is the "
                "one entry point that needs no terminal. `run.bat` (Windows) "
                "and `./run.sh` (Linux and macOS) offer the same dashboard "
                "plus the headless runs, and this page itself is `ui.py`."
            )
            st.caption(
                f"Reading and writing `{MASTER.output_dir}`."
            )


def render_run_report() -> None:
    """Replay the last run's outcome and log from session state."""
    if error := st.session_state.get("run_error"):
        st.error(error)
    elif (elapsed := st.session_state.get("run_elapsed")) is not None:
        finished = st.session_state.get("run_finished_at")
        st.success(
            f"Last run finished at "
            f"{finished.strftime('%H:%M:%S') if finished else NA} in "
            f"{elapsed:.1f}s. Config snapshot → "
            f"`{st.session_state.get('run_manifest', NA)}`"
        )
    with st.expander("Run log"):
        for key, log in st.session_state.get("run_logs", {}).items():
            st.markdown(f"**Stage {key}**")
            st.code(log or "(no output)", language="text")
    st.divider()


def main() -> None:
    """Streamlit entry point: sidebar, then one of the two pages.

    The reset has to be handled FIRST, before any widget exists, because
    Streamlit owns the session-state slot behind each widget key and raises if
    you write to it after the widget has been created. See `reset_config()`.
    """
    # Before any widget exists. See reset_config() and apply_run_preset().
    if st.session_state.pop("reset_requested", False):
        reset_config()
    if preset := st.session_state.pop("preset_requested", None):
        apply_run_preset(preset)
    if st.session_state.pop("goto_results", False):
        st.session_state["page"] = PAGE_RESULTS

    render_sidebar()

    st.title("Asteroid mining profitability")
    st.caption(f"catalog {MASTER.catalog.pipeline_version} · "
               f"mineral_value {MASTER.mineral.pipeline_version} · "
               f"transportation {MASTER.transport.pipeline_version} · "
               f"calc {MASTER.calc.pipeline_version}")

    render_getting_started()

    # A segmented control rather than a radio, because two radio dots read as a
    # question and a segmented control reads as a place you ARE.
    #
    # Seeded rather than passed as `default=`, because a widget given both a
    # default AND a session-state value warns about it on every run, and this
    # key is written by the deferred jump at the top of this function.
    st.session_state.setdefault("page", PAGE_CONFIGURE)
    # It returns None when nothing is selected, so the seeded value is the
    # fallback rather than a crash on `page ==`.
    page = st.segmented_control("Section", PAGES, key="page",
                                label_visibility="collapsed") or PAGE_CONFIGURE

    if requested := st.session_state.pop("run_requested", None):
        st.subheader("Running the pipeline")
        st.caption(
            "The page stays put until this finishes, so leave the tab open. "
            "Percentages are measured where the pipeline reports a count and "
            "estimated from prior timings otherwise; the caption says which."
        )
        run_stages(requested)      # reruns on success; returns here on failure

    if st.session_state.get("run_logs"):
        render_run_report()

    if page == PAGE_RESULTS:
        render_results_page()
    else:
        render_config_page()


main()
