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
in `modules/*.py` for the rest), and that row stays the authority for the
number. What lives here is the bibliographic reference, the licence, and the
attribution obligation.

| you want | read |
|---|---|
| which number came from where | the `notes` field on the row: spacecost's or spacevalue's tables, or `modules/*.py` |
| how to cite a source, or what it obliges | **this file** |
| what the pipeline currently answers | [`README.md`](README.md) |
| what the model does with a number | [`MODEL.md`](MODEL.md) |
| what a number used to be | [`versions.md`](versions.md) |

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
from THIS pipeline owes them. The commodity prices below are fetched by
Stages 2 and 3 at run time. None is vendored.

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

### Assumptions named rather than modelled

Cited in MODEL.md's [What the model does not capture](MODEL.md#what-the-model-does-not-capture)
to say what a held-fixed assumption ignores; neither reaches a value.

- **Terzi, F. & Nicoli, F. (2026)**, *From Sputnik to Starship: Estimating the
  experience curve of space launch technology*, PNAS Nexus,
  doi:10.1093/pnasnexus/pgag217: the launch-cost experience curve beside the
  flat launch prices (General_Research rc-025).
- **Metzger, P. T., Zacny, K. & Morrison, P. (2020)**, *Thermal Extraction of
  Volatiles from Lunar and Asteroid Regolith in Axisymmetric Crank-Nicolson
  Modeling*, J. Aerospace Engineering, doi:10.1061/(ASCE)AS.1943-5525.0001165:
  the drill's cool-down time the dig clock does not carry (General_Research
  rc-029).

⚠️  A figure derived from this pipeline is a figure **on a date**: the prices
come from quotes recorded on one day, and every Stage 2 row carries that day
as `catalog_date`. Quote it, and the price release.

### Facts the comments state

Cited in code comments, or in MODEL.md, beside a value they explain; none
reaches a value. The rc- numbers are General_Research revision candidates.

- **NASA Office of Inspector General (2023)**, *NASA's Management of Its
  Radioisotope Power Systems Program*, IG-23-010,
  <https://oig.nasa.gov/docs/IG-23-010.pdf>: DOE's Pu-238 production goal and
  its shortfall (p27) and an MMRTG's fuel load (Table 1, p13), the reasons
  calc gives for `rtg_max_power_w` (General_Research rc-120).
- **Tiesinga, E., Mohr, P. J., Newell, D. B. & Taylor, B. N. (2021)**,
  *CODATA recommended values of the fundamental physical constants: 2018*,
  Rev. Mod. Phys. 93(2), 025010,
  <https://doi.org/10.1103/RevModPhys.93.025010>, Table XXX: G =
  6.67430(15) x 10^-11 m^3 kg^-1 s^-2, calc's `_G_SI` in the spin-limit
  calculation (General_Research rc-850).
- **Keszthelyi, L. P., Hagerty, J., Bowers, A., Ellefsen, K. J., King, T.,
  Ridley, I., Trilling, D., Moskovitz, N. & Grundy, W. (2017)**,
  *Feasibility study for the quantitative assessment of mineral resources in
  asteroids*, U.S. Geological Survey Open-File Report 2017-1041, 28 p.,
  <https://doi.org/10.3133/ofr20171041>: Earth resource-assessment methods
  tried on asteroids, a feasibility study that by its own account does not
  include a complete analysis of uncertainty (p. 1). Cited beside
  `max_mining_fraction`'s 1.0 no-depletion ceiling as method context, not a
  recoverable fraction (General_Research rc-851; the ceiling's reading is
  rc-491).
- **NASA NSSDCA, *Mars Fact Sheet***,
  <https://nssdc.gsfc.nasa.gov/planetary/factsheet/marsfact.html>: the CO2 and
  N2 fractions and surface pressure behind `mars_surface`'s utility comments,
  which moved to spacevalue with them (General_Research rc-165).
- **Kabemba, Mutombo & Waters (2025)**, *A Predictive Geometallurgical
  Framework for Flotation Kinetics in Complex Platinum Group Metal Orebodies*,
  Minerals 15:701, doi:10.3390/min15070701; and **Liddell, Adams, Smith &
  Muller (2019)**, *Kell hydrometallurgical extraction of precious and base
  metals from flotation concentrates*, J. SAIMM: terrestrial flotation recovery
  and refinery extraction beside `beneficiation_recovery` (rc-122).
- **Bogmans, Pescatori, Petrella, Prifti & Stuermer (2024)**, *The Power of
  Prices: How Fast Do Commodity Markets Adjust to Shocks?*, IMF Working Paper
  2024/077, doi:10.5089/9798400271953.001.A001: measured metal demand
  elasticities beside `demand_elasticity` (rc-123).
