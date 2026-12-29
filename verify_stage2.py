# -*- coding: utf-8 -*-
"""Stage 2 verification: the price table on disk, through the pinned spacevalue.

    py verify_stage2.py

Stage 2 installs one destination's published table and Stage 4 prices every
hold off it.  Three things can go wrong between them without an error: the
table on disk is not the one Stage 2 installed, or not what the pinned
spacevalue would write, or Stage 4 can put something in a hold that no market
bounds.  None of them needs the network, and nothing here writes.

It is the check that spans the stages, which is why it is here: it reads
Stage 1's phase list, Stage 2's table and Stage 4's phase names together.  The
checks on the model alone are the spacemission repository's `verify.py`, where
this one was number 6; that number is not used again there.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import os
import sys
from typing import Dict

# Local: the working-tree guard every harness here runs first.  Importing it
# has installed samebytes at the pinned tag (modules/_runtime.py) or refused.
import tree_check
from samebytes import frames as _frames  # noqa: E402
from spacevalue.rock import sold_as  # noqa: E402

REPO = os.path.dirname(os.path.abspath(__file__))


def load_master():
    """Import master.py, without the banner each stage prints on import."""
    if REPO not in sys.path:
        sys.path.insert(0, REPO)
    with contextlib.redirect_stdout(io.StringIO()):
        import master
    return master


def check_installed(m) -> bool:
    """The table on disk is byte for byte the one Stage 2 installed.

    Stage 2 checks every byte it downloads and writes the sha256 beside the
    table, and until master v1.107.1 nothing read it again.  The recomputation
    below compares two of the table's columns, so a platinum price ten times
    too high passed it, and so did a missing row.  Nothing else would have
    said so either: Stage 4 reads whatever is there.
    """
    config = m.MINERAL_CONFIG
    path = os.path.join(config.output_dir, config.catalog_filename)
    record = m.installed_table(config) or {}
    if not os.path.exists(path) or not record.get("sha256"):
        what = "Stage 2 catalog" if not os.path.exists(path) else "record of the install"
        print(f"  installed      no {what} in {config.output_dir} -- NOT CHECKED  FAIL")
        return False
    with open(path, "rb") as fh:
        raw = fh.read()
    bad = []
    if hashlib.sha256(raw).hexdigest() != record["sha256"]:
        bad.append("changed since Stage 2 installed it")
    if record.get("release_tag") != config.price_release:
        bad.append(f"the pinned release is {config.price_release}")
    print(f"  installed      {record.get('release_tag')} for {record.get('destination')}, "
          f"{len(raw):,} bytes  " + ("FAIL: " + "; ".join(bad) if bad else "AS INSTALLED"))
    return not bad


def check_stage2(m) -> bool:
    """Stage 2's judgement tables still produce the numbers on disk.

    Added after the second release running turned up an item the five Stage 4
    checks structurally could not see (transportation 1.12.1's propellant flag,
    then mineral_value 1.7.1's commodity classes).  Documenting that gap twice
    was the wrong answer; this closes it for the table half.

    Two things, and neither needs the network:

      RECOMPUTE.  Every row of the on-disk Stage 2 catalog, through the live
        `annual_market_kg` and `in_space_utility`, against the values stored in
        it.  This is the Stage 2 analogue of a four-cell hash: it is what says a
        judgement-table edit was inert, and it is the check to re-run after
        touching one.

      COVERAGE.  Which commodities fall through a silent default.  A name with
        no `_COMMODITY_CLASS` entry silently takes 15% of a destination's whole
        import budget; a name with no ANNUAL_WORLD_PRODUCTION_KG entry silently
        takes an UNLIMITED terrestrial market and can never saturate.  The
        first is now an import-time assert in the module, so it should always
        report zero; the second is reported because `nickel-iron` is a known,
        measured, deliberately-unfixed instance -- see spacemission's CLAUDE.md.  A count that
        GROWS is the signal, not the count itself.
    """
    import pandas as pd

    path = os.path.join(m.MINERAL_CONFIG.output_dir,
                        m.MINERAL_CONFIG.catalog_filename)
    if not os.path.exists(path):
        # A check that cannot run never says it passed: this returned True,
        # and the verdict read ALL CHECKS PASSED over a check 6 that read
        # nothing.
        print(f"  no Stage 2 catalog at {path} -- NOT CHECKED  FAIL")
        return False

    d = _frames.read_exact(path)
    places = list(d["delivery_destination"].astype(str).unique())   # several: solar_system
    bad = []
    for _, r in d.iterrows():
        name, dest = str(r["name"]), str(r["delivery_destination"])
        route = str(r["value_route"]) if pd.notna(r.get("value_route")) else None
        if float(r["annual_market_kg"]) != m.annual_market_kg(name, dest, route):
            bad.append((name, "annual_market_kg"))
        if "in_space_utility" in d.columns and \
                float(r["in_space_utility"]) != m.in_space_utility(name, dest):
            bad.append((name, "in_space_utility"))
    ok = not bad
    print(f"  recompute      {len(d):3d} rows at {', '.join(places):14s} "
          f"{'ALL IDENTICAL' if ok else str(len(bad)) + ' DIFFER: ' + str(bad[:4])}")

    # a pure mineral of the rock is bought as its family, and has that one's class
    names = {sold_as(r["name"]) for r in m.MINERAL_REFERENCE}
    no_class = sorted(names - set(m._COMMODITY_CLASS))
    no_cap = sorted(n for n in names
                    if n not in m.ANNUAL_WORLD_PRODUCTION_KG)
    ok &= not no_class
    print(f"  unclassified   {len(no_class)} "
          f"{'(would silently take 15% of a depot) ' + str(no_class) if no_class else ''}")
    print(f"  uncapped       {len(no_cap)} take the unlimited terrestrial "
          f"default ({m._UNLIMITED_MARKET_KG:.0e} kg/yr)")

    # v1.21.2.  EVERY PHASE calc can put in a hold must resolve to a ceiling.
    # This is the defect v1.21.1 fixed, generalised so the next one cannot
    # happen: `asteroid_phase_table` appends the composition residual under a
    # name Stage 2 has no row for, `markets.get` missed, and it took the
    # infinite default -- priced, unbounded, and on 100% of bodies.  A phase
    # with no market is not a rounding error; under `capacity_cap` it is the
    # whole of a monotone-in-N objective.
    #
    # ⚠️  Tests the PHASE names, not the mineral names.  The block above checks
    # Stage 2's own rows, and the residual is not one of them -- which is
    # exactly how it slipped through for a release.
    phase_names = set(m.FRACTION_TO_MINERAL.values()) | {m._RESIDUAL_PHASE}
    # calc v1.24.0: and every MINERAL PHASE the installed catalog may carry,
    # read off its own taxonomy.json.  Before this, a phase added upstream with
    # no Stage 2 row would have passed the check written to catch exactly it.
    phase_names |= set(getattr(m, "PHASE_GROUP", {}) or {})
    for place in places:
        markets = m.market_table(d[d["delivery_destination"] == place])
        at = f" at {place}" if len(places) > 1 else ""
        unbounded = sorted(p for p in phase_names
                           if m.phase_market_kg(markets, p) == float("inf"))
        ok &= not unbounded
        print(f"  phase ceilings {len(phase_names) - len(unbounded)}/{len(phase_names)} "
              f"payload phases resolve to a market{at}"
              + (f"  *** UNBOUNDED: {unbounded} ***" if unbounded else ""))

        # And every phase's market KEY must name a real market, or the pooling in
        # `_capped_sale_value` and the knapsack caps would pool onto a key nothing
        # bounds.  Cheap, and it is the half an alias table can get wrong.
        keys = {m.phase_market_key(markets, p) for p in phase_names}
        stray, split = _market_key_faults(markets, keys)
        ok &= not stray and not split
        if stray:
            print(f"  phase ceilings *** alias points at no market{at}: {stray} ***")
        if split:
            print(f"  phase ceilings *** one market, several ceilings{at}: {split} ***")
    return ok


def _market_key_faults(markets, keys):
    """(stray, split) for the market keys calc pools a hold's sale by.

    A key is a market when a row is named for it or, since spacevalue's data
    contract 1.19.0, when rows name it in `market_id` (`markets.ids`): the
    in-space demand classes pool several commodities into one allowance.
    Pooling is bounded only if every row of one market carries one ceiling,
    because `phase_market_kg` reads the ceiling off whichever phase it is
    asked about; `split` names a market whose rows disagree.
    """
    if markets is None:
        return [], []
    ids = getattr(markets, "ids", {}) or {}
    pooled = set(ids.values())
    stray = sorted(k for k in keys if k not in markets and k not in pooled)
    ceilings: Dict[str, set] = {}
    for name, market in ids.items():
        if name in markets:
            ceilings.setdefault(market, set()).add(float(markets[name]))
    split = sorted(k for k, v in ceilings.items() if len(v) > 1)
    return stray, split


def main() -> int:
    """Run the check and return the process exit code."""
    print("=" * 70)
    print("  STAGE 2 VERIFICATION  -  the installed price table, its bytes and its numbers")
    print("=" * 70)
    ok = tree_check.assert_tree()
    m = load_master()
    ok &= check_installed(m)
    ok &= check_stage2(m)
    print("-" * 70)
    print("  OK  STAGE 2 VERIFIED" if ok else
          "  *** NOT VERIFIED *** - see the failing line above")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
