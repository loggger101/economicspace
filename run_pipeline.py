# -*- coding: utf-8 -*-
"""Headless command-line front end for the asteroid profitability pipeline.

    py run_pipeline.py --preset quick
    py run_pipeline.py --destination cislunar --raw --no-search --rows 5000
    py run_pipeline.py --stages 4 --preset full

This is what `run.bat` drives, and it is a thin wrapper: every knob it exposes
is a field on one of the four config dataclasses, set through MASTER_CONFIG
before the stage builders are called.  It adds no model behaviour of its own.

DELIBERATELY NOT IN `modules/`, which holds the four stage modules and nothing
else.  This is a consumer of `master.py`, exactly as `ui.py` is.

THREE THINGS IT HAS TO GET RIGHT, all of them traps this repo has already hit:

  1. `import master` BY NAME with the repo on sys.path.  Loading it through
     spec_from_file_location + exec_module works in serial and then fails in
     the worker pool -- master never lands in sys.modules under its own
     __name__, `_spawn_environment`'s `own` resolves to None, and every worker
     executes THIS FILE as __main__ instead.  calc v1.17.4's harness hit
     exactly that and re-ran itself once per core.
  2. `if __name__ == "__main__":` around everything.  Windows has no fork, so
     a spawned worker re-imports the main module; without the guard it re-runs
     the pipeline once per core.
  3. `delivery_destination` written through the MASTER_CONFIG property, never
     onto a sub-config.  Stage 2 decides what a kilogram sells for and Stage 4
     decides the architecture that puts it there; setting them apart prices the
     cargo at a depot while paying to land it in Utah.

ON THE PRESETS.  The pipeline's own defaults are the full catalog,
beneficiated, with the programme search on, at earth_surface -- hours, per
`MEASURED_DEST_SECONDS` in run_times.py (`--help` prints the span, derived).
That is the right default for the model and a hostile default for someone who
has just double-clicked something, so `--preset` names three runs by what they
cost, and `--preset full` is the one that reproduces the pipeline's own
defaults exactly.
"""

from __future__ import annotations

import argparse
import contextlib
import dataclasses
import io
import os
import sys
import time
from datetime import datetime, timedelta

import run_times

REPO = os.path.dirname(os.path.abspath(__file__))


# The launcher to name in a printed instruction.  `py` is the Windows launcher
# and exists nowhere else, so preflight telling a Linux host to run `py` is
# wrong advice at exactly the moment the advice is being read: a fresh clone on
# a second machine is where the missing-input refusal actually fires.
_PY = "py" if os.name == "nt" else os.path.basename(sys.executable)


def _force_utf8_stdout() -> None:
    """Survive a redirected stdout on Windows, whatever reaches it.

    Windows picks cp1252 for a redirected stdout, so `py run_pipeline.py >
    run.log` -- or any pipe -- used to die on the first print with
    UnicodeEncodeError, at master.py's own "PROFITABILITY PIPELINE" banner,
    before a single row was evaluated.

    THAT IS FIXED AT SOURCE NOW: every print in modules/*.py is pure ASCII, so
    the banners cannot trip this.  What is left is everything the source does
    not control -- tqdm's progress bars, a traceback quoting a non-ASCII path,
    and DATA reaching stdout (an asteroid designation, a propellant `notes`
    field).  Those are why this stays.

    `errors="replace"` is the load-bearing half: a glyph nothing can encode
    must never take down a run that is hours in.  It runs at import, i.e.
    BEFORE master.py is imported and starts printing.
    """
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except (ValueError, OSError):
                pass          # already detached, or not a text stream


_force_utf8_stdout()


def _market_models():
    """The legal `market_model` values, from the module that owns them.

    Asserts rather than falling back to a literal, exactly as `_benef_ratio`
    does: a hand-typed default here would be a second copy of a list this
    project has already shipped stale once elsewhere.
    """
    import master
    assert getattr(master, "MARKET_MODELS", None), \
        "master.MARKET_MODELS is missing; the parser cannot be built without it"
    return master.MARKET_MODELS


def _market_default():
    """`CalcConfig`'s own default, so `--help` cannot drift from the dataclass."""
    import master
    return master.CALC_CONFIG.market_model


def _surplus_default():
    """`surplus_price_fraction`'s own default, for the same reason (v1.22.0)."""
    import master
    return master.CALC_CONFIG.surplus_price_fraction


# Runtime notes on each preset.  The timings are order-of-magnitude, read off
# the measured cells in README.md's Results; the row cap is what makes them
# differ.  `full`'s is derived, in `preset_blurb`.
PRESETS = {
    "quick": dict(
        rows=400, raw=True, search=False, mission=False,
        blurb="400-row stride sample, run-of-mine ore, single mission "
              "(minutes once the catalog is installed)",
    ),
    "standard": dict(
        rows=20_000, raw=True, search=False, mission=False,
        blurb="20,000-row stride sample of the full catalog, run-of-mine ore, "
              "single mission (tens of minutes)",
    ),
    "full": dict(
        rows=0, raw=False, search=True, mission=True,
        blurb="THE PIPELINE DEFAULTS -- every row, beneficiated, programme, "
              "rig, burn time and load searched",
    ),
}

# What `mission` sets: the choices calc v1.52.0 makes for each asteroid.
MISSION_SEARCHES = ("search_rig_size", "search_burn_time", "search_load")

# `full` is the one preset that overrides nothing: its values are the
# dataclass defaults verbatim, which is what makes it the slow one. Asserted
# at startup against the dataclasses rather than trusted, so that a default
# flipped in a module cannot leave this claim standing while it stops being
# true -- the failure mode CLAUDE.md calls a stale claim in prose.
#
# It is NOT the default preset -- that is `quick`, on the --preset flag. This
# names the preset that IS the pipeline's own defaults, which is a different
# thing, and running the two names together is how someone reads "the default"
# off a banner and means the other one.
PIPELINE_DEFAULTS_PRESET = "full"

STAGE_NAMES = {
    1: "catalog (installs the pinned release; 140 MB the first time)",
    2: "mineral value",
    3: "transportation costs",
    4: "profitability (the long one)",
}


