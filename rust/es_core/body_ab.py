# -*- coding: utf-8 -*-
"""A body's handle derived from the run's (calc 1.49.17): its shadow.

    python rust/es_core/body_ab.py [--expect-defect] OUT_DIR ROWS [run_pipeline flags...]

`M3fHandle.with_body` takes what a body changes and keeps the rest of the
handle parsed once a run.  For every body this builds the same handle from
Python's dicts (`_m3f_handles`) and compares the two field by field
(`M3fHandle.fields`, whose floats read back exactly), without the four
callbacks, which print as pointers.  `loop_ab.py` compares results, and a
field no winner feels (the synodic period, wherever the rig's trip limit
binds first) can be wrong there and match.  `--expect-defect` (a
`planted_body_defect` build) exits 0 only if some field differs.  A run that
derived no handle fails: it compared nothing.
"""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, REPO)
os.chdir(REPO)
EXPECT = "--expect-defect" in sys.argv
sys.argv = [a for a in sys.argv if a != "--expect-defect"]
if EXPECT:
    # calc refuses a planted es_core at import; attach it below instead
    os.environ["ECONOMICSPACE_RUST"] = "0"
import run_pipeline            # noqa: E402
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

CALLBACKS = ("hold_ben", "hold_raw", "water_ben", "water_raw")
ORIG = calc._native_body
n = {"bodies": 0, "derived": 0, "differ": 0}
seen = {}


def lines(handle):
    """`fields()` by line, each callback and its pointer left out."""
    out, skip = [], False
    for ln in handle.fields().splitlines():
        if ln.startswith("    ") and not ln.startswith("     "):
            skip = ln.strip().split(":")[0] in CALLBACKS
        if not skip:
            out.append(ln)
    return out


def shadow(row, combos, config, bulk, ops_df, phases, markets, ctx, mode, refinery):
    """calc's `_native_body`, held to a handle built from the body's dicts."""
    got = ORIG(row, combos, config, bulk, ops_df, phases, markets, ctx, mode, refinery)
    n["bodies"] += 1
    if got is None:
        return got
    n["derived"] += 1
    v, p = combos[0]
    want = calc._ES_CORE.M3fHandle(*calc._m3f_handles(
        row, v, p, bulk, ops_df, config, phases, markets, False, ctx, mode, refinery))
    a, b = lines(got), lines(want)
    if a != b:
        n["differ"] += 1
        for x, y in zip(a, b):
            if x != y:
                k = x.strip().split(":")[0]
                seen.setdefault(k, (str(row.get("designation")), x.strip(), y.strip()))
        if len(a) != len(b):
            seen.setdefault("length", (str(row.get("designation")), len(a), len(b)))
    n["lines"] = len(b)
    return got


calc._native_body = shadow
out, rows, rest = sys.argv[1], sys.argv[2], sys.argv[3:]
sys.argv = ["run_pipeline.py", "--stages", "4", "--rows", rows, "--workers", "1",
            "--output", out] + rest
try:
    run_pipeline.main()
except SystemExit as e:
    if e.code not in (0, None):
        raise
print("BODY_AB %d bodies, %d derived, %d differing, %d lines a handle"
      % (n["bodies"], n["derived"], n["differ"], n.get("lines", 0)))
for k, v in list(seen.items())[:12]:
    print("        %s: %s derived %s, built %s" % ((k,) + v))
if not n["derived"]:
    raise SystemExit("BODY_AB compared nothing")
if EXPECT:
    print("PLANT CAUGHT" if n["differ"] else "PLANT MISSED")
    raise SystemExit(0 if n["differ"] else 1)
raise SystemExit(1 if n["differ"] else 0)
