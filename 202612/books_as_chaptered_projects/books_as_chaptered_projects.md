# Books as chaptered projects — consolidated research

> **Research query:** How should Bob give every book ref note — not just Audible ones —
> its own book project, with one chapter task per chapter chained so each depends on the
> previous one, and show in the ref note whether each chapter is read, up next, or
> blocked? Is this a good idea, and what different approach or requirement adjustments
> are justified? End with a recommended solution that is intuitive, reliable, and
> beautiful, covering verification by re-creating the Four Thousand Weeks ref note plus a
> PDF book project, and new "chapter task" and "book project" glossary terms.

![Infographic "Books, one chapter at a time": one book project per book whose task carries #prj and #ref, chained chapter tasks with one chapter ready at a time, a live Chapters cabinet in the ref note, chapter discovery from authored, Audible, and PDF outlines with an empty-project fallback, and verification with Four Thousand Weeks and Algorithms to Live By](books_as_chaptered_projects_infographic.png)

## Bottom line

**Build it.** [All four researchers](#how-the-four-reports-relate) independently
reached the same verdict, and the lead concurs: one book project per `books`
reference, its `^prj` line doubling as the book's reading task, one chained chapter
task per readable unit, and a bob-owned chapter catalog in the ref note whose read /
up-next / blocked state is painted live. A chapter is a Pomodoro-sized unit of
reading; a whole book is not. The chain keeps the system calm — exactly one open,
unblocked chapter per book; the other 16 rows are Blocked and therefore invisible to
the morning walk, freshness, and the per-note Ready cap. This also restores how Bryan
tracked books in the zorg era (`legacy_chapter_statuses`, per-chapter read rows in
`ad_tech_book.md`), rebuilt on machinery the vault now trusts: Depends-On chains,
successor offers, project cancel, and property-card cabinets.

The request as written has three load-bearing gaps
[the consolidated design](#recommended-design) closes:

1. **Chapter tasks must never carry `#ref`.** The reference index selects one open
   owner per reference and raises `multiple_open_ref_tasks` otherwise
   (`src/native/ref_tasks/select.rs`). Chapters are ordinary resident tasks.
2. **The `^prj` must never depend on its own chapters.** A `^prj` Depends-On blocks
   every resident (`decisions:projects-block-from-prj-line`), so a "project completes
   when the last chapter closes" edge would deadlock the whole book. The chain lives
   between chapters only; the book closes by
   [an explicit `^prj` close](#chain-semantics-and-lifecycle).
3. **Chapter rows in the ref note are a catalog, not checkboxes.** A Reference Note
   "holds no open tasks" (glossary), and overwrite refuses open checkboxes there.
   Structure is stored; [state is painted](#the-ref-note-and-the-beautiful-layer).

## Requirement adjustments

Called out, as requested:

1. **Chapters in the ref note are a linked catalog, not checkboxes.** State is
   painted live by task-link rings and a
   [Ref Card cabinet](#the-ref-note-and-the-beautiful-layer), never stored as glyphs.
2. **One reading task per book survives: the book project's `^prj`.** The request's
   "project task for a new project note" is kept, and the old `^ref-<slug>` task is
   *promoted* onto it — not deleted — preserving `[created::]`, `[fresh::]`,
   relations, and inbound links.
3. **The chain is chapter-to-chapter only and is the default, not a mandate.**
   `^prj` never depends on its own chapters (deadlock). Non-linear reading has three
   escapes, none new: delete a Depends-On line, capture-link a later chapter
   (`decisions:capture-link-drops-blocking-deps`), or file with `-W/--whole-book`
   for the classic single-task shape.
4. **Only readable units get tasks.** Parts, credits, copyright, contents, index,
   bibliography, and publisher excerpts never do; substantive unnumbered units
   (introduction, preface, afterword, appendix) do by default — a cancel skips one.
   Four Thousand Weeks ⇒ 17 tasks.
5. **"All book ref notes" means `ref_type: books`.** Local PDFs stay `papers`
   unless `-t books` is passed. Papers, blogs, podcasts, chats keep one reading
   task. Legacy zorg books stay legacy; adoption is a deliberate, previewed
   operation, never a scan side effect.
6. **Fail open.** [No confident chapter source](#chapter-discovery) ⇒ book project
   with zero chapters, one warning naming the `-c FILE -f overwrite` recovery; the
   visible `^prj` nags through PROJECTS review. Cap outline-derived chapters at 40
   (above: treat as no confident source). Never OCR printed TOC pages in v1.
7. **Finishing is explicit.** No auto-close of `^prj`, no auto-link of the next
   chapter — offers only (`decisions:unblocked-tasks-are-offered`). Skipped
   chapters count as skipped, never read ("12 read · 2 skipped").
8. **Progress rolls up.** Every queue surface (library rows, Reading Board, Bob
   Refs) keeps one row per book with a `4/17 · next <title>` kicker — never N rows
   per book. This is MVP scope, not polish (mus). See
   [reading state and JSON](#reading-state-and-json).
9. **Re-creating Four Thousand Weeks is a promotion**, executed inside the existing
   overwrite transaction, after implementation — not something this research runs
   today (running `-f overwrite` now would only regenerate the one-task shape). See
   the [verification plan](#verification-plan).
10. **Stats will group reading time under each book** filed under an area (the book
    project becomes the Pomodoro root parent). Accept it — "time per book" is a
    feature; filing a book under a project keeps rollup instead.

## Recommended design

### Object model

```text
gtd.md                               area; its ## Projects catalog lists the book
└── book_four_thousand_weeks.md      type: project · task_type: READ · archive_keep: off
    ├── ^prj    - [ ] #task #prj #ref Read [[ref/books/four_thousand_weeks|Four Thousand Weeks]]! #hide ^prj
    ├── ^ch-intro  - [ ] #task #chapter Introduction: In the Long Run, We're All Dead · 18 min
    ├── ^ch-01     - [?] #task #chapter 1. The Limit-Embracing Life · 30 min
    │                 └─ ⛓️ DEPENDS ON: [[#^ch-intro]]
    └── …          (17 chapters; each depends on the previous; follow-ups live here too)

ref/books/four_thousand_weeks.md     type: ref · ref_type: books
    parent: "[[book_four_thousand_weeks]]"      (projected from ^prj residence)
    ![[book_four_thousand_weeks#^prj]]          (managed embed)
    ## Chapters   bob-owned [!chapters] catalog (structure only)
    ## Highlights (unchanged)
```

- The `^prj` is one task with two roles — project task and reading task. Discovery
  finds it via `#ref` + first wikilink; `decisions:reference-parent-is-projected-eagerly`
  holds unchanged (the reference lives where its reading task lives). "Book
  project" is derived — a `^prj` carrying `#ref` that links a `books` reference —
  never a frontmatter key, so `decisions:card-editors-cover-authored-type-fields`
  adds no editor obligations.
- `task_type: <plan.reading_type>` (default READ) so chapters inherit READ through
  the nearest-project rule instead of the area's PLAN.
- `archive_keep: off` keeps closed chapters in the project as the book's reading
  journal and keeps archive moves from rewriting the ref note's chapter links. This
  also sidesteps cdx's archived-chapter identity problem entirely.
- Chapter line shape (canonical writer, settled at birth): title verbatim +
  ` · <length>` (minutes or `N pp`), `[created::]`, derived `[id::]`/`[dependsOn::]`
  fields, Depends-On/BLOCKS lines, status groups — so `bob task reconcile --dry-run`
  and `bob projects sync --dry-run` are no-ops immediately after birth (cld's
  concrete acceptance test).

### Chapter discovery

One model, three sources. `BookOutline` entries: title, role
(front/part/chapter/back), level, typed locator (audio offset, physical PDF page,
authored anchor), length. Promote `ChapterRole` out of `audiobook/` into a shared
`books` module. Priority order:

1. **Authored `-c, --chapters FILE`** (stdin with `-`): one chapter per line,
   `# Title` starts a part, optional ` | p. 27` / ` | 18:48` locator. Always wins;
   the fix for junk-outline books.
2. **Audible `chapter_info`** — already fetched, classified, and persisted.
3. **PDF `/Outlines`** via `lopdf::Document::get_toc()`: take non-skipped top-level
   entries plus children of part entries; never descend into a chapter's children
   (kills the DDIA preface leak and Think Stats' 150 subsections); decode HTML
   entities, fold NBSP, collapse duplicated title halves; length = next start page
   − start page. Confidence requires ≥3 numbered entries at the chosen level.
4. **EPUB nav** later, when create accepts EPUB — same model, separate producer.

[The PDF-outline fallback diagram](#figure-pdf-outline-fallback) traces the confidence
gate's two exits: a usable outline becomes the chapter chain; a missing or junk one
leaves an empty book project that an authored outline can fill.

<div id="figure-pdf-outline-fallback">

```mermaid
---
title: "Proposed: how does PDF chapter discovery fail safely?"
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 18
    wrappingWidth: 240
---
flowchart TD
  GATE{{"`**Usable PDF outline?**`"}}
  TASKS["`**Chapter tasks**<br/>Chain in reading order`"]
  EMPTY["`**Empty book project**<br/>Warn; keep book task visible`"]
  AUTHOR["`**Authored chapter file**<br/>-c FILE -f overwrite`"]
  GATE -.->|"Yes: at least 3 numbered<br/>and at most 40 selected"| TASKS
  GATE -.->|"No: missing, junk<br/>or outside limits"| EMPTY
  EMPTY -.->|"Optional recovery"| AUTHOR
  AUTHOR -.->|"Authored outline wins"| TASKS
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class AUTHOR focus
  class GATE,EMPTY decision
  class TASKS outcome
  class GATE,TASKS,EMPTY,AUTHOR proposed
```

_Uncertain PDF outlines leave a visible book task; an authored outline can supply the chapter chain._

</div>

Shared classifier: skip-list for front/back matter (title page, copyright,
contents, praise, credits, notes, bibliography, index, "also by", about the author,
newsletter, excerpt/preview — plus Audible's live `Apendix` spelling preserved as
source text with a display override); parts group but never task; substantive
unnumbered units kept. `-d` dry run prints the classified outline, each entry's
role, chosen level, and `writes: none` — this is where beauty is judged before
commit. Birth persists `chapters.json` to the write-once source store.

### Chain semantics and lifecycle

All existing machinery:

| Intent | Gesture | Mechanism |
| --- | --- | --- |
| Start reading | `bob ref today <book>` / Bob Refs / link the current chapter | current chapter goes Next; book state `next` |
| Finish a chapter | close it | dependent recovers `[?]`→`[ ]`; offered as hand-off successor, never auto-linked; unpicked ⇒ `[unblocked::]` tickler next morning |
| Stop for the day | nothing | tickler rules already handle it |
| Skip a chapter | cancel it | cancel recovery unblocks the dependent; counts as skipped, not read |
| Read out of order | capture-link a later chapter | drops its prerequisites (house rule); an Obsidian-side link raises the open prerequisite instead — both kept, documented |
| Defer the book | `[scheduled::]` on `^prj` | every chapter Blocked via `#prj_is_blocked` |
| Read A before B | B's `^prj` Depends-On A's `^prj` | plain project dependency |
| Abandon | cancel `^prj` / `bob projects cancel` | cascades to open chapters with 📁 Cancel Log; reopen restores untouched rows |
| Finish the book | close last chapter → `#hide` lifts → `^prj` walks in PROJECTS → explicit close | `read` on the reference; offered as a project-finished pull-in |
| Reread | `-f` reread | new `book_<id>__v2` project + fresh chapter family; never inherits marks |

### The ref note and the beautiful layer

Stored bytes (single writer: the reference sync projection; birth/overwrite run
inside it; `bob ref scan` is the backstop):

```markdown
## Chapters

> [!chapters] 17 chapters · 6 h 13 min
>
> - [[book_four_thousand_weeks#^ch-intro|Introduction: In the Long Run, We're All Dead]] · 18 min
> - **Part I: Choosing to Choose**
>   - [[book_four_thousand_weeks#^ch-01|1. The Limit-Embracing Life]] · 30 min
>   - …
```

Row order is chain order; titles mirror the chapter task text (retitle flows to the
note); parts and lengths come from `chapters.json`; the region is excluded from
`own_notes`, annotation counts, and overwrite archives. Live state: task-link rings
(done disc = read, teal ring/Next dot = up next, red ⊖ = blocked, ⊘ = skipped) on
every row with zero new code, plus a new **Ref Card Chapters cabinet** — the Ref
Card's first numbered cabinet, absorbing the callout per
`decisions:cabinets-absorb-catalogs-at-render-time`: header
`Chapters · 4 of 17 read · up next 5. <title> · 17 min · 3 h 41 min left`, a slim
proportional book spine (segment width = chapter length; filled = read, outlined
teal = current, dim hatch = blocked), ringed rows beneath, part rows in small caps.
Every status has a glyph and text, color supplementary; honest counts, no
percentage theater (chapters are unequal). Cmd+Enter on a chapter task opens the
source at the chapter's physical page (PDF) or the Listen target (audio), from
`chapters.json` via `bob ref show`. Nothing writes at render time; plugins-off
shows the plain linked catalog.

### Reading state and JSON

Additive; one `!` break.

- Derived book state: `^prj` done ⇒ `read`; canceled ⇒ `abandoned`; any chapter
  done or In Progress ⇒ `wip`; current chapter Next ⇒ `next`; else `ready`.
  Source string `book_chapters:<read>/<total>`, parallel to `legacy_chapters:`.
- `bob ref list/show/find` rows gain an additive
  `book: { project, chapters: { total, read, skipped, current, rows[] } }` object
  (rows only on detail reads — not in keystroke paths). Reading Board and Bob Refs
  stay one row per book with a `4/17 · next …` kicker; Mac Capture is a thin client
  and needs no protocol change.
- `bob ref today` on a book returns the current chapter (`task.block_id: ch-NN`) —
  the JSON contract break. Land as `feat(ref)!:` on the daily release train; never
  touch versions or the changelog (`decisions:bob-cli-releases-ride-a-daily-train`).

### Writers that gain a book branch

- **Overwrite** (`-f overwrite`), three paths inside the existing transaction:
  (1) *classic book* ⇒ **promotion** — create `book_<id>` under the task's current
  parent, turn the `^ref-<slug>` line into `^prj` (keeping `[created::]`,
  `[fresh::]`, LINKS/LINKED FROM subtree), rewrite every inbound link and
  dependency id one-to-one to `book_<id>#^prj` with the rule nav promotion already
  uses, mint chapters, re-project the ref note and parent catalog, one scoped
  commit; (2) *book project with untouched chapters* ⇒ replace the chapter set;
  (3) *book project with progress* ⇒ keep every chapter task, refresh
  `chapters.json` only, warn with a diff; never delete a started or closed chapter.
  Re-runs adopt (crash recovery = adoption, never a second project). Preimage
  checks and the `-P`-must-match refusal stay.
- **Reparent** moves the book *project* (new ownership row in the shared residence
  vectors, Rust + JS twins); the ref note's parent stays the project; the task
  mover keeps refusing `^prj` selections.
- **Rename** renames the pair (`book_<old>` → `book_<new>`) with the existing
  inbound-link and `[id::]` rewrites.
- **Birth** hooks at the shared layer (`reading_plan.rs::plan_birth_task`) so
  create, scan intake, capture jobs, Keep, and Mac capture all produce the same
  shape, under the existing ingest locks and scoped commit
  (`decisions:references-are-ingested-at-birth`). Refusals before any write:
  basename collision, terminal/non-project parent. Bump `pipeline_version`.

[The overwrite-paths diagram](#figure-overwrite-preserves-progress) shows the branch
taken for a classic book versus an existing book project, and how any chapter progress
turns replacing the chapter set into keeping every chapter task.

<div id="figure-overwrite-preserves-progress">

```mermaid
---
title: "Proposed: how does overwrite preserve book progress?"
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 16
    wrappingWidth: 200
---
flowchart TD
  CLASSIC{{"`**Classic book?**`"}}
  PROGRESS{{"`**Any chapter progress?**`"}}
  PROMOTE["`**Promote reading task**<br/>Keep dates, relations; rewrite links`"]
  CREATE["`**Create chapter tasks**<br/>Re-project reference and catalogs`"]
  KEEP["`**Keep every chapter task**<br/>Refresh chapters.json; warn with diff`"]
  REPLACE["`**Replace chapter set**<br/>Untouched chapters only`"]
  CLASSIC -.->|"Yes"| PROMOTE
  PROMOTE -.->|"Then"| CREATE
  CLASSIC -.->|"No: existing book project"| PROGRESS
  PROGRESS -.->|"Yes"| KEEP
  PROGRESS -.->|"No"| REPLACE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class CLASSIC,PROGRESS decision
  class PROMOTE,CREATE,REPLACE focus
  class KEEP outcome
  class CLASSIC,PROGRESS,PROMOTE,CREATE,KEEP,REPLACE proposed
```

_Overwrite preserves chapter tasks once progress exists; classic books are promoted, untouched chapter sets can be replaced, and reruns adopt._

</div>

## Verified facts the design rests on

Checked by the lead this turn unless credited; file references are at bob-cli
`a5ce8a61`:

- `ref/books/four_thousand_weeks.md` is the only `ref/books/` note: frontmatter v2
  (`parent: "[[gtd]]"`, `pipeline_version: highlights-ref-mvp-3`), body = H1 +
  `![[gtd#^ref-four-thousand-weeks]]` + empty Highlights region. The reading task at
  `gtd.md:41` is Ready with `[fresh::]`/`[created::]`, and `gtd.md:47` holds an
  inbound relation (`implemented by` from `^find-new-productivity-book`); cld/cdx
  also found a mention from `bob#^audible-ref`. Promotion must rewrite these.
- Reading-task discovery (`src/native/ref_tasks/facts.rs:100-145`): one branch
  collects lines with `^ref-` caret ids; a second collects `#ref`-token task lines
  (embeds excluded) and resolves the **first wikilink** — block id not consulted. So
  `- [ ] #task #prj #ref [[ref/books/<id>|<Title>]]! #hide ^prj` is discovered today
  with no index change. Multiple open claimants raise `multiple_open_ref_tasks`
  (`select.rs`), so chapters must not carry `#ref`.
- The Project Task glossary pins the project task to the exact block id `^prj`; the
  `^prj` line carries the project's date and dep links, and while either blocks it
  every open resident is Blocked (`decisions:projects-block-from-prj-line`).
- `lopdf` 0.40.0 is already the pinned dependency and ships
  `Document::get_toc()` (`lopdf-0.40.0/src/toc.rs:91`) — no new crate for PDF
  outlines.
- The saved Audible source (`.bob/ref-sources/books/four_thousand_weeks--…/
  audible.json`, `source.md`) holds 22 outline rows; `audiobook/chapters.rs` already
  classifies `front | part | chapter | back`. Selected reading units: Introduction +
  chapters 1–14 + Afterword + Appendix = **17**; Opening/End Credits, two Part
  dividers, and the Excerpt are excluded.
- The successor-offer machinery already groups "project-finished pull-ins"
  (glossary: Successor Offer), which is the ready-made "close the book" prompt, and
  `#hide` lifts from `^prj` when no unhidden open residents remain, putting it in
  the PROJECTS walk tier (`decisions:recurring-occurrences-walk-when-due`).
- PDF outline quality in `~/Sync/var/books/` is bimodal (cld and grk, independent
  surveys agreeing): roughly half classify cleanly (Algorithms to Live By — lead
  re-verified with `mutool show … outline`), a third need rules (DDIA part descent,
  Pragmatic Programmer HTML entities, Think Stats subsections), and some are junk or
  absent (GTD, Mythical Man-Month, Seven Habits). Consequence: previews, overrides,
  and fail-open are mandatory; the outline is never authoritative after birth.
- The library holds 12 `books` records, 11 legacy zorg ones with retained chapter
  history (cdx, via `bob ref list -t books -f json`). "All books" must not mean a
  scan resurrects finished books as open work.
- The `bob-cli-w0` epic deliberately deferred chapter checkboxes; it delivered the
  browserless books route and the dossier PDF. This feature is the work layer that
  epic postponed — reopening the non-goal is correct now that chapter-scale work has
  a home, while the non-goals that matter (no checkboxes in the library note, no
  Audible progress automation, no DRM) stay closed.

## How the four reports relate

Lead consolidation of four independent swarm reports (`__cdx`, `__cld`, `__grk`,
`__mus`, siblings in this directory) plus the lead's own verification, 2026-12-09.
Research only: nothing in the vault, the repos, or SASE memory was changed.

The reports converged independently on the core: book project at reference birth,
`^prj` as the single `#ref` reading task, ordinary chained chapter tasks, catalog in
the ref note, state derived never stored, explicit book close, `books` ref_type only,
fail-open on missing outlines, additive JSON with one row per book, and Algorithms to
Live By as the natural second verification book (3 of 4). Distinctive contributions:

- **cld** — deepest mechanism audit: discovery matches `#ref` + first wikilink (never
  the block id), born-settled chain (reconcile/sync no-ops at birth), task-link rings
  as the zero-staleness state painter, Ref Card Chapters cabinet with a proportional
  book spine, `chapters.json` in the write-once source store, `-c FILE` authored
  outlines, `-W/--whole-book` opt-out, `archive_keep: off`, PDF outline survey.
- **grk** — the clearest deadlock analysis (`^prj` must not depend on chapters), the
  `#hide` lift as the "close the book" prompt, junk-outline refusal heuristics and
  the chapter cap, catalog grammar aligned with `## Projects`, two Mermaid figures
  (object model, chapter lifecycle — PNGs beside the `__grk` report).
- **mus** — the most complete lifecycle sweep (reparent, rename, reread, scan,
  doctor, archive), rolled-up `ch f/t` counts in every queue surface as MVP scope,
  and the strongest warnings about breaking the one-selected-live-task identity join.
- **cdx** — the regeneration/history problem (overwrite after progress, archived
  chapters, catalog diffs), skipped ≠ read bookkeeping, deliberate legacy adoption
  (12 book records in the library, 11 legacy), locator typing (physical page vs
  printed label vs audio offset), and the transactional promotion procedure.

### Disagreements and rulings

| Question | Positions | Ruling and why |
| --- | --- | --- |
| Block id of the promoted reading task | cdx/cld/grk: `^prj`, rewrite inbound links. mus: keep `^ref-<slug>` as the `^prj` line's id to avoid rewrites | **`^prj`.** The Project Task glossary identifies the project task "by the exact trailing block ID `^prj`"; a `#prj` line under a different id breaks `bob projects sync`, cancel, and the walk. Discovery is unaffected: `ref_tasks/facts.rs` matches `#ref` + first wikilink in a branch independent of `^ref-` ids (verified by the lead). Inbound-link rewriting already exists in nav's promotion machinery. |
| Book project filename | cld/cdx: `book_<ref-id>.md`; grk: `<parent>_<ref-id>.md` (capture convention); mus: `prj_books/<stem>.md` | **`book_<ref-id>.md` at the vault root.** Ledger links read as `[[book_four_thousand_weeks#^ch-03]]` with the book name visible; `book_` + Tab groups every book in the switcher; the ref id is already unique across `ref/`. The parent is variable context, the book is not. Projects live at the root today; no new directory convention. Refuse on basename collision. |
| Chapter block ids | cld/grk: `^ch-NN` / `^ch-<slug>`; mus: `^ref-<slug>-cNN` | **`^ch-NN`** (zero-padded), `^ch-<slug>` for unnumbered units (`^ch-intro`, `^ch-afterword`), `-2` on collision. The note stem already names the book; dependency ids come out as `book_four_thousand_weeks__ch-03` via the house helper. |
| How state reaches the ref note | cld: stored structure + painted state (rings + cabinet); grk: stored glyphs; mus: table rewritten at sync time; cdx: hybrid with a textual fallback | **Painted (cld).** Stored glyphs or sync-time tables need a writer on every close path (Rust capture, JS cycler, nav) or go stale for hours — the exact failure `decisions:reference-parent-is-projected-eagerly` closed. Task-link rings already follow live task state on the same frame with zero new writers. Stored bytes carry links, titles, parts, and lengths only; `bob ref scan` heals structure. Plugins-off degrades to a plain linked table of contents, which is acceptable. |
| No usable chapter source | cld/grk: empty book project + warning; mus: single synthetic "Read <Title>" chapter; cdx: explicit "Set up chapters" task | **Empty book project + one warning.** The `^prj` *is* the reading task, so an empty project degrades exactly to today's single-task behavior — and because it has no open residents, `#hide` never applies, so the visible `^prj` nags in the PROJECTS tier until chapters arrive. mus's synthetic chapter duplicates `^prj`; cdx's setup task is a third moving part. Recovery: `bob ref create … -c FILE -f overwrite`. |
| `bob ref today <book>` target | cdx/cld/grk: current chapter; mus: `^prj` | **Current chapter** (In Progress/Next first, else first open unblocked in chain order; empty book falls back to `^prj`; fully blocked books refuse with the named blocker). Linking `^prj` recreates the one-blob book. This is the `!` JSON break (`task.block_id` becomes `ch-NN`). |
| Appendix of Four Thousand Weeks | cdx/cld: include (17 units); grk: back matter (16) | **Include — 17 chapter tasks.** With no auto-close, grk's "afterword must be able to finish the book" argument loses force; the book never closes itself. The Audible appendix is 15 min of substantive authored content, and one cancel (= skip) removes it. Credits, part dividers, and the publisher excerpt stay non-tasks for everyone. |
| Chapter 1 freshness at birth | grk/mus: stamped fresh; cld: unstamped (NEW once) | **Stamped `[fresh::]`,** matching today's observed reading-task birth (`gtd.md:41` carries `[fresh:: 2026-12-08]` from creation). Later chapters stay unstamped: they arrive stamped through a successor pick or as NEW/TICKLER per existing rules. |
| Chapter marker tag | cld: `#chapter`; grk/mus: none; cdx: catalog association | **`#chapter`.** It is load-bearing, not decoration: annotation follow-ups also live in the book project, so progress counts (4/17) and the scan backstop that re-projects the catalog need a robust way to tell chapters from other residents, in both the Rust and JS engines. It mirrors `#ref`/`#prj` and is queryable. |
| Persisted chapter structure | cld: `chapters.json` in the write-once source store; cdx: mutable versioned book-plan catalog | **`chapters.json` (cld)** beside `audible.json`/`source.md` per `decisions:reference-sources-are-preserved-write-once`: ordered entries with block id, role, part, locator, length. After birth the chapter *tasks* are the source of truth; overwrite writes a new source version. cdx's mutable catalog solves identity problems (rename, reorder) that block ids + existing rename machinery already solve, at the cost of a new mutable store. Revisit if chapter-set diffs grow complex. |
| Second verification book | cld/grk/mus: Algorithms to Live By; cdx: Think Stats | **Algorithms to Live By** for the live create (flat clean outline — verified by the lead: Introduction, chapters 1–11, Conclusion = 13 story chapters after filtering Title Page/Copyright/Dedication front matter and Notes→Copyright back matter; thematically adjacent; Bryan may actually read it before canceling). **Think Stats** (225 pp, 164 nested outline entries, 14 numbered chapters) joins DDIA, GTD, and Mythical Man-Month as classifier dry-run/fixture tests — that is where nested-bookmark stress belongs, not in the user-facing demo. |
| Reading-state derivation | cld/cdx: chapters feed started-ness; mus: `^prj` mark only | **Chapters feed it**, exactly as the legacy branch already does (`ref_library/status.rs:162-184` derives finished/started/queued from `legacy_chapter_statuses`). Source string `book_chapters:<read>/<total>`. State is monotonic (done chapters stay done), so mus's flicker worry does not materialize. |

## Alternatives rejected

Consolidated: Chapter reqs under one task (reqs never walk, block, or link —
`task-reqs-are-met-with-their-task`); chapter subtasks in the parent note (17 rows
in `gtd.md`, no lifecycle); tasks in the ref note (breaks "holds no open tasks");
N `#ref` chapter tasks (breaks the one-owner index); keeping a separate whole-book
task beside `^prj` (double tracking — the thing Bryan wants to stop); lazy chapter
creation on close (new close-time writer in two engines, loses forward visibility);
a `sequential: true` project flag (second blocking mechanism every engine must
learn); storing state glyphs or a progress field (stale projections); `^prj`
depending on the last chapter (deadlock); auto-closing the book (no project
auto-closes anywhere in Bob); per-chapter references (multiplies identity edge
cases by N); parsing printed TOC pages (fragile; fail open instead); applying
chapters to non-book ref types (a paper is already chapter-sized).

## Implementation map and phasing

New module `src/native/books/`: `outline.rs` (model + classifier, `ChapterRole`
promoted from `audiobook/`), `sources/{audible,pdf_toc,authored}.rs`, `project.rs`
(settled project renderer reusing `format_dependency_line`, `dependency_id`,
status-group settle, `stage_parent_projects_catalog`), `catalog.rs` (the
`## Chapters` projection + `chapters.json`).

| # | Phase | Size |
| --- | --- | --- |
| 1 | Contract: `docs/books.md`, decision record, glossary terms (via `/sase_memory_write`); update Reference Task / Reference Note / Project Task strands whose one-owner wording becomes incomplete | S |
| 2 | `BookOutline` + three sources + classifier; fixtures: flat, parts, nested-chapter children (Think Stats), no outline, broken outline (GTD), entity titles; `-c`, `-W`, `-d` plan output | M |
| 3 | Book birth at the shared layer: settled project, parent catalog, ref note `## Chapters`, `chapters.json`; reconcile/sync no-op tests | L |
| 4 | Reading state, additive JSON `book` object, Today pill, `bob ref today` current chapter (`!`) | M |
| 5 | Overwrite promotion + chapter reconciliation; reparent/rename book branches; residence vectors (Rust + JS) | L |
| 6 | Scan backstop for the catalog projection; doctor chapter-chain health row (warn, not fail) | S |
| 7 | bob-plugins: Chapters cabinet + spine, `[!chapters]` CSS, `#chapter` task-tag mark, Cmd+Enter page jump, Reading Board chip | M |
| 8 | Live verification (below) | S |

This is one epic across bob-cli and bob-plugins; Mac Capture needs nothing
(optionally a `4/17` subtitle from existing row fields). Tests: the behavior table
in `__cdx` §8 is the strongest checklist (common pipeline shape across producers,
owner uniqueness, chain integrity, offer semantics, outcome distinctions,
regeneration idempotence, transaction recovery, presentation including
plugins-off). Use generated tiny PDFs and sanitized chapter fixtures; never commit
Bryan's book PDFs.

## Verification plan

Acceptance, post-implementation:

1. **Four Thousand Weeks — overwrite promotion.**
   `bob ref create 'https://www.audible.com/pd/1250834384' -f overwrite -d`, review,
   then without `-d`. Expect: `book_four_thousand_weeks.md` (`parent: [[gtd]]`,
   `task_type: READ`, `archive_keep: off`), `^prj` keeping the old
   `[created::]`/`[fresh::]`, 17 chapters (`^ch-intro` Ready + fresh, 16 × `[?]`),
   `gtd.md` loses the reading row and lists the project,
   `^find-new-productivity-book` and `bob#^audible-ref` links resolve to
   `book_four_thousand_weeks#^prj`, ref note parent/embed/catalog as specified,
   reconcile and projects-sync dry runs report no changes,
   `bob ref today four_thousand_weeks -d` targets `^ch-intro`. Re-run the preview:
   no duplicate project, no progress reset. Leave unread chapters unread.
2. **Algorithms to Live By — PDF live create (Bryan cancels after).**
   `bob ref create "$HOME/Sync/var/books/Intelligence/Cognitive Science/Algorithms to Live By: The Computer Science of Human Decisions - (Christian & Griffiths) .pdf" -t books -T "Algorithms to Live By" -A "Brian Christian & Tom Griffiths" -N algorithms_to_live_by -P gtd -d`,
   then without `-d`. Expect 13 chapters (`^ch-intro`, `^ch-01`…`^ch-11`,
   `^ch-conclusion`) with page locators, front/back matter filtered. The filename's
   `:`/`&`/trailing-space tests path handling. Then
   `bob projects cancel book_algorithms_to_live_by` exercises
   `decisions:project-cancel-takes-its-work` for free: every chapter canceled with
   a 📁 log, reference `abandoned`.
3. **Classifier dry runs (nothing written):** DDIA (part descent → Preface +
   chapters 1–12), Think Stats (nested subsections → exactly 14 chapters), GTD
   (junk outline → empty project warning), Mythical Man-Month with `-c FILE`
   (authored outline).

## Glossary drafts

Author via `/sase_memory_write` at implementation.

**Book Project** *(aka book prj)*

> A [[project-note]] that holds the reading of one `books` [[reference-note]]. Bob
> creates it when the reference is filed, as `book_<ref-id>.md` under the parent the
> book was filed to. Its [[project-task]] is also the book's [[reference-task]]:
> `- [ ] #task #prj #ref Read [[ref/books/<id>|<Title>]]! ^prj`. Its residents are
> the book's [[chapter-task]]s, chained in reading order, plus any follow-ups. The
> reference note's `parent:` is the book project and the reference embeds its
> `^prj`. A book project is recognized by a `^prj` carrying `#ref`, never by a
> frontmatter key or its name. Book-level gestures are project gestures: canceling
> abandons the book (chapters cancel with it and return on reopen); scheduling the
> `^prj` or adding prerequisites holds every chapter; closing the `^prj` after the
> last chapter marks the book read — never automatic. Its reading state derives
> from its chapters (`book_chapters:<read>/<total>`). It keeps closed chapters
> (`archive_keep: off`) as the book's reading journal. A reread mints a new book
> project; `-f overwrite` reuses this one. Not the reference note, a `ref/books/`
> folder, or the legacy zorg book notes. See `docs/books.md`.

**Chapter Task** *(aka chapter)*

> One `#task #chapter` checkbox in a [[book-project]] for one readable unit of the
> book: a numbered chapter, or a substantive unnumbered one (introduction, preface,
> afterword, appendix). Parts, credits, front and back matter, and publisher
> excerpts never get one. Its block id is `^ch-NN` (or `^ch-<slug>`); its text is
> the chapter title and length (`· 21 min`, `· 17 pp`). Its Depends-On line names
> the previous chapter ([[task-dependency-link]]) — the first chapter has none — so
> only the next unread chapter is open and the rest stay Blocked. Closing a chapter
> recovers the next and offers it as a [[successor-offer]]; canceling a chapter
> skips it (skipped is never counted as read); deleting its Depends-On line reads
> it out of order with no other ceremony. It never carries `#ref`, so it is never
> the book's [[reference-task]]; its type inherits the book project's `task_type:`.
> In the reference note, the `## Chapters` catalog links every chapter task in
> reading order, and task-link rings paint each as read, up next, or not yet ready.
> Not an Audible chapter row, a PDF outline entry, a part, an
> [[annotation-section]], or a [[task-requirement]]. See `docs/books.md`.

## Governing decisions to cite in the plan

`reference-parent-is-projected-eagerly` (ref parent follows `^prj`; book branch in
reparent + residence vectors) · `references-are-ingested-at-birth` (one ingest
batch) · `reference-sources-are-preserved-write-once` (`chapters.json`) ·
`reference-ids-follow-file-stems` / `reference-renames-keep-identity`
(`book_<id>`, rename pair) · `task-deps-are-depends-on-links` (the chain) ·
`projects-block-from-prj-line` + `subprojects-inherit-project-blocking` (book-level
holds; no `^prj`→chapter edges) · `project-cancel-takes-its-work` (abandon/restore)
· `unblocked-tasks-are-offered` + `unblocked-tasks-resurface-as-ticklers` (next
chapter) · `capture-link-drops-blocking-deps` (skip-ahead) · `task-lanes-are-sticky`
(Up next never mutates lanes) · `note-ready-cap-counts-the-lane` (chain keeps one
counted row) · `recurring-occurrences-walk-when-due` (unhidden `^prj` walks in
PROJECTS) · `cabinets-absorb-catalogs-at-render-time` +
`album-tracks-are-stored-projections` (stored catalog, painted state) ·
`card-editors-cover-authored-type-fields` (no new authored keys) ·
`mac-capture-is-a-thin-client` (additive JSON only) ·
`bob-cli-releases-ride-a-daily-train` (`!` break, no version edits). Record one new
decision: *books are read chapter by chapter in a book project* (claim, rejected
alternatives, and reopen conditions as drafted in `__cld` §6.2).

## Open questions

Each with a recommended default:

1. **Project stem** — default `book_<ref-id>.md` at the vault root; refuse on
   collision.
2. **Finishing** — default explicit `^prj` close via the `#hide` lift and
   project-finished pull-in; no auto-close.
3. **Opt-out** — default ship `-W/--whole-book` (classic single-task shape); only
   `ref_type: books` ever gets chapters in v1.
4. **`archive_keep: off` on book projects** — default yes.
5. **Capture-link on a Blocked chapter** — default keep both house behaviors
   (capture drops the chain; Obsidian link raises the prerequisite) and document
   the difference in `docs/books.md`.
6. **Appendix-type units** — default include as chapters; cancel = skip.
7. **Chapter 1 freshness** — default stamped `[fresh::]` at birth, matching
   today's reading-task birth; chapters 2…N unstamped.
8. **Outline chapter cap** — default 40; above it, treat as no confident source.
9. **Second verification book** — default Algorithms to Live By (live), Think
   Stats and friends as dry-run fixtures; see the
   [verification plan](#verification-plan).
10. **Chapter marker** — default `#chapter` tag on chapter tasks.

## Recommended solution for the planner

Build book projects with chained chapter tasks at the shared reference-birth layer,
promote Four Thousand Weeks' existing reading task into
`book_four_thousand_weeks#^prj` via the
[extended overwrite transaction](#writers-that-gain-a-book-branch), paint state
rather than store it, fail open on missing outlines, and
[verify](#verification-plan) with the Four Thousand Weeks promotion plus a live
Algorithms to Live By create that Bryan cancels. Nearly all of the behavior is
existing machinery meeting a new shape; the genuinely new surface is
[chapter discovery](#chapter-discovery) (one classifier, three sources), the
[`## Chapters` projection with its cabinet](#the-ref-note-and-the-beautiful-layer),
and the book branches in overwrite, reparent, rename, today, and the residence
vectors.
