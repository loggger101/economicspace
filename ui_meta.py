# -*- coding: utf-8 -*-
"""Config introspection and curation for the pipeline UI.

Deliberately NOT in `modules/`, which holds the four stage modules and nothing
else. The UI is a *consumer* of `master.py`, not a part of it, so it lives at
the repo root alongside `master.py`.

Two jobs:

1.  **Introspect.** Walk the four config dataclasses and emit a widget spec per
    field, so a field added to `CalcConfig` tomorrow shows up in the UI without
    anyone remembering to list it here.

2.  **Curate.** Decide what belongs on the front page, what is a path rather
    than a dial, and which fields have a fixed set of legal values.  For Stage 4
    that is spacemission's own list (`spacemission.dials`), beside the settings
    it describes; what is written here is the other three stages'.

The help text shown in the UI is scraped straight out of the module sources,
by samebytes' `source.field_docs` (the rule lived here until samebytes v0.5.0).
Those comment blocks are the real documentation for this model. The repo's
whole premise is that a number without its reasoning attached gets "fixed" by
the next person, so the UI surfaces them rather than paraphrasing.
"""

from __future__ import annotations

import contextlib
import dataclasses
import functools
import importlib.util
import io
import os
import sys
from typing import Any, Dict, List, Optional, Tuple

_HERE = os.path.dirname(os.path.abspath(__file__))

# This file reads three pinned packages before ui.py has imported `master`,
# whose modules install their pins: the comment scraper is samebytes'
# `source.field_docs`, and the comments of Stages 3 and 4 are in spacecost and
# spacemission.  So it asks `_runtime.install` for them itself, or a checkout
# that has just been updated would stop here.  install() says "OK  All packages
# present" when there is nothing to do; only what it says otherwise is passed on.
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
from modules import _runtime  # noqa: E402



@functools.lru_cache(maxsize=None)
def have_installed(*packages: str) -> None:
    """`_runtime.install`, once a process: Streamlit runs ui.py again at every click."""
    said = io.StringIO()
    with contextlib.redirect_stdout(said):
        _runtime.install(list(packages))
    if said.getvalue().replace("OK  All packages present\n", ""):
        print(said.getvalue(), end="")


have_installed("samebytes", "spacecost", "spacemission")

from samebytes.source import field_docs  # noqa: E402
from spacemission import dials as _stage_4  # noqa: E402

# The sources each config's comments are scraped from, base class first: a
# later source's help replaces an earlier one's for the fields it redefines.
# Stage 3's config is spacecost's `SpacecostConfig` with two defaults
# overridden here, so its help is the package's, read from wherever the package
# is installed (`find_spec` imports `spacecost`, never master).  Stage 4's is
# spacemission's, read the same way; that import is the package alone, not the
# model.
CONFIG_SOURCES: Dict[str, List[Tuple[str, str]]] = {
    "catalog":   [(os.path.join(_HERE, "modules", "catalog.py"),       "CatalogConfig")],
    "mineral":   [(os.path.join(_HERE, "modules", "mineral_value.py"), "MineralValueConfig")],
    "transport": [(importlib.util.find_spec("spacecost.config").origin, "SpacecostConfig"),
                  (os.path.join(_HERE, "modules", "transportation.py"), "TransportConfig")],
    "calc":      [(importlib.util.find_spec("spacemission.settings").origin, "CalcConfig")],
}

SECTION_LABELS: Dict[str, str] = {
    "catalog":   "Stage 1 · Catalog",
    "mineral":   "Stage 2 · Mineral value",
    "transport": "Stage 3 · Transportation",
    "calc":      "Stage 4 · Profitability",
}


# ─────────────────────────────────────────────────────────────────────────────
# FIELDS THE UI TREATS SPECIALLY
# ─────────────────────────────────────────────────────────────────────────────

# Paths and filenames. Real settings, but plumbing rather than model
# assumptions, so they get their own collapsed section instead of sitting among
# the dials. `output_dir` is excluded from even that: MasterConfig.apply()
# overwrites every sub-config's copy from the master, so editing one here would
# be silently discarded.
PATH_FIELDS = {
    "output_dir", "subdir",
    "catalog_filename", "composition_filename", "rejected_filename",
    "release_base_url", "manifest_filename", "taxonomy_filename",
} | set(_stage_4.PATHS)

# Shown read-only. `pipeline_version` is the stamp that tells you which code
# produced a CSV. CLAUDE.md is explicit that it must be bumped in the source
# when output changes, so letting the UI edit it would defeat the entire point.
READONLY_FIELDS = {"pipeline_version"}

# Never rendered as an ordinary widget anywhere.
#
# `delivery_destination` exists on BOTH the mineral and calc configs and the two
# must agree: Stage 2 decides what a kilogram sells for, Stage 4 decides the
# architecture that puts it there. Rendering two independent widgets is exactly
# the mismatch `destination_check()` exists to catch, so the UI renders one
# control and writes it through `MASTER_CONFIG.delivery_destination`, which sets
# both.
SUPPRESSED_FIELDS = {"delivery_destination"}

