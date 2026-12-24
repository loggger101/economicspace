# -*- coding: utf-8 -*-
"""M3's section replays (RATIO_SEARCH.md 5.4.5), against a live Python run.

    python rust/es_core/verify_sections.py --m3a OUT_DIR ROWS [--expect-defect] [--set F=V ...] [run_pipeline flags...]

Runs Stage 4 in-process in Python mode, one worker (OUT_DIR holds Stage 1-3
outputs and is written to).  `sys.monitoring` records each
`_evaluate_combo_at_ratio` frame's own arguments as it starts (a repair is
its own frame).

M3a: when a frame calls the sizing loop, the four handles Rust reads are built
from that frame's arguments (`handles`: what is resolved once per run, per
body, per vehicle and propellant, and the candidate) and
`es_core.m3a_loop_inputs` must hand back every keyword it computes equal to
the one Python passed, bit for bit and type for type; the keywords that are
config or context reads are held to their source here.  A frame that returns
without calling the loop must be one Rust refuses.  Hand-backs are counted by
reason.  `--expect-defect` (a `planted_sec_m3a` build) exits 0 only if the
plant is CAUGHT.
"""
import ast
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, REPO)
os.chdir(REPO)
os.environ["ECONOMICSPACE_RUST"] = "0"
import modules.calc as calc   # noqa: E402
import bitsame                # noqa: E402
import es_core                # noqa: E402

CODE = calc._evaluate_combo_at_ratio.__code__
ARGS = CODE.co_varnames[:CODE.co_argcount]


def handles(a):
    """The four dicts `m3a_loop_inputs` reads, from a frame's own arguments."""
    config, ops_df, ctx = a["config"], a["ops_df"], a["ctx"]
    vehicle, propellant = a["vehicle"], a["propellant"]
    run = dict(
        model_tank_mass=bool(config.model_tank_mass),
        uses_tps=calc.uses_tps(config),
        heat_shield_frac_of_payload=config.heat_shield_frac_of_payload,
        model_isru_processing=bool(config.model_isru_processing),
        use_beneficiation=config.use_beneficiation,
        model_low_thrust_time=bool(config.model_low_thrust_time),
        model_propellant_boiloff=bool(config.model_propellant_boiloff),
        model_return_coast_boiloff=bool(config.model_return_coast_boiloff),
        station_keeping_floor_yr=config.station_keeping_floor_yr,
        damp_sizing_loop=bool(getattr(config, "damp_sizing_loop", False)),
        separate_ep_units=bool(config.separate_ep_units),
        search_ep_layout=bool(config.search_ep_layout),
        # calc 1.50.0: a repair the mission can do without is solved without the
        # last one, and the replay's entries take no argument for it
        max_settle_repairs=calc._max_settle_repairs(config, a["_may_finish"]),
        refinery_throughput=calc._ops_value(
            ops_df, "In-space processing plant throughput", default=100.0),
        isru_plant_throughput=calc._ops_value(
            ops_df, "ISRU propellant plant throughput", default=7.28),
        water_wh=calc._ops_value(
            ops_df, "Water liberation energy (bound water)", default=2_500.0),
        g0=calc.G0_M_S2, water_kg_per_kg_hydrolox=calc.WATER_KG_PER_KG_HYDROLOX)
    body = dict(
        mineable_kg=ctx.mineable_kg, throughput_cap_kg=ctx.throughput_cap_kg,
        structure_frac=ctx.structure_frac, window_wait_yr=ctx.window_wait_yr,
        ops=tuple(ctx.ops), solar_w_per_kg=ctx.solar_w_per_kg,
        plant_w_per_kg_solar=ctx.plant_w_per_kg_solar,
        has_refinery=a["refinery"] is not None)
    vconsts = vehicle.get(calc._VEHICLE_CONSTS_KEY) or calc._vehicle_consts(vehicle)
    sc = (propellant.get(calc._SIZING_CONSTS_KEY)
          or calc._sizing_propellant_consts(propellant, config))
    ratio = (calc.isru_feed_kg_per_kg_propellant(a["asteroid_row"], propellant, config)
             if a["isru"] else None)
    material = propellant.get("isru_feed_material")
    water = (float(propellant.get("isru_feed_kg_per_kg") or 0.0) if material == "water"
             else calc.WATER_KG_PER_KG_HYDROLOX if material is None else 0.0)
    wh = propellant.get("isru_processing_wh_per_kg")
    combo = dict(
        leo_cap=vconsts[1], dv_penalty=sc[0], thruster_eff_row=sc[1],
        thruster_kg_per_n_row=sc[2], tank_frac=sc[3], isp_s_val=sc[4], boiloff_pct=sc[5],
        isru_ratio=None if ratio is None else float(ratio),
        isru_water_per_kg_prop=water,
        isru_processing_wh=None if wh is None else float(wh))
    cand = dict(
        dv_out_m_s=a["dv_out_m_s"], dv_ret_m_s=a["dv_ret_m_s"], aero=a["aero"],
        tps_frac=a["tps_frac"], isru=bool(a["isru"]), power_rtg=a["power_mode"] == "rtg",
        target_ratio=a["target_ratio"], beneficiate=a["beneficiate"],
        dv_capture_m_s=a["dv_capture_m_s"], relax=bool(a["_relax"]),
        layout=a["_ep_layout"])
    return run, body, combo, cand


def passthrough(a):
    """The loop keywords that are reads, not arithmetic, and their sources."""
    config, ctx, phases = a["config"], a["ctx"], a["phases"]
    return dict(
        ep_target_thrust_yr=config.ep_target_thrust_yr,
        rtg_max_power_w=config.rtg_max_power_w,
        mining_hardware_kg=config.mining_hardware_kg,
        return_vehicle_dry_kg=config.return_vehicle_dry_kg,
        station_keeping_floor_yr=config.station_keeping_floor_yr,
        mine_rate_kg_per_day=(config.mining_hardware_kg
                              * config.mining_rate_kg_per_day_per_kg_rig),
        ice_frac=ctx.cargo_ice_frac, carry_ep_home=config.carry_ep_home,
        model_isru_feed_budget=config.model_isru_feed_budget,
        size_ep_on_flown_load=config.size_ep_on_flown_load,
        model_raw_excavation_power=config.model_raw_excavation_power,
        model_water_liberation=config.model_water_liberation,
        model_volatile_containment=config.model_volatile_containment,
        refit_rtg_ceiling=config.refit_rtg_ceiling,
        has_refinery=a["refinery"] is not None, has_phases=bool(phases),
        payload_cap_kg=a["payload_cap_kg"])


CALLBACKS = ("hold_refining", "cargo_water", "cargo")


def m3a(argv):
    expect = "--expect-defect" in argv
    argv = [x for x in argv if x != "--expect-defect"]
    if es_core.planted_defect() != expect:
        raise SystemExit("build mismatch: planted_defect()=%s, --expect-defect=%s"
                         % (es_core.planted_defect(), expect))
    out_dir, rows, rest = argv[0], argv[1], argv[2:]
    while rest and rest[0] == "--set":
        field, _, value = rest[1].partition("=")
        setattr(calc.CONFIG, field, ast.literal_eval(value))
        print("SET     %s = %r" % (field, getattr(calc.CONFIG, field)))
        rest = rest[2:]
    n = dict(frames=0, loops=0, refused=0, rust_refused=0, refuse_disagree=0,
             keywords=0, differ=0, pass_names=0, pass_differ=0, unreached=0,
             split=0, split_disagree=0)
    back, cov, shown = {}, dict(isru=0, rtg=0, electric=0, coast=0, aero_default=0,
                                not_benef=0, relax=0), []
    stack = []

    def rust(a):
        try:
            return es_core.m3a_loop_inputs(*handles(a))
        except Exception as e:   # noqa: BLE001  a handle Python could not build
            return ("handback", "adapter:" + type(e).__name__)

    def splits(a, electric):
        """calc 1.50.0: whether calc solves this frame as its three engine
        layouts (`search_ep_layout`) instead of solving it itself."""
        cfg = a["config"]
        return bool(electric and cfg.separate_ep_units and cfg.search_ep_layout
                    and a["_ep_layout"] is None
                    and not (a["isru"] and not cfg.size_ep_on_flown_load))

    mon = sys.monitoring
    tool = mon.PROFILER_ID
    mon.use_tool_id(tool, "verify_sections")

    def on_start(code, offset):
        loc = sys._getframe(1).f_locals
        a = {k: loc[k] for k in ARGS}
        if stack:
            stack[-1]["layouts"].append(a["_ep_layout"])
        stack.append({"a": a, "rs": rust(a), "loop": False, "layouts": []})

    def on_return(code, offset, retval):
        fr = stack.pop()
        n["frames"] += 1
        rs = fr["rs"]
        if rs[0] == "handback":
            back[rs[1]] = back.get(rs[1], 0) + 1
            return
        if fr["loop"]:
            return
        if rs[0] == "loop" and splits(fr["a"], rs[1]["is_electric"]):
            n["split"] += 1
            n["split_disagree"] += fr["layouts"] != ["free", "one", "two"]
            return
        n["refused"] += 1
        if rs[0] == "refuse":
            n["rust_refused"] += 1
        else:
            n["refuse_disagree"] += 1

    def on_unwind(code, offset, exc):
        if code is CODE and stack:
            stack.pop()

    mon.register_callback(tool, mon.events.PY_START, on_start)
    mon.register_callback(tool, mon.events.PY_RETURN, on_return)
    mon.register_callback(tool, mon.events.PY_UNWIND, on_unwind)
    mon.set_local_events(tool, CODE, mon.events.PY_START | mon.events.PY_RETURN)
    mon.set_events(tool, mon.events.PY_UNWIND)

    class Loop:
        """Python mode's stand-in for `_ES_LOOP`: compares, then says
        FALLBACK so Python's own loop runs as always."""

        def run(self, **kw):
            fr = stack[-1]
            fr["loop"] = True
            n["loops"] += 1
            a, rs = fr["a"], fr["rs"]
            if rs[0] == "handback":
                return (0,)
            if rs[0] == "refuse":
                n["refuse_disagree"] += 1
                return (0,)
            got = rs[1]
            n["split_disagree"] += splits(a, got["is_electric"])
            for k, v in got.items():
                n["keywords"] += 1
                d = bitsame.diffs(kw[k], v, k)
                if d:
                    n["differ"] += 1
                    if len(shown) < 4:
                        shown.append(d)
            for k, v in passthrough(a).items():
                n["pass_names"] += 1
                if bitsame.diffs(kw[k], v, k):
                    n["pass_differ"] += 1
            n["unreached"] += len(set(kw) - set(got) - set(passthrough(a)) - set(CALLBACKS))
            cov["isru"] += got["isru"]
            cov["rtg"] += got["power_is_rtg"]
            cov["electric"] += got["is_electric"]
            # the return-coast boil-off adjustment ran (it moved the stored Δv)
            cov["coast"] += got["dv_ret_stored"] != a["dv_ret_m_s"] * handles(a)[2]["dv_penalty"]
            cov["aero_default"] += a["aero"] is None
            cov["not_benef"] += not got["beneficiate"]
            cov["relax"] += got["relax"]
            return (0,)

    calc._ES_LOOP = Loop()
    import run_pipeline
    sys.argv = ["run_pipeline.py", "--stages", "4", "--rows", rows,
                "--workers", "1", "--output", out_dir] + rest
    try:
        run_pipeline.main()
    except SystemExit:
        pass
    mon.set_local_events(tool, CODE, 0)
    mon.set_events(tool, 0)
    mon.free_tool_id(tool)
    print()
    print("M3A     %(frames)d frames, %(loops)d reached the loop: %(keywords)d computed "
          "keywords compared, %(differ)d differing; %(pass_names)d passthrough keywords "
          "held to their source, %(pass_differ)d differing; %(unreached)d keywords "
          "neither computed nor checked" % n)
    print("REFUSE  %(refused)d frames returned before the loop: Rust refused "
          "%(rust_refused)d; %(refuse_disagree)d disagreements" % n)
    print("SPLIT   %(split)d frames solved as their three engine layouts; "
          "%(split_disagree)d disagreements" % n)
    print("BACK    " + (", ".join("%s %d" % kv for kv in sorted(back.items())) or "none"))
    print("PATHS   " + ", ".join("%s %d" % kv for kv in cov.items()))
    for d in shown:
        print("   ", "; ".join(d[:4]))
    if expect:
        print("PLANT", "CAUGHT" if n["differ"] else "MISSED")
        return 0 if n["differ"] else 1
    ok = (n["loops"] > 0 and n["differ"] == 0 and n["pass_differ"] == 0
          and n["unreached"] == 0 and n["refuse_disagree"] == 0
          and n["split_disagree"] == 0
          and sum(back.values()) <= 0.01 * max(1, n["frames"]))
    print("VERDICT", "PASS" if ok else "FAIL")
    return 0 if ok else 1


