# Same-Capture Dependencies: Draft-Aware Pickers, `&-`, and `&^id`

> **Research query:** What is the best way to implement the `^local-dep-capture-syntax` task in `~/bob/bob.md` so the feature is intuitive, reliable, and beautiful? Critique the plan: is it a good idea, and would a different approach be better? Clearly call out any justified requirement adjustments, and end with a recommended solution.

![Infographic: link tasks in one draft. The &- token chains each task to the previous one, so step 1 goes to Today and later steps are born Blocked; the &^id token names a task anywhere in the draft, so Announce release waits for both Ship CLI ^cli and Ship Mac ^mac; 188 of 378 dependency links joined tasks created on the same day.](same_capture_dependencies_infographic.png)

## Bottom line

**Build.** Supporting dependencies and relations between tasks created in the same bulk capture is a high-leverage, well-bounded improvement that closes a real gap in Bob's capture-to-execution loop.

[Half of all resolved dependency edges in Bryan's vault](#vault-dependency-shapes) (188 of 378, 50.0%) connect tasks created on the same day, and 91% of those same-day dependents wait on a single same-day prerequisite (a linear chain). Today, capturing a 3-step sequence in one draft either dumps every step flat into `NEW` / `READY` (polluting morning review and per-note Ready caps) or forces the author to invent permanent block IDs up front, repeat `@route` and `&route:id` on every line, write strictly prerequisite-first, and bypass the relationship picker (which cannot see unsaved tasks in the current draft).

### Recommended design in one screen

1. **[Draft-local target tokens](#lexical-grammar-and-resolution-rules) across `&`, `*`, `~`, and `~~` (no new sigil):**
   - **`&-`** (`*-`, `~-[|label]`, `~~-[|label]`) — targets the **immediately preceding task item** in the draft. Two characters, zero invented IDs, auto-rewires chains when a step is inserted or removed, and [avoids any prefix collision](#resolving-the-key-design-conflicts) with `&^<id>`.
   - **`&^<id>`** (`*^<id>`, `~^<id>[|label]`, `~~^<id>[|label]`) — targets the unique task created in this draft carrying explicit `^<id>` or `:<id>`, **in either forward or backward order** and across routes. Bare `&^` (`*^`, `~^`, `~~^`) stays incomplete (`Partial`), scoping completion to tasks in the current draft rather than committing on backspace.
   - **Bare trailing `^<id>` on standalone blank-line task items** (`feat(capture)!`) — matches `@route` list bullets and project-note bullets so `@@route` and unrouted `mac_inbox` drafts can name tasks without repeating `@route^id`.
2. **[Draft-aware relationship pickers](#picker-and-preview-ux) (`In this capture` first):**
   - Opening `&` (`.` on routed items), `*` (`;`), or `~` (`=`) in a multi-item draft prepends an **`In this capture`** section above `This note`, with the preceding task preselected (`↑ above`).
   - **Two keystrokes (`. ↵`)** wire a linear chain by inserting `&-` with zero ID clutter on earlier lines.
   - Selecting an already-named sibling inserts `&^<id>`. Selecting any non-adjacent unnamed sibling applies an **atomic two-edit splice** — appending Bob's suggested ` ^<slug>` to the target task and inserting `&^<slug>` at the cursor — as **one native `⌘Z` Undo** (gated across release trains via `--draft-candidates`).
3. **[Two-phase batch planner](#two-phase-batch-planner-and-latency-guards) + three reliability and latency fixes:**
   - A zero-I/O lexical pre-pass resolves draft references, catches local cycles, marks referenced tasks for ID minting (even when `dependencies.blocks_lines` is `false`), and marks `forward_blocked` tasks so forward-blocked `:id` items defer Pomodoro linking instead of creating and deleting a transient link.
   - Pass 1 stages items in draft order and wires backward edges inline; Pass 2 runs only when forward draft edges exist, then refreshes settled per-item `task_line` / `task_blocks` previews before the existing all-or-nothing commit.
   - Fix two existing bugs and one scaling trap [uncovered during research](#what-works-today-versus-the-seven-gaps):
     1. Guard `stamp_fresh` with `!planner.task_was_created(...)` in `src/native/capture/dependencies.rs:3073` (and `src/native/capture/dependency_drop.rs:206`) so newborn tasks blocked in the same batch stay unstamped `NEW` (`decisions:fresh-confirms-at-birth`).
     2. Replace `DependencyGraph::build`'s per-item full-vault disk read (`K × O(vault)` in `src/native/capture/dependencies.rs:1770–1820`) with a zero-vault-scan fast path for purely draft-local Ready chains and a `1 × O(vault)` batch-cached base graph overlaid with `planner.staged_snapshot()` for mixed batches (`decisions:capture-keystrokes-have-latency-budgets`).
     3. Land after (or alongside) fixing `src/native/capture_language/item.rs:876`, where `.ok()` silently drops item-scoped directive errors on `@route` list bullets (`bob-cli-11u`).

```text
# Linear chain (no invented IDs; step 1 linked to Today, steps 2–3 born Blocked)
@bob
- Design the parser :design-parser
- Implement the parser &-
- Write conformance tests &-

# Fan-in diamond + cross-route blank-line batch + forward reference
@@sase
Announce release @ops &^cli &^mac

Ship bob-cli grammar 53 ^cli

Ship Mac Capture draft picker ^mac ~-|"starts after"
```

Every draft-local token resolves at capture time into standard vault Markdown: one managed `⛓️ **DEPENDS ON:**` child line, derived `[dependsOn::]` / `[id::]` fields, `[?]` Blocked checkbox, and generated `🧱 **BLOCKS:**` mirrors (`decisions:task-deps-are-depends-on-links`). Nothing new is stored in the vault.

---

## Evidence and current-state audit

**Consolidated research for `bob.md#^local-dep-capture-syntax`** · 21 December 2026  
**Target:** `bob-cli` (grammar revision 52 → 53) and `bob-mac-capture`

### The task and adjacent backlog context

Read-only inspection of `~/bob/bob.md` via `bob query` confirms the target task and three adjacent backlog items that bound its namespace:

- **`bob.md#^local-dep-capture-syntax`** (created 2026-12-21): *"Add capture syntax for depending on tasks that are captured in the same bulk capture!"* with child note: *"Think hard about the best way to support this / what the best UX for this is."*
- **`bob.md#^numbered-capture-refs`** and **`bob.md#^ranked-task-links`**: reserve leading/bare digits (`2#read`) for ranked today-lineup task references — another reason not to spend `&2` on draft line numbers.
- **`bob.md#^successor-deps`**: *"Every successor offer menu should allow you to add dependencies between the tasks shown!"* — complements capture-time authoring at close/offer time without replacing draft-time planning.

### Vault dependency shapes

A read-only scan across `~/bob` (excluding dot-directories, `_generated`, `_conflicts`, and `_templates`) measured how born-together dependencies look in practice:

| Vault Metric | Count | Design Implication |
| --- | ---: | --- |
| Total resolved dependency edges | 378 | Mature dependency usage across projects and areas |
| Edges joining tasks with the same `[created::]` date | **188 (50.0%)** | Half of all edges connect tasks conceived on the same day |
| Same-day **and** same-note edges | 157 (41.5%) | Common inside `@route` lists and project notes (`sase_blog_drafts`, `bob`) |
| Distinct same-day, same-note dependents | 127 | Base denominator for shape breakdown |
| …waiting on **exactly 1** same-day prerequisite | **115 (90.6%)** | Linear chains are the 90% path and must require zero ID invention |
| …waiting on **2–5** same-day prerequisites (fan-in) | 12 (9.4%) | Named anchors (`&^id`) are required for diamonds and fan-in waves |
| Tasks acting as both prerequisite and dependent (chain middles) | 40 | Inserting a middle step must not silently corrupt links |

*(Caveat: `[created::]` has day granularity while `[created_at::]` is present on 240 of 6,716 tasks, and many edges were wired in Obsidian or by agents; the census proves the graph shapes that dominate, not historical capture share.)*

### What works today versus the seven gaps

`CaptureBatchPlanner` (`src/native/capture/batch.rs`) already plans items sequentially against in-memory overlays (`staged_snapshot()`), and `staged_note_index` (`src/native/capture/dependencies.rs:1199`) includes notes staged earlier in the batch. Exhaustive testing across all **64 directed-edge subsets of 3 tasks** using explicit backward `&route:id` and `*route:id` locators confirmed that all **25 acyclic graphs** commit exact `DEPENDS ON` / `BLOCKS` lines and `[?]` statuses while all **39 cyclic graphs** fail closed with zero disk mutation.

However, seven concrete gaps make same-capture dependencies painful or buggy today:

| # | Probe / Code Audit | Current Behavior (`bob-cli` rev 52 / `bob-mac-capture`) | Gap |
| --- | --- | --- | --- |
| 1 | `@bob` list: `- A` / `- B` | Plain tasks get no `^id` unless `*`, `~~`, `%z`, `<`, or BLOCKS mirror triggers `needs_new_task_id` (`plan.rs:4905`) | Prerequisite `A` has no `^id` unless manually invented, and `&bob:id` repeats the route |
| 2 | `Sketch ^sketch` (blank-line item, even under `@@bob`) | `^sketch` is emitted mid-line as literal task prose (`- [ ] #task Sketch ^sketch [created_at:: …]`) | Standalone blank-line tasks cannot use trailing `^id` (unlike list and project bullets) |
| 3 | Caret after `Publish &` in a 3-item draft | `capture-complete` (`candidates.rs`) scans only `discover(bob_dir)` on disk | `&`, `*`, `~`, `~~` pickers are completely blind to tasks in the current draft |
| 4 | `Ship &bob:build` before `Build @bob^build` | Fails item 1 (`no task with block ID ^build in bob.md`) | Single-pass sequential planner refuses all forward references |
| 5 | `- Ship ^ship` then `- Build *bob:ship` | `plan_existing_task_dependencies` (`dependencies.rs:3073`) calls `stamp_fresh` without `!planner.task_was_created(...)` | **Bug:** `*` stamps `[fresh:: today]` onto newborn `Ship`, violating `decisions:fresh-confirms-at-birth` |
| 6 | `- Design ^d` then `- Impl :i &bob:d` | `Design` promotes `[ ] → [*]` in staged note, but JSON/human preview card 1 still shows `[ ]` and lacks `🧱 BLOCKS` | Earlier item preview cards are stale when mutated by later batch items |
| 7 | `DependencyGraph::build` (`dependencies.rs:1770–1820`) | Calls `fs::read_to_string` + `note_tasks::scan` over **every note in the vault** once per dependency item | **`K × O(vault)` scaling trap:** a 5-item chain scans the entire vault 4 times during a single `--dry-run` preview |

---

## Critique and justified requirement adjustments

### Critique of the request

The request frames the feature as *"capture syntax for depending on tasks that are captured in the same bulk capture"* and asks us to *"think hard about the UX."* Two principles govern the critique:

1. **Discoverability in Mac Capture matters as much as terse CLI syntax.** In Bob Mac Capture, typing `&` (or `.` after a routed task) immediately opens the modal **Depends On** picker card and focuses its filter bar (`CapturePanelModel.swift:14300`, `CaptureKeyCommandRouter.swift:1750`). A syntax-only design would force Mac users to dismiss or bypass the picker they already use by muscle memory. Putting **`In this capture`** at the top of the existing `&` / `*` / `~` / `~~` picker makes the 90% chain gesture **`. ↵` (two keystrokes, zero memorization)**, while keeping the draft pure, portable text (`decisions:mac-capture-is-a-thin-client`).
2. **The capture grammar is already large (`GRAMMAR_REVISION = 52`, `docs/capture.md` > 13,000 lines).** The feature must add **no new top-level sigil** (`decisions:capture-sigils-say-where-what-how`), **no new `%` directive**, and **no implicit prose trap** that silently blocks pasted lists.

### Justified adjustments to requirements

| ID | Adjustment | Kind | Justification |
| --- | --- | --- | --- |
| **A1** | **Lead with draft-aware pickers + portable text syntax together.** | Expanded | `. ↵` in Mac Capture emits `&-`; non-adjacent picks emit `^id` + `&^id`. CLI, stdin, stash, and paste share the exact same grammar. |
| **A2** | **Unify all four relationship sigils (`&`, `*`, `~`, `~~`), not `&` alone.** | Expanded | All four share `DependencyPickerIndex` in Swift and mirrored scanners in Rust. Supporting `*-` / `*^id` enables goal-first authoring; `~-` / `~^id[|label]` enables non-blocking `"starts after"` chains (`glossary:successor-offer`). |
| **A3** | **Order-independent named references (`&^id`, `*^id`, `~^id`, `~~^id`).** | Added | Forward references eliminate the order trap when thinking outcome-first (`Ship &^impl` above `Implement ^impl`). Note insertion order always stays draft order. |
| **A4** | **Strict draft-only scope (never fall back to disk).** | Added | `&-` and `&^id` resolve *only* to tasks in the current draft. Deleting a producer fails closed instead of silently binding to an old vault task with the same ID. When `^id` exists in the destination note on disk, the refusal teaches `&route:id`. |
| **A5** | **Allow bare trailing `^<id>` on standalone blank-line task items (`!`).** | Changed (`!`) | Makes blank-line batches and `@@route` drafts symmetric with `@route` lists (`Buy paint ^paint`), eliminating broken mid-line `^paint` prose and allowing uniform picker auto-stamping. |
| **A6** | **Convergent born-together semantics (fix `*` freshness bug, preserve §13.5 link guard).** | Bug fix | Newborn tasks never receive `[fresh:: today]` from `*`, forward `&`, or `dependency_drop`. Unlinked pairs produce identical vault bytes regardless of `&` vs `*` or draft order; `:id` on a blocked dependent still triggers `link_guard` (`not_linked`) and promotes open Ready prerequisites to `[*]` Next (`docs/task-dependencies.md` §13.5). |
| **A7** | **Refresh settled preview cards across the whole batch.** | Added | Every item's `task_line`, `task_blocks`, and human/Mac preview reflects final end-of-batch checkbox promotions, `🧱 BLOCKS:` mirrors, and any later `@route:id` dependency drops. |
| **A8** | **Preserve `%t` template `bob capture -E` equivalence.** | Clarified | Draft refs resolve after template expansion so `{0} @bob^{1} {2} %t` works identically to `bob capture -E`, while unconditional `&-` on row 1 fails cleanly with `local_ref_no_previous`. Interactive multi-edit picker splices are omitted on unexpanded `%t` drafts. |
| **A9** | **Stage intra-project `@area^slug@` bullet dependencies as the final epic phase.** | Phased | `CaptureKind::ProjectNote` (`src/native/capture/project_note.rs`) currently supports no `&` / `*` / `~` modifiers at all (even vault `&note:id`). The `&-` / `&^id` grammar needs zero syntax change for project bullets and lands cleanly in Phase 5. |

---

## Resolving the key design conflicts

The four independent research reports converged on verdict (**Build**), draft-aware pickers, two-edit single-Undo splicing, and zero vault-format changes, while disagreeing on four syntax and engine choices. Primary codebase verification resolves all four cleanly:

| Design Question | Competing Proposals | Resolution & Evidence |
| --- | --- | --- |
| **1. "Previous task" token: `&-` vs `&^`** | `&-` (`grk`) vs `&^` (`gem`) vs deferred (`cld`) vs none (`cdx`) | **Choose `&-` (`*-`, `~-`, `~~-`), keep bare `&^` `Partial`.** If `&^` is `Complete` ("previous task") *and* `&^<id>` is also `Complete` ("named task"), `&^` becomes a valid prefix of `&^<id>` with a **different meaning**: (1) backspacing `&^api` by 3 chars leaves `&^`, which is valid and **silently binds to the wrong task** on Return; (2) typing `&^` yields `context: none` in `capture-complete` instead of opening draft-scoped completion; (3) `continuePickerOperator("^")` in `CapturePanelModel.swift:17201` closes the picker and sets `pickerAutoOpenSuppressedStart`, fighting anyone typing `&^api`. Using `-` for previous (matching Unix `cd -` / `git checkout -`) and `^` exclusively for block IDs (`&^` partial → `&^id` complete) gives one symbol per concept and zero prefix ambiguity. |
| **2. Linear chains: explicit `&-` vs numbered steps `1. / 2. / 3.`** | `1. / 2. / 3.` (`cld`) vs explicit 2-char token (`grk`, `gem`) | **Reject implicit `1. / 2. / 3.` chaining; use `&-`.** In Markdown, Slack, GitHub, and LLM output, numbered lists routinely enumerate *parallel* errands or bugs; pasting one into Capture (`Command-V` list paste in `keyboard.md`) would silently mark items 2..N `[?]` Blocked. Worse, under `cld`'s single-line prose fallback, inserting a blank line between `1. A` and `2. B` (normal Bob multi-item style) or deleting `2. B` **silently turns `1. A` into a task literally titled `"1. A"`**. `&-` works identically in lists, blank-line batches, cross-route items, `*`, and `~`, and `. ↵` types it in 2 keystrokes. |
| **3. Task naming: real `^id` + `&^id` vs `%as:name` + `&:name`** | `%as:name` + `&:name` (`cdx`) vs `^id` + `&^id` (`cld`, `grk`, `gem`) | **Choose `^id` + `&^id` (with a teaching rewrite from `&:id`).** Persisted `DEPENDS ON` links already require a real `^block-id` on disk. `%as:name` adds a 10th `%` directive and a second naming layer that makes drafts longer (`%as:links` vs `^links`). Bare trailing `^id` on blank-line items (A5) + route-free `&^id` + strict draft-only scope (A4) solve every failure mode `cdx` raised. Because `&:id` already fails `validate_note("")` (`capture_language/dependencies.rs:195`), adding a `DiagnosticRewrite` (`&:id` → `&^id` when `^id` is in the draft) rescues colon intuition for free. |
| **4. Positional indices (`&1`, `&:2`, `&#1`)** | Rejected by all 4 reports | **Reject.** Inserting, deleting, or reordering a line silently retargets numeric indices to the wrong task; mixed non-task items create counting mismatches; bare `&1` breaks picker search queries (`"1password"`, `"1099"`) and crowds `bob.md#^numbered-capture-refs`. |

---

## Recommended solution

This section is the specification for planning.

### Lexical grammar and resolution rules

Grammar revision: `GRAMMAR_REVISION = 53`.

#### Token table

All draft-local tokens are recognized in the exact same leading/trailing modifier runs (on parent task lines and eligible authored child tails), obeying the same `[[wikilink]]`, `` `code` ``, and backslash-escape (`\&-`, `\&^id`, `\*-`, `\*^id`, `\~-`, `\~^id`) rules as `&note:id`, `*note:id`, `~note:id`, and `~~note:id`:

| Token | Classification | Semantics |
| --- | --- | --- |
| `&-` | `Complete` (`DraftRef::Previous`) | Current task depends on the immediately preceding task item in this draft |
| `*-` | `Complete` (`DraftRef::Previous`) | Immediately preceding task item depends on current task (trailing modifier run; `**` and `*text*` emphasis guards preserved) |
| `~-[\|label]` / `~~-[\|label]` | `Complete` (`DraftRef::Previous`) | Directed task relation (`To` / `From`) with the immediately preceding task item (`\|\|label` one-off hide preserved) |
| `&^` / `*^` / `~^` / `~~^` | `Partial` (draft-scoped query) | Incomplete modifier (`needs` contains `task_dependency` / `blocked_task` / `relation_target`); narrows completion to `In this capture` rows and refuses submit |
| `&^<id>` / `*^<id>` | `Complete` (`DraftRef::Anchor(id)`) | Dependency / reverse-block targeting the unique draft-created task with explicit `^<id>` or `:<id>` (forward or backward) |
| `~^<id>[\|label]` / `~~^<id>[\|label]` | `Complete` (`DraftRef::Anchor(id)`) | Directed task relation targeting the unique draft-created task with explicit `^<id>` or `:<id>` (forward or backward) |
| `text ^<id>` (standalone task item) | `TaskWithBlockId` (`!`) | Trailing-run valid `<id>` (`is_block_id`: `[A-Za-z0-9-]+`, `prj` reserved) on an ordinary blank-line task sets its block ID while keeping `@@route` or default inbox routing. Lone `^` stays prose; `\^id` escapes to literal `^id` |

- **Non-interference with existing tokens:** `&-foo` (hyphen followed by non-whitespace) remains an ordinary `Partial` search query; `~/path`, `~5m`, and `~~strike~~` retain their literal guards in `capture_language/relations.rs:311–335`; `!-` and `!^id` are refused with a clear message (`cannot complete a task created in the same capture`).
- **Eligible endpoints:**
  - **`&^<id>` / `*^<id>` / `~^<id>` targets** must be a task created in the current draft carrying explicit `@route^id`, `@route:id`, list `- text ^id` / `- text :id`, or standalone `text ^id`. Duplicate explicit IDs across routes stay legal unless referenced by an unqualified `&^id` (which then refuses as ambiguous and suggests `&routeA:id` or renaming one `^id`); duplicate IDs targeting the *same* destination note refuse immediately as `duplicate_capture_block_id`.
  - **`&-` / `*-` / `~-` targets** bind to item `i - 1` (the immediately preceding parsed capture item). If item `i - 1` does not exist or is not a single addressable task item (e.g., it is a notebook note, record, URL reference, Pomodoro session operator `+2`/`x`, `!` completion, or multi-target `@a+x @b+y` fan-out), capture refuses rather than silently skipping over non-task items. (An explicit single-target existing-task item `@route+id` or `^route:id` has a clear single task identity `(route, id)` and *may* own or be targeted by `&-`.)
  - **Project-note items (`@area^slug@`):** Remember that `@area^slug@` creates `<area>_<slug>.md` whose project task has block ID `^prj` (not `^slug`). In Phases 1–4, `&-` after a `@area^slug@` item resolves to `(<area>_<slug>.md, "prj")` while `&^slug` emits a targeted diagnostic explaining that `@area^slug@` names the note `<area>_<slug>.md` (`^prj`), not a task `^slug`. Intra-project bullet dependencies follow in Phase 5.

[The draft-reference edit diagram](#figure-references-after-edits) traces how the proposed `&-` follows the immediately preceding item, while `&^id` stays pinned to one named draft task even after that task moves.

<div id="figure-references-after-edits">

```mermaid
---
title: "What does a draft reference follow after an edit?"
accTitle: "Proposed draft references after edits"
accDescr: "The dash follows the immediately preceding item if it is one task. A caret and ID follow a unique draft task even if it moves. Either failed check stops capture."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 12
    wrappingWidth: 258
---
flowchart TD
  REL["`**Proposed &-**<br/>Insert or remove a step`"]
  ABS["`**Proposed &^id**<br/>Move or delete a task`"]
  NEAR{{"`**One task directly above?**`"}}
  MATCH{{"`**One draft match?**`"}}
  TAKEN["`**Use that task**<br/>Chain adjusts`"]
  STOP["`**Stop capture**<br/>Never skip`"]
  FAIL["`**Stop capture**<br/>No vault fallback`"]
  PIN["`**Follow the ID**<br/>In either order`"]
  REL -.->|"check position"| NEAR
  ABS -.->|"check ID"| MATCH
  NEAR -.->|"Yes"| TAKEN
  NEAR -.->|"No"| STOP
  MATCH -.->|"None or several"| FAIL
  MATCH -.->|"Exactly one"| PIN
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class REL,ABS,NEAR,MATCH decision
  class TAKEN,PIN outcome
  class STOP,FAIL risk
  class REL,ABS,NEAR,MATCH,TAKEN,PIN,STOP,FAIL proposed
```

_The proposed `&-` never skips an item, and `&^id` never falls back to the vault if the draft lacks a unique match._

</div>

#### Refusal and diagnostic matrix

All draft-local validations run identically in `bob capture-parse` (surfacing inline diagnostics + optional `DiagnosticRewrite`) and `bob capture` (failing closed before any write):

| Code | Trigger | Diagnostic Message & Recovery |
| --- | --- | --- |
| `local_ref_no_previous` | `&-` / `*-` / `~-` on item 1 | `` `&-` depends on the previous task in this capture, and this is the first item `` |
| `local_ref_not_a_task` | `&-` after non-task item `N` | `` `&-` points to item N (<kind>), not a task — name an earlier task with `^id` and use `&^id` `` |
| `local_ref_ambiguous_previous` | `&-` after multi-target fan-out item | `` `&-` is ambiguous because item N targets multiple tasks; name one explicitly `` |
| `local_ref_unknown` | `&^foo` matches 0 draft tasks | `` no task in this capture has `^foo` `` — appends `` (`<note>.md` already has `^foo`; write `&<route>:foo`) `` if present on disk, or suggests a close draft `^id` rewrite |
| `local_ref_ambiguous` | `&^foo` matches ≥ 2 draft tasks (different routes) | `` `^foo` names 2 tasks in this capture (`a.md` item 1, `b.md` item 3); give one a distinct `^id` `` |
| `duplicate_capture_block_id` | Two draft tasks claim `^foo` in the same destination note | `` two tasks in this capture both request `^foo` in `<note>.md` (items M and N) `` |
| `local_ref_self` | `&^foo` on the item declaring `^foo`, or `&- *-` self-loop | `` "<title>" cannot depend on itself `` |
| `local_dependency_cycle` | Cycle across draft edges (`A &^b` + `B &^a`, or `A` + `B &- *-`) | `` task dependency cycle in this capture: "<A>" -> "<B>" -> "<A>" `` |
| `invalid_dependency` (rewrite) | `&:foo` or `&^note:foo` | Teaches `&^foo` (with one-click `DiagnosticRewrite` to `&^foo` when `^foo` is in the draft) or `&note:foo` |

---

### Picker and preview UX

This covers the picker, multi-edit splicing, editor spans, and previews.

#### Picker flow

The picker lists `In this capture` first.

When `bob capture-complete` runs in `task_dependency`, `blocked_task`, `relation_to`, or `relation_from` context on a draft with at least one other task item:

1. **Grouping & ordering:** An **`In this capture`** section (`group: "in_draft"`) appears **above** `This note`, `In Progress`, `Next`, per-note sections, and `Completed history`.
   - **Row 1 (preselected on empty filter):** the immediately preceding task item (when eligible), badged **`↑ above`** (`1 · <route>`).
   - **Remaining rows:** other earlier task items in reverse-recency order (nearest above first), followed by later draft task items badged **`↓ below`**.
   - **Draft-only narrowing (`&^` / `^` in filter):** When the token starts with `&^` (or the user types `^` as the leading character of the picker filter), vault rows filter out and only `In this capture` rows appear — allowing instant keyboard selection of draft tasks without scanning vault noise.
   - **Guard parity:** Self rows, already-linked rows (`Already added` / `Already blocked` / `Already linked`), and rows that would close a draft cycle (`would create a dependency cycle`) render disabled with Bob's explanation.

```mermaid
---
title: "What does selecting a draft task insert?"
accTitle: "In-draft relationship picker insertion routing"
accDescr: "Opening a relationship picker lists In this capture tasks first. Selecting a named task inserts sigil-caret-id; selecting an unnamed task inserts sigil-hyphen when immediately above, or atomically stamps caret-id on the target and inserts sigil-caret-id."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 18
    wrappingWidth: 240
---
flowchart TD
  OPEN["`**Open & / * / ~ picker**<br/>In this capture listed first`"]
  Q1{{"`**Target already has ^id?**`"}}
  Q2{{"`**Immediately above item?**`"}}
  NAMED["`**Insert &^id**<br/>Single edit, pinned to ID`"]
  PREV["`**Insert &-**<br/>Single edit, zero ID clutter`"]
  STAMP["`**Append ^id + insert &^id**<br/>Two-edit splice, one Undo`"]
  OPEN ==>|"pick draft row"| Q1
  Q1 -->|Yes| NAMED
  Q1 -->|No| Q2
  Q2 -->|Yes| PREV
  Q2 -->|No| STAMP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class OPEN focus
  class Q1,Q2 decision
  class NAMED,PREV,STAMP outcome
```

*Figure 1. Selecting an already-named draft task inserts `&^id` (`*^id` / `~^id`), selecting an unnamed immediately preceding task inserts `&-` with zero clutter on the earlier line, and selecting a non-adjacent unnamed draft task atomically appends Bob's suggested ` ^id` to that task and inserts `&^id` in one undoable edit. (Rendered with Mermaid CLI 12.0.0: 716.5 × 714 px, PDF fit 91.1%.)*

2. **Atomic Two-Edit Splice & Single `⌘Z` Undo:**
   - Unlike an ID-less *on-disk* task — which opens the modal *"Add ID and use task — edits that note now"* prompt because it mutates a vault file immediately — an unnamed *draft* task exists only in the editor buffer.
   - Bob computes a deterministic collision-free slug from the target item's title using `capture_block_ids::suggest_ids_with_used` (checking `discovered.used_block_ids`, all explicit IDs in the draft, and any dangling `&^name` tokens already typed in the draft so Bob never accidentally collides with a dangling reference).
   - Bob emits an ordered `draft_edits` array (`[{start, end, replacement: " ^<slug>"}, {start, end, replacement: "&^<slug> "}]`) plus `final_cursor` and a clear action summary (`Inserts &^<slug> and names item 1 ^<slug>`), and only authorizes the row after reparsing the combined edit in memory to prove the insertion site (e.g., before any `%sase:` tail) preserves owner and target identity.
   - `CapturePanelModel` validates draft generation and UTF-8 boundaries, applies the non-overlapping edits in descending offset order, and collapses the affected span into a single `CaptureNativeRewriteEdit` (reusing the `applyBlockIDSpliceNatively` bridge in `CapturePanelModel.swift:15928`) so **one `⌘Z` reverts both lines**.

3. **Editor Spans & Settled Previews:**
   - **Editor highlighting (`CaptureEditorPalette.swift`):** Keep existing sigil hues (`&` primary/indigo, `*` teal, `~`/`~~` mint) and paint a subtle capsule wash (`0.13` alpha, `0.24` with Increase Contrast) behind complete `draft_ref` spans (`-` or `^<id>`). While the caret rests on a `^id` or `&^id`, lightly underline the matching endpoint in the draft.
   - **Settled preview (`bob capture --dry-run` & Mac preview cards):** Relationship rows render `⛓ depends on · <Title> · this capture` (with a subtle `this capture` pill in Mac Capture and `(this capture)` in CLI human output), show auto-minted `^id`s beside each item's destination, and display **final settled checkboxes** (including `[ ] → [*]` prerequisite promotions and `🧱 BLOCKS:` lines on item 1).

[The blocked-link preview diagram](#figure-blocked-link-preview) follows a later blocked task that promotes its prerequisite to Next, showing how the proposed refresh makes the first preview card match the staged note.

<div id="figure-blocked-link-preview">

```mermaid
---
title: "Does the preview show the promotion to Next?"
accTitle: "A blocked task requests a Pomodoro link"
accDescr: "Impl depends on Design. In both cases Impl stays unlinked and Design becomes Next. Today the first preview still shows Ready. The proposed refresh shows Next and the BLOCKS line."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 22
    wrappingWidth: 246
---
flowchart TD
  subgraph PLAN["Proposed · Draft reference"]
    direction TB
    PREQ["`**Draft**<br/>Design<br/>Impl :impl &-`"]
    PGUARD["`**Impl depends on Design**<br/>Blocked and unlinked`"]
    PNOTE["`**Design in staged note**<br/>Ready becomes Next`"]
    PCARD["`**Design in preview**<br/>Next, BLOCKS shown`"]
    PREQ -.->|"request Pomodoro link"| PGUARD
    PGUARD -.->|"promote prerequisite"| PNOTE
    PNOTE -.->|"refresh preview"| PCARD
  end
  subgraph NOW["Today · Explicit note reference"]
    direction TB
    NREQ["`**Draft**<br/>Design ^d<br/>Impl :i &bob:d`"]
    NGUARD["`**Impl depends on Design**<br/>Blocked and unlinked`"]
    NNOTE["`**Design in staged note**<br/>Ready becomes Next`"]
    NCARD["`**Design in preview**<br/>Ready, BLOCKS missing`"]
    NREQ -->|"request Pomodoro link"| NGUARD
    NGUARD -->|"promote prerequisite"| NNOTE
    NNOTE -->|"preview stays stale"| NCARD
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class NREQ,NGUARD,NNOTE,PREQ,PGUARD,PNOTE focus
  class NCARD risk
  class PCARD outcome
  class PREQ,PGUARD,PNOTE,PCARD proposed
  style NOW fill:none,stroke:#3B78C2
  style PLAN fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_Impl stays blocked and unlinked in both cases. The proposed preview shows Design as Next with its BLOCKS line._

</div>

---

### Two-phase batch planner and latency guards

This covers the two-phase batch planner, bug fixes, and latency guards.

```mermaid
---
title: "How does capture plan backward and forward draft edges?"
accTitle: "Two-phase batch planner for same-capture dependencies"
accDescr: "A lexical pre-pass resolves draft tokens and catches cycles; Pass 1 stages tasks in draft order and writes backward edges; Pass 2 runs only when forward draft edges exist; final previews refresh before one atomic commit."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 18
    wrappingWidth: 260
---
flowchart TD
  PRE["`**Lexical Pre-Pass**<br/>Resolve &- / &^id; reject cycles`"]
  P1["`**Pass 1: Draft-Order Stage**<br/>Mint needed ^id; write backward edges`"]
  Q1{{"`**Any forward draft edges?**`"}}
  P2["`**Pass 2: Forward Edges**<br/>Wire forward refs; skip fresh stamp`"]
  SYNC["`**Refresh & Atomic Commit**<br/>Sync item previews; write all or none`"]
  PRE ==>|"zero I/O"| P1
  P1 ==>|"cached vault graph"| Q1
  Q1 ==>|No| SYNC
  Q1 -.->|"Yes (optional)"| P2
  P2 -.->|"settle links"| SYNC
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class PRE,P1 focus
  class Q1,P2 decision
  class SYNC outcome
```

*Figure 2. `plan_capture_batch_inner` validates draft references up front, inserts tasks in draft order while wiring backward edges inline, runs Pass 2 only when forward draft edges exist, and refreshes settled item previews before the existing preimage-checked atomic commit. (Rendered with Mermaid CLI 12.0.0: 548.5 × 940 px, PDF fit 95.0%.)*

#### Step-by-step execution

Execution in `src/native/capture/plan.rs`:

1. **Pre-requisite Parser Bug Fix (`src/native/capture_language/item.rs:876`):**
   - Replace `.ok()` on `resolve_item_scoped(&directive_occurrences)` before the `masked_item.list.is_some()` early return so unknown/duplicate item directives on `@route` list bullets fail closed (`bob-cli-11u`).
2. **Lexical Pre-Pass (0 ms, zero disk I/O):**
   - Build `DraftTargetTable` over expanded items (`parse_ordinary_draft` and `parse_template_expansion` alike), recording each item's occurrence index, effective destination route, explicit `^id` / `:id`, and task eligibility.
   - Resolve every `DraftRef::Previous` and `DraftRef::Anchor(id)` to its target occurrence `j`, enforce all `local_ref_*` and `duplicate_capture_block_id` diagnostics, and run DFS cycle detection over draft edges immediately.
   - Compute:
     - `locally_referenced: BTreeSet<usize>` — every item `j` targeted by any draft-local `&`, `*`, `~`, or `~~` edge.
     - `explicit_ids_by_dest: BTreeMap<PathBuf, BTreeSet<String>>` — pre-reserve every explicit `^id` / `:id` declared later in the draft on `dependency_ctx.reserve_block_id(...)` so an earlier auto-minted ID can **never** collide with a later item's authored `^id`!
     - `forward_blocked: BTreeSet<usize>` — every item `i` that has a forward `&` to an open later item `j > i` or is targeted by a later item's `*-` / `*^id`.
3. **Pass 1 (Draft-order item creation + inline backward edges):**
   - Extend `needs_new_task_id` (`src/native/capture/plan.rs:4905`) with `|| locally_referenced.contains(&item_index)` so every referenced unnamed task mints one deterministic `^id` at birth via `mint_staged_block_id` — **even when `dependencies.blocks_lines` is disabled**.
   - Record an exact `occurrence_index -> (canonical_relative_path, block_id)` map on `CaptureBatchPlanner` (`src/native/capture/batch.rs:471–498`), maintained across `remap_created_task` / inbox routing. If a target's staged identity disappears or cannot be proved, fail closed.
   - For items in `forward_blocked` carrying `CaptureKind::Pomodoro`, suppress writing a transient Pomodoro link in Pass 1 and record the link intent for Pass 2.
   - Rewrite backward draft edges (`j < i`) directly to their verified `(target_relative_path, target_block_id)` (bypassing basename catalog lookup via a pre-resolved target variant) and run the unchanged `plan_new_task_dependencies` / `plan_blocked_task_writes` / `plan_relation_writes` paths.
4. **Pass 2 (Forward draft edges only, when `has_forward_draft_edges`):**
   - Resolve deferred forward `&`, `*`, `~`, and `~~` edges against the now-staged notes using `plan_existing_task_dependencies` / `plan_blocked_task_writes` / `plan_relation_writes`.
   - Settle any deferred `forward_blocked` Pomodoro link intent through the §13.5 link guard (`not_linked` + promoting open Ready prerequisites to `[*]` Next).
5. **Freshness Bug Fix (`src/native/capture/dependencies.rs:3073` & `dependency_drop.rs:206`):**
   - Guard `stamp_fresh` with `!planner.task_was_created(&dep_abs, dependent_block_id)` so newborn tasks touched by `*`, Pass 2 forward `&`, or same-batch dependency drops remain unstamped `NEW` (preserving explicit `%f` / `%f0` stamps when authored on the task line).
6. **Settled Preview Sync & Atomic Commit:**
   - Re-read final staged lines for any created task mutated after its Pass 1 birth so `captures[k].task_line`, `task_blocks`, and human/Mac previews reflect final checkboxes (`[*]`, `[?]`) and `🧱 **BLOCKS:**` lines, then commit via `capture/commit.rs` preimage checks and full rollback.

#### Latency budget compliance

Governing decision: `decisions:capture-keystrokes-have-latency-budgets`.

| Capture Lane | Frozen Mac p95 Budget | Expected Delta | Architectural Guard |
| --- | ---: | ---: | --- |
| `capture-parse` | ≤ 25 ms (post-commit) | **< 0.1 ms** | In-memory `DraftTargetTable` + linear DFS over draft items (zero file I/O) |
| `capture-rewrite` | ~17 ms baseline | **0 ms** | Existing `.` / `;` / `=` aliases unchanged; zero extra vault reads |
| `capture-complete` | ≤ 100 ms (`&` 85 / `*` 77 / `~` 97 ms) | **< 0.5 ms** | Reuses `discovered.used_block_ids` already loaded once by `discover()`; `&^` prefix skips vault discovery entirely |
| `capture --dry-run` | ≤ 150 ms (settled preview) | **Net speedup on chains** | (1) **Zero-vault-scan fast path:** purely draft-local Ready chains have no vault edges and cannot cycle through disk tasks, skipping `DependencyGraph::build` vault walks completely. (2) **Cached base graph:** mixed vault + draft batches build the on-disk `DependencyGraph` at most **once** per `DependencyContext` (sourced from byte-prefiltered `SharedNoteBytes` rather than re-reading every vault note) and overlay `planner.staged_snapshot()` per item (`1 × O(vault)` instead of `K × O(vault)`). |

---

### Additive wire contract and cross-train safety

`bob-cli` and `bob-mac-capture` ship on independent trains (`decisions:mac-capture-is-a-thin-client`, `decisions:bob-cli-releases-ride-a-daily-train`). `schema_version` stays `1`; `GRAMMAR_REVISION` advances to `53`:

1. **`bob capture-parse -f json`:**
   - `dependencies[]`, `blocked_tasks[]`, and `relations[]` entries keep `note` and `block_id` optional when unresolved (`CaptureParseRelationshipMarker` in `CaptureModels.swift` already decodes both as optional!) and add optional:
     ```json
     "draft_ref": { "kind": "previous" }
     ```
     or
     ```json
     "draft_ref": { "kind": "anchor", "block_id": "cli" },
     "resolved_item": 2,
     "resolved_text": "Ship bob-cli grammar 53"
     ```
   - New `SpanKind::DraftRef` (`"draft_ref"`) covers the `-` or `^<id>` tail while the leading sigil keeps `"dependency_sigil"` / `"blocked_task_sigil"` / `"relation_sigil"` so older Mac apps still highlight the sigil.
2. **`bob capture-complete -f json` (gated by `--draft-candidates`):**
   - Inspecting `DependencyPickerPresentation.swift:91, 603` revealed two cross-train invariants: (a) row keys use `"\(note)|\(taskRef)"`, and (b) unknown `group` strings fall back to `.open` (which on an older Mac app would mix draft rows into per-note on-disk sections, and if `requires_block_id: true` were ever set, would wrongly invoke `bob capture-task-id` on disk for an unsaved task!).
   - Therefore, updated `bob-mac-capture` passes **`--draft-candidates`** to `bob capture-complete` (mirroring `-O` / `--open-first`):
     - **With `--draft-candidates`:** `bob-cli` prepends `"group": "in_draft"` rows with unique `"task_ref": "draft:<item>"`, `"requires_block_id": false`, `"in_draft": {"item": 1, "relation": "previous" | "above" | "below"}`, and `"draft_edits": [{"start": …, "end": …, "replacement": …}, …]` plus `"final_cursor": <usize>`.
     - **Without `--draft-candidates` (older Mac app or `capture_complete/shell.rs`):** bare `&` omits `in_draft` rows so older clients stay 100% untouched; explicit `&^` / `*^` / `~^` queries return only single-edit rows (`&-` and already-named `&^<id>`) that any single-replacement client or shell completion can apply safely.
3. **`bob capture [--dry-run] -f json`:**
   - `PrerequisiteJson` and `RelationUpdateJson` gain optional `"in_draft": true` and `"draft_item": <usize>`.
   - `captures[k].task_line` and `task_blocks` report the settled post-batch state.

[The picker client-support diagram](#figure-picker-client-support) shows older clients held to single edits on explicit draft queries, with paired edits withheld on unexpanded `%t` templates even for opted-in clients ([adjustment A8](#justified-adjustments-to-requirements)).

<div id="figure-picker-client-support">

```mermaid
---
title: "Which edits can the proposed picker offer?"
accTitle: "Proposed completion rules for different clients"
accDescr: "Without the draft candidates flag, bare ampersand offers no draft rows and an explicit draft query offers single edits only. Clients that opt in may offer verified two-edit picks except on unexpanded templates."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 14
    wrappingWidth: 226
---
flowchart TD
  FLAG{{"`**Client opts in?**<br/>--draft-candidates`"}}
  QUERY{{"`**Which query?**`"}}
  TEMP{{"`**Unexpanded template?**<br/>%t`"}}
  NONE["`**Vault only**<br/>Omit draft rows`"]
  ONE["`**One edit only**<br/>&- or named &^id`"]
  SKIP["`**Template draft**<br/>No paired edits`"]
  FULL["`**Draft rows first**<br/>Can edit both lines`"]
  FLAG -.->|"No · older app or shell"| QUERY
  FLAG -.->|"Yes · updated Mac app"| TEMP
  QUERY -.->|"Bare &"| NONE
  QUERY -.->|"Explicit &^"| ONE
  TEMP -.->|"Yes"| SKIP
  TEMP -.->|"No"| FULL
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class FLAG,QUERY,TEMP decision
  class NONE,ONE,SKIP muted
  class FULL outcome
  class FLAG,QUERY,TEMP,NONE,ONE,SKIP,FULL proposed
```

_Only clients passing `--draft-candidates` can offer edits to both lines, and unexpanded templates still exclude those picks._

</div>

---

### Phased implementation roadmap and verification matrix

0. **Decision Record (before or with Phase 1, via `/sase_memory_write`):**
   - Record `decisions:same-capture-dependencies-use-dash-and-caret-anchors` citing this report, `decisions:task-deps-are-depends-on-links`, `decisions:capture-star-blocks-existing-tasks`, `decisions:fresh-confirms-at-birth`, `decisions:mac-capture-is-a-thin-client`, and `decisions:capture-keystrokes-have-latency-budgets`.
1. **Phase 1 (`bob-cli` — Grammar, Diagnostics & Blank-Line `^id`, `feat(capture)!`):**
   - Fix `item.rs:876` list-directive error drop (`bob-cli-11u`) if not already landed.
   - Lex `&-`, `*-`, `~-`, `~~-`, partial `&^`/`*^`/`~^`/`~~^`, complete `&^id`/`*^id`/`~^id`/`~~^id` (with escapes and `&:id` / `&^note:id` teaching rewrites) in `capture_language/dependencies.rs` and `relations.rs`.
   - Support bare trailing `^<id>` on standalone `CaptureKind::Task` items (`!` break, `GRAMMAR_REVISION = 53`).
   - Build `DraftTargetTable` resolution and local cycle detection in `capture_language/draft.rs` and `editor_parse.rs`.
2. **Phase 2 (`bob-cli` — Two-Phase Batch Planner, Freshness Fix & Scaling Guards):**
   - Wire `DraftTargetTable`, pre-reserved explicit IDs, `locally_referenced` ID minting, `forward_blocked` link deferral, Pass 1 backward resolution, Pass 2 forward resolution, and settled preview refresh into `capture/plan.rs` and `capture/batch.rs`.
   - Guard `stamp_fresh` with `!planner.task_was_created(...)` in `capture/dependencies.rs:3073` and `capture/dependency_drop.rs:206`.
   - Implement the zero-vault-scan local Ready fast path and `1 × O(vault)` cached base `DependencyGraph` in `DependencyContext`, locked by `graph_build_count` / `snapshot_read_counts` N-vs-4N scaling tests and `scripts/dev/bench_capture` before/after tables.
   - Prove byte-equivalence across the **64 3-node graph oracle**: every accepted draft using `&-` / `&^id` / `*-` / `*^id` (forward and backward) must match a control draft with realized full locators, and unlinked `&` vs `*` / forward vs backward spellings of the same DAG must produce byte-identical Markdown; every cyclic or invalid draft must leave all files byte-for-byte untouched.
3. **Phase 3 (`bob-cli` — Draft-Aware `capture-complete`):**
   - Implement `--draft-candidates`, `in_draft` candidate generation (reusing `discovered.used_block_ids`), `&^` draft-only filtering, cycle/already-added disable reasons, reparse-verified `draft_edits` two-edit splices, and shell-completion single-edit support.
4. **Phase 4 (`bob-mac-capture` — Picker Section, Single-Undo Splice, Spans & Previews):**
   - Pass `--draft-candidates`, render **`In this capture`** first in `DependencyPickerPresentation.swift` with `↑ above` / `↓ below` badges, support `^` prefix filtering to draft rows, apply `draft_edits` as one `CaptureNativeRewriteEdit` (one `⌘Z` Undo), paint `draft_ref` capsule washes + endpoint underlines, and render `this capture` preview pills.
   - Update `docs/capture.md`, `docs/reference/capture-syntax.md`, `docs/reference/json-capture.md`, `docs/guides/add-prerequisites.md`, and `bob-mac-capture/docs/relationship-pickers.md`; verify with `just docs-check`, `just portable-check`, `Scripts/macos-ci-check`, and exact-SHA macOS CI watch.
5. **Phase 5 (`bob-cli` + `bob-mac-capture` — Intra-Project `@area^slug@` Bullet Parity):**
   - Extend `&`, `*`, `~`, `~~` (both vault locators and `&-` / `&^id`) to `CaptureKind::ProjectNote` `## Tasks` rows (`src/native/capture/project_note.rs`), keeping `^prj` self/resident dependency guards (`decisions:projects-block-from-prj-line`) intact.

---

## Open questions with recommended defaults

Every open question below carries an explicit recommended default so `research.7f.plan` can proceed directly without blocking:

1. **Previous-task token spelling (`&-` vs `&^`):**
   - **Recommended default:** **`&-` (`*-`, `~-`, `~~-`)**, keeping bare `&^` `Partial` (draft-scoped picker query) and `&^<id>` `Complete`. Avoids the `&^` / `&^<id>` prefix collision and silent backspace mis-wiring documented in [the design-conflicts section](#resolving-the-key-design-conflicts).
2. **Relationship sigil scope in Phase 1 (`&` + `*` + `~` + `~~` vs `&` + `*` only):**
   - **Recommended default:** **Ship all four (`&`, `*`, `~`, `~~`) together.** They share one picker (`DependencyPickerIndex`) and mirrored scanners; omitting `~` leaves `=` inconsistently blind to draft tasks and forfeits `~-|"starts after"`.
3. **Bare trailing `^<id>` on standalone blank-line task items:**
   - **Recommended default:** **Enable (`feat(capture)!`, grammar 53)** for complete valid block IDs (`[A-Za-z0-9-]+`), keeping lone `^` as prose and `\^id` escaped. Eliminates broken mid-line `^id` prose and unifies blank-line batches with `@route` lists.
4. **Picker selection of a non-adjacent unnamed draft task:**
   - **Recommended default:** **Silently apply Bob's two-edit splice (` ^<slug>` + `&^<slug>`) in one `⌘Z`-undoable edit** (showing both edits in the picker's action footer before Return), without opening a blocking ID-confirmation modal.
5. **Same-draft link on a blocked dependent (`- Design` then `- Impl :impl &-`):**
   - **Recommended default:** **Keep existing `docs/task-dependencies.md` §13.5 behavior** (`Impl` is born `[?]` Blocked and unlinked with `link_guard: not_linked`, promoting `Design` `[ ] → [*]` Next, with card 1's settled preview updated to show `[*]`), rather than inventing a new hard refusal.
6. **Intra-project `@area^slug@` `## Tasks` bullet dependencies:**
   - **Recommended default:** **Include as [Phase 5](#phased-implementation-roadmap-and-verification-matrix) of the epic** (after core bulk capture and Mac picker land in Phases 1–4) so project-note creation reaches full parity without delaying the core workflow.

---

## Governing decisions and sources

### Governing SASE decisions

- `decisions:task-deps-are-depends-on-links` — Managed `⛓️ **DEPENDS ON:**` first-child line is sole source of truth; `[dependsOn::]`, `[id::]`, and `🧱 **BLOCKS:**` are derived.
- `decisions:capture-star-blocks-existing-tasks` — `*` is the dual of `&`, capping new-blocker promotion at Next and consuming live links on blocked targets.
- `decisions:capture-sigils-say-where-what-how` & `decisions:capture-task-directives-are-line-owned` — Sigil roles stay closed (`@` where, `#` place/type, `%` line-owned how); exact commit matching and teaching rewrites.
- `decisions:capture-bullets-mirror-the-task-block` — Indented bullets under a task are child notes, drawers, or requirements (`decisions:task-reqs-are-met-with-their-task`), never dependent tasks.
- `decisions:fresh-confirms-at-birth` — Newly captured tasks stay unstamped `NEW` unless `%f` or `%f0` is authored on their line.
- `decisions:projects-block-from-prj-line` & `decisions:capture-link-drops-blocking-deps` — Blocked tasks hold no live Pomodoro Task Links; §13.5 link guard and §13.5.1 explicit link-drop rules.
- `decisions:unblocked-tasks-are-offered` — Completing step 1 offers step 2 via Successor Offers without auto-linking.
- `decisions:relation-equals-alias-and-flips` & `decisions:relation-card-tab-accepts-ctrl-d-hides` — `=` aliases `~`, fast `==`/`..`/`;;` (350 ms) escape to literal characters, key-based picker selection.
- `decisions:mac-capture-is-a-thin-client` — `bob-cli` owns all grammar, completion, splices, and previews; wire contracts grow additively across independent release trains.
- `decisions:capture-keystrokes-have-latency-budgets` — Frozen Mac p95 budgets (100 ms picker open, 16 ms filter, 150 ms settled preview, 25 ms post-commit parse) and mandatory bench/counter guards.
- `decisions:bob-cli-releases-ride-a-daily-train` — Mark breaking trailing `^id` change with `!`; never edit `Cargo.toml` version or `CHANGELOG.md`.

### Primary codebase and research sources

- Target task & backlog: `~/bob/bob.md` (`^local-dep-capture-syntax`, `^numbered-capture-refs`, `^ranked-task-links`, `^successor-deps`) via `bob query`, plus read-only vault dependency census.
- `bob-cli` (`12682e39`, grammar 52): `src/native/capture_language/{dependencies,relations,directive,draft,item}.rs`, `src/native/capture/{plan,batch,dependencies,blocked_tasks,dependency_drop,blocks_mirror,project_note}.rs`, `src/native/capture_complete/{engine,candidates,model,shell}.rs`, `docs/capture.md`, `docs/task-dependencies.md` §§5, 12–14, `docs/develop/capture-performance.md`.
- `bob-mac-capture` (`e706c641`): `Sources/CaptureCore/{DependencyPickerPresentation,CaptureModels,CaptureBlockIDSplice}.swift`, `Sources/BobMacCapture/{CapturePanelModel,CaptureKeyCommandRouter}.swift`, `docs/{pickers,relationship-pickers,keyboard}.md`.
- Swarm researcher reports consolidated here: `same_capture_dependencies__cdx.md`, `same_capture_dependencies__cld.md`, `same_capture_dependencies__grk.md`, and `same_capture_dependencies__gem.md`.
