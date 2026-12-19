# Today Walk (`]t`) in Obsidian: Critique, UX Design, and Implementation Blueprint

**Subject:** `^today-walk` in `~/bob/bob.md`  
**Scope:** `bob-plugins` (`bob-ledger-tools`, `bob-navigation-hotkeys`), `~/bob/obsidian_vimrc.md`, `bob-cli` docs & SASE memory (`glossary`)  
**Governing decisions consulted:** `decisions:today-is-read-from-the-ledger`, `decisions:idle-capture-mirrors-walk-attention`, `decisions:review-attention-follows-the-walk`, `decisions:w-count-reads-lane-excess`, `decisions:answering-advances-the-walk`, `decisions:task-move-never-advances-the-walk`, `decisions:successor-jump-parks-the-walk`, `decisions:closing-a-planned-task-asks-how-long-it-took`, `decisions:open-pomodoro-names-follow-task-links`, `decisions:tree-notes-walk-sibling-rings`

---

## 1. Executive Summary & Verdict

**Verdict: Yes — this is a genuinely high-value feature, not bloat.**

Bob currently has four first-class bracket walks: `s` (freshness review), `w` (off-Today work lanes), `n` (neighboring note links), and `b` (bank rows). Both task walks (`]s` and `]w`) **deliberately exclude Today-linked tasks** (save `#gtd` PRE/POST checklists in `]s`). As a result, the single highest-leverage working set in the vault — the 5–15 open tasks committed under today's open Pomodoros, typically scattered across 3–8 area and project notes — is the **only active task set with no keyboard walk**. Today, moving between planned tasks in Obsidian requires bouncing back through `YYYY/YYYYMMDD.md` or `dash.md` every single time.

Adding **Today walk (`t`)** as a dedicated 5th bracket-walk family completes the daily execution loop (`review → today → lanes → notes → bank`) while keeping `]w` pure and giving Today its own tight, wrapping, Pomodoro-grouped execution ring.

### Recommended Solution at a Glance

- **Keymaps (`~/bob/obsidian_vimrc.md`):** `]t` / `[t` step open Today tasks; `]T` / `[T` jump to the first open task of the next / previous **occupied open Pomodoro** (cycling). Counted `N]t`, `N[t`, `N]T`, `N[T`, and repeats `]]` / `[[` and `]}` / `[{` work identically to `s`, `w`, `n`, and `b`.
- **Selector (`bob-navigation-hotkeys`):** Expand `[[ s w n b ]]` to **`[[ s t w n b ]]`** (`api.walkMode` v8) — placing `t` directly between `s` (morning review) and `w` (off-Today lanes), matching the daily workflow and the `dash.md` / `bob-plan` Work badge order (`TODAY · PENDING · NEXT · READY`).
- **Membership & Order (`bob-ledger-tools` `api.todayWalk` v1):** Strict reuse of the canonical ledger-derived Today rule (`decisions:today-is-read-from-the-ledger`, `docs/plan.md#today`) over `todayCache` + live Tasks cache — **running-first group order** (unique open timed Pomodoro first, then remaining occupied open Pomodoros in ledger order; links within each entry in ledger order; deduplicated by `(path, blockId)`).
- **Navigation-only & Safe:** Never writes the vault, never spawns `bob`, never auto-advances on task edits/closes, and never mutates `]s` state. Uses `landOnWalkEntry` (safe save/clobber check, `<C-o>` Vim jump history, one stale retry) plus an **`afterKeys`/`beforeKeys` anchor-gap** so pressing `]]` after closing, unlinking, or snoozing a Today task resumes cleanly at the next remaining task.
- **Visual Craft:** Both the **`t` walker footer** (`🍅 Today 4/10 · ▶ BUILD 2/2 · 1400–1425 · Ctrl+Enter done · FIX 1  PLAN 1  WRITE 4  READ 2 · 10/13`) and the **`]t` landing toast** (grouped **Pomodoro-hue dot/bar rail**, running `▶` badge, status box, note + latest Work Log chips, contextual key hints) wear each Pomodoro's own configured `--bob-hue-*` color — visually echoing `bob-plan`, `#TYPE` pills, Day Strip, and Mac Capture.
- **Zero Rust / Mac Capture Churn in v1:** `t` carries **no selector attention dot** in v1 (calm like `n`), avoiding `bob walks` schema churn and duplicate `TODAY N/C` badges in Mac Capture while still coloring the `t` walker footer's `n/cap` budget meter red when `TODAY` exceeds `plan.max_links`.

---

## 2. Critique of the Plan & Alternative Approaches

### 2.1 Why the Core Idea Works

Inspecting a real live daily note (`~/bob/2026/20261218.md`) makes the pain concrete. At the time of research, `20261218.md` held **5 open planned Pomodoros** (`FIX`, `PLAN`, `BUILD`, `WRITE`, `READ`) pointing to **10 open tasks** distributed across **4 different notes** (`sase.md`, `job_2026_paperclip.md`, `job.md`, `dev.md`), plus 2 Snoozed tasks in `## Snoozed`:

```markdown
- [ ] () — FIX
	- [[sase#^release-next-version]]
- [ ] () — PLAN
	- [[job_2026_paperclip#^tasks-listen-podcasts]]
- [ ] () — BUILD
	- [[sase#^require-size-model-aliases]]
	- [[sase#^updates-stopwatch]]
- [ ] () — WRITE
	- [[job_2026_paperclip#^actually-record-interviews]]
	- [[job_2026_paperclip#^sase-video-demo]]
	- [[job_2026_paperclip#^list-of-qs]]
	- [[job#^senior-fin-roles]]
- [ ] () — READ
	- [[dev#^ref-paperclip-value]]
	- [[job_2026_paperclip#^ref-paperclip-readme]]
```

Look at what the four existing bracket walks cover versus what they leave untouched:

| Family | Keys / Uppercase | What it traverses | Covers Today tasks? |
| --- | --- | --- | --- |
| `s` | `]s` `[s` / `]S` `[S` | Due freshness-review tasks across 9 tiers | **No** (excludes `isToday \|\| isSnoozedToday`, except `#gtd` PRE/POST) |
| `w` | `]w` `[w` / `]W` `[W` | `PENDING`, `NEXT`, `READY` tasks **off** today's plan | **No** (explicitly excludes `isToday \|\| isSnoozedToday`) |
| `n` | `]n` `[n` / `]N` `[N` | Neighboring notes (calendar, album records, tree siblings) | N/A (note-level) |
| `b` | `]b` `[b` / `]B` `[B` | Bank transaction rows (`WAITING` else `ALL`) | N/A (financial ledger) |
| **`t`** | **`]t` `[t` / `]T` `[T`** | **Open tasks linked under today's open Pomodoros** | **Yes — fills the exact missing slot** |

In Obsidian, every substantive task interaction — inspecting requirements, reading/adding Notes drawers, checking `DEPENDS ON`/`BLOCKS`/`LINKS`, updating Work Logs, snoozing (`Alt+Z`), completing (`Ctrl+Enter`) — happens at the **task definition in its home note**, not on the bare wikilink inside `20261218.md`. Today marks (`🍅`) and `Go to today's Task Link` already make it effortless to jump *from* a task back to its Pomodoro; `]t` / `]T` closes the reverse loop by letting Bryan glide directly from Today task to Today task and Pomodoro to Pomodoro without hub-and-spoke round-trips through the daily note or `dash.md`.