# Hidden in one section only.  Stage 3's ISRU and contingency dials are read
# by spacecost's `mission_cost_breakdown` alone, which nothing here calls, so a
# build writes the same bytes whatever they are set to; shown, they would sit
# beside calc's dials of the same names, which ARE read.  By section, because
# calc's `contingency_fraction` and `isru_processing_usd_per_kg` stay.
SUPPRESSED_BY_SECTION: Dict[str, set] = {
    "transport": {"isru_return_propellant", "isru_processing_usd_per_kg",
                  "contingency_fraction"},
}

# Secrets get a password-style input.  None today: the one there was,
# metals.dev's key, left with Stage 2's pricing for spacevalue.
SECRET_FIELDS: set = set()

# Fixed value sets, which only Stage 4 has. `None` means "resolve at runtime
# from the loaded module": ui.py passes those in.
CHOICES: Dict[str, Optional[List[str]]] = _stage_4.CHOICES

# Explicit numeric bounds where the default heuristic would get them wrong.
# (min, max, step).
BOUNDS: Dict[str, Tuple[float, float, float]] = dict(
    _stage_4.BOUNDS,
    request_timeout=(10, 900, 10),
    preview_rows=(1, 200, 1),
    top_n_spectral_types=(1, 100, 1),
)

# ─────────────────────────────────────────────────────────────────────────────
# THE CURATED FRONT PAGE
# ─────────────────────────────────────────────────────────────────────────────
# Ordered groups of (config_key, field_name). Everything here is a shortcut to
# the dials that actually move results, not a separate set of settings. Each of
# these renders as the live control on the Common tab and as a read-only mirror
# on its module tab.
#
# Stage 4's groups are its own, in its own order.  Around them go the three that
# belong to the pipeline: where the material is sold, which catalog, and which
# prices.

_DESTINATION = (
    "Destination",
    "Where the material is sold. Sets Stage 2 pricing and Stage 4 "
    "architecture together; they are meaningless apart.",
    [("__master__", "delivery_destination")],
)

_CATALOG = (
    "Catalog",
    "Which asteroids exist at all. Stage 1 does not build the catalog; it "
    "installs one published, frozen build of it, named by a release tag, "
    "so every host runs on the same bodies. Changing the tag replaces the "
    "catalog every stage reads and moves every result. About 90% of its "
    "diameters are derived from absolute magnitude H and an ASSUMED "
    "albedo, not measured, and mass scales as albedo^-1.5, so those rows "
    "are much softer than their diameters look; `diameter_source` tags "
    "every one.",
    [("catalog", "catalog_release")],
)

_DATA_SOURCES = (
    "Data sources",
    "Which recorded prices the run uses. Stage 2 installs a published "
    "spacevalue price release and Stage 3 prices fuel from a recorded "
    "spacecost quote snapshot, so both give the same tables on every run. "
    "Changing either is a repin that moves every number downstream. The "
    "catalog's own sources are chosen when a catalog release is built, "
    "not here.",
    [("mineral", "price_release"), ("transport", "quote_snapshot")],
)

_run_size, *_the_model = [(title, blurb, [("calc", name) for name in names])
                          for title, blurb, names in _stage_4.GROUPS]

CURATED_GROUPS: List[Tuple[str, str, List[Tuple[str, str]]]] = [
    _DESTINATION, _run_size, _CATALOG, *_the_model, _DATA_SOURCES]

CURATED_KEYS = {
    f"{section}::{name}"
    for _, _, fields in CURATED_GROUPS
    for section, name in fields
}


# ─────────────────────────────────────────────────────────────────────────────
# COMMENT SCRAPING
# ─────────────────────────────────────────────────────────────────────────────

# The rule (the block directly above a field, to the first blank line, banner or
# bare rule, plus a trailing comment on its own line; the titled banner above
# it is its section) is samebytes' `source.field_docs`, moved there verbatim in
# samebytes v0.5.0 so that spacecost, spacevalue and AsteroidCatalog test their
# own configs' help by the rule this dashboard renders, through
# `source.missing_help`.  spacecost's tests had kept a hand-written copy, and it
# had drifted.  The traps behind each part of the rule are documented there.
#
# `scrape_field_docs` stays the name this file, verify_docs.py check 8 and
# the spacesheet repository read it by.
scrape_field_docs = field_docs


# ─────────────────────────────────────────────────────────────────────────────
# WIDGET SPECS
# ─────────────────────────────────────────────────────────────────────────────

