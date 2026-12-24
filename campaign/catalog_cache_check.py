"""Hold `ECONOMICSPACE_CATALOG_CACHE` to what `pd.read_csv` returns (master v1.99.9).

    py campaign/catalog_cache_check.py                    # synthetic catalog, every path
    py campaign/catalog_cache_check.py --catalog PATH     # and the real one, hit against parse

Stage 4 reads the asteroid catalog through `calc._read_catalog_csv`, which,
with the variable set, serves a pickle of the frame `read_csv` parsed.  This
compares the two frames strictly (column order, index, dtype, every float's
bits, every object cell's type and value) and plants what an entry must never
be trusted after:

  * a byte flipped inside the pickle that still unpickles (the record's
    pickle sha256 must refuse it);
  * a record naming another CSV;
  * a pickle cut short, and a pickle with no record (a crash mid-write);
  * the CSV changed after the entry was written (new mtime, new content).

Each refusal must fall back to a parse and report it.  The comparator is fed
a frame one float bit away first, so a clean line means it can see one.
Exit 0 only if every line passed.  Writes only under a temporary directory
(and, with --catalog, under --cache-dir, default a temporary one).
"""
import argparse
import os
import shutil
import struct
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from modules import calc  # noqa: E402

ENV = calc._CATALOG_CACHE_ENV


def frame_diff(a: pd.DataFrame, b: pd.DataFrame) -> str:
    """"" if `a` and `b` are the same frame to the bit, else the first difference."""
    if list(a.columns) != list(b.columns):
        return "columns differ"
    if type(a.index) is not type(b.index) or not a.index.equals(b.index):
        return "index differs"
    for c in a.columns:
        x, y = a[c], b[c]
        if x.dtype != y.dtype:
            return f"{c}: dtype {x.dtype} vs {y.dtype}"
        if isinstance(x.dtype, np.dtype) and x.dtype.kind in "fiub":
            if x.to_numpy().tobytes() != y.to_numpy().tobytes():
                return f"{c}: {x.dtype} bytes differ"
            continue
        for i, (u, v) in enumerate(zip(x.to_numpy(dtype=object).tolist(),
                                       y.to_numpy(dtype=object).tolist())):
            if type(u) is not type(v):
                return f"{c}[{i}]: {type(u).__name__} vs {type(v).__name__}"
            if isinstance(u, float):
                if struct.pack("<d", u) != struct.pack("<d", v):
                    return f"{c}[{i}]: float bits differ"
            elif u != v:
                return f"{c}[{i}]: {u!r} vs {v!r}"
    return ""


def synthetic_csv(path: str, n: int = 3000, seed: int = 7) -> None:
    """A catalog-shaped CSV with the columns that make inference interesting."""
    rng = np.random.default_rng(seed)
    bits = rng.integers(0, 2**63, n, dtype=np.int64).view(np.float64)
    bits = np.where(np.isfinite(bits), bits, 1.5)
    df = pd.DataFrame({
        "designation": [("2018 DT" if i % 7 == 0 else str(1000 + i)) for i in range(n)],
        "number": [(str(i) if i % 5 else "") for i in range(n)],
        "semi_major_axis_au": rng.uniform(0.5, 5.5, n),
        "estimated_mass_kg": bits,
        "tiny": rng.uniform(-1e-300, 1e-300, n),
        "count": rng.integers(-5, 5, n),
        "is_neo": [(None if i % 11 == 0 else bool(i % 3)) for i in range(n)],
        "flag": [bool(i % 2) for i in range(n)],
        "comp_minerals": [("['olivine', 'pyroxene']" if i % 4 else None) for i in range(n)],
        "note": [('a, "quoted" note' if i % 9 == 0 else None) for i in range(n)],
        "phases": [('{"water":0.1,"olivine":0.2}' if i % 3 else None) for i in range(n)],
    })
    df.to_csv(path, index=False, lineterminator="\r\n", float_format=None)


def load(path: str, cache_dir: str):
    """`calc._read_catalog_csv` with the variable set to `cache_dir`."""
    old = os.environ.get(ENV)
    os.environ[ENV] = cache_dir
    try:
        return calc._read_catalog_csv(path)
    finally:
        if old is None:
            os.environ.pop(ENV, None)
        else:
            os.environ[ENV] = old


