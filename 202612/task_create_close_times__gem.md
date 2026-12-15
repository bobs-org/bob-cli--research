# Task Creation and Close Times (`^task-create-close-times`) — Architecture, Critique, and Design Recommendation

## Executive Summary

Adding minute-level creation and close times to Bob tasks is a **strong, high-payoff improvement** — it fixes a real, freshly introduced UX wart in task-note stamping (`bob-cli-xq`, Dec 13, 2026), unifies task date marks with Bob's new note/log timestamp shorthands (`docs/date-marks.md` § Stamps), and makes same-day task timelines scannable at a glance (`+ 09:15  ✓ 14:30` instead of `+ today  ✓ today`).

However, inspecting the live Obsidian plugins, the vault's 6,339 tasks, and all three repositories (`bob-cli`, `bob-plugins`, `bob-mac-capture`) surfaced **one hard architectural constraint** and **four justified requirement adjustments** that substantially change how this should be built:

1. **Hard constraint (Obsidian Tasks 8.6.0):** Stock `obsidian-tasks-plugin` (`~/bob/.obsidian/plugins/obsidian-tasks-plugin/main.js`) parses `[created::]`, `[completion::]`, and `[cancelled::]` with strict `^\d{4}-\d{2}-\d{2}$` regexes anchored to the right end of the line, stopping on the first unrecognized field. Putting a time *inside* `[created:: 2026-12-14 19:15]` or `[completion:: 2026-12-14 19:42]` **breaks Obsidian Tasks**, breaks `dash.md`'s `sort by created`, swallows Tasks fields to the left (`[repeat::]`, `[priority::]`, `[scheduled::]`, `[id::]`, `[dependsOn::]`) into `task.description`, triggers duplicate-field appends on edits/toggles, and breaks `bob stats` / `bob query --tasks` parity.
2. **Recommended storage:** Keep `[created:: YYYY-MM-DD]`, `[completion:: YYYY-MM-DD]`, and `[cancelled:: YYYY-MM-DD]` strictly date-only, and store local 24-hour truncated minutes in two Bob-owned pre-suffix companion fields: **`[created_time:: HH:MM]`** and **`[closed_time:: HH:MM]`**, placed at the rightmost edge of Bob's pre-suffix zone (`… [fresh:: …] [closed_time:: HH:MM] [created_time:: HH:MM] [created::YYYY-MM-DD] …`). On **90.3%** of non-recurring vault tasks (`3,606 / 3,993`), `[created_time::]` sits physically adjacent to `[created::]` and collapses as one single Live Preview span.
3. **Recommended display:** Render **`+ 19:15`** (colon, standard glyph gap, tabular numerals) — **not** `+1915`, which collides visually with years (`+2026` at 8:26 PM!) and breaks Bob's universal `HH:MM` instant grammar. Follow the exact rule `docs/date-marks.md` already established for Stamps: **today shows the time (`19:15`); any other day shows the day (`yesterday`, `Dec 8`, `Dec 8, 2025`); hover always shows `at HH:MM`**.
4. **Recommended note-stamping rule:** Replace the fragile in-memory `scaffold.creationNote` flag with the durable creation-time predicate, but **soften strict minute equality (`now != created`) to a 1-minute birth grace window (`0 <= now - created <= 1 min`, configurable with `0` for strict)** so typing a first note across a `:55 → :05` minute boundary does not falsely stamp a 10-second-old note. Always honor explicit user backdates (`YYYY-MM-DD:`), and keep agent-signed notes on human-created tasks stamped.
5. **Recommended close-time scope:** Use one unified **`[closed_time:: HH:MM]`** field covering **both** Done (`[completion::]`) and Cancelled (`[cancelled::]`), matching `^task-create-close-times` and closing the visual gap on blank-reason cancels (`+ 09:15  ⊘ 11:40`). Omit `[created_time::]` on recurring tasks (`[repeat::]`) to prevent Obsidian Tasks copy-forward contamination, matching `[fresh::]`.

---

## 1. Critique of the Proposed Plan

### Source Requirements (`~/bob/bob.md` L39–46)

> - `[/] #task` Start automatically storing the creation time for all tasks that are created!
>   - Display this creation time when rendering the create date! *(e.g. `+1915` instead of `+today`? Think hard about the best way to render times and when to render them.)*
>   - This creation time should be used to determine when we add a timestamp to note bullets for a task! *(Iff the current minute is not equal to the task creation minute.)*
>   - We should start storing the completion time too as a part of this change!

### Is This a Good Idea?

**Yes — with targeted refinements.** Three concrete wins justify the work:

1. **Eliminates a genuinely broken heuristic in task-note stamping (`bob-cli-xq`).** Today (`bob-cli` `6b4b9054f`, `bob-plugins` `323972ab` / `ed434777`), deciding whether a new note bullet under a task stays plain or gets `*YYYY-MM-DD HH:MM* — ` relies on two disconnected ephemeral checks:
   - In `bob capture` (`src/native/capture/plan.rs:7080`): whether the task was created *earlier in the exact same capture draft* (`planner.task_was_created`). Capturing a task and immediately firing a second `bob capture @note+id <note>` 10 seconds later stamps the note.
   - In Obsidian (`plugins/task-status-cycler/src/141-plugin-open-line.js:349-375`): an in-memory `scaffold.creationNote` boolean that is **only** `true` if you press `Ctrl+Shift+O` *without ever leaving Insert mode* after pressing `O`. Pressing `Esc` (flushing the task scaffold), promoting a bullet with `Ctrl+Shift+]`, expanding the `#task` snippet, or adding a requirement with `o` before opening a note all drop `creationNote` and stamp a 5-second-old note.
   - Making the rule a pure function of the task's persisted creation timestamp makes Obsidian and `bob capture` agree everywhere, survive `Esc` and buffer switches, and need zero session state.
2. **Completes a coherent visual language across the vault.** Bob already stamps every task log entry with `YYYY-MM-DD HH:MM` (`decisions:task-log-entries-are-stamped-at-write`), stamps post-creation note bullets the same way, and just shipped note/log stamp shorthands (`docs/date-marks.md` § Stamps) that render `16:39` today and `yesterday` / `Dec 8` later. Right now, a task created today with two notes reads:
   ```text
   - [/] Fix the parser crash  + today
       • 11:42 — Reproduced on empty input
       • 14:18 — Root cause in tokenizer
   ```
   Upgrading `+ today` to `+ 09:15` (and `✓ today` to `✓ 14:30`) snaps the task line and its child notes/logs into a single intraday timeline and removes the awkward doubled-word noise of `+ today  ⧗ today` and `+ today  ✓ today`.
