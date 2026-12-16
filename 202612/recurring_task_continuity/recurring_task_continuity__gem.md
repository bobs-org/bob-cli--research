# Designing First-Class Recurring Tasks for Bob (`^better-recur`)

*Research & design proposal for `~/bob/bob.md#^better-recur` (including merged `^recur-task-anatomy`)*  
*Date: 2026-12-16*

---

## Executive Summary

Recurring tasks are currently **second-class citizens across all of Bob** for a single architectural reason: **Bob delegates recurring-task spawning to Obsidian Tasks (`obsidian-tasks-plugin` 8.7.0), which is strictly a single-line rewriter.** Because Obsidian Tasks rewrites only one line and knows nothing about Bob's task block anatomy, block IDs, relation graph, freshness fields, or CLI/Mac surfaces:

1. Completing a recurring task with Bryan's `"recurrenceOnNextLine": false` setting inserts the new open occurrence *above* the completed line — **leaving 100% of the task's children glued to the completed line**, where `bob task archive` later sweeps them into `done/`. That is why **0 of 24 open recurring tasks in `~/bob/` currently carry any child lines**, forcing multi-step routines like **Morning review** (`gtd_daily.md:13`, 431 chars) and **Email Jenika** (`recur.md:15`, 280 chars) into bloated single-line walls of text.
2. Obsidian Tasks strips `^block-id`, `[id::]`, and `[dependsOn::]` from the new occurrence while blindly cloning Bob-owned fields (`[fresh::]`, `[priority::]`, `[created_at::]`) — visible live in `dev.md:189` right now (`[fresh:: 2026-10-01]`).
3. Every non-Obsidian-Tasks surface in Bob — `bob capture !`, Bob Mac Capture `!`, `bob capture =x` Pomodoro closes, Task Card `x` (Cancel), relation closing labels, Successor Offer Close, and the Requirements Close Card — has had to **refuse or skip recurring tasks** (14+ guard sites across `bob-cli`, `bob-plugins`, and `bob-mac-capture`).
4. Worse, **`Ctrl+Enter` on a Pomodoro Task Link to a recurring task (`task-status-cycler/src/190-plugin-targets.js:472–519`) silently kills the recurring series** without spawning the next occurrence — directly contradicting the `REVIEW_RECURRING_TIER_NOTICE` hint (`Ctrl+Shift+Enter today`).

**Recommended Solution:** Replace Obsidian Tasks' single-line spawner with a **Bob-native Recurrence Engine** — one pure Rust authority in `bob-cli` (`src/native/task_recur/`) mirrored by a pure JS twin in `bob-plugins` under shared conformance vectors, while keeping **100% byte-compatible Obsidian Tasks `[repeat:: ...]` Dataview syntax on disk**. On top of that foundation:

- **Role-based Task Anatomy Split (no `#pin` clutter):** Standing series structure — pending `- [ ]` requirements and named drawers (`- **Runbook**`, `- **Template**`, `- **Info**`) — **moves** cleanly to the newly spawned occurrence `N+1`. Occurrence-local history — `- **Notes**` and loose notes, all five logs, Gmail wires, managed links, `#once` one-off requirements, and closed subtasks — **stays** on the closed occurrence `N`. Dropped (`[-]`) and carried (`[>]`) standing requirements leave their audit stubs on `N` while respawning clean as `[ ]` on `N+1`.
- **Immutable Occurrence IDs + Auto-Linked History Chain:** Closed occurrence `N` **keeps its block ID immutably** (so Pomodoro links, `DEPENDS ON` dependents, and `bob task archive` link repair work with zero cross-file rewrites); spawned occurrence `N+1` gets a fresh dated anchor `^<stem>-YYYYMMDD` and writes `🪢 **LINKS:** recurred from [[#^prev-id]]` (mirrored to `LINKED FROM:` by `bob task reconcile`). Auto-linking applies by default to **all non-checklist recurring tasks plus any `#gtd #pre`/`#post` row carrying an explicit `^block-id`**, keeping the 1,539 daily `Brush teeth`-class rows in `done/gtd_daily_done.md` lean.
- **Complete, Beautiful Lifecycle Gestures:** Fix transcluded `Ctrl+Enter` and unlock `bob capture !`, Mac Capture `!`, `=x`, and Close Card req audits; add **Skip this occurrence vs Stop repeating** on Task Card `x` (plus overdue fixed-cadence fast-forward); add **Task Card `r` (Repeat stage)** with live next-3-runs preview and `when done` toggle; add **Capture `%r<spec>`**; and render **date-focused chain chips (`↗ recurred from [✓ Dec 1]`)** plus quiet repeat-anatomy marks on standing drawers and `#once` requirements.

---

## 1. Empirical Baseline & Root-Cause Diagnosis

### 1.1 Vault Census (`~/bob/`, 2026-12-16)

Auditing every Markdown note across `~/bob/` (including `done/` archives, excluding `.obsidian/`, `_conflicts/`, and bank subscription alias links `[[subscriptions/...|🔁]]`) reveals how Bryan actually uses recurring tasks today:

| Metric | Live Vault Value | Architectural Implication |
| --- | --- | --- |
| Open recurring `#task` lines | **24** (`gtd_daily.md`: 21, `recur.md`: 2, `dev.md`: 1) | Small, high-value active set — every recurring task is touched frequently. |
| Open recurring tasks with **any child lines** | **0 of 24 (0%)** | Obsidian Tasks destroys children on completion, forcing multi-step runbooks onto 300–430 char single lines (`gtd_daily.md:13, 20, 27`, `recur.md:15`). |
| Open recurring tasks with a `^block-id` | **0 of 24 (0%)** | Obsidian Tasks strips `blockLink` on every spawn (`blockLink: ""`), making stable references impossible today. |
| Closed recurring `#task` lines | **1,597** (`done/gtd_daily_done.md`: 1,539; `gtd_daily.md`: 23; `done/recur_done.md`: 15; `done/cash_done.md`: 1; `done/needs_attn_tasks_done.md`: 1; `bank/`: 18 non-`#task` subscription rows) | **96.4%** of all recurring completions are daily `#gtd #pre`/`#post` checklist chores. Any design that bloats daily completions with duplicate drawers or thousands of auto-links will degrade vault hygiene and relation-index speed. |
| Closed recurring `#task` lines with child lines | **3 of 1,579** (`done/gtd_daily_done.md:1061, 1148`; `done/needs_attn_tasks_done.md:105`) | Two of the three are **per-occurrence timestamped notes** (`_2026-10-25_ — Kelly did this a few weeks ago!`, `_2026-10-26_ — Re-evaluate if this is really needed?`), proving that loose notes/Notes are occurrence-local history. |
| Distinct `[repeat:: ...]` rules across entire history | **11** (see below) | 100% of Bryan's rules sit cleanly inside standard daily/weekly/monthly/yearly/interval + `when done` grammar. |

**All 11 distinct recurrence rules ever written in `~/bob/`:**

| Count | Rule (`[repeat:: ...]`) | Fixed vs `when done` |
| ---: | --- | --- |
| 1,553 | `every day when done` | `when done` |
| 26 | `every week on Monday when done` | `when done` |
| 7 | `every month on the 1st` | fixed cadence |
| 6 | `every 28 days` | fixed cadence |
| 4 | `every 30 days when done` | `when done` |
| 2 | `every year when done` | `when done` |
| 1 | `every 3 months on the 1st Monday` | fixed cadence |
| 1 | `every January on the 2nd Monday` | fixed cadence |
| 1 | `every 3 months on the 1st Monday when done` | `when done` |
| 1 | `every January on the 2nd Monday when done` | `when done` |
| 1 | `every week on Sunday` | fixed cadence |

### 1.2 What Obsidian Tasks 8.7.0 Actually Does on Disk

