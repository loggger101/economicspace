# Each package's pin in one place: the design

2026-12-26. Release 1 of 2; the second is
[the engine's own version](2026-12-26-engine-version-design.md). Neither needs
the other, and this one goes first because it is one repository.

**Status: approved by the user on 2026-12-26.**

## What it is for

A repin of spacecost, spacevalue or spacemission should be one line.

Today each tag is typed in five places: `requirements.txt`, `PIP_SPEC` in
`modules/_runtime.py`, and prose in README, CITATIONS.md and CLAUDE.md. Check 7
of `verify_docs.py` exists largely to hold the copies together, down to the word
"five" in two documents. samebytes, spaceview and quietlaunch already do it the
other way: one line in a requirements file, which the code reads.

- **Goals**: `requirements.txt` is the only place these three tags are typed; a
  second copy anywhere is a finding; a pin that cannot be read stops the run and
  says which line is missing.
- **Not goals**: a new version of any package; `catalog_release` and
  `price_release`, which are settings with a dashboard field and stay as they
  are; quietlaunch's pin, which `launch_ui.py` reads by itself on purpose.
- **Would make it a failure**: pip asked for a package without its tag; a check
  that stops checking; a number that moves.

## Approaches

| | what it is | for and against |
|---|---|---|
| **A. Read the line (chosen)** | `PIP_SPEC` is filled from `requirements.txt` by `_read_pin`, as it is for samebytes and spaceview; the prose names the file and not the tag | the code exists, and it deletes more than it adds. The documents no longer show the tag: a reader follows a link to the line |
| B. A command that edits every copy | `repin spacecost v0.25.0` | keeps the tag in the prose; a new tool to look after, and CLAUDE.md already warns that a pattern cannot tell a pin from a date in prose |
| C. Leave it | check 7 catches a missed copy | it does catch it, one failed run at a time |

The user chose to do this on 2026-12-26; A over B is this document's proposal.

## What changes

1. **`modules/_runtime.py`.** One table says which file holds each package's
   line: spacecost, spacevalue and spacemission in `requirements.txt`, samebytes
   in `requirements-verify.txt`, spaceview in `requirements-ui.txt`. `PIP_SPEC`
   keeps its name and shape, because tests and two harnesses read it.

2. **A pin that cannot be read is refused.** This is the one new rule, and it
   closes a hole that is already there. When a read line is missing, `install()`
   falls back to the bare name: with samebytes' line deleted it asks pip for
   `samebytes`, which means PyPI. None of the five names is registered there
   (checked 2026-12-26), so today that fails, and anybody could register one.
   The typed `PIP_SPEC` is what protects the other three, so taking it out
   without this rule would spread the hole. `install()` raises, before it asks
   pip for anything, naming the file and the line it wants. It does so even when
   the package imports, since a tag nobody can read is a tag nobody checked.

3. **`verify_docs.py` check 7.** The three packages join `PINNED_ONCE`. What goes:
   the comparison of copies for them, the prose claims it required, and the
   spelled count with its word list. What comes: a tag stated in README,
   CLAUDE.md or CITATIONS.md in the old "pinned to tag" form is a finding, so a
   copy cannot creep back. A tag that is history, such as README's "at calc
   1.50.1 (spacecost `v0.24.0`...)" beside a measurement, is not a pin and stays.

4. **The documents.** README's three "in all five places" paragraphs become a
   sentence each that links to `requirements.txt`. CLAUDE.md's three "typed in
   five places" sentences become one rule: *a repin is one line in
   `requirements.txt`*. CITATIONS.md and the Stage 3 changelog's "where a new
   entry goes" follow, and so does the comment at the top of `requirements.txt`.

5. **A master release**, v1.110.2, with its note. No module's stamp moves: no
   output changes.

## How it is shown to work

- The three tags read from `requirements.txt` equal the ones typed today
  (already tried in a scratch copy).
- Plants, each of which must be caught: a pin line deleted, doubled, and without
  its tag, for each of the five packages, with pip replaced by a recorder that
  must never be asked for a bare name; a second copy of a tag in a Python file;
  a tag put back in each of the three documents.
- `tests/test_first_run.py` still passes: a computer with nothing but Python asks
  for the tagged address first.
- `verify_docs.py`, `pytest tests`, CI, and one import from an empty virtual
  environment, since that is where first-run faults have hidden before.

## What to know before saying yes

- **`modules/` copied out of the repository without `requirements.txt` no longer
  installs its packages.** It stops and says which file it needs. Today it would
  work from the typed copy.
- Nothing outside this repository breaks. spacemission's CI edits the tag in both
  files; after this, its edit of the second finds nothing, which is harmless.
- Two sentences elsewhere go stale: spacecost's README ("`requirements.txt` and
  `PIP_SPEC`") and the `economicspace-pipeline` skill ("typed in five places").
  Each is a one-line fix in its own repository, made after this is merged.

## Left to the builder

The wording of messages and prose, where in `_runtime.py` the table sits, and
whether `tree_check.py` and `platform_check.py` keep their own check for a missing
samebytes line now that `install()` refuses.