3. **Completion time prevents an ugly half-finished asymmetry.** If we stored creation time alone, every task created and completed today would render as `+ 09:15  ✓ today` — visually lopsided. Storing close time alongside creation time turns same-day completions into `+ 09:15  ✓ 14:30` and unlocks future intraday cycle-time analytics in `bob stats`.

### Five Honest Risks & Weaknesses to Call Out Up Front

1. **The Obsidian Tasks 8.6.0 parser wall (critical).** The naive format `[created:: 2026-12-14 19:15]` breaks `obsidian-tasks-plugin` v8.6.0 catastrophically (proved in §2). That forces companion fields, which adds raw-Markdown width (~22 chars on open tasks, ~43 chars on closed tasks) when viewing source mode, git diffs, or plugins-off Markdown.
2. **The `:59 → :00` minute-boundary cliff in Requirement 2.** Under strict `current_minute != creation_minute`, a task created at `19:29:45` whose first note finishes typing at `19:30:05` (20 seconds later!) gets stamped `*2026-12-14 19:30* — `. Because `task-status-cycler` stamps on `insert-leave` (`141-plugin-open-line.js:117`), anyone spending 15–30 seconds writing a task and its first note crosses a minute boundary **25–50% of the time**. Worse, writing two initial bullets across the boundary leaves bullet #1 plain and stamps bullet #2 seconds later.
3. **Direct checkbox clicks bypass `task-status-cycler`.** Clicking a checkbox with the mouse in Reading View or inside a ````tasks` block (`dash.md`, `rotten.md`, `blocked.md`, `crowded.md`) is handled directly by `obsidian-tasks-plugin`, bypassing `task-status-cycler`. A direct-click close will omit `[closed_time::]` (degrading safely to `✓ today`), and a direct-click reopen (`[x]` → `[ ]`) strips `[completion::]` without stripping `[closed_time::]` — so the design *must* detect, flag, and self-heal orphaned close-time fields.
4. **Wide writer surface across two repos + templates.** Tasks are created in **14 distinct code paths** (10 in `bob-cli`, 4 in `bob-plugins`, plus 2 Templater files) and closed in **10+ paths**. Missing any writer causes silent inconsistency.
5. **Special-case task semantics need explicit rules.** Recurring tasks (Obsidian Tasks copies `description` to future occurrences), born-done / past-day Google Calendar meetings (`decisions:ended-synced-meetings-are-born-done`, `decisions:past-day-sync-closes-bob-filed-meetings`), Google Keep notes (which carry upstream UTC creation timestamps), Gmail tasks, and notebook bullets (`- Idea [created::2026-12-14]`) all behave differently if left unspecified.

### Summary of Justified Requirement Adjustments

| # | Original Requirement | Proposed Adjustment | Why It Is Justified |
|---|---|---|---|
| **A1** | Store creation & completion time on tasks *(implied: inside `[created::]` / `[completion::]`)* | Keep `[created:: YYYY-MM-DD]` and `[completion:: YYYY-MM-DD]` date-only; add pre-suffix `[created_time:: HH:MM]` and `[closed_time:: HH:MM]` | Stock Obsidian Tasks 8.6.0 strictly rejects non-`YYYY-MM-DD` values and stops right-to-left parsing, breaking `dash.md`, `sort by created`, dependencies, and `bob stats`. |
| **A2** | Render example `+1915` instead of `+today` | Render **`+ 19:15`** (colon + standard glyph gap), **only when `Δ == 0` (today)**; show day label (`yesterday`, `Dec 8`) otherwise and `at HH:MM` in every tooltip | `+2026` at 8:26 PM looks like the year `2026`; `+1915` looks like a year/count; Bob already uses `HH:MM` on every single-instant surface (`Stamps`, `Snooze`, `Day Strip`) and `docs/date-marks.md` Stamps already established "Today shows time, other days show day". |
| **A3** | Stamp note bullet iff `current_minute != creation_minute` | Use a **1-minute birth grace** (`0 <= delta_min <= 1`, configurable via `note_stamp.creation_grace_minutes`, default `1`, `0` = strict), evaluated at **note-open time** in Obsidian; always normalize explicit `YYYY-MM-DD:` backdates; still stamp agent-signed notes on human tasks | Eliminates the 25–50% false-stamp cliff when crossing `:59 → :00` while typing initial notes, preserves backdate syntax, and keeps agent attribution truthful. |
| **A4** | Store completion time (`[completion::]`) | Unify close time as **`[closed_time:: HH:MM]`** for **both** Done (`[completion::]`) and Cancelled (`[cancelled::]`); omit `[created_time::]` on recurring tasks (`[repeat::]`) and Event Tasks | Matches `^task-create-close-times`, makes blank-reason cancels symmetric (`+ 09:15  ⊘ 11:40`), needs 2 keys instead of 3, and prevents recurring copy-forward corruption. |

---

## 2. Empirical Constraints from the Live Vault and Installed Plugins

### Vault Audit (`~/bob`, 2026-12-14)

Scanning all Markdown files in `~/bob` (excluding `_conflicts/`, `_generated/`, `.bob/`):

- **Tasks:** 6,339 total `#task` lines — **640 open**, **4,825 done**, **874 cancelled**.
- **Existing date fields (100% `YYYY-MM-DD` today):**
  - `[created::]`: **5,557** on `#task` lines (plus 2 Templater expressions in `_templates/daily.md` and `_templates/new_project.md`), **207** on non-task bullets (notebooks).
  - `[completion::]`: **4,610** (100% `YYYY-MM-DD`).
  - `[cancelled::]`: **869** (100% `YYYY-MM-DD`).
- **Field ordering on existing tasks:**
  - `[created::]` is the **first** Tasks key on **3,606 of 3,993 non-recurring tasks (90.3%)**. Of the 1,951 tasks with another Tasks key before `[created::]`, **1,564 (80.2%)** are `[repeat::]` recurring tasks; only 387 are non-recurring (`priority`, `id`, `dependsOn`).
  - `[completion::]` is preceded by at least one other Tasks key (`created`, `repeat`, `scheduled`, `id`, `priority`) on **~95%** of completed tasks (`4,370 / 4,610`).
- **Vault queries:**
  - **7 fenced `tasks` blocks** (`dash.md` including `sort by created` in `PENDING Tasks`, `rotten.md`, `blocked.md`, `crowded.md`).
  - **1 `dataviewjs` block** (`dash.md`, which reads `app.plugins.plugins["obsidian-tasks-plugin"].getTasks()`).
  - **0 DQL (`dataview`) blocks** querying task `created` or `completion` fields. Analytics live in Rust (`bob stats`, `bob periods`).