Inspecting the installed `~/bob/.obsidian/plugins/obsidian-tasks-plugin/main.js` (v8.7.0) and `data.json` (`"taskFormat": "dataview"`, `"recurrenceOnNextLine": false`, `"removeScheduledDateOnRecurrence": false`, `"setCreatedDate": true`, `"setDoneDate": true`, `"setCancelledDate": true`):

- **`handleNewStatus` (`main.js`):** Checks `e.isCompleted()`, which in Tasks 8.7.0 is strictly `this.type === "DONE"` (so cancelling to `[-]` **never** spawns a next occurrence). When transitioning to `DONE`, it computes `p = this.recurrence.next(now)` using `rrule` plus month/year end clamping (`nextAfterMonths` / `nextAfterYears`), shifts `start`, `scheduled`, and `due` by their day offsets from the reference date (`due > scheduled > start`), and emits `[nextOccurrence, closedOccurrence]` (because `recurrenceOnNextLine: false`).
- **`createNextOccurrence` (`main.js`):** Copies every parsed Tasks property verbatim, sets `status` to `" "`, `blockLink: ""`, `id: ""`, `dependsOn: []`, `createdDate: today`, `doneDate: null`, `cancelledDate: null`. **Unknown inline Dataview fields remain inside `description` and are blindly cloned into the next occurrence** — which is why `dev.md:189` currently reads `[fresh:: 2026-10-01] [priority:: low]` on a task scheduled for `2027-10-25`, and why `decisions:task-lines-carry-birth-and-close-minutes` and `decisions:requirements-carry-their-birth-minute` had to ban `[created_at::]` on recurring tasks and their requirements.
- **Single-line blindness:** `gS` (`executeToggleTaskDoneCommand`) only rewrites line `L` into two lines `L` and `L+1`. Every indented line `L+2..end` stays beneath `L+1` (the **completed** line!). When `taskSettle` or `bob task archive` moves the completed block to `### Done & Canceled` and then `done/<note>_done.md`, **the entire task block travels to the archive and vanishes from the recurring task**.

### 1.3 Complete Audit of Current Recurring-Task Failures & Refusals Across Bob

| Surface | Code Location | Current Behavior | Impact |
| --- | --- | --- | --- |
| Obsidian `Ctrl+Enter` on task line | `task-status-cycler/src/180-plugin-editor-edits.js:351` | Delegates to Tasks; runs fragile `199f-tasks-command-instants.js` post-edit for `[closed_at::]` | **Destroys all children** on spawn; strips `^id`; clones stale Bob fields; 2+ undo steps |
| Obsidian `Ctrl+Enter` on Pomodoro Task Link (`[[recur#^id]]`) | `task-status-cycler/src/190-plugin-targets.js:472–519` | Calls `rewriteTaskLineForTranscludedSource` → local `[x]` fallback | **CRITICAL BUG: Silently kills the recurring task without spawning N+1!** |
| `bob capture !` & Mac Capture `!` | `bob-cli/src/native/capture/task_complete.rs:275`, `capture_completable_tasks.rs:36` | Refused (`RECURRING_DISABLED_REASON`); rows disabled & sunk to bottom | Cannot complete recurring tasks from CLI or Mac Capture |
| `bob capture =x` (Pomodoro close) | `bob-cli/src/native/task_complete/tree.rs:46` | Skips linked recurring tasks (`LeftOpenReason::Recurring`) | Linking a recurring task to a Pomodoro leaves it unclosed when the Pomodoro finishes |
| Task Card `x` (Cancel) | `bob-navigation-hotkeys/src/240-cancel-and-lanes.js:109`, `310-task-card-previews.js:592` | Refused (`"Recurring tasks are cancelled with Obsidian Tasks"`) | Cannot skip an occurrence OR end a series cleanly from Task Card |
| Relation labels (`superseded by`, `duplicate of`, `implemented by`, `verified by`) | `bob-cli/src/native/capture/relations_cancel.rs:230`, `relations_complete.rs:247`, `bob-navigation-hotkeys/src/241–242` | All refused on recurring sources | Cannot supersede an old recurring chore with a new one (as Bryan tried on `done/gtd_daily_done.md:1148`) |
| Requirements Close Card (`req_close`) | `bob-cli/src/native/task_complete/req_close.rs:468`, `task-status-cycler/src/198a-req-close-twin.js:269` | Skips recurring owners completely | No way to skip-once or carry an unfinished req when closing a recurring task |
| Successor Offer Close (`offer_close`) | `bob-cli/src/native/task_complete/offer_close.rs:310`, `task-status-cycler/src/089g-successor-offer-close.js:457` | Refused (`"recurring"`) | Cannot close a recurring task via offer-close |
| Task Card editing | `bob-navigation-hotkeys/docs/task-card.md` | No `r` (Repeat) stage exists | Must hand-type `[repeat:: ...]` or open Obsidian Tasks' mouse modal |
| Capture creation | `bob-cli/src/native/capture/cli.rs` | No `%r` directive exists | Cannot capture a recurring task cleanly from CLI or Mac Capture |
| Overdue fixed-cadence catch-up | `decisions:recurring-occurrences-walk-when-due` | Must answer once per missed occurrence or manually reschedule | Painful after vacations or missed intervals |

---

## 2. Critique of `^better-recur` & Proposed Requirement Adjustments

Bryan's `^better-recur` task in `~/bob/bob.md` has **strong core instincts**:
- Merging `^recur-task-anatomy` ("Preserve task anatomy for recurring tasks!") back into `^better-recur` and retiring the earlier "pinned sub-bullets" framing was **the right architectural pivot** — Bob's Task Block Anatomy (`decisions:task-block-anatomy`) already classifies every line under a `#task` into a closed set of semantic roles, making manual per-bullet pinning (`#pin` / `📌`) unnecessary boilerplate.
- Auto-linking to the previously completed occurrence builds directly on Bob's existing `task-relations` (`LINKS:` / `LINKED FROM:`) infrastructure rather than inventing a second linking system.

However, a naive literal implementation of the two checkboxes would hit six serious traps. **Below are six explicit, justified adjustments to the requirements:**

