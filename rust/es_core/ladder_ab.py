# -*- coding: utf-8 -*-
"""Paired timing of the ladder's native capped sales (calc 1.49.2), one process.

    python rust/es_core/ladder_ab.py [--helpers] OUT_DIR ROWS [run_pipeline flags...]

--helpers (calc 1.49.3, M3e) times the native programme helpers instead: the
callback arm is a second ladder built with `native_helpers=False`, which
calls every memo miss back to Python as before; both arms get the same
keywords and keep their own cross-call memo.

Rust mode, in-process, one worker (OUT_DIR must hold Stage 1-3 outputs and is
written to).  Every `ProgrammeLadder.run` call is made twice on the same
keywords: once without `sale_terms` (every capped rung calls Python's
`_price_programme` back, as before calc 1.49.2) and once with them (the
ladder sells a capped rung itself), alternating which goes first.  The two
choices, totals and gross must be identical.  The saving is summed over the
calls and reported as a share of the search time, with the duplicate arm's
time taken out (the README's per-call paired timing).
"""
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, REPO)
os.chdir(REPO)
import modules.calc as calc   # noqa: E402

if calc._ES_LADDER is None:
    raise SystemExit("Rust mode is not on in this process")
REAL = calc._ES_LADDER
HELPERS = sys.argv[1:2] == ["--helpers"]
if HELPERS:
    del sys.argv[1]
    import es_core              # noqa: E402
    OFF = es_core.ProgrammeLadder(native_helpers=False)
NATIVE_KEYS = ("sale_terms", "surplus_frac", "engineered", "sale_hook")
d = []                         # (t_callback, t_native) per ladder
n = {"calls": 0, "differ": 0}
extra = [0.0]                  # time spent in the arm whose answer is discarded


class AB:
    def run(self, **kw):
        back = kw if HELPERS else {k: v for k, v in kw.items() if k not in NATIVE_KEYS}
        arms = [("back", back), ("native", kw)]
        if n["calls"] % 2:
            arms.reverse()
        out = {}
        for name, k in arms:
            t0 = time.perf_counter()
            out[name] = (OFF if HELPERS and name == "back" else REAL).run(**k)
            out[name + "_t"] = time.perf_counter() - t0
        n["calls"] += 1
        a, b = out["back"], out["native"]
        if a[0] != b[0] or (a[0] == 2 and tuple(a[1][:6]) != tuple(b[1][:6])):
            n["differ"] += 1
        d.append((out["back_t"], out["native_t"]))
        extra[0] += out["back_t"]
        return b

    def __getattr__(self, name):
        return getattr(REAL, name)


calc._ES_LADDER = AB()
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
base = search[0] - extra[0] + sum(x[0] for x in d) - sum(x[1] for x in d)
# `base` is the search time had every ladder called back: the measured search
# ran the native arm's answer and paid for both arms; take the callback arm
# out, then put the callback arm in place of the native one.
diff = [x[0] - x[1] for x in d]
k = len(diff)
mean = sum(diff) / max(1, k)
sd = math.sqrt(sum((x - mean) ** 2 for x in diff) / max(1, k - 1))
print()
print("LADDER_AB  %d ladders, %d differing; search (callback arm) %.1f s"
      % (n["calls"], n["differ"], base))
print("           native %s save %.2f%% +/- %.2f%% of search"
      % ("helpers" if HELPERS else "capped sales", 100 * sum(diff) / max(base, 1e-12), 100 * sd * math.sqrt(k) / max(base, 1e-12)))
print("           ladder stats %r" % (dict(sorted(REAL.stats().items())),))
sys.exit(0 if n["differ"] == 0 and n["calls"] > 0 else 1)
