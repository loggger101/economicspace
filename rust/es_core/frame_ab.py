# -*- coding: utf-8 -*-
"""Paired timing of the native candidate (calc 1.49.4, M3f), one process.

    python rust/es_core/frame_ab.py OUT_DIR ROWS [run_pipeline flags...]

Rust mode, in-process, one worker (OUT_DIR must hold Stage 1-3 outputs and is
written to).  Every key-only `evaluate_combo` call is made twice on the same
arguments: once with `calc._NATIVE_FRAME` off (each candidate evaluated by
the Python, with the Rust loop and ladder under it, as at calc 1.49.3) and
once on (`es_core.m3f_key`), alternating which goes first.  The two answers
must be identical, bit for bit.  The saving is summed over the calls and
reported as a share of the search time with the native arm's duplicate taken
out (the README's per-call paired timing), plus the candidates each arm
evaluated and handed back.
"""
import math
import os
import struct
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, REPO)
os.chdir(REPO)
import modules.calc as calc   # noqa: E402

if calc._ES_CORE is None:
    raise SystemExit("Rust mode is not on in this process")
REAL = calc.evaluate_combo
d = []                         # (t_python, t_native) per key-only combo
n = {"calls": 0, "differ": 0}
extra = [0.0]                  # time spent in the arm whose answer is discarded


def bits(r):
    """A key as comparable bits (None stays None)."""
    if r is None:
        return None
    return tuple((k, struct.pack("<d", v) if isinstance(v, float) else (type(v), v))
                 for k, v in r.items())


def ab(*a, **kw):
    if not kw.get("key_only"):
        return REAL(*a, **kw)
    arms = [False, True] if n["calls"] % 2 == 0 else [True, False]
    out, t = {}, {}
    for on in arms:
        calc._NATIVE_FRAME = on
        t0 = time.perf_counter()
        out[on] = REAL(*a, **kw)
        t[on] = time.perf_counter() - t0
    calc._NATIVE_FRAME = True
    n["calls"] += 1
    if bits(out[False]) != bits(out[True]):
        n["differ"] += 1
        if n["differ"] <= 3:
            print("DIFFER python %r\n       native %r" % (out[False], out[True]))
    d.append((t[False], t[True]))
    extra[0] += t[False]
    return out[True]


calc.evaluate_combo = ab
HB = calc._m3f_handle
hb = [0.0, 0]


def handles_timed(*a, **kw):
    t0 = time.perf_counter()
    try:
        return HB(*a, **kw)
    finally:
        hb[0] += time.perf_counter() - t0
        hb[1] += 1


calc._m3f_handle = handles_timed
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
f0 = tuple(calc._FRAME_COUNTS)
try:
    run_pipeline.main()
except SystemExit:
    pass
# the search had every candidate been Python's: take the Python arm's extra
# run out of the measured search, then swap the native arm for the Python one
base = search[0] - extra[0] + sum(x[0] for x in d) - sum(x[1] for x in d)
diff = [x[0] - x[1] for x in d]
k = len(diff)
mean = sum(diff) / max(1, k)
sd = math.sqrt(sum((x - mean) ** 2 for x in diff) / max(1, k - 1))
fr = [b - a for a, b in zip(f0, calc._FRAME_COUNTS)]
print()
print("FRAME_AB   %d key-only combos, %d differing; search (Python candidates) %.1f s"
      % (n["calls"], n["differ"], base))
print("           native candidates save %.2f%% +/- %.2f%% of search "
      "(%.1f s of combo time -> %.1f s)"
      % (100 * sum(diff) / max(base, 1e-12), 100 * sd * math.sqrt(k) / max(base, 1e-12),
         sum(x[0] for x in d), sum(x[1] for x in d)))
print("           candidates: %d answered in Rust, %d handed back" % tuple(fr))
print("           handle lookups %d (built or cached), %.2f s (%.1f us each)" % (hb[1], hb[0], 1e6 * hb[0] / max(1, hb[1])))
sys.exit(0 if n["differ"] == 0 and n["calls"] > 0 else 1)
