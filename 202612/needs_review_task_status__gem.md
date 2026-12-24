# Designing the "Needs Review" (`[R]`) Obsidian Task Status

**Bead:** `bob-cli-15t` (`sase_bob.md#^needs-review-task-status · in sase_bob ‹ dev ‹ root`)  
**Date:** 2026-12-24  
**Scope:** Cross-repo design, critique, and rollout recommendation across `bob-cli`, `bob-plugins`, `bob-mac-capture`, `sase-bob`, `sase`, `chezmoi`, and Bryan's Bob vault (`~/bob/`).

---

## 1. Executive Summary & Live Vault Diagnosis

**Verdict: Build it — as a first-class `[R]` ("Needs Review") task status whose agent transitions are owned atomically by `bob-cli` inside `bob agents update` and delivered over a dedicated semantic Note Queue op (`review_task v1`).**

The instinct behind this feature is validated overwhelmingly by live vault data. On 2026-12-24, Bryan's vault holds **734 open `#task` lines** (`109` `[ ]` Ready, `20` `[*]` Next, `551` `[?]` Blocked, and **`54` `[/]` In Progress**). Every single agent-linked open task (`50` of `50`, with `0` multi-agent tasks) currently sits in `[/]` because `bob agents bind` raises `[ ]` and `[*]` to `[/]` (`bob-cli: src/native/agents/bind.rs:1005`), while `bob agents update` leaves the task checkbox untouched when the agent returns.

Inspecting all **54** open `[/]` tasks in the live vault exposes the exact cause of the `PENDING 49/13` blowout shown in Bryan's daily-note screenshot (`image-1.png`, where `49` are off-Today and `5` are linked in Today):

| Linked agent state on open `[/]` tasks | Count | Share of `[/]` | True semantic state |
| --- | ---: | ---: | --- |
| `review` | **34** | **63.0%** | Finished agent waiting for Bryan's review |
| `review_thin` | **5** | **9.3%** | Finished agent (thin evidence) waiting for review |
| `failed` | 1 | 1.9% | Failed run needing retry or drop |
| `running` | 6 | 11.1% | Active agent execution |
| `queued` | 4 | 7.4% | Queued agent waiting to launch |
| *(no agent linked)* | 4 | 7.4% | Active human WIP |
| **Total open `[/]` (`PENDING`)** | **54** | **100.0%** | **39 of 54 (72.2%) are returned reviews** |

That 72.2% pollution breaks three core Bob feedback loops at once:

1. **The `PENDING` cap is permanently broken:** `PENDING 49/13` exceeds `plan.max_pending: 13` by `+36`, causing `w` (`bob walks` / status bar) to report permanent red excess (`excess: 36`) and hiding whether *actual* in-progress work is healthy. Moving the 39 returned-review tasks to `[R]` immediately drops `PENDING` from **`49/13` (red, +36 over cap)** to **`~10/13` (yellow, under cap)** while surfacing the true bottleneck as **`REVIEW 39/8` (red, +31 over cap)**.
2. **Morning Review Walk (`]s`) mixes two different cognitive modes:** `bob walks` reports `pending_due: 48` out of `117` due items. Deciding whether to keep pushing active WIP is a completely different mental motion from reviewing finished agent deliverables (`]a`).
3. **Human scanability in notes, Pomodoros, and `dash.md` is lost:** Looking at a project note, a Today ledger link, or `dash.md#PENDING Tasks`, a finished agent waiting on review looks identical (`[/]`, yellow half-circle) to a task currently being worked on.

**Headline design recommendation:** Adopt **Option C** — add `[R]` (`Needs Review`, Obsidian Tasks `StatusType: ON_HOLD`, purple `#7852ee`) as a first-class Bob lane, have `bob-cli` atomically enqueue/apply the `[R]` transition inside `bob agents update` (and reverse it symmetrically on `bind`, `redo`, Gmail `accept`, and `drop`), require **zero changes in core `sase`** and only minor contract/fixture updates in `sase-bob`, and pair the rollout with enabling `notes.servers: [athena, apollo]` in `chezmoi` plus a one-shot backfill for the 39 existing returned tasks.

---

## 2. Honest Critique: Is This a Good Idea, and What Are the Risks?

### 2.1 Why It Reopens an Accepted Decision — Justifiably

`decisions:task-lanes-are-sticky` (accepted September 2026) explicitly rejected adding a `Submitted/Waiting` task status on the grounds that *"WIP status should fill this role; too many statuses dilute meaning."* That decision was right when human WIP dominated `[/]`. High-volume asynchronous `sase-bob` dispatch has invalidated its assumption: when 72% of `[/]` is finished autonomous work awaiting human sign-off rather than active execution, collapsing "running/working" and "awaiting review" destroys the signal of the WIP cap (`plan.max_pending`). Reopening `decisions:task-lanes-are-sticky` with a superseding record (`decisions:needs-review-task-status`) is empirically justified.

### 2.2 The Core Architectural Tension: Dual Source of Truth

There is one genuine architectural flaw in making "Needs Review" a persisted checkbox status, and Bryan should go into this with eyes open:

> **Bob *already* has an authoritative, zero-conflict review state** in `agents/<YYYY>/<stem>.md` (`state: review | review_thin`), which powers the Agent Walk (`]a`, `decisions:agent-walk-counts-waiting-tasks`), inline agent status chips, and `bob agents accept`.

Persisting `[R]` on the task line creates a **second persisted representation** of that state. Three consequences follow:

