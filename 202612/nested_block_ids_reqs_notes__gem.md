# Nested Block IDs for Task Requirements and Note Bullets

**Bead:** `bob-cli-18w` · **Bob Task:** `bob.md#^nested-block-ids`  
**Date:** 2026-12-27 · **Author:** Researcher `gem`  
**Repos Audited:** `bob-cli`, `bob-plugins`, `bob-mac-capture`, Bryan's vault (read-only via `bob query`)

---

## 1. Executive Summary & Verdict

**Verdict: Build the capability — reject the `@foo` / task-local mechanism.**

Bryan's goals are spot-on: requirements and nested note bullets should be first-class linkable targets that preserve their block ID and keep incoming links alive as they promote into tasks or demote back into requirements. However, the proposal's core technical premise — that Obsidian's native `^foo` cannot be used on nested bullets because it might override the parent task's `^id` — **is false**, and inventing a task-local `@foo` syntax would undermine both goals rather than advance them.

Three findings reverse the problem framing:

1. **Native trailing `^id` is already safe in Obsidian and ~70% built in Bob.** In Obsidian's `metadataCache`, every list item has its own `ListItemCache` entry and its own `blocks[id]` entry; a trailing `^child` on a nested requirement or note bullet never overrides the parent task's `^parent`. Inside `bob-cli` and `bob-plugins`, native trailing `^anchor` on requirements and nested notes is already parsed, preserved across `Ctrl+]` and `Ctrl+Shift+]`, suggested and renamed with vault-wide link updates by `Ctrl+6`, reused on `Ctrl+Shift+T` Carry / `bob task split`, and relocated with link repair on `bob task move` and `bob task archive`.
2. **Task-local `@foo` syntax is harmful on every axis.** It breaks vanilla Obsidian navigation, hover previews, embeds, backlinks, mobile, and file-rename updates; collides severely with Bob's `@route` capture sigil (`decisions:capture-sigils-say-where-what-how`), SASE `@machine` blocks, `@name` highlight sections, and prose (`@alice`, `@dataclass`); and *forces* collision renames plus vault-wide link-format rewrites (`[[note#^parent@foo]]` ↔ `[[note#^foo-2]]`) on every promote/demote — including read-only `done/` archives. Native note-scoped `^foo` achieves **zero vault link rewrites** on same-note promote/demote.
3. **Why nested `^id` feels unsupported today is a concrete set of eight gaps — led by the missing inverse of Carry.** There is currently **no identity-preserving Demote / Uncarry** operation (`bob task merge` deliberately strips `^id` and leaves a cancelled tombstone); `task_split` has a cross-note collision bug (Rust + JS twin); recurring spawn duplicates nested-note `^id`s; `capture_language` either blocks or fails to validate nested `^id`s; `((`/`^^` pickers ignore requirements; and `bob-ledger-tools` renders no visual link marks for requirement links.

Read-only vault queries (`bob query`) confirm **0 requirement lines and 0 nested non-task bullets** currently carry a trailing `^id` in Bryan's vault — meaning we have **zero migration debt** and can establish clean invariants from day one.

**Recommended solution at a glance:** Standardize on **Obsidian's native trailing `^id`** everywhere, fix the latent collision/spawn bugs, add **parent-prefixed collision suggestions** (`^export-docs` before `^docs-2`), ship a clean **Demote / Uncarry** inverse to Carry/Split (distinct from tombstone `bob task merge`), extend **Capture** and **`((`/`^^` pickers** to support nested `^id`s with duplicate guards, and add **Requirement Link Marks** (`◇` / `◆` / `⊘` / `→` in owner ink) in `bob-ledger-tools` so links morph smoothly between `◇` and `◯` as items promote and demote.

---

## 2. Premise Audit: What Obsidian, `bob-cli`, and `bob-plugins` Already Do

### 2.1 Obsidian's Actual Block ID Behavior on Nested List Items

Obsidian parses every list item — regardless of indentation depth — into an individual `ListItemCache` object (`position`, `parent`, `task`, `id`) and indexes its trailing `^id` individually inside `CachedMetadata.blocks[id]`.

```markdown
- [ ] #task Ship CSV export [created:: 2026-12-27] ^csv-export
	- [ ] Preserve CRLF line endings [created_at:: 2026-12-27T10:15] ^crlf
	- [ ] Cover every flag in docs ^export-docs
	- NOTES:
		- Benchmark on 100k rows ^csv-bench
```

In Obsidian's `metadataCache` for the block above:

- `blocks["csv-export"]` points strictly to line 1 (`- [ ] #task Ship CSV export ... ^csv-export`).
- `blocks["crlf"]` points strictly to line 2 (`\t- [ ] Preserve CRLF ... ^crlf`).
- `blocks["export-docs"]` points strictly to line 3.
- `blocks["csv-bench"]` points strictly to line 5.
- Clicking `[[note#^crlf]]` highlights and scrolls to line 2; clicking `[[note#^csv-export]]` highlights line 1 (and embeds its list subtree). **A child bullet's trailing `^id` never overrides, shadows, or interferes with its parent task's `^id`.**

> **Where the "override" intuition comes from:** In Obsidian, a *standalone* `^id` placed on its own line *after a blank line* attaches to the preceding whole list or multi-line paragraph block. Placing `^id` inline at the end of a single list-item line (separated by a space) scopes it strictly to that one list item. Bob already forbids blank lines inside task blocks (`docs/task-anatomy.md`, `decisions:task-block-anatomy`), so standalone block IDs never arise inside task blocks.

### 2.2 Inventory of What Already Works vs. What Is Missing or Buggy

Auditing `bob-cli`, `bob-plugins`, and `bob-mac-capture` reveals that native trailing `^anchor` on requirements and nested notes is already deeply wired into Bob's contracts — with specific gaps that make the feature feel incomplete:

