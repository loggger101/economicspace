# The Rust engine has a version of its own: the design

2026-12-26. Release 2 of 2, after
[each package's pin in one place](2026-12-26-pins-in-one-place-design.md). The
work is in spacemission, then a repin here.

**Status: approved by the user on 2026-12-26.**

## What it is for

A spacemission release that changes no Rust should not make a new engine.

`es_core` carries spacemission's version, and the model refuses an engine of any
other version or commit. So every release publishes three new files, and this
repository types three new checksums. The Rust has not changed since the first
release that carried an engine:

| spacemission | `rust/es_core/src` (git tree) | wait for its files |
|---|---|---|
| 0.2.0 | `ef39474c9186` | 20 min |
| 0.3.0 | `ef39474c9186` | 21 min |
| 0.4.0 | `ef39474c9186` | 12 min |
| 0.4.1 | `ef39474c9186` | 15 min |

- **Goals**: a release that changes only Python is a merge, a tag, and one line
  here, with no wait for files; a release that changes the Rust is no harder than
  now; the wrong engine is still never used, and a result says which one it had.
- **Not goals**: a repository for the engine (60 of the 121 commits that touched
  the Rust also changed other code beside it, and its checks import `calc.py`);
  shorter CI on a pull request, where compiling is about one minute of twelve
  or more.
- **Would make it a failure**: a run that uses an engine built from other Rust
  than its model expects, and says nothing. That is why today's rule exists.

## Approaches

| | how the model knows its engine | for and against |
|---|---|---|
| **A. Own version, and a fingerprint of the source (proposed)** | spacemission names the engine version it uses and a fingerprint of that engine's source; the engine has its own fingerprint compiled in | the question asked is the real one, "was it built from this Rust?". It also catches a wheel built by hand, which today's rule cannot judge and lets through. A new 20-line build script |
| B. Own version only | the versions match | simplest; two builds of different Rust under one version look the same, which is this project's oldest fault |
| C. spacemission carries the list of files and checksums itself | as A | a repin would be one line even when the Rust changes, but this repository's Dockerfile and CI, spaceruns' guard and spacemission's CI all read `requirements-rust.txt`. The Rust changed in one release of six, so there is little to win |

## What changes in spacemission (0.5.0)

1. **The engine starts at `1.0.0`** in `Cargo.toml` and `Cargo.lock`, a number that
   cannot be mistaken for the package's. Its releases are tags `engine-1.0.0` in
   the same repository, as AsteroidCatalog has `data-*` and spacevalue `prices-*`.

2. **The fingerprint.** A `build.rs` with no dependency reads `src/*.rs`,
   `Cargo.toml`, `Cargo.lock` and itself, leaves carriage returns out, and
   compiles the hash in as `es_core.SOURCE`. spacemission types two constants, the
   version and the fingerprint it expects, and a test works the second out again
   from the files.

3. **`_runtime.another_build`** compares the fingerprint and nothing else. The
   comparison of commits goes, since a published engine now rightly comes from an
   older commit. An engine with no fingerprint is from before 1.0.0 and is refused.
   The interface checks after it stay.

4. **A result says which engine it had.** Its manifest gains `rust_engine`: the
   version and fingerprint, or null when Python ran. Today `engine_version` there is
   spacemission's own, which only named the Rust because the two were equal.
   Nothing says whether Rust ran at all. The existing keys keep their meaning, and no
   CSV column is added.

5. **CI tests the file people download.** On a push or pull request, if a release
   of this engine version exists, `rust.yml` installs that file, by its checksum,
   and runs every comparison on it. If its fingerprint is not the checkout's, the
   run fails and says to raise the engine's version. If there is no such release yet,
   it builds one, as now. Either way the planted defects are still built and must be
   caught.

6. **Two kinds of tag.** `engine-*` builds, tests on all three systems and publishes
   the files with `SHA256SUMS`, as `v*` does today. `v*` becomes a job of about a
   minute: the tag is the version, the engine it names is published with its three
   files, and the release page is made from the changelog. A package released before
   its engine fails there.

7. **The documents**: README's file names and address, CLAUDE.md's release steps,
   the engine's README, `check_docs.py` and its tests, which hold the engine's
   version to the engine's constant instead of the package's.

## What changes here (master v1.111.0)

- `requirements-rust.txt` names the `engine-1.0.0` files. It next changes when the
  Rust does.
- `verify_docs.py` check 7 holds those lines to the engine version the pinned
  spacemission names, in place of spacemission's own tag, and its planted cases move
  with it.
- The sentences in README, CLAUDE.md and `_runtime.py` that say an engine belongs to
  its release. `install_engine()` needs no change in what it does: it already goes by
  the file's own version.

spaceruns and spacesheet need nothing. spaceruns tells engines apart by the sha256 of
the file, never by version.

## What a release looks like afterwards

| | today | after both releases |
|---|---|---|
| Python only | merge, tag, wait 12 to 21 min, edit the tag in five places and four engine lines | merge, tag, edit one line |
| Rust too | the same | raise the engine's version, merge, tag the engine, wait 12 to 21 min, tag the package, edit one line and four engine lines |

## Order

1. Merge spacemission 0.5.0 with its CI green. No engine release exists yet, so that
   run builds one.
2. Tag `engine-1.0.0` on that commit, and wait for its three files.
3. Tag `v0.5.0` on the same commit.
4. Repin here. Nothing changes for anybody until this step; the 0.4.1 files stay
   where they are, so an older checkout of this repository works as before.

## What has been shown, and what is still to show

Tried on 2026-12-26 in throwaway copies:

- **The engine file of 0.2.0 gives 0.4.1's results.** With today's rule switched off,
  the model of 0.4.1 wrote the same `profitability_catalog.csv` to the byte with
  either engine: cislunar, searched, 4,000 bodies, beneficiated (2,007 rows) and raw
  (1,970 rows).
- **The fingerprint works.** Rust and Python worked out the same one, it did not
  change with the line endings, it changed when one constant went from 4 to 5, and a
  planted build still says it is planted.

Before release:

- Plants, each of which must be refused: an engine of the same version built from
  other Rust; 0.4.1's engine; a raised version with an old fingerprint; changed Rust
  with nothing raised (CI); a package tag whose engine is not published.
- spacemission's `verify.py check` against a 0.4.1 baseline, and the full Rust gate,
  because the crate is rebuilt. No number may move, and calc's stamp stays 1.50.1.
- One Stage 4 run here from an empty virtual environment, which must fetch
  `engine-1.0.0` by itself and say Rust is on.
- The first release after it that changes only Python is the real proof: no engine
  files, and one line here.

## What to know before saying yes

- **A comment edited in the Rust changes the fingerprint**, and so needs an engine
  release. Telling comments from code is not worth the risk of getting it wrong. Such
  edits can wait for the next real change.
- **Whoever edits the Rust must update the fingerprint** before the model will use
  their build. The refusal prints the command that does it.
- **This does not catch a model change nobody ported to Rust.** Neither does today's
  rule. The comparisons in CI do, and they still run on every push.

## Left to the builder

Where the two constants live, the build script's exact form, the names of CI jobs and
steps, where an engine release's notes are written, and the wording of messages.