def load_master():
    """Import master.py in the one way the worker pool tolerates.

    See trap 1 in the module docstring.  The assert is what turns a silent
    fan-out of this script into a failure that names itself.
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


def human(seconds: float) -> str:
    """Seconds as H:MM:SS, for the per-stage and total timings.

    Truncated to whole seconds deliberately: the shortest thing this times is a
    Stage 3 build measured in seconds and the longest is a Stage 4 cell measured
    in hours, and a fractional part is noise at both ends.
    """
    return str(timedelta(seconds=int(seconds)))


def unit_float(text):
    """A float in [0, 1], for `--surplus-fraction` (v1.22.0).

    Refused at the flag rather than downstream, the same argument `nonneg_int`
    makes one function along. Above 1.0 is not merely meaningless -- it says a
    kilogram is worth more for being unsellable, and it inverts the invariant
    check 7 of spacemission's `verify.py` exists to enforce: the tiered knapsack would
    sort a phase's discounted tier ahead of its full-price one. `calc` refuses
    it too, in `market_config_check`; this catches it a second earlier and with
    a better message.
    """
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError("%r is not a number" % text)
    if not 0.0 <= value <= 1.0:
        raise argparse.ArgumentTypeError(
            "%r is outside 0.0 to 1.0; it is what a kilogram past a market "
            "ceiling fetches as a fraction of full price" % text)
    return value


def nonneg_int(text):
    """An int >= 0, for the three caps where 0 already means "no cap".

    Argparse's plain `type=int` accepts a negative, and a negative row cap is
    not rejected downstream -- it is MISREAD. `eval_row_cap = -5` is truthy and
    `len(df) > -5` is true, so Stage 4 enters the capping branch and then either
    raises deep inside numpy (`stride`, the default) or, with
    `eval_row_sampling = "head"`, quietly evaluates every row but the last five.
    Asking for a five-row smoke test and getting an hours-long full run is the
    quiet-wrong-answer shape this repo keeps finding; refuse it at the flag.
    """
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError("%r is not a whole number" % text)
    if value < 0:
        raise argparse.ArgumentTypeError(
            "%r is negative; use 0 for no cap" % text)
    return value


def parse_stages(text, parser):
    """Digits 1-4, comma- or space-separated. Anything else is a typo.

    Previously any character outside 1-4 was silently dropped, so `--stages 45`
    ran Stage 4 alone and said nothing about the 5 -- the user asked for
    something this program does not have and got a plausible-looking run
    instead of an error.
    """
    cleaned = text.replace(",", " ").split()
    seen, unknown = set(), []
    for chunk in cleaned:
        for ch in chunk:
            if ch in "1234":
                seen.add(int(ch))
            else:
                unknown.append(ch)
    if unknown:
        parser.error(
            "--stages %r contains %s, which is not a stage. Use the digits "
            "1-4, e.g. 4 or 234." % (text, ", ".join(repr(c) for c in
                                                     sorted(set(unknown)))))
    if not seen:
        parser.error("--stages %r names no stage in 1-4" % text)
    return sorted(seen)


def _loaded_master():
    """The already-imported master module.

    `build_parser` runs after `load_master()`, so this is a dict lookup rather
    than an import, and a missing one is a programming error worth hearing
    about: the `--help` text says how old its figures are by comparing them
    with the release of the model that is loaded."""
    m = sys.modules.get("master")
    assert m is not None, (
        "build_parser() ran before load_master(); the --help text names the "
        "release of the model and has nowhere to read it from"
    )
    return m


def _benef_ratio() -> float:
    """Cost of beneficiation, for the `--raw` help text.

    Quoted at `search=False` because `--help` is rendered before any flag is
    parsed, so there is no run to ask about yet; the RUN banner re-derives both
    ratios against the settings actually chosen. Neither is ever typed as a
    literal: see `run_times.py`.
    """
    return run_times.beneficiation_cost_ratio(False)


def _search_ratio() -> float:
    """Cost of the programme search, for the `--search` help text.

    Quoted at `beneficiated=False` for the same reason as `_benef_ratio`.
    """
    return run_times.programme_search_cost_ratio(False)


def _measured_at() -> str:
    """The release the two ratios above were measured at, when it is not ours.

    Empty on the common path.  A wall clock in this project is only ever true
    of the release it names, and these two ratios are printed to somebody
    deciding how long to wait; when the cells behind them are a release behind
    the code, the help text says so rather than implying a measurement nobody
    made.
    """
    return run_times.measured_cell_provenance(
        _loaded_master().CALC_CONFIG.pipeline_version)


def preset_blurb(name: str) -> str:
    """A preset's blurb, with the `full` preset's measured cost derived onto it.

    ⚠️  THE TWO HOURS IN THIS STRING WERE TYPED UNTIL 2026-09-15 and had been
    stale since the 28-cell campaign: the string named cislunar and
    earth_surface at calc 1.17.7 figures, two campaigns out of date.  That
    made it the sixth copy of a number `run_times.py` says
    must never be typed again, and it was in the one string a user reads before
    deciding to start a multi-hour run.

    Named off `MEASURED_DEST_SECONDS` rather than hard-coding `cislunar` and
    `earth_surface`, because neither is the extreme: `lunar_surface` is the
    cheapest destination to run and `mars_orbit` the dearest.
    """
    blurb = PRESETS[name]["blurb"]
    if name != "full":
        return blurb
    tbl = run_times.MEASURED_DEST_SECONDS
    cheap = min(tbl, key=lambda d: tbl[d][3])
    dear = max(tbl, key=lambda d: tbl[d][3])
    # The span is the campaign's, which can be releases behind the code
    # (run10 at calc 1.48.0 sat under calc 1.49.8 code that ran 14.7x
    # faster), so it names the release that measured it rather than reading
    # as today's cost.
    return "%s (%.1f h at %s to %.1f h at %s, measured at calc %s)" % (
        blurb, tbl[cheap][3] / 3600.0, cheap, tbl[dear][3] / 3600.0, dear,
        run_times.MEASURED_DEST_CALC)


def build_parser(destinations) -> argparse.ArgumentParser:
    """The whole CLI surface, built AFTER `load_master()` and not before.

    Two flags quote a measured runtime ratio in their help text and say when
    it was measured at an older model than the one loaded. `destinations` comes from `master.DELIVERY_DESTINATIONS` so
    `--destination` can only offer routes Stage 2 actually prices.
    """
    p = argparse.ArgumentParser(
        prog="run_pipeline",
        description="Run the asteroid mining profitability pipeline.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="presets:\n" + "\n".join(
            "  %-9s %s" % (k, preset_blurb(k)) for k in PRESETS
        ),
    )
    p.add_argument("--preset", choices=sorted(PRESETS), default="quick",
                   help="starting point for every other flag (default: quick)")
    p.add_argument("--stages", default="1234",
                   help="which stages to run, as digits, e.g. 4 or 234 "
                        "(default: 1234). Skipped stages reuse the CSVs "
                        "already in the output directory.")
    p.add_argument("--destination", choices=sorted(destinations),
                   help="where the mined material is sold. Sets Stage 2 and "
                        "Stage 4 together, which must always agree.")
    p.add_argument("--rows", type=nonneg_int,
                   help="Stage 4 row cap, 0 = every row (stride-sampled "
                        "across the whole catalog, not the first N)")
    p.add_argument("--workers", type=nonneg_int,
                   help="worker processes for Stage 4, 0 = auto")
    p.add_argument("--output",
                   help="output directory (default: ./asteroid_pipeline)")

    ore = p.add_mutually_exclusive_group()
    ore.add_argument("--raw", dest="raw", action="store_true",
                     help="fly run-of-mine ore (~%.1fx faster than "
                          "concentrate%s)"
                          % (_benef_ratio(), _measured_at()))
    ore.add_argument("--beneficiated", dest="raw", action="store_false",
                     help="concentrate the ore before flying it")
    p.set_defaults(raw=None)

    prog = p.add_mutually_exclusive_group()
    prog.add_argument("--search", dest="search", action="store_true",
                      help="search programme scale: fleet x campaigns "
                           "(~%.1fx slower%s)"
                           % (_search_ratio(), _measured_at()))
    prog.add_argument("--no-search", dest="search", action="store_false",
                      help="price one mission per asteroid (N = 1)")
    p.set_defaults(search=None)

    # calc v1.52.0: every rig size, burn time and load is a search of its own, so
    # a quick look flies one of each.
    mission = p.add_mutually_exclusive_group()
    mission.add_argument("--mission-search", dest="mission", action="store_true",
                         help="give each asteroid its own rig size, burn time "
                              "and load (several times slower)")
    mission.add_argument("--no-mission-search", dest="mission",
                         action="store_false",
                         help="fly the same rig and burn time to every asteroid, "
                              "always with the largest load")
    p.set_defaults(mission=None)

    # calc v1.21.0.  Choices come from master rather than from a list here, for
    # the reason the dashboard's dropdown does: a fifth model added in calc.py
    # should not need this file edited to be reachable.
    p.add_argument("--market-model", choices=list(_market_models()),
                   help="what a delivered kilogram sells for and how much of "
                        "it clears. capacity_cap: constant prices, a hard "
                        "kg/yr ceiling per commodity. single_mission: constant "
                        "prices, N = 1, no search. elasticity: the v1.14.0 "
                        "demand curve. unbounded: a diagnostic, nothing bounds "
                        "programme size (default: %s)" % _market_default())

    # calc v1.22.0.  Four defaults moved, so four things a run can now differ
    # on that it could not before, and `--market-model` above is the precedent:
    # a field a cell can differ on needs a way to say so from the command line,
    # or the headless path cannot express a run the docs tell people to make.
    # Every default below is read off the dataclass rather than typed, for the
    # reason spacemission's reset list is: a literal here is a second copy of
    # a default, right until somebody moves the first one.
    surp = p.add_mutually_exclusive_group()
    surp.add_argument("--surplus-sales", dest="surplus", action="store_true",
                      help="sell material past a market ceiling at "
                           "--surplus-fraction of full price")
    surp.add_argument("--no-surplus-sales", dest="surplus",
                      action="store_false",
                      help="abandon material past a market ceiling "
                           "(the calc v1.21.0 hard wall)")
    p.set_defaults(surplus=None)
    p.add_argument("--surplus-fraction", type=unit_float, metavar="F",
                   help="what a kilogram past a ceiling fetches, as a "
                        "fraction of full price, 0.0 to 1.0 (default: %s)"
                        % _surplus_default())

    rel = p.add_mutually_exclusive_group()
    rel.add_argument("--reliability", dest="reliability", action="store_true",
                     help="discount expected revenue by P(launch) x P(cruise) "
                          "x P(mining), charging every cost in full")
    rel.add_argument("--no-reliability", dest="reliability",
                     action="store_false",
                     help="price the mission as if it works (the default)")
    p.set_defaults(reliability=None)

    lc = p.add_mutually_exclusive_group()
    lc.add_argument("--learning-curve", dest="learning", action="store_true",
                    help="apply a learning curve to recurring hardware across a "
                         "programme (inert at N = 1)")
    lc.add_argument("--no-learning-curve", dest="learning",
                    action="store_false",
                    help="charge recurring hardware at list price (the default)")
    p.set_defaults(learning=None)

    coc = p.add_mutually_exclusive_group()
    coc.add_argument("--cost-of-capital", dest="wacc", action="store_true",
                     help="compound up-front costs at Module 3's WACC; also "
                          "re-arms the programme calendar charge, which is "
                          "time-value and inert without it")
    coc.add_argument("--no-cost-of-capital", dest="wacc", action="store_false",
                     help="charge no discount rate (the default)")
    p.set_defaults(wacc=None)

    p.add_argument("--yes", "-y", action="store_true",
                   help="skip the confirmation prompt on a long run")
    p.add_argument("--check-inputs", action="store_true",
                   help="report whether the CSVs Stage 4 reads are on disk, "
                        "with their sizes, and exit. Nothing is fetched, "
                        "nothing is written, and no stage runs.")
    return p


def resolve(args) -> dict:
    """Preset first, then any explicit flag laid on top of it."""
    settings = dict(PRESETS[args.preset])
    settings.pop("blurb")
    for key in ("rows", "raw", "search", "mission"):
        if getattr(args, key) is not None:
            settings[key] = getattr(args, key)
    return settings


def declared_default(config_obj, field_name):
    """The value the dataclass DECLARES for a field, not the value set on it.

    Read from `dataclasses.fields` rather than hardcoded, so that flipping a
    default in a module -- which is exactly what calc v1.17.0 did to
    `use_beneficiation` and `optimise_programme_scale` -- shows up here on the
    next run instead of rotting into a wrong label. This file's own copy of the
    defaults would be one more count-spelled-out-in-prose waiting to go stale.
    """
    for f in dataclasses.fields(type(config_obj)):
        if f.name == field_name:
            if f.default is not dataclasses.MISSING:
                return f.default
            if f.default_factory is not dataclasses.MISSING:   # type: ignore
                return f.default_factory()                     # type: ignore
    return None


def apply_preset(cfg, settings: dict) -> None:
    """Write one resolved preset onto the live config objects.

    The assignments below are the WHOLE meaning of a preset, and they used
    to sit inline in `main()` where only this file could reach them.  The
    dashboard offers the same three presets, so a second copy of this mapping
    would be two definitions of "quick" waiting to disagree, which is the
    defect class CLAUDE.md names first and oftenest.  One definition, two
    readers: `main()` below, and `ui.py`'s sidebar.

    `cfg` is `MASTER_CONFIG`, and `raw` is written as the NEGATION of
    `use_beneficiation` because the preset names the ore while the config names
    the upgrade.  Nothing here touches the destination: that is not a preset
    question, and `MasterConfig` owns writing both of its copies.
    """
    cfg.calc.eval_row_cap = settings["rows"]
    cfg.calc.use_beneficiation = not settings["raw"]
    cfg.calc.optimise_programme_scale = settings["search"]
    for field in MISSION_SEARCHES:
        setattr(cfg.calc, field, settings["mission"])


def check_defaults_preset(cfg) -> None:
    """Verify `full` still IS the defaults instead of merely saying so.

    Shouts on stdout rather than raising: a labelling drift should not block a
    run, but it must not be silent either. Same shape as Stage 4's
    `destination_check()`, and written because this repo's recurring failure is
    a claim that outlived the thing it described.
    """
    expected = {
        "rows":      declared_default(cfg.calc,    "eval_row_cap"),
        "raw":   not declared_default(cfg.calc,    "use_beneficiation"),
        "search":    declared_default(cfg.calc,    "optimise_programme_scale"),
        # on only if all of them are, so one flipped alone fails here
        "mission": all(declared_default(cfg.calc, f) for f in MISSION_SEARCHES),
    }
    actual = {k: v for k, v in PRESETS[PIPELINE_DEFAULTS_PRESET].items()
              if k != "blurb"}
    if actual == expected:
        return
    print()
    print("  WARNING: preset %r is labelled 'THE PIPELINE DEFAULTS' and no "
          "longer matches them." % PIPELINE_DEFAULTS_PRESET)
    for k in sorted(expected):
        if actual.get(k) != expected[k]:
            print("     %-10s preset says %r, dataclass default is %r"
                  % (k, actual.get(k), expected[k]))
    print("     A default was flipped in a module. Update PRESETS in "
          "run_pipeline.py.")


def _catalog_read(cfg) -> str:
    """The release of the catalog Stage 4 reads, by the record beside it."""
    from modules import catalog
    here = dataclasses.replace(cfg.catalog, output_dir=cfg.calc.input_dir)
    return ((catalog.installed_manifest(here) or {}).get("release_tag")
            or "one that names no release")


def _unusable_inputs(cfg, stages) -> list:
    """[(path, stage, why)]: the tables this run would stop on, as the model says.

    Not those a stage in `stages` is about to write.  The model's package is
    imported here and not at the top, because it is installed by `load_master`.
    """
    from spacemission import ready
    return ready.unusable(cfg.calc, stages) if 4 in stages else []


def report_inputs(cfg) -> int:
    """Print what Stage 4 needs, whether it is here, and how big it is.

    `--check-inputs`.  It exists because NONE of these files is in git: the
    whole of `asteroid_pipeline/` is gitignored, being regenerable per run, so
    a fresh clone on a second host has the code and none of the gigabytes
    Stage 4 actually reads.  `preflight` already
    refuses that run in a second rather than dying inside the loader, which is
    the important half; this is the half that answers the question BEFORE a
    campaign is queued, and prints the sizes so a copy can be checked.

    Regenerating Stages 2 and 3 is equivalent since master v1.59.0: Stage 2
    installs the pinned price release and Stage 3 prices fuel from a recorded
    quote snapshot, the same bytes on every host. Stage 1 installs the pinned
    catalog release, which is not the build the 2026-09 campaign measured.

    Returns the process exit code: 0 everything present, 2 something missing
    or unusable.
    """
    from spacemission import ready
    why = {path: said for path, _stage, said in _unusable_inputs(cfg, [4])}
    print()
    print("  Stage 4 reads these, and none of them is in git:")
    print()
    for _setting, path, stage in ready.inputs(cfg.calc):
        name = os.path.basename(path)
        if path in why:
            print("    %-9s %-28s Stage %d   %s" % (
                "[BAD]" if os.path.exists(path) else "[MISSING]", name, stage, why[path]))
            continue
        n = os.path.getsize(path)
        # KB below a megabyte: all but one are reference tables of a few
        # dozen rows, and printing "0.0 MB" beside them reads as an empty
        # file, which is the one failure this is meant to show.
        size = ("%.1f MB" % (n / 1048576.0) if n >= 1048576
                else "%.1f KB" % (n / 1024.0))
        print("    [ok]      %-28s Stage %d  %10s" % (name, stage, size))
    print()
    if not why:
        print("  All present.  `--stages 4` will run against them.")
        print()
        return 0
    print("  %d to put right.  Copy it from the host that built it, which is" % len(why))
    print("  the only way to keep a run comparable with the committed numbers:")
    print()
    print("      rsync -avP <reference-host>:<repo>/asteroid_pipeline/ \\")
    print("            %s/" % cfg.calc.input_dir)
    print()
    print("  Stages 2-3 can be re-run instead: they install the pinned price")
    print("  release and the recorded fuel quotes, the same bytes on every host.")
    print("  Stage 1 installs the pinned catalog release, which a campaign")
    print("  measured on an older catalog did not read.")
    print()
    return 2


def preflight(cfg, stages, destination_given: bool) -> list:
    """Refuse a run whose inputs cannot support it, BEFORE it starts.

    Two failures, both of which otherwise surface only as a line on stdout.
    CLAUDE.md's warning about `destination_check()` is exactly this: it shouts
    "on STDOUT, which is where a measurement harness is least likely to be
    listening", and a run that has already started is a run somebody will read
    the numbers off.

      1. A stage is skipped and its output is not on disk, or cannot be read.
         Stage 4 otherwise dies inside the loader on a bare file-not-found, and
         if the missing file is one of Module 3's, it dies AFTER the full
         catalog load.  What makes a table unusable is the model's to say
         (`spacemission.ready`).

      2. Stage 4 flies to one destination while the Stage 2 catalog on disk
         priced the cargo for another. The run completes, every profit number
         in it is meaningless, and nothing in the output CSV says so.

    (2) is the one this launcher made cheap to hit: `run.bat rerun leo` reuses
    the catalog on disk, which is normally priced for cislunar. Hence a hard
    refusal rather than a warning -- there is no reading of that run worth the
    minutes it costs.

    It also fires when NO --destination is given, because both configs default
    to `earth_surface` while the catalog on disk is whatever was last run.
    That is not over-eagerness: it is the exact case CLAUDE.md describes as
    "importing calc and calling build_profitability_catalog straight off gives
    a mismatched run".  So `--stages 4` wants an explicit --destination, and
    the message says which one.  Adopting the stamped value automatically was
    considered and rejected -- it would make the destination depend on
    whatever somebody ran last, which is how two v1.15.0 figures came to be
    recorded as cislunar after running against earth_surface prices.

    Returns the lines of a printable error, or [] if the run can proceed.
    """
    unusable = _unusable_inputs(cfg, stages)
    if unusable:
        again = sorted({stage for _path, stage, _why in unusable} | {4})
        return (["Stage 4 cannot run on what is on disk, and the stage",
                 "that writes it is not in --stages:", ""]
                + ["    %-28s (Stage %d)  %s" % (os.path.basename(path), stage, why)
                   for path, stage, why in unusable]
                + ["",
                   "Run those stages first:",
                   "",
                   "      %s run_pipeline.py --stages %s"
                   % (_PY, "".join(map(str, again)))])

    # -- (2) the destination the on-disk prices were built for ---------------
    if 4 not in stages or 2 in stages:
        return []                       # Stage 2 is about to re-price anyway

    from spacemission import ready
    mine = str(cfg.delivery_destination).strip().lower()
    stamped = ready.mismatch(dataclasses.replace(cfg.calc, delivery_destination=mine))
    if stamped is None:
        return []         # the right one, or pre-v1.3.0 with no stamp; Stage 4 warns

    why = ([] if destination_given else [
        "No --destination was given, so this run took the config default,",
        "which is `%s` and is almost certainly not what you meant." % mine,
        "",
    ])
    return [
        "DESTINATION MISMATCH -- refusing to run.",
        "",
        "    the catalog on disk prices the cargo for : %s" % stamped,
        "    this run would fly it to                 : %s" % mine,
        "",
    ] + why + [
        "Stage 2 decides what a kilogram sells for and Stage 4 decides the",
        "architecture that puts it there. Disagreeing prices the cargo at a",
        "depot while paying to land it in Utah, and every profit number in",
        "the run is meaningless.",
        "",
        "Either use the destination the catalog is already priced for --",
        "",
        "      --destination %s" % stamped,
        "",
        "-- or install that destination's prices, which means running Stage 2:",
        "",
        "      --stages %s --destination %s"
        % ("".join(str(x) for x in sorted(set(stages) | {2})), mine),
        "",
        "WARNING: Stage 2 installs the pinned release's table for that",
        "destination over the one on disk, and every baseline taken against",
        "the old one stops reproducing. Copy asteroid_pipeline/*.csv",
        "first if you may want to compare against them.",
    ]


def print_banner(args, settings, cfg, stages) -> None:
    """Print every setting, each marked as the default or as a change from it.

    The marking is the point. Since calc v1.17.0 a configure-nothing run is the
    full catalog, beneficiated, with the programme search on -- so "the
    defaults" and "what most tables on record were measured at" are no
    longer the same thing, and a run that does not say which it is invites the
    two being confused.
    """
    rows      = settings["rows"]

    d_rows   = declared_default(cfg.calc,    "eval_row_cap")
    d_rel    = declared_default(cfg.catalog, "catalog_release")
    d_benef  = declared_default(cfg.calc,    "use_beneficiation")
    d_search = declared_default(cfg.calc,    "optimise_programme_scale")
    d_mission = all(declared_default(cfg.calc, f) for f in MISSION_SEARCHES)
    d_dest   = declared_default(cfg.mineral, "delivery_destination")
    d_market = declared_default(cfg.calc,    "market_model")
    d_surp   = declared_default(cfg.calc,    "sell_surplus_at_discount")
    d_frac   = declared_default(cfg.calc,    "surplus_price_fraction")
    d_rel_m  = declared_default(cfg.calc,    "model_reliability")
    d_learn  = declared_default(cfg.calc,    "model_learning_curve")
    d_wacc   = declared_default(cfg.calc,    "apply_wacc_compounding")

    # The banner formatters. Each renders ONE setting as the banner shows it;
    # `fmt_rows` exists mostly to say what 0 MEANS: "no cap", which would
    # otherwise print as "0 rows".
    def fmt_rows(n):
        """The row cap as the banner shows it. 0 is no cap, not no rows."""
        return "every row" if not n else "{:,} (stride sample)".format(n)

    # Ratios come from run_times.MEASURED_CELL_SECONDS, never typed here: these
    # two labels printed the superseded 1.16.0 figures for three releases.
    def fmt_ore(raw):
        """Ore setting, with what beneficiation costs AT THIS SEARCH SETTING.

        Derived per configuration rather than quoted as one number, which the
        single hand-typed figure could not do: the cost of concentrating is
        not the same with the programme search on as at N = 1, and the two
        have been as far apart as a factor of two.  The figures themselves are
        deliberately not written here; that is what the dict is for.
        """
        if raw:
            return "run-of-mine"
        return "beneficiated (~%.1fx slower)" % run_times.beneficiation_cost_ratio(
            settings["search"])

    def fmt_prog(s):
        """Programme setting, with what the search costs AT THIS ORE SETTING.

        The mirror of `fmt_ore`: same dict, other axis.
        """
        if not s:
            return "single mission (N = 1)"
        return "fleet x campaigns searched (~%.1fx slower)" % (
            run_times.programme_search_cost_ratio(not settings["raw"]))

    def fmt_mission(v):
        """The rig, burn time and load, by what each is when none is searched."""
        return ("rig, burn time and load searched per asteroid" if v else
                "{:,.0f} kg rig, {:g} yr burn, largest load".format(
                    cfg.calc.mining_hardware_kg, cfg.calc.ep_target_thrust_yr))

    def fmt_market(v):
        """The market model, said in terms of what it does to programme size.

        calc v1.21.0.  This belongs on the banner for the reason the docstring
        above gives about the ore and programme rows: the same code now gives
        four answers 20% to 49% apart, so a run that does not say which model
        priced it invites exactly the confusion the marking exists to prevent.

        The blurbs are descriptive text this module owns, not a second copy of
        the model list -- `.get(v, v)` means a fifth model added in calc.py
        still prints, just without a gloss, rather than raising or lying.
        """
        return {
            "capacity_cap":   "constant prices, kg/yr ceiling per commodity",
            "single_mission": "constant prices, N = 1, no ceiling",
            "elasticity":     "demand curve (the pre-v1.21.0 answer)",
            "unbounded":      "constant prices, NOTHING bounds programme size",
        }.get(v, v)

    # The calc v1.22.0 flags.  Off the banner until 2026-10-18, so a run with
    # `--reliability` printed "Every setting above is the pipeline default"
    # with the setting that moves its answer nowhere above; Stage 4's own
    # banner, which does name them, prints at import, before a flag is set.
    def fmt_surplus(pair):
        """(sell_surplus_at_discount, surplus_price_fraction) as one row."""
        on, frac = pair
        if not on:
            return "abandoned past a market ceiling"
        return "sold at %.0f%% of price past a ceiling" % (frac * 100.0)

    def fmt_onoff(on_text, off_text):
        """A formatter for a boolean term, in this banner's own words."""
        return lambda v: on_text if v else off_text

    fmt_rel = fmt_onoff("charged (revenue x P(success))", "not charged")
    fmt_learn = fmt_onoff("Learning curve on recurring hardware", "not applied")
    fmt_wacc = fmt_onoff("compounded at Module 3's WACC", "not charged")
    surplus = (cfg.calc.sell_surplus_at_discount,
               cfg.calc.surplus_price_fraction)

    def mark(current, default, fmt):
        """[default] if it matches the dataclass, else what the default was."""
        if current == default:
            return "[default]"
        return "[default: %s]" % fmt(default)

    # What the run reads: the release Stage 1 is about to install, or the one here.
    catalog_read = cfg.catalog.catalog_release if 1 in stages else _catalog_read(cfg)

    lines = [
        ("Destination",  cfg.delivery_destination,
         mark(cfg.delivery_destination, d_dest, str)),
        ("Catalog",      catalog_read, mark(catalog_read, d_rel, str)),
        ("Stage 4 rows", fmt_rows(rows),
         mark(rows, d_rows, fmt_rows)),
        ("Ore",          fmt_ore(settings["raw"]),
         mark(not settings["raw"], d_benef, lambda b: fmt_ore(not b))),
        ("Programme",    fmt_prog(settings["search"]),
         mark(settings["search"], d_search, fmt_prog)),
        ("Mission",      fmt_mission(settings["mission"]),
         mark(settings["mission"], d_mission, fmt_mission)),
        ("Market",       fmt_market(cfg.calc.market_model),
         mark(cfg.calc.market_model, d_market, fmt_market)),
        ("Surplus",      fmt_surplus(surplus),
         mark(surplus, (d_surp, d_frac), fmt_surplus)),
        ("Reliability",  fmt_rel(cfg.calc.model_reliability),
         mark(cfg.calc.model_reliability, d_rel_m, fmt_rel)),
        ("Learning",     fmt_learn(cfg.calc.model_learning_curve),
         mark(cfg.calc.model_learning_curve, d_learn, fmt_learn)),
        ("Capital cost", fmt_wacc(cfg.calc.apply_wacc_compounding),
         mark(cfg.calc.apply_wacc_compounding, d_wacc, fmt_wacc)),
    ]

    print()
    print("=" * 78)
    print("  ASTEROID PROFITABILITY PIPELINE")
    print("=" * 78)
    print("  Preset       : %s -- %s" % (args.preset, preset_blurb(args.preset)))
    print("  Stages       : %s" % ", ".join("%d %s" % (s, STAGE_NAMES[s])
                                            for s in stages))
    for label, value, note in lines:
        print("  %-12s : %-40s %s" % (label, value, note))
    print("  Output       : %s" % cfg.output_dir)
    print("-" * 78)
    if all(note == "[default]" for _, _, note in lines):
        print("  Every setting above is the pipeline default.")
    else:
        print("  [default] marks a pipeline default; the rest are this run's")
        print("  overrides, with the default they replaced shown alongside.")
    print("=" * 78)


