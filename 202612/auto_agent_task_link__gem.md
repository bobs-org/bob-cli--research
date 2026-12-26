# Automatic `#agent` Task Link — Design Research & Critique

**Bead:** `bob-cli-183` (`sase_bob.md#^auto-agent-task-link`)  
**Scope:** `bob-cli`, `bob-mac-capture`, `bob-plugins`, `sase-bob`, `sase`  
**Date:** 2026-12-26

---

## 1. Executive Summary

**Verdict: Build it — with focused adjustments that make it consistent, conflict-free, and genuinely effortless.**

Bryan's goal (*"When I launch an agent for a task, I have clearly worked on that task today, so it should be logged in my daily file"*) is strongly validated by his own vault history. Across the five days from `2026-12-22` through `2026-12-26` (15:30 EST), Bryan launched **112 agents** (6–33 per day, averaging ~22/day). He already links the majority manually — **72/112 (64%)** in the same day's note and **95/112 (85%)** across neighboring days — yet **17 agent tasks** slipped through with zero daily-note trace, including **4 tasks on `2026-12-26` alone** that were already marked `[x]` done without ever appearing in `2026/20261226.md`. Automating the link removes ~20 repetitive double-gestures per day and closes the exact loophole where quick Capture/Task Card agent runs close without firing the Took Card or appearing in the daily ledger.

However, implementing the draft requirements literally would hit **six concrete architectural traps** across Bob's existing decisions and codebase:

1. **Trigger vs. goal mismatch:** Tagging `#agent` covers ~89.5% of launches (`origin: dispatch`), while `#bob(...)` manual binds (`origin: bind`), `bob gkeep sync` (`##`), and `Redo` generations never go through interactive `#agent` tagging — yet moving daily-note linking to `bob agents bind` on `athena`/`apollo` would violate `decisions:servers-queue-note-writes` and cause daily-note sync conflicts and 10–90 s UX lag.
2. **Running-Pomodoro hijack:** Default D7 typed placement (`never_running: false`) would drop a newly armed background `#agent` task straight into Bryan's **currently running timed Pomodoro** if the types match, polluting his `x!` close lineup.
3. **`plan.max_links` pressure:** Bryan's `plan.max_links` cap is **13** (at `12/13` open links at 15:30 on `2026-12-26`), while he launches up to **33 agents/day**. Auto-linking bursts of concurrent agents will light the `TODAY` badge and `t` walk mark red unless previewed clearly and kept deliberate.
4. **Blocked-task invariant collision:** `decisions:projects-block-from-prj-line` forbids live Today links on `[?]` Blocked tasks, and silently dropping dependencies on `%o:agent` (as explicit link gestures do in `decisions:capture-link-drops-blocking-deps`) would be dangerous.
5. **The `bob agents accept` consumption blind spot:** `bob agents accept` calls `task_complete::complete_task_tree` directly (with no Took Card), which **deletes** an unworked link from an untimed placeholder — silently erasing the daily-note record if Bryan closes via Agent Card `Accept` instead of `Ctrl+Enter`/`!` or `x!`.
6. **Guard backdoors & pipeline ordering:** Scoping the block-ID and non-inbox guard only to Capture Panel `%o:agent` leaves backdoors via literal `#agent` in Capture Panel, Obsidian Task Card `g` Tags (`⇧↵ Keep in inbox`), and Obsidian's brand-new Task Card `d`/`a` Agent stage (`bob-cli-17y`). Worse, `bob capture`'s existing `inbox_route` stage runs *after* items are planned, so linking before moving would pick the inbox note's type and path instead of the destination's.

**Recommended Solution:** Enforce the **non-inbox + block-ID invariant** and **automatic untimed daily linking** synchronously at **arm time** across all interactive `#agent`-arming surfaces — `bob capture` / Bob Mac Capture, Obsidian Task Card `g` Tags, and Obsidian Task Card `d`/`a` Delegate/Agent — backed by `bob-cli` as the single authority:

- **Strict prompt order:** Destination first (areas & open projects, **no** `Keep in inbox` escape hatch) → Block ID second (pre-filled with Bob's deterministic slug, collision-checked in the destination note) → existing TODO confirmation gate last.
- **Strict write order (one atomic transaction):** Move existing inbox task (or direct new task to chosen destination) **first** → apply block ID → apply `#agent` (and optional `%sase:` / notes) → ensure a live Task Link in today's daily file using D7 typed placement with **`never_running: true`** (untimed open Pomodoro matching the destination's effective type; wakes a snoozed row; skips already-open, Blocked, daily-note, or missing-daily-note tasks).
- **Rich, honest UX on every surface:** Live Capture Panel preview shows both the task diff and the Pomodoro diff + `plan_budget` (or calm readiness chips `"Needs home · asks on ↩"` / `"Needs block ID · asks on ↩"`), and Obsidian Task Card stages preview the exact target Pomodoro and toast the combined outcome.

---

## 2. Empirical Vault Findings (`2026-12-22` to `2026-12-26`)

Read-only inspection of Bryan's vault (`bob agents list -f json`, `bob plan --format json`, `bob capture-pomodoros --tasks --format json`, `bob agents requests -f json`, and read-only `bob query` over daily notes `20261222`–`20261226`) established the real workflow baseline:

- **Agent volume & origin (`152` total agent notes):**
  - `origin: dispatch`: **136** (89.5%) — initiated via `#agent` tag.
  - `origin: bind`: **16** (10.5%) — initiated via `#bob(...)` or `sase bob bind`.
  - Modes: `plan` (78), `research` (31), `direct` (28), `manual` (15).
  - States: `review` (91), `review_thin` (17), `unknown` (13), `failed` (11), `running` (8), `dropped` (4), `accepted` (4), `queued` (3), `held` (1). Note that `bob agents accept` was used only **4 times**; Bryan overwhelmingly closes agent tasks through Obsidian (`Ctrl+Enter`) or Capture/Pomodoro closes (`x!`, `!`).
- **Daily-note linking rate across recent 5 days:**

