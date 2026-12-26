# -*- coding: utf-8 -*-
"""modules/mineral_value.py: Stage 2 hands its settings to spacevalue's installer.

The installer's own rules are tested in spacevalue.  Here: that it is given what
this pipeline's config says, and that a refusal names what to change.
"""

import hashlib
import json
import os
import subprocess
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

import spacevalue  # noqa: E402
from modules import mineral_value  # noqa: E402

TABLE = b"name,price_usd_per_kg,delivery_destination\r\niron,0.1,geo\r\n"


@pytest.fixture
def release(web):
    """A release with one destination's table, served."""
    name = spacevalue.table_filename("geo")
    folder = web.folder / "prices-2000-01-01"
    folder.mkdir()
    (folder / name).write_bytes(TABLE)
    (folder / "manifest.json").write_text(json.dumps({
        "release_tag": folder.name, "pipeline_version": "9.9.9", "catalog_date": "2000-01-01",
        "quote_snapshot": "metals-2000-01-01", "destinations": ["geo"],
        "files": {name: {"bytes": len(TABLE), "sha256": hashlib.sha256(TABLE).hexdigest()}}}))
    return web


def config(web, tmp_path, **changed):
    """Stage 2's settings, every one of them unlike its default."""
    said = dict(price_release="prices-2000-01-01", release_base_url=web.url,
                request_timeout=5, delivery_destination="geo", pipeline_version="9.9.9",
                output_dir=str(tmp_path / "out"), catalog_filename="prices.csv",
                manifest_filename="which.json", subdir="kept")
    return mineral_value.MineralValueConfig(**dict(said, **changed))


def test_every_setting_reaches_the_installer(release, tmp_path):
    cfg = config(release, tmp_path)
    frame = mineral_value.build_mineral_value_catalog(cfg)
    out = tmp_path / "out"
    assert list(frame["name"]) == ["iron"]
    assert (out / "prices.csv").read_bytes() == TABLE
    assert sorted(os.listdir(out)) == ["kept", "prices.csv", "which.json"]
    assert os.listdir(out / "kept") == ["prices-2000-01-01"]
    record = mineral_value.installed_table(cfg)
    assert (record["release_tag"], record["destination"]) == ("prices-2000-01-01", "geo")
    del release.asked[:]
    mineral_value.build_mineral_value_catalog(cfg)
    assert release.asked == []


@pytest.mark.parametrize("changed, says", [
    (dict(price_release="prices-1999-01-01"), "prices-1999-01-01"),
    (dict(pipeline_version="1.0.0"), "MineralValueConfig.pipeline_version"),
    (dict(delivery_destination="leo"), "leo")])
def test_a_refusal_names_the_setting(release, tmp_path, changed, says):
    with pytest.raises(SystemExit) as said:
        mineral_value.build_mineral_value_catalog(config(release, tmp_path, **changed))
    text = str(said.value)
    assert text.startswith("FAIL") and says in text and "price_release" in text
    assert not (tmp_path / "out" / "prices.csv").exists()


def test_a_place_nobody_prices_is_refused_before_anything_is_asked_for(release, tmp_path):
    with pytest.raises(SystemExit, match="atlantis"):
        mineral_value.build_mineral_value_catalog(
            config(release, tmp_path, delivery_destination="atlantis"))
    assert release.asked == []


def test_nothing_installed_is_none(tmp_path, web):
    assert mineral_value.installed_table(config(web, tmp_path)) is None


@pytest.mark.parametrize("record", [
    None,                                                             # nothing says whose it is
    dict(release_tag="prices-1999-01-01", destination="earth_surface"),
    dict(release_tag=mineral_value.CONFIG.price_release, destination="leo")])
def test_run_as_a_script_it_asks_before_replacing_another_table(tmp_path, record):
    """No console here, so the question is refused; nothing is fetched."""
    left = ["mineral_value_catalog.csv"]
    (tmp_path / "mineral_value_catalog.csv").write_text("mine")
    if record is not None:
        left += ["mineral_value_manifest.json"]
        (tmp_path / "mineral_value_manifest.json").write_text(json.dumps(record))
    answer = subprocess.run(
        [sys.executable, "-X", "utf8", os.path.join("modules", "mineral_value.py")], cwd=REPO,
        env=dict(os.environ, ASTEROID_PIPELINE_OUTPUT_DIR=str(tmp_path)),
        capture_output=True, text=True, encoding="utf-8", timeout=120, stdin=subprocess.DEVNULL)
    assert answer.returncode == 1 and "OVERWRITES" in answer.stdout, answer.stderr
    assert sorted(os.listdir(tmp_path)) == left
    assert (tmp_path / "mineral_value_catalog.csv").read_text() == "mine"
