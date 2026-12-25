# Decisions and leftovers of the repository split, 2026-12-24

Copied from the three working ledgers, in the order they were made. A decision is one I
took without asking; the end of each line says what it costs if it was wrong. A leftover is a
small finding I did not fix at the time. On 2026-12-24 all but three were dealt with; each
line says how it ended, and the three are marked **open**.

## The worksheet (spacesheet)

### Decisions

1. Tasks 1-4 commit in NEW (own repo), so ledger lines for them are written by hand here rather than by task-done - the script writes to the repo it runs in - cost if wrong: none, record only.
2. small_checkout.py keeps the best row of EVERY architecture per archive, not only the winner and one concentrating row - cover() then needs no second download - cost if wrong: none, more rows only
3. archives are unpacked to a temp file so up to 3 are scanned while the next downloads; still one download at a time, 20 GB floor - cost if wrong: disk use
4. added roots.given, so an abbreviated --econ PATH, which argparse accepts after the checkout is chosen, is refused - cost if wrong: none
5. moved CITATIONS prose has three `campaign/` path mentions corrected; entries word for word - cost if wrong: none
6. `"frozen" in src` became `", frozen " in src` - the new folder name contains the word, and a console line would have been wrong - cost if wrong: one console line
7. row: keys of published.csv left out of the CI test (a checkout that has run nothing has no delta-v table); --self-test covers them - cost if wrong: a dead row: key is found locally, not in CI
8. every merge waits for the final review, as the user was told, so order is: Tasks 6-8 and 9.1, 9.3-9.5 locally -> final review -> merge PR 1 -> publish spacesheet, CI -> removal PR with the rust.yml step -> merge - cost if wrong: none, only order
9. roots.py sets ASTEROID_PIPELINE_OUTPUT_DIR to the checkout's asteroid_pipeline when unset - the model takes the CURRENT folder otherwise, so run from here it made and read an empty one - cost if wrong: none, a caller's own value still wins
10. no test_git_pins_agree - this repo pins no package at all (samebytes comes from the checkout's requirements-verify.txt, in CI too), so the test would read nothing - cost if wrong: a pin added later is unchecked
11. added a test that every calc constant the page cites by name exists in calc - a rename would silently re-cite it as an older value - cost if wrong: none
12. exit codes live in roots.verdict, one place for both scripts, instead of twice - cost if wrong: none
13. master 1.102.0 - a command users ran leaves this repo, so a minor number, no module stamp - cost if wrong: none
14. added to CLAUDE.md "never delete an _inputs_backup" as its own rule here, since the section that said it left - cost if wrong: none
15. Task 1 Step 7 - ES holds an older commit and its archives are online-only, so "build from ES" is a second plain clone (W\full, same commit as W\es) holding WHOLE copies of the inputs and of six archives, calc 1.21.2 to 1.50.0 - cost if wrong: none, same bytes as ES
16. tools/fetch_ahead.py downloads three archives ahead of the pass and hands each back (about 3x faster) - cost if wrong: none, reads only
17. published before the final review, untagged, so its Windows and Linux CI is evidence FOR the review; the push run fails until PR 265 merges (no WORKSHEET_READS on main), the dispatched one against worksheet-names-contract is the one to read - cost if wrong: later fixes are public commits
18. the CI step deletes the runner's asteroid_pipeline folder before linking - a runner's checkout is thrown away and the folder is the empty one importing the model makes - cost if wrong: none
19. `small_checkout.py inputs` reads W\full, not ES - same bytes (checked: every needed file present, no size differs) and no second download - cost if wrong: none
20. spaceruns modules drafted in es_work\spaceruns_split\draft while the archives were scanned, before this split merged - they depend on nothing this split moves, nothing is published - cost if wrong: redo a small draft
21. compare_pages leaves capture_pages' own job line alone (`asteroid_pipeline profitability_catalog.csv` was being rewritten as a path; the one difference in 513) - two tests, RED then GREEN - cost if wrong: none, the line is still compared
22. sweeps run on catalogs recut to every body any small archive holds (tools/recut.py, exact on the designation field) - the first cut held only the 26 bodies the pages need, and a sweep picks others - cost if wrong: none, same cut for both sides
23. tools/small_checkout.py, recut.py and pin scripts stay out of spacesheet - they were for this one proof and read one machine's OneDrive; W\es stays on disk for the next plan - cost if wrong: rebuild from this folder
24. the final reviewer runs on Opus - the first dispatch, on Fable, was refused (out of usage credits) before reading anything; Opus is the most capable model available - cost if wrong: a slightly weaker second pair of eyes
25. rust.yml runs spacesheet's unpinned main - the worksheet is meant to follow the model, and a pin would need a release there for every calc change here - cost if wrong: a bad spacesheet commit turns economicspace's rust.yml red until fixed there
26. economicspace's main can be red between an equation change and its spacesheet change - the spec orders it so (calc first), and exit 3 keeps a merely newer row green - cost if wrong: a red badge for as long as the second change takes
27. "this repo" in old comments of the moved scripts still means economicspace - tidying moved code would blur what the move changed - cost if wrong: a reader is briefly misled
28. campaign/README.md's worksheet text was condensed, not moved whole - the parts on dials, sweep and audit are in spacesheet's README and the original is in history - cost if wrong: a paragraph to restore
29. --help stops when no checkout is found - the message names the three ways to set one - cost if wrong: help needs a checkout first
30. importing the model makes an empty asteroid_pipeline in the checkout - the model's own behaviour, gitignored there, and a test records it - cost if wrong: an empty folder
31. published before the review - already ledgered; nothing private was found by the reviewer either - cost if wrong: none seen
32. old paths stay in LESSONS.md, old versions.md notes and the campaign archive - declared history - cost if wrong: none

### Leftovers

- loc_path tests the repository before site-packages, so a .venv inside a checkout prints package paths as the repository's - fixed
- a checkout inside the spacesheet folder prints as spacesheet/economicspace/ - fixed
- --every-winner counts exit 3 (only newer) as not clean - fixed
- frozen/stage2 and frozen/stage3 PROVENANCE.md still name campaign/ paths and an old CLAUDE.md heading - fixed
- README says "set for A4"; the default paper is letter - fixed
- WORKSHEET_READS does not cover calc functions the sheet cites by name, so a rename there is caught by the --check step and not by verify_docs.py - **open**: a rename is still caught by the worksheet's own check, so nothing is missed
- rust.yml passes exit 3 without a ::warning:: - fixed
- economicspace CLAUDE.md says nothing here reads spacesheet, and rust.yml runs it (correct it in the records split's edit of that table) - already corrected with the records split
- the docstring test skips .venv and not venv - fixed
- --catalog does not accept the economicspace/... label the tools print - fixed

## The run records and run tool (spaceruns)

### Decisions

1. this ledger is a file in W2, not in a clone's .superpowers - the plan spans four repositories - cost if wrong: none
2. Part 2 was drafted and trialled before the worksheet split merged - nothing in it depends on that split - cost if wrong: redo a draft
3. history/archives.py replaces the plan's destinations.py - it holds DESTS and the one online-only test the four scripts share - cost if wrong: a renamed file
4. RUNS_READS has a fourth key, CALC_CONFIG, beyond the plan's three - modelcell.py sets and reads eight fields there, and a renamed one would break it silently - cost if wrong: none
5. tests of the reading scripts and Task 11's trials ran on cut-down archives of every cell (2,868 bodies), not on whole ones - the whole ones are online-only, and this covers all cells instead of six - cost if wrong: a fault only a full-size file shows
6. PRs 267, 268 and spacesheet PR 1 wait for the one fresh review of the whole plan before merging - the user's condition is that no serious review finding is open - cost if wrong: they merge a few hours later
7. RUNS_READS names _ES_CORE, not _ES_SOLVER - calc defines the solver's name only once Rust has loaded, so asking for it crashed where the tool should say why - cost if wrong: none
8. prove_run14.py and the other proof scripts do not ship - they hold this computer's paths and prove one moment - cost if wrong: a proof has to be rewritten to be repeated
9. Task 12 step 1 keeps its archive and a copy of the reference in W2/check_cells instead of the user's campaign/cells - nothing is written among the only copies - cost if wrong: none
10. check 7 of verify_docs wants every run.sh option in README, so `campaign` stays listed as a pointer to spaceruns - cost if wrong: one line
11. the four scripts left in campaign/ join verify_docs CAMPAIGN_PY (four docstrings added) rather than leaving that list empty - cost if wrong: none
12. two `start`s inside one smoke test - the second now refuses, because left_behind sees the smoke test's model - cost if wrong: a refused start
13. `smoke` beside another run stays allowed - it was asked for by name, and writes to a folder of its own - cost if wrong: a slower run
14. two empty files compared are DIFFER, not an error - neither proves anything - cost if wrong: a puzzling word
15. payload_kg stays in compare.READ - skipped where absent, as run 14's script did - cost if wrong: none
16. archive stamps are not checked against file names - only a hand-renamed file differs, and `paired` records the stamps - cost if wrong: a mislabelled comparison
17. IO and memory priority are not reset - only a Task Scheduler start lowers them, and this tool does not use it - cost if wrong: a slow timing run
18. re-hashing our own archive may download it if OneDrive has moved it out since a kill - rare, and only our own - cost if wrong: one download
19. a leftover .part or CSV after a kill is left - it is disk space, in the work folder or beside the archives, and is replaced or ignored - cost if wrong: about 2 GB until deleted
20. Linux and the DGX Spark stay untried, and the docs say so - cost if wrong: a first run there finds something
21. the 28 run scripts keep their style, and the four reading scripts were compared on cut-down archives - the whole ones are mostly online-only - cost if wrong: a slip only a whole archive shows

### Leftovers

- an empty state file gives a traceback that names no file; state files are not fsynced - fixed
- nothing tests that Stage 4 still prints the warning words the tool looks for - fixed, a test holds each phrase to the model's source
- three more Stage 4 warnings are not looked for (ABSENT in Module 2; no delivery_destination; fell back to Python, on timing runs), so README's "none of the warnings" is a little wide - fixed
- resuming without repeating --cells puts the remaining archives in the default folder - fixed
- `compare` on a missing path gives a traceback; --help repeats the five command names; README does not link to how inputs and Rust are installed - fixed
- pandas 4 will refuse float_precision with the engine runtool/compare.py uses - **open**: nothing to do until pandas 4 is out

## Stage 4 (spacemission)

### Decisions

1. drafted against old-runner-to-spaceruns (a582987) before the records split merges, and rebased onto main's real BASE after it - the merged tree is the same bytes if the review changes nothing - cost if wrong: the filter and the hash check are run again
2. `register(owner, commit)` takes a function from a stage module's name to the module, not a mapping - stamp_check looks lazily today, so a mapping would make the import order matter - cost if wrong: none
3. the spacevalue the engine needs is typed as `_runtime.SPACEVALUE_TAG` and held to pyproject.toml, requirements-rust.txt and Cargo.toml by check_docs, instead of being read from pip's metadata - metadata is absent when it runs from a checkout - cost if wrong: one more typed copy, checked
4. CITATIONS.md's "Facts the comments state" and "Assumptions named rather than modelled" move with calc and MODEL.md, which are what cites them; economicspace keeps a pointer - cost if wrong: a paragraph moved back
5. requires-python is 3.12, not 3.11 - the engine relies on CPython 3.12's compensated sum() for its published floats - cost if wrong: a 3.11 user is refused
6. `--inputs` defaults to `--output`, which is what run_pipeline.py's --output-dir means, and the only folder refused as an output is an economicspace checkout's live asteroid_pipeline - the plan's "output inside the inputs is refused" would refuse every harness - cost if wrong: a run writes beside its own inputs
7. `--check-inputs` is left out of stage4.py - its refusal already names each missing file - cost if wrong: one flag to add
8. verify.py's `load_master` is `load_model`, since there is no master here - cost if wrong: none
9. the gate installs each destination's price table with checks/install_prices.py from the cached release, not by running Stage 2 - Stage 2 stays in economicspace - cost if wrong: one more reader of the release's format, checked by sha256
10. checks/composition_range.py takes --catalog, since no folder beside it holds one - cost if wrong: none
11. economicspace's leftover check 6 is its own file, verify_stage2.py, and verify.py leaves economicspace - two files called verify.py that check different things would make every sentence naming one ambiguous - cost if wrong: a rename
12. economicspace's CI gains one step, pytest on tests/ (the adapter and verify_stage2) - the plan leaves verify.yml as it is, but tests nothing runs are not checks - cost if wrong: one step removed
13. check_docs.py reads spacecost's tables through spacevalue's own dependency on it, so the new repository pins spacecost nowhere - cost if wrong: a spacevalue that drops spacecost breaks two checks loudly.
14. rust.yml takes its tables by cloning economicspace and pinning this commit there (sed on the pin in the clone) - a repin rehearsal - cost if wrong: CI red, nothing else.
15. the 60 moved files' blobs in old equal those in economicspace main's tree, so the history split was not rerun after PRs 268/269 merged - cost if wrong: none found, checked by blob id.
16. spaceruns also holds each git-pinned package's files to pip's RECORD - moving the model into a package would have taken it out of the git comparison that guards a run, so an edit to an installed file would have passed unseen - if wrong: a run refuses until the package is reinstalled.
17. both follow the checkout they are given (before or after the split) rather than needing the new one - either merge order works and old commits can still be re-run and re-checked - if wrong: a few lines of code kept longer than needed.
18. a page prints `spacemission/calc.py:N` for the model's lines - `modules/calc.py` no longer holds them - if wrong: one filter line.
19. the gate's catalog in gate_work is a hard link to my copy in W\full, not a 2.5 GB copy - 17-20 GB free - its sha256 is checked after the gate; if wrong: a gate script wrote to my copy, not the user's.
20. requirements-rust.txt's tag is a separately held copy of the spacemission pin, compared by check 7 - pip has no include that adds #subdirectory - if wrong: one more line to change at a repin, and the check says so.
21. check 7 now reads "typed in N places" even wrapped over two lines and credits the nearest package - CLAUDE.md's spacevalue count had been passing on spacecost's - if wrong: a false alarm in the docs check.
22. README and SPARK_SETUP state a Python floor of 3.12, which spacemission's pyproject requires - calc relies on 3.12's compensated sum() - if wrong: someone on 3.11 is refused who would have got other last digits.
23. the Python half of the pair proof is 300 rows for benef/on at cislunar, earth_surface, geo and gto and 100 rows for the other 28 - at 300 it needed about two more hours, and what these pairs test is the seam, not the arithmetic: the Rust half has all 32 at 300 rows and the gate holds Python to Rust - if wrong: a difference that only shows on rows 101 to 300 in Python only.
24. bitsame.py's known gaps are closed in this change - the approved roadmap says "in the next change that re-runs the Rust gate", and this is it - 11 cases RED, then GREEN; the gate's steps that use it are run again with it after the whole gate ends - if wrong: a false difference in a Rust-against-Python comparison, never a missed one.
25. the gate's two failures m3c2b_live and m3c2b_live_flown came while four extra heavy steps of mine ran beside it; one of those died with MemoryError. Both are rerun in venv_gate once the gate ends, and count as failed until they pass - if wrong: a real difference would be mislabelled, which the rerun catches.
26. launchers' "Python 3.11", the package list without spacemission and the Verify label are re-graded Important - this change made each of them false and a person reads them - if wrong: nothing, three lines of text
27. the stale es_core check compares commits, and only two installs from git - a hand-built wheel or a checkout has nothing to compare - if wrong: such a build is still judged by its interface alone, as before
28. es_next/versions.md:276's "thirteen stamps" (27 of 57 by the reviewer's count) is older than this work - left - if wrong: a stale count stays in the history file
29. harnesses that end in a traceback when tables are missing stand, they fail and name the file - if wrong: an uglier message
30. the three flagged heading links stand, older than this work - if wrong: a link opens the page's top
31. the --expect-defect modes on empty input were not tested; the gate's own plants cover them on real input - if wrong: a plant check on an empty folder could pass, which nobody runs
32. runs are held to economicspace 5e334fc; commits after it may change documents only, or the cells are run again - if wrong: a result proved on code that did not ship
33. the push's own rust run is replaced by one against economicspace's new branch, because main there does not run spacemission yet - if wrong: nothing, the run on main comes back once the pull request merges
34. v0.1.0 was moved after its first push - the repository is private and nothing had installed it, and the first release should carry the hooks git will run - if wrong: an install made in that half hour names another commit
35. spaceruns' CI installs the packages economicspace pins - reading the engine's version needs every pin in place, and without it that CI would turn red when economicspace's pull request merges - if wrong: 30 more seconds a run

### Leftovers

- starred-repos' FINDINGS.md line 18 links economicspace's MODEL.md, which moves; one line there after spacemission is public - fixed, and the same dead link in General_Research
- economicspace run.sh comments still say requirements.txt carries two git packages - fixed
- economicspace CLAUDE.md "Adding a destination" should put spacevalue (step 3) before spacemission (step 2) - fixed
- spacemission's rust.yml is red on main until economicspace's pull request merges - ended when economicspace's pull request 270 merged
- spacemission _runtime.py source() docstring was garbled (rewritten with the stale-es_core fix) - fixed
- spacemission tests/conftest.py docstring promises "never in Rust by accident", which nothing there does - fixed
- stage4.py live_folder compares the folder name case-sensitively on Windows - fixed
- rust/es_core/HANDOFF.md and others name two hosts and Windows user folders; already public in economicspace, decide before spacemission goes public - **open by choice**: you chose to publish them as they are
- economicspace's Dockerfile installs no git, which the git+https pins need; older than this work, no Docker here to try it - fixed, and built on GitHub's x86 and ARM machines with git and without it
