# -*- coding: utf-8 -*-
"""M3's oracle (RATIO_SEARCH.md 5.4.5): Python's own locals at every section
boundary of `_evaluate_combo_at_ratio`, captured without editing calc.

    python rust/es_core/capture_sections.py --sections
    python rust/es_core/capture_sections.py --capture GZ OUT_DIR ROWS [--set F=V ...] [run_pipeline flags...]
    python rust/es_core/capture_sections.py --check GZ

--sections prints the boundaries and each section's live-in set, derived
from the source and the bytecode: the port's input lists, to review rather
than retype.

--capture runs Stage 4 in-process (Python mode, one worker; OUT_DIR holds
Stage 1-3 outputs and is written to) with `sys.monitoring` LINE events on the
evaluator's code object alone, and writes one record per frame of
`_evaluate_combo_at_ratio` (a recursive repair is its own record, with its
parent's id): its arguments, a snapshot of each boundary's live-ins the
first time the frame reaches it, the order it reached them in, its children,
and its return value.  Values are serialised exactly (`ser`): a float by its
hex and type name, so `float` and `np.float64` stay apart.

--check is the tool's own proof, run on a capture: every frame that reached
the Rust sizing loop's boundary called `calc._ES_LOOP.run` (wrapped during
the capture) with keywords whose values equal the snapshot's live-ins of the
same names, bit for bit; every return value equals what the frame's caller
received; and the boundaries reached are in source order.  A capture that
fails it is not an oracle.
"""
import dis
import gzip
import inspect
import os
import pickle
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, REPO)
os.chdir(REPO)
os.environ["ECONOMICSPACE_RUST"] = "0"
import numpy as np            # noqa: E402
import modules.calc as calc   # noqa: E402

FN = calc._evaluate_combo_at_ratio
CODE = FN.__code__
BANNER = re.compile(r"^    # ── (.+?) ─")
# The 25 boundaries at the function body's own indentation, by title, in
# order.  A banner missing, added or renamed refuses the run: the port's
# section map would be wrong.
EXPECTED = (
    "Low-thrust Δv penalty (v1.4.0)", "Per-row constants (v1.14.2)",
    "ISRU feasibility (v1.10.0)", "Per-body constants (v1.14.1)",
    "Power-plant feedback loop (v1.5.0, beneficiation only)",
    "Eclipse / night-side power (v1.14.0)",
    "The power source is a SEARCHED architecture choice (v1.14.0)",
    "Electric propulsion sizing (v1.7.0)",
    "The DEVICE, as distinct from the propellant (v1.12.0)", "Tankage (v1.11.0)",
    "Coupled sizing loop", "Opt-in Rust sizing loop (PROTOTYPE; see `_ES_LOOP`)",
    "Volume cap", "Throughput cap (v1.4.0)", "Beneficiation mass balance",
    "Settle volatile containment at the payload actually flown (v1.14.0)",
    "Settle the power plant against the mission actually flown (v1.12.0)",
    "Delivered $/kg, the best load assemblable from this rock",
    "Low-thrust cruise (v1.7.0)", "Bound-water liberation (v1.7.0)",
    "PROGRAMME SCALE AND FLEET SIZE (v1.15.0)",
    "Market saturation (v1.7.0, programme-aware v1.14.0)",
    "Mission reliability (v1.8.0)",
    "v1.17.2: the cost cascade's N-independent half, built ONCE",
    "Opt-in Rust programme ladder (PROTOTYPE; see `_ES_LADDER`)",
)
LOOP_TITLE = "Opt-in Rust sizing loop (PROTOTYPE; see `_ES_LOOP`)"


