# -*- coding: utf-8 -*-
"""calc, Module 4 of the Asteroid Profitability Pipeline.

Reads the catalogs produced by Modules 1-3 and computes, for every asteroid:

    1.  How much of each mineral category is present  (Module 1 × mass)
    2.  Gross value of the returned material           (Module 2 × yields)
    3.  Round-trip mission cost                        (Module 3 + rocket eq.)
    4.  Net profit, ROI, and $/kg-returned-cost        (the headline number)

Step 2 (what a hold is worth: phases, refinery, market ceilings, the payload
knapsack) is `spacevalue.cargo` since calc 1.33.0; see CARGO VALUATION below.

The mission model is a return-sample architecture, UNCREWED throughout; 
the spacecraft is an autonomous mining platform with no life-support, no
crew habitat, and no human in the loop past LEO injection:

    Earth launch  →  LEO  →  outbound burn  →  asteroid rendezvous
        →  autonomous station-keeping + mining
        →  return burn  →  Earth re-entry  (sample-return capsule)

Mass cascade (no ISRU, default conservative):
        m_dry_return + m_payload_returned + m_tps
                     ← landed on Earth (aerocapture-ablated TPS already lost)
        × (R_ret = exp(Δv_ret / Isp·g₀))
        = mass on departure from asteroid
              + m_hardware (stays at asteroid)
                     ← arrived at asteroid
        × (R_out = exp(Δv_out / Isp·g₀))
        = m_launch lifted to LEO

The heat shield mass `m_tps = tps_frac × (m_payload + m_dry_return)` is
fully accounted for in the cascade (v1.3.2+): it is hauled outbound as
dead mass AND must be pushed back through the return burn even though it
ablates during entry.  This is a significant accuracy fix, omitting it
overstates max payload by ~30%.

`m_payload_returned` is solved closed-form against the vehicle's
payload-to-LEO capacity (s = 1 + tps_frac):
    m_payload_returned_max =
        (M_LEO / R_out − m_hardware − m_dry_return · s · R_ret) / (s · R_ret − 1)

Cost line-items (all from Module 3's reference tables; no values are
re-introduced here):
    launch + outbound prop + return prop + mining hardware recurring
    + mission ops × mission_duration_yr  + heat shield (if aerocapture)
    + sample recovery + 3rd-party liability + launch insurance %
      (both premiums OFF by default since v1.20.0; see charge_insurance)
    + spacecraft bus NRE / N_missions_amortization
    + autonomous mining control & AI NRE / N_missions_amortization
    × (1 + contingency_fraction)
    × (1 + WACC)^mission_duration_yr      ← time-value of money, and OFF by
      default since v1.22.0; see apply_wacc_compounding

Note: there is NO crew cost line in this cascade; every mission is
modelled as uncrewed/autonomous (Module 3 v1.2.4+ removed the legacy
'Crew' line item and replaced it with the autonomous-control NRE).

Pipeline flow:
    Load 3 upstream catalogs  →  integrity check  →  per-asteroid bulk price
        →  rocket-eq solve max payload  →  cost cascade  →  profit + rank
        →  CSV export
"""

# ─────────────────────────────────────────────────────────────────────────────
# INSTALLATION
# ─────────────────────────────────────────────────────────────────────────────
try:
    from . import _runtime
except ImportError:                 # run as a script: modules/ is on sys.path
    import _runtime

_REQUIRED_PKGS = ["pandas", "numpy", "spacevalue"]
_runtime.install(_REQUIRED_PKGS)


# ─────────────────────────────────────────────────────────────────────────────
# IMPORTS & CONFIGURATION
# ─────────────────────────────────────────────────────────────────────────────
import ast
import contextlib
import functools
import json
import math
import multiprocessing as mp
import os
import struct
import sys
import warnings
from dataclasses import dataclass
from datetime import datetime
from typing import (Any, Callable, Dict, Iterator, List, Mapping, NamedTuple, Optional,
                    Tuple, Union)

import numpy as np
import pandas as pd

# A row of one of the upstream catalogs.  The hot path converts these to plain
# dicts (see _row_to_dict); everything that reads one uses only `.get(key)` and
# `[key]`, which a dict and a Series serve identically.
Row = Mapping[str, Any]

for _cat in (DeprecationWarning, FutureWarning, UserWarning):
    warnings.filterwarnings("ignore", category=_cat)

pd.set_option("display.max_columns", None)
pd.set_option("display.float_format", "{:.4g}".format)


# Physical constants
G0_M_S2 = 9.806_65    # standard gravity (matches Module 3)


# ═════════════════════════════════════════════════════════════════════════════
# ║                                                                           ║
# ║   ★  USER SETTINGS, EDIT THESE TO TUNE THE PIPELINE  ★                  ║
# ║                                                                           ║
# ═════════════════════════════════════════════════════════════════════════════
@dataclass
class CalcConfig:
    """User-editable configuration for the profitability calculator."""

    # ─── INPUTS  (where Modules 1-3 wrote their catalogs) ────────────────────
    input_dir:                str = _runtime.DEFAULT_OUTPUT_DIR
    asteroid_catalog_file:    str = "asteroid_catalog.csv"
    mineral_catalog_file:     str = "mineral_value_catalog.csv"
    transportation_subdir:    str = "transportation"
    # Inside transportation_subdir:
    launch_vehicles_file:     str = "launch_vehicles.csv"
    propellants_file:         str = "propellants.csv"
    delta_v_segments_file:    str = "delta_v_segments.csv"
    operational_costs_file:   str = "operational_costs.csv"

    # ─── OUTPUT ──────────────────────────────────────────────────────────────
    output_dir:               str = _runtime.DEFAULT_OUTPUT_DIR
    output_filename:          str = "profitability_catalog.csv"

    # ─── MISSION HARDWARE (kg) ───────────────────────────────────────────────
    # `m_hardware`     - mining rig + comms + structure that stays at asteroid
    # `m_dry_return`   - return vehicle dry mass (TPS frame + chute + structure,
    #                    NOT the ablative TPS itself which scales with payload)
    # 2,000 kg is an engineering scenario with no published mass budget behind
    # it.  For scale, NASA's RASSOR 2.0 lunar excavator is 66 kg and digs at
    # least 2.7 t of regolith a day (Mueller et al., NTRS 20210011366), a
    # surface robot with no anchoring or mission systems (GR rc-370).
    mining_hardware_kg:        float = 2_000

    # A FLOOR, not the whole return dry mass: `return_structure_frac_of_payload`
    # adds 15% of the haul on top of it.  Flat 500 kg gave 250:1
    # payload-to-structure against ~1.2:1 to 1.4:1 for Cygnus's cargo module
    # alone (GR rc-423), and nothing else bounded returned mass.  The floor is an
    # engineering scenario.  OSIRIS-REx, a whole sample-return spacecraft, was
    # ~880 kg dry (Bierhaus et al. 2018, Space Sci. Rev. 214:107): a different
    # scope, not a lower bound (GR rc-376).
    return_vehicle_dry_kg:     float = 500

    # ─── RETURN VEHICLE SCALES WITH ITS CARGO  (v1.10.0) ─────────────────────
    # `return_vehicle_dry_kg` was the WHOLE dry mass of the return vehicle, a
    # flat 500 kg however much it carried.  Since the payload is solved for
    # rather than specified, that let the cascade load 125 tonnes of ore into a
    # 500 kg can, a payload-to-structure ratio of 250:1, where a real cargo
    # module runs nearer 1:1.  Nothing caught it because the only
    # other check on returned mass was the launch vehicle's fairing VOLUME,
    # which a dense metal payload never fills.
    #
    # So the 500 kg becomes a floor, the irreducible avionics, comms, beacon
    # and separation hardware, and a structural fraction of the payload is
    # added on top: tankage, primary structure, cargo restraint, the parachute
    # or the berthing mechanism.  0.15 is deliberately at the light end of the
    # real range because the ablative TPS is already carried separately by
    # `heat_shield_frac_of_payload`, and because a purpose-built ore carrier
    # should beat a crew-rated capsule.  Heritage for the range: NASA OIG puts
    # Cygnus's upmass at 3,754 kg a mission and Dream Chaser's at 5,500, with
    # Dragon 2 returning 2,507 kg and disposing of 800 kg in its trunk
    # (IG-18-016, p18).  Orbital's own figures give Cygnus's cargo module
    # (PCM) alone 1,677 kg dry for 2,000 kg of payload (standard) and 1,995
    # kg for 2,700 kg (enhanced), structure 0.84 and 0.74 of payload
    # (Culbertson, Commercial Cargo Operations for the ISS, slide 4; GR
    # rc-423).  They give no whole-vehicle dry mass, so the unsourced
    # ~1,500 kg and 0.40 once quoted here are gone, and 0.15 stays an
    # engineering estimate for a light, unpressurised ore carrier with no
    # like-for-like benchmark.  OSIRIS-REx's SRC is far worse again at
    # sample scale.  Launch-vehicle STAGES, a different ratio (structure over
    # stage), run 0.038-0.45 historically (Motiwala, Mathias & Mattenberger
    # 2014, NTRS 20150000182).
    #
    # The most sensitive of the unsourced inputs: at Cygnus's 0.74 to 0.84 the
    # best mission costs 2.2 to 4.1 times as much for what it earns, by
    # destination (MODEL.md, "Three values kept far from the nearest published
    # figure").
    #
    # Set to 0.0 to restore the pre-v1.10.0 fixed-mass behaviour.  Note that
    # doing so also restores an unbounded payload when ISRU is on and the
    # return is propulsive: with no payload-scaling term anywhere in the
    # cascade, nothing but the volume cap limits the haul.
    return_structure_frac_of_payload: float = 0.15

    # ─── MINING MODEL ────────────────────────────────────────────────────────
    # The share of a body one mission may remove.  1.0 means the whole thing
    # is on the table; the mission is then bounded by what the rig can dig in
    # the time (`mining_rate_kg_per_day_per_kg_rig` x
    # `max_mining_duration_yr`), by the return capsule's volume cap, and by
    # the rocket equation, which is where the real limits live.
    #
    # v1.23.0 raised this from 0.05.  The 5% was a stated conservatism about a
    # first mission to a large body and was never derived from anything; what
    # it did on a real population was act as an accidental PAYLOAD SIZING
    # LEVER, because the haul is DERIVED from whichever constraint binds
    # rather than searched.  On the 400-row raw cislunar cell it bound on 3 of
    # 155 bodies, and on the cell winner (2017 KJ5) it clamped the haul to
    # 117,406 kg, which prices better than the 97,875 kg the mass budget
    # chooses unclamped -- so the cap was improving the headline by forcing a
    # smaller mission, for no physical reason.  Swept on that body: 27.39x at
    # 0.01, 16.10x at 0.02, 9.75x at 0.05, then a flat 10.25x from 0.08 up,
    # the plateau being where the cap stops binding at all.
    #
    # Set it below 1.0 to restore a depletion limit.  A value low enough to
    # bind is a value that SIZES the mission, which is the thing this default
    # stops it doing silently.
    #
    # 1.0 is a no-depletion CEILING for the mission model, not a claim about
    # recoverable reserves: total body mass is not a reserve, and no study
    # gives a one-mission extraction fraction (USGS OFR 2017-1041 adapts
    # resource-assessment methods to asteroids and calls itself a
    # feasibility study; GR rc-491).  `model_body_resource_budget` bounds
    # the eligible resource mass separately.
    max_mining_fraction:       float = 1.0

    # ─── MINING THROUGHPUT  (v1.4.0) ─────────────────────────────────────────
    # Before v1.4.0 the rig could extract any mass instantly: mission duration
    # came only from Δv plus a flat 0.5 yr of station-keeping, whether the
    # mission returned 33 kg or 50 tonnes.  Nothing anywhere connected how
    # much you mined to how long it took.
    #
    # `mining_rate_kg_per_day_per_kg_rig` scales extraction with the rig you
    # actually brought.  0.10 means a 2,000 kg rig moves 200 kg/day of
    # regolith.  There is no flight heritage for sustained asteroid mining, so
    # this is an engineering assumption, not a measurement; it sits here as a
    # single obvious dial rather than being buried as an implicit infinity.
    # For scale, OSIRIS-REx's TAGSAM collected ~122 g in a touch-and-go; a
    # continuous rig is a different machine entirely.  Plant-scale figures,
    # none of which pins the dial: a NIAC thermal-mining design makes 42.0 kg
    # of propellant a year per kg of plant (0.115 kg/day/kg) against 2.3
    # (0.0063) for NASA Langley's excavation-based lunar plant (Sowers 2020,
    # NIAC Phase I report, p88); NASA's IPEx is a 30 kg-class excavator built
    # to move 10,000 kg of regolith (Schuler et al. 2022); a 4.8 kg bucket-drum
    # tool dug 172-778 kg/h in sandbox tests (Giel et al. 2025, arXiv
    # 2511.00492).  They count product, or a tool rather than a whole rig, so
    # they bracket the order of magnitude rather than set it.  The highest
    # whole-system figure is RASSOR 2.0: a 66 kg lunar excavator designed for
    # at least 2.7 t a day, 40.9 kg/day/kg and ~409x this dial (Mueller et al.,
    # NTRS 20210011366), in loose regolith at lunar gravity, a design rather
    # than a flown rate.  0.10 stays under review (GR rc-309).
    mining_rate_kg_per_day_per_kg_rig: float = 0.10
    # Hard ceiling on time spent at the asteroid.  Binds the payload: you can
    # only return what you can dig in this long.  Also keeps ops cost and WACC
    # from compounding over an implausible stay.  An engineering scenario:
    # NASA's Robotic Asteroid Prospector asks for a spacecraft good for 1-5
    # year WHOLE missions (Cohen et al. 2013, NIAC Phase I, p. 65), and states
    # no stay (GR rc-371).
    max_mining_duration_yr:            float = 3.0
    # Floor on time at the asteroid regardless of how little is mined:
    # approach, characterisation, proximity ops, departure phasing.  An
    # engineering floor, not a measured minimum: OSIRIS-REx's proximity
    # operations at Bennu ran Dec 2018 to May 2021, over 2 years, for a sample
    # (Antreasian et al., NTRS 20210025471) (GR rc-372).
    station_keeping_floor_yr:          float = 0.25

    # ─── BENEFICIATION  (v1.5.0) ─────────────────────────────────────────────
    # Terrestrial mines do not ship ore, they ship CONCENTRATE.  Without this
    # the pipeline flies home run-of-mine regolith at bulk grade, which throws
    # away the only lever that does not require a bigger rocket: the rig can
    # dig far more than the rocket can carry (219,150 kg against ~3,300 kg on
    # a default run), and all of that surplus capacity was modelled as idle.
    #
    # With beneficiation on, the rig processes everything it can dig inside
    # `max_mining_duration_yr`, rejects the gangue, and loads only concentrate.
    # Value is then bounded from both sides, which is what keeps it honest:
    #   • by CONTENT   - you cannot recover more than what you processed,
    #                    times the recovery efficiency
    #   • by PURITY    - you cannot make a concentrate richer than the best
    #                    single phase actually present in the body
    #
    # Concentration is not free.  It costs energy (see the two Module 3 energy
    # rows), the energy costs a power plant, the power plant costs mass, and
    # the mass comes straight out of the payload budget through the same
    # rocket equation.  Module 4 solves that feedback rather than ignoring it.
    #
    # ⚠️  DEFAULT TRUE as of v1.17.0, and unlike the flag below this one is
    # safe to flip on a weak-dominance argument rather than on a measurement:
    # `evaluate_combo` always also prices NOT concentrating (via
    # `beneficiate=False`, which is not the same as ratio 1.0; see the
    # concentration search), so turning this on can only widen the option set.
    # A correctly-implemented search cannot get worse for that, which is the
    # never-worse invariant this project checks after every release.
    #
    # Checked anyway, on the full catalog at cislunar (2026-08-11, calc
    # 1.16.0): 650,921 pairs, max benef/raw 1.000000, ZERO exceptions, and
    # 102,765 bodies (15.79%) declining to concentrate at exactly 1.0, the
    # documented signature, never worse and equal wherever it declines.
    #
    # What it costs is TIME, and that is the only reason it was ever off.  The
    # ratio is NOT typed here, and this comment quoted a stale one for two
    # releases while claiming it came from the dict: it read 4.67x (calc
    # 1.17.7) against a banner deriving 3.42x and then 8.11x.  The current
    # figure is whatever MEASURED_CELL_SECONDS below divides to, the run
    # banner prints it per configuration, and it has ranged from 7.1x (calc
    # 1.16.0) through 4.67x to the cells measured now.  Re-measure there and
    # every banner that quotes it moves with it.
    # Set False for the raw cell (26.7863x), which is what most of the older
    # tables in versions.md were measured at.
    use_beneficiation:         bool  = True

    # Sell the body as the MINERALS it is made of (v1.24.0), read from Module
    # 1's `comp_phases` column (catalog data contract 1.7.0), instead of as
    # four coarse fractions.  An S-type then carries olivine, two pyroxenes,
    # plagioclase, troilite and chromite rather than one "silicates" row; a
    # C-type its phyllosilicates, magnetite, sulfide and carbonate; an
    # outer-belt body CO2 and ammonia ice as well as water.  Each phase is
    # worth the better of selling it as it is and refining it into its Stage 2
    # yields, and the knapsack can load, and beneficiation concentrate, each one
    # separately.  The four coarse columns are unchanged and the phases add
    # back to them.  False drops the column at load, which is the pre-1.24.0
    # model exactly; a catalog older than contract 1.7.0 has no column and
    # runs that model whatever this says.  It needs Stage 2 at mineral_value
    # 1.11.0 or later, which prices the new phases: an older one is refused.
    model_mineral_phases:      bool  = True

    # Read the DETAILED phases (v1.26.0): Module 1's `comp_phases_detailed`
    # (catalog data contract 1.8.0) instead of `comp_phases`.  The metal stops
    # being one "nickel-iron" and becomes the kamacite, taenite, tetrataenite
    # and cohenite a class actually holds, so an S-type's Ni-rich chondrite
    # metal carries more nickel and platinum per kg than an M-type's; the
    # sulfide stops being one "troilite" and becomes pyrrhotite and
    # pentlandite (a C-type's nickel), or troilite with niningerite, oldhamite
    # and daubreelite (an enstatite body's chromium); and the phosphates and
    # CAI oxides in the residual are named and sold.  Every detailed phase
    # adds back to the `comp_phases` entry it resolves.  False reads
    # `comp_phases`, which is v1.25.0 exactly; a catalog older than contract
    # 1.8.0 has no detailed column and runs that model whatever this says.
    # Needs Stage 2 at mineral_value 1.12.0 or later, which prices the new
    # phases: an older one is refused.  Inert with `model_mineral_phases` off.
    model_detailed_phases:     bool  = True

    # FLY THE REFINERY (v1.25.0) instead of taking it out of the price.  Stage 2
    # prices a commodity sold in space as "terrestrial + utility x launch cost
    # avoided - the cost of refining it on site", and that last term is a
    # dollar estimate of a plant nobody launches: energy at a capital rate and
    # a plant amortised over a 15-year life.  With this on, every phase is
    # valued BEFORE that deduction and the mission carries the refinery
    # itself.  Its energy (Stage 2's `refining_kwh_per_kg`, for the route each
    # phase is sold by) joins the processing draw that sizes the array, so it
    # is paid for in array mass through the rocket equation; its plant (the
    # hold over Module 3's throughput per kg of plant, over the stay) rides
    # with the mining rig, costed and shared across a programme exactly as the
    # rig is.  Which way a mineral is sold -- as it is, or taken apart -- is
    # still decided on Stage 2's net prices, so this changes who pays and not
    # the choice.  In-space destinations only: at `earth_surface` Stage 2
    # writes no refining columns and the product is refined on Earth.  False
    # is the v1.24.0 model to the bit.
    model_refinery:            bool  = True

    # TRIM THE PAYLOAD rather than refuse the mission when the settled stack
    # overshoots the vehicle (v1.27.0).  The sizing loop stops when every term
    # is within 1% and carries the payload it solved at the previous pass's
    # hardware; the plant is then re-sized at that payload, and if it came
    # out heavier the launch stack can land a fraction of a percent over the
    # vehicle.  Until v1.27.0 that refused the whole candidate, so a mission
    # 0.1% over its rocket was scored as impossible and a far worse one won.
    # With this on, the payload is re-solved against the settled hardware and
    # the candidate priced again at that ceiling, up to three times.  A
    # candidate that fit before is not touched.  False is v1.26.0 to the bit.
    repair_settled_overshoot:  bool  = True

    # BACK OFF rather than refuse when a pass of the sizing loop overshoots
    # (v1.28.0).  Pass 1 solves the payload with no plant and no electric
    # stage aboard, so the stage and the plant pass 2 flies are sized for a
    # payload the mission cannot carry once they are aboard; if that stack no
    # longer closes, the candidate used to be refused, although a smaller
    # payload with a smaller stage and plant closes.  With this on, the loop
    # steps back toward the last pass that closed, halving the step until a
    # stack closes, and keeps iterating from there at the reduced step.  Only
    # a candidate the loop would have refused is touched: one that closed at
    # every pass is priced exactly as before.  False is v1.27.0 to the bit.
    damp_sizing_loop:          bool  = True

    # How far over the vehicle's capacity to LEO a settled launch stack may
    # land and still fly, as a fraction of that capacity (v1.29.0).  The
    # overshoot repair above re-solves the payload so the stack sits EXACTLY at
    # the vehicle's capacity, and the recheck then found it over by a few
    # units in the last place -- 2.9e-11 kg on a 63,800 kg Falcon Heavy -- and
    # refused the mission it had just repaired.  1e-9 is 64 micrograms on that
    # vehicle: far above float residue, far below anything physical.  0.0 is
    # the strict test, and v1.28.0 to the bit.
    launch_capacity_rtol:      float = 1e-9
    # Fraction of the valuable phase that actually reports to concentrate.
    # Terrestrial PGM flotation recovers ~83-94%: batch flotation of eight
    # Platreef ore types gave 83.25-94.37% cumulative PGM + Au recovery
    # (Kabemba, Mutombo & Waters 2025, Minerals 15:701), and the Kell refining
    # step downstream extracts >95% (Liddell et al. 2019, J. SAIMM).  Magnetic
    # separation of a metal phase from silicate gangue is mechanically simpler
    # than flotation but has no microgravity flight heritage at all.
    beneficiation_recovery:    float = 0.90
    # Safety cap on feed:concentrate mass ratio, a scenario for a first
    # autonomous rig.  For comparison, the Rustenburg PGM concentrators ran
    # 59.5:1 to 62.4:1 in 2021-2025 (Sibanye-Stillwater technical report,
    # Table 57), a 1.6-1.7% mass pull against the 2.0% this cap allows (GR
    # rc-388).  The purity bound above usually binds first.
    max_concentration_ratio:   float = 50.0
    # How hard to concentrate is an economic decision, not a setting; see
    # evaluate_combo.  This is how many points the profit sweep samples
    # between "don't concentrate" and "concentrate to pure best phase",
    # plus one refinement pass.  Raising it costs runtime linearly and buys
    # very little; 7 puts the optimum within a few percent.
    concentration_search_steps: int  = 7

    # ─── MODELLING COMPLETENESS  (v1.7.0) ────────────────────────────────────
    # Things the pipeline previously got for free.  They are corrections rather
    # than options, and each one moves numbers; set one to False only to
    # isolate its effect.  Count the block, do not trust a number here: this
    # comment said "Five things" for four releases and the fifth of them, the
    # market term, stopped being a flag at all in v1.21.0.
    #
    # ⚠️  "All default ON" was also true until v1.22.0 and is not now.  The
    # learning curve below defaults OFF, for a reason that is about SCOPE and
    # not about correctness; it is on the second list, with insurance, the cost
    # of capital and mission reliability.  See MODEL.md, "what the model
    # deliberately does not charge for".
    #
    # LOW-THRUST TRIP TIME.  Electric propulsion paid a Δv penalty but flew
    # its burns instantly on power it did not carry.  With this on, the EP
    # stage is sized to complete its thrusting inside `ep_target_thrust_yr`,
    # the array and thruster mass that demands enters the rocket equation,
    # and the thrusting time enters mission duration.  This is what stops a
    # 3,000 s Isp thruster winning a mass cascade it could only fly over
    # decades.
    model_low_thrust_time:     bool  = True
    # Thrusting time the EP stage is sized for.  For scale, NASA's 150 kW
    # solar-electric cargo stage for 50 t to Mars flies the Earth-Mars leg in
    # 975 days (2.7 yr) in its representative case, from C3 = +2 km2/s2, with
    # trip times swept over 600-1,200 days (Sjauw, McGuire & Freeh 2016, NTRS
    # 20160010261).
    ep_target_thrust_yr:       float = 3.0
    # Reject any mission whose total duration exceeds this.  A 40-year
    # round trip is not a mission, it is a bequest.  25 years is a model
    # eligibility cap, not a physical limit; no source sets it (NASA's
    # prospector concept asks for 1-5 year missions; GR rc-412).
    max_mission_duration_yr:   float = 25.0

    # LAUNCH WINDOWS.  Departure needs the target and destination phased,
    # and those alignments recur at the synodic period.  Expected wait after
    # mining completes is half a period.  Counterintuitively this punishes
    # NEAs hardest; their periods are near Earth's, so windows are years
    # apart.
    model_launch_windows:      bool  = True

    # BOUND-WATER LIBERATION.  C/B/D-type "ice" is water locked in
    # phyllosilicates; it has to be baked out at ~700 K, not scooped.  The
    # pipeline was extracting it for free while selling it at full
    # launch-cost-avoided.  Off drops the bake-out draw on ISRU and cargo water
    # alike, in sizing and settlement (v1.35.0); the feed and propellant books
    # are physical and stay.
    model_water_liberation:    bool  = True

    # LEARNING CURVE on recurring hardware.  Only NRE was amortised across a
    # fleet; the rig cost $300k/kg at unit 1 and unit 500 alike.  A Crawford
    # curve at 85% is a judgement (see `learning_curve_rate`).  Has NO effect
    # at nre_amortization_missions = 1, where the cumulative average is the
    # first-unit cost by definition.
    #
    # ⚠️  DEFAULT FALSE as of v1.22.0, and it is a SCOPE decision rather than a
    # claim that the curve is wrong, which is the same objection v1.20.0 made
    # to insurance.  A learning curve is a statement about a factory's learning,
    # fitted to programmes that built dozens to hundreds of articles; this
    # pipeline prices the marginal physics of moving a kilogram and its
    # programme ladder routinely proposes N in the tens.  Charging a serial-
    # production discount on top of that credits the answer with an industrial
    # base the run never modelled, and it runs in the generous direction, which
    # is the direction this module refuses everywhere else.
    #
    # Turning it on restores v1.21.2 exactly at any N, and is exactly inert at
    # N = 1 either way, so every single-mission figure in this project is
    # unaffected by the flip.
    model_learning_curve:      bool  = False
    # Crawford unit-curve rate for the flag above: each doubling of cumulative
    # production cuts the nth unit's cost, not the cumulative average, to this
    # fraction.  0.85 is a judgement: no source here measures a learning slope
    # for spacecraft.  The one measured
    # case, three identical ST-5 spacecraft, fits a constant percentage
    # reduction per unit toward a floor (Chen & McLennan 2004, NTRS
    # 20040035806), and three units cannot pin a rate.  For comparison, launch
    # cost per kg falls ~6% per doubling of cumulative payload within rocket
    # families, 8% after 1995 (Terzi & Nicoli 2026, PNAS Nexus): launch cost
    # against payload, not spacecraft units, so 0.85 stays a scenario (GR
    # rc-385).  Read ONLY when `model_learning_curve` is True; 1.0 disables
    # the curve on its own.
    learning_curve_rate:       float = 0.85

    # MARKET MODEL.  How much of a delivered kilogram actually sells, and the
    # only term in this module that pushes back on programme scale: N improves
    # five things (NRE/N, autonomy NRE/N, the learning curve, the rig's share,
    # p_mining) and this is the sixth.  Remove the pushback and the objective
    # is monotone in N, which is v1.14.0's failure mode returning.
    #
    #   capacity_cap    v1.21.0 default.  Prices are CONSTANT at any volume;
    #                   what bounds a programme is a hard kg/yr ceiling per
    #                   commodity.  Everything up to the ceiling sells at full
    #                   price and everything past it earns nothing, so this is
    #                   a quantity wall rather than a price discount.  The
    #                   payload knapsack sees the ceilings, so a load that caps
    #                   out on iron fills the rest of the hold with whatever is
    #                   next most valuable.  See `capacity_allowance_kg`.
    #   single_mission  Constant prices, N pinned at 1, no programme search and
    #                   no ceiling.  The question every figure measured before
    #                   calc v1.17.0 was answering.
    #   elasticity      The v1.14.0 demand curve, P/P0 = (1+Q/Qm)^(-1/eps).
    #                   ⚠️  It reproduced v1.14.0 to v1.20.0 bit-identically
    #                   until v1.21.1 gave the composition residual the market
    #                   ceiling it was already priced against.  That defect was
    #                   in the curve too, so fixing it moved the curve: the raw
    #                   cislunar cells by +2.36% and +5.82%, the beneficiated
    #                   ones not at all.  It is the v1.14.0 CURVE, not a
    #                   bug-for-bug replay of v1.20.0.
    #   unbounded       Constant prices and no ceiling at all.  A DIAGNOSTIC,
    #                   not a model: every row runs to `max_fleet_ships` and
    #                   the run says so out loud.
    market_model:              str   = "capacity_cap"

    # The elasticity in P/P0 = (1 + Q/Q_market)^(-1/eps).  0.5 is inelastic:
    # doubling world supply quarters the price.  Measured demand for metals is
    # more inelastic still: an IMF panel over 1960-2021 finds copper and zinc
    # close to zero and lead and tin at 0.2-0.3 (Bogmans et al. 2024, IMF WP
    # 2024/077).  Nothing here measures PGM demand, so 0.5 is a judgement, and
    # on the generous side.  Raising it makes the market absorb more before
    # the price moves.
    # Read ONLY when `market_model` is "elasticity"; the other three modes hold
    # price flat and bound quantity instead.
    demand_elasticity:         float = 0.5

    # ─── SURPLUS OVER THE CEILING SELLS, AT A DISCOUNT  (v1.22.0) ────────────
    # `capacity_cap` as shipped in v1.21.0 was a hard wall: every kilogram past
    # a commodity's ceiling earned exactly nothing and was reported as
    # `unsold_payload_kg`.  That is the right shape for a market that refuses
    # the sale outright, and it is too strong for most of the ones in this
    # table.  A destination that can absorb 100 t/yr of water at the quoted
    # price does not become unable to take the 101st tonne; it takes it at a
    # price that clears, which is the whole content of a supply curve sloping
    # down.  Abandoning the mass instead models a market with a cliff in it.
    #
    # True sells the surplus at `surplus_price_fraction` of the full price.
    # Ceilings still bind, because the marginal kilogram past the wall is worth
    # strictly less than the one before it, but that alone does not stop the
    # objective running to `max_fleet_ships`: unlimited surplus at a positive
    # constant price can keep improving with fleet size.  What changes is that
    # it is worth something.
    #
    # ⚠️  It reshapes the BENEFICIATED knapsack as well as the raw sale, and
    # that is the half worth understanding.  A concentrated load chooses what
    # it carries, so the discount puts every phase on the market TWICE: once at
    # full price up to its ceiling, once at the discounted price above it.  The
    # greedy walk then interleaves them, and a rich phase's surplus can outrank
    # a poor phase's full-price allowance, which is the correct answer and is
    # not what a wall would have chosen.  See `optimal_payload_mix`.
    #
    # Set False for the v1.21.0 wall, which is what every cell of the 2026-09
    # campaign was measured on.
    sell_surplus_at_discount:  bool  = True
    # What a kilogram past the ceiling fetches, as a fraction of the full
    # quoted price.  0.5 is "half price", the deliberately round number this
    # flag was added for: there is no market study behind it, so it sits here
    # as one obvious dial rather than being buried as an implicit 0.0.  Read
    # ONLY when `sell_surplus_at_discount` is True, and only under
    # `market_model = "capacity_cap"`; 0.0 reproduces the wall exactly.
    # A SCENARIO DIAL: no price-response or market-clearing evidence for any
    # commodity or destination backs 0.5 (GR rc-465); 0.0 and 1.0 bound it.
    surplus_price_fraction:    float = 0.5

    # ─── MODELLING COMPLETENESS, PART 2  (v1.8.0) ────────────────────────────
    # RIG SERVICE LIFE AND TERMINAL VALUE.  The rig was amortised across
    # `nre_amortization_missions` with no upper bound, so a programme could
    # spread one rig across 100 missions of 2 years each: 200 years of duty
    # from a machine chewing rock.  It now has a finite life (Module 3, 15 yr),
    # which CAPS the amortisation, and whatever life is left when the
    # programme ends is credited back at the salvage fraction.
    #
    # The cap is the part that bites: at long stays it makes the rig markedly
    # MORE expensive than the old flat division, not less.  Terminal value is
    # only credited when there is a programme to inherit the rig
    # (nre_amortization_missions > 1), a rig parked at an asteroid nobody
    # returns to is stranded, not an asset.
    model_rig_service_life:    bool  = True

    # MISSION RELIABILITY.  Revenue was certain.  It is not: the launch can
    # fail, the spacecraft can die in transit, and the mining chain has never
    # been demonstrated at all.  Expected revenue is multiplied by
    #     P = p_launch · exp(−T/MTBF) · p_mining
    # while COSTS are still charged in full, which is the conservative and
    # correct treatment; you spend the money either way.  v1.20.0 turned both
    # insurance premiums off and this term is unaffected either way: insurance
    # replaced hardware on failure and never revenue, so there was no double
    # count to remove.
    #
    # ⚠️  DEFAULT FALSE as of v1.22.0, and read what that does and does not
    # say.  It does NOT say the risk is not real.  P is a product of three
    # numbers, and only the first is a measurement: launch reliability is an
    # observed rate over hundreds of flights, cruise survival is an exponential
    # on an assumed MTBF, and `p_mining` is a guess about a machine nobody has
    # ever built.  Multiplying the ANSWER by that guess puts it in every
    # headline ratio while leaving it as legible as the parameter it came from,
    # and the effect is not small: at first-of-kind p_mining the term moves the
    # objective by more than most of the physics in this module.
    #
    # So it becomes a question you ask deliberately rather than a discount
    # baked into the default.  A default run now answers "what does this cost
    # if it works", which is the same framing that makes the two surface
    # delivery prices LOWER BOUNDS, and the risk-weighted question is one flag
    # away.  Set True to restore v1.21.2 and everything measured before it.
    model_reliability:         bool  = False
    # RELIABILITY GROWTH.  The mining chain learns: a programme's second rig
    # is not as likely to jam as its first.  p_mining becomes the FLEET
    # AVERAGE over nre_amortization_missions under the Duane model, capped at
    # a mature ceiling.  Exactly the first-of-kind figure at N = 1.
    # Launch and cruise reliability deliberately do NOT grow; launch vehicles
    # are already mature, and MTBF is a duration exposure, not a heritage
    # question.  ⚠️  INERT while `model_reliability` above is False, which is
    # the default as of v1.22.0: this shapes P, it does not create it.  Left
    # True so that turning reliability back on restores the whole v1.21.2 term
    # rather than half of it.
    model_reliability_growth:  bool  = True

    # CRYOGENIC BOIL-OFF.  Return propellant sits in the tank from launch
    # until the departure burn, years, not hours.  Hydrolox loses ~0.05%/day
    # even with active cooling, which over a 5-year mission means loading 2.5×
    # what the rocket equation says you burn.  Without this, hydrolox wins
    # long missions it could not physically store propellant for.  ISRU return
    # propellant is exempt: it is manufactured at the asteroid on departure.
    model_propellant_boiloff:  bool  = True

    # PROPELLANT TANKAGE (v1.11.0).  A tank's mass scales with the VOLUME it
    # encloses, so leaving it out of the cascade subsidised whichever propellant
    # had the lowest density, which is the same propellant that has the
    # highest Isp, so the error compounded instead of cancelling.  Module 3
    # derives `tank_kg_per_L` per propellant from storage class and density;
    # this flag turns the term on.  Set False to restore v1.10.1 masses.
    model_tank_mass:           bool  = True

    # RADIOISOTOPE POWER (v1.11.0).  Solar is 60 W/kg at 1 AU falling as 1/r²;
    # an RTG is ~5 W/kg everywhere, so they cross at 3.46 AU and a large part
    # of this catalog sits beyond it.  Module 3 has priced RTGs since v1.2.0
    # and nothing read the row, so every main-belt body flew a starved solar
    # array.  Capped because the binding constraint is Pu-238 supply (DOE's
    # goal is ~1.5 kg/yr by 2026, a third of one MMRTG's fuel), not money.
    allow_rtg_power:           bool  = True

    # A SUPPLY cap rather than a money cap.  DOE's goal is 1.5 kg of Pu-238 a
    # year by 2026, and it made 0.77 kg in total over 2018-2021 against 1.5
    # planned; an MMRTG holds 4.8 kg (NASA OIG IG-23-010, p13 and p27).  So a
    # mission wanting more than this goes back to solar and pays the mass.
    rtg_max_power_w:           float = 5_000.0

    # ─── MODELLING COMPLETENESS, PART 4  (v1.14.0) ───────────────────────────
    # ECLIPSE / NIGHT-SIDE POWER.  `processing_power_w()` computes a CONTINUOUS
    # average draw and the plant was sized straight off it, which assumes the
    # sun never sets on a rig standing on a rotating body.  It does: a surface
    # site is lit about half the time, and asteroid rotation periods run hours,
    # not the 35 minutes of a LEO eclipse.
    #
    # Two separate terms, and only the first is large:
    #   • the array must be OVERSIZED, because the sunlit hours have to run the
    #     load and recharge the store, [(1−f) + f/η]/(1−f) = 2.11× at f = 0.50.
    #     This is a sizing factor, so no W/kg figure could ever have carried it.
    #   • the store itself has to hold the load across the dark period, which is
    #     set by the BODY'S OWN rotation period, so this term is per-asteroid,
    #     and a slow rotator is genuinely a worse place to mine.
    #
    # Exempt: a radioisotope plant (flat output, no night) and the EP array
    # (interplanetary cruise, permanent sunlight).  Both exemptions are physical
    # rather than conservative, and the RTG one has a visible consequence; 
    # eclipse is what finally makes the radioisotope branch worth choosing on
    # more than a rounding number of bodies.
    model_eclipse_power:       bool  = True
    # Median of the 29,288 catalog bodies that have a MEASURED rotation period
    # (2026-08-08).  Used only where the body does not state one, about two
    # thirds of the catalog.  Sub-kilometre bodies run faster (median 6.3 h),
    # so this default is conservative for exactly the small NEAs this model
    # likes: a longer assumed night buys a heavier battery.  For comparison,
    # 1,230 quality-coded bright (H<=11) main-belt bodies have a 10.986 h
    # median (Marciniak et al. 2015, Table 1), a different population (GR
    # rc-382).
    # 10.222 h is a HISTORICAL PRIOR, not the pinned catalog's median: the
    # 2026-08-08 figure names no release and records no filter, so it cannot
    # be reproduced.  The pinned AsteroidCatalog data-2026-12-03 release has
    # 62,248 measured periods with a median of 8.82 h, no filter (Gaia DR4
    # added 16,089; data-2026-11-13 had 46,159 at 8.068 h); 10.222 is 16%
    # longer.  It is kept for the bodies whose
    # period is MISSING, in the conservative direction argued above (a longer
    # night, a heavier battery), and is not meant to represent all measured
    # asteroids (GR rc-579).
    default_rotation_period_h: float = 10.222
    # Slow rotators run to hundreds of hours and a few tumble on ~10,000 h.
    # Sizing a battery for a 40-day night is not an answer, it is a different
    # architecture question (you would fly nuclear, or accept a duty cycle), so
    # the dark period used for STORAGE is clamped and the clamp is reported.
    # 72 h, three days, is a scenario cap, not a battery limit: NASA sized
    # 73-117 h of storage, battery or fuel cell, for the worst lunar south-pole
    # site (Fincannon 2007, NASA/TM-2007-215025) (GR rc-411).
    max_dark_period_h:         float = 72.0
    # A body that spins faster than its lift period, sqrt(3 pi / (G rho)),
    # cannot keep an unconfined loose grain on its equator.  That does not show
    # the whole body has no loose regolith, so declining all of it is a
    # conservative screen (MODEL.md).  On, every candidate on a body whose
    # MEASURED period is shorter than that is declined, and every row reports
    # `spin_lift_period_h`.  A body with no measured period is never
    # declined: the rule would have to guess its spin.  Off by default, which
    # moves no number.  starred-repos F13 is the measurement behind it.
    model_spin_limit:          bool  = False
    # General_Research method candidates, each behind its own flag (v1.36.0 to
    # v1.39.0; versions.md reports what each does to a run).  Since calc
    # 1.45.0 every one of them is ON by default except three:
    # `model_rated_array_cost` (moves the headline, a release of its own),
    # `size_ep_on_flown_load` (needs its own pre-filter bound first) and
    # `carry_ep_home` (one shared stage).  Since calc 1.47.0 rc-246's other
    # fix, `separate_ep_units`, is on by default and supersedes it.
    # Setting the others False reproduces calc 1.44.0 bit for bit.
    #
    # A raw cargo is dug like any other, at the same Wh/kg, and only a
    # concentrating or ISRU mission sized a plant for it.  On, every extracted
    # kilogram charges the array, in sizing and in settlement alike.
    model_raw_excavation_power: bool = True
    # Module 3's $/W is a price per watt of ARRAY.  Off, the plant is bought at
    # the watts it delivers at the body, so an array whose mass grows with a^2
    # and the night-side oversize costs what one at 1 AU costs.  On, the plant
    # and the EP array are bought at their 1-AU rating, the basis of their mass.
    # A radioisotope plant's output and price do not depend on distance.
    model_rated_array_cost:    bool  = False
    # Off, each return mode flies the apsis with the smaller dv_out + dv_ret,
    # which is not the objective.  On, both go to the mission search and
    # `selection_key` decides, at about twice the candidates.
    offer_both_apsides:        bool  = True
    # Off, a rig's 15-year calendar life counts its stays.  On, it counts
    # elapsed time, stay + (W - 1) x cadence, in the campaign bound and in the
    # salvage credit, so a rig waiting on windows ages while it waits.
    model_rig_calendar_cadence: bool = True
    # Off, a cryogenic hold clipped to the fairing after sizing keeps the boil-off
    # of the longer dig that loop assumed.  On, the mission is solved again with
    # the clipped hold as its ceiling, so fuel and clock describe one mission.
    reclose_volume_capped_hold: bool = True
    # Three more (v1.37.0).
    #
    # Off, a delivery's market window runs to T + (N - 1) x cadence / F, past the
    # T + (W - 1) x cadence the cost calendar sells the last wave at.  On, the
    # market accumulates over the span the programme reports.
    model_market_wave_clock:   bool  = True
    # Off, `max_mining_fraction` bounds one mission and a programme may take the
    # body many times over.  On, N x (feed + ISRU feed) has to fit the body's
    # whole mass: a rung that does not is not priced at this load, and is tried
    # at the smaller load that fits it.  One mission always is priced: this
    # bounds the programme, and the sizing bounds the mission.
    model_body_resource_budget: bool = True
    # Off, the loop's ISRU fuel leaves out the return tank the settled fuel
    # includes, and only throughput is checked at the end, so a mission can dig
    # more than the body holds.  On, both books carry the tank, and a mission
    # over min(mineable, throughput) is solved again at the payload that fits.
    model_isru_feed_budget:    bool  = True
    # Seven more (v1.38.0).
    #
    # Off, a radioisotope plant over `rtg_max_power_w` refuses the candidate at
    # the largest payload it tried.  On, it is solved again at the payload the
    # ceiling allows, down to the shortest stay if the dig is what sets the
    # draw, and is refused only if that cannot be found.
    refit_rtg_ceiling:         bool  = True
    # Off, concentration stops where the hold is pure best-phase, which is the
    # top only while every kilogram sells at full price.  Under ceilings, more
    # feed can still buy the scarcer phases.  On, the search continues to
    # `max_concentration_ratio`, after and in addition to the usual grid.
    search_concentration_past_purity: bool = True
    # Off, a sizing loop that never had to back off flies its twelfth pass even
    # if that pass has not settled, so an oscillating loop reports whichever
    # side of the answer it stopped on.  On, such a candidate is solved again
    # with every pass relaxed half way, and the better of the two flies.
    relax_oscillating_sizing:  bool  = True
    # Off, a body's gravity does not enter its transport budget, so a large one
    # is left for less than it takes to leave its surface.  On, a return offer
    # that with the fastest rotation still falls short of surface escape is
    # withdrawn.  A necessary test: passing it is not a surface-launch design.
    gate_surface_escape:       bool  = True
    # Off, the hold is measured at the parent body's bulk density.  On, a
    # concentrate must also fit at its own phases' densities, unpacked, so a
    # water hold no longer fits at the density of the rock it came from.
    model_cargo_volume:        bool  = True
    # Off, only the returned cargo is held to the fairing.  On, the propellant
    # loaded on Earth must fit it too, at its own density, with the payload
    # solved down until it does.  A necessary test: tank walls, ullage and the
    # stowed hardware take no volume here.
    model_launch_liquid_volume: bool = True
    # Off, boil-off stops at departure and ISRU fuel is exempt, so a capture burn
    # finds all its fuel still in the tank after the cruise home.  On, the fuel
    # for it is carried through the cruise at the propellant's own loss rate.
    model_return_coast_boiloff: bool = True
    # Four more (v1.39.0); the first two stay off by default.
    #
    # Off, the electric stage is sized on a provisional cascade, which has no
    # return fuel under ISRU and full-vehicle loads otherwise, and is reported
    # as burning for `ep_target_thrust_yr` whatever it carries.  On, it is sized
    # on the fuel the mission flies and its burn time is read from that fuel.
    size_ep_on_flown_load:     bool  = False
    # Off, the electric stage is one-way hardware, though the same stage is
    # sized for the return burn.  On, it flies home and is in the return mass.
    # `separate_ep_units` supersedes it when both are on.
    carry_ep_home:             bool  = False
    # calc 1.47.0 (General_Research rc-246, the owner's choice of its two
    # fixes): an electric mission may fly TWO units, one per leg.  The
    # outbound unit burns the outbound fuel and stays at the body; the return
    # unit burns the return fuel and flies home in the return mass.  They share
    # `ep_target_thrust_yr`, split to minimise launch mass, so the return unit
    # is the smaller.  Each pass flies the cheaper of that and one shared stage
    # flown home, in launch mass (see `_ep_units_kg`): with a high-Isp return
    # the shared stage usually wins.  Either way no stage that burns on the
    # return leg is left behind.  Off, the one shared stage of earlier
    # releases, one-way unless `carry_ep_home`.
    separate_ep_units:         bool  = True
    # Off, the sizing loop picks one stage or two afresh on every pass, by the
    # launch mass of that pass's loads, and can hold to one that never closes
    # while the other flies.  On, each is also solved to the end on its own and
    # the best of the three missions flies.
    search_ep_layout:          bool  = True
    # A mission that settles over a ceiling (launch mass, feed, volume, plant)
    # is solved again at the payload that meets it, and that solve can settle a
    # hair over in turn.  Off, it is refused after three.  On, a fourth aims 1%
    # under the ceiling, the tolerance the sizing loop settles to.
    finish_settle_repairs:     bool  = True
    # Off, every flight of a programme is priced with a rig aboard, though F
    # rigs serve N flights and stay where they dig.  On, the N - F repeat
    # flights are priced without one, at the same cargo.  Cargo the freed
    # capacity could carry is not re-solved.
    model_repeat_manifest:     bool  = True
    # Off, a capped market re-picks the mix it prices after the hold is
    # engineered, so the sale can be of cargo the book never flew.  On, the
    # hold that was engineered is what sells.
    price_engineered_hold:     bool  = True

    # VOLATILE CARGO CONTAINMENT.  The pipeline sells water at every in-space
    # destination and charged nothing to keep it from subliming across a
    # four-year cruise.  That was not a rounding term: the best cislunar
    # missions run ~88% water by mass, so the commodity carrying the entire
    # result was the one flying free.  Module 3's "Volatile cargo containment"
    # row (0.05 kg/kg, sealed and shaded hold) is INCREMENTAL to the 0.15 ore
    # restraint already carried by return_structure_frac_of_payload.
    model_volatile_containment: bool = True

    # ORBITAL REFUELLING (v1.11.0).  A vehicle whose escape payload assumes
    # tanker flights has to pay for them.  Starship's own Module 3 notes field
    # has asked for this since v1.4.0, its 27 t to escape EXCEEDS its 21 t to
    # GTO precisely because it assumes refuelling, and until now its escape
    # payload was priced at one $90M launch.
    #
    # v1.12.0: the charge is real but it belongs to the ESCAPE-DIRECT scenario,
    # which is what the Module 3 note actually asked for and which this module
    # does not have.  Stage 4 reads `payload_leo_kg` / `usd_per_kg_to_leo` and
    # nothing else; the vehicle is a LEO lifter and the stack departs on its
    # own outbound stage, so no mission here is ever refuelled, and v1.11.0
    # was billing $1.08B for a capability it never used.  Setting
    # `escape_direct_launch` True re-arms it, and nothing does that yet.
    charge_tanker_flights:     bool  = True

    # Gates the tanker charge above.  Nothing sets it, because this module has
    # no escape-direct architecture to bill: it reads payload_leo_kg and
    # usd_per_kg_to_leo and nothing else.  Kept wired for the day it does.
    escape_direct_launch:      bool  = False

    # INSURANCE (v1.20.0).  OFF because the charge is IRRELEVANT rather than
    # wrong.  ⚠️  It was the ONLY cost flag here defaulting OFF until v1.22.0,
    # which put the cost of capital, mission reliability and the learning curve
    # on the same footing for the same reason; that sentence is corrected
    # rather than deleted because "the one flag that..." is exactly the kind of
    # claim this repo keeps finding outlived by a later release.  Module 3
    # prices two premiums, a $1.5M third-party liability flat and launch
    # insurance at 10% of (launch + spacecraft book value), and both are real
    # money a real programme pays.  They are not what this pipeline asks.  It
    # prices the marginal physics and hardware of moving a kilogram, on the
    # same "industrial scale, no programme overhead" framing that makes the two
    # surface delivery prices LOWER BOUNDS, and a premium is priced off an
    # underwriter's book rather than off a mass, a Delta-v or a kilowatt.  It
    # is also a second statement of a risk the model already carries
    # explicitly: `model_reliability` discounted revenue by P and charged every
    # cost in full.  ⚠️  That term is OFF by default as of v1.22.0, so the
    # sentence above no longer describes a default run; the two are now off
    # together, and turning either on restores it.
    #
    # Set True to restore both lines and to reproduce anything measured on calc
    # 1.19.2 or earlier.  `liability_cost_usd` and `launch_insurance_cost_usd`
    # stay in the CSV either way, at 0.0 when this is off, so no schema moves
    # and a run that charged them is still one column away from one that did
    # not.
    charge_insurance:          bool  = False

    # FAA PER-EVENT FEE (v1.44.0, General_Research rc-337).  Since 2025 an
    # FAA-licensed launch or reentry pays a statutory fee per event (51 U.S.C.
    # 50924): $0.25 per pound of payload, capped at $30,000, at the 2026 values
    # the FAA published (91 FR 21591).  When True, a mission flown on a US
    # vehicle pays it on the launched stack, and one returning to Earth pays it
    # again on the returned cargo.  NASA-operated vehicles fly government
    # missions outside the licence and pay nothing.  Off by default: at the cap
    # it is $60,000 a mission, under the Part 450 compliance line already
    # charged, so it moves no ranking that matters.
    charge_faa_event_fee:      bool  = False
    # The rate per pound of payload, USD.
    faa_fee_usd_per_lb:        float = 0.25
    # The cap per event, USD.
    faa_fee_cap_usd:           float = 30_000.0

    # LAUNCH ACCELERATION (v1.12.0).  Module 3's `max_accel_g` exists to
    # disqualify the kinetic launchers and was read by nothing.  Spacecraft
    # structures qualify to single-digit g and every rocket in the table is
    # 6 g or less; SpinLaunch is 10,000 g, a light-gas gun 30,000, StarTram 30.
    # 15 g leaves every real launcher untouched with margin and excludes all
    # three, which is exactly what the column was added for.
    max_payload_accel_g:       float = 15.0

    # ─── PER-ASTEROID Δv  (v1.4.0) ───────────────────────────────────────────
    # When True, each asteroid's Δv is derived from its own orbital elements
    # (semi_major_axis_au, eccentricity, inclination_deg) by the patched-conic
    # estimator in asteroid_transfer_dv_km_s.  This is what makes the ranking
    # reflect accessibility rather than composition alone.
    #
    # Set False to restore the pre-v1.4.0 behaviour, where every asteroid in
    # the catalog received the same Δv from the two `default_dv_*` fields
    # below.  Rows whose elements are missing or unusable fall back to those
    # defaults automatically either way.
    use_per_asteroid_dv:       bool  = True
    # Sanity ceiling.  Elements arriving mangled from an upstream source can
    # produce absurd transfers; anything above this is clamped rather than
    # allowed to poison the ranking.  Module 3's most expensive reference
    # segment is the 10.5 km/s main-belt transfer.
    max_dv_outbound_m_s:       float = 20_000

    # ─── Δv DEFAULTS (m/s) ───────────────────────────────────────────────────
    # Applied uniformly to every asteroid (v1.3.5, per-target Asterank Δv
    # override removed alongside the Asterank source).  All missions use
    # the Module 3 reference Δv for "average NEA" by default; edit here
    # per-run to model a specific class.
    default_dv_outbound_m_s:   float = 6_500    # avg NEA per Module 3
    default_dv_return_m_s:     float = 5_500    # propulsive return
    # (a default_mission_duration_yr constant used to sit here; nothing read
    #  it once asteroid_mission_duration_yr() began deriving duration from Δv)

    # ─── DELIVERY DESTINATION  (selects the mission architecture) ────────────
    # MUST MATCH Module 2's MINERAL_CONFIG.delivery_destination.  Module 2
    # decides what a kilogram sells for; this field decides what it costs to
    # put it there, and the two are only consistent when they agree.  A
    # mismatch is checked and warned about loudly in build_profitability_catalog.
    #
    #   "earth_surface": re-entry capsule, Earth recovery campaign, full
    #                     launch + re-entry Part 450 licence.  Cheapest return
    #                     Δv (direct entry needs no capture burn at all), but
    #                     the cargo is worth terrestrial commodity prices.
    #   "leo"           - berthed at an LEO depot.  No re-entry, so no capsule,
    #                     no recovery campaign, launch-only licence.  The most
    #                     EXPENSIVE return Δv in the model: circularising into
    #                     LEO means killing the whole arrival hyperbola.
    #   "gto"           - berthed at a refuelling depot in a 28.5 deg
    #                     geostationary transfer orbit.  Capture only BINDS the
    #                     200 km x GEO ellipse, at low perigee where Oberth
    #                     pays, like cislunar; no apogee burn and no plane
    #                     change.  See _gto_capture_dv_km_s for why none is
    #                     charged, and the arrivals that makes optimistic.
    #   "geo"           - berthed at a geostationary servicing depot.  The
    #                     only destination in the model with a customer that
    #                     exists today; MEV-1 and MEV-2 have docked with
    #                     commercial GEO satellites already.  Capture is a
    #                     SEARCH over two geometries, not one formula, and it
    #                     pays 23.44 deg of plane change that no other
    #                     destination does; see _geo_capture_dv_km_s.  The
    #                     market is narrow: a depot refuels satellites, so
    #                     the volatiles hold their value and the structural
    #                     metals lose most of theirs.
    #   "cislunar"      - berthed at an NRHO depot.  Same cost savings as LEO,
    #                     and the cheapest return Δv of the orbital options,
    #                     because capture only has to bind the orbit and the
    #                     burn takes the Oberth benefit at low perigee.
    #   "lunar_surface", landed at a Moon base.  Cislunar capture plus
    #                     2.78 km/s of NRHO→LLO→surface, all propulsive; the
    #                     Moon has no atmosphere to brake against.  Carries a
    #                     $200k/kg lander instead of a berthing adapter.
    #   "mars_surface"  - landed at a Mars base.  NOT an Earth return: the
    #                     heliocentric transfer runs from the asteroid's orbit
    #                     to Mars' (1.524 AU), so the departure burn, arrival
    #                     v_infinity and capture are all separately computed
    #                     (_asteroid_to_mars_dv_km_s).  Many NEAs have aphelia
    #                     out near Mars and are genuinely closer to it than to
    #                     Earth.  Aerocapture is available and worth several
    #                     km/s.
    #   "mars_orbit"    - berthed at a 1-sol Mars-orbit depot (250 x 33,793
    #                     km, NASA DRA 5.0).  The same heliocentric transfer
    #                     as mars_surface, stopped one leg early: capture
    #                     BINDS the ellipse rather than circularising, 0.90
    #                     km/s against 2.10, and nothing lands, so there is no
    #                     descent burn and no lander.  Berthing adapter at
    #                     $60k/kg.  Aerocapture available.
    #
    # See DELIVERY_ARCHITECTURES for what each one actually changes.
    delivery_destination:      str   = "earth_surface"

    # ─── WHAT THE PER-ASTEROID SEARCH OPTIMISES  (v1.10.0) ───────────────────
    # Every search in this module, concentration ratio, vehicle, propellant,
    # return mode, propellant sourcing, has to rank candidate missions by
    # something, and until v1.10.0 that something was `profit_usd`.  In this
    # model revenue sits orders of magnitude below cost, so profit is very
    # nearly minus the cost, and maximising it quietly became "pick the
    # cheapest mission", while the project ranked the output by a cost/revenue
    # ratio nothing had optimised.
    #
    #   "cost_revenue_ratio"  maximise profit if any candidate is profitable,
    #                         otherwise minimise cost / revenue.  Default.
    #   "profit"              maximise profit always (pre-v1.10.0 behaviour).
    #
    # See selection_key.
    selection_objective:       str   = "cost_revenue_ratio"

    # ─── PER-ASTEROID ARCHITECTURE SEARCH  (v1.10.0) ─────────────────────────
    # The model has always chosen the launch vehicle and the propellant per
    # asteroid, by profit.  Two other mission-architecture choices were set
    # once for the whole catalog instead, whether to aerocapture, and whether
    # to make return propellant on site, even though the right answer to both
    # varies target by target and for exactly the same reasons.
    #
    # With this on, both become part of the same per-asteroid search: every
    # feasible (return mode × ISRU) combination is priced against every
    # (vehicle × propellant), and the mission that actually gets flown is the
    # most profitable one.  The two flags below stop meaning "do this" and
    # start meaning "this is available"; an option that never pays is simply
    # never chosen.
    #
    # Cost: roughly doubles Stage 4 runtime at destinations where aerocapture
    # is available, and adds a little more on water-bearing bodies where ISRU
    # is feasible.  Set False to price only the config's nominal architecture.
    optimise_architecture_per_asteroid: bool = True

    # ─── AEROCAPTURE  (return via heat shield rather than propulsive) ────────
    # Return Δv is reduced, per asteroid, from its own arrival v_infinity, 
    # but a heat-shield mass overhead is added at the rate from Module 3, and
    # that mass is hauled outbound AND pushed back through the return burn.
    # Only available where the architecture actually enters an atmosphere:
    # earth_surface (direct entry), leo (aerocapture + aerobraking) and
    # mars_surface.  Cislunar and lunar_surface ignore it; see uses_tps().
    use_aerocapture_return:    bool  = True
    # A generic SCENARIO for bodies with unusable elements, not a trajectory:
    # no arrival v-infinity, interface or end orbit stands behind it.  It
    # takes the 5,500 m/s propulsive return fallback to 1,500 m/s (floor
    # 500).  NASA ISPT's 4-5 km/s all-propulsive insertion for NEO return
    # (Aerocapture for Discovery Missions, 2010, p. 12) gives no residual
    # (GR rc-519).  Bodies with usable elements get their own saving.
    aerocapture_dv_savings_m_s: float = 4_000   # fallback only, when elements are unusable
    # TPS mass = 15% of returned payload AT AN 11 km/s EARTH ENTRY, the
    # lunar-return class.  Until calc 1.47.0 it was flat whatever the entry
    # speed, optimistic for every faster return (General_Research rc-134).
    heat_shield_frac_of_payload: float = 0.15
    # Since calc 1.47.0 an Earth entry scales it with its own speed,
    # v_e = sqrt(v_inf^2 + v_esc^2) at a 125 km interface, as
    # frac * (v_e / 11 km/s) ** 1.107.  The exponent is Dec & Braun's
    # ablative sizing tool (AIAA 2006-780, Table 2): one Apollo-shaped capsule
    # needs 8.324 cm of PICA at the stagnation point at 11 km/s and 10.873 cm
    # at 14 km/s, and at fixed geometry and material the shield's mass goes
    # with its thickness: ln(10.873 / 8.324) / ln(14 / 11) = 1.107.  Two
    # points of one design, so above 14 km/s it is an extrapolation, and a
    # mild one: radiative heating climbs faster than this there (Alpert et
    # al. 2024 size for 16.5 km/s).  A Mars aerocapture or entry keeps the
    # flat fraction: CO2 entry at 5-7 km/s is a different regime the two
    # points do not cover.  False restores the flat fraction everywhere.
    scale_tps_with_entry_speed: bool = True
    # The entry speed `heat_shield_frac_of_payload` is quoted at: 11 km/s,
    # Dec & Braun's lunar-return case.
    tps_reference_entry_km_s:   float = 11.0
    # Shield mass goes as entry speed to this power: ln(10.873 / 8.324) /
    # ln(14 / 11) from Dec & Braun's two PICA thicknesses.
    tps_entry_speed_exponent:   float = 1.107

    # ─── ISRU  (return propellant manufactured at the asteroid) ──────────────
    # Return propellant is not hauled outbound; it is electrolysed from mined
    # water.  Available only where that is physically possible, a hydrolox
    # stage at a body with a non-zero ice fraction, and the rock it takes to
    # make it is dug, timed, powered and charged like any other feed.  See
    # isru_feed_kg_per_kg_propellant.
    #
    # v1.10.0 flipped this default from False to True.  It used to be False
    # because it was a blanket switch that handed free propellant to bodies
    # with no water and to propellants nobody can synthesise; now that it is
    # gated on the chemistry and costed on the feed, denying it outright would
    # be modelling every mission as having declined an option a real programme
    # would evaluate.
    use_isru_return_propellant:    bool  = True
    # v1.32.0: making the propellant costs ENERGY and a PLANT, and both are now
    # flown.  Module 3's `isru_processing_wh_per_kg` (hydrolox 15,200 Wh/kg:
    # electrolysis and liquefaction, on top of liberating the water) is added
    # to the power plant the array is sized for, and the electrolysis and
    # liquefaction plant rides on the rig at Module 3's "ISRU propellant plant
    # throughput", costed at the rig's rate exactly as the refinery is.  A
    # propellant used as it comes (water, steam, rock) states 0.0 and pays
    # nothing here.  False restores the v1.31.0 model, in which neither existed.
    model_isru_processing:         bool  = True

    # A flat OPEX per kg of propellant made.  It was $50/kg until v1.32.0 and
    # carried no source; its comment said it paid for electrolysis,
    # liquefaction and cryo storage, which `model_isru_processing` now charges
    # as the energy and the plant they are, and it was billed on water ISRU,
    # which does none of the three.  RETIRED at 0.0, and kept so a v1.31.0 run
    # reproduces with 50.0.  The mining, hauling and water-liberation energy
    # were never in it; they are charged through the feed, the dig time and the
    # power plant.
    isru_processing_usd_per_kg:    float = 0.0

    # ─── COST AMORTISATION & FINANCIAL ───────────────────────────────────────
    # Spacecraft development NRE (~$588M for OSIRIS-REx class).  If 1, the
    # first mission carries the full NRE; raise N to spread across a fleet.
    # N = 1 is a fixed scenario setting, not an estimate of an actual
    # campaign or fleet size (GR rc-647).
    nre_amortization_missions: int   = 1
    # ─── PROGRAMME SCALE AND FLEET SIZE (v1.15.0) ────────────────────────────
    # `nre_amortization_missions` above is N, the programme size, and until
    # v1.15.0 it was an INPUT; the curve of answer-against-N was mapped by
    # re-running the entire pipeline at N = 1, 10, 100.  Three points do not
    # locate an optimum, and since v1.14.0 there IS an interior optimum to
    # locate: making market saturation see the programme's concurrent output
    # turned a monotone curve into one that comes back up.
    #
    # True searches N jointly with vehicle, propellant, return mode, propellant
    # sourcing, rendezvous apsis, power source and concentration ratio, exactly
    # as this module already requires of any architecture axis, and resolves it
    # with `selection_key` like all the others.  `nre_amortization_missions`
    # then becomes the FLOOR of the search rather than the answer.
    #
    # ⚠️  DEFAULT TRUE as of v1.17.0, and this is STILL the one axis in the
    # module that is not a correction.  Everything else on the "stopped giving
    # away" list fixes something the model was getting free; this one changes
    # the QUESTION, from "the best single mission to this rock at N missions"
    # to "the best programme built around it", sizing the fleet, the schedule
    # and N together.  Two different answers to two different questions, and
    # the flag is how you say which you are asking.
    #
    # ⚠️  READ THIS BEFORE QUOTING ANY OLDER TABLE.  Almost every table in
    # versions.md older than calc 1.17.0 is N = 1, so a default run no longer
    # reproduces them; set this False to do that.  This comment
    # used to argue the flip would "silently retire every committed figure at
    # once with no way to reproduce them", and the second half of that was the
    # real objection: the two settings had never been measured side by side on
    # the real population, so OFF was the only anchor anyone had.
    #
    # That is no longer true.  The full cislunar 2x2 was measured on the full
    # 1.55 M-row catalog on 2026-08-11 (calc 1.16.0) and is in versions.md, and
    # the OFF cells reproduce their committed values exactly: 26.7863x raw and
    # 20.5895x beneficiated, both unmoved across four releases.  The N = 1
    # answer is now a recorded measurement rather than a thing you would lose.
    #
    # It is NOT free.  Measured at 2.98x runtime on the full raw cislunar cell
    # on calc 1.16.0 (1,307 s -> 3,890 s); on 1.17.7 it is 1.71x (733 s ->
    # 1,253 s), which is MEASURED_CELL_SECONDS below and is where every banner
    # quoting this ratio reads it from.  The cost is real because the 2-D
    # (F, W) search prices 40
    # programmes per surviving candidate against the 1-D ladder's 8.  The
    # sample this release was developed on predicted 1.10x, and v1.15.0's
    # 1-D ladder measured 1.51x; neither carries over.
    #
    # ✅  THE KNOWN GAP THIS COMMENT USED TO DESCRIBE IS CLOSED IN v1.16.0 by
    # `model_programme_calendar` below.  It read: the fleet is only ever the
    # MINIMUM that can fly N missions, because a programme of F ships flying
    # `trips` campaigns each spans `trips × mission_duration` of calendar and
    # nothing charged for it, so buying a second ship only ever added market
    # saturation, and F never wanted to exceed ceil(N / trips).  Fleet size was
    # a one-sided decision.  It is now two-sided, and the search is
    # two-dimensional over (F, W) rather than a ladder over F.
    optimise_programme_scale:  bool  = True
    # Upper bound on the fleet search.  Not a physical limit; it is where the
    # ladder stops.  Market saturation lowers marginal revenue as concurrent
    # output grows, but surplus sold at a constant positive price can leave the
    # objective improving at every fleet size, so an interior optimum is not
    # promised; this exists so such a body cannot run the ladder forever.
    # `build_profitability_catalog` reports how often the winner landed ON this
    # bound, which is the signal that it is binding rather than bounding, and
    # a cap-sensitivity check is what shows an optimum is interior.
    max_fleet_ships:           int   = 64
    # Points in the coarse geometric sweep over fleet size, before the
    # refinement pass.  Same idiom and same reason as
    # `concentration_search_steps`: geometric so the cheap end is sampled as
    # finely as the expensive end, endpoints always evaluated, one refinement
    # pass around the winner.  Raise it if the fleet curve is being reported at
    # the ladder's spacing rather than at an integer that means something.
    programme_search_steps:    int   = 8
    # v1.15.0.  A rig wears out on DUTY CYCLES as well as on a calendar.
    # "Mining rig service life" is 15 years and this module turned it into a
    # mission count by dividing by the stay, so at a short stay one rig served
    # 12 consecutive campaigns; a bound derived entirely from a figure about
    # not corroding.  Module 3 v1.12.0's "Mining rig maximum trips" is the
    # missing half; `rig_trips_per_ship` takes the min of the two.  False
    # restores the calendar-only cap and reproduces 1.14.2 exactly.
    model_rig_trip_limit:      bool  = True
    # ─── PROGRAMME CALENDAR TIME (v1.16.0) ───────────────────────────────────
    # A programme takes YEARS, and until v1.16.0 it took none of them.  WACC
    # compounds each mission's up-front costs over `mission_duration_yr` and
    # stops, which is right for one mission and wrong for a programme: the bus
    # NRE, the autonomy NRE and the rig are bought ONCE, at t = 0, and then
    # amortised across W campaigns that a single rig can only fly one after
    # another.  Those three lines are carried across the whole programme span
    # and were being compounded over one mission's worth of it.
    #
    # True charges the difference; see `programme_calendar_multipliers` for
    # the derivation and for why the rig's salvage credit is compounded the
    # OTHER way.  Exactly 1.0 at W = 1, so every single-mission figure in this
    # project is untouched, which is every committed figure except the
    # N = 10 / N = 100 curve.
    #
    # It also makes the programme search two-dimensional.  Campaigns-per-ship
    # was not previously a decision, every lever improved with N, so the
    # optimum was always the top of a fleet band, and the calendar charge is
    # the term that pushes back.  See `programme_options`.
    #
    # False restores 1.15.0 exactly: the calendar multipliers become 1.0, the
    # fleet ladder goes back to one dimension at N = F × trips, and
    # `missions_sharing_rig` goes back to `min(N, trips)`.
    model_programme_calendar:  bool  = True
    # Share of the NRE line already paid for inside the per-kg recurring
    # hardware rate.  If the Module 3 recurring bracket ($100k-$1M/kg) came
    # from regressions on total program cost it would carry a development
    # component, and charging the full OSIRIS-REx $588.5M NRE on top would
    # double-book it.  But spacecost says that bracket has no registered
    # source (it once named NICM and SSCM, neither readable), so 0.30 is a
    # SCENARIO with no derivation (GR rc-518, rc-517).  Set to 0.0 to
    # restore the pre-v1.4.0 behaviour and book both in full.
    nre_recurring_overlap_fraction: float = 0.30
    # COST OF CAPITAL.  Time-value of money: compound up-front costs over
    # mission_duration_yr, bucketed so an end-of-mission line is not inflated
    # by the whole duration.  The rate is Module 3's "Cost of capital (WACC)"
    # row (0.10), not a field here.
    #
    # ⚠️  DEFAULT FALSE as of v1.22.0, and it is the same scope objection as
    # insurance and the learning curve: a discount rate is a statement about
    # whose money this is, and this module does not know.  It prices the
    # marginal physics and hardware of moving a kilogram; 10% compounded over a
    # 5-to-12-year mission is a financing assumption layered on top of that,
    # and it is a LARGE one -- an up-front line is worth roughly twice its face
    # value under it, which is the multiplier v1.20.0 measured on the insurance
    # premium and it applies to every up-front line in the cascade.
    #
    # Two consequences worth knowing before you flip it back:
    #   • it also silences `model_programme_calendar`, whose multipliers are
    #     both exactly 1.0 at wacc = 0 by construction, so the programme's
    #     calendar charge goes with it.  That term IS the time-value of a
    #     programme's span; there is nothing left of it at a zero rate.
    #   • it removes the only term that penalises a long mission for being
    #     long in MONEY.  Duration still binds through the dig, the windows,
    #     the rig's life and `max_mission_duration_yr`, all of which are
    #     physical.
    apply_wacc_compounding:    bool  = False

    # Flat contingency on the whole cost cascade, applied after every other
    # line and before WACC.  0.20 is at or below what NASA missions have
    # actually grown: 12 of the 13 CADRe missions spent as much as or more
    # than the reserves they held at PDR (Whitley & Shinn 2012, NTRS
    # 20120002314), and prior studies put average cost growth at 23-77% (NRC
    # 2010, Controlling Cost Growth of NASA Earth and Space Science Missions).
    contingency_fraction:      float = 0.20

    # ─── VEHICLE / PROPELLANT SELECTION ──────────────────────────────────────
    # None = use everything operational; set lists to restrict candidates.
    candidate_vehicles:        Optional[List[str]] = None
    candidate_propellants:     Optional[List[str]] = None  # and the same, for propellants

    # False admits Stage 3's development and concept rows.  That is where the
    # 10,000 g launchers live, and max_payload_accel_g is what keeps them out
    # once they are admitted.
    operational_vehicles_only: bool = True
    # v1.11.0.  Module 3 v1.9.0 grew the propellant table from 7 rows to 40,
    # and 17 of the additions are development or concept hardware: nuclear
    # thermal, VASIMR, fusion, an Orion pulse drive.  Left ungated, a search
    # that maximises profit would fly every asteroid on antimatter.  This
    # mirrors `operational_vehicles_only` exactly: True keeps the search to
    # propellants that have actually moved a spacecraft.  Retired rows
    # (mercury ion) are excluded either way.
    operational_propellants_only: bool = True

    # ─── DISPLAY ─────────────────────────────────────────────────────────────
    top_n_preview:             int = 20   # rows in the printed top-N ranking
    # Cap on rows evaluated.  0 = evaluate every row, and that is the default
    # as of v1.13.0.
    #
    # It used to default to 5,000, which silently truncated any real run: Stage
    # 1 v1.1.0 can hand this module ~1.55 M asteroids and the old default threw
    # away 99.7% of them without the word "cap" appearing anywhere except one
    # line of stdout.  A cap is a thing you ask for when you want a fast
    # preview, not something a full pipeline run should discover it inherited.
    #
    # ⚠️  Budget before setting this to 0 on a big catalog.  MEASURED
    # 2026-12-19 at cislunar, six physical cores / 12 workers, calc 1.49.10
    # with Stage 4 in Rust and the catalog cache on, on the full
    # 1,596,882-row catalog (run12):
    #     raw, N = 1             418 s     789,182 evaluable rows
    #     raw, searched          445 s
    #     beneficiated, N = 1  1,767 s     803,331 evaluable rows
    #     beneficiated+search  2,052 s     <- BOTH DEFAULT ON since v1.17.0
    # ⚠️  Do NOT read cislunar as the cheapest destination to run: it is the
    # second cheapest.  `lunar_surface` takes 0.73-0.88x these figures and the
    # other six 1.20-2.40x.  All thirty-two cells are in MEASURED_DEST_SECONDS
    # below and in README.md; the figures above are that table's cislunar row,
    # and `MEASURED_CELL_SECONDS` below, which the banners read, holds the
    # same four because run12 measured both.
    #
    # ⚠️  DO NOT BUDGET BY SCALING A SMALL RUN.  Scaling a 20,000-row sample
    # predicted 2.2 h for a raw run that took 42 minutes -- a 3.1x
    # overestimate.  Fixed costs (worker startup, loading the catalog)
    # dominate a small run, and parallel efficiency is much better on a large
    # one, so per-row cost falls sharply with size.  It is not linear.
    #
    # ⚠️  And it misses in BOTH directions: the beneficiated cell sat here as
    # "~2.2 h ESTIMATED" from that same sample's 3.12x ratio, and measured
    # 10.6 h on calc 1.14.0 -- 4.8x the other way.  versions.md's sampling rule
    # is the general statement; the four numbers above are measurements.
    eval_row_cap:              int = 0

    # HOW a cap selects its rows.  Only consulted when eval_row_cap > 0.
    #   "stride", take every Nth row across the whole sorted catalog
    #   "head"   - take the first N rows (the pre-v1.13.0 behaviour)
    #
    # Stride is the default because the catalog reaches this module sorted by
    # semi-major axis, so `head` was never a sample of the catalog; it was the
    # innermost N bodies of it.  At eval_row_cap = 5,000 against a 1.55 M-row
    # catalog that is everything inside roughly 2.1 AU: no outer belt, no
    # Hildas, no Trojans, and a spectral mix skewed hard to S-complex.  Every
    # "quick check before the full run" was being made on a population that
    # does not resemble the full run.
    #
    # Stride keeps the cap deterministic (no RNG, no seed to record) and keeps
    # tied-row ordering stable, which the parallel path depends on -- see the
    # `imap` note about pandas' non-stable quicksort in v1.10.1.
    eval_row_sampling:         str = "stride"

    # ─── PARALLEL EVALUATION  (v1.10.1) ──────────────────────────────────────
    # Every asteroid is evaluated independently of every other one, so the main
    # loop is embarrassingly parallel -- and until v1.10.1 it ran on a single
    # core regardless of the machine.  A full beneficiated destination took
    # ~2,120 s that way on twelve idle threads.
    #
    #   0  - auto.  One worker per logical CPU, scaled down when there are too
    #        few asteroids to repay the spawn cost (no fork on Windows, so each
    #        worker is a fresh interpreter plus a pandas import).
    #   1  - force the serial path.  Use it to profile, or when an outer
    #        harness already runs one process per destination and the cores are
    #        spoken for.
    #  >1  - exactly that many workers, clamped to the CPU count.
    #
    # The answer does not depend on this setting.  Chunks are consumed in
    # submission order, so the result list -- and therefore the output CSV,
    # including the order of any profit_usd ties -- is what the serial loop
    # produced.  That was checked rather than assumed, two ways:
    #   • serial and parallel run over the same rows, CSVs compared by sha256
    #     -- cislunar beneficiated (1,200 and 6,000 rows), earth_surface raw
    #     (4,000 rows, 10 workers), mars_surface beneficiated (2,500 rows,
    #     8 workers, so the separate heliocentric transfer is exercised too).
    #     Byte-identical, all three.
    #   • the full catalog through master.py reproduced the committed table
    #     exactly: cislunar 22.9336x beneficiated (7753, B, 5.405x) and
    #     31.8269x raw.
    # If you change anything in the search, re-run the first of those before
    # trusting a parallel number.
    parallel_workers:          int = 0

    # Skip (vehicle × propellant × return mode × propellant sourcing) candidates
    # that provably cannot close their mass budget, instead of proving it again
    # inside the sizing loop for every power source and every concentration
    # ratio.  See `_combo_can_close` for why this is exact rather than a
    # heuristic: it is the loop's OWN first iteration, evaluated in closed form.
    #
    # The answer does not depend on this setting.  A candidate it prunes is one
    # `max_return_payload_kg` would have reported infeasible on entry, so there
    # is no mission behind it to lose: measured on 68,136 (combo × dv × ISRU)
    # tuples across both settings at cislunar, zero of the pruned candidates
    # produced a result when solved in full.
    #
    # Turn it OFF to check that claim on a population this repo has not tried,
    # or to profile the unpruned search.  Do not turn it off because a number
    # looks wrong; if pruning ever changes an output, that is a BUG in the
    # pre-filter and the two builds should be diffed column by column.
    prune_infeasible_combos:   bool = True

    # Skip a (vehicle × propellant × return mode × propellant sourcing × power
    # source) combo whose best possible result cannot beat the body's best so
    # far (v1.41.0).  `_combo_key_bound` prices a ceiling on what the combo can
    # earn and a floor on what it must cost, over every concentration ratio,
    # repair and programme rung, and a result only ever replaces the incumbent
    # on a strictly better key, so a skipped combo had nothing to offer.  On
    # stride samples it skipped 57-60% of combos at every destination tried and
    # ran 2.3-3.1x faster; a sample does not predict a full cell.
    #
    # The answer does not depend on this setting, PROVIDED the bound is
    # admissible, and that is a proof rather than a measurement: a floor that
    # is occasionally too high drops a winner without changing the row count,
    # and a 120-row hash did not see one 1.6x too high.  `verify.py` check 8
    # asserts the bound on every solve and every rung and must catch a planted
    # one; check 2 diffs this on and off.  It switches itself off when
    # `apply_wacc_compounding` is on, which its proof does not cover.  Turn it
    # off to check that claim, or to profile the full search.
    prune_dominated_combos:    bool = True

    # Skip the market-capped sale of a programme rung that cannot beat the
    # ladder's best rung so far (v1.42.0).  The rung's cost is priced exactly
    # and its revenue at `_rung_gross_ceiling`, the most any market-capped
    # sale of the mission can fetch, and a rung replaces the ladder's best only
    # on a strictly better key, so a skipped rung had nothing to offer.  Acts
    # under `capacity_cap` on a searched programme only, and only on a rung
    # whose ceilings bind, so where none binds (earth_surface) it neither
    # saves nor costs anything.
    #
    # The answer does not depend on this setting, PROVIDED the ceiling is
    # admissible, which is a proof in that function's docstring.  `verify.py`
    # check 8 holds every capped sale to it and must catch a planted one;
    # check 2 diffs this on and off.  Turn it off to check that claim, or to
    # profile the full ladder.
    prune_dominated_rungs:     bool = True

    # ─── PIPELINE VERSION ────────────────────────────────────────────────────
    # Stamped into every output CSV, and the only way to tell which code
    # produced a given catalog.  BUMP IT when a change moves any number a run
    # produces.  The rule is ONE-DIRECTIONAL: changing a number means bumping,
    # and a bump does NOT mean a number changed, which is why nothing may read
    # a version as evidence that a result moved.
    # THE CHANGELOG IS versions.md, NOT THIS COMMENT.  It used to be 1,328 lines
    # of release notes sitting right here, a second copy of a record versions.md
    # already held, which is the documentation form of the defect this project
    # keeps cataloguing; it was also what the dashboard rendered as this field's
    # help text, because ui_meta scrapes a field's comment block.  Moved out on
    # 2026-09-02.  Two places to write, neither of them here:
    #     versions.md > Releases            what the release did, and what it
    #                                       measured to say so
    #     versions.md > Module changelogs   this module's own stamp-by-stamp
    #                                       record: Stage 4 changelog
    pipeline_version: str = "1.50.0"


# ═════════════════════════════════════════════════════════════════════════════
#  MEASURED RUNTIME: the ONE place these numbers live
# ═════════════════════════════════════════════════════════════════════════════
# Wall clock for all thirty-two cells of run12: every destination at both ore
# states and both programme settings, full 1,596,882-row catalog
# (`data-2026-12-03`), six physical cores / 12 workers, calc 1.49.10 at master
# 1.99.9, Stage 4 in Rust with the catalog cache on, measured 2026-12-19/20 in
# one unattended 16-hour run.  The per-cell records are committed in
# `campaign/logs/run12_alldest_calc-1.49.10.progress.json`.  The same table is in
# README.md under "What a first run costs", and `verify_docs.py` check 9 holds
# every cell of it to this dict.
#
# 🚨  EVERY user-facing quote of these ratios DERIVES from here: the --help text
# and run banner in run_pipeline.py, the MASTER CONFIG READY banner in
# master.py, and the sidebar estimate in ui.py.
# They used to be five hand-copied literals, and they went stale together: the
# superseded 1.16.0 figures ("~7x" beneficiation, "~3x" the programme search)
# were still being PRINTED TO THE USER ON EVERY RUN three releases after the
# measurement that retired them.  A banner is the most-read copy of a number in
# this project and was the least checked.  Re-measure, edit here, and every
# consumer moves with it.
#
# 🚨  CISLUNAR IS NOT THE CHEAPEST DESTINATION TO RUN.  `lunar_surface` is
# cheaper on all four cells (0.73x to 0.88x of cislunar in this campaign), and
# the span away from cislunar on the default cell is 0.73x to 2.27x, so a
# destination factor is a RANGE THAT STRADDLES ONE, not a penalty.  This
# comment said otherwise until 2026-09-15; the claim was a summary nobody
# re-derived and it had spread to six files.  Derive it from this table (see
# `dest_cost_span`) rather than typing it again.
#
# The campaigns this replaced (run10 at calc 1.48.0, Rust before the native
# search; the 2026-09 seven-destination one at calc 1.21.2, Python) are in
# versions.md with their figures; a ratio between two campaigns is a
# cross-release ratio and is not one this table answers.
MEASURED_DEST_CALC = "1.49.10"         # the release the campaign below ran at
MEASURED_DEST_SECONDS: Dict[str, Tuple[int, int, int, int]] = {
    # destination: (raw N=1, raw searched, benef N=1, benef + searched)
    # Ordered cheapest-default-cell first, which is NOT the delivery-cost order.
    "lunar_surface": (   366,    382,  1_385,  1_507),
    "cislunar":      (   418,    445,  1_767,  2_052),
    "earth_surface": (   504,    581,  2_287,  2_710),
    "geo":           (   505,    534,  3_049,  3_118),
    "mars_surface":  (   525,    568,  2_549,  3_241),
    "leo":           (   548,    555,  2_896,  3_287),
    "gto":           (   622,    674,  3_359,  4_144),
    "mars_orbit":    (   624,    674,  4_235,  4_660),
}

# The four cislunar cells, by (use_beneficiation, optimise_programme_scale),
# AT THE CURRENT RELEASE: what a run costs today, which is what every banner
# needs.  `verify_docs.py` check 9 reads them from the campaign log in
# `campaign/logs/` rather than trusting these four digits.
#
# 🚨  NEVER DERIVE THIS FROM THE CISLUNAR ROW ABOVE, OR THAT ROW FROM THIS.
# The row above belongs to a campaign (every destination at one release),
# these four to whichever release last measured the cislunar cells.  They
# agree at calc 1.49.10 only because one campaign (run12) measured both; the
# next cislunar re-measurement moves these and must leave the campaign alone.
#
# The shape, which is what the two banner ratios print:
#
#     ratio                       calc 1.21.2   calc 1.22.0   calc 1.48.0   calc 1.49.8   calc 1.49.10
#                                                               (Rust)        (native loop) (CSV, cache)
#     beneficiation, searched        3.42x         8.11x          7.92x         3.79x         4.61x
#     programme search, raw          3.05x         1.96x          1.03x         1.10x         1.06x
#     both on, against raw N = 1    10.43x        15.89x          8.19x         4.19x         4.91x
#
# ⚠️  THE COLUMNS ARE DIFFERENT RELEASES MEASURED IN DIFFERENT SESSIONS, so
# the table says what each release cost, not what moved the shape between
# them (versions.md, "Runtime: NOT measured", scores what a cross-session
# ratio is worth).  The programme search costing almost nothing on raw ore
# at 1.48.0 is consistent with the rung bound (calc 1.42.0) and the ladder
# running in Rust, and was not separately measured.
#
# ⚠️  AT 1.49.8 A CELL HAS A FIXED SERIAL COST THAT SHAPES THESE RATIOS: about
# 47 s loading the catalog before the pool starts and about 130 s after the
# last chunk (the parent building, sorting and writing the result frame),
# timed from the run11 logs.  That is about a third of a raw cell and under a
# tenth of a beneficiated one, so the beneficiation ratio fell mostly because
# the per-row work fell, and partly because a fixed cost now sits on both
# sides of it.  calc 1.49.9 (the native CSV writer) and 1.49.10 (the catalog
# cache, on in run12) cut that fixed cost: the raw cell lost 113 s and the
# default cell 169 s against 1.49.8, so the beneficiation ratio ROSE again
# because the raw side shrank more.  The fixed cost was not re-timed.
MEASURED_CELL_CALC = "1.49.10"         # the release these four were measured at
MEASURED_CELL_SECONDS: Dict[Tuple[bool, bool], int] = {
    (False, False):     418,   # ore, one mission
    (False, True):      445,   # ore, searched
    (True,  False):   1_767,   # concentrate, N = 1
    (True,  True):    2_052,   # both <- DEFAULT ON
}
MEASURED_CELL_ROWS = 1_596_882   # catalog the cells above were measured on


def measured_cell_provenance(current_version: str = None) -> str:
    """" (measured at calc X)" when the cells above are behind the running code.

    Empty when they are current, so a banner reads cleanly on the common path
    and grows a stamp exactly when the figure it prints stops belonging to the
    release printing it.  This file's own rule everywhere else is that a wall
    clock is only ever true of the release it names; a banner that quotes one
    without naming a release is relying on somebody having re-measured.
    """
    if current_version is None:
        current_version = CalcConfig.pipeline_version
    if current_version == MEASURED_CELL_CALC:
        return ""
    return " (measured at calc %s)" % MEASURED_CELL_CALC


def expected_cell_seconds(destination: str, beneficiated: bool = True,
                          search: bool = True) -> Optional[int]:
    """Best available wall clock for one cell, per destination.

    Cislunar comes from `MEASURED_CELL_SECONDS` (calc `MEASURED_CELL_CALC`) and
    every other destination from `MEASURED_DEST_SECONDS` (the campaign at
    calc `MEASURED_DEST_CALC`), because that is the newest measurement each
    one has.  This is
    what the launcher menus quote before somebody commits an afternoon.

    None for a destination that has never been run on the full catalog (`gto`
    from master v1.54.0 until the 2026-11/12 campaign): it has no row, by the rule that a row is added only
    once a cell is measured, and a KeyError here would crash the reader that
    asked instead of letting it say there is no figure.

    🚨  NEVER TAKE A RATIO OF TWO OF THESE.  Two destinations can come back
    from different releases, and a cross-release ratio is the arithmetic this
    project has failed at repeatedly.  `dest_cost_span` exists for that
    question and deliberately reads the campaign table alone, so every
    destination in it shares one release.
    """
    if destination == "cislunar":
        return MEASURED_CELL_SECONDS[(bool(beneficiated), bool(search))]
    if destination not in MEASURED_DEST_SECONDS:
        return None
    i = (2 if beneficiated else 0) + (1 if search else 0)
    return MEASURED_DEST_SECONDS[destination][i]


def dest_cost_span(beneficiated: bool = True, search: bool = True,
                   base: str = "cislunar"):
    """What a cell costs at the other destinations, relative to `base`.

    Returns `((ratio, name), (ratio, name))` -- cheapest and dearest of every
    destination except `base`, on the cell named by the two flags.  On the
    default cell that is `((0.73, "lunar_surface"), (2.27, "mars_orbit"))`.

    ⚠️  THE LOW END IS BELOW ONE, and that is the whole reason this exists.
    The hand-typed `_DEST_FACTOR = (2.2, 3.0)` it replaced was introduced as
    "how much longer the others run", which assumes a penalty; `lunar_surface`
    is FASTER than cislunar on all four cells.  Callers that print this must
    say "span", not "slower".

    The NAMES come back with the ratios so a caller never has to re-derive
    which destination is which, which is how a second copy of this table would
    get started.
    """
    i = (2 if beneficiated else 0) + (1 if search else 0)
    ref = float(MEASURED_DEST_SECONDS[base][i])
    other = sorted((v[i] / ref, d)
                   for d, v in MEASURED_DEST_SECONDS.items() if d != base)
    return other[0], other[-1]


def beneficiation_cost_ratio(search: bool = False) -> float:
    """How much longer a beneficiated pass takes than a raw one, same search."""
    return (MEASURED_CELL_SECONDS[(True, search)]
            / MEASURED_CELL_SECONDS[(False, search)])


def programme_search_cost_ratio(beneficiated: bool = False) -> float:
    """How much longer the programme search takes than N = 1, same ore."""
    return (MEASURED_CELL_SECONDS[(beneficiated, True)]
            / MEASURED_CELL_SECONDS[(beneficiated, False)])


CONFIG = CalcConfig()
os.makedirs(CONFIG.output_dir, exist_ok=True)

print(f"OK  Configuration loaded - output dir: {CONFIG.output_dir}")
print(f"    Hardware       : {CONFIG.mining_hardware_kg:,.0f} kg mining rig "
      f"+ {CONFIG.return_vehicle_dry_kg:,.0f} kg return-capsule dry")
print(f"    Mining cap     : {CONFIG.max_mining_fraction:.0%} of asteroid mass per mission")
# Default ON as of v1.17.0, and the cost is quoted from MEASURED_CELL_SECONDS
# rather than typed, so a re-measurement cannot leave this banner behind.
print(f"    Beneficiation  : "
      + ("concentrate, ~%.1fx the runtime of a raw pass%s "
         "(search also prices not concentrating at all)"
         % (beneficiation_cost_ratio(CONFIG.optimise_programme_scale),
            measured_cell_provenance(CONFIG.pipeline_version))
         if CONFIG.use_beneficiation else
         "off - run-of-mine ore at bulk grade"))
print(f"    Return mode    : "
      f"{'aerocapture available (per-asteroid dv saving vs TPS mass)' if CONFIG.use_aerocapture_return else 'propulsive only'}")
print(f"    ISRU           : {'available where the rock has water' if CONFIG.use_isru_return_propellant else 'off'}")
print(f"    Architecture   : "
      f"{'searched per asteroid' if CONFIG.optimise_architecture_per_asteroid else 'fixed by config'}")
print(f"    Contingency    : {CONFIG.contingency_fraction:.0%}  |  "
      f"NRE amortised over {CONFIG.nre_amortization_missions} mission(s)")
print(f"    Programme      : "
      + ("(fleet <= %d) x (campaigns/ship) searched; N follows (~%.1fx runtime%s)"
         % (CONFIG.max_fleet_ships,
            programme_search_cost_ratio(CONFIG.use_beneficiation),
            measured_cell_provenance(CONFIG.pipeline_version))
         if CONFIG.optimise_programme_scale else
         f"fixed at N = {CONFIG.nre_amortization_missions} "
         f"(set optimise_programme_scale to search it)"))
print(f"    Insurance      : "
      + ("third-party liability + launch insurance charged"
         if CONFIG.charge_insurance else
         "NOT charged - premiums are out of scope for a marginal-cost model"))
# v1.22.0.  The calendar term is time-value, so it is INERT at a zero rate
# however this flag is set: `programme_calendar_multipliers` returns (1.0, 1.0)
# when wacc <= 0, by construction.  A banner that said "charged" while the
# cost of capital was off would be the most-read stale number in the project,
# which is the failure this repo has already shipped once.
print(f"    Calendar       : "
      + ("NOT charged (model_programme_calendar off - reproduces 1.15.0)"
         if not CONFIG.model_programme_calendar else
         "programme span charged - amortised NRE and rig compound over "
         "T + (W-1)xcadence" if CONFIG.apply_wacc_compounding else
         "on, but INERT - it is time-value, and the cost of capital is off"))
print(f"    Cost of capital: "
      + ("up-front lines compounded over the mission, bucketed by when spent"
         if CONFIG.apply_wacc_compounding else
         "NOT charged - a discount rate is out of scope for a marginal-cost "
         "model"))
print(f"    Reliability    : "
      + ("expected revenue x P(launch) x P(cruise) x P(mining); costs in full"
         if CONFIG.model_reliability else
         "NOT charged - the run answers what it costs IF IT WORKS"))
print(f"    Learning curve : "
      + ("Crawford learning curve at %.0f%% on recurring hardware"
         % (CONFIG.learning_curve_rate * 100.0)
         if CONFIG.model_learning_curve else
         "NOT applied - no serial-production discount"))
print(f"    Market         : {CONFIG.market_model}"
      + ("" if CONFIG.market_model != "capacity_cap" else
         (" - surplus over a ceiling sells at %.0f%% of price"
          % (CONFIG.surplus_price_fraction * 100.0)
          if CONFIG.sell_surplus_at_discount else
          " - surplus over a ceiling is abandoned")))


# ─────────────────────────────────────────────────────────────────────────────
# CATALOG LOADER  (reads Module 1, 2, 3 CSVs)
# ─────────────────────────────────────────────────────────────────────────────
def _load_csv(path: str, label: str, cache: bool = False) -> pd.DataFrame:
    """Read a CSV with friendly error reporting.

    ⚠️  v1.17.7: `low_memory=False`, and it is about DETERMINISM rather than
    memory.  The default reader infers each column's dtype from CHUNKS, so the
    dtype it lands on depends on how the values happen to be distributed across
    them, which is the same "the dtype depends on the data" hazard that cost
    NEOWISE four releases, one level lower down.  It also emitted
    `DtypeWarning: Columns (3,22) have mixed types` on every single load of the
    1.55 M-row catalog (`is_neo` and `source_jpl`, both bool-plus-NaN), and a
    warning that always fires is a warning nobody reads; this file's own rule
    against suppressing warnings in `catalog.py` cuts the same way here: remove
    the cause so a real one stands out.

    ⚠️  Taken only because it was MEASURED neutral, not because it looks safe:
    on the real 1,555,667-row catalog, single-pass against chunked inference
    gives **0 of 46 columns with a different dtype and 0 with a different
    value**.  A dtype change here would propagate into the mass cascade, which
    is exactly the class of "harmless cleanup" this file keeps declining, so
    if the catalog's schema changes, re-measure before assuming it still holds.

    `cache` (the asteroid catalog only): read through `_read_catalog_csv`,
    which serves the same frame from `ECONOMICSPACE_CATALOG_CACHE` when set.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"{label} not found at {path}: has the upstream module been run?"
        )
    if cache:
        df, how = _read_catalog_csv(path)
    else:
        df, how = pd.read_csv(path, low_memory=False), ""
    print(f"       {label:28s} {len(df):>7,} rows  <-  {path}")
    if how:
        print(f"       {'':28s} {how}")
    return df


# ─────────────────────────────────────────────────────────────────────────────
# master v1.99.9: the parsed asteroid catalog, cached between runs (opt-in)
# ─────────────────────────────────────────────────────────────────────────────
# At calc 1.49.9 parsing the 2.5 GB catalog was about 41 s of every cell, in
# the parent before the pool starts, and every cell of a campaign parses the
# same file.  With `ECONOMICSPACE_CATALOG_CACHE` naming a directory, the frame
# `pd.read_csv(path, low_memory=False)` returned is pickled there, and the next
# run unpickles it while a thread hashes the CSV: about 8 s in all.
#
# 🚨  THE FRAME IS THE CONTRACT, NOT THE FILE: a pickle round-trips every
# float bit for bit and every Python object as its own type, so a hit hands
# the loader exactly the frame `read_csv` would.  An entry is trusted only
# when its record names the CSV's sha256 NOW and the pickle's own sha256 as
# read, under the same pandas, numpy and Python (a pickle is not portable
# across them: pandas 3 parses text as `str`, pandas 2 as `object`); anything
# else reads the CSV and rewrites the entry.  The record is removed before an
# entry is rewritten and written after it, so a pickle a crash left behind is
# never trusted.  `campaign/catalog_cache_check.py` holds all of this.
#
# Off unless the variable is set.  Point it at a LOCAL directory you own: an
# entry is about 1.6 GB under pandas 2 and 3.3 GB under pandas 3 (it pickles
# text as `str`), and it is unpickled, so never at a shared or synced
# one.  Each catalog's older entries are deleted when a new one is written.
_CATALOG_CACHE_ENV = "ECONOMICSPACE_CATALOG_CACHE"
_CATALOG_CACHE_FORMAT = 1       # bump when what an entry holds changes


def _file_sha256(path: str) -> str:
    """The sha256 of a file, read 16 MB at a time."""
    import hashlib  # noqa: PLC0415  (only here)
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 24), b""):
            h.update(chunk)
    return h.hexdigest()


class _HashingFile:
    """A binary file that hashes every byte read or written through it (the
    methods pickle calls; no `peek`, so no byte is seen twice)."""

    def __init__(self, fh, h):
        """Wrap `fh`; `h` is the hashlib object every byte goes through."""
        self._fh, self.h = fh, h

    def read(self, n=-1):
        """`fh.read`, hashed."""
        b = self._fh.read(n)
        self.h.update(b)
        return b

    def readline(self, n=-1):
        """`fh.readline`, hashed."""
        b = self._fh.readline(n)
        self.h.update(b)
        return b

    def readinto(self, buf):
        """`fh.readinto`, hashed."""
        n = self._fh.readinto(buf)
        self.h.update(memoryview(buf).cast("B")[:n])
        return n

    def write(self, b):
        """`fh.write`, hashed."""
        self.h.update(b)
        return self._fh.write(b)


def _catalog_cache_prefix(path: str) -> str:
    """Every entry of one CSV starts with this: its name and a hash of its
    full path, so two catalogs of one name in two folders keep apart."""
    import hashlib  # noqa: PLC0415  (only here)
    where = os.path.normcase(os.path.abspath(path)).encode("utf-8")
    return "%s.%s." % (os.path.basename(path),
                       hashlib.sha256(where).hexdigest()[:12])


def _catalog_cache_stem(path: str, cache_dir: str) -> str:
    """The cache entry's path without its suffix: the CSV's name, folder,
    size and mtime, and the versions a pickle of its frame depends on."""
    st = os.stat(path)
    return os.path.join(cache_dir, "%s%d.%d.pandas-%s.numpy-%s.py%d%d.f%d" % (
        _catalog_cache_prefix(path), st.st_size, st.st_mtime_ns,
        pd.__version__, np.__version__, sys.version_info[0],
        sys.version_info[1], _CATALOG_CACHE_FORMAT))


def _read_catalog_csv(path: str) -> Tuple[pd.DataFrame, str]:
    """`pd.read_csv(path, low_memory=False)`, from the cache where it holds it.

    Returns the frame and a line saying where it came from ("" with the cache
    off).  A cache that cannot be read or written costs a parse, never a run.
    """
    import hashlib  # noqa: PLC0415  (only here)
    import pickle  # noqa: PLC0415
    import threading  # noqa: PLC0415
    cache_dir = os.environ.get(_CATALOG_CACHE_ENV, "").strip()
    if not cache_dir:
        return pd.read_csv(path, low_memory=False), ""
    stem = _catalog_cache_stem(path, cache_dir)
    box: Dict[str, Any] = {}

    def _hash() -> None:
        """The CSV's sha256 into `box`, or the exception that stopped it."""
        try:
            box["sha"] = _file_sha256(path)
        except BaseException as exc:          # re-raised below, on this thread
            box["err"] = exc

    hasher = threading.Thread(target=_hash, name="catalog-sha256")
    hasher.start()
    df = record = got = None
    try:
        with open(stem + ".sha256", encoding="ascii") as fh:
            record = fh.read().split()
        with open(stem + ".pkl", "rb") as fh:
            hf = _HashingFile(fh, hashlib.sha256())
            df = pickle.load(hf)
            if fh.read(1) == b"":                 # every byte was the pickle's
                got = hf.h.hexdigest()
    except Exception:                         # absent, partial or unreadable
        df = None
    hasher.join()
    if "err" in box:
        raise box["err"]
    sha = box["sha"]
    if (isinstance(df, pd.DataFrame) and got is not None
            and record == ["csv", sha, "pkl", got]):
        return df, f"parsed copy from {_CATALOG_CACHE_ENV} (csv sha256 {sha[:16]})"
    df = pd.read_csv(path, low_memory=False)
    try:
        _write_catalog_cache(path, stem, df, sha)
        how = f"parsed and saved to {_CATALOG_CACHE_ENV} (csv sha256 {sha[:16]})"
    except OSError as exc:
        how = f"parsed; {_CATALOG_CACHE_ENV} not written ({exc})"
    return df, how


def _write_catalog_cache(path: str, stem: str, df: pd.DataFrame,
                         sha: str) -> None:
    """Write one entry (record removed, pickle, record), each file through a
    rename, and delete this CSV's other entries (other sizes or mtimes)."""
    import hashlib  # noqa: PLC0415  (only here)
    import pickle  # noqa: PLC0415
    cache_dir = os.path.dirname(stem)
    os.makedirs(cache_dir, exist_ok=True)
    if os.path.exists(stem + ".sha256"):
        os.remove(stem + ".sha256")
    tmp = "%s.pkl.%d.tmp" % (stem, os.getpid())
    with open(tmp, "wb") as fh:
        hf = _HashingFile(fh, hashlib.sha256())
        pickle.dump(df, hf, protocol=5)
    os.replace(tmp, stem + ".pkl")
    tmp = "%s.sha256.%d.tmp" % (stem, os.getpid())
    with open(tmp, "w", encoding="ascii", newline="\n") as fh:
        fh.write("csv %s\npkl %s\n" % (sha, hf.h.hexdigest()))
    os.replace(tmp, stem + ".sha256")
    st = os.stat(path)
    mine = _catalog_cache_prefix(path)
    keep = "%s%d.%d." % (mine, st.st_size, st.st_mtime_ns)
    for name in os.listdir(cache_dir):
        if name.startswith(mine) and not name.startswith(keep):
            try:
                os.remove(os.path.join(cache_dir, name))
            except OSError:
                pass


def _parse_minerals_list(cell):
    """Round-trip `comp_minerals` from CSV string back to a Python list.

    Module 1 writes a list-of-strings to CSV; pandas reads it back as a
    string like "['phyllosilicates', 'magnetite']".  We use ast.literal_eval
    because it safely handles None / NaN / empty-list / nested-quotes
    without exec'ing arbitrary code.
    """
    if cell is None or (isinstance(cell, float) and np.isnan(cell)):
        return []
    if isinstance(cell, list):
        return cell
    try:
        result = ast.literal_eval(cell)
        return list(result) if isinstance(result, (list, tuple)) else []
    except (ValueError, SyntaxError):
        return []


def _parse_minerals_column(col: pd.Series) -> pd.Series:
    """`_parse_minerals_list` over a whole column, priced by DISTINCT value.

    v1.17.4.  Composition is assigned from the spectral taxonomy, so this
    column takes **25 distinct values over the full 1,555,667-row catalog**, 
    and it was being `ast.literal_eval`'d once per ROW.  1.55 million parses to
    produce twenty-five answers, measured at **~28 s**: more than the 862 MB
    CSV read that precedes it, more than `integrity_check`, and more than the
    entire mission search on any sample-sized run.

    Nobody had profiled the LOAD.  Every performance release in this project
    (`1.10.1`, `1.14.1`, `1.14.2`, `1.17.1`, `1.17.2`) went after the search,
    because that is where a full-catalog run spends its hours, and a fixed
    ~30 s that a full run can ignore is most of the wall clock of the 150- and
    400-row cells this project actually verifies itself on.

    Same shape as every other memo here (`_OPS_CACHE`, `_PHASE_ORDER_CACHE`,
    `_ops_sizing_constants`): the loop was never the cost, the repetition was.

    ⚠️  Each row gets its OWN list rather than a shared one.  Nothing in this
    module mutates the column; `integrity_check` is its only reader and it
    only iterates, but a 62,000-way alias on a mutable object is exactly the
    quiet kind of trap this repo keeps finding, and 1.55 M list copies cost
    ~0.4 s against the ~28 s the parse cost.  Buy the safety.

    `factorize` rather than `unique` + `map` because it is total: NaN is a
    code like any other, so a missing composition cannot fall through a dict
    lookup that `nan != nan` would break.
    """
    codes, uniques = pd.factorize(col, use_na_sentinel=False)
    parsed = [_parse_minerals_list(u) for u in uniques]
    return pd.Series([list(parsed[c]) for c in codes],
                     index=col.index, name=col.name)


# Which module WRITES each catalog, by its name in the `modules` package.
# `stamp_check` reads this to compare a CSV against the code that produced it;
# before v1.19.1 it compared every one of them against Module 3, so `asteroids`
# (1.1.0) and `minerals` (1.7.1) could never match and the check fired on every
# run.
#
# The owning module is looked up in `sys.modules` rather than imported: under
# `master.py` all four are already imported, and a standalone `calc.py` has
# none of them, so its comparisons are skipped.  See `stamp_check`.
_CATALOG_PROVENANCE: Dict[str, Tuple[int, str]] = {
    "asteroids":   (1, "catalog"),
    "minerals":    (2, "mineral_value"),
    "vehicles":    (3, "transportation"),
    "propellants": (3, "transportation"),
    "delta_v":     (3, "transportation"),
    "ops":         (3, "transportation"),
}


def load_all_catalogs(config: CalcConfig) -> Dict[str, pd.DataFrame]:
    """Load and lightly normalise the three upstream catalogs."""
    print("\n  Loading upstream catalogs ...")

    transport_dir = os.path.join(config.input_dir, config.transportation_subdir)

    catalogs = {
        "asteroids": _load_csv(
            os.path.join(config.input_dir, config.asteroid_catalog_file),
            "Module 1 asteroid catalog", cache=True,
        ),
        "minerals": _load_csv(
            os.path.join(config.input_dir, config.mineral_catalog_file),
            "Module 2 mineral catalog",
        ),
        "vehicles": _load_csv(
            os.path.join(transport_dir, config.launch_vehicles_file),
            "Module 3 launch vehicles",
        ),
        "propellants": _load_csv(
            os.path.join(transport_dir, config.propellants_file),
            "Module 3 propellants",
        ),
        "delta_v": _load_csv(
            os.path.join(transport_dir, config.delta_v_segments_file),
            "Module 3 Δv segments",
        ),
        "ops": _load_csv(
            os.path.join(transport_dir, config.operational_costs_file),
            "Module 3 operational costs",
        ),
    }

    # v1.19.1: the provenance map must name every catalog and no others, or
    # `stamp_check` silently stops checking whichever one was added without it.
    # Asserted here rather than in the check, because HERE is where the two can
    # drift apart: this dict is the definition and the map is the description.
    assert set(catalogs) == set(_CATALOG_PROVENANCE), (
        "load_all_catalogs and _CATALOG_PROVENANCE disagree about: %s"
        % sorted(set(catalogs) ^ set(_CATALOG_PROVENANCE)))

    # v1.24.0: the phase switch is decided HERE, once, rather than in every
    # function that values a body.  With it off the column is gone, so each of
    # them takes the pre-1.24.0 branch, and no entry point that loads through
    # this function can run half of each model.
    #
    # v1.26.0: and which of the two phase columns, decided the same way.  At
    # most ONE survives this block, so every reader downstream asks
    # `_row_phases_text` and gets the column the run chose, never a mix.
    asteroids = catalogs["asteroids"]
    detailed = (getattr(config, "model_detailed_phases", True)
                and _DETAILED_COL in asteroids.columns)
    if not getattr(config, "model_mineral_phases", True):
        gone = [c for c in (_PHASES_COL, _DETAILED_COL) if c in asteroids.columns]
        if gone:
            catalogs["asteroids"] = asteroids.drop(columns=gone)
            print(f"       model_mineral_phases off: {', '.join(gone)} ignored, "
                  f"four coarse fractions only")
    elif detailed:
        catalogs["asteroids"] = asteroids.drop(
            columns=[c for c in (_PHASES_COL,) if c in asteroids.columns])
        catalogs["asteroids"][_DETAILED_COL] = (
            catalogs["asteroids"][_DETAILED_COL].astype("category"))
        print(f"       detailed phases: {_DETAILED_COL} read, {_PHASES_COL} ignored")
    elif _PHASES_COL in asteroids.columns:
        if _DETAILED_COL in asteroids.columns:
            catalogs["asteroids"] = asteroids.drop(columns=[_DETAILED_COL])
            print(f"       model_detailed_phases off: {_DETAILED_COL} ignored")
        # ~29 distinct JSON strings across 1.57 M rows: 367 MB as one Python
        # string per row, 1.6 MB as a category (measured on data-2026-09-29),
        # and ~2 s of the read either way.  Same values, so no answer moves;
        # a row still hands `_row_phases` a str, or NaN for Unknown.
        catalogs["asteroids"][_PHASES_COL] = (
            catalogs["asteroids"][_PHASES_COL].astype("category"))

    # v1.25.0: the refinery switch, decided HERE for the same reason as the
    # phase switch above.  With it on, the minerals table's price column
    # becomes the price BEFORE Stage 2's refining deduction, and the net
    # figure is kept beside it for the one decision that still reads it: which
    # way each mineral is sold.  Every reader of `price_usd_per_kg` then sees
    # the gross price without being told, which is the point: the knapsack,
    # the market sale and the reported value all value what the flown
    # refinery produces.  A Stage 2 table without the columns (older than
    # mineral_value 1.11.0, or priced for `earth_surface`) leaves it off.
    minerals = catalogs["minerals"]
    if (getattr(config, "model_refinery", True)
            and all(c in minerals.columns for c in _REFINING_COLS)):
        minerals = minerals.copy()
        minerals[_NET_PRICE_COL] = minerals["price_usd_per_kg"]
        minerals["price_usd_per_kg"] = minerals["price_before_processing_usd_per_kg"]
        catalogs["minerals"] = minerals
        print("       model_refinery on: prices before the refining "
              "deduction; the refinery is flown")

    # Parse Module 1's comp_minerals list-column back into actual lists
    if "comp_minerals" in catalogs["asteroids"].columns:
        catalogs["asteroids"]["comp_minerals"] = _parse_minerals_column(
            catalogs["asteroids"]["comp_minerals"]
        )

    return catalogs


# ─────────────────────────────────────────────────────────────────────────────
# CROSS-MODULE INTEGRITY CHECK
# ─────────────────────────────────────────────────────────────────────────────
def market_config_check(config: CalcConfig) -> None:
    """Refuse a `surplus_price_fraction` outside [0, 1] (v1.22.0).

    A surplus is mass sold PAST a market ceiling, so a fraction above 1.0 says
    a kilogram is worth more for being unsellable, which is not a market model
    anyone means.  It is refused rather than clamped for the reason
    `_market_mode` refuses an unrecognised `market_model`: a silent fallback
    here prices a whole campaign against a model nobody chose, and the only
    symptom is numbers that look slightly generous.

    🚨  AND IT IS NOT MERELY MEANINGLESS, IT INVERTS AN INVARIANT.  The tiered
    knapsack identifies a phase's full-price tier as the first time that phase
    is reached, which is the same question as "the dearer of its two tiers"
    only while the discount is at most full price.  Above 1.0 the discounted
    tier sorts first and draws the market allowance, and the capped load comes
    out worth MORE than the uncapped one -- measured at 1.5 as 945,000 against
    an uncapped 900,000.  That is exactly what `verify.py` check 7 exists to
    catch, so it must not be reachable by configuration.

    Negative is refused on the same line and for a duller reason: it would pay
    the programme to overproduce.
    """
    frac = float(getattr(config, "surplus_price_fraction", 0.0))
    if not 0.0 <= frac <= 1.0:
        raise ValueError(
            "surplus_price_fraction must be between 0.0 and 1.0, not %r. "
            "It is what a kilogram past a market ceiling fetches as a "
            "fraction of the full price; 0.0 is v1.21.0's hard wall and 1.0 "
            "removes the ceiling entirely." % (frac,))


def destination_check(catalogs: Dict[str, pd.DataFrame], config: CalcConfig) -> None:
    """Verify Module 2 priced the material for the destination Module 4 flies to.

    This is the one cross-module mismatch that silently produces a
    plausible-looking but meaningless answer.  Module 2 stamps every row with
    the destination it priced for; if that disagrees with the architecture
    this module is about to cost, the run pairs (say) cislunar-depot prices
    with a re-entry-capsule mission; exactly the inconsistency the
    destination field exists to prevent.
    """
    minerals = catalogs.get("minerals")
    if minerals is None or "delivery_destination" not in minerals.columns:
        print("     WARN   Module 2 catalog carries no `delivery_destination` "
              "column (pre-v1.3.0) - cannot verify pricing matches this "
              "mission architecture.  Re-run Module 2.")
        return

    stamped = str(minerals["delivery_destination"].iloc[0]).strip().lower()
    mine    = str(config.delivery_destination).strip().lower()
    if stamped == mine:
        arch = delivery_architecture(mine)
        print(f"     OK  Delivery destination '{mine}' - {arch['label']}")
        return

    print(f"     FAIL  DESTINATION MISMATCH - the prices and the mission disagree.")
    print(f"          Module 2 priced the material for : {stamped}")
    print(f"          Module 4 is flying it to         : {mine}")
    print(f"        -> Every profit number in this run is meaningless.  Set both")
    print(f"          MINERAL_CONFIG.delivery_destination and")
    print(f"          CALC_CONFIG.delivery_destination to the same value and")
    print(f"          re-run Module 2 before Module 4.")


def phase_price_check(catalogs: Dict[str, pd.DataFrame]) -> bool:
    """Every mineral phase the catalog names has a Stage 2 price (v1.24.0).

    Defect class 1 in its purest form: a phase with a mass in the catalog and
    no row in Stage 2 would be skipped by the valuation, and its mass would
    fall into the residual at the bulk-silicate floor -- troilite valued as
    rock, CO2 ice as rock -- with nothing anywhere saying so.  So a missing
    phase REFUSES the run, naming each phase and both ways out, rather than
    producing a hybrid of the two models that nobody designed.

    True when there is nothing to check: no phase column (an older catalog,
    or `model_mineral_phases` off).  v1.26.0: whichever of the two columns
    `load_all_catalogs` kept.
    """
    asteroids = catalogs["asteroids"]
    col = next((c for c in (_DETAILED_COL, _PHASES_COL) if c in asteroids.columns),
               None)
    if col is None:
        return True
    names: set = set()
    for text in asteroids[col].dropna().unique():
        if isinstance(text, str) and text:
            names.update(phase for phase, _frac in _parse_phases(text))
    priced = set(str(n) for n in catalogs["minerals"]["name"])
    missing = sorted(names - priced)
    if not missing:
        print(f"     OK  Mineral phases: {len(names)} named by the catalog, "
              f"all priced by Stage 2")
        return True
    print(f"\nFAIL  {len(missing)} mineral phase(s) in the catalog's {col} have "
          f"no Stage 2 price: {missing}")
    if col == _DETAILED_COL:
        print("     Stage 2 at mineral_value 1.12.0 or later prices them.  Either "
              "re-run Stage 2 (it installs the pinned price release), or set "
              "CALC_CONFIG.model_detailed_phases = False to read comp_phases.  "
              "Aborting.")
    else:
        print("     Stage 2 at mineral_value 1.11.0 or later prices them.  Either "
              "re-run Stage 2 (it installs the pinned price release), or set "
              "CALC_CONFIG.model_mineral_phases = False for the four-fraction "
              "model.  Aborting.")
    return False


def integrity_check(catalogs: Dict[str, pd.DataFrame]) -> None:
    """Verify every mineral named by Module 1 is priced by Module 2.

    This catches the silent failure where a future Module 1 taxonomy edit
    introduces a new mineral that Module 2 has no row for, without this
    check, those minerals would simply not contribute to value (silently).
    """
    print("\n  Integrity check - Module 1 <-> Module 2 mineral coverage ...")

    asteroids   = catalogs["asteroids"]
    mineral_set = set(catalogs["minerals"]["name"].astype(str))

    if "comp_minerals" not in asteroids.columns:
        print("     WARN  asteroid catalog has no `comp_minerals` column - skipping check")
        return

    # Every unique mineral name the asteroid catalog references.
    #
    # v1.17.4: over the DISTINCT compositions rather than over every row.  This
    # walked 1.55 million lists: 6.2 million generator steps and 1.55 million
    # `set.update` calls, ~4 s, to build a set of twelve names out of the
    # twenty-five distinct compositions the taxonomy can produce.  Same finding
    # as `_parse_minerals_column` directly above it, and found the same way.
    #
    # A list is not hashable, so the distinct compositions are keyed as tuples
    # and `factorize` reduces them to one entry per composition present.
    #
    # ⚠️  The `isinstance` guard is the OLD loop's guard, kept and not folded
    # into a bare `.map(tuple)`.  `load_all_catalogs` hands this column over
    # already parsed, but nothing forces a caller to, and `tuple()` of the
    # UNPARSED string explodes it into one entry per character, which would
    # report a screenful of one-letter minerals as missing from Module 2.  A
    # loud false alarm in the check that exists to be trusted is still a
    # failure, and skipping non-lists is what the row-by-row walk did.
    referenced = set()
    _, comp_uniques = pd.factorize(
        asteroids["comp_minerals"].map(
            lambda v: tuple(v) if isinstance(v, list) else None),
        use_na_sentinel=False,
    )
    for mins in comp_uniques:
        if isinstance(mins, tuple):
            referenced.update(str(m) for m in mins if m)

    missing = referenced - mineral_set
    extra   = mineral_set - referenced

    if missing:
        print(f"     FAIL  {len(missing)} mineral(s) named by Module 1 but ABSENT in Module 2:")
        for m in sorted(missing):
            print(f"          * {m}")
        print("        -> Module 4 will treat these as zero-value contributions.")
    else:
        print(f"     OK  All {len(referenced)} referenced minerals are priced by Module 2")

    if extra:
        # Not an error; Module 2 prices elements (Au, Pt, …) that Module 1
        # doesn't name directly.  Just informational.
        print(f"     NOTE   Module 2 prices {len(extra)} extra rows not named by Module 1 "
              f"(expected: elements + ice + bulk categories)")

    schema_check(catalogs)
    # The VALUE half of the same question: schema_check asks whether the
    # columns and rows are present, stamp_check asks whether the file was
    # written by the Module 3 in this process.  A catalog can pass the
    # first and fail the second, which is exactly the v1.12.0 argon case.
    stamp_check(catalogs)


# Columns Module 3 v1.9.0 added that Module 4 v1.11.0 needs.  Each maps to the
# behaviour that silently reverts when the column is absent.
_MODULE3_REQUIRED = {
    "propellants": {
        "tank_kg_per_L":  "propellant tankage reverts to ZERO MASS — every tank flies free",
        "status":         "the maturity gate cannot fire; development and concept rows may enter the search",
        "restartable":    "solid motors are not excluded, and a solid cannot fire a return burn",
        "propellantless": "sails are not excluded and report an unbounded payload",
        "thruster_kg_per_n":   "the electric stage is sized on POWER alone — micronewton devices (PPT, electrospray, FEEP) fly as multi-tonne cargo tugs",
        "thruster_efficiency": "every electric thruster reverts to one shared 60% efficiency; a PPT is really ~8% and needs ~9x the array",
        "isru_processing_wh_per_kg": "ISRU hydrolox is electrolysed and liquefied for FREE — no energy, no array, no plant",
    },
    "vehicles": {
        "tanker_flights_for_escape": "orbital refuelling is not charged; a refuelled escape payload is priced at one launch",
        "origin": "non-Earth launch systems are not excluded, and their payload columns are annual throughput",
    },
}

# ── Module 3 ops ROWS this version needs  (v1.14.0) ──────────────────────────
# The ops table is keyed by category, not by column, so a missing figure is a
# missing ROW and `schema_check` above, which tests columns, cannot see it.
# LESSONS.md names that hole explicitly ("schema_check() checks COLUMNS, not
# VALUES, and that is a real hole"), and it has already cost one full
# measurement pass: the v1.12.0 argon tables were rewritten, Stage 3 was
# re-run, the CSV did not land, and two full-catalog runs were measured against
# the table being replaced with nothing anywhere saying so.
#
# `_ops_value` defaults every one of these, silently and flatteringly, so the
# rows that would revert a MODEL TERM (rather than nudge a price) are named
# here with the behaviour their absence restores.
_MODULE3_REQUIRED_OPS = {
    "Eclipse / night-side dark fraction":
        "the processing plant is sized on a continuous draw — the sun never sets on the rig",
    "Energy storage usable specific energy":
        "night-side energy storage has no specific energy and is not massed",
    "Power-system row baseline dark period":
        "the LEO-eclipse battery inside the 60 W/kg row is charged twice",
    "Volatile cargo containment":
        "water cargo flies with no sealed hold — it is sold at the depot and never kept cold",
    "RTG specific power":
        "the radioisotope branch is unreachable; every distant body flies a 1/r²-starved array",
    "Power processing unit specific mass":
        "the PPU reverts to the lumped 8 kg/kW thruster+PPU figure",
    "Mining rig maximum trips":
        "the rig wears out on a calendar alone — 12 consecutive campaigns at a short stay, "
        "so the fleet never has to grow and programme scale is bounded by nothing",
    "ISRU propellant plant throughput":
        "the electrolysis and liquefaction plant is sized at a guessed 7.28 kg/yr per kg "
        "instead of Module 3's figure",
}


def schema_check(catalogs: Dict[str, pd.DataFrame]) -> None:
    """Warn when an upstream table predates the columns this module reads.

    Stage 3 is the cheap stage, so it is the one people skip re-running, and
    every one of these columns fails SILENTLY when missing, because the code
    that reads them is written to tolerate a pre-v1.9.0 catalog.  Tolerating it
    quietly is how a run ends up flying every propellant tank for free and
    reporting a number that looks like a result.

    This is the same lesson as `_SSODNET_REQUIRED` in Module 1: a projection
    that tolerates missing columns must still ASSERT the ones it cannot work
    without.
    """
    stale = []
    for key, needed in _MODULE3_REQUIRED.items():
        df = catalogs.get(key)
        if df is None:
            continue
        for col, consequence in needed.items():
            if col not in df.columns:
                stale.append((key, col, consequence))

    # v1.14.0: the ops table is row-keyed, so a missing figure is a missing ROW
    # and the column loop above cannot see it.  Same failure, same silence.
    ops = catalogs.get("ops")
    if ops is not None and "category" in ops.columns:
        have = set(ops["category"].astype(str))
        for row, consequence in _MODULE3_REQUIRED_OPS.items():
            if row not in have:
                stale.append(("ops", f"[{row}]", consequence))

    if not stale:
        return
    print(f"\n     WARN  Module 3 catalog is STALE - {len(stale)} column(s)/row(s) "
          f"this version reads are missing:")
    for key, col, consequence in stale:
        print(f"          * {key}.{col}  ->  {consequence}")
    print("        -> Re-run Stage 3 (transportation).  It takes seconds, and "
          "until you do, the numbers below are not comparable to any "
          "committed figure.")


def stamp_check(catalogs: Dict[str, pd.DataFrame]) -> bool:
    """Compare the version STAMPED in each upstream CSV against the module that
    WROTE it.  Returns True when they agree or cannot be compared.

    This closes the half of the staleness problem `schema_check` cannot see.
    That one asks whether the columns and rows this module reads are PRESENT;
    it passes cleanly on a catalog whose VALUES are a release out of date,
    because editing a density or a boil-off rate leaves the schema identical.

    It is not a hypothetical.  During v1.12.0 the argon rows were rewritten,
    Stage 3 was re-run, the CSV did not actually land, and two full-catalog
    runs plus a determinism sweep were measured against the table that was
    being replaced.  Nothing anywhere said so.  The documented mitigation was
    to read Stage 4's row counts against what Stage 3 said it wrote, by eye,
    every time -- which is the kind of habit that works until the day it
    matters.

    What makes this checkable at all is that Stage 3 already stamps its
    `pipeline_version` into every CSV it writes, so the file records the code
    that produced it.  Comparing that to the live module turns "changing any
    number means bumping the version" from a rule someone has to remember into
    one the pipeline enforces on the way past.

    ⚠️  It is a DIAGNOSTIC, not an import.  The other three modules are in this
    process only when `master.py` imported them, which is the normal path.
    A standalone `calc.py` run has no way to know what Module 1, 2 or 3
    currently says, so each comparison it cannot make is skipped rather than
    invented.  That is deliberate: the modules hand off through CSVs on disk
    and must not grow an import edge for a warning.

    🚨  v1.19.1 FIXED WHAT THIS COMPARED, AND IT HAD BEEN WRONG SINCE v1.17.8
    SHIPPED IT.  Every frame in `catalogs` was compared against
    `TRANSPORT_CONFIG`, including `asteroids` (written by Module 1) and
    `minerals` (Module 2).  Those can never equal a transportation version, so
    the check fired on **every run**, named the wrong module, and then advised
    "Re-run Stage 3", which is the one action CLAUDE.md documents as destroying
    every `verify.py` baseline you hold.  A check that cries wolf toward a
    destructive remedy is worse than no check, and this one had been doing it
    for two releases.  See `_CATALOG_PROVENANCE`.

    ⚠️  A LAG HERE IS OFTEN DELIBERATE, which is why the wording below reports
    rather than instructs.  catalog v1.1.1 and transportation v1.12.1 both
    changed no CSV byte and deliberately did NOT re-run their stage; their
    release notes say so.  This cannot tell that apart from a write that failed
    to land, because both look like "the file predates the module".  It reports
    the fact and names where the answer is.
    """
    stale, unknown = [], []
    for key, df in sorted(catalogs.items()):
        if df is None or "pipeline_version" not in getattr(df, "columns", ()):
            continue
        provenance = _CATALOG_PROVENANCE.get(key)
        if provenance is None:
            unknown.append(key)           # load_all_catalogs' assert should
            continue                      # have caught this; say so anyway
        stage, owner = provenance
        module = (sys.modules.get(f"{__package__}.{owner}")
                  if __package__ else None)
        live = getattr(getattr(module, "CONFIG", None), "pipeline_version", None)
        if not live:
            continue                      # standalone run: nothing to compare
        for stamped in sorted({str(v) for v in df["pipeline_version"]
                               .dropna().unique()}):
            if stamped != str(live):
                stale.append((key, stage, stamped, str(live)))

    if unknown:
        print(f"\n     WARN  stamp_check has no provenance entry for "
              f"{', '.join(unknown)}; those files were NOT checked.")

    if not stale:
        return not unknown

    print(f"\n     WARN  {len(stale)} upstream CSV(s) were written by a "
          f"different build of the module that owns them:")
    for key, stage, stamped, live in stale:
        print(f"          * {key}.csv stamped {stamped} - "
              f"Stage {stage} in this process is {live}")
    print("        -> The columns and rows are all present, so nothing else "
          "will complain, but a reference VALUE may be a release out of date.")
    print("        -> This may be DELIBERATE. Several releases changed no CSV "
          "byte and chose not to re-run their stage; read the release note in "
          "versions.md before acting on this.")
    print("        -> If you do re-run Stage 2 or 3, it rebuilds from its pin "
          "(the price release, the recorded fuel quotes) and overwrites its "
          "CSV, and every verify.py baseline taken against the old one stops "
          "reproducing. Copy asteroid_pipeline/*.csv first. Stage 1 installs "
          "the pinned catalog release; it is a no-op when that release is "
          "already installed.")
    return False


# ─────────────────────────────────────────────────────────────────────────────
# CARGO VALUATION  (spacevalue.cargo since calc 1.33.0)
# ─────────────────────────────────────────────────────────────────────────────
# What a hold is worth -- the mineral and phase walk, the flown refinery,
# the market ceilings and the payload knapsack -- moved VERBATIM to
# spacevalue, beside the prices it reads (spacevalue 0.2.0).  A change
# there that moves one float moves every number here, so it is a calc
# release: repin, bump, re-measure.  The names from RARE_METAL_ELEMENTS on
# are imported only so `master.<name>` still reaches them for the worked
# calculation and verify.py.
from spacevalue.cargo import (  # noqa: E402
    market_table, _PHASES_COL, _DETAILED_COL, _parse_phases, _row_phases,
    _row_water_fraction, _REFINING_COLS, _NET_PRICE_COL, asteroid_refinery,
    refinery_plant_kg, _hold_refining, asteroid_bulk_value_usd_per_kg,
    phase_market_key, phase_market_kg, asteroid_phase_table,
    saturation_price_multiplier, _delivery_window_yr, _capped_sale_value,
    optimal_payload_mix, asteroid_best_phase_usd_per_kg, RARE_METAL_ELEMENTS,
    FRACTION_TO_MINERAL, _INSEPARABLE, _RESIDUAL_PHASE, _PHASE_MARKET_ALIAS,
)


# ─────────────────────────────────────────────────────────────────────────────
# MARKET MODELS
# ─────────────────────────────────────────────────────────────────────────────
# The four models `CalcConfig.market_model` selects between.  Exported as a
# tuple rather than spelled out again in the dashboard, so the dropdown cannot
# drift from what this module will accept; `ui_meta` resolves it at runtime the
# way it already resolves the destination list.
MARKET_MODELS: Tuple[str, ...] = (
    "capacity_cap", "single_mission", "elasticity", "unbounded",
)


_MARKET_MODE_SET = frozenset(MARKET_MODELS)


def _market_mode(config: CalcConfig) -> str:
    """`config.market_model`, validated, lowercased.

    An unrecognised value is REFUSED rather than quietly defaulted.  A silent
    fallback here is the quiet-wrong-answer shape this module keeps finding:
    a typo would price an entire campaign against a market model nobody chose,
    and the only symptom would be numbers that look slightly generous.

    ⚠️  THIS IS ON THE HOT PATH, TWICE.  `_evaluate_combo_at_ratio` asks once
    per (asteroid x vehicle x propellant x architecture x concentration ratio)
    and `_programme_ladder_cached` asks again for its memo key, so a full
    beneficiated cell calls it ~48 million times.  The normalising path is
    ~303 ns of `str()`, `strip()`, `lower()` and a membership test: **~15 s a
    cell** to re-derive one of four answers, which is defect class 3, a
    quantity asked at a finer granularity than it has answers.

    The fast path is an identity test against the frozen set and costs ~30 ns.
    It hits on every run whose config was not hand-typed, and it is not a cache,
    so there is no staleness to reason about and nothing to bound: a config
    edited between runs is answered from the value it now holds, which is the
    rule this module states for memos and which a memo here would have had to
    honour explicitly.

    `type(raw) is str` rather than `isinstance`: a hair faster, and it is the
    exact question being asked.  A non-string (someone assigning a list) falls
    through to the slow path and is refused there rather than raising
    `TypeError` on an unhashable set lookup.
    """
    raw = getattr(config, "market_model", None)
    if type(raw) is str and raw in _MARKET_MODE_SET:
        return raw
    mode = str(raw or "").strip().lower()
    if mode not in _MARKET_MODE_SET:
        raise ValueError(
            "market_model must be one of %s, not %r"
            % (", ".join(MARKET_MODELS), raw))
    return mode


# ─────────────────────────────────────────────────────────────────────────────
# BENEFICIATION, TIME AND ENERGY INTENSITY  (v1.5.0)
# ─────────────────────────────────────────────────────────────────────────────
# Concentrating ore in deep space costs three things, and the model charges
# for all three:
#
#   TIME    - the rig has to dig the whole feed, not just the payload.  A 50:1
#             concentration means excavating 50 kg for every kilogram flown
#             home, and that time flows into mission duration, mission ops
#             and WACC compounding exactly like any other stay time.
#   ENERGY  - Module 3 rates excavation at 200 Wh per kg of regolith moved and
#             beneficiation at 500 Wh per kg of product.  Energy over time is
#             power, and power in deep space is a solar array.
#   MASS    - that array has to be launched.  Its mass enters the SAME rocket
#             equation as everything else, so a more aggressive concentration
#             ratio buys grade at the cost of payload.  That feedback loop is
#             solved, not assumed away.
#
# The 1/r² term is what makes this bite for distant targets: a main-belt body
# at 2.7 AU gets 14% of the solar flux an NEA at 1 AU does, so the same
# processing plant weighs seven times as much.

def solar_specific_power_w_per_kg(
    a_au: Optional[float], base_w_per_kg: float,
) -> float:
    """Power-system W/kg at an asteroid's heliocentric distance.

    Photovoltaic output tracks solar flux, which falls as 1/r².  `base_w_per_kg`
    is Module 3's system-level figure quoted at 1 AU.  Missing or absurd
    distances fall back to 1 AU rather than silently producing free power.
    """
    try:
        r = float(a_au)
    except (TypeError, ValueError):
        return float(base_w_per_kg)
    if not (0.1 < r < 100.0):
        return float(base_w_per_kg)
    return float(base_w_per_kg) / (r * r)


# ─────────────────────────────────────────────────────────────────────────────
# POWER SOURCE SELECTION  (v1.11.0)
# ─────────────────────────────────────────────────────────────────────────────
# Module 3 has carried an "RTG (radioisotope power)" row since v1.2.0: $500k
# per Watt-electric, with a note reading "only used past ~3 AU when PV starves",
# and nothing in this module ever read it.  Every asteroid in the catalog
# flew photovoltaics, including the ones at 3.5 AU where the 1/r² term makes
# the array seven times heavier than at 1 AU.  So the main belt was being
# punished for an architecture choice a real mission would simply not make.
#
# The crossover is arithmetic, not a judgement: solar is 60 W/kg at 1 AU and
# falls as 1/r²; an RTG is ~5 W/kg everywhere.  They cross at
#
#     r = sqrt(60 / 5) = 3.46 AU
#
# Inside that, PV is lighter per watt.  Outside it, nothing beats a
# radioisotope, and a meaningful slice of this catalog is outside it.
#
# Two things keep this from becoming a free win for distant bodies:
#
#   • It costs 625× more per watt ($500,000 against $800), so the model buys
#     nuclear only where it is genuinely lighter, and pays for it.
#   • Pu-238 supply is the real constraint.  DOE's production goal is
#     ~1.5 kg/yr by 2026 (it made about half its plan over 2018-2021): a
#     year's output for the whole world fuels a third of one MMRTG, and a
#     GPHS-RTG is 290 We.  A few kilowatts is the outside edge of plausible;
#     a 300 kW nuclear-electric stage is not a cost question, it is a
#     national-inventory question.  `rtg_max_power_w` caps it, and above the
#     cap the mission goes back to solar and pays the mass.
#
# Deliberately NOT applied to the electric-propulsion array.  EP on the targets
# this pipeline sizes runs to hundreds of kilowatts, which is two orders above
# anything a radioisotope source can deliver; pricing that as an RTG would
# quietly invent nuclear-electric propulsion, which is a development-status
# propellant row of its own (see Module 3) with a reactor this model does not
# size.  The processing plant is kilowatts and is the honest place for this.

def power_source_for_target(
    solar_w_per_kg: float,
    rtg_w_per_kg:   float,
    required_w:     float,
    max_rtg_w:      float,
) -> Tuple[float, str]:
    """(specific power W/kg, source name) for the processing plant.

    Picks whichever of photovoltaic and radioisotope is LIGHTER, subject to the
    radioisotope cap.  Returns the solar figure unchanged whenever RTG is
    unavailable, so `allow_rtg_power = False` reproduces the pre-v1.11.0
    behaviour exactly.

    v1.14.0, takes the solar figure ALREADY RESOLVED rather than deriving it
    from `a_au` internally.  The caller now hands in an eclipse-effective
    specific power (see `eclipse_effective_w_per_kg`), and that matters: with
    the night-side term in it, a photovoltaic plant is roughly half as good per
    kilogram as its bare 1/r² rating, so the crossover against a radioisotope
    source moves substantially INWARD of the 3.46 AU that the two bare specific
    powers imply.  Comparing bare figures here would have kept choosing a solar
    plant that the mission then had to fly at twice the mass.
    """
    solar = float(solar_w_per_kg)
    if rtg_w_per_kg <= 0 or required_w <= 0:
        return solar, "solar"
    if required_w > max_rtg_w:
        return solar, "solar"           # more power than Pu-238 supply allows
    if rtg_w_per_kg <= solar:
        return solar, "solar"           # inside the crossover; PV is lighter
    return float(rtg_w_per_kg), "rtg"


# ─────────────────────────────────────────────────────────────────────────────
# ECLIPSE / NIGHT-SIDE POWER  (v1.14.0)
# ─────────────────────────────────────────────────────────────────────────────
# `processing_power_w()` returns a CONTINUOUS average draw, energy divided by
# the time available, and the plant was sized straight off it.  That is only
# correct if the sun never sets.  It does: the rig stands on a rotating body,
# roughly half its sky is the ground, and asteroid rotation periods run hours.
#
# Module 3 has carried the 0.50 dark fraction in STORAGE_REFERENCE since v1.9.0
# with "⚠️  Not modelled" written on it, and the note was quoted as a known
# limitation for two releases while nothing consumed it, because Module 4
# loads operational_costs.csv and STORAGE_REFERENCE is exported to a file it
# does not read.  Writing a gap down is not closing it.
#
# Two terms, and it matters that they are separate:
#
#   ARRAY OVERSIZE.  To deliver P continuously through a dark fraction f, the
#   sunlit hours must run the load AND recharge the store:
#
#       installed = P · [(1 − f) + f/η_rt] / (1 − f)
#
#   which is 2.11× at f = 0.50, η_rt = 0.90.  This is a SIZING factor, not a
#   specific mass, which is why no W/kg row could ever have absorbed it however
#   its notes were worded.
#
#   STORAGE.  The store carries the load across one dark period, and the dark
#   period is set by the BODY'S OWN rotation.  So this term is per-asteroid and
#   a slow rotator is genuinely a worse place to mine; a fact the model had no
#   way to express before, despite carrying `rotation_period_h` since v1.0.0.
#
# Both are exempt for a radioisotope plant, whose output is flat, and neither
# applies to the EP array, which is in interplanetary cruise and in permanent
# sunlight.  The RTG exemption is the one with a visible consequence: eclipse
# is what makes the radioisotope branch worth choosing on more than a rounding
# number of bodies.

# SPIN LIMIT (v1.34.0).  The night-side battery above is the only thing the
# rotation period sized, and nothing asked whether the body can hold the
# regolith the rig digs.  A loose grain on the equator of a spinning sphere is
# bound only while gravity beats the centrifugal pull, G M / r^2 > omega^2 r,
# which with M = (4/3) pi r^3 rho is a period longer than sqrt(3 pi / (G rho)):
# size-independent, about 2.3 h at 2 g/cm^3.  A third of the NEOs with a
# measured period spin faster, and every measured NEO fainter than H 28 does
# (starred-repos F13).  `model_spin_limit` declines those bodies; it is off by
# default.

# The gravitational constant, CODATA 2018, m^3 kg^-1 s^-2.
_G_SI = 6.67430e-11


def spin_lift_period_h(density_gcm3: Any) -> Optional[float]:
    """The rotation period (h) below which loose regolith leaves a sphere's equator.

    None when the density is missing or not positive, so no body is declined
    for want of a density.
    """
    try:
        rho = float(density_gcm3) * 1000.0
    except (TypeError, ValueError):
        return None
    if not np.isfinite(rho) or rho <= 0:
        return None
    return math.sqrt(3.0 * math.pi / (_G_SI * rho)) / 3600.0


def surface_escape_shortfall_m_s(asteroid_row: Row, config: CalcConfig) -> float:
    """What a surface load still lacks after the fastest rotation helps (m/s).

    Spherical escape from the mean radius, less the equatorial speed at the
    body's period.  Zero when mass or size is missing, so no body is declined
    for want of them.
    """
    try:
        mass_kg     = float(asteroid_row.get("estimated_mass_kg"))
        diameter_km = float(asteroid_row.get("diameter_km"))
    except (TypeError, ValueError):
        return 0.0
    if not (np.isfinite(mass_kg) and np.isfinite(diameter_km)
            and mass_kg > 0 and diameter_km > 0):
        return 0.0
    radius_m = diameter_km * 500.0
    try:
        period_h = float(asteroid_row.get("rotation_period_h"))
    except (TypeError, ValueError):
        period_h = float("nan")
    if not np.isfinite(period_h) or period_h <= 0:
        period_h = config.default_rotation_period_h
    escape_m_s   = math.sqrt(2.0 * _G_SI * mass_kg / radius_m)
    rotation_m_s = 2.0 * math.pi * radius_m / (period_h * 3600.0)
    return max(0.0, escape_m_s - rotation_m_s)


def spin_limited(rotation_period_h: Any, lift_period_h: Optional[float]) -> bool:
    """Whether a MEASURED rotation period is shorter than the lift period.

    A missing, non-positive or unparseable period is not a measurement, and is
    never limited.
    """
    if lift_period_h is None:
        return False
    try:
        period = float(rotation_period_h)
    except (TypeError, ValueError):
        return False
    return bool(np.isfinite(period) and 0 < period < lift_period_h)


def dark_period_hours(
    rotation_period_h: Optional[float],
    dark_fraction:     float,
    default_period_h:  float,
    max_dark_h:        float,
) -> Tuple[float, bool]:
    """(hours of darkness per rotation, whether the clamp bound).

    Bodies with no measured rotation, about two thirds of the catalog, take
    the median of the ones that have it.  Slow rotators run to hundreds of
    hours and a few tumblers are catalogued near 10,000; sizing a chemical
    battery for a forty-day night is not an answer but a different
    architecture question, so the dark period is clamped and the clamp is
    reported rather than hidden.
    """
    try:
        period = float(rotation_period_h)
    except (TypeError, ValueError):
        period = float(default_period_h)
    if not np.isfinite(period) or period <= 0:
        period = float(default_period_h)
    dark = period * max(0.0, min(1.0, dark_fraction))
    if dark > max_dark_h:
        return float(max_dark_h), True
    return dark, False


def eclipse_effective_w_per_kg(
    solar_w_per_kg:     float,
    dark_h:             float,
    dark_fraction:      float,
    storage_wh_per_kg:  float,
    storage_efficiency: float,
    baseline_dark_h:    float,
) -> Tuple[float, float]:
    """(effective W/kg for a night-side plant, array oversize factor).

    Both eclipse terms collapse exactly into one effective specific power,
    because both are proportional to the continuous draw P:

        m_plant = P·oversize/w_solar + P·Δh/e_storage
                = P · (oversize/w_solar + Δh/e_storage)

    so 1/(oversize/w_solar + Δh/e_storage) is a W/kg the rest of the module can
    use exactly where it used the bare figure.  That is why this is a specific
    power rather than a mass: it keeps the plant's sizing, its 1/r² behaviour
    and its comparison against a radioisotope source in one currency, and it
    means the RTG crossover is decided on real mass instead of on bare ratings.

    The storage term is charged as an INCREMENT.  "Power system specific mass"
    is 60 W/kg system-level against ROSA's ~150 W/kg at the wing, and part of
    that 2.5× is a battery, so some storage is already bought; Module 3's
    "Power-system row baseline dark period" names how much (0.58 h, a LEO
    eclipse) and only the excess is new mass.  Without that deduction the
    battery is charged twice, and at 0.0056 kg/W against the row's own
    0.0167 kg/W it is a third of the plant, not a nicety.

    `dark_fraction = 0` returns the input unchanged and an oversize of 1.0, so
    a stale Module 3 catalog or `model_eclipse_power = False` reproduces
    v1.13.0 exactly.

    One deliberate conservatism: the oversize factor scales the whole
    PV+PMAD+battery+structure train, including the LEO-class battery already
    inside the 60 W/kg figure, which does not itself need oversizing.  Second
    order against the two terms above, and it runs in the safe direction.
    """
    w = float(solar_w_per_kg)
    if w <= 0:
        return w, 1.0
    f = max(0.0, min(0.95, float(dark_fraction)))
    if f <= 0.0:
        return w, 1.0
    eta = max(0.05, min(1.0, float(storage_efficiency)))
    # Sunlit hours run the load AND recharge the store, and the recharge is
    # lossy.  Exactly 1.0 at f = 0, the permanent-sunlight case a free-flying
    # plant enjoys, which is why the EP array never sees this term.
    oversize = ((1.0 - f) + f / eta) / (1.0 - f)

    kg_per_w = oversize / w
    if storage_wh_per_kg > 0:
        excess_h  = max(0.0, float(dark_h) - max(0.0, float(baseline_dark_h)))
        kg_per_w += excess_h / float(storage_wh_per_kg)
    return (1.0 / kg_per_w if kg_per_w > 0 else w), oversize


# ─────────────────────────────────────────────────────────────────────────────
# LOW-THRUST TRIP TIME  (v1.7.0)
# ─────────────────────────────────────────────────────────────────────────────
# Until now electric propulsion carried a Δv penalty and nothing else: it flew
# its burns instantly and drew no power.  That is the single most flattering
# error left in the model, and it was load-bearing; the best Mars mission in
# v1.6.0 was a 1,500 s argon Hall thruster that would in reality have spent
# years thrusting on megawatts it did not carry.
#
# The physics is not optional.  A thruster's jet power fixes its thrust:
#
#     T = 2·η·P / (Isp·g0)                     [P_jet = ½·ṁ·v_e², T = ṁ·v_e]
#
# and burning m_prop at that thrust takes
#
#     t = m_prop / ṁ = m_prop·(Isp·g0)² / (2·η·P)
#
# So high Isp buys propellant mass at a QUADRATIC cost in time-or-power.  A
# chemical stage does its burn in minutes and this never binds; an electric
# stage thrusts for most of the mission.
#
# Validated against Dawn, which is the only deep-space mission that flew this
# regime for real: Isp 3,100 s, 425 kg of xenon, a 10 kW array at 1 AU, η 0.6.
# Dawn worked at 2.2-3.0 AU, where 1/r² leaves it 1.1-2.1 kW, and the formula
# gives 5.0-9.3 years of thrusting.  Dawn actually thrust for ~5.9 years of
# its 11-year mission.  The 1/r² term is doing the work here, evaluated at
# the 1 AU array rating instead, the same sum gives 1.0 year and is nonsense.
#
# Run that check off `ep_power_required_w` below, the same relation solved for
# P rather than t.  The t-form had its own function until it had gone four
# releases with no caller: the model always picks a trip time and buys the
# array, never the other way round.

def ep_power_required_w(
    m_prop_kg:  float,
    isp_s:      float,
    thrust_yr:  float,
    efficiency: float,
) -> float:
    """Electrical power to expend `m_prop_kg` within `thrust_yr` of thrusting.

    The same relation solved for P.  This is how a real mission is sized:
    you pick an acceptable trip time and buy the array that delivers it.
    """
    if thrust_yr <= 0 or m_prop_kg <= 0:
        return 0.0
    ve = isp_s * G0_M_S2
    seconds = thrust_yr * 365.25 * 24.0 * 3600.0
    return m_prop_kg * ve * ve / (2.0 * efficiency * seconds)


def ep_thrust_required_n(
    m_prop_kg: float,
    isp_s:     float,
    thrust_yr: float,
) -> float:
    """Thrust needed to expend `m_prop_kg` within `thrust_yr` (newtons).

        ṁ = m_prop / t        T = ṁ · ve

    v1.12.0.  This is the quantity the DEVICE has to produce, and it is worth
    noticing that it owes nothing to efficiency; thrust is momentum flux, so
    T = m_prop·ve/t exactly.  Efficiency only decides how much electrical power
    you must supply to get it, which is why the two constraints are separate
    and why sizing on power alone missed one of them entirely.

    Until v1.12.0 nothing computed this. The EP stage was sized on power, and
    power buys thrust at a rate the rocket equation was happy to assume any
    device could deliver, so the search flew pulsed plasma thrusters and
    electrospray emitters, which have flown producing MICRONEWTONS, as
    ten-newton cargo tugs.  See `_THRUSTER_SYSTEMS` in Module 3.
    """
    if thrust_yr <= 0 or m_prop_kg <= 0 or isp_s <= 0:
        return 0.0
    seconds = thrust_yr * 365.25 * 24.0 * 3600.0
    return m_prop_kg * (isp_s * G0_M_S2) / seconds


# ─────────────────────────────────────────────────────────────────────────────
# LAUNCH WINDOWS  (v1.7.0)
# ─────────────────────────────────────────────────────────────────────────────
# Every asteroid was previously assumed departable whenever the mining
# finished.  Real transfers need the target and the destination correctly
# phased, and those alignments recur at the SYNODIC period:
#
#     S = 1 / |1/T_asteroid − 1/T_destination|
#
# The counterintuitive part, and the reason this is worth modelling: NEAs are
# the WORST offenders.  Their orbital periods sit close to Earth's, so the
# phase drifts slowly and windows are years apart, a body at a = 1.13 AU
# (T = 1.20 yr) has a 6-year synodic period with Earth.  A main-belt body at
# 2.7 AU has one of 1.3 years.  Accessibility in Δv and accessibility in
# TIME pull in opposite directions.

def synodic_period_yr(a_asteroid_au: Optional[float], a_dest_au: float) -> float:
    """Years between successive departure windows, capped at 10.

    Bodies whose period nearly matches the destination's have a synodic
    period tending to infinity; the cap stands in for the fact that a real
    mission would accept a worse, non-optimal transfer rather than wait
    forever.
    """
    try:
        a = float(a_asteroid_au)
    except (TypeError, ValueError):
        return 1.0
    if not (0.05 < a < 100.0) or a_dest_au <= 0:
        return 1.0
    t_ast  = a ** 1.5                       # Kepler, years (GM_sun units)
    t_dest = a_dest_au ** 1.5
    denom  = abs(1.0 / t_ast - 1.0 / t_dest)
    if denom <= 1e-9:
        return 10.0
    return min(1.0 / denom, 10.0)


def processing_power_w(
    feed_kg:        float,
    concentrate_kg: float,
    duration_yr:    float,
    dig_wh_per_kg:  float,
    benef_wh_per_kg: float,
) -> float:
    """Continuous electrical power to dig `feed_kg` and concentrate it.

    Energy is charged on the two Module 3 rates; excavation per kg of
    regolith MOVED, beneficiation per kg of product OUT, and divided by the
    time available, because energy over time is power and power is what sizes
    the array.
    """
    if duration_yr <= 0:
        return 0.0
    energy_wh = dig_wh_per_kg * max(feed_kg, 0.0) + benef_wh_per_kg * max(concentrate_kg, 0.0)
    return energy_wh / (duration_yr * 365.25 * 24.0)


def _cargo_water_kg(
    asteroid_row: Row,
    phases:       list,
    payload_kg:   float,
    feed_kg:      float,
    beneficiate:  bool,
    config:       CalcConfig,
    ice_frac:     Optional[float] = None,
) -> float:
    """Water in the delivered CARGO, which has to be baked out of the rock.

    v1.12.0.  Factored out of `_evaluate_combo_at_ratio` because it is now
    needed in two places, inside the sizing loop, where it sets how much array
    the mission has to FLY, and again after the loop, where the mission
    actually flown is priced.  Those two were previously different expressions
    and the second one was larger, so the array for baking cargo water was
    charged in the ledger and never launched.  One function, called twice, is
    what stops that recurring.

    Concentrating changes the answer: the knapsack decides how much water ends
    up in the hold, and it will happily leave water behind for a denser-value
    phase.  Not concentrating means the cargo is the body's own composition, so
    the ice fraction applies directly.

    v1.17.1, both branches, and neither changes an answer:

    * the concentrating branch asks `optimal_payload_mix` for the ONE phase it
      reads rather than building the whole mix and discarding it; see
      `want_phase` there,
    * `ice_frac` is a property of the BODY, so the raw branch's `.get` +
      `pd.isna` + `float` was being re-derived once per candidate per pass of
      the sizing loop.  `AsteroidContext` resolves it once and passes it in;
      None still means "derive it from the row", which keeps this function
      usable on its own.
    """
    if payload_kg <= 0:
        return 0.0
    if beneficiate:
        if not phases:
            return 0.0
        return float(optimal_payload_mix(
            payload_kg, feed_kg, phases, config.beneficiation_recovery,
            want_phase="water",
        ))
    if ice_frac is None:
        ice_frac = _row_water_fraction(asteroid_row)   # v1.24.0
    return payload_kg * float(ice_frac)


# ─────────────────────────────────────────────────────────────────────────────
# Δv RESOLVER  (v1.4.0, per-asteroid, from orbital elements)
# ─────────────────────────────────────────────────────────────────────────────
# Until v1.4.0 every asteroid in the catalog received the SAME Δv, because
# v1.3.5 removed the per-target Asterank override without replacing it.  The
# consequence was not subtle: on a 150-asteroid run, max_payload_kg,
# total_cost_usd, m_launch_kg, mission_duration_yr, vehicle and propellant
# each had exactly ONE unique value across the whole catalog.  Only
# bulk_value_usd_per_kg varied.  The "profitability ranking" was a ranking of
# spectral types, and orbital accessibility, the single most important
# variable in asteroid mining economics, had no effect at all.  A main-belt
# object at 2.7 AU was costed identically to a co-orbital NEA.
#
# The estimator below is a two-impulse patched-conic rendezvous, which is what
# Shoemaker-Helin approximates and what Module 3's reference table was built
# from.  Given the asteroid's a / e / i:
#
#   1. Transfer ellipse from Earth's orbit (1 AU) to the asteroid's apsis.
#   2. Departure v_infinity = vector difference between the transfer velocity
#      and Earth's orbital velocity, including the plane change for i.
#   3. Δv to leave LEO onto that hyperbola:  √(v_esc² + v_inf²) − v_LEO.
#   4. Δv to match the asteroid's velocity at the apsis (rendezvous, not
#      flyby; a mining mission has to stop).
#
# Return is the mirror image: the apsis-match burn to get back onto an
# Earth-intercept trajectory, then either a propulsive capture at Earth
# (√(v_esc² + v_inf²) − v_LEO again) or an atmospheric entry that costs
# essentially no propellant but buys a heat shield.  This replaces the flat
# `aerocapture_dv_savings_m_s` constant with a per-asteroid saving.
#
# The validation table lives on asteroid_transfer_dv_km_s.  In summary: within
# ~10% of both Module 3's reference table and published mission values, which is
# the accuracy an analytic estimator can honestly claim.  It runs slightly LOW
# against published figures for the easiest co-orbital targets, where real
# mission design finds better transfers than a two-impulse apsis match.
# The floor is the physical one: escaping LEO costs √2·v_LEO − v_LEO ≈
# 3.22 km/s no matter how accessible the target is.
#
# v1.10.0: WHICH apsis to meet the target at is now searched rather than picked
# by rule, and the search is resolved against the destination being flown; see
# asteroid_transfer_options_km_s and asteroid_dv_options.

V_EARTH_KM_S     = 29.784              # Earth mean orbital velocity
MU_EARTH_KM3_S2  = 398_600.4418        # Earth gravitational parameter
# Equatorial radius 6,378,136.6 m (IERS Conventions 2010, Table 1.1) plus a
# 200 km circular orbit, NASA's "typical" LEO in the SLS capability tables: a
# reference-orbit convention, not every mission's orbit (GR rc-356).
R_LEO_KM         = 6_378.14 + 200.0    # 200-km circular parking orbit


# ── Geostationary orbit  (v1.19.0) ───────────────────────────────────────────
# Every quantity here is a constant of the ORBIT, so all of it is resolved once
# at import.  `_geo_capture_dv_km_s` runs twice per catalog row on every
# destination, and re-deriving a per-destination constant per call is defect
# class 3 in LESSONS.md.
# A nominal geocentric radius, rebuilt from two published figures: the 35,786
# km nominal altitude of a circular GEO (NASA-STD-8719.14C, sec. 3.2, p. 13)
# plus the 6,378.1366 km equatorial radius (IERS Conventions 2010, Table
# 1.1), 42,164.1366 km, rounded.  Not a more precise dynamical GEO radius
# (GR rc-600).
R_GEO_KM = 42_164.14                   # geostationary radius
# Asteroid arrivals are near the ecliptic and GEO is equatorial, so the
# capture burn buys 23.44 deg of plane change as well as the speed change.
# This is the term intuition drops, and it is worth several hundred m/s.
# 23.44 deg is the J2000.0 obliquity of the ecliptic, epsilon_0 = 84,381.406
# arcsec = 23.4392794 deg (IERS Conventions 2010, Table 1.1, p. 17), rounded.
# Arriving exactly in the ecliptic is the nominal assumption; it is not each
# asteroid's measured inclination (GR rc-601).
_COS_ECLIPTIC_TILT = math.cos(math.radians(23.44))
_V_GEO_KM_S      = math.sqrt(MU_EARTH_KM3_S2 / R_GEO_KM)
_V_ESC_GEO_KM_S  = math.sqrt(2.0) * _V_GEO_KM_S
_V_LEO_KM_S      = math.sqrt(MU_EARTH_KM3_S2 / R_LEO_KM)
_V_ESC_LEO_KM_S  = math.sqrt(2.0) * _V_LEO_KM_S
# The GEO transfer ellipse, LEO perigee to GEO apogee.
_A_GTO_KM           = (R_LEO_KM + R_GEO_KM) / 2.0
_V_GTO_PERIGEE_KM_S = math.sqrt(MU_EARTH_KM3_S2 * (2.0 / R_LEO_KM - 1.0 / _A_GTO_KM))
_V_GTO_APOGEE_KM_S  = math.sqrt(MU_EARTH_KM3_S2 * (2.0 / R_GEO_KM - 1.0 / _A_GTO_KM))


def _circularise_at_geo_km_s(v_apogee_km_s: float) -> float:
    """One apogee burn that circularises at GEO and removes the plane change.

    Law of cosines, not a sum: a burn that changes speed and direction at once
    costs less than doing both separately, and adding them would overstate
    every GEO arrival in the model.
    """
    return math.sqrt(v_apogee_km_s * v_apogee_km_s
                     + _V_GEO_KM_S * _V_GEO_KM_S
                     - 2.0 * v_apogee_km_s * _V_GEO_KM_S * _COS_ECLIPTIC_TILT)


# Finishing a GTO-shaped capture: 1.836 km/s, and independent of how fast the
# spacecraft arrived, which is why it is a constant rather than a term.
_DV_GTO_APOGEE_TO_GEO_KM_S = _circularise_at_geo_km_s(_V_GTO_APOGEE_KM_S)

# Aerocapture at Earth into an ellipse whose apogee is at GEO, then the same
# apogee burn.  Drag removes the arrival energy whatever it was, so this is
# FLAT in v_infinity: 1.737 km/s at every arrival speed.
#
# ⚠️  It is not an aerobrake TRIM like the LEO case.  At LEO drag can do the
# whole job and the propulsive residue is 100 m/s; at GEO drag can only lower
# the apogee to GEO, and circularising there is still 1.7 km/s of real burn.
# Copying `DV_AEROBRAKE_TRIM_KM_S` here would understate a GEO arrival by 17x.
_A_GEO_AEROCAPTURE_KM = ((6_378.14 + 100.0) + R_GEO_KM) / 2.0
DV_GEO_AEROCAPTURE_ARRIVAL_KM_S = _circularise_at_geo_km_s(
    math.sqrt(MU_EARTH_KM3_S2 * (2.0 / R_GEO_KM - 1.0 / _A_GEO_AEROCAPTURE_KM)))

R_MOON_ORBIT_KM  = 384_400.0           # lunar mean orbital radius
# NRHO insertion at apogee, Module 3 DELTA_V_REFERENCE "TLI → NRHO insertion".
DV_NRHO_INSERTION_KM_S = 0.450
# Periapsis-raise burn to finish an aerobraked capture, Module 3
# "NEA → LEO delivery (aerobraked)".
DV_AEROBRAKE_TRIM_KM_S = 0.100
# Deorbit from a 200-km circular parking orbit onto an entry trajectory.  Small
# but not zero, and the all-propulsive Earth-surface return has to pay it: that
# architecture captures into LEO and then still has to come down.  Standard
# figure for lowering perigee to ~50 km from a 200-km circular orbit.  A
# scenario: no source is named, and no entry interface, flight-path angle or
# capsule is stated (GR rc-599).
DV_LEO_DEORBIT_KM_S = 0.100

# ── Lunar surface  (v1.6.0) ──────────────────────────────────────────────────
# From a cislunar (NRHO) depot down to the surface, Module 3 DELTA_V_REFERENCE:
#   NRHO → LLO   0.73 km/s        LLO → surface   2.05 km/s
# The descent was 1.87 until calc 1.30.0, when spacecost v0.9.0 re-pinned it to
# the 2,050 m/s Apollo 15-17 flew (NASA SP-4029).  Typed, not read, so a
# Delta-v row moving cannot reach Stage 4 without a calc release.
DV_NRHO_TO_LUNAR_SURFACE_KM_S = 0.730 + 2.050

# ── Mars  (v1.6.0) ───────────────────────────────────────────────────────────
# Mars GM is the planet's, from JPL's MAR097 satellite ephemeris: 42,828.37362
# km3/s2 (JPL SSD Planetary Satellite Physical Parameters), to two decimals.
# The DE440 Mars-SYSTEM GM in JPL's Astrodynamic Parameters, 42,828.375816,
# rounds to .38; settle which basis is meant before moving it (GR rc-654).
# The semi-major axis 1.523679 AU is JPL TR 32-77's mean element (Table 2-1,
# p. 12; its elements run from epoch 1950.0).  NSSDCA's J2000 mean element is
# 1.52366231 AU, 1.7e-5 AU lower; the 1950.0 figure is the one kept (GR rc-603).
# The radius under both Mars orbits is NSSDCA's 3,396.2 km equatorial radius.
MU_MARS_KM3_S2   = 42_828.37           # Mars gravitational parameter
R_MARS_PARK_KM   = 3_396.2 + 200.0     # 200-km circular parking orbit
A_MARS_AU        = 1.523_679           # Mars semi-major axis
# Terminal propulsive descent after aeroentry, Module 3 "Mars entry → surface".
DV_MARS_RETROPROP_KM_S = 0.800
# Propulsive descent from low Mars orbit with NO atmospheric help; the
# fallback when aerocapture is switched off.  Mirrors the 4.1 km/s ascent.
DV_MARS_POWERED_DESCENT_KM_S = 4.100

# ── Mars orbit depot  (v1.18.0) ──────────────────────────────────────────────
# The 1-sol elliptical staging orbit, 250 x 33,793 km altitude, Module 3
# DELTA_V_REFERENCE "Mars arrival -> 1-sol orbit (MOI)".  Its period is 24.60 h
# against a sol's 24.62, which is where the name comes from, and NASA DRA 5.0
# stages there for the reason NRHO is the cislunar depot: capture only has to
# BIND the orbit, and the burn happens deep at periapsis where Oberth pays.
#
# Both velocities below are constants of the DEPOT, not of the arriving
# candidate, so they are resolved once here rather than per call.  That is
# defect class 3 in LESSONS.md, "a quantity asked at a finer granularity than it
# has answers", and this function runs twice per catalog row.
# The altitudes are DRA 5.0's (NASA SP-2009-566, printed p. 22: "a 1-sol
# orbit (250 km x 33,793 km)"), over NSSDCA's 3,396.2 km equatorial radius
# (GR rc-693).
R_MARS_1SOL_PERIAPSIS_KM = 3_396.2 +    250.0
R_MARS_1SOL_APOAPSIS_KM  = 3_396.2 + 33_793.0
_A_MARS_1SOL_KM = (R_MARS_1SOL_PERIAPSIS_KM + R_MARS_1SOL_APOAPSIS_KM) / 2.0
_V_ESC_MARS_1SOL_KM_S = math.sqrt(2.0 * MU_MARS_KM3_S2 / R_MARS_1SOL_PERIAPSIS_KM)
_V_ELL_MARS_1SOL_KM_S = math.sqrt(MU_MARS_KM3_S2 * (2.0 / R_MARS_1SOL_PERIAPSIS_KM
                                                    - 1.0 / _A_MARS_1SOL_KM))


def _leo_departure_dv_km_s(v_inf_km_s: float) -> float:
    """Δv to go from circular LEO onto a hyperbola with this v_infinity.

    Symmetric with capture: the same expression gives the propulsive cost of
    arriving from a hyperbola and circularising back into LEO.
    """
    v_leo = math.sqrt(MU_EARTH_KM3_S2 / R_LEO_KM)
    v_esc = math.sqrt(2.0) * v_leo
    return math.sqrt(v_esc * v_esc + v_inf_km_s * v_inf_km_s) - v_leo


def _cislunar_capture_dv_km_s(v_inf_km_s: float) -> float:
    """Δv to capture from an arrival hyperbola into a cislunar (NRHO) depot.

    Two burns, and the first one is where the saving lives:

      1. Capture at LOW PERIGEE into an ellipse whose apogee reaches lunar
         distance.  Burning deep in Earth's well takes the Oberth benefit, so
         killing the hyperbolic excess costs far less here than it would out
         at lunar distance:
             Δv₁ = √(v_esc² + v_inf²) − √(μ(2/r_p − 1/a_ellipse))
      2. NRHO insertion at apogee, Module 3's 450 m/s.

    The result is markedly CHEAPER than circularising into LEO, because LEO
    capture has to kill the entire perigee velocity down to circular while
    this only has to bind the orbit.  At v_inf = 3 km/s: ~0.96 km/s to a
    cislunar depot against ~3.59 km/s to LEO.

    That is the single most consequential fact in the delivery-architecture
    model: the destination that pays the most per kilogram is also the
    cheapest one to reach.
    """
    v_leo = math.sqrt(MU_EARTH_KM3_S2 / R_LEO_KM)
    v_esc = math.sqrt(2.0) * v_leo
    v_hyp = math.sqrt(v_esc * v_esc + v_inf_km_s * v_inf_km_s)
    a_ell = (R_LEO_KM + R_MOON_ORBIT_KM) / 2.0
    v_ell = math.sqrt(MU_EARTH_KM3_S2 * (2.0 / R_LEO_KM - 1.0 / a_ell))
    return max(0.0, v_hyp - v_ell) + DV_NRHO_INSERTION_KM_S


def _geo_capture_dv_km_s(v_inf_km_s: float) -> float:
    """Propulsive Δv to capture from an arrival hyperbola into GEO.

    Two routes, and unlike the cislunar case NEITHER ALWAYS WINS, so both are
    priced and the cheaper is taken:

      (a) DIRECT.  Meet GEO at its own radius and kill the hyperbolic excess
          plus the plane change in one burn out there.  Cheap when the
          spacecraft arrives slowly, because there is little excess to kill
          and the burn is done at a low orbital speed.

      (b) OBERTH.  Capture at LEO perigee into a GTO-shaped ellipse, taking
          the Oberth benefit deep in the well, then circularise and change
          plane at apogee.  The perigee burn is efficient but the apogee burn
          is fixed at 1.730 km/s however the spacecraft got there.

    ⚠️  THAT 1.730 IS NOT MODULE 2's 1.836, AND THE TWO MUST NOT BE
    RECONCILED.  They are the same manoeuvre buying a different plane change.
    Module 2 prices a kilogram LAUNCHED from Earth, which parks at the 28.5
    deg of a Canaveral ascent; this module prices a kilogram ARRIVING from an
    asteroid, which comes in near the ecliptic, 23.44 deg off the equator.
    Coplanar the same burn would be 1.477, so the inclination is worth 253 m/s
    on arrival and 359 on launch.  Making them agree would put a launch
    site's latitude into an interplanetary trajectory.

    (a) wins below v_inf = 3.585 km/s and (b) above it: 2.05 against 2.55 at
    v_inf = 1, and 4.00 against 3.58 at v_inf = 5.  **That is the difference
    from `_cislunar_capture_dv_km_s`, where the Oberth route always wins**,
    and the reason is the apogee burn.  A cislunar depot is captured into by
    BINDING an ellipse, which costs 450 m/s; GEO has to be circularised into,
    which costs four times that and does not fall with arrival speed.

    So the destination that is cheapest to reach from an asteroid is still
    cislunar, at 0.59 km/s against GEO's 2.05, BOTH AT v_inf = 1.  Quote them
    at one arrival speed or not at all: cislunar's oft-quoted 0.96 is its
    v_inf = 3 figure, and pairing that with GEO's v_inf = 1 best case compares
    two different arrivals.  Cislunar wins at every v_inf either way.
    """
    # (a) direct capture at the GEO radius
    v_hyp_at_geo = math.sqrt(_V_ESC_GEO_KM_S * _V_ESC_GEO_KM_S
                             + v_inf_km_s * v_inf_km_s)
    direct = _circularise_at_geo_km_s(v_hyp_at_geo)

    # (b) Oberth capture at low perigee, then the fixed apogee burn
    v_hyp_at_leo = math.sqrt(_V_ESC_LEO_KM_S * _V_ESC_LEO_KM_S
                             + v_inf_km_s * v_inf_km_s)
    oberth = ((v_hyp_at_leo - _V_GTO_PERIGEE_KM_S)
              + _DV_GTO_APOGEE_TO_GEO_KM_S)

    return direct if direct < oberth else oberth


def _gto_capture_dv_km_s(v_inf_km_s: float) -> float:
    """Propulsive Δv to capture from an arrival hyperbola into a GTO depot.

    (v1.31.0.)  One burn, at LEO perigee, down to the GTO perigee speed:
        Δv = √(v_esc,LEO² + v_inf²) − v_GTO,perigee
    which is route (b) of `_geo_capture_dv_km_s` without its apogee burn.  The
    depot is the ellipse itself, so capture only has to BIND it, the same
    trade NRHO wins on: 1.17 km/s at v_inf = 3, against cislunar's 0.94 and
    LEO's 3.63 at the same arrival.  Cislunar still wins at every v_inf, by
    the 0.23 km/s its lunar-distance apogee is worth.

    ⚠️  NO PLANE CHANGE IS CHARGED, AND THAT IS A DECISION, NOT AN OMISSION.
    The depot is in a 28.5 deg GTO, the plane a Canaveral launch puts its
    customers in.  An arrival hyperbola can be targeted into any plane that
    contains its asymptote, at a mid-course cost far inside this model's
    noise, so an arrival whose asymptote lies within 28.5 deg of the equator
    reaches the depot's plane for nothing.  Near-ecliptic arrivals do (the
    ecliptic is 23.44 deg off the equator); a high-inclination body's may not,
    and for those this figure is OPTIMISTIC.  GEO is different in kind: an
    equatorial orbit contains only equatorial asymptotes, which is why
    `_geo_capture_dv_km_s` pays its 23.44 deg on every arrival.  The line of
    apsides is assumed free too; J2 turns it through all of them in months.

    Never negative: an arrival slower than the GTO perigee speed would already
    be bound, and nothing in this model arrives that slowly (v_esc,LEO alone
    is 11.0 km/s against 10.2).
    """
    v_hyp_at_leo = math.sqrt(_V_ESC_LEO_KM_S * _V_ESC_LEO_KM_S
                             + v_inf_km_s * v_inf_km_s)
    return max(0.0, v_hyp_at_leo - _V_GTO_PERIGEE_KM_S)


def _transfer_legs_for_apsis(
    a: float, e: float, i: float, r_target: float,
) -> Optional[Dict[str, float]]:
    """Full Δv leg set for rendezvousing at one specific apsis, in km/s.

    Split out of `asteroid_transfer_dv_km_s` in v1.10.0 so both apsides can be
    priced and the cheaper one CHOSEN rather than guessed.  See
    `asteroid_transfer_options_km_s` for why that matters.

    All heliocentric work is in canonical units (Earth orbit radius = 1, Earth
    orbital speed = 1) and converted to km/s at the end.
    """
    if r_target <= 0:
        return None

    # ── 1. Transfer ellipse from r=1 to r=r_target ───────────────────────────
    a_t = (1.0 + r_target) / 2.0
    v_t_at_earth_sq = 2.0 / 1.0 - 1.0 / a_t
    if v_t_at_earth_sq <= 0:
        return None
    v_t_at_earth = math.sqrt(v_t_at_earth_sq)

    # ── 2. v_infinity at Earth departure, plane change included ──────────────
    # Law of cosines between the transfer velocity and Earth's (speed 1).
    cos_i = math.cos(math.radians(i))
    v_inf_sq = v_t_at_earth ** 2 + 1.0 - 2.0 * v_t_at_earth * cos_i
    v_inf = math.sqrt(max(v_inf_sq, 0.0)) * V_EARTH_KM_S

    # ── 3. LEO departure ─────────────────────────────────────────────────────
    dv_depart = _leo_departure_dv_km_s(v_inf)

    # ── 4. Apsis rendezvous burn ─────────────────────────────────────────────
    v_t_at_target_sq = 2.0 / r_target - 1.0 / a_t
    v_ast_at_target_sq = 2.0 / r_target - 1.0 / a
    if v_t_at_target_sq <= 0 or v_ast_at_target_sq <= 0:
        return None
    dv_match = abs(math.sqrt(v_ast_at_target_sq)
                   - math.sqrt(v_t_at_target_sq)) * V_EARTH_KM_S

    dv_out = dv_depart + dv_match

    # ── Return legs ──────────────────────────────────────────────────────────
    # Departing the asteroid costs the same apsis burn in reverse.  What
    # happens on arrival is the delivery architecture, and it differs by
    # destination far more than intuition suggests:
    #
    #   Earth surface, direct entry, no capture burn at all.  The arrival
    #     energy is dumped into a heat shield, whose mass the Module 4 cascade
    #     carries outbound and pushes back through the return burn.
    #   LEO, propulsive, the most expensive option in the model.  LEO is the
    #     deepest of the three destinations, so circularising there means
    #     killing the whole hyperbolic excess AND the escape velocity.
    #   LEO, aerobraked, trades that Δv for TPS mass and months of passes.
    #   Cislunar; cheapest, because capture only has to BIND the orbit, and
    #     the burn happens at low perigee where Oberth pays best.
    #   Lunar surface, cislunar capture, then NRHO→LLO→surface.  Airless, so
    #     that last 2.78 km/s is entirely propulsive.
    #   Mars, not an Earth return at all.  See the separate transfer below.
    dv_leo_capture = _leo_departure_dv_km_s(v_inf)
    dv_cislunar    = _cislunar_capture_dv_km_s(v_inf)

    legs = {
        "dv_out":                 dv_out,
        "v_inf":                  v_inf,
        "r_rendezvous_au":        r_target,
        "ret_earth_surface_aero": dv_match,
        # v1.10.0: capture into LEO and then LAND is not the same manoeuvre as
        # capture into LEO and stay there; the capsule still has to come down.
        # The docstring claimed the deorbit burn all along; it was never added.
        "ret_earth_surface_prop": dv_match + dv_leo_capture + DV_LEO_DEORBIT_KM_S,
        "ret_leo_prop":           dv_match + dv_leo_capture,
        "ret_leo_aero":           dv_match + DV_AEROBRAKE_TRIM_KM_S,
        "ret_cislunar_prop":      dv_match + dv_cislunar,
        # v1.19.0: GEO.  The propulsive route is a search over two capture
        # geometries rather than one formula; see `_geo_capture_dv_km_s`.
        # The aerocaptured route is FLAT in v_infinity because drag removes
        # whatever arrival energy there was, and what is left is the
        # circularisation, which is not a trim.
        "ret_geo_prop":           dv_match + _geo_capture_dv_km_s(v_inf),
        "ret_geo_aero":           dv_match + DV_GEO_AEROCAPTURE_ARRIVAL_KM_S,
        # v1.31.0: a GTO depot.  Propulsively, bind the ellipse at perigee.
        # Aerocaptured, one drag pass drops the hyperbola onto the GTO-shaped
        # ellipse and a periapsis raise at apogee lifts it out of the
        # atmosphere: the LEO trim, which is CONSERVATIVE here, since a raise
        # from ~100 to 200 km taken at a 42,164 km apogee is ~11 m/s, and the
        # sourced constant is preferred over a new one, as for mars_orbit.
        "ret_gto_prop":           dv_match + _gto_capture_dv_km_s(v_inf),
        "ret_gto_aero":           dv_match + DV_AEROBRAKE_TRIM_KM_S,
        "ret_lunar_surface_prop": dv_match + dv_cislunar
                                  + DV_NRHO_TO_LUNAR_SURFACE_KM_S,
    }

    # ── Mars: a different journey, not a discounted Earth return ─────────────
    # Delivering to Mars does not go near Earth.  The heliocentric transfer
    # runs from the asteroid's orbit to Mars' (1.524 AU), so the departure
    # burn, the arrival v_infinity and the capture are all different numbers.
    # Many NEAs have aphelia out near Mars, which makes them genuinely closer
    # to a Mars base than to Earth; a fact the model can only show if this
    # leg is computed rather than approximated.
    mars = _asteroid_to_mars_dv_km_s(a, e, i, r_target)
    if mars is not None:
        legs.update(mars)
    return legs


def asteroid_transfer_options_km_s(
    a_au: float, e: float, i_deg: float,
) -> List[Dict[str, float]]:
    """Every rendezvous geometry worth pricing for one asteroid (v1.10.0).

    A two-impulse transfer can meet the target at either apsis, and which one
    is cheaper is a property of the individual orbit; not something a rule can
    settle in advance.  Until v1.10.0 the estimator applied one:

        r_target = aphelion if aphelion >= 1 AU else perihelion

    which is right for most main-belt bodies and demonstrably wrong for others.
    The trade is between two terms that move in opposite directions.  Meeting a
    body at aphelion means a long, slow transfer whose arrival speed nearly
    matches the target's, cheap rendezvous, expensive departure.  Meeting it at
    perihelion means a short transfer, but both bodies are moving fast there and
    the match burn is large.  Which term dominates depends on a and e together,
    so it has to be evaluated, not assumed.

    Returns one full leg dict per feasible apsis, each tagged with
    `rendezvous_apsis` and `r_rendezvous_au`.  Callers pick, and because the
    right pick depends on the DESTINATION (a body reached cheaply at aphelion
    may still be a worse Mars target than the same body met at perihelion), the
    choice belongs to `asteroid_dv_options`, which knows where the cargo is
    going, rather than to this function.

    An empty list means the elements were unusable.
    """
    try:
        a = float(a_au); e = float(e); i = float(i_deg)
    except (TypeError, ValueError):
        return []
    if not (a > 0) or not (0.0 <= e < 1.0) or not (0.0 <= i <= 180.0):
        return []

    Q = a * (1.0 + e)
    q = a * (1.0 - e)

    options: List[Dict[str, float]] = []
    for label, r_target in (("aphelion", Q), ("perihelion", q)):
        legs = _transfer_legs_for_apsis(a, e, i, r_target)
        if legs is None:
            continue
        legs["rendezvous_apsis"] = label
        options.append(legs)
        if abs(Q - q) < 1e-9:
            break                      # circular orbit, the apsides coincide
    return options


def asteroid_transfer_dv_km_s(
    a_au: float, e: float, i_deg: float,
) -> Optional[Dict[str, float]]:
    """Patched-conic Δv budget for a rendezvous mission to one asteroid.

    Returns a dict of Δv legs in km/s, or None if the elements are unusable:

        dv_out                  outbound, LEO departure + apsis rendezvous
        v_inf                   arrival hyperbolic excess back at Earth
        r_rendezvous_au         where the transfer meets the target
        rendezvous_apsis        which apsis that is
        ret_earth_surface_aero  direct entry, no capture burn at all
        ret_earth_surface_prop  propulsive capture into LEO, then deorbit
        ret_leo_prop            propulsive capture into LEO
        ret_leo_aero            aerocapture + aerobraking, trim burn only
        ret_cislunar_prop       Oberth capture + NRHO insertion

    v1.5.0, was a 3-tuple (out, return_propulsive, return_aerocapture) when
    Earth's surface was the only destination the pipeline could model.

    v1.10.0; the rendezvous apsis is now searched (see
    `asteroid_transfer_options_km_s`).  This wrapper resolves it against an
    EARTH round trip, which is what the validation figures below were measured
    against; Module 4 itself calls the options function and resolves against
    the destination actually being flown.

    VALIDATED against Module 3's independently-sourced DELTA_V_REFERENCE:
      target                              estimator   reference
      main belt (a=2.7, e=0.1, i=10°)     10.43 km/s   10.5 km/s (Module 3)
      moderate NEA (a=1.2, e=0.3, i=8°)    5.58 km/s    6.5 km/s (Module 3)
      Bennu   (a=1.126, e=0.204, i=6.0°)   4.64 km/s   ~5.1 km/s (published)
      Eros    (a=1.458, e=0.223, i=10.8°)  6.10 km/s   ~6.5 km/s (published)
      Itokawa (a=1.324, e=0.280, i=1.6°)   4.14 km/s   ~4.6 km/s (published)
    Every one of those resolves to the aphelion option, so the figures are
    unchanged by the apsis search; it only moves bodies the old rule got wrong.
    """
    options = asteroid_transfer_options_km_s(a_au, e, i_deg)
    if not options:
        return None
    return min(options, key=lambda o: o["dv_out"] + o["ret_earth_surface_prop"])


def _asteroid_to_mars_dv_km_s(
    a: float, e: float, i_deg: float, r_target: float,
) -> Optional[Dict[str, float]]:
    """Δv from an asteroid to the Martian surface, in km/s.

    Same patched-conic treatment as the Earth legs, but the heliocentric
    transfer terminates at Mars' orbit instead of Earth's, and the capture is
    into Mars' gravity well.

    Returns the propulsive and aerocaptured surface arrivals, or None if the
    transfer geometry does not close.  Mars has an atmosphere, so aerocapture
    is genuinely available, and it is worth several km/s.
    """
    # ── 1. Transfer ellipse from the asteroid's apsis to Mars' orbit ─────────
    a_t = (r_target + A_MARS_AU) / 2.0
    v_t_at_ast_sq  = 2.0 / r_target - 1.0 / a_t
    v_ast_sq       = 2.0 / r_target - 1.0 / a
    v_t_at_mars_sq = 2.0 / A_MARS_AU - 1.0 / a_t
    if min(v_t_at_ast_sq, v_ast_sq, v_t_at_mars_sq) <= 0:
        return None

    # ── 2. Departure burn at the asteroid, plane change included ────────────
    # Law of cosines, same as the Earth-departure treatment: the asteroid's
    # inclination has to be bought out to reach Mars' (nearly co-planar) orbit.
    cos_i = math.cos(math.radians(i_deg))
    dv_dep_sq = (v_t_at_ast_sq + v_ast_sq
                 - 2.0 * math.sqrt(v_t_at_ast_sq * v_ast_sq) * cos_i)
    dv_depart = math.sqrt(max(dv_dep_sq, 0.0)) * V_EARTH_KM_S

    # ── 3. Arrival v_infinity at Mars ───────────────────────────────────────
    v_mars = math.sqrt(1.0 / A_MARS_AU)          # circular, canonical units
    v_inf_mars = abs(math.sqrt(v_t_at_mars_sq) - v_mars) * V_EARTH_KM_S

    # ── 4. Capture and descent ──────────────────────────────────────────────
    v_circ = math.sqrt(MU_MARS_KM3_S2 / R_MARS_PARK_KM)
    v_esc  = math.sqrt(2.0) * v_circ
    dv_capture = math.sqrt(v_esc * v_esc + v_inf_mars * v_inf_mars) - v_circ

    # v1.18.0: capture into the 1-sol DEPOT orbit, which is a different and
    # much cheaper manoeuvre than the circularisation above; at a Hohmann
    # arrival (v_inf 2.65 km/s) it is 0.90 km/s against 2.10.  The saving is
    # the apoapsis that never has to be brought down.
    dv_capture_1sol = (math.sqrt(_V_ESC_MARS_1SOL_KM_S * _V_ESC_MARS_1SOL_KM_S
                                 + v_inf_mars * v_inf_mars)
                       - _V_ELL_MARS_1SOL_KM_S)

    return {
        "v_inf_mars":              v_inf_mars,
        "dv_depart_for_mars":      dv_depart,
        # Aeroentry: the atmosphere absorbs capture AND most of the descent,
        # leaving only terminal retropropulsion.  Paid for in TPS mass.
        "ret_mars_surface_aero":   dv_depart + DV_MARS_RETROPROP_KM_S,
        # All-propulsive: capture into low Mars orbit, then fly the lander
        # down against gravity with no atmospheric help.  Brutal, and the
        # reason nobody plans a Mars mission this way.
        "ret_mars_surface_prop":   dv_depart + dv_capture
                                   + DV_MARS_POWERED_DESCENT_KM_S,
        # ── Mars ORBIT depot (v1.18.0) ───────────────────────────────────────
        # Nothing lands, so neither the retropropulsion nor the powered
        # descent applies and there is no entry-survival fraction on the
        # price side either.  What is left is the departure burn and the
        # capture.
        "ret_mars_orbit_prop":     dv_depart + dv_capture_1sol,
        # Aerocapture into the 1-sol ellipse, then a periapsis-raise burn to
        # get out of the atmosphere: Odyssey and MRO flew exactly this at
        # Mars.  Charged at the Earth aerobrake trim, which is CONSERVATIVE
        # here; the real raise from an aerocapture periapsis to 250 km, taken
        # at a 37,189 km apoapsis, is ~12 m/s against the 100 charged.  The
        # existing sourced constant is preferred over a new invented one for
        # a term this far inside the noise of the departure burn.
        "ret_mars_orbit_aero":     dv_depart + DV_AEROBRAKE_TRIM_KM_S,
    }


# ─────────────────────────────────────────────────────────────────────────────
# DELIVERY ARCHITECTURE  (v1.5.0)
# ─────────────────────────────────────────────────────────────────────────────
# `delivery_destination` is not a price label; it selects a physically
# different mission.  Each architecture decides which return leg is flown and
# which cost lines exist at all.
#
#   uses_tps        heat shield hauled outbound and pushed back through the
#                   return burn (direct entry, or aerobraked capture)
#   window_phasing_au  the heliocentric orbit a DEPARTURE WINDOW is phased
#                   against; see `window_phasing_au()` below
#   returns_to_earth  the cargo enters the atmosphere.  Drives the re-entry
#                   capsule, the Earth recovery campaign, and the full
#                   launch+re-entry Part 450 licence.
#
# An in-space delivery swaps the re-entry capsule for a berthing adapter, the
# $15M recovery campaign for $2M of depot handover, and the combined licence
# for the launch-only one.

DELIVERY_ARCHITECTURES: Dict[str, dict] = {
    "earth_surface": {
        "returns_to_earth": True,
        "aero_leg":  "ret_earth_surface_aero",
        "prop_leg":  "ret_earth_surface_prop",
        "aero_allowed": True,
        "window_phasing_au": 1.0,
        "label": "re-entry capsule to Earth's surface",
    },
    "leo": {
        "returns_to_earth": False,
        "aero_leg":  "ret_leo_aero",
        "prop_leg":  "ret_leo_prop",
        "aero_allowed": True,     # aerocapture + multi-pass aerobraking
        "window_phasing_au": 1.0,
        "label": "berthed at an LEO depot",
    },
    # v1.19.0.  A depot, so a berthing adapter and no lander, and the cargo
    # never re-enters, so no capsule and no recovery campaign.  Aerocapture is
    # allowed because the arrival passes through Earth's atmosphere on the way
    # in, which is what separates this from `cislunar` directly below.
    # v1.31.0.  The same depot hardware as geo, one orbit lower: a berthing
    # adapter, no capsule, no recovery campaign.  Aerocapture is allowed for
    # the same reason as geo's, the arrival passes perigee in the atmosphere.
    "gto": {
        "returns_to_earth": False,
        "aero_leg":  "ret_gto_aero",
        "prop_leg":  "ret_gto_prop",
        "aero_allowed": True,     # one drag pass onto the GTO ellipse
        "window_phasing_au": 1.0,
        "label": "berthed at a GTO refuelling depot",
    },
    "geo": {
        "returns_to_earth": False,
        "aero_leg":  "ret_geo_aero",
        "prop_leg":  "ret_geo_prop",
        "aero_allowed": True,     # aerocapture into a GEO-apogee ellipse
        "window_phasing_au": 1.0,
        "label": "berthed at a geostationary servicing depot",
    },
    "cislunar": {
        "returns_to_earth": False,
        "aero_leg":  None,        # never passes through the atmosphere
        "prop_leg":  "ret_cislunar_prop",
        "aero_allowed": False,
        "window_phasing_au": 1.0,
        "label": "berthed at a cislunar (NRHO) depot",
    },
    "lunar_surface": {
        "returns_to_earth": False,
        "aero_leg":  None,        # the Moon has no atmosphere to brake against
        "prop_leg":  "ret_lunar_surface_prop",
        "aero_allowed": False,
        "needs_lander": True,
        "window_phasing_au": 1.0,
        "label": "landed at a lunar surface base",
    },
    # v1.18.0.  No `needs_lander`, so this carries a $60k/kg berthing adapter
    # rather than the $200k/kg lander mars_surface pays for; a depot is
    # berthed with, not landed on.  That is the second of the two cost lines
    # that separate the Mars pair, the first being the entry-survival
    # fraction on the price side.
    "mars_orbit": {
        "returns_to_earth": False,
        "aero_leg":  "ret_mars_orbit_aero",
        "prop_leg":  "ret_mars_orbit_prop",
        "aero_allowed": True,     # aerocapture into the ellipse; Odyssey / MRO
        # v1.19.2: MARS, not Earth.  A depot in Mars orbit is reached by
        # the same heliocentric transfer as the surface below it.
        "window_phasing_au": A_MARS_AU,
        "label": "berthed at a 1-sol Mars-orbit depot",
    },
    "mars_surface": {
        "returns_to_earth": False,
        "aero_leg":  "ret_mars_surface_aero",
        "prop_leg":  "ret_mars_surface_prop",
        "aero_allowed": True,     # Mars aerocapture is worth several km/s
        "needs_lander": True,
        "window_phasing_au": A_MARS_AU,
        "label": "landed at a Mars surface base",
    },
}


# Asserted rather than defaulted, and asserted at IMPORT.  A `.get(..., 1.0)`
# here would be a silent default of the WRONG value for any destination off
# Earth's orbit, which is the exact defect v1.19.2 fixed: `mars_orbit` shipped
# in v1.18.0 phasing its launch windows against Earth because the test that
# picked Mars named `mars_surface` and nothing else.  A destination that forgets
# to declare this now fails loudly on the way in, next to the table it forgot.
assert all("window_phasing_au" in a for a in DELIVERY_ARCHITECTURES.values()), (
    "DELIVERY_ARCHITECTURES entries missing window_phasing_au: %s"
    % sorted(k for k, a in DELIVERY_ARCHITECTURES.items()
             if "window_phasing_au" not in a))


_ARCH_BY_RAW_KEY: Dict[Any, dict] = {}


def delivery_architecture(destination: str) -> dict:
    """Look up the mission architecture for a delivery destination.

    An unknown destination raises ValueError naming the valid ones.  It used
    to warn and fly the mission to earth_surface, so a typo produced a full run
    of plausible numbers for a destination nobody asked for.

    v1.17.1: the resolved answer is memoised on the RAW argument, because
    `mission_cost_usd` calls this once per programme option: 458,337 times on
    a 150-row beneficiated sample with the search on, to normalise the same
    string and index the same dict.  Only the hit path is memoised.
    """
    try:
        hit = _ARCH_BY_RAW_KEY.get(destination)
    except TypeError:
        hit = None                    # unhashable caller; skip the memo
    if hit is not None:
        return hit

    key = str(destination or "").strip().lower()
    if key not in DELIVERY_ARCHITECTURES:
        raise ValueError(f"Unknown delivery_destination {destination!r}.  "
                         f"Valid: {', '.join(sorted(DELIVERY_ARCHITECTURES))}")

    arch = DELIVERY_ARCHITECTURES[key]
    try:
        _ARCH_BY_RAW_KEY[destination] = arch
    except TypeError:
        pass
    return arch


def window_phasing_au(destination: str) -> float:
    """Heliocentric semi-major axis a departure window to `destination` is
    phased against, in AU.

    Launch windows recur at the SYNODIC period between the asteroid and the
    body the cargo is delivered to, so the figure that belongs here is the
    DESTINATION's orbit around the Sun, not Earth's.  Everything in Earth's
    system, LEO, GEO, a cislunar depot, the lunar surface and Earth itself,
    rides Earth's orbit and phases against 1 AU; a Mars delivery waits on
    Earth-Mars alignment whichever end of the well it stops at.

    🚨  v1.19.2.  This existed as a conditional testing `== "mars_surface"`,
    written in two places, and `mars_orbit` therefore phased against EARTH from
    the moment v1.18.0 shipped it: the same heliocentric transfer, the same
    arrival at Mars' orbit, and a launch cadence taken from the wrong planet.
    Measured on a 38,892-row stride sample of the catalog's 1,555,667
    semi-major axes, that is the wrong answer on 99.97% of rows, and it is too
    SHORT on 99.46% of them: the median synodic period goes 1.2976 yr against
    Earth to 3.3033 yr against Mars.
    The `mars_surface` cadence versions.md records, 3.798 yr raw against ~1.37
    everywhere else, is the same term doing the same thing one leg further
    down, which is what makes the old value visibly wrong rather than merely
    different.

    Reading it off `DELIVERY_ARCHITECTURES` rather than re-testing a name is
    the point: the architecture table is where a destination already declares
    its physical mission, so the next one to be added is asked this question
    where its author is already working, instead of in two conditionals
    thousands of lines away that name a destination it is not.
    """
    return delivery_architecture(destination)["window_phasing_au"]


def uses_tps(config: CalcConfig) -> bool:
    """True when this architecture CAN fly a heat shield.

    Aerocapture is a request, not a guarantee: a cislunar delivery never
    touches the atmosphere, so asking for aerocapture there gets you a
    propulsive capture and no TPS mass.

    v1.10.0: this answers "is aerocapture on the menu", not "is it flown".
    Whether it actually pays is decided per asteroid; see
    `asteroid_dv_options`.
    """
    arch = delivery_architecture(config.delivery_destination)
    return bool(config.use_aerocapture_return and arch["aero_allowed"])


# Earth's entry interface, 125 km up: where an entry speed is quoted.
_R_ENTRY_INTERFACE_KM = 6_378.14 + 125.0


def earth_entry_speed_km_s(v_inf_km_s: float) -> float:
    """Speed at Earth's entry interface for an arrival at this v_infinity."""
    v_esc_sq = 2.0 * MU_EARTH_KM3_S2 / _R_ENTRY_INTERFACE_KM
    return math.sqrt(v_esc_sq + v_inf_km_s * v_inf_km_s)


def tps_frac_for_entry(v_inf_km_s: Optional[float], config: CalcConfig) -> float:
    """Heat-shield mass per kg returned for an Earth entry at this arrival.

    `heat_shield_frac_of_payload` at `tps_reference_entry_km_s`, scaled by
    entry speed to the power `tps_entry_speed_exponent` (General_Research
    rc-134; the basis is at the config).  Without an arrival v_infinity, as on
    the uniform-Δv fallback, or with `scale_tps_with_entry_speed` off, the flat
    fraction.
    """
    frac = config.heat_shield_frac_of_payload
    if (not config.scale_tps_with_entry_speed or v_inf_km_s is None
            or not math.isfinite(v_inf_km_s) or v_inf_km_s < 0.0):
        return frac
    v_e = earth_entry_speed_km_s(float(v_inf_km_s))
    return frac * (v_e / config.tps_reference_entry_km_s) ** config.tps_entry_speed_exponent


def _dv_fallback_m_s(config: CalcConfig, aero: bool) -> Tuple[float, float]:
    """Uniform reference Δv for a row whose orbital elements are unusable.

    Pre-v1.4.0 behaviour, retained as the fallback.  No elements means no
    v_infinity, so the destination-specific capture cannot be derived;
    approximate it from Module 3's reference figures instead.
    """
    dv_out            = config.default_dv_outbound_m_s
    dv_ret_propulsive = config.default_dv_return_m_s
    if config.delivery_destination == "cislunar":
        # Module 3 "NEA → cislunar NRHO (Oberth capture)" vs "NEA → Earth
        # return (propulsive)": 960 / 5,500 of the propulsive budget.
        dv_ret = dv_ret_propulsive * (960.0 / 5_500.0)
    elif aero:
        dv_ret = max(500.0, dv_ret_propulsive - config.aerocapture_dv_savings_m_s)
    else:
        dv_ret = dv_ret_propulsive
    return dv_out, dv_ret


def asteroid_dv_options(
    asteroid_row: Row, config: CalcConfig,
) -> List[Dict[str, object]]:
    """Every (return mode × rendezvous apsis) worth flying to this asteroid.

    v1.10.0.  Two things that were global settings are properly per-asteroid
    decisions, and both were being made for the whole catalog at once:

    RETURN MODE.  `use_aerocapture_return` FORCED aerocapture wherever the
    architecture allowed it.  But aerocapture is a trade, not a free saving: it
    buys Δv with a heat shield massing 15% of the returned payload, hauled out
    from Earth as dead mass and pushed back through the return burn.  For a
    target arriving slowly the Δv it saves is small and the TPS is not worth
    carrying; for a fast one it is worth several km/s.  Where the crossover
    falls depends on the asteroid's arrival v_infinity and on the stage's Isp,
    so it belongs here with the other per-target choices, alongside the vehicle
    and the propellant; both of which the model has always picked per asteroid.

    RENDEZVOUS APSIS.  Which apsis is cheaper depends on the destination as
    well as the orbit, because the outbound and return legs are priced against
    different bodies: a Mars delivery pays no Earth capture at all, so a
    geometry that is poor for an Earth return can be the best one for Mars.

    Returns a list of dicts with `aero`, `dv_out_m_s`, `dv_ret_m_s`,
    `rendezvous_apsis` and `tps_frac`, best apsis already resolved for each
    return mode.  Never empty: a row with unusable elements gets the single
    uniform-Δv fallback option.

    With `offer_both_apsides` on each return mode offers every apsis, smaller
    round trip first so a tie resolves as it does with the flag off, and the
    mission search chooses.  A sum of two burns made on different stages by
    different masses does not order missions.
    """
    arch = delivery_architecture(config.delivery_destination)
    # Which return modes exist here at all.  Cislunar and the lunar surface
    # have no atmosphere to brake against, so they are propulsive-only whatever
    # the config asks for.
    modes = [False]
    if config.use_aerocapture_return and arch["aero_allowed"]:
        modes = [True, False] if config.optimise_architecture_per_asteroid else [True]

    options = asteroid_transfer_options_km_s(
        asteroid_row.get("semi_major_axis_au"),
        asteroid_row.get("eccentricity"),
        asteroid_row.get("inclination_deg"),
    ) if config.use_per_asteroid_dv else []

    out: List[Dict[str, object]] = []
    for aero in modes:
        leg = arch["aero_leg"] if aero else arch["prop_leg"]
        offers: List[Dict[str, object]] = []
        for legs in options:
            if leg not in legs:
                continue                # Mars geometry that did not close
            # The 3,000 and 300 m/s floors are model safeguards, not typical
            # leg requirements, and have no source; NHATS's best round trip,
            # 2000 SG344, totals 3.549 km/s (GR rc-387).
            dv_out = min(max(legs["dv_out"] * 1_000.0, 3_000.0),
                         config.max_dv_outbound_m_s)
            dv_ret = min(max(legs[leg] * 1_000.0, 300.0),
                         config.max_dv_outbound_m_s)
            departure = legs["dv_depart_for_mars" if "mars" in leg
                             else "ret_earth_surface_aero"]
            offers.append({"dv_out_m_s": dv_out, "dv_ret_m_s": dv_ret,
                           "rendezvous_apsis": legs["rendezvous_apsis"],
                           "dv_capture_m_s": max(0.0, legs[leg] - departure) * 1_000.0,
                           "v_inf_km_s": legs.get("v_inf")})
        # Resolve the apsis against the round trip actually being flown, not
        # against a fixed Earth return.  The sort is stable, so a tie keeps the
        # first apsis.
        offers.sort(key=lambda o: o["dv_out_m_s"] + o["dv_ret_m_s"])
        if not offers:
            dv_out, dv_ret = _dv_fallback_m_s(config, aero)
            offers = [{"dv_out_m_s": dv_out, "dv_ret_m_s": dv_ret,
                       "rendezvous_apsis": "reference"}]
        for offer in (offers if config.offer_both_apsides else offers[:1]):
            offer["aero"]     = aero
            offer["tps_frac"] = (tps_frac_for_entry(offer.get("v_inf_km_s"), config)
                                 if aero and "mars" not in leg
                                 else config.heat_shield_frac_of_payload if aero
                                 else 0.0)
            out.append(offer)
    if config.gate_surface_escape:
        shortfall = surface_escape_shortfall_m_s(asteroid_row, config)
        out = [offer for offer in out if offer["dv_ret_m_s"] >= shortfall]
    return out


def _resolve_dv_options(dv_options, config: CalcConfig) -> List[tuple]:
    """`asteroid_dv_options`' dicts as the scalars the search reads:
    `(index, dv_out, dv_ret, tps_frac, aero, apsis, dv_capture)`."""
    return [
        (i,
         float(o["dv_out_m_s"]),
         float(o["dv_ret_m_s"]),
         float(o.get("tps_frac", config.heat_shield_frac_of_payload)
               if bool(o["aero"]) else 0.0),
         bool(o["aero"]),
         str(o["rendezvous_apsis"]),
         float(o.get("dv_capture_m_s", 0.0)))
        for i, o in enumerate(dv_options)
    ]


# calc 1.49.17: the constants `es_core.DvOptions` reads, by name, and the
# object built from them for the config fields in `key`.
_DV_CONSTS = (
    "V_EARTH_KM_S", "MU_EARTH_KM3_S2", "R_LEO_KM", "R_MOON_ORBIT_KM",
    "DV_NRHO_INSERTION_KM_S", "DV_LEO_DEORBIT_KM_S", "DV_AEROBRAKE_TRIM_KM_S",
    "DV_NRHO_TO_LUNAR_SURFACE_KM_S", "DV_GEO_AEROCAPTURE_ARRIVAL_KM_S",
    "_V_GEO_KM_S", "_V_ESC_GEO_KM_S", "_V_ESC_LEO_KM_S", "_V_GTO_PERIGEE_KM_S",
    "_DV_GTO_APOGEE_TO_GEO_KM_S", "_COS_ECLIPTIC_TILT", "A_MARS_AU",
    "MU_MARS_KM3_S2", "R_MARS_PARK_KM", "_V_ESC_MARS_1SOL_KM_S",
    "_V_ELL_MARS_1SOL_KM_S", "DV_MARS_RETROPROP_KM_S",
    "DV_MARS_POWERED_DESCENT_KM_S", "_R_ENTRY_INTERFACE_KM", "_G_SI")
_DV_NATIVE: Dict[str, Any] = {}


def _native_dv_options(asteroid_row: Row, config: CalcConfig) -> Optional[List[tuple]]:
    """`_resolve_dv_options(asteroid_dv_options(...))` from `es_core.DvOptions`,
    or None where Python answers (no es_core, elements it cannot use, a config
    value that is not a number)."""
    if (_ES_CORE is None or not config.use_per_asteroid_dv
            or asteroid_dv_options is not _DV_OPTIONS_ORIGINAL):
        return None
    c = _DV_NATIVE
    gate = config.gate_surface_escape
    key = (config.delivery_destination, config.use_aerocapture_return,
           config.optimise_architecture_per_asteroid, config.max_dv_outbound_m_s,
           config.offer_both_apsides, config.heat_shield_frac_of_payload,
           config.scale_tps_with_entry_speed, config.tps_reference_entry_km_s,
           config.tps_entry_speed_exponent, gate, config.default_rotation_period_h)
    if c.get("key") != key:
        arch, native = delivery_architecture(key[0]), None
        modes = [False]
        if key[1] and arch["aero_allowed"]:
            modes = [True, False] if key[2] else [True]
        # an int here only ever meets floats, and ends as one
        if all(type(key[k]) in (float, int) for k in (3, 5, 7, 8, 10)):
            names = globals()
            native = _ES_CORE.DvOptions(
                {n: float(names[n]) for n in _DV_CONSTS},
                [(m, arch["aero_leg"] if m else arch["prop_leg"]) for m in modes],
                key[3], bool(key[4]), key[5], (key[7], key[8]) if key[6] else None,
                key[10] if gate else None)
        c.update(key=key, native=native)
    if c["native"] is None:
        return None
    get = asteroid_row.get
    return c["native"].resolve(
        get("semi_major_axis_au"), get("eccentricity"), get("inclination_deg"),
        (get("estimated_mass_kg"), get("diameter_km"), get("rotation_period_h"))
        if gate else None)


_DV_OPTIONS_ORIGINAL = asteroid_dv_options


# ─────────────────────────────────────────────────────────────────────────────
# ISRU RETURN PROPELLANT  (v1.10.0, made physical, and made per-asteroid)
# ─────────────────────────────────────────────────────────────────────────────
# `use_isru_return_propellant` was a global switch that, when on, deleted the
# return propellant from the outbound mass cascade for EVERY asteroid and
# charged a flat $50/kg for it.  Three things were wrong with that, and they
# compound:
#
#   1. It did not ask what the body is made of.  An M-type with a
#      comp_ice_fraction of exactly zero manufactured its return propellant
#      out of nothing.
#   2. It did not ask what the propellant IS.  Xenon and argon are noble gases
#      present in asteroids only in trace amounts; RP-1 is a refined
#      hydrocarbon; MMH/NTO needs a nitrogen source asteroids largely lack.
#      None of them can be made at a rubble pile, and the switch made all of
#      them free.
#   3. It charged no feed, no dig time and no energy.  Making propellant means
#      mining and baking MORE rock; that is the whole cost of ISRU, and it was
#      the one part not modelled.
#
# What is makeable from asteroid material starts with hydrolox: water,
# electrolysed, cryo-cooled.  The mass balance is stoichiometric.  Electrolysis
# yields 8 kg of O2 per kg of H2 (mass ratio of O to H2 in H2O).  A hydrolox
# stage runs oxidiser-rich of stoichiometric at an O/F around 6:1, so a
# kilogram of propellant is 1/(1+6) kg of H2, and getting that H2 takes 9x its
# mass in water:
#
#     water per kg of propellant = 9 / (1 + O/F) = 1.286 kg
#
# The surplus oxygen (8/7 produced against 6/7 burnt) is vented; a real depot
# would sell it, but this model has nobody to sell it to at an asteroid.
#
# ── v1.11.0: hydrolox is no longer the only answer ───────────────────────────
# v1.10.0 hardcoded the tuple ("hydrolox",) here, which was right about the
# chemistry it knew and wrong about the question.  Electrolysing water into
# cryogenic hydrogen and oxygen is the HARDEST thing you can do with asteroid
# water, not the only thing: a solar-thermal or electrothermal steam rocket
# boils it and thrusts on the vapour at 1.00 kg of water per kg of propellant
# against hydrolox's 1.286, with no electrolyser, no liquefaction and no
# cryogenic tank.  It buys that at 190 s of Isp against 452.
#
# Which of those wins is a real trade and it varies by body: a wet, easily
# reached target favours cheap propellant, a dry or distant one favours high
# Isp, so it belongs in the per-asteroid architecture search, not in a
# constant.  Module 3 now states the feed ratio and the feed MATERIAL on each
# propellant row (`isru_feed_kg_per_kg`, `isru_feed_material`), and this
# function reads them.
#
# Two feed materials exist:
#   "water"     the ratio is water per kg of propellant, so the REGOLITH to dig
#               is that divided by the body's ice fraction and the recovery.
#   "regolith"  the propellant IS bulk rock (a mass driver's reaction mass), so
#               the ratio is already regolith per kg and no water is required.
#
# Methalox is still deliberately excluded, and since 2026-10-16 that is a
# measurement rather than a caution (CLAUDE.md, "Measured and declined").
# Two routes were tried as a scratch propellant row on a 3,035-body cislunar
# subset (P, D, Z, T, X, Xc), Stage 4 only:
#   CO2 ice + water   CO2 + 2 H2O -> CH4 + 2 O2.  At O/F 3.6 a kg of methalox
#                     takes 0.596 kg CO2 and 0.488 kg water; with the comet ice
#                     mix (water 0.892, CO2 0.102; Rubin et al. 2019, MNRAS 489,
#                     594) that is 5.85 kg of ice against hydrolox's 1.44.  The
#                     feed overruns the rig's throughput cap on most missions,
#                     so it improved 0 rows in every cell.
#   organics + water  C + 2 H2O -> CH4 + O2, plus water split for oxidiser:
#                     0.881 kg water and 0.163 kg carbon per kg.  Improved 0
#                     rows in the full search, 31% only with electric
#                     propulsion excluded, and its carbon-reduction step has no
#                     source; it was charged nothing.
# Reactor scale: Kleinhenz & Paz, AIAA 2017-0423 (NTRS 20170005179), a 1.7 t,
# 35-52 kW CH4/O2 plant for Mars.  Re-open with a sourced carbon-reduction
# process, not by asserting a yield.
_HYDROLOX_OF_RATIO         = 6.0
WATER_KG_PER_KG_HYDROLOX   = 9.0 / (1.0 + _HYDROLOX_OF_RATIO)
_ISRU_PROPELLANTS          = ("hydrolox",)


_ISRU_CONSTS_KEY = "_isru_consts"


def _isru_propellant_consts(propellant: Row) -> Optional[Tuple[str, float]]:
    """`(feed material, kg of feed per kg of propellant)` for one propellant.

    None means this propellant can never be made from asteroid material at all,
    whatever the body is, a fact about the ROW, not about the target.

    v1.17.5.  This is the half of `isru_feed_kg_per_kg_propellant` that reads
    only the propellant, and it is the expensive half: on a full propellant
    table roughly four rows in five fall through to the legacy name test, which
    is a `str().strip().lower()` plus a substring scan, to conclude "no", and
    it concluded it once per (asteroid × propellant × Δv option) rather than
    once per run.  Measured at 48,600 of 62,018 calls taking that path on a
    150-row sample.

    Same route as `_prefilter_propellant_consts` and `_sizing_propellant_consts`:
    derived in `candidate_combos`, stashed on the row so it crosses the worker
    boundary, and re-derived on demand for a caller that hand-builds `combos`.
    """
    ratio    = propellant.get("isru_feed_kg_per_kg")
    material = propellant.get("isru_feed_material")

    if ratio is None or (isinstance(ratio, float) and pd.isna(ratio)):
        # Pre-v1.9.0 propellant row with no ISRU columns.  Fall back to the
        # hydrolox name test so an old catalog still behaves as it did.
        name = str(propellant.get("name", "")).strip().lower()
        if not any(tag in name for tag in _ISRU_PROPELLANTS):
            return None
        ratio, material = WATER_KG_PER_KG_HYDROLOX, "water"

    ratio = float(ratio)
    if ratio <= 0:
        return None
    if material not in ("regolith", "water"):
        return None
    return material, ratio


def isru_feed_kg_per_kg_propellant(
    asteroid_row: Row, propellant: Row, config: CalcConfig,
) -> Optional[float]:
    """kg of regolith to dig per kg of ISRU return propellant, or None.

    None means this mission cannot make its own propellant; either the
    propellant is not manufacturable from asteroid material, or this body has
    no water to make it from.  That is a per-(asteroid × propellant) fact, which
    is why it is answered here rather than by a config flag.

    v1.17.5 splits the per-propellant half into `_isru_propellant_consts`; what
    is left is the per-BODY half.  Same arithmetic, same order, same floats.
    """
    consts = propellant.get(_ISRU_CONSTS_KEY, _UNSET)
    if consts is _UNSET:
        # Absent means "not attached", which is NOT the same as "cannot make
        # propellant"; that is a legitimate None.  Hence the sentinel: reading
        # a plain None as an un-attached key would re-derive it on every call
        # for exactly the rows where the answer is no, i.e. most of them.
        consts = _isru_propellant_consts(propellant)
        propellant[_ISRU_CONSTS_KEY] = consts
    if consts is None:
        return None
    # v1.24.0: the WATER fraction, not all the ice; see _row_water_fraction.
    return _isru_feed_ratio(
        consts, None if consts[0] == "regolith"
        else _row_water_fraction(asteroid_row), config)


def _isru_feed_ratio(consts, ice_frac, config: CalcConfig) -> Optional[float]:
    """`isru_feed_kg_per_kg_propellant` once both halves are in hand (calc
    1.49.17): `_isru_propellant_consts`' pair and the body's water fraction,
    which a regolith row does not read."""
    material, ratio = consts
    if material == "regolith":
        # Reaction mass is the body itself; no volatiles needed and no
        # separation loss, because nothing is being separated.
        return ratio

    if ice_frac <= 0.0:
        return None

    recovery = max(1e-6, min(1.0, config.beneficiation_recovery))
    return ratio / (float(ice_frac) * recovery)


def mining_duration_yr(payload_kg: float, config: CalcConfig) -> float:
    """Time at the asteroid needed to extract `payload_kg` (years).

    v1.4.0.  Throughput scales with the rig mass actually delivered, so a
    bigger haul costs proportionally more mission-years, which then flows
    into ops cost and WACC compounding.  Floored by station_keeping_floor_yr
    (approach and proximity ops happen regardless).
    """
    rate_kg_per_day = (config.mining_hardware_kg
                       * config.mining_rate_kg_per_day_per_kg_rig)
    if rate_kg_per_day <= 0:
        return config.station_keeping_floor_yr
    dig_yr = float(payload_kg) / (rate_kg_per_day * 365.25)
    return max(config.station_keeping_floor_yr, dig_yr)


def max_payload_by_throughput_kg(config: CalcConfig) -> float:
    """Most material the rig can extract inside max_mining_duration_yr."""
    return (config.mining_hardware_kg
            * config.mining_rate_kg_per_day_per_kg_rig
            * 365.25
            * config.max_mining_duration_yr)


def asteroid_mission_duration_yr(
    dv_out_m_s: float,
    dv_ret_m_s: float,
    config: CalcConfig,
    mining_yr: Optional[float] = None,
) -> float:
    """Estimate full round-trip mission duration (years).

    Cruise legs are calibrated against Module 3's DELTA_V_REFERENCE durations:
        4,500 m/s outbound  →  1.0 yr  one-way
        6,500 m/s           →  1.5 yr
        8,500 m/s           →  2.0 yr
       10,500 m/s           →  3.5 yr
    Approximately linear at ~0.00023 yr per m/s.

    A SCENARIO PRIOR, not a trajectory: real transfers trade delta-v against
    time (NHATS, 2000 SG344: 3.549 km/s over 370 days, or 11.402 km/s over
    34), so no single line maps one to the other (General_Research rc-354).

    v1.4.0: the middle term is the actual mining duration rather than a flat
    0.5 yr, so returning more material genuinely costs more mission-years.
    Passing mining_yr=None restores the old fixed station-keeping term.
    Bounded below by 1.0 yr (a real mission can't be shorter).
    """
    outbound_yr = max(0.5, 0.000_23 * dv_out_m_s)
    return_yr   = max(0.5, 0.000_23 * dv_ret_m_s)
    stay_yr     = 0.5 if mining_yr is None else float(mining_yr)
    return max(1.0, outbound_yr + stay_yr + return_yr)


# ─────────────────────────────────────────────────────────────────────────────
# CANDIDATE PRE-FILTER  (v1.14.1)
# ─────────────────────────────────────────────────────────────────────────────
# The search was spending ~90% of itself proving missions infeasible, and paying
# the full ~20 us prologue of `_evaluate_combo_at_ratio`: eclipse geometry,
# synodic period, ISRU chemistry, tankage, electric-stage sizing, to reach a
# solver that then rejected the candidate on a dozen flops it could have done
# first.  This does those flops first.
#
# It is EXACT, and the reason is worth stating precisely, because a pruner that
# is merely usually right would be the worst thing that could be added to this
# module.  The sizing loop in `_evaluate_combo_at_ratio` enters its first
# iteration with:
#
#     hardware_kg      = config.mining_hardware_kg   (plant and EP stage are 0)
#     structure_frac   = config.return_structure_frac_of_payload  (no containment)
#     stay_est_yr      = station_keeping_floor_yr + window_wait_yr  (the minimum)
#
# and every subsequent pass can only ADD hardware and LENGTHEN the hold.  More
# hardware shrinks the launch bracket; a longer hold raises the boil-off factor,
# which raises R_ret, which shrinks it again.  So pass 1 is the most optimistic
# cascade the loop will ever evaluate, and `if not cascade["viable"]: return
# None` on pass 1 is a decision no later pass can overturn.
#
# Two further properties are what make it worth hoisting rather than merely
# reordering.  Pass 1 cannot see `power_mode`, because the plant it would size
# does not exist yet; and it cannot see the concentration ratio, because no feed
# has been dug yet.  So the identical refutation was being recomputed once per
# power source and once per point of the concentration sweep, up to eighteen
# times for one dead candidate.
#
# ⚠️  This function and `max_return_payload_kg` are two statements of the same
# algebra, which is exactly the duplication CLAUDE.md warns about ("two copies
# of this algebra drifting apart is how a mass ends up in one cascade and not
# the other").  They are kept adjacent for that reason, and the defence is
# `prune_infeasible_combos = False` plus a column-by-column diff, if the two
# ever disagree, the pruned build drops rows the unpruned one keeps and the
# diff says so immediately.  Change one, re-run that diff.
# Distinguishes "this derived value is not attached yet" from a derived value
# that is legitimately None.  `.get(key)` cannot tell those apart, and reading
# one as the other is how a cache silently stops caching.
_UNSET = object()

_PREFILTER_CONSTS_KEY = "_prefilter_consts"

# Cache-miss sentinel for the search's `_combo_close_terms` memo (v1.14.2).
# `None` is a legitimate CACHED value there; it means "no vehicle in the table
# could close this candidate", so a plain `.get(key)` returning None cannot
# distinguish a miss from a stored refusal, and would recompute every refusal on
# every vehicle, i.e. exactly the work the memo exists to remove.
_UNCACHED = object()

# ─────────────────────────────────────────────────────────────────────────────
# PER-ROW CONSTANTS FOR THE SIZING PATH  (v1.14.2)
# ─────────────────────────────────────────────────────────────────────────────
# The same finding as `_PREFILTER_CONSTS_KEY` one level further in: six
# quantities that `_evaluate_combo_at_ratio` derived on entry are functions of
# (propellant row × config) alone, and one is a function of the vehicle row
# alone.  They were re-parsed out of the row for every SURVIVING candidate: 
# 218,000 times per 150 beneficiated asteroids, and each parse goes through
# `pd.isna`, which is ~700 ns because it is a pandas dispatch on a Python
# scalar.  That alone was ~980,000 `pd.isna` calls per 150 rows.
#
# Attached to the row dict rather than memoised on `id()`, for the same reason
# the pre-filter constants are: the dict is what crosses the multiprocessing
# boundary, so a worker gets the derived values with the row instead of
# rebuilding them, and there is no identity to be recycled.
#
# `tank_frac` is deliberately derived HERE and read by both consumers.  It was
# computed twice from the same two columns, once in
# `_prefilter_propellant_consts`, once in `_evaluate_combo_at_ratio`, which is
# the drift hazard this file keeps naming.  One derivation now, two readers.
_SIZING_CONSTS_KEY  = "_sizing_consts"
_VEHICLE_CONSTS_KEY = "_vehicle_consts"


def _tank_frac_per_kg(propellant: Row) -> float:
    """Tank mass per kg of propellant, or 0.0 where the row cannot state one.

    The physical figure, whatever `model_tank_mass` says.  This goes on a row
    that can outlive a config, so each reader of the cached tuples applies the
    flag itself (v1.35.0).

    Module 3 quotes tankage per LITRE because that is what it scales with, a
    tank encloses volume, not mass, so this is the one place the two columns
    are divided.  A row predating Module 3 v1.9.0 has neither column and comes
    through as 0.0, which is exactly `model_tank_mass = False`.
    """
    tank_per_L = propellant.get("tank_kg_per_L")
    rho        = propellant.get("density_kg_per_L")
    if (tank_per_L is not None and rho is not None
            and not pd.isna(tank_per_L) and not pd.isna(rho)
            and float(rho) > 0):
        return max(0.0, float(tank_per_L) / float(rho))
    return 0.0


def _sizing_propellant_consts(
    propellant: Row,
    config:     CalcConfig,
) -> Tuple[float, Optional[float], Optional[float], float, float, float]:
    """(dv_penalty, thruster_eff, thruster_kg_per_n, tank_frac, isp, boiloff).

    `thruster_eff` and `thruster_kg_per_n` are None where the row does not state
    a usable figure, which is what makes the caller fall back to Module 3's
    shared constants exactly as it did before, the two-part test they replace
    ("not null AND in range") collapses to one identity check, and a
    pre-Module-3-v1.10.0 catalog still reproduces v1.11.0.
    """
    eff = propellant.get("thruster_efficiency")
    eff = (float(eff) if eff is not None and not pd.isna(eff) and float(eff) > 0
           else None)

    kgn = propellant.get("thruster_kg_per_n")
    kgn = (float(kgn) if kgn is not None and not pd.isna(kgn) and float(kgn) >= 0
           else None)

    return (
        float(propellant.get("dv_penalty_factor", 1.0) or 1.0),
        eff,
        kgn,
        _tank_frac_per_kg(propellant),
        float(propellant["isp_vac_s"]),
        float(propellant.get("boiloff_pct_per_day", 0.0) or 0.0),
    )


# The fairing volume assumed for a vehicle whose Module 3 row has none.
# ⚠️  NOT A RARE CASE SINCE spacecost v0.4.0: 37 of its 76 rows carry no
# `fairing_volume_m3`, among them SLS Block 1 and Proton-M, which win 332 and 6
# rows of a default cislunar sample.  Named here, rather than typed inline as
# it was, so the worked calculation can say which figure the model used
# instead of printing the blank cell it read.  The value is unchanged.
# spacecost v0.5.0 derives every volume from a cited drawing or leaves it blank
# with a reason: SLS Block 1 (216 m3) and Proton-M (91.1) stop taking this
# default, and 34 of 76 rows (17 of the 48 operational ones) still do, some of
# them rows that had carried an unsourced figure before.
# The 100 m3 itself is a SCENARIO fallback with no source or derivation, not
# a sourced usable envelope: a row that takes it has an unknown volume
# (GR rc-597).
DEFAULT_FAIRING_VOLUME_M3 = 100.0


def _vehicle_consts(vehicle: Row) -> Tuple[float, float, bool]:
    """`(usable fairing m³, LEO capacity kg, capacity is usable)` for one vehicle.

    v1.17.6 adds the second and third.  `float(vehicle.get("payload_leo_kg", 0)
    or 0)` was written out in THREE places: the search's combo loop, the
    pre-filter probe, and `_evaluate_combo_at_ratio`, and the first of those
    ran it once per (vehicle × propellant) for every asteroid in the catalog:
    142,800 derivations per 400 rows, of one number per vehicle, fixed for
    the whole run.  Same shape as the fairing volume beside it, and the same
    fix: derived once in `candidate_combos`, stashed on the row so it crosses
    the worker boundary.

    ⚠️  `math.isfinite(cap) and cap > 0` is folded in as the third field rather
    than left to each caller.  Two of the three tested it and one tested only
    `> 0`; both survive, because the two are the same test on a value that
    `float(... or 0)` has already made a real number, but stating it once is
    what stops them drifting apart.
    """
    fairing_m3 = vehicle.get("fairing_volume_m3")
    fairing = (float(fairing_m3)
               if fairing_m3 is not None and not pd.isna(fairing_m3)
               else DEFAULT_FAIRING_VOLUME_M3)
    leo_cap = float(vehicle.get("payload_leo_kg", 0) or 0)
    return fairing, leo_cap, (math.isfinite(leo_cap) and leo_cap > 0)


def _prefilter_propellant_consts(
    propellant: Row,
    config:     CalcConfig,
) -> Optional[Tuple[float, float, float, float]]:
    """(isp, dv_penalty, tank_frac, boiloff_pct) for one propellant, or None.

    These depend only on the propellant row and the config, so they are derived
    once per run in `candidate_combos` rather than per (asteroid × candidate).
    None means the row cannot fly at all, no usable Isp, which is the same
    thing `max_return_payload_kg` reports on `isp_s <= 0`.
    """
    try:
        isp = float(propellant["isp_vac_s"])
    except (KeyError, TypeError, ValueError):
        return None
    if not np.isfinite(isp) or isp <= 0:
        return None

    dv_penalty = float(propellant.get("dv_penalty_factor", 1.0) or 1.0)
    tank_frac  = _tank_frac_per_kg(propellant)

    boiloff_pct = float(propellant.get("boiloff_pct_per_day", 0.0) or 0.0)
    return isp, dv_penalty, tank_frac, boiloff_pct


def _combo_close_terms(
    consts:          Tuple[float, float, float, float],
    dv_out_m_s:      float,
    dv_ret_m_s:      float,
    tps_frac:        float,
    isru:            bool,
    window_wait_yr:  float,
    config:          CalcConfig,
) -> Optional[Tuple[bool, float, float, float]]:
    """The vehicle-independent half of the pre-filter, or None if nothing closes.

    v1.14.2.  The launch capacity enters this test in exactly one place, the
    final comparison, and it enters MONOTONICALLY: a bigger rocket can never
    turn a candidate that closes into one that does not.  Everything else is a
    function of (propellant × Δv × ISRU).

    That matters because the combo grid is vehicle-major, so the question was
    asked once per vehicle: one evaluation per vehicle per propellant row per
    asteroid, computing the same two exponentials, the same boil-off inflation
    and the same tankage closure, and differing only in the last line.

    ⚠️  This returns the COEFFICIENTS of that last line rather than the launch
    capacity it implies, and the difference is not stylistic.  `bracket > 0`
    rearranges algebraically to `leo > (hw + k·s·d0·R_ret)·k_out·R_out`, but not
    in floating point, the rearrangement re-associates the arithmetic and moves
    the boundary in the last bit, which for a candidate sitting on it changes
    whether the row survives the prune.  Keeping the same operations in the same
    order on the same values makes the hoist exactly transparent, and the
    per-vehicle remainder (one divide, two subtractions) is not what cost.

    `denom` is vehicle-independent too, so a candidate that fails it returns None
    here rather than being re-refuted per vehicle.
    """
    isp, dv_penalty, t, boiloff_pct = consts
    if not config.model_tank_mass:
        t = 0.0
    dv_out = dv_out_m_s * dv_penalty
    dv_ret = dv_ret_m_s * dv_penalty
    if not (math.isfinite(dv_out) and math.isfinite(dv_ret)):
        return None
    if dv_out < 0 or dv_ret < 0:
        return None

    ve = isp * G0_M_S2
    try:
        r_out = math.exp(dv_out / ve)
        r_ret = math.exp(dv_ret / ve)
    except OverflowError:
        return False        # Δv/Isp so extreme the mass ratio overflows

    # Boil-off, at the SHORTEST hold the loop can settle on.  The loop folds it
    # into an effective return Δv and then re-exponentiates; doing both here
    # would be a log/exp round trip to recover the number we already have, so
    # inflate R_ret directly; `r_ret_eff = 1 + (r_ret - 1) · factor` is the
    # substitution the loop makes.  ISRU is exempt: the propellant is made at
    # the asteroid on departure rather than held from launch.
    if config.model_propellant_boiloff and boiloff_pct > 0 and not isru:
        outbound_yr = max(0.5, 0.000_23 * dv_out)
        hold_yr     = outbound_yr + config.station_keeping_floor_yr + window_wait_yr
        r_ret = 1.0 + (r_ret - 1.0) * math.exp(
            boiloff_pct / 100.0 * hold_yr * 365.25)

    if not (math.isfinite(r_out) and math.isfinite(r_ret)):
        return None

    # Tankage closure; t·(R − 1) ≥ 1 means the tank outweighs the propellant's
    # own contribution.  Infeasible, not expensive.
    if t * (r_ret - 1.0) >= 1.0 or t * (r_out - 1.0) >= 1.0:
        return None
    k     = 1.0 / (1.0 - t * (r_ret - 1.0))
    k_out = 1.0 / (1.0 - t * (r_out - 1.0))

    s  = 1.0 + tps_frac
    f  = max(0.0, float(config.return_structure_frac_of_payload))
    d0 = float(config.return_vehicle_dry_kg)
    hw = float(config.mining_hardware_kg)          # the floor: no plant, no EP

    if isru:
        # Return propellant is made on site, but the heat shield, the
        # payload-scaling structure and the empty return tank still launch.
        # Test: base_launch <= leo_capacity_kg.
        return (True, (hw + k * s * d0) * k_out * r_out, 0.0, 0.0)

    denom = k * s * r_ret * (1.0 + f) - 1.0
    if denom <= 0:
        return None
    # Test: leo_capacity_kg / a - b - c > 0, written in exactly that order.
    return (False, k_out * r_out, hw, k * s * d0 * r_ret)


def _closes_with(
    leo_capacity_kg: float,
    terms:           Tuple[bool, float, float, float],
) -> bool:
    """Apply `_combo_close_terms`' coefficients to one vehicle's LEO capacity."""
    isru_form, a, b, c = terms
    if isru_form:
        return a <= leo_capacity_kg
    return leo_capacity_kg / a - b - c > 0


def _ep_device_consts(
    is_electric:           bool,
    thruster_eff_row:      Optional[float],
    thruster_kg_per_n_row: Optional[float],
    ep_eff:                float,
    ep_kg_per_kw:          float,
    ppu_only_kg_per_kw:    float,
) -> Tuple[float, float, float]:
    """`(efficiency, thruster kg/N, PPU kg/kW)` for one propellant's device.

    v1.17.4.  Split out of `_evaluate_combo_at_ratio` so the pre-filter's
    second stage sizes the electric stage off the SAME resolution rather than a
    second copy of it, the hazard this file names under `tank_frac`, which
    spent three releases derived in two places beneath a note claiming it was
    derived in one.

    Both Module 3 figures fall back to the older shared constants when the row
    states no usable value, so a pre-Module-3-v1.10.0 catalog reproduces
    v1.11.0.  `schema_check()` names them, because the fallback is silent and
    flattering.
    """
    eff_used          = ep_eff
    thruster_kg_per_n = 0.0
    ppu_kg_per_kw     = ep_kg_per_kw
    if is_electric:
        if thruster_eff_row is not None:
            eff_used = thruster_eff_row
        if thruster_kg_per_n_row is not None:
            thruster_kg_per_n = thruster_kg_per_n_row
            ppu_kg_per_kw     = ppu_only_kg_per_kw   # thruster counted separately
    return eff_used, thruster_kg_per_n, ppu_kg_per_kw


def _ep_stage_kg(
    cascade:           Dict[str, float],
    isp_s:             float,
    eff:               float,
    ep_w_per_kg:       float,
    ppu_kg_per_kw:     float,
    thruster_kg_per_n: float,
    config:            CalcConfig,
) -> Tuple[float, float, float, float]:
    """Mass of the electric stage that flies `cascade`'s propellant load.

    Returns `(ep_system_kg, ep_power_w, ep_thrust_n, ep_thrust_yr)`.

    Three masses on three different quantities, and keeping them apart is the
    whole point of v1.12.0:
        array      scales with POWER, and 1/r² with distance
        PPU        scales with POWER, flat with distance
        thruster   scales with THRUST; this is the device constraint, and it
                   is what a per-kW figure cannot express.

    v1.17.4 made this a function rather than a block inside the sizing loop,
    because the pre-filter's second stage needs the same number off the same
    pass-1 cascade.  Same operations in the same order on the same values, so
    the extraction is bit-identical rather than merely equal.
    """
    m_prop_total = (float(cascade.get("m_outbound_prop", 0.0))
                    + float(cascade.get("m_return_prop", 0.0)))
    ep_power_w = ep_power_required_w(
        m_prop_total, isp_s, config.ep_target_thrust_yr, eff,
    )
    ep_thrust_n = ep_thrust_required_n(
        m_prop_total, isp_s, config.ep_target_thrust_yr,
    )
    ep_thrust_yr = config.ep_target_thrust_yr if m_prop_total > 0 else 0.0
    array_kg    = ep_power_w / ep_w_per_kg if ep_w_per_kg > 0 else 0.0
    ppu_kg      = ep_power_w / 1000.0 * ppu_kg_per_kw
    thruster_kg = ep_thrust_n * thruster_kg_per_n
    return array_kg + ppu_kg + thruster_kg, ep_power_w, ep_thrust_n, ep_thrust_yr


# A mission settled over a ceiling is solved again this many times at the
# payload that meets it, and once more (`finish_settle_repairs`) at `_LAST_AIM`
# of that payload.  The overshoot does not shrink from one repair to the next.
_EXACT_REPAIRS = 3
_LAST_AIM = 0.99


def _exact(res: Dict[str, float]) -> bool:
    """Whether a candidate was priced without the last repair."""
    return res.get("settle_repairs", 0) <= _EXACT_REPAIRS


def _firm_key(res: Optional[Dict[str, float]], config: CalcConfig,
              repair_depth: int) -> Tuple:
    """`selection_key`, with an answer the last repair rescued behind the rest
    when the choice is made inside a repair.

    A repair the mission can do without takes no rescued answer, so one that
    won in there on its score would be thrown away by the frame above, and the
    ordinary answer it beat with it.  Outside every repair nothing is thrown
    away and the score alone decides.
    """
    return (repair_depth == 0 or (res is not None and _exact(res)),
            *selection_key(res, config))


def _max_settle_repairs(config: CalcConfig) -> int:
    """How many settle repairs a candidate is given before it is refused."""
    return _EXACT_REPAIRS + bool(config.finish_settle_repairs)


def _ep_units_kg(
    cascade:           Dict[str, float],
    isp_s:             float,
    eff:               float,
    ep_w_per_kg:       float,
    ppu_kg_per_kw:     float,
    thruster_kg_per_n: float,
    config:            CalcConfig,
    tps_frac:          float,
    tank_frac:         float,
    isru:              bool,
    layout:            Optional[str] = None,
) -> Tuple[float, float, float, float, float]:
    """Two electric units, one per leg, or one shared stage flown home,
    whichever costs less launch mass (`separate_ep_units`, rc-246).

    Returns `(ep_system_kg, ep_power_w, ep_thrust_n, ep_thrust_yr,
    return_share)`: the two units' summed mass, power and thrust, the thrust
    time they share, and the return unit's share of the mass.

    The OUTBOUND unit burns the outbound fuel and is left at the body with the
    rig; the RETURN unit burns the return fuel and flies home in the return
    mass.  Each is `_ep_stage_kg` on its own leg's fuel and its own share of
    `ep_target_thrust_yr`, so the mission's thrusting time is the shared
    stage's.  A unit's mass goes as fuel / time on every term (array and PPU on
    power, thruster on thrust, both fuel / time at one Isp), so the split
    that minimises the launch mass the two cost is t ∝ sqrt(w m): m the leg's
    fuel, and w the launch mass a kilogram costs per kilogram of one-way
    hardware.  One-way hardware has w = 1; a kilogram flown home is also
    shielded, pushed back through the return burn and tanked, so
        w_ret = 1 + tps + (tank + [no ISRU]) k_ret (1 + tps) (R_ret - 1),
    the derivative of `_flown_propellant_kg`'s outbound load with respect to
    the dry return mass.  The return leg therefore gets the longer burn and
    the smaller unit.

    Never lighter than the shared stage on the same loads: by Cauchy-Schwarz,
    m_o / t_o + m_r / t_r >= (m_o + m_r) / (t_o + t_r), on power and on thrust
    alike.  So the pre-filter's and the combo bound's shared-stage floor stays
    a floor under this architecture.

    `layout` holds the choice for a whole solve (`search_ep_layout`): "one" is
    the shared stage, "two" the two units, "free" (and None, a solve that does
    not search) whichever is lighter here.
    """
    m_out = float(cascade.get("m_outbound_prop", 0.0))
    m_ret = float(cascade.get("m_return_prop", 0.0))
    total_t = config.ep_target_thrust_yr
    if m_out <= 0.0 or m_ret <= 0.0 or total_t <= 0.0:
        kg, w, n, yr = _ep_stage_kg(cascade, isp_s, eff, ep_w_per_kg,
                                    ppu_kg_per_kw, thruster_kg_per_n, config)
        return kg, w, n, yr, (1.0 if m_out <= 0.0 < m_ret else 0.0)
    k_ret = float(cascade.get("k_ret", 1.0))
    r_ret = float(cascade.get("r_ret", 1.0))
    w_ret = 1.0 + tps_frac + ((tank_frac + (0.0 if isru else 1.0))
                              * k_ret * (1.0 + tps_frac) * (r_ret - 1.0))
    a_out = math.sqrt(m_out)
    a_ret = math.sqrt(w_ret * m_ret)
    t_out = total_t * a_out / (a_out + a_ret)
    t_ret = total_t - t_out
    units = []
    for m_leg, t_leg in ((m_out, t_out), (m_ret, t_ret)):
        p_w = ep_power_required_w(m_leg, isp_s, t_leg, eff)
        f_n = ep_thrust_required_n(m_leg, isp_s, t_leg)
        kg = ((p_w / ep_w_per_kg if ep_w_per_kg > 0 else 0.0)
              + p_w / 1000.0 * ppu_kg_per_kw + f_n * thruster_kg_per_n)
        units.append((kg, p_w, f_n))
    (out_kg, out_w, out_n), (ret_kg, ret_w, ret_n) = units
    total_kg = out_kg + ret_kg
    # The alternative a designer has: ONE stage, sized for both legs, flown
    # home.  It costs w_ret on all of its mass; the two units cost 1 on the
    # outbound one and w_ret on the return one.  With a high-Isp return, w_ret
    # is near 1 and a second set of arrays, PPU and thrusters outweighs what
    # leaving one behind saves (measured on 120 cislunar rows: two units cost a
    # median 2.3x the shared stage's $/kg where both close), so each pass flies
    # whichever costs less launch mass.  Both are physical: every unit is
    # counted on each leg it flies.
    shared_kg, shared_w, shared_n, shared_yr = _ep_stage_kg(
        cascade, isp_s, eff, ep_w_per_kg, ppu_kg_per_kw, thruster_kg_per_n,
        config)
    if (layout == "one" if layout in ("one", "two")
            else w_ret * shared_kg <= out_kg + w_ret * ret_kg):
        return shared_kg, shared_w, shared_n, shared_yr, 1.0
    share = ret_kg / total_kg if total_kg > 0.0 else 0.0
    return total_kg, out_w + ret_w, out_n + ret_n, total_t, share


def _flown_propellant_kg(
    payload_kg:     float,
    hardware_kg:    float,
    return_dry_kg:  float,
    structure_frac: float,
    tps_frac:       float,
    tank_frac:      float,
    cascade:        Dict[str, float],
    isru:           bool,
) -> Dict[str, float]:
    """The two legs' fuel at this payload, for `_ep_stage_kg`.

    The sums the settled book does, at a payload the cascade did not solve for.
    Hardware that flies out and back belongs in `return_dry_kg` alone.
    """
    k_ret  = float(cascade.get("k_ret", 1.0))
    k_out  = float(cascade.get("k_out", 1.0))
    after  = k_ret * (1.0 + tps_frac) * (payload_kg * (1.0 + structure_frac)
                                         + return_dry_kg)
    return_prop = after * (cascade["r_ret"] - 1.0)
    dry    = return_dry_kg + structure_frac * payload_kg
    out_load = (hardware_kg + dry + tps_frac * (payload_kg + dry)
                + tank_frac * return_prop + (0.0 if isru else return_prop))
    return {"m_outbound_prop": out_load * k_out * (cascade["r_out"] - 1.0),
            "m_return_prop":   return_prop}


def _pass1_cascade(
    leo_capacity_kg: float,
    sizing_consts:   Tuple[float, Optional[float], Optional[float],
                           float, float, float],
    structure_frac:  float,
    window_wait_yr:  float,
    dv_out_m_s:      float,
    dv_ret_m_s:      float,
    tps_frac:        float,
    isru:            bool,
    config:          CalcConfig,
) -> Optional[Tuple[Dict[str, float], float]]:
    """`(cascade, dv_ret_eff)` of the sizing loop's first pass, or None.

    v1.41.0.  Moved out of `_closes_carrying_its_own_stage` unchanged, because
    the combo bound needs the same cascade and a third copy of this preamble is
    the hazard this file names under `tank_frac`.  Same operations on the same
    values, so the pre-filter's floats do not move.

    Pass 1 flies the rig and nothing else, the empty return vehicle, pass 1's
    `structure_frac` and the shortest hold, so it is the most optimistic pass
    the loop takes.  Its boil-off leaves out `model_return_coast_boiloff`,
    which only raises the return Δv, so it is still a pass no later one beats.
    None when the boil-off arithmetic overflows: no conclusion, not a refusal.
    """
    (dv_penalty, _thruster_eff_row, _thruster_kg_per_n_row,
     tank_frac, isp_s_val, boiloff_pct) = sizing_consts
    if not config.model_tank_mass:
        tank_frac = 0.0

    # The same two lines the sizing function runs before its loop, on the same
    # values, so the solver below sees the identical floats.
    dv_out = dv_out_m_s * dv_penalty
    dv_ret = dv_ret_m_s * dv_penalty

    # And the same boil-off substitution pass 1 makes, at the same shortest
    # hold.  Written in Δv space rather than `_combo_close_terms`' R space
    # because the value has to reach `max_return_payload_kg` bit-for-bit as the
    # loop would have handed it over.
    dv_ret_eff = dv_ret
    if config.model_propellant_boiloff and boiloff_pct > 0 and not isru:
        outbound_yr = max(0.5, 0.000_23 * dv_out)
        stay_est_yr = config.station_keeping_floor_yr + window_wait_yr
        try:
            boiloff_factor = math.exp(
                boiloff_pct / 100.0 * (outbound_yr + stay_est_yr) * 365.25)
            r_ret_raw = math.exp(dv_ret / (isp_s_val * G0_M_S2))
        except OverflowError:
            return None
        r_ret_eff = 1.0 + (r_ret_raw - 1.0) * boiloff_factor
        if not (math.isfinite(r_ret_eff) and r_ret_eff > 0.0):
            return None
        dv_ret_eff = isp_s_val * G0_M_S2 * math.log(r_ret_eff)

    # ⚠️  v1.17.6: written out rather than built as a dict and splatted; `**`
    # on a 9-key dict measured 558 ns a call against 146 ns for the keywords.
    pass1 = max_return_payload_kg(
        leo_capacity_kg = leo_capacity_kg,
        isp_s           = isp_s_val,
        dv_out_m_s      = dv_out,
        dv_ret_m_s      = dv_ret_eff,
        hardware_kg     = config.mining_hardware_kg,
        dry_return_kg   = config.return_vehicle_dry_kg,
        tps_frac        = tps_frac,
        isru_return     = isru,
        structure_frac  = structure_frac,
        tank_frac       = tank_frac,
    )
    return pass1, dv_ret_eff


def _ep_stage_floor(
    pass1:          Dict[str, float],
    sizing_consts:  Tuple[float, Optional[float], Optional[float],
                          float, float, float],
    ops:            Tuple[float, ...],
    solar_w_per_kg: float,
    tps_frac:       float,
    config:         CalcConfig,
    floor_basis:    bool,
) -> Tuple[float, float]:
    """`(ep_kg, ep_power_w)` of the electric stage sized off pass 1.

    v1.41.0.  Moved out of `_closes_carrying_its_own_stage` unchanged; the
    combo bound reads the same stage.  With `floor_basis` the stage flies
    pass 1's full-vehicle OUTBOUND load and the EMPTY vehicle's return load:
    the loop sizes its stage off its own max-payload cascade, whose outbound
    load is the same at every hardware mass and whose return load is at least
    the empty vehicle's, so every stage it can converge on is at least this.
    Without it, the stage is pass 1's own.  No 1% slack here; each caller
    applies the one its argument needs.
    """
    (_dv_penalty, thruster_eff_row, thruster_kg_per_n_row,
     _tank_frac, isp_s_val, _boiloff_pct) = sizing_consts
    (_dig_wh, _benef_wh, _base_w, ep_eff, ep_kg_per_kw,
     _rtg_w, ppu_only_kg_per_kw,
     _df, _swh, _seta, _bdh, _containment) = ops

    eff_used, thruster_kg_per_n, ppu_kg_per_kw = _ep_device_consts(
        True, thruster_eff_row, thruster_kg_per_n_row,
        ep_eff, ep_kg_per_kw, ppu_only_kg_per_kw,
    )
    stage_basis = pass1
    if floor_basis:
        k_ret = float(pass1.get("k_ret", 1.0))
        stage_basis = {
            "m_outbound_prop": float(pass1.get("m_outbound_prop", 0.0)),
            "m_return_prop":   (k_ret * (1.0 + tps_frac)
                                * config.return_vehicle_dry_kg
                                * (float(pass1["r_ret"]) - 1.0)),
        }
    ep_kg, ep_w, _tn, _ty = _ep_stage_kg(
        stage_basis, isp_s_val, eff_used, solar_w_per_kg,
        ppu_kg_per_kw, thruster_kg_per_n, config,
    )
    return ep_kg, ep_w


def _closes_carrying_its_own_stage(
    leo_capacity_kg: float,
    sizing_consts:   Tuple[float, Optional[float], Optional[float],
                           float, float, float],
    ops:             Tuple[float, ...],
    solar_w_per_kg:  float,
    structure_frac:  float,
    window_wait_yr:  float,
    dv_out_m_s:      float,
    dv_ret_m_s:      float,
    tps_frac:        float,
    isru:            bool,
    config:          CalcConfig,
) -> bool:
    """Pre-filter, second stage: can it still close once it carries its THRUSTER?

    ── What this is for ────────────────────────────────────────────────────

    v1.14.1's pre-filter refutes a candidate at PASS 1 of the sizing loop, 
    zero plant, zero electric stage, shortest hold, and its whole argument is
    that pass 1 is the most optimistic pass, so failing it is a decision no
    later pass can overturn.  That is true, and it leaves the obvious next
    question unasked.  Measured at cislunar, beneficiated, programme search on:

        219,054 calls to `_evaluate_combo_at_ratio`
        162,816 of them (74.3%) return None on `if not cascade["viable"]`
                after exactly TWO cascade solves, that is, on PASS 2

    Pass 2 is the first pass that flies the electric stage pass 1 has just
    sized, and on an electric mission that stage is tonnes.  So three quarters
    of the surviving search was paying a ~20 µs prologue and two closed-form
    solves, once per concentration ratio, and again per power source, to
    re-derive one refutation that depends on neither.

    ── Why refusing here is sound, and not a heuristic ─────────────────────

    Viability in `max_return_payload_kg` is `bracket > 0` (no-ISRU) or
    `base_launch <= leo` (ISRU), and BOTH are monotone decreasing in the two
    quantities that grow between pass 1 and pass 2:

      • `hardware_kg`.  Pass 2 flies `rig + plant + ep`, and the plant is >= 0
        by construction, so `rig + ep` is a lower bound on it, and the ep term
        is the SAME at every concentration ratio and every power source,
        because it is sized off pass 1's cascade, which is itself ratio- and
        power-blind.  (The plant is not; that is exactly why it is dropped.)

      • `r_ret`, through boil-off.  Pass 2 holds for `trial_dur + wait`, and
        `trial_dur` is `max(mining_duration_yr(...), station_keeping_floor_yr)`,
        so the hold cannot fall below the floor pass 1 used.  A longer hold
        inflates `r_ret`, which shrinks `bracket`.

    `structure_frac` grows too (containment), and it appears in `denom`, not in
    `bracket`, where a LARGER value can only help viability.  So this test
    runs at pass 1's `structure_frac`; pass 1 was viable, so its `denom` is
    already positive and is identical here, and the only way this returns False
    is the monotone condition.  False therefore means pass 2 is infeasible for
    every ratio and every power source; precisely what the code it replaces
    would have concluded, one solve at a time.

    ⚠️  One-sided, exactly like the first stage.  True still promises nothing:
    the throughput cap, the duration limit, the volume cap and the post-settle
    launch recheck all apply downstream.

    ⚠️  Non-electric candidates return True without touching the solver.  With
    no electric stage `ep` is 0, so this test IS the first stage, which the
    caller has already applied.

    🚨  v1.28.0: WITH `damp_sizing_loop` ON, PASS 2 IS NO LONGER THE TEST.
    The argument above is sound against the loop's own iteration, and that
    is all it ever was: pass 1's stage is sized for the payload a stack with
    NO stage aboard could carry, so a stack that does not close carrying it
    can still close with a smaller payload and a smaller stage, and the
    damped loop finds that mission.  So without ISRU the test here uses the
    smallest stage any converged state can fly: the outbound load of a
    full-vehicle cascade (the same at every hardware mass, because the
    payload fills the vehicle) plus the return load of the EMPTY vehicle,
    less the loop's 1% tolerance.  Every converged state's stage is at least
    that, so refusing on it is still a decision rather than a guess.  Under
    ISRU the outbound load grows with the hardware, so pass 1's stage is
    already the floor and the test is unchanged.
    """
    (dv_penalty, _thruster_eff_row, _thruster_kg_per_n_row,
     tank_frac, isp_s_val, _boiloff_pct) = sizing_consts
    if not config.model_tank_mass:
        tank_frac = 0.0

    if not (config.model_low_thrust_time and dv_penalty > 1.0):
        return True                    # no stage to carry; stage 1 said it all
    # This test's stage is the smallest the cascade can size, and one sized on
    # a capped mission's own fuel can be smaller than that.
    if config.size_ep_on_flown_load:
        return True

    # v1.41.0: pass 1 and its stage come from the two helpers the combo bound
    # reads too, moved out of here unchanged.
    first = _pass1_cascade(leo_capacity_kg, sizing_consts, structure_frac,
                           window_wait_yr, dv_out_m_s, dv_ret_m_s, tps_frac,
                           isru, config)
    if first is None:
        return True                    # let the solver make its own refusal
    pass1, dv_ret_eff = first
    if not pass1["viable"]:
        return False                   # stage 1 already knew this; agree with it

    # v1.28.0.  With the loop damped, pass 2 is no longer the test: a
    # candidate whose pass-2 stack overshoots backs off to a smaller payload
    # and a smaller stage.  What every closing state still flies is a stage
    # sized off a full-vehicle cascade carrying at least the EMPTY return
    # vehicle home (see `_ep_stage_floor`).  The loop converges to 1%, hence
    # the slack below.  Under ISRU the outbound load grows with the hardware,
    # so pass 1's stage is already the floor and the test is unchanged.
    floor_basis = bool(getattr(config, "damp_sizing_loop", False) and not isru)
    ep_kg, _pw = _ep_stage_floor(pass1, sizing_consts, ops, solar_w_per_kg,
                                 tps_frac, config, floor_basis)
    if floor_basis:
        ep_kg = max(0.0, ep_kg - 0.01 * max(ep_kg, 1.0))
    if ep_kg <= 0.0:
        return True

    return bool(max_return_payload_kg(
        leo_capacity_kg = leo_capacity_kg,
        isp_s           = isp_s_val,
        dv_out_m_s      = dv_out_m_s * dv_penalty,
        dv_ret_m_s      = dv_ret_eff,
        hardware_kg     = config.mining_hardware_kg + ep_kg,
        dry_return_kg   = config.return_vehicle_dry_kg,
        tps_frac        = tps_frac,
        isru_return     = isru,
        structure_frac  = structure_frac,
        tank_frac       = tank_frac,
    )["viable"])


# calc 1.49.6: `_closes_carrying_its_own_stage` in Rust (`es_core.Prefilter`,
# `src/prefilter.rs`), with `_pass1_cascade` and `_ep_stage_floor` under it;
# a call Rust cannot answer exactly (an inexact input, the solver's own
# fallback, a division Python raises on) is answered by the Python.  A
# measurement switch, read per body, never a fallback.
_NATIVE_PREFILTER = True
# [answered in Rust, by Python], this process
_PREFILTER_COUNTS = [0, 0]


def _prefilter2_cfg(config: CalcConfig) -> Dict[str, Any]:
    """The config reads `es_core.Prefilter` takes, as the Python reads them."""
    return dict(
        g0=G0_M_S2,
        model_tank_mass=bool(config.model_tank_mass),
        model_low_thrust_time=bool(config.model_low_thrust_time),
        size_ep_on_flown_load=bool(config.size_ep_on_flown_load),
        model_propellant_boiloff=bool(config.model_propellant_boiloff),
        damp_sizing_loop=bool(getattr(config, "damp_sizing_loop", False)),
        station_keeping_floor_yr=config.station_keeping_floor_yr,
        mining_hardware_kg=config.mining_hardware_kg,
        return_vehicle_dry_kg=config.return_vehicle_dry_kg,
        ep_target_thrust_yr=config.ep_target_thrust_yr)


def _closes_stage2(pf, leo_capacity_kg, sizing_consts, ops, solar_w_per_kg,
                   structure_frac, window_wait_yr, dv_out_m_s, dv_ret_m_s,
                   tps_frac, isru, config) -> bool:
    """`_closes_carrying_its_own_stage`, from Rust where it answers."""
    if pf is not None:
        r = pf.closes(leo_capacity_kg, sizing_consts, ops, solar_w_per_kg,
                      structure_frac, window_wait_yr, dv_out_m_s, dv_ret_m_s,
                      tps_frac, isru)
        if r is not None:
            _PREFILTER_COUNTS[0] += 1
            return r
        _PREFILTER_COUNTS[1] += 1
    return _closes_carrying_its_own_stage(
        leo_capacity_kg, sizing_consts, ops, solar_w_per_kg, structure_frac,
        window_wait_yr, dv_out_m_s, dv_ret_m_s, tps_frac, isru, config)


def _combo_can_close(
    leo_capacity_kg: float,
    consts:          Tuple[float, float, float, float],
    dv_out_m_s:      float,
    dv_ret_m_s:      float,
    tps_frac:        float,
    isru:            bool,
    window_wait_yr:  float,
    config:          CalcConfig,
) -> bool:
    """Could this candidate close its mass budget under ANY downstream choice?

    True means "solve it properly"; False means no power source and no
    concentration ratio can rescue it, because the cascade is already infeasible
    at zero plant mass and the shortest hold.  False is therefore a decision,
    not a guess; see the section header above for why pass 1 dominates.

    Deliberately one-sided.  True does not promise a viable mission: the
    throughput cap, the duration limit, the volume cap and the post-settle
    launch recheck all still apply downstream, and about a quarter of the
    survivors die on one of them.

    ⚠️  v1.17.4: that list named the wrong losses.  All four fire, but 74.3% of
    what survived this test died on the PASS-2 cascade, which is not among
    them; see `_closes_carrying_its_own_stage`, which is now the second stage
    and catches exactly that.  Cheap and sound beats tight and clever here.

    v1.14.2 split the work in two, `_combo_close_terms` for the part that does
    not depend on the vehicle, `_closes_with` for the part that does, because
    the search asks this once per vehicle over a vehicle-major grid.  This
    remains the whole test in one call, for callers outside that loop and as the
    single readable statement of what the pre-filter is.
    """
    if not (math.isfinite(leo_capacity_kg) and leo_capacity_kg > 0):
        return False
    terms = _combo_close_terms(
        consts, dv_out_m_s, dv_ret_m_s, tps_frac, isru, window_wait_yr, config)
    return terms is not None and _closes_with(leo_capacity_kg, terms)


# ─────────────────────────────────────────────────────────────────────────────
# ROCKET-EQUATION RETURN-MISSION SOLVER
# ─────────────────────────────────────────────────────────────────────────────
def _infeasible(r_out: float = 0.0, r_ret: float = 0.0) -> Dict[str, float]:
    """The refusal cascade `max_return_payload_kg` returns on every dead end.

    ⚠️  v1.17.6: module level, not a nested def.  It was defined on every call
    of the solver, 500,860 of them on a 150-row beneficiated+searched sample, 
    at ~99 ns a def, which is ~5% of a 2.1 us function that is the single
    hottest thing in the mass cascade.  A fresh dict per call, exactly as
    before; only the function object stops being rebuilt.
    """
    return {"max_payload_kg": 0.0, "viable": False,
            "r_out": r_out, "r_ret": r_ret,
            "m_launch": 0, "m_outbound_prop": 0, "m_return_prop": 0,
            "m_at_asteroid": 0, "m_tps": 0, "m_dry_return": 0,
            "m_tank_return": 0, "m_tank_outbound": 0}


def max_return_payload_kg(
    leo_capacity_kg: float,
    isp_s:           float,
    dv_out_m_s:      float,
    dv_ret_m_s:      float,
    hardware_kg:     float,
    dry_return_kg:   float,
    tps_frac:        float = 0.0,
    isru_return:     bool  = False,
    structure_frac:  float = 0.0,
    tank_frac:       float = 0.0,
) -> Dict[str, float]:
    """Closed-form max returned-payload solver for a return-sample mission.

    Three masses scale with something the solver is trying to find, and all
    three are fully accounted for:

      • HEAT SHIELD, tps_frac × (m_payload + m_dry_return), hauled outbound
        from Earth AND pushed back through the return burn, even though it
        ablates on entry.  Let s = 1 + tps_frac.
      • RETURN-VEHICLE STRUCTURE, structure_frac × m_payload (v1.10.0), the
        primary structure and cargo restraint that a bigger haul needs.
        Let f = structure_frac, so the dry vehicle is d0 + f·m_payload.
      • PROPELLANT TANKAGE, tank_frac × m_propellant (v1.11.0), and this one
        is circular in a way the other two are not, because the tank is sized
        by the propellant and is itself mass the propellant has to push.
        Let t = tank_frac.

    On tankage.  Module 3 derives t per propellant from storage class and
    density (tank_kg_per_L / density_kg_per_L), and it is not a rounding term:
    2.5% for kerolox, 9.7% for hydrolox, 46% for cold gas, 53% for the bare
    hydrogen a nuclear-thermal stage burns.  Leaving it out was a straight
    subsidy to whichever propellant had the lowest density, which is the same
    propellant that has the highest Isp, so the error compounded rather than
    cancelling.

    The two tanks are treated differently, because they are used differently:
      • the RETURN tank flies home with the cargo, so it is dry mass at arrival
        and rides inside m_after_return;
      • the OUTBOUND tank is staged at the asteroid, so it is pushed through
        the outbound burn and then dropped.

    Working backward from arrival:
        m_dry           = d0 + f · m_payload
        m_tps           = tps_frac · (m_payload + m_dry)
        m_tank_ret      = t · m_return_prop
        m_after_return  = s · (m_payload + m_dry) + m_tank_ret
        m_return_prop   = (R_ret − 1) × m_after_return     (zero if ISRU on)

    Substituting m_tank_ret and solving the loop gives a single scalar:

        m_after_return = k · s · (m_payload·(1+f) + d0),
            where k = 1 / (1 − t·(R_ret − 1))

    and k > 1 is precisely the cost of carrying your own tank home.  k → ∞ as
    t·(R_ret − 1) → 1: the tank cannot close, no payload makes it, and the
    combination is infeasible rather than merely expensive.  The same algebra
    on the outbound leg gives k_out = 1/(1 − t·(R_out − 1)).

    So the NO-ISRU closed form generalises to

        m_payload_max =
            (M_LEO/(k_out·R_out) − m_hardware − k·s·d0·R_ret)
            / (k·s·R_ret·(1 + f) − 1)

    and the ISRU form (return propellant made on site, but its TANK still
    launched from Earth) to

        m_payload_max =
            (M_LEO/(k_out·R_out) − m_hardware − k·s·d0) / (k·s·(1 + f) − 1)

    Both reduce to the v1.10.0 expressions exactly at t = 0, where k = k_out =
    1 and k·s·(1+f) − 1 is g.  Side effect worth knowing: with t > 0 the ISRU
    denominator is positive even when g would be zero, which closes the last
    route to an unbounded reported payload.

    Returns a dict with the full mass cascade.  All masses in kg.
    """
    # ── Scalar arithmetic uses `math`, not numpy (v1.14.2) ───────────────────
    # Every argument here is a Python float, and numpy's ufunc dispatch costs
    # ~700 ns on a scalar against ~30-50 ns for the `math` equivalent.  This
    # function is called ~2.2 times per surviving candidate: 387,000 times per
    # 150 beneficiated asteroids, so seven ufunc dispatches were about half its
    # runtime and roughly a quarter of the whole search.
    #
    # `math.exp` and `np.exp` were checked bitwise over 400,000 samples across
    # the (Δv, Isp) range this model spans: zero mismatches.  They differ only
    # in how they OVERFLOW, numpy returns inf and warns, `math` raises, which
    # is why the guard below becomes a try/except rather than an isfinite test.
    # That is the form `_combo_can_close` has always used, so the two statements
    # of this algebra now also agree on their error handling.
    if not math.isfinite(isp_s) or isp_s <= 0:
        return _infeasible()
    if not (math.isfinite(dv_out_m_s) and math.isfinite(dv_ret_m_s)):
        return _infeasible()
    if dv_out_m_s < 0 or dv_ret_m_s < 0:
        return _infeasible()
    if not math.isfinite(leo_capacity_kg) or leo_capacity_kg <= 0:
        return _infeasible()

    try:
        r_out = math.exp(dv_out_m_s / (isp_s * G0_M_S2))
        r_ret = math.exp(dv_ret_m_s / (isp_s * G0_M_S2))
    except OverflowError:
        return _infeasible()      # Δv/Isp so extreme the mass ratio overflows
    s     = 1.0 + tps_frac
    f     = max(0.0, float(structure_frac))
    t     = max(0.0, float(tank_frac))
    # Combined payload-proportional overhead: heat shield plus the structure
    # that scales with the haul.  g = tps_frac exactly when f = 0.
    g     = s * (1.0 + f) - 1.0

    # Tankage closure.  t·(R − 1) ≥ 1 means the tank needed to hold the
    # propellant for this burn outweighs the propellant's own contribution; 
    # the same "the tank cannot close" condition Module 2 hits on δ·R ≥ 1.
    # Infeasible, not expensive.
    if t * (r_ret - 1.0) >= 1.0 or t * (r_out - 1.0) >= 1.0:
        return _infeasible(r_out, r_ret)
    k     = 1.0 / (1.0 - t * (r_ret - 1.0))
    k_out = 1.0 / (1.0 - t * (r_out - 1.0))
    # Launch capacity available to everything except the outbound tank and the
    # outbound propellant.
    launch_budget = leo_capacity_kg / (k_out * r_out)

    if isru_return:
        # ISRU mode: return propellant is manufactured ON the asteroid from
        # mined volatiles, NOT carried up from Earth.  The heat shield, the
        # payload-scaling structure AND the empty return TANK are still
        # launched from Earth; you can make propellant out there, not a
        # pressure vessel, so the launch constraint becomes:
        #
        #   M_LEO ≥ (m_hardware + k·s·(m_payload·(1+f) + d0) − m_payload)
        #           × k_out × R_out
        #
        # ⇒ m_payload_max = (M_LEO/(k_out·R_out) − m_hardware − k·s·d0)
        #                   / (k·s·(1 + f) − 1)
        #
        # v1.10.0 closed the unbounded-payload hole by making g > 0 whenever
        # there is a heat shield or structure scaling; v1.11.0's tank term
        # closes it for good, since k·s·(1+f) − 1 > 0 for any t > 0 even with
        # both of those set to zero.
        denom_isru  = k * s * (1.0 + f) - 1.0
        base_launch = (hardware_kg + k * s * dry_return_kg) * k_out * r_out
        if base_launch > leo_capacity_kg:
            return _infeasible(r_out, r_ret)
        if denom_isru > 0:
            m_payload_launch_max = (
                launch_budget - hardware_kg - k * s * dry_return_kg
            ) / denom_isru
            m_payload_max = max(0.0, m_payload_launch_max)
        else:
            m_payload_max = np.inf   # mining cap binds downstream

        return {
            "max_payload_kg":  m_payload_max,
            "viable":          True,
            "r_out":           r_out,
            "r_ret":           r_ret,
            # Placeholder cascade; evaluate_combo will recompute once the
            # actual capped payload is known (TPS / return-prop / outbound-prop
            # all depend on the final m_payload).
            "m_launch":        base_launch,
            "m_outbound_prop": base_launch - (hardware_kg + k * s * dry_return_kg),
            "m_return_prop":   0.0,
            "m_at_asteroid":   hardware_kg + k * s * dry_return_kg,
            "m_tps":           tps_frac * dry_return_kg,  # baseline TPS for empty payload
            "m_tank_return":   0.0,   # recomputed downstream with the real payload
            "m_tank_outbound": 0.0,
            "k_ret":           k,
            "k_out":           k_out,
        }

    # ── NO-ISRU: return prop is hauled outbound as dead mass ─────────────────
    # m_dry           = d0 + f · m_payload
    # m_after_return  = s · (m_payload + m_dry) = m_payload·(1 + g) + s·d0
    # m_return_prop   = (R_ret − 1) · m_after_return
    # m_at_asteroid   = m_hardware + s·d0·R_ret + m_payload · ((1 + g)·R_ret − 1)
    # M_LEO = m_at_asteroid × R_out
    # ⇒ m_payload_max = (M_LEO/R_out − m_hardware − s·d0·R_ret) / ((1 + g)·R_ret − 1)
    #
    # With f = 0 this is g = tps_frac and (1 + g) = s, i.e. the pre-v1.10.0
    # expression exactly.
    denom   = k * s * r_ret * (1.0 + f) - 1.0
    bracket = launch_budget - hardware_kg - k * s * dry_return_kg * r_ret
    if bracket <= 0 or denom <= 0:
        return _infeasible(r_out, r_ret)

    m_payload_max = bracket / denom
    if m_payload_max <= 0:
        return _infeasible(r_out, r_ret)

    m_dry_return   = dry_return_kg + f * m_payload_max
    m_tps          = tps_frac * (m_payload_max + m_dry_return)
    # m_after_return carries the return tank as well as the cargo, so it is
    # the k-inflated form rather than the bare sum.  Written out from the
    # closed-form solution rather than re-derived, so the two cannot drift.
    m_after_return = k * s * (m_payload_max * (1.0 + f) + dry_return_kg)
    m_return_prop  = m_after_return * (r_ret - 1.0)
    m_tank_return  = t * m_return_prop
    # Everything launched from Earth that reaches the asteroid: hardware, the
    # dry return vehicle, its heat shield, its tank, and the return propellant.
    # (The mined payload is loaded there, so it is not in this sum.)
    m_at_asteroid  = (hardware_kg + m_dry_return + m_tps
                      + m_tank_return + m_return_prop)
    # The outbound tank is staged at the asteroid: pushed through the outbound
    # burn, then dropped.  It scales with the outbound propellant, which scales
    # with it, hence k_out.
    m_outbound_prop = m_at_asteroid * k_out * (r_out - 1.0)
    m_tank_outbound = t * m_outbound_prop
    m_launch       = m_at_asteroid + m_tank_outbound + m_outbound_prop

    return {
        "max_payload_kg":  m_payload_max,
        "viable":          True,
        "r_out":           r_out,
        "r_ret":           r_ret,
        "m_launch":        m_launch,
        "m_outbound_prop": m_outbound_prop,
        "m_return_prop":   m_return_prop,
        "m_at_asteroid":   m_at_asteroid,
        "m_tps":           m_tps,
        "m_dry_return":    m_dry_return,
        "m_tank_return":   m_tank_return,
        "m_tank_outbound": m_tank_outbound,
        # Exported so the caller's recomputation at the CAPPED payload uses the
        # same two scalars rather than re-deriving them.  Two copies of this
        # algebra drifting apart is precisely how a mass ends up in the rocket
        # equation without a matching entry in the ledger.
        "k_ret":           k,
        "k_out":           k_out,
    }


# ── Rust for Stage 4: the default wherever it is installed ──────────────────
# `es_core` (rust/es_core) answers the payload solver, the sizing loop and the
# programme ladder, and spacevalue's `spacevalue_cargo_rs` the knapsack, each
# bit-identically to the Python here, which stays the fallback for any call
# they cannot reproduce exactly (rust/es_core/README.md).
#     ECONOMICSPACE_RUST unset or "auto"   Rust when both extensions are
#                                          installed and built for this
#                                          calc.py, otherwise Python
#     ECONOMICSPACE_RUST=1                 Rust, or refuse to start
#     ECONOMICSPACE_RUST=0                 Python
# A planted build (the gate's deliberate defects) is refused in every mode but
# 0: it is installed only by mistake.  The resolved mode is written back to the
# variable, so spawned workers inherit the decision instead of redoing it, and
# a pool run is all-Rust or all-Python, never mixed.  Stage 4 prints which.
# What `es_core.SizingLoop.run` hands back, in order; a build whose tuple
# differs was built from another calc.py and is not used.
_ES_STATE_NAMES = (
    "power_system_kg", "ep_system_kg", "refinery_kg", "isru_feed_kg",
    "isru_prop_kg", "stay_est_yr", "containment_frac", "structure_frac_eff",
    "ep_power_watts", "ep_thrust_n", "ep_thrust_yr", "processing_power_watts",
    "boiloff_factor", "dv_ret_eff", "converged", "damped_here",
    "carried_ep_kg", "return_dry_kg", "hardware_est_kg", "cascade",
    "trial_payload", "r_ret", "hold_water", "ep_ret_share",
)
# calc 1.49.2: what `es_core.ProgrammeLadder.run` hands back on DONE, in
# order.  calc 1.49.1 and 1.49.2 each lengthened it (the winner's total and
# gross; its native sale) without touching the loop's state, so the loop's
# names alone would pass a build that answers the old tuple.
_ES_LADDER_ANSWER = ("best_n", "best_f", "best_w", "priced_count",
                     "total_cost", "g", "native_sale")
# Every keyword `es_core.ProgrammeLadder.run` accepts, in its slot order: the
# required, then the optional (calc 1.49.3 added `fleet_ladder`).  An es_core
# whose `INPUT_NAMES` differ was built from another calc.py and is not used.
_ES_LADDER_INPUTS = (
    "prologue", "programmes", "gross_base", "rung_gross_ub", "max_n",
    "mission_duration_yr", "cadence_yr", "p_launch", "p_cruise", "p_first",
    "model_reliability", "model_reliability_growth", "saturation_applies",
    "capacity_applies", "model_market_wave_clock", "rung_bound", "on_profit",
    "n_floor", "market_pool", "calendar", "learning", "mining_rel", "price",
    "refine", "rel_alpha", "p_mature", "rung_hook", "sale_terms",
    "surplus_frac", "engineered", "sale_hook", "fleet_ladder",
)


# Smaller loads a body too small for its programme ladder is tried at; see
# `model_body_resource_budget`.  The ladder is geometric, so a few span it.
# The native candidate repeats it (`es_core.LOAD_RESIZE_TRIES`, checked at
# import below).
_LOAD_RESIZE_TRIES = 4

# calc 1.49.4: what `es_core.m3f_key` reports to verify.py check 8 (its
# `trace` events); a build without them predates the native candidate.
_ES_FRAME_EVENTS = ("solve", "ladder")


def _load_rust():
    """`(es_core, spacevalue_cargo_rs, status)` for this process, or
    `(None, None, status)` to run the Python; see the block above."""
    raw = os.environ.get("ECONOMICSPACE_RUST", "")
    mode = raw.strip().lower() or "auto"
    if mode not in ("auto", "1", "0"):
        raise RuntimeError(
            "ECONOMICSPACE_RUST=%r: set it to 1, 0 or auto, or leave it unset"
            % raw)
    if mode == "0":
        return None, None, "off (ECONOMICSPACE_RUST=0)"
    install = "pip install -r requirements-rust.txt; see rust/es_core/README.md"

    def unavailable(why):
        """Python for this process, or with `=1` a refusal to start."""
        if mode == "1":
            raise RuntimeError("ECONOMICSPACE_RUST=1 but %s (%s)" % (why, install))
        return None, None, "off: %s (%s)" % (why, install)
    try:
        import es_core  # noqa: PLC0415
    except ImportError:
        return unavailable("the es_core extension is not installed")
    if es_core.planted_defect():
        raise RuntimeError(
            "es_core was built with a planted_* feature (a deliberate defect "
            "for the gate); rebuild it without any planted_* feature")
    try:
        import spacevalue_cargo_rs  # noqa: PLC0415
    except ImportError:
        return unavailable("spacevalue_cargo_rs is not installed")
    if spacevalue_cargo_rs.planted_defect():
        raise RuntimeError(
            "spacevalue_cargo_rs was built with planted_knapsack_defect; "
            "rebuild it without the feature")
    if (tuple(getattr(es_core.SizingLoop, "STATE_NAMES", ())) != _ES_STATE_NAMES
            or tuple(getattr(es_core.ProgrammeLadder, "ANSWER_NAMES", ()))
            != _ES_LADDER_ANSWER
            or tuple(getattr(es_core.ProgrammeLadder, "INPUT_NAMES", ()))
            != _ES_LADDER_INPUTS
            or tuple(getattr(es_core, "M3F_EVENTS", ())) != _ES_FRAME_EVENTS
            or not hasattr(es_core, "M3fHandle")
            or not hasattr(es_core.M3fHandle, "with_combo")
            or getattr(es_core, "LOAD_RESIZE_TRIES", None) != _LOAD_RESIZE_TRIES
            or not hasattr(es_core, "Prefilter")
            or not getattr(getattr(es_core, "LoopGrid", None),
                           "TAKES_STATICS", False)
            or not getattr(es_core.LoopGrid, "SEARCHES_LAYOUT", False)
            or not getattr(es_core.LoopGrid, "LINKS_WINNER", False)
            or not getattr(es_core.LoopGrid, "TAKES_BODY", False)
            or not hasattr(es_core, "DvOptions")):
        return unavailable(
            "the installed es_core was built from an older calc.py; rebuild "
            "it with --force-reinstall")
    return es_core, spacevalue_cargo_rs, (
        "on (ECONOMICSPACE_RUST=1)" if mode == "1"
        else "on (auto: es_core and spacevalue_cargo_rs installed)")


_ES_CORE, _sv_cargo_rs, _RUST_STATUS = _load_rust()
os.environ["ECONOMICSPACE_RUST"] = "1" if _ES_CORE is not None else "0"
if _ES_CORE is not None:
    max_return_payload_kg = _ES_CORE.Solver(max_return_payload_kg, G0_M_S2)
    # Held apart from the name above, which harnesses rebind, so Stage 4's
    # fallback report reads the solver this module installed.
    _ES_SOLVER = max_return_payload_kg


def _rust_cargo(rs, py_hold):
    """(`_capped_sale_value`, `_hold_refining`) answered by spacevalue's Rust
    cargo crate (`spacevalue_cargo_rs`, bit-identical, falling back to
    spacevalue's Python on any input it cannot reproduce exactly).  Only a
    knapsack hold goes to Rust: every other `_hold_refining` call is one
    multiply in Python, cheaper than the crossing (measured per call)."""
    rs_hold = rs._hold_refining

    def hold_refining(refinery, phases, payload_kg, feed_kg, beneficiate,
                      recovery):
        """`_hold_refining`, in Rust for a knapsack hold only."""
        fn = (rs_hold if refinery is not None and beneficiate and phases
              else py_hold)
        return fn(refinery, phases, payload_kg, feed_kg, beneficiate, recovery)
    return rs._capped_sale_value, hold_refining


if _ES_CORE is not None:
    _capped_sale_value, _hold_refining = _rust_cargo(_sv_cargo_rs, _hold_refining)


# ─────────────────────────────────────────────────────────────────────────────
# OPERATIONAL-COSTS LOOKUP HELPER
# ─────────────────────────────────────────────────────────────────────────────
# Single-slot memo for the ops table.  mission_cost_usd pulls 9 line items per
# (vehicle × propellant) combo, so a 5,000-asteroid run at 11 vehicles × 7
# propellants issued ~2.5M full-DataFrame boolean scans of a 17-row table: 
# 89% of Module 4's total runtime.  The table is loaded once per run and never
# mutated, so one dict build serves every lookup.
#
# Keyed by object identity, and the frame itself is held in the slot so its id
# can't be recycled onto a different object.  Single-slot (not a growing dict)
# so a long-lived session swapping ops tables can't leak.  A caller that
# mutates ops_df IN PLACE rather than rebinding would read a stale cache, 
# rebuild by passing a fresh frame, which load_all_catalogs already does.
_OPS_CACHE: Tuple[Optional[pd.DataFrame], Dict[str, Optional[float]]] = (None, {})


def mining_success_probability(
    n_missions: int,
    p_first:    float,
    alpha:      float,
    p_mature:   float,
    fleet_ships: int = 1,
) -> float:
    """Fleet-average probability the mining chain works, over `n_missions`.

    Reliability grows with flight heritage: failure modes get found and
    designed out.  The Duane / AMSAA model has failure probability fall as a
    power law in cumulative production,

        q(n) = q_first · n^(−α),    p(n) = 1 − q(n)

    capped at `p_mature`, because growth is asymptotic; no amount of heritage
    makes a machine that grinds rock in vacuum certain to work.

    Returns the MEAN over missions 1..N, not the terminal value.  That is the
    figure the rest of the cost model needs: NRE and the rig are amortised
    across the whole programme, so the per-mission expected revenue has to be
    the programme average.  Quoting the last mission's reliability would
    credit every mission with heritage that only the last one has.

    v1.35.0: heritage is what has FLOWN, not what has been ordered.  `fleet_ships`
    fly together, so every ship in a wave sees the same earlier flights: wave w
    has `w x F` of them and all F ships read `q(w x F + 1)`.  Twenty-five ships
    launched at once are twenty-five first-of-kinds, not missions 1..25.  A
    wave is taken to see the results of the wave before it, one cadence earlier;
    no separate correction delay is modelled.  At F = 1 this is the serial sum
    k = 1..N, term for term.

    Exactly `p_first` at N = 1, so a single-mission run is unaffected.
    """
    n = max(1, int(n_missions))
    f = max(1, int(fleet_ships))
    q_first = max(0.0, 1.0 - p_first)
    q_floor = max(0.0, 1.0 - p_mature)
    total = 0.0
    for i in range(n):
        k = i // f * f + 1
        q = q_first * (k ** -alpha) if alpha > 0 else q_first
        total += 1.0 - max(q, q_floor)
    return total / n


def learning_curve_factor(n_units: int, rate: float) -> float:
    """Cumulative-mean cost multiplier for building `n_units` on a Crawford curve.

    The nth unit costs T1·n^b with b = log₂(rate); an 85% curve means each
    doubling of cumulative production cuts the nth unit's cost to 85%.  That is
    the ratio of unit costs, not of cumulative averages: Wright's model reads
    the rate on the average, which at 0.85 gives 0.34 at N = 100 where this
    gives 0.44.  Standard for aerospace serial production and the reason nobody
    prices the hundredth article at the first article's cost.

    Summed exactly rather than integrated; the integral approximation is
    wrong by 30% at N = 1, which is precisely the case that has to come out
    at exactly 1.0 so a single-mission run is unaffected.
    """
    n = max(1, int(n_units))
    if n == 1 or rate >= 1.0 or rate <= 0.0:
        return 1.0
    b = math.log(rate) / math.log(2.0)
    return sum(k ** b for k in range(1, n + 1)) / n


# ─────────────────────────────────────────────────────────────────────────────
# PROGRAMME SCALE AND FLEET SIZE  (v1.15.0)
# ─────────────────────────────────────────────────────────────────────────────
# Both functions above are O(N) sums, and until v1.15.0 that cost nothing
# because N was a config field read a handful of times per run.  It is now a
# searched axis, so they are called once per (candidate × programme), and at
# the top of the ladder N runs into the hundreds, which would put a
# several-hundred-iteration Python loop inside the innermost loop of the search.
#
# Memoised by VALUE, not by identity, because that is what the arguments are:
# `p_first`, `alpha`, `p_mature` and `rate` are constants for a whole run, so
# these caches hold at most one entry per rung of the ladder.  Nothing about the
# arithmetic changes, same function, same arguments, same result, which is the
# only kind of speed-up this module accepts on a release that also moves numbers.
# v1.17.5: memoised with `functools.lru_cache` rather than a hand-rolled dict.
# The hand-rolled version built its key in Python -- `(int(n), float(rate))` is
# two conversions and a tuple allocation before the lookup even starts -- and at
# 455,094 calls apiece that key construction WAS the cost, not the miss.
# `lru_cache` hashes the argument tuple in C: measured on this machine at
# 159 ns -> 92 ns for the two-argument case and 249 ns -> 131 ns for the
# four-argument one.
#
# ⚠️  Value-identical, not merely equivalent, and the `int()` / `float()` calls
# were not doing anything the cache does not.  Python hashes 1, 1.0 and True to
# the same slot and compares them equal, so a caller passing 1.0 where another
# passed 1 hits the SAME entry either way -- which is exactly what the explicit
# normalisation achieved.  Both callers pass an already-normalised int anyway
# (`_mission_cost_tail` builds `n_missions` as `max(1, int(...))`), so the
# conversions were defensive no-ops on every call this module actually makes.
#
# Unbounded, as the dicts were: the key space is one entry per rung of the
# ladder, and `maxsize=None` is also the fastest lru_cache path -- it skips the
# eviction bookkeeping entirely.
#
# ⚠️  v1.17.7: that argument is correct HERE and does not generalise, so read it
# as a claim about these two key spaces rather than as a house style.  Measured
# after an 800-row default cell, both hold **69 entries** against 2.4 M hits --
# `n_missions` is a rung of the ladder and the rates are config constants, so
# the ceiling has a name.  `_calendar_multipliers_cached` reasoned the same way,
# carried `cadence_yr` in its key, and grew to 36,071 entries on the same cell
# (~70 M and 11-18 GB projected on a full catalog) before being bounded.
#
# The rule the pair of them implies: **`maxsize=None` is safe exactly when you
# can NAME the ceiling.  If you cannot, set one.**  A memo whose hit rate is
# local and whose key space is not is a leak wearing an optimisation's clothes.
@functools.lru_cache(maxsize=None)
def _learning_curve_cached(n_units: int, rate: float) -> float:
    """`learning_curve_factor`, memoised on (units, rate).

    Unbounded because the key space is nameable: `n_units` is a rung of the
    programme ladder and `rate` is a config constant. See the block above.
    """
    return learning_curve_factor(n_units, rate)


@functools.lru_cache(maxsize=None)
def _mining_reliability_cached(
    n_missions: int, p_first: float, alpha: float, p_mature: float,
    fleet_ships: int = 1,
) -> float:
    """`mining_success_probability`, memoised on (missions, fleet and constants).

    Unbounded on the same argument as `_learning_curve_cached`: the middle three
    arguments are config constants and (N, F) is a programme, so the ceiling is
    `max_fleet_ships` x `max_trips`.  Only read with `model_reliability` on.
    """
    return mining_success_probability(n_missions, p_first, alpha, p_mature,
                                      fleet_ships)


def rig_trips_per_ship(
    ops_df: pd.DataFrame, config: CalcConfig, stay_yr: float,
    cadence_yr: Optional[float] = None,
) -> Optional[Tuple[int, int, Optional[int]]]:
    """How many consecutive campaigns one rig is good for, at this stay length.

    Returns `(trips, calendar_cap, trip_cap)`, or None when rig service life is
    not modelled at all, in which case one rig serves the entire programme,
    which is what this module did before v1.8.0.

    v1.15.0 adds the second of the two bounds, and the reason it is second
    rather than a refinement of the first is worth stating plainly:

      • `Mining rig service life` is **15 YEARS**.  It is a calendar figure and
        its own Module 3 notes describe a calendar mechanism: corrosion,
        thermal cycling, radiation dose.  Dividing it by the stay produced a
        mission count, and that count was treated as the rig's whole life.
      • Nothing bounded DUTY CYCLES.  At the ~1.25 yr stay the winning cislunar
        mission actually flies, the calendar bound made one rig good for 12
        consecutive mining campaigns, twelve full digs out of a number that
        only ever promised the machine would not have rusted meanwhile.

    A rig parked between campaigns ages slowly.  One cutting rock does not.  So
    the two bounds are independent and the binding one is the MIN: a long-stay
    mission is still calendar-limited, a short-stay one is now cycle-limited,
    which is the correct way round and was the whole gap.

    A missing Module 3 row reverts to calendar-only, silently, exactly as every
    other `_ops_value` default does, which is why the row is named in
    `_MODULE3_REQUIRED_OPS` with the consequence spelled out.

    With `model_rig_calendar_cadence` on and a cadence given, the calendar bound
    is elapsed time from the first start, stay + (W - 1) x cadence <= life, so W
    campaigns that wait on windows do not outlive the rig.  The duty-cycle bound
    is untouched.
    """
    if not config.model_rig_service_life or stay_yr <= 0:
        return None
    # v1.17.1: both rows come off the memoised cost tuple rather than two
    # `_ops_value` calls apiece.  This runs once per programme option, so with
    # `optimise_programme_scale` on it is ~40x per candidate mission.
    ops_cost     = _ops_cost_constants(ops_df)
    life_yr      = ops_cost[1]
    calendar_cap = max(1, int(life_yr // stay_yr))
    if (config.model_rig_calendar_cadence and cadence_yr
            and stay_yr <= life_yr):
        calendar_cap = 1 + int((life_yr - stay_yr) // cadence_yr)
    trip_cap: Optional[int] = None
    if config.model_rig_trip_limit:
        raw = ops_cost[3]
        if raw > 0:
            trip_cap = max(1, int(raw))
    trips = calendar_cap if trip_cap is None else min(calendar_cap, trip_cap)
    return trips, calendar_cap, trip_cap


def _rig_age_yr(
    campaigns: int, stay_yr: float, cadence: float, ages_waiting: bool,
) -> float:
    """Calendar years of rig life `campaigns` use up, see `rig_trips_per_ship`."""
    if ages_waiting:
        return stay_yr + (campaigns - 1) * cadence
    return campaigns * stay_yr


def campaign_cadence_yr(
    stay_yr: float, synodic_yr: float, config: CalcConfig,
) -> float:
    """How often one rig can start another campaign.

    A rig stays at the asteroid and successive campaigns run back to back, so
    the cadence is the DIG, not the whole mission: campaign w+1 begins as soon
    as campaign w's feed is out of the ground, while campaign w's capsule is
    still flying home.  That is `stay_yr`.

    But you can only dispatch the next capsule when a window opens, and this
    module already knows how rarely that is.  If the rig can dig faster than
    Earth and the target line up, the rig idles and the SYNODIC PERIOD is what
    sets the cadence, so the bound is the max of the two, not the stay.

    ⚠️  That lands hardest on exactly the bodies this model likes.  A synodic
    period goes to infinity as a → 1 AU, so a NEA at 1.05 AU can only be
    revisited every ~14 years however fast its rig works, while a main-belt
    body at 3 AU comes round every ~1.6.  Δv accessibility and CADENCE are
    anticorrelated for the same reason Δv accessibility and trip time already
    are, see `synodic_period_yr`, and a programme is where that finally
    costs something, because a single mission pays the wait once and a
    programme of W campaigns pays it W − 1 more times.

    Follows `model_launch_windows`: with windows off the synodic term is not
    merely zeroed here, it is not consulted, exactly as `window_wait_yr` is.
    """
    stay = max(0.0, float(stay_yr))
    if not config.model_launch_windows:
        return stay
    return max(stay, max(0.0, float(synodic_yr)))


def programme_calendar_multipliers(
    missions_per_ship: int, cadence_yr: float, wacc: float,
) -> Tuple[float, float]:
    """Time-value multipliers for the programme-level up-front lines.

    Returns `(cost_multiplier, credit_multiplier)`, both exactly 1.0 at
    W = 1, which is every single-mission figure this project has ever
    published.

    ── What is actually wrong without this ─────────────────────────────────

    This module compounds costs FORWARD to the point of sale and compares them
    against undiscounted revenue; that is the convention `mission_cost_usd`
    already implements with `(1 + W)^T` on the up-front bucket.  Applied to one
    mission it is right.  Applied to a programme it quietly assumes every
    mission in the programme happens at once.

    It does not.  F ships fly W campaigns each, and the campaigns on one ship
    are strictly sequential: one rig, one hole, one dig at a time.  So the
    programme spans `T + (W − 1) × cadence` of calendar, and the articles that
    are bought ONCE at the start and amortised across all of it, the bus NRE,
    the autonomy NRE, and the rig itself, are being carried for far longer
    than one mission duration before the missions they paid for sell anything.

    Note which lines this is and is not.  A per-mission article (the launch,
    the capsule, the propellant, the plant, the electric stage) is bought for
    its own campaign, and that campaign's costs AND its revenue both sit at the
    same point in the programme, shift a whole cash flow and its cost/revenue
    ratio does not move.  Only the amortised lines are stretched, because only
    they are paid at t = 0 for a mission that sells at t = w × cadence.

    ── The arithmetic ──────────────────────────────────────────────────────

    Campaign w (w = 0 … W−1) sells at `T + w × cadence`, so its share of an
    article bought at t = 0 compounds by `(1+W)^(T + w·cadence)`.  Factor out
    the `(1+W)^T` the caller already applies and average over the programme:

        cost   = mean of y^w  for w = 0 … W−1        y = (1 + wacc)^cadence
               = (y^W − 1) / ((y − 1) · W)

    Terminal value runs the other way and must not be given the same factor.
    The rig's salvage credit is received once, at the END of the programme, so
    relative to a campaign that sold at `T + w·cadence` it arrives LATE and is
    worth less, not more:

        credit = mean of y^(w − (W−1))              = (1 − y^-W) / ((1 − 1/y) · W)

    which is ≤ 1 and falls with W.  Compounding a credit forward alongside the
    cost it is netted against would inflate a refund for taking longer to
    collect it, the exact shape of subsidy this module keeps finding, arriving
    this time through a term added to remove one.  v1.35.0: and it is not given
    the caller's `(1+W)^T` either: a receipt on the day of the last sale is worth
    its face value there, so the credit is applied as of the sale, not of t = 0.
    """
    w = max(1, int(missions_per_ship))
    if w == 1 or wacc <= 0.0 or cadence_yr <= 0.0:
        return 1.0, 1.0
    y = (1.0 + wacc) ** cadence_yr
    if y <= 1.0:
        return 1.0, 1.0
    cost   = (y ** w - 1.0) / ((y - 1.0) * w)
    credit = (1.0 - y ** -w) / ((1.0 - 1.0 / y) * w)
    return cost, credit


# v1.17.7: BOUNDED, and it is the only cache in this module that has to be.
#
# Every other memo here keys on something with a small, fixed range: a frame's
# identity, a config value, a fleet size, a rung of the ladder, so it reaches a
# ceiling and sits there: `_learning_curve_cached` and `_mining_reliability_cached`
# hold 69 entries apiece after 2.4 M hits, and `_COMPOSITION_CACHE` holds ~25.
# This one keys on `cadence_yr`, which is `max(stay, synodic)` and therefore a
# fresh float per candidate mission, so it grew LINEARLY with the catalog:
#
#     cap  100 rows ->   3,983 entries       cap 800 rows -> 36,071 entries
#     cap  400 rows ->  17,729 entries       ~45 entries per catalog row
#
# which projects to ~70 M entries and 11-18 GB on a full-catalog default cell,
# against a documented run peak of ~6 GB.  Nothing had caught it because the
# cache landed in v1.17.4 and no full-catalog run has been made since v1.16.0.
#
# The retention was buying nothing.  Replaying the real 223,538-call sequence
# through bounded LRUs, all reuse is local to one candidate mission, v1.17.5's
# per-candidate `rig_cache` already absorbs the cross-option traffic one level
# up, and what reaches here is one ask per distinct (W, cadence) within a
# candidate:
#
#     unbounded     hit rate 83.9%     retained 36,071 entries
#     maxsize 1024  hit rate 83.9%     retained  1,024 entries
#     maxsize   64  hit rate 83.8%     retained     64 entries
#
# 36,071 entries buy 0.1 pp over 64.  1024 is headroom, not a measured need.
#
# ⚠️  This cannot change a single output value, and that is worth stating
# because almost nothing else in this file is safe to say: it is a memo of a
# deterministic pure function, so evicting an entry only forces recomputation
# of the identical float.  Bit-identity holds by CONSTRUCTION rather than by
# rounding, unlike the arithmetic reorderings this project keeps declining.
#
# `functools.lru_cache` also happens to be faster than the hand-rolled dict it
# replaces, because it hashes the argument tuple in C instead of building a key
# tuple in Python first; the same finding v1.17.5 made for the two memos
# above.  Measured on this machine, per hit:
#
#     hand-rolled dict  180.1 ns      lru_cache(1024)   91.0 ns
#     lru_cache(None)    93.4 ns      lru_cache(256)    94.0 ns
#
# so bounding it is not a trade against speed.  Note this retires the "unbounded,
# as the dicts were" reasoning above for THIS function only: that argument rests
# on the key space being small, and here it is not.
@functools.lru_cache(maxsize=1024)
def _calendar_multipliers_cached(
    missions_per_ship: int, cadence_yr: float, wacc: float,
) -> Tuple[float, float]:
    """`programme_calendar_multipliers`, memoised by value.

    v1.17.4, and the same argument as `_learning_curve_cached` and
    `_mining_reliability_cached` directly above, except that this one is not
    an O(N) sum, so it was easy to miss.  It is two `**` calls, which are the
    slowest float operations in the tail.

    The ladder is the F ladder CROSSED WITH W, and this function reads W and
    nothing else the ladder varies: `cadence` and `wacc` are fixed for the
    whole candidate.  So ~40 programme options ask it for at most `trips`
    distinct answers, and `trips` is `min(life / stay, max_trips)` with
    `max_trips` = 5.  Measured at 369,166 calls for 10,741 candidates: about
    eight askings per answer.

    Keyed globally rather than per candidate because the arguments ARE the
    inputs; the same (W, cadence, wacc) is the same pair of multipliers for
    any body, and `w == 1` returns before the cache is touched, so the
    single-mission path is untouched.  Bounded because `cadence_yr` is not:
    see the note above.
    """
    return programme_calendar_multipliers(missions_per_ship, cadence_yr, wacc)


def fleet_search_ladder(f_min: int, f_max: int, steps: int) -> List[int]:
    """Coarse geometric sweep over fleet size.  Endpoints always included.

    Same idiom, and the same argument, as the concentration sweep in
    `evaluate_combo`: geometric rather than linear so the cheap end is sampled
    as finely as the expensive end, because going from one ship to two is a
    doubling of concurrent output and going from 63 to 64 is not.
    """
    f_min = max(1, int(f_min))
    f_max = max(f_min, int(f_max))
    steps = max(2, int(steps))
    if f_max - f_min + 1 <= steps:
        return list(range(f_min, f_max + 1))
    span = f_max / f_min
    out  = {f_min, f_max}
    for i in range(steps):
        out.add(max(f_min, min(f_max, int(round(f_min * span ** (i / (steps - 1)))))))
    return sorted(out)


def fleet_refinement(
    f_best: int, ladder: List[int], f_min: int, f_max: int,
) -> List[int]:
    """The one refinement pass around the coarse winner.

    Two geometric midpoints; the interval between the bracketing rungs is
    exactly what the coarse sweep left unexamined, plus both immediate integer
    neighbours.  The neighbours are not decoration: the answer is a COUNT OF
    SHIPS, and reporting a fleet of 23 when the optimum is 22 is reporting an
    artefact of the ladder's spacing as if it were a result.
    """
    seen = set(ladder)
    out  = {f_best - 1, f_best + 1}
    prev = max((f for f in ladder if f < f_best), default=None)
    nxt  = min((f for f in ladder if f > f_best), default=None)
    if prev is not None:
        out.add(int(round(math.sqrt(prev * f_best))))
    if nxt is not None:
        out.add(int(round(math.sqrt(f_best * nxt))))
    return sorted(f for f in out if f_min <= f <= f_max and f not in seen)


def programme_options(
    rig_trips: Optional[Tuple[int, int, Optional[int]]], config: CalcConfig,
    market_mode: Optional[str] = None,
) -> List[Tuple[int, int, int]]:
    """The `(n_missions, fleet_ships, missions_per_ship)` programmes to price.

    ⚠️  **v1.16.0 RETIRES THE BAND ARGUMENT BELOW, and it is worth reading what
    it said before reading what replaced it.** The argument was sound on the
    model it was written for: within a fleet band every lever improved with N
    and none pushed back, so the best N in a band was its top, N = F × trips,
    and the search could be one-dimensional over F.

    Charging programme calendar time adds the lever that pushes back.  A
    programme of W campaigns per ship carries its NRE and its rig across
    `(W − 1) × cadence` of extra calendar (see
    `programme_calendar_multipliers`), and that cost grows like `y^W` while
    NRE/N falls like 1/N.  An exponential against a hyperbola has an interior
    optimum, so **W is now a genuine decision and the top of the band is
    usually not it.**

    So the search is two-dimensional, over (F, W), with N = F × W:

      • **F is a ladder**: geometric, refined, capped by `max_fleet_ships`,
        exactly as v1.15.0 built it.  It runs to 64 and cannot be enumerated.
      • **W is ENUMERATED EXHAUSTIVELY**, 1 … trips.  No ladder, no refinement
        pass, no unimodality assumption, because `trips` is
        `min(life / stay, max_trips)` and `max_trips` is 5; the whole
        dimension is at most a dozen integers and typically five.  A dimension
        small enough to enumerate should be enumerated rather than argued
        about; v1.15.0's own verification found its one real miss in exactly
        the gap a heuristic leaves.

    Two things this buys beyond correctness:

      • **N = 1 is now literally in the search set** (F = 1, W = 1), rather
        than being dominated by N = trips through the band argument.  The
        never-worse invariant against every committed figure therefore holds
        by inspection instead of by proof.
      • **Non-rectangular programmes stop being mis-booked.**
        `missions_sharing_rig` was `min(N, trips)`, which for N = 7 over 2
        ships claims 5 campaigns on a rig that only ever flies 4.  It is now
        `min(trips, ceil(N / F))`, derived from the fleet like everything else.

    With `model_programme_calendar` off, both of those revert and this function
    returns the v1.15.0 ladder exactly, N = F × trips and all.

    ── Why v1.15.0 searched FLEET SIZE, and N followed (superseded) ─────────

    N, `nre_amortization_missions`, is the programme size, and it enters this
    model in exactly six places: the NRE division, the autonomy-NRE division,
    the rig amortisation, the learning curve, reliability growth, and (since
    v1.14.0) the concurrent output that market saturation prices against.  Group
    them by how they behave and the search collapses:

      • ONE RIG SERVES `trips` MISSIONS BACK TO BACK, so a programme of N needs
        `ceil(N / trips)` rigs and that many missions are in flight at once.
        The saturation multiplier is a function of that COUNT and of nothing
        else about N.
      • WITHIN ONE FLEET BAND, every N with the same `ceil(N / trips)`, the
        multiplier is therefore constant, while NRE/N falls, autonomy NRE/N
        falls, the learning curve falls, the rig's per-mission share falls (or
        holds), and p_mining rises.  Every single lever improves and none
        pushes back.

    So the best N in a band is always the TOP of the band, N = F × trips, and no
    other N can ever be optimal.  The search is over F, exactly `max_fleet_ships`
    integers of which only ~12 are ever evaluated, rather than over N, which
    would be `max_fleet_ships × trips` of them, and which is what "just run it at
    1, 10 and 100" was sampling blindly.

    That is not an approximation and it is not a heuristic.  It is also the
    answer to the question the user asked in the first place: the number of ships
    is the decision variable, and programme size is its consequence.

    Two further consequences worth keeping:

      • N = 1 IS NEVER SKIPPED IN EFFECT.  It sits in band 1, whose top is
        N = trips, and by the argument above N = trips dominates it.  So a
        searched run can never report a worse objective than the N = 1 run every
        committed figure in this project was measured at, which is the
        never-worse invariant this module requires of any new axis, and here it
        holds by construction rather than by measurement.
      • N = F × trips IS ALSO THE ONLY N THE COST MODEL IS EXACTLY RIGHT AT.
        `mining_rig_cost` charges every mission the same share of a fully-used
        rig, so a programme of 13 with trips = 12 books its second rig; used
        once, as though it were worn out.  At a whole multiple there is no
        part-worn rig to mis-book.

    ⚠️  THE BAND ARGUMENT IS PER CANDIDATE, AND `trips` IS NOT A PROPERTY OF THE
    BODY.  It is `min(life / stay, max_trips)`, and the stay depends on how hard
    that candidate concentrates, so two concentration ratios on the same rock
    are two different mission profiles with two different trip lives and two
    different ladders.  That is handled correctly, because this function is
    called per candidate with that candidate's own stay.

    What it exposes is a pre-existing heuristic one level up.  `evaluate_combo`
    sweeps the concentration ratio coarsely and then refines around the WINNER,
    and the winner now depends on N, so a ratio that would have won at some
    other programme size can fall outside the refined region and never be
    priced.  Measured on 2014 JT2 beneficiated: brute-forcing every N from 1 to
    40 finds N = 4 at 30.2597x on a ratio of 3.216 (stay 1.74 yr, trips 4),
    while the ladder reports N = 3 at 30.5535x on a ratio of 5.518 (trips 3): 
    0.97% worse, because 3.216 was never on the grid it searched.  Raising
    `concentration_search_steps` from 7 to 25 makes the ladder return 30.2597x
    on ratio 3.216 exactly, which is what identifies the grid rather than this
    argument as the cause.

    It is documented rather than patched.  Refining around the best two ratios
    would be a heuristic stacked on a heuristic, for a sub-1% effect that the
    existing dial already closes, and `concentration_search_steps` is the dial
    this project already points at for exactly this trade.  It bites only where
    beneficiation is on AND the optimum stay sits near a `life / stay` step.

    With `optimise_programme_scale` off this returns the single configured
    programme, which is the pre-v1.15.0 behaviour exactly.
    """
    # v1.21.0.  `single_mission` is the explicit "one mission, no programme"
    # setting: prices constant, no ceiling, N pinned at 1 whatever
    # `nre_amortization_missions` and `optimise_programme_scale` say.  It is
    # the question almost every figure measured before calc v1.17.0 was
    # answering, and it is on the market-model selector rather than left to a
    # reader to reconstruct from two other flags.
    if (market_mode or _market_mode(config)) == "single_mission":
        return [(1, 1, 1)]

    n_cfg = max(1, int(config.nre_amortization_missions))
    trips = rig_trips[0] if rig_trips is not None else None
    calendar = config.model_programme_calendar

    if trips is None:
        # No service-life cap at all: one rig serves the whole programme, so
        # `concurrent_missions` is 1 for every N and saturation never pushes
        # back.  The objective is then monotone improving in N without bound; 
        # "fly more missions" is free money again, which is precisely the
        # failure v1.14.0 closed.  Searching an unbounded monotone axis reports
        # the ladder's top rung as a result, so it is refused rather than run.
        # `build_profitability_catalog` says so out loud at startup.
        #
        # ⚠️  The calendar charge does NOT rescue this.  With one rig serving
        # everything, W = N and the charge grows without bound too, but so
        # does the amortisation it is charged against, and neither is bounded
        # by anything physical, so the optimum would be an artefact of whichever
        # diverges faster.  Still refused.  (W = N here is not read anyway:
        # `mission_cost_usd` only consults it inside the rig block, which this
        # branch means is switched off.)
        return [(n_cfg, 1, n_cfg)]

    if not config.optimise_programme_scale:
        f = max(1, math.ceil(n_cfg / trips))
        # v1.16.0: campaigns per ship is derived from the fleet.  Off, it is
        # the v1.15.0 expression `min(N, trips)`, which over-counts a
        # non-rectangular programme, and is kept under the gate so the flag
        # reproduces that release rather than something between the two.
        w = min(trips, math.ceil(n_cfg / f)) if calendar else min(n_cfg, trips)
        return [(n_cfg, f, max(1, w))]

    # The configured N is the FLOOR of the search, not the answer: a caller who
    # sets N = 50 is stating a programme they have already committed to, and the
    # search should size the fleet for it and upward rather than propose a
    # smaller one.  v1.35.0: the floor is on N itself, because the F ladder
    # alone let a small W take N back below it.  F x trips always clears it, so
    # the list cannot come back empty.
    f_min  = max(1, math.ceil(n_cfg / trips))
    f_max  = max(f_min, int(config.max_fleet_ships))
    ladder = fleet_search_ladder(f_min, f_max, config.programme_search_steps)
    if not calendar:
        return [(f * trips, f, trips) for f in ladder]
    # Two-dimensional: the F ladder × every W.  See the docstring for why W is
    # enumerated rather than laddered; it is at most `max_trips` integers.
    return [(f * w, f, w) for f in ladder for w in range(1, trips + 1)
            if f * w >= n_cfg]


def _ops_table(ops_df: pd.DataFrame) -> Dict[str, Optional[float]]:
    """category → value mapping for `ops_df`, built once and memoised."""
    global _OPS_CACHE
    cached_df, mapping = _OPS_CACHE
    if cached_df is ops_df:
        return mapping

    mapping = {}
    for cat, val in zip(ops_df["category"], ops_df["value"]):
        key = str(cat)
        if key in mapping:
            continue                      # first match wins, as .iloc[0] did
        mapping[key] = float(val) if pd.notna(val) else None
    _OPS_CACHE = (ops_df, mapping)
    return mapping


def _ops_value(ops_df: pd.DataFrame, category: str, default: float = 0.0) -> float:
    """Pull an operational-cost line-item value from Module 3 by category.

    Absent category and present-but-NaN value both fall back to `default`,
    matching the original row-filter implementation exactly.

    The cache tuple is read inline rather than through `_ops_table()`: this
    runs ~9.6 million times over a full catalog (19 line items per cost
    cascade), and at that count the function call to re-check an identity
    that has already been checked is itself measurable.  `_ops_table` still
    owns building the mapping; this only skips the call on a hit.
    """
    cached_df, mapping = _OPS_CACHE
    if cached_df is not ops_df:
        mapping = _ops_table(ops_df)
    val = mapping.get(category)
    return default if val is None else val


_OPS_SIZING_CACHE: Tuple[Optional[pd.DataFrame], Optional[Tuple[float, ...]]] = (None, None)


def _ops_sizing_constants(ops_df: pd.DataFrame) -> Tuple[float, ...]:
    """The twelve Module 3 rows the coupled sizing loop needs, resolved once.

        (dig Wh/kg, beneficiation Wh/kg, array W/kg at 1 AU,
         EP efficiency, EP thruster+PPU kg/kW, RTG W/kg, PPU-only kg/kW,
         dark fraction, storage Wh/kg usable, storage round-trip efficiency,
         baseline dark hours, volatile containment kg/kg)

    The last two of those are fallbacks rather than the primary path as of
    v1.12.0: EP efficiency and thruster mass are per-technology now (Module 3's
    `_THRUSTER_SYSTEMS`), and the shared constants are what a stale Module 3
    catalog reverts to.

    None of them depends on the asteroid, the vehicle or the propellant, but
    they were being looked up inside `_evaluate_combo_at_ratio`, which runs
    once per (asteroid × vehicle × propellant × architecture × concentration
    ratio), so five constant lookups became ~24 million of them on a
    beneficiated catalog.  Memoised on `ops_df` identity like the other
    reference tables.
    """
    global _OPS_SIZING_CACHE
    cached_df, vals = _OPS_SIZING_CACHE
    if cached_df is ops_df:
        return vals

    vals = (
        # Dig energy per kg of feed: breaking it loose plus moving it.  Module 3
        # split the two at spacecost data contract 1.28.0 (General_Research
        # rc-027: excavation 200 -> 5.7 Wh/kg, handling 24.2 on its own row).
        # A catalog without the handling row predates the split, its excavation
        # figure already carried the handling, and the 0.0 default reproduces it.
        _ops_value(ops_df, "Drilling / excavation energy", default=200.0)
        + _ops_value(ops_df, "Regolith handling & transfer energy", default=0.0),
        _ops_value(ops_df, "Beneficiation / on-site processing energy", default=500.0),
        _ops_value(ops_df, "Power system specific mass", default=60.0),
        _ops_value(ops_df, "Electric propulsion efficiency", default=0.60),
        _ops_value(ops_df, "Electric thruster + PPU specific mass", default=8.0),
        _ops_value(ops_df, "RTG specific power", default=5.0),
        _ops_value(ops_df, "Power processing unit specific mass", default=4.7),
        # v1.14.0.  The defaults here are the ones that REPRODUCE v1.13.0 rather
        # than the physical figures, deliberately: a dark fraction of 0.0 and a
        # containment fraction of 0.0 mean "this Module 3 catalog predates the
        # rows", and a stale catalog should reproduce the release it belongs to
        # instead of silently half-applying a new term.  `schema_check` names
        # each of them, because reverting quietly is the failure mode.
        _ops_value(ops_df, "Eclipse / night-side dark fraction", default=0.0),
        _ops_value(ops_df, "Energy storage usable specific energy", default=0.0),
        _ops_value(ops_df, "Energy storage round-trip efficiency", default=0.90),
        _ops_value(ops_df, "Power-system row baseline dark period", default=0.0),
        _ops_value(ops_df, "Volatile cargo containment", default=0.0),
    )
    _OPS_SIZING_CACHE = (ops_df, vals)
    return vals


_OPS_COST_CACHE: Tuple[Optional[pd.DataFrame], Optional[Tuple[float, ...]]] = (None, None)


def _ops_cost_constants(ops_df: pd.DataFrame) -> Tuple[float, ...]:
    """The twenty-two Module 3 rows the COST cascade needs, resolved once.

    v1.17.1, and it is v1.10.1's sizing-loop memo applied to the other half of
    the model.  `mission_cost_usd` pulled ~18 of these per call through
    `_ops_value`, and `rig_trips_per_ship` two more; none of which depends on
    the asteroid, the vehicle, the propellant, the architecture or the
    programme option.  They are pure functions of `ops_df`, which is loaded
    once per run and never mutated.

    That was survivable while the cost model ran once per surviving candidate.
    It stopped being survivable in v1.17.0, which turned `optimise_programme_scale`
    ON BY DEFAULT: the programme ladder prices a median of 40 options per
    mission, so every one of those lookups is now multiplied by 40.  Measured
    on a 150-row beneficiated cislunar sample with the search on,
    `_ops_value` was running **8.06 million times**: 11.7% of the profile, to
    re-read twenty-two numbers that never move.

    Ordered, not named, for the same reason `_ops_sizing_constants` is: the
    callers unpack the whole tuple in one statement, which is a single opcode,
    and every read after that is a local.  Keep this list and the unpacking in
    `mission_cost_usd` in the same order; they are checked against each other
    by nothing but review, so the defence is that they are adjacent and the
    gated-off diff is bit-identical.

    ⚠️  Every row is resolved EAGERLY, including the ones only one destination
    or one power source reads.  That is deliberate and it is not a behaviour
    change: `_ops_value` is total (an absent row and a NaN value both fall back
    to the default), so resolving a branch that is not taken costs one dict
    lookup at run start and cannot fail.  The value is then simply not used.
    """
    global _OPS_COST_CACHE
    cached_df, vals = _OPS_COST_CACHE
    if cached_df is ops_df:
        return vals

    vals = (
        _ops_value(ops_df, "Mining payload recurring cost", default=300_000.0),
        _ops_value(ops_df, "Mining rig service life", default=15.0),
        _ops_value(ops_df, "Rig salvage fraction", default=0.50),
        _ops_value(ops_df, "Mining rig maximum trips", default=0.0),
        _ops_value(ops_df, "Surface lander recurring cost", default=200_000.0),
        _ops_value(ops_df, "Return capsule recurring cost", default=150_000.0),
        _ops_value(ops_df, "Berthing adapter recurring cost", default=60_000.0),
        _ops_value(ops_df, "Power system (solar + battery)", default=800.0),
        _ops_value(ops_df, "RTG (radioisotope power)", default=500_000.0),
        _ops_value(ops_df, "Electric propulsion system recurring cost",
                   default=1_500_000.0),
        _ops_value(ops_df, "Propellant tank recurring cost", default=6_000.0),
        _ops_value(ops_df, "Mission operations", default=31_400_000.0),
        _ops_value(ops_df, "Heat shield / TPS for Earth return", default=50_000.0),
        _ops_value(ops_df, "Sample recovery operations", default=15_000_000.0),
        _ops_value(ops_df, "FAA Part 450 licensing compliance", default=2_500_000.0),
        _ops_value(ops_df, "Depot berthing & handover operations", default=2_000_000.0),
        _ops_value(ops_df, "FAA Part 450 licensing (launch only)", default=1_200_000.0),
        _ops_value(ops_df, "Third-party liability insurance", default=1_500_000.0),
        _ops_value(ops_df, "Launch insurance", default=10.0),
        _ops_value(ops_df, "Spacecraft development (NRE)", default=588_500_000.0),
        _ops_value(ops_df, "Autonomous mining control & AI (NRE)",
                   default=200_000_000.0),
        _ops_value(ops_df, "Cost of capital (WACC)", default=0.10),
    )
    _OPS_COST_CACHE = (ops_df, vals)
    return vals


_OPS_RELIABILITY_CACHE: Tuple[Optional[pd.DataFrame],
                              Optional[Tuple[float, ...]]] = (None, None)


def _ops_reliability_constants(ops_df: pd.DataFrame) -> Tuple[float, ...]:
    """The five Module 3 rows the RELIABILITY block needs, resolved once.

    v1.17.6, and the same finding as `_ops_cost_constants` (v1.17.1) and
    `_ops_sizing_constants` (v1.10.1) in the one block between them that still
    read `_ops_value` per candidate.  `_evaluate_combo_at_ratio` pulled all
    five out of the table for every surviving (vehicle × propellant × Δv ×
    ISRU × ratio × power source): 10,741 times on a 150-row sample, for five
    numbers that are fixed for the run.

    Eagerly resolved, like the other two: `_ops_value` is total, so a row that
    is absent falls back to the same default the per-call read would have used.
    """
    global _OPS_RELIABILITY_CACHE
    cached_df, vals = _OPS_RELIABILITY_CACHE
    if cached_df is ops_df:
        return vals

    vals = (
        _ops_value(ops_df, "Launch vehicle reliability", default=0.97),
        _ops_value(ops_df, "Spacecraft mean time between failures", default=30.0),
        _ops_value(ops_df, "Mining system first-of-kind success probability",
                   default=0.85),
        _ops_value(ops_df, "Mining reliability growth exponent", default=0.30),
        _ops_value(ops_df, "Mining system mature success probability", default=0.95),
    )
    _OPS_RELIABILITY_CACHE = (ops_df, vals)
    return vals


# ─────────────────────────────────────────────────────────────────────────────
# MISSION COST CASCADE
# ─────────────────────────────────────────────────────────────────────────────
def faa_event_fee_usd(payload_kg: float, config: CalcConfig) -> float:
    """One FAA-licensed event's fee: rate x pounds, capped (rc-337)."""
    if payload_kg <= 0:
        return 0.0
    return min(config.faa_fee_usd_per_lb * payload_kg / 0.45359237,
               config.faa_fee_cap_usd)


def _mission_cost_prologue(
    mass_cascade:        Dict[str, float],
    vehicle:             Row,
    propellant:          Row,
    ops_df:              pd.DataFrame,
    config:              CalcConfig,
    mission_duration_yr: float,
    processing_power_w:  float = 0.0,
    stay_yr:             float = 0.0,
    isru_return:         Optional[bool] = None,
    ep_power_w:          float = 0.0,
    power_source:        str   = "solar",
    cadence_yr:          Optional[float] = None,
    rig_trips:           Optional[Tuple[int, int, Optional[int]]] = None,
    plant_rated_per_w:   float = 1.0,
    ep_rated_per_w:      float = 1.0,
) -> tuple:
    """The half of `mission_cost_usd` that does not move with programme size.

    v1.17.2.  The ladder in `_price_programme` varies `n_missions` and
    `missions_per_ship` and NOTHING else; every other argument is held fixed
    across a median of 40 options, yet the whole cost cascade was re-derived
    for each of them.  That is ~10 `max()` calls, ~6 dict lookups, ~15 `float()`
    conversions, a `delivery_architecture` call and a 22-tuple unpack, run forty
    times to change three numbers.  This is the same finding as v1.17.1's, one
    level up: that release stopped re-READING the constants, this one stops
    re-DERIVING everything computed from them.

    ── WHY THIS IS BIT-IDENTICAL, WHICH v1.17.1 SAID IT COULD NOT BE ───────────

    That release deferred this split because "it re-associates the final sums,
    and this project's releases are argued from bit-identity".  The premise is
    right and the conclusion does not follow, because every N-dependent line in
    the cascade factors as `<N-independent base> * lc`, and Python evaluates
    `a * b * lc` left to right, as `(a * b) * lc`.  So hoisting `a * b` into a
    name and multiplying by `lc` in the tail is the SAME two operations in the
    SAME order, not an algebraically-equal rearrangement.  Same for
    `nre_total * (1.0 - overlap) / n_missions`, which is `(a * b) / n`.

    🚨  What must NEVER be hoisted is a PARTIAL SUM whose terms interleave with
    N-dependent ones.  `hardware_cost`, `spacecraft_book_value` and
    `upfront_lines` all mix the two, and pre-adding their N-independent members
    would re-associate the addition, numerically negligible and fatal, exactly
    as the v1.14.2 phase-table sort was.  Those three sums are therefore
    restated VERBATIM in `_mission_cost_tail`, term for term and in order, and
    the four or five adds that costs are not what this function was slow for.

    ⚠️  The returned tuple's field order is load-bearing and is unpacked in one
    statement at the top of `_mission_cost_tail`; keep the two together, the
    same discipline `_ops_cost_constants` and its consumer already follow.
    """
    # v1.17.1: the twenty-two Module 3 constants this cascade reads, resolved
    # once per run rather than once per call.  Order matches
    # `_ops_cost_constants`; keep the two together.
    (hw_per_kg, life_yr, salvage, _max_trips_raw,
     lander_per_kg, capsule_earth_per_kg, berthing_per_kg,
     power_per_w, rtg_per_w, ep_drive_per_kw, tank_per_kg,
     ops_per_year, tps_per_kg,
     recovery_earth, licensing_earth, recovery_depot, licensing_depot,
     liability_cost, launch_ins_raw,
     nre_total, autonomy_nre_total, wacc_rate) = _ops_cost_constants(ops_df)

    # ── Insurance (v1.20.0) ──────────────────────────────────────────────────
    # Both premiums are zeroed HERE rather than at their two use sites, so the
    # sums in the tail stay written out term for term and in order.  Adding 0.0
    # to a finite float is exact, so nothing is re-associated and no other line
    # moves; that is the same discipline as the three sums the tail must not
    # pre-add.  See `charge_insurance` for why they are off.
    if not config.charge_insurance:
        liability_cost = 0.0
        launch_ins_raw = 0.0

    cost_per_kg_prop = float(propellant["cost_usd_per_kg"])
    launch_cost      = float(mass_cascade["m_launch"]) * float(vehicle["usd_per_kg_to_leo"])

    # ── Orbital refuelling (v1.11.0, re-keyed v1.12.0) ───────────────────────
    # Some vehicles quote a beyond-LEO payload that assumes being refuelled in
    # orbit first.  Starship is the case in this table, and the tell is in its
    # own numbers: 27 t to escape against 21 t to GTO.  A payload cannot grow
    # with departure energy under any propulsion system, unless the escape
    # figure is for a vehicle that was topped up after reaching orbit.
    #
    # Module 3's row has said so in prose since v1.4.0 and named the fix:
    # "Module 4 should add ~$90M × N_tankers to the ESCAPE-DIRECT SCENARIO for
    # an apples-to-apples comparison."  v1.11.0 implemented the arithmetic and
    # missed the scenario; it levied the charge on every mission.
    #
    # This module has no escape-direct scenario.  It reads `payload_leo_kg` and
    # `usd_per_kg_to_leo` and nothing else (grep the file): the launch vehicle
    # delivers the stack to LEO, and the stack departs on its own outbound
    # stage, which is sized by the rocket equation a few dozen lines up.
    # Starship's 100 t to LEO needs no tankers; refuelling is what buys the
    # ESCAPE figure, which is never read.  So charging 12 flights was billing
    # $1.08B for a capability the mission does not use.
    #
    # It is kept, wired and gated rather than deleted, because the day this
    # module gains a direct-injection architecture the charge becomes correct
    # and the column is already there.  `escape_direct_launch` is the switch;
    # nothing sets it today, which is the honest state of affairs.
    tanker_flights = int(vehicle.get("tanker_flights_for_escape", 0) or 0)
    escape_direct  = bool(getattr(config, "escape_direct_launch", False))
    if config.charge_tanker_flights and escape_direct and tanker_flights > 0:
        tanker_cost = tanker_flights * float(vehicle.get("list_price_usd", 0.0) or 0.0)
    else:
        tanker_cost = 0.0
        tanker_flights = 0 if not escape_direct else tanker_flights
    launch_cost += tanker_cost

    outbound_prop_cost = float(mass_cascade["m_outbound_prop"]) * cost_per_kg_prop
    # v1.10.0: whether this particular mission makes its own propellant is a
    # per-asteroid decision, so it arrives as an argument.  None falls back to
    # the config for callers that have not been updated.
    if isru_return is None:
        isru_return = config.use_isru_return_propellant
    if isru_return:
        # ISRU prop is "ongoing", manufactured at the asteroid over the
        # mining duration, not pre-paid upfront on Earth.
        return_prop_cost = float(mass_cascade["m_return_prop"]) * config.isru_processing_usd_per_kg
        return_prop_is_ongoing = True
    else:
        return_prop_cost = float(mass_cascade["m_return_prop"]) * cost_per_kg_prop
        return_prop_is_ongoing = False

    # Recurring hardware, split into the mining rig (one-way to asteroid,
    # AMORTISABLE across multi-mission programmes since the rig stays put)
    # and the return capsule (fresh per mission, fly-and-die).
    # v1.25.0: the refinery plant sits on the rig and is the rig's kind of
    # hardware, so it is costed at the rig's rate and inherits everything the
    # rig's cost does -- shared across the campaigns a ship flies, salvaged,
    # compounded on the programme calendar.  `+ 0.0` when it does not fly,
    # which leaves this product the one it always was.
    # v1.32.0: the ISRU plant is on the rig too, and costed the same way.
    mining_rig_cost_total   = ((config.mining_hardware_kg
                                + float(mass_cascade.get("refinery_kg", 0.0))
                                + float(mass_cascade.get("isru_plant_kg", 0.0)))
                               * hw_per_kg)

    # v1.17.1: `rig_trips` is `(ops_df, config, stay_yr)` and nothing else, and
    # all three are held FIXED across a programme ladder, so the caller that
    # searched (F, W) has already derived it and passes it in, instead of this
    # function re-deriving the same triple once per option.  None keeps the
    # v1.16.0 behaviour for every other caller, so this is a pass-through, not
    # a second derivation: `rig_trips_per_ship` remains the only place the
    # two bounds are resolved.
    if rig_trips is None:
        rig_trips = rig_trips_per_ship(ops_df, config, stay_yr, cadence_yr)

    # v1.4.0: the capsule is priced off its OWN rate.  It used to be billed at
    # the mining-payload rate, which treats a parachute-and-heat-shield can as
    # though it were regolith-contact machinery.
    # v1.5.0: and which rate applies depends on where the cargo is going.  An
    # in-space delivery never re-enters, so it carries a passive berthing
    # adapter ($60k/kg) rather than a guided re-entry capsule ($150k/kg).
    # v1.6.0: a surface base needs a LANDER, throttleable descent engines,
    # legs, terminal guidance, which is more machine than either a passive
    # re-entry capsule or a berthing adapter.
    arch = delivery_architecture(config.delivery_destination)
    if arch.get("needs_lander"):
        capsule_per_kg = lander_per_kg
    elif arch["returns_to_earth"]:
        capsule_per_kg = capsule_earth_per_kg
    else:
        capsule_per_kg = berthing_per_kg
    # v1.10.0: bill the return vehicle actually flown.  Its dry mass grows with
    # the haul (return_structure_frac_of_payload), and the cascade records what
    # it came to; charging the 500 kg base rate for a vehicle that massed
    # 19 tonnes would put the mass in the rocket equation and leave the money
    # out of the ledger; the same asymmetry the EP stage had.
    dry_return_flown = float(mass_cascade.get(
        "m_dry_return", config.return_vehicle_dry_kg))
    # ⚠️  v1.17.2: each `*_base` below is the original expression with its
    # trailing `* lc` removed, and nothing else.  The learning curve is applied
    # in the tail because it is the one factor that moves with N.
    capsule_base            = dry_return_flown * capsule_per_kg
    # v1.5.0: the beneficiation plant's solar array, priced per installed Watt
    # off Module 3's power-system row.  Zero unless beneficiation is on; the
    # baseline rig's own power is already implicit in its $/kg recurring rate.
    # v1.11.0: past 3.46 AU the sizing loop may have chosen a radioisotope
    # source because it is LIGHTER there.  It is also 625× more expensive per
    # watt, and charging it at the solar rate would be exactly the asymmetry
    # this codebase keeps finding: a mass in the rocket equation with the
    # wrong price, or none, in the ledger.
    plant_per_w             = (rtg_per_w if power_source == "rtg" else power_per_w)
    # `plant_rated_per_w` and `ep_rated_per_w` are watts of 1-AU array bought per
    # watt delivered, 1.0 unless `model_rated_array_cost` is on.
    power_base              = (max(0.0, float(processing_power_w)) * plant_per_w
                               * plant_rated_per_w)
    # ── Electric propulsion stage (v1.10.0) ──────────────────────────────────
    # v1.7.0 put the EP array and thruster into the ROCKET EQUATION and stopped
    # there: `ep_system_kg` was hauled as mass and never appeared in a single
    # cost line.  A 309 kW, 14-tonne electric stage was therefore free, and
    # electric propulsion won missions on hardware nobody had to buy.  It shows
    # up the moment the selection objective stops preferring the cheapest
    # mission (see selection_key), which is how it was found.
    #
    # Priced in two parts, because they cost wildly different amounts per
    # kilogram: the array off the same $/W row as any other deep-space PV
    # train, the thruster and PPU off Module 3's per-kW propulsion row.
    ep_kw = max(0.0, float(ep_power_w)) / 1000.0
    if ep_kw > 0:
        ep_base = (max(0.0, float(ep_power_w)) * power_per_w * ep_rated_per_w
                   + ep_kw * ep_drive_per_kw)
    else:
        ep_base = 0.0
    # ── Propellant tankage (v1.12.0) ─────────────────────────────────────────
    # Module 3 has derived tank mass per propellant since v1.9.0 and this
    # module has flown it through the rocket equation ever since, outbound
    # tank staged at the asteroid, return tank carried home, but nothing ever
    # bought one.  The tank paid its launch $/kg (it is inside `m_launch`) and
    # was manufactured for free.
    #
    # It is a small number, ~0.003-0.1% of mission cost, and that is not the
    # point: the recurring defect in this codebase is a mass in one cascade
    # with no entry in the other, and it is only ever found by checking every
    # term rather than the big ones.  The rate is the cheapest hardware line in
    # Module 3 because a tank is the simplest article in the mission.
    tank_mass = (float(mass_cascade.get("m_tank_return", 0.0))
                 + float(mass_cascade.get("m_tank_outbound", 0.0)))
    tank_base = tank_mass * tank_per_kg if tank_mass > 0 else 0.0

    # Mission ops × duration  (per-asteroid duration from Δv estimator)
    ops_cost     = ops_per_year * mission_duration_yr

    # Heat shield; mass now comes from the actual cascade, not re-derived.
    # v1.14.0: the learning curve applies here too.  An ablative heat shield is
    # consumed on entry and rebuilt for every mission; it is the most literally
    # per-mission article on the vehicle, so the learning curve applies to it exactly
    # as it does to the capsule, the power system, the electric stage and the
    # tankage, all of which already carry `lc`.  It was the one recurring
    # article that did not, for no reason anybody wrote down.  Exactly 1.0 at
    # N = 1, so no single-mission figure moves.
    tps_mass = float(mass_cascade.get("m_tps", 0.0))
    tps_base = tps_mass * tps_per_kg if tps_mass > 0 else 0.0

    # Recovery + regulatory flat costs.  v1.5.0: an in-space delivery replaces
    # the Earth recovery campaign (search aircraft, ships, range clearance,
    # clean-room convoy) with depot handover, and drops the re-entry half of
    # the Part 450 licence.
    if arch["returns_to_earth"]:
        recovery_cost  = recovery_earth
        licensing_cost = licensing_earth
    else:
        recovery_cost  = recovery_depot
        licensing_cost = licensing_depot
    # v1.44.0: the statutory per-event fee rides on the licensing line, and
    # only when asked for, so a default run adds nothing at all.
    if config.charge_faa_event_fee:
        if ("USA" in str(vehicle.get("country", ""))
                and str(vehicle.get("operator", "")) != "NASA"):
            licensing_cost += faa_event_fee_usd(
                float(mass_cascade["m_launch"]), config)
        if arch["returns_to_earth"]:
            licensing_cost += faa_event_fee_usd(
                float(mass_cascade.get("max_payload_kg", 0.0)), config)

    # Launch insurance, percent of (launch + spacecraft book value).
    # Gross value of future revenue is NOT insured, underwriters cover the
    # replacement cost of the launched asset only.
    #
    # v1.12.0: that asset is everything on the rocket, and the book value had
    # drifted behind the mass cascade.  It listed the mining rig and the
    # capsule, which was the whole spacecraft in v1.4.0, but v1.5.0 added a
    # beneficiation power plant, v1.7.0 an electric stage that v1.10.0 finally
    # priced at $1.5M/kW, and v1.9.0 propellant tankage.  A 300 kW electric
    # stage is a nine-figure article and it was being flown uninsured.
    #
    # Note the rig enters at its FULL build cost, not the amortised share:
    # losing it on ascent destroys the whole unit however many missions were
    # meant to share it.  Everything else is per-mission already.
    #
    # v1.14.0: and the heat shield is on the rocket too.  v1.12.0 swept this
    # list against the mass cascade and picked up the power plant, the electric
    # stage and the tankage, but TPS is billed from a different variable and was
    # missed; it is the one item on the launch stack whose cost line sits
    # outside `hardware_cost`.  On an Earth-return mission it is a 15%-of-payload
    # article at $50,000/kg, so it is not a rounding term where it exists at all.
    #
    # v1.20.0: `launch_ins_raw` is 0.0 unless `charge_insurance` is set, so all
    # of the above is the arithmetic that flag restores rather than what a
    # default run pays.  The basis is kept rather than deleted because it took
    # three releases to get right, and it is what a reader turning the flag
    # back on inherits.
    launch_ins_pct        = launch_ins_raw / 100.0

    # Spacecraft bus NRE amortised across N missions, less the share already
    # embedded in the per-kg recurring rate (v1.4.0; see
    # nre_recurring_overlap_fraction, a scenario).  If the per-kg recurring
    # rate carries development cost, charging full OSIRIS-REx NRE on top of
    # it books part of that twice.
    nre_overlap = min(max(config.nre_recurring_overlap_fraction, 0.0), 1.0)
    nre_base    = nre_total * (1.0 - nre_overlap)

    # ── Time-bucket every line item ──────────────────────────────────────────
    # UPFRONT = paid at year 0 (or earlier, NRE accumulates pre-launch but
    # treated as year-0 lump-sum here).
    # ONGOING = spread evenly over [0, T_mission] → effective year T/2.
    # END     = paid at year T_mission.
    #
    # ⚠️  Only `upfront_lines` mixes N-dependent terms; the other two buckets
    # are wholly N-independent and are therefore finished here, contingency and
    # all.  `upfront_lines` is restated verbatim in the tail.
    ongoing_lines = (
        ops_cost
        + (return_prop_cost if return_prop_is_ongoing else 0.0)
    )
    end_lines     = recovery_cost

    # Contingency reserve applied uniformly across buckets (it's a global
    # reserve fund, not tied to any one cost line).
    cont = 1.0 + config.contingency_fraction
    ongoing_with_cont = ongoing_lines * cont
    end_with_cont     = end_lines    * cont

    # WACC compounding, apply per bucket so end-of-mission costs aren't
    # wrongly inflated by the full duration's compounding factor.
    if config.apply_wacc_compounding:
        wacc          = wacc_rate
        mult_upfront  = (1.0 + wacc) ** mission_duration_yr
        mult_ongoing  = (1.0 + wacc) ** (mission_duration_yr / 2.0)
        mult_end      = 1.0
    else:
        wacc = 0.0
        mult_upfront = mult_ongoing = mult_end = 1.0

    cadence   = (stay_yr if cadence_yr is None else max(0.0, float(cadence_yr)))

    # Launch, outbound fuel and outbound tank a flight saves by leaving the rig
    # behind.  Outbound fuel and tank are linear in what reaches the asteroid.
    repeat_saved = None
    if config.model_repeat_manifest:
        rig_share = (config.mining_hardware_kg
                     / float(mass_cascade["m_at_asteroid"]))
        fuel_kg = rig_share * float(mass_cascade["m_outbound_prop"])
        tank_kg = rig_share * float(mass_cascade["m_tank_outbound"])
        repeat_saved = ((config.mining_hardware_kg + fuel_kg + tank_kg)
                        * float(vehicle["usd_per_kg_to_leo"]),
                        fuel_kg * cost_per_kg_prop, tank_kg * tank_per_kg)

    return (
        launch_cost, tanker_cost, tanker_flights,
        outbound_prop_cost, return_prop_cost, return_prop_is_ongoing,
        mining_rig_cost_total, rig_trips, life_yr, salvage,
        # v1.22.0: the flag is resolved to a RATE here, once per candidate,
        # rather than carried as a second field the tail would have to branch
        # on.  1.0 is what `learning_curve_factor` already documents as "no
        # curve", so the term goes exactly inert and the memo's key space does
        # not grow: every run holds one rate either way.  The prologue's field
        # ORDER is load-bearing (see its docstring); this replaces a value in
        # place and adds nothing.
        (config.learning_curve_rate if config.model_learning_curve else 1.0),
        capsule_base, power_base, ep_base, ep_kw, tank_base, tank_mass,
        tps_base, tps_mass,
        ops_cost, recovery_cost, licensing_cost, liability_cost, launch_ins_pct,
        nre_base, autonomy_nre_total,
        cont, config.contingency_fraction,
        mult_upfront, mult_ongoing, mult_end, wacc,
        ongoing_lines, ongoing_with_cont, end_lines, end_with_cont,
        cadence, stay_yr, mission_duration_yr,
        config.model_programme_calendar, config.nre_amortization_missions,
        config.model_rig_calendar_cadence, repeat_saved,
    )


def _mission_cost_tail(
    pro:                 tuple,
    n_missions:          Optional[int] = None,
    missions_per_ship:   Optional[int] = None,
    totals_only:         bool = False,
    rig_cache:           Optional[Dict[Tuple[int, bool, int, int],
                                       Tuple[float, ...]]] = None,
    fleet_ships:         Optional[int] = None,
) -> Union[Dict[str, float], float]:
    """The half of `mission_cost_usd` that DOES move with programme size.

    v1.17.2.  `pro` is `_mission_cost_prologue`'s tuple; the ladder builds it
    once and calls this once per option.  See that function for why the split
    is bit-identical rather than merely numerically equal, and for the three
    sums that must stay written out term by term.
    """
    (launch_cost, tanker_cost, tanker_flights,
     outbound_prop_cost, return_prop_cost, return_prop_is_ongoing,
     mining_rig_cost_total, rig_trips, life_yr, salvage,
     lc_rate,
     capsule_base, power_base, ep_base, ep_kw, tank_base, tank_mass,
     tps_base, tps_mass,
     ops_cost, recovery_cost, licensing_cost, liability_cost, launch_ins_pct,
     nre_base, autonomy_nre_total,
     cont, contingency_fraction,
     mult_upfront, mult_ongoing, mult_end, wacc,
     ongoing_lines, ongoing_with_cont, end_lines, end_with_cont,
     cadence, stay_yr, mission_duration_yr,
     calendar_on, n_missions_cfg, rig_ages_waiting, repeat_saved) = pro

    # v1.15.0: programme size is a searched axis, so it arrives as an argument.
    # None falls back to the config for every caller that has not been updated,
    # which keeps a single-programme run bit-identical.
    n_missions              = max(1, int(n_missions if n_missions is not None
                                         else n_missions_cfg))

    # ── Rig service life and terminal value (v1.8.0, cycles v1.15.0) ─────────
    # A rig cannot serve more missions than its life allows.  Whatever life
    # remains when the programme ends is credited at the salvage fraction, 
    # but only if there IS a programme; a rig at an asteroid nobody revisits
    # is stranded, not an asset.
    rig_terminal_value = 0.0
    missions_sharing_rig = n_missions
    short_rigs = 0
    _rig_hit = _rig_key = None
    if rig_trips is not None:
        trips, _calendar_cap, trip_cap = rig_trips
        # v1.16.0: how many campaigns one rig actually flies is a property of
        # the FLEET, not of N alone, F ships split N between them.  The caller
        # supplies it because the caller is what searched (F, W).  None keeps
        # the v1.15.0 expression, which is what `model_programme_calendar` off
        # and every pre-v1.16.0 caller get.
        missions_sharing_rig = (min(n_missions, trips) if missions_per_ship is None
                                else max(1, min(int(missions_per_ship), trips)))
        # v1.35.0: only a fixed N can leave F x W above N, and then the rigs do
        # not fly equally: N = 7 over 2 rigs is 4 + 3 campaigns, not two of 4.
        # `short_rigs` is how many fly one campaign fewer.  None or zero is the
        # rectangular programme every searched rung is, and the block below
        # never reads it.  Gated with the calendar for the same reason as the
        # `min(n_missions, trips)` above.
        if calendar_on and fleet_ships is not None:
            short_rigs = fleet_ships * missions_sharing_rig - n_missions
            if not 0 < short_rigs < fleet_ships:
                short_rigs = 0
        # ── v1.17.5: everything from here to the calendar multipliers is a
        # function of (missions_sharing_rig, n_missions > 1) and the PROLOGUE,
        # and the ladder is the F ladder crossed with W, so ~42 options ask
        # for at most `trips` x 2 distinct answers, and `trips` is
        # `min(life / stay, max_trips)` with `max_trips` = 5.  Same shape as
        # `sat_by_fleet` (v1.17.2) and `_calendar_multipliers_cached` (v1.17.4),
        # one level out: this absorbs that call rather than repeating it.
        #
        # Keyed on `missions_sharing_rig` rather than on `missions_per_ship`
        # so the key is correct on BOTH paths, a caller that passes no
        # `missions_per_ship` derives it from N, and the min/max above is cheap
        # enough to run before the lookup.  The last two fields are zero on
        # every rectangular programme.
        #
        # ⚠️  Bit-identical by construction, not by rounding: the same key
        # re-runs the same arithmetic on the same prologue, so the cached
        # floats ARE the floats the block would have produced.  Opt-in; a
        # `rig_cache` of None is exactly the v1.17.4 code path, which is what
        # `mission_cost_usd` and every other caller still get.
        _rig_key = (missions_sharing_rig, n_missions > 1,
                    fleet_ships if short_rigs else 0, short_rigs)
        if rig_cache is not None:
            _rig_hit = rig_cache.get(_rig_key)
        if _rig_hit is None and n_missions > 1:
            # Life USED, and there are now two ways to use it up.  Crediting
            # salvage on remaining calendar years while the rig is mechanically
            # finished would pay a refund on a worn-out machine, the same shape
            # of subsidy this module keeps finding, so the binding utilisation
            # is the larger of the two fractions.  Gated with the cycle cap
            # itself: with `model_rig_trip_limit` off this is exactly the
            # calendar-only expression v1.14.2 used.
            life_used_frac = _rig_age_yr(missions_sharing_rig, stay_yr, cadence,
                                         rig_ages_waiting) / life_yr
            if trip_cap is not None:
                # Once elapsed time binds `trips`, it is not the rig's duty life.
                duty_trips = trip_cap if rig_ages_waiting else trips
                life_used_frac = max(life_used_frac,
                                     missions_sharing_rig / duty_trips)
            life_used_frac = min(1.0, life_used_frac)
            rig_terminal_value = mining_rig_cost_total * (1.0 - life_used_frac) * salvage
            if short_rigs:
                short_used_frac = _rig_age_yr(missions_sharing_rig - 1, stay_yr,
                                              cadence, rig_ages_waiting) / life_yr
                if trip_cap is not None:
                    short_used_frac = max(short_used_frac,
                                          (missions_sharing_rig - 1) / duty_trips)
                short_used_frac = min(1.0, short_used_frac)
                short_rig_value = (mining_rig_cost_total
                                   * (1.0 - short_used_frac) * salvage)
    # v1.17.2: one `max(1, ·)` rather than three.  Deliberately NOT dropped
    # altogether: `missions_sharing_rig` is ≥ 1 in every branch above given
    # `trips` ≥ 1, but that is a property of `rig_trips_per_ship`'s current
    # return rather than of anything asserted here, and this file's own history
    # is full of guards that were correct until a table changed underneath them.
    #
    # ── v1.17.5: the calendar multipliers are resolved HERE, with the rig
    # shares, rather than 60 lines below where they used to sit.  They read
    # `missions_sharing_rig`, `cadence` and `wacc` and nothing computed in
    # between, so this is a move, not a reordering of any arithmetic, and it
    # is what lets one cache entry carry the whole W-dependent block instead of
    # two.  The DELTA that applies them to `total_cost` has not moved; see it
    # below, still written on top of the untouched v1.15.0 sum.
    if _rig_hit is not None:
        (mining_rig_cost, rig_gross_share, rig_credit_share,
         rig_terminal_value, cal_cost, cal_credit) = _rig_hit
    else:
        # v1.17.2: one `max(1, ·)` rather than three.  Deliberately NOT dropped
        # altogether: `missions_sharing_rig` is ≥ 1 in every branch above given
        # `trips` ≥ 1, but that is a property of `rig_trips_per_ship`'s current
        # return rather than of anything asserted here, and this file's own
        # history is full of guards that were correct until a table changed
        # underneath them.
        rig_share_divisor = max(1, missions_sharing_rig)
        mining_rig_cost = ((mining_rig_cost_total - rig_terminal_value)
                           / rig_share_divisor)
        # The same two halves again, kept apart rather than netted, because the
        # programme calendar term compounds them in OPPOSITE directions: the rig
        # is bought at t = 0 and the salvage is collected at the end.  Netting
        # first and applying one multiplier would credit the refund for arriving
        # late.  Read only by the calendar delta below, which is skipped outright
        # when the multipliers are 1.0, so `mining_rig_cost` above stays the
        # arithmetic v1.15.0 performed, in the order it performed it.
        rig_gross_share  = mining_rig_cost_total / rig_share_divisor
        rig_credit_share = rig_terminal_value    / rig_share_divisor
        cal_cost = cal_credit = 1.0
        if calendar_on and missions_sharing_rig > 1:
            cal_cost, cal_credit = _calendar_multipliers_cached(
                missions_sharing_rig, cadence, wacc)
        if short_rigs:
            # v1.35.0: F whole rigs bought, each credited for its own use, and
            # the sum split over the N missions.  Everything above is the
            # rectangular case and the calendar's mean over sales is rebuilt
            # here over the sales that exist: y^(W-1) is missing `short_rigs`
            # times.  A rig's credit arrives after its OWN last campaign.
            full_rigs        = fleet_ships - short_rigs
            credits_full     = full_rigs * rig_terminal_value
            credits_short    = short_rigs * short_rig_value
            credits          = credits_full + credits_short
            rig_gross_share  = fleet_ships * mining_rig_cost_total / n_missions
            rig_credit_share = credits / n_missions
            mining_rig_cost  = rig_gross_share - rig_credit_share
            rig_terminal_value = credits / fleet_ships
            if cal_cost != 1.0 or cal_credit != 1.0:
                cost_full, credit_full = cal_cost, cal_credit
                cost_short, credit_short = _calendar_multipliers_cached(
                    missions_sharing_rig - 1, cadence, wacc)
                cal_cost = ((full_rigs * missions_sharing_rig * cost_full
                             + short_rigs * (missions_sharing_rig - 1) * cost_short)
                            / n_missions)
                if credits > 0.0:
                    cal_credit = (cal_cost
                                  * (credits_full * credit_full / cost_full
                                     + credits_short * credit_short / cost_short)
                                  / credits)
        if rig_cache is not None and _rig_key is not None:
            rig_cache[_rig_key] = (mining_rig_cost, rig_gross_share,
                                   rig_credit_share, rig_terminal_value,
                                   cal_cost, cal_credit)

    # v1.7.0: LEARNING CURVE.  The per-mission articles, the capsule or
    # lander, and the power system, are built N times over a programme, and
    # the Nth costs less than the first.  The mining rig is excluded: when
    # nre_amortization_missions > 1 it is modelled as ONE unit shared across
    # missions, not N units built, so a curve on it would double-count.
    # Exactly 1.0 at N = 1, so a single-mission run is untouched.
    if repeat_saved is not None and n_missions > 1:
        first_flights = (fleet_ships if fleet_ships is not None
                         else math.ceil(n_missions / missions_sharing_rig))
        repeat_share  = 1.0 - first_flights / n_missions
        launch_cost        -= repeat_share * repeat_saved[0]
        outbound_prop_cost -= repeat_share * repeat_saved[1]
        tank_base          -= repeat_share * repeat_saved[2]
    lc = _learning_curve_cached(n_missions, lc_rate)
    capsule_cost            = capsule_base * lc
    power_system_cost       = power_base * lc
    ep_system_cost          = ep_base * lc if ep_kw > 0 else 0.0
    tank_cost               = tank_base * lc if tank_mass > 0 else 0.0
    # 🚨  Term by term, in order.  `mining_rig_cost` is N-dependent and the
    # other four are `base * lc`, so pre-adding the bases and multiplying once
    # would re-associate this sum.  See the prologue's docstring.
    hardware_cost           = (mining_rig_cost + capsule_cost + power_system_cost
                               + ep_system_cost + tank_cost)
    heat_shield_cost        = tps_base * lc if tps_mass > 0 else 0.0

    # 🚨  Term by term, in order, same reason as `hardware_cost`.
    spacecraft_book_value = (mining_rig_cost_total + capsule_cost
                             + power_system_cost + ep_system_cost + tank_cost
                             + heat_shield_cost)
    launch_insurance_cost = launch_ins_pct * (launch_cost + spacecraft_book_value)

    nre_cost    = nre_base / n_missions

    # Autonomous mining control & AI NRE, uncrewed-mission specific (Module 3
    # v1.2.4+ replaced the legacy 'Crew' line item with this).  Amortised the
    # same way as the bus NRE, once developed, the autonomy stack ships on
    # every subsequent identical mission.
    autonomy_nre_cost  = autonomy_nre_total / n_missions

    # 🚨  Term by term, in order, same reason as `hardware_cost`.  Four of
    # these ten are N-dependent and they are interleaved with the six that are
    # not, so there is no prefix of this sum that can be hoisted.
    upfront_lines = (
        launch_cost + outbound_prop_cost + hardware_cost + heat_shield_cost
        + licensing_cost + liability_cost + launch_insurance_cost
        + nre_cost + autonomy_nre_cost
        + (0.0 if return_prop_is_ongoing else return_prop_cost)
    )
    upfront_with_cont = upfront_lines * cont

    # v1.35.0: `hardware_cost` nets the rig's salvage against its purchase, but
    # the credit is a receipt at the programme's end, so it must not ride the
    # up-front compounding.  Moved to the end bucket only when the two buckets
    # are compounded differently, which is opt-in WACC; off, where the bucket
    # changes no total, the columns stay as every earlier release wrote them.
    if mult_upfront != mult_end and rig_credit_share != 0.0:
        upfront_with_cont += rig_credit_share * cont
        end_with_cont     -= rig_credit_share * cont

    # ── Programme calendar time (v1.16.0) ────────────────────────────────────
    # The bucket above compounds every up-front line over ONE mission duration,
    # which silently prices a programme as though all of its missions happened
    # at once.  They cannot: one rig digs one hole at a time, so W campaigns per
    # ship span `T + (W-1) x cadence`, and the three articles bought once at
    # t = 0 and amortised across all of them, bus NRE, autonomy NRE, the rig, 
    # are carried for that whole span.  See `programme_calendar_multipliers`
    # for why only those three, and why the salvage credit runs the other way.
    #
    # Written as a DELTA on top of the untouched v1.15.0 expression rather than
    # as a rebuilt sum.  Both multipliers are exactly 1.0 at W = 1, so the
    # branch is skipped, no term is re-associated, and the released arithmetic
    # is bit-identical, which is the only form this project's verification can
    # actually check, and the reason the phase-table sort was rejected in
    # v1.14.2.
    total_cost = (
        upfront_with_cont * mult_upfront
        + ongoing_with_cont * mult_ongoing
        + end_with_cont     * mult_end
    )
    if cal_cost != 1.0 or cal_credit != 1.0:
        programme_upfront = nre_cost + autonomy_nre_cost + rig_gross_share
        total_cost += ((programme_upfront * (cal_cost - 1.0) * mult_upfront
                        - rig_credit_share * (cal_credit - 1.0) * mult_end)
                       * cont)

    # ── v1.17.1: the programme ladder wants ONE number ───────────────────────
    # `_price_programme` prices a median of 40 options per candidate mission
    # and reads `total_cost` from every one of them; the other ~39 keys are
    # read only for the option that WINS.  Building a 40-key dict to throw 39
    # of them away measures at ~3.4 µs a call on the reference machine, which
    # is a third of this function.  So the ladder asks for the total, and the
    # winner is re-priced once in full at the end.
    #
    # This is an early return, NOT a second code path: every line above it is
    # the same arithmetic in the same order, so the float compared by
    # `_objective_key` is bit-identical to the one the full dict would have
    # carried.  Everything below is either a diagnostic (`wacc_multiplier`,
    # `subtotal`, `contingency_cost`) or the dict itself; nothing below
    # touches `total_cost`.
    if totals_only:
        return total_cost

    # Weighted-average WACC multiplier for diagnostic display
    pre_wacc_total = upfront_with_cont + ongoing_with_cont + end_with_cont
    wacc_multiplier = total_cost / pre_wacc_total if pre_wacc_total > 0 else 1.0

    subtotal         = upfront_lines + ongoing_lines + end_lines
    contingency_cost = subtotal * contingency_fraction

    return {
        "launch_cost":           launch_cost,
        "tanker_cost":           tanker_cost,
        "tanker_flights":        float(tanker_flights),
        "autonomy_nre_cost":     autonomy_nre_cost,
        "mission_duration_yr":   mission_duration_yr,
        "outbound_prop_cost":    outbound_prop_cost,
        "return_prop_cost":      return_prop_cost,
        "hardware_cost":         hardware_cost,
        "mining_rig_cost":       mining_rig_cost,        # amortised portion
        "capsule_cost":          capsule_cost,           # per-mission portion
        "power_system_cost":     power_system_cost,      # beneficiation plant
        "ep_system_cost":        ep_system_cost,         # electric stage
        "tank_cost":             tank_cost,              # propellant tankage
        "tank_mass_kg":          tank_mass,
        "rig_terminal_value":    rig_terminal_value,
        "missions_sharing_rig":  float(missions_sharing_rig),
        "n_missions":            float(n_missions),
        "campaign_cadence_yr":   cadence,
        "programme_span_yr":     (mission_duration_yr
                                  + max(0, missions_sharing_rig - 1) * cadence),
        "programme_calendar_multiplier":        cal_cost,
        "programme_calendar_credit_multiplier": cal_credit,
        "learning_curve_factor": lc,
        "ops_cost":              ops_cost,
        "heat_shield_cost":      heat_shield_cost,
        "tps_mass_kg":           tps_mass,
        "recovery_cost":         recovery_cost,
        "liability_cost":        liability_cost,
        "licensing_cost":        licensing_cost,
        "launch_insurance_cost": launch_insurance_cost,
        "nre_cost":              nre_cost,
        "subtotal_cost":         subtotal,
        "contingency_cost":      contingency_cost,
        "upfront_cost":          upfront_with_cont,
        "ongoing_cost":          ongoing_with_cont,
        "end_of_mission_cost":   end_with_cont,
        "wacc_multiplier_upfront": mult_upfront,
        "wacc_multiplier_ongoing": mult_ongoing,
        "wacc_multiplier_end":     mult_end,
        "wacc_multiplier":         wacc_multiplier,      # weighted average
        "total_cost":            total_cost,
    }


def mission_cost_usd(
    mass_cascade:        Dict[str, float],
    vehicle:             Row,
    propellant:          Row,
    ops_df:              pd.DataFrame,
    config:              CalcConfig,
    mission_duration_yr: float,
    processing_power_w:  float = 0.0,
    stay_yr:             float = 0.0,
    isru_return:         Optional[bool] = None,
    ep_power_w:          float = 0.0,
    power_source:        str   = "solar",
    n_missions:          Optional[int] = None,
    missions_per_ship:   Optional[int] = None,
    cadence_yr:          Optional[float] = None,
    rig_trips:           Optional[Tuple[int, int, Optional[int]]] = None,
    totals_only:         bool = False,
    fleet_ships:         Optional[int] = None,
    plant_rated_per_w:   float = 1.0,
    ep_rated_per_w:      float = 1.0,
) -> Union[Dict[str, float], float]:
    """Full mission cost breakdown for a given (mass cascade, vehicle, prop).

    Uncrewed autonomous mining mission, no crew cost line.

    v1.17.2: the body is split into `_mission_cost_prologue` (everything that
    does not move with programme size) and `_mission_cost_tail` (everything
    that does), because the programme ladder varies only `n_missions` and
    `missions_per_ship` and was re-deriving the other ~90% of the cascade for
    each of a median 40 options.  This function is their composition and is
    unchanged in signature, in behaviour and, the point of the exercise, in
    the exact floats it returns.  It remains the entry point for every caller
    that prices ONE programme; `_price_programme` builds the prologue itself.

    v1.3.2 accuracy fixes:
      • Heat-shield mass is now sourced from the rocket-eq cascade
        (mass_cascade["m_tps"]) instead of re-derived from payload only; 
        the m_tps in the cascade is what actually got launched.
      • Launch insurance now percent of (launch + hardware) = SPACECRAFT
        book value rather than (launch + gross_value of future revenue),
        matching how real launch insurance is underwritten.
      • Capsule (`return_vehicle_dry_kg`) now carries its own recurring
        manufacturing cost; previously only mining_hardware was costed.
      • WACC compounding is time-bucketed: upfront costs compound at
        (1+W)^T, ongoing (ops + ISRU prop) at (1+W)^(T/2), end-of-mission
        (recovery) at 1.0.  Previous all-to-end overstated time-cost ~5%.

    Takes no payload or gross-value argument.  It used to take both, and
    v1.3.2 left them stranded: the insurance rebasing above removed the only
    read of gross_value_usd, and sample recovery became a flat Module 3 ops
    lookup rather than a per-kg charge, removing the only read of
    payload_returned_kg.  Every cost here now derives from the mass cascade,
    the Module 3 reference tables, and config; nothing scales with the
    revenue the mission is projected to earn, which is the point.

    Line items (every value sourced from Module 3's reference tables):
        UPFRONT     - launch, outbound prop, return prop (if not ISRU),
                      mining-rig hardware (amortised), capsule (per mission),
                      heat shield, NRE (bus + autonomy, amortised),
                      licensing, liability and launch insurance (the last
                      two are 0.0 unless charge_insurance)
        ONGOING     - mission ops × duration_yr, ISRU return prop (if ISRU)
        END-OF-MISSION, sample recovery
        × (1 + contingency_fraction)
        × per-bucket (1 + WACC)^T_bucket        [time-value]
    """
    return _mission_cost_tail(
        _mission_cost_prologue(
            mass_cascade, vehicle, propellant, ops_df, config,
            mission_duration_yr, processing_power_w, stay_yr, isru_return,
            ep_power_w, power_source, cadence_yr, rig_trips,
            plant_rated_per_w, ep_rated_per_w),
        n_missions, missions_per_ship, totals_only, fleet_ships=fleet_ships)

# ─────────────────────────────────────────────────────────────────────────────
# (VEHICLE × PROPELLANT) EVALUATOR FOR ONE ASTEROID
# ─────────────────────────────────────────────────────────────────────────────
class AsteroidContext(NamedTuple):
    """Everything the mission search re-derives that depends only on the BODY.

    v1.14.1.  Every field here is a function of (asteroid × config) and of
    nothing else, not the vehicle, not the propellant, not the return mode, not
    the power source, not the concentration ratio, and every one of them was
    being recomputed inside `_evaluate_combo_at_ratio`, i.e. once per surviving
    candidate.  Profiled at cislunar that is 38,643 calls apiece for 200
    asteroids: `dark_period_hours`, `eclipse_effective_w_per_kg`,
    `solar_specific_power_w_per_kg` and `synodic_period_yr` re-answering the
    same question about the same rock ~190 times over.

    The membership test for this class is that last sentence, not the field
    count: if a quantity varies with the CANDIDATE it does not belong here, and
    if it varies only with the body it should.

    Same shape as v1.10.1's ops-constant memo and the dict-row conversion, and
    the same justification: the arithmetic is unchanged, so the output is
    unchanged, and it is the REPETITION that was costing.

    `ops` is `_ops_sizing_constants`' twelve-tuple, carried through rather than
    unpacked so that adding a Module 3 row does not have to touch this class.
    """
    mineable_kg:           float
    throughput_cap_kg:     float
    structure_frac:        float
    synodic_yr:            float
    window_wait_yr:        float
    ops:                   Tuple[float, ...]
    dark_frac:             float
    dark_h:                float
    dark_clamped:          bool
    solar_w_per_kg:        float
    plant_w_per_kg_solar:  float
    array_oversize_factor: float
    # v1.17.1.  The body's ice fraction, already resolved through the
    # absent/NaN check, so the raw arm of `_cargo_water_kg` stops paying a
    # `pd.isna` per candidate per pass of the sizing loop.  0.0 means "no
    # usable ice column", which multiplies out to the same 0.0 that branch
    # used to return early.
    cargo_ice_frac:        float
    phase_density_kg_per_L: Dict[str, float] = {}


def asteroid_context(
    asteroid_row: Row,
    ops_df:       pd.DataFrame,
    config:       CalcConfig,
) -> Optional[AsteroidContext]:
    """Build the per-body constants for one asteroid, or None if it cannot fly.

    None means the row has no usable mass, which is the same thing
    `_evaluate_combo_at_ratio` used to report by returning None on every
    candidate in turn, so the caller bails on the whole asteroid instead of
    discovering it 673 times.
    """
    asteroid_mass = asteroid_row.get("estimated_mass_kg")
    if asteroid_mass is None or pd.isna(asteroid_mass) or asteroid_mass <= 0:
        return None

    ops = _ops_sizing_constants(ops_df)
    base_w_per_kg    = ops[2]
    dark_frac        = ops[7] if config.model_eclipse_power else 0.0
    storage_wh_per_kg, storage_eta, baseline_dark_h = ops[8], ops[9], ops[10]

    # The launch-window wait depends only on the target and the destination, but
    # it is part of the stay, and the stay is how long cryogenic return
    # propellant sits in the tank boiling off.
    a_dest_au = window_phasing_au(config.delivery_destination)
    synodic_yr = synodic_period_yr(asteroid_row.get("semi_major_axis_au"), a_dest_au)

    # The dark period belongs to the BODY.  `dark_clamped` is carried so that a
    # tumbler sized against the ceiling stays visible as such in the output.
    dark_h, dark_clamped = dark_period_hours(
        asteroid_row.get("rotation_period_h"), dark_frac,
        config.default_rotation_period_h, config.max_dark_period_h,
    )
    w_per_kg = solar_specific_power_w_per_kg(
        asteroid_row.get("semi_major_axis_au"), base_w_per_kg,
    )
    w_solar_eff, array_oversize_factor = eclipse_effective_w_per_kg(
        w_per_kg, dark_h, dark_frac,
        storage_wh_per_kg, storage_eta, baseline_dark_h,
    )

    ice_frac = _row_water_fraction(asteroid_row)      # v1.24.0: water, not all ice

    return AsteroidContext(
        mineable_kg           = float(asteroid_mass) * config.max_mining_fraction,
        throughput_cap_kg     = max_payload_by_throughput_kg(config),
        structure_frac        = max(0.0, float(config.return_structure_frac_of_payload)),
        # Reported in full even when launch windows are switched off, which is
        # why it is carried separately from the wait it usually implies.
        synodic_yr            = synodic_yr,
        window_wait_yr        = 0.5 * synodic_yr if config.model_launch_windows else 0.0,
        ops                   = ops,
        dark_frac             = dark_frac,
        dark_h                = dark_h,
        dark_clamped          = dark_clamped,
        solar_w_per_kg        = w_per_kg,
        plant_w_per_kg_solar  = w_solar_eff,
        array_oversize_factor = array_oversize_factor,
        cargo_ice_frac        = ice_frac,
    )


# v1.28.0, `damp_sizing_loop`.  The smallest step the loop backs off to before
# it refuses, and the passes it is given beyond the usual twelve once it has
# had to back off at all.  Ten halvings is a thousandth of the way from the
# last stack that closed; a candidate still overshooting there is refused, as
# every one of them was before.
_DAMP_MIN_STEP     = 1.0 / 1024.0
_DAMP_EXTRA_PASSES = 36

# Rust sizing loop (see the solver's block above).  None, in Python mode, leaves
# `_evaluate_combo_at_ratio` exactly the Python it was.  `_ES_UNSET` marks a
# loop local Rust never assigned, so calc.py leaves it unassigned too.
_ES_UNSET = object()
_ES_LOOP = None


def _rust_sizing_loop(es):
    """`es.SizingLoop` built exactly as calc runs it, refusing a build whose
    state tuple is not the one `_evaluate_combo_at_ratio` unpacks.  The gate
    scripts build theirs here too (they load planted builds, so they cannot
    go through calc's import guard)."""
    if tuple(es.SizingLoop.STATE_NAMES) != _ES_STATE_NAMES:
        raise RuntimeError(
            "es_core.SizingLoop.STATE_NAMES does not match calc.py's unpacking; "
            "rebuild es_core from this checkout")
    return es.SizingLoop(G0_M_S2, _ES_UNSET, _DAMP_MIN_STEP, _DAMP_EXTRA_PASSES)


if _ES_CORE is not None:
    _ES_LOOP = _rust_sizing_loop(_ES_CORE)

# Opt-in Rust programme ladder (PROTOTYPE).  None, the default, leaves the
# ladder in `_evaluate_combo_at_ratio` the Python it was.
_ES_LADDER = _ES_CORE.ProgrammeLadder() if _ES_CORE is not None else None
# `verify.py` check 8's window into that ladder: called once per ladder Rust
# answers, with the total of every rung Rust priced without calling
# `_price_programme` (the rungs check 8's `_mission_cost_tail` wrapper cannot
# see).  None, the default, collects nothing.
_ES_LADDER_HOOK = None
# calc 1.49.2: the same for the capped sales the Rust ladder makes itself
# (`ladder.rs`, M1 of RATIO_SEARCH.md), which reach neither
# `_capped_sale_value` nor `optimal_payload_mix`, so verify.py check 8 would
# not see them.  None outside check 8.
_ES_SALE_HOOK = None
# calc 1.49.4, M3f of rust/es_core/RATIO_SEARCH.md: the search's candidates
# are evaluated in Rust whole (`es_core.m3f_key`, `frame.rs`), every repair
# recursing there too, from the handles `_m3f_handles` builds once per
# `evaluate_combo`.  A candidate Rust cannot reproduce exactly is handed back
# by reason and evaluated here from the top, so a hand-back costs time and
# never a number; each body's winner is evaluated here in full either way and
# held to its key (`_check_winner`).  Read at call time: a measurement switch
# for the A/B harness and the gate, never a fallback.
_NATIVE_FRAME = True
# calc 1.49.5, M4 of RATIO_SEARCH.md: the whole ratio search of a key-only
# `evaluate_combo` in Rust (`M3fHandle.search`), one crossing per combo; a
# combo any candidate of which Rust cannot reproduce is handed back whole to
# the loop below, whose candidates are then tried one at a time.  The same
# kind of switch as `_NATIVE_FRAME`, which it needs.
_NATIVE_SEARCH = True
# verify.py check 8's window into a candidate Rust evaluated whole: called with
# its events (every frame's answer; every ladder's ceiling, rung totals and
# capped sales), which check 8's wrappers of the Python cannot see.  None,
# the default, collects nothing.
_ES_FRAME_HOOK = None
# [candidates answered in Rust, handed back to Python, combos searched in
# Rust, handed back], this process
_FRAME_COUNTS = [0, 0, 0, 0]


# What each Rust object answered and what it handed back to Python, in this
# process.  A worker's counters die with the pool, so `_evaluate_chunk` returns
# each chunk's delta and Stage 4 sums them (`_report_rust_counters`).  Without
# this a run that fell back on every call would still read as a Rust run.
_RUST_COUNTER_NAMES = (
    "solver_rust", "solver_python", "loop_rust", "loop_python",
    "loop_knapsack_rust", "loop_knapsack_python", "ladder_rust",
    "ladder_python", "ladder_selfcheck_mismatch", "cargo_rust", "cargo_python",
    "frame_rust", "frame_python", "search_rust", "search_python",
    "prefilter_rust", "prefilter_python", "bound_rust", "bound_python",
)


def _rust_counters() -> Optional[Tuple[int, ...]]:
    """This process's Rust counters in `_RUST_COUNTER_NAMES` order, or None in
    Python mode."""
    if _ES_CORE is None:
        return None
    st = _ES_LADDER.stats()
    return (_ES_SOLVER.counts() + _ES_LOOP.counts() + _ES_LOOP.knapsack_counts()
            + (st["fast"], st["fallback"], st["selfcheck_mismatch"])
            + tuple(_sv_cargo_rs.counts()) + tuple(_FRAME_COUNTS)
            + tuple(_PREFILTER_COUNTS) + tuple(_BOUND_COUNTS))


def _counter_delta(after: Tuple[int, ...], before: Tuple[int, ...]) -> Tuple[int, ...]:
    """`after - before`, counter by counter."""
    return tuple(a - b for a, b in zip(after, before))


def _report_rust_counters(totals: Tuple[int, ...]) -> None:
    """Print what ran in Rust over the whole search, and refuse a run whose
    ladder self-check disagreed with Python.

    A self-check mismatch means the Rust ladder's cost for a rung differed
    from Python's by at least one bit.  The ladder falls back for that call,
    so the row is still Python's, but the port no longer reproduces the model
    and every rung it settled alone is suspect.  Outside the gate (whose
    shadow builds its own audited ladder and counts these) that is an error.
    """
    c = dict(zip(_RUST_COUNTER_NAMES, totals))

    def share(fast: str, slow: str) -> str:
        """One component's line: answered in Rust, handed to Python, share."""
        n = c[fast] + c[slow]
        pct = (100.0 * c[fast] / n) if n else 0.0
        return f"{c[fast]:,} in Rust, {c[slow]:,} in Python ({pct:.1f}% Rust)"

    print("\n  Rust mode, summed over every process:")
    for label, fast, slow in (
            ("solver       ", "solver_rust", "solver_python"),
            ("sizing loop  ", "loop_rust", "loop_python"),
            ("loop knapsack", "loop_knapsack_rust", "loop_knapsack_python"),
            ("ladder       ", "ladder_rust", "ladder_python"),
            ("cargo calls  ", "cargo_rust", "cargo_python"),
            ("candidates   ", "frame_rust", "frame_python"),
            ("ratio search ", "search_rust", "search_python"),
            ("pre-filter 2 ", "prefilter_rust", "prefilter_python"),
            ("combo bound  ", "bound_rust", "bound_python")):
        print(f"    {label}  {share(fast, slow)}")
        if c[fast] == 0 and c[slow] > 0:
            print(f"     WARN   every {label.strip()} call fell back to Python")
    print(f"    ladder self-check mismatches  {c['ladder_selfcheck_mismatch']:,}")
    if c["ladder_selfcheck_mismatch"]:
        raise RuntimeError(
            "Rust ladder self-check: %d rung(s) priced differently from "
            "Python; the es_core build does not reproduce this calc.py. "
            "Re-run the gate (rust/es_core/README.md) or set "
            "ECONOMICSPACE_RUST=0." % c["ladder_selfcheck_mismatch"])


def _damp_blend(base: Tuple[float, ...], target: Tuple[float, ...],
                step: float) -> Tuple[float, ...]:
    """`step` of the way from `base` to `target`, term by term.

    The sizing loop's state, moved part of the way toward the state its last
    closing pass computed (v1.28.0, `damp_sizing_loop`).  Never called at a
    step of 1.0, where the loop assigns `target` itself: `b + 1.0 * (t - b)`
    is not `t` in floating point, and the bit-identity of every candidate that
    closes at every pass rests on that.
    """
    return tuple(b + step * (t - b) for b, t in zip(base, target))


def _evaluate_combo_at_ratio(
    asteroid_row:      Row,
    vehicle:           Row,
    propellant:        Row,
    bulk_value_per_kg: float,
    dv_out_m_s:        float,
    dv_ret_m_s:        float,
    ops_df:            pd.DataFrame,
    config:            CalcConfig,
    best_phase_value_per_kg: Optional[float] = None,
    phases:            Optional[List[Tuple[str, float, float]]] = None,
    target_ratio:      float = 1.0,
    beneficiate:       Optional[bool] = None,
    markets:           Optional[Dict[str, float]] = None,
    aero:              Optional[bool] = None,
    isru:              bool = False,
    rendezvous_apsis:  str = "",
    power_mode:        str  = "solar",
    ctx:               Optional[AsteroidContext] = None,
    market_mode:       Optional[str] = None,
    refinery:          Optional[Tuple[Dict[str, float], float]] = None,
    payload_cap_kg:    Optional[float] = None,
    dv_capture_m_s:    float = 0.0,
    tps_frac:          Optional[float] = None,
    _repair_depth:     int = 0,
    _damped_steps:     int = 0,
    _relax:            Optional[bool] = None,
    _resize_load:      bool = True,
    _ep_layout:        Optional[str] = None,
    key_only:          bool = False,
) -> Optional[Dict[str, float]]:
    """Evaluate one (vehicle × propellant × architecture) mission for one asteroid.

    `aero` and `isru` are the return mode and the propellant-sourcing decision
    for THIS candidate mission; v1.10.0 made both per-asteroid searches rather
    than global config settings, so they arrive as arguments.  Passing
    aero=None falls back to what the config allows for the destination.

    Returns None if the mission is infeasible (zero return payload, no
    propellant to make, over the duration limit), or a full result dict
    including profit, ROI, $/kg returned, and the mass + cost cascades.

    `key_only` (calc 1.49.1) returns, in place of that dict, the candidate as
    the search sees it (`_cand_key`): the six fields every chooser compares
    and which candidate it is.  Every repair re-enters with the same flag, the
    winning programme is priced on its total alone, and nothing else moves:
    the same candidate evaluated in full gives the same six fields, which
    `evaluate_asteroid` checks on every winner.
    """
    vconsts = vehicle.get(_VEHICLE_CONSTS_KEY)        # v1.17.6, see _vehicle_consts
    if vconsts is None:
        vconsts = vehicle[_VEHICLE_CONSTS_KEY] = _vehicle_consts(vehicle)
    leo_cap = vconsts[1]
    if leo_cap <= 0:
        return None
    if best_phase_value_per_kg is None:
        best_phase_value_per_kg = bulk_value_per_kg
    if phases is None:
        phases = []

    # ── Low-thrust Δv penalty (v1.4.0) ───────────────────────────────────────
    # Module 3 tags each propellant with the factor by which a real trajectory
    # exceeds the impulsive Δv budget.  Electric propulsion cannot fly the
    # impulsive burns the reference table assumes; it spirals, and spiralling
    # out of LEO costs roughly twice what an impulsive escape does.  Without
    # this, a 3,000 s Isp thruster wins the mass cascade on a Δv budget it
    # could never actually achieve.
    # ── Per-row constants (v1.14.2) ──────────────────────────────────────────
    # `candidate_combos` attaches these, but a caller that hand-builds `combos`
    # will not have.  Derived on demand in that case rather than defaulted; 
    # absent means unknown, not zero, and defaulting a tank fraction to zero
    # here would silently un-charge tankage, which is the quiet-wrong-answer
    # failure this repo keeps finding.
    sizing_consts = propellant.get(_SIZING_CONSTS_KEY)
    if sizing_consts is None:
        sizing_consts = _sizing_propellant_consts(propellant, config)
        propellant[_SIZING_CONSTS_KEY] = sizing_consts
    (dv_penalty, thruster_eff_row, thruster_kg_per_n_row,
     tank_frac, isp_s_val, boiloff_pct) = sizing_consts
    if not config.model_tank_mass:
        tank_frac = 0.0

    # v1.27.0: the caller's figures, kept for the overshoot repair below,
    # which prices this same candidate again and must not apply the penalty
    # twice.
    dv_out_arg, dv_ret_arg = dv_out_m_s, dv_ret_m_s
    dv_out_m_s = dv_out_m_s * dv_penalty
    dv_ret_m_s = dv_ret_m_s * dv_penalty

    # v1.5.0: TPS only exists if this architecture actually enters an
    # atmosphere.  A cislunar delivery never does, so asking for aerocapture
    # there yields a propulsive capture and no heat-shield mass.
    # v1.10.0: which return mode this candidate flies is decided by the caller.
    if aero is None:
        aero = uses_tps(config)
    # The offer's own fraction when it brought one (an Earth entry scaled by
    # its speed, `tps_frac_for_entry`); the flat one otherwise.
    tps_frac = ((config.heat_shield_frac_of_payload if tps_frac is None
                 else tps_frac) if aero else 0.0)

    # ── ISRU feasibility (v1.10.0) ───────────────────────────────────────────
    # Making return propellant is a property of the (asteroid × propellant)
    # pair, not a switch.  A candidate that asks for ISRU where the chemistry
    # does not close is not a mission.
    isru_feed_per_kg_prop = 0.0
    # Water actually baked out per kg of ISRU propellant.  v1.10.0 hardcoded
    # hydrolox's 1.286 everywhere this appeared, which was right while hydrolox
    # was the only ISRU route.  A steam rocket boils 1.00 kg per kg and a mass
    # driver bakes nothing at all, so the liberation energy has to follow the
    # propellant rather than a constant.
    isru_water_per_kg_prop = 0.0
    if isru:
        ratio = isru_feed_kg_per_kg_propellant(asteroid_row, propellant, config)
        if ratio is None:
            return None
        isru_feed_per_kg_prop = float(ratio)
        if propellant.get("isru_feed_material") == "water":
            isru_water_per_kg_prop = float(propellant.get("isru_feed_kg_per_kg") or 0.0)
        elif propellant.get("isru_feed_material") is None:
            isru_water_per_kg_prop = WATER_KG_PER_KG_HYDROLOX   # pre-v1.9.0 row

    # v1.32.0, `model_isru_processing`: the electrical energy to turn the feed
    # INTO propellant (Module 3's `isru_processing_wh_per_kg`, Wh per kg made),
    # on top of liberating the water.  Hydrolox splits the water and liquefies
    # both gases; a propellant burnt as it comes states 0.0.  NaN is a row
    # whose processing has no source, and Module 3 promises every one is gated
    # out, so flying ISRU on it would be flying it free: refused.  A row
    # predating the column reads 0.0, and `schema_check` says so.
    isru_process_wh_per_kg = 0.0
    if isru and config.model_isru_processing:
        wh = propellant.get("isru_processing_wh_per_kg")
        if wh is not None:
            wh = float(wh)
            if math.isnan(wh):
                return None
            isru_process_wh_per_kg = wh

    # ── Per-body constants (v1.14.1) ─────────────────────────────────────────
    # Mineable mass, the throughput cap, the launch-window wait, the ops-table
    # constants, the dark period and the eclipse-corrected specific power are
    # all functions of (asteroid × config) alone.  They used to be derived here,
    # which meant re-deriving them for every candidate mission; see
    # `AsteroidContext` for the call counts.  `ctx` is built once per asteroid
    # by `evaluate_asteroid`; rebuilding it when a caller does not supply one
    # keeps this function usable on its own.
    if ctx is None:
        ctx = asteroid_context(asteroid_row, ops_df, config)
        if ctx is None:
            return None      # no usable mass; nothing to cap the payload with

    mineable_kg       = ctx.mineable_kg
    throughput_cap_kg = ctx.throughput_cap_kg
    structure_frac    = ctx.structure_frac
    synodic_yr        = ctx.synodic_yr
    window_wait_yr    = ctx.window_wait_yr

    # ── Power-plant feedback loop (v1.5.0, beneficiation only) ───────────────
    # The processing plant's array mass rides in the same rocket equation as
    # everything else, but its size depends on how much feed gets processed,
    # which depends on the payload, which depends on the array mass.  Solve
    # the fixed point instead of assuming it away.  Converges in 2-3 passes
    # because the array is a modest fraction of the rig.
    #
    # With beneficiation OFF no array mass is added at all; the existing
    # 2,000 kg rig figure already carries its own power implicitly, and this
    # keeps a default run bit-identical to v1.4.0.
    # The five `_`-prefixed slots are dead HERE and must still be unpacked; 
    # the tuple's order is the contract with `_ops_sizing_constants`.  They are
    # the eclipse inputs, and v1.14.1 moved the arithmetic that consumed them
    # onto `AsteroidContext` because it is per-BODY.  Read `ctx.dark_*` and
    # `ctx.plant_w_per_kg_solar` below rather than re-deriving from these.
    (dig_wh, benef_wh, base_w_per_kg, ep_eff, ep_kg_per_kw,
     rtg_w_per_kg, ppu_only_kg_per_kw,
     _dark_frac_raw, _storage_wh_per_kg, _storage_eta, _baseline_dark_h,
     containment_per_kg) = ctx.ops
    # ── Eclipse / night-side power (v1.14.0) ─────────────────────────────────
    # The dark period belongs to the BODY, so it is resolved once per asteroid
    # rather than per candidate mission.  `dark_clamped` is reported so a
    # tumbler sized against the 72 h ceiling is visible as such.
    dark_frac    = ctx.dark_frac        # already zeroed if model_eclipse_power is off
    dark_h       = ctx.dark_h
    dark_clamped = ctx.dark_clamped
    # Solar for the electric-propulsion array always (see power_source_for_target
    # for why a radioisotope source cannot serve hundreds of kilowatts), and for
    # the processing plant until the loop below learns how much power it needs.
    #
    # v1.14.0: the PROCESSING plant is the one that stands in the body's shadow.
    # The EP array does not; it is in interplanetary cruise, in permanent
    # sunlight, so `ep_w_per_kg` keeps the bare 1/r² figure and only the plant
    # takes the night-side penalty.
    w_per_kg              = ctx.solar_w_per_kg
    ep_w_per_kg           = w_per_kg
    w_solar_eff           = ctx.plant_w_per_kg_solar
    array_oversize_factor = ctx.array_oversize_factor
    plant_w_per_kg = w_solar_eff
    power_source   = "solar"

    # ── The power source is a SEARCHED architecture choice (v1.14.0) ─────────
    # It used to be resolved inside the sizing loop by `power_source_for_target`,
    # on MASS alone; take whichever of photovoltaic and radioisotope is lighter
    # at this distance.  That is not the objective this module reports, and the
    # two differ by 625× in price per watt ($500,000 against $800), so the model
    # was buying a nine- or ten-figure radioisotope plant to save array mass and
    # nothing ever asked whether that paid.
    #
    # It went unnoticed because it was unreachable: on v1.12.0 the branch fired
    # on ONE row of 15,566.  Adding the eclipse term makes photovoltaics roughly
    # half as good per kilogram, which moves the crossover from 3.46 AU to about
    # 2.1 AU and puts a third of the catalog on the nuclear side, at which point
    # a mass-only choice is charging a median $1.5B plant, 14% of mission cost,
    # decided by a criterion that cannot see dollars.
    #
    # So it joins the per-asteroid search, exactly as CLAUDE.md requires of any
    # new architecture axis, and `selection_key` resolves it against the same
    # objective as everything else.  `power_mode` is now an instruction, not a
    # question: "rtg" means fly a radioisotope plant or report infeasible, which
    # keeps the two candidates genuinely distinct and leaves solar as the
    # always-available fallback.
    if power_mode == "rtg":
        if rtg_w_per_kg <= 0:
            return None
        plant_w_per_kg = rtg_w_per_kg
        power_source   = "rtg"

    # `beneficiate` lets the caller price a NON-concentrating mission even
    # when the run has beneficiation enabled, so evaluate_combo can offer
    # "just scoop and go" as one of the options it chooses between.
    if beneficiate is None:
        beneficiate = config.use_beneficiation
    if not beneficiate:
        target_ratio = 1.0

    # ── Electric propulsion sizing (v1.7.0) ──────────────────────────────────
    # An electric stage is not a chemical stage with better Isp; it needs a
    # power plant proportional to how fast you want the propellant burnt, and
    # that plant is mass in the same rocket equation.  Sized to finish its
    # thrusting inside ep_target_thrust_yr.  Module 3 tags electric
    # propellants with dv_penalty_factor > 1.
    is_electric = (config.model_low_thrust_time and dv_penalty > 1.0)

    # ── The DEVICE, as distinct from the propellant (v1.12.0) ────────────────
    # Two per-technology figures from Module 3's `_THRUSTER_SYSTEMS`, and the
    # reason they are per-technology rather than one shared constant is that
    # sharing constants is exactly how this went wrong.  Every electric row
    # used to take efficiency 0.60 and a lumped 8 kg/kW, so a pulsed plasma
    # thruster, 8% efficient, 5,000 kg of hardware per newton, was priced
    # identically to a gridded ion engine at 70% and 54 kg/N.  A third of the
    # winning missions in a full cislunar run were PPT.
    #
    # Both fall back to the old shared constants when the column is absent, so
    # a pre-Module-3-v1.10.0 catalog reproduces v1.11.0.  `schema_check()`
    # names them, because the fallback is silent and flattering.
    # v1.14.2: both figures are parsed once per run by
    # `_sizing_propellant_consts`, which reports None where the row states no
    # usable value, so the fallback to Module 3's shared constants is unchanged
    # and a pre-Module-3-v1.10.0 catalog still reproduces v1.11.0.
    # v1.17.4: resolved by `_ep_device_consts`, which the pre-filter's second
    # stage reads too.  ONE definition, two readers; see that function.
    eff_used, thruster_kg_per_n, ppu_kg_per_kw = _ep_device_consts(
        is_electric, thruster_eff_row, thruster_kg_per_n_row,
        ep_eff, ep_kg_per_kw, ppu_only_kg_per_kw,
    )

    # `isp_s_val`, `boiloff_pct` and `tank_frac` all arrive on `sizing_consts`.
    # ── Tankage (v1.11.0) ────────────────────────────────────────────────────
    # Module 3 quotes tank mass per LITRE, because that is what it scales with;
    # the cascade wants it per kilogram of propellant, so divide by density.
    # A propellant row predating Module 3 v1.9.0 has neither column and comes
    # through as 0.0, which reproduces v1.10.1 exactly.
    #
    # ISRU is exempt from boil-off; the propellant is made at the asteroid on
    # departure rather than held from launch.
    models_boiloff = (config.model_propellant_boiloff and boiloff_pct > 0
                      and not isru)

    # ── Coupled sizing loop ──────────────────────────────────────────────────
    # Six quantities depend on one another in a ring, and none of them can be
    # solved first:
    #
    #   payload → return propellant → ISRU feed ─┐
    #      ↑                                     ↓
    #   array mass ← power ← dig time ← total feed
    #      └──────── hold time → boil-off → effective return Δv ───┘
    #
    # Fixed-point iteration solves the ring rather than assuming any leg of it
    # away.  It converges in a handful of passes because each feedback term is
    # a modest fraction of the mass it feeds back into.
    #
    # v1.10.0 pulled two more terms inside this loop.  Boil-off used to be
    # computed once, before the loop, against a hold time that assumed the
    # shortest stay the model allows (station_keeping_floor_yr, 0.25 yr), but
    # the stay is dig time plus the launch-window wait, which together run to
    # YEARS on the targets that most want a cryogenic upper stage.  Hydrolox at
    # 0.05%/day over a 4-year hold loads 2.1x what the rocket equation burns,
    # against the 1.1x the old estimate implied.  The ISRU feed is new for the
    # same reason: it is rock that has to be dug, and dug rock is time.
    #
    # v1.14.0 adds a seventh leg, VOLATILE CONTAINMENT.  A sealed shaded hold
    # scales with the water in the cargo, the water in the cargo comes out of
    # the payload knapsack, and the knapsack is solved against a payload the
    # containment mass helps determine.  Same ring, one more term, and it is
    # handled the same way rather than estimated once outside the loop, which
    # is the mistake v1.12.0 found in the cargo-water array.
    power_system_kg = 0.0
    ep_system_kg    = 0.0
    # v1.25.0: the refinery plant, sized from the hold and the stay, so it is
    # one more leg of the same ring; 0.0 whenever the refinery does not fly.
    refinery_kg     = 0.0
    refinery_rate   = (_ops_value(ops_df, "In-space processing plant throughput",
                                  default=100.0)
                       if refinery is not None else 0.0)
    # v1.32.0: the plant that makes ISRU propellant, sized like the refinery,
    # as what it must put through over the stay against its throughput.  It is
    # not carried in the loop's state: it is a function of two members that
    # are (the propellant made and the stay), so it moves with them, blends
    # with them when the loop damps, and converges when they do.
    isru_plant_rate = (_ops_value(ops_df, "ISRU propellant plant throughput",
                                  default=7.28)
                       if isru_process_wh_per_kg > 0 else 0.0)
    ep_power_watts  = 0.0
    ep_thrust_yr    = 0.0
    ep_thrust_n     = 0.0
    processing_power_watts = 0.0
    isru_feed_kg    = 0.0
    isru_prop_kg    = 0.0
    dv_ret_stored   = dv_ret_m_s
    if (config.model_return_coast_boiloff and config.model_propellant_boiloff
            and boiloff_pct > 0 and dv_capture_m_s > 0):
        # The fuel left after the departure burn is B x what capture needs, so
        # R = Rd (1 + B (Rc - 1)).  A storage ratio and not a trajectory: the
        # clock and every physical Δv stay on `dv_ret_m_s`.
        cruise_yr = max(0.5, 0.000_23 * dv_ret_m_s)
        r_capture = math.exp(dv_capture_m_s * dv_penalty / (isp_s_val * G0_M_S2))
        r_coast   = (math.exp(dv_ret_m_s / (isp_s_val * G0_M_S2)) / r_capture
                     * (1.0 + math.exp(boiloff_pct / 100.0 * cruise_yr * 365.25)
                        * (r_capture - 1.0)))
        dv_ret_stored = isp_s_val * G0_M_S2 * math.log(r_coast)
    dv_ret_eff      = dv_ret_stored
    boiloff_factor  = 1.0
    stay_est_yr     = config.station_keeping_floor_yr + window_wait_yr
    outbound_yr     = max(0.5, 0.000_23 * dv_out_m_s)
    # Containment rides as an addition to the return vehicle's payload-scaling
    # structure, which is exactly what it is; the hopper holds the cargo, the
    # seal and the shade keep the volatile fraction of it from leaving.  Folding
    # it into `structure_frac` means the closed-form solver carries it with no
    # change to the algebra: it is already the f in (1 + f).
    containment_frac = 0.0
    structure_frac_eff = structure_frac
    # v1.17.1: a Module 3 constant, resolved once instead of once per pass of
    # the loop below AND again at the settle-up.  One lookup, two readers, 
    # the same shape as `tank_frac` in v1.14.2, and for the same reason.
    water_wh = _ops_value(
        ops_df, "Water liberation energy (bound water)", default=2_500.0,
    )
    def _solved_again(cap_kg, repair_depth, relax, resize_load=_resize_load,
                      layout=None):
        """This candidate, solved from the top."""
        return _evaluate_combo_at_ratio(
            asteroid_row, vehicle, propellant, bulk_value_per_kg,
            dv_out_arg, dv_ret_arg, ops_df, config,
            best_phase_value_per_kg=best_phase_value_per_kg,
            phases=phases, target_ratio=target_ratio,
            beneficiate=beneficiate, markets=markets, aero=aero,
            isru=isru, rendezvous_apsis=rendezvous_apsis,
            power_mode=power_mode, ctx=ctx, market_mode=market_mode,
            refinery=refinery, payload_cap_kg=cap_kg,
            dv_capture_m_s=dv_capture_m_s,
            tps_frac=tps_frac,
            _repair_depth=repair_depth,
            _damped_steps=_damped_steps + damped_here,
            _relax=relax,
            _resize_load=resize_load,
            _ep_layout=_ep_layout if layout is None else layout,
            key_only=key_only,
        )

    def _solved_under(cap_kg, resize_load=_resize_load):
        """This candidate with `cap_kg` as its ceiling."""
        return _solved_again(cap_kg * aim, _repair_depth + 1, None, resize_load)

    def _refit_to_plant_ceiling(payload_kg, watts, dig_yr):
        """Price the candidate again at the payload the plant ceiling allows.

        Draw is proportional to payload on a floor stay.  Past the floor a
        bigger dig just takes longer, so the draw holds level and no payload
        above the floor can help: the step goes there first and the ceiling
        step follows.  The margin keeps a draw solved AT the ceiling from
        failing on its rounding.
        """
        if _repair_depth >= max_repairs:
            return None
        scale = min(config.rtg_max_power_w / watts,
                    config.station_keeping_floor_yr / dig_yr)
        return _solved_under(payload_kg * scale * (1.0 - 1e-9))

    def _refit_to_feed_budget(payload_kg, fuel_feed_kg, feed_per_payload,
                              budget_kg=None, resize_load=_resize_load):
        """Price the candidate again at the payload its feed budget allows.

        Fuel feed is linear in payload through the return stack, so the payload
        that exactly fills the budget is closed-form.  The budget is the
        mission's unless `budget_kg` names another.  None if no smaller payload
        fits, or the repair depth is spent.
        """
        if budget_kg is None:
            budget_kg = min(throughput_cap_kg, mineable_kg)
        dry = return_dry_kg
        per_load = fuel_feed_kg / (payload_kg * (1.0 + structure_frac_eff) + dry)
        cap = ((budget_kg - per_load * dry)
               / (feed_per_payload + per_load * (1.0 + structure_frac_eff)))
        if not 0.0 < cap < payload_kg or _repair_depth >= max_repairs:
            return None
        return _solved_under(cap, resize_load)

    cascade = None
    # v1.28.0, `damp_sizing_loop`.  `base` is the state the last CLOSING pass
    # was solved at and `target` the state that pass computed; the loop moves
    # `step` of the way from one to the other.  While no pass has failed the
    # step is 1.0 and the state is assigned `target` itself, not a blend of it,
    # so every candidate that closes at every pass is priced exactly as before.
    damp        = bool(getattr(config, "damp_sizing_loop", False))
    step        = 1.0
    damped_here = 0
    base = target = None
    converged   = False
    passes, pass_limit = 0, 12
    # `separate_ep_units`: the return unit's share of `ep_system_kg`, from the
    # pass that last sized the units.  0.0 until one has.
    separate_ep = bool(config.separate_ep_units)
    ep_ret_share = 0.0
    # `finish_settle_repairs`: where this frame's repair, if it needs one, aims.
    # Two repairs a mission can do without (the feed budget's first, the
    # volume's reclose) take no answer the last repair rescued, so it only ever
    # stands in for a refusal.
    max_repairs = _max_settle_repairs(config)
    aim = _LAST_AIM if _repair_depth >= _EXACT_REPAIRS else 1.0
    # `search_ep_layout`: the lighter layout of each pass, one shared stage
    # throughout, and two units throughout are three missions; a tie flies the
    # first.  The pass-by-pass one stays because its last passes can settle on a
    # stack neither held solve reaches.  Under ISRU the stage is sized with no
    # return fuel, where all three are the same mission.
    if (separate_ep and is_electric and config.search_ep_layout
            and _ep_layout is None
            and not (isru and not config.size_ep_on_flown_load)):
        return max(
            [_solved_again(payload_cap_kg, _repair_depth, _relax, layout=how)
             for how in ("free", "one", "two")],
            key=lambda res: selection_key(res, config),
        )
    # ── Opt-in Rust sizing loop (PROTOTYPE; see `_ES_LOOP`) ─────────────────
    # Runs the `while` below in Rust and hands back what it would leave
    # behind.  Kind 0 means "not a case Rust reproduces exactly" and the
    # Python loop runs as always; otherwise the state is assigned here and the
    # loop is skipped (pass_limit = 0), or the loop's own exits are taken.
    if _ES_LOOP is not None:
        _rs = _ES_LOOP.run(
            leo_cap=leo_cap, isp_s_val=isp_s_val, dv_out_m_s=dv_out_m_s,
            dv_ret_stored=dv_ret_stored, dv_ret_eff=dv_ret_eff,
            tps_frac=tps_frac, tank_frac=tank_frac,
            structure_frac=structure_frac, structure_frac_eff=structure_frac_eff,
            mineable_kg=mineable_kg, throughput_cap_kg=throughput_cap_kg,
            window_wait_yr=window_wait_yr, stay_est_yr=stay_est_yr,
            outbound_yr=outbound_yr, boiloff_pct=boiloff_pct,
            boiloff_factor=boiloff_factor, eff_used=eff_used,
            ep_w_per_kg=ep_w_per_kg, ppu_kg_per_kw=ppu_kg_per_kw,
            thruster_kg_per_n=thruster_kg_per_n,
            ep_target_thrust_yr=config.ep_target_thrust_yr,
            isru_feed_per_kg_prop=isru_feed_per_kg_prop,
            isru_water_per_kg_prop=isru_water_per_kg_prop,
            isru_process_wh_per_kg=isru_process_wh_per_kg,
            isru_plant_rate=isru_plant_rate, refinery_rate=refinery_rate,
            target_ratio=target_ratio, dig_wh=dig_wh, benef_wh=benef_wh,
            containment_per_kg=containment_per_kg, water_wh=water_wh,
            plant_w_per_kg=plant_w_per_kg,
            rtg_max_power_w=config.rtg_max_power_w,
            mining_hardware_kg=config.mining_hardware_kg,
            return_vehicle_dry_kg=config.return_vehicle_dry_kg,
            station_keeping_floor_yr=config.station_keeping_floor_yr,
            mine_rate_kg_per_day=(config.mining_hardware_kg
                                  * config.mining_rate_kg_per_day_per_kg_rig),
            ice_frac=ctx.cargo_ice_frac,
            power_system_kg=power_system_kg, ep_system_kg=ep_system_kg,
            refinery_kg=refinery_kg, isru_feed_kg=isru_feed_kg,
            isru_prop_kg=isru_prop_kg, containment_frac=containment_frac,
            ep_power_watts=ep_power_watts, ep_thrust_yr=ep_thrust_yr,
            ep_thrust_n=ep_thrust_n,
            processing_power_watts=processing_power_watts,
            ep_ret_share=ep_ret_share, separate_ep=separate_ep,
            hold_one=_ep_layout == "one", hold_two=_ep_layout == "two",
            models_boiloff=models_boiloff, is_electric=is_electric, isru=isru,
            beneficiate=beneficiate, power_is_rtg=(power_source == "rtg"),
            damp=damp, relax=bool(_relax),
            carry_ep_home=config.carry_ep_home,
            model_isru_feed_budget=config.model_isru_feed_budget,
            size_ep_on_flown_load=config.size_ep_on_flown_load,
            model_raw_excavation_power=config.model_raw_excavation_power,
            model_water_liberation=config.model_water_liberation,
            model_volatile_containment=config.model_volatile_containment,
            refit_rtg_ceiling=config.refit_rtg_ceiling,
            has_refinery=refinery is not None, has_phases=bool(phases),
            payload_cap_kg=payload_cap_kg,
            hold_refining=lambda p, f: _hold_refining(
                refinery, phases, p, f, beneficiate,
                config.beneficiation_recovery),
            cargo_water=lambda p, f: _cargo_water_kg(
                asteroid_row, phases, p, f, beneficiate, config,
                ctx.cargo_ice_frac),
            # The same three objects the two callbacks close over, so the
            # loop can answer the knapsack with spacevalue's Rust crate
            # instead of calling back; unreadable inputs keep the callbacks.
            cargo=(refinery, phases, config.beneficiation_recovery),
        )
        if _rs[0] not in (0, 1, 2, 3, 4):
            # a stale or mismatched build: never read an unknown answer
            raise RuntimeError("es_core.SizingLoop returned kind %r" % (_rs[0],))
        if _rs[0] == 1:
            return None
        if _rs[0] != 0:
            _st = _rs[1]
            (power_system_kg, ep_system_kg, refinery_kg, isru_feed_kg,
             isru_prop_kg, stay_est_yr, containment_frac, structure_frac_eff,
             ep_power_watts, ep_thrust_n, ep_thrust_yr, processing_power_watts,
             boiloff_factor, dv_ret_eff, converged, damped_here,
             carried_ep_kg, return_dry_kg, hardware_est_kg) = _st[:19]
            ep_ret_share = _st[23]
            if _st[19] is not _ES_UNSET:
                cascade = _st[19]
            if _st[20] is not _ES_UNSET:
                trial_payload = _st[20]
            if _st[21] is not _ES_UNSET:
                r_ret = _st[21]
            if _st[22] is not _ES_UNSET:
                hold_water = _st[22]
            if _rs[0] == 3:
                return _refit_to_feed_budget(*_rs[2])
            if _rs[0] == 4:
                return _refit_to_plant_ceiling(*_rs[2])
            pass_limit = 0          # kind 2: the loop below already ran
    while passes < pass_limit:
        passes += 1
        # Boil-off, folded into an EFFECTIVE return Δv: since m_return_prop
        # scales with (R_ret − 1), inflating that term by k is exactly
        # R_eff = 1 + (R_ret − 1)·k, and dv_eff = Isp·g0·ln(R_eff) leaves the
        # closed-form cascade untouched and exact.
        if models_boiloff:
            hold_yr = outbound_yr + stay_est_yr
            boiloff_factor = math.exp(boiloff_pct / 100.0 * hold_yr * 365.25)
            r_ret_raw = math.exp(dv_ret_stored / (isp_s_val * G0_M_S2))
            r_ret_eff = 1.0 + (r_ret_raw - 1.0) * boiloff_factor
            dv_ret_eff = isp_s_val * G0_M_S2 * math.log(r_ret_eff)

        hardware_est_kg = (config.mining_hardware_kg + power_system_kg
                           + ep_system_kg + refinery_kg
                           + (refinery_plant_kg(isru_prop_kg,
                                                stay_est_yr - window_wait_yr,
                                                isru_plant_rate)
                              if isru_plant_rate > 0 else 0.0))
        carried_ep_kg = (ep_system_kg * ep_ret_share if separate_ep
                         else ep_system_kg if config.carry_ep_home else 0.0)
        return_dry_kg = config.return_vehicle_dry_kg + carried_ep_kg
        cascade = max_return_payload_kg(
            leo_capacity_kg = leo_cap,
            isp_s           = isp_s_val,
            dv_out_m_s      = dv_out_m_s,
            dv_ret_m_s      = dv_ret_eff,
            hardware_kg     = hardware_est_kg - carried_ep_kg,
            dry_return_kg   = return_dry_kg,
            tps_frac        = tps_frac,
            isru_return     = isru,
            structure_frac  = structure_frac_eff,
            tank_frac       = tank_frac,
        )
        if not cascade["viable"]:
            # Pass 1 carries no plant and no stage, so a pass-1 refusal is
            # final.  A later one means the stage and the plant were sized for
            # a payload the stack cannot carry once they are aboard: step back
            # toward the last state that closed and try again.
            if not damp or base is None:
                return None
            step *= 0.5
            damped_here += 1
            if step < _DAMP_MIN_STEP:
                return None
            if damped_here == 1:
                pass_limit += _DAMP_EXTRA_PASSES
            (power_system_kg, ep_system_kg, refinery_kg, isru_feed_kg,
             isru_prop_kg, stay_est_yr, containment_frac) = _damp_blend(
                base, target, step)
            structure_frac_eff = structure_frac + containment_frac
            continue

        new_ep_kg = 0.0
        new_ep_share = ep_ret_share
        if is_electric and separate_ep:
            (new_ep_kg, ep_power_watts, ep_thrust_n, ep_thrust_yr,
             new_ep_share) = _ep_units_kg(
                cascade, isp_s_val, eff_used, ep_w_per_kg,
                ppu_kg_per_kw, thruster_kg_per_n, config,
                tps_frac, tank_frac, isru, _ep_layout,
            )
        elif is_electric:
            # v1.17.4: one definition, two readers, the pre-filter's second
            # stage sizes the same stage off the same pass-1 cascade.
            (new_ep_kg, ep_power_watts,
             ep_thrust_n, ep_thrust_yr) = _ep_stage_kg(
                cascade, isp_s_val, eff_used, ep_w_per_kg,
                ppu_kg_per_kw, thruster_kg_per_n, config,
            )

        # Propellant made on site is dug before it is burnt, so it takes its
        # share of the rig's throughput before any ore does.
        trial_payload = min(cascade["max_payload_kg"], mineable_kg,
                            max(0.0, throughput_cap_kg - isru_feed_kg))
        # v1.27.0: a repair's ceiling; see `repair_settled_overshoot`.  A
        # branch and no arithmetic when there is none, so every candidate
        # priced without one is unchanged to the bit.
        if payload_cap_kg is not None and trial_payload > payload_cap_kg:
            trial_payload = payload_cap_kg
        if trial_payload <= 0:
            return None
        new_isru_feed = 0.0
        new_isru_prop = 0.0
        if isru:
            r_ret = cascade["r_ret"]
            new_isru_prop = ((trial_payload
                              + return_dry_kg
                              + structure_frac_eff * trial_payload)
                             * (1.0 + tps_frac) * (r_ret - 1.0))
            if config.model_isru_feed_budget:
                new_isru_prop *= float(cascade.get("k_ret", 1.0))
            new_isru_feed = new_isru_prop * isru_feed_per_kg_prop
            if new_isru_feed >= throughput_cap_kg or new_isru_feed >= mineable_kg:
                # the rig cannot dig its own fuel in the time
                if config.model_isru_feed_budget:
                    return _refit_to_feed_budget(
                        trial_payload, new_isru_feed,
                        target_ratio if beneficiate else 1.0)
                return None

        if is_electric and config.size_ep_on_flown_load:
            flown = _flown_propellant_kg(
                trial_payload, hardware_est_kg - carried_ep_kg, return_dry_kg,
                structure_frac_eff, tps_frac, tank_frac, cascade, isru)
            if separate_ep:
                (new_ep_kg, ep_power_watts, ep_thrust_n, ep_thrust_yr,
                 new_ep_share) = _ep_units_kg(
                    dict(cascade, **flown), isp_s_val, eff_used, ep_w_per_kg,
                    ppu_kg_per_kw, thruster_kg_per_n, config,
                    tps_frac, tank_frac, isru, _ep_layout,
                )
            else:
                (new_ep_kg, ep_power_watts,
                 ep_thrust_n, ep_thrust_yr) = _ep_stage_kg(
                    flown, isp_s_val, eff_used, ep_w_per_kg,
                    ppu_kg_per_kw, thruster_kg_per_n, config,
                )

        trial_feed = (min(trial_payload * target_ratio,
                          max(0.0, throughput_cap_kg - new_isru_feed),
                          max(0.0, mineable_kg - new_isru_feed))
                      if beneficiate else trial_payload)
        trial_dur = max(mining_duration_yr(trial_feed + new_isru_feed, config),
                        config.station_keeping_floor_yr)

        new_power_kg = power_system_kg
        # The dig / concentrate draw is raised only when there is a processing
        # plant to raise it for, with beneficiation off, the 2,000 kg rig's
        # own power is already implicit in its $/kg recurring rate, which is
        # what keeps a raw run identical to v1.4.0.  Water LIBERATION is not
        # covered by that: baking 25 t of water out of phyllosilicate at
        # 2,500 Wh/kg is kilowatts the rig was never sized for, and the cost
        # model has always charged it.  So the draw below is computed whenever
        # either term is non-zero, and the array is sized from the total.
        processing_power_watts = 0.0
        if beneficiate or isru or config.model_raw_excavation_power:
            processing_power_watts = processing_power_w(
                trial_feed + new_isru_feed,
                trial_payload if beneficiate else 0.0,
                trial_dur, dig_wh, benef_wh,
            )
        # ── Cargo water, needed by TWO terms as of v1.14.0 ───────────────────
        # The water in the hold sets the liberation energy (and so the array)
        # AND the sealed-hold containment mass (and so the return vehicle's
        # structure).  Computed once per pass and used by both, for the same
        # reason `_cargo_water_kg` exists at all: two expressions for the same
        # quantity is precisely how v1.12.0 ended up charging for an array it
        # never flew.  The knapsack call is the expensive part of this loop, so
        # it is also the reason to compute it once rather than twice.
        need_cargo_water = (config.model_water_liberation
                            or (config.model_volatile_containment
                                and containment_per_kg > 0))
        # v1.25.0: the refinery needs the WHOLE hold, and a concentrated hold
        # comes out of the same knapsack the water does, so it is asked once
        # and both are read off it.  With the refinery off this is exactly
        # the call it always was.
        trial_refine_wh, hold_water = _hold_refining(
            refinery, phases, trial_payload, trial_feed, beneficiate,
            config.beneficiation_recovery)
        trial_cargo_water = (
            (hold_water if hold_water is not None else
             _cargo_water_kg(asteroid_row, phases, trial_payload, trial_feed,
                             beneficiate, config, ctx.cargo_ice_frac))
            if need_cargo_water else 0.0
        )
        # Containment scales with the VOLATILE fraction of the cargo, so it is
        # a payload-proportional term exactly like the ore restraint it sits on
        # top of, which is what lets it fold into structure_frac and leaves the
        # closed-form solver's algebra untouched.
        new_containment_frac = 0.0
        if config.model_volatile_containment and trial_payload > 0:
            new_containment_frac = (containment_per_kg
                                    * min(1.0, trial_cargo_water / trial_payload))

        if trial_dur > 0 and config.model_water_liberation:
            # Baking water out of rock, on top of digging it.  Two sources and
            # they are charged at the same rate: the water turned into ISRU
            # propellant, and the water sold as CARGO.
            #
            # v1.12.0: the cargo half used to be added AFTER this loop had
            # already sized and flown the array, so its array mass was priced
            # in the ledger and never entered the rocket equation, the mirror
            # image of the free-EP-stage bug, and the comment there asserted
            # the cascade had already flown it.  It had not: `power_system_kg`
            # came out 0.8-2.7% above the figure inside `hardware_total_kg` on
            # every row that liberated cargo water.  Sizing it here closes the
            # loop the same way every other feedback term in this ring is
            # closed, and it is why the term is no longer gated on
            # `beneficiate or isru`, a RAW mission to an icy body liberates
            # cargo water too, and used to pay for that array without flying
            # any of it.
            trial_water = (new_isru_prop * isru_water_per_kg_prop
                           if isru else 0.0)
            trial_water += trial_cargo_water
            if trial_water > 0:
                processing_power_watts += (
                    water_wh * trial_water / (trial_dur * 365.25 * 24.0)
                )
        new_refinery_kg = 0.0
        if trial_refine_wh > 0 and trial_dur > 0:
            # v1.25.0: the refinery's draw, over the same stay as the dig, and
            # its plant, sized to put the hold through in that stay.
            processing_power_watts += (
                trial_refine_wh / (trial_dur * 365.25 * 24.0)
            )
            new_refinery_kg = refinery_plant_kg(trial_payload, trial_dur,
                                                refinery_rate)
        if isru_process_wh_per_kg > 0 and trial_dur > 0:
            # v1.32.0: splitting the water and liquefying the gases, over the
            # same stay the propellant is made in.
            processing_power_watts += (
                isru_process_wh_per_kg * new_isru_prop / (trial_dur * 365.25 * 24.0)
            )

        if processing_power_watts > 0:
            # v1.14.0: the SOURCE is fixed by `power_mode` before the loop, so
            # all that remains inside it is the Pu-238 ceiling, and that is a
            # hard constraint, not a preference.  DOE's production goal is
            # ~1.5 kg/yr, a third of one MMRTG a year for the world, so a plant
            # over the cap is not expensive, it is unavailable.  Reporting the
            # candidate infeasible is what makes that honest; the solar
            # candidate for the same body is evaluated alongside and survives.
            if power_source == "rtg" and processing_power_watts > config.rtg_max_power_w:
                if config.refit_rtg_ceiling:
                    return _refit_to_plant_ceiling(
                        trial_payload, processing_power_watts, trial_dur)
                return None
            new_power_kg = (processing_power_watts / plant_w_per_kg
                            if plant_w_per_kg > 0 else 0.0)
        else:
            new_power_kg = 0.0

        new_stay_yr = trial_dur + window_wait_yr
        converged = (
            abs(new_power_kg - power_system_kg) <= 0.01 * max(new_power_kg, 1.0)
            and abs(new_ep_kg - ep_system_kg) <= 0.01 * max(new_ep_kg, 1.0)
            and abs(new_isru_feed - isru_feed_kg) <= 0.01 * max(new_isru_feed, 1.0)
            and abs(new_stay_yr - stay_est_yr) <= 0.01 * max(new_stay_yr, 1.0)
            and abs(new_refinery_kg - refinery_kg) <= 0.01 * max(new_refinery_kg, 1.0)
            # Containment is a fraction, not a mass, so its convergence test is
            # absolute rather than relative: 1e-4 of a payload-scaling term is
            # far below anything that moves a reported number.
            and abs(new_containment_frac - containment_frac) <= 1e-4
        )
        if damp or _relax:
            base   = (power_system_kg, ep_system_kg, refinery_kg, isru_feed_kg,
                      isru_prop_kg, stay_est_yr, containment_frac)
            target = (new_power_kg, new_ep_kg, new_refinery_kg, new_isru_feed,
                      new_isru_prop, new_stay_yr, new_containment_frac)
        if converged or step == 1.0:
            power_system_kg, ep_system_kg = new_power_kg, new_ep_kg
            refinery_kg                   = new_refinery_kg
            isru_feed_kg, isru_prop_kg    = new_isru_feed, new_isru_prop
            stay_est_yr                   = new_stay_yr
            containment_frac              = new_containment_frac
        else:
            (power_system_kg, ep_system_kg, refinery_kg, isru_feed_kg,
             isru_prop_kg, stay_est_yr, containment_frac) = _damp_blend(
                base, target, step)
        structure_frac_eff            = structure_frac + containment_frac
        ep_ret_share                  = new_ep_share
        if converged:
            break
        if _relax and not damped_here:
            step = 0.5
            damped_here += 1
            pass_limit += _DAMP_EXTRA_PASSES

    if cascade is None or not cascade["viable"]:
        return None
    # A loop that had to back off flies a blend until it settles, and a blend
    # is not a mission: its stage was sized for neither of the stacks it lies
    # between.  So a damped loop must converge, where an undamped one that
    # runs out of passes flies its last pass, as it always has.
    if damped_here and not converged:
        return None
    # The native last pass stays in the running: it is a mission the stack can
    # fly, and relaxing can fail where the update is too steep for a half step.
    if config.relax_oscillating_sizing and not converged and _relax is None:
        return max(
            (_solved_again(payload_cap_kg, _repair_depth, False),
             _solved_again(payload_cap_kg, _repair_depth, True)),
            key=lambda res: _firm_key(res, config, _repair_depth),
        )
    hardware_total_kg = (config.mining_hardware_kg + power_system_kg + ep_system_kg
                         + refinery_kg
                         + (refinery_plant_kg(isru_prop_kg,
                                              stay_est_yr - window_wait_yr,
                                              isru_plant_rate)
                            if isru_plant_rate > 0 else 0.0))

    # ── Volume cap ───────────────────────────────────────────────────────────
    # Cargo volume = payload mass / bulk density.  Asteroid bulk density
    # (Module 1) is a fair proxy for the mined material's packing density
    # since the user spec'd "uniform composition".  A return capsule occupies
    # a fraction of the fairing, say 25%, when sharing the vehicle with
    # mission hardware and propellant tanks.
    #
    # This rarely binds (a tonne of metal is < 0.2 m³ against an ~80 m³
    # fairing floor) but it is the constraint that keeps the mission physical
    # when the launch-mass constraint goes slack: with ISRU return propellant
    # AND propulsive return (tps_frac = 0), nothing in the rocket equation
    # scales with payload, so max_return_payload_kg legitimately reports an
    # unbounded mass budget.  Left uncapped, `mineable_kg` alone bound the
    # result and a 30 km body returned 7.4e14 kg in a 500 kg capsule for a
    # $7.8e17 "profit" that topped the rankings.  Volume was already computed
    # and compared here, but only as a reported flag; it now binds.
    bulk_density = asteroid_row.get("density_gcm3")
    if bulk_density is None or pd.isna(bulk_density) or float(bulk_density) <= 0:
        bulk_density = 2.0    # default: rocky-asteroid average
    bulk_density_kg_per_L = float(bulk_density)         # g/cm³ ≡ kg/L

    vconsts = vehicle.get(_VEHICLE_CONSTS_KEY)        # v1.14.2, see candidate_combos
    if vconsts is None:
        vconsts = vehicle[_VEHICLE_CONSTS_KEY] = _vehicle_consts(vehicle)
    fairing_m3 = vconsts[0]
    usable_return_m3   = 0.25 * fairing_m3
    volume_capacity_kg = usable_return_m3 * 1000.0 * bulk_density_kg_per_L

    # `volume_fits` keeps its original sense; False means the payload the
    # mission would otherwise have returned does not fit, but the payload is
    # now actually reduced to what does fit.
    # ── Throughput cap (v1.4.0) ──────────────────────────────────────────────
    # You can only return what the rig can actually dig inside the maximum
    # stay.  Previously extraction was instantaneous and unbounded, so a
    # mission's haul was limited only by the rocket equation; the rig might
    # as well have been a vacuum cleaner with infinite suction.
    # v1.5.0: with beneficiation on, the throughput cap bounds the FEED the rig
    # digs, not the payload it flies home; that is the whole point of
    # concentrating.  With it off the semantics are unchanged: throughput caps
    # the payload directly.
    # v1.10.0: propellant made on site is dug from the same rock by the same
    # rig, so it comes off both budgets before any ore is loaded.  That is the
    # cost of ISRU, and it is the part the old flat $50/kg charge left out.
    ore_throughput_kg = max(0.0, throughput_cap_kg - isru_feed_kg)
    ore_mineable_kg   = max(0.0, mineable_kg - isru_feed_kg)
    if (config.model_isru_feed_budget and isru
            and _repair_depth < _EXACT_REPAIRS
            and (trial_payload * (target_ratio if beneficiate else 1.0)
                 + isru_feed_kg) > min(throughput_cap_kg, mineable_kg) + 1e-6):
        refit = _refit_to_feed_budget(trial_payload, isru_feed_kg,
                                      target_ratio if beneficiate else 1.0)
        if refit is not None and _exact(refit):
            return refit

    m_payload_demand = min(cascade["max_payload_kg"], ore_mineable_kg)
    if payload_cap_kg is not None and m_payload_demand > payload_cap_kg:
        m_payload_demand = payload_cap_kg
    volume_fits      = m_payload_demand <= volume_capacity_kg
    throughput_fits  = m_payload_demand <= ore_throughput_kg
    if beneficiate:
        m_payload = min(m_payload_demand, volume_capacity_kg)
    else:
        m_payload = min(m_payload_demand, volume_capacity_kg, ore_throughput_kg)
    if m_payload <= 0:
        return None
    if (config.reclose_volume_capped_hold and models_boiloff and not volume_fits
            and m_payload == volume_capacity_kg
            and _repair_depth < _EXACT_REPAIRS):
        reclosed = _solved_under(volume_capacity_kg)
        if reclosed is not None and not _exact(reclosed):
            reclosed = None
        if reclosed is not None and not key_only:
            # Still the hold that did not fit, whatever the ceiling made of it.
            reclosed["volume_fits"] = False
        if reclosed is not None:
            return reclosed

    # ── Beneficiation mass balance ───────────────────────────────────────────
    # Concentrate exactly as far as it pays, and no further.  Once the
    # concentrate reaches the purity bound, 100% of the best phase present, 
    # additional feed buys nothing: the delivered $/kg is already capped, while
    # the extra rock still costs dig time, energy, array mass and WACC.  A real
    # operator stops there, so the model does too.
    #
    #     ratio_to_saturate = best_phase / (bulk x recovery)
    #
    # then bounded by the safety cap, by what the rig can dig in the time
    # allowed, and by what the body can supply.  Where bulk value already
    # equals the best phase (a monomineralic body, pure ice, say) this
    # collapses to 1.0 and beneficiation correctly becomes a no-op.
    if beneficiate:
        feed_kg = min(m_payload * target_ratio, ore_throughput_kg, ore_mineable_kg)
        feed_kg = max(feed_kg, m_payload)          # never less feed than product
        concentration_ratio = feed_kg / m_payload if m_payload > 0 else 1.0
        throughput_fits = feed_kg <= ore_throughput_kg
    else:
        feed_kg = m_payload
        concentration_ratio = 1.0

    return_volume_m3 = m_payload / bulk_density_kg_per_L / 1000.0

    # Recompute the full cascade at the capped payload.  TPS, return-prop,
    # outbound-prop, launch all depend on m_payload, must be redone to
    # reflect the actual mission, not the rocket-eq theoretical max.
    r_ret           = cascade["r_ret"]
    r_out           = cascade["r_out"]
    # ── Settle volatile containment at the payload actually flown (v1.14.0) ──
    # The loop capped the payload by the body's mass and by rig throughput, but
    # the VOLUME cap above can cut it further, and the knapsack's water fraction
    # moves with the payload.  Settled here, before anything downstream reads
    # the structure fraction, for the same reason the power plant is settled
    # below: the mission that gets priced has to be the mission that gets flown.
    cargo_water_kg = 0.0
    # v1.25.0: the refinery's energy for the hold actually flown, off the same
    # knapsack call as the water, as in the loop.
    refine_wh, hold_water = _hold_refining(
        refinery, phases, m_payload, feed_kg, beneficiate,
        config.beneficiation_recovery)
    if config.model_water_liberation or (config.model_volatile_containment
                                         and containment_per_kg > 0):
        cargo_water_kg = (hold_water if hold_water is not None else
                          _cargo_water_kg(
                              asteroid_row, phases, m_payload, feed_kg,
                              beneficiate, config, ctx.cargo_ice_frac,
                          ))
    containment_frac = 0.0
    if config.model_volatile_containment and m_payload > 0:
        containment_frac = containment_per_kg * min(1.0, cargo_water_kg / m_payload)
    structure_frac_eff = structure_frac + containment_frac
    # v1.10.0: the return vehicle grows with what it carries; see
    # return_structure_frac_of_payload.  v1.14.0 adds the sealed shaded hold for
    # whatever fraction of that cargo is water, which is most of it on the
    # bodies this model likes.
    m_dry_return    = config.return_vehicle_dry_kg + structure_frac_eff * m_payload
    m_containment_kg = containment_frac * m_payload
    carried_ep_kg   = (ep_system_kg * ep_ret_share if separate_ep
                       else ep_system_kg if config.carry_ep_home else 0.0)
    m_tps           = tps_frac * (m_payload + m_dry_return + carried_ep_kg)
    # v1.11.0: the same two tankage scalars the solver used, read back rather
    # than re-derived.  k_ret = 1/(1 − t(R_ret−1)) inflates the post-burn mass
    # by the tank that flies home inside it; k_out does the same on the
    # outbound leg for the tank that is staged at the asteroid.  Both are 1.0
    # when model_tank_mass is off, which leaves this block identical to v1.10.1.
    k_ret_c         = float(cascade.get("k_ret", 1.0))
    k_out_c         = float(cascade.get("k_out", 1.0))
    m_after_return  = k_ret_c * (1.0 + tps_frac) * (
        m_payload * (1.0 + structure_frac_eff) + config.return_vehicle_dry_kg
        + carried_ep_kg)
    m_return_prop   = m_after_return * (r_ret - 1.0)
    m_tank_return   = tank_frac * m_return_prop

    def _downstream_of_hardware(hardware_kg: float):
        """Everything from the asteroid outwards, given the hardware delivered.

        Only the pieces that depend on `hardware_kg`, the payload, the return
        vehicle, its heat shield and its tank are all fixed by m_payload above.
        Factored out because it has to be evaluated TWICE: once to learn how
        much ISRU propellant the mission makes (which sets the dig time, which
        sets the power plant, which is itself hardware), and once more with the
        settled plant mass.  Two hand-written copies of this arithmetic drifting
        apart is precisely how a mass ends up in the rocket equation without a
        matching entry in the ledger.
        """
        # The return TANK is launched from Earth even under ISRU; you can make
        # propellant at an asteroid, not a pressure vessel, so it is inside
        # m_at_asteroid in both branches, and only the propellant drops out.
        at_asteroid = (hardware_kg + m_dry_return + m_tps + m_tank_return
                       + (0.0 if isru else m_return_prop))
        out_prop    = at_asteroid * k_out_c * (r_out - 1.0)
        tank_out    = tank_frac * out_prop
        return at_asteroid, out_prop, tank_out, at_asteroid + tank_out + out_prop

    # Settle the ISRU books at the payload actually flown, so the reported feed
    # and the dig time below describe the same mission the cost model prices.
    if isru:
        isru_prop_kg = m_return_prop
        isru_feed_kg = isru_prop_kg * isru_feed_per_kg_prop
        if config.model_isru_feed_budget:
            if (isru_feed_kg + feed_kg
                    > min(throughput_cap_kg, mineable_kg) + 1e-6):
                return _refit_to_feed_budget(m_payload, isru_feed_kg,
                                             feed_kg / m_payload)
        elif isru_feed_kg + feed_kg > throughput_cap_kg + 1e-6:
            return None
    isru_water_kg = isru_prop_kg * isru_water_per_kg_prop if isru else 0.0

    # ── Settle the power plant against the mission actually flown (v1.12.0) ──
    # The sizing loop caps the payload by the body's mass and by rig throughput
    # but not by return-capsule VOLUME, and it estimates the ISRU feed before
    # the final cascade fixes it.  Both are now known, so the plant is
    # re-derived here, and, critically, the cascade is rebuilt afterwards from
    # the result.
    #
    # Until v1.12.0 this ran ~60 lines further down, after `actual_cascade` had
    # already been built.  The array for baking CARGO water was therefore
    # priced in the ledger and never launched: `power_system_kg` came out
    # 0.8-2.7% above the figure inside `hardware_total_kg` on every row that
    # liberated any, and a raw mission to an icy body paid for an array it flew
    # none of.  The comment there claimed "the cascade already flew" it.  It
    # had not.  This is the same asymmetry as the free EP stage, pointing the
    # other way, a price with no mass rather than a mass with no price.
    mining_yr = mining_duration_yr(feed_kg + isru_feed_kg, config)
    processing_power_watts = 0.0
    if beneficiate or isru or config.model_raw_excavation_power:
        processing_power_watts = processing_power_w(
            feed_kg + isru_feed_kg, m_payload if beneficiate else 0.0,
            mining_yr, dig_wh, benef_wh,
        )
    water_kg = 0.0
    if config.model_water_liberation:
        # v1.14.0: `cargo_water_kg` was settled above, at this same payload and
        # feed, to size the containment.  Reused rather than recomputed: one
        # quantity, one expression, and one (expensive) knapsack call.
        water_kg = isru_water_kg + cargo_water_kg
    if water_kg > 0 and mining_yr > 0:
        processing_power_watts += (
            water_wh * water_kg / (mining_yr * 365.25 * 24.0)
        )
    refinery_power_watts = 0.0
    refinery_kg = 0.0
    if refine_wh > 0 and mining_yr > 0:
        refinery_power_watts = refine_wh / (mining_yr * 365.25 * 24.0)
        processing_power_watts += refinery_power_watts
        refinery_kg = refinery_plant_kg(m_payload, mining_yr, refinery_rate)
    # v1.32.0: the ISRU plant and its draw, at the propellant actually made.
    isru_process_power_watts = 0.0
    isru_plant_kg = 0.0
    if isru_process_wh_per_kg > 0 and isru_prop_kg > 0 and mining_yr > 0:
        isru_process_power_watts = (isru_process_wh_per_kg * isru_prop_kg
                                    / (mining_yr * 365.25 * 24.0))
        processing_power_watts += isru_process_power_watts
        isru_plant_kg = refinery_plant_kg(isru_prop_kg, mining_yr, isru_plant_rate)
    if processing_power_watts > 0:
        # The settled draw is the one that has to fit under the Pu-238 ceiling,
        # since the liberation term is a real addition to it.  Re-checked here
        # rather than trusted from the loop, because the loop sized against an
        # estimated payload and this is the payload actually flown.
        if power_source == "rtg" and processing_power_watts > config.rtg_max_power_w:
            if config.refit_rtg_ceiling:
                return _refit_to_plant_ceiling(
                    m_payload, processing_power_watts, mining_yr)
            return None
        power_system_kg = (processing_power_watts / plant_w_per_kg
                           if plant_w_per_kg > 0 else 0.0)
    else:
        power_system_kg = 0.0
    hardware_total_kg = (config.mining_hardware_kg + power_system_kg + ep_system_kg
                         + refinery_kg + isru_plant_kg)

    (m_at_asteroid, m_outbound_prop,
     m_tank_outbound, m_launch) = _downstream_of_hardware(hardware_total_kg)
    # The cascade solved the payload against the loop's hardware estimate.  If
    # settling the plant made the hardware HEAVIER, the launch stack has to be
    # rechecked against the vehicle; the closed-form guarantee only holds at
    # the mass it was solved for.
    # v1.29.0: `launch_capacity_rtol`.  A stack the repair solved AT capacity
    # must not be refused for the rounding of its own solve; at 0.0 this is
    # `m_launch > leo_cap` exactly, since `leo_cap * 1.0` is `leo_cap`.
    if m_launch > leo_cap * (1.0 + float(getattr(config, "launch_capacity_rtol", 0.0))):
        # v1.27.0.  Re-solve the payload against the hardware actually flown
        # and price the candidate again with that as its ceiling.  A lighter
        # payload never needs a heavier plant, so the second stack fits; the
        # depth limit is for the case where the dig clock moves enough to
        # break that, which then refuses exactly as before.
        if (getattr(config, "repair_settled_overshoot", False)
                and _repair_depth < max_repairs):
            refit = max_return_payload_kg(
                leo_capacity_kg = leo_cap,
                isp_s           = isp_s_val,
                dv_out_m_s      = dv_out_m_s,
                dv_ret_m_s      = dv_ret_eff,
                hardware_kg     = hardware_total_kg - carried_ep_kg,
                dry_return_kg   = config.return_vehicle_dry_kg + carried_ep_kg,
                tps_frac        = tps_frac,
                isru_return     = isru,
                structure_frac  = structure_frac_eff,
                tank_frac       = tank_frac,
            )
            cap = float(refit["max_payload_kg"]) if refit["viable"] else 0.0
            if 0.0 < cap < m_payload:
                return _evaluate_combo_at_ratio(
                    asteroid_row, vehicle, propellant, bulk_value_per_kg,
                    dv_out_arg, dv_ret_arg, ops_df, config,
                    best_phase_value_per_kg=best_phase_value_per_kg,
                    phases=phases, target_ratio=target_ratio,
                    beneficiate=beneficiate, markets=markets, aero=aero,
                    isru=isru, rendezvous_apsis=rendezvous_apsis,
                    power_mode=power_mode, ctx=ctx, market_mode=market_mode,
                    refinery=refinery, payload_cap_kg=cap * aim,
                    dv_capture_m_s=dv_capture_m_s,
                    tps_frac=tps_frac,
                    _repair_depth=_repair_depth + 1,
                    _damped_steps=_damped_steps + damped_here,
                    _resize_load=_resize_load,
                    _ep_layout=_ep_layout,
                    key_only=key_only,
                )
        return None

    if config.model_launch_liquid_volume:
        liquid_kg = m_outbound_prop + (0.0 if isru else m_return_prop)
        room_kg   = fairing_m3 * 1000.0 * float(propellant.get("density_kg_per_L") or 0.0)
        if 0.0 < room_kg < liquid_kg:
            # Both books are affine in payload at this hardware, and a lighter
            # payload never needs heavier hardware, so one step lands inside
            # and the rest of the depth limit is for the dig clock.
            if _repair_depth >= max_repairs:
                return None
            per_kg_after  = k_ret_c * (1.0 + tps_frac) * (1.0 + structure_frac_eff)
            per_kg_return = per_kg_after * (r_ret - 1.0)
            per_kg_out    = ((structure_frac_eff
                              + tps_frac * (1.0 + structure_frac_eff)
                              + tank_frac * per_kg_return
                              + (0.0 if isru else per_kg_return))
                             * k_out_c * (r_out - 1.0))
            per_kg_liquid = per_kg_out + (0.0 if isru else per_kg_return)
            cap = m_payload - (liquid_kg - room_kg) / per_kg_liquid
            return _solved_under(cap * (1.0 - 1e-9)) if cap > 0.0 else None

    if is_electric and config.size_ep_on_flown_load and ep_thrust_n > 0:
        # The stage's thrust is fixed; the fuel it has to burn is now known.
        ep_thrust_yr = (ep_thrust_required_n(m_outbound_prop + m_return_prop,
                                             isp_s_val, 1.0) / ep_thrust_n)

    actual_cascade = {
        "max_payload_kg":  m_payload,
        "viable":          True,
        "r_out":           r_out,
        "r_ret":           r_ret,
        "m_launch":        m_launch,
        "m_outbound_prop": m_outbound_prop,
        "m_return_prop":   m_return_prop,
        "m_at_asteroid":   m_at_asteroid,
        "m_tps":           m_tps,
        "m_dry_return":    m_dry_return,
        "m_tank_return":   m_tank_return,
        "m_tank_outbound": m_tank_outbound,
        # v1.25.0: the refinery plant, costed as mining hardware.
        "refinery_kg":     refinery_kg,
        # v1.32.0: the ISRU plant, costed the same way.
        "isru_plant_kg":   isru_plant_kg,
    }

    # ── Delivered $/kg, the best load assemblable from this rock ────────────
    # Not "go and fetch platinum": fill the hold with the most valuable phases
    # the target actually contains, in whatever ratio maximises the load.  The
    # two honest bounds fall out of the knapsack automatically; you cannot
    # load more of a phase than the processed feed contained (content), and
    # once the hold is pure best-phase there is nothing better to add (purity).
    if beneficiate and phases:
        mix = optimal_payload_mix(
            m_payload, feed_kg, phases, config.beneficiation_recovery,
        )
        delivered_value_per_kg = float(mix["usd_per_kg"])
        gross_value            = float(mix["value_usd"])
        payload_mix            = mix["mix_kg"]
        dominant_phase         = mix["dominant_phase"]
        dominant_frac          = float(mix["dominant_frac"])
    else:
        delivered_value_per_kg = bulk_value_per_kg
        gross_value            = m_payload * bulk_value_per_kg
        payload_mix            = {}
        dominant_phase         = None
        dominant_frac          = 0.0

    # A raw hold stays at the body's density, the rock it is.  A repair scales
    # the hold, which is exact while the mix keeps its shares.
    if config.model_cargo_volume and payload_mix and ctx.phase_density_kg_per_L:
        return_volume_m3 = sum(
            kg / ctx.phase_density_kg_per_L.get(name, bulk_density_kg_per_L)
            for name, kg in payload_mix.items()) / 1000.0
        bulk_density_kg_per_L = m_payload / return_volume_m3 / 1000.0
        if return_volume_m3 > usable_return_m3:
            if _repair_depth >= max_repairs:
                return None
            refit = _solved_under(
                m_payload * usable_return_m3 / return_volume_m3 * (1.0 - 1e-9))
            if refit is not None and not key_only:
                refit["volume_fits"] = False
            return refit

    # Time is charged on the FEED, not the product: the rig has to dig all
    # of it, and that stay time flows into ops cost and WACC.  ISRU feed counts,
    # propellant made on site is rock the same rig had to move.
    # (`mining_yr` was computed above, where the power plant was settled; it
    # depends only on the feed, which the cascade rebuild does not change.)

    # The launch-window wait was computed above the sizing loop (it depends
    # only on the target and the destination) because it is part of the stay,
    # and the stay is how long cryogenic propellant sits in the tank.
    stay_yr = mining_yr + window_wait_yr

    mission_duration_yr = asteroid_mission_duration_yr(
        dv_out_m_s, dv_ret_m_s, config, mining_yr=stay_yr,
    )
    # ── Low-thrust cruise (v1.7.0) ───────────────────────────────────────────
    # The Δv-linear cruise estimate is calibrated to chemical transfers.  An
    # electric stage thrusts for most of the trip instead, so its duration is
    # governed by burn time, not by an impulsive-transfer fit.
    if is_electric and ep_thrust_yr > 0:
        mission_duration_yr = max(mission_duration_yr, ep_thrust_yr + stay_yr)
    if mission_duration_yr > config.max_mission_duration_yr:
        return None                     # not a mission, a bequest

    # ── Bound-water liberation (v1.7.0) ──────────────────────────────────────
    # C/B/D-type "ice" is water locked into phyllosilicates.  Selling it as
    # water means baking it out at ~700 K first, and that energy was free
    # until now.  Charged on the water actually delivered, on top of the
    # mechanical-separation energy above.
    #
    # v1.10.0: and on the water turned into propellant, which is the same bake
    # for the same reason.  ISRU that pays no liberation energy is ISRU that
    # boils water out of rock for free.
    #
    # Both terms, and the array they size, were settled above, before the
    # cascade was rebuilt, so that the plant in the ledger is the plant in the
    # rocket equation.  `water_kg` is carried down here only to be reported.
    # ── PROGRAMME SCALE AND FLEET SIZE (v1.15.0) ─────────────────────────────
    # Everything above this line is the MASS CASCADE, and none of it depends on
    # how many missions the programme flies.  N enters this module in exactly
    # three places downstream: the cost model, market saturation and
    # reliability growth, and in none of the rocket equation, the fixed-point
    # power solve, the payload knapsack or the concentration sweep.
    #
    # That asymmetry is what makes programme size affordable to SEARCH rather
    # than merely to set: the expensive half of the mission is solved once, and
    # every rung of the fleet ladder is priced off the same cascade.  Running
    # the whole pipeline again at another N, which is how every
    # programme-scale figure in this project was produced, re-solves all of it
    # to change three numbers.
    #
    # See `programme_options` for the search's shape: a LADDER over fleet size
    # crossed with an EXHAUSTIVE enumeration of campaigns-per-ship.  v1.15.0
    # searched fleet size alone, on the argument that the optimum N is always a
    # whole multiple of the rig's trip life; v1.16.0 retires that argument,
    # because programme calendar time is a lever that pushes back inside a band.
    # v1.16.0.  How often the rig can start again, the dig, unless windows open
    # more slowly than it digs.  Derived once here because it depends on the
    # stay, which is a property of this candidate, and it is read by every rung
    # of the programme search below.
    cadence_yr       = campaign_cadence_yr(stay_yr, synodic_yr, config)
    rig_trips        = rig_trips_per_ship(ops_df, config, stay_yr, cadence_yr)
    trips_per_ship   = rig_trips[0] if rig_trips is not None else 0
    rig_calendar_cap = rig_trips[1] if rig_trips is not None else 0
    rig_trip_cap     = rig_trips[2] if rig_trips is not None else None

    # ── Market saturation (v1.7.0, programme-aware v1.14.0) ──────────────────
    # The saleable mix and its prices do not depend on the programme either, so
    # they are assembled once, outside the ladder.
    #
    # ⚠️  Built by iterating `sold` in its own insertion order, and accumulated
    # in that same order inside the loop below.  Floating-point addition is not
    # associative and every verification this project relies on is a
    # bit-identity check, so the ORDER of these terms is load-bearing, the same
    # trap documented at length in `optimal_payload_mix`.
    #
    # v1.21.0.  Two market models reach this block and they share everything
    # above the ladder.  `elasticity` is the v1.14.0 term unchanged, and its
    # gate is the same boolean it always was, which is what lets it reproduce
    # the v1.14.0 curve, which reproduced v1.14.0 to v1.20.0 exactly until
    # v1.21.1's residual ceiling moved the two raw cells.
    # `capacity_cap` holds price flat and clips quantity instead.  The other
    # two models (`single_mission`, `unbounded`) price nothing here at all.
    # v1.21.0.  Resolved by the CALLER on the hot path and derived here only
    # when this function is used on its own.  It is a per-RUN config value, and
    # asking for it per candidate cost ~47 s of a full beneficiated cell: 332
    # calls per evaluable row, ~216 M over a catalog, to re-derive one of four
    # answers.  Threaded exactly like `markets`, which is per-run for the same
    # reason.  Defect class 3, and it was introduced by this release rather
    # than found in it.
    if market_mode is None:
        market_mode = _market_mode(config)
    market_ready       = bool(mission_duration_yr > 0
                              and phases and markets is not None)
    saturation_applies = bool(market_ready and market_mode == "elasticity")
    capacity_applies   = bool(market_ready and market_mode == "capacity_cap")
    # v1.22.0.  Resolved once per candidate, next to the mode it belongs to and
    # for the same reason: it is a per-RUN config value, and the ladder below
    # asks the capacity branch for it ~40 times per candidate.  0.0 is the
    # v1.21.0 wall, and both the raw sale and the knapsack take it as "no
    # surplus tier", so the flag is expressed entirely as a number and neither
    # of them has to branch on a boolean.
    #
    # 🚨  CLAMPED TO [0, 1], AND THE UPPER HALF IS LOAD-BEARING RATHER THAN
    # TIDY.  The tiered walk identifies a phase's full-price tier as "the
    # first time this phase is reached", which is only the same question as
    # "the dearer of its two tiers" while the discount is at most full price.
    # Above 1.0 the sort puts the DISCOUNTED tier first, so it draws the
    # market allowance and the full-price remainder does not -- and the load
    # comes out worth more than the uncapped one, which inverts the invariant
    # check 7 exists to enforce.  Measured before this clamp: at 1.5 a load
    # worth 900,000 uncapped priced at 945,000 capped.
    #
    # `build_profitability_catalog` REFUSES an out-of-range value outright, so
    # in a normal run this clamp never fires; it is here because a harness can
    # reach this function without going through that check, and a silently
    # inverted invariant is the worst failure this module has.
    surplus_frac = (min(1.0, max(0.0, float(config.surplus_price_fraction)))
                    if config.sell_surplus_at_discount else 0.0)
    # v1.21.2: (kg, price, ceiling_kg_per_yr, market_key).  The key is what
    # lets every consumer below pool phases that sell into ONE market; see
    # `phase_market_key`.
    sale_terms: List[Tuple[float, float, float, str]] = []
    if saturation_applies or capacity_applies:
        # The mix actually sold: chosen by the optimiser when concentrating,
        # otherwise the body's own proportions.
        if beneficiate and payload_mix:
            sold = dict(payload_mix)
        else:
            frac_sum = sum(f for _n, f, _p in phases)
            sold = {n: m_payload * f / frac_sum for n, f, _p in phases} if frac_sum > 0 else {}
        for phase, kg in sold.items():
            price = next((p for n, _f, p in phases if n == phase), 0.0)
            sale_terms.append((kg, price, phase_market_kg(markets, phase),
                               phase_market_key(markets, phase)))

    # ── Mission reliability (v1.8.0) ─────────────────────────────────────────
    # The terms that do not move with programme size, hoisted for the same
    # reason.  Only `p_mining` grows with N.
    p_launch = p_cruise = p_first = rel_alpha = p_mature = 1.0
    if config.model_reliability:
        # v1.17.6: five Module 3 rows, resolved once per run rather than once
        # per candidate mission.  See `_ops_reliability_constants`.
        (p_launch, mtbf_yr, p_first,
         rel_alpha, p_mature) = _ops_reliability_constants(ops_df)
        p_cruise  = math.exp(-mission_duration_yr / mtbf_yr) if mtbf_yr > 0 else 1.0

    gross_base           = gross_value
    delivered_base       = delivered_value_per_kg

    # ── v1.17.2: the cost cascade's N-independent half, built ONCE ───────────
    # Every argument below is fixed for the whole ladder; `cadence_yr` included,
    # since it is derived from the stay and the synodic period well above this
    # closure.  Only `n_missions` and `missions_per_ship` move, so only the
    # tail is worth re-running.  `mission_cost_usd` is exactly these two calls
    # composed, and it stays the entry point for everyone else.
    plant_rated_per_w = ep_rated_per_w = 1.0
    if config.model_rated_array_cost and ep_w_per_kg > 0:
        ep_rated_per_w = base_w_per_kg / ep_w_per_kg
        if power_source == "solar":
            plant_rated_per_w = ep_rated_per_w * array_oversize_factor
    cost_prologue = _mission_cost_prologue(
        mass_cascade        = actual_cascade,
        vehicle             = vehicle,
        propellant          = propellant,
        ops_df              = ops_df,
        config              = config,
        mission_duration_yr = mission_duration_yr,
        processing_power_w  = processing_power_watts,
        stay_yr             = stay_yr,
        isru_return         = isru,
        ep_power_w          = ep_power_watts,
        power_source        = power_source,
        cadence_yr          = cadence_yr,
        rig_trips           = rig_trips,
        plant_rated_per_w   = plant_rated_per_w,
        ep_rated_per_w      = ep_rated_per_w,
    )
    # Per-candidate, because everything the saturation sum reads besides the
    # fleet belongs to this candidate.  See the read of it below.
    sat_by_fleet: Dict[int, Tuple[float, float, float]] = {}
    # v1.21.0's equivalent for `capacity_cap`, and it is keyed on (N, F) rather
    # than on F alone, because the accumulation window depends on both: the
    # fleet sets how often a delivery arrives and N sets how much of the
    # programme still carries the first delivery's longer wait.  N = F x W over
    # the ladder, so that is one key per rung and the memo buys nothing on its
    # own -- what keeps this cheap is the "does anything bind" test inside,
    # which answers most rungs in a few float comparisons.
    cap_by_programme: Dict[Tuple[int, int],
                          Tuple[float, float, float, float, float]] = {}
    # v1.43.0: the per-market pooling of `sale_terms` the "does anything
    # bind" test below reads.  Nothing in it depends on the rung, so it is
    # built once per solve rather than once per rung: the same additions in
    # the same order, so the same floats.  (kg pooled, ceiling kg/yr) per
    # market, in first-seen order.
    market_pool: Tuple[Tuple[float, float], ...] = ()
    if capacity_applies:
        agg: Dict[str, Tuple[float, float]] = {}
        for kg, _price, mkt, key in sale_terms:
            prev = agg.get(key)
            agg[key] = (kg + prev[0], mkt) if prev is not None else (kg, mkt)
        market_pool = tuple(agg.values())
    # v1.17.5: the same argument one function further in.  The rig shares and
    # the programme-calendar multipliers are a function of the campaigns one
    # rig flies and of the PROLOGUE, and the ladder crosses ~8 fleets with
    # `trips` ≤ 5 campaigns, so ~42 options ask `_mission_cost_tail` for at
    # most ten distinct answers to that block.  Per-candidate for the same
    # reason `sat_by_fleet` is: every other input to it lives in `cost_prologue`.
    rig_by_share: Dict[Tuple[int, bool, int, int], Tuple[float, ...]] = {}

    # ⚠️  v1.17.6: NO annotations on this signature.  It is a nested def, so its
    # annotations are evaluated every time the enclosing function runs, and
    # `Optional[int]` is a `typing` subscript: 331 ns against 95 ns for the
    # bare def, 10,741 times per 150-row sample.  Types: (int, int, int | None,
    # bool).
    def _price_programme(n_missions, fleet, per_ship=None, full=True,
                         incumbent=None):
        """Everything downstream of the cascade, for one programme size.

        Returns `(cost, total_cost, gross, saturation_mult, concurrent,
        p_success, p_mining, delivered_per_kg, clearing, unsold_kg)`.  Nothing
        here re-enters the rocket equation; it is one pass of straight-line
        arithmetic over a cascade that is already solved.

        The last two are v1.21.0's and are APPENDED rather than inserted:
        `_objective_key` reads indices 1 and 2 off this tuple positionally on
        every rung of the ladder.

        v1.17.1: `full=False` asks for the total alone and leaves `cost` None.
        The ladder below compares options on `total_cost` and nothing else, so
        it prices cheaply and re-prices the single winner in full, one extra
        call out of ~40, against a 40-key dict built and discarded on every one
        of the other 39.  `total_cost` is the same float either way; see the
        early return in `_mission_cost_tail`.

        v1.42.0: `incumbent` is the ladder's best key so far.  Under
        `capacity_cap`, a rung that cannot beat it at `rung_gross_ub` returns
        None before its capped sale is priced; see `prune_dominated_rungs`.
        """
        c = _mission_cost_tail(cost_prologue, n_missions, per_ship,
                               totals_only = not full, rig_cache = rig_by_share,
                               fleet_ships = fleet)
        if full:
            total_cost = c["total_cost"]
        else:
            total_cost, c = c, None
        g          = gross_base
        sat        = 1.0
        clearing   = 1.0
        unsold     = 0.0
        surplus_kg = 0.0
        delivered  = delivered_base
        # Revenue was certain.  It is not: the launch fails, the spacecraft dies
        # on the way, or the mining chain does not work when it arrives.  Costs
        # are charged in FULL, which is correct; you spend the money either
        # way.  v1.20.0's `charge_insurance` does not reach this term: a
        # premium replaced hardware rather than revenue, so there was no
        # double count here to begin with and none is created by removing it.
        # v1.42.0: priced here, before the market block, because the rung
        # bound reads it; it reads nothing that block writes, and `g` is
        # scaled by it where it always was, below.
        ps = 1.0
        pm = 1.0
        if config.model_reliability:
            # v1.9.0: the mining chain LEARNS, so p_mining is the fleet average
            # over the programme rather than the first-of-kind figure held flat.
            # Launch and cruise reliability deliberately do not grow; launch
            # vehicles are mature, and MTBF is a duration exposure rather than a
            # heritage question.
            pm = (_mining_reliability_cached(n_missions, p_first, rel_alpha,
                                             p_mature, fleet)
                  if config.model_reliability_growth else p_first)
            ps = max(0.0, min(1.0, p_launch * p_cruise * pm))
        # ── The rate is the PROGRAMME'S, not one mission's (v1.14.0) ─────────
        # This term's own config comment says it exists because "prices were
        # static at the point of sale, so a mission could return any quantity of
        # platinum at spot and the 'fly more missions' lever had no stopping
        # point."  Until v1.14.0 it did not achieve that:
        # `nre_amortization_missions` was read in four places and none of them
        # was here, so a 100-mission programme divided its NRE by 100, grew its
        # reliability, and sold 100 payloads at the price one payload commands.
        #
        # What is on the market at once is the FLEET: one rig serves
        # `trips_per_ship` missions back to back, so F rigs put F payloads in
        # flight concurrently.  v1.15.0 takes that count from the ladder rather
        # than re-deriving it from `missions_sharing_rig`, which is the same
        # number by construction, N = F × trips, and one derivation fewer.
        concurrent = 1.0
        if saturation_applies:
            concurrent = fleet
            # v1.17.2: this block reads `fleet` and nothing else the ladder
            # varies, `sale_terms`, `gross_base`, `m_payload` and the mission
            # duration are all fixed for the candidate, so it is a function of
            # F alone, and the ladder is the F ladder CROSSED WITH W.  It was
            # therefore being recomputed once per W: ~40 options over ~8
            # distinct fleets, so four out of five passes re-derived a sum they
            # had already made.  Memoised per candidate on the integer F.
            #
            # Bit-identical by construction rather than by rounding: the same
            # F re-runs the same `+=` over the same list in the same order, so
            # the cached float IS the float the loop would have produced.  That
            # matters here more than most places; this is the accumulation
            # v1.14.2 found to be load-bearing on the last ULP, which is why
            # the phase table must not be sorted at source.
            entry = sat_by_fleet.get(fleet)
            if entry is None:
                # v1.21.2: the RATE that moves a price is the market's total
                # throughput, not one phase's share of it.  Two phases selling
                # into one market depress it together, and asking the curve per
                # phase asked it twice about half the quantity each time, which
                # is a smaller haircut than the truth.  Pooled first, then each
                # phase's revenue is discounted at its MARKET's multiplier.
                pooled: Dict[str, float] = {}
                for kg, _price, _mkt, key in sale_terms:
                    pooled[key] = pooled.get(key, 0.0) + kg
                mult: Dict[str, float] = {}
                adj = 0.0
                for kg, price, mkt, key in sale_terms:
                    m_key = mult.get(key)
                    if m_key is None:
                        m_key = mult[key] = saturation_price_multiplier(
                            pooled[key] * concurrent / mission_duration_yr,
                            mkt,
                            config.demand_elasticity,
                        )
                    adj += kg * price * m_key
                entry = sat_by_fleet[fleet] = (
                    adj,
                    adj / gross_base if gross_base > 0 else sat,
                    adj / m_payload  if m_payload  > 0 else 0.0,
                )
            g, sat, delivered = entry
        elif capacity_applies:
            # ── v1.21.0.  CONSTANT PRICE, BOUNDED QUANTITY ──────────────────
            # Every kilogram inside the ceiling fetches exactly what the
            # mineral catalog quotes, so `saturation_multiplier` stays 1.0
            # here: no price moved for the market's own customers.  What the
            # programme loses is what it cannot place at that price, reported
            # separately as `market_clearing_fraction`, `unsold_payload_kg` and
            # `surplus_payload_kg` so no column has two meanings.
            #
            # v1.22.0: what happens past the ceiling is `surplus_frac`.  At 0.0
            # the surplus fetches nothing and this is v1.21.0's wall; above it
            # the surplus sells at that fraction of full price, which still
            # bounds the ladder -- the marginal kilogram past the wall is worth
            # strictly less than the one before it, so another ship still adds
            # its whole cost against a falling marginal revenue.
            #
            # This is what bounds the ladder.  A bigger fleet delivers more
            # often, so each delivery gets a shorter accumulation window; past
            # the point where the ceilings bind, another ship adds its full
            # cost and only part of its revenue, and the objective turns over
            # on its own instead of running to `max_fleet_ships`.
            concurrent = fleet
            ckey  = (n_missions, fleet)
            entry = cap_by_programme.get(ckey)
            if entry is None:
                if config.model_market_wave_clock:
                    waves = per_ship or math.ceil(n_missions / fleet)
                    window = ((mission_duration_yr + (waves - 1) * cadence_yr)
                              / n_missions)
                else:
                    window = _delivery_window_yr(
                        n_missions, fleet, mission_duration_yr, cadence_yr)
                # The fast path, and it is the common one at small fleets.  If
                # no commodity reaches its ceiling then the load sells whole
                # and the optimiser would only rediscover `gross_base`.  Same
                # shape as v1.14.1's pre-filter: prove nothing binds in a few
                # float comparisons rather than paying to be told.
                # v1.21.2: pooled, for the same reason the sale is.  Testing
                # per phase let a load slip through this fast path while the
                # SHARED silicates allowance was already over, and the fast
                # path returns `gross_base`, i.e. no ceiling at all.  The
                # pooling is `market_pool`, built once per solve above.
                binds = False
                for kg, mkt in market_pool:
                    if kg > mkt * window:
                        binds = True
                        break
                if not binds:
                    entry = (gross_base, 1.0, 0.0, delivered_base, 0.0)
                # v1.42.0: a rung that cannot beat the ladder's best even at
                # the ceiling is not sold.  `_objective_key` never falls as
                # gross rises at a fixed cost, no capped sale below exceeds
                # `rung_gross_ub` (`_rung_gross_ceiling`), and `ps` is 1.0
                # exactly when reliability is off, so this rung's key is at
                # most `incumbent` and the ladder would have passed it over.
                # Tested only once a ceiling binds: the sale it skips is the
                # dear one, and a rung that takes the fast path above pays
                # nothing for the test.
                elif (incumbent is not None
                      and _objective_key(rung_gross_ub * ps - total_cost,
                                         rung_gross_ub * ps, total_cost,
                                         config, on_profit) <= incumbent):
                    return None
                elif (beneficiate and payload_mix
                      and not config.price_engineered_hold):
                    # RESHAPE.  Concentrating means the hold's contents are
                    # chosen, so a load that caps out on one phase re-fills the
                    # freed space with the next most valuable one instead of
                    # flying the excess unsold.  The ceilings go INTO the
                    # knapsack, where they are per-item upper bounds and greedy
                    # stays exact; see `optimal_payload_mix`.
                    # v1.21.2: one entry per MARKET rather than per phase, so
                    # `silicates` and the composition residual draw on one
                    # allowance instead of two.  A fresh dict per call because
                    # the walk consumes it.
                    caps_by_market: Dict[str, float] = {}
                    cap_keys: Dict[str, str] = {}
                    for nm, _f, _p in phases:
                        k = phase_market_key(markets, nm)
                        cap_keys[nm] = k
                        if k not in caps_by_market:
                            caps_by_market[k] = phase_market_kg(markets, nm) * window
                    capped = optimal_payload_mix(
                        m_payload, feed_kg, phases,
                        config.beneficiation_recovery,
                        caps=caps_by_market, cap_keys=cap_keys,
                        surplus_price_frac=surplus_frac,
                    )
                    cvalue = float(capped["value_usd"])
                    # Measured against the UNCAPPED load, not against the hold.
                    # `m_payload - loaded` would also count capacity the feed
                    # could never have filled, which is a poor rock rather than
                    # a full market, and the fast path above reports 0.0 for
                    # exactly that case.  One meaning per column: mass lost to
                    # the CEILINGS.
                    loaded_free = sum(payload_mix.values())
                    entry  = (
                        cvalue,
                        cvalue / gross_base if gross_base > 0 else 1.0,
                        max(0.0, loaded_free - float(capped.get("loaded_kg", 0.0))),
                        cvalue / m_payload if m_payload > 0 else 0.0,
                        float(capped.get("surplus_kg", 0.0)),
                    )
                else:
                    # RAW ore cannot be reshaped: the cargo is the body's own
                    # composition, so whatever is past a ceiling simply does not
                    # sell.  The hold still flies and is still paid for, which
                    # is why this is the branch that punishes scale hardest.
                    # `price_engineered_hold` fixes a concentrated hold the same way.
                    cvalue, cunsold, csurplus = _capped_sale_value(
                        sale_terms, window, surplus_frac)
                    entry = (
                        cvalue,
                        cvalue / gross_base if gross_base > 0 else 1.0,
                        cunsold,
                        cvalue / m_payload if m_payload > 0 else 0.0,
                        csurplus,
                    )
                cap_by_programme[ckey] = entry
            g, clearing, unsold, delivered, surplus_kg = entry
        # Revenue was certain.  It is not; see where `ps` is priced, above.
        if config.model_reliability:
            g *= ps
        # v1.21.0 appends rather than inserts: `_objective_key` reads indices
        # 1 and 2 off this tuple positionally, and the ladder compares on them.
        # v1.22.0 appends `surplus_kg` for the same reason, at index 10.
        return (c, total_cost, g, sat, concurrent, ps, pm, delivered,
                clearing, unsold, surplus_kg)

    # v1.17.1: the ladder prices on totals and the winner is rebuilt in full
    # once, below.  `single` is the common case, the search off, one option, 
    # and it skips the rebuild entirely by pricing in full straight away.
    programmes, fleet_ladder = _programme_ladder_cached(
        rig_trips, config, market_mode)
    max_n = math.inf
    if config.model_body_resource_budget:
        body_kg = float(asteroid_row.get("estimated_mass_kg"))
        max_n = body_kg / (feed_kg + isru_feed_kg)
        over = sorted({p[0] for p in programmes if p[0] > max_n})
        if over and _resize_load:
            # A rung the body cannot feed at this load may fit a smaller one, so
            # this load and a spread of those compete on the objective.  None of
            # them searches further, which keeps this to one level.
            loads = [_refit_to_feed_budget(
                         m_payload, isru_feed_kg,
                         target_ratio if beneficiate else 1.0,
                         body_kg / n * (1.0 - 1e-9), False)
                     for n in over[::max(1, len(over) // _LOAD_RESIZE_TRIES)]]
            return max(
                [_solved_again(payload_cap_kg, _repair_depth, _relax, False)]
                + loads,
                key=lambda res: _firm_key(res, config, _repair_depth),
            )
        programmes = [p for p in programmes if p[0] == 1 or p[0] <= max_n]
        if not programmes:
            return None
    single       = len(programmes) == 1
    # v1.42.0: the ceiling every rung of a searched capacity-capped ladder is
    # held to; see `_rung_gross_ceiling`.  Priced whether or not the bound is
    # on, so `verify.py` check 8 can audit the ladder that skips nothing.
    rung_gross_ub = 0.0
    rung_bound    = False
    if capacity_applies and not single:
        rung_gross_ub = _rung_gross_ceiling(
            gross_base, m_payload, sale_terms, payload_mix, phases,
            bool(beneficiate and payload_mix and not config.price_engineered_hold))
        rung_bound = bool(getattr(config, "prune_dominated_rungs", True))
    # v1.17.6: the ranking objective is a config field, so it is resolved once
    # here rather than re-read on every rung below.  See `_objective_key`.
    on_profit    = _selects_on_profit(config.selection_objective)
    # ── Opt-in Rust programme ladder (PROTOTYPE; see `_ES_LADDER`) ──────────
    # Rust walks the same rungs and returns the same CHOICE (best_n, best_f,
    # best_w, priced_count); the winner is then re-priced in full below by
    # `_price_programme`, exactly as the Python ladder's winner always is, so
    # every number in the row is still Python's.  Kind 0 = run the ladder
    # below as always.
    _rl = None
    if _ES_LADDER is not None and not single:
        _rl = _ES_LADDER.run(
            prologue=cost_prologue, programmes=list(programmes),
            gross_base=gross_base, rung_gross_ub=rung_gross_ub, max_n=max_n,
            mission_duration_yr=mission_duration_yr, cadence_yr=cadence_yr,
            p_launch=p_launch, p_cruise=p_cruise, p_first=p_first,
            model_reliability=config.model_reliability,
            model_reliability_growth=config.model_reliability_growth,
            saturation_applies=saturation_applies,
            capacity_applies=capacity_applies,
            model_market_wave_clock=config.model_market_wave_clock,
            rung_bound=rung_bound, on_profit=on_profit,
            n_floor=max(1, int(config.nre_amortization_missions)),
            market_pool=market_pool,
            # the tail's own arguments: cadence, wacc and lc_rate are fields
            # 36, 31 and 10 of the prologue it unpacks
            calendar=lambda m: _calendar_multipliers_cached(
                m, cost_prologue[36], cost_prologue[31]),
            learning=lambda n: _learning_curve_cached(n, cost_prologue[10]),
            mining_rel=lambda n, f: _mining_reliability_cached(
                n, p_first, rel_alpha, p_mature, f),
            # what that lambda closes over, so Rust can remember its answers
            # across ladders (pure function of these; see ladder.rs)
            rel_alpha=rel_alpha, p_mature=p_mature,
            price=lambda n, f, w: _price_programme(n, f, w, full=False),
            refine=lambda f: _fleet_refinement_cached(f, fleet_ladder),
            fleet_ladder=fleet_ladder,
            rung_hook=_ES_LADDER_HOOK,
            # calc 1.49.2: what a capped rung's sale reads, so a hold that is
            # not engineered (`price_engineered_hold`, the default) is sold in
            # Rust by spacevalue's own `capped_sale_value` rather than by
            # calling `_price_programme` back.  An engineered hold still is.
            sale_terms=sale_terms, surplus_frac=surplus_frac,
            engineered=bool(beneficiate and payload_mix
                            and not config.price_engineered_hold),
            sale_hook=_ES_SALE_HOOK,
        )
    if _rl is not None and _rl[0] not in (0, 2):
        # a stale or mismatched build: never read an unknown answer
        raise RuntimeError("es_core.ProgrammeLadder returned kind %r" % (_rl[0],))
    if _rl is not None and _rl[0] == 2:
        best_n, best_f, best_w, priced_count = _rl[1][:4]
        best_priced = (None,)       # re-priced in full below, as always
        # calc 1.49.2: a winning rung the Rust ladder SOLD itself (a capped
        # sale, M1) was never seen by `cap_by_programme`, which Python's own
        # ladder fills as it sells; the re-price below would sell it again.
        # So its entry goes in as `_price_programme` builds one from
        # `_capped_sale_value`'s answer, and the re-price reads it as it
        # would have after a Python ladder.
        if _rl[1][6] is not None:
            cvalue, cunsold, csurplus = _rl[1][6]
            cap_by_programme[(best_n, best_f)] = (
                cvalue,
                cvalue / gross_base if gross_base > 0 else 1.0,
                cunsold,
                cvalue / m_payload if m_payload > 0 else 0.0,
                csurplus,
            )
    else:
        best_n, best_f, best_w = programmes[0]
        best_priced  = _price_programme(best_n, best_f, best_w,
                                        full=single and not key_only)
        best_pkey    = _objective_key(
            best_priced[2] - best_priced[1],
            best_priced[2], best_priced[1], config, on_profit)
        priced_count = 1

        for n_missions, fleet, per_ship in programmes[1:]:
            cand = _price_programme(n_missions, fleet, per_ship, full=False,
                                    incumbent=best_pkey if rung_bound else None)
            # Counted whether or not it was skipped: `programme_options_priced`
            # reports the options the ladder considered, as it always has.
            priced_count += 1
            if cand is None:
                continue
            key = _objective_key(cand[2] - cand[1], cand[2], cand[1], config, on_profit)
            if key > best_pkey:
                best_pkey, best_priced = key, cand
                best_n, best_f, best_w = n_missions, fleet, per_ship

        # One refinement pass around the coarse winner, on the same geometric
        # spacing plus both integer neighbours; see `fleet_refinement`.  Skipped
        # entirely when the programme is not being searched, which is the default
        # and the path every committed figure was measured on.
        #
        # v1.16.0: refined at the winner's OWN campaigns-per-ship.  W is enumerated
        # exhaustively, so it needs no refinement of its own, but it does need to
        # be held fixed while F moves, because N = F × W and refining F against some
        # other W would price a programme the search never proposed.
        if len(programmes) > 1:
            n_floor = max(1, int(config.nre_amortization_missions))
            for fleet in _fleet_refinement_cached(best_f, fleet_ladder):
                n_missions = fleet * best_w
                if n_missions < n_floor or n_missions > max_n:
                    continue
                cand = _price_programme(n_missions, fleet, best_w, full=False,
                                        incumbent=best_pkey if rung_bound else None)
                priced_count += 1
                if cand is None:
                    continue
                key = _objective_key(cand[2] - cand[1], cand[2], cand[1], config, on_profit)
                if key > best_pkey:
                    best_pkey, best_priced = key, cand
                    best_n, best_f = n_missions, fleet

    # calc 1.49.1, `key_only`: the search needs this candidate's total and
    # gross and nothing else, so the winning programme is priced on its total
    # alone (`full=False`, the float the ladder already compares on) and the
    # dict below is never built.  Either ladder has priced the winner already:
    # the Python one in `best_priced`, the Rust one in its answer, which
    # carries the winning rung's total and gross (`ladder.rs`), so no rung is
    # priced twice.  Nothing between here and the dict can refuse it.
    if key_only:
        if len(best_priced) == 1:
            k_total, k_gross = _rl[1][4], _rl[1][5]
        else:
            k_total, k_gross = best_priced[1], best_priced[2]
        if _KEY_ONLY_AUDIT:
            _audit_key_totals(_price_programme(best_n, best_f, best_w, full=True),
                              k_total, k_gross)
        return _cand_key(k_gross - k_total, k_gross, k_total, _repair_depth,
                         _damped_steps + damped_here, m_payload,
                         target_ratio, beneficiate)

    # The winning programme is the only one whose full cost breakdown is
    # reported, so it is the only one that has to be built.  Re-priced rather
    # than cached because the ladder above carried floats: same arguments, same
    # deterministic arithmetic, same dict the old code returned.
    if best_priced[0] is None:
        best_priced = _price_programme(best_n, best_f, best_w, full=True)

    # `_total_cost` is the same float as `cost["total_cost"]` on the full path;
    # the expressions below keep reading the dict so nothing downstream moved.
    (cost, _total_cost, gross_value, saturation_mult, concurrent_missions,
     p_success, p_mining, delivered_value_per_kg,
     market_clearing, unsold_payload_kg, surplus_payload_kg) = best_priced

    profit               = gross_value - cost["total_cost"]
    roi                  = profit / cost["total_cost"] if cost["total_cost"] > 0 else np.nan
    usd_per_kg_cost      = cost["total_cost"] / m_payload if m_payload > 0 else np.nan

    arch = delivery_architecture(config.delivery_destination)
    return {
        "vehicle":              vehicle["name"],
        "propellant":           propellant["name"],
        "delivery_destination": config.delivery_destination,
        # v1.21.0.  Stamped for exactly the reason `delivery_destination` and
        # `pipeline_version` are: it identifies the run.  Four market models
        # give the same code four different answers -- 20% to 49% apart on the
        # sampled cislunar cells -- so a `pipeline_version` alone no longer
        # says what produced a catalog, and an archived CSV that cannot say
        # which model priced it cannot be compared with anything.
        #
        # NOT provenance, so `verify.py` does not strip it before hashing:
        # `catalog_date` and `pipeline_version` are stripped because they move
        # without the model moving, and this is the opposite -- it moves only
        # when the model does, and two runs that differ in it SHOULD differ.
        "market_model":         market_mode,
        "delivery_arch":        arch["label"],
        "returns_to_earth":     arch["returns_to_earth"],
        "flies_tps":            tps_frac > 0.0,
        # calc 1.47.0: the heat shield per kg returned this mission flew,
        # scaled by its entry speed (General_Research rc-134).
        "tps_frac":             tps_frac,
        # ── Per-asteroid architecture choices (v1.10.0) ─────────────────────
        "aerocapture_return":   bool(aero),
        "isru_return":          bool(isru),
        "isru_propellant_kg":   isru_prop_kg,
        "isru_feed_kg":         isru_feed_kg,
        "rendezvous_apsis":     rendezvous_apsis,
        "dv_out_m_s":           dv_out_m_s,
        "dv_ret_m_s":           dv_ret_m_s,
        "isp_s":                float(propellant["isp_vac_s"]),
        "dv_penalty_factor":    dv_penalty,
        "mission_duration_yr":  mission_duration_yr,
        "mining_duration_yr":   mining_yr,
        "max_payload_kg":       m_payload,
        "throughput_cap_kg":    throughput_cap_kg,
        "throughput_fits":      throughput_fits,
        # ── Beneficiation (v1.5.0) ──────────────────────────────────────────
        "beneficiation":            beneficiate,
        "feed_processed_kg":        feed_kg,
        "concentration_ratio":      concentration_ratio,
        "delivered_value_usd_per_kg": delivered_value_per_kg,
        "best_phase_usd_per_kg":    best_phase_value_per_kg,
        # What the optimiser actually chose to load
        "payload_dominant_phase":   dominant_phase,
        "payload_dominant_frac":    dominant_frac,
        # The mix DICT, formatted into the column's text only for the winner,
        # by `evaluate_asteroid` (`_format_payload_mix`): every losing
        # candidate built and threw away a ~6 us string.  Nothing reads this
        # key before then.
        "payload_mix":              payload_mix,
        # True when the concentrate is at the purity ceiling, i.e. grade, not
        # processing capacity, is what limits the delivered value.  Compared
        # against the delivered figure itself (with a relative tolerance)
        # rather than re-deriving it, so a feed clipped by throughput or by
        # the body's own mass reports honestly as NOT saturated.
        "purity_bound_binds":       bool(
            beneficiate
            and best_phase_value_per_kg > 0
            and delivered_value_per_kg >= best_phase_value_per_kg * (1.0 - 1e-9)
        ),
        # ── v1.7.0 modelling completeness ──────────────────────────────────
        "is_electric":              is_electric,
        "ep_power_w":               ep_power_watts,
        "ep_system_kg":             ep_system_kg,
        # calc 1.47.0: the part of it that flies home (rc-246); with one
        # shared stage, all of it under `carry_ep_home` and none otherwise.
        "ep_return_unit_kg":        carried_ep_kg,
        "ep_thrust_yr":             ep_thrust_yr,
        # ── v1.12.0 device-level sizing ────────────────────────────────────
        "ep_thrust_n":              ep_thrust_n,
        "thruster_kg_per_n":        thruster_kg_per_n,
        "thruster_kg":              ep_thrust_n * thruster_kg_per_n,
        "thruster_efficiency":      eff_used if is_electric else float("nan"),
        "thrust_scaling":           propellant.get("thrust_scaling"),
        "synodic_period_yr":        synodic_yr,
        "launch_window_wait_yr":    window_wait_yr,
        "water_liberated_kg":       water_kg,
        "saturation_multiplier":    saturation_mult,
        # v1.21.0.  Two columns rather than overloading the one above, because
        # a price multiplier and a quantity clip are different claims and a
        # column that means one thing in one market model and another thing in
        # the next is the ambiguity this project keeps paying for.
        #   saturation_multiplier    a PRICE multiplier; 1.0 unless the market
        #                            model is `elasticity`
        #   market_clearing_fraction share of the assembled load's gross value
        #                            that cleared the ceilings; 1.0 unless the
        #                            model is `capacity_cap` and one bound
        #   unsold_payload_kg        payload mass that earned NOTHING because
        #                            a ceiling refused it: ore flown past one
        #                            when raw, load the knapsack could not
        #                            place under them when beneficiated.  NOT
        #                            hold space a poor feed failed to fill,
        #                            which is 0.0 here and has always been the
        #                            knapsack's own behaviour
        #   surplus_payload_kg       v1.22.0.  Payload mass sold PAST a ceiling
        #                            at `surplus_price_fraction` of full price.
        #                            Two columns rather than one because they
        #                            are two events, and a single "mass over
        #                            the ceiling" column would have changed
        #                            meaning under `sell_surplus_at_discount`
        #                            without changing its name.  Under the
        #                            v1.22.0 default this is where the mass
        #                            goes and `unsold_payload_kg` is 0.0; set
        #                            the flag False and they swap over
        "market_clearing_fraction": market_clearing,
        "unsold_payload_kg":        unsold_payload_kg,
        "surplus_payload_kg":       surplus_payload_kg,
        "p_success":                p_success,
        "p_mining":                 p_mining if config.model_reliability else 1.0,
        "boiloff_factor":           boiloff_factor,
        "dv_ret_effective_m_s":     dv_ret_eff,
        # v1.15.0: read back out of the winning programme rather than
        # re-derived from the config, which would report the curve for a
        # programme size the mission was not priced at the moment N is searched.
        "learning_curve_factor":    cost["learning_curve_factor"],
        "processing_power_w":       processing_power_watts,
        "power_system_kg":          power_system_kg,
        # v1.25.0: the refinery.  Its plant is part of `hardware_total_kg`
        # and of the rig's cost; its draw is part of `processing_power_w`
        # and so of `power_system_kg`.  Reported apart so neither is hidden.
        "refinery_kg":              refinery_kg,
        "refinery_power_w":         refinery_power_watts,
        # v1.32.0: the ISRU plant and its draw, reported apart the same way:
        # the plant is in `hardware_total_kg` and the rig's cost, the draw in
        # `processing_power_w`.  Both 0.0 unless the propellant is processed.
        "isru_plant_kg":            isru_plant_kg,
        "isru_processing_power_w":  isru_process_power_watts,
        # v1.27.0: how many times the settle-up re-solved this payload because
        # the settled stack overshot the vehicle; 0 for a mission that fit.
        # See `repair_settled_overshoot`.
        "settle_repairs":           _repair_depth,
        # v1.28.0: how many times the sizing loop stepped back because a pass
        # overshot, counting any repair's re-solves; 0 for a mission whose
        # every pass closed.  See `damp_sizing_loop`.
        "sizing_damped":            _damped_steps + damped_here,
        "power_w_per_kg_at_target":  plant_w_per_kg,
        "power_source":             power_source,
        "hardware_total_kg":        hardware_total_kg,
        # ── v1.14.0 eclipse / night-side power ─────────────────────────────
        # `power_w_per_kg_at_target` above is now the EFFECTIVE figure (array
        # oversize and night storage folded in); the bare 1/r² rating is kept
        # beside it so the size of the penalty is legible per row rather than
        # having to be reverse-engineered from two constants.
        "solar_w_per_kg_bare":      w_per_kg,
        "array_oversize_factor":    array_oversize_factor,
        "dark_period_h":            dark_h,
        "dark_period_clamped":      dark_clamped,
        "rotation_period_h":        asteroid_row.get("rotation_period_h"),
        # ── v1.14.0 volatile cargo containment ─────────────────────────────
        "cargo_water_kg":           cargo_water_kg,
        "containment_frac":         containment_frac,
        "m_containment_kg":         m_containment_kg,
        # ── v1.14.0 programme-aware market saturation ──────────────────────
        # Kept with its exact v1.14.0 semantics: 1.0 whenever the saturation
        # term is switched off, so that a gated-off build still reproduces
        # that release byte for byte.  `fleet_ships` below is the unconditional
        # count and is the one to read.
        "concurrent_missions":      concurrent_missions,
        # ── v1.15.0 programme scale and fleet size ─────────────────────────
        # `programme_missions` is N and `fleet_ships` is F, and the invariant
        # between them is N = F × trips_per_ship whenever the search is on.
        # With it off, N is whatever the config said and F is the fleet that
        # size implies, the two columns still describe the same programme,
        # they are just not being chosen.
        "programme_missions":       float(best_n),
        "fleet_ships":              float(best_f),
        "trips_per_ship":           float(trips_per_ship),
        "rig_trips_calendar_cap":   float(rig_calendar_cap),
        # True where the CYCLE bound is what retires the rig rather than the
        # calendar one.  Worth reporting per row rather than assuming: the two
        # bounds swap over at a stay of life/trips (3 yr at 15 yr and 5 trips),
        # so a long-stay mission is still calendar-limited and reads False here.
        "rig_trip_limit_binds":     bool(
            rig_trip_cap is not None and trips_per_ship == rig_trip_cap
            and rig_trip_cap < rig_calendar_cap),
        # How many rungs of the fleet ladder this mission actually paid for.
        # 1 means the programme was set, not searched.
        "programme_options_priced": float(priced_count),
        # ── v1.16.0 programme calendar time ────────────────────────────────
        # `missions_per_ship` is W, the second dimension of the programme
        # search, and the invariant is N = F × W wherever the search is on.
        # It is NOT `trips_per_ship`: trips is what the rig could do, W is what
        # the programme chose to ask of it, and the gap between them is the
        # calendar charge declining to use up the machine.
        "missions_per_ship":        cost["missions_sharing_rig"],
        "campaign_cadence_yr":      cost["campaign_cadence_yr"],
        # Cadence is the DIG unless windows open more slowly than the rig digs,
        # in which case it is the synodic period.  True where the window binds,
        # which is where a programme to this body is paced by orbital mechanics
        # rather than by mining rate.
        "cadence_window_bound":     bool(
            config.model_launch_windows
            and cost["campaign_cadence_yr"] > stay_yr + 1e-12),
        "programme_span_yr":        cost["programme_span_yr"],
        # 1.0 means no calendar charge was levied; either W = 1, or the term
        # is switched off.  This is the multiplier on the AMORTISED up-front
        # lines only (bus NRE, autonomy NRE, rig), not on mission cost.
        "programme_calendar_multiplier": cost["programme_calendar_multiplier"],
        # ── v1.11.0 storage and refuelling ─────────────────────────────────
        "tank_mass_frac":           tank_frac,
        "m_tank_return_kg":         float(actual_cascade.get("m_tank_return", 0.0)),
        "m_tank_outbound_kg":       float(actual_cascade.get("m_tank_outbound", 0.0)),
        "propellant_storage_class": propellant.get("storage_class"),
        "tanker_flights":           cost.get("tanker_flights", 0.0),
        "tanker_cost_usd":          cost.get("tanker_cost", 0.0),
        "isru_feed_material":       propellant.get("isru_feed_material"),
        "return_bulk_density_kg_per_L": bulk_density_kg_per_L,
        "return_volume_m3":     return_volume_m3,
        "fairing_volume_m3":    fairing_m3,
        "volume_fits":          volume_fits,
        "m_dry_return_kg":      m_dry_return,
        "m_launch_kg":          m_launch,
        "m_outbound_prop_kg":   m_outbound_prop,
        "m_return_prop_kg":     m_return_prop,
        "m_at_asteroid_kg":     m_at_asteroid,
        "bulk_value_usd_per_kg": bulk_value_per_kg,
        "gross_value_usd":      gross_value,
        "total_cost_usd":       cost["total_cost"],
        "profit_usd":           profit,
        "roi":                  roi,
        "usd_per_kg_cost":      usd_per_kg_cost,
        # Cost breakdown, per-line items
        "launch_cost_usd":           cost["launch_cost"],
        "outbound_prop_cost_usd":    cost["outbound_prop_cost"],
        "return_prop_cost_usd":      cost["return_prop_cost"],
        "hardware_cost_usd":         cost["hardware_cost"],
        "mining_rig_cost_usd":       cost["mining_rig_cost"],   # amortised
        "capsule_cost_usd":          cost["capsule_cost"],      # per mission
        "power_system_cost_usd":     cost["power_system_cost"],
        "ep_system_cost_usd":        cost["ep_system_cost"],
        "tank_cost_usd":             cost["tank_cost"],
        "rig_terminal_value_usd":    cost["rig_terminal_value"],
        "missions_sharing_rig":      cost["missions_sharing_rig"],
        "ops_cost_usd":              cost["ops_cost"],
        "tps_mass_kg":               cost["tps_mass_kg"],
        "heat_shield_cost_usd":      cost["heat_shield_cost"],
        "recovery_cost_usd":         cost["recovery_cost"],
        "liability_cost_usd":        cost["liability_cost"],
        "licensing_cost_usd":        cost["licensing_cost"],
        "launch_insurance_cost_usd": cost["launch_insurance_cost"],
        "nre_cost_usd":              cost["nre_cost"],
        "autonomy_nre_cost_usd":     cost["autonomy_nre_cost"],
        "contingency_cost_usd":      cost["contingency_cost"],
        # Time-bucketed cost components (post-contingency, pre-WACC)
        "upfront_cost_usd":          cost["upfront_cost"],
        "ongoing_cost_usd":          cost["ongoing_cost"],
        "end_of_mission_cost_usd":   cost["end_of_mission_cost"],
        "wacc_multiplier_upfront":   cost["wacc_multiplier_upfront"],
        "wacc_multiplier_ongoing":   cost["wacc_multiplier_ongoing"],
        "wacc_multiplier":           cost["wacc_multiplier"],   # weighted avg
    }


# ── The candidate key (calc 1.49.1, M0 of rust/es_core/RATIO_SEARCH.md) ─────
# The search compares candidates on six fields and reads nothing else of them
# until the asteroid's winner is known: `selection_key`'s three, the two
# `evaluate_combo` tracks its unrepaired and undamped winners by, and the
# payload `verify.py` check 8 holds to its ceiling.  So the search runs on
# those alone and the winner is evaluated in full once, and every byte of the
# row is still the full path's.  A dict, so every reader of a result (and
# check 8's wrapper of `evaluate_combo`) reads a key unchanged.
_CAND_KEY_FIELDS = ("profit_usd", "gross_value_usd", "total_cost_usd",
                    "settle_repairs", "sizing_damped", "max_payload_kg")

# Read at call time.  A measurement switch for the A/B harness and the gate,
# never a fallback: nothing sets it during a run.
_KEY_ONLY_SEARCH = True
# The gate's audit: every key-only candidate is also priced in full and its
# total and gross held to the key's, bit for bit (`_audit_key_totals`).
_KEY_ONLY_AUDIT = False
# Counted by the self-check and the audit.  `_KEY_ONLY_RAISE` False counts a
# winner mismatch instead of raising, for the gate's loser plant only.
_KEY_ONLY_RAISE = True
_KEY_ONLY_STATS = {"winners": 0, "winner_mismatch": 0,
                   "audited": 0, "audit_mismatch": 0}


def _cand_key(profit, gross, total, settle_repairs, sizing_damped, payload,
              target_ratio, beneficiate):
    """A candidate as the search sees it: the six fields every chooser reads
    and which candidate it is (`_target_ratio`, `_beneficiate`, after the
    evaluator's own normalisation), so re-evaluating it repeats the call that
    produced it."""
    return {"profit_usd": profit, "gross_value_usd": gross,
            "total_cost_usd": total, "settle_repairs": settle_repairs,
            "sizing_damped": sizing_damped, "max_payload_kg": payload,
            "_target_ratio": target_ratio, "_beneficiate": beneficiate}


def _same_bits(a: Any, b: Any) -> bool:
    """Equal as written: the same type, and a float's bit pattern (so -0.0
    and a NaN's payload count)."""
    if type(a) is not type(b):
        return False
    if isinstance(a, float):
        return struct.pack("<d", a) == struct.pack("<d", b)
    return a == b


def _audit_key_totals(full_priced, total, gross) -> None:
    """The gate's audit of one key: its programme priced in full must give the
    same total and gross as the totals-only price the key carries."""
    _KEY_ONLY_STATS["audited"] += 1
    if not (_same_bits(full_priced[0]["total_cost"], total)
            and _same_bits(full_priced[2], gross)):
        _KEY_ONLY_STATS["audit_mismatch"] += 1


def _check_winner(key: Dict[str, Any], full: Optional[Dict[str, Any]],
                  asteroid_row: Row, combo: Tuple[Any, ...]) -> None:
    """The winner self-check: the full evaluation of the winning key must exist
    and carry the same six fields, bit for bit.  It sees only winners: a key
    wrong LOW never wins, which is why the gate's e2e and shadow exist."""
    _KEY_ONLY_STATS["winners"] += 1
    if full is not None and all(_same_bits(full.get(f), key[f])
                                for f in _CAND_KEY_FIELDS):
        return
    _KEY_ONLY_STATS["winner_mismatch"] += 1
    if not _KEY_ONLY_RAISE:
        return
    raise RuntimeError(
        "key-only search: the winner's full evaluation differs from its key "
        "(asteroid %r; vehicle %r, propellant %r, dv (%r, %r), aero %r, isru %r, "
        "power %r; ratio %r, beneficiate %r)\n  key:  %r\n  full: %r" % (
            asteroid_row.get("designation"), combo[0].get("name"),
            combo[1].get("name"), combo[2], combo[3], combo[4], combo[5],
            combo[7], key["_target_ratio"], key["_beneficiate"],
            {f: key[f] for f in _CAND_KEY_FIELDS},
            None if full is None else {f: full.get(f) for f in _CAND_KEY_FIELDS}))


def selection_key(
    result: Optional[Dict[str, float]], config: CalcConfig,
) -> Tuple[float, float]:
    """Ranking key for choosing between candidate missions.  Higher is better.

    v1.10.0.  Every per-asteroid search in this module: over concentration
    ratio, over vehicle, over propellant, over return mode, used to pick the
    candidate with the highest `profit_usd`.  That is the right objective for a
    firm, and it is the wrong one for this model, for a reason the README and
    CLAUDE.md have documented for several versions without the code acting on
    it: revenue here is orders of magnitude below cost, so

        profit_usd = gross_value_usd − total_cost_usd ≈ −total_cost_usd

    and maximising it degenerates into minimising cost.  The mission that got
    selected was the CHEAPEST one, not the one that came closest to viability,
    and then the whole project ranked the results by a cost/revenue ratio that
    nothing had optimised.  The symptom is unmissable once you look for it:
    widening the search space could make an asteroid's reported ratio WORSE,
    because a newly-available cheaper-and-far-less-productive mission won on
    profit.  A search whose answer degrades when given more options is not
    optimising the quantity being reported.

    So the objective is lexicographic, which costs nothing and is honest at
    both ends of the regime:

      • If any candidate actually turns a profit, maximise PROFIT.  That is a
        real operator's objective and the ratio is no longer the interesting
        number once you are above water.
      • If none does, which is every default configuration today, minimise
        COST / REVENUE.  That is the question the model exists to answer:
        how close to viable can this rock be made to come?

    Because (1, x) beats (0, y) for any x and y, a profitable candidate always
    outranks an unprofitable one and the two regimes never mix.

    Set `selection_objective = "profit"` to restore the pre-v1.10.0 behaviour.
    """
    if result is None:
        return (-np.inf, -np.inf)
    return _objective_key(
        float(result.get("profit_usd", -np.inf)),
        float(result.get("gross_value_usd", 0.0) or 0.0),
        float(result.get("total_cost_usd", 0.0) or 0.0),
        config,
    )


# The selection objective is a free-text config field, normalised on every read.
# It is read once per programme option, so the normalisation ran ~458k times on
# a 150-row sample to answer a question whose input is fixed for the run.
# Keyed on the RAW value rather than on `id(config)`: the raw string IS the
# input, so two configs naming the same objective share one entry, and a config
# edited between runs is still answered correctly.
_SELECTION_ON_PROFIT: Dict[Any, bool] = {}


def _selects_on_profit(objective: Any) -> bool:
    """Whether `selection_objective` names the raw-profit ranking.

    Memoised because it is a string parse in the innermost loop of the search.
    The parse itself is untouched -- this caches its answer, it does not change
    what counts as "profit".
    """
    try:
        hit = _SELECTION_ON_PROFIT.get(objective)
    except TypeError:            # unhashable: parse it and cache nothing
        return str(objective).strip().lower() == "profit"
    if hit is None:
        hit = _SELECTION_ON_PROFIT[objective] = (
            str(objective).strip().lower() == "profit")
    return hit


def _objective_key(
    profit: float, gross: float, cost: float, config: CalcConfig,
    on_profit: Optional[bool] = None,
) -> Tuple[float, float]:
    """`selection_key`'s ranking algebra, over loose scalars.

    v1.15.0 split this out because the programme-scale search ranks candidates
    before any result dict exists, building one per rung of the fleet ladder
    just to read three fields back out of it would allocate a ~130-key dict per
    comparison.  It is a split for the caller's convenience and NOT a second
    statement of the rule: `selection_key` is defined as this function, so the
    two cannot drift, which is the failure mode this file warns about wherever
    algebra appears twice (see `_combo_can_close`).

    v1.17.5: the objective is read through `_selects_on_profit`, which memoises
    the string normalisation.  `str(x).strip().lower()` measures 93 ns against a
    dict lookup's 31 ns, and this function is called 457,776 times on a 150-row
    beneficiated+searched sample -- once per rung of every programme ladder --
    to re-derive one boolean from a config field that cannot change mid-solve.
    The comparison it feeds is unchanged, so both returned floats are the same
    floats.

    v1.17.6: `on_profit` lets a caller that ranks many candidates against ONE
    config hand the answer in, which is the programme ladder; it called this
    444,353 times on that sample against 10,741 candidate missions, so even a
    dict lookup was being made 41 times more often than the question was asked.
    None keeps the read, so every other caller is untouched.  This is still one
    statement of the rule: the branches and both returned floats are unchanged,
    and `on_profit` can only carry what `_selects_on_profit` would have said.
    """
    if on_profit is None:
        on_profit = _selects_on_profit(config.selection_objective)
    if on_profit:
        return (0.0, profit)
    if profit > 0:
        return (1.0, profit)
    if gross <= 0:
        return (-1.0, -cost)          # no revenue at all, lose the least
    return (0.0, -(cost / gross))


def saturation_ratio(
    phases: List[Tuple[str, float, float]], recovery: float, cap: float,
) -> float:
    """Feed:concentrate ratio that just fills the hold with pure best phase.

        feed x frac_best x recovery >= payload  ⇒  ratio >= 1 / (frac_best x recovery)

    Above this the knapsack has nothing better to load, so grade stops
    improving while dig time, energy and array mass keep climbing.  It is the
    upper end of the useful search range, not necessarily the optimum.
    """
    if not phases:
        return 1.0
    best_frac = max(phases, key=lambda p: p[2])[1]
    denom = best_frac * recovery
    if denom <= 0:
        return 1.0
    return max(1.0, min(1.0 / denom, cap))


# ── The combo bound  (v1.41.0) ─────────────────────────────────────────────
# A key no result can reach, and a key every result reaches.  The first means
# "no bound": nothing is ever pruned on it.  The second means "every solve of
# this combo returns None", which `selection_key` scores exactly this way.
_NO_BOUND_KEY: Tuple[float, float] = (math.inf, math.inf)
_NO_RESULT_KEY: Tuple[float, float] = (-math.inf, -math.inf)
# The floor is shaved and the ceiling padded by this much, so a floor equal to
# the true cost in exact arithmetic cannot exceed it by the rounding of a
# different association.  The bound is loose by tens of percent; this is noise.
_BOUND_REL = 1e-9


def _combo_bound_applies(config: CalcConfig, market_mode: Optional[str]) -> bool:
    """Whether `_combo_key_bound`'s proof covers this run.

    With `apply_wacc_compounding` off every WACC multiplier is 1.0, the rate is
    0.0 so both programme-calendar multipliers are 1.0, and the rig credit
    never changes bucket: `total_cost` is contingency times a plain sum of
    non-negative lines, which is what the floor is built from.  With it on the
    calendar delta can be negative and nothing is pruned.  The four market
    models are the ones whose gross the ceiling is proved for.
    """
    if market_mode is None:
        market_mode = _market_mode(config)
    return (not config.apply_wacc_compounding
            and market_mode in ("capacity_cap", "elasticity",
                                "single_mission", "unbounded"))


# ── The rung bound  (v1.42.0) ──────────────────────────────────────────────
def _rung_gross_ceiling(
    gross_base:  float,
    m_payload:   float,
    sale_terms:  List[Tuple[float, float, float, str]],
    payload_mix: Dict[str, float],
    phases:      List[Tuple[str, float, float]],
    reshape:     bool,
) -> float:
    """The most one mission of ANY programme rung can sell for, under
    `capacity_cap`, before reliability (v1.42.0).

    `prune_dominated_rungs` prices a rung's cost exactly (`_mission_cost_tail`
    runs first) and its revenue at this ceiling, and skips the market-capped
    sale when even that cannot beat the ladder's best rung so far.  That is
    exact only if no rung's capped sale exceeds what this returns.  The proof,
    branch by branch of the capacity block in `_evaluate_combo_at_ratio`:

    * **Nothing binds.**  The sale is `gross_base` itself, and the return value
      is at least `gross_base` by construction.
    * **Reshape** (`optimal_payload_mix` with `caps`).  Each phase enters the
      walk at most twice, a full-price tier and a tier at
      `price x surplus_price_frac` with the fraction clamped to [0, 1], and
      both tiers draw on the same feed availability `feed_kg x frac x
      recovery` the uncapped walk used.  So the positive-price part of the
      capped load is a loading of the uncapped problem's positive items at
      prices no higher than theirs, within the same hold, and the greedy walk
      over those items, which is the positive-price prefix of the uncapped
      walk, is the fractional knapsack's optimum: it is worth at least as
      much.  The negative-price part is at most zero.  The uncapped walk loads
      positive phases first, so that prefix is `payload_mix`'s positive-price
      entries, read by phase NAME; if a name repeats in `phases`, the mix
      keeps one entry for it, so the ceiling falls back to `m_payload` at
      the dearest positive price, which no load can beat.  NOT `gross_base`: the walk keeps filling the hold through
      negative prices, and a ceiling that keeps a negative phase out of the
      hold can make the capped load worth MORE than the uncapped one.
    * **Raw** (`_capped_sale_value`), and an engineered hold, which takes the
      same branch.  Each term earns `allowance x price + over x price x frac`
      or `kg x price`, at most `kg x max(price, 0)` when `frac <= 1`.  NOT
      `gross_base` either: a raw hold's `gross_base` is `m_payload x
      bulk_value`, which values the composition residual at its own floor,
      while `sale_terms` spreads the residual over the named phases.

    The pad covers the rounding of summing the same products in a different
    order: at most a few dozen terms, each rounding by 2^-53 of the largest
    magnitude present, against a pad of `_BOUND_REL` times every magnitude.
    `verify.py` check 8 holds every capped sale to this and must catch a
    planted ceiling too low.
    """
    pos = 0.0
    spread = 0.0
    if reshape:
        price: Dict[str, float] = {}
        for name, _frac, p in phases:
            if name not in price:
                price[name] = p
            if abs(p) > spread:
                spread = abs(p)
        spread *= m_payload
        if len(price) == len(phases):
            for name, kg in payload_mix.items():
                p = price.get(name, 0.0)
                if p > 0.0:
                    pos += kg * p
        else:
            pos = m_payload * max(0.0, max(p for _n, _f, p in phases))
    else:
        for kg, p, _mkt, _key in sale_terms:
            if p > 0.0:
                pos += kg * p
            spread += kg * abs(p)
    top = gross_base if gross_base > pos else pos
    return top + _BOUND_REL * (abs(top) + spread)


def _payload_bound(
    vehicle:        Row,
    propellant:     Row,
    bulk:           float,
    ops_df:         pd.DataFrame,
    config:         CalcConfig,
    phases:         Optional[List[Tuple[str, float, float]]],
    isru:           bool,
    ctx:            "AsteroidContext",
    market_mode:    Optional[str],
    power_mode:     Optional[str],
    tps_frac:       float,
    sizing_consts:  Tuple[float, Optional[float], Optional[float],
                          float, float, float],
    pass1:          Dict[str, float],
    leo_cap:        float,
    payload_ub:     float,
    duration_floor: float,
) -> Tuple[Optional[Tuple[float, float]], Callable[[float], float], float]:
    """`(key, floor, payload_max)`: the combo bound priced at the payload flown.

    calc 1.49.14.  `_combo_key_bound`'s first bound sells the largest payload
    and pays for an EMPTY return vehicle.  Here the cost floor is a function
    C(m, F) of the payload m and the feed F, the sale a function G(m, F), and
    the key is the best of G - C and G / C over every (m, F) a mission can fly.
    `floor(m)` is C(m, m), under every total of a mission flying m (a feed is
    never less than its payload); verify.py check 8 holds every rung to it.
    `key` is None where nothing is concluded; the caller keeps the lesser of
    this key and its own.  `power_mode` None leaves the plant out.

    PAYLOAD.  No solve is returned unless its settled stack fits the vehicle,
    `m_launch <= leo_cap (1 + launch_capacity_rtol)`, with the hardware and the
    electric stage it flies.  Divided by k_out R_out that is
        rig + W + base_home + (k s R (1 + f) - 1) m + plant <= budget
    (R is 1 under ISRU, whose return fuel is not launched), k, R and f at
    pass 1's values, which no later pass goes under.  This reads the settled
    stack, never the sizing loop's convergence: a loop that ran out of passes
    or damped is held to the same gate.

    STAGE.  The stage flown was sized by `_ep_units_kg` or `_ep_stage_kg` on
    the fuel of a cascade solved at capacity, whose payload is at least the
    one flown.  Its outbound fuel is `a`, the full vehicle's; its return fuel
    at least b = k s (R - 1)((1 + f) m + d0 + carried).  With e the stage's
    mass per kg of fuel, one stage has mass e (a + b), and two units no less
    (Cauchy-Schwarz, `_ep_units_kg`).  Its launch mass W counts a kilogram
    flown home w = k s R times: w e (a + b) for a stage flown home,
    e (sqrt(a) + sqrt(w b))^2 for two units at the split that is chosen, and
    the lesser of the two is what `_ep_units_kg` flies.  Two units beat one
    only while b < a (w - 1)^2 / 4 w; where the empty vehicle's return fuel is
    past that, every pass sized one stage flown home, and the cascade the stage
    flown was sized on already carried the one before it: at least the empty
    vehicle's, less the loop's 1% tolerance where a damped state is a blend.
    That last step is about the ONE stage.  Under `search_ep_layout` two units
    are flown there too, and their cascade carried the return unit alone, so
    they are priced on the fuel without it, and the watts are that fuel's.
    Boil-off moves w and b between passes, so that step is not taken with it
    on.  Under ISRU the model sizes the stage on `max_return_payload_kg`'s
    placeholder load, whose return fuel is zero and whose outbound fuel is the
    rig's and the empty vehicle's: `a` is pass 1's, b is zero and w is 1.
    Under `size_ep_on_flown_load` no stage is claimed.

    PLANT.  `processing_power_w` at a stay of max(floor, F / rate): digging
    draws dig x min(F, F0) / floor, F0 the feed the floor stay digs, and
    concentrating at least its rate at the largest feed.  Water, refining and
    ISRU processing add to it and are left out.

    TIME.  The stay is at least max(floor, F / rate) plus the window wait, and
    an electric mission lasts at least its thrust time plus the stay.

    PROGRAMME.  Development is split over at most the largest programme the
    ladder prices; a programme of one buys its rig whole.

    WHY VERTICES ARE ENOUGH.  C is concave in (m, F) on each side of F0 (W is
    the lesser of a linear and a concave function, the plant's draw is a min)
    and G is linear on each cone between two fill lines m = S_j F, S_j the
    share of the feed the best j phases make up.  G - C is then convex and
    C - x G concave on each cell, so both are extreme at a cell's corners.
    Below F0 the payload limit is taken with no plant, above it with F0's.

    Re-prove what a change touches: the settled launch gate, `_ep_units_kg`,
    `processing_power_w`, `_mission_cost_tail`'s lines, `programme_options`,
    or the knapsack.
    """
    slack = 1.0 + _BOUND_REL
    (dv_penalty, thruster_eff_row, thruster_kg_per_n_row,
     tank_frac, isp_s_val, boiloff_pct) = sizing_consts
    if not config.model_tank_mass:
        tank_frac = 0.0
    (hw_per_kg, _life_yr, salvage, max_trips_raw,
     lander_per_kg, capsule_earth_per_kg, berthing_per_kg,
     power_per_w, rtg_per_w, ep_drive_per_kw, tank_per_kg,
     ops_per_year, tps_per_kg,
     recovery_earth, licensing_earth, recovery_depot, licensing_depot,
     liability_cost, _launch_ins_raw,
     nre_total, autonomy_nre_total, _wacc_rate) = _ops_cost_constants(ops_df)
    d0 = config.return_vehicle_dry_kg
    r_out, r_ret = float(pass1["r_out"]), float(pass1["r_ret"])
    k_out, k_ret = float(pass1["k_out"]), float(pass1["k_ret"])
    f = max(0.0, float(ctx.structure_frac))
    grow = 1.0 + f
    ks = k_ret * (1.0 + tps_frac)
    beta = ks * (r_ret - 1.0)                  # return fuel per kg flown home
    esc = k_out * (r_out - 1.0)                # outbound fuel per kg at the body
    w = ks * r_ret
    home = ks * (1.0 if isru else r_ret)       # launched per kg flown home
    per_payload = home * grow - 1.0
    base_home = home * d0
    budget = (leo_cap * (1.0 + float(getattr(config, "launch_capacity_rtol", 0.0)))
              * slack / (k_out * r_out)
              - config.mining_hardware_kg - base_home)

    # ── The electric stage per kg of fuel ────────────────────────────────────
    e_kg = e_w = a = sized = carried = root_a = 0.0
    units = 0                                  # 0 left behind, 1 one flown home, 2 either
    both = False                               # units 1, and two are searched beside it
    staged = (config.model_low_thrust_time and dv_penalty > 1.0
              and not config.size_ep_on_flown_load)
    if staged:
        eff_used, thruster_kg_per_n, ppu_kg_per_kw = _ep_device_consts(
            True, thruster_eff_row, thruster_kg_per_n_row,
            ctx.ops[3], ctx.ops[4], ctx.ops[6])
        e_kg, e_w, _tn, _ty = _ep_stage_kg(
            {"m_outbound_prop": 1.0, "m_return_prop": 0.0}, isp_s_val,
            eff_used, ctx.solar_w_per_kg, ppu_kg_per_kw, thruster_kg_per_n,
            config)
        e_kg = e_kg / slack
        e_w = e_w / slack
        a = float(pass1["m_outbound_prop"]) / slack
        if not isru:
            sized = beta
            root_a = math.sqrt(a)
            if config.separate_ep_units:
                units = 2
                if (not (config.model_propellant_boiloff and boiloff_pct > 0)
                        and a * slack * slack * (w - 1.0) * (w - 1.0)
                        < 4.0 * w * beta * d0):
                    units = 1
            elif config.carry_ep_home:
                units = 1
            if units == 1:
                carried = max(0.0, 0.99 * (e_kg * (a + beta * d0)) - 0.01)
                both = bool(config.separate_ep_units and config.search_ep_layout)

    def stage(m: float) -> Tuple[float, float]:
        """`(launch mass, watts)` of the stage under payload m."""
        fuel = a + sized * (grow * m + d0 + carried)
        if units == 0:
            return e_kg * fuel, e_w * fuel
        one = w * (e_kg * fuel)
        if both:
            fuel = a + sized * (grow * m + d0)
        if units == 2 or both:
            two = root_a + math.sqrt(w * (fuel - a))
            two = e_kg * (two * two) / slack
            if two < one:
                one = two
        return one, e_w * fuel

    # ── The plant ────────────────────────────────────────────────────────────
    rate = (config.mining_hardware_kg
            * config.mining_rate_kg_per_day_per_kg_rig * 365.25)
    stay_floor = config.station_keeping_floor_yr
    feed_floor = rate * stay_floor if rate > 0 else math.inf
    feed_ub = max(payload_ub, min(ctx.throughput_cap_kg, ctx.mineable_kg))
    ep_rated = plant_rated = 1.0
    if config.model_rated_array_cost and ctx.solar_w_per_kg > 0:
        ep_rated = ctx.ops[2] / ctx.solar_w_per_kg
        plant_rated = ep_rated * ctx.array_oversize_factor
    if power_mode == "rtg":
        plant_kg_w, plant_usd_w = ctx.ops[5], rtg_per_w
    else:
        plant_kg_w, plant_usd_w = ctx.plant_w_per_kg_solar, power_per_w * plant_rated
    dig_w = ben_w = 0.0
    if power_mode is not None and stay_floor > 0:
        dig_w = max(0.0, ctx.ops[0]) / (stay_floor * 365.25 * 24.0)
        if rate > 0:
            ben_w = (max(0.0, ctx.ops[1]) * rate
                     / (max(feed_ub, feed_floor) * 365.25 * 24.0) / slack)
    if not plant_usd_w >= 0.0:
        plant_usd_w = 0.0
    dig_raw = dig_w if isru or config.model_raw_excavation_power else 0.0

    def plant(m: float, feed: float, conc: bool) -> float:
        """Watts to dig `feed`, and to concentrate it to m."""
        dug = feed if feed < feed_floor else feed_floor
        return dig_w * dug + ben_w * m if conc else dig_raw * dug

    def largest(feed: float, conc: bool) -> float:
        """The largest payload whose stack fits, digging at least `feed`."""
        def stack(m):
            """What the payload adds to the launch, in kg at the body."""
            kg = per_payload * m + stage(m)[0]
            if plant_kg_w > 0:
                kg += plant(m, feed, conc) / plant_kg_w
            return kg
        if stack(payload_ub) <= budget:
            return payload_ub
        if stack(0.0) > budget:
            return 0.0
        lo, hi = 0.0, payload_ub
        for _ in range(20):
            mid = 0.5 * (lo + hi)
            if stack(mid) > budget:
                hi = mid
            else:
                lo = mid
        return hi

    # ── The cost floor ───────────────────────────────────────────────────────
    arch = delivery_architecture(config.delivery_destination)
    if arch.get("needs_lander"):
        capsule_per_kg = lander_per_kg
    elif arch["returns_to_earth"]:
        capsule_per_kg = capsule_earth_per_kg
    else:
        capsule_per_kg = berthing_per_kg
    if arch["returns_to_earth"]:
        recovery, licensing = recovery_earth, licensing_earth
    else:
        recovery, licensing = recovery_depot, licensing_depot
    price_leo = float(vehicle["usd_per_kg_to_leo"])
    prop_per_kg = float(propellant["cost_usd_per_kg"])
    ret_per_kg = config.isru_processing_usd_per_kg if isru else prop_per_kg
    cont = 1.0 + config.contingency_fraction
    n_cfg = max(1, int(config.nre_amortization_missions))
    cap = 0
    if (config.model_rig_service_life and config.model_rig_trip_limit
            and max_trips_raw > 0):
        cap = max(1, int(max_trips_raw))
    mode = market_mode if market_mode is not None else _market_mode(config)
    # the largest programme the ladder can price; 0 is no limit claimed
    if mode == "single_mission":
        n_max = 1
    elif not config.optimise_programme_scale or not config.model_rig_service_life:
        n_max = n_cfg
    elif cap:
        n_max = max(n_cfg, int(config.max_fleet_ships)) * cap
    else:
        n_max = 0
    rig_flown = 1.0                            # as `_combo_key_bound` shares it
    if config.model_repeat_manifest and mode != "single_mission":
        if not config.optimise_programme_scale:
            rig_flown = (math.ceil(n_cfg / cap) if cap else 1) / n_cfg
        else:
            rig_flown = 1.0 / cap if cap else 0.0
    rig_kg = config.mining_hardware_kg * rig_flown
    rig_usd = 0.0
    if n_max == 1:
        rig_usd = config.mining_hardware_kg * hw_per_kg
    elif cap:
        rig_usd = config.mining_hardware_kg * hw_per_kg * (1.0 - salvage) / cap
    nre_usd = 0.0
    if n_max and nre_total >= 0.0 and autonomy_nre_total >= 0.0:
        overlap = min(max(config.nre_recurring_overlap_fraction, 0.0), 1.0)
        nre_usd = (nre_total * (1.0 - overlap) + autonomy_nre_total) / n_max
    fixed = (rig_usd + nre_usd + recovery + licensing
             + (liability_cost if config.charge_insurance and liability_cost > 0
                else 0.0))
    if staged:
        duration_floor = max(duration_floor, config.ep_target_thrust_yr
                             + stay_floor + ctx.window_wait_yr)
        if duration_floor > config.max_mission_duration_yr * slack:
            return _NO_RESULT_KEY, lambda _m: math.inf, 0.0
    launch_per_kg = price_leo * (1.0 + esc * (1.0 + tank_frac)) + esc * prop_per_kg
    built_once = not config.model_learning_curve

    def cost(m: float, feed: float, conc: bool) -> float:
        """The least a mission flying m off `feed` can cost."""
        stage_kg, stage_w = stage(m)
        plant_w = plant(m, feed, conc)
        at_body = rig_kg + stage_kg + base_home + per_payload * m
        if plant_kg_w > 0:
            at_body += plant_w / plant_kg_w
        ret_prop = beta * (grow * m + d0)
        lines = (at_body * launch_per_kg + ret_prop * ret_per_kg + fixed
                 + ops_per_year * duration_floor)
        if feed > feed_floor:
            lines += ops_per_year * ((feed - feed_floor) / rate)
        if built_once:
            lines += (d0 + f * m) * capsule_per_kg
            lines += tps_frac * (grow * m + d0) * tps_per_kg
            lines += tank_frac * (at_body * esc + ret_prop) * tank_per_kg
            lines += stage_w * (power_per_w * ep_rated + ep_drive_per_kw / 1000.0)
            lines += plant_w * plant_usd_w
        return cont * lines * (1.0 - _BOUND_REL)

    def floor(m: float) -> float:
        """What any mission flying m costs at least."""
        return cost(m, m, False)

    # ── The corners ──────────────────────────────────────────────────────────
    table = phases or []
    if bulk < 0 or not all(p >= 0 for _n, _f, p in table):
        return None, floor, payload_ub
    per_kg = bulk
    frac_sum = sum(q for _n, q, _p in table)
    if frac_sum > 0:
        per_kg = max(per_kg, sum(q * p for _n, q, p in table) / frac_sum)
    gain = -math.inf                           # best G - C
    ratio = math.inf                           # best C / G
    payload_max = largest(0.0, False)
    raw = min(payload_max, ctx.throughput_cap_kg)
    corners = [(raw, raw, raw * per_kg, False)]
    if feed_floor < raw:
        corners.append((feed_floor, feed_floor, feed_floor * per_kg, False))
    if config.use_beneficiation and table:
        fill = []                              # (share of the feed, its value)
        share = value = 0.0
        for _n, q, p in sorted(table, key=lambda t: -t[2]):
            share += q * config.beneficiation_recovery
            value += q * config.beneficiation_recovery * p
            fill.append((share, value, p))
        for lo, hi in ((0.0, min(feed_floor, feed_ub)), (feed_floor, feed_ub)):
            if hi <= lo:
                continue
            m_max = largest(lo, True)
            if m_max <= 0:
                continue
            feeds = [hi]
            if lo > 0:
                feeds.append(lo)
            for share, _v, _p in fill:
                if share > 0 and lo < m_max / share < hi:
                    feeds.append(m_max / share)
            for feed in feeds:
                below = below_v = 0.0
                for share, value, p in fill:
                    if share * feed <= m_max:
                        corners.append((share * feed, feed, value * feed, True))
                        below, below_v = share, value
                        continue
                    corners.append((m_max, feed, below_v * feed
                                    + (m_max - below * feed) * p, True))
                    break
    for m, feed, gross, conc in corners:
        if m > 0 and gross > 0:
            total = cost(m, feed, conc)
            gross = gross * slack
            gain = max(gain, gross - total)
            ratio = min(ratio, total / gross)
    if payload_max <= 0:
        return _NO_RESULT_KEY, floor, 0.0      # no stack fits, whatever it digs
    if ratio == math.inf:
        return None, floor, payload_max
    if _selects_on_profit(config.selection_objective):
        key = (0.0, max(gain, -cost(0.0, 0.0, False)))
    elif gain > 0:
        key = (1.0, gain)
    else:
        key = (0.0, -ratio)
    return key, floor, payload_max


def _combo_key_bound(
    asteroid_row:      Row,
    vehicle:           Row,
    propellant:        Row,
    bulk_value_per_kg: float,
    dv_out_m_s:        float,
    dv_ret_m_s:        float,
    ops_df:            pd.DataFrame,
    config:            CalcConfig,
    phases:            Optional[List[Tuple[str, float, float]]],
    aero:              bool,
    isru:              bool,
    ctx:               Optional[AsteroidContext],
    market_mode:       Optional[str] = None,
    tps_frac:          Optional[float] = None,
    power_mode:        Optional[str]   = None,
    floors:            Optional[list]  = None,
) -> Tuple[Tuple[float, float], float, float, float]:
    """`(key, payload_ub, gross_ub, cost_lb)` for one combo, every result of it.

    calc 1.49.14: `key` is the lesser of the bound described here and
    `_payload_bound`'s, which prices the cost at the payload flown.  A combo is
    one power source's then; with `power_mode` None it covers them all.
    `floors`, a list check 8 passes, receives that bound's cost floor by payload.

    A combo is one `evaluate_combo` call: every concentration ratio, every
    overshoot repair, and every programme rung under each.  `key` is at least
    `selection_key` of anything it can return, so `evaluate_asteroid` may skip
    the combo when `key <= best_key`: a result replaces the incumbent only on
    a STRICTLY greater key.  The order of the search and its ties are
    untouched.  The parts are returned for `verify.py` check 8, which asserts
    each against every solve and rung beneath it.

    Built from a gross ceiling G and a cost floor C, with `selection_key`'s
    own regimes:  (1, G - C) if G > C;  (0, -C / G) if G > 0;  (-1, -C).

    PAYLOAD.  `_pass1_cascade` at the rig plus the electric-stage floor less
    the loop's 1% convergence tolerance.  `max_return_payload_kg`'s payload
    falls with hardware, dry return mass, structure fraction and return Δv,
    and moving mass from hardware to the dry return (`carry_ep_home`) changes
    the bracket by x(1 - k s R) <= 0.  Every later pass flies at least that
    hardware: the final cascade carries the previous state's stage, sized off
    a full-vehicle cascade (see `_ep_stage_floor`) and within 1% of the last,
    or, on an undamped loop out of passes, exactly the last.  The payload flown
    is also under the body's mineable mass and the hold volume at the row's
    density; repairs and refits only lower it.

    GROSS.  A raw hold sells m x bulk, or through a market branch at most m x
    the fraction-weighted phase price.  A concentrated hold is a fractional
    knapsack, monotone in hold and feed while prices are >= 0, and feed is at
    most max(m, min(throughput cap, mineable)).  Ceilings, the surplus tier
    (clamped to <= 1), the elasticity multiplier (<= 1) and reliability (<= 1)
    only lower it.  A negative price anywhere falls back to m x the top price.

    COST.  Contingency times: launch and outbound fuel on the least mass that
    reaches the asteroid (rig, empty return vehicle with its shield, tank and,
    without ISRU, its fuel; under `model_repeat_manifest` only the least share
    of the rig a programme's flights carry, F / N: exact for a fixed
    programme, 1/cap for a searched one); the empty vehicle's return fuel; the
    rig's share at the most trips a rig flies, net of salvage; the capsule,
    shield, tanks and electric stage at their floors (only while the learning
    curve, which can scale them below 1, is off); ops over the shortest
    mission, which is at least the station-keeping floor plus the launch-window
    wait; recovery and licensing.  Power plant, NRE and insurance are >= 0 and
    left out.  Any negative rate turns the bound off.

    Re-prove the affected term when a cost line, pass 1's inputs or the
    knapsack changes; check 8 is what catches the term nobody remembered.
    """
    none = (_NO_BOUND_KEY, math.inf, math.inf, 0.0)
    if ctx is None or not _combo_bound_applies(config, market_mode):
        return none
    vconsts = vehicle.get(_VEHICLE_CONSTS_KEY)
    if vconsts is None:
        vconsts = _vehicle_consts(vehicle)
    fairing_m3, leo_cap, _leo_ok = vconsts
    if leo_cap <= 0:
        return (_NO_RESULT_KEY, 0.0, 0.0, math.inf)
    sizing_consts = propellant.get(_SIZING_CONSTS_KEY)
    if sizing_consts is None:
        sizing_consts = _sizing_propellant_consts(propellant, config)
    dv_penalty, _te, _tk, tank_frac, _isp, _boil = sizing_consts
    if not config.model_tank_mass:
        tank_frac = 0.0
    tps_frac = ((config.heat_shield_frac_of_payload if tps_frac is None
                 else tps_frac) if aero else 0.0)
    d0 = config.return_vehicle_dry_kg

    first = _pass1_cascade(leo_cap, sizing_consts, ctx.structure_frac,
                           ctx.window_wait_yr, dv_out_m_s, dv_ret_m_s,
                           tps_frac, isru, config)
    if first is None:
        return none
    pass1, dv_ret_eff = first
    if not pass1["viable"]:
        return (_NO_RESULT_KEY, 0.0, 0.0, math.inf)   # pass 1's refusal is final

    # The electric stage, as hardware under the payload and as a price.
    ep_kg = ep_w = 0.0
    if (config.model_low_thrust_time and dv_penalty > 1.0
            and not config.size_ep_on_flown_load):
        ep_kg, ep_w = _ep_stage_floor(pass1, sizing_consts, ctx.ops,
                                      ctx.solar_w_per_kg, tps_frac, config,
                                      not isru)
        ep_kg = max(0.0, ep_kg - 0.01 * max(ep_kg, 1.0))
        ep_w = max(0.0, ep_w)
    cascade = pass1
    if ep_kg > 0.0:
        cascade = max_return_payload_kg(
            leo_capacity_kg = leo_cap,
            isp_s           = sizing_consts[4],
            dv_out_m_s      = dv_out_m_s * dv_penalty,
            dv_ret_m_s      = dv_ret_eff,
            hardware_kg     = config.mining_hardware_kg + ep_kg,
            dry_return_kg   = d0,
            tps_frac        = tps_frac,
            isru_return     = isru,
            structure_frac  = ctx.structure_frac,
            tank_frac       = tank_frac,
        )
        if not cascade["viable"]:
            return (_NO_RESULT_KEY, 0.0, 0.0, math.inf)

    # The mission's clock cannot run shorter than this.
    stay_floor = config.station_keeping_floor_yr + ctx.window_wait_yr
    duration_floor = asteroid_mission_duration_yr(
        dv_out_m_s * dv_penalty, dv_ret_m_s * dv_penalty, config,
        mining_yr=stay_floor)
    if duration_floor > config.max_mission_duration_yr:
        return (_NO_RESULT_KEY, 0.0, 0.0, math.inf)

    # ── Gross ceiling ────────────────────────────────────────────────────────
    density = asteroid_row.get("density_gcm3")
    try:
        density = float(density)
    except (TypeError, ValueError):
        density = math.nan
    if not density > 0:                              # NaN fails this too
        density = 2.0
    payload_ub = min(float(cascade["max_payload_kg"]), ctx.mineable_kg,
                     0.25 * fairing_m3 * 1000.0 * density)
    bulk = float(bulk_value_per_kg)
    prices = [float(p) for _n, _f, p in (phases or [])]
    if bulk < 0 or not all(p >= 0 for p in prices):
        gross_ub = payload_ub * max([0.0, bulk] + [p for p in prices if p == p])
    else:
        per_kg = bulk
        frac_sum = sum(f for _n, f, _p in (phases or []))
        if frac_sum > 0:
            per_kg = max(per_kg, sum(f * p for _n, f, p in phases) / frac_sum)
        gross_ub = payload_ub * per_kg
        if config.use_beneficiation and phases and payload_ub > 0:
            feed_ub = max(payload_ub,
                          min(ctx.throughput_cap_kg, ctx.mineable_kg))
            gross_ub = max(gross_ub, float(optimal_payload_mix(
                payload_ub, feed_ub, phases,
                config.beneficiation_recovery)["value_usd"]))
    gross_ub *= 1.0 + _BOUND_REL

    # ── Cost floor ───────────────────────────────────────────────────────────
    (hw_per_kg, _life_yr, salvage, max_trips_raw,
     lander_per_kg, capsule_earth_per_kg, berthing_per_kg,
     power_per_w, _rtg_per_w, ep_drive_per_kw, tank_per_kg,
     ops_per_year, tps_per_kg,
     recovery_earth, licensing_earth, recovery_depot, licensing_depot,
     liability_cost, _launch_ins_raw,
     _nre_total, _autonomy_nre_total, _wacc_rate) = _ops_cost_constants(ops_df)
    price_leo = float(vehicle["usd_per_kg_to_leo"])
    prop_per_kg = float(propellant["cost_usd_per_kg"])
    cont = 1.0 + config.contingency_fraction
    rates = (price_leo, prop_per_kg, hw_per_kg, lander_per_kg,
             capsule_earth_per_kg, berthing_per_kg, power_per_w,
             ep_drive_per_kw, tank_per_kg, ops_per_year, tps_per_kg,
             recovery_earth, licensing_earth, recovery_depot, licensing_depot,
             config.isru_processing_usd_per_kg)
    if (not all(math.isfinite(x) and x >= 0.0 for x in rates)
            or not cont > 0.0 or not 0.0 <= salvage <= 1.0):
        return (_NO_BOUND_KEY, payload_ub, gross_ub, 0.0)

    r_out, r_ret = float(pass1["r_out"]), float(pass1["r_ret"])
    k_out, k_ret = float(pass1["k_out"]), float(pass1["k_ret"])
    shield = 1.0 + tps_frac
    return_prop = k_ret * shield * d0 * (r_ret - 1.0)
    rig_kg = config.mining_hardware_kg
    if config.model_repeat_manifest:
        # calc 1.45.0: each rig's first flight carries it, so the share of a
        # programme's flights that do is F / N (`_mission_cost_tail`), and a
        # rig flies at most trips <= the trip cap campaigns.  A fixed
        # programme (`programme_options`) is N = n_cfg with F >= ceil(N / cap),
        # or F >= 1 with no cap; a searched one is N = F x W with W <= cap,
        # and with no cap is not searched at all.
        n_cfg = max(1, int(config.nre_amortization_missions))
        cap = 0
        if (config.model_rig_service_life and config.model_rig_trip_limit
                and max_trips_raw > 0):
            cap = max(1, int(max_trips_raw))
        mode = market_mode if market_mode is not None else _market_mode(config)
        if mode == "single_mission":
            share = 1.0
        elif not config.optimise_programme_scale:
            share = (math.ceil(n_cfg / cap) if cap else 1) / n_cfg
        else:
            share = 1.0 / cap if cap else 0.0
        rig_kg = config.mining_hardware_kg * share
    at_asteroid = (rig_kg + shield * d0 + tank_frac * return_prop
                   + (0.0 if isru else return_prop))
    outbound_prop = at_asteroid * k_out * (r_out - 1.0)
    launch = (price_leo * at_asteroid
              * (1.0 + k_out * (r_out - 1.0) * (1.0 + tank_frac)))

    arch = delivery_architecture(config.delivery_destination)
    if arch.get("needs_lander"):
        capsule_per_kg = lander_per_kg
    elif arch["returns_to_earth"]:
        capsule_per_kg = capsule_earth_per_kg
    else:
        capsule_per_kg = berthing_per_kg
    if arch["returns_to_earth"]:
        recovery, licensing = recovery_earth, licensing_earth
    else:
        recovery, licensing = recovery_depot, licensing_depot

    rig_share = 0.0
    if (config.model_rig_service_life and config.model_rig_trip_limit
            and max_trips_raw > 0):
        rig_share = (config.mining_hardware_kg * hw_per_kg * (1.0 - salvage)
                     / max(1, int(max_trips_raw)))
    per_unit = 0.0
    if not config.model_learning_curve:
        ep_rated = 1.0
        if config.model_rated_array_cost and ctx.solar_w_per_kg > 0:
            ep_rated = ctx.ops[2] / ctx.solar_w_per_kg
        per_unit = (d0 * capsule_per_kg
                    + (tps_frac * d0 * tps_per_kg if tps_frac > 0 else 0.0)
                    + tank_frac * (outbound_prop + return_prop) * tank_per_kg
                    + ep_w * power_per_w * ep_rated
                    + ep_w / 1000.0 * ep_drive_per_kw)
    lines = (launch
             + outbound_prop * prop_per_kg
             + return_prop * (config.isru_processing_usd_per_kg if isru
                              else prop_per_kg)
             + rig_share + per_unit
             + ops_per_year * duration_floor
             + recovery + licensing
             + (liability_cost if config.charge_insurance and liability_cost > 0
                else 0.0))
    cost_lb = cont * lines * (1.0 - _BOUND_REL)

    if _selects_on_profit(config.selection_objective):
        key = (0.0, gross_ub - cost_lb)
    elif gross_ub - cost_lb > 0:
        key = (1.0, gross_ub - cost_lb)
    elif gross_ub > 0:
        key = (0.0, -(cost_lb / gross_ub))
    else:
        key = (-1.0, -cost_lb)
    if payload_ub > 0 and gross_ub > 0:
        flown, floor, most = _payload_bound(
            vehicle, propellant, bulk, ops_df, config, phases, isru, ctx,
            market_mode, power_mode, tps_frac, sizing_consts, pass1, leo_cap,
            payload_ub, duration_floor)
        payload_ub = min(payload_ub, most)
        if floors is not None:
            floors.append(floor)
        if flown is not None and flown < key:
            key = flown
    return (key, payload_ub, gross_ub, cost_lb)


def _m3f_body_dicts(asteroid_row: Row, bulk_value_per_kg: float,
                    ops_df: pd.DataFrame, config: CalcConfig, phases, markets,
                    ctx: AsteroidContext, market_mode: Optional[str],
                    refinery) -> Tuple[Dict[str, Any], ...]:
    """The per-body half of `_m3f_handles`: `(run, body, extra, s1, s2)`,
    `s1` and `s2` without their vehicle and propellant entries."""
    run = dict(
        model_tank_mass=bool(config.model_tank_mass),
        uses_tps=uses_tps(config),
        heat_shield_frac_of_payload=config.heat_shield_frac_of_payload,
        model_isru_processing=bool(config.model_isru_processing),
        use_beneficiation=config.use_beneficiation,
        model_low_thrust_time=bool(config.model_low_thrust_time),
        model_propellant_boiloff=bool(config.model_propellant_boiloff),
        model_return_coast_boiloff=bool(config.model_return_coast_boiloff),
        station_keeping_floor_yr=config.station_keeping_floor_yr,
        damp_sizing_loop=bool(getattr(config, "damp_sizing_loop", False)),
        separate_ep_units=bool(config.separate_ep_units),
        search_ep_layout=bool(config.search_ep_layout),
        max_settle_repairs=_max_settle_repairs(config),
        refinery_throughput=_ops_value(
            ops_df, "In-space processing plant throughput", default=100.0),
        isru_plant_throughput=_ops_value(
            ops_df, "ISRU propellant plant throughput", default=7.28),
        water_wh=_ops_value(
            ops_df, "Water liberation energy (bound water)", default=2_500.0),
        g0=G0_M_S2, water_kg_per_kg_hydrolox=WATER_KG_PER_KG_HYDROLOX)
    body = dict(
        mineable_kg=ctx.mineable_kg, throughput_cap_kg=ctx.throughput_cap_kg,
        structure_frac=ctx.structure_frac, window_wait_yr=ctx.window_wait_yr,
        ops=tuple(ctx.ops), solar_w_per_kg=ctx.solar_w_per_kg,
        plant_w_per_kg_solar=ctx.plant_w_per_kg_solar,
        has_refinery=refinery is not None)
    rec = config.beneficiation_recovery
    extra = dict(
        ep_target_thrust_yr=config.ep_target_thrust_yr,
        rtg_max_power_w=config.rtg_max_power_w,
        mining_hardware_kg=config.mining_hardware_kg,
        return_vehicle_dry_kg=config.return_vehicle_dry_kg,
        station_keeping_floor_yr=config.station_keeping_floor_yr,
        mine_rate_kg_per_day=(config.mining_hardware_kg
                              * config.mining_rate_kg_per_day_per_kg_rig),
        ice_frac=ctx.cargo_ice_frac, carry_ep_home=config.carry_ep_home,
        model_isru_feed_budget=config.model_isru_feed_budget,
        size_ep_on_flown_load=config.size_ep_on_flown_load,
        model_raw_excavation_power=config.model_raw_excavation_power,
        model_water_liberation=config.model_water_liberation,
        model_volatile_containment=config.model_volatile_containment,
        refit_rtg_ceiling=config.refit_rtg_ceiling,
        has_refinery=refinery is not None, has_phases=bool(phases),
        payload_cap_kg=None,
        cargo=(refinery, phases, rec),
        relax_oscillating_sizing=bool(config.relax_oscillating_sizing))
    # the knapsack callbacks close over `beneficiate`, so both pairs go in
    for tag, ben in (("ben", True), ("raw", False)):
        extra["hold_refining_" + tag] = (lambda p, f, b=ben: _hold_refining(
            refinery, phases, p, f, b, rec))
        extra["cargo_water_" + tag] = (lambda p, f, b=ben: _cargo_water_kg(
            asteroid_row, phases, p, f, b, config, ctx.cargo_ice_frac))
    d = asteroid_row.get("density_gcm3")
    ops_c = _ops_cost_constants(ops_df)
    pdk = ctx.phase_density_kg_per_L or {}
    s1 = dict(
        density_gcm3=None if d is None or pd.isna(d) else float(d),
        model_isru_feed_budget=bool(config.model_isru_feed_budget),
        reclose_volume_capped_hold=bool(config.reclose_volume_capped_hold),
        launch_capacity_rtol=float(getattr(config, "launch_capacity_rtol", 0.0)),
        repair_settled_overshoot=bool(getattr(config, "repair_settled_overshoot", False)),
        model_launch_liquid_volume=bool(config.model_launch_liquid_volume),
        bulk_value_per_kg=float(bulk_value_per_kg),
        model_cargo_volume=bool(config.model_cargo_volume),
        phase_density=[(str(k), float(v)) for k, v in pdk.items()],
        max_mission_duration_yr=float(config.max_mission_duration_yr),
        model_launch_windows=bool(config.model_launch_windows),
        synodic_yr=float(ctx.synodic_yr),
        model_rig_service_life=bool(config.model_rig_service_life),
        life_yr=float(ops_c[1]), max_trips_raw=float(ops_c[3]),
        model_rig_calendar_cadence=bool(config.model_rig_calendar_cadence),
        model_rig_trip_limit=bool(config.model_rig_trip_limit),
        market_mode=market_mode or _market_mode(config),
        has_markets=markets is not None,
        sell_surplus_at_discount=bool(config.sell_surplus_at_discount),
        surplus_price_fraction=float(config.surplus_price_fraction),
        phases=[(n, float(f), float(pr), float(phase_market_kg(markets, n)),
                 str(phase_market_key(markets, n))) for n, f, pr in (phases or [])],
        model_reliability=bool(config.model_reliability),
        reliability=(tuple(float(v) for v in _ops_reliability_constants(ops_df))
                     if config.model_reliability else (1.0, 0.0, 1.0, 1.0, 1.0)))
    # the cost prologue's fixed keywords (`es_core.mission_cost_prologue`'s;
    # Rust sets the ones each frame computes) and the programme choice's dials
    arch = delivery_architecture(config.delivery_destination)
    body_kg = None
    if config.model_body_resource_budget:
        try:
            body_kg = float(asteroid_row.get("estimated_mass_kg"))
        except (TypeError, ValueError):
            body_kg = None
    s2 = dict(
        ops=ops_c, m_launch=0.0, m_outbound_prop=0.0, m_return_prop=0.0,
        refinery_kg=0.0, isru_plant_kg=0.0, m_dry_return=0.0, m_tank_return=0.0,
        m_tank_outbound=0.0, m_tps=0.0, m_at_asteroid_strict=0.0,
        m_tank_outbound_strict=0.0,
        mission_duration_yr=0.0, processing_power_w=0.0, stay_yr=0.0,
        isru_return=bool(config.use_isru_return_propellant), ep_power_w=0.0,
        power_is_rtg=False, cadence_yr=None, rig_trips=(1, 1, None),
        plant_rated_per_w=1.0, ep_rated_per_w=1.0,
        needs_lander=bool(arch.get("needs_lander")),
        returns_to_earth=bool(arch["returns_to_earth"]),
        charge_insurance=bool(config.charge_insurance),
        charge_tanker_flights=bool(config.charge_tanker_flights),
        escape_direct_launch=bool(getattr(config, "escape_direct_launch", False)),
        charge_faa_event_fee=bool(config.charge_faa_event_fee),
        isru_processing_usd_per_kg=float(config.isru_processing_usd_per_kg),
        mining_hardware_kg=float(config.mining_hardware_kg),
        nre_recurring_overlap_fraction=float(config.nre_recurring_overlap_fraction),
        contingency_fraction=config.contingency_fraction,
        apply_wacc_compounding=bool(config.apply_wacc_compounding),
        model_repeat_manifest=bool(config.model_repeat_manifest),
        model_learning_curve=bool(config.model_learning_curve),
        learning_curve_rate=config.learning_curve_rate,
        model_programme_calendar=config.model_programme_calendar,
        nre_amortization_missions=config.nre_amortization_missions,
        model_rig_calendar_cadence=config.model_rig_calendar_cadence,
        on_profit=bool(_selects_on_profit(config.selection_objective)),
        model_rated_array_cost=bool(config.model_rated_array_cost),
        array_oversize_factor=float(ctx.array_oversize_factor),
        optimise_programme_scale=bool(config.optimise_programme_scale),
        max_fleet_ships=int(config.max_fleet_ships),
        programme_search_steps=int(config.programme_search_steps),
        model_body_resource_budget=bool(config.model_body_resource_budget),
        body_kg=body_kg,
        price_engineered_hold=bool(config.price_engineered_hold),
        prune_dominated_rungs=bool(getattr(config, "prune_dominated_rungs", True)),
        model_reliability_growth=bool(config.model_reliability_growth),
        model_market_wave_clock=bool(config.model_market_wave_clock),
        bound_rel=float(_BOUND_REL),
        # M4: `evaluate_combo`'s own dials (its ratio search)
        beneficiation_recovery=float(config.beneficiation_recovery),
        max_concentration_ratio=float(config.max_concentration_ratio),
        concentration_search_steps=int(config.concentration_search_steps),
        search_concentration_past_purity=bool(config.search_concentration_past_purity),
        config_market_mode=_market_mode(config),
        # calc 1.49.6: the combo bound's regime test
        combo_bound_applies=bool(_combo_bound_applies(config, market_mode)))
    return run, body, extra, s1, s2


def _m3f_combo_dicts(asteroid_row: Row, vehicle: Row, propellant: Row,
                     config: CalcConfig, isru: bool, s1: Dict[str, Any],
                     s2: Dict[str, Any]) -> Tuple[Dict[str, Any], ...]:
    """The per-combo half of `_m3f_handles`: `(combo, s1, s2)`, the body's
    `s1` and `s2` with the vehicle's and propellant's entries added."""
    combo, own1, own2 = _m3f_combo_static(vehicle, propellant, config)
    ratio = (isru_feed_kg_per_kg_propellant(asteroid_row, propellant, config)
             if isru else None)
    if ratio is not None:
        combo["isru_ratio"] = float(ratio)
    return combo, dict(s1, **own1), dict(s2, **own2)


def _m3f_combo_static(vehicle: Row, propellant: Row,
                      config: CalcConfig) -> Tuple[Dict[str, Any], ...]:
    """What `_m3f_combo_dicts` adds that no body changes: the combo's dict
    with no ISRU ratio, and its own entries of `s1` and `s2`.  calc 1.49.15:
    `es_core.LoopGrid` parses these once a run."""
    vconsts = vehicle.get(_VEHICLE_CONSTS_KEY) or _vehicle_consts(vehicle)
    sc = (propellant.get(_SIZING_CONSTS_KEY)
          or _sizing_propellant_consts(propellant, config))
    material = propellant.get("isru_feed_material")
    water = (float(propellant.get("isru_feed_kg_per_kg") or 0.0) if material == "water"
             else WATER_KG_PER_KG_HYDROLOX if material is None else 0.0)
    wh = propellant.get("isru_processing_wh_per_kg")
    combo = dict(
        leo_cap=vconsts[1], dv_penalty=sc[0], thruster_eff_row=sc[1],
        thruster_kg_per_n_row=sc[2], tank_frac=sc[3], isp_s_val=sc[4], boiloff_pct=sc[5],
        isru_ratio=None,
        isru_water_per_kg_prop=water,
        isru_processing_wh=None if wh is None else float(wh))
    s1 = dict(fairing_m3=vconsts[0],
              density_kg_per_L=float(propellant.get("density_kg_per_L") or 0.0))
    s2 = dict(usd_per_kg_to_leo=float(vehicle["usd_per_kg_to_leo"]),
              tanker_flights=int(vehicle.get("tanker_flights_for_escape", 0) or 0),
              list_price_usd=float(vehicle.get("list_price_usd", 0.0) or 0.0),
              cost_per_kg_prop=float(propellant["cost_usd_per_kg"]))
    return combo, s1, s2


def _m3f_handles(asteroid_row: Row, vehicle: Row, propellant: Row,
                 bulk_value_per_kg: float, ops_df: pd.DataFrame,
                 config: CalcConfig, phases, markets, isru: bool,
                 ctx: AsteroidContext, market_mode: Optional[str],
                 refinery) -> Tuple[Dict[str, Any], ...]:
    """What `es_core.M3fHandle` is built from, for one `evaluate_combo`
    (calc 1.49.4): `(run, body, combo, extra, s1, s2)`.

    Each entry is the value `_evaluate_combo_at_ratio` reads, after the
    conversion it applies, so Rust holds it to its exact type; a value it
    cannot take exactly hands the candidate back.  `verify_sections.py --m3f`
    evaluates every Python frame of a live run from these and holds its
    answer to the frame's, bit for bit.  The search builds the same two
    halves through `_m3f_handle`'s cache.
    """
    run, body, extra, s1, s2 = _m3f_body_dicts(
        asteroid_row, bulk_value_per_kg, ops_df, config, phases, markets, ctx,
        market_mode, refinery)
    combo, s1, s2 = _m3f_combo_dicts(asteroid_row, vehicle, propellant, config,
                                     isru, s1, s2)
    return run, body, combo, extra, s1, s2


# One body's handles, for the search (`_m3f_handle`): its key (what they were
# built from, held by reference so no id is reused), its dicts, and a parsed
# `es_core.M3fHandle` per (vehicle, propellant, ISRU).  Cleared by every
# `evaluate_asteroid`, inside which the config cannot change.  calc 1.49.7:
# the body's first handle is parsed whole and every other is derived from it
# (`with_combo`), which parses again only what `_m3f_combo_dicts` adds; the
# others' `run`, `body` and `extra` are the first's own dicts, from here.
_M3F_BODY: Dict[str, Any] = {}


def _m3f_handle(asteroid_row: Row, vehicle: Row, propellant: Row,
                bulk_value_per_kg: float, ops_df: pd.DataFrame,
                config: CalcConfig, phases, markets, isru: bool,
                ctx: AsteroidContext, market_mode: Optional[str], refinery):
    """The `es_core.M3fHandle` one `evaluate_combo`'s candidates are
    evaluated on, from `_M3F_BODY` when this body's and combo's are there."""
    c = _M3F_BODY
    key = (asteroid_row, ops_df, config, phases, markets, ctx, refinery)
    if not (c and all(a is b for a, b in zip(c["key"], key))
            and c["mode"] == market_mode
            and _same_bits(c["bulk"], bulk_value_per_kg)):
        c.clear()
        c.update(key=key, mode=market_mode, bulk=bulk_value_per_kg, combos={},
                 dicts=_m3f_body_dicts(asteroid_row, bulk_value_per_kg, ops_df,
                                       config, phases, markets, ctx, market_mode,
                                       refinery))
    ck = (id(vehicle), id(propellant), bool(isru))
    hit = c["combos"].get(ck)
    if hit is not None and hit[0] is vehicle and hit[1] is propellant:
        return hit[2]
    run, body, extra, s1, s2 = c["dicts"]
    combo, s1, s2 = _m3f_combo_dicts(asteroid_row, vehicle, propellant, config,
                                     isru, s1, s2)
    base = c.get("base")
    if base is not None:
        h = base.with_combo(combo, s1, s2)
    else:
        h = _ES_CORE.M3fHandle(run, body, combo, extra, s1, s2)
        if h.parsed:                # a handle that did not parse derives nothing
            c["base"] = h
    c["combos"][ck] = (vehicle, propellant, h)
    return h


_HANDED_BACK = object()

# calc 1.49.6: the combo bound's key from Rust (`M3fHandle.bound`, the
# handle the combo's candidates are evaluated on); a combo Rust cannot bound
# exactly is bounded by `_combo_key_bound`.  A measurement switch.
_NATIVE_BOUND = True
# [bounded in Rust, by Python], this process
_BOUND_COUNTS = [0, 0]


def _bound_key(asteroid_row, vehicle, propellant, bulk_value_per_kg,
               dv_out_m_s, dv_ret_m_s, ops_df, config, phases, aero, isru,
               ctx, market_mode, tps_frac, markets, refinery, dv_capture_m_s,
               power_mode):
    """`_combo_key_bound(...)[0]`, from Rust where it answers."""
    if (_NATIVE_BOUND and _NATIVE_FRAME and _ES_CORE is not None
            and ctx is not None):
        h = _m3f_handle(asteroid_row, vehicle, propellant, bulk_value_per_kg,
                        ops_df, config, phases, markets, isru, ctx, market_mode,
                        refinery)
        key = h.bound(dict(
            dv_out_m_s=dv_out_m_s, dv_ret_m_s=dv_ret_m_s, aero=aero,
            tps_frac=tps_frac, isru=bool(isru), power_rtg=power_mode == "rtg",
            target_ratio=1.0, beneficiate=None, dv_capture_m_s=dv_capture_m_s,
            relax=False))
        if key is not None:
            _BOUND_COUNTS[0] += 1
            return key
        _BOUND_COUNTS[1] += 1
    return _combo_key_bound(
        asteroid_row, vehicle, propellant, bulk_value_per_kg, dv_out_m_s,
        dv_ret_m_s, ops_df, config, phases, aero, isru, ctx, market_mode,
        tps_frac=tps_frac, power_mode=power_mode)[0]


def _m3f_solve(h, cand: Dict[str, Any]):
    """One candidate through an `es_core.M3fHandle`: its key, None, or
    `_HANDED_BACK` for the Python to evaluate (calc 1.49.4)."""
    hook = _ES_FRAME_HOOK
    res = h.key(cand, trace=hook is not None)
    kind = res[0]
    if kind == "handback":
        _FRAME_COUNTS[1] += 1
        return _HANDED_BACK
    if kind not in ("key", "none"):
        raise RuntimeError("es_core.M3fHandle.key answered %r" % (kind,))
    _FRAME_COUNTS[0] += 1
    if hook is not None:
        hook(res[-1])
    return res[1] if kind == "key" else None


def evaluate_combo(
    asteroid_row:      Row,
    vehicle:           Row,
    propellant:        Row,
    bulk_value_per_kg: float,
    dv_out_m_s:        float,
    dv_ret_m_s:        float,
    ops_df:            pd.DataFrame,
    config:            CalcConfig,
    best_phase_value_per_kg: Optional[float] = None,
    phases:            Optional[List[Tuple[str, float, float]]] = None,
    markets:           Optional[Dict[str, float]] = None,
    aero:              Optional[bool] = None,
    isru:              bool = False,
    rendezvous_apsis:  str = "",
    power_mode:        str  = "solar",
    ctx:               Optional[AsteroidContext] = None,
    market_mode:       Optional[str] = None,
    refinery:          Optional[Tuple[Dict[str, float], float]] = None,
    dv_capture_m_s:    float = 0.0,
    tps_frac:          Optional[float] = None,
    key_only:          bool = False,
) -> Optional[Dict[str, float]]:
    """Best mission for one (asteroid × vehicle × propellant × architecture),
    optimising over how hard to concentrate.  "Best" is `selection_key`, which
    is not simply the highest profit; see there.

    Without beneficiation there is nothing to choose: one solve at ratio 1.0.

    With it, the concentration ratio is a genuine economic decision rather
    than a setting.  Digging more feed raises the grade of the load, but the
    gain SATURATES once the hold is pure best-phase, while the costs do not:
    every extra kilogram of feed still costs dig time (which compounds through
    ops and WACC), processing energy, and the solar array mass to supply it,
    and that array mass comes straight out of the payload budget.

    So the value curve is concave and the cost curve is not, which puts the
    optimum strictly inside the range on most targets.  An earlier version
    drove the ratio to saturation on principle and made cislunar missions
    ~12% worse than not concentrating at all.  This searches instead.

    The search is a coarse sweep from 1.0 to the saturation ratio, refined
    once around the winner.  Both endpoints are always evaluated, so the
    answer can never be worse than either "don't concentrate" or
    "concentrate fully".

    `key_only` (calc 1.49.1) returns the winning candidate's key rather than
    its result; see `_cand_key`.  The search itself is unchanged.  Since calc
    1.49.4 a key-only candidate is evaluated in Rust where it is installed
    (`_NATIVE_FRAME`), from handles built here once for every ratio below.
    """
    native = None
    if (key_only and _NATIVE_FRAME and _ES_CORE is not None and ctx is not None
            and not _KEY_ONLY_AUDIT):
        native = _m3f_handle(asteroid_row, vehicle, propellant, bulk_value_per_kg,
                             ops_df, config, phases, markets, isru, ctx,
                             market_mode, refinery)

    if native is not None and _NATIVE_SEARCH:
        hook = _ES_FRAME_HOOK
        res = native.search(dict(
            dv_out_m_s=dv_out_m_s, dv_ret_m_s=dv_ret_m_s, aero=aero,
            tps_frac=tps_frac, isru=bool(isru), power_rtg=power_mode == "rtg",
            target_ratio=1.0, beneficiate=None, dv_capture_m_s=dv_capture_m_s,
            relax=False), trace=hook is not None)
        if res[0] in ("key", "none"):
            _FRAME_COUNTS[0] += res[2] if res[0] == "key" else res[1]
            _FRAME_COUNTS[2] += 1
            if hook is not None:
                hook(res[-1])
            return res[1] if res[0] == "key" else None
        if res[0] != "handback":
            raise RuntimeError("es_core.M3fHandle.search answered %r" % (res[0],))
        _FRAME_COUNTS[3] += 1

    def solve(r, b=True):
        """One candidate: Rust's key where it answers, else the Python."""
        if native is not None:
            res = _m3f_solve(native, dict(
                dv_out_m_s=dv_out_m_s, dv_ret_m_s=dv_ret_m_s, aero=aero,
                tps_frac=tps_frac, isru=bool(isru), power_rtg=power_mode == "rtg",
                target_ratio=r, beneficiate=b, dv_capture_m_s=dv_capture_m_s,
                relax=False))
            if res is not _HANDED_BACK:
                return res
        return _evaluate_combo_at_ratio(
            asteroid_row, vehicle, propellant, bulk_value_per_kg,
            dv_out_m_s, dv_ret_m_s, ops_df, config,
            best_phase_value_per_kg=best_phase_value_per_kg,
            phases=phases, target_ratio=r, beneficiate=b, markets=markets,
            market_mode=market_mode,
            aero=aero, isru=isru, rendezvous_apsis=rendezvous_apsis,
            power_mode=power_mode, ctx=ctx, refinery=refinery,
            dv_capture_m_s=dv_capture_m_s, tps_frac=tps_frac,
            key_only=key_only,
        )

    if not config.use_beneficiation:
        return solve(1.0, False)

    # Baseline: don't concentrate at all.  Not the same as concentrating at
    # ratio 1.0; that would still pay the separation recovery loss, the
    # processing energy and the array mass for no grade improvement.
    # Including it makes beneficiation an OPTION rather than an obligation,
    # so the answer can never be worse than simply scooping and leaving.
    best = solve(1.0, False)
    best_key = selection_key(best, config)
    best_r = 1.0
    # v1.27.0.  The coarse winner among the candidates priced WITHOUT a
    # settle-up repair, which is exactly v1.26.0's coarse winner: a candidate
    # that fit is untouched by the repair, and one that was repaired was None
    # before.  Refining around it as well as around the overall winner means
    # every candidate v1.26.0 priced is still priced, so the repair can only
    # add options and no row gets worse.  Measured before this: 23 of 1,840
    # mars_surface rows up to 5.3% worse, every one a refinement neighbourhood
    # that had moved to a repaired rung.  With the repair off the two winners
    # are always the same rung and the search is v1.26.0's to the bit.
    old_found = (best is not None and not best.get("settle_repairs", 0)
                 and not best.get("sizing_damped", 0))
    old_key = best_key if old_found else (-np.inf, -np.inf)
    old_r = 1.0
    # v1.28.0, the same argument one release on.  A candidate the sizing loop
    # did not have to damp is priced exactly as v1.27.0 priced it, and one it
    # did damp was None in v1.27.0, so the best UNDAMPED rung is v1.27.0's
    # overall coarse winner.  Refining around it too keeps every candidate
    # v1.27.0 priced in the search, so the damping can only add options.
    # calc 1.50.0, the same argument again: a candidate the last repair rescued
    # (`finish_settle_repairs`) was None before, so the undamped winner and
    # `ex_r`, the overall one, are taken among the others.
    ex_found = best is not None and _exact(best)
    ex_key = best_key if ex_found else (-np.inf, -np.inf)
    ex_r = 1.0
    und_found = ex_found and not best.get("sizing_damped", 0)
    und_key = best_key if und_found else (-np.inf, -np.inf)
    und_r = 1.0

    r_max = saturation_ratio(
        phases or [], config.beneficiation_recovery, config.max_concentration_ratio,
    )

    def _past_purity(best, best_key):
        """The ratios above `r_max`, the purity bound.

        After the usual grid and apart from it, so no ratio it priced moves.
        Searched under `unbounded` as well as `capacity_cap` since calc
        1.45.0: `verify.py` check 7 holds a capped run to never beating the
        unbounded one, which needs both to search the same ratios, and the
        unbounded run does find better missions up here.
        """
        top = float(config.max_concentration_ratio)
        if (not config.search_concentration_past_purity or top <= r_max
                or _market_mode(config) not in ("capacity_cap", "unbounded")):
            return best
        lo = max(1.0, r_max)
        n = max(2, int(config.concentration_search_steps))
        step = (top / lo) ** (1.0 / (n - 1))
        best_past, past_key = None, (-np.inf, -np.inf)
        ex_past, ex_past_key = None, (-np.inf, -np.inf)
        for r in [lo * step ** i for i in range(1, n)]:
            res = solve(r)
            key = selection_key(res, config)
            if res is not None and key > past_key:
                best_past, past_key = r, key
            if res is not None and _exact(res) and key > ex_past_key:
                ex_past, ex_past_key = r, key
            if res is not None and key > best_key:
                best_key, best = key, res
        for centre in ([ex_past] if ex_past is not None else []) + (
                [best_past] if best_past != ex_past else []):
            for r in (centre / (step ** 0.5), centre * (step ** 0.5)):
                if lo <= r <= top:
                    res = solve(r)
                    key = selection_key(res, config)
                    if res is not None and key > best_key:
                        best_key, best = key, res
        return best

    if r_max <= 1.0:
        return _past_purity(best, best_key)

    # Coarse sweep, geometric so the cheap end is sampled as finely as the
    # expensive end.  Endpoints included explicitly.
    n = max(2, int(config.concentration_search_steps))
    candidates = [r_max ** (i / (n - 1)) for i in range(n)]

    for r in candidates:
        res = solve(r)
        key = selection_key(res, config)
        if res is not None and key > best_key:
            best_key, best, best_r = key, res, r
        if (res is not None and not res.get("settle_repairs", 0)
                and not res.get("sizing_damped", 0) and key > old_key):
            old_found, old_key, old_r = True, key, r
        if res is not None and _exact(res) and key > ex_key:
            ex_found, ex_key, ex_r = True, key, r
        if (res is not None and _exact(res)
                and not res.get("sizing_damped", 0) and key > und_key):
            und_found, und_key, und_r = True, key, r

    # One refinement pass around the winner, on the same geometric spacing,
    # and around the unrepaired and the undamped winners too when either is a
    # different rung.  The order is v1.27.0's, with the undamped winner (its
    # overall winner) in the slot its overall winner held, so a search that
    # damped nothing walks exactly the ratios v1.27.0 walked.
    if best is not None and n > 2:
        step = r_max ** (1.0 / (n - 1))
        if not ex_found:
            ex_r = best_r
        if not und_found:
            und_r = ex_r
        centres = [old_r, und_r] if (old_found and old_r != und_r) else [und_r]
        for r in (ex_r, best_r):
            if r not in centres:
                centres.append(r)
        for centre in centres:
            for r in (centre / (step ** 0.5), centre * (step ** 0.5)):
                if not (1.0 <= r <= r_max):
                    continue
                res = solve(r)
                key = selection_key(res, config)
                if res is not None and key > best_key:
                    best_key, best = key, res
    return _past_purity(best, best_key)


_PHASE_DENSITIES: Tuple[Optional[pd.DataFrame], Dict[str, float]] = (None, {})


def phase_densities(minerals: pd.DataFrame) -> Dict[str, float]:
    """Each mineral's density (kg/L), for those that state one.

    calc 1.49.15: built once per table, held by reference as `_OPS_CACHE`
    holds its own, since every body of a run reads the one table.  The dict is
    shared: nothing writes to it.
    """
    global _PHASE_DENSITIES
    if _PHASE_DENSITIES[0] is not minerals:
        density = pd.to_numeric(minerals["density_gcm3"], errors="coerce")
        _PHASE_DENSITIES = (minerals, {
            name: float(rho) for name, rho in zip(minerals["name"], density)
            if np.isfinite(rho) and rho > 0})
    return _PHASE_DENSITIES[1]


def _row_to_dict(row: Row) -> Dict[str, Any]:
    """A catalog row as a plain dict, for the inner search.

    Every consumer of an asteroid / vehicle / propellant row in this module
    reads it with `.get(key)` or `[key]` and nothing else, and a dict serves
    both identically -- but pandas resolves each one through the index
    machinery at ~5 us a lookup.  The search does roughly 7,400 of them per
    asteroid (77 vehicle x propellant combos x the architecture and
    concentration axes), which measured at ~38% of total runtime: a third of
    the run was spent re-deriving positions in an index that never changes.

    Converting once per row and then hitting a hash table costs one to_dict()
    and buys all of it back.

    This is value-preserving, not merely close.  `Series.to_dict()` unboxes
    numpy scalars to their Python equivalents -- np.float64 to float, np.int64
    to int -- and np.float64 IS a C double, so every downstream `float(...)`,
    `math.exp`, and comparison sees the identical bit pattern.  Verified by
    diffing a full catalog CSV against the pre-change output.

    Already-dict rows (the parallel workers hand these back and forth) are
    returned as-is rather than copied; nothing in the search mutates a row.
    """
    if isinstance(row, dict):
        return row
    return row.to_dict()


def _truthy(series: pd.Series, default: bool) -> pd.Series:
    """Boolean coercion that survives a CSV round-trip.

    These flags reach Module 4 through a file, and the round-trip is only
    lossless while every row states the column: pandas then infers dtype bool
    and `.astype(bool)` is correct.  Add ONE row that omits it and the column
    comes back as object, at which point `.astype(bool)` reads the *string*
    "False" as True and NaN as True, so a propellant that cannot fly this
    mission profile would silently rejoin the search, and nothing would say so.

    That is the failure mode this repo keeps finding: a guard that turns a
    wrong answer into a quiet one.  Parse the strings, and let `default` decide
    what a MISSING value means rather than letting truthiness decide it.
    """
    if series.dtype == bool:
        return series
    parsed = series.map(
        lambda v: v if isinstance(v, (bool, np.bool_))
        else (None if v is None or (isinstance(v, float) and pd.isna(v))
              else str(v).strip().lower() in ("true", "1", "yes", "t"))
    )
    return parsed.fillna(default).astype(bool)


def candidate_combos(
    catalogs: Dict[str, pd.DataFrame],
    config:   CalcConfig,
) -> List[Tuple[Dict[str, Any], Dict[str, Any]]]:
    """Every (vehicle, propellant) pair that passes the CalcConfig filters.

    The filters depend only on `config`, never on the asteroid, so the whole
    cross-join is built once per run and reused for every row.  Doing it
    inside the per-asteroid loop re-ran two DataFrame copies plus ~88
    `iterrows()` Series constructions for each of N asteroids.

    Rows come back as dicts (v1.10.1) -- see _row_to_dict.  These are also
    what gets shipped to the parallel workers, and a dict pickles far more
    cheaply than a Series.
    """
    vdf = catalogs["vehicles"]
    if config.operational_vehicles_only and "status" in vdf.columns:
        vdf = vdf[vdf["status"] == "operational"]
    # v1.11.0.  Module 3 v1.9.0 added lunar-origin launch systems (a mass
    # driver and an elevator) whose $/kg is an order of magnitude below any
    # rocket.  They are unreachable here for a structural reason rather than a
    # maturity one: this module departs from Earth, and their payload columns
    # are ANNUAL THROUGHPUT rather than per-launch mass, so reading them would
    # not merely be optimistic, it would be a unit error.
    if "origin" in vdf.columns:
        vdf = vdf[vdf["origin"] == "earth_surface"]
    # ── Launch acceleration (v1.12.0) ────────────────────────────────────────
    # Module 3 added `max_accel_g` in v1.9.0 specifically to disqualify the
    # kinetic launchers, and said so in the column's own documentation; "it is
    # in this table because it is DISQUALIFYING for the kinetic launchers", 
    # and then nothing read it.  The gate was maturity alone, which happens to
    # exclude them today only because SpinLaunch and the light-gas gun are
    # tagged `concept`.  Flip `operational_vehicles_only` off and a 10,000 g
    # slingshot at $6,250/kg enters the search and wins on price, because
    # nothing in this module knows it would powder the mining rig.
    #
    # That is not a cost trade.  Spacecraft structures qualify to single-digit
    # g; the kinetic launchers run 10,000-30,000 g and StarTram 30 g.  They can
    # pass propellant, water and steel billets, and they destroy every optic,
    # reaction wheel, radio and rig in the catalog.  A launcher that can lift
    # only consumables genuinely changes a mining programme's economics, but
    # this pipeline flies ONE manifest and cannot express the split, so the
    # honest answer is to exclude them rather than to fly hardware on them.
    if "max_accel_g" in vdf.columns:
        accel = pd.to_numeric(vdf["max_accel_g"], errors="coerce")
        # NaN passes: a row that does not state its acceleration is an ordinary
        # rocket by omission, not a railgun.  Same defensive default as the
        # rest of the Module 3 reads.
        vdf = vdf[~(accel > config.max_payload_accel_g)]
    if config.candidate_vehicles is not None:
        vdf = vdf[vdf["name"].isin(config.candidate_vehicles)]

    pdf = catalogs["propellants"]
    # ── Propellant gating (v1.11.0) ──────────────────────────────────────────
    # Three filters, and only the first is about maturity.  The other two are
    # about whether a propellant can fly THIS mission profile at all, and they
    # apply regardless of how flight-proven it is:
    #
    #   restartable    An asteroid return fires its second burn years after the
    #                  first.  A solid motor cannot be relit, so APCP is
    #                  excluded permanently despite being TRL 9.
    #   propellantless A sail has no mass ratio, so the rocket equation reports
    #                  that it moves any payload for free.  Real sails run
    #                  ~0.1 mm/s² and fall as 1/r²; sizing one needs a
    #                  thrust-limited trajectory solver this module does not
    #                  have.  Excluded rather than allowed to report infinity.
    if config.operational_propellants_only and "status" in pdf.columns:
        pdf = pdf[pdf["status"] == "operational"]
    elif "status" in pdf.columns:
        pdf = pdf[pdf["status"] != "retired"]
    if "restartable" in pdf.columns:
        pdf = pdf[_truthy(pdf["restartable"], default=True)]
    if "propellantless" in pdf.columns:
        pdf = pdf[~_truthy(pdf["propellantless"], default=False)]
    if config.candidate_propellants is not None:
        pdf = pdf[pdf["name"].isin(config.candidate_propellants)]

    propellant_rows = [_row_to_dict(row) for _, row in pdf.iterrows()]
    # v1.14.1: the four scalars the candidate pre-filter needs depend only on
    # the propellant row and the config, so they are derived here, once per
    # run, on the same dict every asteroid will read, rather than re-parsed out
    # of the row for each of the ~1.4 billion (asteroid × candidate) tuples a
    # full catalog produces.  Stashed on the row itself so it crosses the worker
    # boundary with everything else; `_PREFILTER_CONSTS_KEY` is private and
    # nothing else in the module reads it.
    for propellant in propellant_rows:
        propellant[_PREFILTER_CONSTS_KEY] = _prefilter_propellant_consts(
            propellant, config)
        # v1.14.2: and the six the SIZING path needs, for the same reason and
        # by the same route.  See `_sizing_propellant_consts`.
        propellant[_SIZING_CONSTS_KEY] = _sizing_propellant_consts(
            propellant, config)
        # v1.17.5: and the ISRU feed pair, for the same reason and by the same
        # route.  See `_isru_propellant_consts`.
        propellant[_ISRU_CONSTS_KEY] = _isru_propellant_consts(propellant)
    vehicle_rows = [_row_to_dict(v) for _, v in vdf.iterrows()]
    for vehicle in vehicle_rows:
        vehicle[_VEHICLE_CONSTS_KEY] = _vehicle_consts(vehicle)
    return [
        (vehicle, propellant)
        for vehicle in vehicle_rows
        for propellant in propellant_rows
    ]


# ── The ladder is a function of `trips` and the config  (v1.17.6) ──────────
# `programme_options` builds ~42 tuples, and `fleet_refinement` its four more,
# once per SURVIVING CANDIDATE: 10,741 times on a 150-row beneficiated+searched
# sample, for a list whose only asteroid-dependent input is `trips`, which is
# `min(life / stay, max_trips)` and therefore one of a handful of small
# integers.  Together they measured ~3.6% of that cell.
#
# The sorted fleet ladder the refinement pass needs is derived from the same
# tuples (`sorted({f for _n, f, _w in programmes})`), so it is cached alongside
# rather than rebuilt per candidate.
#
# ⚠️  Private, and `programme_options` is untouched.  That function is the
# single readable statement of the search's shape and the entry point for
# anyone outside this loop; this only stops the loop asking it the same
# question 10,741 times.
#
# ⚠️  The lists are shared, not copied, and nothing may mutate them; both are
# iterated and indexed and nothing more.  Keyed on the config VALUES the two
# functions read rather than on `id(config)`, so a config edited between runs
# is answered correctly (the same argument `_selects_on_profit` makes).
_PROGRAMME_LADDER_CACHE: Dict[Tuple[Any, ...],
                              Tuple[List[Tuple[int, int, int]], List[int]]] = {}
_FLEET_REFINEMENT_CACHE: Dict[Tuple[int, Tuple[int, ...]], List[int]] = {}


def _programme_ladder_cached(
    rig_trips: Optional[Tuple[int, int, Optional[int]]], config: CalcConfig,
    market_mode: Optional[str] = None,
) -> Tuple[List[Tuple[int, int, int]], List[int]]:
    """`(programme_options(...), sorted fleet ladder)`, memoised.

    `market_mode` arrives resolved from `_evaluate_combo_at_ratio`, which has
    already paid for it; deriving it again here doubled the hot-path cost this
    release introduced.  None means "derive it", for a standalone caller.
    """
    if market_mode is None:
        market_mode = _market_mode(config)
    key = (rig_trips[0] if rig_trips is not None else None,
           int(config.nre_amortization_missions),
           bool(config.model_programme_calendar),
           bool(config.optimise_programme_scale),
           int(config.max_fleet_ships),
           int(config.programme_search_steps),
           # v1.21.0: `single_mission` collapses the ladder to one rung, so the
           # market model is part of what this memo answers.  A memo keyed on
           # the config VALUES a function reads, never on `id(config)`.
           market_mode)
    hit = _PROGRAMME_LADDER_CACHE.get(key)
    if hit is None:
        programmes = programme_options(rig_trips, config, market_mode)
        hit = _PROGRAMME_LADDER_CACHE[key] = (
            programmes, sorted({f for _n, f, _w in programmes}))
    return hit


def _fleet_refinement_cached(f_best: int, ladder: List[int]) -> List[int]:
    """`fleet_refinement(f_best, ladder, ladder[0], ladder[-1])`, memoised."""
    key = (f_best, tuple(ladder))
    hit = _FLEET_REFINEMENT_CACHE.get(key)
    if hit is None:
        hit = _FLEET_REFINEMENT_CACHE[key] = fleet_refinement(
            f_best, ladder, ladder[0], ladder[-1])
    return hit


def _prefilter_probe(
    asteroid_row: Row,
    combos:       List[Tuple[Dict[str, Any], Dict[str, Any]]],
    ops_df:       pd.DataFrame,
    config:       CalcConfig,
) -> Tuple[int, int, int]:
    """(considered, past stage 1, past stage 2) for one asteroid.

    Mirrors the loop nest in `evaluate_asteroid` exactly, same axes, same
    order, same two tests, so the printed rate describes the search that is
    about to run rather than an approximation of it.  Counts stop above the
    power-source loop, so these are architectures, not evaluator calls.
    Diagnostic only; nothing in the pipeline consumes the answer.
    """
    ctx = asteroid_context(asteroid_row, ops_df, config)
    if ctx is None:
        return 0, 0, 0               # no usable mass: nothing is searched
    window_wait_yr = ctx.window_wait_yr

    dv_options   = asteroid_dv_options(asteroid_row, config)
    isru_allowed = (config.use_isru_return_propellant
                    and config.optimise_architecture_per_asteroid)

    seen = past_first = kept = 0
    for vehicle, propellant in combos:
        isru_modes = [False]
        if config.use_isru_return_propellant and isru_feed_kg_per_kg_propellant(
                asteroid_row, propellant, config) is not None:
            isru_modes = [False, True] if isru_allowed else [True]
        pf_consts     = propellant.get(_PREFILTER_CONSTS_KEY)
        sizing_consts = propellant.get(_SIZING_CONSTS_KEY)
        vconsts       = vehicle.get(_VEHICLE_CONSTS_KEY)
        _fairing, leo_cap, leo_ok = (vconsts if vconsts is not None
                                     else _vehicle_consts(vehicle))
        for dv_opt in dv_options:
            dv_out = float(dv_opt["dv_out_m_s"])
            dv_ret = float(dv_opt["dv_ret_m_s"])
            dv_tps = float(dv_opt.get("tps_frac", config.heat_shield_frac_of_payload)
                           if bool(dv_opt["aero"]) else 0.0)
            for isru in isru_modes:
                seen += 1
                # `_combo_can_close` rather than the split form the search uses
                # (v1.14.2): this is a diagnostic, it runs once per asteroid, and
                # composing the two halves here would put a third copy of the
                # test in the file.  The one-call form is defined as exactly that
                # composition, so the rate it reports is still the search's.
                if (pf_consts is None or not leo_ok
                        or not _combo_can_close(
                            leo_cap, pf_consts, dv_out, dv_ret, dv_tps,
                            isru, window_wait_yr, config)):
                    continue
                past_first += 1
                if sizing_consts is None or _closes_carrying_its_own_stage(
                        leo_cap, sizing_consts, ctx.ops,
                        ctx.solar_w_per_kg, ctx.structure_frac,
                        window_wait_yr, dv_out, dv_ret, dv_tps,
                        isru, config):
                    kept += 1
    return seen, past_first, kept


def _format_payload_mix(payload_mix: Dict[str, float]) -> str:
    """The `payload_mix` column's text: phases by mass, heaviest first.

    The expression `_evaluate_combo_at_ratio` used to build for every
    candidate, moved here unchanged so only the winner pays for it.
    """
    return (
        "; ".join(f"{k} {v:,.0f}kg" for k, v in
                  sorted(payload_mix.items(), key=lambda kv: -kv[1]))
        if payload_mix else ""
    )


# ─────────────────────────────────────────────────────────────────────────────
# calc 1.49.8: the combo loop in Rust (L2 of rust/es_core/COMBO_LOOP.md)
# ─────────────────────────────────────────────────────────────────────────────
# `evaluate_asteroid`'s loop over (vehicle x propellant x Delta-v option x ISRU
# x power source) runs as one `es_core.LoopGrid.run` per body, in the same
# order with the same caches and comparisons.  Whatever Rust cannot answer
# exactly it asks of the callbacks below, each of which runs what the loop
# runs for that combo, so counts, answers and exceptions are the loop's.  It
# runs only where every name the loop calls is still this module's own and
# nothing is traced or audited (`_native_loop_applies`): a harness that
# rebinds any of them, check 8 among them, gets the Python loop it wraps.
# A measurement switch, read per body, never a fallback.
_NATIVE_LOOP = True
# The run's grid (`_native_loop_grid`): the combos it was built from and every
# object it read, held so that no id is reused while it is cached.
_LOOP_GRID: Dict[str, Any] = {}


def _native_loop_grid(combos, config):
    """`es_core.LoopGrid` for this run's `combos`, and its propellants in the
    order the grid indexes them; rebuilt whenever anything it read changed."""
    s1 = (G0_M_S2, bool(config.model_tank_mass),
          bool(config.model_propellant_boiloff),
          float(config.station_keeping_floor_yr),
          max(0.0, float(config.return_structure_frac_of_payload)),
          float(config.return_vehicle_dry_kg), float(config.mining_hardware_kg))
    g = _LOOP_GRID
    if (g.get("combos") is combos and g["s1"] == s1
            and _ES_CORE.LoopGrid.current(
                g["pconsts"], g["vconsts"], _PREFILTER_CONSTS_KEY,
                _SIZING_CONSTS_KEY, _VEHICLE_CONSTS_KEY)):
        return g["grid"], g["props"]
    props: List[Dict[str, Any]] = []
    index: Dict[int, int] = {}
    vseen: Dict[int, Any] = {}
    spec = []
    for vehicle, propellant in combos:
        pi = index.get(id(propellant))
        if pi is None:
            # as the loop does on a propellant's first appearance
            if _PREFILTER_CONSTS_KEY not in propellant:
                propellant[_PREFILTER_CONSTS_KEY] = _prefilter_propellant_consts(
                    propellant, config)
            pi = index[id(propellant)] = len(props)
            props.append(propellant)
        vconsts = vehicle.get(_VEHICLE_CONSTS_KEY)
        if vconsts is None:
            vconsts = vehicle[_VEHICLE_CONSTS_KEY] = _vehicle_consts(vehicle)
        vseen.setdefault(id(vehicle), (vehicle, vconsts))
        spec.append((pi, vconsts[1], bool(vconsts[2])))
    pconsts = [(q, q.get(_PREFILTER_CONSTS_KEY), q.get(_SIZING_CONSTS_KEY))
               for q in props]
    grid = _ES_CORE.LoopGrid(spec, [(a, b) for _q, a, b in pconsts], s1,
                             [_m3f_combo_static(v, q, config) for v, q in combos])
    g.clear()
    g.update(combos=combos, s1=s1, pconsts=pconsts,
             vconsts=list(vseen.values()), grid=grid, props=props)
    return grid, props


# calc 1.49.17: what a run's bodies share, parsed once (`_native_run`): the
# config's values (a copy, compared by value, since a harness may set a field
# between cells), the tables they were read with, held so no id is reused, one
# parsed handle, and each phase's (ceiling, market).
_NATIVE_RUN: Dict[str, Any] = {}


def _native_run(asteroid_row, combos, config, bulk_value, ops_df, phases,
                markets, ctx, market_mode, refinery):
    """This run's `_NATIVE_RUN`, rebuilt whenever anything it read changed."""
    c = _NATIVE_RUN
    if (c and c["ops_df"] is ops_df and c["markets"] is markets
            and c["dens"] is ctx.phase_density_kg_per_L
            and c["mode"] == market_mode and c["ops"] == ctx.ops
            and c["config"] == vars(config)):
        return c
    vehicle, propellant = combos[0]
    h = _ES_CORE.M3fHandle(*_m3f_handles(
        asteroid_row, vehicle, propellant, bulk_value, ops_df, config, phases,
        markets, False, ctx, market_mode, refinery))
    c.clear()
    c.update(ops_df=ops_df, markets=markets, dens=ctx.phase_density_kg_per_L,
             mode=market_mode, ops=ctx.ops, config=dict(vars(config)),
             handle=h if h.parsed else None, by_phase={})
    return c


def _native_body(asteroid_row, combos, config, bulk_value, ops_df, phases,
                 markets, ctx, market_mode, refinery):
    """The body's `es_core.M3fHandle`, derived from the run's: what
    `_m3f_body_dicts` reads off the body and nothing it reads off the config
    or a table.  None where Python must build it (`_m3f_handle`)."""
    if not combos:
        return None
    run = _native_run(asteroid_row, combos, config, bulk_value, ops_df, phases,
                      markets, ctx, market_mode, refinery)
    if run["handle"] is None or type(phases) is not list:
        return None
    by_phase = run["by_phase"]
    for n, _f, _p in phases:
        if n not in by_phase:
            by_phase[n] = (float(phase_market_kg(markets, n)),
                           str(phase_market_key(markets, n)))
    rec, ice = config.beneficiation_recovery, ctx.cargo_ice_frac
    d = asteroid_row.get("density_gcm3")
    body_kg = None
    if config.model_body_resource_budget:
        try:
            body_kg = float(asteroid_row.get("estimated_mass_kg"))
        except (TypeError, ValueError):
            body_kg = None
    return run["handle"].with_body(
        (ctx.mineable_kg, ctx.throughput_cap_kg, ctx.structure_frac,
         ctx.window_wait_yr, ctx.solar_w_per_kg, ctx.plant_w_per_kg_solar, ice,
         (refinery, phases, rec),
         None if d is None or pd.isna(d) else float(d), float(bulk_value),
         float(ctx.synodic_yr), float(ctx.array_oversize_factor), body_kg,
         lambda p, f: _hold_refining(refinery, phases, p, f, True, rec),
         lambda p, f: _hold_refining(refinery, phases, p, f, False, rec),
         lambda p, f: _cargo_water_kg(asteroid_row, phases, p, f, True, config, ice),
         lambda p, f: _cargo_water_kg(asteroid_row, phases, p, f, False, config, ice)),
        by_phase)


def _native_loop(asteroid_row, combos, config, dv_resolved, power_modes,
                 bound_on, window_wait_yr, prefilter2, ctx, isru_allowed,
                 bulk_value, ops_df, phases, markets, market_mode, refinery,
                 best_phase_value):
    """`evaluate_asteroid`'s combo loop through `es_core.LoopGrid.run`:
    `(best_key, best, won)` as the loop leaves them."""
    grid, props = _native_loop_grid(combos, config)
    # the loop's `isru_modes`, per propellant in first-appearance order
    # calc 1.49.17: the body's water fraction read once, not once a propellant
    if not config.use_isru_return_propellant:
        isru_ratios = [None] * len(props)
    else:
        isru_ratios, water = [], None
        for propellant in props:
            consts = propellant.get(_ISRU_CONSTS_KEY, _UNSET)
            if consts is _UNSET:
                ratio = isru_feed_kg_per_kg_propellant(
                    asteroid_row, propellant, config)
            elif consts is None:
                ratio = None
            else:
                if water is None and consts[0] != "regolith":
                    water = _row_water_fraction(asteroid_row)
                ratio = _isru_feed_ratio(consts, water, config)
            isru_ratios.append(None if ratio is None else float(ratio))
    flown = [False, True] if isru_allowed else [True]
    isru_modes = [[False] if r is None else flown for r in isru_ratios]

    def handle(ci, isru):
        """The combo's search handle, built by `_m3f_handle` as the Python loop builds it."""
        vehicle, propellant = combos[ci]
        return _m3f_handle(asteroid_row, vehicle, propellant, bulk_value,
                           ops_df, config, phases, markets, isru, ctx,
                           market_mode, refinery)

    def stage1(ci, di, isru):
        """Stage 1 of the pre-filter in Python, for a case Rust hands back (a zero divisor or an overflow)."""
        vehicle, propellant = combos[ci]
        _i, dv_out, dv_ret, dv_tps, _a, _ap, _c = dv_resolved[di]
        terms = _combo_close_terms(
            propellant.get(_PREFILTER_CONSTS_KEY), dv_out, dv_ret, dv_tps,
            isru, window_wait_yr, config)
        return terms is not None and _closes_with(
            vehicle[_VEHICLE_CONSTS_KEY][1], terms)

    def stage2(ci, di, isru):
        """Stage 2 of the pre-filter (`_closes_stage2`), as the Python loop calls it."""
        vehicle, propellant = combos[ci]
        _i, dv_out, dv_ret, dv_tps, _a, _ap, _c = dv_resolved[di]
        return _closes_stage2(
            prefilter2, vehicle[_VEHICLE_CONSTS_KEY][1],
            propellant.get(_SIZING_CONSTS_KEY), ctx.ops, ctx.solar_w_per_kg,
            ctx.structure_frac, window_wait_yr, dv_out, dv_ret, dv_tps,
            isru, config)

    def bound(ci, di, isru, pm):
        """The combo's bound (`_bound_key`), as the Python loop calls it."""
        vehicle, propellant = combos[ci]
        _i, dv_out, dv_ret, dv_tps, dv_aero, _ap, dv_capture = dv_resolved[di]
        return _bound_key(
            asteroid_row, vehicle, propellant, bulk_value, dv_out, dv_ret,
            ops_df, config, phases, dv_aero, isru, ctx, market_mode, dv_tps,
            markets, refinery, dv_capture, power_modes[pm])

    def combo(ci, di, isru, pm):
        """One candidate through `evaluate_combo` (key only), as the Python loop evaluates it."""
        vehicle, propellant = combos[ci]
        _i, dv_out, dv_ret, dv_tps, dv_aero, dv_apsis, dv_capture = dv_resolved[di]
        result = evaluate_combo(
            asteroid_row, vehicle, propellant,
            bulk_value, dv_out, dv_ret,
            ops_df, config,
            best_phase_value_per_kg=best_phase_value,
            phases=phases, markets=markets,
            market_mode=market_mode,
            aero=dv_aero, isru=isru,
            rendezvous_apsis=dv_apsis,
            power_mode=power_modes[pm], ctx=ctx,
            refinery=refinery, dv_capture_m_s=dv_capture,
            tps_frac=dv_tps, key_only=True,
        )
        if result is None:
            return None
        return (result, selection_key(result, config))

    best_key, best, won_i, counts = grid.run(
        isru_modes, dv_resolved, [m == "rtg" for m in power_modes], bound_on,
        window_wait_yr, prefilter2, ctx.ops, ctx.solar_w_per_kg,
        ctx.structure_frac, handle, stage1, stage2, bound, combo, isru_ratios,
        _native_body(asteroid_row, combos, config, bulk_value, ops_df, phases,
                     markets, ctx, market_mode, refinery))
    _PREFILTER_COUNTS[0] += counts[0]
    _BOUND_COUNTS[0] += counts[1]
    _FRAME_COUNTS[0] += counts[2]
    _FRAME_COUNTS[2] += counts[3]
    won = None
    if won_i is not None:
        ci, di, isru, pm = won_i
        vehicle, propellant = combos[ci]
        _i, dv_out, dv_ret, dv_tps, dv_aero, dv_apsis, dv_capture = dv_resolved[di]
        won = (vehicle, propellant, dv_out, dv_ret, dv_aero,
               isru, dv_apsis, power_modes[pm], dv_capture, dv_tps)
    return best_key, best, won


def evaluate_asteroid(
    asteroid_row: Row,
    catalogs:     Dict[str, pd.DataFrame],
    config:       CalcConfig,
    combos:       Optional[List[Tuple[Dict[str, Any], Dict[str, Any]]]] = None,
) -> Optional[dict]:
    """Pick the highest-profit mission for one asteroid.

    The search space is (vehicle × propellant × return mode × propellant
    sourcing × concentration ratio), and every axis of it is resolved for THIS
    asteroid.  v1.10.0 added the last two architecture axes: before it, the
    return mode and whether to make propellant on site were set once for the
    whole catalog, which meant a body whose best mission was an aerocaptured
    return was flown propulsively, or vice versa, purely because of what some
    other asteroid needed.

    Returns a single result dict (best mission) or None if nothing is viable.

    `combos` is the precomputed candidate cross-join from candidate_combos().
    Left as None it is rebuilt per call, correct but slow, so the main loop
    builds it once and passes it in.

    `asteroid_row` may be a Series or a dict; it is normalised to a dict here,
    once, because the search below reads it thousands of times.
    """
    # the search's handle cache holds one body (`_m3f_handle`)
    _M3F_BODY.clear()
    asteroid_row = _row_to_dict(asteroid_row)

    minerals = catalogs["minerals"]
    ops_df   = catalogs["ops"]

    # Bulk $/kg for this asteroid's blended composition
    bulk_value = asteroid_bulk_value_usd_per_kg(asteroid_row, minerals)
    if bulk_value <= 0:
        return None

    # Everything about this BODY that the mission search would otherwise
    # re-derive per candidate: mineable mass, throughput cap, launch-window
    # wait, ops constants, dark period, eclipse-corrected specific power
    # (v1.14.1).  None means no usable mass, which no candidate could rescue.
    ctx = asteroid_context(asteroid_row, ops_df, config)
    if ctx is None:
        return None
    if config.model_cargo_volume:
        ctx = ctx._replace(phase_density_kg_per_L=phase_densities(minerals))
    # v1.34.0: a body measured to spin faster than its lift period has no loose
    # regolith to dig, so no candidate is flown to it.  Read only when the flag
    # is on, so a default run takes no new branch.
    if config.model_spin_limit:
        lift_period_h = spin_lift_period_h(asteroid_row.get("density_gcm3"))
        if spin_limited(asteroid_row.get("rotation_period_h"), lift_period_h):
            return None
    # Purity bound for beneficiation, the richest concentrate obtainable.
    # Computed once per asteroid rather than per combo; it depends only on
    # composition and prices.
    # Phase table for the load optimiser, and the purity ceiling for reporting.
    # Both depend only on composition and prices, so compute once per asteroid
    # rather than once per (vehicle x propellant) combo.
    # v1.7.0: the phase table is needed even without beneficiation, because
    # the market model prices each commodity in the haul separately.
    phases  = asteroid_phase_table(asteroid_row, minerals)
    markets = market_table(minerals)
    # v1.25.0: per-body, so resolved once here rather than per candidate.
    refinery = asteroid_refinery(asteroid_row, minerals)
    # v1.21.0.  A per-RUN config value, resolved beside `markets` and threaded
    # the same way.  Asked once per CANDIDATE it was 332 calls per evaluable
    # row and ~47 s of a full beneficiated cell; asked here it is one.
    market_mode = _market_mode(config)
    best_phase_value = (asteroid_best_phase_usd_per_kg(asteroid_row, minerals)
                        if config.use_beneficiation else bulk_value)

    if combos is None:
        combos = candidate_combos(catalogs, config)

    # Whether to make return propellant on site is a (target × propellant)
    # question; it needs water in the rock AND a stage that can burn what
    # water makes, so it is decided inside the combo loop rather than here.
    isru_allowed = (config.use_isru_return_propellant
                    and config.optimise_architecture_per_asteroid)

    # ── Power sources worth pricing for this body (v1.14.0) ──────────────────
    # A radioisotope plant is only ever a candidate where it would be LIGHTER
    # than photovoltaics, which depends on the body's distance and, since the
    # eclipse term, on its rotation.  Both are properties of the asteroid, so
    # the filter is resolved once here rather than per candidate mission, and
    # inner-system bodies never pay for a second pass.
    #
    # `power_source_for_target` keeps its job as the MASS comparator; what
    # changed in v1.14.0 is that its answer generates a candidate instead of
    # being the decision.  Probed at 1 W, any positive draw under the ceiling
    # answers "could nuclear ever be lighter here", and the ceiling itself is
    # enforced per candidate against the real draw.
    power_modes = ["solar"]
    if config.allow_rtg_power:
        (_dw, _bw, _base_w, _ee, _ekw,
         _rtg_w, _ppu, _df, _swh, _seta, _bdh, _cpk) = _ops_sizing_constants(ops_df)
        _bare = solar_specific_power_w_per_kg(
            asteroid_row.get("semi_major_axis_au"), _base_w)
        _dark, _ = dark_period_hours(
            asteroid_row.get("rotation_period_h"),
            _df if config.model_eclipse_power else 0.0,
            config.default_rotation_period_h, config.max_dark_period_h,
        )
        _eff, _ = eclipse_effective_w_per_kg(
            _bare, _dark, _df if config.model_eclipse_power else 0.0,
            _swh, _seta, _bdh,
        )
        if power_source_for_target(
                _eff, _rtg_w, 1.0, config.rtg_max_power_w)[1] == "rtg":
            power_modes.append("rtg")

    # ── Candidate pre-filter (v1.14.1) ───────────────────────────────────────
    # The launch-window wait is part of the shortest stay the sizing loop can
    # settle on, so the pre-filter has to price boil-off at the same hold the
    # loop's first pass would.  Taken from `ctx` rather than recomputed, so the
    # two cannot drift.
    prefilter      = bool(getattr(config, "prune_infeasible_combos", True))
    window_wait_yr = ctx.window_wait_yr

    # Keep the best candidate under the selection objective; see
    # selection_key for why that is not simply the highest profit.
    # Whether ISRU chemistry closes is a (target × PROPELLANT) question and the
    # combo grid is vehicle-major, so asking it per combo asked it once per
    # vehicle: 36 times for each of the 41 propellant rows, for every asteroid
    # in the catalog.  Memoised on the propellant's identity, which is stable:
    # `candidate_combos` builds one dict per propellant row and shares it across
    # every vehicle pairing (v1.14.1).
    # ⚠️  v1.17.6: ONE entry carrying everything the loop below reads off a
    # propellant, not four lookups for four of them.  The grid is vehicle-major,
    # so `isru_modes`, the two pre-filter constant tuples and the identity key
    # were each resolved once per (vehicle × propellant): 714,000 lookups per
    # 2,000 rows for 21 propellants' worth of answers.  Same shape as
    # `sat_by_fleet` and `rig_by_share` in the ladder: the question was asked at
    # a finer granularity than it has answers.
    prop_cache: Dict[int, Tuple[List[bool], Any, Any, int]] = {}
    # And the vehicle-independent half of the pre-filter, for the same reason
    # (v1.14.2).  Keyed by (propellant identity × Δv option × ISRU), which is
    # everything `_combo_close_terms` reads, so every vehicle now shares one
    # evaluation instead of recomputing it each.  `dv_options` is this asteroid's
    # own list, so the index is a stable key within this call.
    close_terms_cache: Dict[Tuple[int, int, bool],
                            Optional[Tuple[bool, float, float, float]]] = {}

    # v1.17.6: the Δv options resolved to plain scalars once per asteroid.  All
    # three call sites below re-read them out of the dict and re-ran `float()` /
    # `bool()` / `str()` on every (combo × Δv × ISRU) iteration, for a list this
    # asteroid has two or three entries in.  Values and types are unchanged; only
    # the conversions stop repeating.  The options are the return modes worth
    # flying to this body, each with its best rendezvous apsis already resolved
    # against the destination; from Rust where it answers (calc 1.49.17).
    dv_resolved = _native_dv_options(asteroid_row, config)
    if dv_resolved is None:
        dv_resolved = _resolve_dv_options(
            asteroid_dv_options(asteroid_row, config), config)

    # v1.41.0: the combo bound, resolved once per asteroid.  See
    # `_combo_key_bound`; off, or under a regime its proof does not cover,
    # every combo is solved exactly as before.
    # calc 1.49.6: the pre-filter's second stage in Rust; see `_closes_stage2`
    prefilter2 = (_ES_CORE.Prefilter(_prefilter2_cfg(config))
                  if _ES_CORE is not None and _NATIVE_PREFILTER else None)
    bound_on = (bool(getattr(config, "prune_dominated_combos", True))
                and _combo_bound_applies(config, market_mode))

    best     = None
    best_key = (-np.inf, -np.inf)
    # calc 1.49.1: the search ranks candidates by key (`_cand_key`) and the
    # winner is evaluated in full once, below.  `won` is what it needs.
    key_only = _KEY_ONLY_SEARCH
    won      = None
    # calc 1.49.8: the loop below in Rust where it applies (`_native_loop`);
    # then the loop iterates nothing.
    loop_out = None
    if (_NATIVE_LOOP and key_only and prefilter and prefilter2 is not None
            and _native_loop_applies()):
        loop_out = _native_loop(
            asteroid_row, combos, config, dv_resolved, power_modes, bound_on,
            window_wait_yr, prefilter2, ctx, isru_allowed, bulk_value, ops_df,
            phases, markets, market_mode, refinery, best_phase_value)
        best_key, best, won = loop_out
    slots = []
    for vehicle, propellant in (combos if loop_out is None else ()):
        pkey  = id(propellant)
        pinfo = prop_cache.get(pkey)
        if pinfo is None:
            isru_modes = [False]
            if config.use_isru_return_propellant and isru_feed_kg_per_kg_propellant(
                    asteroid_row, propellant, config) is not None:
                # Feasible here.  Price both when searching; otherwise take ISRU
                # as the config's instruction and fly it wherever it is possible.
                isru_modes = [False, True] if isru_allowed else [True]
            # `candidate_combos` attaches these, but a caller that hand-builds
            # `combos` will not have.  Derive on demand rather than treating the
            # missing key as "no usable Isp"; that reads as infeasible and would
            # prune the ENTIRE search silently, which is the quiet-wrong-answer
            # failure this repo keeps finding.  Absent means unknown, not dead.
            if prefilter and _PREFILTER_CONSTS_KEY not in propellant:
                propellant[_PREFILTER_CONSTS_KEY] = _prefilter_propellant_consts(
                    propellant, config)
            # v1.17.4: the pre-filter's second stage sizes the electric stage, so
            # it reads the SIZING constants rather than the pre-filter's four.
            # `candidate_combos` attaches these; a caller that hand-builds
            # `combos` will not have, and absent means unknown rather than dead, 
            # so the second stage is skipped rather than allowed to refute on a
            # default.
            pinfo = prop_cache[pkey] = (
                isru_modes,
                propellant.get(_PREFILTER_CONSTS_KEY) if prefilter else None,
                propellant.get(_SIZING_CONSTS_KEY) if prefilter else None,
                pkey,
            )
        isru_modes, pf_consts, sizing_consts, pkey = pinfo
        vconsts   = vehicle.get(_VEHICLE_CONSTS_KEY)
        if vconsts is None:
            vconsts = vehicle[_VEHICLE_CONSTS_KEY] = _vehicle_consts(vehicle)
        _fairing, leo_cap, leo_ok = vconsts
        for dv_i, dv_out, dv_ret, dv_tps, dv_aero, dv_apsis, dv_capture in dv_resolved:
            for isru in isru_modes:
                # Sits ABOVE the power-source loop on purpose: pass 1 of the
                # sizing loop runs at zero plant mass, so it cannot tell the two
                # power sources apart and would refute both identically.
                #
                # pf_consts is None only when the propellant states no usable
                # Isp, which `max_return_payload_kg` rejects on entry too, so
                # pruning it here agrees with the solver rather than pre-empting
                # it.
                #
                # v1.14.2 splits the test at the vehicle boundary; see
                # `_combo_close_terms`.  The composition is exactly
                # `_combo_can_close`, in the same operations in the same order.
                if prefilter:
                    if pf_consts is None or not leo_ok:
                        continue
                    ckey  = (pkey, dv_i, isru)
                    terms = close_terms_cache.get(ckey, _UNCACHED)
                    if terms is _UNCACHED:
                        terms = _combo_close_terms(
                            pf_consts, dv_out, dv_ret, dv_tps,
                            isru, window_wait_yr, config)
                        close_terms_cache[ckey] = terms
                    if terms is None or not _closes_with(leo_cap, terms):
                        continue
                    # ── Stage 2 (v1.17.4) ────────────────────────────────────
                    # Stage 1 refutes at pass 1 of the sizing loop, which flies
                    # no electric stage because pass 1 is what SIZES one.  On
                    # the real population 74.3% of the candidates that get past
                    # stage 1 then die on pass 2, when that stage becomes mass,
                    # and they die identically at every concentration ratio
                    # and every power source, because the stage is sized off a
                    # cascade that can see neither.
                    #
                    # Sits here rather than inside `evaluate_combo` for exactly
                    # that reason: one evaluation per (vehicle × propellant ×
                    # Δv × ISRU) replaces one per ratio per power source, which
                    # is ~8 to ~16 of them.  See the function for why refusing
                    # here is a decision rather than a guess.
                    if sizing_consts is not None and not _closes_stage2(
                            prefilter2, leo_cap, sizing_consts, ctx.ops,
                            ctx.solar_w_per_kg, ctx.structure_frac,
                            window_wait_yr, dv_out, dv_ret, dv_tps,
                            isru, config):
                        continue
                # calc 1.49.12: every slot that reaches this point is
                # collected first, with its bound, and searched below.  calc
                # 1.49.14: the bound is each power source's own.
                for power_mode in power_modes:
                    bound = None
                    if bound_on:
                        bound = _bound_key(
                            asteroid_row, vehicle, propellant, bulk_value,
                            dv_out, dv_ret, ops_df, config, phases, dv_aero,
                            isru, ctx, market_mode, dv_tps, markets,
                            refinery, dv_capture, power_mode)
                    slots.append((vehicle, propellant, dv_out, dv_ret, dv_aero,
                                  isru, dv_apsis, power_mode, dv_capture,
                                  dv_tps, bound))

    # calc 1.49.12: the slots in loop order, the seed first.  The seed is the
    # slot with the highest bound (the first of equals), searched before the
    # rest so its key prunes slots that come BEFORE it in loop order too.
    # The winner is unchanged, tie-break included:
    #   * `bound <= best_key` is v1.41.0's test against the incumbent from
    #     slots searched earlier in loop order (the seed joins it at its own
    #     place).  Exact: a result replaces the incumbent only when its key is
    #     STRICTLY greater, and no key exceeds its bound.
    #   * before the seed's place, `seed_key > bound` (strict): such a slot's
    #     key is under the seed's, which comes later, so it cannot be the
    #     first slot holding the largest key.  An equal bound is searched,
    #     since an earlier slot equal to the seed wins the tie.
    # Pruning more never prunes the winner, and nothing reads a pruned slot.
    def search_slot(s):
        """One slot's answer and its key; `(None, lowest key)` for no mission."""
        (vehicle, propellant, dv_out, dv_ret, dv_aero, isru, dv_apsis,
         power_mode, dv_capture, dv_tps, _bound) = s
        result = evaluate_combo(
            asteroid_row, vehicle, propellant,
            bulk_value, dv_out, dv_ret,
            ops_df, config,
            best_phase_value_per_kg=best_phase_value,
            phases=phases, markets=markets,
            market_mode=market_mode,
            aero=dv_aero, isru=isru,
            rendezvous_apsis=dv_apsis,
            power_mode=power_mode, ctx=ctx,
            refinery=refinery, dv_capture_m_s=dv_capture,
            tps_frac=dv_tps, key_only=key_only,
        )
        if result is None:
            return None, (-np.inf, -np.inf)
        return result, selection_key(result, config)

    seed = None
    if bound_on:
        for i, s in enumerate(slots):
            if seed is None or s[-1] > slots[seed][-1]:
                seed = i
    seeded = search_slot(slots[seed]) if seed is not None else None
    for i, s in enumerate(slots):
        if bound_on:
            bound = s[-1]
            if bound <= best_key:
                continue
            if i < seed and seeded[1] > bound:
                continue
        result, key = seeded if i == seed else search_slot(s)
        if result is None:
            continue
        if key > best_key:
            best_key = key
            best     = result
            if key_only:
                won = s[:-1]

    if best is None:
        return None

    if key_only:
        # The winner, evaluated in full with the arguments `evaluate_combo`'s
        # `solve` passed it, and held to its key.
        (vehicle, propellant, dv_out, dv_ret, dv_aero, isru, dv_apsis,
         power_mode, dv_capture, dv_tps) = won
        #
        # calc 1.49.16: a key from the native search carries `_link`, the
        # arguments of the frame that priced it.  A repair solves the candidate
        # again from the top and hands that answer up as it is, so evaluating
        # the last frame alone gives the row the whole chain gives.  The one
        # thing a frame above adds is `volume_fits = False`, the sixth entry.
        cap, depth, damped, relax, resize, unfit, layout = best.get(
            "_link", (None, 0, 0, None, True, False, None))
        full = _evaluate_combo_at_ratio(
            asteroid_row, vehicle, propellant, bulk_value,
            dv_out, dv_ret, ops_df, config,
            best_phase_value_per_kg=best_phase_value,
            phases=phases, target_ratio=best["_target_ratio"],
            beneficiate=best["_beneficiate"], markets=markets,
            market_mode=market_mode,
            aero=dv_aero, isru=isru, rendezvous_apsis=dv_apsis,
            power_mode=power_mode, ctx=ctx, refinery=refinery,
            dv_capture_m_s=dv_capture, tps_frac=dv_tps,
            payload_cap_kg=cap, _repair_depth=depth, _damped_steps=damped,
            _relax=relax, _resize_load=resize, _ep_layout=layout,
        )
        if unfit and full is not None:
            full["volume_fits"] = False
        _check_winner(best, full, asteroid_row, won)
        if full is None:            # counted, not raised: the gate's plant only
            return None
        best = full
    # A key never reaches a CSV.
    assert "vehicle" in best

    # The winner's `payload_mix` becomes the column's text here, once, rather
    # than in every candidate (see the key in `_evaluate_combo_at_ratio`).  A
    # winner seen before (a shared object) is already text.
    if isinstance(best.get("payload_mix"), dict):
        best["payload_mix"] = _format_payload_mix(best["payload_mix"])

    # Tag with asteroid identifiers + carried-through fields
    best.update({
        "designation":              asteroid_row.get("designation"),
        "name":                     asteroid_row.get("name"),
        "spectral_type":            asteroid_row.get("spectral_type"),
        "comp_group":               asteroid_row.get("comp_group"),
        "diameter_km":              asteroid_row.get("diameter_km"),
        "estimated_mass_kg":        asteroid_row.get("estimated_mass_kg"),
        "density_gcm3":             asteroid_row.get("density_gcm3"),
        "semi_major_axis_au":       asteroid_row.get("semi_major_axis_au"),
        "is_neo":                   asteroid_row.get("is_neo"),
        "comp_metal_fraction":      asteroid_row.get("comp_metal_fraction"),
        "comp_silicate_fraction":   asteroid_row.get("comp_silicate_fraction"),
        "comp_carbon_fraction":     asteroid_row.get("comp_carbon_fraction"),
        "comp_ice_fraction":        asteroid_row.get("comp_ice_fraction"),
        "comp_pgm_enrichment":      asteroid_row.get("comp_pgm_enrichment"),
        # v1.24.0: whether THIS row was valued by its mineral phases.  It
        # describes the run as much as the body -- `model_mineral_phases` and
        # the catalog's contract both decide it -- and it is not recoverable
        # from any other column, so a reader re-deriving the row (the worked
        # calculation) is told rather than left to infer it from the config.
        "mineral_phases":           _row_phases(asteroid_row) is not None,
        # v1.26.0: and whether they were the DETAILED phases, for the same
        # reason: which column a run read is not in any other column.
        "detailed_phases":          (_DETAILED_COL in asteroid_row
                                     and _row_phases(asteroid_row) is not None),
    })
    # v1.34.0: only when the spin limit is on, so a default run's columns are
    # unchanged.  None where the body has no density.
    if config.model_spin_limit:
        best["spin_lift_period_h"] = lift_period_h

    return best



# calc 1.49.8: the names the combo loop calls, as this module defines them;
# `_native_loop` runs only while each is still its own (a harness that
# rebinds one gets the Python loop that calls it).
_LOOP_NAMES = ("evaluate_combo", "_bound_key", "_closes_stage2", "_m3f_handle",
               "_combo_close_terms", "_closes_with", "selection_key",
               "isru_feed_kg_per_kg_propellant")
_LOOP_ORIGINALS = tuple(globals()[n] for n in _LOOP_NAMES)


def _native_loop_applies() -> bool:
    """Whether the combo loop may run in Rust for this body."""
    if (_ES_CORE is None or _KEY_ONLY_AUDIT or _ES_FRAME_HOOK is not None
            or not (_NATIVE_FRAME and _NATIVE_SEARCH and _NATIVE_BOUND
                    and _NATIVE_PREFILTER)):
        return False
    g = globals()
    return all(g[n] is o for n, o in zip(_LOOP_NAMES, _LOOP_ORIGINALS))


# ─────────────────────────────────────────────────────────────────────────────
# PARALLEL EVALUATION  (v1.10.1)
# ─────────────────────────────────────────────────────────────────────────────
# Asteroids do not interact.  `evaluate_asteroid` reads the reference catalogs,
# writes nothing outside its own return value, and touches no global except
# three identity-keyed lookup caches, so the main loop is embarrassingly
# parallel and had been running on one core.
#
# What makes this more than a one-line change is Windows.  There is no fork, so
# every worker is a fresh interpreter that has to reconstruct the parent before
# it can unpickle the first task, and it does that by importing the parent's
# __main__.  Which module that is depends on how the pipeline was launched, and
# one of the three launch paths is actively hostile; see _spawn_environment.

_WORKER_CTX: Dict[str, Any] = {}


def _worker_init(
    minerals: pd.DataFrame,
    ops:      pd.DataFrame,
    combos:   List[Tuple[Dict[str, Any], Dict[str, Any]]],
    config:   CalcConfig,
) -> None:
    """Seed one worker with the read-only state every chunk needs.

    Sent once per worker rather than once per chunk.  Only two of the upstream
    catalogs reach the inner search; minerals (prices, market depths) and ops
    (Module 3's reference rows), and both are a few dozen rows.  The asteroid
    catalog is never shipped whole; a worker only ever receives the block it is
    about to evaluate.
    """
    _WORKER_CTX["catalogs"] = {"minerals": minerals, "ops": ops}
    _WORKER_CTX["combos"]   = combos
    _WORKER_CTX["config"]   = config


# Rows are handed to the search a BLOCK at a time, not one at a time (v1.17.4).
# 256 is the same figure `_chunk_frame` floors a worker block at, and for the
# same reason: big enough that the per-call overhead disappears, small enough
# that nothing large is ever materialised.
_ROW_DICT_BLOCK = 256


_TOLIST_DTYPES = (np.dtype("float64"), np.dtype("int64"), np.dtype("bool"))
# Cells `to_dict` hands back as they are.  Exact types: `np.float64` is a
# `float` by isinstance and is one of the cells it unboxes.
_PLAIN_TYPES = frozenset((str, float, int, bool, type(None), list, tuple, dict))


def _native_cells(col: pd.Series) -> List[Any]:
    """One column's cells as `DataFrame.to_dict("records")` gives them.

    calc 1.49.16.  `to_dict` builds a tuple per row and then asks every cell
    of every object column whether it needs unboxing.  A numpy column's
    `tolist` unboxes it whole, and an object column of plain Python cells
    needs none.  Any other column goes through `to_dict` itself.
    """
    if col.dtype in _TOLIST_DTYPES:
        return col.to_numpy().tolist()
    if col.dtype == object:
        cells = col.to_numpy().tolist()
        if _PLAIN_TYPES.issuperset(map(type, cells)):
            return cells
    elif isinstance(col.dtype, pd.StringDtype) and col.dtype.na_value is np.nan:
        # pandas 3 text; Arrow's own list is ten times quicker than numpy's
        if col.dtype.storage == "pyarrow":
            return [np.nan if v is None else v
                    for v in col.array.__arrow_array__().to_pylist()]
        return col.to_numpy(dtype=object).tolist()
    return [r[0] for r in col.to_frame(0).to_dict("records")]


def _iter_row_dicts(df: pd.DataFrame, block: int = _ROW_DICT_BLOCK):
    """Yield each row of `df` as a plain dict, converting a block at a time.

    v1.17.4.  `iterrows()` builds a pandas Series per row and `_row_to_dict`
    then throws it away: 67.3 µs a row on the 46-column catalog, against
    **17.0 µs** for `DataFrame.to_dict("records")` over a block. That is ~50 µs
    on every row of the catalog whether or not it turns out to be evaluable:
    ~67-78 s on a full cislunar pass, which is ~5-6% of the raw cell.

    ⚠️  Value- AND type-preserving, which is the only reason it is allowed.
    Checked cell by cell over a 20,000-row sample: **zero value mismatches and
    zero type mismatches**. Both routes unbox numpy scalars to their Python
    equivalents, and `np.float64` IS a C double; the same argument v1.10.1
    made when it introduced `_row_to_dict`, and the four-cell bit-identity diff
    is what confirms it end to end.

    calc 1.49.16: a column at a time (`_native_cells`), not `to_dict`, whose
    cost grew with the catalog's columns to about 150 us a row at 134 of them.
    `to_dict` is still the definition of the answer, and
    `rust/es_core/rowdict_ab.py` holds this to it under pandas 2 and 3.

    ⚠️  Block at a time, NOT `df.to_dict("records")` in one go. The serial path
    hands this the whole 1.55 M-row catalog, and materialising 1.55 M dicts at
    once would cost several GB for no gain; the conversion is amortised at
    256 rows just as well as at 1.5 million.
    """
    names = list(df.columns)
    if len(set(names)) != len(names):         # `to_dict` warns and keeps the last
        for i in range(0, len(df), block):
            yield from df.iloc[i:i + block].to_dict("records")
        return
    for i in range(0, len(df), block):
        part = df.iloc[i:i + block]
        cols = [_native_cells(part[c]) for c in names]
        for cells in zip(*cols):
            yield dict(zip(names, cells))


def _evaluate_chunk(chunk: pd.DataFrame) -> List[dict]:
    """Evaluate one contiguous block of asteroids inside a worker.

    Converting rows here rather than in the parent is deliberate: the cost
    lands on a worker instead of on the single core the parent has to itself,
    and both paths hand `evaluate_asteroid` identical input because both go
    through `_iter_row_dicts`.
    """
    catalogs = _WORKER_CTX["catalogs"]
    combos   = _WORKER_CTX["combos"]
    config   = _WORKER_CTX["config"]

    before = _rust_counters()
    out: List[dict] = []
    for row in _iter_row_dicts(chunk):
        result = evaluate_asteroid(row, catalogs, config, combos)
        if result is not None:
            out.append(result)
    if before is None:
        return out
    # Rust mode: the chunk's counters travel back with its rows (a worker's
    # own counters die with the pool).
    return out, _counter_delta(_rust_counters(), before)


# Measured on the reference machine (6 physical / 12 logical cores, working
# copy on Google Drive), catalog v1.0.9, cislunar, beneficiated:
#
#   pool startup      6.8 s for 6 workers, 13.4 s for 12 -- ~1.1 s each, and
#                     LINEAR, so every extra worker costs its own second
#                     before it does any work.  Import time, not process
#                     creation:
#                     each worker reads and executes the 590 kB master.py
#                     twice (once as __mp_main__, once when unpickling), and
#                     on a Drive File Stream working copy those reads
#                     serialise.  A local-disk checkout starts faster.
#   per asteroid      ~29 ms beneficiated, ~3 ms raw
#   scaling net of    2 -> 1.95x   4 -> 3.43x   6 -> 4.48x
#   startup           8 -> 4.89x  12 -> 5.24x
#   full catalog      2,120 s -> 137 s beneficiated, 140 s -> 33 s raw
#
# So the useful ceiling is set by the six PHYSICAL cores (hyperthreading adds
# ~17% on this branch-heavy pure-Python workload, not 2x), and whether it is
# worth going near it depends entirely on how much work there is.  At 3,000
# beneficiated rows, 12 workers is SLOWER end to end than 6 -- 28.5 s against
# 25.3 s -- because the extra six spend longer starting than they save.
#
# Rows one worker should get before it is worth starting: enough that its
# share of the search outweighs its startup by ~10x.  Raw asteroids are ~9x
# cheaper to evaluate than beneficiated ones, so they need proportionally
# more.  The raw threshold is the more conservative of the two on purpose --
# a raw destination now finishes in about half a minute either way, so there
# is nothing to win there and a pool that fails to repay itself to lose.
_ROWS_PER_WORKER_BENEFICIATED = 400
_ROWS_PER_WORKER_RAW          = 6_000


def _resolve_worker_count(config: CalcConfig, n_rows: int) -> int:
    """How many worker processes to run.  1 means take the serial path.

    An explicit `parallel_workers` is obeyed (clamped to the CPU count and to
    the number of rows).  Auto mode additionally refuses to start workers that
    cannot repay their own startup, which is what keeps a 400-row interactive
    run from spending thirteen seconds building a pool for nine seconds of
    work.
    """
    cpus      = os.cpu_count() or 1
    requested = int(getattr(config, "parallel_workers", 0) or 0)

    n = cpus if requested <= 0 else requested
    n = max(1, min(n, cpus, n_rows))
    if requested <= 0:
        per_worker = (_ROWS_PER_WORKER_BENEFICIATED if config.use_beneficiation
                      else _ROWS_PER_WORKER_RAW)
        n = min(n, max(1, n_rows // per_worker))
    return max(1, n)


def _chunk_frame(work_df: pd.DataFrame, n_workers: int) -> List[pd.DataFrame]:
    """Split the catalog into blocks sized for load balance and overhead both.

    Asteroids are not equally expensive, the number of viable return modes,
    whether ISRU is even possible, and the width of the concentration sweep all
    vary per body, so one block per worker would leave most cores idle waiting
    on whichever block drew the expensive tail.  Aim for ~16 blocks per worker,
    and floor the block at 8 rows so pickling never starts to rival a ~60 ms
    unit of work.
    """
    size = max(8, min(len(work_df) // (n_workers * 16), 256))
    return [work_df.iloc[i:i + size] for i in range(0, len(work_df), size)]


@contextlib.contextmanager
def _spawn_environment():
    """Hold the two things a spawned worker needs to come up correctly.

    **The main module.**  multiprocessing rebuilds the parent in each worker
    from `__main__`: it prefers `__main__.__spec__.name` and imports that, and
    falls back to executing `__main__.__file__`.  Run as a script, `__main__`
    IS this file and the fallback does the right thing.  Driven from `ui.py` it
    does not, Streamlit installs a synthetic module named `__main__` whose
    `__file__` points at `ui.py`, so the fallback runs the entire Streamlit app
    inside every worker.  That is not a theoretical hazard; a three-worker pool
    was observed executing the app three times before this was written.
    Pointing `__spec__` at this module instead makes each worker import the
    pipeline, which is what it needs anyway.

    **Quiet workers.**  That import replays the startup banner: 60 lines per
    worker, 700+ for a full pool, interleaved into the run log the UI is
    parsing.  The env var is read at the top of this file by the child.

    Both are held for the pool's whole lifetime rather than just its
    construction, so that a worker respawned mid-run comes up the same way as
    its siblings.  The restore writes back to the module object captured here,
    not to whatever `sys.modules["__main__"]` says later, so a concurrent
    Streamlit rerun swapping in a fresh `__main__` cannot be clobbered by it.
    """
    prev_env = os.environ.get("ASTEROID_PIPELINE_WORKER")
    os.environ["ASTEROID_PIPELINE_WORKER"] = "1"

    main = sys.modules.get("__main__")
    own  = sys.modules.get(__name__)
    spec = getattr(own, "__spec__", None)
    # Leave it alone when __main__ is already this module (running as a script),
    # or already carries a spec of its own (`python -m ...`), or when we have no
    # spec to offer (this module is itself __main__, or was exec'd).
    pin = (main is not None and own is not None and main is not own
           and spec is not None and getattr(main, "__spec__", None) is None)
    if pin:
        main.__spec__ = spec
    try:
        yield
    finally:
        if pin:
            main.__spec__ = None
        if prev_env is None:
            os.environ.pop("ASTEROID_PIPELINE_WORKER", None)
        else:
            os.environ["ASTEROID_PIPELINE_WORKER"] = prev_env


def _evaluate_in_parallel(
    work_df:     pd.DataFrame,
    catalogs:    Dict[str, pd.DataFrame],
    config:      CalcConfig,
    combos:      List[Tuple[Dict[str, Any], Dict[str, Any]]],
    n_workers:   int,
    on_progress,
    rust_totals: Optional[List[int]] = None,
) -> Optional[List[dict]]:
    """Run the per-asteroid search across `n_workers` processes.

    Returns the result list, or None if no pool could be started; the caller
    then falls back to the serial loop.  Only pool CONSTRUCTION is guarded that
    way: a failure once the work is under way propagates, because a bug in the
    search silently costing half an hour of redone serial work is worse than a
    crash.

    Chunks are consumed with `imap`, which yields in submission order, so the
    result list is exactly what the serial loop would have appended.  That
    matters beyond tidiness: the caller sorts on `profit_usd` with pandas'
    default quicksort, which is not stable, so a different arrival order could
    permute tied rows and make two runs of the same code disagree.

    `rust_totals` (Rust mode only) accumulates each chunk's counter delta,
    which `_evaluate_chunk` returns beside its rows in that mode.
    """
    chunks = _chunk_frame(work_df, n_workers)

    with _spawn_environment():
        try:
            pool = mp.get_context("spawn").Pool(
                processes   = n_workers,
                initializer = _worker_init,
                initargs    = (catalogs["minerals"], catalogs["ops"],
                               combos, config),
            )
        except (OSError, ValueError, RuntimeError, ImportError) as exc:
            print(f"     WARN   Could not start worker processes ({exc}) - "
                  f"evaluating in a single process")
            return None

        results: List[dict] = []
        try:
            for chunk, found in zip(chunks, pool.imap(_evaluate_chunk, chunks)):
                if rust_totals is not None:
                    found, delta = found
                    rust_totals[:] = [a + b for a, b in zip(rust_totals, delta)]
                results.extend(found)
                on_progress(len(chunk))
            pool.close()
        except BaseException:
            pool.terminate()
            raise
        finally:
            pool.join()
    return results


# ─────────────────────────────────────────────────────────────────────────────
# calc 1.49.11: Stage 4's result frame built by es_core, the frame pandas builds
# ─────────────────────────────────────────────────────────────────────────────
# At calc 1.49.10 `pd.DataFrame(results)` was the largest serial step left in
# the parent after the pool: about 42 s of a full mars_orbit raw cell (10.5 s
# on 232,442 rows), most of it pandas copying every value into an object
# array and converting each column back.  `es_core.records_columns` builds
# the columns whose every value is an exact float, bool or 64-bit int as the
# arrays that conversion gives; every other column goes through pandas' own
# `convert_object_array`, and the frame is assembled by `arrays_to_mgr`, as
# the records path assembles it.  Anything else (rows whose keys differ, a
# pandas without those two names) builds the frame with pandas.
#
# 🚨  THE FRAME MUST BE PANDAS' OWN, dtype for dtype and bit for bit; the
# proof is rust/es_core/records_ab.py on whole cells under pandas 2 and 3
# (and the gate's `records_*` steps), not this comment.  `_NATIVE_FRAME_BUILD
# = False` or `ECONOMICSPACE_RUST=0` builds it with pandas.
_NATIVE_FRAME_BUILD = True

try:
    from pandas.core.internals.construction import (
        convert_object_array as _pd_convert_object_array)
    from pandas.core.internals.construction import arrays_to_mgr as _pd_arrays_to_mgr
    from pandas.core.indexes.api import default_index as _pd_default_index
except ImportError:                                   # pragma: no cover
    _pd_convert_object_array = _pd_arrays_to_mgr = _pd_default_index = None

_RECORD_DTYPES = {0: np.dtype("<f8"), 1: np.dtype(np.bool_), 2: np.dtype("<i8")}


def _records_mgr_kwargs() -> dict:
    """What `DataFrame.__init__` passes `arrays_to_mgr` beyond the arrays:
    pandas 2 also the manager type it reads from `mode.data_manager`."""
    import inspect
    if _pd_arrays_to_mgr is None:
        return {}
    if "typ" not in inspect.signature(_pd_arrays_to_mgr).parameters:
        return {}
    from pandas._config import get_option
    try:
        from pandas._config.config import _get_option
        return {"typ": _get_option("mode.data_manager", silent=True)}
    except (ImportError, KeyError, TypeError):
        return {"typ": get_option("mode.data_manager")}


def _records_frame(results: list) -> pd.DataFrame:
    """`pd.DataFrame(results)`, its columns built by es_core when it can."""
    got = None
    if (_ES_CORE is not None and _NATIVE_FRAME_BUILD
            and hasattr(_ES_CORE, "records_columns")
            and _pd_arrays_to_mgr is not None):
        got = _ES_CORE.records_columns(results)
    if got is None:
        return pd.DataFrame(results)
    keys, kinds, cols = got
    arrays = [None] * len(keys)
    obj = [j for j, k in enumerate(kinds) if k == 3]
    for j, (k, c) in enumerate(zip(kinds, cols)):
        if k != 3:
            arrays[j] = np.frombuffer(c, dtype=_RECORD_DTYPES[k])
    if obj:
        # `np.array(values, dtype=object)` on scalars is a 1-D object array
        # of the values themselves, what `lib.dicts_to_array` gives a column
        objs = [np.array(cols[j], dtype=object) for j in obj]
        if any(a.shape != (len(results),) for a in objs):
            return pd.DataFrame(results)     # a sequence-valued cell
        conv = _pd_convert_object_array(objs, dtype=None)
        for j, a in zip(obj, conv):
            arrays[j] = a
    columns = pd.Index(keys)
    mgr = _pd_arrays_to_mgr(arrays, columns, _pd_default_index(len(results)),
                            dtype=None, **_records_mgr_kwargs())
    return pd.DataFrame._from_mgr(mgr, axes=mgr.axes)


def result_manifest_path(csv_path: str) -> str:
    """`<csv stem>.manifest.json`, beside the Stage 4 CSV."""
    return os.path.splitext(csv_path)[0] + ".manifest.json"


# ─────────────────────────────────────────────────────────────────────────────
# master v1.99.8: Stage 4's result CSV written by es_core, byte for byte
# ─────────────────────────────────────────────────────────────────────────────
# At calc 1.49.8 `to_csv` was about 84 s of every cell, in the parent after the
# pool has finished (versions.md master v1.99.7), and nearly all of it the
# float columns.  `es_core.write_csv` writes the same bytes: Python's `repr`
# for a float, the decimal digits for an int, True/False for a bool, and the
# csv module's minimal quoting, with the rows formatted on every core.
#
# 🚨  THE FILE'S TEXT IS THE CONTRACT (LESSONS.md, "a faster CSV writer"), so
# this writes only what it can name exactly and hands the whole frame to
# pandas otherwise: a dtype other than float64, int64, bool, object or str
# (pandas 3's text dtype), or a text cell that is not exactly str, float,
# int, bool or a missing value.
# The proof is a byte comparison against pandas (rust/es_core/csv_ab.py and
# the gate's `csv_*` steps), not this comment.  `_NATIVE_CSV = False` or
# `ECONOMICSPACE_RUST=0` writes with pandas.
_NATIVE_CSV = True


def _native_csv_columns(df: pd.DataFrame):
    """`es_core.write_csv`'s columns for `df`, or None to write with pandas.

    Each column is `(kind, data)`: a contiguous float64 / int64 buffer, a
    uint8 view of a bool buffer, or, for an object or `str` column, every cell's text
    as `df.to_csv` writes it (missing -> "", str as is, float -> repr, int and
    bool -> str); quoting is es_core's.
    """
    cols = []
    for j in range(df.shape[1]):
        s = df.iloc[:, j]
        dt = s.dtype
        if dt == np.float64:
            cols.append(("f", np.ascontiguousarray(s.to_numpy())))
        elif dt == np.int64:
            cols.append(("i", np.ascontiguousarray(s.to_numpy())))
        elif dt == np.bool_:
            cols.append(("b", np.ascontiguousarray(s.to_numpy()).view(np.uint8)))
        elif dt == object or isinstance(dt, pd.StringDtype):
            # pandas 3 reads and builds text columns as `str` (a StringDtype);
            # to_csv writes them as it writes an object column of str.
            vals = s.to_numpy(dtype=object)
            miss = pd.isna(vals)
            text = []
            for v, m in zip(vals.tolist(), miss.tolist()):
                t = type(v)
                if m:
                    text.append("")
                elif t is str:
                    text.append(v)
                elif t is float:
                    text.append(repr(v))
                elif t is int or t is bool:
                    text.append(str(v))
                else:
                    return None
            cols.append(("s", text))
        else:
            return None
    return cols


def write_stage4_csv(df: pd.DataFrame, out_path: str) -> str:
    """`df.to_csv(out_path, index=False)` with CRLF line ends, natively when it can.

    Returns which writer wrote the file, `"es_core"` or `"pandas"`.
    """
    native = (_ES_CORE is not None and _NATIVE_CSV and len(df) > 0
              and hasattr(_ES_CORE, "write_csv")
              and all(type(c) is str for c in df.columns))
    cols = _native_csv_columns(df) if native else None
    if cols is None:
        df.to_csv(out_path, index=False, lineterminator="\r\n")
        return "pandas"
    _ES_CORE.write_csv(out_path, list(df.columns), cols, len(df), "\r\n")
    return "es_core"


def write_result_manifest(csv_path: str, df: pd.DataFrame) -> str:
    """Write the identifiers a quoted Stage 4 result needs, beside its CSV.

    CITATIONS.md section 8: a result is reproducible from `pipeline_version`
    and `catalog_date`, which every row carries, plus the git commit, which
    no row does (General_Research rc-777).  Written by every build, GUI or
    not; the UI's run manifest records the same commit.  No number changes.
    """
    import hashlib  # noqa: PLC0415  (only here)
    h = hashlib.sha256()
    with open(csv_path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    src = _runtime.source_commit()
    manifest = {
        "pipeline_version": str(df["pipeline_version"].iloc[0]),
        "catalog_date": str(df["catalog_date"].iloc[0]),
        "git_commit": src["commit"],
        "git_dirty": src["dirty"],
        "file": {"name": os.path.basename(csv_path), "rows": int(len(df)),
                 "sha256": h.hexdigest()},
    }
    if "note" in src:
        manifest["git_note"] = src["note"]
    path = result_manifest_path(csv_path)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(manifest, fh, indent=2)
        fh.write("\n")
    return path


# ─────────────────────────────────────────────────────────────────────────────
# MAIN PIPELINE
# ─────────────────────────────────────────────────────────────────────────────
def build_profitability_catalog(config: CalcConfig = CONFIG) -> pd.DataFrame:
    """Run the full Module 4 calculation pipeline."""
    t0 = datetime.now()
    print("=" * 75)
    print("    PROFITABILITY PIPELINE - MODULE 4")
    print(f"      {t0.strftime('%Y-%m-%d %H:%M:%S')}  |  v{config.pipeline_version}")
    print("=" * 75)

    # ── Step 1, Load catalogs ───────────────────────────────────────────────
    catalogs = load_all_catalogs(config)

    # ── Step 2, Integrity checks ────────────────────────────────────────────
    integrity_check(catalogs)
    destination_check(catalogs, config)
    market_config_check(config)
    if not phase_price_check(catalogs):
        return pd.DataFrame()

    # ── Step 3, Iterate asteroids ───────────────────────────────────────────
    asteroids = catalogs["asteroids"]

    # Filter to rows with the minimum data needed to be evaluable
    needed_cols = ["estimated_mass_kg", "comp_metal_fraction",
                   "comp_silicate_fraction", "comp_carbon_fraction",
                   "comp_ice_fraction"]
    missing_cols = [c for c in needed_cols if c not in asteroids.columns]
    if missing_cols:
        print(f"\nFAIL  Asteroid catalog missing required columns: {missing_cols}")
        print("     Has Module 1 been re-run with enrich_composition?  Aborting.")
        return pd.DataFrame()

    mass_ok = pd.to_numeric(asteroids["estimated_mass_kg"], errors="coerce") > 0
    work_df = asteroids[mass_ok].copy()
    print(f"\n  Evaluating {len(work_df):,} asteroids with positive mass "
          f"(skipped {len(asteroids) - len(work_df):,} without)")

    if config.eval_row_cap and len(work_df) > config.eval_row_cap:
        n_before = len(work_df)
        if config.eval_row_sampling == "head":
            work_df = work_df.head(config.eval_row_cap)
            how = "first N rows"
        else:
            # Evenly-spaced stride across the catalog in its incoming order,
            # which Module 1 sorts by semi-major axis.  `head` therefore sampled
            # only the innermost bodies; a stride spans the whole belt.
            #
            # np.linspace over positions (not a fixed ::k step) so the requested
            # count is hit exactly for any cap, and the endpoints are included.
            # Deterministic, so two runs of identical code still produce
            # identical CSVs -- the property v1.10.1 exists to protect.
            idx = np.unique(
                np.linspace(0, n_before - 1, config.eval_row_cap).round().astype(int)
            )
            work_df = work_df.iloc[idx]
            how = f"every ~{n_before / max(len(idx), 1):.1f}th row, evenly spaced"
        print(f"        Capped at {len(work_df):,} of {n_before:,} rows "
              f"({how}; eval_row_cap / eval_row_sampling in CalcConfig)")

    # Candidate (vehicle × propellant) grid is config-driven, not asteroid-
    # driven, build it once and hand it to every evaluation.
    combos = candidate_combos(catalogs, config)
    if not combos:
        print("\nFAIL  No candidate vehicle x propellant combinations after "
              "filtering - check operational_vehicles_only / candidate_* in CalcConfig.")
        return pd.DataFrame()
    print(f"       {len(combos):,} vehicle x propellant combinations per asteroid")

    # ── How much the pre-filter is actually removing (v1.14.1) ───────────────
    # Probed rather than tallied.  A running count would have to come back from
    # every worker, which means changing what a chunk returns, and the number is
    # a property of the POPULATION, a stride probe answers it to well inside
    # the precision anyone reads it at.
    #
    # Print it because the failure mode is silence.  If a future Δv model, ops
    # table or vehicle set makes the pre-filter stop firing, the run simply gets
    # slower and nothing says why; and a rate that jumps to ~100% means it is
    # eating the catalog, which is the shape of a genuine bug.  Both are visible
    # here and nowhere else.
    if config.prune_infeasible_combos and len(work_df) > 0:
        probe_idx = np.unique(
            np.linspace(0, len(work_df) - 1, min(200, len(work_df)))
            .round().astype(int)
        )
        seen = past_first = kept = 0
        for prow in _iter_row_dicts(work_df.iloc[probe_idx]):
            seen_row, first_row, kept_row = _prefilter_probe(
                prow, combos, catalogs["ops"], config)
            seen += seen_row
            past_first += first_row
            kept += kept_row
        if seen:
            print(f"        Pre-filter keeps {kept / seen * 100:.1f}% of "
                  f"candidates ({seen - kept:,} of {seen:,} pruned on a "
                  f"{len(probe_idx)}-row probe, {seen - past_first:,} at "
                  f"stage 1 and {past_first - kept:,} at stage 2; "
                  f"prune_infeasible_combos)")

    n = len(work_df)

    # Lightweight progress report every ~1%.
    #
    # This was every 10% until the UI needed to draw a progress bar off it.
    # A full beneficiated catalog takes ~20 minutes, so ten ticks is one
    # every two minutes, and a bar that sits still that long is
    # indistinguishable from a hung process.  Every 1% costs 100 lines of
    # stdout on a long run, nothing at all on a run under 100 rows, and no
    # measurable time -- the print is dwarfed by evaluate_asteroid().
    #
    # The message FORMAT is load-bearing: ui.py parses "i / n evaluated"
    # out of the stream to size its bar.  Change the wording and the bar
    # silently falls back to indeterminate.
    #
    # v1.10.1: driven by a callback, because the parallel path reports a chunk
    # at a time rather than a row at a time.  Both paths tick the same counter
    # and print the same line; only the granularity differs.
    progress = {"done": 0, "pct": 0}

    def report(rows_done: int) -> None:
        """Tick the evaluated-row counter and print on each whole percent.

        A CALLBACK rather than a loop counter because the parallel path reports
        a chunk at a time and the serial path a row at a time; both tick the
        same counter and print the same line, so only the granularity differs.

        ⚠️  The wording is load-bearing: `ui.py`'s `ProgressScan` regexes
        "i / n evaluated" out of the stream to size its bar, and rewording this
        silently drops the dashboard back to an indeterminate bar.
        """
        progress["done"] += rows_done
        i = progress["done"]
        if n >= 100 and (i * 100) // n != progress["pct"]:
            progress["pct"] = (i * 100) // n
            print(f"     ... {i:,} / {n:,} evaluated  ({progress['pct']}%)")

    results = None
    # Rust mode: workers' counter deltas are added here as their chunks
    # arrive; this process's own counters (pre-filter probe, serial search)
    # are added at the end.
    rust_totals = [0] * len(_RUST_COUNTER_NAMES) if _ES_CORE is not None else None
    print(f"       Rust: {_RUST_STATUS}")
    n_workers = _resolve_worker_count(config, n)
    if n_workers > 1:
        print(f"       {n_workers} worker processes "
              f"({os.cpu_count()} logical CPUs, parallel_workers="
              f"{config.parallel_workers or 'auto'})")
        results = _evaluate_in_parallel(
            work_df, catalogs, config, combos, n_workers, report, rust_totals,
        )
        if results is None and rust_totals is not None:
            rust_totals = [0] * len(_RUST_COUNTER_NAMES)

    if results is None:                       # serial path, or no pool started
        progress["done"] = progress["pct"] = 0
        results = []
        for asteroid in _iter_row_dicts(work_df):
            result = evaluate_asteroid(asteroid, catalogs, config, combos)
            if result is not None:
                results.append(result)
            report(1)

    if rust_totals is not None:
        # everything this process answered itself (probe, serial search)
        own = _rust_counters()
        _report_rust_counters(tuple(a + b for a, b in zip(rust_totals, own)))

    if not results:
        print("\nFAIL  No viable evaluations - every asteroid failed.")
        return pd.DataFrame()

    df = _records_frame(results)

    # ── Step 4, Rank + tag ──────────────────────────────────────────────────
    df["catalog_date"]     = t0.strftime("%Y-%m-%d")
    df["pipeline_version"] = config.pipeline_version
    df = df.sort_values("profit_usd", ascending=False).reset_index(drop=True)

    # Sanity flags for downstream
    df["viable"]      = df["profit_usd"] > 0
    df["profit_M$"]   = df["profit_usd"] / 1e6   # for human-readable preview
    df["gross_M$"]    = df["gross_value_usd"] / 1e6
    df["cost_M$"]     = df["total_cost_usd"] / 1e6

    # ── Step 5, Export ──────────────────────────────────────────────────────
    out_path = os.path.join(config.output_dir, config.output_filename)
    # lineterminator is pinned because pandas defaults it to os.linesep,
    # which makes a catalog written on Linux differ from the same catalog
    # written on Windows in every line, for no model reason.  CRLF is the
    # existing Windows output, so pinning it changes nothing here.
    write_stage4_csv(df, out_path)
    print(f"\n       Profitability catalog -> {out_path}  ({len(df):,} rows)")
    write_result_manifest(out_path, df)

    # ── What the architecture search actually chose ──────────────────────────
    # Worth printing rather than burying in the CSV: if every row picks the
    # same return mode, the search is costing runtime and buying nothing, and
    # you want to know that.  If the split is real, so is the effect.
    if config.optimise_architecture_per_asteroid:
        bits = []
        if "aerocapture_return" in df.columns:
            n_aero = int(df["aerocapture_return"].sum())
            bits.append(f"{n_aero:,} aerocapture / {len(df) - n_aero:,} propulsive")
        if "isru_return" in df.columns and int(df["isru_return"].sum()):
            bits.append(f"{int(df['isru_return'].sum()):,} make their own propellant")
        if "rendezvous_apsis" in df.columns:
            n_peri = int((df["rendezvous_apsis"] == "perihelion").sum())
            if n_peri:
                bits.append(f"{n_peri:,} rendezvous at perihelion")
        if bits:
            print(f"       Architecture chosen: {'  |  '.join(bits)}")

    # ── What the programme search chose (v1.15.0) ────────────────────────────
    # Same argument as the block above, and it matters more here, because the
    # two ways this axis can be reported as a result while being an artefact are
    # both visible from these three numbers:
    #
    #   • EVERY ROW AT THE LADDER'S TOP means `max_fleet_ships` is BINDING, not
    #     bounding.  That happens when nothing pushes back on scale; a payload
    #     whose commodities have no `annual_market_kg` entry gets an infinite
    #     market, market saturation returns 1.0 forever, and the objective is
    #     then monotone in N.  Reporting the top rung of a monotone ladder is
    #     reporting where the loop stopped, and it is exactly the failure
    #     v1.14.0 closed.
    #   • EVERY ROW AT F = 1 means the fleet never wanted to grow, so the axis
    #     is costing runtime and buying nothing.
    if config.optimise_programme_scale and not config.model_rig_service_life:
        print("     WARN   optimise_programme_scale is ON but model_rig_service_life "
              "is OFF, so one rig serves any programme, nothing is ever "
              "concurrent, and the market cannot push back. The search "
              "is refused rather than run - it would report the ladder's top "
              "rung as a result. See programme_options().")
    # v1.21.0.  The SAME failure by the other route, and until this release it
    # was unguarded: the branch above tests one of the two ways to leave the
    # ladder monotone, and `market_model` is the other.  It was never possible
    # to reach before, because the market term was a flag nothing else keyed
    # off; it is a four-valued selector now and two of the four values leave
    # nothing pushing back on N.
    elif config.optimise_programme_scale and _market_mode(config) == "unbounded":
        print("     WARN   market_model is 'unbounded' with optimise_programme_scale "
              "ON, so prices never move, no ceiling binds, and every lever "
              "improves with N. The objective is monotone and every row will "
              "run to max_fleet_ships. That is a DIAGNOSTIC, not a result - "
              "read the fleet column as 'where the loop stopped'.")
    elif config.optimise_programme_scale and "fleet_ships" in df.columns:
        f = df["fleet_ships"]
        at_cap = int((f >= config.max_fleet_ships).sum())
        print(f"       Programme chosen: fleet median {f.median():.0f} ship(s), "
              f"max {f.max():.0f}  |  N median {df['programme_missions'].median():.0f}, "
              f"max {df['programme_missions'].max():.0f}  |  "
              f"{int((f <= 1).sum()):,} single-ship")
        if "trips_per_ship" in df.columns:
            binds = df["rig_trip_limit_binds"]
            print(f"       Rig life: {df['trips_per_ship'].median():.0f} trips median "
                  f"(calendar cap {df['rig_trips_calendar_cap'].median():.0f})  |  "
                  f"cycle bound binds on {binds.mean():.1%} of rows")
        if at_cap:
            print(f"     WARN   {at_cap:,} row(s) ({at_cap/len(df):.1%}) sit AT "
                  f"max_fleet_ships = {config.max_fleet_ships}. The ladder is "
                  f"binding, not bounding - check those rows have a finite "
                  f"market before reading their N as an optimum.")
        # v1.21.0.  The line above has always said "check those rows have a
        # finite market"; under a quantity WALL the run can answer that itself,
        # and it has to, because a wall does not blend the way the elasticity
        # curve did.  A row every ceiling clears is monotone in N again, so the
        # share of rows nothing bound is the real health check on this term.
        #
        # Asked as a QUESTION OF THE POPULATION rather than by naming a
        # destination.  `earth_surface` is the cell this is expected to fire on
        # (its ceilings are terrestrial production, 1e12-1e15 kg/yr, so nothing
        # can bind and it stays monotone in N exactly as it was before this
        # release), but hard-coding that name is the defect calc v1.19.2 fixed:
        # a conditional naming one member of a set instead of asking the set.
        if "market_clearing_fraction" in df.columns:
            bound = int((df["market_clearing_fraction"] < 1.0).sum())
            share = bound / len(df) if len(df) else 0.0
            print(f"       Market ceilings: bound {bound:,} row(s) "
                  f"({share:.1%})  |  median clearing "
                  f"{df['market_clearing_fraction'].median():.4f}")
            if bound == 0:
                print( "     WARN   NO row was bound by a market ceiling, so "
                       "nothing pushed back on programme size anywhere in this "
                       "run. Every N here is the ladder's top rung, not an "
                       "optimum. Expected at earth_surface, whose ceilings are "
                       "world production; anywhere else it means the payloads "
                       "are too small to reach a ceiling, or the destination "
                       "has no annual_market_kg entries.")
            elif share < 0.10 and at_cap:
                print(f"     WARN   only {share:.1%} of rows were bound by a "
                      f"ceiling while {at_cap:,} sit at max_fleet_ships. The "
                      f"unbound rows are monotone in N; read their fleet size "
                      f"as where the loop stopped.")

    n_viable = int(df["viable"].sum())
    elapsed  = (datetime.now() - t0).total_seconds()
    print("\n" + "=" * 75)
    print("  OK  PROFITABILITY ANALYSIS COMPLETE")
    print(f"      Evaluated  : {n:,} asteroids")
    print(f"      Viable     : {n_viable:,}  ({n_viable/n*100:.1f}% turn a profit)")
    print(f"      Unviable   : {n - n_viable:,}")
    print(f"      Elapsed    : {elapsed:.1f}s")
    print("=" * 75)
    return df


# ─────────────────────────────────────────────────────────────────────────────
# QUERY UTILITIES
# ─────────────────────────────────────────────────────────────────────────────
def top_profitable(df: pd.DataFrame, n: int = 20) -> pd.DataFrame:
    """Top-N most profitable asteroids."""
    return df.sort_values("profit_usd", ascending=False).head(n)


def filter_viable(df: pd.DataFrame) -> pd.DataFrame:
    """Asteroids where at least one (vehicle × propellant) yields positive profit."""
    return df[df["viable"]].copy()


def lookup_asteroid(df: pd.DataFrame, query: str) -> pd.DataFrame:
    """Find by designation OR name (case-insensitive substring match).

    regex=False, designations and names carry regex metacharacters ("(1)
    Ceres", "1999 RQ36"), which pandas' default regex=True would interpret
    as a pattern: "(1) CERES" silently matched "1 CERES", and a stray
    bracket raised re.PatternError.  Literal substring is what's wanted.
    """
    q = query.strip().upper()
    mask = df["designation"].astype(str).str.upper().str.contains(
        q, na=False, regex=False)
    if "name" in df.columns:
        mask |= df["name"].astype(str).str.upper().str.contains(
            q, na=False, regex=False)
    return df[mask]


print("\nOK  Helper utilities available:")
print("    top_profitable(catalog, 20)")
print("    filter_viable(catalog)")
print("    lookup_asteroid(catalog, 'Bennu')")


# ─────────────────────────────────────────────────────────────────────────────
# RUN & PREVIEW
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    catalog = build_profitability_catalog(CONFIG)

    if not catalog.empty:

        # ── Top-N preview ────────────────────────────────────────────────────────
        print(f"\n{'='*95}")
        print(f"    TOP {CONFIG.top_n_preview} MOST PROFITABLE ASTEROIDS")
        print(f"{'='*95}")
        preview_cols = [
            "designation", "name", "spectral_type", "comp_group",
            "estimated_mass_kg", "max_payload_kg",
            "bulk_value_usd_per_kg", "gross_M$", "cost_M$", "profit_M$", "roi",
            "vehicle", "propellant",
        ]
        show = [c for c in preview_cols if c in catalog.columns]
        print(catalog[show].head(CONFIG.top_n_preview).to_string(index=False))

        # ── Summary by composition group ─────────────────────────────────────────
        print(f"\n{'='*95}")
        print("    PROFITABILITY BY COMPOSITION GROUP")
        print(f"{'='*95}")
        if "comp_group" in catalog.columns:
            grp = catalog.groupby("comp_group").agg(
                n             = ("designation", "count"),
                viable_n      = ("viable", "sum"),
                mean_profit_M = ("profit_M$", "mean"),
                best_profit_M = ("profit_M$", "max"),
                mean_roi      = ("roi", "mean"),
            ).sort_values("best_profit_M", ascending=False)
            print(grp.to_string())

        # ── Vehicle / propellant selection summary ───────────────────────────────
        print(f"\n{'='*95}")
        print("    WINNING VEHICLE x PROPELLANT COMBINATIONS")
        print(f"{'='*95}")
        if "vehicle" in catalog.columns and "propellant" in catalog.columns:
            combo = (
                catalog.groupby(["vehicle", "propellant"])
                       .size().reset_index(name="n_asteroids")
                       .sort_values("n_asteroids", ascending=False)
            )
            print(combo.head(15).to_string(index=False))

        # ── Cost-component diagnostic ────────────────────────────────────────────
        # Average dollar breakdown; tells the user WHERE the money is going.
        # If launch dominates → consider a cheaper vehicle; if NRE/hardware
        # dominates → multi-mission amortisation will help; if WACC dominates →
        # shorter mission duration is the lever.  Shows breakdown for viable
        # missions when there are any, else for all evaluated rows so the user
        # can still diagnose what would need to change to become profitable.
        cost_cols = [c for c in catalog.columns if c.endswith("_cost_usd")]
        viable_df = catalog[catalog["viable"]]
        diag_df, label = (viable_df, "viable missions") if not viable_df.empty else (catalog, "ALL evaluated (no viable mission yet — try cheaper hardware / multi-mission NRE / Starship)")
        print(f"\n{'='*95}")
        print(f"    AVERAGE COST BREAKDOWN  ({label}, USD)")
        print(f"{'='*95}")
        if cost_cols and not diag_df.empty:
            means = diag_df[cost_cols].mean().sort_values(ascending=False)
            bar_scale = means.max() / 50 if means.max() > 0 else 1
            for col, val in means.items():
                bar = "█" * max(1, int(val / bar_scale))
                cat = col.replace("_cost_usd", "").replace("_", " ")
                print(f"  {cat:25s} {bar:<52s}  ${val:>15,.0f}")