- **Whitley, S. & Shinn, S. (2012)**, *The Economics of NASA Mission Cost
  Reserves*, IEEE Aerospace Conference, NTRS 20120002314; and **National
  Research Council (2010)**, *Controlling Cost Growth of NASA Earth and Space
  Science Missions*: reserve consumption and cost growth beside
  `contingency_fraction` (rc-124).
- **Chen, G. & McLennan, D. D. (2004)**, *A Study of Learning Curve Impact on
  Three Identical Small Spacecraft*, NTRS 20040035806: the one measured
  spacecraft learning case beside `learning_curve_rate` (rc-127).
- **Sowers, G. (2020)**, *Thermal Mining of Ices on Cold Solar System Bodies*,
  NIAC Phase I final report; **Schuler, Nick, Leucht, Langton & Smith (2022)**,
  *ISRU Pilot Excavator: Bucket Drum Scaling Experimental Results*, ASCE Earth
  and Space; and **Giel et al. (2025)**, *Design and Development of a Modular
  Bucket Drum Excavator for Lunar ISRU*, arXiv:2511.00492: plant and tool
  throughputs beside `mining_rate_kg_per_day_per_kg_rig` (rc-136).
- **NASA Office of Inspector General (2018)**, *Audit of Commercial Resupply
  Services to the International Space Station*, IG-18-016; and **Motiwala,
  Mathias & Mattenberger (2014)**, *Conceptual Launch Vehicle and Spacecraft
  Design for Risk Assessment*, NTRS 20150000182: cargo-vehicle upmass and
  stage structural fractions beside `return_structure_frac_of_payload`
  (rc-137).
- **Sjauw, McGuire & Freeh (2016)**, *Mission Design Considerations for Mars
  Cargo of the Human Spaceflight Architecture Team's Evolvable Mars Campaign*,
  AIAA, NTRS 20160010261: a solar-electric cargo stage's Earth-Mars trip time
  beside `ep_target_thrust_yr` (rc-138).
- **Northrop Grumman (2016)**, *Propulsion Products Catalog* (OSR No.
  16-S-1432), STAR 48B pages: the motor-case fraction MODEL.md's tankage table
  holds the APCP class against (rc-179).
- **Petit, G. & Luzum, B. (eds.) (2010)**, *IERS Conventions (2010)*, IERS
  Technical Note 36, Table 1.1: Earth's equatorial radius; and NASA's SLS
  capability tables, whose "typical" LEO is a 200 km circle: `R_LEO_KM`
  (rc-356).
- **Mueller, Smith, Schuler et al. (2016)**, *Design of an Excavation Robot:
  RASSOR 2.0*, ASCE Earth & Space, NTRS
  20210011366: a 66 kg excavator's daily regolith beside `mining_hardware_kg`
  (rc-370).
- **Cohen et al. (2013)**, *Robotic Asteroid Prospector*, NASA NIAC Phase I
  final report, p. 65: 1-5 year mission capability beside
  `max_mining_duration_yr` and `max_mission_duration_yr` (rc-371, rc-412).
- **Antreasian et al. (2021)**, *OSIRIS-REx Proximity Operations and
  Navigation Performance at (101955) Bennu*, NTRS 20210025471: over 2 years of
  proximity operations beside `station_keeping_floor_yr` (rc-372).
- **Bierhaus et al. (2018)**, *The OSIRIS-REx Spacecraft and the
  Touch-and-Go Sample Acquisition Mechanism*, Space Sci. Rev. 214:107: ~880 kg
  dry beside `return_vehicle_dry_kg` (rc-376).
- **Marciniak et al. (2015)**, *Against the biases in spins and shapes of
  asteroids*, Planet. Space Sci. 118:256, Table 1: an LCDB rotation-period median beside
  `default_rotation_period_h` (rc-382).
- **NASA/JPL NHATS**: the best round-trip delta-v beside the per-leg floors in
  `asteroid_dv_options` (rc-387).
- **Sibanye-Stillwater (2026)**, Rustenburg technical report summary, Table
  57: concentrator feed and concentrate tonnages beside
  `max_concentration_ratio` (rc-388).
- **Fincannon, J. (2007)**, *Lunar South Pole Illumination: Review,
  Reassessment, and Power System Implications*, NASA/TM-2007-215025: storage
  hours beside `max_dark_period_h` (rc-411).
- **Terzi & Nicoli (2026)**, *From Sputnik to Starship*, PNAS Nexus: launch-cost
  experience curves beside `learning_curve_rate` (rc-385). RASSOR 2.0, above,
  also sits beside `mining_rate_kg_per_day_per_kg_rig` (rc-309), and NHATS
  beside `asteroid_mission_duration_yr` (rc-354).
