# -*- coding: utf-8 -*-
"""Stage 1 verification: the catalog on disk is the pinned release, intact.

    py verify_stage1.py

WHAT STAGE 1 IS NOW.  It does not build the catalog; it installs one published
build of it, a `data-YYYY-MM-DD` release of the AsteroidCatalog repository
pinned by `CatalogConfig.catalog_release`.  The builder, and the traps its own
test suite executes (the designation regex, the float-typed merge key, the
distinct-value lookup), live in that repository and are verified there.  What
is left to verify HERE is the seam: that the pin names a real release written
against this pipeline's data contract, and that the bytes on disk are that
release's bytes.

🚨  IT NEVER WRITES THE CATALOG.  Check 1 reads the release's manifest over
the network; everything else reads what Stage 1 installed.  Installing is
Stage 1's job.

TWO CLASSES OF CHECK.

    1, 8     AGAINST THE RELEASE.  The pinned release exists, names itself, and
             is the data contract this pipeline is written against; and every
             provenance label its catalog carries is one the readers here know,
             by the counts in its manifest.  No catalog needed, so both run on
             CI too, before anybody installs it.
    3, 4     AGAINST THE CATALOG ON DISK.  These skip, loudly and with a
             reason, when no release is installed -- which on CI is always,
             because `asteroid_pipeline/` is gitignored in full.

⚠️  The numbering is historical rather than an order.  8 keeps the number it
had when this file verified the builder in place, so a release note that
names it still points at the same check.  The old 1, 3, 4, 5 and 9
tested the builder's internals and its installed revision; the builder's own
suite runs those now.

⚠️  CHECKS 6 AND 7 ARE RETIRED (master v1.36.0), AND THE REASON IS THE SAME.
6 held five bodies to literature values and 7 re-derived the composition
columns from `spectral_type` with a copy of the builder's lookup.  Both
re-tested the BUILD, which AsteroidCatalog now gates before it publishes
anything (`release.physical_problems`, `tools/audit_catalog.py`, and its test
suite), and check 3 already proves the bytes on disk are that published
build.  Both also went red on the first data-contract change, for correct
reasons: 1.4.0 pairs each mass with its own source's diameter, so the
literature diameters moved, and it types every body past 5.5 AU as D, so
composition stopped being a function of `spectral_type` alone.  A check that a
correct upstream release fails is a copy of the upstream's rules, not a guard.
The reference bodies are listed by `tools/audit_catalog.py` now.

⚠️  CHECKS 2 AND 5 ARE RETIRED (2026-10-25), FOR THE SAME REASON.  They held
the composition and PGM tables the release ships to their invariants (a
residual under 1, the `Unknown` sentinel, M-type not a bare metal core,
positive PGM multipliers with an M row).  AsteroidCatalog's
`tests/test_traps.py` holds every one of those, each shown to fail on a planted
row, and its `test_the_taxonomy_ships_exactly` holds the shipped
`taxonomy.json` to those tables; check 3 proves the bytes on disk are that
file.

⚠️  CHECK 8 HELD A CENSUS HERE UNTIL master v1.109.0: seven builds' counts of
every label, typed by hand at each repin, to notice a catalog that was not the
build it said.  Check 3 proves that by the bytes, and since `data-2026-12-03b`
the release counts its own labels, so what is left is the question that is
ours: whether a label is one this pipeline can read.

⚠️  A CATALOG BUILT BEFORE STAGE 1 DOWNLOADED RELEASES HAS NO MANIFEST, and
check 3 fails on it by design: nothing says which build it is, so nothing can
say it is the pinned one.  Run Stage 1 to install the pin.
"""

from __future__ import annotations

import contextlib
import csv
import dataclasses
import hashlib
import io
import json
import os
import sys

# Local: the working-tree guard every harness here runs first.  It is a
# sibling file rather than a copied function because every harness needs
# it and a second copy of a check is the defect this repo catalogues
# oftenest.
import tree_check

REPO = os.path.dirname(os.path.abspath(__file__))

# Where Stage 1 installs: ASTEROID_PIPELINE_OUTPUT_DIR when it is set, as
# Stage 1 itself reads it, else ./asteroid_pipeline.  Read BEFORE load_stage1()
# points that variable at a temp dir.  Nothing here writes to it.
PIPELINE_DIR = (os.environ.get("ASTEROID_PIPELINE_OUTPUT_DIR")
                or os.path.join(REPO, "asteroid_pipeline"))


# Every provenance label a reader here branches on.  The worked calculation
# takes `diameter_source` to decide which derivation to print, and the
# dashboard sorts `spectral_type_source` into measured and inferred, so a label
# neither knows is a body both would describe wrongly.  Teach them a new one
# first, then add it here.
KNOWN_LABELS = {
    "diameter_source": {"measured", "derived_h_measured_albedo",
                        "derived_h_taxonomy_albedo", "derived_h_orbit_albedo",
                        "derived_mass", "derived_h_gaia_class_albedo", "none"},
    "spectral_type_source": {"source", "tholen", "albedo", "albedo_assumed",
                             "orbit", "unknown", "gaia_placeholder"},
}


