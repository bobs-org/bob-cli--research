# Book chapter tasks in book projects — research (`mus`)

## Question

Bryan proposes replacing the single reading task per book with one task per
chapter, each living in a new per-book project note, chained with
`Depends-On` links, and mirrored as a chapter table in the `ref/books/`
note with read / next / blocked states. This should work for ALL book
refs, not only Audible books. Verification is two real books:

1. `bob ref create` with `-f overwrite` on `ref/books/four_thousand_weeks.md`,
   creating its book project.
2. One more book project from a PDF under `~/Sync/var/books/`.

He also wants new glossary terms for `chapter task` and `book project`,
and asks for a critique plus a recommended implementation.

## Verdict

Yes, do it — with five adjustments (each marked **ADJUSTMENT** below).
The core idea is sound: a chapter is the right-sized unit of reading
work, a chain gives the morning walk exactly one `next` chapter at a
time, and a per-book project gives that chain a home that survives
reparent, rename, reread, and scan. But the request as written leaves
three load-bearing choices unspecified, and two of its literal readings
break existing invariants:

* The book-level `^ref` reading task must NOT be deleted. It must become
  the book project's `^prj` line (same `^ref-<slug>` block id). Otherwise
  `reference-parent-is-projected-eagerly`, the ref-task index, `list` /
  `show` / `find` rows, the Reading Board, reparent, rename, and scan all
  lose the one selected live task they join on. Chapter tasks are then
  ordinary resident `#task` rows, not `#ref` rows.
* The chain must be the default, not the only topology. Non-linear books
  (reference, textbooks, essay collections) need an easy escape hatch or
  Bryan will fight the chain on every book.
* `ALL book ref notes` must mean `books` ref_type notes with a chapter
  source, with a clean single-task fallback when no chapters exist. PDF
  books do not have Audible `chapter_info`; they need a PDF-outline
  extractor plus fallback, or the feature ships Audible-only behind an
  "all books" promise.

With those adjustments the design is intuitive (one project per book,
chapters in order, ref note shows where you are), reliable (one identity
join, derived chapter states, idempotent rebuild), and beautiful (a quiet
chapter table in the dossier and a matching project note).

## Current state (observed)

### The example book note

`~/bob/ref/books/four_thousand_weeks.md` today (read in full):

```yaml
status: ready
parent: "[[gtd]]"
type: "[[ref]]"
ref_type: books
title: "Four Thousand Weeks"
id: four_thousand_weeks
source_url: "https://www.audible.com/pd/1250834384"
author: "Oliver Burkeman"
published: 2021-08-10
summary: "Time Management for Mortals"
narrator: "Oliver Burkeman"
duration_minutes: 373
source_pdf: lib/books/four_thousand_weeks.pdf
source_pdf_sha256: 28d13bcb...
pipeline_version: highlights-ref-mvp-3
```

Body is only an H1 plus `![[gtd#^ref-four-thousand-weeks]]` plus an
empty `## Highlights` region. All the content lives in `lib/books/`
(the 2-page Book Dossier PDF) and in `.bob/ref-sources/books/
four_thousand_weeks--e7a784b04dac/` (`source.md`, `audible.json`,
`code.json`).

The single reading task lives in `~/bob/gtd.md`:

```markdown
- [ ] #task #ref [[ref/books/four_thousand_weeks|Four Thousand Weeks]] [fresh:: 2026-12-08] [created::2026-12-08] ^ref-four-thousand-weeks
```

That is the v2 shape described by `glossary:reference-task` and
`glossary:reference-note`: task in the parent, managed embed in the ref
note, `parent:` projected from the task residence per
`decisions:reference-parent-is-projected-eagerly`.

### Audible chapters already exist but are unused for tasks

