# Unified `<cmd+x>` Open/Closed Scope Toggle Across Task Pickers (`^links-closed-tasks`)

**Task:** `bob.md#^links-closed-tasks` — *"Make closed tasks only show when the `<cmd+x>` keymap is used! Make sure that all UX surfaces like this (in Obsidian and the capture panel) are consistent (i.e. use the same keymap, show a similar hint for the keymap, etc...)."*
**Repositories:** `bob-cli`, `bob-mac-capture`, `bob-plugins` (`bob-navigation-hotkeys`, `block-id-prompt`)
**Governing Decisions:** `decisions:mac-capture-is-a-thin-client`, `decisions:capture-keystrokes-have-latency-budgets`, `decisions:q-and-ctrl-bracket-mirror-esc`, `decisions:relation-equals-alias-and-flips`, `decisions:task-deps-are-depends-on-links`, `decisions:similar-tasks-are-a-settled-heads-up`, `decisions:bob-cli-releases-ride-a-daily-train`
**Date:** 2026-12-21

---

## 1. Executive Summary & Verdict

**Is this a good idea? Strongly yes — and the codebase audit shows the inconsistency is even wider than the task note anticipates.**

Across `bob-cli`, `bob-mac-capture`, and `bob-plugins`, closed and archived tasks are currently handled by **four incompatible interaction models** across **eight task-picker surfaces**:

1. **Strict `⌘X` Open ⇄ Closed toggle** — Mac Capture `/` (`Go To · Tasks`), plus Mac Capture `//` (`Go To · Notes`, Living ⇄ Archive).
2. **Hybrid `⌘X` toggle *plus* a silent auto-history backdoor** — Mac Capture `((` (`Task Wikilink`) already supports `⌘X`, *but* still invokes `loadClosedTaskHistoryIfNeeded()` whenever a typed query matches zero open tasks, silently mixing closed tasks back into the open view without `⌘X`.
3. **Hidden zero-match auto-load only (no `⌘X`)** — Mac Capture `~` / `~~` (`Relations`) and `&` (`Depends On`) pass `--open-first` and never expose `⌘X`; the only way to reach a closed task is to over-type a query until zero open tasks match.
4. **Always mixed in by default (no `⌘X`, no recency sort)** — Obsidian's Task Card `Links` (`l`) & `Linked from` (`⇧L`), Obsidian's `((` Task Wikilink Picker (`block-id-prompt`), Obsidian's inline `((` Prose Task Band (shared by 10 modal hosts across 4 plugins via `nav.api.proseField`), and Mac Capture's Pull-In Cancel Reason `((` LINK band.

In a mature vault where closed tasks outnumber open tasks by 5×–20×, mixing closed rows into default pickers degrades fuzzy search precision (a 2025 closed task can outscore an active task on a fuzzy hit), bloats tiny 3–5 row inline bands, breaks muscle memory between Mac Capture and Obsidian, and causes Mac Capture's Pull-In `((` band to serialize full vault history on every keystroke.

### Recommended Solution in One Paragraph

Establish one **Unified Open ⇄ Closed Scope Contract** across all **7 closed-capable task pickers** (Mac Capture `/`, `((`, `~`/`~~`, Pull-In `((`; Obsidian `Links`/`Linked from`, `((` modal, and `((` prose bands) — while retiring closed-task fallback from Mac Capture `&` (`Depends On`) to match Obsidian's open-only `Depends on` (`b`). Every in-scope surface starts strictly in **Open** mode (open tasks outside `done/`), retires silent zero-match auto-loading (`loadClosedTaskHistoryIfNeeded`), toggles strictly to **Closed** mode (done, cancelled, and `done/` archives, sorted newest close date/minute first via `order_closed_for_picker`) on `⌘X` (`Mod+X` in Obsidian: `⌘X` on macOS, `Ctrl+X` on non-macOS), preserves filter text, Tab-marks, direction flips, and sub-stages across toggles, always keeps `CURRENT` linked rows visible in Obsidian `Links`/`Linked from`, unifies copy on **Closed** / **Open** (retiring `"Completed"` for mixed Done+Cancelled lists), and pairs unmistakable ambient scope cues (tinted clickable `Closed` capsule, `Done Dec 20` / `Cancelled Oct 3` badges, consistent footer hints, and inviting `⌘X` empty states) with session-cached instant toggling.

---

## 2. Complete Cross-Surface Audit

Every task-picker and task-link UX surface across all three repositories falls into one of two categories: surfaces that currently expose closed tasks (or can validly target them), and surfaces that are intentionally open-only or non-picker heads-ups.

### 2.1 Surfaces Currently Exposing Closed Tasks (8 Surfaces Audited)

