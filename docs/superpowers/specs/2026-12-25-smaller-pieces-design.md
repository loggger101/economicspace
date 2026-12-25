# Smaller pieces: the design

2026-12-25. What the user asked for: every split idea that held up in the
brainstorm of 2026-12-25, built, "the low effort parts" first and "up to the
intricate ones". Each idea below was tried in a throwaway copy before it was
ranked; what a trial measured is quoted as a trial, and each piece is measured
again when it is built.

## What it is for

A smaller economicspace made of repositories that each own one thing, where a
change is made once and is caught where it is made.

- **Goals**: each fact, setting and check sits beside the code it describes; a
  price change needs no model release; nobody needs a Rust toolchain; Stage 4
  reads a catalog a tenth of the size.
- **Not goals**: a new number, a new default, a new model term.
- **Would make it a failure**: a result that moves; a check that stops
  checking; an archive replaced; an old note whose link breaks.

## Rules every piece is held to

1. **No number moves.** A change that Stage 4 can see is argued from identical
   bytes against calc 1.50.1, on the 15,969-body sample in both search
   settings, and the whole set from spacemission's `verify.py` and Rust gate
   before its release. No stamp moves without a reason in the note.
2. **A check that moves is fed a wrong answer in its new home** before the old
   one goes.
3. **A heading, file or name another repository or an old note reads stays**, or
   its reader is changed first.
4. **The running job is left alone.** `spaceruns` run15 measures master
   v1.107.0 from `es_work/run15`. Nothing here touches that folder, its
   archives, or the shared Python while it runs.
5. **Existing archives are never replaced.**
6. Work happens in clones outside the synced folder, one branch and one pull
   request a piece, merged when its checks and CI pass.

## Decided by the user, and not to be reopened

- Stage 2 stays dependent on the spacevalue package.
- spacesheet's worksheet stays one document.
- Stage 3's tables are not published as a release.

## The pieces

In the order they are built. "Home" is where the thing lives afterwards.

| # | piece | from | home | decision |
|---|---|---|---|---|
| A1 | Stage 2's check compares the installed table with its own recorded checksum | - | economicspace | the trial's plants (a price ten times too high, one last digit, a missing row) passed the check as it was |
| A2 | a help text of the dashboard quotes a superseded 2x2 | - | economicspace | the figures are deleted; README holds the current ones |
| A3 | the finished designs of December 22 to 24 | `docs/superpowers/` | the tag `notes-v1.107.0` | as the older release notes were moved; spacemission's Rust notes stay, because 31 comments in its code cite them |
| B1 | one launcher menu | `run.bat`, `run.sh` | `menu.py` | an argument means no prompt, which is `run.bat`'s documented rule and what a scheduled job needs |
| B2 | the results page | `ui.py` | `results_view.py` | the page must run without the pipeline; an unnamed body reads `nan` in two places today and gets its designation |
| C1 | what a propulsion or storage row holds | spacemission `MODEL.md` | spacecost `README.md` | what Stage 4's search does with the rows stays |
| C2 | what a kilogram is worth | spacemission `MODEL.md` | spacevalue `PRICING.md` | two headings stay for the old notes; seven stale figures corrected on the way |
| D1 | `CalcConfig` | `calc.py` | spacemission `settings.py` | same package, same names on `calc` |
| D2 | the transfer delta-v | `calc.py` | spacemission `trajectory.py` | same |
| D3 | the settings table and its defaults check | economicspace `README.md` | spacemission `README.md` | 42 of its 47 rows are the model's |
| D4 | groups, limits and choices of the model's settings | `ui_meta.py` | spacemission, as data | every dashboard control must come out the same |
| D5 | run timings | `calc.py` | economicspace | a new timing stops being a model edit |
| D6 | one pre-run check | `run_pipeline.py`, `stage4.py` | spacemission `ready.py` | a missing file or a wrong destination is refused, as now; a column an older table lacks is named in a warning, because reading old tables is deliberate |
| D7 | warnings saved with the results | the console | the results manifest | the manifest is written after the last check |
| E1 | the cargo valuation and its Rust | spacevalue | spacemission | its only caller; spacemission then needs no spacevalue at run time |
| E2 | Stage 2's download and install | `mineral_value.py` | spacevalue `install.py` | Stage 2 depends on spacevalue more, not less |
| E3 | the freight costs spacevalue reads are checked by value | a version pin | spacevalue | the package that installs both still pins both |
| F1 | the compiled engine as a download | - | spacemission's releases | after E1, so there is one engine file and not two |
| G1 | a small file of the columns comparisons read, beside each new archive | - | spaceruns | the archive itself stays whole, so nothing that reads one today changes |
| H1 | label counts written by the publisher | `verify_stage1.py` | AsteroidCatalog | in the manifest of the release |
| H2 | the composition table and the model's own small catalog | one 2.5 GB file | AsteroidCatalog | cut from `data-2026-12-03` itself, so no body and no number changes |

**G1 differs from the trial.** The trial cut an archive in two. That saves 14%
of the space and makes the worksheet, the worked calculation and every
bit-for-bit comparison join two files again. A small copy beside a whole
archive costs about 15% more space and gives the same small download, and no
reader has to change to stay right.

## Releases

One release a repository where its pieces allow it: economicspace 1.107.1 (A)
and 1.108.0 (B); spacecost needs none, since text is not a release there;
spacemission 0.2.0 (C, D, E1, F1), breaking for anyone who imported
`spacevalue.cargo` through it; spacevalue 0.11.0 (C2, E2, E3 and the removal of
`cargo`), after spacemission no longer reads it; a spaceruns release (G1);
spacesheet, which follows the pins; an AsteroidCatalog release and a `data-`
release (H); and the economicspace release that adopts them.

## What is left to the builder

File layout inside a package, the wording of a message that no test reads, and
the split of a piece into commits.
