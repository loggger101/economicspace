# -*- coding: utf-8 -*-
"""Paired timing of the key-only search (calc 1.49.1), one process.

    python rust/es_core/keyonly_ab.py [--switch NAME] OUT_DIR ROWS [run_pipeline flags...]

`--switch NAME` (calc 1.49.6) pairs on another of calc's boolean switches
instead (`_NATIVE_BOUND`, `_NATIVE_PREFILTER`, `_NATIVE_SEARCH`, ...): off
is the "full" arm, on the "key" arm.

Runs Stage 4 in-process (one worker; OUT_DIR must hold Stage 1-3 outputs and
is written to).  Every `evaluate_asteroid` call is made twice on the same row,
once with `calc._KEY_ONLY_SEARCH` off (every candidate evaluated in full, the
search as it was) and once on (candidates ranked by key, the winner evaluated
in full once), alternating which goes first.  The two rows must be identical
(`bitsame`), so this is also an equality check of the two searches.

The mode is whatever ECONOMICSPACE_RUST resolves to in this process, so run it
once with Rust unset and once with =0 to price the change in each.

Prints the saving as a share of the full-evaluation search time, with the
standard error of the per-asteroid paired differences: the README's "per-call
paired timing" with the call being the whole asteroid.  It is the method the
README warns is noisy for small changes (+/-2-5% per asteroid), so read the
+/- before the figure.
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
import bitsame                # noqa: E402  (this script's folder)

SWITCH = "_KEY_ONLY_SEARCH"
if sys.argv[1:2] == ["--switch"]:
    SWITCH = sys.argv[2]
    del sys.argv[1:3]
    assert isinstance(getattr(calc, SWITCH), bool), SWITCH

ORIG = calc.evaluate_asteroid
diffs = []                     # (t_full, t_key) per asteroid
n = {"rows": 0, "differ": 0, "none": 0}


def timed(key_only, *a, **kw):
    setattr(calc, SWITCH, key_only)
    t0 = time.perf_counter()
    r = ORIG(*a, **kw)
    return r, time.perf_counter() - t0


def ab(*a, **kw):
    if n["rows"] % 2 == 0:
        rf, tf = timed(False, *a, **kw)
        rk, tk = timed(True, *a, **kw)
    else:
        rk, tk = timed(True, *a, **kw)
        rf, tf = timed(False, *a, **kw)
    setattr(calc, SWITCH, True)
    n["rows"] += 1
    n["none"] += rf is None
    d = bitsame.diffs(rf, rk)
    if d:
        n["differ"] += 1
        if n["differ"] <= 3:
            print("DIFFER %r: %s" % ((a[0] or {}).get("designation"), d[:5]))
    diffs.append((tf, tk))
    return rf


calc.evaluate_asteroid = ab
import run_pipeline           # noqa: E402
out_dir, rows, flags = sys.argv[1], sys.argv[2], sys.argv[3:]
sys.argv = ["run_pipeline.py", "--stages", "4", "--rows", rows,
            "--workers", "1", "--output", out_dir] + flags
try:
    run_pipeline.main()
except SystemExit:
    pass

tf = sum(d[0] for d in diffs)
tk = sum(d[1] for d in diffs)
k = len(diffs)
dd = [d[0] - d[1] for d in diffs]
mean = sum(dd) / max(1, k)
sd = math.sqrt(sum((x - mean) ** 2 for x in dd) / max(1, k - 1))
se = sd * math.sqrt(k) / max(tf, 1e-12)
print()
print("KEYONLY_AB  switch %s  mode=%s  %d asteroids (%d with no viable mission), %d differing"
      % (SWITCH, os.environ.get("ECONOMICSPACE_RUST"), n["rows"], n["none"], n["differ"]))
print("            full search %.1f s, key-only %.1f s: saving %.2f%% +/- %.2f%% "
      "of the full search (%.3fx)"
      % (tf, tk, 100 * (tf - tk) / max(tf, 1e-12), 100 * se, tf / max(tk, 1e-12)))
print("            self-check %r" % (calc._KEY_ONLY_STATS,))
sys.exit(0 if n["differ"] == 0 and n["rows"] > 0 else 1)
