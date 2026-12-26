# Pins in one place: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** the tags of spacecost, spacevalue and spacemission are typed in `requirements.txt` and nowhere else.

**Architecture:** `modules/_runtime.py` has one table of which requirements file holds each package's line, fills `PIP_SPEC` from those lines, and refuses a package whose line it cannot read. `verify_docs.py` check 7 holds every package in that table to exactly one typed copy.

**Tech stack:** Python 3.12 or later, standard library only in `_runtime.py`; pytest.

**Spec:** [the design](../specs/2026-12-26-pins-in-one-place-design.md)

## Global constraints

- No number moves and no module's `pipeline_version` moves. `MASTER_VERSION` becomes `1.110.2`.
- `PIP_SPEC` keeps its name and its shape: `{import name: "git+https://...@vX.Y.Z"}`.
- `_runtime.py` imports the standard library only, and every printed string is ASCII.
- pip is never asked for one of these packages without its tag.
- Work in a clone with a virtual environment of its own; run no stage.

## Review focus

1. A comment after the tag on a pin line (`...@v0.24.0  # why`), which pip allows: read as the tag alone. Task 1.
2. A line with an environment marker, `@main`, or no tag: refused, not half read. Task 1.
3. The package is installed and imports, but its line is gone: still refused. Task 1.
4. A new package added to `requirements.txt` from git and forgotten in the table: pip gets the whole line, tag included. Task 1.
5. A tag beside a measurement in README, which is history: not reported as a pin. Task 2.

### Task 1: read every pin, refuse one that cannot be read

**Files:** modify `modules/_runtime.py`; create `tests/test_pins.py`; add it to `TEST_PY` in `verify_docs.py`.

**Interfaces, produced:** `_runtime.PINNED_IN: dict[str, str]`, import name to file name beside `modules/`, for spacecost, spacevalue, spacemission, samebytes and spaceview. `_runtime._read_pin(path, pkg) -> str | None`, as now. `_runtime.install(required)` raises `RuntimeError` naming the file and the package.

- [ ] **Step 1: the failing tests**, with pip replaced by a recorder:
  - `test_every_pin_is_its_line_in_the_file`: `PIP_SPEC[pkg]` is the one `git+` address on that package's line, for all five.
  - `test_a_pin_nobody_can_read_is_refused[pkg-how]`, `how` in gone, twice, no tag, `@main`, a marker: a fresh interpreter on a copy of the repository's `modules/` and requirements files; `install([pkg])` raises, the message has the file's and the package's name, and pip was asked for nothing. Once with the package missing and once with it importable.
  - `test_a_comment_after_the_tag_is_not_part_of_it`.
  - `test_a_package_the_table_does_not_know_keeps_its_tag`: `_requirement("newpkg")` on `newpkg @ git+https://x/newpkg@v1.0.0` returns the whole line.
- [ ] **Step 2:** `python -m pytest -q tests/test_pins.py`: the refusals fail with pip asked for a bare name.
- [ ] **Step 3:** implement. The table replaces `_READ_PINS` and the typed `PIP_SPEC`; the check in `install()` comes before anything is imported or asked for.
- [ ] **Step 4:** the same command passes, and so does `python -m pytest -q tests`.
- [ ] **Step 5:** commit.

### Task 2: check 7 holds one copy

**Files:** modify `verify_docs.py`, `tests/test_verify_docs.py`.

**Interfaces, consumed:** `_runtime.PINNED_IN`. **Produced:** `verify_docs.pinned_once_findings(root) -> list[str]`, which also reads the prose of `README.md`, `CLAUDE.md` and `CITATIONS.md`.

- [ ] **Step 1: the failing tests**: for each of the five packages, a second copy in another requirements file is one finding that names both files, and no copy is one finding; for each of the three documents, the two old forms ("pinned to tag" and "pinned to a tagged release", each with the
  tag) are findings that name the document; README's "at calc 1.50.1 (spacecost `v0.24.0`" is not.
- [ ] **Step 2:** run them: they fail.
- [ ] **Step 3:** implement, and delete `PINNED_ONCE`, `PIN_COUNT`, `spelled_pin_counts`, the comparison of copies and its word list, and the test of the spelled count.
- [ ] **Step 4:** the tests pass; `python verify_docs.py` now fails, naming the three documents. That is the check seeing the real copies.
- [ ] **Step 5:** commit with task 3, since the check is red until the prose moves.

### Task 3: the documents and the release

**Files:** modify `README.md`, `CLAUDE.md`, `CITATIONS.md`, `requirements.txt` (its comment), `requirements-verify.txt` (its comment, if it still says it is the exception), `versions.md`, `master.py`.

- [ ] **Step 1:** README's three paragraphs say which line pins the package, by a link to `requirements.txt`, and why it matters. CLAUDE.md has one rule for all three. CITATIONS.md names the file. `versions.md`'s "where a new entry goes" follows.
- [ ] **Step 2:** `MASTER_VERSION` 1.110.2 and its note, both halves of the release table included.
- [ ] **Step 3:** `python verify_docs.py` is OK, and `git grep -nE "five places|PIP_SPEC"` over the live documents finds nothing stale.
- [ ] **Step 4:** commit.

### Task 4: prove it

- [ ] An empty virtual environment, no package installed: `import master` installs the three at their tags. Then each of the three tags in `requirements.txt` is changed to an older release, one at a time, and the import reinstalls that one alone.
- [ ] A 300-body Stage 4 run through `run_pipeline.py --stages 4`, on copied tables, before and after: the same bytes.
- [ ] Push, open the pull request, CI green.