| # | Surface | Repo / Key Files | Trigger | Current Default | Current Closed Behavior | `⌘X` Today? | Recency Sort & Close Badge? |
|---|---|---|---|---|---|---|---|
| 1 | **Go To · Tasks** | `bob-mac-capture` (`CapturePickerPresentation.swift`, `TaskLinkPickerPresentation.swift`) + `bob-cli` (`candidates.rs`) | `/` | Open-only | Strict Open ⇄ Closed via `-C/--closed-tasks` | **Yes** (`Go To · Completed`) | Yes (`Closed Oct 3`) |
| 2 | **Draft Task Wikilink** | `bob-mac-capture` (`CapturePanelModel.swift`, `WikilinkTaskPickerPresentation.swift`) + `bob-cli` (`capture_task_wikilinks.rs`) | `((` in draft | Open-first (`-O`) | **Hybrid leak:** `⌘X` toggles closed-only, **and** `loadClosedTaskHistoryIfNeeded` silently merges closed rows on 0 open matches | **Yes** (`Link to Task · Completed`) | Yes on `⌘X` (`Done Oct 3`); **No** on auto-load (`Done`) |
| 3 | **Relation Picker** | `bob-mac-capture` (`CapturePanelModel.swift`, `DependencyPickerPresentation.swift`) + `bob-cli` (`candidates.rs`) | `~` / `~~` / `=` | Open-first (`-O`) | **Zero-match auto-load only** (`loadClosedTaskHistoryIfNeeded`); impossible to browse closed tasks on empty filter or when any open task matches | **No** (passes `⌘X` to Cut) | **No** (path/line order; no `closed`/`closed_at` in JSON; `Done` only) |
| 4 | **Pull-In Reason `((` Band** | `bob-mac-capture` (`CapturePanelModel.swift:9808`, `CapturePullInLinkBand.swift`) + `bob-cli` | `((` in Pull-In Cancel reason | **Mixed** (no `-O` flag!) | Calls `--links-only --task-links` without `--open-first`; ships all closed/archived rows on every 70 ms keystroke | **No** | **No** |
| 5 | **Obsidian Links / Linked from** | `bob-plugins` (`bob-navigation-hotkeys`: `304-relation-stage-view.js`, `410-picker-filter-and-render.js`, `426-picker-relation-stage.js`, `426b-relation-stage-view.js`, `450-picker-keydown.js`) | `Space l`, `Space L`, `Ctrl+Shift+L`, `+` chip | **Mixed** (`CLOSED` section + interleaved fuzzy results) | Always mixed; closed tasks outrank open tasks on better fuzzy scores. `Linked from` omits `done/` archives but keeps closed active-note tasks | **No** | **No** (path/line order; no close date parsed) |
| 6 | **Obsidian `((` Task Wikilink Modal** | `bob-plugins` (`block-id-prompt`: `031-task-wikilink-rules.js`, `032-task-wikilink-rank.js`, `087-task-wikilink-picker-modal.js`, `088-task-wikilink-picker-view.js`) | `((` in note prose (non-Pomodoro) | **Mixed** (`Completed history` section + interleaved fuzzy results) | Always mixed; closed tasks lead whenever their fuzzy score is higher (Pomodoro mode is already strictly open-only) | **No** | **No** (path/line order; `Done` / `Cancelled` without date) |
| 7 | **Obsidian `((` Prose Task Band (10 modal hosts)** | `bob-plugins` (`bob-navigation-hotkeys`: `189c/d/e-prose-task-*.js` + `block-id-prompt`: `132-plugin-task-links-api.js`) | `((` in Work/Schedule/Rotten/Cancel/Bank/Record/Property/Intention/Mail/Article modal fields | **Mixed** (3–5 visible slots!) | Uses `api.taskLinks` v1 which ranks open + closed + archived together; closed matches easily crowd out all 3 dense slots | **No** | **No** |
| 8 | **Dependency Picker (`&`)** | `bob-mac-capture` (`CapturePanelModel.swift`, `DependencyPickerPresentation.swift`) + `bob-cli` (`candidates.rs:2630`) | `&` / `.` | Open-first (`-O`) | **Zero-match auto-load only**; directly asymmetric with Obsidian's open-only `Depends on` (`b`)! | **No** | **No** |

### 2.2 Related Surfaces Confirmed Out-of-Scope (Must Stay Untouched)

| Surface | Repo | Reason Excluded |
|---|---|---|
| **Go To · Notes (`//`)** | `bob-mac-capture` | Already uses `⌘X` for Living ⇄ Archive notes (`Show Archive` / `Show Notes`); sibling precedent to keep aligned, not a task picker. |
| **Obsidian `Depends on` (`b`) & `Blocks` (`B`)** | `bob-plugins` (`290-local-task-items.js:328`) | Open-only by domain design (`!entry.open` skipped; only `CURRENT` retains existing closed links so they can be removed). |
| **Mac Capture `*`, `:`, `^`, `!`, `+`, `@route+`, `- :`/`- ^`** | `bob-mac-capture` + `bob-cli` | Domain operations only valid on open tasks (blocking, Pomodoro linking, completing, appending notes, moving into a new project). |
| **Obsidian `TaskWikilinkPickerModal` in Pomodoro mode (`((` under open Pomodoro)** | `bob-plugins` (`088-task-wikilink-picker-view.js:581`) | Pomodoro Task Links can only link open tasks; `⌘X` must stay disabled in `pomodoroMode`. |
| **Obsidian `TaskLinkPickerModal` (`[[note^^`)** | `bob-plugins` (`030-tasks-and-dependencies.js:724`) | Strictly open-only (`getOpenTasksInContent`). |
| **Mac Capture `Similar tasks` band** | `bob-mac-capture` + `bob-cli` | Passive settled heads-up (`decisions:similar-tasks-are-a-settled-heads-up`), not a picker; showing prior closed work is its purpose. |

### 2.3 Four Latent Bugs Discovered During Audit

1. **Silent backdoor in Mac Capture `((` (`CapturePanelModel.swift:15096`):** `loadClosedTaskHistoryIfNeeded` runs for `openPicker.source.dependencyDirection != nil || openPicker.source.isWikilinkTask`, so even though `((` already has `⌘X`, typing a query with no open matches silently fetches and merges closed tasks into the Open view — and they remain merged if you Backspace back to an open match!
2. **Broken `~~` (`relation_from`) closed-task filter in `bob-cli` (`src/native/capture_complete/candidates.rs:3270-3276`):** `relation_picker_order` filters `RelationDirection::From` with `is_editable_open_task(task) || is_relation_source_read_only(bob_dir, task)`. When `--closed-tasks` is passed, this **drops all editable closed tasks in active notes** (even though `src/native/capture/relations.rs:372-448` happily commits `~~note:closed-id` on active notes!) and returns **only disabled, unselectable read-only rows** (`done/` archives and daily notes)!
3. **Missing close-date ordering and wire fields on `relation_to`/`relation_from` `--closed-tasks` (`candidates.rs:3060-3084`):** Unlike `task_goto_candidates` and `capture_task_wikilinks::candidates`, `relation_candidates` never calls `order_closed_for_picker` and `RelationCandidate` lacks optional `closed` / `closed_at` fields.
4. **Unfiltered Pull-In `((` requests (`CapturePanelModel.swift:9808`):** Pull-In Cancel Reason `((` calls `bob capture-complete --links-only --task-links` without `--open-first`, transferring the full vault's closed/archived catalog on every debounced keystroke — directly at odds with `decisions:capture-keystrokes-have-latency-budgets` (<300 KB default payload budget).

---

## 3. Critique of the Plan & Justified Requirement Adjustments

The original task description is directionally spot-on, especially its insistence on **strict Open vs. Closed toggling** and **cross-surface consistency**. However, implementing it literally without auditing edge cases would leave subtle UX traps and cross-repo contradictions. Below are **eight justified adjustments (A1–A8)** called out explicitly.

### A1. Retire Silent Zero-Match Auto-Loading (`loadClosedTaskHistoryIfNeeded`)

- **Problem:** Mac Capture currently runs a background `--closed-tasks` fetch whenever a typed query matches zero open tasks on `((`, `~`, `~~`, and `&`, merging those closed rows into the Open list.
- **Critique:** This directly contradicts *"Make closed tasks only show when the `<cmd+x>` keymap is used"* and breaks user trust: a typo while searching open tasks (e.g., `retyr`) suddenly flashes unrelated closed tasks, and once merged they pollute subsequent queries until the picker closes.
- **Adjustment:** Delete `loadClosedTaskHistoryIfNeeded` entirely. When a typed filter yields 0 open matches, render a calm, actionable empty state pointing directly to `⌘X` (Section 4.3).