# Stage -> (what it installs, the file it overwrites). Stage 4 is absent
# because it installs nothing: it reads the CSVs the others wrote. Stages 1 and
# 2 are at risk only when what is installed is not what the pins ask for; see
# `overwrite_warning`.
_FETCHING_STAGES = {
    1: ("the asteroid catalog, replaced by the pinned release",
        "asteroid_catalog_file"),
    2: ("the destination's prices, replaced by the pinned release's table",
        "mineral_catalog_file"),
    3: ("the reference tables, rebuilt from the recorded fuel quotes", None),
}


def overwrite_warning(cfg, stages) -> list:
    """Lines naming every fetch that would replace data already on disk.

    WHY THIS EXISTS, twice over. Stages 1-3 each write over their CSVs, and
    a baseline of spacemission's `verify.py` is built on them, so replacing
    one makes four cells stop reproducing, which looks exactly like a code
    regression and is not one.  Since master v1.59.0 all three build from pins
    and a re-run at the same pins writes the same bytes, but a different
    destination or a moved pin does not.

    It has now happened here twice. On 2026-08-23 somebody ran `--stages 2`
    to look at a banner. Later the same day somebody testing THIS FILE's
    argument parsing ran `--stages 2,4` and `--stages 234` as throwaway
    checks -- the flags parsed correctly and the run went on to re-price the
    whole catalog for `leo`. Both times the command looked harmless and the
    cost was invisible until a comparison failed hours later.

    So the guard is about what a stage DOES, not about how long it takes:
    `confirm_long_run` asks about spending hours, and this asks about spending
    something you cannot get back.
    """
    at_risk = []
    for stage in sorted(stages):
        if stage not in _FETCHING_STAGES:
            continue
        what, attr = _FETCHING_STAGES[stage]
        # Stage 1 downloads a pinned release: when that release is already
        # installed, in the form asked for, it changes nothing, so there is
        # nothing to ask about.
        if stage == 1:
            from modules import catalog
            if catalog.release_in_place(cfg.catalog):
                continue
            installed = (catalog.installed_manifest(cfg.catalog) or {}).get("release_tag")
            if installed == cfg.catalog.catalog_release:
                installed += ", in another form or since changed"
            what = "%s %s (installed: %s)" % (what, cfg.catalog.catalog_release,
                                              installed or "no manifest")
        # Stage 2 likewise: the pinned release's table for this destination,
        # already installed, is what a run would write again.
        if stage == 2:
            rel, dest = _installed_price_table(cfg)
            if (rel == cfg.mineral.price_release
                    and dest == cfg.mineral.delivery_destination):
                continue
            what = "%s %s for %s (installed: %s)" % (
                what, cfg.mineral.price_release, cfg.mineral.delivery_destination,
                "%s for %s" % (rel, dest) if rel else "no record")
        path = None
        if attr:
            path = os.path.join(cfg.calc.input_dir, getattr(cfg.calc, attr))
            if not os.path.isfile(path):
                continue                    # nothing to lose; it must run
        elif not os.path.isdir(os.path.join(cfg.calc.input_dir,
                                            cfg.calc.transportation_subdir)):
            continue
        at_risk.append((stage, what))
    if not at_risk:
        return []
    lines = ["This run overwrites what is on disk:", ""]
    lines += ["    Stage %d  %s" % (stage, what) for stage, what in at_risk]
    lines += [
        "",
        "Any baseline built on what is there now stops",
        "reproducing, and that reads exactly like a code regression. Copy",
        "asteroid_pipeline/*.csv first if you may want to compare against",
        "them.",
    ]
    return lines


