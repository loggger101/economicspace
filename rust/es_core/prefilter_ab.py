# -*- coding: utf-8 -*-
"""The pre-filter's second stage in Rust (calc 1.49.6): its shadow and timing.

    python rust/es_core/prefilter_ab.py [--expect-defect] OUT_DIR ROWS [run_pipeline flags...]

Rust mode, in-process, one worker (OUT_DIR must hold Stage 1-3 outputs and is
written to).  Every call of the second stage is answered twice, by
`es_core.Prefilter.closes` and by calc's `_closes_carrying_its_own_stage`,
alternating which goes first; the two answers must be the same bool (a call
Rust hands back is counted, not compared).  The saving is the summed
difference of the paired calls, as a share of the search time with the
duplicate arm taken out.  `--expect-defect` (a `planted_prefilter_defect`
build, which halves the stage it sizes) exits 0 only if some answer differs.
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

PY = calc._closes_carrying_its_own_stage
n = {"calls": 0, "compared": 0, "differ": 0, "back": 0, "false": 0}
d = []
extra = [0.0]


def stage2(pf, *a):
    """Both arms, alternating order; returns Rust's answer where it gave one."""
    if pf is None:
        return PY(*a)
    arms = ["py", "rs"] if n["calls"] % 2 == 0 else ["rs", "py"]
    out, t = {}, {}
    for arm in arms:
        t0 = time.perf_counter()
        out[arm] = PY(*a) if arm == "py" else pf.closes(*a[:-1])
        t[arm] = time.perf_counter() - t0
    n["calls"] += 1
    if out["rs"] is None:
        n["back"] += 1
    else:
        n["compared"] += 1
        n["false"] += out["py"] is False
        if out["rs"] is not out["py"]:
            n["differ"] += 1
            if n["differ"] <= 3:
                print("DIFFER python %r rust %r at %r" % (out["py"], out["rs"], a[:-1]))
    d.append((t["py"], t["rs"]))
    extra[0] += t["py"]
    return out["py"]


calc._closes_stage2 = stage2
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
# the search had the Python answered: the measured search paid for both arms
# and used the Python arm's answer, so take the Rust arm out
base = search[0] - sum(x[1] for x in d)
diff = [x[0] - x[1] for x in d]
k = len(diff)
mean = sum(diff) / max(1, k)
sd = math.sqrt(sum((x - mean) ** 2 for x in diff) / max(1, k - 1))
print()
print("PREFILTER_AB %(calls)d calls, %(compared)d compared (%(false)d refusals), "
      "%(differ)d differing, %(back)d handed back" % n)
print("             native stage 2 saves %.2f%% +/- %.2f%% of search (%.2f s -> %.2f s; search %.1f s)"
      % (100 * sum(diff) / max(base, 1e-12), 100 * sd * math.sqrt(k) / max(base, 1e-12),
         sum(x[0] for x in d), sum(x[1] for x in d), base))
if EXPECT:
    print("PLANT", "CAUGHT" if n["differ"] else "MISSED")
    sys.exit(0 if n["differ"] else 1)
sys.exit(0 if n["differ"] == 0 and n["compared"] > 0 and n["false"] > 0 else 1)