### 2.2 Steelmanning Alternative Approaches

Before committing to a 5th walk family, two serious alternatives deserve scrutiny:

| Alternative | How it would work | Why it loses to a dedicated `t` family |
| --- | --- | --- |
| **A. Add `TODAY` as the first lane of `]w`** (`TODAY → WIP → NEXT → READY`) | Keep the 4-letter selector `[[ s w n b ]]`; fold Today tasks ahead of `PENDING` in `laneWalk`. | 1. **Destroys `]w`'s invariant:** `]w` mirrors the off-Today dash sections and `w` attention (`docs/walks.md` W3). Mixing Today in either breaks `w` counts or splits `]w` from `w`.<br>2. **Kills the tight Today ring:** Pressing `]]` past the last Today task would spill into 40–100 off-Today backlog items instead of wrapping cleanly around today's plan.<br>3. **Destroys Pomodoro grouping:** `]W` jumps by status (`WIP`/`NEXT`/`READY`), losing `]T` jumps between open Pomodoros (`FIX` → `BUILD` → `WRITE` → `READ`). |
| **B. Daily-note hub / `Ctrl+9` enhancement** | Keep no walk family; add a hotkey to hop to today's daily note or open a quick-picker modal of Today tasks. | 1. Forces a modal or hub-note bounce on every task switch instead of single-chord `]]` / `[{` muscle memory.<br>2. Provides no persistent status-bar orientation (`t` walker footer) showing where the current task sits inside today's Pomodoro plan while editing `sase.md` or `bob.md`. |

**Conclusion:** A dedicated 5th walk family `t` is cleanly superior. It keeps every walk's mental model singular and non-overlapping.

### 2.3 Five Hidden Design Traps to Avoid

Critiquing the raw task notes against the live codebase surfaces five traps that would make a naive implementation clunky or buggy:

1. **The Auto-Advance Trap (Confusing Execution with Triage):** `]s` auto-advances when an answer removes a row (`decisions:answering-advances-the-walk`) because morning review is rapid triage. During daytime Today work, closing a task triggers the Took card (`decisions:closing-a-planned-task-asks-how-long-it-took`), the Successor offer picker (`decisions:unblocked-tasks-are-offered`), or a `Ctrl+J` jump pin (`decisions:successor-jump-parks-the-walk`). If `]t` auto-advanced on close/unlink/snooze, it would fight those gestures and yank focus mid-thought. **`]t` MUST stay navigation-only (like `]w`).**
2. **The Attention-Dot Duplication Trap:** "Same first-class support as the other four walk types" could be misread as forcing `t` into `bob walks` and Bob Mac Capture's idle-agenda marks (`s w b`). In reality, one of the four existing walks (`n`) intentionally has **no** attention dot, and Mac Capture's idle agenda **is** Today's Pomodoro plan with a prominent `TODAY N/C` badge already sitting directly under the headline — adding a `t` attention mark in its title row would duplicate the exact same fact 40 px away.
3. **The Ledger-Order Anchor-Gap Trap:** `]w` handles removed anchors by comparing a static lexical tuple `(lane, path, line)`. Today tasks are **not** sorted by `(path, line)` — they are ordered by today's Pomodoro ledger! After a task is completed (`[x]`), unlinked, or snoozed, its old `(path, line)` cannot locate its successor in ledger order. **`todayWalkAnchor` MUST record `afterKeys` / `beforeKeys` (and `afterGroupIds` / `beforeGroupIds`)** — the proven resume-neighbour pattern from `538-review-walk-identity.js`.
4. **The `todayCache` `detailsChanged` Stale-Footer Trap:** In `bob-ledger-tools/src/290-plugin-today-and-location.js` (lines 123–143), `rebuildTodayCache` currently calls `this.scheduleFreshnessStatusBar()` **only** when `changed || becameReady` (key set changed), NOT when `detailsChanged` (a Pomodoro starts, gets renamed, or a link moves between two open Pomodoros without changing the Today key set). Without extending that refresh trigger, the `t` walker footer would silently go stale whenever Bryan starts or renames a Pomodoro!
5. **The Daily-Note Cursor Trap:** When Bryan is already inside today's daily note (`2026/20261218.md`) with his cursor on `- [[job_2026_paperclip#^sase-video-demo]]` or on `- [ ] () — WRITE`, a naive planner that only checks task-definition lines would ignore his cursor and jump to rank 1 (`FIX`). Making the origin planner **ledger-aware** inside today's daily note turns `]t` into an instant "dive into this Pomodoro / task" gesture!

---

## 3. Justified Requirement Adjustments (Explicitly Called Out)

The task in `~/bob/bob.md` specifies:
- Add a new glossary memory strand for "today walk".
- Same first-class support as the other four walk types.
- Notes: might be triggered by `]t`; traverse all open tasks with task links in open Pomodoros in today's daily file.

The following **five adjustments/clarifications** are recommended and explicitly flagged for Bryan's sign-off:

| # | Adjustment | Original wording / ambiguity | Recommended refinement & justification |
| --- | --- | --- | --- |
| **R1** | **No selector attention dot, `bob walks` entry, or Mac Capture `t` mark in v1** | "same first-class support as the other four walk types" | `n` (links) is already a first-class walk with no attention dot (`docs/walks.md`). Having tasks in Today is the healthy steady state of every workday, not an overdue queue to drain; Mac Capture already displays Today's full Pomodoro agenda + `TODAY N/C` badge. Over-cap pressure (`links.count > plan.max_links`) renders **red right inside the `t` walker footer's `n/cap` meter** without touching `bob-cli` Rust or `bob-mac-capture`. *(If Bryan later wants a persistent off-family red dot on `t` when `TODAY > max_links`, §7 documents the clean additive Option A extension.)* |
| **R2** | **Running-first Pomodoro group order** | Order across open Pomodoros unspecified | Place the **unique open timed (running) Pomodoro first**, followed by all remaining occupied open Pomodoros in ledger order, with links inside each Pomodoro in ledger order. When the running Pomodoro is already the top open entry (the normal 95%+ case), this is byte-identical to ledger order; when a timed entry sits below an unstarted placeholder, `1/N` still enters the work currently on the clock — matching Mac Capture's `Now → Next → Later` and `todayLinkDetails` (`060-today.js`). |
| **R3** | **`]T` / `[T` (and `]}` / `[{`) jump occupied open Pomodoro entries** | Uppercase group jump unspecified | Every walk family pairs lowercase item stepping with uppercase group jumping (`S` review tiers, `W` lanes, `N` link groups, `B` bank days). Grouping `t` by **occupied open Pomodoro entry** (keyed by 1-based `entryLine`, skipping empty open Pomodoros) matches the exact structure of `## Pomodoros` and gives `]T` / `[T` immediate, intuitive power. |
| **R4** | **Strictly navigation-only + ledger-aware daily-note entry + duplicate-ID guard** | Auto-advance, daily-note cursor, and duplicate `^id` handling unspecified | Never writes, never auto-advances on edits/closes, and never mutates `]s`. Pressing `]t` from a dedicated Task Link or open Pomodoro header inside today's daily note enters at that task / Pomodoro instead of jumping to rank 1. Targets whose `(path, blockId)` match multiple open tasks are skipped (matching `today.rs` & `TM15`), never guessed. |
| **R5** | **Snoozed tasks excluded from `]t`, surfaced in clear states & tooltips** | Relationship to `## Snoozed` unspecified | Per `decisions:today-is-read-from-the-ledger` and `glossary:snoozed-task`, Snoozed rows are **not Today** while waiting; they enter `]t` automatically the instant `bob snooze wake` moves their link into an open Pomodoro. When Today has 0 open tasks but Snoozed rows wait, the empty toast and `t` walker footer show `⏰ N snoozed · next HH:MM` so Bryan is never misled into thinking the day is empty. |