1. **Transient cross-host lag:** When an agent finishes on `athena` or `apollo`, the server writes `state: review` to the agent note immediately and appends a Note Queue event for the task line. Until the enrolled Mac runs `bob vault-sync` and delivers the queue op, the agent note says `review` (so `]a` counts it) while the task line still reads `[/]`. (Because `bob vault-sync` runs frequently and the Mac is the interactive Obsidian host, this window is brief and bounded, but real.)
2. **Symmetric drift hazards:** If Bryan runs `bob agents redo`, re-binds a new agent (`bob agents bind --supersedes`), accepts a **Gmail Task** (which stays open for Bryan to reply), or drops an agent (`bob agents drop`), leaving the task in `[R]` produces a "phantom review" — a task claiming it needs review when no agent is waiting for review.
3. **Wide ecosystem blast radius:** Task checkbox symbols are hardcoded across **five repositories** (`bob-cli`, `bob-plugins`, `bob-mac-capture`, `sase-bob`, `chezmoi`) plus three vault config files (`obsidian-tasks-plugin/data.json`, `task-statuses.css`, `dash.md`). Missing even one hardcoded list causes silent bugs — for example, both `bob-cli: src/native/walks/agents.rs:104` and `bob-plugins: plugins/bob-ledger-tools/src/073-agent-walk-model.js:14` currently hardcode `[" ", "*", "/", "?"]` as open statuses; without adding `"R"`, **switching returned tasks to `[R]` would make `]a` (Agent Walk) drop to zero!**

### 2.3 Comparing the Three Viable Approaches

| Dimension | Option A: Derived `REVIEW` Partition (No New Checkbox) | Option B: First-Class `[R]` Driven by Separate `sase-bob` Call | Option C (Recommended): First-Class `[R]` Owned Atomically by `bob-cli` |
| --- | --- | --- | --- |
| **How it works** | Keep `[/]`. Derive `REVIEW N/8` from open `[/]` tasks linked to `review`/`review_thin` agents; subtract those from `PENDING`. | Add `[R]`. After `sase-bob` calls `bob agents update`, `sase-bob` makes a second CLI call to flip the task checkbox. | Add `[R]`. `bob agents update` atomically updates the agent note and applies/queues `review_task v1`; `bind`/`redo`/`accept`/`drop` keep `[R]` symmetric. |
| **Dual-source drift** | **None** (single source of truth in agent note). | **High** (crash window between two calls; `bridge.py` / `harvest.py` / `#bob` can diverge). | **Minimal & self-healing** (single vault-locked transaction; semantic idempotent delivery; symmetric reverse paths). |
| **Visual clarity in notes, Pomodoros & `dash.md`** | **Poor** — task lines stay yellow `[/]`; native Obsidian Tasks blocks in `dash.md` cannot inspect linked agent frontmatter. | **Excellent** — purple `[R]`, 3/4 ring, native `dash.md#REVIEW Tasks`, Mac Capture picker. | **Excellent** — purple `[R]`, 3/4 ring, native `dash.md#REVIEW Tasks`, Mac Capture picker. |
| **Non-agent human tasks** (e.g., waiting on code review / PR review / self-review) | **Impossible** without fabricating an agent note. | **Supported** natively via checkbox & cycler. | **Supported** natively via checkbox & cycler. |
| **Sync conflict risk** | **Zero** (no task-note writes). | **High** if sent via `edit_task` (conflicts on any concurrent task edit). | **Near-zero** via dedicated semantic `review_task v1` op (ignores concurrent title/note/`[fresh::]` edits). |
| **Implementation footprint** | Smallest (~15% of Option C: `bob-cli` plan/walks + `bob-plugins` badge/dash). | Large + fragile cross-repo coupling with `sase-bob`. | Medium-large (5 repos), cleanly layered behind `bob-cli`'s agent lifecycle contract; **0 changes in `sase`**. |

### 2.4 Why Option C Beats Option A (and When Option A Would Win)

Option A is a legitimately strong alternative: if Bryan *only* cared about fixing the `PENDING 49/13` daily badge and never wanted visual checkbox distinction in notes, Today Pomodoro links, or `dash.md` Tasks blocks — and never wanted to mark non-agent human tasks as "Needs Review" — Option A would solve 80% of the pain with zero dual-source risk.

However, Bryan's request specifically asks for a new Obsidian task status with its own freshness cadence and badge, and the visual value of seeing `[R]` directly on task lines, in Today link rings, in `dash.md`, and in Mac Capture is high — *and* it unlocks manual human "Needs Review" usage (e.g., PRs awaiting review or finished drafts awaiting a read-through). **Option C delivers every benefit of a first-class status while containing the dual-source risk inside `bob-cli`'s own agent state machine and a conflict-proof semantic queue op.** Option B should be rejected outright: splitting agent-note mutation and task-status mutation across `sase-bob` and `bob-cli` creates an unnecessary failure boundary.

---

## 3. Justified Adjustments & Clarifications to the Requirements

Every adjustment or clarification below deviates from or sharpens the initial brief and should be explicitly confirmed before planning:

| # | Brief Statement | Recommended Adjustment / Clarification | Rationale |
| --- | --- | --- | --- |
| **1** | *"switched (always from in-progress, right?) to this status"* | **No — do not assume `[/]` only, and never overwrite `[?]`, `[x]`, or `[-]`.** Switch from `[/]`, `[ ]`, or `[*]` (when still linked to this active agent); silently skip if `[?]`, `[x]`, `[-]`, already `[R]`, or agent superseded/unlinked. | `sase bob claim` allows date/priority `[?]` tasks (`decisions:task-status-is-derived`), and a human may block, close, or release a task mid-run. Overwriting `[?]` violates derived-blocked invariants; reopening `[x]`/`[-]` corrupts history; skipping `[ ]`/`[*]` would miss tasks Bryan bumped down mid-run. |
| **2** | *"When agents that are working bob task beads return"* | **Trigger `[R]` on `review` and `review_thin` ONLY** (not `needs_you`, `failed`, or `declined`). | Matches `REVIEW_NOTES = {"review", "review_thin"}` in `sase-bob: src/bob_sase/harvest.py:153` and `bob agents accept` (`bob-cli: src/native/agents/accept.rs:105`). `needs_you` is a transient in-flight gate (avoiding checkbox churn); `failed` stays active WIP for retry (and already alerts red in `]a`); `declined` was explicitly excluded by Bryan from `]a`. *(Optional knob: if Bryan wants `failed` in `[R]` too, it is a 1-line predicate expansion.)* |
| **3** | *"Add new 'needs review' Obsidian task status!"* | **Set Obsidian Tasks `StatusType` to `ON_HOLD` (NOT `IN_PROGRESS`),** with symbol **`R`** and `nextStatusSymbol: "x"`. | `~/bob/dash.md` (`### PENDING Tasks`: `status.type is IN_PROGRESS`), `task-statuses.css` (`[data-task-status-type="IN_PROGRESS"]`), and `bob-ledger-tools/src/070-ready-and-review.js:99` (`status.type === "IN_PROGRESS"`) all classify `PENDING` by `IN_PROGRESS`. Using `ON_HOLD` (identical to `Next [*]` and `Blocked [?]`) guarantees clean separation everywhere, including older builds. |
| **4** | *"properly queued to minimize the risk of conflicts"* | **Add a dedicated semantic `review_task v1` Note Queue op (NOT `edit_task`) AND uncomment `notes.servers: [athena, apollo]` in `chezmoi`.** | `edit_task` checks `intent_digest` and holds a conflict on any concurrent title/note edit. `review_task v1` locates by `^block-id`, swaps only the checkbox (plus clearing `[keeps::]`), and never conflicts with unrelated edits. **Operational blocker:** `chezmoi: home/dot_config/bob/config.yml:399-400` currently has `notes.servers` commented out, so queueing is *off* today until enabled after Mac rollout. |
| **5** | *"same freshness interval as wip/in-progress tasks"* | **Reuse `freshness.pending_interval` (default `1` day) directly; clear `[keeps::]` on entering `[R]` and preserve `[fresh::]`; keep `[R]` OFF the auto-decay ladder.** | Reusing `freshness.pending_interval` avoids a redundant config key. Preserving `[fresh::]` avoids immediate mid-day `]s` spam if stamped earlier that day. Auto-decaying `[R]` (`decisions:task-decay-is-one-ladder`) would demote a finished deliverable back to WIP/Next/Ready while its agent still waits in `]a`, causing branch bitrot and state desync. |
| **6** | *"own badge in daily files with a color gradient and a configurable limit (configured to 8 in my chezmoi repo) ... in-between `TODAY` and `PENDING`"* | **Use 1-word label `REVIEW N/8`** (placed right of `TODAY` / `SNOOZED` and left of `PENDING`), config key `plan.max_review: 8`, existing 7-stop `workBadgeTone`, and include `REVIEW` in `]w` / `w` excess (`decisions:w-count-reads-lane-excess`). | Mirrors `In Progress → PENDING` (`bob-plugins` badge convention) and prevents 16-char `NEEDS REVIEW 39/8` from wrapping the compact daily header row (`image-1.png`). Including `REVIEW` in `]w` and `w` ensures an over-cap `REVIEW` badge triggers the `w` indicator just like `PENDING`, `NEXT`, and `READY`. |
| **7** | *(Unstated in brief)* — **Reverse transitions & `]a` compatibility** | **Add symmetric reverse transitions (`[R] → [/]` on `bind`, `redo`, Gmail `accept`, and `drop`) and add `"R"` to `]a` open statuses in both `bob-cli` and `bob-plugins`.** | Without reverse transitions, redone/dropped/Gmail-accepted tasks stick in `[R]` forever. Without `"R"` in `walks/agents.rs:104` and `073-agent-walk-model.js:14`, `]a` silently drops every `[R]` task. |
| **8** | *(Unstated in brief)* — **Existing 39 returned tasks** | **Ship an idempotent one-shot backfill (`bob agents backfill-review --dry-run / --apply`)** run once on the Mac after rollout. | `bob agents update` only transitions *future* returns. Backfilling the 39 live `review`/`review_thin` tasks immediately restores `PENDING` from `49/13` to `~10/13` on day one. |

---

## 4. Intuitive, Beautiful Visual & UX Design

### 4.1 Checkbox Symbol: `[R]`

| Candidate | Pros | Cons | Verdict |
| --- | --- | --- | --- |
| **`[R]`** | Immediately mnemonic ("Review"); unused in Obsidian Tasks presets; zero Bob capture sigil collision; crisp symmetric glyph inside filled square; visually distinct from `[x]` and `[/]` in raw Markdown. | Requires Shift when typing manually (rare — agents set it automatically, and `task-status-cycler` / hotkeys handle manual toggling). | **Recommended** |
| `[r]` | No Shift key. | Visually tiny and cramped inside `task-statuses.css` square; easy to confuse with `[x]` or `[-]` at small font sizes. | Runner-up |
| `[!]` | Strong attention affordance. | Conflicts with Obsidian Tasks' well-known built-in "Important" preset and visually screams "Error/Urgent" rather than "Ready to Review." | Reject |
| `[v]` / `[?]` | — | `[?]` is already Blocked; `[v]` looks like a checkmark (`[x]`). | Reject |

### 4.2 Color Palette & Contrast: Purple (`--color-purple`, `#7852ee`)

Bryan's current `~/bob/.obsidian/snippets/task-statuses.css` assigns:
- `[ ]` Ready — theme accent / neutral
- `[*]` Next — **Green** (`--color-green`)
- `[/]` In Progress — **Yellow** (`--color-yellow`)
- `[?]` Blocked — **Red** (`--color-red`)
- `[-]` Cancelled — **Muted grey**

**Purple (`--task-status-needs-review: var(--color-purple, #7852ee)`)** is the single best unclaimed hue in the Obsidian palette:
1. **Zero semantic collision:** Distinct from Green (`*` Next and `✓ review` agent chip), Yellow (`/` WIP and `review_thin` amber), Red (`?` Blocked and `failed`), Blue (`@athena` host chip), and Orange (`@apollo` host chip).
2. **WCAG AA contrast:** White `R` on `#7852ee` yields **~4.9:1** contrast (passes WCAG AA, whereas Obsidian `--color-cyan` drops to ~2.4:1 with white text).
3. **Cross-tool harmony:** Matches SASE's existing `#D7AFFF` purple accent for Bob task badges, creating a unified visual language between SASE and Obsidian.

