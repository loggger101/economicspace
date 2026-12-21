# -*- coding: utf-8 -*-
"""Stage 4's result frame built by es_core (calc 1.49.11) against pandas, bit for bit.

    python rust/es_core/records_ab.py [--expect-defect] synth
    python rust/es_core/records_ab.py [--expect-defect] pickle RESULTS.pkl [...]
    python rust/es_core/records_ab.py [--expect-defect] pipeline OUT_DIR ROWS [run_pipeline flags...]

`calc._records_frame(results)` builds `pd.DataFrame(results)` with
`es_core.records_columns` where it can; the frame is what everything after
it reads (the sort, the CSV, the manifest, the summaries), so the evidence
is the two frames on the same rows: the same columns in the same order, the
same dtype for every column, every float column the same BITS (NaN payloads
and -0.0 included), every other column the same values of the same Python
types, and the CSV `write_stage4_csv` writes from each byte-identical.

  synth     row lists built to reach every branch: float, bool and int
            columns; int columns past int64; object columns mixing str,
            float, int, bool, None and NaN; an all-None column; numpy
            scalars; rows whose keys differ (must fall back to pandas).
  pickle    a pickled `results` list (calc dumps one under R13_DUMP).
  pipeline  Stage 4 run through run_pipeline.main() on ROWS rows; the rows
            calc builds its frame from are also built with pandas.

Every frame except the fall-back cases must be built by es_core (a frame
pandas built compares nothing).  `--expect-defect` (a
`planted_records_defect` build, one ulp off the first float) exits 0 only if
some frame differs.
"""
import hashlib
import os
import pickle
import sys
import tempfile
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
import numpy as np            # noqa: E402
import pandas as pd           # noqa: E402
import modules.calc as calc   # noqa: E402

if calc._ES_CORE is None:
    import es_core            # noqa: E402
    if not (EXPECT and es_core.planted_defect()):
        raise SystemExit("Rust mode is not on in this process")
    calc._ES_CORE = es_core
    calc._rust_counters = lambda: (0,) * len(calc._RUST_COUNTER_NAMES)
    calc._report_rust_counters = lambda totals: None
if calc._ES_CORE.planted_defect() != EXPECT:
    raise SystemExit("build mismatch: planted_defect()=%s, --expect-defect=%s"
                     % (calc._ES_CORE.planted_defect(), EXPECT))
print("pandas %s, numpy %s" % (pd.__version__, np.__version__))

tally = {"frames": 0, "native": 0, "differ": 0, "fallback_ok": 0}


def _same_obj(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, float):
        return bool(np.float64(a).view(np.int64) == np.float64(b).view(np.int64))
    try:
        return bool(a == b) or (a is b)
    except Exception:                                   # noqa: BLE001
        return a is b


def frame_difference(a, b):
    """The first way two frames differ, or None."""
    if list(a.columns) != list(b.columns):
        return "columns differ"
    if type(a.columns) is not type(b.columns) or a.columns.dtype != b.columns.dtype:
        return "column index type differs"
    if not a.index.equals(b.index) or type(a.index) is not type(b.index):
        return "index differs"
    for c in a.columns:
        x, y = a[c], b[c]
        if x.dtype != y.dtype:
            return "%s: dtype %s against %s" % (c, x.dtype, y.dtype)
        if x.dtype.kind == "f":
            if not np.array_equal(x.to_numpy().view(np.int64), y.to_numpy().view(np.int64)):
                return "%s: float bits differ" % c
        elif x.dtype.kind in "biu":
            if not np.array_equal(x.to_numpy(), y.to_numpy()):
                return "%s: values differ" % c
        else:
            xv, yv = x.to_numpy(dtype=object), y.to_numpy(dtype=object)
            for i, (p, q) in enumerate(zip(xv.tolist(), yv.tolist())):
                if not _same_obj(p, q):
                    return "%s row %d: %r against %r" % (c, i, p, q)
    return None


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def compare(rows, label, expect_native=True):
    tally["frames"] += 1
    got = calc._ES_CORE.records_columns(rows) if rows else None
    t = time.perf_counter()
    ref = pd.DataFrame(rows)
    t_pd = time.perf_counter() - t
    t = time.perf_counter()
    new = calc._records_frame(rows)
    t_rs = time.perf_counter() - t
    if got is None:
        if expect_native:
            print("DIFFER %s: es_core refused a frame it should build" % label)
            tally["differ"] += 1
            return
        tally["fallback_ok"] += 1
    else:
        tally["native"] += 1
        if not expect_native:
            print("DIFFER %s: es_core built a frame it must refuse" % label)
            tally["differ"] += 1
            return
    why = frame_difference(ref, new)
    if why is None and len(ref) and list(ref.columns) and all(type(c) is str for c in ref.columns):
        with tempfile.TemporaryDirectory() as d:
            pa, pb = os.path.join(d, "a.csv"), os.path.join(d, "b.csv")
            calc.write_stage4_csv(ref, pa)
            calc.write_stage4_csv(new, pb)
            if sha(pa) != sha(pb):
                why = "CSV bytes differ"
    if why is not None:
        tally["differ"] += 1
        print("DIFFER %s: %s" % (label, why))
    else:
        print("  same  %-34s %8d rows x %3d cols  pandas %6.2f s  es_core %6.2f s  (%s)"
              % (label, len(ref), ref.shape[1], t_pd, t_rs,
                 "native" if got is not None else "pandas"))