def _installed_price_table(cfg):
    """(release tag, destination) of the Stage 2 table installed, or (None, None).

    Read from the record Stage 2 writes beside the table.  A table written
    before Stage 2 installed releases has no record.
    """
    import json
    path = os.path.join(cfg.mineral.output_dir, cfg.mineral.manifest_filename)
    try:
        with open(path, encoding="utf-8") as fh:
            rec = json.load(fh)
    except (OSError, ValueError):
        return None, None
    return rec.get("release_tag"), rec.get("destination")


def confirm_overwrite(cfg, stages) -> bool:
    """Ask before Stages 1-3 overwrite a CSV that already exists.

    NOT the same question as `confirm_long_run`, and the distinction is the
    point: that one asks about spending hours, this one asks about replacing
    the inputs a baseline was measured on. A Stage 2 run takes seconds and can
    install another destination's table over the one every baseline
    on disk read; a runtime question would wave it straight through. Skipped by `--yes`, which
    `run.bat` passes on every scripted invocation.
    """
    for line in overwrite_warning(cfg, stages):
        print(("  " + line) if line else "")
    try:
        return input("\n  Type 'yes' to overwrite: ").strip().lower() == "yes"
    except KeyboardInterrupt:
        return False
    except EOFError:
        # Same rule as confirm_long_run: refuse, and say why, rather than
        # hanging on a stdin nobody is holding.
        print()
        print("  No console to confirm on (stdin is not a terminal).")
        print("  Pass --yes if overwriting them is what you meant.")
        return False


