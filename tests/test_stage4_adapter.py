# -*- coding: utf-8 -*-
"""modules/calc.py: Stage 4 is the spacemission package under this name.

    python -m pytest tests

Needs the packages requirements.txt pins and no catalog.
"""

import json
import os
import subprocess
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

import master  # noqa: E402
import modules.calc  # noqa: E402
import spacemission  # noqa: E402
import spacemission.calc as engine  # noqa: E402
from modules import _runtime, mineral_value  # noqa: E402


def run(code, **env):
    """`code` in a fresh interpreter at the repository root."""
    return subprocess.run([sys.executable, "-X", "utf8", "-c", code], cwd=REPO,
                          env=dict(os.environ, **env), capture_output=True,
                          text=True, timeout=120)


def test_one_object():
    assert modules.calc is engine
    assert sys.modules["modules.calc"] is engine
    assert master.calc is engine
    assert master.CALC_CONFIG is engine.CONFIG


def test_a_switch_set_here_is_the_engines(monkeypatch):
    monkeypatch.setattr(modules.calc, "_NATIVE_FRAME", "planted")
    assert vars(engine)["_NATIVE_FRAME"] == "planted"
    assert engine.build_profitability_catalog.__globals__["_NATIVE_FRAME"] == "planted"


def test_stages_1_to_3_are_registered():
    from spacemission import _runtime as engines
    assert engines.owner("mineral_value") is mineral_value
    assert engines.owner("catalog") is sys.modules["modules.catalog"]
    assert engines.owner("transportation") is sys.modules["modules.transportation"]


def test_the_stamp_check_names_a_stale_stage_2_table(capsys):
    import pandas as pd
    engine.stamp_check({"minerals": pd.DataFrame({"pipeline_version": ["0.0.1"]})})
    said = capsys.readouterr().out
    assert "0.0.1" in said and mineral_value.CONFIG.pipeline_version in said


def test_the_dashboard_reads_the_engines_progress_line():
    """`ui.py` sizes its bar from what Stage 4 prints; a miss raises nothing."""
    import ast
    import inspect
    import re
    with open(os.path.join(REPO, "ui.py"), encoding="utf-8") as fh:
        reads, = [node.value.args[0].value for node in ast.parse(fh.read()).body
                  if isinstance(node, ast.Assign)
                  and getattr(node.targets[0], "id", "") == "_COUNT_RE"]
    line, = re.findall(r'print\(f"(.*) evaluated ', inspect.getsource(engine))
    found = re.search(reads, line.format(i=1234, n=1596882) + " evaluated")
    assert found and found.groups() == ("1,234", "1,596,882")


def test_the_manifest_names_this_repositorys_commit():
    from spacemission import _runtime as engines
    assert engines.application_commit() == _runtime.source_commit()


def test_default_folders_that_differ_are_refused():
    answer = run("import os, tempfile\n"
                 "import spacemission._runtime\n"
                 "os.environ['ASTEROID_PIPELINE_OUTPUT_DIR'] = tempfile.gettempdir()\n"
                 "import modules.calc\n")
    assert answer.returncode != 0
    assert "asteroid_pipeline" in answer.stderr and "Stage 4" in answer.stderr


# A pool started under a `__main__` with no spec, as the dashboard's is.  A
# worker that imported this repository would run that file again, and import
# Stages 1 to 3 with their pin guard, once per worker.
POOL = """
import json, sys
sys.path.insert(0, %r)
import multiprocessing as mp

if __name__ == "__main__":
    import modules.calc as calc
    with calc._spawn_environment():
        with mp.get_context("spawn").Pool(1) as pool:
            pool.apply(calc.window_phasing_au, ("cislunar",))
            names = pool.apply(eval, ("sorted(__import__('sys').modules)",))
    print(json.dumps(names))
"""


def test_a_worker_imports_the_engine_and_not_this_repository(tmp_path):
    script = tmp_path / "caller.py"
    script.write_text(POOL % REPO, encoding="utf-8")
    answer = subprocess.run([sys.executable, "-X", "utf8", str(script)], cwd=REPO,
                            capture_output=True, text=True, timeout=120)
    assert answer.returncode == 0, answer.stderr
    names = json.loads(answer.stdout.splitlines()[-1])
    assert "spacemission.calc" in names and "spacevalue.cargo" in names
    assert not [n for n in names if n.split(".")[0] in ("master", "modules", "ui", "spacecost")]


def test_another_tag_is_reinstalled_or_named(monkeypatch):
    """The pin guard holds spacemission as it holds spacecost and spacevalue."""
    tag = _runtime.PIP_SPEC["spacemission"].rsplit("@", 1)[-1]
    assert tag == "v" + spacemission.__version__
    monkeypatch.setattr(spacemission, "__version__", "0.0.9")
    monkeypatch.setattr(_runtime.subprocess, "check_call",
                        lambda *a, **k: (_ for _ in ()).throw(OSError("no network")))
    with pytest.raises(RuntimeError) as said:
        _runtime.install(["spacemission"])
    assert "0.0.9" in str(said.value) and tag[1:] in str(said.value)


def test_run_as_a_script_it_is_stage_4(tmp_path):
    """`python modules/calc.py` starts the run, and says which inputs it lacks."""
    answer = subprocess.run([sys.executable, "-X", "utf8", os.path.join("modules", "calc.py")],
                            cwd=REPO, capture_output=True, text=True, timeout=120,
                            env=dict(os.environ, ASTEROID_PIPELINE_OUTPUT_DIR=str(tmp_path)))
    assert "asteroid_catalog.csv" in answer.stdout + answer.stderr
    assert not os.listdir(tmp_path)