### A2. Never Hide Already-Linked Closed Tasks from `CURRENT` in Obsidian `Links` / `Linked from`

- **Problem:** Unlike Mac Capture (which inserts a single token into a draft), Obsidian's `Links` (`l`) and `Linked from` (`⇧L`) modals display two distinct sections: **`CURRENT`** (links already stored on the task, which `↵` removes and `⌃↵` relabels) and **`RESULTS`** (new candidates to add).
- **Critique:** Filtering `CURRENT` by the Open/Closed toggle would make an existing link to a closed or archived task (`follow-up of [[done/bob_done#^capture-star]]`) vanish from `CURRENT` by default, making it look unlinked and impossible to remove without toggling `⌘X`.
- **Adjustment:** **`CURRENT` is invariant across Open and Closed modes** (matching how Obsidian's `Depends on` stage already keeps closed prerequisites in `CURRENT` even though its candidate pool is open-only). `⌘X` filters only the candidate pool (`RESULTS`), and Tab-marked batch selections (`markedLines`) survive toggling Open ⇄ Closed so a user can mark both an open task and a closed task in a single batch commit.

### A3. Resolve the `&` (Depends On) Asymmetry — Recommend Making `&` Open-Only

- **Problem:** Today, Obsidian's `Depends on` (`b`), Obsidian's `Blocks` (`B`), and Mac Capture's `*` (`Blocks`) are all strictly **open-only**, whereas Mac Capture's `&` (`Depends On`) includes closed tasks via `--open-first` + auto-load.
- **Critique:** Adding a closed task onto `⛓️ **DEPENDS ON:**` never blocks the dependent (it creates an immediately satisfied dependency). Bob explicitly introduced `🪢 **LINKS:**` (`~` / `l`) for non-blocking historical relationships to completed/cancelled work (`docs/task-relations.md` §2). Offering closed tasks in `&` invites users to misuse dependencies when they mean a relation.
- **Adjustment (Recommended):** Make Mac Capture `&` strictly **open-only** (drop `loadClosedTaskHistoryIfNeeded` on `&`; do not add `⌘X` to `&`), aligning `&` with Obsidian `b`, `*`, and `B`. Keep `bob capture` CLI accepting hand-typed `&note:closed-id` so no existing script or workflow breaks.
  - *Clean alternative if Bryan intentionally wants closed prerequisites for lineage:* Add `.dependency` to `supportsClosedTaskScope` in Mac Capture, add `order_closed_for_picker` + `closed`/`closed_at` to `dependency_candidates` in `bob-cli`, **and** add `Mod+X` Closed scope to Obsidian's `Depends on` (`b`) stage so both clients stay 100% symmetric.

### A4. Cross-Platform Keymap (`Mod+X` in Obsidian) and Native Cut Safety

- **Problem:** The task specifies `<cmd+x>`. On macOS, `⌘X` is `event.metaKey`; on Linux (`athena`), there is no Command key. Meanwhile, `⌘X` is normally native Cut inside text inputs.
- **Critique:**
  1. In Obsidian, hardcoding `metaKey` breaks Linux/Windows sessions; conversely, binding `Ctrl+X` on macOS would shadow standard Emacs/Vim habits.
  2. In standalone picker modals, `⌘X` overriding Cut inside the ephemeral filter field is already accepted precedent in Mac Capture `/` and `((` (`docs/task-pickers.md:107`) — `Esc` clears the filter faster than `⌘A ⌘X` anyway.
  3. In inline `((` prose bands (Obsidian's 10 `proseField` hosts and Mac Capture's Pull-In Cancel Reason), the input is a real prose field where Cut matters — *however*, both `189e-prose-task-mode.js:273` and Mac Pull-In only keep the `((` band active when the caret is collapsed (`selectionStart === selectionEnd`)! When text is highlighted, the band is not active and native `⌘X` Cut works untouched.
- **Adjustment:**
  - **Mac Capture:** `⌘X` (`modifiers == .command`, ignoring key repeat) on `/`, `((`, `~`/`~~`, and Pull-In `((` (only while `pullInLink.isTasks && !pullInLink.isNaming` with a collapsed caret).
  - **Obsidian:** `Mod+X` (`event.metaKey && !event.ctrlKey && !event.altKey && !event.shiftKey` on macOS; `event.ctrlKey && !event.metaKey && !event.altKey && !event.shiftKey` on non-macOS, ignoring `event.repeat === true`), rendering `⌘X` on macOS and `⌃X` on non-macOS (matching `bob-navigation-hotkeys`'s `windowPrefixIsMacPlatform()` convention).

### A5. Unify Scope Terminology on "Closed" / "Open" (Retire "Completed" for Mixed Lists)

- **Problem:** Today Mac Capture `/` and `((` display `"Go To · Completed"`, `"Link to Task · Completed"`, `"⌘X Show Completed"`, and `"No completed tasks"`, **even though the list includes both Done `[x]` and Cancelled `[-]` tasks**. Meanwhile, `bob-cli` uses `--closed-tasks` / `closed` / `closed_at`, Obsidian's Links stage uses `CLOSED`, and Bryan's task says *"closed tasks"*.
- **Critique:** Calling cancelled tasks "Completed" is semantically wrong — when searching for a task cancelled last week, `"Show Completed"` actively misleads the user.
- **Adjustment:** Standardize every task-scope surface on **Closed** / **Open**:
  - Capsules & headers: `Go To · Closed`, `Link to Task · Closed`, `Links To · Closed`, `Linked From · Closed`, `🪢 Links · Closed`, `🔗 LINK · closed tasks`.
  - Footer hints: `⌘X Closed` (when in Open mode) ↔ `⌘X Open` (when in Closed mode).
  - Row badges keep specific outcome + date: `Done Dec 20` / `Cancelled Dec 18` (upgrading `/` from generic `Closed Oct 3` to `Done Oct 3` / `Cancelled Oct 3`).
  - Keep `//` (Go To Notes) as `Archive` / `Notes` (notes are archived, not closed).

### A6. Universal Partition, Recency-First Closed Ordering, and LG28 Preservation

- **Problem:** Today, only `bob-cli` `/` and `((` sort closed tasks newest-close-date first (`order_closed_for_picker`); `bob-cli` `~`/`~~` and all Obsidian JS pickers sort closed tasks by alphabetical note path/line and never parse close dates.
- **Critique:** In Closed mode, 90% of lookups target tasks closed today, yesterday, or this week. Alphabetical path order buries yesterday's work under years-old notes starting with `a*`.
- **Adjustment:** Adopt one canonical partition and ordering rule everywhere (pinned by shared test vectors):
  - **Strict partition:** `isClosedOrArchived(row) = !row.open || isDoneArchivePath(row.notePath)`. Open mode shows `!isClosedOrArchived`; Closed mode shows `isClosedOrArchived`. (`Open ∩ Closed = ∅`, `Open ∪ Closed = Vault`.)
  - **Closed ordering:**
    - Empty query: `#hide` last → dated before undated → `closed_on` desc (`YYYY-MM-DD`, `[completion::]` for Done else `[cancelled::]`) → same-day `closed_at` desc (`YYYY-MM-DDTHH:MM` on same day) → `note_path` asc → `line` asc.
    - Non-empty query: fuzzy match score desc → `#hide` last → same close-recency tie-breaker.
  - **Obsidian `Links` LG28 guard preserved:** Past daily-note meeting rows stay omitted on an empty query in Closed mode so finished calendar events don't flood the top of recently-closed work tasks, while typing a query finds them immediately.

### A7. Fix `~~` / `⇧L` (`Linked from`) Closed-Mode Eligibility

- **Problem:** `bob-cli`'s `relation_from` (`~~`) currently excludes editable closed tasks in active notes while including unselectable `done/` archive rows; Obsidian's `Linked from` (`⇧L`) includes editable closed tasks in active notes and excludes `done/` archives.
- **Adjustment:**
  1. Fix `bob-cli` `candidates.rs:3272` so `RelationDirection::From` admits editable closed tasks in active notes (matching `capture/relations.rs` and Obsidian `⇧L`).
  2. For `done/` archived and daily-note rows in `~~` Closed mode: **omit read-only notes from `Linked from` Closed mode** (matching Obsidian `⇧L`), because a read-only note can *never* author a new `LINKS:` line and thousands of disabled `done/` rows would drown out the ~20–100 genuinely editable closed tasks in active notes. (If a user wants to link *to* an archived task, `~` flips direction in one keystroke — and the empty state can note `Archived tasks are read-only · press ~ for Links To`.)
  - *Alternative:* Keep read-only rows in `~~` strictly sorted *after* all editable closed rows (never ahead of them on recency) with reason `read-only note · press ~ to flip`.

### A8. Session-Scoped Snapshot Caching in Mac Capture (`0 ms` Return Toggle)

- **Problem:** Today, `CapturePanelModel.togglePickerClosedTasks()` spawns a fresh `bob capture-complete` subprocess on *every* `⌘X` press — even when toggling `Open → Closed → Open` on the exact same unchanged draft!
- **Critique:** Returning to Open mode (or toggling back and forth while checking both pools) shouldn't pay subprocess latency twice.
- **Adjustment:** Extend `CaptureClosedTaskScopeState` to retain `openSnapshot` (already in hand on picker open!) and `closedSnapshot` (once fetched) for the current `(draftSnapshot, replacementRange, source)` session:
  - First `Open → Closed`: one async `--closed-tasks` fetch while holding current rows visible with the inline updating cue (per `decisions:capture-keystrokes-have-latency-budgets` claim 5: *"Hold, never blank"*).
  - `Closed → Open` (and any subsequent `⌘X` in the same unchanged session): **0 ms instant** from cached session snapshot!
  - In Obsidian, the in-memory `TaskWikilinkIndex` / Tasks cache makes every `Mod+X` toggle **< 2 ms instant**.

---

## 4. Interaction & Visual Design

### 4.1 Unified Scope Lifecycle

**Reader question:** *How does a picker's Open/Closed scope transition across `⌘X`, direction flips, sub-stages, Escape, and new sessions?*

```mermaid
---
title: "How does Open and Closed scope move through a picker session?"
accTitle: "Picker open and closed scope lifecycle"
accDescr: "A fresh trigger enters an active picker session starting in Open scope. Cmd+X or Mod+X toggles between Open and Closed while preserving filter text and Tab marks. Sub-stages, direction flips, and Mac reopen chips preserve the active scope. Accepting or closing ends the session so the next trigger resets to Open."
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 24
    wrappingWidth: 230
---
flowchart TD
  NEW["`**New trigger**<br/>Always starts Open`"]

  subgraph SESS["Active picker session (query and marks kept)"]
    direction TB
    OPEN["`**Open scope (default)**<br/>Open tasks outside done/`"]
    CLOSED["`**Closed scope**<br/>Done, cancelled, and done/<br/>newest close first`"]
    OPEN -->|"Cmd+X / Mod+X"| CLOSED
    CLOSED -->|"Cmd+X<br/>(cached)"| OPEN
  end

  KEEP["`**Scope preserved**<br/>Add ID, label card,<br/>~ flip, Mac reopen chip`"]
  DONE["`**Session ends**<br/>Accept or final Esc<br/>next trigger resets`"]

  NEW ==>|"open"| SESS
  SESS <-->|"enter / back out"| KEEP
  SESS -->|"commit or close"| DONE

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class OPEN focus
  class CLOSED decision
  class NEW,KEEP,DONE muted
  style SESS fill:none,stroke:#6B7280
```

*Caption: Every new picker opens in Open scope; `Cmd+X` / `Mod+X` toggles Open and Closed inside the session (with cached instant return), while sub-stages, direction flips, and Mac reopen chips preserve the active scope until the session ends.*

### 4.2 Complete State Transition Matrix

| User Action | Scope Behavior | Filter Text | Selection & Marks |
|---|---|---|---|
| Fresh trigger (`/`, `((`, `~`, `~~`, `Space l`, `Space L`) | **Always resets to Open** | Fresh seed query | First row selected; no marks |
| Press `⌘X` (`Mod+X` in Obsidian) | **Toggles Open ⇄ Closed** (ignores key repeat) | **Preserved** verbatim | Keeps `selectedKey` if present in new pool (e.g. `CURRENT` row), else selects first row; Obsidian `markedLines` **preserved** |
| Type / Backspace filter text | **Preserved** | Edited normally | Re-ranks within active scope only (never auto-switches!) |
| `Esc` with non-empty filter | **Preserved** | Cleared to `""` | Resets to top of active scope |
| `Esc` / `Ctrl+[` with empty filter | Dismisses picker (Mac Capture chip **retains** last scope; Obsidian modal closes) | Restored / discarded | Note: `Esc` never acts as a hidden "back to Open" step (`decisions:q-and-ctrl-bracket-mirror-esc`) |
| `Tab` on Mac Capture reopen chip | **Restores retained scope** | Restored | Reopens directly on retained scope |
| `~` / `=` direction flip (`~` ⇄ `~~`, `Links` ⇄ `Linked from`) | **Preserved** (`Links To · Closed` ↔ `Linked From · Closed`) | **Preserved** | Re-evaluates pool in flipped direction for active scope |
| Enter & `Esc` out of sub-stage (Add Block ID, Relation Label `⌃↵`) | **Preserved** (`pickerState()` / `returnPicker` carries `includesClosedTasks`) | **Preserved** | Returns cleanly to the list in the same scope |
| `⌘X` during Mac async fetch | Cancels/supersedes in-flight generation; flips `desiredIncludesClosedTasks` | **Preserved** | Holds current rows until settled (no blanking) |

### 4.3 Visual Craft & Cross-Surface Consistency

The design goal is **ambient clarity without visual clutter**: in default Open mode, nothing adds noise; in Closed mode, you can tell *within 100 milliseconds* that you are browsing closed history, even peripherally.

#### 1. Unmistakable Scope Indicator (Clickable + Keyboard-Driven)

- **Open mode (default):** Standard neutral scope capsule/header (identical calm chrome to today).
- **Closed mode (`⌘X` active):**
  - **Mac Capture full pickers (`/`, `((`, `~`, `~~`):** The filter-bar scope capsule morphs to `{Name} · Closed` with an `archivebox` SF Symbol and a subtle warm-amber tint (`Color.orange.opacity(0.14)` fill, `0.30` under Increase Contrast, crisp 0.5pt hairline border). Clicking the capsule toggles Open ⇄ Closed without stealing focus from the filter field.
  - **Obsidian modals (`Links`, `Linked from`, `((` Task Wikilink Modal):**
    - A compact **Scope Pill** sits inline on the right edge of the search bar (beside the task count) or header:
      - In Open mode: subtle quiet chip `Open` (or hidden when clean, showing only in Closed mode to avoid clutter — **recommended:** show a quiet clickable toggle chip `Closed · ⌘X` when in Closed mode with a warm-amber archival tint `.is-closed-scope` on the modal header/search hairline, and in Open mode keep the search bar serene while making the footer `⌘X Closed` chip clickable!).
      - In Closed mode: prominent, tasteful **`Closed`** pill (`background: color-mix(in srgb, var(--color-orange) 14%, transparent)`, `border: 1px solid color-mix(in srgb, var(--color-orange) 38%, transparent)`, `color: var(--color-orange)` or `--text-normal` under high contrast) right next to the title or inside the search bar, plus a subtle 1px tinted accent on the search-bar bottom border.
  - **Compact inline `((` prose bands (Obsidian `proseField` + Mac Pull-In):**
    - Open: `🔗 LINK · tasks` (count `1 of 42`)
    - Closed: `🔗 LINK · closed tasks` with a compact amber-tinted `CLOSED` pill and a subtle 2px left accent rule on the band header.

#### 2. Unified Footer Key Hints Across All 7 Surfaces

Every surface places the toggle hint in the same right-hand slot just before `esc`, flipping its label to describe the **action** pressing `⌘X` will take (matching Mac Capture's existing verb-first convention):

| Surface | Open Mode Footer Hint | Closed Mode Footer Hint |
|---|---|---|
| Mac Capture `/` (`Go To`) | `↑↓ Move · ↩ Open · ⌘↩ Open · ⌘X Closed · esc Clear / Cancel` | `… · ⌘X Open · esc Clear / Cancel` |
| Mac Capture `((` (`Task Wikilink`) | `↑↓ Move · ↩ Insert link · ⌘↩ Insert & Capture · ⌘X Closed · ⌃↩ Capture & Open · esc Clear / Cancel` | `… · ⌘X Open · ⌃↩ Capture & Open · esc Clear / Cancel` |
| Mac Capture `~` / `~~` (`Relations`) | `↑↓ Move · ↩ Link · ⌃↩ Relation · ~ Flip · ⌘X Closed · ⌘↩ Capture · esc Clear / Cancel` | `… · ⌘X Open · ⌘↩ Capture · esc Clear / Cancel` |
| Mac Capture Pull-In `((` Band | Header trailing: `↑↓ · ⇥ insert · ⌘X closed · esc` | `↑↓ · ⇥ insert · ⌘X open · esc` |
| Obsidian `Links` / `Linked from` (`l` / `⇧L`) | `↑↓ navigate · ⇥ mark · ↵ link · ⌃↵ with a relation · ~ flip · ⌘X closed · esc dismiss` | `… · ⌘X open · esc dismiss` |
| Obsidian `((` Task Wikilink Modal | `↑↓ move · ↵ insert link · ⌘X closed · esc clear · close` | `… · ⌘X open · esc clear · close` |
| Obsidian `((` Prose Task Band | Detail keycaps: `⇥ insert` `⌘X closed` (dense: header trailing `⌘X closed`) | `⇥ insert` `⌘X open` |

*(On non-macOS Obsidian, `⌘X` renders as `⌃X`. Clicking the footer `⌘X` hint group in Obsidian or Mac Capture also triggers the toggle without dropping input focus.)*

#### 3. Scannable Closed Row Anatomy

Every closed row across Mac Capture and Obsidian renders the same three cues:
1. **Status glyph:** `✓` / `[x]` (Done) or `✕` / `[-]` (Cancelled) in muted semantic color.
2. **Readable title:** Primary text at ~0.90 opacity (never washed out to unreadable grey — only genuinely *disabled* rows like ID-less `done/` archives dim to ~0.55!).
3. **Outcome + recency capsule:** `Done Dec 20` or `Cancelled Oct 3, 2025` (same year omits year; prior years include `, YYYY`, matching `TaskLinkPickerIndex.formattedScheduledDate`). Undated closed rows show `Done` / `Cancelled`. Archived `done/` rows retain their quiet `Archived` indicator (`archivebox` / muted pill).

#### 4. Zero-Dead-End Empty States

Replacing silent auto-loading makes empty states a first-class discovery moment:

- **Open mode, 0 matches for `"query"`:**
  - Title: `No open tasks match “query”`
  - Action line: `Press [⌘X] to search closed tasks · Esc clears` *(clickable `[⌘X]` pill; omits the `⌘X` suggestion only if `closedCount === 0` is already known)*
- **Closed mode, 0 matches for `"query"`:**
  - Title: `No closed tasks match “query”`
  - Action line: `Press [⌘X] to return to open tasks · Esc clears`
- **Closed mode, empty query, 0 closed tasks:**
  - Title: `No closed tasks`
  - Action line: `Completed and cancelled tasks appear here · Press [⌘X] for open tasks`
- **Compact `((` prose bands (0 matches):**
  - Open: `No open tasks match — ⌘X for closed, or esc`
  - Closed: `No closed tasks match — ⌘X for open, or esc`

#### 5. Accessibility & Motion

- **Live announcements:** Every toggle announces `"Showing closed tasks, N tasks"` / `"Showing open tasks, N tasks"` (and `"Loading closed tasks…"` during a Mac Capture cold fetch) via `AccessibilityNotification.Announcement` (macOS) and `aria-live="polite"` (Obsidian).
- **Reduce Motion / Increase Contrast:** Scope capsule tint transitions respect `accessibilityReduceMotion` / `prefers-reduced-motion: reduce` (instant swap) and strengthen border/fill contrast under Increase Contrast.

---

## 5. Alternatives Considered & Rejected

| Alternative | Why It Looks Tempting | Why We Reject It |
|---|---|---|
| **A. Open-only ⇄ All (Open + Closed)** instead of Open-only ⇄ Closed-only | Lets you search everything at once after pressing `⌘X`. | Reintroduces the exact fuzzy-noise problem once toggled, makes browsing recently closed tasks on an empty filter require scrolling past hundreds of open tasks, breaks parity with existing Mac Capture `/` and `((`, and contradicts Bryan's explicit note (*"toggle between filtering for only open tasks (the default) or only closed tasks"*). |
| **B. Three-state cycle (`Open → Closed → All`)** | Covers every preference. | Unpredictable muscle memory (requires counting presses to get back to Open; breaks binary toggle intuition where pressing `⌘X` twice is always a no-op). |
| **C. Keep zero-match auto-loading alongside `⌘X`** | Saves one `⌘X` press if a query happens to match zero open tasks. | Violates the core invariant (*"only show when `<cmd+x>` is used"*), fires unexpectedly on typos, silently mixes pools without recency sorting, and never helps when any open task shares a word with the closed task. |
| **D. Filter syntax (`is:closed` / `@closed`) instead of `⌘X`** | Keeps native `⌘X` Cut everywhere. | Far slower to type, pollutes the search query box, breaks Esc-to-clear semantics, and diverges from Mac Capture's established `⌘X` binding on `/`, `//`, and `((`. |
| **E. Persist Closed mode across picker sessions** | Remembers preference if doing bulk archival linking. | High-severity footgun: returning 20 minutes later and seeing zero open tasks looks like data loss. Always resetting to Open on a new session is safe and predictable. |

---

## 6. Technical Architecture & Implementation Blueprint

### 6.1 Three-Repository Contract Flow

**Reader question:** *How do `bob-cli`, `bob-mac-capture`, and `bob-plugins` share one open/closed partition and close-date ordering without duplicating grammar?*

```mermaid
---
title: "How do the three repositories share one closed-task contract?"
accTitle: "Three-repository closed-task architecture"
accDescr: "bob-cli owns the open and closed partition, close-date sort, and capture-complete JSON flags. bob-mac-capture consumes the JSON contract across four surfaces. bob-plugins mirrors the same partition and sort in Obsidian modals and prose bands."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 22
    wrappingWidth: 240
---
flowchart TB
  subgraph CLI["bob-cli (authority)"]
    direction TB
    PART["`**Partition & sort**<br/>is_closed_or_archived +<br/>order_closed_for_picker`"]
    WIRE["`**capture-complete JSON**<br/>-O open-first / -C closed-tasks<br/>closed and closed_at fields`"]
    PART --> WIRE
  end

  subgraph MAC["bob-mac-capture (thin client)"]
    direction TB
    MC_STATE["`**CaptureClosedTaskScopeState**<br/>Session cache + latest-wins<br/>no auto-history leak`"]
    MC_UI["`**Four Mac surfaces**<br/>/, ((, ~/~~, Pull-In ((<br/>Cmd+X + Closed capsule`"]
    MC_STATE --> MC_UI
  end

  subgraph OBS["bob-plugins (Obsidian JS)"]
    direction TB
    BIP["`**block-id-prompt**<br/>Parse closedOn / closedAt<br/>(( modal + api.taskLinks v2`"]
    NAV["`**bob-navigation-hotkeys**<br/>Links l / L stage +<br/>10 proseField (( hosts`"]
    BIP -->|"api.taskLinks v2"| NAV
  end

  WIRE ==>|"JSON contract"| MC_STATE
  PART -.->|"shared parity vectors"| OBS

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class PART,WIRE focus
  class MC_STATE,MC_UI,BIP,NAV outcome
  style CLI fill:none,stroke:#3B78C2
  style MAC fill:none,stroke:#2E7D4F
  style OBS fill:none,stroke:#2E7D4F
```

*Caption: `bob-cli` remains the single authority for the closed-task partition, recency ordering, and additive JSON fields; `bob-mac-capture` consumes that JSON thinly across four surfaces, while `bob-plugins` mirrors the same partition and sort under shared parity vectors.*

### 6.2 Phase 1 — `bob-cli` (Land First per `decisions:mac-capture-is-a-thin-client`)

1. **Upgrade `relation_candidates` (`src/native/capture_complete/candidates.rs` & `model.rs`):**
   - Add additive optional fields on `RelationCandidate`:
     ```rust
     #[serde(skip_serializing_if = "Option::is_none")]
     pub(crate) closed: Option<String>,
     #[serde(skip_serializing_if = "Option::is_none")]
     pub(crate) closed_at: Option<String>,
     ```
     Populated **only** when `closed_tasks == true` (keeping flagless and `--open-first` responses byte-identical, so `schema_version` stays `1` and no `!` breaking bump is required under `decisions:bob-cli-releases-ride-a-daily-train`).
   - When `closed_tasks == true`, order with `capture_dependency_tasks::order_closed_for_picker(&discovered.tasks, query)` instead of `relation_picker_order` + `.retain(...)`.
   - **Fix the `relation_from` (`~~`) closed-task bug:** Admit editable closed tasks in active notes (`!task.open && !is_relation_source_read_only(bob_dir, task)`), and omit read-only `done/` & daily-note rows in `RelationDirection::From` closed mode (or sort them behind editable rows if keeping disabled rows — see Open Question Q3).
2. **Align `&` (`dependency_candidates`):**
   - Under recommended Adjustment A3 (make `&` open-only in Mac Capture), `dependency_candidates` keeps existing CLI `-O` / `-C` compatibility untouched (no CLI break) — or, if Bryan opts to keep closed `&`, add `order_closed_for_picker` + optional `closed` / `closed_at` to `DependencyCandidate` identically.
3. **Shared parity vectors & latency guard:**
   - Extend `tests/fixtures/task_wikilinks/vectors.json` (mirrored in `bob-plugins`) with `closed_on` / `closed_at` extraction and `order_closed_for_picker` tie-break vectors (done vs. cancelled, same-day `closed_at` minutes, mismatched `closed_at` day ignored, undated last, `#hide` last, `done/` archive partition).
   - Run `scripts/dev/bench_capture` before and after per `decisions:capture-keystrokes-have-latency-budgets` (expecting neutral on `~`/`~~`/`((` and a large payload/latency improvement on `--links-only --task-links --open-first`).
4. **Documentation & Decision Record:**
   - Update `docs/capture.md` (relation `--closed-tasks` sort + `closed`/`closed_at` fields; Pull-In `--open-first`/`--closed-tasks`) and `docs/task-relations.md` (Rules 7–8: Links/Linked-from open default + `⌘X` Closed toggle).
   - Author a new architecture decision record (e.g. `decisions:closed-tasks-use-cmd-x-scope-toggle`) so every future task picker inherits this rule automatically.

### 6.3 Phase 2 — `bob-mac-capture`

1. **`CapturePickerSource` (`Sources/CaptureCore/CapturePickerPresentation.swift`):**
   - Extend `supportsClosedTaskScope` to return `true` for `.taskGoto`, `.wikilinkTask`, `.linksTo`, and `.linkedFrom`.
   - Unify `scopeCaption(includesClosedTasks:)` to `"Go To · Closed"`, `"Link to Task · Closed"`, `"Links To · Closed"`, `"Linked From · Closed"`.
   - Unify `coreKeyHintItems` to include `("⌘X", includesClosedTasks ? "Open" : "Closed")` on all four full pickers (keeping `~`/`~~` compact enough for single-line `ViewThatFits`).
   - Add actionable empty-state factories (`noOpenMatches(query:suggestClosed:)`, `noClosedMatches(query:)`, `noClosedTasks`).
2. **`CaptureClosedTaskScopeState` (`Sources/CaptureCore/CaptureClosedTaskScopeState.swift`):**
   - Add session-scoped `cachedOpenSnapshot` and `cachedClosedSnapshot` so toggling back to a previously fetched scope in the same unchanged session is **0 ms instant** without spawning `bob`.
3. **`CaptureKeyCommandRouter.swift` & `CapturePanelModel.swift`:**
   - Route `KeyCode.x` with `.command` to `.togglePickerClosedTasks` whenever `context.pickerSourceSupportsClosedTaskScope` is true (replacing the hardcoded `pickerSourceIsTaskGoto || pickerSourceIsWikilinkTask` check), and to a Pull-In link-band toggle when `pullInLinkBandVisible && pullInLink.isTasks && !pullInLink.isNaming`.
   - **Delete `loadClosedTaskHistoryIfNeeded` and `cancelClosedTaskHistoryLoad`.**
   - Update `handleRelationLiveFlip` (`~` ⇄ `~~`) to preserve `includesClosedTasks` (carrying the toggle into the flipped direction's fetch and state!).
   - Update `startClosedTaskScopeFetch` to pass `openFirst: !request.includesClosedTasks` for `((`, `~`, `~~` (and preserve `dependencyOwner` on `~`/`~~`!) and use `Self.dependencyPickerIndex(..., includesClosedTasks:)` for relations.
   - Update `schedulePullInLinkFetch` (`CapturePanelModel.swift:9808`) to pass `openFirst: !pullInLink.includesClosedTasks` and `includeClosedTasks: pullInLink.includesClosedTasks` (gracefully falling back on older `bob` if `--open-first` / `--closed-tasks` is unsupported).
4. **Presentation & Views (`DependencyPickerPresentation.swift`, `TaskLinkPickerPresentation.swift`, `WikilinkTaskPickerPresentation.swift`, `CapturePickerView.swift`, `CapturePullInLinkBand.swift`):**
   - Add `includesClosedTasks: Bool` to `DependencyPickerIndex`; render `Done Dec 20` / `Cancelled Oct 3` capsules (from `candidate.closed`) plus `Archived` badge on `done/` rows, and use one `Closed` section on empty filter in Closed mode.
   - Upgrade `TaskLinkPickerIndex` (`/`) closed row chip from `Closed Oct 3` to `Done Oct 3` / `Cancelled Oct 3` for consistency.
   - Style the filter-bar scope capsule in `CapturePickerView.swift` with the warm-amber `Closed` tint + `archivebox` glyph + click-to-toggle button action (preserving filter focus).
   - Style `CapturePullInLinkBand.swift` header (`LINK · closed tasks`) + trailing `⌘X closed` / `⌘X open` hint.
5. **Verification (per `bob-mac-capture/AGENTS.md`):**
   - Run `just portable-check`, best-effort Mac scratch build + `just typecheck-tests`, `Scripts/macos-ci-check`, and watch exact-SHA macOS CI to green.

### 6.4 Phase 3 — `bob-plugins` (`block-id-prompt` & `bob-navigation-hotkeys`)

1. **Shared pure helpers (pinned to `bob-cli` parity vectors):**
   - Close-date extraction: `extractTaskCloseDates(rawLine, status)` mirroring `capture_dependency_tasks::closed_on_for` + `closed_at` (valid `YYYY-MM-DD` from `[completion::]` for Done / `[cancelled::]` for Cancelled; valid `YYYY-MM-DDTHH:MM` `[closed_at::]` only when its date matches `closed_on`).
   - Strict partition: `isClosedOrArchivedTask(row)` (`!row.open || isDoneArchivePath(row.notePath)`).
   - Recency comparator: `compareClosedTasksNewestFirst(a, b)` matching `order_closed_for_picker`.
   - Short date formatter: `formatShortCloseDate(isoDate, now)` (`Dec 20` / `Oct 3, 2025`).
   - Platform toggle helper: `isClosedScopeToggleKeydown(event)` (`Mod+X`, ignoring `event.repeat`, `isComposing`, and extra modifiers) + `closedScopeKeycapLabel()` (`⌘X` on macOS, `⌃X` elsewhere).
2. **`block-id-prompt` (`((` Task Wikilink Modal & `api.taskLinks` v2):**
   - `031-task-wikilink-rules.js`: parse `closedOn` and `closedAt` on every row in `parseNoteTaskRows`; add `isClosedOrArchived`.
   - `032-task-wikilink-rank.js`: add `orderClosedWikilinkTasks(rows, query)` matching `bob-cli`'s `order_closed_for_picker`.
   - `087-task-wikilink-picker-modal.js`: add `this.showClosed = Boolean(pickerState?.showClosed)` (always `false` when `this.pomodoroContext` is set); persist `showClosed` in `pickerState()`; bind `Mod+X` in `handleKeydown` (blocked when `pomodoroContext != null`) to flip `this.showClosed`, keeping `this.query` and updating selection/live announcement; wire clickable scope pill & footer hint.
   - `088-task-wikilink-picker-view.js`: filter pool by `showClosed` (strict partition), render single `Closed` section (or flat recency-ranked list) with `Done Dec 20` / `Cancelled Dec 18` badges, add `⌘X closed` / `⌘X open` footer hint (omitted in Pomodoro mode), render inviting `⌘X` empty states, and add `.is-closed-scope` styling in `styles.css`.
   - `132-plugin-task-links-api.js`: bump `api.taskLinks.version` to `2`. `session.rank(query, options)` accepts `{ scope: "open" | "closed" }` (defaulting to `"open"` — instant open-only safety!), returns `{ rows, total, closedCount, openCount, scope, indexing }`, and exposes `closedOn`, `closedAt`, `closedLabel` on each row.
3. **`bob-navigation-hotkeys` (`Links` / `Linked from` & all 10 `proseField` `((` hosts):**
   - **Links / Linked from (`304`, `305`, `410`, `426`, `426b`, `427`, `450`):**
     - Extract `closedOn` / `closedAt` in `relationStageCandidateFromEntry` and `normalizeStageCacheTask` (reading `task.originalMarkdown` from Tasks cache with zero extra disk I/O).
     - Track `this.relationStageShowClosed = false` on `BulletPropertyPickerModal`; reset to `false` on fresh open, **preserve** on `flipRelationStageDirection()` (`~`) and when returning from Relation Label (`⌃↵`) or Add Block ID sub-stages.
     - Keep `CURRENT` rows unfiltered; filter candidate pool strictly by `showClosed`; in Closed mode sort newest-close-date-first (preserving LG28 empty-query daily guard) and show `Done Dec 20` / `Cancelled Dec 18` badges.
     - Keep `markedLines` intact across `Mod+X` toggles so multi-select batches can span open and closed targets.
     - Intercept `Mod+X` in `450-picker-keydown.js` when `this.relationStage && this.stage === "value"` (before generic handlers); add `⌘X closed` / `⌘X open` footer hint, header `Closed` pill (clickable), and inviting empty state.
   - **Inline `((` Prose Task Mode (`189c`, `189d`, `189e`):**
     - Track `scope = "open"` per open `((` session (resets on `close()`); detect `api.version >= 2` (fail-open to v1 if older `block-id-prompt`).
     - Handle `Mod+X` in `189e-prose-task-mode.js` when `open && stage === "list"` (never in `stage === "name"`, and caret is guaranteed collapsed whenever `((` band is open).
     - Render `🔗 LINK · closed tasks` + tinted `Closed` pill + `⌘X closed` / `⌘X open` keycap in `189d-prose-task-band.js`. This automatically upgrades all **10 `proseField` hosts** across `bob-navigation-hotkeys`, `bob-ledger-tools`, `bob-mail`, and `bob-articles`!
4. **Verification (per `bob-plugins/AGENTS.md`):**
   - Run `npm run build`, `npm run validate`, unit tests covering parity vectors + keymaps + `CURRENT` preservation + Tab-marks + `proseField` hosts, real-Obsidian E2E coverage, and `bob plugins sync`.

---

## 7. Open Questions for Bryan

Only three genuine product decisions need Bryan's confirmation before writing the implementation plan:

1. **Mac Capture `&` (Depends On) — open-only or `⌘X`?**
   - *Recommendation (A3):* Align Mac Capture `&` with Obsidian `Depends on` (`b`), making it open-only (since closed prerequisites never block and `~` Relations own historical links; CLI still accepts hand-typed closed `&`).
   - *Alternative:* Add `⌘X` closed-task toggling to *both* Mac Capture `&` and Obsidian `b`.
2. **Scope terminology — unify on `"Closed"` or keep `"Completed"`?**
   - *Recommendation (A5):* Unify all surfaces (including Mac Capture `/` and `((`) on **`Closed`** / **`Open`** so Cancelled `[-]` tasks aren't mislabelled `"Completed"`, with per-row badges saying `Done Dec 20` / `Cancelled Dec 18`.
   - *Alternative:* Keep `"Completed"` on `/` and `((` and use `"Completed"` on the new surfaces too.
3. **`Linked from` (`~~` / `⇧L`) read-only `done/` archives in Closed mode:**
   - *Recommendation (A7):* Omit read-only `done/` archives from `Linked from` Closed mode (matching Obsidian `⇧L` today) so every row shown is an editable closed task that can actually author a `LINKS:` line, with an empty-state note (`Archived tasks are read-only · press ~ for Links To`).
   - *Alternative:* Include read-only `done/` archives in `~~` Closed mode sorted strictly *below* editable closed tasks with a `read-only · ~ flips` badge.

---

## 8. Recommended Solution

Execute this feature as a clean **3-phase cross-repo rollout** (`bob-cli` → `bob-mac-capture` + `bob-plugins` in parallel):

1. **Lock one strict binary contract** (`Open` default ⇄ `Closed` via `⌘X` / `Mod+X`, zero silent auto-loading backdoors, strict `is_closed_or_archived` partition, recency-first `order_closed_for_picker` sort everywhere, and `CURRENT` always visible in Obsidian `Links`/`Linked from`).
2. **Ship all 7 closed-capable surfaces together** so muscle memory never breaks between apps or contexts:
   - Mac Capture: `/`, `((`, `~`/`~~`, Pull-In `((` (with session snapshot caching for 0 ms return toggles and `--open-first` fixing Pull-In's payload bloat).
   - Obsidian: Task Card `Links` (`l`) & `Linked from` (`⇧L`), `((` Task Wikilink Modal (non-Pomodoro), and `((` Prose Task Band (`api.taskLinks` v2 covering all 10 modal hosts).
   - Keep `&` / `b` / `*` / `B` / `:` / `^` / `!` / `+` / Pomodoro `((` strictly open-only.
3. **Make the scope unmistakable and delightful:** unified `Closed` / `Open` copy, warm-amber clickable `Closed` scope capsule/pill, `Done Dec 20` / `Cancelled Oct 3` recency badges, consistent footer `⌘X Closed` / `⌘X Open` hints, zero-dead-end empty states inviting `⌘X`, and a new `decisions:` record preventing future pickers from drifting.