| Day | Agent launches | Linked in same-day note | Linked in neighbor day | Never linked in daily note |
| --- | ---: | ---: | ---: | ---: |
| `2026-12-22` | 33 | 21 (63%) | 1 | 11 |
| `2026-12-23` | 31 | 19 (61%) | 11 | 1 |
| `2026-12-24` | 14 | 8 (57%) | 6 | 0 |
| `2026-12-25` | 6 | 3 (50%) | 2 | 1 |
| `2026-12-26` (to 15:30) | 28 | 21 (75%) | 3 | 4 |
| **5-day total** | **112** | **72 (64%)** | **23 (21%)** | **17 (15%)** |

- **Anatomy of `2026-12-26` (snapshot at 15:30 EST):**
  - Configured caps: `max_links: 13`, `max_pending: 13`, `max_review: 13`, `max_next: 21`, `max_ready: 34`.
  - Current ledger state: **12/13** on-clock open links (`off_clock: 1`, total 13 open `today_tasks` across `READ`, `FIX`, `WRITE`, `BUILD`, `MEET`), **11** completed Pomodoros (160 min), **6** snoozed rows.
  - Status of today's 28 agent tasks: **16** `done` (`[x]`), **1** `cancelled` (`[-]`), **11** `in_progress` (`[/]` — 5 in today's open Pomodoros, 6 not in open Pomodoros because they were worked/parked earlier).
  - Effective types of today's 28 agent tasks: **14** inherited/default (`BUILD` under `bob`/`sase_bob`/`sase`), **9** `FIX`, **5** `QUESTION`.
  - **All 4 forgotten tasks today** (`bob-cli-17w` `bob#^more-intuitive-i`, `sase-24z` `sase#^q-24x-vs-24w`, `sase-24y` `sase#^why-am-i`, `bob-cli-15w` `bob#^tailnet-project`) are already `[x]` done — 2 of them `QUESTION` tasks — proving the exact failure mode: arming `#agent` without linking means the task can run, finish, and close without ever entering the daily ledger or triggering the Took Card.

---

## 3. Critique of the Plan

### 3.1 What Works Really Well

- **High-leverage ergonomics:** Bryan already performs the "arm `#agent` + link to today" pair manually on ~65–85% of his agent runs. Making it one gesture eliminates ~20 manual link toggles a day and prevents quick `QUESTION` / `direct` / `plan` runs from slipping out of daily work logs.
- **Took Card synergy (`decisions:closing-a-planned-task-asks-how-long-it-took`):** Linking an armed task under today's untimed Pomodoro placeholder activates Bob's existing Took Card when Bryan later closes the task (`Ctrl+Enter` or `!note:id`), prompting *"How long did it take?"* (Enter = 5m) and writing a closed Pomodoro entry with the struck 🍅 link. That closes the loop on "make it harder for me to forget to log work in my daily file" without inventing any new log format.
- **Move-before-tag intuition:** Requirement #1's insistence on moving an inbox task *before* adding `#agent` is architecturally sound — it ensures block-ID collisions, inherited `task_type`, `offclock` defaults, `sase_project` routing, and `^prj` blocking are all evaluated against the task's **final home**, not the inbox.

### 3.2 Six Critiques & Tensions to Resolve

#### Critique 1: `#agent` Tag vs. Actual Agent Launch (`bob agents bind`)
The task brief states the mechanism at tag time (*"When we add an `#agent` tag"*) and the goal at launch time (*"When I launch an agent for a task"*). Those sets are close (~90% overlap) but not identical:

- **Misses at tag time:** `#bob(note:id)` macro binds (`origin: bind`), `sase bob claim` / `sase bob bind`, `bob gkeep sync` (`##` phone trigger), raw hand-typed `#agent` in Obsidian, and `Redo` on a later day.
- **Why NOT move linking into `bob agents bind` (server/claim time)?**
  1. **Violates `decisions:servers-queue-note-writes`:** `athena` and `apollo` are in `notes.servers`. Dispatch claims do not even edit the task note directly — they append a `ClaimTask` op to `.bob/note-queue/<host>.jsonl` applied later by `bob vault-sync` on the Mac. Editing `2026/YYYYMMDD.md` (the single hottest file Bryan edits all day) from a server would re-introduce the exact both-modified sync conflicts `decisions:servers-queue-note-writes` eliminated.
  2. **Breaks live UX and latency expectations:** Dispatch settles across vault syncs (`10–90+ s`). Bryan would submit in Capture Panel or Obsidian, see no 🍅 mark and no Today link, get no `plan_budget` warning, and be unable to confirm a destination or block ID before writing.
  3. **Midnight drift:** A task tagged at 23:59 or while dispatch is paused would link onto *tomorrow's* daily file.

**Conclusion:** Interactive **arm time** is strictly the right primary hook. If Bryan later wants `#bob(...)` and phone `bob gkeep sync` covered too, the clean, conflict-free path is a Phase 2 `LinkTask` operation in `.bob/note-queue/` applied by `bob vault-sync` on the enrolled Mac — never a direct server edit to `2026/YYYYMMDD.md`.

#### Critique 2: Running-Pomodoro Hijack (`never_running: true` vs. D7 Default)
Under Bob's standard D7 typed placement (`src/native/pomodoro_themes/routing.rs:place`), an implicit link checks:
1. Open **running** exact-type Pomodoro →
2. Open **untimed** exact-type placeholder →
3. Open **containing** Pomodoro →
4. Create new `() — <TYPE>` placeholder.

If Bryan is deep in a timed `(**1500-1525**) — BUILD` focus session working manually on Task A, and opens Capture Panel to spin up a background research swarm on Task B (`@sase_bob+task-b %o:agent %sase: #research_swarm`, also `BUILD`), default D7 drops Task B straight into his **running** session. When he closes that Pomodoro with `x!`, Task B is unexpectedly in the numbered lineup while its agent has barely started.

Bob already solved this exact problem for Snooze wake (`PlaceInput.never_running = true` in `src/native/pomodoro_themes/routing.rs:285`): automatic background links target an **untimed** open Pomodoro of the task's type (creating `() — <TYPE>` if none exists) and **never** hijack a running timed session. Meanwhile, if the task is *already* in the running Pomodoro, it stays there untouched; and if Bryan *wants* to put a new task directly into his running Pomodoro while arming an agent, `@route:id %o:agent` or `@route:id= %o:agent` already expresses that intent explicitly.

