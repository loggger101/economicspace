# -*- coding: utf-8 -*-
"""verify.py check 8 at every destination, from the pinned price release on disk.

    python campaign/bound_destinations.py [--rows N] [--dest NAME ...] [--cells NAME ...]

`verify.py` checks the combo and rung bounds at the one destination Stage 2
installed, and a bound can be right there and wrong elsewhere: calc 1.49.13's
first draft passed 78,650 cislunar combos and broke at leo and earth_surface,
whose winners reach an electric stage making its own return fuel.  Run this
after any change to `_combo_key_bound`, `_payload_bound` or
`_rung_gross_ceiling`.

Each destination's prices are read in place, from Stage 2's cache of the
pinned release (`asteroid_pipeline/mineral_value/<price_release>/`), by naming
that table as Stage 4's.  Nothing Stages 1-3 installed is written, no stage
runs, and the catalog keeps its one path, so `ECONOMICSPACE_CATALOG_CACHE`
holds one copy of it: the cache is keyed by path, and a folder a destination
would fill a disk.  Serial, a few minutes a destination.

A destination whose market binds no capped sale (earth_surface) cannot test
the rung ceiling; that is printed, and is not a failure of the combo bound.
"""
import argparse
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)
os.chdir(REPO)

import master    # noqa: E402
import verify    # noqa: E402


def price_table(source: str, release: str, dest: str) -> str:
    """`dest`'s table in the cached release, relative to Stage 4's input folder."""
    name = os.path.join("mineral_value", release, "mineral_value_catalog.%s.csv" % dest)
    if not os.path.exists(os.path.join(source, name)):
        raise SystemExit("no %s in %s: run Stage 2 once at this pin" % (name, source))
    return name


def main() -> int:
    """Run check 8 per destination; 0 only if no bound broke and none was blind."""
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--rows", type=int, default=80)
    ap.add_argument("--dest", nargs="+",
                    default=list(sys.modules["modules.calc"].DELIVERY_ARCHITECTURES))
    ap.add_argument("--cells", nargs="+", default=list(verify.CELLS))
    ap.add_argument("--input", default=master.CALC_CONFIG.input_dir,
                    help="the folder Stages 1-3 installed into")
    a = ap.parse_args()
    release = master.MINERAL_CONFIG.price_release
    bad = []
    tables = {d: price_table(a.input, release, d) for d in a.dest}
    with tempfile.TemporaryDirectory() as tmp:
        verify._SCRATCH = tmp
        for dest in a.dest:
            print("\n%s, %d rows" % (dest, a.rows), flush=True)
            verify.DESTINATION = dest
            report = {}
            verify.check_bound(master, a.cells, report, eval_row_cap=a.rows,
                               input_dir=a.input, mineral_catalog_file=tables[dest])
            for cell in a.cells:
                r = report.get(cell)
                broke = r is None or any(
                    r[k] for k in ("key", "cost", "gross", "payload", "flown", "ceiling"))
                blind = r is None or not (r["planted"] and r["planted_flown"])
                if broke or blind:
                    bad.append((dest, cell, "BROKEN" if broke else "BLIND"))
                elif "search" in cell and not r["sales"]:
                    print("  %-13s no capped sale here: the rung ceiling is untested" % cell)
    print("\n" + ("*** " + ", ".join("%s %s %s" % b for b in bad) if bad else
                  "BOUNDS HOLD at %s" % ", ".join(a.dest)))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
