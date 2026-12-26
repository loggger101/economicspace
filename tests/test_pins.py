# -*- coding: utf-8 -*-
"""A package that is not on PyPI is asked for by the one line that pins it, and
pip is never asked for it by name: whoever registered the name would answer."""

import os
import re
import shutil
import subprocess
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

from modules import _runtime  # noqa: E402

HOME = {"spacecost": "requirements.txt", "spacevalue": "requirements.txt",
        "spacemission": "requirements.txt", "samebytes": "requirements-verify.txt",
        "spaceview": "requirements-ui.txt"}


def test_the_packages_and_the_file_each_is_pinned_in():
    assert _runtime.PINNED_IN == HOME


@pytest.mark.parametrize("package, home", HOME.items())
def test_a_pin_is_the_address_on_its_line(package, home):
    with open(os.path.join(REPO, home), encoding="utf-8") as fh:
        address, = re.findall(r"^%s @ (\S+)$" % package, fh.read(), re.M)
    assert _runtime.PIP_SPEC[package] == address
    assert re.fullmatch(r"git\+https://github\.com/loggger101/%s@v\d+\.\d+\.\d+" % package,
                        address)


# Another interpreter on a copy of the repository.  -S leaves every installed
# package off sys.path, and the pip that is asked says what for and does nothing.
ASK = """
import subprocess, sys
sys.path[:0] = [%r, "stubs"]
subprocess.check_call = lambda line: print("ASKED", *line)
from modules import _runtime
_runtime.install([%r])
"""


@pytest.fixture
def copy(tmp_path):
    """The repository's `modules/` and requirement files, free to be edited."""
    shutil.copytree(os.path.join(REPO, "modules"), tmp_path / "modules",
                    ignore=shutil.ignore_patterns("__pycache__"))
    for name in set(HOME.values()):
        shutil.copy(os.path.join(REPO, name), tmp_path)
    return tmp_path


def rewrite(copy, package, change):
    """Put `change(line)` where the package's line is."""
    path = copy / HOME[package]
    lines = path.read_text(encoding="utf-8").splitlines()
    at, = [i for i, line in enumerate(lines) if line.startswith(package + " @ ")]
    lines[at:at + 1] = change(lines[at])
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def ask(copy, package):
    """What `install([package])` does there: what pip was asked for, and stderr."""
    run = subprocess.run([sys.executable, "-S", "-X", "utf8", "-c", ASK % (str(copy), package)],
                         cwd=copy, capture_output=True, text=True, timeout=60)
    return [line for line in run.stdout.splitlines() if line.startswith("ASKED")], run.stderr


UNREADABLE = {
    "gone": lambda line: [],
    "twice": lambda line: [line, line],
    "no tag": lambda line: [line.rsplit("@", 1)[0]],
    "a branch": lambda line: [line.rsplit("@", 1)[0] + "@main"],
    "a marker": lambda line: [line + " ; python_version > '3'"],
    "from PyPI": lambda line: [line.split(" @ ")[0]]}


@pytest.mark.parametrize("here", [False, True], ids=["missing", "installed"])
@pytest.mark.parametrize("package, how", [(package, "gone") for package in HOME]
                         + [("spacecost", how) for how in UNREADABLE if how != "gone"])
def test_a_pin_nobody_can_read_is_refused(copy, package, how, here):
    if here:
        (copy / "stubs" / package).mkdir(parents=True)
        (copy / "stubs" / package / "__init__.py").write_text("__version__ = '1'\n")
    rewrite(copy, package, UNREADABLE[how])
    asked, said = ask(copy, package)
    assert asked == []
    assert "RuntimeError" in said and HOME[package] in said and package + " @ git+" in said


def test_a_missing_file_is_refused_too(copy):
    (copy / "requirements-ui.txt").unlink()
    asked, said = ask(copy, "spaceview")
    assert asked == [] and "RuntimeError" in said and "requirements-ui.txt" in said


@pytest.mark.parametrize("package", HOME)
def test_a_comment_after_the_tag_is_not_part_of_it(copy, package):
    rewrite(copy, package, lambda line: [line + "  # why this one"])
    asked, said = ask(copy, package)
    assert len(asked) == 1 and asked[0].endswith(" " + _runtime.PIP_SPEC[package]), said


def test_a_package_the_table_does_not_know_keeps_its_tag(copy):
    """Forgotten in `PINNED_IN`, it is still asked for by its whole line."""
    line = "newpkg @ git+https://example.invalid/newpkg@v1.0.0"
    with open(copy / "requirements.txt", "a", encoding="utf-8") as fh:
        fh.write(line + "\n")
    asked, said = ask(copy, "newpkg")
    assert len(asked) == 1 and asked[0].endswith(" -q " + line), said
