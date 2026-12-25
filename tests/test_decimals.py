# -*- coding: utf-8 -*-
"""pandas reads a CSV's decimals as it did when the numbers were recorded.

    python -m pytest tests

Needs the packages requirements.txt pins and no catalog.
"""

import functools
import math
import os
import re
import sys

import pandas as pd
import pytest
from packaging.requirements import Requirement

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

import platform_check  # noqa: E402
from modules import _runtime  # noqa: E402


@pytest.fixture
def rounded(monkeypatch):
    """pandas 3.1's reader on any pandas: every decimal correctly rounded."""
    read_csv = functools.partial(pd.read_csv, float_precision="round_trip")
    monkeypatch.setattr(pd, "read_csv", read_csv)
    monkeypatch.setattr(_runtime, "_decimals_said", False)


def test_the_installed_pandas_reads_as_measured():
    assert _runtime.decimals_problem() is None


def test_each_decimal_tells_the_two_readers_apart():
    for text, measured in _runtime._MEASURED_DECIMALS.items():
        off = abs(float.fromhex(measured) - float(text))
        assert 0 < off <= 4 * math.ulp(float(text)), text


@pytest.mark.filterwarnings("ignore:The 'float_precision'")
def test_another_reader_is_named_once(rounded, capsys):
    _runtime.install(["pandas"])
    _runtime.install(["pandas"])
    said = capsys.readouterr().out
    assert said.count("WARNING") == 1
    assert "pip install \"pandas<" in said and said.isascii()
    assert max(map(len, said.splitlines())) < 80


@pytest.mark.filterwarnings("ignore:The 'float_precision'")
def test_the_host_check_fails_on_another_reader(rounded, monkeypatch, capsys):
    from samebytes import parity
    monkeypatch.setattr(parity, "main", lambda *a, **k: 0)
    assert platform_check.main([]) == 1
    assert "NOT COMPARABLE" in capsys.readouterr().out


def test_the_host_check_passes_on_the_measured_one(monkeypatch):
    from samebytes import parity
    monkeypatch.setattr(parity, "main", lambda *a, **k: 0)
    assert platform_check.main([]) == 0


def test_the_limit_is_what_pip_is_asked_for_and_the_lock_meets_it():
    asked = Requirement(_runtime._requirement("pandas"))
    assert asked.name == "pandas" and asked.specifier
    with open(os.path.join(REPO, "requirements-lock.txt"), encoding="utf-8") as fh:
        locked = re.search(r"^pandas==(\S+)$", fh.read(), re.M).group(1)
    assert asked.specifier.contains(locked)
    assert not asked.specifier.contains("3.1.0")
    assert _runtime._requirement("numpy") == "numpy"
    assert _runtime._requirement("not-listed") == "not-listed"
