# Campaign records and a kept run tool

Status: **built and merged 2026-12-24** as master v1.103.0, the records
([PR 268](https://github.com/loggger101/economicspace/pull/268)), and
v1.104.0, the old runner
([PR 269](https://github.com/loggger101/economicspace/pull/269)), with
[spaceruns](https://github.com/loggger101/spaceruns).
Approved 2026-12-22. The text is the design as it stood before the work.
Written 2026-12-22 from `origin/engine-layout-search` at `0b099a3`. The user
chose this approach (records plus a run tool) the same day. It starts after the
worksheet split has merged.

## Why

- economicspace should be smaller and made of independent repositories.
  `campaign/` without the worksheet is 1.3 MB, 14% of its tracked files, and
  nearly all of it describes runs that finished months ago.
- The code behind recent full runs is not in git. Every numbered run since
  23 September was driven by its own hand-written scripts, in folders git does
  not track. Losing them would leave results nobody can show the making of.
- Rewriting them each time loses safeguards. Run 12's driver stopped if the
  model code, the packages, the Rust build or the inputs changed under it, or
  if the disk ran low. Runs 13 and 14 have none of those checks in their
  drivers. They pin only calc's version.

## Goals

- A new public repository, **`spaceruns`**, holds every finished run's record,
  with git history, and the scripts that made the numbered runs.
- One kept tool does the next full run: runs the cells, archives them,
  compares them with an earlier release, and writes the record.
- economicspace loses the records and then the old runner.

## Not goals

- No model number moves and no module's stamp changes.
- The archived cells (61 GB, 52 GB of them online-only) are not moved, renamed
  or opened. New archives go where they go now.
- No dashboard, scheduler or cloud running. quietqueue keeps the job of
  surviving closed consoles and reboots.
- The four checks on the model in `campaign/` (`bound_destinations.py`,
  `catalog_cache_check.py`, `cargo_golden.py`, `composition_range.py`) stay
  until Stage 4 moves, and go with it.

## What would make this a failure

- A finished run's record is changed or lost on the way.
- The tool reports a comparison that differs from what the hand-written scripts
  would have reported, and nobody notices.
- A long run dies, or measures the wrong code, in a way the old scripts would
  have caught.

## Approaches considered

**A. Records only.** Move the history and delete the old runner. Smallest, but
every run still needs scripts written for it.

**B. Records and a run tool (chosen).** As A, then one tool grown from the
scripts that already work.

**C. Move everything as it is.** Quickest, but it keeps a runner that writes
over the live result and prices, cannot use another checkout, leaves the
release out of an archive's name and compares nothing.

For the tool itself, extending `run_cell.py` was considered and dropped: each of
those four faults is how it is built, and run 12's scripts already avoid them.

## Step 1: the records move

With their history, by `git filter-repo`, byte for byte:

| from `campaign/` | to |
|---|---|
| `results.csv`, `memory.csv`, `logs/`, `population/`, `archive-2026-08_calc-1.17.7/`, `FINDINGS.md`, `ANALYSIS.txt` | `history/`, same names |
| `analyse.py`, `population.py`, `extra_checks.py`, `rig_bounds.py`, which only read finished runs | `history/` |
| `README.md`, what the worksheet split leaves of it | `history/README.md` |

Then, as new commits:

- **The untracked run scripts are committed as they are**, under
  `history/scripts/<run>/`: the `cell.py`, `drive*.py`, `launch.py`, `stage2.py`
  and `record.py` of runs 3 to 14, 28 files today, about 125 KB. A search for
  passwords, tokens and email addresses found none. Three files hold paths with
  the Windows account name. They are marked as history, not to be run.
- The four reading scripts take the list of destinations from `run_queue.py`
  today. They get their own copy, fixed at the eight it names, and the archive
  folder from `--cells`.

In economicspace, one pull request:

- removes what moved, except **`logs/run12_alldest_calc-1.49.10.progress.json`**.
  `verify_docs.py` check 9 holds the runtime figures in `calc.py` to that file,
  and a figure should sit beside its evidence. A finished run's record never
  changes, so a second copy cannot drift. When a newer run replaces the
  figures, its record replaces this file.
- points links in `README.md`, `versions.md`, `LESSONS.md` and `SPARK_SETUP.md`
  to the new repository, and takes the moved files off `verify_docs.py`'s lists;
- keeps the old runner, **and the two files it still uses**, until step 2 is
  done: `results.csv` and `logs/_queue.log`. The queue skips a cell only because
  `results.csv` says it is finished. Remove that file and `./run.sh campaign`
  would run all 28 finished cells again and write over their archives, which
  exist once and are not in git. Until then `spaceruns` holds a copy of both.

In `spacesheet`, `results.csv` is read from `--records PATH`, else
`SPACERUNS_DIR`, else the folder `spaceruns` beside it. Only `--cell` and the
September archives need it; without it those say what is missing.

## Step 2: the run tool

A run is one folder, `runs/<name>/`, holding two committed files: what was asked
for, and what happened.

```toml
# runs/run15_something/run.toml
description   = "the default cell everywhere, after the ... change"
commit        = "0b099a3"          # the model code this run measures
destinations  = ["cislunar", "geo"]
cells         = ["benef/on"]       # ore state / programme search
purpose       = "results"          # or "timing"
label         = ""                 # added to archive names after calc's version
compare_with  = "calc-1.50.0"      # an archive suffix, or "" for none
compare       = "paired"           # or "identical"
```

| command | does |
|---|---|
| `py runs.py check NAME` | everything a run checks before a cell, and the size of the job; runs nothing |
| `py runs.py smoke NAME` | the first cell on 200 rows, into scratch, through the whole path |
| `py runs.py start NAME` | starts it with no console; safe to repeat, finished cells are skipped |
| `py runs.py status NAME` | done, running, failed, and why it stopped |
| `py runs.py record NAME` | writes `record.json` and prints the release note's table |
| `py runs.py compare OLD NEW` | compares two results directly |

Where things are: the model is `--economicspace`, else `ECONOMICSPACE_DIR`, else
the sibling folder, as in `spacesheet`. Raw output goes to a work folder,
`--work` or `SPACERUNS_WORK`, with no default, and one inside OneDrive is
refused. Archives go to `<economicspace>/campaign/cells`, or `--cells`.

### What it keeps from run 12

- **Before every cell**: model files equal to `commit`; the same packages, Rust
  binaries and input hashes as when the run started; no planted Rust build;
  enough free disk. If any has moved, the run stops and says which.
- The cell goes through `run_pipeline.py`'s own settings and `preflight`, reads
  its price table from the pinned release after checking its sha256, and writes
  only to the work folder. Live results and prices are never touched.
- Rust is required, and the log has to say it was used.
- The archive is written beside its final name, read back, compared by sha256
  and only then renamed. The raw file is deleted after that.
- A cell killed while archiving is archived, not run again. Files that OneDrive
  holds open are retried.
- `purpose = "timing"` runs at normal priority and records cores used, other
  load and time suspended. `"results"` runs at idle priority and records no wall
  clock as a measurement.

### What it adds

- **An existing archive is never replaced.** If the name is taken the run stops
  before the cell, not after it.
- **An online-only archive is not opened silently.** If `compare_with` needs one,
  `check` says how much would be downloaded and the run needs `--download`.
- **The two comparisons are one module.** `identical` is run 12's row-by-row
  comparison without the provenance columns; `paired` is run 14's comparison
  matched by body. Extra columns for one release's question belong in that
  run's own analysis, not here.
- `record.json` keeps the shape check 9 already reads (`done`, with `rc`,
  `calc_version`, `wall_s`, `ore`, `search` and `destination`), so a new run's
  record can be copied into economicspace unchanged. A results run leaves
  `wall_s` empty, and check 9 already ignores a record without one.

quietqueue supplies the detached start, the queue and the memory watcher, at
its present version. Its supervisor starts a script without arguments, so the
run's name is passed in the environment. Its queue reads which cells are
finished from a small CSV in the work folder, and carries on after a failed
cell, so each cell makes its own checks and a moved input fails every remaining
cell quickly, each saying why.

**The checkout's package pins are read as text before anything of the model is
imported.** Importing it installs whatever its pins name into the shared Python,
so pointing the tool at an older checkout would otherwise change the packages
under every other session.

When Stage 4 moves out, the model files and version the tool checks will be in
the engine's repository instead. They are listed in one place for that reason.

The model names the tool reads (`run_pipeline`'s settings functions, and the
Rust switches in `modules.calc`) join the names contract the worksheet split
adds to `verify_docs.py`.

### Then the old runner goes

A second economicspace pull request removes `run_cell.py`, `run_queue.py`,
`_supervisor.py`, `memwatch.py`, `quietqueue_pin.py`, `_pause.ps1`,
`requirements-campaign.txt`, `results.csv` and `logs/_queue.log`, with `psutil`
from the lock file. `_queue.log` is copied across again first, since it is still
being written to. Five scheduled tasks on this PC start `_supervisor.py`:
`economicspace_campaign` and `economicspace_memwatch` (disabled), and
`economicspace_run10`, `_run11` and `_run12` (enabled, for finished runs). They
would fail once it is gone, so they are removed first, with the user's yes. `./run.sh campaign`
prints where campaigns run now and exits 1. The Dockerfile, `SPARK_SETUP.md` and
`CLAUDE.md` are updated to match.

## Proof

**Step 1**

1. Every moved file has the git blob hash it had, and `./run.sh campaign --list`
   still reports 28 of its 32 cells finished.
2. The reading scripts give the same output on archives already on this disk,
   before and after. Any that needs an online-only archive is listed, not
   claimed.
3. The worksheet's checks still pass, with and without `spaceruns` beside it.
4. economicspace's `verify_docs.py`, `tree_check.py` and CI pass.

**Step 2**

1. **The comparison reproduces run 14.** `compare` on its archives and run 13's
   gives, field for field, what run 14's `record_<destination>.json` files say.
   Both sets are on this disk now.
2. **A cell is the same cell.** 300 rows through the tool and through
   `run_pipeline.py` give the same bytes. Both run in the small checkout the
   worksheet split builds, never in the live one: `run_pipeline.py` would
   replace the live result.
3. **Each guard stops a run**, planted one at a time: a changed model file, a
   changed input, another package version, Python instead of Rust, too little
   disk, a taken archive name, a damaged archive, an online-only comparison, a
   work folder inside OneDrive.
4. **A run survives being killed**, once during a cell and once while archiving,
   and finishes with nothing run twice that was already done.
5. The old runner is removed only after one real full cell has been done by the
   tool and agrees with an archive of the same release.

CI runs the pure parts on Windows and Linux with small made-up files:
comparisons, name building, `run.toml` rules, resuming. A real cell needs the
catalogs and stays local. **Not promised:** running on the DGX Spark. The code
avoids Windows-only calls where it can, and says so where it cannot, but nobody
has tried it there.

## Order of work

1. The worksheet split merges.
2. Step 1, published as `spaceruns` v0.1.0, then its economicspace pull request.
3. Step 2, published as v0.2.0; then the runner's removal. If a full run is
   needed before this is ready, it can still use hand-written scripts, and they
   are committed to `history/scripts/` with its record.

Work can stop after step 1 and leave everything usable. Each economicspace pull
request can be reverted on its own.

## Calls made here that are easy to change

- the name `spaceruns`;
- publishing the untracked run scripts as they are;
- full logs stay in the work folder, and only `run.toml` and `record.json` are
  committed for a new run;
- the work folder has no default, so the first use has to name one;
- run settings live in a file rather than on the command line, so what was asked
  for is recorded with the result.