def confirm_long_run(cfg, rows) -> bool:
    """Ask before a Stage 4 over the full catalog, or over 50,000 rows of it.

    The time it quotes is read off `expected_cell_seconds` for the cell this
    run is, never typed.  This prompt used to say the default cell "has never
    been measured end to end -- budget days, not hours", long after every
    destination's default cell had been measured at a few hours: a stale
    claim, printed at exactly the moment somebody decides whether to wait.

    Refusing on EOF is the right default for a run measured in hours, but it has
    to say WHY: a bare "Cancelled." plus a non-zero exit reads as a run that
    failed, which is the trap the `run.bat` destination prompt fell into.
    """
    dest = str(cfg.delivery_destination)
    benef = bool(cfg.calc.use_beneficiation)
    search = bool(cfg.calc.optimise_programme_scale)
    secs = run_times.expected_cell_seconds(dest, benef, search)
    print()
    if rows:
        print("  WARNING: a Stage 4 over %s rows runs for a long time." % format(rows, ","))
    else:
        print("  WARNING: an uncapped Stage 4 over the full catalog runs for hours.")
    if secs is None:
        print("  `%s` has never been run on the full catalog, so there is no" % dest)
        print("  measured time for this setting there.")
    elif dest == "solar_system":
        print("  `%s` flies to every place in space in one run. The runs of those" % dest)
        print("  places by themselves took %s together (calc %s)."
              % (human(secs), " and ".join(sorted({run_times.MEASURED_CELL_CALC,
                                                   run_times.MEASURED_DEST_CALC}))))
    else:
        source = ((run_times.measured_cell_provenance(cfg.calc.pipeline_version)
                   or " (at this release)") if dest == "cislunar"
                  else " (the campaign at calc %s)" % run_times.MEASURED_DEST_CALC)
        print("  The full catalog at this setting at %s measured %s%s;"
              % (dest, human(secs), source))
        print("  a wall clock is true only of the release that measured it.")
    print("  Ctrl-C is safe: each stage writes its CSV before the next starts.")
    try:
        return input("\n  Type 'run' to continue: ").strip().lower() == "run"
    except KeyboardInterrupt:
        return False
    except EOFError:
        # No console to answer on -- a scheduled job, or stdin redirected.
        # Refusing is the right default for a run measured in hours, but it has
        # to say WHY: a bare "Cancelled." and a non-zero exit reads as a run
        # that failed. Same trap as the destination prompt in run.bat, which
        # made a successful `run.bat quick` report 255.
        print()
        print("  No console to confirm on (stdin is not a terminal).")
        print("  Pass --yes to run this unattended.")
        return False


