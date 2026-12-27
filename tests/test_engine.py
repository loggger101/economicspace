# -*- coding: utf-8 -*-
"""modules/_runtime.py's Rust engine: installed for the systems that have one
ready made, and never a reason for a run not to start."""

import os
import shutil
import subprocess
import sys

import pytest
import spacemission

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

from modules import _runtime  # noqa: E402

ENGINE = spacemission.ES_CORE_VERSION


@pytest.fixture
def pip(monkeypatch):
    """What pip was asked for, on an Intel or AMD Windows with no engine."""
    asked = []
    monkeypatch.setattr(_runtime.subprocess, "check_call", lambda line: asked.append(line))
    monkeypatch.setattr(_runtime.sysconfig, "get_platform", lambda: "win-amd64")
    monkeypatch.setattr(_runtime.metadata, "version", no_such_package)
    monkeypatch.delenv("ECONOMICSPACE_RUST", raising=False)
    monkeypatch.delenv("ASTEROID_PIPELINE_WORKER", raising=False)
    return asked


def no_such_package(name):
    """What importlib.metadata does for a package that is not installed."""
    raise _runtime.metadata.PackageNotFoundError(name)


@pytest.mark.parametrize("system, ending", [
    ("win-amd64", "-win_amd64.whl"),
    ("linux-x86_64", "-manylinux_2_28_x86_64.whl"),
    ("linux-aarch64", "-manylinux_2_28_aarch64.whl")])
def test_each_system_gets_its_own_file_with_its_checksum(pip, monkeypatch, system, ending):
    monkeypatch.setattr(_runtime.sysconfig, "get_platform", lambda: system)
    _runtime.install_engine()
    address = pip[0][-1]
    assert len(pip) == 1 and "--no-deps" in pip[0]
    assert "/spacemission/releases/download/engine-%s/es_core-%s-" % (ENGINE, ENGINE) in address
    name, _, checksum = address.partition("#sha256=")
    assert name.endswith(ending) and len(checksum) == 64


@pytest.mark.parametrize("system", ["macosx-14.0-arm64", "win32", "win-arm64", "linux-armv7l"])
def test_a_system_without_a_file_is_left_alone(pip, monkeypatch, system):
    """Its build needs a Rust toolchain, which nobody is asked to have."""
    monkeypatch.setattr(_runtime.sysconfig, "get_platform", lambda: system)
    _runtime.install_engine()
    assert pip == []


def test_the_engine_of_another_release_is_replaced_and_its_own_is_kept(pip, monkeypatch):
    monkeypatch.setattr(_runtime.metadata, "version", lambda name: ENGINE)
    _runtime.install_engine()
    assert pip == []
    monkeypatch.setattr(_runtime.metadata, "version", lambda name: "0.0.1")
    _runtime.install_engine()
    assert len(pip) == 1


@pytest.mark.parametrize("name, value", [
    ("ECONOMICSPACE_RUST", "0"), ("ASTEROID_PIPELINE_WORKER", "silenced")])
def test_nothing_is_fetched_for_a_run_in_python_or_by_a_worker(pip, monkeypatch, name, value):
    monkeypatch.setenv(name, value)
    _runtime.install_engine()
    assert pip == []


@pytest.mark.parametrize("why", [OSError("no pip"), subprocess.CalledProcessError(1, "pip")])
def test_a_failed_install_is_said_and_stops_nothing(pip, monkeypatch, capsys, why):
    def fail(line):
        """pip, offline."""
        raise why
    monkeypatch.setattr(_runtime.subprocess, "check_call", fail)
    _runtime.install_engine()
    said = capsys.readouterr().out
    assert "WARNING" in said and "Python" in said and "requirements-rust.txt" in said


def test_no_requirements_file_is_no_engine(pip, monkeypatch, tmp_path):
    monkeypatch.setattr(_runtime, "_ROOT", str(tmp_path))
    _runtime.install_engine()
    assert pip == []
    shutil.copy(os.path.join(REPO, "requirements-rust.txt"), tmp_path)
    _runtime.install_engine()
    assert len(pip) == 1


def test_stage_4_asks_for_it_before_it_loads_the_model():
    """The model looks for the engine once, as it is imported."""
    code = ("import sys, modules._runtime as r\n"
            "r.install_engine = lambda: print('ASKED', 'spacemission.calc' in sys.modules)\n"
            "import modules.calc\n")
    answer = subprocess.run([sys.executable, "-X", "utf8", "-c", code], cwd=REPO,
                            capture_output=True, text=True, timeout=120)
    assert "ASKED False" in answer.stdout, answer.stderr