- **NASA Office of Safety and Mission Assurance (2021)**, *Process for
  Limiting Orbital Debris*, NASA-STD-8719.14C, sec. 3.2, p. 13,
  <https://www.nasa.gov/wp-content/uploads/2023/02/nasa-std-871914c.pdf>: the
  35,786 km nominal altitude of a circular GEO which, over IERS 2010's
  equatorial radius above, gives `R_GEO_KM` (rc-600). IERS 2010's Table 1.1
  also gives the J2000.0 obliquity, 84,381.406 arcsec, behind the 23.44 deg
  in `_COS_ECLIPTIC_TILT` (rc-601).
- **Bollman, Clarke, Feitis & Roth (1966)**, *Design Parameters for Ballistic
  Interplanetary Trajectories, Part II*, JPL Technical Report 32-77
  (NASA-CR-70154), Table 2-1, p. 12, NTRS 19660007302,
  <https://ntrs.nasa.gov/citations/19660007302>: the 1950.0-epoch mean
  element 1.523679 AU, `A_MARS_AU`; NASA's Mars Fact Sheet, above, gives the
  J2000 value 1.52366231 AU (rc-603).
- **JPL Solar System Dynamics**, *Planetary Satellite Physical Parameters*,
  <https://ssd.jpl.nasa.gov/sats/phys_par/>: Mars GM 42,828.37362 km³/s²
  (MAR097), `MU_MARS_KM3_S2` to two decimals; and *Astrodynamic Parameters*,
  <https://ssd.jpl.nasa.gov/astro_par.html>, whose DE440 Mars-system GM,
  42,828.375816, would round to .38 (rc-654).
- **NASA (2009)**, *Human Exploration of Mars Design Reference Architecture
  5.0*, NASA SP-2009-566, printed p. 22,
  <https://www.nasa.gov/pdf/373665main_NASA-SP-2009-566.pdf>: the 250 km x
  33,793 km 1-sol orbit, over the Mars Fact Sheet's 3,396.2 km equatorial
  radius, behind `R_MARS_1SOL_PERIAPSIS_KM` and `R_MARS_1SOL_APOAPSIS_KM`
  (rc-693).
- **Orloff, R. W. (2000)**, *Apollo by the Numbers: A Statistical Reference*,
  NASA SP-2000-4029, NTRS 20010008244,
  <https://ntrs.nasa.gov/citations/20010008244>: the 2,050 m/s powered descent
  Apollo 15-17 flew, in `DV_NRHO_TO_LUNAR_SURFACE_KM_S` and the worksheet's
  Apollo descent note (rc-786).
- **Kleinhenz, J. & Paz, A. (2017)**, *An ISRU Propellant Production System
  for a Fully Fueled Mars Ascent Vehicle*, AIAA 2017-0423, 10th Symposium on
  Space Resource Utilization, <https://doi.org/10.2514/6.2017-0423>; NTRS
  20170005179 hosts it as *An ISRU Propellant Production System to Fully Fuel
  a Mars Ascent Vehicle*: the 1.7 t, 35-52 kW Mars CH4/O2 plant calc cites as
  scale context beside the carbon-reduction process. It gives no
  carbon-reduction yield, which calc says has no source (rc-784).

---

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

### Textbook relations the verification worksheet cites

`campaign/verification_sheet.py` prints the source of a step whose relation
is a published one beside the equation, in its backing part and in full in
its references part, which it reads from this list (its `RELATIONS` register
names each work by surnames and year, derived from the entry here; a name
this list does not give is refused). Where a relation has an originating
paper it is listed with the textbook a reader would check the form against.
Every other step is the model's own arithmetic on cited inputs, and nothing
here covers it.

> Tsiolkovsky, K. E. (1903). Issledovanie mirovykh prostranstv reaktivnymi
> priborami [The exploration of cosmic space by means of reaction devices].
> *Nauchnoe Obozrenie* (Scientific Review), no. 5. The rocket equation,
> first published.

> Hohmann, W. (1925). *Die Erreichbarkeit der Himmelskörper*. Munich: R.
> Oldenbourg. English translation, *The Attainability of Heavenly Bodies*,
> NASA TT F-44 (1960). The transfer ellipse tangent to both orbits.

> Kepler, J. (1619). *Harmonices Mundi*, book V, chapter 3. Linz: Johann
> Planck. The third law: the square of a period is as the cube of the mean
> distance.

> Goebel, D. M. and Katz, I. (2008). *Fundamentals of Electric Propulsion:
> Ion and Hall Thrusters*. JPL Space Science and Technology Series. Wiley.
> The jet power of an electric thruster, the mass flow times the square of
> the exhaust velocity over twice the efficiency.

> Wertz, J. R., Everett, D. F. and Puschell, J. J. (eds.) (2011). *Space
> Mission Engineering: The New SMAD*. Space Technology Library 28. Hawthorne,
> CA: Microcosm Press. A solar array's output falling as the inverse square
> of its distance from the Sun.

