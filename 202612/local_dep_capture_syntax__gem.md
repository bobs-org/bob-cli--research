# Local Dependency Capture Syntax (`^local-dep-capture-syntax`)

**Date:** 2026-12-21
**Target Task:** `~/bob/bob.md` (`^local-dep-capture-syntax`)
**Scope:** `bob-cli` capture language, batch planner, completion protocol, and `bob-mac-capture` editor/picker/preview UX

---

## Executive Summary

Supporting dependencies between tasks created in the same bulk capture is a **high-leverage, genuinely worthwhile feature** — it closes the biggest remaining friction gap in Bob's capture-to-execution loop (brain-dumping a 2–6 step plan in one gesture so only step 1 enters Ready/Today while downstream steps are born `[?]` Blocked and surface later through Successor Offers).

However, framing the task purely as *"add capture syntax"* misses the most important half of the design. In Bob Mac Capture, Bryan's muscle memory already runs through `.` (`&`), `;` (`*`), and `=` (`~`) pickers — and today those pickers are **completely blind to tasks in the current draft**. Conversely, making the pickers draft-aware without clean local syntax would still leave CLI, stdin, `%t` templates, and linear chains noisy and brittle.

### Recommended Solution (TL;DR)

1. **Unified Caret-Local Target Syntax across `&`, `*`, `~`, and `~~` (Grammar Revision 53):**
   - **`&^`** (and `*^`, `~^`, `~~^`) — targets the **immediately preceding task** in this draft (2 characters, zero invented IDs, auto-rewires chains when steps are inserted or deleted).
   - **`&^<block-id>`** (and `*^<block-id>`, `~^<block-id>[|label]`, `~~^<block-id>[|label]`) — targets **any task in this draft** carrying an explicit `^<block-id>` or `:<block-id>`, **earlier or later** (supports arbitrary fan-in/fan-out DAGs and forward references with zero silent index drift).
   - Allow **bare trailing `^<block-id>`** on ordinary blank-line tasks (matching `@route` list bullets and project-note bullets) so `@@route` and unrouted inbox batches can name tasks without repeating `@route`.
2. **Draft-Aware Pickers First (`In this draft` section at the top of `&`, `*`, `~`, `~~`):**
   - Typing `.` (`&`) on a routed task or list bullet immediately shows **`In this draft`** above `This note`, with the immediately preceding task preselected at row 1 (`↑ previous`).
   - **2 keystrokes (`. ↵`)** wires a linear chain by inserting `&^` (zero clutter on earlier lines). Pressing `^` on an empty picker filter also acts as a continuation key to insert `&^` directly.
   - Picking a **non-adjacent ID-less draft task** performs an **atomic two-edit splice (one `⌘Z` Undo)**: Bob stamps its clean auto-suggested `^id` onto that target task and inserts `&^id` at the cursor — zero manual ID invention, zero blocking modal, zero index drift.
3. **Two-Phase Local-Edge Batch Planner + Latency & Freshness Fixes:**
   - A lexical pre-pass resolves local refs, detects local cycles, reserves minted IDs (`locally_referenced`), and marks `forward_blocked` tasks so forward-blocked `:id` tasks never create and destroy a transient Pomodoro link.
   - Fix an existing latent bug in `plan_existing_task_dependencies` by guarding `stamp_fresh` with `!planner.task_was_created(...)` so batch-born tasks blocked by `*` or forward `&` stay unconfirmed `NEW`.
   - Avoid the `K × O(vault)` scaling trap in `DependencyGraph::build` with a zero-vault-scan fast path for purely local Ready chains and a batch-cached base graph for mixed drafts, preserving the frozen Mac p95 budgets (`decisions:capture-keystrokes-have-latency-budgets`).
4. **Cohesive Visual Polish:** Soft per-sigil chip washes behind `&^`/`&^id` in the editor, `this draft` pills in preview relationship rows, and clean auto-minted ID visibility before commit.

---

## 1. Governing Decisions & Current-State Audit

### 1.1 Governing Decisions Consulted

This design is governed by the following accepted decisions from `sase memory read roster:decisions`:

- `decisions:mac-capture-is-a-thin-client` — `bob-cli` owns all parsing, completion, rewrite, preview, and vault writes; Bob Mac Capture decodes and presents additive JSON responses and never parses capture grammar in Swift.
- `decisions:capture-sigils-say-where-what-how` — `@` says where, `#` names a place or type, `%` says how; commit matching is exact and errors teach only the current grammar.
- `decisions:capture-star-blocks-existing-tasks` — `*` is the exact dual of `&`; edges store only on the dependent's managed `⛓️ **DEPENDS ON:**` line (`🧱 **BLOCKS:**` is a generated mirror); new blockers transfer commitment capped at Next without auto-linking.
- `decisions:task-deps-are-depends-on-links` — The managed `⛓️ **DEPENDS ON:**` first-child line is the source of truth; `[dependsOn::]` and `[id::]` are derived from it.
- `decisions:capture-keystrokes-have-latency-budgets` — Frozen Mac p95 budgets: picker first open ≤ 100 ms (`&` 85 ms, `*` 77 ms, `~` 97 ms), local picker filter ≤ 16 ms, settled preview ≤ 150 ms, first parse after commit ≤ 25 ms. Every capture change must state its lane cost and hold `bench_capture`.
- `decisions:capture-bullets-mirror-the-task-block` — First-level bullets under a task mirror the task block (reqs, drawers, notes); indentation must not be overloaded to mean dependent tasks.
- `decisions:capture-link-drops-blocking-deps` & `decisions:projects-block-from-prj-line` — Project-blocking and link-guard rules apply uniformly to newly captured blocked tasks.
- `decisions:fresh-confirms-at-birth` & `decisions:ready-is-freshness-gated` — Newly captured tasks are born unconfirmed `NEW` (no `[fresh::]` stamp) unless `%f`, `%f0`, or `%z` explicitly stamps them.
- `decisions:relation-equals-alias-and-flips` — `=` aliases `~`, fast `==`/`..`/`;;` (350 ms) escape to one literal character; any new continuation keys must respect fast double-key escapes.
- `decisions:bob-cli-releases-ride-a-daily-train` — `bob-cli` and `bob-mac-capture` ship independently, so wire contracts must grow additively.

