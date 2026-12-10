# -*- coding: utf-8 -*-
"""M2 of RATIO_SEARCH.md: Rust's `_mission_cost_prologue` against Python's.

    python rust/es_core/verify_prologue.py --capture PKL OUT_DIR ROWS [--set F=V ...] [run_pipeline flags...]
    python rust/es_core/verify_prologue.py --replay PKL [PKL ...] [--expect-defect]
    python rust/es_core/verify_prologue.py --fuzz PKL [PKL ...] [--n N]

--capture runs Stage 4 in-process (Python mode, one worker; OUT_DIR holds
Stage 1-3 outputs and is written to) and records, for every call of
`calc._mission_cost_prologue`, the inputs the Rust port reads
(`prologue_inputs`, the Python function's own conversions applied to the
call's own arguments) and the 43-slot tuple Python returned.

--replay feeds every record to `es_core.mission_cost_prologue` and holds its
answer to Python's with `bitsame` (types, ints, bools, float bit patterns,
every slot).  A hand-back (None) is counted by whether Python's answer holds a
NaN (expected: NaN payloads are not portable) or not (an unexplained
hand-back, which fails).  With --expect-defect (a `planted_prologue_defect`
build) it exits 0 only if the plant is CAUGHT.

--fuzz perturbs captured inputs hostilely (zeros, negatives, huge, NaN and
infinite floats, every branch flag flipped, the repeat manifest's keys
removed) and asks Python's own function for the truth on the same inputs.
Rust must equal it wherever it answers, must not answer where Python raises,
and may hand back only where Python raised or answered with a NaN.
"""
import copy
import inspect
import math
import os
import pickle
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, REPO)
os.chdir(REPO)
os.environ["ECONOMICSPACE_RUST"] = "0"
import modules.calc as calc   # noqa: E402
import bitsame                # noqa: E402
import es_core                # noqa: E402

ORIG = calc._mission_cost_prologue
SIG = inspect.signature(ORIG)


def prologue_inputs(mass_cascade, vehicle, propellant, ops_df, config,
                    mission_duration_yr, processing_power_w=0.0, stay_yr=0.0,
                    isru_return=None, ep_power_w=0.0, power_source="solar",
                    cadence_yr=None, rig_trips=None, plant_rated_per_w=1.0,
                    ep_rated_per_w=1.0):
    """The keywords `es_core.mission_cost_prologue` reads: each value is what
    Python's `_mission_cost_prologue` reads, after the conversion it applies
    (`float()`, `.get(..., default)`, truthiness), or the raw value where it
    applies none (a passthrough slot, held to its exact type by Rust)."""
    mc = mass_cascade
    arch = calc.delivery_architecture(config.delivery_destination)
    return dict(
        ops=calc._ops_cost_constants(ops_df),
        m_launch=float(mc["m_launch"]),
        m_outbound_prop=float(mc["m_outbound_prop"]),
        m_return_prop=float(mc["m_return_prop"]),
        refinery_kg=float(mc.get("refinery_kg", 0.0)),
        isru_plant_kg=float(mc.get("isru_plant_kg", 0.0)),
        m_dry_return=float(mc.get("m_dry_return", config.return_vehicle_dry_kg)),
        m_tank_return=float(mc.get("m_tank_return", 0.0)),
        m_tank_outbound=float(mc.get("m_tank_outbound", 0.0)),
        m_tps=float(mc.get("m_tps", 0.0)),
        m_at_asteroid_strict=(float(mc["m_at_asteroid"]) if "m_at_asteroid" in mc else None),
        m_tank_outbound_strict=(float(mc["m_tank_outbound"]) if "m_tank_outbound" in mc else None),
        usd_per_kg_to_leo=float(vehicle["usd_per_kg_to_leo"]),
        tanker_flights=int(vehicle.get("tanker_flights_for_escape", 0) or 0),
        list_price_usd=float(vehicle.get("list_price_usd", 0.0) or 0.0),
        cost_per_kg_prop=float(propellant["cost_usd_per_kg"]),
        mission_duration_yr=mission_duration_yr,
        processing_power_w=float(processing_power_w),
        stay_yr=stay_yr,
        isru_return=bool(config.use_isru_return_propellant if isru_return is None
                         else isru_return),
        ep_power_w=float(ep_power_w),
        power_is_rtg=(power_source == "rtg"),
        cadence_yr=(None if cadence_yr is None else float(cadence_yr)),
        rig_trips=rig_trips,
        plant_rated_per_w=float(plant_rated_per_w),
        ep_rated_per_w=float(ep_rated_per_w),
        needs_lander=bool(arch.get("needs_lander")),
        returns_to_earth=bool(arch["returns_to_earth"]),
        charge_insurance=bool(config.charge_insurance),
        charge_tanker_flights=bool(config.charge_tanker_flights),
        escape_direct_launch=bool(getattr(config, "escape_direct_launch", False)),
        charge_faa_event_fee=bool(config.charge_faa_event_fee),
        isru_processing_usd_per_kg=float(config.isru_processing_usd_per_kg),
        mining_hardware_kg=float(config.mining_hardware_kg),
        nre_recurring_overlap_fraction=float(config.nre_recurring_overlap_fraction),
        contingency_fraction=config.contingency_fraction,
        apply_wacc_compounding=bool(config.apply_wacc_compounding),
        model_repeat_manifest=bool(config.model_repeat_manifest),
        model_learning_curve=bool(config.model_learning_curve),
        learning_curve_rate=config.learning_curve_rate,
        model_programme_calendar=config.model_programme_calendar,
        nre_amortization_missions=config.nre_amortization_missions,
        model_rig_calendar_cadence=config.model_rig_calendar_cadence,
    )


