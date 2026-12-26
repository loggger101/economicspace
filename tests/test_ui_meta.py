# -*- coding: utf-8 -*-
"""ui_meta.py: what the dashboard reads before it loads the model.

    python -m pytest tests
"""
import os
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
import ui_meta                                     # noqa: E402

# An interpreter without the engine, as every one is on the day it pulls the
# version that needs it: the package appears when it is asked for.
UPGRADED = """
import sys
from modules import _runtime
asked, real = set(), _runtime.install
class Missing:
    def find_spec(self, name, path=None, target=None):
        if name.split(".")[0] in ("spacecost", "spacemission") and name.split(".")[0] not in asked:
            raise ModuleNotFoundError("No module named %r" % name, name=name)
def install(required):
    asked.update(required)
    real(required)
_runtime.install = install
sys.meta_path.insert(0, Missing())
import ui_meta
print(sorted(ui_meta.CONFIG_SOURCES))
"""


def test_the_dashboard_installs_what_it_reads_settings_from():
    """ui.py imports ui_meta before master, so nothing has installed a pin yet."""
    ran = subprocess.run([sys.executable, "-X", "utf8", "-c", UPGRADED], cwd=REPO,
                         capture_output=True, text=True, timeout=120)
    assert ran.returncode == 0, ran.stderr[-600:]
    assert "calc" in ran.stdout


def test_every_config_is_in_the_file_named_for_it():
    """The help comes back empty, and says nothing, from a file without the class."""
    for sources in ui_meta.CONFIG_SOURCES.values():
        for path, name in sources:
            with open(path, encoding="utf-8") as fh:
                assert "\nclass %s" % name in fh.read(), (path, name)