def synth():
    rng = np.random.default_rng(20261220)
    n = 3000
    bits = rng.integers(0, 2**63, size=n, dtype=np.int64).view(np.float64)
    specials = [0.0, -0.0, float("nan"), float("inf"), -float("inf"), 5e-324, 1e300,
                float(np.int64(0x7FF8000000000001).view(np.float64))]
    rows = []
    for i in range(n):
        f = float(bits[i]) if i % 7 else specials[i % len(specials)]
        rows.append({
            "f_rand": f,
            "f_round": float(i) / 8.0,
            "b": bool(i % 3),
            "i": i - 1500,
            "i_big": 2**62 + i,
            "i_huge": (2**64 + i) if i == 17 else i,         # past int64: object
            "o_str": ("a,b" if i % 5 == 0 else 'q"x' if i % 5 == 1 else "été"),
            "o_mix": [None, float("nan"), "s", 3, 2.5, True][i % 6],
            "o_none": None,
            "o_strnan": "x" if i % 2 else float("nan"),
            "o_intfloat": (i if i % 2 else float(i)),
            "o_boolint": (True if i % 2 else 1),
            "np_f": np.float64(i) if i % 2 else float(i),
        })
    compare(rows, "synth: every column kind")
    compare([dict(r) for r in rows[:1]], "synth: one row")
    sub = [{k: r[k] for k in ("f_round", "b", "i")} for r in rows]
    compare(sub, "synth: float, bool, int only")
    swapped = [dict(r) for r in rows[:50]]
    swapped[10] = dict(reversed(list(swapped[10].items())))
    compare(swapped, "synth: key order differs", expect_native=False)
    missing = [dict(r) for r in rows[:50]]
    del missing[20]["b"]
    compare(missing, "synth: a key missing", expect_native=False)
    extra = [dict(r) for r in rows[:50]]
    extra[30]["late"] = 1.0
    compare(extra, "synth: a key added", expect_native=False)


def from_pickles(paths):
    for p in paths:
        with open(p, "rb") as f:
            rows = pickle.load(f)
        compare(rows, os.path.basename(p))


def pipeline(out_dir, rows, flags):
    seen = []
    real = calc._records_frame

    def wrapped(results):
        seen.append(results)
        return real(results)
    calc._records_frame = wrapped
    import run_pipeline
    sys.argv = ["run_pipeline.py", "--stages", "4", "--rows", rows,
                "--output", out_dir, "--yes"] + list(flags)
    try:
        run_pipeline.main()
    except SystemExit:
        pass
    calc._records_frame = real
    if not seen:
        print("DIFFER pipeline: Stage 4 never built a frame")
        tally["differ"] += 1
        tally["frames"] += 1
        return
    for i, r in enumerate(seen):
        compare(r, "pipeline %s %s" % (" ".join(flags), i))


mode = sys.argv[1] if len(sys.argv) > 1 else ""
if mode == "synth":
    synth()
elif mode == "pickle":
    from_pickles(sys.argv[2:])
elif mode == "pipeline":
    pipeline(sys.argv[2], sys.argv[3], sys.argv[4:])
else:
    raise SystemExit(__doc__)
print("RECORDS_AB frames=%(frames)d native=%(native)d fallback_ok=%(fallback_ok)d differ=%(differ)d" % tally)
if EXPECT:
    print("PLANT %s" % ("caught" if tally["differ"] else "NOT caught"))
    sys.exit(0 if tally["differ"] else 1)
sys.exit(0 if tally["differ"] == 0 and tally["native"] > 0 else 1)
