# -*- coding: utf-8 -*-
"""The menu behind run.bat and run.sh: what each choice is and what it starts.

Each launcher finds a Python and hands over its arguments; run.sh also keeps
`setup`, which builds the environment this would run in.  Standard library
only, and run_times.py, which is too, so the menu comes up before anything is
installed.  Every run goes
through run_pipeline.py or the dashboard, and no model behaviour lives here.

NOTHING PROMPTS ONCE AN ARGUMENT WAS GIVEN, and such a run is told `--yes`.  A
scheduled job holds stdin open and never writes to it, so a question there
hangs.  Typing `quick` is asking for it; a choice made in the menu is still
asked before Stages 1 to 3 overwrite a file.
"""
import importlib.util
import os
import subprocess
import sys

import run_times

HERE = os.path.dirname(os.path.abspath(__file__))
WINDOWS = os.name == "nt"
ME = "run.bat" if WINDOWS else "./run.sh"
START_HERE = "_START HERE.vbs"

# cislunar first, so it is the default: the prices on disk are normally its.
# verify_docs.py check 17 holds this to the model's list.
DESTINATIONS = ("cislunar", "lunar_surface", "leo", "mars_surface",
                "earth_surface", "mars_orbit", "geo", "gto", "solar_system")

# The three presets are run_pipeline.py's own.
RUNS = {"quick": ("--preset", "quick"),
        "rerun": ("--preset", "quick", "--stages", "4"),
        "standard": ("--preset", "standard", "--stages", "4"),
        "full": ("--preset", "full")}

# (word, name, what it says); its place is its number.  README lists the same
# words (check 7) and the same hours (check 9).
HOURS = "%s; %s" % (run_times.cell_hours("cislunar"), run_times.cell_hours("earth_surface"))
MENU = (
    ("ui", "Dashboard", "open it in a browser  (recommended)"),
    ("quick", "Quick run", "all four stages, 400-row sample\n"
     "(the first run downloads 140 MB)"),
    ("rerun", "Quick re-run", "Stage 4 only, reuses the catalogs on disk"),
    ("standard", "Standard run", "Stage 4 only, 20,000-row sample"),
    ("full", "Full run", "THE PIPELINE DEFAULTS on every row:\n"
     "beneficiated, programme search on\n"
     "%s\n"
     "(Stage 4 alone, calc %s)" % (HOURS, run_times.MEASURED_CELL_CALC)),
    ("verify", "Verify", "check the Stage 1 and 2 tables against their pins"),
    ("help", "Command-line help", "every flag of run_pipeline.py"),
    ("inputs", "Inputs", "are the files Stage 4 reads on this disk"),
    ("platform", "Platform", "can this machine reproduce the numbers  (~10 s)"),
    ("campaign", "Campaign", "where full measured runs start"),
)

FULL = """
  THE PIPELINE DEFAULTS: every row of the catalog, beneficiated, with the
  programme search on.  This preset overrides nothing; it is what a
  configure-nothing run does.  Stage 4 alone is
  %s, the config default
  (measured at calc %s).  Budget most of a day if Stages 1-3 run too.

  Ctrl-C is safe.  Each stage writes its CSV before the next one starts.
""" % (HOURS, run_times.MEASURED_CELL_CALC)


def python(*args, last=False):
    """Run one of this repository's scripts with this Python; its exit code.

    `last` says nothing follows it here.  Off Windows this process then becomes
    the script, so a signal sent to the launcher (`docker stop`) reaches the
    run and not a parent that would leave it behind.  Windows has no such call.
    """
    command = [sys.executable] + list(args)
    sys.stdout.flush()
    if last and not WINDOWS:
        os.execv(sys.executable, command)
    with subprocess.Popen(command, cwd=HERE) as child:
        while True:
            try:
                return child.wait()
            except KeyboardInterrupt:
                # The run was sent it too, and is closing its workers down.
                # subprocess.call would lose its exit code, and off Windows
                # would kill it a quarter of a second later.
                continue


def ask(question):
    """What was typed, or None where nobody is there to type."""
    try:
        return input("  %s: " % question).strip().lower()
    except EOFError:
        return None


def destination(args, scripted):
    """Where to fly, or None if what was given is not a destination.

    Stage 2 decides what a kilogram sells for and Stage 4 the way there, and
    the two must agree; run_pipeline.py sets both from this one value.
    """
    if args:
        given = args[0].lower()
    elif scripted:
        return DESTINATIONS[0]
    else:
        print("\n  Where is the material sold?")
        for i, name in enumerate(DESTINATIONS, 1):
            print("    [%d] %s%s" % (i, name, "" if i > 1 else "  (default)"))
        given = ask("Choose [1]") or "1"
        if given.isdigit() and 1 <= int(given) <= len(DESTINATIONS):
            given = DESTINATIONS[int(given) - 1]
    if given in DESTINATIONS:
        return given
    print("  '%s' is not a destination.  One of:\n    %s" % (given, " ".join(DESTINATIONS)))
    return None


def addresses(port):
    """Where another machine reaches this one.  0.0.0.0 is not an address to type."""
    try:
        said = subprocess.run(["hostname", "-I"], capture_output=True, text=True)
        found = said.stdout.split() if said.returncode == 0 else []
    except OSError:
        found = []
    return ["http://%s:%s" % (ip, port) for ip in found]


