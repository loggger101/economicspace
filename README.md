# economicspace: Asteroid Mining Profitability Pipeline

End-to-end pipeline that estimates, for every asteroid it can pull data on, the
net profit of an **uncrewed autonomous mining and sample-return mission**.

It chains four stages: build an asteroid catalog from public astronomy
databases → price the minerals those asteroids contain → cost the
transportation → run the rocket-equation and cost cascade to produce a ranked
profitability table.

## Contents

What the pipeline is, how to run and verify it, and the current numbers. What
the model does with a kilogram, and what it charges for, declines and cannot
capture, is in spacemission's [MODEL.md](https://github.com/loggger101/spacemission/blob/main/MODEL.md); the releases, and
where every older note is, are in [versions.md](versions.md); the editing traps are in [CLAUDE.md](CLAUDE.md).

- [Start here](#start-here)
- [Layout](#layout)
- [Running it](#running-it)
- [Verifying a change](#verifying-a-change)
- [Working copy](#working-copy)
- [Output](#output)
- [Results](#results)
- [Version history](#version-history)
- [Data sources](#data-sources)
- [History](#history)
- [License](#license)

## Start here

**Double-click `_START HERE.vbs`.** That is the whole answer on Windows: it
opens the dashboard in your browser with no terminal window, and the small
control panel it puts up is what you close when you are done.

| you are on | open this | what you get |
|---|---|---|
| **Windows, no terminal** | **`_START HERE.vbs`** (double-click) | the dashboard, and nothing else to think about |
| Windows, a terminal | `run.bat` | a menu over the dashboard, the headless runs and verification |
| Linux or macOS | `./run.sh` | the same menu, POSIX |
| any host, scripted | `py run_pipeline.py --preset quick` | one headless run, no menu |

⚠️  **`master.py` is not the entry point**, though its name makes it look like
one. It is the import surface the four launchers above drive: it imports the
four stage modules and runs nothing when imported. If you opened it looking for
the start button, close it and double-click `_START HERE.vbs`.

The dashboard opens ready to re-run Stage 4 against the catalogs already on
disk, which is the loop you want almost every time; press **Quick sample** in
the sidebar for a run that finishes in minutes. The long version of all of this
is [Running it](#running-it), and the dashboard itself carries the same three
steps behind a **Start here** panel at the top of the page.

## Layout

```
_START HERE.vbs        Double-click this: opens the dashboard, no terminal
launch_ui.py           What it runs -- hands ui.py to quietlaunch, which owns the stop button
run.bat                Windows launcher: a terminal menu over everything below
run.sh                 Linux / macOS launcher: the same options, POSIX
run_pipeline.py        Headless CLI the launcher drives (presets + flags)
verify_stage1.py       Stage 1 verification: the pinned catalog release, installed
verify_stage2.py       Stage 2 verification: the installed prices, recomputed
verify_docs.py         Docs verification: the docs still describe the code
tree_check.py          Does the disk hold what git says it holds? ~0.4 s
platform_check.py      Can THIS host reproduce the committed numbers? ~10 s
requirements-verify.txt  The pinned samebytes those two are shims over; the
                       docs checks, verify_stage2.py and the dashboard's
                       config help use it too.  Installed on first use
.github/workflows/     CI: the checks that need no catalog, run on every push
platform_reference.json  What it compares against, recorded on the ref host
requirements-lock.txt  The exact versions every committed number was measured on
requirements-rust.txt  Rust for Stage 4, used by default once installed
                       (ECONOMICSPACE_RUST=0 forces Python); needs a Rust
                       toolchain, never auto-installed
Dockerfile             Container image for a second host. No CUDA layer, on purpose
SPARK_SETUP.md         Standing this up on a DGX Spark (aarch64 Linux)
master.py              Import surface: the four modules, their configs, the orchestrator
ui.py                  Streamlit front end (optional): configure, run, inspect
ui_meta.py             Config introspection + curation for ui.py
orbital.py             Elements to state vectors, numpy only; ui.py's orbit
                       diagram draws with it
modules/               A package: master.py imports it
    __init__.py        Imports no stage, so running one stage loads that one alone
    _runtime.py        What every stage does first: console encoding, worker
                       quiet mode, output directory, installs, overwrite guard
    _release.py        Download and checksum a published release (Stages 1, 2)
    catalog.py         Stage 1 - asteroid catalog
    mineral_value.py   Stage 2 - installs a published spacevalue price release
    transportation.py  Stage 3 - ADAPTER over the spacecost package
    calc.py            Stage 4 - ADAPTER over the spacemission package
tests/                 pytest: the Stage 4 adapter and the two checkers' own checks
campaign/              The archives of full runs (cells/, gitignored, so not in a
                       clone).  The spaceruns repository starts those runs and
                       keeps their records
docs/superpowers/      How the project was split into repositories, 2026-12: the
                       designs, the plans and the decisions. History, all done
README.md              This file: what it is, how to run it, current numbers
versions.md            Every release in a line, the latest notes in full, and where
                       the older ones are: the tag notes-v1.105.0
CITATIONS.md           Every source, dataset and borrowed line, and what each
                       obliges. Two of them require citation as a condition of use
CLAUDE.md              Working notes: the traps and invariants. Read before editing
```

Each document is the authority for one thing:

| file | holds | is the authority for |
|---|---|---|
| `README.md` | what the pipeline is, how to run and verify it, and the **current** numbers | the current answer |
| [`versions.md`](versions.md) | every release in a line, and the full notes since master v1.101.0; the older notes, what every number used to be and the per-module changelogs are at the tag [`notes-v1.105.0`](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md) | the measurement history |
| [`CITATIONS.md`](CITATIONS.md) | where every source, dataset and borrowed line came from, and what each obliges | references and attribution |
| [`CLAUDE.md`](CLAUDE.md) | the traps, the invariants, and the decisions that look wrong, one rule at a time | how to edit it safely |
| [`LESSONS.md`](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/LESSONS.md), at the same tag | how each of those rules was learned, word for word as of 2026-10-17, and maintained as current about nothing | why a rule exists |
| the [`spacecost`](https://github.com/loggger101/spacecost) repo | Stage 3's reference tables, their citations, their release history, the recorded fuel quotes, and the delivery chains Stage 2's prices are built on | every launch, propellant, delta-v, operational and storage row, and what a kilogram costs to deliver or return |
| the [`spacevalue`](https://github.com/loggger101/spacevalue) repo | Stage 2's pricing: the mineral reference table, the destinations, in-space utility and demand, the recorded metal quotes, and the published price releases | what a kilogram of each commodity is worth at each destination, and why |
| the [`spacemission`](https://github.com/loggger101/spacemission) repo | Stage 4's model: the mission search, the mass and cost cascade, the Rust engine, and [`MODEL.md`](https://github.com/loggger101/spacemission/blob/main/MODEL.md), which says what the model does with a kilogram and what it charges for, declines and cannot capture | what a run means |
| the [`AsteroidCatalog`](https://github.com/loggger101/AsteroidCatalog) repo | the catalog Stage 1 installs: the surveys it merges, their endpoints and quirks, the diameter and taxonomy rules, and the published `data-*` releases | where each body's size, mass and class came from |
| the [`spacesheet`](https://github.com/loggger101/spacesheet) repo | one mission worked out again from the equations and held to its row, and the Stage 2 and 3 tables the oldest runs read | whether a row follows from the equations |
| the [`spaceruns`](https://github.com/loggger101/spaceruns) repo | the tool that starts, checks and records a full run of Stage 4, and the record of every one so far | how a full run is made, and what each one measured |
| the [`General_Research`](https://github.com/loggger101/General_Research) repo | the peer-reviewed and tiered-authoritative sources behind the model's weakest-sourced cells, with one extracted-data CSV per source | what backs a number, and how strongly |

Four smaller ones hold tools rather than answers:
[samebytes](https://github.com/loggger101/samebytes) (are these two runs, trees
or computers the same?), [quietlaunch](https://github.com/loggger101/quietlaunch)
(the dashboard without a console window),
[quietqueue](https://github.com/loggger101/quietqueue) (the queue spaceruns
leaves running unattended) and
[starred-repos](https://github.com/loggger101/starred-repos) (what other
people's code was found to be worth here).

### Stage 3's tables live in another repository

**[`spacecost`](https://github.com/loggger101/spacecost)** holds every Stage 3
reference row: the 76 launch vehicles, the 41 propellants with their storage
classes and derived tankage, the Δv segments, the operational costs and the
storage systems, each with its inline citation. `modules/transportation.py` is
now a thin adapter that drives it, where two thirds of what it used to hold
was reference data.

**It holds the delivery chains too, as of its `v0.3.0`, and those are what
Stage 2's prices are built on.** `delivered_cost_usd_per_kg` and
`downleg_cost_usd_per_kg` live in `spacecost.delivery`, which the Stage 2
package reads at import, so a name dropped there fails Stage 2 first and the
traceback will not mention Stage 3.

**Stage 3 prices fuel from a recorded quote snapshot**, `fuel-2026-10-17`
(`TransportConfig.quote_snapshot`), so re-running it rebuilds the same tables,
byte for byte and offline. It fetched live fuel prices until master v1.59.0,
which is why hand-frozen copies exist; they stay, in [spacesheet](https://github.com/loggger101/spacesheet)'s
`frozen/stage3/`, as the record of the cells that read them.

🚨  **A repin can move values, and the data on disk adopts one
deliberately.** `pipeline_version` is spacecost's data contract, inherited with
its config, so a repin moves the Stage 3 stamp whether or not a value moved.
When values move, Stage 3 is re-run at the new pin. What each repin moved is
in its release note in [versions.md](versions.md); the first to move values
was [master v1.35.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1350--mineral_value-v1100--transportation-v1160).

⚠️  **The seam is arranged so drift cannot be committed**, because a split is
what caused this project's worst recorded incident
([the parallel-repo divergence](versions.md#the-parallel-repo-divergence)):
the data and the config are single-sourced (Stage 3's config is spacecost's
`SpacecostConfig` with two defaults overridden), and the package that imports
is held to the pinned tag at import. The invariants are in
[CLAUDE.md](CLAUDE.md#the-stages-live-in-other-repositories).

**spacecost is pinned to a tagged release**, `v0.24.0`, in all five places
that type it: as a URL in `requirements.txt`, and in `PIP_SPEC` in
`modules/_runtime.py` (what Stage 3 installs from at import); and in prose
here, in [CLAUDE.md](CLAUDE.md) and in [CITATIONS.md](CITATIONS.md).

### Stage 1 downloads the catalog; it does not build it

`modules/catalog.py` builds nothing. The survey fetchers, the cross-match,
the diameter derivation, the validator and the Bus-DeMeo composition table are
in [`asteroid_catalog`](https://github.com/loggger101/AsteroidCatalog), and that
repository **publishes** its builds: each `data-YYYY-MM-DD`
[release](https://github.com/loggger101/AsteroidCatalog/releases) is one
frozen catalog, gated before it is published (every source must have
contributed, the stamps must be current, and it must not have shrunk) and
checksummed.

Stage 1 installs **one pinned release**. The pinned catalog release is `data-2026-12-03` (data contract 1.13.0),
set by `CatalogConfig.catalog_release` in `modules/catalog.py`. Stage 1
downloads the release's manifest, refuses it unless it is this pipeline's data
contract (`CatalogConfig.pipeline_version`), downloads the gzipped catalog and
the composition tables, checks every byte against the manifest's sha256s, and
only then replaces what is on disk. With the pinned release already installed
it downloads nothing.

**Why.** A build cannot be repeated: JPL adds bodies daily, so the catalog a
build returns today is a different length from last week's and comparable with
nothing already measured. While Stage 1 built its own, re-running it replaced
the 862 MB input every committed number was measured on, with no way back. A
pinned release is the same bytes on every host, so a fresh clone gets the
catalog the numbers were measured on, and re-running Stage 1 is harmless.

**Moving to a newer catalog is a deliberate repin**: change `catalog_release`,
run Stage 1, and record it in [versions.md](versions.md). It moves every number
downstream, exactly as a rebuild did. Publishing a new catalog is done in the
AsteroidCatalog repository (Actions > publish catalog > Run workflow).

```bash
py verify_stage1.py
```

### Stage 2 installs published prices; it does not price

`modules/mineral_value.py` prices nothing. The reference table, the eight
destinations, the in-space utility factors and demand ceilings, and the
recorded metal quotes are in [`spacevalue`](https://github.com/loggger101/spacevalue),
split out of this module with its history at master v1.59.0, and that
repository **publishes** price releases: each `prices-YYYY-MM-DD`
[release](https://github.com/loggger101/spacevalue/releases) is every
destination's table built from one recorded quote snapshot, gated before it is
published and checksummed.

Stage 2 installs **one pinned release**. The pinned price release is `prices-2026-12-02b`,
set by `MineralValueConfig.price_release` in `modules/mineral_value.py`.
It is priced from the five COMEX and NYMEX closes of 2026-12-01 (the
`metals-2026-12-02` snapshot), where every release from `prices-2026-10-07` to
`prices-2026-11-20` used the `metals-2026-10-07` closes, by spacevalue 0.9.0 on
spacecost's v0.23.0 delivery chains. Stage 2 downloads the
release's manifest, refuses it unless it is this pipeline's data contract
(`MineralValueConfig.pipeline_version`), downloads all eight tables, checks
every byte against the manifest, caches them under
`asteroid_pipeline/mineral_value/<tag>/`, and installs the one for
`delivery_destination`. With the release cached it downloads nothing, so a
destination change needs no network.

**Why.** A live price cannot be fetched twice. While Stage 2 fetched its own,
re-running it replaced the only copy of the prices every baseline and archived
cell was measured on, so copies were frozen by hand. They stay, in
[spacesheet](https://github.com/loggger101/spacesheet)'s `frozen/stage2/`, as the
record of the campaigns that read them.

**Changing a price is a release, then a repin.** A new snapshot, a utility
factor or a reference price is a spacevalue change and a new `prices-*`
release; this repository then moves `price_release` and records it in
[versions.md](versions.md). It moves every number downstream.

**spacevalue is pinned to a tagged release**, `v0.9.2`, in all five places
that type it: as a URL in `requirements.txt`, and in `PIP_SPEC` in
`modules/_runtime.py` (what Stages 2 and 4 install at import: Stage 2 for the
names it re-exports, Stage 4 for `spacevalue.cargo`, the cargo valuation that
moved there at calc 1.33.0); and in prose here, in [CLAUDE.md](CLAUDE.md) and in
[CITATIONS.md](CITATIONS.md).

### Stage 4's model lives in another repository

**[`spacemission`](https://github.com/loggger101/spacemission)** holds the model:
for every asteroid, the search over vehicle, propellant, power, return mode,
rendezvous and programme size, and the rocket-equation and cost cascade behind
each candidate, in Python and in the Rust that runs by default. Its
[MODEL.md](https://github.com/loggger101/spacemission/blob/main/MODEL.md)
says what the model does and what it leaves out. It was split out of
`modules/calc.py` with its history at master v1.105.0, and it knows nothing of
this pipeline: it reads the three tables Stages 1 to 3 write, by name, and
writes the result.

`modules/calc.py` is a thin adapter that puts the package's module under the
name `modules.calc`, so `MASTER_CONFIG`, the dashboard and every script here
set the same `CalcConfig` the model runs on. **The model has two version
numbers**: `pipeline_version`, stamped into every result row and in the table
below, which moves when a number can; and the package's own, which is the tag
pinned here.

**Changing the model is a release there, then a repin here**, as it is for the
other three stages. Whether a number moved is argued there, with
[`verify.py`](https://github.com/loggger101/spacemission#verifying-a-change).

**spacemission is pinned to a tagged release**, `v0.1.0`, in all five places
that type it: as a URL in `requirements.txt`, and in `PIP_SPEC` in
`modules/_runtime.py` (what Stage 4 installs from at import); and in prose
here, in [CLAUDE.md](CLAUDE.md) and in [CITATIONS.md](CITATIONS.md). It refuses
to start beside any spacevalue but the one it was measured with, so those two
pins move together, and `requirements-rust.txt` builds its Rust from the same
tag.

`run.bat`, `run_pipeline.py`, `ui.py` and `ui_meta.py` sit at the root rather
than in `modules/` on purpose: that package holds the four stages and nothing
else, and all four are consumers of `master.py`, not stages of it.

Each module is a standalone file: run it directly to build just that stage, or
import it for its functions without triggering a run. They share no Python
imports, stages hand off through CSVs on disk, not through each other's
namespaces (see [Stage dependencies](#stage-dependencies)).

| Stage | Module | Version | What it does |
|-------|--------|---------|--------------|
| 1 | `modules/catalog.py` | 1.13.0 | Installs the pinned, published [`asteroid_catalog`](https://github.com/loggger101/AsteroidCatalog) release: JPL SBDB + MP3C + SsODNet ssoBFT + NEOWISE + AKARI AcuA + Gaia DR4, every body re-keyed onto JPL's designation, merged, validated, enriched with per-spectral-type composition and, since 1.7.0, the mineral phases it is made of (since 1.8.0 with the alloy and the sulfides resolved). Downloads rather than builds since master v1.34.0; the version is the catalog's data contract |
| 2 | `modules/mineral_value.py` | 1.23.0 | Installs the pinned, published [`spacevalue`](https://github.com/loggger101/spacevalue) price release: for the destination, every commodity priced from recorded COMEX and NYMEX closes and dated USGS/LME/LBMA reference prices, with in-space utility, demand ceilings and per-destination discounts. Downloads rather than prices since master v1.59.0; the version is spacevalue's data contract |
| 3 | `modules/transportation.py` | 1.32.0 | Drives [**spacecost**](https://github.com/loggger101/spacecost): launch vehicles (incl. non-rocket concepts), propellants with storage class and tankage, Δv segments (incl. the delivery ladder above LEO), operational costs, storage systems, and since v1.15.0 the `environments` table Stage 4 does not yet read. The row counts are under [The propulsion and storage catalog](https://github.com/loggger101/spacemission/blob/main/MODEL.md#the-propulsion-and-storage-catalog) |
| 4 | `modules/calc.py` | 1.50.0 | Drives [**spacemission**](https://github.com/loggger101/spacemission): per-asteroid Δv **and mission architecture**, and, by default since 1.17.0, **programme size, fleet size and schedule**, in-space delivery, beneficiation, rocket-equation mass cascade (incl. tankage) + cost cascade → net profit, ROI, $/kg-returned |

The version column is held to each module's `pipeline_version` by
`verify_docs.py` check 2, and the dataclass field is the authority. **What
each version changed is in [`versions.md`](versions.md)**, newest first, which links each older note. A
bump does **not** mean a number moved; the stamps that moved alone are tabled
under [how the version numbers work](versions.md#how-the-version-numbers-work).

## Running it

### On Windows: double-click `_START HERE.vbs`

That opens the dashboard in your browser with **no terminal window at any
point**. A small control panel appears while the server boots -- it says what
is happening, opens the browser once the port actually answers, and stops the
server when you close it. That window is what you close when you are done.

It installs Streamlit on first use if you do not have it, reuses the dashboard
it started earlier rather than opening a second one, and writes the server's
output to `.launcher/dashboard-<port>.log` so a failed start is still
diagnosable with no console to have watched it.

**The dashboard opens ready to re-run Stage 4 and nothing else.** Stages 1-3
build from pinned inputs and give the same files on every run, but each writes
over what is on disk, and a destination change or a repin replaces what a
baseline was measured on. So a cached stage starts unticked and the
destination selector is preselected to whatever the catalog on disk is already
priced for. Tick a stage and it tells you what that will overwrite. This is the loop you want almost every
time: the catalogs are expensive to rebuild and Stage 4 is the stage whose
answer you are actually changing.

Why a `.vbs` and not a `.bat`: cmd creates its window before the first line of
a batch file runs, and a shortcut set to "Minimized" still puts one on the
taskbar. Windows Script Host is the only launcher that can start a process with
no window at all. It decides nothing itself -- which port, whether a
dashboard is already up, what to do when Streamlit is missing, all of that
lives in [quietlaunch](https://github.com/loggger101/quietlaunch), where it
is tested. `launch_ui.py` installs the version `requirements-ui.txt` pins
(on first use, or when the pin moves) and tells it which app to run.

### On Linux or macOS, from a terminal: `run.sh`

The POSIX counterpart of `run.bat`, with the same options and the same
semantics, so `./run.sh quick leo` does what `run.bat quick leo` does:

```
./run.sh setup     create .venv and install the pinned requirements
./run.sh platform  can this host reproduce the committed numbers (~10 s)
./run.sh inputs    are the CSVs Stage 4 reads on disk (fetches nothing)
./run.sh quick     400-row sample, all four stages
./run.sh rerun     Stage 4 only, against the catalogs already on disk
./run.sh standard  20,000-row sample, Stage 4 only
./run.sh full      THE PIPELINE DEFAULTS (0.6 h at cislunar; 0.8 h at earth_surface at calc 1.49.10)
./run.sh verify    Stage 1's catalog and Stage 2's prices against their pins
./run.sh campaign  says where full measured runs start: the spaceruns repository
./run.sh ui        the dashboard, in the foreground, reachable over the network
./run.sh help      run_pipeline.py --help
```

Three differences from `run.bat`, all of them about the host rather than the
model. `setup` exists because Linux has no equivalent of the Windows launcher
finding an interpreter for you. `platform` and `inputs` exist because a second
host is the case where the arithmetic and the input files are both worth
checking before spending a day, and neither question arises on the machine the
numbers were measured on. And `ui` runs Streamlit in the foreground on
`0.0.0.0` rather than handing off to `_START HERE.vbs`, because a headless box
has no desktop to put a control window on; it prints the addresses that will
resolve from another machine, and Ctrl-C is the stop button.

It inherits `run.bat`'s rule that **nothing prompts once an argument was
given**. `read` against a stdin that a scheduled job holds open but never
writes to hangs rather than exiting, so the destination prompt is guarded on
both "no argument" and "stdin is a terminal"; the test is
`./run.sh quick < /dev/null`, not a run from a console.

[`SPARK_SETUP.md`](SPARK_SETUP.md) is the long version: what was already
portable, what was not, the one thing that cannot be guaranteed on a second
host and has to be measured instead, and the gigabytes of input CSVs that git
does not carry.

### On Windows, from a terminal: `run.bat`

`run.bat` is the whole pipeline behind a menu -- the same dashboard, plus the
headless runs and verification. It finds Python, offers to install
anything missing, and dispatches. It takes an argument if you would rather skip
the menu:

```
run.bat ui         open the dashboard (hands off to _START HERE.vbs, then
                   closes this window -- no terminal stays up)
run.bat quick      400-row sample, all four stages
run.bat rerun      Stage 4 only, against the catalogs already on disk
run.bat standard   20,000-row sample, Stage 4 only
run.bat full       THE PIPELINE DEFAULTS (0.6 h at cislunar; 0.8 h at earth_surface at calc 1.49.10)
run.bat verify     Stage 1's catalog and Stage 2's prices against their pins
run.bat help       run_pipeline.py --help
```

It is a launcher and nothing else. Four of its options go through
`run_pipeline.py` and one through the dashboard, and from there through
`master.py`; `verify` calls `verify_stage1.py` and `verify_stage2.py`.
No model behaviour lives in it, and it adds no default the pipeline does not
already have, except that `quick` and `standard` cap rows and fly raw ore at
N = 1 rather than starting the multi-hour default cell on a double-click.

**Stages 1-3 overwrite, so they ask first.** Each replaces its CSV on disk,
and every baseline of the model is built against those exact bytes. The pinned
inputs make a re-run give the same bytes back, but a different destination or
a repin does not. `run_pipeline.py` names what a run would overwrite and waits
for a `yes`, unless the file does not exist yet (nothing to lose) or you pass
`--yes`. `run.bat` passes `--yes` on any
invocation carrying an argument, so a scripted or scheduled `run.bat quick`
still runs unattended; the menu asks.

⚠️  **The presets exist because the pipeline's own defaults are a long run**:
a configure-nothing run is the full catalog, beneficiated, with the programme
search on, at `earth_surface` (the wall clocks are tabled under
[What a first run costs](#what-a-first-run-costs)). That is the right default for the model and
a hostile one for a double-click, so `quick` and `standard` cap the rows and
fly run-of-mine ore at N = 1. The row cap is a **stride sample across the
whole belt**, not the innermost N bodies.

**`full` is the only preset that overrides nothing**, and every run says so
explicitly: each setting is printed marked `[default]`, or
`[default: <the value it replaced>]`, so a run is never ambiguous about which
question it answered.

```
  Destination  : cislunar             [default: earth_surface]
  Asteroids    : all (1.55 M)         [default]
  Stage 4 rows : 400 (stride sample)  [default: every row]
  Ore          : run-of-mine          [default: beneficiated (~8.1x slower)]
```

Those labels are read from the config dataclasses at runtime, not hardcoded, and
`run_pipeline.py` warns on stdout if `full` ever stops matching the declared
defaults, so flipping a default in a module cannot leave the label behind.

The launcher also sets the **delivery destination in one prompt**, which
`run_pipeline.py` writes through `MASTER_CONFIG` so Stage 2 and Stage 4 cannot
disagree.

### Headless, on any platform

`run_pipeline.py` is the launcher's engine and works on its own:

```bash
py run_pipeline.py --preset quick
py run_pipeline.py --destination cislunar --raw --no-search --rows 5000
py run_pipeline.py --stages 4 --destination cislunar --preset full --yes
py run_pipeline.py --market-model elasticity --stages 4 --destination cislunar
py run_pipeline.py --help
```

`--market-model` is applied **after** the preset, so
`--preset full --market-model single_mission` pins N = 1 whatever the preset
said about the programme search. `--market-model elasticity` restores the pre-v1.21.0 demand curve.

**calc v1.22.0's four default flips each have a flag**, applied after the
preset. Together they put a run back on v1.21.2's model, and this reproduces
the committed v1.21.2 sample cell exactly, **25.7233x on 155 evaluable rows,
2017 KJ5**:

```bash
py run_pipeline.py --stages 4 --destination cislunar --raw --no-search \
    --no-surplus-sales --reliability --learning-curve --cost-of-capital
```

`--no-surplus-sales` restores the hard wall at a market ceiling
(`--surplus-fraction F` sets what the surplus fetches otherwise, 0.0 to 1.0,
refused outside it), `--reliability` the `P(launch) x P(cruise) x P(mining)`
discount on revenue, `--learning-curve` a learning curve on recurring hardware, and
`--cost-of-capital` WACC compounding and with it the programme calendar
charge, which is time-value and inert without a rate. Reproducing the 28-cell
matrix takes all four. Figures from before v1.21.0 do not reproduce exactly on
any flags: use a build of that release, which is what the `pipeline_version`
stamp on every CSV is for.

`--stages` takes digits, so `--stages 4` reuses the CSVs already on disk for
the other three: the normal working loop, and the one that cannot overwrite a
fetched input.

**Give `--stages 4` an explicit `--destination`.** Stage 2 decides what a
kilogram sells for and Stage 4 decides the architecture that puts it there, so
the two must agree, and both configs default to `earth_surface` while the
catalog on disk is whatever destination was last priced. A Stage-4-only run
that disagrees is refused before it starts, with the destination the catalog
actually holds named in the message, so this costs you one flag rather than a
wasted run.

### From source

Python 3.12 or later, which Stage 4 needs (currently run on 3.14). Then:

```bash
pip install -r requirements.txt
```

On Windows, invoke the launcher `py` rather than `python`, a bare `python`
hits the Microsoft Store alias and exits without running anything. Every
`python …` command below becomes `py …`.

Run all four stages in order:

```bash
python master.py
```

Or run a single stage:

```bash
python modules/transportation.py
```

Each module installs whatever it is missing from its own `_REQUIRED_PKGS` when
it is imported (through `modules/_runtime.py`), so either form works on a fresh
interpreter.

### The UI

There is an optional Streamlit front end for editing config, running stages and
browsing results:

```bash
pip install -r requirements-ui.txt
```

```bash
py -m streamlit run ui.py
```

It imports `master.py` (side-effect free, since the auto-run is guarded on
`__name__`) and drives `MASTER_CONFIG`, so it is exactly the documented way to
tune the orchestrator, with a browser attached. What is worth knowing, in the
order you meet it:

- **A Start here panel** names the file that opens the page and the three
  steps, expanded on a machine that has never produced a profitability catalog
  and collapsed once it has.
- **The three presets are the launcher's**, imported from `run_pipeline.py`
  rather than restated, so the sidebar's **Quick sample** and `run.bat quick`
  are the same run by construction. Each button says what it sets, and a line
  underneath says what the dials currently add up to.
- **Every config field is introspected**, not hand-listed, so a field added to
  any of the four dataclasses appears automatically. The help text on each
  field is scraped from that field's own comment block in the module source.
  A curated ⭐ Common tab pins the dials that actually move results, and a
  **Find a setting** box searches names and help text across all four configs
  at once, replacing the tabs while it has anything in it.
- **Stages are individually selectable and reuse the CSVs on disk.** Re-running
  Stage 4 alone against a cached catalog is the normal working loop. Pair it
  with `eval_row_cap`: an uncapped Stage 4 is hours, and a capped one is a
  stride sample of the whole belt. Skipping Stage 2 after changing the
  destination is blocked rather than merely warned about, because a mineral
  catalog priced for one destination and a mission flown to another produces
  meaningless numbers that still look plausible.
- **Each run writes `ui_run_config.json`** beside the outputs: the full config
  snapshot, the stages run, the diff from defaults and the git commit. `pipeline_version`
  identifies the code that produced a CSV but not the configuration, and this
  repo's recurring failure is a number nobody can trace.
- **The drilldown draws the orbit**, top down and edge on, from the body's own
  elements read back out of the Stage 1 catalog, with the apsis the
  architecture search chose to meet it at marked. Earth and Mars are drawn as
  circles because that is what the Delta-v model assumes, and a truer ellipse
  would disagree with the numbers beside it. It also reports how well the orbit
  is KNOWN when the catalog says: the top of this ranking is enriched roughly
  threefold in bodies whose orbits are provisional, which
  [starred-repos](https://github.com/loggger101/starred-repos/blob/main/SPACE-MAP.md) measured and
  which no cost figure can show on its own.

The UI ranks by `total_cost_usd / gross_value_usd` rather than `profit_usd`,
for the reason given in [Reading `profitability_catalog.csv`](#reading-profitability_catalogcsv).
It reads and displays only; every number still comes from the pipeline.

### Stage dependencies

Stages 1, 2 and 3 are independent of each other and can be run in any order or
alone. **Stage 4 is not**; it reads the CSVs the other three
wrote, so it needs a populated `output_dir` before it will do anything. Run the
full `master.py` at least once, or run stages 1-3 individually first.

### What a first run costs

> ⚠️  **The catalog is ~1.58 M asteroids**, and a default end-to-end run is
> not a coffee break; budget a working day, and cap Stage 4's rows for anything
> interactive.

- **Stage 1** downloads the pinned catalog release once: a **~350 MB** gzip
  that decompresses to a **~2.5 GB** CSV (the `data-2026-12-03` release:
  1,596,882 bodies, 135 columns; the `comp_phases` column added at 1.7.0 is
  ~320 MB of it and `comp_phases_detailed`, added at 1.8.0, ~430 MB),
  checksummed before it replaces anything. Installing it on
  2026-12-08 took **2 min 34 s** end to end.
  A re-run at the same pin downloads nothing and takes ~30 s, the checksum and
  the CSV read.
- **Stage 4 is the long pole by far**, because `eval_row_cap` defaults to `0`
  (evaluate everything), "everything" is 1.60 M rows, and both beneficiation
  and the programme search are on by default. At cislunar the default cell
  takes **2,052 s (0.6 h)** at calc 1.49.10 (measured 2026-12-19, below),
  and the other seven destinations span **0.73-2.27×** cislunar,
  `lunar_surface` being the one that runs FASTER rather than slower. Set `eval_row_cap` for anything
  interactive: as of calc v1.13.0 a capped run is an evenly-spaced sample of
  the whole belt rather than the innermost N bodies, so it is actually
  representative.
- **The catalog's size is not a dial here any more.** Which bodies exist, which
  surveys contributed and whether diameters are derived from H are decided
  when a catalog release is built, in the AsteroidCatalog repository. To study
  a subset -- measured diameters only, km-class bodies -- filter the catalog
  (`derived_diameter_is_estimate`, `diameter_km`) rather than rebuilding it.

⚠️  **The search costs runtime: beneficiation is 4.61× the raw path at
cislunar** (searched cells; 3.94-6.92× across destinations), while the
programme search costs 1.01-1.27× (1.06× on raw ore at cislunar). Full
catalog (`data-2026-12-03`, 1,596,878 rows evaluated), six physical cores /
12 workers, calc v1.49.10 at master v1.99.9 with Stage 4 in Rust and the
catalog cache on (`ECONOMICSPACE_CATALOG_CACHE`), measured 2026-12-19/20 in
one unattended run (run12), the wall clock of every cell:

| destination | raw, N = 1 | raw, searched | benef, N = 1 | **benef + searched** |
|---|---|---|---|---|
| `cislunar` | 418 s | 445 s | 1,767 s | **2,052 s** |
| `lunar_surface` | 366 s | 382 s | 1,385 s | 1,507 s |
| `earth_surface` | 504 s | 581 s | 2,287 s | 2,710 s |
| `geo` | 505 s | 534 s | 3,049 s | 3,118 s |
| `mars_surface` | 525 s | 568 s | 2,549 s | 3,241 s |
| `leo` | 548 s | 555 s | 2,896 s | 3,287 s |
| `gto` | 622 s | 674 s | 3,359 s | 4,144 s |
| `mars_orbit` | 624 s | 674 s | 4,235 s | 4,660 s |

The whole thirty-two-cell matrix is **15.2 hours**. Tune with
`.calc.concentration_search_steps`, and cap `.calc.eval_row_cap` for anything
interactive. Each cell's record (wall clock, winner, median, archive sha256)
is committed in spaceruns'
[`history/logs/`](https://github.com/loggger101/spaceruns/blob/main/history/logs/run12_alldest_calc-1.49.10.progress.json),
and the campaign is written up in
[master v1.99.12](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v19912).

The same matrix at calc 1.48.0 (run10, Rust before the native search, written
up in [master v1.88.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1880)) took 260.3 hours, 8.6-22.0×
longer cell by cell; the beneficiated cells and the slow destinations gained
most. That is what each release cost, not the Rust work alone: master
v1.89.0's repin moved the inputs in between (1% more bodies). Every cislunar
archive in run12 is byte-identical, provenance dropped, to run11's at calc
1.49.8 ([master v1.99.7](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1997)), so nothing a cell
produces moved since; those cells ran 1.08-1.32× faster than run11's, in a
separate session, the raw ones gaining most because the native CSV writer
([master v1.99.8](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1998--calc-v1499)) and the catalog
cache ([master v1.99.9](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1999--calc-v14910)) shortened
the serial work in the parent process, which is a fixed cost per cell. With
the cache set to a local directory (never a synced one: an entry is 1.6 GB
or more, and it is unpickled), every run after the first loads a pickle of
the parsed catalog instead of parsing it, trusted only while the CSV's and
the pickle's sha256 still match; every run12 cell loaded it.

On a host without the Rust extensions Stage 4 runs in Python. Three of these
cells (`geo` raw at both settings, and beneficiated at N = 1) were also run in
Python at the same release and give byte-identical archives; Python took
**1.95×, 2.01× and 3.31×** as long, in a separate session at below-normal
priority, so read those as what a Python host should expect rather than as a
clean speed-up. The 2026-09 matrix (calc v1.21.2, Python) is in
[the 28-cell campaign](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#the-28-cell-campaign-2026-09).

⚠️  **A wall clock is true only of the release and catalog it names.**
Performance-only releases between v1.16.0 and v1.17.7 were worth **1.78x to
4.32x**, and v1.21.0's capacity ceilings cost **1.29x to 2.31x** back; the
per-release figures are in [the runtime history](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#runtime-history).
`prune_infeasible_combos` (on by default, the Common tab's **Hopeless
candidates**) refuses a candidate whose answer is already decided and
approximates nothing; turning it off restores the pre-v1.14.1 search, and an
unpruned full cell is very slow.

🚨 **Do not budget any of this from a sample.** A stride sample has mispredicted
full-catalog runtime here by **3.1x high** and **4.8x low**, and a ratio between
two settings by **2.7x**, for opposite reasons: fixed costs dominate a small
run, while a stride sample under-represents the expensive tail of the
concentration sweep. Budget from a measured full run of the same cell, or do
not budget.

### Output location

Defaults to `./asteroid_pipeline` under the working directory. Override with
an environment variable, set before any module is imported:

```bash
ASTEROID_PIPELINE_OUTPUT_DIR=/path/to/output python master.py
```

or in code, via `MASTER_CONFIG.output_dir`.

### Tuning

`MASTER_CONFIG` sits near the bottom of `master.py` and exposes the four
module configs as `.catalog`, `.mineral`, `.transport` and `.calc`. The levers
that actually move the answer:

| Knob | Default | Effect |
|------|---------|--------|
| `MASTER_CONFIG.output_dir` | platform-dependent | Where everything lands |
| `MASTER_CONFIG.delivery_destination` | `"earth_surface"` | **Read [Where the material is sold](https://github.com/loggger101/spacemission/blob/main/MODEL.md#where-the-material-is-sold) before changing.** Sets every price *and* the mission architecture. One of `earth_surface`, `leo`, `gto`, `geo`, `cislunar`, `lunar_surface`, `mars_orbit`, `mars_surface`. Writes Stage 2 and Stage 4 together, never set the two sub-configs separately |
| `.calc.use_beneficiation` | `True` | Return concentrate instead of run-of-mine ore. Charges the extra dig time, processing energy and solar-array mass. **Default since calc v1.17.0**; almost every historical table is `False`. See [Beneficiation](https://github.com/loggger101/spacemission/blob/main/MODEL.md#beneficiation) |
| `.calc.beneficiation_recovery` | `0.90` | Fraction of the valuable phase reporting to concentrate |
| `.calc.max_concentration_ratio` | `50.0` | Safety cap on feed:concentrate. The purity bound normally binds first |
| `.calc.use_per_asteroid_dv` | `True` | Δv from each asteroid's own orbital elements. `False` gives every asteroid the same Δv |
| `.calc.mining_rate_kg_per_day_per_kg_rig` | `0.10` | Extraction throughput per kg of rig; caps payload and sets time at the asteroid |
| `.calc.max_mining_duration_yr` | `3.0` | Ceiling on time at the asteroid, binds how much you can return |
| `.calc.nre_recurring_overlap_fraction` | `0.30` | Development share already inside the per-kg recurring rate; `0.0` books both in full |
| `.catalog.catalog_release` | `"data-2026-12-03"` | Which published catalog build Stage 1 installs. Changing it replaces the catalog every stage reads and moves every result; record a repin in versions.md. See [Stage 1 downloads the catalog](#stage-1-downloads-the-catalog-it-does-not-build-it) |
| `.calc.eval_row_cap` | `0` | Stage-4 evaluation cap; `0` evaluates every row. |
| `.calc.eval_row_sampling` | `"stride"` | How a cap picks rows. `"stride"` samples the whole belt evenly; `"head"` is the pre-v1.13.0 innermost-N behaviour |
| `.calc.parallel_workers` | `0` | Stage-4 worker processes. `0` picks a count from the CPU count and the amount of work; `1` forces the single-core path. See [Parallel evaluation](#parallel-evaluation) |
| `.calc.max_mining_fraction` | `1.0` | Share of asteroid mass one mission may remove. `1.0` puts the whole body on the table and leaves the dig rate, the capsule volume and the rocket equation to bound the haul |
| `.calc.use_aerocapture_return` | `True` | Makes aerocapture *available*. Trades return Δv for a TPS mass penalty (15% of payload); Stage 4 prices both and flies whichever pays, per asteroid |
| `.calc.use_isru_return_propellant` | `True` | Makes ISRU *available* at bodies whose composition supplies the propellant, with the extra rock dug, timed and charged |
| `.calc.model_isru_processing` | `True` | Charge the energy and the plant that turn the feed into propellant: Stage 3's `isru_processing_wh_per_kg` (hydrolox 15,200 Wh/kg, electrolysis and liquefaction) goes through the array, and the plant (Stage 3's "ISRU propellant plant throughput") rides with the rig at the rig's rate. **Default since calc v1.32.0**; `False` is the earlier model to the bit. See [What the model charges for](https://github.com/loggger101/spacemission/blob/main/MODEL.md#what-the-model-charges-for) |
| `.calc.isru_processing_usd_per_kg` | `0.0` | A flat $/kg on propellant made on site. **Retired at calc v1.32.0**: it was an unsourced `50.0` that `model_isru_processing` now charges as energy and plant, and it was billed on water ISRU, which processes nothing. `50.0` with `model_isru_processing = False` reproduces v1.31.0 |
| `.calc.operational_propellants_only` | `True` | Restrict the search to propellants that have flown. `False` admits Stage 3's development and concept rows: nuclear thermal, VASIMR, fusion, Orion pulse |
| `.calc.model_tank_mass` | `True` | Put propellant tankage in the rocket equation. Tank mass scales with volume, so this is what stops low-density propellants flying their tanks for free |
| `.calc.allow_rtg_power` | `True` | Let the processing plant use radioisotope power where it is lighter than solar (past 3.46 AU), capped by `rtg_max_power_w` |
| `.calc.charge_tanker_flights` | `True` | Charge the orbital-refuelling flights a vehicle's escape payload assumes |
| `.calc.model_mineral_phases` | `True` | Sell a body as the MINERALS it is made of (Stage 1's `comp_phases`) rather than as four coarse fractions: each phase at the better of its own price and the value of its elements. **Default since calc v1.24.0**; `False` is the earlier model to the bit. See [What the rock is made of](https://github.com/loggger101/spacemission/blob/main/MODEL.md#what-the-rock-is-made-of) |
| `.calc.model_refinery` | `True` | Fly the refinery (its energy through the array, its plant with the rig) and value every phase before Stage 2's refining deduction, instead of taking an estimated plant out of the price. **Default since calc v1.25.0**; `False` is the earlier model to the bit. See [What the rock is made of](https://github.com/loggger101/spacemission/blob/main/MODEL.md#what-the-rock-is-made-of) |
| `.calc.model_detailed_phases` | `True` | Read Stage 1's `comp_phases_detailed` rather than `comp_phases`: the metal as the kamacite, taenite, tetrataenite and cohenite a class holds, the sulfide by species (pyrrhotite, pentlandite, niningerite, oldhamite, daubreelite), and the phosphates and CAI oxides named. **Default since calc v1.26.0**; `False` is the earlier model to the bit. See [What the rock is made of](https://github.com/loggger101/spacemission/blob/main/MODEL.md#what-the-rock-is-made-of) |
| `.calc.charge_insurance` | `False` | Charge Module 3's two insurance premiums: a $1.5M third-party liability flat and launch insurance at 10% of (launch + spacecraft book value). **Off since calc v1.20.0** because a premium is priced off an underwriter's book rather than off a mass; every table measured before it is a `True` run. See [What the model deliberately does not charge for](https://github.com/loggger101/spacemission/blob/main/MODEL.md#what-the-model-deliberately-does-not-charge-for) |
| `.calc.optimise_architecture_per_asteroid` | `True` | Search return mode and propellant sourcing per target rather than fixing them catalog-wide |
| `.calc.selection_objective` | `"cost_revenue_ratio"` | What the per-asteroid search maximises. `"profit"` restores pre-v1.10.0 behaviour |
| `.calc.return_structure_frac_of_payload` | `0.15` | Return-vehicle structure as a fraction of the haul, on top of the 500 kg base |
| `.calc.nre_amortization_missions` | `1` | Programme size N. With the search on it is the FLOOR rather than the answer |
| `.calc.optimise_programme_scale` | `True` | Search programme size and fleet size per asteroid instead of setting N. **Default since calc v1.17.0.** It changes the question the run answers, so most historical tables are `False`, at N = 1. See [Programme scale](https://github.com/loggger101/spacemission/blob/main/MODEL.md#programme-scale) |
| `.calc.market_model` | `"capacity_cap"` | What a delivered kilogram sells for and how much of it clears. `"capacity_cap"` holds price constant and clips quantity at Stage 2's `annual_market_kg`; `"single_mission"` pins N = 1; `"elasticity"` is the v1.14.0 demand curve; `"unbounded"` is a diagnostic. **Default since calc v1.21.0**, replacing the `model_market_saturation` flag. See [The market model](https://github.com/loggger101/spacemission/blob/main/MODEL.md#what-the-model-charges-for) |
| `.calc.demand_elasticity` | `0.5` | The e in `(1 + Q/Q_market)^(-1/e)`. Read ONLY when `market_model` is `"elasticity"` |
| `.calc.sell_surplus_at_discount` | `True` | Sell what is past a market ceiling at a discount instead of abandoning it. **Default since calc v1.22.0**; `False` is v1.21.0's hard wall, which is what the 2026-09 campaign measured. Ceilings still bound the programme, because the marginal kilogram past one is worth strictly less than the one before it. See [The market model](https://github.com/loggger101/spacemission/blob/main/MODEL.md#what-the-model-charges-for) |
| `.calc.surplus_price_fraction` | `0.5` | What a kilogram past a ceiling fetches, as a fraction of the full price. Read ONLY when `sell_surplus_at_discount` is `True`; `0.0` reproduces the wall |
| `.calc.max_fleet_ships` | `64` | Where the fleet ladder stops. Rows piling up against it mean their payloads have no finite market, not that bigger is better; the run says so |
| `.calc.programme_search_steps` | `8` | Rungs in the coarse fleet sweep, before one refinement pass. Same idiom as `concentration_search_steps` |
| `.calc.model_rig_trip_limit` | `True` | Cap rig life in duty CYCLES as well as calendar years. Inert at N = 1 |
| `.calc.model_programme_calendar` | `True` | Charge the calendar a programme actually spans: the NRE and rig are bought once and carried across every campaign. Inert at N = 1; also what makes the programme search two-dimensional |
| `.calc.contingency_fraction` | `0.20` | Flat contingency on the cost cascade |
| `.calc.apply_wacc_compounding` | `False` | Cost of capital: compound up-front costs over the mission, bucketed by when each is incurred, at Module 3's 10% WACC. **Off since calc v1.22.0** because a discount rate is a statement about whose money this is, which is outside a marginal-cost model; it also silences `model_programme_calendar`, whose multipliers are exactly 1.0 at a zero rate. See [What the model deliberately does not charge for](https://github.com/loggger101/spacemission/blob/main/MODEL.md#what-the-model-deliberately-does-not-charge-for) |
| `.calc.model_reliability` | `False` | Multiply expected revenue by `P(launch) x P(cruise) x P(mining)` while charging every cost in full. **Off since calc v1.22.0**: two of those three are assumptions about a machine nobody has built, and multiplying the answer by them buries them in every headline. A default run now answers what it costs IF IT WORKS |
| `.calc.model_reliability_growth` | `True` | Let `p_mining` grow across a programme under the Duane model rather than sitting at the first-of-kind figure. Inert while `model_reliability` is off |
| `.calc.model_learning_curve` | `False` | Apply a learning curve to recurring hardware across a programme. **Off since calc v1.22.0**: it is a statement about a factory's learning, fitted to programmes that built dozens of articles, and this one prices the marginal physics. Exactly inert at N = 1 either way |
| `.calc.learning_curve_rate` | `0.85` | Crawford unit-curve rate: each doubling of cumulative production cuts the nth unit's cost to this. Read ONLY when `model_learning_curve` is `True` |
| `.mineral.price_release` | `"prices-2026-12-02b"` | The spacevalue price release Stage 2 installs. A repin moves every price |
| `.transport.quote_snapshot` | `"fuel-2026-10-17"` | The recorded fuel quotes Stage 3 prices from. A repin moves the propellant prices |

⚠️  **`use_isru_return_propellant` and `use_aerocapture_return` mean
"available", not "mandatory".** Stage 4 prices every feasible combination per
asteroid and flies the one that pays, so these do not force an architecture on
the catalog. ISRU is additionally gated on physics: the propellant has to be
makeable from what the body is actually made of, and the rock it takes is dug,
timed and charged like any other feed.

"Makeable" is not only hydrolox. Electrolysing water into cryogenic hydrogen
and oxygen is the *hardest* thing you can do with asteroid water; a steam
rocket boils it and thrusts on the vapour at **1.00 kg of water per kg of
propellant** against hydrolox's 1.286, with no electrolyser, no liquefaction
and no cryogenic tank, and buys that at 190 s of specific impulse against 452.
Which trade wins varies by body, so it is resolved in the per-asteroid search.
Stage 3 states the feed ratio and the feed material on each propellant row.

Since calc v1.32.0 it also states what turning the feed into propellant
costs, and hydrolox pays it: **15.2 kWh per kg** to split the water and
liquefy both gases, on top of the 3.2 kWh/kg of liberating it, and a plant
the size of **one kilogram per 7.28 kg of propellant a year**. Charged, it
wins no sampled row at any destination. The ISRU that wins is water burnt as
it comes. See [What the model charges for](https://github.com/loggger101/spacemission/blob/main/MODEL.md#what-the-model-charges-for).

🚨  **The dangerous corner is ISRU on *and* aerocapture off**, and what closes
it is `return_structure_frac_of_payload`. Without a payload-proportional term
in the cascade nothing scales with returned mass, the launch-mass constraint
goes slack, and a 30 km body "returns" 7.4e14 kg in a 500 kg capsule for a
fictional $7.8e17 profit. **Set that field to `0.0` and the corner reopens.**

Importing `master.py` is side-effect free, so you can drive it yourself:

```python
import master
results = master.run_full_pipeline()
```

### Parallel evaluation

Stage 4 evaluates each asteroid independently of every other one; the search
reads the reference tables and writes nothing, so since calc **v1.10.1** it
does that across a process pool instead of on one core.

**No number changes.** Serial and parallel output is byte-identical, and that
is one of the checks spacemission's `verify.py` runs. Chunks are consumed
in submission order specifically so that the row order, and therefore the
ordering of `profit_usd` ties under a non-stable sort, is unchanged.

Leave `parallel_workers` at `0` unless you have a reason:

- **`1`** forces the serial path, for profiling, or when an outer harness is
  already running one process per destination and the cores are spoken for.
- **A specific count** is obeyed, clamped to the CPU count.

Auto mode will not start a worker that cannot repay its own startup, so short
interactive runs stay serial. That matters more than it sounds: startup is
**linear** in the worker count, because each worker re-imports the model
(Windows has no fork). The useful ceiling is the **physical** core count, hyperthreading
adds ~17% on this branch-heavy pure-Python workload, not 2×.

**Your own script can drive it.** A spawned worker normally rebuilds the
parent by running its `__main__` again; for as long as its pool lives, Stage 4
points that at the package's own module instead, so neither a Streamlit app nor
a harness of yours is executed once per worker. `tests/test_stage4_adapter.py`
starts a pool from a script and looks at what the worker imported. How that was
learned is in [LESSONS.md](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/LESSONS.md#entry-points).

## Verifying a change

**Whether a number moved is a question for spacemission.** Almost every
release of the model is argued from bit-identity: not "the numbers look right"
but "these are the same floats, and here is the hash". The harness that says so,
`verify.py`, is
[beside the model](https://github.com/loggger101/spacemission#verifying-a-change);
it reads the tables in this checkout and never writes them.

What is checked here is the pipeline around it: that the disk holds what git
says, that each stage installs what its pin names, and that the documents still
describe the code.

| you changed | run |
|---|---|
| a document, a config field, a launcher, any printed number | `py verify_docs.py` |
| a pin, or anything in `modules/` | `py -m pytest tests`, and the stage's own check below |
| the model | nothing here: `verify.py` in spacemission, then a repin |

### Verifying the working tree

Every harness below runs this first and refuses on a finding, so you rarely
invoke it yourself; it is also standalone:

```bash
py tree_check.py
```

It hashes every tracked file through `git hash-object` and compares against the
index, using `git status` to tell an edit from something worse. A file you are
editing is skipped, which is why the count it prints is tracked files **minus**
the ones you have open.

It exists because a synced folder once served an **older copy** of a harness,
which ran, printed fewer checks than it has and said `OK`, with `git status`
clean throughout: git's stat cache trusts size and mtime and never re-reads
content, so the two can disagree while status says nothing. On a plain clone it
can only pass, which is why CI runs it, as the control that it still works.

The check itself, the host probes behind `platform_check.py`, the exact reader
`verify_stage2.py` uses, `verify_docs.py` checks 4, 5, 6, 10, 11 and 12, check
7's pin comparison and the comment scraper the dashboard reads its config help
with live in [samebytes](https://github.com/loggger101/samebytes),
split out of this repo with their history; the two files here are shims bound
to this repository. The pin is the one line in `requirements-verify.txt`, and
`modules/_runtime.py` installs that tag on first use and refuses an editable
or shadowing copy, exactly as it does spacecost.

### Verifying Stage 2

```bash
py verify_stage2.py
```

It recomputes every row of the price table on disk through the pinned
spacevalue, and says which commodities would fall through a silent default. It
also holds Stage 2 to its neighbours: every mineral phase Stage 1's catalog can
carry and Stage 4 can put in a hold must resolve to a market with a ceiling,
because a phase with none is priced and unbounded. It reads the installed
table, writes nothing, and fails if there is none. Until master v1.105.0 it was
check 6 of `verify.py`.

### Verifying Stage 3

spacecost's own CI holds its tables to the CSVs it commits, its `validate()`
to its bands and its built wheel to the names this repo imports
(`tests/test_consumer_contract.py`). Here, `modules/_runtime.py` refuses any
spacecost but the pinned tag at import: another tag or revision is reinstalled
in place, and an editable checkout, a shadowing copy or an install with no git
record is refused with the command to fix it.

⚠️  **No check of the model re-runs Stages 1-3.** That is deliberate: a run at
a moved pin installs a different catalog, price release or set of fuel quotes,
any of which moves the inputs underneath a comparison and invalidates every
baseline at once. The consequence is that **a change to an upstream module can
pass every check of the model and still be wrong**: v1.12.1's propellant-flag
fix lives in Stage 3's `validate()`, which Stage 4 never calls, and had to be
checked by running that function under `-W error::FutureWarning` instead.

spacecost's suite covers that case now, a synthetic propellant row with no
`propellantless` flag under `-W error::FutureWarning`, and Stage 1's builder is
tested in AsteroidCatalog: each where the code is.

### What runs automatically

Everything above is a command somebody has to remember. Since 2026-09-15 the
subset that needs no catalog runs on every push and pull request, in
`.github/workflows/verify.yml`:

| step | why it can run there |
|---|---|
| `import master` | imports the four modules and builds the configs, which also holds the installed spacecost, spacevalue and spacemission to their pinned tags; Stage 1's taxonomy tables are empty without a catalog, which nothing at import reads |
| `verify_docs.py` | reads the docs and the dataclasses; builds no stage |
| `pytest tests` | the Stage 4 adapter, on the installed package; `verify_stage2.py` on a table built from spacevalue's recorded quotes; and `verify_docs.py`'s own checks, each fed a wrong answer |
| `samebytes hooks check` | the `.githooks/` copies are samebytes' packaged hooks, LF and executable |
| `platform_check.py` | **report only, never a gate** |

🚨  **CI going green says the docs and the seams are intact; it says nothing
whatever about a number.** `asteroid_pipeline/` is gitignored in full, so a
fresh clone has the code and none of the gigabytes Stage 4 reads. The model's
own workflow, in spacemission, builds the Rust on Linux x86-64 and arm64 and
holds it to the Python on the same host, on tables this repository's Stages 1
to 3 install there; that runs this pipeline end to end, and still says nothing
about a Windows number (bit-identity across hosts is not promised).

⚠️  **platform_check.py is informational on purpose.** A GitHub runner is glibc
on x86-64 and the reference host is the Windows UCRT, so a differing libm probe
there is the expected answer, not a finding.

### Verifying Stage 1

Stage 1 builds nothing, so what is left to verify here is the seam: that the
pin names a real release at this pipeline's data contract, and that the catalog
on disk is that release, byte for byte. The builder's own traps -- the
designation regex, the float-typed merge key, the distinct-value lookup -- are
executed by the AsteroidCatalog repository's test suite, where the code is.

```bash
py verify_stage1.py
```

It never writes the catalog; installing is Stage 1's job.

| # | check | what it executes |
|---|---|---|
| 1 | release | the pinned release exists, names itself, and is the data contract `CatalogConfig.pipeline_version` says |
| 3 | bytes | the installed catalog and composition tables match the installed manifest's sha256s, and the manifest is the pinned release |
| 4 | stamps | the rows' `pipeline_version`, `catalog_date` and count match the manifest |
| 8 | provenance | the two `*_source` domains are the labels this pipeline's readers know, and the census reproduces |

Check 1 reads only the release's manifest over the network, so it runs on
CI. Checks 3, 4 and 8 read the catalog Stage 1
installed, and say what would make them run when it is absent. A catalog built
before Stage 1 downloaded releases carries no manifest and fails check 3:
nothing says which build it is. The number 8 is the one that check had when
this file verified the builder in place.

⚠️  **Checks 6 and 7 are retired (master v1.36.0).** Both re-tested the build,
which AsteroidCatalog gates before publishing, and check 3 already proves the
bytes on disk are that build. Check 8 stays because it is a question about this
pipeline: the worked calculation and the dashboard both branch on the two
`*_source` labels. Its counts are pinned to the catalog identity they came
from, so a repin is reported rather than failed.

⚠️  **Checks 2 and 5 are retired too (2026-10-25).** They held the release's
composition and PGM tables to their invariants; AsteroidCatalog's
`tests/test_traps.py` holds every one of them, and its release test holds the
shipped `taxonomy.json` to those tables.

### Verifying the docs

spacemission's `verify.py` proves the model did not change. **`verify_docs.py`
proves the docs still describe the pipeline**, in about a second and with no
baseline:

```bash
py verify_docs.py
```

| # | check | catches |
|---|---|---|
| 1 | defaults | a documented default that no longer matches its dataclass field |
| 2 | versions | the Stage/Version table or CLAUDE.md's `Current:` line drifting from `pipeline_version`, and versions.md's "moved without moving a number" table drifting from any count of it spelled out in prose |
| 3 | row counts | "40 propellants" in this file after a row was added to Stage 3's tables |
| 4 | links | a markdown link to a file that is not there, or an anchor that does not resolve |
| 5 | structure | unbalanced fences, ragged tables, heading-level jumps, duplicate h1/h2, in every markdown file in the repo |
| 6 | dashes | an em- or en-dash in prose a reader sees, or a line left opening with a bare comma: the docs, the root scripts, the tests, and comments in `modules/` |
| 7 | manifests | a list documented in one place drifting from the list defined in another: `requirements.txt` against the modules' `_REQUIRED_PKGS`, CLAUDE.md's alias table against `master.py`, the pinned releases and package tags against every document and requirements file that names them, the spacevalue the installed spacemission needs against the one pinned here, and the `run.bat` and `run.sh` blocks above against their dispatchers |
| 8 | help | a config dial the dashboard renders with no help text, because the UI scrapes its help from the field's own comment |
| 9 | runtime | the thirty-two-cell wall-clock table under [What a first run costs](#what-a-first-run-costs) drifting from `calc.MEASURED_DEST_SECONDS`, and every "N h at &lt;destination&gt;" in `run.bat`, `run.sh` and this file from the newest measurement of its cell. That the constants are what a run took is spacemission's `check_docs.py`'s to hold |
| 10 | transfer | a measurement dropped rather than moved during a reorganisation, `--before OLD.md NEW.md ...` |
| 11 | docstrings | a module, class or function in the repo's own Python with no docstring |
| 12 | pairs | one measurement quoted in CLAUDE.md, which quotes none, and in README |
| 15 | guards | a FETCHING stage module that would overwrite its own outputs when run directly: each must gate its build on `_runtime.confirm_overwrite` and exit on a refusal |
| 17 | dest lists | the launcher menus, the `delivery_destination` row under [Tuning](#tuning) or Stage 4's `DELIVERY_ARCHITECTURES` offering a different set of destinations from `master.DELIVERY_DESTINATIONS` |
| 18 | shim | a `master.<name>` the repo's own Python reads that `master.py` cannot resolve, or that two modules define differently; and a name on `WORKSHEET_READS` or `RUNS_READS`, which [spacesheet](https://github.com/loggger101/spacesheet) and [spaceruns](https://github.com/loggger101/spaceruns) read from here, that has gone |
| 19 | older notes | a link to an older release note or to LESSONS.md whose file or heading is not at its `notes-` tag, or a clone without the tag |

Check 13 moved to spacemission with `verify.py`, and checks 14 and 16 to
[spacesheet](https://github.com/loggger101/spacesheet) with the worksheet they
read; the numbers are not used again. The halves of 3, 7 and 17 that read
MODEL.md and the Rust sources moved with those files, to
[`check_docs.py`](https://github.com/loggger101/spacemission/blob/main/check_docs.py).

Every check fails if a file it is supposed to read is not on disk; the
checks samebytes runs (4, 5, 6, 10, 11 and 12) name it among their findings. Checks 6
and 11 are ratchets: check 6 reads `modules/*.py` through
`tokenize` and `ast`, so it sees only comments and docstrings (the `notes` and
`composition` strings are written into the CSVs, so their text is data), and
reads every other file whole. Check 12 reads README and CLAUDE.md only, and
CLAUDE.md quotes no measurement, so a pair it finds is cut from CLAUDE.md;
`versions.md` is outside it because every section there names the release or
date it belongs to. Why each check exists is in its
docstring.

⚠️  **It checks that a documented *configuration* matches the code, never that
a documented *measurement* is current.** A stale number passes everything in
it. It reads the docs and the module dataclasses and runs nothing, which is why
it costs a second and works on any tree.

## Working copy

The repository is a normal clone inside a OneDrive-synced folder that a second
machine edits too. A sync client and git both believe they own the files, and
three things follow; the editing rules for each are in
[CLAUDE.md](CLAUDE.md#environment):

- **Phantom-modified files.** The sync client churns stat data, so `git status`
  can report a file modified that `git diff` shows unchanged, and
  `git checkout` or `git merge --ff-only` then abort on changes that do not
  exist. `.githooks/drive-restat.sh` re-stats entries whose content matches the
  index, from `post-checkout`, `post-merge` and `post-rewrite`; a fresh clone
  opts in once (below). Never `git stash`.
- **Conflict copies.** A file edited on both machines comes back as
  `<name>-DESKTOP-PJS73RO.<ext>`. Diff it against history, keep the newer side,
  delete the copy, and never commit one.
- **Evicted `.git/` files.** If git fails with `mmap failed`, OneDrive has made
  part of `.git/` online-only. It is not corruption and it clears once the
  files are back; delete nothing in `.git/`.

```bash
git config core.hooksPath .githooks
```

The hooks are samebytes' copies; `python -m samebytes hooks check .` says
whether they still match the pinned release, and CI runs it.

`.gitattributes` pins `*.py`, `*.md` and the other text sources to LF, because
Git for Windows sets `core.autocrlf=true` in its system config by default and a
rewrite to CRLF would put every line of every source into one diff.

## Output

```
<output_dir>/
    asteroid_catalog.csv               ← Stage 1 (the pinned release)
    rejected_entries.csv               ← Stage 1 (the build's validation rejects)
    catalog_manifest.json              ← Stage 1 (which release is installed)
    catalog_taxonomy.json              ← Stage 1 (the build's composition tables)
    mineral_value_catalog.csv          ← Stage 2 (the destination's table)
    mineral_value_manifest.json        ← Stage 2 (which release and destination)
    mineral_value/<tag>/               ← Stage 2 (the pinned release, all eight)
    transportation/
        launch_vehicles.csv            ← Stage 3
        propellants.csv                ← Stage 3
        delta_v_segments.csv           ← Stage 3
        operational_costs.csv          ← Stage 3
        storage_systems.csv            ← Stage 3
        transportation_summary.csv     ← Stage 3
    profitability_catalog.csv          ← Stage 4 (the headline output)
    profitability_catalog.manifest.json ← Stage 4 (both stamps, git commit, sha256)
```

Output files are gitignored; they are regenerated by every run.

### Reading `profitability_catalog.csv`

One row per asteroid; the best mission found for it, across vehicle ×
propellant × return mode × propellant sourcing × rendezvous apsis ×
concentration ratio, sorted by `profit_usd` descending. Note that the *file*
is sorted by profit while the *search* that produced each row optimises
`selection_objective` (cost/revenue by default); those are different questions
and the sort order is the less useful of the two.

Two columns, **`pipeline_version` and `catalog_date`**, are provenance and must
be stripped before comparing two runs; the `PROVENANCE` of spacemission's
`verify.py` is the authoritative list. The column total is deliberately not written here. Ask the
file: `len(pd.read_csv(path, nrows=1).columns)`.

The ones to look at first:

| Column | Meaning |
|--------|---------|
| `designation`, `name`, `spectral_type`, `comp_group` | Which asteroid, and what it's made of |
| `viable` | `profit_usd > 0`. The headline filter |
| `profit_M$`, `gross_M$`, `cost_M$` | Same numbers as the `_usd` columns, in millions, for reading |
| `roi` | `profit / total_cost` |
| `usd_per_kg_cost` | Mission cost per kg actually returned, the cleanest cross-asteroid comparison |
| `vehicle`, `propellant`, `isp_s` | The winning combination |
| `aerocapture_return`, `isru_return` | The architecture the search chose **for this asteroid** |
| `rendezvous_apsis` | `aphelion`, `perihelion` or `reference`, which apsis the transfer meets the target at, resolved against the destination |
| `isru_propellant_kg`, `isru_feed_kg` | Return propellant made on site, and the rock dug to make it. That feed comes off the throughput and mineable-mass budgets before any ore is loaded |
| `isru_plant_kg`, `isru_processing_power_w` | The plant that makes that propellant, and its draw (calc v1.32.0). The plant is in `hardware_total_kg` and the rig's cost; the draw is in `processing_power_w`. Both 0.0 unless the propellant has to be processed, which is hydrolox |
| `dv_out_m_s`, `dv_ret_m_s` | Per-asteroid Δv from its own orbital elements, including any low-thrust penalty |
| `dv_penalty_factor` | 1.0 for chemical, 1.5 for electric; electric can't fly impulsive burns |
| `max_payload_kg` | Material actually returned, after the mining-fraction, rocket-equation, volume and throughput caps |
| `mining_duration_yr` | Time at the asteroid to dig that payload; floors at `station_keeping_floor_yr` |
| `throughput_cap_kg`, `throughput_fits` | Most the rig could dig in `max_mining_duration_yr`, and whether that bound bit |
| `bulk_value_usd_per_kg` | Stage-2 prices × Stage-1 composition × PGM enrichment |
| `volume_fits` | `False` means the capsule volume cap bound the payload, not the mass budget |
| `m_launch_kg`, `m_outbound_prop_kg`, `m_return_prop_kg`, `m_at_asteroid_kg`, `tps_mass_kg` | The mass cascade |
| `m_dry_return_kg` | Return-vehicle dry mass actually flown, the 500 kg base plus `return_structure_frac_of_payload` of the haul. Compare it to `max_payload_kg`: a ratio far above ~7:1 means something has gone slack |
| `ep_system_kg`, `ep_power_w`, `ep_system_cost_usd` | The electric stage: its mass, its power and its price |
| `*_cost_usd` (23 columns) | The cost cascade, line by line: launch, outbound and return propellant, hardware, mining rig, power system, EP stage, tankage, tanker flights, capsule, heat shield, ops, recovery, liability, licensing, launch insurance, NRE, autonomy NRE, contingency. Four of the 23 are the time-bucket aggregates in the next row, plus `total_cost_usd`. `liability_cost_usd` and `launch_insurance_cost_usd` are **0.0** unless `charge_insurance` is set; the columns stay so a charged run and an uncharged one have the same schema |
| `upfront_cost_usd`, `ongoing_cost_usd`, `end_of_mission_cost_usd`, `wacc_multiplier*` | Cost by time bucket, and the WACC factor applied to each. ⚠️  Every `wacc_multiplier*` is **1.0** unless `apply_wacc_compounding` is set, which is off by default since calc v1.22.0. With it set the rig's salvage sits in the end bucket, so `end_of_mission_cost_usd` can be negative |
| `saturation_multiplier`, `market_clearing_fraction`, `unsold_payload_kg`, `surplus_payload_kg` | What the market did to the load. The first is a PRICE multiplier and is 1.0 in every model but `elasticity`; the rest are quantity. `market_clearing_fraction` is the share of the assembled load's gross value that cleared, `surplus_payload_kg` is mass sold past a ceiling at `surplus_price_fraction`, and `unsold_payload_kg` is mass that earned nothing. The last two are exclusive: which one carries the mass is `sell_surplus_at_discount`, and `verify.py` check 7 asserts it |
| `p_success`, `p_mining`, `learning_curve_factor` | ⚠️  All **1.0** by default since calc v1.22.0. `model_reliability` and `model_learning_curve` are off, so these read as "no discount applied" rather than as a measurement |
| `programme_missions`, `fleet_ships`, `missions_per_ship`, `trips_per_ship`, `programme_span_yr`, `programme_calendar_multiplier` | The programme the search chose. N = fleet x campaigns-per-ship, and `trips_per_ship` is what the rig's two bounds allow. ⚠️  The calendar multiplier is 1.0 whenever the cost of capital is off, because it is time-value |
| `pipeline_version`, `catalog_date` | Which version of Stage 4 produced this row, and when |

Running `python modules/calc.py` directly (rather than `master.py`) also
prints a top-20 table, a breakdown by composition group, the winning
vehicle × propellant combinations, and a bar chart of where the money goes.
That last one is the fastest way to see which lever matters: launch-dominated
means try a cheaper vehicle, NRE-dominated means amortise across missions,
WACC-dominated means shorten the mission. ⚠️  The last of those cannot happen
under the calc v1.22.0 defaults, where the cost of capital is off and every
WACC multiplier is exactly 1.0.

Every mineral price column carries a `_usd_per_kg` suffix, prices are
normalised to USD/kg on the way in, everywhere, so the unit is never in
question downstream.

## Results

### What a configure-nothing run answers today

**4.9030x, and still zero viable missions.** The default cell (`cislunar`,
concentrate, programme search on) was run over every row of
`data-2026-12-03` at calc 1.50.0 (spacecost `v0.24.0`, spacevalue `v0.9.2`,
`prices-2026-12-02b`) on 2026-12-23, Stage 4 in Rust ([master v1.101.0](versions.md#master-v11010--calc-v1500)):

| | |
|---|---|
| best case | **2018 DT (M), 4.9030x**: New Glenn on iodine Hall thrusters, one ship flying 3 missions, concentrated 1.95x |
| next | 2021 CX5 (D) 5.0076x, 2016 GS2 (D) 5.1139x, 2005 QP87 (X) 5.1643x, 2010 CE55 (X) 5.1644x |
| evaluable bodies | 807,347 of 1,596,878 |
| median body | 33.5709x |

**The sizing search is what moved last** ([master v1.101.0](versions.md#master-v11010--calc-v1500)):
it now tries both engine layouts to the end and no longer refuses a mission a
hair over its ceiling. Against the same cell before it (calc 1.49.13: 796,503
bodies, median 33.2472x) the best case is unmoved, 10,844 more bodies close, none
is lost and none is worse. The median rises because the bodies that joined are
dear ones; the paired median does not move.

**The xenon tank moved before it** ([master v1.100.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v11000--transportation-v1320--calc-v14913)):
Dawn's flown 0.051 of the load replaces 0.0205. Of the 6,841 bodies that stopped
closing then (calc 1.49.10: 803,331 bodies, median 31.7741x), 3,461 close again
now: the search had lost those, not the tank.

That calc 1.49.10 cell, against the same cell at calc 1.48.0 on the inputs before master v1.89.0's
repin (4.9024x, median 31.7599x, 795,944 bodies), the 795,364 bodies both
evaluated moved by a paired median of 0.0007% (1st to 99th percentile 1.0000x
to 1.0004x), and the catalog's update added 7,967 evaluable bodies and dropped
580.

🚨  **AT CALC 1.48.0 THE WINNER DID NOT MOVE AND THE POPULATION DID**, against
the last full default cell before it (calc 1.46.0, 2026-11-14): 2018 DT is
4.9027x there and 4.9024x at 1.48.0, while **601,713 of the 1,397,657 bodies that closed at 1.46.0 no longer
close**, and the 795,944 that still do are worse by a paired median of
**1.59x**. The release that removes bodies is calc 1.47.0, whose electric stage
flies home instead of being left behind uncounted (its sample kept 57 of 106
rows, at a median 2.05x); calc 1.48.0's cheaper dig moved a median 0.98x. The
paired comparison at every destination is in
[master v1.88.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1880).

#### Every destination at this release: Mars surface is still the best case

The default cell at every destination, over the whole catalog on 2026-12-23
(run14, calc 1.50.0), is the answer to "where is it
best to deliver" today:

| destination | cost / revenue | winner | median body |
|---|---|---|---|
| **`mars_surface`** | **1.6042x** | 2005 QP87 (X), New Glenn on iodine, 3 missions, concentrated 5.10x | **3.8273x** |
| `lunar_surface` | 2.7878x | 2018 DT (M), Falcon Heavy (expendable) on iodine, 3 missions | 21.5283x |
| `mars_orbit` | 4.6088x | 350751 (B), New Glenn on iodine, 12 missions by 4 ships | 17.0653x |
| `cislunar` | 4.9030x | 2018 DT (M), above | 33.5709x |
| `geo` | 6.9903x | 2021 CX5 (D), New Glenn on iodine, 12 missions by 3 ships | 163.5898x |
| `gto` | 9.4187x | 2021 CX5 (D), New Glenn on water-electric, 21 missions by 7 ships | 191.9546x |
| `leo` | 17.5554x | 2018 DT (M), Falcon Heavy (expendable) on xenon, 21 missions by 7 ships | 100.1310x |
| `earth_surface` | 5,935.04x† | 2014 YN (M), Falcon Heavy (expendable) on iodine, 128 missions by 64 ships | 46,017.80x |

† At `max_fleet_ships`, so the ladder's top rung, not an optimum.

All thirty-two cells (both ore states, both programme settings) were last run
together on 2026-12-19/20 (run12, calc 1.49.10), before the xenon tank and the
sizing search moved, so
`leo`'s default cell reads 17.4186x here. The best case of every cell, and how
much each setting buys the median body
(`median(1 - r)` over bodies paired by designation; `r` is the setting on over
off):

| destination | raw, N = 1 | raw, searched | benef, N = 1 | benef + searched | beneficiation | programme search |
|---|---|---|---|---|---|---|
| `mars_surface` | 3.1667x | 2.5386x | 1.7974x | **1.6042x** | 79.7% | 28.6-30.2% |
| `lunar_surface` | 5.6837x | 4.7137x | 3.1996x | **2.7878x** | 74.6-77.1% | 40.5-42.0% |
| `mars_orbit` | 8.9091x | 6.6064x | 6.8365x | **4.6088x** | 53.4-54.2% | 37.8-38.7% |
| `cislunar` | 8.5123x | 6.0326x | 7.1612x | **4.9030x** | 58.6-59.9% | 42.2-45.4% |
| `geo` | 31.0096x | 18.0882x | 11.8713x | **6.9903x** | 63.2-64.0% | 40.3-41.6% |
| `gto` | 36.7275x | 21.4915x | 17.3817x | **9.4187x** | 72.6-74.0% | 39.4-42.4% |
| `leo` | 35.6898x | 24.0888x | 25.5378x | **17.4186x** | 59.9-61.3% | 39.8-44.2% |
| `earth_surface` | 14,519.33x | 11,361.67x | 8,003.89x | **5,935.04x** | 91.6-91.9% | 37.5-42.3% |

Each range is the setting's effect at the other setting's two values. Neither
setting made any body worse, with one exception, as at calc 1.48.0: one `gto`
body is 0.015% worse searched than at N = 1 on concentrate.

#### What moved since calc 1.48.0

The thirty-two cells before these were calc 1.48.0 (run10, 2026-11-23 to
2026-12-05) on `data-2026-11-13`, `prices-2026-11-20` and spacecost
`v0.19.0`; [master v1.89.0 / catalog v1.13.0 / mineral_value v1.23.0 / transportation v1.31.1 / calc v1.49.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1890--catalog-v1130--mineral_value-v1230--transportation-v1311--calc-v1490)
repinned all three. The default cell of run12, before the xenon tank moved,
paired by body against run10:

| destination | winner | calc 1.48.0 | calc 1.49.10 | the median body |
|---|---|---|---|---|
| **`mars_surface`** | 2005 QP87 | 1.21169x | **1.60419x** | +32.4% |
| `lunar_surface` | 2018 DT | 2.78734x | 2.78782x | +0.0003% |
| `mars_orbit` | 350751 | 4.60761x | 4.60875x | +0.0008% |
| `cislunar` | 2018 DT | 4.90243x | 4.90304x | +0.0007% |
| `geo` | 2021 CX5 | 6.98827x | 6.99030x | +0.0238% |
| `gto` | 2021 CX5 | 9.41870x | 9.41875x | +0.0539% |
| `leo` | 2018 DT | 17.41724x | 17.41864x | +0.0152% |
| `earth_surface` | 2014 YN | 5,482.60x | 5,935.04x | +7.7% |

- **Mars surface moves as one**: spacecost v0.23.0 drops the landing burn the
  entry fraction already covered, so a kilogram there is worth a quarter less
  and every mission costs a third more for what it earns. It is still the best
  case.
- **earth_surface follows the precious-metal closes** of 2026-12-01, which fell
  13% (gold) to 30% (silver).
- **The catalog moved no winner.** Gaia DR4 typed 23,904 bodies no source had
  typed; master v1.89.0's samples found no new winner and could not rule one
  out, and the full cells do: every destination's winner is the body the
  samples named, at the value they gave to five figures. The update added
  7,701-9,065 evaluable bodies to each default cell and dropped 14-1,158.
- **Winners move far less than populations**: the paired comparison of
  calc 1.48.0 against the cells before it is in
  [master v1.88.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1880), and this one in
  [master v1.99.12](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v19912).

#### Older full matrices

The earlier full measurements tested older models on older inputs, and are kept
in the history:

- **The seven default cells of 2026-09-30 to 2026-10-03** (calc 1.26.0, with
  `lunar_surface` re-run at calc 1.27.0), where a configure-nothing run
  answered 4.8379x and `mars_surface` first became the best case:
  [the v1.40.0 default cell](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#the-full-catalog-default-cell-at-this-release-2026-09-30).
- **The 28-cell matrix** (calc 1.21.2, 2026-09-11/13): every destination the
  model then had, at both ore states and both programme settings, on the full
  catalog, 63.2 h of compute. Reproducing a cell takes the four calc v1.22.0
  flags above, `model_mineral_phases`, `model_refinery` and
  `model_detailed_phases` off, and the inputs frozen under `frozen/stage2/` and
  `frozen/stage3/` in [spacesheet](https://github.com/loggger101/spacesheet). See [its findings](https://github.com/loggger101/spaceruns/blob/main/history/FINDINGS.md)
  and [the 2026-09 campaign](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#the-2026-09-campaign-population-detail).
- **The cislunar 2x2 at the v1.22.0 defaults** (2026-09-16), where a
  configure-nothing run answered 3.1822x:
  [the full-catalog cislunar 2x2](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#the-full-catalog-cislunar-2x2-at-these-defaults-2026-09-16).

None found a viable mission, and neither does this one.

## Version history

**[`versions.md`](versions.md)** has every release in a line, newest first, and
links each to its note. The notes before master v1.101.0, every superseded
measurement and the [per-module changelogs](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#module-changelogs)
are at the tag [`notes-v1.105.0`](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md). The changelogs are the *schema*
history: which release added which config field and output column, which is
what says whether an archived CSV can answer the question you are asking of it.

The three that most often get quoted out of date:

- [calc v1.17.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1170) flipped **two defaults**, so a
  configure-nothing run no longer reproduces the N = 1 raw tables almost
  everything here was measured at.
- [catalog v1.1.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#catalog-v110--calc-v1130) took the population
  from 89,367 asteroids to 1,554,400, which invalidates every figure older than
  it regardless of how sound the model was.
- [calc v1.14.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1140--transportation-v1110) made market
  saturation see programme size, which changed the **shape** of the
  programme-scale curve and not just its level.

## Data sources

- **The asteroid catalog**, a published [AsteroidCatalog](https://github.com/loggger101/AsteroidCatalog) release merging NASA JPL SBDB, IMCCE SsODNet ssoBFT, NEOWISE Diameters & Albedos V2.0 and MP3C
- **Commodity prices**, a published [spacevalue](https://github.com/loggger101/spacevalue) price release: COMEX and NYMEX closes recorded from Yahoo Finance, and USGS, LME, LBMA, World Bank and Johnson Matthey reference prices, each dated; its CITATIONS.md lists them
- **Fuel-cost proxies**, a recorded [spacecost](https://github.com/loggger101/spacecost) quote snapshot of the NYMEX heating-oil and Henry Hub natural-gas closes

🔔  **[`CITATIONS.md`](CITATIONS.md) is the authority for how to cite these**,
and two of them ask for citation as a **condition of use** rather than as a
courtesy: SsODNet (Berthier et al. 2023) and NEOWISE V2.0 (Mainzer et al. 2019,
doi:10.26033/18S3-2Z54). If a figure from this pipeline is published, those
travel with it. The list above says what each source supplies; it deliberately
does not restate the citations.

### What the catalog's provenance columns say

The catalog is a published [AsteroidCatalog](https://github.com/loggger101/AsteroidCatalog)
release, and every row says where its numbers came from. Two columns matter
most here, because the model's mass, and so its ranking, rests on them:

| column | values | read it as |
|---|---|---|
| `diameter_source` | `measured`, `derived_mass`, `derived_h_measured_albedo`, `derived_h_taxonomy_albedo`, `derived_h_orbit_albedo`, `derived_h_gaia_class_albedo` | only `measured` is a size somebody observed; `derived_mass` is sized from a measured mass at the class density (data contract 1.4.0); the four `derived_h_*` are sized from H and an albedo, `derived_h_gaia_class_albedo` from the albedo of a Gaia placeholder class (1.13.0) |
| `spectral_type_source` | `source`, `tholen`, `albedo`, `albedo_assumed`, `orbit`, `gaia_placeholder`, `unknown` | only `source` and `tholen` rest on a published class; `orbit` types an untyped body from the Trojans outward as D (data contract 1.4.0); `gaia_placeholder` (1.13.0) is AsteroidCatalog's four-class (S, C, V, D) reading of a Gaia DR4 spectrum, cross-validated at 76.5% and filling a class only where no source gave one, inside 4.6 AU |

In `data-2026-12-03`, **149,717** of 1,596,882 bodies have a measured diameter
and 171,109 a taxonomy from a source; 23,904 are typed from a Gaia spectrum
and the rest are inferred. ⚠️  **A Gaia-typed or Gaia-sized body carries
Gaia DR4's non-commercial terms** ([CITATIONS.md](CITATIONS.md)): filter on the
two labels before publishing a figure that rests on one. ⚠️  **Mass is the
exposed quantity**: D scales as `p_V^-0.5` and mass as `p_V^-1.5`, so a
factor-2 albedo error is a factor-2.8 mass error. Filter on
`derived_diameter_is_estimate` before treating a derived row as comparable to
a measured one.

How the albedo tables are built, what 1.4.0 corrected in them, and every
source's quirks are the catalog's to document: see the AsteroidCatalog README
and CHANGELOG. How two sources once contributed nothing for releases while
Stage 1 built the catalog here, and the catalog-size history, are in
[Stage 1 when it built the catalog](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#stage-1-when-it-built-the-catalog).

## History

Pre-git module copies, the original Colab notebook, and the parallel-repo
divergence that made `1.0.6` / `1.1.4` / `1.3.6` each mean two different things:
[Repository history](versions.md#repository-history).

## License

MIT, see [`LICENSE`](LICENSE). That covers the code. It does not cover the
upstream data the pipeline fetches at run time or the third-party code adapted
into it, and [`CITATIONS.md`](CITATIONS.md) is the license position for both.
Two sources require citation as a condition of use, not as a courtesy, and
those citations travel with any published figure derived from this pipeline.
The adapted routine in `orbital.py` is MIT,
Copyright (c) 2013-2018 Brandon Rhodes.
