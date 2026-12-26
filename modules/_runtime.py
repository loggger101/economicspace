# -*- coding: utf-8 -*-
"""What every stage module needs before its own code runs, held once.

    console encoding     UTF-8 on stdout and stderr, before anything prints
    worker quiet mode    a spawned Stage 4 worker's stdout goes to devnull
    DEFAULT_OUTPUT_DIR   where every stage reads and writes unless told not to
    install()            pip-installs what a module is missing, and holds a
                         git-pinned package to its tag
    install_engine()     Stage 4's Rust, where there is a ready-made file of it
                         for this system; a run needs none
    decimals_problem()   whether this pandas reads a CSV's decimals as the one
                         behind the recorded numbers did
    confirm_overwrite()  what a fetching stage asks before it overwrites the
                         only copy of its inputs
    source_commit()      the git commit (and whether the tree is dirty) a
                         result was produced from

The first three happen when this file is imported, which each module does
before anything else.  install() is CALLED, never run at import: calc imports
this file too, and so does every spawned Stage 4 worker, and neither may touch
spacecost.

A module imports it as `modules._runtime` in package mode and as `_runtime`
when it runs as a script (`python modules/calc.py` puts `modules/` on
sys.path).  Standard library only, since it runs before anything is installed.
"""

import importlib
import importlib.metadata as metadata
import json
import os
import re
import subprocess
import sys
import sysconfig

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# -----------------------------------------------------------------------------
# CONSOLE ENCODING
# -----------------------------------------------------------------------------
# Windows consoles default to cp1252.  Every print in the four modules is
# ASCII, so this is for what the source does not control: tqdm's bars, a
# traceback quoting a non-ASCII path, data reaching stdout.  Before the first
# print().

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

# -----------------------------------------------------------------------------
# SPAWNED-WORKER QUIET MODE
# -----------------------------------------------------------------------------
# Stage 4 evaluates asteroids across a process pool, and Windows has no fork.
# A worker imports spacemission.calc and nothing here, except under a caller
# started with `python -m`: spawn then imports that module again in every
# worker, and with it these stages, whose banners would be interleaved into the
# run log the UI parses.  Stage 4's parent sets ASTEROID_PIPELINE_WORKER before
# creating the pool; children inherit it.  Must run before a stage's install
# block prints, which is why it is here: each imports this file first.
#
# Flipped to "silenced" rather than cleared, so that a second copy of this
# file in one process (imported once as `modules._runtime` and once as
# `_runtime`) is a no-op instead of leaking a second handle.
#
# stderr is deliberately left alone: a worker that dies should still say so.

if os.environ.get("ASTEROID_PIPELINE_WORKER") == "1":
    os.environ["ASTEROID_PIPELINE_WORKER"] = "silenced"
    sys.stdout = open(os.devnull, "w", encoding="utf-8")

# -----------------------------------------------------------------------------
# DEFAULT OUTPUT LOCATION
# -----------------------------------------------------------------------------
# ./asteroid_pipeline under the working directory, or wherever
# ASTEROID_PIPELINE_OUTPUT_DIR says.  Read once, when this file is first
# imported: a caller pointing the stages elsewhere sets the variable before
# importing any of them.

DEFAULT_OUTPUT_DIR = (os.environ.get("ASTEROID_PIPELINE_OUTPUT_DIR")
                      or os.path.join(os.getcwd(), "asteroid_pipeline"))

# -----------------------------------------------------------------------------
# INSTALLATION
# -----------------------------------------------------------------------------
# spacecost, spacevalue and spacemission are not on PyPI, so they install from
# TAGGED git refs, and a bare name in an install list would resolve to nothing.  This
# maps import name to pip argument for every such package.  IF ONE IS EVER
# PUBLISHED, replace its URL with a pinned version ("spacecost==0.1.0").  Each
# tag is typed in several places in this repo; verify_docs check 7 finds and
# holds them all.
PIP_SPEC = {
    "spacecost": "git+https://github.com/loggger101/spacecost@v0.24.0",
    "spacevalue": "git+https://github.com/loggger101/spacevalue@v0.11.0",
    "spacemission": "git+https://github.com/loggger101/spacemission@v0.4.1",
}

# samebytes, the toolkit behind tree_check.py, platform_check.py and
# verify_docs.py, is the opposite arrangement on purpose: typed ONCE, as the
# one `samebytes @ git+...@vX.Y.Z` line in requirements-verify.txt, and read
# from there.  Only the harnesses and the dashboard's ui_meta.py, whose config
# help is samebytes' `source.field_docs`, install it
# (`install(["samebytes"])`), never a stage module, so it is no part of
# requirements.txt or of check 7's typed copies; check 7 holds it to that one
# line instead.  No file, or no single such line, means it is not pinned here,
# and the harness says so.
#
# spaceview, the dashboard's Results page, is arranged the same way, on its line
# in requirements-ui.txt: ui.py alone installs it, since it brings Streamlit.
_READ_PINS = {
    "samebytes": os.path.join(_ROOT, "requirements-verify.txt"),
    "spaceview": os.path.join(_ROOT, "requirements-ui.txt"),
}


