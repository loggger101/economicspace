# The Rust engine's own version: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** a spacemission release that changes no Rust publishes no engine and waits for none.

**Architecture:** es_core compiles in a fingerprint of its own source. spacemission types the version and the fingerprint of the engine it uses, and refuses any other fingerprint. Engines are released under `engine-*` tags, packages under `v*`, and CI tests the published engine file when there is one.

**Tech stack:** Rust with pyo3 0.26 and maturin 1.9.6, Python 3.12 or later, GitHub Actions.

**Spec:** [the design](../specs/2026-12-26-engine-version-design.md). Tasks 1 to 4 are in spacemission, task 6 here.

## Global constraints

- No number moves; `pipeline_version` stays `1.50.1`. spacemission becomes `0.5.0`, es_core `1.0.0`, economicspace's master `1.111.0`.
- es_core gains no dependency, and `build.rs` uses the standard library only.
- The constants are named for es_core, because "engine" in a result's manifest already means spacemission: `spacemission.ES_CORE_VERSION`, `spacemission.ES_CORE_SOURCE`.
- The interface checks in `calc._load_rust` and the refusal of a planted build stay as they are.
- A release is never overwritten, and an engine release is never marked the latest.

## Review focus

1. The same source checked out with other line endings: the same fingerprint. Task 1.
2. A `.rs` file in a folder below `src/`, which the fingerprint would not read: refused. Task 1.
3. GitHub not answering when CI asks whether an engine is published: a failed run, not "build one". Task 3.
4. Someone edits the Rust, builds it, and the model refuses it: the message has the command to run. Task 2.
5. A result made without Rust: its manifest says so, not the version of an engine that did nothing. Task 2.

### Task 1: the fingerprint

**Files:** create `rust/es_core/build.rs`, `rust/es_core/source_id.py`, `tests/test_es_core_source.py`; modify `rust/es_core/src/lib.rs`, `Cargo.toml`, `Cargo.lock`, `spacemission/__init__.py`.

**Interfaces, produced:** `es_core.SOURCE: str`, 16 hex digits. `source_id.fingerprint(folder) -> str`, `source_id.version(folder) -> str`. `python rust/es_core/source_id.py` prints both; `--version` the version alone; `--write` puts Cargo.toml's version in Cargo.lock and both constants in `spacemission/__init__.py`; `--installed` exits 1, saying what to do, unless the es_core that imports was built from these files.

The fingerprint is FNV-1a, 64 bits, over `Cargo.lock`, `Cargo.toml`, `build.rs`, `pyproject.toml` and each `src/*.rs` in the order of their names: the name, a zero byte, the content without carriage returns, a zero byte.

- [ ] Failing tests: the two constants are what the files say; one byte changed in any of the files changes the fingerprint; CRLF does not; a README beside them does not; a folder or another kind of file under `src/` raises; `--write` on a copy makes a stale copy right; `--installed` on a stub of another build exits 1 and names `--write`.
- [ ] Implement, build with maturin, and `--installed` passes on the real build, which is Rust and Python agreeing.
- [ ] Commit.

### Task 2: the model goes by it, and says what it used

**Files:** modify `spacemission/_runtime.py`, `spacemission/calc.py`, `spacemission/writing.py`, `tests/test_runtime.py`, `tests/test_warnings.py`, `tests/test_consumer_contract.py`.

**Interfaces, produced:** `_runtime.another_build(crate) -> str | None` by fingerprint alone. The manifest's `rust_engine`: `{"version", "source"}`, or null when Python ran.

- [ ] Failing tests: the same version from other source is named; 0.4.1's engine (no `SOURCE`) is named; another version from the same source is impossible, since the version is in the source; a build with the right fingerprint passes whatever commit it is from, installed or in a checkout; the message in a checkout has `source_id.py --write`; the manifest has the engine in Rust and null in Python.
- [ ] Implement; the tests of commits go with the comparison of commits.
- [ ] Commit.

### Task 3: the workflows

**Files:** modify `.github/workflows/rust.yml`; create `.github/workflows/release.yml`.

- [ ] `rust.yml`: tags `engine-*`; the published file is fetched by checksum when there is one, else built; `--installed` holds it to the checkout; plants always; publish as `engine-*`, with `--latest=false` and the notes from `rust/es_core/CHANGELOG.md`.
- [ ] `release.yml`: tags `v*`; the tag is the version, the engine is published with its three files, their checksums hold and the Linux one was built from this Rust; then the release page.
- [ ] The two shell steps that no pull request can reach yet are run by hand against the release `v0.4.1`: found, not found, GitHub not answering, a checksum that is wrong.

### Task 4: the documents and the release

**Files:** modify `check_docs.py`, `tests/test_check_docs.py`, `README.md`, `CLAUDE.md`, `CHANGELOG.md`, `rust/es_core/README.md`, `requirements-rust.txt`; create `rust/es_core/CHANGELOG.md`.

- [ ] `check_docs.stamps` holds Cargo.toml, Cargo.lock, README's file names and address, and the engine's changelog to `ES_CORE_VERSION`, each with a plant.
- [ ] `check_docs.py` and `pytest` pass.

### Task 5: no number moved

- [ ] `verify.py baseline` on v0.4.1 with its own engine, `check` on this branch with the new one: identical.
- [ ] The Rust gate, whole, in an environment of its own.
- [ ] Refused, each: 0.4.1's engine; 1.0.0 built from other Rust; 1.0.0 as built, accepted.
- [ ] Push, open the pull request, CI green.

### Task 6: economicspace, once `engine-1.0.0` and `v0.5.0` are published

**Files:** modify `requirements.txt`, `requirements-rust.txt`, `verify_docs.py` (`rust_pin_findings` against `spacemission.ES_CORE_VERSION`), `tests/test_engine.py`, `tests/test_verify_docs.py`, `README.md`, `CLAUDE.md`, `modules/_runtime.py` (comment), `versions.md`, `master.py`.

- [ ] One Stage 4 run from an empty environment fetches es_core 1.0.0 by itself and says Rust is on, with the same result file as master v1.110.2.
- [ ] The designs and plans move out of the branch, as finished ones do.
