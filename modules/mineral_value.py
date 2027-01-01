# -*- coding: utf-8 -*-
"""mineral_value, Module 2 of the Asteroid Profitability Pipeline.

STAGE 2 DOES NOT PRICE ANYTHING ANY MORE.  IT INSTALLS PUBLISHED PRICES.  The
pricing is `spacevalue`, an independent package split out of this module at
its data contract 1.16.0, with its history:

    https://github.com/loggger101/spacevalue

spacevalue publishes one frozen set of tables per `prices-YYYY-MM-DD` release:
every destination's mineral-value table, built from one recorded quote
snapshot, and a manifest of their sha256s.  This module pins ONE of those tags
(`price_release` below) and has spacevalue install the table for
`delivery_destination` where Stage 4 has always read it.  The installer is
spacevalue's too (`spacevalue.install_release`): it checks every byte against
the manifest before it replaces anything, and keeps the release, so another
destination needs no network.

WHY.  A live price cannot be fetched twice.  While this stage fetched its own,
re-running it replaced the only copy of the prices every Stage 4 baseline
and every archived cell was measured on, so the rule was "never re-run
Stage 2", and hand-frozen copies piled up (now spacesheet's frozen/stage2/).  A pinned
release is the same bytes on every host and every day: re-running Stage 2 is
safe, and switching destination needs no network once a release is cached.

MOVING TO NEWER PRICES IS A DELIBERATE, ONE-LINE REPIN of `price_release`, and
it moves every number downstream.  Record it in versions.md.  A change to the
pricing itself (a utility factor, a demand ceiling, a reference price) is a
spacevalue release, then a prices release, then a repin here.

WHAT THIS FILE STILL OWNS:

    MineralValueConfig  the pin, the data contract this pipeline expects, the
                        destination, and where the files land.  `ui_meta`
                        scrapes each field's comment block as dashboard help
    the re-exports      spacevalue's names that something here reads as
                        `master.<name>`: the destination list (the entry
                        points, the dashboard, verify_docs), the judgement
                        tables verify_stage2.py recomputes the installed
                        table through, and the delivery names the worked
                        calculation borrows
    the RUN & PREVIEW   the standalone-module behaviour every stage has

`pipeline_version` IS SPACEVALUE'S DATA CONTRACT, checked here and not
stamped: a release whose manifest carries another is refused before anything on
disk is touched.
"""

# ─────────────────────────────────────────────────────────────────────────────
# INSTALLATION
# ─────────────────────────────────────────────────────────────────────────────
try:
    from . import _runtime
except ImportError:                 # run as a script: modules/ is on sys.path
    import _runtime

# spacevalue takes its freight costs from whichever spacecost is installed, and
# does not bring one, so both are pinned here.
_REQUIRED_PKGS = ["requests", "pandas", "spacecost", "spacevalue"]
_runtime.install(_REQUIRED_PKGS)


# ─────────────────────────────────────────────────────────────────────────────
# IMPORTS & CONFIGURATION
# ─────────────────────────────────────────────────────────────────────────────
import os
import sys
from dataclasses import dataclass
from typing import Optional

import pandas as pd

import spacevalue
from spacevalue import catalog as _sv