def _read_pin(path, pkg):
    """The `git+...@vX.Y.Z` spec on `pkg`'s one requirement line in `path`, or None."""
    try:
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
    except OSError:
        return None
    found = []
    for line in lines:
        name, sep, spec = line.partition("@")
        spec = spec.strip()
        if (sep and name.strip() == pkg and spec.startswith("git+")
                and spec.rsplit("@", 1)[-1].startswith("v")):
            found.append(spec)
    return found[0] if len(found) == 1 else None


for _pkg, _path in _READ_PINS.items():
    _spec = _read_pin(_path, _pkg)
    if _spec:
        PIP_SPEC[_pkg] = _spec


def _requirement(pkg):
    """What pip is asked for: `pkg`'s own line in requirements.txt, limit and all.

    The bare name when the file or the line is not there.
    """
    try:
        with open(os.path.join(_ROOT, "requirements.txt"), encoding="utf-8") as fh:
            lines = [line.strip() for line in fh]
    except OSError:
        return pkg
    found = [line for line in lines
             if re.match(re.escape(pkg) + r"\s*(?:[<>=!~]|$)", line)]
    return found[0] if len(found) == 1 else pkg


# Three decimals out of Stage 3's tables, and the floats the pandas behind
# every recorded number makes of them.  Each is off the nearest double, by one
# to four units in the last place; pandas 3.1 reads them correctly rounded, and
# with them the tables Stage 4 runs on.  Asked of the parser, not of its
# version number.
_MEASURED_DECIMALS = {
    "3138.1279999999997": "0x1.8844189374bc7p+11",
    "0.06887755102040816": "0x1.1a1f58d0fac64p-4",
    "0.022500000000000003": "0x1.70a3d70a3d70ap-6",
}


def _over_the_limit(version, asked):
    """Whether `version` is at or past the `<X.Y` in a requirement."""
    limit = re.search(r"<(\d+)\.(\d+)", asked)
    return bool(limit) and (tuple(map(int, re.findall(r"\d+", version)[:2]))
                            >= tuple(map(int, limit.groups())))


def decimals_problem():
    """Why this pandas cannot reproduce a recorded hash, or None if it can."""
    import io

    import pandas as pd
    text = "x\n" + "\n".join(_MEASURED_DECIMALS) + "\n"
    read = [float(x).hex() for x in pd.read_csv(io.StringIO(text))["x"]]
    if read == list(_MEASURED_DECIMALS.values()):
        return None
    said = (f"pandas {pd.__version__} reads the decimals in a CSV unlike the\n"
            f"  one the recorded numbers were measured on.  A run is valid, but\n"
            f"  its last digits move and no recorded hash is reproduced.")
    asked = _requirement("pandas")
    if _over_the_limit(pd.__version__, asked):
        return f"{said}  To match:\n      pip install \"{asked}\""
    return (f"{said}  It is a\n  version that should match, so this machine's build of it differs\n"
            f"  (an arm64 Mac's does): compare values with a tolerance, not hashes.")


_decimals_said = False


def _say_decimals_problem():
    """Print `decimals_problem()` once a process, however many stages load."""
    global _decimals_said
    if not _decimals_said:
        _decimals_said = True
        problem = decimals_problem()
        if problem:
            print(f"WARNING  {problem}")


def _pinned_pkg_version(name):
    """The version of `name` as it imports, falling back to pip's metadata."""
    found = getattr(__import__(name), "__version__", None)
    if found is None:
        try:
            found = metadata.version(name)
        except metadata.PackageNotFoundError:
            pass
    return found


def _pinned_pkg_origin(name, tag):
    """Why the `name` that imports is not what pip installed from `tag`, or None.

    pip's own record of the install (PEP 610 `direct_url.json`) says which
    revision was ASKED FOR; it describes the INSTALLED copy, so the copy that
    actually imports is held to it too, or a checkout earlier on sys.path at
    the right version would pass on the installed copy's record.  The answer
    is "editable" (somebody's checkout), "shadowed" (another copy imports),
    "untracked" (no VCS record: a local path, a wheel, one day PyPI),
    "revision" (installed from another ref), or None.
    """
    try:
        dist = metadata.distribution(name)
    except metadata.PackageNotFoundError:
        return "untracked"
    info = json.loads(dist.read_text("direct_url.json") or "{}")
    if info.get("dir_info", {}).get("editable"):
        return "editable"
    root = os.path.normcase(os.path.realpath(str(dist.locate_file(""))))
    here = os.path.normcase(os.path.realpath(__import__(name).__file__))
    try:
        if os.path.commonpath([root, here]) != root:
            return "shadowed"
    except ValueError:                  # another drive
        return "shadowed"
    vcs = info.get("vcs_info")
    if not vcs:
        return "untracked"
    if vcs.get("requested_revision") != tag:
        return "revision"
    return None


