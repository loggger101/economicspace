# -*- coding: utf-8 -*-
"""ui.py: the dashboard comes up, and shows its Results page with spaceview.

    python -m pytest tests

The page itself is tested in spaceview.
"""
import os
import sys

import pandas as pd
import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)


@pytest.fixture
def dashboard(tmp_path):
    """The dashboard, on a folder with nothing in it."""
    import master
    before = master.MASTER_CONFIG.output_dir
    master.MASTER_CONFIG.output_dir = str(tmp_path)
    yield AppTest.from_file(os.path.join(REPO, "ui.py"), default_timeout=300)
    master.MASTER_CONFIG.output_dir = before


def test_it_comes_up_with_nothing_built(dashboard):
    at = dashboard.run()
    assert not at.exception, at.exception
    assert not [m for m in at.metric if m.label == "Best target"]


def test_it_shows_the_results_on_disk(dashboard, tmp_path):
    pd.DataFrame({
        "designation": ["2018 DT", "433"], "viable": [False, False],
        "gross_value_usd": [1e9, 1e9], "total_cost_usd": [5e9, 9e9],
        "profit_usd": [-4e9, -8e9]}).to_csv(tmp_path / "profitability_catalog.csv", index=False)
    dashboard.session_state["goto_results"] = True
    at = dashboard.run()
    assert not at.exception, at.exception
    assert {m.label: m.value for m in at.metric}["Best target"] == "2018 DT"


def test_mars_is_drawn_where_the_model_flies_to():
    import master
    from spaceview.page import A_MARS_AU
    assert A_MARS_AU == master.A_MARS_AU
