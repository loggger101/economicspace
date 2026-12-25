# The rest of the split: findings and proposals

Status: **finished 2026-12-24.** All four pieces are out: the worksheet (master
v1.102.0), the campaign records and the run tool (v1.103.0 and v1.104.0),
Stage 4 (v1.105.0) and the older release notes (v1.106.0). Each has its own
design beside this one, and [the decision log](../2026-12-24-repo-split-decisions.md)
holds what was decided on the way and what is still open. The text below is the
proposal as it stood before them. On 2026-12-22 the revised worksheet proof,
keeping `bitsame.py` here and the CI check were approved, and the rest was for
discussion. Sizes and file contents are from
`origin/engine-layout-search` at `0b099a3`; commit counts cover the 273
non-merge commits from 1 October to 22 December 2026.

## The order, revised

| was | now | piece | change |
|---|---|---|---|
| 0 | 0 | PR 264 merges | none |
| 1 | - | `bitsame.py` to samebytes | **drop it** |
| 2 | 1 | worksheet and frozen tables | none to scope; the proof is redesigned (see its plan) |
| 3 | 2 | campaign records | a records repo, then one kept run tool |
| 4 | 3 | Stage 4 | takes four checks out of `campaign/` with it |
| - | 4 | release notes | **new**: half of what is left |

After pieces 1 to 3 economicspace falls from 9.3 MB to about 2.2 MB of tracked
files.

## `bitsame.py`: leave it where it is

- samebytes takes a rule once two or more projects have written it. Only
  `rust/es_core` uses this one.
- It is 80 lines, and it leaves economicspace with Stage 4 anyway. Moving it
  first would mean two moves and a samebytes release for no gain.
- **It does have real gaps**, confirmed by running it: `{1: x}` equals
  `{1.0: x}`, `{0.0: x}` equals `{-0.0: x}`, `{1}` equals `{1.0}`, and a numpy
  array raises. Whether any gate compares such a value is not known.
- Proposal: fix the gaps in place, with their cases added to its self-check, in
  the next change that re-runs the Rust gate.

## Campaign records

`campaign/` without the worksheet is three different things:

| what | files | size | where it belongs |
|---|---|---|---|
| records of finished runs | `logs/`, `memory.csv`, `results.csv`, `archive-2026-08*`, `population/`, `FINDINGS.md`, `ANALYSIS.txt`, and the scripts that only read them (`analyse.py`, `population.py`, `extra_checks.py`, `rig_bounds.py`) | about 1.3 MB, 14% | the records repo |
| checks on the model | `bound_destinations.py`, `catalog_cache_check.py`, `cargo_golden.py`, `composition_range.py` | 40 KB | with Stage 4 |
| the runner | `run_cell.py`, `run_queue.py`, `_supervisor.py`, `memwatch.py`, `quietqueue_pin.py`, `_pause.ps1` | 27 KB | see below |

- **The committed runner is not what runs campaigns now.** `results.csv` and
  `memory.csv` last changed on 13 September. Every numbered run looked at since
  23 September has its own hand-written `drive.py` and usually `cell.py`, in
  folders git does not track (`asteroid_pipeline/_run*`, `es_work`). Run 14's
  `record.py` also makes the release note's comparison table.
- **Why it was bypassed**, from its code: `run_cell.py` replaces the live Stage 2
  table and the live result; it cannot be pointed at another checkout or input
  folder; it names an archive without its release, so a re-measurement would
  overwrite the first; and it compares nothing with the release before.
  Of its parts, only `_supervisor.py` still shows launches in `_queue.log`.
- `./run.sh campaign`, the Dockerfile and `SPARK_SETUP.md` still offer the old
  runner, so whatever replaces it has to answer for them.
- **Chosen 2026-12-22: the history plus one kept run tool**, the history first.
  Design: `2026-12-22-campaign-records-split-design.md`, approved.
- `memory.csv` is 466 KB, 5% of the repository, and has not grown since
  September.
- Two readers have to keep working: the worksheet reads `results.csv` (one line
  in its `roots.py`), and `verify_docs.py` check 9 holds
  `MEASURED_CELL_SECONDS` to a file in `logs/`. The log of the run that a
  current constant quotes should stay beside the constant.
- The 61 GB of archived cells are not in git and do not move. 52 GB of them are
  online-only in OneDrive.

## Stage 4

What moves: `modules/calc.py`, `rust/es_core/`, `verify.py`, `MODEL.md`, the
four model checks above, and Stage 4's changelog. economicspace keeps a thin
`modules/calc.py`, as it does for Stages 2 and 3.

**It is less tangled than expected.** Of 160 commits that touched the engine
(`calc.py`, `verify.py` or `rust/`):

| also touched | commits |
|---|---|
| `master.py` | 73 |
| other app or adapter code | 31 |
| the worksheet | 23 |

**What makes it the hard one:**

1. **A longer chain of pins.** economicspace would pin the engine, which pins
   spacevalue, which pins spacecost, each by exact tag. A spacecost change then
   takes one more release to arrive.
2. **`verify.py` reads the model through `master`.** Checks 1 to 5, 7 and 8
   have to read the engine directly instead. Check 6 tests Stage 2's table and
   stays.
3. **The Rust crate builds from this checkout.** It would install from git with
   `#subdirectory=rust/es_core`, as spacevalue's Rust binding already does.
4. **Worker processes import `modules.calc` by name**, and `calc.py` takes its
   package guard and output folder from `modules/_runtime.py`.
5. **The worksheet cites `calc.py` by line.** It already cites files in
   installed packages, so this should be a new root and new labels.

Proof: full cells byte-identical before and after, the Rust gate, and the
worksheet's `--check`.

Open when this was written: the name; whether `verify.py` splits or moves whole;
whether the engine gets its own version line or keeps calc's. All three are
answered in [its design](2026-12-24-stage4-split-design.md).

## Release notes

Designed, approved and built on 2026-12-24 (master v1.106.0):
[2026-12-24-release-notes-design.md](2026-12-24-release-notes-design.md).

Not in the original plan. Once the three pieces are out, `versions.md`
(1.13 MB) is about half of what remains and `LESSONS.md` (0.35 MB) another
sixth. Parts have an obvious owner already: Stage 4's changelog (77 KB) with
the engine, and the 2026-09 population detail and cost matrices (112 KB) with
the campaign records. Moving any more needs a decision, because `versions.md`
is the only copy of every superseded number.

## Done for this note

Read-only, apart from one throwaway clone in a scratch folder used to dry-run
the worksheet's history split. No test suite, gate or page build was run.
