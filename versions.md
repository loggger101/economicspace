# Version history

Every release of this pipeline in a line, newest first (the earliest share
one), and the full note of each since master v1.101.0.

**The older notes are at the tag [`notes-v1.105.0`](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md)**, whole
and as they were on 2026-12-24: every release back to calc v1.10.0, every
superseded number, each module's changelog, the campaigns' tables, and
[LESSONS.md](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/LESSONS.md).
The table under [Releases](#releases) links each release to its note. To search
all of them from a clone:

```bash
git grep -n WORD notes-v1.105.0 -- versions.md LESSONS.md
```

If git does not know the tag, `git fetch origin tag notes-v1.105.0` brings it.

- **`README.md`**: what the pipeline is, how to run it, and the **current**
  numbers. Where it and a note here overlap, README is the answer and the note
  is how it got there.
- **`CLAUDE.md`**: the rules for editing safely.

## Contents

Every table names the release and the catalog it belongs to; one that does
not say is not to be used.

- [Current versions](#current-versions)
- [How the version numbers work](#how-the-version-numbers-work)
- [What "no number" claims rest on](#what-no-number-claims-rest-on)
- [Releases](#releases)
- [master v1.113.1](#master-v11131)
- [master v1.113.0 / mineral_value v1.26.0 / calc v1.52.0](#master-v11130--mineral_value-v1260--calc-v1520)
- [master v1.112.1](#master-v11121)
- [master v1.112.0](#master-v11120)
- [master v1.111.0 / calc v1.51.0](#master-v11110--calc-v1510)
- [master v1.110.2](#master-v11102)
- [master v1.110.1](#master-v11101)
- [master v1.110.0](#master-v11100)
- [master v1.109.0](#master-v11090)
- [master v1.108.3](#master-v11083)
- [master v1.108.2](#master-v11082)
- [master v1.108.1](#master-v11081)
- [master v1.108.0](#master-v11080)
- [master v1.107.1](#master-v11071)
- [master v1.107.0 / mineral_value v1.25.0 / calc v1.50.1](#master-v11070--mineral_value-v1250--calc-v1501)
- [master v1.106.2](#master-v11062)
- [master v1.106.1](#master-v11061)
- [master v1.106.0](#master-v11060)
- [master v1.105.0](#master-v11050)
- [master v1.104.0](#master-v11040)
- [master v1.103.0](#master-v11030)
- [master v1.102.0](#master-v11020)
- [master v1.101.0 / calc v1.50.0](#master-v11010--calc-v1500)
- [Module changelogs](#module-changelogs)
- [Measurement history](#measurement-history)
- [Repository history](#repository-history)

## Current versions

| Stage | Module | Version | Last changed |
|---|---|---|---|
| 1 | `modules/catalog.py` | **1.13.0** | v1.13.0 still, `data-2026-12-03c`: the same bodies, with every mineral of each class in the composition table; see [master v1.113.0 / mineral_value v1.26.0 / calc v1.52.0](#master-v11130--mineral_value-v1260--calc-v1520). v1.13.0, `data-2026-12-03`: AKARI AcuA and Gaia DR4 as fifth and sixth sources, 23,904 bodies typed from a Gaia spectrum, two provenance labels and 31 columns added; see [master v1.89.0 / catalog v1.13.0 / mineral_value v1.23.0 / transportation v1.31.1 / calc v1.49.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1890--catalog-v1130--mineral_value-v1230--transportation-v1311--calc-v1490). v1.11.0, `data-2026-11-13`: an identity read by its grammar, a sigma kept with the value it came from, an orbit taken whole from one source, NEOWISE fits pooled once, the diameter floor applied last; two columns added (`orbit_provider`, `element_epoch_timescale`); see [master v1.76.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1760--catalog-v1110). v1.10.0, `data-2026-10-21b`: the S complex, Q, K and L carry PGM factors computed from CI bulk over their metal fraction (1.9.0), D, Z, T and P Tagish Lake's carbon (1.10.0), and Eros, Vesta and Bennu their spacecraft shape volumes; no column added. The stamp is [`asteroid_catalog`](https://github.com/loggger101/AsteroidCatalog)'s data contract; since master v1.34.0 Stage 1 installs a published release of that catalog and checks the contract rather than stamping it |
| 2 | `modules/mineral_value.py` | **1.26.0** | v1.26.0, Stage 2 installs `prices-2026-12-02d`, built by spacevalue 0.12.0 from the same closes: nothing sells on the Moon or Mars for more than a new base would pay to make it, a row for every mineral of the full makeup, and a table for the whole solar system; see [master v1.113.0 / mineral_value v1.26.0 / calc v1.52.0](#master-v11130--mineral_value-v1260--calc-v1520). v1.25.0, Stage 2 installs `prices-2026-12-02c`, built by spacevalue 0.10.1 on spacecost v0.24.0 from the same closes as `prices-2026-12-02b`: six reference prices and six world-production ceilings at USGS's 2026 figures; see [master v1.107.0 / mineral_value v1.25.0 / calc v1.50.1](#master-v11070--mineral_value-v1250--calc-v1501). v1.23.0, Stage 2 installs `prices-2026-12-02b`, built by spacevalue 0.9.0 on spacecost v0.23.0 from the `metals-2026-12-02` closes: Mars surface prices a quarter lower, the precious metals re-quoted; see [master v1.89.0 / catalog v1.13.0 / mineral_value v1.23.0 / transportation v1.31.1 / calc v1.49.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1890--catalog-v1130--mineral_value-v1230--transportation-v1311--calc-v1490). v1.22.1, Stage 2 installs `prices-2026-11-20`, built by spacevalue 0.8.7 on spacecost v0.19.0 from the same closes, with the same prices as `prices-2026-11-12`; see [master v1.86.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1860--mineral_value-v1221--transportation-v1280--calc-v1480). v1.21.0, Stage 2 installs `prices-2026-11-12`, built by spacevalue 0.7.0 on spacecost v0.17.1 from the same closes as `prices-2026-10-07`: reference prices re-reviewed, world production revised, one market per in-space demand class (new column `market_id`), and the delivery chains' LOX and recovery; see [master v1.75.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1750--mineral_value-v1210--transportation-v1261--calc-v1460). v1.17.0, the pricing moved to [`spacevalue`](https://github.com/loggger101/spacevalue). The stamp is spacevalue's data contract, checked rather than stamped since master v1.59.0 |
| 3 | `modules/transportation.py` | **1.32.0** | v1.32.0, spacecost v0.24.0: xenon's tank as Dawn flew it, two cells; see [master v1.100.0 / transportation v1.32.0 / calc v1.49.13](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v11000--transportation-v1320--calc-v14913). v1.31.1, spacecost v0.23.0: the Mars landing chain, LOX, iodine, the NTO blends, HTP, electrospray, FEEP and two launch prices; see [master v1.89.0 / catalog v1.13.0 / mineral_value v1.23.0 / transportation v1.31.1 / calc v1.49.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1890--catalog-v1130--mineral_value-v1230--transportation-v1311--calc-v1490). v1.28.0, spacecost v0.19.0: bottled-gas densities from the reference equations of state, excavation 5.7 Wh/kg plus a handling row; see [master v1.86.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1860--mineral_value-v1221--transportation-v1280--calc-v1480). v1.26.1, spacecost v0.17.1: costs in 2026 dollars, LOX at DLA's price, recovery once per batch, a Henry Hub quote read as gross heat, revised propulsion, launch-vehicle, DSN and body rows; see [master v1.75.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1750--mineral_value-v1210--transportation-v1261--calc-v1460). v1.23.6, the config became spacecost's `SpacecostConfig` with two defaults overridden. The stamp follows [`spacecost`](https://github.com/loggger101/spacecost)'s data contract, which owns it since master v1.25.0 |
| 4 | `modules/calc.py` | **1.52.0** | The stamp is [`spacemission`](https://github.com/loggger101/spacemission)'s, which owns the model since master v1.105.0. v1.52.0, an electric stage big enough for its fuel, a rig, burn time and load for each asteroid, fuel depots and ships that fly again, cargo landed on a rocket, the whole makeup, and the solar system as a destination, so default numbers move; see [master v1.113.0 / mineral_value v1.26.0 / calc v1.52.0](#master-v11130--mineral_value-v1260--calc-v1520). v1.51.0, the concentration sweep closes in on its best ratio and the fleet refinement prices every size beside the best, so default numbers move; see [master v1.111.0 / calc v1.51.0](#master-v11110--calc-v1510). v1.50.1, no code moves: the prices under it do; see [master v1.107.0 / mineral_value v1.25.0 / calc v1.50.1](#master-v11070--mineral_value-v1250--calc-v1501). v1.50.0, the electric stage's layout is solved to the end each way and a last settle repair aims under its ceiling, so default numbers move; see [master v1.101.0 / calc v1.50.0](#master-v11010--calc-v1500). v1.49.17, a body's handle and its Delta-v options come from Rust, and no number moves; see [master v1.100.5 / calc v1.49.17](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v11005--calc-v14917). v1.49.16, rows are read a column at a time and a winner is evaluated once, and no number moves; see [master v1.100.4 / calc v1.49.16](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v11004--calc-v14916). v1.49.15, a run's combos are parsed once, and no number moves; see [master v1.100.2 / calc v1.49.15](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v11002--calc-v14915). v1.49.14, the combo bound prices the cost at the payload flown, and no number moves; see [master v1.100.1 / calc v1.49.14](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v11001--calc-v14914). v1.49.13, only its stamp, because the numbers under it move with the xenon tank; see [master v1.100.0 / transportation v1.32.0 / calc v1.49.13](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v11000--transportation-v1320--calc-v14913). v1.49.12, the combo with the highest bound is searched first, and no number moves; see [master v1.99.16 / calc v1.49.12](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v19916--calc-v14912). v1.49.11, Stage 4's result frame is built by es_core, the frame pandas builds, and no number moves; see [master v1.99.14 / calc v1.49.11](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v19914--calc-v14911). v1.49.10, an opt-in cache of the parsed catalog, and no number moves; see [master v1.99.9 / calc v1.49.10](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1999--calc-v14910). v1.49.9, Stage 4's CSV is written by es_core, byte-identical, and no number moves; see [master v1.99.8 / calc v1.49.9](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1998--calc-v1499). v1.49.8, `evaluate_asteroid`'s combo loop runs in Rust, and no number moves; see [master v1.99.6 / calc v1.49.8](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1996--calc-v1498). v1.49.7, a body's handles after its first are derived from it rather than parsed whole, and no number moves; see [master v1.99.5 / calc v1.49.7](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1995--calc-v1497). v1.49.6, the pre-filter's second stage and the combo bound run in Rust, and no number moves; see [master v1.99.0 / calc v1.49.6](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1990--calc-v1496). v1.49.5, the ratio search runs in Rust, and no number moves; see [master v1.98.0 / calc v1.49.5](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1980--calc-v1495). v1.49.4, the search's candidates are evaluated in Rust whole, and no number moves; see [master v1.97.0 / calc v1.49.4](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1970--calc-v1494). v1.49.3, the Rust ladder computes the programme helpers itself, and no number moves; see [master v1.96.0 / calc v1.49.3](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1960--calc-v1493). v1.49.2, the Rust ladder sells a capped rung itself, and no number moves; see [master v1.91.0 / calc v1.49.2](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1910--calc-v1492). v1.49.1, the search ranks candidates by key and evaluates the winner in full once, and no number moves; see [master v1.90.0 / calc v1.49.1](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1900--calc-v1491). v1.49.0, no code here moves: the catalog, prices and tables under it do, so default numbers move; see [master v1.89.0 / catalog v1.13.0 / mineral_value v1.23.0 / transportation v1.31.1 / calc v1.49.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1890--catalog-v1130--mineral_value-v1230--transportation-v1311--calc-v1490). v1.48.0, no code here moves: Stage 3's spacecost v0.19.0 tables lower dig energy and move the gas densities, so default numbers move; see [master v1.86.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1860--mineral_value-v1221--transportation-v1280--calc-v1480). v1.47.0, the heat shield scales with Earth entry speed and no electric stage that burns on the way home is left behind, so default numbers move; see [master v1.85.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1850--calc-v1470). v1.46.0, no code here moves: Stage 4 imports `spacevalue.cargo` from spacevalue 0.7.0, which pools a hold's sale by the Stage 2 table's `market_id`, so the commodities of one in-space demand class share one allowance; see [master v1.75.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1750--mineral_value-v1210--transportation-v1261--calc-v1460). v1.45.0, sixteen General_Research method flags become the default, so default numbers move; see [master v1.73.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1730--calc-v1450). v1.44.0, an opt-in FAA per-event fee, off by default, and no default number moves; see [master v1.72.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1720--calc-v1440). v1.43.0, the ladder's market pooling is built once per solve instead of once per rung, and no number moves; see [master v1.70.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1700--calc-v1430). v1.42.0, a programme rung whose market-capped sale cannot beat its ladder's best so far is not sold, and no number moves; see [master v1.69.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1690--calc-v1420). v1.41.0, a combo whose best possible result cannot beat the body's best so far is skipped, and no number moves; see [master v1.68.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1680--calc-v1410). v1.40.0, two opt-in flags finished and all of them run together, and no default number moves; see [master v1.67.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1670--calc-v1400). v1.39.0, four more opt-in changes, off by default, and no default number moves; see [master v1.66.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1660--calc-v1390). v1.38.0, seven more opt-in changes, off by default, and no default number moves; see [master v1.65.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1650--calc-v1380). v1.37.0, three more opt-in method changes, off by default, and no default number moves; see [master v1.64.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1640--calc-v1370). v1.36.0, five opt-in method changes, all off by default, and no default number moves; see [master v1.63.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1630--calc-v1360). v1.35.0, eight candidates on paths a default run never takes (fixed N, reliability, cost of capital, the off side of two flags, a release of the wrong contract) and the pre-filter line, and no default number moves; see [master v1.62.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1620--calc-v1350) |
| - | `master.py` | **1.113.1** | `MASTER_VERSION` in `master.py`, typed once: since v1.57.0 the file is a hand-written shim over the `modules` package, and `build_master.py` is gone |

⚠️  **The authority is the `pipeline_version` field in each module's config
dataclass (in the package it comes from, for Stages 3 and 4), never a table.** This one has rotted before: the README's copy read
calc 1.16.0 until 2026-08-21, four releases behind. Check the dataclass.

## How the version numbers work

Each module carries a `pipeline_version` that is stamped into every output CSV,
so the stamp is the only way to tell which code produced a given catalog.

**The rule is one-directional: changing any number a run produces means
bumping. Bumping does not mean a number changed.** Reading a version as
evidence that a result moved is the mistake the table below exists to prevent.

Fifty-seven stamps so far have moved without moving a number:

| stamp | why it moved | what a re-run gives |
|---|---|---|
| calc `1.10.1` | performance only | bit-identical, verified |
| calc `1.14.1` | performance only | bit-identical, verified |
| calc `1.14.2` | performance only | bit-identical, verified |
| calc `1.17.0` | **two defaults flipped** | bit-identical *only if configured explicitly* |
| calc `1.17.1` | performance only | bit-identical, verified |
| calc `1.17.2` | performance only | bit-identical, verified |
| calc `1.17.3` | **dead code removed** | bit-identical, verified |
| calc `1.17.4` | performance only | bit-identical, verified |
| calc `1.17.5` | performance only | bit-identical, verified |
| calc `1.17.6` | performance only | bit-identical, verified |
| calc `1.17.7` | **memory bound** | bit-identical, verified |
| mineral_value `1.7.1` | **silent default closed** | bit-identical, verified |
| calc `1.17.8` | **a new upstream check** | bit-identical, verified |
| calc `1.18.0` | **a sixth destination** | bit-identical, verified |
| mineral_value `1.8.0` | **a sixth destination** | bit-identical, verified |
| transportation `1.13.0` | **three reference rows** | bit-identical, verified |
| calc `1.19.0` | **a seventh destination** | bit-identical, verified |
| mineral_value `1.9.0` | **a seventh destination** | bit-identical, verified |
| transportation `1.14.0` | **four reference rows** | bit-identical, verified |
| transportation `1.15.0` | **a sixth reference table** | bit-identical, verified |
| calc `1.19.1` | **a check that cried wolf** | bit-identical, verified |
| transportation `1.17.2` | **citations only** | bit-identical by construction: Stage 4 reads no `notes` |
| mineral_value `1.12.3` | **citations only** | bit-identical by construction: Stage 4 reads no `notes` |
| transportation `1.17.3` | **citations only** | bit-identical by construction: Stage 4 reads no `notes` |
| transportation `1.18.1` | **citations only** | bit-identical by construction: Stage 4 reads no `notes` |
| transportation `1.19.0` | **two launch rows no mission can fly** | bit-identical, verified |
| calc `1.31.0` | **an eighth destination** | bit-identical, verified |
| mineral_value `1.16.0` | **an eighth destination** | bit-identical, verified |
| transportation `1.23.6` | **citations only** | bit-identical by construction: Stage 4 reads no `notes` |
| mineral_value `1.17.0` | **the pricing moved to spacevalue** | bit-identical, verified |
| calc `1.33.0` | **the cargo valuation moved to spacevalue** | bit-identical, verified |
| calc `1.34.0` | **an opt-in spin limit** | bit-identical, verified (the limit is off by default) |
| calc `1.36.0` | **five opt-in method changes** | bit-identical, verified (all five are off by default) |
| calc `1.37.0` | **three opt-in method changes** | bit-identical, verified (all three are off by default) |
| calc `1.38.0` | **seven opt-in changes** | bit-identical, verified (all seven are off by default) |
| calc `1.39.0` | **four opt-in changes** | bit-identical, verified (all four are off by default) |
| calc `1.40.0` | **two opt-in flags finished** | bit-identical, verified (both are off by default) |
| calc `1.41.0` | performance only | bit-identical, verified |
| calc `1.42.0` | performance only | bit-identical, verified |
| calc `1.43.0` | performance only | bit-identical, verified |
| calc `1.44.0` | **one opt-in fee** | bit-identical, verified (off by default) |
| calc `1.49.1` | performance only | bit-identical, verified |
| calc `1.49.2` | performance only | bit-identical, verified |
| calc `1.49.3` | performance only | bit-identical, verified |
| calc `1.49.4` | performance only | bit-identical, verified |
| calc `1.49.5` | performance only | bit-identical, verified |
| calc `1.49.6` | performance only | bit-identical, verified |
| calc `1.49.7` | performance only | bit-identical, verified |
| calc `1.49.8` | performance only | bit-identical, verified |
| calc `1.49.9` | performance only | bit-identical, verified (and the CSV byte-identical) |
| calc `1.49.10` | performance only | bit-identical, verified (the cached frame identical to the parse, bit for bit) |
| calc `1.49.11` | performance only | bit-identical, verified (the result frame identical to pandas', dtype for dtype and bit for bit) |
| calc `1.49.12` | performance only | bit-identical, verified |
| calc `1.49.14` | performance only | bit-identical, verified |
| calc `1.49.15` | performance only | bit-identical, verified |
| calc `1.49.16` | performance only | bit-identical, verified |
| calc `1.49.17` | performance only | bit-identical, verified |

⚠️  **Read the module, not just the number.** `1.7.1` and `1.17.1` are different
modules and unrelated releases, and so are `1.13.0` and `1.18.0`, which shipped
together. Every row above is calc except `mineral_value 1.7.1`,
`mineral_value 1.8.0`, `mineral_value 1.9.0`, `transportation 1.13.0`,
`transportation 1.14.0`, `transportation 1.15.0`, `transportation 1.17.2`,
`mineral_value 1.12.3`, `transportation 1.17.3`, `transportation 1.18.1`,
`transportation 1.19.0`, `mineral_value 1.16.0`, `transportation 1.23.6` and
`mineral_value 1.17.0`.

⚠️  **Derive any count of these from the table, not from a sentence.** Thirteen
rows are performance stamps and thirty are not, and that split rotted in prose
three times before `verify_docs.py` check 2 started holding both copies of this
table to each other and both sentences to the tables. It is spelled out here
*because* it is checked; a count nothing checks is a number waiting to rot.

**Console text is not output.** The 2026-08-23 pass that rewrote all 243
`print()` calls to pure ASCII bumped nothing, because no CSV byte changed. That
cuts against `1.17.3` (bumped for dead code) and `mineral_value 1.7.1` (bumped
while bit-identical); both were choices the rule permits, not obligations.

## What "no number" claims rest on

Almost every release below is argued from **bit-identity**: not "the numbers
look right" but "these are the same floats, and here is the hash." The
checks are committed as `verify.py`, in spacemission since master v1.105.0; see
[Verifying a change](https://github.com/loggger101/spacemission#verifying-a-change).

⚠️  Before 2026-08-21 every release rebuilt those checks from memory and threw
them away, and eleven harness bugs came out of it; three of which produced
conclusions that were written down before being caught. Where a release note
below quotes a hash, it was produced by a harness that no longer exists; the
four cell hashes `verify.py` prints reproduce the ones committed for v1.17.4
and v1.17.6 exactly, which is what makes it a replacement for those rather than
a twelfth one to have to trust.

## Releases

Newest first. Each heading names every module whose `pipeline_version`
moved in that release.

| release | date | what it was |
|---|---|---|
| [master v1.113.1](#master-v11131) | 2027-01-01 | **Every destination measured again with missions designed for their asteroid**, and the solar system for the first time: `cislunar` is the best place at 2.5736x, 5,800,492 more rows close than at calc 1.51.0 and none is lost, and still no mission pays; no stamp moves |
| [master v1.113.0 / mineral_value v1.26.0 / calc v1.52.0](#master-v11130--mineral_value-v1260--calc-v1520) | 2027-01-01 | **The mission is designed for the asteroid, ships are filled at depots and fly again, and the solar system is a destination.** An electric stage is big enough for the fuel it burns, cargo lands on the Moon and Mars on a rocket, and every mineral of an asteroid has a name. In samples every place in orbit gets much cheaper, `mars_surface` stops being the best, and no mission pays |
| [master v1.112.1](#master-v11121) | 2026-12-27 | **Every destination measured again with the finer searches**: the same 6,851,808 rows close, every destination keeps its best body and none turns a profit; a body costs a mean 0.6% to 1.8% less for what it earns, and 1,230 are worse, by 3.3% at most; no stamp moves |
| [master v1.112.0](#master-v11120) | 2026-12-26 | **The Rust engine has releases of its own**: spacemission 0.6.0 uses es_core 1.0.0, known by the Rust it was built from, so a repin that leaves the Rust alone is one line, and a result's manifest names the engine that ran; no stamp and no number moves |
| [master v1.111.0 / calc v1.51.0](#master-v11110--calc-v1510) | 2026-12-26 | **Two searches end closer to the best**: how hard to concentrate, and how many ships. On 20,000 bodies a destination, cost over revenue falls by a mean 0.6% to 1.9%, no body starts or stops closing, 20 of 86,461 are worse, and a run takes a third longer |
| [master v1.110.2](#master-v11102) | 2026-12-26 | **Each package's pin is typed once**: the tags of spacecost, spacevalue and spacemission are read from `requirements.txt`, and one that cannot be read stops the run instead of asking PyPI for the name; no stamp and no number moves |
| [master v1.110.1](#master-v11101) | 2026-12-26 | **A run at Earth's surface is no longer called stale**: spacemission 0.4.1 knows which columns that price table never has; no stamp and no number moves |
| [master v1.110.0](#master-v11100) | 2026-12-26 | **The Results page is a package, and the full runs can be downloaded**: spaceview shows a results file in the dashboard or by itself, spaceruns publishes run 15 whole and small, spacemission's reading, checking and writing leave `calc.py`, and the dashboard asks for Streamlit 1.51 to 2; no stamp and no number moves |
| [master v1.109.0](#master-v11090) | 2026-12-26 | **Smaller inputs, and each stage's package does its own work**: Stage 1 installs 490 MB instead of 2.5 GB, the same bodies; spacevalue installs its own price release; spacemission needs no spacevalue, brings a ready-made Rust engine, and says which inputs it needs and how the dashboard shows its settings; no stamp and no number moves |
| [master v1.108.3](#master-v11083) | 2026-12-25 | **Every destination measured again on USGS's 2026 prices**: the same 6,851,808 rows close and every winner stands; a delivery to Earth's surface costs 0.77% less for what it earns, and nothing in space moves by a visible amount; no stamp moves |
| [master v1.108.2](#master-v11082) | 2026-12-25 | **The dashboard finds Stage 4's settings in either file**: `ui_meta.py` reads their help from spacemission's `settings.py` where there is one; no stamp and no number moves |
| [master v1.108.1](#master-v11081) | 2026-12-25 | **The measured run times live here**: `run_times.py` and the log it is held to, in `runtimes/`; the launcher menu's hours come from it; no stamp and no number moves |
| [master v1.108.0](#master-v11080) | 2026-12-25 | **One menu behind both launchers, and the Results page opens a file by itself**: `menu.py` and `results_view.py`; the page names a body with no name; no stamp and no number moves |
| [master v1.107.1](#master-v11071) | 2026-12-25 | **Stage 2's check compares the installed price table with the checksum recorded beside it**, and the finished designs of the December split are read at the tag `notes-v1.107.0`; no stamp and no number moves |
| [master v1.107.0 / mineral_value v1.25.0 / calc v1.50.1](#master-v11070--mineral_value-v1250--calc-v1501) | 2026-12-25 | **Prices at USGS's 2026 figures**: `prices-2026-12-02c`; six reference prices and six world ceilings move. On 20,000 bodies a destination no in-space result moves by more than 0.06%, and a delivery to Earth's surface costs 0.77% less for what it earns |
| [master v1.106.2](#master-v11062) | 2026-12-25 | **The host check asks how pandas reads a decimal**, through samebytes v0.6.0, and spacemission `v0.1.1` carries the pandas limit itself; no stamp and no number moves |
| [master v1.106.1](#master-v11061) | 2026-12-25 | **A new install reproduces the recorded numbers again**: pandas is held below 3.1, whose CSV reader moves Stage 4's last bits; no stamp and no number moves |
| [master v1.106.0](#master-v11060) | 2026-12-24 | **The older release notes and LESSONS.md are read at a tag**, `notes-v1.105.0`: this file goes from 1,143 KB to 98 KB; no stamp and no number moves |
| [master v1.105.0](#master-v11050) | 2026-12-24 | **Stage 4's model is its own repository**, spacemission: the model, its Rust engine, the harnesses that check them and MODEL.md; no stamp and no number moves |
| [master v1.104.0](#master-v11040) | 2026-12-24 | **Full measured runs start from spaceruns**: the 2026-09 queue and its five helpers leave; no stamp and no number moves |
| [master v1.103.0](#master-v11030) | 2026-12-24 | **The campaigns' records are their own repository**, spaceruns: 100 files, copied with the same git hashes; no stamp and no number moves |
| [master v1.102.0](#master-v11020) | 2026-12-24 | **The verification worksheet is its own repository**, spacesheet: 92 files, 23,700 lines of Python and 42% of the bytes tracked here; every page it builds is the page it built here; no stamp and no number moves |
| [master v1.101.0 / calc v1.50.0](#master-v11010--calc-v1500) | 2026-12-23 | **The engine layout is searched, and a mission a hair over its ceiling is not refused**: the default cell at all eight destinations again; every winner stands, 225,453 more missions close, none is lost, and 12 of 6,626,355 are worse, by at most 0.7% |
| [master v1.100.5 / calc v1.49.17](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v11005--calc-v14917) | 2026-12-22 | **A body's handle and its Delta-v options come from Rust**: the full raw cislunar cell went from about 200 s to 172 s, run back to back; no number moves |
| [master v1.100.4 / calc v1.49.16](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v11004--calc-v14916) | 2026-12-22 | **Rows are read a column at a time, and a winner is evaluated once**: 26 to 33 s off each full cislunar cell, run back to back; no number moves |
| [master v1.100.3](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v11003) | 2026-12-22 | **The xenon tank's full cells**: the default cell at all eight destinations; every winner stands, `leo` alone moves (17.5554x), and 71,870 of 6,698,073 missions no longer close; no stamp moved |
| [master v1.100.2 / calc v1.49.15](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v11002--calc-v14915) | 2026-12-22 | **A run's combos are parsed once, not once an asteroid**: the full raw cislunar cell went from 453.6 s to 265.0 s, run back to back; no number moves |
| [master v1.100.1 / calc v1.49.14](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v11001--calc-v14914) | 2026-12-22 | **The combo bound prices the cost at the payload flown**: about four in five of the candidates that were evaluated no longer are; the full raw cislunar cell went from 509.8 s to 453.6 s, run back to back; check 8 now runs at every destination; no number moves |
| [master v1.100.0 / transportation v1.32.0 / calc v1.49.13](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v11000--transportation-v1320--calc-v14913) | 2026-12-22 | **Xenon flies in the tank Dawn flew**, 0.051 of its load and not 0.0205 (spacecost `v0.24.0`, spacevalue `v0.9.2`): the best case moves at `leo` alone (+0.8%), bodies flying xenon are a median 2-17% worse, and 175 of 32,912 sampled missions no longer close; three other outlying values were tested the same way and kept, each with its price in MODEL.md |
| [master v1.99.20](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v19920) | 2026-12-21 | **The verification sheet's sources opened and checked**: the figures of over sixty cited works found on their own pages, eight lines corrected; no stamp moves |
| [master v1.99.19](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v19919) | 2026-12-21 | **The verification sheet prints no path into the project's own packages**: it says which part of the model holds a number, and the ore table leads with the published work too; no stamp moves |
| [master v1.99.18](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v19918) | 2026-12-21 | **The verification sheet reads as an outside reviewer needs it**: the published work leads every input and the model's file follows, the calculation starts on the first page, and nothing on it names a file or a log a reader cannot open; no stamp moves |
| [master v1.99.17](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v19917) | 2026-12-21 | **Every input on the verification sheet carries a published figure for that very quantity**: a register of 742 lines from 153 works replaces the quotation of a row's notes; inputs with nothing behind them fall from 1,122 to 0 over all 140 archives, and those a loosely related paper had been credited with are marked as the judgements they are; no stamp moves |
| [master v1.99.16 / calc v1.49.12](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v19916--calc-v14912) | 2026-12-21 | **The combo with the highest bound is searched first**, so its answer prunes the combos before it too: 5.1% fewer candidates on 4,000 cislunar beneficiated searched rows; the winner and its ties unchanged; no number moves |
| [master v1.99.15](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v19915) | 2026-12-20 | **The worked calculation shows every choice the search made**: the whole chain of repairs, the loads tried under the body budget, both relaxed re-solves, where each concentration rung's ratio comes from, the surface-escape gate, and the catalog build each run read; all 140 archives hold up with every compared column bit-exact, from 133; no stamp moves |
| [master v1.99.14 / calc v1.49.11](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v19914--calc-v14911) | 2026-12-20 | **Stage 4's result frame built by es_core**: `pd.DataFrame(results)` was the parent's largest serial step left (about 42 s of a full raw cell); 8.2-8.6 s to 2.0-2.3 s on 232,442 real rows, the frame identical to pandas' under pandas 2.3.3 and 3.0.5; no number moves |
| [master v1.99.13](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v19913) | 2026-12-20 | **The worked calculation derives what the run read, as it read it, and every published equation and cited constant names its real-world source**: every compared column on the thirteen test rows bit-exact; constants cited at calc's own line, and their values evaluated there; each published relation's works beside its equation and in a References part read from CITATIONS.md; 133 of 140 archives hold up, the 7 others as before; no stamp moves |
| [master v1.99.12](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v19912) | 2026-12-20 | **Every destination re-measured at calc 1.49.10** (run12): the thirty-two cells in 15.2 h against 260.3 h at calc 1.48.0, 8.6-22.0x less cell by cell; `MEASURED_DEST_SECONDS` and `MEASURED_CELL_SECONDS` follow, and README's results are full cells again, every winner the one master v1.89.0's samples named; no stamp moves |
| [master v1.99.11](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v19911) | 2026-12-19 | **The verification sheet cites the exact file, row and column (or line) of every value, opens each and finds the value there, and follows the model's own order**; three printed values found that were not in the cell they cited; no stamp moves |
| [master v1.99.10](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v19910) | 2026-12-19 | **The worked calculation derives calc 1.47.0's electric units and entry-speed shield**: the default cislunar winner 96 of 96 bit-exact, where 37 quantities DIFFERed; two-unit, scaled-shield, ISRU and pre-1.47.0 rows reproduce; `known_gap` retired; no stamp moves |
| [master v1.99.9 / calc v1.49.10](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1999--calc-v14910) | 2026-12-19 | **The parsed catalog, cached between runs (opt-in)**: `ECONOMICSPACE_CATALOG_CACHE`; a hit loads in about 8 s against about 41 s to parse, the frame identical to the bit under both pandas versions; no number moves |
| [master v1.99.8 / calc v1.49.9](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1998--calc-v1499) | 2026-12-19 | **Stage 4's CSV written by es_core, byte for byte**: about 85 s to about 6.5 s a cell, in the parent after the pool; the writer pandas-identical on four whole cells, both pandas versions; no number moves |
| [master v1.99.7](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1997) | 2026-12-19 | **the cislunar 2x2 re-measured at calc 1.49.8**: 531 / 586 / 1,945 / 2,221 s, 7.0-15.8x less than at calc 1.48.0 with no arithmetic moved; `MEASURED_CELL_SECONDS`, the banners and the launcher menus follow; about three minutes of every cell is now serial in the parent; no stamp moves |
| [master v1.99.6 / calc v1.49.8](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1996--calc-v1498) | 2026-12-11 | **`evaluate_asteroid`'s combo loop in Rust** (L2 of the combo-loop plan): one `es_core.LoopGrid.run` per body, with the Python loop's order, caches and comparisons; about 19% off a beneficiated searched body and 53% off a raw searched one; every row byte-identical |
| [master v1.99.5 / calc v1.49.7](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1995--calc-v1497) | 2026-12-11 | **A body's search handles built once, not once per combo**: dict keys read as cached interned strings (M11), and every combo's `M3fHandle` after a body's first derived from it (L1 of the combo-loop plan); per asteroid about -8.5% (benef/search) and -21% (raw/search), every answer identical |
| [master v1.99.4](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1994) | 2026-12-11 | **es_core's native search about 4.5% faster again** (named reads at their places, the knapsack's mix moved rather than copied, sale names borrowed); no calc stamp and no number moves |
| [master v1.99.3](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1993) | 2026-12-11 | **es_core's allocator: mimalloc, the native search about 23% faster** (every Rust allocation in the module, the linked spacevalue knapsack's included, off the Windows process heap); no calc stamp and no number moves |
| [master v1.99.2](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1992) | 2026-12-11 | **es_core internals again: the native search about 21% faster** (names compared by address first, the phase order and refinery rates fixed once a handle, fewer copies into the ladder, the ladder's maps reused); no calc stamp and no number moves |
| [master v1.99.1](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1991) | 2026-12-11 | **es_core internals: the native search 20-28% faster** (a faster hash, fewer allocations, the loop's inputs mapped once); no calc stamp and no number moves |
| [master v1.99.0 / calc v1.49.6](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1990--calc-v1496) | 2026-12-11 | **The pre-filter's second stage and the combo bound in Rust**: every answer and key identical to calc's; per asteroid -13% (benef) and -31% (raw) for the pre-filter, -8% and -14% for the bound; every row byte-identical |
| [master v1.98.0 / calc v1.49.5](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1980--calc-v1495) | 2026-12-10 | **M4: the ratio search in Rust, one crossing per combo**: every combo of the samples identical, search time a further -12.7% benef and -11.8% raw; every row byte-identical |
| [master v1.97.0 / calc v1.49.4](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1970--calc-v1494) | 2026-12-10 | **M3f: the search's candidates evaluated in Rust whole, wired**: every live frame of eleven configurations identical, benef search time -69.6%, raw -25.4%; every row byte-identical |
| [master v1.96.0 / calc v1.49.3](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1960--calc-v1493) | 2026-12-10 | **M3e: the programme helpers native in the Rust ladder, and the prologue, programme choice and key in Rust with no Python** (replay only): 200,405 grid and 4,333 live helper calls identical, the shadow comparing 241,201, the native key identical on every frame it answers (2,716 of 2,722 benef, 5,623 of 6,053 raw); every row byte-identical |
| [master v1.95.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1950) | 2026-12-10 | **M3c2: the containment and plant settles in Rust**, completing the settle-up: 26,637 live frames through the containment (452,404 locals) and 29,535 through the plant settle (15,189 repairs and 1,258 refusals as Python's); not yet wired; no stamp and no number moves |
| [master v1.94.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1940) | 2026-12-10 | **M3b and M3c1: the sizing loop called from Rust, the exits after it, and the settle-up to the mass balance**, against 275,793 live loops and 27,078 frames past them (every state, repair, refusal, recursion and settled local as Python's); not yet wired; no stamp and no number moves |
| [master v1.93.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1930) | 2026-12-09 | **M3a: the evaluator in Rust up to the sizing loop's call**, replayed against live Python frames (31.9 M keywords on 159,499 frames identical) and fuzzed; not yet wired; no stamp and no number moves |
| [master v1.92.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1920) | 2026-12-09 | **the cost prologue in Rust** (M2 of `rust/es_core/RATIO_SEARCH.md`), proven on 29,437 replayed calls and 194,063 fuzzed ones and not yet wired; no stamp and no number moves |
| [master v1.91.0 / calc v1.49.2](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1910--calc-v1492) | 2026-12-09 | **the Rust ladder sells a capped rung itself** (M1 of `rust/es_core/RATIO_SEARCH.md`): no default capped rung calls Python back; every row byte-identical; search about 4.3% faster in Rust mode (paired, benef and raw) |
| [master v1.90.0 / calc v1.49.1](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1900--calc-v1491) | 2026-12-09 | **the search ranks candidates by key and evaluates the winner in full once** (M0 of `rust/es_core/RATIO_SEARCH.md`); `es_core`'s ladder returns the winning rung's total and gross; every row byte-identical; beneficiated search 9% to 11% faster in Rust mode (paired), raw 3% |
| [master v1.89.0 / catalog v1.13.0 / mineral_value v1.23.0 / transportation v1.31.1 / calc v1.49.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1890--catalog-v1130--mineral_value-v1230--transportation-v1311--calc-v1490) | 2026-12-08 | **spacecost `v0.23.0`, spacevalue `v0.9.0`, `prices-2026-12-02b` and catalog `data-2026-12-03`**: every published upstream release adopted; on samples Mars surface 32.4% and earth_surface up to 8.3% worse, in space parts per million to 0.1%; Gaia DR4 retypes 23,904 bodies and moves no winner |
| [master v1.88.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1880) | 2026-12-08 | **every destination's 2x2 measured whole at calc 1.48.0, Stage 4 in Rust**: 32 cells, 260.3 h, `gto`'s first; the runtime table, banners and launcher hours move to it (default cell 9.0 h at cislunar); the default cell's winner unmoved while the median body is worse at every destination since its last full cell; one `gto` body worse searched than at N = 1. No stamp and no model number moves |
| [master v1.87.1](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1871) | 2026-11-23 | **the Rust shadow's verdict requires each path only where it was due to run** (outside-solver calls only with a prune on; cargo calls counted from their arguments), after an audit found two clean runs failed; harness only, no stamp and no number moves |
| [master v1.87.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1870) | 2026-11-23 | **Rust by default for Stage 4 wherever it is installed** (`ECONOMICSPACE_RUST` unset or `auto`; `=0` forces Python, `=1` requires Rust); a host without it runs Python as before; no stamp and no number moves |
| [master v1.86.1](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1861) | 2026-11-23 | **the opt-in Rust sizing loop models `separate_ep_units`**, so under the defaults it answers every loop again (0% since master v1.85.0); no stamp and no number moves |
| [master v1.86.0 / mineral_value v1.22.1 / transportation v1.28.0 / calc v1.48.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1860--mineral_value-v1221--transportation-v1280--calc-v1480) | 2026-11-20 | **spacecost `v0.19.0`, spacevalue `v0.8.7` and `prices-2026-11-20`**: Stage 2's prices unchanged; cheaper dig and the EOS gas densities move cost over revenue a median 0.98x to 0.99x |
| [master v1.85.0 / calc v1.47.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1850--calc-v1470) | 2026-11-19 | **the heat shield scales with entry speed, and the electric stage that burns on the way home flies home**: earth_surface cost per kg a median 1.065x; cislunar keeps 57 of 106 sampled rows at a median 2.05x |
| [master v1.84.2](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1842) | 2026-11-19 | **the git commit recorded beside every Stage 4 result**; no number moves |
| [master v1.84.1](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1841) | 2026-11-19 | **the rotation-period fallback named a historical prior**; no number moves |
| [master v1.84.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1840) | 2026-11-19 | **a provenance file for the frozen Stage 2 tables, printed on the worksheet**; no frozen CSV byte, stamp or number moves |
| [master v1.83.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1830) | 2026-11-19 | **the frozen tank row's limits, on the page and in the provenance file, and two references**; no frozen CSV byte, stamp or number moves |
| [master v1.82.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1820) | 2026-11-19 | **two more frozen-row corrections in the provenance file**, Ariane 6 (A64)'s price basis and the dark fraction's Vesta comparator; no frozen CSV byte, stamp or number moves |
| [master v1.81.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1810) | 2026-11-19 | **twenty-three General_Research citation candidates in the verification worksheet and the frozen-table provenance file**: scope sentences on twenty-odd inputs, one composite delta-v leg cited to both its rows, the build commit in the footer; worksheet text and comments only, so no stamp and no number moves |
| [master v1.80.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1800) | 2026-11-18 | **the worksheet quotes a frozen row's current spacecost counterpart**, and nine more frozen-row corrections in the provenance file; worksheet text only, so no stamp and no number moves |
| [master v1.79.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1790) | 2026-11-18 | **twenty-four General_Research candidates on the frozen Stage 3 tables**, recorded in a provenance file beside them; no frozen CSV byte, stamp or number moves |
| [master v1.78.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1780) | 2026-11-18 | **eight General_Research citation candidates**: six orbital constants cited where they are set and in the verification worksheet, two references added to CITATIONS; comments and worksheet text only, so no stamp and no number moves |
| [master v1.77.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1770) | 2026-11-18 | **Stage 4's hottest paths in Rust, opt-in** (`ECONOMICSPACE_RUST=1`, `requirements-rust.txt`): the payload solver, sizing loop and programme ladder in `es_core`, the knapsack in spacevalue `v0.7.1`'s binding; a full cislunar cell in Rust mode is identical to the Python cell on every row, so no stamp and no number moves |
| [master v1.76.0 / catalog v1.11.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1760--catalog-v1110) | 2026-11-13 | **Stage 1 repins to `data-2026-11-13`**, AsteroidCatalog's data contract 1.11.0: two columns added, 4,436 bodies added and 1,130 refit; on the bodies that moved, cost over revenue a median 1e-12 apart |
| [master v1.75.0 / mineral_value v1.21.0 / transportation v1.26.1 / calc v1.46.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1750--mineral_value-v1210--transportation-v1261--calc-v1460) | 2026-11-12 | **spacecost `v0.17.1` and spacevalue `v0.7.0`, and `prices-2026-11-12` built on them**: new delivery chains, prices and one market per in-space demand class; every default number moves, cost over revenue a median 6% to 10% worse |
| [master v1.74.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1740) | 2026-11-12 | **six General_Research citation candidates**: comments say which values are scenarios; comments only, so no stamp and no number moves |
| [master v1.73.0 / calc v1.45.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1730--calc-v1450) | 2026-11-11 | **sixteen General_Research method flags on by default**: the omissions they correct are no longer in a default run, so every default number can move (cost over revenue, median: `raw` 1.016x, `raw+search` 1.003x, `benef` 0.970x, `benef+search` 0.978x); the sixteen set to `False` reproduce calc 1.44.0 bit for bit |
| [master v1.72.0 / calc v1.44.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1720--calc-v1440) | 2026-11-10 | **the FAA per-event fee, opt-in**: `charge_faa_event_fee` adds $0.25/lb capped at $30,000 per licensed launch and reentry (General_Research rc-337); off by default, so no default number moves |
| [master v1.71.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1710) | 2026-11-10 | **thirteen General_Research candidates**: comments cite a comparator beside thirteen unsourced values and say which are scenarios; comments only, so no stamp and no number moves |
| [master v1.70.0 / calc v1.43.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1700--calc-v1430) | 2026-11-10 | the programme ladder's market pooling built once per solve, not once per rung: an estimated 2.7-5.0% of a sample run by count, most at earth_surface; no number moves |
| [master v1.69.0 / calc v1.42.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1690--calc-v1420) | 2026-11-09 | **branch-and-bound over programme rungs**: a rung whose market-capped sale cannot beat its ladder's best is not sold, 13-17% faster on capped samples and unchanged at earth_surface; no number moves, and `verify.py` check 8 holds the ceiling on every capped sale |
| [master v1.68.0 / calc v1.41.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1680--calc-v1410) | 2026-11-05 | **branch-and-bound over combos**: a combo whose best possible result cannot beat the body's best so far is skipped, 2.3-3.1x faster on samples; no number moves, and `verify.py` check 8 holds the bound on every solve and rung |
| [master v1.67.0 / calc v1.40.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1670--calc-v1400) | 2026-11-05 | **two opt-in flags finished**, and every flag of v1.36.0 to v1.39.0 run together; both stay off by default, so no default number moves |
| [master v1.66.0 / calc v1.39.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1660--calc-v1390) | 2026-11-05 | **four more opt-in changes, off by default**: the electric stage is sized on the fuel it flies, it can be flown home, repeat flights leave the rig behind, and a capped market buys the hold that was loaded. No default number moves |
| [master v1.65.0 / calc v1.38.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1650--calc-v1380) | 2026-11-05 | **seven more opt-in changes, off by default**: three widen or close a search, and four hold a mission to a physical limit a default run ignores. No default number moves |
| [master v1.64.0 / calc v1.37.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1640--calc-v1370) | 2026-11-05 | **three more opt-in method changes, off by default**: the market accumulates over the span a programme reports, a programme has to fit the body, and an ISRU mission over its feed budget is solved again at a payload that fits. No default number moves |
| [master v1.63.0 / calc v1.36.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1630--calc-v1360) | 2026-11-05 | **five opt-in method changes, all off by default**: excavation power for raw cargo, solar arrays priced at their rated watts, both rendezvous apsides offered, rig age counted in elapsed time, and a volume-clipped cryogenic hold solved again. No default number moves |
| [master v1.62.0 / calc v1.35.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1620--calc-v1350) | 2026-11-04 | **eight General_Research candidates off the default path**: a fixed N that does not divide evenly buys and credits whole rigs, ships flown together share heritage, salvage stops compounding under the cost of capital, `model_water_liberation` and `model_tank_mass` hold on both sides, N is a true floor, a cached release of the wrong contract is refused, and the pre-filter line reports both stages; no default number moves |
| [master v1.61.0 / calc v1.34.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1610--calc-v1340) | 2026-10-29 | **an opt-in spin limit**: `model_spin_limit` declines a body measured to spin faster than loose regolith can stay on its equator, and reports `spin_lift_period_h`; off by default, so no number moves. With it, `campaign/composition_range.py` re-prices a guessed-class body under each class it could be |
| [master v1.60.0 / calc v1.33.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1600--calc-v1330) | 2026-10-26 | **Stage 4's cargo valuation moves to `spacevalue.cargo`** (spacevalue v0.2.0): the phase walk, the refinery, the market ceilings and the payload knapsack, verbatim, about 1,400 lines; calc imports them back and no number moves |
| [master v1.59.0 / mineral_value v1.17.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1590--mineral_value-v1170) | 2026-10-26 | **Stage 2's pricing moves to `spacevalue`, and both pricing stages stop fetching live**: Stage 2 installs a published price release, Stage 3 prices fuel from a recorded quote snapshot (spacecost v0.14.0), and both pins hold the closes every current number was measured on, so no number moves |
| [master v1.58.0 / transportation v1.23.6](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1580--transportation-v1236) | 2026-10-25 | **spacecost `v0.13.0`, and Stage 3 stops mirroring it**: `TransportConfig` becomes spacecost's config with two defaults overridden, `verify_stage3.py` retires into spacecost's suite and the pin guard; no value moves |
| [master v1.57.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1570) | 2026-10-25 | **`master.py` stops being generated**: `modules/` becomes a package and `master.py` a shim that imports it, so `build_master.py`, its rename table and the commit-both rule go; no module stamp moves and every cell is bit-identical |
| [master v1.56.0 / catalog v1.10.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1560--catalog-v1100) | 2026-10-21 | **Stage 1 repins to `data-2026-10-21b`**, data contract 1.10.0: the S complex's PGM factor 1.0 to 1.55 and the primitive types' carbon 0.25-0.30 to 0.04; `earth_surface`'s sampled S bodies better by a median 18-21%, its default best becomes 2018 RT1, and the in-space destinations move by hundredths of a percent |
| [master v1.55.0 / calc v1.32.0 / transportation v1.23.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1550--calc-v1320--transportation-v1230) | 2026-10-17 | **making ISRU propellant costs energy and a plant**: hydrolox pays 15,200 Wh/kg through the array and a plant with the rig, and the flat $50/kg is retired; the one sampled hydrolox ISRU winner gets worse and the water ISRU rows a fraction of a percent better |
| [master v1.54.0 / calc v1.31.0 / mineral_value v1.16.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1540--calc-v1310--mineral_value-v1160) | 2026-10-15 | **an eighth destination, `gto`**: a refuelling depot in geostationary transfer orbit; no existing number moved, and `gto` has not been run on the full catalog |
| [master v1.53.0 / transportation v1.22.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1530--transportation-v1220) | 2026-10-07 | **krypton becomes a band, $794/kg** where it was an unsourced $300: the 149 of 23,100 sampled bodies that flew it get worse by up to 1.1%, no other body moves, and the sampled `cislunar` winner 2018 DT moves to iodine (4.5983x -> 4.61562x) |
| [master v1.52.0 / calc v1.30.0 / mineral_value v1.15.0 / transportation v1.21.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1520--calc-v1300--mineral_value-v1150--transportation-v1210) | 2026-10-07 | **the lunar descent is Apollo's 2,050 m/s**: the lunar price $43,338 -> $48,226/kg, every sampled lunar body better by a median 9.0%, 2014 YN 2.86091x -> 2.61433x; no other destination moves |
| [master v1.51.0 / calc v1.29.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1510--calc-v1290) | 2026-10-07 | **a stack the repair solved at capacity flies**: the overshoot repair refused its own solutions by 2.9e-11 kg; 8-328 sampled bodies per destination improve by a median 1-18%, none enters or leaves a set, and the `lunar_surface` winner becomes 2014 YN |
| [master v1.50.0 / mineral_value v1.14.0 / transportation v1.20.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1500--mineral_value-v1140--transportation-v1200) | 2026-10-07 | **Falcon Heavy (expendable)'s band reaches NASA's $178M, and the LEO price anchor moves $2,414 -> $2,555/kg**: every sampled in-space body better by 0.45-5.04%, `earth_surface` unmoved at the median; no winner changed body |
| [master v1.49.0 / transportation v1.19.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1490--transportation-v1190) | 2026-10-07 | **spacecost `v0.7.0`: Electron and Pegasus XL become the bands their sources give**: Rocket Lab's reported revenue per launch, and a list price up to NASA's ICON price; neither flies a mission, and every Stage 4 cell is bit-identical |
| [master v1.48.0 / transportation v1.18.1](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1480--transportation-v1181) | 2026-10-07 | **spacecost `v0.6.1`: four citations corrected, no value moved**: the reliability growth exponent cites MIL-HDBK-189C's Table II, Starship's $90M the Voyager prospectus, and the hypergolics quote DLA's FY2025 prices beside a basis that can no longer be checked; Stage 4 reads no notes |
| [master v1.47.0 / calc v1.28.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1470--calc-v1280) | 2026-10-07 | **a pass that overshoots backs the sizing loop off instead of refusing the mission**: evaluable bodies 1.6-2.4x on every destination's catalog stride, a sixth to two fifths of existing bodies better, none worse, no winner moved |
| [master v1.46.0 / mineral_value v1.13.0 / transportation v1.18.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1460--mineral_value-v1130--transportation-v1180) | 2026-10-06 | **sixteen values re-pinned to their sources, two candidates declined**: nickel, iron, iridium, ruthenium, titanium, gallium and ammonia priced from USGS, the World Bank, LBMA and Johnson Matthey; GEO's market recounted; Atlas V 551 in 2026 dollars. `earth_surface` moves 10.3% on the median sampled body; nothing else moves 2% |
| [master v1.45.0 / mineral_value v1.12.3 / transportation v1.17.3](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1450--mineral_value-v1123--transportation-v1173) | 2026-10-06 | **spacecost `v0.5.3` and one Stage 2 note: five citations corrected, no value moved**: Psyche, Didymos and two Mars delta-v rows upstream, tungsten's price note here; Stage 4 reads no notes |
| [master v1.44.0 / transportation v1.17.2](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1440--transportation-v1172) | 2026-10-06 | **spacecost `v0.5.2`: twenty-three citations corrected, no value moved**: the repin carries 0.5.1 and 0.5.2's notes; Stage 4 reads no notes, so the tables on disk stay at 1.17.0 |
| [master v1.43.0 / calc v1.27.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1430--calc-v1270) | 2026-10-06 | **a mission 0.1% over its vehicle is flown lighter, not refused**: v1.42.0's knapsack diagnosis corrected; about two bodies in five were scored on the wrong mission, and no headline moved |
| [master v1.42.0 / mineral_value v1.12.2](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1420--mineral_value-v1122) | 2026-10-05 | **a metal with a local ore is priced as that place's iron**: titanium and chromium at Mars, chromium at the Moon; the measurement found the payload knapsack ignores the flown refinery |
| [master v1.41.0 / mineral_value v1.12.1](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1410--mineral_value-v1121) | 2026-10-05 | **every Stage 2 price held to its rule, at every destination**: schreibersite at the Moon priced with the alloy, a floored row's gross price fixed, and the `lunar_surface` winner moves |
| [master v1.40.0 / catalog v1.8.1 / mineral_value v1.12.0 / calc v1.26.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1400--catalog-v181--mineral_value-v1120--calc-v1260) | 2026-09-29 | **the alloy and the sulfides are the minerals they are**: catalog `data-2026-09-29c` resolves nickel-iron and troilite and names the phosphates and CAI oxides, Stage 2 prices thirteen new minerals, and Stage 4 reads them, selling the intergrown alloys as one metal |
| [master v1.39.0 / calc v1.25.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1390--calc-v1250) | 2026-09-29 | **the refinery is flown**: energy through the array, plant with the rig, prices before Stage 2's refining deduction |
| [master v1.38.0 / catalog v1.7.0 / mineral_value v1.11.0 / calc v1.24.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1380--catalog-v170--mineral_value-v1110--calc-v1240) | 2026-09-29 | **the minerals are extracted, not the four fractions**: catalog `data-2026-09-29` carries every class's mineral phases, Stage 2 prices what they yield, and Stage 4 loads, concentrates and sells each one |
| [master v1.37.0 / transportation v1.17.0 / catalog v1.6.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1370--transportation-v1170--catalog-v160) | 2026-09-28 | **spacecost `v0.5.0` and catalog `data-2026-09-27`**: every fairing volume says what it rests on or is left blank with a reason, and Stage 1 goes to data contract 1.6.0 |
| [master v1.36.0 / catalog v1.4.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1360--catalog-v140) | 2026-09-25 | **Stage 1 repins to `data-2026-09-25`**, data contract 1.4.0, and the redundancies around the Stage 1 and Stage 3 seams go from all three repositories |
| [master v1.35.0 / mineral_value v1.10.0 / transportation v1.16.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1350--mineral_value-v1100--transportation-v1160) | 2026-09-23 | **spacecost v0.4.0**: the launch table re-audited and the delivered-price model changed, so Stages 2 and 3 both re-price |
| [master v1.34.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1340-stage-1-installs-a-published-catalog) | 2026-09-23 | **Stage 1 installs a published catalog** rather than building one: one pinned `data-YYYY-MM-DD` release, sha256-checked, the same bytes on every host |
| [master v1.33.0 / catalog v1.3.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1330--catalog-v130) | 2026-09-23 | **asteroid_catalog v0.2.0**: bodies joined across sources, and every source validated against its service |
| [master v1.32.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1320) | 2026-09-22 | the redundancies the Stage 1 split left, closed from both sides of the seam |
| [master v1.31.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1310) | 2026-09-22 | **Stage 1's builder moves to `asteroid_catalog`**, proved in process on 107,521 values because Stage 1 cannot be re-run |
| [master v1.30.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1300) | 2026-09-21 | **spacecost v0.3.0**: Stage 2's delivery chains move to the package, and the sentence explaining why they were duplicated had expired at the split |
| [transportation v1.15.0 / master v1.29.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#transportation-v1150--master-v1290) | 2026-09-17 | **spacecost v0.2.0**: a sixth reference table, and the guard a stage module run directly never had |
| [calc v1.23.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1230) | 2026-09-17 | **the depletion cap comes off**: `max_mining_fraction` 0.05 -> 1.0, and a constraint that bound on 2% of bodies was sizing the mission on them |
| [calc v1.22.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1220) | 2026-09-14 | **four defaults moved**: the surplus past a ceiling sells at half price, and reliability, the learning curve and the cost of capital come off |
| [calc v1.21.2](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1212) | 2026-09-08 | **one market, two allowances**: the composition residual and the `silicates` phase each drew the full silicates ceiling, on 100% of bodies |
| [calc v1.21.1](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1211) | 2026-09-08 | **the ceilings recalibrated: the levels do not move, and the composition residual gets the ceiling it was already priced against** |
| [calc v1.21.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1210) | 2026-09-07 | **prices are constant and quantity is what binds**: the market term becomes a four-valued `market_model`, and the ceilings go into the payload knapsack |
| [master v1.25.0 - Stage 3 moved to the `spacecost` package](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1250---stage-3-moved-to-the-spacecost-package) | 2026-09-07 | **Stage 3's tables move to the `spacecost` package**, sliced and not re-typed; no number moves |
| [calc v1.20.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1200) | 2026-09-04 | **both insurance premiums are off**: a transfer priced off an underwriter's book, in a model that prices masses |
| [catalog v1.2.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#catalog-v120) | 2026-09-03 | **NEOWISE dedup decided by row order on 27,802 bodies**; the ranking could not see orbit quality; `ma` had no epoch; async TAP |
| [calc v1.19.2](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1192) | 2026-09-03 | **`mars_orbit` waited for the wrong planet** |
| [calc v1.19.1](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1191) | 2026-09-02 | a version check had been comparing every catalog against Module 3 |
| [calc v1.19.0 / mineral_value v1.9.0 / transportation v1.14.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1190--mineral_value-v190--transportation-v1140) | 2026-09-02 | **a seventh destination: a geostationary servicing depot** |
| [calc v1.18.0 / mineral_value v1.8.0 / transportation v1.13.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1180--mineral_value-v180--transportation-v1130) | 2026-09-02 | **a sixth destination: a Mars-orbit depot** |
| [calc v1.17.8](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1178) | 2026-08-27 | the loader now checks the Stage 3 stamp, not just its columns |
| [mineral_value v1.7.1](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#mineral_value-v171) | 2026-08-21 | three PGM ore minerals were falling through a silent default |
| [calc v1.17.7 / transportation v1.12.1](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1177--transportation-v1121) | 2026-08-21 | a cache grew without bound; `.astype(bool)` on a nullable flag |
| [calc v1.17.6](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1176) | 2026-08-21 | composition derived per row instead of per taxonomy |
| [calc v1.17.5](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1175) | 2026-08-20 | one cache entry carries the whole campaigns-per-ship block |
| [calc v1.17.4 / catalog v1.1.1](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1174--catalog-v111) | 2026-08-20 | the catalog load, and 74.3% of the search dying on pass 2 |
| [calc v1.17.3](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1173) | 2026-08-12 | dead code, and a de-duplication note that was not true |
| [calc v1.17.2](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1172) | 2026-08-12 | the cost cascade's N-independent half, hoisted out of the ladder |
| [calc v1.17.1](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1171) | 2026-08-12 | the default flip multiplied every cost-model per-call cost by forty |
| [calc v1.17.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1170) | 2026-08-11 | **two defaults flipped**: beneficiation and the programme search |
| [calc v1.16.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1160) | 2026-08-11 | **a programme took decades and was charged for none of them** |
| [calc v1.15.0 / transportation v1.12.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1150--transportation-v1120) | 2026-08-11 | **the rig wore out on a calendar; programme size became searched** |
| [calc v1.14.2](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1142) | 2026-08-10 | the model's arithmetic was going through numpy, one scalar at a time |
| [calc v1.14.1](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1141) | 2026-08-10 | ~90% of the search was proving missions infeasible the expensive way |
| [calc v1.14.0 / transportation v1.11.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1140--transportation-v1110) | 2026-08-08 | **containment, eclipse power, the RTG objective, saturation vs N** |
| [catalog v1.1.0 / calc v1.13.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#catalog-v110--calc-v1130) | 2026-08-08 | **89,367 asteroids became 1,554,400**: the population, not the model |
| [calc v1.12.0 / transportation v1.10.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1120--transportation-v1100) | 2026-08-08 | **the thruster was never modelled, only the propellant** |
| [calc v1.11.0 / transportation v1.9.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1110--transportation-v190) | 2026-08-08 | **tankage, the RTG row, and 16 flown propellants that were missing** |
| [calc v1.10.1](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1101) | 2026-08-07 | the first performance-only stamp, the process pool |
| [calc v1.10.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1100) | 2026-08-07 | **the EP stage and the return structure flew free; the search optimised the wrong thing** |
| [Earlier releases](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#earlier-releases) | - | v1.9.0 and earlier, summarised |

⚠️  **A release section says what the release DID. It does not list the config
fields and output columns the release added**; that is the schema history, and
it lives in Module changelogs: [below](#module-changelogs) for the current
stamps, and [at the tag](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#module-changelogs) for every stamp before them.

## master v1.113.1

*2027-01-01. No module stamp moves. The results in README are measured again.*

**The default cell at all nine destinations, over the whole catalog, at calc 1.52.0**
([spaceruns' run17](https://github.com/loggger101/spaceruns/blob/main/runs/run17/record.json): `data-2026-12-03c`, `prices-2026-12-02d`,
flown by [master v1.113.0](#master-v11130--mineral_value-v1260--calc-v1520)), paired by body with run16's at calc 1.51.0:

| destination | best case | median body | bodies | more than before | paired median | worse |
|---|---|---|---:|---:|---:|---:|
| `cislunar` | 4.9030x to 2.5736x | 33.3803x to 16.7679x | 1,549,202 | 741,855 | -64.7% | 0 |
| `mars_orbit` | 4.6088x to 2.6492x | 16.9243x to 8.2486x | 1,591,374 | 634,695 | -53.9% | 0 |
| `lunar_surface` | 2.7859x to 4.0351x | 21.5162x to 18.3098x | 1,543,104 | 898,710 | -49.3% | 32.7% |
| `geo` | 6.9701x to 4.1254x | 162.3240x to 60.6880x | 1,592,503 | 765,176 | -70.9% | 0 |
| `gto` | 9.4187x to 4.7055x | 190.6674x to 64.3572x | 1,594,593 | 686,301 | -64.3% | 0 |
| `mars_surface` | 1.6005x to 6.6239x | 3.7533x to 10.5471x | 1,592,233 | 708,742 | +130.1% | 70.9% |
| `leo` | 17.5147x to 8.7186x | 99.8243x to 46.2216x | 1,594,593 | 687,558 | -59.1% | 0 |
| `earth_surface` | 5,887.41x to 4,634.87x | 43,842.31x to 24,454.26x | 1,594,698 | 677,455 | -58.0% | 8 |

- **None turns a profit**, and no body that closed at calc 1.51.0 is lost.
- **The two surfaces look worse because they were wrong.** An ion engine set cargo down on
  the Moon and Mars. With a rocket stage landing it `mars_surface` goes from the best place
  to the sixth.
- **The solar system as one economy** is measured for the first time: two programmes, both to
  `cislunar`, cost 2.5371x what they earn together, and a third makes it worse. Each of
  the first 34 does better than the best flight to `leo`, and together they are at 3.9912x.
- **The samples in master v1.113.0 had the best case to 0.2% at six of the eight.** The full
  runs found a better body at `mars_surface` and `earth_surface`. `cislunar`'s is the 0.2%:
  the same body, 2021 CX5, was 2.5688x in the sample, which was taken before the search was
  made faster. The faster one goes in another order and stops just beside the best there.

**How long these programmes last** was asked, and every row was audited for it.

- **No rig works past 15 years or 5 loads.** A longer programme is a second rig taking over,
  bought and launched in full, for 30 years of launches (`programme_launch_years`). The best
  at `cislunar` lasts 33 years, and the longest anywhere 52. With no rig after the first ones
  the best of 60 leading bodies is 3.11x at `cislunar`, 3.06x at `mars_orbit`, 4.09x at
  `lunar_surface`, 4.56x at `geo`, 5.56x at `gto`, 6.63x at `mars_surface` and 10.56x at `leo`.
- **A ship's 30 years leave out its waiting at the depot** for the next launch, so the oldest
  works for 37. It is a fault, and it stands until the next model release. On 60 leading bodies a
  destination, counting the wait makes `geo`'s best 1.9% worse and `leo`'s 1.8%, and moves no
  other best case.

**It was flown on a tuned build of the engine**: es_core 1.1.0 from the released source with
profile-guided optimisation, the same answers to the bit in about a sixth less time. The run
took 7.8 hours. It gives no run times for `run_times.py`, which keeps run12's: `leo`,
`earth_surface` and `solar_system` shared the computer with other work.

## master v1.113.0 / mineral_value v1.26.0 / calc v1.52.0

*2027-01-01. Two module stamps move, and numbers move at every destination.*

Pins: spacemission [`0.7.0`](https://github.com/loggger101/spacemission/blob/main/CHANGELOG.md)
and its Rust engine, `es_core` [`1.1.0`](https://github.com/loggger101/spacemission/blob/main/rust/es_core/CHANGELOG.md),
spacevalue [`0.12.0`](https://github.com/loggger101/spacevalue/blob/main/CHANGELOG.md) with
`prices-2026-12-02d`, the catalog `data-2026-12-03c`, and spaceview
[`0.2.0`](https://github.com/loggger101/spaceview/blob/main/CHANGELOG.md). Each note has the
measurements; this is what they add up to.

**Two faults in the published results are put right.**

- **Electric engines were too small** wherever the fuel for the way home is made at the
  asteroid: on 39% to 56% of run 16's rows. The stage is now sized on the fuel it burns.
- **Cargo was set down on the Moon and Mars by an ion engine**, whose thrust is a few
  newtons. A rocket stage lands it now, and on Mars 30% of what enters the air is cargo on
  the ground, the share goods from Earth are priced with. `mars_surface` was the best place
  to sell only because of this.

**What a mission may do is new.**

- **Each asteroid gets its own mining rig, burn time and load**, where one of each served all.
- **Fuel depots, and ships that fly again.** Up to eight launches fill a ship in low orbit, a
  ship that stays in orbit is refitted and flies again for 30 years, and its hold can be
  joined from as many pieces as it has launches.
- **The price goes on falling past a market's yearly limit**, kilogram by kilogram, and on the
  Moon and Mars nothing sells for more than a new base would pay to make it.
- **Rockets nobody can book are left out**, and hardware in development may fly: a reactor and
  four engines. `allow_development_hardware = False` takes it out again.
- **Every mineral of an asteroid has a name**, adding up to all of it.

**`solar_system` is a ninth destination.** Every asteroid is tried at the seven places in
space, and then programmes to all of them are picked one at a time, in markets they share. A
hub that asteroids supply grows by up to 5% a year. It writes three more files,
`economy_programmes.csv`, `economy_hubs.csv` and `economy_goods.csv`.

**Measured on samples, against the full run of calc 1.51.0**: 300 of that run's best
asteroids at each place (400 of the surfaces' 1,183, 60 at `earth_surface`).

| destination | best case, run 16 | now |
|---|---|---|
| `cislunar` | 4.9030x | 2.5688x |
| `mars_orbit` | 4.6088x | 2.6492x |
| `lunar_surface` | 2.7859x | 4.0351x |
| `geo` | 6.9701x | 4.1254x |
| `gto` | 9.4187x | 4.7057x |
| `mars_surface` | 1.6005x | 6.6631x |
| `leo` | 17.5147x | 8.7186x |
| `earth_surface` | 5,887x | 4,646x |

- **No mission pays**, and every sample says so.
- **The new best cases lean on scenarios**: what a joined hold weighs, eight launches a
  ship, a refit at 10% of a new ship, 30 years of ship and of programme. spacemission's note
  tables what each is worth. Without depots `cislunar`'s best is 4.15x.
- **Every setting has its old value**, and with all of them there the rows are calc 1.51.0's
  to the bit.

**Here:** `run_pipeline.py --mission-search` and `--no-mission-search` turn the three new
searches on and off together. The `quick` and `standard` presets leave them off, and the
dashboard has a switch for each. The price table is asked which places it has, so
`solar_system`'s is not taken for one place's. The Results page has a tab for the economy,
says what an asteroid is made of, and works a mission's own figures out again.

README's results are still calc 1.51.0's: the full runs come next, in
[master v1.113.1](#master-v11131).

## master v1.112.1

*2026-12-27. No module stamp moves. The results in README are measured again.*

**The default cell at every destination, over the whole catalog, with the finer
searches of [master v1.111.0](#master-v11110--calc-v1510)**
([spaceruns' run16](https://github.com/loggger101/spaceruns/blob/main/runs/run16/record.json): calc 1.51.0, `prices-2026-12-02c`,
flown by master v1.111.0), paired by body with the same cells at calc 1.50.1:

| destination | bodies | best case | median body | better | paired median | mean | worse | by at most |
|---|---:|---|---|---:|---:|---:|---:|---:|
| `mars_surface` | 883,491 | 1.6042x to 1.6005x | 3.8273x to 3.7533x | 79% | -0.25% | -1.68% | 12 | 1.8% |
| `lunar_surface` | 644,394 | 2.7878x to 2.7859x | 21.5283x to 21.5162x | 88% | -0.09% | -0.64% | 7 | 1.2% |
| `mars_orbit` | 956,679 | 4.6088x | 17.0652x to 16.9243x | 76% | -0.20% | -1.00% | 50 | 3.3% |
| `cislunar` | 807,347 | 4.9030x | 33.5707x to 33.3803x | 75% | -0.12% | -0.69% | 3 | 1.0% |
| `geo` | 827,327 | 6.9903x to 6.9701x | 163.5898x to 162.3240x | 84% | -0.14% | -0.78% | 20 | 0.9% |
| `gto` | 908,292 | 9.4187x | 191.9531x to 190.6674x | 81% | -0.12% | -0.66% | 1,137 | 0.7% |
| `leo` | 907,035 | 17.5554x to 17.5147x | 100.1280x to 99.8243x | 82% | -0.07% | -0.58% | 1 | 0.3% |
| `earth_surface` | 917,243 | 5,887.41x | 45,650.67x to 43,842.31x | 50% | none | -1.83% | 0 | |

- **The same 6,851,808 rows close**, none turns a profit, and every destination
  keeps its best body. `mars_surface`'s, `lunar_surface`'s and `geo`'s are
  concentrated differently, and `leo`'s flies 27 missions by 9 ships on iodine where it
  flew 21 by 7 on xenon: 9 is a fleet the old refinement never priced. The means are
  within 0.05 points of the samples', and the best cases are the ones the samples found.
- **1,230 are worse, and the ratio search is why.** Every one flies another
  concentration ratio, and on all but 30 of them the mission it makes is just long enough
  that each ship flies one trip fewer. The search closes in on the ratio whose fleet
  looked best on the sweep, and for these a neighbour was better.
  At `gto` they are all Falcon Heavies on xenon, most of them at S-types, and typically
  0.5% worse; the best of them costs 161 times what it earns.
- **The largest gains are on hopeless bodies.** 3,030 bodies cost less than half what
  they did for what they earn, and outside `mars_surface` the best of those still costs
  thousands of times what it earns.
- **It gives no run times.** A run made for its results records none, so
  `run_times.py` keeps run12's.

## master v1.112.0

*2026-12-26. No module stamp moves and no number moves.*

Pins: spacemission [`0.6.0`](https://github.com/loggger101/spacemission/blob/main/CHANGELOG.md)
and its Rust engine, `es_core` [`1.0.0`](https://github.com/loggger101/spacemission/blob/main/rust/es_core/CHANGELOG.md).

- **The Rust engine has releases of its own**, tagged `engine-X.Y.Z`. Every release of
  spacemission used to build it again, so each repin waited for that and changed four
  lines and three checksums here, though the engines of 0.2.0 to 0.4.1 came from the same
  Rust. `requirements-rust.txt` now moves only when the engine does, and a repin of
  spacemission that leaves the Rust alone is one line.
- **The model goes by the Rust an engine was built from**, a fingerprint compiled into it,
  and no longer by its version number. One built by hand from other Rust is refused, where
  it passed before if its number was right.
- **A result says which engine wrote it**: `rust_engine` in the result's manifest is its
  version and fingerprint, or null for a run in Python. No earlier manifest says.
- `verify_docs.py` check 7 holds the engine's lines to the engine the pinned spacemission
  uses, and no longer to spacemission's own tag.
- **The designs and plans of this release and of v1.110.2 leave `docs/superpowers/`** for
  the tag `notes-v1.111.0`: [the pins](https://github.com/loggger101/economicspace/blob/notes-v1.111.0/docs/superpowers/specs/2026-12-26-pins-in-one-place-design.md)
  and [the engine](https://github.com/loggger101/economicspace/blob/notes-v1.111.0/docs/superpowers/specs/2026-12-26-engine-version-design.md).
  They call spacemission's release 0.5.0, a number the finer searches took first.

**No number moves.** From two empty environments, this version and v1.111.0 each fetched
their own packages and engine and ran 4,000 bodies at `cislunar`, concentrated and
searched: the same result file to the byte. An environment left on 0.5.0's engine takes the
new one by itself the next time Stage 4 loads. The checks on the engine are in spacemission's note.

## master v1.111.0 / calc v1.51.0

*2026-12-26. One module stamp moves, and numbers move at every destination.*

Pins: spacemission [`0.5.0`](https://github.com/loggger101/spacemission/blob/main/CHANGELOG.md),
which says how each search works and what was checked.

- **How hard to concentrate.** The sweep priced seven ratios and a half step, and
  reported the best of them. Four more rounds now close in on it from both sides
  (`concentration_narrowing_rounds`).
- **How many ships.** The refinement priced at most four fleets near the ladder's
  best rung, and on the default ladder never 9 ships. It now prices every size
  between the rungs on either side (`refine_every_fleet_size`).
- **How much to haul is searched as before.** Some bodies would close or do better
  at another load, and nothing here looks for it.

The default cell on 20,000 bodies spread over the catalog, cost over revenue against
calc 1.50.1, paired by body; the same bodies close at every destination, and none turns
a profit:

| destination | bodies | best case in the sample | better | paired median | mean | worse |
|---|---:|---|---:|---:|---:|---:|
| `mars_surface` | 11,142 | 2.0086x to 1.9650x | 79% | -0.24% | -1.72% | 1 |
| `lunar_surface` | 8,169 | unmoved | 89% | -0.10% | -0.66% | 0 |
| `mars_orbit` | 12,030 | unmoved | 77% | -0.21% | -1.01% | 1 |
| `cislunar` | 10,202 | 7.0759x to 7.0260x | 76% | -0.13% | -0.71% | 0 |
| `geo` | 10,445 | 9.7022x to 9.6130x | 84% | -0.14% | -0.79% | 0 |
| `gto` | 11,457 | unmoved | 81% | -0.12% | -0.66% | 18 |
| `leo` | 11,444 | 21.4599x to 21.2782x | 82% | -0.07% | -0.59% | 0 |
| `earth_surface` | 11,572 | unmoved | 50% | none | -1.86% | 0 |

- **Twenty are worse, by 2.6% at most.** A better fleet at one ratio moves the centre
  the rest of the ratio search closes in on, and for these it closes in somewhere
  slightly worse.
- **A run takes about a third longer**: 100,000 bodies took 125 s against 93 at
  `cislunar` and 157 s against 121 at `mars_surface`.
- **Setting the two fields to `0` and `False` gives calc 1.50.1 back to the bit**, on
  the 32,801 rows compared with that release's full runs.
- **Checked here** on the engine file spacemission 0.5.0 published: the 10,202 `cislunar`
  rows this repository writes are the sample's in every column. The checks on the model,
  its bounds and the engine are in spacemission's note.
- README's results are still calc 1.50.1's: the full runs come next, in
  [master v1.112.1](#master-v11121).

## master v1.110.2

*2026-12-26. No module stamp moves and no number moves.*

- **A repin of spacecost, spacevalue or spacemission is one line**, in `requirements.txt`.
  Each tag was typed in five places: there, in `PIP_SPEC` in `modules/_runtime.py`, and in
  README, CLAUDE.md and CITATIONS.md. `PIP_SPEC` is read now, as it was already for
  samebytes and spaceview, and the documents name the file. spacemission's engine files,
  in `requirements-rust.txt`, still move with its tag.
- **A pin that cannot be read stops the run.** With samebytes' line gone, or spaceview's,
  `install()` asked pip for the bare name, which means PyPI. None of the five names is
  registered there (looked up 2026-12-26), so it failed; whoever registered one would have
  been installed. It now says which file wants which line, before pip is asked anything,
  and also when a copy is already installed, since nobody can say it is the right one.
- **A tag that is not a version is refused too**: a branch, no tag, an environment marker,
  or two lines. A comment after the tag is allowed, as pip allows it.
- `verify_docs.py` check 7 fails on a second copy of any of the five, and on a document
  that states a pinned tag. It no longer counts the copies.

`modules/` copied out of the repository without its requirements files no longer installs
its packages: it stops and names the file.

**No number moves.** A 300-body Stage 4 run at `cislunar`, concentrated and searched, gives
the same result file as master v1.110.1 to the byte. In an empty environment
`import master` installs the three at their tags, and moving one line to the release before
reinstalls that package alone, for each of the three.

## master v1.110.1

*2026-12-26. No module stamp moves and no number moves.*

Pins: spacemission [`0.4.1`](https://github.com/loggger101/spacemission/blob/main/CHANGELOG.md).

- **A run at `earth_surface` no longer says its input is stale.** Nothing is repriced on
  Earth, so spacevalue's table for it leaves the in-space columns out, and spacemission's
  list of the columns it reads has had three of them since 0.2.0. Every run there since
  master v1.109.0 was told to rebuild a table that was right.
- **spaceruns would have flown that destination and kept nothing**: it archives no result
  the model called stale. None was lost, since the last full run came before.

**No number moves.** 20,000 bodies at `earth_surface` and at `cislunar` give the same
result files as spacemission 0.4.0 to the byte, and the rows of the full run.

## master v1.110.0

*2026-12-26. No module stamp moves and no number moves.*

Pins: spacemission [`0.4.0`](https://github.com/loggger101/spacemission/blob/main/CHANGELOG.md),
spaceview [`0.1.2`](https://github.com/loggger101/spaceview/blob/main/CHANGELOG.md), new
here. Their changelogs say what each changed and how it was measured.

- **The Results page is spaceview's.** `results_view.py`, `orbital.py` and their tests
  are a package of their own, which the dashboard installs at the tag on its line in
  `requirements-ui.txt`. `python -m spaceview FILE` opens any results file with nothing
  of this pipeline installed.
- **Two tables and two pictures on that page were wrong**, and are right there. One
  mission's costs listed the hardware both whole and in its parts, took off a resale that
  was already off, and left out the tanks, so the lines did not add up to the total;
  their shares read 0.3% for 29%. The orbit diagram drew circles as ovals. No result
  file was ever affected.
- **The eight full runs behind README's numbers can be downloaded** from
  [spaceruns](https://github.com/loggger101/spaceruns/releases/tag/results-run15): each
  destination whole, 365 to 557 MB, and as a small copy, 93 to 140 MB, which is all
  spaceview needs. They were on one machine only.
- **`calc.py` in spacemission is the model and its search.** Reading the tables, checking
  them and writing the result are in files beside it.
- **The dashboard works on a Streamlit after `use_container_width`.** Streamlit is
  removing that argument, 14 places here used it, and nothing limited which Streamlit was
  installed. They all say `width=` now, and `requirements-ui.txt` asks for 1.51, the first
  that takes it everywhere, and for less than 2. An older one that is already running gets
  a sentence saying what to do.
- **CI opens the dashboard**, on an empty folder and on a result (`tests/test_ui.py`); it
  was never run there before.
- **CITATIONS.md named the wrong authors for SsODNet's article**, which has to be cited
  as a condition of use. It is Berthier, Carry, Mahlke and Normand (2023), as
  AsteroidCatalog has it.

**No number moves.** Stage 4 of master v1.109.0 and of this one write the same file to the
byte for the same 4,000 bodies at `cislunar`; spacemission's changelog has the comparison
over all eight destinations. From an empty environment, `run_pipeline.py --preset quick`
has its results in 2 minutes, as before.

**When you update**, the dashboard installs spaceview the first time it opens.

## master v1.109.0

*2026-12-26. No module stamp moves and no number moves.*

Pins: the catalog release [`data-2026-12-03b`](https://github.com/loggger101/AsteroidCatalog/releases/tag/data-2026-12-03b),
spacevalue [`0.11.0`](https://github.com/loggger101/spacevalue/blob/main/CHANGELOG.md),
spacemission [`0.3.0`](https://github.com/loggger101/spacemission/blob/main/CHANGELOG.md).
Their changelogs say what each changed and how it was measured; this is what
changes here.

- **Stage 1 downloads 140 MB where it downloaded 350, and leaves 490 MB on disk
  where it left 2.5 GB.** The release is the same build as `data-2026-12-03`,
  published again with its catalog also in two parts: the 36 columns this
  pipeline reads of every body, and one row for each of the 32 classes with what
  that class is made of, which the whole catalog writes out on every body.
  `CatalogConfig.full_catalog = True` installs the whole one. Installing took
  26 s from GitHub, preview included; a second run, which hashes what is there, 11 s.
- **Stage 2 has spacevalue install the price release.** The download, the checks
  and the cache were here, 150 lines of `modules/mineral_value.py`, for files
  spacevalue publishes. The pin, the contract and the words a refusal is told in
  stay.
- **Stage 4 needs one package.** spacemission imported spacevalue for its cargo
  valuation and refused every release but one, so a price package and the model
  could only be repinned together. The valuation is the model's own now.
- **Stage 4 fetches its Rust engine.** One ready-made file for each of Windows,
  Linux on Intel or AMD, and Linux on ARM, named with its checksum in
  `requirements-rust.txt`, is installed when Stage 4 first loads and after each
  repin. It was a build from source that needed a Rust toolchain. Without a file
  for the system, or without a network, the run is in Python and says so.
- **A first run starts on a computer with nothing but Python and git.** Stage 1 imported
  `requests` before it had installed anything, so without it no stage did:
  the run stopped at `No module named '_release'`. From an empty environment,
  `run_pipeline.py --preset quick` now installs its packages and the engine,
  downloads the catalog and the prices, and has its results in 2 minutes.
- **The dashboard and the launcher ask the model about the model.** Which of its
  settings are paths, their choices, limits and groups are `spacemission.dials`,
  and which files it needs and whether they are fit is `spacemission.ready`;
  `ui_meta.py` goes from 621 lines to 350. Every control of the dashboard has the
  label, choices, limits and default it had. The help of a few is reworded, and the
  three fields added below are new.
- **A run is refused for more, before it starts**: an input that has no rows, or
  that cannot be read, or a composition table of another build than its catalog.
  `--check-inputs` marks those `[BAD]` and says why. It lists every file now
  whichever stages are named: with no `--stages` it listed none, and said
  "All present" of an empty folder.
- **The launcher's banner names the catalog the run reads.** Without Stage 1 it named
  the pinned release, whatever was on disk.
- **`verify_stage1.py` check 8 reads the labels from the release's manifest**, which
  counts them since this release, so it runs in CI and no longer reads the catalog.
- **This is the last of the [smaller pieces](https://github.com/loggger101/economicspace/blob/notes-v1.109.0/docs/superpowers/specs/2026-12-25-smaller-pieces-design.md)** begun with
  [master v1.107.1](#master-v11071). Their design and plan leave
  `docs/superpowers/` for the tag `notes-v1.109.0`.
- **README's settings table keeps the settings that are the pipeline's**; the 42 of
  the model are in [spacemission's](https://github.com/loggger101/spacemission#the-settings-that-move-the-answer).

**No number moves.** The released pipeline (master v1.108.1, spacemission 0.1.2 on
the whole catalog) and this one, each running Stage 4 on the same 4,000 bodies at
`cislunar` with everything at its default, write the same file to the byte, in 64 s
and 38 s. Stages 2 and 3 write the same tables. spacemission's changelog has the
same comparison over all eight destinations.

**When you update.** The catalog on disk goes on working, and gives the same results.
The launcher's banner names it, with the pinned release beside it, until Stage 1 is
run, and Stage 1 asks before it replaces one form of the catalog with the other. An engine
built from source before this is replaced by itself. `spacevalue_cargo_rs`, which
was built beside it, is read by nothing now: `pip uninstall spacevalue_cargo_rs`.

New config fields, all Stage 1's but the last, which is Stage 4's:
`full_catalog`, `composition_filename`, `composition_file`.

## master v1.108.3

*2026-12-25. No module stamp moves. The results in README are measured again.*

**The default cell at every destination, over the whole catalog, on the prices
[master v1.107.0](#master-v11070--mineral_value-v1250--calc-v1501) installed**
([spaceruns' run15](https://github.com/loggger101/spaceruns/blob/main/runs/run15/record.json): calc 1.50.1, `prices-2026-12-02c`,
flown by master v1.107.0), paired by body with the same cells at calc 1.50.0 on
`prices-2026-12-02b`:

| destination | bodies | best case | median body | paired median | the most any body gains | worse |
|---|---:|---|---|---:|---:|---:|
| `mars_surface` | 883,491 | 1.6042x | 3.8273x | -0.00003% | 0.001% | 398 |
| `lunar_surface` | 644,394 | 2.7878x | 21.5283x | none | 0.001% | 7 |
| `mars_orbit` | 956,679 | 4.6088x | 17.0653x to 17.0652x | none | 0.008% | 0 |
| `cislunar` | 807,347 | 4.9030x | 33.5709x to 33.5707x | none | 0.010% | 0 |
| `geo` | 827,327 | 6.9903x | 163.5898x | none | 0.036% | 80 |
| `gto` | 908,292 | 9.4187x | 191.9546x to 191.9531x | none | 0.058% | 469 |
| `leo` | 907,035 | 17.5554x | 100.1310x to 100.1280x | none | 0.028% | 0 |
| `earth_surface` | 917,243 | 5,935.04x to 5,887.41x | 46,017.80x to 45,650.67x | -0.77% | 9.7% | 0 |

- **The same bodies close at every destination**, none turns a profit, and every
  best case is the same body on the same mission. The paired medians and the
  largest gains are the ones master v1.107.0's 20,000-body samples gave.
- **954 of the 6,851,808 are worse, all in space, and the largest two are the
  search and not the prices.** At `gto`, 2063 is 1.1% worse and 2006 EC1 0.46%.
  The fleet sizes a programme is tried at are a coarse ladder refined around its
  best rung, and with these prices it settles on 8 ships and 4 where 10 and 5
  still cost less. Tried at every size (`programme_search_steps = 64`), both
  are better on the new prices than on the old.
- **It gives no run times.** A run made for its results records none, so
  `run_times.py` keeps run12's.

## master v1.108.2

*2026-12-25. No module stamp moves and no number moves.*

- **Stage 4's settings can be in either of two files.** spacemission's next
  release gives them one of their own, `settings.py`, and its CI runs that model
  through this repository's `main` before the release is pinned here.
  `ui_meta.py` named `calc.py`, so all 105 dials lost their help and the
  worksheet, which cites each setting by its line, stopped. It asks for
  `settings.py` first.
- Checked with that model installed as the pin: every dial has its help, and the
  worksheet and the narrative document of 16 missions, two at each destination,
  are the released model's but for the file and line they cite. The 142 lines
  cited say the same in both.

## master v1.108.1

*2026-12-25. No module stamp moves and no number moves.*

- **How long a run takes is `run_times.py`**, not spacemission's `calc.py`. The
  model never read those figures; the banner, `--help`, the launcher and the
  dashboard do, and all four are here. A new measurement is now a change to this
  repository, where before it was a release of the model and a repin. spacemission
  keeps its copy until its next release, and nothing here reads it.
- **The log of the run they came from is in `runtimes/`**, and check 9 of
  `verify_docs.py` holds all 36 figures to it, then README's table and hours to
  the figures. It imports nothing of the pipeline, so it can no longer be
  skipped. Each figure was put two seconds off in both directions: 72 of 72 are
  found.
- **The launcher's hours are worked out.** `menu.py` typed them in two places,
  since it runs before anything is installed; `run_times.py` needs nothing
  installed either.
- Nothing a user reads changed: `--help` is the same text, and the dashboard
  draws the same 504 elements but for the age of the files on disk.

## master v1.108.0

*2026-12-25. No module stamp moves and no number moves.*

- **`run.bat` and `run.sh` open the same menu, `menu.py`.** Each had its own:
  its own list of destinations, options and hours, held together by three
  checks. Both now find a Python and hand over; `run.sh` keeps `setup`. Every
  option was started from both launchers, before and after, with the scripts
  replaced by recorders: the command and the exit code are the same but for the
  three changes below.
- **What changed on purpose.** `inputs`, `platform` and `campaign` work on
  Windows too. A destination that does not exist is refused by the launcher
  itself, and a word that is no option exits 2 on both. And `./run.sh quick`
  typed at a terminal no longer stops to ask before Stages 1 to 3 overwrite:
  README has always said nothing prompts once an argument was given, and
  `run.bat` kept to it. The menu still asks.
- **Ctrl-C still lets a run close itself down.** The menu waits for it. Python's
  own `subprocess.call` would have lost the run's exit code, and off Windows
  killed it a quarter of a second in.
- **The Results page is `results_view.py`**, 40 KB of the dashboard's 112. It is
  given its paths and imports nothing of the pipeline, so it opens an archived
  run by itself, compressed or not. In seven states of the page, from a full
  file to a missing one, every element drawn is the one drawn before but for
  the next line.
- **A body with no name goes by its designation** in "Best target" and in the
  target list. Both read `nan`, and most bodies have no name.

## master v1.107.1

*2026-12-25. No module stamp moves and no number moves.*

The first of the
[smaller pieces](https://github.com/loggger101/economicspace/blob/notes-v1.109.0/docs/superpowers/specs/2026-12-25-smaller-pieces-design.md).

- **`verify_stage2.py` reads the whole table.** Its recomputation compares two
  of the table's 27 columns, so three edits planted in the installed table each
  passed it: a platinum price ten times too high, one changed last digit, and a
  missing row. Stage 2 has written the table's sha256 beside it since it began
  installing releases, and nothing read it again. `check_installed` does, and
  holds the record to the pinned release too. A table with no record is
  reported as not checked, never as passed.
- **The finished designs leave `docs/superpowers/`.** Ten files, 140 KB: the
  designs, plans and
  [decisions](https://github.com/loggger101/economicspace/blob/notes-v1.107.0/docs/superpowers/2026-12-24-repo-split-decisions.md)
  of the split into repositories, whole at the tag `notes-v1.107.0`. The folder
  now holds the work in hand.
- The dashboard's help for "The big levers" quoted the cislunar 2x2 as it was
  measured several releases ago. The figures are gone, and it points at
  README's Results, which has the current ones.

## master v1.107.0 / mineral_value v1.25.0 / calc v1.50.1

*2026-12-25. Two module stamps move, and numbers move, almost all of them at
Earth's surface.*

**Stage 2 installs `prices-2026-12-02c`**, spacevalue `v0.10.1`'s price
release (data contract 1.25.0). It is built from the closes `prices-2026-12-02b`
was, so the five quoted metals do not move and what does is the reference table
([spacevalue's CHANGELOG.md](https://github.com/loggger101/spacevalue/blob/main/CHANGELOG.md),
contracts 1.24.0 and 1.25.0):

- **Six prices**, to USGS Mineral Commodity Summaries 2026: chromium 11.00 to
  13.01 $/kg, titanium 13.00 to 12.00, sulfur 0.10 to 0.18, molybdenum 44 to
  51, germanium 2,500 to 4,100, rhenium 1,500 to 2,600.
- **Six world-production ceilings**: ammonia (now in kilograms of NH3, where it
  had been the nitrogen in it), chromium, titanium, tungsten, gallium and
  rhenium. In space only the three shipped home move (gallium, rhenium,
  tungsten).

**What it does to a run**, the default cell on 20,000 bodies spread over the
catalog, paired by body; the same bodies close at every destination, and none
turns a profit:

| destination | bodies | best case in the sample | paired median | the most any body moves |
|---|---:|---|---:|---:|
| `mars_surface` | 11,142 | unmoved | -0.00003% | -0.001% |
| `lunar_surface` | 8,169 | unmoved | none | -0.001% |
| `mars_orbit` | 12,030 | unmoved | none | -0.008% |
| `cislunar` | 10,202 | unmoved | none | -0.010% |
| `geo` | 10,445 | unmoved | none | -0.035% |
| `gto` | 11,457 | unmoved | none | -0.057% |
| `leo` | 11,444 | unmoved | none | -0.028% |
| `earth_surface` | 11,572 | -0.80% | -0.77% | -9.7% |

- **Why space hardly moves**: a kilogram used there is worth what launching it
  would cost, tens to tens of thousands of dollars, and chromium, titanium and
  sulfur move by $2, $1 and 8 cents. The three with large changes (germanium,
  rhenium, molybdenum) are used nowhere in space and are worth nothing there
  either way: flying them home costs more than they fetch.
- **calc is `1.50.1` and no code moved**, in spacemission `v0.1.2` or in the
  cargo valuation it imports: the stamp says which prices a row was flown on,
  as `1.49.0` and `1.49.13` did.
- **Re-run Stage 2 to install it.** Until then Stage 4 flies the table on disk,
  and its stamp check names it as the older one.

## master v1.106.2

*2026-12-25. No module stamp moves and no number moves.*

**spacemission `v0.1.1`, samebytes `v0.6.0`.** The two upstream halves of master
v1.106.1.

- **spacemission `v0.1.1` asks for pandas below 3.1 itself**, so installing it
  without this repository is safe too. Its Python is `v0.1.0`'s but for two
  comments and the version, compared with the comments left out, and its Rust is the same
  files, so nothing was run again.
- **`platform_check.py`'s own question about decimals is a samebytes probe
  now**, `parse.default`, asked of 1,024 values rather than three.
  `platform_reference.json` is recorded again for it, whole, on one host with
  the lock's packages: every earlier answer is as it was. spacemission's copy is
  the same file.
- **How far the old reader is off**: on those values, a quarter are, mostly by
  one unit in the last place and at worst by 202, which is 3e-14 of a small one.
- **Windows and Linux agree on all of them, x86-64 and arm64 alike; an arm64
  Mac does not**, on the same pandas. A Mac was never one of this project's
  hosts. There the advice is to compare values with a tolerance, where v1.106.1
  would have named a pandas that changes nothing.

## master v1.106.1

*2026-12-25. No module stamp moves and no number moves.*

**pandas is held below 3.1.** `requirements.txt` named no limit, so a new
install had begun to take pandas 3.1, which reads every decimal in a CSV
correctly rounded. The versions before it are off in the last bits of some, and
Stage 4 loads the catalog and the cost tables with that reader, so the same
code on the same tables gave other last digits.

- **Measured** on a 300-body cislunar sample (143 rows, Python path), the same
  tables under three environments:

  | pandas | numpy | against the lock |
  |---|---|---|
  | 2.3.3 | 2.2.6 | identical |
  | 3.0.5, the lock | 2.5.2 | |
  | 3.1.2 | 2.5.5 | 60 columns differ, by at most 4.52e-13 |

  The lock's pandas told to read correctly rounded gives 3.1.2's file byte for
  byte, so the reader is all of it and numpy none.
- **`platform_check.py` had passed that environment**, saying its hashes were
  comparable: its CSV probe reads with the round-trip parser, on which every
  version agrees. It now also reads three decimals from the cost tables the way
  Stage 4 does, and fails when they come out differently. Every stage prints a
  warning once.
- **What pip is asked for is read from `requirements.txt`** when a module
  installs a package it is missing, so the limit is typed once.
- **What is not limited**: `spacemission` installed on its own from its tag
  `v0.1.0`, without this repository's requirements.
- A `.dockerignore` keeps `asteroid_pipeline/`, `campaign/cells/` and a host's
  own `.venv` out of the image. `docker build` in a checkout that has run copied
  them all, and `run.sh` would have chosen the host's interpreter.

## master v1.106.0

*2026-12-24. No module stamp moves and no number moves.*

**The finished release notes and LESSONS.md left this branch**, and are read at
the tag `notes-v1.105.0`. They were two thirds of the bytes tracked here, and
almost nothing in them changed once it was written.

- **What stays here**: the current versions, the table of stamps that moved no
  number, a line for every release, the full notes since master v1.101.0, the
  schema entry of each module's current stamp, the sampling rule and the
  repository's history. This file goes from 1,143 KB to 98 KB.
- **What is read at the tag**: 133 older notes and the summary of the earliest,
  the module changelogs up to those stamps, the campaigns' tables, and all of
  LESSONS.md (355 KB). Nothing was copied or reworded. The tag is on this
  branch's own history, so the text is in every full clone.
- **Three releases get the line they never had** in the Releases table (master
  v1.67.0, v1.37.0 and v1.25.0): only the old contents list named them.
- **Every link was pointed at the tag**, here and in spacemission, spaceruns,
  spacecost and starred-repos. Inside the old notes nothing changed: a link
  from one to another, or to README, opens that file as it was then.
- **Check 19 is new** in `verify_docs.py`: each link into a `notes-` tag names a
  file and a heading that are there. A clone without the tag fails and is told
  the command that fetches it.
- **What it costs**: GitHub's search box reads this branch only, an older note
  can no longer be edited, and a full clone is no smaller, since git keeps the
  history.

## master v1.105.0

*2026-12-24. No module stamp moves and no number moves.*

**Stage 4's model is its own repository,
[spacemission](https://github.com/loggger101/spacemission).** It was two
thirds of the Python tracked here. It reads the three tables Stages 1 to 3
write, by name, and knows nothing else of this pipeline, so a change to it can
be made, checked and released without this repository, and this repository is
the pipeline around it: the pins, the entry points, the dashboard, the prices
and the record.

- **What left**, with its history: the body of `modules/calc.py`, now
  `spacemission/calc.py`; all of `rust/es_core/`; `verify.py`; `MODEL.md`; the
  four scripts of `campaign/` that needed a real catalog, now `checks/`; the
  `rust` workflow; and the parts of CLAUDE.md, CITATIONS.md and README that
  were about the model. Notes older than this one keep the paths they were
  written with; their links open the files there.
- **`modules/calc.py` is a short adapter**: it holds the installed
  package to its pin, tells it which modules wrote the tables, and puts it under
  the name `modules.calc`. That is the same module object, not a copy, so
  `MASTER_CONFIG`, the dashboard and any script that sets a name on
  `modules.calc` reach the model that runs.
- **A model release is now two**: one there, then a repin here. The pin is held
  like the other two (check 7), `requirements-rust.txt` builds the Rust from
  the same tag, and spacemission refuses to start beside a spacevalue other
  than the one it was measured with. **Each machine rebuilds the Rust once
  after this release**: the engine does not use an `es_core` pip built from
  another commit, and says which two it found; until then it runs in Python.
- **`verify_stage2.py` is new**: check 6 of `verify.py`, which recomputes the
  installed price table, and the rule that every mineral phase resolves to a
  market. Both are about what Stage 2 installed, so they stayed.
- **`tests/` is new**, and runs on every push: the adapter, `verify_stage2.py`
  on a table built from recorded quotes, and the checks of `verify_docs.py`
  this change rewrote, each fed a wrong answer.
- **Where `verify_docs.py`'s checks went**: 13 left with `verify.py`; 3, 7 and
  17 were split, each half beside the file it reads; the others read this
  repository's own files as before. **Check 7 also reads a pin count that
  wraps across a line now.** It had not, and CLAUDE.md's count for spacevalue
  was passing on the count beside it for spacecost.
- **A run's manifest names the engine's commit** as well as this repository's.
- **Python 3.12 is the floor**, which spacemission asks for: `sum()` over
  floats is compensated from there on, so an older Python gives other numbers.
- **Tracked here**: 100 files to 47, 4.04 MB to 2.20 MB; Python 29,920 lines to 9,456.

**What proved it**, old checkout against new, on the same inputs:

- **Two whole catalogs at `lunar_surface`**: raw with one mission a body
  (626,430 rows), and beneficiated with the programme search (644,394 rows), each
  the same in every row and column. The second was compared with run 14's
  archive.
- **64 small runs, byte for byte**: eight destinations, four cells, Rust and
  Python. The Rust ones on 300 bodies, and once more on 100 at the released
  commit; the Python ones on 100, three of them on 300.
- **The whole Rust gate** from its new place: 117 steps, each as wanted.
- **The dashboard**: the same 143 settings with the same help, and a run
  started from it writes the file the command line writes.
- **spacesheet's worked pages** for 32 missions: the same content, and each of
  the 294 model lines they cite holds the same text in its new file.
- **One fault was found by the review of this change**, not by these: the
  dashboard stopped on a checkout that had just been updated, because it reads
  Stage 4's settings before anything has installed the package. A test holds it.

## master v1.104.0

*2026-12-24. No module stamp moves and no number moves.*

**Full measured runs start from
[spaceruns](https://github.com/loggger101/spaceruns)**, whose `runs.py` starts,
checks, resumes, compares and records one. The queue here could only run the
2026-09 matrix, and wrote over archives; every run since had been started by
scripts of its own that were never committed.

- **What left**: `run_cell.py`, `run_queue.py`, `_supervisor.py`,
  `memwatch.py`, `quietqueue_pin.py`, `_pause.ps1`, `results.csv` and
  `logs/_queue.log` from `campaign/`, and `requirements-campaign.txt`. The last
  two records are in spaceruns' `history/`. `psutil` leaves the lock file:
  nothing here imports it.
- **`./run.sh campaign`** names spaceruns and exits 1.
- **What stays in `campaign/`**: the four scripts that check this repository
  against a real catalog, now under `verify_docs.py`'s prose and docstring
  checks, run 12's timings, which check 9 reads, and the archives.
- **What proved the new tool**, in full in its CHANGELOG: four cells the same
  bytes as `run_pipeline.py` gives; run 14's comparisons with run 13 come out
  the same from the archives; run 14's whole lunar surface cell comes out IDENTICAL
  (644,394 rows, 153 columns); nine planted faults each stopped a cell and were
  named; and a run whose window was closed, then killed twice, finished with the
  archives of an undisturbed one.
- **Not tried on a DGX Spark.** SPARK_SETUP.md says so.
- **Tracked here**: 109 files to 100, 4.09 MB to 4.02 MB.

## master v1.103.0

*2026-12-24. No module stamp moves and no number moves.*

**The campaigns' records are their own repository,
[spaceruns](https://github.com/loggger101/spaceruns)**: what every full Stage 4
run found, its logs, ledgers and population tables. Nothing here read them but
the scripts that made them.

- **What left**, with its history, now under `history/` there:
  `campaign/FINDINGS.md`, `README.md`, `ANALYSIS.txt`, `memory.csv`, `logs/`,
  `population/`, the 2026-08 campaign's folder, and the four scripts that read
  old archives (`analyse.py`, `population.py`, `extra_checks.py`,
  `rig_bounds.py`). 103 files were copied, each with the same git hash, and then
  only links and those four scripts were changed there. Notes older than this
  one keep the paths they were written with; their links open
  the files there.
- **What stays**, three of those files: `campaign/results.csv`, without which
  the old queue would run 28 finished cells again over their only archives, its
  `_queue.log`, and run 12's progress file, which `verify_docs.py` check 9
  holds `MEASURED_CELL_SECONDS` to. The archives stay in `campaign/cells/`.
- **28 run scripts that were never in git** are in `history/scripts/` there,
  as they ran.
- **Check 18** also resolves the names spaceruns' run tool reads
  (`RUNS_READS`).
- **Tracked here**: 209 files and 5.3 MB to 109 files and 4.1 MB.

## master v1.102.0

*2026-12-24. No module stamp moves and no number moves.*

**The verification worksheet is its own repository,
[spacesheet](https://github.com/loggger101/spacesheet).** It derives one
mission from the equations and holds it to the row a run wrote. Nothing here
imported it, and it was 43% of the Python and 42% of the bytes tracked here.

- **What left**, with its history: `campaign/worked_calculation.py`,
  `campaign/worked_calculation_doc.py`, `campaign/verification_sheet.py`,
  `campaign/published.csv`, the frozen tables under `campaign/stage2/` and
  `campaign/stage3/` (now its `frozen/`), CITATIONS.md's two worksheet
  sections, and `verify_docs.py` checks 14 and 16, whose numbers are not used
  again. Release notes older than this one keep the paths they were written
  with.
- **It reads this checkout** and installs nothing of its own: the folder beside
  it, `ECONOMICSPACE_DIR`, or `--economicspace PATH`. The names it reads from
  `master` and `ui_meta` are on `WORKSHEET_READS` in `verify_docs.py`; check 18
  resolves each one here, and a test there holds the list to what its scripts
  read, both ways.
- **The proof.** Both documents for 171 missions, built before and after the move
  from the same inputs: the best row of each of the 157 Stage 4 outputs on
  disk, and 14 more, so that every choice found among their architectures is on at
  least one page. All 342 pages are the same but for paths, and so is what its checks print. The full account is in
  [spacesheet's changelog](https://github.com/loggger101/spacesheet/blob/main/CHANGELOG.md).
- **Tracked here**: 301 files and 9.3 MB to 209 files and 5.3 MB; Python 55,069
  lines to 31,336.
- **Its first automatic check.** `rust.yml` now runs its `--check` on the best
  mission of the 300-row run that job makes, on both Linux architectures: on
  x86-64, 96 of 96 quantities bit-exact, and with 0.01 years added to
  `ops_cost`'s duration in calc the step fails and names the seven columns it
  moved.
- **Before merging a calc change**, run its `--check` against the branch
  (CLAUDE.md, "The worksheet"). It exits 3 when the only complaint is that the
  row is newer than the newest calc it was checked against.

## master v1.101.0 / calc v1.50.0

**The engine layout is searched, and a mission a hair over its ceiling is not
refused.** Default numbers move. Two faults of the sizing loop, both found by
tracing the bodies that seemed to gain from a heavier xenon tank in
[master v1.100.3](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v11003).

- **The layout was chosen inside the loop** (`search_ep_layout`). Since calc
  1.47.0 an electric mission flies one shared stage home or a unit per leg,
  whichever is lighter. That was decided afresh on every pass, on loads that had
  not settled, so the loop could hold to one stage that never closes while two
  units would fly. A candidate is now solved to the end three ways, the choice
  made each pass, one stage throughout, two units throughout, and the best of
  the three missions flies, the first on a tie. The pass-by-pass solve stays
  because its last passes can settle on a stack neither held one reaches.
  Under ISRU without `size_ep_on_flown_load` the three are one mission, and it
  is solved once.
- **A mission was refused for a hair** (`finish_settle_repairs`). A mission that
  settles over a ceiling is solved again at the payload that meets it, and that
  solve can settle over in turn; after three it was refused, once under a
  millionth over the vehicle's capacity. A fourth repair now aims 1% under the
  ceiling, the loop's own tolerance. It stands in only for a refusal: a repair
  the mission could do without is solved without it, and the ratio search's older
  refinement centres pass over a rung it rescued.
- **That rule was wrong in the first full run of this release, and the population
  showed it.** An optional repair was solved with the fourth one available and
  its answer dropped afterwards if rescued. Inside, a rescued answer could
  already have beaten the ordinary one on score, and both were lost. Every winner
  stood and `verify.py`, the gate and the bounds all passed, but 556 bodies got
  worse, 417 of them at `geo`. Solved without it instead, 12 of those 556 are
  still worse. The figures below are a second full run.
- **2020 WZ1 at `cislunar`**, the furthest mover of that release, was refused at
  most tank weights and cost 61,819x at 0.0383 kg/L; with both layouts priced it
  flies at 429x to 639x and only gets dearer as the tank gets heavier.
- **Both flags off give calc 1.49.17's rows to the bit.**
- **`_payload_bound` prices two units** wherever it priced one stage flown home,
  because both can now fly there.
- **The wheel and calc must match**: calc refuses an es_core without
  `LoopGrid.SEARCHES_LAYOUT` and says to rebuild it.
- **Two older faults of the calculation pages** went with it, and no row moves:
  they read the water bake as calc 1.34.0 did, and stopped the concentration
  search at purity where the search goes on when nothing below it closes.

The default cell (concentrate, programme search on) at every destination over
the whole catalog, paired by body against run13's (calc 1.49.13; no stamp
between the two moved a number):

| destination | best before | best now | median body before | now | bodies before | gained | no longer close | better by over 1% | worse |
|---|---|---|---|---|---|---|---|---|---|
| `mars_surface` | 1.6042x | 1.6042x | 3.7760x | 3.8273x | 865,533 | 17,958 | 0 | 44,512 | 0 |
| `lunar_surface` | 2.7878x | 2.7878x | 20.9825x | 21.5283x | 637,179 | 7,215 | 0 | 5,149 | 0 |
| `mars_orbit` | 4.6088x | 4.6088x | 16.5870x | 17.0653x | 918,582 | 38,097 | 0 | 17,637 | 1 |
| `cislunar` | 4.9030x | 4.9030x | 33.2472x | 33.5709x | 796,503 | 10,844 | 0 | 7,573 | 0 |
| `geo` | 6.9903x | 6.9903x | 157.6972x | 163.5898x | 805,580 | 21,747 | 0 | 48,682 | 4 |
| `gto` | 9.4187x | 9.4187x | 185.6148x | 191.9546x | 866,236 | 42,056 | 0 | 23,153 | 3 |
| `leo` | 17.5554x | 17.5554x | 97.1006x | 100.1310x | 864,679 | 42,356 | 0 | 37,711 | 2 |
| `earth_surface` | 5,935.04x | 5,935.04x | 44,085.41x | 46,017.80x | 872,063 | 45,180 | 0 | 43,862 | 2 |

- **Every winner is the same body on the same mission**, at the same value. No
  body is profitable anywhere.
- **225,453 more missions close and none is lost.** 38,381 of them are among the
  71,870 that [master v1.100.3](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v11003) reported lost to the heavier
  xenon tank, so the search lost those, not the tank. The other 33,489 still do
  not close, 29,911 of them at `lunar_surface`.
- **The median body rises because dear bodies joined the count**, not because
  any got dearer: the paired median is 1.0 at every destination, and the bodies
  gained are far dearer than the rest (a median 1,553x at `cislunar`). The
  bodies both runs evaluated have a `cislunar` median of 33.2458x now.
- **243,851 bodies improve**, 186,130 of them by more than a tenth.
- **12 bodies are worse**, by 0.7% at most. Each keeps its vehicle and
  propellant and lands on another concentration ratio, which is where a
  coarse-then-refine search can settle differently when its candidates change.
- **110,322 winning rows fly the last repair** (`settle_repairs` above 3).

- **Never-worse is a property of each candidate**, not of a coarse-then-refine
  search over them.
- **Not re-run**: the other twenty-four cells are run12's, without the flown
  xenon tank or these two rules.

| check | result |
|---|---|
| `verify_sections.py`, every section, live and fuzzed; `loop_ab`, `frame_ab`, `prefilter_ab`, `bound_ab`, `body_ab`, `dv_ab` | the whole gate, 117 steps: 113 passed and 4 replays of inner frames failed, because the replay never told Rust a frame had been solved without the last repair. The replay fixed, all 31 steps that run it pass, those 4 included. No model or Rust code changed between the two, and a normal run enters Rust only where that repair is allowed |
| `m3a_fuzz` | failed once in that batch of 31 with its output discarded, cause unknown; passed in the whole gate and in three repeats, 20,000 cases identical each time |
| `planted_layout_defect`, `planted_aim_defect`, `planted_optional_defect` | all caught |
| `verify.py check` (Rust mode) against a calc 1.49.17 baseline, both fields False | check 1 `MATCH` on all four cells |
| the same, both fields True | check 1 differs, as it must; every other check passes, prune on and off and serial against parallel included |
| `campaign/bound_destinations.py` | the bounds hold at all eight destinations; at `earth_surface` no capped sale binds, so the rung ceiling is untested there, as before |
| `verification_sheet.py --check` on winners of calc 1.26.0, 1.34.0 and 1.49.13 | every compared column bit-exact |
| the same on this release's eight winners | all pass; 96 of 96 derived quantities bit-exact on each |

- **No wall clock is recorded**: the cells ran at idle priority, at first beside
  other work. Expect a run to cost more than at calc 1.49.17, since an electric
  candidate can now be solved three times; `MEASURED_CELL_SECONDS` still holds
  calc 1.49.10's figures.
- Each cell's record, with the archive's sha256, is
  [`run14_layout_calc-1.50.0.record.json`](https://github.com/loggger101/spaceruns/blob/main/history/logs/run14_layout_calc-1.50.0.record.json).

# Module changelogs

The config fields and output columns each `pipeline_version` added, one section
per module: what says whether an archived CSV can answer the question you are
asking of it. A release's own section above says what it did and why.

**Only the current stamp's entry is here.** Every stamp before it, with the
releases that predate the notes and which modules moved together, is in
[the module changelogs at the tag](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#module-changelogs).

**Add a release note to [Releases](#releases) and its schema line here. Do not
start a third copy in the module.**

## Stage 1 changelog: `modules/catalog.py`

**`1.13.0` still, `data-2026-12-03c` (master v1.113.0).** Full write-up: [master v1.113.0 / mineral_value v1.26.0 / calc v1.52.0](#master-v11130--mineral_value-v1260--calc-v1520). The same bodies and the same numbers, and one file of the release is new: `catalog_composition.csv` gains `comp_makeup`, a mass fraction for each mineral of the class, adding up to 1. No config field but the pin.

**`1.13.0` still, `data-2026-12-03b` (master v1.109.0).** Full write-up: [master v1.109.0](#master-v11090). The same build as `data-2026-12-03`, installed as two files unless `full_catalog` is set: `asteroid_catalog.csv` with 36 of its 135 columns, `comp_class` among them, and `catalog_composition.csv` with one row a class and the twelve composition columns. A program that needs a column neither has (the `source_*` flags, the `gaia_*` values, the measurement uncertainties) wants `full_catalog`. New config fields: `full_catalog`, `composition_filename`.

**`1.13.0` installed, `data-2026-12-03` (master v1.89.0).** Crosses AsteroidCatalog's contracts 1.12.0 (0.14.0: AKARI AcuA, a fifth source) and 1.13.0 (0.15.0: Gaia DR4, a sixth, under CC BY-NC 3.0 IGO). Schema: 104 to 135 columns; 1.12.0 adds `akari_n_detections` and `source_akari`, and 1.13.0 the `gaia_*` spin, pole, axis-ratio, proper-element, family, binary-candidate and class columns, `spectral_type_gaia_agrees` and `source_gaia`; none removed. **Two provenance labels are new**: `spectral_type_source = "gaia_placeholder"` (a four-class reading of a Gaia spectrum, filling a class only where no source gave one, inside 4.6 AU) and `diameter_source = "derived_h_gaia_class_albedo"`; `verify_stage1.py`, the worksheet and the dashboard's provenance panel know both. Stage 4 reads none of the new columns; it reads the classes, diameters and periods they changed. Full write-up: [master v1.89.0 / catalog v1.13.0 / mineral_value v1.23.0 / transportation v1.31.1 / calc v1.49.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1890--catalog-v1130--mineral_value-v1230--transportation-v1311--calc-v1490).

Every stamp before this one: [at the tag](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#stage-1-changelog-modulescatalogpy). How the catalog was built here
until master v1.34.0: [Stage 1 when it built the catalog](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#stage-1-when-it-built-the-catalog).

## Stage 2 changelog: `modules/mineral_value.py`

**`1.26.0`  Stage 2 installs `prices-2026-12-02d`.** Full write-up: [master v1.113.0 / mineral_value v1.26.0 / calc v1.52.0](#master-v11130--mineral_value-v1260--calc-v1520). spacevalue 0.12.0 on spacecost v0.24.0, from the same closes. 59 rows become 88, and no price of a row that was there moves but on the Moon and Mars, all down. Columns added: `sold_as`, `elements_json`, `rock_products_json`, `rock_plant_kwh_per_kg`, `rock_plant_kg_per_yr_per_kg`, `local_supply_usd_per_kg`. `delivery_destination` also takes `solar_system`, whose table is the seven places in space one after another. This module's config moves `price_release` and `pipeline_version` only.

**`1.25.0`  Stage 2 installs `prices-2026-12-02c`.** Full write-up: [master v1.107.0 / mineral_value v1.25.0 / calc v1.50.1](#master-v11070--mineral_value-v1250--calc-v1501). spacevalue 0.10.1 on spacecost v0.24.0, from the same closes. Crosses contracts 1.23.1 (notes and source labels), 1.24.0 and 1.25.0. No column added or removed. This module's config moves `price_release` and `pipeline_version` only.

**`1.23.0`  Stage 2 installs `prices-2026-12-02b`.** Full write-up: [master v1.89.0 / catalog v1.13.0 / mineral_value v1.23.0 / transportation v1.31.1 / calc v1.49.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#master-v1890--catalog-v1130--mineral_value-v1230--transportation-v1311--calc-v1490). spacevalue 0.9.0 on spacecost v0.23.0, from the `metals-2026-12-02` closes: the five quoted metals re-priced, every Mars surface price used in space about a quarter lower (the landing chain), every other in-space price lower by parts per million (the tug's LOX). No column added or removed. This module's config moves `price_release` and `pipeline_version` only.

Every stamp before this one: [at the tag](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#stage-2-changelog-modulesmineral_valuepy).

**Where a new entry goes now.** A price changes in spacevalue, so it is a
spacevalue release and a `prices-*` release, recorded in that repo's
`CHANGELOG.md` under "Data contracts". This repo follows by moving
`price_release` (and, for a new contract, `pipeline_version` and the package
pin), and that move is a `master` release recorded above.

## Stage 3 changelog: `modules/transportation.py`

🚨  **THIS RECORD MOVED WITH THE TABLES IT DESCRIBES, AND
[`spacecost`](https://github.com/loggger101/spacecost) IS THE ONLY COPY.** It
was 251 lines here and a verbatim second copy there, which is the documentation
form of the defect this project catalogues first and oftenest: *two copies of
one measurement is a bug, and you must name one authority or you have two.*
Deleted on 2026-09-07 by the same reasoning that deleted the 2,063 lines of
module-comment changelog on 2026-09-02.

**Read it at
[spacecost/CHANGELOG.md](https://github.com/loggger101/spacecost/blob/main/CHANGELOG.md#data-contract-history)**,
under "Data contract history". All 21 stamps, `1.2.0` through `1.14.0`,
unaltered.

⚠️  **NOTHING WAS DROPPED, AND THAT WAS CHECKED RATHER THAN ASSUMED**, with
`verify_docs.py --before`, which is the tool this project built for exactly
this move: it pulls every distinctive numeric token out of the old text and
asserts each still appears in the new. It exists because a line-level diff
reported 302 differences on the first such split and could not tell a dropped
measurement from a reflowed paragraph.

⚠️  **What you probably came here for is the SCHEMA half**, and it is the half
with no other home: which release added which output column is what tells you
whether an archived CSV can answer the question you are asking of it. That is
in spacecost's copy too, per stamp. A catalog on disk stamped
`transportation 1.9.0` was written by the tables that package now versions as
data contract `1.9.0`; the numbering is continuous across the move, because the
stamp identifies the DATA and the data did not change.

**Where a new entry goes now.** A table row changes in spacecost, so it is a
spacecost release, recorded in that repo's `CHANGELOG.md`. This repo follows by
moving the tag on its line in `requirements.txt`, and that move is a `master` release
recorded above.

## Stage 4 changelog: `modules/calc.py`

Up to calc `1.50.0`. What a later stamp adds is in spacemission's
[`CHANGELOG.md`](https://github.com/loggger101/spacemission/blob/main/CHANGELOG.md),
which is written with the model.

**`1.50.0`  The engine layout is searched, and a last repair aims under its ceiling.** Full write-up: [master v1.101.0 / calc v1.50.0](#master-v11010--calc-v1500).
- **Default numbers move.** `search_ep_layout=False` and `finish_settle_repairs=False` give calc 1.49.17's rows to the bit.
- Two new config fields, those two, both True. `settle_repairs` can now read 4: the row was rescued by the last repair and flies up to 1% under its ceiling.
- `_evaluate_combo_at_ratio` and `_ep_units_kg` take the layout (`_ep_layout`, `layout`), and `_link` carries it; `_may_finish` says whether a solve may use the last repair; new functions `_exact` and `_max_settle_repairs`.
- **No new output column.** Pairs with an `es_core` built at this commit: an older one is refused.

Every stamp before this one: [at the tag](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#stage-4-changelog-modulescalcpy).

# Measurement history

What the numbers used to be, and the rule this project keeps relearning about
predicting them. The current answers are in the README:
[Results](README.md#older-full-matrices) for the model,
[What a first run costs](README.md#what-a-first-run-costs) for the wall clock.
The superseded tables are at the tag:

- [The 2026-09 campaign: population detail](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#the-2026-09-campaign-population-detail)
- [Cost/revenue matrices](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#costrevenue-matrices)
- [What the v1.17.x line was worth](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#what-the-v117x-line-was-worth)
- [Runtime history](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#runtime-history)
- [The programme-scale curves](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#the-programme-scale-curves)

## The sampling rule

Five of the misses recorded in the older notes are the same mistake, so it
gets stated once. `CLAUDE.md` carries the canonical version; the history at the
tag is the evidence for it.

> **A stride sample predicts a full-catalog measurement here to no better than
> a factor of ~5.** It is *not* "samples overestimate"; the misses run both
> ways. Budget from a measured full run of the same cell, or do not budget.

It covers three quantities, and it grew to cover each of them the hard way:

| quantity | added by | the miss |
|---|---|---|
| **wall clock** | catalog v1.1.0 | a 20,000-row sample predicted 2.2 h for a run that took 42 min: **3.1× high** |
| | calc v1.14.0 | ~2.2 h predicted for a cell that took 10.6 h: **4.8× low** |
| **a ratio between two settings** | calc v1.15.0 | the programme search costed at 1.04-1.13×, measured **1.51×** |
| | calc v1.16.0 | costed at 1.10×, measured **2.98×** |
| **memory** | calc v1.17.7 | a cache showing 18,000 entries at 400 rows projects to **~70 million** on a full one |

⚠️  **The two mechanisms pull in opposite directions**, which is why the misses
have no reliable sign: fixed costs (worker startup, the catalog load) dominate a
small run and make it look slow per row, while a stride sample
*under*-represents the expensive tail of the concentration sweep and makes a
beneficiated cell look cheap.

✅  **One kind of projection HAS held, and it is different in kind.**
Extrapolating a *measured full-catalog speed-up on one cell* to another setting
of that same cell put calc v1.15.0's beneficiated cell inside its projected
3.4-4.6× band, and v1.16.0's calendar charge landed at +8.85% against a sample's
+8.78%. What has failed five times is extrapolating **from a stride sample to
the full catalog**. On this pipeline a sample predicts a *model ratio* far
better than it predicts a *resource*.

# Repository history

Earlier version-suffixed copies of every module (`Master(1.4.0).py`,
`CalcPipeline(1.3.0).py`, the original Colab notebook, and the rest) were
removed once the code moved into git, version history lives in commits now.
They remain retrievable from the import commit `84ae606`:

```bash
git show --name-only 84ae606                              # what was imported
git show '84ae606:CalcPipeline(1.3.0).py' > restored.py   # restore one
```

`Profitability Pipeline(1.0.2).ipynb` is worth knowing about specifically: it
is the original Colab notebook, and it is not a duplicate of any `.py` here.
It is the only surviving copy of Module 1 v1.0.3, Module 2 v1.1.0, Module 3
v1.2.0 and Module 4 v1.3.2, which were overwritten in place before any of
this was under version control.

```bash
git show '84ae606:Profitability Pipeline(1.0.2).ipynb' > notebook.ipynb
```

## The parallel-repo divergence

This project was briefly developed in two places at once, and both copies
shipped different code under the *same* `pipeline_version`: `1.0.6`, `1.1.4`
and `1.3.6` each meant two different things depending on which copy you read.
That is precisely the failure `pipeline_version` exists to prevent, since it
is stamped into every output CSV.

The two were reconciled in `5ecafa1`, and the merged modules were renumbered
(catalog `1.0.7`, mineral_value `1.1.5`, calc `1.3.7`, master `1.4.4`) because
they match neither parent. Any CSV produced before that merge carries an
ambiguous version stamp; treat `1.0.6` / `1.1.4` / `1.3.6` output as
undated and re-run rather than trusting the number.