| # | Original Assumption / Gap | Proposed Adjustment | Justification |
| --- | --- | --- | --- |
| **A1** | Implicitly assumes Obsidian Tasks still spawns occurrences and Bob patches up children/links afterward. | **Bob owns recurring spawning** (pure Rust authority + pure JS twin under shared conformance vectors), keeping 100% Obsidian Tasks `[repeat:: ...]` compatibility on disk. | Post-processing Tasks cannot fix `bob capture !`, Mac Capture `!`, `=x`, or transcluded Pomodoro closes; breaks single-step undo; and requires chasing Tasks' blind field cloning forever. |
| **A2** | "Preserve task anatomy" could be read as copying *every* child line forward to `N+1` (or keeping full copies on both `N` and `N+1`). | **Split anatomy by role (Series vs Occurrence) and *move* standing anatomy to `N+1`.** Standing reqs (`- [ ]` minus `#once`) and named drawers (all drawers except `Notes`) move to `N+1`; `Notes`/loose notes, all 5 logs, wires, links, `#once` reqs, and closed subtasks stay on `N`. | Copying logs or occurrence notes pollutes every future run forever. *Duplicating* standing drawers/reqs onto every closed `[x]` row would add ~20,000 boilerplate lines/year to `done/gtd_daily_done.md` and generate 365× `(💬 mentions)` spam on `LINKED FROM:` whenever a standing step links another task. |
| **A3** | "Auto-link to previously completed task" applied uniformly to every recurring task. | **Scope auto-linking to non-checklist recurring tasks + any `#gtd #pre`/`#post` row carrying an explicit `^block-id`** (configurable via `recur.auto_link`). | 96.4% (1,539 / 1,597) of closed recurring tasks are daily `#gtd #pre`/`#post` rows (`Brush teeth`, `Check weather`). Auto-linking all of them would mint ~5,100 block IDs/year, double `gtd_daily.md`, triple `done/gtd_daily_done.md`, and flood `bob-ledger-tools`'s live relation index with zero-value edges. Adding `^weekly-review` opts any checklist row right in. |
| **A4** | Unspecified block-ID ownership (risk of floating `^id` from closed `N` to open `N+1`). | **Immutable occurrence IDs:** closed `N` keeps its existing `^id` untouched; spawned `N+1` mints `^<stem>-YYYYMMDD`. | Moving `^id` onto `N+1` silently repoints today's struck Pomodoro link to next month's open task, prevents `DEPENDS ON` dependents from unblocking, breaks `LINKED FROM:` history across archives, and forces multi-file rewrites on close. Immutable IDs make single-file atomic close + `bob task archive` link repair work unmodified. |
| **A5** | No escape hatch for one-off requirements or per-occurrence drops under recurring tasks; no distinction from `^forever-tasks`. | **Add `#once` for one-off reqs (and named drawers), make `[-]` / `[>]` on standing reqs mean *skip-once / carry* (respawning fresh `[ ]` on `N+1`), and explicitly keep `^forever-tasks` (`bob.md:110`, sub-daily routines) out of scope.** | Without skip-once semantics, dropping a standing step during a vacation would silently shrink a recurring checklist forever. Without `#once`, adding a December-only req ("Include holiday bonus") would haunt January. |
| **A6** | Only lists auto-link + anatomy; leaves broken transcluded close, missing Skip/Stop, missing cadence editing, and missing Capture creation unaddressed. | **Include the high-leverage missing workflows** (as Bryan's 09:16 note invites): fix the transcluded-link silent-kill bug; unlock CLI/Mac/`=x` completion; add **Skip once vs Stop series** on Task Card `x` + overdue fast-forward; add **Task Card `r` (Repeat)**; add **Capture `%r`** (Phase 3); and add **date-focused chain chips + repeat-anatomy marks**. | These turn recurring tasks from a half-supported special case into a cohesive, joyful first-class workflow across all three repos. |

---

## 3. Detailed Design

### 3.1 Architecture: One Bob-Native Recurrence Engine, 100% Tasks-Compatible on Disk

Bob's proven architecture (`decisions:task-block-anatomy`, `decisions:task-reqs-are-met-with-their-task`, `decisions:mac-capture-is-a-thin-client`) puts **one pure Rust module as the behavioral authority**, backed by a **JSON conformance vector suite** copied byte for byte by pure JS twins in `bob-plugins`. We follow that exact pattern:

- **On-disk format stays 100% Obsidian Tasks Dataview format:** `[repeat:: every ...]`, `[scheduled:: YYYY-MM-DD]`, `[due:: ...]`, `[start:: ...]`, `[created:: ...]`, `[completion:: ...]`, `[cancelled:: ...]`. Obsidian Tasks' queries, dashboards, and plugins-off Markdown remain completely intact.
- **Rust authority (`bob-cli/src/native/task_recur/`):**
  1. `rule.rs` — Pure calendar-date recurrence parser & evaluator (`NaiveDate`, zero timezone/DST drift!) covering the full documented Obsidian Tasks English recurrence grammar:
     - Daily & weekdays: `every [N] day(s)`, `every weekday`
     - Weekly: `every [N] week(s) [on <weekday-list>]`, `every <weekday-list>` (comma and/or `and` separated)
     - Monthly: `every [N] month(s) [on the <ordinal|last> [weekday]]` (with Tasks' exact month-end clamping: e.g., Jan 31 + 1 month → Feb 28/29, never skipping into March!)
     - Yearly: `every [N] year(s)`, `every <month(s)> [on the <ordinal|last> [weekday]]` (with Tasks' exact leap-day clamping)
     - Optional trailing `when done` (`base_on_today`), case-insensitive, whitespace-collapsed
     - **Shorthand parser** (shared by Task Card `r` and Capture `%r`): `d`, `wd`, `w`, `2w`, `28d`, `m`, `q`, `y`, `mon`, `mon,fri`, `1st`, `last fri`, plus optional `!` suffix for `when done` (e.g., `30d!` → `every 30 days when done`).
     - **Multi-date shifting:** Follows Obsidian Tasks' exact `Occurrence` rule: reference date priority `due > scheduled > start`; shifts every present date by its exact day delta from the reference date (respecting `removeScheduledDateOnRecurrence` from `.obsidian/plugins/obsidian-tasks-plugin/data.json`).
  2. `spawn.rs` — Pure task-block recurring transition planner: given `(note_contents, task_line, outcome [Done | Skip | Stop], today, close_minute, options)`, outputs the exact rewritten lines for closed `N`, spawned `N+1`, anatomy partition, minted block IDs, `recurred from` link, and diagnostics.
  3. **Conformance vectors (`tests/fixtures/task_recur/vectors.json`):** Covers every cadence family, leap years, month-end clamping, multi-date offsets, `when done` early/late completion, overdue fixed-cadence detection, anatomy splitting across all 7 roles, immutable ID minting & collision avoidance, auto-link scoping, and safe refusals.
- **Pure JS twin (`bob-plugins/plugins/bob-ledger-tools/src/` → exposed via `api.taskRecur` v1, consumed by `task-status-cycler` and `bob-navigation-hotkeys`):**
  - **Zero subprocess spawn latency on `Ctrl+Enter`** (instant synchronous planning inside Obsidian!) AND **works on Obsidian Mobile** too!
  - In `task-status-cycler`, completing a recurring task **no longer invokes `obsidian-tasks-plugin:toggle-done`**. Instead, it runs `api.taskRecur.planTransition(...)`, composes the result directly with `taskSettle` (`api.taskSettle`) inside **one atomic CodeMirror 6 transaction**, and then runs the normal post-close pipeline (`finalizeClosedTasks` for Pomodoro link retirement, dependent recovery, successor offers, and `]s` walk advance).
  - **One-keystroke Undo (`u`):** Undoing a recurring completion atomically reverses the closed `[x]`, the spawned `N+1`, the moved standing anatomy, the `recurred from` link, `[closed_at::]`, and the `### Done & Canceled` / `### Blocked` regrouping in a single undo step!

**Figure 1** shows how every recurring gesture routes through this single shared engine — including safe refusal on invalid/undated rules, Stop-series termination, and optional fast-forward catch-up when a fixed-cadence task is multiple cycles overdue.

```mermaid
---
title: "How do recurring gestures route through Bob?"
accTitle: "Recurring task gesture routing"
accDescr: "Decision tree showing how Done, Skip once, Stop series, and overdue catch-up route through the shared Bob recurrence engine."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 250
---
flowchart TD
  Q1{{"`**Which recurring gesture?**`"}}
  STOP["`**Stop Series [-]**<br/>Cancel Log · no respawn`"]
  Q2{{"`**Valid rule and date?**`"}}
  ERR["`**Refuse Safely**<br/>Name missing date or rule`"]
  Q3{{"`**Next date still past?**`"}}
  CATCH["`**Fast-Forward Option**<br/>Jump to future or step once`"]
  SPAWN["`**Atomic Close + Spawn**<br/>Split anatomy · link prev · settle`"]

  Q1 -->|"Stop series"| STOP
  Q1 -->|"Done [x] or Skip [-]"| Q2
  Q2 -->|No| ERR
  Q2 -->|Yes| Q3
  Q3 -->|"Yes (fixed)"| CATCH
  CATCH -.->|"chosen date"| SPAWN
  Q3 ==>|"No (future/today)"| SPAWN

  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414

  class Q1,Q2,Q3 decision
  class STOP,SPAWN outcome
  class ERR risk
```

*Caption: Every recurring close or cancel gesture enters Bob's shared recurrence planner so Done, Skip-once, Stop-series, invalid/undated guards, and fixed-cadence catch-up obey one contract across Obsidian, CLI, and Mac Capture (converging arrows into Atomic Close + Spawn mean "any").* *(Verified with `@mermaid-js/mermaid-cli@12.0.0`: 751.7×936 px, 86.8% PDF fit scale.)*

#### Clean Spawn Line Rules (Fixing Obsidian Tasks' Field Leaks)

When Bob builds the next occurrence line `N+1` from `N`:

| Field / Token | Closed Occurrence `N` | Spawned Occurrence `N+1` |
| --- | --- | --- |
| Status checkbox | `[x]` (Done) or `[-]` (Skip / Stop) | **`[?]`** if next earliest date `> today`, else **`[ ]`** (never stale `[*]`/`[/]`) |
| `[repeat:: ...]` | Preserved verbatim (keeps `bob stats` / `periods` accurate) | Preserved verbatim |
| `[scheduled::]` / `[due::]` / `[start::]` | Preserved as executed | Shifted to next occurrence date(s) |
| `[created::]` | Preserved | Set to `today` (`YYYY-MM-DD`) |
| `[completion::]` / `[cancelled::]` | Written (`today`) | Stripped |
| `[closed_at::]` | Written (`YYYY-MM-DDTHH:MM`, witnessed minute) | Stripped |
| `[fresh::]`, `[keeps::]`, `[unblocked::]`, `[created_at::]` | Preserved as recorded on `N` | **Stripped** (fixes the `dev.md:189` field-leak bug!) |
| `[id::]`, `[dependsOn::]` | Preserved on `N` (dependents unblock!) | **Stripped** |
| `#prj_is_blocked`, `#awaiting_reply` | Preserved / handled by normal close | **Stripped** (reconcile re-derives `#prj_is_blocked` if project is blocked) |
| `[priority::]` | Preserved | Preserved if explicitly set (or stripped only when none; note `dev.md:189` is flagged by `recurring_stale_fields` if desired) |
| `[type::]`, user tags (`#gtd`, `#pre`, `#off`, etc.) | Preserved | Preserved |
| `^block-id` | **Kept immutably** (or minted as `^<stem>-YYYYMMDD` if auto-linking and previously ID-less) | Minted as **`^<stem>-YYYYMMDD`** when auto-linking applies, else omitted |

**Safe degradation for exotic rules:** If a hand-typed `[repeat:: ...]` value cannot be parsed by Bob's native grammar (for example, an unsupported bespoke `rrule.js` phrase), Bob **never guesses**: CLI/Capture refuses with an explicit diagnostic naming the rule, and Obsidian shows a clear notice pointing to Task Card `r` to fix it (or optionally lets the user fall back once). Likewise, an **undated** recurring task (no `scheduled`, `due`, or `start`) refuses with a clear notice (`"Add a scheduled date first (Ctrl+Shift+P)"`) instead of silently completing without respawning.

---

### 3.2 Task Anatomy Preservation: Role-Based Series vs. Occurrence Split

Because `decisions:task-block-anatomy` (`src/native/task_anatomy.rs`) already assigns every list line inside a `#task` block to one closed role across six writer zones, **the anatomy itself tells Bob what belongs to the recurring series and what belongs to the finished occurrence** — with zero `#pin` syntax needed in the common case!

#### Complete Disposition Matrix (All 7 Anatomy Roles)

| Zone | Anatomy Role | Closed Occurrence `N` | Spawned Occurrence `N+1` | Rationale |
| --- | --- | --- | --- | --- |
| **1** | **Cancel Log** (`❌ **CANCEL LOG**`) | **Stays** (+ new entry on Skip/Stop) | **Omitted** | Per-occurrence cancellation/skip history |
| **2** | **`DEPENDS ON` / `BLOCKS` / `MOVED` / `LINKED FROM`** | **Stays** (reconcile maintains mirrors; dependents unblock naturally) | **Omitted** | One-off blockers belong to `N`; `N+1` starts unblocked |
| **2** | **`LINKS`** (`🪢 **LINKS:**`) | **Stays** (preserves `N`'s link to `N−1` & any one-off links) | **Fresh `recurred from [[#^N-id]]`** (when auto-link applies) | Forms an immutable chain without duplicating other relations onto every occurrence (which would explode target `LINKED FROM:` counts) |
| **3** | **Standing Requirements** (`- [ ] ...` without `#once`) | **Moved off `N`** (keeps `done/` lean!) | **Moves cleanly to `N+1`** (preserving nesting, order, & req child notes) | Reqs are the standing checklist of the series; moving avoids 20,000 duplicate lines/year in `done/gtd_daily_done.md` and avoids duplicate `(💬 mentions)` backlinks |
| **3** | **Dropped (`[-]`) / Carried (`[>]`) Standing Reqs** | **Stays on `N`** (with Cancel Log / carry stub link!) | **Respawns fresh as `- [ ]`** on `N+1` (Cancel Log / carry stub stripped!) | Skipping or carrying a step *this time* records what happened on `N` without silently deleting the standing step from future runs. To remove a standing step permanently, delete the line (`dd`). |
| **3** | **One-Off Requirements** (`- [ ] ... #once`, any state) | **Stays on `N`** (met, dropped, or carried with `N`) | **Omitted** | Explicit, lightweight opt-out for ad-hoc requirements like `- [ ] Include holiday bonus #once` |
| **4** | **Loose Notes** (direct notes on zero-req task) | **Stays on `N`** | **Omitted** | By `decisions:task-block-anatomy`, loose notes are the implicit `Notes` drawer — occurrence-local scratchpad (matches `done/needs_attn_tasks_done.md:105`!) |
| **4** | **Gmail Wire** (`- [[mail/...\|✉️ ...]]`) | **Stays on `N`** | **Omitted** | Cloning a wire would keep the Gmail thread open and break archive-on-close (`decisions:gmail-reply-wait-is-a-tagged-hold`) |
| **4** | **Nested `#task` Subtasks** | Closed (`[x]`/`[-]`) subtasks **stay on `N`** | **Open** nested `#task` subtasks **move to `N+1`** (with notice) | Moving open subtasks prevents `bob task archive` from hitting an `open_subtask` hold on `N` (`docs/task-archive.md`)! |
| **5** | **`- **Notes**` Drawer** (case-folded `NOTES`) | **Stays on `N`** | **Omitted** | Every Bob writer (`@route+id`, `o` note, `bob task tidy`) automatically files ad-hoc notes on req-owning tasks into `- **Notes**`. It *must* be occurrence-local or captured occurrence notes would repeat forever! |
| **5** | **Named Drawers** (any drawer other than `Notes`, e.g., `**Runbook**`, `**Template**`, `**Info**`, unless `#once`) | **Moved off `N`** (unless tagged `#once`, which stays on `N`) | **Moves cleanly to `N+1`** verbatim (preserving checklists, copy chips, links, & order!) | Named drawers are deliberate structured reference sections owned by the series (`decisions:drawers-keep-their-names`). Moving prevents `done/` bloat and `(💬 mentions)` explosion. |
| **6** | **Managed Logs** (`SCHEDULE`, `WORK`, `ROTTEN`, `REOPEN`) | **Stays on `N`** | **Omitted** | Per-occurrence execution history stays attached to the run it happened on |

*Edge case — standing requirement with occurrence-local child note:* If Bryan adds a timestamped note directly beneath a standing requirement (`- [ ] Verify Gusto hours` → `- *2026-12-01 09:05* — Kelly had 4h overtime`), Wait: should a child note under a standing req stay or move? Look at `decisions:task-block-anatomy`: a req's child notes stay with that req (e.g., explaining how to execute the step: `- Checking → Quicken QFX → default dates`). So child notes under a standing req move with that req; per-occurrence jottings belong in `- **Notes**`!

#### Concrete Before / After Example (Real Vault Task!)

Look how Bryan's real `recur.md` task transforms from a 280-char single-line wall into clean, idiomatic Bob anatomy:

**Before completing Dec 18 occurrence (in `recur.md`):**
```markdown
- [ ] #task Email #person/jenika for new meds! [repeat:: every 28 days] [created:: 2026-11-20] [scheduled:: 2026-12-18] ^jenika-meds-20261218
	- 🪢 **LINKS:** recurred from [[done/recur_done#^jenika-meds-20261120]]
	- [ ] Send refill request email
	- [ ] Confirm Walgreens text notification
	- [ ] Ask about 90-day supply #once
	- **Notes**
		- *2026-12-18 09:05* — Sent at 9am; asked for 90-day option.
	- **Template**
		- [Gmail thread](https://mail.google.com/mail/u/0/#sent/FMfcgzQbfpMSfGSchZTPfvqwwhWgvDNt)
		- `copy[template]: Hey Jenika. I should be due for a refill next week. Can you please submit a refill request (70mg Vyvanse) to the Walgreens in Cranford, NJ?`
	- 🗓️ **SCHEDULE LOG**
		- *2026-12-18 08:10 · 2026-12-18 → 2026-12-18* — bumped to afternoon
```

**After pressing `Ctrl+Enter` on 2026-12-18 (in ONE atomic CM6 transaction + `taskSettle`):**

In `### Blocked` (the newly spawned Jan 15 living series):
```markdown
- [?] #task Email #person/jenika for new meds! [repeat:: every 28 days] [created:: 2026-12-18] [scheduled:: 2027-01-15] ^jenika-meds-20270115
	- 🪢 **LINKS:** recurred from [[#^jenika-meds-20261218]]
	- [ ] Send refill request email
	- [ ] Confirm Walgreens text notification
	- **Template**
		- [Gmail thread](https://mail.google.com/mail/u/0/#sent/FMfcgzQbfpMSfGSchZTPfvqwwhWgvDNt)
		- `copy[template]: Hey Jenika. I should be due for a refill next week. Can you please submit a refill request (70mg Vyvanse) to the Walgreens in Cranford, NJ?`
```

In `### Done & Canceled` (the closed Dec 18 audit record — archived cleanly to `done/recur_done.md` 7 days later!):
```markdown
- [x] #task Email #person/jenika for new meds! [closed_at:: 2026-12-18T14:22] [repeat:: every 28 days] [created:: 2026-11-20] [scheduled:: 2026-12-18] [completion:: 2026-12-18] ^jenika-meds-20261218
	- 🪢 **LINKS:** recurred from [[done/recur_done#^jenika-meds-20261120]]
	- 🪢 **LINKED FROM:** [[#^jenika-meds-20270115]] (recurred from)
	- [ ] Ask about 90-day supply #once
	- **Notes**
		- *2026-12-18 09:05* — Sent at 9am; asked for 90-day option.
	- 🗓️ **SCHEDULE LOG**
		- *2026-12-18 08:10 · 2026-12-18 → 2026-12-18* — bumped to afternoon
```
*(Notice: the `LINKED FROM:` mirror renders live immediately via `bob-ledger-tools`'s live relation index and is persisted on disk by `bob task reconcile`. Seven days later, `bob task archive` moves `^jenika-meds-20261218` to `done/recur_done.md` and automatically rewrites Jan 15's `LINKS:` to `[[done/recur_done#^jenika-meds-20261218]]` and Dec 18's `LINKED FROM:` to `[[recur#^jenika-meds-20270115]]` — with **zero** changes to `bob task archive`!)*

And notice what happens to **`gtd_daily.md`'s 431-char **Morning review** or **Bank** chore** once standing reqs work:
- Bryan can split **Bank** into 4 clean, scannable `- [ ]` requirements under `- [?] #task #gtd #pre #browser **Bank** [repeat:: every day when done] [scheduled:: 2026-12-17]`.
- When he completes **Bank** each morning, those 4 standing reqs move to tomorrow's occurrence — and today's archived row in `done/gtd_daily_done.md` stays a **crisp 1-line `[x]` record** unless he dropped a step or wrote a note!

#### Why Reject `#pin` on Individual Loose Notes?
We considered adding a `#pin` tag to let a loose note bullet inside `- **Notes**` repeat. We recommend **against** `#pin` in v1 because:
1. Named drawers (`- **Info**`, `- **Runbook**`, `- **Template**`) already exist in Bob (`decisions:drawers-keep-their-names`), have capture shortcuts (`- #runbook`), have dedicated tray icons, and keep standing reference text cleanly separated from dated occurrence jottings.
2. `#pin` re-introduces inline tag clutter inside note prose, contradicting `decisions:task-block-anatomy`.
3. *Reopen trigger:* If Bryan repeatedly wants a single standing sentence without a named drawer header, `#pin` can be added additively later without breaking anything.

---

### 3.3 Auto-Linking & Immutable Occurrence IDs

#### Why Immutable Occurrence IDs (`^<stem>-YYYYMMDD`) Beat Floating Series IDs

| Concern | Design ID-B: Immutable Occurrence IDs **(Recommended)** | Design ID-A: Floating Series ID (`^pay-kelly` moves to `N+1`) |
| --- | --- | --- |
| Today's Pomodoro link (`~~[[recur#^id]]~~`) | **Already points to closed `N`** — zero cross-file rewrite | **Corrupted!** Points to next month's *open* task unless Bob rewrites today's daily note on every close |
| Dependents (`DEPENDS ON: [[recur#^id]]`) | **Unblock naturally** through existing recovery | **Stay blocked forever** because `^pay-kelly` is still open! |
| `LINKED FROM:` history chain | **Immutable forever**: `Nov ⇄ Dec ⇄ Jan ⇄ Feb` | Breaks on every subsequent close unless Bob rewrites prior occurrences in `done/` |
| `bob task archive` link repair | **Works unmodified**; zero duplicate-ID `-1`/`-2` collisions in `done/` | Every archived copy collides on `^pay-kelly` unless renamed on close |
| Single-file atomic Undo (`u`) | **Yes** — close touches only one note | **No** — cross-file edits cannot share one CM6 undo step |
| Stable external link to "the current run" | Not automatic (link points to the occurrence it referenced) | Supported — *but 0 of 24 open recurring tasks in `~/bob/` have a `^id` today anyway!* |

#### Occurrence ID Minting Algorithm (Pure & Deterministic)

When auto-linking applies to a closing occurrence `N` spawning `N+1`:
1. **Determine `N`'s ID:**
   - If `N` already carries a `^block-id` (e.g., `^pay-kelly` or `^pay-kelly-20261201`), **keep `N`'s ID untouched**.
   - If `N` has no `^block-id`, mint `^<slug>-<occ-YYYYMMDD>` (using Bob's existing block-ID slugifier, e.g., `^pay-kelly-salary-20261201`, where `occ-YYYYMMDD` is `N`'s reference date else `today`), deduplicated against both the current note and its paired `done/` archive (`-2`, `-3` if needed).
2. **Determine `N+1`'s ID:**
   - Derive `<stem>` by stripping any trailing `-YYYYMMDD` (or `-YYYYMMDD-K`) suffix from `N`'s ID (so `^pay-kelly` → stem `pay-kelly`, and `^pay-kelly-20261201` → stem `pay-kelly` — never accumulating `^pay-kelly-20261201-20270101`!).
   - Append `N+1`'s new reference date: **`^<stem>-<next-YYYYMMDD>`** (e.g., `^pay-kelly-20270101`), deduplicated (`-2`, `-3`) if a collision exists in the note or paired archive.
3. **Write the relation:**
   - Insert `- 🪢 **LINKS:** recurred from [[#^<N-id>]]` into Zone 2 of `N+1`!
   - Add named inverse pair **`("recurred from", "recurred to")`** to `src/native/task_relations/inverse.rs` and `bob-ledger-tools/src/145a-relation-inverse-phrase.js`!
   - Do **not** register `recurred from` as a cancel, complete, successor, or merge label — it is a pure historical relation! (Also hide `recurred from` from manual relation-picker default suggestions unless typed, or list it quietly so it doesn't clutter manual linking.)

#### Smart Auto-Link Scoping (Preventing Daily-Checklist Bloat)

Auto-linking triggers when **either**:
- The task is a **non-checklist recurring task** (lacks `#gtd #pre` / `#gtd #post` — e.g., everything in `recur.md`, `dev.md`, project recurring tasks, and `Quarterly review` / `Yearly review` in `gtd_daily.md`), **OR**
- The task is a `#gtd #pre`/`#post` checklist row that **explicitly carries a `^block-id`** (opt-in! Give `Weekly review` `^weekly-review` once and every future weekly review auto-links!).

Optional `config.yml` override:
```yaml
recur:
  auto_link: non_checklist # non_checklist (default) | all | explicit_id | off
```
*(Older `bob` builds ignore unknown top-level YAML keys, keeping mixed-host deploys safe.)*

---

### 3.4 Complete Lifecycle Gestures & High-Value Missing Functionality

Addressing Bryan's note (`bob.md:51`: *"think hard about what other functionality recurring tasks are missing and implement any objectively useful functionality it thinks of"*), here are the six concrete capabilities that earn their keep — and the gimmicks we deliberately leave out:

#### 1. Fix All Broken & Refused Completion Paths
- **Transcluded `Ctrl+Enter` on Pomodoro Task Links (`task-status-cycler/src/190-plugin-targets.js`):** Route recurring targets through `api.taskRecur.planTransition(...)` inside `vault.process` (composed with `settleComposedTargetContents`), then strike the Pomodoro Task Link and run successor recovery! **Eliminates the silent-kill bug completely.**
- **`bob capture !` & Bob Mac Capture `!` picker:** Remove `RECURRING_DISABLED_REASON`! Completing `@recur:jenika-meds-20261218!` from CLI or Mac Capture runs `task_recur::plan_transition`, preserves anatomy, auto-links, settles the note, and prints `✓ Completed “Email #person/jenika…” · next run Jan 15 (2027-01-15)`.
- **`bob capture =x` (Pomodoro close):** Remove the `LeftOpenReason::Recurring` skip in `task_complete::tree` for linked recurring tasks so closing a Pomodoro cleanly completes and respawns any recurring task worked inside it!
- **Requirements Close Card (`req_close`) on recurring owners:**
  - Un-skip **non-checklist** recurring owners so pending reqs appear on the Close Card before closing!
  - Recurring-aware Close Card actions:
    - `⌃X met` — meets the req (moves standing req to `N+1`; leaves `#once` req on `N`).
    - `⌃⇧X skip once` (on standing req) / `drop` (on `#once` req) — writes `[-]` + optional Cancel Log on `N`, while **respawning standing req fresh as `[ ]` on `N+1`**!
    - `⌃⇧T own task` (carry) — splits into its own one-off task with `[>]` stub on `N`, while **keeping the standing req fresh as `[ ]` on `N+1`**!
  - **Intentional fast-path for `#gtd #pre`/`#post` checklist chores:** Checklist rows bypass the Close Card (meeting pending reqs immediately in one `Ctrl+Enter`), preserving zero-friction morning `]s` walks even after Bryan breaks `Bank` or `Morning review` into standing reqs!

#### 2. Skip This Occurrence vs. Stop Repeating (Task Card `x` & Relation Cancel Labels)
Unlock Task Card `x` on recurring tasks! Pressing `x` opens a crisp **two-mode Cancel stage** with an optional reason field (logged to `❌ **CANCEL LOG**`):
- **Default (`Enter`): `Skip this occurrence`** — marks `N` as `[-]` with `[cancelled:: today]` + `[closed_at::]` + optional Cancel Log reason (e.g., `On vacation`), moves standing anatomy to `N+1`, spawns `N+1` on the next cadence date, auto-links `recurred from` (rendered as `[⊘ Dec 1 · skipped]`), and **advances the `]s` walk**!
- **Second choice (`S` or down-arrow): `Stop repeating (end series)`** — marks `N` as `[-]` with `[cancelled:: today]` + `[closed_at::]` + Cancel Log entry (`🛑 series ended · <reason>`), keeps all anatomy on `N` as final archive, preserves `[repeat:: ...]` so `bob stats` still classifies it accurately, and spawns **no** next occurrence!
- **Relation cancel labels (`superseded by`, `duplicate of`):** Unlock on recurring sources with **Stop repeating** semantics (with consequence preview: `⊘ ends recurring series “Acknowledge bank”`). Keep `merge_labels` (`merged into`) refused on recurring sources (`merge_source_recurring`), since merging a recurring cadence into another task is ambiguous.

#### 3. Overdue Fixed-Cadence Fast-Forward Catch-Up
When a fixed-cadence (non-`when done`) recurring task is multiple cycles overdue (e.g., `Pay Kelly salary` scheduled `2026-10-01` completed on `2026-12-16`), Bob's recurrence engine detects that `next_date <= today` (`2026-11-01`).
- In Obsidian (`Ctrl+Enter` / Task Card `x` Skip): show a clean inline choice/banner when `next_date <= today` — **`Step to Nov 1` (default `Enter`, for catching up missed runs) vs `Fast-forward to Jan 1` (`f`, skips missed cycles cleanly to the first date `> today`, logging `fast-forwarded past Nov 1, Dec 1` in a compact toast!)**.
- In CLI/Capture: default to stepping one occurrence (deterministic, lossless), with `--catch-up` / explicit reschedule option.

#### 4. Task Card `r` — Repeat Stage (Add / Edit / Remove Recurrence)
`r` is completely unbound on the Task Card (`docs/task-card.md`)! Adding a `Repeat` row (`r`) gives recurring tasks the same keyboard-first polish as Schedule, Priority, and Type:
- **Presets:** `Daily (when done)`, `Weekdays`, `Weekly (<today's weekday>)`, `Biweekly`, `Monthly (<day>)`, `Quarterly (1st Mon)`, `Yearly`.
- **Smart shorthand + live validation:** Typing `28d`, `30d!`, `mon,fri`, `1st`, `last fri`, or full Tasks English (`every 3 months on the 1st Monday`) parses live through `api.taskRecur.parseRule(...)` and displays a **live next-3-runs preview** (`↻ every 28 days · next: Jan 13 · Feb 10 · Mar 10`)! Invalid text never writes.
- **`w` toggle:** Flips fixed-cadence vs `when done` with plain-English subtext (*"counts from schedule"* vs *"counts from completion"*) and warns if removing `when done` on a `#gtd #pre`/`#post` row (matching `docs/date-marks.md` RN2).
- **Zero-lint onboarding:** Adding recurrence to an undated task automatically proposes/sets an initial `[scheduled::]` date (shown in preview) and strips `[fresh::]`, `[keeps::]`, `[unblocked::]`, `[created_at::]` in the same edit!
- **`Ctrl+D` on the Repeat row:** Cleanly strips `[repeat:: ...]` (*"Stopped repeating — kept as ordinary task"*).

#### 5. Capture `%r<spec>` Line-Owned Directive (CLI + Bob Mac Capture)
`%r` is completely unbound in Bob's `%` directive family (`decisions:capture-task-directives-are-line-owned`, where `%s`, `%z`, `%p`, `%f`, `%o`, `%c`, `%n`, `%t`, `%l` are taken).
- **Syntax:** Sits at either physical line edge, sharing the exact shorthand parser as Task Card `r`:
  - `%rd`, `%rd!`, `%rwd`, `%rw`, `%r2w`, `%r28d`, `%r30d!`, `%rm`, `%rq`, `%ry`, `%rmon`, `%rmon,fri`, `%r1st`, `%rlast`
  - Arbitrary full English via quotes: `%r"every 3 months on the 1st Monday"`
- **Schedule coordination:** Composes with `%s<N>` (explicit first occurrence date); if `%s` is omitted, defaults `[scheduled::]` to today (or next matching weekday/day-of-month when `%r` names one, shown in preview). Refuses `%f`, `%f0`, and `%p` on the same line (consistent with `decisions:fresh-confirms-at-birth`).
- **Thin Mac client (`decisions:mac-capture-is-a-thin-client`):** Zero Swift grammar parsing! `bob capture-complete` serves `%r` menu presets, `bob capture-parse` emits additive spans + preview (`↻ every 28 days · starts Dec 18`), and Bob Mac Capture renders it through the existing `%` directive wire!

#### 6. Lints, Tidy, & Raw-Click Safety Net
- **`bob freshness list` lints:**
  - `recurring_invalid_rule`: Open recurring task whose `[repeat:: ...]` fails Bob's parser (catches broken rules before they surprise at completion!).
  - `recurring_stale_fields`: Open recurring task carrying stray `[fresh::]`, `[keeps::]`, `[unblocked::]`, or `[created_at::]` (flags `dev.md:189` immediately!).
  - `recurring_orphaned_anatomy`: Soft warning when an open recurring task with 0 children sits adjacent to a same-title `[x]` row from today that holds standing reqs or named drawers (safety net if Bryan ever accidentally clicks a raw Obsidian Tasks checkbox outside Bob's hotkeys!).
- **`bob task tidy`:** Automatically strips stray `[fresh::]`, `[keeps::]`, `[unblocked::]` on open recurring tasks (joining `[created_at::]`, which tidy already drops!).

#### What We Deliberately Excluded (Avoiding Feature Creep)
- **Sub-daily "forever tasks" / habit counters** ("Drink 4oz water", "10 pushups"): That is `^forever-tasks` (`bob.md:110`), a fundamentally different counter/routine model — keep it cleanly separate.
- **Standalone `bob recur` CLI command tree:** Unnecessary CLI sprawl (`cli_rules.md`); `bob freshness list`, `bob query`, `bob capture`, and `bob task tidy` already cover reporting, creation, completion, and repair.
- **Streak counters stored as inline fields (`[streak:: 14]`):** Storing mutable derived counters on task lines fights Bob's "derived at read time" philosophy and adds line noise. Any future streak display can be computed read-only from the `recurred from` chain or `done/` history!
- **Hijacking Obsidian Tasks' native query-block mouse clicks:** Brittle against upstream Tasks DOM changes; Bob's keyboard/CLI/Mac surfaces cover Bryan's workflow, and `recurring_orphaned_anatomy` acts as a clean backstop.

---

### 3.5 Making It Beautiful: Visual Grammar & Obsidian Polish

Beauty in Bob (`decisions:task-block-anatomy`, `docs/date-marks.md`, `docs/task-relations.md`) means **calm, monochrome, high-signal typography with zero emoji noise**:

1. **Date-Focused Recurrence Chain Chips (High Impact!):**
   - Today, `relationFullTextFor` in `bob-ledger-tools/src/146-relation-chip-model.js` displays the target task's title on every relation chip. For a recurring task, every occurrence has the **exact same title**, so `↗ recurred from [✓ Pay Kelly salary! ↗ recur_done]` is redundant and noisy.
   - **Upgrade:** When a `LINKS` / `LINKED FROM` edge carries the `recurred from` label, render a **compact, date-anchored chip**:
     - Open task (`LINKS:`): `↗` `recurred from` **`[✓ Dec 1]`** (or **`[⊘ Dec 1 · skipped]`** when `N` was skipped `[-]`!), with tooltip: `Pay Kelly salary! · completed Dec 1, 2026 at 09:05 · done/recur_done.md` plus a 1-line preview of the newest note inside `N`'s `**Notes**` drawer if one exists!
     - Closed task (`LINKED FROM:`): `↙` `recurred to` **`[? Jan 1]`** (showing `N+1`'s status icon and scheduled date).
   - Clicking `[✓ Dec 1]` jumps straight to `N` (even after `bob task archive` moves it to `done/recur_done.md`!), turning the chain into an effortless **time-travel breadcrumb** across past runs!
2. **Visual Honesty for Standing vs. Occurrence Anatomy:**
   - Inside a **recurring** task block (`owner_recurring == true` in `task_anatomy.rs`), keep the exact monochrome `16×16` stroke-width `1.75` glyph family (`docs/task-anatomy.md`):
     - **Named drawers (`Runbook`, `Template`, `Info`)** wear the drawer tray with a tiny integrated loop/repeat notch (or subtle `↻` eyebrow pill at `0.76em` in `--text-faint` right of the drawer title) — visually separating **series drawers** from the occurrence-local **`Notes`** drawer!
     - **One-off requirements (`#once`)** render `#once` as a quiet, muted pill (`1×` / `once` in `--text-faint`), hiding raw `#once` at rest (revealing source on the caret line, matching `docs/task-anatomy.md`'s caret-reveal rule!).
   - Zero new colors; 100% legible in light mode, dark mode, forced-colors, and plugins-off plain Markdown!
3. **Task Card Recurring Header Context:**
   - When opening `Ctrl+Shift+P` on a recurring task, show both cadence and last-run context right in the header strip:
     - `↻ monthly · 1st · next Jan 1 · last ✓ Dec 1` (computed live from the `recurred from` relation index — zero stored state!).
   - Add the `r` **Repeat** row with its current spoken cadence (`monthly · 1st`) and subtle `Ctrl+D clears` hint.

---

## 4. Governing Decisions & Contract Touchpoints

This design respects Bob's existing decision corpus and proposes clean, narrow extensions where prior decisions explicitly scoped around Obsidian Tasks' limitations:

| Decision Record | Relationship to `^better-recur` |
| --- | --- |
| `decisions:task-block-anatomy` | **Honored verbatim.** Closed 7-role set and 6 zones stay unchanged; `recurred from` uses standard `LINKS:`/`LINKED FROM:` (no new row kind); optional display-only repeat indicator on standing drawers obeys the `16×16` monochrome stroke family and caret-reveal rule. |
| `decisions:drawers-keep-their-names` | **Honored verbatim.** Named drawers keep verbatim bold titles and move as standing series anatomy; case-folded `Notes` remains occurrence-local. |
| `decisions:recurring-occurrences-walk-when-due` | **Honored & strengthened.** Nine-tier walk and no-stamp rule stay unchanged; Task Card `x` **Skip once** cleanly resolves a landed `RECURRING` row and advances `]s` (`decisions:answering-advances-the-walk`). |
| `decisions:task-reqs-are-met-with-their-task` | **Extended (new decision record).** Un-skips non-checklist recurring owners on the Close Card with `skip once` / `carry` respawning standing reqs cleanly on `N+1`, and adds `#once` for one-off requirements. |
| `decisions:task-lines-carry-birth-and-close-minutes` | **Honored & simplified.** Closed occurrence `N` still gets `[closed_at::]` and spawned `N+1` stays date-only (`[created:: today]`), now written atomically in one transaction instead of `199f-tasks-command-instants.js`'s fragile post-Tasks second edit. |
| `decisions:requirements-carry-their-birth-minute` | **Honored.** Reqs under recurring owners remain plain in v1 (reopening only if `#once` reqs later want birth minutes). |
| `decisions:task-deps-are-depends-on-links` | **Honored.** Immutable occurrence IDs ensure dependents waiting on `N` unblock cleanly without rewrites. |
| `decisions:unblocked-tasks-are-offered` | **Honored.** Completing a recurring occurrence that unblocks dependents still offers successors through the existing picker. |
| `decisions:consumption-keeps-notes-and-recorded-time` | **Honored.** Retiring Pomodoro Task Links on recurring completion preserves authored notes and recorded session time. |
| `decisions:task-lanes-are-sticky` | **Honored.** Spawned `N+1` lands directly in `[?]` (if future-scheduled) or `[ ]` (if still due) without inheriting stale `[*]`/`[/]`. |
| `decisions:capture-task-directives-are-line-owned` & `decisions:fresh-confirms-at-birth` | **Extended in Phase 3.** `%r<spec>` joins the line-owned `%` directive family and refuses `%f`/`%f0`/`%p` on the same line. |
| `decisions:mac-capture-is-a-thin-client` | **Honored.** Zero Swift grammar work; Mac Capture gains recurring `!` completion and `%r` creation purely through Bob's JSON protocol. |
| `decisions:bob-cli-releases-ride-a-daily-train` | **Honored.** `%r` and unlocked recurring `!` are additive capture changes (no `!` breaking bump needed unless a retired syntax is introduced). |

---

## 5. Alternatives Considered & Rejected

| Alternative | Why Rejected |
| --- | --- |
| **Post-process Obsidian Tasks' output in `task-status-cycler`** | Leaves `bob capture !`, Mac Capture `!`, `=x`, and transcluded Pomodoro closes broken/refused; fragments undo across multiple edits; requires endless defensive stripping of Tasks-cloned Bob fields; cannot support Skip-once cleanly. |
| **Separate hidden series/template files in `.bob/` or frontmatter** | Breaks Bob's core principle that the plain Markdown note IS the single source of truth; introduces sync drift between template and live task; breaks Obsidian Tasks visibility. |
| **Explicit `#pin` / `📌` markers on every repeating child bullet** | High friction and visual clutter; duplicates information `task_anatomy` already captures; Bryan already pivoted away from this when merging `^recur-task-anatomy` into `^better-recur`. |
| **Copy standing drawers & reqs onto BOTH closed `N` and open `N+1`** | Bloats `done/gtd_daily_done.md` by ~15,000–20,000 duplicate lines/year and floods `LINKED FROM:` with 365× `(💬 mentions)` backlinks per referenced task. |
| **Auto-link every recurring task including `#gtd #pre`/`#post` rows** | Mints 5,000+ useless block IDs/year for `Brush teeth` and `Check weather`, tripling archive size and inflating the live relation index. |
| **Floating series `^block-id` (keep `^pay-kelly` on open `N+1`)** | Corrupts daily-note Pomodoro links, prevents dependents from unblocking, breaks archive `LINKED FROM:` mirrors, and prevents single-file atomic undo. |

---

## 6. Recommended Phased Implementation Roadmap

### Phase 1 — Core Recurrence Engine, Anatomy Split, Auto-Link & Universal Completion (MVP)
1. **Contract & shared vectors (`bob-cli`):** Write `docs/task-recurrence.md` and `tests/fixtures/task_recur/vectors.json` covering rule parsing, date arithmetic, multi-date offsets, anatomy split, immutable occurrence IDs, auto-link scoping, and safe refusals.
2. **Rust engine (`bob-cli/src/native/task_recur/`):** Implement pure `rule.rs` + `spawn.rs` + `("recurred from", "recurred to")` inverse pair.
3. **Unlock Rust completion paths:** Wire `task_recur` into `capture/task_complete.rs` (`bob capture !` & Mac Capture `!`), `capture_completable_tasks.rs`, `task_complete/tree.rs` (`=x` Pomodoro close), and `task_complete/req_close.rs` (non-checklist recurring owners).
4. **JS twin & atomic Obsidian completion (`bob-plugins`):** Add pure JS twin in `bob-ledger-tools` (`api.taskRecur` v1, passing 100% of shared vectors); switch `task-status-cycler` (`Ctrl+Enter` local, `completeTaskAtCursor`, AND transcluded Pomodoro Task Link completion!) from Obsidian Tasks to atomic 1-transaction `taskRecur + taskSettle`; wire `req_close` skip-once/carry semantics (bypassing `#gtd #pre`/`#post`).
5. **Beautiful chain chips (`bob-ledger-tools`):** Render date-focused `recurred from` / `recurred to` chips (`[✓ Dec 1]`, `[⊘ Dec 1 · skipped]`, `[? Jan 1]`) with note-preview tooltips.

### Phase 2 — Lifecycle Gestures, Task Card `r`, & Anatomy Polish
1. **Skip once vs. Stop series (`bob-navigation-hotkeys` + `bob-cli`):** Unlock Task Card `x` on recurring tasks (Skip once default vs Stop repeating); unlock relation `cancel_labels` (`superseded by`, `duplicate of`) as Stop series; add overdue fixed-cadence fast-forward prompt/option.
2. **Task Card `r` — Repeat stage (`bob-navigation-hotkeys`):** Presets, shorthand + full English parser, live next-3-runs preview, `w` `when done` toggle, automatic initial `[scheduled::]`, `Ctrl+D` remove, and `last ✓ <date>` header context.
3. **Anatomy marks (`bob-ledger-tools`):** Subtle repeat-tray indicator on standing named drawers under recurring tasks and quiet `#once` pill rendering with caret-reveal.

### Phase 3 — Capture `%r`, Lints, & Tidy
1. **Capture `%r<spec>` (`bob-cli` + thin Mac Capture):** Line-owned `%r` directive with completion menu, live preview, and default scheduling.
2. **Health backstops (`bob-cli`):** Add `recurring_invalid_rule`, `recurring_stale_fields`, and `recurring_orphaned_anatomy` lints to `bob freshness list`; teach `bob task tidy` to clean stray freshness/keeps/unblocked fields on open recurring tasks.
3. **Vault polish:** Clean up `dev.md:189`'s stale `[fresh::]` field and refactor Bryan's giant single-line tasks in `recur.md` and `gtd_daily.md` into clean reqs + named drawers!

---

## 7. Open Decisions for Bryan Before Planning

Before writing a SASE implementation plan, five small taste/policy calls are worth confirming (each has a concrete recommended default above):

1. **Standing anatomy on closed `N` — Move vs. Copy:** We recommend **moving** untouched standing reqs and named drawers to `N+1` (leaving closed `N` as a lean delta/audit record of notes, logs, `#once` reqs, and `[-]`/`[>]` stubs). Would you ever prefer a frozen copy of standing reqs on closed *non-checklist* tasks (e.g., `recur.md`), accepting larger `done/recur_done.md` files?
2. **Chain relation label:** We recommend **`recurred from`** (inverse **`recurred to`**) to match your 2-word relation style (`merged into`, `split from`, `starts after`). Alternatives: `previous` / `next` (shorter) or `preceded by` / `precedes` (already works in `inverse.rs`).
3. **Occurrence ID date suffix format:** We recommend **`^<stem>-YYYYMMDD`** (e.g., `^pay-kelly-20270101`, compact, matches `20261216.md`). Alternative: `^<stem>-YYYY-MM-DD` (2 chars longer, matches ISO fields).
4. **Auto-link default scope:** We recommend **non-checklist recurring tasks + explicit-`^id` checklist rows** (`recur.auto_link: non_checklist`). Confirm that plain daily `gtd_daily.md` rows like `Brush teeth` should stay unlinked unless given a `^block-id`.
5. **Phase 1 vs. full scope:** Recommend shipping **Phase 1 + Phase 2** together as the main epic (core engine + anatomy + auto-link + transcluded/CLI/Mac fix + Skip/Stop + Task Card `r` + visual chips/marks), and either including or following immediately with **Phase 3** (Capture `%r` + lints).
