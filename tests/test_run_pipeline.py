# -*- coding: utf-8 -*-
"""run_pipeline.py: a run whose tables cannot carry it is refused before it starts.

What the tables need is the model's to say, and is tested in spacemission
(`spacemission.ready`).  Here: that the launcher asks it, and tells a person
which stage to run.
"""

import copy
import json
import os
import sys
import types

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

import run_pipeline  # noqa: E402
from modules import catalog  # noqa: E402
from spacemission.settings import CalcConfig  # noqa: E402

STAMPS = "catalog_date,pipeline_version\n2026-01-01,1.0.0\n"
CATALOG = "designation,comp_group,catalog_date,pipeline_version\n1,rock,2026-01-01,1.0.0\n"
BODIES = "designation,comp_class,catalog_date,pipeline_version\n1,S,2026-01-01,1.0.0\n"
CLASSES = "comp_class,comp_group,catalog_date,pipeline_version\nS,rock,%s,1.0.0\n"
PRICES = "name,delivery_destination\niron,geo\n"


@pytest.fixture
def tables(tmp_path):
    """A folder with every table Stage 4 reads, one row each, priced for geo."""
    calc = CalcConfig(input_dir=str(tmp_path), output_dir=str(tmp_path))
    (tmp_path / calc.transportation_subdir).mkdir()
    for name in (calc.launch_vehicles_file, calc.propellants_file,
                 calc.delta_v_segments_file, calc.operational_costs_file):
        (tmp_path / calc.transportation_subdir / name).write_text(STAMPS)
    (tmp_path / calc.asteroid_catalog_file).write_text(CATALOG)
    (tmp_path / calc.mineral_catalog_file).write_text(PRICES)
    return types.SimpleNamespace(
        calc=calc, delivery_destination="geo", folder=tmp_path,
        asteroids=tmp_path / calc.asteroid_catalog_file,
        classes=tmp_path / calc.composition_file)


def refusal(tables, stages=(4,), destination_given=True):
    """What `preflight` says, as one text."""
    return "\n".join(run_pipeline.preflight(tables, list(stages), destination_given))


def test_a_run_with_its_tables_starts(tables):
    assert refusal(tables) == ""


@pytest.mark.parametrize("flown, fits", [
    ("solar_system", True), ("leo", True), ("earth_surface", False)])
def test_the_solar_systems_prices_are_every_hubs(tables, flown, fits):
    """One table with several places in it: whatever place its first row is for."""
    (tables.folder / tables.calc.mineral_catalog_file).write_text(PRICES + "iron,leo\n")
    tables.delivery_destination = flown
    said = refusal(tables)
    assert said == "" if fits else "for : solar_system" in said


def test_a_table_for_one_place_is_not_the_solar_systems(tables):
    tables.delivery_destination = "solar_system"
    assert "for : geo" in refusal(tables)


def test_a_missing_table_names_the_stage_to_run(tables):
    (tables.folder / "transportation" / "propellants.csv").unlink()
    said = refusal(tables)
    assert "propellants.csv" in said and "--stages 34" in said
    assert refusal(tables, (3, 4)) == ""
    assert refusal(tables, (2,)) == ""


def test_a_split_catalog_needs_its_other_half(tables):
    tables.asteroids.write_text(BODIES)
    said = refusal(tables)
    assert "catalog_composition.csv" in said and "--stages 14" in said
    tables.classes.write_text(CLASSES % "2026-01-01")
    assert refusal(tables) == ""
    tables.classes.write_text(CLASSES % "2025-01-01")
    said = refusal(tables)
    assert "catalog_composition.csv" in said and "2025-01-01" in said
    assert refusal(tables, (1, 4)) == ""


def test_an_empty_table_is_no_table(tables):
    """It is what a copy cut short leaves, and the loader would die on it late."""
    tables.asteroids.write_text(CATALOG.splitlines(True)[0])
    said = refusal(tables)
    assert "asteroid_catalog.csv" in said and "no rows" in said


@pytest.mark.parametrize("given", [True, False])
def test_prices_for_another_destination_are_refused(tables, given):
    tables.delivery_destination = "leo"
    said = refusal(tables, destination_given=given)
    assert "--destination geo" in said and "--stages 24 --destination leo" in said
    assert ("No --destination was given" in said) is not given
    assert refusal(tables, (2, 4)) == ""