def has_nan(t):
    if isinstance(t, float):
        return math.isnan(t)
    if isinstance(t, (tuple, list)):
        return any(has_nan(v) for v in t)
    return False


def capture(argv):
    pkl, out_dir, rows = argv[0], argv[1], argv[2]
    rest = argv[3:]
    import ast
    while rest and rest[0] == "--set":
        field, _, value = rest[1].partition("=")
        setattr(calc.CONFIG, field, ast.literal_eval(value))
        print("SET     %s = %r" % (field, getattr(calc.CONFIG, field)))
        rest = rest[2:]
    recs, cap = [], 150_000

    def wrapped(*a, **k):
        res = ORIG(*a, **k)
        if len(recs) < cap:
            b = SIG.bind(*a, **k)
            recs.append((prologue_inputs(*b.args, **b.kwargs), res))
        return res

    calc._mission_cost_prologue = wrapped
    import run_pipeline
    sys.argv = ["run_pipeline.py", "--stages", "4", "--rows", rows,
                "--workers", "1", "--output", out_dir] + rest
    try:
        run_pipeline.main()
    except SystemExit:
        pass
    with open(pkl, "wb") as fh:
        pickle.dump(recs, fh, protocol=5)
    print("CAPTURED %d prologue calls -> %s" % (len(recs), pkl))
    return 0 if recs else 1


def load(paths):
    out = []
    for p in paths:
        with open(p, "rb") as fh:
            out += pickle.load(fh)
    return out


def replay(argv):
    expect = "--expect-defect" in argv
    paths = [a for a in argv if not a.startswith("--")]
    if es_core.planted_defect() != expect:
        raise SystemExit("build mismatch: planted_defect()=%s, --expect-defect=%s"
                         % (es_core.planted_defect(), expect))
    recs = load(paths)
    n = dict(calls=len(recs), match=0, mismatch=0, back_nan=0, back_unexplained=0)
    shown = []
    for kw, py in recs:
        rs = es_core.mission_cost_prologue(**kw)
        if rs is None:
            n["back_nan" if has_nan(py) else "back_unexplained"] += 1
            continue
        d = bitsame.diffs(py, rs, "prologue")
        if d:
            n["mismatch"] += 1
            if len(shown) < 3:
                shown.append(d[:4])
        else:
            n["match"] += 1
    paths_seen = {k: sum(1 for kw, _ in recs if kw[k]) for k in
                  ("isru_return", "power_is_rtg", "needs_lander", "returns_to_earth",
                   "charge_insurance", "apply_wacc_compounding",
                   "model_repeat_manifest", "model_learning_curve")}
    print("REPLAY  %(calls)d calls: %(match)d identical, %(mismatch)d differing, "
          "handed back %(back_nan)d with a NaN in Python's answer, "
          "%(back_unexplained)d unexplained" % n)
    print("PATHS   " + ", ".join("%s %d" % kv for kv in paths_seen.items()))
    for d in shown:
        print("   ", "; ".join(d))
    if expect:
        print("PLANT", "CAUGHT" if n["mismatch"] else "MISSED")
        return 0 if n["mismatch"] else 1
    ok = n["calls"] > 0 and n["mismatch"] == 0 and n["back_unexplained"] == 0
    print("VERDICT", "PASS" if ok else "FAIL")
    return 0 if ok else 1