The dossier route (`docs/highlights-create.md` § Audible, plan
`plan:202612/audible_books_route.md`, epic `bob-cli-w0`) fetches
first-party chapters fail-open behind `highlights.audible.chapters`
(`auto` default, `off` disables) and prints them as a chapter table in
the PDF and in `source.md`. For Four Thousand Weeks the stored
`source.md` lists 22 rows: Opening/End Credits (`front`/`back`), two
`part` dividers, an Introduction, chapters 1–14, an Afterword, an
`Apendix` [sic], and an Excerpt. The plan's payload contract
(`audiobook` article.json) already classifies roles as
`front | part | chapter | back`.

The explicit non-goals of that epic matter here: "Guessing books from
Amazon URLs, a new LISTEN task type, chapter checkboxes, or progress
bars" were deferred (`docs/highlights-create.md`). This proposal
reopens exactly the `chapter checkboxes` non-goal — correctly, in my
judgment, because the plan had no per-chapter work unit at the time.

### PDF books have no chapter pipeline

`bob ref create <file.pdf>` stamps the PDF as-is (`default ref type
papers`; `-t books` overrides). There is no outline/TOC extraction in
`src/native/highlights_ref/` today (searched `toc`, `outline`,
`bookmark`, `chapter` across `create.rs`, `audible.rs`,
`podcast/dossier.rs`, `clip_adapter.rs` — only LaTeX TOC flags for the
Markdown route and podcast-chapter parking, no PDF outline reader).
`pdfinfo` exists on athena but its `-outline` flag is not what this
`poppler` build documents; the Rust side would need a real outline
parser (e.g. `lopdf` document outline / `/Outlines` tree, falling back
to GooCanvas-style heading heuristics only if outline is absent).

`~/Sync/var/books/` is almost entirely PDFs (one `.djvu`, one `.epub`
exception noted). Representative tree: `Intelligence/`, `Math/`,
`Other/`, `Programming/`, plus `pagenums`. No `books/` staging dir;
direct PDF paths are the verification input.

### Project notes and capture

Modern project-note shape (e.g. `~/bob/bob_gtd.md`):

```yaml
type: "[[project]]"
status: wip|done
parent: "[[bob]]"
```

```markdown
- [ ] #task #prj <completion criteria> [created:: ...] ^prj
```

per `docs/projects.md` and `glossary:project-note` /
`glossary:project-task`. `bob projects sync` reconciles `status` from
the `^prj` checkbox; `task reconcile` derives `[?]` Blocked marks.
Capture creates projects via `@route^block-id@` (link none) and
`@route:block-id@` (offer residents as successors); see
`docs/capture.md` grammar 43. That capture path is NOT the right birth
mechanism for book projects — `bob ref create` must own the birth or
chapter tasks and the ref note diverge.

### Governing decisions consulted

* `decisions:reference-parent-is-projected-eagerly` — v2 reference
  lives where its reading task lives; every mover writes task +
  embed + `parent:` in one batch; `bob ref reparent` is the only
  reference-side move. Any design with >1 task per book must still
  nominate exactly one task as the residence owner.
* `decisions:reference-ids-follow-file-stems` and
  `decisions:reference-renames-keep-identity` (partly superseded) —
  `id` follows the note stem (plus `_N` dedupe); the `^ref-…` block id,
  title, `source_url`, dates stay stable across rename. Chapter tasks
  need the same stability story.
* `decisions:projects-block-from-prj-line` (+ `subprojects-inherit`,
  `capture-link-drops-blocking-deps`) — `^prj` Depends-On/date blocks
  every resident with `#prj_is_blocked`; Blocked tasks keep no live
  Task Links under today's Pomodoros. A chained chapter design inherits
  this for free; it also means a blocked `^prj` would freeze the whole
  book, so the `^prj` line must stay unblocked during normal reading.
* `decisions:task-deps-are-depends-on-links` — prerequisites live as
  plain task links on one managed `⛓️ DEPENDS ON:` first-child line;
  `[dependsOn::]`/`[id::]` derive from it. Chapter chains must use
  this line, not fields or embeds.
* `decisions:task-lanes-are-sticky`, `decisions:ready-is-freshness-gated`,
  `decisions:review-walk-is-tiered`,
  `decisions:unblocked-tasks-resurface-as-ticklers`,
  `decisions:unblocked-tasks-are-offered` — only the head unblocked
  chapter should surface in NEW/NEXT/READY/_tickler tiers; completing a
  chapter must offer (not auto-link) its successor.
