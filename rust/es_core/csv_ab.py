# -*- coding: utf-8 -*-
"""Stage 4's CSV written by es_core (master v1.99.8) against pandas, byte for byte.

    python rust/es_core/csv_ab.py [--expect-defect] synth
    python rust/es_core/csv_ab.py [--expect-defect] archive CSV_OR_GZ [...]
    python rust/es_core/csv_ab.py [--expect-defect] pipeline OUT_DIR ROWS [run_pipeline flags...]

`calc.write_stage4_csv` writes with `es_core.write_csv` where it can and with
`df.to_csv(index=False, lineterminator="\\r\\n")` otherwise; the file's text is
the contract, so the evidence is the two writers' bytes on the same frame.

  synth     frames built to reach every branch: floats from every decade and
            random bit patterns (NaN, +/-inf, -0.0, subnormals), ints at the
            int64 limits, bools, and object columns mixing str (with commas,
            quotes, CR, LF and non-ASCII), float, int, bool, None and NaN.
  archive   each archived Stage 4 CSV read back with pandas and written both
            ways, timed (the frame's dtypes are read_csv's, not the pipeline's).
  pipeline  Stage 4 run through run_pipeline.main() on ROWS rows; the frame
            the pipeline writes is also written with pandas, beside it.

Every frame must be written by es_core (a frame pandas wrote compares nothing)
and come out byte-identical.  `--expect-defect` (a `planted_csv_defect` build,
whose integral floats lose their `.0`) exits 0 only if some frame differs.
"""
import hashlib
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
if not hasattr(calc._ES_CORE, "write_csv"):
    raise SystemExit("this es_core has no write_csv")

SCRATCH = os.path.join(REPO, ".verify", "csv_ab")
os.makedirs(SCRATCH, exist_ok=True)
tally = {"frames": 0, "native": 0, "differ": 0, "rows": 0, "t_pandas": 0.0, "t_native": 0.0}