### 1.2 What Already Works Today

`CaptureBatchPlanner` (`src/native/capture/batch.rs`) already stages items sequentially against in-memory file overlays (`staged_snapshot()`), and `resolve_prerequisite_note` (`src/native/capture/dependencies.rs`) falls back to `resolve_staged_note` for notes created earlier in the same batch. In fact, `tests/cli/capture/lists.rs` (`capture_list_matches_equivalent_batch_byte_for_byte`) already proves that an explicit backward dependency works today:

```text
@dev
- Linked task :linked-one
- Dependent task &dev:linked-one
```

Moreover, `bob-cli` already owns a vault-calibrated, collision-safe block-ID minter (`mint_staged_block_id` in `src/native/capture/blocks_mirror.rs`, backed by `capture_block_ids::suggest_ids_with_used` + `BlockIdReservations`), which already mints `^id` at task creation time for `*`, `~~`, `%z`, and `<` (`needs_new_task_id` in `src/native/capture/plan.rs`) and for `&` dependents when `dependencies.blocks_lines` is enabled.

### 1.3 The Six Real Gaps Holding Users Back Today

1. **Manual ID invention & route repetition:** To wire a 4-step chain today, you must invent unique block IDs on every prerequisite (`^step-1`, `^step-2`, `^step-3`) and repeat the full `&route:id` on every dependent — even inside `@dev` lists, `@@dev` batches, or unrouted `mac_inbox` drafts (where unrouted tasks cannot even carry a bare `^id` without writing `@mac_inbox^id`).
2. **Complete picker blindness:** `dependency_candidates`, `blocked_task_candidates`, and `relation_candidates` (`src/native/capture_complete/candidates.rs`) only call `capture_dependency_tasks::discover(bob_dir)` over on-disk files. Tasks you just typed two lines above **never appear** in the `&`, `*`, `~`, or `~~` pickers.
3. **No forward references or `*` against later draft items:** Because `plan_capture_batch_inner` executes strictly item-by-item in a single pass, `Deploy &dev:build` followed by `Build @dev^build` (or `Build *dev:deploy` followed by `Deploy @dev^deploy`) fails with `no task with block ID`.
4. **Latent freshness-stamp bug on batch-born dependents:** `plan_existing_task_dependencies` (`src/native/capture/dependencies.rs`) unconditionally calls `stamp_fresh` whenever the line changes, without checking `!planner.task_was_created(&dep_abs, dependent_block_id)`. Any batch where item 2 blocks item 1 (`Item 1 @dev^a` then `Item 2 @dev *dev:a`) wrongly stamps `[fresh:: today]` onto brand-new item 1, violating `decisions:fresh-confirms-at-birth`.
5. **`K × O(vault)` dry-run scaling hazard:** `plan_new_task_dependencies` and `plan_existing_task_dependencies` both invoke `DependencyGraph::build(ctx, planner, bob_dir, &index)` once **per dependency item**, re-reading and scanning every Markdown note in the vault on each call. On a 5-item dependency chain, a single live preview would scan the vault 4 times, threatening the 150 ms settled-preview budget.
6. **Project-note capture exclusion:** Project-note captures (`@route^id@` / `@route:id@`) create multiple `## Tasks` rows in one gesture, but `resolve_execution_ownership` refuses `&`/`*`/`~` on `CaptureKind::ProjectNote`.

---

## 2. Critique of the Original Plan & Justified Requirement Adjustments

**Overall verdict:** The core idea is **strongly sound**. Bulk capture of interdependent tasks is a foundational GTD workflow: capturing a 3-step sequence flat into `mac_inbox` or `@dev` forces you to either pollute `NEW`/`READY` (and trip `plan.max_ready_per_note`) or switch to Obsidian and wire up dependencies manually after the fact.

However, four adjustments to the initial framing are justified:

### Adjustment A1: Lead With Draft-Aware Pickers, Not Syntax Alone

- **Original framing:** *"Add capture syntax for depending on tasks that are captured in the same bulk capture!"*
- **Critique:** In Bob Mac Capture, typing `&` (or `.` after a routed task / list bullet) immediately opens the modal **Depends On** picker card and moves focus into its filter field. If we only add new syntax without making the picker draft-aware, Mac users would have to dismiss or fight the picker to use the feature. Conversely, if the picker surfaces **`In this draft`** rows first, the 80% workflow becomes **two zero-memorization keystrokes (`. ↵`)**, and the local syntax becomes the clean, readable wire representation that both the picker emits and CLI/power users type directly.

