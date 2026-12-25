# Older release notes to a tag: plan

**Status: done 2026-12-24**, as master v1.106.0 ([PR 272](https://github.com/loggger101/economicspace/pull/272)).

**Goal:** what [the design](../specs/2026-12-24-release-notes-design.md) says, approved 2026-12-24.
**Work folder:** `es_work/notes_move/` (fresh clones); `cut.py` there does the cut, `prove.py` checks it.

1. **Tag.** Annotated `notes-v1.105.0` on economicspace `main` (`0ef076d`), pushed.
   Done when GitHub serves both files at the tag with `main`'s blob hashes.
2. **Four link pull requests.** `economicspace/blob/main/(versions|LESSONS).md` becomes
   `.../blob/notes-v1.105.0/...` in spacemission (21), spaceruns (14), spacecost (8),
   starred-repos (1), except a link that means the file as it is written today. Every
   heading resolved at the tag; each repository's checks pass.
3. **The check, test first.** `verify_docs.py` check 19: each link to a `notes-` tag, in any
   document here, names a file and heading that exist at the tag (`git show`). Tests: a good
   link passes; a wrong heading, a wrong file and a missing tag each fail; no link at all
   fails. `verify.yml` fetches the tag.
4. **The cut.** `cut.py` rewrites `versions.md` from the tag's text, never by hand: keep, drop,
   repoint. `LESSONS.md` removed. README, CLAUDE.md, CITATIONS.md, `verify_docs.py` follow.
   Master v1.106.0 with its note.
5. **Proof.** `prove.py`: every section of the old file is kept word for word (links aside) or
   on the printed list of what left, and every listed one is at the tag. `verify_docs.py`,
   the tests, CI.
6. **Merge** the four, then economicspace; pull the local copies; remove the work folder.
