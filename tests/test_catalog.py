# -*- coding: utf-8 -*-
"""modules/catalog.py and verify_stage1.py: the release on disk is the pinned one.

A release of three bodies is served from this machine, so the download, the
checksums and the install are the real ones and nothing is fetched.
"""

import gzip
import hashlib
import json
import os
import subprocess
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

import verify_stage1  # noqa: E402
from modules import catalog  # noqa: E402

TAG = catalog.CONFIG.catalog_release
STAMPS = "2026-12-03,%s" % catalog.CONFIG.pipeline_version
WHOLE = ("designation,name,diameter_source,spectral_type_source,comp_class,comp_group,"
         "comp_composition,catalog_date,pipeline_version\r\n"
         "1,Ceres,measured,source,C,C-complex,carbon,%s\r\n"
         "2,Pallas,measured,albedo,B,C-complex,clay,%s\r\n"
         "3,Juno,measured,source,C,C-complex,carbon,%s\r\n" % ((STAMPS,) * 3)).encode()
WORKING = ("designation,name,diameter_source,spectral_type_source,comp_class,"
           "catalog_date,pipeline_version\r\n"
           "1,Ceres,measured,source,C,%s\r\n"
           "2,Pallas,measured,albedo,B,%s\r\n"
           "3,Juno,measured,source,C,%s\r\n" % ((STAMPS,) * 3)).encode()
TABLE = ("comp_class,comp_group,comp_composition,catalog_date,pipeline_version\r\n"
         "B,C-complex,clay,%s\r\nC,C-complex,carbon,%s\r\n" % ((STAMPS,) * 2)).encode()
TAXONOMY = json.dumps({"TAXONOMY_COMPOSITION": {"C": {}}, "PGM_ENRICHMENT_BY_TYPE": {},
                       "PHASE_GROUP": {}}).encode()
LABELS = {"diameter_source": {"measured": 3}, "spectral_type_source": {"source": 2, "albedo": 1}}


def entry(raw):
    """A file's line in a manifest."""
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


class Release:
    """A release that can be changed before it is asked for, and what was asked."""

    def __init__(self, web):
        self.url, self.asked, self.folder = web.url, web.asked, web.folder / TAG
        self.folder.mkdir()
        self.files = {"asteroid_catalog.csv.gz": gzip.compress(WHOLE),
                      "working_catalog.csv.gz": gzip.compress(WORKING),
                      "composition.csv": TABLE, "taxonomy.json": TAXONOMY}
        self.manifest = {
            "release_tag": TAG, "catalog_date": "2026-12-03", "rows": 3,
            "pipeline_version": catalog.CONFIG.pipeline_version, "labels": LABELS,
            "catalog_csv": entry(WHOLE), "working_csv": entry(WORKING)}
        self.publish()

    def publish(self):
        """Write the assets and the manifest that names them."""
        self.manifest["files"] = {name: entry(raw) for name, raw in self.files.items()}
        for name, raw in self.files.items():
            (self.folder / name).write_bytes(raw)
        self.save()

    def save(self):
        """Write the manifest alone."""
        (self.folder / "manifest.json").write_text(json.dumps(self.manifest))


@pytest.fixture
def release(web):
    """The release, served."""
    return Release(web)


def config(release, tmp_path, **changed):
    """Stage 1's settings, for this release and an empty folder."""
    return catalog.CatalogConfig(release_base_url=release.url,
                                 output_dir=str(tmp_path / "out"), **changed)


def on_disk(cfg):
    """{name: bytes} of what Stage 1 left."""
    return {name: open(os.path.join(cfg.output_dir, name), "rb").read()
            for name in sorted(os.listdir(cfg.output_dir))}


SPLIT = {"asteroid_catalog.csv": WORKING, "catalog_composition.csv": TABLE,
         "catalog_taxonomy.json": TAXONOMY}
FULL = {"asteroid_catalog.csv": WHOLE, "catalog_taxonomy.json": TAXONOMY}


def tables(cfg):
    """What is on disk but for the manifest, which is the release's."""
    held = on_disk(cfg)
    assert json.loads(held.pop("catalog_manifest.json"))["release_tag"] == TAG
    return held


