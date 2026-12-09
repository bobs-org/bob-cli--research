# Book projects and chapter tasks

> **Research query:** How should Bob turn book ref notes into chapter-scale work — a book project whose project task is the reading task, one chained chapter task per story chapter, and a chapter list in the ref note that shows read / next / blocked — for every book, Audible and PDF alike? Critique the request, adjust requirements that need adjusting, and recommend a solution.

## Bottom line

**Verdict: build this, with a split that the request as written almost has and then blurs.** A book is a multi-week project. A chapter is a session. Filing *Four Thousand Weeks* as one `#ref` row in `gtd.md` is why the note feels empty and the work feels too big. Promote each `ref_type: books` ingest into a **book project**, keep the reference note as the library object, and let **chapter tasks** in that project be the unit that walks, links, and unblocks.

The instinct is right. Three requirement changes are load-bearing:

1. **The reference note still holds no open tasks.** Chapters appear there as a bob-owned `## Chapters` catalog that *mirrors* chapter-task status. Putting checkboxes in `ref/books/…` would break the v2 reading-task contract.
2. **The book project's `^prj` is the reading task, and it must stay unblocked by its own chapters.** A `^prj` that Depends-On a resident chapter deadlocks the whole project (`decisions:projects-block-from-prj-line`). The chain lives *between* chapter tasks. Closing the last chapter *unhides* `^prj` so the book walks in PROJECTS until Bryan closes it.
3. **`bob ref today` on a book links the current chapter**, the unique unblocked open chapter task. Linking `^prj` would recreate the one-blob book.

Do this for every `ref_type: books` birth and overwrite. Local PDFs stay `papers` unless `-t books` is passed. Papers, blogs, chats, and podcasts stay one reading task.

## Critique of the request

The request is a good idea. A chapter is the right GTD atom for a book, and a project is the right container for a chain of them. Live vault evidence agrees:

- `~/bob/ref/books/four_thousand_weeks.md` is 34 lines: YAML, an H1, `![[gtd#^ref-four-thousand-weeks]]`, and an empty Highlights region. Blog, podcast, and paper v2 notes use the same skeleton. The Audible *dossier PDF* is already the beautiful object (cover, byline, 22-row chapter table, publisher overview). The *note* has nowhere to show "I am on chapter 2."
- The reading task is a single Ready row in `gtd.md`. Closing it means "I finished the book." That is the wrong size: the dossier lists ~16 story chapters and 6 h 13 min.
- Bryan already ran this experiment in zorg. `ad_tech_book.md` is a book hub with sixteen `## [[chapters]]` rows (`Introduction`, `Advertising Basics`, …), each a dated `[[read]]` item with a page. The Bob v2 library flattened that into one `#ref` task. This request restores the zorg grain inside Bob's project and dependency machinery.

The request also over-reaches in two places, and under-specifies a deadlock.

**Over-reach: chapter checkboxes in the ref note.** `glossary:Reference Note` says a reference "holds no open tasks" and shows its reading task through a managed embed. Annotation follow-ups, Highlights, and the Ref Card all assume that. A catalog in the note can show read / next / blocked. Tasks cannot live there.

**Over-reach: "the ref task *is* the project task" without saying what that does to reparent, today, and reread.** Today the reading task is a movable `#task #ref ^ref-<slug>` whose residence *is* the ref's parent (`decisions:reference-parent-is-projected-eagerly`). A `^prj` cannot leave its project note. That is workable if reparenting a book moves the *project*, and if `bob ref today` aims at the current chapter. It is a contract change (`!` on `bob ref today` / `ref list` / `ref show` task identity for books).

**Under-specified deadlock.** If `^prj` Depends-On the last chapter (or all chapters) so the project "completes when the book is read," then while those deps are open the `^prj` is Blocked, and *every resident chapter is Blocked*. The first chapter could never start. The chain must be chapter-to-chapter only.

