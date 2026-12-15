# Task create and close times — design research

Researcher: `grk`. Independent swarm report. Do not treat this as the synthesis.

- **Question:** How should Bob store, render, and use creation and completion *times* for tasks, and how should those times decide when a note bullet gets a timestamp, while staying intuitive, reliable, and beautiful? Critique `^task-create-close-times`, adjust requirements where justified, and recommend a solution.
- **Vault task:** `~/bob/bob.md#^task-create-close-times` — *Start automatically storing the creation time for all tasks that are created!* Sub-bullets: display that time on the create-date mark (example: `+1915` instead of `+today`); stamp a task note iff the write minute differs from the task's creation minute; store completion time in the same change.
- **Related, out of this bead's writer scope:** WIP `^universal-create-prop` (one `created` property for notes and tasks); blocked `^task-props-use-time` (migrate *all* date properties to times); shipped `^note-bullet-datetimes` and `^datetime-shorthands`.
- **Evidence:** vault census 2026-12-14 over 8,086 Markdown files under `~/bob` excluding `.obsidian`, `done/`, `_conflicts`, `xlib`, `lit_review`; Tasks 8.6.0 at `~/bob/.obsidian/plugins/obsidian-tasks-plugin` (`taskFormat: dataview`, `setCreatedDate: true`, `setDoneDate: true`, `globalFilter: #task`); `docs/date-marks.md` (DN7 datetime non-mark; stamp contract “today shows the time”); `docs/capture.md#task-note-stamps`; `src/native/capture/plan.rs` `date_string` / `stamp_capture_note_block`; `src/native/capture/sub_bullet.rs`; `src/native/note_stamp.rs`; `src/native/task_complete/tree.rs` `add_or_replace_completion_field`; `src/native/task_log_stamp.rs`; GitHub `obsidian-tasks-group/obsidian-tasks#3372` (closed not planned, 2026-06-09). Glossary: note-bullet, work-log, task-drawer, task-requirement. Decisions: `task-log-entries-are-stamped-at-write`, `task-reqs-are-met-with-their-task`, `task-block-anatomy`, `capture-bullets-mirror-the-task-block`, `mac-capture-is-a-thin-client`, `capture-keystrokes-have-latency-budgets`, `bob-cli-releases-ride-a-daily-train`.
- **Date of evidence:** 2026-12-14. bob-cli HEAD `2f5437d2`.
- **Peer reports:** not consulted (per swarm instructions). Prior accepted research `research:202612/universal_created_property/universal_created_property.md` is cited only as shared context on the Tasks parser cliff, which this report re-verified from the installed plugin.
- **Figures:** Mermaid CLI `@mermaid-js/mermaid-cli@12.0.0`, PDF-mirroring config, DejaVu Sans, Puppeteer `--no-sandbox`.

| Figure | Size | Fit |
| --- | --- | --- |
| Where a new task's minute should be stored | 769.655 × 834 px | 84.8% |
| When a date mark should show a clock | 643.119 × 562 px | 100.0% |
| When a note bullet should get a timestamp | 863.212 × 808 px | 75.6% |

## Bottom line

**Yes — do this, as a scoped slice of “times on task dates.” Do the spirit. Tighten the storage and the example rendering.**

Storing a creation minute on every new task, showing that minute on the quiet `+` mark, using it to decide whether a later note needs its own stamp, and recording a completion minute on close is a good idea. It turns the already-shipped date-mark timeline (`+ Aug 29  ✓ Sep 3`) into a same-day story (`+ 19:15  ✓ 21:02`) and replaces a planner-state proxy (“did this draft create the task?”) with a data comparison every writer can share, including Obsidian `o` / `O`.

The letter of the task over-unifies two things that must stay apart:

1. **The Tasks-owned calendar day** (`[created::YYYY-MM-DD]`, `[completion:: YYYY-MM-DD]`).
2. **The Bob-owned clock minute** (`[at:: 19:15]`, `[done_at:: 21:02]`), sitting with `fresh` / `keeps` / `type`, *left* of every field Tasks parses.