| Area | Current Behavior with Native Trailing `^id` | Status & Evidence |
| :--- | :--- | :--- |
| **Req parsing & identity** | `ReqNode.anchor` parses trailing `^id`; `clean_req_text()` peels it; `semantic_text()` and `req_row_key()` ignore it. Parent task `block_id` is scanned per line and unaffected. | **Works** (`bob-cli`: `src/native/task_reqs.rs:212,343-351`, `src/native/note_tasks.rs:292-335`, `docs/task-requirements.md:81-87`) |
| **Birth-minute placement** | `[created_at:: YYYY-MM-DDTHH:MM]` is placed strictly *before* trailing `^id` (canonical order: body → fields → `^id`). | **Works** (`bob-cli`: `src/native/req_instants.rs:165,558`, `docs/task-instants.md`, `decisions:requirements-carry-their-birth-minute`) |
| **Note ↔ Req toggle (`Ctrl+]`)** | Preserves trailing `^id` in both directions, including when lifting a note out of `NOTES:` or filing a depth-1 req into `NOTES:`. | **Works** (`bob-cli`: `src/native/task_block_layout/writers.rs:455-525`) |
| **Bullet ↔ `#task` toggle (`Ctrl+Shift+]`)** | `demoteObsidianTaskLine` / `promoteLineToObsidianTask` preserves trailing `^id` on top-level lines; refuses req lines. | **Works** (`bob-plugins`: `plugins/task-status-cycler/src/030-task-toggles.js`) |
| **Assign & rename `^id` (`Ctrl+6`)** | `findContentBlockRange` treats every list item as a single-line block; `Ctrl+6` on a req or nested note suggests a collision-aware slug, appends ` ^id`, and renames + updates all vault links on a second `Ctrl+6`. | **Works** (`bob-plugins`: `plugins/block-id-prompt/src/030-tasks-and-dependencies.js:801-806`, `015-prompt-block-id-naming.js:76-89`, `133-plugin-block-id-naming-api.js`) |
| **Promote / Carry (`Ctrl+Shift+T`, `bob task split`)** | Reuses a req's or note bullet's trailing `^id` as the promoted task's block ID, leaves `- [>] [[#^id\|Alias]]` (preserving `[created_at::]`), and repairs cross-note vault links via `MovedBlockTargets`. Tested in vectors `SP9`, `SP38`, `SP57`, `SP65`, `SP66`, `SP76`. | **Works same-note; BUG cross-note** (blindly reuses `anchor` without checking `used_dest.contains(anchor)` and skips `rename_fragments` on descendant anchors: `src/native/task_split/plan.rs:332-345,484-518` & JS twin `plugins/bob-navigation-hotkeys/src/257-task-split-apply.js:505-518`) |
| **Project promotion** | Direct-child reqs seeded into `## Tasks` keep their trailing `^anchor`. | **Works** (`bob-plugins`: `plugins/bob-navigation-hotkeys/src/111-project-seed-reqs.js:61-86`) |
| **Move & Archive (`bob task move`, `collect_done`)** | Collects all descendant `^id`s in a task block, renames destination collisions via `rename_fragments`, and repairs links vault-wide. | **Works** (`bob-cli`: `src/native/task_move/transplant.rs:120-185`, `src/native/collect_done/transform.rs:451-505`) |
| **Sync block merge** | Aligns every list item node by its own `block_id`. | **Works** (`bob-cli`: `src/native/vault_block_merge/outline.rs`, `decisions:sync-merges-task-blocks`) |
| **Pomodoro & lane guards** | Linking a req `^id` into a Pomodoro or pressing `Ctrl+Shift+Enter` on a req refuses cleanly (`req_link` / `BLOCK_ID_REQ_LANE_COPY`). | **Works** (`bob-cli`: `src/native/task_reqs.rs:73-89`, `src/native/capture/pomodoro_link.rs:313-336`; `bob-plugins`: `plugins/block-id-prompt/src/167-req-line-guard.js`) |
| **Recurring task spawn** | `reset_req_branch` strips `^id` on copied `ReqNode` lines — **but misses nested note bullets inside a copied req branch**, duplicating their `^id`s in the same note. | **BUG** (`bob-cli`: `src/native/task_recur/spawn.rs:1350-1391`) |
| **Demote / Uncarry task → req** | **Does not exist.** `bob task merge` strips `^id` and leaves a cancelled tombstone `S` (`MG3`); incoming links remain pointed at the dead tombstone. No in-place subtask ↔ req toggle exists either. | **Missing (Primary Goal 1 & 2 gap)** (`bob-cli`: `src/native/task_merge/payload.rs:1278-1324`, `docs/task-merge.md`) |
| **Capture syntax (`bob capture`)** | `@route` lists & project-note captures reject trailing `^id` on nested bullets (`misplaced_project_task_id`); normal task captures pass sub-bullet `^id` through unvalidated with no duplicate check, span highlight, or draft-ref support. | **Missing / Inconsistent** (`bob-cli`: `src/native/capture_language/item.rs:2018-2055`, `editor_parse.rs:6363`, `project_tasks.rs`) |
| **Link pickers (`((` and `^^`)** | Only index `#task` lines; requirements and nested notes cannot be searched, linked, or named inline from pickers. | **Missing** (`bob-plugins`: `plugins/block-id-prompt/src/036-task-wikilink-index.js`) |
| **Visual link marks** | `[[note#^req-id]]` renders as a plain unmarked link (`bob-ledger-tools` filters strictly on `#task` lines). | **Missing** (`bob-plugins`: `plugins/bob-ledger-tools/src/284a-plugin-task-link-marks-resolve.js:235-260`, `docs/task-link-marks.md`) |
| **Duplicate `^id` lint** | No vault-wide or tidy check warns if a req/note `^id` collides with another `^id` in the same note. | **Missing** (`bob-cli`: `task_tidy` / `freshness`) |

---

## 3. Critique of the Original Proposal & Syntax Trade-Off Analysis

### 3.1 Is This a Good Idea Overall?

**Split verdict:**

- **Yes — the underlying workflow is genuinely valuable.** Requirements often start as light child bullets under a parent task, accumulate references from design notes, meeting notes, or sibling tasks, grow into full tasks via Carry (`Ctrl+Shift+T`), and sometimes shrink back into requirements when scope narrows. Making nested bullets first-class linkable targets that survive promotion and demotion closes a real friction gap in Bob's task lifecycle.
- **No — introducing task-local `@foo` syntax (and a second "local block ID" namespace) is an architectural trap.** It solves a problem that does not exist in Obsidian (parent-ID override) while breaking Obsidian's native linking engine, colliding with Bob's own grammar, and making Goal 2 (*consistent links across promote/demote*) dramatically harder and more fragile.

### 3.2 Syntax Trade-Off Matrix