### Installed Obsidian Tasks v8.6.0 & Dataview v0.5.68 Mechanics

Verified directly from `~/bob/.obsidian/plugins/obsidian-tasks-plugin/main.js` and `data.json`:

- `data.json` sets `"taskFormat": "dataview"`, `"setCreatedDate": true`, `"setDoneDate": true`, `"setCancelledDate": true`.
- `main.js` defines the Dataview field regexes using helper `zi(r)` anchored to `$`:
  ```js
  createdDateRegex:   zi(/created:: *(\d{4}-\d{2}-\d{2})/),
  doneDateRegex:      zi(/completion:: *(\d{4}-\d{2}-\d{2})/),
  cancelledDateRegex: zi(/cancelled:: *(\d{4}-\d{2}-\d{2})/),
  ```
- `deserialize(t)` strips fields right-to-left in a `do { ... } while (n.matched && w <= 20)` loop and **terminates on the first unrecognized trailing token**. Everything remaining stays in `task.description`.
- `createNextOccurrence(e, n)` clones `this` (preserving `this.description` verbatim), replaces `createdDate` with `window.moment()`, and clears `doneDate` / `cancelledDate`.
- In `bob-cli`, **both** `src/native/dataview/tasks/task.rs` (`DATE_VALUE = ^\d{4}-\d{2}-\d{2}$`, consumed by `bob query --tasks` and `bob stats` via `StatsTaskParser`) and `src/native/task_status_hooks/parse.rs` (`valid_task_date` length-10 check) intentionally mirror this exact right-to-left parser.
- Verified from `~/bob/.obsidian/plugins/dataview/main.js` (`EXPRESSION.date`): Dataview parses `YYYY-MM-DDTHH:MM` (with literal `T`) as a Luxon `DateTime`, parses `YYYY-MM-DD HH:MM` as a plain string, and parses bare 4-digit numbers like `0815` / `1915` as **integers (`815`, `1915`)** — silently dropping leading zeros! Colon-formatted `08:15` / `19:15` stays a lossless string.

---

## 3. Storage Architecture: Alternatives Evaluated

| Option | Raw Markdown Example (Open → Closed) | Tasks 8.6.0 Compat | Raw Delta (Open / Closed) | Stale / Drift Safety | Verdict |
|---|---|---|---|---|---|
| **A. Inline datetime in `[created::]` / `[completion::]`** | `[created:: 2026-12-14 19:15]` → `… [completion:: 2026-12-14 20:05]` | **Broken** (kills `createdDate`, `doneDate`, left-adjacent fields, `sort by created`, `bob stats`, triggers duplicate fields) | +6 / +12 chars | Perfect | **Blocked** while stock Obsidian Tasks 8.6.0 is active |
| **B1. Orthogonal time-only companion fields *(Recommended)*** | `[created_time:: 19:15] [created::2026-12-14]` → `[closed_time:: 20:05] [created_time:: 19:15] [created::2026-12-14]  [completion:: 2026-12-14]` | **100%** (pre-suffix zone) | +23 / +45 chars | Good: DRY (no duplicate date); recurring omitted; orphaned `closed_time` repair-flagged & auto-cleaned | **Winner** |
| **B2. Full ISO datetime companion fields** | `[created_at:: 2026-12-14T19:15] [created::2026-12-14]` → `[closed_at:: 2026-12-14T20:05] …` | **100%** (pre-suffix zone) | +32 / +63 chars | Strongest self-validation (`date(at) == date`), native Dataview `DateTime`, **but** duplicates dates and forces double-edit on manual date changes | Strong runner-up |
| **C. Hidden Obsidian comments (`%%...%%`)** | `%%t:1915%% [created::2026-12-14]` | Pre-suffix only (leaks into `task.description`) | +11 / +22 chars | Poor: Obsidian strips `%%` before Reading View & Tasks DOM, blocking `+ 19:15` in Reading View / `dash.md`; invisible to Dataview | **Rejected** |
| **D. Vault-synced `.bob/task-times/<host>.jsonl` sidecar** | *(no change to task line)* | **100%** | 0 chars | Poor: most new tasks lack `^block-id`; breaks on title edits, cut/paste, Vim Undo, and plugins-off readability | **Rejected** |
| **E. Child log bullet under every task** | `- ➕ *2026-12-14 19:15*` | **100%** | +1 line/task | Bloats every one-line task into a multi-line block | **Rejected** |

### Why B1 Beats B2 (and When Option A Could Reopen)