def dashboard(args):
    """Open the dashboard: with no console on Windows, in the foreground elsewhere.

    Windows goes through `_START HERE.vbs`, so both ways in are one, and
    because Windows Script Host passes none of our handles on: a dashboard
    started from here would hold a redirected `run.bat ui > log` until it was
    closed.  Elsewhere there may be no desktop to put a control window on, so
    Ctrl-C is the stop button.
    """
    if WINDOWS and os.path.exists(os.path.join(HERE, START_HERE)):
        print("\n  Opening the dashboard.  It appears in your browser, and a small\n"
              "  control window lets you stop it.")
        subprocess.Popen(["wscript.exe", START_HERE], cwd=HERE)
        return 0
    if importlib.util.find_spec("streamlit") is None:
        print("  streamlit is not installed in %s.\n  Run:  %s" % (
            sys.executable, "%s -m pip install -r requirements-ui.txt" % sys.executable
            if WINDOWS else "./run.sh setup"))
        return 1
    port = args[0] if args else "8501"
    serve = ("-m", "streamlit", "run", "ui.py", "--server.port", port)
    print("\n  Dashboard starting.  Ctrl-C stops it.")
    if WINDOWS:
        return python(*serve, last=True)
    for url in addresses(port):
        print("      " + url)
    print("      http://localhost:%s     (only from this machine)\n\n"
          "  If nothing loads from another machine the port is closed:\n"
          "      sudo ufw allow %s/tcp\n"
          "  or forward it over the ssh session you already have:\n"
          "      ssh -L %s:localhost:%s <user>@<this-host>\n" % ((port,) * 4))
    return python(*serve, "--server.address", "0.0.0.0", "--server.headless", "true",
                  last=True)


def verify():
    """Check the two installed releases; 1 if either is wrong."""
    print("\n  Stage 1 installs a published AsteroidCatalog release and Stage 2 a\n"
          "  published price release, so what is checked is each seam: the release\n"
          "  behind the pin, over the network, and the table on disk.  Neither\n"
          "  writes anything.  Stage 3's and Stage 4's seams are held at import:\n"
          "  the pinned tag or nothing.\n")
    bad = [python("verify_stage1.py"), python("verify_stage2.py")]
    print("\n  Whether a change moved a number is checked where the model is:\n"
          "  verify.py in https://github.com/loggger101/spacemission")
    return int(any(bad))


def do(action, args, scripted):
    """Carry out one choice; its exit code, or None if there is no such choice."""
    if action in RUNS:
        where = destination(args, scripted)
        if where is None:
            return 2
        if action == "full":
            print(FULL)
        return python("run_pipeline.py", *RUNS[action], "--destination", where,
                      *(["--yes"] if scripted else []), last=scripted)
    if action == "ui":
        return dashboard(args)
    if action == "verify":
        return verify()
    if action == "campaign":
        print("  Full measured runs start from the spaceruns repository, which finds\n"
              "  this checkout beside it:  https://github.com/loggger101/spaceruns")
        return 1
    if action == "inputs":
        return python("run_pipeline.py", "--stages", "4", "--check-inputs", last=scripted)
    if action == "platform":
        return python("platform_check.py", *args, last=scripted)
    if action == "help":
        return python("run_pipeline.py", "--help", last=scripted)
    return None


def show():
    """Print the menu."""
    print("\n  " + "=" * 72 + "\n    ASTEROID MINING PROFITABILITY PIPELINE\n  " + "=" * 72)
    for i, (word, name, what) in enumerate(MENU, 1):
        first, *more = what.split("\n")
        print("  [%2d]  %-18s %-9s %s" % (i, name, word, first))
        for line in more:
            print(" " * 37 + line)
    print("  [ Q]  Quit\n\n"
          "  Quick, re-run and standard override the defaults so a run finishes in\n"
          "  reasonable time; every run prints each setting it changed.\n"
          "  Or skip the menu:  %s quick leo\n" % ME)


def interactive():
    """The menu, until somebody quits or nobody is there."""
    wrong = 0
    while wrong < 5:                    # finite, whatever is feeding stdin
        show()
        pick = ask("Choose")
        if pick is None:
            return 1
        if pick in ("q", "quit"):
            return 0
        if pick.isdigit() and 1 <= int(pick) <= len(MENU):
            pick = MENU[int(pick) - 1][0]
        code = do(pick, [], False)
        if code is None:
            wrong += 1
            print("  '%s' is not one of the options." % pick)
        elif pick == "ui" and code == 0:
            return 0                    # it has a window of its own
        else:
            ask("Enter goes back to the menu")
    print("  Giving up after five.  `%s help` lists the flags." % ME)
    return 1


def main(argv):
    """One choice from the command line, or the menu; the exit code."""
    if not argv or argv[0] == "menu":
        return interactive()
    action = "help" if argv[0] in ("--help", "-h") else argv[0].lower()
    code = do(action, argv[1:], True)
    if code is None:
        print("  '%s' is not one of the options.  Try one of:\n    %s\n"
              "  or run this with no arguments for the menu."
              % (argv[0], "  ".join(word for word, _, _ in MENU)))
        return 2
    return code


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except KeyboardInterrupt:
        sys.exit(130)