### Adjustment A2: Unify All Four Relationship Sigils (`&`, `*`, `~`, `~~`), Not `&` Only

- **Original framing:** Mentions only *"depending on"* (`&`).
- **Critique:** In `bob-cli` and `bob-mac-capture`, `&`, `*`, `~`, and `~~` already share one lexical scanner family (`dependencies.rs`, `relations.rs`), one picker card (`DependencyPickerDirection`), and one sigil-alias family (`.` / `;` / `=`). Designing local targeting as a **target-address form** (`^` and `^<id>`) rather than a `&`-only operator gives us four wins for almost zero extra complexity:
  - **`&^` / `&^id`**: depends on previous / named draft task.
  - **`*^` / `*^id`**: blocks previous / named draft task — **crucially enabling goal-first capture** (`- Deploy to staging` then `- Build migration *^`) with zero IDs!
  - **`~^` / `~^id[|label]`** and **`~~^` / `~~^id[|label]`**: relates two draft tasks (e.g., `~^|"starts after"` for soft successor chains that never block!).
  - Cancel/complete/merge relation labels targeting or sourced from a brand-new draft task stay refused by the existing new-task close guards.

### Adjustment A3: Allow Bare Trailing `^<block-id>` on Ordinary Blank-Line Tasks

- **Original framing:** Implicitly assumes existing task-naming syntax suffices.
- **Critique:** Today, bare trailing `^<id>` works on `@route` list bullets (`- Task ^id`) and project-note bullets, **not** on blank-line tasks. In a `@@dev` batch or unrouted inbox batch, you cannot name a task without writing `@dev^id` (breaking `@@dev` inheritance) or `@mac_inbox^id`. Allowing bare trailing `^<block-id>` (complete valid IDs only; lone `^` stays prose so `see ^` never breaks) on ordinary blank-line tasks makes all bulk-capture styles 100% uniform and lets the picker's auto-stamp edit work identically everywhere.

### Adjustment A4: Keep Project-Note Capture (`@route^id@`) Syntax-Compatible, Ship as Phase 2

- **Critique:** To a user, creating a new project note with 4 task bullets (`Launch checkout @dev^checkout@\n- A\n- B &^\n- C &^`) feels identical to a `@dev` list. However, `CaptureKind::ProjectNote` renders all bullets inside a single note renderer (`capture/project_note.rs`) that currently supports no `&`/`*`/`~` modifiers at all — not even vault `&note:id`. Trying to bolt full project-note dependency support into Phase 1 would double the surface area and delay bulk capture. **Adjustment:** design `&^` and `&^<id>` so they extend cleanly to project-note task bullets without changing a single character of syntax, and stage project-note support as an explicit Phase 2 follow-up.

---

## 3. Design Space Analysis & Alternatives Evaluated

### 3.1 Syntax Families Compared

| Criterion | **1. Caret-Local (`&^`, `&^id`)** *(Recommended)* | **2. Empty-Note Colon (`&:^`, `&:id`)** *(Runner-up)* | **3. Positional Index (`&^`, `&:1` / `&#1` / `&1`)** | **4. Structural (`->`, `1.`, `%chain`, indent)** |
| --- | --- | --- | --- | --- |
| **Linear chain ergonomics** | `- B &^` (**2 chars**, visually points UP) | `- B &:^` (3 chars, `&:^` punctuation pileup) | `- B &^` (2 chars) | `-> B` (2 chars, linear only) |
| **Fan-in / DAG readability** | `- Test &^api &^ui` (self-documenting, echoes `^api`) | `- Test &:api &:ui` (self-documenting, echoes `&note:id`) | `- Test &:1 &:2` (opaque; requires line counting) | **Cannot express** fan-in/fan-out |
| **Forward ref & goal-first `*`** | `Deploy &^build` or `Build *^` (both work!) | `Deploy &:build` or `Build *:^` | `Deploy &:2` or `Build *^` | **Cannot express** |
| **Dual symmetry (`*`, `~`, `~~`)** | `*^`, `~^\|see`, `~~^\|see` (crisp) | `*:^`, `~:^\|see`, `~~:^\|see` (`~~:^` = 4 syms) | `*:1`, `~:1\|see` | **Cannot express** |
| **Edit resilience (insert/delete/reorder)** | **High:** `&^` auto-rewires chains; `&^id` stays pinned or fails loudly | **High:** Same as Option 1 | **Low (Silent bug!):** Inserting an item above silently rewires `&:1` to the wrong task | Chain auto-rewires; no DAG |
| **Numeric block-ID collision (`^1`)** | **None:** `&^1` unambiguously means draft `^1` | **None** if named-only | **Collides** if mixed with named `&:id` (`is_block_id("1") == true`) | N/A |
| **Non-task item numbering confusion** | **None** (no numbers to count) | **None** | **High:** Does a section bullet or `=focus` count as item 1? | N/A |
| **Grammar / picker collision** | **Zero** (`^` is never in vault note names or `dependency_search_fields`) | **Zero** (`validate_note("")` already invalid in rev 52) | **Fatal for bare `&1`** (collides with searching `"1password"`, `"401k"`, `"Phase 1"`) | **High** (`>` transfer, `<` merge-in, pasted `1.` lists, task-block req/note indent) |
| **List / batch byte-equivalence** | **Preserved 100%** | **Preserved 100%** | Preserved, but error-prone across mixed drafts | **Broken** if `->` is list-only |

