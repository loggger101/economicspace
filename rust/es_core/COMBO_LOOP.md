# The combo loop in Rust (plan, 2026-12-11)

| | |
|---|---|
| status | **L0 measured; L1 built and wired (calc 1.49.7, master v1.99.5); L2 built and wired (calc 1.49.8, master v1.99.6).** See "Progress" below; the rest of this file is the plan as written before any code |
| goal | `evaluate_asteroid`'s loop over (vehicle x propellant x Delta-v option x ISRU x power source) in one native call per body, bit-identical |
| follows | [RATIO_SEARCH.md](RATIO_SEARCH.md), which put each combo's ratio search, its bound and the pre-filter's second stage in Rust (M0-M11) |

## Progress (newest first)

### The layout split and the last repair, master v1.101.0 / calc v1.50.0

A frame with no layout of its own (`Cand::layout` 0) and two electric units on
offer is evaluated three times, `FREE`, `ONE` and `TWO`, and keeps the best key,
first on a tie (`src/frame.rs`); every repair under it inherits the layout, and
`_link` carries it. `evaluator::aim` puts the fourth repair 1% under its
ceiling. A repair the mission can do without, and every frame under it, runs
with `Args::may_finish` false and gets no fourth one;
`planted_optional_defect` holds that through `loop_ab.py --bodies`. `planted_layout_defect` and `planted_aim_defect` hold them through
`verify_sections.py --m3f`; `--m3a` counts split frames on its own rule.

### A body's handle and its Delta-v options, master v1.100.5 / calc v1.49.17 (2026-12-22)

`M3fHandle.with_body` makes a body's handle from the run's, and `DvOptions`
(`src/dv.rs`) resolves its Delta-v options. `body_ab.py`, `dv_ab.py`,
`planted_body_defect` and `planted_dv_defect` hold them. The user closed the
speed work here. What was left of a raw body's time in Python, for whoever
returns to it: the winner's full row (`_evaluate_combo_at_ratio`), about a
quarter, then `asteroid_context`.

### The winner's last frame, master v1.100.4 / calc v1.49.16 (2026-12-22)

A key from the loop carries `_link`: the cap, depth, damping, relax and resize
arguments of the frame that priced it, and whether a frame above marked
`volume_fits` false. calc evaluates that frame alone. `LoopGrid.current` is the
per-body identity check that `_native_loop_grid` ran in Python.
`planted_link_defect`, `loop_ab.py --bodies` and `rowdict_ab.py` hold the round.

### The combos parsed once a run, master v1.100.2 / calc v1.49.15 (2026-12-22)

`ComboPrep` (`src/frame.rs`) holds what a combo adds to any body's handle, read
from calc's `_m3f_combo_static` in `LoopGrid::new`; `M3fHandle::derive` makes
the handle `with_combo` would. `planted_prep_defect` and `loop_ab.py` hold it.

### The payload bound, master v1.100.1 / calc v1.49.14 (2026-12-22)

`Parsed::payload_bound` (`src/frame.rs`) is calc's `_payload_bound`, line for
line; `bound_ab.py` holds the two to the bit. `LoopGrid` bounds each power
source on its own. The proof is calc's docstring and the measurements are in
versions.md. With it a searched body's largest cost outside es_core is
building the `M3fHandle`s in Python (`_m3f_combo_dicts`, `_m3f_handle`).

### The seed, master v1.99.16 / calc v1.49.12 (2026-12-21)

The loop runs in two passes: collect the slots with their bounds, then search
the highest bound first and walk the rest in loop order. The rule and why no
winner or tie can move are in the comment above `search_slot` in calc's
`evaluate_asteroid`, and the measurements in versions.md. It takes 5.1% to
5.3% of the candidates on cislunar samples; a perfect seed would take 7.5%.

### L2, master v1.99.6 / calc v1.49.8 (2026-12-11)