def install(required):
    """pip-install whichever of `required` (import names) will not import.

    Each module passes its own `_REQUIRED_PKGS`, which verify_docs check 7
    holds to requirements.txt.  A package in PIP_SPEC is also held to its tag,
    but only for a module that lists it.
    """
    missing = []
    for pkg in required:
        try:
            __import__(pkg)
        except ImportError:
            missing.append(PIP_SPEC.get(pkg) or _requirement(pkg))

    # A PINNED package that imports at the WRONG TAG is as broken as a missing
    # one, and fails later and less legibly: an interpreter holding spacecost
    # 0.1.1 dies inside Stage 2 with "module 'spacecost' has no attribute
    # 'LEO_LAUNCH_USD_PER_KG'", which names neither the package nor the pin.
    # So a git-pinned package is held to its tag here: the version off the
    # module that IMPORTS, and the revision off pip's record of the install
    # (`_pinned_pkg_origin`), since `__version__` moves only on a release and a
    # checkout two commits past the tag reports the tag's version.  An install
    # from another tag or revision is replaced IN PLACE with --no-deps, because
    # a plain reinstall once dragged numpy and pandas off the measured host
    # (CLAUDE.md, "--no-deps when repinning spacecost").  Anything pip did not
    # install from a git ref -- an editable checkout, a shadowing copy, a local
    # path -- is refused rather than overwritten, at any version: test an
    # unreleased spacecost by tagging it.  The probe above has already imported
    # the stale copy, so it is evicted from sys.modules before anything below
    # imports it for real.
    for pkg, spec in PIP_SPEC.items():
        if pkg not in required or spec in missing:
            continue
        tag = spec.rsplit("@", 1)[-1]
        want = tag.lstrip("v")
        have = _pinned_pkg_version(pkg)
        why = _pinned_pkg_origin(pkg, tag)
        if have == want and why is None:
            continue
        fix = [sys.executable, "-m", "pip", "install", "--force-reinstall",
               "--no-deps", spec]
        if why == "editable":
            raise RuntimeError(
                f"{pkg} {have} is an editable install, and this file pins "
                f"{tag}.  Replace it with:  " + " ".join(fix))
        if why == "shadowed":
            raise RuntimeError(
                f"{pkg} imports from {__import__(pkg).__file__}, not from the "
                f"copy pip installed, and this file pins {tag}.  Take that "
                f"copy off sys.path.")
        if why == "untracked":
            raise RuntimeError(
                f"{pkg} {have} carries no record of being installed from a git "
                f"ref, and this file pins {tag}.  Replace it with:  "
                + " ".join(fix))
        print(f"PKG  {pkg} {have} is installed and this file pins {tag}; "
              f"reinstalling with --no-deps ...")
        try:
            subprocess.check_call(fix[:4] + ["-q"] + fix[4:])
        except (OSError, subprocess.CalledProcessError) as err:
            raise RuntimeError(
                f"{pkg} {have} is installed, this file pins {want}, and the "
                f"reinstall failed.  Run:  " + " ".join(fix)) from err
        for name in [n for n in sys.modules
                     if n == pkg or n.startswith(pkg + ".")]:
            del sys.modules[name]
        importlib.invalidate_caches()
        have = _pinned_pkg_version(pkg)
        if have != want or _pinned_pkg_origin(pkg, tag) is not None:
            raise RuntimeError(
                f"{pkg} still imports as {have} after reinstalling {tag}; "
                f"another copy shadows it on sys.path.")
        print(f"OK  {pkg} {want} installed")

    if missing:
        print(f"PKG  Installing: {missing} ...")
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-q"] + missing
        )
        print("OK  Install complete")
    else:
        print("OK  All packages present")
    if "pandas" in required:
        _say_decimals_problem()


# -----------------------------------------------------------------------------
# THE RUST ENGINE
# -----------------------------------------------------------------------------
# Stage 4 gives the same numbers without `es_core`, many times slower, so this
# is the one package nothing here insists on.  It is fetched all the same: a
# spacemission uses the engine of its own release and no other, so without this
# every repin would leave a machine on the slow path until somebody read why.
# requirements-rust.txt has a line for each system there is a ready-made file
# for, and a file's name says which system that is.

