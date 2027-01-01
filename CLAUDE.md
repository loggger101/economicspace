# CLAUDE.md: working in this repo

The rules that will bite you, the invariants, and the decisions that look wrong
and are not. Each rule is one or two lines; the account of how it was learned
is in [LESSONS.md](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/LESSONS.md)
under a heading of the same name (frozen 2026-10-17, read on demand at the tag
`notes-v1.105.0`, never loaded by default).

| file | is the authority for |
|---|---|
| [`README.md`](README.md) | what the pipeline is, how to run and verify it, and the **current** numbers |
| [`versions.md`](versions.md) | every release in a line, the full notes since master v1.101.0, the current stamps' schema (Stage 4's after calc 1.50.0 is spacemission's `CHANGELOG.md`) |
| [the older notes](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md), at the tag `notes-v1.105.0` | every release before that, every superseded number, each module's whole changelog |
| [`CITATIONS.md`](CITATIONS.md) | where each source came from and what it obliges (references, never values: a value's source is cited on the row that carries it) |
| **this file** | how to edit safely |
| [`LESSONS.md`](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/LESSONS.md), at the same tag | the long form behind each rule here, as of 2026-10-17 |
| [`spacecost`](https://github.com/loggger101/spacecost) | Stage 3's reference tables, the delivery-price chains, and the recorded quote snapshots (`spacecost.quotes`) |
| [`spacevalue`](https://github.com/loggger101/spacevalue) | Stage 2's pricing (reference table, destinations, utility, demand, metal quotes), the `prices-*` releases Stage 2 installs, and the installer it installs them with |
| [`spacemission`](https://github.com/loggger101/spacemission) | Stage 4: the model, its settings and how the dashboard shows them (`spacemission.dials`), which input files it needs and whether they are fit (`spacemission.ready`), its Rust engine, `verify.py`, `MODEL.md` (what the model does, charges for, declines and cannot capture), and [the rules for editing it](https://github.com/loggger101/spacemission/blob/main/CLAUDE.md) |
| [`quietlaunch`](https://github.com/loggger101/quietlaunch) | the windowless dashboard launcher `launch_ui.py` hands over to, and its Windows traps |
| [`samebytes`](https://github.com/loggger101/samebytes) | the tree and host-parity checks the shims `tree_check.py` and `platform_check.py` hand over to, `verify_stage2.py`'s exact reader, `verify_docs.py` checks 4, 5, 6, 10, 11 and 12 (`samebytes.docs`, `samebytes.source`), the config-help scraper `ui_meta` calls (`source.field_docs`, so the dashboard installs samebytes too), and the `.githooks/` it copies; pinned by the one line in `requirements-verify.txt`, which `_runtime.install()` reads and auto-installs |
| [`spacesheet`](https://github.com/loggger101/spacesheet) | the verification worksheet and the worked calculation: one mission derived from the equations and held to its row, the published figure beside each quantity, and the Stage 2 and 3 tables frozen before master v1.59.0; it reads this checkout, and spacemission's CI runs its `--check` |
| [`spaceruns`](https://github.com/loggger101/spaceruns) | full Stage 4 runs: the tool that starts, checks and records them (`runs.py`), and the record of every one so far; it queues them on [`quietqueue`](https://github.com/loggger101/quietqueue). The archives stay in `campaign/cells/`, and a published run's are on its release too |
| [`AsteroidCatalog`](https://github.com/loggger101/AsteroidCatalog) | builds and publishes the Stage 1 catalog |
| [`starred-repos`](https://github.com/loggger101/starred-repos) | the audit of 17 external repos and its probes; spaceview's `orbital.py` was taken from it |
| [`spaceview`](https://github.com/loggger101/spaceview) | the dashboard's Results page, which also opens any results file alone, and the small copy of one that spaceruns publishes; pinned by the one line in `requirements-ui.txt`, which `_runtime.install()` reads |

**Keeping this file small is a rule, not a preference.** It quotes no
measurement README carries (`verify_docs.py` check 12 fails on a
line sharing three distinctive figures with it; a lone number gets past it),
types no count it cannot check, and carries no release history. A release
adds its notes to `versions.md` and, if it teaches something, one line here.

## Before you touch anything

- **Never run Stage 1, 2 or 3 to test something else.** Since master v1.59.0
  all three build from pins (catalog release, price release, fuel snapshot) and
  give the same bytes back, but each overwrites its CSVs, and Stage 2 installs
  ONE destination's table over whatever a baseline was measured on. Use
  `--stages 4`. If you must run one, copy `asteroid_pipeline/*.csv` first.
- **The model is not here.** `modules/calc.py` is an adapter; a change to what
  Stage 4 computes is made, argued and released in spacemission, then repinned
  here (see [The stages](#the-stages-live-in-other-repositories)).
- **Never edit `modules/` or `master.py` while a run is going**, from here or
  from spaceruns, which holds its queue to one commit.
- **The tree lives in a synced folder** (OneDrive). Every harness runs
  `tree_check.py` first; read `git show --stat` after every commit, and treat a
  `*-DESKTOP-*` file as the newer side of a sync conflict until diffed. See
  [Environment](#environment).
- **Interpreter:** `py` or `python`; ask the machine (`py -0`,
  `py platform_check.py`) and never type a version into a doc. If `py` says
  "Unable to create process", its registration is stale: use `python`.
- **Run `py verify_docs.py`** (about a second, no inputs) after touching any
  doc, config field, reference table or printed number.

## Build

Nothing is built. `modules/` is a package and `master.py` a hand-written
shim: it imports the four modules, binds the aliases below, holds
`MasterConfig` and `run_full_pipeline`, and forwards every other
`master.<name>` to the module that defines it. The one exception is optional:
Stage 4 runs from Rust **by default**, from a ready-made file it installs at
import (`_runtime.install_engine()`, `requirements-rust.txt`;
`ECONOMICSPACE_RUST=0` forces Python, `=1` requires
Rust), bit-identical, so a harness that means Python sets `=0`.

| module | master's name for it |
|---|---|
| catalog | `CONFIG`->`CATALOG_CONFIG`, `build_catalog`->`build_asteroid_catalog` |
| mineral_value | `CONFIG`->`MINERAL_CONFIG`, `validate`->`validate_minerals` |
| transportation | `CONFIG`->`TRANSPORT_CONFIG`, `validate`->`validate_transport` |
| calc | `CONFIG`->`CALC_CONFIG` |

- A name two modules bind to different objects is **refused**, not resolved
  (`master.CONFIG` raises). Read it from the module, or add an alias here.
  `verify_docs.py` check 18 resolves every `master.<name>` the repo reads.
- The forwarding serves reads from outside. Code inside `master.py` sees only
  what it imports by name.
- **`modules.calc` IS `spacemission.calc`**: the adapter ends by putting the
  package's module in its own place in `sys.modules`, so a switch or a config
  field set through either name is the one the model reads. Never turn that
  into `from spacemission.calc import *`, which is a second set nothing reads.
  Code that loads the file under another name reads it back out of
  `sys.modules`, as `verify_docs.load_modules()` does.
- `modules/__init__.py` imports no module, so running one stage loads that one
  alone. A Stage 4 worker imports `spacemission.calc` and nothing from here
  (`tests/test_stage4_adapter.py`).
- `modules/_runtime.py` holds what every module does first: console encoding,
  the spawned-worker silence, the output directory, `install()` and
  `confirm_overwrite()`. The pin guard inside `install()` is called, never run
  at import, and holds only the packages a module lists, so calc checks
  spacemission's pin and no other.
- `modules/_release.py` is Stage 1's download-and-checksum path. Stage 2 has
  spacevalue install its release, and keeps the pin, the contract and the
  words.
- Each module runs on its own (`python modules/calc.py`) and passes its own
  `_REQUIRED_PKGS` to `_runtime.install()` at import; check 7 holds their union
  to `requirements.txt`.

## Versions and release notes

Current: catalog `1.13.0`, mineral_value `1.26.0`, transportation `1.32.0`,
calc `1.52.0`, master `1.113.1` (checked by `verify_docs.py` check 2; the master
version is `MASTER_VERSION` in `master.py`).

- Each module's `pipeline_version` is stamped into every CSV it writes.
  **Changing any number a run produces means bumping it. Bumping does not mean
  a number moved**: versions.md's "moved without moving a number" table lists
  the stamps that did not.
- A release writes in two places, both in `versions.md`: **Releases** (what it
  did and the measurement that says so) and **Module changelogs** (the stamp,
  its pairing, and the config fields and output columns it adds; that schema
  half is what says whether an archived CSV can answer a question). Never a
  changelog in module comments: `ui_meta` scrapes a field's comment block as
  its dashboard help.
- **An older note is read at its tag**; to search them all,
  `git grep -n WORD notes-v1.105.0 -- versions.md LESSONS.md`. One cannot be
  edited: a correction goes in the note of the release that finds it, naming the
  old one.
- **When `versions.md` passes 250 KB, cut it again**: push a `notes-vX.Y.Z` tag
  on `main` first, then drop the finished notes, keep every line of the Releases
  table, and point the links at the tag (check 19 reads each one there).
- transportation's stamp **is** spacecost's data contract (`DATA_VERSION`),
  inherited with `SpacecostConfig`, and calc's is spacemission's, so a repin
  can move either. A spacemission release that moves no number moves its own
  version and the pin here, not the stamp. Its schema half (config fields,
  output columns) is written in its `CHANGELOG.md`; the note here names that
  release and says what a run here measured.
- Comments, docstrings and console text are not output: no stamp.
- CSVs stamped `1.0.6` / `1.1.4` / `1.3.6` are untrustworthy (two parallel
  repos shipped different code under each). Before building or measuring,
  confirm the branch is up to date with the remote.

## The model's own rules

[spacemission's CLAUDE.md](https://github.com/loggger101/spacemission/blob/main/CLAUDE.md)
holds them: the defaults that moved and how to reproduce an older number, the
load-bearing assumptions not to "fix", how to read a result without fooling
yourself, comparing two runs, the code traps, and what was measured and
declined. Read it before changing Stage 4 and before explaining a number it
wrote. The rules that span the stages are these.

- **`delivery_destination` must agree in Stage 2 and Stage 4**
  (`MINERAL_CONFIG` installs the cargo's prices, `CALC_CONFIG` flies it; in `master.py`
  set `MASTER_CONFIG.delivery_destination`). `CALC_CONFIG` defaults to
  `earth_surface` while the catalog on disk is usually `cislunar`, and
  `destination_check()` only prints `MISMATCH` to stdout. `run_pipeline.py`'s
  `preflight()` refuses a mismatch; any other Stage-4 entry point must call it
  or set the destination explicitly and keep `MISMATCH` in its output filter.
  Anything that reads a Stage 2 table to interpret a result must first ask
  which destination it was priced for: its prices **and** its routed ceilings
  are per destination, and the wrong one raises nothing.
- **The pricing rules live in spacevalue** since master v1.59.0, and its
  CLAUDE.md lists the ones not to "fix"; a change to one is a spacevalue
  release, a `prices-*` release, then a repin of `price_release` here.
  Reading a Stage 2 row: at a depot a commodity takes the better of two fates,
  used there (terrestrial price **plus** `in_space_utility x
  launch-cost-avoided`, less on-site processing) or shipped home (terrestrial
  price less the downleg, so not zero), and `value_route` says which.
  `annual_market_kg` is routed the same way: world production for a commodity
  flown home, the depot's import budget for one sold there. Utility factors
  are the softest input in the model; treat them as a dial.
- **spacecost's `TUG_ISP_S` is 465 s while the hydrolox row says 452**, and the
  GEO deorbit burn is 1,490 m/s against a row of 1,488: both are asserted at
  import rather than derived, because deriving them moves published prices.
  That is a release with a re-measurement, never a tidy-up.
- **A default run produces zero viable missions.** That is the answer, not a
  regression. Quote a population median before claiming the model changed:
  winners move far more than populations.
- **THE SAMPLING RULE: a sample predicts full-catalog runtime, a ratio between
  two settings, or memory to no better than a factor of ~5, in either
  direction.** Budget from a measured full run of the same cell; a wall clock is
  true only of the release and catalog it names. `run_times.py` has them, and
  every banner, menu and estimate derives from it; check 9 holds it to the logs
  in `runtimes/`, and README to it.

## Verification

| tool | what | notes |
|---|---|---|
| `verify_docs.py` | the docs checks; list in its docstring | ~1 s; `--before OLD.md README.md CLAUDE.md versions.md` audits a reorganisation for dropped numbers |
| `py -m pytest tests` | the Stage 4 adapter, `verify_stage2.py` and the split checks of `verify_docs.py` | no tables; seconds |
| spacemission's `verify.py` | whether a number moved: bit-identity, pruning, parallelism, the mass ledger, never-worse, the bounds | reads this checkout's tables, writes nothing here; full `check` ~30 min |
| `verify_stage2.py` | the installed price table: its bytes against the install record, two columns recomputed, and every phase resolves to a market | run after a `price_release` or spacevalue repin |
| `verify_stage1.py` | pinned catalog release vs data contract, and the bytes on disk | never writes the catalog |
| `tree_check.py` | disk content vs git index (shim over `samebytes.tree`) | run first by every harness |
| `platform_check.py` | libm/numpy/pandas against `platform_reference.json` (shim over `samebytes.parity`) | a library version is not a defect; `--lock requirements-lock.txt` names which packages differ from the lock |
| spacesheet's `verification_sheet.py --check` | derives one mission from the equations and holds it to its row | see [The worksheet](#the-worksheet) |

What counts as evidence:
- **A release that claims no number moved is argued from bit-identity**: a hash
  **and** a column diff, both provenance columns (`pipeline_version`,
  `catalog_date`) stripped, read with `float_precision="round_trip"`.
  `samebytes.frames` does all of it; the rest of the rules are spacemission's.
- **A check that cannot run never says it passed**, and a skip that fires on
  every run is a check that does not exist. Ask how often it fires.
- **Feed a new check a wrong answer before trusting its clean line.** Plant the
  failing case; for a register, also plant a value-neutral literal, the one
  case older guards cannot see.
- **Registers are checked in both directions**: an entry nothing matches is a
  permission still being granted (spacesheet's `TYPED_OK` and `BORROWED`;
  `NOT_SHOWN`; spacecost's `TYPED`).
- **A check is only a check on what it reads.** Ask what the largest thing is
  that it could be mistaken for covering, and read whole tables, not one row.
- Never put `date.today()` on one side of a comparison and a literal on the
  other.
- Validate every anchor of a patch before editing, then edit, then write.

## Things that destroy work and say nothing

- **Stages 1-3**: see the first rule. `run_pipeline.py` asks before
  overwriting; the three fetching modules guard their own standalone runs
  (`_runtime.confirm_overwrite`, held by check 15). Typing a stage list to
  test the parser still runs the stages.
- **`campaign/cells/` holds the only copy of every archive** (gitignored).
  spaceruns names each by calc version and never replaces one; write there no
  other way. Readers build exact names, so a
  suffixed archive is invisible to them: spacesheet's `worked_calculation.py`
  lists those it did not compare and reaches one with `--catalog
  <path>.csv.gz`. Never make it glob `campaign/cells/`.
- **A live price is never adopted by re-running**: record a snapshot
  (`spacecost quotes record`, `spacevalue quotes record`), publish, repin. The
  hand-frozen tables the cells before master v1.59.0 read are history, kept in
  spacesheet's `frozen/` with their corrections beside them.
- **Never delete an `asteroid_pipeline/_inputs_backup_<date>*`**: each holds the
  catalog in force until that date, and spacesheet derives an archived row from
  the build its run read.
- **Changing the pins or `modules/` under a spaceruns run** stops its next
  cell, which is held to one commit: run from a second clone. The names the tool reads here
  are on `RUNS_READS` in `verify_docs.py` (check 18).
- **A synced-folder revert** silently undoes uncommitted edits and
  `tree_check.py` stays green (content equals the index). Commit early; audit
  landed work against `origin/main`, not the working tree.

## The worksheet

[spacesheet](https://github.com/loggger101/spacesheet) re-derives one mission
from the equations and holds it to the row this repository wrote. It reads this
checkout; its own CLAUDE.md has the rules for editing it.

- **Before repinning spacemission to a release that changed the model**, its
  `py verification_sheet.py --check` must pass on a row the new release wrote.
  An equation's change is ready there first. A clean run that exits 3 means
  only that its `DERIVES_CALC` is to be raised.
- **Before a repin of spacecost, spacevalue or the price release**, add the
  new one's date to its in-force registers, and freeze the outgoing Stage 3
  tables there when a value moves.
- **The names it reads are on `WORKSHEET_READS` in `verify_docs.py`** (check
  18). Rename or drop one there first.

## Code traps a reader will re-introduce

- Read `designation` with `dtype={"designation": str}`; `.astype(str)`
  afterwards gives `"69260.0"`. Never build a merge key by stringifying a float
  column, and use `str.contains(..., regex=False)` in every lookup.
- Never `.astype(bool)` on a column a row could leave blank (it reads `"False"`
  and NaN as True); use `_truthy(series, default=...)` or `.ne(True)`.
- Never write a conditional that names one destination; ask
  `DELIVERY_ARCHITECTURES`, which is asserted total.
- **`ECONOMICSPACE_CATALOG_CACHE`** names a folder Stage 4 keeps a pickle of
  the parsed catalog in. Never a synced or shared one: it is unpickled.
- `destination_check`, `stamp_check` and `schema_check` are Stage 4's, and
  diagnostics: they name the stale file and the behaviour it reverts. Read
  Stage 4's loader row counts after a Stage 3 change. `stamp_check` compares
  with the modules `modules/calc.py` registers.

## Adding a destination

`gto` is the worked example: [its release note](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1540--calc-v1310--mineral_value-v1160)
lists every file it touched.

1. spacecost: `DELIVERY_CHAINS`, `DOWNLEG_DEPARTURE_DV_M_S`, the `TYPED`
   register for any typed burn, tests; then a release, repinned here only with
   step 2's, because spacevalue refuses a spacecost whose destinations are not its own.
2. spacevalue: `_DESTINATION_NOTES`, `_FREIGHT_USD_PER_KG`, a decided
   `IN_SPACE_UTILITY_BY_DESTINATION` row (an omission silently means the base
   profile), and an `IN_SPACE_ANNUAL_DEMAND_KG` row (asserted for in-space
   destinations); then a package release (its tests hold PRICING.md's tables to
   the code) and a `prices-*` release, and repins of both here.
3. spacemission: a `DELIVERY_ARCHITECTURES` row (with `window_phasing_au`;
   check 17 holds them to `DELIVERY_DESTINATIONS`, and both stages refuse a
   name they lack; `solar_system` is every hub at once and has none), its return legs in the per-asteroid Delta-v table, capture
   Delta-v, and MODEL.md's table under "What it costs to get there"; then a
   release and a repin.
4. spacesheet, all three scripts: the return legs and their labels.
5. `menu.py`'s `DESTINATIONS` and README's `delivery_destination` row; check
   17 holds both. The entry points and dashboard derive from
   `DELIVERY_DESTINATIONS`.
6. Not until a cell is measured: `MEASURED_DEST_SECONDS`, in `run_times.py`. A
   timing run's `record.json` is copied from spaceruns into `runtimes/`.

## The stages live in other repositories

- **A package's pin is its one line**: in `requirements.txt` for spacecost, spacevalue
  and spacemission, `requirements-verify.txt` for samebytes, `requirements-ui.txt` for
  spaceview (and quietlaunch, which `launch_ui.py` reads itself). `_runtime.PINNED_IN`
  names the file and `PIP_SPEC` reads the line; `install()` refuses one it cannot read,
  because the bare name is anybody's to register on PyPI. Check 7 fails on a second
  copy, a document that states the tag included.
- **Stage 1 downloads a published catalog**; AsteroidCatalog builds and gates
  it. The pinned catalog release is `data-2026-12-03c`
  (`CatalogConfig.catalog_release`). It installs the columns read here, as two
  files: a row a body, and a row a class with what the class is made of.
  `spacemission.ready.inputs()` says which files a catalog on disk needs; never
  test for `asteroid_catalog.csv` alone. A new column read here has to be in
  AsteroidCatalog's working catalog first. Same pin, same bytes; nothing installs
  until every asset matches its sha256, manifest written last, staging in a
  fresh `mkdtemp`. `pipeline_version` there is the data contract, checked not
  stamped; moving it is a schema decision.
- **A catalog repin is a model change for the population**: baseline, repin,
  re-run a cell, report a paired median (catalog 1.5.0 moved the median body a
  third while the winner improved). New provenance label values need the two
  readers that branch on them updated (`verify_stage1.py` check 8 catches
  unknown ones).
- **Stage 2 downloads published prices**; spacevalue builds and gates them.
  The pinned price release is `prices-2026-12-02d` (`MineralValueConfig.price_release`),
  checked like the catalog: contract first, every table's sha256, cache
  under `asteroid_pipeline/mineral_value/<tag>/`, manifest last. Stage 2
  imports spacevalue itself, for that installer and for the names it re-exports
  (`verify_stage2.py` recomputes the installed table through them). A repin of
  the package moves no number; one of `price_release` does.
- **Stage 3 is an adapter over spacecost**, and spacevalue imports
  `spacecost.delivery` too, so a dropped name fails Stage 2 first.
- **Stage 4 is an adapter over spacemission.** Its Rust engine has releases of
  its own, tagged `engine-X.Y.Z`: `requirements-rust.txt` names the files of the
  one the pinned spacemission uses (`ES_CORE_VERSION`), each by the sha256 in that
  release's `SHA256SUMS`, and moves only when the engine does. Check 7 holds the
  version and that there is a checksum, and pip the bytes.
- **A model change is four steps**: change, verify and release spacemission; run
  spacesheet's `--check` on a row the release wrote; repin here with a master
  release; re-measure if a number moved.
- **The three packages are repinned one at a time.** spacemission needs neither
  of the others. spacevalue takes any spacecost that puts the same freight
  prices on its table and refuses one that does not, at import; that one needs
  a spacevalue release beside it.
- **A spacecost table change is four steps**: edit there, bump its version if
  a number moves, tag a release, repin here. Repin with
  `pip install --force-reinstall --no-deps` (without `--no-deps` pip upgrades
  numpy and pandas), then `py platform_check.py`. `_runtime.install()`
  reinstalls a stale git-pinned package at import, and refuses one pip did
  not install from a git ref (editable, a local path, a shadowing copy) at
  any version: tag an unreleased spacecost to test it.
- `TransportConfig` is `SpacecostConfig` with two defaults overridden
  (`quote_snapshot`, `output_dir`); the dashboard reads every other field's help
  from spacecost's `config.py`, and hides the three Stage 3 dials only
  `mission_cost_breakdown` reads.
- **A regex repin rewrites history**: a version string in prose is a pin or a
  date; decide per string and read the diff.
- When a seam changes shape, sweep **both** repos for guards of the old shape;
  a private name consumed across repos needs a tested contract in the repo
  that could delete it (each package's `tests/test_consumer_contract.py` names
  what this repo reaches; spacecost's names spacevalue's reach too, and
  spacemission's what spacesheet and spaceruns read through this one).

## Config and docs discipline

- Configs are dataclasses instantiated once; edit the field default, never the
  instance. A field's help text is the comment block directly above it
  (stopping at a blank line, banner or bare rule) plus a one-line trailing
  comment, by samebytes' `source.field_docs`; a block explains only the field
  under it, and a trailing comment cannot continue onto the next line. Check 8
  fails on a non-path field with no help.
- **When a number changes, grep for the superseded claim**, not only the
  digits: `grep -rn "<old>" --include='*.md' .` and the same over code
  comments, `--help` text and banners. A file that derives a number in one
  place may still type it in another; grep for the value.
- **Name a list; do not state its length** unless a check enforces the count.
  The fix for a rotting number is a checker or a deletion, never a correction.
- **A reason can go stale while its fact stays true**: when the architecture
  changes, grep for the comments justifying a workaround against it.
- **A comment saying two copies must agree is a request for a checker.**
  Derive what agrees, type what does not, and assert the gap.
- **When a quantity is divided, grep every reader of the whole** and ask which
  part it meant.
- **A mechanical pass over every instance assumes they are one kind of thing.**
  Find the member that is not, and diff the **output** (console text included),
  not only the values.
- **A flipped default reaches every reader that infers a run from the config**,
  not only the producers; chase it into the worked calculation and the
  harnesses.
- **Recorded quotes refuse a gap; live ones do not.** A snapshot missing a
  ticker a row reads is refused when it is recorded and when it is built from.
  Live quotes (opt-in, `pip install yfinance`) still fall back to reference
  rows per ticker and report success: read the `FAIL` lines.
- **Printed strings are ASCII** (Windows cp1252 stdout crashes on anything
  else, box drawing included). Comments, docstrings and data strings keep their
  characters. `run.bat` and `run_pipeline.py` also force UTF-8, which cannot
  move a CSV byte.

## Environment

- Windows, repos under `C:\Users\<user>\OneDrive\Documents\GitHub\`, shared
  with a second machine through OneDrive. `*-DESKTOP-PJS73RO.*` and other
  `-DESKTOP-` files are sync-conflict copies: diff them (usually the newer
  side) and delete them; never commit one. `git add -A` will commit a revert and
  a conflict copy together, so read `git show --stat`.
- `git status` can show phantom-modified files; confirm with `git diff`.
  `.githooks/drive-restat.sh` re-stats entries whose content matches the index
  (opt in with `git config core.hooksPath .githooks`); it is samebytes' copy,
  and CI's `samebytes hooks check` fails on drift. Never `git stash`. An
  unmappable `.git/index` during a sync clears on its own; do not delete it.
- **pandas stays below 3.1** (`requirements.txt`): from there a CSV's decimals
  are read correctly rounded, which moves Stage 4's last bits. Lifting the limit
  is a release that re-measures, never a tidy-up; `platform_check.py` and every
  stage say when a newer one is installed.
- Another host (Linux): `lineterminator="\r\n"` is pinned in every CSV writer
  because every committed hash is a hash of CRLF; never "clean it up". `asteroid_pipeline/` is gitignored, so copy it rather than
  regenerate (`run_pipeline.py --check-inputs`). Bit-identity across hosts is
  not promised; `platform_check.py` says whether hashes are comparable.

Entry points (the two that run the model import `master` by name with the
repo on `sys.path`):

| file | runs the model | what |
|---|---|---|
| `run_pipeline.py` | yes | headless CLI; `preflight()`, `check_defaults_preset()`, overwrite prompts |
| `ui.py` | yes | Streamlit dashboard |
| `verify_stage1.py`, `verify_stage2.py` | no | the two installed releases |
| `run.bat`, `run.sh` | no | find a Python and hand over to `menu.py`, the menu over the above; nothing may prompt once an argument is given (a scheduled job hangs on it) |
| `_START HERE.vbs` | no | double-click entry; starts the dashboard with no console |
| `launch_ui.py` | no | installs the pinned quietlaunch and hands it `ui.py`; imports nothing from this project, keep it that way |

Launcher and dashboard traps:
- `_START HERE.vbs`: the `_` sorts it first and is safe; `!` breaks `run.bat`
  under delayed expansion. Quote the space (`start "" wscript.exe "_START
  HERE.vbs"`).
- `launch_ui.py` is a shim. Its pin is the one `quietlaunch @ ...@vX.Y.Z`
  line in `requirements-ui.txt` (read, not retyped); the port, Tk-thread,
  hand-over and server-reuse traps live and are tested in quietlaunch. Here:
  WSH `Run` rather than `start`, so a redirected `run.bat ui` does not block.
- `ui.py`: cached fetching stages default off; the destination selector seeds
  from the catalog on disk; presets come from `run_pipeline.apply_preset`;
  search mode replaces the tabs (a widget key is its storage key).
  `requirements-ui.txt`'s limits on Streamlit are the `width=` settings: 1.51 is
  the first with all of them, and spaceview asks for the same.
- The dashboard may run on a different interpreter from `py`
  (`.claude/launch.json` spells one out and rots); check `sys.executable`
  before concluding a package is missing.
