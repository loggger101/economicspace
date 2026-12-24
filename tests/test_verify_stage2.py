# -*- coding: utf-8 -*-
"""verify_stage2.py: the installed price table, recomputed.

The table is built here from spacevalue's own recorded quotes, so nothing is
downloaded and the live one is not read.
"""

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
    return path


def test_a_table_spacevalue_wrote_passes(table, capsys):
    assert verify_stage2.check_stage2(master)
    said = capsys.readouterr().out
    assert "ALL IDENTICAL" in said and "UNBOUNDED" not in said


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
