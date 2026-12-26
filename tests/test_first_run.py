# -*- coding: utf-8 -*-
"""A computer with Python and nothing else: each stage asks pip for what it
needs before it imports any of it."""

import os
import subprocess
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# -S leaves every installed package off sys.path, and the pip that is asked is
# this one, which says what for and ends the run.
BARE = """
import subprocess, sys
def pip(line):
    print("ASKED", *line)
    sys.exit(0)
subprocess.check_call = pip
import modules.%s
"""


@pytest.mark.parametrize("stage, needs", [
    ("catalog", "requests"), ("mineral_value", "spacevalue"),
    ("transportation", "spacecost"), ("calc", "spacemission")])
def test_a_stage_asks_for_its_packages_first(stage, needs):
    run = subprocess.run([sys.executable, "-S", "-X", "utf8", "-c", BARE % stage],
                         cwd=REPO, capture_output=True, text=True, timeout=60)
    asked = [line for line in run.stdout.splitlines() if line.startswith("ASKED")]
    assert len(asked) == 1 and needs in asked[0], run.stderr or run.stdout