# ═════════════════════════════════════════════════════════════════════════════
# ║                                                                           ║
# ║   ★  USER SETTINGS, EDIT THESE TO TUNE THE PIPELINE  ★                  ║
# ║                                                                           ║
# ═════════════════════════════════════════════════════════════════════════════
@dataclass
class MineralValueConfig:
    """Stage 2's settings: which published prices, and for which destination."""

    # ─── THE PINNED PRICES ───────────────────────────────────────────────────
    # Which published price release this pipeline runs on: a
    # `prices-YYYY-MM-DD` tag of the spacevalue repository, built from the
    # quotes recorded that day.  Every host that runs Stage 2 at this pin gets
    # the same bytes, checked against the release's sha256s.  Changing it
    # moves every price, and so every number downstream: record a repin in
    # versions.md.  The published tags are listed at
    # https://github.com/loggger101/spacevalue/releases
    price_release: str = "prices-2026-12-02d"

    # Where release assets are downloaded from; the tag and the asset name are
    # appended.  Plumbing: change it only to point at a mirror.
    release_base_url: str = ("https://github.com/loggger101/spacevalue"
                             "/releases/download")

    # Seconds to wait on any one HTTP request before giving up.
    request_timeout: int = 60

    # ─── DELIVERY DESTINATION  (drives EVERY price; read this) ──────────────
    # Where the mined material is SOLD, and so which of the release's tables
    # is installed.  It selects the market, and the market decides both what a
    # kilogram is worth and which asteroids win: at earth_surface a commodity
    # is worth its terrestrial price, and anywhere in space the better of the
    # launch cost it saves there and its Earth price less the trip home.  The
    # destinations, their derived prices and the judgement behind them are
    # spacevalue's README and the destination table in spacemission's MODEL.md.
    #
    # ⚠️  Module 4's CALC_CONFIG carries a delivery_destination of its own,
    # and it must MATCH this one; it selects the mission architecture that
    # delivers the cargo here.  In master.py set
    # MASTER_CONFIG.delivery_destination, which sets both.
    delivery_destination: str = "earth_surface"

    # ─── OUTPUT ──────────────────────────────────────────────────────────────
    # The installed table is `<output_dir>/<catalog_filename>`, where Stage 4
    # reads it.  Every table of the pinned release is cached in
    # `<output_dir>/<subdir>/<price_release>/`, so a destination change
    # installs from there without the network.
    output_dir:        str = _runtime.DEFAULT_OUTPUT_DIR
    catalog_filename:  str = "mineral_value_catalog.csv"
    manifest_filename: str = "mineral_value_manifest.json"
    subdir:            str = "mineral_value"

    # ─── DATA CONTRACT ───────────────────────────────────────────────────────
    # The table schema and pricing this pipeline is written against: the
    # `pipeline_version` spacevalue stamps into every row.  Stage 2 refuses a
    # release whose manifest says otherwise, before anything on disk is
    # touched, and Stage 4's stamp check compares the installed table with
    # it.  The record of what each contract changed is spacevalue's
    # CHANGELOG.md; this pipeline's is versions.md > Stage 2 changelog.
    pipeline_version: str = "1.26.0"

    # ─── DISPLAY ─────────────────────────────────────────────────────────────
    preview_rows:      int = 20   # rows per table in the end-of-run preview


CONFIG = MineralValueConfig()
os.makedirs(CONFIG.output_dir, exist_ok=True)


# ─────────────────────────────────────────────────────────────────────────────
# SPACEVALUE'S NAMES THAT THIS PIPELINE READS
# ─────────────────────────────────────────────────────────────────────────────
# The same objects, not copies, and only what something here reads, each by
# `master.<name>`:
#
#   DELIVERY_DESTINATIONS    the destination list: run_pipeline.py's
#                            --destination choices, the dashboard's selector,
#                            verify_docs check 17.  Every place the release has a
#                            table for, and `solar_system`: every hub at once
#   the judgement tables     verify_stage2.py recomputes every row of the
#                            installed table through them, which is what says
#                            the release on disk is what the pinned package
#                            computes
#   the delivery names       the spacesheet repository re-derives a delivered
#                            price from them (verify_docs.WORKSHEET_READS)
#
# spacevalue's tests/test_consumer_contract.py names every one, so dropping
# one there is a breaking change it has to declare.
DELIVERY_DESTINATIONS      = spacevalue.INSTALLABLE
MINERAL_REFERENCE          = spacevalue.MINERAL_REFERENCE
ANNUAL_WORLD_PRODUCTION_KG = spacevalue.ANNUAL_WORLD_PRODUCTION_KG
annual_market_kg           = spacevalue.annual_market_kg
in_space_utility           = spacevalue.in_space_utility
_COMMODITY_CLASS           = _sv._COMMODITY_CLASS
_UNLIMITED_MARKET_KG       = _sv._UNLIMITED_MARKET_KG
_DELIVERY_LEGS             = _sv._DELIVERY_LEGS
_LEO_USD_PER_KG            = _sv._LEO_USD_PER_KG
delivered_cost_usd_per_kg  = _sv.delivered_cost_usd_per_kg