def entries(cache_dir: str):
    """The cache directory's file names, sorted."""
    return sorted(os.listdir(cache_dir)) if os.path.isdir(cache_dir) else []


class Report:
    """PASS / FAIL lines, and whether any failed."""

    def __init__(self):
        """Nothing has failed yet."""
        self.bad = 0

    def line(self, ok: bool, what: str, detail: str = "") -> None:
        """Print one check."""
        self.bad += not ok
        print(f"  {'PASS' if ok else 'FAIL'}  {what}" + (f"  ({detail})" if detail else ""))


def synthetic(rep: Report, work: str) -> None:
    """Every path on a small catalog."""
    csv = os.path.join(work, "asteroid_catalog.csv")
    cache = os.path.join(work, "cache")
    synthetic_csv(csv)
    ref = pd.read_csv(csv, low_memory=False)

    # the comparator sees one float bit
    bent = ref.copy()
    v = bent["semi_major_axis_au"].to_numpy().copy()
    v[17] = np.nextafter(v[17], np.inf)
    bent["semi_major_axis_au"] = v
    rep.line(frame_diff(ref, bent) != "", "comparator sees one float bit",
             frame_diff(ref, bent))
    obj = ref.copy()
    obj["is_neo"] = obj["is_neo"].astype(object)
    col = obj["is_neo"].to_numpy(dtype=object).copy()
    i = next(k for k, u in enumerate(col) if u is True)
    col[i] = 1
    obj["is_neo"] = pd.Series(col, dtype=object)
    rep.line(frame_diff(ref, obj) != "", "comparator sees True vs 1",
             frame_diff(ref, obj))

    off, how = calc._read_catalog_csv(csv) if ENV not in os.environ else (None, "")
    if off is not None:
        rep.line(how == "" and frame_diff(ref, off) == "", "cache off: read_csv's frame")

    df, how = load(csv, cache)
    rep.line("saved" in how and frame_diff(ref, df) == "", "miss: parsed and saved", how)
    names = entries(cache)
    rep.line(len(names) == 2 and any(n.endswith(".pkl") for n in names)
             and any(n.endswith(".sha256") for n in names), "one entry written", ", ".join(names))
    df, how = load(csv, cache)
    rep.line("parsed copy" in how and frame_diff(ref, df) == "", "hit: the same frame", how)

    stem = os.path.join(cache, next(n for n in names if n.endswith(".pkl"))[:-4])
    pkl, rec = stem + ".pkl", stem + ".sha256"

    # a byte inside a float buffer: still unpickles, must be refused
    good = open(pkl, "rb").read()
    needle = ref["semi_major_axis_au"].to_numpy().tobytes()[:16]
    at = good.find(needle)
    rep.line(at > 0, "plant: located a float buffer in the pickle")
    if at > 0:
        b = bytearray(good)
        b[at] ^= 0x01
        open(pkl, "wb").write(bytes(b))
        import pickle
        still = pickle.loads(bytes(b))
        rep.line(isinstance(still, pd.DataFrame) and frame_diff(ref, still) != "",
                 "plant: the flipped pickle still unpickles, to a different frame")
        df, how = load(csv, cache)
        rep.line("saved" in how and frame_diff(ref, df) == "",
                 "flipped pickle refused, parsed again", how)

    # a record naming another CSV
    lines = open(rec, encoding="ascii").read().split()
    lines[1] = "0" * 64
    open(rec, "w", encoding="ascii", newline="\n").write(
        "csv %s\npkl %s\n" % (lines[1], lines[3]))
    df, how = load(csv, cache)
    rep.line("saved" in how and frame_diff(ref, df) == "", "record for another CSV refused", how)

    # a pickle cut short
    good = open(pkl, "rb").read()
    open(pkl, "wb").write(good[: len(good) // 2])
    df, how = load(csv, cache)
    rep.line("saved" in how and frame_diff(ref, df) == "", "truncated pickle refused", how)

    # trailing bytes after the pickle
    good = open(pkl, "rb").read()
    open(pkl, "wb").write(good + b"\x00")
    df, how = load(csv, cache)
    rep.line("saved" in how and frame_diff(ref, df) == "", "pickle with trailing bytes refused", how)

    # a pickle with no record (a crash between the two writes)
    os.remove(rec)
    df, how = load(csv, cache)
    rep.line("saved" in how and frame_diff(ref, df) == "", "pickle without a record refused", how)
    df, how = load(csv, cache)
    rep.line("parsed copy" in how, "and the rewritten entry is a hit", how)

    # the CSV changes: new content, new mtime
    synthetic_csv(csv, seed=8)
    st = os.stat(csv)
    os.utime(csv, ns=(st.st_atime_ns, st.st_mtime_ns + 10**9))
    ref2 = pd.read_csv(csv, low_memory=False)
    rep.line(frame_diff(ref, ref2) != "", "plant: the new CSV parses to a different frame")
    df, how = load(csv, cache)
    rep.line("saved" in how and frame_diff(ref2, df) == "", "changed CSV: parsed again", how)
    rep.line(len(entries(cache)) == 2, "the old entry was deleted", ", ".join(entries(cache)))
    df, how = load(csv, cache)
    rep.line("parsed copy" in how and frame_diff(ref2, df) == "", "hit on the new CSV", how)

    # same mtime and size, different bytes: the stat key cannot see it, the hash can
    raw = bytearray(open(csv, "rb").read())
    k = raw.index(b"\r\n") + 2           # first data row
    j = raw.index(b".", k)               # a digit after a decimal point
    raw[j + 1] = ord("1") if raw[j + 1] != ord("1") else ord("2")
    st = os.stat(csv)
    open(csv, "wb").write(bytes(raw))
    os.utime(csv, ns=(st.st_atime_ns, st.st_mtime_ns))
    rep.line(os.stat(csv).st_size == st.st_size and os.stat(csv).st_mtime_ns == st.st_mtime_ns,
             "plant: CSV edited in place, same size and mtime")
    ref3 = pd.read_csv(csv, low_memory=False)
    df, how = load(csv, cache)
    rep.line("saved" in how and frame_diff(ref3, df) == "", "in-place edit refused by the hash", how)

    # a second catalog of the same name in another folder keeps its own entry
    other_dir = os.path.join(work, "other")
    os.makedirs(other_dir)
    csv2 = os.path.join(other_dir, "asteroid_catalog.csv")
    synthetic_csv(csv2, seed=9)
    ref4 = pd.read_csv(csv2, low_memory=False)
    df, how = load(csv2, cache)
    rep.line("saved" in how and frame_diff(ref4, df) == "", "same name, other folder: parsed and saved", how)
    rep.line(len(entries(cache)) == 4, "both folders' entries kept", f"{len(entries(cache))} files")
    df, how = load(csv, cache)
    rep.line("parsed copy" in how and frame_diff(ref3, df) == "", "first folder still a hit", how)
    df, how = load(csv2, cache)
    rep.line("parsed copy" in how and frame_diff(ref4, df) == "", "second folder a hit", how)


def real(rep: Report, path: str, cache: str) -> None:
    """The real catalog: a hit is the frame read_csv returns."""
    import time
    t = time.perf_counter()
    ref = pd.read_csv(path, low_memory=False)
    t_parse = time.perf_counter() - t
    print(f"  read_csv {t_parse:.1f} s, {len(ref):,} rows x {ref.shape[1]} columns")
    t = time.perf_counter()
    df, how = load(path, cache)
    t1 = time.perf_counter() - t
    rep.line(frame_diff(ref, df) == "", f"first load ({t1:.1f} s)", how)
    t = time.perf_counter()
    df, how = load(path, cache)
    t2 = time.perf_counter() - t
    d = frame_diff(ref, df)
    rep.line("parsed copy" in how and d == "", f"hit ({t2:.1f} s): the same frame", d or how)


def main() -> int:
    """Run the synthetic checks, and the real catalog if asked."""
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--catalog", help="also hold the real catalog's hit to its parse")
    ap.add_argument("--cache-dir", help="cache directory for --catalog "
                    "(default: a temporary one, removed after)")
    a = ap.parse_args()
    rep = Report()
    print(f"catalog cache check: pandas {pd.__version__}, numpy {np.__version__}, "
          f"Python {sys.version.split()[0]}")
    work = tempfile.mkdtemp(prefix="catalog_cache_")
    try:
        synthetic(rep, work)
        if a.catalog:
            real(rep, a.catalog, a.cache_dir or os.path.join(work, "real"))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print(f"CATALOG_CACHE {'OK' if rep.bad == 0 else 'FAILED'}: {rep.bad} failing line(s)")
    return 1 if rep.bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
