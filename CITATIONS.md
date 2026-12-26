# Citations, sources and attribution

Where every number, dataset and borrowed line of code in this pipeline came
from, and what each one obliges you to do.

## What this file is, and what it is not

🚨  **It is the authority for REFERENCES, not for VALUES.** This project's
standing rule is that two copies of one measurement is a bug, so this file does
**not** restate what any source says. A propellant density, a vehicle price or
a Delta-v figure is cited inline, in the `notes` field of the row that carries
it (in [spacecost](https://github.com/loggger101/spacecost) for Stage 3's
tables, in [spacevalue](https://github.com/loggger101/spacevalue) for Stage 2's,
in [spacemission](https://github.com/loggger101/spacemission) for the model's own constants), and that row stays the
authority for the number. What lives here is the bibliographic reference, the licence, and the
attribution obligation.

| you want | read |
|---|---|
| which number came from where | the `notes` field on the row in spacecost's or spacevalue's tables, or the line in spacemission's `calc.py` |
| how to cite a source, or what it obliges | **this file** |
| what the pipeline currently answers | [`README.md`](README.md) |
| what the model does with a number | [`MODEL.md`](https://github.com/loggger101/spacemission/blob/main/MODEL.md) |
| what a number used to be | [`versions.md`](versions.md), which links the older notes |

⚠️  **Two sources ask to be cited and it is a condition of use, not a
courtesy.** They are marked 🔔 below. If any figure derived from this pipeline
is published, those citations travel with it.

⚠️  **One source is non-commercial.** Since the catalog release
`data-2026-12-03` (master v1.89.0), Stage 1 carries ESA Gaia DR4 values,
which are CC BY-NC 3.0 IGO, and so is what is derived from them (section 1,
Gaia). Every other source here permits commercial use.

---

## 1. Upstream data sources

The asteroid surveys (SsODNet, NEOWISE, JPL's SBDB, MP3C, AKARI and Gaia
DR4) reach this pipeline inside a published
[AsteroidCatalog](https://github.com/loggger101/AsteroidCatalog) release,
which Stage 1 installs; nothing here fetches them. Their endpoints, table names
and fetch details are in that repository's `CITATIONS.md`, which is the
authority for them and is not restated here. What stays here is what a figure
from THIS pipeline owes them. The commodity prices below arrive recorded: the
metals inside a published
[spacevalue](https://github.com/loggger101/spacevalue) price release, which
Stage 2 installs, and the fuels in a quote snapshot spacecost ships, which
Stage 3 reads. None is vendored here.

### 🔔 IMCCE SsODNet / ssoBFT

Best-of-literature compilation: diameter, albedo, mass, density, rotation and
taxonomy, and since catalog data contract 1.4.0 the first source for mass.

> Berthier, J., Carry, B., Vachier, F., et al. (2023). *Astronomy &
> Astrophysics.* SsODNet: Solar system Open Database Network.

**The service asks explicitly**: "For any use of the table, we ask the citation
of the article: Berthier et al., 2023." It further asks that, where possible,
the bibliographic references of the underlying articles be published too, since
ssoBFT is a compilation of other people's measurements.

### 🔔 NEOWISE Diameters and Albedos V2.0

Infrared diameters and albedos for ~150,000 asteroids.

> Mainzer, A., Bauer, J., Cutri, R., Grav, T., Kramer, E., Masiero, J.,
> Sonnett, S., and Wright, E., Eds. (2019). *NEOWISE Diameters and Albedos
> V2.0*, urn:nasa:pds:neowise_diameters_albedos::2.0. NASA Planetary Data
> System. https://doi.org/10.26033/18S3-2Z54

### NASA JPL Small-Body Database (SBDB)

The orbital and physical backbone: designations, elements, H, diameter, albedo,
taxonomy, the element epoch and the orbit-quality fields.

⚠️  `condition_code` is the **MPC orbit uncertainty parameter U**, and its
definition belongs to the Minor Planet Center rather than to JPL. It runs 0
(well determined) to 9 (barely constrained), and what it means for this
pipeline's ranking is in
[starred-repos' `SPACE-MAP.md`](https://github.com/loggger101/starred-repos/blob/main/SPACE-MAP.md).

### MP3C (Observatoire de la Cote d'Azur)

Physical-properties compilation, used as a supplement. MP3C asks to be
acknowledged by name rather than through a single paper
(`https://mp3c.oca.eu/citations/`).

### AKARI AcuA V1.0 (ISAS/JAXA)

Mid-infrared diameters and albedos for about 5,000 asteroids from a second
spacecraft, in the catalog since data contract 1.12.0.

> Usui, F., et al. (2011). Asteroid Catalog Using Akari: AKARI/IRC Mid-Infrared
> Asteroid Survey. *Publications of the Astronomical Society of Japan*, 63,
> 1117-1138. 2011PASJ...63.1117U

**Terms**: the ISAS Data Policy permits commercial use and asks that the
origin be given as "ISAS/JAXA" and a modification be described;
AsteroidCatalog's `CITATIONS.md` says which two it makes.

### ESA Gaia Data Release 4 (Solar System objects)

Spin solutions, proper elements, binary candidates and reflectance spectra,
in the catalog since data contract 1.13.0 (`data-2026-12-03`). What reaches
this pipeline's numbers: a `spectral_type` whose `spectral_type_source` is
`gaia_placeholder`, a diameter whose `diameter_source` is
`derived_h_gaia_class_albedo`, and the composition, mass and mission that
follow from them; and a `rotation_period_h` Gaia supplied, which sizes the
night-side battery (`model_eclipse_power`, on by default) and the opt-in
spin limit. The placeholder classes are AsteroidCatalog's
classification of Gaia's spectra, not ESA's.

ESA asks for this acknowledgement:

> This work has made use of data from the European Space Agency (ESA) mission
> Gaia (https://www.cosmos.esa.int/gaia), processed by the Gaia Data
> Processing and Analysis Consortium (DPAC,
> https://www.cosmos.esa.int/web/gaia/dpac/consortium). Funding for the DPAC
> has been provided by national institutions, in particular the institutions
> participating in the Gaia Multilateral Agreement.

and that both of these be cited:

> Gaia Collaboration, Prusti, T., et al. (2016). The Gaia mission.
> *Astronomy & Astrophysics*, 595, A1.
> https://doi.org/10.1051/0004-6361/201629272

> Gaia Collaboration et al. (2026b). Gaia Data Release 4: content and
> properties.

**Terms: CC BY-NC 3.0 IGO** (`https://www.cosmos.esa.int/web/gaia-users/license`),
with ESA's terms for its space-science archive governing commercial use.
They travel with what is derived from Gaia's values, so a published figure
resting on a Gaia-typed or Gaia-sized body carries them; filter on the two
labels above, or build the catalog with `use_gaia=False` in AsteroidCatalog,
to stay clear of them. AsteroidCatalog's `CITATIONS.md` is the authority
for the fetch details and the DR4 papers still to come.

### Commodity prices and in-space demand

Stage 2's sources left with its rows for
[spacevalue](https://github.com/loggger101/spacevalue) at master v1.59.0, and
that repository's `CITATIONS.md` is their bibliography now: Yahoo Finance (the
recorded COMEX and NYMEX closes), USGS *Mineral Commodity Summaries* 2025 and
2026, the World Bank Pink Sheet, LBMA, Johnson Matthey, McDowell's *Space
Activities in 2025*, Kornuta et al. 2019 and Northrop Grumman 2024. One of them
carries an obligation that reaches this repository: **Johnson Matthey's terms
reserve its price data**, so the iridium and ruthenium rows quote the figure
and the report, and nothing here or there carries a copy.

The fuel-cost proxies (NYMEX heating oil, Henry Hub natural gas) are Yahoo
Finance closes recorded in spacecost's `spacecost/quotes/`.

### Mineral composition

- **The mineral phases** in each taxonomy class (catalog data contract 1.7.0)
  come from AsteroidCatalog's `asteroid_catalog/mineralogy.py`, which cites a
  meteorite analogue per class (Dunn et al. 2010; King et al. 2015; Howard et
  al. 2015; Alexander et al. 2007; Mittlefehldt 2015; Sunshine et al. 2008;
  Rubin et al. 2019; Hiroi et al. 2001). That repository is the authority for
  them and is not restated here.
- **The trace metals of meteoritic Fe-Ni** in the `nickel-iron` yields
  (Scott & Wasson 1975), and the mineral densities, are cited in spacevalue's
  `CITATIONS.md` beside the rows that carry them.

### The model's own sources

The works behind Stage 4's constants, the facts its comments state and the
assumptions MODEL.md names rather than models are in spacemission's
[`CITATIONS.md`](https://github.com/loggger101/spacemission/blob/main/CITATIONS.md),
beside the code that states them, since master v1.105.0.

⚠️  A figure derived from this pipeline is a figure **on a date**: the prices
come from quotes recorded on one day, and every Stage 2 row carries that day
as `catalog_date`. Quote it, and the price release.

### Sources read only by the research probes

Not pipeline inputs, and not cited here: no stage fetches them and none of
them reaches a CSV. They are the external oracles (JPL NHATS and Horizons,
NEODyS, Asterank, the Bus-DeMeo taxonomy) that
[starred-repos' `SECOND-PASS.md`](https://github.com/loggger101/starred-repos/blob/main/SECOND-PASS.md)
measures the model against, and section 1 of
[that repo's `CITATIONS.md`](https://github.com/loggger101/starred-repos/blob/main/CITATIONS.md)
cites them beside the probes that read them.

---

## 2. Data committed to this repository

None. The one dataset that was, the SDSS-based Asteroid Taxonomy V1.1 table
(`sdsstax_ast.tab`, read only by a research probe), moved with the probes to
[starred-repos](https://github.com/loggger101/starred-repos) on 2026-10-20,
and its citation, a condition of use, is section 2 of
[that repo's `CITATIONS.md`](https://github.com/loggger101/starred-repos/blob/main/CITATIONS.md).

---

## 3. Code adapted from other projects

### skyfield, MIT

`orbital.py`'s one function, `elements_to_state`, is adapted from
`skyfield/keplerlib.py`.

```
Copyright (c) 2013-2018 Brandon Rhodes
MIT License
```

What changed: `elements_to_state` is `ele_to_vec` restricted to the elliptical case and re-expressed in terms of the semi-major
axis rather than the semi-latus rectum, because that is the column this catalog
stores.

**Obligation: the copyright notice and the MIT permission notice must travel
with any distribution.** This section satisfies that.

- `https://github.com/skyfielders/python-skyfield`

---

## 4. Algorithms implemented from published papers

An algorithm described in a paper is not a copyrightable expression, so
implementing one from its equations carries no licence obligation. It carries a
citation obligation, which is what this section is.

The Izzo (2015) Lambert solver and the Kepler starter of arXiv:2108.03215 are
not in this repository: they live in starred-repos' `orbital.py`, with
`probe_lambert.py`, their one caller, and section 4 of
[that repo's `CITATIONS.md`](https://github.com/loggger101/starred-repos/blob/main/CITATIONS.md)
cites them.

The works the verification worksheet names, for the relations it uses and the
published figures it sets beside a value, are listed in
[spacesheet's `CITATIONS.md`](https://github.com/loggger101/spacesheet/blob/main/CITATIONS.md).

---

## 5. Repositories audited, and what was taken from each

The survey of 17 repositories, and the licence position for every one of them,
is section 5 of
[starred-repos' `CITATIONS.md`](https://github.com/loggger101/starred-repos/blob/main/CITATIONS.md).
What reached this repository from them is one thing: skyfield's code, adapted
into `orbital.py` and credited in section 3. typpo/spacekit's per-body Kepler
solve is the technique behind the Results page's orbit diagram, but no line of it was
read into this repository.

🚨  **Nothing here is derived from any of the four copyleft projects** the
survey read (julie-dujardin/space-map and nyx-space/nyx, AGPL-3.0;
cuspaceflight/CamPyRoS, GPL-3.0; CelestiaProject/Celestia, GPL-2.0).

---

## 6. Software this pipeline depends on

⚠️  **spacecost** is this project's own, extracted from Stage 3 and MIT licensed; it is pinned to tag `v0.24.0` and carries every launch, propellant, Delta-v, operational and storage row, with the citations for them, since `v0.3.0` the delivery chains Stage 2's prices are built on, and since `v0.14.0` the recorded fuel quotes.

⚠️  **asteroid_catalog** is this project's own too, extracted from Stage 1 and
MIT licensed. It carries the four survey fetchers, the cross-match, the
H-derivation and the Bus-DeMeo composition table, and it is not installed
here: Stage 1 downloads one of its published catalog releases (data, not
code), pinned by `CatalogConfig.catalog_release`. **The upstream citations
travel with it**: its own `CITATIONS.md` carries every survey's endpoint and
citation in full, each release's notes repeat them, and section 1 above is
this repository's statement of what it owes them.

⚠️  **spacevalue** is this project's own as well, extracted from Stage 2 and MIT licensed; it is pinned to tag `v0.10.1` and carries the mineral reference table, the destinations, the in-space utility and demand tables and the recorded metal quotes, with the citations for them, and since calc 1.33.0 Stage 4's cargo valuation (`spacevalue.cargo`), which cites nothing of its own: its prices and yields are the table's. Stage 2 installs one of its published price releases, pinned by `MineralValueConfig.price_release`.

⚠️  **spacemission** is this project's own too, split out of Stage 4 and MIT licensed; it is pinned to tag `v0.1.2` and carries the model, in Python and in Rust, with the works behind its constants and assumptions in its own `CITATIONS.md`.

Runtime, from `requirements.txt`: **requests**, **pandas**, **numpy**,
**tqdm**, **spacecost**, **spacevalue** and **spacemission**. Dashboard, from `requirements-ui.txt`:
**streamlit**.
Exact pins are in `requirements-lock.txt`; do not
restate them here.

---

## 7. Where citations live in the code

This file does not duplicate them. It says where they are.

| what | where its sources are cited |
|---|---|
| launch vehicles, propellants, storage systems, Delta-v segments, operational costs | the `notes` field of each row in the [`spacecost`](https://github.com/loggger101/spacecost) package, with `reference_year` tagging staleness. They left `modules/transportation.py` at master v1.25.0; that repo's `CITATIONS.md` is their bibliography now |
| commodity prices and market depths | per-commodity in [`spacevalue`](https://github.com/loggger101/spacevalue)'s `spacevalue/catalog.py`, since master v1.59.0 |
| taxonomy to composition | `TAXONOMY_COMPOSITION` in `asteroid_catalog/taxonomy.py`; Stage 1 installs the copy each catalog release was built with, as `catalog_taxonomy.json` |
| the delivery LEG CHAINS and the downleg (tug and lander dry-mass fractions, the Mars entry survival fraction) | `spacecost/delivery.py`, since master v1.30.0; spacevalue reads them and `modules/mineral_value.py` re-exports them, and neither cites anything itself |
| delivery architectures and utility factors | spacevalue (utility) and spacemission's `calc.py` (architectures); these are **engineering judgements**, not measurements, and MODEL.md says so |

⚠️  **The utility factors are the softest assumption in the pipeline** and have
no citation because there is nothing to cite. They are a dial (MODEL.md,
[What a kilogram is worth](https://github.com/loggger101/spacemission/blob/main/MODEL.md#what-a-kilogram-is-worth)); this note is
here so that nobody reads the gap in this file as an oversight. The
verification worksheet sets the nearest published work beside each one, as it
does for every value no work gives; spacesheet's `published.csv` holds those
lines, and its `CITATIONS.md` the works.

---

## 8. Citing this pipeline

There is no published paper. The code is MIT ([`LICENSE`](LICENSE)); the
data it fetches and the code adapted into it are licensed as sections 1 to 3
say.

If a result from it is quoted, the reproducible identifiers are the
`pipeline_version` and `catalog_date` stamped into every output CSV, plus the
git commit, which Stage 4 writes to `profitability_catalog.manifest.json`
beside its CSV (and the UI to `ui_run_config.json`). A number without those is not reproducible, which is the point
[`versions.md`](versions.md) exists to make.
