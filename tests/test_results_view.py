# -*- coding: utf-8 -*-
"""results_view.py: the page that shows a results file.

    python -m pytest tests

It is opened as Streamlit opens it, on a file made here, with every package of
the pipeline out of reach.
"""
import os
import sys

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

# An archive is opened on a machine that may have none of these.
PIPELINE = ("master", "modules", "run_pipeline", "ui_meta", "spacecost", "spacevalue",
            "spacemission", "samebytes")


class Apart:
    """Refuse the pipeline to whatever imports it."""

    def find_spec(self, name, path=None, target=None):
        if name.split(".")[0] in PIPELINE:
            raise ModuleNotFoundError("out of reach: " + name, name=name)


@pytest.fixture
def apart(monkeypatch):
    """Put the pipeline out of reach, what another test loaded included."""
    for name in list(sys.modules):
        if name.split(".")[0] in PIPELINE + ("results_view",):
            monkeypatch.delitem(sys.modules, name)
    monkeypatch.setattr(sys, "meta_path", [Apart()] + sys.meta_path)


@pytest.fixture
def results(tmp_path, apart):
    """Two bodies, the better of them with no name, as most have none."""
    path = tmp_path / "cell.csv.gz"
    pd.DataFrame({
        "designation": ["2018 DT", "433"], "name": [None, "Eros"],
        "spectral_type": ["C", "S"], "viable": [False, False],
        "gross_value_usd": [1e9, 1e9], "total_cost_usd": [5e9, 9e9],
        "profit_usd": [-4e9, -8e9], "vehicle": ["New Glenn", "Starship"],
        "propellant": ["Iodine", None], "max_payload_kg": [1000.0, None],
    }).to_csv(path, index=False)
    return path


def opened(results, catalog=""):
    """The page as it comes up on `results`."""
    at = AppTest.from_string(
        "import results_view\nresults_view.page(%r, %r)\n" % (str(results), str(catalog)),
        default_timeout=120)
    at.run()
    assert not at.exception, at.exception
    return at


def test_it_opens_a_compressed_archive_without_the_pipeline(results):
    at = opened(results)
    shown = {m.label: m.value for m in at.metric}
    assert shown["Asteroids evaluated"] == "2"
    assert shown["Best cost / revenue"].startswith("5.00")


def test_a_body_with_no_name_goes_by_its_designation(results):
    at = opened(results)
    assert {m.label: m.value for m in at.metric}["Best target"] == "2018 DT"
    target = next(box for box in at.selectbox if box.label == "Target")
    assert "2018 DT" in target.options[0] and "Eros" in target.options[1]


def test_a_column_the_file_lacks_reads_as_absent(results):
    frame = pd.read_csv(results, dtype={"designation": str})
    frame[["designation", "gross_value_usd", "total_cost_usd"]].to_csv(results, index=False)
    at = opened(results)
    said = [m.value for m in at.metric] + [m.value for m in at.markdown]
    assert not [text for text in said if "nan" in str(text).split()]


@pytest.mark.parametrize("make, said", [
    (lambda p: p.unlink(), "No profitability catalog"),
    (lambda p: pd.DataFrame({"designation": []}).to_csv(p, index=False), "empty")])
def test_a_file_with_nothing_in_it_says_so(results, make, said):
    make(results)
    at = opened(results)
    assert said in " ".join(m.value for m in list(at.info) + list(at.warning))


def test_mars_is_drawn_where_the_model_flies_to():
    import master
    import results_view
    assert results_view.A_MARS_AU == master.A_MARS_AU