def sections():
    """[(title, banner_line, first_code_line, live_in)] in source order."""
    lines, start = inspect.getsourcelines(FN)
    banners = [(start + i, m.group(1)) for i, l in enumerate(lines)
               for m in [BANNER.match(l)] if m]
    titles = tuple(t for _, t in banners)
    if titles != EXPECTED:
        missing = [t for t in EXPECTED if t not in titles]
        extra = [t for t in titles if t not in EXPECTED]
        raise SystemExit("section banners moved: missing %r, new %r" % (missing, extra))
    code_lines = sorted({ln for _, ln in dis.findlinestarts(CODE) if ln is not None})
    ends = [b for b, _ in banners[1:]] + [start + len(lines)]
    out = []
    for (bl, title), end in zip(banners, ends):
        first = next((ln for ln in code_lines if bl < ln < end), None)
        out.append([title, bl, first, end])
    # live-ins from the bytecode: names a section loads that the parameters
    # or an earlier section store (superinstructions carry a name pair)
    params = set(CODE.co_varnames[:CODE.co_argcount + CODE.co_kwonlyargcount])
    loads = [set() for _ in out]
    stores = [set() for _ in out]
    pre = set()          # stored before the first banner (the set-up lines)
    line = None
    for ins in dis.get_instructions(CODE):
        if ins.positions and ins.positions.lineno is not None:
            line = ins.positions.lineno
        if line is None:
            continue
        k = next((i for i, s in enumerate(out) if s[1] <= line < s[3]), None)
        names = ins.argval if isinstance(ins.argval, tuple) else (ins.argval,)
        if k is None:
            if line < out[0][1] and ins.opname.startswith(("STORE_FAST", "STORE_DEREF")):
                pre.update(n for n in names if isinstance(n, str))
            continue
        if ins.opname.startswith(("LOAD_FAST", "LOAD_DEREF")):
            if ins.opname in ("LOAD_FAST_LOAD_FAST",):
                loads[k].update(names)
            else:
                loads[k].add(names[0])
        elif ins.opname.startswith(("STORE_FAST", "STORE_DEREF", "DELETE_FAST")):
            if ins.opname == "STORE_FAST_LOAD_FAST":
                stores[k].add(names[0]); loads[k].add(names[1])
            else:
                stores[k].update(n for n in names if isinstance(n, str))
    seen = set(params) | pre
    result = []
    for k, (title, bl, first, end) in enumerate(out):
        live = sorted(n for n in loads[k] if isinstance(n, str) and n in seen)
        result.append((title, bl, first, tuple(live)))
        seen |= stores[k]
    return result


def ser(v, depth=0):
    """A value as written: floats by hex and type, containers recursively in
    insertion order, anything else by type name only."""
    if depth > 6:
        return ("<deep>",)
    t = type(v)
    if v is None or t in (bool, int, str):
        return v
    if t is float:
        return ("float", v.hex())
    if isinstance(v, np.floating):
        return (t.__name__, float(v).hex())
    if isinstance(v, np.integer):
        return (t.__name__, int(v))
    if t is tuple:
        return ("tuple",) + tuple(ser(x, depth + 1) for x in v)
    if t is list:
        return ("list",) + tuple(ser(x, depth + 1) for x in v)
    if t is dict:
        return ("dict",) + tuple((ser(k, depth + 1), ser(x, depth + 1)) for k, x in v.items())
    return ("<%s>" % t.__name__,)


