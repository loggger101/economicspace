# -*- coding: utf-8 -*-
"""The combo bound in Rust (calc 1.49.6): its shadow and timing.

    python rust/es_core/bound_ab.py [--expect-defect] OUT_DIR ROWS [run_pipeline flags...]

Rust mode, in-process, one worker (OUT_DIR must hold Stage 1-3 outputs and is
written to).  Every combo bound the search prices is priced twice, by
`M3fHandle.bound` (through calc's `_bound_key`) and by `_combo_key_bound`,
alternating which goes first; the two keys must be the same bits (a bound
Rust hands back is counted, not compared).  The saving is the summed
difference of the paired calls as a share of the search time, the duplicate
arm taken out.  `--expect-defect` (a `planted_bound_defect` build, its cost
floor 1.6x) exits 0 only if some key differs.
"""
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, REPO)
os.chdir(REPO)
EXPECT = "--expect-defect" in sys.argv
sys.argv = [a for a in sys.argv if a != "--expect-defect"]
if EXPECT:
    # calc refuses a planted es_core at import; attach it below instead
    os.environ["ECONOMICSPACE_RUST"] = "0"
import modules.calc as calc   # noqa: E402

if calc._ES_CORE is None:
    import es_core          # noqa: E402
    if not (EXPECT and es_core.planted_defect()):
        raise SystemExit("Rust mode is not on in this process")
    calc._ES_CORE = es_core
    calc._rust_counters = lambda: (0,) * len(calc._RUST_COUNTER_NAMES)
    calc._report_rust_counters = lambda totals: None
if calc._ES_CORE.planted_defect() != EXPECT:
    raise SystemExit("build mismatch: planted_defect()=%s, --expect-defect=%s"
                     % (calc._ES_CORE.planted_defect(), EXPECT))

import struct  # noqa: E402

RS = calc._bound_key
PY = calc._combo_key_bound
n = {"calls": 0, "compared": 0, "differ": 0, "back": 0, "finite": 0}
d = []


def bits(k):
    return tuple(struct.pack("<d", float(v)) for v in k)


def bound_key(asteroid_row, vehicle, propellant, bulk, dv_out, dv_ret, ops_df,
              config, phases, aero, isru, ctx, market_mode, tps, markets,
              refinery, dv_capture, power_mode):
    """Both arms, alternating order; returns Python's key."""
    before = calc._BOUND_COUNTS[1]
    arms = ["py", "rs"] if n["calls"] % 2 == 0 else ["rs", "py"]
    out, t = {}, {}
    for arm in arms:
        t0 = time.perf_counter()
        if arm == "py":
            out[arm] = PY(asteroid_row, vehicle, propellant, bulk, dv_out, dv_ret,
                          ops_df, config, phases, aero, isru, ctx, market_mode,
                          tps_frac=tps, power_mode=power_mode)[0]
        else:
            out[arm] = RS(asteroid_row, vehicle, propellant, bulk, dv_out, dv_ret,
                          ops_df, config, phases, aero, isru, ctx, market_mode,
                          tps, markets, refinery, dv_capture, power_mode)
        t[arm] = time.perf_counter() - t0
    n["calls"] += 1
    if calc._BOUND_COUNTS[1] > before:
        n["back"] += 1
    else:
        n["compared"] += 1
        n["finite"] += all(math.isfinite(v) for v in out["py"])
        if bits(out["rs"]) != bits(out["py"]):
            n["differ"] += 1
            if n["differ"] <= 3:
                print("DIFFER python %r rust %r" % (out["py"], out["rs"]))
    d.append((t["py"], t["rs"]))
    return out["py"]


calc._bound_key = bound_key
ORIG = calc.evaluate_asteroid
search = [0.0]


def timed(*a, **kw):
    t0 = time.perf_counter()
    try:
        return ORIG(*a, **kw)
    finally:
        search[0] += time.perf_counter() - t0


calc.evaluate_asteroid = timed
import run_pipeline           # noqa: E402
out_dir, rows, flags = sys.argv[1], sys.argv[2], sys.argv[3:]
sys.argv = ["run_pipeline.py", "--stages", "4", "--rows", rows,
            "--workers", "1", "--output", out_dir] + flags
try:
    run_pipeline.main()
except SystemExit:
    pass
base = search[0] - sum(x[1] for x in d)
diff = [x[0] - x[1] for x in d]
k = len(diff)
mean = sum(diff) / max(1, k)
sd = math.sqrt(sum((x - mean) ** 2 for x in diff) / max(1, k - 1))
print()
print("BOUND_AB   %(calls)d bounds, %(compared)d compared (%(finite)d finite keys), "
      "%(differ)d differing, %(back)d handed back" % n)
print("           native bound saves %.2f%% +/- %.2f%% of search (%.2f s -> %.2f s; search %.1f s)"
      % (100 * sum(diff) / max(base, 1e-12), 100 * sd * math.sqrt(k) / max(base, 1e-12),
         sum(x[0] for x in d), sum(x[1] for x in d), base))
if EXPECT:
    print("PLANT", "CAUGHT" if n["differ"] else "MISSED")
    sys.exit(0 if n["differ"] else 1)
sys.exit(0 if n["differ"] == 0 and n["compared"] > 0 and n["finite"] > 0 else 1)
