# Making Reference Task Reparenting Intuitive, Reliable, and Beautiful

## Executive Summary

Reparenting a reference task today is unnecessarily fragmented and surprisingly error-prone:

- **Moving the reading task** with Obsidian's `Ctrl+Shift+M`, Inbox Routing (`Ctrl+Shift+P` / `Alt+N` / `Ctrl+Shift+Enter` on `mac_inbox.md`), `bob task move`, or `bob capture` (`@a+x > @c`, `--inbox-route`, `- ^id`) already rewrites the reference note's managed embed (`![[old#^ref-foo]]` → `![[new#^ref-foo]]`), **but leaves `parent: "[[old]]"` stale** in frontmatter — creating an immediate `parent_mismatch` diagnostic and stale Ref Card breadcrumbs until a Mac `bob ref scan` eventually heals it.
- **Pressing `Ctrl+Shift+-` ("Change parent note") while viewing a reference note is an active footgun**: `bob-navigation-hotkeys` blindly rewrites `parent:` in frontmatter without moving the reading task (and accepts invalid parents such as terminal projects or prose notes), immediately introducing a `parent_mismatch` that the next `bob ref scan` reverts.
- **No reference-addressed reparent command exists**: `bob ref` has `rename` and `today`, Ref Card's `=` editor disables **Lives under** and jumps away to the reading task, Command Mode (`:`) has no reparent row, and Bob Mac Capture's **Bob Refs** panel has Copy (`⌘Y`), Link to Today (`⌘N`), and Rename (`⌘⇧R`), but cannot reparent at all.

**Verdict on the proposed plan:** The goal is strongly justified, and `bob ref reparent` belongs in the CLI — **but the proposed architectural layering should be inverted**. Instead of making `bob ref reparent` the core engine that task moves call, **reference-note `parent:` and managed-embed synchronization belongs directly inside the existing Rust and JavaScript task-move engines (Layer 1)**. Putting it there fixes **all seven existing task-move paths at once** at zero extra latency (~5 ms in Obsidian), avoids subprocess/lock/undo hazards in `Ctrl+Shift+M` (including counted moves like `3<ctrl+shift+m>`), and lets `bob ref reparent` sit cleanly above it as a thin, reference-addressed facade (Layer 2) serving the CLI, Command Mode, Bob Refs on macOS, and archived/legacy reference states.

Crucially, because v2 Highlights sync already excludes `parent` from `highlights_marker_base` and `highlights_marker_hash` (`src/native/highlights_ref/projection.rs`), **reparenting never needs to touch PDF bytes or run macOS file coordination**. Unlike `bob ref rename`, reparenting works safely on annotated references, on PDFs currently open in Highlights, and on Linux hosts alike.

---

## 1. Current State & Why Reparenting Hurts Today

### 1.1 The v2 Reference-Task Data Model

In Bob's v2 reference model (`docs/highlights-ref-sync.md` §"Reading Tasks In Parent Notes (v2)", `src/native/ref_tasks/walk.rs`, `src/native/ref_library/mod.rs`), a modern reference's parent is **projected from reading-task residence**:

1. **Reading task (authoritative residence):** One `#task #ref [[ref/<type>/<stem>|Title]] … ^ref-<slug>` line living in a root area, open project, or inbox note (or archived under `done/<parent>_done.md`, whose residence comes from `ArchivePairIndex` via that archive file's `parent:`).
2. **Reference note (`ref/<type>/<stem>.md`):** Carries `type: "[[ref]]"`, a managed embed `![[<residence>#^<id>]]` one blank line below the H1, and `parent: "[[<residence>]]"` in frontmatter.
3. **PDF marker (birth hint only):** `src/native/highlights_ref/projection.rs` strips `parent` via `without_parent()` before computing `highlights_marker_hash` and storing `highlights_marker_base`. A parent-only move never triggers `needs_write_pdfs` or a marker/frontmatter conflict; opt-in `bob ref sync -w` / `bob ref scan -w` quietly refreshes the PDF's stale birth hint whenever marker write-back runs.
4. **Property ownership:** `src/native/props/roles.rs` locks `parent` as `derived` (`"reading task"`) whenever a reference note has a managed embed or legacy `^ref` tracker, while leaving `parent` `loose` on trackerless legacy notes.

### 1.2 Every Way Reparenting Breaks or Frustrates Today

| Surface | What happens today | Failure / friction mode |
| --- | --- | --- |
| Obsidian `Ctrl+Shift+M` (`250-task-move.js`) | Moves `#task #ref` block; rewrites `![[old#^id]]` → `![[new#^id]]` | Leaves `parent: "[[old]]"` stale → instant `parent_mismatch` + stale Ref Card crumbs until Mac `ref scan` runs |
| Obsidian Inbox Routing (`655-plugin-inbox-route.js`) | Triages new bare-URL refs out of `mac_inbox.md` via `Alt+N` / `Ctrl+Shift+P` / `Ctrl+Shift+Enter` | Same `planTaskMoveAcrossFiles` gap → **every** inbox-triaged reference immediately gets `parent_mismatch` |
| Obsidian `Ctrl+Shift+-` on a ref note (`682-plugin-parent-change.js`) | Opens `ParentNotePickerModal` and edits `parent:` directly in YAML | **Active footgun:** does NOT move reading task; allows invalid parents (done projects, prose, albums — only blocks notebooks); next `ref scan` reverts it |
| Obsidian `Ctrl+Shift+M` on managed embed `![[src#^ref-…]]` | `discoverMovableObsidianTaskTargets` checks for `#task` on cursor line | Refuses with `"Move tasks must start on a real #task checkbox"` even though the user is looking right at the embedded reading task |
| Obsidian Ref Card `=` Editor (`249v`, `docs/props.md`) | **Lives under** row is disabled (`route: "reading_task"`) | Pressing Enter closes the editor and jumps away to the reading task in the old parent note |
| `bob task move`, `bob task restore`, `bob capture` (`src/native/task_move/plan.rs`) | Moves task and rewrites `![[old#^id]]` → `![[new#^id]]` across vault | Same gap as JS: does not update `parent:` on the claimed `ref/` note |
| Obsidian Command Mode (`:`) (`src/native/catalog/table.rs`, `160-sheet-rank.js`) | `FOR THIS NOTE` on ref notes shows `ref-today`, `ref-show`, `ref-rename` | No reparent command exists in `bob __catalog` |
| Bob Mac Capture **Bob Refs** (`RefsKeyRouter.swift`, `RefsActionsMenu.swift`) | Supports Copy (`⌘Y`), Today (`⌘N`), Rename (`⌘⇧R`), Open Task (`⌃↵`) | Cannot reparent without switching to Obsidian (`⌃↵`), pressing `Ctrl+Shift+M`, and waiting for `ref scan` |

---

## 2. Critique of the Proposed Plan & Justified Requirement Adjustments

### 2.1 What the Proposal Gets Right

1. **Adding `bob ref reparent` fills a genuine gap** alongside `bob ref rename` and `bob ref today`. Users and clients (`Bob Refs`, Command Mode, scripts) often address a reference by stem, ID, URL, arXiv ID, or title — not by `(source_note, block_id)` as `bob task move` requires.
2. **Keeping task residence and ref-note `parent:` atomically synchronized on `Ctrl+Shift+M`** eliminates the `parent_mismatch` drift window entirely instead of relying on delayed Highlights scans.
3. **Treating this as a multi-surface design problem** (not just a CLI flag) is essential because reparenting happens in three distinct contexts: while triaging tasks in an area/inbox note, while reading a reference note in Obsidian, and while browsing/triaging the library in Bob Refs on macOS.

### 2.2 Central Architectural Critique: Invert the Layering

The prompt suggested:
> *"add the `bob ref reparent` command that performs the core operations we need. We could then use that same logic to automatically re-parent ref notes when the corresponding ref task is re-parented (by moving it with the `<ctrl+shift+m>` keymap in Obsidian, for example)."*

**Why that direction should be inverted:**

1. **Obsidian's `Ctrl+Shift+M` does not shell out to `bob task move`, and shouldn't shell out to `bob ref reparent`.**
   - `bob-navigation-hotkeys` executes task moves in-process in ~5 ms through `planTaskMoveAcrossFiles` (`src/250-task-move.js`) and `planAndWriteTaskMoveFiles` (`src/655-plugin-inbox-route.js`), which read live unsaved editor buffers, preserve CodeMirror undo and Vim jump history (`<C-o>`), park the `]s` review walk (`decisions:task-move-never-advances-the-walk`), interactively promote prerequisites when moving into a blocked project (`decisions:projects-block-from-prj-line`), prune/relocate Today Pomodoro links, settle status groups, and work on mobile.
   - Shelling out to `bob ref reparent` from `Ctrl+Shift+M` would fail on mixed counted moves (`3<ctrl+shift+m>` moving 2 ordinary tasks + 1 ref task), race unsaved Obsidian editors, contend on `bob_sync.lock` + Git sync (adding seconds of latency to a 5 ms hotkey), and break mobile.
2. **`bob-cli` already has a complete, guarded, link-repairing move engine (`src/native/task_move/plan.rs`).**
   - Re-implementing task moving, block-ID collision handling, `[id::]` / `[dependsOn::]` / `LINKS` / daily-note link repair, and status-group settlement inside `bob ref reparent` would duplicate ~2,400 lines of battle-tested move logic and leave `bob task move`, `bob task restore`, and `bob capture` (`@a+x > @c`, `--inbox-route`, `- ^id`) still producing `parent_mismatch`.
3. **Putting ref-note `parent:` sync into Layer 1 (`plan_task_move` in Rust + `planTaskMoveAcrossFiles` JS twin, verified by shared cross-language vectors)** follows the exact pattern established by `decisions:task-block-anatomy` and `decisions:note-ready-cap-counts-the-lane`. Every existing move path across both repos becomes ref-aware automatically, and `bob ref reparent` becomes a lean, composable Layer 2 facade (just as `bob ref today` wraps `bob capture`'s task-link planner and `bob task restore` wraps `plan_task_move`).

```mermaid
---
title: "How should ref reparenting layer over existing task moves?"
accTitle: "Recommended three-layer architecture for reference reparenting"
accDescr: "Obsidian gestures call the in-process JS move engine directly; CLI, Command Mode, and Bob Refs call bob ref reparent, which delegates to the Rust move engine alongside bob task move, restore, and capture. Both engines sync reference-note parent frontmatter."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 230
---
flowchart TD
  subgraph L3["User Surfaces"]
    direction LR
    OBS["`**Obsidian**<br/>Ctrl+Shift+M · Inbox Route<br/>Ctrl+Shift+- · Ref Card =`"]
    CLI_MAC["`**CLI, Command Mode & Mac**<br/>Terminal · : sheet<br/>Bob Refs Cmd+Shift+M`"]
  end

  subgraph L2["Reference Facade (Proposed)"]
    REPARENT["`**bob ref reparent**<br/>Exact REF & alias parent resolver`"]
  end

  subgraph L1["Core Move Engines + Ref Parent Sync"]
    direction LR
    JS_E["`**JS Move Engine**<br/>planTaskMoveAcrossFiles<br/>+ parent: & embed sync`"]
    RS_E["`**Rust Move Engine**<br/>plan_task_move<br/>+ parent: & embed sync`"]
  end

  EXISTING["`**Existing Rust Callers (Auto-Fixed)**<br/>bob task move · restore · capture`"]

  OBS -->|"in-process ~5 ms"| JS_E
  OBS -.->|"archived / : sheet"| REPARENT
  CLI_MAC -->|"CLI / JSON"| REPARENT
  REPARENT ==>|"moves task"| RS_E
  EXISTING -->|"reuses engine"| RS_E

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3

  class OBS,CLI_MAC,EXISTING muted
  class REPARENT focus
  class REPARENT proposed
  class JS_E,RS_E outcome
  style L3 fill:none,stroke:#6B7280
  style L2 fill:none,stroke:#3B78C2
  style L1 fill:none,stroke:#2E7D4F
```

*Caption: Putting reference-note `parent:` and embed synchronization inside the Rust and JS task-move engines keeps all seven existing move flows consistent in one write, while `bob ref reparent` adds exact reference/alias resolution and ref-specific states cleanly on top. (Verified render: 832.8 × 927.0 px, 78.4% PDF fit, Mermaid CLI 12.0.0.)*

### 2.3 Explicit Requirement Adjustments

| # | Original assumption | Recommended adjustment | Justification |
| --- | --- | --- | --- |
| 1 | `bob ref reparent` owns the core logic; `Ctrl+Shift+M` reuses it | **Invert layering:** Layer 1 move engines (`plan_task_move` + JS twin) sync ref-note `parent:` and embed; `bob ref reparent` wraps Layer 1 | Fixes all 7 existing move paths (including Inbox Routing and Capture) with ~5 ms Obsidian latency and atomic mixed-task moves |
| 2 | Scope centered on `bob ref reparent` + `Ctrl+Shift+M` | **Fix `Ctrl+Shift+-` ("Change parent note") on reference notes as a P0 requirement** | Today `Ctrl+Shift+-` on a ref note is a live footgun that corrupts `parent:` without moving the reading task and accepts invalid parents |
| 3 | Implied single-ref command `bob ref reparent <REF> <PARENT>` | **Support both `<REF> <PARENT>` and bulk `-P <PARENT> <REF>...`** | Matches `bob ref rename <REF> <NAME>` for 1 ref AND `bob ref create -P` / `bob task move -t` for 1-commit triage batches |
| 4 | Unspecified PDF marker handling | **Explicitly never touch PDF bytes during reparent** | V2 `highlights_marker_base`/`hash` already exclude `parent`; avoiding PDF writes means zero Highlights coordination holds, instant speed, and full support for annotated + open PDFs on Linux and macOS |
| 5 | Unspecified handling of closed/archived, legacy, and mismatched refs | **Define an explicit state matrix** (open v2, closed unarchived, `parent_mismatch` repair, idempotent no-op, trackerless legacy, archived `done/`, v1 refusal) | Prevents surprise failures when reorganizing finished papers or repairing existing drift |
| 6 | Unspecified handling of `🔖` annotation follow-up tasks | **Leave follow-ups in place by default; report their count; add opt-in `-F/--with-followups`** | Follow-ups may be explicitly routed (`@other`) or independent work; silent relocation violates least surprise while future unqualified follow-ups auto-route to the new parent |
| 7 | Unspecified blocked-project behavior in CLI/Mac | **Allow reparenting an unlinked Ready `[ ]` ref task into a blocked project** (stamping `[?] #prj_is_blocked` with explicit preview warning), while refusing lane-losing `[*]`/`[/]`/Today-linked moves | Lets Bryan file newly clipped `mac_inbox` papers under a scheduled/blocked future project from Bob Refs (`⌘⇧M`) or CLI without forcing an Obsidian detour |
| 8 | Open question on other interfaces | **Upgrade Ref Card `=` ("Lives under"), Command Mode (`:`), `Ctrl+Shift+M` on managed embeds, and Bob Refs (`⌘⇧M`)** | Makes reparenting first-class wherever Bryan actually encounters a reference |

---

## 3. Core Semantic Design (Layer 1 + Layer 2)

### 3.1 Layer 1: Ref-Aware Task-Move Invariant (Rust + JS Twin)

Whenever either move engine (`src/native/task_move/plan.rs` or `bob-navigation-hotkeys/src/250-task-move.js`) plans moving one or more task blocks from `src` to `dest`:

1. **Detect claimed v2 reading tasks** using the exact rules in `src/native/ref_tasks/facts.rs` and `walk.rs`:
   - Line is an open (or `allow_closed`) `#task` line inside the moved block (excluding embeds and `^ref` v1 lines).
   - Carries the exact whitespace-delimited token `#ref` (ASCII case-insensitive; `#references` and `#ref/x` excluded).
   - Its first wikilink resolves under `ref/` (skipping `*.assets/` and conflict copies) by path or unique stem.
2. **Verify unique ownership before editing the ref note:**
   - Using the vault snapshot already loaded by the move engine, check whether another open v2 reading task outside `done/` also claims the same ref note (`multiple_open_ref_tasks`). If ambiguous, **do not guess** — leave the ref note's `parent:` untouched and emit a warning (in `bob ref reparent`, refuse outright before any write).
   - For a closed moved task, update `parent:` only when no open v2 task claims the ref and this moved task is the selected winner (`select_for_ref`).
3. **Update `parent:` byte-preservingly in the same write set:**
   - Target value: `parent: "[[<dest_route>]]"` (matching `highlights_ref::projection::residence_parent_value`; for root capture targets `<dest_route>` is the stem, e.g., `parent: "[[sase]]"`).
   - **Byte preservation:** Never re-serialize the whole YAML block. In Rust, edit only the `parent:` span (preserving key order, comments, quoting of other keys, BOM, and CRLF, using the same span mechanics as `props`/frontmatter editing — and **leaving `highlights_marker_hash` and `highlights_marker_base` untouched**, since v2 bases are already parent-free!). In JS, call the existing `planParentFrontmatterEdit` (`src/211-parent-frontmatter-plan.js`), which already guarantees byte-preserving `parent:` edits.
   - If the ref note has malformed frontmatter (unclosed `---` or duplicate `parent:` keys), refuse cleanly before writing anything rather than half-moving the task.
4. **Guarantee managed-embed consistency:**
   - Generic block-link repair already rewrites an existing `![[src#^old_id]]` → `![[dest#^new_id]]` (handling any block-ID collision rename cleanly).
   - As a safety net in Layer 1, if the moved reading task has a final block ID `^new_id` and `find_managed_embed` in the post-repaired ref note is missing or points to a stale target, heal the designated slot one blank line below the H1 (`highlights_ref::reading_plan::heal_managed_embed`).
5. **Preserve write ordering & rollback safety:**
   - The ref note joins the existing auxiliary/repaired write set (`destination → repaired/ref notes → source`), so an interrupted write never loses the reading task and Obsidian's `rollbackTaskMoveChanges` / Rust's `task_status_hooks_write` recovery directory covers the ref note automatically.
6. **Report what happened:**
   - Add `reparented_refs: Vec<ReparentedRef>` (`{ path, title, from_parent, to_parent, embed_healed }`) to `MovePlan` (and as an additive, omitted-when-empty field in `bob task move -f json`, keeping `schema_version: 1`).
   - Mirror `reparentedRefs` on the JS plan object so `Ctrl+Shift+M` and Inbox Routing show informative toasts and invalidate `bob-ledger-tools`'s shared ref-library snapshot immediately.
7. **Cross-language conformance:**
   - Pin both Rust and JS implementations with shared fixture vectors (`tests/fixtures/ref_reparent/vectors.json`), covering: standard open v2 move, counted mixed move, block-ID collision rename, stale/missing embed heal, ambiguous multi-claimant skip, `🔖` follow-up non-interference, `#references` false-positive immunity, and byte-preservation of YAML comments/CRLF/`highlights_marker_base`.

### 3.2 Layer 2: `bob ref reparent` CLI Design

#### Command Name & Help Placement

- **Name:** `bob ref reparent` (not `bob ref move`, which would collide conceptually with moving files between `ref/<type>/` directories or `bob ref rename`).
- **Help placement (`cli_rules.md`):** Alphabetically inside `bob ref`'s `Library` help group, directly after `rename` and before `show`.

#### Invocation & Options

```text
bob ref reparent [OPTIONS] <REF> <PARENT>
bob ref reparent [OPTIONS] -P <PARENT> <REF>...

Options (alphabetical; every public long option has a short alias):
  -b, --bob-dir <PATH>          Bob vault root; defaults to BOB_DIR or ~/bob
  -d, --dry-run                 Plan and preview consequences without locking, syncing, or writing
  -f, --format <human|json>     Output format [default: human]
  -F, --with-followups          Also move open 🔖 follow-up tasks from the old parent note
  -h, --help                    Print help
  -o, --offline                 Commit locally; skip vault-sync before and after
  -P, --parent <NOTE>           Destination parent note (area, open project, or inbox; accepts aliases)
  -r, --ref-dir <PATH>          Reference note directory; defaults to BOB_REF_DIR or ref
```

- **Zero-ambiguity parsing:** When `-P/--parent` is omitted, exactly two positionals (`<REF> <PARENT>`) are required. When `-P/--parent` is passed, one or more `<REF>...` positionals are accepted (so both `bob ref reparent ea_graph bob-cli` and `bob ref reparent -P bob-cli paper1 paper2 paper3` work seamlessly).
- **Exact resolution:**
  - Every `<REF>` resolves via `ref_library::show::resolve_show` (path, stem, frontmatter `id`, URL, arXiv ID, DOI, or unique exact title). All refs resolve before any mutation.
  - `<PARENT>` resolves via `parent_notes::resolve_parent` (areas, open projects, inboxes, and `project_name_aliases` such as `bob-cli` → `bob`, with near-miss & alias suggestions and teaching errors for terminal projects, notebooks, albums, and `root.md`).
- **Shell completion (`src/native/completion/kinds.rs`):** Register `["ref", "reparent"]` with `ref` → `Kind::VaultNote` (matching `ref show`/`today`/`rename`) and `parent` / `-P` → parent capture-target completion (areas, open projects, inboxes + aliases).

#### Complete Reference-State Routing Matrix

Every resolved reference maps deterministically to one outcome — never touching PDF bytes:

| Reference state | Task action | Ref note action | Outcome (`json`) | Exit |
| --- | --- | --- | --- | --- |
| **Single open v2 task in different parent** | Move block via `plan_task_move` + `stamp_fresh` + settle both notes + relocate Today link if effective type changed | Update `parent: "[[<dest>]]"`, rewrite/heal managed embed `![[<dest>#^<id>]]` | `moved` | `0` |
| **Single open v2 task already in `<dest>`, but `parent:` or embed stale** | None | Repair `parent: "[[<dest>]]"` and/or managed embed in place | `repaired` | `0` |
| **Single open v2 task already in `<dest>` and in sync** | None | None | `unchanged` | `0` |
| **Closed unarchived v2 task in `<src>`** | Move closed block (`allow_closed: true`) + settle | Update `parent: "[[<dest>]]"` + rewrite/heal embed | `moved` | `0` |
| **Closed archived v2 task in `done/<old>_done.md`** *(Phase 2 — or V1 if archive helper reused)* | Move archived row to `done/<dest>_done.md` under matching `## YYYY-MM` (or to `<dest>.md` via `restore: true, reopen: false` if `<dest>` has no archive yet), trim emptied headings | Update `parent: "[[<dest>]]"` + rewrite embed (`![[done/<dest>_done#^id]]` or `![[<dest>#^id]]`) | `moved` (`archived: true`) | `0` |
| **Trackerless / legacy (`ref/zorg/` or PDF-less) with no reading task** | None (`task: null`) | Update `parent: "[[<dest>]]"` byte-preservingly (or `unchanged` if already `<dest>`) | `frontmatter_updated` / `unchanged` | `0` |
| **Open v1 in-note `^ref` tracker** | Refused (changing `parent:` on v1 alters PDF marker hash) | None | Error `v1_reading_task` (`hint: run bob ref migrate-tasks first`) | `1` |
| **Multiple open v2 tasks (`multiple_open_ref_tasks`)** | Refused | None | Error `ambiguous_reading_task` (lists claimants) | `1` |
| **Open v2 note with missing task (`open_ref_without_task`)** | Refused | None | Error `no_reading_task` (restore from git or set abandoned) | `1` |
| **Queued intake PDF in `xlib/` only** | Refused | None | Error `intake_reference` (`hint: run bob ref scan -i first`) | `1` |
| **Missing/ambiguous `<REF>` or invalid/terminal `<PARENT>`** | Refused | None | `unknown_reference`, `ambiguous_reference`, `unknown_parent`, `terminal_parent`, `invalid_parent_kind` | `1` |

#### Edge-Case Policies (Explicitly Specified)

1. **Blocked destination project (`^prj` is `[?]` or `#prj_is_blocked`):**
   - If the moved reading task is already `[?]`: moves cleanly (matching `bob task move`).
   - If the moved reading task is plain Ready `[ ]` with **no** live Today Pomodoro Task Link: allow the move, mark it `[?] #prj_is_blocked`, and display a clear consequence warning in dry-run & live output (`destination sase_next is blocked — task becomes Blocked [?]`).
   - If the moved reading task is `[*]` (Next), `[/]` (WIP), or carries a live Today Pomodoro Task Link: refuse with `dest_blocked_loses_lane` (`hint: move with Ctrl+Shift+M in Obsidian to promote prerequisites and prune today's Pomodoro link`), preserving `decisions:projects-block-from-prj-line` and `decisions:task-lanes-are-sticky`.
   - If the task leaves a blocked project (`#prj_is_blocked`) into an unblocked destination: strip `#prj_is_blocked` and recover it to `[ ]` (recording `[unblocked:: today]` per `decisions:unblocked-tasks-resurface-as-ticklers`) or flag `needs_reconcile: true` when its own prerequisites/schedule still hold it blocked!
2. **Task with no block ID:** If a hand-authored v2 reading task lacks a trailing `^id`, `bob ref reparent` allocates a unique canonical `^ref-<slug>` (via `ref_tasks::allocate_unique_block_id`) in the destination so the managed embed always has a valid anchor.
3. **Annotation follow-ups (`🔖`):**
   - **Default:** Leave existing follow-ups in `src.md` untouched (their `[[ref/...#^h-…|🔖]]` links point to the ref note, which never moves). If open follow-ups exist in `src.md`, report them clearly: `note: 2 open 🔖 follow-ups remain in old_parent.md (pass -F/--with-followups to move them)`.
   - **With `-F/--with-followups`:** Include top-level open follow-up tasks from `src.md` (not follow-ups explicitly filed in third-party notes) in the same `plan_task_move` batch!
4. **Reread families (`v1`, `v2`):** Reparent operates on the exact resolved reference note only (a `v2` reread can legitimately belong to a different project than `v1`).
5. **Freshness (`[fresh::]`):** Moving an open reading task stamps `[fresh:: YYYY-MM-DD]` via `stamp_fresh` (clearing `[keeps::]` and `[unblocked::]`, matching `Ctrl+Shift+M` and `bob capture` inbox routing) so triaging a newly clipped paper out of `mac_inbox` clears it from the `NEW` walk tier.
6. **Locking, sync, and commits:**
   - **Dry run (`-d`):** Pure read-only — zero locks, zero sync, zero Git probing, zero writes.
   - **Live run:** Reuses `TaskCommandShell` (`bob_sync.lock`, pre-sync, guarded apply via `task_status_hooks_write` with bounded retry, `settle_plan_postimages`, single scoped Git commit `bob ref reparent: <stem> (<old> → <new>)` or `bob ref reparent: N references → <new>`, post-sync). Also checks vault identity (`vault_mismatch`) before online sync (matching `bob ref rename`).
   - **Offline (`-o`):** Holds `bob_sync.lock` and writes the same revertable local Git commit (~150 ms) while skipping both network sync cycles — ideal for fast interactive clients like Bob Refs (background `bob vault-sync` pushes it) and offline work!
   - **Serialization with `bob ref scan`:** Because `bob ref scan` acquires `bob_sync.lock` before `scan.lock` (`decisions:references-are-ingested-at-birth`), holding `bob_sync.lock` automatically serializes reparent against live scans.

#### Human & JSON Output (Beautiful & Informative)

Borrowing the visual polish of `bob props update` effects and `bob ref rename` / `bob task move`:

```text
$ bob ref reparent ea_graph bob-cli -d
Plan · reparent 1 reference → bob (project · bob.md · via alias bob-cli)

  📖 Evolutionary Agent Graph  (ref/papers/ea_graph.md)
     parent    mac_inbox → bob  (hue: neutral → blue · root: mac_inbox → bob)
     task      mac_inbox.md:18 → bob.md:44  (^ref-ea-graph · Ready · fresh stamped)
     embed     ![[mac_inbox#^ref-ea-graph]] → ![[bob#^ref-ea-graph]]
     links     1 repaired (2026/20261207.md)
     effects   bob Ready: 4 → 5 (full)
     note      2 open 🔖 follow-ups remain in mac_inbox.md (pass -F to move them)

writes: none (dry run)
```

**JSON envelope (`schema_version: 1`, `command: "ref reparent"`):**
- Top-level: `ok`, `schema_version`, `command`, `generated_at`, `mode` (`dry_run` | `write`), `changed`, `destination` (`{ route, path, kind, matched, hue, blocked }`), `items[]`, `repaired_files[]`, `relocated[]`, `needs_reconcile`, `git` (`{ mode, pre_sync, commit, post_sync }`), `warnings[]`, `error`.
- Per item in `items[]`: `ref` (`{ path, title, marker_id, ref_type }`), `outcome` (`moved` | `repaired` | `unchanged` | `frontmatter_updated`), `from_parent`, `to_parent`, `task` (`{ from_path, to_path, from_line, to_line, old_block_id, new_block_id, status_symbol, status_name, archived }`), `embed` (`{ changed, from, to }`), `effects[]` (same `{ kind, message, from?, to? }` shape as `bob props` — hue, root parent, clock, ready cap, blocked change, type relocation!), `follow_ups_remaining` (`count`, `path`).

---

## 4. Interface & Experience Design Across All Surfaces

Making reparenting truly **intuitive, reliable, and beautiful** means meeting Bryan wherever he realizes a reference is in the wrong home — without forcing context switches.

### 4.1 Obsidian: `Ctrl+Shift+M` & Inbox Routing (`bob-navigation-hotkeys`)

- **Task lines (`Ctrl+Shift+M` / `N<ctrl+shift+m>`):** Zero new keybindings to learn. Moving any `#task #ref` line (solo or inside a counted batch) automatically updates its ref note's `parent:` in the same atomic rollback-protected write, refreshes `bob-ledger-tools`'s ref cache, and upgrades the toast:
  - Single ref: `Moved 1 task to bob · reparented Evolutionary Agent Graph`
  - Mixed batch: `Moved 3 tasks to bob · reparented 2 refs`
  - Walk behavior stays unchanged (`decisions:task-move-never-advances-the-walk`).
- **Inbox Routing (`Ctrl+Shift+P`, `Alt+N`, `Ctrl+Shift+Enter` on `mac_inbox.md`):** Automatically inherited via `planTaskMoveAcrossFiles`. Triaging newly clipped URLs out of `mac_inbox` no longer leaves behind a trail of `parent_mismatch` warnings.
- **Managed embeds (`Ctrl+Shift+M` inside a ref note):** When the cursor sits on the managed reading-task embed `![[old#^ref-foo]]` inside a ref note, `Ctrl+Shift+M` resolves the embedded reading task in `old.md` and opens the move destination picker. On commit, it moves the task, updates `parent:` and the embed, and **keeps the cursor in the ref note** (so Bryan doesn't lose his place while reading the note!).

### 4.2 Obsidian: Fixing `Ctrl+Shift+-` ("Change parent note") on Reference Notes (`bob-navigation-hotkeys`)

`Ctrl+Shift+-` already owns "change the parent of the note I am looking at" across the entire vault. Fixing it for reference notes turns a dangerous footgun into the fastest gesture in Obsidian:

1. **Restricted candidate list (`208-parent-note-picker-model.js`):** When `sourceRuleKind === "reference"` (and the file is under `ref/`):
   - Show only eligible ref parents: root areas and open root projects (plus inboxes deprioritized below areas/projects, never terminal `done`/`canceled` projects, notebooks, albums, records, prose notes, `root.md`, or `bank.md`).
   - Show the same rich rows: kind pill (`area` / `project`), area hue dot, `current` tag on the current parent, blocked-project indicator, and teaching empty-state copy when typing a ruled-out note (`"sase_old is a done project — references hang under an open area or project"`).
2. **Real reparent execution (`682-plugin-parent-change.js`):**
   - For a live v2 ref note: locate its reading task (from the managed embed verified in the vault, else single open `#ref` claimant) and delegate to `planAndWriteTaskMoveFiles`! Keep focus on the ref note so the Ref Card's **breadcrumbs and root hue visibly flip in place**!
   - Toast: `Reparented: mac_inbox → bob` (plus blocked/recovered/relocated suffix when applicable).
   - For a trackerless/legacy ref note: fall back cleanly to byte-preserving `planParentFrontmatterEdit` with the restricted picker.
   - For an archived (`done/`) ref note: on desktop with `bob-command-mode`, delegate to `bob ref reparent -o -f json` (or show a clear notice if offline/mobile); for open v1 or ambiguous refs, refuse honestly with the exact fix (`run bob ref migrate-tasks` / `resolve duplicate reading tasks`).

### 4.3 Obsidian: Ref Card `=` ("Lives under") Live Stage (`bob-ledger-tools` + `bob-cli` `props`)

Today, Area Cards and Project Cards share a gorgeous **"Lives under"** stage inside the `=` Property Editor (`298aa-plugin-property-editor-parent-stage.js`) with fuzzy home search, kind pills, hue dots, and a live consequence preview. On Ref Cards, the **Lives under** row already exists in `props_ref_contract_v1`, but is disabled and bounces you out of the modal to the reading task (`249v-plugin-ref-note-card-editor-routing.js`).

**Upgrade:**
- In `src/native/props/contract/read.rs`: change the reference `parent` row's `route` from `"reading_task"` to `"ref_reparent"` (additive: older plugins that don't know `"ref_reparent"` can keep the `"reading_task"` fallback via a capability or keep `target: managed_target` alongside `route: "ref_reparent"`!).
- In `bob-ledger-tools`: pressing Enter on **Lives under** in the Ref Card `=` editor opens the **same `"Lives under"` picker stage** (`298aa`) configured for reference notes:
  - Candidate list comes from `api.parentPicker` (restricted to eligible ref parents — areas & open projects, showing kind pills, hue dots, current parent, and blocked badges).
  - Highlighting a candidate runs a fast debounced `bob ref reparent <note> <candidate> -d -f json` (or computes local preview immediately when `bob` is unavailable) to render **live consequences right inside the stage** (`hue: neutral → blue · root: mac_inbox → bob · bob Ready: 4 → 5 (full) · 1 Today link repaired`)!
  - Pressing `Enter` applies the reparent (in-process via `planAndWriteTaskMoveFiles` for live v2 notes so open editors never race, or `bob ref reparent -o -f json` for archived notes), refreshes the Property Editor + Ref Card in place, and supports `Esc` / `q` / `Ctrl+[` close-key parity (`decisions:q-and-ctrl-bracket-mirror-esc`)!
- **Bonus polish for `parent_mismatch` lint:** When a Ref Card foot displays a `parent_mismatch` diagnostic (`249u-plugin-ref-note-card-readouts.js`), render it with a subtle clickable `Sync parent` affordance (or `=` hint) that repairs frontmatter `parent:` to match the reading task's actual residence immediately.

### 4.4 Obsidian: Command Mode (`:`) (`bob-cli` `catalog` + `bob-command-mode`)

1. Add `ref-reparent` to `src/native/catalog/table.rs` right beside `ref-rename` and `ref-today`:
   - `path: &["ref", "reparent"]`
   - `title: "Reparent a reference"`
   - `keywords: &["reparent", "move", "parent", "ref", "reference", "file"]`
   - `effect: Syncs`, `policy: Policy::PreviewFirst`, `preview: Some(DRY_RUN)`, `invalidates: &["references", "tasks"]`
   - `slots: &[("REF", "ref"), ("PARENT", "parent-note")]` (add a `parent-note` slot alongside `area-note` in `bob __catalog` / `bob-command-mode` so Tab-completing the 2nd argument lists areas, open projects, and inboxes — not just areas!).
2. Add `ref-reparent` to `FOR THIS NOTE` in `bob-command-mode/src/160-sheet-rank.js` when `kind === "ref"`:
   - `Pull into today's Pomodoro` (`ref-today`)
   - `Show this reference` (`ref-show`)
   - **`Reparent this reference` (`ref-reparent`)**
   - `Rename this reference` (`ref-rename`)

### 4.5 Obsidian: Reading Board (`dash_references`) (`bob-ledger-tools`)

Respect the Reading Board's clean, read-only visual restraint (`docs/ref.md`: no noisy buttons on every card). As an optional Phase 2 enhancement:
- Add **Reparent…** to the card right-click menu (`readingBoardHandlers.contextmenu`) and bind `m` on a focused card to open the shared Obsidian reparent picker (`Ctrl+Shift+-` logic targeting `card.path`), refreshing the board immediately on success. This is especially useful on a `parent: mac_inbox` triage board!

### 4.6 Bob Mac Capture: **Bob Refs** Reparent Card (`⌘⇧M`) (`bob-mac-capture`)

In **Bob Refs**, Bryan already has a cohesive card trio in the inspector column (`RefsCopyCardView` `⌘Y`, `RefsTodayLinkCardView` `⌘N`, `RefsRenameCardView` `⌘⇧R`). Adding a **Reparent Card (`⌘⇧M`)** makes macOS reference triage completely self-contained while staying 100% faithful to `decisions:mac-capture-is-a-thin-client`:

- **Entry points:**
  - Keyboard: **`⌘⇧M`** in `RefsKeyRouter.swift` (conflict-free: mirrors `⌘⇧R` Rename and Obsidian's `Ctrl+Shift+M`; avoids macOS `⌘M` Minimize Window).
  - Menu: **`Reparent…` (`⌘⇧M`)** in `RefsActionsMenu.swift` right between `Rename…` and `Link to Today…`.
  - Inspector: Subtle hover/click affordance on the `Reading task` fact row (`sase · Next`) or keeping `⌃↵` to jump to task and `⌘⇧M` to reparent.
- **Card UI (`RefsReparentCardView`, reusing `RefsTodayLinkCardView` + `CaptureRefFileUnder` design language):**
  - **Header:** Reference kind tile, `REPARENT` caption kicker, title (2-line clamp), and current parent pill (`Lives under mac_inbox` with hue dot).
  - **Search field:** Monospaced filter input (auto-focused on open) searching cached `bob capture-targets` via `CaptureRefFileUnder.rankedTargets` — matching canonical routes, labels, AND `project_name_aliases` (`bob · aka bob-cli`), with last-used parent prioritized first!
  - **Destination list:** Compact rows showing kind badge (`area` / `project`), area hue dot, route name + alias subtitle, `current` pill on the existing parent (disabled/dimmed, or labeled `repair parent:` if the row currently has `parent_mismatch`!), and a muted `blocked` badge on blocked projects.
  - **Live consequence preview strip:** Debounced (~120 ms) `bob ref reparent <note> <dest> -d -f json` shows exact consequences before pressing Return: e.g., `mac_inbox → bob · moves ^ref-ea-graph · 1 Today link updated` (or orange warning `bob_v2 is blocked — task becomes Blocked [?]` / inline refusal reason when ineligible!).
  - **Keys:** `↑`/`↓` or `^P`/`^N` select, `↵` runs `bob ref reparent <note> <dest> -o -f json` (fast ~150 ms local commit; background vault-sync pushes — or full sync if configured), `Esc`/`Ctrl+[` backs out to the inspector (`decisions:q-and-ctrl-bracket-mirror-esc`).
  - **Async resilience & polish:** Optimistically updates the row's parent badge immediately, triggers `RefsLibrary` snapshot + Today refresh, shows a glass toast (`Reparented to bob`), and if the panel hides mid-flight, finishes cleanly and posts a macOS notification (mirroring `RefsRename` and `RefsToday`).

### 4.7 Diagnostics & Documentation Consistency (`bob-cli`)

- Update `parent_mismatch` detail (`src/native/ref_library/mod.rs:448`) to suggest `bob ref reparent <stem> <residence>` alongside waiting for scan.
- Update `ref_task_outside_area` detail (`src/native/ref_tasks/select.rs:119`) to mention `bob ref reparent` alongside `Ctrl+Shift+M`.
- Update `bob props` ownership reason (`src/native/props/roles.rs:180`) to reference `bob ref reparent`.
- Update `docs/ref.md`, `docs/task-move.md`, `docs/props.md`, `docs/command-catalog.md`, `bob-plugins` docs, and `bob-mac-capture/docs/refs.md` + `docs/keyboard.md`.

---

## 5. Risks, Trade-offs, and Alternatives Considered

### 5.1 Alternative Approaches Rejected

1. **Subprocess-only approach (`Ctrl+Shift+M` calls `bob ref reparent`):** Rejected. Breaks mixed counted moves (`3<ctrl+shift+m>`), editor undo, mobile Obsidian, unsaved buffer safety, and ~5 ms interactive feel.
2. **Wait for `bob ref scan` to heal `parent:` (status quo + CLI only):** Rejected. Leaves `parent_mismatch` warnings and wrong Ref Card breadcrumbs visible for minutes to hours (or permanently for non-PDF refs / Linux-only work).
3. **Update PDF marker `parent` synchronously on reparent:** Rejected. V2 sync explicitly decoupled `parent` from `highlights_marker_base`/`hash` for good reason; touching PDF bytes adds macOS coordination holds, binary Git churn, and fails when Highlights is actively editing.
4. **Make `parent:` on the ref note authoritative instead of task residence:** Rejected. Breaks the entire v2 reading-task model (`docs/highlights-ref-sync.md` §"Reading Tasks In Parent Notes (v2)"), where a task's residence in an area/project note drives `bob plan`, Ready caps, project blocking, off-clock inheritance, and the `]s` walk.

### 5.2 Key Risks & Mitigations

| Risk | Mitigation |
| --- | --- |
| **Rust vs. JS drift in identifying claimed `#ref` tasks** | Pin both implementations to one shared vector file (`tests/fixtures/ref_reparent/vectors.json`) tested in `bob-cli` CI and `bob-plugins` `npm test` (exact pattern of `decisions:task-block-anatomy`) |
| **Concurrent edit race between `bob ref reparent` and `bob ref scan`** | `bob ref reparent` acquires `bob_sync.lock` (the outer lock `bob ref scan` already takes) and writes through `task_status_hooks_write`'s preimage-checked guarded apply with bounded retry |
| **Bob Refs (`⌘⇧M`) latency if full `vault-sync` runs on every reparent** | Pass `-o/--offline` from Bob Refs for a ~150 ms local revertable commit (safe because no binary PDF moves occur) and kick off the existing `refs-pull`/sync lane asynchronously, OR let the user rely on the 15-min/background sync |
| **Partial-apply failure across 3+ notes (source, dest, ref, daily)** | Destination written first, ref + repaired notes next, source last; recovery directory preserved in Rust and `rollbackTaskMoveChanges` active in Obsidian |
| **Backward compatibility between independently installed `bob`, `bob-plugins`, and `bob-mac-capture`** | Additive JSON fields only (`schema_version: 1`); `props` `ref_reparent` route retains `target` so older plugins fall back to opening the reading task; Bob Refs gates `⌘⇧M` / `Reparent…` cleanly or shows an upgrade hint if an older `bob` rejects `reparent` |

---

## 6. Recommended Solution & Phased Implementation Roadmap

### Summary of Recommended Architecture

1. **Layer 1 — Ref-aware move engines (Rust + JS twin + shared vectors):** Extend `plan_task_move` and `planTaskMoveAcrossFiles` so moving any uniquely claiming `#task #ref` task atomically updates `parent: "[[<dest>]]"` byte-preservingly in its ref note and ensures the managed embed is healthy. This immediately fixes `Ctrl+Shift+M`, Obsidian Inbox Routing, `bob task move`, `bob task restore`, and all three `bob capture` move flows.
2. **Layer 2 — `bob ref reparent` (`bob-cli`):** Add `bob ref reparent <REF> <PARENT>` and `bob ref reparent -P <PARENT> <REF>...` backed by `resolve_show`, `parent_notes::resolve_parent`, and Layer 1 — with dry-run consequence previews, `parent_mismatch` repair, idempotency, trackerless-legacy support, optional `-F/--with-followups`, ready-into-blocked-project handling, shell completion, `bob __catalog` registration, and `schema_version: 1` JSON output. Never touches PDF bytes.
3. **Layer 3 — First-class UI surfaces:**
   - **Obsidian `bob-navigation-hotkeys`:** Fix `Ctrl+Shift+-` on ref notes to perform a real reparent (with restricted parent picker and in-place focus); teach `Ctrl+Shift+M` to work on a ref note's managed embed.
   - **Obsidian `bob-ledger-tools` + `bob-command-mode`:** Make Ref Card `=` → **Lives under** a live editing stage with consequence preview (reusing `298aa`), add clickable `parent_mismatch` repair, and add `Reparent this reference` to Command Mode's `FOR THIS NOTE`.
   - **Bob Mac Capture (`Bob Refs`):** Add the `⌘⇧M` **Reparent Card** (`RefsReparentCardView`) and `⌘K` **Reparent…** action reusing `CaptureRefFileUnder` + `bob ref reparent -d/-o -f json`.

### Suggested Delivery Phases

| Phase | Repo(s) | Scope | Value delivered |
| --- | --- | --- | --- |
| **Phase 1: Core Move Invariant** | `bob-cli`, `bob-plugins` | Shared `ref_reparent` test vectors; Rust `plan_task_move` + JS `planTaskMoveAcrossFiles` byte-preserving `parent:` & embed sync; additive `reparented_refs` reporting + Obsidian toast/cache invalidation | Immediately eliminates `parent_mismatch` across **all 7 existing move flows** (`Ctrl+Shift+M`, Inbox Routing, `bob task move`, `bob task restore`, `bob capture`) |
| **Phase 2: `bob ref reparent` CLI + Catalog** | `bob-cli`, `bob-plugins` (`bob-command-mode`) | Implement `bob ref reparent` (single + `-P` bulk, `-d` consequence preview, `-f json`, `-o`, `-F`, repair/idempotency, trackerless legacy, ready-into-blocked, completion); add `ref-reparent` + `parent-note` slot to `bob __catalog`; add `FOR THIS NOTE` row in Command Mode; update doctor/props messages | Full terminal, script, and Obsidian Command Mode (`:`) support |
| **Phase 3: Obsidian Ref-Note Ergonomics** | `bob-cli` (`props`), `bob-plugins` (`bob-navigation-hotkeys`, `bob-ledger-tools`) | Fix `Ctrl+Shift+-` on ref notes (restricted picker + real reparent in place); enable `Ctrl+Shift+M` on managed embeds; upgrade Ref Card `=` → **Lives under** to a live stage (`route: "ref_reparent"`) with consequence preview | Effortless, footgun-free reparenting directly from any reference note |
| **Phase 4: Bob Mac Capture (`Bob Refs`)** | `bob-mac-capture` | Add `RefsReparent` decoding/fetcher in `RefsCore`; add `RefsReparentCardView`, `⌘⇧M` shortcut, and `⌘K` `Reparent…` action in `BobMacCapture` | Reparent references directly from Highlights without switching to Obsidian |
| **Phase 5: Archived Refs & Reading Board *(Optional Polish)*** | `bob-cli`, `bob-plugins` | Add archive-to-archive (`done/<old>_done.md` → `done/<dest>_done.md`) reparenting in `bob ref reparent`; optional Reading Board context-menu / `m` reparent action | Completes reparenting for finished/archived references and Reading Board triage |

### Decisions to Confirm Before Planning

1. **Blocked-project policy in CLI / Bob Refs:** Confirm whether reparenting an unlinked Ready `[ ]` ref task into a blocked project should succeed by marking it `[?] #prj_is_blocked` (recommended for seamless `mac_inbox` triage from Bob Refs), or strictly refuse like `bob task move`.
2. **Archived (`done/`) references in V1 vs. Phase 5:** Confirm whether reparenting finished/archived references should land in V1 or stay in Phase 5 after live/unarchived/legacy refs ship.
3. **Bob Refs commit speed:** Confirm whether Bob Refs `⌘⇧M` should invoke `bob ref reparent -o` (~150 ms local commit, pushed by background sync) or full online sync (3–8 s, matching `bob ref rename`).