@dataclasses.dataclass
class FieldSpec:
    """Everything ui.py needs to render one config field."""
    section_key: str                 # "calc"
    name: str                        # "use_beneficiation"
    kind: str                        # bool | int | float | str | choice | list | readonly
    default: Any
    help: str = ""
    group: str = "Other"
    choices: Optional[List[str]] = None
    bounds: Optional[Tuple[float, float, float]] = None
    secret: bool = False
    is_path: bool = False

    @property
    def key(self) -> str:
        """Stable session-state key, which is also the Streamlit widget key."""
        return f"cfg::{self.section_key}::{self.name}"

    @property
    def curated(self) -> bool:
        """True if this field belongs on the UI's front page rather than behind
        the full introspected list. Membership is by hand in `CURATED_KEYS`;
        the introspection is total, so this is the only editorial step."""
        return f"{self.section_key}::{self.name}" in CURATED_KEYS


def _kind_for(name: str, field: dataclasses.Field, default: Any) -> str:
    """Which widget a field gets: readonly / choice / list / bool / int / float / str.

    Order matters twice, and both orderings are bugs that were hit. `bool` is
    tested before `int` because in Python a bool IS an int, so a checkbox would
    otherwise render as a number stepper. And the ANNOTATION beats the default's
    runtime type, because several float fields are written with an int literal.
    """
    ann = str(field.type)

    if name in READONLY_FIELDS:
        return "readonly"
    if name in CHOICES:
        return "list" if "List" in ann else "choice"
    if isinstance(default, bool):          # before int, because bool IS an int
        return "bool"

    # The ANNOTATION wins over the default's runtime type. Several float fields
    # are written with an int literal (`mining_hardware_kg: float = 2_000`), and
    # typing off the value alone would hand them an integer stepper and write an
    # int back into a float field.
    if "float" in ann:
        return "float"
    if "int" in ann:
        return "int"
    if isinstance(default, float):
        return "float"
    if isinstance(default, int):
        return "int"
    return "str"


def _infer_bounds(name: str, default: Any,
                  kind: str) -> Optional[Tuple[float, float, float]]:
    """(min, max, step) for a numeric widget, or None to leave it unbounded.

    `BOUNDS` wins where a field has a real physical range worth enforcing;
    everything else gets a permissive non-negative window sized off the default,
    because a guessed ceiling that is too LOW silently prevents an experiment,
    which is worse than no ceiling at all.
    """
    if name in BOUNDS:
        return BOUNDS[name]
    if default is None or kind not in ("int", "float"):
        return None
    if kind == "int":
        return (0, max(1_000, abs(int(default)) * 100), 1)

    default = float(default)
    # A field whose name says "fraction" and whose default sits in [0, 1] is a
    # fraction; anything else gets a permissive non-negative range.
    if ("frac" in name or name.endswith("_rate")) and 0.0 <= default <= 1.0:
        return (0.0, 1.0, 0.01)
    span = max(1.0, abs(default) * 100.0)
    step = 10.0 ** (len(str(int(abs(default)))) - 2) if abs(default) >= 100 else 0.01
    return (0.0, span, max(step, 0.01))


def build_field_specs(
    config_obj: Any, section_key: str,
    runtime_choices: Optional[Dict[str, List[str]]] = None,
) -> List[FieldSpec]:
    """Introspect one config dataclass into an ordered list of FieldSpecs.

    `runtime_choices` fills in the `CHOICES` entries whose legal values are
    `None` here because they live in the module rather than in this file. The
    caller supplies them because THIS FILE MUST NOT IMPORT MASTER: it scrapes
    module sources as text, and `ui.py` is the consumer that already holds the
    loaded module. Spelling the values out here instead would be a second copy
    of a list the model already owns, which is the drift this repo keeps
    paying for -- add a market model in `calc.py` and the dropdown follows.
    """
    docs: Dict[str, Dict[str, str]] = {}
    for path, class_name in CONFIG_SOURCES[section_key]:
        docs.update(scrape_field_docs(path, class_name))
    hidden = SUPPRESSED_FIELDS | SUPPRESSED_BY_SECTION.get(section_key, set())

    specs: List[FieldSpec] = []
    for field in dataclasses.fields(config_obj):
        name = field.name
        if name in hidden:
            continue

        default = getattr(config_obj, name, field.default)
        doc = docs.get(name, {})
        kind = _kind_for(name, field, default)

        specs.append(FieldSpec(
            section_key=section_key,
            name=name,
            kind=kind,
            default=default,
            help=doc.get("help", ""),
            group=doc.get("section", "Other"),
            choices=(CHOICES.get(name)
                     or (runtime_choices or {}).get(name)),
            bounds=_infer_bounds(name, default, kind),
            secret=name in SECRET_FIELDS,
            is_path=name in PATH_FIELDS,
        ))

    return specs


def group_specs(specs: List[FieldSpec]) -> List[Tuple[str, List[FieldSpec]]]:
    """Bucket specs by their scraped section banner, preserving source order."""
    buckets: Dict[str, List[FieldSpec]] = {}
    for spec in specs:
        buckets.setdefault(spec.group, []).append(spec)
    return list(buckets.items())          # dicts preserve insertion order
