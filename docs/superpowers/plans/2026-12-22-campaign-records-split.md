# Campaign Records and Run Tool Implementation Plan

**Status: done 2026-12-24**, as master v1.103.0 and v1.104.0 ([PR 267](https://github.com/loggger101/economicspace/pull/267), [PR 268](https://github.com/loggger101/economicspace/pull/268) and [PR 269](https://github.com/loggger101/economicspace/pull/269)) and [spaceruns](https://github.com/loggger101/spaceruns). This is a record, not a to-do list: nothing here is left to run, and the boxes were never ticked. Where the work departed from it, [the decision log](../2026-12-24-repo-split-decisions.md) says so.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Move finished runs' records out of economicspace into a new public repository, `spaceruns`, then give it one kept tool that replaces the hand-written run scripts and the old runner.

**Architecture:** Part 1 (Tasks 1 to 4) moves history and can stand alone. Part 2 (Tasks 5 to 12) adds a tool run from its own checkout and pointed at an economicspace checkout. One process per layer: a detached driver, one job per cell that checks, archives and compares, and one child that imports the model.

**Tech Stack:** Python 3.11 or later (`tomllib`), pandas, psutil, quietqueue 0.1.0, samebytes 0.5.0, pytest, git filter-repo, GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-12-22-campaign-records-split-design.md`

## Global Constraints

- Do not start until the worksheet split has merged. Line numbers are from `origin/engine-layout-search` at `0b099a3`; check each against the commit you start from.
- No model number moves and no module's `pipeline_version` changes. Never run Stages 1 to 3. Never `git stash`.
- Below, `W` is `C:\Users\<user>\es_work\spaceruns_split\` (outside OneDrive), `NEW` is `W\spaceruns`, `ES` is `C:\Users\<user>\OneDrive\Documents\GitHub\economicspace`, and `SMALL` is the small checkout the worksheet split built, `C:\Users\<user>\es_work\spacesheet_split\es` (if it is gone, rebuild it with spacesheet's `tools\small_checkout.py`).
- **Most archives are online-only.** On 2026-12-22 that was 125 of 154 in `ES\campaign\cells`, including all 28 September cells and 18 of August's 20. `os.path.exists` is true for them and opening one downloads it. Read the file's attributes before opening any archive.
- `ES\campaign\results.csv` leaves only in the pull request that deletes the old runner (Task 12). Without it `./run.sh campaign` runs 28 finished cells again, over their only archives.
- Never import the model from a checkout whose pins differ from the installed packages: importing it installs its pins into the shared Python.
- Nothing long runs beside a Stage 4 cell that someone else started.
- Ask the user before each economicspace merge, and before removing any scheduled task.
- Printed console strings are ASCII. Every definition has a docstring.

**Approved** by the user 2026-12-22, to be run natively (superpowers:executing-plans) after the worksheet split merges.

**Changes from the spec**, both small and approved with the plan:

- `--inputs PATH` says where the catalogs and tables are, default `<economicspace>/asteroid_pipeline`. The spec lists "cannot use another input folder" as a fault of the old runner and then gives the tool no way to. Runs 13 and 14 both needed it.
- `run.toml` gains an optional `workers`, default 12, because a timing means nothing without it. `start` runs the smoke test itself first, so a run that cannot work fails in minutes.

## Review Focus

1. Resuming after a kill between renaming an archive and recording it: recognised as this run's own, not refused as "name taken" and not run again. (Task 8)
2. `run.toml` edited after the run started: the next cell stops, instead of one record describing two different runs. (Task 7)
3. Input tables written by a different release of Stage 2 or 3: the model only prints a warning; the tool must fail the cell. (Task 8)
4. The two archives compared share no bodies, or one is empty: an error, never "no differences". (Task 6)
5. A second `start` while another run is going, under this name or another: it says which run is going and starts nothing. (Task 9)

## File Structure

| file in `NEW` | responsibility |
|---|---|
| `history/` | finished runs, moved with history; `history/scripts/<run>/` the untracked run scripts, unedited |
| `runs.py` | the command line: `check`, `smoke`, `start`, `status`, `record`, `compare` |
| `runtool/settings.py` | reads and checks `run.toml`; names cells and archives |
| `runtool/places.py` | finds the model, inputs, archives and work folder; online-only test |
| `runtool/guards.py` | everything that must still be true before a cell |
| `runtool/compare.py` | the two comparisons |
| `runtool/archive.py` | compress, read back, rename once |
| `runtool/onecell.py` | one queue job: guard, run, archive, compare, note the result |
| `runtool/modelcell.py` | the only file that imports the model |
| `runtool/record.py` | `record.json` and the release note's table |
| `_drive_run.py` | the detached driver: queue plus memory watcher |
| `runs/<name>/run.toml`, `record.json` | one run |
| `tests/` | the pure parts, on made-up files |

---

## Part 1: the records

### Task 1: The new repository, with history

**Files:** Create `NEW`.

- [ ] **Step 1: Clone and filter.**

```bash
git clone --no-local https://github.com/loggger101/economicspace "$NEW" && cd "$NEW"
git filter-repo \
  --path campaign/results.csv --path campaign/memory.csv --path campaign/logs/ \
  --path campaign/population/ --path campaign/archive-2026-08_calc-1.17.7/ \
  --path campaign/FINDINGS.md --path campaign/ANALYSIS.txt --path campaign/README.md \
  --path campaign/analyse.py --path campaign/population.py \
  --path campaign/extra_checks.py --path campaign/rig_bounds.py \
  --path-rename campaign/:history/
```

- [ ] **Step 2: Prove the bytes.** Compare `git ls-files -s` hashes in `NEW` with `ES`'s under the rename. Expected: same count, every hash equal. A dry run at `0b099a3` gave 102 files, all equal, 97 commits, 613 KB of history; the worksheet split and run 14's record will move those counts. Save as `W\blobs.txt`.
- [ ] **Step 3: Check the history.** `git log --oneline -- history/results.csv | wc -l` equals the count for `campaign/results.csv` in `ES`.
- [ ] **Step 4: Add scaffolding.** `LICENSE` (economicspace's MIT text), `.gitattributes` (economicspace's lines, plus `history/scripts/** -text`), `.gitignore` (quietqueue's), `.githooks/` from `samebytes.hooks.install`. Then `git add --renormalize . && git status --short`. Expected: no file under `history/` changes.
- [ ] **Step 5:** `py -m samebytes hooks check .` Expected: passes. Commit: `Scaffold spaceruns around the campaign records split from economicspace`.

### Task 2: The run scripts and the reading scripts

**Files:** Create `NEW\history\scripts\`, `NEW\history\destinations.py`, `NEW\tests\test_history.py`, `NEW\README.md`, `NEW\CLAUDE.md`, `NEW\CHANGELOG.md`; modify the four reading scripts, `history\FINDINGS.md`, `history\README.md`, the August `FINDINGS.md`.

**Interfaces (Produces):** `history/destinations.py: DESTS: list[str]`; `--cells DIR` on all four scripts, default `<economicspace>/campaign/cells` (`ECONOMICSPACE_DIR`, else the sibling).

- [ ] **Step 1: Copy the run scripts, bytes unchanged**, to `history/scripts/<run>/`: every `.py` in `ES\asteroid_pipeline\_run*` (22 files, the leading `_` dropped) and `cell.py`, `drive.py`, `record.py` from `es_work\run13_xenon` and `run14_layout`. Expected: 28 files, sha256 equal to the originals.
- [ ] **Step 2: Search them again before committing**, because run 14's may have changed: `gmail`, `@`, `token`, `password`, `secret`, `api_key`. Expected: no credential and no address. Any hit stops the task and goes to the user.
- [ ] **Step 3: Save what the reading scripts print today**, before changing them, from a folder laid out as they expect (`campaign/cells/`, `campaign/population/`, `campaign/run_queue.py`) holding only archives already on this disk:
  - `analyse.py cislunar --tag=calc-1.49.10__rust-3d0708b` (its four cells are local);
  - `population.py --tag calc-1.49.10__rust-3d0708b` on those four, and `population.py --report` from the committed JSON;
  - `extra_checks.py` and `rig_bounds.py` on the two August archives that are local.
- [ ] **Step 4: Write the failing test** in `test_history.py`

```python
def test_destinations_are_the_september_queue():
    assert DESTS == ["cislunar", "lunar_surface", "geo", "mars_orbit",
                     "leo", "mars_surface", "earth_surface", "gto"]

def test_an_online_only_archive_is_not_opened(monkeypatch, tmp_path):
    # each script, pointed at a folder whose file reads as online-only
    assert "online-only" in output and opened == []

def test_no_relative_link_leaves_the_repository(): ...   # every ](../ target in history/*.md exists here
```

- [ ] **Step 5: Change the four scripts:** `DESTS` from `destinations.py`; the archive folder from `--cells`; an online-only archive is named and skipped unless `--download` is given. `population.py` writes to `history/population/`.
- [ ] **Step 6: Run Step 3's commands from `NEW`.** Expected: identical output, population JSON byte for byte. List in `CHANGELOG.md` what was **not** tested because its archives are online-only: the 28 September cells and 18 of August's.
- [ ] **Step 7: Fix outward links** in the two `FINDINGS.md`: `../README.md`, `../versions.md` and `../LESSONS.md` become `https://github.com/loggger101/economicspace/blob/main/...`, anchors kept.
- [ ] **Step 8: Write the documents.** `README.md`: what is here, how to point it at economicspace, that archives are not here. `history/scripts/README.md`: one line per run, and "history, not to be run". `CLAUDE.md`: the online-only rule, that `history/` is never edited, and where a new run goes.
- [ ] **Step 9:** `py -m pytest -q`. Commit. Create the public repository, push, tag `v0.1.0`, clone it to `C:\Users\<user>\OneDrive\Documents\GitHub\spaceruns`.

### Task 3: `spacesheet` reads the ledger from `spaceruns`

**Files:** Modify `spacesheet\roots.py`, `worked_calculation.py`, `tests\test_roots.py`.

**Interfaces (Produces):** `roots.find_records(argv: list, env: Mapping, here: str) -> str | None`: `--records PATH`, else `SPACERUNS_DIR`, else `../spaceruns`. A path given and wrong is refused by name; only the sibling may be absent, which gives None. `RECORDS` still names `MODEL/campaign`, for the archives.

- [ ] **Step 1: Write the failing tests:** the three sources in order; a wrong `--records` never falls through; no sibling gives None; with None, `ledger_rows()` exits naming `spaceruns` and the three ways to set it, while `--check` on the live catalog still passes.
- [ ] **Step 2: Implement.** `LEDGER` becomes `<records>/history/results.csv`. The existing `os.path.exists(LEDGER)` branches already cover "no ledger".
- [ ] **Step 3:** Run spacesheet's tests, `--check`, and one `--cell` page with and without the sibling. Expected: the page is identical to the one built before this task. Merge and tag `v0.2.0`.

### Task 4: The records leave economicspace

**Files:** Modify `ES`, on a branch in a worktree outside OneDrive.

- [ ] **Step 1: Remove** what Task 1 moved, **except** `results.csv`, `logs/_queue.log` and `logs/run12_alldest_calc-1.49.10.progress.json`. If a newer progress file has become the one `MEASURED_CELL_CALC` names, keep that one instead.
- [ ] **Step 2: Fix the readers.** `verify_docs.py`: drop the three moved documents from `CAMPAIGN_DOCS` and the four scripts from `CAMPAIGN_PY`. Links to `campaign/FINDINGS.md` and to run 11's and run 13's records in `README.md`, `LESSONS.md` and `versions.md` point at `spaceruns`; links to run 12's stay. `SPARK_SETUP.md` lines that name `campaign/FINDINGS.md`. `.gitignore`: the comment at line 38, and add `/campaign/memory.csv`. `CLAUDE.md`: a `spaceruns` row, and the rule about `results.csv`. A release note and `MASTER_VERSION`.
- [ ] **Step 3: Check it.** `py verify_docs.py`, `py tree_check.py`, `py -c "import master"`, and `py campaign/run_queue.py --list`. Expected: all pass, and the queue says 28 done of 32.
- [ ] **Step 4: Plant a fault.** Rename the kept progress file. Expected: check 9 fails and names it. Restore it.
- [ ] **Step 5: Open the pull request** with the before and after size. Merge when CI is green and the user agrees.

**Part 1 can stop here** and everything works. To undo it, revert the one economicspace pull request.

---

## Part 2: the run tool

### Task 5: Settings and places

**Files:** Create `runtool\settings.py`, `runtool\places.py`, `tests\test_settings.py`, `tests\test_places.py`.

**Interfaces (Produces):**
- `Cell = namedtuple("Cell", "destination ore search")`; `cell_name(cell) -> str`, `<dest>__<ore>__search-<off|on>`.
- `Settings` (frozen dataclass): `name, description, commit, destinations, cells, purpose, label, compare_with, compare, workers`; `queue() -> list[Cell]`, destinations in the order written, each with its cells in the order written.
- `load(path: str) -> Settings`, raising `SettingsError` that lists **every** problem at once.
- `archive_name(cell, calc_version, label="") -> str`; `reference_name(cell, compare_with) -> str`.
- `Places` (frozen dataclass): `model, inputs, cells, work`; `find_places(args, env, here) -> Places`; `online_only(path) -> bool`; `in_synced_folder(path, env) -> bool`.

- [ ] **Step 1: Write the failing tests**

```python
CELL = Cell("geo", "benef", "on")

def test_archive_names():
    assert archive_name(CELL, "1.50.0") == "geo__benef__search-on__calc-1.50.0.csv.gz"
    assert archive_name(CELL, "1.50.0", "x") == "geo__benef__search-on__calc-1.50.0__x.csv.gz"
    assert reference_name(CELL, "calc-1.49.13__xenon") == "geo__benef__search-on__calc-1.49.13__xenon.csv.gz"

@pytest.mark.parametrize("change, says", [
    ({"cells": ["benef-on"]}, "benef-on"), ({"cells": []}, "cells"),
    ({"cells": ["raw/off", "raw/off"]}, "twice"), ({"purpose": "fun"}, "purpose"),
    ({"compare": "loose"}, "compare"), ({"label": "a b"}, "label"),
    ({"label": "../x"}, "label"), ({"commit": "main"}, "commit"),
    ({"workers": 0}, "workers"), ({"destnations": ["geo"]}, "destnations"),
])
def test_bad_settings_are_refused(change, says): ...

def test_every_problem_is_listed_at_once(): ...          # two faults, both named

def test_work_folder_has_no_default(tmp_path):
    with pytest.raises(SystemExit) as e: find_places(no_work_args, {}, here)
    assert "SPACERUNS_WORK" in str(e.value)

@pytest.mark.parametrize("path", [r"C:\Users\x\OneDrive\w", r"C:\Users\x\OneDrive - Work\w"])
def test_a_synced_work_folder_is_refused(path): ...

def test_online_only_reads_attributes(monkeypatch): ...  # 0x400000 and 0x1000 true, 0x20 false
```

- [ ] **Step 2: Run them.** Expected: FAIL, no module `runtool`.
- [ ] **Step 3: Implement.** `commit` is 7 to 40 hex digits. `label` and `compare_with` match `[A-Za-z0-9._-]+` or are empty. `model` is found as spacesheet's `find_model` does it, by the same three ways and the same refusal. `in_synced_folder` is true under `%OneDrive%`, `%OneDriveConsumer%`, `%OneDriveCommercial%`, or any path part that is `OneDrive` or starts `OneDrive - `. `online_only` is false where the platform has no such attribute.
- [ ] **Step 4: Run them.** Expected: PASS. Commit: `Settings and places`.

### Task 6: The two comparisons

**Files:** Create `runtool\compare.py`, `tests\test_compare.py`.

**Interfaces (Produces):**
- `identical(old: BinaryIO, new: BinaryIO) -> dict`: run 12's `compare`, same keys (`verdict`, `rows`, `rows_differ`, `extra_rows`, `header_equal`, `shared_columns`, `columns_differ`).
- `paired(old: str, new: str) -> dict`: run 14's `rd` and `compare`, same keys and same arithmetic.
- `table(records: dict[str, dict]) -> str`: run 14's Markdown table.

- [ ] **Step 1: Write the failing tests** on made-up gzip files of a few rows

```python
def test_identical_ignores_only_provenance():            # pipeline_version, catalog_date differ
    assert identical(a, b)["verdict"] == "IDENTICAL"
def test_one_changed_cell_differs():
    r = identical(a, c); assert r["verdict"] == "DIFFER" and list(r["columns_differ"]) == ["payload_kg"]
def test_a_missing_row_differs(): ...
def test_two_empty_files_are_not_identical():
    assert identical(empty, empty)["verdict"] == "DIFFER"
def test_paired_counts():                                # one better, one worse, one lost, one gained
    r = paired(old, new)
    assert (r["better"], r["worse"], r["lost"], r["gained"]) == (1, 1, 1, 1)
def test_no_shared_body_is_an_error():
    with pytest.raises(CompareError): paired(old, disjoint)
def test_a_repeated_body_is_an_error(): ...
def test_a_designation_stays_text():                     # "69260" is not 69260.0
```

- [ ] **Step 2: Port both.** Copy the arithmetic as written; `assert` becomes `CompareError`.
- [ ] **Step 3: Prove it on run 14.** For all eight destinations, `paired(<dest>...calc-1.49.13__xenon, <dest>...calc-1.50.0)` against `es_work\run14_layout\record_<dest>.json`, ignoring only `dest`, `archive`, `csv_sha256` and `gz_sha256`. First check that all sixteen files are on this disk. Run three at a time; each takes a minute or two. Expected: 8 of 8 equal, field for field.
- [ ] **Step 4: Prove `identical` on run 12.** Compare two archives it can fairly call the same: a copy of one with only its provenance columns changed. Expected: IDENTICAL. Change one digit in the last row. Expected: DIFFER, naming the column.
- [ ] **Step 5:** Commit: `The two comparisons, checked against run 14's own records`.

### Task 7: The guards

**Files:** Create `runtool\guards.py`, `tests\test_guards.py`.

**Interfaces (Produces):**
- `MODEL_PATHS = ("master.py", "modules", "run_pipeline.py", "requirements.txt", "requirements-rust.txt")`: the one place that changes when Stage 4 moves out.
- `calc_version(model: str) -> str` and `price_release(model: str) -> str`, read from the source text by `ast`, never by importing.
- `pins(model) -> dict[str, str]`, from `requirements.txt`; `pin_problem(model) -> str | None`, comparing each with the installed package's version and recorded git tag.
- `snapshot(settings, places) -> dict`: package versions (those pinned, plus numpy and pandas), the sha256 of both Rust binaries, of every input file, and of `run.toml`.
- `problem(settings, places, launched: dict | None) -> str | None`: the first reason a cell must not start.

- [ ] **Step 1: Write the failing tests**, each on a small made-up git checkout, each expecting `problem` to name the thing:

```python
def test_clean_checkout_passes(): assert problem(s, p, launched) is None
def test_edited_model_file(): ...        # modules/calc.py changed
def test_untracked_model_file(): ...     # a new modules/x.py
def test_docs_commit_is_fine(): ...      # README committed after `commit`: still None
def test_changed_input(): ...            # one byte of a transportation table
def test_changed_package(): ...          # launched says pandas 2.3.3, now 3.0.5
def test_run_toml_edited_after_launch(): ...
def test_low_disk(monkeypatch): ...      # under 8 GB on the work or the archive drive
def test_destination_without_prices(): ...   # not in the price release's manifest
def test_pins_are_read_without_importing(): assert "master" not in sys.modules
def test_a_wrong_pin_is_named_with_both_tags(): ...
```

- [ ] **Step 2: Implement** `git diff --name-only <commit> -- <MODEL_PATHS>` plus `git ls-files --others --exclude-standard`, both read-only. Inputs are `asteroid_catalog.csv`, `transportation/` and `mineral_value/<price release>/`. The pin check runs **first**.
- [ ] **Step 3: Run them.** Expected: PASS. Commit: `Everything that must still be true before a cell`.

### Task 8: One cell

**Files:** Create `runtool\archive.py`, `runtool\modelcell.py`, `runtool\onecell.py`, `tests\test_archive.py`, `tests\test_onecell.py`.

**Interfaces (Produces):**
- `store(csv_path, archive_path, note: Callable[[dict], None]) -> dict` with `csv_sha256`, `gz_sha256`. Writes `<archive>.part`, reads it back, calls `note` with the sha256, renames without replacing, then deletes the CSV.
- `modelcell.py`: run as a child, takes one JSON argument (`model, inputs, output, destination, ore, search, workers, rows`), prints `CELL DONE <name> rows <n>`.
- `run_cell(settings, places, cell, rows=0) -> int`: 0 done, 3 a guard stopped it, 4 the result cannot be trusted, else the child's code. Writes `<work>/<run>/state/<cell>.json`; appends `cell,rc` to `<work>/<run>/cells.csv`.

- [ ] **Step 1: Write the failing tests.** The child is replaced by a small script that writes a CSV and a log.

```python
def test_store_never_replaces(): ...                    # existing archive untouched, ArchiveTaken raised
def test_store_refuses_a_damaged_copy(monkeypatch): ... # read-back differs: no archive, CSV kept
def test_taken_name_stops_before_the_child_runs(): assert rc == 3 and child_ran == []
def test_killed_after_rename_is_recognised(): ...       # state holds the sha256, archive matches: rc 0, child not run
def test_killed_while_compressing_is_archived_not_rerun(): ...
def test_a_foreign_archive_is_not_adopted(): ...        # state holds another sha256: rc 3
def test_log_without_rust_is_not_trusted(): assert rc == 4
def test_stale_tables_are_not_trusted(): ...            # "written by a different build" in the log: rc 4
def test_destination_mismatch_is_not_trusted(): ...     # "MISMATCH" in the log: rc 4
def test_reference_online_only_needs_download(): assert rc == 3
def test_results_run_records_no_wall_clock(): assert state["wall_s"] is None
```

- [ ] **Step 2: Write `modelcell.py`** from run 12's `cell.py`. It sets `ECONOMICSPACE_RUST=1` before any import; goes through `run_pipeline`'s `load_master`, `build_parser`, `resolve`, `apply_preset`, `check_defaults_preset`, `print_banner` and `preflight`; checks the price table's sha256; refuses a missing Rust part or a planted build. `cfg.apply()` points `input_dir` and `output_dir` at the live folder, so both are set **after** it, and asserted.
- [ ] **Step 3: Write `onecell.py`** and port run 12's `timed_run` for `purpose = "timing"`. `"results"` runs at idle priority. State files are replaced atomically and retried while OneDrive or a reader holds them.
- [ ] **Step 4: Run the tests.** Expected: PASS. Commit: `One cell: guarded, archived once, compared`.
- [ ] **Step 5: The same cell as the pipeline's.** In `SMALL`, 300 rows for `cislunar`, all four cells: `run_pipeline.py --stages 4 --output <scratch copy of its inputs>` and `run_cell(..., rows=300)`. Expected: the two CSVs of each pair are the same bytes. `SMALL`'s live files have the same sha256 before and after.

### Task 9: The commands

**Files:** Create `runs.py`, `_drive_run.py`, `runtool\record.py`, `requirements.txt` (`quietqueue @ ...@v0.1.0`, pandas, psutil), `tests\test_commands.py`, `tests\test_record.py`.

**Interfaces:** Consumes Tasks 5 to 8, `quietqueue.supervise`, `run_queue`, `Job` and `memwatch.watch`. Produces the six commands in the spec, with `--economicspace`, `--inputs`, `--cells`, `--work` and `--download`.

- [ ] **Step 1: Write the failing tests**

```python
def test_check_runs_nothing_and_exits_1_on_a_problem(): ...
def test_check_says_how_much_would_be_downloaded(): ...
def test_start_smokes_first(): ...                       # smoke fails: nothing detached, exit 1
def test_start_twice_starts_once(): ...                  # says which run is going
def test_driver_skips_finished_cells(): ...
def test_a_stopped_guard_fails_every_later_cell_fast(): ...
def test_status_names_the_reason(): ...
def test_record_refuses_an_unfinished_run(): ...
def test_record_holds_no_local_path(): assert "Users" not in text and ":\\" not in text
def test_check_9_reads_a_timing_record(): ...            # economicspace's _measured_cells_on_disk finds all cells
def test_check_9_ignores_a_results_record(): ...         # finds none, raises nothing
```

- [ ] **Step 2: Implement.** `start` refuses a `run.toml` that is not committed, checks, smokes, writes `launch.json` from `snapshot`, puts the run's name and places in the environment, and calls `supervise("_drive_run.py", ...)`. The driver's file name is unlike the old `run_queue.py`, so neither guard mistakes the other. The memory watcher is a daemon thread of the driver, so it ends with it.
- [ ] **Step 3: `record.json`** has run 12's keys: `campaign`, `commit`, `master_version`, `mode`, `workers`, `catalog_rows_evaluated`, `pins`, `binaries`, `launched`, `finished` and `done`, with each cell's comparison beside it, and archives by file name only.
- [ ] **Step 4: Run them.** Expected: PASS. Commit: `check, smoke, start, status, record, compare`.

### Task 10: The names contract and CI

**Files:** Modify `ES\verify_docs.py` (check 18); create `NEW\tests\test_contract.py`, `NEW\.github\workflows\tests.yml`.

- [ ] **Step 1:** Add a literal `RUNS_READS: Dict[str, tuple]` beside `WORKSHEET_READS`, with keys `"run_pipeline"`, `"master"` and `"calc"`, holding what `modelcell.py` reads. Check 18 resolves each and reports `(spaceruns)`. Plant `"_NOT_A_NAME"`. Expected: it fails and names it. Its own small pull request, merged when the user agrees.
- [ ] **Step 2:** `test_contract.py` holds the list to the attribute names `modelcell.py` takes, by AST, **both** ways. A missing list fails, never skips.
- [ ] **Step 3:** CI on Windows and Linux: this repository and economicspace side by side, `python -m pytest -q`, and the hooks job. Commit: `Hold the names this tool reads to economicspace's list`.

### Task 11: The proof, and v0.2.0

- [ ] **Step 1: Every guard on a real cell**, one planted fault at a time, in `SMALL` with 300 rows: a changed model file; a changed input; another package version (a throwaway venv, never the shared Python); Python instead of Rust; too little disk (the limit raised above what is free); a taken archive name; a damaged archive; an online-only comparison; a work folder inside OneDrive. Expected: nine refusals, each naming its cause, and no archive written.
- [ ] **Step 2: Kill a run twice**, by the process ids this run recorded and no others: once inside a cell, once while compressing. Start it again each time. Expected: it finishes, no finished cell runs twice, and every archive equals an undisturbed run's.
- [ ] **Step 3: Close the console** that ran `start`. Expected: the run carries on.
- [ ] **Step 4:** Finish `README.md` (a run from first file to release note) and `CLAUDE.md`. Record in `CHANGELOG.md` what was proved and that the DGX Spark was not tried. One fresh review of the whole of Part 2. Tag `v0.2.0`.

### Task 12: One real cell, then the old runner goes

- [ ] **Step 1: One full cell.** `lunar_surface`, `benef/on`, from a clone at the commit run 14 measured, label `spaceruns-check`, `compare_with = "calc-1.50.0"`, `compare = "identical"`. Run 14 took under half an hour for this cell. Only when nothing else is running Stage 4. Expected: IDENTICAL. Then ask the user whether to keep or delete the extra archive of about 365 MB.
- [ ] **Step 2: Scheduled tasks.** Ask the user, then remove `economicspace_campaign`, `economicspace_memwatch`, `economicspace_run10`, `_run11` and `_run12`. Look at each task's action and state again first; none may be running.
- [ ] **Step 3: Copy `logs/_queue.log` across again.** It is still being written to, so its later lines go in as a new commit. Check `results.csv` still equals the copy in `history/`.
- [ ] **Step 4: Remove from economicspace**, on a branch: `run_cell.py`, `run_queue.py`, `_supervisor.py`, `memwatch.py`, `quietqueue_pin.py`, `_pause.ps1`, `results.csv`, `logs/_queue.log`, `requirements-campaign.txt`, and `psutil` from `requirements-lock.txt`.
- [ ] **Step 5: Everything that offered it.**
  - `run.sh`: `campaign` prints that runs start from `spaceruns` and exits 1; `requirements-campaign.txt` leaves both installs and the `grep`; the header comment.
  - `Dockerfile`: the copy, the install, `CAMPAIGN_WORKERS` and their comments. `campaign/cells` stays, because the worksheet reads archives there.
  - `SPARK_SETUP.md`: the runner row, the queue section and the memory note, saying plainly that the new tool has not been tried there.
  - `verify_docs.py`: the runner's files in `CAMPAIGN_PY`, and `requirements-campaign.txt` at line 1059. `README.md` lines 95 to 99. `CITATIONS.md` line 1183. `rust/es_core/HANDOFF.md` line 293, which tells its reader to use `run_cell.py`. `CLAUDE.md`: the quietqueue row, "Things that destroy work", the entry points. A release note and `MASTER_VERSION`.
- [ ] **Step 6: Check it.** `py verify_docs.py`, `py tree_check.py`, `py -c "import master"`, `bash -n run.sh`, `./run.sh campaign` (expected: the message, exit 1). `git grep -nE "run_queue|run_cell\.py|quietqueue|requirements-campaign|_supervisor|memwatch"`: every hit is history or points to `spaceruns`. `verify.py`'s own `run_cell` function stays.
- [ ] **Step 7: Open the pull request** with the size before and after. Merge when CI is green and the user agrees. Update the memory index.

**To undo:** Tasks 5 to 11 touch economicspace only by an unused list. After Task 12, revert its one pull request; the scheduled tasks would have to be made again by hand, so save each one's XML to `W` before removing it.