| Candidate Syntax | Example on Bullet | Link Form | Obsidian Native? | Grammar / Prose Collisions | Promote / Demote Link Cost | Verdict |
| :--- | :--- | :--- | :---: | :--- | :--- | :--- |
| **Native `^id` (note-scoped)** | `- [ ] Preserve CRLF ^crlf` | `[[bob#^crlf]]` | **Yes** (click, hover, embed, backlinks, mobile, rename) | **None** (already Bob & Obsidian standard) | **0 rewrites** same-note; existing `MovedBlockTargets` cross-note | **Recommended** |
| **Native `^parent-slug` (naming convention only)** | `- [ ] Docs ^export-docs` | `[[bob#^export-docs]]` | **Yes** (100% standard `^id`) | **None** | **0 rewrites** same-note; auto-suggested only on collision | **Recommended as collision suggestion** |
| **Task-local `@foo`** | `- [ ] Preserve CRLF @crlf` | `[[bob#^parent@crlf]]` or custom | **No** (broken link in vanilla Obsidian, mobile, backlinks, embeds) | **Severe:** capture `@route`, `@bob+id`, `@parent^id@`, `@@route`, `sase @apollo`, Highlights `@section`, prose (`@alice`, `@dataclass`, `@org/pkg`) | **High:** format rewrite + collision rename on *every* promote and demote; breaks `done/` archives | **Reject** |
| **Double caret `^^foo`** | `- [ ] Preserve CRLF ^^crlf` | `[[bob#^^crlf]]` | **No** (invalid Obsidian block ID) | Collides with `block-id-prompt` `^^` trigger | **High:** rewrite on every promote/demote | **Reject** |
| **Qualified caret `^parent/foo` or `^parent.foo`** | `- [ ] Preserve CRLF ^csv/crlf` | `[[bob#^csv/crlf]]` | **No** (Obsidian only allows `[A-Za-z0-9-]+` in `^id`) | Breaks `metadataCache` block indexing | **High:** rewrite on every promote/demote | **Reject** |
| **Inline field `[local_id:: foo]`** | `- [ ] Preserve CRLF [local_id:: crlf]` | Custom query / plugin only | **No** | Noisy on narrow lines; invites Dataview confusion with `[id::]` (`bob-cli` task dep IDs) | **High:** custom link syntax + rewrites | **Reject** |
| **Other sigils (`#foo`, `:foo`, `$foo`, `~foo`, `&foo`, `*foo`)** | `- [ ] Preserve CRLF ~crlf` | Custom only | **No** | Collides with Obsidian tags (`#`), Markdown/emoji (`:`), LaTeX/shell (`$`), capture directives (`~`/`*`), task deps (`&`) | **High:** breaks Obsidian + rewrites | **Reject** |

### 3.3 Why Task-Local Scoping Hurts Goal 1 & Goal 2

Even if `@foo` had zero syntax collisions, **task-local scope** is directly hostile to Goal 1 (*keep the same block ID across promote/demote*) and Goal 2 (*maintain consistent links*):