---

## 4. Intuitive UX & Interaction Design

### 4.1 Keymaps, Commands, and Bracket Repeat

`[t`, `]t`, `[T`, and `]T` are completely unused in `~/bob/obsidian_vimrc.md` and across all Bob plugins. (In stock Vim they map to `:tprevious`/`:tnext`/`:tfirst`/`:tlast` for ctags, unused in Obsidian — the exact same precedent as `[b`/`:bprevious` reclaimed for the Bank walk.)

| Key | Command ID (`bob-navigation-hotkeys`) | Command palette title | Behavior |
| --- | --- | --- | --- |
| `]t` | `jump-to-next-today-task` | Jump to next task on today's plan | Select `t`, step forward 1 (or `N` with Vim count), wrapping |
| `[t` | `jump-to-prev-today-task` | Jump to previous task on today's plan | Select `t`, step backward 1 (or `N`), wrapping |
| `]T` | `jump-to-next-today-pomodoro` | Jump to the first task of the next open Pomodoro | Select `t`, jump to 1st task of next occupied Pomodoro (`N` groups), cycling |
| `[T` | `jump-to-prev-today-pomodoro` | Jump to the first task of the previous open Pomodoro | Select `t`, jump to 1st task of previous occupied Pomodoro (`N` groups), cycling |
| `]]` / `[[` | `repeat-next/prev-bracket-walk` | *(existing; update description)* | Repeat active family (`t` → `]t` / `[t`), preserving Vim count |
| `]}` / `[{` | `repeat-next/prev-uppercase-bracket-walk` | *(existing; update description)* | Repeat active family's uppercase jump (`t` → `]T` / `[T`), preserving Vim count |

No default Obsidian hotkeys are registered (matching `w`, `n`, and `b`), avoiding macOS/Linux hotkey conflicts; all four bind cleanly in `~/bob/obsidian_vimrc.md`.

### 4.2 Selector Order: Why `[[ s t w n b ]]`

Placing `t` at index 1 gives **`[[ s t w n b ]]`**:

1. **`s` stays anchored at index 0** (preserving established visual muscle memory).
2. **Task walks stay contiguous in daily workflow order:** `s` (morning review) → `t` (Today's committed Pomodoros) → `w` (off-Today Pending/Next/Ready lanes), echoing `dash.md`'s Work badge strip (`TODAY · PENDING · NEXT · READY`), followed by `n` (notes/links) and `b` (bank).
3. **Minimal width cost:** `.bob-bracket-mode` uses `--bob-bm-seg: 1.3em` and `translateX(calc(var(--bob-bracket-index, 0) * var(--bob-bm-seg)))`, expanding from `5.2em` to `6.5em` (~15 px on desktop) with zero layout redesign.

### 4.3 Origin Resolution & Anchor-Gap Semantics

**Reader question:** How does `]t` / `]T` pick the next Today task from any cursor position or after a task leaves Today?

```mermaid
---
title: "How does ]t / ]T pick the next Today task?"
accTitle: "Today walk origin resolution decision tree"
accDescr: "Four ordered checks pick the landing target: cursor on a live Today task, cursor inside today's open Pomodoros, same-day session anchor with gap fallback, or fresh entry."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 14
    wrappingWidth: 200
---
flowchart TD
  Q1{{"`**On Today task?**`"}}
  A1["`**Step from cursor**<br/>]t task · ]T Pomodoro`"]

  Q2{{"`**In Pomodoros?**`"}}
  A2["`**Enter from ledger**<br/>Link or group head`"]

  Q3{{"`**Anchor live?**`"}}
  A3["`**Step from anchor**<br/>Follows task key`"]

  Q4{{"`**Anchor left?**`"}}
  A4["`**Resume at gap**<br/>Next afterKeys row`"]
  A5["`**Fresh entry**<br/>Running or first group`"]

  Q1 -->|Yes| A1
  Q1 -->|No| Q2
  Q2 -->|Yes| A2
  Q2 -->|No| Q3
  Q3 -->|Yes| A3
  Q3 -->|No| Q4
  Q4 -->|Yes| A4
  Q4 -->|No| A5

  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52

  class Q1,Q2,Q3,Q4 decision
  class A1,A2,A3,A5 outcome
  class A4 focus
```

*Caption: `]t` and `]T` check four origin tiers in strict order — live Today task line, today's daily-note Pomodoro/link line, same-day anchor (resuming at the first surviving `afterKeys` neighbour when a task closes, unlinks, or snoozes), and finally fresh entry at the running or first open Pomodoro.*

Detailed behavior for each tier:

1. **Cursor on a live Today task line (any note, including daily-note Event Tasks and `^gtd`):**
   - `]t` / `[t` steps `index + direction * repeat` modulo `entries.length`, marking `wrapped: true` when crossing either end.
   - `]T` / `[T` jumps to the **first task** of `(groupIndex + direction * repeat) mod groups.length`. From mid-group (e.g., `WRITE 3/4`), `[T` jumps to the *previous* occupied Pomodoro's first task (`BUILD 1/2`), matching `[S`, `[W`, and `[B`. With 1 occupied Pomodoro, `]T` / `[T` lands on its first task and marks `wrapped: true`.
2. **Cursor inside today's daily note `## Pomodoros` (not on a task definition line):**
   - **On a dedicated Task Link bullet** (resolved via `ledgerMap.linksByLine[cursorLine1]`): `]t` lands directly on **that linked task** (and `N]t` advances `N - 1` additional steps from it), so Bryan never accidentally skips the item under his cursor; `[t` likewise lands on that task (`N[t` moves `N - 1` backward). Once landed in the task's home note, the cursor hits Tier 1 so the next `]]` advances normally. `]T` / `[T` uses that link's Pomodoro as origin and jumps to the next / previous occupied Pomodoro.
   - **On an open Pomodoro header line** (or a non-link child bullet under an open Pomodoro): if occupied, `]t` enters at that Pomodoro's **first** task (`[t` at its **last**), mirroring `bankWalk`'s daily-note rule; `]T` / `[T` jumps to the next / previous occupied Pomodoro. If the Pomodoro has 0 open tasks (empty placeholder), `]t` / `]T` enters the next occupied Pomodoro in walk order (`[t` / `[T` the previous).