Proposed `task-statuses.css` rule (matching existing filled-checkbox styling, keyed by `data-task="R"` so it never collides with `ON_HOLD` siblings `*` and `?`):
- Filled purple rounded square (`var(--task-status-needs-review, var(--color-purple))`) with crisp centered white `R` (bold, `0.72em`).
- Subtle purple left-accent or task-status consistency matching `[*]` and `[/]` without washing out `#task` tags or inline agent chips.

### 4.3 Task-Link Status Ring (`bob-ledger-tools`) & Mac Capture Glyph

In `bob-plugins: plugins/bob-ledger-tools/styles.css:3470-3555`, every `#task` wikilink (in Today's Pomodoro log, Relations, Cabinets, and Reading view) renders a `16×16` SVG mask ring (`span.bob-task-link-mark[data-state]`). Today's ring progression is:

1. `ready` (`[ ]`) — empty ring (`circle r=6.05`)
2. `next` (`[*]`) — ring + center dot (`r=2.35`), green
3. `in-progress` (`[/]`) — half-filled circle (`--bob-progress-glyph`), yellow
4. **`needs-review` (`[R]`) — three-quarter-filled circle (270° sector), purple (`--bob-task-link-needs-review-color, var(--task-status-needs-review, var(--color-purple))`)**
5. `done` (`[x]`) — full filled disc (`r=7`) with knocked-out checkmark

Exact 16×16 SVG mask geometry matching `styles.css:3482-3487`:
```css
--bob-task-link-glyph-needs-review: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Ccircle cx='8' cy='8' r='6.05' fill='none' stroke='black' stroke-width='1.9'/%3E%3Cpath d='M8 8 L8 1.95 A6.05 6.05 0 1 1 1.95 8 Z' fill='black'/%3E%3C/svg%3E");
```
- **Inert Markdown snapshots (`241tqa-plugin-snapshot-inert-markdown.js:14`):** Use Unicode **`◕`** (`U+25D5`, circle with upper-right quadrant white, `"task needs review"`), seamlessly extending `○ → ⊙ → ◐ → ◕ → ✓`.
- **Bob Mac Capture (`Sources/BobMacCapture/CaptureEditorPalette.swift:26-43`):** Add `case .needsReview: return ("eye.circle", .purple)` — fits the existing `*.circle` SF Symbol family (`circle`, `circle.inset.filled`, `circle.lefthalf.filled`, `pause.circle`, `checkmark.circle`, `xmark.circle`) and reads instantly in capture pickers and Pomodoro rows.

### 4.4 Daily Note Badge (`REVIEW N/8`) & Gradient

In daily notes (`bob-plugins: plugins/bob-ledger-tools/src/290-plugin-today-and-location.js`), the badge bar order becomes:

```text
[ TODAY 4/12 ]  (SNOOZED N)  [ REVIEW 39/8 ]  [ PENDING 10/13 ]  [ NEXT 15/21 ]  [ READY 22/34 ]  [ CROWDED 3 ↗ ]
```

- **Label:** `REVIEW <count>/<cap>` (1-word label matching `TODAY`, `PENDING`, `NEXT`, `READY`, `CROWDED` — keeps the header on one crisp horizontal line).
- **Count semantics:** Mirrors `PENDING` and `NEXT` (`bob-ledger-tools/src/070-ready-and-review.js:131`): counts open `[R]` `#task` lines that are **off-Today** (excluding tasks already linked in Today's ledger, `#hide`, and `_templates`/`_generated`/`_conflicts`), matching the `dash.md#REVIEW Tasks` section count. Clicking the badge navigates directly to `dash#REVIEW Tasks`. (`bob plan` reports whole-lane `review` count alongside `pending`, `next`, and `ready`, mirroring existing `PENDING` semantics.)
- **Color gradient:** Reuses the exact 7-stop `workBadgeTone(count, cap)` (`bob-plugins: plugins/bob-ledger-tools/src/075-work-badge-tone.js:9`, using exact `5 * n >= k * cap` integer math). At `plan.max_review: 8`:

| `REVIEW` count (`cap = 8`) | Exact condition | Badge tone | Meaning |
| --- | --- | --- | --- |
| `0` | `n === 0` | **Grey** | Review inbox clear |
| `1–3` | `0 < 5n < 16` | **Blue** | Light review queue |
| `4` | `16 ≤ 5n < 24` | **Green** | Healthy batch |
| `5–6` | `24 ≤ 5n < 32` | **Yellow** | Growing queue |
| `7` | `32 ≤ 5n < 40` | **Orange** | Almost full |
| `8` | `n === 8` | **Magenta** | At soft cap |
| `9+` | `n > 8` | **Red** | Over cap — triggers lint & `w` excess |

- **Daily lint (`bob-plan`):** When `review.count > review.cap`, emit `review_cap_exceeded`:
  > `REVIEW has 39/8 tasks; review them with ]a or release with Alt+N`

---

## 5. Lifecycle Semantics & Transition Matrix

```mermaid
---
title: "How does a task move into and out of Needs Review [R]?"
accTitle: "Needs Review task status lifecycle"
accDescr: "Transitions among Ready, Next, In Progress, proposed Needs Review, Blocked, and Done for agent and human actions."
config:
  layout: dagre
  flowchart:
    rankSpacing: 28
    nodeSpacing: 26
    wrappingWidth: 220
---
flowchart TD
  READY["`**Ready [ ]**<br/>Backlog lane`"]
  NEXT["`**Next [*]**<br/>Planned lane`"]
  WIP["`**In Progress [/]**<br/>Active work or running agent`"]
  REVIEW["`**Needs Review [R]**<br/>Proposed review lane`"]
  BLOCKED["`**Blocked [?]**<br/>Derived dep or future date`"]
  DONE["`**Done [x]**<br/>Completed task`"]

  READY -->|"link Today / Alt+N"| NEXT
  READY -->|"agent bind / claim"| WIP
  NEXT -->|"agent bind / =x WIP"| WIP
  WIP ==>|"agent returns<br/>review or review_thin"| REVIEW
  REVIEW -.->|"redo, bind, drop,<br/>or Gmail accept"| WIP
  REVIEW -.->|"Alt+N release"| READY
  REVIEW -.->|"accept / Ctrl+Enter"| DONE
  REVIEW -.->|"dep or future date"| BLOCKED
  BLOCKED -.->|"unblocked:<br/>recovers to Ready"| READY

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class READY,NEXT,WIP focus
  class REVIEW focus
  class REVIEW proposed
  class DONE outcome
  class BLOCKED risk
```

*Figure 1.* Proposed lifecycle of `[R]` (`Needs Review`) within Bob's task status state machine. The bold arrow shows the primary automated entry from `bob agents update` (`review` / `review_thin`); dashed arrows show the proposed exits (symmetric reverse transitions back to `[/]`, manual release via `Alt+N`, completion via `bob agents accept` or `Ctrl+Enter`, and derived blocking to `[?]`).

### 5.1 Answering "(always from in-progress, right?)" — Exact Guard Matrix

Although 50 of 50 agent-linked open tasks in the live vault are currently `[/]`, five real edge cases occur in production. When `bob agents update` transitions an agent note into `review` or `review_thin`, the target task line behaves as follows:

| Current task state at transition / delivery | Action | Why |
| --- | --- | --- |
| `[/]` In Progress, linked to this active agent | **Switch to `[R]`**, clear `[keeps::]`, preserve `[fresh::]` | Primary happy path (39/39 current returned tasks). |
| `[ ]` Ready or `[*]` Next, linked to this active agent | **Switch to `[R]`**, clear `[keeps::]`, preserve `[fresh::]` | Handles tasks Bryan released/bumped down while the agent kept running — the agent still returned a deliverable for review. |
| `[R]` Needs Review (already) | **Silent idempotent no-op** | Safe on re-runs, late `review_thin → review` evidence upgrades, or duplicate queue replays. |
| `[?]` Blocked (derived dep, future date, or blocked project) | **Do NOT overwrite — silent no-op** | Preserves `decisions:task-status-is-derived` and `decisions:projects-block-from-prj-line`. Note: the agent still surfaces in `]a` (`decisions:agent-walk-counts-waiting-tasks` ignores blocking). |
| `[x]` Done or `[-]` Cancelled | **Do NOT reopen — silent no-op** | Never resurrects a task Bryan already closed mid-run. *(Note: ensure `sase-bob: harvest.py:2698` `_reports_closed_lane` does not misclassify an intentional no-op as an error.)* |
| Agent note is now `accepted`/`dropped`, has `next:` (superseded), has active `change_request`, or task no longer links this agent | **Silent no-op** | Prevents a stale queued `review_task` event from clobbering a redone, accepted, or reassigned task. |

### 5.2 Symmetric Lifecycle & Walk Rules

1. **`bob agents bind` (`src/native/agents/bind.rs:1005`):** Extend `raise_checkbox` so `[R]` transitions back to `[/]` when a new or superseding agent binds to the task (preserving `[?]`).
2. **`bob agents redo` (`src/native/agents/redo_cli.rs`):** When Bryan requests a redo on the Mac (with no conflicting queue ops), immediately flip `[R] → [/]` alongside updating `change_request`, matching how `]a` immediately drops the task from review. (On servers in `notes.servers`, enqueue a symmetric reverse or rely on the next `bind` — on the Mac it is instant and local.)
3. **`bob agents accept` (`src/native/agents/accept.rs`, `src/native/task_complete/mod.rs:64`):**
   - Add `'R'` to `is_completable_status(symbol)` so standard tasks complete `[R] → [x]`.
   - For **Gmail Tasks** (which `accept` deliberately leaves open so Bryan can send the reply — `accept_tests.rs:289`), transition **`[R] → [/]`** so the task returns to active WIP for sending.
4. **`bob agents drop` (`src/native/agents/drop_cli.rs`):** Recommended: if the task is `[R]` and still links the dropped agent (with no other linked `review`/`review_thin` agent), flip **`[R] → [/]`** so dropping an agent never leaves a phantom `[R]` task. *(Explicit design choice in Section 8 if Bryan prefers `drop` to stay strictly task-neutral.)*
5. **Task reconcile (`src/native/task_status_hooks/sync.rs`) & Pomodoro `=x` toggle (`src/native/capture_task_toggle/task_update.rs`):**
   - Extend `RankedStatus` to `Ready < Next < InProgress < NeedsReview`.
   - Today linking (`MarkNext`) and `=x` WIP close (`MarkInProgress`) **preserve `[R]`** (never downgrade `[R]` to `[*]` or `[/]`, and never return `None`/fail).
   - Derived blocking (`[?]`) **overrides `[R]`**; when unblocked, `[?]` recovers to `[ ]` (or Today's `[*]`/`[/]` if linked in Today), matching existing `decisions:task-status-is-derived` semantics without adding new unblock metadata.
   - Clearing `[keeps::]` on entering `[R]` matches `sync.rs:1978-1986` (`MarkNext | MarkInProgress`).
6. **Freshness & Walks:**
   - **Freshness cadence (`src/native/freshness/`):** Reuse `freshness.pending_interval` (currently `1` day in `chezmoi/home/dot_config/bob/config.yml:204`; `false` disables walking `[R]` just like `[/]`).
   - **Morning Review Walk (`]s`, `decisions:review-walk-is-tiered`):** Insert `REVIEW` right before `PENDING`:
     `PRE → GMAIL → NEW → PROJECTS → REVIEW → PENDING → NEXT → RECURRING → TICKLER → ROTTEN → POST`.
     `REVIEW` is a commitment lane: excluded from `upkeep_today` / Ready `B` partition, and yields to the `GMAIL` overlay (a `[R]` Gmail Task walks under `GMAIL`, never twice).
   - **Decay Ladder (`decisions:task-decay-is-one-ladder`):** **`decide = false` for `[R]`.** `Alt+F` stamps `[fresh::]` and logs `🥀 ROTTEN LOG`, but never opens a decay card or steps `[R]` down automatically.
   - **Lane Walk (`]w`) & `w` excess (`decisions:w-count-reads-lane-excess`):** Order `REVIEW → WIP → NEXT → READY`. `excess` adds `max(0, review_count - max_review)` so an over-cap `REVIEW` badge illuminates `w` in the status bar.
   - **Agent Walk (`]a`, `decisions:agent-walk-counts-waiting-tasks`):** **Critical fix:** add `"R"` to `src/native/walks/agents.rs:104` AND `plugins/bob-ledger-tools/src/073-agent-walk-model.js:14`.
7. **Task Status Grouping (`src/native/task_status_groups/mod.rs:36-334`):** Map `'R'` to `StatusBucket::NextAndInProgress` (`### Next & In Progress`). This avoids spawning a fourth heading (`### Needs Review`) across hundreds of existing project and area notes while keeping `[R]` tasks prominently grouped at the top alongside `[*]` and `[/]`. *(In `~/bob/dash.md`, `### REVIEW Tasks` is a dedicated explicit Tasks query right above `### PENDING Tasks`.)*
8. **Hotkeys & Cycler (`bob-plugins`):**
   - `task-status-cycler/src/010-core.js`: add `"R"` to `FIXED_SYMBOLS` (`[" ", "/", "R", "*", "x", "-"]`), `DEPENDENCY_OPEN_TASK_SYMBOLS`, `OPEN_DONE_TASK_SYMBOLS`, `CLOSABLE_TASK_SYMBOLS`, and `COMPLETE_AT_CURSOR_OPEN_SYMBOLS`.
   - `bob-navigation-hotkeys/src/230-schedule-review.js`: `Alt+N` releases `[R] → [ ]` (with optional Work Log prompt, mirroring `[/]`), and status-bar summary shows `REVIEW <after>/<cap>`.

---

## 6. Conflict-Proof Queued Delivery (`review_task v1`)

```mermaid
---
title: "How does a server agent return switch [R] without sync conflicts?"
accTitle: "Queued Needs Review status flow across hosts"
accDescr: "sase-bob calls bob agents update on a server to update the agent note and append review_task v1 to the note queue; the enrolled Mac delivers the checkbox swap during vault-sync."
config:
  layout: dagre
  flowchart:
    rankSpacing: 14
    nodeSpacing: 16
    wrappingWidth: 240
---
flowchart TD
  subgraph SRV["Server (athena / apollo · notes.servers)"]
    direction TB
    SB["`**sase-bob**<br/>harvest, #bob, refresh`"]
    UPD["`**bob agents update**<br/>Single vault-locked txn`"]
    AN["`**Agent Note**<br/>review / review_thin`"]
    NQ["`**Note Queue Stream**<br/>review_task v1 (proposed)`"]
    SB -->|"calls"| UPD
    UPD -->|"writes"| AN
    UPD -.->|"queues"| NQ
  end

  subgraph MAC["Enrolled Mac (bob vault-sync)"]
    direction TB
    PLAN["`**Deliver review_task v1**<br/>Follows ^block-id across moves`"]
    CHK{{"`**Open, unblocked,<br/>same agent?**`"}}
    SWAP["`**Swap checkbox to [R]**<br/>Clear [keeps::], keep [fresh::]`"]
    NOOP["`**Silent Plan::Done**<br/>No conflict held`"]
    PLAN --> CHK
    CHK -->|Yes| SWAP
    CHK -->|"Closed, [?],<br/>or superseded"| NOOP
  end

  NQ -.->|"git sync"| PLAN

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class SB,UPD,AN,PLAN focus
  class NQ focus
  class NQ proposed
  class CHK decision
  class SWAP,NOOP outcome
  style SRV fill:none,stroke:#3B78C2
  style MAC fill:none,stroke:#2E7D4F
```

*Figure 2.* Queued cross-host delivery of `[R]` via the proposed `review_task v1` Note Queue operation. On servers in `notes.servers`, `bob agents update` writes the agent note and appends `review_task v1` under one vault lock; the enrolled Mac delivers the checkbox swap during `bob vault-sync` without holding sync conflicts on concurrent human edits.

### 6.1 Why `review_task v1` — Not `edit_task v1`

Bob's Note Queue (`decisions:servers-queue-note-writes`, `bob-cli: src/native/note_queue/`) currently supports five v1 ops: `anchor_task`, `claim_task`, `edit_task`, `insert_reading`, and `refuse_task`. Reusing `edit_task` for `[R]` transitions would be a mistake:
- `edit_task` passes the whole rewritten line through `vault_block_merge::reapply` and checks `intent_digest` (`src/native/note_queue/dispatch.rs:81`). If Bryan adds a note bullet, updates `[fresh::]`, edits the task title, or moves the task to another file while the agent ran, `edit_task` holds a **Conflict Card** (`_conflicts/`) for a routine status flip.

Instead, add a dedicated semantic **`Operation::ReviewTask`** (`op: "review_task"`, `op_version: 1`) modeled after `claim_task` / `refuse_task`:

```json
{
  "op": "review_task",
  "op_version": 1,
  "task_path": "sase_bob.md",
  "block_id": "needs-review-task-status",
  "agent_note": "agents/2026/20261224-123456-bob-cli-15t.md",
  "request": "req-...",
  "run": "run-...",
  "to_status": "R",
  "before": "- [/] Add new \"needs review\" Obsidian task status! ...",
  "after": "- [R] Add new \"needs review\" Obsidian task status! ..."
}
```

Key delivery properties (`src/native/note_queue/dispatch.rs` & `delivery.rs`):
1. **Follows moves by `^block-id`:** Locates the task globally by `block_id` if moved out of `task_path`.
2. **Zero `intent_digest` conflict:** Because the op only mutates the 1-character checkbox (`[ ]`/`[*]`/`[/]` → `[R]`) and strips `[keeps::]`, concurrent edits to the task title, tags, `[fresh::]`, relations, or child note bullets merge cleanly with **zero conflicts**.
3. **Automatic causal ordering:** `note_queue::enqueue::enqueue` automatically chains `after` onto any pending `anchor_task` / `claim_task` for the same task, guaranteeing `anchor_task → claim_task → review_task` delivery order even for ultra-fast agents.
4. **Silent `Plan::Done` on stale/closed/blocked:** If the task is already `[R]`, `[?]`, `[x]`, `[-]`, missing, or the agent note is now `accepted`/`dropped`/`next:`-superseded/unlinked, delivery returns `Plan::Done` (never `Plan::Hold`!).
5. **Single vault-locked transaction:** Inside `bob agents update` (`src/native/agents/cli.rs:446`), both the agent-note write and the queue append (on `notes.servers`) or direct task-line swap (on the Mac / non-queued hosts) run inside one `vault_rewrite::write_locked` critical section.
6. **Live-queue projection (`src/native/note_queue/projection.rs`):** Project pending `review_task` ops so server-side reads see the task's intended `[R]` state even before the Mac delivers.

### 6.2 Critical Operational Discovery: `notes.servers` Is Currently Off

Checking live vault state (`bob vault-sync status`) and `chezmoi` revealed an essential prerequisite:
- Bryan's Mac (`kellys-macbook-pro-local`, instance `i-8e4cfd0ba9c7`) **is already enrolled** (since 2026-12-23) and advertises the 5 existing v1 ops.
- **However**, `chezmoi: home/dot_config/bob/config.yml:399-400` still has:
  ```yaml
  # notes:
  #   servers: [athena, apollo]
  ```
  commented out! That means server-side queueing is currently **inactive** — servers still write task notes directly until that block is enabled. Follow `bob-cli: docs/vault-git-sync.md` ("Turning it on"): upgrade the Mac first so `enrolled` advertises `review_task v1`, then upgrade `athena`/`apollo`, then uncomment `notes.servers: [athena, apollo]` in `chezmoi`.

---

## 7. Cross-Repo Impact Map (All 6 Repositories + Vault)

Per the `sase_bob` bead instruction, `sase`, `bob-cli`, and `sase-bob` were all inspected alongside `bob-plugins`, `bob-mac-capture`, and `chezmoi`.

| Repository | Scope | Key Files & Changes |
| --- | --- | --- |
| **`sase`** (core) | **ZERO code changes** | Inspected `src/sase/` — core `sase` has zero coupling to Bob task checkbox symbols. It only owns `sase bead return` and the `bob` bead section; all vault mutations live in `sase-bob` → `bob-cli`. |
| **`bob-cli`** | **Primary owner** | • `src/native/task_status_hooks/settings.rs`: add `validate_review_status` (`R`, `ON_HOLD`) mirroring `validate_blocked_status`.<br>• `src/native/task_status_hooks/sync.rs` & `src/native/capture_task_toggle/task_update.rs`: `RankedStatus::NeedsReview > InProgress`; preserve `[R]` on Today/`=x`; clear `[keeps::]` on entry.<br>• `src/native/agents/cli.rs` (`run_update`): atomically apply or enqueue `review_task v1` on `review`/`review_thin`.<br>• `src/native/agents/{bind.rs,accept.rs,redo_cli.rs,drop_cli.rs}` & `src/native/task_complete/mod.rs:64`: add `'R'` to `is_completable_status`; reverse `[R] → [/]` on `bind`, `redo`, Gmail `accept`, and `drop`.<br>• `src/native/note_queue/{operation.rs,dispatch.rs,delivery.rs,projection.rs,installation.rs,overview.rs}`: add `review_task v1`.<br>• `src/native/plan_budget/{mod.rs,cli.rs}`: add `plan.max_review` (default `8`, or unset/configurable), off-Today & whole-lane `review` counts, `review_cap_exceeded`.<br>• `src/native/freshness/{mod.rs,fresh_policy.rs,scan.rs,state.rs}`: `[R]` uses `pending_interval`, walks in `REVIEW` tier before `PENDING`, `decide = false` (no decay).<br>• `src/native/walks/{mod.rs,agents.rs}`: add `"R"` to `walks/agents.rs:104` (**critical `]a` fix**); add `REVIEW` to `]w` and `w` excess.<br>• `src/native/task_status_groups/mod.rs`: map `'R'` to `StatusBucket::NextAndInProgress`.<br>• One-shot `bob agents backfill-review` (`--dry-run` / `--apply`).<br>• Docs (`docs/plan.md`, `docs/walks.md`, `docs/task-link-marks.md`, `docs/vault-git-sync.md`) + `decisions:needs-review-task-status`. |
| **`sase-bob`** | **Minimal** | All agent returns (`src/bob_sase/harvest.py` `dispatch_update`, late `failed → review` correction, `src/bob_sase/bridge.py` `refresh`/`bind_agent`, `macro_steps.py` `#bob`) already funnel through `bob agents update`. Update `src/bob_sase/bob_client.py:576` docstring & `UpdateResult` schema/models if `bob agents update` reports task transition metadata (e.g. `task_review_status: "applied" \| "queued" \| "skipped"`), verify `harvest.py:2698,3140` `_reports_closed_lane` ignores intentional no-ops, and refresh `tests/fixtures/bob/`. |
| **`bob-plugins`** | **UI, badges, cycler, walks** | • `plugins/bob-ledger-tools/src/070-ready-and-review.js`: add `review` section model (`symbol === "R"`, off-Today, `workBadgeTone(count, max_review)`).<br>• `plugins/bob-ledger-tools/src/073-agent-walk-model.js:14`: add `"R"` to `AGENT_WALK_OPEN_STATUSES` (**critical `]a` fix**).<br>• `plugins/bob-ledger-tools/src/148-task-link-marks.js`, `241tqa-plugin-snapshot-inert-markdown.js`, `styles.css`: add `needs-review` state, purple 270° SVG mask, and `◕` snapshot glyph.<br>• `plugins/bob-ledger-tools/src/290-plugin-today-and-location.js`: render `REVIEW N/cap` badge between `TODAY` (and `SNOOZED`) and `PENDING`, click-through to `dash#REVIEW Tasks`, emit `review_cap_exceeded`.<br>• `plugins/task-status-cycler/src/010-core.js`: add `"R"` to `FIXED_SYMBOLS` and all 4 open/closable symbol sets.<br>• `plugins/bob-navigation-hotkeys/src/230-schedule-review.js`: allow `Alt+N` release from `[R] → [ ]` and report `REVIEW` count. |
| **`bob-mac-capture`** | **Capture picker & display** | • Add `.needsReview` case to `CapturePickerTaskStatus` (decoding `"R"` from `bob` JSON) and `CaptureEditorPalette.swift:26-43` (`("eye.circle", .purple)`). Verify via `Scripts/macos-ci-check` before landing and `--landed` after push. |
| **`chezmoi`** | **User config** | • `home/dot_config/bob/config.yml`: add `plan.max_review: 8` right above `max_pending: 13`; uncomment `notes.servers: [athena, apollo]` after Mac advertises `review_task v1`. |
| **Vault (`~/bob/`)** | **Obsidian settings (applied by Bryan / Mac)** | • `.obsidian/plugins/obsidian-tasks-plugin/data.json`: register custom status `{ "symbol": "R", "name": "Needs Review", "nextStatusSymbol": "x", "availableAsCommand": true, "type": "ON_HOLD" }`.<br>• `.obsidian/snippets/task-statuses.css`: add purple `[data-task="R"]` checkbox rule.<br>• `dash.md`: add `### REVIEW Tasks` block (`status.symbol is R`, excluding Today & `#hide`) directly above `### PENDING Tasks`. |

---

## 8. Recommended Solution & Rollout Plan

### 8.1 Recommended Solution Summary

1. **Adopt Option C:** Add **`[R]` (`Needs Review`)** as a first-class Bob task status (`StatusType: ON_HOLD`, purple `#7852ee`, 270° purple SVG link ring, `eye.circle` in Mac Capture).
2. **Single atomic owner (`bob-cli`):** Trigger `[R]` directly inside `bob agents update` when an agent transitions to `review` or `review_thin` (from `[/]`, `[ ]`, or `[*]`, never overwriting `[?]`, `[x]`, or `[-]`), and pair it with symmetric `[R] → [/]` reverse transitions in `bind`, `redo`, Gmail `accept`, and `drop`. Core `sase` needs zero changes; `sase-bob` only updates its `bob agents update` result contract/fixtures.
3. **Conflict-free cross-host delivery:** Implement semantic `review_task v1` in `bob-cli`'s Note Queue (locating by `^block-id`, ignoring `intent_digest` so concurrent human edits never conflict, silent `Plan::Done` on closed/blocked/superseded tasks) and activate `notes.servers: [athena, apollo]`.
4. **Clean daily signal:** Render **`REVIEW N/8`** between `TODAY` and `PENDING` using `workBadgeTone(count, 8)`, reuse `freshness.pending_interval` (`1` day) with `REVIEW` walked ahead of `PENDING` in `]s`, keep `[R]` **off** the auto-decay ladder, include `REVIEW` in `]w`/`w` excess, and fix `]a` in both `bob-cli` and `bob-plugins` to accept `"R"`.
5. **Governance:** Author a new decision record `decisions:needs-review-task-status` documenting the empirical 39/54 trigger and superseding the "no waiting/review status" clause of `decisions:task-lanes-are-sticky`.

### 8.2 Strict Rollout Sequence (Avoids Queue Downgrade & Sync Hazards)

Because the Note Queue negotiates supported ops via the Mac's `enrolled` file (`docs/vault-git-sync.md`), rollout **must** follow this order:

1. **Phase 1 — Vault & Obsidian UI (backward-compatible):**
   Add `[R]` (`ON_HOLD`) to `obsidian-tasks-plugin/data.json`, add purple `[data-task="R"]` CSS to `task-statuses.css`, add `### REVIEW Tasks` to `dash.md`, and deploy updated `bob-plugins` (`bob plugins sync`) + `bob-mac-capture` (Mac CI green). At this point nothing writes `[R]` yet, so the vault stays calm.
2. **Phase 2 — `bob-cli` on the Mac FIRST:**
   Land `bob-cli` (with `review_task v1`, `]a`/`]w`/`]s` support, `plan.max_review`, symmetric agent hooks, and `bob agents backfill-review`), upgrade `bob` on `kellys-macbook-pro-local`, and run `bob vault-sync` twice so `enrolled` advertises `review_task v1` and pushes it to origin.
3. **Phase 3 — Servers (`athena`, `apollo`) + `sase-bob`:**
   Upgrade `bob-cli` and `sase-bob` on `athena` and `apollo`.
4. **Phase 4 — Enable Config in `chezmoi`:**
   Set `plan.max_review: 8` and uncomment `notes.servers: [athena, apollo]` in `chezmoi/home/dot_config/bob/config.yml`, then run `chezmoi update` on all machines.
5. **Phase 5 — One-Shot Backfill on the Mac:**
   Run `bob agents backfill-review --dry-run` (verify ~39 tasks match), then `bob agents backfill-review --apply` and `bob vault-sync`. Immediately verify `dash.md` and Today's badges shift from `PENDING 49/13` to `REVIEW ~39/8` + `PENDING ~10/13`.

### 8.3 Three Small Product Choices to Confirm Before Planning

Everything else in this design follows directly from existing Bob invariants; only three small taste/policy knobs warrant Bryan's quick nod before locking the implementation plan:

1. **`bob agents drop` behavior:** Should dropping an agent on a `[R]` task flip it back `[R] → [/]` (recommended — prevents phantom review items) or leave the task checkbox untouched?
2. **`failed` runs:** Keep `failed` agent runs in `[/]` (recommended — matches `REVIEW_NOTES` and `bob agents accept`, and `]a` already flags them red), or also move `failed` into `[R]`?
3. **Badge label:** Confirm crisp 1-word **`REVIEW 39/8`** (matching `PENDING`, `NEXT`, `READY`) vs a two-word `NEEDS REVIEW 39/8`.