> Sutton, G. P. and Biblarz, O. (2017). *Rocket Propulsion Elements*, 9th
> ed. Wiley. The rocket equation, exhaust velocity, thrust and jet power.

> Vallado, D. A. (2013). *Fundamentals of Astrodynamics and Applications*,
> 4th ed. Microcosm Press. Vis-viva, the apsides of an ellipse, circular and
> escape speed, the combined plane change, Kepler's third law and the
> synodic period.

> Fowler, J. W. and Chillemi, J. R. (1992). IRAS asteroid data processing.
> In Tedesco, E. F. et al., *The IRAS Minor Planet Survey*, Phillips
> Laboratory technical report PL-TR-92-2049. Diameter from absolute
> magnitude and albedo.

> Wright, T. P. (1936). Factors affecting the cost of airplanes. *Journal of
> the Aeronautical Sciences* 3(4), 122-128. The learning curve: each doubling
> of units built costs a fixed fraction of the last.

Three of the derivation's own constants (`campaign/worked_calculation.py`)
are cited on the worksheet to the documents below; each agrees with the
constant to the figures it publishes.

> Petit, G. and Luzum, B. (eds.) (2010). *IERS Conventions (2010)*, IERS
> Technical Note 36, Table 1.1. Earth's gravitational parameter, `MU_EARTH`.

> NASA NSSDCA, *Earth Fact Sheet* and *Moon Fact Sheet*,
> <https://nssdc.gsfc.nasa.gov/planetary/factsheet/>. Earth's mean orbital
> velocity, `V_EARTH`; Earth's semi-major axis, the 1 au every Earth-system
> destination's launch windows are phased against (`window_phasing_au` in
> calc's `DELIVERY_ARCHITECTURES`); and the Moon's semi-major axis, `R_MOON`.

`DV_NRHO` is not cited here: it restates spacecost's delta-v row
`TLI → NRHO insertion`, whose notes carry its source, and the worksheet quotes
that row.

---

## 5. Repositories audited, and what was taken from each

The survey of 17 repositories, and the licence position for every one of them,
is section 5 of
[starred-repos' `CITATIONS.md`](https://github.com/loggger101/starred-repos/blob/main/CITATIONS.md).
What reached this repository from them is one thing: skyfield's code, adapted
into `orbital.py` and credited in section 3. typpo/spacekit's per-body Kepler
solve is the technique behind `ui.py`'s orbit diagram, but no line of it was
read into this repository.

🚨  **Nothing here is derived from any of the four copyleft projects** the
survey read (julie-dujardin/space-map and nyx-space/nyx, AGPL-3.0;
cuspaceflight/CamPyRoS, GPL-3.0; CelestiaProject/Celestia, GPL-2.0).

---

## 6. Software this pipeline depends on

⚠️  **spacecost** is this project's own, extracted from Stage 3 and MIT licensed; it is pinned to tag `v0.23.0` and carries every launch, propellant, Delta-v, operational and storage row, with the citations for them, since `v0.3.0` the delivery chains Stage 2's prices are built on, and since `v0.14.0` the recorded fuel quotes.

⚠️  **asteroid_catalog** is this project's own too, extracted from Stage 1 and
MIT licensed. It carries the four survey fetchers, the cross-match, the
H-derivation and the Bus-DeMeo composition table, and it is not installed
here: Stage 1 downloads one of its published catalog releases (data, not
code), pinned by `CatalogConfig.catalog_release`. **The upstream citations
travel with it**: its own `CITATIONS.md` carries every survey's endpoint and
citation in full, each release's notes repeat them, and section 1 above is
this repository's statement of what it owes them.

⚠️  **spacevalue** is this project's own as well, extracted from Stage 2 and MIT licensed; it is pinned to tag `v0.9.0` and carries the mineral reference table, the destinations, the in-space utility and demand tables and the recorded metal quotes, with the citations for them, and since calc 1.33.0 Stage 4's cargo valuation (`spacevalue.cargo`), which cites nothing of its own: its prices and yields are the table's. Stage 2 installs one of its published price releases, pinned by `MineralValueConfig.price_release`.

Runtime, from `requirements.txt`: **requests**, **pandas**, **numpy**,
**tqdm**, **spacecost** and **spacevalue**. Dashboard, from `requirements-ui.txt`:
**streamlit**. Campaign tooling: **quietqueue**, from `requirements-campaign.txt`,
and **psutil**, from `requirements-lock.txt` only.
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
| delivery architectures and utility factors | spacevalue (utility) and `modules/calc.py` (architectures); these are **engineering judgements**, not measurements, and MODEL.md says so |

⚠️  **The utility factors are the softest assumption in the pipeline** and have
no citation because there is nothing to cite. They are a dial (MODEL.md,
[What a kilogram is worth](MODEL.md#what-a-kilogram-is-worth)); this note is
here so that nobody reads the gap in this file as an oversight.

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
