# -*- coding: utf-8 -*-
"""menu.py, and the launcher that hands over to it on this host.

    python -m pytest tests

No stage is run: the commands menu.py would start are recorded instead.
"""
import os
import shutil
import subprocess
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
import menu                                        # noqa: E402

RUN = ("run_pipeline.py", "--preset")
COMMANDS = {
    ("quick",): [RUN + ("quick", "--destination", "cislunar", "--yes")],
    ("quick", "leo"): [RUN + ("quick", "--destination", "leo", "--yes")],
    ("QUICK", "leo"): [RUN + ("quick", "--destination", "leo", "--yes")],
    ("rerun", "mars_surface"): [
        RUN + ("quick", "--stages", "4", "--destination", "mars_surface", "--yes")],
    ("standard", "geo"): [
        RUN + ("standard", "--stages", "4", "--destination", "geo", "--yes")],
    ("full", "gto"): [RUN + ("full", "--destination", "gto", "--yes")],
    ("verify",): [("verify_stage1.py",), ("verify_stage2.py",)],
    ("inputs",): [("run_pipeline.py", "--stages", "4", "--check-inputs")],
    ("platform", "--lock", "requirements-lock.txt"): [
        ("platform_check.py", "--lock", "requirements-lock.txt")],
    ("help",): [("run_pipeline.py", "--help")],
    ("--help",): [("run_pipeline.py", "--help")],
    ("-h",): [("run_pipeline.py", "--help")],
}


@pytest.fixture
def started(monkeypatch):
    """What menu.py starts, and the exit code each command gives back."""
    calls, codes = [], {}

    def record(*args, **kwargs):
        calls.append(args)
        return codes.get(args[0], 0)
    monkeypatch.setattr(menu, "python", record)
    calls_and_codes = type("Started", (), {"calls": calls, "codes": codes})
    return calls_and_codes


@pytest.fixture
def answers(monkeypatch):
    """Type these at the menu, then nothing more: the console is gone."""
    def give(*lines):
        left = list(lines)

        def answer(prompt=""):
            if not left:
                raise EOFError
            return left.pop(0)
        monkeypatch.setattr("builtins.input", answer)
    return give


@pytest.mark.parametrize("argv", COMMANDS, ids=" ".join)
def test_an_argument_starts_its_command_and_asks_nothing(argv, started, monkeypatch):
    monkeypatch.setattr("builtins.input", lambda *a: pytest.fail("it prompted"))
    assert menu.main(list(argv)) == 0
    assert started.calls == COMMANDS[argv]


@pytest.mark.parametrize("argv", [["quick", "nowhere"], ["nonsense"]])
def test_a_wrong_word_starts_nothing(argv, started, capsys):
    assert menu.main(argv) == 2
    assert not started.calls
    assert argv[-1] in capsys.readouterr().out


def test_a_failure_comes_back_as_the_exit_code(started):
    started.codes["run_pipeline.py"] = 7
    assert menu.main(["quick"]) == 7


@pytest.mark.parametrize("which", ["verify_stage1.py", "verify_stage2.py"])
def test_verify_runs_both_and_fails_on_either(which, started):
    started.codes[which] = 7
    assert menu.main(["verify"]) == 1
    assert len(started.calls) == 2


def test_the_menu_asks_and_leaves_the_confirmation_to_the_run(started, answers):
    answers("3", "4", "", "q")
    assert menu.main([]) == 0
    assert started.calls == [RUN + ("quick", "--stages", "4", "--destination", "mars_surface")]


def test_the_menu_takes_a_word_and_a_blank_destination(started, answers):
    answers("standard", "", "", "quit")
    assert menu.main([]) == 0
    assert started.calls == [
        RUN + ("standard", "--stages", "4", "--destination", "cislunar")]


def test_a_number_that_is_no_destination_flies_nowhere(started, answers, capsys):
    answers("2", "10", "", "q")
    menu.main([])
    assert not started.calls
    assert "10" in capsys.readouterr().out


@pytest.mark.parametrize("typed", [[], ["x"] * 9], ids=["nobody there", "nine wrong answers"])
def test_the_menu_ends_when_nobody_is_there(typed, started, answers):
    answers(*typed)
    assert menu.main([]) == 1
    assert not started.calls


def test_every_choice_shown_is_one_the_menu_takes(started, monkeypatch):
    monkeypatch.setattr(menu, "dashboard", lambda *a: 0)
    for word, _, _ in menu.MENU:
        assert menu.do(word, [], True) is not None, word


def test_ctrl_c_waits_for_the_run_to_close_itself_down(monkeypatch):
    """Popen.wait gives up on Ctrl-C, and subprocess.call then kills the run."""
    seen = []

    class Child:
        def __init__(self, command, cwd):
            seen.append(command)

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            pass

        def wait(self):
            seen.append("wait")
            if len(seen) < 4:
                raise KeyboardInterrupt
            return 130
    monkeypatch.setattr(menu.subprocess, "Popen", Child)
    assert menu.python("run_pipeline.py") == 130
    assert seen == [[sys.executable, "run_pipeline.py"]] + ["wait"] * 3


def test_this_hosts_launcher_hands_over_every_argument(tmp_path):
    """The real run.bat or run.sh, with a menu.py that says what reached it."""
    for name in ("run.bat", "run.sh"):
        shutil.copy(os.path.join(REPO, name), tmp_path)
    (tmp_path / "menu.py").write_text(
        "import sys\nprint('GOT', sys.argv[1:])\nsys.exit(7)\n", encoding="utf-8")
    command = (["cmd", "/c", str(tmp_path / "run.bat")] if os.name == "nt"
               else ["bash", "run.sh"])
    ran = subprocess.run(command + ["rerun", "leo"], cwd=tmp_path, capture_output=True,
                         text=True, stdin=subprocess.DEVNULL, timeout=120)
    assert "GOT ['rerun', 'leo']" in ran.stdout, ran.stdout + ran.stderr
    assert ran.returncode == 7