def test_the_columns_that_are_read_are_what_is_installed(release, tmp_path):
    cfg = config(release, tmp_path)
    frame = catalog.build_catalog(cfg)
    assert tables(cfg) == SPLIT
    assert "asteroid_catalog.csv.gz" not in release.asked
    assert list(frame["designation"]) == ["1", "2", "3"]
    assert list(catalog.read_composition(cfg)["comp_class"]) == ["B", "C"]


def test_every_column_can_be_asked_for(release, tmp_path):
    cfg = config(release, tmp_path, full_catalog=True)
    catalog.build_catalog(cfg)
    assert tables(cfg) == FULL and catalog.read_composition(cfg) is None


def test_the_same_release_is_not_fetched_twice(release, tmp_path):
    cfg = config(release, tmp_path)
    catalog.build_catalog(cfg)
    del release.asked[:]
    catalog.build_catalog(cfg)
    assert release.asked == [] and tables(cfg) == SPLIT


def test_another_release_is_replaced(release, tmp_path):
    """Whose files may be the same size: it is the record that says which it is."""
    cfg = config(release, tmp_path)
    catalog.build_catalog(cfg)
    record = tmp_path / "out" / cfg.manifest_filename
    record.write_text(record.read_text().replace(TAG, "data-2000-01-01"))
    assert not catalog.release_in_place(cfg) and not catalog.release_on_disk(cfg)
    del release.asked[:]
    catalog.build_catalog(cfg)
    assert "working_catalog.csv.gz" in release.asked and tables(cfg) == SPLIT


@pytest.mark.parametrize("name", ["asteroid_catalog.csv", "catalog_composition.csv"])
@pytest.mark.parametrize("damage", [
    lambda path: path.unlink(),
    lambda path: path.write_bytes(path.read_bytes().replace(b"2026", b"2025"))])
def test_a_damaged_file_is_fetched_again(release, tmp_path, name, damage):
    cfg = config(release, tmp_path)
    catalog.build_catalog(cfg)
    damage(tmp_path / "out" / name)
    assert not catalog.release_on_disk(cfg)
    catalog.build_catalog(cfg)
    assert tables(cfg) == SPLIT


def test_changing_the_form_replaces_it_and_leaves_no_table_behind(release, tmp_path):
    catalog.build_catalog(config(release, tmp_path))
    cfg = config(release, tmp_path, full_catalog=True)
    catalog.build_catalog(cfg)
    assert tables(cfg) == FULL
    cfg = config(release, tmp_path)
    catalog.build_catalog(cfg)
    assert tables(cfg) == SPLIT


def test_an_older_release_is_installed_whole(release, tmp_path, capsys):
    """One published before the smaller files has only the one."""
    for name in ("working_catalog.csv.gz", "composition.csv"):
        del release.files[name]
    del release.manifest["working_csv"]
    release.publish()
    cfg = config(release, tmp_path)
    catalog.build_catalog(cfg)
    assert tables(cfg) == FULL and catalog.release_on_disk(cfg)
    assert "every column" in capsys.readouterr().out


@pytest.mark.parametrize("asset", ["working_catalog.csv.gz", "composition.csv"])
@pytest.mark.parametrize("spoil, says", [
    (lambda r, asset: (r.folder / asset).write_bytes(gzip.compress(b"another")), "bytes"),
    (lambda r, asset: (r.manifest["files"].pop(asset), r.save()), "lists no"),
    (lambda r, asset: (r.folder / asset).unlink(), "has no asset")])
def test_nothing_changes_unless_every_byte_is_right(release, tmp_path, asset, spoil, says):
    """What was there stays, manifest and all."""
    old = config(release, tmp_path, full_catalog=True)
    catalog.build_catalog(old)
    before = on_disk(old)
    spoil(release, asset)
    with pytest.raises(SystemExit, match=says):
        catalog.build_catalog(config(release, tmp_path))
    assert on_disk(old) == before


