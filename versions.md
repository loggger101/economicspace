# Version history

Every release of this pipeline, newest first, plus the measurement tables that
each release superseded. It was split out of `README.md` in 2026-08 because the
version record had grown to roughly half that file and was burying the parts
you need to actually run the thing.

- **`README.md`**: what the pipeline is, how to run it, and the **current**
  numbers; **`MODEL.md`**: what the model does.
- **this file**: what changed and when, what the numbers used to be, and the
  per-module changelogs.
- **`CLAUDE.md`**: the rules for editing safely; **`LESSONS.md`**: how each
  was learned, frozen on 2026-10-17.

Where they overlap, `README.md` is the current answer and this file is the
history of how it got there.

## Contents

Newest first. Every table names the release and the catalog it belongs to;
one that does not say is not to be used.

- [Current versions](#current-versions)
- [How the version numbers work](#how-the-version-numbers-work)
- [What "no number" claims rest on](#what-no-number-claims-rest-on)
- [Releases](#releases)
- [master v1.96.0 / calc v1.49.3](#master-v1960--calc-v1493)
- [master v1.95.0](#master-v1950)
- [master v1.94.0](#master-v1940)
- [master v1.93.0](#master-v1930)
- [master v1.92.0](#master-v1920)
- [master v1.91.0 / calc v1.49.2](#master-v1910--calc-v1492)
- [master v1.90.0 / calc v1.49.1](#master-v1900--calc-v1491)
- [master v1.89.0 / catalog v1.13.0 / mineral_value v1.23.0 / transportation v1.31.1 / calc v1.49.0](#master-v1890--catalog-v1130--mineral_value-v1230--transportation-v1311--calc-v1490)
- [master v1.88.0](#master-v1880)
- [master v1.87.1](#master-v1871)
- [master v1.87.0](#master-v1870)
- [master v1.86.1](#master-v1861)
- [master v1.86.0 / mineral_value v1.22.1 / transportation v1.28.0 / calc v1.48.0](#master-v1860--mineral_value-v1221--transportation-v1280--calc-v1480)
- [master v1.85.0 / calc v1.47.0](#master-v1850--calc-v1470)
- [master v1.84.2](#master-v1842)
- [master v1.84.1](#master-v1841)
- [master v1.84.0](#master-v1840)
- [master v1.83.0](#master-v1830)
- [master v1.82.0](#master-v1820)
- [master v1.81.0](#master-v1810)
- [master v1.80.0](#master-v1800)
- [master v1.79.0](#master-v1790)
- [master v1.78.0](#master-v1780)
- [master v1.77.0](#master-v1770)
- [master v1.76.0 / catalog v1.11.0](#master-v1760--catalog-v1110)
- [master v1.75.0 / mineral_value v1.21.0 / transportation v1.26.1 / calc v1.46.0](#master-v1750--mineral_value-v1210--transportation-v1261--calc-v1460)
- [master v1.74.0](#master-v1740)
- [master v1.73.0 / calc v1.45.0](#master-v1730--calc-v1450)
- [master v1.72.0 / calc v1.44.0](#master-v1720--calc-v1440)
- [master v1.70.0 / calc v1.43.0](#master-v1700--calc-v1430)
- [master v1.69.0 / calc v1.42.0](#master-v1690--calc-v1420)
- [master v1.68.0 / calc v1.41.0](#master-v1680--calc-v1410)
- [master v1.67.0 / calc v1.40.0](#master-v1670--calc-v1400)
- [master v1.66.0 / calc v1.39.0](#master-v1660--calc-v1390)
- [master v1.65.0 / calc v1.38.0](#master-v1650--calc-v1380)
- [master v1.64.0 / calc v1.37.0](#master-v1640--calc-v1370)
- [master v1.63.0 / calc v1.36.0](#master-v1630--calc-v1360)
- [master v1.62.0 / calc v1.35.0](#master-v1620--calc-v1350)
- [master v1.61.0 / calc v1.34.0](#master-v1610--calc-v1340)
- [master v1.60.0 / calc v1.33.0](#master-v1600--calc-v1330)
- [master v1.59.0 / mineral_value v1.17.0](#master-v1590--mineral_value-v1170)
- [master v1.58.0 / transportation v1.23.6](#master-v1580--transportation-v1236)
- [master v1.57.0](#master-v1570)
- [master v1.56.0 / catalog v1.10.0](#master-v1560--catalog-v1100)
- [master v1.55.0 / calc v1.32.0 / transportation v1.23.0](#master-v1550--calc-v1320--transportation-v1230)
- [master v1.54.0 / calc v1.31.0 / mineral_value v1.16.0](#master-v1540--calc-v1310--mineral_value-v1160)
- [master v1.53.0 / transportation v1.22.0](#master-v1530--transportation-v1220)
- [master v1.52.0 / calc v1.30.0 / mineral_value v1.15.0 / transportation v1.21.0](#master-v1520--calc-v1300--mineral_value-v1150--transportation-v1210)
- [master v1.51.0 / calc v1.29.0](#master-v1510--calc-v1290)
- [master v1.50.0 / mineral_value v1.14.0 / transportation v1.20.0](#master-v1500--mineral_value-v1140--transportation-v1200)
- [master v1.49.0 / transportation v1.19.0](#master-v1490--transportation-v1190)
- [master v1.48.0 / transportation v1.18.1](#master-v1480--transportation-v1181)
- [master v1.47.0 / calc v1.28.0](#master-v1470--calc-v1280)
- [master v1.46.0 / mineral_value v1.13.0 / transportation v1.18.0](#master-v1460--mineral_value-v1130--transportation-v1180)
- [master v1.45.0 / mineral_value v1.12.3 / transportation v1.17.3](#master-v1450--mineral_value-v1123--transportation-v1173)
- [master v1.44.0 / transportation v1.17.2](#master-v1440--transportation-v1172)
- [master v1.43.0 / calc v1.27.0](#master-v1430--calc-v1270)
- [master v1.42.0 / mineral_value v1.12.2](#master-v1420--mineral_value-v1122)
- [master v1.41.0 / mineral_value v1.12.1](#master-v1410--mineral_value-v1121)
- [master v1.40.0 / catalog v1.8.1 / mineral_value v1.12.0 / calc v1.26.0](#master-v1400--catalog-v181--mineral_value-v1120--calc-v1260)
- [master v1.39.0 / calc v1.25.0](#master-v1390--calc-v1250)
- [master v1.38.0 / catalog v1.7.0 / mineral_value v1.11.0 / calc v1.24.0](#master-v1380--catalog-v170--mineral_value-v1110--calc-v1240)
- [master v1.37.0 / transportation v1.17.0 / catalog v1.6.0](#master-v1370--transportation-v1170--catalog-v160)
- [master v1.36.0 / catalog v1.4.0](#master-v1360--catalog-v140)
- [master v1.35.0 / mineral_value v1.10.0 / transportation v1.16.0](#master-v1350--mineral_value-v1100--transportation-v1160)
- [master v1.34.0: Stage 1 installs a published catalog](#master-v1340-stage-1-installs-a-published-catalog)
- [master v1.33.0 / catalog v1.3.0](#master-v1330--catalog-v130)
- [master v1.32.0](#master-v1320)
- [master v1.31.0](#master-v1310)
- [master v1.30.0](#master-v1300)
- [transportation v1.15.0 / master v1.29.0](#transportation-v1150--master-v1290)
- [calc v1.23.0](#calc-v1230)
- [calc v1.22.0](#calc-v1220)
- [calc v1.21.2](#calc-v1212)
- [calc v1.21.1](#calc-v1211)
- [calc v1.21.0](#calc-v1210)
- [master v1.25.0 - Stage 3 moved to the `spacecost` package](#master-v1250---stage-3-moved-to-the-spacecost-package)
- [calc v1.20.0](#calc-v1200)
- [catalog v1.2.0](#catalog-v120)
- [calc v1.19.2](#calc-v1192)
- [calc v1.19.1](#calc-v1191)
- [calc v1.19.0 / mineral_value v1.9.0 / transportation v1.14.0](#calc-v1190--mineral_value-v190--transportation-v1140)
- [calc v1.18.0 / mineral_value v1.8.0 / transportation v1.13.0](#calc-v1180--mineral_value-v180--transportation-v1130)
- [calc v1.17.8](#calc-v1178)
- [mineral_value v1.7.1](#mineral_value-v171)
- [calc v1.17.7 / transportation v1.12.1](#calc-v1177--transportation-v1121)
- [calc v1.17.6](#calc-v1176)
- [calc v1.17.5](#calc-v1175)
- [calc v1.17.4 / catalog v1.1.1](#calc-v1174--catalog-v111)
- [calc v1.17.3](#calc-v1173)
- [calc v1.17.2](#calc-v1172)
- [calc v1.17.1](#calc-v1171)
- [calc v1.17.0](#calc-v1170)
- [calc v1.16.0](#calc-v1160)
- [calc v1.15.0 / transportation v1.12.0](#calc-v1150--transportation-v1120)
- [calc v1.14.2](#calc-v1142)
- [calc v1.14.1](#calc-v1141)
- [calc v1.14.0 / transportation v1.11.0](#calc-v1140--transportation-v1110)
- [catalog v1.1.0 / calc v1.13.0](#catalog-v110--calc-v1130)
- [calc v1.12.0 / transportation v1.10.0](#calc-v1120--transportation-v1100)
- [calc v1.11.0 / transportation v1.9.0](#calc-v1110--transportation-v190)
- [calc v1.10.1](#calc-v1101)
- [calc v1.10.0](#calc-v1100)
- [Earlier releases](#earlier-releases)
- [Stage 1 when it built the catalog](#stage-1-when-it-built-the-catalog)
- [Stage 1 changelog: `modules/catalog.py`](#stage-1-changelog-modulescatalogpy)
- [Stage 2 changelog: `modules/mineral_value.py`](#stage-2-changelog-modulesmineral_valuepy)
- [Stage 3 changelog: `modules/transportation.py`](#stage-3-changelog-modulestransportationpy)
- [Stage 4 changelog: `modules/calc.py`](#stage-4-changelog-modulescalcpy)
- [Cost/revenue matrices](#costrevenue-matrices)
- [The 28-cell campaign, 2026-09](#the-28-cell-campaign-2026-09)
- [The population re-derivation, 2026-09-14](#the-population-re-derivation-2026-09-14)
- [The destination runtime table, 2026-09-15](#the-destination-runtime-table-2026-09-15)
- [The docs harness stopped passing on files it never read, 2026-09-15](#the-docs-harness-stopped-passing-on-files-it-never-read-2026-09-15)
- [The stale working tree became checkable, 2026-09-15](#the-stale-working-tree-became-checkable-2026-09-15)
- [What the v1.17.x line was worth](#what-the-v117x-line-was-worth)
- [The sampling rule](#the-sampling-rule)
- [Runtime history](#runtime-history)
- [The programme-scale curves](#the-programme-scale-curves)
- [The parallel-repo divergence](#the-parallel-repo-divergence)

## Current versions

| Stage | Module | Version | Last changed |
|---|---|---|---|
| 1 | `modules/catalog.py` | **1.13.0** | v1.13.0, `data-2026-12-03`: AKARI AcuA and Gaia DR4 as fifth and sixth sources, 23,904 bodies typed from a Gaia spectrum, two provenance labels and 31 columns added; see [master v1.89.0 / catalog v1.13.0 / mineral_value v1.23.0 / transportation v1.31.1 / calc v1.49.0](#master-v1890--catalog-v1130--mineral_value-v1230--transportation-v1311--calc-v1490). v1.11.0, `data-2026-11-13`: an identity read by its grammar, a sigma kept with the value it came from, an orbit taken whole from one source, NEOWISE fits pooled once, the diameter floor applied last; two columns added (`orbit_provider`, `element_epoch_timescale`); see [master v1.76.0](#master-v1760--catalog-v1110). v1.10.0, `data-2026-10-21b`: the S complex, Q, K and L carry PGM factors computed from CI bulk over their metal fraction (1.9.0), D, Z, T and P Tagish Lake's carbon (1.10.0), and Eros, Vesta and Bennu their spacecraft shape volumes; no column added. The stamp is [`asteroid_catalog`](https://github.com/loggger101/AsteroidCatalog)'s data contract; since master v1.34.0 Stage 1 installs a published release of that catalog and checks the contract rather than stamping it |
| 2 | `modules/mineral_value.py` | **1.23.0** | v1.23.0, Stage 2 installs `prices-2026-12-02b`, built by spacevalue 0.9.0 on spacecost v0.23.0 from the `metals-2026-12-02` closes: Mars surface prices a quarter lower, the precious metals re-quoted; see [master v1.89.0 / catalog v1.13.0 / mineral_value v1.23.0 / transportation v1.31.1 / calc v1.49.0](#master-v1890--catalog-v1130--mineral_value-v1230--transportation-v1311--calc-v1490). v1.22.1, Stage 2 installs `prices-2026-11-20`, built by spacevalue 0.8.7 on spacecost v0.19.0 from the same closes, with the same prices as `prices-2026-11-12`; see [master v1.86.0](#master-v1860--mineral_value-v1221--transportation-v1280--calc-v1480). v1.21.0, Stage 2 installs `prices-2026-11-12`, built by spacevalue 0.7.0 on spacecost v0.17.1 from the same closes as `prices-2026-10-07`: reference prices re-reviewed, world production revised, one market per in-space demand class (new column `market_id`), and the delivery chains' LOX and recovery; see [master v1.75.0](#master-v1750--mineral_value-v1210--transportation-v1261--calc-v1460). v1.17.0, the pricing moved to [`spacevalue`](https://github.com/loggger101/spacevalue). The stamp is spacevalue's data contract, checked rather than stamped since master v1.59.0 |
| 3 | `modules/transportation.py` | **1.31.1** | v1.31.1, spacecost v0.23.0: the Mars landing chain, LOX, iodine, the NTO blends, HTP, electrospray, FEEP and two launch prices; see [master v1.89.0 / catalog v1.13.0 / mineral_value v1.23.0 / transportation v1.31.1 / calc v1.49.0](#master-v1890--catalog-v1130--mineral_value-v1230--transportation-v1311--calc-v1490). v1.28.0, spacecost v0.19.0: bottled-gas densities from the reference equations of state, excavation 5.7 Wh/kg plus a handling row; see [master v1.86.0](#master-v1860--mineral_value-v1221--transportation-v1280--calc-v1480). v1.26.1, spacecost v0.17.1: costs in 2026 dollars, LOX at DLA's price, recovery once per batch, a Henry Hub quote read as gross heat, revised propulsion, launch-vehicle, DSN and body rows; see [master v1.75.0](#master-v1750--mineral_value-v1210--transportation-v1261--calc-v1460). v1.23.6, the config became spacecost's `SpacecostConfig` with two defaults overridden. The stamp follows [`spacecost`](https://github.com/loggger101/spacecost)'s data contract, which owns it since master v1.25.0 |
| 4 | `modules/calc.py` | **1.49.3** | v1.49.3, the Rust ladder computes the programme helpers itself, and no number moves; see [master v1.96.0 / calc v1.49.3](#master-v1960--calc-v1493). v1.49.2, the Rust ladder sells a capped rung itself, and no number moves; see [master v1.91.0 / calc v1.49.2](#master-v1910--calc-v1492). v1.49.1, the search ranks candidates by key and evaluates the winner in full once, and no number moves; see [master v1.90.0 / calc v1.49.1](#master-v1900--calc-v1491). v1.49.0, no code here moves: the catalog, prices and tables under it do, so default numbers move; see [master v1.89.0 / catalog v1.13.0 / mineral_value v1.23.0 / transportation v1.31.1 / calc v1.49.0](#master-v1890--catalog-v1130--mineral_value-v1230--transportation-v1311--calc-v1490). v1.48.0, no code here moves: Stage 3's spacecost v0.19.0 tables lower dig energy and move the gas densities, so default numbers move; see [master v1.86.0](#master-v1860--mineral_value-v1221--transportation-v1280--calc-v1480). v1.47.0, the heat shield scales with Earth entry speed and no electric stage that burns on the way home is left behind, so default numbers move; see [master v1.85.0](#master-v1850--calc-v1470). v1.46.0, no code here moves: Stage 4 imports `spacevalue.cargo` from spacevalue 0.7.0, which pools a hold's sale by the Stage 2 table's `market_id`, so the commodities of one in-space demand class share one allowance; see [master v1.75.0](#master-v1750--mineral_value-v1210--transportation-v1261--calc-v1460). v1.45.0, sixteen General_Research method flags become the default, so default numbers move; see [master v1.73.0](#master-v1730--calc-v1450). v1.44.0, an opt-in FAA per-event fee, off by default, and no default number moves; see [master v1.72.0](#master-v1720--calc-v1440). v1.43.0, the ladder's market pooling is built once per solve instead of once per rung, and no number moves; see [master v1.70.0](#master-v1700--calc-v1430). v1.42.0, a programme rung whose market-capped sale cannot beat its ladder's best so far is not sold, and no number moves; see [master v1.69.0](#master-v1690--calc-v1420). v1.41.0, a combo whose best possible result cannot beat the body's best so far is skipped, and no number moves; see [master v1.68.0](#master-v1680--calc-v1410). v1.40.0, two opt-in flags finished and all of them run together, and no default number moves; see [master v1.67.0](#master-v1670--calc-v1400). v1.39.0, four more opt-in changes, off by default, and no default number moves; see [master v1.66.0](#master-v1660--calc-v1390). v1.38.0, seven more opt-in changes, off by default, and no default number moves; see [master v1.65.0](#master-v1650--calc-v1380). v1.37.0, three more opt-in method changes, off by default, and no default number moves; see [master v1.64.0](#master-v1640--calc-v1370). v1.36.0, five opt-in method changes, all off by default, and no default number moves; see [master v1.63.0](#master-v1630--calc-v1360). v1.35.0, eight candidates on paths a default run never takes (fixed N, reliability, cost of capital, the off side of two flags, a release of the wrong contract) and the pre-filter line, and no default number moves; see [master v1.62.0](#master-v1620--calc-v1350) |
| - | `master.py` | **1.96.0** | `MASTER_VERSION` in `master.py`, typed once: since v1.57.0 the file is a hand-written shim over the `modules` package, and `build_master.py` is gone |

⚠️  **The authority is the `pipeline_version` field in each module's config
dataclass, never a table.** This one has rotted before: the README's copy read
calc 1.16.0 until 2026-08-21, four releases behind. Check the dataclass.

## How the version numbers work

Each module carries a `pipeline_version` that is stamped into every output CSV,
so the stamp is the only way to tell which code produced a given catalog.

**The rule is one-directional: changing any number a run produces means
bumping. Bumping does not mean a number changed.** Reading a version as
evidence that a result moved is the mistake the table below exists to prevent.

Forty-four stamps so far have moved without moving a number:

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
checks are committed as `verify.py`; see
[Verifying a change](README.md#verifying-a-change).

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
| [master v1.96.0 / calc v1.49.3](#master-v1960--calc-v1493) | 2026-12-10 | **M3e: the programme helpers native in the Rust ladder, and the prologue, programme choice and key in Rust with no Python** (replay only): %SUMMARY%; every row byte-identical |
| [master v1.95.0](#master-v1950) | 2026-12-10 | **M3c2: the containment and plant settles in Rust**, completing the settle-up: 26,637 live frames through the containment (452,404 locals) and 29,535 through the plant settle (15,189 repairs and 1,258 refusals as Python's); not yet wired; no stamp and no number moves |
| [master v1.94.0](#master-v1940) | 2026-12-10 | **M3b and M3c1: the sizing loop called from Rust, the exits after it, and the settle-up to the mass balance**, against 275,793 live loops and 27,078 frames past them (every state, repair, refusal, recursion and settled local as Python's); not yet wired; no stamp and no number moves |
| [master v1.93.0](#master-v1930) | 2026-12-09 | **M3a: the evaluator in Rust up to the sizing loop's call**, replayed against live Python frames (31.9 M keywords on 159,499 frames identical) and fuzzed; not yet wired; no stamp and no number moves |
| [master v1.92.0](#master-v1920) | 2026-12-09 | **the cost prologue in Rust** (M2 of `rust/es_core/RATIO_SEARCH.md`), proven on 29,437 replayed calls and 194,063 fuzzed ones and not yet wired; no stamp and no number moves |
| [master v1.91.0 / calc v1.49.2](#master-v1910--calc-v1492) | 2026-12-09 | **the Rust ladder sells a capped rung itself** (M1 of `rust/es_core/RATIO_SEARCH.md`): no default capped rung calls Python back; every row byte-identical; search about 4.3% faster in Rust mode (paired, benef and raw) |
| [master v1.90.0 / calc v1.49.1](#master-v1900--calc-v1491) | 2026-12-09 | **the search ranks candidates by key and evaluates the winner in full once** (M0 of `rust/es_core/RATIO_SEARCH.md`); `es_core`'s ladder returns the winning rung's total and gross; every row byte-identical; beneficiated search 9% to 11% faster in Rust mode (paired), raw 3% |
| [master v1.89.0 / catalog v1.13.0 / mineral_value v1.23.0 / transportation v1.31.1 / calc v1.49.0](#master-v1890--catalog-v1130--mineral_value-v1230--transportation-v1311--calc-v1490) | 2026-12-08 | **spacecost `v0.23.0`, spacevalue `v0.9.0`, `prices-2026-12-02b` and catalog `data-2026-12-03`**: every published upstream release adopted; on samples Mars surface 32.4% and earth_surface up to 8.3% worse, in space parts per million to 0.1%; Gaia DR4 retypes 23,904 bodies and moves no winner |
| [master v1.88.0](#master-v1880) | 2026-12-08 | **every destination's 2x2 measured whole at calc 1.48.0, Stage 4 in Rust**: 32 cells, 260.3 h, `gto`'s first; the runtime table, banners and launcher hours move to it (default cell 9.0 h at cislunar); the default cell's winner unmoved while the median body is worse at every destination since its last full cell; one `gto` body worse searched than at N = 1. No stamp and no model number moves |
| [master v1.87.1](#master-v1871) | 2026-11-23 | **the Rust shadow's verdict requires each path only where it was due to run** (outside-solver calls only with a prune on; cargo calls counted from their arguments), after an audit found two clean runs failed; harness only, no stamp and no number moves |
| [master v1.87.0](#master-v1870) | 2026-11-23 | **Rust by default for Stage 4 wherever it is installed** (`ECONOMICSPACE_RUST` unset or `auto`; `=0` forces Python, `=1` requires Rust); a host without it runs Python as before; no stamp and no number moves |
| [master v1.86.1](#master-v1861) | 2026-11-23 | **the opt-in Rust sizing loop models `separate_ep_units`**, so under the defaults it answers every loop again (0% since master v1.85.0); no stamp and no number moves |
| [master v1.86.0 / mineral_value v1.22.1 / transportation v1.28.0 / calc v1.48.0](#master-v1860--mineral_value-v1221--transportation-v1280--calc-v1480) | 2026-11-20 | **spacecost `v0.19.0`, spacevalue `v0.8.7` and `prices-2026-11-20`**: Stage 2's prices unchanged; cheaper dig and the EOS gas densities move cost over revenue a median 0.98x to 0.99x |
| [master v1.85.0 / calc v1.47.0](#master-v1850--calc-v1470) | 2026-11-19 | **the heat shield scales with entry speed, and the electric stage that burns on the way home flies home**: earth_surface cost per kg a median 1.065x; cislunar keeps 57 of 106 sampled rows at a median 2.05x |
| [master v1.84.2](#master-v1842) | 2026-11-19 | **the git commit recorded beside every Stage 4 result**; no number moves |
| [master v1.84.1](#master-v1841) | 2026-11-19 | **the rotation-period fallback named a historical prior**; no number moves |
| [master v1.84.0](#master-v1840) | 2026-11-19 | **a provenance file for the frozen Stage 2 tables, printed on the worksheet**; no frozen CSV byte, stamp or number moves |
| [master v1.83.0](#master-v1830) | 2026-11-19 | **the frozen tank row's limits, on the page and in the provenance file, and two references**; no frozen CSV byte, stamp or number moves |
| [master v1.82.0](#master-v1820) | 2026-11-19 | **two more frozen-row corrections in the provenance file**, Ariane 6 (A64)'s price basis and the dark fraction's Vesta comparator; no frozen CSV byte, stamp or number moves |
| [master v1.81.0](#master-v1810) | 2026-11-19 | **twenty-three General_Research citation candidates in the verification worksheet and the frozen-table provenance file**: scope sentences on twenty-odd inputs, one composite delta-v leg cited to both its rows, the build commit in the footer; worksheet text and comments only, so no stamp and no number moves |
| [master v1.80.0](#master-v1800) | 2026-11-18 | **the worksheet quotes a frozen row's current spacecost counterpart**, and nine more frozen-row corrections in the provenance file; worksheet text only, so no stamp and no number moves |
| [master v1.79.0](#master-v1790) | 2026-11-18 | **twenty-four General_Research candidates on the frozen Stage 3 tables**, recorded in a provenance file beside them; no frozen CSV byte, stamp or number moves |
| [master v1.78.0](#master-v1780) | 2026-11-18 | **eight General_Research citation candidates**: six orbital constants cited where they are set and in the verification worksheet, two references added to CITATIONS; comments and worksheet text only, so no stamp and no number moves |
| [master v1.77.0](#master-v1770) | 2026-11-18 | **Stage 4's hottest paths in Rust, opt-in** (`ECONOMICSPACE_RUST=1`, `requirements-rust.txt`): the payload solver, sizing loop and programme ladder in `es_core`, the knapsack in spacevalue `v0.7.1`'s binding; a full cislunar cell in Rust mode is identical to the Python cell on every row, so no stamp and no number moves |
| [master v1.76.0 / catalog v1.11.0](#master-v1760--catalog-v1110) | 2026-11-13 | **Stage 1 repins to `data-2026-11-13`**, AsteroidCatalog's data contract 1.11.0: two columns added, 4,436 bodies added and 1,130 refit; on the bodies that moved, cost over revenue a median 1e-12 apart |
| [master v1.75.0 / mineral_value v1.21.0 / transportation v1.26.1 / calc v1.46.0](#master-v1750--mineral_value-v1210--transportation-v1261--calc-v1460) | 2026-11-12 | **spacecost `v0.17.1` and spacevalue `v0.7.0`, and `prices-2026-11-12` built on them**: new delivery chains, prices and one market per in-space demand class; every default number moves, cost over revenue a median 6% to 10% worse |
| [master v1.74.0](#master-v1740) | 2026-11-12 | **six General_Research citation candidates**: comments say which values are scenarios; comments only, so no stamp and no number moves |
| [master v1.73.0 / calc v1.45.0](#master-v1730--calc-v1450) | 2026-11-11 | **sixteen General_Research method flags on by default**: the omissions they correct are no longer in a default run, so every default number can move (cost over revenue, median: `raw` 1.016x, `raw+search` 1.003x, `benef` 0.970x, `benef+search` 0.978x); the sixteen set to `False` reproduce calc 1.44.0 bit for bit |
| [master v1.72.0 / calc v1.44.0](#master-v1720--calc-v1440) | 2026-11-10 | **the FAA per-event fee, opt-in**: `charge_faa_event_fee` adds $0.25/lb capped at $30,000 per licensed launch and reentry (General_Research rc-337); off by default, so no default number moves |
| [master v1.71.0](#master-v1710) | 2026-11-10 | **thirteen General_Research candidates**: comments cite a comparator beside thirteen unsourced values and say which are scenarios; comments only, so no stamp and no number moves |
| [master v1.70.0 / calc v1.43.0](#master-v1700--calc-v1430) | 2026-11-10 | the programme ladder's market pooling built once per solve, not once per rung: an estimated 2.7-5.0% of a sample run by count, most at earth_surface; no number moves |
| [master v1.69.0 / calc v1.42.0](#master-v1690--calc-v1420) | 2026-11-09 | **branch-and-bound over programme rungs**: a rung whose market-capped sale cannot beat its ladder's best is not sold, 13-17% faster on capped samples and unchanged at earth_surface; no number moves, and `verify.py` check 8 holds the ceiling on every capped sale |
| [master v1.68.0 / calc v1.41.0](#master-v1680--calc-v1410) | 2026-11-05 | **branch-and-bound over combos**: a combo whose best possible result cannot beat the body's best so far is skipped, 2.3-3.1x faster on samples; no number moves, and `verify.py` check 8 holds the bound on every solve and rung |
| [master v1.66.0 / calc v1.39.0](#master-v1660--calc-v1390) | 2026-11-05 | **four more opt-in changes, off by default**: the electric stage is sized on the fuel it flies, it can be flown home, repeat flights leave the rig behind, and a capped market buys the hold that was loaded. No default number moves |
| [master v1.65.0 / calc v1.38.0](#master-v1650--calc-v1380) | 2026-11-05 | **seven more opt-in changes, off by default**: three widen or close a search, and four hold a mission to a physical limit a default run ignores. No default number moves |
| [master v1.64.0 / calc v1.37.0](#master-v1640--calc-v1370) | 2026-11-05 | **three more opt-in method changes, off by default**: the market accumulates over the span a programme reports, a programme has to fit the body, and an ISRU mission over its feed budget is solved again at a payload that fits. No default number moves |
| [master v1.63.0 / calc v1.36.0](#master-v1630--calc-v1360) | 2026-11-05 | **five opt-in method changes, all off by default**: excavation power for raw cargo, solar arrays priced at their rated watts, both rendezvous apsides offered, rig age counted in elapsed time, and a volume-clipped cryogenic hold solved again. No default number moves |
| [master v1.62.0 / calc v1.35.0](#master-v1620--calc-v1350) | 2026-11-04 | **eight General_Research candidates off the default path**: a fixed N that does not divide evenly buys and credits whole rigs, ships flown together share heritage, salvage stops compounding under the cost of capital, `model_water_liberation` and `model_tank_mass` hold on both sides, N is a true floor, a cached release of the wrong contract is refused, and the pre-filter line reports both stages; no default number moves |
| [master v1.61.0 / calc v1.34.0](#master-v1610--calc-v1340) | 2026-10-29 | **an opt-in spin limit**: `model_spin_limit` declines a body measured to spin faster than loose regolith can stay on its equator, and reports `spin_lift_period_h`; off by default, so no number moves. With it, `campaign/composition_range.py` re-prices a guessed-class body under each class it could be |
| [master v1.60.0 / calc v1.33.0](#master-v1600--calc-v1330) | 2026-10-26 | **Stage 4's cargo valuation moves to `spacevalue.cargo`** (spacevalue v0.2.0): the phase walk, the refinery, the market ceilings and the payload knapsack, verbatim, about 1,400 lines; calc imports them back and no number moves |
| [master v1.59.0 / mineral_value v1.17.0](#master-v1590--mineral_value-v1170) | 2026-10-26 | **Stage 2's pricing moves to `spacevalue`, and both pricing stages stop fetching live**: Stage 2 installs a published price release, Stage 3 prices fuel from a recorded quote snapshot (spacecost v0.14.0), and both pins hold the closes every current number was measured on, so no number moves |
| [master v1.58.0 / transportation v1.23.6](#master-v1580--transportation-v1236) | 2026-10-25 | **spacecost `v0.13.0`, and Stage 3 stops mirroring it**: `TransportConfig` becomes spacecost's config with two defaults overridden, `verify_stage3.py` retires into spacecost's suite and the pin guard; no value moves |
| [master v1.57.0](#master-v1570) | 2026-10-25 | **`master.py` stops being generated**: `modules/` becomes a package and `master.py` a shim that imports it, so `build_master.py`, its rename table and the commit-both rule go; no module stamp moves and every cell is bit-identical |
| [master v1.56.0 / catalog v1.10.0](#master-v1560--catalog-v1100) | 2026-10-21 | **Stage 1 repins to `data-2026-10-21b`**, data contract 1.10.0: the S complex's PGM factor 1.0 to 1.55 and the primitive types' carbon 0.25-0.30 to 0.04; `earth_surface`'s sampled S bodies better by a median 18-21%, its default best becomes 2018 RT1, and the in-space destinations move by hundredths of a percent |
| [master v1.55.0 / calc v1.32.0 / transportation v1.23.0](#master-v1550--calc-v1320--transportation-v1230) | 2026-10-17 | **making ISRU propellant costs energy and a plant**: hydrolox pays 15,200 Wh/kg through the array and a plant with the rig, and the flat $50/kg is retired; the one sampled hydrolox ISRU winner gets worse and the water ISRU rows a fraction of a percent better |
| [master v1.54.0 / calc v1.31.0 / mineral_value v1.16.0](#master-v1540--calc-v1310--mineral_value-v1160) | 2026-10-15 | **an eighth destination, `gto`**: a refuelling depot in geostationary transfer orbit; no existing number moved, and `gto` has not been run on the full catalog |
| [master v1.53.0 / transportation v1.22.0](#master-v1530--transportation-v1220) | 2026-10-07 | **krypton becomes a band, $794/kg** where it was an unsourced $300: the 149 of 23,100 sampled bodies that flew it get worse by up to 1.1%, no other body moves, and the sampled `cislunar` winner 2018 DT moves to iodine (4.5983x -> 4.61562x) |
| [master v1.52.0 / calc v1.30.0 / mineral_value v1.15.0 / transportation v1.21.0](#master-v1520--calc-v1300--mineral_value-v1150--transportation-v1210) | 2026-10-07 | **the lunar descent is Apollo's 2,050 m/s**: the lunar price $43,338 -> $48,226/kg, every sampled lunar body better by a median 9.0%, 2014 YN 2.86091x -> 2.61433x; no other destination moves |
| [master v1.51.0 / calc v1.29.0](#master-v1510--calc-v1290) | 2026-10-07 | **a stack the repair solved at capacity flies**: the overshoot repair refused its own solutions by 2.9e-11 kg; 8-328 sampled bodies per destination improve by a median 1-18%, none enters or leaves a set, and the `lunar_surface` winner becomes 2014 YN |
| [master v1.50.0 / mineral_value v1.14.0 / transportation v1.20.0](#master-v1500--mineral_value-v1140--transportation-v1200) | 2026-10-07 | **Falcon Heavy (expendable)'s band reaches NASA's $178M, and the LEO price anchor moves $2,414 -> $2,555/kg**: every sampled in-space body better by 0.45-5.04%, `earth_surface` unmoved at the median; no winner changed body |
| [master v1.49.0 / transportation v1.19.0](#master-v1490--transportation-v1190) | 2026-10-07 | **spacecost `v0.7.0`: Electron and Pegasus XL become the bands their sources give**: Rocket Lab's reported revenue per launch, and a list price up to NASA's ICON price; neither flies a mission, and every Stage 4 cell is bit-identical |
| [master v1.48.0 / transportation v1.18.1](#master-v1480--transportation-v1181) | 2026-10-07 | **spacecost `v0.6.1`: four citations corrected, no value moved**: the reliability growth exponent cites MIL-HDBK-189C's Table II, Starship's $90M the Voyager prospectus, and the hypergolics quote DLA's FY2025 prices beside a basis that can no longer be checked; Stage 4 reads no notes |
| [master v1.47.0 / calc v1.28.0](#master-v1470--calc-v1280) | 2026-10-07 | **a pass that overshoots backs the sizing loop off instead of refusing the mission**: evaluable bodies 1.6-2.4x on every destination's catalog stride, a sixth to two fifths of existing bodies better, none worse, no winner moved |
| [master v1.46.0 / mineral_value v1.13.0 / transportation v1.18.0](#master-v1460--mineral_value-v1130--transportation-v1180) | 2026-10-06 | **sixteen values re-pinned to their sources, two candidates declined**: nickel, iron, iridium, ruthenium, titanium, gallium and ammonia priced from USGS, the World Bank, LBMA and Johnson Matthey; GEO's market recounted; Atlas V 551 in 2026 dollars. `earth_surface` moves 10.3% on the median sampled body; nothing else moves 2% |
| [master v1.45.0 / mineral_value v1.12.3 / transportation v1.17.3](#master-v1450--mineral_value-v1123--transportation-v1173) | 2026-10-06 | **spacecost `v0.5.3` and one Stage 2 note: five citations corrected, no value moved**: Psyche, Didymos and two Mars delta-v rows upstream, tungsten's price note here; Stage 4 reads no notes |
| [master v1.44.0 / transportation v1.17.2](#master-v1440--transportation-v1172) | 2026-10-06 | **spacecost `v0.5.2`: twenty-three citations corrected, no value moved**: the repin carries 0.5.1 and 0.5.2's notes; Stage 4 reads no notes, so the tables on disk stay at 1.17.0 |
| [master v1.43.0 / calc v1.27.0](#master-v1430--calc-v1270) | 2026-10-06 | **a mission 0.1% over its vehicle is flown lighter, not refused**: v1.42.0's knapsack diagnosis corrected; about two bodies in five were scored on the wrong mission, and no headline moved |
| [master v1.42.0 / mineral_value v1.12.2](#master-v1420--mineral_value-v1122) | 2026-10-05 | **a metal with a local ore is priced as that place's iron**: titanium and chromium at Mars, chromium at the Moon; the measurement found the payload knapsack ignores the flown refinery |
| [master v1.41.0 / mineral_value v1.12.1](#master-v1410--mineral_value-v1121) | 2026-10-05 | **every Stage 2 price held to its rule, at every destination**: schreibersite at the Moon priced with the alloy, a floored row's gross price fixed, and the `lunar_surface` winner moves |
| [master v1.40.0 / catalog v1.8.1 / mineral_value v1.12.0 / calc v1.26.0](#master-v1400--catalog-v181--mineral_value-v1120--calc-v1260) | 2026-09-29 | **the alloy and the sulfides are the minerals they are**: catalog `data-2026-09-29c` resolves nickel-iron and troilite and names the phosphates and CAI oxides, Stage 2 prices thirteen new minerals, and Stage 4 reads them, selling the intergrown alloys as one metal |
| [master v1.39.0 / calc v1.25.0](#master-v1390--calc-v1250) | 2026-09-29 | **the refinery is flown**: energy through the array, plant with the rig, prices before Stage 2's refining deduction |
| [master v1.38.0 / catalog v1.7.0 / mineral_value v1.11.0 / calc v1.24.0](#master-v1380--catalog-v170--mineral_value-v1110--calc-v1240) | 2026-09-29 | **the minerals are extracted, not the four fractions**: catalog `data-2026-09-29` carries every class's mineral phases, Stage 2 prices what they yield, and Stage 4 loads, concentrates and sells each one |
| [master v1.36.0 / catalog v1.4.0](#master-v1360--catalog-v140) | 2026-09-25 | **Stage 1 repins to `data-2026-09-25`**, data contract 1.4.0, and the redundancies around the Stage 1 and Stage 3 seams go from all three repositories |
| [master v1.35.0 / mineral_value v1.10.0 / transportation v1.16.0](#master-v1350--mineral_value-v1100--transportation-v1160) | 2026-09-23 | **spacecost v0.4.0**: the launch table re-audited and the delivered-price model changed, so Stages 2 and 3 both re-price |
| [master v1.34.0](#master-v1340-stage-1-installs-a-published-catalog) | 2026-09-23 | **Stage 1 installs a published catalog** rather than building one: one pinned `data-YYYY-MM-DD` release, sha256-checked, the same bytes on every host |
| [master v1.33.0 / catalog v1.3.0](#master-v1330--catalog-v130) | 2026-09-23 | **asteroid_catalog v0.2.0**: bodies joined across sources, and every source validated against its service |
| [master v1.32.0](#master-v1320) | 2026-09-22 | the redundancies the Stage 1 split left, closed from both sides of the seam |
| [master v1.31.0](#master-v1310) | 2026-09-22 | **Stage 1's builder moves to `asteroid_catalog`**, proved in process on 107,521 values because Stage 1 cannot be re-run |
| [master v1.30.0](#master-v1300) | 2026-09-21 | **spacecost v0.3.0**: Stage 2's delivery chains move to the package, and the sentence explaining why they were duplicated had expired at the split |
| [transportation v1.15.0 / master v1.29.0](#transportation-v1150--master-v1290) | 2026-09-17 | **spacecost v0.2.0**: a sixth reference table, and the guard a stage module run directly never had |
| [calc v1.23.0](#calc-v1230) | 2026-09-17 | **the depletion cap comes off**: `max_mining_fraction` 0.05 -> 1.0, and a constraint that bound on 2% of bodies was sizing the mission on them |
| [calc v1.22.0](#calc-v1220) | 2026-09-14 | **four defaults moved**: the surplus past a ceiling sells at half price, and reliability, the learning curve and the cost of capital come off |
| [calc v1.21.2](#calc-v1212) | 2026-09-08 | **one market, two allowances**: the composition residual and the `silicates` phase each drew the full silicates ceiling, on 100% of bodies |
| [calc v1.21.1](#calc-v1211) | 2026-09-08 | **the ceilings recalibrated: the levels do not move, and the composition residual gets the ceiling it was already priced against** |
| [calc v1.21.0](#calc-v1210) | 2026-09-07 | **prices are constant and quantity is what binds**: the market term becomes a four-valued `market_model`, and the ceilings go into the payload knapsack |
| [calc v1.20.0](#calc-v1200) | 2026-09-04 | **both insurance premiums are off**: a transfer priced off an underwriter's book, in a model that prices masses |
| [catalog v1.2.0](#catalog-v120) | 2026-09-03 | **NEOWISE dedup decided by row order on 27,802 bodies**; the ranking could not see orbit quality; `ma` had no epoch; async TAP |
| [calc v1.19.2](#calc-v1192) | 2026-09-03 | **`mars_orbit` waited for the wrong planet** |
| [calc v1.19.1](#calc-v1191) | 2026-09-02 | a version check had been comparing every catalog against Module 3 |
| [calc v1.19.0 / mineral_value v1.9.0 / transportation v1.14.0](#calc-v1190--mineral_value-v190--transportation-v1140) | 2026-09-02 | **a seventh destination: a geostationary servicing depot** |
| [calc v1.18.0 / mineral_value v1.8.0 / transportation v1.13.0](#calc-v1180--mineral_value-v180--transportation-v1130) | 2026-09-02 | **a sixth destination: a Mars-orbit depot** |
| [calc v1.17.8](#calc-v1178) | 2026-08-27 | the loader now checks the Stage 3 stamp, not just its columns |
| [mineral_value v1.7.1](#mineral_value-v171) | 2026-08-21 | three PGM ore minerals were falling through a silent default |
| [calc v1.17.7 / transportation v1.12.1](#calc-v1177--transportation-v1121) | 2026-08-21 | a cache grew without bound; `.astype(bool)` on a nullable flag |
| [calc v1.17.6](#calc-v1176) | 2026-08-21 | composition derived per row instead of per taxonomy |
| [calc v1.17.5](#calc-v1175) | 2026-08-20 | one cache entry carries the whole campaigns-per-ship block |
| [calc v1.17.4 / catalog v1.1.1](#calc-v1174--catalog-v111) | 2026-08-20 | the catalog load, and 74.3% of the search dying on pass 2 |
| [calc v1.17.3](#calc-v1173) | 2026-08-12 | dead code, and a de-duplication note that was not true |
| [calc v1.17.2](#calc-v1172) | 2026-08-12 | the cost cascade's N-independent half, hoisted out of the ladder |
| [calc v1.17.1](#calc-v1171) | 2026-08-12 | the default flip multiplied every cost-model per-call cost by forty |
| [calc v1.17.0](#calc-v1170) | 2026-08-11 | **two defaults flipped**: beneficiation and the programme search |
| [calc v1.16.0](#calc-v1160) | 2026-08-11 | **a programme took decades and was charged for none of them** |
| [calc v1.15.0 / transportation v1.12.0](#calc-v1150--transportation-v1120) | 2026-08-11 | **the rig wore out on a calendar; programme size became searched** |
| [calc v1.14.2](#calc-v1142) | 2026-08-10 | the model's arithmetic was going through numpy, one scalar at a time |
| [calc v1.14.1](#calc-v1141) | 2026-08-10 | ~90% of the search was proving missions infeasible the expensive way |
| [calc v1.14.0 / transportation v1.11.0](#calc-v1140--transportation-v1110) | 2026-08-08 | **containment, eclipse power, the RTG objective, saturation vs N** |
| [catalog v1.1.0 / calc v1.13.0](#catalog-v110--calc-v1130) | 2026-08-08 | **89,367 asteroids became 1,554,400**: the population, not the model |
| [calc v1.12.0 / transportation v1.10.0](#calc-v1120--transportation-v1100) | 2026-08-08 | **the thruster was never modelled, only the propellant** |
| [calc v1.11.0 / transportation v1.9.0](#calc-v1110--transportation-v190) | 2026-08-08 | **tankage, the RTG row, and 16 flown propellants that were missing** |
| [calc v1.10.1](#calc-v1101) | 2026-08-07 | the first performance-only stamp, the process pool |
| [calc v1.10.0](#calc-v1100) | 2026-08-07 | **the EP stage and the return structure flew free; the search optimised the wrong thing** |
| [Earlier releases](#earlier-releases) | - | v1.9.0 and earlier, summarised |

⚠️  **A release section says what the release DID. It does not list the config
fields and output columns the release added**; that is the schema history, and
it lives in [Module changelogs](#module-changelogs) below, one section per
module in numeric order.

## master v1.96.0 / calc v1.49.3

**M3e of [the ratio-search port](rust/es_core/RATIO_SEARCH.md): the
programme helpers native, and the cost prologue, the programme choice and
the candidate key in Rust with no Python.** Two parts.

**The helpers, wired.** The Rust ladder called four memoised Python
helpers back on every memo miss: `_learning_curve_cached`,
`_calendar_multipliers_cached`, `_mining_reliability_cached` and
`_fleet_refinement_cached`. `src/helpers.rs` ports them line for line
(with `fleet_search_ladder`, `programme_options` and `_rung_gross_ceiling`
for the key), and the ladder now computes them itself, calling Python back
only where the port refuses: an argument that is not exactly a float, a
`**` that would overflow or come out subnormal (CPython raises there), or a
NaN. The fleet refinement needs the fleet ladder as calc built it BEFORE
the body-resource budget dropped rungs, so calc passes it (`fleet_ladder`);
deriving it from the rungs the ladder was handed would differ whenever the
budget binds. No number moves; the calc stamp moves because calc passes
the new input.

- **The audited ladder calls both and holds them to the same bits.** A
  mismatch is a self-check miss (the ladder falls back), counted as
  `helpers_mismatch`; `helpers_compared` counts the agreements, and the
  shadow now fails when the ladder asked for helpers and compared fewer
  than half of them (an audit in which every native answer refused is an
  audit that did not run).
- **A build older than this calc.py is not used.** `ProgrammeLadder` now
  names its inputs (`INPUT_NAMES`), and calc compares them at import beside
  `STATE_NAMES` and `ANSWER_NAMES`: an es_core that would refuse
  `fleet_ladder` at its first ladder is reported stale instead. **Rebuild
  `es_core` on every host after pulling this release.**
- **`py_pow` refuses a subnormal result** as well as an overflow: a C
  runtime may set ERANGE there, and CPython then raises. A refusal asks
  Python, so it can cost time and never a number.

**The key, native (replay only).** `ladder::key_native`: from the cost
prologue (M2's `cost::prologue`) through the rated-array factors, the
market pool, `programme_options`, the body-resource budget, the rung
ceiling and one rung priced or the ladder run, every helper native and no
callback (a rung only Python can price hands back by reason: `elasticity`,
`engineered`, `body_resize`). `es_core.m3e_programme` is its replay entry;
`verify_sections.py --m3e` runs it from Python's own locals at the
prologue's first line and holds the frame's returned key, or full row,
to it bit for bit. calc.py does not call it yet (M3f).

Measured 2026-12-10 on this host, cislunar unless named, Stage 1-3 outputs
copied out of OneDrive:

| check | result |
|---|---|
%TABLE%

Not done: M3f (the key run end to end from the handles and wired into
`evaluate_combo`), M4. The engineered hold's capped rungs and elasticity
markets still need Python (the ladder calls back; the native key hands
back).

## master v1.95.0

**M3c2a and M3c2b of [the ratio-search port](rust/es_core/RATIO_SEARCH.md):
the containment settle and the plant settle in Rust, which completes M3c,
the settle-up.** `evaluator::settle2a`, after M3c1: the
knapsack step at the payload actually flown (`_hold_refining`, then
`_cargo_water_kg` when the water is needed, through spacevalue's crate as
the loop takes it, `sizing::hold_and_water`), the containment fraction, the
return vehicle's dry mass, the carried electric unit, the heat shield, the
return stack through the cascade's tank factors, the return tank, and the
ISRU books at the payload flown with their refit or refusal. Replay only
(`es_core.m3c2a_settle`); calc.py does not change, so no calc stamp moves.

`verify_sections.py --m3c2a` holds a frame that reaches the plant settle's
first line to every local Rust computed there (sixteen, and the hold's
water); a refusal must return None before it, and a refit must start the
next child with the requested arguments:

| check | result |
|---|---|
| cislunar benef/search, 8 rows | 4,693 frames, all 79,781 locals identical |
| cislunar benef/search, both prunes off, 4 rows | 2,232 frames: 2,219 settled (37,723 locals), 8 ISRU refusals and 5 ISRU refits, every one as Python did |
| cislunar raw/search, 300 rows | 15,128 frames: 256,972 locals identical, 12 ISRU refits as Python did |
| earth_surface benef/search, 5 rows | 4,584 frames, 77,928 locals identical |
| `planted_sec_m3c2a` (one ulp of the heat shield's mass) | CAUGHT on 424 of 424 frames |

**M3c2b, the plant settle** (`evaluator::settle2b`, through
`es_core.m3c2a_settle(..., through_plant=True)`): the dig clock at the feed
flown, the processing, liberation, refinery and ISRU-plant power, the RTG
ceiling and its refit, the hardware total, `_downstream_of_hardware`, the
settled-overshoot repair (the solver at the hardware actually flown, then
the nested call), the liquid-volume cap and its refit, and the electric
stage's thrust time on the flown load. `verify_sections.py --m3c2b` holds a
frame that reaches the delivered-value section to every local Rust
computed (fourteen):

| check | result |
|---|---|
| cislunar benef/search, 8 rows | 4,693 frames: 1,945 reached the delivered value (27,230 locals), 196 refused, 2,552 repaired, every one as Python did |
| cislunar benef/search, both prunes off, 4 rows | 2,219 frames: 975 repaired, 5 refused, the rest settled, all as Python did |
| cislunar raw/search, 300 rows | 15,116 frames: 8,019 repaired, 1,044 refused, 6,053 settled (84,742 locals), all as Python did |
| earth_surface benef/search, 5 rows | 4,584 frames, 2,645 repaired, all as Python did |
| cislunar benef/search, `size_ep_on_flown_load=True`, 6 rows | 2,923 frames: the flown-load thrust time on every settled one, all as Python did |
| `planted_sec_m3c2b` (one ulp of the settled launch mass) | CAUGHT on 299 of 299 settled frames |
| `gate/gate_all.sh`, with the M3c2a, M3c2b and M3d steps and plants | 67 steps, 0 bad |

**M3d, the delivered value and the mission shape** (`evaluator::shape`,
`m3c2a_settle(..., through_plant=True, through_shape=True)`): the knapsack on
the hold flown (spacevalue's crate), the cargo-volume refit, the stay, the
mission duration and its limit, the campaign cadence, the rig's trips
(`int(life // stay)` as CPython's float floor division computes it), the
market mode, the surplus fraction, the sale terms and the reliability
constants. `verify_sections.py --m3d` holds every local the cost prologue
reads, the mix, the sale terms and the rig trips included:

| check | result |
|---|---|
| cislunar benef/search, 8 rows | 1,945 frames reached the cost prologue, all 50,570 locals identical |
| cislunar raw/search, 300 rows | 6,053 frames, 157,378 locals identical |
| reliability + WACC + learning, 8 rows | 2,994 frames, 77,844 locals identical |
| earth_surface benef/search, 5 rows | 1,939 frames, 50,414 locals identical |
| both prunes off, 4 rows | 1,239 frames, 32,214 locals identical |
| `planted_sec_m3d` (one ulp of the mission duration) | CAUGHT on 299 of 299 frames |

**What M3d found: Python's `sum()` over floats is not plain addition.** Since
CPython 3.12 the built-in `sum` adds floats with Neumaier's compensated
summation and adds the compensation once at the end. The hold's volume and
the raw cargo's sale terms differed by one ulp until `py_sum` ported it.
Not exercised by any sample: the mission-duration refusal and the
cargo-volume refit.

Not done: M3e (the prologue and the programme choice wired), M3f (the key
end to end and its wiring), M4.

## master v1.94.0

**M3b and M3c1 of [the ratio-search port](rust/es_core/RATIO_SEARCH.md): the
sizing loop called from Rust, the exits after it, and the settle-up's first
part.** M3a's loop inputs now go
straight into `sizing.rs`'s loop (`run_native`, with the starting state
`SizingLoop.run` gives it), and `evaluator.rs::after_loop` ports what the
evaluator does next, each in the Python's own expression and order: the
loop's refusal; the two refits it can ask for (`_refit_to_feed_budget`'s
closed-form cap, `_refit_to_plant_ceiling`'s scale, the repair-depth limit)
as a request for the nested call; the viability and damped-not-converged
refusals; the relax pair (two nested calls, half-step off then on); and,
when the frame goes on, the hardware total the volume cap reads. Replay only
(`es_core.m3b_after_loop`); calc.py does not change, so no calc stamp moves
and older builds still load.

`verify_sections.py --m3b` checks both halves against a live Python run. The
native loop's kind, state and refit arguments must equal `SizingLoop.run` on
Python's own keywords (the loop the gate proves against Python's). Rust's
next move must be the frame's: a refusal returns None, a recursion starts
children with exactly the requested `(payload_cap_kg, _repair_depth,
_damped_steps, _relax, _resize_load)`, and a continue reaches the volume
cap's first line with the same `hardware_total_kg`.

Measured 2026-12-10 on this host:

| check | result |
|---|---|
| cislunar benef/search, 8 rows | 14,050 loops identical; next moves 5,556 refuse, 3,801 recurse, 4,693 continue, every one as Python did |
| cislunar benef/search, both prunes off, 4 rows | 199,684 loops identical; 192,599 refuse (43 of them after a finished loop), 4,805 recurse (79 relax pairs), 2,280 continue, all as Python did |
| cislunar raw/search, 300 rows | 51,839 loops identical; 382 relax pairs among 17,205 recursions; all as Python did |
| earth_surface benef/search, 5 rows | 10,220 loops identical; all as Python did |
| `planted_sec_m3b` (one ulp of the hardware total) | CAUGHT on 424 of 424 continuing frames |

**M3c1, the settle-up from the volume cap to the beneficiation mass
balance** (`evaluator::settle1`): the bulk-density default, the volume and
throughput caps, the ISRU feed-budget refit, the payload demand against the
caps, the volume reclose and the mass balance. Two of its repairs are
"tried": Python calls the nested evaluation and returns its answer only when
it is not None, otherwise it goes on, so Rust answers the nested call's
arguments together with what the frame does if it comes back None.
`verify_sections.py --m3c1` holds a frame that goes on to every local the
containment settle reads (fifteen), at that section's first line:

| check | result |
|---|---|
| cislunar benef/search, 8 rows | 4,693 frames past the loop, every one reaching the containment settle with all 70,395 locals identical |
| cislunar benef/search, both prunes off, 4 rows | 2,280 frames: 54 repairs tried, each the next child with the requested arguments; 2,232 reached the containment settle (33,480 locals identical) |
| cislunar raw/search, 300 rows | 15,521 frames: 393 repairs tried; 15,128 reached the containment settle (226,920 locals identical) |
| earth_surface benef/search, 5 rows | 4,584 frames, 68,760 locals identical |
| `planted_sec_m3c1` (one ulp of the settled feed) | CAUGHT on 424 of 424 frames |

Not exercised by any sample: the `m_payload <= 0` refusal. Not done:
M3c2 (containment and the plant settle), M3d-M3f, M4.

| check | result |
|---|---|
| `gate/gate_all.sh`, with the M3b and M3c1 steps and plants | 58 steps, 0 bad |

## master v1.93.0

**M3a of [the ratio-search port](rust/es_core/RATIO_SEARCH.md): the
evaluator in Rust from its first line to the sizing loop's call.** M3 ports
`_evaluate_combo_at_ratio` one section at a time, each held to Python before
the next starts. `es_core`'s new `src/evaluator.rs` (`to_loop`) takes what
Python resolves once per run, per body and per vehicle and propellant as
handles, and computes what varies with the candidate: the Δv penalty, the
heat-shield fraction, ISRU feasibility and the water and processing it needs,
the power source, the electric device (`_ep_device_consts`), the boil-off
flags, and the loop set-up (the return-coast boil-off adjustment through
`exp` and `log`, the stay and outbound estimates). It answers the keywords
`SizingLoop.run` is called with, or the refusal Python returns before the
loop. Replay only (`es_core.m3a_loop_inputs`); nothing in calc.py changes,
so no calc stamp moves and older builds still load.

`rust/es_core/verify_sections.py` holds it to a live Python run:
`sys.monitoring` records each evaluator frame's own arguments as it starts,
the handles are built from them, and at the loop call every keyword Rust
computes must equal the one Python passed, bit for bit and type for type;
the keywords that are plain config or context reads are held to their
source, and a keyword in neither set fails the run. `--m3a-fuzz` calls the
evaluator itself on hostile variants of real frames (every argument these
sections branch on, a zero or negative RTG row, the ISRU rows) and holds
Rust to whether Python reaches the loop, refuses or raises.

Measured 2026-12-09 on this host, Stage 1-3 outputs copied out of OneDrive:

| check | result |
|---|---|
| cislunar benef/search, 12 rows | 23,446 frames: 1,172,300 computed keywords identical; 398,582 passthroughs equal their source; none unchecked |
| earth_surface benef/search, 6 rows (aerocapture, the heat shield) | 12,594 frames: 629,700 keywords identical |
| cislunar, return-coast boil-off reached (both prunes off), 3 rows | 123,459 frames: 6,172,950 keywords identical, 29,568 through the `exp`/`log` adjustment |
| fuzz, 30,000 hostile calls of the evaluator | 23,451 reached the loop, every one identical; 6,549 refused before it, every one refused by Rust; 0 disagreements |
| `planted_sec_m3a` (one ulp of `dv_ret_stored`) | CAUGHT on 2,790 of 2,790 frames |
| `gate/gate_all.sh`, with the M3a steps (live 12 rows, the coast reached with prunes off, a 20,000-call fuzz, the plant) | 52 steps, 0 bad |

Not done: M3b-M3f (the loop natively, the settle-up, the value and mission
shape, the prologue and programme choice wired, the key end to end and its
wiring), M4.

## master v1.92.0

**The cost prologue in Rust, proven by replay and not yet wired: M2 of [the
ratio-search port](rust/es_core/RATIO_SEARCH.md).** `es_core`'s new
`src/cost.rs` is `_mission_cost_prologue` line for line: the N-independent
half of the cost cascade, whose 43-slot tuple the Rust ladder already reads.
No run calls it yet (M3's evaluator will), so nothing in calc.py changes, no
calc stamp moves and an `es_core` built at master v1.91.0 still loads. It
exists now as `es_core.mission_cost_prologue(**kw)`, for the replay.

`rust/es_core/verify_prologue.py` holds it to Python:

- `--capture` records every real call in a Stage 4 run: the inputs the port
  reads (`prologue_inputs`: the Python function's own `float()`, `.get()` and
  truthiness applied to the call's own arguments; passthrough slots raw, so
  their exact type is held) and the tuple Python returned.
- `--replay` compares all 43 slots of every record, types included.
- `--fuzz` perturbs captured inputs (zeros, signed zeros, negatives, 1e300,
  NaN, infinities, every branch flag flipped, the repeat manifest's keys
  removed) and asks Python's own function for the truth on the same inputs.

Rust hands back (answers None) rather than approximate: the FAA event fee
(off by default; not ported), a missing `rig_trips`, a `**` CPython would
raise on or one with an infinite exponent (`py_pow` calls the C runtime's
`pow`, which is what CPython calls, after CPython's own special cases), a
zero divisor, and any NaN in the answer (NaN payloads are not portable).

Measured 2026-12-09 on this host:

| check | result |
|---|---|
| replay, five captures (cislunar benef/search 25 rows and raw/search 150; reliability + WACC + learning + insurance 8; mars_surface 15; earth_surface 15) | 29,437 calls, every one identical in all 43 slots; no hand-back. Every branch ran: ISRU 2,300, RTG 11,773, lander 9,254, Earth return 7,647, insurance, WACC and learning 2,992 each, repeat manifest all |
| fuzz, 200,000 draws | 194,063 cases: 151,745 identical, 0 differing, 0 answered where Python raised; handed back where Python raised 23,596, where it answered a NaN 18,384, on `**` with an infinite exponent 338, unexplained 0 |
| `planted_prologue_defect` (one ulp of `capsule_base`) | CAUGHT on 15,926 of 15,926 replayed calls |
| `gate/gate_all.sh`, with the three new steps (replay, fuzz, plant) | 46 steps, 0 bad (prologue replay 18,918 calls identical; fuzz 97,085 cases, 0 differing, 0 unexplained; the plant caught). The section-capture step was added after that run and run alone: 2,790 frames, 136,710 pairs, 0 differing, its plant caught |

**And M3's oracle, `rust/es_core/capture_sections.py`.** M3 ports
`_evaluate_combo_at_ratio` one section at a time, each replayed against
Python's own locals at its boundary (RATIO_SEARCH.md 5.4.5). The tool finds
the 25 section banners at the function body's indentation (a moved or renamed
one refuses the run), derives each section's live-in set from the bytecode
(Python 3.13's two-name superinstructions included, and the locals the set-up
lines store before the first banner), and snapshots those values with
`sys.monitoring` LINE events on the evaluator's code object alone, one record
per frame, nested repairs with their parent. Values are written exactly
(`float` and `np.float64` apart). Its `--check` holds every frame's snapshot
at the sizing-loop boundary to the keywords the loop was called with, and
must catch a one-ulp plant in them. On 5 benef/search asteroids: 7,700 frames
(3,091 nested), 377,300 keyword and live-in pairs, 0 differing, the plant
caught; the capture ran 73.5 s.

Not done: wiring the prologue and porting the evaluator (M3), M4. The fee is
not ported.

## master v1.91.0 / calc v1.49.2

**The Rust ladder sells a capped rung itself: M1 of [the ratio-search
port](rust/es_core/RATIO_SEARCH.md).** Under `capacity_cap` a rung whose
market ceiling binds and survives the incumbent bound was priced by calling
Python's `_price_programme` back from `ladder.rs`. When the hold is not
engineered (`price_engineered_hold`, the default) that price is
`_capped_sale_value(sale_terms, window, surplus_frac)`, which spacevalue's
crate already computes in Rust, so `ProgrammeLadder.run` now takes
`sale_terms`, `surplus_frac` and `engineered` and calls
`spacevalue_cargo_core::capped_sale_value` itself, remembering the answer
per `(n, fleet)` as Python's `cap_by_programme` does. An engineered hold
(its knapsack with caps), an elasticity market, a NaN price, an input that
is not exactly a float and a NaN answer still call back. No number moves;
the stamp moves because calc passes the new inputs.

Two things keep it invisible to the row and visible to check 8:

- **The winner's sale reaches calc's memo.** A Python ladder fills
  `cap_by_programme` as it sells, so the winner's full re-price reads its
  memo entry. The ladder now returns the winner's `(value, unsold, surplus)`
  and calc builds that entry from it exactly as `_price_programme` does;
  without it the re-price sold the winner again, and check 8 counted one
  sale more in Rust mode than in Python mode (raw/search, 6,197 against
  6,196).
- **check 8 sees every capped sale.** The ladder hands each native sale's
  value to `calc._ES_SALE_HOOK`, which verify.py check 8 sets to hold each
  to the rung ceiling, as it does a sale Python makes. `check8_guard.py
  --plant halfsales` thins that hook and must fail parity, and a Rust leg
  that made no native sale fails as untested.
- **A build older than this calc.py is not used.** M0 and M1 each
  lengthened the ladder's answer without touching the loop's state, so
  calc's stale-build check, which compared only `SizingLoop.STATE_NAMES`,
  would have passed an old `es_core` that then failed at its first ladder.
  `ProgrammeLadder.ANSWER_NAMES` now names the answer's fields and calc
  compares it too (unset: Python, saying why; `=1`: refuses). Checked
  both ways: the build from before the guard is reported stale, this one
  loads. **Rebuild `es_core` on every host after pulling this release.**

Measured 2026-12-09 on this host, cislunar, Stage 1-3 outputs copied out of
OneDrive (this release's own environment, separate from master v1.90.0's):

| check | result |
|---|---|
| `verify.py check` against the pre-M0 baseline, `ECONOMICSPACE_RUST=0` and the variable unset | ALL CHECKS PASSED in both: check 1 MATCH on all four cells; in Rust mode check 8 audited 294,668 capped sales on benef+search, every one made in Rust, the same count as Python mode |
| `gate/gate_all.sh`, 43 steps (with `planted_capped_defect`, the thinned-sales plant and the engineered-hold shadow) | 43 as required, 0 bad |
| shadow, benef/search, 40 rows | 193,799 calls compared, 0 mismatches; 94,297 capped rungs sold in Rust, 0 called back; ladder audit 0 mismatches |
| shadow, raw/search, 60 rows | 23,655 calls, 0 mismatches; 17,988 capped rungs sold in Rust, 0 called back |
| shadow, reliability + WACC + learning, 12 rows | 65,045 calls, 0 mismatches; 33,529 capped rungs sold in Rust |
| shadow, `price_engineered_hold=False`, 12 rows | 48,621 calls, 0 mismatches; 15,161 engineered capped rungs still called back, 1,990 raw-hold rungs sold in Rust |
| `planted_capped_defect` build (one ulp of every native sale) | CAUGHT by the ladder audit, 5,932 rungs |
| `check8_guard.py parity` | every count equal in both modes (raw/search 33,101 rungs and 6,196 sales; benef/search 168,809 rungs) |
| `check8_guard.py --plant halfsales` | parity FAILS, as it must |
| e2e, benef/search 150 rows and raw/search 1,000 rows, 1 worker | Python, Rust, Python byte-identical (`546c2e6fca7a6e48` and `5d8302c6856f8446`) |
| `ladder_ab.py`, every ladder called both ways, answers compared | benef/search 4.29% +/- 0.03%, rerun 4.27% +/- 0.03% of search (150 rows, 54,893 ladders); raw/search 4.28% +/- 0.03%, rerun 4.36% +/- 0.03% (1,000 rows, 20,383 ladders); 0 answers differing |

Not done: the engineered hold's capped rungs (still called back), M2-M4.
Not measured: any destination but cislunar.

## master v1.90.0 / calc v1.49.1

**The search ranks candidates by a key and evaluates only the winner in
full: M0 of [the ratio-search port](rust/es_core/RATIO_SEARCH.md).** Every
chooser in Stage 4's search (`selection_key`, `evaluate_combo`'s
unrepaired and undamped winners, verify.py check 8's payload ceiling)
reads six fields of a candidate and nothing else until the asteroid's
winner is known. `_evaluate_combo_at_ratio(key_only=True)` returns those
six and which candidate it is (`_cand_key`: `profit_usd`,
`gross_value_usd`, `total_cost_usd`, `settle_repairs`, `sizing_damped`,
`max_payload_kg`, `_target_ratio`, `_beneficiate`), pricing the winning
programme on its total alone and building no result dict; every repair
re-enters with the same flag. `evaluate_asteroid` searches on keys, then
evaluates the winning candidate in full once with the same arguments and
holds it to its key bit for bit (`_check_winner`, which raises naming the
body, the combo and both keys). Every byte of the row is still the full
path's, so no number moves; the stamp moves because the code that produces
the rows did.

`es_core`'s ladder now returns the winning rung's `total_cost` and `g`
with its choice, so the key needs no Python re-price of a rung the ladder
priced. The plan had that re-price; `check8_guard.py parity` failed on it
(the rung was counted twice in Rust mode, raw/search 33,876 rungs against
Python mode's 33,101), which is the failure parity exists to catch. The
full path still re-prices the winner `full=True` as before.

`_KEY_ONLY_SEARCH` (default True, read at call time) switches the key-only
search off for the A/B harnesses; nothing sets it during a run. The
self-check sees only winners: a key wrong LOW never wins, which is why the
gate keeps e2e and the audited shadow (a planted wrong-low key below is
invisible to the self-check and visible to e2e).

New harness pieces: `rust/es_core/keyonly_ab.py` (per-asteroid paired
timing, full against key-only, results compared), `keyonly_e2e.py` (the
catalog's bytes with the switch off, on, off),
`gate/plants/keyonly_plant.py` (the winner, loser and totals-audit plants);
`shadow_rust.py` counts key-only calls and records each key field's type;
verify.py check 8 counts key-only solves; `gate_all.sh` gains nine steps.

Measured 2026-12-09 on this host, cislunar, Stage 1-3 outputs (catalog
`data-2026-12-03`, `prices-2026-12-02b`) copied out of OneDrive:

| check | result |
|---|---|
| `verify.py check` against the pre-M0 baseline, `ECONOMICSPACE_RUST=0` | ALL CHECKS PASSED: check 1 MATCH on all four cells; check 8 counted every in-combo solve key-only (benef+search 168,701 of 168,701) |
| the same, Rust mode (the variable unset) | ALL CHECKS PASSED, the same hashes; check 8's counts equal Python mode's (benef+search 2,848,677 rungs) |
| `gate/gate_all.sh`, 40 steps | 37 as required on the first run: every plant caught, every e2e catalog byte-identical, check 8 parity on every count. The three others re-run alone, same builds installed: `sv_pytest` and `plant_sv_test_share` failed because `pytest` was not installed (nothing installs it), and pass with it (6 tests; the test-share plant caught 3 of 3); `plant_keyonly_audit` crashed because the plant also trips the winner self-check and, in Rust mode, the ladder's self-check, which end the run first, and passes once it counts the self-check and runs in Python mode (5,345 of 5,345 keys caught) |
| `keyonly_e2e.py`: off, on, off | byte-identical: benef/search 150 rows (`cb6d064c25b7a4fc`), raw/search 400 (`8172b9719df2cd08`), Python mode benef/search 40 (`6f91891208eb99dc`) |
| shadow, benef/search 40, raw/search 60, reliability + WACC + learning 12 | 193,799, 23,655 and 65,045 calls, 0 mismatches; 193,317 of the first are key-only |
| totals audit: every key's total and gross against its programme priced in full | 10,729 keys (Rust mode) and 5,345 (Python mode), 0 differing |
| plant: winning key one ulp off | the self-check raised on 3 of 3 asteroids with a winner |
| plant: every concentrating key a thousand times dearer | 20 of 40 rows move to an unplanted raw winner with the self-check silent on every one: why e2e and the shadow stay in the gate |
| type census | four `float`, `settle_repairs` and `sizing_damped` `int`, `_target_ratio` `float`, `_beneficiate` `bool`; no numpy scalar |
| `keyonly_ab.py`, every pair of rows compared, 0 differing | benef/search 11.25% +/- 2.75%, rerun 10.88% +/- 2.18% of search; benef N = 1 9.03% +/- 1.52%, rerun 8.50% +/- 1.46% (150 rows); raw/search 3.41% +/- 0.93% (1,000 rows); Python mode 0.80% +/- 1.30% (40 rows) |

Not done: M1-M4. Not measured: any destination but cislunar.

## master v1.89.0 / catalog v1.13.0 / mineral_value v1.23.0 / transportation v1.31.1 / calc v1.49.0

**spacecost `v0.23.0`, spacevalue `v0.9.0`, `prices-2026-12-02b` and the
catalog `data-2026-12-03`: every upstream release already published since
master v1.86.0, adopted together.** Nothing was built or published for this
release; the owner chose on 2026-12-08 to repin only what was published.
Default numbers move. On the default cell, every sampled Mars surface body is
32.4% worse and every sampled earth_surface body 0.1% to 8.3% worse, from the
delivered price and the precious-metal closes. The in-space destinations move
by parts per million to a tenth of a percent. The catalog moves the 28,344
bodies whose Stage 4 inputs changed and none of the destinations' winners.
Every number below is a sample; the 2x2 campaign of
[master v1.88.0](#master-v1880) predates all of it.

Not adopted, because nothing has been published from them: spacevalue
v0.10.0 (data contract 1.25.0: six prices and production ceilings re-pinned
to USGS MCS 2026, the ammonia ceiling in NH3 mass) has no `prices-*` release,
and AsteroidCatalog 0.16.0 to 0.20.0 (contracts 1.14.0 to 1.18.0, including
binary systems and a `mass_method` column) has no `data-*` release.

### What moved upstream

- **spacecost v0.19.0 to v0.23.0, data contract 1.28.0 to 1.31.1.** The Mars
  surface chain drops its separate 800 m/s lander burn (the 0.30
  entry-to-rover fraction already discards the descent stage,
  General_Research rc-981) and prices what an entry discards as a blend of
  the TPS, capsule and expendable-stage rows (rc-982): **$186,307 to
  $140,732/kg delivered**. LOX $0.37 to $0.327/kg (rc-311) makes the tug's
  hydrolox cheaper, so every other in-space delivered price falls by under
  0.001%. Iodine **$60 to $73/kg** (rc-292); MMH/NTO $59.53 to $313.41/kg and
  every NTO blend with it (rc-326); HTP $5 to $65/kg and HTP/RP-1 to $57.19
  (rc-319); electrospray and FEEP Isp and efficiency (rc-953, rc-955,
  rc-956); mercury ion's Isp; Neutron's and Alpha's prices; Sea Dragon's LEO
  payload; Eclipse's core propellant and Vulcan VC6's first flight; and about
  a hundred notes. Stage 3's rebuild at the pinned `fuel-2026-10-17` snapshot
  writes 84,132 summary rows, as before.
- **spacevalue v0.8.7 to v0.9.0, data contract 1.22.1 to 1.23.0, and
  `prices-2026-12-02b`.** The release is built from the `metals-2026-12-02`
  snapshot (2026-12-01 closes), where every release since `prices-2026-10-07`
  used `metals-2026-10-07`. Against `prices-2026-11-20`, at `earth_surface`:
  gold -13.1%, platinum -24.4%, palladium -27.2%, silver -30.1%, copper -17.2%;
  a metal shipped home from space falls further, since its downleg does not
  fall with it (platinum from the Moon and palladium from Mars orbit to zero).
  Every Mars surface price used there falls 24.5% to 26.2%, and every other
  in-space one by 3e-6 to 1.1e-5 of itself. No column, utility factor or
  market ceiling moves.
- **AsteroidCatalog `data-2026-11-13` to `data-2026-12-03`, data contract
  1.11.0 to 1.13.0.** AKARI AcuA is a fifth source (one albedo moves) and
  ESA's Gaia DR4 a sixth, under CC BY-NC 3.0 IGO. 23,904 bodies that no
  source had typed are typed from a Gaia spectrum (`gaia_placeholder`), 7,339
  of them changing class, and 9,145 re-sized from that class's albedo; 16,089
  gain a measured rotation period. JPL refit 1,950 orbits and 248 H values and
  added 16,557 bodies; none left: 1,580,325 to 1,596,882 rows, 104 to 135
  columns. On the columns Stage 4 reads, **28,344 bodies moved**.

### What changes here

- `CatalogConfig.catalog_release` and `pipeline_version` (`data-2026-12-03`,
  1.13.0); `MineralValueConfig.price_release` and `pipeline_version`
  (`prices-2026-12-02b`, 1.23.0); the spacecost and spacevalue pins in all
  five places each; the Rust binding's ref in `requirements-rust.txt` and
  `es_core`'s `spacevalue_cargo_core` tag (the crate is unchanged: spacevalue
  0.8.7 to 0.9.0 changed comments in `cargo.py` and nothing in the crate).
  transportation's stamp follows spacecost's contract, 1.31.1.
- **calc 1.49.0, with only its stamp changed**, because the numbers under it
  move. `MEASURED_CELL_CALC` stays 1.48.0, so every banner now says its
  runtime figure was measured at calc 1.48.0.
- **Stage 1's two new labels are read**: `verify_stage1.py` admits
  `gaia_placeholder` and `derived_h_gaia_class_albedo` and holds the new
  build's census; the worksheet glosses both; the dashboard's provenance panel
  counts `gaia_placeholder` as inferred, a placeholder model's reading of a
  spectrum, until DR4 publishes its own classes.
- **CITATIONS.md carries Gaia DR4 and AKARI**, and says that Gaia's terms are
  non-commercial and travel with a Gaia-typed or Gaia-sized body.
- **The worked calculation follows.** `delivery_pricing` reproduces a Stage 2
  table stamped before 1.23.0: the tug's fuel at its v0.16.0-v0.20.0 price
  (1.21.0 to 1.22.x), and a Mars surface table through the chain with its
  lander burn and every discarded kilogram at the TPS row. The worksheet and
  the document cite the entry rate the table was priced at, the blend or the
  TPS row. The spacecost v0.19.0 tables every row since master v1.86.0 read
  are frozen under `campaign/stage3/spacecost-0.19.0/`, and the registers
  list `prices-2026-12-02b` and stamp 1.31.1.
- **The frozen-table provenance files** name the new pins; spacecost's
  adoption of the $65/kg HTP listing is recorded beside the two frozen HTP
  rows, whose values stand.
- `default_rotation_period_h`'s help: the pinned catalog's 62,248 measured
  periods have a median of 8.82 h (46,159 at 8.068 h before Gaia).
- The module changelogs gain the lines for mineral_value 1.22.1 and calc
  1.47.0 and 1.48.0, which their releases had not added.
- The inputs before the repin are backed up under
  `asteroid_pipeline/_inputs_backup_2026-12-08_pre-v1.89.0/`.

### What was measured

| harness | result |
|---|---|
| `verify.py check --tag 1.88.0`, new packages and prices on `data-2026-11-13` | check 1 DIFFERS on all four cells (137 to 145 of 153 columns identical), as a repin must; checks 2 to 8 pass: prune on/off and serial/parallel identical, mass ledger 0 kg, never-worse 0 worse on all three pairings, Stage 2 recomputed identical (59 rows), 0 cap-beat-unbounded, bounds 0 violations with every planted floor caught |
| `verify.py invariants`, `data-2026-12-03` | checks 4 to 8 pass: mass ledger 0 kg on all four cells, never-worse 0 worse on all three pairings (205 to 208 pairs), Stage 2 recomputed identical (59 rows) and 34/34 phases resolve to a market, the cap beat unbounded on 0 pairs, bounds 0 violations with every planted floor caught |
| `verify_stage1.py`, `data-2026-12-03` | 4 checks, 0 wrong; the census reproduces; a planted wrong count reports NOT VERIFIED |
| `platform_check.py` | every probe matches |
| the worked calculation | the default archived row (cislunar, calc 1.26.0): 90 of 90 bit-exact. `delivery_pricing` against both releases' tables at Mars surface and cislunar: each reproduced exactly (worst 0.0), where the live chain misses `prices-2026-11-20` by 26% at Mars surface and 1.1e-5 at cislunar, either of which the derivation refuses. A calc 1.48.0 Mars surface row (2019 YS, raw, N = 1) clears the pricing check and DIFFERs on its masses, the heat-shield known gap it prints; a calc 1.26.0 one (2015 DS) reproduces 88 of 90, `bulk_value_usd_per_kg` 0.6% off, from frozen Stage 2 and 3 tables and a body whose row is the same in `data-2026-11-13` and `data-2026-12-03`, so not this release's. The entry-blend citation is reachable only on a Mars surface row priced at 1.23.0, and every such row stops at that known gap: written, not exercised |
| `verify_docs.py`, `tree_check.py` | pass |

**The packages and prices, on one catalog.** The default cell over a
3,000-row stride sample at every destination, `data-2026-11-13`, before and
after; cost over revenue, new / old, `r - 1`, paired on designation. No body
enters or leaves an evaluable set.

| destination | paired | better | worse | median | 10th to 90th percentile | range |
|---|---|---|---|---|---|---|
| `mars_surface` | 1,642 | 0 | 1,642 | **+32.4%** | +32.4% to +32.4% | +32.4% to +32.4% |
| `earth_surface` | 1,657 | 0 | 1,657 | **+7.7%** | +2.0% to +8.1% | +0.13% to +8.3% |
| `gto` | 1,644 | 0 | 1,644 | +5.7e-4 | +5.5e-6 to +9.2e-4 | to +9.5e-4 |
| `geo` | 1,536 | 6 | 1,530 | +2.6e-4 | +7.6e-6 to +3.0e-4 | -3.6% to +5.7e-4 |
| `leo` | 1,642 | 244 | 905 | +1.6e-4 | -9.3e-7 to +2.6e-4 | -9.9e-4 to +4.8e-4 |
| `mars_orbit` | 1,763 | 0 | 1,763 | +7.9e-6 | +7.9e-6 to +7.9e-6 | to +3.6e-4 |
| `cislunar` | 1,517 | 0 | 1,517 | +7.1e-6 | +7.1e-6 to +7.1e-6 | to +3.9e-4 |
| `lunar_surface` | 1,283 | 0 | 1,283 | +2.9e-6 | +2.9e-6 to +1.9e-5 | to +3.2e-4 |

- **Mars surface moves as one**: what a kilogram there sells for fell a
  quarter, so every mission there costs a third more for what it earns.
- **earth_surface moves with the precious metals**, the only prices there
  that changed; a body's move should be the share of its revenue they
  carried, which this sample did not decompose.
- **In space, iodine is the tell**: its $60 to $73/kg puts iodine missions
  2e-4 to 7e-4 worse where water missions move parts per million. At GEO,
  GTO and LEO xenon missions move about as much as iodine ones, which the
  lower metal closes would explain and this sample did not decompose.

**The catalog, on the new packages.** The same 2,612 bodies cut from both
catalogs and run through the default cell at every destination: the top 30
bodies of each destination's campaign cell (113 distinct), 2,000 drawn from the
28,344 whose Stage 4 inputs moved, and 500 from those whose did not.

| destination | control: bit-identical | movers paired | lost / gained | better | same | worse | 10th to 90th percentile |
|---|---|---|---|---|---|---|---|
| `cislunar` | 255 of 255 | 990 | 44 / 33 | 348 | 289 | 353 | -52.2% to +34.6% |
| `lunar_surface` | 212 of 212 | 685 | 85 / 93 | 220 | 261 | 204 | -10.5% to +9.7% |
| `mars_surface` | 281 of 281 | 1,171 | 9 / 7 | 349 | 354 | 468 | -2.2% to +40.9% |
| `mars_orbit` | 291 of 291 | 1,272 | 0 / 0 | 439 | 368 | 465 | -43.5% to +64.0% |
| `geo` | 257 of 257 | 992 | 42 / 32 | 349 | 296 | 347 | -89.1% to +20.2% |
| `gto` | 280 of 280 | 1,149 | 14 / 13 | 405 | 327 | 417 | -87.7% to +51.9% |
| `leo` | 280 of 280 | 1,149 | 14 / 13 | 402 | 331 | 416 | -54.8% to +52.1% |
| `earth_surface` | 281 of 281 | 1,163 | 12 / 12 | 306 | 337 | 520 | -0.17% to +143% |

- **Every unmoved body is bit-identical**, on every column but provenance, at
  every destination: the new columns reach no number.
- **What a body moves by depends on what moved in its row**, broken down at
  cislunar, GEO, earth_surface and Mars surface. Of the 2,000 movers, the 533
  whose class changed all move, by a median 24% (Mars
  surface) to 128% (earth_surface) and at the extreme by a factor of about
  50,000: a class re-prices a body's whole composition. The 1,009 that gained
  a period move a median 0.1% to 1%, through the night-side battery. About
  four in five of the 330 re-sized without a class change, and all 606 whose
  change was elsewhere in the row (mass, H, the PGM factor), do not move at
  all, so the median mover is exactly unchanged. One cut is not a census of
  28,344 bodies, and a body that a new class made good would sit in the
  tails.

**The winners.** Each destination's campaign winner (calc 1.48.0, old pins and
catalog) at the new pins and catalog, and still the best body in the cut:

| destination | winner | calc 1.48.0 | now | |
|---|---|---|---|---|
| `mars_surface` | 2005 QP87 | 1.21169x | **1.60419x** | +32.4% |
| `lunar_surface` | 2018 DT | 2.78734x | 2.78782x | +0.017% |
| `mars_orbit` | 350751 | 4.60761x | 4.60875x | +0.025% |
| `cislunar` | 2018 DT | 4.90243x | 4.90304x | +0.012% |
| `geo` | 2021 CX5 | 6.98827x | 6.99030x | +0.029% |
| `gto` | 2021 CX5 | 9.41870x | 9.41875x | +0.0005% |
| `leo` | 2018 DT | 17.41724x | 17.41864x | +0.008% |
| `earth_surface` | 2014 YN | 5,482.60x | 5,935.04x | +8.25% |

The catalog moved none of the eight: each gives the same value on both cuts.
Mars surface is still the best case, a third further from breakeven. Whether a
body outside the cut, among the 16,557 new or the 26,000 moved bodies not
drawn, now beats one of them only a full cell can say.

These are samples; [THE SAMPLING RULE](LESSONS.md#the-sampling-rule) applies.

## master v1.88.0

**Every destination's 2x2, measured whole at calc 1.48.0 with Stage 4 in
Rust, and the runtime table moves to it.** All thirty-two cells (eight
destinations; raw and beneficiated ore; programme search off and on) were run
over every row of `data-2026-11-13` at commit `0c3ae36` (master 1.87.1, calc
1.48.0), pinned `prices-2026-11-20`, spacecost `v0.19.0` and spacevalue
`v0.8.7`, 12 workers, from 2026-11-23 to 2026-12-05. They are the first full
cells at `gto` and the first raw and N = 1 cells at any destination since the
2026-09 matrix. No model code changes and no stamp moves; what changes is the
record:

- `MEASURED_DEST_SECONDS` holds this campaign, with `gto`'s first row, under
  a new `MEASURED_DEST_CALC = "1.48.0"`; `MEASURED_CELL_SECONDS` holds its
  cislunar cells (`MEASURED_CELL_CALC = "1.48.0"`, `MEASURED_CELL_ROWS`
  1,580,325). The run banners, `--help`, the confirmation prompt, the
  dashboard estimate and both launcher menus derive from them: the default
  cell now reads **9.0 h at cislunar and 12.3 h at earth_surface**, where they
  read 3.2 h and 6.1 h from calc 1.22.0 and the 2026-09 campaign.
- `campaign/logs/run10_2x2_calc-1.48.0.progress.json` is the per-cell record
  (wall clock, Stage 4 time, winner, median, archive sha256), and `verify_docs.py`
  check 9 reads the cislunar cells from it.
- `campaign/run_queue.py`'s `DESTS` gains `gto`.
- README's runtime table and Results, and MODEL.md's never-worse and best-case
  sentences, quote this campaign.

### How it was run

A detached driver ran the cells in order with `ECONOMICSPACE_RUST=1`, so a
cell that could not load the extensions would refuse rather than fall back.
Before each cell it checked the model files' content against `0c3ae36`, both
extensions' sha256, the four pinned packages, the inputs' hashes and free disk,
and it would have halted on any change. Every cell:

- exited 0, with every solver, sizing-loop, ladder and knapsack call answered
  in Rust and none in Python, and no worker restarted;
- wrote its archive to `campaign/cells/<cell>__calc-1.48.0__rust-0c3ae36.csv.gz`
  (14.8 GB in all), read back against the CSV's sha256.

Three `geo` cells (raw at both settings, beneficiated at N = 1) had been run in
Python at the same release before the run was restarted in Rust, and each
Rust archive is **byte-identical** to its Python one.

The driver died once, at 2026-12-03 22:28, when Windows refused to rename its
status file in the synced folder (`WinError 5`). No cell was running; it was
resumed 16.5 h later, and the driver now retries that rename. No cell's wall
clock contains the gap.

### Runtime

| destination | raw, N = 1 | raw, searched | benef, N = 1 | benef + searched | total |
|---|---|---|---|---|---|
| `lunar_surface` | 3,195 s | 3,273 s | 20,992 s | 23,230 s | 14.1 h |
| `cislunar` | 3,978 s | 4,113 s | 30,754 s | 32,574 s | 19.8 h |
| `earth_surface` | 5,320 s | 5,404 s | 36,373 s | 44,390 s | 25.4 h |
| `geo` | 6,499 s | 6,765 s | 47,342 s | 51,605 s | 31.2 h |
| `leo` | 6,158 s | 6,216 s | 49,044 s | 54,973 s | 32.3 h |
| `mars_surface` | 6,437 s | 7,025 s | 45,484 s | 59,043 s | 32.8 h |
| `gto` | 7,832 s | 8,453 s | 69,511 s | 81,699 s | 46.5 h |
| `mars_orbit` | 8,447 s | 8,267 s | 93,003 s | 99,701 s | 58.2 h |

260.3 h in all. Beneficiation costs 7.10x to 12.06x on the searched cells
(`lunar_surface` to `mars_orbit`) and the programme search 0.98x to 1.30x
(`mars_orbit` raw, where the searched cell finished first, to `mars_surface`
beneficiated). On the default cell the other destinations run 0.71x
(`lunar_surface`) to 3.06x (`mars_orbit`) cislunar's time.

What this campaign does not measure is a speed-up. The same release in Python
exists only for the three `geo` cells above, which took **1.95x, 2.01x and
3.31x** as long, but in a separate session at below-normal priority. The
cislunar default cell took 109,302 s in Python at calc 1.46.0 (2026-11-13/14) and
47,806 s in Rust at the same release (2026-11-18, byte-identical, see
[master v1.77.0](#master-v1770)); 32,574 s here is a later release on which
43% fewer bodies close (below), so none of those three is a ratio of the other.

### The default cell at every destination, against its last full cell

Paired on `designation`, by cost over revenue (`r` = new / old; below 1 is
better). Each destination's last full default cell is the one named; every
release between it and calc 1.48.0 is inside the comparison.

| destination | last full cell | winner then | winner now | bodies closing then / now | paired | `median(1 - r)` | better |
|---|---|---|---|---|---|---|---|
| `cislunar` | calc 1.46.0 | 2018 DT 4.9027x | 2018 DT 4.9024x | 1,397,657 / 795,944 | 795,944 | -58.8% | 1.4% |
| `lunar_surface` | calc 1.46.0 | 2018 DT 2.7266x | 2018 DT 2.7873x | 1,393,575 / 662,882 | 662,882 | -184.9% | 0.4% |
| `gto` | calc 1.34.0 | 2002 AT4 9.1012x | 2021 CX5 9.4187x | 1,399,484 / 861,487 | 859,505 | -72.8% | 2.1% |
| `mars_surface` | calc 1.26.0 | 2015 DS 1.0914x | 2005 QP87 1.2117x | 813,471 / 861,698 | 790,123 | -26.0% | 23.4% |
| `mars_orbit` | calc 1.26.0 | 350751 4.5908x | 350751 4.6076x | 872,321 / 919,646 | 864,001 | -10.0% | 42.2% |
| `geo` | calc 1.26.0 | 2016 GS2 6.8572x | 2021 CX5 6.9883x | 625,730 / 805,774 | 606,162 | -105.0% | 23.3% |
| `leo` | calc 1.26.0 | 2005 QP87 17.0106x | 2018 DT 17.4172x | 774,210 / 859,962 | 763,214 | -40.1% | 29.5% |
| `earth_surface` | calc 1.26.0 | 2018 DT 6,154.06x | 2014 YN 5,482.60x | 867,142 / 867,684 | 806,263 | -3.4% | 47.4% |

- **The winners barely move and the populations move a lot**: no winner by
  more than 11%, while the median body is worse at every destination, by 3%
  to 185%. A headline that reads "unchanged" here hides that.
- **Between calc 1.46.0 and 1.48.0 the bodies that stop closing are calc
  1.47.0's.** Its electric stage flies home instead of being left behind
  uncounted, and its sample kept 57 of 106 cislunar rows at a median 2.05x
  ([master v1.85.0](#master-v1850--calc-v1470)); the full cell keeps 57% of
  bodies at a paired median 1.59x. calc 1.48.0's cheaper dig moved its sample
  a median 0.98x the other way. `lunar_surface` loses 52% of its bodies on the
  same change. That attribution rests on the two release notes, not on a
  decomposition of these cells.
- **Against calc 1.26.0 and 1.34.0 every release since is inside the
  comparison** (from calc 1.26.0 that includes the overshoot repairs and
  the damped sizing loop, two catalog repins, the move to published price
  releases, the sixteen General_Research flags, the spacecost repins and
  calc 1.47.0), so those rows say how far the answer has moved, not why.

### Never-worse, at full scale

Every pair of cells at every destination, joined on `designation` (`r` = the
setting on over the setting off; a body closing only with the setting on is not
paired):

| destination | benef / raw, N = 1 | benef / raw, searched | searched / N = 1, raw | searched / N = 1, benef |
|---|---|---|---|---|
| `cislunar` | 781,995 paired, 0 worse, 60.0% | 781,995, 0, 58.7% | 781,995, 0, 45.4% | 795,944, 0, 42.1% |
| `lunar_surface` | 646,835, 0, 74.7% | 646,835, 0, 77.2% | 646,835, 0, 42.0% | 662,882, 0, 40.5% |
| `mars_orbit` | 917,723, 0, 53.3% | 917,723, 0, 54.2% | 917,723, 0, 38.7% | 919,646, 0, 37.8% |
| `mars_surface` | 861,650, 0, 79.7% | 861,650, 0, 79.7% | 861,650, 0, 30.2% | 861,698, 0, 28.6% |
| `geo` | 797,137, 0, 64.0% | 797,137, 0, 63.1% | 797,137, 0, 41.6% | 805,774, 0, 40.3% |
| `gto` | 855,943, 0, 74.0% | 855,943, 0, 72.6% | 855,943, 0, 42.4% | 861,487, **1**, 39.4% |
| `leo` | 855,952, 0, 61.3% | 855,952, 0, 59.9% | 855,952, 0, 44.2% | 859,962, 0, 39.8% |
| `earth_surface` | 861,289, 0, 91.6% | 861,289, 0, 92.0% | 861,289, 0, 37.5% | 867,684, 0, 42.3% |

Each cell gives bodies paired, bodies worse, and `median(1 - r)`. Beneficiation
is never worse on any body at any destination, with a maximum `r` of exactly
1.0 where it declines, and adds bodies that close only concentrated (48 at
`mars_surface` to 16,047 at `lunar_surface`). The programme search adds none,
as it cannot: N enters nothing in the mass cascade.

🚨  **One body is worse searched than at N = 1**: `gto`, beneficiated,
**2024 GY4**, 215.7444x searched against 215.7116x at N = 1 (`r` = 1.000152).
Both rows fly one mission. The searched row concentrates 1.97188x where the
N = 1 row concentrates 1.97120x, carries 15.5 kg less payload, and has the
**higher profit** (-$3,347.19M against -$3,347.54M) and the worse cost over
revenue. Nothing is profitable, so `selection_key` ranks by cost over revenue,
and a search reporting a worse value of the key it ranks by is the shape
CLAUDE.md names as optimising something other than what it reports. One body
of 861,487 at 0.015% moves no headline and no winner, but it is a defect
until shown otherwise; it is recorded here and not diagnosed. Both rows fly
New Glenn on xenon. `verify.py` check 5 joins at a 400-row cap, which could
not have seen a one-in-861,487 event.

### Not done

- `campaign/results.csv`, the run_queue ledger, has no rows for these cells:
  they ran under their own driver, not `run_cell.py`. The progress log above is
  their record.
- `campaign/FINDINGS.md` still describes the 2026-09 matrix.
- The worked calculation still does not model calc 1.47.0's electric units or
  entry-speed shield (CLAUDE.md, "Worked calculation and verification sheet"),
  so it reproduces none of this campaign's electric winners.
- `MEASURED_DEST_SECONDS`'s cislunar row and `MEASURED_CELL_SECONDS` agree
  because one campaign measured both; the next cislunar re-measurement moves
  only the second.

## master v1.87.1

**The shadow's verdict asks whether each path that ran was due to run, not
whether it ran.** An audit of the Rust build at master v1.87.0 (2026-11-23)
found two shadow runs that compared every call bit for bit, 0 mismatches,
and still printed VERDICT FAIL:

- with the pre-filter and the combo bound off (`--set
  prune_infeasible_combos=False --set prune_dominated_combos=False`) no
  solver call is made outside the evaluator, and the verdict required some;
  it now requires them only when either prune is on;
- at `earth_surface` no refinery flies (the net-price column is absent) and
  no market ceiling binds, so none of calc's cargo calls can reach
  `spacevalue_cargo_rs`, and the verdict required some. The shadow now
  counts the calls **due** to reach the crate from each call's own
  arguments (every capped sale; a knapsack hold only with a refinery,
  beneficiation and phases) and requires that exactly that many were
  answered by it, the Rust share above one half when any were, and names
  the crate as unexercised when none were.

The second is stricter than the old check where the crate runs (every due
call must be counted, not some), and the cargo-bypass plant now fails on
the count itself (0 answered of 206,701 due). Harness only; no stamp and no
number moves.

Measured 2026-11-23 on this host, Stage 1-3 outputs copied out of OneDrive:

| check | result |
|---|---|
| shadow, cislunar raw/search, both prunes off, 25 rows | 121,338 loops, 0 mismatches, 100% in Rust; 19,127 cargo calls due, all answered in Rust; PASS (FAIL before) |
| shadow, earth_surface benef/search, 20 rows | 90,965 loops, 0 mismatches, 100% in Rust; 61,861 outside calls, 0 mismatches; 0 cargo calls due; PASS (FAIL before) |
| shadow, mars_surface benef/search, 20 rows | 166,858 loops, 0 mismatches, 100% in Rust; 62,419 outside calls, 0 mismatches; 504,677 cargo calls due, all answered in Rust; PASS |
| `gate/gate_all.sh`, with the new verdict | 32 steps, 0 bad: every plant caught, every e2e catalog byte-identical |
| `verify.py baseline` under `ECONOMICSPACE_RUST=0`, then `check` with the variable unset (Rust) | ALL CHECKS PASSED |

## master v1.87.0

**Stage 4 runs its Rust paths by default wherever they are installed.** Since
master v1.77.0 `es_core` (solver, sizing loop, programme ladder) and
spacevalue's `spacevalue_cargo_rs` (knapsack) answered bit-identically to the
Python but only under `ECONOMICSPACE_RUST=1`. Now calc resolves the mode at
import:

| `ECONOMICSPACE_RUST` | Stage 4 runs |
|---|---|
| unset, empty or `auto` | Rust when both extensions are installed and `es_core`'s sizing-loop state matches this calc.py, otherwise Python |
| `1` | Rust, or refuses to start, naming what is missing or stale |
| `0` | Python |

A planted build is refused in every mode but `0`. calc writes the resolved
mode back to the variable, so pool workers inherit it rather than decide
again, and Stage 4 prints it (`Rust: on (...)`, `Rust: off: <why>`). The
stale-build check exists because a default that silently ran an old
`es_core` would fail mid-run (an input it does not know) or never; it
compares `SizingLoop.STATE_NAMES`, which is the one thing every loop port
since master v1.77.0 has changed, so a build older than its calc.py in some
other way is still caught only by the gate. The harnesses that meant Python
by unsetting the variable (`shadow_rust.py`, `bench_rust.py`,
`verify_rust.py`, `sample_profile.py`, `capture.py`, the Python legs of
`e2e_rust.py`) set `=0`. A host without the extensions (CI, a fresh clone)
runs Python as before and says so. No stamp and no number moves.

Measured 2026-11-23 on this host, cislunar, Stage 1-3 outputs copied out of
OneDrive:

| check | result |
|---|---|
| the mode resolved in a fresh interpreter, 15 cases (each value of the variable; `es_core` or `spacevalue_cargo_rs` missing; a stale and a planted `es_core`, simulated) | 15 as intended |
| Stage 4, benef/search, 150 rows, 2-worker pool, variable unset against `=0` | byte-identical (`f91fa1f69e6eb474`); unset ran every solver, loop, knapsack, ladder and cargo call in Rust |

## master v1.86.1

**The opt-in Rust sizing loop models `separate_ep_units`, so under the
defaults it runs again.** calc 1.47.0 (master v1.85.0) guarded the Rust loop
with `not separate_ep`, and with `separate_ep_units` on by default every
sizing loop in Rust mode ran in Python. `es_core`'s `SizingLoop` now ports
`_ep_units_kg` (two units or one shared stage, whichever costs less launch
mass, on the cascade's loads and, under `size_ep_on_flown_load`, on the
flown load), the carried return unit (`ep_system_kg * ep_ret_share`), and
hands `ep_ret_share` back as a 24th state entry, which calc's settle-up
reads. calc.py drops the guard and passes the two new inputs; its Python
path is unchanged, so no stamp and no number moves.

Measured 2026-11-23 on this host, cislunar, Stage 1-3 outputs copied out of
OneDrive (`rust/es_core/README.md` has the gate):

| check | result |
|---|---|
| shadow, benef/search, 40 rows | 257,597 loops, 0 mismatches, 100% answered in Rust (0% before) |
| shadow, benef/search, `size_ep_on_flown_load=True`, 8 rows | 137,270 loops, all on the flown load, 0 mismatches, 100% in Rust |
| shadow, raw/search, 60 rows | 21,990 loops, 0 mismatches, 100% in Rust |
| `planted_loop_defect` build | caught, 7,015 mismatches |
| e2e, benef/search, 150 rows, 1 worker | Python, Rust, Python byte-identical; whole Stage 4 1.42x (one run: a level, not this change's share) |

Not run: the rest of `gate/gate_all.sh` (solver replay, ladder and knapsack
plants, the check 8 guard, the pooled e2e), none of whose code moved, and
any destination but cislunar.

## master v1.86.0 / mineral_value v1.22.1 / transportation v1.28.0 / calc v1.48.0

**spacecost `v0.19.0`, spacevalue `v0.8.7`, and `prices-2026-11-20` built on
them.** Default numbers move, through Stage 3 only: the price release has the
same prices as `prices-2026-11-12`.

### Why

economicspace pinned spacecost v0.17.1 and spacevalue v0.7.1, so none of
spacecost 0.17.2 to 0.19.0 (data contracts 1.26.2 to 1.28.0) reached a number:
not the bottled-gas densities from the reference equations of state
(General_Research rc-816, rc-857 to rc-859), the excavation energy lowered to
5.7 Wh/kg with handling priced on its own at 24.2 (rc-027, which calc 1.47.0
already adds when the tables carry it), or the notes. As at master v1.75.0
the chain was three releases: spacevalue 0.8.7 on spacecost v0.19.0 (data
contract unchanged at 1.22.1), its `prices-2026-11-20` release from the same
`metals-2026-10-07` closes, and this repin.

### What changes

- **Stage 3, spacecost v0.17.1 to v0.19.0**: transportation's stamp is
  spacecost's contract, 1.28.0. Argon 0.3135, krypton 0.872, nitrogen 0.302
  and xenon 1.868 kg/L, with the tank fractions moving inversely; excavation
  5.7 Wh/kg where it was 200, and the new handling row; the rest is notes.
- **Stage 2, `prices-2026-11-20`, data contract 1.21.0 to 1.22.1**: every
  price, yield and value column of all eight tables equals
  `prices-2026-11-12`'s; `ref_price_source` and `notes` carry spacevalue
  0.8.x's wording, and the stamp moves. The release's tables equal a local
  build byte for byte.
- **Stage 4, calc 1.48.0, with only its stamp changed**: dig energy is now
  5.7 + 24.2 = 29.9 Wh/kg where it was 200.
- **The Rust prototype** links `spacevalue_cargo_core` at `v0.8.7`, whose
  crate is unchanged from v0.7.1 but for its README.
- **The worked calculation follows.** The spacecost v0.17.1 tables every row
  since master v1.75.0 read are frozen under `campaign/stage3/spacecost-0.17.1/`.
  They carry the same `catalog_date` as `spacecost-0.14.0/` (both are the
  `fuel-2026-10-17` snapshot), so a frozen set whose stamp
  `TRANSPORT_STAMP_IN_FORCE` lists is now dated by that day, where it had
  been dated by its own: a row from between the two repins would otherwise
  have read whichever set sorts last. The registers list
  `prices-2026-11-20` and stamp 1.28.0, and the derivation's dig energy adds
  the handling row when the tables carry it, as calc does.

### What was measured

| harness | result |
|---|---|
| `verify.py check`, all four cells, against the 1.85.0 baseline (`--tag 1.85.0`) | check 1 DIFFERS on all four, as a repin must; checks 2 to 8 pass (bounds 0 violations) |
| spacevalue at spacecost v0.19.0 | 184 passed, 6 skipped (the Rust binding); `metals-2026-10-07` rebuilt equals `prices-2026-11-12` in every price, yield and value column |
| the worked calculation on the default archived row (calc 1.26.0) | 90 quantities bit-exact |
| the worked calculation on the best rows of the four new cells | **DIFFER** on the electric stage, its return mass and what follows (24 to 41 of 94 quantities, at 1% to 3%), and `benef+search`'s best row and a one-way row refused: a known gap, not fixed here. The derivation has no code for calc 1.47.0's electric units (`separate_ep_units`, rc-246) or its entry-speed heat shield (rc-134), so it has not reproduced an electric row since master v1.85.0; `known_gap` now prints that on every such report, and CLAUDE.md, "Worked calculation and verification sheet", records it |
| `verify_docs.py`, `tree_check.py` | pass |

The new cells against the 1.85.0 baseline, row for row on `designation`, by
cost over revenue (new / old; below 1 is better):

| cell | rows | better | same | worse | median | range |
|---|---|---|---|---|---|---|
| `raw` | 193 | 184 | 0 | 9 | 0.9898 | 0.061 to 1.027 |
| `raw+search` | 193 | 184 | 0 | 9 | 0.9899 | 0.061 to 1.027 |
| `benef` | 73 | 69 | 0 | 4 | 0.9777 | 0.564 to 1.021 |
| `benef+search` | 73 | 72 | 0 | 1 | 0.9775 | 0.555 to 1.001 |

- **Most rows are 1% to 2% better**, from the cheaper dig. No row is
  profitable before or after. The best rows barely move: `raw+search`
  13.46 to 13.44, `benef+search` 11.51 to 11.38.
- **The largest moves are water-electric rows**, 2015 BM212 at 0.061x: the
  plant sized for 200 Wh/kg of digging is about $0.56B cheaper, and the
  mission hauls about 15 times the water. They still cost over 300 times
  their revenue.
- **Xenon rows are up to 2.7% worse**: 1.868 kg/L where it was 2.000 needs
  more tank.
- **Eight `raw` rows and five `benef` rows evaluate that did not** (raw 193
  to 201, benef 73 to 78); seven of the eight raw rows are water-electric.

## master v1.85.0 / calc v1.47.0

**Two of the owner's decisions on General_Research method candidates, and
default numbers move.** Measured on 120 rows on a stride, default cell
(`--preset full`, beneficiated, programme search on), pinned
`prices-2026-11-12`, against main (calc 1.46.0) on the same rows. A sample,
not a campaign result.

- **The heat shield scales with Earth entry speed** (rc-134,
  `scale_tps_with_entry_speed`, on). `heat_shield_frac_of_payload` = 0.15 is
  now the fraction at an 11 km/s entry, and an Earth entry at
  v_e = sqrt(v_inf^2 + v_esc^2) (125 km interface) carries
  0.15 x (v_e / 11)^1.107: Dec & Braun (AIAA 2006-780, Table 2) size one
  capsule's PICA at 8.324 cm for 11 km/s and 10.873 cm for 14 km/s, and at
  fixed geometry and material mass goes with thickness. Mars entries keep the
  flat 0.15. Rows report `tps_frac`. Measured with this change alone, at `earth_surface`, 107 of 120 rows
  evaluable before and after: the fraction runs 0.175 to 1.195, median
  0.194, at entry speeds of 12.6 to 71.7 km/s, median 13.9. 50 rows enter
  above 14 km/s, where the fit extrapolates, 10 above 16.5 and one, a
  near-retrograde arrival, at 72 km/s. Cost per kg 0.72x to 1.57x, median
  1.065x. Cislunar flies no shield and does not move.
- **No electric stage that burns on the way home is left behind** (rc-246,
  `separate_ep_units`, on; it supersedes `carry_ep_home`). Each sizing pass
  flies the cheaper, in launch mass, of two architectures: an outbound unit
  left at the body plus a smaller return unit that flies home, sharing
  `ep_target_thrust_yr` split as t ∝ sqrt(w m), or the one shared stage flown
  home. Rows report `ep_return_unit_kg`. Cislunar: **57 of the 106
  evaluable rows still close** (the shared stage flown home alone keeps 52,
  two units alone 59); against the one-way stage of calc 1.46.0, cost per kg
  1.04x to 1224x, median 2.05x. Against the shared stage flown home, on the
  52 rows both close, never worse: 16 cheaper (to 0.017x), the rest
  identical. 21 of the 56 electric rows fly two units. The two rows two units
  alone close and this does not are lost to the per-pass choice. Two units
  alone were measured first and cost a median 2.3x the shared stage's $/kg:
  with a high-Isp return a kilogram flown home costs little more than one left
  behind, and a second array, PPU and thruster set outweighs it. The
  one-way stage of earlier releases flew home a stage it did not count, so
  the 49 rows it closed and this does not were never physical.
- **Dig energy adds Module 3's handling row** when the Stage 3 tables carry
  it (spacecost data contract 1.28.0, rc-027: excavation 5.7 Wh/kg plus
  handling 24.2, where 200 was one row). The pinned spacecost v0.17.1 has no
  such row, so with the 0.0 default nothing moves until a repin.
- The opt-in Rust sizing loop does not model `separate_ep_units`; with both
  on, the loop runs in Python and the solver in Rust. (Ported at
  [master v1.86.1](#master-v1861).)
- **The worked calculation was not updated with it**, and does not model
  `separate_ep_units` or the entry-speed shield: it reproduces no electric
  or scaled-shield row from this release on. Found at master v1.86.0, which
  records it as a known gap (`known_gap`, CLAUDE.md).

## master v1.84.2

**Every Stage 4 build records the git commit it ran from** (General_Research
rc-777). CITATIONS.md section 8 names the commit beside `pipeline_version` and
`catalog_date` as what makes a quoted result reproducible, and only the latter
two were written. `build_profitability_catalog` now writes
`profitability_catalog.manifest.json` beside the CSV, GUI or not: both stamps,
the commit, whether tracked files differed from it, and the CSV's row count and
sha256. `ui_run_config.json` gains the same commit under `source`. The CSV is
unchanged; no number moves.

## master v1.84.1

**`default_rotation_period_h`'s 10.222 h is a historical prior** (General_Research
rc-579). The 2026-08-08 median names no release or filter; the pinned
data-2026-11-13 release's 46,159 measured periods have a median of 8.068 h. The
comment says so and scopes the fallback to bodies whose period is missing,
and the worksheet no longer calls it the catalog median. calc.py parses to
an identical AST; no number moves.

## master v1.84.0

**`campaign/stage2/PROVENANCE.md`, mirroring Stage 3's, for nine General_Research
citation candidates.** No frozen CSV byte, stamp or number moves.

A Stage 2 row's notes describe the mineral and its price source is one
catch-all label, so its other columns had nothing to cite. The new file
records what each value is and what its comparators do and do not support:
refining energy (rc-634), in-space processing cost (rc-642), density (rc-639,
rc-640), terrestrial price (rc-643), cislunar utility (rc-638) and the
cislunar, Mars-surface and Mars-orbit market ceilings (rc-636, rc-653,
rc-655).

The worksheet prints the entry beside any Stage 2 input whose row carries the
recorded value (`stage2_limits` in `campaign/verification_sheet.py`), keyed on
the value so a moved number loses its sentence, and on the destination for
the market ceilings. The text sits in a 'now' span, which part 18 strips, so
every NEED BACKING flag stands: the default cell flags exactly what it did.

## master v1.83.0

**Three General_Research citation candidates.** No frozen CSV byte, stamp or
number moves.

- The propellant tank recurring cost in the top-level and 0.4.0 to 0.10.0
  sets is an engineering estimate: its Centaur III and RL10 anchors and the
  tank-only allocation have no source. `campaign/stage3/PROVENANCE.md` says
  so, and the worksheet prints it beside `c_tank`, because the installed
  spacecost 0.17.1's row predates spacecost's own fix. The worksheet's flag
  is unchanged: part 18 does not read a correction as backing (rc-825).
- CITATIONS.md gains CODATA 2018 (Tiesinga et al. 2021) for `_G_SI` and USGS
  OFR 2017-1041 (Keszthelyi et al.) for the `max_mining_fraction` comment
  (rc-850, rc-851).

## master v1.82.0

**Two more General_Research corrections in `campaign/stage3/PROVENANCE.md`.**
No frozen CSV byte, stamp or number moves.

- Ariane 6 (A64) in the 0.4.0 to 0.14.0 sets: the €115M is a target in 2014
  economic conditions, not a 2018 estimate, and the ESA overview the early
  notes credit states payloads only (rc-700).
- The dark fraction's 0.50 has Stubbs & Wang's Vesta tropical comparator, and
  its range no source; this also covers the top-level 1.15.0 row (rc-811).

## master v1.81.0

**Twenty-three General_Research citation candidates, applied to the verification
worksheet's citation text, three code comments and
`campaign/stage3/PROVENANCE.md`.** No value, stamp or output number moves; the
worksheet's own checks pass on the live best case and on
`cislunar__raw__search-off`, and the self-test passes.

- The delivery chain's tug Isp and the tug and lander dry fractions say what
  spacecost's comments say they are: analogues (RL10B-2, ICPS, Apollo LM-4),
  not sources for a generic stage (rc-582).
- A chain leg spacecost flies as the sum of two delta-v rows, lunar_surface's
  TLI + LOI, is cited to both rows with the sum printed, where it fell back to
  the chain's name (rc-697).
- The tug propellant price a run reads off a frozen table names that table and
  row, and says its note names no contract (rc-626).
- An unmeasured M-class body's albedo and density say what the class fallbacks
  are, beside their comparators (rc-386, rc-632).
- The cruise-time fit is called a scenario prior, as `worked_calculation.py`
  calls it, and its half-year floor per leg a separate judgement with no
  source, binding below 2,174 m/s (rc-637, rc-534).
- The outbound and return delta-v floors quote calc's own comment that they
  have no source (rc-692, rc-633); the deorbit burn says it is a scenario
  (rc-599, also in calc's comment).
- A utility factor's citation names the map it came from in the installed
  spacevalue, the destination override or the base map (rc-696); the absorption
  ceiling says its two depot factors are allocations (rc-726).
- Part 18 recognises the Sibanye-Stillwater report the concentration cap's
  comment names (rc-635): the one input whose backing changes, from NEED
  BACKING to a named comparator.
- `nre_amortization_missions` and `DEFAULT_FAIRING_VOLUME_M3` say in their
  comments that N = 1 and 100 m3 are scenarios (rc-647, rc-597).
- The footer prints the commit the page was built from (rc-782).
- PROVENANCE.md gains the rows that are the same in every frozen set: five
  electric-propulsion rows (rc-656, 657, 659, 660, 661), the hydrolox, krypton
  and FEEP prices (rc-626, 630; FEEP is still open as rc-651) and three power
  rows (rc-627).

## master v1.80.0

**The verification worksheet quotes, beside any row it reads from a frozen
Stage 3 set, the installed spacecost release's row of the same name**
(`since_frozen` in `campaign/verification_sheet.py`). The frozen row's value and
note are still what the page computes with and cites; the current row is
quoted in its own span for its scope and limits, and part 18 does not read it,
so no frozen value is credited with a source its own row never named. That is
the worksheet half of the owner's decision on frozen copies; the other half is
nine more entries in `campaign/stage3/PROVENANCE.md`, for the 0.5.0 set and the
top-level 1.15.0 operational-costs table.

No stamp and no number moves. `verification_sheet.py --check` passes on the
default 2018 DT page (32 frozen rows now quote their current counterpart;
backing counts unchanged at 40 sourced and 84 needing backing),
`cislunar__raw__search-off` and `mars_orbit__raw__search-off`, and
`--self-test` passes.

- Krypton (Hall), rig salvage, depot handover, power system, volatile
  containment, the mining reliability rows and beneficiation energy in
  `spacecost-0.5.0/` (rc-584, rc-624, rc-625, rc-629, rc-631, rc-645, rc-646,
  rc-684); launch vehicle reliability in the top-level 1.15.0 table (rc-652).

## master v1.79.0

**Twenty-four General_Research candidates on the frozen Stage 3 tables, in a
provenance file.** `campaign/stage3/PROVENANCE.md` records, row by row, where a
frozen row's note overstates its source or a value is a scenario, beside the
current spacecost treatment. The frozen CSVs are history and keep their bytes,
so every archived cell still reproduces; no stamp and no number moves. This is
the owner's chosen treatment for candidates that ask to carry current notes
into a frozen copy.

- `spacecost-0.4.0/operational_costs.csv`: mining payload, EP system and energy
  storage (rc-727, rc-728, rc-729).
- `spacecost-0.10.0/`: Long March 8A's GTO and HTP's price (rc-704, rc-705).
- `spacecost-0.14.0/launch_vehicles.csv`: Long March 8A, 5, 4C, 2C, 12 and 2D,
  Vega C and Proton-M (rc-707 to rc-712, rc-721, rc-723, rc-725).
- `spacecost-0.14.0/operational_costs.csv`: upper stage and tank, return
  capsule, mining payload, surface lander, FAA Part 450, depot handover and
  power system (rc-730 to rc-735, rc-738).
- `spacecost-0.14.0/propellants.csv`: HTP and MPD (rc-706, rc-775); and the
  top-level `launch_vehicles.csv` Vega C (rc-722).

## master v1.78.0

**Eight General_Research citation candidates, in comments, worksheet text and
CITATIONS only.** Every value stays. No module's `pipeline_version` moves.
Ignoring docstrings, the syntax trees of `modules/calc.py` and
`campaign/worked_calculation.py` are identical to v1.77.0's, so no number can
move. The verification worksheet's text changes, and `--check` passes on each
page measured: inputs needing backing fall 85 to 84 on the default 2018 DT
page, 50 to 45 on `mars_orbit__raw__search-off` and 51 to 48 on
`geo__raw__search-off`.

- `R_GEO_KM`: NASA-STD-8719.14C's 35,786 km nominal GEO altitude plus IERS
  2010's 6,378.1366 km equatorial radius, 42,164.1366 km rounded; a nominal
  radius, not a dynamical one (rc-600).
- `_COS_ECLIPTIC_TILT`: 23.44 deg is IERS 2010's J2000.0 obliquity, 23.4392794
  deg, rounded; arrival in the ecliptic is the nominal assumption (rc-601).
- `A_MARS_AU`: 1.523679 AU is JPL TR 32-77's 1950.0-epoch mean element
  exactly; NSSDCA's J2000 element is 1.52366231 AU, and the 1950.0 figure is
  kept (rc-603).
- `MU_MARS_KM3_S2`: JPL's MAR097 planetary GM, 42,828.37362, to two decimals;
  DE440's Mars-system GM would round to .38 (rc-654).
- The 1-sol Mars orbit radii: DRA 5.0's 250 x 33,793 km over NSSDCA's 3,396.2
  km equatorial radius (rc-693).
- `R_LEO_KM`: the worksheet now names the IERS radius and the SLS tables'
  200 km LEO, which calc's comment already did (rc-356).
- CITATIONS.md adds Orloff's *Apollo by the Numbers* (rc-786) and Kleinhenz &
  Paz 2017 (rc-784), and the sources above.

## master v1.77.0

**Stage 4 can run its hottest paths in Rust, opt-in, and gives the same
bytes.** With `ECONOMICSPACE_RUST=1`, calc swaps in `es_core` (this repo's
`rust/es_core/`, a PyO3 extension) for the payload solver
(`max_return_payload_kg`), the sizing loop and the programme ladder of
`_evaluate_combo_at_ratio`, and spacevalue's `spacevalue_cargo_rs` for the
payload knapsack and the capped sale. Unset, which is the default, runs the
Python path. No module's `pipeline_version` moves: neither mode moves a number,
and that is measured, not argued (below).

### What changes here

- **calc**, both modes: `payload_mix` is formatted for the winning candidate
  only, and Stage 4 prints a fallback counter per Rust component at its end
  (summed over workers), WARNs on a component that ran entirely in Python,
  and raises on a ladder self-check mismatch. In Rust mode calc refuses to
  import if either extension is missing or is a planted-defect build, and
  names `requirements-rust.txt`.
- **spacevalue repinned `v0.7.0` to `v0.7.1`** in the five places CLAUDE.md
  lists. 0.7.1 ships the knapsack's Rust copy and its binding from the tag
  and changes no Python code path, so mineral_value and calc stay put and
  `prices-2026-11-12` is unchanged.
- **`requirements-rust.txt`**, opt-in and never auto-installed (it needs a
  Rust toolchain and maturin): the binding from the `v0.7.1` tag, and
  `./rust/es_core`, which links `spacevalue_cargo_core` by the same tag.
- **`verify.py` check 8** audits Rust mode through a rung hook
  (`calc._ES_LADDER_HOOK`) where it used to refuse it. **`verify_docs.py`
  check 7** holds the Rust pins to the Python one (`rust_pin_findings`): the
  spacevalue tag in `requirements.txt`, the binding's ref and `Cargo.toml`'s
  tag must be one ref.
- **The gate**, `rust/es_core/gate/gate_all.sh`, 32 steps with their plants:
  solver replay and fuzz, the loop, ladder and knapsack shadows, e2e
  catalogs, verify.py in both modes. It reads the gitignored Stage 1-3
  outputs and runs about 75 minutes, so it is a desktop step before a merge,
  not CI; spacevalue's CI covers the knapsack's Rust copy.
- The port's design, its bit-identity contract (`exp` and `log` taken from
  the host's C runtime, Python's association kept), its measurements and its
  plants are in [rust/es_core/README.md](rust/es_core/README.md); the order
  of work that closed it is [HANDOFF.md](rust/es_core/HANDOFF.md).

### Verified

| harness | result |
|---|---|
| `verify.py check` against a `main` baseline, Python mode | every check passes (in full at `1a040af`, `--skip prune parallel` at `87d3575`); the four cell hashes MATCH (`53b7aa2e987ae8c5`, `3ab1013489eb949f`, `0bf60835f283d92a`, `42e9f43b76d344db`) |
| `verify.py check --skip prune`, Rust mode | exit 0, the same four hashes, check 8 auditing the Rust ladder with its planted floor caught |
| the gate | 32 of 32 at cislunar on `DESKTOP-PJS73RO`, whose e2e hashes equal the first host's; 29 of 29 at `geo` and `mars_surface` before the last three steps were added; every plant caught |
| **the full cislunar default cell, Rust mode** | **IDENTICAL** to calc 1.46.0's Python archive: 1,397,657 rows, 151 shared columns compared as the bytes written, provenance dropped. Archived suffixed, as `cislunar__benef__search-on__calc-1.46.0__rust-b7b7591.csv.gz` |
| `verify_docs.py`, `tree_check.py`, `platform_check.py` | pass; platform unchanged |

### Measured and not

- That cell took 13.3 h in Rust mode against the Python cell's 30.4 h, but
  the two ran in separate sessions five days apart, so the ratio is of two
  sessions ([THE SAMPLING RULE](LESSONS.md#the-sampling-rule)). The paired
  measurements are the prototype README's; `MEASURED_CELL_SECONDS` stays the
  Python cell's.
- Not measured: a full cell at any destination but cislunar, and Rust mode on
  another host than the two that built it. `flown_load` sizing is exercised
  only by a shadow with `size_ep_on_flown_load=True`.
- The ladder's Rust copy of `_mission_cost_tail` is a second copy of a cost
  model releases change: a calc release touching the tail, the prologue
  tuple or the rung bound re-runs the gate, or Rust mode falls back (the
  self-check) or differs off-sample.

## master v1.76.0 / catalog v1.11.0

**Stage 1 repins to `data-2026-11-13`, AsteroidCatalog's data contract
1.11.0.** No code here changed. The catalog under every stage did, and on
the bodies both releases carry it moved 1,130 of 1,575,889 (0.07%), almost
all by JPL's routine refits. Every number below is a sample.

### What moved upstream

- **AsteroidCatalog 0.13.0, data contract 1.11.0**, thirteen General_Research
  candidates; 0.13.1 and 0.13.2 changed comments only. `data-2026-11-13` is
  the first release built at it, published by the gated workflow from
  `a2c527c` (package 0.13.2) on 2026-11-13. Designations are read by their
  grammar before a leading number (rc-268); a measured value keeps its own
  row's sigma and provenance (rc-258, rc-257); an orbit is taken whole from
  one source, with its epoch and the source's timescale label (rc-269,
  rc-270); NEOWISE fits are pooled once, from the raw fits (rc-259);
  `min_diameter_km` judges the final diameter (rc-271); non-finite source
  values are refused (rc-260).
- **Schema**: two columns added, `orbit_provider` and
  `element_epoch_timescale`; none removed, and the shared columns keep their
  order. The manifest's `rejected_rows` now counts bodies (275), not lines of
  the per-reason log (3). Nothing here reads any of the three. No provenance
  label is new.
- **Against `data-2026-10-21b`, on the columns Stage 4 reads**, matched on
  designation: 4,436 bodies added, none dropped, and of the 1,575,889 in both:
  orbital elements moved on about 1,100 (median relative change in `a`
  3e-10), H on 199, and with it the diameter (median 0.9%) and mass (median
  2.7%) sized from it. One body changed type: **2012 GB40**, a three-observation
  object JPL re-solved, went from a = 2.07 AU, i = 28.4 deg to a = 2.65 AU,
  i = 35.3 deg, and its orbit-inferred type from S to C. Every orbit is JPL's
  except one, which SsODNet now supplies whole.

### What changes here

- `CatalogConfig.catalog_release` `data-2026-10-21b` to `data-2026-11-13`,
  and `pipeline_version` `1.10.0` to `1.11.0`, together.
- `verify_stage1.py` gains the census for `("1.11.0", "2026-11-13")`: 1.10.0's
  counts plus the 4,436 bodies JPL added, every one sized
  `derived_h_orbit_albedo` and typed `albedo_assumed` (3,311) or `orbit`
  (1,125). Planting one wrong count turns it red.
- Stage 2 and Stage 3 are not re-run; mineral_value 1.21.0, transportation
  1.26.1 and calc 1.46.0 are unchanged. The Stage 1 files before the repin are
  backed up under `asteroid_pipeline/_inputs_backup_2026-11-13_pre-v1.76.0/`;
  `data-2026-10-21b` stays downloadable at its tag.

### Measured (samples, not cells)

`verify.py`'s cells stride over the catalog, so 4,436 added rows give them
different bodies (the 1.75.0 and 1.76.0 baselines share 2 or 3), and they
cannot measure a catalog repin. Instead the same bodies were cut from both
catalogs and run through the four cells at cislunar on this checkout, so the
catalog is the only input that differs.

| cut | cells | result |
|---|---|---|
| every 1,570th body with a mass, 1,004 bodies (none of their inputs moved) | all four | bit-identical, 890 evaluable rows each, 151 of 151 columns |
| the 1,130 bodies whose inputs moved | all four | 1,089 evaluable on `data-2026-10-21b`, 1,088 on `data-2026-11-13`: 2012 GB40 no longer closes a mission on its new orbit |

On the 1,088 movers, cost over revenue, new / old, `r - 1` (negative is
better):

| cell | better | worse | median | 10th to 90th percentile | over 1% | range | best row |
|---|---|---|---|---|---|---|---|
| `raw` | 562 | 526 | -1.6e-12 | -1.8e-5 to 4.5e-6 | 11 | -11.1% to +1.3% | 2018 LQ2 9.6698x, unchanged |
| `raw+search` | 562 | 526 | -1.9e-12 | -1.3e-5 to 4.3e-6 | 10 | -11.0% to +1.1% | 2018 LQ2 7.3805x, unchanged |
| `benef` | 561 | 527 | -1.5e-12 | -9.9e-6 to 4.3e-6 | 8 | -12.3% to +1.8% | 2018 LQ2 8.1997x, unchanged |
| `benef+search` | 558 | 530 | -1.4e-12 | -6.4e-6 to 4.1e-6 | 9 | -12.0% to +4.6% | 499582 5.8574x, unchanged |

- **A refit orbit moves a mission by parts per million**. The 193 evaluable
  bodies whose H moved, which resizes them, move a median 0.016% to 0.035%, and
  all but one of the movers over 1% are among them: 2022 WY7 moves 1.3% to
  1.7% on an orbit refit alone. 2026 RL96 improves most (about 12%), 2026 UA1
  worsens most (4.6%, `benef+search`).
- The full-catalog figures README quotes predate this release and are not
  re-run; at this pin they are dated by these bodies and the 4,436 new ones,
  none of which any sample here measured.

These are samples; [THE SAMPLING RULE](LESSONS.md#the-sampling-rule) applies.

### Verified

| harness | result |
|---|---|
| AsteroidCatalog publish workflow | every release gate passed (row floors, per-source floors, stamps, shrink against `data-2026-10-21b`, physical limits) |
| Stage 1 install | 2,413,743,360 B as the manifest says; 1,580,325 rows x 104 columns, in 2 min 49 s |
| `verify_stage1.py` | 4 checks, 0 wrong, census reproduces; a planted wrong count reports NOT VERIFIED |
| `verify.py invariants`, the new catalog | checks 4 to 8 pass: mass ledger 0 kg on all four cells, never-worse 0 worse on all three pairings (355 pairs each), Stage 2 tables identical (59 rows) and 34/34 phases resolve to a market, the cap beat unbounded on 0 pairs, bounds 0 violations with every planted floor caught |
| the worked calculation on the default archived row (calc 1.26.0) and on 2026 RL96 from the moved-body `raw+search` cut | 90 of 90 bit-exact; 94 quantities, 0 differ; both audits clean |
| `verify_docs.py` | every check |

### What did not change

- mineral_value `1.21.0`, transportation `1.26.1`, calc `1.46.0`: no Stage 2,
  3 or 4 computation moved. A run at this pin is not comparable with one at
  `data-2026-10-21b` without saying so.

## master v1.75.0 / mineral_value v1.21.0 / transportation v1.26.1 / calc v1.46.0

**spacecost `v0.17.1` and spacevalue `v0.7.0`, with the price release built
on them.** Every default number moves. Stage 2 installs `prices-2026-11-12`,
priced from the same five COMEX and NYMEX closes as `prices-2026-10-07`, so
what moved is the two packages' models, not a market.

### Why

spacecost had released 0.15.0 to 0.17.1 (data contracts 1.24.0 to 1.26.1) and
spacevalue 0.3.0 to 0.6.2 (contracts 1.18.0 to 1.20.0) since the pins here,
and spacevalue's last price release was still built on spacecost v0.14.0.
spacecost cannot be repinned alone: Stage 2's delivery prices come from
`spacecost.delivery` through spacevalue, so a Stage 3 on 0.17.1 beside a
Stage 2 priced on 0.14.0 would fly one set of chains and sell against
another. The chain was therefore three releases: spacevalue 0.7.0 on spacecost
v0.17.1 (contract 1.21.0), its `prices-2026-11-12` release, and this repin.

### What changes

- **Stage 3, spacecost v0.14.0 to v0.17.1** (its CHANGELOG.md has each row):
  costs restated in 2026 dollars, LOX at DLA's price, booster recovery charged
  once per batch, the Henry Hub quote read as gross heat, and revised
  propulsion, launch-vehicle, DSN and body rows. Transportation's stamp is
  spacecost's contract, 1.26.1.
- **Stage 2, `prices-2026-11-12`** (spacevalue's CHANGELOG.md has contracts
  1.18.0 to 1.21.0): reference prices re-reviewed on one date, world
  production revised, the delivery chains' LOX and recovery from spacecost
  0.17.1, and **one market per in-space demand class**, named by the new
  column `market_id`. Delivered cost per kg: cislunar $7,237, lunar surface
  $48,227, Mars orbit $9,154, Mars surface $186,307 (MODEL.md's destination
  table).
- **Stage 4, calc 1.46.0, with no line of `modules/calc.py` changed.** It
  imports `spacevalue.cargo` from v0.7.0, which keys a hold's market ceilings
  by `market_id`: the commodities of one in-space class share one allowance,
  given to the dearer phase first, where each had held a copy of it. A table
  without the column keeps a market per name.
- **`verify.py` check 6 reads `market_id`.** It refused the four pooled
  markets as an "alias that points at no market", since it knew only row
  names. A key is now a market when a row is named for it or rows name it in
  `market_id`, and the check fails when the rows of one market carry
  different ceilings, which `phase_market_kg` could not tell apart.
- **The worked calculation follows.** It pools by `market_id` and grants a
  pooled allowance in price order, as `_capped_sale_value` does. It picks the
  tables a row's run could read by the date each price release and Stage 3
  stamp came into force (`PRICE_RELEASE_IN_FORCE`,
  `TRANSPORT_STAMP_IN_FORCE`): `prices-2026-11-12` re-prices the same
  snapshot, so a table's own date no longer separates the two releases. The
  Stage 3 tables every earlier row read are frozen under
  `campaign/stage3/spacecost-0.14.0/`. A Stage 2 table stamped before 1.21.0
  is priced at spacecost's tug propellant before v0.16.0.

### What was measured

| harness | result |
|---|---|
| `verify.py check`, all eight, against the 1.74.0 baseline (`--tag 1.74.0`) | check 1 DIFFERS on all four cells, as a repin must; checks 2 to 5, 7 and 8 pass; check 6 failed on the four pooled markets, and passes with the fix above |
| check 6's market test, fed a key nothing names and a pooled market with one row's ceiling moved by 1 kg/yr | fails on each; the old test refused the clean table |
| the worked calculation on every fourth row of the four new cells | 246 of 246 rows reproduced, after the two pooling fixes above; the best `raw+search` row differed on 6 quantities before them (the hold sold whole at full price) and on 5 by 1.2e-6 with pooling but not price order |
| page audit and verification sheet `--check` on the best `raw+search` row, where the pooled `in-space shielding` allowance binds three phases, and the best `benef+search` row | complete, and every substitution matched |
| the worked calculation on the default archived row (calc 1.26.0), after the changes | 90 quantities bit-exact; audit clean |
| `verify_docs.py` | all checks pass |

The new cells against the 1.74.0 baseline, row for row on `designation`, by
cost over revenue (new / old; below 1 is better):

| cell | rows | better | same | worse | median | range |
|---|---|---|---|---|---|---|
| `raw` | 356 | 0 | 0 | 356 | 1.0914 | 1.040 to 1.137 |
| `raw+search` | 356 | 0 | 0 | 356 | 1.0599 | 1.015 to 1.199 |
| `benef` | 136 | 0 | 0 | 136 | 1.0975 | 1.040 to 1.107 |
| `benef+search` | 136 | 0 | 0 | 136 | 1.0598 | 1.017 to 1.107 |

- **Every row is worse, by a median 6% to 10%.** No row is profitable before
  or after, and each cell keeps its top ten by cost over revenue.
- **The best rows**: `raw+search` 2016 TK, 12.67 to 14.72; `benef+search`
  2019 SF4, 10.54 to 11.37.

### Measured and not

- **The move is not split between its causes.** spacecost's tables,
  spacevalue's prices and the pooled ceilings all land at once; the table
  says what they do together.
- **README's full-catalog numbers predate this release.** No campaign cell
  was re-run.
- **`MEASURED_CELL_SECONDS` is not re-measured.**
- **The cells verify.py builds are priced for cislunar**, so nothing here
  measures another destination.

## master v1.74.0

**Six General_Research citation candidates, in comments only.** Every value
stays, and each comment now says whether the value is a scenario. No module's
`pipeline_version` moves. Ignoring docstrings, the syntax trees of
`modules/calc.py` and `campaign/worked_calculation.py` are identical to
v1.73.0's, so no number can move.

- `return_structure_frac_of_payload`: Orbital gives Cygnus's cargo module
  alone 1,677 kg dry for 2,000 kg of payload and 1,995 kg for 2,700 kg
  (structure 0.84 and 0.74 of payload). The unsourced ~1,500 kg and 0.40 are
  gone. 0.15 stays an engineering estimate for an ore carrier (rc-423).
- `TAU_CRUISE_FIT_YR_PER_M_S`: the fit's cases are spacecost's 4,500, 6,500
  and 8,500 m/s durations. No residual is recorded, so it is a scenario prior.
  The 0.5-yr floor per leg is a separate judgement (rc-463).
- `surplus_price_fraction`: a scenario dial with no price-response evidence
  behind it (rc-465).
- `max_mining_fraction`: a no-depletion ceiling, not a recoverable-reserve
  claim (rc-491).
- `nre_recurring_overlap_fraction`: spacecost says the recurring bracket has
  no registered source, so the "regressions fitted to total program cost"
  reason is conditional, and 0.30 is a scenario (rc-518).
- `aerocapture_dv_savings_m_s`: a generic fallback scenario with no trajectory
  behind it (rc-519).

## master v1.73.0 / calc v1.45.0

**Sixteen General_Research method flags become the default.** Every default
number can move. Setting the sixteen back to `False` reproduces calc 1.44.0
bit for bit. Nothing here repins a package.

### Why

Calc 1.36.0 to 1.39.0 added nineteen method changes from General_Research
candidates, each behind a flag that was off. Each one corrects a cost or a
constraint the model left out, and each was measured on its own when it
landed. Left off, the default run kept the omissions. Sixteen are now on.

### What changes

- **On by default**, with the candidate each answers:

  | flag | candidate | what it does |
  |---|---|---|
  | `model_raw_excavation_power` | rc-280 | a raw cargo's dig charges the array |
  | `offer_both_apsides` | rc-266 | both apsides reach the mission search |
  | `model_rig_calendar_cadence` | rc-239 | the rig ages while it waits on windows |
  | `reclose_volume_capped_hold` | rc-253 | a hold clipped to the fairing is solved again |
  | `model_market_wave_clock` | rc-287 | the market window ends where the cost calendar's last wave sells |
  | `model_body_resource_budget` | rc-245 | a programme cannot dig more than the body holds |
  | `model_isru_feed_budget` | rc-241 | ore feed and fuel feed share one budget |
  | `refit_rtg_ceiling` | rc-281 | a plant over the radioisotope ceiling is refit, not refused |
  | `search_concentration_past_purity` | rc-265 | under ceilings the concentration search runs past the purity bound |
  | `relax_oscillating_sizing` | rc-282 | an unsettled sizing loop is also solved at half steps |
  | `gate_surface_escape` | rc-289 | a return that cannot leave the surface is withdrawn |
  | `model_cargo_volume` | rc-285 | a concentrate must fit at its own phases' densities |
  | `model_launch_liquid_volume` | rc-288 | propellant loaded on Earth must fit the fairing |
  | `model_return_coast_boiloff` | rc-284 | return fuel boils off through the cruise |
  | `model_repeat_manifest` | rc-248 | repeat flights leave the rig behind |
  | `price_engineered_hold` | rc-252 | a capped market buys the hold that was loaded |

- **Three stay off.** `model_rated_array_cost` (rc-091) moves the headline and
  gets a release of its own. `size_ep_on_flown_load` (rc-244) needs its own
  pre-filter bound first. `carry_ep_home` (rc-246) models one shared stage,
  and separate units are not built.
- **The pre-filter's cost floor takes the repeat manifest.** With repeat
  flights leaving the rig behind, the floor could no longer charge a whole rig
  per flight, and charging none left `verify.py` check 8 unable to fail on the
  two fixed-programme cells. The floor now charges the least share of the rig
  a programme's flights can carry, F / N: `ceil(N / cap) / N` for a fixed
  programme, `1 / cap` for a searched one, and all of it for a single
  mission. It is still a lower bound, and no row moves for it.
- **`search_concentration_past_purity` also searches under `unbounded`.**
  It searched the ratios past the purity bound only under `capacity_cap`, so
  a capped run searched a wider range than the unbounded one and beat it,
  which `verify.py` check 7 forbids. Both now search the same range. A
  default run is `capacity_cap` and does not move for this.
- **`verify.py`'s `RESET_FIELDS`** names all nineteen flags, so a baseline
  build holds them at the baseline's defaults.
- **The worked calculation, its page and the verification sheet derive the
  new defaults.** They settle a flag with no column of its own off the row's
  calc stamp: before 1.45.0 it was off, and from 1.45.0 the live config is
  read. Eleven of the sixteen change a derivation and are implemented:
  excavation power on a raw mission, the calendar cadence, the repeat
  manifest (cost lines and the propellant-price recovery), the wave clock,
  the engineered hold, cargo volume, the body budget, the ISRU feed budget
  and its refit, the search past purity, the plant-ceiling refit, and the
  relaxed loop. The sheet also now prices an electric stage's array at the
  solar rate on a radioisotope row, as the model does; it had cited the
  radioisotope rate there.

### What was measured

| harness | result |
|---|---|
| `verify.py check`, all eight, against the 1.43.0 baseline (`--tag 1.71.0`) | check 1 DIFFERS on all four cells, as it must with defaults moved; checks 2 to 8 pass |
| the four cells with the sixteen flags set to `False`, against calc 1.44.0 | bit-identical, 151 of 151 columns each |
| check 8 on the two fixed-programme cells, before and after the cost floor took the rig share | planted x1.6 floor caught on 0 rungs before (the check could not fail); on 186 rungs of `raw` and 1,213 of `benef` after, 0 violations |
| check 7 on `benef+search` (356 pairs), before and after the unbounded market searched past purity | capped beat unbounded on 182 pairs, by up to 1.37x, before; on 0 after |
| the worked calculation on every fourth row of all four new-default cells | 246 of 246 rows reproduced |
| page audit and verification sheet `--check` on the best `raw` and `benef+search` rows, a plant-ceiling refit row and a relaxed, feed-budget row | complete, and every substitution matched |
| `verify_docs.py` | all checks pass |

New defaults against old, row for row on `designation`, by cost over
revenue (new / old; below 1 is better):

| cell | rows | better | same | worse | median | range | time |
|---|---|---|---|---|---|---|---|
| `raw` | 356 | 25 | 0 | 331 | 1.0164 | 0.798 to 1.0338 | 1.21x |
| `raw+search` | 356 | 70 | 0 | 286 | 1.0033 | 0.645 to 1.077 | 1.07x |
| `benef` | 136 | 98 | 38 | 0 | 0.9695 | | 1.83x |
| `benef+search` | 136 | 134 | 0 | 2 | 0.9777 | up to 1.0060 | 2.11x |

- **The raw cells get worse because of one flag.** `model_raw_excavation_power`
  alone moves all 356 `raw` rows, by a median 1.67% and at most 3.4%: a cost
  that was missing.
- **The top ten by cost over revenue** keep 10 of 10 on `raw`, `benef` and
  `benef+search`, and 7 of 10 on `raw+search`.

### Measured and not

- **The release was asked for as "the fourteen".** Sixteen flags were listed
  and sixteen were flipped.
- **`MEASURED_CELL_SECONDS` is not re-measured.** The runtime multiples
  `master.py` prints at start-up are from calc 1.22.0, and the new defaults
  cost 1.07x to 2.11x more on these samples.
- **No campaign was re-run.** README's current numbers are from runs made on
  earlier defaults; CLAUDE.md's "Defaults that moved" says how to reproduce
  them.
- **Five of the sixteen have no derivation of their own in the worked
  calculation**: `offer_both_apsides`, `reclose_volume_capped_hold`,
  `gate_surface_escape`, `model_launch_liquid_volume` and
  `model_return_coast_boiloff`. No sampled row needed one: the 246 rows above all reproduce.
- **The unbounded market does better past the purity bound**, which the
  bound's own argument says it should not: a hold of pure best phase has
  nothing better to load. Why was not traced. The search now covers the
  range either way.
- **The cells verify.py builds are priced for cislunar**, so nothing here
  measures the flags at `earth_surface`.

## master v1.72.0 / calc v1.44.0

**The FAA per-event fee, behind a new flag that is off by default.** No
default number moves. Nothing here repins a package.

### Why

General_Research rc-337: since 2025 an FAA-licensed launch or reentry pays a
statutory fee per event (51 U.S.C. 50924), and the model charged none. The
2026 values the FAA published (91 FR 21591) are $0.25 per pound of payload,
capped at $30,000 per event.

### What changes

- **`charge_faa_event_fee`** (default `False`), with `faa_fee_usd_per_lb`
  (0.25) and `faa_fee_cap_usd` (30,000).
- **`faa_event_fee_usd(payload_kg, config)`**: rate times pounds, capped, and
  0 for no payload.
- **With the flag on**, `licensing_cost` gains one fee on the launched stack
  (`m_launch`) when the vehicle's `country` names the USA and NASA does not
  operate it (a government mission flies outside the licence), and a second
  on the returned cargo (`max_payload_kg`) when the architecture returns to
  Earth. A launch reaches the cap above about 54 t; a few tonnes of returned
  cargo pay about $550 a tonne. The line rises by at most $60,000, beside a
  Part 450 licensing line of $1.2-2.5M.
- **The pre-filter's lower bound does not take the fee.** It only raises
  cost, so the bound stays a lower bound.

### What was measured

| harness | result |
|---|---|
| `verify.py check`, all eight, against a baseline taken on the clean 1.43.0 tree first (`--tag 1.71.0`) | ALL CHECKS PASSED: the four cells MATCH bit for bit, 151 of 151 columns each |
| `faa_event_fee_usd` and `mission_cost_usd` on one fixed 40 t stack with 2 t returned, flag off and on | Falcon Heavy and Electron: +$22,046 launch, +$1,102 reentry at earth_surface, launch only at cislunar; SLS and Ariane 6: reentry only at earth_surface, nothing at cislunar |
| `raw` and `raw+search` cells (cislunar, 356 rows) with the flag on, row for row against off | licensing +$30,000 on 336 and 343 rows, $0 on the SLS rows; no vehicle choice changes, no ROI rank moves, ROI moves by at most 1.4e-6 relative |

### Measured and not

- **The cells verify.py builds are priced for cislunar**, so the reentry fee
  is measured only on the fixed stack above, not in a cell.

## master v1.71.0

**Thirteen General_Research candidates, in comments only.** Ten are citation
candidates and three are value reviews, and every value stays. Each comment now
names a comparator and says whether the value is an engineering scenario or a
safeguard. No module's `pipeline_version` moves. Ignoring docstrings, the
syntax trees of `modules/calc.py` and `campaign/worked_calculation.py` are
identical to v1.70.0's, so no number can move.

- `R_LEO_KM`: IERS 2010 equatorial radius plus NASA's typical 200 km LEO, a
  reference-orbit convention (rc-356).
- `mining_hardware_kg` beside RASSOR 2.0, 66 kg (rc-370);
  `return_vehicle_dry_kg` beside OSIRIS-REx, ~880 kg dry (rc-376). Both are
  engineering scenarios.
- `max_mining_duration_yr` and `max_mission_duration_yr` beside NASA's
  prospector concept, which asks for 1-5 year missions (rc-371, rc-412).
  `station_keeping_floor_yr` beside OSIRIS-REx's 2+ years at Bennu (rc-372).
- `default_rotation_period_h` beside a 10.986 h median of bright main-belt
  bodies, a different population (rc-382).
- The 3,000 and 300 m/s delta-v floors are model safeguards; NHATS's best round
  trip totals 3.549 km/s (rc-387).
- `max_concentration_ratio`: the uncited "100:1 to 1000:1" claim is replaced
  by Rustenburg's measured 59.5-62.4:1. The 50:1 cap allows a larger mass pull
  than that plant runs, so the comment no longer calls the cap conservative
  (rc-388).
- `max_dark_period_h`: 72 h is a scenario cap, not a battery limit. NASA sized
  73-117 h of storage for the worst lunar south-pole site (rc-411).
- Value reviews, annotated and kept:
  - `mining_rate_kg_per_day_per_kg_rig`: RASSOR 2.0's design rate is ~409x the
    dial (rc-309).
  - `learning_curve_rate`: launch-cost experience curves run 6-8% per doubling,
    a different quantity (rc-385).
  - `asteroid_mission_duration_yr`: the delta-v-to-time line is a scenario
    prior, since NHATS shows one body's trajectories trading 3.5 km/s over 370
    days against 11.4 km/s over 34 (rc-354).

## master v1.70.0 / calc v1.43.0

**The market pooling the programme ladder's "does anything bind" test reads is
built once per solve instead of once per rung.** Performance only: **no number
moves**. Nothing here repins a package or adds a config field.

### Why

Under `capacity_cap`, every rung of a ladder pooled `sale_terms` by market
before testing whether any ceiling binds. Nothing in that pooling depends on
the rung, and at earth_surface, where no ceiling binds, the test is most of
what a rung costs once its cost tail is priced. calc 1.42.0's rung bound saves
nothing there for the same reason.

### What changes

- **`market_pool`**, built once per solve beside `cap_by_programme` when
  `capacity_cap` applies: the same additions over `sale_terms` in the same
  order as the per-rung `agg` it replaces, so the same floats, kept as a tuple
  of (kg pooled, ceiling kg/yr) per market in first-seen order.
- **The rung's test** walks `market_pool` against its own window. The test is
  an "any", so the order it walks in decides only when it stops.
- **Not hoisted:** the reshape branch's `caps_by_market`. The walk consumes
  that dict, so it must be fresh per rung, and building it is small beside
  the knapsack it feeds. `elasticity`'s pooling was already memoised per fleet.

### What was measured

| harness | result |
|---|---|
| `verify.py check`, all eight, against a baseline taken on the clean 1.42.0 tree first (`--tag pre-hoist-agg`) | ALL CHECKS PASSED: the four cells MATCH bit for bit, 151 of 151 columns each |
| check 2, each cell with the combo bound off and, separately, the rung bound off | MATCH on all four, both ways |
| check 8, each cell with both bounds off | the same counts as at 1.42.0: 0 violations over 364,085 solves and 3,849,834 rungs, and 0 over 324,797 capped sales in 86,589 ladders; the planted floor and ceiling caught as before |
| count probe: the old code with `_delivery_window_yr` counted (one call per rung reaching the test) and the pooling loop priced with `timeit` at each `sale_terms` length seen | earth_surface 30 rows: 772,060 rung tests in 18,794 solves, 0.50 s saved, 5.0% of the run; cislunar 60 rows: 396,750 in 9,267, 3.4%; mars_surface 40 rows: 507,326 in 12,682, 2.7% |
| old and new in one process, interleaved, serial, one pinned core | result hashes identical at all three destinations; wall clocks 6% to 12% faster, but an A/A control (the new code loaded twice the same way) read 1.4% and 5.7% on the same samples, so the harness cannot resolve a change this size and the count probe is the figure |

### Measured and not

- **No full cell has been timed** at this release; the percentages above are
  of sample runs and do not predict a full cell.
- **The A/A control is the lesson.** Two copies of the same `modules.calc`
  timed interleaved in one process read up to 5.7% apart on these samples,
  about the size of the change being measured. A ratio of that size needs a
  count, not a stopwatch.
## master v1.69.0 / calc v1.42.0

**Branch-and-bound over programme rungs: a rung whose market-capped sale cannot
beat the ladder's best rung so far is not sold.** Performance only: **no number
moves**, and `prune_dominated_rungs = False` is 1.41.0's ladder to the bit.
Nothing here repins a package.

### Why

With the combo bound in, a profile of 200 cislunar stride rows at 1.41.0 put
the programme ladder at about 47% of the run, and inside it the market-capped
knapsack at about a quarter. Rungs that finish behind their ladder's best took
27% to 43% of the run across five destinations. The rung already prices its
cost before its sale, so the cheap half of a bound was sitting there.

### What changes

- **`_rung_gross_ceiling`**, priced once per searched `capacity_cap` solve,
  before its ladder, is the most one mission of any rung can sell for.
- **The skip:** under `capacity_cap`, once a rung's ceilings are found to bind
  and before its capped sale is priced, the rung is priced at that ceiling
  against its exact cost. `_price_programme` returns None when that cannot
  beat the ladder's best key so far. The ladder replaces its best only on a
  strictly greater key, and the key never falls as gross rises at a fixed
  cost, so a skipped rung is one the ladder would have passed over. Rungs
  whose ceilings do not bind take the fast path as before and pay nothing.
- **The ceiling is not `gross_base`**, and the proof says why branch by branch:
  - The knapsack keeps filling the hold through negative prices, so a ceiling
    that keeps a negative phase out can make a capped load worth more than the
    uncapped one. The ceiling is the uncapped load's positive-price value.
  - A raw hold's `gross_base` values the composition residual at its own floor,
    while the capped sale spreads it over the named phases. The ceiling is the
    positive-price sum of the sale terms.

  - The positive-price value is read off the uncapped mix by phase name, and
    a name repeated in the phase table would collapse there, so the ceiling
    then falls back to the whole hold at the dearest positive price.

  None of these appeared in the phase tables of the 4,400 sample rows (no
  negative price, no repeated name); all three are reachable.
- **`programme_options_priced` still counts every rung considered**, skipped
  or not, so the column does not move.
- **The reliability factor** is priced before the market block instead of
  after it. It is the same expression on the same inputs, none of which the
  market block writes, and `g` is scaled by it where it always was.
- **`verify.py` check 8** now runs with both bounds off and holds every
  market-capped sale (`optimal_payload_mix` with `caps`, and
  `_capped_sale_value`) to the ceiling its solve priced. It fails a searched
  cell that sells nothing capped or never breaks a ceiling planted 1.6x too low.
- **Check 2** also diffs every cell with the rung bound on and off.

### What was measured

| harness | result |
|---|---|
| `verify.py check`, all eight, against a baseline taken on the clean 1.41.0 tree first (`--tag pre-rung-bound`) | ALL CHECKS PASSED: the four cells MATCH bit for bit, 151 of 151 columns each |
| check 2, each cell with the combo bound off and, separately, the rung bound off | MATCH on all four, both ways |
| check 8, each cell with both bounds off | combo bound as at 1.41.0 (0 violations over 364,085 solves and 3,849,834 rungs); rung ceiling: 0 violations over 324,797 capped sales in 86,589 ladders, the ceiling planted 1.6x too low broken on 76,656 and 246,420 sales in the two searched cells; the unsearched cells have no ladder, so nothing to hold |
| design probe, an instrumented copy of calc that skips nothing: 200 cislunar and 100 each of earth_surface, gto, mars_surface and lunar_surface default rows | the ceiling never exceeded on 7.2 million rung visits; no rung that beat its ladder's best would have been skipped; a ceiling planted 1.6x too low broken on 278,853 rung visits of 40 rows |
| same probe, share of the run in the capped sales the bound skips | 12.6% to 15.4% at the four capped destinations, 0% at earth_surface, where no ceiling binds |
| same rows, the share in rungs that lose at all | 27% to 43%: the most any rung bound could take |
| in-repo code, on and off interleaved in one process, serial, one pinned core | cislunar 60 rows 12.2 s against 13.9 s (12.8%); mars_surface 40 rows 10.4 s against 12.4 s (16.6%); earth_surface 30 rows 11.5 s against 11.4 s (no change); result hashes identical on and off at all three |

- **The first placement cost earth_surface time.** Pricing the ceiling on every
  rung, before the "does anything bind" test, measured slower there, where
  every rung takes the fast path and nothing is skipped. The test now sits
  after it.
- **A duplicate-solve count was measured and closed.** 29 of 47,522 per-ratio
  solves on 100 cislunar rows repeated an earlier call's exact arguments, 0.04 s
  in all: no memo to add.

### Measured and not

- **No full cell has been run at this release or at 1.41.0**, so
  `MEASURED_CELL_SECONDS`, `MEASURED_DEST_SECONDS` and every banner and README
  budget still quote 1.40.0-era wall clocks. A sample's 13-17% does not predict
  a full cell; re-measure one before quoting a figure.
- **The rest of the losing-rung time is the rung's cost tail**, which a cost
  floor per rung could skip too, including at earth_surface. It is not in this
  release.
- **`elasticity` is untouched**: its sale is memoised per fleet and has no
  knapsack to skip.

## master v1.68.0 / calc v1.41.0

**Branch-and-bound over combos: a (vehicle, propellant, Δv option, ISRU, power
source) combo whose best possible result cannot beat the body's best so far is
skipped.** Performance only: **no number moves**, and `prune_dominated_combos =
False` is 1.40.0's search to the bit. Nothing here repins a package.

### Why

Runs had grown to 25.4 h for the cislunar default cell and 53.4 h for `gto`
(calc 1.34.0, 12 workers). A profile of a 2,000-row cislunar stride found no
redundant arithmetic left to remove. What it did find is where the search spends
its time:

- **Most combo time goes to combos that lose badly.** 83% of combo time went
  to combos finishing at least 2x worse than the body's winner, and 41% to
  combos at least 10x worse.
- **The time inside a combo is real model work:**
  - the concentration sweep
  - the overshoot repair, a full second fixed-point solve on 67% of feasible
    solves, about 70% of the run
  - the programme ladder

So the lever was skipping losers, which CLAUDE.md had carried as the one open
structural item, on the condition that the bound be provably admissible.

### What changes

- **`_combo_key_bound`** prices, before a combo is solved:
  - a ceiling on its gross: the knapsack at the largest hold pass 1 can carry
    with the smallest electric stage any converged state flies;
  - a floor on its cost: launch, fuel, rig share, the per-unit articles and
    ops at their least, times contingency.

  Together these bound `selection_key` over every concentration ratio, repair
  and programme rung. `evaluate_asteroid` skips the combo when that bound is at
  or below its incumbent, which is exact because a result replaces the
  incumbent only on a strictly greater key. The proof, term by term, is the
  function's docstring.
- **When it switches off:** the proof needs WACC compounding off, which is the
  default, because then `total_cost` is contingency times a plain sum of
  non-negative lines. `_combo_bound_applies` turns the bound off otherwise, and
  also for any negative rate.
- **One statement of pass 1:** `_pass1_cascade` and `_ep_stage_floor` are the
  pre-filter's second stage's own pass-1 and stage arithmetic, moved out
  unchanged so the two pruners read one statement of it.
- **`verify.py` check 8** runs each cell with the bound off and asserts it on
  every solve (payload and gross ceilings), every programme rung (cost floor)
  and every combo's key. It also fails if a floor 1.6x too high goes unseen.
- **Check 2** also diffs every cell with the bound on and off.

### What was measured

| harness | result |
|---|---|
| `verify.py check`, all eight, against a baseline taken on the clean 1.40.0 tree first (`--tag pre-combo-bound`) | ALL CHECKS PASSED: the four cells MATCH bit for bit, 151 of 151 columns each |
| check 2, each cell with the bound on and off | MATCH on all four |
| check 8, each cell with the bound off and every combo solved | 0 violations over 364,085 solves and 3,849,834 rungs; the planted 1.6x floor caught on 214 to 993,517 rungs per cell; 42.9% to 60.4% of combos prunable |
| design probe, check-mode prototype, cislunar default and earth_surface, gto, mars_surface, lunar_surface defaults (50-60 rows each), plus eight cislunar flag variants (raw, search off, learning + reliability + insurance, elasticity, the 1.39.0 and 1.38.0 opt-in flags together, damping and repair off, WACC on) | 0 violations on every solve and rung; the bound switches itself off under WACC |
| `evaluate_combo` calls, 60 cislunar stride rows, in-repo code | 2,222 with the bound against 5,329 without (58% skipped) |
| same rows, serial, one pinned core | 17.9 s against 49.6 s |
| prototype, 100-row samples at four more destinations, serial, pinned | 2.6x to 3.1x faster, identical result hashes at all five |

- **An output hash is not the test.** A floor planted 1.6x too high left a
  120-row hash unchanged, while the per-rung check found 400,556 violations of
  it. That gap is why check 8 exists and why it must catch the planted floor
  on every run.
- **Ordering combos by their bound was measured and declined.** It would prune
  64% of combo time instead of 61%, which is also the ceiling an incumbent known
  in advance would reach, and it would make ties depend on the order.

### Measured and not

- **No full cell has been run at this release**, so `MEASURED_CELL_SECONDS`,
  `MEASURED_DEST_SECONDS` and every banner and README budget still quote
  1.40.0-era wall clocks, which this release should beat. By the sampling rule
  a 2.3-3.1x sample speed-up does not predict a full cell; re-measure one
  before quoting a figure.
- **Not tested under WACC compounding on**, where nothing is pruned.

## master v1.67.0 / calc v1.40.0

**Two flags that were partial fixes now do what their General_Research candidates
ask, and every flag of v1.36.0 to v1.39.0 has now been run together.** Both flags
stay off by default, so **no default number moves**. Nothing here repins a package.

### What changes

- **`refit_rtg_ceiling`** (rc-281). A radioisotope plant over its ceiling was scaled
  down by the ratio of ceiling to draw, which is exact on a floor stay. Past the
  floor a bigger dig only takes longer, so the draw holds level, and the scaling
  could spend the repair depth above the floor and refuse a candidate that fits.
  The first step now goes to the floor stay if the dig sets the draw, and the
  ceiling step follows. On a 63.8 t launcher at 20 AU and a 60,000 W ceiling, a
  candidate that was refused flies 12,381.4 kg at 60,000 W, which is
  `60,000 W x 0.25 yr / 10,620 Wh/kg`. Two cases at 95 t behave the same way.
- **`model_body_resource_budget`** (rc-245). A rung the body cannot feed at this load
  was only dropped, so N fell and the load stayed. It is now also tried at the
  smaller load that fits the body, and those loads compete with this one on the
  objective. R315's 1,000 kg body goes from N = 1 at 1,000 kg, the partial fix's
  answer, to N = 2 at 500 kg, at a cost over revenue of 16,233 against 16,624, and a
  fixed N = 5 that was refused flies 200 kg a load. Up to `_LOAD_RESIZE_TRIES` loads
  are tried, spread across the rungs dropped, and they search no further.

### What was measured

| harness | result |
|---|---|
| `verify.py check`, all seven, against a baseline taken on the clean 1.39.0 tree first (`--tag pre-round7`) | ALL CHECKS PASSED: the four cells MATCH bit for bit, 151 of 151 columns each |
| R345's 23 cases replayed from the record's own inputs, `refit_rtg_ceiling` on | 23 of 23 land on the record's bounded cost over revenue, to three decimals, where v1.38.0 could only check the mechanism on a raised dig energy |
| R315's 9 cases, flag off | each matches the record's N and load |
| 61 of the catalog's smallest bodies (the smallest 2%), raw, search on, flag on | 5 over-mine with the flag off. The smaller loads are priced and **none wins**: each loses to a larger load at fewer missions, by 0.3% to 3% on the rungs inspected. So these rows read as they did under v1.37.0's partial fix, at 1.001x to 3.75x the flag-off cost over revenue, median 1.15x |
| 356 raw and 136 beneficiated rows, flag on | no row moves, against flag off or against v1.39.0's flag: a stride sample holds no body this small |

### All the flags together

The flags of v1.36.0 to v1.39.0 had each been measured alone or with their own
release. Here all 18 run together, every one except `carry_ep_home`, cislunar,
beneficiated, programme search on.

| rows | evaluable | cost per kg against all off | cost over revenue against all off |
|---|---|---|---|
| 60 on a stride | 53 of 53 | 0.848x to 1.729x, median 1.590x | 0.887x to 1.729x, median 1.558x |
| 150 on a stride | 136 of 136 | 0.845x to 1.824x, median 1.573x | 0.881x to 1.824x, median 1.543x |

- Nothing raised, no row changes evaluability, and all 53 rows run with the pre-filter
  on and off give the same frame.
- **Never-worse holds with all 18 on**, 136 rows at each pairing: beneficiated against
  raw, searched and at N = 1, and searched against N = 1, raw and beneficiated.
- Adding `carry_ep_home`, 22 of the 53 stay, the same 31 lost as with it alone, at
  1.088x to 29.9x the cost per kg, median 3.16x. It remains the flag to decide on
  first, and rc-246's separate return units are still not built.

### Measured and not

- All of this is samples, so none of it is a campaign result. The 18 flags were not
  run on another destination.
- `model_repeat_manifest` is still rc-248's partial fix. Re-solving the freed capacity
  means two loads in one programme, and every per-mission book here assumes one.
- rc-279 is not here. spacevalue has the as-is table it needs, on `main` once its PR
  is merged, and using it needs that release pinned, which needs a `prices-*` release
  at spacevalue's data contract.
- With `model_body_resource_budget` on, a candidate that drops a rung costs up to
  five more solves: 61 small bodies took 9 s against 6 s.

## master v1.66.0 / calc v1.39.0

**Four more General_Research candidates behind flags that are off by default**,
so **no default number moves**. **`carry_ep_home` is the one to read before turning
it on: it takes most of the sampled rows out of the results.** Nothing here repins
a package.

### What each flag does

Measured on 60 rows spaced evenly across the catalog, 53 of them evaluable,
cislunar, beneficiated, programme search on, against the same run with the flag
off, unless a line says otherwise.

- **`carry_ep_home`** (rc-246). The electric stage was one-way hardware, though it
  is sized for the return burn too. On, the one stage flies home, in the return
  mass and through the return burn. **31 of the 53 rows stop closing**, and the other
  22 move, at 1.03x to 897x the cost per kg, median 2.09x. Raw gives the same 31
  and a median of 2.07x. The two refused rows traced fly stages of 23 and 26 t on a
  63.8 t launch, and with it aboard the return they close at no payload tried,
  from 100 kg up. So this is a real consequence of ONE shared stage, and it
  is not the only reading: rc-246 also allows separate outbound and return units,
  which is not built here, and which would carry far less home. R316's chemical,
  low-thrust-off and zero-return controls do not move. Its xenon case goes from
  5,441.3 to 3,641.3 kg, and its three electrospray cases are refused, because a
  stage that heavy cannot carry itself.
- **`size_ep_on_flown_load`** (rc-244). The stage was sized on a provisional cascade
  and reported as burning for `ep_target_thrust_yr` whatever it carried: under ISRU
  that cascade has no return fuel, and otherwise it has a full vehicle's. On, the
  stage is sized on the fuel the mission flies, and its burn time is read from that
  fuel. On R314's 10,000 kg water case the stage implied an 18.0 year burn while
  reporting 3. It now burns 3.00, at 3,562 W against 590 W and 124.8 kg against
  20.7 kg. Uncapped, cargo falls from 77,391.9 to 72,641.0 kg. The other way, its
  100 kg xenon case loses a 941.3 kg stage for a 34.2 kg one, and launch falls from
  3,675 to 2,720 kg. **44 of the 53 rows move**, at 0.732x to 0.999x the cost per kg,
  median 0.996x: their stages were oversized for capped missions. No row changes
  evaluability. The pre-filter's second stage assumes the provisional stage, so
  it stands down under this flag.
- **`model_repeat_manifest`** (rc-248). F rigs serve N flights and stay where they
  dig, but every flight paid to launch a rig. On, the N - F repeat flights are priced
  without one, with the outbound fuel and tank it took. R318's fixed N = 5 case
  goes from $1,020.54M to $1,009.30M per mission as recorded, and 7 more of its 9
  cases match to a thousandth of a dollar. N = 1 does not move. **All 53 rows
  move**, at 0.977x to 0.997x the cost per kg, median 0.988x, and raw matches that to
  within 0.002x. No row changes evaluability.
- **`price_engineered_hold`** (rc-252). A capped market re-picked the mix it priced
  after the hold had been engineered, so the sale could be of cargo that neither
  the book nor the export held. On, the hold that was engineered is what sells, under
  the same ceilings and window. R322's 9 cases replay the record with the flag off,
  and the 6 with a recorded sale of the exported hold land on it: 1,000 kg solar goes
  from $80,250 to $50,625, 10,000 kg RTG from $800,282 to $500,705, and the hard
  ceiling from $80,250 to $1,250. No engineering number moves, and its nonbinding, raw
  and N = 1 controls do not move. **2 of the 53 rows move**, at 1.001x and 1.019x the
  cost per kg, both to a smaller programme at the same revenue per mission to five
  places. No raw row moves, no row changes evaluability, and the pre-filter gives the
  same rows.

With `size_ep_on_flown_load` and `model_repeat_manifest` on, the pre-filter gives
the same 53 rows as a run without it. With `size_ep_on_flown_load` and
`carry_ep_home` on, it gives the same 22, on raw and beneficiated cells alike.
`carry_ep_home` alone was not run with the pre-filter off.

### Measured and not

- The sample is 60 rows, so none of this is a campaign result. The four flags were
  not all run together, or with the flags of earlier releases.
- `carry_ep_home` models one shared stage only. Separate units are rc-246's other
  option and the flag should not be turned on without deciding between them.
- The coupled stage is hard to settle. R316's PPT case returns 169.6 kg where a
  ceiling of 200 kg also flies, and `relax_oscillating_sizing` does not improve it,
  so a result here can sit below the most the stack can carry.
- `price_engineered_hold` is the simpler of rc-252's two fixes. It does not redesign
  the hold for the market, so revenue can sit below what a market-shaped hold would
  earn, and R322's three market-aware diagnostics were not replayed.
- `model_repeat_manifest` keeps the cargo: what the freed capacity could carry is
  not re-solved, which rc-248 also asks for, so this is a partial fix. It leaves
  only the rig behind, and the plant still flies each time.
- R318's trip-limit control was not replayed: this run did not set its limit.
  Under that limit every flight is a first flight, so the record's change is zero.
- R314's water cases were compared with the current code, not the record's: the
  record's 18.16 years is 18.00 here, the same defect.

## master v1.65.0 / calc v1.38.0

**Seven more General_Research candidates behind flags that are off by default**,
so **no default number moves**. The first three widen or close a search, so with
one on a result improves on the configured objective or stays the same. The other
four hold a mission to a limit a default run ignores, so they can only cost.
Nothing here repins a package.

### What each flag does

Measured on 60 rows spaced evenly across the catalog, 53 of them evaluable,
cislunar, beneficiated, programme search on, against the same run with the flag
off, unless a line says otherwise. Each of the last five was also run raw, with
the same result. Only `search_concentration_past_purity` moves more than one row
of this sample, because the rows that need the others are large vehicles, cryogens
and bodies this sample does not reach. Each one's own case below shows it working.

- **`search_concentration_past_purity`** (rc-265). Concentration stopped where
  the hold is pure best-phase, which is the top only while every kilogram sells
  at full price. Under ceilings, more feed can still buy the scarcer phases. On,
  with `market_model = "capacity_cap"`, seven more ratios up to
  `max_concentration_ratio` and a refinement are priced after the usual grid, so
  no ratio it priced moves. **24 of the 53 rows change**, at 0.855x to 1.000x the
  cost per kg, median 0.973x. On R334's toy case the cost over revenue goes from
  2,354 to 1,499, better than the candidate's own trial at ratio 10 (1,554),
  because the search lands on 12.5. Its ample-market, unbounded and
  beneficiation-off controls do not move.
- **`refit_rtg_ceiling`** (rc-281). A radioisotope plant over `rtg_max_power_w`
  refused the candidate at the largest payload it tried, before any smaller one.
  On, it is solved again at the payload the ceiling allows, and refused only
  if that cannot be found within the repair depth. **No row of the 53 changes.**
  On a synthetic 1e9 kg body at 20 AU, with the dig energy raised 20x so the plant
  goes over its ceiling, a refused candidate flies 2,739.4 kg at 4,999.999995 W,
  matching `5000 W x 0.25 yr / 4000 Wh/kg`, at $1.69M/kg against solar's $5.11M/kg.
  Solar results do not move.
- **`relax_oscillating_sizing`** (rc-282). A sizing loop that never failed flies its
  twelfth pass settled or not, so an oscillating one reports whichever side it
  stopped on. On, such a candidate is solved again with each pass relaxed half way,
  and the better of the two flies, so a loop that relaxing cannot close keeps its
  old answer. R346's 1.4 AU case goes from 4,743.9 kg at a cost over revenue of
  283.02 to 9,160.2 kg at 160.59, against the record's closed-form 160.49. Across
  its 23 cases, 22 replay the record's native answer to six places (the
  `refinery_disabled` control does not, on my inputs), every gain lands within
  0.36% of the closed form, and the body-limit, volume-limit and profit-objective
  controls do not move. **One row of the 53 moves**, at 0.997x the cost per kg.
- **`model_return_coast_boiloff`** (rc-284). Boil-off stopped at departure and ISRU
  fuel was exempt, so a capture burn found all its fuel still in the tank. On, that
  fuel is carried through the cruise, `R = Rd (1 + B (Rc - 1))`, which needs a
  separate capture burn, so a mission with no later burn does not move. The clock
  and every physical Δv are unchanged. All 20 of R348's cases match the record to
  rounding: at 1.2 AU the fuel goes from 1,347.06 to 1,640.12 kg, launch from
  10,495.84 to 10,918.01 kg and cost from $1,741.00M to $1,758.68M. One case that
  closed before is now refused, as recorded. **No row of the 53 moves**: their
  winners fly xenon, which does not boil off.
- **`model_launch_liquid_volume`** (rc-288). Only returned cargo was held to the
  fairing. On, the propellant loaded on Earth must fit it too, and the payload is
  solved down until it does. Of R353's 23 cases the 9 controls that fly do not move,
  and the 14 that overfill now fit: SLS Block 1 hydrolox at 1.3 AU goes from 228.3 m³
  and 13,568.3 kg to 216.0 m³ and 12,746.8 kg. Ten land on the record's 48-step
  bisection, the other four up to 0.5% lighter, since the single step is solved at
  the hardware of the book it repairs. **No row of the 53 moves.**
- **`model_cargo_volume`** (rc-285). The hold was measured at the parent body's
  density, so a water cargo fit at the density of the rock it came from. On, a
  concentrate must also fit at its own phases' densities, unpacked, and the payload
  is solved down until it does. A raw hold stays at the body's density. R350's main
  case goes from 57,746.6 kg of water to 54,000.0 kg at 54.0 m³ and launch from
  95,000 to 89,157.6 kg, as recorded. **No row of the 53 moves.**
- **`gate_surface_escape`** (rc-289). A body's gravity was not in its transport
  budget. On, a return offer that still falls short of surface escape with the
  fastest rotation added is withdrawn. All 14 of R354's accepted failures lose the
  short offer, so its Ceres-scale case flies 1,159.8 kg by the propulsive route
  rather than 7,866.7 kg on 300 m/s, and its 7 recorded non-detections and its
  refusal are unchanged. **No row of the 53 moves**, and among the 12 most massive
  catalog bodies the two that are evaluable keep their offer, at about 12 km/s.

With all seven on, 25 of the 53 rows move, at 0.855x to 1.000x the cost per kg, no
row changes evaluability, and the pre-filter gives the same rows on and off.

Three repairs now share one helper, `_solved_under`, so each states only the
ceiling it asks for.

### Measured and not

- The sample is 60 rows, so none of this is a campaign result.
- `search_concentration_past_purity` prices more ratios and was not timed.
- rc-282's relaxed solve stops at the loop's 1% tolerance, which is why it sits just
  above the closed form. A slowly converging loop, as opposed to an oscillating
  one, relaxes no faster and keeps its old answer.
- rc-285 and rc-288 are necessary tests, as their candidates say. rc-285 does not
  pack solids, take credit for a denser cargo than the body, or search the best
  mix for the volume. rc-288 gives tank walls, ullage and hardware no volume.
- rc-289 is an eligibility limit, not a surface-launch design, and it misses
  bodies that pass the energy test and still could not lift off.
- rc-284 was replayed through the kernel on R348's inputs, and the capture split
  through the offers was only exercised on the real rows, where it changes nothing.
- `refit_rtg_ceiling` scales the payload by the ceiling, which is exact on a floor
  stay. A dig-limited draw that does not fall with payload spends the repair depth
  and is refused as before, so this is not the general joint solver rc-281 asks for.
- The rc-281 witness uses a raised dig energy and not R345's refinery route, so it
  checks the mechanism and does not reproduce the record's numbers.

## master v1.64.0 / calc v1.37.0

**Three more General_Research candidates behind flags that are off by default**,
so **no default number moves**. As with v1.36.0, turning one on is a decision.
`model_isru_feed_budget` changes winners by more than its candidate expected.
Nothing here repins a package.

### What each flag does

Measured on 80 rows, 60 spaced evenly across the catalog and 20 across its
smallest fifth, 73 of them evaluable, cislunar, raw, programme search on, against
the same run with every flag off, unless a line says otherwise.

- **`model_isru_feed_budget`** (rc-241). The sizing loop's ISRU fuel left out the
  return tank the settled fuel includes, and only throughput was checked at the
  end, so a mission could dig more than the body holds. On, both books carry the
  tank, and a mission over `min(mineable, throughput)` is solved again at the
  payload that fits, closed-form because fuel feed is linear in payload. The
  same repair replaces an outright refusal in the sizing loop, and **that is what
  moves results**: ISRU candidates refused at their largest payload now fly a
  smaller one. 13 of the 73 rows switch from xenon to water ion, at 0.67x to 0.75x
  the cost per kg, with a smaller cargo and a three-year dig. Every one of them
  stays inside its budget. On a synthetic 1,000 kg wet body a candidate refused
  before flies 23.3 kg and digs 1,000 kg in all.
- **`model_market_wave_clock`** (rc-287). A delivery's market window ran to
  `T + (N - 1) x cadence / F`, past the `T + (W - 1) x cadence` the cost calendar
  sells the last wave at, so the market accumulated for longer than the programme
  reports. On, it uses the span the programme reports. At F = N = 64, W = 1, R352's
  case goes from 2.047 to 1.801 market years, both as recorded. 31 of the 73 rows
  move, 26 of them to a smaller programme, and cost per kg rises by up to 1.012x,
  median 1.002x on the rows that move.
- **`model_body_resource_budget`** (rc-245). `max_mining_fraction` bounds one
  mission, so a programme could take a body many times over. On, a rung with
  `N x (feed + ISRU feed)` above the body's whole mass is not priced, in the coarse,
  refined and fixed-N paths. R315's 1,000 kg body goes from N = 5 to 1 at 1,000 kg
  a load and 5 to 2 at 500 kg, and stays at 5 at 200 kg and on a 1e6 kg body. **This
  is a partial fix.** It lowers N and does not try a smaller repeated load, which
  the candidate also asks for. So the one real row that moves goes from N = 320 to
  N = 1 at 3.75x the cost per kg, and a smaller load might do better.

All three on, no row changes evaluability, and the pre-filter gives the same rows
on and off.

### Measured and not

- The sample is 80 rows, so none of this is a campaign result.
- The rc-241 fix was checked with a synthetic body and the 13 real rows, not by
  replaying R311's witness, whose return stack is hand-set.
- The rc-241 rows were audited against their feed budget only. Their water-ion
  missions are as good as the model's existing ISRU books.

## master v1.63.0 / calc v1.36.0

**Five General_Research candidates, each behind a flag that is off by
default**, so **no default number moves**. Each one changes a result when it is
on, some of them by a lot, so turning one on is a decision and not a fix to
take on trust. Together they would move the answer, which is why none of them
is the default here. Nothing here repins a package.

### What each flag does

Measured on 80 rows sampled evenly across the catalog, 73 of them evaluable,
cislunar, raw, programme search on, against the same run with every flag off,
unless a line says otherwise.

- **`model_rated_array_cost`** (rc-091). Module 3's $/W buys array, and the plant
  was bought at the watts it delivers at the body, so an array whose mass grows
  with a^2 and the night-side oversize cost what one at 1 AU costs. On, the plant
  costs `P x oversize x a^2 x $/W` and the EP array `P x a^2 x $/W`. A
  radioisotope plant is unchanged. **The largest of the five**: cost per
  delivered kg moves by 0.90x to 2.06x, median 1.70x, falling inside 1 AU and
  rising beyond it. No row changes evaluability.
- **`model_raw_excavation_power`** (rc-280). A raw cargo is dug at the same Wh/kg
  as any other, and only a concentrating or ISRU mission sized a plant for it.
  On, every extracted kilogram charges the array, in sizing and settlement.
  Cost per kg rises 1.002x to 1.030x, median 1.016x. Total cost falls on most
  rows, 0.995x to 1.000x, because the heavier plant leaves less payload. Every
  row moves. The 200 Wh/kg rate is unchanged, and rc-027 still questions it.
- **`offer_both_apsides`** (rc-266). Each return mode flew the apsis with the
  smaller `dv_out + dv_ret`, which is not the objective. On, both apsides reach
  the mission search, at about twice the candidates. **No winner changes on the
  73 rows**, nor on 29 rows held to Falcon 9. It matters on a small launcher: a
  synthetic 1e9 kg body at a = 1.1 AU, e = 0.2, flying Falcon 9 and kerolox to
  Mars orbit, goes from perihelion at 32.5 kg to aphelion at 144.7 kg, and at
  i = 2 degrees from no mission to 98.9 kg.
- **`model_rig_calendar_cadence`** (rc-239). The rig's 15-year calendar life
  counted stays, so a rig waiting on windows did not age. On, W campaigns need
  `stay + (W - 1) x cadence <= life`, and the salvage credit reads the same
  elapsed time. At stay 2.5 yr and cadence 4 yr the bound falls from 6 to 4, and
  the 8 of 40 programme options that outlived the rig go. On the 73 rows it
  moves only `rig_trips_calendar_cap`, on 71 of them: the duty limit of 5 binds
  first. On 24 rows at 1.02 to 1.35 AU with the cost of capital on, 18 move. The
  three read fall 0.5% to 1.1% in total cost, because `trips` stops standing in
  for duty life once elapsed time binds it, so an idle rig is credited for the
  life it has left.
- **`reclose_volume_capped_hold`** (rc-253). A hold clipped to the fairing after
  the sizing loop kept the boil-off of the longer dig that loop assumed. On, a
  cryogenic mission is solved again with the clipped hold as its ceiling. On the
  candidate's own hydrolox witness the boil-off factor goes 1.617 to 1.333,
  return fuel falls 737.8 kg, launch mass 1,040 kg and total cost $5.97M, all
  matching the record; cargo and clocks do not move. No row of the 73 changes.
  It is limited to boil-off missions: without that limit it raised total cost
  by 0.01% to 0.3% on three rows with no boil-off at density 0.2, because solving
  again re-sized their electric stage.

All five on, the cost per kg moves 0.90x to 2.10x, median 1.74x, almost all of
it `model_rated_array_cost`. Beneficiated, the cost per kg moves 0.90x to 2.07x,
median 1.67x. The pre-filter gives the same rows on and off with all five on.

### Measured and not

- The sample is 80 rows, so none of this is a campaign result.
- `offer_both_apsides` adds candidates and was not timed.
- The rc-266 witness reproduces the candidate's direction and not its payloads,
  which it recorded as 110 and 244 kg at an older commit.
- `reclose_volume_capped_hold` has no real-catalog row in this sample that it
  changes, so its evidence is the replayed witnesses.

## master v1.62.0 / calc v1.35.0

**Eight General_Research candidates, all on paths a default run never takes**,
so **no default number moves**. The four verify cells run at N = 1 with the
cost of capital and reliability off, which is why every one of these survived:
bit-identity defends the default and says nothing about the rest. Each fix
therefore has its own measurement below, and each moves numbers on exactly the
path it names. Nothing here repins a package.

### What changes

- **rc-250, a fixed N that does not divide evenly buys whole rigs.** N = 7 over
  two rigs flies 4 + 3 campaigns. The rig line charged every mission a quarter
  of one rig net of its credit, which books 1.75 rigs on a programme that owns
  two: $945M at $600M a rig, where the rigs net $1,020M. It now charges both
  rigs less both credits over the seven missions, each rig credited for its own
  use, and each credit dated at that rig's last campaign. Reachable only with
  `optimise_programme_scale=False`: every programme the search proposes is
  rectangular.
- **rc-286, ships flown together share heritage.** `mining_success_probability`
  grew reliability one flight at a time however the fleet flew. Wave `w` now
  reads the curve at `w x F + 1`: 25 ships in one wave stay at 0.850 where 25
  flown in sequence average 0.923. A wave is assumed to see the results of the
  wave before it, one cadence earlier, and no separate correction delay is
  modelled. Reachable only with `model_reliability` on and F > 1.
- **rc-262, salvage is a receipt at the end.** With the cost of capital on, the
  rig credit was netted inside the up-front bucket and so compounded for the
  whole mission, as if the salvage were received at launch. It now sits in the
  end bucket, which can go negative. With the cost of capital off the buckets
  change no total and the credit stays where it was.
- **rc-247, `model_water_liberation=False` drops both bake-outs.** Sizing dropped
  ISRU and cargo water; settlement then charged the ISRU water anyway, so the
  plant priced was not the plant sized and a mission could fail at settlement on
  the RTG cap it had passed. The feed and the propellant it makes stay.
- **rc-264, `model_tank_mass` reads the config it is run with.** The cached
  propellant constants carried the flag's answer, so a row reused under the
  other setting kept the first. The constants now hold the physical figure and
  each reader applies the flag.
- **rc-249, the configured N is a floor on N.** The floor sat on the fleet
  ladder, so a small W took N back below it: N = 100 could fly 60. Coarse sweep
  and refinement both hold `F x W >= N`, and `programme_options_priced` falls to
  match. N = 1 filters nothing.
- **rc-278, a cached release of the wrong contract is refused.** Only a download
  was checked. A catalog or price release already on disk with intact hashes
  went straight through; both modules now run the contract check on the cached
  copy, offline, before it can replace anything.
- **rc-255, the pre-filter line reports both stages.** `_prefilter_probe` stopped
  at stage 1 and read the window wait from a second copy of the calculation.
  It now runs the two stages the search runs, through `asteroid_context`, and
  the line names each. A stdout change only: no column moves.

### Verified

| harness | result |
|---|---|
| `verify.py check`, all seven, against a baseline taken on the clean 1.34.0 tree first (`--tag pre-gates`) | ALL CHECKS PASSED: the four cells MATCH bit for bit, 151 of 151 columns each; prune on and off, serial and parallel, mass ledger, never-worse, Stage 2 tables and market ceilings clean |
| 80 real rows at cislunar through both trees (60 on a stride, 20 of the bodies with ice above 0.1), search on, search off, and `model_tank_mass=False` from fresh rows | 0 rows differ, on every column |
| rc-250, R320's witness rig at N = 7, 9, 11, 13 | net rig $1,020M, $1,140M, $1,560M, $1,680M; N = 7, 9 and 11 against dated sums with the cost of capital on; fixed N = 7 on the real rows raises cost on all 70 that evaluate, and N = 2 changes none |
| rc-286 | 25 serial still 0.9227022785808684; fixed N = 7 over two ships reads 0.8879 against 0.8939, and no row reads higher |
| rc-262, R331's witness, then fixed N = 2 and N = 3 on the real rows | $240M credit, $175.82688M difference; cost rises on all 70 rows and the end bucket is negative on all 70 |
| rc-247, a New Glenn hydrolox row forced to ISRU at 20% water | water baked with the flag off 14,858 kg to 0; 530 kg less power system; payload 10,190 to 12,185 kg; $70,829 to $61,721/kg |
| rc-264, one set of rows run under each setting in both orders | against fresh rows, 74 of 80 differ on 1.34.0 and 0 now |
| rc-249, N = 100 with the search on | below the floor on 38 of 70 rows at 1.34.0, on 0 now; the other 32 differ only in `programme_options_priced` |
| rc-255, the probe against a counted search on 80 rows | 0 mismatches; on a 200-row probe, 38,790 candidates pass stage 1 of 220,608 and 9,010 pass stage 2, where the old line printed the 38,790 as kept; about 0.4 s more, once a run |
| rc-278 | a wrong contract is refused on a warm catalog and on a warm price cache; an intact cache still passes |
| `verify_docs.py` | OK |

## master v1.61.0 / calc v1.34.0

**An opt-in spin limit**, off by default, so **no number moves**.
starred-repos measured (F13, F18 in its `FOURTH-PASS.md`) that a body
spinning faster than about two hours cannot keep a loose grain on its equator,
that a quarter of the NEOs with a reliably measured period spin that fast, and
that every measured NEO fainter than H 28 does. The rig digs loose regolith,
and `rotation_period_h` only ever sized the night-side battery. With the same
release, `campaign/composition_range.py` re-prices a body whose class was
guessed under each class it could be, and MODEL.md records three things the
model does not capture.

### What changes

- **`CalcConfig.model_spin_limit`** (default `False`). On, a body whose
  measured `rotation_period_h` is shorter than its lift period,
  `sqrt(3 pi / (G rho))` at its `density_gcm3`, is declined in
  `evaluate_asteroid` straight after `asteroid_context`, before any candidate
  is priced. A body with no measured period, or no density, is never declined:
  the rule would have to guess. Two new functions, `spin_lift_period_h` and
  `spin_limited`, carry the rule; neither is called with the flag off.
- **`spin_lift_period_h`**, a new output column written only with the limit
  on, so a default run's columns are unchanged.
- **`campaign/composition_range.py`**, new. For each guessed-class NEO in the
  top rows of the profitability catalog it evaluates the body four ways
  (C-complex, S-complex, X-complex and the commonest other class among NEOs
  with a measured one), each with a donor row's composition and the body
  re-sized from its H at that class's median albedo, and weights them by
  starred-repos F11's empirical prior. It writes nothing unless `--out` names
  a CSV, never calls `build_profitability_catalog`, and refuses a destination
  the installed Stage 2 table was not priced for.
- **MODEL.md**, "What the model does not capture", gains three entries: the
  guessed taxonomy (F11, F16, F17), small fast-spinning bodies (F13, F18) and
  poorly known orbits costing a lost target rather than a wrong Δv (F14, F15).

### Verified

| harness | result |
|---|---|
| `verify.py check`, all seven, against a baseline taken on the clean 1.33.0 tree first (`--tag pre-spin-check`) | ALL CHECKS PASSED: the four cells MATCH bit for bit (151 of 151 columns each), as do prune on/off and serial against 8 workers; mass ledger, never-worse and market ceilings OK; check 6 recomputes all 59 installed cislunar rows: ALL IDENTICAL |
| `verify.py check --skip prune parallel`, the same baseline | ALL CHECKS RUN PASSED: the four cells MATCH bit for bit, 151 of 151 columns each; mass ledger, never-worse, Stage 2 tables and market ceilings OK |
| the limit on, eighteen real NEO rows at cislunar: six measured faster than their lift period, six measured more than twice as slow, six with no period | the six fast ones are declined; the other twelve give rows identical to the flag-off rows in every column, plus `spin_lift_period_h` |
| `composition_range.py --destination cislunar --top 25` | 21 guessed NEOs priced; its self-check (the assigned class's donor composition on the row's own size reproduces the row bit for bit, and its sizing formula the catalog's diameters) passes on 21 of 21, to 7.3e-14 on diameter; with the C and S donors swapped it fails on the first body |
| `verify_docs.py` | OK |

### What the tool says about the top of the ranking

On the profitability catalog on disk (run at calc 1.26.0, so the tool's
`objective_assigned` is today's model on the same catalog rows, not that
file's figures), the 16 metre-scale bodies that lead it are all S-types from
an assumed albedo. Priced as C or X they come out two to three and a half
times cheaper per dollar of revenue, because a dark body of the same H is about
twice the diameter, eight times the mass, and carries water. F11's prior gives
those two classes 32%. Across the 21 bodies the worst class's objective is a
median 4.4 times the best's.

### Found on the way

- **The builder sizes a guessed S-type at its orbit bin's albedo, not at an
  S-type's.** A NEO inside 1.3 AU with no albedo is sized at 0.187 and typed
  S; an S-type's median measured albedo is 0.234. Priced as an S at that
  median, the same body is about 11% smaller in diameter and 30% lighter, and
  every one of the 16 leaders gets worse. Which albedo a guessed S should be
  sized at is a catalog decision (AsteroidCatalog), not this release's.

## master v1.60.0 / calc v1.33.0

**Stage 4's cargo valuation leaves for `spacevalue.cargo`** (spacevalue
v0.2.0), and **no number moves**. What a hold is worth (the mineral and phase
walk, the inseparable phases, the flown refinery, the composition memo, the
market ceilings and the payload knapsack) was the one part of `calc.py` that
reads no config and no rocket: it reads the Stage 2 table and an asteroid row.
It now sits in the repository that writes that table.

### What moved

- **47 definitions, 1,433 lines, verbatim**, from `MINERAL-VALUE LOOKUPS` to
  `asteroid_best_phase_usd_per_kg`: cut out of the tree programmatically, not
  retyped. The module's body is byte-identical to calc's span, comments
  included, and every definition's `ast.dump` is unchanged; calc's other 213
  top-level statements are AST-identical and in the same order. Both proofs
  failed on a planted one-token edit before they were trusted.
- **What stays**: `MARKET_MODELS`, `_MARKET_MODE_SET` and `_market_mode`, the
  only code in the span that reads `CalcConfig`. spacevalue never sees calc's
  config.
- **calc imports 25 names back**: the 20 its own code calls, and five
  (`RARE_METAL_ELEMENTS`, `FRACTION_TO_MINERAL`, `_INSEPARABLE`,
  `_RESIDUAL_PHASE`, `_PHASE_MARKET_ALIAS`) only so `master.<name>` still
  reaches them for the worked calculation and `verify.py`. Nothing that reads
  `master` changed. Private names keep their underscores; spacevalue's
  consumer contract names all 25.
- **calc's `_REQUIRED_PKGS` gains spacevalue**, so calc and its workers hold it
  to its pin. `import spacevalue.cargo` imports nothing else from spacevalue
  and no spacecost: v0.2.0 resolves every package name lazily, and its suite
  fails if that is lost.
- **The stamp moves without a number** (calc 1.33.0), because calc's numbers
  now depend on code in another repository: a spacevalue repin that moves a
  float in `cargo` is a calc release.

### The coverage `verify.py` does not have

`verify.py`'s four cells run the default flags, and check 7 adds `unbounded`.
The moved code also holds the elasticity multiplier, the single-mission
market, the four-fraction walk, the `comp_phases` fallback, the price-deduction
refinery and the surplus wall, which no check reached. Thirteen small cells
(raw at 150 rows, beneficiated at 40, built through `verify.run_cell`) were
hashed before the move and again after it, one per branch.

spacevalue's `tests/test_cargo_golden.py` holds the seam from the other side:
a seeded sample of real calls to the 16 functions calc calls, recorded in
those thirteen cells before the move, each with its arguments before and after
(the knapsack spends its `caps`) and its result, every float as `repr`.

### Verified

| harness | result |
|---|---|
| the extraction's two proofs (byte and AST identity of the moved span; calc's other statements unchanged and in order) | both pass; each fails on a planted one-token edit |
| `verify.py check`, all seven, with spacevalue `v0.2.0` installed from its tag, against a baseline taken on the clean 1.32.0 tree first | ALL CHECKS PASSED: the four cells MATCH bit for bit (151 of 151 columns each), as do prune on/off and serial against 8 workers; mass ledger, never-worse and market ceilings OK; check 6 recomputes all 59 installed cislunar rows: ALL IDENTICAL |
| `campaign/cargo_golden.py check`: the thirteen coverage cells, hashed at 1.32.0 before the move | ALL MATCH; `--plant _blend` moves 48 columns of the default raw cell, `--plant saturation_price_multiplier` 7 of the elasticity cell |
| the names: `calc.X is spacevalue.cargo.X is master.X` | all 25 |
| spacevalue's golden replay: 4,858 calls recorded in calc 1.32.0 | bit-exact on Windows and Linux at Python 3.12-3.14; macOS rounds `pow` one ulp away on 2 of the 64 elasticity-multiplier calls (held to one ulp there, everything else to the bit); a planted re-association fails it |
| `campaign/worked_calculation.py --verify --audit` on the default archived row | 90 quantities, 90 bit-exact; audit clean |
| the recorded calls, timed through calc 1.32.0's own functions and through `spacevalue.cargo`, interleaved in one process | median ratio 1.0016 over 30 rounds; importing `spacevalue.cargo` costs about 10 ms per worker |
| `verify_docs.py` | OK |

### Found on the way

- **The surplus-wall cell did not bind.** `surplus_wall/benef+search` hashes
  identically to the default cell on its 38 rows: no ceiling binds there, so
  that coverage cell exercises the wall's code path without moving a number.
- **A plant must be patched where calc looks.** calc binds each imported name
  to the same object, so a defect planted only in `spacevalue.cargo` reached
  the cargo module's own callers and not calc's. `cargo_golden.py --plant`
  patches both.
- **`verification_sheet.py --check` cannot run, and has not since master
  v1.58.0.** `ui_meta.CONFIG_SOURCES` became a list of `(path, class)` pairs
  there, and `field_docs` still reads it as one pair (`IndexError`). It is not
  this release's, and it is not counted as evidence above.

### samebytes v0.5.0: check 7's pins and the dashboard's help scraper move there (2026-10-27, no stamp)

The pin moves to [samebytes](https://github.com/loggger101/samebytes) v0.5.0,
which adds `docs.pins` / `docs.pin_copies` (check 7's pin comparison, made
general) and `source.field_docs` / `source.missing_help` (`ui_meta`'s comment
scraper, moved, and the check over it). spacecost's tests had kept a
hand-written copy of the scraper, and it had drifted from this one; the other
packages can now test their own configs' help by the rule the dashboard
renders. Nothing the model computes is touched.

- **`ui_meta.py` installs samebytes.** It calls `_runtime.install(["samebytes"])`
  at import, as the harnesses do, so the dashboard reads the one pinned tag
  (samebytes has no dependencies, so this can move no pin). `scrape_field_docs`
  stays as the name `ui_meta`, check 8 and `verification_sheet.py` read it
  by; the seven names behind it go.
- **Check 7's pin loop is two calls.** The packages, the live-claim pattern and
  the spelled count stay here. Its findings are samebytes' wording now
  (`spacecost is pinned at 2 refs: ... in requirements.txt:27`, with line
  numbers), and a prose claim belongs to the package named NEAREST before it
  rather than to any package in the window, so one sentence can carry both
  tags. The printed count holds: `n` still counts each claim file and each
  comparison.
- Check 8 is unchanged: it reads help through `build_field_specs`, which now
  reaches samebytes' scraper.

| harness | result |
|---|---|
| samebytes' scraper against `ui_meta`'s, one process (v0.5.0 working copy) | every `CONFIG_SOURCES` pair, then all 47 classes in the tracked Python of seven repositories: 202 fields, equal dicts; `build_field_specs` with the scraper swapped: 112 specs identical |
| check 7's own loop (lines extracted from this file) against `docs.pin_copies` | live tree: the same refs in the same files, 10 copies of two pins; one planted repin in a copy: both find two refs |
| `verify_docs.py` before (v0.4.0) and after (v0.5.0 from the pushed tag, `f900fa7`) | identical except check 11, four definitions fewer (the scraper's), and the tree line's count of uncommitted files; check 7 still 26 manifests, check 8 still 89 dials. OK |
| `campaign/verification_sheet.py --check`, before and after | byte-identical output, OK |
| planted end to end, each restored byte for byte | `requirements.txt`'s spacecost pin alone moved: check 7 FAILED naming both refs and every copy; CITATIONS.md's spacevalue claim reworded: FAILED naming the file (and the spelled counts, now one copy short); `CatalogConfig.catalog_release`'s comment block deleted: check 8 FAILED, `1 with no help` |
| samebytes' own suite | 133 tests; 18 defects planted in a copy of the new code each FAILED its test |

### samebytes v0.4.0: docs checks 10 and 12 move there (2026-10-26, no stamp)

The pin moves to [samebytes](https://github.com/loggger101/samebytes) v0.4.0,
which adds `docs.transfer` (check 10, the `--before` audit for a
reorganisation) and `docs.pairs` (check 12, no measurement quoted in CLAUDE.md
and in README or MODEL.md off the register). They were the last two checks
here that need no project knowledge, and the other repositories had neither.
Nothing the model computes is touched.

- **Both are one call each.** `CURRENT_DOCS` and `REGISTER_HEADER` stay here;
  `TOKEN`, `YEAR`, `_SEMVER`, `_LINK_TARGET`, `_NUMBER`, `_YEAR` and
  `_figures` go, moved verbatim (each pattern compared with the one it
  replaced). The two checks still count "distinctive" differently, as they
  always did; unifying them would change what an audit reports.
- **Check 12's findings are one line each**, `README.md:438 and
  CLAUDE.md:629 both quote ...`, where they used to echo both lines' text
  beneath; the header counts findings, so a current doc missing from disk
  is now one of them.
- **Check 10 resolves its paths from the working directory as before**, and
  a file not on disk is a finding where it used to be a traceback.
- **A known miss, carried and not fixed:** a comma straight after a
  thousands figure stays on check 12's token (`1,555,667,`), so that copy
  does not match `1,555,667` elsewhere.

| harness | result |
|---|---|
| old checks (HEAD) against new (samebytes working copy), check 10 | byte-identical output on five audits: LESSONS.md into the five docs (418 numbers, 0 lost) and into four (51 lost), README into MODEL (105 lost), versions.md into README and CLAUDE.md (2,511 lost), `modules/calc.py` into MODEL (243 lost) |
| the same, check 12 | live docs: 0 pairs both ways. Two pairs planted in a copy of CLAUDE.md plus one registered: 3 pairs and the same two unregistered number sets both ways |
| `verify_docs.py --before LESSONS.md README.md MODEL.md CLAUDE.md versions.md`, before and after (v0.4.0 installed from a local tag) | check 10 identical (418 numbers, 51 lost); check 12 0 pairs both ways; check 11 one definition fewer (`_figures`); every other line identical. Without `--before`: OK |
| the same, with samebytes installed by `_runtime.install()` from the pushed `v0.4.0` tag (`86f64e4`) | without `--before`: OK; with it, identical to the local-tag run |
| planted end to end: a README line appended to CLAUDE.md | check 12 FAILED naming `README.md:438 and CLAUDE.md:629`; restored byte for byte |
| samebytes' own suite | 126 tests; 12 defects planted in a copy of the new code (versions, link targets and years not stripped, register rows read as a side, register ignored, a two-number threshold, no dedupe, a missing file skipped by either check, only the first new file read, findings unsorted) each FAILED its test |

### samebytes v0.3.0: docs checks 4, 5, 6 and 11 move there (2026-10-26, no stamp)

The pin moves to [samebytes](https://github.com/loggger101/samebytes) v0.3.0,
whose new `docs` and `source` modules hold the house rules that this repo,
spacecost, spacevalue, AsteroidCatalog, quietqueue and quietlaunch had each
written for themselves, five or six drifting copies of each. Nothing the model
computes is touched (`modules/` and `master.py` unchanged).

- **`verify_docs.py` checks 4, 5, 6 and 11 are one call each** into
  `samebytes.docs.links`, `.structure` (`one_h1=False`, because this file
  divides itself into parts with h1s), `.dashes` (`modules/*.py` as
  `prose_only`) and `samebytes.source.docstrings`. The lists of what they read
  (`DOCS`, `CAMPAIGN_DOCS`, `ROOT_PY`, `FIRST_PARTY_PY`) stay here, as do the
  docstrings saying why each list holds what it holds. `slugs`, `LINK`, `EM`,
  `EN` and `ORPHAN_COMMA` go.
- **Three fixes came with the move**, none of which finds anything in this
  repo today: a heading inside a code fence no longer makes an anchor (it
  could shift a real heading's `-1` suffix), a table that ends a file is
  checked, and an anchor into a markdown file the list does not name is
  checked.
- A named file not on disk is a finding inside each check's list, where it
  used to be counted beside it; the console lines lose their `NOT ON DISK`
  suffix and the run still fails on it.

| harness | result |
|---|---|
| `verify_docs.py` before and after, on this tree | checks 4, 5, 6 and 11 read the same: 534 anchors, 10 files, 41 files and 753 definitions, all clean; every other line identical; OK |
| planted, one per check: a broken anchor in `campaign/README.md`, a link to a missing file in `SPARK_SETUP.md`, a ragged table ending `CITATIONS.md`, an em-dash in a `modules/calc.py` comment, an orphan comma in `run.sh`, an undocumented function in `orbital.py` | each FAILED its check, naming the file and line |
| samebytes' own suite | 120 tests; 22 defects planted in a copy of the two new modules each FAILED its test |

## master v1.59.0 / mineral_value v1.17.0

**Stage 2's pricing leaves for [`spacevalue`](https://github.com/loggger101/spacevalue),
and neither pricing stage fetches a live price any more.** Stage 2 installs a
published price release, exactly as Stage 1 installs a published catalog;
Stage 3 prices fuel from a recorded quote snapshot. Every current number was
measured on tables built from the closes the two pins hold, so **no number
moves**. The Stage 2 table on disk differs only in its stamp, and the Stage 3
tables only in the stamp and the notes 1.23.x reworded on purpose.

### Why

A live quote cannot be fetched twice. Stages 2 and 3 re-fetched on every run
and overwrote the only copy of the prices every `.verify` baseline and every
archived cell was measured on, so CLAUDE.md's first rule was "never re-run
them", `campaign/stage2/` and `campaign/stage3/` filled with hand-frozen
copies, and `asteroid_pipeline/` with a dozen `_inputs_backup_*` folders.
`campaign/run_cell.py` had been refusing every cell, because its frozen set was
stamped 1.9.0 and the code had moved to 1.16.0.

### What moved, and where

- **spacecost `v0.13.0` -> `v0.14.0`** ([spacecost#34](https://github.com/loggger101/spacecost/pull/34)):
  `spacecost.quotes`, recorded quote snapshots with a `SHA256SUMS` line each;
  `SpacecostConfig.quote_snapshot`; `spacecost quotes record`. The data
  contract stays 1.23.6 and a default build is byte-identical.
- **spacevalue `v0.1.0`**, a new repository whose history is
  `modules/mineral_value.py`'s, filtered out of this one (58 commits from
  2026-08-05): the reference table, the eight destinations, utility, demand,
  the recorded metal quotes, and `prices-*` releases built from one snapshot
  and gated before upload. Data contract 1.17.0.
- **Published**: `prices-2026-10-07` (the seed, pinned here) and
  `prices-2026-10-26`, the first built from quotes recorded at the time.

### What changes here

- **`modules/mineral_value.py` is an installer.** `MineralValueConfig` keeps
  `delivery_destination` and gains `price_release`, `release_base_url`,
  `request_timeout`, `manifest_filename` and `subdir`; the live-source fields
  went with the pricing. Stage 2 fetches the manifest, refuses another data
  contract, downloads all eight tables, checks each sha256, caches them under
  `asteroid_pipeline/mineral_value/<tag>/`, and installs the destination's,
  checked again. It re-exports the spacevalue names this repo reads
  (`DELIVERY_DESTINATIONS`, check 6's judgement tables, the worked
  calculation's delivery names).
- **`modules/_release.py`**: the download, size and sha256 checks Stage 1 had,
  now shared by Stages 1 and 2. Stage 1's messages are unchanged.
- **Stage 3 pins `quote_snapshot = "fuel-2026-10-17"`** in place of
  `use_yfinance = True`.
- **yfinance leaves `requirements.txt`** and every `_REQUIRED_PKGS`: no stage
  fetches by default. spacevalue joins it, pinned to its tag, and check 7 holds
  both packages' five copies, and the price release's prose claims, as it
  holds spacecost's and the catalog's.
- **`campaign/run_cell.py` installs Stage 2** for the cell's destination
  (`run_pipeline.py --stages 2`) instead of copying a frozen table, and stops
  before Stage 4 if that fails. `worked_calculation.py` also searches the
  cached price releases for the table a row ran on.
- The dashboard's "Data sources" group shows the two pins.

### The seeds, and why nothing moved

Neither the fuel nor the metal quotes behind the tables on disk had been
recorded as quotes: the tables keep only the converted $/kg. Each converts
back to exactly one close (float32, as yfinance serves them) that reproduces it
bit for bit: HO=F and NG=F from the Stage 3 tables of 2026-10-17, GC=F, SI=F,
PL=F, PA=F and HG=F from the Stage 2 tables of 2026-10-07. Those closes are the
seed snapshots, `fuel-2026-10-17` and `metals-2026-10-07`, and each file's
`note` column says where it came from.

### Verified

| harness | result |
|---|---|
| spacecost from `fuel-2026-10-17` against `v0.13.0`'s live build fed the same closes through a stub yfinance | all seven CSVs identical, byte for byte |
| that build against the Stage 3 tables on disk | every column identical except `pipeline_version` and `notes` |
| spacevalue from `metals-2026-10-07` against this repo's mineral_value 1.16.0 fed the same closes | all eight destinations identical in every column but the stamp and date |
| the same against `campaign/stage2/mineral_value-1.15.0/` | the seven destinations it holds identical byte for byte once the stamp is swapped |
| `prices-2026-10-07` as published, built on a Windows runner | every table's sha256 equal to the locally built fixtures |
| spacevalue's CI rebuilding the eight seed tables | byte-identical on Windows, Linux and macOS at Python 3.12-3.14 |
| `run_pipeline.py --stages 23 --destination cislunar` | Stage 2's table differs from the one it replaced only in `pipeline_version`; Stage 3's tables only in `pipeline_version` and `notes` |
| `verify.py check` against a 1.58.0 baseline taken on the clean tree first | ALL CHECKS PASSED: the four cells MATCH bit for bit (151 of 151 columns each), as do prune on/off and serial/parallel; mass ledger, never-worse and market ceilings OK; check 6 recomputes all 59 installed cislunar rows through the pinned spacevalue: ALL IDENTICAL |
| spacecost's suite, spacevalue's suite | 291 passed; 71 passed, each with planted defects for every snapshot and release guard |
| `verify_docs.py` | OK |

### Found on the way

- **Below Python 3.12 the tables differ in one bit.** Two alloy yields, the
  iron in taenite and tetrataenite, are float sums, and Python 3.12 made
  `sum()` over floats compensated. spacevalue's CI found it on its 3.9 legs;
  spacevalue requires 3.12, and this repo already runs on 3.14.
- **A snapshot holds settled closes only.** While a market is open yfinance's
  last bar is the latest trade, which every live build here has always taken;
  `record` drops a bar dated today.
- **The synced folder refuses a directory swap.** A one-byte edit planted in
  the cached release was caught, and the re-download then failed replacing the
  cache directory (WinError 5, the trap Stage 1's staging comment records).
  The cache now replaces files, manifest last; the planted edit re-downloads
  and installs the same bytes.

### What did not change

- `campaign/stage2/`, `campaign/stage3/` and their replay scripts stay as the
  record of the cells that read them.
- The lock file still pins yfinance: it is the measured environment, and
  re-locking is a measurement of its own.

### The verification sheet's `--check` runs again (2026-10-26, no stamp)

**This is a fix to a check that could not run at all after master v1.58.0.**
v1.58.0 changed `ui_meta.CONFIG_SOURCES` so that each config maps to a list of
`(path, class)` pairs, base class first; Stage 3 has two, spacecost's
`SpacecostConfig` and then `TransportConfig`. `campaign/verification_sheet.py`'s
`field_docs` still read one pair, so `--check`, `--self-test` and every
rendered sheet stopped with `IndexError` before reaching the first dial.

- **`field_docs` walks every source the way `ui_meta.build_field_specs`
  does.** A later source's help replaces an earlier one's for the fields it
  redefines. Each field's defining line follows the same rule, so a citation
  names the class that actually defines the field: `quote_snapshot` at
  `modules/transportation.py:109`, `use_yfinance` at `spacecost/config.py:67`.
  A source outside this repo is cited from the top of its installed package,
  not by a site-packages path.
- **A wrong shape raises, and so does a missing class.** A config given as one
  pair, a bare path, or a class its file lacks now raises `TypeError` or
  `LookupError`, naming the config. `scrape_field_docs` answers `{}` for a
  class it cannot find, and an empty answer would have left every dial with no
  definition beside it.
- `modules/` and `master.py` are unchanged, so no number moves.

| harness | result |
|---|---|
| `verification_sheet.py --check` on the default row (2018 DT, `profitability_catalog.csv`) | OK: 90 of 90 quantities bit-exact, 394 of 394 substitutions match, 85 of 85 dials tabulated |
| `verification_sheet.py --self-test` | every planted defect caught (the dial ledger, placeholders, backing, the source test, the paper width) |
| `field_line` for every Stage 3 field the scrape returns, against the installed spacecost 0.14.0 | the two overrides at `modules/transportation.py`, the rest at `spacecost/config.py`, each on its `AnnAssign` line (the page itself cites only Stage 4 dials) |
| planted: `calc` as a single pair (the pre-v1.58.0 shape), `transport` as a bare path, `transport` naming `NoSuchConfig` | each raised, naming the config; restoring the sources cites `modules/calc.py:198` again |
| `verify_docs.py` | OK |

## master v1.58.0 / transportation v1.23.6

**spacecost `v0.12.0` -> `v0.13.0`, and Stage 3 stops mirroring it.** No value
moves: spacecost v0.12.1 to v0.12.6 changed `notes` cells only, and v0.13.0
removed three names this repo stopped reading. The transportation stamp
follows the data contract, 1.23.0 -> 1.23.6. `verify_stage3.py` is retired;
what it still held lives in spacecost's suite and in the pin guard.

### What moved upstream (spacecost 0.13.0)

- `validate_tables`, `TransportConfig` and `build_transportation_catalog` are
  gone. The first existed because the concatenated `master.py` rewrote the
  word `validate`, which master v1.57.0 retired.
- Its consumer contract lists what this repo reads now, including five
  `spacecost.delivery` names the worked calculation and verification sheet
  reach (one private, `_HYDROLOX`). Every `SpacecostConfig` field must carry a
  help comment, since this dashboard shows them. `verify_stage3.py` check 5,
  the flagless-propellant band, is a spacecost test.

### What changes here

- **`TransportConfig` is `spacecost.SpacecostConfig`** with two defaults
  overridden, `use_yfinance` (True: a stage fetches) and `output_dir`. The
  mirrored copy of its ten fields, `_check_config_surface` and `_as_spacecost`
  go; `pipeline_version` is inherited, so a repin moves it and nothing here
  does. A subclass rather than an instance with arguments, because the
  dashboard's reset and `run_pipeline.py`'s defaults banner read the CLASS
  default, which would have been spacecost's `use_yfinance=False`.
- **The dashboard** reads Stage 3's help from spacecost's `config.py`, with
  this file's two fields on top, and hides `isru_return_propellant`,
  `isru_processing_usd_per_kg` and `contingency_fraction` in the Stage 3
  section only: only spacecost's `mission_cost_breakdown` reads them, which
  nothing here calls. calc's dials of the same names stay.
- **The pin guard in `modules/_runtime.py`** (the old `verify_stage3.py` check
  6, folded in) reads pip's record of the install as well as the version: an
  install from another tag or revision is reinstalled in place with
  `--no-deps`; an editable checkout, a copy that shadows the install, and an
  install with no git record are refused, at any version, with the command
  that fixes them. The tag-moved sub-check and CI's spacecost checkout go;
  CI's `import master` step is the seam now.
- `from spacecost import validate`. `verify_stage3.py`, its CI steps, its
  `run.bat` / `run.sh` lines and its ratchet entries go.

### Verified

| harness | result |
|---|---|
| spacecost `v0.12.0` against `v0.13.0` | committed `reference/*.csv` as strings: only `notes` and `pipeline_version` differ; the numeric literals in `spacecost/*.py`, as a multiset: identical; fresh offline builds of all seven CSVs: every other column identical |
| `verify.py check` against a 1.57.0 baseline taken on the clean tree first | ALL CHECKS PASSED: the four cells MATCH, bit for bit, as do prune on/off and serial/parallel; mass ledger, never-worse, Stage 2 tables and market ceilings OK |
| the three hidden dials, each set far from its default | a build writes the same seven files byte for byte |
| the pin guard, readers patched, nothing installed | calc's list never probes spacecost; the tag with pip's record agreeing passes; another revision at the same version, and another version, reinstall with `--no-deps`; editable, shadowed and untracked installs are refused with no pip call |
| the pin guard, unpatched | this machine's install reads clean at `v0.13.0` and "revision" against `v0.12.0`; a real copy of the package first on `sys.path`, at the same version, is refused as shadowing |
| the first import after the repin | reinstalled `v0.13.0` (commit `0acfff2`) in place; numpy 2.5.2 and pandas 3.0.5 unmoved |
| `campaign/worked_calculation.py --verify --audit` | 90 quantities bit-exact, 0 DIFFER; 120 of 120 non-zero columns shown, 36 of 36 rates; OK, derivation reproduces the row |
| `verify_docs.py` | OK |

### What did not change

- The tables on disk stay at 1.23.0 (the rule: re-run Stage 3 when a row
  changes, not when a stamp does), so a Stage 4 run prints one `stamp_check`
  line until Stage 3 is next re-run. Nothing refuses on it: `preflight`,
  `run_cell` and the worked calculation's `transport_tables_for` (which picks
  by date) only report it.
- catalog `1.10.0`, mineral_value `1.16.0`, calc `1.32.0`.

### The verification toolkit moves to samebytes (2026-10-25, no stamp)

`tree_check.py`, `platform_check.py`, `.githooks/` and `verify.py`'s run
comparison move to [samebytes](https://github.com/loggger101/samebytes)
v0.1.0, a new repository that carries the moved files' history and serves
every repo in the synced folder (spacecost, AsteroidCatalog, quietlaunch and
quietqueue carry its hook since the same night).

- **`tree_check.py` and `platform_check.py` are shims**, bound to this
  repository (its root; `platform_reference.json` and this repo's commands in
  the printed advice), so every `import tree_check`, every command in the docs
  and launchers, and CI's steps stay as they were.
- **`verify.py`'s `_comparable`, `_csv`, `cell_hash`, `column_diff` and
  `_read_baseline` are one call each into `samebytes.frames`**; `_blanks` and
  `_isnan` go. The trap-history header stays as history.
- **The pin is the one line in `requirements-verify.txt`**, which
  `modules/_runtime.py` reads (never typed) and `install(["samebytes"])` holds
  exactly as it holds spacecost: missing or another tag is installed in place,
  an editable or shadowing copy is refused. A stage module never installs it.
  `verify_docs.py` check 7 holds it to that one line.
- **`.githooks/` is samebytes' packaged copy** (its header names samebytes),
  and a CI step, `samebytes hooks check`, fails on drift, CRLF, a missing
  `eol=lf` pin or a missing executable bit.

| harness | result |
|---|---|
| `verify.py check` against a baseline taken on the clean tree first (`--skip prune`) | MATCH on all four cells (151/151 columns, the 1.57.0 hashes), serial/parallel (8 workers, each importing the shim) MATCH, mass ledger 0 kg, never-worse 0 worse, Stage 2 tables identical, market ceilings clean |
| `samebytes.frames` against the old `verify.py` functions, in one process, over every `.verify` baseline cell | 108 of 108: the same frame, hash, canonical CSV and column diff; all 108 re-read hashes equal their `index.json` sha16 |
| `samebytes.parity.report` with this repo's hints against `platform_check.py`, every branch (all-match, libm, pandas, a defect, all three, host-only) | byte-identical output and exit code; `collect()` identical |
| `platform_check.py` before and after, on this host | byte-identical output |
| a same-length, same-mtime change to `LICENSE` | `git status` clean, `tree_check.py` exit 1 naming the file |
| check 7, planted | a second typed copy in README: FAILED naming both; the line removed from `requirements-verify.txt`: `tree_check` refuses at import |
| samebytes' own suite | 68 tests on Windows, Linux and macOS at 3.9/3.12/3.14 plus the installed wheel; 16 of the bugs behind them planted in a copy and each FAILED its test |

### samebytes v0.2.0: shared hash, provenance, `--lock` (2026-10-26, no stamp)

The pin moves to [samebytes](https://github.com/loggger101/samebytes) v0.2.0.
Nothing the model computes is touched (`modules/` and `master.py` unchanged).

- **Check 1 names the shared columns when a build and its baseline differ in
  columns.** A release that adds an output still prints DIFFER, as it must,
  and a second line gives the hash over the columns both carry and names the
  ones added or gone. It is computed only when the baseline re-reads to its
  own recorded hash, and says NOT COMPUTED otherwise.
- **`verify.py`'s provenance comes from `samebytes.provenance`.** `_git` and
  `_dirty_model_paths` go; `index.json` keeps `provenance.dirty_model`, and
  `_meta.environment` gains `system` and `machine`.
- **The eight round-trip comparison reads use `samebytes.frames.read_exact`**:
  `campaign/analyse.py`, `extra_checks.py` and `population.py`, four in
  `worked_calculation.py`, and `verify_stage1.py`. The frozen
  `campaign/stage2/mineral_value-1.7.1/replay.py` keeps its own call.
- **`platform_check.py --lock requirements-lock.txt`** lists each installed
  package against its pin. SPARK_SETUP.md now gives that command.
- **The last two copies in `verify.py` go** (a later PR the same day): check
  6's Stage 2 read is `read_exact`, and `baseline` records `cell_hash(df)`
  rather than its own sha256 of the text. A baseline taken afterwards records
  the same four hashes (`723d2451bef448ac`, `76dce7661ce6092f`,
  `04964d9e569ec610`, `248ee9891d7c0c96`), and check 6 reads 59 rows ALL
  IDENTICAL.

| harness | result |
|---|---|
| the only read whose arguments change (worked_calculation's single-designation read gains `low_memory=False`), old against new on three campaign cells, five designations and a 60,000-row slice each | 18 of 18 identical: values, dtypes and canonical CSV |
| `shared_line` on the `raw` baseline: same columns, an added column, an added column plus one ULP, a dropped column, an inexact re-read | none, MATCH (equal to the committed `723d2451bef448ac`), DIFFER, MATCH naming the column, NOT COMPUTED |
| `platform_check.py` without `--lock`, samebytes 0.1.0 against 0.2.0, with this repo's reference and with none | byte-identical output and exit codes |
| `--lock requirements-lock.txt` on this host, and in a venv built from the 2026-09-02 lock | 11 of 11 match; 9 of 11 differ, the nine track 0 counted |
| samebytes' own suite | 90 tests on Windows, Linux and macOS at 3.9/3.12/3.14 plus the wheel; 28 planted defects each FAILED its test |

### The lock is re-recorded on Python 3.14 (2026-10-26, no stamp)

`requirements-lock.txt` named the environment of 2026-09-02 (CPython 3.13.9,
numpy 2.2.6, pandas 2.3.3, pyarrow 24.0.0) while the baselines were taken on
this host under 3.14.6, numpy 2.5.2, pandas 3.0.5 and pyarrow 25.0.1, and
nothing recorded which produced them. It was settled by measurement, not
argued: an environment built from the old lock (a venv on 3.13.9) and this
host's, in one checkout at 087aef5, each building the four `verify.py` cells
and checking them against the other's.

- **All eleven lines move to this host's versions**, the Dockerfile to
  `python:3.14.6-slim-bookworm` and CI to 3.14; `platform_reference.json` is
  re-recorded here (every probe as before except `pandas.str_dtype`, `object`
  to `str`, which pandas 3 always reads).
- **`verify.py baseline` writes `_meta.environment`** (python, numpy, pandas,
  pyarrow, host), and `check` prints it, so the question cannot come up again.
- **The second machine moves to 3.14.6** and installs the lock; until it does,
  `platform_check.py` there reports the pandas dtype contract.

| harness | result |
|---|---|
| the old-lock environment's cells checked against this host's baseline | MATCH: 4 of 4 hashes, 151 of 151 columns, every invariant passes |
| this host's cells checked against the old-lock environment's baseline | MATCH: the same 4 hashes (`723d2451bef448ac`, `76dce7661ce6092f`, `04964d9e569ec610`, `248ee9891d7c0c96`) |
| `platform_check.py` in the old-lock environment against the old reference | all 18 probes match (the control) |
| `pip install --dry-run -r requirements-lock.txt` on this host | installs nothing |
| the full-catalog raw N = 1 cell in both environments | **not completed**: killed three times by a memory watchdog on a 15 GB host shared with other work, so rows outside the capped cells were not compared |

## master v1.57.0

**`master.py` is no longer generated.** Since the project began it was the four
modules concatenated by `build_master.py` into one file, so the pipeline could
be pasted into a Colab cell. Nothing pastes it any more, and the concatenation
had a standing cost: a whole-word rename table that rewrote comments and
strings too, a duplicate-name scan with its allowlist, a second copy of every
module change in every diff, a rebuild-and-commit-both rule, CI's sync step,
and a second package installer. `modules/` is now a package and `master.py` a
hand-written shim over it. No module's `pipeline_version` moves.

### What changes here

- **`master.py`** imports the four modules in stage order, binds the seven names
  the entry points have always used (`CALC_CONFIG = calc.CONFIG`,
  `validate_minerals = mineral_value.validate`, ...), keeps `MasterConfig`,
  the MASTER CONFIG READY banner and `run_full_pipeline` (extracted from the
  old build script's template and diffed against it, not retyped), and
  forwards every other `master.<name>` to the module that defines it through a
  module `__getattr__`. A name two modules bind to different objects is
  **refused** with both modules named (`master.CONFIG`, `master.validate`),
  where the concatenated file let the last definition win. `MASTER_VERSION` is
  the one place the master version is typed. `MASTER_AUTORUN` is gone; `python
  master.py` still runs all four stages.
- **`modules/__init__.py`** carries the two blocks the generated header ran
  before anything printed: the UTF-8 console fix and the spawned-worker quiet
  guard. It imports no module, because a Stage 4 worker now imports
  `modules.calc` alone instead of the whole pipeline.
- **`stamp_check`** found the other stages' configs through `globals()`, which
  only the concatenated file had. Under the package that lookup finds nothing
  and would have skipped every comparison in silence; `_CATALOG_PROVENANCE`
  now names the owning module and the version is read off `sys.modules`. A
  standalone `python modules/calc.py` still skips, as before.
- No master-level installer. Each module already installs its own
  `_REQUIRED_PKGS` and checks its spacecost pin at import, as it did when run
  alone; `_MASTER_REQUIRED` and `_MASTER_PIP_SPEC` go, so the spacecost pin is
  typed in six places, not seven.
- Three printed hints named a renamed config (`... in CALC_CONFIG`,
  `edit MINERAL_CONFIG.metals_api_key`) only because the build's rename rewrote
  strings too; they name the dataclass now. Console text, no stamp.
- `run.bat` loses menu option 7 and the `build` word (help is option 7), and
  `run.sh` its `build`. CI's rebuild-and-diff step becomes a hard
  `import master`.
- **`verify_docs.py`**: check 2 reads `MASTER_VERSION` and now also holds
  CLAUDE.md's `Current:` copy of it, which nothing checked; check 7 holds
  `requirements.txt` and `run.bat`'s probe to the union of the modules'
  `_REQUIRED_PKGS`, and CLAUDE.md's alias table to the shim's aliases; checks 6
  and 11 cover `master.py` and `modules/__init__.py`; and **check 18** reads
  every `master.<name>` the repo's own Python reaches (following an alias into
  a function's parameter, as `verify.py` passes it) and resolves each one on
  the shim.

### Verified

| harness | result |
|---|---|
| `verify.py check` against a 1.56.0 baseline taken on the clean tree first | MATCH on all four cells (151/151 columns, the v1.55.0 hashes), prune on/off and serial/parallel MATCH, mass ledger 0 kg, never-worse 0 worse, Stage 2 tables identical, market ceilings clean: ALL CHECKS PASSED |
| an import of the old generated file beside the shim | 358 top-level names compared; every one resolves. The differences are the intended ones (`stamp_check`, `_CATALOG_PROVENANCE`, the banner's version, the aliases' own names), fresh sentinels and caches, and the three printed hints above |
| `stamp_check`, planted | a doctored `minerals` stamp is reported through master; a standalone `calc` import skips it, as before; the real on-disk lag (Stage 2's CSV at 1.15.0, deliberate since 1.16.0 moved no row) gets the same line from the old file and the shim |
| `verify_docs.py` check 18, planted | `master.validate`, `master.no_such_name` and `m.CONFIG` reached through a parameter: all three FAILED |
| `verify_docs.py` check 7, before the doc edits | six pin copies found against "seven" in README and CLAUDE.md; check 2 caught versions.md's master row and a planted CLAUDE.md copy |
| a 3,000-row Stage 4 through `run_pipeline.py`, 4 workers | exit 0, empty stderr, no worker banner in the log |
| the dashboard, Stage 4 with `parallel_workers=4` | "4 worker processes" in its run log, 356 rows in 46.9 s, and no worker re-ran the app (the hazard `_spawn_environment` exists for) |
| `verify_stage1.py`, `verify_stage3.py` | both verified; Stage 3's reference check against a clean `v0.12.0` clone |

### What did not change

- catalog `1.10.0`, mineral_value `1.16.0`, transportation `1.23.0`, calc
  `1.32.0`: no CSV byte can move, and none did.
- spacecost stays at `v0.12.0`, the catalog at `data-2026-10-21b`.

### The stage modules share one preamble (2026-10-25, no stamp)

A stage module was standalone by construction so that it could be pasted into
Colab alone, and so every one carried its own copy of the same preamble.
Nothing pastes a module any more (master v1.57.0), so the copies are held once
in **`modules/_runtime.py`**, which each module imports first (as
`modules._runtime`, or as `_runtime` when run as a script):

- the UTF-8 console fix (five copies) and the spawned-worker quiet guard
  (`modules/__init__.py` and calc), both run when `_runtime` is imported, so
  `modules/__init__.py` is a docstring now;
- the install loop (four copies) as `install(required)`. Each module still
  passes its own `_REQUIRED_PKGS`, so check 7 still reads them;
- the spacecost pin guard (Stage 2 and Stage 3), inside `install()`. It is
  called, never run at import, and visits a pin only for a module that lists
  the package, so calc and every Stage 4 worker still never import spacecost.
  The pin is typed in five places, not six;
- `_default_output_dir` (four copies) as `DEFAULT_OUTPUT_DIR`, without its
  Colab branch, which sent output to `/content/asteroid_pipeline` on any POSIX
  host with a `/content` directory. Neither the Docker image (`/work`) nor
  SPARK_SETUP.md uses one;
- `_confirm_overwrite` (three copies) as `confirm_overwrite`. Check 15 keeps
  its gate tests (gated, before the build, exits on a refusal) and drops the
  comparison of the copies, since there is one.

mineral_value's `G0_M_S2`, which nothing read, goes too. That empties
`master.py`'s `_IDENTICAL_COPIES`, so the exception list goes and `_owner`
refuses every name two modules bind to different objects. `verify_docs.py`'s
module loader names its copies inside the `modules` package so their
`from . import _runtime` resolves. About 300 lines go net.

| harness | result |
|---|---|
| `verify.py check` against a 1.57.0 baseline taken on the clean tree first | MATCH on all four cells (151/151 columns, the 1.57.0 hashes), prune on/off and serial/parallel (8 workers) MATCH, mass ledger 0 kg, never-worse 0 worse, Stage 2 tables identical, market ceilings clean: ALL CHECKS PASSED |
| ten import probes (master, calc alone, a spawned worker, each module as a script, the output-dir variable), HEAD against the change | identical console output (200 lines, repo path normalised), spacecost never imported by calc, the worker silenced, every config on one output directory, `master.CONFIG` and `master.validate` still refused |
| the pin guard with its readers patched, nothing installed | calc's list never probes spacecost; the pinned tag passes with no pip call; another version reinstalls with `--force-reinstall --no-deps`; an editable one is refused with the command named |
| `verify_docs.py` check 7, planted | the tag changed in `_runtime.py` alone: FAILED |
| `verify_docs.py` check 15, planted | the gate neutered (`if False and ...`), `confirm_overwrite` renamed in `_runtime.py`, catalog's `sys.exit` removed: all three FAILED |
| `verify_stage1.py`, `verify_stage3.py` | both verified; Stage 3's reference check against a clean `v0.12.0` clone |

### Three stage-harness checks retired to the repo that owns them (2026-10-25, no stamp)

Each re-tested something the upstream repository already gates on every CI
run. The remaining checks keep their numbers, so a note that names one still
points at the same check.

- **`verify_stage1.py` checks 2 and 5**, the release's composition and PGM
  tables against their invariants, and with them the `taxonomy.json` fetch.
  AsteroidCatalog's `tests/test_traps.py` holds every property they held. The
  one it lacked, every PGM row a positive multiplier, was added there first
  (AsteroidCatalog #25), and #24 holds the shipped `PHASE_GROUP` and the
  manifest's `release_tag`. Check 3 still proves the installed `taxonomy.json`
  is the release's bytes.
- **`verify_stage3.py` check 4**, a rebuild compared with spacecost's committed
  `reference/` CSVs, which needed a source checkout at the pinned tag and
  failed on any sibling checkout that had moved past it. spacecost's
  `tests/test_parity.py` makes that comparison byte for byte (green at the
  `v0.12.0` commit), check 6 proves that commit is what is installed, and
  check 3 proves the adapter passes the output through unchanged.

| harness | result |
|---|---|
| each property checks 2 and 5 held, planted into AsteroidCatalog's `taxonomy.py` (a class summing past 1, a negative fraction, `Unknown` given a value, M at 0.80 metal, M at 5.30 g/cm3, a 0.0 PGM row, no M PGM row) | all seven FAILED a dedicated test in `tests/test_traps.py`; the 0.0 row fails only the new one |
| `verify_stage1.py`, `verify_stage3.py` before and after, diffed | the deleted checks' lines and the check count are the only differences; `verify_stage3.py` now passes beside a sibling spacecost checkout that is past the tag |
| `verify_docs.py` | OK |

### An unknown destination is refused, and calc's architecture table is held to the destination list (2026-10-25, no stamp)

- **A mistyped `delivery_destination` raises `ValueError`** naming the valid
  destinations, in Stage 2's `value_for_destination` and Stage 4's
  `delivery_architecture` alike. Both used to print a WARN and carry on at
  `earth_surface`, so a typo produced a full run of plausible prices or
  missions for a destination nobody asked for, and the warning scrolled past
  in the run log. No valid destination's path changes, so no number moves.
- **`verify_docs.py` check 17 holds `DELIVERY_ARCHITECTURES`' keys to
  `DELIVERY_DESTINATIONS`**, beside the launcher menus. A destination added to
  one table alone is one the pipeline offers and cannot run.

| harness | result |
|---|---|
| `verify.py check` against a baseline taken on the clean tree first | MATCH on all four cells (151/151 columns, the 1.57.0 hashes), prune on/off and serial/parallel (8 workers) MATCH, mass ledger 0 kg, never-worse 0 worse, Stage 2 tables identical, market ceilings clean: ALL CHECKS PASSED |
| a Stage 4 build with `delivery_destination="cislunr"`, output to a temp dir | `ValueError` from `delivery_architecture`, nothing written, no fallback line |
| both lookups on every valid key, padded and upper-cased, and on `"cislunr"`, `""` and `None` | all 8 resolve to their own row in each stage; all three refused in each |
| check 17, planted | `gto` removed from `DELIVERY_ARCHITECTURES`, and a `leo_typo` row added: both FAILED, naming the key |

## master v1.56.0 / catalog v1.10.0

**Stage 1 repins to `data-2026-10-21b`, AsteroidCatalog's data contract
1.10.0, crossing 1.9.0 on the way.** No code here changed: the catalog under
every stage did. The S complex's platinum group metals are worth half as much
again to a buyer on Earth, the primitive types carry a meteorite's carbon
instead of a comet's, and three spacecraft-visited bodies have their measured
volumes. Every number below is a sample.

### What moved upstream

- **AsteroidCatalog 0.11.0, data contract 1.9.0** (`data-2026-10-21`, never
  pinned here alone), five of General_Research's revision candidates:
  - `comp_pgm_enrichment` for the S complex, Q, K and L is computed, CI bulk
    PGM + Au over the class's metal fraction against the 37 ppm baseline:
    **1.0 to 1.55** for the S complex and Q, **1.16** for K, **1.86** for L
    (514,719 bodies). A chondrite's metal holds nearly all of its PGMs, so
    "chondritic" metal is richer than the iron-meteorite baseline, not equal
    to it.
  - K's metal is an octahedrite's alloy (kamacite 0.89, taenite 0.11) where
    it had been CV-like and taenite-rich, which nothing sourced.
  - Eros is sized by NEAR's shape volume (16.846 km, 2.67 g/cm3, where the
    blended 17.600 km gave 2.34), and the E fallback albedo is recounted.
- **AsteroidCatalog 0.12.0, data contract 1.10.0, published as
  `data-2026-10-21b`**, the pin: D, Z, T and P carry Tagish Lake's carbon,
  **0.04**, where they had a comet's 0.25-0.30; X and Xc, a mixture of P, M
  and E, go 0.08 to 0.02 (40,394 bodies). D and P ice stay, and C's metal
  stays at 0.01, now labelled a ceiling. Vesta and Bennu take Dawn's and
  OSIRIS-REx's volumes (522.99 km, 3.458; 0.48934 km, 1.195).
- Checked upstream against `data-2026-10-21` by value: exactly those rows
  moved and nothing else. Between `data-2026-09-29c` and it, JPL added 7,007
  bodies and refit orbits and H as usual. No column added or removed, and no
  provenance label is new.

### What changes here

- `CatalogConfig.catalog_release` `data-2026-09-29c` to `data-2026-10-21b`,
  and `pipeline_version` `1.8.1` to `1.10.0`, together.
- `verify_stage1.py` gains the census for `("1.10.0", "2026-10-21")`: 1.6.0's
  counts plus the 7,248 bodies JPL added since, every one sized
  `derived_h_orbit_albedo`. Planting one wrong count turns it red.
- Stage 2 and Stage 3 are not re-run; mineral_value 1.16.0, transportation
  1.23.0 and calc 1.32.0 are unchanged. The inputs before the repin are
  backed up under `asteroid_pipeline/_inputs_backup_2026-10-21_pre-v1.56.0/`;
  `data-2026-09-29c` itself stays downloadable at its tag.

### Measured (a sample, not a cell)

Every 400th body of `data-2026-09-29c`, **3,922 bodies**, cut byte for byte
from both catalogs (all 3,922 are in both). Each destination is priced from
its frozen mineral_value 1.15.0 table and the live spacecost `v0.12.0`
tables, the same files on both sides, and Stage 4 is the same build, so the
catalog is the only input that differs. On this cut the catalog moved
`comp_pgm_enrichment` on 1,271 bodies (S 1,251, K 8, L 5, Q 4, Sa, Sq and Sv
one each), `comp_carbon_fraction` on 97 (D 71, X 17, P 9), K's alloy, and one
body's H, 2026 SV12 (C, JPL's 21.122 to 21.130). `median` is among the bodies
that moved, as `median(r - 1)` with `r` the objective on `data-2026-10-21b`
over the one on `data-2026-09-29c`; negative is better.

| destination | cell | evaluable | moved | better | worse | median among moved | largest | best row |
|---|---|---:|---:|---:|---:|---:|---:|---|
| `cislunar` | raw N=1 | 3,442 | 34 | 26 | 8 | -0.104% | 3.242% | 2017 BN93 12.908x, unchanged |
| `cislunar` | default | 3,442 | 6 | 3 | 3 | -0.000% | 3.433% | 2006 WC30 7.66381x, unchanged |
| `earth_surface` | raw N=1 | 3,462 | 1,292 | 1,253 | 39 | **-18.058%** | 45.661% | 159584 26787.1x, unchanged |
| `earth_surface` | default | 3,462 | 1,261 | 1,252 | 9 | **-20.597%** | 40.504% | 159584 9502.13x -> **2018 RT1 9360.61x** |
| `leo` | raw N=1 | 3,460 | 1,292 | 1,290 | 2 | -0.006% | 4.394% | 2024 SE4 55.6239x -> 55.6205x |
| `leo` | default | 3,460 | 1,263 | 1,263 | 0 | -0.027% | 15.789% | 2006 WC30 20.0149x, unchanged |
| `lunar_surface` | raw N=1 | 3,436 | 1,290 | 1,252 | 38 | -0.001% | 32.055% | 416702 16.051x -> **2024 SE4 16.3519x** |
| `lunar_surface` | default | 3,436 | 1,262 | 1,252 | 10 | -0.003% | 6.031% | 2006 WC30 3.91638x, unchanged |
| `mars_orbit` | raw N=1 | 3,465 | 35 | 30 | 5 | -0.292% | 2.510% | 2024 SE4 15.1702x, unchanged |
| `mars_orbit` | default | 3,465 | 10 | 8 | 2 | -0.000% | 2.526% | 416702 5.46229x -> 5.46309x |
| `geo` | raw N=1 | 3,452 | 1,290 | 1,290 | 0 | -0.007% | 3.725% | 2006 WC30 49.7784x, unchanged |
| `geo` | default | 3,452 | 1,262 | 1,260 | 2 | -0.031% | 15.513% | 2006 WC30 9.38066x, unchanged |
| `mars_surface` | raw N=1 | 3,456 | 1,291 | 1,253 | 38 | -0.000% | 5.569% | 159584 4.56892x, unchanged |
| `mars_surface` | default | 3,456 | 1,268 | 1,255 | 13 | -0.001% | 11.790% | 2022 FP2 1.36339x -> 1.36338x |

- **The PGM factor is a terrestrial ledger.** Delivered to Earth, the S
  bodies improve by a median 18% raw and 21% beneficiated, Q likewise and L
  by 27-33%; 2018 RT1 (S) goes 11,837.8x to 9,360.61x and passes 159584 (M,
  unchanged at 2.0) as the default cell's best. In space a metal sells at the
  launch cost it avoids, and the same bodies move by hundredths of a percent
  at the median.
- **The carbon is worth something where carbon is a volatile.** At
  `lunar_surface` the raw D and P bodies get worse by a median 29% and 32%,
  and 416702 (D), the raw best at 16.051x, goes to 20.712x, so 2024 SE4
  (S, 16.3521x to 16.3519x) is the best row now. At `earth_surface` raw they
  get 28-46% worse. In orbit the same D and P bodies get slightly better, by
  a median 0.2-2%.
- **K gets worse wherever nickel sells**: 32% raw and 40% beneficiated at
  `earth_surface`, 2-8% at the surfaces; 2-7% better at `leo` and `geo`.
- **Nothing enters or leaves an evaluable set** at any destination, and every
  body that moved has a catalog input that moved. 2026 SV12, the one C body,
  moves 2-3.4% on its H revision alone.
- The full-catalog figures README quotes were measured on `data-2026-09-29c`
  and are not re-run here; at this pin they are dated, and `earth_surface`'s
  are the ones this moves.

These are samples; [THE SAMPLING RULE](LESSONS.md#the-sampling-rule) applies.

### Verified

| harness | result |
|---|---|
| AsteroidCatalog, `data-2026-10-21b` against `data-2026-10-21` | by value at 1e-12: exactly the predicted rows; audit clean; albedo tables current; density evidence no failures |
| Stage 1 install | 2,387,414,099 B as the manifest says; 1,575,889 rows x 102 columns, in 1 min 11 s |
| `verify_stage1.py` | 6 checks, 0 wrong, census reproduces; a planted wrong count reports NOT VERIFIED |
| `verify.py invariants`, the new catalog | mass ledger 0 kg on all four cells, never-worse 0 exceptions on all three pairings, Stage 2 tables identical (59 rows), 34/34 phases resolve to a market, ceilings 0 |
| the A/B above | 28 cells, no `MISMATCH` in any log, every mover explained by a catalog input |
| `verify_docs.py` | every check |

### What did not change

- mineral_value `1.16.0`, transportation `1.23.0`, calc `1.32.0`: no Stage 2,
  3 or 4 computation moved. A run at this pin is not comparable with one at
  `data-2026-09-29c` without saying so.
- spacecost stays at `v0.12.0`.

## master v1.55.0 / calc v1.32.0 / transportation v1.23.0

**Making ISRU propellant costs energy and a plant, and the flat $50/kg that
stood in for both is retired.** Hydrolox made at an asteroid paid for liberating
its water, and for everything after that (splitting it and liquefying both
gases) a flat, unsourced $50/kg with no watt and no kilogram behind it: defect
class 1 the other way round, a price with no mass. It now pays in energy
through the array and in a plant on the rig, from sourced Stage 3 rows. **On
the samples below it makes one row worse**, the one hydrolox ISRU winner, and
the rows that fly water ISRU a fraction of a percent better, because the $50/kg
had been billed on them too. That is a finding about the population: see
[what the ISRU share was](#what-the-isru-share-was).

### What moved upstream (spacecost 0.12.0)

Data contract **1.22.0 -> 1.23.0**: a new column and a new row, and no existing
value moves.

- **`isru_processing_wh_per_kg`** (propellants): energy per kg of propellant
  MADE, on top of liberating the water. **Hydrolox 15,200 Wh/kg**, the low end
  of a band, by owner decision:

  | term | source | per kg at O/F 6 |
  |---|---|---:|
  | electrolysis | DOE HFTO, *Technical Targets for PEM Electrolysis*, system 55 kWh/kg H2 (2022 status) | 7.86 kWh |
  | H2 liquefaction | W. Johnson (NASA GRC), AIAA ASCEND 2023, NTRS 20230014839: 35 kW for 0.3 kg/h through one 20 K cryocooler, up to 3x less pre-cooled | 5.56 to 16.7 kWh |
  | O2 liquefaction | same, under 2 kW for about 0.96 kg/h | at most 1.79 kWh |
  | band | | **15.2 to 26.3 kWh** |
  | cross-check | Kleinhenz & Paz, *A Lunar Water ISRU System Study for Human-Scale Propellant Production*, PTMSS/SRR 2021, NTRS 20210016820: 46 kW to make 10 t of O2 and 1.67 t of H2 in 225 days | 21.3 kWh |

  The rows that burn their feed as it comes (resistojet, water ion,
  solar-thermal steam, mass driver) state **0.0**; ALICE states NaN, its metal
  half having no source, and is gated out. An ISRU row with no entry raises.
- **ISRU propellant plant throughput** (ops): **7.28 kg of propellant per year
  per kg of plant**, band 7.28-13.3. It is the electrolysis and liquefaction
  half of the same lunar study (2.6 t for 11.67 t in 0.616 yr), excavation
  excluded because the rig already is that, and tanks included, so an upper
  bound on mass, taken by owner decision over a radiator-only floor. The high
  end is Kleinhenz & Paz 2017 (AIAA 2017-0423), a whole Mars CH4/O2 plant.

### What moves here

- **calc 1.32.0**: `model_isru_processing` (True) adds the energy to the
  processing draw over the stay, in the sizing loop and at the settle-up, and
  flies the plant in `hardware_total_kg`, costed at the rig's rate exactly as
  v1.25.0's refinery is. The loop derives the plant from the propellant made and
  the stay, both already in its state, so the state tuple whose order is
  load-bearing is untouched. `isru_processing_usd_per_kg` goes **50.0 -> 0.0**.
  New columns `isru_plant_kg` and `isru_processing_power_w`. Both settings join
  `verify.py`'s reset list, and the mass ledger counts the plant.
- **transportation 1.23.0**: the stamp follows the data contract.
- **The worked calculation and the verification sheet** derive the plant and
  its draw, and settle both settings off the ROW: a charged plant is always
  positive, so `isru_plant_kg` > 0 says the term ran, and the flat $/kg a run
  billed is `return_prop_cost_usd` over `m_return_prop_kg`, which keeps every
  archived ISRU row deriving at $50.
- **Stage 3 on disk**: rebuilt by replaying the three fuel quotes the live
  `propellants.csv` recorded (2026-09-28), no network. Against the live set it
  differs in exactly the stamp, the date, the new column and the new row, in
  all seven files, the 84,132-row summary included. The 1.22.0 set is frozen as
  `campaign/stage3/spacecost-0.10.0/` and backed up under
  `asteroid_pipeline/_inputs_backup_2026-10-17_pre-v1.55.0/`. Stage 2 did not
  move.

### Measured

Stage 4 at calc 1.31.0 (the model before) against calc 1.32.0 (the defaults
after), on the same bodies: a 20,000-row cislunar raw stride and 4,000-row
strides elsewhere, each destination priced from its frozen mineral_value 1.15.0
table (the cislunar one is byte-identical to the live table). `median` is among
the bodies that moved, as `median(r - 1)` with `r` the after objective over the
before. THE SAMPLING RULE applies: these are samples.

| destination | cell | rows | ISRU before (hydrolox) | ISRU after (hydrolox) | moved | better | worse | median among moved | largest | winner |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `cislunar` | raw N=1 | 17,644 | 1 (1) | 0 (0) | 1 | 0 | 1 | +26.609% | 26.609% | 510529 12.9075x, unchanged |
| `cislunar` | default | 3,517 | 0 (0) | 0 (0) | 0 | 0 | 0 | - | - | 356991 7.39609x, unchanged |
| `leo` | raw N=1 | 3,533 | 21 (0) | 21 (0) | 21 | 21 | 0 | -0.035% | 0.067% | 356991 48.5461x, unchanged |
| `leo` | default | 3,533 | 50 (0) | 50 (0) | 50 | 50 | 0 | -0.065% | 0.124% | 356991 19.8366x, unchanged |
| `earth_surface` | raw N=1 | 3,532 | 2 (0) | 2 (0) | 2 | 2 | 0 | -0.042% | 0.060% | 356991 23309.2x, unchanged |
| `earth_surface` | default | 3,533 | 0 (0) | 0 (0) | 0 | 0 | 0 | - | - | 356991 6447.04x, unchanged |
| `lunar_surface` | raw N=1 | 3,508 | 0 (0) | 0 (0) | 0 | 0 | 0 | - | - | 356991 12.21x, unchanged |
| `lunar_surface` | default | 3,508 | 0 (0) | 0 (0) | 0 | 0 | 0 | - | - | 181771 3.65372x, unchanged |
| `mars_orbit` | raw N=1 | 3,530 | 4 (0) | 4 (0) | 4 | 4 | 0 | -0.032% | 0.054% | 99932 15.1743x -> 99932 15.1661x |
| `mars_orbit` | default | 3,530 | 2 (0) | 2 (0) | 2 | 2 | 0 | -0.061% | 0.078% | 99932 5.62109x, unchanged |
| `mars_surface` | raw N=1 | 3,529 | 5 (0) | 5 (0) | 5 | 5 | 0 | -0.030% | 0.032% | 356991 4.02474x, unchanged |
| `mars_surface` | default | 3,529 | 3 (0) | 3 (0) | 3 | 3 | 0 | -0.040% | 0.041% | 356991 1.29408x, unchanged |
| `geo` | raw N=1 | 3,523 | 1 (0) | 1 (0) | 1 | 1 | 0 | -0.043% | 0.043% | 672947 49.6394x, unchanged |
| `geo` | default | 3,523 | 5 (0) | 5 (0) | 5 | 5 | 0 | -0.062% | 0.127% | 2025 WG14 9.17387x -> 2025 WG14 9.16846x |

What moves is the flat $50/kg coming off water ISRU (better, by at most
0.13%) and the one hydrolox ISRU winner getting worse; every winner is the same
body, and the two whose objective moves fly water ISRU. `mars_surface` and
`geo` were measured the same way on 2026-10-17, after the rest.

### What the ISRU share was

The brief that started this quoted ISRU at 6-10% of the 2026-09 cislunar
population, and the live calc 1.26.0 default cell has hydrolox ISRU on 17% of
its rows. **At calc 1.31.0 it wins none of a 3,517-row default sample and one
raw row in 17,644.** The 241 bodies of that sample that flew it at 1.26.0 all
fly xenon now, at a median 0.044x their 1.26.0 objective: they were hopeless
rows (median 345x) whose electric candidates were refused by the cliffs calc
1.27.0-1.29.0 removed. Reverting all three (`repair_settled_overshoot`,
`damp_sizing_loop`, `launch_capacity_rtol = 0.0`) on the same sample gives back
the same 1,520 evaluable rows and **241 hydrolox ISRU winners (15.86%)**, which
is what says so; which of the three carries it was not isolated.

**In that counterfactual the charge is load-bearing**: all 241 lose ISRU, 78
leave the evaluable set (ISRU was the only mission that closed), and the other
163 get worse by a median **+76.66%** (p10 +23.52%, p90 +3,128%), switching to
water ion (117), methalox (45) and krypton (1). The cell's best does not move.
With the flag off and $50 restored, the new code reproduces the original
model on all 18 compared columns of all 1,520 rows.

Also measured before the decision, with the energy alone: 15.2, 21.3 and
26.3 kWh/kg, and the two plant-mass ends, all moved exactly the same rows by
exactly the same amounts at the current release, because the energy alone
already removes hydrolox ISRU from every row it touched.

### Not charged, and recorded

- **ISRU boil-off.** calc exempts ISRU propellant from boil-off because it is
  "made on departure"; it is made over the whole stay, so the first hydrogen is
  held for about a year and boils or needs a 20 K cryocooler the whole time.
  Inert while charged hydrolox ISRU wins nothing, and a zero-boil-off cooling
  model needs a source of its own. In
  [MODEL.md](MODEL.md#gaps-in-what-the-model-charged-for) beside the boil-off
  model.
- **ISRU methalox** stays declined (CLAUDE.md, "Measured and declined"). The
  other condition its row named, pricing the plant for hydrolox, is met here
  and only strengthens the decline.

### Verified

- `verify.py check` against `.verify/baseline-1.54.0`: all four cislunar cells
  are identical on **149 of 149 shared columns**; the hash differs only because
  the frame gained two columns (`a95b5788fd9a4fed` / `7ba9578e8ec2b9dd` /
  `ee9836ea14224e80` / `1d004d5625a75183` are the new full-frame hashes).
  Pruned and unpruned search MATCH on all four, so the pre-filter is still
  sound with the plant in the hardware; serial and parallel MATCH; the mass
  ledger, never-worse, Stage 2 and ceiling checks pass. ⚠️  It prints **NOT
  VERIFIED** on provenance alone: the baseline was taken over the uncommitted
  methalox comments in `modules/calc.py` and `master.py`, and its four hashes
  are byte for byte the ones committed for v1.53.0 above.
- No row of any sample flies hydrolox ISRU at the defaults, so the plant was
  exercised on a forced cell: hydrolox the only propellant and the architecture
  search off, which flies ISRU wherever the rock has water. Body 181771 carries
  a 585 kg plant and a 7.38 kW processing draw (1,065 kg made at the 0.25-year
  stay floor). It derives with **0 DIFFER of 94 quantities** through
  `worked_calculation.py --audit`, every non-zero column and all 36 reference
  rates shown, and `verification_sheet.py --check --self-test` reproduces all
  370 substitutions and tabulates all 85 config dials. An archived calc 1.26.0
  ISRU row (2015 KQ57) still derives with 0 DIFFER against its frozen Stage 2
  and Stage 3 epochs, $50/kg included.
- spacecost's suite (264 passed); `verify_docs.py` clean; `verify_stage3.py`
  against the pinned `v0.12.0` tag: all six checks pass, installed from the
  tag at `e0f1328` (`--no-deps`), byte-identical through both paths and
  matching spacecost's committed CSVs. The fast `verify.py check` was re-run
  after the `mars_surface` and `geo` cells and reproduced 149 of 149 on all
  four cells, the same four hashes.

### An audit of the tooling around the model (2026-10-18, no stamp)

A sweep of everything that is not the model: the campaign readers, the
dashboard, the git hooks, and the comments that point readers somewhere.

- **`campaign/population.py`'s `truthy` (and `rig_bounds.py`'s copy) tested
  `dtype == object`**, which pandas 3 answers False for a text column, so a
  flag column read back as `str` fell through to `.astype(bool)` and read
  every row True: `[True, False, False]` came back `[True, True, True]`. Both
  now test `dtype.kind in "OU"`, the idiom CLAUDE.md prescribes. Unreachable
  from today's callers, which read without `dtype=str`.
- **`.githooks/drive-restat.sh` looped over `$(git ls-files -m)`**, which word
  splitting cut `_START HERE.vbs` into two names that both failed `-f`: the one
  tracked path with a space in it could never be repaired, and the hook said
  nothing. It reads one path per line now. Planted in a scratch repo with git
  shimmed to report the path as modified: the old hook repairs nothing, the
  new one repairs it, and a genuine edit to the same file is left alone.
- **`ui.py` reads `designation` as text** in both catalog loads, and the orbit
  join compares text with text; an uncapped run's estimate is costed over
  `MEASURED_CELL_ROWS`, the catalog the measured rates are per row of, where it
  used a typed 2026-08-08 count of JPL's table.
- **Comments that pointed into CLAUDE.md** for text it moved to LESSONS.md or
  here on 2026-10-17 now point there, and the Dockerfile and CI header no
  longer argue with claims CLAUDE.md stopped making. Two unused imports go.

**Verified.** `modules/calc.py` and `master.py` are AST-identical to the
release with docstrings stripped (the diff is comments), so no stamp moves.
`verify.py check --skip prune parallel` against a baseline taken on the clean
tree before any edit, whose four hashes are the four above: 151 of 151 columns
identical and MATCH on every cell, and checks 4 to 7 pass. `verify_docs.py`,
`verify_stage1.py`, `verify_stage3.py` and `tree_check.py` pass; the dashboard
renders headless under `streamlit.testing` with no exception.

### A second pass: launchers, campaign readers, Stage 1's manifest, verdicts (2026-10-18, no stamp)

- **`run.bat` probed for `pyarrow`**, which left `_MASTER_REQUIRED` at master
  v1.36.0, and not for `spacecost`, so a machine without pyarrow was offered
  the install on every launch and the install never brought it. The probe is
  `_MASTER_REQUIRED`'s import names now, and `verify_docs.py` check 7 holds it
  there. The same block prompted and paused before dispatch, so `run.bat
  quick` on a host missing a package would hang a scheduled job; with an
  argument it now installs without asking and fails with a code.
- **`run_pipeline.py`'s long-run prompt** said the default cell "has never
  been measured end to end -- budget days, not hours". It quotes the cell's
  measured time now, read off `expected_cell_seconds`, which returns None for
  `gto` instead of raising.
- **`campaign/analyse.py`'s mass ledger was the three-term identity** from
  before the flown refinery, so every calc 1.26.0 archive read as a defect
  class 1 failure (574 kg on the `lunar_surface` re-measurement). It is
  `verify.py` check 4's identity now; that archive reads 0 kg, and so does
  the 2026-09 cislunar 2x2, whose cells carry neither new column.
- **Stage 1 read its manifest at import and raised on a truncated one**, so
  `import master` failed, the reinstall included. An unreadable manifest now
  means nothing is installed; the manifest is written in the staging
  directory and moved into place; a release with no rejects file removes the
  previous release's.
- **Three verdicts hid a skip.** `verify.py` printed ALL CHECKS PASSED under
  `--skip prune parallel`, `verify_stage3.py` printed VERIFIED with check 4
  skipped, and `verify_stage1.py` showed its skip only as a smaller count.
  Each now names what it skipped (exit codes unchanged), and `verify.py`
  check 6 fails rather than passes when there is no Stage 2 catalog.
- Stage 2's closing banner counts the prices quoted live and warns when a
  live source was on and quoted none; the dashboard's runtime blurb counts
  its destinations and names the one never run.

**Verified.** `verify.py check --skip prune parallel` against the same clean
baseline: 151 of 151 columns identical and MATCH on all four cells, checks 4
to 7 pass, and the verdict names checks 2 and 3 as skipped. Each fix was shown
failing first: `run.bat` under `cmd` with a missing package planted (the
argument path now exits 1 with no prompt, the menu path still asks), check 7
against the old probe, a 40-byte manifest against the import, a fake 5-row
release against the install path, and the calc 1.26.0 archive against the
ledger. `verify_docs.py`, `verify_stage1.py` and `verify_stage3.py` pass; the
dashboard renders headless with no exception.

### A third pass: the build header, the run banner, checks that cover their copies (2026-10-18, no stamp)

- **`master.py`'s header named the module versions it was built from, typed
  into `build_master.py`**, and they were seven to thirteen releases stale
  (calc 1.19.2 against 1.32.0, Stage 1's contract 1.3.0 against 1.8.1). The
  build reads each module's `pipeline_version` now and fails if a module
  declares none or the header loses a slot.
- **CLAUDE.md's rename table listed `merge_sources -> merge_mineral_sources`**,
  a rename `build_master.py` dropped at master v1.36.0. `verify_docs.py`
  check 7 now holds the table to the build's `word_replace` calls in both
  directions.
- **`run_pipeline.py`'s banner left out the four calc 1.22.0 flags**, so a
  run with `--reliability`, `--learning-curve`, `--cost-of-capital` or a
  surplus override could print "Every setting above is the pipeline default"
  (Stage 4's own banner names them, but prints at import, before a flag is
  set). Each is a banner row now, marked against its dataclass default.
- **The launchers' destination menus were checked by nothing**; check 17 now
  holds `run.bat`'s and `run.sh`'s lists to `DELIVERY_DESTINATIONS`.
- **`tree_check.py` run standalone printed `OK  TREE VERIFIED` and exited 0
  on a skip**, so CI's step, whose stated job is to show the skip path is not
  the one running, could not have told. A skip now prints NOT VERIFIED and
  exits 2; harness callers still pass through it. `verify_stage1.py`'s count
  stops counting the tree check as a numbered one.
- **`launch_ui.py` without tkinter opened the browser and reported the
  dashboard up** whether the server had answered, died at import or timed
  out. It reports which, with the log tail, and exits 1.
- **`campaign/memwatch.py` died on another account's python process**:
  `psutil.process_iter` fills a denied attribute with None rather than
  raising, and `None.rss` is not one of the exceptions it caught.
- Typed sizes went with the catalog that had them: the pinned release unpacks
  to 2.2 GB, and code, CI and docs still said 862 MB, 868 MB, 0.9 GB or
  1.2 GB in the present tense. Each now says what it means without a figure,
  except SPARK_SETUP.md's budget table, which names the release; the
  historical accounts keep theirs. `run.bat` said the first run downloads
  ~500 MB (the asset is 325 MB). Unchecked counts in prose (the CSV writers,
  Stage 3's dials) became the lists they count, and stale reasons in
  `run.sh`, `master.py`'s console note and `ui_meta.py`'s `PATH_FIELDS` went.

**Verified.** `verify.py check --skip prune parallel` against the same clean
baseline: 151 of 151 columns identical and MATCH on all four cells (the
v1.55.0 hashes), checks 4 to 7 pass, checks 2 and 3 named as skipped. Each fix
was shown failing first: the build against a malformed `pipeline_version` and
a missing header slot; check 7 against the real stale row and a planted rename;
check 17 against menus missing `gto` and `leo`; the old and new banners under
`--surplus-fraction 0.25`; the old and new `tree_check.py` outside a repo; the
old and new `launch_ui.py` with tkinter blocked and a server that dies or
hangs; the old and new `memwatch.py` against a denied process.
`verify_docs.py`, `verify_stage1.py` and `verify_stage3.py` pass.

### A fourth pass: the campaign harness, and checks shown to fail (2026-10-18, no stamp)

- **`campaign/results.csv` was started under an older `run_cell.py` FIELDS**:
  `surplus_kg` joined the list the day after the 2026-09 campaign finished,
  and `DictWriter` writes by position under whatever header the file has, so
  the next row appended would have put every value from `surplus_kg` on one
  column to the right of its name. `run_cell.py` now refuses, before the
  run, to append to a ledger whose header is not its FIELDS, and says to
  start a new one.
- **A cell whose extraction failed died in its own summary line** (`:,` on
  the blank it left), after the run and the archive and before the ledger
  row, so `run_queue.py` would have re-run it forever. The summary prints
  only after a successful extraction.
- **`run_queue.py --only` with a misspelt destination ran nothing and printed
  "nothing outstanding"**, exit 0; `analyse.py` read a misspelt name as "no
  cells archived yet". Both refuse an unknown name. `analyse.py` and
  `population.py` import the queue's `DESTS` instead of typing a third and
  second copy, one of which said "all seven" while the model had eight.
- **README's `delivery_destination` row listed seven destinations, without
  `gto`.** Check 17 now reads that row too.
- **Check 3's two prose patterns matched nothing**: README's wording had
  moved, so its surviving table-size claim was unread while the check
  reported "0 wrong". The patterns follow the current sentence, and a
  pattern with no match is now a failure.
- **CLAUDE.md said check 12 fails on one shared measurement**; it needs a line
  sharing three distinctive figures, by design. The sentence says so.
- Smaller: `SPARK_SETUP.md` described running a campaign the guards now
  refuse (it says why, and what a new campaign needs), "the four writers"
  and "a twenty-cell campaign"; `CITATIONS.md` put psutil in
  `requirements-ui.txt`, which carries only streamlit; the lock file's psutil
  note missed `_supervisor.py`; README counted Stage 3's CSVs as six (check 3
  of `verify_stage3.py` compares seven) and its dials as ten, unchecked;
  `verify_docs.py`'s docstring had check 4 on "all three files" and check 17
  on "seven rows"; `run_cell.py`'s docstring named the 2026-08 epoch.

**Verified.** `verify.py check --skip prune parallel` against the same clean
baseline: 151 of 151 columns identical and MATCH on all four cells (the v1.55.0 hashes), checks 4 to 7 pass, checks 2 and 3 named as skipped. No module changed, and `build_master.py` leaves
`master.py` as committed. Each fix was shown failing first: the old and new
`run_cell.py` driven in a sandbox with a cell that has no evaluable row and
with the committed ledger's header; the old and new `run_queue.py --only
cislunr` and `analyse.py cislunr`; check 17 against the real README row and
one missing `leo`; check 3 against a wrong count and a reworded sentence.
Every `verify_docs.py` check except 10, 14 and 16 was then fed one planted
defect in a scratch copy of the tree, and each failed except check 12 on a
single shared figure, which is the case it is built to let through.
`campaign/worked_calculation.py --verify` (90 quantities bit-exact) and
`campaign/verification_sheet.py --check --self-test` pass, as do
`verify_docs.py`, `verify_stage1.py`, `verify_stage3.py` and `tree_check.py`.

### What stands behind each row of the verification worksheet (2026-10-19, no stamp)

The origin check held every input to naming a file and a row, which says
where a number was READ, not whether anything outside the repo stands behind
it: a config dial, a constant typed into the derivation and a utility factor
all passed it. `campaign/verification_sheet.py` gains a last part, "Backing,
row by row", with one entry per tag: where the row was read from, the
published source it rests on, and how the page verifies it (the steps that
spend it, whether its substitution re-evaluates, which of the run's compared
columns it equals).

- **A source is recognised, not asserted.** A sentence of a citation counts
  when it carries a label (`Anchor:`, `Source:`), an author (`et al`, two
  names and a year), a link or DOI, or a name on `SOURCE_NAMES`; the
  sentences that matched are quoted, so a weak match is visible. Utility
  factors, inputs not measured for this body, minerals Stage 2 has no quote
  for, and settings or constants whose comments name nothing are marked
  **(needs backing)**, on the entry and on the row. A step is marked when it
  spends such an input, with a count of those upstream.
- **Textbook relations are cited by formula** (`RELATIONS`): the rocket
  equation, vis-viva and the orbital relations, jet power and thrust, and
  the H-to-diameter relation, against the three references CITATIONS.md
  section 4 now lists.
- `check_substitutions` evaluates through `reproduces()`, which the entries
  share; its counts are unchanged.

**Audited before release**, by running the source test over every notes
field in the frozen Stage 2 and Stage 3 tables and every config comment,
and by rendering one winner per destination and ore state (15 pages):
- Sentences naming an agency to DENY a source ("NASA / SpaceX have not
  published a per-kg PICA-X cost"), and history ("Until v1.16.0 this row
  ..."), were counted as sources; `_NO_SOURCE` refuses them, unless the
  sentence carries an explicit `Source:` label.
- Real sources were missed: vendor user's guides and manuals, "(SpaceNews
  2024)", "per Reuters analyst consensus". Attribution in parentheses,
  document kinds and eight more names now count; the splitter no longer
  breaks "J. Eng." (and does not take "NEXT-C." for an initial).
- A table row whose notes sourced nothing fell through to a scan of its
  whole citation, which credited `operator Blue Origin`. Reference rows are
  decided on their notes alone.
- **The frozen spacecost 0.5.0 table cites "NASA Money-Mass-ematics 2023" for
  beneficiation energy, which the installed release withdrew** ("a grades
  7-8 classroom worksheet ... that never mentions beneficiation"). The page
  reads the installed tables' retractions and refuses a source they name, so
  that input is now flagged on every beneficiated page.
- Column matches were made on any float but 0 and 1, and small round
  numbers collided (the fleet of 2 "equalled" `ep_thrust_yr`). A match now
  needs four significant digits; what remains across the 15 pages are true
  equalities (feed equals payload on a raw mission).
- `RELATIONS` missed the Mars and GEO spellings (`mu_M`, `v_inf,M`, `R_GEO`,
  a law of cosines written with `cos eps`); it now matches every textbook
  formula on the 15 pages, and every entry matches one.

**Measured** on the default winner (2018 DT, calc 1.26.0 row): of 131
inputs, 27 name a source, 5 are derived on the page and 99 need backing; 94
of 206 steps spend one. The PDF is 48 pages on letter.

**Verified.** `--check --self-test --pdf` passes every check it did before
(394 of 394 substitutions, 131 of 131 origins, 512 of 512 numbers traced, 85
of 85 dials). The new check reads the rendered page both ways (every tag has
one entry, every entry names a tag, every flag is on its row); on the 15
audit pages every in-page link resolves and the ledger's markup balances.
The self-test deletes one entry and one inline flag and is caught each time,
feeds the source test a sentence with a source, one without and one denying
one, and plants a citation for each branch no mission on disk reaches (an
operator field, a source in a citation's own words, a value not measured, a
mineral with no quote, a live source beside a withdrawn one); the last
failed on the "NEXT-C." split before it was fixed. `--every-winner` fails
only the six LEO cells on `c_ISRU`'s origin, which it failed before this
change.

### The verification worksheet's layout: words break at joints, tables are not nested (2026-10-19, no stamp)

The printed worksheet split 552 words across lines, most mid-letter
(`max_mini` / `ng_fractio` / `n`, `THROUG` / `HPUT`). The cause was
`overflow-wrap:anywhere` on the wide tables, there so the dial ledger's
unspaced field names and paths could not push the table past the paper. It
also let every column shrink to one letter, and the browser gave the width to
the longest description. Changes, all in `campaign/verification_sheet.py`:

- **Break points are in the markup.** `typeset()` marks them in the page that
  is written and measured, never in the one the text checks read (those
  strip tags to a space). A token over 20 characters may break after `_`,
  `/` or `\` that leaves at least 5 characters on each side, so there is no
  `duration_` / `yr`. A shorter hyphenated token (a date, `E-chondrite`)
  does not break. It raises if it changed any visible character. The wide
  tables use `break-word`, which breaks only a token with no joint.
- **Blocks sit between the step tables, not inside a row of one.** Nested,
  a table lost the tag column's width and wore the step header over
  columns that did not match it on every page it reached. Rows are kept
  whole in print, so the dial ledger was also pushed to page 2, leaving a
  third of page 1 blank. Prose before a part's first step or after its
  last is set as a paragraph, so the header sits on a step.
- The dial ledger's group headings span the row (`grouped()`); the header
  card's labels and each contents entry stay on one line; the value
  header is right-aligned over its values.

**Measured** on the default winner (2018 DT): in the print layout at
letter's 763 px, 0 words now break mid-letter, 223 break at a marked joint
and 10 at a hyphen inside a long token. The PDF is 44 pages on letter
(was 48).

**Verified.** `--pdf --print-test --self-test` passes every check with the
same counts as before (394 of 394 substitutions, 131 of 131 origins, 512 of
512 traced, 85 of 85 dials, 337 of 337 backing entries), and the paper check
finds nothing past the edge and no row taller than a sheet. Its self-test
still catches a planted block twice the paper's width. `verify_docs.py` and
`tree_check.py` pass. The PDF was rasterised and its pages read for the
ledger, the step tables, the payload, market and search tables, and the
backing part.

### The verification worksheet's text: one number one way, no colour glyphs, nothing said twice (2026-10-19, no stamp)

A read of all 44 printed pages found defects in what the worksheet says, not
in its layout. Changes, in `campaign/verification_sheet.py` unless named:

- **A worked-out table prints its cells at the working's precision.** Cells
  were rounded to ten figures beside a working that spent twelve, so a row
  showed `230.4205643` in one cell and `230.420564301` in the next. The
  element, yield, phase-value, hold, market and sale tables now match their
  workings; the fixed-point and payload-cap tables have no working and keep
  their rounding. `prec` (in `worked_calculation_doc.py`, so both documents)
  drops a mantissa's trailing zeros as it does a fixed figure's:
  `3.000000000e-06` is `3e-06`.
- **No colour glyph prints.** A field comment's ⚠️ carries variation
  selector 16 and printed yellow in six places while the ink check passed,
  because that check read only the stylesheet. `trim` swaps in selector 15
  (the text glyph), and the ink check now also reads the page
  (`colour_glyphs`). `trim` also sets a backticked span as code.
- **No doubled full stop.** The citation joiners added `.` after a note that
  already ended in one, so "... on departure.. reference year 2026" printed
  under 24 operational-costs rows (`join_clauses`).
- **Said once.** The five-line utility judgement printed under every phase,
  and the market-routing sentence under every ceiling and again in part 18;
  each later row now points back to the first. The file dials' "how this page
  knows it" moved into their group heading.
- **Sentences that read wrong.** The footer ended "worst relative difference
  0.000e+00 on ." when nothing differed; it now says no quantity differs in
  any bit, and `worked_calculation_doc.py`'s footer had the same sentence. Its
  list of tags needing backing now sits beside the inputs it lists.
  "kamacite, taenite are one grain no separation takes apart" now reads
  "kamacite and taenite are one grain that no separation takes apart". The
  launch-margin cross-check's non-zero residual, smaller than one bit of
  `M_LEO`, says so: on a table that says the routes must agree, the bare
  figure read as a failure.

**Measured** on the default winner (2018 DT): the PDF is 43 pages on letter
(was 44). The traced count is now 448 distinct numbers (was 512), because
the rounded copies of operands are gone, not because anything stopped being
traced. Every other count is unchanged.

**Verified.** `--pdf --self-test` passes with the same counts as before (394
of 394 substitutions, 131 of 131 origins, 85 of 85 dials, 337 of 337 backing
entries), and the paper check finds nothing past the edge. `colour_glyphs`
was fed a selector-16 warning sign and a supplementary-plane emoji and caught
both, and passed a selector-15 sign and a glyph inside `<style>`. `--sweep`
builds the 7 mission shapes on disk with no page finding.
`worked_calculation.py --audit` shows all 120 non-zero columns and all 36
rates. `verify_docs.py` and `tree_check.py` pass.

### The verification worksheet's citations: each column cited for itself, each note quoted once (2026-10-19, no stamp)

A second read of all 43 printed pages, aimed at what each citation claims.
Changes, in `campaign/verification_sheet.py` unless named:

- **A row's notes no longer cite columns they say nothing about.** The
  refining deduction, the refining energy and the absorption ceiling were
  each cited with the mineral's description ("most of an iron meteorite's
  metal"), which names neither a refining cost nor a market. Each now names
  its own column (`cite_column`): the deduction says Stage 2 writes it as
  the row's refining energy at the capital cost of energy in space plus an
  amortised plant (`in_space_processing_cost_usd_per_kg`), and the first
  ceiling names `IN_SPACE_ANNUAL_DEMAND_KG` and `_DEMAND_SHARE_BY_CLASS`. A
  note that did name a source would have been credited in part 18 as backing
  a column it never mentions.
- **A row's notes are quoted once.** Krypton's paragraph printed under six
  inputs, New Glenn's under three, and every numeric dial's definition both
  in part 1 and under its input. The first quotation stays; later ones point
  to it by tag, or to the dial ledger (`said_once`, applied at render so part
  18 still reads every citation whole). The ledger's tag column links to the
  rows.
- **One number, one spelling.** The fixed point's passes, the payload caps,
  both ladders, the fleet grid and five step notes printed figures at 6 to 10
  digits that the steps print at 12 (`7,322.137193` beside `7,322.1371932`);
  all print at the steps' precision now, the headline objective included.
- **Nothing said twice.** The paragraphs over the pass table and the
  concentration ladder restated the re-run note beneath them, and the ladder's
  pair disagreed (parts 7 to 12 against 7 to 16); the fleet table said parts
  "12 and 15" where the grid says 12 to 15. The header card printed
  `mineral_value 1.12.0` twice (`input_provenance` in
  `worked_calculation.py`, so both documents). Stage 1's provenance labels are
  stated once, in the body's stamp, and glossed from AsteroidCatalog's own
  definitions: `spectral_type_source source` read as a typing slip.
- **Sentences that read wrong.** Part 3 opened "No price here is a
  terrestrial quote" above a row headed "terrestrial quote"; the rotation
  citation ran "the catalog median is used calc config"; S62's backing said
  it was worked out "from no tag"; the footer said "(none)" after a zero and
  "table(s)". The refining-energy sum says where its kilograms come from.
  Two dial explanations (`dials_in_force`) state the condition rather than
  read as if it held, and `isru_processing_usd_per_kg` says it is inert on a
  mission that makes no propellant.
- **Part 18 says its stock phrases in a word.** "The substitution
  re-evaluates to the value printed" and the like stood on 206 rows; the
  heading now defines *re-evaluates*, *arithmetic* and *equals the run's*.
- **Three constants cite a source.** `MU_EARTH` (IERS Conventions 2010,
  Table 1.1), `V_EARTH` and `R_MOON` (NASA's Earth and Moon fact sheets),
  each read on 2026-10-19 and agreeing to the figures it publishes; CITATIONS.md
  section 4 lists them. `R_LEO` keeps its flag: its 200 km is a choice.

**Measured** on the default winner (2018 DT): the PDF is 40 pages on letter
(was 43). Inputs naming a source 30 (was 27), needing backing 96 (was 99),
steps spending one 92 (was 94). Traced numbers 442 (was 448): the rounded
copies are gone. Every other count is unchanged.

**Verified.** `--pdf --self-test` passes every check and every planted
defect is still caught, with 394 of 394 substitutions, 131 of 131 origins,
85 of 85 dials and 337 of 337 backing entries; the paper check finds nothing
past the edge. `--sweep` builds the 7 mission shapes on disk with no page
finding, and `--every-winner` checks 64 Stage 4 outputs with none not clean.
`worked_calculation.py --audit` shows all 120 non-zero columns and all 36
rates. `verify_docs.py` passes. The PDF was rasterised and read again.

### The verification worksheet's backing, audited input by input (2026-10-19, no stamp)

Every one of the default winner's 131 inputs was read against its whole
citation, the config comment or reference row behind it, and the spacecost
source it was exported from, in both directions: a source the page had but
did not record, and a source it credited that does not stand behind the
number. In `campaign/verification_sheet.py`:

- **Recorded now: four inputs whose row named a source the page never
  quoted.** Each was cited to the name spacecost exports it under, or to the
  derivation's own copy, so part 18 called it "the model's own constant".
  Each is a spacecost row, now quoted while it still carries the number
  (`spacecost_row`): the stage build rate (`operational_costs.csv`, "(Musk
  2018)"), the tug's propellant (the hydrolox row, "NASA contracts"), the NRHO
  insertion increment (`delta_v_segments.csv` `TLI → NRHO insertion`,
  "Whitley & Martinez 2016", the row calc's own copy names), and the leg
  delta-v, whose row is read off spacecost's source (`chain_segments`) and
  names no source, so it stays flagged with the right reason. Earth's 1 au
  phasing orbit now cites NASA's Earth fact sheet.
- **Corrected: six inputs credited to a "source" that did not stand behind
  them.** The LEO launch price was credited because its pricing label
  mentions "NASA's price"; it now quotes the launch-table row the anchor is,
  and keeps the verdict on a real source (SpaceX's published $150M). Five
  mineral quotes were credited for the
  price-source label "USGS/LME/mineralogy reference", which Stage 2 writes on
  every row of the table; a label every row shares is not a source for one,
  so those quotes (olivine, enstatite, plagioclase, carbon, bulk silicate)
  need backing unless their notes name one (`set_catch_all`).
- **A term the run did not charge is not flagged.** The learning-curve factor
  of exactly 1 and the cost of capital of exactly 0 are what "off" means, read
  off the run's own row; flagged, they carried the flag into every hardware
  line they multiply by one. They are entered as `off` (`OFF_MARK`) and
  counted apart.
- **Flagged still, and now saying why.** The cruise-time fit names the four
  delta-v rows it was calibrated on and says their notes source the delta-v,
  not the duration; the tug's Isp says spacecost types it deliberately apart
  from the hydrolox row and asserts the gap.

Left as they are, and worth a reader's judgement: the berthing-adapter rate,
the NRE overlap fraction and the launch licence are credited to a source that
backs the bracket or the scope they sit in, not the figure itself; New
Glenn's payload is credited to a "Source:" sentence about its price. Telling
those apart is reading, not pattern matching, and the page quotes each
sentence so a reader can.

**Measured** on the default winner: inputs naming a source 29, derived 5, not
charged 2, needing backing 95; steps spending one 86 (was 92). The PDF is 40
pages.

**Verified.** `--pdf --self-test` passes, and five new planted citations each
get the verdict they should (a catch-all-only quote, the catch-all beside a
named source, a live feed, a term not charged, a typed constant that names no
source). `--sweep` builds the 7 mission shapes on disk with no page finding
(the chain-leg rows are read on every destination's chain), and
`--every-winner` checks 64 Stage 4 outputs with none not clean.
`verify_docs.py` passes.

### The verification worksheet on other architectures (2026-10-20, no stamp)

Every read so far was of one mission: a cislunar electric winner. Three
sheets that share none of its shape were rendered and read: a Mars-surface
mission (an entry leg, a lander, its own transfer, reliability and the
learning curve charged, calc 1.21.2 on spacecost 0.3.x tables), an
Earth-surface raw-ore mission at N = 1, and a cislunar ISRU mission. In
`campaign/verification_sheet.py`:

- **An Earth-surface page left two prices uncited.** Its Stage 2 table has
  no per-destination columns, so the phase loop skipped every phase: the
  silicate and carbon quotes behind V_bulk appeared only in the hold table,
  with no tag, and the bulk step cited the alloy alone. They are registered
  inputs now, citing `price_usd_per_kg`. The page no longer states the two
  in-space pricing rules where neither applies, and its element table drops
  seven columns of dashes for element, price and source.
- **Constants that restate a delta-v row cite it.** `DERIVATION_ROWS` maps
  four of the derivation's constants to the spacecost rows calc's own copies
  name, and `cite_constant` quotes those rows while they still sum to the
  constant: the Mars retro-propulsion now cites NASA DRA 5.0, the lunar
  descent Apollo's flown figures. `DV_NRHO` moved onto it. `--self-test`
  holds the register both ways (every entry still matches; a constant moved
  off its row loses the citation).
- **A pre-0.4.0 LEO price cites its row.** The launch-table lookup finds the
  vehicle the pricing label names (Falcon 9 (reusable)), not only the
  installed anchor.
- **A standard by its number is a source.** "MIL-HDBK-189 puts alpha at
  0.3-0.6" backs the reliability-growth exponent and read as nothing; the
  source test now knows a MIL-HDBK / MIL-STD / ECSS number. The learning
  curve's steps cite Wright 1936 (CITATIONS.md section 4).
- **Caught by `--every-winner` on the way.** The first version of the
  Earth-surface fix registered every phase as `P_`, and a phased
  Earth-surface run (calc 1.26.0) asserted "key 'P_cohenite' is registered
  twice": a phase that can also be taken apart registers its row price as the
  as-is half, `Pa_`, and the better of the two is its `P_`. It now keys as the
  in-space branch does.
- **Smaller.** "silicates's" is "silicates'" (`possessive`); the
  inseparable-phase sentence opens with a capital; a reference
  row's numeric fields print as the page prints numbers ("216", not "216.0";
  1.28571428571, not 1.2857142857142858), years bare.

**Measured.** Default winner unchanged in every count (29 sourced, 95 need
backing). Mars surface: 34 sourced (was 31), 57 need backing (was 60).
Earth surface: 77 inputs (was 75), both new prices flagged, as their only
label is the catch-all.

**Verified.** `--pdf --self-test` passes with three new cases (the register
both ways, a standard by its number); the three architecture sheets pass
every check, as does the phased Earth-surface run that crashed. `--sweep`
builds the 7 mission shapes on disk with no page finding, and
`--every-winner` checks 64 Stage 4 outputs with none not clean (both run
before the capital letter, which was checked on the default and phased
Earth-surface sheets alone). `verify_docs.py` passes.

### The dashboard launcher is its own repository, quietlaunch (2026-10-20, no stamp)

`launch_ui.py`'s control window, port choice, server reuse and stop button
moved to [quietlaunch](https://github.com/loggger101/quietlaunch) v0.1.0, with
the seven commits that built it replayed there limited to that file. It
imported nothing from this project, which is what made it separable. No model
code moves and `master.py` does not carry it, so no stamp moves and nothing is
rebuilt.

- **`launch_ui.py` is a shim**: it reads the pin off the
  `quietlaunch @ ...@vX.Y.Z` line in `requirements-ui.txt`, installs or
  replaces a stale copy with `--force-reinstall --no-deps` (an editable one is
  refused, as `modules/transportation.py` does for spacecost), and hands
  quietlaunch `ui.py` with this project's window text. Streamlit's first-run
  install stays behind the control window, from the same file.
- **Fixed on the way, in quietlaunch**: a second double-click while the
  dashboard was busy booted a second server on 8502. The reuse health check
  waited 1 s and `/_stcore/health` took 4.4 s during a page load; reuse now
  waits up to 15 s once the marker and a live pid agree. The marker is per app
  (`.launcher/running-ui.json`); POSIX kills the server's process group.
- **Docs**: README, CLAUDE.md (its launcher traps now point at quietlaunch,
  which tests them), `platform_check.py`'s docstring and `_START HERE.vbs`'s
  header say where the launcher lives. LESSONS.md is frozen and keeps the
  account as it was.

**Verified.** quietlaunch's 48 tests pass on Windows, Linux and macOS at
Python 3.9, 3.12 and 3.14 in its CI, and each of ten historical traps planted
in a copy of its module fails its test. Here, with quietlaunch uninstalled,
`pythonw launch_ui.py` installed it from the v0.1.0 tag (pip's
`direct_url.json` names the tag's commit) and brought the dashboard up on 8501
(health `ok`, the page rendering `ui.py`). A second launch during a page load
reopened it and exited in 3 s with the marker unchanged and nothing on 8502;
before the fix that launch started a second server. `wscript.exe "_START
HERE.vbs"` returned in 1 s and the dashboard answered 2 s later.
`verify_docs.py` passes.

⚠️  **A `pyw` that hangs in a shell does not hang the `.vbs`.** Git Bash's
PATH reached the legacy `py` launcher, whose 3.14 registration pointed at a
deleted folder, and there `pyw -3` waited on an error dialog. The `.vbs`
reached the Python install manager's `pyw`, which ran, and even the legacy
one exits instead of waiting when started with window style 0, which is how
`Probe` starts it. Test the double-click by double-clicking (or `wscript`),
never by running its probe from a shell.

### The 2026-08 campaign's two population scripts read its own cells again (2026-10-20, no stamp)

`campaign/rig_bounds.py` and `campaign/extra_checks.py` are kept because the
2026-08 archive's FINDINGS.md names them as scripts that produced its record,
but both globbed the top level of `campaign/cells/`. The 2026-08 cells moved to
`campaign/cells/archive-2026-08_calc-1.17.7/` when the 28-cell campaign began,
so the two scripts had been reading the later campaigns' cells and
re-measurements, `geo` and `mars_orbit` among them, under 2026-08 definitions:
figures belonging to no campaign. Both now read the archive directory, and their
docstrings and `campaign/README.md` say so. `population.py` stays the authority
for every current table.

**Verified.** Run over the archived cells, each script's output is identical,
line for line, to the log it committed on 2026-08-24
(`campaign/logs/_rig_bounds.log`, `campaign/logs/_extra_checks.log`), with
carriage returns stripped from both sides; the same diff fails when one digit of
the log is changed. `verify_docs.py` and `tree_check.py` pass.

### The starred-repo audit is its own repository; `orbital.py` stays (2026-10-20, no stamp)

`research/starred-repos/`, the audit of seventeen external repositories, its
four probes and the 7.5 MB SDSS taxonomy table, moved to
[starred-repos](https://github.com/loggger101/starred-repos), with the six
commits that built it replayed there limited to that folder. Nothing in a run
read it, so no stamp moves and nothing is rebuilt. `research/` is gone.

- **`orbital.py` is at the repo root**, moved whole (`git mv`; only its
  docstring's pointer to `probe_lambert.py` changed). `ui.py`'s orbit diagram
  draws with its `elements_to_state` and now imports it by name, the way it
  imports `master`, instead of by file path into a folder whose hyphen no
  import statement can name. It joins check 6 and check 11's file lists.
  starred-repos keeps its own copy: F4's Lambert measurement was taken with it,
  so that copy is a record rather than a second thing to keep in step.
- **Citations**: the skyfield MIT notice and the Izzo and Kepler citations stay
  here, now naming `orbital.py`. Section 2 (data committed to this repository)
  says none: the SDSS table's citation, a condition of use, moved with the table
  to section 2 of starred-repos' `CITATIONS.md`, which was extracted from this
  one. Links into the audit from README, MODEL.md, CITATIONS.md and `ui.py`
  point at that repository; `verify_docs.py` no longer checks its five docs,
  which are a frozen audit. `.gitattributes` drops `*.tab -text` (starred-repos
  carries it). LESSONS.md is frozen and older entries here keep the old path.
- **Not done**: the table is still in this repository's history, so a clone is
  no smaller. Removing it would rewrite history and need a force-push.

**Verified.** In starred-repos, each of the six replayed commits has the tree of
`research/starred-repos/` at its source commit (the last one `e172b10a`), so
every byte moved, the table's CRLF included. Here, the root `orbital.py`
imported by name draws an orbit bit-identical to the old file's (a one-ulp
plant in the comparison is caught); an em dash and a docstring-less function
planted in it fail checks 6 and 11. The dashboard drew the orbit diagram for the
cislunar winner on disk. `probe_plane_change.py`, run from this repo's root
out of starred-repos, reproduced the five figures in
`asteroid_transfer_dv_km_s`'s docstring. `verify_docs.py` and
`tree_check.py` pass.

### The campaign runner takes its campaign as parameters (2026-10-20, no stamp)

The first step towards splitting the campaign job runner out like the
launcher: each of its four files now has a generic part that takes as
parameters what it used to hard-code, with this campaign's values as the
defaults. Nothing that runs a cell changed (`run_cell.py` is untouched), so no
stamp moves.

- **`run_queue.py`**: `run_queue()` takes a list of `Job`s (ledger key, the
  group `--only` selects by, the parts its progress lines print, the command)
  and the ledger path. `DESTS`, `CELLS`, the cell name and the `run_cell.py`
  command are `cell_jobs()`. The ledger is a parameter and not a flag: the
  queue reads it and the command writes it, so a queue pointed at another file
  would find every job outstanding forever. `analyse.py` and `population.py`
  still import `DESTS` from it.
- **`_supervisor.py`**: `supervise(target, log, cwd, self_name)`, the guard's
  self-exclusion name being the new parameter. Its module code moved into
  `main()`; the scheduled tasks' command line is unchanged.
- **`memwatch.py`**: `watch(out, log_dir, ...)` and `sample()`, with the
  non-cell log prefixes, the process name and the interval as parameters.
  `--once` writes one row and stops.
- **`_pause.ps1`**: `-Match`, `-ProcessName` and `-TaskName`. One behaviour
  changes: on a machine without the scheduled task, which this one is, the
  old script froze the tree and then printed an error from
  `Disable-ScheduledTask`; it now says the task is absent and leaves the
  scheduler alone.

**Verified.** Old and new `run_queue.py` print the same output and exit code
for nine command lines against the committed ledger (all 28 cells done, a
misspelt `--only` refused with rc 2), and, driven through five planted ledgers
with `subprocess.call` and the clock stubbed, give the same output and the
same commands in all 35 cases (a failed row retried, a blank `rc`, a job
failing mid-queue); counting `rc == 1` as done, or swapping two of
`run_cell.py`'s arguments, changes 3 and 15 of them. Old and new
`_supervisor.py`, in a throwaway tree, give the same output and log apart
from pids: a detached child outlives it, and a second start through `python`
(whose app alias runs a second process with the same arguments) is refused.
Old and new `memwatch.py` write the same three rows from a planted log
directory and process table, another account's `None` included; dropping the
`stage2` prefix is caught. Old and new `_pause.ps1` both suspend and resume a
two-process test tree; the new one also does so under `-Match` arrays and
`-TaskName ''`, and freezes nothing under a pattern or process name that
matches nothing. `verify_docs.py` and `tree_check.py` pass.

⚠️  **A Python process with a `*` in its argv hangs the `powershell.exe` it
starts** (measured three ways; `-Command` from a clean argv runs in 1.3 s, and
so does the same call from PowerShell). This does not affect running
`_pause.ps1` by hand. A harness has to pass patterns to the script some other
way, such as an environment variable.

### The campaign runner is its own repository, quietqueue (2026-10-20, no stamp)

The generic halves of `campaign/run_queue.py`, `_supervisor.py`, `memwatch.py`
and `_pause.ps1` moved to [quietqueue](https://github.com/loggger101/quietqueue),
with the twelve commits that built them replayed there limited to those files.
`run_cell.py` is untouched and no model code moves, so no stamp moves.

- **The four files are shims**, holding this campaign's values: `DESTS`,
  `CELLS`, the cell naming and `run_cell.py` command, `results.csv` and its
  `cell` column, the queue log, `memory.csv`'s column names, the non-cell log
  prefixes, the `-Match` patterns and `economicspace_campaign`. Their names,
  command lines and the scheduled tasks' actions are unchanged. `analyse.py`
  and `population.py` still import `DESTS` from `run_queue.py`, which imports
  quietqueue only to run the queue.
- **The pin is `requirements-campaign.txt`**, one line, read by
  `campaign/quietqueue_pin.py`, which holds the installed version to it. Unlike
  `launch_ui.py` it never installs: a mismatch exits 1 with the pip command,
  and the supervisor also writes it into the queue log, where a detached start
  is read. `./run.sh setup` installs the line (pinned and loose paths);
  `requirements-lock.txt` keeps psutil. `verify_docs.py` checks
  `_supervisor.py` and `quietqueue_pin.py` with the other campaign scripts; the
  supervisor had been outside the list since its first commit.
- **What changes in behaviour**, all from quietqueue: the guard matches the
  target by file name rather than suffix; a Windows venv's script is detached,
  not only its launcher (found testing quietqueue in a venv; this machine runs
  no venv); `_pause.ps1` suspends each process once and prints "matching
  processes" and "its trigger left alone".
- **Docs**: campaign/README.md keeps the campaign's incidents (the two console
  kills, the host going down, the pause and its wall clock) and points at
  quietqueue for the mechanisms; CLAUDE.md, README, CITATIONS.md and
  SPARK_SETUP.md name it. LESSONS.md is frozen.

**Verified.** Through the shims, against the copies before #161:
`run_queue.py` prints the same output and exit code for the nine command lines
and gives the same output and commands in all 35 planted-ledger cases (stubs in
quietqueue's runner); `memwatch.py` writes the same three rows from the planted
log directory and process table, and `--once` one; `_supervisor.py`, in a
throwaway tree, gives the same output and queue log apart from pids, the
detached child outliving it and a second start refused; `_pause.ps1` freezes
and thaws the two-process test tree. With the pin planted at `v9.9.9`, all four
shims and `quietqueue_pin.py` exit 1 naming the fix, the queue log carries it,
and nothing starts; with no pin line, the queue says so. `DESTS` imports with
quietqueue hidden. `verify_docs.py` passes, its `--before` audit finds all 40 of
campaign/README.md's distinctive numbers kept, and `tree_check.py` passes.

### The audit's solvers and citations go with the audit (2026-10-21, no stamp)

An audit of all seven repositories for content one holds that another should
found that the starred-repo split had left the audit's own parts here.
`orbital.py` carried the Kepler solver, the propagator and the Izzo Lambert
solver, whose one caller is starred-repos' `probe_lambert.py`; nothing here
called them. CITATIONS.md carried, nearly word for word, starred-repos' section
1 (the probes' oracles) and section 5 (the 17-repository licence table).
Nothing a run reads changed, so no stamp moves and nothing is rebuilt.

- **`orbital.py` is `elements_to_state` and `MU_SUN_KM3_S2`**, the two things
  `ui.py`'s orbit diagram uses, extracted from the old file rather than
  retyped. starred-repos' copy keeps the rest. This reverses the 2026-10-20
  note's "`orbital.py` stays" for every part but the diagram's.
- **CITATIONS.md**: section 1's probe sources and section 5's table become
  pointers to the same sections in starred-repos; section 3 credits skyfield
  for `elements_to_state` alone; section 4 says where the Lambert and Kepler
  citations went. Section 5 keeps this repository's licence position: skyfield's
  code is the one thing taken, and nothing comes from the four copyleft
  projects. README and `ui.py`'s docstring say what the file now holds.

**Verified.** `elements_to_state`'s source text equals the old file's and
starred-repos', and over 5,000 random elliptical orbits at 361 points each its
state vectors are bit-identical to the old file's; a one-ulp change planted in
the output is caught. `verify_docs.py` and `tree_check.py` pass.

## master v1.54.0 / calc v1.31.0 / mineral_value v1.16.0

**An eighth destination, `gto`: a refuelling depot in geostationary transfer
orbit.** It tops up GEO-bound satellites before their apogee burn, so it
serves `geo`'s customers one burn earlier. No existing number moved; the four
cislunar cells are bit-identical, and `gto` itself has not been run on the
full catalog.

### The three decisions, and what each is

| | chosen | the alternative, and why not |
|---|---|---|
| market | a refuelling depot: `geo`'s utility profile **by reference**, its own demand ceiling | copying `geo`'s ceiling would assert a GTO market as deep as station-keeping for the standing fleet, which has no anchor |
| price | the LEO -> GTO tug leg alone, the first leg of `geo`'s chain | pricing off each vehicle's $/kg to GTO is a different method from every other destination, so the two would not compare |
| geometry | a 28.5 deg GTO, 200 km perigee, apogee at GEO; capture binds it at perigee, **no plane change** | charging the ecliptic-to-28.5 deg change at apogee, or an equatorial GTO paying the full 23.44 deg as `geo` does |

⚠️  **No plane change is optimistic for a high-inclination arrival.** An
arrival can be targeted into any plane containing its asymptote, so one whose
asymptote lies within 28.5 deg of the equator reaches the depot's plane for
free; near-ecliptic arrivals do, and a steep one may not. Written down in
`_gto_capture_dv_km_s` rather than charged.

### What moved upstream (spacecost 0.11.0)

New code, no new data: the data contract stays **1.22.0**, `build_catalog()`
writes the same CSVs byte for byte, and **Stage 3 was not re-run**.

- `DELIVERY_CHAINS["gto"]`: one burn, the existing **LEO -> GTO (perigee
  burn)** row, 2,455 m/s. **$5,168/kg** delivered, $414 of it the expended
  tug, 1.86 kg in LEO per kg. Under the cheapest open direct GTO launch,
  Falcon Heavy (expendable) at $6,105/kg, which a new spacecost test holds it
  to; a second test holds it below `geo`.
- `DOWNLEG_DEPARTURE_DV_M_S["gto"]` = **16 m/s, typed**: lowering perigee from
  200 km to an entry at ~50 km, taken at apogee (vis-viva, 15.9 m/s). No row
  exists for it, as none does for the LEO deorbit. Downleg $24,837/kg.

### What moves here

- **mineral_value 1.16.0**: the `gto` note; `geo`'s utility overrides by
  reference; `IN_SPACE_ANNUAL_DEMAND_KG["gto"]` = **81,600 kg/yr**, which is
  34 launches to GTO in 2025 (McDowell, *Space Activities in 2025*, Table
  14(e)) x a ~6 t chemical comsat (Toson et al., D-Orbit, IAC-16-C4.6) x the
  low end of the 40-50% of GTO-injected mass that is apogee propellant
  (Byers, NASA TM-103174). And an **import-time assertion** that every
  in-space destination has a demand row: a missing one used to fall through to
  the unbounded terrestrial market.
- **calc 1.31.0**: `_gto_capture_dv_km_s`, the `ret_gto_prop` and
  `ret_gto_aero` legs (the second at the aerobrake trim, conservative against
  the ~11 m/s a perigee raise at GTO apogee costs), and a depot entry in
  `DELIVERY_ARCHITECTURES`. At v_inf = 3 km/s the propulsive capture is 1.17
  km/s, against cislunar's 0.94 and LEO's 3.63.
- **transportation 1.22.0 does not move**; the spacecost pin does, to
  `v0.11.0`.
- `run.bat` (option 8), `run.sh`, the worked calculation, the verification
  sheet and the document's leg labels all know `gto`. `MEASURED_DEST_SECONDS`
  does not: nothing has measured a `gto` cell.

### Measured (a sample, not a cell)

A 400-row stride sample of the default cell (beneficiated, searched) at `gto`,
priced from a Stage 2 table **replayed from the live table's recorded quotes**
into a scratch folder (the cislunar table rebuilt the same way equals the live
one in all 24 columns but the stamp and date). 358 of 400 rows evaluable, all
unviable; best 2014 CN13 (C) at **15.2242x**, New Glenn on xenon,
aerocaptured; 84% of rows choose aerocapture. THE SAMPLING RULE applies: this
is not a destination ranking, and no full `gto` cell has been run.

### Verified

- `verify.py check` against `.verify/baseline-1.53.0`: **all four cislunar
  cells MATCH**, `26da59a4a0e60b37` / `f0a8a28fa60dfb91` / `bded3ad7998d1a9a`
  / `da745840931dcf86`, pruned and unpruned, serial and parallel; the mass
  ledger, never-worse, Stage 2 recompute and ceiling checks pass. ⚠️  The run
  printed **NOT VERIFIED** on provenance alone: the baseline was taken after
  `modules/mineral_value.py` had been edited but before `master.py` was
  rebuilt, so it ran the old model. What settles it is that its four hashes
  are byte for byte the ones committed above for master v1.53.0, on a clean
  tree.
- spacecost's suite: 260 passed, every older destination's delivered and
  downleg price pinned unchanged.
- The `gto` sample's winner (aerocaptured) and its best propulsive row
  (380974, 18.7848x) derive with **0 DIFFER** of 92 quantities through
  `campaign/worked_calculation.py --audit`, and `verification_sheet.py
  --check` passes on both. Its first run on the propulsive row caught a typed
  "28.5" in the new step's note, now gone.
- `verify_stage3.py` passes all six checks with spacecost installed from the
  pinned `v0.11.0` tag (`1ac054c`). The `verify.py` and worked-calculation
  runs above used the same commit installed from the local branch before the
  tag was pushed.

### A stale spacecost is reinstalled at import, not discovered in Stage 2 (2026-10-15, no stamp)

The install blocks (master's header, and the two stage modules that import
`spacecost`) asked only whether each package IMPORTS. An interpreter holding
spacecost 0.1.1 passed that check, printed `OK  All packages present`, and then
died inside Stage 2 with `module 'spacecost' has no attribute
'LEO_LAUNCH_USD_PER_KG'`, naming neither the package nor the pin. That was
the interpreter `_START HERE.vbs` falls back to on the reference machine once
the `py` launcher's registration broke, so the dashboard could not start.

- **A git-pinned package is now held to its tag**, read off the module that
  actually imports (its `__version__`, falling back to pip's metadata), so a
  stale copy earlier on `sys.path` cannot pass for a correct install.
- **A stale install is replaced in place with `--force-reinstall --no-deps`**
  and evicted from `sys.modules` before any stage imports it. `--no-deps` is
  the point: a plain reinstall once moved numpy and pandas off the measured
  host. An editable install is refused rather than overwritten, and a failed
  reinstall raises with the exact pip command.
- No output byte moves, so no stamp moves; `master.py` is rebuilt.

**Verified.** Under the stale interpreter, importing `master` printed
`PKG  spacecost 0.1.1 is installed and this build pins 0.11.0`, reinstalled,
and finished the import in the same process with all eight destinations; numpy
2.5.2, pandas 3.0.5, yfinance 1.7.0 and requests 2.34.2 were the same before
and after. Under an interpreter already at v0.11.0 the block prints only `OK`.
Both refusals were run against v0.11.0 with the pin forced to a tag that does
not exist: the editable branch raises before pip runs, the reinstall branch
raises when git cannot check the tag out, and v0.11.0 is still installed after
each. `verify_docs.py` and `verify_stage3.py` pass.

## master v1.53.0 / transportation v1.22.0

**Krypton costs $794/kg, the geometric centre of the band its two sources
bound, where it was an unsourced $300.** General_Research revision candidate
rc-059. Krypton is a propellant only, so it reaches no delivered price and no
Stage 2 table: it moves the missions that fly krypton Hall thrusters, and the
searches in which krypton was the option a winner beat.

### What moved upstream (spacecost 0.10.0)

- **Krypton  (Hall)**: **$300 -> $794/kg**, and $165 -> $437/L. The low end is
  bulk: Idaho National Laboratory's 2023 market survey (INL/RPT-23-75203,
  Sec. 1) found krypton prices hover around $1/L, about $267/kg at the gas's
  standard density, so $300 stands as the bulk figure. The high end is the
  bottom of SETS Space's 2024 flight-grade quote, $2,100-$4,800/kg. The band is
  the owner's decision (the two measure different markets), and the row carries
  its geometric centre, rounded as every spacecost band's centre is.

Krypton is now about 13x cheaper than xenon where it was about 33x.

### What moves here

- **transportation 1.22.0**: the krypton row. No other Stage 3 value moved.
- **No module code moved**, and mineral_value stays **1.15.0**: nothing in
  `spacecost.delivery` reads a propellant price, so every Stage 2 table is
  1.15.0's exactly and Stage 2 was not re-run.

### Measured

Stage 4 on each destination's archived v1.40.0 default cell's top 300 bodies
plus a 3,000-row stride (3,300 bodies each), calc 1.30.0 and Stage 2 1.15.0 on
both sides, spacecost 0.9.0's Stage 3 against 0.10.0's. `median` is among the
bodies that moved, as `median(r - 1)`, where `r` is the 0.10.0 objective over
the 0.9.0 one:

| destination | flew krypton | worse | median among them | largest | still on krypton | winner |
|---|---:|---:|---:|---:|---:|---|
| `earth_surface` | 90 | 90 | 0.29% | 0.76% | 25 | 2018 DT, 5,391.51x, unchanged |
| `geo` | 27 | 27 | 0.79% | 1.09% | 5 | 2021 CX5, 6.1986x, unchanged |
| `mars_surface` | 14 | 14 | 0.59% | 0.78% | 11 | 2015 DS, 1.08536x, unchanged |
| `lunar_surface` | 10 | 10 | 0.62% | 0.87% | 7 | 2014 YN, 2.61433x, unchanged |
| `cislunar` | 6 | 6 | 0.44% | 0.78% | 3 | **2018 DT, 4.5983x on krypton -> 4.61562x on iodine** |
| `leo` | 1 | 1 | 0.96% | 0.96% | 1 | 2005 QP87, 16.1519x, unchanged |
| `mars_orbit` | 1 | 1 | 0.72% | 0.72% | 1 | 350751, 4.36645x, unchanged |

**Every body that flew krypton got worse, and no other body moved**: 149 of
23,100, none better, none entering or leaving an evaluable set, and the
whole-sample median is 0.000% at every destination. 96 of the 149 leave
krypton, 56 for xenon and 40 for iodine, and 71 of those change vehicle as
well; the other 53 still fly it at the higher price. The largest loss is
1.09%, so a krypton mission was never far ahead of its next-best: the
propellant is about 1% of these missions' cost, and the tank, not the price,
is what decided krypton's share.

⚠️  **The `cislunar` winner is the one headline that moves, and it moves
0.38%.** 2018 DT keeps the cell on New Glenn, now on iodine. It is also the
body that won the full v1.40.0 cislunar cell on krypton (4.8379x), which is
the archived figure README quotes; that cell has not been re-run.

### Verified

`verify.py check` against `.verify/baseline-1.52.0` (calc 1.30.0 on the master
v1.52.0 inputs, taken before the Stage 3 replay): **all four cislunar cells
MATCH** (`26da59a4a0e60b37` / `f0a8a28fa60dfb91` / `bded3ad7998d1a9a` /
`da745840931dcf86`), as the measurement predicts (6 of 3,300 cislunar bodies
fly krypton, none of them in these cells); the mass ledger, never-worse,
Stage 2 recompute and ceiling checks pass. A fresh cislunar row of the new
winner (2018 DT on iodine, 4.6156x) and one that still flies krypton at $794
(2007 WU3, 6.8248x) derive with 0 DIFFER, and their verification sheets
reproduce every substitution (360 and 517 traced numbers). The archived
v1.40.0 cislunar winner (2018 DT on krypton at $300) still derives 90 of 90
bit-exact against `campaign/stage3/spacecost-0.5.0/`. `verify_stage3.py`
passes at v0.10.0 and `verify_docs.py` is clean.

### On disk

- **Stage 3**: the 1.21.0 set is frozen under
  `campaign/stage3/spacecost-0.9.0/`, and the live set is the v0.10.0 replay
  of the recorded fuel quotes (no network).
- **Stage 2** did not move; the live cislunar table is still mineral_value
  1.15.0.
- The Stage 3 tables it replaced are backed up under
  `asteroid_pipeline/_inputs_backup_2026-10-07_pre-v1.53.0/`.

### The worksheet fits its paper, and says how many pages it is (2026-10-13, no stamp)

`campaign/verification_sheet.py` had been printing every page at about 79%
of the size its stylesheet asks for, and nothing said so.

- **The dial ledger ran off the paper.** File-path dials printed as absolute
  Windows paths, and with field names that is a table no narrower than
  941 px against 763 px of printable Letter. A browser shrinks the WHOLE
  document to fit its widest element, so every table printed near 5.7pt
  instead of 7.2pt, and the `--font` setting stopped moving the page count:
  23 pages at every size from 6.8 to 8.6pt. Paths now print relative to the
  repository (which also keeps the user's home folder off the page), and the
  ledger may break inside a long word. At the size the stylesheet asks for
  the document is **31 pages** on Letter and 30 on A4; the run prints the
  count rather than a comment promising one.
- **Every measurement assumed A4; every PDF was Letter** (MediaBox
  612 x 792). `@page` now declares the size, `--paper` chooses it (Letter by
  default, because that is what every PDF has been), and the printable box
  is derived from the size and the stylesheet's own margins.
- **The paper is checked on every PDF run.** The "0 elements past the edge"
  measurement was taken once by hand on 2026-09-19 and recorded in a
  docstring; the ledger broke it on 2026-10-08. `report_paper` lays the
  print stylesheet out in the browser at the paper's printable width and
  fails on anything past the edge or any table row taller than a sheet. It
  runs with `--pdf`, `--print-test`, `--self-test` and on every page of a
  `--sweep`; `--self-test` plants a block twice the paper's width and
  watches it fail. On the page built before the fix it reports 123 elements
  past the edge and the widest at 941 px.
- **Its first sweep found a row no page break can split.** The
  learning-curve factor writes every term of its mean out, because an
  ellipsis would be arithmetic the check cannot evaluate, and at N = 320 (every
  searched `earth_surface` page) that was one row 1,484 px tall against a
  996 px sheet. Past twenty terms the sum is now a table of groups, each a
  checked claim with its terms written out, and the step adds the subtotals:
  2016 PN38's page checks 551 of 551 substitutions and fits the paper.
- **`render_pdf` reported a stale file as written.** It tested
  `os.path.exists` the moment the browser returned, and Edge's launcher
  returns before the print lands: after a browser update made that hand-off
  slow, every new print lost the race and the previous PDF answered for it.
  It now removes the target first and waits for a complete file. The
  narrative document shares the function.
- **`--every-winner` is a flag now**, not a script in a scratch directory:
  it runs `--check` on the winner of every Stage 4 output on disk (the live
  catalog, every archived cell and archive, and any `--source`), each in its
  own process, and exits 1 if any is not clean.
- Stale text corrected: the `--self-test` and `--check` help, the `--check`
  OK line (which omitted the dial and placeholder checks), a docstring saying
  file dials are not tabulated, and the dial check's parser for the sentence
  that used to name them. A paragraph below that had been separated from the
  table it numbers is back beside it.

These are campaign scripts, so no `pipeline_version` moves and `master.py` is
untouched.

### The worksheet shows every dial, and derives what its best case never took (2026-10-08, no stamp)

`campaign/verification_sheet.py` is meant to let a reader redo the answer by
hand, and it could not, for three reasons.

- **Most dials were missing.** The derivation reads 84 `CalcConfig` fields
  and the sheet registered 17. Part 1 is now a ledger of every field, walked
  off the dataclass, with the value used, how the page knows it (the row's
  column, or this process's config) and the tag a step spends it under.
  Config citations quote the field's definition and name the line its whole
  comment starts on, rather than pasting release history about other bodies
  (`max_mining_fraction`'s comment cited 2017 KJ5 beside 2018 DT).
- **Several lines described a mission that had not flown.** The albedo note
  said no cap bound, whichever did. `r_achieved` blamed the throughput
  whether or not it clipped. "See part 5" pointed at caps in part 8. The
  boil-off step's substitution read "as the model associates it". Part
  numbers are positions in one list now, cross-references are looked up by
  key, and each note is decided from the mission's own numbers.
- **Inputs were spent without being shown.** These are on the page now: the
  element yields and prices behind every taken-apart mineral, with both net
  prices that choose its route; the members of an inseparable product (the
  hold's "nickel-iron" on a detailed-phase body is kamacite and taenite, and
  had been priced and refined from nickel-iron's own row); the body's water
  fraction; the heat-shield fraction; the destination's phasing orbit; the
  delta-v floors; the ISRU feed ratio; the electric stage's propellant load;
  and every return leg the model flies, not only the cislunar capture.
  Reliability, the learning curve, insurance and the cost of capital are
  written out when a run charges them, and the market part follows the run's
  own market model.

`verification_sheet.py --sweep` builds and checks a worksheet for one mission
per architecture on disk. It found the RTG, `earth_surface`, net-price floor,
single-route and cancellation defects CLAUDE.md lists under
[a checker run only on the best case](LESSONS.md#a-checker-run-only-on-the-best-case-has-never-run-on-the-rest),
plus one in the derivation: `phase_table` only cleared its merge register on a
phased row, so a four-fraction row derived after a detailed-phase one carried
the previous body's merge. That bit the narrative document too, and it now
clears per derivation.

The sweep, and then a `--check` of the winner of every Stage 4 output on
disk, found places where `campaign/worked_calculation.py` did not reproduce
the run, so neither document could be built for those rows:

| what the derivation did | what the model does | rows that refused or DIFFERed |
|---|---|---|
| sized an ISRU mission's electric stage on the propellant flown | sizes it on the ISRU cascade's PLACEHOLDER: the empty stack's outbound load and no return propellant | 2016 YK (`geo`, 62 columns), 2002 AT4 (`leo`, 48) |
| scaled the solar array as 1/a^2 at any distance | falls back to the 1 AU rating outside 0.1-100 AU | 2025 NK497 (`mars_orbit`, a = 806 AU: refused) |
| chose Stage 2 and 3 tables by date alone, reading an equal date as "could have read it" | the lunar calc 1.27.0 cell ran on mineral_value 1.12.2 and spacecost 0.5.0, frozen the day before tables of the same date | 2021 CX5 (6 prices, 1e-6) |
| read the body from the installed catalog | the 2026-09 campaign read the 2026-08-11 build, which is not on disk | every campaign row whose body moved (diameter and mass) |
| took the depletion cap from this process (1.0 since calc 1.23.0) | a row older than 1.23.0 ran at 0.05 unless configured otherwise | every 2026-09 campaign row, which each needed `--max-mining-fraction` typed by hand |
| took `model_water_liberation` from this process | the row's `water_liberated_kg`, less the ISRU feed's water, is the hold's water and is non-zero only with the term on | a cell built with the term off (2024 UF9: 29,585 kg baked that the run never paid for, 39 columns) |
| subtracted the capped load from the uncapped one wherever the market was `capacity_cap` | reports 0.0 unsold without subtracting when no pooled market is past its allowance | 2005 QP87 (`lunar_surface` calc 1.27.0, 1.455e-11 kg against 0.0) |
| derived a row older than every frozen Stage 2 table against the oldest one | (no table on disk is one the run read) | the 2026-08 archive, all 20 cells: revenue off by 0.9% to 43% at the 2026-09-09 prices |
| took a row with no `market_model` column as `capacity_cap` | before calc 1.21.0 the only market term was the demand curve, which `saturation_multiplier` below 1.0 records | the 2026-08 archive's cislunar cells, revenue 29-43% high |
| pooled the composition residual onto silicates whatever the release | before 1.21.1 the residual sold into no ceiling; 1.21.1 gave it a copy of the silicates one; 1.21.2 pooled them | the same raw cells, multiplier 11% low |

The first two now mirror calc, and the ISRU page says the stage is sized on the
placeholder rather than on the load flown. The third is a register of
recorded run inputs (`RUN_INPUTS`), keyed by archive name and cited to this
file. The fourth takes each body column the row carries from the row when the
installed catalog postdates the run, and the page cites those as the run's own
values beside the installed ones. ⚠️  **The ISRU sizing is a finding about the
model, not fixed here**: calc's electric stage on an ISRU mission is sized on
a load smaller than the one it flies. Changing that moves results and needs a
release of its own. The depletion cap and the
water-liberation flag are read off the row (its stamp, and its own
`water_liberated_kg`), the unsold column follows the model's fast path, and
a row older than every frozen Stage 2 table is now **refused by name** rather
than priced at a later epoch. The 2026-08 cislunar table survived in a local
inputs backup and is frozen as `campaign/stage2/mineral_value-1.7.1/`
(byte-identical, sha256 `1a0db144...`), so the four 2026-08 cislunar cells
derive again, bit-exact on every compared column, and reproduce the four
committed headline numbers of that campaign: **26.7863 / 15.4272 / 20.5895 /
13.1443**. The other four destinations' tables are **rebuilt, not fetched**:
`campaign/stage2/mineral_value-1.7.1/replay.py` runs Stage 2 as it was at
mineral_value 1.7.1 (`bf1f43d`, read out of git) with the five quotes the
surviving table recorded, and rebuilds that table identically before it
rebuilds the others. The rows then prove the rebuilt prices: **all twenty
2026-08 cells derive with 0 DIFFER**, so every Stage 4 output on disk now
gets a page. The market part of the page says which market rule the row's
release applied to the residual.

Coverage, from one traced `--sweep` with the scratch cells and named
missions:

- **The one-year floor on mission duration never binds.** Each leg of the
  transfer fit is at least half a year and the stay is positive, so the page
  label that named the floor was a branch no mission could reach; it is gone,
  and the step says why the 1 never binds.
- **A phase shipped home is drawn on a counterfactual table.** No phase any
  body carries is ever routed home (only elements are), so `--self-test` and
  the sweep route the page's cheapest phase home in the table held in memory
  and hold the resulting page to every check. Breaking the step's formula
  gives 13 findings.
- **Propellant made from bulk rock on site** is reached by a scratch cell
  flying only the mass driver (`operational_propellants_only` off,
  `candidate_propellants` set): every row of it makes its propellant from
  regolith, and its winner's page passes every check.
- **The ledger is checked, not only built.** `--check` reads the RENDERED
  dial ledger and holds it to `dataclasses.fields(CalcConfig)`: every field
  must be a row with a value, how the page knows it and what it is. The file
  dials are rows too, each naming the file THIS page read for it, which the
  row's provenance chooses (an archived cell's prices come from a frozen
  table, not from where the config points). On every Stage 4 output on disk
  it reads 84 of 84, and `--self-test` deletes a row and watches it fail.
- **No line states an answer without showing how, checked directly.**
  `--check` reads every step and every cell of every "worked out" column
  (nested tables parsed apart) and fails on stand-in text, a value printed as
  nan or inf, an empty step, a bare number that is neither a cited value, a
  figure worked out in a table on the page, nor stated with its reason, and
  an empty or bare "worked out" cell. Run over every Stage 4 output on disk
  it and the sweep found six, none of which any earlier check could see:

  | line | what the page did | now |
  |---|---|---|
  | the hold's water | a bare number | the knapsack's own row, or "0: no water phase" |
  | the reliability factor | a bare 1 | "1: revenue is not discounted on this run" |
  | `ongoing` on an ISRU mission | printed operations plus return propellant as one number, citing operations only | both terms, both cited |
  | the stay the boil-off hold assumed | a bare number read off the fixed point's table | the previous pass's dig plus the window wait (or the floor plus the wait), each registered |
  | the programme ladder's window under `unbounded` and `single_mission` | `inf` | "none: this market has no ceiling" |
  | the synodic period of a body outside 0.05-100 AU (2025 NK497, 806 AU) | a bare 1 | "1: a = 806 AU lies outside ..., and it answers one year there" |

  `--self-test` plants one of each kind and watches it fail.
- **The price of a phase sold one way, or the better of two,** renders only
  with phases on and the refinery off, and **the water-liberation step with
  the term off** only on a water-fed ISRU mission; a scratch cell of each
  (`model_refinery` off; hydrolox only with `model_water_liberation` off)
  reaches them, and both winners' pages pass every check. Two more do the
  same for the single-route price, which shows on an `earth_surface` page
  with phases on and the refinery off (that table has no route columns, so
  only the taken-apart price registers), and for the alloy table's net
  columns, which show on a four-fraction page with the refinery on.
- **No body's phases sum to exactly one**, so the sentence for that case is
  one sentence now, true either way.
- **A citation to a row the table lacks, a dial with no comment or no
  definition line, or dial help that failed to scrape, now stops the build**
  rather than printing a stand-in such as "A dial: chosen here rather than
  measured." The sweep lists every unrun line of the page, apart from the
  lines that run only when a check finds something or a page is refused.

These are campaign scripts, so no `pipeline_version` moves and `master.py` is
untouched. The default best case still derives 90 of 90 bit-exact.

## master v1.52.0 / calc v1.30.0 / mineral_value v1.15.0 / transportation v1.21.0

**The lunar descent is what Apollo flew, 2,050 m/s rather than 1,870, and the
ascent the downleg climbs has a row of its own.** General_Research revision
candidate rc-016. It moves one destination, `lunar_surface`, in all three
places the descent reaches: the delivered price Stage 2 sells at, the
downleg it ships home through, and the return Delta-v Stage 4 flies.

### What moved upstream (spacecost 0.9.0)

- **LLO -> lunar surface (descent)**: **1,870 -> 2,050 m/s**. The row cited
  NASA SP-4029 for 1.87 km/s, and SP-4029's lunar-orbit phase tables give the
  descent engine's velocity change on Apollo 15, 16 and 17 as 6,813, 6,703 and
  6,698 ft/s (2,077 / 2,043 / 2,042 m/s, mean 2,054).
- **Lunar surface -> LLO (ascent)**, new: **1,850 m/s** (Apollo 14, 15 and 17:
  6,066 / 6,059 / 6,076 ft/s). The downleg took the descent row as a
  symmetric ascent; it departs on 2,700 m/s now, where it was 2,720.
- **LEO -> lunar surface**: 5,920 -> **6,100 m/s**.

The delivered lunar price goes **$43,338 -> $48,226/kg** (+11.3%; the chain's
mass ratio 4.99 -> 5.28) and the lunar downleg $44,939 -> $44,742. spacecost
keeps every earlier lunar price reproducible bit for bit through `burn_dv=`,
`departure_dv_m_s=` and `CHAIN_BURN_DV_BEFORE_V090`.

### What moves here

- **calc 1.30.0**: `DV_NRHO_TO_LUNAR_SURFACE_KM_S` is 0.730 + 2.050, the
  NRHO-to-surface leg every `lunar_surface` return flies. Typed rather than
  read, so a Delta-v row cannot reach Stage 4 without a calc release.
- **mineral_value 1.15.0**: no code moved. The `lunar_surface` table's 48
  prices and every downleg follow the chain, replayed from the recorded quotes
  (no network); the six other tables are identical to 1.14.0 but for the stamp.
- **transportation 1.21.0**: the descent and composite rows, and the new ascent
  row; `delta_v_segments` has 34 rows.
- **`campaign/worked_calculation.py`** derives an archived row through the
  chain and the descent its own run flew: a `lunar_surface` Stage 2 table
  stamped before 1.15.0 through the pre-v0.9.0 chain, and a row calc wrote
  before 1.30.0 at the 1,870 m/s descent.

### Measured

Stage 4 on the archived v1.40.0 `lunar_surface` default cell's top 300 bodies
plus a 3,000-row stride, against calc 1.29.0 on the master v1.51.0 inputs.
`median(1 - r)`:

| | bodies better / worse | median | range | winner |
|---|---|---:|---|---|
| the descent alone (calc 1.30.0, 1.14.0 prices) | 55 / 3,245 | **-1.23%** | -7.55% .. +2.81% | 2014 YN, 2.86091x -> 2.90912x |
| the prices alone | 3,300 / 0 | **+10.13%** | +10.13% .. +10.14% | |
| both | **3,300 / 0** | **+9.03%** | +3.35% .. +12.66% | **2014 YN, 2.86091x -> 2.61433x** |

No body entered or left the evaluable set. The higher descent costs every
mission a little Delta-v and raises what every kilogram landed is worth by
more, because the price is the launch a kilogram on the surface avoids; the
same reading master v1.50.0 gives for the LEO anchor.

⚠️  **55 bodies improve under the descent ALONE, by up to 2.8%, and none of
them is a refusal.** Probed on 2007 WU3: Falcon Heavy on iodine is searched to
3.854x at 1,870 m/s (concentration 4.33, a programme of 6 x 1) and to 3.536x at
2,050 (3.68, 4 x 2); nothing is refused at either, and the old search picked
xenon at 3.638x. The same vehicle and propellant land on a different
concentration and programme, which is the non-exhaustive search CLAUDE.md
records under
[the fleet search is coarse-then-refine](LESSONS.md#the-fleet-search-is-coarse-then-refine-so-tightening-a-constraint-can-improve-a-row),
and the ceiling is not involved (surplus 0, clearing 1.0). Before calc 1.29.0
the same measurement showed 137 such bodies and a winner that took the cell
under a HIGHER descent; that one was a refusal, and it is
[master v1.51.0](#master-v1510--calc-v1290).

### Verified

`verify.py check` against `.verify/baseline-1.51.0` (calc 1.29.0, spacecost
v0.8.0), after the Stage 2 and 3 replays: **all four cislunar cells MATCH**
(`26da59a4a0e60b37` / `f0a8a28fa60dfb91` / `bded3ad7998d1a9a` /
`da745840931dcf86`), which is the release's claim that nothing outside
`lunar_surface` moves; the mass ledger, never-worse, Stage 2 recompute and
ceiling checks pass. A fresh lunar row (2014 YN at 2.6143x, Stage 2 1.15.0,
calc 1.30.0) derives 92 quantities with 0 DIFFER and its verification sheet
reproduces 279 of 279 substitutions; the archived calc 1.26.0 lunar winner
(2018 DT, Stage 2 1.12.0) still derives with 0 DIFFER through the pre-v0.9.0
chain and descent. `verify_stage3.py` passes at v0.9.0.

### On disk

- **Stage 2**: the seven 1.15.0 tables are frozen under
  `campaign/stage2/mineral_value-1.15.0/`, and the live cislunar table is its
  1.15.0 replay (identical to 1.14.0 but for the stamp).
- **Stage 3**: the 1.20.0 set is frozen under
  `campaign/stage3/spacecost-0.8.0/`, and the live set is the v0.9.0 replay.
- The inputs it replaced are backed up under
  `asteroid_pipeline/_inputs_backup_2026-10-07_pre-v1.52.0/`.

## master v1.51.0 / calc v1.29.0

**The overshoot repair was refusing the missions it repaired, over the last
bit of a float.** calc 1.27.0 re-solves the payload of a stack that settled
over its vehicle so the stack sits exactly at the vehicle's capacity to LEO,
and then rechecks it with `m_launch > leo_cap`. The re-solved stack came out
over by a few units in the last place, **2.9e-11 kg on a 63,800 kg Falcon
Heavy**, and the repaired candidate was refused. Across seven destinations'
samples about one sampled body in twenty-four (984 of 23,100) had been scored on a worse mission than
one it could fly, and at `lunar_surface` that changed the winner.

### How it was found

Measuring rc-016 (the lunar descent re-pinned from 1,870 to 2,050 m/s), the
lunar winner moved to a body that got BETTER under the higher Delta-v, which
cannot happen to a mission that fits: adding Delta-v never makes one fit.
2014 YN on Falcon Heavy (expendable) and iodine produced no mission at all at
1,870 m/s and closed at 2,050. Every refusal line master executes was counted
under `sys.settrace` at both Delta-v: the settle-up recheck fired on every
rung at 1,870 and on three at 2,050, always at repair depth 1, with the
re-solved payload equal to the one it was solved at and the stack over by
2.9e-11 kg. At 2,050 some rungs happened to round the other way. **So the
winner change rc-016's measurement showed was this defect, not the descent**,
and rc-016 waits for this release so each effect is attributed to its own.

### What changes

- **New field `launch_capacity_rtol`** (default **1e-9**): how far over the
  vehicle's capacity to LEO a settled stack may land and still fly, as a
  fraction of that capacity. 1e-9 is 64 micrograms on a Falcon Heavy, far
  above float residue and far below anything physical. **0.0 is the strict
  test and calc 1.28.0 to the bit**, since `leo_cap * 1.0` is `leo_cap`.
- **`campaign/worked_calculation.py` applies it only to rows calc 1.29.0 or
  later wrote**, read off the row's own stamp because the release adds no
  column: an older row's run used the strict test.
- **The verification sheet says a stack on capacity is on it.** Its "why it
  lands under the vehicle" step holds the spare capacity to
  `(budget - m_at) k_out R_out`, an identity that is true to the residue, and
  for a stack the repair solved TO capacity the residue is all there is: the
  sheet's own check caught the two forms disagreeing at -2.9e-11 kg. Such a
  row now steps `M_LEO - m_launch` with exact operands and says why; every
  other row is as before (an archived calc 1.26.0 row: 271 of 271).

No output column moved.

### Verified

| | raw | raw searched | benef | benef searched |
|---|---|---|---|---|
| `launch_capacity_rtol = 0.0`, against `.verify/baseline-1.50.0` (calc 1.28.0) | **MATCH** `b5f3e1ef886e1864` | **MATCH** `df1498fce4601c71` | **MATCH** `dc8bffcf2d3b6ffc` | **MATCH** `1b2e41d84c93f777` |
| at the default, against the same baseline | DIFFER, `26da59a4a0e60b37` | DIFFER, `f0a8a28fa60dfb91` | DIFFER, `bded3ad7998d1a9a` | DIFFER, `da745840931dcf86` |
| pruned against unpruned, at the default | **MATCH** | **MATCH** | **MATCH** | **MATCH** |

At the default, serial against parallel matches on both searched cells, the
mass ledger closes to 0 kg on all four, and never-worse, the Stage 2
recompute and the market-ceiling checks all pass.

A repaired row the tolerance reaches (2014 YN, lunar_surface, Falcon Heavy on
iodine, one repair) derives 92 quantities with 0 DIFFER, and an archived calc
1.26.0 lunar winner (2018 DT) still derives with 0 DIFFER under the strict
test.

### What it moves, on samples

Stage 4 on each destination's archived v1.40.0 default cell's top 300 bodies
plus a 3,000-row stride, on the master v1.50.0 inputs (mineral_value 1.14.0,
spacecost v0.8.0), calc 1.28.0 against 1.29.0. `median` is among the bodies
that moved, as `median(1 - r)`:

| destination | bodies better | median among them | largest | worse | winner |
|---|---:|---:|---:|---:|---|
| `mars_orbit` | 328 | +9.47% | +57.95% | 0 | 350751, 4.36645x, unchanged |
| `cislunar` | 205 | +14.11% | +58.05% | 0 | 2018 DT, 4.5983x, unchanged |
| `lunar_surface` | 145 | +12.92% | +48.54% | 0 | **2005 QP87 2.89477x -> 2014 YN 2.86091x** |
| `leo` | 139 | +17.88% | +53.05% | 0 | 2005 QP87, 16.1519x, unchanged |
| `geo` | 108 | +14.08% | +43.58% | 0 | 2021 CX5, 6.1986x, unchanged |
| `earth_surface` | 51 | +3.56% | +51.97% | 1 | 2018 DT, 5,391.51x, unchanged |
| `mars_surface` | 8 | +0.94% | +44.98% | 0 | 2015 DS, 1.08536x, unchanged |

**No body entered or left any evaluable set**: every refused candidate had a
sibling that closed, so the defect cost bodies their best mission rather than
their only one. The median over each whole sample is 0.000%, and every winner
but the lunar one is the same float.

⚠️  **One body is worse, by 4 parts per million**: 2013 NF15 at
`earth_surface`, the same vehicle, propellant, fleet and programme, its payload
one unit in the last place different and its cost $2,932 higher. It has the
shape of [master v1.43.0's](#master-v1430--calc-v1270) finding that adding
candidates to a non-exhaustive search can move the neighbourhood it refines,
and it was not traced further.

## master v1.50.0 / mineral_value v1.14.0 / transportation v1.20.0

**Falcon Heavy (expendable)'s price band now reaches what NASA paid for one,
and because that row is the LEO price every delivered price is built on, the
whole model moves: every sampled body at every in-space destination gets
better, by 0.45% at `mars_surface` to 5.04% at `leo`.** General_Research
revision candidate rc-022, under the owner's decision (taken for Pegasus XL in
master v1.49.0) that a launch band may span a government full-service price as
well as a list price.

### What moved upstream (spacecost 0.8.0)

Falcon Heavy (expendable)'s band was SpaceX's $150M (2017) up to the same
figure carried forward by the 2026 Falcon 9 rise, $159M. Its high end is now
**$178M**, what NASA paid for the Falcon Heavy that launched Europa Clipper
(NASA OIG IG-24-001, p24; a 2021 award, stated unescalated). The centre goes
$154M to **$163M**, $2,414 to **$2,555/kg** to LEO. The anchor rule still
selects it; the next candidate is $3,333/kg.

| destination | delivered price, v0.7.0 | v0.8.0 | change |
|---|---:|---:|---:|
| `leo` | 2,414 | 2,555 | +5.8% |
| `geo` | 8,046 | 8,462 | +5.2% |
| `cislunar` | 6,878 | 7,236 | +5.2% |
| `mars_orbit` | 8,706 | 9,154 | +5.1% |
| `lunar_surface` | 42,635 | 43,338 | +1.6% |
| `mars_surface` | 184,811 | 186,306 | +0.8% |

### What moves here

- **Stage 2, mineral_value 1.14.0.** No line of the module changed. The 43
  used-in-space prices at each in-space destination follow the anchor, and
  `earth_surface`'s table is identical. Replayed from the quotes each 1.13.0
  table recorded, no network: a control replay on spacecost 0.7.0 reproduced
  all seven 1.13.0 tables exactly first, and the 0.8.0 replay then differs in
  `price_usd_per_kg` and `price_before_processing_usd_per_kg` only, on 43 rows
  per in-space table. No commodity changed its route.
- **Stage 3, transportation 1.20.0.** The Falcon Heavy (expendable) row, and
  the 1,107 summary rows that fly it. Replayed the same way.
- **`campaign/worked_calculation.py`** chooses the anchor an archived Stage 2
  table was priced at by its stamp, as it already did for spacecost 0.4.0: a
  table stamped 1.10.0-1.13.0 is derived at $2,414/kg, and
  `check_delivery_pricing` holds that choice to every used-in-space price the
  table carries.

### Measured

Stage 4, calc 1.28.0, on each destination's archived v1.40.0 default cell's
**top 300 bodies plus a 3,000-row stride**, `--preset full`, three ways: the
1.13.0 Stage 2 and 1.19.0 Stage 3 tables (A); the new Stage 3 alone (S3); and
both new (B). r is the new objective over the old, and the figure is
`median(1 - r)`:

| destination | flies FH (exp) | FH price alone (S3 / A) | anchor alone (B / S3) | both (B / A) | winner, A -> B |
|---|---:|---:|---:|---:|---|
| `leo` | 70.0% | -0.497% | +5.510% | **+5.042%**, 3,300 / 0 | 2005 QP87, 17.0092x -> 16.1519x |
| `cislunar` | 68.6% | -0.524% | +4.952% | **+4.454%**, 3,300 / 0 | 2018 DT, 4.8379x -> 4.5983x |
| `geo` | 82.8% | -0.506% | +4.898% | **+4.417%**, 3,300 / 0 | 2021 CX5, 6.51851x -> 6.1986x |
| `mars_orbit` | 71.2% | -0.505% | +4.888% | **+4.407%**, 3,300 / 0 | 350751, 4.59084x -> 4.36645x |
| `lunar_surface` | 91.1% | -0.417% | +1.622% | **+1.212%**, 3,300 / 0 | 2005 QP87, 2.93514x -> 2.89477x |
| `mars_surface` | 70.0% | -0.361% | +0.803% | **+0.445%**, 3,300 / 0 | 2015 DS, 1.09136x -> 1.08536x |
| `earth_surface` | 16.5% | 0.000% (544 worse) | 0 | **0.000%**, 0 / 544 | 2018 DT, 5,374.37x -> 5,391.51x |

The A column reproduces the committed winners: `leo`'s 17.0092x and
`earth_surface`'s 5,374.37x are [master v1.46.0](#master-v1460--mineral_value-v1130--transportation-v1180)'s
calc 1.27.0 figures exactly, and `cislunar`'s 4.8379x is README's v1.40.0
cell. **No body entered or left the evaluable set** at any destination, and
**no winner changed body**.

🚨  **A DEARER LAUNCH MAKES IN-SPACE MINING LOOK BETTER, AND THAT IS THE
MODEL'S PREMISE, NOT A DEFECT.** The two halves pull opposite ways: the
missions that fly Falcon Heavy pay about 0.5% more, while every kilogram sold
in space is worth the launch it avoids, which rose 5-6% in orbit. The revenue
half wins everywhere a delivered price exists, and loses nowhere because it
reaches every body. `earth_surface` has no delivered price, so it sees only
the cost: its median does not move and 544 bodies that fly the vehicle are up
to 1.76% worse. **Read that before quoting a better objective as better
economics**: anchoring the revenue on a government full-service price was a
decision about which price a buyer would otherwise pay, and the results now
carry it.

⚠️  **A handful of `geo` bodies improve by far more than the price**, up to
46% (78046, 166.7x to 90.4x). All are uneconomic, objective 90x and above, and
on each the search picks a much heavier load at the higher price (78046: 9.7 t
to 18.9 t, same vehicle and propellant). The mechanism is not measured here; it
is nowhere near a winner.

### On disk

- **Stage 2**: the seven 1.14.0 tables are frozen under
  `campaign/stage2/mineral_value-1.14.0/`, and the live cislunar table is its
  1.14.0 replay; the 1.13.0 tables were already frozen.
- **Stage 3**: the 1.19.0 set is frozen under
  `campaign/stage3/spacecost-0.7.0/`, and the live set is the v0.8.0 replay.
- The inputs it replaced are backed up under
  `asteroid_pipeline/_inputs_backup_2026-10-07_pre-v1.50.0/`. Stage 1 and
  Stage 4's code are untouched; no config field moved.

## master v1.49.0 / transportation v1.19.0

**spacecost moves from `v0.6.1` to `v0.7.0` (data contract 1.18.1 to 1.19.0):
two launch prices become the bands their sources give, and no Stage 4 number
moves.** Both are General_Research revision candidates, settled by the owner's
decision that a launch band may span a government full-service price as well
as a list price.

### What moved upstream (spacecost 0.7.0)

- **Electron** (rc-081): $7.5M was attributed to Rocket Lab's FY2026 Q1 10-Q,
  which does not contain it (re-read from EDGAR). Its MD&A gives revenue per
  launch of $7.1M in Q1 2025 and $9.3M in Q1 2026, and those are now the band;
  the centre is $8.13M, $26,226/kg to LEO where it was $24,194.
- **Pegasus XL** (rc-078): the band runs from the $40M (2017) list price
  carried to 2026 by CPI-U ($54M) to what NASA's Launch Services Program paid
  for ICON, $56M (2017) at the same factor ($76M). Centre $64.1M,
  $143,722/kg where it was $121,076.

A column-by-column comparison against 0.6.1 differs in those two rows, the 23
spacecost summary-sample rows that fly them, and `pipeline_version`. The LEO
price anchor, Falcon Heavy (expendable), does not move.

### What does not change

Neither row can fly a mission this pipeline prices: Electron carries nothing
past LEO and Pegasus XL is retired. Measured rather than argued: `verify.py check`
against a baseline taken at master v1.48.0 on the 1.18.0 tables, after the
rebuild, reproduces all four cell hashes (149 of 149 columns identical on
each), and the mass ledger, never-worse, Stage 2 and ceiling checks all pass.

The same decision reaches **Falcon Heavy (expendable)** (rc-022), whose band
would rise to NASA's $178M Europa Clipper price. That row is the LEO price
anchor every in-space destination is priced from, so it moves every Stage 2
table and every cell, and needs a delivery price that knows its epoch before
the archived cells can still be derived. It is the next release, not this one.

### On disk

- **Stage 3**: the 1.18.0 tables the v1.46.0 to v1.48.0 cells read are frozen
  under `campaign/stage3/spacecost-0.6.0/`, and the live set is v0.7.0 rebuilt
  by replaying the three fuel quotes the 1.18.0 `propellants.csv` recorded. A
  control replay on v0.6.1 first reproduced every live value (only the four
  0.6.1 notes cells differed), and the v0.7.0 replay differs from the live set
  in the Electron and Pegasus XL rows and the summary rows that fly them.
- Stage 1, Stage 2 and Stage 4's code are untouched; no config field moved.

## master v1.48.0 / transportation v1.18.1

**spacecost moves from `v0.6.0` to `v0.6.1` (data contract 1.18.0 to 1.18.1),
and no value moves.** All three items are revision candidates in the
General_Research evidence registry, whose sources were re-read before the edit;
for one of them the re-read changed the fix.

### What moved upstream (spacecost 0.6.1)

- **Mining reliability growth exponent** (rc-084): the note credited
  MIL-HDBK-189 with alpha at 0.3-0.6 for an "active" growth programme and
  0.1-0.2 for "passive" fielding. MIL-HDBK-189C draws no such split. The
  registry read the handbook as giving no band at all and proposed dropping
  the numbers; it does give one, in Table II (5.2.6.2), split by SYSTEM TYPE
  rather than by programme: 0.27-0.64 for one-shot systems (median 0.47) and
  0.23-0.53 for time-based ones (median 0.32). The row's 0.30 sits near the
  bottom of both and stands, and the note now says its 0.10 low end is a
  sensitivity bound below every figure the handbook gives.
- **Starship (projected)** (rc-082): the $90M low end is Voyager
  Technologies' commitment for one Starlab launch in its IPO prospectus (Form
  424B4, Jun 2025), not a 2026 contract; the FY2025 10-K names the contract and
  states no price. Re-read from EDGAR before the edit.
- **MMH / NTO and Hydrazine** (rc-083): the "DOD FY20" standard prices both
  rows cite can no longer be found. DLA Energy's FY2025 Aerospace Standard
  Prices are quoted beside them (MMH ~$497/kg, NTO MON-3 ~$235/kg, hydrazine
  ~$365/kg) as the government comparison, and the values are not re-pinned to
  them: an owner decision, since they are DoD prices including DLA overhead and
  a five- to seven-fold move on five propellant rows.

A column-by-column comparison of all seven of spacecost's committed reference
files against 0.6.0 differs in `notes` (4 cells) and `pipeline_version` only.

### What changes here

- The spacecost tag in all seven places that type it, and the transportation
  stamp to `1.18.1`, which `verify_stage3.py` check 2 holds to the package.
- README's reliability-growth paragraph, which repeated the "active band"
  attribution.

### What does not change

**Stage 4 reads no `notes` column**, so a run against the new tables is
bit-identical to one against the old by construction, and Stage 3 was not
re-run: the tables on disk stay at `1.18.0`, and the one `stamp_check()` line
that says so is expected.

## master v1.47.0 / calc v1.28.0

**A pass of the sizing loop that overshoots its vehicle now backs the loop
off instead of refusing the mission, and on every destination's sample that
roughly doubles the bodies the model can reach without moving any headline.**
It closes [master v1.43.0's open item](#master-v1430--calc-v1270): the same
cliff as the settle-up overshoot, one pass earlier.

### The defect

Pass 1 of the sizing loop solves the payload with no plant and no electric
stage aboard. Pass 2 flies the stage and the plant sized for that payload,
and if the stack no longer closed, the candidate was refused. But the stage
was sized for a payload the stack could never carry once the stage was aboard;
a smaller payload with a smaller stage and a smaller plant closes. The fixed
point existed and the iteration started on the wrong side of it.
`_closes_carrying_its_own_stage` measured this refusal at **74.3%** of every
candidate evaluated at cislunar in calc 1.17.4, and pruned on it, soundly
against the loop and not against the existence of a mission.

### What changes

- **New field `damp_sizing_loop`** (default **True**). A pass after the first
  whose stack does not close moves the loop's state back toward the state the
  last closing pass was solved at, halving the step each time, down to a
  thousandth, and the loop carries on at the reduced step with 36 more passes.
  A damped loop must converge or it is refused. **False is calc 1.27.0 to the
  bit**, and so is every candidate that closes at every pass, because at a
  step of 1.0 the new state is assigned rather than blended.
- **New output column `sizing_damped`**: the back-offs the row's loop took,
  counting any repair's re-solves; 0 for a mission whose every pass closed.
- **The pre-filter's second stage sizes its stage off a floor** without ISRU:
  the full-vehicle outbound load (the same at every hardware mass) plus the
  EMPTY return vehicle's, less the loop's 1%. Every converged state flies at
  least that stage, so the refusal is still sound; under ISRU pass 1's stage is
  already the floor. See CLAUDE.md,
  [a pre-filter proven sound against an iteration](LESSONS.md#a-pre-filter-proven-sound-against-an-iteration-is-not-proven-sound-against-the-problem).
- **The concentration search refines around the best undamped coarse rung**
  as well as the unrepaired and the overall one. The undamped winner is calc
  1.27.0's overall winner, so every candidate 1.27.0 priced is still priced.
- **The worked calculation and the verification sheet derive a damped loop**:
  each back-off, and the blend every pass after it is solved at.

### Verified

| | raw | raw searched | benef | benef searched |
|---|---|---|---|---|
| damping off, against `.verify/baseline-1.46.0` (calc 1.27.0) | **MATCH** `636f71ab37008f73` | **MATCH** `3d16c80392bb81ad` | **MATCH** `a2ecad96be71c05d` | **MATCH** `3b453a750cf03edd` |
| damping on, evaluable rows | 149 -> **358** | 149 -> **358** | 58 -> **135** | 58 -> **135** |
| rows better / worse | 51 / **0** | 59 / **0** | 19 / **0** | 19 / **0** |
| best case | 2022 NX1, the same float | 2022 NX1, the same float | 2018 GT11, the same float | 2018 GT11, the same float |
| pruned against unpruned, damping on | **MATCH** | **MATCH** | **MATCH** | **MATCH** |

The mass ledger closes to 0 kg on the damped cells and no row's launch mass
exceeds its vehicle. A damped row (2021 ND73, raw) derives 92 quantities with
0 DIFFER, its verification sheet reproduces 237 of 237 substitutions, and its
page audit is complete. `verify.py invariants` passes at the new default.

### What it is worth, on samples

Two samples per destination, at the live tables (mineral_value 1.13.0,
spacecost `v0.6.0`), damping off against on. The first is the archived
v1.40.0 default cell's top 300 bodies plus a ~3,000-row stride, the sample
v1.43.0 and v1.46.0 were measured on; its damping-off side is v1.46.0's own
measurement, reproduced bit for bit at cislunar. It holds only bodies that
were evaluable, so it cannot see a body the damping makes reachable; the
second is a 3,000-body stride over the whole catalog, which can.

| destination | archived sample: rows better / worse | median improvement of a moved row | top 300 moved | winner, unchanged | catalog stride: evaluable bodies |
|---|---|---|---|---|---|
| `cislunar` | 964 / **0** of 3,306 | 95.0% | 0 | 2018 DT, 4.8379x | 1,142 -> **2,654** |
| `lunar_surface` | 1,270 / **0** of 3,302 | 94.9% | 0 | 2005 QP87, 2.9351x | 1,093 -> **2,651** |
| `mars_surface` | 773 / **0** of 3,301 | 99.1% | 0 | 2015 DS, 1.0914x | 1,541 -> **2,663** |
| `mars_orbit` | 1,341 / **0** of 3,308 | 46.5% | 0 | 350751, 4.5908x | 1,668 -> **2,667** |
| `leo` | 708 / **0** of 3,300 | 98.9% | 0 | 2005 QP87, 17.0092x | 1,474 -> **2,668** |
| `geo` | 551 / **0** of 3,307 | 95.3% | 0 | 2021 CX5, 6.5185x | 1,191 -> **2,658** |
| `earth_surface` | 953 / **0** of 3,300 | 35.7% | 0 | 2018 DT, 5,374.37x | 1,648 -> **2,669** |

✅  **No row anywhere gets worse, no winner moves by a single float, and no
body in any top 300 moves.** What the cliff was doing was choosing a far worse
architecture for between a sixth and two fifths of
the bodies the model could already reach, and refusing between a third and a
half of the catalog outright.

🚨  **THE BODIES IT ADDS ARE ALL ELECTRIC AND MOSTLY EXPENSIVE**, so the median
EVALUABLE body reads worse at six destinations (cislunar 20.4x -> 27.4x on the
stride) while no body that was evaluable got worse. On the 400-row `verify.py`
cells every new row flies xenon on solar power, at a median outbound
delta-v of about 15.8 km/s against about 13 km/s for the bodies that were
already reachable. **Compare paired bodies, never the medians of two evaluable
sets**, which is the denominator rule in CLAUDE.md arriving at full size.

⚠️  **`geo` adds one row to its archived sample**: a body calc 1.27.0 refused on
the v1.46.0 tables, which is one of the two rows v1.46.0 traced to this cliff.

⚠️  **Runtime is not measured on a full cell.** On the capped `verify.py` cells
the damping costs 1.00-1.08x, and the unpruned search runs about as fast as the
pruned one, so the floor now prunes little; THE SAMPLING RULE says a capped
cell predicts neither. The seven full cells have not been re-run.

## master v1.46.0 / mineral_value v1.13.0 / transportation v1.18.0

**Sixteen General_Research revision candidates settled by their own
sources, with no modelling choice left in any of them.** Twelve Stage 2 values
and four spacecost rows move to the figure the cited document gives at the
row's own date; two more candidates are declined because the registry's own
evidence says the cells are right. Every candidate that does ask for a choice
(a commercial against a government launch price, a comet against a Tagish
Lake end-member, which chondrite a C-type row follows) is left open and named
in the registry.

### Stage 2 (mineral_value 1.13.0)

| row | was | now | source, at the row's date |
|---|---|---|---|
| nickel | 16.50 | **18.806** | World Bank Pink Sheet, May 2026 average |
| iron | 0.50 | **0.319** | USGS MCS 2026, No. 1 HMS composite, 2025 average ($319/t) |
| iridium | 160,000 | **257,206** | Johnson Matthey, Q1-2026 $8,000/oz |
| ruthenium | 16,000 | **56,263.8** | Johnson Matthey, Q1-2026 $1,750/oz |
| titanium | 9.00 | **13.00** | USGS MCS 2025, 2024 sponge import value |
| gallium | 600 | **500** | USGS MCS 2025, 2024 high-purity import value |
| ammonia | 0.45 | **0.485** | USGS MCS 2025: $440 per SHORT ton |
| silver | 950 | 2,436.5 | LBMA, 2026-05-29 |
| copper | 8.80 | 13.543 | World Bank Pink Sheet, May 2026 average |
| platinum | 45,000 | 61,472.2 | LBMA, 2026-05-29 (was a Heraeus forecast midpoint) |
| cobalt, world production | 2.3e8 kg/yr | **3.1e8** | USGS MCS 2026, 2025 estimate |
| ammonia, world production | 1.8e11 kg/yr | **1.5e11** | USGS MCS 2025, 2024 estimate, and the row's own comment |
| `geo` absorption | 40,000 kg/yr | **44,600** | 613 active GEO payloads (McDowell GCAT, Jan 2026) at the 72.7 kg/yr 1.9.0 implied |

⚠️  **Silver, copper and platinum are fallbacks**, and every run that
reaches yfinance prices them from SI=F, HG=F and PL=F instead, so they move no
number here; they were wrong for an offline run. The bold rows are the ones a
run actually reads. Declined: Ir/Rh/Ru world production (rc-058), which JM's
2025 primary supply (7.1 / 21.8 / 30.2 t) puts within 6% of the cells.

**Replayed from the recorded quotes, no network**: exactly the edited rows
differ, in all seven tables. In space the large moves are the two PGMs:
iridium roughly 1.8x at every orbit, and **ruthenium from $0 to $11,325-30,854/kg**
at the five in-space destinations it now beats the downleg at (still $0 at
`mars_surface`, whose downleg is $96,394). Nickel and iron move by $2 or less
in space, where launch cost avoided is the price.

Stage 4, calc 1.27.0, on each destination's archived v1.40.0 default cell's
**top 300 bodies plus a ~3,000-row stride**, the 1.12.2 table against the
1.13.0 one, `--preset full`, the live Stage 3 tables on both sides:

| destination | paired | better / worse | median `1 - r` | winner, 1.12.2 -> 1.13.0 |
|---|---|---|---|---|
| **`earth_surface`** | 3,300 | **3,300 / 0** | **+10.28%** | 2018 DT, **6,154.06x -> 5,374.37x** |
| `geo` | 3,306 | 2,530 / 4 | +0.020% | 2021 CX5, 6.6331x -> 6.5185x |
| `leo` | 3,300 | 1,916 / 95 | +0.013% | 2005 QP87, 17.0106x -> 17.0092x |
| `lunar_surface` | 3,302 | 2,763 / 4 | +0.002% | 2005 QP87, 2.93526x -> 2.93515x |
| `mars_surface` | 3,301 | 3,301 / 0 | +0.0005% | 2015 DS, 1.091367x -> 1.091355x |
| `mars_orbit` | 3,308 | 31 / 1,852 | -0.0001% | 350751, 4.590828x -> 4.590840x |
| `cislunar` | 3,306 | 57 / 2,239 | -0.001% | 2018 DT, 4.837895x -> 4.837899x |

✅  **Only `earth_surface` moves, and it moves the right way for the right
reason**: a terrestrial market is where a kilogram of nickel, iridium or
ruthenium is sold at its terrestrial price, so every sampled body improves.
In space the cheaper iron is the only term most bodies see, which is why
`cislunar` and `mars_orbit` get worse by parts per million. The `geo` and
`leo` winners in this table are calc 1.27.0's, not README's v1.40.0 ones.

🚨  **TWO `geo` ROWS MOVED THE WRONG WAY, AND BOTH ARE THE OPEN CLIFF, NOT
THE PRICES.** 18075 (M) leaves the evaluable set and 111694 (X) gets 2.26x
worse, under prices that only rose and a ceiling that only widened. Probed one
body at a time: with `model_refinery` off both behave exactly as the prices
say (18075 at 124.64x -> 124.56x, 111694 at N = 1 52.921x -> 52.920x), and a
three-times-finer concentration grid does not recover 111694. That is
[master v1.43.0's open item](#master-v1430--calc-v1270), the flown refinery
making the pass-2 sizing cliff sensitive to what the knapsack loads, surfaced
here by a price rather than caused by one. It waits for the decision that
section asks for.

### Stage 3 (spacecost v0.6.0, transportation 1.18.0)

spacecost 0.6.0 (data contract 1.18.0) re-pins four rows the same way:
**Atlas V 551** carried from 2016 to 2026 dollars, $153M to **$211M**
($8,132 to $11,215/kg to LEO); **Minotaur IV**'s high end at CPI-U to Aug 2026,
$72M to $76M (centre $60.0M to $61.6M); **Pegasus XL** $40M to $54M; and
**Deep Space Network time** $1,530 to $2,082/hr from JPL's Rev H rate base.
Stage 4 reads `usd_per_kg_to_leo` and no DSN row, and Pegasus is `retired`,
so only Atlas V and Minotaur IV can reach a mission.

Measured on every body an archived v1.40.0 default cell flew on Atlas V (468
at `earth_surface`, 29 at `lunar_surface`, 2 at `leo`, 1 at `mars_orbit`),
with the 1.13.0 Stage 2 tables on both sides and the live 1.17.0 Stage 3 set
against the 1.18.0 replay: **at calc 1.27.0 only 11 of those 500 still fly
it.** Ten `lunar_surface` bodies move to Proton-M, a median 2.09% worse and at
most 2.36%; the one `mars_orbit` body stays on Atlas V, 2.53% worse; the other
489 are identical in every column, and no winner moves. ✅  A control, the
3,300-row `earth_surface` sample above, is identical in every column under
both Stage 3 sets, which is what "only a mission that flies the vehicle can
see its price" predicts.

Left open in the registry, each for a reason the release should not settle:
raising Falcon Heavy (expendable)'s band to NASA's $178M (rc-022) would move
its central price toward a government full-service price, and the lunar
descent (rc-016) is right to move but moves every archived lunar price with
it, so it waits for a delivery chain that knows its epoch.

### On disk

- **Stage 2**: the seven 1.13.0 tables are frozen under
  `campaign/stage2/mineral_value-1.13.0/`, and the live cislunar table is
  its 1.13.0 replay.
- **Stage 3**: the 1.17.0 tables the v1.40.0 cells read are frozen under
  `campaign/stage3/spacecost-0.5.0/`, and the live set is v0.6.0 rebuilt by
  replaying the three fuel quotes the 1.17.0 `propellants.csv` recorded. A
  control replay on v0.5.3 first reproduced every live value, so the only
  values that differ are the four rows above.
- Stage 1 and Stage 4's code are untouched; no config field moved.

## master v1.45.0 / mineral_value v1.12.3 / transportation v1.17.3

**spacecost moves from `v0.5.2` to `v0.5.3` (data contract 1.17.2 to 1.17.3),
one Stage 2 note is corrected, and no value moves.** All five items are
revision candidates in the General_Research evidence registry, which read the
cited documents and found the attribution, not the number, wrong. The
value-moving candidates it holds against these tables are left for a release
that re-measures.

### What moved upstream (spacecost 0.5.3)

- **16 Psyche** (rc-068): 2.29e19 kg is the Kretlow (2020) SiMDA perturber
  mass, as Kretlow 2022 Table 2 lists it, not Siltala & Granvik's; their GM
  gives 2.22e19 kg, now quoted beside it.
- **65803 Didymos** (rc-067): neither 5.28e11 kg nor 390 m is in Daly et al.
  2023, whose Table 1 gives (5.6 +/- 0.5)e11 kg for the system and a 761 m
  diameter. Both cells sit inside that 1-sigma and stay, labelled unsourced.
- **1-sol Mars orbit TEI** (rc-070): 900 m/s is now labelled the Hohmann
  floor; DRA 5.0 flies 1.563 km/s from the same orbit.
- **Mars retroprop descent** (rc-072): DRA 5.0 Table 4-3's 595 m/s is cited,
  and 800 stays as the conservative side of it.

A column-by-column comparison of all seven of spacecost's committed reference
files against 0.5.2 differs in `notes` (4 cells) and `pipeline_version` only.

### What changes here

- The spacecost tag in all seven places that type it, and the transportation
  stamp to `1.17.3`, which `verify_stage3.py` check 2 holds to the package.
- **Tungsten** (rc-063, mineral_value `1.12.3`): the note cited "APT ~$340/mtu
  in 2024 (USGS MCS 2025)", and MCS 2025 withholds the tungsten price in every
  year. It now cites MCS 2026: Rotterdam APT ran from $331 to $675 per mtu
  during 2025, so the 45.00 cell is the start-of-2025 level (~$42/kg W),
  which is what the row's 2025-01-31 date already says. The end-of-2025 level,
  ~$85/kg W, is in the note for whoever re-prices it. The note is a column of
  the Stage 2 CSV, so the stamp moves.
- `IN_SPACE_ANNUAL_DEMAND_KG` carries the two published lunar demand forecasts
  beside the cislunar and lunar_surface rows (rc-056): Kornuta et al. 2019's
  450 t/yr near term, and LunA-10's 500-2,500 t/yr. A comment, not a re-pin;
  the block stays judgement.

### What does not change

**Stage 4 reads no `notes` column**, so a run against the new tables is
bit-identical to one against the old by construction, and neither Stage 2 nor
Stage 3 was re-run: that would re-fetch live prices over the only copies of
the tables the current measurements were taken against. The cost is the
`stamp_check` lines naming the files on disk as older than the modules, which
are correct and mean nothing more.

## master v1.44.0 / transportation v1.17.2

**spacecost moves from `v0.5.0` to `v0.5.2` (data contract 1.17.0 to 1.17.2),
and no value moves.** Both releases correct citations only. 0.5.1 withdrew two
dead ones; this repo never repinned to it, so this release picks it up too.
0.5.2 corrects twenty-one attributions that the General_Research evidence
registry found naming documents that do not hold their numbers. Both are
recorded in
[spacecost's CHANGELOG](https://github.com/loggger101/spacecost/blob/main/CHANGELOG.md).

### What moved upstream

- **0.5.1**: the beneficiation-energy row and the HTP-98 price now call
  themselves unsourced. They had cited a grades 7-8 classroom worksheet and a
  vendor page that has since gone (rc-048, rc-061).
- **0.5.2**: four NASA DRA 5.0 attributions are corrected. DRA contains none
  of the 2.65 km/s arrival v-infinity, the 2,100 m/s LMO TEI or the 4,100 m/s
  Mars ascent, and its TMI swing is 3.5-4.1 km/s, not 3.6-4.3. SP-125 is no
  longer cited for the ascent delta-v and ITU-R S.1003 no longer for GEO
  eclipses. The NEA "median" is now called a peak. The MMRTG mass is 44 kg,
  and Pu-238 output is a goal that was missed. The 2023 insurance reset
  followed Viasat-3 and Inmarsat 6-F2, not Intelsat 33e. The Mars entry
  survival fractions are recomputed on JPL's best-estimated entry masses. The
  rest are listed in spacecost's CHANGELOG. **Every one is a `notes` cell or a comment.**
  A column-by-column comparison of all seven of spacecost's committed reference
  files against 0.5.1 differs in `notes` (21 cells) and `pipeline_version`
  only.

### What changes here

- The spacecost tag in all seven places that type it, and the transportation
  stamp to `1.17.2`, which `verify_stage3.py` check 2 holds to the package.
- The Mars entry survival fractions quoted in README and CLAUDE.md: MSL
  **28.5%** and Perseverance **30.5%**, where they said 27.6% and 29.8%.
  `MARS_LANDED_MASS_FRACTION` stays 0.30 and still sits at the better of the
  two.
- CITATIONS.md's Horizons endpoint, which answered HTTP 404, is now the live
  `https://ssd.jpl.nasa.gov/api/horizons.api` (rc-049). No pipeline code calls
  it.

### What does not change, and why the tables on disk stay at 1.17.0

**Stage 4 reads no `notes` column** (`modules/calc.py` never names one), so a
Stage 4 run against 1.17.2 tables is bit-identical to one against 1.17.0 by
construction. The Stage 3 CSVs in `asteroid_pipeline/transportation/` were
**not** re-run, and that follows the rule in `modules/transportation.py`:
re-run Stage 3 when a row changes, not when a stamp does. A re-run would
re-fetch three live fuel prices over the only copy of the tables every
current measurement was taken against. The cost is one `stamp_check` line per
run, naming the files as 1.17.0 against a module at 1.17.2. That line is
correct and means nothing more. The worked calculation and the verification
sheet print a row's citation from the tables the run read, so a page about a
run on the 1.17.0 tables still shows the old wording. That is the point of
reading them.

### The worksheet's last false lines (same day, no stamp)

`campaign/verification_sheet.py --check` failed four substitution lines on a
raw row, and they have been failing since before the mineral phases landed.
Three of them printed a formula without a clamp or condition the model
applies: the synodic period's ten-year cap, the rig salvage credit being zero
when N = 1, and the payload flown being the smallest of four ceilings. The
sheet had no step for that last one at all. The fourth was a subtraction that
cancels four digits and now prints its operands with `repr`.
`worked_calculation_doc.py` printed the same uncapped synodic formula, and on
N = 1 rows it explained a zero salvage credit as "the rig is used up exactly".
Both are fixed. All four `.verify/baseline-1.40.0` cells and a repaired lunar
row now check clean, and `--self-test` still fails a planted value. These are
campaign scripts, so no `pipeline_version` moves and `master.py` is untouched.
See
[a checker run only on the best case](LESSONS.md#a-checker-run-only-on-the-best-case-has-never-run-on-the-rest).

## master v1.43.0 / calc v1.27.0

**A mission whose settled stack lands a fraction of a percent over its
vehicle is now flown with a little less payload, not refused.** And the
finding v1.42.0 recorded as "the payload knapsack ignores the refinery" was
the wrong diagnosis of this.

### What v1.42.0 got wrong, and what the defect is

v1.42.0 saw body 552702 at `lunar_surface` score 291x with chromite in its
hold and 20x without, and concluded the greedy knapsack was loading an
energy-hungry phase that stopped the mission closing. Tracing the refused
candidate (SLS Block 1 on iodine) through `_evaluate_combo_at_ratio`, guard
by guard, says otherwise:

| concentration ratio | refused by | by how much |
|---|---|---|
| 1.0 to 2.65 | the in-loop cascade (`if not cascade["viable"]`) | an electric stage of 42 t |
| 4.30 | **the settle-up's launch recheck** | **0.1585%** over the vehicle |
| 7.00 | the settle-up's launch recheck | 0.1450% |
| 11.39 | the settle-up's launch recheck | 0.1351% |
| 18.52 | the settle-up's launch recheck | 0.0908% |

🚨  **THE GOOD MISSIONS DIED 0.1% OVER A 95-TONNE VEHICLE.** The sizing loop
stops when every term is within 1% and carries forward the payload it solved
at the PREVIOUS pass's hardware (which CLAUDE.md records as deliberate). The
settle-up then re-sizes the plant at that payload, and when it comes out a
little heavier the stack lands over the vehicle, and `if m_launch > leo_cap:
return None` threw the whole candidate away. A tolerance of 1% in the loop
was being enforced as a cliff at 0% after it. The chromite price only decided
which side of the cliff each rung landed on, and the flown refinery made the
cliff common, because it makes the plant more sensitive to the payload than
anything before it did.

### What changes here

- **New field `repair_settled_overshoot`** (default **True**). When the settled
  stack overshoots, the payload is re-solved against the hardware actually
  flown and the candidate priced again with that as a ceiling, at most three
  times; a lighter payload never needs a heavier plant, so the second stack
  fits. A candidate that fit before never reaches this path. False is calc
  1.26.0 to the bit.
- **New output column `settle_repairs`**: how many times the row's mission was
  re-solved; 0 for one that fit.
- **The concentration search refines around two rungs where it used to refine
  around one**: the overall coarse winner and the best UNREPAIRED one. Without
  that, the repair made rows worse: on the first build, 4, 5 and 23 rows of the
  three samples below, up to **5.3%**, every one a refinement neighbourhood that
  had moved to a repaired rung and stopped visiting the ratio that used to win.
  The unrepaired winner is exactly calc 1.26.0's coarse winner, so refining
  around it re-prices every candidate 1.26.0 priced, and the repair can only add
  options. With the repair off the two are always one rung, and the search is
  1.26.0's.
- **The worked calculation and the verification sheet derive a repaired
  mission**: the first stack's overshoot, the ceiling as the same closed form
  at that stack's hardware, and the payload flown as the smaller of the two,
  every line checked like the rest. Whether a row's run repaired is read off
  the row: a row with no `settle_repairs` column predates it, and is derived
  as its run refused.

### What it is worth, on samples

Each cell's archived top 300 bodies plus a 3,000-row stride, at the
mineral_value 1.12.2 tables, the repair on against off:

| | cislunar | `lunar_surface` | `mars_surface` |
|---|---|---|---|
| repair off against calc 1.26.0 | **identical**, 146 shared columns | **identical** | **identical** |
| rows | 1,441 | 1,392 | 1,840 |
| winning mission was a repaired one | **550** | **589** | **654** |
| rows that moved | 566, all better | 594, all better | 748, all better |
| median improvement of a moved row | 3.73% | 11.04% | 2.96% |
| improved by more than 1.5x | 83 | 161 | 29 |
| largest improvement | 13.1x | 69.6x | 31.1x |
| rows worse | **0** | **0** | **0** |
| evaluable rows | unchanged | unchanged | unchanged |
| winner | 2018 DT, 4.8379x, the same float | 2005 QP87, 2.9353x, the same float | 2015 DS, 1.0914x, the same float |
| top 300: rows moved / median change | 152 / 0 | 133 / 0 | 59 / 0 |

✅  **The headlines stand and about two bodies in five were being scored on
the wrong mission.** The best case at every destination measured is the same
float, and in each top 300 the median does not move; what moved is the
population, where the cliff had been choosing a worse architecture for
roughly 40% of bodies.

### What it does not fix: the same cliff, one pass earlier

v1.42.0's refinery-on against refinery-off comparison, repeated with the
repair: the rows over 1.5x worse with the payload halving fall from **141 to
107** at cislunar and from **188 to 71** at `lunar_surface`. Each that remains
was traced by pricing the refinery-off winner's architecture with the refinery
on and recording the guard that refused it:

| guard | cislunar | `lunar_surface` |
|---|---|---|
| the in-loop cascade (`if not cascade["viable"]`), pass 2 or later | **87** | **49** |
| the radioisotope plant over `rtg_max_power_w` | 20 | 18 |
| the architecture closes; the search chose another | 0 | 4 |

🚨  **THE IN-LOOP REFUSAL IS THE SAME CLASS, AND IT IS THE LARGER ONE.** Pass 1
solves the payload with no plant and no electric stage aboard; pass 2 sizes the
electric stage for that payload and flies it, and if the stack no longer closes
the candidate is refused. Body 2023 TN102: a 19,576 kg pass-1 payload sizes a
26,625 kg electric stage, and with the refinery's 65 kg plant and its draw
added the pass-2 stack does not close at any ratio, while with the refinery off
the same loop converges at 5,762 kg and 14.2x. A fixed point exists in both
cases; the iteration starts from the wrong side of it.

⚠️  **This is not fixed here, deliberately.** `_closes_carrying_its_own_stage`
documents that pass 2 refuses **74.3% of every candidate evaluated** at
cislunar, and prunes them before the loop on exactly this ground; that pruning
is sound against the loop's own iteration, not against the existence of a
mission. Damping the loop instead would make a large share of the electric
search newly feasible, change the pre-filter, cost runtime, and could move the
headlines. It is recorded in CLAUDE.md as open. The radioisotope refusals are a
supply limit and are not a defect.

### The full `lunar_surface` cell at this release

Run 2026-10-06 01:29 to 05:12 over every row of `data-2026-09-29c`,
12 workers, detached under Task Scheduler, **13,392 s** of Stage 4, on the
mineral_value 1.12.2 table (frozen as
`campaign/stage2/mineral_value-1.12.2/`). Archived as
`campaign/cells/lunar_surface__benef__search-on__calc-1.27.0__spacecost-0.5.0.csv.gz`.

| | calc 1.26.0, table 1.12.0 (2026-10-01) | **calc 1.27.0, table 1.12.2 (this run)** |
|---|---|---|
| winner | 2018 DT (M), 2.9068x | **2005 QP87 (X), 2.9353x**, not a repaired mission |
| next | 2005 QP87 2.9167x, 2018 LQ2, 2013 EC20, 762379 | 2018 LQ2 (Xn) 2.9627x, 762379 (X) 2.9726x, 2013 EC20 (X) 2.9736x, 2010 CE55 (X) 2.9954x |
| evaluable bodies | 567,904 | **568,258** |
| median body | 8.7376x | **8.2537x** |
| rows whose mission was repaired | (none) | **234,344 (41.24%)**, depth up to 3 |
| Stage 4 wall clock | 7,585 s | 13,392 s |

✅  **The sample's prediction held exactly.** The top-300 runs of
master v1.41.0 and v1.42.0 put 2005 QP87 first at `2.935254772783742`; the full
cell returns that float, at the same payload and programme. The winner is
the 1.12.1 schreibersite correction's, not this release's: neither it nor any
of the top five was repaired.

⚠️  **The paired comparison mixes three releases and is reported as such.**
Over the 567,784 bodies in both cells, 248,241 are better, 259,483 worse and
60,060 identical, with `r` at 0.509 at the 10th percentile and 1.013 at the
90th. The repair can only improve a row; the two price corrections can only
lower a hold's value, so the worse half is theirs and the long better tail is
the repair's, but this cell does not separate them.

⚠️  **The wall clock rose 1.77x**, and it is three changes on one host a week
apart, so it is not offered as the repair's cost. It is in the direction the
repair predicts: every repaired candidate is priced at least twice, and the
concentration search refines around a second rung on every body where it
differs.

Invariants on all 568,258 rows: mass ledger exact (largest error 0.0 kg),
`N = F x W` everywhere and `W > trips` never, `saturation_multiplier`
identically 1.0, no row with both unsold and surplus payload, 109,824 rows at
`max_fleet_ships`, and **zero viable missions**.

### What was verified

- the repair OFF reproduces calc 1.26.0 on all three samples, 146 shared
  columns, 4,673 rows;
- `verify.py invariants` with the repair ON: mass ledger exact on all four
  cells, never-worse on every pairing, Stage 2 recompute identical, ceilings
  sound;
- the worked calculation and the verification sheet derive a repaired mission
  (2021 CX5 at `lunar_surface`, repaired once): 91 quantities, 0 DIFFER; 310 of
  310 substitutions, 413 of 413 numbers traced; and the published `mars_surface`
  best case is unchanged, 392 of 392 and 501 of 501;
- `verify_docs.py`: green.

### What did not change

Stages 1 to 3. The pre-filter, the knapsack, every model term and every price.
A candidate that fit its vehicle is priced exactly as before.

## master v1.42.0 / mineral_value v1.12.2

**A metal whose local ore a destination discounts now competes with local
supply as that destination's iron does.** At `mars_surface` titanium and
chromium go from the base 0.70 to iron's 0.40, and at `lunar_surface` chromium
goes from 0.70 to iron's and titanium's 0.45. Nothing else moves.

🚨  **THE ORE DISCOUNTS WERE BEING UNDONE THROUGH THE YIELDS.** Stage 4
values a phase at the better of its own price and what it is worth taken
apart ([calc v1.24.0](#master-v1380--catalog-v170--mineral_value-v1110--calc-v1240)),
so an ore is only as cheap as its metal. The `mars_surface` block discounts
ilmenite and chromite to 0.02 because the basalt is "Fe-Ti-Cr oxide-bearing",
and left the metals at 0.70, so the discount bought nothing:

| phase at `mars_surface` | own gross price | valued at, 1.12.1 |
|---|---|---|
| ilmenite | $3,696/kg | **$68,087/kg**, through its titanium |
| chromite | $3,696/kg | **$78,642/kg**, through its chromium |
| perovskite | $3,696/kg | $45,541/kg |

The lunar block had already made the argument for titanium in v1.11.0 ("its
titanium competes with local supply the way the regolith's iron does") and
discounted chromite to 0.25 without discounting chromium. This release applies
that argument everywhere it reaches, and runs downward, which is the only
direction the table moves. Ni, Co and Cu stay undiscounted at both surfaces:
no concentrated ore of any of them is known on the Moon or Mars.

✅  **Asserted, not commented.** `_UTILITY_FAMILIES` gains "the metals with a
local ore, as iron" (iron, titanium, chromium). Removing the Mars titanium
override makes the import fail naming `mars_surface` and that family. Every
destination now prices the three alike: 0.70 at `leo`, `cislunar` and
`mars_orbit`, 0.15 at `geo`, 0.45 on the Moon and 0.40 on Mars.

### What it moves

Replayed from the same recorded quotes, no network: **three prices in seven
tables**, chromium at `lunar_surface` ($29,595 to $18,936/kg) and titanium and
chromium at `mars_surface` ($129,055 and $129,118 to $73,612 and $73,674/kg).
The other five tables differ only in the stamp and the date.

Stage 4, on each surface cell's archived top 300 bodies plus a 3,000-row
stride, 1.12.1 table against 1.12.2. ✅  The `mars_surface` 1.12.1 run
reproduces the archived v1.40.0 cell in **every column** on all 1,840 rows,
which also measures silver's 1.12.1 ULP as inert there.

| | `mars_surface` | `lunar_surface` |
|---|---|---|
| rows paired | 1,840 | 1,392 |
| moved | 1,075: 1,073 worse, 2 better | 864: 675 worse, 189 better |
| classes moving most | S 865, X 168, V 19 | S 779, X 53, V 19 |
| median `1 - r` | -0.0075% | +0.00% |
| largest move | 1.23x worse | **12.3x worse and 14.6x better** (see below) |
| winner | **2015 DS, 1.0914x, the same float** | 2005 QP87, 2.9353x, unchanged to 1e-7 |

✅  **Neither headline moves.** The best case in the model is still 2015 DS at
`mars_surface`, bit-identical, and the top five at both surfaces keep their
order. The change is to the S-type and V-type population, whose holds carry
chromite, ilmenite and perovskite.

#### What the large Moon moves found: the payload knapsack ignores the refinery

⚠️  **CORRECTED IN [master v1.43.0](#master-v1430--calc-v1270): THE
KNAPSACK IS NOT THE CAUSE.** Tracing the refused candidate through the
sizing loop found it refused by the settle-up's launch recheck, its stack
0.09 to 0.16% over the vehicle, and not by anything the knapsack loaded.
The flown refinery made that cliff frequent, because it makes the plant
sensitive to the payload; turning it off hid the cliff rather than the
defect. The section below is kept as the record of what this release
measured and concluded, which is the reason to read it alongside the
correction rather than instead of it.

🚨  **27 OF 1,392 LUNAR ROWS MOVED BY MORE THAN 1.5x, BOTH WAYS, FROM A
PRICE THAT ONLY FELL.** Chromium is a trace part of an S-type hold, so this
is not the price. Probed on body 552702, by recording every candidate
`evaluate_combo` priced:

| | 1.12.1 table | 1.12.2 table |
|---|---|---|
| refinery flown (the default) | **291x**: the iodine / SLS candidate does not close, only water-ion missions of 936 kg at the fleet cap remain | 20.0x: iodine / SLS closes, 12,044 kg |
| refinery off | 14.2x, xenon, 25,690 kg | 14.4x, xenon, 25,690 kg |

At 1.12.1 chromite was the **second most valuable phase** in that body's hold
($18,679/kg through its chromium), so the knapsack, which fills the hold
greedily by gross $/kg, loaded it; the energy to refine it into chromium
sized a larger array, and the stack stopped fitting the vehicle.
At 1.12.2 chromite falls to fourth and the mission closes. **A price moved a
FEASIBILITY boundary**, and the search has no way to load less of a phase that
is valuable but expensive to carry.

⚠️  **This is a calc 1.25.0 defect, not a price, and it is NOT fixed here.**
The greedy fill was provably optimal while every phase cost the same to fly;
the flown refinery gave each phase its own energy, and so its own mass. The
size of it, refinery on against off on the same samples at 1.12.2:

| | cislunar | `lunar_surface` |
|---|---|---|
| rows over 1.5x worse with the refinery flown | 209 of 1,441 | 377 of 1,392 |
| of which the payload also halves | **141** | **188** |
| worst body | 42.7x worse | 226x worse |
| bodies that stop being evaluable | 66 (4.4%) | 36 |
| top 300 bodies over 1.5x worse | **0** | **0** |

So the headline cells stand and the population tail does not: a share of C-
and S-type bodies are being scored on a hold no operator would fly. Some of
the "worse" is the refinery's real cost, which is why this release does not
attribute a figure to the defect; separating the two needs a knapsack that can
see the energy, which is a Stage 4 model change. Recorded in CLAUDE.md as
open.

### What was verified

- `verify.py check --tag 1.40.0 --skip prune parallel`: **all four cislunar cells MATCH** the pre-1.12.1 baseline,
  147 of 147 columns, the same four hashes; check 6 recomputes all 59 rows
  identical. `ALL CHECKS PASSED`.
- `verify_docs.py`: green.
- the live cislunar Stage 2 table replaced by its 1.12.2 replay, identical to
  the 1.12.1 table in every value column.

### What did not change

Stages 1, 3 and 4, and every price at `leo`, `geo`, `cislunar`, `mars_orbit`
and `earth_surface`. No config field moved.

## master v1.41.0 / mineral_value v1.12.1

**Every Stage 2 price was held to the rule that forms it, at every
destination, and two were wrong.** An audit of the seven 1.12.0 tables (the
ones the v1.40.0 cells read, frozen under `campaign/stage2/mineral_value-1.12.0/`)
recomputed each row from the module's own `in_space_price_usd_per_kg` and
checked the utility table against the families its comments state. What held:

- **the pricing rule reproduces all 354 in-space rows bit-exact**, price and
  route both, and `earth_surface` carries the terrestrial price on every
  priced row;
- **all 33 phases Stage 1 can put in a hold have a Stage 2 row**, across both
  `comp_phases` and `comp_phases_detailed`, and every element a `yields_json`
  names is a row;
- **no phase is worth $0 at any destination** both as it is and taken apart;
- every row has a market ceiling, and every commodity a market class (an
  import-time assertion since 1.7.1);
- the terrestrial prices are plausible for the quote date: gold $134,240/kg
  ($4,175.30/oz), platinum $55,087, palladium $38,983, silver $1,970,
  copper $14.66, with the reference-only rows at USGS MCS order of magnitude.

The twenty "unpriced" rows at `earth_surface` (nickel-iron, troilite, the
detailed alloys and sulfides, the PGM ores) are by design: they have no
market as a mineral, carry `NaN`, and Stage 4 values them by their yields.

### What was wrong

| | where | was | is |
|---|---|---|---|
| **schreibersite's utility** | `lunar_surface` | 0.70, the base | **0.45**, as every Fe-Ni phase there |
| **a floored row's gross price** | `leo` phosphorus | 248.67 $/kg | **244.40**, terrestrial + 0.10 x launch cost avoided |

🚨  **SCHREIBERSITE "SITS WITH THE ALLOY" AND WAS THE ONE ALLOY PHASE LEFT
OUT AT THE MOON.** The base table says so and `geo` (0.15) and `mars_surface`
(0.40) both price it as nickel-iron; the `lunar_surface` block discounted
nickel-iron, awaruite and the four detailed alloys to 0.45 for competition
with regolith iron, and never named schreibersite, so it fell through to 0.70.
At $29,608/kg it was **the dearest phase in a lunar hold**, which made it the
phase the purity bound and the concentration ceiling read on every body that
carries it. Now $18,949. A new import-time assertion, `_UTILITY_FAMILIES`,
holds each family to one level at every destination; it fails on the 1.12.0
table, naming `lunar_surface` and the alloy.

⚠️  **THE FLOOR WAS IN THE GROSS PRICE, NOT THE NET.** A commodity whose net
in-space value is negative still routes "used in space" when shipping it down
is worse, and its price is floored at 0.0. `price_before_processing_usd_per_kg`
was then written as that floor plus the processing cost, which is the
processing cost: 248.67 for phosphorus at `leo`, where the gross is 244.40. A
flown refinery (calc 1.25.0) values the hold at the gross column, so it was
over-reading by the refinery cost it was meant to replace. Floored rows now
take the gross itself; **every unfloored row is written exactly as before**
(net + processing), so no other price moves by even a ULP. Phosphorus at `leo`
is the only floored row in the seven tables.

### What it moves

The tables were rebuilt by **replaying the 1.12.0 cislunar table's five
recorded quotes**, no network, and diffed against the 1.12.0 tables by row
name:

| table | cells that differ, beside the stamp and date |
|---|---|
| `cislunar` | **0** |
| `lunar_surface` | schreibersite's utility, price, gross and basis |
| `leo` | phosphorus's gross |
| `geo`, `earth_surface`, `mars_surface`, `mars_orbit` | silver's quote, by one ULP |

⚠️  **The silver ULP is the 1.12.0 replay's, not this release's.** The
destination tables were replayed from quotes read with pandas' default float
parser, which returned silver as `1969.55468079172` where the live table
recorded `1969.5546807917196`; the replay here reads `round_trip`, so silver
is the recorded quote again. It is worth $0 at every in-space destination
(the downleg exceeds it), so it is one ULP of one trace metal at
`earth_surface` and nothing anywhere else.

Measured in Stage 4 on a sample of each affected destination: the archived
v1.40.0 cell's **top 300 bodies plus a 3,000-row stride**, run with the
1.12.0 and the 1.12.1 table, `--preset full`. ✅  **The 1.12.0 runs reproduce
the archived rows in every model column** (the two Stage 1 columns that differ,
`diameter_km` and `estimated_mass_kg`, are within 2.7e-16, the sample having
been written through the default float parser), which is what makes the
comparison a measurement rather than a second model.

| | `lunar_surface` | `leo` |
|---|---|---|
| rows paired | 1,392 | 1,770 |
| moved | **101** (76 X, 11 M, 14 other X-complex): 96 worse, 5 better | **0** |
| median `1 - r` | +0.00% | +0.00% |
| winner, 1.12.0 | 2018 DT (M), 2.9068x | 2005 QP87 (X), 17.0106x |
| **winner, 1.12.1** | **2005 QP87 (X), 2.9353x** | 2005 QP87 (X), 17.0106x, the same float |

✅  **`leo` is inert by proof, not only on the sample.** Every phase Stage 1
writes was valued through Stage 4's `_phase_value` on both tables, gross
prices on, at PGM enrichment 1, 1.5, 2 and 3: 128 values, none moved: no phase's
value at `leo` comes through phosphorus's gross. The same comparison at `lunar_surface` moves exactly one phase,
schreibersite, which is the control that says it can.

🚨  **THE `lunar_surface` WINNER CHANGES, AND 2018 DT FALLS TO 2.9996x.** It
was the best case at the Moon on a phase overpriced by half again. The new
leader is 2005 QP87 (X), Falcon Heavy (expendable) on iodine, N = 3,
concentrated 3.11x, then 2018 LQ2 (Xn) 2.9627x, 762379 (X) 2.9725x and 2013
EC20 (X) 2.9736x. ⚠️  **This is a sample, and it covers the winner by a
bound rather than by a run**: a body outside the archived top 300 sat at
4.0193x or worse and would need to improve by 27% to lead, against a largest
improvement of 5.03% on the sample. The full `lunar_surface` cell has not
been re-run at this release.

⚠️  **Some bodies got BETTER from a price that only fell**, by up to 5.03%,
and one got 2.02x worse. Both are
[splitting a phase splits every bound that reads ONE phase](LESSONS.md#splitting-a-phase-splits-every-bound-that-reads-one-phase)
again: schreibersite was the best-priced phase, so it set the purity bound and
the concentration ceiling, and moving it moved the non-exhaustive
concentration search onto different rungs. Nothing about either is a defect in
the search; it is the search no longer chasing a mispriced phase.

### What was verified

- `verify.py check --tag 1.40.0 --skip prune parallel` against a baseline
  taken on the clean tree before the edit: **all four cislunar cells MATCH**, 147 of 147 columns, hashes
  `ff38bf18b652582c` / `4a9cca9addcd2e6e` / `a713a13dea472794` /
  `c60cdeeedc6f52c3`; mass ledger exact, never-worse on every pairing, check 6
  recomputing all 59 cislunar rows identical with 34 of 34 payload phases
  resolving to a market, and check 7's ceilings sound. `ALL CHECKS PASSED`.
- `verify_docs.py`: green.
- the live cislunar Stage 2 table was replaced by its 1.12.1 replay, which
  differs from it in nothing but the stamp and the date; the 1.12.0 table it
  replaced is byte-identical to the committed
  `campaign/stage2/mineral_value-1.12.0/mineral_value_catalog.cislunar.csv`.

### What did not change

Stages 1, 3 and 4. No config field moved. Every cell measured at master
v1.40.0 stands as a measurement of the 1.12.0 tables; `mars_surface`,
`mars_orbit`, `geo`, `cislunar` and `earth_surface` would price identically
on these tables apart from silver's ULP at `earth_surface`.

## master v1.40.0 / catalog v1.8.1 / mineral_value v1.12.0 / calc v1.26.0

**The metal and the sulfide are the minerals they are, not two family
names.** `comp_phases` sold every class's metal as one "nickel-iron", an iron
meteorite's alloy at ~9 wt% Ni, and every sulfide as "troilite". Neither is
one mineral, and the difference is worth money wherever nickel is: an
LL-leaning chondrite's metal is Ni-rich because its iron oxidised into the
silicate and its nickel stayed, and a CI chondrite's nickel is in pentlandite,
not in metal at all. Three repositories moved together, as for v1.38.0.

### What moved upstream

- **AsteroidCatalog 0.10.0, data contract 1.8.0** adds `comp_phases_detailed`,
  a refinement of `comp_phases` (which is unchanged): per class, nickel-iron
  divided into **kamacite**, **taenite**, **tetrataenite** and **cohenite**, and
  troilite into **pyrrhotite** and **pentlandite** (the C complex, P, D, Z, CK,
  CV) or troilite with **niningerite**, **oldhamite** and **daubreelite** (E,
  Xe), each share adding back to the entry it divides; and new residual
  accessories, **merrillite** and **chlorapatite** in the S complex and Q,
  **perovskite** and **hibonite** in K and L. Sources in its `mineralogy.py`.
- **0.10.1, data contract 1.8.1, published as `data-2026-09-29c`**, the pin.
  1.8.0 had given every class whose metal has no source pure kamacite (~6.5
  wt% Ni) where "nickel-iron" meant ~9%, which read those classes 6-12%
  poorer at `earth_surface` on this repo's valuation functions for a choice
  nothing supports. **No source means no change**: they take kamacite and
  taenite in an octahedrite's proportions, which is that alloy, and a test
  there now holds them to it. `data-2026-09-29b` (1.8.0) stays published and
  was never pinned here.
- Against `data-2026-09-29`, no `comp_*` column moved on any shared body; 134
  new bodies and 82 orbit refits from JPL. ⚠️  74,414 diameters and 124,109
  masses differ from `data-2026-09-29` **in the last bit** (median 2.2e-16;
  only the 9 H-revised bodies by more than 1e-12), between two builds of
  identical software on GitHub's runners. `-29c` against `-29b`, built three
  hours apart, differs in `comp_phases_detailed` alone. Likely the runner CPU;
  it is why this repo compares catalogs by value, never by hash.

### What changes here

- **Stage 1** repins `catalog_release` to `data-2026-09-29c`, contract 1.8.1.
- **Stage 2 (mineral_value 1.12.0)**: thirteen mineral rows. The three alloys
  are **derived** from the nickel-iron row: the lever rule between kamacite
  (6.5 wt% Ni) and taenite (30%) gives the taenite share of the IIIAB bulk,
  0.106, and every other element partitions between them by a taenite/kamacite
  ratio (Pd, Pt, Au and Cu into taenite, Co into kamacite, the rest even) with
  each half's content fixed so that the octahedrite mix gives back the bulk row
  exactly, asserted at import. So an S-type's metal carries ~48 ppm of PGMs and
  gold per kg against the iron meteorite's 37, the conservative end of the
  50-220 ppm LL-chondrite metal holds (Kargel 1994). The other ten are
  stoichiometric. Oldhamite and the phosphates are shielding rock as they are,
  as carbonates are, and their S and P are priced as S and P: at sulfur's or
  phosphorus's utility they were worth less than the residual rock they are
  carved from, caught on the first priced table. A new import-time assertion
  holds every per-destination utility override to run downward.
- **The table was not re-fetched.** It was rebuilt by REPLAYING the five live
  quotes the 1.11.0 table recorded, with the network untouched: **0 cells
  differ over the 46 shared rows**, so every existing price is this morning's,
  exactly, and the A/B below is on identical inputs. The 1.11.0 table is frozen
  as `campaign/stage2/mineral_value-1.11.0/`.
- **Stage 4 (calc 1.26.0)**: `model_detailed_phases` (default **True**) reads
  `comp_phases_detailed`; `load_all_catalogs` keeps one of the two columns and
  every reader asks `_row_phases_text`. New output column `detailed_phases`.
  ⚠️  The catalog is **2.2 GB** now, the new column ~430 MB of it, and both
  phase columns are read before one is dropped. Measured on the read alone:
  the frame is 0.47 GB larger (4.82 against 4.35 GB, as one Python string per
  row until calc makes it a category), and peak RSS moves **6.23 to 6.25 GB**,
  so a run's memory is not what this costs.
- 🚨  **The three Fe-Ni alloys are ONE product.** The first build loaded them
  as three phases, and the beneficiated cells moved **up to 43% in both
  directions** with gross value falling to 0.47x on one body. Traced to
  `saturation_ratio`, which bounds the concentration search by the fraction of
  the single best-PRICED phase: tetrataenite is fractionally the richest alloy,
  so an S-type's best phase fell from 6% of the body to 0.4%, the search range
  widened fourteen-fold, and the non-exhaustive grid landed elsewhere. It was
  also wrong physically: kamacite and taenite are intergrown in one metal grain,
  and a knapsack that loads pure taenite ahead of kamacite is selling a grade no
  process makes. `_INSEPARABLE` sells them as `nickel-iron` at their
  fraction-weighted value and energy; cohenite and schreibersite stay separate
  crystals.
- **The worked calculation** trims the installed body to the column the ROW's
  run read (`body_for_run`, by `detailed_phases`), merges the alloys the way
  calc does in the same summation order, and shows the metal alloy by alloy.
  `verification_sheet.py` crashed on any beneficiated body with a concentration
  rung where no mission closes (`won` is None), which predates this release and
  surfaced on 2018 GT11; such a rung now prints as that.

### What it is worth, on a sample

`verify.py`'s four cislunar cells, HEAD (v1.39.0) against this build with the
switch off and on, on identical inputs (`data-2026-09-29c`, the replayed
table). **Switch off is v1.39.0 to the bit on all four:**

| cell | off vs v1.39.0 | median body, on vs off | best row |
|---|---|---|---|
| raw, N = 1 (400 rows) | `34934864f1217742` **MATCH** | +0.000%, every body within 0.08% | 2022 NX1, 8.9723x, unchanged |
| raw, searched | `d9d5715144635212` **MATCH** | +0.000% | 2022 NX1, 6.5619x, unchanged |
| beneficiated, N = 1 (150 rows) | `40a61404417d1850` **MATCH** | +0.000% | 2018 GT11, 19.1888x, unchanged |
| default | `420d7585aa6f689f` **MATCH** | +0.000%, every body within 0.06% | 2018 GT11, 10.9498x, unchanged |

✅  **At cislunar it is close to inert, and that is the answer rather than a
disappointment.** In space structural metal sells by the kilogram at the
launch cost it avoids, so every alloy is worth the same $4,814.57; and a
phosphate replaces residual rock at a rock price. The ledger that the minerals
move is a terrestrial one.

**At `earth_surface`** (the same build and quotes, an `earth_surface` table
replayed into scratch, 400 raw and 150 beneficiated rows), **the median body
improves 25.4% raw and 33.0% beneficiated**, 194 of 197 and 81 of 82 bodies
better: the C complex by 38-56% (the nickel in pentlandite), the S complex by
25-30% (Ni-rich chondrite metal, and the phosphates), K 37% (taenite-rich CV
metal), V 2-4% worse (Ni-poor eucrite metal). The beneficiated winner stays
2018 GT11 and goes 40,893x to 28,892x on a different vehicle; delivering to
Earth stays hopeless, but the ranking now sees the minerals. Per class, on the
valuation functions: S and Q +34%, the C complex +24-61%, K +58%, E and Xe
-10% (low-Ni kamacite, and sulfides whose Ca and Mg are light metals and not
priced), V -2.4%, every class with no source within 0.4%, L +3.2% (its
perovskite's titanium).

These are samples; [THE SAMPLING RULE](LESSONS.md#the-sampling-rule) applies.

### What was verified

| harness | result |
|---|---|
| AsteroidCatalog `pytest` | 619 passed; a planted wrong split and a planted unsourced kamacite each turn it red |
| AsteroidCatalog tools, `data-2026-09-29c` | audit clean, five reference bodies `measured`, no albedo table stale, density evidence no failures |
| `verify_stage1.py` | 7 checks, 0 wrong, at `data-2026-09-29c` / 1.8.1 |
| the Stage 2 replay | 46 of 46 shared rows identical in all 23 columns |
| the A/B above | four MATCH hashes with the switch off, reproduced twice |
| `worked_calculation.py --audit`, detailed raw and default rows | 90 quantities, 0 DIFFER on both; 120 of 120 non-zero columns and 36 of 36 rates on the default page |
| `verification_sheet.py --check`, the default row | 304 of 304 substitutions reproduce, 131 of 131 inputs cited; `--self-test` catches its planted perturbation |
| `verification_sheet.py --check`, the raw row | 212 of 217; the 5 WRONG are the orbital and feed lines v1.38.0 records as predating the phases |
| `verify.py check` | prune ON vs OFF 147/147 identical on all four cells; serial vs 8 workers identical; mass ledger 0 kg; never-worse 0 exceptions on all three pairings; Stage 2 tables identical, 34/34 phases resolve to a market; ceilings 0. Check 1 was run against a baseline of this same build, only to reach checks 2-7, and the harness says NOT VERIFIED rather than passing it; its four hashes are the A/B's switch-on hashes exactly |
| `verify_docs.py` | every check |

### What did not change

- transportation `1.17.0`: no Stage 3 table moved.
- `comp_phases`, every existing Stage 2 row and price, and the evaluable set
  of every cell.
- **Every measured cell before this release reads `comp_phases`.** Set
  `model_detailed_phases` False to reproduce one; it is v1.39.0 exactly.

### The full-catalog default cell at this release (2026-09-30)

The release above is argued from 400/150-row stride cells. This is the
configure-nothing cell over every row of the catalog: `cislunar`,
beneficiated, programme search on, 12 workers,
`run_pipeline.py --preset full --stages 4 --destination cislunar`, launched
detached and **12,061.7 s** in Stage 4. Stages 1-3 were not run; the inputs are
the ones on disk since 2026-09-29: catalog `data-2026-09-29c` (1,568,882 rows,
1,568,878 with a positive mass), the mineral_value `1.12.0` table replayed from
the 2026-09-29 quotes, and the spacecost `v0.5.0` tables of 2026-09-28. The
log carries no `MISMATCH` and no stale stamp.

**It is the current answer to a configure-nothing run**, and the first
full-catalog cell since the mineral phases, the flown refinery and the
detailed phases became defaults. Against the last full default cell, which was
also never written down until now (see
[the default cell on these inputs](#the-default-cell-on-these-inputs-measured-2026-09-24)):

| | calc `1.23.0`, spacecost `v0.4.0` (2026-09-24) | **calc `1.26.0`, spacecost `v0.5.0` (this run)** |
|---|---|---|
| cost / revenue | 5.1275x | **4.8379x** |
| winner | 2021 CX5 (D) | **2018 DT (M)** |
| vehicle / propellant | New Glenn / iodine | New Glenn / **krypton** (Hall) |
| payload | 62,283 kg | 103,701 kg |
| concentration ratio | 3.519 | 2.113 |
| programme | N = 18, 6 ships x 3 campaigns | **N = 3, 1 ship x 3 campaigns** |
| evaluable rows | 641,120 | **604,422** |
| population median objective | 20.5995 | 20.9073 |
| Stage 4 wall clock | 16,861.7 s | 12,061.7 s |

The winner's objective is `4.837894610823662`: $2.375 B of cost against
$491.0 M of value, a refinery of 346 kg in 7,316 kg of hardware, solar power,
no ISRU, no aerocapture. The next four are 2021 CX5 (D, 4.9899x, iodine),
2010 CE55 (X, 5.0547x, krypton), 2015 DS (X, 5.0585x, iodine) and 2005 QP87
(X, 5.0936x, iodine), all New Glenn but the last, which flies Falcon Heavy with
reusable side cores. **Still zero viable missions**: the best case in the model
is a factor of 4.8 from breakeven.

#### The winner improved and the population got worse

Paired on `designation`, 603,366 bodies are evaluable in both cells:

| | |
|---|---|
| median `1 - r` (this run over the 2026-09-24 cell) | **-19.3%**, i.e. worse |
| better / worse / identical | 128,689 / 474,677 / 0 |
| `r` at the 10th / 90th percentile | 0.750 / 2.570 |
| changed propellant / vehicle | 198,487 / 240,905 |
| left the evaluable set / joined it | 37,754 / 1,056 |

By class, the median ratio is worse for the S complex (S 1.192, Sq 1.216,
Q 1.259), C (1.212) and V (1.310), and better for X (0.931), L (0.904),
Ls (0.903), A (0.912), K (0.933), D (0.985) and B (0.985).

🚨  **SO THE HEADLINE MOVED ONE WAY AND THE MIDDLE MOVED THE OTHER.** The best
case improved 5.6% while the median body got 19.3% worse, which is
[the winner moving more than the population](campaign/FINDINGS.md#the-winner-moved-far-more-than-the-population-did)
with the sign of the two disagreeing as well as the size. Quote the median
before claiming the model got better.

#### What moved it: the catalog, not the model

Six things changed between the two cells, so they were taken apart one at a
time on a 3,000-row stride sample of the default cell (1,230 evaluable bodies),
each step changing exactly one input or one switch and pairing on
`designation`. The calc steps use this build with its switches; every switch
off is v1.23.0's model to the bit, as each release proved. The input steps run
with all three switches off, against the 2026-09-24 archive, and use the
Stage 2 and Stage 3 tables backed up to
`asteroid_pipeline/_inputs_backup_2026-09-28_pre-v0.5.0/`:

| step | median `1 - r` | better / worse / same | worst-hit and best-helped classes (median `r`) |
|---|---|---|---|
| catalog `data-2026-09-23` to `-29c` | **-32.93%** | 169 / 947 / 112 | **V 1.634, S 1.383**, C 1.080; X 0.669 |
| Stage 3, spacecost `v0.4.0` to `v0.5.0` | +0.00% | 8 / 5 / 1,217 | none |
| Stage 2, `1.10.0` (2026-09-23 quotes) to `1.12.0` (2026-09-29) | +0.012% | 1,074 / 0 / 156 | none; `r` within 0.999854-1.0 |
| calc 1.24.0, mineral phases | **+11.02%** | 1,090 / 8 / 132 | V 0.830, S 0.883, L 0.917, C 0.926 |
| calc 1.25.0, flown refinery | +1.28% | 748 / 405 / 0 | C 1.247 worse, V 0.945 better; evaluable 1,230 to 1,153 |
| calc 1.26.0, detailed phases | +0.00% | 170 / 90 / 893 | none |
| **all six, this sample** | **-19.63%** | 219 / 932 / 0 | S 1.196, V 1.318, C 1.255; X 0.723 |

✅  **The sample lands on the full catalog's -19.3%**, the narrow kind of
projection (a model ratio over identical rows) that this project has seen
hold before. It is not a wall clock and is not offered as one.

🚨  **THE POPULATION GOT WORSE BECAUSE THE CATALOG STOPPED OVERSTATING
METAL.** Catalog 1.5.0 corrected five taxonomy rows the literature contradicts,
and [master v1.37.0](#master-v1370--transportation-v1170--catalog-v160) adopted
it without measuring it on a cell ("the catalog and the fairing volumes both
move every number, so they were not measured together"; only the fairings
were). The two archives carry the body columns, so what moved can be read off
them: across the 603,366 paired bodies the median S-type's metal fraction went
**0.15 to 0.06** (444,373 rows changed it), V **0.05 to 0.01**, hydrated C
carbon **0.25 to 0.04** (157,898 rows), and X-types gained metal (0.30 to 0.33)
and PGM enrichment (1.5 to 2.0) through catalog 1.6.0's P/M/E mapping, at a
lower density. **This is the first measurement of that correction**, and it is
worth a third of the median body at cislunar.

✅  **The model changes ran the other way and were worth +12.5% together**,
which is roughly the sum of v1.38.0's and v1.39.0's own samples. The mineral
phases claw back much of what the catalog took from S and V bodies: the troilite
and chromite they now sell are worth more than the iron the old metal fraction
had them carrying. The refinery is the term that shrinks the evaluable set.

⚠️  **The headline moved the other way for a DIFFERENT reason, and it was
checked rather than assumed.** The first draft of this note credited 2018 DT's
win to the catalog correction helping the X complex. Its rows say otherwise:
its composition is identical in both catalogs (M, metal 0.50, PGM enrichment
2.0, 3.9 g/cm3), and what moved is its hold's worth, **$3,657.54 to $4,734.63
a kilogram (+29%)** once sold as minerals. It was **sixth at 5.5668x** in the
2026-09-24 cell and is first now; 2021 CX5 is second, at 4.9899x against its
own 5.1275x. **So the model lifted the top while the catalog lowered the
middle**, and a reader who sees only the headline would conclude the opposite
of what happened to the population.

⚠️  **One harness bug was hit and caught on the way**, and it is
`verify.py`'s own trap #13 in a new field: `run_cell` resets only the fields on
its list, so a `mineral_catalog_file` set for one run leaked into the next and
reported the Stage 2 step as bit-identical on all 1,230 rows. The tell was a
300-row cell, run to print which file it loaded, that disagreed on 108 of 124
rows. The Stage 2 figure above is the re-run with every path set explicitly.

#### What moved in the population

| | 2026-09-24 | **this run** |
|---|---|---|
| bodies declining to concentrate (`concentration_ratio <= 1`) | 54,064 (8.43%) | **5,864 (0.97%)** |
| make their own propellant (ISRU) | 36,016 | **103,490** |
| propellant, top four (% of rows) | xenon 57.35, iodine 20.89, water ion 15.57, hydrolox 5.62 | xenon 61.87, **hydrolox 17.12**, iodine 12.12, water ion 8.48 |
| vehicle, top three | Falcon Heavy (expendable) 57.58, SLS Block 1 24.48, New Glenn 16.09 | Falcon Heavy (expendable) 42.95, New Glenn 29.96, SLS Block 1 26.32 |
| RTG plant | 9.44% | 8.05% |
| fleet median / N median | 4 / 20 | **12 / 48** |
| at `max_fleet_ships` | 91,662 (14.30%) | **151,092 (25.00%)** |
| rows bound by a ceiling | 3.72% | 7.89% |
| rig life, median trips | 5 | 4 |
| `W < trips` | 8,475 (1.32%) | **2** |

⚠️  **The fleet cap binds on a quarter of the population now**, and the run
says so itself. Those rows' programme size is where the ladder stopped, not an
optimum, and an unbound one may still improve with a larger
`max_fleet_ships`; the winner is not among them (one ship).

⚠️  **The fall in bodies declining to concentrate is consistent with
[calc v1.25.0](#master-v1390--calc-v1250)'s sample finding** that the flown
refinery costs raw ore more than concentrate, since a body that declines flies
raw. The decomposition above is of the median objective and does not attribute
this share.

#### Invariants, on all 604,422 rows

- **mass ledger**, `hardware_total_kg == 2000 + power_system_kg + ep_system_kg
  + refinery_kg`: max `|error|` **1.8e-11 kg**, i.e. float summation order
- **programme structure**: `N = F x W` on every row, and `W > trips` never
- **`saturation_multiplier` identically 1.0**, inert under `capacity_cap`
- `unsold_payload_kg` and `surplus_payload_kg` exclusive: **0 rows carry both**
  at the milligram floor, 0 unsold and 1,682 with a surplus
- clearing min **0.961169**, median 1.000000

⚠️  **The never-worse pairings are not reported**, because the v1.40.0 square
has only this corner, and joining across releases compares two models rather
than two settings.

#### The wall clock, and a slice of one run that predicted it badly

[The 2026-09-24 note](#the-wider-grid-costs-runtime-and-the-priors-do-not-know-it-yet)
recorded that the first cell on the 1,008-combination grid ran its second 1%
of rows in 9.5 minutes, against 1.7 minutes per 1% on the old grid, and that
"a factor of about five is not rounding". **Measured whole, the two cells on
the wide grid averaged 2.8 and 2.0 minutes per 1%**, against the 1.7 of the
`data-2026-09-23` cell on the old grid. The slice was 3.4x the run it came
from. That is [THE SAMPLING RULE](LESSONS.md#the-sampling-rule) for a slice of
rows in catalog ORDER rather than a stride sample, and it failed the same way.

⚠️  **The three wall clocks are three sessions, three releases and two grids**,
and are not offered as ratios.

✅  **`MEASURED_CELL_SECONDS` deliberately does not move.** It is four
cislunar cells at one release and only one exists at v1.40.0; one row would
make it a mixed-release object and `verify_docs.py` check 9 would go red. The
banners therefore still derive from calc `1.22.0`'s cells.

#### The archive, and the worked calculation

Archived as
`campaign/cells/cislunar__benef__search-on__calc-1.26.0__spacecost-0.5.0.csv.gz`
(the release-suffixed name, invisible to `population.py` and `analyse.py`), and
left as the live `profitability_catalog.csv`. The driver, log and wall clock
are in `asteroid_pipeline/_run4_calc-1.26.0_2026-09-30/`. Build the worked
calculation from it with `--catalog` pointed at the archive.

### The six other destinations at this release (2026-10-01/03)

The cislunar cell above was one corner of one destination. These are the
other six default cells (beneficiated, programme search on) over every row of
the same inputs, so the seven together are the first full-catalog
measurement of every destination since the 2026-09 campaign, and the first
on the spacecost `v0.4.0` delivered-price model at all. Each ran as
`run_pipeline.py --preset full --stages 4 --destination <d>` through
`run_pipeline`'s own resolve, preset and `preflight()`, 12 workers, detached
and in turn, from `asteroid_pipeline/_run5_destinations_calc-1.26.0_2026-10-01/`.
Stages 1-3 were not run. Two fields were redirected and only two: each cell's
output went to its own directory, so the live cislunar catalog was never
overwritten, and each read its own Stage 2 table.

**Those Stage 2 tables were REPLAYED, not fetched.** The live table records
the five yfinance quotes it was priced from (2026-09-29), and feeding them back
in as the live frame priced the six other destinations with the network
untouched, which is [the replay this release introduced](LESSONS.md#a-stage-2-table-can-be-rebuilt-without-being-re-fetched).
Rebuilding cislunar the same way reproduces every price on all 59 rows; the
one input that differs is silver's recorded quote, by one ULP
(`1969.55468079172` against `1969.5546807917196`), which the replay's own
check could not see because it read both tables with pandas' default float
parser. **All seven tables are committed as
`campaign/stage2/mineral_value-1.12.0/`** (cislunar's is the live table the
cislunar cell read, not the replay), so every one of these cells can be
re-derived.

| destination | cost / revenue | winner | vehicle / propellant | N = F x W | evaluable | median | Stage 4 |
|---|---|---|---|---|---|---|---|
| **`mars_surface`** | **1.0914x** | 2015 DS (X) | Falcon Heavy (expendable) / iodine, aerocaptured | 2 = 1 x 2 | 813,471 | **2.0246** | 24,644 s |
| `lunar_surface` | 2.9068x | 2018 DT (M) | Falcon Heavy (expendable) / iodine | 3 = 1 x 3 | 567,904 | 8.7376 | 7,585 s |
| `mars_orbit` | 4.5908x | 350751 (B) | New Glenn / iodine | 12 = 4 x 3 | 872,321 | 13.9410 | 35,509 s |
| `cislunar` (above) | 4.8379x | 2018 DT (M) | New Glenn / krypton | 3 = 1 x 3 | 604,422 | 20.9073 | 12,062 s |
| `geo` | 6.8572x | 2016 GS2 (D) | New Glenn / iodine | 9 = 3 x 3 | 625,730 | 92.9549 | 26,612 s |
| `leo` | 17.0106x | 2005 QP87 (X) | Falcon Heavy (expendable) / iodine | 45 = 15 x 3 | 774,210 | 60.4780 | 20,842 s |
| `earth_surface` | 6,154.06x† | 2018 DT (M) | Falcon Heavy (expendable) / iodine | 192 = 64 x 3 | 867,142 | 24,301.21 | 37,594 s |

† At `max_fleet_ships` on **every** row of the cell (867,142 of 867,142), so
a value at the ladder's top rung and not an optimum, exactly as in every
earlier `earth_surface` searched cell.

The `mars_surface` winner's objective is `1.091366616755096`: $4.230 B of
cost against $3.875 B of value, two missions of 49,101 kg concentrated 4.46x,
solar power with a 164 kg refinery, no ISRU. The next four are within 2%:
2013 PH10 (X) 1.1012x, 261938 (X) 1.1060x, 2005 QP87 (X) 1.1065x and 2009 CV
(X) 1.1125x. **Still zero viable missions**, at every destination: the best
case in the model is now 9% from breakeven rather than a factor of 4.8.

#### The destination ranking turned over, and the delivered price says why

| destination | 2026-09 campaign (calc 1.21.2) | **this release** | nickel used there, $/kg, 1.9.0 table to 1.12.0 |
|---|---|---|---|
| `mars_surface` | 12.6892x, 5th | **1.0914x, 1st** | 31,360 to 129,154 (**4.12x**) |
| `lunar_surface` | 11.5920x, 4th | **2.9068x, 2nd** | 14,633 to 29,631 (2.02x) |
| `mars_orbit` | 7.3681x, 2nd | 4.5908x, 3rd | 9,233 to 5,881 (0.64x) |
| `cislunar` | 6.6622x, 1st | 4.8379x, 4th | 7,353 to 4,601 (0.63x) |
| `geo` | 9.6949x, 3rd | 6.8572x, 5th | 1,665 to 993 (0.60x) |
| `leo` | 13.6875x, 6th | **17.0106x, 6th, and worse** | 2,763 to 1,476 (**0.53x**) |
| `earth_surface` | 7,074.20x | 6,154.06x | 16 to 16 |

🚨  **THE TWO SURFACES WENT FROM 4TH AND 5TH TO 1ST AND 2ND, AND THE PRICE
MOVED THEM.** A kilogram used in space is worth its terrestrial price plus
`in_space_utility` times the launch cost it avoids, and spacecost `v0.4.0`
changed that cost in opposite directions: the LEO anchor fell 43%, which
cheapened every orbit, and the surfaces started paying to BUILD the lander and
aeroshell a chain expends, which made them two- and fourfold dearer (see
[master v1.35.0](#master-v1350--mineral_value-v1100--transportation-v1160)).
Sorted by how far that price moved, the six in-space destinations come out
in exactly the order of the new ranking, and `leo`, which took the deepest
cut, is the one destination whose default cell got WORSE between the two
campaigns.

⚠️  **This is a price, not a defect, and CLAUDE.md already says not to "fix"
it.** The surface prices are marginal-transport lower bounds for cargo
launched from Earth; asteroid cargo delivered to Mars pays none of that chain,
which is the premise the destination exists to test. What this run adds is
that the premise now carries the ranking. ⚠️  **And the Mars market is still
the shallowest in the model**: 5 t/yr of each structural metal, which is why
the winner is a programme of two missions and one ship.

⚠️  **The 2026-09 column is not a paired comparison and none is offered.**
Between the two campaigns the catalog moved (2026-08-11 to `data-2026-09-29c`,
including 1.5.0's composition correction), launch prices moved twice, four
defaults moved at calc 1.22.0 and four model terms arrived at 1.23.0-1.26.0.
The cislunar decomposition above attributes a single cell's move across part
of that span; nobody has decomposed the others, and **a ratio between these
two columns is a statement about all of those at once**.

#### What every cell shares

- **Iodine flies all six of these winners**; only cislunar's flies krypton.
  Six of the seven are a programme of three campaigns per ship, the
  exception being `mars_surface`'s two.
- **2018 DT (M) wins three destinations** (`cislunar`, `lunar_surface`,
  `earth_surface`) 2005 QP87 (X) wins `leo` and places in the top five at five of the
  other six.
- `mars_surface` is the only winner that aerocaptures; none makes its own
  propellant.

#### Invariants, on every row of every cell

| | `lunar_surface` | `geo` | `earth_surface` | `leo` | `mars_surface` | `mars_orbit` |
|---|---|---|---|---|---|---|
| mass ledger, largest error, kg | 1.5e-11 | 2.2e-11 | 2.2e-11 | 2.2e-11 | 2.2e-11 | 2.2e-11 |
| `N = F x W`, and `W > trips` | every row, never | every row, never | every row, never | every row, never | every row, never | every row, never |
| `saturation_multiplier` | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| rows with both unsold and surplus | 0 | 0 | 0 | 0 | 0 | 0 |
| rows with a surplus | 441 | 3,854 | 0 | 18 | 5,285 | 10,022 |
| clearing min | 0.9559 | 0.8221 | 1.0000 | 0.9987 | 0.8583 | 0.8836 |
| at `max_fleet_ships` | 114,743 | 35,482 | **867,142** | 270,440 | 153,445 | 199,523 |
| fleet / N median | 6 / 24 | 4 / 16 | 64 / 256 | 47 / 188 | 3 / 9 | 8 / 24 |
| declining to concentrate | 27,944 | 1,812 | 2,076 | 1,715 | 159 | 1,363 |
| viable | 0 | 0 | 0 | 0 | 0 | 0 |

⚠️  **The fleet cap binds on 35% of `leo` and 24% of `mars_surface`'s rows**,
and on all of `earth_surface`'s; those rows' programme size is where the ladder
stopped. None of the six winners is among them except `earth_surface`'s.

#### Propellant and vehicle, % of evaluable rows

| destination | propellant, top four | vehicle, top three |
|---|---|---|
| `lunar_surface` | xenon 50.99, iodine 17.95, water ion 16.16, hydrolox 9.52 | Falcon Heavy (expendable) 57.31, SLS Block 1 34.16, New Glenn 6.42 |
| `geo` | xenon 73.97, iodine 12.90, hydrolox 8.38, water ion 3.11 | Falcon Heavy (expendable) 70.61, SLS Block 1 15.40, New Glenn 12.91 |
| `earth_surface` | xenon 55.71, iodine 31.08, methalox 7.83, krypton 4.00 | New Glenn 36.19, Falcon Heavy (expendable) 14.57, SLS Block 1 12.46 |
| `leo` | xenon 63.57, iodine 18.75, methalox 14.10, water ion 1.70 | Falcon Heavy (expendable) 37.52, New Glenn 35.54, SLS Block 1 24.08 |
| `mars_surface` | xenon 55.72, iodine 22.76, methalox 18.66, krypton 1.64 | Falcon Heavy (expendable) 42.60, New Glenn 28.52, SLS Block 1 26.16 |
| `mars_orbit` | xenon 48.56, iodine 28.36, methalox 22.49, water ion 0.49 | Falcon Heavy (expendable) 45.82, SLS Block 1 29.18, New Glenn 24.92 |

#### Wall clock

**152,787 s (42.4 h) for the six**, against the 2026-09 campaign's 35-hour sum
for the same six default cells. `lunar_surface` is again the cheapest
destination to run; `earth_surface` rather than `mars_orbit` is now the
dearest. ⚠️  `geo` was killed once
at 12% when the session that launched it restarted, and re-run from the start
under a scheduled task; its figure is the complete second run. These are
single runs on one host, and are not offered as ratios against the 2026-09
cells or folded into `MEASURED_DEST_SECONDS`, which holds one release.

#### The archives, and the worked calculation

Archived as `campaign/cells/<destination>__benef__search-on__calc-1.26.0__spacecost-0.5.0.csv.gz`,
the release-suffixed name that `population.py` and `analyse.py` cannot see.
The best case is now the `mars_surface` archive, so the worked calculation and
the verification sheet are built from it with `--catalog`. ⚠️  **Building them
found that nothing under `campaign/stage2/` held a 1.12.0 `mars_surface`
table**: `mineral_catalog_for` fell back to the 2026-09-09 campaign table
(1.9.0), and `gross_minerals` died with a bare `KeyError` on the column that
table predates. Freezing the replayed tables closes it, and a table without
the gross price is now a refusal that says what to freeze.

🚨  **And the verification sheet found a line both documents had always
printed wrong.** The saturation ratio was written as `1 / (f_best * eps_rec)`,
and the model clamps it at `max_concentration_ratio` (50). 2015 DS's
best-priced phase is schreibersite at under half a percent of the body, so it
would saturate at 233 and the clamp binds: the first best case on record where
it does. The sheet's `--check` printed `1 / (0.00476734131065 * 0.9)` beside
50 as WRONG; the worked calculation printed the same line and passed, because
the column its comparison reads is the clamped one. Both now write
`max(1, min(1 / (f_best * eps_rec), r_cap))` with the cap as a cited input.

| | worked calculation | verification sheet |
|---|---|---|
| derived against the row | 90 quantities, 88 bit-exact, 2 within 1e-12, 0 DIFFER | the same |
| completeness | 127 of 127 non-zero columns, 36 of 36 rates | 168 of 168 inputs cited, 501 of 501 numbers traced |
| arithmetic | | 392 of 392 substitutions reproduce, `--self-test` fails as it should |

The cislunar winner, where the clamp does not bind, still derives 90 of 90
bit-exact through both renderers after the change.

## master v1.39.0 / calc v1.25.0

**The refinery is flown instead of being taken out of the price.** Stage 2
prices a commodity sold in space as "terrestrial + utility x launch cost
avoided - the cost of refining it on site", and that last term is a dollar
estimate of a plant nobody launches: energy at the capital rate of an array
that runs for **fifteen years**, and a plant amortised over the same life.
With `model_refinery` on (the default), every phase is valued before that
deduction and the mission carries the refinery.

### What changes here

- **Energy**: Stage 2's `refining_kwh_per_kg` (written at mineral_value
  1.11.0 for this release) for each phase in the hold, by the route it is
  sold by: as it is, the mineral's own process energy; taken apart, its
  breakdown energy plus each element's, and only for elements used in space,
  because anything shipped home is refined on Earth.  It joins the processing
  draw over the stay, so it is paid in array mass through the rocket equation
  and in array cost, in the sizing loop and the settle-up alike.
- **Plant**: the hold over Module 3's "In-space processing plant throughput"
  (kg per year per kg of plant) over the stay.  It rides with the rig: its
  mass is in `hardware_total_kg` and its cost in the rig's, so it is shared,
  salvaged and compounded on the programme calendar exactly as the rig is.
- **Prices**: `load_all_catalogs` swaps the price column for
  `price_before_processing_usd_per_kg` and keeps the net one for the one
  decision that still reads it, which way a mineral is sold.  So the refinery
  changes who pays, not the choice.  At `earth_surface` Stage 2 writes no
  refining columns and nothing changes.
- **New output columns** `refinery_kg` and `refinery_power_w`; the ledger is
  `hardware_total_kg = rig + power_system_kg + ep_system_kg + refinery_kg`,
  and `verify.py` check 4 holds it.  `model_refinery` joins `RESET_FIELDS`.
- **The worked calculation** derives the refinery from the row
  (`refinery_kg > 0` says it flew), shows each phase's energy and how it was
  formed, and the verification sheet writes every line of it as arithmetic.
  A phase page also shows the four coarse fractions now, which the column
  audit found missing on the first S-type it met.

### What it is worth, on a sample

`verify.py`'s four cislunar cells, the refinery on against off, on identical
inputs. With it off every cell is **bit-identical to v1.24.0**:

| cell | off vs v1.24.0 | evaluable | median body, on vs off | best row, off to on |
|---|---|---|---|---|
| raw, N = 1 | `5bc4ad215a945cce` **MATCH** | 166 to 158 | **18.3% worse** (38 better, 118 worse) | 2022 NX1, 8.9791x to 8.9723x |
| raw, searched | `5504a4cbf6520067` **MATCH** | 166 to 158 | **24.6% worse** | 2022 NX1, 6.6904x to 6.5619x |
| beneficiated, N = 1 | `f83bdc0459347b52` **MATCH** | 58 to 56 | **2.8% better** (39, 17) | 2022 RX1, 21.8083x to 20.6165x |
| default | `88e43eafa8d1eeda` **MATCH** | 58 to 56 | **1.9% better** (44, 12) | 2021 TD 13.2109x to **2022 RX1 12.6380x** |

🚨  **THE SIGN DEPENDS ON THE STAY, AND THAT IS THE FINDING.** Stage 2's
deduction assumed a refinery running for fifteen years.  One flown on the
mission runs only for the stay, which on a raw mission is often the 0.25-year
floor, and a quarter-year is one sixtieth of fifteen: the energy costs about
**60x more per kWh** and the plant about **60x more per kg processed** than
the deduction said, before the rig's sharing across a programme.  A
concentrating mission digs for years and already flies a plant, so its
refinery's energy is spread thin and comes in UNDER the flat deduction.
Raw ore gets worse, concentrate gets better, and the default cell is a
concentrating one.

⚠️  **Distance does the rest.** Median r on the raw cell by semi-major axis:
1.03 inside 1.5 AU, 1.08 to 2.2 AU, **1.42 from 2.2 to 2.8 AU**: solar power
falls as 1/r2, so a refinery at a far body pays for a heavier array.  The
eight bodies the raw cells lose are mostly C-types at 2.5 to 2.8 AU with
sub-tonne holds, whose array no longer fits.

⚠️  **Two rows are GAINED, and not because refining helps them.** 2020 M4
(an orbit at 14,513 AU) reads 4.6x better, and one S- and one K-type join
the evaluable set.  Traced: with the refinery off, the Falcon Heavy candidate
fails the settle-up's launch-mass recheck, because the fixed point carries its
last pass rather than re-solving at its settled hardware; the refinery adds a
term to the stopping test, the loop stops on a different pass, and the stack
fits.  That is [a fixed point that carries its last pass](LESSONS.md#a-fixed-point-that-carries-its-last-pass-makes-the-stopping-test-an-answer),
pre-existing, and not a refinery effect.

⚠️  **A lever left unmodelled, deliberately**: the refinery is sized to put
the hold through during the STAY, as beneficiation is.  Refining on the cruise
home would spread it over years and change the raw result most; it needs the
array free of the electric stage, and it is recorded here rather than guessed.

✅  **And no body declines to concentrate any more**, on the 158 raw/benef
pairs of `verify.py` check 5, where 13 did at v1.24.0.  The refinery is cheap
on concentrate and dear on raw ore, so concentrating now wins everywhere it is
priced, by at least 15% (`max 0.852676`).

These are samples; [THE SAMPLING RULE](LESSONS.md#the-sampling-rule) applies.

### What was verified

| harness | result |
|---|---|
| the A/B above | four MATCH hashes with the refinery off |
| `worked_calculation.py --audit`, refinery-flown raw and default winners | 90 quantities, 0 DIFFER on both; 119 of 119 columns and 36 of 36 rates on the default page |
| `verification_sheet.py --check`, the default winner | 281 of 281 substitutions reproduce |
| the archived v0.4.0 default cell | reproduces exactly as recorded, refinery columns reported skipped |
| `verify.py check` (prune ON vs OFF, serial vs parallel, invariants) | prune ON vs OFF 146/146 identical on all four cells; serial vs 8 workers identical; mass ledger 0 kg with `refinery_kg`; never-worse 0 exceptions on all three pairings; Stage 2 tables identical; ceilings 0. Check 1 was run against a baseline of this same build, only to reach checks 2-7, and the harness says so rather than passing it |
| `verify_docs.py` | every check |

### What did not change

- catalog `1.7.0`, mineral_value `1.11.0`, transportation `1.17.0`: no stage
  re-ran, and Stage 2 already wrote the columns this reads.
- The route each mineral is sold by.

## master v1.38.0 / catalog v1.7.0 / mineral_value v1.11.0 / calc v1.24.0

**A body is mined and sold as the MINERALS it is made of, not as four coarse
fractions.** Until now a mission could load "metal", "silicate", "carbon" and
"ice" and nothing else: an S-type's olivine, pyroxenes and plagioclase were one
row of rock, the troilite and chromite in it were not there at all, and an
outer-belt body's ice was all water. Stage 2 already priced eighteen minerals
Stage 4 never read. Three repositories moved together.

### What moved upstream

- **AsteroidCatalog 0.9.0, data contract 1.7.0**, published as
  `data-2026-09-29`: a new column `comp_phases`, a JSON object of mass
  fractions by mineral, from the new `asteroid_catalog/mineralogy.py`. Within
  each coarse group the table holds SHARES, so the phases add back to the
  coarse fraction exactly; the accessory phases (troilite, magnetite,
  chromite, ilmenite, spinel, carbonates) are carved out of the residual and
  never exceed it; the outer primitive classes split their ice into water, CO2
  and ammonia (67P's ROSINA bulk); the metal classes carry schreibersite. X and
  Xc are derived as the P/M/E mixture. Sources per meteorite analogue are in
  that module, and the unsourced splits say so. **No existing column moved**:
  against `data-2026-09-27`, zero `comp_*` values differ on the 1,568,641
  bodies the two share, and the rest is JPL (107 new bodies, 102 orbit refits,
  19 H revisions).

### What changes here

- **Stage 1** repins `catalog_release` to `data-2026-09-29` and the contract
  to 1.7.0, and exposes the release's `PHASE_GROUP` beside
  `TAXONOMY_COMPOSITION`. The installer's staging directory is now unique per
  install: a fixed `.catalog_download` left by the 2026-09-28 install could not
  be deleted on the Drive mount (`WinError 5`, swallowed by
  `rmtree(ignore_errors=True)`), and `makedirs` then died, so one interrupted
  install blocked every later one.
- **Stage 2 (mineral_value 1.11.0)**: eleven element rows (sulfur, phosphorus,
  chromium, titanium, gallium, germanium, rhenium, tungsten, molybdenum, carbon
  dioxide, ammonia), four minerals (schreibersite, chromite, ilmenite,
  carbonates), troilite yields its sulfur, the alloy carries Cu/Ge/Ga/Mo/W/Re,
  and phyllosilicates lose a water yield that would have counted a hydrated
  class's water twice. Every new row has a utility, a demand class, a market
  and a process energy, and the per-destination overrides run downward as the
  rule requires. Two columns are written ahead of the release that reads them,
  so Stage 2 is re-fetched once: `refining_kwh_per_kg` and
  `price_before_processing_usd_per_kg`.
- **Stage 4 (calc 1.24.0)**: `model_mineral_phases` (default **True**) walks
  `comp_phases` instead of `FRACTION_TO_MINERAL`. A phase is worth the better
  of its own row (the mineral used as it is) and its yield blend (the mineral
  taken apart). ISRU, the per-body context and the cargo-water bake read the
  WATER phase, not all the ice. `phase_price_check` refuses a run whose catalog
  names a phase Stage 2 does not price. New output column `mineral_phases`.
- **`verify.py`**: check 6's "every payload phase resolves to a market" reads
  the catalog's phase vocabulary as well as the four fractions (21 of 21), and
  `model_mineral_phases` joins `RESET_FIELDS`.
- **`campaign/worked_calculation.py`** derives a phase-valued row, and both
  renderers show each mineral's two prices and, where taking it apart wins, its
  elements. `run_phases` reads the row's `mineral_phases` column rather than
  the live config, and Stage 2's 1.10.0 table is frozen as
  `campaign/stage2/mineral_value-1.10.0/` before the re-run that replaced it.

### What it is worth, on a sample

`verify.py`'s four cislunar cells, built three ways on identical inputs
(`data-2026-09-29`, the 2026-09-29 Stage 2 table): HEAD's `master.py`, this
build with `model_mineral_phases=False`, and this build with it on.

| cell | HEAD vs switch off | evaluable | median objective, on vs off | best row, off to on |
|---|---|---|---|---|
| raw, N = 1 (400 rows) | `ca269a1f6046ff67` **MATCH**, 143/143 | 166 = 166 | **5.35% better** (164 better, 2 worse) | 2022 NX1, 9.1000x to **8.9791x** |
| raw, searched | `cbcc43a631f4cf48` **MATCH** | 166 = 166 | **7.87% better** (165, 1) | 2022 NX1, 6.9929x to **6.6904x** |
| beneficiated, N = 1 (150 rows) | `156b7eab8b4b6522` **MATCH** | 58 = 58 | **17.23% better** (52, 1) | 2022 RX1, 24.2785x to **21.8083x** |
| default, benef + searched | `c0b2e27b66d1d666` **MATCH** | 58 = 58 | **11.29% better** (53, 1) | 2021 TD, 16.3739x to **13.2109x** |

✅  **The switch off IS the old model**, to the bit, on all four cells, and
the evaluable sets do not move with it on: which bodies close is a mass
question, and the phases change only what the load is worth.

✅  **The default cell's winner is the feature working.** 2021 TD's hold goes
from nickel-iron + silicates + carbon to **nickel-iron + troilite + chromite +
carbon**: troilite taken apart for iron and sulfur, chromite for chromium. The
delivered value of a kilogram rises 23%, $3,104 to $3,827. Across the cell
troilite is in 45 of 58 holds and chromite in 44.

⚠️  **It runs both ways, by class, and the losers are the right ones.** On the
raw cells C- and S-complex bodies gain 7-9%, X-complex under 1%, and the
D-types LOSE 7.9%: their carbon is part soluble organics, and their ice is part
CO2 and ammonia, each worth less than the water it used to be counted as. The
single X-complex row that loses 1.9% beneficiated is 2021 PH27, an X with no
albedo, whose row is the P/M/E mixture and so inherits P's cometary ice: the
water it can load falls 9,862 to 8,797 kg. Chased on the row before it was
written down.

⚠️  **At `earth_surface` the ranking inside a body turns over.** Terrestrial
rock is worth cents, so chromite (Cr) becomes the best phase of S, V and A
types, and the sulfur, CO2 and trace metals lift C, D and P bodies 25-60% from
a very low base. Measured on the valuation functions directly, not on a cell.

These are samples, and [THE SAMPLING RULE](LESSONS.md#the-sampling-rule)
applies to them. No full-catalog cell has been run at 1.24.0.

### On disk

Stage 1 installed `data-2026-09-29`, checksummed. Stage 2 re-ran at cislunar
after the 1.10.0 table was backed up to
`asteroid_pipeline/_inputs_backup_2026-09-29_pre-v1.38.0/` and frozen as
`campaign/stage2/mineral_value-1.10.0/`. The live prices are the 2026-09-29
quotes. Stage 3 did not move.

### What was verified

| harness | result |
|---|---|
| AsteroidCatalog `pytest` | 403 passed; `test_mineralogy.py` plants a wrong share to prove the sum check fails |
| AsteroidCatalog tools, `data-2026-09-29` | audit clean, five reference bodies `measured`, no albedo table stale, density evidence no failures |
| `verify_stage1.py` | 7 checks, 0 wrong |
| `verify.py invariants`, new inputs, phases on | mass ledger 0 kg on four cells, never-worse 0 exceptions, Stage 2 tables identical, 21/21 phases resolve to a market, ceilings 0 |
| the A/B above | four MATCH hashes with the switch off |
| `worked_calculation.py --audit`, a phase-valued raw row | 88 quantities, 0 DIFFER; 109 of 109 non-zero columns and 34 of 34 rates on the page |
| `verification_sheet.py --check`, the same row | every price line checks; five WRONG lines on orbital and feed arithmetic that fail identically on the old model, so they predate this release (raw rows had never been checked) |
| `verify_docs.py` | every check |

### What did not change

- transportation `1.17.0`: no Stage 3 table moved.
- Every existing `comp_*` column, and the evaluable set of every cell.
- **Every measured cell in the 28-cell campaign is now a pre-phase
  measurement.** Set `model_mineral_phases` False, with the other five flags
  that section already names, to reproduce anything in it.

## master v1.37.0 / transportation v1.17.0 / catalog v1.6.0

**Both external pins move to their current releases: spacecost `v0.4.0` to
`v0.5.0` (data contract 1.16.0 to 1.17.0), and the catalog `data-2026-09-25`
to `data-2026-09-27` (data contract 1.4.0 to 1.6.0, crossing 1.5.0).**
spacecost `v0.5.0` was merged upstream and never tagged; it was tagged here,
and its GitHub releases, which stopped at 0.2.0, were filled in through 0.5.0.

### What moved upstream

- **spacecost `v0.5.0`**: every `fairing_volume_m3` is derived from a cited
  drawing (`guide`), a maker's stated volume (`published`), a filled cylinder
  (`estimate`), or left blank with a reason (`none`), under a new
  `fairing_basis` column. That is the volume cap Stage 4 enforces. The grid is
  still 48 operational vehicles; 17 of them (34 of 76 rows) have no volume and
  fly at calc's `DEFAULT_FAIRING_VOLUME_M3`, against 26 (37) on `v0.4.0`. SLS
  Block 1 goes from that default to 216 m3, Falcon 9 and Heavy 145 to 157, New
  Glenn 480 to 458.
- **catalog 1.5.0**: five taxonomy rows the literature contradicts are
  corrected. Hydrated C-complex carbon goes 0.20-0.30 to 0.04, S-complex metal
  to 0.06, V metal to 0.01, Xe and Xk swap, Xc's density goes to 3.30.
- **catalog 1.6.0**: an X or Xc body with a measured albedo reads the P, M or
  E row, and one without reads their mixture; P goes to 1.20 g/cm3 and Q to
  2.70. New column `comp_class`. 1,568,641 bodies, 100 columns.

### What changes here

- The spacecost tag in all seven places that type it, and the transportation
  stamp to `1.17.0`, which `verify_stage3.py` check 2 holds to the package.
- `CatalogConfig.catalog_release` and `pipeline_version` together, and the
  new release's provenance census in `verify_stage1.py` check 8. No provenance
  label is new, so neither reader of those columns needed to learn one.
- **The composition interval is deleted rather than corrected.** Catalog 1.5.0
  took the low end of Module 1's fraction sums from 0.73 to 0.54 (`Ch`), and
  "0.73-0.96" was still typed in code comments, docstrings, CLAUDE.md and a
  dashboard caption. They state the property now, that every real class sums
  to less than one, which is what check 2 asserts.
- Comments that counted blank fairings name `v0.5.0`'s count beside
  `v0.4.0`'s.

### What it is worth, on a sample: the fairing column alone

The catalog and the fairing volumes both move every number, so they were not
measured together. For the fairings, the Stage 3 tables on disk (the
2026-09-24 `1.16.0` build, live prices and all) were loaded twice on
`data-2026-09-27`, once as they are and once with ONLY `fairing_volume_m3`
replaced by `v0.5.0`'s. Same bodies, same prices, same catalog; cislunar,
`verify.py`'s cell definitions at larger caps:

| cell | rows | evaluable | rows that move | winner |
|---|---|---|---|---|
| raw, N = 1 | 4,000 | 1,620 to 1,620 | **35** (22 better, 13 worse, 0.82x to 16.2x) | 2020 SO1 on New Glenn at 19.736460 becomes **2020 WB on Falcon Heavy (expendable) at 19.510668** |
| default (beneficiated, searched) | 1,500 | 624 to 624 | **2** (both better, 0.96x and 0.998x) | 227066 on Falcon Heavy (expendable) at **9.986510**, bit-identical |

The moving rows fly SLS Block 1 or Falcon Heavy, the two vehicles whose cap
grew, and beneficiation almost removes the effect because a concentrated load
rarely fills a fairing. ⚠️  **Thirteen raw rows get WORSE under a looser
cap**, which is possible here because the haul is derived from whichever
constraint binds rather than searched; see
[a constraint that rarely binds can still be sizing your answer](LESSONS.md#a-constraint-that-rarely-binds-can-still-be-sizing-your-answer).
That mechanism was not chased row by row. These are samples, and
[THE SAMPLING RULE](LESSONS.md#the-sampling-rule) applies to them.

### On disk

- **The catalog is adopted**: Stage 1 installed `data-2026-09-27`,
  checksummed; `data-2026-09-25` is still published and comes back by
  repinning.
- **The Stage 3 tables were not, at merge.** Adopting `v0.5.0` on disk
  re-fetches live prices over the tables the archived `spacecost-0.4.0` cells
  were priced on, which had no frozen copy, so it was left as a decision. It
  was taken the same day; see
  [the data on disk adopts it](#the-data-on-disk-adopts-it-2026-09-28).

### What was verified

| harness | result |
|---|---|
| `verify_stage1.py`, `data-2026-09-27` installed | 7 checks, 0 wrong; census reproduces |
| `verify_stage3.py` | 6 checks against spacecost `v0.5.0`, sibling checkout at the tag |
| `verify_docs.py` | every check |
| spacecost `pytest` at `v0.5.0` | 235 passed |
| the fairing A/B above | evaluable sets identical on both cells |
| `verify.py invariants`, `data-2026-09-27` inputs | mass ledger 0 kg on all four cells, never-worse 0 exceptions, Stage 2 tables identical, ceilings 0 |

### What did not change

- mineral_value `1.10.0` and calc `1.23.0`: no Stage 2 or Stage 4 computation
  moved. `spacecost.delivery` is unchanged in `v0.5.0`, so Stage 2's prices are
  too.
- A run at this pin is not comparable with one at `data-2026-09-25` or on the
  `1.16.0` fairings without saying so.

### The data on disk adopts it (2026-09-28)

Stage 3 re-run at `1.17.0`, after the `1.16.0` tables were backed up to
`asteroid_pipeline/_inputs_backup_2026-09-28_pre-v0.5.0/` and the three the
worked calculation reads were frozen as `campaign/stage3/spacecost-0.4.0/`.
Against the backup, exactly what the release predicts moved: 53
`fairing_volume_m3` values, every `notes` cell, the new `fairing_basis`
column, and the three live-priced propellants (kerolox -1.38%, methalox
-0.28%, HTP / RP-1 -1.81%, the 2026-09-28 quotes). No other table moved.
Stage 2 was not re-run: `spacecost.delivery` did not change.

`transport_tables_for` now reads the newest frozen set a row's run could have
read. The archived `spacecost-0.4.0` default cell's winner, 2021 CX5 at
5.1275x, derives against the new frozen set with 86 of 88 quantities exact;
the two that DIFFER are `diameter_km` and `estimated_mass_kg`, the body's own
columns, which `data-2026-09-27` sizes differently (disclosed on the page).
`stamp_check()` is clean and `verify_stage3.py` passes. `verify.py invariants`
on the adopted inputs: mass ledger 0 kg on all four cells, never-worse 0
exceptions, Stage 2 tables identical, ceilings 0.

## master v1.36.0 / catalog v1.4.0

**Stage 1 repins to `data-2026-09-25`, AsteroidCatalog's first release at data
contract 1.4.0, and the redundancies three repositories had accumulated around
the Stage 1 and Stage 3 seams are removed from all three at once.**

### What the new catalog is

1,567,469 bodies (851 more), 99 columns (four new, none removed): the
`*_screened_out` columns naming each source value the builder refused. Its
builder now refuses what no body can be -- densities outside the class
limits, one-figure JPL masses, masses beside another catalog's diameter,
albedos at a fit's ceiling, spins past breakup -- and pairs every measured mass
with its own source's diameter. Two provenance VALUES are new:
`diameter_source = "derived_mass"` (16 bodies, sized from a measured mass at the
class density) and `spectral_type_source = "orbit"` (23,310 untyped bodies from
the Trojans outward, typed D). The full list is AsteroidCatalog's CHANGELOG
0.4.0.

### What changes here

- `CatalogConfig.catalog_release` `data-2026-09-23` to `data-2026-09-25`, and
  `pipeline_version` `1.3.0` to `1.4.0`, together, since Stage 1 refuses a
  release at any other contract.
- **The two readers of the provenance labels learn the new ones.** The worked
  calculation and the verification sheet choose which diameter derivation to
  print from `diameter_source`; a `derived_mass` body carries no albedo at all,
  so the H chain would have printed NaN and an equation the body never went
  through. Both now share `diameter_from_h()` and cite the catalog's diameter as
  an input instead. The dashboard's provenance panel counted only `albedo` and
  `unknown` as inferred, so it reported ~95% of taxonomy measured on every full
  catalog when ~11% is (`albedo_assumed`, 1.3 M rows, was being counted as
  measured); it classifies every label now, `orbit` included, and drops an
  alarm that the catalog's release gate raises upstream.
- **`verify_stage1.py` retires checks 6 and 7** and keeps 1 to 5 and 8. Both
  re-tested the BUILD, which AsteroidCatalog gates before publishing, and both
  went red on this release for correct reasons: Vesta, Pallas, Psyche and Eros
  carry their mass source's diameter (525.400, 512.588, 223.143, 17.600 km),
  and 30 bodies past 5.5 AU have a D-type composition whatever their class, so
  composition is no longer a function of `spectral_type`. Check 5 loses its
  copy of the builder's PGM lookup for the same reason. Check 8 learns the two
  labels, gains this release's census, and now PRINTS a domain failure: its
  no-census branch said "domains clean" whatever it had found and returned the
  failure silently.
- A comment in `modules/calc.py` that called composition a function of the
  type alone now says why its memo is keyed on the five values instead.
- **A fairing default the worked calculation could not see, exposed by
  spacecost v0.4.0 rather than by this catalog.** Stage 4 flies a vehicle
  whose row has no `fairing_volume_m3` at 100 m3, a literal typed inline; 37 of
  v0.4.0's 76 rows have none, SLS Block 1 and Proton-M among them. The worked
  calculation read the blank cell, so its volume cap and the verification
  sheet's substitution came out NaN on any such mission while the compared
  columns all agreed, because the cap is not a column. The default is
  `DEFAULT_FAIRING_VOLUME_M3` now, same value, and both documents read it and
  say the figure is assumed.

### What it is worth, on a sample

Stages 2 and 3 were built once for cislunar and shared by both catalogs, so the
only input that differs is the catalog. ⚠️  **Yahoo was unreachable, so every
price is the reference-table fallback**: the comparison is paired and valid,
and no level here is comparable with a committed number. Both catalogs were cut
to the same **3,134** bodies (every 500th designation of `data-2026-09-23`
present in both), byte for byte from their CSVs:

| cell | evaluable | winner | rows that move |
|---|---|---|---|
| raw, N = 1 | 1,284 to 1,283 | 223456 at **13.927085**, bit-identical | 4 of 1,283 |
| default (beneficiated, searched) | 1,301 to 1,301 | 223456 at **6.459634**, bit-identical | 6 of 1,301 |

**The mass of 1,184 of the 3,134 bodies changed and the objective of 0.3-0.5%
did**, which is the campaign's finding about the winner and the population run
the other way: the dig rate, the hold and the rocket equation bound a mission
long before the body does, now that a mission may take the whole body. The rows
that do move are the new rules at work: 2016 UW222, typed D by orbit and
darker, leaves the raw evaluable set and gets 9.3x worse on the default cell;
2026 ES125 (210 AU) and two V-to-S retypings move 2-26%. That is a sample, and
[THE SAMPLING RULE](LESSONS.md#the-sampling-rule) applies to it.

### The redundancies removed

| where | what | why it could go |
|---|---|---|
| this repo | `research/starred-repos/patch_neowise_async.py` | applied at catalog 1.2.0, and shipped by AsteroidCatalog (`neowise_use_async`) since the split |
| this repo | `probe_taxonomy.py` parsing a table out of `modules/catalog.py` | that table left at master v1.34.0; it reads the installed release's `catalog_taxonomy.json` now, and runs again |
| this repo | `pyarrow` in `requirements.txt` and `_MASTER_REQUIRED` | its one reader was the builder's parquet read; `requirements-lock.txt` still pins it |
| this repo | the `merge_sources` rename in `build_master.py` | its collision partner left with the builder |
| this repo | eleven unused re-exports in the Stage 3 adapter | nothing here read the unit constants, five of the loaders, or the rocket-equation and query helpers |
| this repo | the Stage 3 adapter's own `_default_output_dir` | the only one of four copies that differed, under a build note saying all four were identical |
| this repo | the builder's history in CLAUDE.md and README | moved to [Stage 1 when it built the catalog](#stage-1-when-it-built-the-catalog); the pointers that replace it say what still applies |
| this repo | the Stage 1 source endpoints in CITATIONS.md | AsteroidCatalog's CITATIONS.md is their authority; the MP3C address here had been wrong since that package's v0.2.0 |
| AsteroidCatalog 0.5.0 | `build_catalog_table`, `lookup_body`, `tests/test_consumer_contract.py`, `config._fmt_limit` | a contract with a consumer that stopped importing the package at master v1.34.0 |
| spacecost (tests) | nine names in `CONSUMER_SURFACE` | nothing in economicspace reads them; the list gained the four Stage 2 does read and had missed |

Stale text that described Stage 1 as re-fetching from JPL, and the Stage 3
adapter's description of files on disk at 1.15.0, are corrected where they
stood: the dashboard, the `stamp_check` message, `verify.py`, `run.bat`,
`run.sh`, README, SPARK_SETUP.md and CLAUDE.md.

### What was verified

| harness | result |
|---|---|
| `verify_stage1.py`, new release installed | 7 checks, 0 wrong; census reproduces |
| `verify_stage1.py`, old release installed | refuses, naming the pin, as it should |
| check 8 fed a planted label | fails and names it |
| `verify_stage3.py` | 6 checks against spacecost v0.4.0 |
| `verify_docs.py` | every check |
| AsteroidCatalog `pytest` | 160 passed, 1 skipped |
| spacecost `pytest` | 217 passed, 1 skipped |
| `probe_taxonomy.py` end to end | runs again against `data-2026-09-25` |
| `verify.py invariants`, new-catalog inputs | mass ledger 0 kg on all four cells, never-worse 0 exceptions, ceilings 0 |
| worked calculation, default-cell winner | 88 quantities, 0 DIFFER, audit clean; the sheet 224 of 224 substitutions |
| `--sweep --audit` over both sample outputs | 5 architectures derived and audited, 0 DIFFER, 0 refused |
| a measured body relabelled `derived_mass`, flying Proton-M | both documents 0 DIFFER; the sheet 222 of 222, 0 "not arithmetic" (it had one: the NaN fairing) |

### What did not change

- mineral_value `1.10.0`, transportation `1.16.0`, calc `1.23.0`: no Stage 2, 3
  or 4 computation moved. The catalog under them did, so a run at this pin is
  not comparable with one at `data-2026-09-23` without saying so.
- spacecost stays at `v0.4.0`; its change is to tests alone.
- The catalog on a host that has not re-run Stage 1: `verify_stage1.py` check 3
  says so until it has.

## master v1.35.0 / mineral_value v1.10.0 / transportation v1.16.0

**spacecost v0.3.2 -> v0.4.0, and the data contract 1.15.0 -> 1.16.0. The
first repin since the Stage 3 split that moves VALUES, and it moves them in
Stage 2 and Stage 3 at once.** Nothing measured in this repository has been
re-run under it, so no table in this file, README or CLAUDE.md is a v0.4.0
measurement unless it says so. The package's own record is
[spacecost's CHANGELOG](https://github.com/loggger101/spacecost/blob/main/CHANGELOG.md).

### What moved

- **Stage 3, the launch table: 36 rows to 76**, every row re-verified, with
  errors fixed in existing ones. The three that reach this model hardest:
  SLS Block 1B (Cargo) is `concept` (it never flew), Falcon Heavy (reusable
  side cores) carries 30 t to LEO rather than an unsourced 57 t, and a ranged
  price or payload is now the geometric centre of its band. Twenty columns are
  appended; none that Stage 4 reads moved position.
- **Stage 4's search grid: 17 operational vehicles to 48.** Stage 4 flies
  every `operational` row, so each asteroid is now priced against 1,008
  vehicle x propellant combinations rather than 357, and most of the new
  vehicles are Chinese and Russian ones spacecost marks `restricted`. No
  `availability` filter exists in Stage 4; restricted vehicles were already
  eligible (Long March 5 always was), there are simply more of them now.
- **Stage 2, the delivered-price model.** The LEO anchor is Falcon Heavy
  (expendable) at $2,414/kg, chosen by a rule spacecost asserts at import,
  where it was Falcon 9 (reusable) at $4,253. And every stage a chain expends
  is charged for being BUILT as well as launched:

| destination | 0.3.x | 0.4.0 | of which stage hardware |
|---|---:|---:|---:|
| `leo` | 4,253 | 2,414 | 0 |
| `geo` | 12,526 | 8,046 | 937 |
| `cislunar` | 10,810 | 6,878 | 742 |
| `mars_orbit` | 13,496 | 8,706 | 1,046 |
| `lunar_surface` | 21,210 | 42,635 | 30,596 |
| `mars_surface` | 45,105 | 184,811 | 159,209 |

  The downleg did not move. mineral_value moves to `1.10.0` because every
  in-space price it writes moved; its output notes now name the anchor vehicle
  off `spacecost.LEO_LAUNCH_VEHICLE` rather than typing "Falcon 9 reusable",
  and give the kg-in-LEO ratio off `delivery_mass_ratio` plus the hardware
  share, since the price is no longer the ratio times the LEO $/kg.

### What it is worth, on a sample

The same 300-row stride sample of the cislunar catalog, run on the default
configuration (beneficiated, programme search on) against the transportation
`1.15.0` CSVs with the frozen 2026-09-09 Stage 2 prices, and against the
tables Stages 2 and 3 build on `v0.4.0`, both in a scratch directory:

| | 0.3.x tables | 0.4.0 tables |
|---|---|---|
| evaluable rows | 121 | 118 |
| median objective | 13.939 | 19.422 |
| best row | 5.7085, 2026 MT, Vulcan Centaur VC6 | 9.0965, 2026 MT, **Angara A5** |
| commonest vehicle | Falcon Heavy (reusable side cores) | Falcon Heavy (expendable) |
| paired new / old, median | | **1.580x** (0.737 to 4.041) |

⚠️  **A sample, so read [THE SAMPLING RULE](LESSONS.md#the-sampling-rule)
before quoting it for the full catalog**, and the runtime of the two runs is
deliberately not quoted: a wider grid costs more per row, and a 300-row cell is
the construction this project has four times failed to budget from. The best
row flying a vehicle a Western buyer cannot book is the finding in that table
worth a decision; it is not a defect in the tables.

### What was changed here to follow it

- The pin, in all seven places.
- `campaign/worked_calculation.py` walks the chain with the stage-hardware
  term and **chooses the pricing model off the Stage 2 table's own stamp**,
  holding the choice to every `used in space` price in that table. Without it
  every archived cell would have been refused the moment the pin moved. See
  [A pricing MODEL can change under an archived row](LESSONS.md#a-pricing-model-can-change-under-an-archived-row-not-only-a-price).
  `worked_calculation_doc.py` and `verification_sheet.py` show the per-leg
  build cost; the sheet's `m_LEO` substitution also stops dropping the Mars
  entry leg, which printed `1 / 1.0` where the value divided by 0.30.
- `verify_docs.py` check 17 reads the kg-in-LEO ratio off
  `delivery_mass_ratio` and pins the hardware share README now prints; check
  3 pins README's two grid sentences where it used to pin three
  `modules/calc.py` comments that spelled "seventeen".
- README's destination table, commodity price table and launch-table section;
  two of the four claims under the price table reversed (water is now worth
  more at Mars than at the Moon, and olivine at the Moon is compared against
  cislunar rather than LEO).

### What was verified

- All seven destinations, both models: the derivation's chain walk equals
  `delivered_cost_usd_per_kg` exactly, and the 0.3.x model reproduces every
  published 0.3.x price.
- An archived `mars_surface` cell (legacy prices, an entry leg) and a fresh
  `v0.4.0` cislunar row both derive with **0 differing**; the `v0.4.0` page's
  audit shows every non-zero column and all 34 rates. Forcing the wrong model
  on the archived cell is refused.
- The verification sheet's parts 0-2 on both: every substitution evaluates to
  its printed value, and its self-test fails when perturbed.
- Stages 2, 3 and 4 run end to end on `v0.4.0` into a scratch directory; the
  live `asteroid_pipeline/` was not written.

### What did not change

- **No Stage 4 code**, and calc stays `1.23.0`: three comments stopped spelling
  a vehicle count. catalog `1.3.0`.
- **The CSVs on disk**, at the time of this release: `asteroid_pipeline/`
  still held the transportation `1.15.0` tables and a Stage 2 catalog stamped
  `1.9.0`. They were adopted on 2026-09-24; see
  [the data on disk adopts it](#the-data-on-disk-adopts-it-2026-09-24).
- **The campaign.** `campaign/stage2/` stays frozen at 0.3.x prices on
  purpose, and no cell under `campaign/cells/` compares with a `v0.4.0` run.

### The data on disk adopts it (2026-09-24)

No module stamp moves here: this is the release above arriving on disk, plus
what that exposed. The live `asteroid_pipeline/` now holds the
`data-2026-09-23` catalog (installed 2026-09-23), Stage 2 at mineral_value
`1.10.0` and Stage 3 at transportation `1.16.0`, and a Stage 4 run no longer
reports a stale stamp.

**The order it was done in, because each step replaces something.** The Stage
2 and 3 tables then on disk (0.3.x, refetched 2026-09-23) were copied to
`asteroid_pipeline/_inputs_backup_2026-09-23_pre-v0.4.0/` with their sha256s,
together with the full-catalog Stage 4 output they had produced. Then
`run_pipeline.py --stages 23 --destination cislunar --yes`: live quotes of
2026-09-23 for the five metals and three fuels, 76 vehicles, 84,132 summary
rows, a few seconds.

| harness | result on the new inputs |
|---|---|
| `tree_check.py` | clean |
| `verify_stage1.py` | 9 checks, `data-2026-09-23` byte for byte, 7 composition columns re-derived over 1,566,618 rows with 0 differing |
| `verify_stage3.py` | 6 checks, spacecost `0.4.0` at `e83124547a21`, contract `1.16.0` |
| `verify_docs.py` | clean |
| `platform_check.py` | every probe matches the reference host |
| `verify.py check` | **ALL CHECKS PASSED**, including prune on/off on the 1,008-combination grid |

The last row is the one that was not a formality. The pre-filter is proved
against the unpruned search on each grid it runs over, and this grid is 48
operational vehicles rather than 17; it keeps **17.6%** of candidates on the
full catalog's 200-row probe and agrees with the full search on all four cells,
143 of 143 columns. A new baseline, `.verify/baseline-1.23.0-v0.4.0`, is the
one to compare the next release against:

| cell | rows | sha16 |
|---|---|---|
| raw | 157 | `6a24f7958a99df1d` |
| raw + search | 157 | `8e40a96d717bbab9` |
| benef | 62 | `5a15b9a52cf1c522` |
| benef + search | 62 | `4ccafdfe888f5d81` |

Never-worse on those cells: beneficiated <= raw on 157 pairs with 8 declining,
median +53.1%; search <= N = 1 on 157 and 161 pairs, medians +37.6% and +36.8%;
zero exceptions anywhere, and no ceiling ever beat the unbounded case.

#### The catalog, measured on its own first

Two full-catalog default cells were run on 2026-09-23 between the catalog
install and this adoption, and never written down. The first isolates the
catalog: the same code, the same frozen 2026-09-09 Stage 2 prices (verified
byte-identical to `campaign/stage2/mineral_value_catalog.cislunar.csv`) and the
same 2026-09-17 Stage 3 tables as
[the calc 1.23.0 default cell](#the-full-catalog-default-cell-at-this-release-2026-09-18),
on `data-2026-09-23` rather than the 2026-08-11 build.

| | 2026-08-11 catalog | **`data-2026-09-23`** |
|---|---|---|
| catalog rows | 1,555,667 | 1,566,618 |
| evaluable | 660,253 | **665,191** |
| winner | 2021 CX5, 3.182208152479452 | **2021 CX5, 3.182208152479452** |
| next four | 678927, 2012 ER14, 2018 DT, 2014 WE121 | the same, at the same objectives |
| median objective | 16.6311 | 16.6102 |
| wall clock, Stage 4 | 12,000 s | 10,249 s |

Paired on `designation`: 660,079 bodies in both, **630,195 with an identical
objective** and 29,884 moved, over a range of 0.020x to 46.0x with a median of
exactly 1. 174 bodies left the evaluable set and 5,112 joined it. Only 175
of the paired bodies changed diameter at all, so most of the movement comes
from other columns (composition, density, orbit), which this comparison does
not break down.
**The catalog release moves the tail and not the headline**, which is the
bit-identical-winner lesson from the calc 1.23.0 cell arriving from Stage 1.

⚠️  The wall clocks are two runs on two days and are not offered as a ratio.

The second cell re-fetched Stages 2 and 3 on 2026-09-23 under the 0.3.x code
before running, so against the first it measures one day of live quotes: every
one of the 665,191 bodies within 1.0000x at four decimals, the winner moving
**2.6e-7** relative (3.18220896721522). Metal and fuel quotes moving by a few
percent are invisible next to the epoch changes this file records.

#### The wider grid costs runtime, and the priors do not know it yet

The full-catalog default cell on these inputs was started on 2026-09-24 at
00:19 and had not finished when this was written; it is recorded in
[the next subsection](#the-default-cell-on-these-inputs-measured-2026-09-24),
and the slice below turned out to overstate its pace 3.4-fold. What it had
measured by then: on the 1,008-combination grid it ran
its **second 1% of rows (15,616 bodies) in 9.5 minutes**, uncontended. The
data-2026-09-23 cell above, on the same catalog and the 357-combination grid,
averaged **102 s per 1%** over its whole 10,249 s.

⚠️  **That is one slice of one run, not a budget**, and
[THE SAMPLING RULE](LESSONS.md#the-sampling-rule) is about exactly this
extrapolation: the per-row cost varies along the catalog's order, and nobody
has measured how. What it does establish is that the wall clocks in
`MEASURED_CELL_SECONDS` and `MEASURED_DEST_SECONDS`, and every banner, help
string and dashboard prior derived from them, describe the 17-vehicle grid and
read LOW now, by something nearer five times than 10%. They stay as they are,
pinned by `verify_docs.py` check 9 to the logs the runs wrote, until a
re-measured campaign replaces them; a wall clock is only ever true of the
release it names.

#### The default cell on these inputs, measured (2026-09-24)

The cell above finished, and so did a raw N = 1 cell after it, and neither was
written down until 2026-10-01. Both ran detached through
`run_pipeline.py --preset full --stages 4 --destination cislunar` on
`data-2026-09-23` (1,566,555 bodies with a positive mass) and the tables this
section adopts; the driver, logs and wall clocks are in
`asteroid_pipeline/_run3_v0.4.0_2026-09-24/`, the archives are
`campaign/cells/cislunar__{benef__search-on,raw__search-off}__calc-1.23.0__spacecost-0.4.0.csv.gz`.

| | default (beneficiated, searched) | raw, N = 1 |
|---|---|---|
| cost / revenue | **5.1275x** | **8.8217x** |
| winner | 2021 CX5 (D) | 2018 DT (M) |
| vehicle / propellant | New Glenn / iodine | Falcon Heavy (expendable) / iodine |
| payload | 62,283 kg | 141,375 kg |
| programme | N = 18, 6 ships x 3 campaigns | N = 1 |
| next | 678927 (5.1541x), 2012 ER14 (5.3397x), 2016 GS2 (5.4645x, Falcon 9 on water ion), 4660 (5.5569x) | 2014 YN (8.8543x), 2015 BM510 (9.2139x) |
| evaluable | 641,120 | 631,698 |
| median objective | 20.5995 | 72.2531 |
| Stage 4 wall clock | 16,861.7 s | 1,239.3 s |

✅  **The default winner is the calc 1.23.0 cell's winner flown again, to the
bit**: payload `62282.753868077045`, concentration ratio `3.518630541998643`,
the same vehicle, propellant and programme. Only the prices moved: gross value
**-37.2%** ($573.05 M to $359.97 M), because the cheaper LEO anchor lowers
what a kilogram that avoids a launch is worth, and cost **+1.2%**. 3.1822x
becomes 5.1275x, a factor of 1.611.

✅  **The population moved by the factor the 300-row sample predicted.**
Paired against [the calc 1.23.0 cell](#the-full-catalog-default-cell-at-this-release-2026-09-18)
on 636,226 bodies, the median `r` is **1.580** (55,068 better, 581,158 worse),
where [master v1.35.0](#master-v1350--mineral_value-v1100--transportation-v1160)'s
300-row stride sample said a median **1.58x** worse. That comparison also
crosses the 2026-08-11 to `data-2026-09-23` catalog change, which
[measured on its own](#the-catalog-measured-on-its-own-first) has a median of
exactly 1, so the factor is the repricing. Evaluable bodies fall 660,253 to
641,120.

⚠️  **This cell was the current answer to a configure-nothing run for six days
without being recorded anywhere**, while README still quoted 3.1822x from two
input epochs earlier. It is superseded by
[the v1.40.0 default cell](#the-full-catalog-default-cell-at-this-release-2026-09-30).

#### What adopting it exposed

- **`worked_calculation.py` would have derived every archived cell against the
  new tables**, silently in the pricing-model sense: the model is chosen off
  the table's stamp, so the table checked out, and the page came out 12
  columns DIFFER, `gross_value_usd` 37% out, on the calc 1.23.0 cell's winner.
  It now uses a live table only when the row's run could have read it
  (`catalog_date` against the table's), and otherwise `campaign/stage2/` and
  the newly committed `campaign/stage3/`: **88 quantities, 0 DIFFER**, as
  before. Stage 1 has no frozen copy and is disclosed instead. See
  [a live table is only evidence about a run that could have read it](LESSONS.md#a-live-table-is-only-evidence-about-a-run-that-could-have-read-it).
- **`campaign/run_cell.py` would have overwritten the live Stage 2 catalog**
  with a 0.3.x one and run a hybrid cell under a campaign cell's name. It
  refuses before the copy now.
- **Stage 2's unit-sanity band warned on every run** that six commodities
  might be a unit-conversion bug. They were the freight floor, priced at
  exactly zero because each is worth less than the downleg home, and the same
  run counted them one line earlier. It warned in every committed Stage 2 log,
  beside an `OK` line claiming the opposite. The band exempts that floor now,
  prints its `OK` only when nothing is out of band, and still flags a planted
  zero on a `used in space` row. Console text only: no CSV byte moves.

## master v1.34.0: Stage 1 installs a published catalog

**Stage 1 stops building the catalog and installs a pinned, published build of
it.** The AsteroidCatalog repository now publishes each build as a GitHub
Release (`data-YYYY-MM-DD`: the gzipped CSV, a Parquet copy, the rejection log,
the composition tables and a manifest of sha256s), gated before publishing:
every source must have contributed above a floor, the stamps must be single and
current, and the catalog must not have shrunk against the previous release.
The release it pinned was `data-2026-09-23`.

**Why.** A build cannot be repeated -- JPL adds bodies daily -- so re-running
Stage 1 replaced the one input every committed number was measured on, with no
way back, and two hosts that each ran Stage 1 were on different catalogs. A
pinned release is the same bytes everywhere. Stage 1 is now idempotent: at an
installed pin it downloads nothing.

### What changes here

- `modules/catalog.py` downloads the manifest, refuses a release that is not
  this pipeline's data contract, downloads and sha256-checks the catalog
  (gzipped and decompressed) and `taxonomy.json` in a staging directory, and
  only then replaces what is on disk, writing `catalog_manifest.json` last.
- **The `asteroid_catalog` package is no longer installed**: gone from
  `requirements.txt`, `_MASTER_REQUIRED` / `_MASTER_PIP_SPEC`, and the module's
  own install block, and with it the config mirror and the two import-time
  drift checks (`STAGE 1 SETTINGS DRIFT`, `STAGE 1 CONTRACT DRIFT`). Nothing in
  this repo can break at import when the package changes any more.
- `TAXONOMY_COMPOSITION` and `PGM_ENRICHMENT_BY_TYPE` are read from the
  installed release's tables, the ones its catalog was built with.
- `run_pipeline.py` loses `--asteroids` and the presets' `asteroids` value (the
  `quick` preset's 20,000-row catalog is gone: Stage 1 always installs the
  whole release, and Stage 4's `--rows` is what makes a run quick). Its banner
  names the catalog release; its overwrite question skips Stage 1 when the pin
  is already installed.
- The dashboard: a "Catalog" group with the one dial, the build dials gone from
  "Run size", "Catalog population" and "Data sources", and Stage 1's time prior
  a flat 1.5 min.
- `verify_stage1.py` is rewritten around the seam; see
  [README](README.md#verifying-stage-1). `verify_docs.py` check 7 now holds the
  release pin to every document that names it, and no longer looks for a
  package pin.
- `build_master.py` no longer renames `lookup_asteroid` for Module 1, which no
  longer defines one.

### What it was tested against

Before publishing, a full local build (1,566,617 bodies) was packaged with the
new gates, all passing, and served from a local mirror: Stage 1 installed it in
40 s cold and 31 s at an installed pin, a tampered asset and a wrong data
contract were both refused with nothing installed, and the Parquet asset
matched the CSV on all 95 columns.

**The published `data-2026-09-23`** was then built by AsteroidCatalog's publish
workflow from its `v0.3.0` merge commit (`692036a`), one body larger than the
local build hours earlier: **1,566,618 bodies**; JPL 1,566,618, SsODNet
1,563,644, MP3C 1,335,046, NEOWISE 143,015; 149,740 measured diameters. Stage 1
installed it from GitHub in 48 s, and `verify_stage1` passed 9 of 9 against it,
check 7 re-deriving all seven composition columns over every row with 0
differing. Its provenance census is pinned in check 8.

### What did not change

- **No Stage 2, 3 or 4 code, and no number measured on the catalog on disk.**
  This release changes where the catalog comes from, not what any stage does
  with it.
- **The catalog on disk, until Stage 1 is next run.** The 2026-08-11 catalog
  (contract 1.1.0) has no manifest, is not a published release, and fails
  `verify_stage1` check 3 by design. Installing `data-2026-09-23` over it
  replaces the input the committed tables were measured on, exactly as a
  rebuild would have: keep a copy first to reproduce any of them.
- catalog `1.3.0`, mineral_value `1.9.0`, transportation `1.15.0`, calc `1.23.0`.

## master v1.33.0 / catalog v1.3.0

**asteroid_catalog v0.1.3 -> v0.2.0, which moves the catalog contract to
1.3.0.** The package's
[`CHANGELOG.md`](https://github.com/loggger101/AsteroidCatalog/blob/main/CHANGELOG.md)
is the authority for what changed in Stage 1 and the measurements behind it;
this note records what it means here.

Every source was pulled in full on 2026-09-22/23 and joined back to JPL by
hand. Each defect it found had passed every build:

| defect | measured |
|---|---|
| MP3C never contributed: every URL the fetcher tried answered 404, the service having moved to `dachs.oca.eu` | 0 rows on every build; 1,335,502 bodies now |
| NEOWISE bodies joined nothing when filed under another designation, or NEOWISE's own `"1996 GQ0"` | 10,627 of 143,318 bodies (7.4%) |
| SsODNet rows under a secondary designation survived as duplicates | 182 in the 2026-08-11 build |
| duplicates culled rather than combined; a sigma could sit beside another source's value | 27,864 NEOWISE bodies with repeat fits |
| `orbital_period_yr` was in DAYS, from both JPL and SsODNet | Ceres read 1679.85 |
| `name` held provisional designations | 1,537,189 unnamed bodies |
| source placeholders read as data: MP3C H = 0 and 99.99, NEOWISE's assumed fit values and -0.999 | 26 bodies sized at 5,000-5,600 km |

**Same-day A/B on the full sources** (package tests, not this repo's harness):
all 1,566,600 bodies the old code accepted are kept, plus 16; rejected for no
orbit 10,632 -> 210; **not one measured diameter changed value**.

### What changes here

- The pin, in all six places, and `_check_data_contract` now expects `1.3.0`.
- `CatalogConfig` gains `use_mpc_identifications`, copied verbatim from the
  package (its comment is the dashboard's help text), and it is listed in the
  dashboard's "Data sources" group.
- **After the next Stage 1 build**, a Stage 4 result's `name` is empty for an
  unnamed body rather than its provisional designation; `designation` is its
  identity, as before.

### What did not change

- **The catalog on disk.** Stage 1 was not re-run; it is still stamped
  `1.1.0`, so `stamp_check()` keeps reporting it as stale, which is the
  deliberate-lag case it cannot tell from a failed write.
- **No Stage 2, 3 or 4 number.** All four Stage 4 cells reproduce the `1.23.0`
  baseline, 143/143 columns identical, and `verify_stage1` (10 checks, check 7
  re-deriving the composition columns over the catalog on disk through the new
  package), `verify_stage3`, `verify_docs` and `platform_check` all pass.
- mineral_value `1.9.0`, transportation `1.15.0`, calc `1.23.0`.

## master v1.32.0

**asteroid_catalog v0.1.1 -> v0.1.3, and the redundancies the split left.
No module stamp moved, and no number moved.** The catalog contract stays at
**1.2.0**.

A redundancy audit the day after the split asked two questions of every
top-level name the pre-split module bound: is it still reachable, and is it
now defined more than once. **63 names carried, 0 dropped.** Two were defined
twice, and they are the same defect from opposite ends:

| | dead in | live in |
|---|---|---|
| `_PY` | the **adapter** | the package, for `fetch_ssodnet`'s pyarrow hint |
| `_fmt_limit` | the **package** | the adapter, for its startup banner |

A split moves a helper's USERS without moving the helper, or the other way
round, and what is left behind still imports, still parses, and is called by
nothing. The adapter dropped its `_PY` and reaches the package's `_fmt_limit`
rather than keeping a copy.

⚠️  **The sweep that found them had to be run on both sides, and its corpus was
the hard part.** The first attempt found `_fmt_limit` and MISSED `_PY`, because
it asked whether the name appears anywhere in the repo and four other modules
define a `_PY` of their own. A name-based corpus check is defeated by a common
name.

🚨  **Closing the second one opened a new trap, and it is the reusable half.**
`_fmt_limit` is now a private name consumed across a repository boundary:
underscore-prefixed, absent from `__all__`, called by nothing in its own repo,
so a dead-code sweep run there flags it -- and one did, the same hour.
Deleting it breaks this repo's first Stage 1 banner. The package carries
`PRIVATE_CONSUMER_SURFACE` now, a tested contract naming each private name and
the reason it is reached, proved by deleting one and watching the suite name
it. Same arrangement `spacecost` uses for the private names Stage 2 reaches.

✅  **A third redundancy was inside the package rather than across the
seam**, and it is the shape this project has a rule for: `requirements.txt`
there listed the same five dependencies `pyproject.toml` declares, by hand,
with nothing holding the two to each other -- under its own comment saying
*"pyproject.toml is the authority"*. A comment that says two copies must agree
is a request for a checker. Nothing referenced the file and it was never
packaged, so it is gone rather than checked (`v0.1.3`).

⚠️  **And the repin itself nearly falsified three sentences.** A blind
`` `v0.1.1` `` substitution over the three prose files hit **six** mentions
where only **three** are the live pin; the others were accounts of things that
happened, two about spacecost's own `v0.1.1`. `verify_docs.py` check 7 warns
about exactly this in its own comment and cannot catch it, because a falsified
history sentence is not a pin and nothing compares it. Reading the diff line
by line is what caught it.

### What did not change

- **No number.** All four Stage 4 cells reproduce the `1.23.0` baseline.
- **Stage 1's console output**, byte for byte against the pre-split module --
  which is how the `_fmt_limit` re-export was confirmed to be equivalent.
- The catalog stamp, 1.2.0.

## master v1.31.0

**Stage 1's builder moves to
[`asteroid_catalog`](https://github.com/loggger101/AsteroidCatalog), pinned to
tag `v0.1.1`. No module stamp moved, and no number moved.** `modules/catalog.py`
is an adapter, 628 lines against 3,338, and `master.py` is 2,753 lines smaller.
The catalog contract stays at **1.2.0**, because it is the PACKAGE's data
contract now, mirrored here and asserted equal at import.

Second split of this kind, after Stage 3 to `spacecost` at master v1.25.0, and
the same argument: nothing in the schema of four survey fetchers, a
cross-match and a Bus-DeMeo composition table knows what a mine is. A merged
catalog with honest provenance is useful to anyone doing population
statistics, survey planning or target selection.

### This one could not be verified the way Stage 3's was

🚨  **AND THE DIFFERENCE IS THE REUSABLE PART.** `spacecost` proved itself by
building its CSVs through both paths and asserting them byte-identical.
**Stage 1 cannot be re-run at all.** JPL adds bodies daily, so a rebuilt
catalog is a different length and comparable with nothing already measured,
and the file it would overwrite is the 862 MB input every other stage reads.
There is no "run it both ways" available.

So the extraction was proved **in process**, which is the reasoning catalog
`1.1.1` used when it verified `enrich_composition` against the catalog on disk
rather than by re-running the stage:

| what | how it was compared | result |
|---|---|---|
| the reference tables | leaf by leaf, at full `repr` **and** raw IEEE bit pattern, dict **key order** included | identical |
| every pure function | both ways over a stride sample of the real 1,555,667-row catalog, cell by cell on bit patterns | identical |
| all 24 function bodies | as **source text**, against the module's own line ranges | identical |
| the config surface | field set, and every default but the documented adaptations | identical |

**25 checks, 107,521 values, 0 differing.** The probe was then fed a wrong
answer, one PGM factor moved 2.0 to 2.5, and went red on both the table and
the function that reads it, which is what makes the clean run worth quoting.
It is kept as `tools/extraction_probe.py` in the package and needs the
pre-split module out of this repo's history to run.

✅  **AND `verify_stage1.py` CHECK 7 IS THE STRONGER RESULT, because it is not
a sample.** It re-derives seven composition columns over all **1,555,667
rows** through the adapter and reports **0 differing**, along with the
literature spot-check and the full provenance census. The probe says the code
is the same code; check 7 says the whole catalog comes out the same.

### Nothing was re-typed, and that is what makes any of it mean something

The package was built by slicing source line ranges, **2,953 of the module's
3,338 lines**, and so was the adapter: the config dataclass and the
`RUN & PREVIEW` block are the original text.

⚠️  **The dataclass had to stay here AND had to stay verbatim.**
`ui_meta.scrape_field_docs` reads a field's comment block as the dashboard's
help text for that dial, so those comments are UI copy. Re-wording one
silently re-words the dashboard, which no test would have caught.

### The one real defect in the move, and how it surfaced

🚨  **A BLANKET `print` -> `say` PASS SILENCED THE ZERO-MATCH ALERT.** All 114
prints became the package's opt-in output, which is right for a library and
wrong for ten of them: the alert that fires when a supplement fetched rows and
matched NONE of the backbone is the one diagnostic that catches a fetcher
contributing nothing while its own fetch summary reads 183,408 -- the failure
that cost NEOWISE four releases. Silenced, it reads exactly like a clean
result.

✅  Ten messages are `warn()` now and print regardless of verbosity. **A defect
in the code, or a fatal abort, is loud; an external condition the design
tolerates -- MP3C unreachable, a retried TAP timeout -- is progress output.** A
blanket answer is wrong in both directions: all-loud makes the common case
noisy enough that nobody reads either.

⚠️  **What found it was comparing the adapter's startup banner with the
pre-split module's, byte for byte.** Two lines were missing, and chasing them
turned up something else: they were module-level prints that **could never
fire in a library**, because verbosity is always set after import. They were
stage banner text, so they live in the adapter now. That is package `v0.1.1`,
and the reason to run a banner comparison rather than assume one.

### What the split had to be taught about this repo

⚠️  **Two collision-proof names, and they are load-bearing.** The adapter
imports `build_catalog_table` and `lookup_body`, never `build_catalog`,
`lookup_asteroid` or `CONFIG`: `word_replace` rewrites all three on the way
into `master.py`, and aliasing the LOCAL name does not help because the
IMPORTED name is still a bare word. Same trap that cost the Stage 3 split a
release. The package's `tests/test_consumer_contract.py` runs this repo's real
regex against every name the adapter imports, and asserts the naive names
really would be rewritten, so the guard cannot go vacuous.

⚠️  **`_check_config_surface` collided with the Stage 3 adapter's**, and the
build's AST scan said so. Renamed to `_check_catalog_config_surface` rather
than added to `_EXPECTED_DUPES`: the two are not interchangeable copies, they
check different dataclasses against different packages.

🚨  **`verify_docs.py` CHECK 7 COVERED NEITHER PIN, AND IT IS THE CHECK
WRITTEN TO PREVENT EXACTLY THIS.** Every pattern in it spelled `spacecost`, so
the six places that type the new pin would have had nothing comparing them.
That is this repo's "a check that reads one row of a table is a check on that
row", committed a third time, inside the check written against it. The package
is a parameter there now, so a third split joins by adding one row, and a
prose claim is attributed to a package by proximity because prose carries no
URL.

⚠️  **It also could not compare `asteroid-catalog` with `asteroid_catalog`.** A
DISTRIBUTION name and an IMPORT name are not the same string; for every
package here until now they coincided, so the comparison was a bare string
match. It normalises per PEP 503 now, and deliberately does **not** carry a
general alias table: a package whose import name genuinely differs from its
distribution name should still fail there, because then the two lists really
do need separate entries.

✅  **`verify_stage1.py` gains check 9, the seam.** Is the installed package
the revision `requirements.txt` pins? Checks 1 to 8 all describe whatever
`import asteroid_catalog` reached, and none of them can tell you which
revision that was -- `__version__` moves only on a release and the data
contract identifies the schema rather than the commit. `pip install -e` at a
checkout ten commits past the tag passes all eight. That is the parallel-repo
divergence with a package manager in front of it.

### What did not change

- **No number.** Stage 4's four cell hashes reproduce against the `1.23.0`
  baseline; Stage 1 writes no CSV in this release and the catalog on disk was
  never touched.
- **The catalog stamp**, 1.2.0. It identifies the DATA; the data did not move.
- **Stage 1's console output**, byte for byte, which is what the adapter
  turning verbosity on buys.
- **Stage 3.** `verify_stage3.py` passes unchanged, all six checks.

## master v1.30.0

**spacecost v0.2.0 -> v0.3.0. No module stamp moved, and no number moved.**
The data contract stays at **1.15.0**, because the package gained a module and
not a table: `build_catalog()` writes the same seven CSVs byte for byte, so
`verify_stage3.py` check 3 passes unchanged and **Stage 3 did not have to be
re-run**, which is the whole reason this shape was chosen. A restamp would
have obliged a re-run, and a Stage 3 re-run re-fetches live prices.

### What moved, and why it should never have been here

`modules/mineral_value.py`'s delivery-leg chain and its downleg, together
about 190 lines, are `spacecost.delivery` now. The block opened by stating
what it was:

> Constants below are cross-referenced to Module 3. They are duplicated
> rather than imported because Module 2 runs BEFORE Module 3 in the pipeline
> order (and in the concatenated master.py), so the tables are not in scope.
> **If you change one of these, change it in Module 3 too.**

Thirteen numbers retyped by hand under a manual-sync instruction: nine Δv, a
launch price, and three downleg cost lines.

| what | where it came from | how it was held |
|---|---|---|
| 9 chain Δv | `DELTA_V_REFERENCE` | retyped |
| `_LEO_USD_PER_KG` 4,253 | `LAUNCH_VEHICLES_REFERENCE`, Falcon 9 reusable | retyped |
| capsule, TPS, recovery | `OPERATIONAL_COSTS_REFERENCE` | retyped |

🚨  **THE JUSTIFICATION EXPIRED AT THE STAGE 3 SPLIT AND STOOD FOR TWO MORE
RELEASES.** Concatenation order was the entire argument, and a pip-installed
package has no position in a pipeline: `master.py` installs spacecost in its
header, before any stage's code runs. The reason was true when written, went
false when master v1.25.0 made Stage 3 a package, and nothing re-read it.
**A comment explaining why two copies exist is not a reason they still have
to**, and the tell is that it was addressed to a reader rather than to a
checker.

### Derived where the table agrees, typed where it does not

Every chain Δv is a `DELTA_V_REFERENCE` lookup now. The six downleg departure
burns are **not**, and that is the decision worth recording:

| destination | value | the row | agrees |
|---|---|---|---|
| `leo` | 120 | *(no row: a LEO deorbit burn is not tabulated)* | - |
| `geo` | 1,490 | `GEO -> Earth (deorbit to entry)` 1,488 | **NO, by 2 m/s** |
| `cislunar` | 450 | `TLI -> NRHO insertion` 450 | yes |
| `lunar_surface` | 2,720 | 1,870 ascent + ~850 TEI, which has no row | partial |
| `mars_orbit` | 900 | `1-sol Mars orbit -> Earth (TEI)` 900 | yes |
| `mars_surface` | 6,200 | 4,100 + 2,100 | yes, as a sum |

Deriving all six uniformly is the tidy-looking change and it would have moved
**two published prices** -- what a kilogram of platinum is worth at GEO and in
LEO -- inside a release whose entire claim is that it moves none. They stay as
literals with the mismatch tabulated beside them. ⚠️  **Reconciling those two
is a real question and a separate release.**

### What says no number moved

Not an argument: a probe. Every value the two blocks can produce was captured
from the pre-move code at full `repr` **and as its raw IEEE bit pattern**, and
re-captured after: **271 leaf values, zero differences**, covering the seven
delivered prices, the seven downlegs, `DELIVERY_DESTINATIONS` (its `basis` and
`notes` strings included, and its key ORDER), `delivered_cost_usd_per_kg` at
three launch prices, and a 48-point sweep of the stage-mass-ratio kernel
including the two edges where the tank cannot close.

⚠️  **`math.exp`, not `np.exp`, and the package now carries both.**
`rocket.py` is the vectorised entry point and `delivery.py` is the scalar one;
they are not interchangeable here, because the two libraries are free to round
the last bit differently and this repo argues its releases from bit-identity.
`spacecost/delivery.py` says so where the exponential is.

⚠️  **`None` and `[]` still mean different things**, and the move preserved
it: `earth_surface` has no chain and avoids no launch, `leo` has an EMPTY
chain and avoids the whole LEO price. `spacecost`'s test suite now pins that
distinction, which is the first time it has been checked anywhere.

### The derivation audit: what is derived, what is stated, and the gap

The first pass derived the nine chain Delta-v and left everything else typed.
A literal-by-literal audit of the moved module then found three things.

✅  **Four of the six downleg burns ARE rows, so they are lookups now.**
`cislunar` off `TLI -> NRHO insertion`, `mars_orbit` off `1-sol Mars orbit ->
Earth (TEI)`, `mars_surface` off the ascent-plus-TEI pair, and
`lunar_surface`'s 1,870 m/s ascent off the descent row it is symmetric with.
Typing all six because two could not be derived was **a blanket exception**,
and a blanket exception is how a register stops being a decision.

🚨  **`TUG_ISP_S` IS 465 s AND THE PACKAGE'S OWN HYDROLOX ROW SAYS 452.** This
is the one number in the chain that looks derivable and is not, and it had
been quietly inconsistent since Stage 2 v1.2.0. 465 is the top of the
450-465 s band a cryogenic UPPER STAGE is quoted over, which is the right
figure for a tug; 452 is the RS-25 / RL-10 datasheet figure the propellant
table carries. Both are defensible and they are not the same number.

⚠️  **DERIVING IT IS A MODEL CHANGE AND THE MAGNITUDE IS NOT SMALL:**

| destination | at 465 s | at the table's 452 s | change |
|---|---|---|---|
| `leo` | $4,253 | $4,253 | +0.00% |
| `cislunar` | $10,809.93 | $11,130.38 | **+2.96%** |
| `geo` | $12,526.34 | $12,938.14 | **+3.29%** |
| `mars_orbit` | $13,495.71 | $13,985.91 | **+3.63%** |
| `mars_surface` | $45,105.39 | $46,751.40 | **+3.65%** |
| `lunar_surface` | $21,209.96 | $22,315.54 | **+5.21%** |

Every in-space price in the model is one of those, so this is a release with a
re-measurement behind it, not a tidy-up. **Left at 465 and the discrepancy is
ASSERTED at import** against the table's 452, so the row cannot move under the
comment describing it. Same treatment for the GEO deorbit burn, 1,490 m/s
against a row of 1,488.

✅  **THE GENERAL RULE THIS SETTLES: DERIVE WHAT AGREES, TYPE WHAT DOES NOT,
AND ASSERT THE DIFFERENCE.** A discrepancy that is documented is a sentence;
a discrepancy that is asserted cannot go stale, because the thing it compares
against raises when it moves. This file is full of the first kind.

### A derivation claim decays one literal at a time, and no output test sees it

`tests/test_delivery.py` reads the module's SOURCE and requires every numeric
literal to be either algebra (`0` and `1`) or a row on a `TYPED` register
naming the table that cannot supply it.

🚨  **NO TEST OF THE OUTPUTS COULD DO THIS.** A hardcoded 3,600 and a
looked-up 3,600 produce identical numbers and identical hashes, right up until
the row moves and only one of them follows. The bit-exactness probe that
guards this whole change would have passed a module with every lookup
converted back to a literal.

⚠️  **Both halves are findings**, the third register in this project under that
rule after `TYPED_OK` and `BORROWED`: a literal with no row is a value that
stopped being derived, and a row with no literal is a permission still being
granted for a number that has gone. Proved by planting one of each -- and by
planting a literal that changes **no value at all**, which is the case the
import assertions cannot reach and therefore the only one that tests the
register itself.

### README's destination table was the third copy, and `verify_docs` check 17 reads it

Seven rows of typed markdown restating the derivation: the price, the
kg-in-LEO ratio and every Delta-v in the chain column. Nothing read any of it.
Check 17 holds all 23 claims to `master.DELIVERY_DESTINATIONS`, including that
a Delta-v quoted in a row's prose is a burn in **that** destination's chain.
Proved able to fail on a stale price, a rotted ratio, a wrong Delta-v and a
dropped destination.

⚠️  It is check 9's lesson on a second table -- *a check that reads one row of
a table is a check on that row* -- and the reason it was worth writing is the
same one: this repo has already had the "cheapest destination" claim stand in
five files while the ledger disproving it sat in the repo.

### The pin is typed in SEVEN places, and two of them were a release stale

🚨  **CORRECTED AT THE v0.3.2 REPIN.** This section said FIVE, and five is the
number of copies that carry the tag as a **URL**. Three more carry it as
PROSE -- README's own sentence, CLAUDE.md's Stage 3 heading paragraph and
CITATIONS.md's licence note -- and only README's was read. Both of the others
sat at `v0.3.0` through the `v0.3.1` repin with nothing looking at them.

⚠️  **The reason the URL half was safe and the prose half was not is the whole
lesson.** Check 7 FINDS the URL by scanning every first-party file for it, so
a new code copy joins by existing, and that property paid the day
`modules/mineral_value.py` gained its own `_PIP_SPEC`. Prose carries no URL,
so each claim has to be NAMED -- and naming one is a check that reads one row
of a table. The same sentence this repo wrote for check 9, committed inside
the check written to prevent it.

✅  Check 7 reads all three now, on the two phrasings that assert what the pin
IS (`pinned to tag` and `pinned to a tagged release**,`), and **a file whose
claim it cannot find is a finding rather than a silent pass** -- so a rewording
cannot quietly take a copy back out of scope. It went from 4 manifests to 7,
and was proved by staling a prose copy, staling a URL copy, and rewording a
claim out of the pattern's reach.

### The pin is typed in SEVEN places now

`modules/mineral_value.py` has its own `_PIP_SPEC`, because a standalone
`py modules/mineral_value.py` has to be able to install what it imports.
`verify_docs.py` check 7 picked it up with no edit, which is that check's own
design working: it scans every first-party file for the URL rather than
reading a list of files, precisely so a fifth copy joins the comparison by
existing. **That is the first time that property has actually been exercised.**

⚠️  **Stage 2 is the first stage to reach the package now.** A name dropped
from spacecost fails a PRICING stage that runs before the Stage 3 adapter
does, and the traceback will not mention Stage 3. The four names are on
spacecost's `tests/test_consumer_contract.py`, in their own group, saying so.

### What did not change

- every module `pipeline_version`; only `master.py` moved, 1.29.0 -> 1.30.0
- `build_catalog()`'s seven CSVs, byte for byte (`verify_stage3.py` check 3)
- the data contract, 1.15.0 both sides (check 2)
- every Stage 2 price, bit-exact (the 271-value probe above)
- `campaign/worked_calculation.py`'s three borrowings, which still resolve
  against `master` because the names are re-exported rather than deleted

## transportation v1.15.0 / master v1.29.0

**spacecost v0.1.1 -> v0.2.0, and the data contract 1.14.0 -> 1.15.0.** The
stamp is not a number this repo owns any more; it is the package's data
contract, mirrored here, and `verify_stage3.py` check 2 asserts the two are
equal. It moved because the package gained a table.

`environments`, 23 destinations of solar flux, dark period and one-way light
time. Those are the multipliers three `operational_costs` rows are already
silent functions of, since 60 W/kg is a figure AT 1 AU. **Stage 4 derives its
own 1/r^2 array scaling and does not read the table**, so it moves no number
here; it is re-exported and written like the other five because a consumer that
can see five tables of six is a consumer that will one day re-derive the sixth.

**No pre-existing VALUE moved.** The five inherited tables are byte-identical
to the 1.14.0 build once the two provenance columns are stripped, which is
`verify_stage3.py` check 3 over seven files and check 4 against the CSVs
spacecost commits at the pinned tag. What moved on them is the stamp, and it is
a column on every one.

**Verified against the model**: all four calc v1.23.0 cells reproduce their
committed hashes exactly -- `a3333bc04f08e6f9` / `1640c4fe82e521d4` /
`a90b6bdd12db585e` / `af407f7e2376bb7c`, 143 of 143 columns each. The Stage 3
seam is green on all six checks, the docs harness on all fifteen, Stage 1 on
all nine.

### A repin does not require a restamp, and the disk was restamped anyway

**The rule first, because it is the part that generalises: re-run Stage 3 when
a ROW changes, not when a stamp does.** Stage 4 reads no column this contract
moved, so leaving the CSVs at 1.14.0 would have cost one `stamp_check()` line
and nothing else -- the deliberate-lag case that check's own note describes --
where re-running means re-fetching live fuel prices over the only copy of the
tables every committed measurement was taken against.

**That is not the state on disk.** The accident recorded below had already
rebuilt them at the new contract before the decision was made, so
`asteroid_pipeline/transportation/` carries seven files stamped **1.15.0** and
dated 2026-09-17: the same 36 vehicles, 41 propellants, 33 delta-v segments, 44
operational rows and 20 storage systems, the new 23-row `environments` table,
and three live-priced propellant rows that moved with the fetch. It is recorded
rather than restored, because a byte restoration of a file that no longer
exists cannot be verified against anything -- and the values that matter are in
the table below, read back out of an archived cell.

### A guard on one door is not a guard on the room

`run_pipeline.py` has asked before Stages 1-3 overwrite a CSV since
2026-08-23, and CLAUDE.md's "RUNNING STAGE 2 OR STAGE 3 DESTROYS EVERY BASELINE
YOU HOLD" is written as though that guard were the only way in. It is not.
`py modules/transportation.py` runs the stage with no guard anywhere in the
path, and on 2026-09-17 that is exactly what happened here, while
smoke-testing an import that had just been repinned.

It re-fetched three live propellant prices over the campaign's frozen tables:

| propellant | frozen 2026-09-09 | re-fetched 2026-09-17 | moved |
|---|---|---|---|
| methalox (LCH4 / LOX) | 0.186202302606 | 0.185893 | **-0.17%** |
| kerolox (RP-1 / LOX) | 0.580466991536 | 0.599073 | **+3.21%** |
| HTP / RP-1 | 1.455541072067 | 1.516942 | **+4.22%** |

**The frozen values were recoverable only because an archived cell had been
priced with them.** `leo__benef__search-on` carries `outbound_prop_cost_usd`
and `m_outbound_prop_kg` on 100,392 methalox rows, and their ratio is constant
to 1.7e-16 across all of them: the input price, read back out of an output.
The three figures above are that ratio, on the rows of that cell whose
propellant is each fuel. **A live catalog with no archive behind it is not
recoverable at all.**

What it cost, measured rather than assumed: **nothing that is committed.** All
four v1.23.0 cells reproduce, because no winner in any of them flies a
live-priced propellant -- they are 72 xenon, 39 iodine, 22 water ion, 14
krypton and 8 hydrolox on the raw cell, every one reference-priced. What is
lost is exact input-identity with the 2026-09 campaign for rows that DO choose
one, which is 11 to 15% of the beneficiated cells at four destinations.

✅  **The three fetching modules now guard their own standalone run.**
`_confirm_overwrite` names the files, refuses on EOF rather than hanging on a
scheduled task's dead stdin, and takes `--yes` for a scripted caller. Proved by
re-running the command that caused the damage: the file's hash is unchanged and
nothing was fetched. Proved the other way too -- a second run into a scratch
directory with `--yes` writes all seven files.

The guard is MIRRORED rather than shared, because a stage module is standalone
by construction and cannot import a helper, so `verify_docs.py` check 15 holds
the three copies to each other and to the call.

🚨  **And its first draft could not fail.** It tested that
`_confirm_overwrite` was MENTIONED after the build, which neutering the call to
`if False and _confirm_overwrite(...)` satisfies perfectly. Found by planting
exactly that. It matches the GATE now: the refusal, a `sys.exit` between it and
the build, and its position ahead of the build. A check nobody has seen fail is
a check nobody has seen.

### The pin was typed in four places and two of them were checked

`verify_docs.py` check 7 compared `requirements.txt` against
`_MASTER_PIP_SPEC`, which is the pair that had burned somebody. The other two
are `_PIP_SPEC` in `modules/transportation.py` -- **what a standalone module run
installs from, so the module could have gone on fetching the old tables past a
repin** -- and README's sentence naming the tag.

It scans every first-party file for the URL form now, so a fifth copy joins the
comparison with no edit here. Only the URL form counts: a bare `v0.1.1` in prose
is usually history, and both documents tell the story of a checkout that sat two
commits past it. Proved by repinning one copy alone: it goes red and names the
file.


## calc v1.23.0

🚨  **A MISSION MAY NOW TAKE THE WHOLE BODY.** `max_mining_fraction`
goes **0.05 -> 1.0**. The 5% was a stated conservatism -- *"single mission can
never strip-mine the whole asteroid ... 5% is conservative for a first mission
to a hundreds-of-kilometre body"* -- and it was never derived from anything.
Requested directly: the haul should be bounded by what the mission can actually
do, not by a round number.

⚠️  **The three real bounds are unchanged and they are the ones that
bind.** What the rig can dig in the time
(`mining_rate_kg_per_day_per_kg_rig` x `max_mining_duration_yr` = 219,200 kg at
the defaults), the return capsule's volume cap, and the rocket equation. The
depletion cap sat on top of those, and past about 8% of a typical body it is
not the binding one at all.

### What it was worth

The 400/150-row stride cells at cislunar, both settings run in ONE process,
same build, only the field differing:

| cell | phi = 0.05 | **phi = 1.0** | change | rows moved | worse |
|---|---|---|---|---|---|
| `raw` | 9.7517x | **10.2503x** | +5.11% | 3 of 155 | 2 |
| `raw+search` | 7.4656x | **7.4656x** | none | 2 of 155 | 1 |
| `benef` | 7.1104x | **7.1104x** | **bit-identical** | 0 of 65 | 0 |
| `benef+search` | 4.3224x | **4.3224x** | **bit-identical** | 0 of 65 | 0 |

Cell hashes, `phi = 0.05` then `phi = 1.0`:

```
raw           f6c52720c5b886eb -> a3333bc04f08e6f9
raw+search    39172396cc26cbc7 -> 1640c4fe82e521d4
benef         a90b6bdd12db585e -> a90b6bdd12db585e     MATCH
benef+search  af407f7e2376bb7c -> af407f7e2376bb7c     MATCH
```

✅  **BOTH BENEFICIATED CELLS ARE BIT-IDENTICAL**, which is the cleanest
statement of how little this bound was doing: concentrating raises the FEED the
rig digs, so if the cap were anywhere near binding it would bind hardest there.
It binds on no beneficiated row in the sample at all. The winner is unchanged
in all four cells.

🚨  **AND THE RAW HEADLINE GOT 5.11% WORSE, WHICH IS THE FINDING
RATHER THAN A COST.** Relaxing a constraint cannot make a fixed mission worse;
it made the reported answer worse because **the haul is DERIVED from whichever
constraint binds rather than searched**. Payload is not a search axis. Swept on
2017 KJ5, the raw cell's winner, holding everything else fixed:

| `max_mining_fraction` | haul | best ratio | architecture |
|---|---|---|---|
| 0.01 | 23,481 kg | 27.3943x | H3 (24L) / iodine |
| 0.02 | 46,962 kg | 16.1025x | Falcon Heavy / water ion |
| **0.05** | **117,406 kg** | **9.7517x** | **New Glenn / xenon** |
| 0.08 | 97,875 kg | 10.2503x | Falcon Heavy / iodine |
| 0.10 | 97,875 kg | 10.2503x | Falcon Heavy / iodine |
| 0.20 | 97,875 kg | 10.2503x | Falcon Heavy / iodine |
| 0.50 | 97,875 kg | 10.2503x | Falcon Heavy / iodine |
| **1.00** | **97,875 kg** | **10.2503x** | Falcon Heavy / iodine |

**The plateau from 0.08 up is the cap ceasing to bind.** Everything below it is
the cap choosing the mission's size, and 0.05 happened to land on a haul that
prices better than the one the mass budget picks unclamped. The old default was
improving the headline by forcing a smaller mission, on a body where nothing
physical asked for one.

⚠️  **So 9.7517x was a better number and a worse measurement**, and
it is the figure [calc v1.22.0](#calc-v1220) reports as its raw cell. That
section is unchanged and stays correct for the release it names.

✅  **The programme search absorbs it entirely**: `raw+search` reports the
identical 7.4656x on a differing hash, because a ladder that chooses a fleet
can answer a bigger per-mission haul by flying fewer of them. A model change
visible at N = 1 and invisible under the search is worth knowing about before
quoting either cell as the effect.

### Invariants

`py verify.py check --skip prune parallel --tag 1.23.0`, cislunar, at this
release's defaults:

- **mass ledger**: `max |error| 0.000000000 kg` on all four cells
- **never-worse**: 3 pairings, `worse 0` on every one, max <= 1.000000
- **market ceilings**: `cap beat unbounded on 0`, both searched cells
- **Stage 2 tables**: 31 rows recomputed at cislunar, all identical

⚠️  **Check 1 reports `NOT VERIFIED` on purpose**: the baseline was
taken on a tree carrying this change, so it would be comparing the change with
itself. The evidence for what moved is the one-process A/B above, which is the
construction this project requires for a ratio anyway.

### What did not change

No model term, no coefficient, no reference-table row, and no output column.
`mineable_kg` is still computed, still carried on `AsteroidContext`, still
subtracted from by the ISRU feed, and still bounds the haul -- on a body small
enough for the whole of it to be less than what the rig could dig, which is the
case the bound is now reserved for. Set `max_mining_fraction` below 1.0 to
restore a depletion limit; a 1.22.0 catalog is reproduced exactly by setting it
to 0.05.

### The full-catalog default cell at this release (2026-09-18)

The release above is argued from 400/150-row stride cells. This is the
configure-nothing cell over every row of the 1,555,667-row catalog: `cislunar`,
beneficiated, programme search on, 12 workers, `--preset full`, **12,000.5 s**.
Stages 1-3 were not run, and the live Stage 2 catalog was verified
byte-identical to `campaign/stage2/mineral_value_catalog.cislunar.csv` before
launch, so the 2026-09-09 price epoch is the 28-cell campaign's.

| | v1.22.0 | **v1.23.0 (this run)** |
|---|---|---|
| cost / revenue | 3.1822x | **3.1822x** |
| winner | 2021 CX5 (D) | 2021 CX5 (D) |
| vehicle / propellant | New Glenn / iodine | New Glenn / iodine |
| payload | 62,283 kg | 62,283 kg |
| programme | N = 18, 6 ships x 3 campaigns | N = 18, 6 ships x 3 campaigns |
| evaluable rows | 660,253 | **660,253** |
| wall clock | 11,676 s | 12,000 s |

#### The winner is bit-identical and the population is not

The objective is `3.182208152479452` in both builds, the payload
`62282.753868077045` and the concentration ratio `3.518630541998643`: the same
floats, not the same rounding. Paired row by row on `designation`, **7,513 rows
(1.14%) move**, 3,336 change propellant and 4,740 change vehicle.

🚨  **THAT IS THIS PROJECT'S STANDING CAMPAIGN FINDING RUNNING BACKWARDS.**
The 2026-09 campaign's most reusable result is that winner rows moved 8-69%
while the population medians moved 0.1 to 2.3 pp. Here the winner does not move
at all and the population does. **A headline that reproduces exactly is not
evidence that the model did not change.**

#### Two things moved between the cells, so they are attributed rather than guessed

The propellant price is recoverable from a Stage 4 row as
`outbound_prop_cost_usd / m_outbound_prop_kg`. Exactly three moved, and they are
the three refetched on 2026-09-17 by the guard that did not exist:

| propellant | v1.22.0 | v1.23.0 | moved |
|---|---|---|---|
| HTP / RP-1 | 1.455541 | 1.516942 | **+4.218%** |
| kerolox | 0.580467 | 0.599073 | **+3.205%** |
| methalox | 0.186202 | 0.185893 | **-0.166%** |

Every other propellant price is identical to the last bit. A price move can only
reach a row whose chosen propellant is one of those three in one build or the
other, which makes the split exact:

| | rows |
|---|---|
| objective moved | 7,513 |
| reachable by a price move | 1,436 |
| **NOT reachable, so the dial** | **6,077** |

The dial-only rows are **5,830 better and 247 worse**, worst regression
**+391.27** on the objective, which is `max_mining_fraction` no longer sizing a
mission that nothing physical asked to be small.

⚠️  **The methalox share halving is the DIAL, not the price**, and the
direction is what says so: methalox got **cheaper** and lost share, 0.1989% to
0.0830%, with 866 rows leaving it for iodine (529) and xenon (127). A bigger
haul is a different mass ratio, and methalox wins on tankage at high mass ratio.

#### The 65-row sample could not have seen this

The release note above reports both beneficiated cislunar cells **bit-identical**
under this dial, `0 of 65 rows` moved. On the full catalog the same cell moves
6,077 rows on the dial alone.

✅  **That is not a contradiction and the arithmetic is the point**: 1.14% of 65
rows is under one row, so a clean sample was the expected outcome either way.
What was wrong is the reading. **"Bit-identical on 65 rows" is a statement about
the sample**, and it was carried forward as a statement about the cell. THE
SAMPLING RULE already covers wall clocks, cost ratios and memory; this is the
fourth quantity, a **population share**, and it is the one that looks safest
because a hash either matches or it does not.

#### Invariants, on all 660,253 rows

- **mass ledger**: `max |error| 0.000000000 kg`
- **programme structure**: `N = F x W` on every row, and `W > trips` never
- `W < trips` on **23,151 rows (3.51%)**
- **`saturation_multiplier` identically 1.0**, min and max, which is correct and
  inert under `capacity_cap`
- `unsold_payload_kg` and `surplus_payload_kg` are exclusive: **0 rows carry
  both**, 0 unsold and 31,576 with a genuine surplus
- clearing min **0.839715**, median 1.000000, **6.42%** of rows bound
- **113,222 rows (17.15%)** at `max_fleet_ships`

⚠️  **A bare `unsold_payload_kg > 0` reports 1,882 unsold rows against a true
0.** The beneficiated path forms that column by subtracting two associations of
one quantity, so an unshrunk hold leaves a ULP. The milligram floor is the same
one `verify.py` check 7 takes.

⚠️  **The never-worse pairings are NOT reported, because they cannot be run.**
Both join two runs on `designation`, and the v1.23.0 square has only this
corner; the other three cells are v1.22.0 or older. Joining across releases
compares two models rather than two settings.

#### `MEASURED_CELL_SECONDS` deliberately does not move

It is the four cislunar cells at `MEASURED_CELL_CALC`, and only one of the four
exists at v1.23.0. Moving one row would make the dict a mixed-release object and
`verify_docs.py` check 9 would go red, having no v1.23.0 logs behind the other
three. The wall clock is 2.8% off v1.22.0's anyway, which is inside the session
drift this release's own runtime note says the host cannot resolve.

#### The archive, and the worked calculation

Archived as `cislunar__benef__search-on__calc-1.23.0.csv.gz`, calc-suffixed so
that `population.py`, `analyse.py` and `worked_calculation.py` cannot mistake it
for the campaign's own cell, all three building exact filenames rather than
globbing.

`py campaign/worked_calculation.py --audit --catalog <that archive>` derives
**88 quantities: 87 bit-exact, 1 within 1e-12** (`diameter_km`, 6.795e-16
relative), **0 DIFFER**, with 121 of 121 non-zero columns shown, **35 of 35**
reference constants shown, 2 of 106 values still matched after every one is
moved 31.7%, and no typed number in a sentence.

✅  **It is the first archive that needs no `--max-mining-fraction` override**,
because the run and the live default are both 1.0. Every older archive was
written at 0.05 and re-derives as a different, smaller mission without the flag.

## calc v1.22.0

**Four defaults moved. The surplus past a market ceiling sells at half price
instead of being abandoned, and reliability, the learning curve and the cost of
capital come off.**

Three of the four are the same decision, and it is the one v1.20.0 made about
insurance: a charge that is **real** and is nonetheless not what this pipeline
asks. The fourth is a model change, and it makes the ceiling a price rather
than a wall.

### The membership test, and which side each of these is on

[README's corrections list](MODEL.md#what-the-model-charges-for) turns on one
question, **"was the model getting something for free?"**, and everything on it
defaults ON. v1.20.0 added a second list for the opposite case, and insurance
was its only entry. It has three more:

| | the charge is | why the default moved |
|---|---|---|
| `apply_wacc_compounding` | **right, and not asked** | a discount rate says whose money this is; the model does not know |
| `model_reliability` | **right, and not asked** | it multiplies the ANSWER by two judgements and one measurement |
| `model_learning_curve` | **right, and not asked** | it prices a factory this programme does not have |
| `charge_tanker_flights` | **wrong here** | v1.11.0's entry, gated rather than declined; unchanged |

⚠️  **None of this says the risk is not real or the money is not spent.** It
says a default run answers *what it costs to move a kilogram if it works*,
which is the framing that already makes the two surface delivery prices
[marginal-transport lower bounds](MODEL.md#what-a-kilogram-is-worth). Every
one of the four flags turns back on individually.

⚠️  **`apply_wacc_compounding` takes `model_programme_calendar` with it.** The
calendar charge is time-value, and `programme_calendar_multipliers` returns
exactly (1.0, 1.0) at a zero rate by construction -- the guard is
`if w == 1 or wacc <= 0.0 or cadence_yr <= 0.0` -- so that term is inert until
a rate comes back. The flag is left ON rather than flipped, because it still
says the right thing about what the model should charge the moment there is
something to charge; the run banner reports which of the two states it is in
rather than leaving a reader to derive it.

🚨  **AND THAT IS THE RELEASE'S LARGEST STRUCTURAL CONSEQUENCE, AS OPPOSED TO
ITS LARGEST NUMERICAL ONE.** Measured on the searched beneficiated sample cell:

| | with the rate on | with it off |
|---|---|---|
| `programme_calendar_multiplier` | 1.160 to 1.834, **median 1.457** | **1.0 on 65/65 rows** |
| `wacc_multiplier` | 1.593 to 3.459, median 1.935 | 1.0 on 65/65 |
| **`W < trips`** | **29.23%** of rows | **1.54%** |
| fleet median / N median | 6 / 30 | 4 / 20 |

So v1.16.0's whole contribution -- giving campaigns-per-ship a reason to be
less than the rig's trip life, and thereby making the programme search
two-dimensional -- is inert on 98.5% of rows. **The search still PRICES ~40
programmes per candidate**, so the runtime for that dimension is still being
paid for an axis that almost never changes the answer.

✅  **It is not v1.14.0's failure mode returning, and the check is specific.**
Three bounds are untouched: the capacity ceilings still bound the fleet F, the
rig's duty-cycle life still caps W, and `max_fleet_ships` still stops the
ladder, so N = F x W is bounded on both factors. The residual 1.54% is the
ceiling still declining a trip occasionally, which is the tell that the
objective is NEARLY monotone in W rather than monotone.

### The ceiling stops being a wall

v1.21.0 made `capacity_cap` a quantity wall: everything inside a commodity's
ceiling sold at the quoted price and everything past it earned **nothing**,
reported as `unsold_payload_kg`. That is the right shape for a market that
refuses the sale outright, and it is too strong for most of the ones in
`IN_SPACE_ANNUAL_DEMAND_KG`. A destination that absorbs 100 t/yr of water at
the quoted price does not become unable to take the 101st tonne; it takes it at
a price that clears, which is the whole content of a supply curve sloping down.

`sell_surplus_at_discount` (True) sells it at `surplus_price_fraction` (0.5).
**0.5 is a deliberately round number with no market study behind it**, which is
why it is a dial rather than a buried constant; 0.0 reproduces the wall exactly
and 1.0 would remove the ceiling altogether.

🚨  **THE PROGRAMME IS STILL BOUNDED, AND THAT IS THE OBJECTION TO CHECK
FIRST.** The ladder turns over because the marginal kilogram past a ceiling is
worth strictly less than the one before it: a bigger fleet delivers more often,
each delivery gets a shorter accumulation window, a larger share of every load
falls into the discounted tier, and another ship adds its whole cost against a
falling marginal revenue. A wall is the `surplus_price_fraction = 0` end of
this model rather than a different one.

### In a concentrated load it changes what the ship carries

This is the half that is not a re-pricing. A beneficiated load chooses its
contents, so the discount puts every phase into the knapsack **twice**: once at
full price up to its market allowance, once at the discounted price above it.
The merged list is sorted by unit price like any other fractional knapsack, so
a rich phase's half-price surplus can outrank a poor phase's full-price
allowance, and where it does, the optimal load carries it instead.

✅  **Greedy is still exact.** A two-step price schedule is two ITEMS, not a
clamp: each has a constant unit value and is divisible, which is the only
condition greedy needs. Checked against an integer DP that shares no code with
the walk -- 150 random instances, every split of every phase between its two
tiers enumerated -- plus 400 instances proving `caps=None` reproduces an
independently written greedy bit for bit, 400 proving `surplus_price_fraction`
0.0 reproduces an independently written bounded greedy bit for bit, and 300
proving the value is monotone in the fraction and equal to the UNCAPPED load at
1.0. ⚠️  Those last two compare against a REFERENCE implementation, not against
the v1.21.2 code; what proves bit-identity with the code is the acceptance test
below, which exercises both paths on real cells.

⚠️  **It cannot be done as a second pass over the leftovers**, which is the
implementation that suggests itself. That fills the hold full-price-first and
tops up with surplus afterwards, which is a different and strictly worse load,
and it is the "clamp bolted onto the outside of an optimiser" shape
`optimal_payload_mix` already warns against.

⚠️  **One walk, not two.** The tiered sequence is built ahead of the loop and
the loop is unchanged for every other caller: the tier ledger is `None` on any
call that is not tiered, so the default path pays one `is None` test per phase
and no arithmetic. Tiers are off whenever `want_phase` is set, because that
short circuit returns the first take of the named phase and would miss the
surplus; it is not a live combination, since `want_phase` belongs to the SIZING
path and the sizing path must never pass `caps` at all.

### The acceptance test: restoring the four flags reproduces v1.21.2

🚨  **THIS IS THE LOAD-BEARING VERIFICATION AND IT WAS RUN FIRST.** Without it
no delta below is interpretable: a plumbing change that moved something on its
own would be indistinguishable from a default that moved it. The four cells at
`verify.py`'s caps, on the new build with all four flags set back:

| cell | shared columns | hash | |
|---|---|---|---|
| raw | **142 / 142** | `69db5aed0bd5063b` | MATCH |
| raw + search | **142 / 142** | `8b5fef9af02b8da8` | MATCH |
| benef | **142 / 142** | `bc7bc81c3a57cd1f` | MATCH |
| benef + search | **142 / 142** | `ae17596e31a8c156` | MATCH |

⚠️  **Over the SHARED columns, deliberately, so these four hashes are not
comparable with the ones in older sections of this file.** The new build
carries a column the old one does not, `surplus_payload_kg`, so a hash of the
whole frame is guaranteed to differ and says nothing at all about the model. A
comparison reporting DIFFER on that basis is a broken comparator, which is this
project's most-repeated failure, so the column set is named rather than assumed.

⚠️  **And the first run of that comparator WAS broken, the other way round.**
It reported 137-139 of 142 columns identical while the hashes MATCHED, on
`thrust_scaling`, `isru_feed_material`, `name`, `payload_mix` and
`payload_dominant_phase`. The cause: it tested `dtype == object`, and on
**pandas 3.0** a text column reads back as an Arrow-backed `StringDtype`, so
every text column fell through to the numeric path. The hash was right, as it
has been every previous time the two disagreed.

### What it moved

Cislunar, `verify.py`'s caps (400 raw / 150 beneficiated rows, 155 and 65
evaluable), `capacity_cap`, against the same cells on v1.21.2:

| cell | v1.21.2 | **v1.22.0** | change | winner |
|---|---|---|---|---|
| raw, N = 1 | 25.7233x | **9.7517x** | **-62.1%** | 2017 KJ5, unchanged |
| raw, searched | 19.7213x | **7.4656x** | **-62.1%** | 2017 KJ5, unchanged |
| benef, N = 1 | 20.5353x | **7.1104x** | **-65.4%** | 2010 FG81, unchanged |
| **benef + searched** | 8.9005x | **4.3224x** | **-51.4%** | 2010 FG81, unchanged |

🚨  **THE WINNER COLUMN WAS WRONG IN ALL FOUR ROWS UNTIL 2026-09-14, AND IT WAS
WRONG THE SAME WAY EACH TIME: IT NAMED `df.iloc[0]`.** The output frame is
SORTED BY `profit_usd` and the project ranks on `total_cost_usd /
gross_value_usd`, so the first row of the file is the cheapest-to-fly mission
and not the objective winner. It reported `2025 SV5 -> 701967`, `2017 VC38`,
`2014 WC23` and `735549 -> 2014 WC23`, which are exactly the profit-sorted
first rows of the eight archived cells. Re-extracted from
`.verify/baseline-1.21.2/` and `.verify/baseline-1.22.0/` with
`run_cell.py`'s own filter (`_obj > 0`, `nsmallest(1, "_obj")`): the ratios
were right and every designation was not.

✅  **The correction changes what the table SAYS, not only what it prints: the
winner does not move in any of the four cells.** The four defaults are worth
51-65% of the objective and re-rank nothing at the top, which is
[the winner moved and the population did not](#the-2026-09-campaign-population-detail)
arriving inverted -- the level moved and the winner did not. A table whose
winner column was read off the wrong row could not have said so.

⚠️  **`campaign/run_cell.py` is not affected and neither is any campaign
table.** It has always used `ok.nsmallest(1, "_obj").iloc[0]`; this was a
hand-extraction written for one release note, which is precisely the kind of
one-off reader this file keeps catching. `20.5354x` above was a rounding slip
in the same table for the same cell v1.21.2's own note records as `20.5353x`;
the archived value is `20.535349`.

⚠️  **These are 155- and 65-row sample cells and are NOT the headline matrix.**
They are the four cells `verify.py` runs, which is why every release in this
file is argued on them. The full-catalog 28-cell matrix in README is a v1.21.2
measurement and stays one until somebody pays the 63 hours to re-run it.

### The two mass columns, on real rows

`unsold_payload_kg` goes to **zero on every cell** and `surplus_payload_kg`
picks the mass up, which is the exclusivity `verify.py` check 7 now asserts:

| cell | unsold rows, v1.21.2 | surplus rows, v1.22.0 | clearing min |
|---|---|---|---|
| raw, N = 1 | 0 | 1 (max 7,890 kg) | 1.0000 -> 0.9741 |
| raw, searched | **57** | **31** (max 30,275 kg) | 0.9235 -> 0.8806 |
| benef, N = 1 | 0 | 0 | 1.0000 -> 1.0000 |
| benef + searched | 3 | 1 (max 252 kg) | 0.9698 -> 0.9493 |

🚨  **57 ROWS PAST A CEILING BECOMES 31, AND THE CLEARING FRACTION GETS WORSE
RATHER THAN BETTER.** Both look backwards and both are the ladder answering.
Fewer rows end up past a ceiling because the fleet search picks a different
programme for many of them; and the rows that do sit past one accept a LOWER
clearing fraction, because a discounted kilogram is worth half and the
programme that maximises the objective is now willing to sell more of them.
**A clearing fraction is a property of the programme the search chose, not a
measure of how hard the ceiling is biting** -- which is
[a diagnostic describes the WINNER](LESSONS.md#a-diagnostic-describes-the-winner-not-the-search-that-produced-it)
arriving in the column that lesson was first written about.

### Which flag did what

One flag at a time, all on the NEW build so the code is held fixed and only the
config moves, from the all-four-restored baseline that is proven bit-identical
to v1.21.2 above:

| | raw, N = 1 | benef + searched |
|---|---|---|
| v1.21.2 (all four restored) | 25.7233x | 8.9005x |
| cost of capital OFF | 14.8654x (**-42.2%**) | 4.2974x (**-51.7%**) |
| reliability OFF | 17.4914x (**-32.0%**) | 6.4340x (**-27.7%**) |
| learning curve OFF | 25.7233x (**+0.0%**) | 11.9493x (**+34.3%**) |
| surplus sells at half | 25.3377x (-1.5%) | 8.7454x (-1.7%) |
| **v1.22.0 (all four)** | **9.7517x (-62.1%)** | **4.3224x (-51.4%)** |

🚨  **THE COST OF CAPITAL IS THE LARGEST SINGLE TERM IN THE RELEASE, AND IT IS
LARGER THAN THE MODEL CHANGE BY A FACTOR OF THIRTY.** Removing a 10% discount
rate is worth 42-52%; selling the surplus at half price instead of abandoning
it is worth 1.5-1.7%. That ordering is worth internalising before reading any
of this release's headline numbers as a statement about markets: **three
quarters of the move is financial framing, not economics of the ceiling.**

🚨  **THE LEARNING CURVE RUNS THE OTHER WAY, AND IS EXACTLY INERT AT N = 1.**
Turning it off makes the searched cell **34.3% WORSE**, because the curve was a
discount on recurring hardware, and it moves the N = 1 cell by **0.000%**,
which is the claim its own config comment makes -- the cumulative average at
one unit is the first-unit cost by definition. So a flag that is free at N = 1
is the third-largest term once a programme is being searched, and it is the
only one of the four that a reader would guess the sign of wrongly.

⚠️  **The four do not compose, and this is the fifth time this project has
scored the forbidden arithmetic.** Summing the four single-flag deltas on the
default cell gives -46.8% against a measured **-51.4%**, so compounding
understates by about a tenth -- the same direction, and about a quarter of the
magnitude, that the v1.17.x line's compounding error had. **Quote the measured
combination, not a product of the parts.**

### Runtime: NOT measured, and the reason is worth more than the number

ℹ️  **One full-catalog cell has been run since, on 2026-09-16, and it is a wall clock rather than a ratio**; see
[the full-catalog cislunar 2x2 at these defaults](#the-full-catalog-cislunar-2x2-at-these-defaults-2026-09-16).
Nothing below is superseded by it: the objection is to the RATIO, and one cell measured
five days after another in a separate session cannot supply one.

🚨  **A FIRST PASS PUT THE NEW DEFAULTS AT 1.41-2.01x THE RUNTIME OF v1.21.2,
AND THAT TABLE WAS WRONG.** The decomposition above re-ran the identical
all-four-restored raw cell later in the same session and measured **68 s
against the 42 s** the first pass had recorded for it, and the all-four-NEW raw
cell at **32 s against 49 s**. So the same configuration varied by 1.6x on this
host while the "measurement" it fed varied by 1.4x, in the same direction as
the session clock rather than with the build.

**What was actually measured is that this host cannot resolve a 1.4x runtime
ratio on a 155-row cell**, which is the honest finding and the reason no
runtime table is published here. There is a real cost in the release -- the
tiered walk builds and sorts a 2N item list per bound rung, where the wall
walked N items in the cached order -- and it has not been isolated from the
noise. ⚠️  Anyone re-measuring it should interleave the two builds inside ONE
process the way calc v1.17.4 and v1.17.6 did, and should expect the tiered path
to cost nothing at all on rungs where no ceiling binds, which is most of them.

⚠️  `MEASURED_CELL_SECONDS` is **unchanged** and still holds the v1.17.7
full-catalog figures, so every banner deriving a cost ratio from it is quoting
a v1.17.7 measurement of a model two releases old. Re-measuring that is a
26-hour job and nobody has done it for this release. THE SAMPLING RULE covers
ratios as well as wall clocks, and now covers one more thing: **a ratio taken
across a session is a measurement of the session.**

### The cells, for the next release to compare against

`py verify.py baseline --tag 1.22.0`, cislunar, at this release's defaults.
These are `verify.py`'s own canonical hashes -- the whole frame less
`pipeline_version` and `catalog_date`, CRLF-pinned -- and unlike the four in
the acceptance test above they ARE the form every other hash in this file
takes:

| cell | rows | hash |
|---|---|---|
| raw | 155 | `f6c52720c5b886eb` |
| raw + search | 155 | `39172396cc26cbc7` |
| benef | 65 | `a90b6bdd12db585e` |
| benef + search | 65 | `af407f7e2376bb7c` |

⚠️  **They are not comparable with any hash committed before this release**,
and not because a number moved: the frame carries `surplus_payload_kg` now, so
it is a column wider. That is the whole content of the warning above, in the
one place a future reader is most likely to reach for a hash and diff it.

### Invariants

`py verify.py check --tag 1.22.0`, the FULL set rather than the five-minute
loop, **ALL CHECKS PASSED**. Two of the seven are worth naming, because this is
the kind of release that could have broken them:

- **check 2, pre-filter on vs off**: 143/143 identical, hashes matching, all
  four cells. The pruner and the solver are two statements of one algebra, and
  a REVENUE change has no business moving a FEASIBILITY test -- ceilings bound
  what a load may sell, not what the rig digs or the hull carries. This is the
  evidence that they did not.
- **check 3, serial vs 8 workers**: hashes match on both searched cells. It
  matters here because the tiered walk adds per-call MUTABLE state (the tier
  ledger, and the tier list itself), and mutable state is the shape that
  diverges across processes.

⚠️  It was run AFTER the release was committed rather than before, which is the
wrong way round: this file's own instructions say to iterate with
`--skip prune parallel` and run the full set once before committing. Nothing
came of it, and that is luck rather than method.

The rest, which `py verify.py invariants` also reports on its own:

- **mass ledger** `0.000000000 kg` on all four cells
- **never-worse** zero exceptions on all three pairings: `benef <= raw` 155
  pairs, max 1.000000, 10 declined, median **+52.0%**; both search pairings
  max 0.869940, median +39.8%
- **Stage 2 tables** identical, 31 rows recomputed at cislunar; **5/5 payload
  phases resolve to a market**
- **check 7, the one this release could have broken**: a ceiling still only
  ever COSTS you. `cap beat unbounded on 0` rows in both searched cells, max
  ratio **1.000000000**, with the ceiling binding on 31 raw and 13
  beneficiated rows. Selling the surplus at a discount raises revenue toward
  the unbounded case and must never pass it, and it does not.
- **the knapsack** proved separately, off the pipeline: 150 random instances
  against an integer DP that enumerates every split of every phase between its
  two tiers and shares no code with the walk; 400 proving `caps=None` and 400
  proving `surplus_price_fraction = 0.0` each reproduce an independently
  written greedy bit for bit; 300 proving the value is monotone in the fraction
  and equals the UNCAPPED load at 1.0
- **the out-of-range guard**: `surplus_price_fraction` above 1.0 would make the
  ceiling PAY rather than cost, because the discounted tier would sort ahead of
  the full-price one and draw the allowance. Measured at 1.5: a load worth
  900,000 uncapped priced at 945,000 capped. Refused at run level and clamped
  in the resolver

🚨  **AND CHECK 7's NEW EXCLUSIVITY TEST FAILED ON ITS FIRST RUN, ON 2 OF 158
ROWS, AND THE MODEL WAS RIGHT.** The claim is that `unsold_payload_kg` and
`surplus_payload_kg` are never both positive. Measured, those two rows carry
**3.638e-12 kg of "unsold" against a 24-tonne payload: 1.5e-16 relative, one
ULP.** On the beneficiated path `unsold` is a DIFFERENCE OF TWO SUMS -- the
uncapped load's mass less the capped load's -- and with the surplus tier on
those two are mathematically equal, because the allowance splits one phase's
take across two tiers and `(x - a) + a` is not always `x`.

✅  **Fixed in the CHECK, with a milligram floor, not in the cascade.** That is
the precedent check 7 already set for its clearing bound, which tolerates
`1.0000000000000002` for the same reason; **a comparator stricter than the
artefact it compares reports failures that do not exist**, and an epsilon
inside the cost cascade to silence a checker is not something this project
does. The floor is six orders of magnitude above the residue and far below any
mass the model can mean.

### The full-catalog cislunar 2x2 at these defaults (2026-09-16)

The subsection above says no runtime table is published for this release and
that `MEASURED_CELL_SECONDS` still holds v1.17.7 figures. This is the cell that
closes the first half of that gap and deliberately does not close the second.

**All four cislunar cells, every row of the 1,555,667-row catalog, 12 workers,
calc `1.22.0` at its own defaults, 18,586 s in total.** Stages 1-3 were not
run; the live Stage 2 catalog was verified byte-identical to
`campaign/stage2/mineral_value_catalog.cislunar.csv` before launch, so the
2026-09-09 price epoch is the one the 28-cell campaign used.

⚠️  **The four are ONE construction, deliberately.** Every cell was run as
`--preset full` with the two axes laid on top, because `resolve()` applies the
preset first and explicit flags after it. `campaign/run_cell.py` would have used
the default preset plus overrides, which leaves `jpl_limit` differing between
cells; Stage 4 never reads it, so it cannot move a number, but it would make
the 2x2 four constructions rather than one, and comparability across the square
is the whole reason for running it.

| cell | best | evaluable | wall |
|---|---|---|---|
| raw, N = 1 | **5.3483x** | 650,921 | 735 s |
| raw, searched | **3.9218x** | 650,921 | 1,439 s |
| beneficiated, N = 1 | **4.5298x** | 660,253 | 4,737 s |
| **beneficiated + searched** (default) | **3.1822x** | 660,253 | 11,676 s |

The default cell is the one measured first and described in detail below; the
other three landed on the same day.

| | v1.21.2 (the campaign) | **v1.22.0 (this run)** |
|---|---|---|
| cost / revenue | 6.6622x | **3.1822x** |
| winner | 2021 CX5 (D) | 2021 CX5 (D) |
| vehicle / propellant | New Glenn / argon | New Glenn / **iodine** |
| payload | 34,573 kg | **62,283 kg** |
| programme | N = 35 | **N = 18**, 6 ships x 3 campaigns |
| evaluable rows | 660,253 | **660,253** |
| wall clock | 9,878 s | **11,676 s** |

⚠️  **The archive is `cislunar__benef__search-on__calc-1.22.0.csv.gz`,
NOT the campaign's own name.** `campaign/run_cell.py` would have written
`cislunar__benef__search-on.csv.gz`, which is the v1.21.2 artifact that
`population.py`, `analyse.py` and `worked_calculation.py` all read, is 377 MB,
is gitignored and has no backup. A calc-suffixed name is invisible to both
readers because each builds an exact filename rather than globbing, which is
what makes a second measurement of one cell safe to keep on disk at all.

#### The evaluable set did not move, and that is the invariant

**660,253 rows in both builds**, identical. Which rows are evaluable falls out
of the mass cascade, and no price, flag or N enters it. This release put a
second price tier inside the payload knapsack, so the one thing it could have
broken is the `caps=None` guard that keeps ceilings out of the SIZING path; an
evaluable count that moved by a single row would have been that. It did not.

#### The capped-sample decomposition scored, and it was right

The release note above puts the four flags at **2.1x on the default cell**,
measured on a capped cislunar sample. On the full catalog the winner moves
6.6622x to 3.1822x, a factor of **2.094x**.

✅  **That is a data point ON THE SAMPLING RULE rather than against it, and
the distinction is the one the rule already draws.** What has failed four times
is extrapolating a stride sample's WALL CLOCK or cost RATIO to a full catalog.
What held here is a sample's estimate of a MODEL ratio over identical rows,
which is the narrow kind, the same kind that put calc v1.15.0's beneficiated
cell inside its projected band. **Do not read it as permission to project a
runtime from a sample.**

#### 251 rows got worse, and they are all at the ladder's top rung

The four flips are not uniformly an improvement. Paired row by row against the
archived v1.21.2 cell, **660,002 rows improve, 251 (0.04%) regress**, worst
**1.2606x**, and the population median improvement is **57.54%** on the
committed `median(1 - r)` convention.

🚨  **Every one of the 251 sits at N = 320 in BOTH builds, and NONE of them
was ceiling-bound**, against 30.27% of the population in v1.21.2. N = 320 is
`max_fleet_ships` 64 times a five-trip rig, i.e. the ladder's top rung. So the
gain that carries this release, selling the surplus, is worth exactly zero to
them, while withdrawing the learning curve takes away the largest Wright's-law
discount on the ladder. They are the rows where one flip bites and the other
three cannot.

⚠️  It costs nothing: their cost/revenue ratios run **678x to 1,418x**,
three orders of magnitude off the winner, which is the same population this
file already describes as sitting at the ladder's top because no finite market
bounds them. **It is still worth knowing that a release argued as a 2x
improvement makes a named set of rows worse**, and that the set is identifiable
from one column.

#### What moved structurally

| | v1.21.2 | v1.22.0 |
|---|---|---|
| rows a ceiling binds | 30.27% | **6.53%** |
| minimum clearing fraction | 0.679429 | 0.839715 |
| `W < trips` | 22.14% | **3.51%** |
| `W > trips` | 0 | 0 |
| fleet median | 6 | 4 |
| N median | 30 | 20 |
| programme span median | 13.82 yr | 15.18 yr |
| concentration ratio median | 7.4074 | 7.4074 |

🚨  **PROGRAMMES TAKE THE RIG'S LAST TRIPS BACK.** calc v1.21.0's signature
population finding was that programmes decline the rig's final campaigns once a
hard wall refuses the sale, and at this cell it ran 22.14%. Selling that
campaign's load at half price is enough to make it worth flying again:
**3.51%**. The mechanism is not new and the direction is the whole point: a
wall that refuses a sale and a wall that discounts it are different walls.

⚠️  **The propellant and vehicle shares move with it, and one reverses a
documented lead.** Xenon goes 38.99% to **55.30%** of rows and iodine 36.24% to
**20.70%**, so iodine's near-lead at cislunar is not merely lost but inverted,
by 34.6 points. New Glenn falls 32.53% to **16.05%** and Falcon Heavy rises
40.02% to **54.08%**. Both follow the same cause: iodine's advantage and New
Glenn's are effects of programme SCALE and of a ceiling that punishes volume,
and N fell from 30 to 20 while the ceiling stopped refusing anything.

#### The exclusivity test, on 660,253 rows instead of 158

The invariants section above records check 7's new exclusivity test failing on
**2 of 158 rows** at 3.638e-12 kg, and being fixed with a milligram floor. The
full population is the stronger statement of the same thing:

| at check 7's threshold, 660,253 rows | |
|---|---|
| `unsold` and `surplus` both above 1e-6 kg | **0** |
| `unsold` above 1e-6 kg anywhere | **0** |
| `saturation_multiplier` not equal to 1.0 | **0** |
| clearing outside [0, 1] | **0** |
| either column negative, or over the payload | **0** |

⚠️  **A bare positive test instead of the floor reports 1,769
violations**, at a maximum of **1.455e-11 kg against payloads in the tens of
tonnes, 1.8e-16 relative.** That is one ULP and it is the same residue, three
orders of magnitude more often because there are four thousand times as many
rows. The floor is not a convenience; without it this cell reports a
four-figure failure count for a model that is exactly right.

#### The winner is bound by a ceiling and sells no surplus at all

`market_clearing_fraction` 0.983516, `surplus_payload_kg` **0.0**,
`unsold_payload_kg` 0.0. Those look inconsistent and are not, and the generated
document derives the reason: gross value **$582.66M unbounded against $573.05M
after the ceilings**, with 0.0 kg discounted.

The tiered walk records surplus only when a phase's DISCOUNTED tier is actually
drawn. A ceiling can clip the dearest phase's full-price tier, the hold then
refills with cheaper material at full price, and the walk never reaches the
discounted tier before the hold is full. Value falls below 1.0; no mass is sold
at a discount. **10,757 rows are bound with zero surplus, 25.0% of all bound
rows**, so this is a quarter of the bound population rather than a quirk of one
body. Across the cell the discounted tier does fire: **32,349 rows (4.90%)
carry surplus, 23.0 kt of it.**

✅  **This is the reason the two columns exist rather than one.** A single
"mass over the ceiling" column would read 0.0 here and be taken to mean no
ceiling bound the winner, which is false.

#### Runtime: a number, and not a ratio

**11,676.4 s (3.24 h)**, 12 workers, against the 9,878 s this cell measured on
v1.21.2 on 2026-09-11.

🚨  **DO NOT QUOTE 1.18x.** The two runs are five days apart in separate
sessions, and the subsection above is this release's own finding that **a ratio
taken across a session is a measurement of the session**: the same host moved
1.6x on an identical configuration while the release's first runtime table was
reading 1.4x off it. The wall clock is a fact about this run. The ratio is not
a measurement, and isolating the tiered walk's real cost still needs the
interleaved construction calc v1.17.4 and v1.17.6 used.

⚠️  `MEASURED_CELL_SECONDS` was therefore **left unchanged by the run that
measured this cell**, and deliberately: it holds four cells measured as a set,
and replacing one of them with a figure from a different release would make
the dict internally incomparable, which is exactly what it was rebuilt to
prevent.

✅  **THAT OBJECTION DISSOLVED THE MOMENT THE OTHER THREE LANDED, AND THE DICT
MOVED ON 2026-09-16**; see
[the runtime constant follows the release now](#the-runtime-constant-follows-the-release-now-2026-09-16).
The reason to wait was never that one release is better than another, it was
that a dict half at one release and half at the next is a set nobody can take
a ratio inside. Four cells at one release is a set again.

#### The whole square against v1.21.2

Every cell reproduces its campaign counterpart's evaluable count exactly, and
no cell's winner is worse:

| cell | v1.21.2 | v1.22.0 | factor | median improvement | rows worse |
|---|---|---|---|---|---|
| raw, N = 1 | 15.3937x | 5.3483x | **2.878x** | +61.24% | **0** |
| raw, searched | 9.5435x | 3.9218x | **2.433x** | +54.61% | 168 |
| benef, N = 1 | 14.1071x | 4.5298x | **3.114x** | +66.38% | **0** |
| benef, searched | 6.6622x | 3.1822x | **2.094x** | +57.54% | 251 |

🚨  **THE REGRESSIONS ARE CONFINED TO THE SEARCHED CELLS, AND THAT PROVES
THE MECHANISM RATHER THAN MERELY AGREEING WITH IT.** The single-cell note above
argued from the 251 rows' position on the ladder that the cause is the learning
curve's withdrawal. The learning curve is **exactly inert at N = 1**, so if
that reading is right the N = 1 cells must carry ZERO regressions. They do:
**0 of 650,921 and 0 of 660,253**, against 168 and 251 in the searched cells.
A hypothesis about a programme-scale term, checked on the cells where no
programme exists, is a much stronger test than the ladder position it was
formed from.

⚠️  **The capped-sample projection was good on the default cell and
noticeably worse on raw ore.** The release note projects **2.6x on raw and 2.1x
on the default cell**. Measured: **2.878x** and **2.094x**, so the default
cell lands within 0.3% and the raw figure is **10.7% low**. The raw number is
the one a reader reaches for when rescaling an older raw cell, which is the
worse of the two to be wrong about.

✅  **Both N = 1 cells share a maximum r of 0.5863**, i.e. even the
least-improved row of either improves by 41.4%, and the bound is identical
across ore states. At N = 1 three of the four flips are pure removals of a
charge and the fourth is inert, so the floor on how little they can help is a
property of the cost cascade rather than of the ore.

#### Invariants on the full population

`campaign/analyse.py`'s own `never_worse`, `mass_ledger` and
`programme_invariants`, called on these four frames rather than restated:

| pairing | pairs | max r | worse | declined | median |
|---|---|---|---|---|---|
| benef <= raw, search OFF | 650,921 | 1.000000 | **0** | 56,707 | +51.6% |
| benef <= raw, search ON | 650,921 | 1.000000 | **0** | 80,528 | +47.7% |
| search ON <= OFF, raw | 650,921 | 1.000000 | **0** | 4 | +39.3% |
| search ON <= OFF, benef | 660,253 | 0.997496 | **0** | 0 | +39.0% |

🚨  **THIS IS THE CHECK THIS RELEASE MOST NEEDED AND HAD ONLY EVER HAD ON
155 ROWS.** Selling the surplus at a discount RAISES revenue toward the
unbounded case, and the whole argument of check 7 is that it must never pass
it. Four pairings, **zero exceptions on roughly 650,000 paired rows each**, is
the population-scale statement of that, and it is what the 2x2 buys beyond four
more headline numbers.

- **mass ledger**: `max |error| 0.000000000 kg` on all four cells
- **programme structure**: `N = F x W` on every row of both searched cells, and
  `W > trips` never
- **market columns** at check 7's thresholds: clean on all four cells, and
  `unsold_payload_kg` above a milligram is **0 rows in the whole square**

#### A ceiling is nearly inert without the search

| cell | rows a ceiling binds | rows selling surplus |
|---|---|---|
| raw, N = 1 | 0.32% | 2,110 |
| raw, searched | **15.68%** | 102,079 |
| benef, N = 1 | 0.02% | 114 |
| benef, searched | 6.53% | 32,349 |

✅  **A capacity ceiling is an ANNUAL allowance, so a single delivery barely
reaches one**: 0.02% of beneficiated rows at N = 1 against 6.53% searched, and
0.32% against 15.68% on raw ore. The market model is very nearly inert on a
single-mission run, which is worth knowing before attributing anything in an
N = 1 cell to it.

⚠️  **And beneficiation RELIEVES the ceiling on the searched cells**,
15.68% to 6.53%, because concentrating is exactly the way to sell the same
value in fewer kilograms. That is the same direction the 28-cell campaign
reports at every destination except `cislunar`, which under a hard wall was the
exception; under a discounted surplus it is not.

#### Programme structure, and the rig's last trips

| | v1.21.2 | v1.22.0 |
|---|---|---|
| `W < trips`, raw searched | 20.86% | **8.131%** |
| `W < trips`, benef searched | 22.14% | **3.509%** |
| fleet median, raw / benef | 3 / 6 | **2 / 4** |
| N median, raw / benef | 12 / 30 | **10 / 20** |

🚨  **THE RIG'S LAST TRIPS COME BACK ON BOTH SEARCHED CELLS, AND THE THREE
POINTS NOW MAKE A SEQUENCE.** On the 2026-08 `elasticity` campaign `W < trips`
ran **0.319%** at cislunar raw searched; calc v1.21.0's hard wall took it to
**20.86%**; selling that campaign's load at half price brings it back to
**8.131%**. A demand curve always permitted the sale at a worse price, a wall
refused it outright, and a discount is between the two -- so the diagnostic
lands between the two, which is the behaviour a reader should expect and is
better evidence than either endpoint alone.

#### What this does NOT settle

⚠️  **One destination of seven.** The other six are untouched, so the
28-cell matrix stands as the only seven-destination measurement and every claim
it carries is still a v1.21.2 claim. The two destinations whose ORDERING
against cislunar is close, `mars_orbit` at 11% on the default cell, cannot be
re-ranked from this square.

⚠️  **`MEASURED_CELL_SECONDS` was still unchanged here, and the argument for
leaving it was about the DICT rather than about the numbers.** A complete
cislunar 2x2 at v1.22.0 looks like exactly what that dict holds. But it was the
cislunar ROW of `MEASURED_DEST_SECONDS`, whose other six rows are v1.21.2, and
`dest_cost_span()` computes a span ACROSS destinations; a single row from
another release would make that span a measurement of a release difference
wearing a destination's name. Re-measure all seven or none.

🚨  **THAT ARGUMENT WAS RIGHT AND ITS PREMISE WAS OPTIONAL, WHICH IS THE PART
WORTH KEEPING.** The two dicts were one object, so every use inherited the
constraint of the strictest use. Splitting them satisfies both readers at once
and neither has to compromise: see
[the runtime constant follows the release now](#the-runtime-constant-follows-the-release-now-2026-09-16).
**When a shared definition forces a choice between two correct requirements,
check whether it is one measurement or two before conceding to either.**

✅  **The worked calculation was regenerated against this row** and
reproduces it: **88 derived quantities, 87 bit-exact, 1 within 1e-12, 0
differing**, worst 6.795e-16 relative on `diameter_km`. It reads all four of
this release's flags off the row rather than the live config, which is the
reader-side fix this release's own notes describe, exercised here for the first
time on a full-catalog winner.

### The population at these defaults, re-derived (2026-09-16)

The 2x2 above reported the winner, the invariants and a handful of structural
moves. This is the rest: every per-cell table the docs carry, re-derived at
cislunar from the four archived cells by `campaign/population.py --tag
calc-1.22.0`. **One read, no re-run** -- which is the lesson CLAUDE.md already
teaches about re-reading a cell, taken on the day rather than three days later.

⚠️  **It reaches ONE destination of seven.** Every table in CLAUDE.md that
these rows appear in stays a `1.21.2` seven-destination measurement, and a
cislunar column measured at a later release is not a scale factor for the six
beside it.

#### What the tooling needed, and what it deliberately still refuses

`population.py` and `analyse.py` both compose an exact cell filename, which is
what makes a calc-suffixed archive invisible to them and therefore safe to keep
on disk. Reading one needed an option, and the option is a `--tag` SUFFIX
rather than a glob, so the property survives: a tag still builds one name per
cell, and a tag with no archive behind it yields nothing rather than falling
back to the campaign's cell and answering a question nobody asked.

#### The programme calendar charge is inert on 650,000 rows

`calendar_mult_median` **1.3190 to 1.0000** on the raw searched cell and
**1.4026 to 1.0000** on the beneficiated one.

✅  **That is a documented PREDICTION confirmed on a full population rather
than a new finding.** `apply_wacc_compounding` is off since v1.22.0, and
`model_programme_calendar` is left True with a note saying its multipliers are
exactly 1.0 at a zero rate, so the term still says the right thing the moment
there is a rate. It had never been checked on more than the winner. It is now,
on every searched row of both cells, and **the median is exactly 1.0**.

#### The calendar bound takes the majority of beneficiated rigs

Which bound retires the rig, cycle / calendar, cislunar:

| cell | v1.21.2 | v1.22.0 |
|---|---|---|
| raw, N = 1 | 95.97 / 4.03 | 95.69 / 4.31 |
| raw, searched | 97.51 / 2.49 | 98.17 / 1.83 |
| **beneficiated, N = 1** | 57.51 / 42.49 | **47.84 / 52.16** |
| beneficiated, searched | 75.98 / 24.02 | **58.45 / 41.55** |

🚨  **THE BENEFICIATED N = 1 CELL CROSSES 50%**, so at these defaults the
CALENDAR retires the majority of cislunar rigs on that cell where the cycle
bound did before. CLAUDE.md records "the cycle bound retires almost every rig"
as already wrong three ways; this is a fourth, at the project's best-case
destination, and it takes no change to the rig model -- the cadence lengthens
(2.100 to **2.617 yr** beneficiated at N = 1) and a longer stay is what spends
a service life.

#### The beneficiated inversion gets stronger

What sets the pace, window / dig: beneficiated N = 1 goes **34.34 / 65.66** to
**26.16 / 73.84**, so the dig sets the pace on three rows in four. Raw is
unmoved at 91.70 / 8.30. The inversion CLAUDE.md records as universal across
all seven destinations is not merely intact here, it is wider.

#### Programmes take the rig's last trips back, on the raw cell too

| | v1.21.2 | v1.22.0 |
|---|---|---|
| `W < trips`, raw searched | 20.86% | **8.13%** |
| `W < trips`, beneficiated searched | 22.14% | **3.51%** |
| fleet median, raw / benef searched | 3 / 6 | **2 / 4** |
| N median, raw / benef searched | 12 / 30 | **10 / 20** |
| programme span median, benef searched | 13.82 yr | **15.18 yr** |

The beneficiated figure was already in the section above; the raw one is new
and moves the same way for the same reason. **Smaller programmes, run longer.**

#### Every ceiling diagnostic loosens, and one column retires by construction

| | v1.21.2 | v1.22.0 |
|---|---|---|
| rows a ceiling binds, raw searched | 30.07% | **15.68%** |
| rows a ceiling binds, benef searched | 30.27% | **6.53%** |
| minimum clearing, raw searched | 0.578190 | **0.772791** |
| minimum clearing, benef searched | 0.679429 | **0.839715** |
| unsold rows, all four cells | 1,458 / 195,723 / 273 / 64,759 | **0 / 0 / 0 / 0** |

⚠️  **Those four zeros are the honest count and a bare `> 0` test reports
1,891 on the beneficiated searched cell.** See below; the column is residue,
not mass.

#### FEEP climbs a long way and still does not win

Best `replicated`-scaling mission per cell, rank and margin against the winner:

| cell | v1.21.2 | v1.22.0 |
|---|---|---|
| raw, N = 1 | 54 (1.43x) | **11 (1.36x)** |
| raw, searched | 365 (1.95x) | **18 (1.40x)** |
| beneficiated, N = 1 | 147 (1.52x) | **33 (1.37x)** |
| beneficiated, searched | 2,202 (1.92x) | **321 (1.53x)** |

**Zero wins at cislunar on any setting**, and every survivor is still FEEP, so
the standing claim holds. What moves is how close it comes: **2014 UV210 takes
three of the four cells** where v1.21.2 had four different bodies, and the
worst margin narrows from 1.92x to 1.53x.

🚨  **AND ONE MAGNITUDE IN CLAUDE.md IS RELEASE-SPECIFIC.** It records that the
programme search pushes FEEP down the ranking "by a factor of 7 at `cislunar`".
At these defaults it is 11 to 18, a factor of **1.6**. The DIRECTION survives;
the factor was a `1.21.2` number and reads as a property of the model.

⚠️  **The survivor COUNT moves both ways and still proves nothing**: 93 to 104
raw at N = 1, and 76 to **10** raw searched. CLAUDE.md's rule that survival was
never the test is the reason this is a footnote rather than a finding.

#### Far fewer bodies decline to concentrate

`campaign/analyse.py --tag=calc-1.22.0 cislunar` runs the committed invariants
over the same four cells, and every one holds: **never-worse on all four
pairings with zero exceptions**, the mass ledger at `max |error| 0.000000000
kg` on 2.6 million rows, and `N = F x W` on every row of both searched cells
with `W > trips` never. Its `W < trips` figures are **8.131% and 3.509%**,
which reproduce `population.py`'s to three decimals from a separate read --
two tools over one population, which is the overlap this repo builds checks
for.

🚨  **WHAT IS NEW IS THE DECLINE COUNT, AND IT NEARLY HALVES.** Bodies refusing
to concentrate, i.e. falling back on the `beneficiate=False` baseline:

| | v1.21.2 | v1.22.0 |
|---|---|---|
| search OFF | 102,765 (15.79%) | **56,707 (8.71%)** |
| search ON | 102,427 (15.74%) | **80,528 (12.37%)** |

⚠️  **CLAUDE.md records the decline counts as the thing the market model barely
touches** -- "22,972 against 22,781" at `lunar_surface` across the whole
`elasticity` to `capacity_cap` change. Four flags at once move it by a factor
of nearly two at cislunar, so that stability was a property of the market term
rather than of the population.

⚠️  **It is also the one place the two axes disagree.** At v1.21.2 the two
settings were within 0.05 pp of each other; here they are 8.71% against
12.37%, so the programme search now makes a body MORE likely to decline to
concentrate. That is consistent with the rest of this section -- the chosen
programmes are smaller and the ceilings bind on a quarter as many rows -- but
it is a population claim nobody has checked at another destination.

#### Two invariants reproduce exactly

✅  **Aerocapture is 0.00% on all four cells.** Cislunar is airless, nobody
asserts it, and the search declines it.

✅  **ISRU still tracks hydrolox, and more tightly than before**: the gap is
**+0.000461 / +0.000461 / -0.000151 / +0.000606 pp** across the four cells,
against 0.0014 to 0.0068 pp at v1.21.2. The residual still runs both ways.

#### The unsold column was counted with a bare positive test

🚨  **`campaign/population.py` COUNTED `unsold_payload_kg > 0` AND THE
BENEFICIATED PATH LEAVES FLOAT RESIDUE THERE.** calc forms that column as
`sum(payload_mix.values())` minus the knapsack's `loaded_kg`, where `loaded_kg`
is an accumulated `payload_kg - remaining`: two associations of one quantity,
so a hold the ceilings did not shrink comes out as **1.455e-11 kg** rather than
zero.

Six committed figures in CLAUDE.md's ceiling table were high as a result, and
`verify.py` check 7 had already met this residue and taken a milligram floor
for it -- so this is the repo's standing failure of fixing one half of a defect
class:

| beneficiated searched cell | was | is |
|---|---|---|
| `mars_surface` | 6,977 | **6,136** (-12.1%) |
| `leo` | 34,996 | **33,642** (-3.9%) |
| `mars_orbit` | 72,003 | **69,432** (-3.6%) |
| `geo` | 67,293 | **66,605** (-1.0%) |
| `lunar_surface` | 25,803 | **25,546** (-1.0%) |
| `cislunar` | 65,373 | **64,759** (-0.9%) |

✅  **The raw column was always right**, because the raw path accumulates
`unsold` directly rather than subtracting two sums. Re-deriving all 28 cells
with the floor moved `unsold_rows` and **nothing else**: 9 values across 28
JSON files, every other statistic bit-identical, which is what says the fix is
confined to what it should touch.

#### The same bare test was a real defect in the document generator

🚨  **`campaign/worked_calculation.py` INFERRED "THIS RUN HARD-WALLED" FROM
`unsold_payload_kg > 0.0`**, which is the one line deciding whether a whole
derivation prices the surplus as abandoned or sold at a discount.

The tempting reading is that residue is harmless because a row with residue
sold no surplus. **Measured, it is the opposite: 1,769 of the 1,891 residue
rows carry a genuine surplus above a milligram**, and all 1,891 are
ceiling-bound. So those rows were read exactly backwards, and this is the
flipped-default failure that file already documents arriving from the other
side.

⚠️  **The check at the end catches it, which is an argument for the compared
column set rather than for leaving it.** Proved on `2021 VW5`, one of the
1,769: before the fix the derivation reports that it disagrees with the model;
after it, **88 quantities, 86 bit-exact, 2 within 1e-12, 0 DIFFER**.

✅  **And the residue column itself is bit-exact now, by matching the model's
association rather than by tolerating a difference.** The derivation subtracted
two quantities it had both computed as `payload - remaining`, which cancels to
exactly 0.0; calc subtracts a `sum()` from an accumulator. Taking the sum on
the free side is the `y * 365.25 * 24.0` lesson again: one rounding is not more
accurate than two, it is a different number, and the one that matters is the
model's. ⚠️  Note what a relative comparator does with the difference -- 0.0
against 1.455e-11 is a relative error of **1.0**, a 100% disagreement over one
ULP -- which is why this had to be fixed at the arithmetic rather than with a
tolerance.

### The runtime constant follows the release now (2026-09-16)

The section above measured all four cislunar cells at v1.22.0 and deliberately
left `MEASURED_CELL_SECONDS` alone, for a reason that was about the dict rather
than the numbers: it WAS the cislunar row of `MEASURED_DEST_SECONDS`, so moving
it would have put one release's row inside a seven-row table that
`dest_cost_span()` takes ratios across. This is the change that removes the
premise instead of conceding to it.

🚨  **THE BANNER WAS TELLING USERS THAT CONCENTRATING COSTS 3.4x WHILE THE
RELEASE THEY WERE RUNNING MEASURES 8.1x.** That is the exact failure the whole
constant exists to prevent, and it had been reintroduced not by typing a number
but by deriving one from the wrong measurement:

| what the banner prints | calc 1.21.2 (what it said) | calc 1.22.0 (measured) |
|---|---|---|
| beneficiation, with the search on | 3.42x | **8.11x** |
| programme search, on raw ore | 3.05x | **1.96x** |
| both on, against the raw N = 1 cell | 10.43x | **15.89x** |

⚠️  **The cross-release reading of that table is not one measurement, and
neither column is a clean ratio either** -- the campaign cells span 2026-09-11/13
and these 2026-09-16, both across sessions, which is the thing this release's
own notes say cannot be resolved on this host. What is claimed is narrower: the
right column is the best available estimate of the cell somebody is about to
run, measured at the release that will run it.

#### What was split, and what each half is now for

| | holds | is the authority for |
|---|---|---|
| `MEASURED_DEST_SECONDS` | the 2026-09 campaign, seven destinations, calc 1.21.2 | the SPAN across destinations, and README's 28-cell table |
| `MEASURED_CELL_SECONDS` | the four cislunar cells at `MEASURED_CELL_CALC` | the LEVEL of a cell somebody is about to run: both banners, `--help`, the dashboard estimate |

**They are two measurements of one cell, not two copies of one measurement**,
so each keeps its own authority and neither is edited to agree with the other.
`dest_cost_span()` is untouched and still reads the campaign table alone, so
no ratio in this project crosses a release; `expected_cell_seconds()` is the
new accessor for the other question, best-available per destination, and its
docstring refuses to be used for a ratio.

✅  **`measured_cell_provenance()` makes the staleness say so.** When
`MEASURED_CELL_CALC` is behind the running `pipeline_version` every banner and
both `--help` strings grow " (measured at calc X)", and the string is empty on
the common path. This file's rule everywhere else is that a wall clock is only
ever true of the release it names; a banner quoting one without naming a
release was relying on somebody having re-measured.

#### The half of the shape change that does not need a clock

The beneficiated searched cell got **dearer** while three of the four got
cheaper, and a cross-session wall clock cannot establish that on its own.
`programme_options_priced` can: it is a deterministic output, so it compares
across releases the way a wall clock does not.

| searched cell | v1.21.2 | v1.22.0 | |
|---|---|---|---|
| raw, options priced | 26,854,749 | 26,757,376 | -0.4% |
| **beneficiated, options priced** | 27,992,344 | **25,927,278** | **-7.4%** |

Row counts are identical in both (650,921 and 660,253) and so is the median
concentration ratio (1.0000 and 7.4074), so this is the same population doing
the same sweep. **The beneficiated searched cell prices 7.4% FEWER programme
options and still takes longer**, which puts the cost in the price of a rung
rather than in the number of them, and the second market tier v1.22.0 put
inside the payload knapsack is walked per rung.

⚠️  **This is not a runtime table and must not be quoted as one.** It is an
argument about WHERE a cost is, made from counts, because the clock cannot make
it. Isolating the tiered walk's cost still needs the interleaved construction
calc v1.17.4 and v1.17.6 used.

#### The check that replaced the identity

Check 9 used to assert that `MEASURED_CELL_SECONDS` was the cislunar row of
`MEASURED_DEST_SECONDS`. Unpicking the derivation retires that assertion, and
retiring a check to make a change pass is how a guard is lost, so it is
replaced by a stronger one: the four seconds are compared against
`campaign/logs/*.json`, the per-cell status and queue-progress files the run
itself wrote, which are committed and carry `wall_s` and `calc_version`.

**The constant is pinned to the measurement now rather than to a second copy of
one**, which is a thing the identity could never do: two typed dicts agreeing
with each other says nothing about whether either was measured.

⚠️  **A missing log is a FAILURE, not a skip**, because this repo has now found
six checks that could not run and said they passed. Both failure modes were
proved by causing them: a wall clock edited by 676 s names the cell and the
log, and a `MEASURED_CELL_CALC` bumped to a release with no cells behind it
reports that nobody can say where the four numbers came from.

⚠️  **The launcher hours moved with it, cislunar only.** `run.bat`, `run.sh`
and README quote "N h at &lt;destination&gt;" and are typed because shell cannot
import `master`; cislunar goes **2.7 h to 3.2 h** and the other six are
unchanged, because a menu should quote the newest figure each destination has.
Check 9 pins all of them through `expected_cell_seconds`, which is a LEVEL per
row and never a ratio between rows.

#### Two stale figures the same pass found

🚨  **README said `MEASURED_CELL_SECONDS` "is unchanged and still holds the
v1.17.7 set", twice, and it was wrong when it was written.** The dict held the
2026-09 campaign row, one release back, not the one before that. Both copies
went in with the 2x2 and neither was ever true.

⚠️  **`use_beneficiation`'s config comment quoted 4.67x, which is the DASHBOARD
HELP TEXT for that dial**, under a sentence saying both figures come from the
dict. They did not: 4.67x is calc 1.17.7 and the dict derived 3.42x. So the
dashboard told a reader 4.67x, the banner beside it said 3.42x, and the release
running measures 8.11x. Both are de-typed now, and `run_pipeline.py`'s ore
formatter lost a third copy in the same pass. **Deriving one figure in a file
does not make the file derive that figure** -- this project's own lesson, found
again in a file whose comment says numbers must never be typed in it.

## calc v1.21.2

**One market, two allowances. The composition residual and the `silicates`
phase each drew the full silicates ceiling, on 100% of bodies.**

### What v1.21.1 fixed, and the half it left open

v1.21.1 found that `asteroid_phase_table`'s composition residual was priced at
the `silicates` quote and bounded by nothing, and mapped it onto the
`silicates` market with `_PHASE_MARKET_ALIAS`. That was right, and the comment
it shipped with says exactly what was intended:

> Priced as silicates, bounded as silicates, in one place.

It was bounded as silicates in **two** places. Every consumer asked
`phase_market_kg` per PHASE, so `silicates` got the full allowance and
`other (bulk silicate)` got the full allowance again. The alias made the two
share a ceiling in the sense of reading the same number off the table, and not
at all in the sense of spending it once.

### Why it is not a corner

| | |
|---|---|
| bodies carrying BOTH phases | **3,999 of 4,000** sampled (100.0%) |
| the two as a share of the load | **median 0.840**, min 0.440, max 0.940 |
| the cislunar `silicates` ceiling | **15,000 kg/yr**, among the tightest in the table |

So the doubled allowance applied to the dominant mass fraction of essentially
every asteroid, against one of the ceilings most likely to bind. The
demonstration, on a synthetic load at that ceiling over a 3-year window:

```
BENEFICIATED knapsack, silicates ceiling 15,000 kg/yr, window 3 yr
  before   mix {water: 40,500, silicates: 45,000, other (bulk silicate): 34,500}
  after    mix {water: 40,500, silicates: 45,000}
```

79,500 kg of silicate-family material sold into a 45,000 kg market.

### What changed

`phase_market_key()` is new and is the market IDENTITY of a phase, where
`phase_market_kg()` is its size. Both resolve the alias the same way -- a
phase's own Stage 2 row wins, the alias is the fallback -- so the two cannot
disagree about which market a phase is in. Every consumer pools on the key:

| consumer | before | after |
|---|---|---|
| `_capped_sale_value` (raw) | allowance per phase | one allowance per market, drawn down |
| the knapsack `caps` (beneficiated) | keyed by phase | keyed by market, consumed in place |
| the `binds` fast path | tested per phase | tested on the pooled quantity |
| `elasticity` | curve asked per phase | curve asked on the market's total throughput |

⚠️  **`elasticity` moves too, and it has to.** Asking the curve per phase asked
it twice about half the quantity each time, and the curve is convex, so two
half-loads take a smaller haircut than one whole one. Two phases selling into
one market depress it together.

⚠️  **`sale_terms` is a 4-tuple now**, `(kg, price, ceiling, market_key)`. It
has four consumers and all four were updated; the type annotation moved with
it so the next reader is told.

### What did NOT change, and it is the load-bearing one

✅  **`optimal_payload_mix(caps=None)` is bit-identical**, and so is the
`want_phase` short circuit. Both matter more than the headline: `_cargo_water_kg`
calls this from inside the fixed-point power solve, so if `caps=None` ever
stopped being the old walk, **every mass cascade in the model would move**.
Verified rather than argued -- **16,000 randomised comparisons over five
phases, zero differences**, on raw IEEE bit patterns rather than on `==`.

Every new line sits inside `if caps is not None:`. **Stage 2 is not touched and
not re-run**; no `annual_market_kg`, no schema change, no new reference row.

### What it moved

Every cell that moves gets **worse**, which is the only direction a removed
revenue overstatement can go.

| cell | v1.21.1 | v1.21.2 | | rows that moved |
|---|---|---|---|---|
| raw | 24.6804x | **25.7233x** | +4.23% | **1 of 155** |
| raw + search | 18.5707x | **19.7213x** | +6.20% | 94 of 155 |
| beneficiated | 20.5353x | 20.5353x | **hash unchanged** | 0 of 65 |
| beneficiated + search | 8.6861x | **8.9005x** | +2.47% | 9 of 65 |

New baseline: `eac188f956a9fa36` / `99bf5e6e3fd3a012` / `109ce36a07ac6975` /
`c681bc9f32684ea0`. The beneficiated hash is v1.21.1's, unchanged.

✅  **The beneficiated N = 1 cell being bit-identical is the corroboration, not
a let-off.** The knapsack walks in descending price order and the silicate pair
is the cheapest thing in the hold, so at N = 1 the window is long enough that
the pair never reaches its ceiling and pooling one allowance with another
changes nothing. That is the same cell, for the same reason, that v1.21.1's
release note gives for its own fix landing on the raw cells and "not at all on
the beneficiated ones". The defect and its correction agree about where they
live.

🚨  **THE RAW CELL MOVED ON ONE ROW OF 155, AND THAT ROW REPORTS
`market_clearing_fraction = 1.0` IN BOTH BUILDS.** It is the winner, 2017 KJ5,
and what changed is its ARCHITECTURE: New Glenn on xenon at 117,406 kg becomes
Falcon Heavy on iodine at 97,875 kg. No ceiling binds on the mission that won;
the ceiling bound the missions that LOST, and the tighter allowance changed
which one survived.

⚠️  **So `market_clearing_fraction` describes the WINNER, not the search.** A
row can be changed by a ceiling and still report that nothing was left unsold,
because the column is a property of the surviving candidate and the constraint
acted on the ones it beat. Counting rows with `clearing < 1.0` therefore
undercounts the ceiling's influence, and the raw cell is the clean case: **0
rows bound, 1 row changed.** This is the same shape as v1.21.0's warning that a
diagnostic inherits the shape of the term it was written against, arriving from
the other side.

### Three rows got BETTER, and that is the search, not the ceiling

`raw + search` improved on 3 rows of 155 and `benef + search` on 1 of 65, by up
to 3.27%. A tighter constraint improving the answer is the signature of a real
defect, so it was chased rather than filed.

✅  **The revenue model is monotone. Measured: 20,000 randomised fixed-programme
comparisons, pooled revenue LOWER on 10,235, EQUAL on 9,765, HIGHER on ZERO.**
For any fixed programme, pooling can only ever cost you.

**The fleet search is coarse-then-refine, not exhaustive.** A geometric ladder
over F crossed with W, then one refinement pass around the coarse winner's
neighbourhood. Tightening the ceiling moves the coarse winner, so the
refinement explores a DIFFERENT neighbourhood, and it can contain a point the
old walk never visited. The three rows show exactly that fingerprint: identical
vehicle and propellant, `programme_options_priced` 44 -> 41, and `fleet_ships`
falling 6 -> 4, 10 -> 8, 11 -> 8 onto a programme that is cheaper AND sells
marginally more.

🚨  **This is a caveat on check 7's stated invariant and it is not new in this
release.** "Constraining must never improve the answer" is exact for a FIXED
programme and only approximately true for the SEARCHED best, because the best
is the outcome of a non-exhaustive walk. A violation there is evidence about
the ladder, not necessarily about the ceiling, and the way to tell them apart
is the fixed-programme comparison above. Recorded rather than fixed: making the
fleet search exhaustive is a real cost for a few tenths of a percent, and the
branch-and-bound item in CLAUDE.md is the place that question belongs.

### Invariants

- **mass ledger** `0.000000000 kg` on all four cells
- **never-worse** zero exceptions on all three pairings; `benef <= raw` declined
  25 -> 24, median improvement +39.8%
- **Stage 2 tables** identical, 31 rows recomputed at cislunar
- **`caps=None` and `want_phase`** bit-identical, 16,000 randomised comparisons
  on raw IEEE bit patterns
- ceiling bound on `raw + search` 66 -> 57 rows and `benef + search` 17 -> 16;
  it falls because the ladder now turns over BEFORE the binding region rather
  than being driven into it

### It retires a standing claim about N = 1

CLAUDE.md has said since v1.21.0 that "at N = 1 `capacity_cap`,
`single_mission` and constant prices are the same run", on the reasoning that
no single cislunar mission fills a ceiling over a 3-6 year window. That was
true while the two silicate phases drew an allowance each. Pooling them makes
one candidate bind at N = 1. Measured against `unbounded`, which is constant
prices with every ceiling infinite:

| cell | vs `unbounded` | best | |
|---|---|---|---|
| raw, `capacity_cap` | **differs on 1 of 155 rows** | 24.6804x -> **25.7233x** | retired |
| raw, `single_mission` | 0 of 155 | 24.6804x | holds |
| beneficiated, `capacity_cap` | 0 of 65 | 20.5353x | holds |
| beneficiated, `single_mission` | 0 of 65 | 20.5353x | holds |

`single_mission` is safe by construction -- it pins N = 1 and applies no
ceiling -- so what is retired is the `capacity_cap` half, at raw only.
`market_clearing_fraction` reads 1.0 on every row of all four, the differing
one included.

### Two checks that were not running

🚨  **`verify.py check` never ran check 7.** It was wired into
`verify.py invariants` only, so the command every release is argued from ran
checks 1 to 6 and stopped, and the output looked complete because the numbering
stopped where the list did. The one release note that quotes a check 7 result
got it by running the other subcommand by hand. Now in both.

✅  **check 6 gained phase-ceiling coverage.** Every phase
`asteroid_phase_table` can put in a hold must resolve to a finite market, and
every alias must point at a market that exists. That is v1.21.1's defect
generalised so the next one cannot happen: the residual was priced, unbounded,
and on 100% of bodies, and the block above it checks Stage 2's own rows, which
the residual is not one of.

## calc v1.21.1

**The capacity ceilings recalibrated from curve parameter to hard wall. The
levels do not move, and the reason they do not is the finding.**

### The two meanings of Qm, and which one the table holds

`P/P0 = (1 + Q/Qm)^(-1/e)` with `e = 0.5` is `(1 + Q/Qm)^-2`, so revenue is
`Q x P0 x (1 + Q/Qm)^-2`. Writing `x = Q/Qm`, that is `x(1+x)^-2`, whose
derivative `(1+x)^-3 (1-x)` is zero at **x = 1**. So under the curve:

| x = Q/Qm | price multiplier | curve revenue | wall revenue | wall / curve |
|---|---|---|---|---|
| 0.10 | 0.8264 | 0.0826 | 0.1000 | 1.21x |
| 0.50 | 0.4444 | 0.2222 | 0.5000 | 2.25x |
| **1.00** | 0.2500 | **0.2500** | 1.0000 | **4.00x** |
| 2.00 | 0.1111 | 0.2222 | 1.0000 | 4.50x |
| 10.00 | 0.0083 | 0.0826 | 1.0000 | 12.10x |

**The most a commodity can ever earn under the curve is `Qm x P0 / 4`**, at
exactly `Q = Qm`. A hard wall at W earns `W x P0`. Equal maxima therefore put
the equivalent wall at **W = Qm/4**, and a wall at the same Qm is 1.2x to 12x
more generous depending on how saturated the commodity is. That is the size of
what v1.21.0 changed, and it had not been quantified.

### Why the levels are nonetheless right, and were never curve parameters

Every row of `IN_SPACE_ANNUAL_DEMAND_KG` is documented as a consumption budget,
not as the scale of a demand curve:

| row | what the source comment anchors it on |
|---|---|
| `geo` 40 t/yr | ~550 active geostationary satellites at ~70 kg/yr of station-keeping propellant |
| `mars_orbit` 60 t/yr | ~128 t per 2.14-yr synodic period, one crewed mission's in-space propellant |
| `mars_surface` 20 t/yr | "a base that imports 20 t/yr" |
| `leo` 500 t/yr | half a Starship-class Mars-departure propellant load, per year |

A kilogram delivered inside a consumption budget **displaces a kilogram
launched from Earth**, so it earns the full launch-cost-avoided the price model
already computes; beyond the budget there is no demand at all. That is a hard
wall exactly, and these are hard-wall numbers.

🚨  **So the curve was the term using the number wrongly, and v1.21.0's 1.2x to
12x is a CORRECTION rather than an inflation.** Under the curve, supplying a
depot with precisely the water it consumes paid a quarter of the price, which
is not a claim anybody made on purpose; it is what falls out of feeding an
absorption budget into a scale parameter. ⚠️  v1.21.0's own release note called
these "the knee of a smooth curve". That was wrong and is corrected here and in
README.

### Measured and declined: quarter ceilings

The equal-maximum-revenue wall, `W = Qm/4`, measured on the same cells:

| variant | raw + search | benef + search | fleet median | at `max_fleet_ships` |
|---|---|---|---|---|
| as shipped | 18.5707x | 8.5221x | 7 | 11 / 65 |
| **all in-space ceilings / 4** | 27.2932x | 10.9931x | **2** | **2 / 65** |

⚠️  **It is tempting, and that is the argument against it.** Quartering the
ceilings very nearly reproduces the `elasticity` levels (27.29x against 26.57x
raw searched) and it fixes the ladder: the fleet median falls 7 to 2 and rows at
`max_fleet_ships` fall 11 to 2. But it buys that by asserting a base which
imports 20 t/yr only pays full price for 5 t/yr, which contradicts the table's
own anchors, and it is **calibrating a bottom-up cost model to a desired
output** -- continuity with a term this release supersedes is not a calibration
criterion. **Declined.**

✅  And the ladder symptom it "fixes" is not a ceiling problem. v1.21.0 measured
those rows: a median payload of **632 kg against 16,650 kg** for the population,
too small to reach ANY ceiling at a fleet of 64. Quartering makes them reachable
by making the ceilings wrong.

### What did change: one phase had no ceiling at all

⚠️  **RIGHT, AND HALF DONE. See [calc v1.21.2](#calc-v1212).** The alias below
gave the residual the `silicates` ceiling, and every consumer then read that
ceiling per PHASE, so `silicates` and the residual drew the full allowance
each. The comment this release shipped -- "priced as silicates, bounded as
silicates, in one place" -- states the intent exactly; the code gave each of
them its own place. The hashes and deltas in this section are correct for this
release and superseded by the next.

`asteroid_phase_table` appends the composition residual, priced at the
`silicates` quote because that is what it is, and Stage 2's catalog has no row
for it, so `markets.get(name)` missed and it took the infinite default.
**Priced as silicates, bounded by nothing.** Defect class 1 in market form: a
quantity with a price in one half of the model and no counterpart in the other.

`_PHASE_MARKET_ALIAS` maps it to `silicates` and `phase_market_kg()` is the one
place a phase name becomes a ceiling, so the alias cannot be honoured at one
call site and forgotten at another. A mapping rather than a new Stage 2 row on
purpose: the residual is this module's name for "the rest of the rock", not a
commodity anybody trades, and inventing a reference row for it would put a
fiction in the data.

**Stage 2 is not touched and not re-run.**

### What it moved

Under `capacity_cap`, **three of the four cells are bit-identical** -- same
hashes as v1.21.0 -- and only the beneficiated searched cell moves:

| cell | v1.21.0 | v1.21.1 | |
|---|---|---|---|
| raw | 24.6804x | 24.6804x | hash unchanged |
| raw + search | 18.5707x | 18.5707x | hash unchanged |
| beneficiated | 20.5353x | 20.5353x | hash unchanged |
| beneficiated + search | 8.5221x | **8.6861x** | +1.92% |

New baseline: `11ec818051269759` / `6738be0a0bcaeca3` / `109ce36a07ac6975` /
`d3a405d7b281289d`.

🚨  **AND IT MOVES `elasticity`, WHICH COSTS THAT MODE ITS v1.20.0 GUARANTEE.**
The defect was in the curve too -- an unbounded phase is unbounded under either
model -- so fixing it correctly moves both. The curve is hit on the RAW cells,
where the cargo is the body's own composition and the residual is a large mass
fraction, and not at all on the beneficiated ones, where the knapsack loads the
cheapest phase last:

| cell | v1.20.0 | now | |
|---|---|---|---|
| raw | 48.4982x | 49.6422x | **+2.36%** |
| raw + search | 26.5704x | 28.1162x | **+5.82%** |
| beneficiated | 25.7366x | 25.7366x | unchanged |
| beneficiated + search | 14.8549x | 14.8549x | unchanged |

⚠️  **`elasticity` is therefore the v1.14.0 CURVE, not a bug-for-bug replay of
v1.20.0**, and every statement of that guarantee has been corrected: the config
comment, `optimal_payload_mix`'s docstring, the market block's comment, README's
tuning table and the dashboard's help text. To reproduce a pre-v1.21.1 figure
exactly you need a pre-v1.21.1 build, which is what the stamp is for.

### Invariants

Mass ledger `0.000000000 kg` on all four cells; never-worse zero exceptions on
all three pairings; Stage 2 tables identical; check 7 clean, with the ceiling
binding 66 of 155 raw searched rows and 53 of 158 beneficiated.

## calc v1.21.0

**Prices are constant at any volume, and what bounds a programme is quantity.**
The market term stops being a boolean and becomes `market_model`, a four-valued
selector, defaulting to `capacity_cap`.

| `market_model` | price behaviour | what bounds a programme |
|---|---|---|
| **`capacity_cap`** | constant | a hard kg/yr ceiling per commodity |
| `single_mission` | constant | N pinned at 1, no search, no ceiling |
| `elasticity` | `(1 + Q/Q_market)^(-1/e)` | the v1.14.0 demand curve |
| `unbounded` | constant | nothing; a diagnostic, and the run says so |

The ceilings are Stage 2's `annual_market_kg`, **unchanged and not re-run**.
What changed is what happens when one is reached: `elasticity` bent the price
for the whole sale, `capacity_cap` sells everything inside the ceiling at full
price and nothing past it.

### The window, and why the first delivery is different

How much one delivery may sell is how long the destination has been
accumulating since the last one. In steady state F ships repeating every
`cadence_yr` put a delivery on the market every `cadence / F` years, which is
the same constraint as a rate test seen from the other side:

```
kg <= cap x cadence / F     <=>     kg x F / cadence <= cap
```

The first delivery arrives at a market that has been importing from Earth for
the whole outbound-and-back trip, so its window is `mission_duration_yr`. Over
a programme of N the accumulated total is `duration + (N-1) x cadence / F`, and
`_delivery_window_yr` returns the per-delivery average of that: exactly
`duration` at N = 1, converging on `cadence / F` as N grows.

Averaged rather than branched, deliberately. A step between delivery one and
delivery two hands N = 1 a structural advantage no economics produced, and the
ladder would then collapse onto N = 1 for a reason that is a rule rather than a
result.

**The steady-state clock is `campaign_cadence_yr`, not `mission_duration_yr`,
and that is a change from v1.14.0.** A rig starts its next campaign as soon as
the feed is out of the ground; the duration exceeds the cadence on essentially
every body, so the old denominator understated sustained throughput. Under a
smooth curve that is a bias buried in an exponent. Under a wall it moves the
feasible fleet directly.

### The ceilings go into the knapsack

`optimal_payload_mix` takes per-phase upper bounds now, which is what makes a
capped load behave: one that caps out on iron keeps walking down the price
order and spends the freed hold space on whatever is next, instead of flying
the excess unsold. Per-item quantity limits turn an unbounded fractional
knapsack into a **bounded** one, and greedy solves that exactly too, so this is
a constraint inside the optimiser rather than a clamp on top of it.

Raw ore cannot be reshaped, so there the excess simply does not sell
(`_capped_sale_value`). The cap therefore acts through two different mechanisms
across the matrix: mix reshaping in the beneficiated cells, revenue clipping in
the raw ones. That asymmetry is not a defect, it is what raw means.

⚠️  **THE SIZING PATH MUST NEVER SEE THE CEILINGS.** `_cargo_water_kg` calls
the knapsack from inside the fixed-point power solve, so a cap reaching it
would make the whole MASS cascade a function of fleet size, and that asymmetry
is the only reason the programme ladder is affordable to search. Ceilings bound
what a load may SELL, not what the rig digs or the hull carries: the ship is
designed once and the fleet is sized around it. That runs conservative, since
the plant is sized for a richer mix than a capped delivery carries, and it
keeps the ledger internally consistent, because the array flown is still
exactly the array charged.

### Two output columns, not one overloaded one

| column | means | 1.0 unless |
|---|---|---|
| `saturation_multiplier` | a PRICE multiplier | `market_model = "elasticity"` |
| `market_clearing_fraction` | share of the load's gross value that cleared | `capacity_cap` and something bound |
| `unsold_payload_kg` | payload capacity that earned nothing | as above |

A price multiplier and a quantity clip are different claims, and a column that
means one thing in one market model and another in the next is the ambiguity
this project keeps paying for.

### The acceptance test: `elasticity` reproduces v1.20.0

⚠️  **True of this release and superseded by the next.** calc `1.21.1` gave the
composition residual the ceiling it was already priced against, a defect that
was in the curve as well, and the two raw cells moved. See
[calc v1.21.1](#calc-v1211).

The refactor's whole risk is leaking into the old path, so that is what was
checked first, using `verify.py`'s own comparator rather than a fresh one:

| cell | hash | v1.20.0 baseline |
|---|---|---|
| raw | `7f7cc1eed2628150` | MATCH |
| raw+search | `8969c36dd236efaf` | MATCH |
| benef | `84445d43812af21c` | MATCH |
| benef+search | `72e888e3d83d7de8` | MATCH |

⚠️  Compared on the **v1.20.0 column set**. This release adds two columns, so
the frame cannot hash to a v1.20.0 baseline by construction; the two new
columns are dropped and every column that existed at v1.20.0 is identical.

New default cell hashes, for the next release to compare against:
`11ec818051269759` / `6738be0a0bcaeca3` / `109ce36a07ac6975` /
`e78b585fb222831e`.

🚨  **AN EARLIER SET OF FOUR WAS WRONG, AND THE WAY IT WAS WRONG IS THE
TWELFTH ENTRY IN `verify.py`'S TRAP LIST.** `run_cell` resets four config
fields explicitly and takes everything else from `CELLS`; `market_model` was in
neither, so a harness that ran the acceptance cells with
`market_model="elasticity"` left the live config there, and the baseline it
then took "at the new default" was **entirely elasticity**. It is trap 1 one
field along, the same shape as v1.15.0's two cells recorded as `cislunar` that
ran against `earth_surface` prices.

⚠️  **Nothing raised, and the hashes looked plausible.** What caught it was an
internal contradiction between two checks on one population: check 7 reported
**66 rows bound by a ceiling** beside a frame whose **minimum** clearing
fraction was **1.0000**, which cannot both be true. Fixed by resetting
`market_model` from the dataclass default beside the other four, so the trap is
closed for every future harness rather than for this one.

✅  The measured cells above are unaffected: they came from a
`verify.py baseline` in a clean process, which never set the field, and from a
run that passed all four models explicitly.

### All four models on one cell, which is the argument for the whole release

`raw+search`, 400-row cislunar stride sample, everything else identical:

| `market_model` | best cost/revenue | fleet median / max | rows at `max_fleet_ships` | rows a ceiling bound |
|---|---|---|---|---|
| `single_mission` | 24.6804x | 1 / 1 | 0 / 155 | n/a |
| `elasticity` | 26.5704x | 2 / 64 | 1 / 155 | n/a |
| **`capacity_cap`** | **18.5707x** | **3 / 64** | **15 / 155** | **66 / 155** |
| `unbounded` | 7.4600x | **64 / 64** | **155 / 155** | 0 / 155 |

⚠️  **The `elasticity` row is a v1.21.0 figure and moved at v1.21.1**, to
28.1162x, when the composition residual gained the ceiling it was already
priced against. The other three rows are unchanged. See
[calc v1.21.1](#calc-v1211).

🚨  **`unbounded` puts every row at the ladder's top and reports 7.46x**, which
is the whole reason this release could not simply be "turn the market term
off". Constant prices with nothing bounding quantity is not a cheaper answer,
it is **not an answer**: 155 of 155 rows report where the loop stopped. That
row is what the capacity ceiling exists to prevent, and it is left in the
selector, loudly labelled, so the failure mode is reachable on purpose rather
than by accident.

`capacity_cap` sits where it should, between the single mission and the
fantasy. It is better than `single_mission` because a programme genuinely does
amortise, and far worse than `unbounded` because the amortisation stops paying
once the market fills.

⚠️  `single_mission` at 24.6804x is **exactly** the `capacity_cap` raw N = 1
figure, to four decimals, which is the arithmetic confirming what the N = 1
section above claims: no single cislunar mission fills a ceiling, so the two
models are the same run there.

⚠️  **They are EXPECTED to separate at `geo` and that has not been measured.**
Its 40 t/yr import budget is the smallest in the table, so a single delivery
plausibly fills it, but no `geo` cell has ever been run and there is no frozen
Stage 2 catalog for one; making it means a live Stage 2 run at today's prices,
which is a methodology decision rather than a spare afternoon. Treat the
difference between the two models away from cislunar as unmeasured.

### The release introduced a defect class 3 and then closed it

`_market_mode()` validates a config string, and the first cut of this release
called it from `_evaluate_combo_at_ratio` and again from
`_programme_ladder_cached`. Both are per CANDIDATE. Counted rather than
estimated, on a 150-row beneficiated searched cell:

| | calls | per evaluable row |
|---|---|---|
| as first written | 21,574 | **332** |
| after the hoist | 151 | **2** |

332 calls per row is ~216 M over a full catalog, at ~217 ns each: **~47 s of a
full beneficiated cell** to re-derive one of four answers. That is defect
class 3 exactly, *a quantity asked at a finer granularity than it has answers*,
and this release wrote it rather than inherited it.

Fixed the way `markets` already was: resolved once per asteroid in
`evaluate_asteroid` and threaded down, with the parameter defaulting to None so
a standalone caller still works. **All eight cell hashes reproduce**, four under
`elasticity` against v1.20.0 and four under `capacity_cap` against the baseline
taken before the hoist, so it is a performance change and nothing else.

⚠️  The lesson this file already states applies to the fast path that was tried
first: an identity test against a frozen set took 217 ns to 168, a 1.3x on a
call that should not have been happening at all. **Cutting the cost of a call
is not the same as cutting the call**, and the profile said 47 s either way
until the count was taken. Count the calls before optimising the callee.

### Is a feasibility gate on the ladder needed?  Measured: no

The design discussion called for rungs that exceed a ceiling to be refused
outright, with the reshaping knapsack as the main event and a feasibility gate
on the ladder as a backstop. The gate is **not implemented**, and this is the
measurement that says it need not be.

Clearing fraction of the rungs the search actually CHOSE:

| cell | min | 5th percentile | median |
|---|---|---|---|
| raw + search | 0.8307 | 0.9635 | 1.0000 |
| beneficiated + search | 0.8858 | 0.9851 | 1.0000 |

The search does pick rungs where a ceiling binds, and it never picks one that
throws much away: the worst chosen rung still places 83% of its load, and 95%
of rows place more than 96%. That is the objective doing the work a gate would
have done, because a rung that cannot sell its cargo has low revenue and loses
on cost/revenue without anyone forbidding it.

⚠️  **The two answers were in tension and the later one won.** A pure
feasibility gate says "this rung is not offered"; it cannot say "cap the iron
and fill the freed space with platinum", which is what the mixture-optimisation
requirement asks for. Clipping with reshaping is the only formulation that does
both, and it subsumes the gate: a fully-clipped rung is priced at the revenue
it can actually earn instead of being removed, which is strictly more
information.

✅  What DOES hold literally is the price claim. `saturation_multiplier` is
exactly 1.0 on every row in every mode but `elasticity`, asserted by check 7.
No price moves; only quantity is bounded.

### verify.py check 7, and the bug it found in itself first

`check_market_cap` asserts the thing this release actually claims, and it is
the mirror of check 5's argument. Check 5 says widening a search must not make
the reported answer worse; this says **narrowing one must not make it better**.
For any fixed programme the capped gross value is at most the uncapped one and
the cost is identical, so `capacity_cap` can never beat `unbounded` row by row.
A violation would mean an allowance leaking into the cost side, or a rung
priced under one set of caps and reported under another.

| | pairs | max | cap beat unbounded | ceiling bound |
|---|---|---|---|---|
| raw + search | 155 | 1.000000000 | **0** | 66 rows |
| beneficiated + search | 158 | 1.000000000 | **0** | 53 rows |

⚠️  **Its first run reported four failures that were not failures**, and they
are worth recording because they are trap #2 from `verify.py`'s own header
arriving in a new check. Four beneficiated rows had a
`market_clearing_fraction` of **1.0000000000000002**: bodies where a ceiling
binds by a hair, so the reshape branch runs, the bounded knapsack re-walks to
the same load, and the ratio lands one ULP over 1.0 because the walk took a
different route to the same answer. Nothing in the model moved. **A comparator
stricter than the artefact it compares reports failures that do not exist**,
which is why check 5 has always tested `r > 1 + 1e-12` rather than `r > 1`, and
the new check now carries the same tolerance.

The other invariants pass unchanged under the new default:

| check | result |
|---|---|
| 4, mass ledger | max absolute error `0.000000000 kg` on all four cells |
| 5, never-worse | 0 exceptions on all three pairings; searched vs N = 1 improves a median **+50.7%** raw, **+53.7%** beneficiated |
| 6, Stage 2 tables | 31 rows recomputed at cislunar, all identical |

⚠️  Those never-worse medians are **larger** than the `elasticity` era's
+42.4%, which is the search having more room to move once the price stops
sagging with every extra ship.

### What it did to the numbers

⚠️  **400/150-row cislunar stride samples, not a full catalog.** Under THE
SAMPLING RULE these are the right shape for a ratio between two settings on
identical rows and are **not** a prediction of a full-catalog cell.

| cell | `elasticity` | `capacity_cap` | change |
|---|---|---|---|
| raw | 48.4982x | **24.6804x** | -49.1% |
| raw + search | 26.5704x | **18.5707x** | -30.1% |
| beneficiated | 25.7366x | **20.5353x** | -20.2% |
| beneficiated + search | 14.8549x | **8.5221x** | -42.6% |

Every cell improves, which is the expected direction and not a result: the
price haircut that used to apply to every sale is gone, and what replaces it
binds on some rows and not others. The winner changed propellant where the
ceilings bit hardest: **iodine to xenon** at raw N = 1, and **krypton to
iodine** beneficiated. It held at iodine in both searched cells, though the raw
searched cell changed BODY, 2017 MC1 to 2017 KJ5.

⚠️  This sentence said "three of the four cells" until an audit on 2026-09-08
counted it, above a parenthesis naming two. A count spelled out in prose beside
the list it is counting is the failure this project names oftenest, and it
survived here because the parenthesis looked like an example rather than the
whole set. **Name the list.**

**Neither N = 1 cell binds on any row, at cislunar.** At N = 1 the window is
the whole mission duration, ~3 to 6 years, and no single cislunar mission fills
a 55 t/yr water or 25 t/yr metals ceiling over that. So at this destination
`capacity_cap` and `single_mission` are the same run, and every N = 1 cislunar
figure this project has published is a constant-price figure already.

⚠️  **That is a cislunar result and does not generalise.** The allowance scales
with the destination's import budget, which runs from `geo`'s 40 t/yr to
`leo`'s 500 t/yr, so whether a single mission binds is a per-destination
question and only cislunar has been asked.

### Where the ceiling binds, and where it cannot reach

It binds on **66 of 155** raw searched rows and **17 of 65** beneficiated
searched rows, and it binds at the top of the ranking, which is what matters:
the raw searched winner clears **0.8307** of its gross value and answers by
taking a **smaller** fleet than it did under `elasticity` (F = 2, N = 10
becomes F = 1, N = 5). The ladder turns over exactly as intended there.

⚠️  **But more rows sit at `max_fleet_ships`, not fewer**, which is the
opposite of what was predicted:

| cell | | `elasticity` | `capacity_cap` |
|---|---|---|---|
| raw + search | fleet median / max | 2 / 64 | **3 / 64** |
| | rows at `max_fleet_ships` | 1 / 155 | **15 / 155** |
| beneficiated + search | fleet median / max | 2 / 26 | **7 / 64** |
| | rows at `max_fleet_ships` | 0 / 65 | **11 / 65** |

**Those rows are the ones a ceiling cannot reach, and they are the worst rows
in the run.** All 15 raw ones clear at exactly 1.0000 and carry a median
payload of **632 kg against 16,650 kg for the population**, at cost/revenue
ratios of **486x to 37,620x** against the winner's 18.6x. A delivery that small
never fills a per-commodity ceiling: the allowance falls as 1/F while the
payload per delivery is constant, so a 632 kg load needs a fleet of roughly 300
to bind, and the ladder stops at 64.

Under `elasticity` even a tiny payload took a small haircut that grew with F,
so it drifted off the ceiling. **A wall does not blend.** A row whose every
commodity sits inside its allowance feels nothing at all, and is monotone in N
again. That is the documented `earth_surface` degeneracy arriving on the
bottom of the cislunar ranking rather than on the top of it.

✅  It costs nothing today, because those rows lose by three orders of
magnitude. It is written down because the diagnostic changes meaning: **"rows
at `max_fleet_ships`" no longer reads as "their payloads have no finite
market"**, it reads as "their payloads are too small to reach one". Both are
the ladder running out rather than turning over; only the second is harmless.

### Measured and declined: a ceiling for the composition residual

The first hypothesis for the above was `other (bulk silicate)`, calc's
composition residual. Composition fractions sum to 0.73-0.96 and the remainder
is priced at a bulk-silicate floor, but the residual is not a Stage 2 commodity
so `market_table` has no entry for it and it takes the infinite default. It is
priced, it is on 100% of rows, and it has no ceiling.

Measured rather than assumed, by mapping it to the `silicates` ceiling it is
already priced against:

| cell | as shipped | residual mapped to `silicates` |
|---|---|---|
| raw + search | 18.5707x, 66/155 bound, 15 at cap | **18.5707x, 66/155, 15** |
| beneficiated + search | 8.5221x, 17/65 bound, 11 at cap | **8.6861x, 17/65, 11** |

**Raw is bit-identical and beneficiated moves 1.9%**, with the bound count and
the fleet distribution unchanged in both. So the residual is not what lets a
programme scale, and the hypothesis was wrong. Declined for now on that
evidence; it remains the correct mapping on the merits, and it is a one-line
change whenever the ceilings are next recalibrated.

⚠️  The measurement is the point here rather than the verdict. The mechanism
was legible, plausible and wrong, and one 400-row A/B was enough to say so.

## master v1.25.0 - Stage 3 moved to the `spacecost` package

**No number moved, and that is the claim this release has to make rather than
assume.** Stage 3's reference tables left this repository for
[`spacecost`](https://github.com/loggger101/spacecost), an independent MIT
package pinned here at tag `v0.1.1`. `modules/transportation.py` went from
5,054 lines to 368 and is now the adapter that drives it.

Two thirds of that module was annotated reference data -- 36 launch vehicles,
41 propellants, 33 delta-v segments, 44 operational costs, 20 storage systems,
141 cited rows in total -- and nothing in its schema knew what an asteroid was.
The extraction sliced source line ranges rather than re-typing anything, so
every citation crossed over byte for byte.

### What did not move

| | |
|---|---|
| `pipeline_version` | **1.14.0**, unchanged, and deliberately so |
| the six Stage 3 CSVs | byte identical, all six, verified both ways |
| all four Stage 4 cells | 139/139 columns identical, hashes MATCH against the committed `1.20.0` baseline |
| every measurement in this file | unaffected; nothing here needs re-measuring |

The stamp identifies the DATA, the data did not change, and spacecost's own
data-contract version is the same `1.14.0` this module last shipped. Bumping it
would have desynchronised every archived catalog in order to announce a
refactor. The **master** version carries the structural change instead:
`1.24.0` -> `1.25.0`.

### Verification

```
verify_stage3.py   config 10 dials identical | contract 1.14.0 = 1.14.0
                   six CSVs byte-identical through adapter and package
                   five tables match spacecost's committed reference/
verify.py check --tag 1.20.0 --skip prune parallel
                   raw           139/139 identical | 7f7cc1eed2628150 | MATCH
                   raw+search    139/139 identical | 8969c36dd236efaf | MATCH
                   benef         139/139 identical | 84445d43812af21c | MATCH
                   benef+search  139/139 identical | 72e888e3d83d7de8 | MATCH
                   mass ledger 0.000000000 kg on all four | never-worse clean
verify_docs.py     all 11 checks
```

The Stage 3 comparison was also run against a build of the **pre-adapter**
module captured before any edit: all six files identical, `f12f099e36635025`
and the other five hashes reproducing exactly.

### The split is checked, because the last one was not

This project was once developed in two places at once and `1.0.6` / `1.1.4` /
`1.3.6` each shipped as two different things; see
[the parallel-repo divergence](#the-parallel-repo-divergence). What made that
expensive was not the split, it was that nothing checked it. So:

- the **data** is single-sourced, one copy, in spacecost
- the **dials** are mirrored, ten fields, and compared at import by
  `_check_config_surface()`, which raises rather than warns
- the **output** is compared byte for byte by `verify_stage3.py`

`use_yfinance` differs on purpose -- **True** here, **False** in spacecost --
because a pipeline stage is expected to fetch and a library must not. It is one
of the two defaults that kept `TransportConfig` in this repo.

### One defect, found by a docs check

`build_master.py` resolves name collisions with a whole-word regex over the
entire module text, **comments and string literals included**. The adapter's
`from spacecost import validate as _v` had the imported name rewritten to
`validate_transport`, so `master.py` asked the package for an attribute it does
not have. Two string literals were mangled the same way.

⚠️  Aliasing the local name does not help: the imported name is still a bare
word. The fix is on the package side -- spacecost exports `validate_tables` as
a collision-proof second name. **Nothing in `verify.py` looks at Stage 3**, and
the pipeline would only have failed at run time; `verify_docs.py` checks 8 and
9 caught it because they import master.

### Also in this release

`verify_docs.py` check 7 could not parse a PEP 508 direct reference
(`spacecost @ git+https://...`) and reported a mismatch that was not one: the
checker not understanding the manifest format it checks. It now strips the
`@ url` form before comparing.

`master.py` is **13,954 lines, down from 18,577**, and pip-installs spacecost
from a pinned git tag at import. ⚠️  Keep the tag pinned; an untagged URL would
let a fresh Colab paste install a different table with nothing here moving.

## calc v1.20.0

**Both insurance premiums are off**, behind a new `charge_insurance` flag that
defaults **False**. Module 3 prices two of them and the cost cascade charged
both on every mission:

| Module 3 row | basis | value |
|---|---|---|
| Third-party liability insurance | flat, per mission | $1,500,000 |
| Launch insurance | percent of (launch + spacecraft book value) | 10% |

Neither is wrong, and that is what makes this different from every other cost
flag in the module. `charge_tanker_flights` is gated because the charge is
**incorrect** here; it bills a scenario this module does not have. These two
are correct, real, and **out of scope**: this pipeline prices the marginal
physics and hardware of moving a kilogram, on the same framing that makes the
two surface delivery prices
[marginal-transport lower bounds](MODEL.md#what-a-kilogram-is-worth) with no
NRE-style programme overhead in them. A premium is priced off an underwriter's
book. It is not a mass, a Delta-v or a kilowatt, and nothing else in the
cascade is priced that way.

It is also a second statement of a risk the model already carries explicitly.
`model_reliability` multiplies expected revenue by
`p_launch x exp(-T/MTBF) x p_mining` and charges every cost in full; a premium
is what a programme pays to convert that risk into a certain payment, so
pricing both is pricing one uncertainty in two currencies.

⚠️  **This does not disturb the reliability term, in either direction.** That
block's own note has said since v1.8.0 that insurance "replaces hardware on
failure, not revenue, so there is no double count". That was true, so there is
no double count to remove now, and `charge_insurance` reaches none of
`p_launch`, `p_cruise` or `p_mining`. The two comments that made the argument
are corrected in place rather than deleted.

### What the two premiums were worth

Measured on a cislunar stride sample, Stage 4 only, on the four cells and caps
`verify.py` uses, each run twice against an identical catalog in one process,
so every ratio below is over identical rows:

| cell | rows | best cost/revenue, charged | off | median improvement | premium, % of total cost |
|---|---|---|---|---|---|
| raw | 155 | 52.0009 | **48.4982** | **5.85%** | 2.752% |
| raw + search | 155 | 30.0398 | **26.5704** | **9.57%** | 4.342% |
| beneficiated | 65 | 27.4143 | **25.7366** | **5.49%** | 2.409% |
| beneficiated + search | 65 | 16.5339 | **14.8549** | **9.33%** | 3.923% |

`median improvement` is `median(1 - r)` with `r = off / charged`, the
convention every never-worse figure in this project uses; the reciprocal
reading is 1.7x larger and is not the one on record.

🚨  **THE IMPROVEMENT IS TWICE THE PREMIUM'S SHARE OF COST, AND THAT IS THE PART TO
UNDERSTAND BEFORE READING ANY OF IT.** A premium is an **upfront** line, so it
is multiplied by contingency (1.20) and then compounded over the whole mission
at the upfront WACC multiplier before it reaches `total_cost`. Removing $1 of
it removes $2.12 to $2.38 of the answer:

| cell | premium share | median improvement | effective multiplier |
|---|---|---|---|
| raw | 2.752% | 5.847% | **2.124** |
| raw + search | 4.342% | 9.571% | **2.204** |
| beneficiated | 2.409% | 5.489% | **2.279** |
| beneficiated + search | 3.923% | 9.329% | **2.378** |

The share column is the line as Module 3 prices it. **Quote the improvement and
not the share**, unless you mean the invoice rather than the answer.

✅  **"Insurance" here is one term with a rounding error attached.**
Third-party liability is a flat $1.5M and lands at a median **0.027% to
0.045%** of total cost; launch insurance is 2.383% to 4.322% of it. Everything
above is the 10% of the launch stack, and the flat premium would not have been
worth a release on its own.

🚨  **The programme search makes insurance MATTER MORE, not less**, 4.342% against
2.752% raw, and it is the only cost line in the module that behaves that way.
Both NREs amortise across N and the rig is shared across a fleet; a premium is
underwritten **per launch** and per spacecraft, so it does not amortise at all.
As a programme grows, insurance grows into the space the amortised lines
vacate.

### Verification

**With the flag ON, calc 1.20.0 is bit-identical to 1.19.1**, which is the
claim every default flip in this project has to make. All four cells against
the `baseline-1.19.1` on disk:

| cell | columns | hash | |
|---|---|---|---|
| raw | 139/139 | `4184f13cf57a6df7` | MATCH |
| raw + search | 139/139 | `66d88054984b014a` | MATCH |
| beneficiated | 139/139 | `b88b5dac5d2fe43d` | MATCH |
| beneficiated + search | 139/139 | `2a4f610ec97bf6f2` | MATCH |

The new default's own hashes, for the next release to compare against:
`7f7cc1eed2628150` / `8969c36dd236efaf` / `84445d43812af21c` /
`72e888e3d83d7de8`.

**`verify.py check --tag 1.20.0` passes all six on the new default**, the
full pass rather than the five-minute loop: the pre-filter on against off is
139/139 columns and MATCH on all four cells, serial against 8 workers is MATCH
on both searched cells, the mass ledger is `0.000000000 kg` on all four,
never-worse has zero exceptions on all three pairings, and Stage 2 recomputes
identical on 31 rows.

Three properties hold in all four cells and are worth re-checking if anything
here is touched:

- **The evaluable set does not move.** 155 / 155 / 65 / 65 rows charged and
  off, the same designations both ways. Feasibility is a question about two
  masses; a premium enters no mass cascade, so it cannot make a mission close
  or fail to close.
- **Never-worse, and it is provable rather than lucky.** Every option's cost
  falls weakly and no revenue moves, so every option's ratio falls and so does
  the argmax over them. Measured anyway: **0 worse** in all four cells, worst
  `r` 0.9534 / 0.9317 / 0.9492 / 0.9258.
- **The winner does not change.** 2017 KJ5 raw, 2017 MC1 raw-searched, 2010
  FG81 in both beneficiated cells, on both settings. The premium is close to
  proportional to the launch stack, so it rescales the ranking far more than it
  reorders it.

⚠️  **The column count is unchanged: 141 both ways.** `liability_cost_usd`
and `launch_insurance_cost_usd` stay in the CSV at 0.0, so no consumer schema
moves, the dashboard's cost breakdown still resolves, and a charged run is one
column away from an uncharged one rather than a different file format.

### What this retires

🚨  **EVERY MEASUREMENT COMMITTED IN THIS PROJECT IS A `charge_insurance = True`
MEASUREMENT**, including the whole 20-cell campaign of 2026-08-23/24 and every
table in [Measurement history](#measurement-history). None of them is wrong and
none of them is reproducible by a configure-nothing run any more; set
`charge_insurance` True to reproduce one. This is calc v1.17.0's situation
exactly, a default that changes the question a default run asks, and the same
rule applies: **do not read any table as covering a `charge_insurance = False`
run unless it says so.**

⚠️  **Do not scale a committed cell by any ratio above.** These are
stride-sample cells at caps of 400 and 150, and the four *levels* in the table
(52.0009 and the rest) are sample bests rather than the full-catalog cells.
What a sample estimates well here is the ratio between two settings over
identical rows, which is the better-conditioned half of THE SAMPLING RULE; the
levels are the half that has been wrong four times.

## catalog v1.2.0

Four items. Two were the intended ones and change no number. The third was
found while verifying the second, **does** change a number, and is the reason
this is a minor bump rather than a patch: NEOWISE's `ORDER BY` was not total,
so which of a body's duplicate rows survived deduplication was decided by
nothing at all. The fourth came from an audit of another project and adds the
orbit-quality fields the ranking never had.

🚨  **THE THIRD ITEM IS THE ONE TO READ.** It was not on any plan. It surfaced
because switching transports produced two frames with the same content hash and
different row order, and the only reason that was noticed is that the change
was verified by comparing the two paths instead of by reasoning that they must
agree.

### `ORDER BY asteroid_number` is not total, and dedup is order-sensitive

`deduplicate_catalog` sorts by completeness with `kind="stable"` and keeps the
first row. A **stable** sort preserves input order among equal keys, so for two
rows of equal completeness the winner is whichever arrived first.

NEOWISE returns **183,408 rows for 143,318 bodies**. Measured on the live
table:

| | count |
|---|---|
| bodies with more than one NEOWISE row | 27,864 |
| of those, top completeness is **tied** | 27,819 |
| of those, `diameter_km` actually differs | **27,802** |

Relative spread of those diameters: **median 11.6%, p90 27.4%, max 86.3%.**

⚠️  **Diameter cubes into `estimated_mass_kg`, which is what the whole ranking
runs on.** A median 11.6% diameter spread is a **39% mass** spread, and the
worst body spans 3.832 km to 27.99 km, a factor of 380 in mass.

The ordering was left to the server, and the server does not do it the same way
twice: a sync and an async pull of the **identical** ADQL returned the same
183,408 rows with the same content hash in a **different order**. So the
diameter of ~28,000 bodies has never been reproducible, and no committed run
can be said to have picked them deliberately.

The fix orders on enough columns to be total. Both transports then produce
byte-identical frames (`5e4872ba51d9b70d`), and repeated async pulls are stable.

✅  **It deliberately does NOT try to pick the physically best measurement.**
`fit_code` and `stacked_flag` are the NEOWISE fields that express fit quality,
and preferring them is a **modelling** decision with a defensible answer that
somebody should choose on the physics. This release only makes the choice
*defined*. Reproducibility first; correctness of the criterion is a separate
question, and still open.

⚠️  **This does move numbers, on the next Stage 1 run.** Diameters for up to
27,802 bodies may change relative to the catalog on disk, and mass, value and
ranking move with them. Nothing changes until Stage 1 is re-run; the existing
catalog is untouched.

### The ranking had no idea which orbital elements were any good

SBDB exposes **79 queryable fields** (`?info=field` lists them). This pipeline
requested **23**, and among the 56 it did not was `condition_code`, the MPC
orbit-uncertainty parameter U: 0 for a well-determined orbit, 9 for one barely
constrained.

⚠️  **Δv is computed from `a`, `e` and `i`, and the entire economic ranking is
computed from Δv.** So an orbit fitted to a four-day arc with 18 observations
produces a cost/revenue ratio quoted to six figures, and nothing in the
pipeline could tell it apart from a body observed for 70 years.

Measured against the profitability catalog on disk, joined to SBDB:

| set | n | U >= 5 | vs population | binomial p |
|---|---|---|---|---|
| **top 30 by cost/revenue** | 30 | **43.3%** | **3.1x** | **8.3e-05** |
| top 50 | 50 | 30.0% | 2.2x | 2.5e-03 |
| all matched rows | 157 | 18.5% | 1.3x | 0.065 |
| SBDB population (1,562,105 bodies) | - | 13.9% | 1.0x | - |

🚨  **The enrichment is concentrated at the very top and vanishes down the
ranking**, which is the signature of a winner's curse rather than of a bad
population. Quartiles of the same 157 rows: Q1 **35.9%** at U >= 5, then 5.1%,
15.4%, 17.5%. Ranking on a quantity derived from noisy elements preferentially
selects the bodies whose fit errors happen to flatter them, and the extreme of
the ranking is exactly where that bias is strongest.

The best-ranked bodies with barely-determined orbits:

| designation | ratio | U | arc (days) | observations |
|---|---|---|---|---|
| **2017 MC1** (rank 1) | 18.26 | **7** | 32 | 28 |
| 2015 BN515 (rank 2) | 21.27 | **8** | 12 | 17 |
| 2024 SS4 | 32.67 | **7** | **5** | 33 |
| 2024 XY11 | 36.59 | **8** | **4** | 24 |
| 2015 KJ292 | 37.52 | **9** | **4** | 18 |

✅  **This release FETCHES the information and applies none of it.** Filtering
or down-weighting on orbit quality changes what the model answers, and choosing
the rule is a modelling decision with several defensible answers (a hard U
cutoff, an arc-length floor, a confidence-weighted ranking). Making the data
available is the part that is unambiguously right; **the top of the ranking
should not be read as a target list until one of those is chosen.**

⚠️  Six related fields came with it, all 100% populated: `data_arc`,
`n_obs_used`, `rms`, `moid` (Earth MOID, a standard accessibility proxy this
model derives nothing from), `class` and `soln_date`. Fields with negligible
coverage were checked and **deliberately not added**: `H_sigma` 0.00%, `G`
0.10%, `BV` 0.85%, `UB` 0.81%, `IR` 0.00%, `GM` 0.01%, `extent` 0.02%.

ℹ️  Found by auditing `julie-dujardin/space-map` (AGPL-3.0, read not copied),
whose SBDB mirror queries the `?info=field` discovery endpoint instead of
hardcoding a field list. A pipeline that discovers the schema would have
surfaced both this and the missing `epoch` on its own.

### The two intended items

Neither changes a number this pipeline computes. The first is a **latent**
defect: a field that has been fetched since `1.0.3` and was never usable. The
second is robustness on a source that has already failed once in the record.

### `ma` was fetched without `epoch`, so it was unusable rather than unused

`_JPL_FIELDS` requested `ma`, commented in the module as "mean anomaly at
epoch (deg)", and never requested `epoch`. A mean anomaly fixes no date without
the epoch it is referred to, so `mean_anomaly_deg` has been present in every
catalog this project has written and has never been capable of answering the
question it exists to answer.

⚠️  **It was invisible because nothing downstream reads it.** Module 4 prices
transfers from `a`, `e` and `i` only; `longitude_asc_node_deg`,
`arg_perihelion_deg`, `mean_anomaly_deg`, `mean_motion_deg_day` and
`orbital_period_yr` have **zero references** outside Module 1. So a column that
was silently useless sat beside four that were merely unused, and no check
could tell them apart. That is the same shape as "an unreachable branch is not
a verified branch": an unread column is not a validated column.

The fix is one entry in `_JPL_FIELDS`, one in `_JPL_RENAME`, one in
`_JPL_NUMERIC` (SBDB returns the epoch as a **string**, so it must be coerced
or it lands in the CSV as text), and one in `_SAFE_FIELDS`.

🚨  **`_SAFE_FIELDS` mattered more than it looks.** That fallback already
carried `ma`, so omitting `epoch` from it would have reproduced the exact
defect on precisely the runs where the primary field list had already failed,
i.e. the runs least likely to be examined closely.

⚠️  **The epoch must stay PER ROW.** Most bodies share one, but not all: a
2,000-row NEO sample returned 1,999 at JD 2461200.5 and one at JD 2455562.5,
**5,638 days apart**. A hardcoded constant would be silently wrong for exactly
the minority most likely to be interesting.

**No number moves.** Nothing reads the column; it is added so the next Stage 1
run captures it rather than requiring a second full refetch the day anyone
wants a dated launch window. The stamp moves because the output gains a column,
which is the schema half of the bump rule.

### NEOWISE now asks IRSA for an async job

`fetch_neowise` posted its ADQL to `/TAP/sync` and streamed the body. A
synchronous TAP query holds **one** connection open for the server-side query
**and** the whole ~19 MB transfer, so a proxy timeout anywhere in that window
discards the entire result, with no retry surface and no partial success.

That is not hypothetical here. The run behind the committed cislunar 2x2 saw
IRSA return `502 Proxy Error` all evening and `Source summary` read
`'NEOWISE': 0`.

The IVOA UWS pattern splits it into three phases: submit, run server-side with
nothing held open, then fetch the result from a **stable URL** that can be
re-fetched. A poll that fails is explicitly not fatal, because the job is still
running on the server, which is the entire point.

Measured against the live service on 2026-09-03, same ADQL both ways:

| path | result |
|---|---|
| `/TAP/sync` | HTTP 200, 584 bytes, 3.9 s |
| `/TAP/async` | submit 303, COMPLETED after 5 polls, 584 bytes, 5.7 s |

**Byte-identical.** Async costs a few seconds of polling on a small query and
buys the retry surface on a large one.

✅  **It can only add a way to succeed.** On any async failure `body` stays
`None` and the original synchronous block runs unchanged, so the worst case is
the behaviour this function had before. All of the existing body validation
(VOTable envelope, HTML error page, empty body, unexpected header) is untouched
and runs on whichever path produced the bytes.

New config fields: `neowise_use_async` (default `True`),
`neowise_async_max_wait_s` (default 900).

### What this release does NOT contain

⚠️  A measured Δv change was **considered and refused**, and the reasoning is
worth keeping because the measurement looked good in isolation. Module 4 takes
the entire inclination change at Earth departure; splitting it optimally saves
a median 4.87% of `dv_out` on a 38,892-row stride sample, and the split
contains the shipped rule as an endpoint so it is never-worse by construction.

Against a **Lambert oracle** with real 3-D geometry it makes the model worse in
every inclination band, because the shipped estimator carries a second, larger
error of the opposite sign:

| band | shipped error | after the split | |
|---|---|---|---|
| i < 5 deg | -1.139 | -1.288 | worse |
| 5-15 deg | -1.601 | -2.312 | worse |
| i > 15 deg | -0.533 | -2.656 | worse |

Negative means the model understates the cost. The two errors partially cancel,
the cancellation is accidental and inclination-dependent, and **removing only
the overcharge exposes the undercharge in full.** See
`research/starred-repos/FINDINGS.md` F1 and F4 for both measurements and the
validated solver they were taken with.

ℹ️  The standing consequence, which no release fixes: **the pipeline's outbound
Δv is optimistic by roughly 0.4 to 1.3 km/s**, and the whole 20-cell campaign
inherits that. It is a model limitation, not a regression, and it is recorded
here rather than fixed because fixing it correctly means both terms moving
together and a full re-measurement.

## calc v1.19.2

🚨  **`mars_orbit` PHASED ITS LAUNCH WINDOWS AGAINST EARTH**, and had done so
since v1.18.0 shipped it. One conditional, written in two places:

```python
a_dest_au = (A_MARS_AU
             if str(config.delivery_destination).strip().lower() == "mars_surface"
             else 1.0)
```

`synodic_period_yr(a_asteroid, a_dest)` returns the years between successive
departure windows, and its second argument is the heliocentric orbit the cargo
is delivered to. A depot in a 1-sol Mars orbit is reached by the **same
heliocentric transfer** as the surface 3,400 km beneath it: the same
`_asteroid_to_mars_dv_km_s`, the same transfer ellipse terminating at 1.524 AU,
the same arrival `v_infinity`. It therefore waits on the same Earth/Mars
alignment. The test named one of the model's two Mars destinations and silently
got the other one wrong.

### What it was worth

Measured on the catalog's 1,555,667 semi-major axes, on a 38,892-row stride
sample of them:

| phased against | median synodic period | mean | at the 10-yr cap |
|---|---|---|---|
| Earth, 1.000 AU, what `mars_orbit` got | 1.2976 yr | 1.3473 | 0.17% |
| **Mars, 1.524 AU**, what it should get | **3.3033 yr** | 3.4988 | 0.71% |

**The two answers differ on 99.97% of rows, and the old one is too SHORT on
99.46% of them**, by a median of 2.0079 yr and by as much as 8.2397.

✅  **The committed `mars_surface` cadence is what makes the old value visibly
wrong rather than merely different.** CLAUDE.md records a Mars campaign
repeating every **3.798 yr raw** against ~1.37 everywhere else, and names the
cause: the Earth/Mars synodic period, and a transfer that is a separate
heliocentric leg. `mars_orbit` was being handed the ~1.37 that belongs to a
destination in Earth's orbit, for a mission that flies to Mars.

The term is not decorative. `synodic_yr` feeds `window_wait_yr`
(`0.5 x synodic`), and `campaign_cadence_yr` is `max(stay, synodic)`, so it
sets how often a rig can fly, how long return propellant sits boiling off, the
programme span, and **which of the rig's two bounds retires it**. Mars is the
one destination where the calendar bound does most of the work, precisely
because the cadence is long; `mars_orbit` was being scored as though it were
not.

### The fix is a table entry, not a better conditional

`DELIVERY_ARCHITECTURES` is where a destination already declares its physical
mission, so it now declares this too:

```python
"window_phasing_au": A_MARS_AU,     # mars_orbit, mars_surface
"window_phasing_au": 1.0,           # everything riding Earth's orbit
```

and `window_phasing_au(destination)` reads it back. Everything in Earth's
system, `leo`, `geo`, `cislunar`, `lunar_surface` and `earth_surface`, phases
against 1 AU because they all ride Earth's orbit around the Sun.

⚠️  **The field is asserted at import, not defaulted.** A `.get(..., 1.0)`
would have been a silent default of the wrong value for any future destination
off Earth's orbit, which is this defect exactly. The next destination is asked
the question beside the table it is being added to, rather than in two
conditionals 4,000 lines away that name a destination it is not. That is the
same reasoning `mineral_value` v1.7.1 applied to its own silent default.

### Verification

**Six of the seven destinations are bit-identical by construction**, since
`window_phasing_au` returns exactly the `1.0` or `A_MARS_AU` the conditional
returned for them; the resolved value was checked for all seven.
`verify.py check --tag 1.17.7` passes: all four cislunar cells **139/139
columns identical**, hashes MATCH, mass ledger `0.000000000 kg`, never-worse
clean.

**`mars_orbit` changes, and that is the point.** No `mars_orbit` cell has ever
been run, so no committed measurement moves; every prediction made for it in
[calc v1.18.0](#calc-v1180--mineral_value-v180--transportation-v1130) that
touches cadence, span or the rig bounds should be read against Mars phasing
now.

## calc v1.19.1

**No number moved.** Console output only: no CSV byte changes, and the four
cislunar cells are bit-identical.

**`stamp_check` had been crying wolf on every run since v1.17.8 shipped it two
releases earlier, and the action it recommended was the destructive one.**

The check compares the `pipeline_version` stamped in an upstream CSV against
the module that wrote it, so a write that silently failed to land is caught on
the next run. That is what it was for. What it actually did was compare **every
frame in `catalogs`** against `TRANSPORT_CONFIG`, and that dict holds
`asteroids` (written by Module 1) and `minerals` (Module 2) alongside the four
Stage 3 tables. A Module 1 version can never equal a Module 3 version, so:

```
     WARN  Module 3 catalog was written by a DIFFERENT transportation build
          * asteroids.csv stamped 1.1.0
          * minerals.csv stamped 1.7.1
        -> Re-run Stage 3 (transportation) before trusting any number below
```

Three things wrong, and the third is the one that matters:

1. **The wrong comparand** for two of the six files.
2. **The wrong remedy named.** Re-running Stage 3 cannot change what Module 1
   stamped into the asteroid catalog.
3. 🚨  **The remedy is the single most destructive action in this repo.**
   CLAUDE.md carries a section titled "RUNNING STAGE 2 OR STAGE 3 DESTROYS
   EVERY BASELINE YOU HOLD", written after somebody did exactly that on
   2026-08-23 and could not get the prices back. So a check written to enforce
   the version discipline was, on every single run, advising the reader toward
   an irreversible refetch, for two files it was misreading.

**A check that cries wolf toward a destructive remedy is worse than no check**,
and this is the same family as the harness bugs in
[what "no number" claims rest on](#what-no-number-claims-rest-on): a broken
checker looks exactly like a broken release.

### What it does now

`_CATALOG_PROVENANCE` maps each catalog key to the stage that writes it and the
config global carrying that module's version, and `load_all_catalogs`
**asserts** the map names exactly the catalogs it builds. The assert is in the
loader rather than in the check, because the loader is where the two can drift:
that dict is the definition and the map is the description, and a catalog added
without a map entry would otherwise be silently unchecked forever. A key with
no entry is now reported rather than skipped.

The wording changed as much as the logic. It names the right stage per file, and
it reports rather than instructs:

```
     WARN  6 upstream CSV(s) were written by a different build of the module
           that owns them:
          * asteroids.csv stamped 1.1.0 - Stage 1 in this process is 1.1.1
          * minerals.csv stamped 1.7.1 - Stage 2 in this process is 1.9.0
          * propellants.csv stamped 1.12.1 - Stage 3 in this process is 1.14.0
        -> This may be DELIBERATE. Several releases changed no CSV byte and
           chose not to re-run their stage; read the release note first.
        -> If you do re-run Stage 1, 2 or 3, it REFETCHES and overwrites the
           only copy of its CSV, and every verify.py baseline stops
           reproducing. Copy asteroid_pipeline/*.csv first.
```

⚠️  **It still fires on the current tree, and that is now correct.** catalog
v1.1.1 and transportation v1.12.1 both changed no CSV byte and deliberately did
not re-run their stage, and v1.13.0 / v1.14.0 added reference rows on the same
call. **The check cannot tell a deliberate lag from a write that failed to
land**, because both look like "the file predates the module", so it states the
fact and says where the answer is instead of prescribing a fix it cannot
justify. That limit is now in the docstring rather than discovered by the
reader.

The two documented limits are unchanged: it is a **diagnostic, not an import**,
so a standalone `calc.py` run where the upstream configs do not exist skips
each comparison silently rather than inventing one; and it still cannot see an
edit that did not bump a version.

**Verified**: `verify.py check --tag 1.17.7` passes, all four cislunar cells
139/139 identical, hashes MATCH.

⚠️  **Noticed and deliberately not taken**, so nobody finds it and assumes it
is a bug: v1.19.0 added `_V_LEO_KM_S` and `_V_ESC_LEO_KM_S` at module scope for
the GEO capture, and `_leo_departure_dv_km_s` and `_cislunar_capture_dv_km_s`
still derive the same two values inline, so there are now three copies of
`sqrt(mu / R_LEO)`. They **cannot drift**, being one expression over one
constant rather than the two-place derivations CLAUDE.md's defect class 4 is
about, and consolidating them is bit-safe because hoisting an identical
expression re-associates nothing. It is left alone because it is a performance
change to the hottest function in the model, worth two `sqrt` per call, and
this repo's rule is that those go in their own measured release rather than
inside one arguing bit-identity.

## calc v1.19.0 / mineral_value v1.9.0 / transportation v1.14.0

**No number moved, and nothing has been measured yet.** A seventh
`delivery_destination`, `geo`, and no value at any of the six that existed.
**No `geo` cell has been run.**

**It is the only destination in this model with a paying customer today.**
Roughly 550 active geostationary satellites, and MEV-1 and MEV-2 have docked
with and station-kept commercial GEO spacecraft for real money. Every other
destination in the table is an architecture study.

### Two plane changes, and they must not be reconciled

GEO is the first destination that pays for **inclination**, and the model
carries two different figures for what is nominally the same apogee burn:

| the burn | plane change | Δv |
|---|---|---|
| coplanar, for reference | 0 deg | 1,477 m/s |
| a kilogram **arriving** from an asteroid | 23.44 deg, ecliptic to equator | **1,730 m/s** |
| a kilogram **launched** from Earth | 28.5 deg, a Canaveral parking orbit | **1,836 m/s** |

Module 2 prices the launched kilogram, because launch cost avoided is what
in-space material is worth; Module 4 prices the arriving one. **Making them
agree would put a launch site's latitude into an interplanetary trajectory.**
Both are combined by the law of cosines rather than added, which is the other
thing intuition gets wrong here: a burn that changes speed and direction at
once costs less than doing both separately.

### Capture is a search, because neither route always wins

`_cislunar_capture_dv_km_s` has one answer. `_geo_capture_dv_km_s` prices two
and takes the cheaper:

| v_inf | direct capture at GEO | Oberth at perigee, then circularise |
|---|---|---|
| 1 km/s | **2.046** | 2.545 |
| 3 km/s | **2.749** | 2.901 |
| 5 km/s | 3.997 | **3.582** |

**The crossover is at v_inf = 3.585 km/s**, and the reason is the apogee burn.
A cislunar depot is captured into by *binding* an ellipse, 450 m/s. GEO has to
be *circularised* into, which is four times that and does not fall with
arrival speed, so the Oberth benefit has less to work with. Cislunar remains
the cheapest destination to reach from an asteroid: 0.96 km/s against GEO's
2.05 at best.

⚠️  **Aerocapture here is not an aerobrake trim.** At LEO drag does the whole
job and the propulsive residue is 100 m/s; at GEO drag can only lower the
apogee, and circularising there is still **1.737 km/s** of real burn, flat in
v_infinity. Copying `DV_AEROBRAKE_TRIM_KM_S` across would understate a GEO
arrival by 17x.

### The market is the narrow one, and the argument is new

`geo` is priced at **$12,526.34/kg**, between cislunar and mars_orbit. What
separates it is the utility table, and it is **the first destination whose
overrides run downward on the metals and the rock rather than on the
volatiles**:

| | at `geo` | at `cislunar` |
|---|---|---|
| water | 0.80, **$10,021/kg** | 1.00, $10,810/kg |
| iron | 0.15, **$1,879/kg** | 0.70, $7,567/kg |
| olivine | 0.05 | 0.25 |
| carbon | 0.05 | 0.40 |

✅  **That is a different ARGUMENT from the lunar and martian blocks, not a
different number.** Those are about local **supply**: a settlement standing on
a crust digs up its own water and iron, so imported material competes with
local mining. Nothing is mined at GEO and nothing ever will be. These
discounts are about local **demand**, which is the other half of what the
table means. Utility is "how good a substitute 1 kg of this is for a
**launched** kg here", and nobody launches a kilogram of copper to
geostationary orbit: there is no factory 36,000 km up, no crew, and no
construction site. So GEO is a volatiles destination and nothing else.

Ni / Co / Cu are discounted here where the two surfaces deliberately leave
them alone, and that is the same distinction: those overrides are about there
being no local **ore**, this one is about there being no local **factory**.

**Demand is 40,000 kg/yr**, the only row of that table anchored on hardware
that exists: ~550 satellites at roughly 70 kg/yr of station-keeping
propellant. That makes it the smallest in-space market in the model and the
one most likely to saturate, **which is the point of having it**.
`earth_surface` is the destination where saturation is numerically inert and
100% of rows run to the fleet ceiling, and nothing anchored the other end.

### Verification, and one thing not measured

Across a 270-point grid of orbital elements, a 0.6-5.2 AU x e 0.0-0.95 x
i 0-80 deg, **6,930 pre-existing leg values compare bit-for-bit against
v1.17.8 with zero mismatches**, with `geo` and `mars_orbit` contributing four
new keys and nothing else. The six existing destinations reprice to the cent.

✅  **`verify.py check --tag 1.17.7` passes with both destinations in
place**: all four cislunar cells **139/139 columns identical** and hashes
MATCH (`4184f13cf57a6df7` / `66d88054984b014a` / `b88b5dac5d2fe43d` /
`2a4f610ec97bf6f2`), mass ledger `0.000000000 kg` on all four, never-worse
clean at the committed medians (+39.5% beneficiated, +42.5% searched), and
Stage 2's 31 rows recompute identically at cislunar. That is the end-to-end
form of the grid check above: adding a destination moved nothing.

⚠️  **The per-row cost of the new legs is NOT established, and the honest
answer is that the A/B did not resolve on this host.** `_transfer_legs_for_apsis`
computes every destination's legs unconditionally, as it always has, so a
cislunar run now derives a GEO capture it will never read. In isolation
`_geo_capture_dv_km_s` measures a stable **1.29 us per call** and runs twice
per row, which bounds the addition at roughly **3-4 us/row, ~5 s on a full
1.55 M-row pass**, against a 733 s raw cell. But the end-to-end A/B swung
between 1.22x and 2.35x across fifteen alternating passes, and **the unchanged
build alone varied 2x between passes inside one process**, so no ratio from it
is worth committing. THE SAMPLING RULE's cousin: a benchmark whose control
moves 2x is not measuring the treatment.

Making the legs conditional on the destination is the obvious fix if it turns
out to matter, and it is deliberately **not** taken here: it changes control
flow in the hottest function in the model, and belongs in its own measured
release rather than inside one whose whole claim is that it moves no number.

## calc v1.18.0 / mineral_value v1.8.0 / transportation v1.13.0

**No number moved, and nothing has been measured yet.** This release adds a
sixth `delivery_destination`, `mars_orbit`, and changes no value at any of the
five that existed. **No `mars_orbit` cell has been run**; the figures below are
derivations and table entries, not results, and the 20-cell campaign is
untouched.

**A depot in Mars orbit is the same heliocentric transfer as `mars_surface`,
stopped one leg early**, which is why it costs three tables and two return legs
rather than a new transfer model. `_asteroid_to_mars_dv_km_s` already computed
the arrival at Mars; what is new is a capture into a **1-sol elliptical
staging orbit** (250 x 33,793 km, NASA DRA 5.0) instead of a circularisation
into a 200-km one, and no descent after it.

The orbit is chosen on the argument NRHO is chosen on in cislunar space:
capture only has to **bind** the ellipse, and the burn happens deep at
periapsis where Oberth pays. Its period is 24.60 h against a sol's 24.62.

| at a Hohmann arrival, v_inf 2.65 km/s | Δv |
|---|---|
| capture into the 1-sol orbit | **0.90 km/s** |
| circularise into a 200-km orbit | 2.10 km/s |

That 2.10 reproduces Module 3's independently-sourced "Low Mars orbit → Earth
(TEI)" figure of 2,100 m/s from the geometry, which is the cross-check that the
0.90 is right too.

**What separates the two Mars destinations is four things, and only the first
is Δv:**

| | `mars_orbit` | `mars_surface` |
|---|---|---|
| launch cost avoided | **$13,496/kg** | $45,105/kg |
| kg in LEO per kg delivered | **3.17** | 10.61 |
| entry-survival fraction | none, nothing enters | 0.30 (MSL / Perseverance) |
| return vehicle | berthing adapter, $60k/kg | lander, $200k/kg |
| downleg to Earth | 900 m/s, **$30,150/kg** | 6,200 m/s, $96,394/kg |
| utility profile | **the base one** | the ISRU-discounted one |

✅  **The last row is the point of the destination.** The `mars_surface`
overrides exist because a settlement standing on a crust digs up its own water,
iron and rock, so asteroid material competes with local mining. A depot in a
1-sol orbit competes with nothing of the kind: everything martian is 3,400 km
down a well that costs 4,100 m/s of ascent to climb, which is **more than the
3,600 m/s of TMI that brought the cargo from Earth**. So the alternative to
importing a kilogram there is launching that kilogram from Earth, which is the
exact condition `IN_SPACE_UTILITY`'s base profile is calibrated on, and
`IN_SPACE_UTILITY_BY_DESTINATION["mars_orbit"]` is deliberately `{}`.

⚠️  **The empty dict will read as an oversight next to the block below it, and
copying `mars_surface`'s overrides up into it would destroy the destination's
meaning.** The ISRU discount that carries the `mars_surface` result is not a
property of Mars; it is a property of being **on** Mars, and this destination
is the control that says so.

The downleg row is the second consequence. A commodity with no in-space market
is valued by flying it home, and from the surface that route costs more per
kilogram than any price in the catalog, so the PGMs are worth **zero** at a
Mars base. From orbit the same kilogram routes home for $30,150 and they are
worth something again.

**Verified bit-identical where it has to be.** `_asteroid_to_mars_dv_km_s`
gained two keys and no arithmetic was re-associated; across a 270-point grid of
orbital elements spanning a 0.6-5.2 AU, e 0.0-0.95, i 0-80 deg, **6,930
pre-existing leg values compare bit-for-bit against v1.17.8 with zero
mismatches**, and the only difference is the two added keys. Stage 2's five
existing destinations reprice to the cent.

✅  **`verify.py check --tag 1.17.7` passes**, all four cislunar cells 139/139
identical with hashes MATCH; the full result is recorded under
[the `geo` release](#calc-v1190--mineral_value-v190--transportation-v1140),
which was verified with both destinations in place.

⚠️  **Two re-runs are owed before this destination can be measured, and both
destroy baselines.** Stage 3 must be re-run for the three new Δv rows to reach
`delta_v_segments.csv`; Stage 2 must be re-run at `--destination mars_orbit` to
price a catalog for it. Both re-fetch. Copy `asteroid_pipeline/*.csv` first; see
CLAUDE.md, "Running Stage 2 or Stage 3 destroys every baseline you hold".

⚠️  **Neither is urgent, because nothing downstream reads the Δv table.**
Module 4 derives every Δv it uses from orbital elements; `DELTA_V_REFERENCE` is
the citation home and the cross-check, which is why the three new rows are
there. `mars_orbit` is fully usable against the Stage 3 CSVs as they stand.

❗  **Found while checking that claim: `stamp_check` has been crying wolf since
calc v1.17.8 shipped, and the action it recommends is the destructive one.** It
compares `TRANSPORT_CONFIG.pipeline_version` against **every** frame in
`catalogs`, including `asteroids` (1.1.0) and `minerals` (1.7.1), neither of
which can ever equal a transportation version, and then prints "Re-run Stage 3
(transportation)". A check written to enforce the version discipline therefore
recommends, on every run, the one action CLAUDE.md documents as destroying every
baseline you hold. It fired before this release and is not caused by it. Not
fixed here: a version-stamp check is not a delivery destination, and mixing them
would put a behaviour change inside a release whose whole claim is that it moves
no number.

## calc v1.17.8

**No number.** Four cells 139/139 columns bit-identical against the committed
v1.17.7 baseline, all four hashes MATCH. The stamp moves so a catalog still
names the code that built it.

Closes the **value half** of the upstream-staleness hole `CLAUDE.md` has listed
as open since v1.14.0. `schema_check()` asks whether the Module 3 columns and
rows this version reads are PRESENT; it passes cleanly on a catalog whose
**values** are a release out of date, because editing a density, a status or a
boil-off rate leaves the schema identical.

🚨 **That is not a hypothetical, and it has already cost a full measurement
pass.** During v1.12.0 the argon rows were rewritten, Stage 3 was re-run, the
CSV did not actually land, and two full-catalog runs plus a determinism sweep
were measured against the table that was being replaced. Nothing anywhere said
so. The documented mitigation was to read Stage 4's row counts against what
Stage 3 reported writing, by eye, on every run: the kind of habit that works
until the day it matters.

`stamp_check()` compares the transportation `pipeline_version` **stamped in
each Stage 3 CSV** against the Module 3 in this process. It needed no new
column, because Stage 3 has stamped its output all along and nothing had ever
read it back. What it really does is turn *"changing any number a run produces
means bumping"* from a rule someone has to remember into one the loader
enforces on the way past.

⚠️ **It is a diagnostic, not an import.** `TRANSPORT_CONFIG` exists only when
both modules share a process, which is `master.py`, the normal path. A
standalone `calc.py` run cannot know what Module 3 currently says, and it stays
silent rather than inventing a complaint it cannot support: the modules hand
off through CSVs on disk and must not grow an import edge for a warning.

⚠️ **It cannot see an edit that did not bump the version.** The rule is
one-directional, so a value changed without a bump still passes. What this
closes is the case where the discipline was followed and the write silently did
not land, which is exactly the v1.12.0 failure.

## mineral_value v1.7.1

**No number.** All 31 rows of the Stage 2 catalog recompute identically, and the
four Stage 4 cells are bit-identical. The stamp moves so a catalog still names
the code that built it.

The first audit pass Stage 2 has ever had, and it found one thing. A commodity's
share of a depot's import budget is looked up as
`_COMMODITY_CLASS.get(name, "shielding")`, and three rows had no entry, 
**sperrylite (PtAs₂), laurite (RuS₂) and native-pgm**. They were taking the
shielding share, **15% of a destination's entire import budget**, where the
eight PGM *elements* all take the trace slice at **0.05%**. That is 75,000 kg/yr
at LEO against 250, a factor of 300, for the ore minerals of exactly those
metals.

It is inert today, and that is why it survived: their in-space utility is 0.0 at
every destination, so the price router always ships them to Earth and the class
is never read. But the settlement catalyst market that would make it reachable
is recorded in `CLAUDE.md` as *considered and rejected*, not impossible, so
this is the same shape as the RTG branch: **an unreachable branch is not a
verified branch.** Reclassified to trace, with an assert that now fails at
import if any commodity is unclassified.

Measured and deliberately not fixed: **`nickel-iron` has no terrestrial market
ceiling**, so at `earth_surface` it never saturates, and it is one of only four
phases Stage 4 sells. Correcting it to world pig-iron production moves the
saturation multiplier by 7.7×10⁻⁸ at one mission's output and 7.7×10⁻⁵ at
programme scale: nothing, but enough to break bit-identity on a destination that
had not been re-measured since calc v1.14.0.

⚠️  **Two days later it was, and that re-scopes the item rather than closing
it.** The 2026-08-24 campaign measured all four `earth_surface` cells, and it
also found that market saturation is **numerically inert** there, the
multiplier departs from 1.0 by a median of 2.3e−11, so 100% of rows run to the
fleet ceiling. Costing a missing ceiling against a *single mission's* multiplier
was therefore the wrong scope: with the search on, a missing ceiling changes the
**shape** of the objective in N rather than its level, and a shape change has no
size. Still not fixed, and if `earth_surface` is ever re-measured for another
reason, take it in that pass.

Stage 1 was audited in the same pass and needed no changes. Its taxonomy table
covers the real population to **99.997%**, of 75 distinct spectral types across
1.55 M rows, only `Z` (36 rows) and `U` (4) resolve to neither an exact entry
nor the root-letter fallback. **53 rows in total (0.0034%)** end with no
`comp_metal_fraction` and are skipped by Stage 4, and the cascade fails safe by
excluding them rather than mispricing them: an unresolved type lands on
`TAXONOMY_COMPOSITION["Unknown"]`, whose fractions are `None`.

## calc v1.17.7 / transportation v1.12.1

**No number, and for once that is not the point.** Every stamp before this one
went after cost, or a default, or dead code. This one fixes a **defect**, and
one that no cell in this repo could have shown, because the run that shows it
has not been made since v1.16.0.

**A cache grew without bound.** `_CALENDAR_CACHE`, the hand-rolled dict this
release replaced with `_calendar_multipliers_cached`, memoised a pair of
programme calendar multipliers on `(campaigns-per-ship, cadence, WACC)`. The first two of
those are small; the third, `cadence`, is `max(stay, synodic period)`, a fresh
float for **every candidate mission**. So unlike every other memo in the module,
which reaches a ceiling and sits there, this one grew **linearly with the
catalog**: ~45 entries per catalog row, or 3,983 / 17,729 / 36,071 entries at
caps of 100 / 400 / 800 rows. On a full-catalog default cell that projects to
**~70 million entries and 11-18 GB**, against a documented run peak of ~6 GB.

**The retention was buying 0.1 pp.** Replaying the real 223,538-call sequence
through bounded LRUs, all reuse turns out to be local to one candidate mission, 
v1.17.5's per-candidate rig cache already absorbs the cross-option traffic:

```
unbounded     hit rate 83.9%   retained 36,071 entries
maxsize 1024  hit rate 83.9%   retained  1,024 entries
maxsize   64  hit rate 83.8%   retained     64 entries
```

Now `functools.lru_cache(maxsize=1024)`, confirmed flat at 1,024 entries at
every cap with the hit rate unchanged. **This cannot change an output value by
construction rather than by rounding**; it is a memo of a pure function, so
evicting an entry only forces recomputation of the identical float. That makes
it the one shape of optimisation this project can take for free, unlike the
arithmetic reorderings it has repeatedly declined. It is also *faster*:
`lru_cache` hashes in C, 180 → 91 ns per hit, and bounding costs nothing against
`maxsize=None`.

**Two smaller items.** `_load_csv` now reads with `low_memory=False`: not for
memory, but because the default reader infers dtypes from *chunks*, so the dtype
depends on how values fall across them, and it emitted a `DtypeWarning` on every
single load (a warning that always fires is one nobody reads). Measured neutral
first: 0 of 46 columns change dtype or value. And in Stage 3, the two propellant
sanity bands selected rows with `.astype(bool)` on a flag that reads `NaN` as
**True**, so a future propellant row omitting it would be silently classed as a
sail and dropped from both checks, the trap this repo already documents, in the
one place it had not been fixed. It is now `.ne(True)`, which is total across
both dtypes; the obvious `.fillna(False).astype(bool)` was written first and
rejected, because pandas raises a deprecation warning on the object path, that
is, exactly when the fix would fire.

Verified with the newly committed `verify.py` rather than a harness rebuilt from
memory; see [Verifying a change](README.md#verifying-a-change), and note that writing
that file turned up **five** fresh harness bugs of its own, three of them
producing the identical "columns DIFFER against a byte-identical hash" symptom
from three unrelated causes.

## calc v1.17.6

**No number.** A performance release on the same contract as v1.10.1, v1.14.1,
v1.14.2, v1.17.1, v1.17.2, v1.17.4 and v1.17.5; the stamp moves so a CSV still
names the code that produced it, and every measured cell stands as measured.

Three releases in a row went at the **programme ladder**. This one goes at the
**per-row walk**: the work every one of 1,555,618 catalog rows pays whether or
not it turns out to be evaluable, which makes it the first performance stamp
here worth more on the *raw* cell than on the default one.

**Composition is a per-taxonomy fact, and it was being derived per row.** The
three functions that price an asteroid's material: the bulk blend, the phase
table and the purity ceiling; read five values off the row and nothing else,
and all five come from Module 1's taxonomy: 76 spectral types collapse to about
**25 distinct composition tuples across 1.55 million rows**. They were walking
the mineral table three times per asteroid, with a `pandas.isna` on a scalar per
entry, to re-derive one of a couple of dozen answers. Memoised on the
composition: **14.84 → 1.21 µs**, **13.97 → 1.25 µs** and **27.66 → 1.28 µs**
per row, or ~88 s off every full beneficiated pass. This is the same finding
v1.17.4 made on *both sides* of the CSV boundary, now found in the place between
them: **a column with few distinct values and one Python call per row.**

**Six smaller items, all the same sentence.** The refusal helper inside the
rocket-equation solver was a nested `def`, rebuilt on all ~500,000 calls of the
hottest function in the model (~5% of it). The programme ladder itself is a
function of the rig's trip life and the config, and was being rebuilt per
candidate (~3.6% of the default cell). The vehicle's LEO capacity was derived in
three separate places, once per candidate, for seventeen numbers fixed for the
run. The Δv options, the per-propellant constants, and five reliability table
rows were each asked for at a finer granularity than they have answers.

| cell | HEAD | **v1.17.6** | speed-up | per-row |
|---|---|---|---|---|
| raw, 6,000 rows | 18.61 / 19.15 s | **16.28 / 16.14 s** | **1.14-1.19×** | **1.15×** |
| beneficiated, 800 rows | 13.49 / 13.73 s | **12.96 / 12.81 s** | **1.04-1.07×** | **1.05×** |
| raw + search, 3,000 rows | 16.71 / 16.58 s | **14.42 / 14.33 s** | **1.16×** | **1.18×** |
| beneficiated + search (default), 800 rows | 22.81 / 22.55 s | **20.51 / 20.45 s** | **1.10-1.11×** | **1.12×** |

Interleaved A/B, both builds in one process, cells alternated, best of 3, run
twice.

🚨 **This is the first release here whose ratio depends on the row cap, and
the caps above are deliberately large.** At the 150/400-row caps every previous
release measured itself on, the same build honestly reads **1.03-1.10×**; a
capped run pays a fixed ~1.6 s of catalog integrity check and pre-filter probe
that does not move and does not scale. **Quote the cap with the ratio.**

Verified the way every release here is: four cells 139/139 columns bit-identical
against HEAD with sha256 MATCH (less both provenance columns), and the four
hashes are the ones v1.17.4 committed, so they now reproduce across two
releases; pre-filter on vs off identical on all four; serial vs 8 workers
byte-identical on the two searched cells, matching v1.17.4's committed hashes;
mass ledger exact at 0.000000000 kg; both never-worse invariants holding with
zero exceptions, the searched-vs-unsearched median landing on +42.5% against the
committed full-catalog +42.4%.

## calc v1.17.5

**No number.** A performance release on the same contract as v1.10.1, v1.14.1,
v1.14.2, v1.17.1, v1.17.2 and v1.17.4; the stamp moves so a CSV still names
the code that produced it, and every measured cell in this project stands as
measured.

Third release in a row aimed at the **programme ladder**, which is where
v1.17.0's default flip put the work: it prices a median of ~42 programme
options for every candidate mission, so anything re-derived per option is
re-derived forty times to change three numbers.

**One cache entry now carries the whole W-dependent block.** The rig cost
shares and the programme-calendar multipliers are a function of how many
campaigns one rig flies, of W, and of a prologue that is fixed for the
candidate. They are not a function of N. With W running `1 … trips` and
`trips` capped at 5, ~42 options were asking for at most ten distinct answers.

🚨 **CLAUDE.md had already measured this item and declined it at 3.2%.** What
moved it over the bar was not a re-measurement but the *neighbour*: the
calendar multipliers sixty lines below share the same key, and v1.17.4 had just
memoised them separately. Folding both into one entry makes the second lookup
disappear rather than survive. **Price the block, not the line.**

**Three smaller items, all of them repetition rather than arithmetic.** The two
O(N) memos (`learning_curve_factor`, `mining_success_probability`) were building
their dictionary keys in Python: two conversions and a tuple allocation before
the lookup started, at 455,094 calls apiece, and now hash in C via
`functools.lru_cache`: 159 → 92 ns and 249 → 131 ns. `_objective_key` ran
`str(x).strip().lower()` on all 457,776 calls to re-derive one boolean from a
config field fixed for the run. And `isru_feed_kg_per_kg_propellant` re-answered
a per-*propellant* question once per candidate: four rows in five fall through
to a legacy name test, a string normalisation plus a substring scan, to
conclude "no".

| cell | HEAD | **v1.17.5** | speed-up |
|---|---|---|---|
| raw, search off | 1.186 s | **1.175 s** | **1.01×** |
| beneficiated, search off | 2.260 s | **2.256 s** | **1.00×** |
| raw, search on | 2.262 s | **2.127 s** | **1.06×** |
| beneficiated + search (the default) | 4.283 s | **4.029 s** | **1.06×** |

Interleaved A/B, both builds in one process, cells alternated, best of 4.

🚨 **This is the smallest performance stamp in the project, and the flatness is
the finding.** Every item removes work that only exists when a ladder exists,
so both search-OFF cells are inert and should be. Six perf releases have now
run through this search; what is left in the ladder is per-option overhead
measured in tens of nanoseconds. **Do not expect another 1.5× from this path.**
(v1.17.6 did not get one from it; its 3.6% ladder item is the ladder being
*rebuilt* per candidate, not anything inside a rung.)

Verified the way every release here is: four cells 135/135 columns
bit-identical against HEAD with sha256 MATCH (less both provenance columns, 
`pipeline_version` *and* `catalog_date`); pre-filter on vs off identical on all
four; serial vs 8 workers byte-identical; mass ledger exact at 0.000000000 kg;
both never-worse invariants holding with zero exceptions.

**Also: one dead constant removed** (`AU_KM`, unreferenced across all four
modules, `ui.py`, `ui_meta.py` and `build_master.py`), and a fresh mechanical
scan of every top-level definition, dataclass field and import found nothing
else, v1.17.3's conclusion holding one release later.

## calc v1.17.4 / catalog v1.1.1

**No number.** A performance release on the same contract as v1.10.1, v1.14.1,
v1.14.2, v1.17.1 and v1.17.2; the stamp moves so a CSV still names the code
that produced it, and every measured cell in this project stands as measured.

Two findings, in the two places five previous performance releases never
looked: the **catalog load**, and **pass 2** of the sizing loop.

**Nobody had profiled the load.** `comp_minerals` is a list-column that pandas
reads back as a string, and Stage 4 was `ast.literal_eval`-ing it once per row.
Composition is assigned from the spectral taxonomy, so that column takes **25
distinct values across all 1,555,667 rows**: 1.55 million parses to produce
twenty-five answers, costing more than the 862 MB CSV read in front of it.
`integrity_check` then walked the same 1.55 M lists to build a set of fourteen
names. Both now go by distinct value: **13.0×** on the parse, **3.2×** on the
walk, and the parsed column verified identical element for element.

**The pre-filter refuted at pass 1 and never asked about pass 2.** v1.14.1's
filter is sound and its argument is that pass 1 is the loop's most optimistic
pass. Measured on the real population, of 219,054 candidate solves **162,816
(74.3%) die on pass 2**: the first pass that flies the electric stage pass 1
has just sized, which on an electric mission is tonnes. That stage is the same
at every concentration ratio and every power source, so the identical
refutation was being re-derived 8 to 16 times. Asking once per (vehicle ×
propellant × Δv × ISRU) cuts candidate solves **219,054 → 32,342** and cascade
solves **500,860 → 183,677**.

🚨 **It is a decision, not a bound.** Viability is monotone decreasing in
`hardware_kg` and in `r_ret`, and both only grow from pass 1 to pass 2; the
plant is ≥ 0, and the hold is floored at `station_keeping_floor_yr`. Nothing is
approximated, which is what separates this from the branch-and-bound on the
objective that CLAUDE.md still warns against.

| cell | HEAD | **v1.17.4** | speed-up |
|---|---|---|---|
| raw, search off | 1.854 s | **1.223 s** | **1.52×** |
| beneficiated, search off | 4.901 s | **2.486 s** | **1.97×** |
| raw, search on | 3.160 s | **2.369 s** | **1.33×** |
| beneficiated + search (the default) | 6.533 s | **4.157 s** | **1.57×** |
| *load + integrity check* | *30.38 s* | ***15.36 s*** | ***1.98×*** |
| *row → dict walk, per row* | *61.0 µs* | ***17.7 µs*** | ***3.44×*** |

Interleaved A/B, both builds in one process, cells alternated, best of 3.

**Every row was converted through a pandas Series it did not need.** Both the
serial loop and the workers walked the catalog with `iterrows()`, and
`_row_to_dict` threw the Series away: 61 µs a row against **17.7 µs** for
`to_dict("records")` over a 256-row block. That is ~50 µs on every catalog row
whether or not it is evaluable, so ~67-78 s a pass, about **5-6% of the raw cislunar
cell**. Value- and type-preserving, checked cell by cell over 20,000 rows.

**And the same finding upstream, shipped as catalog v1.1.1.**
`enrich_composition` resolved everything keyed on `spectral_type` once per row,
nine composition fields, two capitalisation passes, the PGM multiplier, twelve
`.apply()` passes making ~19 M Python calls to produce the ~800 answers that 76
taxonomy classes can give. **9.09 s → 2.35 s**, all 12 derived columns
identical. It is the *same column* Stage 4 fixes at the other end of the CSV
boundary, which is the useful part: the pattern to look for is **a column with
few distinct values and one Python call per row**, and this pipeline had it on
both sides of its own output file.

🚨 **Two fast options were measured and rejected.** `pd.read_csv(engine=
"pyarrow")` takes the 862 MB read from 17.9 s to **3.7 s** with identical
dtypes, and rounds floats differently in the last ULP, moving
`estimated_mass_kg` by a relative 1e-13. Physically nothing, and fatal: mass is
what the ranking runs on and every release here is argued from bit-identity.
And `builtins.max` is **not** worth inlining; the "~6× cheaper" figure this
project has quoted since v1.14.2 is stale, because Python 3.13 specialises
two-argument `max`; re-measured it is 1.2-2.4×, so the whole item is ~0.6%.

⚠️ **The shape is the opposite of v1.17.2's.** That release is inert with the
search off and worth 1.45× with it on, because it removes ladder work; this one
lands on the mass cascade, so it is worth most where there is *no* ladder. And
the load saving does not scale with the row cap at all; it is half the wall
clock of a 400-row cell and 0.2% of a full beneficiated one. **A single ratio
for this release is meaningless without the row count.**

Verified: four cells 139/139 columns bit-identical with sha256 MATCH; prune on
vs off and stage 2 active vs neutralised both identical on all four; serial vs
8 workers byte-identical with the search on; mass ledger exact; both
never-worse invariants hold. And pairwise, **every one of 20,533 tuples the
new stage killed was then solved in full at every power mode and every ratio,
and none produced a mission.** That last check is the one that matters: a
filter that is too tight drops a candidate without changing any row count, so
no output diff could see it.

## calc v1.17.3

**No number, and nothing was meant to get faster either**: a cleanup stamp.
Two dead functions removed, two live duplications collapsed to one definition
each. calc `1.17.2 → 1.17.3`, master `1.20.2 → 1.20.3`.

**Two functions had no caller.** `low_thrust_burn_time_yr` and
`asteroid_dv_m_s`, neither referenced in four releases across all four modules,
`ui.py`, `ui_meta.py` and `build_master.py`. ⚠️  The first one's section comment
carries the **Dawn validation** and was kept, re-anchored on
`ep_power_required_w`, the same relation solved for power rather than time.
Do not delete the comment because the function under it went.

🚨 **`tank_frac` was still derived twice, and a note said it was not.** v1.14.2
recorded "one derivation now, two readers" and had in fact *moved* the second
copy: two functions each divided `tank_kg_per_L` by `density_kg_per_L`, ten
lines apart, the second under a comment saying it matched the first "exactly".
One `_tank_frac_per_kg` now. The shape is worth more than the fix, **a note
that documented an intention as an accomplishment**, which survived a release
whose entire argument was bit-identity, because nothing a hash can see was
wrong. *Check that a de-duplication claim names ONE surviving definition before
believing it.*

The phase walk existed three times; two of them now share `_phase_prices`.
⚠️  The third, `asteroid_bulk_value_usd_per_kg`, is deliberately **not** folded
in: it admits a fraction of exactly 0.0 where the other two skip it. Unifying
it would be numerically negligible and would still cost the bit-identity every
release here is argued from.

🚨 **This release found the `catalog_date` trap.** An earlier pass of the four
cells matched on 140 columns with only `pipeline_version` dropped; a later pass
reported the two *beneficiated* cells as differing, and the whole difference was
`catalog_date`; **midnight had fallen between the raw cells and the
beneficiated ones.** That reads exactly like a defect confined to the
beneficiation path. A CSV diff must strip **every** provenance column, and there
are two. A full beneficiated cell is hours, so a full-catalog 2×2 cannot be run
inside one calendar date and any comparison of those cells will hit this.

A mechanical scan found no unused imports, no unused config fields, no
unreachable statements and no duplicate top-level definitions in any of the
four modules. The remaining duplication in this codebase is semantic, not
structural.

## calc v1.17.2

**No number.** A performance release, second in a row aimed at the programme
ladder, which is where v1.17.0's default flip put the work. calc
`1.17.1 → 1.17.2`, master `1.20.1 → 1.20.2`.

🚨 **The headline is the shape of the table, not its best number.** This is the
first performance release in the project that is *inert* on some cells and
worth 1.45× on others:

| cell | HEAD | **v1.17.2** | speed-up |
|---|---|---|---|
| raw, search off | 1.928 s | 1.944 s | **0.99×** |
| beneficiated, search off | 5.052 s | 5.064 s | **1.00×** |
| raw, search on | 5.222 s | **3.597 s** | **1.45×** |
| beneficiated + search (the default) | 12.686 s | **9.250 s** | **1.37×** |

Both items remove work that only exists when a **ladder** exists, so a run with
the programme search off gains nothing and should not be expected to. Every
earlier perf stamp moved every cell. **Do not quote one number for this one.**

**`mission_cost_usd` was solving the same problem forty times.** The ladder
varies programme size and campaigns-per-ship and nothing else, yet the whole
cost cascade ran per option: ~10 `max()` calls, ~6 dict lookups, ~15 `float()`
conversions and a 22-tuple unpack, forty times over, to change three numbers.
Split into an N-independent prologue and an N-dependent tail.

🚨 **v1.17.1 named this change and refused it, on a claim that was wrong.** "It
re-associates the final sums" is true of a naive split and false of the
arithmetic as written: every N-dependent line factors as
`<N-independent base> * lc`, and Python already evaluates `a * b * lc` as
`(a * b) * lc`, so hoisting `a * b` into a name is the same two operations in
the same order. The three sums that genuinely interleave N-dependent and
N-independent terms are restated verbatim in the tail. **The tell was that a
mechanism had been asserted in prose with no line of arithmetic quoted next to
it.**

**The saturation sum is a function of fleet size and was priced per option.**
The ladder crosses fleet with campaigns-per-ship, so ~40 options run over ~8
distinct fleets and four passes in five re-derived a sum already made. Memoised
on the integer fleet, bit-identical by construction, since the same fleet
re-runs the same accumulation over the same list in the same order. That
matters more here than almost anywhere else: this is the sum v1.14.2 found to
be load-bearing on the last ULP.

⚠️  **Two things not to "fix".** The three interleaved sums must stay written
out term by term; pre-adding their N-independent members would re-associate
the addition, which is numerically negligible and fatal. And the prologue's
tuple order is load-bearing, unpacked in one statement at the top of the tail;
a field inserted in one place and not the other shifts every value after it,
and that would not change a row count.

## calc v1.17.1

**No number.** A performance release. calc `1.17.0 → 1.17.1`, master
`1.20.0 → 1.20.1`.

The finding is one sentence, and it is v1.17.0's own doing: **turning the
programme search on by default multiplied every per-call cost in the COST
cascade by forty.** Every previous performance release went after the mass
cascade, because until v1.17.0 `mission_cost_usd` ran once per surviving
candidate. It now runs once per programme option, and the ladder prices a
median of 40 of them.

Measured at cislunar on a 150-row beneficiated sample with the search on:
**8,057,499 calls to `_ops_value`**: 11.7% of the profile, looking up
**twenty-two numbers that never move**. That is v1.10.1's finding (the five
ops-table constants the sizing loop needs, looked up once per asteroid ×
vehicle × propellant × architecture × ratio) in the other half of the model,
six releases later.

What was taken: the 22 Stage 3 rows the cost cascade reads, memoised on the
frame's identity and unpacked in one statement; a `want_phase` short circuit in
the payload knapsack, whose dominant caller reads exactly one key and was
building the whole mix dict to discard it; the body's ice fraction hoisted onto
`AsteroidContext`; a `totals_only` early return, since the ladder compares
options on `total_cost` and reads the other ~39 keys only for the winner; the
rig trip life passed in rather than re-derived; and `delivery_architecture`
memoised, ⚠️  with the *warning* path deliberately not memoised, because that
loudness is the whole point of the warning.

| cell | HEAD | **v1.17.1** | speed-up |
|---|---|---|---|
| raw, search off | 1.704 s | 1.631 s | **1.04×** |
| beneficiated, search off | 5.950 s | **4.623 s** | **1.29×** |
| raw, search on | 5.989 s | **4.792 s** | **1.25×** |
| beneficiated + search (the default) | 14.504 s | **10.765 s** | **1.35×** |

The gradient across that table is the release in one picture: the cells that
gained least are the ones that call the cost model least.

🚨 **This release is where the interleaved A/B construction came from.** The
host swings ~20% run to run, so measuring two builds in separate processes
minutes apart is not a measurement; the first attempt reported the default
cell as **0.88×, a slowdown**, purely from drift. Every performance release
after this one imports both builds into one process and alternates the cells
A,B,A,B…, best of N.

⚠️  **A broken checker looks exactly like a broken release.** A parquet round
trip renders a `None` in an object column back as `nan`, so a naive per-column
`astype(str)` comparison reported three identical columns as differing.
Normalise the null representation, or trust the CSV hash, which is what caught
it here.

⚠️  **`totals_only` is an early return, not a second code path.** If a term is
ever added to `total_cost` *after* the diagnostics, the ladder silently starts
pricing on a different number from the one it reports. Keep `total_cost` final
before it, and note that failure would not change a row count, so only the
bit-identity diff would catch it.

## calc v1.17.0

**Two defaults, and nothing else.** No model term, coefficient, table value or
search axis moved, and an explicitly configured run is bit-identical to
v1.16.0. calc `1.16.0 → 1.17.0`, master `1.19.0 → 1.20.0`.

```
use_beneficiation         False -> True
optimise_programme_scale  False -> True
```

It is bumped anyway, because a *default* run's numbers change and the rule is
that changing any number a run produces means bumping.

**Why the flip is defensible now and was not before.** The standing argument
for keeping the programme search off was that a default flip "would silently
retire every committed figure at once **with no way to reproduce them**", and
the second half was the load-bearing part. It stopped being true once both
settings were measured side by side on the full catalog: the search-OFF cells
are recorded and reproduce exactly (26.7863× raw, 20.5895× beneficiated), so
the N = 1 answer is a recorded number rather than a lost one.

⚠️  **The two flags are not defensible on the same grounds**, and it is worth
keeping that straight:

- **`use_beneficiation` is weakly dominant by construction.** The search always
  also prices *not concentrating*, which is not the same as a ratio of 1.0, it
  declines the recovery loss and the array mass too, so turning it on strictly
  widens the option set and cannot make any row worse. Verified on 650,921
  pairs: max benef/raw **1.000000**, zero exceptions.
- **`optimise_programme_scale` is not dominant in that sense at all**: it
  changes the *question*, from "the best single mission to this rock" to "the
  best programme built around it". What makes it safe is narrower: v1.16.0 put
  (fleet, campaigns) = (1, 1) **in the search set**, so never-worse against
  N = 1 holds by inspection. Verified: zero worse, median improvement 42.4%.

⚠️  **Neither belongs on the list of things the model stopped giving away.**
They are questions, not subsidies being withdrawn. Since this release "it
defaults OFF" no longer carries half that argument, so the only test left is
**"was the model getting something for free before?"**, and for these two it
was not.

**What it costs.** Beneficiation and the programme search are close to
multiplicative, so a default run was roughly twenty times the raw
single-mission run almost every table was measured at. ⚠️  Those ratios have
since moved a long way; see [v1.17.7](#calc-v1177--transportation-v1121) and
the runtime table in the README. Both `master.py`'s and `calc.py`'s startup
summaries now print these two settings, because a multi-hour default run with
no explanation on stdout is how someone concludes the pipeline has hung.

⚠️  **Almost every table in this project is N = 1 raw, and a default run no
longer reproduces any of them.** That is a *labelling* problem, not a stale
number problem; the figures are right for the question they answer. The
one-line reproduction recipe for anything dated before 2026-08-11:

```python
CALC_CONFIG.use_beneficiation = False          # raw cells
CALC_CONFIG.optimise_programme_scale = False   # N = 1 cells
```

🚨 **`delivery_destination` did NOT move.** It still defaults to
`earth_surface` on both Stage 2 and Stage 4, so a genuinely configure-nothing
run is beneficiated + searched at `earth_surface`, which is the one cell in
the model that must not be read as an optimum, because market saturation is
numerically inert there.

## calc v1.16.0

**A programme took decades and was charged for none of them.** One correction,
inert at N = 1, verified as 141 of 141 columns identical, sha256 MATCH, with
the term on and off, so every measured cell in this project stands.

Stage 4 compounds a mission's up-front costs by `(1+W)^T` over that mission's
own duration. For one mission that is right. For a programme it assumes every
mission happens at once, and they cannot: one rig digs one hole at a time, so W
campaigns on a ship are strictly sequential. The lines that were being carried
free are the **amortised** ones, the bus NRE, the autonomy NRE and the rig, 
because those alone are bought once, at t = 0, and divided across missions that
sell years apart. A mission's own articles are unaffected: shift a whole cash
flow later and its cost/revenue ratio does not move.

The charge is a closed-form mean over the programme, exactly 1.0 at one campaign
per ship. **Salvage gets the reciprocal series**, because it is collected at the
*end*, compounding a refund forward alongside the cost it is netted against
would pay a bonus for taking longer to collect it.

**The cadence is the dig, or the launch window, whichever is slower**, and on
a 400-row raw cislunar sample **the window binds on 165 of 168 rows**. The rig
stays at the asteroid, so campaign w+1 starts as soon as w's feed is out of the
ground; but a capsule can only be dispatched when Earth and the target line up,
and a synodic period diverges as *a* → 1 AU. A NEA at 1.05 AU can only be
revisited every ~14 years however fast its rig works. A single mission pays that
wait once; a programme of W pays it W−1 more times.

🚨 **"A programme's pace is set by orbital mechanics, not mining rate" was drawn
from those 165 rows, and it INVERTS on the full population.** Measured at all
five destinations on 2026-08-24: it holds for **raw** everywhere (86-99.97%) and
is **false of beneficiated everywhere except Mars**: the dig sets the pace on
65.87% of `cislunar` rows, 74.63% of `leo` and **82.97% of `earth_surface`**,
because beneficiation is exactly the thing that makes the stay long. Mars is the
exception that proves the mechanism: its window is so long (99.95% binding raw,
still 63.18% beneficiated) that even concentrating cannot make the dig the
slower half. The claim was not wrong about the population it was measured on; it
was stated as though the population were the model.

**It retires the band argument and makes the programme search two-dimensional.**
v1.15.0 could ladder fleet size alone because within a band every lever improved
with N and none pushed back. Calendar time is the lever that pushes back, so
campaigns-per-ship became a real decision: fleet stays a ladder, campaigns-per-
ship is **enumerated exhaustively** (it is at most five integers). Measured on
the sample: the searched cell **31.0693× → 33.7977×**, median penalty 5.3%, no
row improved, median fleet **1 → 2 ships**, median N **5 → 10**.

✅  **Settled on the full catalog, 2026-08-11: campaigns-per-ship comes out
BELOW the rig's trip life on 2,077 of 650,921 rows (0.319%)** raw, and 1,389
(0.210%) beneficiated. So the dimension this release added is doing real work on
the real population: 2,077 bodies decline to use up the rig, because the
calendar charge outweighs what another campaign buys. It simply had no room to
show on 400 bodies, which is why this release could only record it as
"necessary but not yet load-bearing".

⚠️  **On its own sample the band argument would still have given the right
answer**, campaigns-per-ship comes out at the rig's trip life on all 168 rows.
The proof is what broke, not the answer: once a lever pushes back, a dimension
whose optimum is no longer guaranteed has to be searched rather than assumed.
It does bite when trips are longer: against the older Stage 3 table, where
nothing capped duty cycles and trips reached 20, 12 of 168 bodies choose to
retire a rig early rather than pay the calendar to use it up.

Brute-forced rather than argued: every (fleet × campaigns-per-ship) on a 20 × 8
grid, priced exhaustively, per body. **Campaigns-per-ship is exact on 49 of 49
bodies**; the search is worse than brute force on 5, by at most **0.027%**, and
every one of those is the inherited fleet ladder landing one ship off.

⚠️  **Read the loader's `Module 3 operational costs  44 rows` line before
trusting any programme figure.** Against the archived 43-row table from the
v1.14.0 campaign the trip cap is silently absent, campaigns-per-ship runs to 20
instead of 5, and every programme number changes. `schema_check()` names it on
stdout; this bit during measurement.

## calc v1.15.0 / transportation v1.12.0

**Programme size stopped being an input.** Two items, both inert at N = 1, so
every measured cell in this project stands. ✅  Measured rather than asserted:
on a 400-row raw cislunar sample the best cell is **60.9284× with the trip cap
on and off alike**, while the median trip life moves 15 → 5 and the cycle bound
binds on 97.0% of rows. The cap changes the answer only for programmes, which is
the point of it.

**The rig wore out on a calendar, and the calendar was never the bound.**
`missions_sharing_rig` was `min(N, life / stay)`, and `life` is "Mining rig
service life" = **15 YEARS**: a figure whose own Stage 3 notes describe
corrosion, thermal cycling and radiation dose. Dividing it by the stay gave a
mission count, and nothing anywhere bounded **duty cycles**, so at the ~1.25 yr
stay the winning cislunar mission flies, one rig was good for **twelve
consecutive digs** on the strength of a number that only ever promised it would
not have rusted meanwhile. A rig parked between campaigns ages slowly; one
cutting rock does not.

Stage 3 v1.12.0 adds **"Mining rig maximum trips" = 5** (range 2-12) and the min
of the two bounds is taken, so long stays stay calendar-limited and short ones
are now cycle-limited. ⚠️ The 5 is a **judgement**; nothing has ever mined an
asteroid twice, bracketed between terrestrial mining plant (overhaul at ~2-3 yr
of continuous duty, in a workshop that does not exist at an asteroid) and the
flight record for regolith-contact mechanisms (single-campaign by design, or
failed inside one: TAGSAM, Philae, InSight's mole, Curiosity's drill). It also
stops terminal value refunding a mechanically-finished rig for its unused
calendar years.

**Programme size and fleet size became a searched axis.** v1.14.0 made market
saturation see N and thereby made the scale curve *turn*; nothing then searched
for the turn, and the curve was mapped by re-running the whole pipeline at
N = 1, 10, 100. Two structural facts make searching it cost **1.51× runtime,
not 12×** (measured on the full catalog; a 2,500-row sample said 1.13×):

1. **N enters nothing in the mass cascade.** It appears in the cost model,
   the saturation block and the reliability block, and in none of the rocket
   equation, the power fixed point, the payload knapsack or the concentration
   sweep. The expensive half is solved once and the whole ladder priced off it.
2. **The optimum N is always an exact multiple of the rig's trip life.** Within
   one fleet band the concurrent output, and so the saturation multiplier, is
   constant while NRE/N, the learning curve, the rig share and `p_mining` all
   improve, so the band's best is its top, N = F × trips. **So the search is over
   the FLEET and N follows**, and every N that cannot be optimal is skipped
   without being priced.

> 🚨  **Point 2 is retired by v1.16.0, "always" is now "usually".** The proof
> was "every lever improves and none pushes back", and programme calendar time
> pushes back. Campaigns-per-ship is searched now, exhaustively, and the search
> is two-dimensional. Point 1 is untouched and is what still makes it cheap.

That is also the answer to the question in plain terms: **the number of ships is
the decision variable and programme size is its consequence.**

On a 2,500-row raw cislunar sample it moves the best cell **42.0081× →
21.7341×**, choosing fleets of 1-8 ships (N = 5-40) and pricing a median of 8
ladder rungs per mission. ⚠️  That is a sample; the full-catalog figures are in
the table below.

Brute-forced rather than asserted, because it is the load-bearing claim: every
integer N from 1 to 60 was evaluated exhaustively for 20 raw bodies and 1 to 24
for 32 beneficiated ones. Raw is exact everywhere: 0 exceptions, ratios matching
to four decimals. Beneficiated has **one genuine miss in 52 bodies, at 0.97%**,
and it is not the band argument: it is the concentration sweep's greedy
refinement, which now depends on N, failing to price a ratio that would have won
at a different programme size. Raising `concentration_search_steps` from 7 to 25
makes the ladder return the brute-force optimum exactly, which is what identifies
the grid rather than the fleet argument as the cause.

### Measured on the full catalog (2026-08-11)

Both cells, all **1,554,353 rows** at cislunar raw, one process, 12 workers,
**650,516 evaluable** in each:

| | search off (N = 1) | search on |
|---|---|---|
| best cost/revenue | **26.7863×** | **14.1730×** (−47.1%) |
| winner | 2021 CX5 (D), New Glenn, **xenon** | 2021 CX5 (D), New Glenn, **iodine** |
| N / fleet | 1 / 1 | **5 / 1** |
| wall clock | 1,306 s | 1,978 s (**1.51×**) |

Never-worse holds on the whole population: **650,516 pairs, 0 worse, 650,515
improved, median improvement 45.3%.** `N = F × trips` on every single row. Fleet
sizes: 46.8% of bodies want one ship, median 2, and 0.37% pile up against
`max_fleet_ships` (bodies whose payloads have no finite market; the run flags
them).

🚨 **Run 1 reproduces the committed v1.14.0 cell exactly**: ratio, evaluable
rows, winner, vehicle, propellant, payload to the kilogram, saturation
multiplier, `p_mining`, RTG share, and the whole propellant split. v1.14.1 and
v1.14.2 argued bit-identity from ≤2,500-row samples and v1.15.0 argued inertness
from 400; **all three now hold on 1.55 million bodies at once.** The run also
measures those two performance releases at **4.10×** on a full cell, inside the
projected 3.4-4.6×.

🚨 **And one claim did not survive.** This release originally recorded
**1.04-1.13×** runtime for the search, from a 2,500-row sample. On the full
catalog it is **1.51×**; the sample understated it by ~1.4×. That is the third
time a stride sample has mispredicted full-catalog runtime here, in both
directions, and it extends the standing rule from absolute wall clocks to
*ratios between two settings*. Every other number in the release came out where
the sample said; only the runtime moved.

⚠️ **Default ON as of calc v1.17.0** (it was OFF at this release), and it is
still the one axis in Stage 4 that is not a correction: it changes the question
from "the best single mission to this rock" to "the best programme built around
it". Almost every figure on record is the former, at N = 1; set
`optimise_programme_scale = False` to reproduce them.

## calc v1.14.2

**No number.** The third performance-only stamp, same contract as v1.10.1 and
v1.14.1. Every measured cell in this project stands as measured on v1.14.0.

| | v1.14.1 | **v1.14.2** | speed-up | output |
|---|---|---|---|---|
| raw, 400 rows | 2.70 s | **1.13 s** | **2.39×** | 124/124 columns identical, sha256 MATCH |
| beneficiated, 150 rows | 9.19 s | **4.51 s** | **2.04×** | 124/124 columns identical, sha256 MATCH |

A bigger step than v1.14.1's, and **none of it came from the algorithm**; the
search does the same work in the same order. It had been doing it through the
wrong machinery.

**The model's arithmetic was going through numpy, one scalar at a time.** The
two most-called functions in the module applied `np.isfinite` and `np.exp` to
plain Python floats. On the reference machine `np.isfinite` costs **698 ns**
against `math.isfinite`'s **32 ns**, and `float(np.exp(x))` **694 ns** against
`math.exp`'s **47 ns**: 15-22×, because a ufunc call on a scalar builds a 0-d
array, resolves a dtype loop and boxes the result. That is the right price
amortised over a million elements and the wrong one for a single float. The
solver makes seven of them per call and is called half a million times per 150
beneficiated asteroids. `math.exp` was checked **bitwise** against `np.exp` over
400,000 samples spanning the model's Δv/Isp range before the swap: zero
mismatches.

**Three hoists.** The payload knapsack re-sorted the same phase list ~2,100
times per asteroid; six per-propellant constants and one per-vehicle were
re-parsed for every surviving candidate, each through `pd.isna` (another pandas
dispatch on a scalar: ~980,000 calls per 150 rows); and the infeasibility
pre-filter turns out to be **monotone in launch capacity**, so seventeen vehicles
were each re-deriving one propellant's exponentials, boil-off and tankage
closure only to differ on the final comparison.

🚨 **One of those hoists is a trap, and it is the most transferable thing in this
release.** Sorting the phase table at source, the obvious way to hoist the
knapsack's sort, *changes the output*. The market-saturation block accumulates
value by iterating a dict built from that table, and floating-point addition is
not associative, so the table's natural order is load-bearing on the last ULP.
The measured effect is **2.8e-16** on 3 of 60 rows with no winner moving:
numerically nothing, and still fatal, because every claim this project makes
about a release is argued from bit-identity. *A change can be numerically
negligible and still destroy the evidence.* The same reasoning is why the
pre-filter hoist carries the coefficients of its final comparison rather than the
launch capacity they algebraically imply; that rearrangement would move the
prune boundary in the last bit, and there it would change a row count.

**Measured and not taken:** hoisting the ratio-independent prologue out of the
concentration sweep, which looked like the largest remaining item and instruments
at **7.6%** of a beneficiated run; the three hoists above had already removed
what made it expensive. Measure the remainder *after* taking the cheap items.

⚠️ That 7.6% is a v1.14.2 figure and three later releases cut work around it
without re-measuring it. **Re-measured on v1.17.5 it is 2.3%** of the default
cell and 2.6% of raw, so the item is worth about 2%, still declined, now on a
current number, and a small illustration of the advice in the sentence above.

## calc v1.14.1

**No number.** A performance release on the same contract as v1.10.1: the stamp
moves so a CSV still names the code that produced it, and every measured cell in
this project stands as measured on v1.14.0.

The search was spending ~90% of itself proving missions infeasible the
expensive way. Of 134,538 candidate solves for 200 raw asteroids at cislunar,
**8,292 reached the cost model: 6.2%**; beneficiated it is 7.3%. The rest paid
a ~20 µs prologue (eclipse geometry, synodic period, ISRU chemistry, tankage,
electric-stage sizing) to reach a solver that rejected them on a dozen flops.

Those flops now come first. The trick is that the sizing loop's **first**
iteration runs at zero plant mass, zero containment and the shortest possible
hold, so it is the most optimistic pass the loop will ever take, and it is
closed form. If it does not close, nothing downstream does. It is also blind to
the power source (no plant yet) and to the concentration ratio (no feed yet),
which is why the identical refutation was being recomputed up to eighteen times
for one dead candidate.

The second half of the release is the same lesson in a different place: the dark
period, the eclipse-corrected specific power, the 1/r² solar figure, the synodic
period, the mineable mass and the throughput cap are functions of the **body**
alone, and all six were being recomputed for every candidate: 38,643 times
apiece for 200 asteroids. `AsteroidContext` computes them once per asteroid.

| | v1.14.0 | **v1.14.1** | speed-up | output |
|---|---|---|---|---|
| raw, 400 rows | 7.86 s | **4.07 s** | **1.93×** | 124/124 columns identical, sha256 MATCH |
| beneficiated, 150 rows | 28.07 s | **16.73 s** | **1.68×** | 124/124 columns identical, sha256 MATCH |

On the full catalog it prunes **75.9%** of candidates. ⚠️ **That is not a 4×.**
The quarter that survive are the expensive ones, full cascade, cost model,
whole concentration sweep, so three quarters of the candidates are well under
half of the work. Do not quote the prune rate as a speed-up.

Soundness was checked three ways rather than argued: 68,136 (candidate × Δv ×
ISRU) tuples were pruned *and* solved in full, and none of the pruned ones
produced a result; calls to `mission_cost_usd` are **8,292 before and 8,292
after** while total solves fall 134,538 → 38,443; and serial vs 8 workers is
byte-identical. `.calc.prune_infeasible_combos = False` restores the v1.14.0
search exactly, and is the diff to run if an output ever moves.

> ✅ **This is stage 1 of two as of v1.17.4**, which asked the question this
> release did not: what happens at pass **2**. Pass 2 is the first pass that
> flies the electric stage pass 1 has just sized, and **74.3% of everything
> that survives stage 1 dies there**: identically at every concentration ratio
> and every power source, because that stage is sized off a cascade blind to
> both. Same flag, same restore, same diff. See [calc v1.17.4](#calc-v1174--catalog-v111).

**The GPU was tested and rejected**, on an RTX 2080 Ti: fp64 `exp` over 40M
elements is **1.695 s on the card against 0.222 s on the CPU**: 7.6× slower,
which is the consumer 1:32 FP64 rate. fp32 is faster and unusable, because every
check this project relies on is a bit-identity check. RAM is not a constraint
either: the run peaks near 6 GB of 64 GB.

## calc v1.14.0 / transportation v1.11.0

Another realism audit, and the result is more uncomfortable than v1.12.0's,
because three of the five findings were **already written down**. Every figure
below had been sitting in Stage 3's storage table since v1.9.0 under a note
reading "not modelled in Module 4", and Stage 4 does not load that file. The
gap was documented, quoted as a known limitation for two releases, and never
closed. *Writing a gap down is not closing it.*

Measured on a 6,000-row stride sample of the 89,367-row on-disk catalog at
cislunar, both versions run against the same rows in the same process. **These
are sample figures, not full-catalog headlines**: the full-catalog cells
elsewhere in this project are v1.13.0 and are now stale.

| | v1.13.0 | **v1.14.0** | Δ |
|---|---|---|---|
| raw | 38.4050× | **38.7886×** | **+1.00%** |
| beneficiated | 25.7930× | **31.6556×** | **+22.73%** |

- **The pipeline sold water and never kept it.** Water is priced at every
  in-space destination, its liberation energy is charged and the array that
  bakes it is flown, and nothing kept it from subliming across a four-year
  cruise. The best cislunar missions are **~88% water by mass**, water
  38,415 kg against carbon 3,548 kg and nickel-iron 1,537 kg of a 43,500 kg
  hold, so the commodity carrying the entire result was the one with no
  containment. ⚠️  Charged on **water only**: carbon and organics are
  refractory at these temperatures and ride in the hopper like rock. A
  sealed shaded hold at 0.05 kg/kg, incremental to the ore restraint, folded
  into the payload-scaling structure so the closed-form solver carries it with
  no change to its algebra.
- **The sun never set on the processing plant.** Processing power is a
  *continuous average* draw and the plant was sized straight off it, which is
  only right if the rig is never in shadow. It stands on a rotating body. Two
  terms: an array oversize of `[(1−f) + f/η]/(1−f)` = **2.11×**, which is a
  sizing factor no W/kg figure could ever have absorbed; and storage sized on
  the **body's own rotation period**, which finally makes `rotation_period_h`, 
  carried by Stage 1 since v1.0.0 and read by nothing, a quantity the model
  uses. Together they cost **4.7×** at 1 AU and the median 10.2 h rotation, not
  the "roughly doubles" the storage table itself estimated. ⚠️  **The storage
  term is charged as an INCREMENT and the deduction is not a nicety**: the
  60 W/kg row is system-level and part of its 2.5× gap to ROSA's ~150 W/kg at
  the wing is a battery, so Stage 3 names the baseline dark period it already
  covers (0.58 h, a LEO eclipse) and only the excess is new mass. Without that
  the battery is charged twice, and at 0.0056 kg/W against the row's own
  0.0167 kg/W that is **a third of the plant**. ⚠️  **The battery is the bigger
  half, which is why "roughly doubles" was so far out**: at the median 10.2 h
  rotation the storage for a 5-hour night is 0.044 kg/W against the array
  oversize's 0.035, so the 2× the storage table estimated is the array term
  alone. ⚠️  The 104 Wh/kg it is sized
  at is 130 Wh/kg system-level Li-ion at 80% depth of discharge, which is
  aggressive for the ~2,000 cycles a 10 h rotation implies across a 2.3-year
  dig; a regenerative fuel cell would cut the term ~4× and is not taken because
  nothing has flown one. Those two roughly offset.
- **The power source was chosen on mass, and it costs 625× more per watt.**
  This one was latent and this release is what made it dangerous. The
  radioisotope branch used to fire on *one row of 15,566*, so nobody noticed it
  was picking whichever plant was **lighter** while an RTG costs $500,000/W
  against $800. Adding the eclipse term moved the crossover from 3.46 AU to
  ~2.1 AU and put 31% of rows on the nuclear side, buying a median **$1.5B**
  plant, 14% of mission cost, on a criterion that cannot see dollars. Made a
  searched architecture axis resolved by the reported objective, it drops to
  **3.9%**. *An unreachable branch is not a verified branch.*
- **Market saturation could not see the programme it was written for.** Its own
  comment says it exists so "fly more missions" has a stopping point; it never
  read `nre_amortization_missions`, so a 100-mission programme sold 100
  payloads at the price one payload commands. Now charged on the programme's
  concurrent output, and the curve **turns**: 38.41× → 16.03× → 10.89× becomes
  38.79× → 16.47× → **20.32×** at N = 1/10/100. The optimum programme size is
  now interior, near N = 10.
- **Two ledger asymmetries.** The heat shield was the one recurring article
  with no learning curve; it is the most literally per-mission thing on the
  vehicle, and it was missing from the insured book value, the one item on the
  launch stack whose cost line sits outside `hardware_cost`. Both are inert at
  cislunar and at N = 1.

Also: `schema_check()` now checks Stage 3 **rows** as well as columns. The
operational-costs table is keyed by category, so a missing *figure* was
invisible to a column test, and four of this release's five findings arrive as
rows in it.

Verification: with both new flags off, the build reproduces HEAD across all 121
shared output columns; never-worse holds on the new power axis (max 1.000000,
zero exceptions) and for beneficiated ≤ raw; the mass-ledger identity holds
exactly; serial and parallel remain byte-identical. Runtime roughly doubles,
paid only on bodies where a radioisotope plant could be lighter.

## catalog v1.1.0 / calc v1.13.0

**Nothing in the model. Everything in the population.** Not one term,
coefficient, table value or search axis moved; a run over the same rows
produces the same numbers. The catalog went from **89,367 asteroids to
1,554,400**, and that is enough on its own to invalidate every earlier figure,
because every figure here is "the best mission over the bodies we had".
catalog `1.0.9 → 1.1.0`, calc `1.12.0 → 1.13.0`, master `1.15.0 → 1.16.0`.

Read this as the counterweight to every other release below. All the others
make the answer *worse* by removing something the model was getting free. This
one makes it **better**, and not as a concession: the model had always been
searching for the best rock in a bag holding 5.7% of the rocks.

**The bag was small for three unrelated reasons.**

1. **NEOWISE was contributing literally nothing, silently, and only at scale.**
   IRSA types `asteroid_number` by what the result slice happens to contain, so
   one unnumbered row makes the column `float64`; stringifying it built `"3.0"`
   where the backbone had `"3"`, and every NEOWISE row then died at validation
   for having no orbital elements. It **worked at small caps**, the fetcher
   printed its success line on the runs where it contributed zero, and the only
   trace in the output was seven `neowise_*` columns present and 100% empty.
   ⚠️  The row gain is small (~27 bodies JPL lacked); what it recovers is
   *data*: IR albedo, beaming parameter and diameter uncertainties for
   **132,691** bodies that had none. `merge_sources` now fails loud when a
   source arrives with rows and matches zero backbone designations.
2. **One row cap was shared by four sources**, which made the catalog smaller
   than any single source: each fetcher takes its lowest-numbered N bodies, so
   four sources capped at N return substantially the *same* N bodies and the
   union is ~N rather than 4N. One cap per source now, `0` = unlimited.
3. **Only 9% of asteroids have a measured diameter**, and validation drops the
   rest. That is the real ceiling; see
   [Diameters, and the 9% problem](#diameters-and-the-9-problem).

🚨 **A row cap was never a sample, and that is a third silent failure.** JPL
returns rows in SPK-ID order and numbered bodies come first, so at any cap below
the full table a **provisional designation could never appear**; the old
catalog held **zero unnumbered asteroids**, all 89,367 rows numbered 1 to
199,994, against the new one's **658,490**. Recently-discovered NEAs are
overwhelmingly unnumbered, and NEAs are the bodies this model finds best.
Nobody had to make a mistake for this: `limit=N` on an ordered API is simply
not a sample.

**Stage 4's cap defaulted to throwing away 99.7% of the run.** `eval_row_cap`
was **5,000** against a 1.55 M-row catalog, discarded behind one line of
stdout, and because the catalog reaches Stage 4 sorted by semi-major axis,
`.head(n)` returned the *innermost* n bodies: at 5,000 rows, everything inside
roughly 2.1 AU, with no outer belt, no Hildas, no Trojans and an S-skewed
spectral mix. Every "quick check before the full run" was made on a population
that does not resemble the full run. The default is now `0`, and
`eval_row_sampling = "stride"` takes evenly-spaced rows across the whole
catalog (`"head"` restores the old behaviour). ⚠️  This changes what a *capped*
run produces; it does not change an uncapped one, which is every figure on
record.

**Measured at cislunar, full catalog, raw:** `33.2342× → 25.7035×`
(**−22.66%**), on 668,004 evaluable rows of 1,554,351, in 2,539 s. The best
case is **2021 CX5**, a D-type NEA at 1.63 AU, 82 m across, and 26 bodies beat
the old best case.

🚨 **The gain is the CAP, not the derivation, and the split matters.** The best
body on a *measured* diameter is 2016 GS2 at **27.0173×**, still −18.7%
against v1.12.0. So H-derivation is worth only ~1.3× of ratio at the very top;
almost all of the improvement comes from fetching bodies the row cap was
hiding. 2016 GS2 is unnumbered and the third-place body has an IAU number past
the 200,000 the previous run fetched. **Neither was ever excluded for lacking a
diameter.** Quote 25.7035× as the model's answer and 27.0173× as the
measurement-only answer, and never present the first without the second.

⚠️  **Do not budget from a sample: this release proved that wrong.** Scaling a
20,000-row stride sample predicted 2.2 h for the full raw run; it took **42
minutes**, a 3.1× overestimate, because fixed costs dominate a small run. The
beneficiated figure was then *estimated* at ~2.2 h from the sample's ratio and
turned out to be **10.6 h**: 4.8× the other way. Those two misses are what
established [the sampling rule](#the-sampling-rule).

## calc v1.12.0 / transportation v1.10.0

A realism audit, and the result is uncomfortable: **the same defect keeps
recurring**; a term that exists on one side of the model and not the other.
Every item below moves the answer the same way, *worse*. Cislunar raw
31.7712× → **33.2342×** (+4.60%), beneficiated 22.4665× → **23.9169×**
(+6.46%), still the best case, same winner.

- **The DEVICE was never modelled, only the propellant, and this is the big
  one.** The clean statement of it is that **launch was modelled as an
  integrated vehicle with a payload it can actually lift, while in-space
  propulsion was modelled as a bare specific impulse.** One side had a
  capacity limit and the other did not. Stage 4 sized the electric stage on
  POWER alone, so buying enough kilowatts turned any row in the propellant
  table into a cargo tug. The result: **31.8% of raw winners were pulsed
  plasma thrusters and 24.3% were electrospray**: devices that have flown,
  and have flown producing *micronewtons* (EO-1's PPT: 860 µN; LISA
  Pathfinder's colloid heads: 5-30 µN each). The pipeline was asking them for
  ~7-10 N. Electrospray's own note in the table said scaling it to a cargo
  stage "means millions of emitters", and nothing read that sentence.

  The gate is **mass, not a threshold**: thrust is momentum flux, `T =
  m_prop·ve/t`, so Stage 3 now carries `thruster_kg_per_n` per technology and
  a device making µN/kg reports thousands of tonnes of thruster and dies in
  the rocket equation on its own. The physical divide is recorded as
  `thrust_scaling`: *continuous* devices (discharge or beam area you can
  enlarge) sit at 6-90 kg/N however big you build them; *replicated* devices
  (discrete emitters, needles, pulses) are stuck at 2,500-10,000 kg/N forever.
  Efficiency was also one shared 0.60 for every electric row; a PPT is really
  ~8% against a gridded ion thruster's 70%, so it needs ~9× the array. Both
  are per-technology now, and measurably so in the output: **0.70 on 10,809
  rows, 0.45 on 1,997, 0.35 on 1,878**. **Zero replicated-scaling devices
  survive anywhere**, the evaluable catalog halves, and chemical propulsion
  comes back.

  The old lumped **8 kg/kW** "thruster + PPU" row is what allowed all of this,
  because a per-kW figure cannot express a per-newton constraint. It is split:
  the PPU scales with power (4.7 kg/kW, from NEXT-C's 34.5 kg at 7.4 kW) and
  the thruster head with thrust (54 kg/N). Together they reproduce NEXT-C to
  within 1%: `4.7 × 7.4 + 54 × 0.236 = 47.5 kg` against **47.2 kg measured**.
  ⚠️  **Iodine is the judgement call and it is load-bearing.** Its only flight
  unit is a 1.1 mN cubesat thruster, which works out near 1,100 kg/N, but that
  is an artefact of a 1U device rather than a property of iodine, which runs in
  the same Hall and gridded bodies xenon uses. Entered at **60 kg/N** against
  xenon Hall's 30, penalised for the heated feed and corrosion tolerance it
  really needs. `status` cannot express "flown, but three orders of magnitude
  below the scale being modelled", and that is a gap in the schema rather than
  in this number.

  > 🚨  **"Zero survive anywhere" was a property of the 15,566-row population,
  > not of the gate, and it is retired.** On the full 1.55 M-row catalog, FEEP
  > survives in seven of eight measured cells: 0 rows at `lunar_surface`, 13 at
  > `cislunar` raw, 5,479 at `earth_surface`. That is the gate working as
  > designed: `thruster_kg_per_n` is a mass penalty, not a cutoff, so the right
  > test is whether one ever **wins**. It never does, in any of the eight. But
  > the margin is not comfortable everywhere, at `mars_surface` the best FEEP
  > mission is the catalog's **fifth**-ranked body and at `earth_surface` its
  > **seventh**. PPT and electrospray, which won 31.8% and 24.3% of cislunar
  > rows before the gate, now survive nowhere at all.

- **Argon was a free resource, and the row said so itself.** It carried
  liquid-argon density: 1.395 kg/L, which exists only at its 87.3 K boiling
  point, and buys the lightest tank of any gas in the table at 2.1% of
  propellant mass, together with a boil-off of **zero**. Its own two comments
  read "liquid NBP (cryogenic storage)" and "stored supercritical at ambient
  temperature", three lines apart. Argon was winning ~25% of missions on that
  combination and the entire Mars result. Split into the two real articles:
  supercritical in a COPV at 0.30 kg/L (**22.9%** tankage), which is what has
  flown, and a `development`-tagged cryogenic row paying derived boil-off.
  22.9% is not a penalty, it is 1/M, pressure cancels out of the COPV mass
  fraction, so xenon 1.9% / krypton 12.5% / argon 22.9% is just
  M = 131.3 / 83.8 / 39.9 read backwards. ✅  Argon at 30 MPa pays **22.3%**
  against 22.9% at 18 MPa, and that robustness is the tell that it is physics
  rather than a tuned constant. **Density is derived twice rather than
  asserted**:
  Peng-Robinson at 293.15 K / 18 MPa gives Z = 0.919 and 0.321 kg/L, a
  generalised-compressibility reading at Tr = 1.945 / Pr = 3.70 gives Z ~ 0.99
  and 0.298 kg/L, and 0.30 sits between them; two methods rather than one
  because PR reproduces this table's xenon row but overstates krypton.
  **Boil-off is derived from the table's own LOX figure**: kerolox is
  0.015%/day and only the LOX half boils, which at O/F 2.30 makes LOX alone
  0.0215%/day, scaled to argon by heat leak (300 − 87.3)/(300 − 90.2) = 1.014
  and energy to boil (1.141 x 213.1)/(1.395 x 161.1) = 1.082, giving
  **0.024%/day**; argon boils slightly *faster* than oxygen, being 3 K colder
  with 8% less latent heat per litre. Measured effect at cislunar: argon falls from 25.0%
  of raw winners to 2.4% and from 27.3% of beneficiated winners to 0.0%, and
  1,059 bodies stop being feasible, while **neither headline ratio moves at
  all**, because the best missions were never flying argon. A single best-case
  cell is a poor regression test for a change that is wrong everywhere except
  at the top.
- **The cargo-water power plant was billed and never launched.** Liberation
  energy for water sold as cargo sized an array *after* the mass cascade had
  been built, so the cost model paid for it and the rocket equation never
  carried it. On a 400-body raw sample, `hardware_total_kg == 2,000 +
  power_system_kg + ep_system_kg` failed on **97 of 357 rows**, by up to
  408 kg. It now holds on every row. The worse half was the raw case: a raw
  mission to an icy body paid for an array it flew none of.
- **Propellant tankage had no cost line.** Flown since v1.11.0, charged its
  launch $/kg, manufactured for free. ~0.01% of mission cost, and kept exactly
  because it is small; this class is only found by checking every term.
- **Launch insurance under-booked the spacecraft.** Book value was rig +
  capsule, which was the whole vehicle back in v1.4.0. It never picked up the
  power plant, the electric stage, or tankage. A 300 kW electric stage is a
  nine-figure article and it was flying uninsured.
- **`max_accel_g` was exported and read by nobody**, though Stage 3 added it
  expressly to disqualify the kinetic launchers. Only maturity was excluding
  them; ungated, a 10,000 g slingshot at $6,250/kg wins on price and powders
  the mining rig.
- **The tanker charge was withdrawn**: the one item running the other way.
  Stage 3's note asked for it *"in the escape-direct scenario"*; v1.11.0
  implemented the arithmetic and dropped the scenario. Stage 4 reads
  `payload_leo_kg` and `usd_per_kg_to_leo` and nothing else, so no mission here
  is ever refuelled, and $1.08B was being billed for an unused capability. Now
  gated behind `escape_direct_launch`, which nothing sets.

**And one thing that turned out to be very nearly inert.** v1.11.0's RTG
option is correctly wired and fires on **1 row out of 15,566** (18916, at
3.86 AU). 864 catalog bodies sit beyond the 3.46 AU crossover, but they fail
in the mass cascade on a 10-12 km/s outbound Δv long before array mass
matters. The code is right; the claimed benefit never materialised. A term
being implemented is not the same as a term being reached.

**Verified four ways** on the rebuilt `master.py`, at cislunar: the full
catalog reproduces both cells; never-worse holds exactly (15,407 pairs, max
benef/raw 1.000000, 0 exceptions, 591 declined), which mattered more than
usual here, since the thrust gate *removes* options and a strictly smaller
option set cannot make a correct search better; no `replicated`-scaling device
survives in either run, the direct check that the gate did what it claims
(**retired twice over: see the note above; survival was a property of a
15,566-row population, and "never wins anywhere" fell on 2026-08-24 when a FEEP
mission took rank 1 at `mars_surface` raw with the programme search on, 13.4%
clear of the runner-up. The gate is a mass penalty rather than a threshold, so
paying 6.7 tonnes of thruster and winning anyway is the mechanism working, not
leaking**); and
serial vs 8-worker runs are byte-identical (raw 4,000 rows 43.2 s → 23.5 s,
beneficiated 2,000 rows 197.6 s → 54.0 s, sha256 MATCH on both). Full-catalog
wall clock is 86 s raw / 463 s beneficiated, essentially unchanged from
v1.11.0's 89 s / 462 s; the extra knapsack calls are offset by half the
catalog now failing early.

## calc v1.11.0 / transportation v1.9.0

Same failure mode as v1.10.0, found one level further out: **the reference
tables were incomplete, and the omissions all ran the same way.** Everything
missing from the propellant table was either an option the search never got to
consider or a cost the model never got to charge, so the model was picking
the best of seven propellants while the output claimed it had picked the best
available.

- **Propellant tankage entered the rocket equation.** `density_kg_per_L` had
  been computed and exported since Stage 3 v1.2.0 and read by nothing. Tank
  mass scales with volume, so this subsidised low-density propellants, which
  are the same ones with the highest specific impulse.
- **Sixteen flown propellants were added**, including krypton (the most-flown
  electric propellant by unit count), iodine, and water electrothermal.
  Seventeen development and concept rows were added behind a maturity gate.
- **The RTG row was read for the first time** since it was written in v1.2.0.
  Solar and radioisotope power cross at 3.46 AU, and a lot of this catalog is
  beyond it.
- **Orbital refuelling was charged.** Starship's escape payload assumes tanker
  flights; twelve of them is $1.08B.
- **ISRU stopped being hydrolox-only.**

**Measured: the two effects pull opposite ways, and the split is the
evidence.** Raw improved at every destination (−0.18% to −1.94%); that is the
wider search on its own, and a strictly larger option set cannot make a
correct search worse. Beneficiated split, +6.43% at `leo` against −6.89% at
`lunar_surface`, because beneficiation means more propellant and `k = 1/(1 −
t(R−1))` diverges with mass ratio. Cislunar, the best case, improved 22.9336×
→ **22.4665×**.

The surprise is *where* tankage acts. It is only ~0.7% of launch mass in the
winning missions, because the search routes around it; iodine wins nine of
ten cells on a 0.2% tank against xenon's 1.9%, and chemical propulsion goes
effectively extinct (hydrolox wins 7 rows of 32,442). The tank term's effect
is not a cost it adds; it is **which propellant it disqualifies**.

🚨 **Both halves of that last sentence are RETIRED; only the mechanism
survives.** v1.14.0's eclipse term reprices every electric mission, and on the
full catalog **xenon** takes 42-76% of every raw cell against iodine's 10-25%,
while chemical propulsion is not extinct; hydrolox holds 1.9-8.1% everywhere
and methalox reaches 11-15% of three destinations under beneficiation.
⚠️  Iodine then comes *back* at programme scale, overtaking xenon at `leo` and
winning `earth_surface` outright, so every propellant-share claim in this
project is a statement about a **configuration** rather than about the model.
What survives unaltered is that the tank term works by **disqualifying** rather
than by taxing.

**Verified three ways** on the rebuilt `master.py`, at cislunar:

- **Reproduces the sweep**: 31.7712× raw and 22.4665× beneficiated from the
  built artefact in a separate process, matching the module-level run exactly.
- **Never-worse invariant holds**: 31,558 raw/beneficiated pairs, max
  `benef/raw` = 1.000000, zero exceptions, 655 bodies declining to concentrate
  at exactly 1.0. That is the expected signature and nothing else. It matters
  most for this release, because *widening* a search is the operation that
  exposed the v1.10.0 objective bug.
- **Serial and parallel are byte-identical**: sha256 match at 4,000 raw rows
  (1.94×) and 2,000 beneficiated rows (3.79×).

## calc v1.10.1

**No number**: the first performance-only stamp, and the one that set the
contract every later one follows. Every output is bit-identical to v1.10.0,
checked two ways: sha256-diffing serial against parallel CSVs over the same
rows at three destinations, and reproducing the then-committed cislunar cells
from the full catalog (22.9336× beneficiated with the same winner and
concentration ratio, 31.8269× raw).

A full beneficiated destination went from ~2,120 s to **137 s**, and raw from
~140 s to **33 s**.

**The main loop runs on every core.** Asteroids are independent; the search
reads the reference tables and writes nothing, so it had always been
embarrassingly parallel and had always run on one thread of twelve.

**And ~1.9× of the gain is single-threaded**, which is the part that also helps
anyone running one process per destination: catalog rows are converted to plain
dicts before the inner search (pandas was resolving ~7,400 index lookups per
asteroid, ~38% of the entire run), and the sizing loop's five Stage 3 constants
are memoised rather than looked up ~24 million times.

Three things about the parallel path that must not be undone, chunks consumed
in submission order, the `__main__` repointing that stops a worker re-executing
the Streamlit app, and the refusal to start a worker that cannot repay its own
startup, are documented where they matter, under
[Parallel evaluation](README.md#parallel-evaluation).

⚠️  **The timings above belong to this release and the old 89,367-row catalog.**
v1.11.0 made the search 4.6× wider, catalog v1.1.0 made the catalog 17× bigger,
and v1.14.0 added a power-source axis. None of that is a regression.

## calc v1.10.0

Two of these are the same bug in two places: **a mass entered the rocket
equation and never entered the ledger.** That is the failure mode to watch for
here, because the mass cascade and the cost cascade live in different
functions and nothing checks that every kilogram in one has a price in the
other.

- **The electric propulsion stage was free.** v1.7.0 sized the EP array and
  thruster, pushed them through the rocket equation, and never passed them to
  the cost model. A 309 kW, 14-tonne electric stage cost nothing. Now priced:
  the array off the existing $800/W row, the thruster and PPU off a new
  $1.5M/kW Stage-3 row anchored on NEXT-C.
- **The return vehicle did not grow with its cargo.** A flat 500 kg however
  much it carried, so the cascade loaded 125 tonnes of ore into a half-tonne
  can: 250:1 payload-to-structure, against 0.4:1 to 2:1 for real cargo
  spacecraft. `return_structure_frac_of_payload` fixes it, and the closed-form
  payload solver carries the term exactly.
- **The search optimised the wrong thing.** Every per-asteroid search picked
  the highest `profit_usd`. Since revenue here sits orders of magnitude below
  cost, that is `≈ −total_cost_usd`, so it quietly meant "pick the cheapest
  mission", while the project ranked the output by a cost/revenue ratio
  nothing had optimised. The tell was unmissable once looked for: adding
  options could make a target's reported ratio *worse*. `selection_key` now
  maximises profit when anything is profitable and minimises cost/revenue
  otherwise.
- **Aerocapture and ISRU became per-asteroid choices**, and ISRU became
  physical: hydrolox at bodies with water, at 1.286 kg of water per kg of
  propellant, with the extra rock dug, timed and charged. The old switch
  synthesised *xenon* at a rubble pile. (Hydrolox was the *only* route
  v1.10.0 allowed; v1.11.0 added the water-fed thermal and electric options
  at 1.00 kg per kg; see the ISRU note under [Tuning](README.md#tuning).)
- **The rendezvous apsis is searched, not assumed**, and resolved against the
  destination, a body best met at aphelion for an Earth return can be best
  met at perihelion for Mars. Published validation figures are unaffected.

The first two both flattered electric propulsion and large hauls, so v1.10.0
was expected to move the headline number *up* before the architecture search
pulled it back down. **Measured: the architecture search dominates.** Mars
beneficiated went 25.2× on v1.9.1 to 11.86× on v1.10.0 at unchanged v1.6.0
pricing, better, not worse, despite two new charges. Resolving aerocapture,
ISRU, apsis and propellant per asteroid is worth more than the EP stage and
the return structure cost.

If a change suddenly improves these by an order of magnitude, suspect it has
switched one of the twenty models off rather than found something. See
[What the model charges for](MODEL.md#what-the-model-charges-for).

## Earlier releases

These predate the per-release notes above and are summarised rather than
written out. What each one started charging for is described in full under
[What the model charges for](MODEL.md#what-the-model-charges-for), which is
organised by model rather than by release.

**mineral_value v1.7.0; destination pricing, and the release that moved Mars
from best to worst.** One utility table had served every in-space destination,
so olivine captured the same fraction of its freight on the surface of Mars; a
planet made of olivine, as at a depot in empty space. The missing term is not
distance, it is **local competition: the alternative to importing is not always
launching from Earth.** Per-destination discounts, all running *downward*; the
import budget split per commodity class instead of every commodity getting the
whole thing; and `annual_market_kg` **routed**, so a commodity flown home is
bounded by terrestrial production rather than a depot's import budget. Measured
effect: [the v1.7.0 pricing matrix](#the-v170-pricing-matrix). Mechanism:
[Where the material is sold](MODEL.md#where-the-material-is-sold).

**catalog v1.0.9; SsODNet had been downloaded and discarded on every run.**
ssoBFT renamed its identity columns, the column projection tolerated the loss,
and a ~500 MB download went in the bin at merge time behind one warning line.
Measured taxonomy went from **1,854 to 24,675** bodies and albedo-guessed
taxonomy from 33,235 to 11,131, density measured from 0 to **438**, and V-types
*fell* from 3,988 to 2,614; that last one is the giveaway, because V-types are
genuinely rare and 3,988 of them was an artefact of guessing taxonomy from
albedo. ⚠️  **Every figure committed before v1.0.9 was measured on that
degraded catalog.** Full account, including the three separate things that kept
it quiet:
[the SsODNet outage that wasn't an outage](#the-ssodnet-outage-that-wasnt-an-outage-fixed-in-v109).

**calc v1.9.0, reliability growth.** Duane/AMSAA, `q(n) = q_first · n^(−0.30)`,
capped at 0.95 and reported as the mean over missions 1..N rather than the
terminal value. The one place the model had been *pessimistic*. Exactly 0.850 at
N = 1. `p_mining` was also recalibrated 0.75 → **0.85** on the full
regolith-contact flight record; the old figure was counted from the three
failures with none of the successes, which was selection bias and below even the
pessimistic reading.

**calc v1.8.0, four charges.** Rig service life (a 15-year life *caps*
amortisation, which makes long-stay programmes up to 13.8× more expensive per
mission, not less), mission reliability on revenue only, cryogenic boil-off
folded into an effective return Δv, and in-space manufacturing costed instead of
hidden inside a utility factor.

**calc v1.7.0; five charges**, all of which had been running the same way,
towards optimism: low-thrust trip time, launch windows, bound-water liberation,
the learning curve, and market saturation.

**Net effect of those two releases on a default `earth_surface` run**, which is
the only place this early progression was ever tabulated:

| | v1.6.0 | v1.7.0 | v1.8.0 |
|---|---|---|---|
| electric share of winning combos | 12% | 2% | varies by destination |
| median mission duration | 3.49 yr | 4.12 yr | 4.1 yr |
| expected revenue multiplier | 1.00 | 1.00 | **0.67** (reliability) |
| rows with no feasible mission | 0 | 47 | 85 |

⚠️  Measured on the pre-v1.0.9 catalog, so the row counts are not comparable
with anything current; the *direction* of each column is the point.

**Earlier still.** Pre-v1.7.0 module copies were overwritten in place before any
of this was under version control; see
[Repository history](#repository-history) for how to recover them.

# Module changelogs

Every `pipeline_version` each module has carried, oldest first, one section per
module.

**This is the per-module view; [Releases](#releases) above is the cross-module
one.** Where a stamp has its own section there it is linked rather than
restated, because two copies of one measurement is the defect this project
keeps finding.

Three things live here and nowhere else, which is why the section exists at all
rather than folding into Releases:

- **The schema history.** Which release added which config field and which
  output column. A catalog stamped `calc 1.12.0` carries `tank_cost_usd` and no
  `cadence_window_bound`, and this is the only record of that; it is what tells
  you whether an archived CSV can answer the question you are asking of it.
- **The early releases.** calc 1.3.0 to 1.9.1, catalog 1.0.3 to 1.0.9,
  mineral_value 1.1.0 to 1.7.0 and transportation 1.2.0 to 1.8.2 all predate
  the per-release notes above. [Earlier releases](#earlier-releases) summarises
  them by theme; this is the stamp-by-stamp record.
- **The pairing map.** Almost every release moves two modules at once, and the
  pairing is what says whether a Stage 3 CSV on disk is old enough to matter to
  a Stage 4 run.

🚨  **This was 2,063 lines of comment above the four `pipeline_version` fields
until 2026-09-02**: calc 1,328, transportation 313, mineral_value 267, catalog
155. It was a second copy of the release record, which is the documentation
form of the defect CLAUDE.md exists to catalogue, and because the dashboard
scrapes a field's comment block as its help text, it was also what `ui.py`
rendered when you opened the version stamp: **88,148 characters of tooltip on
calc alone**, against 1,019 for the pointer that replaced it.

**Add a release note to [Releases](#releases) and its schema line here. Do not
start a third copy in the module.**

⚠️  **Stamps are in NUMERIC order here. They were not in the comment blocks
this came from**, where calc ran 1.3.6 before 1.3.5 and 1.17.4 before 1.17.3,
each entry having been appended wherever the writer's cursor happened to be.
Reading those in file order gave the wrong history, which is its own argument
for the move.

## Stage 1 when it built the catalog

Moved here from CLAUDE.md and README.md at master v1.36.0. Until master v1.34.0
Stage 1 BUILT the catalog, from four surveys, in this repo; since then it
installs a published AsteroidCatalog release and the builder's traps are
executed there. What follows is the record of the build era: how the builder
left, what its source audit found, how a source that failed soft once hid for
releases at a time, and what the diameter derivation looked like on the
2026-08-11 catalog. Every figure names the catalog it was measured on, and none
is current. The current catalog is described under
[README > What the catalog's provenance columns say](README.md#what-the-catalogs-provenance-columns-say).

### How Stage 1 got here: the package split (master v1.31.0 to v1.33.0)

Superseded by the release download above, and kept for what it taught. Until
v1.34.0 `modules/catalog.py` was an adapter that installed the package and
ran the build. **Do not state the table's length here**; the ready
banner prints it on every import, and the "76 classes" figure that circulates
in this file is the number of distinct `spectral_type` VALUES in a built
catalog, which is a different thing and roughly twice the table's 32 rows.

🚨  **THIS SPLIT COULD NOT BE VERIFIED THE WAY STAGE 3's WAS, AND THE
DIFFERENCE IS THE REUSABLE PART.** `spacecost` proved itself by building its
CSVs through both paths and asserting them byte-identical. **Stage 1 cannot be
re-run at all**: JPL adds bodies daily, so a rebuilt catalog is a different
length and comparable with nothing already measured, and the file it would
overwrite is the 862 MB input every other stage reads. So the extraction was
proved *in process* instead, which is the same reasoning catalog `1.1.1` used
when it verified `enrich_composition` against the catalog on disk rather than
by re-running the stage.

| what was compared | how |
|---|---|
| every reference table | leaf by leaf, at full `repr` **and** raw IEEE bit pattern, with dict **key order** included -- a reordered table moves a CSV column order without moving a number |
| every pure function | both ways over a stride sample of the real 1,555,667-row catalog, cell by cell on bit patterns rather than with a tolerance |
| all 24 function bodies | as **source text**, against this module's own line ranges |
| the config surface | field set and every default except the documented adaptations |

**25 checks, 107,521 values, 0 differing**, and the probe was then fed a wrong
answer -- one PGM factor moved 2.0 to 2.5 -- and went red on both the table and
the function that reads it. It is kept as `tools/extraction_probe.py` in the
package, and it needs the pre-split module out of this repo's history to run.

✅  **NOTHING WAS RE-TYPED.** The package was built by slicing source line
ranges, 2,953 of this module's 3,338 lines, and so was the adapter: the config
dataclass and the RUN & PREVIEW block are the original text. That is not
tidiness, it is what makes the probe mean anything -- a split argued from "I
was careful" is worth nothing.

⚠️  **THE CONFIG COMMENTS ARE UI COPY.** `ui_meta.scrape_field_docs` reads a
field's comment block as the dashboard's help text for that dial, so the
dataclass had to stay here AND had to stay verbatim. Re-wording a comment there
silently re-words the dashboard.

🚨  **AND THE ADAPTER'S STARTUP BANNER IS BYTE-IDENTICAL TO THE PRE-SPLIT
MODULE'S, WHICH IS WHAT FOUND THE ONE REAL DEFECT IN THE MOVE.** All 114
`print` calls became the package's `say()`, which is silent unless a caller
asks for output -- right for a library, and it silenced the **zero-match
alert**, the one diagnostic that catches a fetcher contributing nothing while
its own fetch summary reads 183,408. Ten messages became `warn()` at the split,
thirteen as of package `v0.2.0`, and they print regardless. **A defect in the
code, or a fatal abort, is loud; an external
condition the design tolerates is progress output.** This file already records
that a diagnostic which has gone quiet reads exactly like a clean result; a
blanket mechanical pass is how that happens.

⚠️  **Two module-level prints could never fire in the package at all**, because
verbosity is always set after import. They were stage banner text, so they live
in the adapter now -- the package's `v0.1.1`, and the reason the banner
comparison is worth running rather than assuming.

⚠️  **THE `asteroid_catalog` PIN WAS TYPED IN SIX PLACES** while the package
was installed, and a repin that missed one was the parallel-repo divergence in
miniature. Three carried it as a URL:
`requirements.txt`, `_MASTER_PIP_SPEC` in `build_master.py`, and `_PIP_SPEC` in
this module (**what a standalone module run installs from**). Three carry it as
PROSE: README's sentence naming the tag, this paragraph, and `CITATIONS.md`.
`verify_docs.py` check 7 held all six to each other. Since v1.34.0 the package
is pinned nowhere, and check 7 holds the catalog RELEASE pin to every document
that names it instead.

🚨  **CHECK 7 DID NOT COVER ANY OF THEM UNTIL THIS SPLIT LANDED.** Every
pattern in it named `spacecost`, so the six copies above would have been typed
with nothing comparing them -- the first split's own defect, arriving inside
the check written to prevent it, which is this file's "a check that reads one
row of a table is a check on that row" for the third time. The package is a
parameter there now, so a third split joins by adding one row.

⚠️  **`pipeline_version` was the PACKAGE's data contract**, mirrored here, and
`_check_data_contract()` raised at import if the two disagreed. It is now
checked against each release's manifest instead; see above.

⚠️  **The two collision-proof names were load-bearing.** The adapter imported
`build_catalog_table` and `lookup_body`, never `build_catalog`,
`lookup_asteroid` or `CONFIG`, because `word_replace` rewrites all three on the
way into `master.py` and an aliased local name does not help -- the IMPORTED
name is still a bare word. Same trap that cost the Stage 3 split a release, and
the package's `tests/test_consumer_contract.py` runs this repo's real regex
against every name the adapter imports. (Retired, with both names, in the
package's 0.5.0: see [master v1.36.0](#master-v1360--catalog-v140).)

### What the v0.2.0 source audit taught (catalog `1.3.0`)

Every source was pulled in full and joined back to JPL by hand, and every
defect it found had passed every build.  The full record is the package's
`CHANGELOG.md`; these are the parts that generalise.

🚨  **A TOLERATED FAILURE HIDES A WRONG ADDRESS EXACTLY AS WELL AS AN OUTAGE.**
MP3C was documented here as "regularly unreachable" for releases.  The host was
up the whole time; every URL the fetcher tried answered 404, because the TAP
service had moved to `dachs.oca.eu`.  A source allowed to fail soft needs its
failure *reason* read, not just tolerated: "not reachable" and "404 from a
live host" are different findings.

🚨  **A SOURCE'S PLACEHOLDER IS A NUMBER, AND IT PASSES EVERY RANGE CHECK THAT
ISN'T LOOKING FOR IT.**  MP3C writes H = 0 and H = 99.99 for "no value";
NEOWISE writes -0.999, and keeps printing the beaming parameter it ASSUMED in
every fit slot marked `-`.  Twenty-six bodies with no JPL H took MP3C's H = 0
and were sized at 5,000-5,600 km, larger than Pluto.  What caught it was
comparing each source's value with JPL's for the same body, not a range check.

⚠️  **ONE BODY HAS SEVERAL DESIGNATIONS, AND A RAW-STRING JOIN LOSES OR
DUPLICATES IT.**  7.4% of NEOWISE bodies joined nothing (numbered since, a
secondary designation, or NEOWISE's own `"1996 GQ0"`), and SsODNet rows under a
secondary designation survived validation as duplicates, because they carry
their own orbit.  The package now re-keys every supplement row onto JPL's
designation before joining, from JPL's own aliases and the MPC's
`Other_desigs`.

⚠️  **JPL'S SINGLE-OBJECT API IS NOT A BULK RESOLVER.**  Sequential lookups at
~5 per second drew HTTP 403 for the whole IP within about a thousand requests,
and that block covers the bulk query every Stage 1 run starts with.  Use the
MPC's `mpcorb_extended.json.gz` for designation links.

⚠️  **`name` is an IAU name again, and a Stage 4 output inherits that.**
ssoBFT had filled it with provisional designations for 1.5 M unnamed bodies.
`calc` passes `name` through to its results, so after the next Stage 1 build an
unnamed winner shows no name; its identity is `designation`, as it always was.

### Data sources fail softly by design

Unreachable or empty sources are tolerated and the run continues. MP3C is
regularly DNS-blocked from Colab. Do not "fix" an empty source by flipping its
toggle off; the toggle is for deliberately excluding a source, not for
routing around an outage.

⚠️  **Read the failure reason before calling it an outage.** Until package
`v0.2.0` every MP3C URL the fetcher tried answered 404 from a live host: the
service had moved, and "unreachable" was a wrong address.  See [What the v0.2.0
source audit taught](#what-the-v020-source-audit-taught-catalog-130).

`metals.dev` defaults to the key `"DEMO"`, which makes the fetcher skip
entirely. That is intentional; the demo endpoint is heavily rate-limited.

**But a soft failure silently changes the population you are measuring, and
that will invalidate a comparison without warning.** Missing spectral types
are backfilled by inferring a coarse type from albedo, so an outage does not
shrink the catalog; it *inflates* it with guessed taxonomy.

Check `spectral_type_source` (`source` / `tholen` / `albedo` / `albedo_assumed`
/ `unknown`) before comparing any run to a committed number. The startup
banner's "Active sources" line lists what was *enabled*, not what answered; 
read the `Source summary: {...}` dict instead.

⚠️  **`Source summary` reports what was FETCHED, not what was USED, and the gap
between those is where NEOWISE hid for four releases.** It printed 183,408 on
runs where the source contributed zero rows, because the failure was in the
merge key rather than the fetch. Since v1.1.0 `merge_sources` also reports how
many of each supplement's designations **matched the backbone**, and shouts
when that number is zero or when a source loses every row to keying. Read the
`Merged <source>: N supplement records (M matched the backbone, +K new
entries)` line, `M = 0` on a source that fetched rows is always a bug in that
fetcher, never an empty upstream table.

The corresponding check on the output CSV is one line, and it is worth running
against any catalog you did not watch being built:

```bash
py -c "import pandas as pd; d=pd.read_csv('asteroid_pipeline/asteroid_catalog.csv',low_memory=False); print({c:int(d[c].notna().sum()) for c in d.columns if c.startswith('source_')})"
```

A `source_*` column sitting at 0 while its fetcher reported success is the
signature.

⚠️  **Two upstream sources fetched ZERO rows on the run that produced the
committed cislunar 2x2, and it did not matter, but check before assuming that
of the next one.** IRSA (NEOWISE) returned `502 Proxy Error` all evening and
MP3C contributed nothing, so `Source summary` read
`{'JPL SBDB': 1555569, 'SsODNet': 1552868, 'NEOWISE': 0, 'MP3C': 0}`. The
catalog was unharmed, and **the provenance columns are what say so rather than
the row count**: measured diameters 149,590, taxonomy from a source 171,007,
taxonomy-albedo derivations 105,905, all three identical to the committed
v1.1.0 figures.

✅  **That outage also quantified what NEOWISE is worth here, which nobody had
measured.** `diameter_source = derived_h_measured_albedo` is **20 rows of
1,555,667**. A body with a measured albedo almost always has a measured
diameter too, both falling out of the same thermal-IR fit, so the `albedo`
column NEOWISE fills is nearly never the one `_albedo_for_derivation` reads.
The v1.1.0 note that NEOWISE recovers IR albedo "for 132,691 bodies that had
none" is about **columns**, and it reads as though those 132,691 rows were
sized off it. They are not; 20 are.

#### The SsODNet outage that wasn't an outage (fixed in v1.0.9)

This one is worth reading in full, because nothing about it looked wrong.

ssoBFT renamed its identity columns; `sso_number`/`sso_name`/`sso_id` became
`number`/`name`/`id`. The column projection tolerated the loss, so
`fetch_ssodnet` cheerfully returned 50,000 rows with no `designation`, and
`merge_sources` dropped the entire source behind one ⚠️ line. A ~500 MB
download, and every literature diameter, density, rotation and taxonomy in it,
went in the bin on every run. The damage:

| | before | after |
|---|---|---|
| taxonomy measured | 1,854 | **24,675** |
| taxonomy guessed from albedo | 33,235 | **11,131** |
| density measured | 0 | **438** |
| V-type bodies | 3,988 | 2,614 |

**Every number committed before v1.0.9 was measured on the degraded catalog**,
roughly 1,900 real-taxonomy bodies instead of ~24,700. The V-type count is
the tell: V-types are rare, and 3,988 of them was an artefact of guessing
taxonomy from albedo.

Three separate things kept it quiet, and each is a trap worth not rebuilding:

- **The drift warning only fired when fewer than 5 of 24 columns matched.**
  Fourteen still matched, so losing every merge key read as healthy. A
  projection that tolerates missing columns must still *assert* the ones it
  cannot work without; that is what `_SSODNET_REQUIRED` is for now.
- **The row-cap sort key sat behind an `if in df.columns` guard**, so
  truncation silently stopped sorting and took an arbitrary 50,000 rows
  starting near asteroid 367488 instead of Ceres. A guard that turns a wrong
  answer into a quiet one is worse than no guard.
- **`pq.ParquetFile.schema` is the PHYSICAL parquet schema**, which names a
  nested list column by its inner path, so `spins.period.value` read as
  absent. Test membership against `schema_arrow`; that is what
  `read(columns=…)` accepts.

**Spot-check against literature rather than trusting row counts.** These five
are the standing check, and they reproduced exactly on the full 1,554,400-row
catalog after the v1.1.0 rebuild:

| body | diameter km | density g/cm³ | rotation h | type |
|---|---|---|---|---|
| Ceres | 939.400 | 2.162 | 9.074 | C |
| Vesta | 522.770 | 3.411 | 5.342 | V |
| Pallas | 513.000 | 2.911 | 7.813 | B |
| Psyche | 222.000 | 4.143 | 4.196 | X |
| Eros | - | - | 5.270 | S |

⚠️  All five must also report `diameter_source = measured`. That is the check
that H-derivation is not overwriting a measurement, and it is the half a
row-count comparison cannot see.

### Two builder invariants, from CLAUDE.md's correctness list

- **Designation extraction** must not use a naive `^\d+` regex. For
  `"2024 BX1"` that yields `"2024"`, which cross-matches unrelated bodies.
  It is `_extract_canonical_designation` in `asteroid_catalog/designations.py`
  now, and AsteroidCatalog's `tests/test_traps.py` executes it.
- Do not globally suppress warnings in the builder, real `RuntimeWarning`s
  (divide-by-zero in the derived physical columns) need to stay visible.

#### Source outages change the population, not just the coverage

Sources fail soft by design, an unreachable host returns empty and the run
continues. What that hides is that **the number of asteroids evaluated, and
their taxonomy mix, can change by an order of magnitude between runs.**

Where a spectral type cannot be sourced, Stage 1 infers a coarse one from
geometric albedo and records that in `spectral_type_source`
(`source` / `tholen` / `albedo` / `albedo_assumed` / `unknown`).

This is not hypothetical: **two sources have been silently contributing
nothing, each for several releases.** SsODNet was downloaded in full (~500 MB)
and discarded at merge time on every run until catalog v1.0.9, which is why
measured taxonomy jumped from 1,854 bodies to **24,675** when it was fixed;
NEOWISE matched zero rows until catalog v1.1.0 because a float-typed
identifier stringified to `"3.0"` instead of `"3"`. Both printed a successful
fetch throughout. The mechanisms, and the three separate things that kept the
SsODNet one quiet, are in
[the section above](#the-ssodnet-outage-that-wasnt-an-outage-fixed-in-v109);
what each was worth is in
[versions.md](#catalog-v110--calc-v1130).

⚠️  **Every figure committed before catalog v1.0.9 was measured on that
degraded catalog**, which is why the oldest of them quote "across 1,959
asteroids".

**So check `spectral_type_source` before comparing a run against a committed
number.** The run banner reporting a source as "Active" only means it was
*enabled*, not that it returned anything; read the `Source summary: {...}`
dict and the `Spectral type inferred from albedo for N entries` line instead.

And note what `Source summary` does **not** tell you: it counts rows *fetched*,
which is exactly the number NEOWISE reported on the runs where it contributed
nothing. Since v1.1.0 the merge also prints how many of each supplement's keys
**matched the backbone**, and shouts when that is zero. The equivalent check on
a CSV you did not watch being built is one line, a `source_*` column at zero
whose fetcher reported success is the signature:

```bash
py -c "import pandas as pd; d=pd.read_csv('asteroid_pipeline/asteroid_catalog.csv',low_memory=False); print({c:int(d[c].notna().sum()) for c in d.columns if c.startswith('source_')})"
```

#### Diameters, and the 9% problem

Stage 1 drops any body without a diameter, and that single rule set the size of
this catalog for its whole history. Of JPL's **1,554,321** asteroids only
**139,582 have a measured diameter**: 9.0%. Across every source the union is
**149,590**.

**1,553,817 have an absolute magnitude H**, and diameter follows from H and the
geometric albedo with no free parameters:

```
D_km = (1329 / sqrt(p_V)) * 10^(-H/5)          Fowler & Chillemi 1992
```

so the only estimated quantity is `p_V`. With diameters derived from H (the
builder's `derive_diameter_from_h`, on by default since catalog v1.1.0 and on
in every published release) the catalog reached **1,554,400 rows** in the
2026-08-11 build this section was measured on. A measured
diameter is never overwritten, and `diameter_source` records which is which:

| `diameter_source` | rows | what it means |
|---|---|---|
| `measured` | 149,590 | a real measurement, from any source |
| `derived_h_orbit_albedo` | 1,298,885 | albedo from the belt's albedo/distance gradient |
| `derived_h_taxonomy_albedo` | 105,905 | albedo from the body's spectral class |
| `derived_h_measured_albedo` | 20 | had an albedo but no diameter |

Both albedo tables are **medians over the 138,437 bodies with a measured
albedo**, computed rather than taken from literature, with per-entry sample
sizes in the source. The spectral-type table covers 28 classes with n >= 5
(S 0.2439 at n = 534, C 0.0540 at n = 195, V 0.3880 at n = 36); the orbital
gradient is strong enough to be worth binning for, 0.2885 at 1.3-2.0 AU
against 0.0660 in the outer belt.

⚠️  **The orbital table is what actually sizes the catalog, not the taxonomy
one.** A body with a taxonomy almost always has a diameter too, so the taxonomy
branch fires on 105,905 rows against the orbital gradient's 1,298,885.
⚠️  The derived albedo also sets the **composition**, deliberately: assuming
p_V = 0.066 for an outer-belt body *is* assuming it is carbonaceous, so the
assumed albedo is read as the last spectral-type fallback. Without that, 1.4 M
derived bodies would land on an `Unknown` composition with `None` fractions and
get no mass at all. Note the direction: **one assumption produces two outputs.**
Inferring the class first and reading an albedo back off it would launder one
guess into two apparently independent columns, and *that* would be circular.

Three caveats, all of which run **optimistic**, and none of which should be
"fixed" by editing the tables:

- **Mass is the exposed quantity.** D scales as `p_V^-0.5` but mass as
  `p_V^-1.5`, and mass is what the ranking runs on. A factor-2 albedo error is
  a factor-2.8 mass error. Filter on `derived_diameter_is_estimate` before
  treating a derived row as comparable to a measured one.
- **The albedo sample is biased dark.** Those measurements are overwhelmingly
  NEOWISE, a thermal-IR survey; at fixed H a darker body is larger and easier
  to detect thermally. A median that is too low gives diameters that are too
  large.
- **Beyond 5.2 AU it is weakest.** The outer bin comes from 1,228 bodies
  dominated by dark Centaurs and Trojans, applied to genuinely icy TNOs. 5,656
  derived bodies exceed 100 km and the largest is 1,219 km; real TNOs whose
  sizes are overstated. That is 1.09% of the catalog, and they fail Stage 4 on
  Δv regardless.

For a measured-only population, filter out `derived_diameter_is_estimate`: 149,740
bodies in the `data-2026-09-23` release.

## Stage 1 changelog: `modules/catalog.py`

**`1.0.3`  initial release**, with NEOWISE and SsODNet integration.

**`1.0.4`  per-type PGM enrichment.** New `PGM_ENRICHMENT_BY_TYPE` table and
`comp_pgm_enrichment` column: a per-spectral-type multiplier on the rare-metal
(Pt, Pd, Ru, Ir, Os, Rh, Au) portion of the metal-fraction value. Differentiated
core fragments (M / Xe) take 2.0×, basaltic crust (V) 0.2×, mantle fragments
(A / R / O) 0.5×. Consumed by calc v1.3.4.

New output column: `comp_pgm_enrichment`.

**`1.0.5`  Asterank removed** (asterank.com/api). Dropped `fetch_asterank()`
and the `_ASTERANK_*` constants, the `use_asterank` toggle, the source's entry
in `build_catalog`'s sources dict, and its six output columns
(`provisional_des`, `delta_v_kms`, `estimated_value_usd`,
`estimated_profit_usd`, `accessibility_score`, `source_asterank`). calc v1.3.5
and later do not read them. Active sources reduced to JPL SBDB, SsODNet,
NEOWISE and MP3C.

**`1.0.6`  `lookup_asteroid()` passes `regex=False`.** Designations and names
carry regex metacharacters and pandas' `str.contains` defaults to `regex=True`,
so the substring match the docstring promised was really a pattern match:
`lookup_asteroid(cat, "(1) Ceres")` silently matched `"1 Ceres"`, and any
unbalanced bracket raised `re.PatternError`. No other behaviour change.

**`1.0.7`  renumbering, no behaviour change.** This project was briefly
developed in two places at once and both shipped different code as `1.0.6`, so
that stamp is ambiguous; the reconciled module is `1.0.7` because it matches
neither parent. Treat any CSV stamped `1.0.6` as undated and re-run it. See
[the parallel-repo divergence](#the-parallel-repo-divergence).

**`1.0.8`  the X-complex metal fractions were pre-Psyche.** M-type carried 0.80
metal at 5.30 g/cm³, the "exposed iron core" picture. No M-type has ever been
measured near that density: 16 Psyche is ~3.8-3.9 g/cm³ (Elkins-Tanton 2020,
Siltala and Granvik 2021) against 7.8 for an iron meteorite, and metal content
is now put at ~30-60%.

| type | metal | density g/cm³ |
|---|---|---|
| M | 0.80 → 0.50 | 5.30 → 3.90 |
| Xe | 0.75 → 0.45 | 5.00 → 3.80 |
| Xk | 0.50 → 0.25 | 3.80 → 3.60 |
| X | 0.40 → 0.30 | 3.50 → 3.30 |
| E | 0.30 → 0.10 | 3.50 → 3.20 |

Xk and E were independently inconsistent: both are described as
enstatite-dominant, and aubrites are near metal-free. Fraction sums per type are
unchanged, so calc v1.3.3's residual silicate floor behaves exactly as before.
Lowers M-type bulk value and raises nothing.

**`1.0.9`  SsODNet was being fetched and then thrown away.** The full account,
including the three separate things that kept it quiet, is
[the SsODNet outage that wasn't an outage](#the-ssodnet-outage-that-wasnt-an-outage-fixed-in-v109);
the summary is in [Earlier releases](#earlier-releases). ssoBFT renamed its
identity columns (`sso_number` / `sso_name` / `sso_id` became `number` / `name`
/ `id`), and these had drifted with them:

| old name | new name |
|---|---|
| `perihelion` | `periapsis_distance` |
| `aphelion` | `apoapsis_distance` |
| `perihelion_argument` | `periapsis_argument` |
| `absolute_magnitude.value` | `absolute_magnitude.H.value` |
| `spins.<1..3>.period.value` | `spins.period.value`, now a LIST |

Measured on one run with the sources otherwise identical (JPL 50k, NEOWISE 50k,
MP3C unreachable), catalog entries went **35,098 → 35,807** and measured
taxonomy **1,854 → 24,675** (source plus tholen; it was 1,358 + 496). Verified
against literature afterwards: Ceres 939.4 km / 2.162 g/cm³ / 9.074 h / C,
Vesta **522.8** / 3.411 / 5.342 h / V, Pallas B, Psyche X, Eros 5.27 h / S.
**Any CSV stamped `1.0.8` or earlier was built on the degraded catalog.**

**`1.1.0`  POPULATION RELEASE.** Full write-up:
[catalog v1.1.0 / calc v1.13.0](#catalog-v110--calc-v1130). Three things, all of
which change how many asteroids exist downstream: the NEOWISE float-typed merge
key, one row cap per source instead of one shared `jpl_limit`, and diameter
derived from H where none was measured. Measured 2026-08-08 against the live
APIs:

| | bodies |
|---|---|
| JPL asteroids available | 1,554,321 |
| ...with a MEASURED diameter | 139,582 |
| ...with H and a valid orbit | **1,553,812** |
| catalog at `jpl_limit=200,000` (v1.0.9) | 89,367 |
| catalog, measured diameters only (v1.1.0, gate off) | ~**139,600** |
| catalog, H-derived enabled (v1.1.0, default) | ~**1,553,800** |

The NEOWISE fix recovers only 27 bodies JPL lacks, because JPL SBDB already
ingests NEOWISE diameters, but it restores IR albedo, beaming parameter and
diameter uncertainties for ~**132,700** bodies that had none. ⚠️  Read that
against what the 2026-08 IRSA outage later measured NEOWISE to be worth: those
132,700 rows are *columns*, and only 20 bodies in 1,555,667 are actually SIZED
off the albedo it fills. See
[Data sources fail softly by design](#data-sources-fail-softly-by-design).

New config: one fetch limit per source, `derive_diameter_from_h`,
`min_derived_diameter_km`.

New output columns: `diameter_source`, `derived_diameter_is_estimate`.

⚠️  **Any CSV stamped `1.0.9` or earlier was built on at most 89,367 bodies**
and is not comparable row for row with a `1.1.0` run.

**`1.1.1`  performance only, every column identical.** Full write-up:
[calc v1.17.4 / catalog v1.1.1](#calc-v1174--catalog-v111). `enrich_composition`
resolved everything keyed on `spectral_type` once per ROW, twelve `.apply()`
passes making ~19 million Python calls to produce the ~800 answers 76 taxonomy
classes can give: **9.09 s to 2.35 s, 3.87×**, on a 224 s Stage 1. Verified by
running both builds on the same frame in one process, all 12 derived columns
identical.

No config or column change; the stamp moves so a catalog still names the code
that built it.

**`1.2.0`  a total NEOWISE sort order, the element epoch, and async TAP.**
Full write-up: [catalog v1.2.0](#catalog-v120). NEOWISE's `ORDER BY` named only
`asteroid_number`, which is not total over a table with 183,408 rows for
143,318 bodies, so `deduplicate_catalog`'s stable sort resolved 27,802 bodies
by arrival order alone; `ma` had been fetched since `1.0.3` without `epoch`,
which made `mean_anomaly_deg` unusable rather than merely unused; and
`fetch_neowise` moved from synchronous TAP to an IVOA UWS async job with the
synchronous path kept as the fallback.

New output columns: `element_epoch_jd` (osculating element epoch, JD TDB, from
SBDB's `epoch`), plus seven orbit-quality and accessibility fields, all 100%
populated: `orbit_condition_code` (MPC uncertainty U, 0-9),
`observation_arc_days`, `n_observations`, `orbit_fit_rms_arcsec`,
`earth_moid_au`, `orbit_class` and `orbit_solution_date`. All added to
`_JPL_FIELDS`, `_JPL_RENAME` and `_SAFE_FIELDS`; the five numeric ones also to
`_JPL_NUMERIC`, while `orbit_class` and `orbit_solution_date` are deliberately
excluded from it, being a category code and a date.

New config fields: `neowise_use_async` (bool, default `True`),
`neowise_async_max_wait_s` (int, default 900).

⚠️  **A catalog stamped `1.1.1` or earlier has no `element_epoch_jd`**, so its
`mean_anomaly_deg` cannot be referred to a date and no dated launch window can
be computed from it. Every other column is unchanged and remains comparable.

⚠️  **This is the first Stage 1 stamp whose CSV has not been regenerated.** The
catalog on disk is still `1.1.1`, so `stamp_check()` will report it as stale on
every Stage 4 run until Stage 1 is next run. That is the deliberate-lag case
the check explicitly cannot distinguish from a failed write; it is correct to
fire and means nothing by it here.

**`1.3.0`  bodies joined across sources, and every source validated against
its service.** Full write-up:
[master v1.33.0 / catalog v1.3.0](#master-v1330--catalog-v130), and the
package's `CHANGELOG.md` (`asteroid_catalog` `v0.2.0`).

New config field: `use_mpc_identifications` (bool, default `True`).

New output columns: `provisional_designation`, `absolute_magnitude_h_sigma`,
`albedo_sigma`, `estimated_mass_sigma_kg`, `neowise_n_fits`, `family`,
`proper_semi_major_axis_au`, `proper_eccentricity`, `proper_inclination_deg`,
`n_sources`, `sources`, and for each of diameter, albedo, H (`h_`), mass and
rotation period: `<stem>_provider`, `<stem>_n_sources`, `<stem>_spread`,
`<stem>_sources_agree`.

⚠️  **Three columns change meaning, not just value**, so a `1.2.0` CSV and a
`1.3.0` CSV do not compare on them: `orbital_period_yr` is years (it was days);
`name` is an IAU name or empty (it held provisional designations); a sigma
column now always belongs to the source its value came from.
`neowise_beaming_param` and `albedo_ir` are empty where NEOWISE assumed rather
than fitted them.

**`1.3.0` unchanged, installed rather than built (master v1.34.0).** No output
column moves: Stage 1 installs a published `asteroid_catalog` release and the
stamp is the release's. Full write-up:
[master v1.34.0](#master-v1340-stage-1-installs-a-published-catalog).

Config fields removed (they are build settings, chosen when a release is
built): `use_jpl`, `use_mp3c`, `use_ssodnet`, `use_neowise`, `jpl_limit`,
`ssodnet_limit`, `neowise_limit`, `mp3c_limit`, `neowise_use_async`,
`neowise_async_max_wait_s`, `use_mpc_identifications`, `min_diameter_km`,
`require_spectral_type`, `derive_diameter_from_h`, `min_derived_diameter_km`,
`cache_dir`, `cache_max_age_days`.

New config fields: `catalog_release` (str, the pin), `release_base_url` (str),
`manifest_filename` (str, `catalog_manifest.json`), `taxonomy_filename` (str,
`catalog_taxonomy.json`).

**`1.4.0` installed, `data-2026-09-25` (master v1.36.0).** AsteroidCatalog's
data contract 1.4.0: nothing physically impossible is published. Full
write-up: [master v1.36.0](#master-v1360--catalog-v140).

New output columns: `albedo_screened_out`, `mass_screened_out`,
`rotation_period_screened_out`, `diameter_screened_out`. New values:
`diameter_source = "derived_mass"`, `spectral_type_source = "orbit"`.
Meanings that moved: `density_measured` is True only for a density resting on
measurements alone, and `diameter_provider` for a body with a measured mass is
the mass's source. ⚠️  Composition is no longer a function of `spectral_type`
alone: a body past 5.5 AU takes D's.

No config field moved.

**`1.6.0` installed, `data-2026-09-27` (master v1.37.0).** Two data contracts
at once: AsteroidCatalog's 1.5.0 corrected five taxonomy rows the literature
contradicts (hydrated C-complex carbon 0.20-0.30 to 0.04, S-complex metal to
0.06, Xe and Xk swapped), and 1.6.0 split the X complex by albedo into P, M and
E. Full write-up: [master v1.37.0](#master-v1370--transportation-v1170--catalog-v160).

New output column: `comp_class`, the taxonomy row each body's `comp_*` columns
were read from. No provenance value is new. ⚠️  Composition is still not a
function of `spectral_type` alone, now for a second reason: an X or Xc body
with a measured albedo reads the P, M or E row.

No config field moved.

**`1.7.0` installed, `data-2026-09-29` (master v1.38.0).** AsteroidCatalog's
contract 1.7.0 divides every class's four coarse fractions into mineral
phases. Full write-up: [master v1.38.0 / catalog v1.7.0 / mineral_value v1.11.0 / calc v1.24.0](#master-v1380--catalog-v170--mineral_value-v1110--calc-v1240).

New output column: `comp_phases`, a JSON object of mass fractions by mineral,
empty only for Unknown. No existing column moved on any body the release
shares with `data-2026-09-27`. `PHASE_GROUP` is now read from the release's
`taxonomy.json` beside `TAXONOMY_COMPOSITION` (empty before 1.7.0).

Config: `catalog_release` and `pipeline_version` moved; no field added.

**`1.8.1` installed, `data-2026-09-29c` (master v1.40.0).** AsteroidCatalog's
contract 1.8.0 resolves the alloy and the sulfides, and 1.8.1 keeps the metal
of every class with no source for it as the ~9 wt% Ni alloy `nickel-iron`
meant (1.8.0 had made it pure kamacite; `data-2026-09-29b`, its one release,
was never pinned here). Full write-up:
[master v1.40.0 / catalog v1.8.1 / mineral_value v1.12.0 / calc v1.26.0](#master-v1400--catalog-v181--mineral_value-v1120--calc-v1260).

New output column: `comp_phases_detailed`, the same JSON as `comp_phases` with
"nickel-iron" divided into kamacite, taenite, tetrataenite and cohenite in
per-class proportions (Ni-rich for the S complex and Q, an octahedrite for M
and Xk and for every class with no source, taenite-rich for K, kamacite for
E, Xe and V), "troilite" into pyrrhotite, pentlandite, niningerite,
oldhamite and daubreelite where those are the sulfides, and merrillite,
chlorapatite, perovskite and hibonite added in the residual. `comp_phases` is
unchanged. `PHASE_GROUP` grows by those thirteen names.

Config: `catalog_release` and `pipeline_version` moved; no field added.

**`1.10.0` installed, `data-2026-10-21b` (master v1.56.0).** Two of
AsteroidCatalog's contracts at once; neither was pinned here alone.
1.9.0 (`data-2026-10-21`) computes the PGM factor of the S complex, Q, K
and L as CI bulk PGM+Au over the class's metal fraction against the 37 ppm
baseline (from 1.0 to 1.55 for S and Q, 1.16 for K, 1.86 for L), gives K an octahedrite's
alloy, and sizes Eros by NEAR's shape volume; 1.10.0 (`data-2026-10-21b`)
gives D, Z, T and P Tagish Lake's 0.04 carbon where they had a comet's
0.25-0.30 (X and Xc 0.08 to 0.02 with it), and Vesta and Bennu their
mission volumes. Full write-up:
[master v1.56.0 / catalog v1.10.0](#master-v1560--catalog-v1100).

No column added or removed; `comp_phases`, `comp_phases_detailed`,
`comp_carbon_fraction`, `comp_pgm_enrichment` and `comp_notes` moved, and
three bodies' diameters and densities. `verify_stage1.py` gains this
release's census.

Config: `catalog_release` and `pipeline_version` moved; no field added.

**`1.11.0` installed, `data-2026-11-13` (master v1.76.0).** AsteroidCatalog 0.13.0's contract, the first release built at it (0.13.1 and 0.13.2 changed comments only). Designations are read by their grammar before a leading number; a measured value keeps its own row's sigma and provenance; an orbit is taken whole from one source; NEOWISE fits are pooled once, from the raw fits; `min_diameter_km` judges the final diameter; non-finite source values are refused. Full write-up: [master v1.76.0 / catalog v1.11.0](#master-v1760--catalog-v1110).

**`1.13.0` installed, `data-2026-12-03` (master v1.89.0).** Crosses AsteroidCatalog's contracts 1.12.0 (0.14.0: AKARI AcuA, a fifth source) and 1.13.0 (0.15.0: Gaia DR4, a sixth, under CC BY-NC 3.0 IGO). Schema: 104 to 135 columns; 1.12.0 adds `akari_n_detections` and `source_akari`, and 1.13.0 the `gaia_*` spin, pole, axis-ratio, proper-element, family, binary-candidate and class columns, `spectral_type_gaia_agrees` and `source_gaia`; none removed. **Two provenance labels are new**: `spectral_type_source = "gaia_placeholder"` (a four-class reading of a Gaia spectrum, filling a class only where no source gave one, inside 4.6 AU) and `diameter_source = "derived_h_gaia_class_albedo"`; `verify_stage1.py`, the worksheet and the dashboard's provenance panel know both. Stage 4 reads none of the new columns; it reads the classes, diameters and periods they changed. Full write-up: [master v1.89.0 / catalog v1.13.0 / mineral_value v1.23.0 / transportation v1.31.1 / calc v1.49.0](#master-v1890--catalog-v1130--mineral_value-v1230--transportation-v1311--calc-v1490).

New columns: `orbit_provider` (whose elements a row carries) and `element_epoch_timescale` (the source's own label for the epoch, TDB for JPL). Nothing here reads either. The manifest's `rejected_rows` now counts bodies, not lines of the per-reason log; nothing here reads it. No provenance label is new. `verify_stage1.py` gains this release's census.

Config: `catalog_release` and `pipeline_version` moved; no field added.

## Stage 2 changelog: `modules/mineral_value.py`

**`1.1.0`  initial release.**

**`1.1.1`  cross-file audit cleanup (May 2026).** Removed unused imports
(`field` from dataclasses, `Dict` from typing) and refreshed the
`_REF_PRICE_DATE` stamp 2026-01-15 to 2026-05-29.

**`1.1.2`  calibration pass**, fixing low-value bugs found in Stage 4 output.

- Iron **$0.12 → $0.50/kg**. The old number was the iron-ore benchmark; mining
  produces refined Fe metal from nickel-iron alloy, so the correct sale price is
  steel scrap ($0.25-0.50/kg).
- Gold $85k → **$150k/kg** (~$4,700/oz, May 2026 against a January-stamped
  value); platinum $31.5k → **$45k/kg** (~$**1,400**/oz, Heraeus 2026 forecast
  mid); palladium $32k → **$48k/kg** (~$**1,495**/oz, LBMA May 2026); rhodium
  $150k → **$320k/kg** (~$**9,950**/oz, LBMA May 2026).
- Water $2,500 → **$4,250/kg**, matching transportation v1.2.4's reusable
  Falcon 9 $4,253/kg-to-LEO instead of the legacy Falcon 9 launch cost.
- `nickel-iron` yields: added ruthenium (3 ppm) and osmium (2 ppm), previously
  missing despite being in the element catalog; iridium 2 → 4 ppm, rhodium
  2 → 1.5 ppm, rebalanced for the ~37 ppm total PGM the siderite literature
  gives.

Numerical impact, hand-verified: nickel-iron implied value **$3.26 → $4.60/kg**
(+41%), M-type bulk **$2.61 → $3.69/kg** (+41%), C-type **$375 → $638/kg**
(+70%, water-driven), B-type **$500 → $850/kg** (+70%).

**`1.1.3`  rare-mineral phase entries** (option 3 from the low-value audit):
`sperrylite` (PtAs2, **56.6%** Pt, ~$25k/kg implied), `laurite` (RuS2,
**61.2%** Ru, ~$10k/kg), `awaruite` (Ni3Fe, 75.9% Ni plus 5× PGM enrichment,
~$25k/kg) and `native-pgm` (~$55k/kg). These are NOT referenced by default in
Stage 1's `TAXONOMY_COMPOSITION`, which uses bulk `nickel-iron` as the metal
carrier; they are available targets for per-asteroid composition overrides or
future spectral-identification work, and Stage 4's integrity check reports them
as informational "extra" rows. ⚠️  Three of them then spent eight releases
inheriting a silent market-size default; see `1.7.1`.

**`1.1.4`  `lookup_mineral()` passes `regex=False`**, the same trap as catalog
v1.0.6 at the other end of the pipeline: `"nickel-iron (alloy)"` was read as a
pattern rather than the literal substring the docstring promises, and an
unbalanced bracket raised `re.PatternError`.

**`1.1.5`  renumbering, no behaviour change.** Both parents of the parallel-repo
split shipped different code as `1.1.4`; the reconciled module is `1.1.5`
because it matches neither. See
[the parallel-repo divergence](#the-parallel-repo-divergence).

**`1.2.0`  water is priced by DELIVERY DESTINATION.** Water was hardcoded at
$4,250/kg, explicitly "the cost-to-LEO of launching an equivalent water mass",
i.e. the value of water sitting in orbit, while Stage 4's mission model flew the
cargo back down and landed it in a re-entry capsule. Water on Earth's surface is
worth bulk-industrial rates.

The error was not marginal. Water was 99.9-100.0% of the bulk value of every
water-bearing type, so the entire profitability ranking was a proxy for
`ice_fraction`:

| type | bulk $/kg | from water | share |
|---|---|---|---|
| D | 1,062.63 | 1,062.50 | 100.0% |
| B | 850.13 | 850.00 | 100.0% |
| C | 637.63 | 637.50 | 100.0% |
| M | 5.90 | 0.00 | 0.0% |

New `WATER_VALUE_BY_DESTINATION` table and a `delivery_destination` config field
(`earth_surface` / `leo` / `cislunar`), defaulting to `earth_surface`, which is
what the Stage 4 architecture actually delivered, so C-type bulk value drops
637.63 to 0.13 $/kg and the ranking inverts to metal-rich types. Set `leo` to
recover the old numbers, but only alongside a mission model that actually stops
at LEO.

New config: `delivery_destination`.

New output columns: `value_basis`, `delivery_destination`.

**`1.3.0`  IN-SPACE DELIVERY: destination pricing generalised from water to
every commodity.** Paired with transportation v1.4.0 and calc v1.5.0. v1.2.0
repriced water and left every other commodity at terrestrial spot, which is the
same inconsistency v1.2.0 existed to fix, just moved: iron delivered to LEO was
valued at scrap-steel rates while the water beside it in the same capsule was
valued at launch cost avoided.

- `WATER_VALUE_BY_DESTINATION` becomes `DELIVERY_DESTINATIONS`, and the in-space
  prices are now DERIVED rather than tabulated. The old cislunar figure was
  "~3× the LEO figure" by assertion; it is now $4,253/kg-to-LEO carried a
  further 3,600 m/s by an Isp 465 s stage of dry-mass fraction 0.10, through the
  rocket equation in `delivered_cost_usd_per_kg()`. That lands at
  **$10,809/kg: 15% below the old hand-waved $12,750**, and traceable.
- **A kilogram at a depot is worth the better of two fates**, chosen per
  commodity. USED IN SPACE is the terrestrial price PLUS
  `in_space_utility × launch cost avoided`; note the PLUS. SHIPPED DOWN is the
  terrestrial price MINUS `downleg_cost_usd_per_kg` (capsule, TPS, recovery and
  the depot-departure burn): ~$25,400/kg from LEO, ~$27,300/kg from NRHO. Coming
  down is far cheaper than going up. This is what puts an honest number on
  platinum at a depot: nobody in orbit wants it, but it is still platinum.
- New `IN_SPACE_UTILITY` table: how good a substitute each commodity is for the
  launched article. Water 1.00, structural metals 0.70, silicates 0.25, carbon
  0.40, organics 0.20, and 0.00 for the precious metals, which routes them down
  the ship-to-Earth branch rather than zeroing them. **These are judgements, not
  measurements**, and they live in one table for that reason.
- New `apply_delivery_destination()` step, run after `merge_sources` so it
  overrides live quotes as well as reference ones.

Price impact at LEO and cislunar (`earth_surface` unchanged):

| commodity | terrestrial | LEO | cislunar | route |
|---|---|---|---|---|
| nickel-iron | $4.73 | $2,978 | $7,567 | used in space |
| water | $0.001 | $4,253 | $10,810 | used in space |
| platinum | $56,695 | $31,285 | $29,378 | shipped down |
| gold | $138,882 | $113,472 | $111,565 | shipped down |

New output columns: `terrestrial_price_usd_per_kg`, `in_space_utility`,
`downleg_cost_usd_per_kg`, `value_route`.

**`1.4.0`  SURFACE DESTINATIONS: `lunar_surface` and `mars_surface`.** Paired
with transportation v1.5.0 and calc v1.6.0. Prices for the three existing
destinations are unchanged.

- `delivered_cost_usd_per_kg` now walks a CHAIN OF LEGS (`_DELIVERY_LEGS`)
  backwards from the payload instead of taking one lumped Δv. Staging is worth
  roughly 2× on a lunar landing: a single stage flying the whole 5,920 m/s needs
  10.96 kg in LEO per kg landed against 4.99 kg for the TLI/LOI-tug and lander
  pair that would actually be flown.
- New `edl` leg type for atmospheric arrival, carrying a surviving-mass fraction
  rather than a Δv. Mars uses 0.30, measured from MSL (3,257 kg entry to 899 kg
  rover, 27.6%) and Perseverance (3,440 to 1,025, 29.8%).
- New `_LANDER_DRY_MASS_FRAC` 0.20. The Apollo LM descent stage flew 2,134 kg
  dry on 8,200 kg of propellant; a lander is structurally much heavier than a
  cryo tug for the same propellant load.

| destination | kg in LEO per kg delivered | delivered cost | downleg |
|---|---|---|---|
| `leo` | 1.00 | $4,253/kg | $25,410/kg |
| `cislunar` | 2.54 | $10,810/kg | $27,317/kg |
| `lunar_surface` | 4.99 | $21,210/kg | $44,939/kg |
| `mars_surface` | 10.61 | $45,105/kg | $96,394/kg |

The Mars downleg exceeds the terrestrial price of platinum, so platinum
delivered to a Mars base is worth exactly nothing, which is the correct answer
rather than a bug. ⚠️  **Both surface figures are marginal-transport LOWER
BOUNDS**: no NRE, no programme overhead, no cadence limit. CLPS lunar landers
really cost ~$1M/kg today at ~100 kg scale.

**`1.5.0`  market-size data for calc v1.7.0's saturation model.** Prices were
static at the point of sale: a mission could return any quantity of platinum and
sell every kilogram at spot, which left the "fly more missions" lever with no
stopping point.

- `ANNUAL_WORLD_PRODUCTION_KG`, USGS primary production. The targets asteroid
  mining always names are the small ones: osmium ~1 t/yr, iridium 7.5 t, rhodium
  23 t, platinum 180 t.
- `IN_SPACE_ANNUAL_DEMAND_KG`, what a theoretical base can absorb per year, all
  commodities competing for one import budget: LEO 500 t, cislunar 100 t, lunar
  surface 50 t, Mars 20 t. ⚠️  **Judgement, not measurement**; no such market
  exists.

New output column: `annual_market_kg`, destination-aware.

**`1.6.0`  in-space manufacturing is costed instead of assumed.** The gap
between "kilogram of Fe-Ni at a depot" and "kilogram of usable structure" used
to hide inside the 0.70 utility factor, so the refinery was assumed into
existence and never paid for. Now explicit and derived from Stage 3 rates:
energy at kWh/kg times $6.08/kWh (the capital cost of a kilowatt hour in deep
space, $800/W-EOL over a 15-year life, about 100× terrestrial industrial power),
plus $300k/kg of plant hardware at 100 kg/yr throughput per kg over 15 years,
i.e. $200 per kg refined.

Metals take 5 kWh/kg (electric-arc and direct-reduction steelmaking are
4-5 kWh/kg terrestrially and there is no carbothermic shortcut in vacuum),
silicates 1, carbon 2, water 0.5. Deducted from the "used in space" route only;
material shipped down is refined on Earth. The utility factor now means only
what it says: how good a substitute the finished article is for a launched one.

New output column: `in_space_processing_usd_per_kg`.

**`1.7.0`  utility is per destination, and the import budget is per commodity.**
Summary and the measured pricing matrix:
[Earlier releases](#earlier-releases) and
[the v1.7.0 pricing matrix](#the-v170-pricing-matrix). Mechanism:
[Where the material is sold](MODEL.md#where-the-material-is-sold).

- `IN_SPACE_UTILITY_BY_DESTINATION` overrides the base table per destination.
  LEO and cislunar keep the base profile unchanged, because nothing is available
  locally there at any price, so they are the calibration anchor. The two
  surfaces are discounted against what they can dig up: water 1.00 to 0.60 Moon
  (PSR ice, ~40 K, no sunlight) and to 0.25 Mars (metres-thick ground ice,
  1-3 wt% hydrated regolith per SAM); iron and FeNi 0.70 to 0.45 Moon
  (5-15 wt% FeO plus ilmenite) and to 0.40 Mars (oxidised crust, loose
  meteoritic iron at Meridiani); silicates 0.25 to 0.03 Moon and 0.02 Mars,
  because it is the ground; carbon 0.40 to 0.02 Mars (95.3% CO2 atmosphere) and
  NOT discounted on the Moon, where carbon is ~100 ppm of solar-wind
  implantation; Ni/Co/Cu undiscounted everywhere, no concentrated ore of either
  body being known. **Every override runs DOWNWARD**, deliberately: raising a
  utility is precisely how this table becomes a way to manufacture viability.
- `_DEMAND_SHARE_BY_CLASS` splits the destination import budget that
  `IN_SPACE_ANNUAL_DEMAND_KG` had described as shared since v1.5.0 and never
  actually divided; every commodity used to get the whole budget to itself.
  Propellant 0.55 / structural 0.25 / shielding 0.15 / chemical 0.05, plus a
  **0.0005** trace slice that binds only if anyone ever gives the PGMs in-space
  utility. So Mars absorbs 11 t/yr of water where it used to absorb 20 t/yr of
  every commodity independently. Measured raw on the full catalog, this alone
  costs LEO 9.8% and cislunar **46.6%**, at destinations with no utility
  override at all; cislunar takes the bigger hit off the smaller budget.
- `annual_market_kg` is now ROUTED: the market that saturates is the one you
  sell into, so a commodity flown down is bounded by terrestrial annual
  production rather than by a depot's import budget. It runs in both directions;
  platinum at LEO tightens (the depot's 500 t/yr becomes the world's real
  180 t/yr) while gold loosens (500 t/yr becomes 3,000 t/yr).

Prices still RISE with distance, Mars freight being 10.6 kg-in-LEO per kg
delivered and that dominating; they just no longer rise as fast as the freight
does, and the volatiles that carried the Mars result rise least. Water at Mars
is 2.7× its LEO price now against 11× before.

Price impact at `mars_surface`:

| commodity | before | after |
|---|---|---|
| water | $44,902 | $11,073 |
| iron | $31,344 | $17,812 |
| olivine | $11,070 | $696 |
| carbon | $17,831 | $691 |
| nickel | $31,360 | unchanged, undiscounted |
| platinum | $0 | unchanged, downleg still exceeds spot |

**`1.7.1`  three commodities were falling through a silent default.** Full
write-up: [mineral_value v1.7.1](#mineral_value-v171). `sperrylite`, `laurite`
and `native-pgm` had no `_COMMODITY_CLASS` entry, so `annual_market_kg` handed
them the `.get(..., "shielding")` default: 0.15 of a destination's entire import
budget instead of the trace slice the eight PGM elements get, a factor of 300,
for the ore minerals of exactly those metals. Reclassified to `trace`, and an
`assert` after `MINERAL_REFERENCE` now fails at import if any commodity has no
class.

No exported value changes; all 31 rows of the on-disk catalog recompute
identically. The stamp moves so a catalog still names the code that built it.

**`1.8.0`  a sixth delivery destination: `mars_orbit`.** Full write-up:
[calc v1.18.0 / mineral_value v1.8.0 / transportation v1.13.0](#calc-v1180--mineral_value-v180--transportation-v1130).
A 1-sol elliptical Mars depot (250 x 33,793 km, NASA DRA 5.0), priced at
**$13,495.71/kg** on a 3.17 kg-in-LEO-per-kg stack.

Five table entries, no new config field and no new column:

| table | entry |
|---|---|
| `_DELIVERY_LEGS` | `[("burn", 3_600, tug), ("burn", 900, tug)]`, TMI + MOI, and no `edl` leg |
| `_DESTINATION_NOTES` | the derivation, and why binding beats circularising |
| `_DOWNLEG_DEPARTURE_DV_M_S` | **900 m/s**, against the surface's 6,200 |
| `IN_SPACE_ANNUAL_DEMAND_KG` | **60,000 kg/yr** |
| `IN_SPACE_UTILITY_BY_DESTINATION` | **`{}`**, the base profile, deliberately |

`delivery_destination` gains a sixth accepted value, so `DELIVERY_DESTINATIONS`
grows a key and both `--destination` and the dashboard picker offer it; each
derives its option list from that dict, so neither needed editing.

The demand figure is the one row of that table that does not fall off with
distance: 60 t/yr is larger than the 20 t/yr surface base it serves, because a
depot is transport infrastructure rather than a settlement, and what it holds is
the propellant for descent, ascent and the trans-Earth stage. That is ~128 t per
2.14-year synodic period, roughly one DRA 5.0 crewed mission's in-space
propellant, and still under cislunar's 100 t/yr.

The five existing destinations reprice to the cent, and no exported value moves.

**`1.9.0`  a seventh delivery destination: `geo`.** Full write-up:
[calc v1.19.0 / mineral_value v1.9.0 / transportation v1.14.0](#calc-v1190--mineral_value-v190--transportation-v1140).
A geostationary servicing depot at **$12,526.34/kg**, on a two-stage chain
(LEO to GTO, then an apogee burn that circularises and removes 28.5 deg at
once) worth 5.3% over flying it single-stage.

`IN_SPACE_UTILITY_BY_DESTINATION` gains its **first override block that runs
downward on the metals**: iron / nickel / cobalt / copper / nickel-iron /
awaruite to 0.15, the silicates to 0.05, carbon and organics to 0.05, and water
held at 0.80. Ni / Co / Cu are discounted here where the two surfaces leave
them undiscounted, and the reason is in the release note: those blocks are
about no local ORE, this one is about no local FACTORY.
`IN_SPACE_ANNUAL_DEMAND_KG` gains **40,000 kg/yr**, the smallest in-space
market in the table and the only one anchored on hardware that exists.
`_DOWNLEG_DEPARTURE_DV_M_S` gains **1,490 m/s**, twelve times the LEO figure.

The six existing destinations reprice to the cent, and no exported value moves.

**`1.10.0`  spacecost v0.4.0's delivered-price model.** Full write-up:
[master v1.35.0 / mineral_value v1.10.0 / transportation v1.16.0](#master-v1350--mineral_value-v1100--transportation-v1160).
No config field and no output column is added or removed. Every in-space
`price_usd_per_kg` moves, because `delivered_cost_usd_per_kg` now anchors on
Falcon Heavy (expendable) and charges for building the stages a chain expends;
the downleg does not move. The destination `notes` string changes wording: it
names `spacecost.LEO_LAUNCH_VEHICLE`, and gives the kg-in-LEO ratio from
`delivery_mass_ratio` with the stage-hardware $/kg beside it. **A Stage 2
table stamped below `1.10.0` was priced by the 0.3.x model**, and
`campaign/worked_calculation.py` keys on exactly that.

**`1.11.0`  the products the mineral phases yield.** Full write-up:
[master v1.38.0 / catalog v1.7.0 / mineral_value v1.11.0 / calc v1.24.0](#master-v1380--catalog-v170--mineral_value-v1110--calc-v1240). Rows 31 to 46: eleven elements (sulfur, phosphorus, chromium,
titanium, gallium, germanium, rhenium, tungsten, molybdenum, carbon dioxide,
ammonia) and four minerals (schreibersite, chromite, ilmenite, carbonates).
Yields changed: troilite adds sulfur, nickel-iron adds six trace metals,
phyllosilicates lose their water. New output columns at an in-space
destination: `refining_kwh_per_kg` and `price_before_processing_usd_per_kg`,
written ahead of the Stage 4 release that reads them. No config field moved.
⚠️  The new reference prices are the order of USGS MCS 2025's 2024 figures,
dated `2025-01-31`, and are approximate; none has a live ticker.

**`1.12.0`  the detailed phases.** Full write-up: [master v1.40.0 / catalog v1.8.1 / mineral_value v1.12.0 / calc v1.26.0](#master-v1400--catalog-v181--mineral_value-v1120--calc-v1260). Thirteen mineral
rows: the three alloys the nickel-iron row is made of (kamacite, taenite,
tetrataenite), DERIVED from it by the lever rule and a taenite/kamacite
partition per element, and asserted at import to mix back into it exactly;
cohenite; five sulfides (pyrrhotite, pentlandite, niningerite, oldhamite,
daubreelite); two phosphates (merrillite, chlorapatite); two CAI oxides
(perovskite, hibonite). The nickel-iron row's yields moved into
`_NICKEL_IRON_YIELDS`, same values and order, so its `yields_json` is
unchanged. Every existing row is unchanged on disk: the table was rebuilt by
REPLAYING the 1.11.0 table's five recorded live quotes rather than re-fetching,
0 cells differ over the 46 shared rows. New: an import-time assertion that
every per-destination utility override runs downward. No config field moved.

**`1.12.1`  every price held to its rule.** Full write-up: [master v1.41.0 / mineral_value v1.12.1](#master-v1410--mineral_value-v1121). Two rows: schreibersite at
`lunar_surface` takes the alloy's 0.45 rather than the base 0.70, and a row
whose net in-space price is floored at zero writes its gross price as the
gross rather than as the processing cost (phosphorus at `leo`, 248.67 to
244.40). New: `_UTILITY_FAMILIES`, an import-time assertion that each family
the utility comments name is priced at one level at every destination. No
config field or column moved.

**`1.12.2`  the metals with a local ore.** Full write-up: [master v1.42.0 / mineral_value v1.12.2](#master-v1420--mineral_value-v1122). Titanium and
chromium take iron's 0.40 at `mars_surface`, and chromium iron's 0.45 at
`lunar_surface`, where each destination already discounted their ores; a new
`_UTILITY_FAMILIES` row holds iron, titanium and chromium to one level. No
config field or column moved.

**`1.12.3`  a note corrected.** Full write-up: [master v1.45.0 / mineral_value v1.12.3 / transportation v1.17.3](#master-v1450--mineral_value-v1123--transportation-v1173). The
tungsten row's `notes` now cite USGS MCS 2026's Rotterdam APT prices rather
than a 2024 figure MCS 2025 does not carry. No value, config field or column
moved.

**`1.13.0`  twelve values re-pinned to their sources.** Full write-up: [master v1.46.0 / mineral_value v1.13.0 / transportation v1.18.0](#master-v1460--mineral_value-v1130--transportation-v1180). Nickel, iron, iridium, ruthenium, titanium, gallium and ammonia reference
prices; the silver, copper and platinum fallbacks; cobalt and ammonia world
production; and `geo`'s annual absorption, 40,000 to 44,600 kg. No config
field or column moved.

**`1.14.0`  the LEO anchor moved under every used-in-space price.** Full write-up: [master v1.50.0 / mineral_value v1.14.0 / transportation v1.20.0](#master-v1500--mineral_value-v1140--transportation-v1200).
No line of this module changed. spacecost v0.8.0 raised Falcon Heavy
(expendable)'s band, the LEO price every delivered price is built on, from
$2,414 to $2,555/kg, so the 43 used-in-space prices at each in-space
destination moved and `earth_surface` did not. The stamp moves because the
numbers did, and it is what `campaign/worked_calculation.py` reads to choose
the anchor an archived table was priced at. No config field or column moved.

**`1.15.0`  the lunar chain moved under the lunar prices.** Full write-up: [master v1.52.0 / calc v1.30.0 / mineral_value v1.15.0 / transportation v1.21.0](#master-v1520--calc-v1300--mineral_value-v1150--transportation-v1210).
No line of this module changed. spacecost v0.9.0 re-pinned the lunar descent
and gave the ascent its own row, so the `lunar_surface` table's 48 delivered
prices and every downleg moved; the six other tables are 1.14.0's but for the
stamp, which `campaign/worked_calculation.py` reads to choose the chain an
archived lunar table was priced through. No config field or column moved.

**`1.16.0`  an eighth destination, `gto`.** Full write-up: [master v1.54.0 / calc v1.31.0 / mineral_value v1.16.0](#master-v1540--calc-v1310--mineral_value-v1160).
`delivery_destination` accepts `gto`, a refuelling depot in a 28.5 deg
geostationary transfer orbit, priced through spacecost v0.11.0's one-leg
chain ($5,168/kg). It takes `geo`'s utility profile by reference and an
81,600 kg/yr row in `IN_SPACE_ANNUAL_DEMAND_KG`, and the module now asserts
at import that every in-space destination has such a row (a missing one used
to fall through to the unbounded terrestrial market). No existing row, config
field or column moved; every other destination's table is 1.15.0's but for
the stamp.

**`1.17.0`  the pricing moves to spacevalue.** Full write-up: [master v1.59.0 / mineral_value v1.17.0](#master-v1590--mineral_value-v1170).
No row moved. From the same closes, every table is 1.16.0's but for the stamp.
The tables' `catalog_date` is now the day their quotes were recorded. This
module's config keeps `delivery_destination` and adds `price_release`,
`release_base_url`, `request_timeout`, `manifest_filename` and `subdir`;
`use_yfinance`, `use_metals_api`, `use_reference_table`, `metals_api_key`,
`metals_api_url` and `PRICE_UNIT` left with the pricing (spacevalue's
`MineralValueConfig` has them, `use_yfinance` off, plus `quote_snapshot`). No
output column moved.

**`1.21.0`  Stage 2 installs `prices-2026-11-12`.** Full write-up: [master v1.75.0 / mineral_value v1.21.0 / transportation v1.26.1 / calc v1.46.0](#master-v1750--mineral_value-v1210--transportation-v1261--calc-v1460).
Crosses spacevalue's contracts 1.18.0 to 1.21.0 (its CHANGELOG.md has each).
Schema: **`market_id` is new** (1.19.0), the allowance a row's sale spends:
`in-space shielding`, `in-space structural`, `in-space chemical` or
`in-space propellant` at an in-space destination, the commodity's own name
for one shipped to Earth or sold at `earth_surface`. Stage 4 pools a
market's ceiling over its rows when the column is there and keeps a market
per name when it is not, so an archived 1.17.0 table reads as it did. No
column left. This module's config moves `price_release` and
`pipeline_version` only.

**`1.22.1`  Stage 2 installs `prices-2026-11-20`.** Full write-up: [master v1.86.0 / mineral_value v1.22.1 / transportation v1.28.0 / calc v1.48.0](#master-v1860--mineral_value-v1221--transportation-v1280--calc-v1480). spacevalue 0.8.7's contract: the destination notes name their sources, and every price, yield and value column equals `prices-2026-11-12`'s. No column added or removed. (Recorded here at master v1.89.0; the release did not add the line.)

**`1.23.0`  Stage 2 installs `prices-2026-12-02b`.** Full write-up: [master v1.89.0 / catalog v1.13.0 / mineral_value v1.23.0 / transportation v1.31.1 / calc v1.49.0](#master-v1890--catalog-v1130--mineral_value-v1230--transportation-v1311--calc-v1490). spacevalue 0.9.0 on spacecost v0.23.0, from the `metals-2026-12-02` closes: the five quoted metals re-priced, every Mars surface price used in space about a quarter lower (the landing chain), every other in-space price lower by parts per million (the tug's LOX). No column added or removed. This module's config moves `price_release` and `pipeline_version` only.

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
moving the pinned tag in `requirements.txt` and `PIP_SPEC` in
`modules/_runtime.py`, and that move is a `master` release recorded above.
## Stage 4 changelog: `modules/calc.py`

**`1.3.0`  initial profitability calculator.**

**`1.3.1`  uncrewed autonomous-mission model**, paired with transportation
v1.2.4. Adds an `autonomy_nre_cost` line item to `mission_cost_usd`, sourced
from Stage 3's new `Autonomous mining control & AI (NRE)` row, which replaces
the legacy crew row; the docstring and cascade comments now state explicitly
that there is no crew cost, no life support and no human in the loop past LEO.

**`1.3.2`  deep accuracy audit**, five fixes, all numerically verified.

- **TPS mass now lives IN the rocket-equation cascade**, having been costed but
  not pushed. Reduces max payload by ~32% on a typical NEA. New closed form:
  `m_p_max = (M_LEO/R_out - m_hw - s·m_dry·R_ret) / (s·R_ret - 1)`, where
  `s = 1 + tps_frac`.
- Launch-insurance basis fixed: a percentage of (launch plus spacecraft book
  value), where it had wrongly been a percentage of (launch plus future
  revenue).
- Capsule recurring cost added, `dry_return × $/kg-recurring`; the 500 kg
  capsule previously had no manufacturing cost at all.
- Mining rig and capsule costs split: the rig amortises across
  `nre_amortization_missions` because it stays at the asteroid, and the capsule
  is per mission, fly-and-die.
- WACC compounding time-bucketed: upfront `× (1+W)^T`, ongoing `× (1+W)^(T/2)`,
  end `× 1.0`, where all three had been compounded to the end.

**`1.3.3`  silent under-counting in `asteroid_bulk_value_usd_per_kg`.** Stage
1's four composition fractions sum to 0.73-0.96 depending on taxonomy class, and
the residual (4-27%) was silently zero-valued; it is now treated as a bulk
silicate floor at ~$0.05/kg, which adds 0.2-1.2% to gross value. Pairs with
mineral_value v1.1.2's price and yield calibration: refined-iron Fe $0.50/kg,
where it had been iron-ore **$0.12**; Au $150k, Pt $45k, Pd $48k, Rh $320k;
water **$4,250**/kg from the Falcon 9 reusable launch cost avoided; plus Ru and
Os added to, and Ir bumped in, the nickel-iron PGM yields.

Combined hand-verified effect on Stage 4 output:

| asteroid bulk USD/kg | old | new |
|---|---|---|
| M-type | $**2.61** | $**3.69** (+41%) |
| S/Q-type | $0.6 | $0.85 (+39%) |
| C-type | $375 | $638 (+70%, water-driven) |
| B-type | $500 | $850 (+70%, water-driven) |

For a single Falcon Heavy plus methalox aerocapture mission returning 9.9 t,
C-type gross value rises $3.7M to $6.3M.

**`1.3.4`  per-asteroid PGM enrichment**, paired with catalog v1.0.4 and
mineral_value v1.1.3. Adds `RARE_METAL_ELEMENTS = {Pt, Pd, Rh, Ir, Os, Ru, Au}`;
`_mineral_implied_value()` takes a `pgm_enrichment` multiplier that scales the
rare-metal yields only and leaves base metals (Fe, Ni, Co) untouched; and
`asteroid_bulk_value_usd_per_kg()` pulls `comp_pgm_enrichment` from each row and
applies it to the nickel-iron lookup only. The default 1.0× (chondritic)
preserves v1.3.3 behaviour for catalogs from a Stage 1 older than v1.0.4.

Hand-verified per-type effect:

| type | enrichment | nickel-iron $/kg | asteroid bulk $/kg |
|---|---|---|---|
| M, Xe | 2.0× | $4.60 → $**7.10** | $**3.69** → $**5.69** (+54%) |
| X, E | 1.5× | $4.60 → $**5.85** | roughly +30% |
| A, R | 0.5× | $4.60 → $3.35 | roughly -9% to -20% |
| V | 0.2× | $4.60 → $**2.60** | $0.28 → $0.18 (-36%) |
| others | 1.0× | unchanged | unchanged |

For a **9,865** kg M-type return, gross value goes $36k to $56k (+54%). C-type
and B-type water-rich asteroids are unaffected, having no metal phase.

**`1.3.5`  Asterank-dependent code removed**, paired with catalog v1.0.5.
`asteroid_dv_m_s` no longer reads `asteroid_row["delta_v_kms"]`, so all missions
use `config.default_dv_outbound_m_s` and its return counterpart, and the output
dict no longer emits `asterank_value_usd`, `asterank_profit_usd` or
`asterank_accessibility`. No behavioural change for catalogs without Asterank
columns, which is now every catalog: v1.3.4 already fell back to defaults when
the field was absent. ⚠️  This is the release that left every asteroid on an
identical Δv, which v1.4.0 had to fix.

**`1.3.6`  correctness and performance**, with no change to any number a
default-config run produces, verified bitwise across all 53 numeric output
columns on a 500-asteroid catalog.

- **Return payload is now bounded by return-capsule VOLUME**, not just by mining
  fraction. With `use_isru_return_propellant=True` AND
  `use_aerocapture_return=False`, `tps_frac` collapses to 0 and nothing in the
  rocket equation scales with payload, so the launch-mass constraint went slack:
  a 30 km body "returned" 7.4e14 kg in a 500 kg capsule for a $7.8e17 profit
  that topped the rankings. The volume check already existed and already flagged
  it (`volume_fits=False`) and was never applied. Applied, that case yields
  **144,000** kg and -$2.67e9. Both sane toggle combinations are unchanged to
  the bit.
- `lookup_asteroid()` passes `regex=False`, the same trap as catalog v1.0.6.
- Ops-cost and mineral-price lookups memoised, and the candidate
  vehicle × propellant grid hoisted out of the per-asteroid loop, since it
  depends only on config. Stage 4 went from 8 to 469 asteroids/s; a 5,000-row
  run is ~11 s, having been ~10.6 min.

**`1.3.7`  renumbering, no behaviour change.** Both parents of the
parallel-repo split shipped different code as `1.3.6`; the reconciled module is
`1.3.7` because it matches neither. See
[the parallel-repo divergence](#the-parallel-repo-divergence).

**`1.4.0`  realism audit. Every number this module produces changes.**

- **PER-ASTEROID Δv.** v1.3.5 removed the Asterank per-target override and never
  replaced it, so every asteroid received an identical Δv. Measured on a 150-row
  run, `max_payload_kg`, `total_cost_usd`, `m_launch_kg`, `mission_duration_yr`,
  `vehicle` and `propellant` each had exactly ONE unique value catalog-wide and
  only `bulk_value_usd_per_kg` varied: the profitability ranking was a
  spectral-type ranking, and a main-belt body was costed the same as a
  co-orbital NEA. New patched-conic estimator (`asteroid_transfer_dv_km_s`) from
  a / e / i, validated to within ~10% of Stage 3's table and of published Bennu,
  Eros and Itokawa figures. Aerocapture saving is now per-asteroid rather than a
  flat 4,000 m/s.
- **MINING THROUGHPUT.** Extraction was instantaneous and unbounded, duration
  coming only from Δv plus a flat 0.5 yr whether the mission returned 33 kg or
  50 tonnes. Payload is now capped by what the rig can dig inside
  `max_mining_duration_yr`, and the dig time flows into mission duration, ops
  cost and WACC.
- **LOW-THRUST Δv PENALTY**, applying transportation v1.3.0's
  `dv_penalty_factor`, so electric propulsion no longer wins the mass cascade on
  an impulsive budget it cannot fly.
- **COST DE-DUPLICATION.** The return capsule is priced off Stage 3's capsule
  rate ($150k/kg) instead of the mining-payload rate ($300k/kg), and
  `nre_recurring_overlap_fraction` removes the development share already
  embedded in the per-kg recurring brackets. Set that field to 0.0 to restore
  the old double-booking.

New config: `use_per_asteroid_dv`, `mining_rate_kg_per_day_per_kg_rig`,
`nre_recurring_overlap_fraction`.

New output columns: `dv_penalty_factor`, `mining_duration_yr`,
`throughput_cap_kg`, `throughput_fits`.

**`1.5.0`  IN-SPACE DELIVERY ARCHITECTURE**, paired with mineral_value v1.3.0
and transportation v1.4.0. `delivery_destination` was a Stage 2 price label that
Stage 4 ignored: whatever it said, this module flew a re-entry capsule to
Earth's surface and costed a full recovery campaign, so setting it to `cislunar`
priced the cargo at a depot while paying to land it in Utah, the exact
inconsistency the field was added to prevent. It is now an architecture selector
Stage 4 honours, and the two modules are checked against each other at load time
by `destination_check`.

- **RETURN Δv IS NOW PER-DESTINATION**, derived per asteroid from the arrival
  v_infinity rather than assumed. `asteroid_transfer_dv_km_s` returns a dict of
  legs instead of a 3-tuple, and new `_cislunar_capture_dv_km_s` captures at low
  perigee into an ellipse reaching lunar distance, taking the Oberth benefit,
  then inserts into NRHO at apogee. At v_inf = 3 km/s the three architectures
  cost `dv_match + 0` (earth_surface, direct entry), `dv_match + 0.96`
  (cislunar) and `dv_match + 3.59` km/s (leo, propulsive capture). **LEO is the
  most expensive destination to reach AND worth less per kg than cislunar**, the
  two effects compound, and the ranking now shows it.
- **COST LINES SWAP BY ARCHITECTURE.** An in-space delivery carries a $60k/kg
  berthing adapter instead of a $150k/kg re-entry capsule, $2M of depot handover
  instead of a $15M Earth recovery campaign, and the $1.2M launch-only Part 450
  licence instead of the $2.5M launch-plus-re-entry one.
- **TPS IS ARCHITECTURE-GATED** (`uses_tps`). A cislunar delivery never enters an
  atmosphere, so `use_aerocapture_return` is ignored there and no heat-shield
  mass enters the cascade. LEO honours it as aerocapture plus multi-pass
  aerobraking.

`earth_surface` runs are UNCHANGED to the bit; the architecture table reproduces
the old code path exactly for that destination.

**BENEFICIATION** arrives in the same release (`use_beneficiation`, default
False at the time, and off preserves v1.4.0 output bit for bit). The pipeline
flew home run-of-mine regolith at bulk grade while the rig's own throughput cap
sat 66× above the rocket-equation payload limit and never bound, so all that
processing capacity was modelled as idle. Terrestrial mines ship concentrate,
not ore. With it on: the throughput cap bounds the FEED rather than the payload;
the load is OPTIMISED rather than specified, by a fractional knapsack over
`asteroid_phase_table` where greedy selection by $/kg is provably optimal, so
both honest bounds (content and purity) fall out of it; TIME is charged on the
feed, so a 50:1 ratio costs 50× the dig time; and ENERGY and MASS are charged
and fed back, the array entering the same rocket equation as the rig, with the
circular dependency solved by fixed-point iteration.

Worked example, M-type at 50% metal / 45% silicate, recovery 0.90:

| feed | delivered $/kg | hold |
|---|---|---|
| 1.0× | $5,135 | 90% full, in-situ ratios |
| 2.0× | $7,081 | 90% metal |
| 2.2× | $7,567 | 100% metal, saturated |
| 5.0× | $7,567 | no further gain |

The saturation ratio is `1/(frac_best × recovery)`, which is what sets
`target_ratio`.

New config: `use_beneficiation`, `beneficiation_recovery`,
`max_concentration_ratio`. `delivery_destination` is not new, but it changes
meaning here, from a Stage 2 price label Stage 4 ignored into the architecture
selector Stage 4 honours.

New output columns: `delivery_destination`, `delivery_arch`, `returns_to_earth`,
`flies_tps`, `beneficiation`, `feed_processed_kg`, `concentration_ratio`,
`delivered_value_usd_per_kg`, `best_phase_usd_per_kg`, `purity_bound_binds`,
`payload_mix`, `payload_dominant_phase`, `payload_dominant_frac`,
`processing_power_w`, `power_system_kg`, `power_w_per_kg_at_target`,
`hardware_total_kg`, `power_system_cost_usd`.

**`1.6.0`  SURFACE DESTINATIONS: `lunar_surface` and `mars_surface`**, paired
with mineral_value v1.4.0 and transportation v1.5.0. The three existing
destinations are unchanged and an `earth_surface` run is still bit-identical to
v1.4.0.

- Lunar surface is cislunar capture plus 2.6 km/s of NRHO to LLO to surface,
  entirely propulsive. No TPS: there is no atmosphere, so
  `use_aerocapture_return` is ignored exactly as for cislunar.
- **MARS IS A DIFFERENT JOURNEY, not a discounted Earth return.** New
  `_asteroid_to_mars_dv_km_s` runs the same patched-conic treatment but
  terminates the heliocentric transfer at Mars' orbit (1.524 AU) rather than
  Earth's, so the departure burn, the arrival v_infinity and the capture into
  Mars' well are computed separately. Modelling it as "Earth return minus
  something" would have hidden the interesting part: plenty of NEAs have aphelia
  near Mars and are genuinely more accessible from a Mars base than from Earth.
  Aerocapture IS available at Mars and is worth several km/s, so `mars_surface`
  carries TPS where `lunar_surface` cannot.
- Surface deliveries carry a $200k/kg lander, Stage 3's new row, rather than a
  $60k/kg berthing adapter or a $150k/kg re-entry capsule; a lander flies itself
  down.

New Δv legs on `asteroid_transfer_dv_km_s`: `ret_lunar_surface_prop`,
`ret_mars_surface_aero`, `ret_mars_surface_prop`, `v_inf_mars`,
`dv_depart_for_mars`.

**`1.7.0`  MODELLING COMPLETENESS: five things the pipeline got for free.**
Unlike v1.5.0 and v1.6.0 these are CORRECTIONS rather than new options: they
default ON and every number moves. Paired with mineral_value v1.5.0 and
transportation v1.6.0.

- **LOW-THRUST TRIP TIME.** Electric propulsion paid a Δv penalty but flew its
  burns instantly on power it never carried. A thruster's power fixes its
  thrust, `T = 2·eta·P/(Isp·g0)`, so burning `m_prop` takes
  `m_prop(Isp·g0)²/(2·eta·P)`: high Isp buys propellant mass at a QUADRATIC cost
  in time-or-power. The EP stage is now sized to finish inside
  `ep_target_thrust_yr`, its array (1/r²) and thruster/PPU mass enter the rocket
  equation, and the thrusting time enters mission duration. Validated against
  Dawn: 5.0-9.3 yr predicted at its 2.2-3.0 AU operating distance against ~5.9
  yr actually flown. This was load-bearing: v1.6.0's headline Mars result was a
  **1,500** s Hall thruster that would have needed 48 kW and a 4-tonne array at
  2.26 AU.
- **LAUNCH WINDOWS.** Departure needs phasing and alignments recur at the
  synodic period, so the expected wait after mining is half a period. It
  punishes NEAs hardest: a body at a = 1.05 AU has a 10-year synodic period with
  Earth against 1.3 years for a main-belt object. Δv accessibility and TIME
  accessibility pull in opposite directions and only one was modelled.
- **BOUND-WATER LIBERATION.** C/B/D "ice" is water in phyllosilicates, baked out
  at ~700 K rather than scooped: 2,500 Wh per kg of water. It was being
  extracted free and sold at full launch-cost-avoided.
- **LEARNING CURVE.** Wright's law at 85% on the per-mission articles (capsule
  or lander, power system). The amortised mining rig is excluded, being one
  shared unit rather than N built. Exactly 1.0 at
  `nre_amortization_missions = 1`, so a single-mission run is untouched.
- **MARKET SATURATION.** `P/P0 = (1 + Q/Q_market)^(-1/eps)` against Stage 2's
  `annual_market_kg`. Returning 180 t/yr of platinum doubles world supply and
  quarters the price; delivering 6.6 t/yr of water to a 20 t/yr Mars base cuts
  it to **0.57**. Without this the "fly more missions" lever had no stopping
  point.

New config: `model_low_thrust_time`, `ep_target_thrust_yr`,
`max_mission_duration_yr`, `model_launch_windows`, `model_water_liberation`,
`learning_curve_rate`, `model_market_saturation`, `demand_elasticity`.

New output columns: `is_electric`, `ep_power_w`, `ep_system_kg`, `ep_thrust_yr`,
`synodic_period_yr`, `launch_window_wait_yr`, `water_liberated_kg`,
`saturation_multiplier`, `learning_curve_factor`.

**`1.8.0`  MODELLING COMPLETENESS, PART 2: four more corrections, all default
ON.** Paired with mineral_value v1.6.0 and transportation v1.7.0.

- **RIG SERVICE LIFE AND TERMINAL VALUE.** The rig was amortised across
  `nre_amortization_missions` with no upper bound, so a programme could spread
  one machine across 100 missions of two years each: 200 years of duty from
  something chewing rock. A 15-year life now CAPS the amortisation, and the cap
  makes long-stay programmes markedly MORE expensive rather than less; at a
  2-year stay one rig serves 7 missions, not 100, so the per-mission charge is
  13.8× what the old flat division gave. Life left when the programme ends is
  credited at the salvage fraction (0.50), but only when
  `nre_amortization_missions > 1`: a rig parked at an asteroid nobody revisits
  is stranded rather than an asset, so a single-mission run is unchanged.
- **MISSION RELIABILITY.** Revenue was certain. Expected revenue is now
  `p_launch(0.97) × exp(-T/MTBF)(30 yr) × p_mining(0.75)`, about 0.62 for a
  5-year mission. COSTS are charged in full, which is the correct treatment, and
  launch insurance replaces hardware rather than revenue, so there is no double
  count. `p_mining` is the honest one: nobody has ever sustained-mined an
  asteroid, and regolith-contact mechanisms are where deep-space missions fail.
- **CRYOGENIC BOIL-OFF.** Return propellant sits in the tank from launch to the
  departure burn, i.e. years. Hydrolox loses 0.05%/day even actively cooled, so
  a 5-year hold means loading ~2.5× what the rocket equation burns. Folded into
  an effective return Δv, which leaves the closed-form cascade exact: since
  `m_return_prop` scales with `(R-1)`, inflating that term by k is
  `R_eff = 1 + (R-1)k`. ISRU is exempt. Without this, hydrolox won long missions
  it could not physically store propellant for.
- **IN-SPACE MANUFACTURING** is costed in mineral_value v1.6.0 rather than
  hidden inside the 0.70 utility factor: ~$230/kg for metals, energy at
  $6.08/kWh plus $200/kg of amortised refinery.

New config: `model_rig_service_life`, `model_reliability`,
`model_propellant_boiloff`.

New output columns: `p_success`, `boiloff_factor`, `dv_ret_effective_m_s`,
`rig_terminal_value_usd`, `missions_sharing_rig`.

**`1.9.0`  RELIABILITY GROWTH**, the one place the model had been pessimistic
rather than optimistic. `p_mining` was pinned at its first-of-kind 0.75 however
many missions a programme flew, and a fleet that has flown ten rigs has found
and fixed failure modes the first one discovered the hard way.

Duane / AMSAA: `q(n) = q_first · n^(-alpha)`, alpha = 0.30 from MIL-HDBK-189's
active-growth band, capped at a 0.95 mature ceiling because growth is
asymptotic; no heritage makes a machine grinding rock in vacuum certain to work.
Reported as the MEAN over missions 1..N rather than the terminal value, because
that is what the rest of the cost model needs: NRE and the rig are amortised
across the whole programme, so per-mission expected revenue must use the
programme average, and quoting the last mission's reliability would credit every
mission with heritage only the last one has.

| N | `p_mining` |
|---|---|
| 1 | 0.750, unchanged, so single-mission runs are bit-identical to v1.8.0 |
| 10 | **0.838** |
| 100 | **0.912** |

Launch and cruise reliability deliberately do not grow: launch vehicles are
already mature, and MTBF is a duration exposure rather than a heritage question.

New config: `model_reliability_growth`.

New output column: `p_mining`.

**`1.9.1`  first-of-kind mining success recalibrated 0.75 to 0.85.** The old
figure was counted from failures alone (OSIRIS-REx's jammed flap, Hayabusa's
dead projectile, Philae's harpoons) with none of the successes, which is
selection bias. The full regolith-contact flight record is 10 clean successes
(Apollo, Luna 16/20/24, Stardust, Phoenix, Curiosity, Hayabusa2, OSIRIS-REx,
Perseverance, Chang'e 5 and 6), one partial (Hayabusa returned its sample
despite the sampler failing) and two failures (Philae's harpoons, InSight's
mole): 11/13 = 0.85, or 0.77 if Hayabusa is counted as a loss. 0.85 is taken
because Hayabusa did return its sample. Sustained-operation risk is NOT
double-counted here; none of those missions was sustained mining, and the
exposure is already carried by the spacecraft MTBF term.

Effect: P(success) on a 5-year mission rises 0.62 to 0.70, and every
cost/revenue ratio improves ~13%.

**`1.10.0`  PER-ASTEROID ARCHITECTURE SEARCH**, plus three physical corrections
it exposed. Full write-up: [calc v1.10.0](#calc-v1100). Return mode is chosen
rather than set; rendezvous apsis is searched rather than ruled; ISRU becomes
physical and per-asteroid; boil-off uses the real hold time; and the
earth-surface propulsive return pays its deorbit burn (+100 m/s).

New config: `optimise_architecture_per_asteroid`.

New output columns: `aerocapture_return`, `isru_return`, `isru_propellant_kg`,
`isru_feed_kg`, `rendezvous_apsis`.

**`1.10.1`  performance only, no number in this module's output changes.** Full
write-up: [calc v1.10.1](#calc-v1101). The main loop becomes parallel, catalog
rows become dicts in the hot path (1.73×), and the five ops-table constants the
sizing loop needs are memoised (a further 1.09×). Net ~1.9× per core, ~7×
wall-clock on 12 threads.

New config: `parallel_workers`.

**`1.11.0`  STORAGE, AND A MUCH WIDER CATALOG.** Full write-up:
[calc v1.11.0 / transportation v1.9.0](#calc-v1110--transportation-v190).
Propellant tankage enters the rocket equation; the maturity gate applies to
propellants; the RTG row is finally read; orbital refuelling is charged (an item
later gated off as a charge against a scenario this module does not have); ISRU
is no longer hydrolox-only; and lunar-origin launch systems are excluded
structurally rather than by status, since their payload columns are annual
throughput and reading them would be a unit error rather than merely optimism.

New config: `model_tank_mass`, `operational_propellants_only`,
`allow_rtg_power`, `rtg_max_power_w`. The first and third each restore the
previous release exactly when set False, which is the diff to run if a number
here ever looks wrong.

New output columns: `tank_mass_frac`, `m_tank_return_kg`, `m_tank_outbound_kg`,
`propellant_storage_class`, `power_source`, `tanker_flights`, `tanker_cost_usd`,
`isru_feed_material`.

**`1.12.0`  a realism audit; every item moves the answer the same way, WORSE.**
Full write-up:
[calc v1.12.0 / transportation v1.10.0](#calc-v1120--transportation-v1100). Full
catalog at cislunar, raw 31.7712× to 33.2342× (+4.60%) and beneficiated
22.4665× to 23.9169× (+6.46%); cislunar is still the best case and its winner is
unchanged (7753 B, now concentrating **5.311**×).

⚠️  **The ratios are not the headline.** Evaluable rows HALVED, ~31,000 to
~15,500, because half the catalog was closing its mass budget on a micronewton
thruster sized as a cargo tug. Those missions were never physical, and any
per-row comparison against a v1.11.0 catalog compares different populations.

New config: `escape_direct_launch`, `max_payload_accel_g`.

New output column: `tank_cost_usd`.

**`1.13.0`  POPULATION RELEASE.** Full write-up:
[catalog v1.1.0 / calc v1.13.0](#catalog-v110--calc-v1130). No change to the
mission model at all: not one term, coefficient or search axis moved, and a run
over the same rows produces the same numbers. What changed is how many rows
arrive and which ones a cap keeps. `eval_row_cap` defaults to 0 (evaluate
everything) instead of 5,000, and a capped run now SAMPLES rather than
truncating, because the catalog arrives sorted by semi-major axis and `.head(n)`
returned the innermost n bodies. Stride is deterministic (`np.linspace` over
positions, no RNG), so v1.10.1's serial/parallel byte-identity survives.

⚠️  **This changes the numbers any CAPPED run produces.** It does not change an
uncapped one, which is every figure on record.

New config: `eval_row_sampling`.

**`1.14.0`  realism audit; containment, eclipse power, the RTG objective and
saturation against N.** Full write-up:
[calc v1.14.0 / transportation v1.11.0](#calc-v1140--transportation-v1110). Five
findings, of which the first three share a shape: a term written down as missing
and then quoted as a known limitation until being written down was mistaken for
being fixed. Also: `schema_check` now checks Stage 3 ROWS as well as columns,
the ops table being row-keyed, so a missing figure was invisible to a column
test.

New config: `model_eclipse_power`, `default_rotation_period_h`,
`max_dark_period_h`, `model_volatile_containment`.

New output columns: `solar_w_per_kg_bare`, `array_oversize_factor`,
`dark_period_h`, `dark_period_clamped`, `rotation_period_h`, `cargo_water_kg`,
`containment_frac`, `m_containment_kg`, `concurrent_missions`.

**`1.14.1`  performance only, no number changes.** Full write-up:
[calc v1.14.1](#calc-v1141). The search spent ~85-94% of itself proving missions
infeasible: profiled at cislunar, of 134,538 calls to `_evaluate_combo_at_ratio`
for 200 raw asteroids only 8,292 reached the cost model, 6.2%, and beneficiated
only **19,445** of **266,584**, 7.3%. The fixed point's first iteration is its
most optimistic one and is closed form, so `_combo_can_close` evaluates that
condition up front; and it is independent of two axes the loop was re-running it
for, since pass 1 can see neither `power_mode` nor the concentration ratio.
Measured at cislunar, **70.6%** of raw (combo × dv × ISRU) tuples pruned and
69.5% of beneficiated ones, with ZERO of them producing a result when solved in
full. Per-body constants that were re-derived per candidate move onto
`AsteroidContext`.

New config: `prune_infeasible_combos` (default True; off restores the v1.14.0
search exactly, and is the diff to run if an output ever moves).

New stdout line: the pruned-candidate count, so a population where the
pre-filter stops firing is visible rather than silent.

**`1.14.2`  performance only, every number identical to `1.14.1`.** Full
write-up: [calc v1.14.2](#calc-v1142). Scalar arithmetic was going through
numpy, seven ufunc dispatches per call to a function invoked **496,000** times
per 150 beneficiated asteroids; the knapsack re-sorted the same phase list
~2,100 times per asteroid; six per-propellant constants and one per-vehicle were
re-parsed per surviving candidate; and the pre-filter turns out to be monotone
in launch capacity, so seventeen vehicles were re-deriving one propellant's
exponentials. Raw 2.70 s to 1.13 s (2.39×), beneficiated 9.19 s to 4.51 s
(2.04×), 124 columns identical and sha256 matching in both.

**`1.15.0`  programme scale becomes a searched axis, and the rig wears out on
something other than a calendar.** Full write-up:
[calc v1.15.0 / transportation v1.12.0](#calc-v1150--transportation-v1120).
Paired with transportation v1.12.0. Measured on the full 1,554,353-row catalog
at cislunar, raw, both cells in one process: search OFF 26.7863× in 1,306 s
(2021 CX5, New Glenn, xenon, N=1), search ON 14.1730× in 1,978 s (2021 CX5, New
Glenn, iodine, N=5). **2,393** rows (0.37%) sit AT `max_fleet_ships` and are
flagged on stdout; those are bodies with no finite market, where the objective
is monotone and the ladder's top rung is where the loop stopped rather than an
optimum.

New config: `model_rig_trip_limit`, `optimise_programme_scale`,
`max_fleet_ships`, `programme_search_steps`.

New output columns: `programme_missions`, `fleet_ships`, `trips_per_ship`,
`rig_trips_calendar_cap`, `rig_trip_limit_binds`, `programme_options_priced`.

**`1.16.0`  PROGRAMME CALENDAR TIME.** Full write-up:
[calc v1.16.0](#calc-v1160). A programme took years and was charged for none of
them, and that was the last item this module's own config comment named as an
open gap. The amortised lines were carried for free; cadence is the dig or the
window, whichever is slower; the band argument is retired and the search is 2-D;
and `missions_sharing_rig` is derived from the fleet.

⚠️  **Inert at W = 1, hence at N = 1**, hence on every committed cell except the
N = 10 / N = 100 curve.

New config: `model_programme_calendar` (default True; False restores v1.15.0
exactly, in all four respects).

New output columns: `missions_per_ship`, `campaign_cadence_yr`,
`cadence_window_bound`, `programme_span_yr`, `programme_calendar_multiplier`.

**`1.17.0`  DEFAULTS: beneficiation ON, programme search ON.** Full write-up:
[calc v1.17.0](#calc-v1170). No model term, coefficient, table value or search
axis moved; an explicitly configured run is bit-identical to v1.16.0. What moves
is what you get when you configure NOTHING, which is the whole point of the
bump.

⚠️  **A default run no longer reproduces the older tables**, because almost all
of them are N = 1 raw. Both flags restore them, and both OFF cells were
re-measured on the full catalog on 2026-08-11 and reproduce exactly.

No new config field and no new column; two defaults flipped.

**`1.17.1`  performance only, every number identical.** Full write-up:
[calc v1.17.1](#calc-v1171). The first stamp aimed at the COST cascade rather
than the mass cascade, because v1.17.0 made `optimise_programme_scale` a default
and the ladder prices a median of 40 options per candidate, so every per-call
cost in `mission_cost_usd` is multiplied by forty. `_ops_cost_constants` memoises
the 22 Stage 3 rows the cost cascade reads, `_ops_value` having run **8.06**
million times on a 150-row beneficiated-plus-search sample; `optimal_payload_mix`
gains a `want_phase` short circuit, because `_cargo_water_kg` is **97.3%** of
that function's callers and reads ONE key of the mix;
`AsteroidContext.cargo_ice_frac` stops being re-derived per candidate;
`mission_cost_usd` gains `totals_only=True`; `rig_trips` is passed in; and
`delivery_architecture` is memoised on its raw argument, **458,337** calls to
normalise one string, with the warning path deliberately not memoised so an
unknown destination still shouts every time.

**`1.17.2`  performance only, every number identical.** Full write-up:
[calc v1.17.2](#calc-v1172). `mission_cost_usd` splits into
`_mission_cost_prologue` and `_mission_cost_tail`; the market-saturation sum is
memoised per FLEET; and `max(1, missions_sharing_rig)` is computed once instead
of three times.

🚨  **v1.17.1's "what this release does NOT close" named the split and REFUSED
it**, on the grounds that it re-associates the final sums. The premise is right
and the conclusion does not follow, and the distinction is the whole release;
see `_mission_cost_prologue`'s docstring.

**`1.17.3`  dead code and duplication removed, every number identical.** Full
write-up: [calc v1.17.3](#calc-v1173). `low_thrust_burn_time_yr` and
`asteroid_dv_m_s` deleted, both without a caller; `_tank_frac_per_kg` reduced to
one derivation with two readers, which v1.14.2 had CLAIMED to do and had in fact
only moved the second copy; `_phase_prices` / `_pgm_enrichment` folded from three
walks of `FRACTION_TO_MINERAL` into one generator, with
`asteroid_bulk_value_usd_per_kg` deliberately not folded in; and five dead slots
of the `ctx.ops` unpack `_`-prefixed rather than removed, the tuple's ORDER being
the contract with `_ops_sizing_constants`.

⚠️  **Its section comment carries the DAWN VALIDATION** (5.0-9.3 yr predicted at
2.2-3.0 AU against ~5.9 yr flown, and 1.0 yr if the 1/r² term is lost), which is
load-bearing and was KEPT, re-anchored on `ep_power_required_w`. Do not delete
that comment on the grounds that the function it sat above is gone.

**`1.17.4`  performance only, every number identical.** Full write-up:
[calc v1.17.4 / catalog v1.1.1](#calc-v1174--catalog-v111). The load was never
profiled and was the biggest single item in the run; the pre-filter gains a
second stage, the big one; `_calendar_multipliers_cached` answers what
`programme_calendar_multipliers` was asked **369,166** times for at most `trips`
distinct answers; `_iter_row_dicts` replaces `iterrows()`; and
`_ep_device_consts` / `_ep_stage_kg` are extracted so the new filter sizes the
stage off ONE definition rather than a second copy.

**`1.17.5`  performance only, every number bit-identical to `1.17.4`.** Full
write-up: [calc v1.17.5](#calc-v1175). The rig shares and calendar multipliers
share one cache entry; the two O(N) memos move to `functools.lru_cache`, which
hashes in C; `_objective_key`'s string normalisation is memoised in
`_selects_on_profit`; `isru_feed_kg_per_kg_propellant` splits into
`_isru_propellant_consts`, four rows in five having fallen through to a legacy
name test to conclude "no", **48,600** of **62,018** calls on a 150-row sample;
and `AU_KM` is removed as dead.

**`1.17.6`  performance only, every number bit-identical to `1.17.5`.** Full
write-up: [calc v1.17.6](#calc-v1176). The first perf release here that lands on
the per-row walk rather than on the search. Composition is a per-taxonomy fact;
`_infeasible` stops being a nested def rebuilt on all 500,860 calls of the
hottest function in the mass cascade; the programme LADDER is a function of
`trips` and the config, and `programme_options` plus `fleet_refinement` were
rebuilt per surviving candidate, **10,741** times per 150-row sample, for one of
a handful of answers; one per-propellant cache entry replaces four lookups; and
five reliability ops rows and the ranking objective resolve once.

**`1.17.7`  MEMORY, not speed.** Full write-up:
[calc v1.17.7 / transportation v1.12.1](#calc-v1177--transportation-v1121). The
first stamp here that fixes a defect nothing would have noticed until a
full-catalog run ran out of RAM. `_CALENDAR_CACHE`, now
`_calendar_multipliers_cached`, was the ONE memo in this module keyed on a
per-candidate float, so it grew LINEARLY with the catalog at
~45 entries per row, projecting to ~70 M entries and 11-18 GB against a
documented run peak of ~6 GB. Now `lru_cache(maxsize=1024)`, which is also
FASTER, because `lru_cache` hashes in C rather than building a key tuple in
Python: **180.1** to **91.0** ns a hit, and a bounded `lru_cache` is not
measurably slower than an unbounded one (**93.4** ns), so bounding it is not a
trade against speed.

Second item, unrelated: `_load_csv` reads with `low_memory=False`, taken only
because it was MEASURED neutral on the real 1,555,667-row catalog, 0 of 46
dtypes and 0 values changed.

**`1.17.8`  the loader checks its upstream stamp, not just its columns.** Full
write-up: [calc v1.17.8](#calc-v1178). `schema_check` asks whether the Stage 3
columns and rows this version reads are PRESENT, and passes cleanly on a catalog
whose VALUES are a release out of date, because editing a density or a boil-off
rate leaves the schema identical. New `stamp_check` compares the transportation
`pipeline_version` stamped in each Stage 3 CSV against the Stage 3 in this
process, which needed no new column because Stage 3 has stamped its CSVs all
along.

⚠️  **A diagnostic, not an import**: `TRANSPORT_CONFIG` exists only when both
modules share a process, so a standalone `calc.py` run stays silent rather than
inventing a complaint it cannot support.

No config or column change; the stamp moves so a catalog still names the code
that built it.

**`1.18.0`  the `mars_orbit` delivery architecture.** Full write-up:
[calc v1.18.0 / mineral_value v1.8.0 / transportation v1.13.0](#calc-v1180--mineral_value-v180--transportation-v1130).
`delivery_destination` accepts a sixth value. No new config field and no new
output column; every column a `mars_orbit` run writes already exists.

- `DELIVERY_ARCHITECTURES` gains `mars_orbit`: `aero_allowed` **True**
  (aerocapture into the ellipse, which Odyssey and MRO flew for real at Mars),
  and **no `needs_lander`**, so the return vehicle is billed as a $60k/kg
  berthing adapter rather than the $200k/kg lander `mars_surface` pays for.
- `_asteroid_to_mars_dv_km_s` gains two keys, `ret_mars_orbit_prop`
  (departure + a 1-sol capture) and `ret_mars_orbit_aero` (departure + the
  aerobrake trim). Nothing existing is re-associated.
- Four module constants describe the depot orbit: `R_MARS_1SOL_PERIAPSIS_KM`,
  `R_MARS_1SOL_APOAPSIS_KM`, and the two velocities precomputed from them.
  They are constants of the DEPOT, not of the arriving candidate, so they are
  resolved once at module scope; that function runs twice per catalog row, and
  per-call re-derivation of a per-destination constant is defect class 3.

The aero leg is charged at `DV_AEROBRAKE_TRIM_KM_S` (100 m/s), which is
**conservative** at Mars: the real periapsis raise out of the atmosphere, taken
at a 37,189 km apoapsis, is ~12 m/s. An existing sourced constant was preferred
to a new invented one for a term this far inside the departure burn.

**Bit-identity, measured rather than argued.** Across a 270-point grid of
orbital elements, a 0.6-5.2 AU x e 0.0-0.95 x i 0-80 deg, **6,930 pre-existing
leg values compare bit-for-bit against v1.17.8, zero mismatches**, with the two
new keys the only difference. No `mars_orbit` cell has been run.

**`1.19.0`  the `geo` delivery architecture.** Full write-up:
[calc v1.19.0 / mineral_value v1.9.0 / transportation v1.14.0](#calc-v1190--mineral_value-v190--transportation-v1140).
`delivery_destination` accepts a seventh value. No new config field and no new
output column.

- `DELIVERY_ARCHITECTURES` gains `geo`: a depot, so a berthing adapter and no
  lander, and `aero_allowed` **True**, which is what separates it from
  `cislunar` directly below it in that table.
- `_geo_capture_dv_km_s` is new and is a **search, not a formula**: it prices a
  direct capture at the GEO radius against an Oberth capture at perigee plus a
  circularisation, and takes the cheaper. Neither always wins; the crossover is
  v_inf = 3.585 km/s.
- `_circularise_at_geo_km_s` combines the speed change and the plane change by
  the law of cosines. Adding them would overstate every GEO arrival.
- `_transfer_legs_for_apsis` gains `ret_geo_prop` and `ret_geo_aero`. The aero
  leg is **flat in v_infinity** at `DV_GEO_AEROCAPTURE_ARRIVAL_KM_S` = 1.737
  km/s, because drag removes whatever arrival energy there was and what is left
  is a circularisation.
- Nine module constants describe the orbit and the transfer ellipse, all
  resolved at import: they are constants of the ORBIT, and this function runs
  twice per catalog row on every destination.

Bit-identity re-verified on the same 270-point grid: **6,930 pre-existing leg
values, zero mismatches**. No `geo` cell has been run.

**`1.19.1`  `stamp_check` compared every catalog against Module 3.** Full
write-up: [calc v1.19.1](#calc-v1191). Console output only; no column, no
field, no CSV byte.

- `_CATALOG_PROVENANCE` is new: catalog key to (stage, config global name).
  The config is resolved through `globals()` rather than referenced, because a
  standalone `calc.py` has none of the upstream configs.
- `load_all_catalogs` gained an **assert** that the map names exactly the
  catalogs it builds. It lives in the loader, not the check, because the loader
  is where the definition and the description can drift apart.
- `stamp_check` compares each file against the module that wrote it, names the
  right stage in the message, reports a key with no provenance entry instead of
  skipping it, and no longer instructs the reader to re-run a stage.

**`1.19.2`  `mars_orbit` phased its launch windows against Earth.** Full
write-up: [calc v1.19.2](#calc-v1192). No config field and no output column;
`synodic_period_yr`, `window_wait_yr`, `campaign_cadence_yr` and everything
downstream of them **change at `mars_orbit` only**, and are bit-identical at
the other six destinations.

- `DELIVERY_ARCHITECTURES` gains a required `window_phasing_au` on every entry:
  `A_MARS_AU` for `mars_orbit` and `mars_surface`, `1.0` for the five that ride
  Earth's orbit. Asserted at import rather than defaulted, so a destination
  added without it fails on the way in.
- `window_phasing_au(destination)` is new and reads that field back. It
  replaces a `== "mars_surface"` conditional that existed in two places, one
  the real computation in `AsteroidContext` and one the pre-filter's diagnostic
  probe, which had to agree and were free not to.

**`1.20.0`  both insurance premiums are off.** Full write-up:
[calc v1.20.0](#calc-v1200). One new config field and no new output column;
`liability_cost_usd` and `launch_insurance_cost_usd` are **0.0** on a default
run, and every cost, ratio and rank downstream of them moves at every
destination.

- `charge_insurance` is new in `CalcConfig` and defaults **False**. It is the
  only cost flag in the module that is off because the charge is out of SCOPE
  rather than incorrect; `charge_tanker_flights` is the other shape, gated
  because this module has no scenario the charge belongs to.
- `_mission_cost_prologue` zeroes `liability_cost` and `launch_ins_raw`
  immediately after the `_ops_cost_constants` unpack, not at their two use
  sites, so the three sums `_mission_cost_tail` must keep written out term for
  term are untouched. Adding 0.0 to a finite float is exact, which is why
  `charge_insurance = True` is bit-identical to 1.19.1 rather than merely equal
  to it.
- The Stage 4 preview banner gains an `Insurance` line, beside `Programme` and
  `Calendar`.
- **Module 3 is not touched and its two rows are still read.** No Stage 3
  re-run, no CSV schema change, and nothing in `_MODULE3_REQUIRED_OPS` moves.

**`1.21.0`  constant prices, and a capacity ceiling that binds quantity.** Full
write-up: [calc v1.21.0](#calc-v1210). One config field REPLACED rather than
added, and **two new output columns**; a default run's ratios, fleet sizes and
payload mixes all move, at every destination except `earth_surface`.

- `model_market_saturation` (bool) is **gone**, replaced by `market_model`
  (str), defaulting `"capacity_cap"`. The four legal values are exported as
  `MARKET_MODELS` so the dashboard's dropdown resolves from the module rather
  than from a second list; `_market_mode()` validates and **raises** on an
  unrecognised value rather than defaulting to one.
  `market_model = "elasticity"` is the old `True`, and reproduced every figure
  measured from v1.14.0 to v1.20.0 -- until calc `1.21.1` fixed a defect that
  was in the curve as well; see [calc v1.21.1](#calc-v1211).
- `demand_elasticity` is unchanged and is now read **only** in `"elasticity"`
  mode.
- New output columns: `market_clearing_fraction`, `unsold_payload_kg` and
  `market_model`. The first two sit beside `saturation_multiplier` rather than
  replacing it, because a PRICE multiplier and a QUANTITY clip are different
  claims; `saturation_multiplier` stays 1.0 in every mode but `"elasticity"`.
  **An archived CSV without these three columns is a pre-1.21.0 run**, which is
  the fastest way to tell one.
- **`market_model` is stamped into every row**, for the reason
  `delivery_destination` and `pipeline_version` are: it identifies the run. The
  same code now gives four answers 20% to 49% apart, so a version stamp alone
  no longer says what produced a catalog. It is NOT provenance and
  `verify.py` does not strip it before hashing: `catalog_date` and
  `pipeline_version` are stripped because they move without the model moving,
  and this moves only when the model does.
- `capacity_allowance_kg()` and `_delivery_window_yr()` are new. The window is
  `[duration + (N-1) x cadence/F] / N`, so `cap x mission_duration` at N = 1
  and `cap x cadence/F` in the limit.
- `optimal_payload_mix()` takes an optional `caps` mapping: per-phase upper
  bounds, which make it a BOUNDED fractional knapsack, still solved exactly by
  the same greedy walk. `caps=None` is bit-identical to the pre-1.21.0 walk.
- `_capped_sale_value()` is new and handles the raw cargo, which cannot be
  reshaped.
- `programme_options()` returns `[(1, 1, 1)]` in `"single_mission"` mode, and
  `_programme_ladder_cached`'s memo key gains the market model because of it.
- The monotone-ladder warning now fires on `market_model = "unbounded"` as well
  as on `model_rig_service_life = False`. Those are the two ways to leave the
  objective monotone in N and only one of them was guarded.
- `market_mode` is resolved once per asteroid in `evaluate_asteroid` and
  threaded like `markets`, rather than derived per candidate. See below; it is
  a performance fix for a cost this release introduced, and it is bit-identical
  (all eight cell hashes, both market models).
- **Stage 2 is not touched.** No `annual_market_kg` change, no schema change,
  no re-run: the ceilings the cap reads are the ones already in the catalog.

**`1.21.1`  the ceilings recalibrated; the levels do not move.** Full
write-up: [calc v1.21.1](#calc-v1211). No config field and no output column;
one cell of four moves under `capacity_cap` and the two raw cells move under
`elasticity`.

- `_RESIDUAL_PHASE` and `_PHASE_MARKET_ALIAS` are new, mapping
  `"other (bulk silicate)"` to the `silicates` market it is already priced
  against. `phase_market_kg()` is the single lookup both the sale terms and the
  knapsack caps now go through.
- **No change to `IN_SPACE_ANNUAL_DEMAND_KG`, `_DEMAND_SHARE_BY_CLASS` or
  `ANNUAL_WORLD_PRODUCTION_KG`**, and no Stage 2 re-run. The recalibration
  concluded the levels were already hard-wall numbers; see the release note.
- ⚠️  `market_model = "elasticity"` no longer reproduces v1.20.0 exactly. The
  defect was in the curve as well.

**`1.21.2`  one market was being sold twice.** Full write-up:
[calc v1.21.2](#calc-v1212). No config field and no output column; three of
the four cells move and the beneficiated N = 1 hash does not.

**`1.22.0`  four defaults moved; the ceiling stopped being a wall.** Full
write-up: [calc v1.22.0](#calc-v1220). Three config fields are new, four
defaults change, and one output column is added.

- **New config: `sell_surplus_at_discount`** (True) and
  **`surplus_price_fraction`** (0.5). Under `market_model = "capacity_cap"`,
  mass past a commodity's ceiling now sells at that fraction of full price
  instead of earning nothing. Read by nothing else; the other three market
  models have no ceiling to be past.
- **New config: `model_learning_curve`** (False), gating the existing
  `learning_curve_rate`, which keeps its 0.85 and is now read only when the
  flag is on. The flag is resolved to a RATE in the cost prologue rather than
  carried as a second field, so the prologue tuple's shape and ORDER are
  unchanged -- see the warning on that tuple in `CLAUDE.md`.
- **Defaults changed**: `model_reliability` True -> **False**,
  `apply_wacc_compounding` True -> **False**, and the two new flags above.
  `model_reliability_growth` stays True and is inert while reliability is off;
  `model_programme_calendar` stays True and is inert at a zero WACC.
- **New output column: `surplus_payload_kg`**, mass sold past a ceiling at the
  discount. It is a SECOND column rather than a reinterpretation of
  `unsold_payload_kg`, which keeps its meaning of mass that earned nothing; the
  two are exclusive on any one run and `verify.py` check 7 asserts it. A
  catalog stamped `calc 1.21.x` has no such column, which is how you tell it is
  a hard-wall cell.
- **Internal**: `_capped_sale_value` returns a 3-tuple,
  `(value, unsold_kg, surplus_kg)`, up from 2. `optimal_payload_mix` takes
  `surplus_price_frac` and returns `surplus_kg` in its result dict.
  `_price_programme`'s tuple gains `surplus_kg` at index 10, APPENDED, because
  `_objective_key` reads indices 1 and 2 off it positionally.
- **`verify.py`**: `RESET_FIELDS` is new and `run_cell` puts all five back from
  the dataclass before every cell. Four of the five are this release's, and the
  rule is v1.21.0's: a field joins that list the moment a cell can differ on it.

**`1.23.0`  the depletion cap comes off.** Full write-up:
[calc v1.23.0](#calc-v1230). No config field is added and no output column; one
default changes.

- **Default changed**: `max_mining_fraction` 0.05 -> **1.0**. A mission may
  remove the whole body, and the haul is bounded by the dig rate, the capsule
  volume and the rocket equation instead.
- **No schema change.** `mineable_kg` is still on `AsteroidContext` and
  `max_mining_fraction` is still a config field with the same name, range and
  meaning, so a catalog stamped `calc 1.22.0` and one stamped `1.23.0` carry
  identical columns. **The stamp is the only thing that distinguishes them**,
  which makes this the release where reading the stamp matters most.
- ⚠️  **Both beneficiated cells are bit-identical to 1.22.0**, so a
  hash alone does not tell those two releases apart on either of them. The raw
  cells differ.
- **`campaign/run_cell.py`**: the ledger records `surplus_kg`. `population.py`
  is deliberately NOT updated, because its `usecols` raising on an older
  archive is the behaviour that file wants.
- **`run_pipeline.py`**: four new flags, `--surplus-sales` /
  `--no-surplus-sales` with `--surplus-fraction F`, `--reliability`,
  `--learning-curve` and `--cost-of-capital`, each with a `--no-` partner.
  Same precedent as v1.21.0's `--market-model`: **a field a cell can differ on
  needs a way to say so from the command line**, or the headless path cannot
  express a run the docs instruct the reader to make -- and `campaign/`
  reaches Stage 4 only by shelling out to this file, so without them no future
  campaign could reproduce a 2026-09 cell. Defaults in `--help` are read off
  the dataclass; `--surplus-fraction` is validated by `unit_float` at the flag
  as well as by `market_config_check` in the model. Verified end to end: the
  four together return the raw cislunar sample cell to **25.7233x, 2017 KJ5**.
- **`market_config_check(config)`** is new in `calc.py` and is called from
  `build_profitability_catalog` beside `destination_check`. It refuses a
  `surplus_price_fraction` outside [0, 1].

- `phase_market_key()` is new: the market IDENTITY of a phase, where
  `phase_market_kg()` is its size. It takes `markets` so it resolves the alias
  the same way that function does -- a phase's own Stage 2 row wins, the alias
  is the fallback -- and the two agreeing by construction is the point.
- **`sale_terms` is a 4-tuple**, `(kg, price, ceiling, market_key)`, up from 3.
  Four consumers, all updated. This is the one schema-shaped change in the
  release and it is internal: no CSV column moved.
- `optimal_payload_mix` takes `cap_keys`, and **`caps` is now keyed by market
  and consumed in place** rather than keyed by phase and read. `caps=None`
  and `want_phase` are unchanged and were re-proved bit-identical.
- **No change to `IN_SPACE_ANNUAL_DEMAND_KG`, `_PHASE_MARKET_ALIAS`'s content,
  or any Stage 2 table**, and no Stage 2 re-run. The ceilings are the same
  numbers; what changed is that one of them is now spent once.
- `verify.py` check 6 gained phase-ceiling coverage, and **check 7 was added to
  `verify.py check`**, which had never run it.

**`1.24.0`  the minerals, not the four fractions.** Full write-up:
[master v1.38.0 / catalog v1.7.0 / mineral_value v1.11.0 / calc v1.24.0](#master-v1380--catalog-v170--mineral_value-v1110--calc-v1240). One config field and one output column are added, and the new
field defaults ON.

- **New field**: `model_mineral_phases` (default **True**). False drops
  `comp_phases` at load and is bit-identical to 1.23.0 on all four
  `verify.py` cells.
- **New output column**: `mineral_phases`, whether the row was valued by its
  phases. It describes the run as much as the body and is not recoverable
  from any other column.
- **New function**: `phase_price_check`, called beside `destination_check`;
  a catalog phase with no Stage 2 row refuses the run.
- **Readers of the ice fraction** (ISRU feed, the per-body context, the
  cargo-water bake) take the water phase through `_row_water_fraction`.
- **Needs** Stage 2 at mineral_value 1.11.0 and a catalog at contract 1.7.0;
  with an older catalog it runs the four-fraction model whatever the switch
  says.

**`1.25.0`  the refinery, flown.** Full write-up: [master v1.39.0 / calc v1.25.0](#master-v1390--calc-v1250). One config field
and two output columns are added, and the field defaults ON.

- **New field**: `model_refinery` (default **True**). False is v1.24.0 to the
  bit on all four `verify.py` cells.
- **New output columns**: `refinery_kg` (in `hardware_total_kg`, and costed
  in the rig) and `refinery_power_w` (in `processing_power_w`).
- **Reads** Stage 2's `refining_kwh_per_kg`, `price_before_processing_usd_per_kg`
  and `value_route` (mineral_value 1.11.0) and Module 3's "In-space
  processing plant throughput"; a Stage 2 table without them leaves the
  refinery off.

**`1.26.0`  the detailed phases.** Full write-up: [master v1.40.0 / catalog v1.8.1 / mineral_value v1.12.0 / calc v1.26.0](#master-v1400--catalog-v181--mineral_value-v1120--calc-v1260). One config
field and one output column are added, and the field defaults ON.

- **New field**: `model_detailed_phases` (default **True**): read the
  catalog's `comp_phases_detailed` rather than `comp_phases`. False is v1.25.0
  to the bit on all four `verify.py` cells. `load_all_catalogs` keeps at most
  one of the two columns, and every reader asks `_row_phases_text`.
- **New output column**: `detailed_phases`, whether the row's phases were the
  detailed ones; the worked calculation trims the body to that column.
- **The Fe-Ni alloys are one product** (`_INSEPARABLE`): kamacite, taenite and
  tetrataenite are intergrown in one metal, so they are loaded, concentrated
  and sold as `nickel-iron` at their fraction-weighted value and energy.
  Loading them as three phases moved the beneficiated cells up to 43% both
  ways, through the concentration search's best-phase bound; see the
  write-up.
- **Needs** a catalog at contract 1.8.0 and Stage 2 at mineral_value 1.12.0;
  `phase_price_check` refuses a detailed phase Stage 2 does not price, and an
  older catalog runs the `comp_phases` model whatever the switch says.

**`1.27.0`  the settle-up overshoot.** Full write-up: [master v1.43.0 / calc v1.27.0](#master-v1430--calc-v1270). One config
field and one output column are added, and the field defaults ON.

- **New field**: `repair_settled_overshoot` (default **True**): when the
  settled stack lands over the vehicle, re-solve the payload at the settled
  hardware and price the candidate again under that ceiling, up to three
  times, instead of refusing it. False is v1.26.0 to the bit.
- **New output column**: `settle_repairs`, how many times the row's mission
  was re-solved; 0 for one that fit. A row without the column predates the
  repair, and the worked calculation derives it as its run refused.
- **The concentration search refines around the best unrepaired coarse rung
  as well as the overall one**, so the repair only ever adds options.

**`1.28.0`  the damped sizing loop.** Full write-up: [master v1.47.0 / calc v1.28.0](#master-v1470--calc-v1280). One config
field and one output column are added, and the field defaults ON.

- **New field**: `damp_sizing_loop` (default **True**): when a pass of the
  sizing loop after the first does not close, step the state back toward the
  last state that closed, halving the step down to a thousandth, and keep
  iterating at the reduced step instead of refusing the candidate. A damped
  loop must converge. False is v1.27.0 to the bit.
- **New output column**: `sizing_damped`, how many times the row's sizing loop
  backed off, counting any repair's re-solves; 0 for a mission whose every pass
  closed. A row without the column predates the damping, and the worked
  calculation derives it as its run refused.
- **The pre-filter's second stage sizes its stage off a floor** when the
  damping is on and the return is not ISRU: the full-vehicle outbound load
  plus the empty return vehicle's, less the loop's 1%.
- **The concentration search refines around the best undamped coarse rung as
  well**, so the damping only ever adds options.

**`1.29.0`  a stack the repair solved at capacity flies.** Full write-up: [master v1.51.0 / calc v1.29.0](#master-v1510--calc-v1290). One config
field is added, and it defaults to a tolerance.

- **New field**: `launch_capacity_rtol` (default **1e-9**): the settle-up
  recheck refuses a stack only when it lands more than this fraction of the
  vehicle's capacity to LEO over it, so a payload the overshoot repair
  re-solved to exactly the vehicle's capacity is not refused for the rounding
  of its own solve. 0.0 is v1.28.0 to the bit. No output column; the worked
  calculation reads the row's stamp to know which test its run used.

**`1.30.0`  the lunar descent is Apollo's.** Full write-up: [master v1.52.0 / calc v1.30.0 / mineral_value v1.15.0 / transportation v1.21.0](#master-v1520--calc-v1300--mineral_value-v1150--transportation-v1210).
`DV_NRHO_TO_LUNAR_SURFACE_KM_S` is 0.730 + 2.050 km/s, where it was 0.730 +
1.870, following spacecost v0.9.0's descent row. It moves `lunar_surface` and
nothing else. No config field or column moved.

**`1.31.0`  an eighth destination, `gto`.** Full write-up: [master v1.54.0 / calc v1.31.0 / mineral_value v1.16.0](#master-v1540--calc-v1310--mineral_value-v1160).
`delivery_destination` accepts `gto`: `_gto_capture_dv_km_s` binds the
GTO ellipse at LEO perigee, `ret_gto_prop` and `ret_gto_aero` (the
aerobrake trim) are two more return legs, and `DELIVERY_ARCHITECTURES`
gains a depot entry. No plane change is charged, which is optimistic for a
high-inclination arrival. No config field or output column moved, and
`MEASURED_DEST_SECONDS` has no `gto` row: nothing has measured one.

**`1.32.0`  making ISRU propellant costs energy and a plant.** Full write-up: [master v1.55.0 / calc v1.32.0 / transportation v1.23.0](#master-v1550--calc-v1320--transportation-v1230).
- **New field**: `model_isru_processing` (default **True**): Module 3's
  `isru_processing_wh_per_kg` is added to the processing draw over the stay,
  in the sizing loop and at the settle-up, and the plant that makes the
  propellant (`refinery_plant_kg` at Module 3's "ISRU propellant plant
  throughput") flies in `hardware_total_kg` and is costed at the rig's rate.
  The loop does not carry the plant in its state: it is derived from the
  propellant made and the stay, which it does carry. A propellant whose
  processing energy is NaN is refused for ISRU. `False` is v1.31.0 to the bit.
- **Default moved**: `isru_processing_usd_per_kg` **50.0 -> 0.0**, retired;
  `50.0` with `model_isru_processing = False` reproduces v1.31.0.
- **New output columns**: `isru_plant_kg`, `isru_processing_power_w`.
- **Schema guard**: `schema_check` names the new propellant column and the
  new ops row, with what their absence reverts.

**`1.33.0`  the cargo valuation moves to spacevalue.** Full write-up: [master v1.60.0 / calc v1.33.0](#master-v1600--calc-v1330).
- **Paired with spacevalue `v0.2.0`**: the mineral and phase walk, refinery,
  market ceilings and payload knapsack are `spacevalue.cargo`, imported back
  under the same names. A spacevalue repin that moves a float there is a calc
  bump.
- No config field and no output column added or removed; every number
  bit-identical to 1.32.0.

**`1.34.0`  an opt-in spin limit.** Full write-up: [master v1.61.0 / calc v1.34.0](#master-v1610--calc-v1340).
- **New config field**: `model_spin_limit` (default `False`). On, a body whose
  measured `rotation_period_h` is shorter than its lift period,
  `sqrt(3 pi / (G rho))` at its `density_gcm3`, is declined before any
  candidate is priced. A body with no measured period, or no density, is never
  declined. `False` is 1.33.0 to the bit.
- **New output column, only with the limit on**: `spin_lift_period_h` (None
  where the body has no density). A default run's columns are unchanged.
- **New functions**: `spin_lift_period_h`, `spin_limited`.

**`1.45.0`  sixteen method flags on by default.** Full write-up: [master v1.73.0 / calc v1.45.0](#master-v1730--calc-v1450).
- **Defaults moved to `True`**: `model_raw_excavation_power`,
  `offer_both_apsides`, `model_rig_calendar_cadence`,
  `reclose_volume_capped_hold`, `model_market_wave_clock`,
  `model_body_resource_budget`, `model_isru_feed_budget`, `refit_rtg_ceiling`,
  `search_concentration_past_purity`, `relax_oscillating_sizing`,
  `gate_surface_escape`, `model_cargo_volume`, `model_launch_liquid_volume`,
  `model_return_coast_boiloff`, `model_repeat_manifest`,
  `price_engineered_hold`.
- **`_combo_key_bound`**: under `model_repeat_manifest` the cost floor charges
  the least share of the rig a programme's flights carry, not none of it.
- **No new config field, function or output column**; with the sixteen set to
  `False` every number is bit-identical to 1.44.0.

**`1.46.0`  one allowance per in-space market.** Full write-up: [master v1.75.0 / mineral_value v1.21.0 / transportation v1.26.1 / calc v1.46.0](#master-v1750--mineral_value-v1210--transportation-v1261--calc-v1460).
- **No line of this module changed.** The stamp moves because
  `spacevalue.cargo` moved under it (spacevalue v0.2.0 to v0.7.0):
  `phase_market_key` returns a row's `market_id` where the Stage 2 table
  carries one, so `caps` and the ladder's pooling spend one allowance per
  in-space demand class instead of one per commodity.
- A Stage 2 table without `market_id` (contract before 1.19.0) keeps a
  market per name, so an archived run reads as it did.
- **No new config field, function or output column.**

**`1.47.0`  the heat shield scales with entry speed; the electric stage that burns on the way home flies home.** Full write-up: [master v1.85.0 / calc v1.47.0](#master-v1850--calc-v1470).
- **New config fields**: `separate_ep_units` (default `True`, supersedes `carry_ep_home`) and `scale_tps_with_entry_speed` (default `True`).
- **New output columns**: `tps_frac` and `ep_return_unit_kg`.
- (Recorded here at master v1.89.0; the release did not add the lines.)

**`1.48.0`  Stage 3's spacecost v0.19.0 tables.** Full write-up: [master v1.86.0 / mineral_value v1.22.1 / transportation v1.28.0 / calc v1.48.0](#master-v1860--mineral_value-v1221--transportation-v1280--calc-v1480).
- **No line of this module's model changed**; the stamp moves because the tables under it did.
- **No new config field, function or output column.**

**`1.49.0`  spacecost v0.23.0, spacevalue v0.9.0, `prices-2026-12-02b` and `data-2026-12-03` under it.** Full write-up: [master v1.89.0 / catalog v1.13.0 / mineral_value v1.23.0 / transportation v1.31.1 / calc v1.49.0](#master-v1890--catalog-v1130--mineral_value-v1230--transportation-v1311--calc-v1490).
- **No line of this module's model changed**; the stamp moves because the catalog, prices and tables under it did.
- **No new config field, function or output column.**

**`1.49.1`  the search ranks candidates by key; the winner is evaluated in full once.** Full write-up: [master v1.90.0 / calc v1.49.1](#master-v1900--calc-v1491).
- **No number moves**; every row is the full evaluation's, held to its key by `_check_winner`.
- **New functions**: `_cand_key`, `_same_bits`, `_check_winner`, `_audit_key_totals`; module switches `_KEY_ONLY_SEARCH`, `_KEY_ONLY_AUDIT`, `_KEY_ONLY_RAISE` and the counter `_KEY_ONLY_STATS` (measurement and gate only).
- **New keyword** `key_only` on `_evaluate_combo_at_ratio` and `evaluate_combo` (default False: the full result, as before).
- **No new config field or output column.** Pairs with an `es_core` built at this commit: its `ProgrammeLadder` answer carries the winning rung's total and gross.

**`1.49.2`  the Rust ladder sells a capped rung itself.** Full write-up: [master v1.91.0 / calc v1.49.2](#master-v1910--calc-v1492).
- **No number moves.**
- calc passes `sale_terms`, `surplus_frac`, `engineered` and `sale_hook` to `ProgrammeLadder.run`, and seeds `cap_by_programme` with the winner's native sale; new module global `_ES_SALE_HOOK` (verify.py check 8 only).
- **No new config field, function or output column.** Pairs with an `es_core` built at this commit.

**`1.49.3`  the Rust ladder computes the programme helpers itself.** Full write-up: [master v1.96.0 / calc v1.49.3](#master-v1960--calc-v1493).
- **No number moves.**
- calc passes `fleet_ladder` (the unfiltered fleet ladder) to `ProgrammeLadder.run`; new module constant `_ES_LADDER_INPUTS`, held at import to `es_core.ProgrammeLadder.INPUT_NAMES`.
- **No new config field, function or output column.** Pairs with an `es_core` built at this commit.

**`1.44.0`  the FAA per-event fee, opt-in.** Full write-up: [master v1.72.0 / calc v1.44.0](#master-v1720--calc-v1440).
- **New config fields**: `charge_faa_event_fee` (default `False`),
  `faa_fee_usd_per_lb` (0.25), `faa_fee_cap_usd` (30,000).
- **New function**: `faa_event_fee_usd`.
- **No new output column**; with the flag off every number is bit-identical
  to 1.43.0.

**`1.43.0`  performance only: the ladder's market pooling, hoisted.** Full write-up: [master v1.70.0 / calc v1.43.0](#master-v1700--calc-v1430).
- **No new config field, function or output column**; every number
  bit-identical to 1.42.0.

**`1.42.0`  performance only: the rung bound.** Full write-up: [master v1.69.0 / calc v1.42.0](#master-v1690--calc-v1420).
- **New config field**: `prune_dominated_rungs` (default `True`). Off is
  1.41.0's ladder to the bit; on gives the same rows, faster.
- **New function**: `_rung_gross_ceiling`. `_price_programme` takes an
  `incumbent` and returns None for a rung it skips.
- **No new output column**; every number bit-identical to 1.41.0.

**`1.41.0`  performance only: the combo bound.** Full write-up: [master v1.68.0 / calc v1.41.0](#master-v1680--calc-v1410).
- **New config field**: `prune_dominated_combos` (default `True`). Off is
  1.40.0's search to the bit; on gives the same rows, faster.
- **New functions**: `_combo_key_bound`, `_combo_bound_applies`, and
  `_pass1_cascade` and `_ep_stage_floor`, moved out of
  `_closes_carrying_its_own_stage` unchanged so the two pruners read one
  statement of pass 1. New constants `_NO_BOUND_KEY`, `_NO_RESULT_KEY`,
  `_BOUND_REL`.
- **No new output column**; every number bit-identical to 1.40.0.

**`1.40.0`  two opt-in flags finished.** Full write-up: [master v1.67.0 / calc v1.40.0](#master-v1670--calc-v1400).
- **No new config field and no new output column.** `refit_rtg_ceiling` and
  `model_body_resource_budget` mean more than they did, so a flag-on result can
  differ from 1.39.0's. Both stay `False`.
- **New constant**: `_LOAD_RESIZE_TRIES`.

**`1.39.0`  four opt-in changes.** Full write-up: [master v1.66.0 / calc v1.39.0](#master-v1660--calc-v1390).
- **New config fields**, all default `False`: `size_ep_on_flown_load`,
  `carry_ep_home`, `model_repeat_manifest`, `price_engineered_hold`.
- **No new output column** and no changed public signature.

**`1.38.0`  seven opt-in changes.** Full write-up: [master v1.65.0 / calc v1.38.0](#master-v1650--calc-v1380).
- **New config fields**, all default `False`: `refit_rtg_ceiling`,
  `search_concentration_past_purity`, `relax_oscillating_sizing`,
  `gate_surface_escape`, `model_cargo_volume`, `model_launch_liquid_volume`,
  `model_return_coast_boiloff`.
- **No new output column.** `asteroid_dv_options` offers carry `dv_capture_m_s`, and
  `evaluate_combo` takes it as a new keyword, default 0.

**`1.37.0`  three opt-in method changes.** Full write-up: [master v1.64.0 / calc v1.37.0](#master-v1640--calc-v1370).
- **New config fields**, all default `False`: `model_market_wave_clock`,
  `model_body_resource_budget`, `model_isru_feed_budget`.
- **No new output column** and no changed public signature.

**`1.36.0`  five opt-in method changes.** Full write-up: [master v1.63.0 / calc v1.36.0](#master-v1630--calc-v1360).
- **New config fields**, all default `False`: `model_raw_excavation_power`,
  `model_rated_array_cost`, `offer_both_apsides`,
  `model_rig_calendar_cadence`, `reclose_volume_capped_hold`.
- **No new output column.**
- **Changed signatures**: `rig_trips_per_ship` gains `cadence_yr`;
  `_mission_cost_prologue` and `mission_cost_usd` gain `plant_rated_per_w` and
  `ep_rated_per_w`.
- **New function**: `_rig_age_yr`.

**`1.35.0`  eight fixes off the default path.** Full write-up: [master v1.62.0 / calc v1.35.0](#master-v1620--calc-v1350).
- **No new config field and no new output column.**
- **Changed signatures**: `_tank_frac_per_kg(propellant)` loses `config`;
  `_prefilter_probe(asteroid_row, combos, ops_df, config)` gains `ops_df` and
  returns three counts; `mission_cost_usd` and `_mission_cost_tail` gain
  `fleet_ships=None`; `mining_success_probability` and
  `_mining_reliability_cached` gain `fleet_ships=1`, whose default is the serial
  1.34.0 curve.
- **Columns that read differently on a path the release names**:
  `end_of_mission_cost_usd` can be negative with `apply_wacc_compounding` on;
  `rig_terminal_value_usd` is the mean per rig on a partial programme;
  `programme_options_priced` falls when `nre_amortization_missions` > 1 with the
  search on.

# Measurement history

What the numbers used to be, why they moved, and the rule this project keeps
relearning about predicting them. **Every table here names the release and the
catalog it belongs to. If one does not say, do not use it.**

The current answers are in the README:
[Results](README.md#older-full-matrices) for the model,
[What a first run costs](README.md#what-a-first-run-costs) for the wall clock.

## The 2026-09 campaign: population detail

Moved here from CLAUDE.md on 2026-10-17. Every figure below is the 2026-09 campaign (calc 1.21.2) or older, as each paragraph says; none of it is what a default run answers today, which is README's.

Everything from here to "When a number changes" is **measurement**, not
guidance.

Read it before re-measuring anything, and before "fixing" a result that looks
wrong: that is what it is for. **The headline numbers themselves are
[README.md's](README.md#older-full-matrices)**; what is
here and not there is the per-destination detail, the invariants, and the
claims each cell retired.

### ✅ THE COMPLETE 28-CELL MATRIX IS MEASURED (calc `1.21.2`, 2026-09-11/13)

🚨  **AND EVERY CELL BELOW WAS PRICED ON spacecost 0.3.x, WHICH master
`1.35.0` REPINNED PAST.** spacecost `v0.4.0` re-audited the launch table and
changed the delivered-price model, so Stage 2 and Stage 3 both re-price and no
flag in this repo restores the old tables: reproducing a cell here needs the
2026-08-11 catalog, the frozen `campaign/stage2/` prices and the spacecost 0.3.x
tables now frozen under `campaign/stage3/`. ⚠️  **The live
`asteroid_pipeline/` has held spacecost `v0.12.0`'s tables since 2026-10-17,
a mineral_value 1.15.0 Stage 2 since 2026-10-07, and the `data-2026-10-21b`
catalog since 2026-10-21** (`data-2026-09-29c` from 2026-09-29; the earlier Stage 2 tables are frozen under
`campaign/stage2/mineral_value-*/`; the `v0.4.0` tables it held from
2026-09-24, the `v0.5.0` ones from 2026-09-28, the `v0.6.0` ones from
2026-10-06, the `v0.7.0`, `v0.8.0` and `v0.9.0` ones from earlier on
2026-10-07 and the `v0.10.0` ones from later that day (`v0.11.0` changed no
table) are frozen under `campaign/stage3/spacecost-0.4.0/`, `-0.5.0/`,
`-0.6.0/`, `-0.7.0/`, `-0.8.0/`, `-0.9.0/` and `-0.10.0/`), and `campaign/run_cell.py` refuses to run a campaign cell against them. Two things below are now wrong about the MODEL rather than about
a level: **SLS Block 1B (Cargo)** is `concept` and has left the search, and the
grid it left is 48 vehicles, not 17. A 300-row cislunar stride sample on the
default configuration measured the repricing at a median **1.58x worse**
objective on the same bodies, best row 5.71x to 9.10x; that is a sample, and
[THE SAMPLING RULE](#the-sampling-rule) applies to it. See
[master v1.35.0](versions.md#master-v1350--mineral_value-v1100--transportation-v1160).

🚨  **AND AS OF calc `1.22.0` IT IS NO LONGER WHAT A CONFIGURE-NOTHING RUN
ANSWERS.** Four defaults moved on 2026-09-14 and every cell below predates
them: the surplus past a market ceiling was **abandoned** rather than sold at
half price, and reliability, the learning curve and the cost of capital were
all **charged**. Set `sell_surplus_at_discount` False, `model_reliability`
True, `model_learning_curve` True and `apply_wacc_compounding` True to
reproduce anything in this section.

⚠️  **AND calc `1.23.0` ADDS A FIFTH: `max_mining_fraction` is 1.0
now, not 0.05.** Set it back to reproduce this section. It is the mildest of
the five and the easiest to forget, because it is bit-identical on both
BENEFICIATED cislunar cells and moves the raw N = 1 cell 5.11%; a reproduction
that checks a beneficiated cell and stops will pass without it.

🚨  **AND calc `1.24.0` ADDS A SIXTH, AND IT IS NOT A DIAL BUT A DIFFERENT
COMPOSITION: `model_mineral_phases` is True.** A body is sold as the minerals
Stage 1's `comp_phases` says it is made of, so troilite, chromite, magnetite and
CO2 ice are cargo that did not exist when this section was measured. Set it
False to reproduce anything here; it is bit-identical to 1.23.0 when you do.
It moves the median body by several percent and in BOTH directions by class
(D-types get worse), so it is the least safe of the six to scale by; the
measurement is in [calc v1.24.0](versions.md#master-v1380--catalog-v170--mineral_value-v1110--calc-v1240).

🚨  **AND calc `1.25.0` ADDS A SEVENTH: `model_refinery` is True**, and it
moves raw and concentrated cells in OPPOSITE directions, so no single factor
covers it either. Set it False as well; it is bit-identical to 1.24.0 when you
do. See [calc v1.25.0](versions.md#master-v1390--calc-v1250).

⚠️  **AND calc `1.26.0` ADDS AN EIGHTH: `model_detailed_phases` is True**, the
catalog's `comp_phases_detailed` (the alloy as kamacite, taenite, tetrataenite
and cohenite; the sulfide by species; phosphates and CAI oxides named). It is
the mildest of the eight in space, within 0.08% of every cislunar body on the
`verify.py` cells, and far from mild at `earth_surface` (median 25-33% better).
Set it False as well; it is bit-identical to 1.25.0 when you do. See
[calc v1.26.0](versions.md#master-v1400--catalog-v181--mineral_value-v1120--calc-v1260).

✅  **THE CURRENT ANSWER IS SEVEN FULL CELLS, AND IT IS README'S, NOT THIS
SECTION'S.** The default cell was run over the whole catalog at master v1.40.0
at every destination, cislunar on 2026-09-30 and the other six on
2026-10-01/03: see
[what a configure-nothing run answers today](README.md#what-a-configure-nothing-run-answers-today),
[the cislunar record](versions.md#the-full-catalog-default-cell-at-this-release-2026-09-30)
and [the other six](versions.md#the-six-other-destinations-at-this-release-2026-10-0103).
🚨  **They reorder the destinations**: the two surfaces lead and cislunar is
fourth, because spacecost `v0.4.0` made a kilogram on a surface dearer to
replace and one in orbit cheaper. Every "cislunar is the best case" below is a
2026-09 campaign statement.
⚠️  **It is not a ninth flag on this section.** Everything here also flew the
2026-08-11 catalog and the spacecost 0.3.x tables, and the catalog's 1.5.0
correction alone moves the median cislunar body by about a third, so no
setting of the eight flags reproduces a cell below on today's inputs.

⚠️  **DO NOT SCALE THESE CELLS BY A SINGLE RATIO.** On the capped cislunar
sample cells the four together are worth 2.6x on raw ore and 2.1x on the
default cell, the cost of capital alone is 42-52% of it, and the learning
curve runs the OTHER way and is exactly inert at N = 1. The decomposition is in
[calc v1.22.0](versions.md#calc-v1220). What is below is a measurement of the
model it names, which is why it is kept: it is still the only seven-destination
measurement the project has.

✅  **THE WHOLE CISLUNAR 2x2 HAS NOW BEEN MEASURED AT THOSE DEFAULTS.** All
four cells were re-run over the full catalog on 2026-09-16: **5.3483x /
3.9218x / 4.5298x / 3.1822x**, which is 2.09x to 3.11x better than this
section's cislunar row. Both evaluable counts reproduce exactly, and the
never-worse pairings hold on roughly 650,000 paired rows each with zero
exceptions. The population detail is in
[the full-catalog cislunar 2x2 at these defaults](versions.md#the-full-catalog-cislunar-2x2-at-these-defaults-2026-09-16).

🚨  **DO NOT RESCALE THIS SECTION BY ANY OF THOSE FOUR FACTORS.** They are
`cislunar` factors, they span 2.09x to 3.11x ACROSS the square, and the six
other destinations have not been re-run at all. The capped-sample projection
that the paragraph above quotes landed within 0.3% on the default cell and
**10.7% low on raw ore**, so even the release's own decomposition is not a
single number. Every other statement in this section is still a `1.21.2`
statement.

⚠️  **And the projection that held was the NARROW kind.** A capped sample
predicting a MODEL ratio over identical rows is not the same act as predicting
a wall clock, which is what THE SAMPLING RULE is about.

🚨  **The headline matrix and the result highlights are in
[README.md](README.md#older-full-matrices), and are not
copied here**, for the reason this file gives everywhere else: name one
authority or you have two. What follows is the part a README should not carry:
per-destination depth, the invariants, and the claims each cell retired. The
campaign's own record, including what it cost and what it cannot support, is
[`campaign/FINDINGS.md`](campaign/FINDINGS.md).

**Seven destinations are measured now**, not five. `mars_orbit` and `geo` had
never had a cell run at either until this campaign, so every "at every
destination" sentence below means one of two things and you have to check which:
the **2026-09** campaign measured the objective, the evaluable set, the winner
and the invariants at all seven, and nothing else at any of them.

✅  **THAT GAP IS CLOSED AS OF 2026-09-14: EVERY SECTION BELOW IS NOW A 2026-09
`capacity_cap` MEASUREMENT.** The 2026-09 campaign extracted the winner row and
ran the invariants and nothing more, so the propellant shares, the vehicle
shares, the rig's two bounds, the cadence and the saturation diagnostics
remained 2026-08 `elasticity` figures with insurance charged for three days.
`campaign/population.py` re-derived all of them from the archived cells under
`campaign/cells/`, which carry every column needed: **one pass, about ten
minutes, and no stage re-run.** See
[the population re-derivation](versions.md#the-population-re-derivation-2026-09-14).

🚨  **RE-READING A CELL IS THE CHEAPEST MEASUREMENT IN THIS PROJECT AND IT WENT
UNTAKEN FOR THREE DAYS WHILE FIVE SECTIONS CARRIED A WARNING INSTEAD.** The
campaign cost 26 hours of compute and archived 11 GB precisely so that questions
like these would not need a re-run; the tables above sat stale because nobody
had written the reader, not because the data was missing. **When a section says
"not re-derived", check whether the inputs are already on disk before believing
the cost.**

⚠️  **Four of the five sections changed a documented CONCLUSION, not just a
level**, which is the argument against leaving such a gap open: `mars_surface`
stopped being the exception to the beneficiated inversion, `saturation_multiplier`
turned out to be identically 1.0 and therefore dead as a diagnostic, "ISRU tracks
hydrolox to within 0.03 pp" failed at three destinations, and iodine went from
winning two beneficiated cells to three.

Two facts everything below leans on: **`cislunar` was the best case on all
four settings of this campaign** (it is not at master v1.40.0; see the banner
above), though `mars_orbit` was within 11% of it on the default cell,
and **the programme search never changes the evaluable set** at any of the seven
destinations, as it must not, since N enters nothing in the mass cascade.

🚨  **THE 28-CELL MATRIX IS NOT COMPARABLE CELL-FOR-CELL WITH THE 20-CELL ONE,
AND FOUR THINGS MOVED AT ONCE**, so no single delta can be attributed to any
one of them:

| what moved | from | to |
|---|---|---|
| destinations | five | **seven** |
| `market_model` | `elasticity` | **`capacity_cap`** |
| `charge_insurance` | True | **False** |
| price epoch | 2026-08-23 | **2026-09-09** |

The superseded matrix, the per-cell wall clocks and what the campaign cannot
support are in
[the 28-cell campaign](versions.md#the-28-cell-campaign-2026-09).

🚨  **AND THE THING TO INTERNALISE IS THAT THE WINNER MOVED AND THE POPULATION
DID NOT.** Winner rows moved 8-69% between the two campaigns; the beneficiation
population medians moved **0.1 to 2.3 percentage points**:

| destination | benef, winner row | benef population median, 2026-09 | the same, 2026-08 |
|---|---|---|---|
| `cislunar` | -8.4% | **+39.4%** | +39.5% |
| `lunar_surface` | -36.5% | **+66.1%** | +63.8% |
| `earth_surface` | -6.5% | **+77.7%** | +77.7% |

⚠️  The columns use opposite conventions and are not each other's negation; the
median is `median(1 - r)` over the evaluable population, which is the committed
convention, and the winner column is one row against its 2026-08 counterpart.

✅  **This is the sharpest instance in the project of the rule under
[A diagnostic describes the WINNER](LESSONS.md#a-diagnostic-describes-the-winner-not-the-search-that-produced-it).**
`capacity_cap` and the insurance removal reshaped the TOP of the distribution
and left the middle where it was. **A headline that moves 50% over a median that
moves 0.1 pp is a statement about one asteroid**, and this file is full of
headline numbers. Quote a median before claiming the model changed.

#### What the two new destinations settled

⚠️  **They are not two more of the same thing, and that is why they were worth
adding together.** `mars_orbit` is the control on the ISRU discount: it takes
the base utility profile, so it isolates how much of the `mars_surface` result
is the crust rather than the distance. `geo` is the control on the other end,
the smallest in-space market in the model at 40 t/yr, where `earth_surface` is
the one whose market is so deep that saturation is numerically inert.

✅  **`mars_orbit` came second at all four settings and is the most reachable
destination in the model**, 956,090 evaluable bodies beneficiated against
`cislunar`'s 660,253. **So the ISRU discount that carries the `mars_surface`
result is a property of being ON Mars, not of Mars**, which is exactly what an
empty override dict was put there to test. Distance is an advantage here: a
main-belt body is cheaper to deliver to Mars than to Earth.

🚨  **`geo` IS WORST RAW AND THIRD BEST BENEFICIATED, SO THE DESTINATION
RANKING DEPENDS ON THE CONFIGURATION.** It is 5th of the in-space five as a
single raw mission and 3rd as a beneficiated programme. This file already says
every propellant-share claim is a statement about a configuration rather than
about the model; that caution now reaches **which destination is best**.

The mechanism is the utility table and not delivery cost: `geo` is priced at
$12,526/kg on spacecost 0.3.x (and $8,046 on `v0.4.0`, $8,462 on `v0.8.0`,
still), *above*
cislunar, and still loses at N = 1, because it is the first
destination whose overrides run downward on **metals and rock** rather than
volatiles. Concentrating is therefore worth more at `geo` (-58.3%) than
anywhere else measured, which extends rather than contradicts this file's
standing finding that `cislunar` is the WORST place to concentrate: the value
of beneficiation tracks how little the destination pays for what you would
otherwise ship.

🚨  **AND THE FIRST THING A `mars_orbit` CELL WOULD HAVE MEASURED WAS A DEFECT,
WHICH IS WHY IT IS WORTH RUNNING A DESTINATION EARLY.** `synodic_period_yr`'s
second argument was chosen by a conditional testing `== "mars_surface"`, written
in two places, so the destination added one release later took the `else` branch
and waited on Earth/Mars alignment that a 1-sol Mars depot does not fly to.
Wrong on **99.97%** of a 38,892-row stride sample. Fixed in calc `1.19.2`, which
reads the figure off `DELIVERY_ARCHITECTURES` instead.

⚠️  **The lesson is the one this file already states about branches, arriving
from the other side.** "An unreachable branch is not a verified branch" is about
a branch nothing fires; this is a branch that fires for **the wrong member of a
family**, and it is invisible for exactly the same reason: no cell of the
affected destination had been run. The general shape is **a conditional that
names one member of a set instead of asking the set a question**, and the
defence is the one taken here: put the answer in the table where a destination
already declares what it is, and assert the field is total.

#### Reproduction, and the one thing that did reproduce exactly

🚨  **THE 2026-09 CAMPAIGN CANNOT REPRODUCE THE 2026-08 CELLS AND WAS NEVER
GOING TO**, because all four of the things in the table above moved. What it
can be held to is narrower and was checked:

| what | result |
|---|---|
| evaluable rows, every destination measured in both campaigns | **identical**, all five |
| `earth_surface` evaluable, raw / benef | **784,242 / 912,846**, the committed figures |
| `leo`'s winners, all four cells | **identical**, 2018 DT at N = 1 becoming 2021 CX5 searched |
| a capped smoke cell against the committed `capacity_cap` sample | **25.7233x, 2017 KJ5, Falcon Heavy on iodine at 97,875 kg**, exact |

✅  **`leo` reproducing its structural signature is the strongest of these.**
This file records `leo` as the one destination where the best single mission and
the best programme are DIFFERENT BODIES. That held under a different market
model with insurance off, which is a stronger test than the measurement it
reproduces.

✅  **And the evaluable sets being identical across a market-model change is
the invariant it looks like.** Which rows are evaluable falls out of the mass
cascade, and neither N nor any price enters it. Had those counts moved, the
ceiling would have been reaching the SIZING path, which is the one thing the
`caps=None` guard exists to prevent.

⚠️  **`650,516` IS NOT A DISAGREEMENT WITH EITHER CAMPAIGN, AND THIS FILE USED
TO IMPLY IT WAS.** Both campaigns report **650,921** for cislunar raw,
identically. 650,516 belongs to a calc `1.15.0` run on a **1,554,353-row**
catalog snapshot rather than the 1,555,667-row one both campaigns used.
Different catalog, not different code. **A count quoted without its catalog is
not a measurement**, which is the same rule this file applies to wall clocks and
releases.

#### Invariants: clean on all twenty-eight cells

**70 checks, 0 failures**, from `campaign/analyse.py` over the archived cells:

- **never-worse**: **28 pairings, zero exceptions**, every max <= 1.000000,
  beneficiated <= raw and searched <= N = 1, at all seven destinations
- **mass ledger**: `max |error| 0.000000000 kg` on all 28 cells
- **programme structure**: **N = F x W on every row** of all fourteen searched
  cells, and **W > `trips` never**

🚨  **THE STRUCTURAL CHANGE IS THAT PROGRAMMES NOW DECLINE THE RIG'S LAST
TRIPS, BY TWO ORDERS OF MAGNITUDE.** `W < trips`, raw searched:

| destination | 2026-09 | 2026-08 |
|---|---|---|
| `mars_orbit` | **35.99%** | never measured |
| `mars_surface` | 32.73% | 3.71% |
| `cislunar` | 20.86% | **0.319%** |
| `lunar_surface` | 16.07% | 0.225% |
| `geo` | 12.97% | never measured |
| `leo` | 8.09% | 0.161% |
| `earth_surface` | 0.270% | 0.234% |

⚠️  **`geo`'s row was missing from this table until 2026-09-14**, which is the
seven-destinations-in-a-six-row-table failure this file warns about everywhere
else: the table beside it lists all seven, so the two disagreed about the size of
the campaign. Filled from `campaign/population/`, not re-run.

Under a hard ceiling the extra campaign cannot be **SOLD**, where under a demand
curve it could always be sold at a worse price. Fleet and programme sizes moved
with it: `cislunar` **beneficiated searched** went from a fleet median of 2 to 6
and an N median of 10 to 30. ⚠️  **Name the cell.** The RAW searched medians are
**3 and 12**, and this sentence sitting in a paragraph about raw searched rows
is what put "a median searched fleet of 2" into README's ceiling argument, where
it was both the wrong cell and the wrong campaign.

⚠️  **So this file's statement that "2,077 bodies decline to use up the rig" is
an `elasticity` claim**, and under `capacity_cap` it is ~146,000. It is the
same mechanism reported against a different market term, not a new one.

Bodies declining to concentrate, and the population medians, on the 2026-09
campaign:

| destination | declining | benef median | search median |
|---|---|---|---|
| `cislunar` | 108,985 (16.7%) | +39.4% | +48.3% |
| `leo` | 86,090 (11.1%) | +41.2% | +59.6% |
| `mars_orbit` | 60,908 (7.4%) | +33.0% | +41.4% |
| `geo` | 55,171 (7.8%) | +47.4% | +37.4% |
| `lunar_surface` | 22,972 (3.9%) | +66.1% | +51.3% |
| `earth_surface` | 8,500 (1.1%) | +77.7% | +67.2% |
| `mars_surface` | 4,219 (0.6%) | +73.6% | +47.0% |

⚠️  **The decline counts are close to the 2026-08 figures and the ordering is
unchanged**, which is the population result again: `lunar_surface` 22,972
against 22,781, `earth_surface` 8,500 against 8,340. The market model barely
touches which bodies refuse to concentrate.

### 🚨 `earth_surface`'s SEARCHED CELLS ARE NOT OPTIMA, UNDER EITHER MARKET MODEL

✅  **Re-confirmed on the 2026-09 campaign, and it is the same answer for a
DIFFERENT reason, which is the part worth having.** Under `elasticity` the
price never moved because terrestrial markets run 10¹²-10¹⁵ kg/yr; under
`capacity_cap` the ceilings are finite and still far too large for a programme
delivering ~10⁷ kg to reach. Measured: **100.000% of rows at
`max_fleet_ships`**, both searched cells, exactly as before, against
`cislunar`'s **9.99% raw and 17.77% beneficiated**.

🚨  **So `11,606.86x` and `7,074.20x` are the value at the ladder's TOP RUNG,
not optima.** Raise `max_fleet_ships` and they keep improving.

⚠️  **And the cislunar figure moved by a factor of 25**, from 0.37-0.40% under
`elasticity`, so this diagnostic now counts a larger and partly different
population: a row sits at the ceiling either because no finite market bounds it
**or** because its payload is too small to reach one. That is the warning under
[A wall does not blend](LESSONS.md#a-wall-does-not-blend-so-a-diagnostic-can-change-meaning-under-you)
arriving on schedule, at a destination it was not written about.

🚨  **RE-DERIVED 2026-09-14, AND `saturation_multiplier` IS IDENTICALLY 1.0 ON
ALL TWENTY-EIGHT CELLS.** Min, median and max, every destination, every setting.
The column is not stale here; it is **inert**. `capacity_cap` does not bend a
price as a market fills, so the multiplier that expressed `elasticity`'s
haircut has nothing left to express and the whole table this section used to
carry has no information in it.

⚠️  **THE REASON CHANGED IN calc `1.22.0` AND THE CONCLUSION DID NOT, WHICH IS
WORTH READING CAREFULLY.** This paragraph used to say the multiplier is 1.0
because the ceiling "refuses the sale". It no longer refuses it: the surplus
past a ceiling SELLS, at `surplus_price_fraction` of full price. The multiplier
is still identically 1.0 -- `verify.py` check 7 asserts it on every cell -- but
now it is because the discount is applied **in the sale and in the knapsack**
rather than through the elasticity multiplier, not because no sale happens. A
diagnostic that stays constant across a model change for a DIFFERENT reason is
the subtlest version of this section's own lesson.

✅  **THE LIVE DIAGNOSTIC IS `market_clearing_fraction`**, which says what
fraction of an assembled load actually cleared, with `unsold_payload_kg`
alongside it. Searched cells:

🚨  **AND THE COMPANION COLUMN MOVED IN calc `1.22.0`: IT IS
`surplus_payload_kg` NOW, AND `unsold_payload_kg` READS 0.0.** Mass past a
ceiling is sold at a discount rather than abandoned, so it lands in the new
column and the old one goes quiet. The two are exclusive by construction and
check 7 asserts it. **The `unsold rows` column in the table below is therefore
a v1.21.2 measurement**, and a harness that kept counting `unsold_payload_kg`
across the flip would report zero everywhere and read as "nothing is ever lost
to a ceiling", which is false -- ceilings still bind on 18 to 96% of rows at
the six in-space destinations. That is this section's own lesson happening to
this section: **when you swap a model term, check whether the diagnostics that
watched it still VARY.**

🚨  **AND THE `unsold rows` COLUMN WAS COUNTED WITH A BARE `> 0` UNTIL
2026-09-16, WHICH IS WRONG ON EVERY BENEFICIATED CELL.** calc forms that column
on the beneficiated path as `sum(payload_mix.values())` minus the knapsack's
`loaded_kg`, and `loaded_kg` is an accumulated `payload_kg - remaining`: two
associations of one quantity, so a hold the ceilings did not shrink leaves one
ULP rather than zero. Six of the seven beneficiated figures below were
therefore high, by 1% at `cislunar` and **12% at `mars_surface`** (6,977
against 6,136). Corrected off `campaign/population.py`, which takes the same
milligram floor `verify.py` check 7 already took. ⚠️  **The raw column is
untouched and always was right**: the raw path accumulates `unsold` directly
rather than subtracting two sums, so there is no residue to mistake.

⚠️  **The same bare test would have been a real defect on a v1.22.0 cell, not
a 1% one.** It reports **1,891** unsold rows against a true **0**, and
**1,769 of those 1,891 carry a genuine surplus**, so anything inferring "this
run hard-walled" from a positive `unsold_payload_kg` reads those rows exactly
backwards. `campaign/worked_calculation.py` did, in the one line that decides
which market tier a whole document is derived against. **A threshold on a
column the model builds by subtraction is a threshold on float residue.**

| cell | rows at fleet cap | clearing min | clearing median | rows bound | unsold rows |
|---|---|---|---|---|---|
| `cislunar` raw | 65,037 (9.99%) | 0.578190 | 1.000000 | 30.07% | 195,723 |
| `cislunar` benef | 117,314 (17.77%) | 0.679429 | 1.000000 | 30.27% | 64,759 |
| `lunar_surface` raw | 64,397 (10.99%) | 0.491063 | **0.833930** | **70.18%** | 411,271 |
| `lunar_surface` benef | 37,532 (6.19%) | 0.637028 | 1.000000 | 38.80% | 25,546 |
| `geo` raw | 7,673 (1.09%) | 0.465097 | 0.965855 | **73.47%** | 518,014 |
| `geo` benef | 28,961 (4.07%) | 0.730985 | 1.000000 | 27.07% | 66,605 |
| `mars_orbit` raw | 22,962 (2.80%) | 0.560660 | 0.996629 | 54.48% | 447,323 |
| `mars_orbit` benef | 133,854 (14.00%) | 0.814357 | 1.000000 | 34.76% | 69,432 |
| `leo` raw | 33,826 (4.35%) | 0.888516 | 1.000000 | 23.33% | 181,238 |
| `leo` benef | 275,537 (31.22%) | 0.834402 | 1.000000 | 20.05% | 33,642 |
| `mars_surface` raw | 25,687 (3.51%) | 0.590189 | **0.848755** | **96.25%** | 703,876 |
| `mars_surface` benef | 132,801 (14.88%) | 0.763270 | 1.000000 | 18.12% | 6,136 |
| **`earth_surface` raw** | **784,242 (100.00%)** | **1.000000** | **1.000000** | **0.00%** | **0** |
| **`earth_surface` benef** | **912,846 (100.00%)** | **1.000000** | **1.000000** | **0.00%** | **0** |

🚨  **A CEILING BINDS ON 18 TO 96% OF ROWS AT THE SIX IN-SPACE DESTINATIONS,
AND ON EXACTLY ZERO AT `earth_surface`.** That is the cleanest statement the
project has of what `capacity_cap` does, and it is the same conclusion the
`elasticity` table reached by a different route: terrestrial markets run
10^12 to 10^15 kg/yr against a programme delivering ~10^7 kg, so nothing
bounds them at any fleet size the ladder can reach. Under a demand curve the
`earth_surface` multiplier departed from 1.0 by a median of 2.3e-11; under a
hard wall it does not depart at all, and **zero kilograms go unsold on
1,697,088 rows.**

⚠️  **THE `mars_surface` RAW CELL IS THE OPPOSITE POLE AND IT IS WORTH
KNOWING.** 96.25% of its rows are bound and 703,876 of them leave payload
unsold: a Mars base importing 20 t/yr is the shallowest market in the model
against the largest deliveries, so almost nothing clears whole. `lunar_surface`
raw (70.18%) and `geo` raw (73.47%) are the other two where the median row is
bound rather than clearing.

✅  **BENEFICIATION RELIEVES THE CEILING EVERYWHERE EXCEPT `cislunar`.** Bound
rows fall from 70.18% to 38.80% at `lunar_surface`, 96.25% to 18.12% at
`mars_surface`, 73.47% to 27.07% at `geo`, and unsold rows fall by one to two
orders of magnitude. Concentrating is exactly the way to sell the same value in
fewer kilograms, so it is the lever that gets a load under a wall. `cislunar` is
the exception at 30.07% to 30.27%, which is consistent with its standing
position as the worst place in the model to concentrate.

🚨  **AND THIS IS WHY THE DIAGNOSTIC HAD TO BE SWAPPED RATHER THAN
RE-MEASURED.** This file already warns, under
[A wall does not blend](LESSONS.md#a-wall-does-not-blend-so-a-diagnostic-can-change-meaning-under-you),
that "a diagnostic inherits the shape of the term it was written against". That
note was about a row COUNT changing meaning. This is the harder version: the
column went **constant**, so a harness that kept reporting it would have printed
1.000000 forever and read as a clean result rather than a dead one. **When you
change a model term, check whether the diagnostics that watched it still VARY**,
not only whether their levels moved.

⚠️  **Rows at `max_fleet_ships` now range over two orders of magnitude**, from
`geo` raw at 1.09% to `earth_surface` at 100%, and `leo` beneficiated at 31.22%
is the highest of the in-space cells. The 2026-08 `elasticity` campaign put
`cislunar` at 0.37-0.40%; it is 9.99-17.77% now, the factor of 25 this file
already records, and the reason is the one given there: under a wall a row sits
at the ceiling either because no finite market bounds it **or** because its
payload is too small to reach one.

It also re-scopes mineral_value `1.7.1`'s "measured and declined" note on
`nickel-iron` having no terrestrial market ceiling. That item was costed at
**7.7e-8 relative on a SINGLE MISSION's multiplier**: correct, and the wrong
scope. With the search on, a missing ceiling changes the **shape** of the
objective in N rather than its level, and a shape change has no size. ⚠️  It is
now a `capacity_cap` question rather than an `elasticity` one, and the
`earth_surface` column above is the measurement of it: a commodity with no
ceiling is a commodity that never refuses a sale, which is exactly the 0.00%
bound and 0 unsold that destination reports.

### 🚨 RETIRED TWICE: a `replicated` device wins TWO cells now, at `mars_surface`

This file's standing claim is "**A `replicated` device never wins anywhere**; 
eight cells, zero wins", qualified by its own warning that "on half the cells
it holds by a few percent, not by a factor, and a modest change to thruster
mass or to the population could flip one."

✅  **THE 2026-09 CAMPAIGN WIDENED IT RATHER THAN FLIPPING IT BACK.**
**2014 YN on FEEP now wins BOTH raw `mars_surface` cells**, at N = 1 as well as
searched, where at N = 1 in 2026-08 the best FEEP mission sat at rank 5 and
1.06x off. So the claim retired below was retired for one cell and is now wrong
for two, and it took `capacity_cap` plus the insurance removal rather than a
change to the gate.

⚠️  **It does not survive beneficiation at either setting.** Both beneficiated
`mars_surface` cells go to conventional Hall thrusters on different bodies
entirely, krypton on 9992 and iodine on 2003 RS1. Concentrating changes the mass
budget enough that 6.7 tonnes of thruster stops paying, which is the gate
behaving as a mass penalty exactly as designed. **Zero FEEP winners at the other
six destinations**, on any setting.

✅  **RE-DERIVED 2026-09-14 ON ALL TWENTY-EIGHT CELLS** by
`campaign/population.py`, off the `thrust_scaling` column rather than by
matching propellant names, which is the authoritative gate and covers a
technology nobody thought to list. Best `replicated` mission per cell, rank and
margin against the cell's winner:

| destination | raw N = 1 | raw searched | benef N = 1 | benef searched |
|---|---|---|---|---|
| `cislunar` | 54 (1.43x) | 365 (1.95x) | 147 (1.52x) | 2,202 (1.92x) |
| `lunar_surface` | **none** | **none** | **none** | **none** |
| `geo` | 91 (1.70x) | 15,904 (4.75x) | 1,687 (1.83x) | 38,047 (2.77x) |
| `mars_orbit` | 28 (1.41x) | **15 (1.36x)** | 51,532 (2.29x) | 3,889 (1.60x) |
| `leo` | **8 (1.15x)** | 47 (1.28x) | 43 (1.26x) | 5,744 (2.09x) |
| **`mars_surface`** | **1, WINS** | **1, WINS** | **2 (1.00x)** | **2 (1.01x)** |
| `earth_surface` | 6 (1.07x) | 5 (1.08x) | 10 (1.11x) | 10 (1.16x) |

✅  **`lunar_surface` STILL HAS ZERO SURVIVORS IN ALL FOUR CELLS**, across a
market-model change, an insurance removal and a new price epoch. That is the
single most durable statement in this section and it reproduces exactly.

🚨  **`mars_surface` BENEFICIATED IS NOW A ROUNDING AWAY FROM FLIPPING TOO.**
Both beneficiated cells put the best FEEP mission at **rank 2, margin 1.00x and
1.01x**, where the 2026-08 campaign had them at rank 73 (1.11x) and rank 14
(1.06x). So the claim retired here is not merely retired at Mars, it is close to
being retired at all four Mars surface cells at once, and the thing standing
between is under one percent. This file's own lesson applies to its successor:
*a margin of a few percent is not a law.*

⚠️  **`mars_orbit` IS THE SECOND DESTINATION WHERE THE SEARCH HELPS A FEEP
MISSION RATHER THAN HURTING IT**, going rank 28 to rank 15 between N = 1 and
searched on raw ore. Everywhere else the programme search pushes FEEP *down* the
ranking, by a factor of 7 at `cislunar` and 175 at `geo`, because a ladder that
buys more, smaller missions cannot amortise 4 to 17 tonnes of thruster.

⚠️  **THE DIRECTION SURVIVES A RELEASE AND THE FACTOR DOES NOT.** At the calc
`1.22.0` defaults the cislunar figure is rank 11 to rank 18, a factor of
**1.6** rather than 7, and the worst margin across the four cells narrows from
1.92x to 1.53x while still never winning there. **A factor quoted without its
release reads as a property of the model**, which is the rule this file applies
to wall clocks and applies here too. See
[the population at these defaults](versions.md#the-population-at-these-defaults-re-derived-2026-09-16).

✅  **EVERY SURVIVOR IN EVERY CELL IS STILL FEEP.** Across all 28 cells and
every `replicated` row in them, the only technology that appears is **FEEP
(indium field emission)**: not one PPT and not one electrospray row survives
anywhere, at any destination, ore state or programme size. Only the lightest of
the three (2,500 kg/N against 5,000 and 10,000) ever closes a mass budget, and
that is now checked on seven destinations rather than five.

⚠️  **The survivor COUNT moved a long way and still proves nothing**, which is
the point of the next paragraph. Counts now run from **zero** at
`lunar_surface` to **6,220** at `earth_surface` raw searched, with `cislunar` at
76-515 and `leo` at 3,696-5,346. `geo` and `mars_orbit`, measured for the first
time, land at 723-976 and 134-270.

**The 2026-08 measurement that first retired the claim** is kept below because
it is the one that names the mechanism, and its architecture detail was not
re-extracted:

```
rank 1   2014 YN     (M)  41.8068x   FEEP (indium field emission)   H3 (24L)       N = 5
rank 2   2015 BM510  (M)  47.4127x   methalox                       Falcon Heavy   N = 5
```

It won by **13.4%**, carrying **6,667 kg of thruster for 96.7 kW**.

✅  **The gate is not broken and must not be "fixed".** `thruster_kg_per_n` is
a mass penalty rather than a threshold, that was the whole design argument,
and this mission pays 6.7 tonnes of thruster and wins anyway, which is the
mechanism working, not leaking. What is retired is the **claim**. The lesson is
the one v1.14.0 already wrote down for the RTG branch: *a margin of a few
percent is not a law*, and here one new search axis was enough to close it.

🚨  **SURVIVAL WAS NEVER THE TEST, AND THE COUNT IS THE REASON.** The
survivor count spans from **zero to 6,220 across destinations on one model, one
catalog and one release**. A claim built on a count is a statement about the
**population**, not about the gate, which is how "zero survive anywhere"
survived as a law for a release; it was measured on 15,566 rows.
**Test whether one WINS.**

Two facts about the survivors that do not change with the population:

- **Every survivor in every cell is FEEP.** Not one PPT and not one
  electrospray row survives anywhere, at any destination or programme size,
  where the pre-gate model had PPT winning **31.8%** of cislunar rows and
  electrospray **24.3%**. Only the lightest of the three `replicated`
  technologies (2,500 kg/N against 5,000 and 10,000) ever closes a mass budget.
  ✅  Re-checked on all 28 cells 2026-09-14, and it holds; the row count that
  used to be quoted here was a 2026-08 total over twenty cells and is deliberately
  gone, because **the claim is about which technology, never about how many
  rows**, which is the mistake the paragraph above it exists to name.
- **They close by being enormous, not by being efficient.** Survivors carry
  **4.4 to 16.7 tonnes** of thruster (median 13.2 t raw) for ~5 N, and close
  only because their payloads are 70-128 t and can absorb it.

### Runtime, and the three quantities a sample cannot predict

🚨  **THE 2026-09 CAMPAIGN RE-MEASURED EVERY WALL CLOCK AND THE DIRECTION
REVERSED.** A default cislunar run is **~2.7 h**, not 1.6 h: v1.21.0's capacity
ceilings are priced inside the payload knapsack and cost **1.29x to 2.31x**,
landing hardest where a programme LADDER exists, which is the opposite shape to
the v1.17.x line that had made everything faster. The twenty-eight-cell wall
clock is in [README.md](README.md#what-a-first-run-costs) and the per-cell table is in
[the 28-cell campaign](versions.md#the-28-cell-campaign-2026-09).

⚠️  **So the sentence below is now wrong in BOTH directions depending on the
release you are reading**, which is exactly why it is left standing rather than
quietly edited: everything older than `1.17.7` is high by 1.78-4.32x, and
everything older than `1.21.0` is LOW by 1.29-2.31x. A wall clock in this
project is only ever true of the release it names.

**Wall clocks and cost ratios live in
[versions.md](versions.md#what-the-v117x-line-was-worth)**, which measured the
whole `1.17.x` line on the full catalog at once; the twenty-cell wall clock is
in [README.md](README.md#what-a-first-run-costs). Neither is repeated here. The three
things that are *guidance* rather than record:

🚨  **A default cislunar run is now ~1.6 h, not 6.8 h**, and **every timing or
cost ratio in this project older than calc `1.17.7` is high by 1.78-4.32×.**
Five committed ratios moved as a consequence, including the two most quoted:
beneficiation costs **4.67×** rather than 7.1×, and the programme search
**1.71×** rather than 2.98×. ⚠️  Those are `cislunar` figures; `leo`,
`mars_surface` and `earth_surface` cost 2.1-2.7× more per cell.

⚠️  **The forbidden arithmetic was finally scored, and the prohibition held on
direction while being generous on magnitude.** Compounding the five releases'
stride-sample ratios lands within 3% on three cells and **20% low on the
default cell**, i.e. the only cell anybody runs and the one you were trying to
budget. Compounding understates; it is not permission to compound.

✅  **Memory is the third quantity under THE SAMPLING RULE**, after wall clocks
and ratios. Peak RSS tracks **output size**, not ladder traffic: 8.2 GB at
`lunar_surface` beneficiated up to **10.4 GB** at `leo` beneficiated N = 1, the
cell with the most evaluable rows, against 30.4 GB of system use. The rise
within a cell is the parent accumulating result rows. ⚠️  Two apparent peaks of
11.54 and 10.74 GB are **measurement contamination**, the two cells that
overlapped an analysis process; attributing your own harness to the thing you
are measuring is how a clean result becomes a false alarm.

### The rig's two bounds, and the cadence, at every destination (2026-09)

✅  **RE-DERIVED 2026-09-14 ON ALL TWENTY-EIGHT CELLS**, by
`campaign/population.py`, which reads the archived cells rather than re-running
anything. Every figure below is `capacity_cap` with insurance OFF, and is
directly comparable with the rest of the 28-cell campaign. ⚠️  **And with calc
`1.21.2`, not with a default run today**: `1.22.0` sells the surplus past a
ceiling at half price and turns reliability, the learning curve and the cost of
capital off. See the banner on the 28-cell section. The superseded
`elasticity` tables are in
[the 28-cell campaign](versions.md#the-28-cell-campaign-2026-09).

✅  **ONE DESTINATION HAS BEEN RE-DERIVED AT THE `1.22.0` DEFAULTS**, cislunar,
from its four archived cells:
[the population at these defaults](versions.md#the-population-at-these-defaults-re-derived-2026-09-16).
Three rows of the tables below move enough to matter there -- the calendar bound
takes the MAJORITY of beneficiated rigs, the dig-bound share rises to 73.84%,
and `W < trips` falls to single figures -- and the other six destinations have
not been re-run. ⚠️  **It is not a scale factor for them.**

⚠️  **The denominator is not a choice here, and this file's own warning about
two right answers does not reach these tables.** An archived cell holds
evaluable rows ONLY, because `run_cell.py` archives what
`build_profitability_catalog` returns and that is already filtered: cislunar raw
searched is 650,921 rows and 650,921 evaluable. Every percentage below is over
the population every headline is quoted over.

**Which bound retires the rig** (cycle = `max_trips`, calendar = `life / stay`):

| destination | raw N=1 | raw ON | benef N=1 | benef ON |
|---|---|---|---|---|
| `cislunar` | 95.97 / 4.03 | 97.51 / 2.49 | 57.51 / 42.49 | 75.98 / 24.02 |
| `lunar_surface` | 95.92 / 4.08 | 96.36 / 3.64 | 70.62 / 29.38 | 90.97 / 9.03 |
| `geo` | 98.80 / 1.20 | 98.92 / 1.08 | 63.04 / 36.96 | 84.15 / 15.85 |
| **`mars_orbit`** | **60.63 / 39.37** | **62.76 / 37.24** | **21.87 / 78.13** | **25.84 / 74.16** |
| `leo` | 98.64 / 1.36 | 98.90 / 1.10 | 47.58 / 52.42 | 77.28 / 22.72 |
| **`mars_surface`** | **80.37 / 19.63** | **85.37 / 14.63** | **18.34 / 81.66** | **20.15 / 79.85** |
| `earth_surface` | 98.64 / 1.36 | 98.76 / 1.24 | 29.43 / 70.57 | 48.01 / 51.99 |

**What sets the pace** (window = synodic period, dig = mining rate), and the
median cadence:

| destination | raw N=1 | benef N=1 | cadence raw | cadence benef |
|---|---|---|---|---|
| `cislunar` | 91.98 / 8.02 | 34.34 / 65.66 | 1.384 yr | 2.100 yr |
| `lunar_surface` | 96.08 / 3.92 | 37.66 / 62.34 | 1.384 yr | 1.792 yr |
| `geo` | 98.07 / 1.93 | 16.98 / 83.02 | 1.375 yr | 2.277 yr |
| **`mars_orbit`** | **99.93 / 0.07** | 34.70 / 65.30 | **3.742 yr** | **4.497 yr** |
| `leo` | 86.80 / 13.20 | 23.46 / 76.54 | 1.369 yr | 2.860 yr |
| **`mars_surface`** | **99.93 / 0.07** | **46.24 / 53.76** | **3.798 yr** | **4.228 yr** |
| `earth_surface` | 86.45 / 13.55 | 16.96 / 83.04 | 1.368 yr | 3.326 yr |

🚨  **THE MARS EXCEPTION IS GONE, AND IT IS THE MOST REUSABLE THING IN THIS
RE-DERIVATION.** This file said, of the beneficiated inversion: *"`mars_surface`
is the exception that proves the mechanism: its window is so long (99.95%
binding on raw, still 63.18% beneficiated) that even concentrating cannot make
the dig the slower half."* Beneficiated `mars_surface` is now **46.24 / 53.76**,
so the dig IS the slower half, and **the inversion is universal: all seven
destinations are window-bound raw (86.45 to 99.93%) and dig-bound beneficiated
(53.76 to 83.04%)**. A claim whose whole rhetorical shape was "the one
exception" turned out to be a claim about a market term, and closing it took no
change to the launch-window model at all.

🚨  **`mars_orbit` IS THE SECOND CALENDAR-BOUND DESTINATION, AND IT INVERTS
WHERE NOTHING ELSE DOES: ON RAW ORE AT N = 1.** Its calendar bound retires
**39.37%** of rigs on the raw single-mission cell, against 1.20 to 4.08%
everywhere except `mars_surface`, which manages 19.63%. So a depot in Mars orbit
is *twice* as calendar-bound on raw ore as the surface below it, and both Mars
destinations run 74 to 82% calendar beneficiated. The cause is in the cadence
column and it is the same one: a Mars campaign repeats every **3.7 to 4.5
years** against ~1.37 for everywhere else, because the Earth/Mars synodic period
is 2.14 yr and the transfer is a separate heliocentric leg.

⚠️  **So "the cycle bound is what retires almost every rig" is now wrong three
ways, not two.** It fails on beneficiated `cislunar` (42.49% calendar), it fails
at `mars_surface` (81.66%), and it fails at `mars_orbit` (78.13%), which did not
exist as a destination when the claim was written. It survives only as a
statement about **raw** ore at the five non-Mars destinations.

**Programme structure**, searched cells only. `W < trips` is meaningless without
the search on, because at N = 1, W = 1 and `trips` is 2-5, so those cells report
~100% trivially:

| destination | W < trips raw | W < trips benef | fleet med raw/benef | N med raw/benef | span raw/benef |
|---|---|---|---|---|---|
| `cislunar` | 20.86% | 22.14% | 3 / 6 | 12 / 30 | 11.4 / 13.8 yr |
| `lunar_surface` | 16.07% | 18.23% | **26** / 6 | **130** / 25 | 12.3 / 13.2 yr |
| `geo` | 12.97% | 18.15% | 1 / 3 | 5 / 12 | 11.1 / 14.1 yr |
| `mars_orbit` | **35.99%** | 18.44% | 2 / 6 | 10 / 20 | **19.4** / 17.5 yr |
| `leo` | 8.09% | 9.22% | 12 / **34** | 60 / **130** | 10.7 / 14.2 yr |
| `mars_surface` | 32.73% | **23.59%** | 12 / 3 | 60 / 12 | **20.1** / 17.6 yr |
| `earth_surface` | 0.27% | 0.33% | **64 / 64** | **320 / 320** | 10.7 / 16.5 yr |

⚠️  **`W > trips` is zero on every row of all fourteen searched cells**, which
is an invariant rather than a measurement, and it holds.

⚠️  **A FLEET MEDIAN IS NOT A PROPERTY OF A DESTINATION, AND THE TWO
BENEFICIATION COLUMNS PROVE IT BY DISAGREEING ABOUT THE DIRECTION.**
Concentrating *raises* the chosen fleet at `leo` (12 to 34), `geo` (1 to 3) and
`cislunar` (3 to 6), and *lowers* it at `lunar_surface` (26 to 6) and
`mars_surface` (12 to 3). Quoting one of these as "the model's fleet size" is
the same error as quoting a propellant share without its configuration, and
`earth_surface` is the reminder of what a pinned column looks like: 64 and 320
are the ladder's top rung, not a choice.

⚠️  **This is where README's "a median searched fleet of 2" came from, and it
was a 2026-08 figure standing in a 2026-09 argument.** The raw cislunar searched
median is **3**; the 6 quoted in the campaign's own invariants block is the
BENEFICIATED cell. Both are right about different cells, which is exactly why
the cell has to be named. Corrected in README on 2026-09-14.

**Programme span** follows the cadence, and the searched cells run long
everywhere: median 10.7 yr (`earth_surface`, `leo` raw) to **20.1 yr**
(`mars_surface` raw), and 13.2-17.6 yr beneficiated. Both Mars destinations are
**two-decade** commitments on raw ore, and `mars_orbit` at 19.4 yr is within a
year of the surface.

### Propellant and vehicle shares, all twenty-eight cells (2026-09)

✅  **RE-DERIVED 2026-09-14 BY `campaign/population.py`**, off the archived
cells, so these are `capacity_cap` with insurance OFF and include the two
destinations that had never had a share table at all. ⚠️  **calc `1.21.2`, not
a default run today**; see the banner on the 28-cell section for the four flags
`1.22.0` moved. The superseded 2026-08
`elasticity` shares are in
[the 28-cell campaign](versions.md#the-28-cell-campaign-2026-09).

**Propellant, % of evaluable rows.** Columns are raw N=1 / raw ON / benef N=1 /
benef ON; anything under 0.20% in all four is dropped:

| | raw N=1 | raw ON | benef N=1 | benef ON |
|---|---|---|---|---|
| **`cislunar`** | | | | |
| xenon | 43.93 | 40.18 | 60.61 | **38.99** |
| iodine | 23.97 | 26.21 | 15.90 | **36.24** |
| water ion | 15.53 | 17.78 | 12.55 | 13.94 |
| hydrolox | 8.17 | 5.94 | 10.31 | 9.65 |
| krypton | 8.01 | 9.30 | 0.42 | 0.50 |
| **`lunar_surface`** | | | | |
| xenon | 42.89 | 37.64 | 52.30 | **34.05** |
| krypton | 22.59 | 26.31 | 3.28 | 10.31 |
| water ion | 20.57 | 20.86 | 19.48 | 19.80 |
| iodine | 9.73 | 11.16 | 22.57 | **33.23** |
| hydrolox | 3.87 | 3.59 | 2.08 | 2.23 |
| **`geo`** | | | | |
| xenon | 72.88 | 68.07 | 67.57 | **40.46** |
| iodine | 14.90 | 19.50 | 21.34 | **47.79** |
| water ion | 6.67 | 6.50 | 4.45 | 4.32 |
| hydrolox | 3.18 | 3.38 | 5.13 | 5.65 |
| krypton | 1.70 | 1.84 | 0.23 | 0.27 |
| **`mars_orbit`** | | | | |
| xenon | 83.73 | 76.20 | 77.02 | 46.71 |
| iodine | 12.63 | 19.73 | 8.09 | 37.81 |
| **methalox** | 1.76 | 1.78 | **14.55** | **14.48** |
| hydrolox | 1.07 | 1.09 | 0.17 | 0.26 |
| MMH/NTO | 0.32 | 0.32 | - | - |
| **`leo`** | | | | |
| xenon | 76.28 | 69.26 | 75.21 | **40.65** |
| iodine | 13.32 | 16.35 | 11.41 | **44.41** |
| krypton | 4.36 | 5.20 | 0.10 | 0.26 |
| **methalox** | 1.76 | 1.90 | **11.07** | **11.38** |
| hydrolox | 1.95 | 2.13 | 1.18 | 1.55 |
| argon | 0.94 | 3.63 | 0.01 | 0.13 |
| FEEP | 0.62 | 0.69 | 0.42 | 0.44 |
| **`mars_surface`** | | | | |
| xenon | 61.03 | 47.99 | 72.78 | 51.21 |
| iodine | 16.78 | 29.49 | 5.10 | 22.02 |
| krypton | 15.43 | 14.62 | 1.79 | 1.46 |
| **methalox** | 1.60 | 1.61 | **15.22** | **15.15** |
| argon | 1.70 | 2.81 | 2.77 | 5.98 |
| hydrolox | 2.05 | 2.06 | 0.68 | 0.78 |
| water ion | 0.83 | 0.84 | 1.52 | 3.26 |
| **`earth_surface`** | | | | |
| xenon | 74.77 | 71.13 | 63.71 | **34.43** |
| iodine | 13.34 | 16.30 | 20.35 | **48.33** |
| krypton | 5.48 | 5.69 | 0.95 | 1.36 |
| **methalox** | 1.73 | 1.77 | **12.26** | **12.46** |
| hydrolox | 1.92 | 2.02 | 0.20 | 0.37 |
| argon | 1.39 | 1.60 | 0.16 | 0.34 |
| FEEP | 0.71 | 0.79 | 0.50 | 0.44 |

🚨  **IODINE NOW WINS THREE BENEFICIATED SEARCHED CELLS OUTRIGHT, AND THE TWO IT
LOSES IT LOSES BY UNDER THREE POINTS.** It takes `earth_surface` (48.33 against
xenon's 34.43), `geo` (47.79 against 40.46) and `leo` (44.41 against 40.65), and
at `cislunar` (36.24 against 38.99) and `lunar_surface` (33.23 against 34.05) it
is within 2.75 and 0.82 points of the lead. In 2026-08 it took two cells. The
mechanism is the one the programme-scale curve predicted long before there was a
population to check it on: iodine takes over at scale.

⚠️  **Every propellant-share claim in this file remains a statement about a
configuration rather than about the model**, and this table is the proof: xenon
runs 43.93% of `cislunar` raw single missions and 38.99% of its beneficiated
programmes, and iodine goes 23.97% to 36.24% on the same rock population.

🚨  **THE CISLUNAR WINNER FLIES A PROPELLANT 0.12% OF ITS OWN POPULATION USES.**
The best beneficiated cislunar programme is 2021 CX5 on **argon**, at 6.6622x,
and argon is 0.12% of that cell's rows. This is
[a diagnostic describes the WINNER](LESSONS.md#a-diagnostic-describes-the-winner-not-the-search-that-produced-it)
arriving in the share tables: a headline architecture can sit in the tail of
every distribution the same run reports, so **a share table is not a sanity
check on a winner and must never be read as one.**

⚠️  **AT calc `1.22.0` THE SAME BODY WINS THE SAME CELL ON IODINE, WHICH
20.70% OF THAT POPULATION FLIES**, so the instance above is a `1.21.2` fact
rather than a standing one. **The lesson is not weakened by that, it is the
argument for it**: one body, one cell, two releases, and the winner's
propellant sat in the tail of the distribution in the first and near the mode
in the second. A share table did not check the winner in either case, and a
reader who had used it as a sanity check would have been reassured by the
wrong one.

⚠️  **Chemical propulsion holds 11-15% of FOUR destinations now, not three.**
`methalox` goes 1.6-1.8% raw to **11.07-15.22%** beneficiated at `mars_orbit`,
`mars_surface`, `leo` and `earth_surface`. `mars_orbit` is the new one, and it
arrives at the level the other three already sat at. The mechanism is unchanged:
beneficiation drives mass ratio up, which is where v1.11.0's tank term bites,
and methalox stores at 0.83 kg/L against xenon's COPV, so it is the propellant
that *gains* when the tank starts to matter. Krypton moves the opposite way for
the same reason (12.5% tankage): 22.59% to 3.28% at `lunar_surface`, 15.43% to
1.79% at `mars_surface`, 4.36% to 0.10% at `leo`.

🚨  **"ISRU TRACKS HYDROLOX TO WITHIN 0.03 pp AT EVERY DESTINATION" IS RETIRED,
AND IT WAS A FIVE-DESTINATION CLAIM MEASURED ON FIVE DESTINATIONS.** It still
holds at `cislunar` (0.0014 to 0.0068 pp), `lunar_surface` (0.0000 to 0.0015),
`geo` (0.0009 to 0.0250) and `mars_surface` (0.0003 to 0.0133). It fails at
three:

| destination | worst gap | which way |
|---|---|---|
| `earth_surface` benef ON | **+0.3668 pp** | hydrolox exceeds ISRU |
| `leo` benef ON | **+0.2885 pp** | hydrolox exceeds ISRU |
| `mars_orbit` raw N=1 | **-0.0630 pp** | ISRU exceeds hydrolox |

✅  **The residual still runs both ways, exactly as this file already said, but
the sharpest case is new and is a mechanism rather than a rounding.** At
`earth_surface` **beneficiated**, ISRU is 0.0005% and 0.0044% of rows while
hydrolox is 0.2012% and 0.3711%: ISRU essentially *vanishes* while hydrolox
does not, so nearly every hydrolox mission delivering concentrate to Earth
**buys its propellant on Earth rather than making it**. The near-equality was
never a law; it was hydrolox being the ISRU route the search usually takes, and
at one destination and one setting it stops taking it.

**Launch vehicle, % of evaluable rows.** Same column order; under 0.30% in all
four is dropped:

| | raw N=1 | raw ON | benef N=1 | benef ON |
|---|---|---|---|---|
| **`cislunar`** | | | | |
| Falcon Heavy | 65.47 | 58.09 | 66.39 | 40.02 |
| SLS Block 1B | 32.62 | 25.67 | 30.92 | 24.75 |
| **New Glenn** | 1.62 | 15.77 | 2.41 | **32.53** |
| **`lunar_surface`** | | | | |
| Falcon Heavy | 67.57 | 71.65 | 51.97 | 52.71 |
| SLS Block 1B | 31.45 | 26.02 | 38.07 | 24.10 |
| **New Glenn** | 0.57 | 1.93 | 7.70 | **17.01** |
| Vulcan VC6 | 0.19 | 0.19 | 0.86 | 2.80 |
| Long March 5 | 0.02 | 0.04 | 0.39 | 1.58 |
| **`geo`** | | | | |
| Falcon Heavy | 78.80 | **44.40** | 71.44 | 67.44 |
| SLS Block 1B | 18.02 | 16.22 | 22.68 | 19.47 |
| **New Glenn** | 2.96 | **39.06** | 4.97 | 10.66 |
| **`mars_orbit`** | | | | |
| Falcon Heavy | 77.94 | 77.25 | 59.76 | 53.37 |
| SLS Block 1B | 16.03 | 9.05 | 28.48 | 24.20 |
| **New Glenn** | 4.92 | 11.68 | 11.52 | **21.62** |
| Vulcan VC6 | 0.72 | 1.48 | 0.11 | 0.49 |
| **`leo`** | | | | |
| Falcon Heavy | 67.39 | 75.01 | 62.56 | 60.73 |
| SLS Block 1B | 23.54 | 14.67 | 28.74 | 20.04 |
| New Glenn | 8.75 | 9.97 | 8.18 | 15.28 |
| Vulcan VC6 | 0.24 | 0.19 | 0.41 | 2.85 |
| **`mars_surface`** | | | | |
| Falcon Heavy | 77.52 | 80.50 | 57.98 | 46.08 |
| SLS Block 1B | 14.63 | 9.96 | 23.75 | 23.27 |
| **New Glenn** | 5.12 | 5.72 | 16.96 | **27.57** |
| Vulcan VC6 | 1.77 | 2.76 | 0.44 | 1.57 |
| Ariane 6 | 0.41 | 0.51 | 0.21 | 0.36 |
| **`earth_surface`** | | | | |
| Falcon Heavy | 66.21 | 71.56 | 37.73 | 46.60 |
| SLS Block 1B | 23.62 | 18.14 | 20.71 | 18.98 |
| **New Glenn** | 9.85 | 10.07 | **29.92** | 25.80 |
| Ariane 6 | 0.01 | 0.03 | 2.72 | 1.59 |
| Vulcan VC6 | 0.25 | 0.10 | 2.66 | 1.93 |
| Falcon 9 | 0.00 | 0.04 | 2.03 | 1.37 |
| Long March 5 | 0.02 | 0.02 | 1.71 | 0.92 |
| H3 (24L) | 0.02 | 0.03 | 1.67 | 1.90 |

✅  **New Glenn's rise is the saturation mechanism, and it is now visible at all
seven destinations at once.** It is a *smaller* vehicle than Falcon Heavy (45 t
against 57 t), and it goes 1.62 to 32.53% at `cislunar`, 0.57 to 17.01% at
`lunar_surface`, 5.12 to 27.57% at `mars_surface`, 4.92 to 21.62% at
`mars_orbit`. A ceiling punishes volume, so at programme scale the model prefers
**more, smaller missions**, which is the same thing the winner's payload does.

🚨  **`geo` MOVES ON THE SEARCH AXIS INSTEAD, AND IT IS THE ONLY DESTINATION
THAT DOES.** New Glenn goes 2.96% to **39.06%** between raw N=1 and raw
SEARCHED, with Falcon Heavy falling 78.80% to 44.40%, while the beneficiation
axis barely moves it (4.97 to 10.66%). Everywhere else the flip is driven by
concentrating. `geo` is the model's smallest in-space market at 40 t/yr, so its
ceiling binds on programme size alone and does not need a denser payload to do
it. **Which axis a share moves on is itself a measurement**, and reading these
tables only down the beneficiation column would have missed this one entirely.

⚠️  **`earth_surface` beneficiated carries the most diverse fleet in the
campaign**, with eight vehicles above 0.3% including Ariane 6, Falcon 9, Long
March 5 and H3. Everywhere else three vehicles take 95%+. A market that never
saturates does not push the search toward any particular size, so the choice is
made on price alone and far more of the grid is competitive.

⚠️  `mars_surface` remains the outlier the 2026-08 matrix describes, with the
least SLS (14.63% against 16-32% elsewhere) and the most Vulcan, because a Mars
delivery pays no Earth capture, so its stacks are lighter and a mid-class
vehicle closes missions that need SLS anywhere else.

### Winners, and what 28 cells did to the claim

✅  **RE-DERIVED IN 2026-09, and the sweep is gone.** **2021 CX5 takes 8 of the
28 cells and 2018 DT 6**, but neither sweeps a destination the way 2021 CX5
swept two of them in 2026-08. Only `earth_surface` still has one winner across
all four cells (**2016 PN38**); `mars_surface` and `mars_orbit` change winner on
three of four axes.

| destination | raw N=1 | raw searched | benef N=1 | benef searched |
|---|---|---|---|---|
| `cislunar` | 2018 DT | 2014 WE121 | 2014 WE121 | 2021 CX5 |
| `mars_orbit` | 2018 DT | 2018 DT | 2015 BM510 | 2006 YF |
| `geo` | 2016 GS2 | 2021 CX5 | 2021 CX5 | 2021 CX5 |
| `lunar_surface` | 2018 DT | 2014 WE121 | 2018 DT | 2021 CX5 |
| `mars_surface` | 2014 YN | 2014 YN | 9992 | 2003 RS1 |
| `leo` | 2018 DT | 2021 CX5 | 2021 CX5 | 2021 CX5 |
| `earth_surface` | 2016 PN38 | 2016 PN38 | 2016 PN38 | 2016 PN38 |

⚠️  **"2021 CX5 takes 10 of the 20 cells" is retired as a claim about the
model**; it was a claim about `elasticity` with insurance charged. The body is
still the commonest winner, and it now wins only where the levers are doing the
most work.

✅  **`leo` reproduced its structural signature exactly**, the one destination
where the best single mission and the best programme are different bodies:
2018 DT at N = 1 becoming 2021 CX5 searched, in both campaigns.

⚠️  Everything below is the 2026-08 statement of this section, kept for the
per-destination detail that has not been re-derived.

#### The 2026-08 winners (superseded)

**2021 CX5 (D) takes 10 of the 20 cells**: all four at `cislunar`, all four at
`lunar_surface`, and two at `leo`. One body winning eight of eight across two
destinations, on all four settings, is a far stronger statement about that
target than any single ratio. **2016 PN38 (M)** takes all four `earth_surface`
cells.

`mars_surface` is the only destination whose winner moves on every axis: 8651
(M) at N = 1, **2014 YN (M)** on both searched settings, and **2001 UU92 (T)**
beneficiated at N = 1, which is the **first T-type winner anywhere in this
project's record**.

⚠️  **`leo` is where the best single mission and the best programme are
DIFFERENT BODIES**: 2018 DT (M) on xenon at N = 1 becomes **2021 CX5 (D) on
hydrolox** at N = 20. That is the argument for searching N *jointly* rather
than at a pivot; this file has always made it about architecture, and here it
changes the **target**.

**Aerocapture and ISRU, % of evaluable rows**, re-derived 2026-09-14 across all
seven destinations. Each cell is aerocapture / ISRU:

| destination | raw N=1 | raw ON | benef N=1 | benef ON |
|---|---|---|---|---|
| `cislunar` | **0.00** / 8.17 | **0.00** / 5.94 | **0.00** / 10.31 | **0.00** / 9.65 |
| `lunar_surface` | **0.00** / 3.87 | **0.00** / 3.59 | **0.00** / 2.08 | **0.00** / 2.23 |
| `geo` | 90.70 / 3.18 | 92.57 / 3.39 | **78.66** / 5.13 | 93.64 / 5.63 |
| **`mars_orbit`** | **40.71** / 1.14 | **37.69** / 1.14 | **50.54** / 0.18 | **49.95** / 0.27 |
| `leo` | 95.03 / 1.93 | 90.10 / 1.96 | 97.41 / 1.11 | 98.36 / 1.26 |
| `mars_surface` | 82.24 / 2.06 | 83.14 / 2.07 | 86.14 / 0.68 | 90.00 / 0.78 |
| `earth_surface` | 95.79 / 1.89 | 91.83 / 1.91 | 96.44 / **0.00** | 97.45 / **0.00** |

✅  **The airless half holds exactly: 0.00% at `cislunar` and `lunar_surface` in
all four cells.** Nobody asserts it, the airless destinations ignore the flag and
the search declines it, which is the physics resolving itself per destination
rather than a switch being set.

🚨  **"82-98% ELSEWHERE" IS RETIRED, AND `mars_orbit` IS WHY.** The real range is
**37.69 to 98.36%**, because a Mars-orbit depot declines aerocapture about half
the time: 37.69-50.54% against 78-98% at every other atmospheric destination. It
is the only destination in the model where the choice is close to even, and that
is the v1.10.0 design working. Aerocapture is priced per asteroid against the
propulsive return, and arriving at a **1-sol orbit** rather than a surface means
the Delta-v saved is small while the heat shield still has to be hauled out and
pushed back, so on a slow-arriving target it does not pay.

🚨  **"RISING UNDER BENEFICIATION AT EVERY ATMOSPHERIC DESTINATION" IS RETIRED
TOO, BY ONE CELL.** `geo` **falls** from 90.70% to 78.66% at N = 1, where the
other four rise. It recovers to 93.64% once the search is on, so the exception is
specific to the single-mission beneficiated cell, which is exactly the kind of
qualification a five-destination claim could not carry.

**ISRU still tracks hydrolox closely at four destinations and no longer at
three.** It holds at `cislunar` (0.0014 to 0.0068 pp), `lunar_surface` (0.0000
to 0.0015), `geo` (0.0009 to 0.0250) and `mars_surface` (0.0003 to 0.0133), and
fails at `earth_surface` (**+0.3668 pp**), `leo` (+0.2885) and `mars_orbit`
(-0.0630). The near-equality was never a law; it is hydrolox being the ISRU route
the search usually takes, and the residual runs both ways, as this file already
said.

🚨  **`earth_surface` BENEFICIATED MAKES NO PROPELLANT AT ALL: ISRU IS 0.0005%
AND 0.0044% OF ROWS**, against a hydrolox share of 0.2012% and 0.3711%. So
nearly every hydrolox mission delivering concentrate to Earth **buys its
propellant on Earth rather than making it**, which is the sharpest single
statement of the residual's mechanism the project has, and it only became
visible once the shares were kept in full rather than truncated to the
commonest few.

⚠️  **The water-ion share is still not where to look for the residual**:
`cislunar` runs 15.53% water ion against 8.17% ISRU, so most water-propelled
missions are carrying their water up from Earth.

### Programme structure on the full population (2026-08; see the 28-cell invariants above)

⚠️  **The 2026-09 figures are in the invariants block above and they moved a
long way**: `W < trips` went 0.319% to **20.86%** at cislunar raw searched, the
fleet median 2 to 6 and the N median 10 to 30. What is below is the 2026-08
`elasticity` population, kept because its *invariant* statements are the ones
the checks were built from.

The tables above are the current 20-cell campaign. The **cislunar 2x2** that
preceded it (calc `1.16.0`, 2026-08-11) was the first time both flags were
measured together on a full catalog, and all four of its model values reproduce
exactly in the campaign above; its cells, its winner and its superseded runtime
ratios are in
[the full cislunar 2x2](versions.md#the-full-cislunar-2x2-calc-v1160-2026-08-11).
What is kept here is the population detail that is an **invariant to re-check**
rather than a number to quote.

Every structural invariant `1.15.0` and `1.16.0` assert, on the full cislunar
population:

| | raw + search | benef + search |
|---|---|---|
| N = F × W on every row | ✅ | ✅ |
| W > `trips` ever | never | never |
| **W < `trips`** | **2,077 (0.319%)** | **1,389 (0.210%)** |
| fleet median / max | 2 / 64 | 2 / 64 |
| at `max_fleet_ships` | 2,383 (0.37%) | 2,610 (0.40%) |
| N median / max | 10 / 320 | 10 / 320 |
| calendar multiplier median / max | 1.3236 / 3.4551 | 1.4832 / 2.8409 |
| programme span median | 11.49 yr | 14.84 yr |
| programmes priced per mission | 40 | 40 |

🚨  **`W < trips` on 2,077 rows is what retires `1.16.0`'s own conclusion that
"the 2-D search is necessary but not yet load-bearing here".** That was read
off 168 sampled rows where W came out at the band top every time. On the real
population 2,077 bodies decline to use up the rig, because the calendar charge
outweighs what another campaign buys. **A sample is a good estimator of the
middle of this distribution and a bad one of its edge**: the medians held to
three decimals while the maxima did not (calendar multiplier 3.4551 against the
sample's 2.093, span 34.34 yr against 25.3).

Never-worse on the same population, all four pairings:

```
search ON vs OFF, raw           pairs 650,921 | max 1.000000 | worse 0 | median +42.4%
search ON vs OFF, beneficiated  pairs 660,253 | max 0.996770 | worse 0 | median +38.2%
beneficiated vs raw, search OFF pairs 650,921 | max 1.000000 | worse 0 | declined 102,765
beneficiated vs raw, search ON  pairs 650,921 | max 1.000000 | worse 0 | declined 102,427
```

The two declined counts are **15.79%** and **15.73%** of bodies refusing to
concentrate, against the committed 15.8%.

⚠️  **Two rows are unchanged on the RAW search axis and none on the
beneficiated one, which looks backwards and is not.** An unchanged row is a
body whose calendar cap is a single trip, so N = 1 is the only programme on its
ladder; beneficiation *lengthens* the stay, so it should produce more of them,
not fewer. It produces none because those two bodies are not in the
beneficiated evaluable set at all. **Do not read the 0 as a stronger result
than the 2.**

## Cost/revenue matrices

### The 28-cell campaign, 2026-09

Seven destinations × {raw, beneficiated} × {programme search off, on}, every
cell on the full 1,555,667-row catalog. **28 of 28 cells, 63.2 h of compute,
zero failed measurements.** calc `1.21.2` / mineral_value `1.9.0` /
transportation `1.14.0` / catalog `1.2.0` / master `1.26.0`, 12 workers.

Measured at the **current defaults**: `market_model` `capacity_cap`,
`charge_insurance` False, `use_beneficiation` and `optimise_programme_scale`
True. The current matrix is
[README's](README.md#older-full-matrices); what is here
is the matrix it replaced and what the difference was worth.

Wall clock per cell, seconds, at 12 workers:

| destination | raw N=1 | raw searched | benef N=1 | benef searched | total |
|---|---|---|---|---|---|
| `cislunar` | 947 | 2,888 | 4,967 | 9,878 | 5.19 h |
| `lunar_surface` | 633 | 1,160 | 3,021 | 7,253 | 3.35 h |
| `geo` | 1,221 | 2,558 | 7,382 | 19,902 | 8.63 h |
| `mars_orbit` | 2,065 | 4,399 | 13,135 | 29,174 | 13.55 h |
| `leo` | 1,426 | 2,583 | 8,558 | 23,335† | 9.97 h |
| `mars_surface` | 1,799 | 3,982 | 12,113 | 25,270 | 11.99 h |
| `earth_surface` | 1,747 | 3,386 | 11,000 | 21,860 | 10.55 h |

† 🚨  **The ledger records 27,817 s for that cell and it must not be quoted.**
The campaign was suspended 5.7 h into it and `run_cell.py` times with a wall
clock, so the frozen 74.7 min is inside the measurement. The pause was measured
from the gap in `memory.csv` rather than estimated, `memwatch` being suspended
by the same call. **`campaign/results.csv` is deliberately not corrected**:
`wall_s` means wall time and that is what it holds, and editing it would put a
derived number in the file that records observations while hiding that the cell
was interrupted. ⚠️  The general trap: a suspend-based pause silently inflates
anything timed across it. Model outputs and CPU time are untouched.

#### The superseded 20-cell matrix, calc v1.17.7 (2026-08-23/24)

Five destinations, 26.1 h of compute, measured with `market_model` at
`elasticity` and **insurance charged**:

| destination | raw, N = 1 | raw, searched | benef, N = 1 | benef + searched |
|---|---|---|---|---|
| `cislunar` | 26.7863× | 15.4272× | 20.5895× | 13.1443× |
| `lunar_surface` | 63.3505× | 38.9904× | 35.8051× | 22.5790× |
| `leo` | 71.1029× | 36.6889× | 48.2714× | 24.4678× |
| `mars_surface` | 74.6748× | 41.8068× | 55.3403× | 30.6818× |
| `earth_surface` | 42,953.98× | 12,977.88× | 25,839.48× | 7,869.88× |

🚨  **Nothing in it is comparable cell-for-cell with the 28-cell matrix**, and
the campaign's own record is under `campaign/archive-2026-08_calc-1.17.7/`.
**Four things moved between them at once**, so no single delta can be
attributed:

| what moved | from | to |
|---|---|---|
| destinations | five | **seven** (`mars_orbit`, `geo` added) |
| `market_model` | `elasticity` | **`capacity_cap`** |
| `charge_insurance` | True | **False** |
| price epoch | 2026-08-23 | **2026-09-09** |

#### What the winner rows did, and what the population did

🚨  **The two disagree, and that is the most reusable finding of the
campaign.** Winner rows moved 8-69%; the beneficiation population medians moved
**0.1 to 2.3 percentage points**:

| destination | benef, winner row | benef population median, 2026-09 | the same, 2026-08 |
|---|---|---|---|
| `cislunar` | −8.4% | **+39.4%** | +39.5% |
| `lunar_surface` | −36.5% | **+66.1%** | +63.8% |
| `earth_surface` | −6.5% | **+77.7%** | +77.7% |

⚠️  The columns use opposite conventions and are not each other's negation:
the median is `median(1 − r)` over the evaluable population, the committed
convention; the winner column is one row against its 2026-08 counterpart.

`capacity_cap` and the insurance removal **reshaped the top of the distribution
and left the middle where it was**. This is the sharpest instance in the project
of *a diagnostic describes the winner, not the search that produced it*: a
headline moving 50% over a median moving 0.1 pp is a statement about one row.

#### The structural change: `W < trips`

| destination | raw searched, 2026-09 | 2026-08 |
|---|---|---|
| `mars_orbit` | **35.99%** | never measured |
| `mars_surface` | 32.73% | 3.71% |
| `cislunar` | 20.86% | **0.319%** |
| `lunar_surface` | 16.07% | 0.225% |
| `leo` | 8.09% | 0.161% |
| `earth_surface` | 0.270% | 0.234% |

Two orders of magnitude more programmes retire a ship with trip life unspent.
Under a hard ceiling the extra campaign cannot be **sold**, where a demand curve
would always have sold it at a worse price. `cislunar`'s fleet median went 2 to
6 and its N median 10 to 30.

#### Invariants, and what the campaign closed

**70 checks, 0 failures**, from `campaign/analyse.py` over the archived cells:
never-worse on all 28 pairings, mass ledger exact to `0.000000000 kg` on every
cell, `N = F × W` on every row of all fourteen searched cells, `W > trips`
never.

✅  **Two long-standing questions closed, neither needing a re-run:**

- `market_clearing_fraction` and `unsold_payload_kg` are not inconsistent.
  `geo` raw N=1 reads 0.9807 clearing beside 8,019 kg unsold of a 61,835 kg
  payload, 1.9% against 13%, because clearing is a share of **gross value** and
  unsold is **mass**. Split deliberately in v1.21.0 so neither column carries
  two meanings; low value in high mass is exactly the GEO story.
- The **650,516** evaluable count quoted for cislunar raw is not a disagreement
  with either campaign. Both report **650,921**, identically. 650,516 belongs to
  a calc v1.15.0 run on a **1,554,353-row** catalog snapshot rather than the
  1,555,667-row one both campaigns used. Different catalog, not different code.

#### How much a price epoch is worth, measured

✅  **The 2026-08 campaign quantified this and the figure is the precedent for
reading the one below.** Re-running its cells 12-14 days after the committed
values, the cells moved in exactly the order the pricing mechanism predicts, and
they are ordered by **how small launch-cost-avoided is, not by distance**:

```
cislunar 0%  =  lunar_surface 0%  =  mars_surface 0%  <  leo 0.004%  <<  earth_surface 1.75%
```

`leo` is the **cheapest** in-space destination to reach, so a terrestrial price
is the largest share of its value and it is the only in-space cell that moves at
all; `mars_surface` is the furthest and does not move. `earth_surface` is priced
straight off live terrestrial quotes, so a fortnight of metal prices is worth
**1.75%** there. ⚠️  **Do not read a small `leo` drift as a regression**, and do
not expect `earth_surface` to reproduce across days.

⚠️  **What the campaign does not support.** Live prices drifted across the seven
Stage 2 fetches, gold by **9.0e-5** and copper by **7.4e-5** relative, with
platinum, palladium and silver identical, because COMEX was trading during the
sitting. That is **three orders below** the 1.75% a fortnight buys at
`earth_surface`, and four below nothing at all in-space. **No cross-destination claim finer than 1e-4 rests on this campaign**;
nothing in the matrix comes within three orders of that. The 2026-08 campaign
could claim identical prices across its five destinations and this one cannot.


The headline number of each release, newest first. Lower is better and 1.0
would be breakeven; none of them reaches it.

🚨 **Every matrix in this section is superseded** by
[the 28-cell matrix](README.md#older-full-matrices),
which measures every destination × ore × programme-search setting on the full
1,555,667-row catalog on calc v1.21.2. **They are kept for their structure, not
their numbers**, which destination wins and why, what beneficiation does, which
effects the model is sensitive to. Two compounding reasons they cannot be
quoted:

- **catalog v1.1.0 took the population from 89,367 bodies to 1,554,400.** Every
  figure here is "the best mission over the bodies we had", so nothing survives
  a 17× population change, however sound the model was.
- **The model then changed repeatedly.** v1.14.0 alone added containment,
  eclipse power, a searched power source and saturation-vs-programme-size.

### The population re-derivation, 2026-09-14

The 28-cell campaign above extracted the winner row and ran the invariants and
nothing more. Five sections of CLAUDE.md therefore kept carrying **2026-08
`elasticity` figures with insurance charged**, each under a heading saying so:
the propellant shares, the vehicle shares, the rig's two bounds, the cadence and
the saturation diagnostics.

`campaign/population.py` closed that gap without re-running a stage. It reads
each archived cell once with `usecols`, at about 17 s a cell, and derives every
per-cell population table at once. **28 cells, ~10 minutes, no fetch, no
re-run.** The per-cell JSON is committed under `campaign/population/`.

**It reproduces every committed 2026-09 figure it touches**, which is what makes
it a measurement rather than a new harness to have to trust: the four cislunar
objectives (15.3937 / 9.5435 / 14.1071 / 6.6622), all 28 winner bodies, all six
`W < trips` values, the fleet-cap percentages (9.99% raw and 17.77%
beneficiated at cislunar, 100.000% at `earth_surface`) and the `earth_surface`
evaluable counts (784,242 / 912,846).

⚠️  **An archived cell holds evaluable rows ONLY.** `run_cell.py` archives what
`build_profitability_catalog` returns, which is already filtered: cislunar raw
searched is 650,921 rows and 650,921 evaluable. So the denominator question that
CLAUDE.md warns about for "bodies declining to concentrate" does not arise for
any of these tables.

#### What it changed, and it was four conclusions rather than four levels

| claim | status |
|---|---|
| `mars_surface` is the exception to the beneficiated dig/window inversion | **retired**; its beneficiated cells are 46.24 / 53.76, and the inversion is universal across all seven |
| `saturation_multiplier` min/median/max as the saturation diagnostic | **dead**; identically 1.0 on all 28 cells under `capacity_cap` |
| ISRU tracks hydrolox to within 0.03 pp at every destination | **retired**; fails at `earth_surface` (+0.3668 pp), `leo` (+0.2885), `mars_orbit` (-0.0630) |
| iodine wins two beneficiated searched cells | **widened to three**; `geo` joins `leo` and `earth_surface` |
| chemical propulsion reaches 11-15% of three destinations | **four**; `mars_orbit` joins at 14.48-14.55% |
| the cycle bound retires almost every rig | **wrong three ways**; `mars_orbit` is 78.13% calendar beneficiated and 39.37% raw |

🚨  **`mars_orbit` IS THE SECOND CALENDAR-BOUND DESTINATION AND IT INVERTS ON
RAW ORE**, where `mars_surface` needs beneficiation to get there: 39.37% of raw
single-mission rigs are retired by the calendar against 1.20-4.08% at the four
non-Mars destinations. Its cadence is 3.742 yr raw and 4.497 yr beneficiated.

#### The superseded 2026-08 `elasticity` tables

Kept here because this file is where superseded measurements live, and every
table in it names the campaign it belongs to. These are **five** destinations,
`elasticity`, insurance charged, calc `1.17.7`, 2026-08-23/24.

**Which bound retires the rig** (cycle / calendar):

| destination | raw N=1 | raw ON | benef N=1 | benef ON |
|---|---|---|---|---|
| `cislunar` | 96.11 / 3.89 | 98.04 / 1.96 | 57.66 / 42.34 | 75.08 / 24.92 |
| `lunar_surface` | 96.09 / 3.91 | 96.36 / 3.64 | 75.24 / 24.76 | 93.51 / 6.49 |
| `leo` | 98.70 / 1.30 | 98.89 / 1.11 | 49.54 / 50.46 | 77.89 / 22.11 |
| `mars_surface` | 80.99 / 19.01 | 85.24 / 14.76 | 19.21 / 80.79 | 21.44 / 78.56 |
| `earth_surface` | 98.65 / 1.35 | 98.75 / 1.25 | 29.53 / 70.47 | 47.66 / 52.34 |

**What sets the pace** (window / dig), and the median cadence:

| destination | raw N=1 | benef N=1 | cadence raw | cadence benef |
|---|---|---|---|---|
| `cislunar` | 92.31 / 7.69 | 34.13 / 65.87 | 1.384 yr | 2.090 yr |
| `lunar_surface` | 96.21 / 3.79 | 42.73 / 57.27 | 1.384 yr | 1.622 yr |
| `leo` | 88.67 / 11.33 | 25.37 / 74.63 | 1.369 yr | 2.564 yr |
| `mars_surface` | 99.95 / 0.05 | 63.18 / 36.82 | 3.798 yr | 3.990 yr |
| `earth_surface` | 86.48 / 13.52 | 17.03 / 82.97 | 1.369 yr | 3.324 yr |

**`saturation_multiplier` across the searched cells**, the table that is now
inert:

| cell | min | median | max | fleet median | N median |
|---|---|---|---|---|---|
| `cislunar` raw | 0.358439 | 0.812837 | 0.999957 | 2 | 10 |
| `lunar_surface` raw | 0.536206 | 0.830467 | 0.999726 | 4 | 20 |
| `leo` raw | 0.704996 | 0.861486 | 1.000000 | 5 | 25 |
| `mars_surface` raw | 0.354904 | 0.750813 | 0.999996 | 2 | 10 |
| `earth_surface` raw | 1.000000 | 1.000000 | 1.000000 | 64 | 320 |
| `earth_surface` benef | 1.000000 | 1.000000 | 1.000000 | 64 | 320 |

At `earth_surface` the multiplier departed from 1.0 by a median of 2.3e-11 and
at most 2.4e-7, against `cislunar`'s 1.9e-1.

**Programme structure and survivor counts**, the remaining 2026-08 figures that
CLAUDE.md carried until 2026-09-14:

* **`W < trips`, searched cells**: 0.161% (`leo`), 0.177% (`lunar_surface`),
  0.210-0.319% (`cislunar`), 0.234-0.268% (`earth_surface`) and
  **3.705-3.785% at `mars_surface`**. Under `capacity_cap` these are 8.09% to
  35.99%, two orders of magnitude higher, because the extra campaign cannot be
  SOLD where a demand curve would always have sold it at a worse price.
* **`replicated` survivor counts**: zero at `lunar_surface`, 13 raw (0.002%)
  and 327 beneficiated (0.050%) at `cislunar`, 4,710 (0.607%) at `leo` and
  5,479 (0.699%) at `earth_surface`, **12,213 rows across the twenty cells**,
  every one of them FEEP.
* **`cislunar` window-bound share with the search ON**: 95.77% raw and 37.59%
  beneficiated, against 98.04 / 75.08% for the cycle bound on the same cells.

⚠️  The survivor counts are kept for the record and prove nothing about the
gate. CLAUDE.md's "SURVIVAL WAS NEVER THE TEST" is the paragraph that says why:
the count is a statement about the population, and the test is whether one WINS.

**Aerocapture and ISRU, 2026-08**: aerocapture resolved to 0.00% at `cislunar`
and `lunar_surface` in all four cells and **82-98% elsewhere**, rising under
beneficiation at every atmospheric destination. ISRU tracked hydrolox to within
0.03 pp at all five, the pairs being **8.1097 against 8.1106%** at `cislunar`,
exact to four decimals at `lunar_surface`, **1.9493 against 1.9292** at `leo`
and `earth_surface` (hydrolox exceeding ISRU) and **2.0606 against 2.0522** at
`mars_surface` (ISRU exceeding hydrolox).

⚠️  Both of those are retired on seven destinations: aerocapture runs
**37.69-98.36%** because `mars_orbit` declines it about half the time and `geo`
FALLS under beneficiation at N = 1, and the ISRU near-equality fails at
`earth_surface`, `leo` and `mars_orbit`. The current figures are in
[CLAUDE.md](#winners-and-what-28-cells-did-to-the-claim).

**Best `replicated` mission per cell**, rank and margin:

| destination | raw N = 1 | raw searched | benef N = 1 | benef searched |
|---|---|---|---|---|
| `cislunar` | 39 (1.29x) | 283 (1.69x) | 8,602 (2.17x) | 12,020 (2.12x) |
| `lunar_surface` | none | none | none | none |
| `leo` | 62 (1.32x) | 1,145 (1.47x) | 1,770 (1.62x) | 19,197 (2.15x) |
| `mars_surface` | 5 (1.06x) | 1, WINS | 73 (1.11x) | 14 (1.06x) |
| `earth_surface` | 7 (1.09x) | 5 (1.07x) | 13 (1.20x) | 10 (1.16x) |

**Propellant, % of evaluable rows.** Two destinations per row-block, left and
right. This is the table CLAUDE.md carried until 2026-09-14; the current one is
in [CLAUDE.md](#propellant-and-vehicle-shares-all-twenty-eight-cells-2026-09).

| | raw N=1 | raw ON | benef N=1 | benef ON | | raw N=1 | raw ON | benef N=1 | benef ON |
|---|---|---|---|---|---|---|---|---|---|
| **`cislunar`** | | | | | **`mars_surface`** | | | | |
| xenon | 42.64 | 40.44 | 59.24 | 48.94 | xenon | 57.81 | 49.09 | 59.92 | 47.87 |
| iodine | 25.19 | 26.00 | 17.08 | 26.48 | iodine | 19.94 | 28.51 | 14.71 | 23.23 |
| water ion | 15.58 | 18.44 | 12.54 | 13.80 | krypton | 15.37 | 14.65 | 1.52 | 1.11 |
| hydrolox | 8.11 | 5.29 | 10.34 | 9.80 | methalox | 1.60 | 1.61 | **15.23** | **15.23** |
| krypton | 8.01 | 9.29 | 0.47 | 0.38 | argon | 1.81 | 2.67 | 5.60 | 6.96 |
| **`lunar_surface`** | | | | | **`leo`** | | | | |
| xenon | 42.26 | 37.93 | 47.32 | 37.26 | xenon | 76.04 | 71.36 | 74.85 | **42.14** |
| krypton | 22.64 | 26.31 | 6.40 | 8.51 | iodine | 13.56 | 16.19 | 11.61 | **42.74** |
| water ion | 20.67 | 20.87 | 19.44 | 19.76 | methalox | 1.77 | 1.86 | **11.11** | **11.45** |
| iodine | 10.29 | 10.89 | 24.42 | 31.86 | krypton | 4.36 | 4.83 | - | - |
| hydrolox | 3.76 | 3.57 | 2.12 | 2.26 | hydrolox | 1.95 | 2.06 | 1.20 | 1.58 |
| **`earth_surface`** | | | | | | | | | |
| xenon | 74.67 | 71.57 | 64.03 | **35.50** | | | | | |
| iodine | 13.46 | 16.07 | 20.09 | **47.31** | | | | | |
| methalox | 1.73 | 1.76 | **12.26** | **12.43** | | | | | |
| krypton | 5.46 | 5.70 | 0.90 | 1.51 | | | | | |
| hydrolox | 1.92 | 2.01 | - | - | | | | | |

**Launch vehicle, % of evaluable rows:**

| destination | | raw N=1 | raw ON | benef N=1 | benef ON |
|---|---|---|---|---|---|
| `cislunar` | Falcon Heavy | 66.42 | 71.48 | 64.86 | 36.41 |
| | SLS Block 1B | 31.60 | 25.67 | 30.20 | 25.65 |
| | **New Glenn** | 1.67 | 2.45 | 4.28 | **36.57** |
| `lunar_surface` | Falcon Heavy | 67.98 | 72.53 | 53.73 | 39.19 |
| | SLS Block 1B | 30.96 | 26.03 | 33.10 | 24.24 |
| | **New Glenn** | 0.64 | 1.00 | 10.27 | **28.35** |
| `leo` | Falcon Heavy | 69.55 | 73.98 | 62.81 | 58.76 |
| | SLS Block 1B | 21.33 | 16.39 | 26.71 | 20.05 |
| | New Glenn | 8.80 | 9.28 | 8.57 | 16.81 |
| `mars_surface` | Falcon Heavy | 79.94 | 80.23 | 43.44 | 40.98 |
| | SLS Block 1B | 10.72 | 9.96 | 23.31 | 23.09 |
| | **New Glenn** | 5.70 | 5.52 | 27.68 | **28.63** |
| `earth_surface` | Falcon Heavy | 66.47 | 71.37 | 37.60 | 46.48 |
| | SLS Block 1B | 23.35 | 18.34 | 20.62 | 19.00 |
| | **New Glenn** | 9.86 | 10.07 | 29.88 | 25.55 |

The 2026-08 headline was that iodine overtook xenon at `leo` (42.74 against
42.14%) and won `earth_surface` outright (47.31 against 35.50%), with `methalox`
at 11.11-15.23% of `leo`, `mars_surface` and `earth_surface`, and New Glenn
rising from 1.67% to 36.57% of `cislunar` between raw N=1 and beneficiated
searched.

⚠️  **These two tables are kept VERBATIM rather than summarised, and that was a
deliberate decision under check 10.** Summarising them dropped 109 distinctive
numbers, which the transfer check reported; they are full-catalog population
measurements of five destinations under a market model the project no longer
runs, and nothing else in the repo records them. That is the opposite of the
~210 tokens the release-history split dropped, which were harness ephemera.
**Read every reported loss and decide it deliberately.**

### The destination runtime table, 2026-09-15

No `pipeline_version` moved. Nothing a run writes changed: `MEASURED_CELL_SECONDS`
holds the same four integers it held before, and the only reason it is worth a
section is that **the claim built on top of it was false.**

The 28-cell campaign above measured every destination's wall clock and nobody
sorted the column. `modules/calc.py`, `ui.py`, `run_pipeline.py`, `run.bat`,
`run.sh`, README and CLAUDE.md all said **"cislunar is the CHEAPEST
destination"**;
the campaign's own ledger says otherwise, and had done since the cells landed:

| destination | raw N=1 | raw searched | benef N=1 | default cell | default vs cislunar |
|---|---|---|---|---|---|
| `lunar_surface` | 633 s | 1,160 s | 3,021 s | 7,253 s | **0.73x** |
| `cislunar` | 947 s | 2,888 s | 4,967 s | 9,878 s | 1.00x |
| `geo` | 1,221 s | 2,558 s | 7,382 s | 19,902 s | 2.02x |
| `earth_surface` | 1,747 s | 3,386 s | 11,000 s | 21,860 s | 2.21x |
| `leo` | 1,426 s | 2,583 s | 8,558 s | 23,335 s | 2.36x |
| `mars_surface` | 1,799 s | 3,982 s | 12,113 s | 25,270 s | 2.56x |
| `mars_orbit` | 2,065 s | 4,399 s | 13,135 s | 29,174 s | **2.95x** |

**`lunar_surface` is cheaper on all four cells**, 0.40x to 0.73x, and on the raw
searched cell `geo` (0.89x) and `leo` (0.89x) are cheaper too. Cislunar is the
second-cheapest destination to run, not the cheapest.

🚨  **AND IT WAS NEVER THE CHEAPEST.** The 20-cell campaign's own ledger,
`campaign/archive-2026-08_calc-1.17.7/results.csv`, has `lunar_surface` at
**0.78 / 0.69 / 0.78 / 0.79x** cislunar on calc `1.17.7` in 2026-08. So no new
data arrived and nothing changed under the claim; the column had never been
sorted, in either campaign.

⚠️  **Derived from `campaign/results.csv` with `rc == 0`, which matters.** The
ledger carries **29 rows for 28 cells**: the first `cislunar__benef__search-on`
attempt exited `rc = 1073807364` (`0x40010004`, a Windows Ctrl-C) at 8,011.7 s
and was re-run to completion at 9,877.9 s. Averaging the two, which is what an
unfiltered `pivot_table` does, gives **8,944.8 s** and quietly disagrees with
README by 9%. Filter on the return code before reading that file.

⚠️  **`leo`'s default cell is the one judgement call.** The ledger's 27,817 s
includes a 74.7 min suspension a wall clock cannot see; `campaign/results.csv`
is deliberately left uncorrected and **23,335 s** is the comparable figure.
Summing the corrected table reproduces README's **63.2 h** exactly, which is
what says the correction was applied once and not twice.

**What changed in the code.** `MEASURED_DEST_SECONDS` in `modules/calc.py` now
holds all twenty-eight cells, and `MEASURED_CELL_SECONDS` is **derived** from
its `cislunar` row rather than restated, so the two cannot disagree; the derived
dict reproduces the previous four literals exactly, which is why no banner, no
`--help` string and no output byte moves. `dest_cost_span()` computes the span.

✅  **`_DEST_FACTOR` in `ui.py` is gone, and it was the last hand-typed ratio in
the project.** It read `(2.2, 3.0)` -- `earth_surface` and `mars_orbit` against
cislunar -- presented as the range "the others run longer". The real span is
**0.73x to 2.95x** and straddles one. Its own comment had said "if that table is
ever machine-read, derive it"; it is, so it does.

⚠️  **The user-visible half is what this cost.** The dashboard's Stage 4 blurb
told you to budget 2.2-3.0x for a non-cislunar destination, so a
`lunar_surface` campaign was over-budgeted by a factor of three.

✅  **`verify_docs.py` check 9 now reads the table rather than one row of it**:
all seven README rows, CLAUDE.md's pairs-register row, and the identity between
the two dicts -- **32 cells against 4**. Proved to fail in three directions
before being trusted: a changed dict value, a changed README figure, and a
deleted README row. That is the finding underneath the finding, and it is in
CLAUDE.md as
[the cheapest-destination claim](LESSONS.md#the-cheapest-destination-claim-survived-because-one-row-of-seven-was-pinned):
**a check that reads one row of a table is a check on that row.**

### The docs harness stopped passing on files it never read, 2026-09-15

No `pipeline_version` moved; `verify_docs.py` builds no stage.

Every check in that file enumerates first-party paths from a static list and
each loop opened `if not os.path.exists(path): continue`. **Seven sites, across
checks 3, 4, 5, 6, 11 and 12**, plus four paired guards in check 7.

Measured rather than argued -- rename `verify_stage1.py` away and run it:

| | present | absent |
|---|---|---|
| check 6 | 35 files checked | **34** |
| check 11 | 486 definitions | **469** |
| exit code | 0 | **0** |

A first-party harness could leave the repo and every docs check would call the
result clean. Nothing printed a skip message, because nothing knew it had been
asked to read a file: the list names a path and the disk says nothing back.

🚨  **Reachable on this working copy WITHOUT deleting anything.** The tree is on
a Drive File Stream mount where an unmaterialised file can read as absent, and
that is how it was found: the first `verify_docs.py` run of the day read **33**
files and the next read **35**, no commit in between, the two invisible files
being `verify_stage1.py` and `verify_stage3.py`. The same session also caught
the mount serving a **stale** `verify_stage3.py` -- four checks on its first run
and six on every later one, on bytes that hash equal to HEAD.

✅  **Closed by `absent()`**, one helper the enumerating checks call. A named
first-party path with no file behind it is a finding and fails the run, on its
own counter: checks 6 and 11 print `N NOT ON DISK` rather than folding it into
"bad lines" or "without one", because a missing file is not a dash error and a
count that quietly shrinks is the most readable-looking failure there is.

Verified in both directions before being trusted: two files hidden gives exit
**1** naming both, restored gives exit **0** and `0 bad lines`.

⚠️  **Check 7 had already met this class and fixed the inner half.** Its own
comment reads *"Not a skip. Both are supposed to be there, and one of them going
missing is the drift rather than a reason to pass quietly"* -- inside an
`if os.path.exists(a) and os.path.exists(b)` that went on skipping silently.
Somebody had the right thought one line too deep.

**Fourth instance of the same sentence in this repo**, after `verify.py`'s
baseline-less `ALL CHECKS PASSED`, `verify_docs.py`'s `SyntaxError`-as-skip, and
`verify_stage3.py` check 4's skip that fired on 100% of runs. This is the first
with no skip message at all. See
[a skip with no message at all](LESSONS.md#a-skip-with-no-message-at-all-the-file-that-is-simply-not-there).

### The stale working tree became checkable, 2026-09-15

No `pipeline_version` moved; `tree_check.py` builds no stage and fetches nothing.

The day before, this repo recorded a failure and called it unresolved: the Drive
File Stream mount served `verify_stage3.py`'s **first run of the day** an older
copy of itself, which printed **four** checks instead of six and exited `OK`,
with `git status` clean and the file's bytes hashing equal to `HEAD` afterwards.
The sibling fault, same session, is a tracked file reading as **absent**: two
harnesses were invisible to one `verify_docs.py` run and visible to the next.
The note said the habit was the only defence.

**That was wrong, and the reason is the finding.** `git status` is clean
throughout because git's stat cache trusts SIZE and MTIME and never re-reads
content -- the same cache whose other direction is the phantom-dirty tree
`.githooks/drive-restat.sh` repairs. So git's opinion and the file's CONTENT are
two INDEPENDENT readings of one tree, and the failure is exactly where they
disagree:

| content vs index | git status says | reading |
|---|---|---|
| equal | clean | fine |
| differs | modified | somebody edited it; not this |
| differs | **clean** | **nobody edited it and it changed anyway** |
| missing | **clean** | **a tracked file is not there** |

**Reproduced before it was trusted.** Change one byte of a tracked file without
changing its length, restore its mtime, and `git status --short` returns EMPTY
while the content hash moves:

```
git status --short : ''
index blob         : cbc38e60eac6
working-tree hash  : c2651c97a14e
```

⚠️  **Hash through `git hash-object`, never `sha256` of the raw bytes**, which is
what the three commands CLAUDE.md used to recommend did. `.gitattributes` pins
`*.py` to LF and `*.bat` to CRLF and the index stores the normalised form, so
raw bytes disagree with the index for every CRLF file by construction. Measured:
`run.bat` matches its index blob through `hash-object` and does **not** through
`--no-filters`, which is what proves the filter is load-bearing.

✅  **It reads the whole tree rather than a curated list**, which is the previous
day's lesson applied at once: a hand-maintained file list is *a check that reads
one row of a table* wearing different clothes. **147 tracked files, three git
invocations, 0.43 s.**

✅  **And reading is also the cure**, so the check subsumes the manual
prophylactic CLAUDE.md used to prescribe: materialisation is what a read does
anyway, so running it first either catches the stale bytes or forces the mount to
produce the current ones before the harness reads them itself.

**Every harness calls it first and refuses on a finding** -- `verify.py` (all
three subcommands, `baseline` included, because a baseline captured off a stale
tree is a poisoned reference every later `check` is measured against),
`verify_docs.py`, `verify_stage1.py`, `verify_stage3.py` -- and CI runs it
standalone as the control case, where a plain clone can only pass.

**Verified in both directions before it was wired in**, which is the whole point
of the section it is filed under:

| case | result |
|---|---|
| baseline, nothing touched | 147 verified, 0 findings |
| stale read (same size, same mtime) | **1 finding**, names the file and both hashes |
| a normal edit git can see | 0 findings, **no false alarm** |
| a staged edit | 0 findings, **no false alarm** |
| stale file, each of the four harnesses | **exit 1**, all four, each naming the file |

`verify.py check` refuses in seconds rather than after its usual run, because the
gate is before the work rather than after it.

🚨  **THE ONE GAP, AND IT IS NOT CLOSED.** A harness's OWN source is compiled by
Python before any of its code runs, so a stale import is already loaded by the
time the check executes. It is caught **in practice** because the mount served
stale bytes for a whole PROCESS rather than for a single read, so the later
re-read still sees them; it is **not caught in principle**, because a
materialisation landing between the import and the call would hide it. Every file
a harness reads after that point is fully covered. The green line is not proof
that the harness printing it is current.

### Full catalog, calc v1.14.0 (2026-08-09)

The 1,554,400-row catalog v1.1.0 (1,554,353 with positive mass), Stage 2 re-run
per destination, transportation v1.11.0, calc v1.14.0, master v1.17.0, on
`master.py` rebuilt from the modules with a clean `git status`. 12 workers.

| destination | raw | evaluable | beneficiated (v1.17.7) | evaluable |
|---|---|---|---|---|
| **`cislunar`** | **26.7863×** | 650,516 | **20.5895×** | 659,847 |
| `lunar_surface` | 63.3505× | 585,710 | 35.8051× | 606,304 |
| `leo` | 71.1055× | 776,266 | 48.2714× | 882,429 |
| `mars_surface` | 74.6748× | 730,858 | 55.3403× | 892,563 |
| `earth_surface` | 43,721.0072× | 783,742 | 25,839.48× | 912,846 |

⚠️  The beneficiated column read *not measured* until 2026-08-24 and is filled
in from the 20-cell matrix above, so it is **calc v1.17.7 on a 1,555,667-row
catalog** while the raw column is v1.14.0 on 1,554,400 rows. The two columns
are not a like-for-like pair; quote the 20-cell matrix instead.

**Cislunar is still the best case, at 20.5895×**: 2.4× clear of the next
destination on raw. Still **zero viable missions** anywhere.

Winners, raw: **2021 CX5** (D, 82 m, a = 1.626 AU) at both `cislunar` and
`lunar_surface`, **2018 DT** (M) at `leo`, **8651** (M) at `mars_surface`,
**2016 PN38** (M) at `earth_surface`. Beneficiated at cislunar it is 2021 CX5
again, concentrating 3.519× on iodine where raw flies xenon.

⚠️  **Only the cislunar raw cell is a delta.** 25.7035× → **26.7863×
(+4.21%)** against v1.13.0 on the same catalog, the expected direction, since
every item in v1.14.0 removes something the model was getting free. The other
four raw cells had **never been run on this catalog**, so they are first
measurements, not changes. And cislunar beneficiated had never been run either:
20.5895× is **not** a move from 23.9169×, which was measured on 15,566 rows
against this cell's 659,847.

⚠️  **The four non-cislunar beneficiated cells were unmeasured at this
release**: estimated at 10 to 20 hours each on six cores, and not run. ✅  They
were measured on 2026-08-24 on calc v1.17.7, where they took **2.0-2.5 h each**
rather than the 10-20 estimated, and the numbers are in
[the 28-cell matrix](README.md#older-full-matrices).
Until then the v1.11.0 table below was the last figure they had, three releases
and a 17× population behind, which is why it must be read for structure and
never as a number.

**8651 (M) is still the Mars raw winner**, the same body as v1.10.x and
v1.11.0. Surviving a 17× population increase *and* three releases of model
change is a stronger statement about the separate Mars heliocentric transfer
than any ratio here.

**The destination ordering has shifted**: cislunar < lunar < leo < mars, where
v1.11.0 raw ran cislunar < mars < leo < lunar. Mars went from best-of-the-rest
to worst, which is v1.14.0's containment charge landing on exactly the
volatile-rich missions the Mars result used to be carried by.

**Xenon has taken over from iodine.** Raw shares by destination:

| destination | xenon | iodine | water ion | krypton | hydrolox |
|---|---|---|---|---|---|
| `cislunar` | 42.6% | 25.2% | 15.6% | 8.0% | 8.1% |
| `lunar_surface` | 42.3% | 10.3% | 20.7% | 22.6% | 3.8% |
| `mars_surface` | 57.8% | 19.9% | - | 15.4% | 2.1% |
| `leo` | 76.0% | 13.6% | - | 4.4% | 1.9% |
| `earth_surface` | 74.7% | 13.5% | - | 5.5% | 1.9% |

That retires v1.11.0's "iodine wins nine of the ten cells". Chemical propulsion
is **not** extinct; hydrolox holds 1.9-8.1% everywhere.

**Aerocapture resolves per destination on its own**: 95.8% of `earth_surface`
rows, 93.1% of `leo`, 82.0% of `mars_surface`, and **0.00% at `cislunar` and
`lunar_surface`**, which is the airless-destination behaviour falling out of
the search rather than being asserted.

**RTG share** runs 3.96% (`lunar_surface`) to 8.46% (`earth_surface`) raw, and
10.83% at cislunar beneficiated. v1.14.0 measured 3.9% on a 6,000-row sample, 
which turns out to be almost exactly right for one destination and less than
half the true figure for another, so quote the range rather than the sample.

Verification, all passing: never-worse holds exactly on the cislunar pair
(650,516 pairs, max benef/raw 1.000000, zero exceptions, 102,703 declined); the
mass-ledger identity `hardware_total_kg == mining + power + ep` holds to
**0.000000000 kg** on every row of all six cells; serial and parallel output is
byte-identical (sha256 MATCH).

⚠️  **Everything from here down is also a smaller catalog**, not just an
older model: 89,367 bodies against this table's 1,554,400. Why that alone
invalidates them, and why the gain was the row cap rather than the H-derived
diameters, is under
[catalog v1.1.0 / calc v1.13.0](#catalog-v110--calc-v1130).

### The v1.7.0 pricing matrix

Cost/revenue ratio (lower is better; 1.0 would be breakeven), catalog v1.0.9 /
calc v1.10.0 / mineral_value v1.7.0, full catalog: 35,807 asteroids fetched,
~29,600-35,000 evaluable per destination. The v1.6.0 column is the previous
Stage 2 pricing, run in the **same process on identical code**, so the
difference is the pricing change and nothing else:

| | raw v1.6.0 → **v1.7.0** | beneficiated v1.6.0 → **v1.7.0** | best target (v1.7.0, beneficiated) |
|---|---|---|---|
| `earth_surface` | 46,049.9× → 46,071.3× | 25,110× → 25,038.5×† | 4660 Nereus, Xe, 2.5× |
| `leo` | 65.97× → 72.45× | 47.17× → 48.13× | 4015 Wilson-Harrington, B, 5.5× |
| `cislunar` | 21.71× → 31.83× | 19.02× → **22.93×** | 7753, B, 5.4× |
| `lunar_surface` | 25.54× → 75.83× | 21.42× → 40.61× | 7753, B, 4.8× |
| `mars_surface` | 16.59× → 70.41× | **11.86×** → 51.82× | 6178, P, 7.1× |

† Measured 2026-08-07 in a separate process, not in the paired run, so its
−0.3% is quote drift rather than the pricing change.

`earth_surface` is the **control**, in-space pricing does not apply there, so
its +0.05% raw movement is the run-to-run noise floor from live quotes shifting
between loops within one process. Over longer gaps it is larger: see the
reproduction below, where the control moved ~0.4% in under a day and nothing
else moved at all.

Still **zero viable missions** anywhere.

### Cislunar only, calc v1.12.0 (2026-08-08)

Stage 3 v1.10.0 + Stage 4 v1.12.0, full catalog, against the same on-disk
Stage 2 catalog the v1.11.0 cislunar cells used.

| | v1.11.0 | **v1.12.0** | Δ | winner | evaluable |
|---|---|---|---|---|---|
| `cislunar` raw | 31.7712× | **33.2342×** | **+4.60%** | 4660 Nereus, iodine | **15,407** |
| `cislunar` beneficiated | 22.4665× | **23.9169×** | **+6.46%** | 7753, B, 5.31× | **15,566** |

**Cislunar is still the best case, now at 23.9169×**, and its winner is
unchanged. Both cells got *worse*, which is the whole shape of the release:
every item in it is a term that existed on one side of the model and not the
other. See [calc v1.12.0](#calc-v1120--transportation-v1100).

⚠️  **The ratios are not the headline; the population is.** Evaluable rows
roughly halved, ~31,000 → ~15,500, because about half the catalog was closing
its mass budget only on a micronewton thruster the model was happy to sell as
a cargo tug. Those are not missions that got more expensive; they were never
physical. Any per-row comparison against a v1.11.0 catalog compares different
populations.

⚠️  **"Chemical propulsion is extinct in this model" is retired.** Hydrolox now
wins 5.5% of cislunar rows and methalox 0.1%. It was never a physical result.

> ⚠️  **The other four destinations have NOT been re-run on v1.12.0.** The
> v1.11.0 table immediately below is stale for them. Both of the changes that
> move numbers, argon's storage class and the cargo-water power plant, are
> properties of the *mission*, so they move every destination, and
> `earth_surface` is not a control for either. `mars_surface` is the cell most
> likely to have moved a lot: it was the one destination winning on argon.

### Full matrix, calc v1.11.0 (2026-08-08)

Stage 3 v1.9.0 + Stage 4 v1.11.0. Ten cells, one destination at a time, Stage 2
re-run for each; the asteroid catalog was reused, since Stage 1 is untouched by
this release and re-fetching would only add quote drift to a comparison about
the mission model.

| destination | raw v1.10.x | **raw v1.11.0** | benef v1.10.x | **benef v1.11.0** | v1.11.0 winner (benef) |
|---|---|---|---|---|---|
| `earth_surface` | 45,893.7× | 45,236.50× | 25,038.5× | 26,256.72× | 4660 Nereus, Xe, 2.47× |
| `leo` | 72.4520× | 71.0459× | 48.1286× | 51.2223× | 5620, D, 4.44× |
| `cislunar` | 31.8269× | 31.7712× | **22.9336×** | **22.4665×** | 7753, B, 4.96× |
| `lunar_surface` | 75.8315× | 75.5110× | 40.6132× | 37.8133× | 7753, B, 4.82× |
| `mars_surface` | 70.4063× | 70.4346× | 51.8161× | 51.9597× | 6178, P, 7.07× |

**Cislunar was still the best case at v1.11.0, at 22.4665×, and it improved.**
Four of the five beneficiated winners keep their v1.10.x identity *and*
concentration ratio; only `leo` moved, from 4015 Wilson-Harrington (B, 5.5×).
On v1.12.0 cislunar is **23.9169×** and still the best case; on v1.14.0 it is
**20.5895×** and still the best case.

⚠️  That sentence read "on v1.12.0 cislunar is 22.7353×" until 2026-08-09.
**That number was never measured**; it appears in no table in either file and
contradicts v1.12.0's own verification block, which records 23.9169×. Corrected
rather than carried forward.

Two mechanisms pull against each other here and the split between the raw and
beneficiated columns is the evidence for both:

- **The wider search can only help.** 21 operational propellants against 7, and
  a strictly larger option set cannot make a correctly-implemented search
  worse. Raw moves −0.18% to −1.94% at every destination, which is that effect
  on its own.
- **Tank mass can only hurt, in proportion to mass ratio**, since
  `k = 1/(1 − t(R−1))` diverges as `t(R−1) → 1`. Beneficiation means more feed,
  more power, a longer stay and more propellant, so beneficiated is where it
  bites: +6.4% at `leo`, and still net −6.9% at `lunar_surface` where the
  search gain wins.

**Iodine takes nine of the ten cells**, which is the tank term talking rather
than a coincidence: it stores as a solid at ambient pressure at 4.93 kg/L and
pays 0.2% of its own mass in tankage against xenon's 1.9%. Chemical propulsion
is effectively extinct in this model.

Note what that implies. Tankage is only ~0.7% of launch mass in the *winning*
missions, because the search routes around it. Its effect is not a cost it
adds; it is **which propellant it disqualifies**.

Mars was the exception on both counts: it moves +0.04% / +0.28% and was the
only destination that did not adopt iodine, winning on argon at both settings.

> ⚠️  **The propellant shares here are stale as of v1.12.0**: the figures used
> to read "iodine 52% of winners and argon 36%" across `earth_surface`. Argon's
> storage class changed in v1.12.0 and its tank fraction went 2.1% → 22.9%,
> because the old row was carrying liquid-argon density *and* zero boil-off at
> the same time. The mechanism above survives and is in fact sharpened by it:
> argon had been taking a quarter to a third of the winners on a tank exemption
> it should never have had. On v1.12.0 at cislunar the split is iodine 58.6% /
> PPT 29.0% / electrospray 11.0% beneficiated, and PPT 31.8% / iodine 26.8% /
> electrospray 24.3% raw; **argon falls from 27.3% to 0.0% and from 25.0% to
> 2.4%.** The Mars claim in the paragraph above should be assumed wrong until
> Mars is re-run: Mars was the destination winning on argon.

### Reproduced end to end, calc v1.10.x (2026-08-07)

All ten cells were re-measured through the UI from a catalog re-downloaded that
morning, the first check of these tables against a separate run rather than
against the process that produced them. ⚠️  **On the pre-v1.1.0 89,367-row
catalog**, so the levels here are not comparable with anything measured after
catalog v1.1.0 took the population to 1,554,400; what the table establishes is
reproducibility, not magnitude.

| destination | raw | beneficiated |
|---|---|---|
| `earth_surface` | 45,893.7× (table: 46,071.3×) | 25,038.5× (was pending) |
| `leo` | 72.4520× (72.45×) | 48.1286× (48.13×) |
| `cislunar` | 31.8269× (31.83×) | **22.9336×** (22.93×) |
| `lunar_surface` | 75.8315× (75.83×) | 40.6132× (40.61×) |
| `mars_surface` | 70.4063× (70.41×) | 51.8161× (51.82×) |

Every in-space cell came back to the hundredth, as did every winner and
concentration ratio, and the `earth_surface` beneficiated cell landed on 4660
Nereus at 2.5×, exactly the target the table had predicted for the cell it could
not fill. The catalog also rebuilt to its reference shape: 35,807 rows, 24,675
measured taxonomies against 11,131 albedo-guessed, 2,614 V-types.

The two `earth_surface` cells were the only ones to move (−0.39% raw, −0.28%
beneficiated), which is the control doing its job: it is priced off live
terrestrial quotes, while an in-space kilogram is dominated by a
launch-cost-avoided term derived from constants.

This establishes that the pipeline is deterministic given its inputs, the
architecture search, the concentration sweep and the fixed-point power solve all
had to land identically for it to hold. It does not revalidate the model.
Reproducing a number says nothing about whether the number is right.

### Mars is no longer the best case: cislunar is

This reverses `1a5e0c8`, where Mars took the lead. Mars was best *because*
Stage 2 credited it full launch-cost-avoided for water and carbon at a
destination with metres-thick mid-latitude ground ice and a 95.3% CO₂
atmosphere. Once v1.7.0 prices that local competition, Mars goes from best of
the four in-space destinations to **worst** (+337%), and cislunar wins at
22.93×, because an NRHO depot is the one destination with no local resources
at all, so it takes no ISRU discount. Its +20.6% is entirely the routed market
cap.

The Mars winner changes identity three times as the discount bites: 35678 (D)
→ 4015 Wilson-Harrington (B) → 8651 (M) → 6178 (P), which is the tell that
this is compositional, not a rescaling. Discount the volatiles and the
optimiser walks away from hydrated bodies. The Moon moves the *opposite* way,
its winner shifting toward a B-type, because lunar water only falls to 0.60
against Mars's 0.25.

**LEO barely moves under beneficiation** (+2.0%) despite +9.8% raw, with an
unchanged winner and concentration ratio: concentrating to 5.5× shifts the
payload mix off the commodity whose ceiling moved.

### Beneficiation now helps everywhere, cislunar included

⚠️ This **retires the `fa263ad` finding** that cislunar was the one destination
where the optimiser declined to concentrate the best body (39.79× either way).
It no longer reproduces; cislunar goes 21.71× → 19.02× at v1.6.0 pricing and
31.83× → 22.93× at v1.7.0, concentrating 2.5× and 5.4×.

It was retired by **calc v1.10.0, not by the pricing change**: the v1.6.0
column above already concentrates. v1.10.0 replaced the selection objective,
and "declines to concentrate" turns out to have been an artefact of optimising
`profit_usd` while reporting a ratio. So the old warning has inverted: don't
repeat "the optimiser declines to concentrate at cislunar" either. What
survives is the weaker, still-true claim that the decision belongs to the
(target × destination) pair rather than to the target.

### The release progression

⚠️ **This is a per-release series and has not been
re-measured**; rebuilding it means re-running old code, not re-running the
current model, which is why the 2026-08-07 sweep did not touch it. It is kept
because the *discipline* it records is the point: every step was a correction,
and the last two moved the number down. Read it as a shape, not as current
figures; this column tracks Mars, which is no longer the best case, and the
best case now anchors at 22.93× at cislunar.

| Release | Mars | What it started charging for |
|---|---|---|
| v1.6.0 | 2.2× | - |
| v1.7.0 | 14× | low-thrust trip time, launch windows, bound-water energy, learning curve, market saturation |
| v1.8.0 | 39× | rig service life, mission reliability, cryogenic boil-off, in-space manufacturing |
| v1.9.1 | 34× | reliability growth, and `p_mining` recalibrated 0.75 → 0.85 on the full flight record |
| catalog v1.0.9 | **25×** | nothing new; restored SsODNet, which had been downloaded and then discarded on every run, taking measured taxonomy from ~1,850 to ~24,675 bodies |
| v1.10.0 | **11.86×** | the electric propulsion stage and the return vehicle's structure, both flown as mass, neither billed, plus a per-asteroid architecture search and a fixed selection objective |

The whole column is at **v1.6.0 pricing**, which is what makes it a series about
the calc model rather than about Stage 2. Do not read the last row against the
51.82× in the tables above: that is the same code at v1.7.0 pricing, and the
difference between the two is the local-resource discount, not a release.

## What the v1.17.x line was worth

Six releases landed between calc v1.16.0 and v1.17.7, v1.17.1, v1.17.2,
v1.17.4, v1.17.5, v1.17.6, plus v1.17.3's cleanup; none of which changed an
output value, and **no full-catalog run had been made on any of them.** They
had only ever been measured on the 150-400-row cells each release argues itself
from, which is exactly what [the sampling rule](#the-sampling-rule) says
not to extrapolate from.
Measured at `cislunar` on the full **1,555,667-row** catalog, 12 workers, both
builds against the same catalog and the same Stage 2 pass, 2026-08-24.

🚨  **The `v1.17.7` column is the ONE PLACE these four numbers live.** They are
`MEASURED_CELL_SECONDS` in `modules/calc.py`, and every printed cost ratio in
the project derives from it: `run_pipeline.py`'s `--help` and run banner,
`build_master.py`'s `MASTER CONFIG READY` banner (so `master.py` too), calc's
own Stage 4 preview, and `ui.py`'s runtime estimate. They were five hand-copied
literals until 2026-08-25 and had gone stale together. **Re-measure here, edit
the dict, and every banner moves with it**; `verify_docs.py` check 9 holds
[README's wall-clock table](README.md#what-a-first-run-costs) to the same values.

| cell | v1.16.0 | **v1.17.7** | speed-up |
|---|---|---|---|
| raw, search OFF | 1,307 s | **733 s** | 1.78× |
| raw, search ON | 3,890 s | **1,253 s** | 3.11× |
| benef, search OFF | 9,300 s | **3,424 s** | 2.72× |
| **benef, search ON** (the default) | **24,587 s** | **5,692 s** | **4.32×** |
| whole 2×2 | 39,084 s | **11,101 s** | **3.52×** |

The gain is largest exactly where the default configuration sits, which is what
v1.17.1, v1.17.2 and v1.17.5 aimed at (the programme ladder) on top of v1.17.4
and v1.17.6 (the mass cascade and the per-row walk).

🚨 **Five committed cost ratios move as a consequence**, and they are ratios
between two settings rather than wall clocks:

| ratio | committed (v1.16.0) | **measured (v1.17.7)** |
|---|---|---|
| programme search, raw | 2.98× | **1.71×** |
| programme search, beneficiated | 2.64× | **1.66×** |
| beneficiation, search OFF | 7.1× | **4.67×** |
| beneficiation, search ON | 6.3× | **4.54×** |
| 2×2 corner to corner | 18.8× | **7.77×** |

✅ **It also scored the arithmetic this project forbids.** Compounding the five
performance releases' stride-sample ratios gives 1.82 / 2.67 / 3.02 / 3.45×
against the measured 1.78 / 2.72 / 3.11 / **4.32×**: **three cells inside 3%,
and the default cell 20% low.** So the prohibition was right about the
*direction* (compounding understates), and the magnitude is a fifth rather than
the factor of ~5 [the sampling rule](#the-sampling-rule) is written around.

⚠️  **Do not read that as permission to compound.** It is one test, on one
release line, of five ratios that all pointed the same way, and it missed
worst on the **only cell anybody actually runs**, which is also the one you
were trying to budget.

✅ **Memory was measured too, and it is the third quantity under the sampling
rule.** v1.17.7 bounded a cache against a *projected* 11-18 GB that nobody
could exercise. Sampled every 20 s across the campaign the bound holds, and
peak RSS tracks **output size** rather than ladder traffic: 8.2 GB at
`lunar_surface` beneficiated, 8.4-9.0 GB across the four cislunar cells, and
**10.4 GB** at `leo` beneficiated N = 1, the cell with the most evaluable rows.
Peak system use 30.4 GB of 68.6 GB.

⚠️  **Two apparent peaks of 11.54 and 10.74 GB are measurement contamination,
not the pipeline**; they are exactly the two cells that overlapped an analysis
process loading four 650 k-row frames. Recorded rather than quietly dropped,
because attributing your own harness to the thing you are measuring is how a
clean result becomes a false alarm.

### The full cislunar 2x2, calc v1.16.0 (2026-08-11)

The first time both settings of beneficiation **and** both settings of the
programme search were measured on a full catalog at one destination, at
`cislunar`, on a 1,555,667-row catalog (1,555,618 with positive mass), 12
workers, one Stage 1/2/3 pass.

These superseded the cislunar row of the **v1.14.0 destination matrix above**,
which they also reproduce. ✅  **All four MODEL values then reproduced exactly
again on calc v1.17.7** and now live in
[the 28-cell matrix](README.md#older-full-matrices);
only the runtimes here are superseded.

| | search OFF (N = 1) | search ON |
|---|---|---|
| **raw** | **26.7863×** | **15.4273×** |
| **beneficiated** | **20.5895×** | **13.1443×** |

Evaluable 650,921 raw / 660,253 beneficiated. ⚠️  Its **runtimes are
superseded**: on calc v1.17.7 the same four cells take 733 / 1,253 / 3,424 /
5,692 s, so beneficiation is **4.67×** and the programme search **1.71×**, and
the 2×2 spans **7.77×** corner to corner rather than 18.8×. All four MODEL
values reproduce exactly.

**13.1443× is the best cislunar figure this model has produced**, and it is what
calc v1.17.0's two flipped defaults return **at cislunar**. It is still a factor
of 13 from breakeven, so the project's headline is unchanged: **a default run
produces zero viable missions, and that is the correct answer.**

⚠️  It is **not** "the default run", `delivery_destination` still defaults to
`earth_surface`, so a configure-nothing v1.17.0 run is beneficiated + searched
at `earth_surface`. Only the two flags moved. That cell **is** measured now, at
**7,869.88×**, and it is the one cell that must not be read as an optimum,
because saturation is inert there and every row runs to the fleet ceiling.

⚠️  The two columns are **not comparable**; one is the best single mission to a
rock, the other the best programme built around it (here: 10 missions, 2 ships,
17 years). The improvement is a change of question, not a saving.

The same body, **2021 CX5** (D-type, 82 m, a = 1.626 AU), wins all four cells on
a New Glenn, while its propellant goes xenon → iodine → iodine → **argon** and
its payload falls **93,312 → 34,573 kg**, which is market saturation preferring
more, smaller missions at programme scale.

**Both search-OFF cells reproduce their committed v1.14.0 values exactly**, four
releases later and on a catalog that has grown by 1,267 bodies: same winner
(2021 CX5, D-type), same vehicle, same propellant, same payload in kilograms,
same concentration ratio, same propellant shares. That is a stronger check than
the byte-identity diffs v1.14.1/v1.14.2/v1.15.0 argued from, because those
compared identical rows and this compares a different population.

As of **calc v1.17.0 the bottom-right cell is what the default FLAGS produce**
(at this destination: the default destination is still `earth_surface`); the
top-left is what almost every other table on record is. Set
`use_beneficiation = False` and `optimise_programme_scale = False` to reproduce
them.

## The sampling rule

Five of the misses recorded in this file are the same mistake, so it gets
stated once. `CLAUDE.md` carries the canonical version; this is what the
history below is evidence for.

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

## Runtime history

Current wall clocks are in [What a first run costs](README.md#what-a-first-run-costs); what
follows is what they used to be. **The reasons they moved are the point of this
section**: a wall-clock number in this repo tells you nothing on its own, and
they have now moved for twelve unrelated reasons, only some of which were the
code getting faster.

### Wall clock, full catalog, calc v1.14.0 (2026-08-09)

Six physical cores / 12 workers, the 1,554,400-row catalog:

| destination | raw | beneficiated |
|---|---|---|
| `cislunar` | **5,350 s** (89 min) | **38,072 s** (10.6 h) |
| `lunar_surface` | 5,118 s | *not run* |
| `leo` | 10,063 s | *not run* |
| `mars_surface` | 10,275 s | *not run* |
| `earth_surface` | 10,670 s | *not run* |

The raw row alone was 11.5 h and the ten-cell sweep was projected at **~3.5
days**. ✅  On calc v1.17.7 the full **twenty**-cell matrix, twice that work, 
took **26.1 hours**, and the ten cells this projection describes are 13.5 h of
it. The projection was not wrong when written; six performance-only releases
landed in between. **A runtime sentence in this repo is only ever true of the
release it names.**

🚨 **The beneficiated estimate here was wrong by 4.8×, and it ran the OPPOSITE
way to the previous miss.** The figure on record before this run was "~2.2 h
beneficiated, estimated from a sample's 3.12× raw:beneficiated ratio". It is
**10.6 h**, because the real full-catalog ratio was **7.1×**, not 3.12×, and on
the 6,000-row v1.14.0 sample it looked like **1.63×**, off by a factor of four
in the same direction. Read that against catalog v1.1.0, which recorded a sample
**over**estimating a run by 3.1×. Samples have now mispredicted full-catalog
runtime on this pipeline badly in *both* directions, for opposite reasons: fixed
costs dominate a small run, and the expensive tail of the concentration sweep is
under-represented in a stride sample.

### Wall clock, old catalog, calc v1.11.0 (2026-08-08)

Six physical cores, the 89,367-row catalog. Kept only because the **ratios
between destinations** are still roughly how to reason about relative cost; the
absolute seconds are two orders of magnitude out of date.

| | raw | beneficiated | ratio |
|---|---|---|---|
| `cislunar` | 89 s | 462 s | 5.2× |
| `lunar_surface` | 84 s | 437 s | 5.2× |
| `mars_surface` | 158 s | 966 s | 6.1× |
| `leo` | 177 s | 948 s | 5.4× |
| `earth_surface` | 174 s | 1,017 s | 5.8× |

The whole ten-cell sweep was about **70 minutes** including a Stage 2 re-run per
destination. On calc v1.12.0 cislunar measured **88 s raw / 502 s
beneficiated**; raw unchanged, beneficiated up ~9%, which is `_cargo_water_kg`
calling the payload knapsack inside the fixed-point loop instead of once after
it. That was measured before it was accepted (250-body sample: 19.8 s → 21.4 s,
+8%).

### Why they moved, in order

Conflating these is how a stale timing gets quoted as evidence. Each step is a
different *kind* of change and only some of them touched an output:

- **calc v1.10.0 and earlier**: ~140 s raw / ~2,120 s beneficiated, single
  core. The 2026-08-07 ten-cell reproduction took about three and a half hours.
- **calc v1.10.1**: ~33 s / ~137 s. A **pure performance release**; every
  number bit-identical.
- **calc v1.11.0**: the table above, roughly 5× slower than v1.10.1 again, and
  **not** a performance regression: the search is **4.6× wider** (357 vehicle ×
  propellant combinations per asteroid against 77) because the propellant table
  went from 7 usable rows to 21.
- **catalog v1.1.0**: the catalog went **17× bigger**, 89,367 rows to
  1,554,400. Everything above is per *catalog*.
- **calc v1.14.0**: roughly doubles, on the power-source search axis.
- **calc v1.14.1 through v1.17.7**: six performance-only releases worth a
  measured 1.78-4.32× on the full catalog. See
  [what the v1.17.x line was worth](#what-the-v117x-line-was-worth).

⚠️  **The beneficiated figure in particular has moved three times for three
different reasons, and only two touched a result.** It read **1,100 s** at a
ratio of 8× before anyone measured it again; two independent runs on 2026-08-07
gave **2,122 s and 2,124 s**, so that step was the model getting genuinely more
expensive rather than the measurement being noisy; v1.10.0 had made the
architecture search per-asteroid, and the two searches *multiply*, because every
concentration ratio is now priced against every vehicle × propellant × return
mode × ISRU choice × apsis rather than against one nominal architecture. Then
v1.10.1 took it to 137 s by using the other eleven threads and by not looking
every catalog row up through a pandas index a few thousand times per asteroid.
So: up because the model got more expensive, down because the code got faster,
and up again because the option set got bigger. **Always read which release a
wall clock was measured on.**

### The old beneficiation decline figures

Superseded by the full-catalog per-destination figures in
[What a first run costs](README.md#what-a-first-run-costs), and kept because they are the
measurement the never-worse invariant was first checked against.

Measured 2026-08-07 on the old catalog at cislunar: beneficiation **declines on
1.365%** of targets, with a **median concentration ratio of 7.41×** and a
**maximum of 22.2×** against a cap of 50, so the optimum is strictly interior
and nowhere near the cap. The never-worse check joined the raw and beneficiated
catalogs on `designation` across all five destinations, **165,843 pairs**, with
the beneficiated cost/revenue never higher and a worst case of exactly 1.0000.

⚠️  The decline rate is the figure that moved most: 1.365% on the old catalog
against **15.8% at cislunar** on the full one. It is a property of the
population, not of the model.

## The programme-scale curves

Three separate attempts to answer "does flying more missions help?", each
superseded by the next. The current answer is that the question is resolved
**per body inside one run**: `optimise_programme_scale` searches fleet size
and campaigns-per-ship jointly with every other architecture axis, so a curve
against a *forced* programme size is no longer how the model is read. See
[Programme scale](MODEL.md#programme-scale).

### Calc v1.10.0, cislunar, beneficiated (2026-08-07)

| Programme | `p_mining` | `P(success)` | Missions sharing one rig | Best cost/revenue | Winning vehicle |
|---|---|---|---|---|---|
| 1 mission | 0.850 | 0.646 | 1 | 22.93× | Falcon Heavy |
| 10 missions | 0.902 | 0.708 | 4 (capped) | 9.85× | New Glenn |
| 100 missions | 0.943 | 0.739 | 4 (capped) | **7.28×** | New Glenn |

⚠️  **The winning vehicle switches from Falcon Heavy to New Glenn at N ≥ 10,
and the reason on record for that was wrong.** The README used to explain it as
"once NRE is spread across a programme, the per-mission launch bill stops
dominating and **a bigger vehicle starts paying**", but New Glenn lifts
**45 t** to LEO against Falcon Heavy's **57 t**, so the switch is to a *smaller*
vehicle, and the sentence was contradicted by a table a hundred lines below it
in the same file. The correct reading is the one v1.14.0's curve makes
explicitly: **market saturation punishes volume, so at programme scale the model
prefers more, smaller missions.** The same effect, visible two releases before
anything could express it.

🚨 **The SHAPE of this table is wrong, not just its levels.** It was measured on
a model in which market saturation could not see `nre_amortization_missions` at
all, so a 100-mission programme divided its NRE by 100, grew its reliability,
and sold 100 payloads at the price **one** payload commands. Every lever pointed
the same way and nothing pushed back, which is precisely what that term was
written to prevent. Fixed in v1.14.0.

⚠️  Its levels are ~10% optimistic too: the N = 1 anchor of 22.93× measured
22.4665× on v1.11.0 and **20.5895×** on v1.14.0. `p_mining` and the rig cap are
the two columns that do carry over; the first is a function of N alone, the
second a property of the mission profile.

### Calc v1.14.0, cislunar, 6,000-row sample (2026-08-08)

The sample that first showed the curve **turning**, measured with market
saturation blind to programme size and then able to see it, on the same rows in
the same process:

| N | v1.13.0 | **v1.14.0** | concurrent missions | saturation multiplier |
|---|---|---|---|---|
| 1 | 38.4050× | 38.7886× | 1 | 0.7451 |
| 10 | 16.0296× | **16.4745×** | 1 | 0.7773 |
| 100 | **10.8935×** | **20.3246×** | 10 | **0.4279** |

The saturation multiplier column is the mechanism in one number: it *improves*
from N = 1 to N = 10, because one rig serves all ten missions back to back and
the market never sees two payloads at once, then collapses at N = 100, where
the rig cap forces ten concurrent rigs. **"Fly more missions" is not an
unbounded lever and never should have looked like one.** ⚠️  A sample, on the
old catalog; the full-catalog version is below.

### Calc v1.14.0, cislunar, raw, full catalog (2026-08-10)

All 1,554,400 rows. N = 1 is the measured headline cell; N = 10 and N = 100 are
separate full runs against the same catalog and Stage 2 pass.

| N | best cost/revenue | `p_mining` | saturation multiplier | concurrent missions | rig serves | winner | vehicle / propellant | payload |
|---|---|---|---|---|---|---|---|---|
| 1 | 26.7863× | 0.850 | 0.6873 | 1 | 1 | 2021 CX5 (D) | New Glenn / xenon | 93,312 kg |
| 10 | **13.5836×** | 0.902 | 0.7785 | 1 | 10 | 2002 AT4 (D) | New Glenn / krypton | 42,597 kg |
| 100 | 18.3605× | 0.943 | 0.5423 | **9** | 12 | 2021 CX5 (D) | H3 (24L) / iodine | 19,495 kg |

**The curve turns, and the optimum is interior**, −49.3% at N = 10, then back
up to −31.5% at N = 100. Scale still helps overall; it just stops helping
monotonically. Why, reading the columns:

- **At N = 10 nothing is concurrent.** One rig serves all ten missions back to
  back, so the market never sees two payloads at once and the saturation
  multiplier actually *improves* (0.6873 → 0.7785). NRE per mission falls 10×,
  `p_mining` grows. Every lever points the same way, which is why the
  pre-v1.14.0 model looked plausible here.
- **At N = 100 the rig cap binds.** One rig serves 12 missions at this stay
  length, so a hundred-mission programme needs ⌈100/12⌉ = **9 rigs flying at
  once** and the multiplier collapses to 0.5423. That is the turn.

**The winning vehicle gets *smaller* with scale**: New Glenn → New Glenn →
H3 (24L), payload falling 93,312 → 42,597 → 19,495 kg. Saturation punishes
volume, so at programme scale the model prefers more, smaller missions. The old
model could not express that at all. The whole population moves the same way:
New Glenn's share goes 1.68% → 3.58% → **13.91%** while SLS falls 31.59% →
25.06%, and the capacity-weighted mean vehicle falls monotonically 71.8 → 66.6 t.

**Propellant follows, and iodine takes over at scale**: xenon 42.65% → 39.90% →
**15.46%** against iodine 25.19% → 26.10% → **49.64%**. ⚠️  That is the *reverse*
of what v1.14.0's eclipse term did, which is what took xenon from iodine in the
first place, so the xenon/iodine ranking is not a property of the model, it is
a property of the model **at N = 1**. The searched full-catalog population later
confirmed it: iodine overtakes xenon at `leo` and wins `earth_surface` outright.

⚠️  **Two things not to read as constants.** The rig cap is 12 here, not the 4 of
the older curve; it is `life / stay`, and this winner flies 4.2-4.4 yr. And
**three points means "near N = 10" is the lowest of the points sampled, not a
located optimum.**

🚨 **The rig cap was retired outright by v1.15.0**, and the reason is that 12 was
never a life at all: `life / stay` divides a **calendar** figure: 15 years, of
corrosion, thermal cycling and radiation dose, by the stay, and nothing
anywhere bounded **duty cycles**. Stage 3 v1.12.0 adds a maximum-trips figure
and the min of the two is taken.

⚠️  **This is the RAW curve**, and the beneficiated one above is not superseded
by it; it is simply unmeasured at pinned N = 10 / 100. That gap is still open:
the 2026-08-24 campaign measured the beneficiated *searched* cell at all five
destinations, which locates the optimum per body, but did not produce a curve
against a forced programme size. It is two runs and they are now cheap.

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