`es_core.LoopGrid` (`src/combo_loop.rs`): the run's grid parsed once, and
`run` one body's loop with Python callbacks for whatever it cannot answer
exactly. It runs only while every name the loop calls is calc's own, so
check 8 and every plant get the Python loop they wrap. About 19% off a beneficiated searched body and 53% off a raw searched one; every
row byte-identical. The gate gains `loop_shadow_benef`, `loop_shadow_raw` and
the plant `planted_loop_skip` (a body's first Delta-v option never flown; the
last was unfailable, since the options come best first). Next: L3 only if a
profile ranks the per-body setup.

### L1, master v1.99.5 / calc v1.49.7 (2026-12-11)

`M3fHandle.with_combo(combo, s1, s2)` derives a combo's handle from the
body's first that parsed, parsing again only the combo, `s1`'s fairing and
density and `s2`'s cost inputs; `Parsed` is `Clone`, its cargo tables and
callbacks shared (`Arc`). With M11's interned keys, per asteroid about
-8.5% (benef/search) and -21% (raw/search) against master v1.99.4, every
answer identical. A planted `with_combo` that kept its base's cost inputs
failed the first body (`_check_winner`). Next: L2, the loop itself.

## Why

After M11 the native work inside a beneficiated, searched body is about as
fast as the profile can see: what remains is arithmetic (the rocket solver,
the sizing loop and rung pricing, each 7-10% of the native time). The Python
**around** the native calls is now the largest item. Measured 2026-12-11 on
400 benef/search cislunar rows, one worker, master v1.99.4 (M10):