A week ago the Audible-books research listed "no chapter checkboxes" as a named non-goal. That ban was right about the *ref note* and about Audible DRM/progress sync. It was wrong as a permanent ban on chapter-scale *work* once Bryan actually started the book. The one-task model filed the book. It did not make listening a reasonable next action. This design keeps the non-goal that matters (no checkboxes in the library note, no Audible progress automation) and lifts the one that was blocking the GTD grain.

Creating a project at birth, not lazily on first listen, is the right call. The chapter catalog needs real tasks to mirror. A reading task is already created at birth; the extra cost is one project note and one catalog row on the parent area.

## Explicit requirement adjustments

Call these out as changes to the request, with the recommended default.

1. **Chapters in the ref note are a catalog, not tasks.** Same ownership as `## Projects`: bob owns the `> [!chapters]` callout; Bryan owns the heading. Status is derived from chapter tasks.
2. **`^prj` is tagged `#ref #prj` and is the reading task. It does not depend on chapter tasks.** Completion is a later, explicit close of `^prj` after the last chapter, using the existing `#hide` surfacing rule.
3. **Only story chapters become tasks.** Front, part, and back rows stay dividers in the catalog. For *Four Thousand Weeks* that is Introduction + 14 numbered chapters + Afterword (16 tasks). Opening Credits, Part I/II, Excerpt, End Credits, and Appendix stay non-tasks. Introduction and Afterword are story; Appendix is back matter so "finished the afterword" can finish the book.
4. **`bob ref today` and a capture-link of the book `#ref` task target the current chapter.** The unique unblocked open chapter is the current chapter. When every story chapter is closed, the command hints to close `^prj`.
5. **Reparenting a book moves the book project.** `bob ref reparent four_thousand_weeks bob` changes the *project's* parent from `gtd` to `bob` and rewrites both Projects catalogs. The ref note's parent stays the project.
6. **Local PDFs are books only with `-t books`.** Create's default for a local PDF remains `papers`. Dumping `AIMA.pdf` without `-t books` must not mint 40 chapter tasks. Audible URLs already default to `books`.
7. **Fail open when chapters are missing.** No outline, a junk outline, or a failed Audible chapter fetch still files the book project and the `^prj` reading task. The catalog says there is no chapter list. One warning. Same fail-open as today's Audible chapter fetch.
8. **First chapter is Ready and fresh, not Next.** Matching today's single reading task. `bob ref today` is what raises it.
9. **Cap story chapters at 40.** Above that, file the project with no chapter tasks, warn, and leave a repair path. Protects textbooks whose outline is every heading.
10. **Book project `task_type` is `plan.reading_type` (default `READ`).** Otherwise chapter tasks under `gtd` (`task_type: PLAN`) inherit PLAN, and listening lands in the wrong Pomodoro.
11. **Do not auto-close `^prj`.** Do not auto-link the next chapter. Offers and `#hide` surfacing already do the humane thing (`decisions:unblocked-tasks-are-offered`, projects `#hide` rules).
12. **Reread (`-f reread`) mints a new book project** for `stem__vN`, same as a new reading. Overwrite (`-f overwrite`) adopts the existing project and reconciles the chapter list by index.

## What exists today

### The filed book

`ref/books/` currently holds one note, `four_thousand_weeks.md`:

- `ref_type: books`, `parent: "[[gtd]]"`, `status: ready`
- Reading task in `gtd.md`: `- [ ] #task #ref [[ref/books/four_thousand_weeks|Four Thousand Weeks]] ^ref-four-thousand-weeks`
- Dossier PDF at `lib/books/four_thousand_weeks.pdf` (2 pages, 159k, bookmarks "Chapters" and "Publisher overview")
- Write-once source plus `audible.json` with 22 raw chapter rows (roles are classified at render time in `audiobook/chapters.rs`)

`bob-cli-w0` already landed identity, the dossier, the `books` route, Ref Card byline, Bob Refs tint, and `refs.base /books`. This request is the *work* layer that epic deferred.

### Machinery that should be reused, not rebuilt

