# Task anatomy at a glance: only notes wear the dot

> **Research query.** Today Obsidian's native list bullet is replaced by a custom mark
> only for task requirements (the diamond) and drawer headers (the tray). Build on that
> so the *only* task sub-bullets that keep Obsidian's default dot are **note bullets**:
> bullets that can live in a drawer, i.e. not a req, link bullet, drawer header, or log
> bullet. A note bullet may be top-level only when its task owns no reqs, where it is an
> implicit member of the Notes drawer. Every other bullet gets an appropriate symbol, so
> a task's anatomy is clear at a glance. Add a glossary term for "note bullet" and a
> decisions strand describing a task's expected anatomy (including the most important
> anatomy decisions ever made). Lead the design: intuitive, reliable, beautiful.
> Critique the plan, call out justified requirement changes, and end with a
> recommendation. Reference screenshot: `~/tmp/screenshots/20261201_101300.png`.

![Today vs. the recommended design, rendered from the same task block as the screenshot](task_anatomy_bullet_marks__cld_assets/today_vs_recommended.png)

_Figure 1. The screenshot's task block re-rendered as an HTML mockup (Apple emoji
cropped from the screenshot). Left: today. Right: the recommended design. Nothing in the
vault changes; only the bullet slot does._

## Bottom line

**Yes, build it.** The request is the missing half of a design language Bob already
wrote down. `docs/task-requirements.md` §4 says: *"Identity by shape, state by fill: a
square for a task, a ring for a Task Link, a diamond for a requirement, a tray for a
drawer, a dot for a note."* Today the last clause is false. I measured the vault: of
about **4,770 dotted rows under tasks in live notes, only about 13.6% are notes**. The
rest are log entries (2,795), log headers (834), and managed link lines (494). Right now
a dot means "some line"; after this change it means "your words".

**Recommended design: three voices in the bullet slot.**

| Voice | Who wrote it | Mark in the bullet slot |
| --- | --- | --- |
| **Your words** | you | **Note bullet:** Obsidian's native dot, untouched. This is the only dot. |
| **Your structure** | you | Existing stroke marks: checkbox (task or subtask), **◇** diamond (requirement), tray (drawer header). |
| **Bob's lines** | Bob's gestures and writers (Bob owns the grammar) | **Managed lines show their own emoji:** ⛓️ DEPENDS ON, 🧱 BLOCKS and MOVED, 🪢 LINKS and LINKED FROM, 🗓️ SCHEDULE, 🛠️ WORK, 🥀 ROTTEN, ❌ CANCEL, 📬 REOPEN. The emoji moves into the bullet slot. Every row inside a log gets a faint **tick** (–). |

State still rides on fill and ink, never shape. A closed owner fades its whole gutter,
just as the tray and diamond already do. A **misfiled** note, meaning a top-level note on
a task that owns a requirement, keeps its dot but drawn in repair orange until
`bob task tidy` files it under **Notes**.

**The reliability rule: a dot is a promise.** Every mark comes from the same
task-child classifier (`src/native/task_children.rs`, used by `task_block_layout`) that
capture, tidy, split, merge, and promotion already use. Shared test vectors pin it in
the plugin. So a dotted line is exactly a line every Bob writer treats as a note. Lines
the classifier doesn't recognize fall back to the native dot ("truthful or neutral",
the same rule task-link rings follow).