3. **Same-day session anchor (`this.todayWalkAnchor`):**
   - Recorded on every successful landing; cleared on plugin unload and invalidated automatically at local midnight (`anchor.day !== todayText`).
   - Holds `{ day, key, groupId, path, line, text, afterKeys, beforeKeys, afterGroupIds, beforeGroupIds }`.
   - **Anchor still live (`entries` contains `anchor.key`):** step from its current live index / group (tracking seamlessly even if Bryan reordered Pomodoros or moved the task to another Pomodoro!).
   - **Anchor left Today (`anchor-gap` — task completed, cancelled, unlinked, or snoozed):** forward `]t` / `]]` picks the **first surviving key in `afterKeys`** (wrapping to `entries[0]` with `wrapped: true` if none survive); backward `[t` / `[[` picks the **last surviving key in `beforeKeys`** (wrapping to `entries[last]`). For `]T` / `[T`, picks the first surviving group in `afterGroupIds` / last in `beforeGroupIds` (wrapping if none). If `repeat > 1`, steps `repeat - 1` further from the resumed target.
4. **Fresh entry (no cursor match, no valid same-day anchor):**
   - `]t` lands on `entries[0]` (running Pomodoro's first task if running and occupied, else first open Pomodoro's first task), `wrapped: false`; `[t` lands on `entries[entries.length - 1]`, `wrapped: false`.
   - `]T` lands on `groups[0].first`; `[T` lands on `groups[groups.length - 1].first`.

### 4.4 Membership & Edge-Case Truth Table

| Case | Included in `]t`? | Exact behavior |
| --- | --- | --- |
| Plain `[[note#^id]]`, aliased `[[note#^id\|Alias]]`, embedded `![[note#^id]]`, or `🍅 [[note#^id]]` at first child indent under an open Pomodoro | **Yes** | Canonical Today rule (`docs/plan.md#today`, `060-today.js`). |
| Closed (`[x]`, `[X]`) or cancelled (`[-]`) Pomodoro entries | **No** | History only (`decisions:today-is-read-from-the-ledger`). |
| Struck `~~[[note#^id]]~~`, trailing `#` move-only, nested deeper bullet, mixed-text bullet, or fenced link | **No** | Not a dedicated Task Link (`docs/plan.md#today` rule 3). |
| Exempt open Pomodoro (e.g., `- [ ] () — PLAN` with `[[#^gtd]]`) | **Yes** | Every open entry counts in Today; wears muted ink (`groupExempt: true`). |
| Unnamed open Pomodoro (`- [ ] ()` or `- [ ] (**0940-1010** [t:: 30m])`) | **Yes** | Group label reuses `todayHomeLabelsForCache` (`bob · dev`), else time range (`0940–1010`), else `Pomodoro`. |
| Merged open Pomodoro (`BUILD + FIX`) | **Yes** | One group keyed by `entryLine`; rail/footer hue uses base type (`BUILD`); toast header renders per-component swatches (`BUILD` + `FIX`). |
| Duplicate open Pomodoro names (two separate `- [ ] () — BUILD` entries) | **Yes** | Two distinct groups keyed by `entryLine`; never merged or collapsed. |
| Same task linked under two open Pomodoros | **Once** | Deduplicated by `(path, blockId)` under its primary entry (running entry if one is running, else first in ledger order), with `extraGroups: N` surfaced as `+N more`. |
| Same-note daily tasks (`[[#^gtd]]`, Event Tasks in `## Events`) | **Yes** | Lands cleanly inside today's daily note; Event Tasks omit `Alt+Z snooze` from the hint line because Event Tasks cannot be snoozed (`glossary:snoozed-task`). |
| Blocked `[?]` or Ready `[ ]` task linked under an open Pomodoro | **Yes** | Matches `today_tasks` (`today.rs` T7) and `TM10`; Blocked rows show `[?]` status box and `Ctrl+Shift+B deps` hint. |
| Done `[x]` or Cancelled `[-]` task whose link is still in an open Pomodoro | **No** | Drops out immediately; next `]]` uses `anchor-gap` cleanly. |
| Off-clock task (`#off` or inherited `offclock:` / `offclock_types`) | **Yes** | Stays in Today (`docs/plan.md#today`); wears a quiet `◌ off-clock` chip in toast and footer detail; excluded from on-clock `n/cap` budget. |
| Ambiguous duplicate `^blockId` (two open tasks share `^dup` in one note) | **No** | Skipped and counted in `counts.unresolved` (matches `today.rs` & `TM15`). |
| Unresolved / missing note / non-task block ID | **No** | Skipped cleanly and counted in `counts.unresolved`; never throws or lands wrongly. |
| Snoozed task in `## Snoozed` (Asleep / Due / Blocked) | **No** | Not Today until `bob snooze wake` moves its link into an open Pomodoro; surfaced in clear states & tooltips (`⏰ N snoozed · next HH:MM`). |
| Open Pomodoro with 0 open tasks (empty placeholder or all links `[x]`) | **Skipped** | Only occupied open Pomodoros form walk groups. |
| Local midnight rollover | **Resets** | `todayCache` rolls to the new day's note; prior-day `todayWalkAnchor` expires automatically. |
| Mobile | **Partial** | Commands and toasts work; desktop-only selector and walker footer stay hidden (exact parity with `s`, `w`, `n`, `b`). |

---

## 5. Visual & Aesthetic Design ("Beautiful")

Bob's visual language is restrained, typographic, and semantic: OKLCH-normalized inks over `--bob-hue-*` tokens, tabular numerals (`font-variant-numeric: tabular-nums`), quiet muted chrome, warm accents only where meaningful, and full support for light theme, dark theme, `prefers-reduced-motion`, and `forced-colors`. Both Today walk surfaces should feel like they were designed alongside `bob-plan`, `Today marks`, `laneWalk`, and `bankWalk` on the very same day.

### 5.1 The `t` Walker Footer Panel (`bob-ledger-tools`)

Follows the exact shared six-slot contract of `glossary:walker-footer` (`121-freshness-footer-paint.js`) with zero new DOM elements in `freshnessFooterEnsureDom`:

`[glyph + position] · [current group] · [detail] · [hint] · [remaining groups] · [meter]`

**On a Today task in a running Pomodoro (`BUILD`, 2nd of 2, 4th of 10 overall):**
```text
🍅 Today 4/10 · ▶ BUILD 2/2 · 1400–1425 · Ctrl+Enter done · FIX 1  PLAN 1  WRITE 4  READ 2 · 10/13
```

**On a Today task in a queued Pomodoro (`WRITE`, 1st of 4, 5th of 10 overall):**
```text
🍅 Today 5/10 · WRITE 1/4 · worked today · Ctrl+Enter done · ▶ BUILD 2  FIX 1  PLAN 1  READ 2 · 10/13
```

**Off a Today task (browsing `bob.md` or another note while `t` is active):**
```text
🍅 Today 10 · ]] next · ▶ BUILD 2  FIX 1  PLAN 1  WRITE 4  READ 2 · 10/13
```

**Cursor on a Task Link inside today's daily note (`20261218.md`, on `WRITE`'s 2nd link):**
```text
🍅 Today 10 · WRITE 2/4 · ]] open task · ▶ BUILD 2  FIX 1  PLAN 1  READ 2 · 10/13
```

