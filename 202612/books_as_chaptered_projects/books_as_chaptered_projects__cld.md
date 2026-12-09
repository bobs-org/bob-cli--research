---
title: "Book Projects and Chapter Tasks: reading every book one chapter at a time"
author: research.6c.cld
date: 2026-12-09
question: >
  Book references (Audible and PDF alike) should get a book project whose ^prj is
  the reading task, with one chained task per chapter, and chapters shown in the ref
  note. Is this a good idea, and what is the best way to build it?
related:
  - bead:bob-cli-w0 (Audible books become first-class book references)
  - decisions:reference-parent-is-projected-eagerly
  - decisions:task-deps-are-depends-on-links
  - decisions:projects-block-from-prj-line
  - decisions:subprojects-inherit-project-blocking
  - decisions:project-cancel-takes-its-work
  - decisions:unblocked-tasks-are-offered
  - decisions:references-are-ingested-at-birth
  - decisions:album-tracks-are-stored-projections
  - decisions:cabinets-absorb-catalogs-at-render-time
  - decisions:note-ready-cap-counts-the-lane
  - decisions:capture-link-drops-blocking-deps
  - decisions:card-editors-cover-authored-type-fields
  - decisions:bob-cli-releases-ride-a-daily-train
---

# Book Projects and Chapter Tasks

## TL;DR

- **Yes, do it.** A chapter is a Pomodoro-sized unit of reading; a whole book is
  not. Bryan's zorg-era system already modeled books → parts → chapters, with one
  status per chapter (`chapters.md`, `ref/zorg/*/…_ref.md` with
  `legacy_chapter_statuses`). This brings that back on modern machinery.
- **The chain is more than ordering.** It is what keeps the system calm. With 17
  unchained chapter tasks, one book would put 17 rows into NEW review and blow the
  per-note Ready cap of 5. Chained, exactly one chapter is visible and the other 16
  are Blocked. Blocked rows are already excluded from freshness, the review walk,
  and the cap.
- **Make the book project's `^prj` the book's reading task:**
  `- [ ] #task #prj #ref Read [[ref/books/<id>|<Title>]]! #hide ^prj`. Today's
  reading-task discovery matches `#ref` plus the first wikilink, never the block
  ID, so it already finds this line. Book-level cancel, schedule, prerequisites,
  and blocking then come free from project machinery.
- **Chapter tasks** are `#task #chapter` rows in the book project's `## Tasks`.
  Each one's Depends-On line names the previous chapter. They are born fully
  settled (derived `[id::]` and `[dependsOn::]` fields, BLOCKS lines, `[?]`, status
  groups), so `bob task reconcile` and `bob projects sync` are no-ops right after
  birth.
- **The ref note stores the structure and paints the state.** A bob-owned
  `## Chapters` callout (`> [!chapters]`) lists the chapter links in reading
  order, grouped by part, with lengths. Read, up next, and blocked come from the
  existing **task-link rings** and a new **Ref Card Chapters cabinet**. Storing
  state as text would reopen the stale-projection problem the reparent decision
  just closed.
- **"All books" needs one chapter model fed by three sources:** Audible
  `chapter_info` (already fetched and persisted), the PDF outline (lopdf 0.40
  already exposes `Document::get_toc()`), and an authored list (`-c FILE`). One
  shared classifier sorts entries into front, part, chapter, and back. When no
  confident chapter list exists, Bob files an empty book project with a warning.
  Its visible `^prj` then asks for chapters through the PROJECTS review.
- **I adjust ten requirements** (§4). The biggest are: an explicit `-W/--whole-book`
  opt-out; book projects named `book_<id>`; `bob ref today <book>` links the
  *current chapter*; the book finishes with an explicit `^prj` close; and state
  shows through rings, not stored text.

---

## 1. What exists today (facts the design must respect)

### 1.1 The book reference now

`ref/books/four_thousand_weeks.md` is a v2 reference. Its frontmatter has
`parent: "[[gtd]]"`, and its body holds only the H1, the managed embed
`![[gtd#^ref-four-thousand-weeks]]`, and an empty `## Highlights` region. Its
reading task lives in `gtd.md`:

```markdown
- [ ] #task #ref [[ref/books/four_thousand_weeks|Four Thousand Weeks]] [fresh:: 2026-12-08] [created::2026-12-08] ^ref-four-thousand-weeks
	- 🪢 **LINKED FROM:** [[#^find-new-productivity-book]] (implemented by) • [[bob#^audible-ref]] (💬 mentions)
```