1. **Forced rewrites on every transition.** If task `^csv` has local `@docs` and task `^json` also has local `@docs`, links *must* qualify the parent (`[[bob#^csv@docs]]`) while the bullet is a requirement, and *must* rewrite across the entire vault to `[[bob#^docs]]` (or `[[bob#^docs-2]]` on collision!) when promoted — then rewrite *again* when demoted.
2. **Archive immutability conflicts.** Daily notes, meeting notes, and archived `done/` files regularly link to tasks. Under native `^id`, promoting or demoting inside the same note touches **zero** external files — links in archived daily notes remain valid automatically. Under `@id`, either external historical notes must be mutated on every promote/demote, or old links break.
3. **Violates Bob's "honest Markdown with plugins off" contract.** Bob's design across `docs/task-anatomy.md`, `docs/task-requirements.md`, and `docs/task-link-marks.md` insists that files remain readable and navigable in plain Obsidian (including Obsidian Mobile, where Bob's desktop plugins do not run). Native `^id` keeps every link clickable in plain Obsidian with zero plugins enabled.

```mermaid
---
title: "Native ^id vs task-local @id across promote and demote"
accTitle: "Identity lifecycle comparing native caret block IDs with task-local at-sign IDs"
accDescr: "Two side-by-side flows compare native caret block IDs, which require zero same-note link rewrites on promote or demote, against task-local at-sign IDs, which break Obsidian and force vault-wide rewrites on every transition."
config:
  layout: dagre
  flowchart:
    rankSpacing: 22
    nodeSpacing: 16
    wrappingWidth: 210
---
flowchart LR
  subgraph NATIVE["Recommended: Native ^id"]
    direction TB
    N_REQ["`**Req or Note Bullet**<br/>Preserve CRLF ^crlf`"]
    N_TASK["`**Promoted Task**<br/>#task ... ^crlf`"]
    N_LINK["`**Incoming Links**<br/>[[bob#^crlf]]<br/>0 same-note rewrites`"]
    N_REQ ==>|"Promote (reuse ^crlf)"| N_TASK
    N_TASK -.->|"Proposed: Demote"| N_REQ
    N_TASK -->|"Cross-note: MovedBlockTargets"| N_LINK
  end
  subgraph LOCAL["Rejected: Task-local @id"]
    direction TB
    L_REQ["`**Req or Note Bullet**<br/>Preserve CRLF @crlf<br/>Invisible to Obsidian`"]
    L_TASK["`**Promoted Task**<br/>#task ... ^crlf-2<br/>Must mint or rename`"]
    L_LINK["`**Incoming Links**<br/>^p@crlf to ^crlf-2<br/>Rewrite all vault links`"]
    L_REQ -->|"Promote (escape scope)"| L_TASK
    L_TASK -->|"Demote (re-enter scope)"| L_REQ
    L_TASK -->|"Breaks archives & Obsidian"| L_LINK
  end
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class N_REQ,N_TASK outcome
  class N_LINK focus
  class L_REQ,L_TASK,L_LINK risk
  style NATIVE fill:none,stroke:#2E7D4F
  style LOCAL fill:none,stroke:#C0392B
```

*Figure 1: Native `^id` keeps links unchanged across same-note promote and demote and reuses `MovedBlockTargets` cross-note, whereas task-local `@id` breaks vanilla Obsidian and forces link rewrites and collision renames on every transition.* *(Verified with `mmdc 12.0.0`: 529 × 1036 px, 86.2% fit.)*

---

## 4. Explicit Adjustments to the Requirements

Per Bryan's request to call out any justified requirement adjustments clearly:

| # | Original Brief Requirement | Recommended Adjustment | Why This Change Is Justified |
| :-: | :--- | :--- | :--- |
| **1** | Invent a task-local syntax (e.g., `@foo`) to avoid overriding the parent task's `^id`. | **Use Obsidian's native trailing `^id`** on reqs and nested note bullets; introduce no new sigil. | Trailing `^id` on a nested list item never overrides the parent task's `^id` in Obsidian or Bob, preserves full native Obsidian support, avoids `@` capture/prose collisions, and leverages ~70% existing Bob infrastructure. |
| **2** | Scope child IDs locally to their owning task and resolve duplicates upon promotion. | **Keep note-wide uniqueness** (Obsidian's invariant), paired with **parent-prefixed collision suggestions** (`^parent-slug` before `^slug-2`) when naming nested bullets. | Eliminates duplicate-resolution rewrites on same-note promote/demote, keeps `[[note#^id]]` valid in archives and mobile, and still gives readable, task-contextual IDs when two tasks in the same note share a generic label like "Docs". |
| **3** | Add a glossary memory strand for `"local block ID"` meaning an ID local to a single task. | **Drop the task-local `"local block ID"` concept.** Instead, add a **`Block ID` (or `Nested Block ID`)** glossary strand documenting Bob's single note-scoped `^id` across tasks, reqs, and note bullets (and explicitly explaining why task-local IDs are not used). | Glossary strands define real terms used across Bob's codebase and docs. Codifying a "local block ID" term when IDs are note-scoped would create permanent terminology confusion with same-note `[[#^id]]` links and Obsidian's note-wide namespace. |
| **4** | Implicitly combine demoting a task to a req with existing merge/carry workflows. | **Add a dedicated Demote / Uncarry operation** as the clean inverse of Carry/Split, **separate from `bob task merge`**. | `bob task merge` deliberately keeps a cancelled tombstone `S` carrying `^id` for audit/Pomodoro provenance (`MG3`). Demote / Uncarry transfers `^id` cleanly onto the req only when the task is open and free of work history / subtasks — giving both safe provenance and true round-trip identity. |
| **5** | Maintain consistent links (mechanism left open). | **Add Requirement Link Marks** (`◇` / `◆` / `⊘` / `→` in owner ink) in `bob-ledger-tools` plus **opt-in req scope in `((`/`^^` pickers**. | Maintaining consistent links is only half the UX; seeing `[[bob#^crlf]]` smoothly change its mark from `◇` to `◯` on promotion and back to `◇` on demotion makes link consistency immediately legible and beautiful. |
| **6** | Scope limited to adding nested block IDs. | **Fix two pre-existing duplicate-ID bugs first:** cross-note `task_split` collision + descendant rename (Rust + JS twin) and `task_recur/spawn.rs` nested-note anchor stripping. | Today's vault has 0 nested `^id`s, so those bugs have stayed latent. Once Bryan starts putting `^id`s on reqs and nested notes, both bugs would immediately corrupt notes with duplicate `^id`s. |

---

## 5. Complete Recommended Design

### 5.1 Identity, Canonical Line Anatomy, and Smart Naming

**Canonical line grammar.** No new syntax is introduced. Every task, requirement, and nested note bullet uses Obsidian's standard `[A-Za-z0-9-]+` trailing `^id` as the final token on its line:

```markdown
- [ ] #task Ship CSV export [created:: 2026-12-27] ^csv-export
	- [ ] Preserve CRLF line endings [created_at:: 2026-12-27T10:15] ^crlf
	- [ ] Cover every flag in docs [created_at:: 2026-12-27T10:16] ^csv-export-docs
	- NOTES:
		- Benchmark on 100k rows ^csv-bench
```

Ordering invariants (already enforced by `req_instants.rs` and `task_block_layout`):

1. Inline Dataview fields (`[created_at:: …]`, `[id:: …]`, `[dependsOn:: …]`) always precede trailing `^id`.
2. `^id` is **always optional** on requirements and nested note bullets — never auto-minted during capture or `Ctrl+]` unless the user explicitly writes one, presses `Ctrl+6`, or picks the bullet in a link picker (`((` / `^^`). Keeping unlinked bullets visually clean preserves Bob's lightweight Markdown ergonomics.
3. **Note-wide uniqueness invariant:** No two non-code lines in the same note may share a `^id` (case-insensitively, matching Obsidian's `blocks[id.toLowerCase()]` lookup in `284a-plugin-task-link-marks-resolve.js:116`).

**Collision-aware parent-prefixed naming suggestions (Intuitive UX).** Today, `suggestPromptBlockId` (`plugins/block-id-prompt/src/015-prompt-block-id-naming.js:76-89`) and `mint_block_id` (`bob-cli`) derive a slug strictly from the bullet's own words and append `-2`, `-3` on collision. For a req or nested note bullet under a parent task whose block ID is `^csv-export`:

1. Try the bullet's own clean slug first (e.g., `^crlf`). If free in the note, suggest `^crlf` — concise and natural, especially if the req is later promoted into a standalone task.
2. If the bare slug collides in the note (e.g., `^docs` is already taken by another task), **try `<parent-slug>-<bullet-slug>`** (e.g., `^csv-export-docs`, capped to Bob's normal slug length) before falling back to `^docs-2`. Note that `docs/task-requirements.md:53` and split vector `SP38` already organically use `^export-docs` as their canonical example!
3. Pressing `Ctrl+6` on a req or nested note that already has a `^id` keeps working exactly as today: it renames the `^id` and updates every vault link pointing to it.

### 5.2 Goal 1: Symmetric Promote ↔ Demote Lifecycle

True symmetry requires making every promote path collision-safe *and* introducing its clean inverse.

#### A. Promote Paths (Mostly Built — Fix Two Latent Bugs)

| Gesture / Command | What It Does | Identity & Link Behavior | Required Work |
| :--- | :--- | :--- | :--- |
| **Carry req (`Ctrl+Shift+T` / `bob task split`)** | Turns an open req (any depth) into a `#task`, leaving `- [>] [[#^id\|Alias]] [created_at:: M]`. | Reuses req's `^id` verbatim; 0 link rewrites same-note; `MovedBlockTargets` repairs vault links cross-note. | **Fix Bug 1:** Check `used.contains(anchor)` on cross-note split (mint collision-free ID via `rename_fragments` if taken in destination, and record `(source_path, old_id) -> (dest_path, new_id)` in `moved_targets`!). Also run `rename_fragments` over relocated **descendant** `^id`s in `candidate.child_lines` in both Rust (`src/native/task_split/plan.rs:332-345,484-518`) and JS twin (`257-task-split-apply.js:505-518`). |
| **Split nested note bullet (`Ctrl+Shift+T` / `bob task split`)** | Turns a nested note bullet into a `#task`, leaving `- [[#^id\|Alias]]`. | Reuses bullet's `^id` verbatim. | Covered by Bug 1 fix above. |
| **Note ↔ Req toggle (`Ctrl+]`)** | Toggles between `- Note ^id` and `- [ ] Req ^id` (filing/lifting across `NOTES:` at depth 1). | Preserves `^id` in place; 0 link rewrites. | Already works; add explicit regression tests with `^id` on depth-1, depth-2, and `NOTES:` scoop paths. |
| **Subtask ↔ Req (in-place)** | **New (optional polish):** Toggle an eligible nested `#task` child directly into a req (and vice versa) under its current parent task without moving lines. | Preserves `^id` in place; 0 link rewrites. | Allow `bob task demote --in-place` (or `Ctrl+]` when cursor is on an eligible nested `#task` with no subtasks/Pomodoros/dependents), stripping `#task`, `[created::]`, `[id::]` and adding `[created_at::]` if witnessed. |
| **Project promotion (`bob project promote`)** | Turns direct-child reqs into `## Tasks` rows in the new project note. | Preserves `^id` on each seeded task. | Verify cross-note `MovedBlockTargets` link repair covers seeded req `^id`s moving from the parent note into the new project note! |

#### B. Demote / Uncarry Paths (New — Clean Inverse of Carry/Split)

Today's only task-to-req operation is `bob task merge`, whose contract (`docs/task-merge.md` §1-2, `MG3`, `src/native/task_merge/payload.rs:1278-1324`) deliberately preserves source task `S` as a cancelled tombstone `- [-] #task … ^id` with `[merged into …]` and strips `^id` from the copied requirement. **That contract is right for merging two real tasks with history**, and should **not** be weakened — because if `S` has closed Pomodoros, agent runs, or completed work, historical links in Work Logs and daily notes *must* keep pointing to `S`'s audit record.

Instead, introduce **`bob task demote`** (with an automatic **Uncarry** fast path) as the dedicated inverse of Carry/Split:

```mermaid
---
title: "Demote to requirement vs retire via task merge?"
accTitle: "Routing decision between task demotion and task merge"
accDescr: "A decision tree routes a clean open task without Pomodoro history or subtasks into an identity-preserving uncarry or demote operation, and routes heavier tasks to tombstone task merge."
config:
  layout: dagre
  flowchart:
    rankSpacing: 16
    nodeSpacing: 14
    wrappingWidth: 230
---
flowchart TD
  Q1{{"`**Task open, no logs/subtasks?**`"}}
  Q2{{"`**Open tasks depend on it?**`"}}
  Q3{{"`**Parent holds carry stub?**`"}}
  MERGE["`**bob task merge**<br/>Copy req without ^id;<br/>keep cancelled tombstone`"]
  REPOINT["`**Prompt: repoint deps?**<br/>Move depends-on to parent<br/>or retire via merge`"]
  UNCARRY["`**Proposed: Uncarry**<br/>Replace carry stub;<br/>transfer ^id to req`"]
  DEMOTE["`**Proposed: Demote**<br/>Fold into parent reqs;<br/>transfer ^id to req`"]
  Q1 -->|No| MERGE
  Q1 -->|Yes| Q2
  Q2 -->|Yes| REPOINT
  Q2 -->|No| Q3
  REPOINT -.->|"Repoint"| Q3
  REPOINT -->|"Keep history"| MERGE
  Q3 -.->|"Yes"| UNCARRY
  Q3 -.->|"No"| DEMOTE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef proposed stroke-dasharray:5 3
  class Q1,Q2,Q3 decision
  class MERGE focus
  class REPOINT decision
  class REPOINT proposed
  class UNCARRY,DEMOTE outcome
  class UNCARRY proposed
  class DEMOTE proposed
```

*Figure 2: Clean open tasks without Pomodoro history or subtasks fold directly into a requirement transferring `^id` (collapsing any `[>]` carry stub on Uncarry), while closed tasks or tasks carrying work history or subtasks retire through `bob task merge` as a cancelled tombstone.* *(Verified with `mmdc 12.0.0`: 639 × 726 px, 100.0% fit.)*

**Exact eligibility & behavior of `bob task demote` / Uncarry:**

1. **Eligibility guards (refuse with actionable copy pointing to `bob task merge`):**
   - **Must be open** (`[ ]`, `[*]`, `[/]`, `[?]`) — never demote a done `[x]` or cancelled `[-]` task.
   - **No subtasks** (nested `#task` children) — requirements cannot own `#task` children (`decisions:task-reqs-are-met-with-their-task`).
   - **No Pomodoro / work-log links** referencing `S` (neither open scheduled Pomodoros nor closed `Work Log` entries; prevents silently erasing planned or tracked time, consistent with `req_link` refusal). If a planned open Pomodoro links `S`, refuse with: *"Task is linked to a Pomodoro — unlink it first or use Merge"*.
   - **No recurring `[repeat::]` rule, SASE block, or Gmail wire** — requirements never carry these (`docs/task-requirements.md` §2).
   - **No ancestor cycle** — destination parent `P` cannot be `S` itself or a descendant of `S`.
   - **Open dependents (`[dependsOn:: ...]` pointing to `S`):** Because requirements cannot carry `[id::]` dependency IDs (`decisions:task-deps-are-depends-on-links`), refuse by default unless `--repoint-deps` is passed (interactive plugin shows a 1-click prompt: **"Repoint N dependent(s) to `<Parent>`"** vs **"Use Merge instead"**), with cycle detection before repointing!
2. **Uncarry detection (zero-friction inverse of `Ctrl+Shift+T`):**
   - When invoking **Demote / Uncarry** on task `S` (`^id`), Bob scans the vault (or follows `S`'s own `LINKED FROM:` back-link to parent `P`) for an exact carry stub `- [>] [[...#^id|...]]` under an open task `P`.
   - **If exactly one open parent stub matches** (and no `--into` override is given): **Uncarry mode** triggers automatically! The stub `- [>] [[#^id|Alias]] [created_at:: M]` is replaced *in place* at its exact original depth and order with `- [ ] <S's title> [created_at:: M] ^id`, and `S`'s child reqs and `NOTES:` bullets fold neatly underneath it. The standalone task block `S` is removed cleanly.
   - **If no carry stub exists (or user passes `--into <target>` / picks a parent via modal):** **Demote mode** appends `- [ ] <S's title> [created_at:: M] ^id` into `P`'s requirements zone (scooping `P`'s loose notes into `NOTES:` if this is `P`'s first req, reusing `task_block_layout::writers`) and removes `S`.
3. **Metadata translation on Demote / Uncarry:**
   - **Block ID (`^id`):** Transferred intact onto the new req line. If cross-note and `P`'s note already uses `^id`, `rename_fragments` mints a collision-free ID (preferring `<parent-slug>-<id>` then `<id>-2`), and `MovedBlockTargets` rewrites all vault links. If same-note: **0 vault link rewrites!**
   - **Descendant `^id`s** (nested reqs and note bullets inside `S`): Transferred intact; `rename_fragments` + `MovedBlockTargets` handles any cross-note relocations and collisions automatically.
   - **Birth instant:** On Uncarry, keep the stub's existing `[created_at:: M]`. On Demote without a stub, translate `S`'s `[created_at:: M]` (if present) directly onto the req; drop date-only `[created:: YYYY-MM-DD]` (requirements only carry minute-resolution birth instants per `decisions:requirements-carry-their-birth-minute`).
   - **Task-only metadata dropped cleanly:** `#task`, `[id:: ...]`, `LINKED FROM:` back-link to `P` itself (and any other managed `LINKED FROM:` lines, since mentions are reconciled dynamically). If `S` has non-parent `LINKS:` entries (e.g., outgoing links to reference docs or sibling tasks), preserve them as child note bullets under the req so no authored context is lost.
   - **Authored notes:** `S`'s `NOTES:` drawer header is unwrapped and its child bullets attach directly as child note bullets under the new req (matching how `carry` wraps a req's child notes into `NOTES:` on promotion — exact structural round-trip!).
   - **Flagged status:** Preserve `[?]` or `[*]` flag status? Requirements support `[ ]` and flagged markers (`docs/task-requirements.md:760`), so preserve `[?]`/`[*]` or normalize `[/]` → `[ ]` cleanly.
4. **CLI & Plugin UX:**
   - **CLI:** `bob task demote <source> [--into <parent>] [--repoint-deps] [--dry-run] [--format json]` (plus `bob task uncarry <source>` alias that auto-targets the unique `[>]` carry stub and fails clearly if none exists).
   - **Obsidian plugin (`bob-navigation-hotkeys`):** Expose **"Bob: Demote task to requirement"** and **"Bob: Uncarry task back to requirement"** (defaulting to instant Uncarry when a unique `[>]` stub exists, otherwise opening the familiar target-task picker modal). Undoable via standard single-file Obsidian editor transaction on same-note operations, and atomic multi-file write with summary Notice (`◇ Uncarried “Preserve CRLF” → Ship CSV export · ^crlf kept`) cross-note.

### 5.3 Goal 2: Consistent Links & Visual Craft

#### A. End-to-End Link Stability Matrix

With native `^id` + the fixes and Demote/Uncarry engine above, incoming links `[[note#^id]]` behave predictably across every single operation in Bob:

| Operation | Same-Note Effect on `[[#^id]]` / `[[note#^id]]` | Cross-Note Effect on Vault Links | Link Target After Op |
| :--- | :--- | :--- | :--- |
| **Carry req → task (`Ctrl+Shift+T`)** | **0 rewrites** — link stays identical | `MovedBlockTargets` rewrites all vault links (+ `rename_fragments` if destination collides) | Living `#task` |
| **Uncarry / Demote task → req** | **0 rewrites** — link stays identical | `MovedBlockTargets` rewrites all vault links (+ `rename_fragments` if destination collides) | Living req |
| **Subtask ↔ Req (in-place)** | **0 rewrites** — link stays identical | N/A (same note) | Living req / subtask |
| **Note ↔ Req (`Ctrl+]`)** | **0 rewrites** — link stays identical | N/A (same note) | Living note / req |
| **Rename `^id` (`Ctrl+6`)** | Rewrites all vault links to new `^id` (existing) | Rewrites all vault links to new `^id` (existing) | Same line, new `^id` |
| **Move task (`bob task move`)** | N/A | Relocates all descendant `^id`s + `rename_fragments` + vault link repair (existing) | Moved req / note |
| **Archive done task (`collect_done`)** | N/A | Relocates all descendant `^id`s + `rename_fragments` + vault link repair (existing) | Archived req / note |
| **Merge task (`bob task merge`)** | **0 rewrites** — link stays on cancelled tombstone `S` (`MG3`) | **0 rewrites** — link stays on cancelled tombstone `S` (`MG3`) | Cancelled tombstone `S` |
| **Recurring spawn (`task_recur`)** | **0 rewrites** — old occurrence keeps its `^id`s; new spawn strips `^id` on *both* reqs and nested notes (**Bug 2 fix**) | N/A | Original occurrence |

#### B. Making It Beautiful: Requirement Link Marks in `bob-ledger-tools`

Today, `bob-ledger-tools` (`284a-plugin-task-link-marks-resolve.js` + `docs/task-link-marks.md`) stamps a crisp status ring (`◯` open, `●` done, `⊘` cancelled, etc.) onto every link targeting a `#task` line, but returns `null` for any link whose target line lacks `#task`. Consequently, `[[bob#^crlf]]` looks like a plain, dead, or prose link — giving zero feedback about whether the requirement is pending, met, dropped, or carried.

**Design proposal — Requirement Link Marks (small, high-delight extension):**

1. **Resolver (`284a-plugin-task-link-marks-resolve.js`):** When `taskLinkMarkFromCache` / `taskLinkMarkLiveLookup` finds a list item at `blocks[id]` that has a checkbox (`item.task`) *without* `#task`, walk `listItems[item.parent]` up the cached parent chain (all already in memory — zero disk I/O!) to confirm an ancestor `#task` owns it. Compute the requirement's effective state using the exact same rules as `docs/task-requirements.md`:
   - Pending (`[ ]`, `[*]`, `[?]`) under open owner → **`req-pending`** → hollow diamond **`◇`** (owner-hued / muted ink)
   - Met (explicit `[x]` or inherited from a `[x]` done owner) → **`req-met`** → filled diamond **`◆`** (done green)
   - Dropped (`[-]`, or excluded under a dropped ancestor, or moot under a `[-]` cancelled owner) → **`req-dropped`** → slashed diamond **`⊘`** (cancelled gray, matching existing req styles)
   - Carried (`[>]`, or excluded under a carried ancestor) → **`req-carried`** → arrow **`→`** (carried accent)
2. **Reuse existing SVG masks!** `plugins/bob-ledger-tools/styles.css:9418-9442` *already* defines `--bob-req-glyph-pending`, `--bob-req-glyph-met`, `--bob-req-glyph-dropped`, and `--bob-req-glyph-carried`! Rendering them inline before requirement links guarantees 100% visual harmony with Bob's task-card requirement glyphs.
3. **Rich hover tooltip:** Show `<Req text>\nRequirement of “<Owner title>” · <State> · <note>` — so hovering `[[bob#^crlf]]` immediately answers *"what is this req, which task owns it, and is it met?"*.
4. **Visibly seamless promote/demote:** When Bryan carries `^crlf` into a task in the same note, every `[[bob#^crlf]]` link in Live Preview smoothly transitions its glyph from **`◇`** to **`◯`** in place — and when uncarried back, smoothly transitions **`◯`** back to **`◇`**.
5. **Nested non-task note bullets stay visually plain** (no status glyph, clean hover preview via native Obsidian) because plain notes carry no completion state; adding a fake icon would create clutter and contradict `docs/task-link-marks.md`'s *"truthful or neutral"* principle.

#### C. Picker Integration (`((` and `^^` in `block-id-prompt`)

Today, `036-task-wikilink-index.js` indexes only `#task` lines so that `((` stays fast and focused on actionable tasks. Flooding the default `((` list with hundreds of nested requirements would degrade task-linking ergonomics.

**Recommended UX:**

- Keep the default `((` / `^^` open-task picker clean and unchanged.
- Add a lightweight **scope toggle** alongside the existing `⌘X` (Closed) toggle: **`⌘R` (Include Reqs)** (and/or a dedicated trigger/command **"Insert link to requirement"**).
- Each requirement row in the picker displays: `◇ <Req text>` with secondary subtitle `in <Owner task title> · <note>` and its `^id` badge if already named.
- **Inline ID minting:** If Bryan selects a requirement that does **not** yet have a `^id`, `block-id-prompt` mints one on the spot using the parent-prefixed collision-aware naming rule (`^crlf` or `^csv-export-docs`), appends it to the target requirement line, and inserts `[[note#^id|Alias]]` — identical to how `((` already mints IDs for ID-less tasks!

#### D. Capture Grammar (`bob-cli` + `bob-mac-capture`)

Under `decisions:mac-capture-is-a-thin-client` and `decisions:capture-bullets-mirror-the-task-block`, capture grammar changes land in `bob-cli` first and flow to `bob-mac-capture` automatically via JSON semantic spans:

1. **Admit trailing `^id` on reqs and nested note bullets** in all three capture shapes:
   - Single-task capture with sub-bullets (`@bob^csv-export ...` / `@bob ...` with indented `- [ ] Req ^crlf` and `- Note ^bench`).
   - Multi-item `@route` lists (`src/native/capture_language/item.rs:2018-2055`, `editor_parse.rs:6363`) and project-note captures (`project_tasks.rs`), where trailing `^id` on indented req/note lines currently triggers `misplaced_project_task_id`. Narrow that error so it only fires when a `^id` is placed in the wrong position on a task header, **not** on a valid nested req or note bullet.
2. **Validate duplicates at parse/plan time:** Check every authored nested `^id` against:
   - Existing `block_ids_in_markdown` in the destination note, **and**
   - All other `^id`s minted or authored in the same capture draft (case-insensitive).
   - Emit a clear structured error (`duplicate_block_id`) in `bob capture --dry-run` / `capture-parse` before any file is mutated.
3. **Semantic spans & Mac Capture:** Emit the existing `block_id` span token for trailing `^id` on nested capture bullets in `bob capture-parse`. Because `bob-mac-capture` already styles `block_id` spans from `capture-parse`, syntax highlighting works in Mac Capture with **zero Swift grammar changes** (only verify additive decoding if any new diagnostic code is surfaced).
4. **Same-capture references (`decisions:same-capture-dependencies`):** Keep `&` dependency references strictly task-only (requirements cannot be task dependencies), while allowing plain wikilinks in the same draft to reference an authored nested `^id` cleanly (via `draft_refs.rs`) without false broken-link warnings.

#### E. Task Mentions (`LINKED FROM:`) & Duplicate-ID Lints

- **Keep `LINKED FROM:` task-only (`src/native/task_relations/mentions.rs:263-270`).** Do *not* roll links to `[[bob#^crlf]]` up into the parent task's `LINKED FROM:` section: rolling child links up would clutter parent tasks with indirect back-references and require rewriting parent drawers on every promote/demote. Instead, Obsidian's native Backlinks pane already surfaces links to every nested `^id`, and the moment a req is promoted to a `#task`, `bob` reconciliation automatically populates its own `LINKED FROM:` with every existing link to `^crlf`!
- **Add duplicate-`^id` validation to `bob freshness` / `bob task tidy`:** Flag any note containing two live lines (task, req, or note bullet) with the same case-insensitive `^id` as a lint diagnostic (`duplicate_block_id`) so a manual edit can never silently shadow a task's identity.

---

## 6. Glossary & Decision Record Recommendations

### 6.1 Disposition of the "Local Block ID" Glossary Strand

Because Bob uses **one unified note-scoped `^id` mechanism** across tasks, requirements, and nested note bullets — rather than a separate task-local ID namespace — adding a glossary strand named `"Local Block ID"` defined as *"an ID local to a single task"* would contradict the actual architecture and invite confusion with Obsidian's same-note wikilinks (`[[#^id]]`).

**Recommended glossary action (via `/sase_memory_write` during implementation):**

Add a canonical **`Block ID`** (aliases: `anchor`, `nested block ID`, `child block ID`) strand to `sase/memory/glossary/` (and update `glossary:task-requirement`, `glossary:note-bullet`, `glossary:task-link`, and `glossary:task-split` to link to it). Draft text:

> ### Block ID
>
> *aka anchor, nested block ID, child block ID*
>
> A trailing Obsidian block identifier (`^<slug>`, matching `[A-Za-z0-9-]+`) placed at the very end of a line — after any inline fields such as `[created_at:: …]` — that gives a single task, [[task-requirement|Task Requirement]], or [[note-bullet|Note Bullet]] a stable, linkable identity (`[[note#^slug]]` or same-note `[[#^slug]]`).
>
> **Scope is always note-wide, never task-local.** Obsidian indexes every list item's trailing `^slug` individually in `metadataCache.blocks`, so a child requirement's `^crlf` never overrides its owning task's `^csv-export`. Because scope is note-wide, promoting a requirement into a task ([[task-split|Carry]]) or demoting/uncarrying an eligible task back into a requirement within the same note preserves `^slug` verbatim with zero vault link rewrites; cross-note moves repair links via `MovedBlockTargets` (renaming only on destination collision). When naming a nested bullet whose bare slug already exists in the note, Bob suggests `<parent-id>-<slug>` before `<slug>-2` so IDs stay human-readable inside the note's flat namespace.

*(If Bryan still wants the phrase "local block ID" searchable in the glossary so future agents never reinvent `@foo`, mention it in one explicit contrast sentence inside `Block ID` — or in the decision record below — rather than making it a live Bob entity.)*

### 6.2 Governing Decisions & Proposed New Decision Record

This design aligns with and respects every governing decision in `sase/memory/decisions/`:

- `decisions:task-block-anatomy` — preserves the canonical task-block shape with zero blank lines and no custom sigils.
- `decisions:task-reqs-are-met-with-their-task` — requirements keep no independent lane, schedule, or Pomodoro links (`req_link` guard stays intact).
- `decisions:requirements-carry-their-birth-minute` — `[created_at:: YYYY-MM-DDTHH:MM]` remains strictly before trailing `^id` and survives Carry ↔ Uncarry round-trips.
- `decisions:capture-sigils-say-where-what-how` — preserves `@` strictly for WHERE (routes), avoiding capture grammar ambiguity.
- `decisions:capture-bullets-mirror-the-task-block` — trailing `^id` on captured reqs/notes mirrors the vault file shape directly.
- `decisions:task-deps-are-depends-on-links` — keeps `[id::]` / `[dependsOn::]` task-only and handles open dependents cleanly on Demote.
- `decisions:sync-merges-task-blocks` — works natively with `vault_block_merge/outline.rs`'s per-list-item `block_id` alignment.
- `decisions:mac-capture-is-a-thin-client` — `bob-cli` owns capture parsing/validation and emits semantic `block_id` spans for `bob-mac-capture`.

**Proposed new decision record:** `decisions:nested-bullets-use-native-block-ids` — recording why Bob chose Obsidian's native note-scoped `^id` (with parent-prefixed collision suggestions and a dedicated Demote/Uncarry inverse) over custom task-local `@foo` syntax, what it costs (note-wide uniqueness and cross-note collision renames), and what would reopen it.

---

## 7. Phased Implementation Roadmap & Risk Assessment

| Phase | Scope & Key Files | Repos | Effort | Risk |
| :--- | :--- | :--- | :---: | :---: |
| **Phase 1: Bugfixes & Invariants** | Fix cross-note `task_split` collision + descendant `rename_fragments` (`src/native/task_split/plan.rs` & JS twin `257-task-split-apply.js`); fix `task_recur/spawn.rs:1350-1391` to strip `^id` on nested note bullets under copied req branches; add `duplicate_block_id` check in `task_tidy` / `freshness`; add parity vectors (`tests/fixtures/task_split/vectors.json`). | `bob-cli`, `bob-plugins` | **Small (1–2 days)** | Low (fixes real silent corruption bugs) |
| **Phase 2: Demote & Uncarry Engine** | Implement `bob task demote` + `bob task uncarry` (eligibility guards, `[>]` stub detection & collapse, `^id` + descendant anchor transfer, `NOTES:` unwrap, `--repoint-deps` with cycle check, cross-note `MovedBlockTargets` repair) + JSON contract + Obsidian commands & modal in `bob-navigation-hotkeys` + optional in-place subtask ↔ req toggle. | `bob-cli`, `bob-plugins` | **Medium (3–4 days)** | Medium (link repair & multi-file atomicity; mitigate by reusing `MovedBlockTargets` + `rename_fragments` + vector tests) |
| **Phase 3: Capture & Picker Support** | Admit trailing `^id` on nested req/note bullets in `capture_language` (`item.rs`, `editor_parse.rs`, `project_tasks.rs`), enforce draft + note duplicate check, emit `block_id` spans; verify `bob-mac-capture` span rendering (additive, CI-gated via `Scripts/macos-ci-check`); add `⌘R` req scope + inline `^id` minting to `block-id-prompt` `((` / `^^` pickers; add parent-prefixed collision suggestions to `Ctrl+6` & `mint_block_id`. | `bob-cli`, `bob-plugins`, `bob-mac-capture` | **Medium (2–3 days)** | Low–Medium (capture regression suite + Mac CI gate) |
| **Phase 4: Visual Craft (Req Link Marks)** | Extend `bob-ledger-tools` (`284a-plugin-task-link-marks-resolve.js` + CSS) to render `◇` / `◆` / `⊘` / `→` diamond marks and owner tooltips for links targeting requirement `^id`s in Live Preview and Reading View; update `docs/task-link-marks.md`. | `bob-plugins`, `bob-cli` (docs) | **Small–Medium (1–2 days)** | Low (purely additive, reuses existing CSS masks and in-memory `metadataCache` parent walk) |
| **Phase 5: Docs, Glossary & Decision** | Update `docs/task-anatomy.md`, `docs/task-requirements.md`, `docs/task-split.md`, `docs/capture.md`; add `sase/memory/glossary/block-id.md` and `sase/memory/decisions/nested-bullets-use-native-block-ids.md` via `/sase_memory_write`. | `bob-cli` | **Small (<1 day)** | Low |

**Cross-repo & testing invariants to respect:**
- `task_split` lives in both `bob-cli` (Rust) and `bob-plugins` (`257-task-split-apply.js`) guarded by shared fixtures in `tests/fixtures/task_split/vectors.json` — Phase 1 must update both sides and add cross-note collision + descendant-anchor vectors.
- `bob task demote` should live cleanly in `bob-cli` (and either call `bob` from `bob-plugins` or share fixture vectors if a JS live-editor fast path is added for same-note Uncarry, avoiding drift).
- Any `bob-mac-capture` change (even verification of a new diagnostic code) follows `Scripts/macos-ci-check` before landing and `--landed` after push.

---

## 8. Recommended Solution

**Adopt and complete Obsidian's native trailing `^id` as Bob's single block-ID primitive for tasks, requirements, and nested note bullets — do not introduce `@foo` or a task-local ID namespace.**

Concretely, deliver this in five cohesive steps:

1. **Keep `^id` native and note-scoped.** Trailing `^id` on a nested bullet already never overrides its parent task's `^id` in Obsidian or Bob. Make it canonical after `[created_at:: …]`, optional by default, and collision-checked note-wide across `capture`, `split`, `demote`, `move`, `archive`, and `tidy`. Pair it with **parent-prefixed collision suggestions** (`^export-docs` before `^docs-2`) in `Ctrl+6` and `mint_block_id` for effortless, readable disambiguation.
2. **Fix the two latent duplicate-ID bugs immediately.** Patch cross-note collision and descendant-anchor renaming in `task_split` (Rust + JS twin) and strip nested-note `^id`s during `task_recur` spawn so nested `^id`s are 100% reliable before Bryan begins authoring them.
3. **Ship `bob task demote` / `bob task uncarry` as the true inverse of Carry (`Ctrl+Shift+T`).** For clean open tasks (no subtasks, no Pomodoro logs, no recurring/SASE/Gmail metadata, and explicit opt-in repointing for open dependents), transfer `^id` and descendant anchors directly onto the req line — collapsing the parent's `[>] [[#^id|...]]` stub automatically on Uncarry, with **zero vault link rewrites** same-note and `MovedBlockTargets` repair cross-note. Keep `bob task merge` strictly intact for retiring tasks that carry history or need a cancelled tombstone (`MG3`).
4. **Close the authoring & linking UX loop.** Admit and duplicate-check trailing `^id` on nested bullets in `bob capture` (emitting `block_id` spans so `bob-mac-capture` highlights them automatically), and add an opt-in `⌘R` requirement scope with inline `^id` minting to `block-id-prompt`'s `((` / `^^` pickers.
5. **Make link continuity visibly delightful — and document the unified model.** Extend `bob-ledger-tools` to render requirement diamond link marks (`◇` / `◆` / `⊘` / `→`) so links morph smoothly between `◇` and `◯` as items promote and demote; update `docs/` and add the `Block ID` glossary strand + `decisions:nested-bullets-use-native-block-ids` decision record instead of codifying a task-local `"local block ID"` concept.

This solution is **simpler** (zero new syntax, zero second link resolver, zero broken vanilla-Obsidian links), **more reliable** (zero link rewrites on same-note promote/demote, fixes two real latent bugs), and **more beautiful** (native Obsidian click/hover/embed support paired with live `◇` ↔ `◯` link marks).
