# -*- coding: utf-8 -*-
"""The combo loop in Rust (calc 1.49.8, L2 of COMBO_LOOP.md): its shadow and timing.

    python rust/es_core/loop_ab.py [--expect-defect] [--bodies A,B,...] OUT_DIR ROWS [run_pipeline flags...]

Rust mode, in-process, one worker (OUT_DIR must hold Stage 1-3 outputs and is
written to).  Every body is evaluated twice, with the native loop
(`_NATIVE_LOOP = True`) and with the Python loop, alternating which goes
first; the two results must be the same, compared by `repr` (every float
round-trips).  A body that returns before the loop (no usable mass, no
value) never reaches it in either arm.  The saving is the summed difference of the paired calls, as a
share of the Python arm.  `--expect-defect` (a `planted_loop_skip` build,
whose native loop never flies a body's first Delta-v option, or a
`planted_prep_defect` one, whose handles launch a combo at a price one ulp off,
or a `planted_link_defect` one, whose winner loses its `volume_fits` mark)
exits 0 only if some result differs, or some native winner's full evaluation
differs from its key (`_check_winner`, which raises in a real run).  A run in which the native loop answered no body fails:
it compared nothing.

`--bodies` compares those designations and no others: a path a stride almost
never meets needs its bodies named (`volume_fits` is marked by a repair on 18
of 803,331 beneficiated cislunar winners, calc 1.49.16).
"""
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, REPO)
os.chdir(REPO)
EXPECT = "--expect-defect" in sys.argv
sys.argv = [a for a in sys.argv if a != "--expect-defect"]
BODIES = None
if "--bodies" in sys.argv:
    _at = sys.argv.index("--bodies")
    BODIES = sys.argv[_at + 1].split(",")
    del sys.argv[_at:_at + 2]
if EXPECT:
    # calc refuses a planted es_core at import; attach it below instead
    os.environ["ECONOMICSPACE_RUST"] = "0"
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

if BODIES:
    _load = calc.load_all_catalogs

    def only_bodies(config):
        """The catalogs, with the named bodies alone in the first."""
        out = _load(config)
        a = out["asteroids"]
        out["asteroids"] = a[a["designation"].astype(str).isin(BODIES)]
        if len(out["asteroids"]) != len(BODIES):
            raise SystemExit("LOOP_AB found %d of the %d bodies named"
                             % (len(out["asteroids"]), len(BODIES)))
        return out

    calc.load_all_catalogs = only_bodies

ORIG = calc.evaluate_asteroid
NATIVE = calc._native_loop
n = {"bodies": 0, "native": 0, "differ": 0}
d = []
used = [0]


def counted(*a, **kw):
    used[0] += 1
    return NATIVE(*a, **kw)


calc._native_loop = counted
if EXPECT:
    calc._KEY_ONLY_RAISE = False    # counted below instead of raised


def both(*a, **kw):
    """Both arms, alternating order; returns the Python arm's answer."""
    arms = [True, False] if n["bodies"] % 2 == 0 else [False, True]
    out, t = {}, {}
    bad = calc._KEY_ONLY_STATS["winner_mismatch"]
    for arm in arms:
        calc._NATIVE_LOOP = arm
        before = used[0]
        t0 = time.perf_counter()
        out[arm] = ORIG(*a, **kw)
        t[arm] = time.perf_counter() - t0
        if arm and used[0] > before:
            n["native"] += 1
    calc._NATIVE_LOOP = True
    n["bodies"] += 1
    if (repr(out[True]) != repr(out[False])
            or calc._KEY_ONLY_STATS["winner_mismatch"] > bad):
        n["differ"] += 1
        if n["differ"] <= 3:
            pick = lambda r: None if r is None else {k: r.get(k) for k in (
                "designation", "vehicle", "propellant", "rendezvous_apsis",
                "profit_usd", "total_cost_usd")}
            print("DIFFER native %r python %r" % (pick(out[True]), pick(out[False])))
    d.append((t[False], t[True]))
    return out[False]


calc.evaluate_asteroid = both
import run_pipeline           # noqa: E402
out_dir, rows, flags = sys.argv[1], sys.argv[2], sys.argv[3:]
sys.argv = ["run_pipeline.py", "--stages", "4", "--rows", rows,
            "--workers", "1", "--output", out_dir] + flags
try:
    run_pipeline.main()
except SystemExit:
    pass
diff = [x[0] - x[1] for x in d]
k = len(diff)
mean = sum(diff) / max(1, k)
sd = math.sqrt(sum((x - mean) ** 2 for x in diff) / max(1, k - 1))
py = sum(x[0] for x in d)
print()
print("LOOP_AB %(bodies)d bodies, %(native)d through the native loop, %(differ)d differing" % n)
print("        native loop saves %.2f%% +/- %.2f%% of evaluate_asteroid (%.2f s -> %.2f s)"
      % (100 * sum(diff) / max(py, 1e-12), 100 * sd * math.sqrt(k) / max(py, 1e-12),
         py, sum(x[1] for x in d)))
if EXPECT:
    print("PLANT", "CAUGHT" if n["differ"] else "MISSED")
    sys.exit(0 if n["differ"] else 1)
sys.exit(0 if n["differ"] == 0 and n["native"] > 0 else 1)