#### Critique 3: `plan.max_links` / Red `TODAY` Badge Pressure
With `plan.max_links = 13` and 14–33 agents launched per day, auto-linking works smoothly during normal cadence (because Bryan closes Pomodoros throughout the day — keeping ~5 active agent links in open Pomodoros while 16+ earlier ones sit in closed Pomodoros), **but** firing 4–6 background agents in a single burst when Today is already at `10/13` will immediately trip the red `TODAY` badge and red `t` walk mark (`decisions:today-walk-follows-the-badge`).

We should **not** silently exempt `#agent` tasks from `plan.max_links` in v1 (hidden unbudgeted Today links would undermine `decisions:today-walk-follows-the-badge` and hide real review load — every launched agent still demands Bryan's review!). Instead, showing the updated `plan_budget` right inside Capture Panel's live preview and Obsidian's Task Card preview makes the WIP cost visible before commit, and Bryan can adjust `plan.max_links` or add `%o:off` if he ever wants off-clock runs excluded.

#### Critique 4: Blocked Tasks, Snoozed Tasks, Closed-Today Tasks, and Missing Daily Notes
The draft says *"automatically (if necessary) have a task link pulled into today's daily file"*, leaving five critical edge cases unspecified:

| Task state when `#agent` is armed | Conflict with existing decisions | Recommended rule |
| --- | --- | --- |
| **Already in an open Pomodoro today** | None (`decisions:today-is-read-from-the-ledger`) | **No-op** on the ledger; keep its existing Pomodoro (never duplicate or relocate). Show `"Already in today's <NAME>"`. |
| **Only in a closed Pomodoro today** | `decisions:today-is-read-from-the-ledger` & `block-id-prompt` treat closed 🍅 lines as history, not Today | **Link into an open untimed Pomodoro** so the new run gets live Today tracking and robot chips. *(Alternative: skip if linked anywhere in today's note — see §7.)* |
| **Snoozed in today's `## Snoozed`** | A task cannot be both snoozed and Today (`glossary:snoozed-task`) | **Wake** the snoozed row into the untimed open Pomodoro (carrying snooze notes & striking the row), since `#agent` runs now, not later. |
| **Blocked `[?]`** (own deps, `#prj_is_blocked`, future `[scheduled::]`, `#awaiting_reply`, or new task with `%s`/`%p`) | `decisions:projects-block-from-prj-line` forbids open links on `[?]`; `reconcile` strips them; silently dropping deps (`decisions:capture-link-drops-blocking-deps`) on `%o:agent` is unsafe | **Skip auto-link with a clear warning** (*"Blocked — `#agent` armed without today link; unblock to launch"*). Never silently drop prerequisites. Refuse `%z<when>` + `%o:agent` on a new task (contradictory intent). |
| **Daily-note task** (`2026/YYYYMMDD.md`, `^gtd`, Event Task) or **missing today's daily note** | `pomodoro_link.rs:514` forbids self-linking; failing hard at 6 AM before creating today's daily note would block agent launches | **Skip auto-link with an explicit warning** (`"Today's daily note does not exist — #agent added without today link"` / `"Daily-note task — not linked"`). Explicit `:` links keep their hard `NoDailyNote` error. |

#### Critique 5: The `bob agents accept` Blind Spot
`src/native/agents/accept.rs:253` settles an accepted run by calling `task_complete::complete_task_tree(...)` directly. When the bound task sits under an **untimed `()` placeholder** with no recorded time, `complete_task_tree` **consumes (removes)** that link (`decisions:consumption-keeps-notes-and-recorded-time`). Today Bryan rarely clicks `Accept` (`4/152` runs), closing via `Ctrl+Enter` (Took Card) or `x!` (Pomodoro close) instead, so v1 works immediately for his real workflow — **but** if he adopts Agent Card `Accept` more heavily, `Accept` will erase unworked placeholder links unless a follow-up adds an optional Took / 5m log option on Accept.

#### Critique 6: Guard Backdoors & Existing `inbox_route` Pipeline Order
1. **Backdoors:** Checking non-inbox + block-ID only for `%o:agent` in Capture Panel leaves three open backdoors:
   - Literal `#agent` typed in a new Capture Panel task (`Fix foo #agent` lands in `mac_inbox.md` with no block ID).
   - Obsidian Task Card `g` Tags (`353-picker-task-card-tags-commit.js` calls `runInboxRoutedCommit` which allows `⇧↵ Keep in inbox`, never checks block ID, never links to today).
   - Obsidian Task Card `d` Delegate / coming `a` Agent stage (`bob-cli-17y` — `355-picker-task-card-delegate-stage.js` also allows `⇧↵ Keep in inbox`, never checks block ID, never links to today).
2. **Existing `inbox_route` limitations in `bob-cli` (`src/native/capture/inbox_route.rs`):**
   - `detect_inbox_routes` only detects **existing** inbox tasks whose **checkbox symbol changed** (`old_task.status_symbol != new_task.status_symbol`). An existing `[*]` or `[/]` inbox task tagged `%o:agent`, or a **new** task defaulting to `mac_inbox.md`, is completely invisible to it.
   - `apply_inbox_routes` runs **after** item planning (`src/native/capture/plan.rs:1731`), so auto-linking during item planning would resolve `task_type` and `offclock` from the inbox note rather than the destination note.

---

## 4. Summary of Justified Requirement Adjustments

Every deviation from the original task brief is called out explicitly below:

| # | Original requirement | Recommended adjustment | Why justified |
| --- | --- | --- | --- |
| **A1** | Guard applies to `%o:agent` from the Capture Panel | Guard **every newly armed `#agent` task** across Capture Panel (`%o:agent` *and* literal `#agent`), `bob capture` CLI, Obsidian Task Card `g` Tags, and Obsidian Task Card `d`/`a` Agent stage | Eliminates backdoors; a Task Link `[[note#^id]]` mathematically requires a block ID on every surface; keeps Capture and Obsidian consistent |
| **A2** | Inbox prompt moves task before adding `#agent` | Keep **Destination first → Block ID second → TODO confirm third**; disable `⇧↵ Keep in inbox` for `#agent`; for **new** inbox tasks, write directly to chosen destination (skip touching `mac_inbox.md`); for **existing** inbox tasks, move first in the same atomic batch | Collision check, inherited `task_type`, `offclock`, and `^prj` blocking all depend on the destination note; cancelling at either step leaves zero orphan edits |
| **A3** | "automatically (if necessary) have a task link pulled into today's daily file" | Place via D7 typed placement with **`never_running: true`** (untimed open Pomodoro matching destination's type); no-op if already in any open Pomodoro; wake if snoozed; skip with warning if Blocked, daily-note task, or daily note missing | Protects active timed focus sessions from surprise `x!` lineup entries; honors `decisions:projects-block-from-prj-line` and `decisions:today-is-read-from-the-ledger` |
| **A4** | Existing-task `%o:agent` keeps lane & ledger (`decisions:capture-tags-existing-tasks`, `decisions:capture-edits-sase-blocks`) | **Partly supersede both decisions** for `#agent` only: linking raises Ready `[ ]` → Next `[*]` and stamps `[fresh:: today]` (aligning with `bob-cli-181`). Non-agent tags (`%o:off`, `%o:on`, `%o:hide`) and recipe-only `%sase:`/`%sase!` stay untouched | Required by `decisions:task-lanes-are-sticky` (a Today link raises Ready to Next) and `decisions:open-pomodoro-names-follow-task-links`; recipe tweaks without `%o:agent` should not unexpectedly link |
| **A5** | Unspecified behavior for `%o:agent` + `%s`/`%p`/`%z` | Allow `%s`/`%p` with warn-and-skip-link (matches `@route:id %s3`); **refuse** `%z<when>` + `%o:agent` on a new task | Snoozing until a later clock time directly contradicts arming `#agent` immediately |
| **A6** | Unspecified behavior for raw editor typing, `#bob(...)`, `bob gkeep sync`, and `bob agents accept` | Do **not** interrupt raw typing in Obsidian; do **not** write `2026/YYYYMMDD.md` directly from `athena`/`apollo`; document `bob agents accept` + Phase 2 `.bob/note-queue/` `LinkTask` as explicit follow-ups | Preserves `decisions:task-todos-ask-but-never-block` (quiet typing) and `decisions:servers-queue-note-writes` (zero daily-note sync conflicts) |

---

## 5. Cross-Repository Audit (`bob-cli`, `bob-plugins`, `bob-mac-capture`, `sase-bob`, `sase`)

Exploring all five repositories confirms clean ownership boundaries — **neither `sase` nor `sase-bob` needs code changes for v1**:

| Repository | Role today | Changes needed for v1 | Key files inspected |
| --- | --- | --- | --- |
| **`bob-cli`** | Single authority for capture grammar (`GRAMMAR_REVISION = 63`), `inbox_route`, `agent_todos`, `capture_task_toggle`, `pomodoro_themes::routing`, and `bob agents` | **Core implementation:** extend `inbox_route` (`allow_keep: false`, new + existing `#agent` inbox detection, pre-tag move/redirect), add `agent_block_id` report & `--agent-block-id` / `--require-agent-block-id-choice` contract, add `never_running: true` auto-link pass for newly armed `#agent`, bump `GRAMMAR_REVISION` → 64 (`feat(capture)!`), update docs & decision record | `src/native/capture/{plan.rs,inbox_route.rs,agent_todos.rs,batch.rs,pomodoro_link.rs,ensure_next.rs,mod.rs}`, `src/native/capture_task_toggle/{ledger.rs,links.rs,relocation.rs}`, `src/native/pomodoro_themes/routing.rs`, `src/native/agents/{bind.rs,accept.rs,queued.rs}`, `src/native/gkeep/sync.rs` |
| **`bob-mac-capture`** | Thin Swift client (`decisions:mac-capture-is-a-thin-client`); already owns `CaptureInboxRouteChoiceCard`, `BlockIDField`, `CaptureAgentTodoCard`, and `CaptureRefParentPicker` | **UI & submit chain:** hide/disable `⇧↩ Keep in inbox` when `candidate.allowKeep == false`; add `CaptureAgentBlockIDCard` (reusing `BlockIDField` + Bob's slug suggestion + collision validation); render readiness chips & auto-link Pomodoro diff + `plan_budget` in live preview; thread `--agent-block-id` and `--require-agent-block-id-choice` in `BobProcessClient` | `Sources/BobMacCapture/{CapturePanelModel.swift,CaptureInboxRouteChoiceView.swift,CaptureAgentTodoCardView.swift,BlockIDField.swift}`, `Sources/CaptureCore/{BobProcessClient.swift,CaptureModels.swift,CapturePreviewRowPresentation.swift}` |
| **`bob-plugins`** (at `origin/master` `b7a3d8d1`) | Obsidian UI: Task Card `g` Tags (`317/318/353/354`), Task Card `d` Delegate / incoming `a` Agent stage (`319/319a/319c-f/355`, `bob-cli-17y`), `InboxRoutePickerModal` (`205`/`455`), `block-id-prompt` (`120`/`015`/`132`), `bob-ledger-tools`, `bob-sase` | **Shared arm coordinator:** add `allowStay: false` mode to `InboxRoutePickerModal`; build one shared arm-and-link helper used by **both** Task Card `g` Tags and Task Card `d`/`a` Delegate/Agent (destination → block ID → move-before-tag → untimed D7 link → toast & walk settle); update in-card consequence copy and notices | `plugins/bob-navigation-hotkeys/src/{205-inbox-route-picker-modal.js,317-task-card-tags-stage.js,319-task-card-delegate-model.js,353-picker-task-card-tags-commit.js,354-picker-task-card-tags-stage.js,355-picker-task-card-delegate-stage.js,455-picker-inbox-route-gate.js}`, `plugins/block-id-prompt/src/{015-prompt-block-id-naming.js,120-plugin-pomodoro-links.js}`, `plugins/bob-sase/src/{069-card.js,070-plugin.js}` |
| **`sase-bob`** | Bridges `bob agents …` JSON to SASE beads & launch gates; routes via `parent_chain` (`scan.py`), drafts & claims via `bob agents bind --state claimed` | **No v1 changes required.** Moving inbox tasks out before tagging immediately improves `sase-bob` intake (fewer `no_route` refusals on `gkeep_inbox`/`mac_inbox`), and pre-assigned block IDs skip `bob agents anchor` round-trips | `src/bob_sase/{scan.py,intake.py,draft.py,claim.py,lane.py}`, `docs/{bob-contracts.md,dispatch.md}` |
| **`sase`** | Core SASE runtime, `sase_block` analyzer/compiler, plugin host | **No changes required.** `sase` has zero knowledge of Bob daily notes, Pomodoros, or `#agent` tags; it interacts with Bob solely through `sase-bob` | `src/sase/macro/sase_block.py`, `src/sase/bead/work_sase_block.py` |

**Note on `bob-plugins` concurrency:** Two active epics on `2026-12-26` directly touch adjacent code — **`bob-cli-17y`** (overhauling Task Card `d` Delegate into `a` Agent with recipe composition) and **`bob-cli-181`** (ensuring all UX surfaces stamp `[fresh:: today]` when pulling a task into today's daily file). Designing the Obsidian side as one small shared coordinator consumed by both `g` Tags and `d`/`a` Agent ensures zero merge friction with `bob-cli-17y`, and stamping `[fresh:: today]` on every auto-link aligns directly with `bob-cli-181`.

---

## 6. Recommended Solution

### 6.1 End-to-End Decision & Commit Flow

**Caption:** Newly arming `#agent` resolves home destination first, block ID second, and TODO confirmation before committing — moving inbox tasks before tagging, skipping Blocked tasks, and placing eligible unlinked tasks into an untimed type-matched Pomodoro.

```mermaid
---
title: "How does newly arming #agent resolve guards and today linking?"
accTitle: "Automatic #agent task link decision flow"
accDescr: "Flowchart showing destination prompt, block ID prompt, TODO confirmation, atomic move-then-tag write, and conditional untimed Pomodoro linking."
config:
  layout: dagre
  flowchart:
    rankSpacing: 14
    nodeSpacing: 12
    wrappingWidth: 210
---
flowchart TD
  ARM["`**Arm #agent**<br/>Capture or Task Card`"]
  Q1{{"`**In an inbox?**`"}}
  DEST["`**Prompt destination**<br/>Area/project; no keep`"]
  Q2{{"`**Has block ID?**`"}}
  BID["`**Prompt block ID**<br/>Validate in target`"]
  WRITE["`**Confirm TODOs & commit**<br/>Move first, then tag #agent`"]
  Q3{{"`**Link state?**`"}}
  SKIP["`**Skip daily link**<br/>Blocked, daily, or<br/>no daily note`"]
  KEEP["`**Keep open link**<br/>Already in today's<br/>open Pomodoro`"]
  LINK["`**Link untimed entry**<br/>D7 type match;<br/>wake if snoozed`"]

  ARM --> Q1
  Q1 -->|Yes| DEST
  DEST --> Q2
  Q1 -->|No| Q2
  Q2 -->|No| BID
  BID --> WRITE
  Q2 -->|Yes| WRITE
  WRITE ==> Q3
  Q3 -->|"Blocked / daily /<br/>missing day"| SKIP
  Q3 -->|"Already open<br/>today"| KEEP
  Q3 -->|"Unlinked or<br/>snoozed"| LINK

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3

  class ARM,DEST,BID,WRITE focus
  class Q1,Q2,Q3 decision
  class SKIP,KEEP,LINK outcome
  class DEST proposed
  class BID proposed
  class WRITE proposed
  class LINK proposed
```

*(Figure verified with `mmdc` 11.4.2 under the PDF-mirroring config: `673.6 × 839 px`, **96.9% fit scale**.)*

---

### 6.2 `bob-cli` Core Architecture & JSON Contracts

All grammar, inbox detection, block-ID suggestion/validation, move-before-tag staging, and auto-link planning live exclusively in `bob-cli` (`decisions:mac-capture-is-a-thin-client`):

#### 1. What triggers the guard and auto-link in `bob capture`
- **Newly armed `#agent` tasks:** Any capture item that produces a live `#agent` tag on an open task that did not already carry `#agent` — covering:
  - New tasks: `Fix X %o:agent`, `@bob Fix X %o:agent`, `@bob^id Fix X %o:agent`, `@bob:id %o:agent`, list bullets `@bob\n- Fix X %o:agent`, project-note bullets `@parent^id@\n- Fix X %o:agent`, and literal `Fix X #agent`.
  - Existing tasks: `@route+id %o:agent`, `@route+id %o:agent %sase: ...`, `@route+id %o:agent` + notes/bullets/clip, and fanout `@a+x @b+y %o:agent`.
- **Idempotent `%o:agent` on an already-armed existing task (`@bob+foo %o:agent`):** Still ensures the non-inbox invariant and today link if unlinked (safe and predictable).
- **Non-triggers:** `%o:off`, `%o:on`, `%o:hide`, and recipe-only `@route+id %sase: ...` / `%sase!` without `%o:agent` keep their existing lane/ledger-preserving behavior.

#### 2. Pre-write Destination & Block-ID Resolution (Additive Schema v1, Grammar 64)
Extend the existing `inbox_route` contract and add a sibling `agent_block_id` contract so **both** Capture Panel and CLI share one clean, atomic protocol:

- **Extended `inbox_route` (`-i, --inbox-route <N|KEY>=<DEST>`):**
  - Detect **all** newly armed `#agent` tasks targeting an inbox note (`is_inbox_note`):
    - **Existing inbox tasks** (even when checkbox didn't change, e.g. `[*]` or `[/]` in `gkeep_inbox.md`): `kind: "existing"`, `allow_keep: false`, `reason: "agent_arm"`.
    - **New tasks targeting an inbox** (implicit `mac_inbox.md`, explicit `@mac_inbox` / `@gkeep_inbox`, or `@@mac_inbox`): `kind: "new"`, `allow_keep: false`, `reason: "agent_arm"`.
  - Passing `keep` or `<N|KEY>=` for an `allow_keep: false` candidate refuses with `inbox_route_keep_refused` (*"`#agent` tasks cannot remain in an inbox note — choose an area or open project"*).
  - **Execution order:** When `--inbox-route` answers are supplied:
    - For `kind: "new"`, redirect the item's target route directly to `<DEST>` before planning the task line (so `mac_inbox.md` is never touched!).
    - For `kind: "existing"`, execute the `bob task move` step **before** applying `%o:agent` / `%sase:` / notes and before auto-linking (fixing the pre-move type/path bug in one atomic `CaptureBatchPlanner` transaction!). If the destination's `^prj` is Blocked (`DestBlocked`), move preflight refuses cleanly before any tag or link is written.
  - **Headless CLI behavior (without `--require-inbox-route-choice`):** A real run (`!dry_run`) that still has an unanswered `allow_keep: false` candidate refuses with `agent_inbox_route_required` (exit 1, carrying the `inbox_route` payload and actionable hint naming `@route` or `--inbox-route`), so `#agent` can **never** sneak into an inbox file from any caller.

- **New `agent_block_id` contract (`--agent-block-id <N|KEY>=<ID>`, hidden `--require-agent-block-id-choice`):**
  - Detect every newly armed `#agent` task that has **no** block ID yet (e.g. `@bob Fix parser %o:agent`, list bullets, project-note bullets, or a new inbox task once its destination is chosen).
  - Each candidate carries: `{ key, n, target_path, route, title, suggestion, existing_ids_count, answer, outcome }`, where `suggestion` is computed by Bob's existing `capture_block_ids` / `prompt_block_id` naming logic against the **final destination note** (guaranteed collision-free!).
  - On `--agent-block-id <N|KEY>=<ID>`: validates `BLOCK_ID_RE`, rejects `prj` and collisions in the destination note + `BlockIdReservations` (refusing with `agent_block_id_refused` so the card stays open with an inline error), and stamps `^<ID>` onto the task line in the same atomic transaction.
  - On a real run (`!dry_run`) with unanswered `agent_block_id` candidates: refuses with `agent_block_id_choice_required` (exit 1, carrying `agent_block_id` payload and actionable hint naming `^<suggestion>` or `--agent-block-id`).
  - *Existing tasks picked via `+` in Mac Capture:* Picking an ID-less task in the `+` picker already opens `TaskIDPrompt` and writes `^id` via `bob capture-task-id`, so `@gkeep_inbox+id %o:agent` already has a block ID by submit time (and collision-renames/checks cleanly if moving to `bob.md` collides).

#### 3. Automatic Today Link Planner (Inside `CaptureBatchPlanner`)
After destination move/redirect, block ID, `#agent` tag, and optional `%sase:` / notes are staged on the task note, run one shared `plan_agent_auto_link(...)` pass for each newly armed `#agent` task:

1. **Skip checks (non-fatal with structured outcome & warning):**
   - **Blocked `[?]`** (via `assess_link_target` / future `%s`/`%p`): `agent_link: { status: "skipped_blocked", reason: ... }` + preview warning. Does **not** drop dependencies.
   - **Daily-note residence** (`paths_refer_to_same_file(target, &day_file)`): `agent_link: { status: "skipped_daily_note" }`.
   - **Missing today's daily note or `## Pomodoros` section:** `agent_link: { status: "skipped_no_daily_note" }` + loud warning (`"Today's daily note does not exist — #agent added without a Today link"`).
2. **Already-open check:**
   - Scan today's `## Pomodoros` via `find_movable_task_links` for `[[<dest_route>#^<id>]]`. If already under an open Pomodoro (running or untimed), leave the ledger untouched and report `agent_link: { status: "already_linked", pomodoro_name, line }`.
3. **Snooze wake check:**
   - If the task has an active row in today's `## Snoozed`, wake it (striking the snooze row and carrying any snooze notes) into the untimed D7 Pomodoro below.
4. **Insert link + raise lane + stamp freshness:**
   - Raise Ready `[ ]` → Next `[*]` and stamp `[fresh:: YYYY-MM-DD]` (via `capture_task_toggle::plan_task_link`, preserving Next `[*]` and In Progress `[/]`).
   - Compute effective `task_type` from the **final destination note** (`CaptureTaskThemeContext::placement_for_task`).
   - Call D7 placement (`pomodoro_themes::routing::place`) with **`never_running: true`** — landing in the first open **untimed** Pomodoro matching the type, else first untimed entry containing the type, else creating a fresh `() — <TYPE>` placeholder (or implicit untimed open entry when no type is configured).
   - Record `PomodoroBlockRef` and re-run `append_plan_budget` + `apply_type_agreement` so `pomodoro_blocks`, `plan_budget`, and `open_notes` are 100% accurate in both dry-run and real-run output!
5. **Final gate order:** `agent_inbox_route` → `agent_block_id` → `mail_close` → `question_close` → `agent_todo` (so the TODO gate always inspects the final destination, recipe, and markers!).

#### 4. Latency Budget Compliance (`decisions:capture-keystrokes-have-latency-budgets`)
- **`capture-parse` & `capture-complete` (keystroke lanes):** **Zero** new vault reads or disk I/O — stays O(1) per keystroke!
- **`capture --dry-run` (settled preview, ≤ 150 ms p95):**
  - Non-`#agent` drafts: **0 ms added** (fast-path bypass when no item arms `#agent`).
  - `#agent` drafts: Destination list (`list_task_move_destinations`) is already lazy (computed only when an inbox candidate exists); block-ID suggestion reads only the single destination note; daily-note read is already cached in `CaptureBatchPlanner` (~1–3 ms). Well inside the 150 ms p95 budget and <20% regression gate.

---

### 6.3 UX Design Across Every Surface

#### Surface 1: Bob Mac Capture — Capture Panel (`bob-mac-capture`)

1. **Live Preview Card (calm, scannable, truthful):**
   - **Ready to commit** (e.g. `@bob+fix-it %o:agent`, `@bob^fix-it %o:agent`, `@bob+fix-it %o:agent %sase: #plan`):
     - Shows the `task_blocks` diff (`+ #agent`, `[ ] → [*]`, `[fresh:: 2026-12-26]`) **and** the `pomodoro_blocks` diff (`+ [[bob#^fix-it]]` under `— FIX` or `— BUILD (new)` with Bob's theme color pill) **and** the `plan_budget` meter (`12/13 → 13/13 links`, turning red if over cap).
     - When already linked in an open Pomodoro today: shows a quiet badge `Already in today's BUILD` beneath the task diff instead of a redundant Pomodoro block.
     - When Blocked: shows a muted amber chip `Blocked · #agent armed without today link`.
   - **Needs destination and/or block ID** (e.g. `Fix parser %o:agent`, `@bob Fix parser %o:agent`, `@gkeep_inbox+foo %o:agent`):
     - Never flashes a hostile red error while Bryan is still typing! Instead, displays crisp, calm readiness pills in the preview strip (matching `CaptureRefFileUnder`'s *"Needs parent · asks on ↩"* visual language):
       - `Home needed · not mac_inbox · asks on ↩` (or `Moves out of gkeep_inbox · asks on ↩`)
       - `Block ID needed · asks on ↩` (with dimmed slug preview `^fix-parser`)
       - `Links to today's Pomodoro after home is chosen`

2. **Submit-Time Interactive Flow (zero mouse, zero orphan writes):**
   - **Step 1 — Destination Picker (`CaptureInboxRouteChoiceCard`, extended):**
     - Reuses the existing polished glass card (`tray.and.arrow.up` badge: `Route out of gkeep_inbox` for existing inbox tasks, or `Choose home for #agent task` for new tasks).
     - When `candidate.allowKeep == false`: hides the `Keep in inbox ⇧↩` button, ignores `⇧↩` (announcing *"`#agent` tasks require an area or open project"*), and displays each destination's inherited task-type pill (e.g. `BUILD`, `FIX`) beside its folder/area path so Bryan immediately knows which Pomodoro type the task will inherit.
     - Remembers last-used destination and supports multi-candidate `1 of N` stepping.
   - **Step 2 — Block ID Card (`CaptureAgentBlockIDCard`, new, sibling of `TaskIDPrompt`):**
     - Clean compact card reusing `BlockIDField` (monospaced AppKit field with first-responder discipline):
       - Header badge: `tag` / `^` icon · `Name block ID` (or `Name block ID (1 of 2)` in bulk drafts).
       - Context line: `bob.md · #agent · links to BUILD` (showing the destination note and exact Pomodoro type!).
       - Input field: **pre-filled and fully selected** with Bob's collision-free slug (e.g., `fix-parser`) so pressing **`↩` immediately accepts** in one keystroke, or typing replaces the whole slug immediately.
       - Inline real-time character validation (`BlockIDRules`) + server collision feedback on `agent_block_id_refused`.
       - Footer hints: `↩ Confirm`, `⌃↩ Confirm & Open`, `esc Back` (`esc` returns to Step 1 if a destination was just picked, else back to the unchanged draft!).
   - **Step 3 — Existing TODO Confirmation (`CaptureAgentTodoCard`):**
     - Runs last if any newly armed task contains unfinished `TODO:` markers (`Y` to arm anyway, `Esc` backs out).
   - **Total friction for `Fix parser %o:agent`:** `↩` → type `bo` + `↩` → `↩` (accept `fix-parser`) → **DONE!** Created in `bob.md`, tagged `#agent`, raised to `[*]`, fresh-stamped, and linked into today's untimed `BUILD` Pomodoro in one atomic write.

#### Surface 2: Obsidian — Task Card `g` Tags & `d`/`a` Delegate/Agent (`bob-plugins`)

Coordinate directly with `bob-cli-17y` (Task Card `d` → `a` Agent stage) by extracting one shared arming helper (`armAgentTaskCommit` in `bob-navigation-hotkeys`) consumed by **both** `g` Tags (`353/354`) and `d`/`a` Delegate/Agent (`355`):

1. **In-Card Preview & Consequence Copy:**
   - **Task Card `g` Tags stage:** When `#agent` is toggled ON (matching `#hide`'s existing consequence clause):
     - Normal non-inbox task with ID: `Links into today's BUILD Pomodoro` (or `Already in today's BUILD` if already open today).
     - Missing block ID: `Prompts for block ID & links into today's BUILD Pomodoro`.
     - Inbox task: `Routes out of gkeep_inbox, checks block ID & links to today`.
     - Blocked task: `Blocked — arms #agent without linking to today`.
   - **Task Card `d` Delegate / `a` Agent stage:** Appends the same compact status line in the stage banner right beside the destination SASE project and machine pill (`bob-cli · @athena · links to BUILD`).

2. **Commit Sequence (reusing `InboxRoutePickerModal`, `block-id-prompt`, and `bob-ledger-tools`):**
   - **Step 1:** Existing `agentTodoConfirm` modal (if newly arming a task with TODOs).
   - **Step 2 (if inbox note):** Open `InboxRoutePickerModal` with `allowStay: false` — hides the `⇧↵ keep in inbox` footer hint and blocks `Shift+Enter` with a crisp notice (*"`#agent` tasks must move to an area or open project"*). For counted multi-task batches in `g` Tags, routes each inbox task out first.
   - **Step 3 (if missing block ID):** Open `block-id-prompt`'s prefilled Block ID modal (`015-prompt-block-id-naming.js`), validating uniqueness against the **destination note** (just as `Ctrl+Shift+Enter` already does!). Cancelling at Step 2 or Step 3 leaves the vault completely untouched.
   - **Step 4 (write in exact order):**
     1. Move task out of inbox (if inbox, via existing move engine without following cursor).
     2. Write block ID (if newly named) + `#agent` (+ recipe if Agent stage) + raise `[ ]` → `[*]` + stamp `[fresh:: YYYY-MM-DD]` (unless Blocked).
     3. Insert `[[<dest>#^<id>]]` into today's daily note using the JS twin of D7 typed placement with **`never_running: true`** (waking snooze if snoozed; skipping if already in an open Pomodoro, Blocked, or daily note missing — **no** Pomodoro picker modal!).
   - **Step 5 (rich notice & single walk settle):**
     - Notice toast states every effect clearly on one scannable line:
       - `Armed #agent · Plan · linked to BUILD`
       - `Armed #agent · moved to bob · linked to BUILD`
       - `🏷 #agent added · already in BUILD`
       - `🏷 #agent added · blocked (not linked)`
     - On a `]s` review landing, settles the walk **once** (`route` when moved out of inbox, else `tags`/`fresh`).

#### Surface 3: `bob capture` CLI & Documentation
- Human CLI output adds one concise line per auto-linked task (`linked  [[bob#^fix-parser]] → BUILD` or `already linked  BUILD`) and prints the updated `plan 13/13 links` meter.
- Documentation updates: `docs/capture.md`, `docs/agents.md`, `docs/projects.md`, `docs/reference/{json-capture,compatibility}.md`, `bob-mac-capture/docs/capture-panel.md`, `bob-plugins/docs/bob-navigation-hotkeys.md`.
- **New Decision Record** (via `/sase_memory_write` in the implementation plan): e.g. `decisions:arming-agent-links-to-today`, explicitly marking `decisions:capture-tags-existing-tasks` and `decisions:capture-edits-sase-blocks` partly superseded for `#agent`.

---

## 7. Alternatives Considered

| Approach | Summary | Pros | Cons | Verdict |
| --- | --- | --- | --- | --- |
| **1. Arm-time atomic guard & untimed link (Recommended)** | Enforce non-inbox + block ID + untimed D7 daily link synchronously in `bob capture`, Mac Capture, and Obsidian Task Card (`g` & `d`/`a`) | Instant UX; truthful live preview & `plan_budget`; zero server-to-daily-note sync races; moves before tagging; reuses existing cards & D7 engine | Does not automatically catch `#bob(...)` binds or phone `bob gkeep sync` until optional Phase 2 | **Choose for v1** |
| **2. Claim-time linking in `bob agents bind`** | Have `sase-bob` / `bob agents bind` append the daily link when an agent actually claims/binds the task | Covers `#bob(...)`, `gkeep sync`, `Redo`, and raw typed `#agent` in one backend path | Violates `decisions:servers-queue-note-writes` (daily-note sync conflicts); 10–90 s delay; midnight drift; cannot prompt for block ID or inbox route; blind Capture preview | **Reject for v1** *(revisit only via `.bob/note-queue/` `LinkTask` in Phase 2)* |
| **3. Silent auto-minted block IDs (no prompt)** | Auto-mint `^id` silently on `%o:agent` like `%z` snooze does; only prompt for inbox destination | One fewer Enter keystroke on new tasks without `^id` | Violates Requirement #1; produces mechanical slugs that Bryan can't customize before vault-wide links & agent notes anchor to them | **Reject** *(prefilled 1-Enter prompt gives both speed and control)* |
| **4. Open Pomodoro picker modal on every `#agent` arm** | Mirror `Ctrl+Shift+Enter` in Obsidian by popping the Pomodoro picker modal every time `#agent` is added | Full manual control over which Pomodoro receives the link | High friction at 20–30 agents/day; breaks the "automatic" promise; diverges from Capture Panel's zero-modal D7 placement | **Reject** |

---

## 8. Phased Implementation Plan & Open Choices for `.plan`

### Recommended Phase Sequence
1. **Phase 1 (`bob-cli` — core contract & planner):**
   - Extend `inbox_route` (`allow_keep`, new + existing `#agent` inbox detection, pre-tag move/redirect).
   - Add `agent_block_id` report, `--agent-block-id`, and `--require-agent-block-id-choice` + collision-free slug suggestions.
   - Implement `plan_agent_auto_link` (`never_running: true` D7 placement, snooze wake, Blocked/daily/no-daily skips, lane raise + `[fresh:: today]`, `pomodoro_blocks` + `plan_budget`).
   - Bump `GRAMMAR_REVISION` 63 → 64 (`feat(capture)!`), add comprehensive Rust unit/CLI tests and shared JSON contract vectors, and verify capture latency benchmarks (`decisions:capture-keystrokes-have-latency-budgets`).
2. **Phase 2 (`bob-mac-capture` — Capture Panel UI):**
   - Decode `allow_keep`, `agent_block_id`, and `agent_link` additively (`decodeIfPresent`).
   - Hide/disable `⇧↩ Keep in inbox` when `allowKeep == false`; show inherited type pills on destination rows.
   - Add `CaptureAgentBlockIDCard` (reusing `BlockIDField`, 1-Enter prefilled slug, `Esc` back-step) and live preview readiness chips + Pomodoro diff.
   - Verify with `just portable-check`, Mac scratch compile/typecheck, and `Scripts/macos-ci-check` / `--landed`.
3. **Phase 3 (`bob-plugins` — Obsidian Task Card `g` Tags & `d`/`a` Agent stage):**
   - Add `allowStay: false` support to `InboxRoutePickerModal`.
   - Build shared arm-and-link coordinator for both `g` Tags and `d`/`a` Delegate/Agent (integrating cleanly with `bob-cli-17y` and `bob-cli-181`).
   - Add in-card consequence copy, rich notices, and unit/E2E tests; deploy via `bob plugins sync`.
4. **Phase 4 (Docs & Decision Record):**
   - Update user/reference docs across `bob-cli`, `bob-mac-capture`, and `bob-plugins`.
   - Record the new decision superseding `decisions:capture-tags-existing-tasks` and `decisions:capture-edits-sase-blocks` in part.

### Four Crisp Choices for Bryan / `.plan` to Confirm (Defaults Recommended)
1. **Untimed-only (`never_running: true`) vs. D7 default (`never_running: false`)?**
   *Recommendation:* `never_running: true` so background agent launches never hijack a running timed focus Pomodoro's `x!` lineup.
2. **Task already linked in a *closed* Pomodoro today (no open link):**
   *Recommendation:* Still link into an open untimed Pomodoro (matches `decisions:today-is-read-from-the-ledger` and `block-id-prompt`, giving the new agent run live Today tracking). Alternative: treat any same-day closed link as "already logged today" and skip.
3. **Missing today's daily note (e.g. early morning before creating `2026/YYYYMMDD.md`):**
   *Recommendation:* Warn loudly and still apply `#agent` (don't block launching an agent because the daily note isn't open yet). Alternative: hard-fail like `@route:id`.
4. **Optional Phase 2 follow-ups (out of v1 scope unless requested):**
   - Add a `LinkTask` operation to `.bob/note-queue/` so `bob gkeep sync` (`##` phone launches) and `#bob(...)` server binds can also link safely on Mac sync.
   - Decide whether Agent Card `Accept` (`bob agents accept`) should offer a Took prompt or retain a closed entry when accepting an agent whose only daily link sits under an untimed placeholder.