_ENGINE_FILE = re.compile(
    r"^es_core @ (https://\S+/es_core-([^-/]+)-cp\d+-abi3-(?:many)?(win|linux)_"
    r"(?:\d+_\d+_)?(\w+)\.whl#sha256=[0-9a-f]{64}) ;", re.M)


def _engine_file():
    """(address, version) of the engine that is ready made for this system, or None."""
    try:
        with open(os.path.join(_ROOT, "requirements-rust.txt"), encoding="utf-8") as fh:
            files = _ENGINE_FILE.findall(fh.read())
    except OSError:
        return None
    here = tuple(sysconfig.get_platform().split("-", 1))
    return next((found[:2] for found in files if found[2:] == here), None)


def install_engine():
    """Install the pinned spacemission's own engine, if there is a file for this system.

    Never fatal.  A worker has nothing to fetch: its parent has been here.
    """
    found = _engine_file()
    if (found is None or os.environ.get("ECONOMICSPACE_RUST", "").strip() == "0"
            or os.environ.get("ASTEROID_PIPELINE_WORKER")):
        return
    address, want = found
    try:
        if metadata.version("es_core") == want:
            return
    except metadata.PackageNotFoundError:
        pass
    print(f"PKG  Installing Stage 4's Rust engine, es_core {want} ...")
    try:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-q", "--no-deps",
             "--force-reinstall", "--retries", "1", "--timeout", "15", address])
    except (OSError, subprocess.CalledProcessError):
        print("WARNING  It could not be installed, so Stage 4 runs in Python: the same\n"
              "  numbers, many times slower.  To try by hand:\n"
              "      pip install -r requirements-rust.txt")
        return
    importlib.invalidate_caches()
    print(f"OK  es_core {want} installed")


# -----------------------------------------------------------------------------
# OVERWRITE GUARD
# -----------------------------------------------------------------------------
# Stages 1-3 write over the inputs every Stage 4 baseline and every
# committed measurement was taken against.  Since master v1.59.0 each builds
# from a pin and gives the same bytes back, but a different destination or a
# moved pin does not, and before the pins there was no undo at all.  `run_pipeline.py` has
# asked before doing that since 2026-08-23; running a stage module directly
# went nowhere near that guard, which is the hole somebody fell into on
# 2026-09-17 while smoke-testing an import, re-fetching three live propellant
# prices over the campaign's frozen tables.  Stages 1-3 each call this from
# their `__main__` block before building; verify_docs check 15 holds that.

def confirm_overwrite(paths, what):
    """True when it is safe to overwrite `paths`; ask the user if it is not.

    Refuses on EOF rather than hanging, because stdin here may be a
    scheduled task's dead handle -- the `set /p` trap in `run.bat`, which
    waits forever instead of failing.  `--yes` skips the question, which is
    what a scripted caller passes.
    """
    existing = [p for p in paths if os.path.exists(p)]
    if not existing or "--yes" in sys.argv:
        return True
    print("")
    print("  " + "=" * 71)
    print("  THIS OVERWRITES WHAT IS ON DISK")
    print("  " + "=" * 71)
    print("  %s" % what)
    for p in existing[:8]:
        print("    %s" % p)
    if len(existing) > 8:
        print("    ... and %d more" % (len(existing) - 8))
    print("")
    print("  Any baseline or archived measurement taken against")
    print("  what is there now stops reproducing if the result differs, and")
    print("  that looks exactly like a code regression.")
    print("")
    try:
        return input("  Type 'yes' to overwrite: ").strip().lower() == "yes"
    except (EOFError, KeyboardInterrupt):
        print("")
        print("  No console to confirm on (stdin is not a terminal).")
        print("  Pass --yes if overwriting them is what you meant.")
        return False


# -----------------------------------------------------------------------------
# SOURCE COMMIT
# -----------------------------------------------------------------------------
# CITATIONS.md section 8 names the git commit, beside `pipeline_version` and
# `catalog_date`, as what makes a quoted result reproducible (General_Research
# rc-777).  Stage 4 writes it into its manifest and the UI into its run
# manifest; neither touches a number.

def source_commit():
    """{"commit", "dirty"} for this checkout, or None values outside git.

    `dirty` is True when tracked files differ from the commit, since a result
    from uncommitted code is not reproduced by checking the commit out.
    """
    def git(*args):
        """One git command in this checkout; its stdout, stripped."""
        return subprocess.run(["git", "-C", _ROOT] + list(args),
                              capture_output=True, text=True, timeout=20,
                              check=True).stdout.strip()

    try:
        commit = git("rev-parse", "HEAD")
        dirty = bool(git("status", "--porcelain", "--untracked-files=no"))
    except (OSError, subprocess.SubprocessError):
        return {"commit": None, "dirty": None,
                "note": "unavailable: not a git checkout, or git not found"}
    return {"commit": commit, "dirty": dirty}
