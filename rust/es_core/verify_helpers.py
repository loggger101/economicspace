# -*- coding: utf-8 -*-
"""M3e's replay: es_core's ported programme helpers (`src/helpers.rs`) held
to calc.py's own, bit for bit.

    python rust/es_core/verify_helpers.py --grid [--expect-defect]
    python rust/es_core/verify_helpers.py --live OUT_DIR ROWS [--expect-defect] [--set F=V ...] [run_pipeline flags...]

--grid sweeps each helper over a synthetic grid that includes the edges
where Python raises (an overflowing `**`, a zero divisor) or answers early.
--live runs Stage 4 in-process (Python mode, one worker; OUT_DIR holds
Stage 1-3 outputs) with calc's helpers wrapped, records every call the run
made, and replays each one natively.

Per call there are three outcomes:
  * SAME: both answered, the same bits (and Python's int where it gave one);
  * REFUSED: Python answered and the port refused (None).  Allowed: the
    ladder then asks Python, so a refusal costs time and never a number;
    counted, so a refusal that fires on every call shows up;
  * DIFFER: anything else, including a native answer where Python raised.
The verdict fails on any DIFFER, and on a run that compared nothing.
--expect-defect inverts it for the plant (`planted_helper_defect`, one ulp of
every learning-curve factor): it passes only if the learning curve DIFFERs.
"""
import math
import os
import random
import sys
import time
import types

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, REPO)
os.chdir(REPO)
os.environ["ECONOMICSPACE_RUST"] = "0"
import es_core                 # noqa: E402
import modules.calc as calc    # noqa: E402

NAMES = ("learning", "calendar", "mining", "ladder", "refine", "options", "ceiling")


def same(a, b):
    if type(a) is float or type(b) is float:
        return type(a) is float and type(b) is float and a.hex() == b.hex()
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is type(b) and a == b
    if type(a) is int or type(b) is int:
        return type(a) is int and type(b) is int and a == b
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return type(a) is type(b) and len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    return False


class Tally:
    def __init__(self):
        self.n = {k: [0, 0, 0] for k in NAMES}     # same, refused, differ
        self.first = {}

    def add(self, name, py_fn, rs_fn, args):
        try:
            want = py_fn()
            raised = None
        except (OverflowError, ZeroDivisionError, ValueError, IndexError) as e:
            want, raised = None, type(e).__name__
        got = rs_fn()
        if raised is not None:
            k = 0 if got is None else 2
        elif got is None:
            k = 1
        else:
            k = 0 if same(want, got) else 2
        self.n[name][k] += 1
        if k == 2 and name not in self.first:
            self.first[name] = (args, raised or want, got)

    def report(self, tag, expect_defect):
        total = 0
        for k in NAMES:
            s, r, d = self.n[k]
            total += s + r + d
            print("%s %-9s same %8d  refused %6d  differ %6d" % (tag, k, s, r, d))
        for k, (args, want, got) in self.first.items():
            print("FIRST   %s%r: python %r, rust %r" % (k, args, want, got))
        differ = sum(v[2] for v in self.n.values())
        if expect_defect:
            caught = self.n["learning"][2] > 0
            print("PLANT   %s" % ("CAUGHT (learning curve differs)" if caught else "NOT CAUGHT"))
            return 0 if caught else 1
        if total == 0:
            print("VERDICT NOT VERIFIED: nothing compared")
            return 1
        print("VERDICT %s: %d calls, %d differ" % ("PASS" if differ == 0 else "FAIL", total, differ))
        return 0 if differ == 0 else 1


def rs_ceiling(gross, m, terms, mix, phases, reshape):
    return es_core.helper_rung_gross_ceiling(
        gross, m, [tuple(t) for t in terms], list(mix.items()),
        [(n, p) for n, _f, p in phases], reshape, calc._BOUND_REL)


def rs_options(rig_trips, cfg, mode):
    return es_core.helper_programme_options(
        rig_trips[0] if rig_trips is not None else None,
        int(cfg.nre_amortization_missions), bool(cfg.model_programme_calendar),
        bool(cfg.optimise_programme_scale), int(cfg.max_fleet_ships),
        int(cfg.programme_search_steps), (mode or calc._market_mode(cfg)) == "single_mission")