def load_stage1():
    """Import Stage 1 without letting it create an output directory.

    The module resolves its default output dir at IMPORT time, so the env var
    has to be set first or importing it would make `asteroid_pipeline/` as a
    side effect of a read-only check.  Its import banner goes to /dev/null: it
    prints by design and this is not a run.  The installed files are then read
    from PIPELINE_DIR, under the names the module's config declares.
    """
    os.environ.setdefault("ASTEROID_PIPELINE_OUTPUT_DIR",
                          os.environ.get("TEMP") or "/tmp")
    sys.path.insert(0, os.path.join(REPO, "modules"))
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        import catalog
    return catalog


def installed(c, name_field: str) -> str:
    """The path Stage 1 installs one of its files to."""
    return os.path.join(PIPELINE_DIR, getattr(c.CONFIG, name_field))


def _sha256_file(path: str) -> str:
    """sha256 of a file, read in 1 MB chunks."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# -----------------------------------------------------------------------------
# 1: THE SEAM.
# -----------------------------------------------------------------------------
def fetch_release(c):
    """The pinned release's manifest, or (None, why)."""
    import requests

    cfg = c.CONFIG
    base = "%s/%s/" % (cfg.release_base_url.rstrip("/"), cfg.catalog_release)
    try:
        resp = requests.get(base + "manifest.json", timeout=60)
        if resp.status_code == 404:
            return None, "no release %r at %s" % (cfg.catalog_release, base)
        resp.raise_for_status()
        manifest = resp.json()
    except Exception as exc:                               # noqa: BLE001
        return None, "could not reach the release: %s: %s" % (
            type(exc).__name__, exc)
    return manifest, None


def check_release(c, manifest, why) -> bool:
    """The pin names a real release, which names itself, at our data contract.

    🚨  THE PRECONDITION FOR EVERY OTHER CHECK.  A pin that names nothing, or
    a release written against a different contract, makes every check below
    describe the wrong thing -- and Stage 1 would refuse it anyway, but only
    at run time.  This says so in a second, and on CI.
    """
    cfg = c.CONFIG
    if manifest is None:
        print("1. release       *** %s ***" % why)
        return False
    bad = []
    if manifest.get("release_tag") != cfg.catalog_release:
        bad.append("the manifest served for %s names itself %r"
                   % (cfg.catalog_release, manifest.get("release_tag")))
    if manifest.get("pipeline_version") != cfg.pipeline_version:
        bad.append("release %s is data contract %s; this pipeline is written "
                   "against %s" % (cfg.catalog_release,
                                   manifest.get("pipeline_version"),
                                   cfg.pipeline_version))
    if why:
        bad.append(why)
    print("1. release       %s, built %s, contract %s, %s bodies, %d wrong"
          % (cfg.catalog_release, manifest.get("catalog_date"),
             manifest.get("pipeline_version"),
             "{:,}".format(manifest.get("rows", 0)), len(bad)))
    for b in bad:
        print("     ! " + b)
    return not bad


# -----------------------------------------------------------------------------
# 3 and 4: AGAINST THE CATALOG ON DISK.
# -----------------------------------------------------------------------------
def check_bytes(c, manifest) -> bool:
    """What Stage 1 installed is the pinned release, byte for byte.

    The CSV is hashed whole, every byte of it, because a manifest
    beside a catalog that has since been edited, truncated by a sync client or
    copied in from another host would otherwise vouch for bytes it never saw.
    """
    cfg = c.CONFIG
    if manifest is None:
        print("3. bytes         *** NO MANIFEST: nothing says which build the "
              "catalog on disk is ***")
        print("     It predates Stage 1 installing releases, or was copied in")
        print("     without %s.  Run Stage 1 to install %s."
              % (cfg.manifest_filename, cfg.catalog_release))
        return False
    bad = []
    if manifest.get("release_tag") != cfg.catalog_release:
        bad.append("installed release is %s; the pin is %s -- run Stage 1"
                   % (manifest.get("release_tag"), cfg.catalog_release))
    # Stage 1 installs a release in either of two forms, and which one was asked
    # for is not on record, so the size says: they differ five to one.
    path = installed(c, "catalog_filename")
    whole = (not manifest.get("working_csv") or os.path.isfile(path)
             and os.path.getsize(path) == manifest["catalog_csv"]["bytes"])
    want = [(os.path.join(PIPELINE_DIR, name), entry) for _asset, name, entry in
            c.catalog_files(dataclasses.replace(c.CONFIG, full_catalog=whole), manifest)]
    tax_entry = (manifest.get("files") or {}).get("taxonomy.json")
    if tax_entry:
        want.append((installed(c, "taxonomy_filename"), tax_entry))
    for path, entry in want:
        name = os.path.basename(path)
        if not os.path.isfile(path):
            bad.append("%s is missing" % name)
        elif os.path.getsize(path) != entry["bytes"]:
            bad.append("%s is %d bytes, the manifest says %d"
                       % (name, os.path.getsize(path), entry["bytes"]))
        elif _sha256_file(path) != entry["sha256"]:
            bad.append("%s does not match the manifest's sha256" % name)
    print("3. bytes         %s, %s, %d files hashed, %d wrong"
          % (manifest.get("release_tag"),
             "every column" if whole else "the columns the pipeline reads",
             len(want), len(bad)))
    for b in bad:
        print("     ! " + b)
    return not bad


