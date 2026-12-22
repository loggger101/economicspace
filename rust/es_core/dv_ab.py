# -*- coding: utf-8 -*-
"""A body's Delta-v options from es_core (calc 1.49.17), held to Python's.

    python rust/es_core/dv_ab.py [--expect-defect] OUT_DIR ROWS [DESTINATION...]

OUT_DIR holds Stage 1's `asteroid_catalog.csv`.  ROWS bodies on a stride (0:
every body) at every destination, or the ones named, under each setting that
changes what is offered (`SETTINGS`).  `calc._native_dv_options` against
`_resolve_dv_options(asteroid_dv_options(...))`, every tuple by `repr`, so a
last bit or a signed zero differs.  A body es_core declines is counted: its
answer is Python's anyway.  `--expect-defect` (a `planted_dv_defect` build)
exits 0 only if something differs.  A setting under which es_core answered no
body fails: it compared nothing.
"""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, REPO)
os.chdir(REPO)
EXPECT = "--expect-defect" in sys.argv
sys.argv = [a for a in sys.argv if a != "--expect-defect"]
os.environ["ECONOMICSPACE_RUST"] = "0"      # attached below, planted or not
import dataclasses                          # noqa: E402
import es_core                              # noqa: E402
import pandas as pd                         # noqa: E402
import modules.calc as calc                 # noqa: E402

calc._ES_CORE = es_core
if es_core.planted_defect() != EXPECT:
    raise SystemExit("build mismatch: planted_defect()=%s, --expect-defect=%s"
                     % (es_core.planted_defect(), EXPECT))
SETTINGS = [
    {},
    {"offer_both_apsides": None},
    {"gate_surface_escape": None},
    {"scale_tps_with_entry_speed": None},
    {"optimise_architecture_per_asteroid": None},
    {"use_aerocapture_return": None},
]
COLS = ["designation", "semi_major_axis_au", "eccentricity", "inclination_deg",
        "estimated_mass_kg", "diameter_km", "rotation_period_h"]
out, want_rows = sys.argv[1], int(sys.argv[2])
dests = sys.argv[3:] or list(calc.DELIVERY_ARCHITECTURES)
frame = pd.read_csv(os.path.join(out, "asteroid_catalog.csv"), usecols=COLS,
                    dtype={"designation": str}, low_memory=False)
if want_rows and want_rows < len(frame):
    frame = frame.iloc[::len(frame) // want_rows].head(want_rows)
rows = list(calc._iter_row_dicts(frame))
bad = empty = 0
for dest in dests:
    for s in SETTINGS:
        base = calc.CalcConfig(delivery_destination=dest)
        cfg = dataclasses.replace(base, **{k: not getattr(base, k) for k in s})
        n = differ = declined = 0
        first = None
        for row in rows:
            got = calc._native_dv_options(row, cfg)
            if got is None:
                declined += 1
                continue
            n += 1
            want = calc._resolve_dv_options(calc.asteroid_dv_options(row, cfg), cfg)
            if repr(got) != repr(want):
                differ += 1
                first = first or (row["designation"], got, want)
        bad += differ
        empty += not n
        print("DV_AB %-14s %-36s %d compared, %d differing, %d left to Python"
              % (dest, "defaults" if not s else "not " + next(iter(s)), n, differ, declined),
              flush=True)
        if first and not EXPECT:
            print("        %s: es_core %r, Python %r" % first)
if empty:
    raise SystemExit("DV_AB: %d settings compared nothing" % empty)
if EXPECT:
    print("PLANT CAUGHT" if bad else "PLANT MISSED")
    raise SystemExit(0 if bad else 1)
raise SystemExit(1 if bad else 0)