def grid(expect_defect):
    t = Tally()
    nan, inf = float("nan"), float("inf")
    rates = [round(0.5 + 0.01 * i, 2) for i in range(50)] + [0.85, 0.9, 0.95, 0.999999, 1.0, 0.0, -0.2, 1.2, 1e-300, nan, inf]
    for n in list(range(0, 301)) + [500, 750, 1000, 2000, 5000]:
        for r in rates:
            t.add("learning", lambda: calc.learning_curve_factor(n, r),
                  lambda: es_core.helper_learning_curve(n, r), (n, r))
    for m in list(range(0, 121)) + [200, 500, 1000, 5000]:
        for c in (0.0, -1.0, 0.1, 0.25, 0.5, 1.0, 1.2976, 2.1354, 3.3, 7.9, 15.0, 50.0, nan, inf):
            for w in (0.0, -0.1, 0.01, 0.05, 0.08, 0.1, 0.12, 0.2, 0.5, 1.0, 5.0, nan):
                t.add("calendar", lambda: calc.programme_calendar_multipliers(m, c, w),
                      lambda: es_core.helper_calendar(m, c, w), (m, c, w))
    for n in list(range(0, 61)) + [100, 200, 500]:
        for f in (1, 2, 3, 5, 8, 13, 40):
            for pf in (0.5, 0.7, 0.9, 0.95, 1.0, 1.2, -0.1):
                for a in (0.0, 0.1, 0.3, 0.5, 1.0, 2.5, -0.2, inf):
                    for pm in (0.9, 0.97, 0.99, 1.0):
                        t.add("mining", lambda: calc.mining_success_probability(n, pf, a, pm, f),
                              lambda: es_core.helper_mining_reliability(n, pf, a, pm, f), (n, pf, a, pm, f))
    ladders = []
    for lo in range(0, 31):
        for span in (0, 1, 2, 5, 10, 30, 100, 300, 1000, 5000):
            for steps in range(0, 26):
                hi = lo + span
                t.add("ladder", lambda: calc.fleet_search_ladder(lo, hi, steps),
                      lambda: es_core.helper_fleet_search_ladder(lo, hi, steps), (lo, hi, steps))
                lad = calc.fleet_search_ladder(lo, hi, steps)
                if steps % 5 == 0:
                    ladders.append(lad)
    for lad in ladders:
        for fb in set(lad) | {lad[0] - 1, lad[-1] + 1, (lad[0] + lad[-1]) // 2}:
            t.add("refine", lambda: calc.fleet_refinement(fb, lad, lad[0], lad[-1]),
                  lambda: es_core.helper_fleet_refinement(fb, lad, lad[0], lad[-1]), (fb, lad))
    for trips in [None, 0] + list(range(1, 13)) + [20, 40]:
        for nre in (0, 1, 2, 3, 5, 10, 20, 50):
            for cal in (False, True):
                for opt in (False, True):
                    for mf in (1, 5, 20, 100):
                        for steps in (2, 6, 12):
                            for single in (False, True):
                                cfg = types.SimpleNamespace(
                                    nre_amortization_missions=nre, model_programme_calendar=cal,
                                    optimise_programme_scale=opt, max_fleet_ships=mf,
                                    programme_search_steps=steps)
                                mode = "single_mission" if single else "capacity_cap"
                                rt = None if trips is None else (trips, 1, None)
                                t.add("options", lambda: calc.programme_options(rt, cfg, mode),
                                      lambda: rs_options(rt, cfg, mode), (trips, nre, cal, opt, mf, steps, single))
    rng = random.Random(20261210)
    names = ["ice", "metal", "pgm", "silicate", "organics", "water"]
    for case in range(20000):
        k = rng.randrange(0, 7)
        phases = [(rng.choice(names), rng.random(), rng.choice([-1.0, 1.0]) * rng.random() * 10 ** rng.randrange(-2, 6)) for _ in range(k)]
        if phases and rng.random() < 0.3:
            phases.append((phases[0][0], 0.1, rng.uniform(-50, 50)))
        mix = {rng.choice(names): rng.random() * 1e4 for _ in range(rng.randrange(0, 5))}
        terms = [(rng.random() * 1e5, rng.choice([-1.0, 1.0, 0.0]) * rng.random() * 1e4, rng.random() * 1e7, rng.choice(names)) for _ in range(rng.randrange(0, 6))]
        gross, m = rng.uniform(-1e8, 1e9), rng.random() * 1e5
        reshape = rng.random() < 0.5
        t.add("ceiling", lambda: calc._rung_gross_ceiling(gross, m, terms, mix, phases, reshape),
              lambda: rs_ceiling(gross, m, terms, mix, phases, reshape), (case,))
    return t.report("GRID   ", expect_defect)


def live(argv, expect_defect):
    out_dir, rows = argv[0], argv[1]
    rest = argv[2:]
    import ast
    while rest and rest[0] == "--set":
        field, _, value = rest[1].partition("=")
        setattr(calc.CONFIG, field, ast.literal_eval(value))
        print("SET     %s = %r" % (field, getattr(calc.CONFIG, field)))
        rest = rest[2:]
    calls = {k: [] for k in NAMES}
    seen = set()

    def wrap(name, fn, key):
        def w(*a, **kw):
            r = fn(*a, **kw)
            try:
                k = (name,) + key(*a, **kw)
                if k in seen:
                    return r
                seen.add(k)
            except TypeError:
                pass
            calls[name].append((a, kw))
            return r
        return w

    fr = lambda *a, **kw: tuple(repr(x) for x in a)
    calc.learning_curve_factor = wrap("learning", calc.learning_curve_factor, fr)
    calc.programme_calendar_multipliers = wrap("calendar", calc.programme_calendar_multipliers, fr)
    calc.mining_success_probability = wrap("mining", calc.mining_success_probability, fr)
    calc.fleet_search_ladder = wrap("ladder", calc.fleet_search_ladder, fr)
    calc.fleet_refinement = wrap("refine", calc.fleet_refinement, lambda f, lad, a, b: (f, tuple(lad), a, b))
    orig_opts = calc.programme_options
    calc.programme_options = wrap("options", orig_opts, lambda rt, cfg, mode=None: (
        rt[0] if rt else None, cfg.nre_amortization_missions, cfg.model_programme_calendar,
        cfg.optimise_programme_scale, cfg.max_fleet_ships, cfg.programme_search_steps, mode))
    calc._rung_gross_ceiling = wrap("ceiling", calc._rung_gross_ceiling, lambda *a: (len(calls["ceiling"]),))
    import run_pipeline
    sys.argv = ["run_pipeline.py", "--stages", "4", "--rows", rows,
                "--workers", "1", "--output", out_dir] + rest
    t0 = time.perf_counter()
    try:
        run_pipeline.main()
    except SystemExit:
        pass
    print("RAN     %.1f s; calls recorded: %s" % (
        time.perf_counter() - t0, ", ".join("%s %d" % (k, len(v)) for k, v in calls.items())))
    import copy
    t = Tally()
    for a, _kw in calls["learning"]:
        t.add("learning", lambda: _orig["learning"](*a), lambda: es_core.helper_learning_curve(int(a[0]), float(a[1])), a)
    for a, _kw in calls["calendar"]:
        t.add("calendar", lambda: _orig["calendar"](*a), lambda: es_core.helper_calendar(int(a[0]), float(a[1]), float(a[2])), a)
    for a, _kw in calls["mining"]:
        t.add("mining", lambda: _orig["mining"](*a), lambda: es_core.helper_mining_reliability(
            int(a[0]), float(a[1]), float(a[2]), float(a[3]), int(a[4]) if len(a) > 4 else 1), a)
    for a, _kw in calls["ladder"]:
        t.add("ladder", lambda: _orig["ladder"](*a), lambda: es_core.helper_fleet_search_ladder(*(int(x) for x in a)), a)
    for a, _kw in calls["refine"]:
        t.add("refine", lambda: _orig["refine"](*a), lambda: es_core.helper_fleet_refinement(int(a[0]), list(a[1]), int(a[2]), int(a[3])), a[:1])
    for a, kw in calls["options"]:
        rt, cfg = a[0], a[1]
        mode = a[2] if len(a) > 2 else kw.get("market_mode")
        t.add("options", lambda: orig_opts(rt, cfg, mode), lambda: rs_options(rt, cfg, mode), (rt, mode))
    for a, _kw in calls["ceiling"]:
        t.add("ceiling", lambda: _orig["ceiling"](*copy.deepcopy(a)), lambda: rs_ceiling(*a), (a[0], a[1], a[5]))
    return t.report("LIVE   ", expect_defect)


_orig = {
    "learning": calc.learning_curve_factor, "calendar": calc.programme_calendar_multipliers,
    "mining": calc.mining_success_probability, "ladder": calc.fleet_search_ladder,
    "refine": calc.fleet_refinement, "ceiling": calc._rung_gross_ceiling,
}


def main(argv):
    expect = "--expect-defect" in argv
    argv = [a for a in argv if a != "--expect-defect"]
    if es_core.planted_defect() != expect:
        print("REFUSED es_core planted=%s but --expect-defect=%s" % (es_core.planted_defect(), expect))
        return 2
    if argv[:1] == ["--grid"]:
        return grid(expect)
    if argv[:1] == ["--live"]:
        return live(argv[1:], expect)
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
