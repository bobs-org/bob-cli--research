# Research: Should Bob Add a New "Waiting For" Task Status (`^waitng-status`)?

> **Target task (`~/bob/bob.md:65–66`, created `2026-12-06`):**
> `- [*] #task Add new "waitng for" status! [created::2026-12-06] ^waitng-status`
> `- [ ] A task should either be able to be WIP and active (has an active task link in today's daily file) or Waiting, never Waiting and active or WIP and inactive.`

## Bottom Line

**Your itch is 100% real, your proposed invariant accidentally reveals a much cleaner design, and implementing `^waitng-status` literally as a 7th stored Tasks checkbox is a trap.**

1. **The empirical reality validates your frustration.** On `2026-12-06`, **7 of 7 (100%)** `[/]` tasks in your vault are inactive (off today's open Pomodoros) and waiting on async agents (`5 × athena agent`, `2 × apollo research`). Over the last 17 days (`2026-11-20` – `2026-12-06`), **158 of 178 (88.8%)** transitions into `[/]` landed immediately inactive (`x*` parked). Across Oct–Dec 2026, **603 of 664 (90.8%)** `WORK LOG` entries are delegated agent or async dev work. Yet Bob currently calls `[/]` three conflicting names — **"In Progress"** (Tasks status, headings, tooltips), **"WIP"** (`bob walks`, decay ladder, Rotten Log), and **"PENDING"** (`dash.md`, `bob plan`) — and paints parked agent tasks with the same loud amber `[/]` box as active mid-session work.
2. **Your own invariant proves a second stored checkbox carries zero bits of independent information.** Requiring *"WIP and active, or Waiting [and inactive], never Waiting and active or WIP and inactive"* defines a total function of existing state:
   $$\text{WIP} \iff [/] \land \text{isToday}, \qquad \text{Waiting} \iff [/] \land \neg\text{isToday}.$$
   Storing that split as two checkboxes (`[/]` vs `[w]`) resurrects the retired `#today`-tag anti-pattern (`decisions:today-is-read-from-the-ledger`), reverses sticky lanes (`decisions:task-lanes-are-sticky`), breaks the invariant for up to 15 minutes after hand edits or midnight rollovers until `bob task reconcile` rewrites the vault, empties `[/]` out of every off-ledger surface (`dash.md`, `]s`, `]w`, decay ladder), and hits **~226 status-coupled source files** across three repositories plus Obsidian Tasks `data.json` and the daily release train — all for zero new semantic information.
3. **Recommended solution (Option 2): Keep `[/]` as the sole stored checkbox and enforce the WIP/Waiting split as a read-time display mark + unified "Waiting" vocabulary.** Follow the exact proven pattern of `docs/blocked-marks.md` and `docs/today-marks.md`:
   - In Obsidian, `[/]` + `isToday == true` stays solid amber **WIP** (+ `🍅` Today mark); `[/]` + `isToday == false` renders on the same frame as a hollow-amber **Waiting** checkbox (reusing `docs/blocked-marks.md`'s contrast-verified waiting-family paint grammar, plus a hover tooltip surfacing the latest `WORK LOG` note like `Waiting · athena agent`).
   - Unify all off-ledger copy (`dash.md` `PENDING`, `bob-plan`, `bob walks`, `]s`/`]w` footers, decay card, `x*` park preview) from the three-way `In Progress / WIP / PENDING` split to **Waiting** (while active Today `[/]` remains **WIP**), keeping stored `[/]`, Obsidian Tasks `data.json`, config keys, and JSON schemas 100% backward-compatible.
   - Keep multi-day, date-gated waits on `[?]` Blocked + `[scheduled::]` / `#awaiting_reply` (`decisions:gmail-reply-wait-is-a-tagged-hold`).
   - If living with this for 2–4 weeks reveals you genuinely need *different behavior* for delegated Waiting vs paused multi-day human self-work (e.g., separate decay rules or separate Markdown sections), escalate cleanly to **Option 3** (stored sticky `[w]` via `x*`, active-only `[/]` reverting to `[*]` Next on unlink/midnight) — not literal Option 1.

---

## 1. Empirical Evidence from Your Live Vault (`~/bob/`)

All figures below were measured directly on `2026-12-06` from `~/bob/` (excluding `_templates`, `_conflicts`, `_generated`, and `done/` unless stated), `~/bob/.bob/stats/review/`, and vault git history.

### 1.1 Snapshot on `2026-12-06`: 100% of `[/]` Tasks Are Inactive Delegations

Active vault task counts: `[ ]` Ready **48**, `[*]` Next **18** (12 in Today's open Pomodoros, 6 Next-only), `[/]` In Progress **7**, `[?]` Blocked **556** (404 future-scheduled only, 152 with dependency/project blocks; **0** currently `#awaiting_reply`), `[x]` Done **816**, `[-]` Cancelled **135**.

Every single one of the **7** open `[/]` tasks right now is **inactive** (not in today's open Pomodoros) and waiting on an external agent or verification:

| Task | Ledger State Today (`20261206.md`) | Latest `WORK LOG` / `ROTTEN LOG` |
| --- | --- | --- |
| `bob#^worked-gap-time` | Closed `0810-0815` (`x*` parked) | `athena agent` |
| `bob#^fix-alt-j` | Closed `0755-0810` (`x*` parked) | `athena agent` |
| `bob#^fix-project-cancel` | Closed `0755-0810` (`x*` parked) | `athena agent` |
| `dev#^security-information-apollo` | Closed `0815-0825` (`x*` parked) | `athena agent` |
| `sase#^fix-hijack-escalate` | Closed `0815-0825` (`x*` parked) | `athena agent` |
| `bob_better_type_descs#^report-field-value-descs` | None today (from `2026-12-05`) | `apollo research` · kept 1× in WIP |
| `sase#^plans-in-research-swarms` | None today (from `2026-12-05`) | `apollo research` · `"Need to verify still!"` · kept 1× in WIP |

Look directly at `bob.md:61–84` under `### Next & In Progress`: `^fix-field-choice-edits` and `^waitng-status` sit right above the three `athena agent` tasks (`^worked-gap-time`, `^fix-alt-j`, `^fix-project-cancel`). Those three parked agent tasks wear a louder amber `[/]` box than the `[*] 🍅` tasks you are actually working on today. That immediate visual mismatch is almost certainly what triggered `^waitng-status` this morning.

### 1.2 Longitudinal Usage (Oct 1 – Dec 6, 2026): ~90% Delegated Waiting, ~10% Multi-Day Self-Work

Checking across 1–2 months rules out Sunday-morning recency bias and exposes the real split inside `[/]`:

- **Transitions into `[/]` (`2026-11-20` – `2026-12-06`, 17 days, git log):**
  - **178** transitions into `[/]` (`174` from `[*]`, `3` from `[ ]`, `1` from `[?]`).
  - Checking the daily note at the exact post-commit SHA: **158 (88.8%)** landed **inactive** (not in an open Pomodoro — parked with `x*`), while only **20 (11.2%)** landed **active** (still in an open Pomodoro).
  - Of those 20 active cases, **8** were daily-note tasks (`7 × ^gtd`, `1 × ^phone-call-w`), leaving just **12** non-daily active-WIP transitions in 17 days (**0.7/day**).
  - Exits from `[/]` over the same window (`181` total): **170 (93.9%)** → `[x]` Done, **6 (3.3%)** → `[-]` Cancelled, **4 (2.2%)** → `[*]` Next, **1 (0.6%)** → `[ ]` Ready.
- **Closed Pomodoro ledger (`2026-11-01` – `2026-12-06`, 36 daily notes):**
  - **372** completed (`~~`) vs **373** unstruck worked/parked links.
  - **334 of 373 (89.5%)** unstruck worked links carry async agent/dev subnotes (`athena agent`, `apollo research`, epics, PRs); only **39 (10.5%)** are non-agent (and many of those are `^gtd` or multi-session reading/writing like `sase#^ref-the-ai-native-sdlc-playbook`, `sase_blog#^ref-sase-blog-zettel-album-additions`, `sase_blog#^reconcile-sase-blog-contents`).
  - **313 of 373 (83.9%)** are never linked to a later Pomodoro in the window — they wait off-ledger and close directly.
- **`WORK LOG` corpus (Oct–Dec 2026, including `done/`):**
  - **603 of 664 (90.8%)** entries are async agent/dev delegation; **56 (8.4%)** are self-work/verification/other (many still async: `"This should run overnight!"`, `"Need to verify this still!"`, `"Applied to Ramp..."`); **5 (0.8%)** are explicit human/external waits.
- **Morning review journal (`~/bob/.bob/stats/review/`, Nov 1 – Dec 6, 430 `pending` tier answers):**
  - **271 (63%) `done`** (checking off completed agents/work directly in `]s`), **78 (18%) `keep`**, **77 (18%) `today`**, **2 (0.5%) `defer`**, **2 (0.5%) `sequence`**.
  - Crucially, the **77 `pending → today`** pulls are heavily concentrated in a small set of multi-day human self-work tasks: `sase.md#ref-the-ai-native-sdlc-playbook` (**15×**), `sase.md#fix-decision-memory-web` (**13×**), `sase_blog.md#s0-spike` (**10×**), `cash.md#picture-of-real-id-paper` (**6×**), `bob.md#ref-what-to-write-in-period-notes` (**4×**).
- **Rotten Log decay telemetry (vault + `done/`):** **73** `kept N× in WIP` entries vs only **3** `WIP → Next` steps — meaning `[/]` turns over rapidly (usually 0–2 days) and almost never lingers past the 2-keep decay threshold.
- **Prior precedent in your own vault:**
  - `done/bob_done.md:260–262` (`2026-09-30`): `- [-] #task Add support for =*N and =x*N syntax and new "submitted" task status! ^submitted-status` — cancelled the same day with *"No need for this. WIP status should fill this role."*
  - `decisions:gmail-reply-wait-is-a-tagged-hold` (`2026-11`): explicitly rejected adding a `[w]` waiting checkbox for Gmail holds because future-dated holds belong in derived Blocked `[?]`.

---

## 2. Critique of the Plan (`^waitng-status`)

### 2.1 What Is Right About Your Instinct

1. **The three-name identity crisis on `[/]` is genuinely confusing.** Today `[/]` is called **"In Progress"** in Obsidian Tasks (`data.json`), `### Next & In Progress` (`src/native/task_status_groups/mod.rs:14`), tooltips, and `bob capture`; **"WIP"** in `bob walks` (`src/native/walks/mod.rs:176,357`), the decay ladder (`docs/decay-ladder.md`), and `ROTTEN LOG`; and **"PENDING"** on `dash.md` and `bob plan`. The walker footer literally ships a legend `WIP = PENDING` (`bob-ledger-tools/src/120-freshness-footer.js:856`) just to translate Bob's own jargon.
2. **Visually distinguishing active Today work from parked off-ledger work is valuable.** When `bob.md` mixes `[*] 🍅` tasks planned right now with `[/]` tasks delegated to `athena`, the amber `[/]` box shouts louder than the active tasks.
3. **Forbidding `(WIP, inactive)` and `(Waiting, active)` shows strong anti-bloat intuition.** You instinctively avoided creating a messy 4th active lane where inactive WIP and inactive Waiting overlap and require manual housekeeping.

### 2.2 Five Serious Flaws in Implementing `^waitng-status` Literally as a Stored Status

#### Flaw 1: The Zero-Bit Theorem (Redundant Stored State)

Look at the 2×2 truth table of your requirement bullet:

| Stored Status | Active (`isToday == true`) | Inactive (`isToday == false`) |
| --- | --- | --- |
| **WIP (`[/]`)** | Allowed | **Forbidden** (must flip to Waiting) |
| **Waiting (`[w]`)** | **Forbidden** (must flip to WIP) | Allowed |

Because every legal state is uniquely determined by `(was_started) × (isToday)`, a second stored checkbox `[w]` encodes **zero independent bits of information** relative to the existing `[/]` checkbox + ledger `isToday`. Everything the invariant distinguishes is already known at read time.

#### Flaw 2: Resurrects the Retired `#today`-Tag Anti-Pattern & Breaks Sticky Lanes

In September 2026, `decisions:today-is-read-from-the-ledger` and `research:202609/retire_now_sticky_lanes_ledger_today` explicitly rejected mirroring today's ledger onto task lines (`#today`), because doing so causes write churn, editor races, multi-machine sync conflicts (`athena` / `apollo` / `mac`), and up to 15-minute staleness between `bob task reconcile` runs.

Enforcing a stored `[/]` ↔ `[w]` bijection puts that exact ledger-mirroring churn directly on the checkbox:
- **Reverses `decisions:task-lanes-are-sticky`:** *"Removing a link never changes the lane: the hooks, Ctrl+Shift+Enter, `@route+id!`, `=x~K`, `=~K`, and hand deletion."* Every unlink path would now have to mutate `[/]` → `[w]`.
- **Midnight invariant breach:** At `00:00:01`, every `[/]` left in yesterday's open Pomodoros becomes an illegal `(WIP, inactive)` row until `bob task reconcile` runs (up to 15 minutes later, or hours later while the laptop sleeps), rewriting every affected note in git.
- **Hand-edit drift:** Typing or deleting a link in `20261206.md` leaves the vault violating the invariant until reconcile runs, forcing every reader to handle the "forbidden" states anyway.
- **Ping-pong git churn:** A task like `^ref-the-ai-native-sdlc-playbook` (pulled into Today 15 times in November) would bounce `[w]` → `[/]` → `[w]` **30 times** in git history with zero semantic change.

#### Flaw 3: Empties `[/]` Out of Every Off-Ledger Bob Surface

Check how Bob's existing views filter Today:
- `dash.md` `### PENDING Tasks` excludes `isToday` and `isSnoozedToday`.
- `bob freshness` (`]s` review walk) excludes planned-today rows.
- `bob walks` (`w` lane attention and `]w` walk) excludes planned-today rows (`docs/walks.md:62`).
- Task decay (`decisions:task-decay-is-one-ladder`) never fires on Today-linked rows.

Under the literal invariant, **every** `[/]` task has `isToday == true`, so **`[/]` would have literally 0 rows in `dash.md` (outside `TODAY`), 0 rows in `]s`, 0 rows in `]w`, and 0 rows in the decay ladder!** Every off-ledger surface would see exclusively `[w]`, and `[/]` would exist only as a transient badge inside Today that vanishes at midnight.

#### Flaw 4: Semantic Edge Cases Not Yet Resolved

1. **Paused multi-day self-work (~10% of `[/]`, high touch):** When you stop reading `^ref-the-ai-native-sdlc-playbook` at 17:00 or leave `^reconcile-sase-blog-contents` unfinished overnight, you are not "waiting for" anyone — you are paused on your own work. Under the literal rule, midnight flips it to **Waiting**. (Even for an agent task like `sase#^plans-in-research-swarms`, once the agent finishes and you log `"Need to verify still!"`, it is no longer waiting externally.)
2. **Snoozed tasks (`## Snoozed`, `docs/snooze.md`):** A task snoozed for 2 hours today has `isToday == false` (its link moved out of `## Pomodoros` into `## Snoozed`). Under a stored bijection, snoozing a `[/]` task rewrites it `[/]` → `[w]`, and `bob snooze wake` rewrites it `[w]` → `[/]` two hours later.
3. **Overlap with Gmail `#awaiting_reply` and future-scheduled waits (`decisions:gmail-reply-wait-is-a-tagged-hold`):** Bob already has a dedicated, well-designed external-wait mechanism: `[?]` + `[scheduled:: YYYY-MM-DD]` (and `#awaiting_reply` for Gmail, rendering a hollow paper-plane `[✈]` per `docs/blocked-marks.md`). That mechanism hides multi-day waits off `dash.md` until a nudge date and resurfaces them as `TICKLER` on arrival. A new Waiting lane does not replace date-gated holds — so the boundary between **daily-reviewed Waiting** (same-day/overnight agents) and **date-gated hidden Waiting** (`[?]` + `[scheduled::]` / `#awaiting_reply`) must be explicit.
4. **Status-group headings (`src/native/task_status_groups/mod.rs`):** Area/project notes group tasks under `### Next & In Progress`, `### Blocked`, `### Done & Canceled`. If Waiting became its own heading (`### Waiting`), every link/unlink/midnight rollover would physically move entire task blocks across headings inside `bob.md` and `sase.md`!

#### Flaw 5: Massive Cross-Repo Blast Radius & Obsidian Tasks Limits

Adding a 7th stored checkbox status is one of the highest-blast-radius changes possible in Bob:
- **Obsidian Tasks `StatusType` ceiling:** Verified in `~/bob/.obsidian/plugins/obsidian-tasks-plugin/main.js` — Tasks has only 6 non-empty types (`TODO`, `IN_PROGRESS`, `ON_HOLD`, `DONE`, `CANCELLED`, `NON_TASK`). `[*]` Next and `[?]` Blocked already share `ON_HOLD`, so `[w]` becomes a **third `ON_HOLD` status**, requiring symbol-specific filters across queries and plugins.
- **Verified source footprint across all three repos:**
  - `bob-cli`: **88** `src/` files reference `TaskStatusType`, `RankedStatus`, `InProgress`, `status_symbol`, `pending_interval`, `max_pending`, or `pending_keeps` (including `task_status_hooks/sync.rs` & `model.rs`, `task_status_groups/mod.rs`, `capture_pomodoro_close/linked_tasks.rs`, `capture_task_toggle/task_update.rs`, `capture_complete/`, `freshness/`, `plan_budget/`, `walks/`, `snooze/`, `task_complete/`, `task_cancel/`, `task_relations/`).
  - `bob-plugins`: **93** source files across `bob-ledger-tools`, `bob-navigation-hotkeys`, `task-status-cycler` (`FIXED_SYMBOLS`, `DEPENDENCY_OPEN_TASK_SYMBOLS`), and `block-id-prompt` — plus vault CSS snippets and `dash.md`.
  - `bob-mac-capture`: **45** Swift source files across `CaptureCore` and `BobMacCapture` (`CapturePomodoroClosePresentation`, `TaskLinkPickerPresentation`, `CaptureAgendaPresentation`, `CompletionRowContent`, `WalkAttentionTone`, etc.).
- **Release-train & mixed-version risk (`decisions:bob-cli-releases-ride-a-daily-train`):** `bob-cli` ships at most once per New York day. Any host (`athena`, `apollo`, `mac`, iOS Obsidian) running an older binary or plugin treats an unrecognized `[w]` inconsistently (e.g., `task_status_hooks/sync.rs:1886` skips unrecognized statuses; `task-link-marks.md` TR7 falls back to a Ready ring; `task-status-cycler` refuses cycling).

---

## 3. Comparing the Four Architectural Approaches

| Dimension | **Option 1 (Literal Spec):** Stored `[w]` + derived `[/]`↔`[w]` bijection | **Option 2 (Recommended):** Display-only Waiting/WIP split on existing `[/]` + unified "Waiting" vocabulary | **Option 3 (Best Stored Alt):** Stored sticky `[w]` (from `x*`) + active-only `[/]` (reverts to `[*]` on unlink/midnight) | **Option 4 (Orthogonal):** Independent stored `[w]` + sticky `[/]` (drops "never WIP & inactive") |
| --- | --- | --- | --- | --- |
| **Enforces "WIP & active or Waiting & inactive"** | Only eventually (up to 15m drift after hand edit / midnight) | **100% exact by construction, frame-instant, zero drift** | Yes (reconcile reverts the ~0.7/day active `[/]` at midnight) | No (explicitly allows WIP & inactive) |
| **Aligns with `today-is-read-from-the-ledger` & `task-lanes-are-sticky`** | **Violates both** | **100% aligned** (zero disk writes) | Breaks sticky `[/]` (demotes `[/]` → `[*]` on unlink/midnight) | Keeps sticky lanes, adds a 4th active lane |
| **Separates delegated wait (~90%) from paused self-work (~10%)** | No (both become `[w]`) | No (both render Waiting off-Today; `Alt+[/]` already pauses self-work to Next `[*]`) | **Yes** (`x*` → `[w]`, `x` + midnight → `[*]`; loses started-self-work priority over unstarted Next in `]s`) | **Yes**, but creates a 0–2 item `WIP` lane beside a 7–14 item `Waiting` lane |
| **Blast radius** | **Very High** (~226 files, 3 repos, Tasks `data.json`, release skew) | **Low–Medium** (~12–20 files; mostly `bob-ledger-tools` mark + copy polish; zero breaking schemas) | **Very High** (~226 files, 3 repos, Tasks `data.json`, release skew) | **Extreme** (Option 3 + 10th walk tier, 5th dash lane/chip, new decay rung, new cap) |
| **Git diff churn** | High (every link/unlink/midnight rewrites notes) | **Zero** | Low–Medium (~0.7/day midnight `[/]`→`[*]` + `[w]` link flips) | Low (explicit transitions only) |
| **Reversibility** | Painful (vault migration + Tasks `data.json` + queries) | **Trivial** (one session toggle; Markdown stays `[/]`) | Painful | Painful |

### Why Option 2 Wins Now — and Why Option 3 Beats Options 1 & 4 If You Ever Need Stored `[w]`

- **Option 1 (Literal) is strictly dominated by Option 2.** Option 1 and Option 2 encode the exact same state machine (`WIP = [/] ∧ isToday`, `Waiting = [/] ∧ ¬isToday`), but Option 2 enforces the invariant instantaneously with zero disk writes, zero git churn, zero release-train skew, and ~10× smaller implementation cost.
- **Option 4 (Orthogonal 4th lane) fails the census test.** On `2026-12-06`, an independent off-ledger `WIP` lane would contain **0** tasks while `Waiting` contains **7**; across 17 days it would average 0–2 tasks. Paying a 10th review tier, a 5th dash section/chip, and a 7th stored status for a 0–2 item bucket violates Bob's minimalism.
- **Option 3 (Sticky `[w]` via `x*` + active-only `[/]` reverting to `[*]`) is the only genuinely coherent stored-status alternative.** It preserves Bryan's exact invariant *and* adds a real semantic bit: `x*` (Park) means *"ball is in someone else's court → `[w]` Waiting"*, while `x` (Continue) + midnight/unlink means *"my own paused work → `[*]` Next"*. Its real trade-offs are (a) losing "already-started self-work reviews ahead of unstarted Next" in `]s` (which pulled `^ref-the-ai-native-sdlc-playbook` 15× and `^s0-spike` 10× from `pending`), (b) still paying the ~226-file 3-repo migration cost, and (c) still rewriting `[/]` → `[*]` at midnight and `[w]` → `[/]` on link. That price is only worth paying if Option 2 proves insufficient in real use.

```mermaid
---
title: "How should Bob separate active WIP from Waiting?"
accTitle: "Read-time split of started tasks into active WIP and Waiting"
accDescr: "A started task keeps the single stored slash checkbox; today's open Pomodoro ledger decides at read time whether it displays as active WIP or Waiting, while multi-day holds stay Blocked."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 22
    wrappingWidth: 260
---
flowchart TD
  STORED["`**Stored lane: slash checkbox**<br/>One Markdown status on disk`"]
  Q{{"`**In today's open<br/>Pomodoro?**`"}}
  WIP["`**Active WIP**<br/>Solid amber box, Today list`"]
  WAIT["`**Waiting**<br/>Hollow amber box, Waiting lane`"]
  HOLD["`**Date-gated hold: ? box**<br/>Future schedule or Gmail wait`"]
  STORED -->|"read-time check"| Q
  Q -->|"Yes (link, x, wake)"| WIP
  Q -->|"No (x*, unlink, midnight)"| WAIT
  WAIT -.->|"multi-day wait<br/>add scheduled date"| HOLD
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class STORED,HOLD focus
  class Q decision
  class WIP,WAIT outcome
```

*Caption: Keep `[/]` as the sole stored started-lane checkbox and split active Work In Progress (WIP) from Waiting at read time using today's open Pomodoro ledger (`x` = carried Pomodoro close, `x*` = parked Pomodoro close); multi-day date-gated holds stay on derived `[?]` Blocked via `[scheduled::]` or Gmail `#awaiting_reply`.* *(Verified via Mermaid CLI 12.0.0 PDF config: 589.3 × 740 px, 100.0% fit.)*

---

## 4. Adjusted Requirements

Every change from the literal `^waitng-status` wording is marked **ADJ**:

| ID | Adjusted Requirement | Rationale |
| --- | --- | --- |
| **ADJ-1** | **Fix spelling:** `"Waiting"` / `"Waiting For"` (note typo `"waitng"` in `^waitng-status`). | Avoid baking a typo into UI/docs/IDs. |
| **ADJ-2** | **No new stored checkbox or Tasks status.** Keep the 6 stored statuses (` `, `*`, `/`, `?`, `x`, `-`). Enforce *"WIP iff active, Waiting iff inactive"* as a **read-time display projection** on `[/]` using `todayCache` (`isToday`), not a reconciled disk write. | Zero independent bits in the literal spec; preserves `decisions:today-is-read-from-the-ledger` and `decisions:task-lanes-are-sticky`; zero drift, zero git churn, ~10× smaller blast radius. |
| **ADJ-3** | **Define "active" strictly as `isToday(task)`** (live dedicated Task Link under today's open Pomodoros — `docs/plan.md#today`). Snoozed `[/]` tasks (`## Snoozed`, `isToday == false`) render as Waiting alongside their `⏰` snooze mark until `bob snooze wake` moves them into an open Pomodoro, at which point they flip instantly to active WIP + `🍅`. | Matches your exact wording (*"active task link in today's daily file"*), keeps `Today` single-definition, and avoids treating a task waiting for 15:30 as active WIP. |
| **ADJ-4** | **Retire the 3-way `In Progress / WIP / PENDING` naming split on off-Today surfaces.** Off-Today `[/]` is labeled **Waiting** (`WAITING` in `dash.md`, `bob-plan`, `bob walks`, `]s`/`]w` footers, decay card, Rotten Log, and `x*` park preview); Today-linked `[/]` is **WIP** (keeping Obsidian Tasks' stored name `"In Progress"`). | Every off-Today surface already excludes `isToday`, so 100% of their `[/]` rows are Waiting under your rule. Eliminates the `WIP = PENDING` legend hack. |
| **ADJ-5** | **Keep config keys, CLI/JSON fields, and Markdown headings backward-compatible.** `plan.max_pending`, `freshness.pending_interval`, `freshness.decay.pending_keeps`, JSON `"pending"`/`"in_progress"` keys, and `### Next & In Progress` (no `### Waiting` section relocation) stay intact. | Zero breaking contract bumps (`!`), zero mixed-version breakage across `athena`/`apollo`/`mac`/iOS, and zero midnight task-relocation churn in area/project notes. |
| **ADJ-6** | **Preserve `[?]` + `[scheduled::]` / `#awaiting_reply` as the multi-day, date-gated wait mechanism.** Document the two-tier boundary: `[/]` off-Today = daily-checked active waiting (agents, same-day/overnight handoffs); `[?]` + future `[scheduled::]` / `#awaiting_reply` = date-gated waiting hidden off `dash.md` until nudge/reply (`decisions:gmail-reply-wait-is-a-tagged-hold`). | Prevents splitting Blocked derivation or losing automatic hiding + `TICKLER` resurfacing for multi-day external waits. |
| **ADJ-7** | **Keep existing `Alt+[/]` pause-to-Next as the escape hatch for paused self-work.** If you finish a Pomodoro on multi-day self-work (`^ref-the-ai-native-sdlc-playbook`) and do not want it shown as Waiting tomorrow, `Alt+[/]` on its Task Link already moves `[/]` → `[*]` Next (with optional Work Log). | Handles the ~10% self-work case with zero new keymaps or lanes. |
| **ADJ-8** | **Set explicit reopen triggers for Option 3 (stored `[w]`).** Reopen only if (a) paused self-work needs distinct decay/review cadence from delegated Waiting, (b) raw Markdown / headless `bob query` / plugins-off mobile genuinely requires a separate `### Waiting` group, or (c) `sase` agent completion automation needs a distinct machine-writable target state. | Keeps Option 2 cleanly extensible: every visual token and `WAITING` label carries straight into Option 3 with zero throwaway work. |

---

## 5. Recommended Solution & Implementation Blueprint

### 5.1 Visual & Interaction Design (`bob-ledger-tools` — Waiting Marks on `[/]`)

Follow the exact architecture of `docs/blocked-marks.md` (`api.blockMarks`) and `docs/today-marks.md`:

1. **Classification (pure, O(1), synchronous, zero disk reads):**
   - Applies only to `#task` lines whose stored checkbox is `/` outside code/fences, when `todayCache` is ready for the current local day.
   - If the task has a unique trailing `^id` and its resolved key is in `todayCache.rank` (`isToday == true`): **Active WIP** — renders today's solid amber `[/]` box + 14% amber tint + 2 px solid amber rail + `🍅` Today mark (and `◐` in today's daily ledger).
   - Otherwise (`isToday == false`, including tasks without a `^id` since they cannot be linked in today's ledger): **Waiting** — sets `data-bob-waiting="true"` on the Live Preview `.HyperMD-task-line[data-task="/"]` (`Decoration.line`) and Reading-view `li.task-list-item[data-task="/"]`.
   - **Truthful or neutral:** while `todayCache` is cold or after date rollover before revalidation, omit `data-bob-waiting` so rows stay neutral plain `[/]`. Canonical daily notes stay neutral (matching `docs/today-marks.md`).
2. **Glyph & Paint Grammar (consistent with `docs/blocked-marks.md`):**
   - **Shape carries meaning; color stays inside the amber budget** (`docs/task-tag-marks.md` notes the hue budget is already spent — no 7th rainbow hue):
     - **Active WIP (`isToday == true`):** solid amber box (`--task-status-in-progress`), white `/`, 14% row tint, 100% 2 px rail, plus `🍅`. Reads loud and immediate.
     - **Waiting (`isToday == false`):** **hollow amber box** (`1.5px` amber border, `12%` amber wash, stroked **hourglass** or **clock** SVG mask on a `16×16` viewBox with `stroke-width: 2.1` matching `docs/blocked-marks.md`), quieter **5.5% row tint** and **45% rail opacity**. Immediately recedes beside active `[*] 🍅` and solid `[/] 🍅` rows in `bob.md`!
     - Verify ≥ 4.5:1 glyph-on-wash-on-tint contrast in both light and dark default Obsidian themes via a node contrast test (mirroring `scripts/test-ledger-tools-block-marks-contrast.cjs`).
3. **Hover Tooltip & `aria-label` (lazy `mouseover`, same as `blockMarks`):**
   - Line 1: `Waiting · <latest WORK LOG summary>` when a direct-child `🛠️ WORK LOG` entry is visible under the task in the live editor/DOM (e.g., `Waiting · athena agent · 08:15`), else `Waiting · off today's plan`.
   - Line 2: `Ctrl+Shift+Enter to pull into today · Alt+N to release`.
4. **Tasks Query Results (`dash.md`):**
   - Because `### WAITING Tasks` (renamed from `### PENDING Tasks`) excludes `isToday`, **100%** of `[data-task="/"]` rows inside `### WAITING Tasks` are Waiting rows, and **100%** inside `### TODAY Tasks` are Active WIP rows! CSS scoped to the query block or `dash.md` renders the hollow Waiting glyph cleanly on `dash.md` without JS DOM surgery.
5. **Reversibility & Refresh:**
   - Session toggle `Toggle Waiting marks` (`body.bob-waiting-marks`, on by default, popout-synced).
   - Reuses `todayCache`'s exact invalidation triggers (`metadataCache` `changed` on today's daily note, midnight rollover, focus/visibility resume) — so `Ctrl+Shift+Enter` link/unlink, `x*` close, `bob snooze wake`, and midnight flip the checkbox between solid WIP and hollow Waiting on the same frame!

### 5.2 Unified Vocabulary Rollout (Eliminating `In Progress / WIP / PENDING` Drift)

| Surface | Today | Proposed (Option 2) | Breaks Contracts? |
| --- | --- | --- | --- |
| `dash.md` section & chip | `### PENDING Tasks` · `PENDING 7/13` | `### WAITING Tasks` · `WAITING 7/13` | No (query stays `status.type is IN_PROGRESS` + `!isToday`) |
| Daily `bob-plan` chip | `PENDING 7/13` | `WAITING 7/13` (tooltip: `7 waiting; whole lane 7/13; 0 active WIP in TODAY`) | No |
| `bob walks` (`src/native/walks/mod.rs`) & Mac `w` | `WIP 12/10`, tier label `WIP` | `WAITING 12/10`, tier label `WAITING` (or `WAIT` in compact footer) | Additive label copy; JSON `lane: "pending"` unchanged |
| `]s` / `]w` walker footers (`bob-ledger-tools`) | `WIP` + legend `WIP = PENDING` | `WAITING` (removes `WIP = PENDING` legend!) | No |
| Decay card & `ROTTEN LOG` (`bob-navigation-hotkeys`) | `kept 1× in WIP` · `WIP → Next` | `kept 1× in Waiting` · `Waiting → Next` (parser still accepts legacy `WIP` entries!) | No (`docs/freshness.md` already supports legacy Rotten Log formats) |
| `bob capture 'x*'` & Mac Capture close preview | `Parked · not carried · stays in progress` | `Parked → Waiting · not carried` (plain carried `x` reads `Continue · WIP`) | No (presentation text only) |
| Capture `^` picker group (`in_progress`, off-Today) | `In Progress` | `Waiting` (Today-linked rows stay in `Today` / `queued`) | No (display header only) |
| Stored checkbox, Tasks `data.json`, `bob task reconcile`, `config.yml` | `[/]`, `In Progress`, `max_pending`, `pending_interval`, `pending_keeps` | **Unchanged** | **Zero breaking changes** |

### 5.3 Phased Implementation Sequence

1. **Phase 1 — Display-only Waiting marks (`bob-plugins`: `bob-ledger-tools`) + contract (`bob-cli/docs/waiting-marks.md`).**
   - Pure classifier + hollow-amber Waiting glyph mask + contrast test + Live Preview `Decoration.line` + Reading post-processor + `WORK LOG` hover tooltip + `Toggle Waiting marks` command + real-Obsidian e2e check.
   - Immediately solves the visual friction in `bob.md`, `sase.md`, and every area/project note with zero vault edits.
2. **Phase 2 — Unified "Waiting" off-ledger copy (`bob-cli`, `bob-plugins`, `bob-mac-capture`, `~/bob/dash.md`).**
   - Update `dash.md` heading/chip (`WAITING`), `bob-plan` chip, `bob walks` labels (`src/native/walks/mod.rs:176,357`), walker footers (`120-freshness-footer.js`, `123-lane-walker-footer.js`), decay card & Rotten Log copy (`050-decay-planner.js`, `052-decay-ladder-step-planner.js`, `195-rotten-keep.js` — keeping legacy `WIP` log parsing), and `x*` / picker labels in `bob-cli` & `bob-mac-capture`.
   - Record one short decision record (`decisions:waiting-is-off-today-started-work`) documenting the display-only split, the two-tier boundary with `[?]` date holds, and the reopen triggers for Option 3.
3. **Phase 3 (Optional, only if friction appears in practice):**
   - If entering Waiting *without* running a Pomodoro first becomes frequent (only 3 `[ ] → [/]` transitions in the last 17 days), add a `Wait` action to the Task Card (`Ctrl+Shift+P`) that sets `[/]` without linking.
   - Evaluate after 2–4 weeks against **ADJ-8** reopen triggers before ever considering stored `[w]` (Option 3).

---

## 6. Governing Decisions & Verified Sources

- **SASE Decision Records consulted (`sase memory read`):**
  - `decisions:task-lanes-are-sticky` — sticky `[*]`/`[/]`, unlink never changes lane, prior cancellation of `^submitted-status`, R12 (`[/]` stays `IN_PROGRESS`).
  - `decisions:today-is-read-from-the-ledger` — Today is read-time from open Pomodoros, never written onto task lines.
  - `decisions:task-status-is-derived` — derived Blocked `[?]` and historical retirement of authored `[B]`.
  - `decisions:gmail-reply-wait-is-a-tagged-hold` — explicit rejection of a `[w]` waiting checkbox for date-gated holds.
  - `decisions:task-decay-is-one-ladder` — WIP → Next → Ready → P1–P4 decay ladder (`pending_keeps: 2`).
  - `decisions:review-walk-is-tiered` & `decisions:recurring-occurrences-walk-when-due` — 9-tier `]s` walk order and daily `pending_interval` review.
  - `decisions:w-count-reads-lane-excess` — `bob walks` `w` attention over off-today WIP/NEXT/READY.
  - `decisions:task-block-anatomy` — closed task-block child role grammar and display-only marks.
  - `decisions:ready-is-freshness-gated`, `decisions:projects-block-from-prj-line`, `decisions:unblocked-tasks-resurface-as-ticklers`, `decisions:unblocked-tasks-are-offered`, `decisions:capture-link-drops-blocking-deps`, `decisions:answering-advances-the-walk`, `decisions:bob-cli-releases-ride-a-daily-train`.
- **Prior Unrelated Research (`sase artifact read`):**
  - `research:202609/retire_now_sticky_lanes_ledger_today/retire_now_sticky_lanes_ledger_today.md`
  - `research:202611/task_decay_ladder/task_decay_ladder.md`
- **Codebase & Docs Verified:**
  - `bob-cli`: `src/native/task_status_hooks/{model.rs,sync.rs}`, `src/native/task_status_groups/mod.rs`, `src/native/capture_pomodoro_close/{selection.rs,linked_tasks.rs}`, `src/native/capture_task_toggle/task_update.rs`, `src/native/walks/mod.rs`, `src/native/plan_budget/{mod.rs,today.rs}`, `docs/{concepts/tasks-and-lanes.md,task-status-hooks.md,plan.md,walks.md,freshness.md,decay-ladder.md,blocked-marks.md,today-marks.md,task-link-marks.md,capture.md,snooze.md}`.
  - `bob-plugins`: `plugins/bob-ledger-tools/src/{070-ready-and-review.js,120-freshness-footer.js,123-lane-walker-footer.js,143-today-marks.js}`, `plugins/bob-navigation-hotkeys/src/{050-decay-planner.js,052-decay-ladder-step-planner.js,195-rotten-keep.js,220-property-targets.js,245-task-link-lane.js}`, `plugins/task-status-cycler/src/{010-core.js,020-schedule-and-logs.js}`, `plugins/block-id-prompt/src/130-plugin-task-link-open-and-notices.js`.
  - `bob-mac-capture`: `Sources/CaptureCore/{CapturePomodoroClosePresentation.swift,TaskLinkPickerPresentation.swift,CaptureAgendaPresentation.swift,CompletionRowContent.swift,WalkAttentionTone.swift}`.
  - Live vault (`~/bob/`): `bob.md`, `dash.md`, `blocked.md`, `rotten.md`, `2026/20261205.md`, `2026/20261206.md`, `done/bob_done.md:260–262`, `.obsidian/plugins/obsidian-tasks-plugin/{data.json,main.js}`, `.obsidian/snippets/*.css`, `.bob/stats/review/*.jsonl`, `~/.config/bob/config.yml`, and git history (`2026-11-20` – `2026-12-06`).