# Sanity checks over a table; prints and never drops a row.  Module 3 defines
# a `validate` too, so master.py binds this one as `validate_minerals`.
validate = spacevalue.validate


# ─────────────────────────────────────────────────────────────────────────────
# THE RELEASE
# ─────────────────────────────────────────────────────────────────────────────
def installed_table(config: "MineralValueConfig" = CONFIG) -> Optional[dict]:
    """What is installed at `catalog_filename`, by the record left beside it."""
    return spacevalue.installed_release(config.output_dir, config.manifest_filename)


def build_mineral_value_catalog(
    config: MineralValueConfig = CONFIG,
) -> pd.DataFrame:
    """Install the pinned release's table for the destination, and return it.

    Nothing is priced here.  When the release is already kept and intact,
    nothing is downloaded either.
    """
    print("=" * 65)
    print("    STAGE 2 - MINERAL VALUE  (release %s)" % config.price_release)
    print("=" * 65)
    if config.delivery_destination not in DELIVERY_DESTINATIONS:
        raise SystemExit(
            "FAIL  unknown delivery_destination %r; spacevalue %s prices %s."
            % (config.delivery_destination, spacevalue.__version__,
               ", ".join(DELIVERY_DESTINATIONS)))

    try:
        record = spacevalue.install_release(
            config.price_release, config.delivery_destination, config.output_dir,
            contract=config.pipeline_version, base_url=config.release_base_url,
            timeout=config.request_timeout, table=config.catalog_filename,
            record=config.manifest_filename, kept=config.subdir)
    except spacevalue.ReleaseError as why:
        raise SystemExit(
            "FAIL  %s.  Nothing was installed.\n"
            "      Check `price_release` against the published tags at\n"
            "      https://github.com/loggger101/spacevalue/releases\n"
            "      A release at another data contract also needs\n"
            "      MineralValueConfig.pipeline_version moved, once Stage 4 has been\n"
            "      checked against it." % why) from why
    target = os.path.join(config.output_dir, config.catalog_filename)
    catalog = pd.read_csv(target)
    print("  OK  installed %s for %s -> %s"
          % (config.price_release, config.delivery_destination, target))
    print("  OK  %d rows, data contract %s, quotes %s recorded %s"
          % (len(catalog), record["pipeline_version"],
             record["quote_snapshot"], record["catalog_date"]))
    return catalog


print(f"OK  Stage 2 ready - spacevalue {spacevalue.__version__}, "
      f"data contract {spacevalue.DATA_VERSION}, release {CONFIG.price_release}")
print(f"    Delivery dest  : {CONFIG.delivery_destination}  "
      f"(sets EVERY price; one of {len(DELIVERY_DESTINATIONS)} destinations)")


# ─────────────────────────────────────────────────────────────────────────────
# RUN & PREVIEW
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":

    # Re-running is safe now: the release is the same bytes every time.  What
    # is at risk is a table for ANOTHER destination, or another release, that
    # a baseline or a cell was measured against.
    _target = os.path.join(CONFIG.output_dir, CONFIG.catalog_filename)
    _on_disk = installed_table(CONFIG) or {}
    _at_risk = ([] if (_on_disk.get("release_tag") == CONFIG.price_release
                       and _on_disk.get("destination") == CONFIG.delivery_destination)
                else [_target])
    if not _runtime.confirm_overwrite(
            _at_risk,
            "Stage 2 installs price release %s (%s) over the table on disk."
            % (CONFIG.price_release, CONFIG.delivery_destination)):
        print("  Cancelled; nothing was fetched and nothing was written.")
        sys.exit(1)

    catalog = build_mineral_value_catalog(CONFIG)

    cols = [c for c in ("name", "kind", "price_usd_per_kg", "price_basis",
                        "value_route", "live_price_source") if c in catalog.columns]
    print(f"\n{'='*75}")
    print(f"    MINERAL VALUE CATALOG - first {CONFIG.preview_rows} entries")
    print(f"{'='*75}")
    print(catalog[cols].head(CONFIG.preview_rows).to_string(index=False))
