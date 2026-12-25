# Splitting the worksheet out of economicspace

Status: **built and merged 2026-12-24** as master v1.102.0
([PR 265](https://github.com/loggger101/economicspace/pull/265) and
[PR 266](https://github.com/loggger101/economicspace/pull/266)) and
[spacesheet](https://github.com/loggger101/spacesheet). Approved
2026-12-22, with the revisions marked below approved the same day. The text is
the design as it stood before the work.
Written 2026-12-22 at `29e47ff` (master v1.100.5).

## Why

economicspace should be smaller, made of independent repositories, and should
not carry parts that belong in one that already exists. Stages 1 to 3, the
harness checks, the launcher and the queue runner have already left. This is
the design for the next one. Three more pieces of work follow it, each with
its own design:

| order | piece | goes to | share of tracked bytes |
|---|---|---|---|
| 0 | PR 264 (calc 1.50.0) merges | - | - |
| - | `rust/es_core/bitsame.py` | stays, and leaves with Stage 4 (revised; see the roadmap) | under 1% |
| **2** | **the worksheet and the frozen tables (this document)** | **new repo** | **about 42%** |
| 3 | the campaign runner and its records | new repo | about 14% |
| 4 | Stage 4: `calc.py`, `rust/es_core`, `verify.py` | new repo | about 18% |

Work can stop after any row and leave everything usable.

## Goals

- A new public repository holds the worksheet, with its files' git history.
- Every page it builds is the page economicspace built before the split.
- Every check the worksheet has today still runs, in the repo that can fail it.
- economicspace loses the files, their docs and their checks, and nothing else.

## Not goals

- No model number moves, so no module's `pipeline_version` changes.
- No tidying of the worksheet's code. A large move and a large edit in one
  change cannot be proved identical.
- No rewriting of economicspace's history: `.git` stays about 34 MB.
- The campaign runner, `results.csv`, `logs/` and `cells/` stay until piece 3.

## What would make this a failure

- The worksheet quietly describes a different model version from the one it
  was pointed at.
- The model changes, nobody runs the worksheet, and the independent check on
  the maths is lost without anyone noticing.
- An old run can no longer be derived because its frozen tables went astray.

## Approaches considered

**A. A separate tool that is pointed at an economicspace checkout (chosen).**
It reads the model, the inputs and the archived runs from that checkout.
The page cites `modules/calc.py` by line and reads gigabytes of untracked
inputs, so it needs a real checkout whatever else we do.

**B. A package economicspace pins, like spacecost.** economicspace would pin
the worksheet while the worksheet imports economicspace: a circle, where each
release waits for the other. Nothing in the pipeline imports the worksheet,
so the pin would buy nothing.

**C. A git submodule of economicspace inside the new repo.** It fixes the
model version exactly, but the submodule would hold none of the inputs or
archived runs, so every real use would still need approach A's setting.

## What moves

Everything goes with its history (`git filter-repo`, on a fresh clone outside
OneDrive, as earlier splits kept theirs).

| from economicspace | to the new repo |
|---|---|
| `campaign/worked_calculation.py`, `campaign/worked_calculation_doc.py`, `campaign/verification_sheet.py` | the same names, at the root |
| `campaign/published.csv` | `published.csv` |
| `campaign/stage2/`, `campaign/stage3/`, with both `PROVENANCE.md` files and `replay.py` | `frozen/stage2/`, `frozen/stage3/` |
| `CITATIONS.md` section 4: "Textbook relations the verification worksheet cites" and "Published figures the worksheet sets beside a value" | its own `CITATIONS.md` |
| `CLAUDE.md`, "Worked calculation and verification sheet" | its own `CLAUDE.md` |
| `campaign/README.md`, the worksheet parts | its own `README.md` |
| `verify_docs.py` checks 14 (prose numbers) and 16 (borrowed model names) | its own tests |

Working name: **`spacesheet`**, after spacecost and spacevalue. MIT licence,
public, `CHANGELOG.md`, tagged releases and the synced-folder git hooks, like
the sibling repositories.

The frozen tables go here because the worksheet is the only code that reads
them. Their bytes do not change.

## How it finds economicspace

Today two constants, `ROOT` and `CAMP`, anchor every path. They become three
places, defined once in a new `roots.py`:

- **here**: the new repository (its code, `published.csv`, `frozen/`,
  `CITATIONS.md`);
- **the model**: an economicspace checkout (`master`, `ui_meta`,
  `modules/calc.py`, `asteroid_pipeline/`);
- **the records**: `results.csv` and `cells/`, which is the model checkout's
  `campaign/` until piece 3 changes this one line.

The checkout is `--economicspace PATH`, else the `ECONOMICSPACE_DIR`
environment variable, else the folder `economicspace` beside this repo. If
that has no `master.py`, it stops and says so. The resolved path is written to
the environment, so the separate processes `--sweep` and `--every-winner`
start use the same checkout.

The new repo pins neither spacecost, spacevalue nor samebytes. Importing
`master` and `ui_meta` from the checkout already holds each to the tag that
checkout names, and a second pin could disagree with the run being checked.
So `roots.py` runs first and those imports come before any package import.

`replay.py` reads an old commit of economicspace (`bf1f43d`), so it asks
`roots.py` for the checkout too.

## What the page prints

A page cites its sources by path. Paths in this repo print as
`spacesheet/...` and paths in the model as `economicspace/...`, since one
unprefixed path would no longer say which repo it is in. The footer gives
both commits instead of one.

## Keeping the two in step

This is the real cost of the split. Of the worksheet's 70 commits since
1 October, 32 also changed the model.

1. **A stated version.** The worksheet records the newest calc release it has
   been checked against (`DERIVES_CALC`). A row from a newer calc still
   derives, but the page and `--check` say "not checked at this version" and
   `--check` exits 3 when that is the only complaint (revised from 1, which
   now means something disagrees). Older rows are unaffected: the row decides the run.
2. **A contract on names.** economicspace gets a short list of the `master`
   and `ui_meta` names the worksheet reads, and `verify_docs.py` fails if one
   no longer resolves. The new repo's tests compare that list with what its
   code really reads, in both directions.
3. **A release step.** Today the worksheet is run by hand before a model
   release, and no gate runs it. That stays true, written into
   economicspace's `CLAUDE.md`: before merging a calc change, run the
   worksheet's `--check` against that branch. If an equation changed, the
   worksheet's own change is ready first and merges just after.
   *Revised:* economicspace's CI also runs the worksheet on the 300-row result
   its Rust job already makes, if a trial shows that works. The hand-run step
   stays either way.
4. **Repins need a line there too.** `PRICE_RELEASE_IN_FORCE` and
   `TRANSPORT_STAMP_IN_FORCE` list the day each price release and Stage 3
   stamp came into force, and the worksheet refuses an unlisted one. Where a
   repin replaces Stage 3 tables an archived run read, the old tables are
   frozen into `frozen/stage3/` before the repin overwrites them.

## What changes in economicspace

One pull request, opened only after the new repo passes everything below:

- remove the moved files and their `.gitignore` lines;
- `verify_docs.py`: remove checks 14 and 16 and leave their numbers unused,
  because other docs cite checks by number; take the three scripts off
  `CAMPAIGN_PY`; add the names contract;
- `CLAUDE.md`: replace the 99-line section with a row in the repository table
  and the release step; update "Adding a destination" step 4;
- `README.md`, `CITATIONS.md`, `campaign/README.md` and comments that name
  the moved files: point to the new repo;
- `versions.md`: a master release note. Older notes keep the paths that were
  true when they were written.

spacecost and spacevalue each have a `tests/test_consumer_contract.py` that
already lists the names the worksheet reads from them. Those lists stay as
they are; their wording names the new repo at each package's next release.

## Proof

Build the "before" pages from the merged economicspace commit, then the
"after" pages from the new repo pointed at the same checkout and inputs.

*Revised:* that checkout is a small copy holding the real rows each page reads,
because 125 of the 154 archived runs are online-only in OneDrive. Six full-size
archives are built both ways to show the copy answers like the original. Pages
are compared before line breaks are added, and the printed width is checked.

1. **Same pages.** Cover the best row of every run on disk
   (`--every-winner`) and one page per architecture (`--sweep`). Before
   comparing, apply only a written list of expected changes: the path
   prefixes, the footer's commits and the date. Anything else that differs
   fails. The commit that changes paths keeps every line at its old number,
   so the pages' own line citations do not move.
2. **Same checks.** `--check`, `--self-test`, `--verify` and `--audit` give
   the same results as before, and `replay.py` still reports IDENTICAL.
3. **Same bytes.** Every frozen table and `published.csv` has the git blob
   hash it had in economicspace.
4. **Planted faults are caught**, each one alone: a changed frozen value; a
   number typed into prose; an unregistered model name; a contracted name
   deleted from economicspace; a missing checkout; a calc stamp newer than
   `DERIVES_CALC`.
5. **economicspace still passes** `verify_docs.py`, `tree_check.py` and CI.
   `verify.py` is not needed, because no model file changes except comments.

The new repo's CI checks out economicspace and runs the source-only tests:
the two moved checks, the names contract and the path rules. Building a page
needs the catalogs, so that stays local, as now.

## Order of work

1. Wait for PR 264: it edits all three scripts, and its full cells are
   running on this machine now.
2. Build and keep the "before" pages. Page builds do not run beside a cell.
3. Create the new repo locally from the filtered history; make the path
   change; move the docs and checks; run the proof.
4. Publish the GitHub repo and tag `v0.1.0`.
5. Open the economicspace removal pull request.

Until step 5 merges, economicspace is untouched and the split can be dropped
at no cost. Afterwards, reverting that one pull request restores it.

## Calls made here that are easy to change

- the name `spacesheet`;
- frozen tables live with the worksheet, not with the campaign records;
- the citations only the worksheet uses move with it;
- a newer calc stamp fails `--check` (exit 3) rather than only warning.