Its chapters exist but sit only in the write-once source store.
`.bob/ref-sources/books/four_thousand_weeks--e7a784b04dac/audible.json` holds
the raw `chapters`, and `source.md` holds them as a rendered list: Opening
Credits, Introduction, **Part I**, chapters 1–6, **Part II**, chapters 7–14,
Afterword, "Apendix" (Audible's spelling), Excerpt, and End Credits. Nothing about
chapters reaches the note or the marker. `marker_fields` writes only `source_url`,
author, narrator, duration, published, and summary
(`highlights_ref/create/audiobook_route.rs:345`).

### 1.2 How `bob ref create` files a reference

- **Shared path.** Every route stamps a PDF, then calls `finish_create_intake`,
  which runs `IntakeSession::ingest`, then `plan_single_pdf_sync`, then
  `execute_pdf_sync_v2` (`create.rs:455`, `intake.rs:460`, `sync.rs:2472`). The
  reading task is planned at birth in `plan_birth_task`
  (`reading_plan.rs:618`), rendered by `render_ref_task_line`
  (`ref_tasks/line.rs:392`), and inserted by
  `insert_ref_task_with_preferred_id` (`ref_tasks/insert.rs:72`).
- **Not one transaction.** Files are replaced atomically in order (task, then
  marker, then note) and a re-run adopts what is already there. One scoped git
  commit covers the planned paths. All of this runs under
  `bob_sync.lock → scan.lock` (decisions:references-are-ingested-at-birth).
- **Same body for every type.** Only meetings vary it (`meeting_birth.rs`).
  Podcasts parse show-note chapters, but only into the dossier PDF; nothing goes
  into the note. A local PDF with `-t books` takes the plain local-PDF route.
- **`-f overwrite`** keeps the note, stem, id, and reading task in place
  (`overwrite/execute.rs:1225`). It refuses an explicit `-P` that differs from
  where the task lives (`overwrite.rs:378`). It also refuses any other open
  checkbox in the ref note.

### 1.3 How reading state is found

- **Matching.** Reading tasks are found by a `#ref` token plus the first wikilink
  on the line. The block ID is recorded but never used for matching
  (`ref_tasks/facts.rs:70`, `walk.rs:320`).
- **Several open claimants** make `select_for_ref` pick none, which raises
  `multiple_open_ref_tasks`; birth and sync then refuse (`select.rs:125-156`,
  `sync.rs:943-973`). **Chapter tasks must therefore never carry `#ref`.**
- **Precedent for chapter-derived state.** Legacy zorg books derive their reading
  state from `legacy_chapter_statuses`: finished, started, or queued, with source
  `legacy_chapters:<finished>/<total>` (`ref_library/status.rs:162-184, 267`).

### 1.4 Project and dependency machinery to reuse

- **Project notes.** The pure renderer is `render_project_note_with_clips`
  (`capture_project_note.rs:378`); the parent catalog is staged by
  `stage_parent_projects_catalog` (`capture/project_note.rs:88-145`). Capture
  names a project note `<route>_<block-id>.md` and refuses a collision. There is
  no Rust promotion; nav's *Create project note from task* is JS, and it rewrites
  history one-to-one to `<project>#^prj` (`docs/projects.md` §Promotion
  successors).
- **Dependencies.** The formatter is `format_dependency_line`, and the id helper
  `dependency_id` gives `<path with / → __>__<block>`
  (`task_dependencies/format.rs:18`, `task_dependencies/mod.rs:228`). Capture
  `&` and `*` write Depends-On, the derived fields, an immediate `[?]`, and BLOCKS
  in one batch. Multi-item drafts can chain on items staged earlier in the same
  draft.
- **Closing a prerequisite.** A managed Done close recovers the dependent from
  `[?]` to `[ ]` at once. It offers the dependent as a `hand_off` successor, and
  only picked rows are linked and stamped (decisions:unblocked-tasks-are-offered).
  `[unblocked::]` is skipped when the row has no `[fresh::]`, so a never-stamped
  chapter comes back as **NEW**, not TICKLER (`docs/freshness.md` §5).
- **Projects.** Sync keeps `#hide` on `^prj` while any open non-`^prj` task
  remains, and Blocked rows count as open. A hidden `^prj` stays out of the
  PROJECTS tier (`docs/projects.md` Sync Rules; `docs/freshness.md` §4). Cancel
  cascades to the residents and reopen restores them
  (decisions:project-cancel-takes-its-work). A `^prj` schedule or prerequisite
  blocks every resident (decisions:projects-block-from-prj-line).
- **Note-ready cap.** It counts only the Ready lane, so Blocked rows are not
  counted (`note_ready/scan.rs:133-157`).
- **Status grouping.** It reorders root tasks under any `Tasks` heading into the
  intake, then `Next & In Progress`, `Blocked`, and `Done & Canceled`
  (`docs/task-status-hooks.md` §Status Grouping).
- **Archive.** It moves closed roots to `done/` and rewrites inbound block links
  vault-wide. `archive_keep: off` exempts a note (`docs/task-archive.md`).

### 1.5 Rendering pieces already in bob-plugins

- **Task-link marks.** Every rendered block link to a `#task` line gets a status
  ring: Ready ◯ (teal), Next (dot), In Progress, Blocked ⊖ (red), Done (filled
  check), Cancelled ⊘. Marks never write the vault (`docs/task-link-marks.md`).
- **Cabinets.** They absorb bob-owned catalog callouts at render time while the
  stored bytes stay put (decisions:cabinets-absorb-catalogs-at-render-time). The
  Ref Card has no numbered cabinets yet; its single rung is the details fold.

### 1.6 What PDF outlines look like in `~/Sync/var/books`

I ran a 40-line prototype classifier over `mutool show … outline` output. It is
the same logic I propose in §3.5; production would read the outline with lopdf
`get_toc()`.

| Book | Outline | Prototype result |
| --- | --- | --- |
| *Algorithms to Live By* (288 pp) | flat, 24 entries, with front and back noise | **Clean:** Introduction, chapters 1–11, Conclusion; 5–19 pp each |
| *Designing Data-Intensive Applications* (613 pp) | Parts → Chapters → sections | Chapters 1–12 correct after descending through the parts. The Preface's own children leaked in (fixable rule, §3.5) |
| *The Pragmatic Programmer* (497 pp) | chapters with "Topic N" children | 9 chapters plus Foreword and Prefaces. Back matter labelled `A1.`/`A2.` needs a rule. Titles contain HTML entities (`&#160;`, `&#8217;`) and duplicated text |
| *Getting to Yes* (90 pp) | five Roman-numeral parts only | Usable, but these are parts, not chapters |
| *Getting Things Done* (278 pp) | broken (6 entries, "Part 1." only) | **No confident list** |
| *The Mythical Man-Month* (322 pp) | no outline | **No outline** |

Roughly half the PDFs classify cleanly, a third need tuning, and some have
nothing usable. Two design consequences follow: the chapter plan must always be
**previewable and overridable**, and the **book project's chapter tasks, not the
outline, are the source of truth** once filed.

---

## 2. Is this a good idea? (critique)

**Verdict: yes.** It is the right unit of work, and it is a return to how Bryan
already tracked books, rebuilt on primitives the vault now trusts.

What makes it good:

1. **Plannable unit.** A Pomodoro links to a chapter ("Ch. 4 · 28 min"), not to
   "Four Thousand Weeks". Time per book still rolls up through the project.
2. **Calm by construction.** The chain leaves exactly one open, unblocked
   chapter per book. NEW review sees one row, the Ready cap counts one, and
   Blocked rows are already invisible to the walk.
3. **Reading momentum for free.** Closing chapter *k* recovers chapter *k+1* and
   offers it in the successor picker ("pull in 5. The Watermelon Problem?").
   That flow already exists; the book reuses it.
4. **Book-level verbs come free from projects.**
   - Abandon a book = cancel the project; its chapters cancel and come back on
     reopen.
   - "Read this in March" = schedule `^prj`; every chapter stays Blocked until
     then.
   - "Read A before B" = put A's `^prj` on B's `^prj` Depends-On line.
   - Notes per chapter: `@book_four_thousand_weeks+ch-05`.
5. **Matches prior practice.** The zorg vault had `books`, `parts`, `chapters`,
   and `sections` notes ("Chapters … MUST be contained in either [[parts]] or
   [[books]]"), plus per-chapter statuses in each book record.

What I would worry about, and how the design answers each:

| Risk | Answer |
| --- | --- |
| **Line noise.** Each chapter carries a Depends-On line and, while open, a BLOCKS line, so 17 chapters make about 46 lines | Accept it in the project note: it is the house grammar and the plugins render it as chips. The *beautiful* surfaces are the ref note catalog and the Ref Card cabinet. |
| **PDF outlines are unreliable** (§1.6) | Dry run shows the plan; `-c FILE` overrides it; an empty book project plus warning when nothing is confident; chapter tasks stay hand-editable and the ref catalog re-projects from them. |
| **Many reading-task writers assume `^ref-<slug>`** (today, reparent, rename, overwrite, Bob Refs) | Each gets an explicit book branch (§3.9). This is most of the cost, and it is bounded. |
| **Stats change.** A book project under an *area* becomes its own root parent, so reading time groups under the book instead of `gtd` (`docs/pomodoro-homes.md` R2) | Call it out (§4, A9). I think "time per book" is a feature. A book filed under a *project* stays a leaf and still rolls up. |
| **Non-linear books** (reference manuals, cookbooks) | `-W/--whole-book` keeps today's single reading task. Skipping a chapter in a chained book is a cancel, which recovers its dependent. |
| **Vault sprawl:** one project note per book | Low volume, and it pays for itself: the book project *is* the reading journal. |

Alternatives I considered and rejected:

- **Chapters as task requirements under one reading task.** Reqs cannot hold
  Task Links, dependencies, Blocked state, or offers, and they are "never written
  as completed" (decisions:task-reqs-are-met-with-their-task). That defeats the
  point.
- **Chapters as subtasks under the reading task in the parent note.** This puts
  17 rows into `gtd.md`; status grouping moves only root tasks; there is no
  project lifecycle.
- **Chapters inside the ref note.** A reference note "holds no open tasks", and
  overwrite refuses open checkboxes there.
- **Lazily creating chapter *k+1* when chapter *k* closes.** It needs a new
  close-time writer in both Rust and JS (the twin problem), loses forward
  visibility (you cannot note or link chapter 7 early), and Bryan asked for the
  chain.
- **A `sequential: true` project flag instead of edges.** It is a second
  blocking mechanism that every engine (Tasks `is blocked`, offers, ready caps)
  would have to learn; decisions:task-deps-are-depends-on-links rejects
  field-authoritative edges.
- **A separate whole-book task as well as chapters** (`^prj` → `^ref-…` →
  chapters). This double-tracks progress, which is exactly what Bryan wants to
  stop.

---

## 3. Design decisions

### 3.1 The reading task is the book project's `^prj`

```markdown
- [ ] #task #prj #ref Read [[ref/books/four_thousand_weeks|Four Thousand Weeks]]! #hide ^prj
```

- Discovery already works: the line has `#ref` and its first wikilink is the
  reference note.
- The house voice for `^prj` criteria is an imperative ending in "!".
- The ref note keeps the Reference Note contract: frontmatter `parent:` is the
  **book project** (the reading task lives there), and the managed embed is
  `![[book_four_thousand_weeks#^prj]]`. decisions:reference-parent-is-projected-eagerly
  holds unchanged: the reference lives where its reading task lives.
- "Book project" is **derived, not stored**: a project note whose `^prj` carries
  `#ref` and links a `books` reference. There is no new frontmatter key, so
  decisions:card-editors-cover-authored-type-fields has nothing new to cover.

I rejected a separate `^ref-<slug>` task inside the project (double tracking)
and "no reading task, derive everything from chapters", which would need a new
owner kind in every reading-state reader.

### 3.2 Where chapters live: the book project's `## Tasks`

Chapters are ordinary root tasks under `## Tasks`. Status grouping then lays the
note out as current chapter (intake) → `Blocked` (upcoming, in order) →
`Done & Canceled` (read, in order). For a project note that is the right reading
of "what's next", and it is the shape every tool already expects.

I considered a `## Chapters` heading outside `## Tasks`, which grouping would
leave in book order. No project in the vault keeps tasks outside `## Tasks`
(I checked all 107), and capture placement, settle, and grouping assume it. The
in-order table of contents belongs in the ref note (§3.6).

Write **`archive_keep: off`** on book projects. Read chapters, with their notes
and work logs, then stay together as the book's reading journal, and archive
moves never rewrite the ref note's chapter links. The key already exists and is
bounded by the book's chapter count.

### 3.3 Names, IDs, and line shape

**Project stem: `book_<ref-id>.md`** at the vault root, where project notes
live. For example: `book_four_thousand_weeks.md`.

- Ledger links stay readable: `🍅 [[book_four_thousand_weeks#^ch-03]]`. The
  daily note shows the raw link text, so the stem is the context.
- `book_` + Tab lists every book in the quick switcher.
- The ref id is unique across `ref/` (decisions:reference-ids-follow-file-stems),
  so the stem is effectively unique. On any basename collision (for example the
  legacy `book_ideas.md`, which is fine) Bob refuses before writing.
- I rejected `<parent>_<id>` (capture's convention). It describes the parent, not
  the book, and the ref id already identifies the book.

**Chapter block IDs.**

- A numbered chapter (arabic, `Chapter N`, or a Roman numeral) is `^ch-NN`.
- An unnumbered one is `^ch-<slug of its first word>`: `^ch-intro`,
  `^ch-preface`, `^ch-afterword`, `^ch-appendix`.
- Collisions take `-2`.
- Dependency ids follow the house helper: `book_four_thousand_weeks__ch-03`.

**Chapter line.**

```markdown
- [?] #task #chapter 3. Facing Finitude · 21 min [created:: 2026-12-09] [id:: book_four_thousand_weeks__ch-03] [dependsOn:: book_four_thousand_weeks__ch-02] ^ch-03
	- ⛓️ **DEPENDS ON:** [[#^ch-02]]
	- 🧱 **BLOCKS:** [[#^ch-04]]
```

- **`#chapter`** is the machine marker. It mirrors `#ref` and `#prj`, can be
  queried (`tags include #chapter` answers "what chapter am I on in each book?"),
  and earns a small open-book task-tag mark. It is *not* `#ref`, so chapters can
  never claim the reference (§1.3).
- **Text is the chapter title, verbatim, followed by ` · <length>`**: minutes for
  audio, `N pp` for PDFs. Length is the planning fact that decides whether a
  chapter fits a session. The middle dot is the house separator.
- **No link to the book on each line.** The note name already says which book.
  Machine data such as the start page, start offset, and part membership stays
  in the source store (§3.5), not on the task line.
- **Type.** The book project writes `task_type: <plan.reading_type>` (default
  `READ`; omitted when `off`). Chapters then inherit READ through the existing
  nearest-project rule instead of `gtd`'s `PLAN`, with no type-engine change.

### 3.4 The chain, born settled

- The first chapter is `[ ]` with no Depends-On line. Each later chapter is `[?]`
  with `⛓️ **DEPENDS ON:** [[#^ch-<prev>]]`.
- Birth writes **everything reconcile would derive**: `[id::]` and
  `[dependsOn::]`, the BLOCKS lines, the status-group layout, and the badge row.
  The parent's `## Projects` catalog gains the book, and `^prj` gets `#hide`
  because open residents exist.
- The acceptance test is concrete: right after birth, `bob task reconcile
  --dry-run` and `bob projects sync --dry-run` report **no changes** for the book
  project and its parent.
- Chapters are born **unstamped**. "Creation and automation otherwise never
  stamp" (`docs/freshness.md` §1). So the first chapter shows once as NEW, as a
  new reading task does today. Later chapters arrive either through the
  successor picker (stamped when picked) or as NEW the next morning. One review
  touch per unpicked chapter is the right nudge.
- **Linking a Blocked chapter differs by surface:**
  - In Obsidian, linking a Blocked chapter raises its open prerequisite, so
    trying to start chapter 5 brings chapter 4 to Next.
  - From capture, the link drops the chapter's prerequisites
    (decisions:capture-link-drops-blocking-deps). Chapter 5 becomes readable and
    chapter 4 stays open: a deliberate jump.

  Both are defensible. I'd keep the house rules and document the difference in
  `docs/books.md`.

### 3.5 Finding chapters for *every* book

Use one model, `BookOutline`. Each entry has a `title`, a `role` (front, part,
chapter, or back), a `level`, a `locator` (a page or a start time in ms), and a
`length`.

`audiobook/chapters.rs`'s `ChapterRole` already has exactly these four roles.
Promote it out of `audiobook/` into a shared `books` module.

**Sources, in priority order:**

1. **Authored: `-c, --chapters FILE`** (`-` reads stdin). The format:
   - one chapter per line;
   - `# Title` starts a part;
   - an optional trailing ` | p. 27` or ` | 18:48` locator;
   - blank lines are ignored.

   This always wins, and it is the fix for GTD and Mythical Man-Month.
2. **Audible `chapter_info`.** The route already fetches it, the role classifier
   already exists, and it is already persisted in `audible.json`.
3. **PDF `/Outlines`** through `lopdf::Document::get_toc()` (lopdf 0.40 is
   already a dependency; no new crate). Clean titles by decoding entities,
   folding NBSP, and collapsing duplicated halves (`It’s Your LifeIt’s Your Life`).
   Locators are physical page indexes, which match Highlights page jumps; length
   is the difference between successive start pages.
4. **EPUB nav/NCX** later, when `bob ref create` accepts EPUB. Several library
   books are EPUB-only.

**Classifier, shared by every source.**

- **Front and back matter are skipped:** title page, cover, copyright,
  dedication, contents, praise, epigraph, "also by", about the author(s),
  acknowledgments, notes, endnotes, bibliography, references, index, glossary,
  newsletter, credits, and publisher excerpts or previews (Audible "Excerpt").
- **Parts** match `^(Part|Book) <numeral|word>`, or are a nested parent that
  Audible flags as a part. A part never becomes a task; it groups rows in the
  catalog.
- **Picking the chapter level:**
  - The chapter rows are the non-skipped top-level entries, plus the children of
    part entries. Never descend into an ordinary chapter's children (sections).
  - This rule fixes the DDIA Preface leak.
  - Confidence requires at least 3 numbered entries at the chosen level, unless
    the source is authored.
- **Unnumbered substantive entries are kept:** introduction, preface, foreword,
  prologue, epilogue, afterword, conclusion, appendix. One cancel removes any
  unwanted one.

**Where the plan travels.**

- Create passes the plan in memory to birth, since both run in one process.
- Birth also writes `chapters.json` (ordered entries with block id, role, part,
  locator, and length) into the write-once source store, next to `code.json` and
  `audible.json`. This follows decisions:reference-sources-are-preserved-write-once:
  render-time facts live in the store, and clients read them through
  `bob ref show`.
- A scan-intake birth with no create (a PDF dropped in `xlib/books/`) computes
  the plan from the PDF itself.

**No confident plan** (broken outline, no outline, or Audible chapters
unavailable) means a **book project with zero chapters**, a warning, and the
recovery commands:
`warning: no chapters found in <source>; add chapter tasks to [[book_x]], or re-run with -c FILE -f overwrite`.

- The empty project's `^prj` is visible, so the next morning's PROJECTS tier asks
  for chapters. That is the existing "replenish the empty project" mechanism.
- Interactive create **never** surprises: `-d` prints the classified outline, the
  role of each entry, and the chosen level before anything is written.

### 3.6 Chapters in the ref note: stored structure, live state

The note gains one bob-owned section, written at birth and overwrite and
re-projected by the reference scan:

```markdown
# Four Thousand Weeks

![[book_four_thousand_weeks#^prj]]

## Chapters

> [!chapters] 17 chapters · 6 h 13 min
>
> - [[book_four_thousand_weeks#^ch-intro|Introduction: In the Long Run, We’re All Dead]] · 18 min
> - **Part I: Choosing to Choose**
>   - [[book_four_thousand_weeks#^ch-01|1. The Limit-Embracing Life]] · 30 min
>   - [[book_four_thousand_weeks#^ch-02|2. The Efficiency Trap]] · 30 min
>   - …
> - **Part II: Beyond Control**
>   - [[book_four_thousand_weeks#^ch-07|7. We Never Really Have Time]] · 17 min
>   - …
> - [[book_four_thousand_weeks#^ch-afterword|Afterword: Beyond Hope]] · 9 min
> - [[book_four_thousand_weeks#^ch-apendix|Apendix]] · 15 min

## Highlights
…
```

A PDF row reads `· pp. 63–76` instead of minutes.

**Why the stored bytes carry no state.** The read / up next / blocked indication
is painted from live task state:

- **Task-link rings** on every row, with no new code: a done disc for read, a
  teal Ready ring (or the Next dot once linked today) for up next, and the red ⊖
  for not ready yet. Rings follow edits on the same frame.
- **A Ref Card Chapters cabinet** (below).

Storing glyphs would need a writer on every close path (Rust capture, the JS
cycler, nav) to stay true. The alternative, a lazy pass, would leave them stale
for hours. That is the exact failure behind
decisions:reference-parent-is-projected-eagerly (a reverted parent edit, a
stale projection). Structure changes rarely (a hand-added or retitled chapter),
so a scan-healed **structural** projection is safe. This matches
decisions:album-tracks-are-stored-projections (stored, bob-owned, one writer)
and decisions:cabinets-absorb-catalogs-at-render-time (the cabinet renders the
note's bytes, never report JSON).

**The catalog projection.**

- **Single writer:** the reference sync's projection code. Birth and overwrite
  run inside it, and `bob ref scan` is the backstop.
- **Row order** is the Depends-On chain order (topological; ties go to block-ID
  ordinal, then document order).
- **Row titles** are the chapter task text without the ` · length` suffix, so
  retitling a chapter task flows to the ref note.
- **Parts and lengths** come from `chapters.json`. A hand-added chapter shows up
  with no part and no length.

**The Ref Card Chapters cabinet** is the "beautiful" layer. It is the Ref Card's
first numbered cabinet and absorbs the `[!chapters]` callout:

- **Header:** `Chapters · 4 of 17 read · up next 5. The Watermelon Problem ·
  17 min`, and `3 h 41 min left` (or `212 pp left`).
- **Body:** a slim **book spine**, one segment per chapter, each segment's width
  proportional to its length. Read segments are filled with the root hue, the
  current one is outlined in Ready teal, and blocked ones are a dim hatch. The
  spine sits above the ringed rows; part rows are small caps; lengths are
  tabular and muted.
- **Reading line:** the card's existing reading row reads
  `Reading · ch. 5 of 17`.
- **Data:** all of it comes from the stored rows plus Obsidian's metadata for
  the linked tasks, which is the same resolver the rings use. Nothing writes,
  nothing spawns, and plugins-off shows the plain callout.

### 3.7 Reading state, JSON, and the "today" gesture

- **Derived state for a book `^prj` reading task:**

  | Condition | State |
  | --- | --- |
  | `^prj` done | `read` |
  | `^prj` canceled | `abandoned` |
  | any chapter done, or any chapter In Progress | `wip` |
  | the current chapter is Next | `next` |
  | otherwise | `ready` |

  - `blocked` and `blocked_by` come from the `^prj` (its own reason or an
    inherited one).
  - The source string is `book_chapters:<read>/<total>`, parallel to
    `legacy_chapters:`.
- **JSON (additive, schema-compatible).** `bob ref list`, `show`, and `find`
  rows gain:

  ```text
  book: { project, chapters: { total, read, canceled, current, rows[] } }
  ```

  Each row has `block_id`, `title`, `part`, `mark`, `state`, and a `locator`.
  This feeds the Reading Board ("Reading · 4/17"), Bob Refs (a thin client), and
  agents.
- **Today pill.** It is true when *any* chapter has a live Task Link today.
- **`bob ref today <book>`** runs capture's `^book_x:ch-NN` planner on the
  **current chapter**:
  - prefer an In Progress or Next chapter;
  - else the first open, unblocked chapter in chain order;
  - if none is unblocked, the `^prj` (an empty book) or a `book_blocked`
    refusal that names the reason.

  Bob Refs *Link to Today* inherits this with no Mac change.
- **Cmd+Enter on a chapter task** (bob-navigation-hotkeys) opens the source PDF
  in Highlights **at the chapter's start page**, from `chapters.json` through
  `bob ref show`. An audiobook opens the Listen target.

### 3.8 Lifecycle verbs

| Intent | Gesture | Result |
| --- | --- | --- |
| Start reading | link the current chapter (Ctrl+Shift+Enter, `bob ref today`, Bob Refs) | chapter goes Next; book goes `next` |
| Finish a chapter | close it | the next chapter recovers and is **offered**; book goes `wip` |
| Skip a chapter | cancel it | its dependent recovers (cancel recovery) |
| Read out of order | capture-link a later chapter | its prerequisites drop (§3.4) |
| Defer the book | `[scheduled::]` on `^prj` | every chapter Blocked; Reading Board shows Snoozed |
| Read A before B | B's `^prj` Depends-On A's `^prj` | B is Blocked until A is read |
| Abandon | `bob projects cancel book_x` or cancel `^prj` | the chapters cancel with it; book goes `abandoned`; reopen restores |
| Finish the book | close the last chapter, then close `^prj` (offered as the project-finished pull-in) | book goes `read` |
| Reread | `bob ref create … -f` (reread) | a new `book_<id>__v2` project with fresh chapters |

The explicit `^prj` close is a deliberate requirement choice (A4): Done on
`^prj` never cascades and no project auto-closes anywhere in Bob. The surfaced
`^prj` is the natural "close the book" moment, where a takeaway can be added.

### 3.9 Moves, renames, overwrite, and migrating Four Thousand Weeks

- **`bob ref reparent <book> <parent>`** gets a new ownership row, *Book project
  `^prj`*. It changes the **book project's** `parent:` and restages both hosts'
  `## Projects` catalogs. The ref note's `parent:` stays the book project. The
  task mover already refuses `^prj` selections (`docs/task-move.md`), and that
  refusal stays. The shared residence vectors gain a book case: a `#prj #ref`
  line resides in its project note.
- **`bob ref rename`** renames the pair together (`book_<old>` → `book_<new>`),
  with the inbound-link and `[id::]` rewrites archive already does. A ref renamed
  away from its project would be confusing.
- **`-f overwrite` on a book** follows one of three paths:
  1. *Classic book (Four Thousand Weeks today)* → **promotion**.
     - Create `book_<id>` under the task's current parent. Overwrite's `-P` rule
       still applies: an explicit `-P` must match.
     - Turn the `^ref-<slug>` line into the `^prj`. Keep `[created::]`,
       `[fresh::]`, and its LINKS / LINKED FROM subtree. Remove the line from the
       old parent.
     - Rewrite inbound links and dependency ids one-to-one to `book_<id>#^prj`,
       using the rule nav promotion already uses.
     - Add the chapters, project the ref note, and update the parent catalog,
       all in one ingest and one scoped commit.
  2. *Book project with untouched chapters* (all open, no logs, no notes, no
     links): replace the chapter set from the new plan.
  3. *Book project with progress*: keep every chapter task; refresh only
     `chapters.json`. Warn with a diff when the new plan differs; `-c FILE -f
     overwrite` never deletes a started or closed chapter.
- **Migration scope:** `ref/books/` holds exactly one note, Four Thousand Weeks.
  Zorg books stay legacy. No migration command is needed beyond overwrite.

### 3.10 Atomicity and reliability

- **Order of writes in the same ingest** (decisions:references-are-ingested-at-birth):
  project note (with `^prj` and chapters) → parent host catalog → marker → ref
  note. The scoped commit covers every path.
- **Recovery is adoption.** After a crash, a re-run adopts the existing `^prj`
  because it is a `#ref` claimant linking the note. Birth must not create a
  second project.
- **Refusals before any write:** basename collision, a terminal or non-project
  parent, and an unresolvable parent. Background jobs fall back to `mac_inbox`
  as today, with a warning, and triage reparents later.
- **Pipeline version.** Bump `pipeline_version` for the new note body so scans
  can tell born-with-chapters notes apart.
- **Contract break.** `bob ref create` on books now writes a different shape
  (a new project note, and the task in a new place). Land it as `feat(ref)!:`
  under decisions:bob-cli-releases-ride-a-daily-train.

---

## 4. Adjustments to the requirements (called out)

1. **A1 — Opt-out.** Books default to chapters. `-W, --whole-book` keeps today's
   single reading task for reference and non-linear books.
2. **A2 — State is painted, not stored.** The ref note stores chapter
   *structure*. Read, up next, and not-ready show through task-link rings and the
   Ref Card cabinet, not stored glyphs (§3.6). With plugins off the catalog shows
   links only.
3. **A3 — Only readable units get tasks.** Parts, credits, copyright, notes,
   index, bibliography, and publisher excerpts do not. Introductions, prefaces,
   afterwords, and appendices do. For Four Thousand Weeks that is 17 chapter
   tasks.
4. **A4 — The book finishes on an explicit `^prj` close.** Closing the last
   chapter offers the `^prj`. I recommend against auto-closing; see Q2.
5. **A5 — Fail soft.** No confident chapter list → an empty book project plus a
   warning (PROJECTS review asks for chapters), never a silent fallback to the
   classic shape. `-c FILE` supplies chapters.
6. **A6 — `bob ref today <book>` links the current chapter, not the book.**
   Bob Refs *Link to Today* follows.
7. **A7 — Naming.** Book projects are `book_<ref-id>.md`; chapter IDs are `^ch-NN`
   or `^ch-<slug>`; chapters carry `#chapter`, never `#ref`.
8. **A8 — Freshness stays house-standard.** Chapters are born unstamped, so the
   current chapter is NEW once, and each later chapter is offered at close or
   NEW the next morning.
9. **A9 — Stats will group reading time under each book** filed under an area,
   because the book project becomes the root parent. Accept it ("time per
   book"), or file books under a project.
10. **A10 — Re-creating Four Thousand Weeks is a promotion.** Its `gtd` reading
    task becomes `book_four_thousand_weeks#^prj`, and inbound links (two relation
    lines and any ledger links) are rewritten. Book projects also get
    `archive_keep: off`, so the project stays the book's journal.

---

## 5. Implementation map

**New module.** Put `src/native/books/` (or `highlights_ref/book/`) next to
`audiobook/`.

- `outline.rs`: `BookOutline`, `ChapterRole` (moved out of `audiobook/`), and
  the classifier.
- `sources/`: `audible.rs` (adapts `AudioChapter`), `pdf_toc.rs`
  (`lopdf::get_toc`), and `authored.rs` (`-c FILE`).
- `project.rs`: the pure renderer of the settled book project. Reuse
  `task_dependencies::{format_dependency_line, dependency_id}` and the
  status-group settle that capture uses. Stage the parent catalog with
  `stage_parent_projects_catalog`.
- `catalog.rs`: the `## Chapters` projection from the chain, plus `chapters.json`
  data.

**Hooks into existing code.**

- `reading_plan.rs::plan_birth_task`: when `ref_type == books` and not
  `--whole-book`, plan a `BookBirth` instead of a parent-note insert. It must
  live at the **shared birth layer**, so create, scan intake, capture jobs,
  Keep, and Mac capture all get book projects.
- `sync.rs`: v2 birth body plus the `## Chapters` block. The scan backstop
  re-projects it.
- `ref_library/status.rs`: book derivation (§3.7). `ref_library/mod.rs` adds the
  additive JSON `book` object.
- `ref today`: current-chapter selection.
- `reparent`: the book ownership row.
- `rename`: rename the pair.
- `overwrite`: promotion and chapter reconciliation.
- `create.rs` CLI: `-c/--chapters FILE` and `-W/--whole-book`, with help text
  sorted alphabetically and short aliases (cli_rules). `-d` prints the outline
  plan.

**bob-plugins (bob-ledger-tools and bob-navigation-hotkeys).**

- The Ref Card Chapters cabinet and the spine (`249*` ref-card files and the
  cabinet framework).
- `[!chapters]` callout CSS.
- A `#chapter` task-tag mark.
- Cmd+Enter at the chapter page.
- Reading Board progress chip.
- Residence vectors (JS twin): the book case.

**Bob Mac Capture.** Nothing is required: rows come from `bob ref list`.
Optionally show "Reading · 4/17" in the row subtitle.

**Docs and memory.**

- A new `docs/books.md` holds the contract: shapes, classifier, lifecycle, and
  JSON.
- Update `docs/ref.md` (create, today, reparent, rename, overwrite, and reading
  state), `docs/projects.md` (book projects), and the plugin reference pages.
  The planner must read the `docs` reference memory first.
- New glossary strands (§7) and a new decision record (§6.2), both through
  `/sase_memory_write`.

### 5.1 Suggested phases

| # | Phase | Size |
| --- | --- | --- |
| 1 | Contract: `docs/books.md`, the decision record, glossary terms | small |
| 2 | `BookOutline` and the three sources; classifier with fixture PDFs (flat, parts, no outline, broken outline, entity titles); `-c`, `-W`, `-d` plan output | medium |
| 3 | Book birth at the shared birth layer: settled project, parent catalog, ref note `## Chapters`, `chapters.json`; reconcile and sync no-op tests | large |
| 4 | Reading state, the JSON `book` object, the Today pill, `bob ref today` current chapter | medium |
| 5 | Overwrite promotion and chapter reconciliation; reparent and rename book branches; residence vectors | large |
| 6 | Scan backstop for the catalog projection | small |
| 7 | Plugins: Chapters cabinet and spine, callout CSS, `#chapter` mark, Cmd+Enter page jump, Reading Board chip | medium |
| 8 | Live verification (§8) | small |

---

## 6. Decisions to cite, and the new record

### 6.1 Governing decisions

| Decision | How the design relies on it |
| --- | --- |
| `reference-parent-is-projected-eagerly` | The ref `parent:` follows the book `^prj`; book branch in reparent and the vectors |
| `task-deps-are-depends-on-links` | The chain's storage |
| `projects-block-from-prj-line`, `subprojects-inherit-project-blocking` | Book-level schedule and prerequisites |
| `project-cancel-takes-its-work` | Abandon and restore |
| `unblocked-tasks-are-offered` | Next-chapter hand-off |
| `capture-link-drops-blocking-deps` | Out-of-order reading from capture |
| `note-ready-cap-counts-the-lane` | One counted row per book |
| `references-are-ingested-at-birth` | Book birth inside the ingest |
| `reference-sources-are-preserved-write-once` | `chapters.json` in the store |
| `album-tracks-are-stored-projections`, `cabinets-absorb-catalogs-at-render-time` | The ref note catalog and its cabinet |
| `card-editors-cover-authored-type-fields` | No new authored keys |
| `reference-ids-follow-file-stems` | `book_<id>` |
| `bob-cli-releases-ride-a-daily-train` | Mark the `!` break |

### 6.2 Draft decision record: *Books Are Read Chapter By Chapter In A Book Project*

- **Applies to.** bob-cli (ref create, intake, scan, ref today, reparent,
  rename, overwrite), bob-plugins, and the vault.
- **Claim.** Every `books` reference, unless filed `--whole-book`, owns a book
  project:
  - the project's `^prj` is the reading task;
  - its residents are `#chapter` tasks chained by Depends-On in reading order;
  - the ref note stores a bob-owned chapter catalog of links, and state is
    painted live, never stored;
  - reading state is derived from the chapters.
- **Why.** A chapter is a plannable session. The chain keeps one chapter visible
  per book and reuses offers, blocking, cancel, and caps. The prior zorg system
  tracked chapters.
- **Rejected.** Reqs; subtasks in the parent; tasks in the ref note; lazy
  creation; a sequential flag; stored state glyphs; a second whole-book task.
- **Cost.** One project note per book. Managed-line noise in the project. Stats
  roots per book. Outline heuristics.
- **Reopens when.** Most books are filed `--whole-book`; chapter skips outnumber
  completions; or the PDF outline classifier needs `-c` for most PDFs.

---

## 7. Glossary drafts

**Book Project** *(aka book prj)*

> A [[project-note]] that holds the reading of one `books` [[reference-note]].
> Bob creates it when the reference is filed, as `book_<ref-id>.md` under the
> parent the book was filed to. Its [[project-task]] is the book's
> [[reference-task]]: `- [ ] #task #prj #ref Read [[ref/books/<id>|<Title>]]! ^prj`.
> Its residents are the book's [[chapter-task]]s, chained in reading order, plus
> any follow-ups.
>
> - The reference note's `parent:` is the book project, and the reference
>   embeds its `^prj`.
> - A book project is recognized by a `^prj` that carries `#ref`, never by a
>   frontmatter key or its name.
> - Book-level gestures are project gestures. Canceling the book project
>   abandons the book, and its chapters cancel with it and return on reopen.
>   Scheduling the `^prj`, or adding prerequisites to it, holds every chapter.
>   Closing the `^prj` after the last chapter marks the book read.
> - Its reading state is derived from its chapters: ready, then next once the
>   current chapter is linked, reading once any chapter is done, and read when
>   the `^prj` is done.
> - It keeps its closed chapters (`archive_keep: off`) as the book's reading
>   journal.
>
> Not the reference note, a `ref/books/` folder, or the legacy zorg
> `books.md`/`book_ideas.md` notes. See `docs/books.md`.

**Chapter Task** *(aka chapter)*

> One `#task #chapter` checkbox in a [[book-project]] for one readable unit of
> the book: a numbered chapter, or a substantive unnumbered one (introduction,
> preface, afterword, appendix). Parts, credits, front and back matter, and
> publisher excerpts never get one.
>
> - **Identity.** Its block ID is `^ch-NN` (or `^ch-<slug>`). Its text is the
>   chapter title and its length (`· 21 min`, `· 17 pp`).
> - **The chain.** Its Depends-On line names the previous chapter
>   ([[task-dependency-link]]), so only the next unread chapter is open and the
>   rest stay Blocked. Closing a chapter recovers the next one and offers it as a
>   [[successor-offer]]. Canceling a chapter skips it.
> - **Not a reference task.** It never carries `#ref`, so it is never the
>   book's [[reference-task]]. Its type comes from the book project's
>   `task_type:` (the reading type).
> - **In the reference note**, the `## Chapters` catalog links every chapter
>   task in reading order, and task-link rings show each one as read, up next,
>   or not yet ready.
>
> Not an Audible chapter row, a PDF outline entry, a part, an
> [[annotation-section]], or a [[task-requirement]]. See `docs/books.md`.

---

## 8. Verification plan

1. **Four Thousand Weeks (Audible, promotion).**
   - Run `bob ref create https://www.audible.com/pd/1250834384 -f overwrite -P gtd -d`,
     then the same command without `-d`.
   - **The project.** Expect `book_four_thousand_weeks.md` with:
     - `parent: "[[gtd]]"`, `task_type: READ`, `archive_keep: off`;
     - the `^prj` `Read [[…|Four Thousand Weeks]]!` with `#hide`, keeping the old
       `[created::]` and `[fresh::]`;
     - 17 chapters (`^ch-intro` Ready, the other 16 `[?]` under `### Blocked`).
   - **`gtd.md`.** The reading task is gone and `## Projects` lists the book.
     `gtd#^find-new-productivity-book` and `bob#^audible-ref` now point to
     `book_four_thousand_weeks#^prj`.
   - **The ref note.** `parent: "[[book_four_thousand_weeks]]"`, the embed
     `![[book_four_thousand_weeks#^prj]]`, and `## Chapters` with Part I and
     Part II.
   - **Invariants.**
     - `bob task reconcile --dry-run` and `bob projects sync --dry-run` report
       no changes.
     - `bob ref show four_thousand_weeks -f json` gives `reading_state: queued`,
       `book.chapters.read: 0`, and `current: ch-intro`.
     - `bob ref today four_thousand_weeks -d` would link `^ch-intro`.
2. **A PDF book: _Algorithms to Live By_ (Christian & Griffiths), my pick.**
   It is a good next read after Four Thousand Weeks, since it is about the
   computer science of time and decisions (it has a chapter called "Scheduling:
   First Things First"). It is not in the library (`bob ref find`: NOT FOUND).
   It also tests well:
   - the outline is flat, so the front and back filters must work;
   - its file name contains `:`, `&`, and a space before `.pdf`, which tests
     path handling.

   ```bash
   bob ref create ~/Sync/var/books/Intelligence/Cognitive\ Science/Algorithms\ to\ Live\ By*.pdf \
     -t books -N algorithms_to_live_by -T "Algorithms to Live By" \
     -A "Brian Christian & Tom Griffiths" -P gtd -d   # then without -d
   ```

   - Expect 13 chapters: `^ch-intro`, `^ch-01`…`^ch-11`, `^ch-conclusion`, at
     5–19 pp each.
   - Then `bob projects cancel book_algorithms_to_live_by` as Bryan plans. Expect
     every chapter canceled with a `📁 project canceled` Cancel Log entry, and
     the ref note reading state `abandoned`.
3. **Dry-run-only checks of the classifier** (nothing written):
   - *Designing Data-Intensive Applications*: Part descent; expect the Preface
     plus chapters 1–12.
   - *Getting Things Done*: expect a "no confident chapters" warning with an
     empty book project.
   - *The Mythical Man-Month* with `-c chapters.txt`: authored chapters.
4. **Plugins** (once phase 7 lands): rings on the `## Chapters` rows; the
   cabinet's spine and header; Cmd+Enter on *Algorithms to Live By*'s `^ch-03`
   opens the PDF at page 46.

---

## 9. Open questions for Bryan

- **Q1: Book project stem.** `book_<id>` (recommended) or `<parent>_<id>`
  (capture's convention)?
- **Q2: Finishing a book.** Explicit `^prj` close after the last chapter
  (recommended; house rule) or auto-read on the last chapter?
- **Q3: Opt-out flag.** Keep `-W/--whole-book` (recommended)? Should any
  `ref_type` other than `books` ever get chapters (long papers, courses)? I
  would say not yet.
- **Q4: `archive_keep: off` on book projects** (recommended) or the vault
  default?
- **Q5: Capture link on a Blocked chapter.** Keep the house drop-the-chain rule
  (recommended), or make chapters raise the current chapter like Obsidian does?

---

## 10. Recommended solution

Build **book projects with chained chapter tasks at the shared reference-birth
layer**, so every `books` reference gets them, whether it came from Audible, a
PDF, capture, or Keep.

1. **Book project.** Name it `book_<ref-id>.md` under the filed parent, with
   `task_type: <reading type>` and `archive_keep: off`. Its `^prj` *is* the
   reading task: `#task #prj #ref Read [[ref/books/<id>|<Title>]]!`.
2. **Chapters.** One `#task #chapter <title> · <length>` per readable unit, with
   IDs `^ch-NN` or `^ch-<slug>`, chained by Depends-On. Write them
   **fully settled at birth**, so reconcile and projects sync are no-ops. The
   first chapter is Ready and unstamped; the rest are Blocked. Reuse successor
   offers, cancel, and blocking as they are.
3. **Chapter discovery.** One `BookOutline` model and classifier fed by Audible
   `chapter_info`, PDF outlines (lopdf `get_toc`), or an authored `-c FILE`.
   `-d` shows the plan. With no confident plan, file an empty book project plus
   a warning.
4. **Ref note.** `parent:` is the book project, and the embed is
   `![[book_<id>#^prj]]`. Add a bob-owned **`## Chapters` `[!chapters]`
   catalog** of chapter links grouped by part. It stores structure only and is
   re-projected by the ref scan. State (read, up next, blocked) is painted by
   **task-link rings** and a new **Ref Card Chapters cabinet** with a
   proportional book spine.
5. **Derived reading state.** `book_chapters:<read>/<total>`, plus an additive
   JSON `book` object. `bob ref today` (and Bob Refs) link the **current
   chapter**. Cmd+Enter on a chapter opens the PDF at its page.
6. **Branches for existing writers.** Overwrite promotes a classic book, which
   is how Four Thousand Weeks migrates. Reparent moves the book project, and
   rename renames the pair.
7. **Paperwork.** Land it as a `!` change with `docs/books.md`, the decision
   record in §6.2, and the **Book Project** and **Chapter Task** glossary terms
   in §7.
8. **Verify** with the Four Thousand Weeks promotion and *Algorithms to Live
   By*, plus dry runs of the classifier on DDIA, GTD, and Mythical Man-Month.
