# -*- coding: utf-8 -*-
"""ui_meta.py: what the dashboard reads before it loads the model.

    python -m pytest tests
"""
import dataclasses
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


def configs():
    """The four stages' settings, by the names ui_meta calls them."""
    import master
    return {"catalog": master.CATALOG_CONFIG, "mineral": master.MINERAL_CONFIG,
            "transport": master.TRANSPORT_CONFIG, "calc": master.CALC_CONFIG}


def test_every_name_listed_is_a_setting():
    """A renamed setting would lose its place, its limits or its choices, and say nothing."""
    fields = {key: {f.name for f in dataclasses.fields(obj)} for key, obj in configs().items()}
    somewhere = set().union(*fields.values())
    for names in (ui_meta.PATH_FIELDS, ui_meta.BOUNDS, ui_meta.CHOICES,
                  ui_meta.READONLY_FIELDS, ui_meta.SUPPRESSED_FIELDS):
        assert set(names) <= somewhere, set(names) - somewhere
    for section, names in ui_meta.SUPPRESSED_BY_SECTION.items():
        assert names <= fields[section]
    for _title, _blurb, listed in ui_meta.CURATED_GROUPS:
        for section, name in listed:
            assert name in fields.get(section, ui_meta.SUPPRESSED_FIELDS), (section, name)


def test_the_front_page_is_the_pipelines_groups_around_the_models():
    from spacemission import dials
    titles = [title for title, _, _ in ui_meta.CURATED_GROUPS]
    model = [title for title, _, _ in dials.GROUPS]
    assert titles == ["Destination", model[0], "Catalog", *model[1:], "Data sources"]
    assert model[0] == "Run size"


def test_every_default_is_inside_the_limits_of_its_control():
    """Streamlit refuses to draw one that is not."""
    for section, obj in configs().items():
        for spec in ui_meta.build_field_specs(obj, section):
            if spec.bounds and spec.default is not None:
                low, high, step = spec.bounds
                assert low <= spec.default <= high and step > 0, (section, spec.name)


def test_every_config_is_in_the_file_named_for_it():
    """The help comes back empty, and says nothing, from a file without the class."""
    for sources in ui_meta.CONFIG_SOURCES.values():
        for path, name in sources:
            with open(path, encoding="utf-8") as fh:
                assert "\nclass %s" % name in fh.read(), (path, name)
