#!/usr/bin/env bash
# ---------------------------------------------------------------------------
#  Linux / macOS launcher.  It finds a Python and hands over to menu.py, as
#  run.bat does, so `run.sh quick leo` does what `run.bat quick leo` does.
#  With no argument it shows the menu, which lists every option.
#
#  What is here and not there is `setup`, which builds the environment, since
#  Linux has no launcher that finds an interpreter for you.
# ---------------------------------------------------------------------------
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$HERE"

# Parity with run.bat, and belt and braces rather than the fix.  The fix is
# that every print in the four modules is ASCII; this covers tqdm, exception
# text and any data value that reaches stdout under a POSIX locale that picked
# ASCII.  It cannot move an output byte: the only bare open() in the modules is
# binary, and every CSV is written by to_csv, which is UTF-8 regardless.
export PYTHONUTF8=1

# ---------------------------------------------------------------------------
#  Interpreter.  A local .venv wins if it exists, because that is what `setup`
#  builds and it is the only way to pin the versions the numbers were measured
#  on.  `python` is checked last: on some distributions it is Python 2, and on
#  Windows it is the Microsoft Store alias, which is why run.bat uses `py`.
# ---------------------------------------------------------------------------
if [ -x "$HERE/.venv/bin/python" ]; then
  PY="$HERE/.venv/bin/python"
elif command -v python3 >/dev/null 2>&1; then
  PY="$(command -v python3)"
elif command -v python >/dev/null 2>&1; then
  PY="$(command -v python)"
else
  echo "  No python3 on PATH.  Try:  sudo apt install python3 python3-venv" >&2
  exit 127
fi

# ---------------------------------------------------------------------------
#  Setup.  The PINNED set is the default, because the reason to stand this up
#  on a second host is to reproduce a number, and numpy picks SIMD kernels per
#  RELEASE as well as per architecture: a minor upgrade is exactly the kind of
#  thing that moves a float in the last bit, and every release in versions.md
#  is argued from bit-identity.
#
#  It falls back to the loose set rather than failing, because a pinned wheel
#  that does not exist for aarch64 has to be BUILT, and that can fail for
#  reasons having nothing to do with this repo.  A working loose install is
#  worth more than a broken pinned one; what matters is that the difference is
#  said out loud rather than found later in a hash mismatch, and
#  "./run.sh platform" is what turns it into a measurement.
# ---------------------------------------------------------------------------
cmd_setup() {
  echo "  Creating .venv with $PY"
  "$PY" -m venv .venv || {
    echo "  venv failed.  Try:  sudo apt install python3-venv" >&2; exit 1; }
  local vpy="$HERE/.venv/bin/python"
  "$vpy" -m pip install --upgrade pip || {
    echo "  pip could not update itself; continuing with the venv's own." >&2; }

  if [ "${1:-}" = "--loose" ]; then
    echo "  Installing the LOOSE set (--loose): the latest of everything."
    "$vpy" -m pip install -r requirements.txt -r requirements-ui.txt || {
      echo "  install failed." >&2; exit 1; }
  else
    echo "  Installing the PINNED set: what every committed number was"
    echo "  measured on.  Pass --loose for the latest of everything instead."
    # --only-binary is what makes the fallback FAST rather than a 40-minute
    # source build of pyarrow that then fails anyway.  It is also the honest
    # reading of what the pinned set is for: a locally compiled extension is
    # not the artefact the numbers were measured against, so if the wheel is
    # not there, the pin has already failed and the loose set is the answer.
    # The git-pinned packages are NOT in the lock file and cannot be: each is
    # a tagged git URL, which --only-binary refuses by construction. So the
    # lock install alone produces a venv without `spacecost`, `spacevalue` and
    # `spacemission`, where Stages 2, 3 and 4 all fail, and the only reason that has never been
    # seen is that the modules auto-install whatever is missing at import --
    # a git fetch, at run time, inside the environment whose whole purpose is
    # to be the one the numbers were measured on. They are installed here
    # instead, from the lines requirements.txt already carries.
    #
    # ⚠️  EVERY DIRECT REFERENCE IS TAKEN, NOT A NAMED ONE. requirements.txt
    # has carried two and carries three today; while Stage 1 built its own
    # catalog from a git-pinned package, a named grep installed one of the two. A PEP 508 direct reference is
    # `name @ url`, so the form is the test.
    if "$vpy" -m pip install --only-binary=:all: -r requirements-lock.txt; then
      specs=$(grep -hE '^[A-Za-z0-9._-]+[[:space:]]*@[[:space:]]*[a-z+]+:' \
              requirements.txt || true)
      if [ -n "$specs" ]; then
        # One pip call per line: the names carry no version specifiers, so
        # there is nothing to resolve between them, and a failure then names
        # the package that failed rather than the whole set.
        echo "$specs" | while IFS= read -r spec; do
          [ -n "$spec" ] || continue
          "$vpy" -m pip install "$spec" || {
            echo "  ${spec%%[[:space:]]*} did not install; the stage that" >&2
            echo "  needs it will not run." >&2; exit 1; }
        done || exit 1
      else
        echo "  WARNING: no git-pinned lines in requirements.txt." >&2
      fi
    else
      echo
      echo
      echo "  The pinned install failed, most likely a wheel that does not" >&2
      echo "  exist for this architecture and could not be built.  Falling" >&2
      echo "  back to the loose set." >&2
      echo
      "$vpy" -m pip install -r requirements.txt -r requirements-ui.txt || {
        echo "  the loose install failed too." >&2; exit 1; }
      echo
      echo "  NOTE: this environment is NOT the one the numbers were measured"
      echo "  on.  ./run.sh platform says whether it still reproduces them."
    fi
  fi
  # Stage 4's Rust engine, where there is a ready-made file for this machine.
  # The first run would fetch it; and it never stops a setup, as it stops no run.
  "$vpy" -c 'from modules import _runtime; _runtime.install_engine()'
  echo
  echo "  Done.  Two checks before anything long, in this order:"
  echo "      ./run.sh platform      can this host reproduce the arithmetic"
  echo "      ./run.sh inputs        are the CSVs Stage 4 reads even here"
}

if [ "${1:-}" = "setup" ]; then
  shift
  cmd_setup "$@"
else
  # The menu, and everything a choice starts.  run.bat hands over to it too.
  exec "$PY" menu.py "$@"
fi