- **Why B1 (`[created_time:: HH:MM]` + `[closed_time:: HH:MM]`) wins over B2 (`[created_at:: YYYY-MM-DDTHH:MM]`):**
  1. **Single source of truth (DRY):** `[created::]` owns the date; `[created_time::]` owns the minute. If Bryan manually edits `[created::2026-12-14]` to `2026-12-13` (or uses Tasks' click-to-edit date modal), there is no second date copy to fall out of sync.
  2. **18 fewer characters on every closed task** (45 vs 63 chars), keeping Source Mode, git diffs, and mobile Markdown cleaner.
  3. **Zero active Dataview DQL consumers:** Our vault audit found zero DQL queries doing datetime math on `created` or `completion` (all analytics live in Rust `bob stats`, which can trivially combine `created` + `created_time` into a `NaiveDateTime`).
  4. **B1's two theoretical staleness cases are structurally neutralized:** omitting `[created_time::]` on recurring tasks eliminates Tasks copy-forward (exactly as `[fresh::]` does in `src/native/freshness/placement.rs:49-51`), and repair-flagging + auto-stripping orphaned `[closed_time::]` handles Reading-View checkbox reopens.
- **Why `closed_time` beats separate `completion_time` + `cancelled_time`:** A task can never be simultaneously Done and Cancelled; `closed_time` mirrors `^task-create-close-times`, saves 4 chars over `completion_time`, covers both `✓` and `⊘`, and halves the reader/writer surface. *(Trade-off: if someone flips `[-]` directly to `[x]` via stock Tasks without `task-status-cycler`, `closed_time` stays attached to the new `[completion::]` rather than turning orphaned. That gesture is vanishingly rare in Bryan's keyboard-first workflow; if zero risk is preferred over brevity, `completion_time` + `cancelled_time` is a clean drop-in substitute.)*
- **Why `HH:MM` (with colon) beats `HHMM` in storage:** Avoids Dataview integer coercion (`0815` → `815`), matches `YYYY-MM-DD HH:MM` across all task logs and note stamps (`decisions:task-log-entries-are-stamped-at-write`), and is immediately legible as a clock time in raw Markdown. Unlike backdated note stamps (`docs/date-marks.md` L282), **`00:00` is a real midnight minute** — omitted fields mean "no time recorded", so no sentinel is needed.
- **What would reopen Option A:** If Bryan ever replaces `obsidian-tasks-plugin` with a Bob-native task query renderer (or upstream Obsidian Tasks adds `HH:MM` support to Dataview date fields), a one-shot migration can fold `[created_time::]` / `[closed_time::]` straight into `[created::]` / `[completion::]` / `[cancelled::]`.

### Canonical Task-Line Anatomy & Zone Placement

Extending `docs/reference/vault-format.md` L39–43 and `src/native/freshness/placement.rs` (plus JS mirror `080-freshness-placement.js`):

```text
- [x] #task Fix parser [type:: FIX] [fresh:: 2026-12-14] [closed_time:: 20:05] [created_time:: 19:15] [created::2026-12-14] [priority:: high]  [completion:: 2026-12-14] ^fix
      └───── body ────┘└──────── Bob pre-suffix zone (Tasks stops before here) ──────────────────────┘└────────────── Obsidian Tasks suffix (parsed right → left) ──────────────┘
                                                          │                     └─────────┬──────────┘                                         │
                                                          │                      adjacent on 90.3% of tasks                                    │
                                                          │                      → single Live Preview span (+ 19:15)                          │
                                                          └────────────────────────── pair-linked reveal (✓ 20:05) ────────────────────────────┘
```

**Critical placement subtlety:** Placing `[closed_time::]` to the **left** of `[created_time::]` keeps `[created_time::]` physically adjacent to `[created::]` *even after the task is closed*. Both keys join `fresh` / `refresh` / `keeps` / `unblocked` as run-extending pre-suffix keys in `tasks_suffix_start` (`src/native/freshness/placement.rs:546` and `080-freshness-placement.js`), so later freshness stamps always land cleanly to the left of `[closed_time::]` / `[created_time::]` and never split `[created_time::]` away from `[created::]`.

Note that `src/native/note_tasks.rs:440` (`clean_description`) already strips *all* `[key:: value]` inline fields generically, so task titles in `bob capture`, `bob plan`, `bob-mac-capture` previews, and `block-id-prompt` ID suggestions stay completely clean without custom per-field stripping.

---

## 4. Display & Interaction Design ("Intuitive, Reliable, Beautiful")

### Visual Grammar: Unified with `docs/date-marks.md`

**Core rule (identical to Stamps in `docs/date-marks.md` L267):**
> **Today shows the time (`HH:MM`). Any other day shows the day. Hover always shows the exact date and time.**

#### Why `+ 19:15` Beats `+1915`

- **`+1915` collides with years and counts:** At 8:26 PM (`20:26`), `+2026` literally reads as the year `2026`; at 8:05 PM, `+2005` reads as `2005`; `+1915` without a space reads like an integer delta (`+1915`).
- **`+ 19:15` matches every single-instant clock in Bob:** Note/log stamps (`16:39`), Snooze marks (`⏰ 15:30`, `⏰ woke 15:32`), Day Strip (`so far · 19:29`), and Work Logs (`19:29`) all use colon-formatted 24-hour `HH:MM`. Only *ranges* (`0815-0830`) omit colons because two times share a compact pill.
- **Zero extra horizontal width:** `19:15` is **5 characters** — identical to `today` (5 characters), and with `font-variant-numeric: tabular-nums` it fits the exact same visual slot.

#### Before & After Showcase (Viewed on Mon, Dec 14, 2026)

```text
Open, created today (before):      - [ ] Fix the parser crash  + today
Open, created today (after):       - [ ] Fix the parser crash  + 09:15

Scheduled today + created today:   - [ ] Fix the parser crash  + 09:15  ⧗ today     ← no repeated "today"!
Closed same day (before):          - [x] Fix the parser crash  + today  ✓ today
Closed same day (after):           - [x] Fix the parser crash  + 09:15  ✓ 14:30     ← crisp intraday timeline!
Closed cross-day, done today:      - [x] Fix the parser crash  + Dec 10  ✓ 14:30
Cancelled same day:                - [-] Old idea  + 09:15  ⊘ 11:40
Legacy / Tasks-only today:         - [ ] Older-path task  + today                   ← graceful fallback
Open task with child notes today:  - [/] Fix the parser crash  + 09:15
                                       • 11:42 — Reproduced on empty input
                                       • 14:18 — Root cause in tokenizer
```

#### Complete Label & Tooltip Matrix (Today = `2026-12-14`)

| Field | Date | Companion Time | Inline Label | Tooltip (`aria-label`) |
|---|---|---|---|---|
| `created` | `2026-12-14` | `19:15` | **`19:15`** | `Created Mon, Dec 14 at 19:15 · today` |
| `created` | `2026-12-14` | `00:00` | **`00:00`** | `Created Mon, Dec 14 at 00:00 · today` *(real midnight)* |
| `created` | `2026-12-14` | *(absent)* | `today` | `Created Mon, Dec 14 · today` |
| `created` | `2026-12-13` | `22:10` | `yesterday` | `Created Sun, Dec 13 at 22:10 · yesterday` |
| `created` | `2026-12-08` | `20:22` | `Dec 8` | `Created Tue, Dec 8 at 20:22 · 6 days ago` |
| `created` | `2025-12-08` | `20:22` | `Dec 8, 2025` | `Created Mon, Dec 8, 2025 at 20:22 · 371 days ago` |
| `completion` | `2026-12-14` | `14:30` | **`14:30`** | `Done Mon, Dec 14 at 14:30 · today` |
| `completion` | `2026-12-10` | `14:30` | `Dec 10` | `Done Thu, Dec 10 at 14:30 · 4 days ago` |
| `cancelled` | `2026-12-14` | `11:40` | **`11:40`** | `Cancelled Mon, Dec 14 at 11:40 · today` |
| `scheduled` | `2026-12-14` | *(N/A)* | `today` | `Scheduled Mon, Dec 14 · today\nCtrl+Shift+P to reschedule` |

**Tone & typography:** Keep `styles.css` L2074–2189 completely unchanged (`created` quiet at `opacity: 0.7`, `scheduled` today bold at `opacity: 1; font-weight: 650`, closed rows resting at `--text-faint; opacity: 0.75`, `0.22em` glyph-to-label gap). Notice that making `created` read `+ 09:15` while `scheduled` reads bold `⧗ today` actually sharpens visual hierarchy: `today` now stands out as an actionable schedule signal instead of blending into creation metadata.

### Surface-by-Surface Rendering Mechanics

1. **Live Preview (`bob-ledger-tools/src/136-date-marks.js`, `266-plugin-date-marks.js`):**
   - **Adjacent fast path (90.3% of open & closed tasks for `created`):** When `[created_time:: HH:MM]` sits immediately before `[created:: YYYY-MM-DD]` separated only by ASCII spaces, emit **one single `Decoration.replace`** spanning both fields (plus caret-safe folded leading spaces via `dateMarkSelectionFold`). Clicking `+ 19:15` reveals `[created_time:: 19:15] [created::2026-12-14]` together as one unit — zero phantom hidden ranges!
   - **Non-adjacent pair-linked path (`[closed_time::]` ↔ `[completion::]`/`[cancelled::]`, and the ~9.7% non-adjacent `[created_time::]`):**
     - At rest: the valid companion time field (plus its preceding space) is replaced by a zero-width hidden widget, and its `HH:MM` value feeds into the paired date mark (`✓ 14:30` / `⊘ 11:40`).
     - **Pair-linked reveal:** If any selection touches *either* the date field *or* the companion time field, **both** fields reveal simultaneously! Clicking `✓ 14:30` exposes both `[closed_time:: 14:30]` and `[completion:: 2026-12-14]` so the user always sees where `14:30` lives and can edit either one cleanly.
     - Caret-safe space unfolding applies to the collapsed time span just like `dateMarkSelectionFold`, so Vim `h`/`l` or `cw` never traps or reverses keystrokes.
2. **Repair Flag (`styles.css:2198`):**
   - Extend the dashed orange repair-pill selector to include `[data-dv-norm-key="created_time"]` and `[data-dv-norm-key="closed_time"]`.
   - Any time field that is **malformed** (not strict 24-hour `HH:MM` `00:00`–`23:59`, e.g., `9:15`, `25:00`, `1915`, `noon`), **duplicated**, or **orphaned** (`[created_time::]` without a canonical `[created::]`, or `[closed_time::]` without *exactly one* canonical `[completion::]` or `[cancelled::]`, or with both) is **not** hidden or attached — it stays visible with the dashed orange border as a loud repair cue.
3. **Reading View & Dataview `TASK` Views (`266-plugin-date-marks.js` priority 50, before Dataview at 100):**
   - Scan each `<li>` / text node for both date fields and valid companion time fields. Strip the paired companion time token (and one adjacent space) from the DOM text node and pass `time` into `dateMarkModel` so Reading View renders the exact same `+ 19:15` / `✓ 14:30` marks. Unpaired/invalid time fields stay in place for Dataview + repair styling.
4. **Obsidian Tasks Query Results (`dash.md`, `rotten.md`, `blocked.md`, `crowded.md` — `267-plugin-date-marks-tasks.js`):**
   - Because `[created_time::]` / `[closed_time::]` live before the Tasks suffix, Obsidian Tasks renders them inside `.task-description` while rendering `➕ 2026-12-14` inside `.task-created` (and `✅ 2026-12-14` inside `.task-done`).
   - When `renderDateMarksIn` (priority 50) processes `.task-description` inside a `li.plugin-tasks-list-item` (or detached fragment), it replaces `[created_time:: 19:15]` / `[closed_time:: 14:30]` with a zero-visual-footprint `<span class="bob-date-time-carrier" data-time-field="created" data-time="19:15" hidden></span>` (preventing Dataview from painting an ugly pill inside the description!).
   - On the same animation frame before paint, `decorateTasksResultDates(li, today)` reads those carriers from `li`, pairs them with `.task-created` / `.task-done` / `.task-cancelled`, and renders **`+ 19:15`** / **`✓ 14:30`** right inside Tasks' own date spans — keeping Tasks' click-to-edit date picker and right-click postpone listeners 100% intact, with zero disk reads and zero flash!
   - In short mode (`rotten.md`, `crowded.md`), the carrier stays hidden so `.task-description` stays spotless and the short-mode tooltip carries the full datetime.
5. **Midnight Rollover, Toggle, and Secondary Surfaces:**
   - **Midnight rollover:** `refreshDateMarksForRollover(now)` (`266-plugin-date-marks.js:743`) already runs on day change, dispatching `dateMarksRefresh` to editors and relabeling rendered marks in place (`data-time` attribute preserved on `.bob-date-mark`!). At midnight, `+ 19:15` cleanly becomes `+ yesterday` with zero per-minute DOM churn.
   - **Toggle (`toggle-date-marks`):** Turning date marks off reveals both raw fields everywhere (`body.bob-date-marks` gate).
   - **`api.dateMarks` v1:** Add optional `options.time` to `model(field, dateText, options)` and `render(host, field, dateText, options)` — strictly additive and backward-compatible.
   - **Other surfaces:** `bob-navigation-hotkeys`'s lane-walk notice (`543-lane-walk-notice.js:113`) can show `created 19:15` when created today; `bob-mac-capture` requires **zero breaking changes** (`CaptureModels.swift` keeps `created: String` and `completion_date: String?` date-only, `CaptureAgendaInlineText.swift` already dims generic `[key:: value]` fields, and any JSON time fields are additive optional keys per `decisions:mac-capture-is-a-thin-client`).

---

## 5. Note-Bullet Timestamping Contract

### The Core Rule & Grace-Window Critique

Bryan's spec asks to add `*YYYY-MM-DD HH:MM* — ` to a task's note bullet *"iff the current minute is not equal to the task creation minute."*

Let `created_dt` be the local minute reconstructed from `[created:: YYYY-MM-DD]` + `[created_time:: HH:MM]`, and `now_dt` be the current local minute (truncated seconds):

- **Strict equality (`delta == 0`):** Clean in theory, but suffers from the **`:59 → :00` boundary cliff**: creating a task at `19:29:45` and pressing `Esc` after typing its first note at `19:30:05` (20 seconds later) falsely stamps the note!
- **Recommended adjustment — 1-minute birth grace (`0 <= delta <= 1`, configurable via `note_stamp.creation_grace_minutes = 1`, with `0` restoring strict equality):**
  - Covers the entire creation minute **plus** the immediately following minute (60–120 real seconds), cutting `:55 → :05` boundary glitches to near zero while still stamping any note added 2+ minutes later.
  - **In Obsidian (`task-status-cycler`), sample `now_dt` when the note slot opens (`Ctrl+Shift+O` / `o` / `O`),** not on `insert-leave`! If you start writing an initial note 10 seconds after creating the task and spend 90 seconds composing a thoughtful paragraph, it stays plain because you began writing it at task birth; if it *does* qualify for stamping, the actual stamp written on `insert-leave` still uses the commit minute (consistent with `decisions:task-log-entries-are-stamped-at-write`).
  - **In `bob capture`**, keep `task_was_created` (same-draft creation always stays plain, even across a long draft) **and** add the birth-window check on existing tasks: running a follow-up `bob capture @bob+foo "extra detail"` 20 seconds after creating `^foo` now stays plain too!

```mermaid
---
title: "When does a new task note get a timestamp?"
accTitle: "Task note timestamp decision rule"
accDescr: "Five checks route explicit backdates, exempt rows, legacy tasks, birth-window notes, and agent-signed notes to stamped or plain bullets."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 260
---
flowchart TD
  Q1{{"`**Explicit backdate?**`"}}
  Q2{{"`**Stamped or exempt?**`"}}
  Q3{{"`**Has creation time?**`"}}
  Q4{{"`**In birth window?**`"}}
  Q5{{"`**Agent on human task?**`"}}

  O_BACK["`**Backdated stamp**<br/>Normalize date-colon`"]
  O_KEEP["`**Keep unchanged**<br/>Canonical, wire, req`"]
  O_STAMP["`**Prepend minute**<br/>YYYY-MM-DD HH:MM — body`"]
  O_PLAIN["`**Leave plain**<br/>No timestamp lead`"]

  Q1 -->|Yes| O_BACK
  Q1 -->|No| Q2
  Q2 -->|Yes| O_KEEP
  Q2 -->|No| Q3
  Q3 -->|"No (legacy)"| O_STAMP
  Q3 -->|Yes| Q4
  Q4 -->|No| O_STAMP
  Q4 -->|Yes| Q5
  Q5 -.->|"Yes (proposed)"| O_STAMP
  Q5 -->|No| O_PLAIN

  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class Q1,Q2,Q3,Q4,Q5 decision
  class Q5 proposed
  class O_BACK,O_STAMP,O_PLAIN outcome
  class O_KEEP muted
```

*Figure 1: Explicit backdates always normalize, non-note or already-stamped rows stay untouched, legacy tasks without `[created_time::]` always stamp, and new plain notes skip their timestamp only within the task's birth minute window (with an optional guard so an agent adding a note to a freshly created human task still signs it). Verified at 77.9% PDF fit scale via `@mermaid-js/mermaid-cli@12.0.0`.*

### Complete Edge-Case Matrix for Note Stamping

| Case | Behavior | Rationale |
|---|---|---|
| Task created at `19:29`, human adds note at `19:29` (after `Esc`, or via 2nd `bob capture`, or via `Ctrl+Shift+]`) | **Plain** | Core goal: stateless birth detection replaces `scaffold.creationNote`. |
| Task created at `19:29:50`, human opens note at `19:30:05` | **Plain** with 1-min grace *(Stamped if grace = 0)* | Eliminates `:59 → :00` boundary surprise. |
| Task created at `19:29`, human adds note at `19:35` | **Stamped** `*2026-12-14 19:35* — ` | Distinct later thought. |
| User types `2026-12-01: Talked to Bob` during birth minute | **Backdated** `*2026-12-01 00:00* — Talked to Bob` | Explicit backdate intent always wins. |
| Legacy task (`[created::2026-12-14]` with no `[created_time::]`) | **Stamped** | No creation minute recorded → treated as existing task (zero regression). |
| Event Task in `## Events` (no `[created::]`) | **Stamped** (human notes); Google description stays plain | No creation minute; preserves `decisions:private-event-notes-beat-google-per-field`. |
| `^prj` project note section bullet (`## Notes`, etc.) | Read `[created::]` + `[created_time::]` from the note's `^prj` task line | `openLineInProjectSection` already ties non-structural project sections to `^prj`; note that `_templates/new_project.md`'s `^prj` line should also get creation date/time (currently lacks `[created::]`). |
| SASE agent captures note onto a human task created in the same minute | **Stamped & signed** (`*YYYY-MM-DD HH:MM · 🤖 NAME* — `) | Preserves agent provenance (`docs/records.md` § Agent-signed notes); an agent creating the task *and* its notes in the same capture draft still leaves initial notes plain. |
| Future clock skew (`now_dt < created_dt`) | **Stamped** (negative delta is outside `0 <= delta <= grace`) | Fails safe rather than suppressing stamps indefinitely if a future date was hand-typed. |
| DST fall-back (`01:30` repeated once/year) | Same-wall-clock minute matches | Accepted negligible 1-minute/year edge, matching `decisions:task-log-entries-are-stamped-at-write`. |

---

## 6. Complete Writer, Reader, and Bypass Audit

### A. Task Creation Writers (14 Sites)

| Repo / Location | Writer Path | `[created_time:: HH:MM]` Source | Notes |
|---|---|---|---|
| `bob-cli` | `src/native/capture/plan.rs` (`format_task_line`, `format_task_line_with_id`) | Draft's single `now` (`HH:MM` in Bob timezone) | Skip on recurring tasks (`[repeat::]`) and plain non-task bullets (`format_bullet_line`). |
| `bob-cli` | `src/native/capture_project_note.rs` | Draft's single `now` | Applies to seeded tasks and `^prj` line (currently `^prj` omits `[created::]` — optional alignment). |
| `bob-cli` | `src/native/task_split/plan.rs` | Command `now` | New split task gets `[created_time:: HH:MM]` right before `[created::]`. |
| `bob-cli` | `src/native/gkeep/render.rs` (`created_date_in`) | **`KeepNote.created`** converted to Bob timezone (`HH:MM`), fallback `now` | `render.rs:391` already parses full RFC3339 UTC `note.created`! Preserves true phone-capture minute. |
| `bob-cli` | `src/native/gmail/sync/file.rs` (`task_block`) | Sync write minute (`now`) | Matches `file.rs:1476` using `today` and `decisions:task-log-entries-are-stamped-at-write`. |
| `bob-cli` | `src/native/ref_tasks/line.rs` & `highlights_ref/reading_execute.rs` | Invocation `now` | Reading tasks created by `bob ref create` / `highlights sync`. |
| `bob-cli` | `src/native/highlights_ref/annotation_tasks.rs` | Invocation `now` | Highlight-spawned tasks. |
| `bob-cli` | `src/native/books/plan.rs` & `highlights_ref/overwrite/book.rs` | Invocation `now` | Book `^prj` and first chapter tasks. |
| `bob-cli` | `src/native/ref_jobs/fallback.rs` & `capture/plan.rs:2931` | Queue capture minute (`now`) | Fallback inbox task line preserves original capture minute. |
| `bob-plugins` | `task-status-cycler/src/199b-open-line-plan.js` (`formatOpenLineTaskLine`) | Host `HH:MM` (`O` / open-line) | Places `[created_time:: HH:MM] [created::YYYY-MM-DD]` in scaffold; caret stays after `#task `. |
| `bob-plugins` | `task-status-cycler/src/030-task-toggles.js` (`addCreatedFieldToObsidianTaskLine`) | Host `HH:MM` (`Ctrl+Shift+]`) | Adds `[created_time:: HH:MM]` whenever adding `[created::]` (never overwrites existing). |
| `bob-plugins` | `bob-navigation-hotkeys/src/257-task-split-apply.js`, `100-yank-and-paths.js`, `111-project-seed-reqs.js` | Host `HH:MM` | Task Split, Project Promote, and Project Reversal. |
| `bob-plugins` | `bob-ledger-tools/src/030-snippets.js` (`#task` trigger) | Host `HH:MM` | Expands `#task  [created_time:: HH:MM] [created::YYYY-MM-DD]` with caret after `#task `. |
| Vault `_templates/` | `daily.md`, `new_project.md` | Templater `<% tp.file.creation_date("HH:mm") %>` | Add `[created_time:: <% tp.file.creation_date("HH:mm") %>]` before `[created::...]`. |
| *(Intentional exclusions)* | `gcal/render.rs` (Event Tasks), `capture/notebook_create.rs` (notebook bullets), Obsidian Tasks `createNextOccurrence` (recurring) | **Omitted** | Event Tasks have `**HHMM-HHMM**` spans and no `[created::]`; notebook bullets are not `#task`s; recurring tasks must not carry pre-suffix creation times. |

### B. Task Close & Reopen Writers (10+ Sites)

| Repo / Location | Writer Path | `[closed_time:: HH:MM]` Rule |
|---|---|---|
| `bob-cli` | `src/native/task_complete/tree.rs` (`add_or_replace_completion_field` / `remove_completion_fields`) | Upsert `[closed_time:: HH:MM]` in pre-suffix zone on Done; strip on reopen. Covers `bob capture !note:id`, `x!`, and complete-label relations. |
| `bob-cli` | `src/native/task_cancel/line.rs` & `project_cancel/` | Upsert `[closed_time:: HH:MM]` from the same gesture stamp (`decisions:project-cancel-takes-its-work`); strip on `project_cancel/restore.rs`. |
| `bob-cli` | `src/native/task_status_hooks/settle.rs` | Settling ended off-clock Event Tasks: use the **settled meeting's buffered end `HH:MM`** (not reconcile's later clock!). |
| `bob-cli` | `src/native/gcal/refile.rs` & `gcal/plan/` | Born-done (`decisions:ended-synced-meetings-are-born-done`) and past-day (`decisions:past-day-sync-closes-bob-filed-meetings`) Event Tasks: use the **meeting's buffered end `HH:MM`** (never tomorrow morning's sync time!), or omit. |
| `bob-cli` | `src/native/ref_tasks/line.rs` & `highlights_ref/note.rs` & `guard.rs` | Upsert on sync close (`x`/`-`), strip on sync reopen (`guard.rs:526`). |
| `bob-cli` | `src/native/gmail/sync/reopen_plan.rs` | Strip `[closed_time::]` alongside `[completion::]` / `[cancelled::]` when a reply reopens a closed mail task! |
| `bob-plugins` | `task-status-cycler/src/180-plugin-editor-edits.js` (`applyTasksCommandAndMaybeStamp`) | **Critical post-Tasks hook:** After `obsidian-tasks-plugin:set-status-symbol-to-x` (or `-`, or reopen to ` `) runs on `Ctrl+Enter`, upsert `[closed_time:: HH:MM]` on the closed row (joining into the same CM6 undo transaction via `joinHistory: true`, matching `143-plugin-close-settle.js`!) and strip `[closed_time::]` on reopen. On recurring close, only the closed `[x]` line gets `[closed_time::]` — Tasks already spawned the open next occurrence cleanly without it. |
| `bob-plugins` | `task-status-cycler/src/050-picker-and-links.js` (`addOrReplaceCompletionField`, `addOrReplaceCancelledField`, `rewriteTaskLineForLocalFallback`) | Upsert `[closed_time:: HH:MM]` on `x`/`-`; strip on open statuses. Covers Task Link `Ctrl+Enter`, transcluded close, successor-offer close, and fallback writes. |
| `bob-plugins` | `bob-navigation-hotkeys/src/230-schedule-review.js`, `240-cancel-and-lanes.js`, `540-plugin-decay-picker-and-cancel.js` | Task Card Cancel and Decay Drop write `[closed_time:: HH:MM]` from the same Cancel Log write minute (`decisions:task-log-entries-are-stamped-at-write`). |
| *(Bypass path)* | Direct mouse click on checkbox in Reading View or ````tasks` query block (`obsidian-tasks-plugin`) | **Graceful degradation:** close omits `[closed_time::]` (`✓ today`); reopen leaves `[closed_time::]` visibly repair-flagged until stripped by any Bob writer or `bob task tidy`. Never monkey-patch `obsidian-tasks-plugin`. |

### C. Readers, Parsers, Parity, and Performance

- **Shared grammar & twin vectors:** Create one shared vector suite (`tests/fixtures/task_times/vectors.json`, mirrored in `bob-plugins` exactly like `note_stamp`, `freshness`, and `date-marks`) covering:
  - Strict `HH:MM` validation (`00:00`–`23:59`, zero-padded, rejects `9:15`, `24:00`, `1915`, seconds, offsets).
  - Pre-suffix placement (`[fresh::] [closed_time::] [created_time::] <Tasks suffix> ^id`), including `tasks_suffix_start` and idempotent upsert/strip helpers in both Rust (`src/native/task_times.rs`) and JS (`bob-ledger-tools` / `task-status-cycler`).
  - Note-bullet birth-window evaluation (`0`, `1` min grace, negative skew, backdates, legacy date-only).
  - Date-mark display models (today vs yesterday vs older, midnight `00:00`, adjacent single-span fold, non-adjacent pair-linked reveal, Tasks-result carrier pass, repair-pill triggers).
- **Performance (`decisions:capture-keystrokes-have-latency-budgets`):** `bob capture` already computes local `now` once per draft. Formatting `HH:MM` and inserting `[created_time:: HH:MM]` / `[closed_time:: HH:MM]` is pure O(1) string work with zero extra file reads or vault scans (**0.0 ms impact on capture latency budgets**). In Obsidian, `renderDateMarksIn` already runs one `TreeWalker` over text nodes containing `::`, so pairing time fields adds negligible work.
- **Bundle budgets (`bob-plugins/scripts/plugin-bundle-budgets.json`):** `bob-ledger-tools` already owns date marks and `freshness` placement; extending `136-date-marks.js`, `266-plugin-date-marks.js`, and `267-plugin-date-marks-tasks.js` keeps helper duplication minimal (~2–4 KB gzipped). Keep `task-status-cycler`'s time-placement helper small (or delegate via `bob-ledger-tools` `api.freshness` / `api.dateMarks`, just like `freshness` placement in `080-freshness-placement.js:6-12`!).
- **Future `bob stats` unlock (optional follow-up):** `StatsIndex` (`src/native/stats/index.rs`) keeps working with **zero changes** (since `[created::]` and `[completion::]` stay `YYYY-MM-DD`). Once data accumulates, `bob stats` can read `[created_time::]` and `[closed_time::]` to report time-of-day distributions and same-day cycle times.

---

## 7. Recommended Solution & Phased Implementation Roadmap

### The Recommended Design in One Paragraph

Keep `[created:: YYYY-MM-DD]`, `[completion:: YYYY-MM-DD]`, and `[cancelled:: YYYY-MM-DD]` strictly date-only for 100% stock `obsidian-tasks-plugin` 8.6.0 compatibility. Introduce two Bob-owned pre-suffix inline fields — **`[created_time:: HH:MM]`** (written on all non-recurring task creations, omitted on recurring and Event Tasks) and **`[closed_time:: HH:MM]`** (written on Done and Cancelled closes, stripped on reopen) — ordered `[fresh:: …] [closed_time:: HH:MM] [created_time:: HH:MM]` right before the trailing Tasks suffix so `[created_time::]` physically touches `[created::]` on >90% of tasks. Extend `bob-ledger-tools` date marks so **today renders `+ 19:15`, `✓ 14:30`, `⊘ 11:40`** (`HH:MM` with colon, matching Stamps and Snooze marks), **other days render the day label**, and **every tooltip shows `at HH:MM`**, using adjacent single-span folding for `[created_time::] [created::]`, pair-linked reveal for non-adjacent pairs, hidden carriers for Tasks query blocks (`dash.md`, `rotten.md`), and dashed orange repair pills for orphaned/malformed time fields. Replace `scaffold.creationNote` and augment `bob capture`'s same-draft check with a durable birth-window check against `[created::]` + `[created_time::]` (defaulting to a **1-minute grace window**, configurable to `0` for strict minute equality), always honoring explicit backdates and keeping agent-signed notes on human tasks stamped.

### Suggested 4-Phase Rollout

1. **Phase 1 — Shared Contract, Placement, and `bob-cli` Writers**
   - Add `src/native/task_times.rs` (`HH:MM` parser/formatter, pre-suffix upsert/strip, birth-window helper) and shared JSON conformance vectors (`tests/fixtures/task_times/vectors.json`).
   - Update `src/native/freshness/placement.rs` (`tasks_suffix_start`) so `created_time` and `closed_time` extend the pre-suffix zone without disturbing `[fresh::]` ordering.
   - Wire all 10 `bob-cli` task-creation writers (using `KeepNote.created` for `gkeep`) and all `bob-cli` close/reopen writers (using meeting buffered end for born-done / past-day `gcal` and settled off-clock events; stripping `[closed_time::]` in `gmail` reopen and `project_cancel` restore).
   - Add `bob task tidy` cleanup for orphaned `[closed_time::]` on open tasks and stale `[created_time::]` on recurring tasks.
   - Record an accepted decision in `sase/memory/decisions/` (and update `docs/reference/vault-format.md`).
2. **Phase 2 — `bob-plugins` Writers & Post-Tasks Close/Reopen Hooks**
   - Mirror `tasks_suffix_start` and task-time helpers in `bob-ledger-tools` / `task-status-cycler` (validated against the shared vectors).
   - Wire `O`/open-line, `Ctrl+Shift+]`, `#task` snippet, Task Split, Project Promote/Reverse, Task Card Cancel, Decay Drop, and `_templates/{daily,new_project}.md`.
   - Add the post-Tasks close/reopen hook in `task-status-cycler` (`applyTasksCommandAndMaybeStamp`, with `joinHistory: true`) plus `addOrReplaceCompletionField` / `addOrReplaceCancelledField` for Task Links and fallbacks.