class _Stop(Exception):
    """Raised by the fuzz's loop stand-in: the keywords are all it needs."""


def m3a_fuzz(argv):
    """`--m3a-fuzz OUT_DIR ROWS N [run_pipeline flags...]`: collect real
    frames' arguments from a short run, then call the evaluator itself on
    hostile variants of them (every argument these sections branch on, and the
    body's RTG row and the propellant's ISRU rows) and hold Rust to what
    Python does: the same keywords where Python reaches the loop, a refusal
    where it returns None first, a hand-back where it raises."""
    import random
    out_dir, rows, count, rest = argv[0], argv[1], int(argv[2]), argv[3:]
    pool = []
    mon = sys.monitoring
    tool = mon.PROFILER_ID
    mon.use_tool_id(tool, "verify_sections_fuzz")

    def on_start(code, offset):
        if len(pool) < 3000:
            loc = sys._getframe(1).f_locals
            pool.append({k: loc[k] for k in ARGS})
    mon.register_callback(tool, mon.events.PY_START, on_start)
    mon.set_local_events(tool, CODE, mon.events.PY_START)
    import run_pipeline
    sys.argv = ["run_pipeline.py", "--stages", "4", "--rows", rows,
                "--workers", "1", "--output", out_dir] + rest
    try:
        run_pipeline.main()
    except SystemExit:
        pass
    mon.set_local_events(tool, CODE, 0)
    mon.free_tool_id(tool)
    got = {}

    class Loop:
        def run(self, **kw):
            got["kw"] = kw
            raise _Stop()
    calc._ES_LOOP = Loop()
    rnd = random.Random(20261209)
    n = dict(cases=0, loop=0, match=0, differ=0, refused=0, rust_refused=0,
             disagree=0, raised=0, back_where_raised=0, answered_where_raised=0)
    back, shown = {}, []
    HOST = (0.0, -0.0, -50.0, 1e-300, 1e6, 1e300, float("nan"), float("inf"))
    for _ in range(count):
        a = dict(rnd.choice(pool))
        for _k in range(rnd.randint(1, 3)):
            r = rnd.random()
            if r < 0.15:
                a["aero"] = rnd.choice([None, True, False])
            elif r < 0.25:
                a["tps_frac"] = rnd.choice([None, 0.0, 0.07, 0.3])
            elif r < 0.35:
                a["isru"] = not a["isru"]
            elif r < 0.45:
                a["power_mode"] = rnd.choice(["solar", "rtg"])
            elif r < 0.55:
                a["beneficiate"] = rnd.choice([None, True, False])
                a["target_ratio"] = rnd.choice([1.0, 2.5, 7.3])
            elif r < 0.65:
                a["dv_capture_m_s"] = rnd.choice(HOST + (500.0, 3000.0))
            elif r < 0.75:
                k = rnd.choice(["dv_out_m_s", "dv_ret_m_s"])
                a[k] = rnd.choice(HOST + (4000.0,))
            elif r < 0.85:
                ops = list(a["ctx"].ops)
                ops[5] = rnd.choice([0.0, -1.0, 4.0])       # the RTG's W/kg
                a["ctx"] = a["ctx"]._replace(ops=tuple(ops))
            else:
                p = dict(a["propellant"])
                p["isru_processing_wh_per_kg"] = rnd.choice([None, float("nan"), 0.0, 1500.0])
                p["isru_feed_material"] = rnd.choice([None, "water", "regolith"])
                a["propellant"] = p
        rs = es_core.m3a_loop_inputs(*handles(a)) if True else None
        n["cases"] += 1
        got.clear()
        try:
            ret = calc._evaluate_combo_at_ratio(**a)
            py = ("returned", ret)
        except _Stop:
            py = ("loop", got["kw"])
        except Exception as e:     # noqa: BLE001
            py = ("raised", type(e).__name__)
        if py[0] == "raised":
            n["raised"] += 1
            n["back_where_raised" if rs[0] == "handback" else "answered_where_raised"] += 1
            continue
        if rs[0] == "handback":
            back[rs[1]] = back.get(rs[1], 0) + 1
            continue
        if py[0] == "returned":
            n["refused"] += 1
            if rs[0] == "refuse" and py[1] is None:
                n["rust_refused"] += 1
            else:
                n["disagree"] += 1
            continue
        n["loop"] += 1
        if rs[0] != "loop":
            n["disagree"] += 1
            continue
        bad = [d for k, v in rs[1].items() for d in bitsame.diffs(py[1][k], v, k)]
        if bad:
            n["differ"] += 1
            if len(shown) < 4:
                shown.append(bad[:3])
        else:
            n["match"] += 1
    print()
    print("M3AFUZZ %(cases)d cases: %(loop)d reached the loop (%(match)d identical, "
          "%(differ)d differing); %(refused)d refused before it (Rust refused "
          "%(rust_refused)d); %(raised)d raised (Rust handed back %(back_where_raised)d, "
          "answered %(answered_where_raised)d); %(disagree)d disagreements" % n)
    print("BACK    " + (", ".join("%s %d" % kv for kv in sorted(back.items())) or "none"))
    for d in shown:
        print("   ", "; ".join(d))
    ok = (n["loop"] > 0 and n["refused"] > 0 and n["differ"] == 0 and n["disagree"] == 0
          and n["answered_where_raised"] == 0)
    print("VERDICT", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def m3b(argv):
    """`--m3b OUT_DIR ROWS [--expect-defect] [--set F=V ...] [flags...]`: M3a's
    inputs into the loop called natively, then the exits after it.  Per frame
    that reaches the loop: Rust's (kind, state, refit arguments) must equal
    `es_core.SizingLoop.run` on Python's own keywords (the loop the gate has
    proven against Python's), and Rust's next move must be the frame's: a
    refusal returns None, a recursion starts children with exactly the
    requested `(payload_cap_kg, _repair_depth, _damped_steps, _relax,
    _resize_load)`, and a continue reaches the volume cap with the same
    `hardware_total_kg`."""
    expect = "--expect-defect" in argv
    argv = [x for x in argv if x != "--expect-defect"]
    if es_core.planted_defect() != expect:
        raise SystemExit("build mismatch: planted_defect()=%s, --expect-defect=%s"
                         % (es_core.planted_defect(), expect))
    out_dir, rows, rest = argv[0], argv[1], argv[2:]
    while rest and rest[0] == "--set":
        field, _, value = rest[1].partition("=")
        setattr(calc.CONFIG, field, ast.literal_eval(value))
        print("SET     %s = %r" % (field, getattr(calc.CONFIG, field)))
        rest = rest[2:]
    sys.path.insert(0, HERE)
    import capture_sections
    secs = capture_sections.sections()
    vcap_line = next(s[2] for s in secs if s[0] == "Volume cap")
    rs_loop = calc._rust_sizing_loop(es_core)
    n = dict(loops=0, loop_match=0, loop_differ=0, refuse=0, recurse=0, cont=0,
             next_match=0, next_differ=0)
    back, kinds, shown = {}, {}, []
    stack = []
    mon = sys.monitoring
    tool = mon.PROFILER_ID
    mon.use_tool_id(tool, "verify_sections_m3b")

    def on_start(code, offset):
        loc = sys._getframe(1).f_locals
        a = {k: loc[k] for k in ARGS}
        if stack:
            p = stack[-1]
            if p["loop"] and p["vcap"] is None:
                p["children"].append((a["payload_cap_kg"], a["_repair_depth"],
                                      a["_damped_steps"], a["_relax"], a["_resize_load"]))
        stack.append({"a": a, "loop": False, "vcap": None, "children": [], "next": None})

    def on_line(code, line):
        if line != vcap_line:
            return mon.DISABLE
        if stack and stack[-1]["vcap"] is None:
            stack[-1]["vcap"] = sys._getframe(1).f_locals["hardware_total_kg"]

    def judge(fr, ret):
        nx = fr["next"]
        if nx is None:
            return
        kind = nx[0]
        if kind == "handback":
            back[nx[1]] = back.get(nx[1], 0) + 1
            return
        if kind == "refuse":
            n["refuse"] += 1
            ok = fr["vcap"] is None and not fr["children"] and ret is None
        elif kind == "recurse":
            n["recurse"] += 1
            want = [tuple(x) for x in nx[1]]
            got = fr["children"][:len(want)]
            ok = fr["vcap"] is None and len(got) == len(want) and not bitsame.diffs(got, want)
        else:
            n["cont"] += 1
            ok = (fr["vcap"] is not None and not fr["children"]
                  and not bitsame.diffs(fr["vcap"], nx[1]))
        n["next_match" if ok else "next_differ"] += 1
        if not ok and len(shown) < 4:
            shown.append(["next %r: vcap %r, children %r, returned %s"
                          % (nx, fr["vcap"], fr["children"][:2], type(ret).__name__)])

    def on_return(code, offset, retval):
        judge(stack.pop(), retval)

    def on_unwind(code, offset, exc):
        if code is CODE and stack:
            stack.pop()

    mon.register_callback(tool, mon.events.PY_START, on_start)
    mon.register_callback(tool, mon.events.PY_RETURN, on_return)
    mon.register_callback(tool, mon.events.PY_UNWIND, on_unwind)
    mon.register_callback(tool, mon.events.LINE, on_line)
    mon.set_local_events(tool, CODE, mon.events.PY_START | mon.events.PY_RETURN | mon.events.LINE)
    mon.set_events(tool, mon.events.PY_UNWIND)

    class Loop:
        def run(self, **kw):
            fr = stack[-1]
            fr["loop"] = True
            n["loops"] += 1
            a = fr["a"]
            extra = dict(passthrough(a))
            extra.update(cargo=kw["cargo"], hold_refining=kw["hold_refining"],
                         cargo_water=kw["cargo_water"], relax_arg=a["_relax"],
                         repair_depth=a["_repair_depth"], damped_steps=a["_damped_steps"],
                         resize_load=a["_resize_load"],
                         relax_oscillating_sizing=bool(a["config"].relax_oscillating_sizing),
                         unset=calc._ES_UNSET)
            ours = es_core.m3b_after_loop(*handles(a), extra)
            ref = rs_loop.run(**kw)
            if ours[0] == "pre":
                rs = ours[1]
                if rs[0] == "handback":
                    back["pre:" + rs[1]] = back.get("pre:" + rs[1], 0) + 1
                else:
                    n["loop_differ"] += 1
                return ref
            kinds[ref[0]] = kinds.get(ref[0], 0) + 1
            same = ours[0] == ref[0] and (
                ref[0] in (0, 1) or (not bitsame.diffs(ours[1], ref[1])
                                     and (ref[0] == 2 or not bitsame.diffs(ours[2], ref[2]))))
            n["loop_match" if same else "loop_differ"] += 1
            if not same and len(shown) < 4:
                shown.append(["loop kind %r vs %r" % (ours[0], ref[0])])
            fr["next"] = ours[3] if ref[0] != 0 else None
            return ref

    calc._ES_LOOP = Loop()
    import run_pipeline
    sys.argv = ["run_pipeline.py", "--stages", "4", "--rows", rows,
                "--workers", "1", "--output", out_dir] + rest
    try:
        run_pipeline.main()
    except SystemExit:
        pass
    mon.set_local_events(tool, CODE, 0)
    mon.set_events(tool, 0)
    mon.free_tool_id(tool)
    print()
    print("M3B     %(loops)d loops: %(loop_match)d identical to SizingLoop.run, "
          "%(loop_differ)d differing; next move: %(refuse)d refuse, %(recurse)d recurse, "
          "%(cont)d continue: %(next_match)d as Python did, %(next_differ)d not" % n)
    print("KINDS   " + ", ".join("%s %d" % kv for kv in sorted(kinds.items())))
    print("BACK    " + (", ".join("%s %d" % kv for kv in sorted(back.items())) or "none"))
    for d in shown:
        print("   ", "; ".join(d))
    if expect:
        print("PLANT", "CAUGHT" if n["next_differ"] else "MISSED")
        return 0 if n["next_differ"] else 1
    ok = (n["loops"] > 0 and n["loop_differ"] == 0 and n["next_differ"] == 0
          and n["next_match"] > 0 and sum(back.values()) <= 0.01 * n["loops"])
    print("VERDICT", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def m3c1(argv):
    """`--m3c1 OUT_DIR ROWS [--expect-defect] [--set F=V ...] [flags...]`: M3a,
    M3b, then the settle-up from the volume cap to the mass balance.  For each
    frame M3b says goes on: a repair Rust tries must be the next child the
    frame starts, with the requested arguments; a refusal returns None before
    the containment settle; and a frame that reaches the containment settle's
    first line must hold every local Rust computed, bit for bit."""
    expect = "--expect-defect" in argv
    argv = [x for x in argv if x != "--expect-defect"]
    if es_core.planted_defect() != expect:
        raise SystemExit("build mismatch: planted_defect()=%s, --expect-defect=%s"
                         % (es_core.planted_defect(), expect))
    out_dir, rows, rest = argv[0], argv[1], argv[2:]
    while rest and rest[0] == "--set":
        field, _, value = rest[1].partition("=")
        setattr(calc.CONFIG, field, ast.literal_eval(value))
        print("SET     %s = %r" % (field, getattr(calc.CONFIG, field)))
        rest = rest[2:]
    sys.path.insert(0, HERE)
    import pandas as pd
    import capture_sections
    secs = capture_sections.sections()
    vcap_line = next(s[2] for s in secs if s[0] == "Volume cap")
    cont_line = next(s[2] for s in secs if s[0].startswith("Settle volatile containment"))
    rs_loop = calc._rust_sizing_loop(es_core)
    n = dict(frames=0, refuse=0, tries=0, settled=0, match=0, differ=0, names=0)
    back, shown, stack = {}, [], []
    mon = sys.monitoring
    tool = mon.PROFILER_ID
    mon.use_tool_id(tool, "verify_sections_m3c1")

    def on_start(code, offset):
        loc = sys._getframe(1).f_locals
        a = {k: loc[k] for k in ARGS}
        if stack:
            p = stack[-1]
            if p["vcap"] and not p["cont"]:
                p["children"].append((a["payload_cap_kg"], a["_repair_depth"],
                                      a["_damped_steps"], a["_relax"], a["_resize_load"]))
        stack.append({"a": a, "vcap": False, "cont": None, "children": [], "next": None})

    def on_line(code, line):
        if line == vcap_line:
            if stack:
                stack[-1]["vcap"] = True
            return None
        if line == cont_line:
            if stack and stack[-1]["cont"] is None and stack[-1]["next"] is not None:
                loc = sys._getframe(1).f_locals
                want = stack[-1]["want_names"]
                stack[-1]["cont"] = {k: loc[k] for k in want if k in loc}
            return None
        return mon.DISABLE

    def judge(fr, ret):
        nx = fr["next"]
        if nx is None:
            return
        n["frames"] += 1
        kids = fr["children"]
        ok = True
        # walk the tries: each must be the next child; after a child the frame
        # either returned (the child's answer) or went on
        i = 0
        while nx[0] == "try":
            n["tries"] += 1
            if i >= len(kids) or bitsame.diffs(kids[i], tuple(nx[1])):
                ok = False
                break
            i += 1
            if fr["cont"] is None and ret is not None and i == len(kids):
                nx = None          # the child answered; the frame returned it
                break
            nx = nx[2]
        if ok and nx is not None:
            if nx[0] == "handback":
                back[nx[1]] = back.get(nx[1], 0) + 1
                return
            if nx[0] == "refuse":
                n["refuse"] += 1
                ok = fr["cont"] is None and ret is None and i == len(kids)
            elif nx[0] == "settled":
                n["settled"] += 1
                got = fr["cont"]
                if got is None:
                    ok = False
                else:
                    for k, v in nx[1].items():
                        n["names"] += 1
                        if k not in got or bitsame.diffs(got[k], v):
                            ok = False
        n["match" if ok else "differ"] += 1
        if not ok and len(shown) < 4:
            shown.append(["next %r; children %r; reached containment %s; returned %s"
                          % (str(fr["next"])[:160], kids[:2], fr["cont"] is not None,
                             type(ret).__name__)])

    def on_return(code, offset, retval):
        judge(stack.pop(), retval)

    def on_unwind(code, offset, exc):
        if code is CODE and stack:
            stack.pop()

    mon.register_callback(tool, mon.events.PY_START, on_start)
    mon.register_callback(tool, mon.events.PY_RETURN, on_return)
    mon.register_callback(tool, mon.events.PY_UNWIND, on_unwind)
    mon.register_callback(tool, mon.events.LINE, on_line)
    mon.set_local_events(tool, CODE, mon.events.PY_START | mon.events.PY_RETURN | mon.events.LINE)
    mon.set_events(tool, mon.events.PY_UNWIND)
    NAMES = ("bulk_density_kg_per_L", "fairing_m3", "usable_return_m3", "volume_capacity_kg",
             "ore_throughput_kg", "ore_mineable_kg", "m_payload_demand", "m_payload",
             "feed_kg", "concentration_ratio", "return_volume_m3", "r_ret", "r_out",
             "volume_fits", "throughput_fits")

    class Loop:
        def run(self, **kw):
            fr = stack[-1]
            a = fr["a"]
            h = handles(a)
            extra = dict(passthrough(a))
            extra.update(cargo=kw["cargo"], hold_refining=kw["hold_refining"],
                         cargo_water=kw["cargo_water"], relax_arg=a["_relax"],
                         repair_depth=a["_repair_depth"], damped_steps=a["_damped_steps"],
                         resize_load=a["_resize_load"],
                         relax_oscillating_sizing=bool(a["config"].relax_oscillating_sizing),
                         unset=calc._ES_UNSET)
            ours_a = es_core.m3a_loop_inputs(*h)
            if ours_a[0] != "loop":
                return rs_loop.run(**kw)
            la = ours_a[1]
            row, cfg = a["asteroid_row"], a["config"]
            d = row.get("density_gcm3")
            vc = a["vehicle"].get(calc._VEHICLE_CONSTS_KEY) or calc._vehicle_consts(a["vehicle"])
            s1 = dict(density_gcm3=None if d is None or pd.isna(d) else float(d),
                      fairing_m3=vc[0],
                      model_isru_feed_budget=bool(cfg.model_isru_feed_budget),
                      reclose_volume_capped_hold=bool(cfg.reclose_volume_capped_hold),
                      models_boiloff=la["models_boiloff"], isru=la["isru"],
                      beneficiate=la["beneficiate"], target_ratio=la["target_ratio"])
            nx = es_core.m3c1_settle(*h, extra, s1)
            ref = rs_loop.run(**kw)
            if ref[0] != 0 and nx and nx[0] in ("try", "settled", "refuse", "handback"):
                if nx[0] == "refuse" and nx[1] != "settle1":
                    pass                       # M3b's own exits: --m3b judges them
                else:
                    fr["next"] = nx
                    fr["want_names"] = NAMES
            return ref

    calc._ES_LOOP = Loop()
    import run_pipeline
    sys.argv = ["run_pipeline.py", "--stages", "4", "--rows", rows,
                "--workers", "1", "--output", out_dir] + rest
    try:
        run_pipeline.main()
    except SystemExit:
        pass
    mon.set_local_events(tool, CODE, 0)
    mon.set_events(tool, 0)
    mon.free_tool_id(tool)
    print()
    print("M3C1    %(frames)d frames past the loop: %(settled)d reached the containment "
          "settle (%(names)d locals compared), %(refuse)d refused, %(tries)d repairs tried; "
          "%(match)d as Python did, %(differ)d not" % n)
    print("BACK    " + (", ".join("%s %d" % kv for kv in sorted(back.items())) or "none"))
    for s_ in shown:
        print("   ", "; ".join(s_))
    if expect:
        print("PLANT", "CAUGHT" if n["differ"] else "MISSED")
        return 0 if n["differ"] else 1
    ok = n["frames"] > 0 and n["differ"] == 0 and n["settled"] > 0
    print("VERDICT", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def m3c2a(argv):
    """`--m3c2a OUT_DIR ROWS [--expect-defect] [--set F=V ...] [flags...]`: M3a
    to M3c1, then the containment settle.  A frame that reaches the plant
    settle's first line must hold every local Rust computed (and the hold's
    water); a refusal returns None before it; a refit starts the next child
    after the containment line with the requested arguments.  A frame whose
    M3c1 repair answered (it never reached the containment settle) is skipped
    and counted."""
    expect = "--expect-defect" in argv
    argv = [x for x in argv if x != "--expect-defect"]
    if es_core.planted_defect() != expect:
        raise SystemExit("build mismatch: planted_defect()=%s, --expect-defect=%s"
                         % (es_core.planted_defect(), expect))
    out_dir, rows, rest = argv[0], argv[1], argv[2:]
    while rest and rest[0] == "--set":
        field, _, value = rest[1].partition("=")
        setattr(calc.CONFIG, field, ast.literal_eval(value))
        print("SET     %s = %r" % (field, getattr(calc.CONFIG, field)))
        rest = rest[2:]
    sys.path.insert(0, HERE)
    import pandas as pd
    import capture_sections
    secs = capture_sections.sections()
    cont_line = next(s[2] for s in secs if s[0].startswith("Settle volatile containment"))
    plant_line = next(s[2] for s in secs if s[0].startswith("Settle the power plant"))
    rs_loop = calc._rust_sizing_loop(es_core)
    n = dict(frames=0, skipped=0, settled=0, refuse=0, recurse=0, match=0, differ=0, names=0)
    back, shown, stack = {}, [], []
    mon = sys.monitoring
    tool = mon.PROFILER_ID
    mon.use_tool_id(tool, "verify_sections_m3c2a")
    NAMES = ("cargo_water_kg", "refine_wh", "containment_frac", "structure_frac_eff",
             "m_dry_return", "m_containment_kg", "carried_ep_kg", "m_tps", "k_ret_c",
             "k_out_c", "m_after_return", "m_return_prop", "m_tank_return",
             "isru_prop_kg", "isru_feed_kg", "isru_water_kg", "hold_water")

    def on_start(code, offset):
        loc = sys._getframe(1).f_locals
        a = {k: loc[k] for k in ARGS}
        if stack:
            p = stack[-1]
            if p["cont"] and p["plant"] is None:
                p["children"].append((a["payload_cap_kg"], a["_repair_depth"],
                                      a["_damped_steps"], a["_relax"], a["_resize_load"]))
        stack.append({"a": a, "cont": False, "plant": None, "children": [], "next": None})

    def on_line(code, line):
        if line == cont_line:
            if stack:
                stack[-1]["cont"] = True
            return None
        if line == plant_line:
            if stack and stack[-1]["plant"] is None and stack[-1]["next"] is not None:
                loc = sys._getframe(1).f_locals
                stack[-1]["plant"] = {k: loc[k] for k in NAMES if k in loc}
            return None
        return mon.DISABLE

    def judge(fr, ret):
        nx = fr["next"]
        if nx is None:
            return
        if not fr["cont"]:
            n["skipped"] += 1
            return
        n["frames"] += 1
        kind = nx[0]
        ok = True
        if kind == "handback":
            back[nx[1]] = back.get(nx[1], 0) + 1
            return
        if kind == "refuse":
            n["refuse"] += 1
            ok = fr["plant"] is None and ret is None and not fr["children"]
        elif kind == "recurse":
            n["recurse"] += 1
            ok = (fr["plant"] is None and len(fr["children"]) >= 1
                  and not bitsame.diffs(fr["children"][0], tuple(nx[1])))
        else:
            n["settled"] += 1
            got = fr["plant"]
            if got is None:
                ok = False
            else:
                want = dict(nx[1])
                want["hold_water"] = nx[2]
                for k, v in want.items():
                    n["names"] += 1
                    if k not in got or bitsame.diffs(got[k], v):
                        ok = False
        n["match" if ok else "differ"] += 1
        if not ok and len(shown) < 4:
            shown.append(["%s: reached plant %s, children %r, returned %s"
                          % (str(nx)[:200], fr["plant"] is not None, fr["children"][:1],
                             type(ret).__name__)])

    def on_return(code, offset, retval):
        judge(stack.pop(), retval)

    def on_unwind(code, offset, exc):
        if code is CODE and stack:
            stack.pop()

    mon.register_callback(tool, mon.events.PY_START, on_start)
    mon.register_callback(tool, mon.events.PY_RETURN, on_return)
    mon.register_callback(tool, mon.events.PY_UNWIND, on_unwind)
    mon.register_callback(tool, mon.events.LINE, on_line)
    mon.set_local_events(tool, CODE, mon.events.PY_START | mon.events.PY_RETURN | mon.events.LINE)
    mon.set_events(tool, mon.events.PY_UNWIND)

    class Loop:
        def run(self, **kw):
            fr = stack[-1]
            a = fr["a"]
            h = handles(a)
            extra = dict(passthrough(a))
            cfg = a["config"]
            extra.update(cargo=kw["cargo"], hold_refining=kw["hold_refining"],
                         cargo_water=kw["cargo_water"], relax_arg=a["_relax"],
                         repair_depth=a["_repair_depth"], damped_steps=a["_damped_steps"],
                         resize_load=a["_resize_load"],
                         relax_oscillating_sizing=bool(cfg.relax_oscillating_sizing),
                         unset=calc._ES_UNSET)
            row = a["asteroid_row"]
            d = row.get("density_gcm3")
            vc = a["vehicle"].get(calc._VEHICLE_CONSTS_KEY) or calc._vehicle_consts(a["vehicle"])
            s1 = dict(density_gcm3=None if d is None or pd.isna(d) else float(d),
                      fairing_m3=vc[0],
                      model_isru_feed_budget=bool(cfg.model_isru_feed_budget),
                      reclose_volume_capped_hold=bool(cfg.reclose_volume_capped_hold))
            nx = es_core.m3c2a_settle(*h, extra, s1)
            ref = rs_loop.run(**kw)
            if ref[0] != 0 and nx and nx[0] in ("settled2", "refuse", "recurse", "handback"):
                fr["next"] = nx
            return ref

    calc._ES_LOOP = Loop()
    import run_pipeline
    sys.argv = ["run_pipeline.py", "--stages", "4", "--rows", rows,
                "--workers", "1", "--output", out_dir] + rest
    try:
        run_pipeline.main()
    except SystemExit:
        pass
    mon.set_local_events(tool, CODE, 0)
    mon.set_events(tool, 0)
    mon.free_tool_id(tool)
    print()
    print("M3C2A   %(frames)d frames reached the containment settle (%(skipped)d skipped: "
          "an M3c1 repair answered): %(settled)d reached the plant settle (%(names)d "
          "locals compared), %(refuse)d refused, %(recurse)d refit; %(match)d as Python "
          "did, %(differ)d not" % n)
    print("BACK    " + (", ".join("%s %d" % kv for kv in sorted(back.items())) or "none"))
    for s_ in shown:
        print("   ", "; ".join(s_))
    if expect:
        print("PLANT", "CAUGHT" if n["differ"] else "MISSED")
        return 0 if n["differ"] else 1
    ok = n["frames"] > 0 and n["differ"] == 0 and n["settled"] > 0
    print("VERDICT", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def m3c2b(argv):
    """`--m3c2b OUT_DIR ROWS [--expect-defect] [--set F=V ...] [flags...]`: M3a
    to M3c2a, then the plant settle.  A frame that reaches the delivered-value
    section's first line must hold every local Rust computed there; a refusal
    returns None before it; a repair (the RTG ceiling, the settled overshoot,
    the liquid volume) starts the next child with the requested arguments.
    Frames an earlier repair answered are skipped and counted."""
    expect = "--expect-defect" in argv
    argv = [x for x in argv if x != "--expect-defect"]
    if es_core.planted_defect() != expect:
        raise SystemExit("build mismatch: planted_defect()=%s, --expect-defect=%s"
                         % (es_core.planted_defect(), expect))
    out_dir, rows, rest = argv[0], argv[1], argv[2:]
    while rest and rest[0] == "--set":
        field, _, value = rest[1].partition("=")
        setattr(calc.CONFIG, field, ast.literal_eval(value))
        print("SET     %s = %r" % (field, getattr(calc.CONFIG, field)))
        rest = rest[2:]
    sys.path.insert(0, HERE)
    import pandas as pd
    import capture_sections
    secs = capture_sections.sections()
    cont_line = next(s[2] for s in secs if s[0].startswith("Settle the power plant"))
    plant_line = next(s[2] for s in secs if s[0].startswith("Delivered"))
    rs_loop = calc._rust_sizing_loop(es_core)
    n = dict(frames=0, skipped=0, settled=0, refuse=0, recurse=0, match=0, differ=0, names=0)
    back, shown, stack = {}, [], []
    mon = sys.monitoring
    tool = mon.PROFILER_ID
    mon.use_tool_id(tool, "verify_sections_m3c2b")
    NAMES = ("mining_yr", "processing_power_watts", "water_kg", "refinery_power_watts",
             "refinery_kg", "isru_process_power_watts", "isru_plant_kg", "power_system_kg",
             "hardware_total_kg", "m_at_asteroid", "m_outbound_prop", "m_tank_outbound",
             "m_launch", "ep_thrust_yr")

    def on_start(code, offset):
        loc = sys._getframe(1).f_locals
        a = {k: loc[k] for k in ARGS}
        if stack:
            p = stack[-1]
            if p["cont"] and p["plant"] is None:
                p["children"].append((a["payload_cap_kg"], a["_repair_depth"],
                                      a["_damped_steps"], a["_relax"], a["_resize_load"]))
        stack.append({"a": a, "cont": False, "plant": None, "children": [], "next": None})

    def on_line(code, line):
        if line == cont_line:
            if stack:
                stack[-1]["cont"] = True
            return None
        if line == plant_line:
            if stack and stack[-1]["plant"] is None and stack[-1]["next"] is not None:
                loc = sys._getframe(1).f_locals
                stack[-1]["plant"] = {k: loc[k] for k in NAMES if k in loc}
            return None
        return mon.DISABLE

    def judge(fr, ret):
        nx = fr["next"]
        if nx is None:
            return
        if not fr["cont"]:
            n["skipped"] += 1
            return
        n["frames"] += 1
        kind = nx[0]
        ok = True
        if kind == "handback":
            back[nx[1]] = back.get(nx[1], 0) + 1
            return
        if kind == "refuse":
            n["refuse"] += 1
            ok = fr["plant"] is None and ret is None and not fr["children"]
        elif kind == "recurse":
            n["recurse"] += 1
            ok = (fr["plant"] is None and len(fr["children"]) >= 1
                  and not bitsame.diffs(fr["children"][0], tuple(nx[1])))
        else:
            n["settled"] += 1
            got = fr["plant"]
            if got is None:
                ok = False
            else:
                want = dict(nx[1])
                for k, v in want.items():
                    n["names"] += 1
                    if k not in got or bitsame.diffs(got[k], v):
                        ok = False
        n["match" if ok else "differ"] += 1
        if not ok and len(shown) < 4:
            shown.append(["%s: reached plant %s, children %r, returned %s"
                          % (str(nx)[:200], fr["plant"] is not None, fr["children"][:1],
                             type(ret).__name__)])

    def on_return(code, offset, retval):
        judge(stack.pop(), retval)

    def on_unwind(code, offset, exc):
        if code is CODE and stack:
            stack.pop()

    mon.register_callback(tool, mon.events.PY_START, on_start)
    mon.register_callback(tool, mon.events.PY_RETURN, on_return)
    mon.register_callback(tool, mon.events.PY_UNWIND, on_unwind)
    mon.register_callback(tool, mon.events.LINE, on_line)
    mon.set_local_events(tool, CODE, mon.events.PY_START | mon.events.PY_RETURN | mon.events.LINE)
    mon.set_events(tool, mon.events.PY_UNWIND)

    class Loop:
        def run(self, **kw):
            fr = stack[-1]
            a = fr["a"]
            h = handles(a)
            extra = dict(passthrough(a))
            cfg = a["config"]
            extra.update(cargo=kw["cargo"], hold_refining=kw["hold_refining"],
                         cargo_water=kw["cargo_water"], relax_arg=a["_relax"],
                         repair_depth=a["_repair_depth"], damped_steps=a["_damped_steps"],
                         resize_load=a["_resize_load"],
                         relax_oscillating_sizing=bool(cfg.relax_oscillating_sizing),
                         unset=calc._ES_UNSET)
            row = a["asteroid_row"]
            d = row.get("density_gcm3")
            vc = a["vehicle"].get(calc._VEHICLE_CONSTS_KEY) or calc._vehicle_consts(a["vehicle"])
            s1 = dict(density_gcm3=None if d is None or pd.isna(d) else float(d),
                      fairing_m3=vc[0],
                      model_isru_feed_budget=bool(cfg.model_isru_feed_budget),
                      reclose_volume_capped_hold=bool(cfg.reclose_volume_capped_hold),
                      density_kg_per_L=float(a["propellant"].get("density_kg_per_L") or 0.0),
                      launch_capacity_rtol=float(getattr(cfg, "launch_capacity_rtol", 0.0)),
                      repair_settled_overshoot=bool(getattr(cfg, "repair_settled_overshoot", False)),
                      model_launch_liquid_volume=bool(cfg.model_launch_liquid_volume))
            nx = es_core.m3c2a_settle(*h, extra, s1, True)
            ref = rs_loop.run(**kw)
            if ref[0] != 0 and nx and nx[0] in ("settled2b", "refuse", "recurse", "handback"):
                fr["next"] = nx
            return ref

    calc._ES_LOOP = Loop()
    import run_pipeline
    sys.argv = ["run_pipeline.py", "--stages", "4", "--rows", rows,
                "--workers", "1", "--output", out_dir] + rest
    try:
        run_pipeline.main()
    except SystemExit:
        pass
    mon.set_local_events(tool, CODE, 0)
    mon.set_events(tool, 0)
    mon.free_tool_id(tool)
    print()
    print("M3C2B   %(frames)d frames reached the plant settle (%(skipped)d skipped: "
          "an earlier repair answered): %(settled)d reached the delivered value (%(names)d "
          "locals compared), %(refuse)d refused, %(recurse)d repaired; %(match)d as Python "
          "did, %(differ)d not" % n)
    print("BACK    " + (", ".join("%s %d" % kv for kv in sorted(back.items())) or "none"))
    for s_ in shown:
        print("   ", "; ".join(s_))
    if expect:
        print("PLANT", "CAUGHT" if n["differ"] else "MISSED")
        return 0 if n["differ"] else 1
    ok = n["frames"] > 0 and n["differ"] == 0 and n["settled"] > 0
    print("VERDICT", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def m3d(argv):
    """`--m3d OUT_DIR ROWS [--expect-defect] [--set F=V ...] [flags...]`: M3a to
    M3c, then the delivered value and the mission shape.  A frame that reaches
    the cost prologue's first line must hold every local Rust computed there
    (the mix, the sale terms and the rig trips included); a refusal returns
    None before it; the cargo-volume refit starts the next child with the
    requested arguments."""
    expect = "--expect-defect" in argv
    argv = [x for x in argv if x != "--expect-defect"]
    if es_core.planted_defect() != expect:
        raise SystemExit("build mismatch: planted_defect()=%s, --expect-defect=%s"
                         % (es_core.planted_defect(), expect))
    out_dir, rows, rest = argv[0], argv[1], argv[2:]
    while rest and rest[0] == "--set":
        field, _, value = rest[1].partition("=")
        setattr(calc.CONFIG, field, ast.literal_eval(value))
        print("SET     %s = %r" % (field, getattr(calc.CONFIG, field)))
        rest = rest[2:]
    sys.path.insert(0, HERE)
    import pandas as pd
    import capture_sections
    secs = capture_sections.sections()
    cont_line = next(s[2] for s in secs if s[0].startswith("Delivered"))
    plant_line = next(s[2] for s in secs if s[0].startswith("v1.17.2: the cost cascade"))
    rs_loop = calc._rust_sizing_loop(es_core)
    n = dict(frames=0, skipped=0, settled=0, refuse=0, recurse=0, match=0, differ=0, names=0)
    back, shown, stack = {}, [], []
    mon = sys.monitoring
    tool = mon.PROFILER_ID
    mon.use_tool_id(tool, "verify_sections_m3d")
    NAMES = ("delivered_value_per_kg", "gross_value", "dominant_frac", "return_volume_m3",
             "bulk_density_kg_per_L", "stay_yr", "mission_duration_yr", "cadence_yr",
             "surplus_frac", "p_launch", "p_cruise", "p_first", "rel_alpha", "p_mature",
             "gross_base", "market_ready", "saturation_applies", "capacity_applies",
             "payload_mix", "dominant_phase", "market_mode", "sale_terms", "rig_trips",
             "trips_per_ship", "rig_calendar_cap", "rig_trip_cap")

    def on_start(code, offset):
        loc = sys._getframe(1).f_locals
        a = {k: loc[k] for k in ARGS}
        if stack:
            p = stack[-1]
            if p["cont"] and p["plant"] is None:
                p["children"].append((a["payload_cap_kg"], a["_repair_depth"],
                                      a["_damped_steps"], a["_relax"], a["_resize_load"]))
        stack.append({"a": a, "cont": False, "plant": None, "children": [], "next": None})

    def on_line(code, line):
        if line == cont_line:
            if stack:
                stack[-1]["cont"] = True
            return None
        if line == plant_line:
            if stack and stack[-1]["plant"] is None and stack[-1]["next"] is not None:
                loc = sys._getframe(1).f_locals
                stack[-1]["plant"] = {k: loc[k] for k in NAMES if k in loc}
            return None
        return mon.DISABLE

    def judge(fr, ret):
        nx = fr["next"]
        if nx is None:
            return
        if not fr["cont"]:
            n["skipped"] += 1
            return
        n["frames"] += 1
        kind = nx[0]
        ok = True
        if kind == "handback":
            back[nx[1]] = back.get(nx[1], 0) + 1
            return
        if kind == "refuse":
            n["refuse"] += 1
            ok = fr["plant"] is None and ret is None and not fr["children"]
        elif kind == "recurse":
            n["recurse"] += 1
            ok = (fr["plant"] is None and len(fr["children"]) >= 1
                  and not bitsame.diffs(fr["children"][0], tuple(nx[1])))
        else:
            n["settled"] += 1
            got = fr["plant"]
            if got is None:
                ok = False
            else:
                want = dict(nx[1])
                bad_names = []
                for k, v in want.items():
                    n["names"] += 1
                    if k not in got or bitsame.diffs(got[k], v):
                        ok = False
                        bad_names.append((k, got.get(k, "<absent>"), v))
                if bad_names and len(shown) < 4:
                    for k_, g_, w_ in bad_names[:2]:
                        if isinstance(g_, list):
                            dd = [(i_, x_, y_) for i_, (x_, y_) in enumerate(zip(g_, w_)) if x_ != y_]
                            shown.append(["differ %s: len %d vs %d; first %r" % (k_, len(g_), len(w_), dd[:2])])
                        else:
                            shown.append(["differ %s: %r vs %r" % (k_, g_, w_)])
        n["match" if ok else "differ"] += 1
        if not ok and len(shown) < 4:
            shown.append(["%s: reached plant %s, children %r, returned %s"
                          % (str(nx)[:200], fr["plant"] is not None, fr["children"][:1],
                             type(ret).__name__)])

    def on_return(code, offset, retval):
        judge(stack.pop(), retval)

    def on_unwind(code, offset, exc):
        if code is CODE and stack:
            stack.pop()

    mon.register_callback(tool, mon.events.PY_START, on_start)
    mon.register_callback(tool, mon.events.PY_RETURN, on_return)
    mon.register_callback(tool, mon.events.PY_UNWIND, on_unwind)
    mon.register_callback(tool, mon.events.LINE, on_line)
    mon.set_local_events(tool, CODE, mon.events.PY_START | mon.events.PY_RETURN | mon.events.LINE)
    mon.set_events(tool, mon.events.PY_UNWIND)

    class Loop:
        def run(self, **kw):
            fr = stack[-1]
            a = fr["a"]
            h = handles(a)
            extra = dict(passthrough(a))
            cfg = a["config"]
            extra.update(cargo=kw["cargo"], hold_refining=kw["hold_refining"],
                         cargo_water=kw["cargo_water"], relax_arg=a["_relax"],
                         repair_depth=a["_repair_depth"], damped_steps=a["_damped_steps"],
                         resize_load=a["_resize_load"],
                         relax_oscillating_sizing=bool(cfg.relax_oscillating_sizing),
                         unset=calc._ES_UNSET)
            row = a["asteroid_row"]
            d = row.get("density_gcm3")
            vc = a["vehicle"].get(calc._VEHICLE_CONSTS_KEY) or calc._vehicle_consts(a["vehicle"])
            s1 = dict(density_gcm3=None if d is None or pd.isna(d) else float(d),
                      fairing_m3=vc[0],
                      model_isru_feed_budget=bool(cfg.model_isru_feed_budget),
                      reclose_volume_capped_hold=bool(cfg.reclose_volume_capped_hold),
                      density_kg_per_L=float(a["propellant"].get("density_kg_per_L") or 0.0),
                      launch_capacity_rtol=float(getattr(cfg, "launch_capacity_rtol", 0.0)),
                      repair_settled_overshoot=bool(getattr(cfg, "repair_settled_overshoot", False)),
                      model_launch_liquid_volume=bool(cfg.model_launch_liquid_volume))
            ops_c = calc._ops_cost_constants(a["ops_df"])
            markets, phases = a["markets"], a["phases"] or []
            pd_ = a["ctx"].phase_density_kg_per_L or {}
            s1.update(
                bulk_value_per_kg=float(a["bulk_value_per_kg"]),
                model_cargo_volume=bool(cfg.model_cargo_volume),
                phase_density=[(str(k), float(v)) for k, v in pd_.items()],
                max_mission_duration_yr=float(cfg.max_mission_duration_yr),
                model_launch_windows=bool(cfg.model_launch_windows),
                synodic_yr=float(a["ctx"].synodic_yr),
                model_rig_service_life=bool(cfg.model_rig_service_life),
                life_yr=float(ops_c[1]), max_trips_raw=float(ops_c[3]),
                model_rig_calendar_cadence=bool(cfg.model_rig_calendar_cadence),
                model_rig_trip_limit=bool(cfg.model_rig_trip_limit),
                market_mode=a["market_mode"] or calc._market_mode(cfg),
                has_markets=markets is not None,
                sell_surplus_at_discount=bool(cfg.sell_surplus_at_discount),
                surplus_price_fraction=float(cfg.surplus_price_fraction),
                phases=[(n, float(f), float(p), float(calc.phase_market_kg(markets, n)),
                         str(calc.phase_market_key(markets, n))) for n, f, p in phases],
                model_reliability=bool(cfg.model_reliability),
                reliability=(tuple(float(v) for v in calc._ops_reliability_constants(a["ops_df"]))
                             if cfg.model_reliability else (1.0, 0.0, 1.0, 1.0, 1.0)))
            nx = es_core.m3c2a_settle(*h, extra, s1, True, True)
            ref = rs_loop.run(**kw)
            if ref[0] != 0 and nx and nx[0] in ("shaped", "refuse", "recurse", "handback"):
                fr["next"] = nx
            return ref

    calc._ES_LOOP = Loop()
    import run_pipeline
    sys.argv = ["run_pipeline.py", "--stages", "4", "--rows", rows,
                "--workers", "1", "--output", out_dir] + rest
    try:
        run_pipeline.main()
    except SystemExit:
        pass
    mon.set_local_events(tool, CODE, 0)
    mon.set_events(tool, 0)
    mon.free_tool_id(tool)
    print()
    print("M3D     %(frames)d frames reached the delivered value (%(skipped)d skipped: "
          "an earlier repair answered): %(settled)d reached the cost prologue (%(names)d "
          "locals compared), %(refuse)d refused, %(recurse)d repaired; %(match)d as Python "
          "did, %(differ)d not" % n)
    print("BACK    " + (", ".join("%s %d" % kv for kv in sorted(back.items())) or "none"))
    for s_ in shown:
        print("   ", "; ".join(s_))
    if expect:
        print("PLANT", "CAUGHT" if n["differ"] else "MISSED")
        return 0 if n["differ"] else 1
    ok = n["frames"] > 0 and n["differ"] == 0 and n["settled"] > 0
    print("VERDICT", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def m3e(argv):
    """`--m3e OUT_DIR ROWS [--expect-defect] [--set F=V ...] [flags...]`: the cost
    prologue, the programme choice and the key, natively, from Python's own
    locals at the prologue's first line.  Every frame that reaches that line
    returns a key (or a full row) whose profit, gross and total must be the
    native key's, bit for bit, and a full row's programme must be the one the
    native ladder chose; a refusal returns None; a hand-back is counted by
    its reason."""
    expect = "--expect-defect" in argv
    argv = [x for x in argv if x != "--expect-defect"]
    if es_core.planted_defect() != expect:
        raise SystemExit("build mismatch: planted_defect()=%s, --expect-defect=%s"
                         % (es_core.planted_defect(), expect))
    out_dir, rows, rest = argv[0], argv[1], argv[2:]
    while rest and rest[0] == "--set":
        field, _, value = rest[1].partition("=")
        setattr(calc.CONFIG, field, ast.literal_eval(value))
        print("SET     %s = %r" % (field, getattr(calc.CONFIG, field)))
        rest = rest[2:]
    sys.path.insert(0, HERE)
    import capture_sections
    import verify_prologue
    secs = capture_sections.sections()
    pro_line = next(s[2] for s in secs if s[0].startswith("v1.17.2: the cost cascade"))
    n = dict(frames=0, keys=0, rows=0, refuse=0, match=0, differ=0, rated=0)
    back, shown, stack = {}, [], []
    mon = sys.monitoring
    tool = mon.PROFILER_ID
    mon.use_tool_id(tool, "verify_sections_m3e")

    def native(loc):
        cfg = loc["config"]
        mm = loc["market_mode"] or calc._market_mode(cfg)
        pkw = verify_prologue.prologue_inputs(
            loc["actual_cascade"], loc["vehicle"], loc["propellant"], loc["ops_df"], cfg,
            loc["mission_duration_yr"], loc["processing_power_watts"], loc["stay_yr"],
            loc["isru"], loc["ep_power_watts"], loc["power_source"], loc["cadence_yr"],
            loc["rig_trips"], 1.0, 1.0)
        body_kg = None
        if cfg.model_body_resource_budget:
            try:
                body_kg = float(loc["asteroid_row"].get("estimated_mass_kg"))
            except (TypeError, ValueError):
                body_kg = None
        mix = loc["payload_mix"]
        d = dict(
            model_rated_array_cost=bool(cfg.model_rated_array_cost),
            ep_w_per_kg=float(loc["ep_w_per_kg"]), base_w_per_kg=float(loc["base_w_per_kg"]),
            array_oversize_factor=float(loc["array_oversize_factor"]),
            power_source=str(loc["power_source"]),
            nre_amortization_missions=int(cfg.nre_amortization_missions),
            model_programme_calendar=bool(cfg.model_programme_calendar),
            optimise_programme_scale=bool(cfg.optimise_programme_scale),
            max_fleet_ships=int(cfg.max_fleet_ships),
            programme_search_steps=int(cfg.programme_search_steps),
            single_mission=mm == "single_mission",
            model_body_resource_budget=bool(cfg.model_body_resource_budget), body_kg=body_kg,
            feed_kg=float(loc["feed_kg"]), isru_feed_kg=float(loc["isru_feed_kg"]),
            resize_load=bool(loc["_resize_load"]),
            capacity_applies=bool(loc["capacity_applies"]),
            saturation_applies=bool(loc["saturation_applies"]),
            gross_base=float(loc["gross_base"]), m_payload=float(loc["m_payload"]),
            sale_terms=[(float(a), float(b), float(c), str(k)) for a, b, c, k in loc["sale_terms"]],
            payload_mix=[(str(k), float(v)) for k, v in (mix or {}).items()],
            phases=[(str(nm), float(p)) for nm, _f, p in (loc["phases"] or [])],
            beneficiate=bool(loc["beneficiate"]),
            price_engineered_hold=bool(cfg.price_engineered_hold),
            prune_dominated_rungs=bool(getattr(cfg, "prune_dominated_rungs", True)),
            on_profit=bool(calc._selects_on_profit(cfg.selection_objective)),
            mission_duration_yr=float(loc["mission_duration_yr"]),
            cadence_yr=float(loc["cadence_yr"]),
            p_launch=float(loc["p_launch"]), p_cruise=float(loc["p_cruise"]),
            p_first=float(loc["p_first"]), rel_alpha=float(loc["rel_alpha"]),
            p_mature=float(loc["p_mature"]),
            model_reliability=bool(cfg.model_reliability),
            model_reliability_growth=bool(cfg.model_reliability_growth),
            model_market_wave_clock=bool(cfg.model_market_wave_clock),
            surplus_frac=float(loc["surplus_frac"]), bound_rel=float(calc._BOUND_REL))
        return es_core.m3e_programme(pkw, d)

    def on_start(code, offset):
        stack.append({"nx": None})

    def on_line(code, line):
        if line != pro_line:
            return mon.DISABLE
        if stack and stack[-1]["nx"] is None:
            loc = sys._getframe(1).f_locals
            stack[-1]["nx"] = native(loc)
        return None

    def judge(fr, ret):
        nx = fr["nx"]
        if nx is None:
            return
        n["frames"] += 1
        if nx[0] == "handback":
            back[nx[1]] = back.get(nx[1], 0) + 1
            return
        if nx[0] == "refuse":
            n["refuse"] += 1
            ok = ret is None
        else:
            k = nx[1]
            ok = isinstance(ret, dict)
            if ok:
                n["keys" if "_target_ratio" in ret else "rows"] += 1
                for f in ("profit_usd", "gross_value_usd", "total_cost_usd"):
                    if bitsame.diffs(ret.get(f), k[f]):
                        ok = False
                        if len(shown) < 4:
                            shown.append("differ %s: python %r, rust %r" % (f, ret.get(f), k[f]))
                if "_target_ratio" not in ret:
                    for f, g in (("programme_missions", "best_n"), ("fleet_ships", "best_f"),
                                 ("programme_options_priced", "priced_count")):
                        if ret.get(f) != float(k[g]):
                            ok = False
                            if len(shown) < 4:
                                shown.append("differ %s: python %r, rust %r" % (f, ret.get(f), k[g]))
            elif len(shown) < 4:
                shown.append("rust keyed, python returned %s" % type(ret).__name__)
        n["match" if ok else "differ"] += 1

    def on_return(code, offset, retval):
        judge(stack.pop(), retval)

    def on_unwind(code, offset, exc):
        if code is CODE and stack:
            stack.pop()

    mon.register_callback(tool, mon.events.PY_START, on_start)
    mon.register_callback(tool, mon.events.PY_RETURN, on_return)
    mon.register_callback(tool, mon.events.PY_UNWIND, on_unwind)
    mon.register_callback(tool, mon.events.LINE, on_line)
    mon.set_local_events(tool, CODE, mon.events.PY_START | mon.events.PY_RETURN | mon.events.LINE)
    mon.set_events(tool, mon.events.PY_UNWIND)
    import run_pipeline
    sys.argv = ["run_pipeline.py", "--stages", "4", "--rows", rows,
                "--workers", "1", "--output", out_dir] + rest
    try:
        run_pipeline.main()
    except SystemExit:
        pass
    mon.set_local_events(tool, CODE, 0)
    mon.set_events(tool, 0)
    mon.free_tool_id(tool)
    print()
    print("M3E     %(frames)d frames reached the cost prologue: %(keys)d keys and %(rows)d "
          "full rows compared, %(refuse)d refused; %(match)d as Python did, %(differ)d not" % n)
    print("BACK    " + (", ".join("%s %d" % kv for kv in sorted(back.items())) or "none"))
    for s_ in shown:
        print("   ", s_)
    if expect:
        print("PLANT", "CAUGHT" if n["differ"] else "MISSED")
        return 0 if n["differ"] else 1
    ok = n["frames"] > 0 and n["differ"] == 0 and n["keys"] + n["rows"] > 0
    print("VERDICT", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def s1_dict(a):
    """What M3c's and M3d's sections read besides the loop's inputs, from a
    frame's own arguments (the replay of M3d builds the same)."""
    import pandas as pd
    cfg = a["config"]
    row = a["asteroid_row"]
    d = row.get("density_gcm3")
    vc = a["vehicle"].get(calc._VEHICLE_CONSTS_KEY) or calc._vehicle_consts(a["vehicle"])
    ops_c = calc._ops_cost_constants(a["ops_df"])
    markets, phases = a["markets"], a["phases"] or []
    pd_ = a["ctx"].phase_density_kg_per_L or {}
    return dict(
        density_gcm3=None if d is None or pd.isna(d) else float(d),
        fairing_m3=vc[0],
        model_isru_feed_budget=bool(cfg.model_isru_feed_budget),
        reclose_volume_capped_hold=bool(cfg.reclose_volume_capped_hold),
        density_kg_per_L=float(a["propellant"].get("density_kg_per_L") or 0.0),
        launch_capacity_rtol=float(getattr(cfg, "launch_capacity_rtol", 0.0)),
        repair_settled_overshoot=bool(getattr(cfg, "repair_settled_overshoot", False)),
        model_launch_liquid_volume=bool(cfg.model_launch_liquid_volume),
        bulk_value_per_kg=float(a["bulk_value_per_kg"]),
        model_cargo_volume=bool(cfg.model_cargo_volume),
        phase_density=[(str(k), float(v)) for k, v in pd_.items()],
        max_mission_duration_yr=float(cfg.max_mission_duration_yr),
        model_launch_windows=bool(cfg.model_launch_windows),
        synodic_yr=float(a["ctx"].synodic_yr),
        model_rig_service_life=bool(cfg.model_rig_service_life),
        life_yr=float(ops_c[1]), max_trips_raw=float(ops_c[3]),
        model_rig_calendar_cadence=bool(cfg.model_rig_calendar_cadence),
        model_rig_trip_limit=bool(cfg.model_rig_trip_limit),
        market_mode=a["market_mode"] or calc._market_mode(cfg),
        has_markets=markets is not None,
        sell_surplus_at_discount=bool(cfg.sell_surplus_at_discount),
        surplus_price_fraction=float(cfg.surplus_price_fraction),
        phases=[(n, float(f), float(p), float(calc.phase_market_kg(markets, n)),
                 str(calc.phase_market_key(markets, n))) for n, f, p in phases],
        model_reliability=bool(cfg.model_reliability),
        reliability=(tuple(float(v) for v in calc._ops_reliability_constants(a["ops_df"]))
                     if cfg.model_reliability else (1.0, 0.0, 1.0, 1.0, 1.0)))


def s2_dict(a):
    """The cost prologue's fixed keywords (its per-frame ones are set by Rust)
    and the programme choice's dials."""
    sys.path.insert(0, HERE)
    import verify_prologue
    cfg, ctx = a["config"], a["ctx"]
    mc0 = dict.fromkeys(("m_launch", "m_outbound_prop", "m_return_prop", "refinery_kg",
                         "isru_plant_kg", "m_dry_return", "m_tank_return", "m_tank_outbound",
                         "m_tps", "m_at_asteroid"), 0.0)
    s2 = verify_prologue.prologue_inputs(mc0, a["vehicle"], a["propellant"], a["ops_df"], cfg,
                                         0.0, rig_trips=(1, 1, None))
    body_kg = None
    if cfg.model_body_resource_budget:
        try:
            body_kg = float(a["asteroid_row"].get("estimated_mass_kg"))
        except (TypeError, ValueError):
            body_kg = None
    s2.update(
        on_profit=bool(calc._selects_on_profit(cfg.selection_objective)),
        model_rated_array_cost=bool(cfg.model_rated_array_cost),
        array_oversize_factor=float(ctx.array_oversize_factor),
        optimise_programme_scale=bool(cfg.optimise_programme_scale),
        max_fleet_ships=int(cfg.max_fleet_ships),
        programme_search_steps=int(cfg.programme_search_steps),
        model_body_resource_budget=bool(cfg.model_body_resource_budget), body_kg=body_kg,
        price_engineered_hold=bool(cfg.price_engineered_hold),
        prune_dominated_rungs=bool(getattr(cfg, "prune_dominated_rungs", True)),
        model_reliability_growth=bool(cfg.model_reliability_growth),
        model_market_wave_clock=bool(cfg.model_market_wave_clock),
        bound_rel=float(calc._BOUND_REL),
        beneficiation_recovery=float(cfg.beneficiation_recovery),
        max_concentration_ratio=float(cfg.max_concentration_ratio),
        concentration_search_steps=int(cfg.concentration_search_steps),
        search_concentration_past_purity=bool(cfg.search_concentration_past_purity),
        config_market_mode=calc._market_mode(cfg),
        combo_bound_applies=bool(calc._combo_bound_applies(cfg, a["market_mode"])))
    return s2


def extra_dict(a):
    """The loop's passthrough keywords, the knapsack's `cargo`, and both
    pairs of knapsack callbacks (they close over `beneficiate`)."""
    cfg, ctx = a["config"], a["ctx"]
    refinery, phases, row = a["refinery"], a["phases"], a["asteroid_row"]
    rec = cfg.beneficiation_recovery
    e = dict(passthrough(a))
    e.update(
        cargo=(refinery, phases, rec),
        relax_oscillating_sizing=bool(cfg.relax_oscillating_sizing))
    for tag, ben in (("ben", True), ("raw", False)):
        e["hold_refining_" + tag] = (lambda p, f, b=ben: calc._hold_refining(
            refinery, phases, p, f, b, rec))
        e["cargo_water_" + tag] = (lambda p, f, b=ben: calc._cargo_water_kg(
            row, phases, p, f, b, cfg, ctx.cargo_ice_frac))
    return e


KEY_FLOATS = ("profit_usd", "gross_value_usd", "total_cost_usd", "max_payload_kg")
KEY_INTS = ("settle_repairs", "sizing_damped")


def m3f(argv):
    """`--m3f OUT_DIR ROWS [--expect-defect] [--set F=V ...] [flags...]`: every
    frame of `_evaluate_combo_at_ratio`, evaluated natively from its own
    arguments to the key (`es_core.m3f_key`, every repair recursing in Rust),
    against what the frame returned: None for None; for a key or a full row,
    the six fields every chooser reads, bit for bit (and a key's candidate).
    A hand-back is counted by its reason.

    calc 1.49.4: the handles are calc's own (`calc._m3f_handles`, what the
    search evaluates its candidates from), and each frame's are also held to
    the ones built here independently (`HANDLES` counts any that differ; the
    knapsack callbacks are compared by what they answer, not by identity)."""
    expect = "--expect-defect" in argv
    argv = [x for x in argv if x != "--expect-defect"]
    if es_core.planted_defect() != expect:
        raise SystemExit("build mismatch: planted_defect()=%s, --expect-defect=%s"
                         % (es_core.planted_defect(), expect))
    out_dir, rows, rest = argv[0], argv[1], argv[2:]
    while rest and rest[0] == "--set":
        field, _, value = rest[1].partition("=")
        setattr(calc.CONFIG, field, ast.literal_eval(value))
        print("SET     %s = %r" % (field, getattr(calc.CONFIG, field)))
        rest = rest[2:]
    n = dict(frames=0, keys=0, rows=0, none=0, match=0, differ=0, rs_frames=0,
             handles=0, handles_differ=0)
    back, shown, stack = {}, [], []
    mon = sys.monitoring
    tool = mon.PROFILER_ID
    mon.use_tool_id(tool, "verify_sections_m3f")
    CB = ("hold_refining_ben", "hold_refining_raw", "cargo_water_ben", "cargo_water_raw")

    def same(x, y):
        """Equal value for value, floats by their bits."""
        if isinstance(x, dict) and isinstance(y, dict):
            return x.keys() == y.keys() and all(same(x[k], y[k]) for k in x)
        if isinstance(x, (tuple, list)) and isinstance(y, (tuple, list)):
            return type(x) is type(y) and len(x) == len(y) and all(map(same, x, y))
        if isinstance(x, float) or isinstance(y, float):
            return type(x) is type(y) and not bitsame.diffs(x, y)
        return type(x) is type(y) and x == y

    def on_start(code, offset):
        a = {k: v for k, v in sys._getframe(1).f_locals.items() if k in ARGS}
        run, body, combo, cand = handles(a)
        h = calc._m3f_handles(a["asteroid_row"], a["vehicle"], a["propellant"],
                              a["bulk_value_per_kg"], a["ops_df"], a["config"], a["phases"],
                              a["markets"], a["isru"], a["ctx"], a["market_mode"], a["refinery"])
        mine = (run, body, combo, extra_dict(a), s1_dict(a), s2_dict(a))
        ex_c, ex_m = dict(h[3]), dict(mine[3])
        ex_m["payload_cap_kg"] = None   # calc's is the top frame's; Rust sets each frame's
        # calc's is the top frame's here too: held to the config, then set to this
        # frame's, as Rust does for each frame it solves itself
        ok = h[0]["max_settle_repairs"] == calc._max_settle_repairs(a["config"])
        h = (dict(h[0], max_settle_repairs=run["max_settle_repairs"]),) + tuple(h[1:])
        ok &= all(same(x, y) for x, y in zip(h[:3] + h[4:], mine[:3] + mine[4:]))
        probe = (500.0, 1000.0)
        for k in CB:
            ok &= same(ex_c.pop(k)(*probe), ex_m.pop(k)(*probe))
        ok &= same(ex_c, ex_m)
        n["handles"] += 1
        if not ok:
            n["handles_differ"] += 1
            if len(shown) < 4:
                shown.append("calc._m3f_handles differs from the replay's")
        res = es_core.m3f_key(h[0], h[1], h[2], cand, h[3], h[4], h[5],
                              a["payload_cap_kg"], a["_repair_depth"], a["_damped_steps"],
                              a["_relax"], a["_resize_load"])
        stack.append(res)

    def judge(res, ret):
        n["frames"] += 1
        n["rs_frames"] += res[-1]
        if res[0] == "handback":
            back[res[1]] = back.get(res[1], 0) + 1
            return
        ok = True
        if res[0] == "none":
            n["none"] += 1
            ok = ret is None
            if not ok and len(shown) < 4:
                shown.append("rust None, python %s" % type(ret).__name__)
        elif not isinstance(ret, dict):
            ok = False
            if len(shown) < 4:
                shown.append("rust keyed, python returned %s" % type(ret).__name__)
        else:
            k = res[1]
            n["keys" if "_target_ratio" in ret else "rows"] += 1
            for f in KEY_FLOATS + (("_target_ratio",) if "_target_ratio" in ret else ()):
                if bitsame.diffs(float(ret.get(f)), k[f]):
                    ok = False
                    if len(shown) < 4:
                        shown.append("differ %s: python %r, rust %r" % (f, ret.get(f), k[f]))
            for f in KEY_INTS + (("_beneficiate",) if "_target_ratio" in ret else ()):
                if ret.get(f) != k[f]:
                    ok = False
                    if len(shown) < 4:
                        shown.append("differ %s: python %r, rust %r" % (f, ret.get(f), k[f]))
        n["match" if ok else "differ"] += 1

    def on_return(code, offset, retval):
        judge(stack.pop(), retval)

    def on_unwind(code, offset, exc):
        if code is CODE and stack:
            stack.pop()

    mon.register_callback(tool, mon.events.PY_START, on_start)
    mon.register_callback(tool, mon.events.PY_RETURN, on_return)
    mon.register_callback(tool, mon.events.PY_UNWIND, on_unwind)
    mon.set_local_events(tool, CODE, mon.events.PY_START | mon.events.PY_RETURN)
    mon.set_events(tool, mon.events.PY_UNWIND)
    import run_pipeline
    sys.argv = ["run_pipeline.py", "--stages", "4", "--rows", rows,
                "--workers", "1", "--output", out_dir] + rest
    try:
        run_pipeline.main()
    except SystemExit:
        pass
    mon.set_local_events(tool, CODE, 0)
    mon.set_events(tool, 0)
    mon.free_tool_id(tool)
    print()
    print("M3F     %(frames)d frames evaluated natively from their arguments (%(rs_frames)d "
          "Rust frames, recursions included): %(keys)d keys and %(rows)d full rows compared, "
          "%(none)d None; %(match)d as Python did, %(differ)d not" % n)
    print("BACK    " + (", ".join("%s %d" % kv for kv in sorted(back.items())) or "none"))
    print("HANDLES %(handles)d frames' calc._m3f_handles held to the replay's: "
          "%(handles_differ)d differ" % n)
    for s_ in shown:
        print("   ", s_)
    if expect:
        print("PLANT", "CAUGHT" if n["differ"] else "MISSED")
        return 0 if n["differ"] else 1
    ok = (n["frames"] > 0 and n["differ"] == 0 and n["keys"] + n["rows"] > 0
          and n["handles_differ"] == 0)
    print("VERDICT", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    mode, rest = sys.argv[1], sys.argv[2:]
    sys.exit({"--m3a": m3a, "--m3a-fuzz": m3a_fuzz, "--m3b": m3b, "--m3c1": m3c1, "--m3c2a": m3c2a, "--m3c2b": m3c2b, "--m3d": m3d, "--m3e": m3e, "--m3f": m3f}[mode](rest))
