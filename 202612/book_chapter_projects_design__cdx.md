# Books as projects, chapters as work: design research and critique

Independent report by **cdx**, 2026-12-09. Research only: no product code, glossary memory, live reference, or reading task was changed. No reports, transcripts, summaries, or findings from the other researchers in this swarm were consulted.

The proposal is a good fit for Bob. A chapter is usually a better object for choosing work, taking notes, and finishing a session than a whole book. The difficult part is not generating checkboxes. It is preserving a single book identity while introducing many independently actionable tasks, and making regeneration safe after those tasks acquire history.

The design should keep three distinct things: the reference is the book edition and its annotations; the project is one reading of that reference; the chapters are its work. Most of the existing task engine can then do the useful work. A universal linear reading mandate, perfect automatic chapter detection, and automatic completion of the book would make this feature less reliable and less pleasant.

## 1. Evidence and scope

I inspected bob-cli at `a5ce8a618356841cd72e2fba56d60db36344eccb`, bob-plugins at `a20290fe4e5f59af9591379ffff58de5bf8c6ce1`, the audited `bob-cli-w0` epic and `plan:202612/audible_books_route.md`, the actual reference through `bob ref show`, and the vault Markdown through an audited checkout at `0588faaa5263557e4fe6d65332fb5f6f3902e180`. All repository access used `sase repo open`; the prior plan was read through `sase artifact read`. Local PDF probes used `mutool show`, `pdfinfo`, and `pdftotext`, without modifying the PDFs.

The live library query `bob ref list -t books -f json` returned **12 of 12 matching records**, with `truncated: false`. Eleven were legacy records; several already derive progress from `legacy_chapter_statuses`. Thus “all books” must include effective book records outside `ref/books/`, and must preserve older reading history. It cannot mean “find files in this directory and seed unchecked chapters.”

### What Four Thousand Weeks actually contains

The current Markdown has a normal Ref Card's metadata, an H1, this embed, and an empty Highlights region:

```markdown
# Four Thousand Weeks

![[gtd#^ref-four-thousand-weeks]]

## Highlights

<!-- highlights:begin -->

<!-- highlights:end -->
```

The task in `gtd.md` is Ready, has a freshness stamp and creation date, and already has relation links. In particular, `gtd#^find-new-productivity-book` links to it with `implemented by`, and `bob#^audible-ref` mentions it. A conversion that deletes the old task and creates unrelated rows will break real links, even though this note currently has zero annotations.

The note's `source_markdown` points to an existing source bundle containing `source.md`, `code.json`, and `audible.json`. The saved Audible data includes **22 outline entries**: opening credits, an introduction, two part dividers, 14 numbered chapters, an afterword, an appendix spelled `Apendix` by the provider, an excerpt, and end credits. With the introduction, afterword, and appendix selected, that is **17 reading units**, not 22 tasks and not necessarily just 14. The existing fixture contains the same shape. This is direct evidence for separating source outline entries from selected reading units.

The recent epic intentionally excluded chapter checkboxes and progress bars. Its achievement was the browserless book route and the dossier PDF, not a chapter workflow. The current bare reference body is therefore expected, and the next change should improve the note without undoing that route.

### Source contracts that materially affect the design