| Need | Existing owner |
| --- | --- |
| Project note + `^prj` + parent `## Projects` catalog | capture project-note path; `bob projects sync` |
| Sequential blocking | Depends-On line (`decisions:task-deps-are-depends-on-links`) |
| One unblocked next action | derived `[?]` + first chapter with no deps |
| Close chapter → continue today | successor offers of recovered dependents |
| Close chapter, stop for the day | `[unblocked::]` tickler |
| Skip ahead | `decisions:capture-link-drops-blocking-deps` |
| Abandon the book | `decisions:project-cancel-takes-its-work` |
| "The book is done, close it" | `#hide` comes off `^prj` when no unhidden open residents remain; `^prj` walks in PROJECTS |
| Ref parent follows the reading task | `decisions:reference-parent-is-projected-eagerly` |
| Catalog in the note, cabinet on the card | `decisions:cabinets-absorb-catalogs-at-render-time` |
| Ready-lane flood if someone drops the chain | `decisions:note-ready-cap-counts-the-lane` (default 5) |
| Story vs front/part/back | `ChapterRole` in `audiobook/chapters.rs` |
| PDF outline bytes | `lopdf` already in-tree (`pdf_meta.rs`, `pdf_dests.rs`); `mutool show FILE outline` works on this host |

### Chapter sources, empirically

