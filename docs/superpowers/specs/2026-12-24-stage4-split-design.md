# Stage 4 in its own repository: design

Status: **built and merged 2026-12-24** as master v1.105.0
([PR 270](https://github.com/loggger101/economicspace/pull/270)), with
[spacemission](https://github.com/loggger101/spacemission) public.
The user asked on 2026-12-23 for it to be designed and built without a further
question, to an open pull request, with the new repository private until they
said otherwise; the text below is from then. It was built after the worksheet and the campaign
records have left. Sizes are from the worksheet's removal branch.

## Intent

economicspace becomes the application: what it runs, in what order, the
dashboard, and the releases it pins. The mission search and cost model becomes a
package it installs, as Stages 1, 2 and 3 already are. No number moves.

**Not goals:** changing the model, tidying `calc.py`, splitting it into smaller
files, or making it faster. It moves as it is.

**It would have failed if:** any output byte changes, a check quietly stops
running, or a change to one equation now needs edits in both repositories.

## Name: `spacemission`

Beside `spacecost` (what flying costs) and `spacevalue` (what material is worth):
the mission that connects them.

## What moves, what stays

| moves | size | why |
|---|---|---|
| `modules/calc.py` as `spacemission/calc.py` | 692 KB | the model |
| `rust/es_core/` | 894 KB | its second implementation, held to it bit for bit |
| `verify.py` checks 1 to 5, 7 and 8 | 65 KB of 75 | they test Stage 4 only |
| `campaign/`: `bound_destinations.py`, `cargo_golden.py`, `catalog_cache_check.py`, `composition_range.py` | 40 KB | checks on the model |
| `MODEL.md` | 92 KB | a calc change edits it in the same release |
| `requirements-rust.txt`, `rust.yml` | 9 KB | build and test the engine |

| stays | why |
|---|---|
| `modules/calc.py`, now a page long | the adapter, as for Stages 2 and 3 |
| `verify.py` check 6 | it tests the Stage 2 table installed here |
| `run_pipeline.py`, `master.py`, `ui.py`, `ui_meta.py` | the application |
| `README.md`'s results, `versions.md`, `LESSONS.md`, `CITATIONS.md` | the measured record. Stage 4's part of `versions.md` is a separate decision, with the release notes |
| `platform_check.py`, `tree_check.py` | shims over samebytes that both sides use; the engine gets its own copies |

About 1.75 MB leaves, and economicspace's Python falls from 31,336 lines to
about 11,000.

## Approaches

1. **A package, installed from a tag, behind a thin adapter (chosen).** It is
   what the other three stages do, so there is one kind of seam to understand,
   and every reader of `master.<name>` keeps working. It costs one more link in
   the chain of pins: spacecost, spacevalue, spacemission, economicspace.
2. **A git submodule.** No packaging and no pin to install, but the synced
   folder this repository lives in already reverts files without saying so, and
   a submodule adds a second index for it to do that to.
3. **Move the application out and leave the model.** Less code would move, but
   the repository people know as economicspace would stop being the thing they
   run, and every link to it would mean something else.

## How it works

- **`modules/calc.py` is an alias, not a wrapper.** After the pin guard it
  replaces itself in `sys.modules` with `spacemission.calc`, so `master.<name>`,
  `modules.calc` and the engine's own global are one object. A harness that sets
  a switch on it, and the dashboard that writes a config field, change the thing
  that runs. A copy or a subclass would leave two.
- **Three things calc reads from this repository become explicit.**
  | today | after |
  |---|---|
  | `_runtime.DEFAULT_OUTPUT_DIR` | the engine computes the same rule; the adapter refuses to start if the two differ |
  | `stamp_check` finds Stages 1 to 3 through `modules.<name>` in `sys.modules` | the adapter registers the three modules; an engine run alone skips the comparison, as a standalone calc does now |
  | `_runtime.source_commit()` in the result's manifest | the adapter registers it, so the manifest still names economicspace's commit; the engine's version and commit are added beside it, because one no longer implies the other's source |
- **Workers import the engine alone.** The pool pins the parent's main module to
  the engine's own name, so a worker loads `spacemission.calc` and
  `spacevalue.cargo`, as today, and none of this repository.
- **Two version numbers, as in spacecost.** `pipeline_version` stays calc's own
  line and stays in every row; `spacemission.__version__` counts releases of the
  package, which may change a comment.
- **Rust** installs from the same tag with `#subdirectory=rust/es_core`.
  `requirements-rust.txt` here names it, and check 7 holds the two tags equal.
- **The engine is run in its own repository by `stage4.py`**, with
  `run_pipeline.py`'s Stage 4 flags. Twenty Rust harnesses start Stage 4 through
  `run_pipeline.main()`; they call `stage4.main()` instead. It takes
  `--inputs`, by default the `asteroid_pipeline` of an economicspace beside it,
  and refuses to write there.
- **Docs.** `MODEL.md` keeps its headings, so the 40 links to it become links to
  the new address. `versions.md`'s 18 links into `rust/` do too.

## What a model change looks like afterwards

One repository: calc, its Rust, MODEL.md and the checks move together, in one
commit, tagged. Then one line here: the pin. That is the step a spacecost change
already needs, and one more than a calc change needs now. If the equation is one
the worksheet derives, spacesheet changes too, as before.

## The proof

1. The moved files are the same bytes, apart from a listed set of edits.
2. 300 rows at each of the eight destinations, all four cells: the CSV of the
   old checkout and the new pair are byte-identical, in Rust and in Python.
3. Two full cells, one raw and one beneficiated, byte-identical.
4. The whole Rust gate, plants included, from the new repository. Every plant
   must still be caught: a harness that runs nothing passes.
5. `verify.py`'s seven moved checks, against a baseline taken before the move.
6. spacesheet's `--check` on a row the new pair wrote. It cites calc by line, so
   it needs a new root; that is a pull request there.
7. `master.<name>` resolves to the same object for every name the repository
   reads (check 18), and the dashboard still shows help for every Stage 4 field.

## Known limits

- While the repository is private, economicspace's own GitHub checks cannot
  install it, so the pull request's checks stay red until it is made public. The
  proof is run on this machine instead, and the pull request says so.
- `run.sh`, the Dockerfile and `SPARK_SETUP.md` change by name only; no Linux
  host has run them here.