### 3.2 Why Caret-Local (`&^`, `&^<id>`) Beats Empty-Note Colon (`&:^`, `&:id`)

Empty-note colon (`&:id`, echoing Obsidian's `[[#^id]]` and `&note:id` with `note` dropped) is the strongest runner-up and a genuinely good idea. Caret-local (`&^` + `&^<id>`) beats it on four concrete points:

1. **2-character chain beauty:** The 80% case is a linear chain. Compare:
   ```text
   @dev                                  @dev
   - Design the schema                   - Design the schema
   - Implement migration &^              - Implement migration &:^
   - Update API &^                       - Update API &:^
   - Deploy to staging &^                - Deploy to staging &:^
   ```
   `&^` is 2 characters and visually points straight up to the preceding task. `&:^` is 3 characters of consecutive punctuation — and its reverse-relation twin `~~:^|see` stacks four symbols (`~~:^`) vs `~~^|see`.
2. **One local sigil, zero mismatch:** On a list bullet, project bullet, or blank-line task, the local ID is written `^schema`. Writing `&^schema` echoes `^schema` verbatim, and dropping the name leaves `&^` ("the task above"). Mixing `&^` (previous) with `&:schema` (named) would create two competing local sigils; unifying on `^` keeps the grammar one rule.
3. **Instant visual separation from vault links:** Even in plain monochrome text, `&dev:schema` (contains `:`) is always a vault locator while `&^schema` / `&^` (contains `^`) is always draft-local.
4. **Zero-cost safety net for colon intuition:** Because `&:schema` is already invalid (`validate_note("")`), `bob capture-parse` can emit a targeted teaching diagnostic with a one-click `DiagnosticRewrite` (`&:schema` → `&^schema`) whenever `^schema` exists in the draft! Nobody gets stuck if they guess `&:schema` first.

### 3.3 Why Positional Indices (`&:1`, `&#1`, `&^^`) Are Rejected

- **Silent mis-wiring on edit:** Inserting a prerequisite at the top of a 4-item draft silently shifts `&:1` and `&:2` onto the wrong tasks without raising an error. Named `&^id` is immune to reordering and fails loudly (`local_ref_unknown`) if the target is deleted.
- **Ambiguous counting in mixed drafts:** Bulk drafts can mix tasks, section bullets, notebook notes, refs, and Pomodoro operators. Counting only tasks diverges from `capture item N` error numbering (`1/N` in CLI output); counting all items forces mental arithmetic.
- **Why `&^` (relative-1) is the ONE exception that *is* resilient:** Unlike `&^2` or `&:1`, inserting a step between A and B (`A`, new `A.5 &^`, `B &^`) automatically rewires the pipeline `A → A.5 → B` — which is almost always the user's actual intent when editing a linear sequence.
- **Why bare `&1` fails Mac Capture UX:** Typing `&1` on the way to searching `"1password"` or `"1099"` would terminate the picker and bind to draft item 1 at keystroke 2.
- **Why `&&` is rejected:** Fast `..` (< 350 ms) is already claimed as the literal-period escape after `.` → `&` (`keyboard.md`), `**` is Markdown bold, and `~~` is already Linked From (`decisions:relation-equals-alias-and-flips`).

### 3.4 Why Structural Chains (`->`, `1.` Lists, Indentation, `%chain`) Are Rejected

- **Indentation** is already owned by task-block children (`decisions:capture-bullets-mirror-the-task-block`, `decisions:task-reqs-are-met-with-their-task`).
- **Numbered lists (`1.`, `2.`)** risk silently marking 4 out of 5 pasted independent tasks `[?]` Blocked.
- **`->` arrows** suffer from classic dependency-vs-execution direction ambiguity, overlap visually with `>` (transfer/merge) and `<` (merge-in), cannot represent fan-in/fan-out DAGs, and break the list/batch byte-equivalence invariant.
- **Ephemeral draft aliases (`$a`, `[a]`)** invent a second naming vocabulary when Obsidian's persisted `⛓️ **DEPENDS ON:**` line already requires a real `^block-id`.

---

## 4. Detailed Specification of the Recommended Design

### 4.1 Syntax & Lexical Grammar (Grammar Revision 53)

#### Complete Local Reference Forms

All four relationship sigils accept two draft-local target shapes in the exact same leading/trailing modifier runs (parent line or authored child line) where vault `&note:id`, `*note:id`, `~note:id`, and `~~note:id` already work:

| Token | Meaning | Duals |
| --- | --- | --- |
| `&^` | Depends on the **immediately preceding item** in this draft | `*^` (blocks prev), `~^[\|label]` (links to prev), `~~^[\|label]` (prev links here) |
| `&^<block-id>` | Depends on the unique draft task with explicit `^<block-id>` or `:<block-id>` (earlier **or** later) | `*^<block-id>`, `~^<block-id>[\|label]`, `~~^<block-id>[\|label]` |

- **Block ID rules:** `<block-id>` uses Bob's existing `is_block_id` predicate (`[A-Za-z0-9-]+`, case-preserving, `prj` excluded unless naming a project's `^prj`).
- **Escapes & protected spans:** `\&^`, `\&^schema`, `\*^`, `\~^` consume only the backslash and stay literal prose. Tokens mid-line, inside `` `code` ``, or inside `[[wikilinks]]` stay literal prose.
- **Matching `^id` and `:id` alike:** A draft task authored as `- Design schema :schema` or `Design schema @dev:schema` creates block anchor `^schema` in the vault, so `&^schema` matches both `^schema` and `:schema` targets.
- **Bare trailing `^<block-id>` on blank-line tasks:** On an ordinary `CaptureKind::Task` item with no local route-attached block ID, a trailing-run `^<block-id>` (`TaskIdLex::Valid`, whitespace-preceded, not containing `:`, escaped via `\^id`) sets `CaptureKind::TaskWithBlockId { block_id }` while preserving `@@route` inheritance or default `mac_inbox` routing. Lone `^` stays prose on blank-line items (`@route^` remains the Block ID prompt).
- **Idempotent repeats:** Typing `&^ &^` or `&^ &^schema` (when `^schema` is the previous item) deduplicates cleanly into one link (`already_present` tallied), matching existing `&note:id` repeat semantics.
- **`%t` bulk templates:** Because `%t` expands to plain draft text before parsing, explicit-column templates (`{0} @dev^{1} {2} %t`) automatically support `&^` and `&^<id>`. Putting unconditional `&^` in a `{0}`-only template rightly refuses on row 1 (`local_ref_no_previous`), preserving the exact `bob capture -E` equivalence contract.