Audible *Four Thousand Weeks* (classified with today's rules, plus adjustment 3):

| Role | Rows |
| --- | --- |
| Front | Opening Credits |
| Part | Part I, Part II |
| Story (tasks) | Introduction, ch. 1–14, Afterword |
| Back | Appendix (typo `Apendix` in the catalog), Excerpt, End Credits |

PDF outline quality in `~/Sync/var/books/` is bimodal:

| File | Outline | Usable story chapters |
| --- | --- | --- |
| *Algorithms to Live By* (Christian & Griffiths), 288 pages | Clean flat list | Introduction, 1–11, Conclusion (13) |
| *Getting to Yes* (Fisher) | Nested parts + numbered chapters | 8 method chapters after filtering |
| *How to Create a Mind* (Kurzweil) | Nested; ch. 9 incorrectly parents 10–Epilogue | Repairable with "top-level plus numbered" |
| *Getting Things Done* (Allen) | Cover, Contents, "Part 1.", Index | Junk; fail open |
| *Seven Habits*, *On Intelligence* | Empty | Fail open |
| Four Thousand Weeks *dossier* | "Chapters", "Publisher overview" | Must use Audible metadata, never this PDF's outline |

That split is the whole PDF design: **trust a clean outline, refuse a junk one, never parse TOC pages in v1.**

## Recommended solution

### Object model

**Reader question:** Where does a filed book live?

**Answer:** The area parents the book project. The project hosts the reading task (`^prj`) and the chapter chain. The reference note parents to the project, embeds `^prj`, and stores a bob-owned chapters catalog that mirrors those tasks.

![Where does a filed book live?](book_homes.png)

**Caption.** A book is three homes that agree: the area lists the project, the project holds the work, and the reference note holds the material plus a catalog of that work. (Rendered 657.435 × 514 px, fit 99.3%, Mermaid CLI 12.0.0.)

```
gtd.md                          type: area
└── gtd_four_thousand_weeks.md  type: project, task_type: READ
    ├── ^prj                    #task #prj #ref [[ref/books/four_thousand_weeks|Four Thousand Weeks]] #hide
    ├── ^ch-01 … ^ch-16         chapter tasks, chained Depends-On
    └── parent of
        ref/books/four_thousand_weeks.md
            embed ![[gtd_four_thousand_weeks#^prj]]
            ## Chapters   bob-owned [!chapters] catalog
            ## Highlights
```

**Book project.** A project note created at ingest of a `ref_type: books` reference. Filename follows capture: `<parent-route>_<ref-stem>.md` at the vault root (`gtd_four_thousand_weeks.md`). `parent:` is the `-P` / marker parent that would have hosted the old reading task. `task_type` is `plan.reading_type`. `^prj` completion criterion is the book title as a `#ref` wikilink. `#hide` while any unhidden open chapter remains.

**Chapter task.** An ordinary `#task` resident of the book project, never tagged `#ref` (the locator expects one reading task per reference). Description is the story title (`Introduction: In the Long Run, We're All Dead`, `1. The Limit-Embracing Life`). Block id `^ch-NN` (zero-padded index in story order). Optional `[pages:: 11]` or a duration child for display. Chapter 1 has no Depends-On line. Chapter *k* Depends-On chapter *k−1*.

**Reference note.** Still `type: [[ref]]`, still no open tasks. `parent:` projects from `^prj`'s residence, which is the book project. The managed embed points at `#^prj`. A `## Chapters` section sits above `## Highlights`. Optionally embed the library PDF the way blogs embed companion audio: `![[lib/books/four_thousand_weeks.pdf]]` — for Audible that opens the 2-page dossier.

### Birth (one ingest transaction)

`decisions:references-are-ingested-at-birth` already files PDF, note, and reading task under one lock. Extend that batch:

1. Classify the target as a book (`ref_type: books`).
2. Collect story chapters (Audible classifier, or PDF outline — below). Fail open to an empty list.
3. Create the book project note if missing (overwrite adopts). Seed `^prj`, `task_type`, `## Tasks`.
4. Insert story chapter tasks in order, with Depends-On links from 2…N onto 1…N−1. Stamp chapter 1 `[fresh:: today]`. Leave 2…N to reconcile as `[?]`.
5. Insert the reading task as `^prj` (or, on overwrite of *Four Thousand Weeks*, **promote** the existing `gtd.md` `^ref-four-thousand-weeks` row onto `^prj`, rewriting inbound links from `^find-new-productivity-book` and `bob.md#^audible-ref` the way "Create project note from task" already does).
6. Write the ref note: embed `#^prj`, `parent: "[[gtd_four_thousand_weeks]]"`, `## Chapters` catalog.
7. Patch the area's `## Projects` catalog in the same batch.

Dry-run prints the project path, chapter count by role, and the current-chapter title.

### Chapter extraction

One shared `StoryChapter { title, role, start?, length?, page? }` list. Two adapters:

**Audible.** Already implemented in `audiobook/chapters.rs`. Reuse `ChapterRole::{Front, Part, Chapter, Back}`. Add to the back-matter denylist: `appendix`, `apendix` (the live typo), `notes`, `bibliography`, `index`, `acknowledgments`, `about the author`. Keep Introduction and Afterword as `Chapter`.

**Local PDF (`-t books`).** Read the outline with `lopdf` (in-process, CI-safe). Walk top-level entries; nested children of a Part-like parent become story rows; nested children of a Chapter-like parent are dropped (the Kurzweil "ch. 9 parents ch. 10" bug). Classify titles with the same front/part/back denylist plus PDF-only front matter: title page, copyright, dedication, praise, cover, contents, newsletter. Story titles that match `^\d+\.` or `^chapter\s+\d+` or Introduction/Conclusion/Afterword/Preface-as-story are kept.

Refuse the outline (empty story list + one warning) when:

- there is no outline
- story count is 0
- story count is 1 and the title equals the book title (the dossier case)
- story count is > 40
- more than half the top-level titles are back-matter words

Never OCR a printed table of contents in v1.

### The chapter chain and the close path

**Reader question:** What happens when a chapter is closed?

**Answer:** Closing a non-final chapter unblocks the next one and offers it as a successor. Closing the last chapter unhides `^prj`, so the book walks in PROJECTS until Bryan closes it and the reference becomes `read`.

![What happens when a chapter is closed?](chapter_lifecycle.png)

**Caption.** The next chapter is offered, never auto-linked. The book itself is closed by hand once its chapters are gone, using the project `#hide` rule that already exists. (Rendered 655.156 × 516 px, fit 99.6%, Mermaid CLI 12.0.0.)

This is entirely existing machinery:

- Depends-On makes chapters 2…N `[?]`.
- Closing chapter *k* recovers chapter *k+1*. The close gesture **offers** it (`decisions:unblocked-tasks-are-offered`). A pick links it Next under the same Pomodoro. Leaving it writes `[unblocked:: today]` and the next morning walk sees a TICKLER.
- Skip-ahead is a capture-link of a later chapter, which drops its own open prerequisites.
- When the last chapter closes, the project has no unhidden open residents, so `bob projects sync` removes `#hide` from `^prj`. Schema 13 already walks an unhidden `^prj` in PROJECTS (`decisions:recurring-occurrences-walk-when-due`). That is the "close the book" prompt.
- Checking `^prj` maps to `status: read` on the reference, same checkbox table as today.
- Canceling `^prj` cascades to every open chapter (`decisions:project-cancel-takes-its-work`) and maps to `abandoned`.

### Chapters catalog (beauty in the note)

Bob owns exactly the callout, in the `## Projects` grammar so cabinets and vault readers stay consistent:

```markdown
## Chapters

> [!chapters] 16 chapters · 0 read · next Introduction
>
> - **[[gtd_four_thousand_weeks#^ch-01|Introduction: In the Long Run, We're All Dead]]** · 18 min
> - ⛓️ **[[gtd_four_thousand_weeks#^ch-02|1. The Limit-Embracing Life]]** · 30 min
> - ⛓️ **[[gtd_four_thousand_weeks#^ch-03|2. The Efficiency Trap]]** · 30 min
> - ⛓️ **[[gtd_four_thousand_weeks#^ch-04|3. Facing Finitude]]** · 21 min
>
> - **Back matter**
>   - Opening Credits · 23 s
>   - Appendix · 15 min
>   - Excerpt · 20 min
>   - End Credits · 1 min
```

Glyphs, same as Projects catalogs (`docs/reference/vault-format.md`):

| Glyph | Meaning | User's words |
| --- | --- | --- |
| (none) | unique unblocked open chapter | next up to be read |
| ⛓️ | open, Blocked by a previous chapter | not ready yet |
| ✅ | `[x]` | read |
| ❌ | `[-]` | dropped |

Part dividers render as small-caps rules inside the callout (`Part I: Choosing to Choose`), matching the dossier, with no task link. Back matter is a closed subgroup, never tasked. For PDF books the trailing `· 18 min` becomes `· p. 11`.

The Ref Card grows a **Chapters** cabinet that absorbs this callout (`decisions:cabinets-absorb-catalogs-at-render-time`). The Reading Board stays **one row per book**, with a progress kicker `0/16 · next Introduction`. Bob Refs stays one row per book. Do not explode the board into sixteen rows.

Do not bake live status into the write-once dossier PDF (`decisions:reference-sources-are-preserved-write-once`). Status lives in tasks and the catalog. Overwrite may regenerate the dossier layout; it must not become a second progress ledger.

### Surfaces that have to learn "book"

| Surface | Change |
| --- | --- |
| Reading-task locator | For `ref_type: books`, the unique `#ref` `#prj` `^prj` in the book project *is* the reading task. Adopt the existing `^ref-four-thousand-weeks` row onto `^prj` on first overwrite, rewriting inbound links. |
| Managed embed | `![[gtd_four_thousand_weeks#^prj]]` |
| `bob ref today` | Resolve current chapter; link that. JSON `task.block_id` becomes `ch-01` (or `prj` only when no chapters remain). Mark `!`. |
| Capture-link of the book `#ref` | Same alias: link the current chapter. |
| `bob ref reparent` | Move the project note, then catalogs. Refuse a destination that is inside the book project. |
| `bob ref list` / `show` / Ref Card / Bob Refs | Still one reading lane per book. Add `chapters: {total, read, current}` from the catalog. Thin client: compute in bob (`decisions:mac-capture-is-a-thin-client`). |
| Annotation follow-ups | Still default to the parent note, which is now the book project. They land next to chapter tasks. Do not auto-file them under a chapter in v1. |
| Ready cap | Counts Ready chapter tasks in the book project. The chain keeps this at 1. Dropping the chain can CROWD the project; that is the cap doing its job. |
| Sibling walk | Book projects under `gtd` walk with other `gtd` projects (`decisions:tree-notes-walk-sibling-rings`). Open and closed books already split lanes. |

### Overwrite of *Four Thousand Weeks*

`bob ref create https://www.audible.com/pd/1250834384 -f overwrite -P gtd` (or the equivalent targeting the filed stem):

- Keep stem, id, dossier identity, `created`.
- Promote `gtd#^ref-four-thousand-weeks` into `gtd_four_thousand_weeks#^prj`.
- Mint 16 chapter tasks and the catalog.
- Drop the reading row out of `gtd.md` `## Tasks`. `gtd`'s `## Projects` gains **Four Thousand Weeks**. That is the visual win: the book leaves the area's task list and becomes a project on the area.

Inbound `implemented by` from `^find-new-productivity-book` must still resolve after the promotion.

### What "beautiful" means here

The dossier is already the cover. The note's job is to feel like a *book you are in the middle of*:

- Identity stays on the Ref Card (title, author, narrator, runtime, Listen).
- The embed under the H1 is the book-as-project, one click to `^prj`.
- The Chapters catalog is the progress spread: one unmarked row is where you are; everything below it waits; everything above it is done.
- The book project is the desk: chapter tasks, listening notes on those tasks, annotation follow-ups, Work Log per chapter.
- Closing a chapter offers the next one in the same Pomodoro. Stopping for the day leaves a tickler. Finishing the afterword puts the book on tomorrow's PROJECTS walk.

That is the same beauty rule as the Audible route — subtraction — applied to work: one current chapter, a visible spine, no second progress system.

## Alternatives considered

**Chapter reqs under one reading task.** Reqs complete with their owner and cannot be linked into a Pomodoro (`decisions:task-reqs-are-met-with-their-task`). A chapter you cannot start as today's work is the current problem again.

**Chapter tasks in the ref note.** Breaks "holds no open tasks," the embed contract, and follow-up filing. The catalog is the note-side representation.

**Keep a separate `#ref` reading task in `gtd` plus a book project.** Two book-level tasks. The request asked for one. The `^prj` *is* the reading task.

**`^prj` Depends-On the last chapter.** Deadlock with project-blocking. Rejected.

**Subprojects per Part.** Two extra notes for *Four Thousand Weeks*. Part dividers in the catalog are enough.

**Lazy project on first `bob ref today`.** The catalog would have nothing to mirror at birth. Birth already mints a reading task; minting the project then is the same kind of cost.

**Auto-link the next chapter.** Violates `decisions:unblocked-tasks-are-offered`. The offer is the beautiful gesture.

**Parse printed TOC pages.** Fragile, language-specific, and unnecessary when *Algorithms to Live By* already has a perfect outline and *GTD* would still be junk. Fail open.

**Apply to all refs.** A paper is already a chapter-sized atom. A podcast episode is too. Only `ref_type: books`.

**A new `books` area.** Tempting so `gtd`'s Projects catalog does not become a bookshelf. Default: hang under `-P` (today, `gtd`). An in-progress book *is* GTD work. Revisit if the catalog gets noisy; reparent moves the project.

## Verification

Two creates, as requested.

**1. Recapture *Four Thousand Weeks*** (Audible path, chapters from `audible.json`):

```bash
bob ref create https://www.audible.com/pd/1250834384 -f overwrite -P gtd
```

Expect: `gtd_four_thousand_weeks.md` with hidden `#ref` `^prj` and 16 chained chapter tasks; `gtd.md` loses the old reading row and lists the project; the ref note embeds `#^prj` and shows a `[!chapters]` catalog with Introduction unmarked and the rest ⛓️; inbound links from `^find-new-productivity-book` still resolve.

**2. File a PDF book Bryan can cancel after** — *Algorithms to Live By*. It is the cleanest outline in `~/Sync/var/books/`, thematically next to *Four Thousand Weeks*, 13 story chapters, 288 pages. Path (note the trailing space before `.pdf`):

`~/Sync/var/books/Intelligence/Cognitive Science/Algorithms to Live By: The Computer Science of Human Decisions - (Christian & Griffiths) .pdf`

```bash
bob ref create "$PDF" -t books \
  -T "Algorithms to Live By" \
  -A "Brian Christian and Tom Griffiths" \
  -N algorithms_to_live_by \
  -P gtd
```

Expect: `gtd_algorithms_to_live_by.md`, 13 chapter tasks (Introduction, 1. Optimal Stopping, …, Conclusion), Title/Copyright/Dedication as front, Notes/Bibliography/Index/… as back, catalog page numbers from the outline (`p. 6`, `p. 11`, …). Then `bob projects cancel gtd_algorithms_to_live_by` should cascade the chapters (`decisions:project-cancel-takes-its-work`).

Negative control, do not use as the demo: *Getting Things Done* (Allen) has a four-entry junk outline; *Seven Habits* has none. Those must fail open to a project with no chapter tasks.

## Glossary drafts

Author at plan time through `/sase_memory_write`. Suggested bodies:

**Book Project** (`book-project`)

A [[project-note]] created when Bob files a `ref_type: books` [[reference-note]]. It is the work home for that book: its [[project-task]] (`^prj`) is also the book's [[reference-task]] (`#task #prj #ref … ^prj`), and its `## Tasks` rows are the [[chapter-task]] chain. The reference note's `parent:` and managed embed point here (`decisions:reference-parent-is-projected-eagerly`). The book project's own `parent:` is the area or project that would have hosted a non-book reading task (`-P`). `task_type` is `plan.reading_type`. While any unhidden open chapter remains, `^prj` stays `#hide`; when the last chapter closes, `#hide` lifts and `^prj` walks in PROJECTS until it is closed (`read`) or canceled (`abandoned`). Canceling the book takes its open chapters with it (`decisions:project-cancel-takes-its-work`). Reparenting the reference moves this project. Not the reference note, a [[leaf-project]] in general, or a paper/blog/podcast reading task.

**Chapter Task** (`chapter-task`)

A sequential `#task` in a [[book-project]] for one story chapter of that book (Introduction, numbered chapters, Afterword/Conclusion). It is never tagged `#ref`. Its block id is `^ch-NN`. Chapter 1 has no [[task-dependency-link]]; each later chapter Depends-On the previous. Front matter, part dividers, and back matter are catalog rows only. The unique unblocked open chapter is the current chapter: `bob ref today` and a capture-link of the book's reading task link it. Closing it offers the next chapter as a [[successor-offer]]. Status is mirrored into the reference note's bob-owned `## Chapters` catalog (no glyph = next, ⛓️ = blocked, ✅ = read, ❌ = dropped). Not an [[annotation-section]], a req, or a Highlights heading.

## Phasing

One epic. Suggested phases:

1. **Shared story-chapter model** — lift `ChapterRole` + back-matter denylist so Audible and PDF share it; tests on the *Four Thousand Weeks* `audible.json` fixture and the *Algorithms to Live By* outline.
2. **Book-project birth** — create/adopt the project, promote or mint `^prj` as the `#ref` reading task, rewrite embed/parent, Projects catalog. No chapters yet: overwrite *Four Thousand Weeks* already looks right as a project of one.
3. **Chapter chain + catalog** — mint tasks, Depends-On, `[!chapters]` writer, scan backstop. Locator, `bob ref today`, capture-link alias.
4. **PDF outline adapter** — `lopdf` outline walk, junk-outline refuse, `-t books` local create.
5. **Surfaces** — Ref Card Chapters cabinet, Reading Board `k/n · next …`, Bob Refs JSON fields, `bob ref reparent` moves the project. Mac is thin.
6. **Live verification** — overwrite *Four Thousand Weeks*; create *Algorithms to Live By*; cancel the second. Glossary + `docs/ref.md` / `docs/projects.md` / `docs/highlights-ref-sync.md` / `just docs-check`. Mark CLI JSON identity changes with `!`.

Phase 2 is already a visible improvement (the book leaves `gtd`'s task list). Phase 3 is the feature. Phase 4 is what makes "all book ref notes" true.

## Governing decisions

Cite these in the plan:

- `decisions:reference-parent-is-projected-eagerly` — ref parent is the book project because `^prj` lives there
- `decisions:references-are-ingested-at-birth` — project + chapters + catalog in the same ingest batch
- `decisions:task-deps-are-depends-on-links` — the chain
- `decisions:projects-block-from-prj-line` — why `^prj` must not depend on chapters
- `decisions:project-cancel-takes-its-work` — abandoning a book
- `decisions:unblocked-tasks-are-offered` — next chapter is picked
- `decisions:unblocked-tasks-resurface-as-ticklers` — unpicked next chapter
- `decisions:capture-link-drops-blocking-deps` — skip-ahead
- `decisions:recurring-occurrences-walk-when-due` — unhidden `^prj` walks in PROJECTS
- `decisions:cabinets-absorb-catalogs-at-render-time` — Chapters cabinet
- `decisions:note-ready-cap-counts-the-lane` — unchained books crowd the project
- `decisions:reference-ids-follow-file-stems` — project file uses the title stem
- `decisions:reference-renames-keep-identity` — promotion rewrites inbound links
- `decisions:reference-sources-are-preserved-write-once` — no live status in the dossier source
- `decisions:mac-capture-is-a-thin-client` — list/show JSON grows chapter progress
- `decisions:bob-cli-releases-ride-a-daily-train` — `!` on the today/list task identity
- `decisions:tree-notes-walk-sibling-rings` — book projects walk under their area
- `decisions:album-tracks-are-stored-projections` — analog: bob-owned catalog, one writer
- `glossary:Reference Note`, `glossary:Reference Task`, `glossary:Project Note`, `glossary:Project Task`, `glossary:Task Dependency Link`, `glossary:Successor Offer`

New decision the plan should record: **A book's reading task is its book project's `^prj`; chapter work is a Depends-On chain of residents; the ref note shows a catalog of that chain.**

## Risks

- **Locator uniqueness.** One `#ref` `^prj` per book project. A second `#ref` row in that note is a doctor error.
- **Promotion of the live *Four Thousand Weeks* task.** Must preserve relations and the `^ref-four-thousand-weeks` inbound addresses, then retire that id. Golden vectors next to the existing residence-rule fixture.
- **JSON `!`.** `bob ref today` currently reports `task.block_id: "ref-…"`. After this it reports `ch-NN` (or `prj`). Bob Refs and the Ref Card must ship in the same train or tolerate both.
- **Junk outlines.** The 40-cap and junk heuristics are the safety rail. Tune on *GTD* (must refuse) and *Algorithms to Live By* (must accept).
- **gtd Projects catalog as a bookshelf.** Acceptable at one or two open books. If it grows, reparent to a `books` area; do not invent that area in v1.
- **Letter-spacing in the current dossier** (`M ac m i l l a n A u d i o` in the PDF text layer) is out of scope. It is a renderer tracking issue, not a chapter-task issue.

## Open questions (defaults)

1. **Appendix as back matter?** Default: yes, so Afterword can finish the book. The 15-minute Audible appendix remains listenable without a task.
2. **Book project parent?** Default: `-P` (gtd for these two verification books).
3. **Stamp chapter 1 Next at birth?** Default: no; Ready + fresh, like today's reading task.
4. **Embed the dossier/PDF in the note?** Default: yes, one line under the embed, matching companion audio on blogs.
5. **`bob audible search` / Kindle?** Unchanged non-goals from `bob-cli-w0`.

## Provenance

Independent swarm report · researcher `grk` · 2026-12-09

Sources: live vault (`ref/books/four_thousand_weeks.md`, `gtd.md`, `ad_tech_book.md` zorg chapter hub); `audible.json` 22-row chapter list; dossier PDF (2 pages); `~/Sync/var/books/` outline survey via `mutool show` / `pdfinfo`; bob-cli `highlights_ref/{reading_plan,reading_execute,audiobook/chapters,note,create,pdf_meta,pdf_dests}`, capture project-note, `docs/{projects,ref,highlights-ref-sync,reference/vault-format}.md`; epic `bob-cli-w0`; prior research `research:202612/audible_books_route/audible_books_route.md`; decisions listed above.