Putting a datetime *inside* `[created::]` or `[completion::]` on a `#task` line is a reliability failure, not a formatting choice. Tasks 8.6.0 still matches only `YYYY-MM-DD`, parses fields right-to-left, and stops at the first unrecognized value. Bryan’s vault uses Dataview format, `setCreatedDate: true`, `setDoneDate: true`, `sort by created` in `dash.md`, and 37 open recurring tasks. Issue [#3372](https://github.com/obsidian-tasks-group/obsidian-tasks/issues/3372) (configurable date formats, including times) was closed **not planned** on 2026-06-09.

The example `+1915` is the wrong voice. Compact `HHMM` belongs to daily-note `[start::1700]` event clocks. Date marks and note-stamp shorthands already speak `19:15` and `16:39`. A plus glyph plus `1915` reads as a year. Show **`+ 19:15`** when the created day is today; keep `+ yesterday` / `+ Dec 8` on other days, with the time on hover.

## Requirement adjustments

These are changes to the task as filed. Each is justified below.

| Filed | Adjustment | Why |
| --- | --- | --- |
| Store creation *time* on the task | Store a **companion minute** `[at:: HH:MM]` **and** keep date-only `[created::YYYY-MM-DD]` | Tasks 8.6.0 date regex, RTL stop, recurrence clone, `dash.md` `sort by created` |
| Example render `+1915` instead of `+today` | Render **`+ 19:15`** (colon, 24-hour, same metrics as `+ today`) **only when the created date is today** | Matches stamp/snooze clocks; `1915` looks like a year beside `+`; other days already have a short day label |
| Stamp a note iff current minute ≠ task creation minute | Read **minute** as full `YYYY-MM-DD HH:MM`, never clock-of-day; **date-only legacy tasks keep today’s “predates this draft” rule** | Same clock time tomorrow would otherwise suppress stamps; old tasks have no minute to compare |
| Store completion time | Companion **`[done_at:: HH:MM]`** left of Tasks fields, plus date-only `[completion:: YYYY-MM-DD]` as today | Same parser cliff as created; completion is typically the rightmost Tasks field, so an unrecognized value beside it blinds `id` / `priority` / `repeat` / `created` |
| (unstated) backfill | **No backfill** | Unknown stays unknown; 1,272 live + 4,342 `done/` created fields are date-only; 212 live `[x]` tasks already lack even a completion *date* |
| (unstated) cancelled / scheduled / fresh | **Out of this bead** | Cancel logs already carry the minute (`decisions:task-log-entries-are-stamped-at-write`); scheduled and fresh are calendar days by contract; that is `^task-props-use-time` |
| (unstated) recurring | Write companions on the closed occurrence and the clone; **date fields stay date-only** | Tasks recurrence math and `setCreatedDate` cloning require a Tasks-readable `created` |
| (unstated) gcal settle | Completion minute is the **event end**, capture/hotkey closes use the **gesture minute** | `gcal/refile.rs` already stamps completion with the event’s day |

## Critique of the plan

The plan as stated, three bullets:

1. Automatically store creation time on all newly created tasks.
2. Display that time when rendering the create date (`+1915` vs `+today` as a prompt, not a spec).
3. Use that time so a note bullet is stamped iff the current minute is not the task’s creation minute; also store completion time.

**The idea is good.** Two days ago `^note-bullet-datetimes` and `^datetime-shorthands` made later notes a journal (`16:39` today, `Dec 8` later). Tasks still have only a day. That is why a note written with a new task is unstamped: it inherits `+ today`. Without a creation minute, “same draft” is the only proxy for “same moment.” The proxy is invisible to Obsidian `o` / `O`, which today stamps every finished note on an existing task even one minute later in a new gesture — and would stamp a second capture in the *same* minute. A stored minute makes the rule a pure function of bytes.

**Putting the minute inside `[created::]` fights the display contract Bob already won.** `docs/date-marks.md` is explicit: storage is `[key:: YYYY-MM-DD]`; a datetime is vector **DN7**, a dashed orange repair pill, because Tasks cannot read it. `api.dateMarks` v1 is frozen dates-only. Created is the quietest mark on purpose. The beautiful move is to *replace* the word `today` with a clock of the same width, not to grow a second grammar or a repair border.

**`+1915` is a useful prompt and a bad default.** The vault already has three clock voices:

| Family | Stored | Shown today | Count (live, 2026-12-14) |
| --- | --- | --- | --- |
| Note / log italic lead | `*YYYY-MM-DD HH:MM* —` | `16:39` | 2,174 stamp leads |
| Snooze marks | cache, not a task field | `19:00`, `15:32` | (display contract in `docs/snooze-marks.md`) |
| Daily-note event start | `[start::1700]` | raw / other paint | 15 lines |

Created marks live in the first family. Colonated `HH:MM` is the voice date-marks already chose when it rejected “a time on every day” as nearly as long as the original (`docs/date-marks.md` rejected alternatives). Compact `HHMM` is the event-start family, which date-marks deliberately leaves untouched (DN8).

**“Current minute ≠ creation minute” is the right rule once a minute exists, and the wrong rule to apply to clock-of-day.** A note added at 19:15 the next day must stamp. The comparison is two `YYYY-MM-DD HH:MM` values from `task_log_stamp`, the same helper logs already use.

**Completion time belongs in this bead.** A closed task already shows `+ Aug 29  ✓ Sep 3`. Same-day close without a clock wastes the one case where time is the interesting fact. It is also the cheaper half of `^task-props-use-time`: freshness, decay, walk, and ticklers stay day-grained (`src/native/freshness/state.rs` `compare_created`, `src/native/periods/brief.rs` `created_on_or_before`).

**This bead should not wait on `^universal-create-prop`, and should not implement it.** That task is about one property *across notes and tasks*. This task is about minutes *on task identity*. They share a reader (`created_instant`) and they keep different byte forms: notes may move to trailing `[created:: YYYY-MM-DDTHH:MM]` under that other design; task lines cannot.

## What exists today

Reconciled census, 2026-12-14, live vault excluding `done/` unless noted.

| Line | Stored form | Precision | Count |
| --- | --- | --- | --- |
| `#task` `[created::]` | `YYYY-MM-DD` (spaced or not) | day | **1,272 live**, **4,342 in `done/`**, **zero** with a time |
| `#task` `[completion::]` | `YYYY-MM-DD` | day | **640 live**, **3,966 in `done/`**, **zero** with a time |
| Live `[x]` `#task` missing `[completion::]` | — | — | **212** |
| `[cancelled::]` | day | day | 214 |
| Open `[repeat::]` | Tasks rule | — | **37** |
| `[at::]` / `[done_at::]` | — | — | **0** |
| Later task notes, logs, dated records | italic `*YYYY-MM-DD HH:MM* —` | minute | **2,174** leads |
| Daily-note `[start::1700]` | compact `HHMM` | minute | 15 |

Writers already have a gesture minute. `task_log_stamp(now)` emits `YYYY-MM-DD HH:MM`. Capture then throws the time away: `date_string(today)` in `src/native/capture/plan.rs` is `%Y-%m-%d`, and `format_task_line` writes `[created::{created}]`. Close paths call `add_or_replace_completion_field(line, date)` with a day (`task_complete/tree.rs`, `task_status_hooks/settle.rs`, `gcal/refile.rs`). The minute is sitting in the function arguments and never reaches the task line.

Note stamps already *almost* do what this task wants. `stamp_capture_note_block` skips the stamp when this draft created the target block id (`planner.task_was_created` plus “not in the original file”). Nested notes, requirements, Gmail wires, and same-draft birth notes stay plain (`docs/capture.md#task-note-stamps`). Plugin `o` / `O` / `Ctrl+Shift+O` stamps when you leave insert on an existing task (`docs/reference/plugins/task-status-cycler.md`). The missing input is the owner’s creation minute.

## Hard constraints

### The Tasks parser cliff

Verified against the installed plugin, 2026-12-14:

- Version **8.6.0**, Dataview format, `createdDateSymbol: "created::"`, `doneDateSymbol: "completion::"`.
- Date fields compile with `eu(symbol)` → `ru(symbol, "(\\d{4}-\\d{2}-\\d{2})")` **end-anchored**. A `T19:15` or ` 19:15` suffix does not match.
- Internal `dateTimeFormat` is `YYYY-MM-DD HH:mm` and is **not** wired to created/done parsing.
- Settings: `setCreatedDate: true`, `setDoneDate: true`, `globalFilter: "#task"`.
- `dash.md:993` (`PENDING Tasks`) runs `sort by created`. `rotten.md`, `crowded.md`, and `blocked.md` run Tasks queries, several in short mode.
- Recurring completion with `setCreatedDate` clones the description and appends a fresh date-only `[created::]`. An unrecognized datetime left in the description becomes a **duplicate created field** on every next occurrence — already a date-marks repair condition (exactly one `created::` per line).

An unrecognized field at the **right** of the line is the dangerous case. Tasks walks right-to-left and stops. `[completion:: 2026-12-14T21:02]` as the last field before `^id` blinds `created`, `scheduled`, `priority`, `repeat`, `id`, and `dependsOn`. Companion times therefore **cannot** sit next to `completion`. They sit with Bob-owned fields (`fresh`, `keeps`, `type`, `h`), left of the Tasks run.

`fresh` already proves this layout works: live lines look like `[fresh:: 2026-12-14] [created::2026-12-14] [priority:: medium] [scheduled:: 2026-12-31] ^id`. Tasks never learns `fresh` and still sees everything to its right.

### Date-marks and Dataview

- Canonical mark form is `[key:: YYYY-MM-DD]` (`docs/date-marks.md` eligibility). Datetime is DN7: no mark, repair pill on a `#task` line.
- Stamp contract: **today shows the time; any other day shows the day.** Tooltip is `{short date}[ at HH:MM] · {relative}`. Copy yields the full datetime.
- `api.dateMarks` v1 `{ fields: ["created","scheduled","completion","cancelled"], model(field, dateText) }` is frozen dates-only. Time is an additive v2 (or an options object), never a breaking change to `model("created", "2026-12-14")`.
- Dataview types `YYYY-MM-DDTHH:MM` as datetime and a space-separated `YYYY-MM-DD HH:MM` as text. Companion values are **`HH:MM` text**, with the calendar day living in `created` / `completion`. Offsets stay out (logs already reject them).

### Other contracts

- `decisions:task-log-entries-are-stamped-at-write`: logs keep leading italic minutes. This bead does not move them onto `created`.
- `decisions:task-reqs-are-met-with-their-task`: a req never gains `[created::]` or companions.
- `decisions:mac-capture-is-a-thin-client`: Mac Capture renders Bob’s bytes. Fixture drift rides exact-SHA macOS CI.
- `decisions:capture-keystrokes-have-latency-budgets`: one clock snapshot per committed gesture (`BOB_NOW` in tests).
- `decisions:bob-cli-releases-ride-a-daily-train`: capture output grows `[at::]`; treat the writer commit as `feat!` if the documented capture bytes change. No `Cargo.toml` / `CHANGELOG.md` edits.

<div id="figure-where-minute-lives">

```mermaid
---
title: "Where should a new task's minute be stored?"
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 14
    wrappingWidth: 220
---
flowchart TD
  Q1{{"`**Datetime in created or completion?**`"}}
  CLIFF["`**Tasks parser cliff**<br/>Right-to-left stop, recurrence duplicates, dash sort dies`"]
  Q2{{"`**Wait for Tasks dates?**`"}}
  WAIT["`**Issue 3372**<br/>Closed not planned, June 2026`"]
  Q3{{"`**Companion HH:MM left of Tasks fields?**`"}}
  WIN["`**at and done_at**<br/>Date-only created and completion stay Tasks-safe`"]
  Q1 -->|Yes| CLIFF
  Q1 -->|No| Q2
  Q2 -->|Yes| WAIT
  Q2 -->|No| Q3
  Q3 ==>|Yes| WIN
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class Q1,Q2,Q3 decision
  class CLIFF,WAIT risk
  class WIN outcome
```

_Keep Tasks-readable date-only `created` and `completion`, and store the minute in Bob-owned companion fields that sit left of every field Tasks parses._

</div>

![Where a new task's minute should be stored](task_create_close_times__grk_assets/where_minute_lives.png)

## Recommended solution

One semantic instant per event, two stored facts on the task line, one visual mark per fact.

### 1. Storage

New and newly closed `#task` lines, local time, minute precision, no seconds, no offset:

```markdown
- [ ] #task Ping Alice [at:: 19:15] [created::2026-12-14] ^ping-alice
- [x] #task Ship it [at:: 19:15] [done_at:: 21:02] [created::2026-12-14]  [completion:: 2026-12-14] ^ship
```

With freshness already on the line, companions stay in the Bob-owned prefix:

```markdown
- [x] #task Ship it [fresh:: 2026-12-14] [at:: 19:15] [done_at:: 21:02] [created::2026-12-14]  [completion:: 2026-12-14] ^ship
```

Rules:

- `[created::]` and `[completion::]` remain date-only on `#task` lines. Spacing matches each field’s current writer (`created` as today writes it; `completion` keeps the Tasks double-space before `^id`).
- `[at:: HH:MM]` is the created clock. `[done_at:: HH:MM]` is the completion clock. Names can be bikeshed at plan time; the invariants are Bob-owned, `HH:MM` with a colon, and **left of every Tasks-recognized field**.
- Writers that already share one `task_log_stamp` across logs use that same minute for `at` / `done_at`.
- Gcal settlement writes `done_at` from the event’s end minute and `completion` from the event’s day.
- Split of a *stamped* note inherits that stamp’s date into `created` and its time into `at`. Split of an unstamped birth note uses the gesture minute (today’s “`[created:: today]`” plus `at`).
- Recurring: the closed occurrence gets `done_at`; the clone gets a new `at` of the clone minute and a Tasks-readable date-only `created`. Date-only `completion` on the closed occurrence stays.
- Reopen / gmail reopen already strip `[completion::]`; they also strip `[done_at::]`.
- No backfill. Date-only history remains valid forever.
- Requirements, drawer titles, managed lines, and logs gain neither field.

A hand-placed `[at::]` or `[done_at::]` to the *right* of `created` / `completion` is a repair pill: it is the RTL cliff in user-authored form.

### 2. Display

Extend the date-mark label grammar. Glyphs, quiet tone, resting-on-closed, caret-to-reveal, and copy-is-exact stay.

| Field | Has companion time? | Field date vs today | Label | Tooltip |
| --- | --- | --- | --- | --- |
| created / completion | no | any | current day grammar | current (`Created Wed, Dec 14 · today`) |
| created / completion | yes | **today** | **`19:15`** (replaces `today`) | `Created Wed, Dec 14 at 19:15 · today` |
| created / completion | yes | other day | current day grammar (`yesterday`, `Dec 8`) | adds `at 19:15` |

The money shot on a same-day close:

```text
+ 19:15  ✓ 21:02
```

Midnight rollover already relabels rendered marks. A timed `+ 19:15` becomes `+ yesterday` after midnight; the clock moves into the tooltip. That is the stamp contract applied to task identity.

`api.dateMarks` v1 keeps returning a dates-only model for `model("created", "2026-12-14")`. An additive path accepts the companion time so Task Card / notices can show `+ 19:15` later.

Tasks query results still get a `➕ 2026-12-14` host from Tasks. The existing frame pass overlays the shared mark; it reads `[at::]` / `[done_at::]` out of the description so PENDING/READY rows show `+ 19:15` as well, and it folds those companions so short mode does not leak raw fields.

<div id="figure-when-mark-shows-clock">

```mermaid
---
title: "When should a date mark show a clock?"
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 220
---
flowchart TD
  HAS{{"`**Has companion time?**`"}}
  DAY["`**Day grammar**<br/>today, yesterday, Dec 8`"]
  TODAY{{"`**Field date is today?**`"}}
  CLOCK["`**Clock label**<br/>19:15, full datetime on hover`"]
  MIX["`**Day label**<br/>tooltip adds at 19:15`"]
  HAS -->|No| DAY
  HAS -->|Yes| TODAY
  TODAY ==>|Yes| CLOCK
  TODAY -->|No| MIX
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class HAS,TODAY decision
  class CLOCK focus
  class DAY,MIX outcome
```

_A timed created or completion mark shows `HH:MM` only on that field's calendar day; any other day keeps the existing day label and puts the time in the tooltip._

</div>

![When a date mark should show a clock](task_create_close_times__grk_assets/when_mark_shows_clock.png)

### 3. Note-stamp rule

Replace “task predates this draft” as the *source of truth* with a minute comparison, and keep the old rule as the legacy fallback.

Let `write_minute` be this gesture’s `task_log_stamp`. Let `created_minute` be `created` date + `[at::]` time, or none.

| Owner | Stamp the top-level note? |
| --- | --- |
| New task in this draft (has `at` equal to `write_minute` by construction) | no |
| Existing task with `[at::]`, `write_minute == created_minute` | no |
| Existing task with `[at::]`, `write_minute != created_minute` | yes |
| Existing task, date-only `created` (no `at`) | today’s predates-this-draft rule |
| Nested note, requirement, Gmail wire, log, managed line | no (unchanged) |
| Backdated `YYYY-MM-DD: body` / `YYYY-MM-DD HH:MM: body` | yes, via the existing date-colon writer |

`o` / `O` / `Ctrl+Shift+O` use the same table. A note opened on a task born this minute stays unstamped; one opened later stamps. Nested notes stay plain.

Read “minute” as `YYYY-MM-DD HH:MM`. A note at 19:15 tomorrow stamps.

<div id="figure-when-note-gets-stamp">

```mermaid
---
title: "When should a note bullet get a timestamp?"
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 14
    wrappingWidth: 220
---
flowchart TD
  NOTE{{"`**Stampable top-level note?**`"}}
  SKIP["`**No stamp**<br/>Nested, requirement, wire, log`"]
  MIN{{"`**Owner has a creation minute?**`"}}
  LEGACY["`**Predates this draft**<br/>Keep today's existing-task rule`"]
  EQ{{"`**Write minute equals creation minute?**`"}}
  QUIET["`**No stamp**<br/>Same minute as birth`"]
  STAMP["`**Leading italic stamp**<br/>YYYY-MM-DD HH:MM`"]
  NOTE -->|No| SKIP
  NOTE -->|Yes| MIN
  MIN -->|No| LEGACY
  MIN -->|Yes| EQ
  EQ -->|Yes| QUIET
  EQ ==>|No| STAMP
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class NOTE,MIN,EQ decision
  class SKIP,QUIET,LEGACY muted
  class STAMP outcome
```

_Stamp a later note only when the write minute differs from the task's stored creation minute; date-only legacy tasks keep the existing predates-this-draft rule._

</div>

![When a note bullet should get a timestamp](task_create_close_times__grk_assets/when_note_gets_stamp.png)

### 4. Reader

One helper, conceptually:

```text
created_instant(line) -> { date, time: Option<HH:MM>, source: created+at | created_only | italic_lead | inherited }
completion_instant(line) -> { date, time: Option<HH:MM> }
```

Capture, split, `o`/`O`, date-marks, Tasks-host overlay, and (later) `^universal-create-prop` all call it. Freshness, decay, walk, collect-done, and period briefs keep using the **date** only.

### 5. Writers to touch

Every path that currently calls `date_string(today)` for a new `#task` line grows `[at::]` from the same `now`. Known clusters: `capture/plan.rs` `format_task_line` / `format_pomodoro_task_line`, notebook create, project-note birth, books, gkeep, gmail, highlights ref tasks, snooze, pomodoro start/close/split/merge, transfer. Close paths that call `add_or_replace_completion_field` grow a sibling `add_or_replace_done_at` (or one function that writes both). Plugin settle and gcal refile go through that function so a Tasks-query checkbox click cannot write a date-only completion while Bob would have written a minute.

One clock snapshot per gesture. Bench capture lanes before/after.

## What I would take instead of the letter of the task

I would still ship create + close times now. I would not wait for Tasks. I would not fork Tasks. I would not put ISO datetimes in `[created::]` even though that is the prettiest *single-field* story — it is the story `^universal-create-prop` already had to abandon for `#task` lines. I would not expand this bead to scheduled, cancelled, or fresh. I would not backfill. I would not show a clock on `+ Dec 8`; the tooltip is enough, and that is why stamp shorthands are quiet.

If Tasks ever learns datetimes, a later bead can fold `[at::]` into `[created:: YYYY-MM-DDTHH:MM]` and drop the companion. That is a reopen condition, not a prerequisite.

## Rollout

Readers before writers, on every machine. Same shape as other display-then-byte epics.

1. **Contract + reader (bob-cli).** `created_instant` / `completion_instant`; vectors; `docs/date-marks.md` owns display; `docs/capture.md#task-note-stamps` owns the minute comparison; anatomy / split / completeness docs point at it. Additive JSON only.
2. **Display (bob-plugins / bob-ledger-tools).** Date-marks accept companion times; today → `19:15`; tooltip; Tasks-host overlay; repair pill for companions on the wrong side of Tasks fields; DN/DM vector updates. Deploy with `bob plugins sync` to **all machines** before any writer lands (stale hosts would otherwise show raw `[at::]` pills).
3. **Writers (bob-cli + plugin `o`/`O`).** New tasks write `[at::]`; closes write `[done_at::]`; stamp gating uses the comparison; split inherits a stamped note’s minute; gcal uses event end; reopen strips `done_at`. Likely `feat!`. Record a decision (*task identity stays a Tasks date; Bob stores the minute beside it*) via `/sase_memory_write` when the plan is approved.
4. **Mac Capture fixtures** only if preview bytes drift; exact-SHA macOS CI.

`^universal-create-prop` can proceed in parallel: its note-side trailing datetime and this task’s `[at::]` are two encodings of `created_instant`.

## Acceptance criteria

- Capture at 19:15 writes `- [ ] #task Ping Alice [at:: 19:15] [created::2026-12-14]`. A birth note in that draft has no italic lead. A second capture of a note onto that task at 19:15 is still unstamped. A note at 19:16 is `*2026-12-14 19:16* — …`.
- Live Preview shows `+ 19:15` (quiet created tone), hover `Created Sun, Dec 14 at 19:15 · today`. After local midnight it shows `+ yesterday` and the tooltip keeps `at 19:15`. Caret on the field reveals `[created::2026-12-14]`; companions fold with the mark.
- Completing at 21:02 writes `[done_at:: 21:02]` left of Tasks fields and `  [completion:: 2026-12-14]` before `^id`. The line reads `+ 19:15  ✓ 21:02`.
- Completing a recurring task still mints the next occurrence with **one** Tasks-readable `[created::YYYY-MM-DD]` plus a new `[at::]` of the clone minute. `dash.md` PENDING `sort by created` still orders. Short-mode rotten/crowded glyphs still appear.
- `[created:: 2026-12-14T19:15]` on a `#task` line remains a repair pill (DN7). `[at:: 19:15]` to the right of `[created::]` is a new repair pill.
- Date-only legacy tasks: display unchanged; note stamps still follow predates-this-draft. `o` / `O` on a legacy task still stamps.
- Gcal past-day settle writes `done_at` from the event end. Cancel log minutes stay the cancel authority; no `[done_at::]` on a `[-]` cancel.
- Capture lanes stay inside latency budgets with before/after numbers. Mac CI green on the exact SHA if fixtures change.
- No `Cargo.toml` version or `CHANGELOG.md` edits.

## Open questions and recommended defaults

1. **Companion key names?** → `[at::]` and `[done_at::]`. Short, unique in the vault today (zero hits), readable as “created at” / “done at.” Planner may rename if Bryan prefers `born` / `closed`; the layout invariants stay.
2. **Show the clock on yesterday?** → No. Stamp contract already decided this. Tooltip carries the time.
3. **12-hour `7:15p`?** → No. Vault clocks are 24-hour (`16:39`, snooze `19:00`).
4. **Same-day created and completion both today, hide created clock?** → No. The pair `+ 19:15  ✓ 21:02` is the feature.
5. **Cancelled time on the task line?** → No. The cancel log already has the minute.
6. **Notebook bullets?** → Out of this bead. They already have date-only `[created::]`; `^universal-create-prop` owns that surface.
7. **Split inherit vs now?** → Inherit the italic stamp’s minute when present; otherwise the gesture minute.
8. **One bead or two?** → One epic: storage + display + stamp gating + completion. Display can ship a day earlier than writers.

## Out of scope

- Datetimes inside `#task` `[created::]` / `[completion::]`
- Renaming `created` to `create`
- Backfilling history
- Times on `scheduled`, `cancelled`, `fresh`, `unblocked`
- Stamping birth notes, nested notes, Gap Notes, `%n`, event descriptions
- Moving log rows onto `created`
- Forking or patching the Tasks plugin
- Replacing `dash.md` Tasks queries
- File YAML `created:`
- A Mac Capture card

## Sources and method

Independent design pass, 2026-12-14.

- Vault task `^task-create-close-times` and linked `^universal-create-prop`, `^task-props-use-time`, `^note-bullet-datetimes`, `^datetime-shorthands`.
- Installed Tasks 8.6.0 `main.js` (`eu` / `ru` date regex, Dataview symbols) and `data.json` (created/done dates on, Dataview format).
- GitHub issue [obsidian-tasks#3372](https://github.com/obsidian-tasks-group/obsidian-tasks/issues/3372), closed not planned 2026-06-09; Tasks docs “Date format is not configurable… only `YYYY-MM-DD`.”
- bob-cli `2f5437d2`: capture `date_string` / `stamp_capture_note_block`, `note_stamp.rs`, `add_or_replace_completion_field`, `task_log_stamp.rs`.
- Contracts: `docs/date-marks.md`, `docs/capture.md#task-note-stamps`, `docs/task-anatomy.md`, `docs/snooze-marks.md`, `docs/reference/plugins/task-status-cycler.md`.
- Vault census as tabulated above; `dash.md:993` `sort by created`.
- Decisions and glossary listed in the header.
- Prior consolidated research `research:202612/universal_created_property/universal_created_property.md` used only to locate the parser-cliff claim, then re-checked against the plugin bytes.