def test_a_price_table_that_names_no_destination_is_left_to_the_model(tables):
    (tables.folder / tables.calc.mineral_catalog_file).write_text("name\niron\n")
    assert refusal(tables) == ""


def test_the_list_of_inputs_says_what_is_here_and_how_big(tables, capsys):
    assert run_pipeline.report_inputs(tables) == 0
    said = capsys.readouterr().out
    assert said.count("[ok]") == 6 and "All present" in said
    tables.asteroids.write_text(BODIES)
    assert run_pipeline.report_inputs(tables) == 2
    said = capsys.readouterr().out
    assert said.count("[ok]") == 6 and "1 to put right" in said
    assert [line for line in said.splitlines()
            if line.split()[:4] == ["[MISSING]", "catalog_composition.csv", "Stage", "1"]]
    tables.classes.write_text(CLASSES % "2025-01-01")
    assert run_pipeline.report_inputs(tables) == 2
    assert "[BAD]     catalog_composition.csv" in capsys.readouterr().out


@pytest.fixture
def run(monkeypatch, tmp_path):
    """The launcher as it is started, on a folder with nothing in it."""
    master = run_pipeline.load_master()
    monkeypatch.setattr(master, "MASTER_CONFIG", copy.deepcopy(master.MASTER_CONFIG))

    def start(*words):
        """Its exit code for these words."""
        monkeypatch.setattr(sys, "argv", ["run_pipeline.py", "--output", str(tmp_path), *words])
        return run_pipeline.main()
    return start


@pytest.mark.parametrize("stages", [(), ("--stages", "4"), ("--stages", "1"), ("--stages", "14")])
def test_an_empty_folder_is_listed_file_by_file(run, capsys, stages):
    """Whichever stages were named: it is what is here that was asked."""
    assert run("--check-inputs", *stages) == 2
    said = capsys.readouterr().out
    assert said.count("[MISSING]") == 6 and "[ok]" not in said and "All present" not in said


@pytest.fixture
def installed(tables):
    """The same folder with a catalog release's record; the function writes it."""
    tables.catalog = catalog.CatalogConfig(output_dir=str(tables.folder))
    tables.mineral = types.SimpleNamespace(output_dir=str(tables.folder))

    def record(tag, **entries):
        """Say that `tag` is what is installed."""
        (tables.folder / tables.catalog.manifest_filename).write_text(
            json.dumps({"release_tag": tag, **entries}))
    tables.record = record
    return tables


def test_one_form_of_the_catalog_does_not_replace_the_other_unasked(installed):
    pin = installed.catalog.catalog_release
    whole, classes = CATALOG.encode(), (CLASSES % "2026-01-01").encode()
    installed.asteroids.write_bytes(whole)
    installed.classes.write_bytes(classes)
    installed.record(pin, catalog_csv={"bytes": len(whole)}, working_csv={"bytes": len(BODIES)},
                     files={"composition.csv": {"bytes": len(classes)}})
    asked = "\n".join(run_pipeline.overwrite_warning(installed, [1]))
    assert "Stage 1" in asked and "installed: %s, in another form" % pin in asked
    installed.catalog.full_catalog = True
    assert run_pipeline.overwrite_warning(installed, [1]) == []
    installed.asteroids.write_bytes(BODIES.encode())
    assert run_pipeline.overwrite_warning(installed, [1])
    installed.catalog.full_catalog = False
    assert run_pipeline.overwrite_warning(installed, [1]) == []


@pytest.mark.parametrize("tag, says", [
    ("data-2000-01-01", "data-2000-01-01"), (None, "one that names no release")])
def test_the_banner_names_the_catalog_the_run_reads(capsys, tmp_path, tag, says):
    cfg = copy.deepcopy(run_pipeline.load_master().MASTER_CONFIG)
    cfg.calc.input_dir = str(tmp_path)
    if tag:
        (tmp_path / cfg.catalog.manifest_filename).write_text(json.dumps({"release_tag": tag}))
    args = run_pipeline.build_parser(["cislunar"]).parse_args([])

    def line(stages):
        """The banner's line on the catalog."""
        run_pipeline.print_banner(args, run_pipeline.resolve(args), cfg, stages)
        return [words for words in capsys.readouterr().out.splitlines()
                if words.startswith("  Catalog ")][0]
    pin = cfg.catalog.catalog_release
    assert says in line([4]) and "[default: %s]" % pin in line([4])
    assert says not in line([1, 4]) and pin in line([1, 4]) and "[default]" in line([1, 4])