HOSTILE = (0.0, -0.0, -1.0, 1e-300, 1e300, -1e300, float("nan"), float("inf"),
           float("-inf"), 2.0 ** 53, 7.5)
FLOAT_KEYS = ("m_launch", "m_outbound_prop", "m_return_prop", "refinery_kg",
              "isru_plant_kg", "m_dry_return", "m_tank_return", "m_tps",
              "usd_per_kg_to_leo", "list_price_usd", "cost_per_kg_prop",
              "mission_duration_yr", "processing_power_w", "stay_yr", "ep_power_w",
              "plant_rated_per_w", "ep_rated_per_w", "isru_processing_usd_per_kg",
              "mining_hardware_kg", "nre_recurring_overlap_fraction",
              "contingency_fraction", "learning_curve_rate", "m_at_asteroid_strict")
FLAG_KEYS = ("isru_return", "power_is_rtg", "charge_insurance", "charge_tanker_flights",
             "escape_direct_launch", "apply_wacc_compounding", "model_repeat_manifest",
             "model_learning_curve")


def oracle(kw, base_config):
    """Python's own `_mission_cost_prologue` on exactly these inputs:
    ('ok', tuple) or ('raised', name).  The ops constants and the destination
    are injected; everything else is built back into the shapes it reads."""
    mc = {"m_launch": kw["m_launch"], "m_outbound_prop": kw["m_outbound_prop"],
          "m_return_prop": kw["m_return_prop"], "refinery_kg": kw["refinery_kg"],
          "isru_plant_kg": kw["isru_plant_kg"], "m_dry_return": kw["m_dry_return"],
          "m_tank_return": kw["m_tank_return"], "m_tps": kw["m_tps"]}
    if kw["m_tank_outbound_strict"] is not None:
        mc["m_tank_outbound"] = kw["m_tank_outbound_strict"]
    if kw["m_at_asteroid_strict"] is not None:
        mc["m_at_asteroid"] = kw["m_at_asteroid_strict"]
    vehicle = {"usd_per_kg_to_leo": kw["usd_per_kg_to_leo"],
               "tanker_flights_for_escape": kw["tanker_flights"],
               "list_price_usd": kw["list_price_usd"], "country": "", "operator": ""}
    propellant = {"cost_usd_per_kg": kw["cost_per_kg_prop"]}
    cfg = copy.copy(base_config)
    dest = next((d for d, a in calc.DELIVERY_ARCHITECTURES.items()
                 if bool(a.get("needs_lander")) == kw["needs_lander"]
                 and bool(a["returns_to_earth"]) == kw["returns_to_earth"]), None)
    if dest is None:
        return ("skip", None)
    for k in ("charge_insurance", "charge_tanker_flights", "escape_direct_launch",
              "charge_faa_event_fee", "isru_processing_usd_per_kg", "mining_hardware_kg",
              "nre_recurring_overlap_fraction", "contingency_fraction",
              "apply_wacc_compounding", "model_repeat_manifest", "model_learning_curve",
              "learning_curve_rate", "model_programme_calendar",
              "nre_amortization_missions", "model_rig_calendar_cadence"):
        setattr(cfg, k, kw[k])
    cfg.delivery_destination = dest
    saved = calc._ops_cost_constants
    calc._ops_cost_constants = lambda _df: kw["ops"]
    try:
        return ("ok", ORIG(mc, vehicle, propellant, None, cfg, kw["mission_duration_yr"],
                           processing_power_w=kw["processing_power_w"],
                           stay_yr=kw["stay_yr"], isru_return=kw["isru_return"],
                           ep_power_w=kw["ep_power_w"],
                           power_source="rtg" if kw["power_is_rtg"] else "solar",
                           cadence_yr=kw["cadence_yr"], rig_trips=kw["rig_trips"],
                           plant_rated_per_w=kw["plant_rated_per_w"],
                           ep_rated_per_w=kw["ep_rated_per_w"]))
    except Exception as e:     # noqa: BLE001  (Python's raise is the answer)
        return ("raised", type(e).__name__)
    finally:
        calc._ops_cost_constants = saved