def check_stamps(c, manifest) -> bool:
    """The rows say what the manifest says: one build date, one contract.

    Stage 4's stamp check reads these columns, not the manifest, so they are
    what has to agree with it.
    """
    rows, seen = 0, {"pipeline_version": set(), "catalog_date": set()}
    with open(installed(c, "catalog_filename"), encoding="utf-8", newline="") as fh:
        reader = csv.reader(fh)
        header = next(reader, [])
        at = {name: header.index(name) for name in seen if name in header}
        for row in reader:
            rows += 1
            for name, k in at.items():
                seen[name].add(row[k])
    bad = ["%s %s; the manifest says %r"
           % (name, ", ".join(map(repr, sorted(found))) or "is missing", manifest.get(name))
           for name, found in seen.items() if found != {manifest.get(name)}]
    if rows != manifest.get("rows"):
        bad.append("%d rows; the manifest says %s" % (rows, manifest.get("rows")))
    print("4. stamps        %s rows, %d wrong" % ("{:,}".format(rows), len(bad)))
    for b in bad:
        print("     ! " + b)
    return not bad


def check_provenance(manifest) -> bool:
    """Every provenance label in the pinned release is one the readers here know.

    WHY THIS ONE SURVIVED WHEN 6 AND 7 DID NOT.  Whether the build is right is
    AsteroidCatalog's question, gated before it publishes.  Whether THIS
    pipeline can read what the build wrote is ours: see KNOWN_LABELS.  Data
    contract 1.4.0 added two labels and 1.13.0 two more, and nothing else here
    would have noticed.

    The release counts them in its manifest (since `data-2026-12-03b`), so this
    is known before anything is installed.  One that does not say, or whose
    counts leave bodies out, has not been checked, and that is a failure.
    """
    labels, bad = manifest.get("labels") or {}, []
    for col, known in KNOWN_LABELS.items():
        counts = labels.get(col)
        if not counts:
            bad.append("the manifest does not count %s" % col)
            continue
        bad += ["%s carries %r on %d bodies, and nothing here knows it"
                % (col, label, counts[label]) for label in sorted(set(counts) - known)]
        if sum(counts.values()) != manifest.get("rows"):
            bad.append("%s is counted for %s of %s bodies"
                       % (col, sum(counts.values()), manifest.get("rows")))
    print("8. provenance    %d labels, %d wrong"
          % (sum(len(v) for v in labels.values()), len(bad)))
    for b in bad:
        print("     ! " + b)
    for col, counts in labels.items():
        print("     %s: %s" % (col, ", ".join(
            "%s %d" % (k, n) for k, n in sorted(counts.items(), key=lambda kv: -kv[1]))))
    return not bad


def main() -> int:
    """Run every check and return the process exit code.

    Checks 1 and 8 need the network and not the catalog.  3 and 4 need an
    installed catalog and say what would make them run when it is absent,
    which on CI is always, because `asteroid_pipeline/` is gitignored in full.
    """
    print("=" * 70)
    print("  STAGE 1 VERIFICATION  -  the pinned catalog release, installed")
    print("=" * 70)
    tree_ok = tree_check.assert_tree()
    c = load_stage1()
    print("  catalog_release %s, data contract %s"
          % (c.CONFIG.catalog_release, c.CONFIG.pipeline_version))
    print("-" * 70)

    manifest, why = fetch_release(c)
    results = [tree_ok, check_release(c, manifest, why)]

    catalog = installed(c, "catalog_filename")
    if not os.path.isfile(catalog):
        print("3,4. catalog     SKIPPED, no catalog at")
        print("       %s" % catalog)
        print("     These read the catalog Stage 1 installs.  Install it with")
        print("       py run_pipeline.py --stages 1")
        print("     which downloads the pinned release and checks its sha256.")
    else:
        mpath = installed(c, "manifest_filename")
        local = None
        if os.path.isfile(mpath):
            with io.open(mpath, encoding="utf-8") as fh:
                local = json.load(fh)
        results.append(check_bytes(c, local))
        if local is not None:
            results.append(check_stamps(c, local))
    if manifest is not None:
        results.append(check_provenance(manifest))

    print("-" * 70)
    if all(results):
        # The skip used to show only as a smaller count, and the verdict is
        # the line people quote; a skipped check is not a passed one.  The
        # count leaves out results[0], the tree check, which has no number:
        # it read "7 checks" over six numbered ones.
        print("  OK  STAGE 1 VERIFIED - %d checks%s"
              % (len(results) - 1, "" if os.path.isfile(catalog) else
                 "; 3 and 4 SKIPPED (no installed catalog)"))
        return 0
    print("  *** NOT VERIFIED *** - see the failing check above")
    return 1


if __name__ == "__main__":
    sys.exit(main())
