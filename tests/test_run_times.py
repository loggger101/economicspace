# -*- coding: utf-8 -*-
"""run_times.py, the logs behind it, and what is told to a user from it."""
import json
import os
import re
import shutil
import subprocess
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
import menu                                        # noqa: E402
import run_times                                   # noqa: E402
from verify_docs import runtime_findings           # noqa: E402


@pytest.fixture
def copy(tmp_path):
    """The files check 9 reads, free to be edited."""
    for name in ("run_times.py", "README.md"):
        shutil.copy(os.path.join(REPO, name), tmp_path)
    shutil.copytree(os.path.join(REPO, "runtimes"), tmp_path / "runtimes")
    return tmp_path


def edit(path, old, new):
    """Replace `old` in the file, once; it must be there."""
    text = path.read_text(encoding="utf-8")
    assert text.count(old) == 1, (old, text.count(old))
    path.write_text(text.replace(old, new), encoding="utf-8", newline="\n")


def test_the_figures_are_what_the_runs_took(copy):
    bad, read = runtime_findings(str(copy))
    assert bad == []
    # Both tables here, README's copy of one, and the two hours it quotes.
    cells = 4 * len(run_times.MEASURED_DEST_SECONDS)
    assert read == cells + len(run_times.MEASURED_CELL_SECONDS) + cells + 2


def test_every_measured_second_is_held(copy):
    """Two seconds off in any cell of either table is found."""
    text = (copy / "run_times.py").read_text(encoding="utf-8")
    tried = 0
    for name in ("MEASURED_DEST_SECONDS", "MEASURED_CELL_SECONDS"):
        start = text.index("\n%s: " % name)
        end = text.index("\n}", start)
        for found in re.finditer(r"(?<=[ (:])\d[\d_]*(?=[,)])", text[start:end]):
            for off in (-2, 2):
                at = start + found.start(), start + found.end()
                wrong = str(int(found.group().replace("_", "")) + off)
                (copy / "run_times.py").write_text(
                    text[:at[0]] + wrong + text[at[1]:], encoding="utf-8", newline="\n")
                assert any("the log says" in b for b in runtime_findings(str(copy))[0]), (
                    name, found.group())
                tried += 1
    assert tried == 2 * (4 * len(run_times.MEASURED_DEST_SECONDS)
                         + len(run_times.MEASURED_CELL_SECONDS))


@pytest.mark.parametrize("name, old, new, said", [
    ("README.md", "0.6 h at cislunar", "1.6 h at cislunar", "README says 1.6 h at cislunar"),
    ("README.md", "0.6 h at cislunar; 0.8 h at earth_surface", "hours", "no longer says"),
    ("README.md", "0.8 h at earth_surface", "0.8 h at the_moon", "the_moon, which has no"),
    ("run_times.py", 'MEASURED_CELL_CALC = "1.49.10"', 'MEASURED_CELL_CALC = "1.50.0"',
     "no log in runtimes/ timed it"),
])
def test_a_wrong_copy_is_found(copy, name, old, new, said):
    edit(copy / name, old, new)
    assert any(said in b for b in runtime_findings(str(copy))[0])


def test_a_row_of_readmes_table_is_held(copy):
    """A changed cell, a missing destination and one nobody measured."""
    text = (copy / "README.md").read_text(encoding="utf-8")
    (row,) = [line for line in text.split("\n") if re.match(r"^\| *`mars_orbit` *\| *[\d,]+ s", line)]
    for wrong, said in ((row.replace("624 s", "625 s"), "says 625 s"),
                        ("", "has no row for mars_orbit"),
                        (row + "\n" + row.replace("mars_orbit", "venus"), "row for 'venus'")):
        assert wrong != row
        (copy / "README.md").write_text(text.replace(row, wrong), encoding="utf-8", newline="\n")
        assert any(said in b for b in runtime_findings(str(copy))[0]), said


def test_a_table_without_its_logs_is_found(copy):
    shutil.rmtree(copy / "runtimes")
    assert len(runtime_findings(str(copy))[0]) == 4 * len(run_times.MEASURED_DEST_SECONDS) + 4


def test_a_run_record_is_read_the_way_spaceruns_writes_it(tmp_path):
    """Its tests hold `record.json` to this reader; these are the keys it uses."""
    cell = {"calc_version": "1.50.0", "destination": "leo", "ore": "benef",
            "search": "off", "rc": 0, "wall_s": 12.5}
    (tmp_path / "record.json").write_text(json.dumps(
        {"done": [cell, dict(cell, ore="raw", wall_s=None), dict(cell, search="on", rc=1)]}))
    assert run_times.timed_cells([str(tmp_path / "record.json")]) == {
        ("1.50.0", "leo", True, False): 12.5}


def test_the_solar_system_takes_the_time_of_every_place_in_space():
    """Not of one of them, and not Earth's, which it does not fly to."""
    import spacevalue
    for ore in (False, True):
        for search in (False, True):
            each = [run_times.expected_cell_seconds(hub, ore, search) for hub in spacevalue.HUBS]
            assert run_times.expected_cell_seconds("solar_system", ore, search) == sum(each)
    assert run_times.expected_cell_seconds("venus_orbit") is None


def test_a_figure_says_when_it_is_older_than_the_model():
    """And says nothing where it is not."""
    assert run_times.measured_cell_provenance(run_times.MEASURED_CELL_CALC) == ""
    assert run_times.measured_cell_provenance("99.0.0").endswith(
        "calc %s)" % run_times.MEASURED_CELL_CALC)


def test_the_menu_says_the_measured_hours():
    """Both of its texts, from the figures and not from a copy."""
    said = {word: text for word, _name, text in menu.MENU}["full"]
    for place in ("cislunar", "earth_surface"):
        hours = "%.1f h at %s" % (run_times.expected_cell_seconds(place) / 3600.0, place)
        assert hours in said and hours in menu.FULL


def test_the_menus_two_files_need_nothing_installed():
    """It comes up on a computer with only a Python."""
    done = subprocess.run([sys.executable, "-I", "-S", "-c",
                           "import sys; sys.path.insert(0, sys.argv[1]); import menu", REPO],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