def test_a_catalog_that_does_not_unpack_to_its_own_checksum_is_refused(release, tmp_path):
    release.manifest["working_csv"] = entry(WORKING + b"x")
    release.save()
    with pytest.raises(SystemExit, match="bytes"):
        catalog.build_catalog(config(release, tmp_path))
    assert on_disk(config(release, tmp_path)) == {}


def test_run_as_a_script_it_says_what_the_bodies_are_made_of(release, tmp_path):
    """The preview reads the groups out of the second file."""
    cfg = config(release, tmp_path)
    catalog.build_catalog(cfg)
    answer = subprocess.run(
        [sys.executable, "-X", "utf8", os.path.join("modules", "catalog.py")], cwd=REPO,
        env=dict(os.environ, ASTEROID_PIPELINE_OUTPUT_DIR=cfg.output_dir),
        capture_output=True, text=True, encoding="utf-8", timeout=120)
    assert answer.returncode == 0, answer.stderr
    groups = answer.stdout.split("COMPOSITION GROUP BREAKDOWN")[1].split("DATA COMPLETENESS")[0]
    assert "C-complex" in groups and "100.0%" in groups
    assert "carbon" in answer.stdout.split("CATALOG PREVIEW")[1].split("SPECTRAL TYPE")[0]


# --------------------------------------------------------------- verify_stage1.py
@pytest.fixture
def installed(release, tmp_path, monkeypatch):
    """The check, looking at a folder Stage 1 filled."""
    cfg = config(release, tmp_path)
    catalog.build_catalog(cfg)
    monkeypatch.setattr(verify_stage1, "PIPELINE_DIR", cfg.output_dir)
    return release, cfg


def said(check, capsys, *args):
    """(what a check answers, what it prints)."""
    good = check(*args)
    return good, capsys.readouterr().out


def test_both_forms_pass(installed, tmp_path, capsys):
    release, cfg = installed
    assert said(verify_stage1.check_bytes, capsys, catalog, release.manifest)[0]
    assert said(verify_stage1.check_stamps, capsys, catalog, release.manifest)[0]
    catalog.build_catalog(config(release, tmp_path, full_catalog=True))
    capsys.readouterr()
    good, text = said(verify_stage1.check_bytes, capsys, catalog, release.manifest)
    assert good and "every column" in text


@pytest.mark.parametrize("name", list(SPLIT))
def test_a_changed_byte_is_named(installed, tmp_path, capsys, name):
    release, cfg = installed
    path = tmp_path / "out" / name
    raw = path.read_bytes()
    path.write_bytes(raw[:-3] + b"?" + raw[-2:])
    good, text = said(verify_stage1.check_bytes, capsys, catalog, release.manifest)
    assert not good and name in text
    path.unlink()
    good, text = said(verify_stage1.check_bytes, capsys, catalog, release.manifest)
    assert not good and name in text


@pytest.mark.parametrize("key, value", [
    ("rows", 4), ("catalog_date", "2026-01-01"), ("pipeline_version", "0.0.1")])
def test_rows_that_say_otherwise_are_named(installed, capsys, key, value):
    release, _cfg = installed
    good, text = said(verify_stage1.check_stamps, capsys, catalog,
                      dict(release.manifest, **{key: value}))
    assert not good and str(value) in text


def test_the_labels_are_read_from_the_release(release, capsys):
    """No catalog is on disk here, as on CI."""
    good, text = said(verify_stage1.check_provenance, capsys, release.manifest)
    assert good and "measured" in text


@pytest.mark.parametrize("labels, says", [
    (dict(LABELS, diameter_source={"measured": 2, "guessed": 1}), "guessed"),
    (dict(LABELS, spectral_type_source={"source": 2}), "2 of 3"),
    ({"diameter_source": {"measured": 3}}, "spectral_type_source"),
    (None, "diameter_source")])
def test_a_label_nothing_here_knows_is_named(release, capsys, labels, says):
    """And a release that does not count its labels has not been checked."""
    good, text = said(verify_stage1.check_provenance, capsys,
                      dict(release.manifest, labels=labels))
    assert not good and says in text