* `decisions:reference-sources-are-preserved-write-once`,
  `decisions:references-are-ingested-at-birth` — chapter source lists
  belong beside `source.md`/`audible.json`, write-once, with `fetched_at`.
* `decisions:project-cancel-takes-its-work` — canceling the book
  project cancels open chapters; reopening restores untouched rows.
  This is desirable for abandoned books and must be called out in docs.
* `decisions:reference-reading-state-is-derived`-family
  (`docs/ref.md` reading-state table, `legacy_chapter_statuses` zorg
  precedent) — reading state derives from task marks, never stored.
  Chapter states must derive the same way. The zorg precedent
  (`## Chapters` folded into book notes, `legacy_chapters:
  <finished>/<total>`) is the closest prior art and should be cited in
  the plan, but NOT copied: zorg chapters were frozen prose lines,
  these are live tasks.

## Critique

### Is this a good idea?

Yes. Three reasons it earns its complexity:

1. **Chunk size.** A 6h13m / 288-page book is not one unit of work.
   Four Thousand Weeks has ~16 real chapters of 13–33 min each —
   exactly Pomodoro-sized. One task per book can only be `ready` for
   months; per-chapter tasks move through NEW → NEXT → READY → done
   and give the walk something truthful to show.
2. **Ordering without nagging.** A Depends-On chain means the walk
   shows one `next` chapter and hides the rest as Blocked. No manual
   sequencing, no "which chapter am I on" note.
