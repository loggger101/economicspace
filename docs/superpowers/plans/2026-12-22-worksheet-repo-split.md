# Worksheet Repo Split Implementation Plan

**Status: done 2026-12-24**, as master v1.102.0 ([PR 265](https://github.com/loggger101/economicspace/pull/265) and [PR 266](https://github.com/loggger101/economicspace/pull/266)) and [spacesheet](https://github.com/loggger101/spacesheet). This is a record, not a to-do list: nothing here is left to run, and the boxes were never ticked. Where the work departed from it, [the decision log](../2026-12-24-repo-split-decisions.md) says so.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Move the worksheet and the frozen tables out of economicspace into a new public repository, `spacesheet`, and prove every page is unchanged.

**Architecture:** `spacesheet` is a tool run from its own checkout and pointed at an economicspace checkout. One new file, `roots.py`, decides where everything is and how paths print. The scripts keep their names and line numbers, so pages from before and after can be compared after a written list of expected rewrites.

**Tech Stack:** Python (`py`), pandas, pytest, samebytes 0.5.0, git filter-repo, GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-12-22-worksheet-repo-split-design.md`

## Global Constraints

- Do not start until PR 264 is merged, its full cells have finished, and `git -C economicspace status` shows no uncommitted worksheet edits. Re-check every line number below against that commit: they are from `origin/engine-layout-search` at `0b099a3`.
- No model number moves and no module's `pipeline_version` changes.
- No tidying of the worksheet's code. In the path change (Task 4), every line of the three scripts keeps its line number.
- Frozen CSV bytes are never edited. Never run Stages 1 to 3. Never `git stash`.
- Never run page builds beside a Stage 4 cell.
- Build in `C:\Users\<user>\es_work\spacesheet_split\` (outside OneDrive). Below, `W` is that folder, `ES` is `C:\Users\<user>\OneDrive\Documents\GitHub\economicspace`, `NEW` is `W\spacesheet`.
- `spacesheet` pins none of spacecost, spacevalue or samebytes for its scripts; the checkout holds them. CI and hooks name samebytes `v0.5.0`.
- Printed console strings are ASCII. Every definition has a docstring.
- `ES` stays untouched except by Tasks 5 and 9.
- **Most archived runs are not on this disk.** On 2026-12-22, 125 of the 154 files under `ES\campaign\cells` (52 GB) were online-only in OneDrive, with 56 GB free. Opening one downloads it. Only `small_checkout.py` (Task 1) may open them, one at a time, and it hands each back. Never run `--every-winner` or `--sweep` on `ES` itself.

**Revised 2026-12-22 after a dry run and a second read of the code; the user approved these changes the same day:**

- the proof runs on a small checkout (Task 1), because of the online-only archives;
- pages are compared before `typeset` runs, not after (Task 1, Step 3);
- the printed width is checked, because every path label gets longer (Task 8);
- a page that is only newer than the worksheet exits 3, not 1 (Task 7);
- an automatic check of the worksheet is added to economicspace's CI (Task 9, Step 6).

The dry run did Task 2's Steps 1 to 3 in a throwaway clone of `0b099a3`: 92 files, every blob hash equal, the same commit counts (68, 68 and 39 for the three scripts), 140 commits, under 1 MB of history.

**One change from the spec:** it has a single economicspace pull request, at the end. The names contract must exist before the new repo's CI can test against it, so it goes first in a small additive pull request (Task 5). The removal is still the last step.

## Review Focus

1. `--economicspace` names a folder that is not economicspace: stop with the path and the three ways to set it; never fall through to another checkout. (Task 3)
2. The checkout is a worktree or clone with another folder name: pages still print `economicspace/...`. (Task 3)
3. A relative `--economicspace` with `--every-winner`, whose child processes run in another directory: children use the same absolute checkout. (Task 3)
4. A path on another drive, or in a sibling such as `economicspace-old`: not labelled as inside economicspace, and no exception. (Task 3)
5. The outside-reader filter (`_OWN_NOTES`) deletes everything up to `economicspace/`: a row note holding a path on this machine must still print no local path and keep the new prefix. (Task 4)

## File Structure

| file in `NEW` | responsibility |
|---|---|
| `roots.py` | finds the model checkout; names every root; turns paths into printed labels and back; the stated calc version |
| `worked_calculation.py`, `worked_calculation_doc.py`, `verification_sheet.py` | moved; only paths, labels and the version notice change |
| `published.csv`, `frozen/stage2/`, `frozen/stage3/` | moved data |
| `tools/capture_pages.py` | builds and saves both documents for a list of jobs, from either repo |
| `tools/compare_pages.py` | the written list of expected rewrites, and the comparison |
| `tests/test_roots.py`, `test_source_rules.py`, `test_contract.py`, `test_compare_pages.py` | source-only tests, run in CI |
| `README.md`, `CLAUDE.md`, `CITATIONS.md`, `CHANGELOG.md`, `LICENSE`, `.gitattributes`, `.gitignore`, `.githooks/`, `.github/workflows/tests.yml` | docs and scaffolding |

---

### Task 1: The page tools and the "before" pages

**Files:** Create `W\tools\capture_pages.py`, `W\tools\compare_pages.py`, `W\tools\test_compare_pages.py` (moved into `NEW` in Task 2).

**Interfaces:**
- Produces: `capture_pages.py --scripts DIR --make-jobs jobs.json`; `capture_pages.py --scripts DIR --jobs jobs.json --out DIR [--workers N]`; `compare_pages.expected(html: str) -> str`; `compare_pages.strip_volatile(html: str) -> str`; `compare_pages.py BEFORE AFTER` (exit 0 only if every page matches).

- [ ] **Step 1: Write the failing tests** in `test_compare_pages.py`

```python
@pytest.mark.parametrize("old, new", [
    ("campaign/worked_calculation.py:105", "spacesheet/worked_calculation.py:105"),
    ("campaign/verification_sheet.py", "spacesheet/verification_sheet.py"),
    ("campaign/published.csv", "spacesheet/published.csv"),
    ("campaign/stage2/PROVENANCE.md", "spacesheet/frozen/stage2/PROVENANCE.md"),
    ("campaign/stage3/spacecost-0.23.0/propellants.csv",
     "spacesheet/frozen/stage3/spacecost-0.23.0/propellants.csv"),
    ("campaign/cells/x.csv.gz", "economicspace/campaign/cells/x.csv.gz"),
    ("modules/calc.py:251", "economicspace/modules/calc.py:251"),
    ("asteroid_pipeline/transportation/propellants.csv",
     "economicspace/asteroid_pipeline/transportation/propellants.csv"),
    ("<b>CITATIONS.md</b> section 1", "<b>economicspace/CITATIONS.md</b> section 1"),
    ("CITATIONS.md says outright", "economicspace/CITATIONS.md says outright"),
    ("as CITATIONS.md section 4 lists them", "as spacesheet/CITATIONS.md lists them"),
])
def test_expected_rewrites(old, new):
    assert expected(old) == new

def test_a_changed_number_is_not_hidden():
    assert strip_volatile(expected("<td>1.5</td>")) != strip_volatile("<td>1.6</td>")

def test_a_missing_page_fails(tmp_path):
    # before/ holds a.html, after/ is empty
    assert main([str(before), str(after)]) == 1

def test_two_empty_folders_fail(tmp_path):
    assert main([str(before), str(after)]) == 1
```

- [ ] **Step 2: Run them.** `py -m pytest W\tools -q`. Expected: FAIL, module not found.
- [ ] **Step 3: Write `compare_pages.py`.** One ordered table of `(regex, replacement)` for the rewrites above. `strip_volatile` replaces only: the `Generated YYYY-MM-DD` date in both documents, the header's `built` date, and the sheet footer's commit clause (`at economicspace commit <code>...</code>`; after the split, `at spacesheet commit <code>...</code> and economicspace commit <code>...</code>`). Print the first differing line of each page that fails, and the count compared.
- [ ] **Step 4: Run the tests.** Expected: PASS.
- [ ] **Step 5: Write `capture_pages.py`.** It imports the scripts from `--scripts` and nothing else from this project. `--make-jobs` lists `(path, None)` for each path of `verification_sheet.every_winner_sources()`, plus `(path, designation)` for each covering mission the small checkout recorded (Step 6). `--jobs` runs each job in its own process: `row = W.run_winner(path, designation)`, `out = W.build(row, basename)`, then saves
  - `<n>.sheet.html`: `V.document(out, V.build_sheet(out))`, **without** `typeset`;
  - `<n>.doc.html`: `D.document(out)`;
  - `<n>.json`: the counts in `out["check"]`, and whether `V.typeset` ran on the page without raising;
  - `<n>.refused.txt` instead, when the script refuses, so a refusal that changes is a difference.

  Why before `typeset`: it puts `<wbr>` inside every token over 20 characters. A label such as `modules/calc.py:251` is shorter than that and `economicspace/modules/calc.py:251` is not, so finished pages differ in markup wherever a path is printed, and no list of path rewrites matches a path already cut into pieces.
- [ ] **Step 6: Write `small_checkout.py` and build `W\es`.** Real rows and real files, cut to the lines a page reads.
  - `W\es` is a plain clone of economicspace at the merged commit. It never moves, so Task 5 cannot change what the pages read.
  - For each archive in `ES\campaign\cells`, one at a time: stop if under 20 GB is free; note whether it is online-only; read it once for `scan_shapes`, the winner and one concentrating row; write the header and those lines, byte for byte, to the same relative name; then, if it was online-only, hand it back (`attrib +U -P <file>`). Resumable: a finished archive is skipped.
  - Choose the covering missions with `worked_calculation.cover(found, 40)` over the shapes of **all** archives, and keep those rows too. The old command only ever scanned eight sources.
  - `asteroid_pipeline`: copy manifests, `transportation/`, `mineral_value/` and the live tables whole. Cut each `asteroid_catalog.csv` (live and `_inputs_backup_*`) to its header, first row and every line naming a wanted body. Copy the one `asteroid_catalog.parquet` whole, because its manifest's sha256 is checked.
  - Copies, never links: deleting `W` must not be able to reach `ES`.
  - Print the archives done, the lines kept and the bytes. Expected: 154 or more archives, and every one that was online-only is online-only again.
- [ ] **Step 7: Prove the small checkout answers like the real one.** For six archives already on this disk, from at least four calc versions, build both pages from `ES` and from `W\es`. Expected: identical apart from the population counts, which the smaller file cannot give, and which are named in the comparison.
- [ ] **Step 8: Build every "before" page**, in the background, after timing three jobs with `--workers 3`:
  `py W\tools\capture_pages.py --scripts W\es\campaign --jobs W\jobs.json --out W\before`
  Expected: two pages and one JSON per job, or one refusal. Keep the six full-size pages from Step 7 as `W\before_full`.
- [ ] **Step 9: Build ten jobs again into `W\before2` and compare without the rewrites** (`--same-repo`, which applies only `strip_volatile`). Expected: 10 of 10 equal. If not, a page depends on something unlisted; find it before going on.
- [ ] **Step 10: Save the "before" check results**, run in `W\es`: `verification_sheet.py --every-winner`, `--self-test`, `--sweep`, `worked_calculation.py --sweep --audit`, and `campaign/stage2/mineral_value-1.7.1/replay.py`, each output to `W\before\*.txt`; and `verification_sheet.py --pdf` on five pages, keeping the "widest element" and page count it prints.

### Task 2: The new repository, with history

**Files:** Create `NEW` and its scaffolding.

- [ ] **Step 1: Clone and filter.**

```bash
git clone --no-local https://github.com/loggger101/economicspace "$NEW" && cd "$NEW"
git filter-repo \
  --path campaign/worked_calculation.py --path campaign/worked_calculation_doc.py \
  --path campaign/verification_sheet.py --path campaign/published.csv \
  --path campaign/stage2/ --path campaign/stage3/ \
  --path-rename campaign/stage2/:frozen/stage2/ \
  --path-rename campaign/stage3/:frozen/stage3/ \
  --path-rename campaign/:
```

- [ ] **Step 2: Prove the bytes.** Compare `git ls-files -s` blob hashes in `NEW` with `ES` under the renames. Expected: every file of `campaign/stage2`, `campaign/stage3`, `published.csv` and the three scripts, same count, same hash. Save as `W\blobs.txt`.
- [ ] **Step 3: Check the history.** `git log --oneline -- verification_sheet.py | wc -l` equals the same count for `campaign/verification_sheet.py` in `ES`.
- [ ] **Step 4: Add scaffolding.** `LICENSE` (economicspace's MIT text), `.gitattributes` (economicspace's lines for `*.py *.md *.txt *.yml *.yaml .gitignore .gitattributes .githooks/*`, nothing for `*.csv`, as there), `.gitignore` (quietqueue's, plus the five generated page files), `.githooks/` from `samebytes.hooks.install`, `tools/` and `tests/test_compare_pages.py` from Task 1.
- [ ] **Step 5:** `py -m samebytes hooks check .` and `py -m pytest -q`. Expected: both pass. Commit: `Scaffold spacesheet around the history split from economicspace`.

### Task 3: `roots.py`

**Files:** Create `NEW\roots.py`, `NEW\tests\test_roots.py`.

**Interfaces (Produces):**
- `HERE`, `MODEL`, `RECORDS`, `FROZEN: str`, absolute. `RECORDS = MODEL/campaign`, `FROZEN = HERE/frozen`.
- `DERIVES_CALC: str`, the calc stamp at the split commit (`"1.50.0"` if PR 264 is the latest).
- `find_model(argv: list, env: Mapping, here: str) -> str`: `--economicspace PATH` or `--economicspace=PATH`, else `ECONOMICSPACE_DIR`, else `../economicspace`. The first one given decides, right or wrong. Valid means it holds `master.py` and `modules/calc.py`; otherwise `sys.exit` naming the path tried.
- `label(path: str) -> str | None`: `spacesheet/...` or `economicspace/...` with forward slashes, else None.
- `resolve(text: str) -> str | None`: the inverse.
- `unchecked(stamp) -> str`: `""` when the stamp is at or below `DERIVES_CALC`, else `"calc <stamp> is newer than calc <DERIVES_CALC>, the newest release this worksheet has been checked against"`. A stamp that does not parse as numbers is also unchecked.

- [ ] **Step 1: Write the failing tests**

```python
def test_flag_beats_env_beats_sibling(tmp_path): ...      # three valid fakes; flag wins, then env, then sibling
def test_a_wrong_flag_never_falls_through(tmp_path):      # bad flag, valid env and sibling
    with pytest.raises(SystemExit) as e: find_model(["--economicspace", str(bad)], env, here)
    assert str(bad) in str(e.value) and "ECONOMICSPACE_DIR" in str(e.value)
def test_relative_flag_becomes_absolute(tmp_path, monkeypatch):
    assert os.path.isabs(find_model(["--economicspace=../es"], {}, here))
def test_children_inherit_the_checkout():
    # a child started with cwd elsewhere imports roots and prints MODEL
    assert child_model == roots.MODEL and os.environ["ECONOMICSPACE_DIR"] == roots.MODEL
def test_label_ignores_the_folder_name(monkeypatch, tmp_path):
    monkeypatch.setattr(roots, "MODEL", str(tmp_path / "some-worktree"))
    assert roots.label(str(tmp_path / "some-worktree/modules/calc.py")) == "economicspace/modules/calc.py"
def test_label_outside_is_none():
    assert roots.label(roots.MODEL + "-old/modules/calc.py") is None
    assert roots.label("Q:/other/calc.py") is None
def test_label_and_resolve_are_inverses():                # roots.py, frozen/stage3/PROVENANCE.md, modules/calc.py
def test_unchecked():
    assert roots.unchecked(roots.DERIVES_CALC) == "" and roots.unchecked("1.17.7") == ""
    assert "99.0.0" in roots.unchecked("99.0.0") and roots.unchecked("?") != ""
```

- [ ] **Step 2: Run them.** Expected: FAIL, no module `roots`.
- [ ] **Step 3: Write `roots.py`.** At import: resolve `MODEL`, set `os.environ["ECONOMICSPACE_DIR"]`, and put `HERE` then `MODEL` at the front of `sys.path`, `HERE` first.
- [ ] **Step 4: Run them.** Expected: PASS. Commit: `roots.py: find economicspace, name every path`.

### Task 4: Point the three scripts at the roots

**Files:** Modify `NEW\worked_calculation.py`, `verification_sheet.py`, `worked_calculation_doc.py`, `frozen/stage2/mineral_value-1.7.1/replay.py`; add `NEW\CITATIONS.md`, `NEW\tests\test_source_rules.py`.

**Interfaces:** Consumes Task 3. Produces the same command lines as before, plus `--economicspace PATH` on both scripts.

- [ ] **Step 1: Write the failing test** in `test_source_rules.py`

```python
SCRIPTS = ("worked_calculation.py", "worked_calculation_doc.py", "verification_sheet.py")

@pytest.mark.parametrize("name", SCRIPTS)
def test_no_old_locations(name):
    text = (HERE / name).read_text(encoding="utf-8")
    assert not re.search(r"campaign/(stage[23]|worked_calculation|verification_sheet|published)", text)

def test_reader_filter_keeps_the_prefix():
    import verification_sheet as V
    assert V.for_a_reader(r"C:\Users\x\GitHub\economicspace\modules/calc.py") == "economicspace/modules/calc.py"
    assert V.for_a_reader(r"C:\Users\x\GitHub\spacesheet\published.csv") == "spacesheet/published.csv"
    assert V.for_a_reader("spacesheet/frozen/stage3/x.csv") == "spacesheet/frozen/stage3/x.csv"
```

- [ ] **Step 2: Run it.** Expected: FAIL.
- [ ] **Step 3: Change the imports, line for line.** In `worked_calculation.py`, rewrite the 11 lines from `import pandas as pd` to `sys.path.insert(0, ROOT)` as 11 lines: import `roots`, then `ui_meta` and `master` (they hold the package pins), then pandas, spacecost and samebytes; then `ROOT = roots.MODEL`, `CAMP = roots.RECORDS`, `LEDGER`. In `verification_sheet.py`, the three lines at 60 to 62 become `import roots`, `ROOT = roots.MODEL`, `HERE = roots.HERE`.
- [ ] **Step 4: Change the locations.**
  - `CAMP, "stage2"` and `CAMP, "stage3"` become `roots.FROZEN, "stage2"` / `"stage3"`.
  - `published.csv`, `worked_calculation.py`, `worked_calculation_doc.py`, both `--out` defaults, and the glob over frozen Stage 3 tables (line 9275) use `HERE`.
  - `bibliography()` reads `HERE/CITATIONS.md`. The new `CITATIONS.md` holds the two subsections of economicspace's section 4 verbatim, headings included, followed by a `---` line, because `BIB_HEADING` and the parser look for exactly those.
  - `loc_path` and `repo_path` use `roots.label` first; `resolve_loc` uses `roots.resolve` first; site-packages stays as it is.
  - `replay.py` takes the checkout from `roots.MODEL` (add the repo root to `sys.path` first).
- [ ] **Step 5: Change the printed labels** to the forms in Task 1's table, in strings, docstrings and comments, and the tests that match on them: the three `startswith("campaign/stage3")` on the frozen set, the one in `live_row_sources`, `startswith("campaign/worked_calculation.py")`, and `startswith(("modules/", _SITE))`, which becomes `("economicspace/modules/", _SITE)`. The first `_OWN_NOTES` rule keeps the repository's own prefix, for both repositories.
- [ ] **Step 6: Both commits in the footer.** `source_commit()` gains a `cwd` argument; the footer reads `at spacesheet commit <code>..</code> and economicspace commit <code>..</code>`, and its re-run line names `py verification_sheet.py`. Add that last rewrite to `compare_pages.expected`.
- [ ] **Step 7: Prove lines did not move.** `git diff --numstat HEAD` shows equal added and removed counts for each script. The `--economicspace` argument takes the place of an existing line break inside `main`, or is added below every line a page cites (`cite_code` and `code_line` targets are module constants above `main`).
- [ ] **Step 8:** `py -m pytest -q`, then `py verification_sheet.py --economicspace W\es --check` and `py worked_calculation.py --economicspace W\es --verify --audit`. Expected: all pass. Commit: `Read economicspace from a checkout, and the frozen tables from here`.

### Task 5: The names contract, in economicspace

**Files:** Modify `ES\verify_docs.py` (check 18), on a branch in a worktree outside OneDrive.

**Interfaces (Produces):** a module-level literal `WORKSHEET_READS: Dict[str, tuple]` with keys `"master"` and `"ui_meta"`, readable with `ast.literal_eval`.

- [ ] **Step 1: Add `WORKSHEET_READS`.** `"master"` is the sorted union of the names `master_reads` finds in the two scripts (25 and 2 names on PR 264's branch, 25 in all). `"ui_meta"` is `("CONFIG_SOURCES", "PATH_FIELDS", "scrape_field_docs")`. Its comment says who reads it and that removing a name means changing spacesheet first.
- [ ] **Step 2: Resolve every name in check 18**, reporting `master.<name> (spacesheet)` when one is missing. Add the count to its printed line.
- [ ] **Step 3: Plant a fault.** Add `"_NOT_A_NAME"`, run `py verify_docs.py`. Expected: check 18 fails and names it. Remove it. Expected: all checks pass.
- [ ] **Step 4:** Commit, push, open the pull request, and merge it when CI is green and the user agrees. This adds a list and changes nothing else.

### Task 6: The rules that move from `verify_docs.py`, and the contract test

**Files:** Create `NEW\tests\test_contract.py`; extend `NEW\tests\test_source_rules.py`; create `NEW\.github\workflows\tests.yml`.

**Interfaces:** Consumes `worked_calculation.prose_numbers`, `TYPED_OK`, `model_borrows`, `BORROWED`, and `WORKSHEET_READS` from Task 5.

- [ ] **Step 1: Write the tests**

```python
def test_no_number_typed_into_prose():            # was verify_docs check 14
    assert W.prose_numbers(str(HERE / "worked_calculation_doc.py")) == []
def test_every_borrow_is_registered():            # was check 16
    borrows, findings = W.model_borrows(str(HERE / "worked_calculation.py"))
    assert borrows and findings == []
def test_contract_matches_what_is_read():         # both directions
    assert reads("master") == set(contract["master"])
    assert reads("ui_meta") == set(contract["ui_meta"])
def test_docstrings(): ...                        # samebytes.source.docstrings over every .py
def test_git_pins_agree(): ...                    # samebytes.docs.pins over CI, README, CLAUDE
```

`reads(module)` returns attribute names taken from any alias of `module` in the two scripts, by AST, following `import x as y`. `contract` is `ast.literal_eval` of the assignment in `MODEL/verify_docs.py`; if it is absent the test **fails**, never skips.

- [ ] **Step 2: Run them.** Expected: PASS.
- [ ] **Step 3: Plant each fault alone and see its test fail:** a `para("about 0.93 of it")` in the renderer; a `master._phase_value` read in the derivation; a name deleted from a copy of `verify_docs.py`. Revert each.
- [ ] **Step 4: Write CI.** Ubuntu and Windows, Python 3.14: check out this repo and `loggger101/economicspace` side by side; install that checkout's `requirements-lock.txt`, `requirements.txt` and `requirements-verify.txt` in one resolve, plus pytest; `python -m pytest -q`; and the `hooks` job as quietqueue has it. Commit: `Bring the prose, borrow and contract checks here`.

### Task 7: The version notice

**Files:** Modify `NEW\verification_sheet.py`, `NEW\worked_calculation.py`; test in `NEW\tests\test_source_rules.py`.

- [ ] **Step 1: Write the failing tests.** `version_notice("99.0.0")` returns a `<p class='blurb'>` holding `roots.unchecked("99.0.0")`; `version_notice(roots.DERIVES_CALC) == ""`.
- [ ] **Step 2: Add `version_notice(stamp) -> str` to `verification_sheet.py`**, below every cited line, and print it in `document()` straight after the subject card, outside the parts the number checks read. An empty notice leaves the page unchanged.
- [ ] **Step 3: Make checking fail.** `verification_sheet.py --check` and `worked_calculation.py --verify` print `*** NOT CHECKED AT THIS VERSION: <text> ***` when `roots.unchecked(stamp)` is not empty, after every other report has run. They return 3 when that is the only complaint and 1 when anything else is wrong, so a calc release that changed no equation can be told from one that did. Without those flags the page is still written.
- [ ] **Step 4: Prove it end to end:** set `DERIVES_CALC` to `"1.0.0"`, run `--check` on the live catalog. Expected: every other line clean, the notice, exit 3. Restore it. Expected: exit 0. Commit: `Say when a row is newer than this worksheet`.

### Task 8: The proof

- [ ] **Step 1: Build the "after" pages** from the same small checkout and jobs, in the background, with `ECONOMICSPACE_DIR=W\es`:
  `py NEW\tools\capture_pages.py --scripts NEW --jobs W\jobs.json --out W\after`
  and the six full-size pages of Task 1 Step 7 with `ECONOMICSPACE_DIR=ES`, into `W\after_full`.
- [ ] **Step 2: Compare.** `py NEW\tools\compare_pages.py W\before W\after`, and the same for the two `_full` folders. Expected: every page equal, the count equal to Task 1's, same refusals. Any other difference is a defect in the split: fix it and rebuild those pages. Add a rewrite only for a path or a commit, never for a value.
- [ ] **Step 3: Compare the checks.** Run Task 1 Step 10's commands from `NEW`. Expected: the same results; `replay.py` prints IDENTICAL for all five tables; the five printed pages have nothing past the paper's edge. The labels are longer, so the page count may rise; record it, and if anything runs past the edge, fix the label's break points, not the font.
- [ ] **Step 4: Plant the remaining faults, each alone, in a scratch copy of `NEW`:** change one frozen Stage 3 value a page reads (expected: a page differs, or its check fails); `--economicspace` at an empty folder (expected: refusal naming it).
- [ ] **Step 5: Write the result** in `NEW\CHANGELOG.md`: both commits, pages compared, pages equal, refusals, faults planted and caught.

### Task 9: Documents, publishing, and the removal

**Files:** Create `NEW\README.md`, `NEW\CLAUDE.md`, finish `CITATIONS.md`, `CHANGELOG.md`; then modify `ES`.

- [ ] **Step 1: Write the new repo's documents.** `README.md`: what it is, how to point it at economicspace, the command list and the worksheet parts of `campaign/README.md`. `CLAUDE.md`: the 99-line section moved whole, with paths corrected, plus three rules: the release step, the two in-force registers and freezing old Stage 3 tables before a repin, and when to raise `DERIVES_CALC` (after `--check` is clean on a row at the new version in every other respect).
- [ ] **Step 2: Put the repo in place.** Create the public GitHub repo `loggger101/spacesheet`, push `main` and wait for CI to pass. Tag `v0.1.0`. Clone it to `C:\Users\<user>\OneDrive\Documents\GitHub\spacesheet`, set `core.hooksPath`, and run `--check` with no `--economicspace`, which proves the sibling default.
- [ ] **Step 3: Remove the files from economicspace**, on a branch: the moved paths and their `.gitignore` lines; checks 14 and 16 with their docstring entries (numbers stay unused, and the docstring and README table say so); the three scripts from `CAMPAIGN_PY`. Keep generated pages on disk; they are untracked and the user's.
- [ ] **Step 4: Update economicspace's docs.**
  - `CLAUDE.md`: a `spacesheet` row in the repository table; the 99-line section replaced by the release step ("before merging a calc change, run spacesheet's `--check` against this branch; if an equation changed, its change is ready first and merges just after"); "Adding a destination" step 4; the "Things that destroy work" lines on `campaign/stage2/` and `stage3/`.
  - `CITATIONS.md` section 4: the two subsections become one sentence and a link; section 7's `published.csv` mention points there.
  - `README.md`, `campaign/README.md`, and comments in `modules/mineral_value.py`, `modules/transportation.py`, `ui_meta.py`, `verify.py`, `campaign/run_cell.py`, `rust/es_core/COMBO_LOOP.md`.
  - `versions.md`: a master release note and `MASTER_VERSION`, stating that no module stamp and no number moved. Older notes keep their old paths.
- [ ] **Step 5: Check it.** `py verify_docs.py`, `py tree_check.py`, `py -c "import master"`. Then `git grep -nE "worked_calculation|verification_sheet|published\.csv|campaign/stage[23]"`: every hit is history (`versions.md`, `LESSONS.md`, the campaign archive) or points to spacesheet. Then `NEW`'s tests and one `--check` against this branch.
- [ ] **Step 6: Give the worksheet its first automatic check.** Today nothing runs it unless someone remembers. economicspace's `rust.yml` already installs Stages 1 to 3 from their pins and runs Stage 4 on 300 rows (`e2e_rust.py`), so the inputs of a page are on that machine. Add a step to that job: check out spacesheet, at the branch with the pull request's own name if there is one and at `main` otherwise, and run `verification_sheet.py --check` on that output. Exit 0 and 3 pass; 1 fails.
  - First prove it by hand on Linux through `workflow_dispatch`: the worksheet reads `asteroid_pipeline/`, while the job writes to `$W/out`, and it has never been run on that machine's memory or on a 300-row file.
  - Then plant a changed equation in `calc.py` on a scratch branch. Expected: the step fails.
  - If either cannot be made to work, leave the step out, say so in the release note, and keep the hand-run release step. The split does not depend on it.
- [ ] **Step 7: Open the pull request**, with the proof's counts and the before and after repo size. Merge when CI is green and the user agrees. Update the memory index and CLAUDE.md's mention of the repo list.

**To undo:** before Step 7, delete `W` and the new repo; economicspace holds only an unused list. After it, revert that one pull request.
