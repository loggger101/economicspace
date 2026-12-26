# Smaller pieces: the plan

> Built by the session that wrote it, task by task, with
> superpowers:executing-plans. A box is ticked when its check has been seen to
> pass, not when its code is written.

**Goal:** build every piece in the
[design](../specs/2026-12-25-smaller-pieces-design.md), in its order.

**Architecture:** one branch and one pull request a piece, in clones outside
the synced folder. Each piece lands in its new home before it leaves the old
one, and the release that adopts it comes last.

**Tech stack:** Python 3.12 and later, pandas below 3.1, PyO3 and maturin
1.9.6, GitHub Actions.

## Global constraints

- No number moves: the same bytes as calc 1.50.1.
- `es_work/run15`, its archives and the shared Python are not touched while it
  runs.
- Existing archives are never replaced.
- Printed strings are ASCII; every CSV writer keeps `lineterminator="\r\n"`.
- A heading or file named from outside keeps its name.

## Review focus

Conditions the design implies and a person would meet first:

1. A results file from an older release opened in the new results page: it
   opens, and a missing column reads as absent, never as `nan`.
2. A run started with an older table on disk: it runs, and says by name which
   column is missing and what that turns off.
3. A machine with no Rust toolchain and no matching engine file: Stage 4 falls
   back to Python and says so, as now.
4. An install interrupted half way: nothing on disk changes.
5. An archive with no small file beside it: a comparison still works.

## A. economicspace 1.107.1

- [x] **A1.** `verify_stage2.check_installed(m) -> bool`, run by `main()` before
  `check_stage2`. Tests in `tests/test_verify_stage2.py`: a price ten times too
  high, one last digit, a row gone, another release's record, and no record at
  all each fail; the bytes as installed pass.
- [x] **A2.** `ui_meta.py`: the superseded 2x2 leaves the help text.
- [x] **A3.** Tag `notes-v1.107.0` on main, then remove the ten finished files,
  their entries in `verify_docs.CAMPAIGN_DOCS`, and README's description.
- [x] **A4.** Note, version, `py verify_docs.py` and `pytest tests`; pull request.

## B. economicspace 1.108.0

- [x] **B1.** `menu.py` holds the menu, the presets and the dispatch; `run.bat`
  finds a Python and hands over; `run.sh` does the same and keeps `setup`.
  `verify_docs.py` checks 7 and 17 read `menu.py`. Test: every action, on
  both launchers, starts the same command with the same exit code as before,
  with the real scripts replaced by recorders; an unknown action or destination
  exits 2; a failing step's code comes through.
- [x] **B2.** `results_view.py` holds the results page and imports neither
  `master` nor `run_pipeline`. "Best target" and the target picker name an
  unnamed body by its designation. Test: the page renders under Streamlit's
  `AppTest` with the pipeline blocked, from a `.csv` and a `.csv.gz`.

## C. Documents that describe another repository

- [x] **C1.** spacecost `README.md`: "Reading the propulsion and storage rows",
  held to the rows by a test (counts, statuses, tank percentages).
- [x] **C2.** spacevalue `PRICING.md`, with the `prices` and `destinations`
  checks; seven stale figures corrected. spacemission `MODEL.md` keeps both
  headings and links to it.

## D. spacemission, without a number moving

- [x] **D1.** `settings.py`: `CalcConfig` and `CONFIG`; `calc.CalcConfig is
  settings.CalcConfig`.
- [x] **D2.** `trajectory.py`: the transfer delta-v, needing only `math`.
- [x] **D3.** README's settings table, held by a `defaults` check with plants.
- [x] **D4.** The dashboard's groups, limits and choices as data beside the
  settings; every widget of the dashboard is the same before and after.
- [x] **D5.** Run timings and their estimates to economicspace, with the check
  that holds them to the log of the run.
- [x] **D6.** `ready.py`: `problems(...)` (refuse) and `gaps(...)` (warn), read by
  `stage4.py` and `run_pipeline.preflight`. Test: each of the 72 columns the
  model names, dropped one at a time, is named.
- [x] **D7.** Every warning goes through one function and into
  `profitability_catalog.manifest.json`, which also names the price and catalog
  releases it read.

## E. The packages

- [x] **E1.** `cargo.py`, its codec, tests and both crates into spacemission;
  spacemission imports no spacevalue at run time.
- [x] **E2.** spacevalue `install.py`: Stage 2's download, checks and install.
- [x] **E3.** spacevalue holds spacecost by the freight costs it reads.

## F. The engine as a download

- [x] **F1.** One file for each of Windows x86-64, Linux x86-64 and Linux arm64,
  for Python 3.12 and later, built, tested and attached to spacemission's
  release by CI with a checksum; economicspace installs it and falls back to
  Python as now.

## G. Archives

- [x] **G1.** spaceruns writes the comparison's columns beside each new archive
  and a comparison reads them when they are there. The archive is unchanged.

## H. The catalog

- [x] **H1.** Label counts in the release's manifest; `verify_stage1.py` reads
  them.
- [x] **H2.** The composition table and the model's columns as release assets
  cut from `data-2026-12-03`; Stage 4 reads them; the full file stays for
  everything else.

## I. Adopt and close

- [x] **I1.** spacesheet and spaceruns follow the new homes.
- [x] **I2.** spacemission's `verify.py` and the whole Rust gate, once run15 is
  done; then the releases, in order, and economicspace's repin.
- [x] **I3.** This plan and its design go to a tag, like the ones before them.

## As built, where that is not as planned

- **D1.** `CONFIG` stays in `calc.py`; `settings.py` has the class.
- **D6.** What refuses a run is `ready.unusable`, and it covers what is in a file as
  well as whether it is there.
- **E1.** The two crates became modules of `es_core`, so there is one engine to
  build and to publish.
- **E3.** spacecost is an extra of spacevalue, `spacevalue[freight]`, since neither
  is on PyPI.
- **H2.** `data-2026-12-03b` keeps 36 of the 135 columns, not the 22 the model
  reads: the dashboard and the worksheet read the rest.
- **I2.** The whole gate ran on spacemission 0.3.0 after its tag, not before it, and
  before economicspace took it.
- **Found on the way.** Stage 1 imported `requests` before installing it, so no
  first run on a computer without it could start. The launcher replaced a catalog with
  every column by the split one, and the reverse, without asking.
