# -*- coding: utf-8 -*-
"""run_pipeline.py: a run whose tables cannot carry it is refused before it starts.

What the tables need is the model's to say, and is tested in spacemission
(`spacemission.ready`).  Here: that the launcher asks it, and tells a person
which stage to run.
"""

import os
import sys
import types

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

import run_pipeline  # noqa: E402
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
    assert run_pipeline.report_inputs(tables, [4]) == 0
    said = capsys.readouterr().out
    assert said.count("[ok]") == 6 and "All present" in said
    tables.asteroids.write_text(BODIES)
    assert run_pipeline.report_inputs(tables, [4]) == 2
    said = capsys.readouterr().out
    assert said.count("[ok]") == 6 and "1 to put right" in said
    assert [line for line in said.splitlines()
            if line.split()[:4] == ["[MISSING]", "catalog_composition.csv", "Stage", "1"]]
    tables.classes.write_text(CLASSES % "2025-01-01")
    assert run_pipeline.report_inputs(tables, [4]) == 2
    assert "[BAD]     catalog_composition.csv" in capsys.readouterr().out


def test_the_list_leaves_out_what_a_stage_of_the_run_will_write(tables, capsys):
    tables.asteroids.unlink()
    assert run_pipeline.report_inputs(tables, [1, 4]) == 0
    said = capsys.readouterr().out
    assert said.count("[ok]") == 5 and "asteroid_catalog.csv" not in said
