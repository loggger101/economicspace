# -*- coding: utf-8 -*-
"""End-to-end A/B of the key-only search (calc 1.49.1): the catalog's bytes.

    python rust/es_core/keyonly_e2e.py OUT_DIR ROWS [run_pipeline flags...]

OUT_DIR must already hold Stage 1-3 outputs (it is written to).  Runs Stage 4
three times in this process, one worker (so the switch reaches the search):
`calc._KEY_ONLY_SEARCH` off, on, off.  All three profitability_catalog.csv
files must be byte-identical; the two "off" runs show the output is
deterministic, so a difference is the switch's.  The mode (Python or Rust) is
whatever ECONOMICSPACE_RUST resolves to.  Exit 0 only if the bytes match.
"""
import hashlib
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, REPO)
os.chdir(REPO)
import modules.calc as calc   # noqa: E402
import run_pipeline           # noqa: E402

out_dir, rows, flags = sys.argv[1], sys.argv[2], sys.argv[3:]
src = os.path.join(out_dir, "profitability_catalog.csv")
results = []
for key_only in (False, True, False):
    calc._KEY_ONLY_SEARCH = key_only
    if os.path.exists(src):
        os.remove(src)
    sys.argv = ["run_pipeline.py", "--stages", "4", "--rows", rows,
                "--workers", "1", "--output", out_dir] + flags
    t0 = time.perf_counter()
    try:
        run_pipeline.main()
    except SystemExit as e:
        if e.code not in (0, None):
            raise SystemExit("run failed (key_only=%s): %r" % (key_only, e.code))
    dt = time.perf_counter() - t0
    if not os.path.exists(src) or os.path.getsize(src) == 0:
        raise SystemExit("no catalog written (key_only=%s)" % key_only)
    dst = os.path.join(out_dir, "keyonly_e2e_%s_%d.csv" % (
        "key" if key_only else "full", int(t0)))
    shutil.copyfile(src, dst)
    with open(dst, "rb") as fh:
        results.append((key_only, dt, hashlib.sha256(fh.read()).hexdigest(), dst))
calc._KEY_ONLY_SEARCH = True
print()
for key_only, dt, digest, dst in results:
    print("KEYONLY_E2E  %-9s %8.1f s  %s  %s" % (
        "key-only" if key_only else "full", dt, digest[:16], os.path.basename(dst)))
same = len({r[2] for r in results}) == 1
print("KEYONLY_E2E  %s (mode=%s)" % ("IDENTICAL" if same else "DIFFER",
                                     os.environ.get("ECONOMICSPACE_RUST")))
sys.exit(0 if same else 1)