#### Examples Across All Bulk-Capture Modes

```text
# 1. Linear chain in a @route list (zero invented IDs; step 1 linked to Today!)
@dev
- Design the schema :design-schema
- Implement the migration &^
- Update the API &^
- Deploy to staging &^

# 2. Fan-in diamond DAG (mix of named &^id and previous &^)
@dev
- Write backend API ^api
- Build frontend UI ^ui
- Integration test &^api &^ui
- Deploy to prod &^

# 3. Goal-first capture using *^ (blocks the task right above)
@dev
- Deploy to staging
- Build the migration *^

# 4. Cross-route blank-line batch with @@route and forward reference
@@sase
Deploy handoff feature @ops &^impl

Implement handoff protocol ^impl
- [ ] Add unit tests

Write release note ~^|"starts after"

# 5. Existing-task owner depending on a newly captured task
Ask Kelly for Q4 numbers @job

^job:send-report &^
```

#### Strict Resolution Rules & Actionable Diagnostics

All local resolution rules run identically in `bob capture-parse` and `bob capture`, refusing before any vault write:

| Condition | Code | Behavior / Message |
| --- | --- | --- |
| `&^` on item 1 (no preceding item) | `local_ref_no_previous` | `` `&^` has no previous task in this draft `` |
| `&^` after non-task item (section bullet, notebook note, record, ref URL, Pomodoro operator, `!` complete) | `local_ref_not_a_task` | `` `&^` points to item N (`…`), which is a <kind>, not a task — name a task with `&^<id>` or `&<note>:<id>` `` |
| `&^` after multi-target fanout (`Note @a+x @b+y`) | `local_ref_ambiguous_previous` | `` `&^` is ambiguous: item N targets 2 tasks; name one explicitly `` |
| `&^<id>` matches 0 draft tasks | `local_ref_unknown` | `` no task with `^<id>` in this draft `` (adds `did you mean &^<close>?` for close draft IDs, or `did you mean &<route>:<id>?` if `^<id>` exists on disk) |
| `&^<id>` matches ≥ 2 draft tasks in different routes | `local_ref_ambiguous` | `` `^<id>` matches 2 tasks in this draft (`dev.md` item 1, `ops.md` item 2); write `&dev:<id>` or `&ops:<id>` `` |
| `&^<id>` targets the item itself | `local_ref_self` | `` `&^<id>` names this task itself; a task cannot depend on itself `` |
| Cycle among draft tasks (`A &^b` + `B &^a`, or `A` + `B &^ *^`) | `local_dependency_cycle` | `` task dependency cycle in this draft: "A" -> "B" -> "A" `` |
| `&:id` (colon typo for local ref) | `invalid_dependency` | Teaches `&^<id>` (with `DiagnosticRewrite` to `&^<id>` when `^<id>` exists in draft!) |
| `&^note:id` (mixed local + vault syntax) | `invalid_dependency` | Teaches `&note:id` for vault or `&^id` for draft (with `DiagnosticRewrite`) |
| `^` after a project-note capture (`Launch @dev^x@`) | Valid! | Targets the new project's `dev_x.md#^prj` task |
| Existing-task item (`@dev+auth`, `Note @dev+auth`, `^dev:auth`) | Valid! | Resolves cleanly to `dev.md#^auth` |

---

### 4.2 Beautiful, Intuitive UX (Bob Mac Capture & CLI)

#### Picker Insertion Flow (`In this draft` First)

Whenever the current draft contains at least one other eligible task, `bob capture-complete` prepends an **`in_draft`** group ahead of `in_this_note`, `in_progress`, `next`, per-note groups, and `completed`. Inside `In this draft`:

- **Row 1 (preselected on empty filter):** the immediately preceding task (when valid), badged **`↑ previous`**.
- **Remaining rows:** other earlier tasks in reverse-recency order (closest above first), followed by later draft tasks badged **`↓ below`**.
- **Guard parity:** rows that are already referenced show **`Already added`** / **`Already blocked`** / **`Already linked`**; rows that would close a local dependency cycle render disabled with **`would create a dependency cycle`**.
- **Action line:** `↩ insert · ^ previous (&^) · space adds another &` (and matching copy for `*`, `~`, `~~`).

```mermaid
---
title: "What does Bob insert when selecting a draft task?"
accTitle: "Draft-task picker insertion flow"
accDescr: "Decision flow showing how Bob Mac Capture inserts &^, &^id, or atomically stamps a suggested ^id when picking an in-draft task."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 18
    wrappingWidth: 260
---
flowchart TD
  OPEN["`**Open & picker**<br/>In this draft sits first`"]
  Q1{{"`**Press ^ directly?**`"}}
  Q2{{"`**Target has ^id?**`"}}
  Q3{{"`**Immediately above?**`"}}
  PREV["`**Insert &^**<br/>Single edit, zero clutter`"]
  NAMED["`**Insert &^id**<br/>Single edit, pinned to ID`"]
  STAMP["`**Stamp ^id + insert &^id**<br/>Two-edit splice, one Undo`"]
  OPEN ==> Q1
  Q1 -->|Yes| PREV
  Q1 -->|Pick row| Q2
  Q2 -->|Yes| NAMED
  Q2 -->|No| Q3
  Q3 -->|Yes| PREV
  Q3 -->|No| STAMP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class OPEN focus
  class Q1,Q2,Q3 decision
  class PREV,NAMED,STAMP outcome
```
*Caption: Picking the immediately preceding ID-less task (or pressing `^` directly) inserts `&^` with zero clutter, picking a named task inserts `&^id`, and picking a non-adjacent ID-less task atomically stamps Bob's suggested `^id` onto the target and inserts `&^id` in one undoable edit.*

**Keystroke ergonomics in Bob Mac Capture:**
- **Linear chain (2 keys per link):** On line 2, type `.` (aliases `&`, opens picker with previous task selected) → press `Return` → inserts `&^`. (Typing `.` then `^` fast before the picker opens ALSO lands cleanly as `&^` with zero race condition, because `&^` parses as complete rather than partial — the same fast/slow invariant used by `- ^^`, `//`, and `!!`.)
- **Fast `..` escape preserved:** Fast `..` (< 350 ms) still produces one literal `.`; we do **not** overload `.` as a continuation key for `&^`.
- **Non-adjacent fan-in (5 keys total for 2 parents):** `. ↓ ↵ . ↵` auto-stamps `^write-backend-api` onto item 1, inserts `&^write-backend-api &^` onto item 3, and keeps `⌘Z` cleanly atomic per pick.
- **No blocking modal:** Unlike an ID-less *on-disk* task (which requires the "Add block ID — edits that note now" modal because it mutates a saved file immediately), an ID-less *draft* task lives only in the panel's text buffer, so stamping Bob's top SB-suggested `^id` directly into the draft is instant, transparent, and trivially undoable.

#### Editor Highlighting & Live Preview Polish

- **Editor spans (`CaptureEditorPalette.swift`):**
  - Keep existing sigil hues (`&` primary/indigo, `*` teal, `~`/`~~` mint) and paint a subtle capsule wash behind the complete local token (`&^`, `&^id`, `*^`, `~^`, etc.) — echoing `projectNoteWash` and `requirementWash` (`Color.indigo` / `Color.teal` / `Color.mint` at 0.13 alpha, 0.24 with Increase Contrast).
  - Unresolved or cyclic local refs get Bob's error diagnostic underline immediately while typing.
- **Live Preview (Mac Capture & CLI):**
  - Relationship rows reuse the existing `⛓ depends on · <title>` / `🧱 blocks · <title>` / `🪢 links to · <title>` presentation (`CaptureRelationshipPresentation.swift`) and add a crisp **`this draft`** capsule when Bob sets `in_draft: true` on `PrerequisiteJson` / `RelationUpdateJson`.
  - Auto-minted block IDs (`^design-schema`) appear right next to the locator in preview and in `task_blocks`, so Bryan sees the exact `^id`s that will land before hitting Return.
  - CLI human output appends a muted `(this draft)` tag beside local relationship lines.

---

### 4.3 Batch Planner Architecture, Bug Fixes & Performance

#### Two-Phase Local-Edge Planner

To support **both backward (`&^`, `&^id`) and forward (`&^later`, `*^later`, `*^` blocking an earlier `:id` task)** references cleanly without transient Pomodoro links or wrong freshness stamps, `plan_capture_batch_inner` (`src/native/capture/plan.rs`) adds a lightweight pre-pass and an optional Pass 2:

```mermaid
---
title: "How does capture stage backward and forward local edges?"
accTitle: "Two-phase local dependency batch planner"
accDescr: "A lexical pre-pass resolves local references and catches local cycles; Pass 1 creates items and wires backward edges; Pass 2 runs only for forward local edges, skipping false freshness stamps before atomic commit."
config:
  layout: dagre
  flowchart:
    rankSpacing: 24
    nodeSpacing: 24
    wrappingWidth: 280
---
flowchart TD
  PRE["`**Lexical Pre-Pass**<br/>Resolve &^ / &^id; flag cycles and forward blocks`"]
  P1["`**Pass 1 · Create & Backward**<br/>Mint referenced ^id; wire backward edges inline`"]
  Q_FWD{{"`**Any forward local edges?**`"}}
  P2["`**Pass 2 · Forward Edges**<br/>Wire forward edges; skip false freshness stamps`"]
  COMMIT["`**Atomic Batch Commit**<br/>Preimage-checked writes or full rollback`"]
  PRE --> P1 --> Q_FWD
  Q_FWD -->|No| COMMIT
  Q_FWD -.->|Yes| P2
  P2 -.-> COMMIT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class PRE,P1 focus
  class Q_FWD,P2 decision
  class COMMIT outcome
```
*Caption: A lexical pre-pass validates local references, detects local cycles, and flags referenced and forward-blocked items so Pass 1 wires backward edges inline and Pass 2 runs only for forward local edges before the existing atomic commit.*

