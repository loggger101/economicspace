# -*- coding: utf-8 -*-
"""Plants for the key-only search (calc 1.49.1, M0 of RATIO_SEARCH.md).

    python rust/es_core/gate/plants/keyonly_plant.py MODE OUT_DIR ROWS [run_pipeline flags...]

Runs Stage 4 in-process, one worker (OUT_DIR must hold Stage 1-3 outputs and
is written to).  MODE is one of:

  --winner       every key-only result's `profit_usd` one ulp up.  The winner
                 self-check must raise on an asteroid that has a winner.
                 Exit 0 only if it did (the plant was CAUGHT).
  --loser        every key-only result that concentrates made far worse
                 (`total_cost_usd` x 1e3, profit recomputed), self-check
                 counting rather than raising.  Each asteroid is also searched
                 unplanted, and the rows compared.  Exit 0 only if at least one
                 row DIFFERS with the self-check SILENT on it: a key wrong LOW
                 that the self-check cannot see, which is why the gate needs
                 e2e and the shadow and not the self-check alone.
  --audit        the totals audit on: every key-only candidate is also priced
                 in full and its total and gross held to the key's.  Exit 0
                 only if candidates were audited and none differed.
  --audit-plant  the same audit with every totals-only tail one ulp high.
                 Exit 0 only if the audit CAUGHT it.  Run it with
                 ECONOMICSPACE_RUST=0: in Rust mode the ladder's self-check
                 catches the plant first and fails the run at its end.

The mode (Python or Rust) is whatever ECONOMICSPACE_RUST resolves to.  Since
calc 1.49.4 a key-only candidate (and since 1.49.5 a combo's whole search) is
answered by an `es_core.M3fHandle`, which runs none of the Python wrapped
here, so the plant is also applied to every key a handle answers
(`_m3f_handle` returns a proxy); without that both plants hit nothing.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))   # bitsame
os.chdir(REPO)
import modules.calc as calc   # noqa: E402
import bitsame                # noqa: E402

MODES = ("--winner", "--loser", "--audit", "--audit-plant")
if len(sys.argv) < 4 or sys.argv[1] not in MODES:
    raise SystemExit(__doc__)
mode, out_dir, rows, flags = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]

ORIG_EVAL = calc._evaluate_combo_at_ratio
ORIG_AST = calc.evaluate_asteroid
ORIG_TAIL = calc._mission_cost_tail
plant = {"on": True, "hits": 0}
n = {"rows": 0, "raised": 0, "differ": 0, "silent_differ": 0,
     "fired": 0, "winners": 0}


def plant_key(res):
    """The plant, applied to one key-only answer (a key dict or None)."""
    if not plant["on"] or res is None:
        return res
    if mode == "--winner":
        res["profit_usd"] = math.nextafter(res["profit_usd"], math.inf)
        plant["hits"] += 1
    elif mode == "--loser" and res["_beneficiate"]:
        res["total_cost_usd"] = res["total_cost_usd"] * 1e3
        res["profit_usd"] = res["gross_value_usd"] - res["total_cost_usd"]
        plant["hits"] += 1
    return res


def planted_eval(*a, **kw):
    res = ORIG_EVAL(*a, **kw)
    if not kw.get("key_only"):
        return res
    return plant_key(res)


ORIG_HANDLE = getattr(calc, "_m3f_handle", None)


class PlantedHandle:
    """A real `M3fHandle` whose keys carry the plant."""

    def __init__(self, h):
        self.h = h

    def _planted(self, res):
        if res[0] == "key":
            plant_key(res[1])
        return res

    def key(self, *a, **k):
        return self._planted(self.h.key(*a, **k))

    def search(self, *a, **k):
        return self._planted(self.h.search(*a, **k))

    def __getattr__(self, name):
        # Every other method (M5's `.bound`, `.inexact`) is the real one's.
        return getattr(self.h, name)


def planted_handle(*a, **kw):
    return PlantedHandle(ORIG_HANDLE(*a, **kw))


def planted_tail(*a, **kw):
    out = ORIG_TAIL(*a, **kw)
    if plant["on"] and kw.get("totals_only"):
        plant["hits"] += 1
        return math.nextafter(out, math.inf)
    return out


def wrap_asteroid(*a, **kw):
    n["rows"] += 1
    if mode == "--winner":
        try:
            return ORIG_AST(*a, **kw)
        except RuntimeError as e:
            if "key-only search" not in str(e):
                raise
            n["raised"] += 1
            if n["raised"] == 1:
                print("CAUGHT (first): %s" % str(e).splitlines()[0])
            return None
    if mode == "--loser":
        plant["on"] = False
        clean = ORIG_AST(*a, **kw)
        plant["on"] = True
        before = calc._KEY_ONLY_STATS["winner_mismatch"]
        dirty = ORIG_AST(*a, **kw)
        fired = calc._KEY_ONLY_STATS["winner_mismatch"] > before
        n["fired"] += fired
        if bitsame.diffs(clean, dirty):
            n["differ"] += 1
            n["silent_differ"] += not fired
        return clean
    return ORIG_AST(*a, **kw)


calc._evaluate_combo_at_ratio = planted_eval
if ORIG_HANDLE is not None:
    calc._m3f_handle = planted_handle
calc.evaluate_asteroid = wrap_asteroid
if mode == "--loser" and hasattr(calc, "_NATIVE_SEARCH"):
    # calc 1.49.5: a native search (M4) answers a combo whole, so a plant on
    # its answer only moves the combo's winner, never a losing candidate
    # inside it, and this plant is about candidates.  The candidates stay
    # native (`key`, planted); the search's own shadow is `frame_ab.py --m4`.
    calc._NATIVE_SEARCH = False
if mode in ("--loser", "--audit-plant"):
    # counted, not raised: a planted tail also makes the winning key differ
    # from the winner's full evaluation (a second catch), and raising there
    # would end the run before the audit could report its own count
    calc._KEY_ONLY_RAISE = False
if mode in ("--audit", "--audit-plant"):
    calc._KEY_ONLY_AUDIT = True
if mode == "--audit-plant":
    calc._mission_cost_tail = planted_tail
plant["on"] = mode != "--audit"

import run_pipeline           # noqa: E402
sys.argv = ["run_pipeline.py", "--stages", "4", "--rows", rows,
            "--workers", "1", "--output", out_dir] + flags
try:
    run_pipeline.main()
except SystemExit:
    pass

st = calc._KEY_ONLY_STATS
print()
print("KEYONLY_PLANT %s  mode=%s  %d asteroids, plant hits %d, stats %r"
      % (mode, os.environ.get("ECONOMICSPACE_RUST"), n["rows"], plant["hits"], st))
if mode == "--winner":
    ok = n["raised"] > 0 and plant["hits"] > 0
    print("  self-check raised on %d asteroids: %s" % (
        n["raised"], "CAUGHT" if ok else "NOT CAUGHT"))
elif mode == "--loser":
    ok = n["silent_differ"] > 0 and plant["hits"] > 0
    print("  rows differing %d, of which the self-check was silent on %d "
          "(fired on %d asteroids): %s" % (
              n["differ"], n["silent_differ"], n["fired"],
              "the self-check is blind to a wrong-low key, as designed"
              if ok else "NOT SHOWN"))
elif mode == "--audit":
    ok = st["audited"] > 0 and st["audit_mismatch"] == 0
    print("  audited %d keys, %d mismatches: %s" % (
        st["audited"], st["audit_mismatch"], "PASS" if ok else "FAIL"))
else:
    ok = st["audited"] > 0 and st["audit_mismatch"] > 0
    print("  audited %d keys, %d mismatches (the winner self-check also fired on %d): %s" % (
        st["audited"], st["audit_mismatch"], st["winner_mismatch"],
        "CAUGHT" if ok else "NOT CAUGHT"))
sys.exit(0 if ok else 1)
