# -*- coding: utf-8 -*-
"""calc, Module 4 of the Asteroid Profitability Pipeline.

THE MODEL IS NOT IN THIS FILE ANY MORE.  The mission search and the cost
cascade are `spacemission`, an independent package, and this module is the
adapter that connects it to this pipeline:

    https://github.com/loggger101/spacemission

Its MODEL.md says what the model does, charges for and declines; its CLAUDE.md
how to change it.  A change to the model is a release there and then one pin
here, as it is for Stages 1, 2 and 3.

THIS NAME IS THE PACKAGE'S MODULE, NOT A COPY OF IT.  The last line puts
`spacemission.calc` in this file's place in sys.modules, so `modules.calc`,
`master.CALC_CONFIG` and what the engine reads are one object.  A harness that
sets a switch here, and the dashboard that writes a config field here, change
the thing that runs.  Names imported into this file would be a second set that
nothing reads.

WHAT THIS FILE STILL OWNS:

    the folder          both sides work out ./asteroid_pipeline for themselves,
                        and a run where they differ would price one catalog and
                        write beside another, so it does not start
    who wrote what      the engine warns when a table on disk was written by
                        another build of the stage that owns it; it asks here
                        for Stages 1 to 3, which it does not import
    the commit          the manifest beside a result names this checkout's, and
                        the engine's own beside it

A spawned worker imports `spacemission.calc` and never this file, nor any
other stage.
"""

try:
    from . import _runtime
except ImportError:                 # run as a script: modules/ is on sys.path
    import _runtime

_REQUIRED_PKGS = ["pandas", "numpy", "spacemission"]
_runtime.install(_REQUIRED_PKGS)
_runtime.install_engine()

import sys                                                         # noqa: E402

import spacemission.calc as _engine                                # noqa: E402
from spacemission import _runtime as _engine_runtime               # noqa: E402

if _engine_runtime.DEFAULT_OUTPUT_DIR != _runtime.DEFAULT_OUTPUT_DIR:
    raise RuntimeError(
        "Stage 4 would work in %s and Stages 1 to 3 in %s.  The working "
        "directory or ASTEROID_PIPELINE_OUTPUT_DIR changed between two "
        "imports: set it before importing any stage."
        % (_engine_runtime.DEFAULT_OUTPUT_DIR, _runtime.DEFAULT_OUTPUT_DIR))

_engine_runtime.register(lambda stage: sys.modules.get("modules." + stage),
                         _runtime.source_commit)

if __name__ == "__main__":
    _engine.preview(_engine.CONFIG)
else:
    sys.modules[__name__] = _engine