def fuzz(argv):
    paths = [a for a in argv if not a.startswith("--") and not a.isdigit()]
    count = int(argv[argv.index("--n") + 1]) if "--n" in argv else 100_000
    recs = load(paths)
    rnd = random.Random(20261209)
    base = calc.CONFIG
    n = dict(cases=0, match=0, mismatch=0, answered_where_raised=0,
             back_raised=0, back_nan=0, back_pow_inf=0, back_unexplained=0, skipped=0)
    shown = []
    for _ in range(count):
        kw = dict(rnd.choice(recs)[0])
        for _k in range(rnd.randint(1, 4)):
            r = rnd.random()
            if r < 0.6:
                kw[rnd.choice(FLOAT_KEYS)] = rnd.choice(HOSTILE)
            elif r < 0.9:
                f = rnd.choice(FLAG_KEYS)
                kw[f] = not kw[f]
            elif r < 0.95:
                kw["m_tank_outbound_strict"] = None
                kw["m_tank_outbound"] = 0.0
            else:
                kw["needs_lander"], kw["returns_to_earth"] = rnd.choice(
                    [(False, False), (False, True), (True, False), (True, True)])
        if kw["m_at_asteroid_strict"] is None and rnd.random() < 0.5:
            kw["m_at_asteroid_strict"] = rnd.choice(HOSTILE)
        kind, py = oracle(kw, base)
        if kind == "skip":
            n["skipped"] += 1
            continue
        n["cases"] += 1
        rs = es_core.mission_cost_prologue(**kw)
        if kind == "raised":
            if rs is None:
                n["back_raised"] += 1
            else:
                n["answered_where_raised"] += 1
            continue
        if rs is None:
            # `**` with an infinite exponent: Python answers (inf or 0.0),
            # `py_pow` hands it back by design; no mission is that long
            pow_inf = (kw["apply_wacc_compounding"]
                       and not (isinstance(kw["mission_duration_yr"], float)
                                and math.isfinite(kw["mission_duration_yr"])))
            n["back_nan" if has_nan(py) else "back_pow_inf" if pow_inf
              else "back_unexplained"] += 1
            if not has_nan(py) and not pow_inf and len(shown) < 3:
                shown.append(["handed back, unexplained: " + ", ".join(
                    "%s=%r" % (k, kw[k]) for k in FLOAT_KEYS)])
            continue
        d = bitsame.diffs(py, rs, "prologue")
        if d:
            n["mismatch"] += 1
            if len(shown) < 3:
                shown.append(d[:4])
        else:
            n["match"] += 1
    print("FUZZ    %(cases)d cases (%(skipped)d skipped: no destination has those flags): "
          "%(match)d identical, %(mismatch)d differing, %(answered_where_raised)d "
          "answered where Python raised; handed back %(back_raised)d where Python "
          "raised, %(back_nan)d where it answered a NaN, %(back_pow_inf)d on `**` "
          "with an infinite exponent, %(back_unexplained)d unexplained" % n)
    for d in shown:
        print("   ", "; ".join(d))
    ok = (n["cases"] > 0 and n["mismatch"] == 0 and n["answered_where_raised"] == 0
          and n["match"] > 0 and n["back_unexplained"] == 0)
    print("VERDICT", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    mode, rest = sys.argv[1], sys.argv[2:]
    sys.exit({"--capture": capture, "--replay": replay, "--fuzz": fuzz}[mode](rest))