**Calm clear states (selected `t` walk always paints when data is trustworthy; hides only while Tasks or Today cache is unavailable):**
```text
(snoozed waiting)   🍅 Today clear · ⏰ 2 snoozed · next 22:00
(lanes non-empty)   🍅 Today clear · ]w pulls from lanes
(no open Pomodoros) 🍅 Today clear · no open Pomodoros
```

**Visual craft details:**
- **Glyph (`🍅`):** Rendered at `0.92em`, `line-height: 1`, `vertical-align: -0.06em` inside `.bob-freshness-icon` so the status bar never grows past its locked `min-height: 1.6em`.
- **Pomodoro Type Hues:** Both `parts.context` (current Pomodoro) and every remaining group token in `parts.groups` receive `data-theme-hue="<hue>"` (when the Pomodoro's base type has a non-exempt hue) and wear the exact same OKLCH-normalized ink formula `[data-review-tier]` uses (`oklch(from var(--bob-hue-<hue>) var(--bob-review-ink-l) min(c, 0.16) h)` with `color-mix` fallback). Exempt (`PLAN`) and unnamed Pomodoros stay clean `--text-muted` / `--text-normal`.
- **Running Indicator (`▶`):** A crisp inline `▶` prefixes the running Pomodoro whether it is in `context` or `groups` — immediately distinguishing Now from Queued without adding extra badges or blinking animations.
- **Detail Slot Priority:** Running time range (`1400–1425`) when on a running Pomodoro's task → `◌ off-clock` when off-clock → `+N more` when multi-linked → latest Work Log age (`worked today` / `worked 2d ago`) or `created Dec 18` (reusing `laneWalkerFooterAgeLabel`).
- **Budget Meter (`10/13`):** Displays `linksCount/linksCap` in tabular numerals (omitted if today's note has no `## Pomodoros` section). Turns `--color-red` OKLCH ink (`bob-freshness-meter-over`) **strictly when `linksCount > linksCap`** — delivering over-budget awareness without needing a selector attention dot.
- **Off-Today `Alt+P` Compatibility:** When off a Today task with the cursor on a prioritized task row, `hintText` folds `quickRoll.compact` cleanly, matching `s` and `w`.
- **Shedding Order (narrow status bar):** Reuses `freshnessFooterFit` end-first shedding: remaining Pomodoro groups from the right (marking cut with `…`) → `detail` → `hint` → `meter`. `🍅 Today r/N` and the current Pomodoro survive longest.
- **Family-Switch Crossfade:** `data-walker-panel="t"` triggers the same calm `120ms ease-out` fade (`@keyframes bob-walker-panel-in-t`) on family switch only, disabled under `prefers-reduced-motion: reduce`.
- **Click Action:** Clicking `🍅 Today r/N` invokes `bob-navigation-hotkeys:repeat-next-bracket-walk` (same as `w` and `b`), keeping editor focus smooth.

### 5.2 The `]t` / `]T` Landing Toast (`bob-navigation-hotkeys`)

Reuses `.bob-nh-notice` (`bob-nh-notice bob-nh-today-walk`), replacing any previous Today walk toast (`this.todayWalkNotice`) so rapid `]]` presses glide cleanly in place without stacking:

```text
╭───────────────────────────────────────────────────────────────────╮
│ ┃ ▶  BUILD   2 of 2                                    4/10       │
│ ┃                                                                 │
│ ┃ ● ●   ●   ●   ● ● ● ●   ● ●                                     │
│ ┃   ◉                                                             │
│ ┃ Updates stopwatch for live agent status                         │
│ ┃ [sase]  [/ In Progress]  [1400–1425]  [🛠️ Dec 18 21:03 — …]     │
│ ┃ [Ctrl+Enter] done · [Alt+Z] snooze · [Ctrl+Shift+↵] unlink      │
╰───────────────────────────────────────────────────────────────────╯
```

**Visual craft details:**
- **Accent Bar & Header:** `--bob-nh-level-color` takes `var(--bob-hue-<groupHue>, var(--interactive-accent))` (or `--text-muted` for exempt/unnamed Pomodoros). On a **merged Pomodoro** (`BUILD + FIX`), the header renders per-component swatches/pills (matching `bob-plan` and `task-card-theme-pill`) while the accent bar wears the base type's hue (`BUILD`). A running session leads with a tinted `▶` badge.
- **Pomodoro-Hue Grouped Walk Rail (the signature detail):**
  - **≤ 30 tasks (dots mode):** One dot per Today task, **grouped by Pomodoro with `6px` gaps between Pomodoros**. Each dot is tinted in **its own Pomodoro's `--bob-hue-*` color**: 30% opacity for other Pomodoros, 55% for siblings in the current Pomodoro, and a `8px` full-saturation dot with a soft `2px` 30%-tint halo ring for the active task! As Bryan presses `]]` or `]}`, the halo glides visibly through his color-coded day (`▶ BUILD` → `FIX` → `PLAN` → `WRITE` → `READ`).
  - **> 30 tasks (segmented bar mode):** Switches automatically to a proportional segmented bar (one segment per occupied Pomodoro with `flex-grow: group.count` in its Pomodoro hue, brighter for the current Pomodoro, with a crisp `2px` caret at `((groupRank - 0.5) / groupTotal) * 100%`) — exact parity with `543-lane-walk-notice.js`.
- **Title:** 2-line clamped clean task display text (`cleanTaskDisplayText`).
- **Chips Row:**
  - Note stem (`sase`, `bob`, or `Today` when resident in today's daily note)
  - Status chip (`◐ In Progress`, `★ Next`, `○ Ready`, or `🔒 Blocked` — carrying the task's lane status clearly since Today mixes statuses)
  - Running time span (`1400–1425`) when running
  - Latest Work Log (`🛠️ Dec 18 21:03 — apollo research` via `readLatestWorkLog`) or `created Dec 18`
  - `◌ off-clock` (dashed outline chip when off-clock), `+N more` (when multi-linked), `↻ wrapped` (`is-info` chip when wrapped)
- **Contextual Hint Line:**
  - Default open task: `[Ctrl+Enter] done · [Alt+Z] snooze · [Ctrl+Shift+Enter] unlink`
  - Event Task: `[Ctrl+Enter] done · [Ctrl+Shift+Enter] unlink`
  - Blocked task `[?]`: `[Ctrl+Shift+B] deps · [Ctrl+Shift+Enter] unlink`
- **Empty Toast (`is-clear`):** Check-circle icon + `Today clear` + truthful subtitle + `⏰ SNOOZED N · next HH:MM` / `LANES M` chips + `]w` / `Ctrl+9` hint.

---

## 6. Reliable Engineering Blueprint

### 6.1 Ownership Split (Zero Circular Dependencies, Zero `bob` Spawns)

Following the exact architecture proven by `laneWalk` and `bankWalk`:

| Plugin / Repo | Owns | Never does |
| --- | --- | --- |
| **`bob-ledger-tools`** | `todayCache` enrichment (`openEntries`, `resolvedLinks`, synchronous `budgetSummary`), `api.todayWalk` v1 memoized queue builder, `t` walker footer view & paint, `scheduleFreshnessStatusBar()` on `detailsChanged` | Never moves the editor cursor, never opens notes, never holds walk anchors, never writes the vault |
| **`bob-navigation-hotkeys`** | 4 commands, `]]`/`[[` & `]}`/`[{` repeat wiring, `[[ s t w n b ]]` selector & `api.walkMode` v8, pure origin/step/group planner, same-day `todayWalkAnchor`, safe landing (`landOnWalkEntry` + stale retry + serialized `todayWalkChain`), rich Today toast | Never re-parses `## Pomodoros` or `todayCache`, never writes the vault, never touches `]s` review state |
| **`~/bob/obsidian_vimrc.md`** | `]t`, `[t`, `]T`, `[T` exmaps & `nnoremap`s | No JS vimrc |
| **`bob-cli`** | New `sase/memory/glossary/today-walk.md` strand + updates to `walker-footer.md` & `link-walk.md`; plugin & API reference docs (`docs/reference/plugins/`, `docs/develop/plugins/plugin-apis.md`, `docs/plan.md`, `docs/today-marks.md`) | No Rust binary changes needed for v1 |

### 6.2 Cross-Plugin API Contracts

#### A. `bob-ledger-tools.api.todayWalk` (Additive Namespace v1; Root `api.version` Stays 3)

```js
// Synchronous, never throws, memoized on:
// (tasks array ref, dateText, todayCache ref, snoozedStamp, themesRev, capsKey)
api.todayWalk = Object.freeze({
  version: 1,
  queue() // -> Frozen snapshot below
});
```

Snapshot shape when available:
```js
{
  available: true,
  date: "2026-12-18",
  dailyPath: "2026/20261218.md",
  entries: [
    {
      key: "sase.md#updates-stopwatch",  // "<path>#<blockId>"
      path: "sase.md",
      line: 42,                          // 1-based task line
      lineNumber: 41,                    // 0-based task line
      originalMarkdown: "- [/] #task ...",
      text: "Updates stopwatch ...",
      blockId: "updates-stopwatch",
      status: "/",                       // " " | "*" | "/" | "?"
      created: "2026-12-18",             // or null
      isEventTask: false,
      offClock: false,
      groupId: 78,                       // 1-based entryLine in dailyPath
      groupIndex: 0,                     // 0-based occupied group index
      groupLabel: "BUILD",               // name || derived home || range || "Pomodoro"
      groupName: "BUILD",                // authored name or null
      groupRange: "1400-1425",           // or null
      groupRunning: true,
      groupHue: "blue",                  // base-type hue or null
      groupComponents: [                 // for merged Pomodoro swatches
        { text: "BUILD", key: "build", hue: "blue", muted: false }
      ],
      groupExempt: false,
      ledgerLine: 80,                    // 1-based primary Task Link line in dailyPath
      extraGroups: 0,                    // additional open Pomodoros linking this key
      rank: 2,                           // 1..total
      total: 10,
      groupRank: 2,                      // 1..groupTotal
      groupTotal: 2,
    }
  ],
  groups: [
    {
      id: 78,
      entryLine: 78,
      name: "BUILD",
      label: "BUILD",
      range: "1400-1425",
      running: true,
      hue: "blue",
      components: [{ text: "BUILD", key: "build", hue: "blue", muted: false }],
      exempt: false,
      first: 0,
      count: 2,
    }
  ],
  ledgerMap: {
    // Maps 1-based daily-note lines inside open Pomodoros for Tier-2 origin resolution
    entriesByLine: { 78: 0, 82: 1 },     // entryLine -> occupied groupIndex (or -1 if empty)
    entrySpanByLine: { 78: { start: 78, end: 81, groupIndex: 0 } },
    linksByLine: { 79: 0, 80: 1 },       // every open Task Link line -> deduplicated entryIndex
  },
  counts: {
    total: 10,
    groups: 5,
    runningGroupIndex: 0,                // 0 if running Pomodoro is occupied, else -1
    linksCount: 10,                      // on-clock link budget count (or null if !hasSection)
    linksCap: 13,
    linksOver: false,
    offClockLinks: 0,
    hasSection: true,
    unresolved: 0,
    snoozed: 2,
    nextWakeAt: "22:00",                 // earliest live HH:MM or null
  }
}
```

Unavailable shape (exact parity with `api.laneWalk`):
```js
{ available: false, reason: "tasks" | "today" | "error" }
```

#### B. `bob-navigation-hotkeys.api.walkMode` (v7 → v8)

- `version: 8` (additive):
  - `current()` returns `"s" | "t" | "w" | "n" | "b" | null`.
  - `select(type)` accepts `"t"` alongside `"s"`, `"w"`, `"n"`, `"b"`, persists to `localStorage`, refreshes `[[ s t w n b ]]`, and fires `bob-navigation-hotkeys:walk-mode`.
  - `setAttention(type, value)` keeps accepting `"s" | "w" | "b"` in v1 (and returns `{ ok: false, reason: "invalid-type" }` for `"n"` and `"t"`).
- **Backward compatibility:** Older `bob-ledger-tools` treats unknown mode `"t"` as hidden (never crashes); newer `bob-ledger-tools` checks `route.mode === "t"` and paints the `t` walker footer as soon as `bob-navigation-hotkeys` v8 selects `"t"`.

### 6.3 Critical Implementation Details & Subtle Fixes Caught Early

1. **`rebuildTodayCache` (`bob-ledger-tools/src/290-plugin-today-and-location.js`):**
   - Store `openEntries`, `resolvedLinks` (full non-deduplicated ledger list with `entryLine`, `ledgerLine`, `key`, `entryRange`), `entryRanges` (start/end line spans of each open entry), and synchronous `budgetSummary` (computed via `computePlanBudget(content, caps, dailyPath, { isOffClockLink })`) right on `this.todayCache`.
   - Call `this.scheduleFreshnessStatusBar()` on `changed || becameReady || detailsChanged || dateOrPathChanged` so starting, renaming, or reordering Pomodoros updates the `t` walker footer immediately.
2. **Walker Footer Click Routing (`bob-ledger-tools/src/240-plugin-freshness-status.js`):**
   - Add `route.mode === "t"` to the `repeat-next-bracket-walk` branch in `freshnessStatusClicked()` so clicking `🍅 Today r/N` steps forward via `]]` instead of falling through to `jump-to-next-due-task`!
   - Also trigger `scheduleFreshnessStatusBar()` when `themes` catalog changes so recoloring a Pomodoro type updates `t` footer hues live.
3. **Resilient Line Resolution on Landing (`bob-navigation-hotkeys`):**
   - Pass a custom `resolveLine` option to `landOnWalkEntry(entry, { jumpOrigin, resolveLine })`: try exact `resolveReviewQueueLine(content, entry)` first; if the task text was lightly edited right before Tasks cache caught up, fall back to a **unique** open `#task` line ending in `^${entry.blockId}`! Never fall back if `^blockId` is duplicated or closed.
4. **Fragment Budget (`bob-plugins/AGENTS.md`):**
   - Every new hand-edited fragment under `src/` stays compact (~150–350 lines, well under the 1000-line cap) and is registered in `src/fragments.json`. Rebuild generated `main.js` with `npm run build`, validate with `npm run validate` and `npm run docs:check`, and deploy with `bob plugins sync`.

### 6.4 Concrete File Change Map

| Repo / Path | Change |
| --- | --- |
| `bob-plugins/plugins/bob-ledger-tools/src/060-today.js` | Include entry span end-line on `todayOpenEntries`; export helper for open-entry line ranges. |
| `bob-plugins/plugins/bob-ledger-tools/src/290-plugin-today-and-location.js` | Store `openEntries`, `resolvedLinks`, and synchronous `budgetSummary` in `this.todayCache`; call `scheduleFreshnessStatusBar()` on `detailsChanged \|\| dateOrPathChanged`. |
| `bob-plugins/plugins/bob-ledger-tools/src/072-today-walk-model.js` *(new)* | Pure `todayWalkQueueFromTasks(...)` builder (running-first grouping, dedupe, duplicate-ID guard, `ledgerMap`, off-clock/event/hue enrichment). |
| `bob-plugins/plugins/bob-ledger-tools/src/123a-today-walker-footer.js` *(new)* | Pure `todayWalkerFooterView(queue, options)` (cursor match on task or daily-note ledger, Pomodoro hue groups, running `▶`, budget meter, 3 calm clear states, tooltip). |
| `bob-plugins/plugins/bob-ledger-tools/src/180-plugin-plan-and-ready.js` & `170-plugin-lifecycle.js` | Add memoized `apiTodayWalkQueue()` + `todayWalkApi()` and expose `api.todayWalk` v1. |
| `bob-plugins/plugins/bob-ledger-tools/src/122-walker-footer-host.js`, `121-freshness-footer-paint.js`, `240-plugin-freshness-status.js` | Accept `"t"` in `walkerFooterWalkMode`; paint `data-walker-panel="t"`, `data-theme-hue` on context/groups, `bob-freshness-meter-over`; wire `route.mode === "t"` paint & click handler. |
| `bob-plugins/plugins/bob-ledger-tools/styles.css` | `@keyframes bob-walker-panel-in-t`, `.bob-freshness-today` icon & `[data-theme-hue]` OKLCH ink rules, `.bob-freshness-meter-over`, reduced-motion & forced-colors. |
| `bob-plugins/plugins/bob-navigation-hotkeys/src/544a-today-walk-model.js` *(new)* | Pure origin resolution (4 tiers), `planTodayWalkJump`, `planTodayWalkGroupJump`, `buildTodayWalkAnchor` (`afterKeys`/`beforeKeys`/`afterGroupIds`/`beforeGroupIds`), notice models. |
| `bob-plugins/plugins/bob-navigation-hotkeys/src/544b-today-walk-notice.js` *(new)* | Rich `.bob-nh-notice.bob-nh-today-walk` toast renderer (Pomodoro-hue grouped dot/bar rail, merged swatches, running `▶`, status box, chips, contextual hints, 3 clear cards). |
| `bob-plugins/plugins/bob-navigation-hotkeys/src/544c-plugin-today-walk.js` *(new)* | `BobNavigationHotkeysTodayWalkMixin` (`jumpToTodayTask`, Vim counts, `blockId`-aware `resolveLine`, stale retry, serialized `todayWalkChain`, Work Log read). |
| `bob-plugins/plugins/bob-navigation-hotkeys/src/546-plugin-bracket-repeat.js`, `547-bracket-mode-indicator.js`, `547a-bracket-mode-view.js`, `482-walk-mode-nav-api.js`, `490-plugin-lifecycle.js` | Add `"t"` to repeat plans, `BRACKET_MODE_FAMILIES` (`[[ s t w n b ]]`), `walkMode` v8, 4 commands, unload cleanup. |
| `bob-plugins/plugins/bob-navigation-hotkeys/styles.css` | `.bob-nh-today-walk` accent hue mapping (`--bob-hue-*`), Pomodoro-hue dot/bar rail, running `▶` badge, status box, reduced-motion & forced-colors. |
| `~/bob/obsidian_vimrc.md` | Map `]t`, `[t`, `]T`, `[T` exmaps & `nnoremap`s; update repeat comments. |
| `bob-plugins/docs/` & `bob-cli/docs/` | Add **Today walk** section to `bob-navigation-hotkeys.md`; update `bob-ledger-tools.md` (walker footer `t` panel), `plugin-apis.md` (`todayWalk` v1, `walkMode` v8), `plan.md`, `today-marks.md`. |
| `bob-cli/sase/memory/glossary/` *(via `/sase_memory_write`)* | Create `today-walk.md`; update `walker-footer.md` (5th member `t`) and `link-walk.md` ("Not the `]t` today walk…"). |

---

## 7. Future Extension Point: Option A (`t` Over-Cap Attention)

If after using `]t` Bryan ever decides he wants a persistent **red attention dot on `t`** whenever `TODAY` exceeds `plan.max_links` (mirroring `w`'s red dot when `WIP`/`NEXT`/`READY` exceed their caps):

1. **`bob-ledger-tools`:** Add `walkerFooterPushTodayAttention` calling `walkMode.setAttention("t", { tier: "over", label: "Today over limit: 12/10 links" })` when `counts.linksOver === true`.
2. **`bob-navigation-hotkeys`:** Allow `"t"` in `walkMode.setAttention` (v9), reusing the existing `[data-attention-tier="over"]` red rule.
3. **`bob-cli` (`bob walks`):** Add family `t` (`name: "today"`, `counts: { excess, links, cap }`) to `src/native/walks/` and `docs/walks.md`, and decide whether Mac Capture filters `t` out of its title-row marks (since the `TODAY N/C` badge already sits right beneath it) or shows it.

Keeping v1 attention-free makes this extension **100% additive** with zero breaking changes.

---

## 8. Conformance Vectors & Verification Plan

### 8.1 Unit Conformance Vectors (`TW1`–`TW18`)

| ID | Setup | Expected |
| --- | --- | --- |
| **TW1** | Running `BUILD` (2 tasks) + queued `WRITE` (3 tasks), no cursor/anchor | `]t` lands `BUILD 1/2` (`1/5`, `wrapped: false`); `[t` lands `WRITE 3/3` (`5/5`, `wrapped: false`). |
| **TW2** | Queued `PLAN` above running `BUILD` in `## Pomodoros` | Running `BUILD` hoists to group 0 (`1/N`); `PLAN` follows in ledger order. |
| **TW3** | Closed `[x]` and cancelled `[-]` Pomodoros + open `BUILD` | Only `BUILD` tasks enter the queue; closed/cancelled links ignored. |
| **TW4** | Task linked under both `PLAN` and running `BUILD` | Deduplicated once under `BUILD` with `extraGroups: 1`; never visited twice. |
| **TW5** | Cursor on `WRITE 2/4`; press `]T`, then `[T` | `]T` lands `READ 1/2`; from `WRITE 2/4`, `[T` lands `BUILD 1/2` (previous group's first task). |
| **TW6** | Only 1 occupied Pomodoro (3 tasks); press `]T` | Lands on task `1/3` with `wrapped: true`. |
| **TW7** | Counted `3]t`, `2]T`, `2]]`, `2]}` | Steps 3 tasks / 2 occupied Pomodoros with modular wrap; `[[ s t w n b ]]` flashes directionally. |
| **TW8** | Cursor on `[[job#^sase-video-demo]]` inside `20261218.md` `## Pomodoros` | `]t` opens `job.md` at `^sase-video-demo` (does not skip it); `]T` jumps to next occupied Pomodoro. |
| **TW9** | Cursor on `- [ ] () — WRITE` header in `20261218.md` | `]t` opens `WRITE 1/4`; `[t` opens `WRITE 4/4`; `]T` jumps to `READ 1/2`. |
| **TW10** | Land on `BUILD 1/2` (`a`), close `a` (`[x]`), press `]]` | `anchor-gap` resumes at `BUILD 1/1` (`b`, first surviving `afterKeys`), never restarting at rank 1. |
| **TW11** | Land on last task of `BUILD` (now emptied after close), press `]}` | `afterGroupIds` jumps cleanly to the next surviving occupied Pomodoro (`WRITE 1/4`). |
| **TW12** | Same-note `[[#^gtd]]` and Event Task `[[#^standup]]` under open Pomodoros | Included in queue; Event Task toast omits `Alt+Z snooze`. |
| **TW13** | Blocked `[?]` task and off-clock `#off` task linked under open Pomodoros | Both included; Blocked shows `Ctrl+Shift+B deps` hint; off-clock wears `◌ off-clock` chip and does not inflate on-clock `linksCount`. |
| **TW14** | Note has two open tasks ending in `^dup`; link points to `[[note#^dup]]` | Skipped (`counts.unresolved: 1`); never guesses a line. |
| **TW15** | 0 open Today tasks, 2 Snoozed tasks (next `22:00`) | Empty toast & `t` walker footer read `Today clear` + `⏰ 2 snoozed · next 22:00`; Snoozed tasks never walk until woken. |
| **TW16** | Starting or renaming an open Pomodoro (`detailsChanged` only) | `t` walker footer updates `▶` / group label / hue immediately without reloading Tasks. |
| **TW17** | `linksCount = 12`, `linksCap = 10` | `t` walker footer meter renders `12/10` with `.bob-freshness-meter-over` (red); selector `t` stays dot-free. |
| **TW18** | Tasks indexing or `todayCache` not ready | `api.todayWalk.queue()` returns `{ available: false, reason }`; `t` walker footer hides (distinct from `Today clear`); `]t` shows truthful unavailable notice. |

### 8.2 Live Verification Checklist (In Obsidian)

- [ ] `[[ s t w n b ]]` renders smoothly in light and dark themes; clicking `t` slides the thumb and mounts the `t` walker footer with the 120 ms crossfade.
- [ ] `]t` / `[t` glide across Today tasks in `sase.md`, `bob.md`, `job_2026_paperclip.md`, and `2026/20261218.md`, recording `<C-o>` jumps and never altering `]s` review state.
- [ ] `]T` / `[T` and `]}` / `[{` jump cleanly between `FIX`, `PLAN`, `BUILD`, `WRITE`, and `READ` Pomodoros; toast dots match each Pomodoro's configured hue.
- [ ] Completing (`Ctrl+Enter`), snoozing (`Alt+Z`), or unlinking (`Ctrl+Shift+Enter`) a landed Today task does **not** hijack the cursor, and the next `]]` lands on the exact next remaining Today task.
- [ ] Starting a placeholder Pomodoro immediately flips `▶` and its time range into the `t` walker footer.
- [ ] Narrowing the Obsidian window sheds remaining Pomodoro groups (`…`), then detail, hint, and meter cleanly without overflowing the status bar.

---

## 9. Draft Glossary Memory Strand (`today-walk.md`)

*(To be written via `/sase_memory_write` during implementation, alongside updates to `glossary:walker-footer` and `glossary:link-walk`.)*

```markdown
---
title: Today Walk
aliases:
  - t walk
  - today-walk
summary: The ]t / [t bracket walk over open tasks linked under today's open Pomodoros, grouped by Pomodoro (]T / [T).
---

The `t` bracket walk over today's planned tasks: open `#task` lines that have a
dedicated [[task-link]] under today's open [[pomodoro]] entries in today's daily
note (`docs/plan.md#today`, [[decisions:today-is-read-from-the-ledger]]).

`]t` / `[t` step forward and backward through those tasks in running-first
ledger order (the unique running timed Pomodoro first, then remaining occupied
open Pomodoros in daily-note order, deduplicated by `(path, blockId)`),
wrapping; `]T` / `[T` jump to the first task of the next / previous occupied
open Pomodoro, cycling; and `]]` / `[[` and `]}` / `[{` repeat them while `t` is
the active family in the `[[ s t w n b ]]` status-bar selector. From a Task Link
or open Pomodoro header inside today's daily note, `]t` enters directly at that
task or Pomodoro; after closing, unlinking, or snoozing a landed task, the next
step resumes at its surviving neighbour without restarting at the top.

The walk is strictly read-only and navigation-only: it never writes the vault,
never auto-advances on task edits or closes, and never touches the `]s` review
walk. [[snoozed-task]] rows stay out of Today until woken. Its status-bar panel
is the `t` member of the [[walker-footer]], wearing each Pomodoro's
[[task-type]] hue and showing the `n/cap` on-clock link budget meter. Not the
`]s` review walk, the `]w` off-Today lane walk, the `]n` [[link-walk]], or the
`]b` bank walk. See `docs/reference/plugins/bob-navigation-hotkeys.md`.
```

---

## 10. Recommended Phased Implementation Plan

1. **Phase 1 — Ledger Model & Cache (`bob-ledger-tools`):** Enrich `todayCache` (`openEntries`, `resolvedLinks`, `budgetSummary`, `detailsChanged` status-bar refresh), add `072-today-walk-model.js`, expose memoized `api.todayWalk` v1, and add unit tests covering `TW1`–`TW4`, `TW12`–`TW15`, `TW18`.
2. **Phase 2 — Navigation Walk, Selector & Toast (`bob-navigation-hotkeys`):** Add `544a-today-walk-model.js`, `544b-today-walk-notice.js`, `544c-plugin-today-walk.js`; wire `"t"` into `bracketRepeat`, `[[ s t w n b ]]`, `api.walkMode` v8, and the 4 commands; style `.bob-nh-today-walk` and Pomodoro-hue rail; add unit tests covering `TW5`–`TW11`.
3. **Phase 3 — `t` Walker Footer (`bob-ledger-tools`):** Add `123a-today-walker-footer.js`, wire `route.mode === "t"` in `122`, `121`, `240` (including click → `]]`), add `[data-theme-hue]` OKLCH ink + `bob-freshness-meter-over` + `bob-walker-panel-in-t` CSS, and add unit tests covering `TW15`–`TW18`. Build (`npm run build`), validate (`npm run validate`, `npm run docs:check`), and deploy via `bob plugins sync`.
4. **Phase 4 — Vault Vimrc, Docs & Glossary:** Add `]t`/`[t`/`]T`/`[T` mappings to `~/bob/obsidian_vimrc.md`, update `bob-plugins/docs/` and `bob-cli/docs/`, and add `glossary:today-walk` (updating `glossary:walker-footer` and `glossary:link-walk`) via `/sase_memory_write`.