1. **Lexical Pre-Pass (0 ms, zero I/O):**
   - Build `LocalTargetTable` over `parsed_items` (effective route, explicit `^id` / `:id`, eligibility).
   - Resolve every local `&`/`*`/`~`/`~~` ref to its target item index `j`; enforce all diagnostics (`local_ref_*`) and run local DFS cycle detection immediately.
   - Compute `locally_referenced: HashSet<usize>` (every item `j` referenced by any local edge) and `forward_blocked: HashSet<usize>` (every item `i` that has a forward `&` to an open later item OR is targeted by a later item's local `*`).
2. **Pass 1 (Existing sequential `plan_capture_item` loop, with two targeted hooks):**
   - Add `|| locally_referenced.contains(&item_idx)` to `needs_new_task_id` (`plan.rs:4906`) so every referenced ID-less task mints its deterministic `^id` at birth — **regardless of `dependencies.blocks_lines`** (because the prerequisite needs `^id` for the dependent's `DEPENDS ON` link!).
   - For items in `forward_blocked` with `CaptureKind::Pomodoro`, record their desired Next intent and defer Pomodoro linking to Pass 2 so no transient link is ever written and immediately consumed (producing clean `link_guard: not_linked` + promotion instead of a bogus empty-Pomodoro deletion warning).
   - Backward local refs (`j < i`) rewrite directly to concrete `(target_route, target_block_id)` using item `j`'s already-staged identity and flow through the **unchanged** `plan_new_task_dependencies` / `plan_blocked_task_writes` / `plan_relation_writes` code paths!
3. **Pass 2 (Only when forward local edges exist):**
   - Resolve each deferred forward `&`, `*`, `~`, `~~` edge against the now-staged notes using the existing `plan_existing_task_dependencies` / `plan_blocked_task_writes` / `plan_relation_writes` helpers.
   - Attach resulting `dependency_updates`, `relation_updates`, `blocks_line_updates`, `link_guard`, and refreshed `task_block_refs` / `preview_rows` back onto the owning `items[i].result` and `task_tracker`.
4. **Mandatory Freshness Bug Fix (`dependencies.rs:3129`):**
   - In `plan_existing_task_dependencies`, guard `stamp_fresh` with `if !planner.task_was_created(&dep_abs, dependent_block_id)`. This fixes both forward local `&`/`*` AND the pre-existing bug where item 2 blocking item 1 via `*note:id` wrongly stamped `[fresh:: today]` onto batch-born item 1.

#### Performance & Latency Budget Analysis (`decisions:capture-keystrokes-have-latency-budgets`)

| Capture Lane | Frozen Mac p95 Budget | Expected Delta | Architectural Guard |
| --- | ---: | ---: | --- |
| `capture-parse` | ≤ 25 ms (post-commit) | **< 0.1 ms** | Pure in-memory lexical scan + local DFS over `draft.items` (zero I/O) |
| `capture-rewrite` | ~17 ms baseline | **0 ms** | No new rewrite vault reads; existing `.` / `;` / `=` aliases unchanged |
| `capture-complete` (`&`/`*`/`~`) | ≤ 100 ms (85/77/97 ms) | **< 0.5 ms** | Reuse `discovered.used_block_ids` already built once by `discover()` — **zero extra file reads** for auto-stamp `^id` suggestions |
| `capture --dry-run` (settled preview) | ≤ 150 ms | **Fixes existing regression!** | (1) Purely local Ready chains skip `ensure_discovered()` and `DependencyGraph::build` completely (~15–20 ms, reading only target notes). (2) Mixed batches cache the base on-disk `DependencyGraph` once per `DependencyContext` and overlay only `planner.staged_snapshot()` notes (`1 × O(vault)` instead of `K × O(vault)`). |

Add a scaling guard test (mirroring `dependency_graph_counted` and `preview_context.rs`) asserting that a 5-item local Ready chain opens **0 unrelated vault notes** and a 5-item mixed vault+local chain builds the base vault graph at most **once**.

---

### 4.4 Additive Wire & Release-Train Compatibility

All JSON extensions are strictly additive (`decodeIfPresent` on Mac Capture):

1. **`bob capture-parse -f json` (`GRAMMAR_REVISION = 53`):**
   - On `dependencies[]` / `blocked_tasks[]` / `relations[]`: optional `"local": {"kind": "previous"} | {"kind": "block_id", "block_id": "..."}`, `"resolved_item": <usize>`, `"resolved_text": "<title>"`.
   - New span kind `"local_ref"` covering `^` or `^<id>` (sigil retains `"dependency_sigil"` / `"blocked_task_sigil"` / `"relation_sigil"` so older Mac apps still highlight the sigil).
2. **`bob capture-complete -f json`:**
   - Draft candidates carry `"group": "in_draft"`, `"task_ref": "draft:<idx>"`, optional `"in_draft": {"item": <idx>, "relation": "previous" | "above" | "below"}`.
   - **Safe multi-edit gating across release trains:** Add an internal subprocess flag `--draft-edits` on `bob capture-complete` (following the `-O`/`--open-first` protocol pattern). When `--draft-edits` is passed, non-adjacent ID-less draft rows carry `"draft_edits": [{"start": ..., "end": ..., "replacement": " ^<id>"}, {"start": ..., "end": ..., "replacement": "&^<id>"}]` for atomic one-Undo splicing. Without `--draft-edits` (older Mac Capture), Bob still returns single-edit draft rows (`&^` for previous, `&^id` for already-named draft tasks) and omits multi-edit rows so an older Mac can never apply a half-splice.
   - Advertise `"action_continuation_keys": ["^"]` on `&`, `*`, `~`, `~~` pickers whenever a valid previous draft task exists and the filter is empty.
3. **`bob capture [--dry-run] -f json`:**
   - Optional `"in_draft": true` and `"draft_item": <usize>` on `PrerequisiteJson` and `RelationUpdateJson`.

---

## 5. Phased Implementation Roadmap

### Phase 1 (`bob-cli`): Grammar, Lexical Resolution & Bare Blank-Line `^id`
- Extend `src/native/capture_language/dependencies.rs` and `relations.rs` to scan `<sigil>^` and `<sigil>^<block-id>` (plus escapes and `&:id` / `&^note:id` teaching rewrites).
- Support bare trailing `^<block-id>` on ordinary `CaptureKind::Task` items in `item.rs` and `editor_parse.rs`.
- Add draft-wide `LocalTargetTable` resolution and local cycle detection in `editor_parse.rs` and `draft.rs`; bump `GRAMMAR_REVISION` to `53`.
- Ship exhaustive parser & diagnostic unit tests.

### Phase 2 (`bob-cli`): Two-Phase Batch Execution, Freshness Fix & Performance Guards
- Wire `LocalTargetTable` into `plan_capture_batch_inner` (`plan.rs`), adding `locally_referenced` minting, `forward_blocked` link deferral, inline backward resolution, and optional Pass 2 forward resolution.
- Guard `stamp_fresh` with `!planner.task_was_created(...)` in `dependencies.rs`.
- Implement the zero-vault-scan fast path for purely local Ready chains and cached base `DependencyGraph` overlay in `DependencyContext`, with scaling counter tests and `scripts/dev/bench_capture` A/B verification.
- Add `in_draft` / `draft_item` JSON fields and `(this draft)` CLI output formatting.

### Phase 3 (`bob-cli`): Draft-Aware `capture-complete`
- Prepend `in_draft` candidates in `dependency_candidates`, `blocked_task_candidates`, and `relation_candidates` using `discovered.used_block_ids` (zero extra file I/O).
- Add `--draft-edits` multi-edit splice payload and `"action_continuation_keys": ["^"]`.
- Add cycle-detection and already-added flags over the draft graph inside completion.

### Phase 4 (`bob-mac-capture`): Picker, Editor Polish & Preview Cards
- Decode `in_draft` group (pinned first in `DependencyPickerIndex`), `↑ previous` / `↓ below` badges, `^` continuation key in `CaptureKeyCommandRouter`, and atomic multi-edit splice (single `UndoManager` group) when accepting ID-less non-adjacent draft rows.
- Add `local_ref` soft chip wash in `CaptureEditorPalette.swift` and `this draft` capsule in `CaptureRelationshipPresentation.swift`.
- Gate on macOS CI (`scripts/dev/macos-ci-check`) and render fixture tests.

### Phase 5 (Recommended Fast Follow-Up): Project-Note Capture Parity
- Extend `&`, `*`, `~`, `~~` (both vault `&note:id` and local `&^` / `&^<id>`) to `CaptureKind::ProjectNote` `## Tasks` rows so project creation shares the exact same dependency syntax and picker UX.

---

## 6. Open Questions to Confirm With Bryan Before Planning

1. **Relationship scope in Phase 1:** Ship unified `&^` / `*^` / `~^` / `~~^` together (recommended — shared scanner & picker), or restrict Phase 1 to `&^` + `*^` and defer `~^` / `~~^`?
2. **Bare trailing `^<id>` on blank-line tasks:** Confirm allowing `Design schema ^schema` on unrouted / `@@route` blank-line tasks (symmetric with `@route` lists), vs requiring `@route^schema` on blank-line items.
3. **Project-note capture (`@route^id@`) timing:** Keep as Phase 5 follow-up (recommended to keep initial epic tight), or include intra-project `## Tasks` bullet dependencies in the same epic?
4. **Picker auto-stamp vs. manual IDs for non-adjacent ID-less draft tasks:** Confirm that picking a non-adjacent ID-less draft task in Mac Capture should silently stamp Bob's top SB-suggested `^id` into the draft in one undoable edit (recommended for speed & zero modal friction), rather than opening an ID-confirmation prompt.
