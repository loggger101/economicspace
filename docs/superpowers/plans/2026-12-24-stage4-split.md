# Stage 4 Split Implementation Plan

**Status: done 2026-12-24**, as master v1.105.0 ([PR 270](https://github.com/loggger101/economicspace/pull/270)) and [spacemission](https://github.com/loggger101/spacemission). The constraints below stop at open pull requests and a private repository; the merge and the publishing came after. This is a record, not a to-do list: nothing here is left to run, and the boxes were never ticked. Where the work departed from it, [the decision log](../2026-12-24-repo-split-decisions.md) says so.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Move the mission search and cost model, its Rust and its checks out of economicspace into an installable package, `spacemission`, without moving one output byte.

**Architecture:** `spacemission` is a pinned package, as spacecost and spacevalue are. economicspace keeps `modules/calc.py` as an adapter that puts the package's own module object in its place. The engine is run and checked in its own repository by `stage4.py`.

**Tech Stack:** Python 3.11 or later, numpy, pandas, spacevalue 0.9.2, Rust (es_core, pyo3), samebytes 0.5.0, pytest, git filter-repo, GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-12-24-stage4-split-design.md`

## Global Constraints

- Start only when the worksheet and campaign records splits have merged. Start from economicspace's `main` at that point; call it `BASE`.
- **It ends at open pull requests. Nothing here is merged, and the new repository stays private**, until the user says otherwise.
- No output byte changes. `CalcConfig.pipeline_version` stays what `BASE` has.
- Never run Stages 1 to 3 in `ES`. Never `git stash`. Nothing long runs beside a Stage 4 cell someone else started.
- `W` is `C:\Users\<user>\es_work\spacemission_split\` (outside OneDrive); `NEW` is `W\spacemission`; `EDIT` is `W\economicspace`, a clone on branch `stage4-to-spacemission`; `OLD` is `W\old`, a clone at `BASE`, never edited; `ES` is the user's checkout, not touched.
- The shared Python is not changed. Everything runs from `W\venv`, holding the versions `requirements-lock.txt` names and an `es_core` built from `BASE`.
- Moved files keep their text. An edit to one is on the list in Task 2 or Task 3, or it is not made.
- Printed strings are ASCII. Every definition has a docstring.

## Review Focus

1. A harness sets a switch on `modules.calc` (`calc._NATIVE_FRAME = False`) or the dashboard writes a config field: the engine that runs must see it. (Task 4)
2. The dashboard is `__main__`: a worker must import `spacemission.calc` and never the app, and must print nothing. (Task 4)
3. Another version of `spacemission`, an editable copy, or a stale `es_core` is installed: refused or reinstalled as spacevalue's is, with a message that names both tags. (Task 4)
4. `python modules/calc.py` and `ASTEROID_PIPELINE_OUTPUT_DIR` behave as before, and the engine and the application never disagree about the default folder. (Task 4)
5. A gate or a check that finds nothing to run in its new place must fail, not pass. (Tasks 3 and 5)

## File Structure

| in `NEW` | from | responsibility |
|---|---|---|
| `spacemission/calc.py` | `modules/calc.py` | the model |
| `spacemission/_runtime.py` | new, 80 lines | console encoding, silent workers, default folder, the spacevalue pin, what an application registers |
| `spacemission/__init__.py` | new | `__version__`; imports nothing |
| `stage4.py` | new | Stage 4 from this repository, with `run_pipeline.py`'s Stage 4 flags |
| `rust/es_core/` | same path | the Rust, its harnesses and its gate |
| `verify.py` | `verify.py` | checks 1 to 5, 7 and 8, numbers kept |
| `checks/` | `campaign/` | `bound_destinations.py`, `cargo_golden.py`, `catalog_cache_check.py`, `composition_range.py` |
| `check_docs.py` | parts of `verify_docs.py` | MODEL.md against the config, field help, docstrings, pins |
| `MODEL.md`, `requirements-rust.txt`, `.github/workflows/rust.yml` | same paths | |
| `tests/` | new | `test_runtime.py`, `test_stage4.py`, `test_consumer_contract.py` |

| in `EDIT` | change |
|---|---|
| `modules/calc.py` | the adapter, about 60 lines |
| `modules/_runtime.py`, `requirements.txt`, `requirements-rust.txt` | the pin |
| `verify.py` | check 6 and `--help` saying where the rest went |
| `ui_meta.py`, `verify_docs.py` | read `spacemission.calc.__file__` |
| the docs | links to the new address; CLAUDE.md's engine rules move |

---

### Task 1: The new repository, with history

- [ ] **Step 1: Clone `BASE` and filter** with `git filter-repo` to the paths in the first table, renaming `modules/calc.py` to `spacemission/calc.py` and the four `campaign/` files to `checks/`.
- [ ] **Step 2: Prove the bytes.** Every blob hash equals `BASE`'s under the rename. Expected: same count, all equal. `git log --oneline -- spacemission/calc.py | wc -l` equals the count for `modules/calc.py`.
- [ ] **Step 3: Scaffold:** `LICENSE`, `.gitattributes`, `.gitignore`, `.githooks/` from samebytes, `CITATIONS.md` (the sections `modules/calc.py` and MODEL.md name), `CHANGELOG.md`. Commit.

### Task 2: The package

**Interfaces (Produces):**
- `spacemission._runtime.DEFAULT_OUTPUT_DIR: str`, the rule `modules/_runtime.py` has today.
- `register(owners: Mapping[str, ModuleType], source: Callable[[], dict]) -> None`: Stages 1 to 3's modules by the names `_CATALOG_PROVENANCE` uses, and the application's own `source_commit`.
- `owner(name: str) -> ModuleType | None`; `application_commit() -> dict | None`.
- `require(required: list[str]) -> None`: refuses a `spacevalue` that is not the one this package's own metadata asks for. It never installs: pip and the adapter do.

The whole list of edits to `spacemission/calc.py`:

| where | edit |
|---|---|
| the import of `_runtime` and `install()` | `from . import _runtime`, then `require()`; the script form goes |
| `stamp_check` | `_runtime.owner(owner)` for the `sys.modules` lookup |
| `write_result_manifest` | `git_commit` and `git_dirty` from the application when one registered, else this checkout's; `engine_version` and `engine_commit` beside them |
| `if __name__ == "__main__"` | becomes `def preview(config)`, called by `stage4.py` and by the adapter |

- [ ] **Step 1: Write the failing tests** in `test_runtime.py`

```python
def test_default_folder_follows_the_variable_then_the_current_folder(): ...
def test_nothing_is_registered_until_an_application_does(): assert owner("catalog") is None
def test_register_answers_by_name(): ...
def test_another_spacevalue_is_refused_with_both_versions(): ...
def test_a_worker_prints_nothing(): ...          # ASTEROID_PIPELINE_WORKER=1 in a child: stdout is empty
def test_importing_the_package_imports_no_model(): assert "spacemission.calc" not in sys.modules
```

- [ ] **Step 2: Run them.** Expected: FAIL, no `spacemission._runtime`.
- [ ] **Step 3: Implement**, and `pyproject.toml`: name `spacemission`, version `0.1.0`, dependencies `numpy`, `pandas` and `spacevalue @ git+...@<BASE's tag>`.
- [ ] **Step 4: Run them.** Expected: PASS.
- [ ] **Step 5: Show the edit list is the whole edit.** `git diff <filtered head> -- spacemission/calc.py` holds the four hunks above and nothing else. Commit.

### Task 3: Stage 4 from its own repository

**Interfaces (Produces):** `stage4.main(argv: list | None = None) -> int`. Flags: every Stage 4 flag `run_pipeline.py` has, same names and defaults, plus `--inputs PATH` (default `../economicspace/asteroid_pipeline`) and `--output PATH` (required). It refuses an output inside the inputs, a destination the installed price table was not built for, and a missing input, each by name.

- [ ] **Step 1: Write the failing tests** in `test_stage4.py`: output inside inputs refused; destination mismatch exits 2 naming both; each flag reaches the config field it names; `--stages 4` is accepted and any other stage refused by name, so a harness's command line still works.
- [ ] **Step 2: Implement.** One table of `(flag, config field)` so the test can walk it.
- [ ] **Step 3: Rewire the harnesses in `rust/es_core/`:** `import modules.calc as calc` becomes `import spacemission.calc as calc`; `run_pipeline.main()` becomes `stage4.main()`; nothing else in them changes. `git grep -nE "run_pipeline|modules" rust` finds only documentation of past runs.
- [ ] **Step 4: `verify.py`** drops check 6 and reads `spacemission.calc` where it read `master`. Its list, README section and check numbers keep their numbers, with 6 marked as economicspace's. The four files in `checks/` the same way.
- [ ] **Step 5: Run it.** `verify.py invariants`; `verify_helpers.py --grid`; `bitsame.py`; the three `synth` comparisons; `shadow_rust.py` on 40 rows. Expected: each passes, and each prints a count above zero.
- [ ] **Step 6: Plant one fault in each harness that has `--expect-defect`** (the gate's own plants). Expected: every plant hit. Commit.

### Task 4: The adapter

**Files:** `EDIT\modules\calc.py`, `modules\_runtime.py`, `requirements.txt`, `requirements-rust.txt`, `tests\test_stage4_adapter.py`.

- [ ] **Step 1: Write the failing tests**

```python
def test_one_object(): assert modules.calc is spacemission.calc and master.CALC_CONFIG is spacemission.calc.CONFIG
def test_a_switch_set_here_is_the_engines(): ...           # set modules.calc._NATIVE_FRAME, read the engine's global
def test_stages_1_to_3_are_registered(): ...               # stamp_check names a planted stale table
def test_the_manifest_names_both_commits(): ...
def test_default_folders_agree(): ...                      # and the adapter raises when they are made to differ
def test_a_worker_imports_the_engine_and_not_this_repository(): ...   # a pool of 2 under a __main__ with no spec:
                                                           # each reports sys.modules; "master", "modules" and "ui" absent
def test_another_tag_is_named_with_both(): ...
```

- [ ] **Step 2: Implement.** The pin guard, then the folder check, then `register`, then `sys.modules[__name__] = spacemission.calc`. Run as a script it calls `preview(CONFIG)`.
- [ ] **Step 3:** The spec for `spacemission` in `PIP_SPEC` is the tag. While the repository is private and untagged, the tests run against `NEW` installed from a local tag by `git+file:///`, and the final spec is written last.
- [ ] **Step 4: Run them, `py verify_docs.py` and `import master`.** Expected: PASS. Commit.

### Task 5: The checks and docs on both sides

- [ ] **Step 1: List every check in `verify_docs.py` that reads calc, MODEL.md or `rust/`** and give each a place: stays, moves, or splits. Write the list in the pull request. No check may be on neither side.
- [ ] **Step 2: Move them** into `NEW\check_docs.py`, keeping their code, and plant one fault for each. Expected: each fails and names it.
- [ ] **Step 3: Docs.** MODEL.md keeps its headings; its links into economicspace become full addresses. In `EDIT`, links to `MODEL.md` and `rust/` point at `NEW`. CLAUDE.md's engine rules ("The model", "Code traps", "Measured and declined", the reading rules a run needs) move to `NEW\CLAUDE.md`, and one row and the pin rule replace them.
- [ ] **Step 4: CI.** `NEW`: `rust.yml` with its inputs from an economicspace checkout's Stages 1 to 3; `check_docs.py`; pytest on Windows and Linux. `EDIT`: `verify.yml` as it is.
- [ ] **Step 5:** A release note and `MASTER_VERSION` in `EDIT`. No module stamp moves. Commit both.

### Task 6: The proof

- [ ] **Step 1: 300 rows, all eight destinations, four cells, Rust and Python:** `OLD` against `EDIT` with `NEW` installed. Expected: 64 pairs of CSVs, byte-identical. Four at a time, idle priority.
- [ ] **Step 2: Two full cells**, `lunar_surface` `raw/off` and `benef/on`, by spaceruns' tool against run 12's or run 14's archive or, where a stamp differs, against `OLD`. Expected: IDENTICAL.
- [ ] **Step 3: The whole gate**, `gate_all.sh`, from `NEW`. Expected: every line OK, plants included, and as many lines as at `BASE`.
- [ ] **Step 4: `verify.py`** in `NEW` against a baseline taken in `OLD`. Expected: all seven pass.
- [ ] **Step 5: The dashboard.** Start it from `EDIT`; run 50 rows; every Stage 4 field shows help. Expected: no error in its log, and the same CSV as the command line's.
- [ ] **Step 6: spacesheet and spaceruns.** spacesheet cites calc by line: a branch there gives it the new root and label, and its `--check` passes on a row the pair wrote. spaceruns' `MODEL_PATHS` and `RUNS_READS` gain the pin. Open a pull request in each; do not merge.

### Task 7: The pull request

- [ ] **Step 1: Create the repository, private.** Push, tag `v0.1.0`, and write the tag into `EDIT`'s pins.
- [ ] **Step 2: One fresh review** of `NEW` and `EDIT` on the most capable model available, then one pass of fixes.
- [ ] **Step 3: Open economicspace's pull request.** Say what moved, what was proved, the size before and after, that its checks stay red until `spacemission` is public because GitHub cannot install a private package, and what the user has to decide: make it public, then merge the four in order (spacemission's tag, spacesheet, spaceruns, economicspace).
- [ ] **Step 4: Stop.** Do not merge.

**To undo:** close the pull requests. Nothing in `ES` changed.