3. **A home for reading work.** Today the book's task lives in
   `gtd.md` next to everything else. A book project collects the
   chain, future annotation follow-ups (which already default to the
   reading task's residence per `docs/highlights-ref-sync.md`), and
   the book's own notes in one place.

### What could go wrong (and the adjustments)

**1. Task-count explosion.** Four Thousand Weeks becomes ~16 tasks
plus a `^prj`. A 40-chapter history book plus three rereads is 120+
tasks in the vault. Mitigation is built into the chain: only the head
is unblocked, so only one chapter per book walks at a time. Still,
`bob ref tasks`, the Reading Board, and `]s` counts must roll chapters
up per book (one row per book, `ch 4/16` style) or the queues become
unreadable. **ADJUSTMENT 1:** require rolled-up counts in every queue
surface as part of the MVP, not as follow-up polish.

**2. Project proliferation.** One project per book means dozens of
projects over a year. That is fine IF book projects are cheap and
quiet: no `scheduled` date on `^prj` (a date would freeze the book via
`#prj_is_blocked`), no dashboard noise, and a clear abandon path
(cancel the project per `project-cancel-takes-its-work`). **ADJUSTMENT
2:** book `^prj` lines carry no date and no Depends-On of their own
during normal reading; docs state the cancel-to-abandon flow.

**3. The literal reading breaks identity.** "A single task for each
chapter instead of a single task for the entire book" plus "the actual
ref task should be a project task" can be read as: delete the `^ref`
task, mint N chapter `#ref` tasks. That breaks the one-selected-live-
task contract (`multiple_open_ref_tasks`, `orphan_ref_task`,
`open_ref_without_task` diagnostics; `task` field in `list`/`show`/
`find` JSON; Reading Board; reparent; rename). **ADJUSTMENT 3
(load-bearing):** keep exactly one `^ref-<slug>` task per book and
make it the `^prj` line. Chapter tasks are ordinary `#task` residents
with their own stable block ids. The ref note embeds the `^prj`
exactly as today (`![[<project>#^ref-<slug>]]` — note: target is now
the project note, so `parent:` becomes the book project, and the old
`gtd` task moves).

**4. Strict chains punish non-linear reading.** Textbooks, essay
collections, and "read ch. 3 first" books do not want a total order.
**ADJUSTMENT 4:** ship the chain as the default with a
one-gesture escape: deleting one Depends-On line unblocks that chapter
(standard dep semantics, no special casing), plus document a
`--no-chain` (or config) for reference-style books at birth. Do not
invent a second edge type.

**5. "ALL book ref notes" needs a chapter-source ladder, not a wish.**
Audible gives chapters; PDFs may or may not have outlines; Markdown
books filed with `-t books` have headings. **ADJUSTMENT 5:** define
the ladder explicitly — Audible `chapter_info` (roles filtered, see
below) → PDF outline (`/Outlines`, top-level, deduped, capped) →
Markdown H1/H2 fallback for `-t books` Markdown → single-chapter
fallback ("Read <Title>" as the only chapter task, i.e. today's
behavior inside a project). A book with no chapters is a book project
with one chapter task, never a failure.

### Alternatives considered

* **Chapter checklist inside the single task (reqs/drawer).** Cheapest,
  but reqs are met/moot with their owner (`decisions:task-reqs-are-
  met-with-their-task`), never carry Blocked/freshness/decay/schedule
  independently, and never walk. Rejected: it looks like progress
  without behaving like work.
* **Chapter note bullets (no tasks).** Good for a table of contents,
  useless for planning today, linking under Pomodoros, or resurfacing
  as ticklers. Rejected for the same reason.
* **One task with a progress field (`ch 4/16`).** Requires a new
  writer surface, a new derivation, and new Board logic, yet still
  cannot block chapter 5 on chapter 4 or link chapter 4 under a
  Pomodoro. Rejected: more machinery, less behavior.
* **Each chapter its own `#ref` reference.** Tempting (each chapter
  gets highlights?) but wrong: there is one PDF, one marker, one
  `source_url`, one `id`. Splitting identity multiplies dedupe,
  rename, reread, and scan edge cases by N. Rejected.

## Recommended design

### A. Identity: the `^prj` IS the `^ref` task

New book birth (`bob ref create`, all book routes) creates:

* `ref/books/<stem>.md` — unchanged shape, except `parent:` names the
  book project and the managed embed points at the book project's
  `^ref-<slug>` line.
* `<books-project-dir>/<stem>.md` (name TBD — see open question) with:

```markdown
---
type: "[[project]]"
status: wip
parent: "[[<birth-parent>]]"   # today's -P value, e.g. gtd
book_ref: "[[ref/books/<stem>]]"
---

- [ ] #task #prj #ref [[ref/books/<stem>|<Title>]] [fresh:: ...] [created::...] ^ref-<slug>
- [ ] #task Read <Chapter 1> ... ^ref-<slug>-c01
    - ⛓️ **DEPENDS ON:** (none — first chapter has no line, or an empty line; prefer no line)
- [ ] #task Read <Chapter 2> ... ^ref-<slug>-c02
    - ⛓️ **DEPENDS ON:** [[<project>#^ref-<slug>-c01]]
...
```

Consequences, all intended:

* Every existing consumer keeps working: the ref-task index finds one
  live `^ref-<slug>`, `parent:` projection moves the project pointer,
  `bob ref reparent` moves the `^prj` (residence rule unchanged),
  rename keeps `^ref-…` per `reference-ids-follow-file-stems`,
  `list`/`show`/`find` rows keep their `task` join, and the Reading
  Board keeps one row per book.
* `bob projects sync` sees a normal project; canceling it cancels open
  chapters (abandon-book flow); reopening restores untouched chapters.
* The `^prj` line carries `#ref` (like today) so reading-type
  derivation (`plan.reading_type` per `glossary:task-type`) keeps
  working. Chapter tasks do NOT carry `#ref`; they inherit the book
  project's reading type or the lane default. This avoids the
  `multiple_open_ref_tasks` diagnostic and keeps `#ref` meaning "the
  book's reading task".
* Block ids for chapters must be stable across overwrite/reread:
  `^ref-<slug>-cNN` (zero-padded, birth order). Never restamp on
  rename (rename keeps block ids); on reread (`__vN`) the new reading
  gets its own project + chapter id family (`-vN` suffix parallel to
  `^ref-<slug>-vN`). On overwrite, preserve existing chapter task
  marks and only add/remove rows for added/removed chapters (match by
  normalized title + order, never by row position alone).

Why not make chapters `#ref` too: the index, diagnostics, Board, and
`ref today` selection all assume one selected live reading task per
ref (`docs/ref.md` selection rules). Two `#ref` tasks per book would
need a new selection rule, new diagnostics copy, and Board changes
for zero behavioral gain — chapters never need their own PDF marker.

### B. Chapter sources (the ladder)

1. **Audible books.** Use the already-fetched `chapter_info` roles
   from `audiobook/chapters.rs`. Include `role == chapter` plus the
   Introduction/Afterword/Appendix-shaped rows (they arrive as
   `chapter` in practice; verify against the fixture's 22-entry list).
   Exclude `front` (Opening Credits), `back` (End Credits, Excerpt
   previews), and `part` dividers (render parts as muted group headers
   in the ref note, not as tasks). Trimmed titles, order preserved.
   Four Thousand Weeks yields ~16 chapter tasks — confirm exact count
   in implementation against `audible.json`.
2. **PDF books (local file, PDF URL, arXiv with `-t books`).**
   New extractor: read `/Outlines` via the existing Rust PDF stack
   (prefer whatever `stamp`/`sync` already links; add `lopdf` only if
   no outline reader exists). Take top-level outline entries in order,
   dedupe, drop empties, cap (suggest 60; above that, keep first 60
   and file a warning — textbooks with 400 subsections must not mint
   400 tasks). If no outline, fall back to single-chapter. Record the
   extractor choice + count in the write-once source store beside
   `audible.json`/`source.md` (extend, don't fork, the store per
   `reference-sources-are-preserved-write-once`).
3. **Markdown books (`-t books` on Markdown).** Use H1/H2 headings in
   order with the same dedupe + cap. Cheap and predictable.
4. **Fallback.** One chapter task named `Read <Title>` (no Depends-On).
   Behavior inside a project equals today's single task, so "ALL book
   notes" never fails a birth for lack of chapters.

In every case the chapter list (titles + order + source + `fetched_at`)
is write-once source data. Overwrite re-reads chapters and diffs by
normalized title; a chapter that disappears keeps its closed task as
history but loses its Depends-On edge (standard dep-line edit, not a
delete — preserve the Work Log).

### C. Birth, flags, and project placement

* `bob ref create <book-target> -P <parent>` today files PDF + note +
  one task in `<parent>`. New behavior for `ref_type == books` (all
  routes, including `-t books` on PDF/Markdown): additionally create
  the book project UNDER `<parent>` (project's `parent:` = birth
  `-P`), move the `^ref` task onto the `^prj` line, and file chapters
  as residents. `-P` keeps its meaning (where the book lives in the
  tree); add `--book-project <NOTE>` only if a collision or custom
  placement is needed — do not add a second parent flag by default.
* Explicit `-P`/`-t` on overwrite keep today's refusal semantics
  (differing explicit values refuse before fetching). `-k` (keep
  intake) queues the PDF; chapters + project file at scan time, not
  create time — same transaction as the reading task today.
* Capture jobs and Keep pulls (`ingest_url`) share the dossier builder
  and must share the book-project builder too (one function, not two
  call sites with copies).
* `-d` dry run prints: project path, chapter count + first/last titles,
  chain shape, and `writes: none`. This is where Bryan judges beauty
  before committing.

Open naming question (for the implementer, not this report): book
project path. Candidates: `prj_books/<stem>.md` (keeps projects
together, short links) vs `<birth-parent>_books/<stem>.md` vs vault
root `<stem>.md`. Constraints: must not collide with `ref/books/
<stem>.md` id rules, must survive `bob ref rename` (rename the project
note too? or keep project stem stable and only rewrite its
`book_ref`? — recommend: rename both, preserving both block-id
families, in one transaction), and must be discoverable by `bob
projects list`. I favor `prj_books/<stem>.md` for uniformity but leave
the final call to the plan after a vault-collision check.

### D. The chain

* Chapter `c01` has no Depends-On line. Chapter `cNN` (N>1) has one
  line linking `c(N-1)` only — a total order at birth.
* Standard dep semantics do the rest: a chapter is Blocked `[?]` while
  its predecessor is open; closing `c01` unblocks `c02`, which
  resurfaces as a tickler per
  `decisions:unblocked-tasks-resurface-as-ticklers` and is offered
  (not auto-linked) per `decisions:unblocked-tasks-are-offered`.
* No `scheduled` dates on chapters at birth (Bryan schedules by hand
  if he wants); no Depends-On on `^prj` (else the whole book freezes
  per `projects-block-from-prj-line`).
* Freshness: stamp chapters at birth like any new task (capture `%f`
  semantics: fresh Next). Do not pre-stamp the whole chain fresh —
  only the head needs to walk; Blocked rows don't walk anyway.
* Successor offers on chapter close should name the next chapter
  (natural via the unblock path; confirm copy in implementation).

Escape hatch: deleting a chapter's Depends-On line makes it
immediately readable (parallel reading); `bob ref` never rewrites an
authored dep-line deletion except on overwrite-diff (and then only to
repair a dangling link, never to re-impose order). Document this in
one paragraph; it is the whole non-linear story.

### E. The ref note `## Chapters` section

Derived, never stored — same principle as reading state. Rendered at
`sync`/`create` time inside the managed Highlights body (so hand prose
above/below is preserved), from the live marks of the chapter tasks:

```markdown
## Chapters

| # | Chapter | Status | Time |
|---|---------|--------|------|
| 1 | Introduction: In the Long Run, We're All Dead | ✅ Read | 18 min |
| 2 | 1. The Limit-Embracing Life | ▶️ Next | 30 min |
| 3 | 2. The Efficiency Trap | ⛔ Blocked | 30 min |
...
Part I: Choosing to Choose (muted group row, no task)
...
*4 of 16 chapters read · next: 1. The Limit-Embracing Life*
```

Rules:

* Status mapping reuses the reading-state marks: `[x]` → Read,
  `[*]`/`[/]` → Next/WIP (display `Next`), `[?]` → Blocked, else
  Ready-but-blocked → Blocked. The three requested states
  (read / next / not-ready) map onto derived marks; do NOT invent a
  stored chapter-status field (would fork
  `decisions:task-status-is-derived`).
* Each chapter title links to its task (`[[<project>#^ref-<slug>-cNN]]`)
  so a tap in Obsidian lands on the actionable row. Time comes from
  Audible `length_ms` or is omitted for PDF books without durations
  (never guess page counts as durations).
* Part dividers print as muted group rows (no checkbox, no link).
  `front`/`back` rows are omitted (credits/excerpts are not reading
  work).
* Progress line (`N of M read · next: …`) is the beautiful bit — one
  line, always current, no manual updating.
* With zero chapters (shouldn't happen post-fallback) omit the section
  exactly like the dossier omits an empty chapter table today.

### F. Lifecycle coverage (the unglamorous half that decides reliability)

* **Reading state stays book-level.** `reading_state` derives from the
  `^prj`/`^ref` mark only. Chapters do not feed it (else a half-read
  book flickers between `started`/`queued`). `blocked` overlay reads
  the `^prj` line as today.
* **`list`/`show`/`find`:** one row per book (unchanged), plus
  additive `chapters: {total, finished, next_block_id}` in JSON and a
  `ch <f>/<t>` chip in human rows. Never one row per chapter — that
  would 16× the library output for Bryan's first book.
* **Reading Board / Bob Refs:** book rows gain a progress bar or
  `ch f/t` suffix and keep one tap target (the book). Chapter drill-
  down, if any, is a second screen, not a denser first screen.
* **`bob ref today`:** links the `^prj` (book) task as today (unchanged
  semantics: the book is what you read today; the chapter chain decides
  which chapter is Next inside the project).
* **Reparent:** moves the `^prj` (= `^ref` task) per the residence
  rule; chapters ride along as residents (no per-chapter moves, no new
  rule, no twin-protocol change — the JS twin already moves residents
  by note). Scan backstop unchanged.
* **Rename:** stem change re-keys `id` + bundle paths per
  `reference-ids-follow-file-stems`; `^ref-…` family unchanged;
  project note rename (if adopted) happens in the same transaction
  with inbound-link rewrite.
* **Reread (`-f`) / overwrite (`-f overwrite`):** reread mints a new
  `__vN` ref + new project + new chapter family (never inherits
  marks/audio — matches today's audio rule). Overwrite diffs chapters,
  preserves marks/logs, repairs dangling dep links, moves authored
  prose to `ref_history/` per today's overwrite contract.
* **Scan/doctor:** chapter tasks are ordinary tasks — no new intake
  path. `doctor` gains at most one row (chapter-chain health: dangling
  dep links, missing project) — warn, don't fail.
* **Capture/Keep/Mac:** no new link kinds; chapters are linked by
  plain `[[project#^block]]` task links like any task. The Mac Refs
  inspector can show `ch f/t` from the existing row fields without a
  protocol change.

### G. Verification plan (concrete)

Book 1 — Four Thousand Weeks (Audible, chapters known):

```bash
bob ref create https://www.audible.com/pd/1250834384 -P gtd -d   # preview: project path + 16 chapters + chain
bob ref create https://www.audible.com/pd/1250834384 -P gtd -f overwrite
```

Expect: same `ref/books/four_thousand_weeks.md` stem/id, `parent:`
now the book project, embed retargeted, `^ref-four-thousand-weeks` on
the `^prj` line, ~16 chapter tasks chained, `## Chapters` rendered,
`list`/`show`/`find` green, `bob projects list` shows the book, walk
shows exactly one Next chapter. Rollback is the pre-verify commit
(`bob ref` commits per reference; keep the SHA).

Book 2 — PDF with a real outline (recommended:
`~/Sync/var/books/Intelligence/Cognitive Science/Algorithms to Live
By: The Computer Science of Human Decisions - (Christian &
Griffiths) .pdf` — 288 pp, 2.5 MB, 11 well-known chapters, thematically
adjacent to Four Thousand Weeks, small enough to verify quickly):

```bash
bob ref create "~/Sync/var/books/Intelligence/Cognitive Science/Algorithms to Live By: The Computer Science of Human Decisions - (Christian & Griffiths) .pdf" -t books -P gtd -d
bob ref create "~/Sync/var/books/Intelligence/Cognitive Science/Algorithms to Live By: The Computer Science of Human Decisions - (Christian & Griffiths) .pdf" -t books -P gtd
```

Expect: `ref/books/algorithms_to_live_by.md` (stem per `-t books`
naming) + its project + outline-derived chapters, or a clean
single-chapter fallback with a warning if the PDF has no usable
outline. Bryan cancels this project after verifying (per the request),
so the cancel-to-abandon path gets exercised for free — confirm open
chapters cancel with it and reopen restores untouched rows.

Why this PDF over the alternatives: Goodfellow Deep Learning and
Russell/Norvig AIMA are 700–1000 pp reference texts (wrong shape for a
chain default and slow to verify); the Math texts are dense and long;
`On Intelligence` (809 KB) is tempting but short enough that a chain
adds little; Algorithms to Live By is the rare verification book Bryan
may actually want to read, with narrative chapters that fit the chain.

### H. Docs and gates

* `docs/ref.md`, `docs/highlights-create.md`,
  `docs/highlights-ref-sync.md`, `docs/projects.md`,
  `docs/task-dependencies.md` (chain pattern), plus the `docs/reference/
  configuration.md` row if a `--no-chain` / `highlights.books.chapters`
  switch ships.
* `just check`, `just fmt`, `just docs-check`, and the web-clip adapter
  gate if the dossier template changes (it shouldn't — chapters table
  already exists in the PDF; only the note-side table is new).
* Golden vectors for: birth (Audible/PDF/Markdown/fallback), chain
  edges, `## Chapters` rendering (all three states + parts), overwrite
  diff (add/remove/rename chapter), reread family, reparent, rename.

## Proposed glossary terms (drafts for `sase_memory_write`)

### Chapter task

> **Chapter task.** An ordinary (non-`#ref`) `#task` resident of a
> book project, one per chapter of the book, chained so each depends
> on the previous chapter's task. The first chapter has no
> prerequisites; every later chapter stays Blocked until the chapter
> before it closes. Closing a chapter offers (never auto-links) the
> next one. Chapter tasks carry stable `^ref-<slug>-cNN` block ids,
> no dates at birth, and no `#ref` tag — the book's single `#ref`
> reading task lives on the project's `^prj` line. The ref note's
> `## Chapters` table derives read / next / blocked states from these
> tasks' live marks; nothing about chapter progress is stored in the
> ref note. Deleting a chapter's Depends-On line reads that chapter
> out of order with no other ceremony.

### Book project

> **Book project.** The project note owned by one `books` reference,
> created when the book reference is created. Its `^prj` completion
> criterion is finishing the book, and its `^prj` line IS the book's
> `^ref-<slug>` reading task (same block id, same `#ref` tag), so the
> reference's parent, embed, and identity joins keep working unchanged.
> Its residents are the book's chapter tasks plus any annotation
> follow-ups (which default to the reading task's residence). It carries
> no scheduled date and no `^prj` dependencies during normal reading so
> the chain — not the project — gates progress. Canceling it abandons
> the book (open chapters cancel with it); reopening restores untouched
> chapters. Reparenting the book moves the `^prj`; renaming the book
> preserves the whole `^ref-…` block-id family.

## Open questions for the lead / plan

1. Book project path (`prj_books/<stem>` vs other)? Needs a vault
   collision check before the plan cites it.
2. Chapter cap for outline books (suggest 60) and PDF-outline crate
   choice (reuse vs add)? Needs a spike, not a guess.
3. `--no-chain` flag vs config vs docs-only escape hatch? Recommend
   flag at birth + freehand dep-line deletion after; confirm with Bryan.
4. Board/Refs `ch f/t` presentation (suffix vs progress bar)? Needs
   the taste-sensitive pass Bryan asked for — mock in the plan's
   verification PNG, not in prose.
5. Migration for the ~1 existing book (Four Thousand Weeks is the only
   `ref/books/` note today)? Overwrite covers it; no backfill script
   needed unless more books land before the feature ships.

## Sources checked

* Vault: `~/bob/ref/books/four_thousand_weeks.md`, `~/bob/gtd.md`
  (`^ref-four-thousand-weeks`), `~/bob/bob_gtd.md` (modern `^prj`
  shape), `~/bob/prj_gtd.md` (legacy zorg shape, contrast),
  `~/bob/lib/books/four_thousand_weeks.pdf`,
  `~/.bob/ref-sources/books/four_thousand_weeks--e7a784b04dac/
  {source.md,audible.json,code.json}`, `~/Sync/var/books/` tree,
  `pdfinfo` on the Algorithms to Live By PDF.
* Repo: `src/native/highlights_ref/{audible.rs,create.rs,
  podcast/dossier.rs,clip_adapter.rs}`, `docs/{ref.md,
  highlights-create.md,highlights-ref-sync.md,projects.md,
  capture.md}`, plan `plan:202612/audible_books_route.md`, epic
  `bob-cli-w0` (read via `sase bead read`, closed).
* Memory: `decisions` roster + full reads of
  `reference-parent-is-projected-eagerly`,
  `projects-block-from-prj-line`, `task-deps-are-depends-on-links`,
  `reference-ids-follow-file-stems`, `reference-renames-keep-identity`;
  `glossary:{project-note,project-task,reference-note,
  reference-task}` (+ linked depths).
* Not consulted (deliberately): peer swarm reports (`__cdx`,
  `__cld`, `__grk`) — per the isolation instruction. Any convergence
  with them is independent.