def sha(path):
    """sha256 of a file."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def first_difference(a, b):
    """(byte offset, the line around it in each file) of the first difference."""
    with open(a, "rb") as fa, open(b, "rb") as fb:
        x, y = fa.read(), fb.read()
    i = next((k for k in range(min(len(x), len(y))) if x[k] != y[k]), min(len(x), len(y)))
    lo = x.rfind(b"\n", 0, i) + 1
    return i, x[lo:x.find(b"\n", i)][:160], y[lo:y.find(b"\n", i)][:160]


def compare(df, native_path, label):
    """Write `df` with pandas beside `native_path` (already written) and compare."""
    pandas_path = native_path + ".pandas.csv"
    t0 = time.perf_counter()
    df.to_csv(pandas_path, index=False, lineterminator="\r\n")
    tally["t_pandas"] += time.perf_counter() - t0
    same = sha(native_path) == sha(pandas_path)
    tally["frames"] += 1
    tally["rows"] += len(df)
    if not same:
        tally["differ"] += 1
        if tally["differ"] <= 3:
            i, x, y = first_difference(pandas_path, native_path)
            print("DIFFER %s at byte %d\n  pandas %r\n  native %r" % (label, i, x, y))
    os.remove(pandas_path)
    return same


def write_both(df, label):
    """es_core (through calc) and pandas on one frame."""
    # one name per process: two harnesses sharing a scratch file compare each
    # other's bytes (it happened while this harness was being written)
    path = os.path.join(SCRATCH, "frame.%d.csv" % os.getpid())
    t0 = time.perf_counter()
    who = calc.write_stage4_csv(df, path)
    tally["t_native"] += time.perf_counter() - t0
    if who == "es_core":
        tally["native"] += 1
    compare(df, path, label)
    os.remove(path)


def synth():
    """Frames that reach every branch of the writer."""
    rng = np.random.default_rng(20261219)
    n = 200_000
    bits = rng.integers(0, 2**64, size=n, dtype=np.uint64).view(np.float64)
    decades = rng.uniform(1, 10, size=n) * 10.0 ** rng.uniform(-30, 30, size=n)
    special = np.array([0.0, -0.0, np.nan, np.inf, -np.inf, 5e-324, -5e-324, 1e16,
                        9999999999999998.0, 1e-4, 1e-5, 0.1, 1.0, 3.0, 1.7976931348623157e308])
    special = np.resize(special, n)
    ints = rng.integers(-2**63, 2**63 - 1, size=n, dtype=np.int64)
    ints[:4] = [0, -1, 2**63 - 1, -2**63]
    words = ["", "plain", "has,comma", 'has "quote"', "line\nfeed", "car\rret", "crlf\r\n",
             "été → Δv", " lead", "trail ", "'single'", '"', ","]
    pool = words + [1.5, -0.0, 2.0, 1e16, 1e-5, 7, -3, True, False, None, float("nan"), 0]
    obj = [pool[k] for k in rng.integers(0, len(pool), size=n)]
    df = pd.DataFrame({
        "bits": bits, "decades": decades, "special": special,
        "rounded": np.round(rng.uniform(-1e7, 1e7, size=n), 2),
        "integral": np.floor(rng.uniform(-1e6, 1e6, size=n)),
        "ints": ints, "flags": rng.integers(0, 2, size=n).astype(bool),
        "mixed": pd.Series(obj, dtype=object),
        "names": pd.Series([words[k] for k in rng.integers(0, len(words), size=n)], dtype=object),
        "maybe": pd.Series([None if k % 3 == 0 else "v%d" % k for k in range(n)], dtype=object),
        "col,with \"quote\"": np.arange(n, dtype=np.float64) / 7.0,
    })
    write_both(df, "synth (11 columns)")
    for k in (1, 2, 3, 7, 65_535, 65_536, 65_537):
        write_both(df.head(k), "synth head(%d)" % k)
    # built the way the pipeline builds its frame, from a list of dicts, so
    # the dtypes are inferred (pandas 3 makes the text columns `str`)
    records = df[["names", "maybe", "integral", "flags", "ints"]].head(50_000).to_dict("records")
    built = pd.DataFrame(records)
    print("synth from records: dtypes %s" % sorted({str(t) for t in built.dtypes}))
    write_both(built, "synth from records")


def archive(paths):
    """Archived cells read back and written both ways."""
    for p in paths:
        df = pd.read_csv(p, dtype={"designation": str}, low_memory=False)
        write_both(df, os.path.basename(p))


def pipeline(out_dir, rows, flags):
    """Stage 4 through run_pipeline; the frame it writes is compared with pandas'."""
    orig = calc.write_stage4_csv

    def wrapped(df, out_path):
        t0 = time.perf_counter()
        who = orig(df, out_path)
        tally["t_native"] += time.perf_counter() - t0
        if who == "es_core":
            tally["native"] += 1
        compare(df, out_path, "pipeline %s" % " ".join(flags))
        return who

    calc.write_stage4_csv = wrapped
    import run_pipeline       # noqa: PLC0415
    sys.argv = ["run_pipeline.py", "--stages", "4", "--rows", rows,
                "--output", out_dir, "--yes"] + flags
    try:
        run_pipeline.main()
    except SystemExit:
        pass


mode = sys.argv[1] if len(sys.argv) > 1 else ""
if mode == "synth":
    synth()
elif mode == "archive":
    archive(sys.argv[2:])
elif mode == "pipeline":
    pipeline(sys.argv[2], sys.argv[3], sys.argv[4:])
else:
    raise SystemExit(__doc__)
print()
print("CSV_AB %(frames)d frames (%(rows)d rows), %(native)d written by es_core, %(differ)d differing" % tally)
print("       pandas %.2f s, es_core %.2f s" % (tally["t_pandas"], tally["t_native"]))
if EXPECT:
    print("PLANT", "CAUGHT" if tally["differ"] else "MISSED")
    sys.exit(0 if tally["differ"] else 1)
sys.exit(0 if tally["differ"] == 0 and tally["native"] == tally["frames"] > 0 else 1)
