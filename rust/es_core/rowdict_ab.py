# -*- coding: utf-8 -*-
"""Stage 4's row dicts against pandas' own (calc 1.49.16).

    python rust/es_core/rowdict_ab.py [--expect-defect] OUT_DIR ROWS [run_pipeline flags...]

`calc._iter_row_dicts` must yield what `DataFrame.to_dict("records")` yields:
the same keys in the same order, every cell the same type, every float the
same bits.  Compared on ROWS catalog rows (a stride; 0 for all) as Stage 4's
loader reads them from OUT_DIR, which is not written to.  Run it under both
pandas 2 and 3: text is `object` in one and `str` in the other.
`--expect-defect` leaves the unboxing of one column out and exits 0 only if
that is caught.
"""
import os
import struct
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, REPO)
os.chdir(REPO)
EXPECT = "--expect-defect" in sys.argv
sys.argv = [a for a in sys.argv if a != "--expect-defect"]
import numpy as np            # noqa: E402
import pandas as pd           # noqa: E402
import modules.calc as calc   # noqa: E402
import run_pipeline           # noqa: E402

out_dir, rows, flags = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
got = {}


class Loaded(Exception):
    """Raised once the catalog is in hand, so nothing is evaluated or written."""


def _take(catalogs, _config):
    """Stands in for `candidate_combos`, the first call after the load."""
    got["asteroids"] = catalogs["asteroids"]
    raise Loaded


calc.candidate_combos = _take
sys.argv = ["run_pipeline.py", "--stages", "4", "--rows", "0", "--workers",
            "1", "--yes", "--output", out_dir] + flags
try:
    run_pipeline.main()
except (Loaded, SystemExit):
    pass
if "asteroids" not in got:
    raise SystemExit("ROWDICT_AB the catalog was never loaded; nothing compared")
df = got["asteroids"]
if rows:
    df = df.iloc[np.unique(np.linspace(0, len(df) - 1, rows).astype(int))]
if EXPECT:
    cells_of = calc._native_cells
    calc._native_cells = lambda col: (
        list(col.to_numpy()) if col.name == "estimated_mass_kg" else cells_of(col))


def same(a, b):
    """The same type and, for a float, the same bits."""
    if type(a) is not type(b):
        return False
    if type(a) is float:
        return struct.pack("d", a) == struct.pack("d", b)
    if type(a) in (list, tuple):
        return len(a) == len(b) and all(map(same, a, b))
    return a == b


differ = cells = 0
t_pd = t_calc = 0.0
for i in range(0, len(df), calc._ROW_DICT_BLOCK):
    part = df.iloc[i:i + calc._ROW_DICT_BLOCK]
    t0 = time.perf_counter()
    want = part.to_dict("records")
    t1 = time.perf_counter()
    have = list(calc._iter_row_dicts(part))
    t2 = time.perf_counter()
    t_pd += t1 - t0
    t_calc += t2 - t1
    if len(want) != len(have):
        raise SystemExit(f"ROWDICT_AB {len(want)} rows against {len(have)}")
    for w, h in zip(want, have):
        cells += len(w)
        differ += (list(w) != list(h)
                   or not all(map(same, w.values(), h.values())))
print(f"ROWDICT_AB {len(df)} rows, {cells} cells, {differ} differing "
      f"(pandas {pd.__version__})")
print(f"        {1e6 * t_pd / len(df):.1f} us a row in to_dict, "
      f"{1e6 * t_calc / len(df):.1f} now")
if not cells:
    raise SystemExit("ROWDICT_AB compared nothing")
raise SystemExit((0 if differ else 1) if EXPECT else (1 if differ else 0))
