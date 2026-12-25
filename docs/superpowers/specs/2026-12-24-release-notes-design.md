# The older release notes: design

Status: **approved by the user on 2026-12-24 and built the same day** as
economicspace's master v1.106.0. Sizes and link counts below were measured on
`main` at `0ef076d`, before it. What came out differently:

- `versions.md` is 98 KB, not about 80: each link to the tag is a full address.
  Tracked bytes are 0.81 MB, not 0.79.
- 43 of the 44 links moved. spaceruns' README means the live file, so it stays.
- Three releases (master v1.67.0, v1.37.0, v1.25.0) had no line in the Releases
  table and got one.
- Stage 4's current entry (calc 1.50.0) is kept beside the other three.
- The `economicspace-pipeline` skill, which the end of this page leaves for
  later, was updated the same day.

## Intent

`versions.md` (1,143 KB) and `LESSONS.md` (355 KB) are two thirds of the 2,205 KB
economicspace still tracks. Nearly all of it is finished history. It should stop
being in the way of the people and tools that read the current project, and no
word of it may be lost.

**Not goals:** rewriting, shortening or re-sorting old notes; making the
download of the whole repository smaller (see "What this does not do").

**It would have failed if:** a superseded number can no longer be found, a link
that works today stops working, or writing a release note gets harder.

## What was measured

- **Old notes are already frozen in practice.** Of the 97 changes to
  `versions.md` on `main` since 2026-10-20, only two changed more than one finished
  section. Both were this month's splits, repointing links after files moved.
  `LESSONS.md` has been frozen since 2026-10-17 and changed three times, for the
  same kind of reason.
- **The notes lean on the project as it was.** The old sections and `LESSONS.md`
  hold about 100 links to `README.md`, to each other and to logs, and about 160
  to headings on their own page.
- **They are used through links.** README points into old sections 20 times. Four
  other repositories point at the two files 44 times: spacemission 21,
  spaceruns 14, spacecost 8, starred-repos 1.
- **GitHub shows both pages and their links work today**, a few seconds late
  because of their size. The same link into an old tag was tried in a browser:
  it opens at the right heading, and links inside that page open the project as
  it was at that tag.

## Approaches

| | what it is | for | against |
|---|---|---|---|
| **1. A tag** (recommended) | mark today's commit `notes-v1.105.0`, delete the finished sections from `main`, point links at the tag | nothing is copied, so nothing can be copied wrongly; every link inside the old notes keeps working as written; no new repository to look after; one tag to repeat it | GitHub's search box covers `main` only; an old note can no longer be edited, only corrected by a new one |
| 2. A new repository, `spacehistory` | the same text moved to a repository of its own | searchable on GitHub, still editable | links from the old text to README and logs must be rewritten, and will break again as README changes; one more thing to maintain, for text that never changes |
| 3. By owner | Stage 4's changelog to spacemission, population detail and matrices to spaceruns, the rest stays | each part sits beside its subject | moves about 190 KB of 1,498; the release notes, the largest part, have no single owner; cuts through the links between the parts |

Approach 1 gives the same saving as 2 with much less to go wrong. The splits so
far made new repositories because code was moving that others use and change.
This is finished text that nobody changes.

## What stays, what leaves

| `versions.md` keeps | size |
|---|---|
| Current versions; how the version numbers work, with the table of stamps that moved no number | 17 KB |
| **Releases**: the one-line list of 136 releases, each linked to its full note | 36 KB |
| Full notes from master v1.101.0 on, the last release that moved a number | 16 KB |
| The Stage 1 to 3 changelog headings, each with the entry for its current stamp | 7 KB |
| The sampling rule, repository history, a short contents list | 5 KB |

So `versions.md` goes from 1,143 KB to about 80 KB, and what is tracked from
2,205 KB to about **790 KB**. You can still search the one-line list in the
checkout to find which release did something, then open its full note.

| leaves `main`, stays at the tag | size |
|---|---|
| 133 older release notes, and the summary of the earliest releases | 786 KB |
| Stage 1, 2 and 4 changelog entries up to the current stamps, and Stage 1's own history | about 136 KB |
| Campaign population detail, cost matrices, runtime history, scale curves | 131 KB |
| `LESSONS.md`, whole | 355 KB |

The rows are rounded; the plan's first step is to write down the exact list.

## How it works afterwards

- **To read an old note:** follow its link, or search all of them offline:
  `git grep -n WORD notes-v1.105.0 -- versions.md LESSONS.md` (0.1 s). CLAUDE.md
  and the top of `versions.md` say so.
- **To write a release note:** as today, in the same file and under the same
  headings.
- **A correction to an old number** goes in the note of the release that finds
  it, naming the old one.
- **When the file passes 250 KB**, tag again and cut again. That is the whole
  procedure, and CLAUDE.md gets one line for it.
- **The text cannot be lost with the tag.** The tagged commit is part of
  `main`'s own history. If someone deleted the tag, links would break and the
  new check below would fail, but the notes would still be there.

## Changes

1. **economicspace** (master v1.106.0, no stamp and no number moves): push the
   tag; cut the two files; repoint README, CLAUDE.md, and the one-line list.
   CLAUDE.md's "the account of how it was learned" points at the tag.
2. **A new docs check** in `verify_docs.py`: every link to a `notes-` tag names a
   heading that exists in that file at that tag, read with `git show`. A missing
   tag is a failure that says how to fetch it, never a pass. `verify.yml` fetches
   the tag, since its checkout brings none.
3. **spacemission, spaceruns, spacecost, starred-repos**: the 44 links change
   `main` to `notes-v1.105.0`; the heading part is unchanged. Documents only, so
   no release and no repin.

Order: tag first, then the four link changes, then the cut. No link is broken at
any moment, whichever merge happens last.

## Proof

- The files at the tag have the same git hashes as on `main` just before the cut.
- Every section of the old `versions.md` is accounted for: kept word for word, or
  on the list of what left. A script compares the two and prints both lists.
- Every link into the old notes, in all five repositories, resolves to a heading
  at the tag. The new check is first fed a wrong heading and a missing tag, and
  must fail on both.
- `verify_docs.py`, the tests and each repository's CI pass.

To undo it: `git checkout notes-v1.105.0 -- versions.md LESSONS.md`.

## What this does not do

- **A full clone stays the same size** (about 11 MB), because git keeps history.
  That is true of all three approaches. What shrinks is the project you open,
  search and hand to a tool.
- **A ZIP download or a shallow clone** no longer includes the old notes; the
  link at the top of `versions.md` leads to them.
- The `economicspace-pipeline` skill in Hermes_Skills still describes the layout
  before the splits. It is better updated once, after this.

## Calls I made

- `versions.md` keeps full notes from v1.101.0, because that release explains
  today's results. Cost if wrong: move the line, a few KB either way.
- `LESSONS.md` leaves whole. CLAUDE.md already holds each rule in a line or two.
  Cost if wrong: one command brings it back.
- The one-line list of releases stays complete, although at 36 KB it is the
  largest thing left in the file. It is the map to everything else.