def main() -> int:
    """Resolve the settings, guard the run, then build each stage in order.

    The ORDER in the first half is load-bearing and is why this is one function
    rather than several: `cfg.apply()` pushes `output_dir` into all four
    sub-configs AND re-asserts the destination across Stage 2 and Stage 4, so it
    has to run BEFORE `--destination` is written, not after. `preflight` then
    refuses (exit 2) rather than warning, because there is no reading of a
    destination-mismatched run worth the hours it costs.

    Returns the process exit code: 0 done, 1 the user declined a confirmation,
    2 preflight refused.
    """
    print("Importing the pipeline ...", flush=True)
    master = load_master()

    parser = build_parser(master.DELIVERY_DESTINATIONS)
    args = parser.parse_args()
    settings = resolve(args)

    stages = parse_stages(args.stages, parser)

    cfg = master.MASTER_CONFIG
    if args.output:
        cfg.output_dir = os.path.abspath(args.output)
    # apply() pushes output_dir into all four sub-configs and creates the tree.
    # It also re-asserts the destination across Stage 2 and Stage 4, so it runs
    # BEFORE the destination is set here, not after.
    cfg.apply()

    if args.destination:
        cfg.delivery_destination = args.destination      # writes BOTH copies
    apply_preset(cfg, settings)
    if args.workers is not None:
        cfg.calc.parallel_workers = args.workers
    # After apply_preset, deliberately: `--market-model single_mission` pins
    # N = 1 whatever the preset said about the programme search, and a preset
    # writing over it afterwards would make the flag silently inert.
    if args.market_model is not None:
        cfg.calc.market_model = args.market_model
    # calc v1.22.0, after the preset for the same reason: a preset writing over
    # one of these afterwards would make the flag silently inert.
    if args.surplus is not None:
        cfg.calc.sell_surplus_at_discount = args.surplus
    if args.surplus_fraction is not None:
        cfg.calc.surplus_price_fraction = args.surplus_fraction
    if args.reliability is not None:
        cfg.calc.model_reliability = args.reliability
    if args.learning is not None:
        cfg.calc.model_learning_curve = args.learning
    if args.wacc is not None:
        cfg.calc.apply_wacc_compounding = args.wacc

    check_defaults_preset(cfg)

    # Before the banner: this is a question about the disk, not a run, and the
    # banner describes a run that is not going to happen.
    if args.check_inputs:
        return report_inputs(cfg)

    print_banner(args, settings, cfg, stages)

    problem = preflight(cfg, stages, bool(args.destination))
    if problem:
        print()
        for line in problem:
            print(("  " + line) if line else "")
        print()
        return 2

    if not args.yes and overwrite_warning(cfg, stages):
        if not confirm_overwrite(cfg, stages):
            print("  Cancelled. Nothing was overwritten.")
            return 1

    rows = settings["rows"]
    if 4 in stages and (not rows or rows > 50_000) and not args.yes:
        if not confirm_long_run(cfg, rows):
            print("  Cancelled.")
            return 1

    builders = {
        1: ("catalog",   master.build_asteroid_catalog,       cfg.catalog),
        2: ("mineral",   master.build_mineral_value_catalog,  cfg.mineral),
        3: ("transport", master.build_transportation_catalog, cfg.transport),
        4: ("calc",      master.build_profitability_catalog,  cfg.calc),
    }

    t0 = time.time()
    results = {}
    for stage in stages:
        name, build, conf = builders[stage]
        print()
        print("-" * 72)
        print("  STAGE %d -- %s" % (stage, STAGE_NAMES[stage]))
        print("  started %s" % datetime.now().strftime("%H:%M:%S"))
        print("-" * 72, flush=True)
        t_stage = time.time()
        results[name] = build(conf)
        print("\n  Stage %d done in %s" % (stage, human(time.time() - t_stage)),
              flush=True)

    print()
    print("=" * 72)
    print("  COMPLETE in %s" % human(time.time() - t0))
    # Deliberately NOT a row/viable count. Stage 4 prints its own summary
    # immediately above this, and the two counted different things -- master
    # counts asteroids evaluated, this frame holds only the rows that produced
    # a result, so "20 evaluated" sat directly above "7 evaluated". One
    # authoritative count beats two that disagree.
    profit = results.get("calc")
    if profit is not None and not profit.empty:
        if not int(profit["viable"].sum()):
            print("  Zero viable missions is the model's correct answer for")
            print("  every setting currently in it, not a failure.")
    print("  Output written to: %s" % cfg.output_dir)
    print("=" * 72)
    return 0


if __name__ == "__main__":        # trap 2 -- required on Windows (spawn)
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nInterrupted. Whatever finished is on disk.")
        sys.exit(130)