**Adjustments to the request (details in [Requirement adjustments](#requirement-adjustments)):**

1. "Log bullet" should cover the log header **and every row inside the log**: entries get the tick, not a dot.
2. Nested `#task` subtasks are a fifth non-note kind. They keep their checkbox and may sit at the top level even when the task owns reqs.
3. A misfiled top-level note is still a note. Show it as a dot in repair ink, not as a new symbol.
4. **Fix the classifier first.** `📬 REOPEN LOG` is classified as a *note* today. I reproduced `bob task tidy` moving it into a new Notes drawer. Already tracked as **`bob-cli-rt`**; I added a +1 with my reproduction.
5. Ship Obsidian (Live Preview and Reading view) first. The Mac preview and idle agenda follow later through an additive bob annotation, keeping the Mac a thin client.
6. The anatomy decisions strand should record **one** decision (one anatomy, one classifier, one rendering grammar) with a "built on" list that links prior decisions. Restating them would turn it into a design doc, which the decisions web forbids.

## What exists today

### The anatomy is already precisely defined in code

`src/native/task_block_layout.rs` is "the one place that answers 'where does a new child
of kind K go?'". It sorts a task's direct children into **six zones**:

1. **Cancel Log**: first wherever one exists.
2. **Managed links**: DEPENDS ON, BLOCKS, SUB-PROJECTS, LINKS, LINKED FROM (plus frozen MOVED).
3. **Reqs**: each with its whole subtree.
4. **Authored**: loose notes and nested `#task` subtasks.
5. **Drawers**: `NOTES` first on a task that owns a req.
6. **Logs**: SCHEDULE, WORK, ROTTEN.

The NOTES rule ("a task that owns at least one req keeps its notes in a `NOTES`
drawer") and the first-req scoop make the user's "top-level only when no reqs" rule
true on disk. Tidy runs on request and from tick's `tidy` step, after a 10-minute
settle. I ran `bob task tidy -f json` against the live vault: **609 open tasks across
5,908 notes, 0 repairs needed.** The rule already holds on disk; this request is about
*seeing* it.

### Who draws what

| Child kind | Bytes (writer form) | Live in vault* | Obsidian today |
| --- | --- | ---: | --- |
| Requirement | `- [ ] text` (no `#task`) | 42 | ◇ diamond over the hidden checkbox (`264-plugin-task-reqs.js`, CSS on `input::before`) |
| Drawer header | `- **Title**` | 13 | tray on `.cm-formatting-list::before`, line attribute `data-bob-drawer` (`264-plugin-task-drawer-marks.js`) |
| Depends-On / BLOCKS / MOVED | `- ⛓️ **DEPENDS ON:** …`, `- 🧱 **BLOCKS:** …` | 156 / 97 / 5 | **dot**, plus chip widget that replaces the line content |
| LINKS / LINKED FROM | `- 🪢 **LINKS:** …` | 92 / 148 | **dot**, plus chip widget (the screenshot's orphaned dot) |
| Log header | `- 🗓️ **SCHEDULE LOG**`, `🛠️`, `🥀`, `❌ **CANCEL LOG**`, `📬 **REOPEN LOG**` | 637 / 98 / 66 / 46 / 3 | **dot** + emoji + bold caps |
| Log entry | `- *2026-11-26 10:00* — body` | ≈2,800 | **dot** |
| Note | anything else | ≈650 | dot |
| Subtask | `- [ ] … #task` | — | checkbox |

\* Counts from a read-only `rg` pass and a rough structural scan of live notes
(excluding `done/`, `_generated/`, `_templates/`, `mail/`). They include closed tasks
outside `done/`. Treat them as proportions, not a census.

### Two defects this work runs into

- **`📬 REOPEN LOG` is classified as a note.** Rust `task_children::classify_task_child_with_filter` recognizes only the Cancel, Schedule, Work, and Rotten logs, and no plugin twin mentions REOPEN at all. On a throwaway vault with one req plus a REOPEN LOG, `bob task tidy` reports *"1 note filed under new NOTES"* and moves the log and its entry into a new `- **Notes**` drawer. Already filed as **`bob-cli-rt`** (ready, medium); I added an independent +1. Any renderer built on today's classifier would draw a REOPEN LOG with a dot, so this is a prerequisite.
- **The orphaned dot above relation panels** (top of the screenshot). The LINKED FROM chip widget is a `Decoration.replace` over the content after the list marker. It renders an `inline-flex` row whose labelled entries use `flex-basis: 100%`, so it appears to wrap below the native bullet, leaving the dot alone on its own line. Moving the emoji into the slot and letting the row start on the marker line removes the bug as a side effect. I inferred the cause from the CSS and the screenshot; I did not reproduce it in Obsidian.

### Other constraints that shape the design

- The plugins already have a JS twin of the classifier (`taskBlockClassifyChild` in `bob-navigation-hotkeys` / `task-status-cycler`), but `bob-ledger-tools`, which draws the marks, doesn't carry it. Copying it verbatim would collide on **9 global names** with ledger-tools' own requirement mirror (`139-task-reqs.js`), because fragments share one script scope.
- The Mac block-diff preview already draws a req mark from bob's `req` annotation and a tray from its `drawer` annotation. It never sniffs bytes (`decisions:mac-capture-is-a-thin-client`). The Mac idle agenda already receives a per-line `kind` (`bullet`, `task`, `logMarker`, …).
- The vault uses the default theme and no CSS snippet touches list bullets, so conflict risk is low.

## Critique: is this a good idea?

**Yes, with high confidence.** Reasons:

1. **It completes a grammar Bob already committed to.** Diamond, tray, and ring were each argued for in earlier research. The "dot for a note" clause is the only one never enforced.
2. **The dot carries no information today.** With 86% of dotted rows not being notes, the eye can't find the prose. Logs alone are ~75% of task sub-rows, so machine history visually drowns your thinking.
3. **Display-only and cheap to reverse.** No bytes, capture grammar, or vault migration change. A toggle restores native bullets, and with the plugin off everything reads as ordinary Markdown.
4. **The storage rule is already enforced** (0 tidy repairs), so rendering can trust the anatomy and only needs to handle the short settle window.

**Risks, and how the recommendation handles them:**

| Risk | Mitigation |
| --- | --- |
| Classifier drift between Rust and the four plugin readers. REOPEN LOG shows drift already exists. | One authority (Rust `task_children`), plus new shared anatomy vectors the ledger-tools model must pass. Unrecognized lines render native. |
| ~3,600 log rows change look, a big shift in visual tone. | Log rows get the *quietest* mark (a faint tick). The mockup shows the timeline reads calmer than today's dots. |
| Emoji metrics differ by platform. | The emoji is drawn centered in the same fixed 0.95em slot the tray uses; the slot, not the glyph, sets the text column. Bryan's screenshot is from the Mac (Apple emoji); other platforms only shift the glyph inside its fixed slot. |
| Hiding the inline emoji needs more than CSS. | Live Preview: a standard CodeMirror `Decoration.replace` over emoji+space on non-caret lines (the same mechanism Obsidian uses to hide `**`). Reading view: wrap the leading emoji in a span. Both restore on toggle-off. |
| A misfiled-note orange dot nags while you type. | It shows only on req-owning tasks, only for direct notes, and clears on the next tidy. It is truthful: that line *will* move. |
| Per-keystroke cost. | One anatomy scan per document version (cached on the doc, as the req and drawer forests are), skipped when the doc has no `#task`. Measure with the real-Obsidian gesture profiler. |

**Would I take a different approach?** I considered six. Three survive:

| Approach for managed lines | Glance clarity | Reliability | Beauty | Verdict |
| --- | --- | --- | --- | --- |
| **B. Emoji in the bullet slot** (inline emoji hidden; ticks inside logs) | Best: each kind is distinct and already familiar | Good: classification-driven; needs hiding decorations | Best: fewer symbols, aligned text column | **Recommend** |
| **A. Zone stroke marks** (link mark, log mark, tick; inline emoji kept) | Good: zone-level only | Best: pure attributes + CSS, like the tray | Busier: every managed line carries two symbols (see mockup) | **Fallback** if hiding proves fragile |
| C. Remove the dot, outdent so the inline emoji slides into the slot (CSS only) | OK | Weak: approximate alignment; legacy emoji-less lines end up with no mark | Good | Reject |
| D. Container drawers ("Links", "Logs") or callouts | — | Rewrites bytes; fights the outliner | — | Reject (earlier req research rejected containers for the same reasons) |
| E. Zone rails or brackets | — | Geometry-brittle across Live Preview, Reading view, and Mac | — | Reject |
| F. Leave dots, restyle *notes* instead | — | — | Inverts the request: notes are 14% of rows | Reject |

![Full mockup: today, the recommended design, the zone-mark alternative, edge states, and the legend](task_anatomy_bullet_marks__cld_assets/anatomy_mockup.png)

_Figure 2. All four panels. The bottom-left "Alternative · Zone stroke marks" is option
A. The bottom-right panel shows edge states with the recommended design._

One complementary idea worth a separate bead, **not** part of this request: logs are
three quarters of task sub-rows, so collapsing logs by default could be the next big
clarity win. Obsidian fold state is per-view UI state, though, so it needs its own
design.

## Requirement adjustments

| ID | Change | Why |
| --- | --- | --- |
| **ADJ-1** | "Log bullet" means the log header **and everything nested inside it**. Entries get a faint tick. | Under the request's own definition, entries can't live in a drawer, so they aren't notes. They are the majority of rows, so they need the quietest mark. |
| **ADJ-2** | Name **subtasks** (nested `#task`) as a non-note kind. They keep their checkbox and may sit at the top level on req-owning tasks. | The six-zone model puts subtasks in the Authored zone beside loose notes. The "top-level only without reqs" rule applies to notes only. |
| **ADJ-3** | A top-level note on a req-owning task keeps its **dot in repair ink** (orange, like a flagged req), with a tooltip saying tidy will file it under Notes. | It *is* a note, just misplaced. Identity is shape, state is ink. A new symbol would wrongly say "this isn't a note". |
| **ADJ-4** | **Prerequisite:** land `bob-cli-rt` (REOPEN LOG joins the managed-log registry in Rust and all twins). | Otherwise the new grammar would draw a dot on a Bob-owned line, and tidy keeps scooping it. |
| **ADJ-5** | "Link bullet" means **managed link lines** (DEPENDS ON, BLOCKS, MOVED, LINKS, LINKED FROM, legacy SUB-PROJECTS). A bullet that merely *contains* a Task Link, such as a split stub `- [[#^id\|Alias]]` or a Gmail wire bullet, is a note. | Task Split replaces a drawer entry in place, so a stub can live in a drawer. Under the request's own test, it is a note. Its inline ring already marks the link. |
| **ADJ-6** | **Scope:** Obsidian Live Preview and Reading view now; Mac preview and idle agenda in a later phase via an additive `anatomy` line annotation. | Thin-client decision; the Mac already has the `req`/`drawer`/`kind` annotation pattern. |
| **ADJ-7** | The decisions strand records one decision and links the prior ones. It does not restate them. | Decision records are atomic and immutable; a restating "anatomy" record would drift from its sources. |
| **ADJ-8** | "An appropriate symbol" for managed lines is **their existing emoji**, not new icons. | Fewer symbols, zero new vocabulary, and the emoji are already the writer contract (`docs/reference/vault-format.md`). |

## Recommended design

### Principles

1. **Identity by shape; state by fill and ink.** This is the existing rule, now applied to every task sub-bullet.
2. **Three voices.** Your words wear a dot, your structure wears a stroke mark, and Bob's lines wear Bob's emoji. A simple rule anyone can learn from one glance at a task.
3. **Prose stays native.** The renderer never touches a note bullet's dot, except to tint a misfiled one. Notes look the same with the plugin on or off.
4. **Structure recedes.** Machine-written rows get the quietest marks; prose and requirements stay prominent.
5. **Truthful or neutral.** A mark appears only when the shared classifier says so; otherwise the native dot stays.
6. **One gutter column.** Every replaced mark sits in the 0.95em slot the tray already uses, aligned with the diamond. Text columns line up across a task's direct children.
7. **The caret line reveals source.** As with the tray today, the line under the caret shows native Markdown (dot and inline emoji).

### The marks

| Role | Example bytes | Mark | Ink and state |
| --- | --- | --- | --- |
| Task / subtask | `- [ ] … #task` | checkbox (unchanged) | lane styling (unchanged) |
| Requirement | `- [ ] Changelog reviewed` | ◇ ◆ ⊘ → (unchanged) | owner hue; fill = state |
| Drawer header | `- **Notes**` | tray (unchanged) | owner hue mixed toward muted; dashed when empty |
| **Note bullet** | `- Ask Kelly…` | **native dot** | native. Repair-orange dot when misfiled. |
| **Managed link line** | `- 🪢 **LINKED FROM:** …` | **the line's emoji** (⛓️ 🧱 🪢, legacy 🧩) | full color at 0.9 opacity; the chip widget's label drops its own emoji |
| **Log header** | `- 🗓️ **SCHEDULE LOG**` | **the log's emoji** (🗓️ 🛠️ 🥀 ❌ 📬) | same. Optional polish: label in muted semibold. |
| **Row inside a log** | `- *2026-11-26 10:00* — …` | **tick**: 16×16 viewBox, `M5 8h6`, stroke 1.75, round caps | `--text-faint`; `GrayText` in forced-colors mode |
| Any mark under a closed owner | — | same shape | `grayscale(1)`, opacity 0.58, matching today's tray rule |

The gutter emoji comes from the **classified kind**, not from the line's bytes. Legacy
spellings (emoji-less `**ROTTEN LOG**`, `**Rotten log**`, `🔗 **LINKS:**`) therefore show
the canonical emoji, and nothing needs hiding when there is no inline emoji. Generated
content uses the alt-text form (`content: "🗓️" / ""`) so screen readers read the label
once.

### Edge cases

| Case | Rendering |
| --- | --- |
| No-req task with loose notes and drawers interleaved | Notes are dots: the implicit Notes. Drawers are trays. |
| Note's nested bullets | dots (part of the same note) |
| Checkbox under a note or inside a drawer | native checkbox (never a req, not a note) |
| Nested `#task` anywhere | checkbox; its own children follow the same anatomy as an owner |
| Dropped req with its Cancel Log | ❌ in the slot under the slashed diamond, faded with the req |
| Carried req stub `- [>] [[…]]` | arrow req mark (unchanged) |
| Split stub `- [[#^id\|Alias]]` | dot plus the inline task-link ring |
| Event Task description bullets (Google-owned), buffer-reason bullets `↤`/`↦` | dots: they are notes in the Authored zone |
| `^prj` notes in `## Notes` | native dots (column-zero bullets are not task children) |
| `done/` archive, closed owners | same marks, faded |
| Fences, quotes, frontmatter | untouched (the classifier already skips them) |
| Unrecognized structural-looking line | native dot (truthful or neutral) |
| Marks toggled off or plugin unloaded | native Obsidian everywhere; no bytes ever changed |

## Implementation recommendation

### Architecture: classify once, draw everywhere

1. **bob-cli (authority).** Land `bob-cli-rt` (REOPEN LOG in `ManagedLogKind`, its zone is Logs, vectors updated; coordinate with the related `bob-cli-ry`). Then add a small pure function, `task_anatomy::line_roles(contents)`, that maps every list line under a `#task` to one role: `subtask | req | drawer | note | misfiled_note | managed_link(kind) | managed_log(kind) | log_row | plain_checkbox`. Build it from `task_children`, `task_reqs`, and the drawer recognizer. Ship shared **TA vectors** (`tests/fixtures/task_anatomy/`) covering every edge case above. No CLI surface is needed. No contract break, so no `!` (`decisions:bob-cli-releases-ride-a-daily-train`).
2. **bob-plugins / bob-ledger-tools (renderer).** Add `taskAnatomyForestForDoc(doc)`: one scan per document version (WeakMap-cached like the req and drawer forests) with a `#task` prefilter. Compose it from ledger-tools' *existing* twins (the drawer twin's managed-line recognizer, extended with REOPEN; the `139-task-reqs.js` forest) rather than copying the navigation twin (9 name collisions). A unit test runs the TA vectors against it, so the promise is pinned by data, not by copied code. Consider making the drawer marks read from this forest so there is one scan instead of two.
3. **Live Preview.** Add a line decoration with `data-bob-anatomy`, `data-bob-anatomy-kind`, and `data-bob-anatomy-owner-state`. CSS hides `.list-bullet` and draws in `.cm-formatting-list::before`, exactly like the tray. Emoji come from a per-kind custom property; the tick is an SVG mask. A `Decoration.replace` (no widget) hides the leading emoji and space on lines the caret isn't on. Relation and dependency widgets drop their label emoji while the gate class is on, and the relation row starts on the marker line (fixing the orphaned dot).
4. **Reading view.** A post-processor sets the same attributes on each `li`. CSS makes `::marker` transparent and draws `::before` (tray pattern). The leading emoji is wrapped in a hidden span. Tear down on toggle-off.
5. **Toggle.** New command **Toggle task anatomy marks** (default on), with setting `taskAnatomyMarks` and gate class `bob-task-anatomy-marks`. The drawer and requirement toggles stay as they are.
6. **Acceptance.** A real-Obsidian screenshot matrix following the `scripts/obsidian-*-e2e.cjs` pattern: Live Preview × Reading × light/dark × open/closed owner × caret on/off line × marks on/off. Plus `npm test`, `npm run build:check`, docs check, a perf profiler pass, and `bob plugins sync`.
7. **Mac (later phase).** Add an optional `anatomy: {role, kind}` on capture-preview `task_blocks[].lines[]` and idle-agenda lines (additive, omitted when absent). The Mac draws the same gutter: SF Symbol tray, diamond `Shape`, emoji, and tick.

### Docs and memory

- **Docs.** Create a new contract page, `docs/task-anatomy.md`, for the six zones at a glance and the gutter grammar. It links to `docs/task-requirements.md` §3 for slots and tidy, without moving that content (moving it would be an information-architecture change). Add a short pointer from `docs/task-drawers.md` "Obsidian rendering" and `docs/task-requirements.md` §4. Document the toggle in `docs/reference/plugins/bob-ledger-tools.md`.
- **Memory** (the plan's `decisions:` frontmatter needs one memory decision per note, defaulted `true` with `requested:` quoting Bryan's request):
  - new glossary strand **Note Bullet** (draft below);
  - new decisions strand **`task-anatomy`** (draft below);
  - small link touch-ups so [[glossary:task-drawer]], [[glossary:notebook]], and [[glossary:task-requirement]] point at `note-bullet` where they talk about notes.
- **Governing decisions a plan should cite:** `decisions:task-reqs-are-met-with-their-task`, `decisions:drawers-keep-their-names`, `decisions:capture-bullets-mirror-the-task-block`, `decisions:task-deps-are-depends-on-links`, `decisions:task-log-entries-are-stamped-at-write`, `decisions:existing-task-links-carry-notes`, `decisions:notebook-routes-write-notes`, `decisions:mac-capture-is-a-thin-client`, and `decisions:bob-cli-releases-ride-a-daily-train`.

### Phasing

| Phase | Repo | Content |
| --- | --- | --- |
| 0 | bob-cli + plugins | `bob-cli-rt`: REOPEN LOG is a managed log everywhere |
| 1 | bob-cli | `task_anatomy::line_roles` + TA vectors + the `docs/task-anatomy.md` contract |
| 2 | bob-plugins | Anatomy forest, Live Preview/Reading marks, emoji hiding, widget label tweak, orphaned-dot fix, toggle, e2e screenshots, sync |
| 3 | memory | Note Bullet glossary term, `task-anatomy` decision, glossary link touch-ups |
| 4 (optional) | bob-cli + Mac | additive `anatomy` annotation; Mac gutter |

## Draft glossary term: Note Bullet

> **Note Bullet**
>
> aka task note, loose note
>
> A plain list item that holds prose. It has no checkbox, is not a whole-bold drawer
> title, and is not a managed line (a Depends-On, BLOCKS, MOVED, LINKS, or LINKED FROM
> line; a Schedule, Work, Rotten, Cancel, or Reopen Log; or any row inside one). Its
> nested bullets belong to the same note. It is what a [[task-drawer]] holds, and what a
> [[notebook]] and a `^prj` note's `## Notes` section hold.
>
> Under a task, a note sits in a drawer, under a [[task-requirement]], or under another
> note. It may sit directly under the task only while the task owns no req; there it is
> an implicit member of the task's Notes. Once a task owns a req, its direct notes live
> in the `- **Notes**` drawer. A direct note left outside it is misfiled until
> `bob task tidy` (or tick's tidy step) files it there.
>
> A note may carry links, [[task-link]]s (a [[task-split]] stub `[[#^id|Alias]]` is a
> note), chips, a `[created::]` stamp, and a `^id`. A checkbox under a note is a plain
> checkbox, never a req. The task-child classifier that capture, tidy, split, merge, and
> promotion share decides what is a note. That is why Obsidian keeps its native bullet
> dot only on note bullets: the dot is a promise. A misfiled note shows its dot in
> repair ink.
>
> Not a [[task-requirement]], a [[task-drawer]] header, a [[task-relation]] or
> Depends-On line, a log row ([[schedule-log]], [[work-log]], [[rotten-log]]), or a
> nested `#task` subtask. See [[decisions:task-anatomy]].

## Draft decisions strand: `task-anatomy`

> **A Task Block Has One Anatomy, And Only Notes Wear The Dot**
>
> aka task anatomy, task block anatomy, six zones, note dot
>
> **Applies to.** bob-cli, bob-plugins, Bob Mac Capture, and the vault.
>
> **Claim.** Every line under a `#task` has exactly one role, decided by one
> classifier. Rust `task_children` / `task_block_layout` is the authority, and plugin
> readers are pinned by shared vectors. The roles are: subtask, requirement, drawer
> header, [[glossary:note-bullet]], managed line (link or log), and row inside a
> managed line.
>
> A task's direct children sit in six zones, in order: Cancel Log; managed links
> (Depends-On, BLOCKS, MOVED, LINKS, LINKED FROM); requirements, each with its subtree;
> authored (loose notes and nested `#task` subtasks); drawers, Notes first; logs
> (Schedule, Work, Rotten, Reopen). Order is a writer rule plus `bob task tidy`, never a
> validity rule.
>
> Notes are the only prose unit. A note sits directly under its task only while the
> task owns no req, as the implicit Notes; otherwise it lives in the Notes drawer.
> Managed lines are Bob-owned: Bob owns their grammar, its gestures and writers
> maintain them (hand edits are read and canonicalized), and they are never scooped,
> split, or merged as notes.
>
> Rendering follows one grammar, identity by shape and state by fill and ink:
> checkbox for a task, diamond for a requirement, tray for a drawer, native dot for a
> note, a managed line's own emoji in its bullet slot, a faint tick for each row inside a
> log, and an inline ring for a Task Link. Only note bullets keep Obsidian's native dot.
>
> **Built on.** The anatomy decisions this record ties together, each still
> authoritative for its own detail:
>
> - [[decisions:capture-bullets-mirror-the-task-block]]: a first-level capture bullet is the task's child, so a draft reads like the block it writes.
> - [[decisions:drawers-keep-their-names]]: a drawer is a direct, non-checkbox, whole-bold child; capitalization is not structure.
> - [[decisions:task-reqs-are-met-with-their-task]]: a req is a non-`#task` checkbox child at any depth, met with its owner. It also sets the Notes rule (`notes_drawer_birth = with_first_note`) and the six-zone layout.
> - [[decisions:task-deps-are-depends-on-links]]: prerequisites live on one managed Depends-On first-child line, which is the source of truth; BLOCKS is its generated mirror.
> - Task relations (`docs/task-relations.md`, [[glossary:task-relation]]): authored on one LINKS line and mirrored on a generated LINKED FROM line, which also carries mentions; MOVED is frozen history.
> - [[decisions:task-log-entries-are-stamped-at-write]] and [[decisions:rotten-keeps-are-logged]]: logs are Bob-written, newest-first, stamped, and immutable; moves, splits, merges, and promotions carry them byte for byte.
> - [[decisions:existing-task-links-carry-notes]] and [[decisions:notebook-routes-write-notes]]: the note bullet is the shared prose unit for tasks and notebooks.
> - [[decisions:mac-capture-is-a-thin-client]]: clients draw anatomy marks from bob's annotations and never infer them from bytes.
>
> **Why.** In December 2026, 86% of the dotted rows under tasks were logs, log entries,
> and link lines, so the dot told Bryan nothing and machine history drowned his prose.
> The shape grammar in `docs/task-requirements.md` §4 already promised "a dot for a
> note"; this record makes it true. Rejected alternatives:
>
> - **Dots everywhere (status quo).** Structure and prose look alike.
> - **Zone stroke marks beside the emoji.** Every managed line carries two symbols.
> - **Container drawers or callouts for links and logs.** They rewrite bytes and fight the outliner.
> - **Rails or brackets per zone.** Geometry-brittle across Live Preview, Reading view, and Mac.
> - **Per-renderer pattern matching.** It drifts: the REOPEN LOG was a "note" to every reader until `bob-cli-rt`.
>
> **Cost.** Hiding inline emoji needs editor decorations in Live Preview and a span wrap
> in Reading view. Emoji metrics vary by platform. Every new child kind needs a registry
> entry, a vector, and a mark before any writer emits it.
>
> **Reopens when.** A new managed line has no emoji; Bryan wants notes beside reqs
> directly on the task; Obsidian's list-marker DOM stops being stylable; or the gutter
> emoji prove too loud in daily use.
>
> **Evidence.** `docs/task-requirements.md` §3–§4; bob-cli `ca070941` (task block
> layout), `f888213a` (`bob task tidy`), `bob-cli-rt`; bob-plugins `c8846754`
> (requirement diamonds), `2796d63d` (drawer trays); this research
> (`research:202612/task_anatomy_bullet_marks__cld.md`) and its synthesis.

## Recommended solution

1. **Adopt the anatomy rule as stated, with the adjustments above.** Only note bullets keep Obsidian's dot. Notes sit top-level only on tasks without reqs, as the implicit Notes. Subtasks are named as a separate kind. Log rows get the tick. Misfiled notes keep a repair-ink dot.
2. **Draw three voices in one gutter column:** dot for your words, stroke marks for your structure (unchanged diamond and tray), and the managed line's own emoji for Bob's lines, with a faint tick inside logs. Fade everything under closed owners.
3. **Make it reliable by construction.** Fix REOPEN LOG first (`bob-cli-rt`). Then add a Rust-authoritative `line_roles` function with shared TA vectors. Ledger-tools renders from one cached anatomy forest that must pass those vectors. Unrecognized lines stay native.
4. **Ship Obsidian first** behind a default-on **Toggle task anatomy marks**, accepted with a real-Obsidian screenshot matrix. The orphaned-dot relation row is fixed in the same pass. Bring the Mac along later through an additive `anatomy` annotation.
5. **Record it:** the Note Bullet glossary term and a single `task-anatomy` decision that links the anatomy decisions it is built on, plus a `docs/task-anatomy.md` contract page.

If hiding the inline emoji turns out fragile in practice, fall back to option A (zone
stroke marks beside the emoji). It keeps every other part of this design unchanged.
