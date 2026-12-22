# Ratio-search port: implementation instructions

| | |
|---|---|
| status | **M0 built (calc 1.49.1, master v1.90.0); M1 built (calc 1.49.2, master v1.91.0), but for the engineered hold; M2 built (master v1.92.0), not wired; M3a-M3e built (master v1.93.0-v1.96.0); M3f built and wired (calc 1.49.4, master v1.97.0); M4 built and wired (calc 1.49.5, master v1.98.0); the pre-filter's second stage and the combo bound in Rust (M5, calc 1.49.6, master v1.99.0); es_core's internals made faster with no arithmetic touched (M6, master v1.99.1; M7, master v1.99.2; M9, mimalloc, master v1.99.3; M10, master v1.99.4; M11, master v1.99.5).** The combo loop around the search is planned in [COMBO_LOOP.md](COMBO_LOOP.md). See "Progress" below; the rest of this file is the plan as finalized |
| who starts it | the user, in chat, and nobody else (## 1). Started 2026-12-09 on the user's word ("begin implementing the new rust implementations") |
| finalized | 2026-12-03, host `Loggg`, while `_run10_2x2_calc-1.48.0_2026-11-20` ran on DESKTOP-PJS73RO |
| code it describes | commit `0c3ae36` (master 1.87.1, calc 1.48.0). Every line number is at that commit. Code moves: re-find each location by its NAME before trusting a number |
| where it lives | `rust/es_core/RATIO_SEARCH.md`, in git since M0 (## 12, item 3). Line numbers below are the 2026-12-03 plan's; re-find each by name |
| checked | its line citations, `CalcConfig` defaults, cross-references, Rust item names, verify.py lines and measured figures were checked by script against the code and `status.json` on 2026-12-03 (## C) |

---

## Progress (newest first; measurements and decisions as each milestone landed)

### After the records frame (2026-12-20): M13, allocation pre-sizing, declined

An allocation census (a counting `GlobalAlloc` around mimalloc, with
sampled backtraces resolved through the PDB, on 200 and 400 cislunar
beneficiated searched rows) counted about 31 allocations and 9
reallocations per candidate, about 6 KB, the reallocations mostly in
spacevalue's knapsack (`optimal_payload_mix`'s `mix` and `tier_taken`,
`capped_sale_value`'s `remaining`). M13 sized each of those Vecs once
(`with_capacity`, so no float moves), plus es_core's
`fleet_search_ladder`, `fleet_refinement` and `programme_options`, and put
the sizing loop's per-call phase view on the stack (`smallvec`).

- Bit-identical: the Stage 4 CSV byte-identical on 1,500 and 4,000 rows.
- No gain: 212.5 s against 213.0 s over four runs each on 4,000 rows
  (catalog cache on, `--workers 1`, builds in ABBA order in one session).
  A first A/B on 1,500 rows in AB order showed 7%; it was the session
  getting faster run by run, which AB order charges to the second build.
- Not merged. mimalloc (M9) already makes a small allocation cheap; what
  the profile charges to the allocator is spread across many call sites.
  Time builds in ABBA order.

### After run12 (2026-12-20): two candidates measured and declined

run12 (master v1.99.12) timed every destination at calc 1.49.10. A
beneficiated cell's wall clock follows the count of candidates its
concentration searches evaluate (the Rust report's `candidates` line: 1.92
billion on cislunar's default cell, 3.95 billion on `mars_orbit`'s, about 15
a search), while the sizing-loop, solver and ladder counts barely vary
between destinations. A native profile of 6,000 `mars_orbit` beneficiated,
searched rows (py-spy, a debug-symbol build of main) put the sizing loop at
about 31% of evaluation, the programme ladder (`key_native`) at 29%, rung
pricing 16%, spacevalue's `hold_refining` 12.5% and the allocator about 14%,
with no single hot spot.

- **M12, `programme_options` and the fleet ladder remembered per (trips,
  dials), and `fleet_refinement` per best fleet.** The profile charged them
  about 5%. Built, bit-identical on 1,500 and 4,000 rows, and no gain:
  95.1 s against 95.4 s on 4,000 rows with the catalog cache on, builds
  alternating. Identical-code folding attributes samples to the wrong
  symbol in this build, so count calls before trusting a profile's ranking.
  Not merged.
- **An early refusal for searches that find nothing** (about half of
  beneficiated search time at run11). Pass-by-pass dumps of refused
  candidates show the damped loop oscillating around a fixed point a few
  kilograms above zero (payloads 0.4 to 7 kg in the last viable passes)
  until the step falls below `_DAMP_MIN_STEP`: the refusal is the loop's
  failure to converge, not infeasibility, so no bound computed before the
  loop can predict it exactly. The pre-filter already refuses what the
  EP-stage floor rules out.

What is left is either arithmetic already in Rust with a flat profile, or
a model decision this port must not make: the density of the concentration
and programme grids (`concentration_search_steps`,
`programme_search_steps`) sets the candidate count, and changing it moves
numbers.

### M11 (beyond the plan), master v1.99.5 (2026-12-11)

Every dict read by name built and hashed a new Python string; the keys are
now interned once per name and thread (`pykey`). A handle builds in about
11 us instead of 20, and each search call's candidate dict parses faster
too. Released with L1 of [COMBO_LOOP.md](COMBO_LOOP.md); see there.

### M10 (beyond the plan), master v1.99.4 (2026-12-11)

After mimalloc, `After`'s seven named reads and the hold's rate lookup
were the largest lookups left, and the knapsack's answer was still cloned
into the shape and again into the sold load. The reads now go to their
known places (checked by name, scanning on a miss), the rate lookup walks
on from its last find, and the mix, its names and the ladder's sale terms
are moved or borrowed. About 4.5% off the search (79 to 76 us a combo),
every answer bit-identical. What a profile ranks next is arithmetic: the
rocket solver, the sizing loop and rung pricing, each 7-10%.

### M9 (beyond the plan), master v1.99.3 (2026-12-11)

A native profile at master v1.99.2 put 28% of the search in the Windows
heap. The largest caller was spacevalue's `hold_refining`, which allocates
its mix on every call and is out of scope here. es_core's global allocator
is now mimalloc. That moves every allocation in the module, the knapsack's
included, off the process heap and touches no arithmetic. About 23% off
the search (103 to 79 us a combo, builds alternating), and every answer is
bit-identical. Left: the owned mix names (`evaluator::Shaped`) and the
`Vec`s that `to_loop` and `shape` build per frame are now cheaper to
allocate, so remove them only if a profile still ranks them.

### M7 (beyond the plan), master v1.99.2 (2026-12-11)

A native profile at master v1.99.1 still put about 29% of the search in
heap calls and 16% in `memcmp`, most of it M6's slot map checking each
loop input's name every frame. Names are now compared by address first
(`es_core::same`, exactly `==`), the handle sorts its phases and resolves
their refinery rates once, and the ladder's phase table is shared and
the frame's sale terms and mix moved rather than cloned; the native key's
ladder maps come from a small thread-local pool, cleared rather than grown
from empty each call. About 21% off the
search (133 to 105 us a combo, builds alternating), every answer
bit-identical. Left: the mix's phase names
are still owned `String`s per frame (the knapsack's answer,
`evaluator::Shaped`), and spacevalue's `hold_refining` allocates its mix on
every call (a spacevalue release, out of scope here).

### After M6: where the next round must look (2026-12-11)

Measured at master v1.99.1 on this host, cislunar benef/search, one worker,
wall clocks accumulated around calc's functions with no profiler attached
(400 rows; a sample, so read the shares, not the seconds):

- `evaluate_combo` (the native search and its wrapper) is 73% of
  `evaluate_asteroid`, `_bound_key` 12%. What is left in Python is about
  15%: porting the rest of the per-asteroid loop nest is worth at most that.
  The next real gain is inside `M3fHandle.search` itself.
- **Finding: `_prefilter_probe` is not a target.** A cProfile of 120 rows
  put it level with `evaluate_asteroid`, but it is the pre-filter's
  diagnostic over a fixed probe of at most 200 rows, once per run; on a full
  catalog it is a few seconds. A short sample inflates every fixed cost it
  contains, the catalog load included (51 of 63 s at 120 rows).

### M6 (beyond the plan), master v1.99.1 (2026-12-11)

A native profile of `M3fHandle.search` after M5: about 35% heap allocation,
10% SipHash on the ladder's integer-keyed maps, 10% string compares
matching the loop's input names against `sizing::slot`, and the model's own
arithmetic the minority. Changed, with no arithmetic touched: an Fx hash
for the ladder's maps (none is iterated), `evaluator::Shape` borrows the
phase tables instead of cloning them per frame, the loop's inputs go through
a slot map computed once (checked name by name, `in_from_names` on any
difference), and the frame reads `to_loop`'s fixed lists at their places.
Pre-sizing the maps was measured and dropped (no gain past the noise).

### M5 (beyond the plan), master v1.99.0 / calc v1.49.6 (2026-12-11)

- A profile after M4 (120 benef rows): the native search 48% of the
  per-asteroid time, `_closes_carrying_its_own_stage` 27%, `_combo_key_bound`
  14%. Both now run in Rust (`es_core.Prefilter`; `M3fHandle.bound`), with
  `_pass1_cascade` and `_ep_stage_floor` shared (`src/prefilter.rs`).
- **Finding: a per-call A/B charged the bound for the handle it builds.**
  The bound reads the combo's `M3fHandle`, which the combo's search would
  build anyway, so `bound_ab.py`'s paired calls priced it at -3% on raw
  ore; paired whole asteroids (`keyonly_ab.py --switch _NATIVE_BOUND`) put
  it at +13.9%. Price a change by the unit that pays for everything it moves.
- **Finding: two config fields are ints** (`mining_hardware_kg`,
  `return_vehicle_dry_kg`); an exact-float parse handed back every call
  until it took an exact int as Python's arithmetic does.

### M4, master v1.98.0 / calc v1.49.5 (2026-12-10)

- **The ratio loop in Rust** (`M3fHandle.search`, `frame::search`): ## 5.5
  line for line, every `**` through `py_pow`, `pow(step, 0.5)` never
  `sqrt`, the centres' float equality, `max`'s first maximum; one crossing
  per combo. A combo with any candidate Rust cannot reproduce is handed back
  whole to calc's loop, which then tries its candidates one at a time
  (counters `search_rust` / `search_python`).
- **The shadow is `frame_ab.py --m4`**: every combo searched both ways,
  bitwise. The `--m3f` replay remains the per-candidate shadow, losers
  included.
- **Finding: the plan's plant could not fail.** `sqrt(x)` and `pow(x, 0.5)`
  differ on about 0.05% of arguments on this host (2 M draws), and a
  combo's refinement step takes few distinct values, so a sample of 876
  combos missed it. `planted_search_defect` flips one bit of the half step
  instead (caught on 18 of 876).
- Next: the engineered hold's capped rungs and the elasticity market (the
  remaining hand-backs, both off by default); then a fresh profile: the
  per-combo Python (the pre-filter's second stage, the combo bound) is what
  is left of the search.

### M3f, master v1.97.0 / calc v1.49.4 (2026-12-10)

- **M3f-a, the frame end to end** (`src/frame.rs`): M3a through M3e chained
  from the handles, every repair a native recursion (a tried repair, the
  relax pair's first maximum by `selection_key`, the settle-up's). Held to
  every live frame by `verify_sections.py --m3f` (the audited shadow of
  ## 8.2: losers and nested frames included), on eleven configurations.
- **M3f-b, wired** (calc 1.49.4): `evaluate_combo` evaluates its key-only
  candidates through an `es_core.M3fHandle`; counters `frame_rust` /
  `frame_python`; the stale-build guard reads `M3F_EVENTS` and
  `M3fHandle`; check 8's hook (## 8.3, the M3 row) is `_ES_FRAME_HOOK`, fed
  each candidate's events (every frame's answer; every ladder's ceiling,
  rungs and capped sales), with a parity plant (`halfsolves`).
- **Finding: the first wiring was slower on raw ore** (-9.8% of search on
  1,000 raw rows, +34% on benef). A py-spy native profile put about 85% of
  `m3f_key` in marshalling (dict reads, exact-type checks, re-reading the
  cargo table and phase lists on every frame) and about 15% in the model.
  The handles are now parsed once per combo (`M3fHandle`) and built once
  per body in Python; the same samples then measured +25.4% raw and +69.6%
  benef.
- **The body-budget resize became a native recursion** after a profile of
  the wired build showed its hand-backs (1.1% of benef candidates on 120
  rows, all `body_resize`) taking a third of the search time. Remaining
  hand-backs: `price_engineered_hold=False` `engineered` 1,898 of 11,531
  frames; elasticity all. Next: M4 (the ratio loop, one crossing per
  combo), then the engineered hold's capped rungs.

### M3e, master v1.96.0 / calc v1.49.3 (2026-12-10)

Two parts, one release.

- **The ladder's helpers are native and wired** (`src/helpers.rs`): the
  learning curve, calendar multipliers, mining reliability and fleet
  refinement, called back only where the port refuses. `verify_helpers.py`
  holds them to calc's (a 200,405-call grid with the raising edges, and every
  call of a live run); the audited ladder compares every native answer it
  makes. **Finding:** the refinement's fleet ladder is the UNFILTERED one
  (`_programme_ladder_cached` builds it before the body-resource budget drops
  rungs), so calc passes it; a ladder re-derived from the rungs Rust is handed
  differs whenever the budget binds.
- **The prologue, programme choice and key, native, replay only**
  (`ladder::key_native`, `es_core.m3e_programme`, `verify_sections.py
  --m3e`). The ladder's callbacks became optional, so with none given an
  answer only Python could give (an elasticity market, an engineered hold's
  capped rung) refuses the key by reason instead. Measured hand-backs: raw
  cislunar 193 of 6,053 frames are the body-budget resize (a recursion);
  `price_engineered_hold=False` 774 of 1,185; elasticity all of them.
- **Next, M3f:** chain M3a-M3e from the handles (`ComboHandle.key()`): build
  `cost::In` from the settled state, the vehicle, propellant, ops and config
  read once per run, then wire it into `evaluate_combo` with the version
  guard and hand-back counters. The body-budget resize should become a native
  recursion (3% of raw frames).

### M3d, master v1.95.0 (2026-12-10)

`evaluator::shape`: the delivered value and the mission shape, through
`m3c2a_settle(..., through_plant=True, through_shape=True)` and
`verify_sections.py --m3d`. 13,170 frames over five configurations reached
the cost prologue with every local identical; the plant was caught. **Finding:**
Python 3.12+ `sum()` over floats is Neumaier-compensated, not plain addition;
`py_sum` ports it (the hold volume and the raw sale terms differed by an ulp
until it did). Unexercised: the duration refusal and the cargo-volume refit.

### M3c2a, master v1.95.0 (2026-12-10)

`evaluator::settle2a`: the containment settle, held to the plant settle's
first line. Findings:

- **The knapsack step is the loop's own.** The loop already takes
  `_hold_refining` and `_cargo_water_kg` through spacevalue's crate on every
  pass (the gate proves it against Python's), so `sizing::hold_and_water`
  is that block, lifted, and called at the payload flown.
- **The feed-budget refit here reads the loop's `return_dry_kg` and the NEW
  `structure_frac_eff`** (the closure reads the current value of each), and
  returns whatever the nested call answers: a plain recursion, not a tried
  one.
- Measured: 26,637 frames over four configurations, 452,404 locals
  identical, 8 refusals and 17 refits as Python's.
- **M3c2b, the plant settle, followed in the same release.** Its
  helpers already existed as the loop's proven ports (the dig clock, the
  processing power, the thrust requirement) and its overshoot repair calls
  the same solver (`crate::solve`), so it is new arithmetic around old
  parts. 29,535 frames over five configurations, 15,189 repairs (RTG
  ceiling, overshoot, liquid volume) and 1,258 refusals as Python's.
- **Next, M3d:** the delivered value and the mission shape (7986-8164):
  `optimal_payload_mix` on the hold (spacevalue's crate), the cargo-volume
  refit, the cruise, liberation, programme scale and market blocks, the
  sale terms and the reliability constants. Its boundary is the cost
  prologue's first line, where M2's port takes over (M3e).

### M3c1, master v1.94.0 (2026-12-10)

`evaluator::settle1`: the volume cap to the mass balance. 5.4.5 allows M3c
to split at its banners; this is its first part, and the boundary it is held
to is the containment settle's first line.

- **A "tried" repair is a third kind of exit.** The ISRU feed-budget refit
  and the volume reclose call the nested evaluation and return its answer
  only when it is not None; otherwise the frame goes on. Rust answers the
  nested call's arguments and, with them, what the frame does if it comes
  back None (`Next1::Try`), and the harness follows whichever the frame did.
- **What the frame reads off the loop** (`isru_feed_kg`, `trial_payload`,
  the cascade's payload and the two mass ratios) is now on `sizing::Ran`.
- Measured: 27,078 frames past the loop over four configurations, 447 tried
  repairs; every local the containment settle reads identical. The
  `m_payload <= 0` refusal never occurred in a sample.
- **Next, M3c2:** the containment settle (7750-7829) and the plant settle
  (7830-7985), which call the solver, the knapsack (`_hold_refining`,
  `_cargo_water_kg`) and `_downstream_of_hardware`, and recurse through the
  overshoot and plant-ceiling repairs. Its boundary is the delivered-value
  section's first line; `capture_sections.py --sections` lists both live-in
  sets.

### M3b, master v1.94.0 (2026-12-10)

`sizing::run_native` and `evaluator::after_loop`. Findings:

- **The loop itself did not need porting**, only calling: `sizing.rs`
  already runs it, so M3b builds its `In` from M3a's named values
  (`in_from_names`, every one `SizingLoop.run` requires or none) and starts
  it from the same state. Its answer is held to `SizingLoop.run` on
  Python's own keywords, which the gate holds to Python's loop.
- **A recursion is a request, judged by the child it starts.** The relax
  pair and the two refits become the arguments of the nested calls; the
  live harness records each child's arguments as it starts and holds them to
  the request. M3f unmocks them.
- **Default runs never reach the relax pair at cislunar benef/search** (all
  3,801 recursions were refits); turning the prunes off, or raw/search,
  does (79 and 382). The gate runs both.
- Measured: 275,793 live loops over four configurations, every state and
  every next move as Python's.

### M3a, master v1.93.0 (2026-12-09)

`src/evaluator.rs::to_loop`: the evaluator's first line to the sizing loop's
call, against live Python frames (`verify_sections.py`). Decisions and
findings:

- **Replayed online, not from a capture file.** 5.4.5 replays each section
  against snapshots; for M3a the loop's own keywords are the boundary, and a
  live run reads them at the call with the frame's original arguments in
  hand, so no serialisation stands between Python and the comparison. The
  capture tool stays for the sections whose boundary is not a call.
- **No `sections` cargo feature yet.** M3a's entry, like M2's, is a replay
  function in the normal build that no run calls; the feature that keeps
  section entries out of production matters once a section can be confused
  with a wired path (M3f).
- **Handles hold what Python resolves once.** The run handle carries the
  config fields and the three ops rows these sections read; the body handle
  `AsteroidContext`'s fields; the combo handle the vehicle and propellant
  constants Python caches on the row dicts, and the per-(body, propellant)
  ISRU answers. The candidate is the evaluator's own arguments.
- **What real runs never reach, the fuzz does.** No candidate a search
  makes is refused before the loop (the pre-filter removed them), and the
  callers never pass `aero=None`; `--m3a-fuzz` calls the evaluator directly
  and found every refusal agreeing (6,549 of 30,000 cases).
- Measured: 159,499 real frames over three configurations, 31.9 M keywords
  identical, every keyword either computed or held to its source.

### M2, master v1.92.0 (2026-12-09)

`src/cost.rs` ports `_mission_cost_prologue` and `verify_prologue.py`
captures, replays and fuzzes it (5.3). Decisions and findings:

- **The boundary is the Python function's own conversions.** The port reads
  the values `_mission_cost_prologue` reads after its `float()`, `.get(...,
  default)` and truthiness (`prologue_inputs`); passthrough slots (the
  contingency fraction, the learning rate, the stay and duration, the ops
  constants, the three config flags and the NRE count) arrive raw and are
  held to their exact type. M3 reads the same values from its own handles.
- **No calc change, so no calc stamp.** 5.3 says "not wired until M3", and
  10 asks every milestone for a calc bump; the second does not apply to a
  milestone that changes no calc line. Master only.
- **`**` is the C runtime's `pow` behind CPython's special cases** (a zero
  exponent or a base of 1.0 gives 1.0); everything else CPython would raise
  on, and an infinite exponent, hands back. The fuzz found the second: 338 of
  194,063 cases, all WACC with an infinite duration, which no mission has.
- **Hand-backs left for M3 to decide:** the FAA fee (not ported; off by
  default) and a missing `rig_trips` (the evaluator always passes it).
- Measured: 29,437 real calls identical in all 43 slots across five
  configurations with every branch taken; 151,745 fuzzed cases identical,
  none differing; the planted build caught on every call.
- **M3's capture tool is built** (`capture_sections.py`, 5.4.5 steps 1-6):
  the 25 boundaries, the live-in sets (it found that the set-up lines before
  the first banner store locals later sections read, e.g. `leo_cap`; the
  first derivation missed them), and per-frame snapshots, with `--check` as
  its proof (the loop boundary's 377,300 pairs on 5 asteroids, 0 differing,
  a planted ulp caught). Capture cost: 73.5 s for 5 benef/search asteroids,
  so a 40-row sample is about ten minutes. The Rust `sections` feature and
  M3a-M3f are not started.

### M1, calc 1.49.2 (2026-12-09)

Built as 5.2 says for the default hold: `ProgrammeLadder.run` takes
`sale_terms`, `surplus_frac`, `engineered` and `sale_hook`, and a capped rung
on a hold that is not engineered is sold in `ladder.rs` by
`spacevalue_cargo_core::capped_sale_value` (`Cap::Native`, with Python's memo
semantics). **Not done, and why:** 5.2.1 step 6, the engineered hold
(`price_engineered_hold=False`, off by default), still calls back; its
knapsack with caps is a second port that no default run reaches.

What the gate found that this file did not foresee:

- **The winner's sale must reach Python's memo.** Python's ladder fills
  `cap_by_programme` as it sells, so the winner's full re-price reads the
  memo. A natively sold winner was sold a second time there, which check 8
  counted (raw/search: 6,197 sales against Python mode's 6,196). The ladder
  now returns the winner's `(value, unsold, surplus)`, and calc seeds the memo
  entry exactly as `_price_programme` builds one. Parity then matched.
- **What M1 saves (5.2.6), `ladder_ab.py` (per ladder, paired, cislunar):**
  benef/search 4.29% +/- 0.03% and 4.27% +/- 0.03% of search; raw/search
  4.28% +/- 0.03% and 4.36% +/- 0.03%. The sampler had said ~4%. Every
  answer compared, 0 differing.

### M0, calc 1.49.1 (2026-12-09)

Built as 5.1 says, with one change the gate forced:

- **The Rust ladder returns the winning rung's `total_cost` and `g`.** 5.1.3
  step 4 had key-only search price the Rust ladder's winner `full=False` in
  Python. That is a rung the ladder already priced and handed to check 8's
  hook, so check 8 counted it twice: `check8_guard.py parity` failed on
  rungs (raw/search 33,876 in Rust mode against 33,101; benef/search 172,815
  against 168,809) while each mode passed check 8 alone, exactly the failure
  parity exists for. The ladder's answer is now `(best_n, best_f, best_w,
  priced, total, g)` and key-only search reads the last two; no Python price
  is made, and parity matched on every count. So M0 is not "no Rust": it
  rebuilds `es_core`.
- **Type census (5.1.3 step 8), benef/search 20 rows, both modes:**
  `profit_usd`, `gross_value_usd`, `total_cost_usd`, `max_payload_kg` and
  `_target_ratio` are `float`, `settle_repairs` and `sizing_damped` `int`,
  `_beneficiate` `bool`. No numpy scalar: M3's Rust key can return Python
  floats as they are.
- **What M0 alone saves (5.1.6), `keyonly_ab.py`, cislunar, Rust mode:** benef/search
  11.25% +/- 2.75% and 10.88% +/- 2.18% of search (150 rows, two runs);
  benef N = 1 9.03% +/- 1.52% and 8.50% +/- 1.46%; raw/search 3.41% +/-
  0.93% (1,000 rows). In Python mode it saves nothing measurable (0.80% +/-
  1.30%): the Python around the loop dwarfs the dict. Every pair of rows
  compared, 0 differing; every winner self-checked, 0 mismatches.

---

## 0. For the agent picking this up: read this section first

These are instructions, not a proposal: the design decisions are made
(## 1, ## 4). Where this file and the code disagree, the code is the fact.
Stop and tell the user, and do not reconcile the two by guessing.

### 0.1 Before you do anything

1. **Get the user's go-ahead in chat.** The user decided the work starts only
   on their word, even after the campaign finishes. "The run finished" is
   not a go-ahead.
2. **Check whether the campaign is still running.** Read
   `asteroid_pipeline/_run10_2x2_calc-1.48.0_2026-11-20/status.json`. A cell
   with `started` and no `finished` means it is running. At writing,
   lunar_surface benef/search-on was running and the four cislunar cells
   were still to come.
3. **While it runs, change nothing the run checks.** See ## 9. In short:
   never edit `master.py`, `modules/`, `run_pipeline.py`, `requirements.txt`
   or `requirements-rust.txt` in the OneDrive checkout, and never
   (re)install `es_core` or `spacevalue_cargo_rs` into the interpreter the
   campaign uses. Either one halts the campaign at its next cell.
4. Read, in this order:
   - this file, all of it;
   - [README.md](README.md) here: what es_core ports, the gate, "How to price
     a change", "Where the time goes now";
   - [HANDOFF.md](HANDOFF.md): how the ladder port was gated across hosts;
   - the repo's `CLAUDE.md`;
   - `verify.py`'s header and `check_bound` (check 8).

### 0.2 Hard rules (from CLAUDE.md and the user's memories; these win over this file)

- **Bit-identity.** Every output byte must equal today's Python. "Close" is a
  failure. A refactor that reorders float operations changes the proof even
  when nothing visible moves.
- **Never run Stages 1-3.** Use `--stages 4` on copied inputs (## 9.3).
- **No silent fallback** (user decision, ## 1). Every hand-back to Python is
  counted by reason and printed, and the run fails over a limit.
- **Rust is the default wherever it is installed.** A calc change that a Rust
  path does not model is ported in the same release, never routed around it.
- **Never size a port from cProfile.** Use per-call paired timing for a small
  change and `bench_rust.py` (whole asteroids, interleaved) for a port.
- **Commits:** no `Co-Authored-By` trailers in this repo. Read
  `git show --stat` after every commit. Never `git stash`.
- **Printed strings are ASCII** (Windows cp1252 stdout).
- **In the clone, run `python`, not `py`.** The `py` launcher follows a venv
  only through `VIRTUAL_ENV`, and on DESKTOP-PJS73RO a stray `py` can reach
  the interpreter the campaign uses. Where this file writes `py X.py` (CLAUDE.md's
  habit), run `python X.py` with the clone's venv active.
- **Shell traps on Windows:** never `python - <<EOF` or a bare `python`
  without a script (it opens an interactive prompt and hangs). Write each
  script to a file and run `python f.py < /dev/null`.
- **A check that cannot run never says it passed**, and every new check is
  fed a planted wrong answer before its clean result is trusted.

### 0.3 Map of this document

| section | what |
|---|---|
| 1 | the user's decisions |
| 2 | the evidence for doing this port |
| 3 | how Stage 4 search works today, with locations |
| 4 | the design: the candidate key and "Rust chooses, Python re-evaluates" |
| 5 | milestones M0-M4, each with tasks, gates and done criteria |
| 6 | the equivalence contract: Python semantics to reproduce |
| 7 | hand-back accounting, the version guard, loud fallback |
| 8 | verification: harness changes, plants, check 8 hooks |
| 9 | working without touching the campaign |
| 10 | release bookkeeping per milestone |
| 11 | risks and how each is caught |
| 12 | questions still open |
| 13 | when something fails: in the gate, in a cell, after a release |
| A | appendix: function inventory, dial defaults, candidate counts |
| B | glossary |
| C | how this file was checked, and how to re-check it |

### 0.4 The first session after the go-ahead, in order

1. Confirm the go-ahead is in chat, and read `status.json` (0.1).
2. Choose the host: `Loggg` while the campaign runs (## 9.4).
3. Clone economicspace and spacevalue outside OneDrive; check out spacevalue
   at es_core's pinned tag (## 9.2). Copy this file from the OneDrive
   checkout into the clone at `rust/es_core/RATIO_SEARCH.md`; it is not in
   git yet (## 12, item 3). From then on, keep the clone's copy current, and
   write measurements and decisions into it as each milestone lands.
4. Create and activate a venv for the clone; `pip install -r
   requirements.txt` and `pip install maturin==1.9.6` (README "Build");
   `py platform_check.py --lock requirements-lock.txt` names any package
   that differs from the lock.
5. Copy the inputs and build the work dir (## 9.3).
6. **Prove the environment before editing anything.** Run `gate_all.sh` on
   the unmodified clone; it must pass with every plant caught. A failure
   now is the environment's, and finding it after an edit would cost a
   day of blaming the edit.
7. M0, step 1: the two `verify.py` baselines (## 5.1.3).
8. Branch `ratio-search-m0` (never a name that looks like a tag) and begin
   M0 at step 2.

---

## 1. Decisions (user, 2026-12-03)

These override anything else in this file.

1. **Scope: M0 through M4.** The user accepts the maintenance cost: after M3,
   every calc change to the evaluator is ported to Rust in the same release.
   Build the milestones in order, and pass each one's gate before starting
   the next.
2. **Start: only on the user's word**, given in chat.
3. **Staleness guard: the exact calc version, and nothing fails or falls back
   silently.**
   - On a version mismatch, `auto` runs Python LOUDLY and `=1` refuses
     (## 7.3).
   - Per-candidate hand-backs are counted by reason, printed every run, and
     fail the run over a limit, starting at 1% of candidates (## 7.2).
   - Consequence the user accepted: a config the evaluator refuses wholesale
     (an elasticity market) fails in Rust mode and needs
     `ECONOMICSPACE_RUST=0`.
4. **Machine: either one**, following ## 9 for as long as the campaign runs.

---

## 2. Why this port

### 2.1 Measured, full catalog (the live campaign's `status.json`)

27 of 32 cells finished (the 28th, lunar_surface benef/search-on, was
running), calc 1.48.0, Rust on, every component 100% Rust. Every figure in
this section and in ## A.3 was recomputed from `status.json` on 2026-12-03.

| | hours | share of 234 h |
|---|---|---|
| beneficiated cells (13) | ~209 | ~89% |
| raw cells (14) | ~25 | ~11% |
| search on minus search off, six beneficiated pairs | ~14 | ~6% |

Per-cell wall clocks (hours): geo raw 1.81/1.88, benef 13.15/14.33;
earth_surface raw 1.48/1.50, benef 10.10/12.33; leo raw 1.71/1.73, benef
13.62/15.27; mars_surface raw 1.79/1.95, benef 12.63/16.40; mars_orbit raw
2.35/2.30, benef 25.83/27.69; gto raw 2.18/2.35, benef 19.31/22.69;
lunar_surface raw 0.89/0.91, benef 5.83 (search off). Each pair is search
off/on.

Core time per sizing-loop call on beneficiated search-off cells (cell
seconds x `avg_cores` / the "sizing loop" count): lunar 59 us, geo 67,
leo 73, mars_surface 76, gto 78, earth_surface 79, mars_orbit 90.

### 2.2 What that says

- **Cell time is proportional to the number of candidates evaluated.**
  mars_orbit is slowest because it makes the most sizing-loop calls (10.1
  billion against geo's 7.3), not because each costs much more.
- **The per-candidate cost is the lever.** The Rust sizing loop is a few us
  of the 60-90. The rest is Python in `_evaluate_combo_at_ratio` around it,
  plus Python-to-Rust crossings: 1.4-9.8 billion cargo calls and 3.4-5.5
  billion solver calls per beneficiated cell.
- **The ladder is no longer the lever.** Search on costs only ~6% of the
  campaign over search off. Making the ladder free saves at most that.
- **Raw-cell work is not the lever.** The pre-filter and combo bound are ~18%
  of raw search, but raw cells are ~11% of the campaign (~2% overall).

### 2.3 What is NOT yet known (measure before and after each milestone)

- How the ~70 us splits between Python sections at calc 1.48. The README's
  sampler profile is from 2026-11-16 (calc 1.46.0), before
  `separate_ep_units`.
- What M0 alone saves. It is the first real number; see ## 5.1.6.

---

## 3. How Stage 4 search works today

### 3.1 Call graph (calc.py at `0c3ae36`)

```
build_profitability_catalog
  _evaluate_chunk (10240)              one worker's block of asteroids
    evaluate_asteroid (9839)           one asteroid; returns the full row
      for vehicle x propellant (candidate_combos 9595):
        for dv option (asteroid_dv_options 3612) x isru mode:
          pre-filter: _combo_close_terms / _closes_with /
                      _closes_carrying_its_own_stage (4503)
          for power_mode:
            combo bound: _combo_key_bound (9115), skip if <= best_key
            evaluate_combo (9367)      the ratio search; returns a full result
              _evaluate_combo_at_ratio (6844) once per ratio tried
            key = selection_key(result) (8876); keep the best
      format payload_mix, add asteroid fields to the winner
```

`evaluate_asteroid` reads nothing from a combo's result but
`selection_key(result)`. `evaluate_combo` reads `selection_key` plus
`settle_repairs` and `sizing_damped`. No other field of any candidate is
read until the asteroid's winner is known.

### 3.2 The ratio search (`evaluate_combo`, 9367-9533)

- `use_beneficiation` False: one solve, `solve(1.0, False)`.
- Otherwise:
  1. `solve(1.0, False)`, the raw candidate: `best`, `best_r = 1.0`.
  2. `old` tracks the best candidate with no `settle_repairs` and no
     `sizing_damped`; `und` the best with no `sizing_damped`. Both start at
     the raw candidate when it qualifies, else `(-inf, -inf)`.
  3. `r_max = saturation_ratio(phases, recovery, max_concentration_ratio)`
     (8991).
  4. If `r_max <= 1.0`, go straight to `_past_purity`.
  5. Grid: `n = max(2, concentration_search_steps)` (default 7);
     `candidates = [r_max ** (i / (n - 1)) for i in range(n)]`; for each,
     `solve(r)` (beneficiate True), updating `best`, `old` and `und` with
     strict `>`.
  6. Refine, if `best` exists and `n > 2`: `step = r_max ** (1/(n-1))`;
     centres `[old_r, und_r]` if `old_found and old_r != und_r` else
     `[und_r]` (with `und_r = best_r` when not `und_found`), plus `best_r`
     if absent; for each centre, `centre / step**0.5` and
     `centre * step**0.5` within `[1, r_max]`.
  7. `_past_purity`: when `search_concentration_past_purity` (default True),
     `top = max_concentration_ratio` (default 50) is above `r_max`, and the
     market mode is `capacity_cap` or `unbounded`: a geometric grid from
     `lo = max(1, r_max)` to `top` with `n - 1` points, then the two
     half-steps around the best of those.
- Every comparison is a strict `>` on `selection_key` tuples, so ties keep
  the earlier candidate. Order of evaluation is part of the answer.
- **`best_r` is NOT the winner's ratio.** The grid sets it beside `best`, but
  the refine loop (`best_key, best = key, res`, 9532) and `_past_purity`
  replace `best` without touching it. It means "the coarse grid's winner"
  and is read only to choose the refine centres. Anything that needs the
  final winner's ratio must not read `best_r`, and must not start updating
  it either: that would move the centres of later refines in a future edit.
  M0 avoids the question by having every key carry its own ratio (## 4.1).
- `selection_key(None, config)` is `(-inf, -inf)`, so `key` is computed for a
  refused candidate too; every update is guarded by `res is not None`.
- Candidates per combo at the defaults: 1 + 7 + up to 6 + up to 8, about 22.

### 3.3 The evaluator (`_evaluate_combo_at_ratio`, 6844-8873)

Sections, in order (section banners are `# ── ... ──` comments;
`rust/es_core/analyse_profile.py` attributes samples by them):

| lines | section | notes |
|---|---|---|
| 6876-6990 | per-combo constants | vconsts, sizing_consts (cached on the row dicts), dv penalty, TPS, ISRU feed and processing, `ctx` |
| 6991-7110 | power and EP set-up | power mode, `_ep_device_consts`, tankage, boil-off flags, refinery and ISRU plant rates |
| 7110-7261 | loop set-up | return-coast boil-off, starting state, `water_wh`, the nested repair helpers `_solved_again`, `_solved_under`, `_refit_to_plant_ceiling`, `_refit_to_feed_budget` |
| 7262-7349 | Rust loop call | `_ES_LOOP.run(**49 floats, 17 bools, callbacks, cargo)`, kinds 0-4 |
| 7350-7618 | Python loop | runs only on kind 0 or in Python mode |
| 7619-7641 | exits | refuse, damped-not-converged, relax pair (`max(..., key=selection_key)`) |
| 7642-7742 | volume cap, ISRU feed budget, throughput, beneficiation mass balance | refits by recursion |
| 7743-7822 | containment settle, `_downstream_of_hardware` | `_hold_refining`, `_cargo_water_kg` |
| 7823-7977 | plant settle | power, refinery, ISRU plant, RTG ceiling, overshoot repair, liquid volume |
| 7978-8029 | delivered $/kg | `optimal_payload_mix`, cargo volume refit |
| 8030-8164 | cruise, liberation, programme scale, market, reliability | duration, cadence, rig trips, sale terms |
| 8165-8229 | cost prologue | `_mission_cost_prologue` (5839), market pool |
| 8230-8516 | `_price_programme` (nested) | tail, reliability, saturation, capacity branch |
| 8517-8616 | programme choice | body-resource-budget resize, Rust ladder or Python ladder, the winner re-priced `full=True` |
| 8617-8873 | the result | ~133-key dict |

Of the 38 `# ──` banners between 6844 and 8873, only the 25 indented four
spaces (the function body's own level) are section boundaries. The other
13 are not, and a tool that treats them as boundaries maps them wrongly:
7492 is inside the Python loop; 8288 and 8348 are inside the nested
`_price_programme`, a different code object; 8644-8821 are comments inside
the result dict literal.

Recursion: every repair re-enters `_evaluate_combo_at_ratio` with a
`payload_cap_kg`, `_repair_depth + 1` (at most `max_settle_repairs`, 4 since calc 1.50.0), `_damped_steps`
accumulated, and `_relax` / `_resize_load` threaded:

- `_refit_to_plant_ceiling`, `_refit_to_feed_budget` (also from Rust loop
  kinds 3 and 4);
- the volume reclose (`reclose_volume_capped_hold`);
- the settled-overshoot repair (`repair_settled_overshoot`, calls the solver
  then re-enters);
- the liquid-volume cap (`model_launch_liquid_volume`);
- the cargo-volume refit (`model_cargo_volume`);
- the relax pair: `max(_solved_again(..., False), _solved_again(..., True),
  key=selection_key)`;
- the body-resource-budget resize (`model_body_resource_budget`):
  `max([_solved_again(..., False)] + loads, key=selection_key)`.

Two repairs mutate the dict they return: `reclosed["volume_fits"] = False`
and `refit["volume_fits"] = False`. Neither touches a key field.

### 3.4 What is Rust today (es_core and spacevalue_cargo_rs)

| component | Rust object | crossing | what stays Python |
|---|---|---|---|
| solver `max_return_payload_kg` | `es_core.Solver` (lib.rs) | per call | everything around it |
| sizing loop | `es_core.SizingLoop` (sizing.rs `run_loop`) | once per candidate | prologue, settle-up, pricing |
| knapsack inside the loop | `spacevalue_cargo_core`, linked | none | callbacks when inputs are not exact |
| programme ladder | `es_core.ProgrammeLadder` (ladder.rs) | once per ladder | capped rungs priced by calling Python's `_price_programme`; memo helpers by callback (with a cross-call memo) |
| calc's own cargo calls | `spacevalue_cargo_rs._capped_sale_value`, `._hold_refining` (knapsack holds) | per call | raw holds |

Wiring in calc.py:

- `_load_rust` (4954) resolves `ECONOMICSPACE_RUST` (unset/auto, 1, 0),
  refuses planted builds, compares `es_core.SizingLoop.STATE_NAMES` with
  `_ES_STATE_NAMES` (4944), and writes the resolved mode back to the
  environment so pool workers inherit it.
- `_ES_LOOP` (6734, built by `_rust_sizing_loop`), `_ES_LADDER` (6754),
  `_ES_LADDER_HOOK` (6759, check 8's window), `_rust_cargo` (5006).
- Counters: `_RUST_COUNTER_NAMES` (6766), `_rust_counters`,
  `_counter_delta`, `_report_rust_counters` (prints per component; WARNs at
  0% Rust; raises on ladder self-check mismatches). `_evaluate_chunk`
  returns each chunk's delta and Stage 4 sums them.

es_core building blocks to reuse:

- `lib.rs`: `py_div`, `py_max`, `py_min`, `py_max0` (Python semantics),
  `Outcome` (solver result), the solver itself.
- `sizing.rs`: `run_loop` (takes `In`, a `State`, two callbacks and an
  optional `NativeView` over `spacevalue_cargo_core`), `ep_stage`,
  `ep_leg`, `ep_units`, `refinery_plant_kg`, `py_min3`, `py_log`,
  `py_sqrt`, `Cascade`.
- `ladder.rs`: `Pro` (the 43-slot cost prologue, `PROLOGUE_LEN`),
  `read_pro`, `tail_total` (`_mission_cost_tail(totals_only=True)`),
  `price_rung`, `run_ladder`, `objective_key`, `key_gt`, `key_le`,
  `key_nan`, `SharedMemo` (bit-pattern memo rules), `Cap`.
- `spacevalue_cargo_core` (pinned at spacevalue `v0.8.7` in `Cargo.toml`):
  `Phase`, `by_price`, `optimal_payload_mix` (with `Caps`/`CapsVec` and the
  surplus tier), `hold_refining`, `capped_sale_value`, `SaleTerm`,
  `has_nan_price`.

---

## 4. The design

### 4.1 The seam: a candidate key

Every chooser in the search reads, from a candidate, only:

```
profit_usd, gross_value_usd, total_cost_usd   (selection_key)
settle_repairs, sizing_damped                 (evaluate_combo's old/und tracking)
max_payload_kg                                (verify.py check 8's payload ceiling)
```

So the search can run on a **candidate key** (`CandKey`): a dict holding
those six fields, which are COMPARED, plus two identity fields, which say
which candidate it is:

```
_target_ratio   float   target_ratio after the normalisation at 7062-7065
_beneficiate    bool    beneficiate after the same normalisation
```

Why a dict, and why it carries its own ratio (both checked against the
code at `0c3ae36`):

- **The readers stay unchanged.** `selection_key` reads `result.get(...)`;
  `evaluate_combo` reads `res.get("settle_repairs", 0)`; check 8's `solve`
  wrapper reads `res["max_payload_kg"]` and `res["gross_value_usd"]`
  (verify.py 956-957).
- **`evaluate_combo`'s return must stay a dict too.** check 8 replaces
  `calc.evaluate_combo` with a wrapper that calls
  `calc.selection_key(res, config)` on whatever the real one returns
  (verify.py 917). A tuple such as `(key, ratio, beneficiate)` would raise
  `AttributeError` there. The shadow's `bitsame.diffs` also compares returns
  by shape.
- **No chooser has to track the winner's ratio.** `evaluate_combo` cannot
  report it today without new bookkeeping (## 3.2: `best_r` is not it), and
  the relax pair and the body-budget resize pick among nested results by
  `max`. A key that carries `_target_ratio` and `_beneficiate` answers the
  question wherever it ends up. A nested repair is called with the same
  ratio and flag, so its key carries the same values.
- Every caller in the search passes `(1.0, False)` or `(r, True)`, so the
  normalised pair equals the arguments. Re-evaluating the winner with
  `target_ratio=key["_target_ratio"], beneficiate=key["_beneficiate"]`
  repeats the call that produced it.
- The underscore marks the two fields as not columns. A `CandKey` never
  reaches a CSV (## 5.1.4).

### 4.2 The contract: the fast path chooses, Python re-evaluates the winner

This is the ladder's contract, one level up:

1. The search ranks candidates by `CandKey` alone.
2. When the asteroid's search ends, Python evaluates the winning candidate
   once with today's full path (`_evaluate_combo_at_ratio`, `key_only=False`)
   and builds the row from that. Every byte of every row is still produced
   by today's Python.
3. **Winner self-check:** the full evaluation must not be `None`, and its
   six compared fields must equal the winning `CandKey`'s, bit for bit
   (floats by `struct.pack("<d", x)`, so `-0.0` and NaN payloads count;
   ints by `==` and `type`). A mismatch raises (production) or is counted
   and fails the verdict (gate). It is cheap: once per asteroid.

The self-check sees only winners. A candidate whose key is wrong LOW never
wins, so no winner check can see it. That is why the audited shadow (## 8.2),
which evaluates every candidate both ways, is a gate step and not optional.

### 4.3 Where each milestone moves the boundary

| milestone | search runs on | Python per candidate | crossings per candidate |
|---|---|---|---|
| today | full results | everything but the loop, ladder and knapsack | loop 1, solver ~0.5, cargo ~0.2-1.1, ladder |
| M0 | `CandKey` (Python) | everything but the loop, ladder and knapsack, minus the dict and full breakdown | unchanged |
| M1 | `CandKey` (Python) | as M0; capped rungs no longer call back | ladder callbacks gone |
| M2 | `CandKey` (Python) | as M1 (the Rust prologue is verified, not yet wired) | unchanged |
| M3 | `CandKey` (Rust, per ratio) | none, unless handed back | 1 per ratio |
| M4 | `CandKey` (Rust, per combo) | none, unless handed back | 1 per combo |

Python left after M4, per asteroid: candidate enumeration, the pre-filter,
the combo bound, one full evaluation of the winner, and the row.

### 4.4 Rust object model (M3/M4)

```
es_core.EvalConfig(**fields)      one per distinct config VALUE tuple, per process
es_core.RunTables(**tables)       one per ops/propellant/vehicle table set, per run
Evaluator(config, tables)         one per process (module-level, like _ES_LADDER)
  .asteroid(**asteroid inputs) -> AsteroidHandle        once per asteroid
    .combo(**combo inputs) -> ComboHandle               once per combo
      .key(ratio, beneficiate) -> (kind, CandKey | None | reason)   M3
      .search() -> (kind, CandKey | None | reason)                  M4
                   (the winner's ratio is in its CandKey, ## 4.1)
```

- **Config by value, never by identity** (CLAUDE.md: "memo on config values,
  never id(config)"). Harnesses mutate `calc.CONFIG` between cells. calc
  builds the tuple of every `CalcConfig` field the evaluator reads (## A.2)
  and keeps one `EvalConfig` per distinct tuple. Never cache on
  `id(config)`.
- **Run tables:** every `_ops_value` category the evaluator reads, the tuples
  from `_ops_cost_constants` (5728) and `_ops_reliability_constants` (5798),
  and the rig-trip inputs. Keyed the way `_OPS_CACHE` keys ops: hold the
  frame, compare identity.
- **Per asteroid:** the `AsteroidContext` fields (6616), the row fields read
  (`density_gcm3`, `estimated_mass_kg`, the ISRU feed inputs), phases (the
  same `(name, frac, price)` list `NativeView` reads), markets,
  `phase_market_key`/`phase_market_kg` resolved per phase, refinery,
  `bulk_value_per_kg`, `best_phase_value_per_kg`, the phase densities.
- **Per combo:** vconsts, the vehicle cost fields `_mission_cost_prologue`
  reads, sizing_consts, the propellant cost and ISRU fields,
  `_ep_device_consts`, the dv tuple `(dv_out, dv_ret, dv_tps, dv_aero,
  dv_apsis, dv_capture)`, isru, power_mode, market_mode.
- Every input is read with the exact-type rules es_core already uses
  (exact `float`, exact `int` within 2^53 where an int is allowed, exact
  `bool`, exact `str`). Anything else makes the HANDLE refuse, and the
  refusal is counted (## 7.2).

### 4.5 Why not a single port of `evaluate_asteroid`

- The pre-filter and combo bound carry the bound's admissibility proof
  (CLAUDE.md, "Measured and declined"). Moving them moves the proof.
- On beneficiated cells they are ~3% of time.
- A per-combo crossing (M4) costs ~1 us against ~22 candidates of work.

Revisit only if a profile after M4 says the per-combo Python dominates.

---

## 5. Milestones

Each milestone is its own branch, its own release (a calc patch bump that
moves no number, ## 10), its own gate, and its own measurement. Never start
the next before the previous one's gate passes and its release is merged.

### 5.1 M0: Python key-only search (no Rust)

**Goal:** the search ranks candidates by `CandKey`; the asteroid's winner is
evaluated in full once. Bit-identical output; less Python per candidate;
the interface M3 implements.

#### 5.1.1 Files

- Modify: `modules/calc.py` (`_evaluate_combo_at_ratio`, `evaluate_combo`,
  `evaluate_asteroid`, a `CandKey` helper, the self-check).
- Modify: `verify.py`, only to count key-only solves in `check_bound`. Its
  wrappers already accept a `CandKey`: the `solve` wrapper reads two of its
  fields and the `evaluate_combo` wrapper ranks it with `selection_key`
  (## 5.1.4 walks through each wrapper).
- Modify: `rust/es_core/shadow_rust.py` (comparisons see `CandKey`s; count
  key-only versus full calls).
- Create: `rust/es_core/gate/plants/keyonly_plant.py` (## 5.1.5).
- Docs: `versions.md`, `README.md` (es_core), this file.

#### 5.1.2 Interfaces

```python
# calc.py, near selection_key
# The fields every chooser COMPARES; the winner self-check holds the full
# evaluation to these.
_CAND_KEY_FIELDS = ("profit_usd", "gross_value_usd", "total_cost_usd",
                    "settle_repairs", "sizing_damped", "max_payload_kg")

def _cand_key(profit, gross, total, settle_repairs, sizing_damped, payload,
              target_ratio, beneficiate):
    """A candidate as the search sees it: the six fields every chooser reads
    (selection_key, evaluate_combo's old/und tracking, verify.py check 8's
    ceilings), and which candidate it is.  A dict so those readers, and
    check 8's wrapper of evaluate_combo, are unchanged."""
    return {"profit_usd": profit, "gross_value_usd": gross,
            "total_cost_usd": total, "settle_repairs": settle_repairs,
            "sizing_damped": sizing_damped, "max_payload_kg": payload,
            "_target_ratio": target_ratio, "_beneficiate": beneficiate}
```

- `_evaluate_combo_at_ratio(..., key_only: bool = False)`: returns `None` or
  a `CandKey` when `key_only`, else exactly today's dict.
- `evaluate_combo(..., key_only: bool = False)`: passes `key_only` to
  `solve` and is otherwise unchanged. It returns `None` or the winning
  `CandKey` (a dict, ## 4.1) when `key_only`, else today's dict.
- `evaluate_asteroid`: always searches key-only (behind the private switch
  in ## 5.1.3, step 6); returns today's full row.

#### 5.1.3 Steps

1. **Baseline first, on the clone, clean tree:**
   `ECONOMICSPACE_RUST=0 py verify.py baseline --tag m0-before`, and the same
   with Rust unset into a second tag. Record the four cell hashes.
2. **Thread `key_only` through every recursive entry.** `_solved_again`
   (7189) passes `key_only=key_only`; so does the settled-overshoot
   re-entry, which calls `_evaluate_combo_at_ratio` directly. The relax pair
   and the body-budget resize take `max(..., key=lambda r:
   selection_key(r, config))` over what they get, so they keep working on
   `CandKey`s. Python's `max` keeps the first maximum on ties; do not
   reorder their argument lists.
3. **Skip the `volume_fits` mutations in key-only mode.** `reclosed` and
   `refit` may be `CandKey`s; guard the two assignments with
   `if not key_only`. The full re-evaluation still sets them.
4. **Price the winner `full=False` in key-only mode.** In the programme
   choice (8555-8616):
   - Python ladder or single programme: today calls
     `_price_programme(best_n, best_f, best_w, full=single)` for the first
     rung. Make it `full=(single and not key_only)`.
   - Rust ladder (kind 2): it returns only the choice. In key-only mode,
     price that one rung with `_price_programme(best_n, best_f, best_w,
     full=False)`.
   - Then, in key-only mode, return before the full re-price and the dict:
     ```python
     if key_only:
         total, gross = best_priced[1], best_priced[2]
         return _cand_key(gross - total, gross, total, _repair_depth,
                          _damped_steps + damped_here, m_payload,
                          target_ratio, beneficiate)
     ```
   - Why `best_priced[1]` and `[2]`: `_price_programme` returns
     `(c, total_cost, g, ...)` with `c` None when `full=False` (8257-8260),
     and the full path's `profit` is `gross_value - cost["total_cost"]`
     (8617), whose operands are the same two floats.
   - The `cap_by_programme` memo: re-pricing the Rust ladder's winning rung
     with `full=False` reuses that rung's memo entry if the ladder priced it
     through the callback, exactly as today's `full=True` re-price does. No
     incumbent is passed, so the rung bound cannot return `None` (8405).
   - Nothing between the programme choice and the result dict can refuse
     the candidate (8604-8622 at `0c3ae36`). Re-check this when you start:
     a refusal added there would make the key-only path return a key where
     the full path returns `None`, and only the self-check would see it.
   - `profit` in the full path is `gross_value - cost["total_cost"]`, where
     `cost["total_cost"]` comes from `full=True`. The key-only `total` comes
     from `full=False` (`_mission_cost_tail(totals_only=True)`). They must be
     the same float; step 7 proves it on every candidate in the gate.
5. **`evaluate_combo` changes only in passing `key_only` to `solve`.** Do
   not add ratio tracking, and do not touch `best_r` (## 3.2): the winning
   key already says which ratio it is (## 4.1). Its return is the winning
   `CandKey`, a dict, which check 8's wrapper can rank.
6. **`evaluate_asteroid` searches on keys, then evaluates the winner once.**
   Remember the winning combo's arguments (vehicle, propellant, bulk_value,
   dv_out, dv_ret, dv_aero, isru, dv_apsis, power_mode, dv_capture, dv_tps)
   whenever `best` changes. After the loops, call `_evaluate_combo_at_ratio`
   with those arguments, `target_ratio=best["_target_ratio"]`,
   `beneficiate=best["_beneficiate"]`, `key_only=False`, and the same
   keyword arguments `evaluate_combo`'s `solve` lambda passes (9412-9421:
   `best_phase_value_per_kg`, `phases`, `markets`, `market_mode`, `aero`,
   `isru`, `rendezvous_apsis`, `power_mode`, `ctx`, `refinery`,
   `dv_capture_m_s`, `tps_frac`). Build that call by copying the lambda's
   argument list programmatically from the source and diffing (CLAUDE.md:
   move code by extraction, never retype it). Keep a private module switch
   `_KEY_ONLY_SEARCH = True`, read at call time, so the A/B harness and the
   gate can run both paths in one process. It is a measurement switch, not a
   fallback: nothing sets it at run time.
7. **Winner self-check.** After the full evaluation, require it to be a
   dict (not `None`) and compare its six `_CAND_KEY_FIELDS` with the
   winning `CandKey`'s: floats by `struct.pack("<d", x)`, ints by value and
   exact type. On a mismatch, raise `RuntimeError` naming the asteroid's
   designation, the combo (vehicle, propellant, dv index, ISRU, power mode),
   the ratio pair and both sets of six fields. Under a debug flag the gate
   sets (`_KEY_ONLY_AUDIT`), also compare `full=False` against `full=True`
   totals for EVERY candidate (step 4's property); outside the gate this
   audit is off.
8. **Type census, once, in the gate.** Over the shadow samples, record the
   exact `type()` of each of the eight `CandKey` fields on both paths
   (expected: four `float`, two `int`, `float`, `bool`). An `np.float64`
   anywhere is not a defect in M0, because both paths produce the same
   object, but it fixes what M3's Rust key must return. Rust returns
   Python `float`, so a field that is `np.float64` in Python needs either a
   value-neutral `float()` in `_cand_key` (proved by the e2e hash) or a
   value-only comparison for that field in the shadow. Decide from the
   census, record the decision here, and never guess it.
9. **Run the M0 gate** (## 5.1.5).

#### 5.1.4 Pitfalls

- A `CandKey` must never reach a CSV. After `evaluate_asteroid` builds the
  row, assert `"vehicle" in best` before returning.
- The re-evaluation must use the SAME argument values, not re-derived ones.
  `dv_tps` is passed as `tps_frac`; `dv_capture` as `dv_capture_m_s`.
- The relax pair compares two results whose keys may tie: `max` returns the
  first. Keep `(False, True)` order.
- `selection_key` reads `float(result.get("profit_usd", -inf))`,
  `float(result.get("gross_value_usd", 0.0) or 0.0)` and the same for cost.
  `_cand_key` must store the same floats; never pre-apply the `or 0.0`.
- **check 8 under M0, wrapper by wrapper** (verify.py 899-994):
  - `evaluate_combo` wrapper: sets `state["cur"]`, calls the real one with
    `**kw` (so `key_only` passes through), and ranks the return with
    `selection_key`. Works only because the return is a dict (## 4.1).
  - `solve` wrapper (`_evaluate_combo_at_ratio`): sees every key-only
    solve, nested repairs included, and reads two fields a `CandKey` has.
  - The winner's full re-evaluation runs AFTER the combo loops, outside any
    `evaluate_combo` call, so `state["cur"]` is `None`: its solve and rungs
    are not counted against the bound. Nothing is lost. The same candidate
    was counted as a key-only solve inside its combo, and its rung totals
    are the same floats (the totals audit proves it).
  - `sale()` reads only `state["ceil"]`, not `cur`, and `ceiling()` runs
    inside the re-evaluation. So the re-evaluation's capped sales ARE
    counted, against the ceiling it priced itself: `ladders` and `sales`
    grow by up to one ladder per asteroid.
  - Net effect: `rungs` falls (no `full=True` re-price inside each
    candidate), `solves` is unchanged, `ladders` and `sales` rise.
    `check8_guard.py` compares Rust mode with Python mode in the same build,
    so parity still holds. Never compare its counts across builds.
- `campaign/composition_range.py` calls `calc.evaluate_asteroid` and expects
  today's row: unchanged.

#### 5.1.5 Gate

| step | passes when |
|---|---|
| `py verify.py check --tag m0-before` at `=0` and with Rust unset | check 1 MATCH on all four cells; checks 2-8 pass |
| `py verify_docs.py` | clean |
| `e2e_rust.py OUT 150 1 benef/search` and `OUT 2000 1 raw/search`, and a new A/B leg with `_KEY_ONLY_SEARCH` off then on | byte-identical catalogs |
| shadow benef/search 40, raw/search 60, dials 12 | VERDICT PASS |
| `check8_guard.py parity` | Rust and Python counts equal |
| winner self-check plant: `keyonly_plant.py --winner` wraps `_evaluate_combo_at_ratio` to flip one ulp of `profit_usd` on key-only results, runs 5 benef/search asteroids | raises the self-check `RuntimeError` (step must FAIL) |
| loser plant: `keyonly_plant.py --loser` makes every key-only result with `_beneficiate` True look far worse (its `total_cost_usd` times 1e3, `profit_usd` recomputed as `gross - total`), so a raw candidate wins wherever one is viable. Run with the self-check in gate mode (counted, not raised) | on every asteroid whose winner moved to an unplanted raw candidate, the self-check is silent and the e2e comparison against the unplanted catalog DIFFERS. At least one such row must exist; print their count. Where no raw candidate is viable a planted key still wins and the self-check fires: expected, and counted separately. This shows the self-check cannot see a wrong-low key, which is why e2e and the audited shadow are required. (A one-ulp lowering would not do: it seldom moves a winner, and it trips the self-check wherever a planted candidate wins) |
| totals audit (`_KEY_ONLY_AUDIT` on) over the shadow samples | zero `full=False` / `full=True` total mismatches; a plant that perturbs the totals-only tail by one ulp is caught |

#### 5.1.6 Measure

- Per-call paired timing on `evaluate_asteroid`: each asteroid evaluated with
  `_KEY_ONLY_SEARCH` off and on, order alternating, results compared, in one
  process (the README's method). Report the saving as a share of search time
  with +/- over two runs, benef/search and benef/search-off, Rust unset.
- Note the A/A noise floor from the README (+/-2-5% per asteroid): a single
  whole-asteroid A/B decides nothing.

#### 5.1.7 Done

Gate passes; saving measured and written into README's "Small changes,
measured"; release merged (## 10).

### 5.2 M1: capped-rung pricing in Rust

**Goal:** `ProgrammeLadder` prices every capacity-capped rung itself, so it
never calls `_price_programme` back for `capacity_cap` markets.

#### 5.2.1 What Python does today (the `elif capacity_applies:` branch of `_price_programme`)

1. `concurrent = fleet`; memo `cap_by_programme[(n, fleet)]`.
2. `window`: with `model_market_wave_clock` (default True),
   `waves = per_ship or ceil(n / fleet)`, `window = (duration + (waves - 1) *
   cadence) / n`; else `_delivery_window_yr(n, fleet, duration, cadence)`
   (spacevalue).
3. `binds = any(kg > mkt * window for kg, mkt in market_pool)`.
4. Not binding: `(gross_base, 1.0, 0.0, delivered_base, 0.0)`.
5. Binding, with an incumbent: the rung bound on `rung_gross_ub * ps`
   returns `None` when it cannot win.
6. Binding, `beneficiate and payload_mix and not price_engineered_hold`:
   `optimal_payload_mix(m_payload, feed_kg, phases, recovery,
   caps=caps_by_market, cap_keys=cap_keys, surplus_price_frac=surplus_frac)`
   with `caps_by_market[key] = phase_market_kg(markets, name) * window`
   built in phase order; `g = value_usd`.
7. Binding, otherwise (the default, since `price_engineered_hold` is True):
   `_capped_sale_value(sale_terms, window, surplus_frac)`; `g = value`.
8. `g *= ps` under `model_reliability`.

ladder.rs already does 1-5 (`price_rung`) and calls back for 6-7 (`Cap::Py`).

#### 5.2.2 Files

- Modify: `rust/es_core/src/ladder.rs` (native 6 and 7, a `Cap::Native(g)`
  memo entry, new inputs, the hook carrying sale values).
- Modify: `modules/calc.py` (pass the new inputs to `_ES_LADDER.run`; the
  hook contract).
- Modify: `verify.py` (`check_bound` receives capped sales from the hook).
- Modify: `rust/es_core/gate/plants/check8_guard.py` (sales parity),
  `shadow_rust.py` (count native capped rungs), `gate/gate_all.sh` (new
  plant).
- Cargo feature: `planted_capped_defect` (one ulp in every native capped
  `g`).

#### 5.2.3 New `ProgrammeLadder.run` inputs (all optional; absent means "call back as today")

```
sale_terms     list of (kg: float, price: float, mkt: float, key: str), Python's order
surplus_frac   float, already clamped as calc clamps it
engineered     bool: beneficiate and payload_mix and not price_engineered_hold
m_payload, feed_kg, recovery          floats (engineered branch)
cap_phases     list of (name, market_key, annual_mkt_kg) in phase order (engineered branch)
```

`phases` and the ordered phase table come through the same `cargo`
tuple the sizing loop reads (`NativeView`).

#### 5.2.4 Rules

- Reproduce `caps_by_market` insertion order: first phase to name a market
  key sets it.
- `capped_sale_value` requires no NaN price (`has_nan_price`); a NaN hands
  back (counted).
- `cap_by_programme` memo semantics: a rung priced twice reuses the entry and
  skips the bound the second time. Today's `Cap::Py` keeps that; the native
  entry must too.
- `audit=True` (the shadow): every native capped rung is also priced by
  Python, and `total_cost` and `g` must match bit for bit.
- Elasticity (`saturation_applies`) still calls back in M1. M3 refuses it
  (## 1).

#### 5.2.5 check 8

check 8's `knap` and `capped` wrappers see a capped sale only when Python
calls `calc.optimal_payload_mix(caps=...)` or `calc._capped_sale_value`.
Native capped rungs bypass both. The hook must also hand over every native
capped sale's value; `check_bound` feeds them to `sale(value)`.
`check8_guard.py` then holds the `sales` count in Rust mode equal to Python
mode's, and a thinned-sales plant must pass check 8 alone and fail parity
(the item 4 lesson).

#### 5.2.6 Gate and done

- Full gate (`gate_all.sh`) with the new steps: `planted_capped_defect`
  caught by the shadow's ladder audit; sales parity and its plant.
- Shadow at cislunar, geo, mars_surface (capped markets bind there) and
  earth_surface (none bind: reported, not failed).
- `--set price_engineered_hold=False` shadow, for the engineered branch.
- Ladder counters: `ladder_python` stays 0 and the "capped rungs called back"
  count is 0 on `capacity_cap`.
- Measure: `bench_rust.py` benef/search, interleaved.

### 5.3 M2: the cost prologue in Rust

**Goal:** a native `_mission_cost_prologue` producing ladder.rs's `Pro`,
proven bitwise against Python by replay. Not wired into production until
M3.

#### 5.3.1 Scope

`_mission_cost_prologue` (5839-6199) reads the settled cascade masses,
vehicle and propellant cost fields (`usd_per_kg_to_leo`, `list_price_usd`,
`operator`, `country`, `tanker_flights_for_escape`, `cost_usd_per_kg`),
`_ops_cost_constants`, `rig_trips_per_ship`, `faa_event_fee_usd`,
`delivery_architecture`, and these config fields:
`mining_hardware_kg`, `contingency_fraction`, `use_isru_return_propellant`,
`return_vehicle_dry_kg`, `nre_recurring_overlap_fraction`,
`nre_amortization_missions`, `model_rig_calendar_cadence`,
`model_repeat_manifest`, `model_programme_calendar`,
`model_learning_curve`, `learning_curve_rate`,
`isru_processing_usd_per_kg`, `delivery_destination`,
`charge_tanker_flights`, `charge_insurance`, `charge_faa_event_fee`,
`apply_wacc_compounding`. Re-derive this list from the code when you start.

It returns a 43-slot tuple; ladder.rs's `read_pro` reads it into `Pro`.
**The tuple order is load-bearing** (CLAUDE.md): compare by position.

#### 5.3.2 Files

- Create: `rust/es_core/src/cost.rs` (`fn mission_cost_prologue(...) ->
  Option<ProTuple>`, the 43 slots including the ones `Pro` ignores).
- Modify: `lib.rs` (a `#[pyfunction] mission_cost_prologue(**kw)` for the
  replay only).
- Create: `rust/es_core/capture_prologue.py` (records real calls: inputs and
  the returned tuple, from a sample run), and add a `--prologue` mode to
  `verify_rust.py` (replay, hostile fuzz, planted check).
- Cargo feature: `planted_prologue_defect` (one ulp in one slot that only
  some slot comparisons see, for example the `salvage` slot).

#### 5.3.3 Gate

- Replay every captured call: all 43 slots bitwise, the same types (an int
  slot stays an int), the same `None`s.
- Hostile fuzz: zeros, negative and huge masses, `rig_trips` None,
  missing optional vehicle fields.
- `planted_prologue_defect` caught by the replay.

### 5.4 M3: the candidate key in Rust (`es_core.Evaluator`)

**Goal:** `ComboHandle.key(ratio, beneficiate)` computes the `CandKey` that
`_evaluate_combo_at_ratio(key_only=True)` would return, bitwise, entirely
natively; Python's ratio loop calls it once per ratio.

#### 5.4.1 Files

- Create: `rust/es_core/src/evaluator.rs`: the handles, prologue, settle-up,
  repairs, programme choice and key.
- Create: `rust/es_core/src/helpers.rs`: the ported calc helpers (## A.1).
- Modify: `sizing.rs`: make `run_loop` callable with an `In` built in Rust
  and a `NativeView` required (no Python callbacks on this path; a
  non-native cargo input hands back).
- Modify: `ladder.rs`: make `run_ladder` callable natively with `Pro` from
  M2 and native memo helpers (learning curve, calendar multipliers, mining
  reliability, fleet refinement) instead of callbacks.
- Modify: `lib.rs`: register `EvalConfig`, `RunTables`, `Evaluator`; expose
  `CALC_VERSION` (## 7.3).
- Modify: `modules/calc.py`: build the config and table objects, the
  per-asteroid and per-combo handles, call `key` from `evaluate_combo`'s
  `solve`, count hand-backs, the version guard.
- Cargo features: `planted_eval_defect`, `planted_loser_defect` (## 8.4).

#### 5.4.2 What `key` runs, in order (all native)

1. Per-combo constants (6876-6990), from the handles: dv penalty, TPS
   fraction, ISRU feed and water per kg, ISRU processing (NaN refuses, as
   Python returns None), power mode (RTG with no RTG specific power
   refuses), `beneficiate` and `target_ratio` (forced 1.0 when not
   beneficiating), `is_electric`, the EP device constants,
   `models_boiloff`, the refinery and ISRU plant rates.
2. Loop set-up (7110-7261): the return-coast boil-off adjustment of
   `dv_ret_stored` (`exp`, `log`: ## 6), `stay_est_yr`, `outbound_yr`,
   `water_wh`, the starting state.
3. The sizing loop: `run_loop` natively. Kind 1 returns `None`. Kinds 3 and 4
   become native recursive refits.
4. Exits (7619-7641): not viable, damped-not-converged, the relax pair (two
   native recursive evaluations, first maximum on ties).
5. Settle-up (7642-7977): hardware total, bulk density (missing, NaN or
   non-positive means 2.0), fairing volume, volume capacity, ore throughput
   and mineable, the ISRU feed budget refit, payload demand and caps, the
   volume reclose, the beneficiation mass balance, `hold_refining` and the
   cargo water (cargo_core), containment, the dry return and TPS masses, the
   downstream-of-hardware cascade, the ISRU settle, mining duration,
   processing power, liberation, refinery and ISRU plant power and mass, the
   RTG ceiling refit, the settled-overshoot repair (the solver natively, then
   a recursive evaluation with the new cap), the liquid-volume cap, the
   flown-load EP thrust time.
6. Value (7978-8029): `optimal_payload_mix` (cargo_core) when beneficiating
   with phases, else `bulk_value * m_payload`; the cargo-volume refit.
7. Mission shape (8030-8164): stay, `asteroid_mission_duration_yr`, the EP
   thrust floor on duration, the `max_mission_duration_yr` refusal,
   `campaign_cadence_yr`, `rig_trips_per_ship`, the market mode,
   `sale_terms` (dict insertion order), reliability constants, rated-array
   cost factors.
8. Cost prologue (M2's `cost.rs`), market pool.
9. Programme choice (8517-8616): `_programme_ladder_cached`, the
   body-resource-budget filter and resize (native recursion, first maximum
   on ties), `single`, `_rung_gross_ceiling`, then a single-programme price
   or the native ladder (M1 for capped rungs), then the winner's `(total,
   g)`.
10. The key: `profit = gross - total`, and the `CandKey` fields.

#### 5.4.3 Hand-backs (kind 0, counted by reason, never silent)

| reason | when |
|---|---|
| `not_exact` | an input of the wrong exact type at handle construction or call |
| `nan` | NaN in any key field, or in an intermediate Python would compare (NaN comparisons in Python and Rust agree, but NaN sign does not, ## 6) |
| `overflow` | `exp` overflow, `math.ceil` of inf, an int past 2^53 |
| `domain` | `log` of a non-positive number, `sqrt` of a negative |
| `zero_div` | a divisor of exactly zero where Python would raise |
| `elasticity` | `market_model == "elasticity"` (refused at construction) |
| `objective` | a `selection_objective` value not ported |
| `cargo` | phases or refinery not readable as `NativeView` |
| `unported_dial` | a dial whose branch is not ported (name it) |

Python then runs `_evaluate_combo_at_ratio(key_only=True)` for that ratio.
Both produce the same key, so mixing them is safe. That is why hand-backs are
per ratio rather than per run.

#### 5.4.4 Gate

See ## 8. In short: key replay with plants; the audited shadow with the
loser plant; e2e at four destinations; verify.py both modes, check 8 parity
with the evaluator hook; coverage of every repair path; hand-back counts.

#### 5.4.5 Build order: six steps, each replayed on its own

M3 ports about 2,000 lines of Python. A whole-key replay that fails says
only that some float somewhere differs. So build the evaluator one section
at a time, and replay each section in isolation against Python's own locals
at the section boundaries, captured without editing calc.

**The capture tool** (`rust/es_core/capture_sections.py`, new; runs in the
clone, Python mode, small samples):

1. **Find the boundaries by name, not by number.** Read the source of
   `_evaluate_combo_at_ratio` with `inspect.getsourcelines`, find each
   section banner (`# ── ... ──`, the same banners
   `analyse_profile.py` attributes by), and map each one to the first line
   after it that starts bytecode (`dis.findlinestarts(code)`). Use only
   banners at the function body's own indentation (## 3.3 lists the 13 that
   are not boundaries and why). Refuse to run if a banner listed in the
   tool is missing, or if a mapped line lies past the next banner.
2. **Derive each section's inputs from the bytecode.** For section k, the
   live-in set is the names the section loads (`LOAD_FAST*`, `LOAD_DEREF`)
   that an earlier section or the parameters store (`STORE_FAST*`,
   `STORE_DEREF`). Python 3.14 has superinstructions that carry two names
   (`LOAD_FAST_LOAD_FAST`, `STORE_FAST_STORE_FAST`) and borrowed variants
   (`LOAD_FAST_BORROW`): match by opname prefix and unpack tuple `argval`s.
   Names the nested helpers close over (`damped_here`, `structure_frac_eff`,
   ...) are cell variables, loaded with `LOAD_DEREF` in the outer frame.
   Print the derived sets. They are this port's input lists, so review them
   rather than retyping them from the source.
3. **Snapshot at each boundary.** Use `sys.monitoring` (PEP 669) LINE events
   enabled only on the evaluator's code object
   (`sys.monitoring.set_local_events`); it costs far less than
   `sys.settrace`. In the callback, take the frame with `sys._getframe(1)`,
   assert `frame.f_code is code`, and copy the live-in values at once
   (`frame.f_locals` is a write-through proxy since 3.13). Take each
   boundary only the first time a frame reaches it.
4. **Serialise exactly.** Floats as `float.hex` with the type name
   (`float` and `np.float64` stay distinguishable), ints, bools, `None`,
   strings, and tuples, lists and dicts recursively in insertion order.
   Anything else (a DataFrame, a function) is recorded by type name only,
   and that input must come from a handle (## 4.4), never from the snapshot.
5. **Record how each frame ends between boundaries:** the next boundary,
   a `return` (value recorded), or a recursion. A nested
   `_evaluate_combo_at_ratio` call is its own frame and its own record,
   with its arguments (`payload_cap_kg`, `_repair_depth`, `_damped_steps`,
   `_relax`, `_resize_load`) and its parent's record id.
6. Write records gzip-pickled into the work dir, never into OneDrive. Measure
   the capture's slowdown on 5 asteroids before sizing a sample.

**The Rust side:** a cargo feature `sections` builds a test-only module,
`es_core._sections`, with one function per section:
`fn section(inputs) -> Exit`, where `Exit` is `Next(outputs)`,
`Return(value)` or `Recurse(args)`. A recursion is mocked: the replay
checks that Rust asks for the nested call with the recorded arguments, then
feeds back the nested frame's recorded result. `_load_rust` refuses a
build with `sections` on, as it refuses planted builds, so the module can
never reach a run.

**The steps.** Each one passes its replay bitwise, catches its own one-ulp
plant (`planted_sec_<name>`), and reports per-branch coverage (judged by
whether each branch was due) before the next step starts.

| step | ports | replayed against |
|---|---|---|
| M3a | `EvalConfig`, `RunTables`, the asteroid and combo handles; per-combo constants (6876-6990), power and EP set-up (6991-7110) | the live-in set of the loop set-up boundary; and the `In` Rust builds against the 49 floats and 17 bools captured by wrapping `_ES_LOOP.run` (no tracing needed for that half) |
| M3b | loop set-up, the native `run_loop`, the exits and the relax-pair request (7110-7641) | the volume-cap boundary, or the recorded `Return` / `Recurse` |
| M3c | settle-up (7642-7977): volume cap, feed budget, throughput, mass balance, containment, downstream of hardware, plant settle, overshoot repair, liquid volume | each sub-banner to the next, recursion mocked; this is the largest step and may split further at its banners |
| M3d | value and mission shape (7978-8164) | the cost-prologue boundary |
| M3e | M2's prologue wired in, the market pool, the programme choice with the native ladder and M1's capped rungs (8165-8616) | the recorded `(total, gross)` of the winning rung, `best_n`, `best_f`, `best_w` and `priced_count` |
| M3f | recursion unmocked, `ComboHandle.key()` end to end, then the wiring in `evaluate_combo`, the counters, the version guard and the check 8 hook | the key replay over every captured top-level call, then the full M3 gate (## 8) |

A step that cannot reach bit-identity on some branch does not hand that
branch back silently. It adds a named `unported_dial` or a new hand-back
reason (## 5.4.3), counted, and that hand-back's rate is reported in the
step's gate.

### 5.5 M4: the ratio loop in Rust

**Goal:** `ComboHandle.search()` runs ## 3.2 natively and returns the
winning `CandKey` (which carries its ratio, ## 4.1) or `None`; one crossing
per combo.

- Port `saturation_ratio` (8991) and the grid, refine and past-purity logic
  line for line, including:
  - `candidates = [r_max ** (i / (n - 1)) for i in range(n)]`: the power
    must equal CPython's `**` for floats bit for bit. CPython's `float_pow`
    calls the C runtime's `pow` after its special cases (## 6.1). Call the
    same function: bind it with `extern "C" { fn pow(x: f64, y: f64) ->
    f64; }` (ucrt on msvc, the library CPython links) in one helper,
    `py_pow`, that also applies CPython's special cases. Do not rely on
    `f64::powf`. It usually lowers to the same call, but LLVM's
    library-call simplifier may rewrite a power whose exponent is a
    compile-time constant (`0.5`, `2.0`, small integers), and a constant
    expression may be folded at compile time by a different
    implementation.
  - `step ** 0.5` is `pow(step, 0.5)`, NOT `sqrt(step)`. With the exponent a
    literal in Rust, this is exactly the case the simplifier targets: pass
    it through `py_pow`, which the optimiser cannot see into across the FFI
    boundary.
  - `lo * step ** i` with `i` an int: Python computes `step ** i` as
    `pow(step, float(i))`, never by repeated multiplication. Never use
    `powi`.
  - `(top / lo) ** (1.0 / (n - 1))`: Python evaluates `1.0 / (n - 1)` as a
    float division of a float by an int; reproduce the int-to-float
    conversion first, then divide.
  - Prove `py_pow` bitwise against CPython over a census of real arguments
    (capture every `(base, exponent)` pair `evaluate_combo` computes on the
    shadow samples) and a fuzz around them, the way `exp` and `log` were
    proven.
  - centre order, `old_r != und_r`, `best_r not in centres` (float
    equality).
- A hand-back inside `search` (any ratio) hands back the WHOLE combo to
  Python's `evaluate_combo(key_only=True)`, counted as one hand-back per
  candidate it would have evaluated. Simpler than resuming mid-search, and
  still never silent.
- Gate: the audited shadow compares `search()` with Python's
  `evaluate_combo(key_only=True)` on every combo, bitwise, ratio included.
  `planted_search_defect` (the refine step uses `sqrt` instead of
  `pow(step, 0.5)`) must be caught.

---

## 6. The equivalence contract

Bit-identity as es_core defines it (README, "The contract"): the same keys
in order, the same value types, the same floats as bit patterns, the same
exceptions, the same unassigned locals. What the evaluator adds:

### 6.1 Functions whose Rust equivalent is NOT Python's

| Python | the trap | do |
|---|---|---|
| `max(a, b)`, `min(a, b)` | returns the FIRST argument on ties; NaN behaviour depends on argument order; `f64::max` ignores NaN | use `py_max`/`py_min`/`py_min3` from lib.rs and sizing.rs; add a 3- and 4-argument form where calc has one |
| `max(iterable, key=...)` | first maximum on ties | iterate in Python's order, replace only on strict `>` |
| `sum(...)` | left to right, starting at int 0 (so `sum([-0.0])` is `+0.0`, as is `0.0 + -0.0`) | fold left from `0.0` in the same order |
| `x ** y` (floats) | CPython's `float_pow` special-cases before calling C `pow`: `0.0 ** negative` raises `ZeroDivisionError`, a negative base with a non-integer exponent raises `ValueError`, and overflow raises `OverflowError` | hand back on each of those cases; otherwise call the CRT's `pow` through an `extern "C"` binding (`py_pow`, ## 5.5), verified bitwise over the arguments the search uses. Not `f64::powf`: LLVM may rewrite or fold a power with a constant exponent |
| `x ** 0.5` | not `sqrt` | `py_pow(x, 0.5)` |
| `x ** n`, `n` an int | float `pow(x, float(n))`, not repeated multiplication | `py_pow(x, n as f64)`; never `powi` |
| `math.ceil(x)` | returns int; raises on inf/NaN | check finiteness, then `ceil() as i64` within 2^53 |
| `int(x)` on a float | truncates; raises on inf/NaN | same checks |
| `a / b` | raises on `b == 0` (also `0.0`) | `py_div`, hand back on `None` |
| `math.exp`, `math.log` | CRT on msvc | already proven bitwise (5,331,256 and 2,200,006 arguments); reuse `py_log` |
| `sorted(set)` | ascending, set dedup by `==` | dedup by value, sort ascending; ints only where calc uses ints |
| `float(row.get(k) or 0.0)` | `None`, `0`, `0.0` and `""` all become `0.0` | resolve in Python when building the handle; pass a float |
| `pd.isna(x)` | `None` and NaN | resolve in Python when building the handle |
| dict iteration | insertion order | build vectors in Python's order; never a `HashMap` iteration |
| `y * 365.25 * 24.0` | left to right | never fold to `y * 8766.0` |

### 6.2 Things that are types, not floats

- `settle_repairs` and `sizing_damped` are Python ints. `CandKey` must hand
  back ints.
- `max_payload_kg` is a float everywhere it is set; confirm no path sets an
  int (the refusal cascade's masses are int 0, but those candidates return
  `None` before the key).
- `_target_ratio` is a float and `_beneficiate` a bool (## 4.1). Rust's
  `search()` must return the ratio it actually evaluated, the same float
  Python's grid, refine or past-purity expression produced, so the
  re-evaluation repeats that exact call.
- The money fields' exact Python types are settled by M0's type census
  (## 5.1.3, step 8), not assumed here.
- `None` (refused) is distinct from a key with `-inf` fields.

### 6.3 Memo rules

- Per-candidate memos (`sat_by_fleet`, `cap_by_programme`, `rig_by_share`)
  are pure and may live in Rust.
- Cross-candidate memos follow ladder.rs's `SharedMemo` rules: keys are float
  bit patterns, only for exact, non-zero, non-NaN floats; an int argument
  skips the memo; a full map is cleared, which only evicts.
- `_ops_value` and the cached-on-row constants (`_VEHICLE_CONSTS_KEY`,
  `_SIZING_CONSTS_KEY`) are resolved in Python when the handles are built.

### 6.4 Exceptions

Anything Python would raise is a hand-back (`zero_div`, `overflow`,
`domain`), and Python then raises it itself. Rust never invents an error a
Python run would not raise.

---

## 7. Hand-back accounting, the version guard, loud fallback

### 7.1 Counters

Extend `_RUST_COUNTER_NAMES` with:

```
eval_rust, eval_python,                  # M3: candidates keyed in Rust / handed back
search_rust, search_python,              # M4: combos searched in Rust / handed back
eval_selfcheck_mismatch,                 # the winner self-check, M0 onward
handback_not_exact, handback_nan, handback_overflow, handback_domain,
handback_zero_div, handback_elasticity, handback_objective, handback_cargo,
handback_unported_dial
```

They follow the existing path: `_rust_counters` reads them from the Rust
object's `counts()`, `_evaluate_chunk` returns deltas, Stage 4 sums them, and
`_report_rust_counters` prints them.

### 7.2 The hand-back limit (user decision)

- New field `CalcConfig.rust_handback_limit: float = 0.01`, with its own
  help comment block (`verify_docs.py` check 8 fails a field without help),
  and `verify.RESET_FIELDS` if cells may differ on it.
- `_report_rust_counters` prints every reason with its count, in Rust mode,
  on every run, including zeros, so "no hand-backs" is visible rather than
  inferred.
- If `(eval_python) / (eval_rust + eval_python) > rust_handback_limit`, raise
  `RuntimeError` naming each reason's count, the limit, and the remedy
  (`ECONOMICSPACE_RUST=0` for a config the evaluator does not support).
- Start at 1%. Set the final value from the hand-back rates the audited
  shadow measures at each destination, and tell the user the value and the
  rates.
- `eval_selfcheck_mismatch > 0` raises regardless of the limit, as
  `ladder_selfcheck_mismatch` does.
- The 0%-Rust WARN stays, and becomes an error under the limit rule.

### 7.3 The exact-version guard (user decision)

- es_core exposes `CALC_VERSION`, the calc `pipeline_version` the evaluator
  was ported against, as a Rust constant. The release that changes it also
  changes calc's version.
- `_load_rust` compares it with calc's `CalcConfig.pipeline_version` default.
  - Match: the evaluator is used.
  - Mismatch, `auto`: Python for the evaluator, LOUDLY:
    1. a multi-line WARN banner when Stage 4 starts, naming both versions and
       the rebuild command (`pip install --force-reinstall --no-deps` of a
       wheel built from this checkout; README "Build");
    2. the same banner in the end-of-run summary, after the counters;
    3. `_RUST_STATUS` carries `evaluator off: es_core built for calc X,
       running calc Y`, so campaign status files that record the Rust status
       record it too.
  - Mismatch, `=1`: refuse to start, as for the other components.
- A one-line `Rust: off` among the startup output is not loud enough. The
  user ruled that out.
- The guard covers the evaluator (M3/M4). Whether it should also replace
  `STATE_NAMES` for the loop, ladder and solver is open (## 12).

---

## 8. Verification

### 8.1 What exists and what each milestone adds

| tool | today | M0 | M1 | M2 | M3 | M4 |
|---|---|---|---|---|---|---|
| `verify.py` checks 1-8 | yes | key-only solves through check 8 | sales via hook | | evaluator hook | search hook |
| `verify_rust.py` replay | solver | | | prologue | key | search |
| `capture_sections.py` + `es_core._sections` | | | | | each section, recursion mocked (## 5.4.5) | |
| `shadow_rust.py` | loop, ladder, cargo | `CandKey`s, totals audit | native capped rungs | | every ratio both ways | every combo both ways |
| `e2e_rust.py` | Python/Rust/Python | `_KEY_ONLY_SEARCH` A/B | | | four destinations | four destinations |
| `bench_rust.py` | whole asteroids | | | | | |
| `check8_guard.py` parity | ladder rungs | | sales | | evaluator totals | |
| `gate_all.sh` | its steps (32 at the README's last recorded run; it counts them at run time) | + plants | + plants | + plants | + plants | + plants |

### 8.2 The audited shadow (M3, M4)

Mirrors `ProgrammeLadder(audit=True)`:

- Every `key(r, b)` is also computed by Python's
  `_evaluate_combo_at_ratio(key_only=True)` in Python mode, and the two
  `CandKey`s compared with `bitsame.diffs`. This is the only gate step that
  sees a loser whose key is wrong LOW.
- Every recursive repair Rust ran natively is counted by kind, and the
  verdict judges each path by whether it was due (the master 1.87.1
  lesson): a path the sample cannot reach is reported, not failed.
- Coverage counters to add: each repair kind (plant ceiling, feed budget,
  volume reclose, settled overshoot, liquid volume, cargo volume, relax,
  body-budget resize), ISRU, electric, RTG, boil-off, refinery, flown-load
  sizing, payload cap, capped market, `single` versus ladder.
- Samples: cislunar, geo, mars_surface, earth_surface; benef/search 40,
  raw/search 60, and `--set` runs for `size_ep_on_flown_load=True`,
  `model_reliability=True` with `apply_wacc_compounding=True` and
  `model_learning_curve=True`, `price_engineered_hold=False`,
  `selection_objective='profit'`, `market_model='unbounded'` and
  `'single_mission'`, and `market_model='elasticity'` (which must hand back
  100% and fail the limit: a step that must FAIL).
- `flown_load` has been 0 in every gate shadow so far (HANDOFF.md). The
  `--set size_ep_on_flown_load=True` run is how it gets exercised.

### 8.3 Check 8 hooks

check 8 wraps module globals: `evaluate_combo`, `_evaluate_combo_at_ratio`,
`_mission_cost_tail`, `_rung_gross_ceiling`, `optimal_payload_mix`,
`_capped_sale_value`, `evaluate_asteroid`. Work done in Rust calls none of
them. Each milestone must hand check 8 what it would have seen:

| milestone | check 8 would miss | the hook hands over |
|---|---|---|
| M1 | native capped sales | each sale's value, with its ladder |
| M3 | each Rust key's solve (payload and gross against the ceilings), every rung total, every ceiling, every capped sale | per key: `max_payload_kg`, `gross_value_usd`, the ceiling, every rung total and sale, nested repairs included |
| M4 | the per-combo `selection_key` against the bound | the combo's best key |

Each hook gets a parity step in `check8_guard.py` (Rust-mode counts equal
Python-mode counts) and a thinned-hook plant that passes check 8 alone and
fails parity. That difference is why parity is the gate step.

### 8.4 Plants (cargo features unless noted; each must be CAUGHT)

| plant | perturbs | caught by | must NOT be caught by |
|---|---|---|---|
| `keyonly_plant.py --winner` (Python, M0) | one ulp of key-only `profit_usd` | the winner self-check | |
| `keyonly_plant.py --loser` (Python, M0) | makes beneficiated key-only results far worse (## 5.1.5) | e2e against the unplanted catalog, on rows whose winner moved to a raw candidate | the winner self-check, on those same rows |
| `planted_capped_defect` (M1) | one ulp of native capped `g` | the shadow's ladder audit | |
| thinned sales hook (M1) | drops half the sales from the hook | `check8_guard.py` parity | check 8 alone |
| `planted_prologue_defect` (M2) | one ulp of one `Pro` slot | the prologue replay | |
| `planted_sec_<name>` (M3a-M3e, one per step) | one ulp in one output of that section | that step's section replay | the other steps' replays |
| `planted_eval_defect` (M3) | one ulp of `m_tps` in the settle-up | key replay, audited shadow | |
| `planted_loser_defect` (M3) | one ulp DOWN on keys of non-raw candidates | the audited shadow, on every planted candidate | (the self-check fires only where a planted candidate wins; the gate requires the shadow's mismatch count to exceed the self-check's, which is the property this plant exists to show) |
| thinned evaluator hook (M3) | drops half the rung totals | `check8_guard.py` parity | check 8 alone |
| `planted_search_defect` (M4) | `sqrt` for `pow(step, 0.5)` in the refine | the audited shadow (search) | |
| version mismatch (M3, Python) | `CALC_VERSION` patched in a test build | the banner (`auto`) and refusal (`=1`) | |
| hand-back flood (M3, `--set market_model='elasticity'`) | 100% hand-back | the limit (run fails) | |

### 8.5 Commands (run in the clone, in the work dir, never on the campaign's interpreter)

```bash
# prepare once (copies Stage 1-3 outputs; never runs Stages 1-3)
bash rust/es_core/gate/make_workdir.sh "$W"
# the whole gate (reinstalls wheels into THIS interpreter: use a venv)
bash rust/es_core/gate/gate_all.sh "$W" > "$W/gate_all.log" 2>&1
# release checks
ECONOMICSPACE_RUST=0 py verify.py baseline --tag <tag>
py verify.py check --tag <tag>
py verify_docs.py
```

---

## 9. Working without touching the campaign

Applies until `status.json` shows every cell finished AND the user says the
campaign is over.

### 9.1 What the campaign checks (`asteroid_pipeline/_run10_.../drive.py`)

Before every cell:
- `git diff --name-only 0c3ae36 -- master.py modules run_pipeline.py
  requirements.txt requirements-rust.txt` must be empty (content against the
  commit, not HEAD; a docs-only change does not halt it);
- the installed `es_core` and `spacevalue_cargo_rs` binaries' sha256 must
  equal those recorded at launch;
- the packages and inputs against the hashes taken at first launch.

A failure halts the campaign. After each cell the same check is recorded as
`moved_after`.

### 9.2 Where to work

- `git clone https://github.com/loggger101/economicspace` into a folder
  OUTSIDE OneDrive. Do not use `git worktree add` (it writes into the shared
  `.git`). Do not switch branches, pull, merge or commit in the OneDrive
  checkout.
- A virtual environment for the clone. `gate_all.sh` reinstalls wheels into
  whatever interpreter runs it. On DESKTOP-PJS73RO, never run it in the
  interpreter the campaign uses.
- `CARGO_TARGET_DIR` outside OneDrive (README, "Build"). Inside it, builds fail
  with "output path is not a writable directory".
- A spacevalue checkout at the tag es_core pins (`Cargo.toml`, currently
  `v0.8.7`; `gate_all.sh` step `sv_checkout_at_pin` requires HEAD to be that
  tag's commit, `Cargo.lock`'s commit, and a clean `rust/`,
  `spacevalue/cargo.py` and `tests/`). `gate_all.sh` finds it at
  `$SPACEVALUE`, default `<clone>/../spacevalue`. The OneDrive `spacevalue`
  checkout is at a later commit (`v0.9.0-5-g042414a` at writing): do not
  use it, and do not move it to the tag either, because it is shared with
  the other machine. Clone spacevalue next to the economicspace clone, or
  point `SPACEVALUE` at a clone elsewhere.
- Activate the clone's venv before every gate or build command:
  `gate_all.sh` calls bare `python` and `python -m pip install
  --force-reinstall`, so whichever `python` is first on `PATH` gets the
  wheels. Check `python -c "import sys; print(sys.prefix)"` names the venv.
- `gate_all.sh` exports a fixed `CARGO_TARGET_DIR` under `$HOME`
  (`.cargo-target/es_core` and `.cargo-target/spacevalue_cargo`). Every
  checkout on that host shares it, so never run two builds at once. It is
  outside OneDrive, and the campaign reads only installed wheels, so a
  build there does not touch the campaign.

### 9.3 Inputs

`make_workdir.sh` copies the Stage 1-3 outputs from `$REPO/asteroid_pipeline`,
and in a fresh clone that folder is gitignored and empty. So, once:

1. Check the live inputs' destination first. At writing,
   `asteroid_pipeline/mineral_value_manifest.json` in the OneDrive checkout
   says `cislunar` and was last written 2026-11-20 03:14, so the campaign
   installs each cell's Stage 2 table elsewhere. Read `destination` again
   before copying, and copy nothing while its timestamp is moving.
2. Copy into the clone's `asteroid_pipeline/` exactly what
   `make_workdir.sh` copies: `asteroid_catalog.csv` (about 2.4 GB),
   `catalog_manifest.json`, `catalog_taxonomy.json`,
   `mineral_value_catalog.csv`, `mineral_value_manifest.json`, and the
   `mineral_value/` and `transportation/` folders. Then run
   `py run_pipeline.py --check-inputs` in the clone.
3. Run `make_workdir.sh "$W"` from the clone with the venv active. It
   refuses a work dir inside OneDrive and a Stage 2 table priced for a
   destination other than `DEST` (default cislunar), and its two solver
   captures take about 40 minutes.

- Never run Stages 1-3. Never write into the OneDrive `asteroid_pipeline/`.
- Never copy on DESKTOP-PJS73RO while the campaign runs (## 9.4).

### 9.4 Load

- Do not run the gate, shadows or full cells on DESKTOP-PJS73RO while the
  campaign runs. Two Stage 4 processes reading the 1.58 M-row catalog at once
  ran a host out of memory.
- On `Loggg`, nothing reads the campaign's CPU, so samples and the gate are
  safe there.

### 9.5 Merging

Nothing merges to `main` while the campaign runs: a merge followed by a pull
on the desktop changes `modules/`.

### 9.6 If something goes wrong

- `drive.py` halts with "model files differ from 0c3ae36": a model path
  changed in the OneDrive checkout. Stop. Tell the user which file and why.
  Do not revert anything on the desktop yourself.
- A binary hash mismatch: an es_core or spacevalue_cargo_rs wheel was
  reinstalled into the campaign's interpreter. Stop and tell the user.
- A clone build fails with "output path is not a writable directory": move
  `CARGO_TARGET_DIR` out of OneDrive.

---

## 10. Release bookkeeping, per milestone

- A calc patch bump (no number moves) and a master bump; both stamps change,
  so a row in versions.md's "moved without moving a number" table.
- `versions.md`: a Releases entry (what, and the measurement that says so:
  hashes, gate result, measured saving) and a Module changelogs entry (the
  stamp, its pairing, new config fields such as `rust_handback_limit`; no
  output columns are added by this port).
- `rust/es_core/README.md`: "What it ports", "Measured", "Where the time
  goes now", the gate table, and the open candidates.
- From M3: `CALC_VERSION` in es_core equal to calc's new stamp, rebuilt
  wheel, `gate_all.sh` passing at that commit.
- `CLAUDE.md`: one line only if the milestone teaches something. Keep it
  small (`verify_docs.py` check 12).
- `py verify_docs.py` clean; `git show --stat` read after each commit.
- A new campaign must record the new binaries' sha256 (`drive.py`'s
  `BINARIES` for the next run directory).

---

## 11. Risks, and what catches each

| risk | caught by |
|---|---|
| totals-only `total_cost` differs from the full path's in some branch | M0 totals audit (every candidate, gate) |
| a key-only path returns a key where Python returns a dict, or the reverse | type comparison in `bitsame` in the shadow; the `"vehicle" in best` assert |
| a loser's Rust key is wrong low | the audited shadow (M3/M4); never the self-check |
| a winner's key drifts | the winner self-check (production) |
| Python semantics (`max` ties, `pow`, `ceil`) | the key replay and its fuzz; the M4 search plant |
| check 8 goes blind to Rust-priced work | hooks plus parity steps and thinned-hook plants |
| silent fallback | the hand-back counters, the limit, the loud version banner |
| a calc change not ported | the exact-version guard; the "ported in the same release" rule |
| the run halted by an edit | ## 9; work only in the clone |
| memory: per-asteroid handles holding large vectors | measure peak RSS on a full cell after M3; handles are dropped per asteroid |
| maintenance: two implementations of the evaluator | accepted by the user (## 1); the guard makes drift loud |
| a harness wrapper breaks on the key-only return shape (check 8 ranks `evaluate_combo`'s return) | the return stays a dict (## 4.1); M0's gate runs `verify.py check` in both modes |
| the winner's ratio read from `best_r` (the coarse winner) instead of the key | keys carry `_target_ratio` (## 4.1); the winner self-check fails on the first asteroid whose refine moved the winner |
| LLVM rewrites or folds a constant-exponent `powf` | `py_pow` over `extern "C" pow` (## 5.5); the `pow` census replay; `planted_search_defect` |
| a section port passes the whole-key replay by luck on a sample that never reaches a branch | per-section replay with per-branch coverage judged by due (## 5.4.5) |
| a new refusal added between the programme choice and the dict | the winner self-check (a key where the full path is `None`); re-read 8604-8622 at every rebase |

---

## 12. Questions still open (ask the user when they arise, not before)

None of these blocks M0. Ask each one at the point it becomes real.

1. Should the exact-version guard also replace `STATE_NAMES` for the loop,
   ladder and solver, so any calc change forces a rebuild of all of es_core?
2. The hand-back limit's final value, once the shadow has measured rates.
3. When the campaign ends: commit this file with M0's branch (from the
   clone), at `rust/es_core/RATIO_SEARCH.md`.

---

## 13. When something fails

The rule over all of this: never make a failure pass by switching paths.
Setting `ECONOMICSPACE_RUST=0`, turning `_KEY_ONLY_SEARCH` off or raising
`rust_handback_limit` to get a run through is the silent fallback the user
ruled out (## 1), even when it is done by hand. Each of those is the
user's call, made knowing which check failed and why.

### 13.1 In the gate, while building

| symptom | first move | then |
|---|---|---|
| e2e hash DIFFER but the column diff is empty, or every cell differs at once | suspect the comparator, not the port (CLAUDE.md, "Comparing two runs") | re-run through `samebytes.frames`; read verify.py's header list of past harness bugs |
| winner self-check raises | take the asteroid it names | re-run that asteroid alone with `_KEY_ONLY_AUDIT` on and the shadow, find the first candidate whose key-only and full keys differ, then the first section whose live-outs differ (## 5.4.5's capture works in Python mode too) |
| the audited shadow reports mismatches | read the first diff's field and the candidate's repair path | replay that candidate's sections; a mismatch only on nested frames points at a recursion argument (`_damped_steps`, `_relax`) |
| a section replay differs by one ulp | list the operations in that section between the inputs and the output | look for a reassociation, a `max`/`min` argument order, `pow` versus `sqrt`, `sum` start value, or an `f64::mul_add` the compiler did not emit (it will not, without fast-math; check anyway) (## 6.1) |
| a plant is NOT caught | the check cannot fail; it does not count as passing | fix the check before anything else (CLAUDE.md: "a check that cannot run never says it passed") |
| hand-back rate over the limit on a default config | name the reason with the largest count | port that branch or add its exact-type conversion when building the handle; never widen the limit to pass |

### 13.2 In a production run (a campaign cell)

| symptom | do |
|---|---|
| winner self-check `RuntimeError` | stop the cell. Do not re-run it in Python mode to "get the numbers": the numbers are Python's either way, and the failure says a key is wrong, which can also mean a wrong winner on other rows. Record the asteroid and both keys, reproduce in the clone (13.1), and tell the user |
| hand-back limit exceeded | the run fails by design. Read the per-reason counts the error prints. A config the evaluator does not support (elasticity) needs `ECONOMICSPACE_RUST=0`, and the user decides that per run |
| version-mismatch banner (`auto`) | the cell is running the Python evaluator. It is correct but slow. Tell the user, and rebuild es_core at this commit before the next cell |
| `=1` refuses to start | same cause: a stale wheel. Rebuild; never edit `CALC_VERSION` by hand to match |

### 13.3 After a milestone has been released

Each milestone is its own release and merge (## 5), so it can be reverted on
its own. If a defect is found after a merge:

1. Revert that milestone's merge commit on a branch, run the M0-level gate
   (verify.py both modes, e2e) to show the revert is bit-identical to the
   release before it, and merge the revert.
2. Bump calc and master again: a revert is a release, and versions.md
   records that the defect was found, what it moved (if anything) and how
   it was caught.
3. Any campaign cells run on the defective release keep their archives under
   their `__calc-<ver>` suffix. They are re-run or annotated as the user
   decides, never silently replaced.
4. Add the missed case to the plant table (## 8.4) before the milestone is
   re-attempted: the defect shows which check could not see it.

---

## A. Appendix

### A.1 Functions the evaluator calls (calc.py at `0c3ae36` unless named)

| function | line | M3 does |
|---|---|---|
| `_vehicle_consts` | 4053 | per combo, in Python |
| `_sizing_propellant_consts` | 4007 | per combo, in Python |
| `_ep_device_consts` | 4205 | per combo, in Python |
| `isru_feed_kg_per_kg_propellant` | 3817 | per combo, in Python |
| `uses_tps` | 3550 | per combo, in Python |
| `asteroid_context` / `AsteroidContext` | 6660 / 6616 | per asteroid, in Python |
| `_ops_value` | 5648 | per run, in Python |
| `max_return_payload_kg` | 4695 | Rust (exists, lib.rs) |
| sizing loop | 7350-7618 | Rust (exists, sizing.rs) |
| `mining_duration_yr` | 3856 | port |
| `max_payload_by_throughput_kg` | 3872 | per asteroid, in Python (`ctx`) |
| `asteroid_mission_duration_yr` | 3880 | port |
| `processing_power_w` | 2734 | port |
| `ep_thrust_required_n` | 2669 | port (sizing.rs has the arithmetic) |
| `_cargo_water_kg` | 2754 | port over cargo_core |
| `campaign_cadence_yr` | 5246 | port |
| `rig_trips_per_ship` | 5181 | port |
| `_ops_reliability_constants` | 5798 | per run, in Python |
| `_ops_cost_constants` | 5728 | per run, in Python |
| `faa_event_fee_usd` | 5831 | port (M2) |
| `delivery_architecture` | 3485 | per run, in Python |
| `_market_mode` | 2278 | per run, in Python |
| `_mission_cost_prologue` | 5839 | M2 |
| `_mission_cost_tail` (totals) | 6202 | Rust (exists, `tail_total`) |
| `programme_options` / `_programme_ladder_cached` | 5458 / 9725 | port, memo per process |
| `_fleet_refinement_cached` | 9755 | port |
| `_learning_curve_cached` | 5157 | port (callback today) |
| `_mining_reliability_cached` / `mining_success_probability` | 5167 | port (callback today) |
| `_calendar_multipliers_cached` | 5390 | port (callback today) |
| `_rung_gross_ceiling` | 9041 | port |
| `_objective_key` / `selection_key` | 8950 / 8876 | Rust (exists, `objective_key`) |
| `saturation_ratio` | 8991 | M4 |
| spacevalue: `refinery_plant_kg`, `_hold_refining`, `optimal_payload_mix`, `phase_market_key`, `phase_market_kg`, `_delivery_window_yr`, `_capped_sale_value` | `spacevalue.cargo` | cargo_core (exists), plus the market-key lookups in Python per asteroid |

### A.2 Dials the evaluator branches on, with defaults (`CalcConfig` at `0c3ae36`)

| field | default | branch |
|---|---|---|
| `use_beneficiation` | True | the ratio search exists |
| `concentration_search_steps` | 7 | grid size |
| `max_concentration_ratio` | 50.0 | past-purity top |
| `search_concentration_past_purity` | True | past-purity grid |
| `optimise_programme_scale` | True | ladder versus single |
| `market_model` | `capacity_cap` | capacity branch; `elasticity` hands back |
| `price_engineered_hold` | True | capped sale by `_capped_sale_value` |
| `sell_surplus_at_discount` | True | surplus tier |
| `model_market_wave_clock` | True | window formula |
| `selection_objective` | `cost_revenue_ratio` | `_objective_key` |
| `damp_sizing_loop` | True | loop |
| `separate_ep_units` | True | loop, settle-up |
| `size_ep_on_flown_load` | False | flown-load EP time |
| `relax_oscillating_sizing` | True | relax pair |
| `repair_settled_overshoot` | True | overshoot repair |
| `reclose_volume_capped_hold` | True | volume reclose |
| `model_launch_liquid_volume` | True | liquid-volume cap |
| `model_cargo_volume` | True | cargo-volume refit |
| `model_body_resource_budget` | True | resize and programme filter |
| `model_isru_feed_budget` | True | feed-budget refit |
| `refit_rtg_ceiling` | True | RTG refit |
| `model_return_coast_boiloff` | True | `dv_ret_stored` |
| `model_water_liberation` | True | liberation power |
| `model_volatile_containment` | True | containment |
| `model_isru_processing` | True | ISRU plant |
| `model_rated_array_cost` | False | rated-array factors |
| `model_reliability` | False | reliability terms |
| `model_reliability_growth` | True | mining reliability by heritage |
| `prune_dominated_rungs` | True | rung bound |
| `prune_dominated_combos` | True | combo bound (stays Python) |
| `max_fleet_ships` | 64 | ladder top |

Re-read every default from `CalcConfig` when starting; this table is a
snapshot, not an authority.

### A.3 Candidate counts (full catalog, calc 1.48.0, from `status.json`)

| cell | sizing-loop calls | solver calls | cargo calls | ladder calls |
|---|---|---|---|---|
| geo benef search-off | 7.28e9 | 3.44e9 | 1.39e9 | 0 |
| geo benef search-on | 6.79e9 | 3.40e9 | 4.26e9 | 8.29e8 |
| mars_orbit benef search-off | 1.01e10 | 5.50e9 | 4.68e9 | 0 |
| mars_orbit benef search-on | 8.77e9 | 5.02e9 | 9.76e9 | 2.17e9 |
| earth_surface benef search-on | 4.60e9 | 3.85e9 | 0 | 1.23e9 |

Sizing-loop calls are the closest proxy for candidates (one per evaluator
call that reaches the loop, repairs included).

---

## B. Glossary

| term | meaning here |
|---|---|
| asteroid, row | one catalog body; `evaluate_asteroid` returns its one output row |
| combo | one (vehicle, propellant, dv option, ISRU mode, power mode) for one asteroid; `evaluate_combo` searches its ratios |
| candidate | one `_evaluate_combo_at_ratio` call at one `(target_ratio, beneficiate)`; nested repairs are part of their candidate |
| rung | one programme size `(n_missions, fleet, per_ship)` the ladder prices for a candidate |
| `CandKey` | the eight-field dict a key-only candidate returns: six compared fields and two identity fields (## 4.1) |
| key-only | evaluating a candidate only as far as its `CandKey` (M0's `key_only=True`) |
| full evaluation | today's path, returning the ~133-key result dict |
| `selection_key` | the lexicographic ranking key built from profit, gross and cost (8876) |
| kind | the first element of what an es_core call returns. Loop (calc 7324-7349): 0 = run Python's loop, 1 = refused (`None`), 2 = done, 3 = refit to the feed budget, 4 = refit to the plant ceiling; any other kind raises. Ladder: 0 = run Python's ladder, 2 = the choice. Evaluator (new): 0 = hand back, 1 = `None`, 2 = a `CandKey` |
| hand-back | Rust declining one candidate (M3) or combo (M4) so Python computes it; always counted by reason (## 7) |
| hand-back limit | `rust_handback_limit`, the share of hand-backs above which the run fails (## 7.2) |
| winner self-check | the asteroid winner's full evaluation held to its `CandKey`, bit for bit (## 4.2) |
| totals audit | M0's gate-only comparison of `full=False` and `full=True` totals on every candidate |
| audited shadow | `shadow_rust.py` computing every candidate both ways in one process and comparing them; the only check that sees a wrong-low loser (## 8.2) |
| e2e | `e2e_rust.py`: whole catalogs in each mode, hashed and column-diffed |
| replay | feeding recorded real inputs to a Rust function and comparing its output to the recorded Python output, bit for bit |
| section replay | a replay of one evaluator section between two banners, with recursion mocked (## 5.4.5) |
| plant | a deliberately wrong build or wrapper that a named check must catch (## 8.4) |
| parity | `check8_guard.py`'s rule that check 8 counts in Rust mode equal those in Python mode |
| due | whether a sample could reach a path; a path not due is reported, not failed (master 1.87.1) |
| the clone | the git clone outside OneDrive where all of this work happens (## 9.2) |
| the campaign | `_run10_2x2_calc-1.48.0_2026-11-20` on DESKTOP-PJS73RO, which nothing here may disturb (## 9) |

---

## C. How this file was checked, and how to re-check it

On 2026-12-03, against `0c3ae36` (calc.py byte-identical to that commit),
by read-only scripts, not by eye:

| what | how | result |
|---|---|---|
| every `` `name` (line) `` citation and `name / line` table row | each name's `def`, `class` or assignment lines in calc.py | all match; function extents from `ast` (`end_lineno`) |
| ## 3.3's section table | the `# ──` banners in the evaluator, with their indentation | matches; 25 boundaries, 13 non-boundaries (## 3.3) |
| ## A.2's dial defaults | `CalcConfig`'s annotated fields via `ast` | 31 of 31 match |
| `## X.Y` cross-references | each against the file's headings | none dangling |
| Rust items named | `fn`/`struct`/`enum`/`const` in `rust/es_core/src`, and in spacevalue `rust/` at tag `v0.8.7` (`git grep`) | all exist |
| verify.py lines cited | the text at each line | all match |
| ## 2 and ## A.3 figures | recomputed from `status.json` | all match |

Re-run all of this at the start of M0 (calc will have moved by then) and
after any rebase. The scripts were throwaway. Rewrite them from this
table: each is a few dozen lines of `re`, `ast` and `json`. Fix the file
where it is wrong, and say so in the milestone's notes.