| Evidence | Consequence |
| --- | --- |
| [`ref_tasks/facts.rs`](https://github.com/bobs-org/bob-cli/blob/a5ce8a618356841cd72e2fba56d60db36344eccb/src/native/ref_tasks/facts.rs) recognizes task lines carrying the exact `#ref` token and resolves their first wikilink; [`select.rs`](https://github.com/bobs-org/bob-cli/blob/a5ce8a618356841cd72e2fba56d60db36344eccb/src/native/ref_tasks/select.rs) diagnoses multiple open owners. | Giving every chapter ordinary `#ref` semantics breaks the one-owner reference index. |
| [`ref_residence.rs`](https://github.com/bobs-org/bob-cli/blob/a5ce8a618356841cd72e2fba56d60db36344eccb/src/native/ref_residence.rs) only recognizes moved reading roots with a `ref-` block ID; the embed parser itself accepts generic block links. | A `^prj` book owner needs deliberate support in residence and reparenting, not just an altered task template. |
| [`reading_plan.rs`](https://github.com/bobs-org/bob-cli/blob/a5ce8a618356841cd72e2fba56d60db36344eccb/src/native/highlights_ref/reading_plan.rs) plans births, missing owners, reopening, and managed embeds. | Integrate book creation here or through a shared planner used by it, rather than only in the Audible route. |
| [`project_dependencies/blocking.rs`](https://github.com/bobs-org/bob-cli/blob/a5ce8a618356841cd72e2fba56d60db36344eccb/src/native/project_dependencies/blocking.rs) excludes internal project dependencies; [`docs/task-dependencies.md`](https://github.com/bobs-org/bob-cli/blob/a5ce8a618356841cd72e2fba56d60db36344eccb/docs/task-dependencies.md), §13, also covers descendants. | `^prj` must not depend on its last chapter. Pickers refuse this; reconcile warns and ignores the edge to prevent a deadlock. |
| [`ref_library/today.rs`](https://github.com/bobs-org/bob-cli/blob/a5ce8a618356841cd72e2fba56d60db36344eccb/src/native/ref_library/today.rs) selects the reference's one owner for Today and rejects ambiguous owners. | Book Today must resolve a chapter action separately from the book's lifecycle owner. |
| [`region.rs`](https://github.com/bobs-org/bob-cli/blob/a5ce8a618356841cd72e2fba56d60db36344eccb/src/native/highlights_ref/region.rs) excludes recognized managed structures from `own_notes`. | A generated chapter table needs its own recognized region, or it falsely becomes authored notes. |
| [`overwrite/execute.rs`](https://github.com/bobs-org/bob-cli/blob/a5ce8a618356841cd72e2fba56d60db36344eccb/src/native/highlights_ref/overwrite/execute.rs) preserves the selected task, checks preimages, and supports durable recovery. | Extend that transaction to the project and chapter catalog; do not append an unguarded migration after overwrite succeeds. |
| [`ref_library/status.rs`](https://github.com/bobs-org/bob-cli/blob/a5ce8a618356841cd72e2fba56d60db36344eccb/src/native/ref_library/status.rs) already reads legacy chapter statuses. | Preserve the legacy branch; adopt it explicitly rather than interpreting it as an empty new reading. |
| [`pomodoro_themes/suggest.rs`](https://github.com/bobs-org/bob-cli/blob/a5ce8a618356841cd72e2fba56d60db36344eccb/src/native/pomodoro_themes/suggest.rs) and its plugin twin identify reading tasks through `#ref` or `ref-` IDs. | New chapter roles must retain `plan.reading_type` explicitly in the role resolver; ordinary untagged rows do not gain this automatically. |

## 2. Critique and explicit requirement adjustments

**Keep:** one project per book reading, one task per selected chapter, a previous-chapter dependency chain by default, and chapter state visible in the reference. Keep one reference item in the library and Reading Board.

**Adjustment A — sequential by default, editable in practice.** The chain is a reading order, not a claim that understanding chapter 8 logically requires chapter 7. It is excellent for narrative nonfiction and textbooks read through, but poor for reference manuals, anthologies, and selective rereading. Permit deliberate dependency edits, skipping, and an explicit independent-chapters mode. Do not silently re-create a chain the user removed. This is especially important because capture already permits dropping a task's own blocking prerequisites when explicitly linking that task.

**Adjustment B — “chapter” means a selected substantial reading unit.** Parts are headings, sections normally remain navigation, credits and advertisements are not tasks. Include substantive introductions and conclusions; expose optional appendices and prefatory material in setup. Do not infer exclusion solely from words such as “sample” or “preview”: the current Audible heuristic is adequate for a dossier but too risky as unquestioned task authority. For the supplied book, include its introduction, afterword, and appendix, with two non-task part headings.

**Adjustment C — support every book, without pretending every book yields an automatic outline.** Support Audible, local/remote PDFs explicitly filed as books, authored Markdown book dossiers, and existing legacy books through the same domain model. If extraction is missing or uncertain, create a useful reference and project with a clearly labelled **Set up chapters** task. Do not fabricate titles, mark an empty list complete, or silently fall back to one whole-book reading task. A human-supplied outline must be a first-class route. Direct EPUB ingestion is a separate producer unless already supported; it is not needed to make the book model universal.

**Adjustment D — three requested states are a minimum, not the entire state machine.** Read, Up next, and Blocked need at least Reading, Ready, Skipped, and Needs attention alongside them. A canceled chapter is not a read chapter. A missing task or missing prerequisite is not proof of completion. “Up next” is a book-local action suggestion; it must not automatically set Bob's sticky Next lane.

**Adjustment E — the project task records an explicit finishing decision.** Do not auto-close the book or mark all chapters read when its project closes. Offer “Finish reading” after all selected units are resolved; keep actual read and skipped counts visible. This retains Bob's rule that Done on `^prj` does not cascade and avoids inventing completed work.

**Adjustment F — automatic for new book births; deliberate adoption for old books.** The implementation supports all book records, including legacy records, but a scan must not turn every finished or abandoned book into new open work. Provide a previewable adoption operation for existing books. Preserve known chapter history; ask for a mapping only when the evidence is ambiguous. Upgrade the requested active Four Thousand Weeks reading in place.

**Adjustment G — live recreation is acceptance work after implementation.** This turn investigates and supplies the procedure; it does not claim to have built the feature or executed the two requested live creations. Running overwrite now would only re-create today's one-task format.

## 3. Ownership and persisted model

### Two notes, one lifecycle owner

Use the normal reference note and a separate ordinary project note. For example:

```text
gtd
  └─ book_four_thousand_weeks          type: project
       ├─ ^prj                       lifecycle owner for the reference
       ├─ chapter task: Introduction
       ├─ chapter task: Chapter 1 → waits on Introduction
       └─ …

ref/books/four_thousand_weeks          type: ref, ref_type: books
  parent → book_four_thousand_weeks
  managed embed → book_four_thousand_weeks#^prj
  Chapters → links and derived state for those project tasks
```

Use a top-level, collision-checked project stem such as `book_four_thousand_weeks`, because current capture and `ref today` routes have top-level residence assumptions. Keep the book's reference path and title-based reference ID. A filename collision must never adopt an unrelated project; verify reciprocal identity and use a safe suffix when creating a genuinely new project.

The conceptual owner row is:

```markdown
- [ ] #task #prj #ref Finish reading [[ref/books/four_thousand_weeks|Four Thousand Weeks]] #hide ^prj
```

That is one task with two roles, not two competing trackers. Chapter rows are ordinary `#task` rows with stable block IDs, **without the source-owner `#ref` token**. A validated book-plan association tells Bob which ordinary rows are chapter tasks. No new Task Type is necessary: chapter tasks use the configured reading type unless the user gives an explicit type override. Extend the Rust and plugin role resolvers together; do not assume the word “Read” in a title is a reliable classifier.

This preserves the core residence rule: the reference's `parent` is the note containing its reading owner. The book project's own `parent` is the requested area/project, such as `gtd`. At book birth, `-P gtd` therefore means the parent of the newly created book project. Document this book-specific behavior clearly.

For a book, Change parent must move the **book project in the parent tree**, leaving chapters together and the reference's immediate parent pointing at the project. It must never extract `^prj` as an ordinary task into another note. A generic move/demote of the owner should redirect to the supported project operation or refuse with an actionable explanation. References and projects keep different terminal vocabulary (`read` versus `done`, `abandoned` versus `canceled`); use an explicit adapter, not one shared YAML status value.

### One normalized catalog; Markdown owns task state

Recommend a small, versioned, vault-synced book-plan record, for example `.bob/book-plans/<opaque-reading-id>.json`. The path is a proposed internal format, not an existing contract. Its identity survives note renames, title edits, and reference-stem ID changes. Bind it to the reference reading and project through managed identity pointers.

It should contain:

- schema and generation, reading identity, source fingerprint and provenance;
- ordered outline nodes: stable key, title, structural parent, role, source locator;
- selected reading units and their stable task handles;
- explicit user overrides for inclusion, display title, or reading order;
- discovery status: complete, partial, missing, or needing review.

A locator is typed: PDF physical page and optional printed page label/destination; audio start and duration; or authored section anchor. Retain raw evidence separately in the existing write-once source store. Never use a changing title hash, array position, or reference filename as the sole task identity.

**Do not store authoritative checkbox marks, percentages, or dependency arrays in this catalog.** The chapter tasks own their status, notes, logs, freshness, and scheduling. Their Depends-On lines own dependencies. The catalog owns outline membership and navigation. The rendered note and API are projections of both. Order initializes the chain once; continuous reconciliation checks integrity, not whether every edge still equals the birth chain.

A small initial schema is preferable to a general reading-course or multi-edition platform. One reading belongs to one reference edition. A reread gets a new reading identity/project and fresh tasks under the existing reread lineage. Overwrite stays within the current reading. Cross-edition audio/print progress fusion is deliberately deferred because chapter boundaries often differ.

## 4. Chapter discovery across formats

Route by the **effective reference kind**, not by Audible URL or directory name. Existing local PDF input defaults to `papers`, so `-t books` is required for the PDF acceptance case. Do not infer bookness from page count or the fact that a PDF has bookmarks.

| Source | First choice | Fallback and safeguards |
| --- | --- | --- |
| Audible | Existing saved/fetched chapter metadata, normalized into the shared catalog. | Keep fail-open capture if the endpoint is unavailable or configured off. Preserve source titles; a display correction of `Apendix` must not change identity. Never infer listening completion from timestamps. |
| Local or remote PDF book | Document outline/bookmarks with resolved internal destinations, page tree, and page labels. | A printed contents page is a candidate source only after validation. If no reliable outline exists, ask for an authored outline through setup; bounded OCR/model suggestions may help but must not silently create the authoritative chain. |
| Authored Markdown book/dossier | Explicit structured outline supplied with the source. | Do not treat dossier headings such as Overview and Reviews as book chapters. Full-book Markdown may expose a chosen heading level, but require meaningful structural validation. |
| Legacy book reference | Retained chapter records, titles, statuses, and source provenance. | Preserve incomplete or ambiguous historical evidence. Unknown chapters remain unknown; finished status alone does not prove an exact chapter map. |
| Future EPUB producer | Navigation TOC and spine order mapped to the same catalog. | Distinguish TOC structure from page navigation; do not make this release depend on adding an EPUB renderer. |

MuPDF explicitly supports displaying a PDF outline with `mutool show input.pdf outline`; I used that for the probes. For product code, prefer extending the existing Rust PDF layer and `lopdf` where its pinned version supports the required structures, with bounded parsing and tests, rather than adding a Python dependency for one feature. The current `pdf_dests.rs` already resolves named destinations, but it is not a complete outline extractor. Inspect and test the pinned library API during implementation. [MuPDF documentation](https://mupdf.readthedocs.io/en/1.28.7/tools/mutool-show.html)

EPUB's TOC describes major structural sections while its page list serves a different navigation purpose. This supports keeping semantic reading units separate from physical page positions in the shared model. [W3C EPUB 3.3](https://www.w3.org/TR/epub/latest/)

Extraction validation must handle nested parts, unnumbered chapters, duplicate titles, Unicode, repeated or invalid destinations, a chapter and subsection starting on the same page, front matter with Roman numerals, and source changes. Do not select all leaf bookmarks: that would turn a textbook's glossary, exercises, and every subsection into dozens of tasks. Preserve these as optional navigation beneath the chosen chapter. A chapter can span several sessions; do not silently subdivide it by an arbitrary duration limit.

Refresh is a **catalog diff**, not a reset: match established source keys and locators, preserve local overrides, and show insertions, removals, splits, merges, and reordered units. If matching is ambiguous, stop that structural update for review. A provider outage must not erase the previous catalog. A disappeared task must not be regenerated as unchecked, because it may have been archived or moved.

## 5. Task behavior and completion semantics

### Birth and the chain

For N selected units, create N ordinary tasks and N−1 previous-unit edges. The first unit has no chapter prerequisite. A future project date or inherited project dependency can still block it; “first has no dependencies” does not mean “first is always actionable.”

The existing writer owns canonical Depends-On syntax and derived `[dependsOn::]`/`[id::]` fields. Conceptually:

```markdown
- [ ] #task Read Introduction ^ch-a17f
- [?] #task Read 1 — The Limit-Embracing Life ^ch-b28e
  - ⛓️ **DEPENDS ON:** [[#^ch-a17f]]
```

This sketch omits timestamps and derived fields; implementations must use the canonical task writer. Do not assign freshness or Next merely because automation created the tasks. Later blocked chapters stay out of the ready queue through existing dependency semantics, and naturally resurface when unblocked. The hidden `^prj` stays a summary/control point, not an extra reading action.

Completing a chapter recovers the next chapter through the normal task engine. It may appear as an existing successor offer, with **nothing preselected**. It is not automatically linked to today's Pomodoro. This follows `decisions:unblocked-tasks-are-offered`.

### Display states

| State shown | Evidence and action |
| --- | --- |
| Read | Canonical chapter task is Done. Show completion date when known. |
| Reading | Chapter task is In Progress. Keep it visible as the current action. |
| Up next | First actionable selected unit in the reading order, when no current Reading unit takes precedence. This label does not imply Bob's Next lane. |
| Ready | Additional actionable units, possible after explicit parallelization or out-of-order work. |
| Blocked | Open predecessor, future schedule, project hold, or another real blocker. Name it: “After Chapter 3” or “Book scheduled for …”. |
| Skipped | Chapter task explicitly canceled while the reading continues. It resolves a chain step but does not increment Read. |
| Canceled with book | Canceled by the project cascade. Preserve that provenance; do not imply the user chose to skip each chapter. |
| Needs attention | Missing/ambiguous task, corrupt association, unresolved prerequisite, or unsupported mark. Show a repair route; do not offer a misleading Start action. |

Evaluate terminal outcomes first, then integrity and effective blocking, then active/ready presentation. Return the underlying task lane separately from these book labels. An open task with an unresolved prerequisite must not be displayed as safely actionable merely because the generic dependency index omitted the unresolved ID.

`bob ref today` should resolve the current chapter action, not `^prj`. With one valid actionable chapter it can use the existing Today behavior. With no actionable chapter, show the blocker. With several plausible current actions, expose explicit choices rather than arbitrarily planning them all. Book cards may display “Continue Chapter 4”; state changes still go through the existing task writers.

### Finishing, canceling, and reopening

- All selected chapters Done: offer **Finish reading**. The offer explicitly closes `^prj`, then the reference is read. Until accepted, show “All chapters read · Finish reading”; do not falsify the owner's state.
- All selected chapters terminal with some Skipped: offer finish, but retain “12 read · 2 skipped,” never “14 read.” The user decides whether this fulfilled the reading's scope.
- No selected chapters or an unresolved outline: never vacuously complete the reading.
- Closing `^prj` with unresolved chapter work: the book-specific action previews those rows and asks for a disposition; it must not implicitly mark them read. Generic/manual edits that bypass the book action get a visible integrity diagnostic, not a destructive automatic rewrite.
- Canceling `^prj`: reuse `bob projects cancel`, which cancels open residents and records origin. Keep completed chapters and annotations. Reopening uses the existing pristine-cascade restore rule, including restored lanes and re-derived dependencies.
- Reopening an earlier chapter: re-block its open dependents as appropriate; never reopen completed later chapters without an explicit action.
- Exercises, annotation follow-ups, and writing a review remain ordinary separate work. They do not enter the chapter denominator or automatically prevent a reading from finishing unless deliberately included in its completion criterion.

The aggregate active reading display should reflect chapter work: an untouched open project is queued; real chapter progress or a Reading chapter makes it started; the terminal project outcome decides finished/dropped. Define this once for library output, marker synchronization, and UI. Do not let `bob projects` setting a newly created project's YAML to `wip` make the whole book “started” before any reading.

## 6. An attractive reference note that remains useful as Markdown

The reading note should answer: **What is this book? Where am I? What can I read next? What did I notice?** The project answers: **What work remains and what is holding it?** Reuse the Ref Card and Project Card rather than introducing a separate book application.

An illustrative note state, after some reading:

```text
BOOK  ·  GTD                           [small optional cover]
Four Thousand Weeks
Time Management for Mortals
Oliver Burkeman · Narrated by the author · 6 h 13 min

2 of 17 units read             Continue 2 · The Efficiency Trap
Listen on Audible     Dossier PDF     Book project

CHAPTERS
  ✓  Introduction                                  Read
PART I · CHOOSING TO CHOOSE
  ✓  1  The Limit-Embracing Life                     Read
  →  2  The Efficiency Trap                         Up next · 30 min
  ⛓  3  Facing Finitude                             After 2
     …

HIGHLIGHTS & NOTES
```

This is a proposed layout, not an observed screenshot or the current user's progress. Use the actual extracted duration formatting in the final implementation.

Design details:

- A restrained optional cover, one title, one compact byline, and a quiet progress count. Reuse existing type and area hues. Avoid a dashboard of repeated badges.
- Keep the current unit and the next action prominent. Part headings provide hierarchy without fake checkboxes. Collapse completed units optionally, with a discoverable “Show all”; do not hide the upcoming structure by default.
- Every status has text and a distinguishable glyph; color is supplementary. Keyboard focus must reach chapter title, source location, and task action. [W3C guidance on use of color](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html)
- Prefer an honest count to a prominent percentage: chapters are unequal. If duration or page weighting is shown later, label it “completed-unit duration/pages,” not an estimate of the user's actual listening/reading progress.
- A PDF chapter opens its **physical page**, while the row may display the printed page label. An audio chapter shows its timestamp and uses a supported book access link. Do not promise an Audible deep seek without independently proving a supported URL contract.
- Show annotation totals separately; highlights are not evidence of chapter completion. Preserve authored notes and Highlights section identities. Automatic reassignment of highlights into chapters is not required for this feature.
- Keep a dedicated managed `## Chapters` region outside `<!-- highlights:begin/end -->`. Its plain Markdown has links and textual status, not duplicated editable task checkboxes. Parse it out of `own_notes`, annotation counts, and recap/overwrite archives.
- Render live state from the shared Bob snapshot and task events. Persist a deterministic Markdown fallback through owned write/sync paths; never fetch metadata or run a subprocess per chapter during paint. Painting remains passive. If fallback state is stale, the task link is still the source of truth.
- Do not rewrite the PDF whenever a chapter is checked. A PDF is the source or dossier; changing note progress must not disrupt Highlights. Normal whole-reference status synchronization remains its own existing operation.

Provide chapter setup and editing in the Reference editor through typed Bob operations: include/exclude units, fix display titles, choose order, and inspect unresolved mappings. Proposed authored fields must ship with their editor controls, per `decisions:card-editors-cover-authored-type-fields`. Managed identity and source provenance remain read-only.

## 7. Safe creation, overwrite, migration, and archiving

The highest-risk feature is **re-creation after use**, not first creation.

A book birth must stage and validate the PDF/source bundle, reference, project, chapter catalog, chapter tasks, and catalog/parent updates as one coherent ingest operation. Use the existing ingest locks and transaction infrastructure. A queued intake must carry enough catalog metadata to finish later without another network call or a duplicate project. Capture jobs and Keep must reach this same path. Side effects must not depend on which producer discovered the book.

For Four Thousand Weeks, extend the existing overwrite transaction to include a **one-time owner promotion**:

1. Resolve the exact existing reference/reading and fingerprint its owner subtree, notes, PDF, source snapshot, and affected inbound links.
2. Prepare the replacement dossier and a normalized outline before mutation locks; revalidate all preimages under the existing lock order.
3. Create the project under `gtd`. Promote the old reading owner to its `^prj`, preserving freshness, dates, authored children, logs, and applicable external dependencies/schedule.
4. Rewrite every current inbound task link from `gtd#^ref-four-thousand-weeks` to the new owner. This includes relations and any ledger/dependency links found by the shared graph writer. Preserve protected historical surfaces using existing move/promotion semantics; if a protected link cannot be maintained, refuse and report it rather than silently break it. A redirect, if required by that machinery, is non-task text, never a second open owner.
5. Create the chosen chapter tasks and their edges; project the reference parent and managed owner embed in the same batch. Preserve authored reference content and annotation IDs through the existing annotated-overwrite mechanism.
6. Validate exactly one owner, one project association, unique chapter identities, and resolvable edges; commit or recover the entire declared write set.

On subsequent overwrite, **reuse** the project and stable chapter tasks. Preserve task marks, work/cancel logs, notes, freshness, priorities, schedules, custom dependencies, and actual user-edited text. Refresh machine-owned source details only. A catalog diff may propose new tasks or restructuring, but deletion/reordering that changes history needs an explicit reviewed operation. The no-op case must not mint IDs, recreate tasks, or churn the note.

An archived chapter remains Read and counted. Use the existing archive pair/index to resolve it, or keep the book's task handle updated as part of the archive write. Do not identify a task only by current physical residence; chapters will leave the active project as Bob archives closed work. This is also why a missing row cannot simply be treated as “unread.”

Reference rename preserves book-plan and task identity while updating bundle links. Project rename updates reference parent/embed and task links. A reference overwrite must not reset a reread into the first reading. `-f reread` creates a distinct reading; `-f overwrite` replaces the source representation for the current reading. Keep source-format limits, annotated-PDF coordination, and refusal behavior already enforced by Bob.

For legacy adoption, reuse retained chapter records only where they can be mapped confidently. Keep the frozen historical source. Unknown totals are not zero, and the legacy aggregator's historical permissiveness about unknown/dropped chapters should not be copied into the modern completion rule. Do not resurrect closed legacy readings during normal scan.

## 8. Implementation boundaries and tests

This deserves an epic spanning bob-cli and bob-plugins, with a coordinated additive contract for Bob Mac Capture. It is wider than a renderer change but does not need a new task engine.

Suggested implementation sequence, as design guidance rather than a submitted SASE plan:

1. Define book identity, catalog, role resolution, state projection, and integrity diagnostics. Add fixtures for old references and book owners. Keep non-book outputs unchanged.
2. Implement discovery adapters and an explicit/manual outline input. Add shared birth/adoption planning and crash-safe writes. Expand overwrite and archive handling before enabling automatic book birth.
3. Extend reference indexing, `show/list/find`, Today resolution, marker/status projection, residence, reparent, rename, and source/annotation navigation. Audit chapter recognition in task-type routing and both Rust/JS engines.
4. Implement the Chapters surface and editor, then Reading Board/Refs summaries. The library keeps one row per book; expose current action and progress as additional data, not N duplicate rows.
5. Ship glossary/docs, run fixture and integration verification, then execute the two live acceptance cases.

Prefer additive `book` detail on reference API rows: owner task, project, progress counts, current action, discovery state, and diagnostics. Return the full chapter catalog on detail reads; do not ship every chapter of every book into a keystroke path. Keep `task` as the lifecycle owner; never silently change it to mean the current chapter. Existing clients need explicit capability/version behavior for book actions, especially Today. Any incompatible CLI/JSON behavior must be marked with `!` and follow the daily release train; agents must not edit release versions or the changelog.

Essential behavior tests:

| Area | Required proof |
| --- | --- |
| Common pipeline | Audible, local PDF, remote PDF, Markdown with outline, and queued intake all produce the same book ownership shape. Non-books still produce one normal reference task. |
| Owner selection | One `^prj` is recognized as owner; chapter tasks do not trigger `multiple_open_ref_tasks`; parent/embed agree. |
| Chain | N units yield N−1 edges; first has none; parts/credits do not interrupt it; project holds block all open chapters without internal `^prj` edges. |
| Interaction | Completing a chapter unblocks the next; offers are explicit; Up next does not itself set Next or Today. Out-of-order capture respects the existing dependency-drop rule. |
| Outcomes | Read, skipped, project-canceled, unknown, and missing differ; empty/partial outlines do not become complete; final chapter does not silently close the project. |
| Integrity | Missing/archived/moved tasks, cycles, duplicate titles, task collisions, edition changes, and ambiguous outline matches have deliberate outcomes. |
| Regeneration | Repeat create/overwrite, changed source TOC, and provider outages preserve task identity/history and never create a second project. |
| Transactions | Concurrent edit between preview and commit refuses safely; injected failures restore or recover the whole set, including parent and inbound links. |
| Presentation | Light/dark, narrow pane, long titles, keyboard navigation, screen-reader labels, Reading/Live Preview, passive render, and plugin-disabled Markdown fallback. Generated chapter content does not count as own notes. |
| Lifecycle | Cancel/reopen restores only pristine cascades; archive retains progress; reference/project rename keeps associations; reread starts distinct work. |

Use generated tiny PDFs and sanitized chapter metadata for automated fixtures; do not commit the user's book PDF. Run the repository's normal checks and plugin build/test gates, plus web-clip adapter checks if rendering changes. Mac changes require the exact pushed SHA's macOS CI per repository policy. Tests must include actual action semantics, not only visual snapshots.

## 9. Live acceptance cases

These are future execution instructions for the implemented feature, **not claims of completed live verification**. Before each write, preview the complete affected set and verify current preimages. Do not link either book into today's work automatically.

### Four Thousand Weeks: overwrite and promote

Use the canonical US Audible product and the existing reading:

```bash
bob ref create 'https://www.audible.com/pd/1250834384' -f overwrite -d
bob ref create 'https://www.audible.com/pd/1250834384' -f overwrite
```

The implemented preview should explicitly show reuse of `ref/books/four_thousand_weeks.md`, promotion from `gtd#^ref-four-thousand-weeks`, the new project parent `gtd`, and the 17 selected units from the currently saved outline. If live source data has changed, review its diff instead of hardcoding the count. Preserve the reference ID, prior task dates/freshness, relations, and any annotations added since this research. Part labels remain headings. The excerpt and credits are excluded. The appendix spelling may be a display override with preserved source text.

Verify the Reference Card, Chapters, Book project, library row, and source access. Prove completion/unblock and reopening in a disposable test vault; leave the user's actual unread chapters unread. Run a second preview to prove it proposes no duplicate project or progress reset. Do not mark this book finished merely to exercise the UI.

### PDF selection: Think Stats, second edition

Chosen local input:

```text
~/Sync/var/books/Math/Probability/Think_Stats-(Downey).pdf
```

Observed: **225 PDF pages**, 11,611,188 bytes, SHA-256 `5a8a5efc7eecdce9c51115b63e3663b27271ca9c6222ca739409ac98a0761901`. Its outline has **164 entries**, including **14 numbered chapters** and many subsections. Chapter 1 begins on physical page 19; Chapter 2 on 33; Chapter 14 on 201; Index starts at 215. Physical page 19 was checked with text extraction and is the actual Chapter 1 opening. The input is the second edition, despite the filename not saying so.

This is a strong acceptance book because treating every bookmark as a chapter would visibly fail. Its 14 chapter starts are:

```text
19, 33, 45, 57, 67, 83, 97, 109, 119, 135, 147, 163, 183, 201
```

Select these 14 numbered chapters by default. Keep the preface optional and exclude copyright, contents, index, and author biography from the task chain. Validate printed labels separately rather than assuming a constant offset for all books. Exercises remain intra-chapter navigation unless the user deliberately creates exercise tasks.

After implementation, preview and create:

```bash
bob ref create "$HOME/Sync/var/books/Math/Probability/Think_Stats-(Downey).pdf" \
  -t books -T 'Think Stats — Second Edition' -A 'Allen B. Downey' \
  -N think_stats_second_edition -P gtd -d

bob ref create "$HOME/Sync/var/books/Math/Probability/Think_Stats-(Downey).pdf" \
  -t books -T 'Think Stats — Second Edition' -A 'Allen B. Downey' \
  -N think_stats_second_edition -P gtd
```

Using `gtd` for this temporary verification project is an explicit test-placement assumption, borrowing the supplied book's parent. The original PDF must remain unchanged. Confirm the installed PDF keeps its content/bookmarks, the reference opens the correct chapter page, 14 chapter tasks exist, and the chapter chain has 13 edges. Leave the new project available for Bryan to inspect and cancel as requested. Exercise project cancellation and restoration in fixtures rather than canceling his live verification project preemptively.

Library check: 0 of 3 probed candidates were found in the indexed library (0 finished): Think Stats, Algorithms to Live By, and Reinforcement Learning. This is not evidence Bryan has never read them. The alternatives also had usable outlines, but Think Stats provides the clearest nested-bookmark and page-offset acceptance test.

## 10. Proposed glossary terms and governing decisions

The user explicitly requested these two additions. The text below is a proposal for implementation, not a claim that memory has been changed. Use `/sase_memory_write`, then republish through `sase memory init` when the behavior is implemented. Also update the existing Reference Task, Reference Note, and Project Task definitions where their current one-`ref-`-owner wording becomes incomplete; a plan must cover each affected memory note explicitly.

**Chapter Task** — A regular Bob task representing one selected reading unit of a book: usually a chapter, sometimes a substantive introduction, conclusion, or appendix. It belongs to a Book Project and has a stable link to its place in the source. Chapter tasks use ordinary task status, notes, scheduling, and dependency links. A new sequential reading makes each chapter depend on the previous selected chapter; the first has no chapter prerequisite. Completing a chapter records it as read and may offer the next chapter. Skipping resolves its place in the sequence without claiming it was read. The chapter's row in the Reference Note is a view of this task, not another checkbox or a separate reference.

**Book Project** — An ordinary Project Note organizing one reading of a book reference. Its single Project Task, `^prj`, also serves as that reading's source-level Reference Task; the project holds the Chapter Tasks and any other work about the book. The Reference Note lives under this project and displays its chapter progress, while the project's own parent places the reading in the wider vault. Reading chapters advances the book; finishing the project is an explicit decision, and canceling it uses the normal project cancellation behavior. Replacing the source preserves this reading's work; a new reread creates a separate reading and project.

Governing records consulted, with the implications that must survive implementation:

- `decisions:reference-parent-is-projected-eagerly`: preserve parent/owner/embed agreement; add an explicit book-project reparent rule.
- `decisions:reference-ids-follow-file-stems`: reference IDs can follow rename, so persistent chapter identity must be independent.
- `decisions:references-are-ingested-at-birth`: create the complete book unit through the existing ingest protocol, including queued intake.
- `decisions:task-deps-are-depends-on-links` and `decisions:projects-block-from-prj-line`: canonical dependency lines; no project-to-own-chapter completion dependency.
- `decisions:task-lanes-are-sticky`: book Up next is not an automatic Next mutation.
- `decisions:capture-link-drops-blocking-deps`: out-of-order reading must respect explicit capture's existing escape from local dependencies.
- `decisions:unblocked-tasks-are-offered`: recovery can be automatic; planning the successor is a choice.
- `decisions:project-cancel-takes-its-work`: reuse cancellation provenance and restoration; Done does not cascade.
- `decisions:card-editors-cover-authored-type-fields`: outline overrides need typed editing and UI coverage.

Where the implementation changes accepted ownership wording, record the explicit exception through the decision workflow rather than silently weakening a previous decision. The supplied request justifies the book specialization; it does not justify changing non-book reference behavior.

## Recommended solution

**Build book projects with chapter tasks as the default for new book references.** Use one normal project per reading, its `^prj` as the sole reference owner, and ordinary chapter tasks linked in a sequential chain. Keep task state and dependency truth in Markdown. Add a small source-independent chapter catalog for stable identity, structure, and source locations, and let the reference note render a calm, useful Chapters view from that data.

Make missing outlines an honest setup state, skipping distinct from reading, finish an explicit decision, and adoption of old books deliberate. Preserve progress across overwrite, rename, and archive before enabling automatic creation. Reuse Bob's dependency, successor, cancellation, and ingest engines instead of creating parallel ones. The best first acceptance pair is the existing Four Thousand Weeks reading plus the local Think Stats PDF: together they expose source differences, non-chapter outline nodes, nested bookmarks, page offsets, and the migration risks this design must get right.