3. **Phase 3 — `bob-ledger-tools` Display Marks Across All Surfaces**
   - Extend `docs/date-marks.md`, `136-date-marks.js`, `266-plugin-date-marks.js`, `267-plugin-date-marks-tasks.js`, and `styles.css`:
     - Today shows `19:15`, other days show day label, tooltips show `at HH:MM`, midnight `00:00` renders as `00:00`.
     - Adjacent single-span fold for `[created_time::] [created::]`; pair-linked reveal for non-adjacent pairs.
     - Reading View text-node pairing and Tasks-query hidden carrier + `decorateTasksResultDates` integration (`dash.md`, `rotten.md`, `blocked.md`, `crowded.md`).
     - Repair-pill CSS for malformed/orphaned/duplicate `created_time` and `closed_time`, midnight rollover (`data-time`), and additive `api.dateMarks` `options.time`.
   - Optional polish: `bob-navigation-hotkeys` lane-walk notice showing `created 19:15` for today's tasks.
4. **Phase 4 — Note-Bullet Timestamping Switchover**
   - Switch `task-status-cycler` (`141-plugin-open-line.js`, `199b-open-line-plan.js`) from ephemeral `scaffold.creationNote` to the durable creation-time birth-window check (sampled when opening the note slot).
   - Augment `bob capture` (`src/native/capture/plan.rs`) so follow-up captures within the birth window stay plain (preserving same-draft exemption, explicit backdates, and agent-signer rules).
   - Run full Rust tests (`cargo test`), `bob-plugins` unit + live Obsidian E2E tests (`npm run validate`), and `bob plugins sync`.

### Decisions for Bryan to Confirm Before Planning

1. **Close-time key choice:** Unified `[closed_time:: HH:MM]` covering both Done (`[completion::]`) and Cancelled (`[cancelled::]`) *(recommended)*, **or** separate `[completion_time:: HH:MM]` (plus optional `[cancelled_time:: HH:MM]`)?
2. **Note-stamping birth grace:** **1-minute grace** (`0 <= now - created <= 1 min`, sampled at note-open time in Obsidian) *(recommended to eliminate the `:59 → :00` cliff)*, **or** strict `0`-minute equality (`now == created`)?
3. **Agent-signed notes during birth window:** Should a SASE agent adding a note to a human task created in the same minute still sign/stamp it *(recommended)*, or stay plain?
4. **Google Keep creation time:** Use the Keep note's original creation minute (`KeepNote.created`, converted to local timezone) *(recommended)*, or the `bob gkeep pull` write minute?