| part of `evaluate_asteroid` | share |
|---|---|
| inside es_core calls (`M3fHandle.search`, `.bound`, `Prefilter.closes`), about 500 calls a body | about 65% |
| building `es_core.M3fHandle` (45 a body, the body's dicts parsed again for every combo) | 9.6% (about 6% after M11) |
| `_m3f_handle`'s cache check, `evaluate_combo`'s and `_bound_key`'s wrappers and their `dict(...)` arguments | about 10% |
| the loop nest itself: stage 1 of the pre-filter (`_closes_with`, about 1,500 calls a body), the caches, `selection_key` | about 10% |
| the winner's full Python evaluation and its settle-up re-solves (984 calls on 400 rows, 337 us each) | 6.8% |

No candidate is handed back on this population (`M3fHandle.search` answered
all 33,389 combos), so the Python fallbacks cost nothing today; the winner's
full evaluation is the only Python candidate work left, and it writes the
output row, which stays Python.

Porting the loop removes the middle three rows: up to about a quarter of a
beneficiated cell's Stage 4 time, by the measurement above. Per THE SAMPLING
RULE this is a level for planning, not a promise: budget from a measured full
cell after L2.

## What the loop does (calc 1.49.6)

Per body, after the body-level setup (`asteroid_context`, phases, markets,
refinery, `dv_options`, the power sources, the bound's applicability):

1. For each (vehicle, propellant) in `combos` (vehicle-major):
   - the propellant's ISRU modes (`isru_feed_kg_per_kg_propellant`, cached per
     propellant), its pre-filter constants and sizing constants;
   - the vehicle's (fairing, LEO capacity, ok).
2. For each Delta-v option and each ISRU mode:
   - **stage 1** (`_combo_close_terms`, cached per (propellant, Delta-v, ISRU),
     then `_closes_with` per vehicle);
   - **stage 2** (`_closes_stage2`: `Prefilter.closes`, Python where it hands
     back);
   - for each power source: the **bound** (once per combo, `_bound_key`),
     tested `bound <= best_key` before each power source; then
     **`evaluate_combo`** (`M3fHandle.search`, Python where it hands back);
     `selection_key`; a strictly greater key replaces the incumbent and records
     `won`.
3. The winner evaluated in full in Python (`_evaluate_combo_at_ratio`),
   `_check_winner`, the row's tags.

## Design

One new native entry point, called once per body:

    es_core.BodySearch(run_combos, body_dicts...).run(
        dv_resolved, isru_modes_by_propellant, power_modes, bound_on,
        prefilter_on, callbacks) -> (best_key, won_index) | handback

- **The run's combos parsed once per run (L1).** A `Combos` object holds, per
  (vehicle, propellant), what `_m3f_combo_dicts` computes that does not depend
  on the body (the vehicle constants, the propellant's sizing and pre-filter
  constants, the combo-level `s1`/`s2` entries). The ISRU ratio is the one
  body-dependent combo entry; it is passed per body.
- **The body parsed once per body (L1).** `M3fHandle` is split into the body's
  parse (everything `Parsed` reads off `run`, `body`, `extra` and the
  body-level `s1`/`s2` entries) and the combo's (`Combo`, `fairing_m3`,
  `density_kg_per_L`, `cost_in`'s four combo keys). A handle is then a pairing,
  not a parse. `M3fHandle(run, body, combo, extra, s1, s2)` stays, built
  through the same two parses, for `verify_sections.py --m3f` and the plants.
- **Stage 1 in Rust (L2).** `_combo_close_terms` and `_closes_with`, the same
  operations in the same order (`py_exp`, `py_max`, Python's `float` division).
  `math.exp` raising `OverflowError` returns `False`, which `_closes_with`
  cannot unpack: the native stage hands the body back rather than inventing an
  answer.
- **The loop in Rust (L2).** Same order, same caches (their answers, not their
  shape), same comparisons: `bound <= best_key` as a tuple comparison of two
  floats, `key > best_key` strictly. `selection_key` is `frame::selection_key`
  already.
- **Anything Rust cannot answer exactly hands back**, per combo, through a
  Python callback that runs exactly what the loop runs today for that combo
  (stage 2's Python, `_combo_key_bound`, `evaluate_combo`), so a handback costs
  what it costs now and never changes an answer.
- **A measurement switch** (`_NATIVE_LOOP`, read per body, never a fallback),
  as `_NATIVE_SEARCH` and `_NATIVE_BOUND` are.

## What reads the loop today (and must keep working)

- **verify.py check 8** wraps `calc.evaluate_combo` and reads the bound against
  every combo it prices. A native loop calls no `evaluate_combo`: check 8 sets
  `_NATIVE_LOOP = False` and audits the bound through the Python loop, which
  still runs the native bound and search. Checks 1 and 2 (bit-identity; bound
  and rungs off) then cover the native loop. check 8 must stay **blind-proof**:
  it fails if it priced no combo.
- **The gate's plants** that wrap `evaluate_combo`, `_m3f_handle` or
  `_bound_key` (the key-only and bound plants) see nothing once the loop is
  native. Every plant is re-pointed or run with the switch off, and **every
  plant must still hit** (the lesson of M3f).
- `_PREFILTER_COUNTS`, `_BOUND_COUNTS` and `_FRAME_COUNTS` are printed in the
  run's banner: the native loop returns its counts and calc adds them.
- `campaign/worked_calculation.py` and `verification_sheet.py` call
  `evaluate_combo` and `_evaluate_combo_at_ratio` directly; unaffected.

## Milestones

| | what | done when |
|---|---|---|
| L0 | the measurement above | this file |
| L1 | handles from a parsed body and a parsed combo; `_m3f_handle` builds them so | answers bit-identical (`m7_micro` A/B), `verify.py check` clean, gate clean; a release |
| L2 | stage 1, the loop and the counts in Rust behind `_NATIVE_LOOP`; check 8 and the plants re-pointed | `verify.py check` clean with every count as before, gate clean with every plant hitting, a full cislunar benef/search cell IDENTICAL to its archive; a release with the full cell's wall time |
| L3 | the per-body setup that feeds it (phases, markets, `dv_options`), only if a profile after L2 ranks it | as L2 |

## Risks

- The loop's caches are keyed on object identity (`id(propellant)`); in Rust
  they are indexes into the run's combo list, which is the same thing only
  while `combos` is the list the run built. A caller passing its own `combos`
  (allowed: "Left as None it is rebuilt per call") gets the Python loop.
- A widened native loop that evaluated combos in another order would change
  which of two equal keys wins. The order is the Python's (the seed is searched
  early but takes its own place, calc 1.49.12), and the gate's e2e catalogs
  hold it.
- `selection_key` reads the config's free-text selection objective on every
  call (`_objective_key`, normalised through `_selects_on_profit`); the native
  loop reads it once per body, which is exact only because the config cannot
  change inside `evaluate_asteroid`.