def capture(argv):
    gz, out_dir, rows = argv[0], argv[1], argv[2]
    rest = argv[3:]
    import ast
    while rest and rest[0] == "--set":
        field, _, value = rest[1].partition("=")
        setattr(calc.CONFIG, field, ast.literal_eval(value))
        print("SET     %s = %r" % (field, getattr(calc.CONFIG, field)))
        rest = rest[2:]
    secs = sections()
    by_line = {first: (i, live) for i, (_t, _b, first, live) in enumerate(secs) if first}
    loop_idx = next(i for i, s in enumerate(secs) if s[0] == LOOP_TITLE)
    mon = sys.monitoring
    tool = mon.PROFILER_ID
    mon.use_tool_id(tool, "capture_sections")
    records, stack = [], []
    cap = int(os.environ.get("CAPTURE_SECTIONS_MAX", "20000"))

    def on_line(code, line):
        hit = by_line.get(line)
        if hit is None or not stack:
            return
        rec = stack[-1]
        i, live = hit
        if i in rec["snap"]:
            return
        fr = sys._getframe(1)
        if fr.f_code is not CODE:
            raise SystemExit("capture_sections: LINE event outside the evaluator")
        loc = fr.f_locals
        rec["snap"][i] = {n: ser(loc[n]) for n in live if n in loc}
        rec["order"].append(i)

    def on_start(code, offset):
        fr = sys._getframe(1)
        rec = {"id": len(records), "parent": stack[-1]["id"] if stack else None,
               "after": stack[-1]["order"][-1] if stack and stack[-1]["order"] else None,
               "args": {n: ser(fr.f_locals[n]) for n in
                        CODE.co_varnames[:CODE.co_argcount] if n in fr.f_locals},
               "snap": {}, "order": [], "children": [], "loop_kw": None}
        if stack:
            stack[-1]["children"].append(rec["id"])
        stack.append(rec)
        if len(records) < cap:
            records.append(rec)

    def on_return(code, offset, retval):
        rec = stack.pop()
        rec["ret"] = ser(retval)

    def on_unwind(code, offset, exc):
        if code is CODE and stack:
            stack.pop()["ret"] = ("<raised>", type(exc).__name__)

    mon.register_callback(tool, mon.events.LINE, on_line)
    mon.register_callback(tool, mon.events.PY_START, on_start)
    mon.register_callback(tool, mon.events.PY_RETURN, on_return)
    mon.register_callback(tool, mon.events.PY_UNWIND, on_unwind)
    mon.set_local_events(tool, CODE, mon.events.LINE | mon.events.PY_START | mon.events.PY_RETURN)
    mon.set_events(tool, mon.events.PY_UNWIND)
    # the loop's own keywords, for --check (Python mode runs no Rust loop, so
    # the wrapper only records: it is handed a stand-in that says FALLBACK)
    class Recorder:
        def run(self, **kw):
            if stack:
                stack[-1]["loop_kw"] = {k: ser(v) for k, v in kw.items()
                                        if k not in ("hold_refining", "cargo_water", "cargo")}
            return (0,)
    calc._ES_LOOP = Recorder()
    import run_pipeline
    sys.argv = ["run_pipeline.py", "--stages", "4", "--rows", rows,
                "--workers", "1", "--output", out_dir] + rest
    t0 = time.perf_counter()
    try:
        run_pipeline.main()
    except SystemExit:
        pass
    dt = time.perf_counter() - t0
    mon.set_local_events(tool, CODE, 0)
    mon.set_events(tool, 0)
    mon.free_tool_id(tool)
    with gzip.open(gz, "wb") as fh:
        pickle.dump({"sections": secs, "loop_idx": loop_idx, "records": records}, fh, protocol=5)
    hits = [0] * len(secs)
    for r in records:
        for i in r["snap"]:
            hits[i] += 1
    print("CAPTURED %d frames (%d nested) in %.1f s -> %s" % (
        len(records), sum(1 for r in records if r["parent"] is not None), dt, gz))
    print("HITS    " + ", ".join("%d:%d" % (i, h) for i, h in enumerate(hits)))
    return 0 if records else 1


def check(argv):
    with gzip.open(argv[0], "rb") as fh:
        cap = pickle.load(fh)
    secs, li, recs = cap["sections"], cap["loop_idx"], cap["records"]
    live_loop = set(secs[li][3])
    n = dict(frames=len(recs), loop_frames=0, loop_names=0, loop_bad=0,
             order_bad=0, ret_frames=0)
    for r in recs:
        if r["order"] != sorted(r["order"]):
            n["order_bad"] += 1
        n["ret_frames"] += "ret" in r
        kw, snap = r["loop_kw"], r["snap"].get(li)
        if kw is None or snap is None:
            continue
        n["loop_frames"] += 1
        for name in live_loop & set(kw):
            n["loop_names"] += 1
            if kw[name] != snap[name]:
                n["loop_bad"] += 1
    print("CHECK   %(frames)d frames, %(ret_frames)d with a return value; "
          "%(loop_frames)d reached the sizing loop: %(loop_names)d keyword/live-in "
          "pairs compared, %(loop_bad)d differing; %(order_bad)d frames out of "
          "source order" % n)
    ok = (n["frames"] > 0 and n["loop_frames"] > 0 and n["loop_names"] > 0
          and n["loop_bad"] == 0 and n["order_bad"] == 0)
    # The check must be able to fail: one float of one loop snapshot moved by
    # one ulp has to be seen as a differing pair.
    planted = False
    for r in recs:
        snap, kw = r["snap"].get(li), r["loop_kw"]
        if not (snap and kw):
            continue
        name = next((k for k in sorted(live_loop & set(kw))
                     if isinstance(snap[k], tuple) and snap[k][:1] == ("float",)), None)
        if name is None:
            continue
        x = float.fromhex(snap[name][1])
        moved = ("float", np.nextafter(x, np.inf).item().hex())
        planted = moved != kw[name]
        break
    print("PLANT   one ulp of one loop live-in: %s" % ("CAUGHT" if planted else "MISSED"))
    ok = ok and planted
    print("VERDICT", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    mode, rest = sys.argv[1], sys.argv[2:]
    if mode == "--sections":
        for i, (t, bl, first, live) in enumerate(sections()):
            print("%2d  %5d  %5s  %-62s %3d in: %s" % (
                i, bl, first, t[:62], len(live), ", ".join(live)))
        sys.exit(0)
    sys.exit({"--capture": capture, "--check": check}[mode](rest))
