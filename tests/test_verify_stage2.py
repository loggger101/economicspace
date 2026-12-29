# -*- coding: utf-8 -*-
"""verify_stage2.py: the installed price table, recomputed.

The table is built here from spacevalue's own recorded quotes, so nothing is
downloaded and the live one is not read.
"""

import hashlib
import json
import math
import os
import sys

import pandas as pd
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

import master  # noqa: E402
import spacevalue  # noqa: E402
import verify_stage2  # noqa: E402


@pytest.fixture
def table(tmp_path, monkeypatch):
    """The path of a cislunar table, installed where the check looks."""
    monkeypatch.setattr(master.MINERAL_CONFIG, "output_dir", str(tmp_path))
    spacevalue.build_mineral_value_catalog(spacevalue.MineralValueConfig(
        delivery_destination="cislunar", output_dir=str(tmp_path),
        quote_snapshot=sorted(f[:-4] for f in os.listdir(spacevalue.QUOTES_DIR)
                              if f.endswith(".csv"))[-1]))
    path = tmp_path / master.MINERAL_CONFIG.catalog_filename
    assert path.is_file()
    record(path)
    return path


def record(path, **changed):
    """Write what Stage 2 records beside the table it installs."""
    raw = path.read_bytes()
    (path.parent / master.MINERAL_CONFIG.manifest_filename).write_text(json.dumps(dict({
        "destination": "cislunar", "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "release_tag": master.MINERAL_CONFIG.price_release}, **changed)))


def edit(path, change):
    """Change the table in place and leave its record alone."""
    frame = pd.read_csv(path, dtype=str, keep_default_na=False)
    change(frame).to_csv(path, index=False, lineterminator="\r\n")


def test_a_table_spacevalue_wrote_passes(table, capsys):
    assert verify_stage2.check_stage2(master)
    said = capsys.readouterr().out
    assert "ALL IDENTICAL" in said and "UNBOUNDED" not in said


def test_the_solar_systems_table_is_recomputed_at_every_hub(table, capsys):
    """Every hub's rows, each held to its own hub's ceiling and utility."""
    folder = table.parent
    parts = []
    for hub in spacevalue.HUBS:
        spacevalue.build_mineral_value_catalog(spacevalue.MineralValueConfig(
            delivery_destination=hub, output_dir=str(folder),
            quote_snapshot=sorted(f[:-4] for f in os.listdir(spacevalue.QUOTES_DIR)
                                  if f.endswith(".csv"))[-1]))
        parts.append(table.read_bytes().split(b"\r\n", 1))
    table.write_bytes(parts[0][0] + b"\r\n" + b"".join(rows for _head, rows in parts))
    assert verify_stage2.check_stage2(master)
    said = capsys.readouterr().out
    assert "ALL IDENTICAL" in said
    assert all("resolve to a market at %s\n" % hub in said for hub in spacevalue.HUBS)

    frame = pd.read_csv(table, float_precision="round_trip")
    leo, geo = (frame.index[(frame["name"] == "iron") & (frame["delivery_destination"] == d)][0]
                for d in ("leo", "geo"))
    frame.loc[geo, "annual_market_kg"] = frame.loc[leo, "annual_market_kg"]
    frame.to_csv(table, index=False)
    assert not verify_stage2.check_stage2(master)
    assert "iron" in capsys.readouterr().out


def test_a_ceiling_that_moved_is_named(table, capsys):
    frame = pd.read_csv(table, float_precision="round_trip")
    frame.loc[0, "annual_market_kg"] *= 2
    frame.to_csv(table, index=False)
    assert not verify_stage2.check_stage2(master)
    assert str(frame.loc[0, "name"]) in capsys.readouterr().out


def test_a_phase_with_no_market_is_named(table, monkeypatch, capsys):
    """A phase the engine can put in a hold that Stage 2 never priced."""
    monkeypatch.setitem(master.PHASE_GROUP, "unobtainium", "metals")
    assert not verify_stage2.check_stage2(master)
    assert "unobtainium" in capsys.readouterr().out


def test_no_table_is_not_a_pass(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(master.MINERAL_CONFIG, "output_dir", str(tmp_path))
    assert not verify_stage2.check_stage2(master)
    assert "NOT CHECKED" in capsys.readouterr().out


def test_an_alias_to_no_market_and_a_split_ceiling_are_faults():
    class Markets(dict):
        ids = {"iron": "metals", "nickel": "metals"}
    markets = Markets(iron=5.0, nickel=7.0)
    assert verify_stage2._market_key_faults(markets, {"iron", "nowhere"}) == (
        ["nowhere"], ["metals"])


def test_the_installed_bytes_pass(table, capsys):
    assert verify_stage2.check_installed(master)
    assert master.MINERAL_CONFIG.price_release in capsys.readouterr().out


def _ten_times(frame):
    at = frame.index[frame["name"] == "platinum"][0]
    frame.loc[at, "price_usd_per_kg"] = repr(float(frame.loc[at, "price_usd_per_kg"]) * 10)
    return frame


def _last_digit(frame):
    at = frame.index[frame["name"] == "platinum"][0]
    price = float(frame.loc[at, "price_usd_per_kg"])
    frame.loc[at, "price_usd_per_kg"] = repr(math.nextafter(price, math.inf))
    return frame


@pytest.mark.parametrize("change", [_ten_times, _last_digit, lambda frame: frame.drop(index=3)],
                         ids=["a price ten times too high", "a last digit", "a row gone"])
def test_a_table_edited_since_it_was_installed_is_named(table, capsys, change):
    """The recomputation reads two columns, so each of these passed it."""
    edit(table, change)
    assert not verify_stage2.check_installed(master)
    assert "changed since" in capsys.readouterr().out


def test_a_table_of_another_release_is_named(table, capsys):
    record(table, release_tag="prices-2026-01-01")
    assert not verify_stage2.check_installed(master)
    assert "prices-2026-01-01" in capsys.readouterr().out


@pytest.mark.parametrize("text", [None, "not json", "{}"])
def test_a_table_with_no_record_is_not_a_pass(table, capsys, text):
    path = table.parent / master.MINERAL_CONFIG.manifest_filename
    path.unlink() if text is None else path.write_text(text)
    assert not verify_stage2.check_installed(master)
    assert "NOT CHECKED" in capsys.readouterr().out


def test_the_script_runs_both_checks(monkeypatch):
    """A check main() does not call is a check nobody has."""
    monkeypatch.setattr(verify_stage2.tree_check, "assert_tree", lambda: True)
    monkeypatch.setattr(verify_stage2, "load_master", lambda: master)
    for wrong in ("check_installed", "check_stage2"):
        for name in ("check_installed", "check_stage2"):
            monkeypatch.setattr(verify_stage2, name, lambda m, ok=name != wrong: ok)
        assert verify_stage2.main() == 1
