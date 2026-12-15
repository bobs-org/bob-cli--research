# Task create and close times: minute-precise birth and close for every Bob task

> **Research query:** Help decide the best way to implement `~/bob/bob.md#^task-create-close-times`,
> designed to be intuitive, reliable, and beautiful. Critique the plan, adjust the requirements
> where justified (called out clearly), and end with a recommended solution.
>
> **Researcher:** `cld` (one of five independent swarm reports). **Date:** 2026-12-14.
> **Evidence base:** bob-cli `2f5437d2` (bob `0.9.0+24.g2f5437d`), bob-plugins `22e43ec8`,
> installed Obsidian Tasks 8.6.0 with the vault's own settings, the live vault, and the
> earlier consolidated report `research:202612/universal_created_property/universal_created_property.md`.

## Bottom line

**Verdict: build it now, but keep task times out of `[created::]`. Store them in two Bob-owned companion fields.**
The request is sound. It is the last missing piece of a pattern Bob already follows: logs, note
stamps, snooze rows, and project frontmatter are all minute-precise, while task lines are the
only place where the two most important instants, birth and close, are rounded to a day.

The literal reading ("put the time in the created date") is impossible on task lines. I
verified that Tasks 8.6.0 only matches `created:: YYYY-MM-DD`, parses fields right-to-left,
and stops at the first field it does not recognize. A datetime in `created` therefore blinds
Tasks to `created` and every field left of it, and it breaks recurrence. The design that fits
every constraint:

```markdown
- [ ] #task Email Dan about the lease [created_at:: 2026-12-14T19:15] [created::2026-12-14] ^email-dan
- [x] #task Fix the parser crash [created_at:: 2026-12-14T09:12] [closed_at:: 2026-12-14T19:40] [created::2026-12-14]  [completion:: 2026-12-14] ^parser
```

```text
Live Preview, Dec 14:    ☐ Email Dan about the lease  + 19:15
                         ☑ Fix the parser crash  + 09:12  ✓ 19:40        (closed rows rest faint)
Live Preview, Dec 15:    ☐ Email Dan about the lease  + yesterday        (hover: Created Mon, Dec 14 at 19:15 · yesterday)
```

The four rules that matter:

1. **Two companion fields, full local datetimes.** `created_at` is the birth minute and
   `closed_at` is the close minute, for both Done and Cancelled. Both use the
   `YYYY-MM-DDTHH:MM` format, which Dataview types as a DateTime. They sit immediately left
   of the Tasks suffix, the same placement rule `fresh` already follows. `created`,
   `completion`, and `cancelled` stay date-only and byte-compatible with Tasks.
2. **The witness rule.** Bob writes a minute only when it witnesses the moment, or when an
   authoritative source reports it (Google Keep's own creation timestamp). Backfills, copies,
   syncs that reconstruct the past, Tasks recurrence, and back-dated closes write dates only.
   A missing minute means "unknown", never "midnight".
3. **One mark, more precise.** The existing `+` / `✓` / `⊘` marks stay in place and keep the
   same glyphs. When the minute is known they follow the rule the note stamps already use:
   **today shows the time, any other day shows the day.** `today` becomes `19:15`, which is
   exactly as wide, so no layout shifts. The companion field folds away.
4. **A stamp only when it says something new.** A note filed under a task gets a minute stamp
   unless it was written with the task, or in the task's recorded creation minute. A
   back-dated or agent-signed lead is always kept, because it carries information the task
   line does not. This makes stamps lossless: an unstamped note was born in the task's
   minute.

## The task as filed

```markdown
- [*] #task Start automatically storing the creation time for all tasks that are created! [created::2026-12-14] ^task-create-close-times
	- [ ] Display this creation time when rendering the create date!
		- For example, use `+1915` instead of `+today`? This is just an example. Think hard about the best way to render times and when to render them.
	- [ ] This creation time should be used to determine when we add a timestamp to note bullets for a task!
		- Iff the current minute is not equal to the the task creation minute.
	- [ ] We should start storing the completion time too as a part of this change!
```

Neighbors that shape the answer:

- **`^universal-create-prop`** (WIP): *"All note bullets and tasks should use the same property
  for their creation datetime!"* Its consolidated research recommended a trailing datetime
  `created` on notes, kept task lines date-only, and deferred task times. Its open question 2
  already named the safe shape for task times: *"a separate time field placed left of Tasks'
  fields and never written on recurring tasks — not a datetime in `created`."* This report
  develops that option.
- **`^task-props-use-time`** (`[?]`, scheduled 2026-12-31): *"Migrate task properties that
  use a date value to use times instead. This is needed for parity with projects?"*
- **`^note-bullet-datetimes`** (done 2026-12-14) shipped the current note stamps. Its
  cancelled revert (`^revert-datetime-notes`) records why they stay: *"agents can see which
  notes are most recent"*, and it floated *"a grace period?"*

## What exists today

| Thing | Stored as | Where it is written |
| --- | --- | --- |
| Task birth | `[created::YYYY-MM-DD]`, day only | about 15 Rust writers (`capture/plan.rs:7277` `format_task_line` and 17 call sites, `task_split/plan.rs:339`, `ref_tasks/line.rs:402`, `books/plan.rs:230`, `capture_project_note.rs:332`, gkeep, gmail, highlights) and 8 JS writers (`O` open-line `199b-open-line-plan.js:22`, promote `030-task-toggles.js:282/350`, split `257-task-split-apply.js:516`, project seed `110/111`, project reversal `100-yank-and-paths.js:527/783`, the `#task` snippet `030-snippets.js:40`) |
| Task Done | `[completion:: YYYY-MM-DD]`, double-spaced | Rust `task_complete/tree.rs:290` `add_or_replace_completion_field` (5 callers); JS `050-picker-and-links.js:586`. Recurring closes and direct checkbox clicks go through Tasks itself |
| Task Cancelled | `[cancelled:: YYYY-MM-DD]` | scattered: `task_cancel/line.rs`, `project_cancel/*`, `projects/gesture.rs`, `ref_tasks/line.rs`, gmail reopen, JS `addOrReplaceCancelledField` |
| Note under an existing task | leading `*YYYY-MM-DD HH:MM* — ` | Rust capture `capture/plan.rs:7076–7150`; JS `o`/`O`/`Ctrl+Shift+O` settle in `199b-open-line-plan.js:887` |
| "Birth note" exemption | no stamp when written in the same draft (Rust `planner.task_was_created`) or the same Obsidian scaffold (`creationNote`, `141-plugin-open-line.js:374`) | |
| Task logs | leading minute stamp | `decisions:task-log-entries-are-stamped-at-write` |
| Project notes | frontmatter `created: 2026-06-14T08:06:36-04:00` | the source of `^task-props-use-time`'s "parity with projects" |

Display today (`docs/date-marks.md`): `created` renders as a quiet `+ today`, `+ yesterday`,
or `+ Dec 8`, and `completion` as `✓ …`. Note stamps already follow **"Today shows the time.
Any other day shows the day."** (`+ 16:39`-style labels, `Tue, Dec 8 at 20:22 · 5 days ago`
tooltips). The stamp contract explicitly rejected a time on every day and age words like `3h`.

Volume (live vault, `[created::]` / `[completion::|cancelled::]` on `#task` lines): **26–71
tasks born per day** (Dec 8–14) and **27–57 closed per day** (Dec 10–14). A minute matters
at that rate: today's list holds dozens of `+ today` rows that cannot be told apart.

## Hard constraints (verified)

### 1. The Tasks parser cliff

Tasks 8.6.0's Dataview-format regex, read from the installed `main.js`:
`(?:\[|\() *created:: *(\d{4}-\d{2}-\d{2}) *[)\]](?: *,)?$`. It is anchored at the end and
date-only, and Tasks parses from the right until the first key it does not know. The vault
runs `taskFormat: dataview`, `setCreatedDate: true`, `setDoneDate: true`,
`setCancelledDate: true`, and `globalFilter: #task`.

I checked placement with bob's native Tasks engine on a scratch vault:

| Line | Tasks sees `created` and `scheduled`? |
| --- | --- |
| `… Alpha [created_at:: 2026-12-14T19:15] [created::2026-12-14] [scheduled:: 2026-12-20]` | **yes**: `created_at` becomes description text |
| `… Delta [created::2026-12-14] [created_at:: 2026-12-14T07:00] [scheduled:: 2026-12-21]` | **no**: `created` is swallowed into the description |

So a companion must sit **left of the whole Tasks suffix**. This is exactly the rule
`docs/freshness.md` §3 already pins for `fresh` / `refresh` / `keeps` / `unblocked`
(`freshness/placement.rs`).

### 2. Tasks recurrence clones the description

`createNextOccurrence` builds the next occurrence as `{...this, ...nextDates, createdDate:
moment()}`, with the block link and id cleared. Anything in the description, including a
companion field, is copied into the new occurrence, which gets a fresh date-only
`created`. Freshness already refuses recurring lines for this exact reason
(`placement.rs:50`, "Tasks would copy the stamp into the next occurrence").

### 3. Dataview typing

Earlier swarm verification of Dataview 0.5.68 found that `2026-12-13T16:39` parses as a
date+time, while a space form or an offset (`-05:00`) parses as plain text. Format:
`YYYY-MM-DDTHH:MM`, local time, no seconds, no offset. This matches the task-log stamp
decision (no seconds or offsets).

**Gap I found:** bob's native DQL engine types `T.created_at` as `string`, and
`T.created_at.hour` / `T.closed_at - T.created_at` return null. Sorting still works because
ISO strings order lexically. `bob query` needs a small datetime-typing parity fix before
agents rely on duration math. The earlier report's unexplained empty `bob query` table on
note datetimes is probably the same gap.

### 4. Governing decisions

- `decisions:task-log-entries-are-stamped-at-write`: minute precision, local, one stamp per
  gesture; field dates "stay dates from their current sources". The companions add a
  minute **beside** those dates and never change them.
- `decisions:task-block-anatomy`: note stamps belong to note bullets only; logs keep leads.
- `decisions:mac-capture-is-a-thin-client` and
  `decisions:capture-keystrokes-have-latency-budgets`: no Mac-side logic, and the lane cost
  must be stated.
- `decisions:bob-cli-releases-ride-a-daily-train`: no version or CHANGELOG edits; a
  writer-bytes change to documented capture output is probably `feat!`.
- `decisions:fresh-confirms-at-birth`, `ended-synced-meetings-are-born-done`, and
  `past-day-sync-closes-bob-filed-meetings` are the "closes by inference" paths the witness
  rule must leave date-only.

## Critique: is this a good idea?

**Yes, and it is the right size if it is scoped honestly.** Value, in descending order:

1. **Recency people and agents can see.** "What did I just capture?" and "what did I just
   close?" become answerable from the line. That is the same reason the note stamps
   survived their revert. The capture `((` closed-task list already sorts by close date and
   breaks ties by path and line (commit `51867732`); `closed_at` makes its top rows truly
   newest first.
2. **Fewer, truer note stamps.** With a recorded birth minute, a stamp equal to it is pure
   noise. Bryan's "iff" rule removes exactly those stamps and loses nothing.
3. **Lead time for free.** Created → closed in minutes ("closed 1h 16m after it was
   created") is the cheapest honest productivity signal Bob could add, and it needs no new
   UI.
4. **It settles `^task-props-use-time` properly.** Only instants deserve times. Birth and
   close are instants. `scheduled`, `fresh`, and `unblocked` are day-bucket decisions, and a
   time on them would be false precision.

**Where the plan as written would hurt:**

- **"For all tasks" cannot be literal without lying.** Tasks recurrence, gmail or gcal
  reconstruction, the ref-library migration, and back-dated closes have no witnessed
  minute. Writing one there creates confident false data, and false minutes are worse than
  missing ones because they look exact.
- **`+1915` reads as a signed number** (`+1915` is also a year or a country code). Every
  rendered clock in Bob already uses `HH:MM`: stamps `16:39`, snooze `⏰ 15:30`, `woke
  15:32`, and the plan chip. Storage-side `**1915**` is a typing format, not a display one.
- **A strict "iff" on minutes would make birth notes flicker.** In Obsidian, `O` writes
  the task when the line opens. If Bryan spends 90 seconds on the title and then adds a
  note in the same flow, a strict minute test stamps that note while an identical, faster
  flow does not. That reads as random. Keep the gesture exemption and add the minute rule
  on top of it.
- **Two WIP tasks are defining "the creation minute" independently.** `^universal-create-prop`
  plans `[created:: …T…]` on notes; this task needs a separate key on tasks. Shipping both as
  planned gives agents and Dataview two spellings for the same concept. Decide the key once
  (see [adjustment A6](#requirement-adjustments)).
- **Completion through Tasks escapes Bob.** Direct checkbox clicks and Tasks query
  checkboxes complete through the Tasks plugin, so those closes will not get a minute in v1.
  Measure it before building interception.

**Would I take a different approach?** Not a fundamentally different one; every
alternative loses on reliability (see [options](#storage-options-considered)). I would
change four details: the label format, the witness exceptions, the gesture-plus-minute
stamp rule, and the key coordination with `^universal-create-prop`.

## Requirement adjustments

These are the changes to the task as filed, called out clearly:

| # | As filed | Adjusted to | Why |
| --- | --- | --- | --- |
| A1 | "Storing the creation time" (implicitly in the created date) | **A companion `[created_at:: YYYY-MM-DDTHH:MM]`; `[created::]` stays date-only** | Tasks parser cliff and recurrence corruption (verified above) |
| A2 | "All tasks that are created" | **Every gesture-born task**, plus authoritative sources (Keep); **not** recurrence spawns, sync reconstructions, migrations, or rows created without a `created` date (Event Tasks carry none) | Witness rule: never invent precision |
| A3 | `+1915` | **`+ 19:15`**, shown only for today; other days keep `yesterday` / `Dec 8`, with the minute in the tooltip | Matches the shipped stamp shorthand, so a note and its task read identically; `today` → `19:15` is the same width; the stamp contract already rejected times on other days and age words |
| A4 | Stamp notes iff current minute ≠ task creation minute | **Stamp unless the note is written with its task (same draft or creation scaffold) _or_ in the task's recorded creation minute; back-dated and agent-signed leads always stay** | Keeps intent-based birth notes stable, removes redundant stamps, and never drops an agent's signature |
| A5 | "Completion time too" | **Close time: `[closed_at::]` for Done _and_ Cancelled** | The block ID already says *close*; Bob's vocabulary ("close", Close Card, JSON `closed`) treats both as closes; one key instead of two |
| A6 | (unstated) relation to `^universal-create-prop` | **Make `created_at` the one minute key everywhere**: tasks now, and notes when that task flips its writers, instead of a datetime inside notes' `created` | One spelling for "creation minute"; `created` means one thing (a day) on every line; this removes the earlier plan's "datetime OK in `created` on notes but a repair pill on task lines" split. Fallback: if Bryan keeps `[created:: …T…]` on notes, the shared reader accepts both and this task is unaffected |
| A7 | (unstated) history | **No backfill, ever**; legacy tasks keep date labels and today's stamp rule | Unknown stays unknown (same as every prior stamp decision) |
| A8 | (implied by `^task-props-use-time`) | **Times only for instants (birth, close)**; `scheduled` / `fresh` / `unblocked` stay dates. Narrow or close `^task-props-use-time` once this ships | Those are day-bucket decisions; minutes there are false precision |

## Storage options considered

| Option | Shape | Verdict |
| --- | --- | --- |
| **A. Datetime in `created`** | `[created:: 2026-12-14T19:15]` | **Rejected.** Tasks stops parsing and loses `created`, `scheduled`, `id`, and `priority`; `setCreatedDate` recurrence appends a second `created`; `dash.md`'s `sort by created` degrades |
| **B. Time-only companion** | `[created_at:: 19:15]` | Runner-up. 13 fewer characters, but it cannot detect stale clones (recurrence, hand-edited `created`), is not a Dataview DateTime, and forces every reader to join two fields |
| **C. Full-datetime companion** | `[created_at:: 2026-12-14T19:15]` | **Recommended.** Self-validating (its date must equal `created`'s), typed by Dataview, unambiguous for agents, and consistent with the earlier report's note datetime format |
| D. Sidecar index | `.bob/task-times/*.jsonl` keyed by path + block ID | Rejected. Many tasks have no ID; every mover, merger, and hand edit would have to keep it in sync; invisible to Dataview and agents; violates "the line is the truth" |
| E. Replace or fork Tasks' date parsing | — | Rejected. Upstream closed datetime support "not planned" (issue #3372); a fork is a permanent maintenance cost |
| F. Wait for `^task-props-use-time` | migrate every date property | Rejected. Most of those properties should not carry times (A8) |

Option C's cost is visible: about 33 extra characters per new task line in source mode,
plus 32 more once closed. Plugins-off views (GitHub, raw source) show it. That is the price
of one honest, self-checking instant per lifecycle edge. In Live Preview and Reading view it
costs zero pixels.

## Recommended design

### 1. Storage contract

| Field | Value | Paired with | Valid when |
| --- | --- | --- | --- |
| `created_at` | `YYYY-MM-DDTHH:MM` (local, 24-hour, no seconds, no offset) | `created` | exactly one canonical `created_at`, its date equals `created`'s date, and it sits left of the Tasks suffix |
| `closed_at` | same format | `completion` on `[x]`/`[X]`, `cancelled` on `[-]` | the line is closed, exactly one canonical `closed_at`, its date equals the close date, and it sits left of the suffix |

**Placement** extends `docs/freshness.md` §3: the canonical run left of the Tasks suffix
becomes `[fresh::] [refresh::] [keeps::] [unblocked::] [created_at::] [closed_at::]`, then the
suffix. The `_at` keys join the "run-extending non-Tasks keys" set that both Rust parsers
skip, so a freshness stamp never wedges between `created_at` and `created`. In the common
case `created_at` sits right beside `created`. When Tasks has rewritten the line,
`[priority::]` or `[repeat::]` can sit between them, which is harmless.

**Date agreement is the integrity check.** A clone, a hand edit of `created`, or a Tasks
un-toggle can leave a companion that no longer matches. Readers then ignore it. The date
mark shows the plain day, and the stale companion shows the standard dashed-orange repair
pill. `bob task tidy` removes orphaned or mismatched companions.

### 2. Writers: the witness rule

> **Bob writes a minute only when the write _is_ the moment, or an authoritative source
> reports the moment. Otherwise it writes the date alone.**

| Writer | `created_at` | `closed_at` |
| --- | --- | --- |
| Capture (CLI, Mac, agents), split (Rust and JS), promote, `O` open-line, the `#task` snippet, project seed and promotion, `bob ref create` reading tasks, book chapters, successor and Close Card creations | **yes**: the gesture's one clock snapshot | — |
| Bob closes: `=x`, Ctrl+Enter, Close Card, complete-label, successor-offer close, req carry close, decay Drop, project-cancel cascade (one stamp for the whole cascade), mail close, `bob task complete/cancel` | — | **yes**, but only if the date being written equals the wall-clock date (a close attributed to another day gets the date alone) |
| Recurring tasks closed through Tasks | **never** on lines with `repeat` (mirrors the freshness refusal) | **yes**: close-settle adds it to the closed original **after** Tasks spawns the next occurrence, so it is never cloned |
| Google Keep import | **yes**, from Keep's own `created` instant (`gkeep/render.rs:391` already parses it to a local date) | — |
| gmail or gcal sync, event settle, past-day sync closes, born-done events, the ref-library migration, `copy_template` | no | no |
| Tasks plugin direct clicks, its edit modal, its recurrence spawn | no (out of Bob's hands) | no in v1 (see [watch items](#risks-and-watch-items)) |
| Reopen (any writer that removes `completion` or `cancelled`) | — | **removed** in the same helper |

**Reliability by construction:** one helper per language, with shared vectors, as for
freshness:

- Rust: a `TaskTimes` value threaded into `format_task_line` and its siblings (replacing the
  bare `created: &str`), plus `add_or_replace_close_fields(line, status, date, minute:
  Option<…>)` and `remove_close_fields`. This first consolidates the scattered
  `[cancelled::` writers, a worthwhile cleanup in its own right.
- JS: `api.taskTimes` in bob-ledger-tools (`stampCreated(line, now)`,
  `stampClosed(line, status, now)`, `clearClosed(line)`, `read(line)`), used by
  task-status-cycler, nav-hotkeys, and the snippet.
- **One clock snapshot per gesture**, deterministic under `BOB_NOW` and the injected JS
  clock. One gesture writes one minute everywhere it touches: task, notes, and logs.

### 3. Readers

- `task_times(line) -> { created: {date, minute?}, closed: {status, date, minute?}, issues[] }`
  in Rust (next to `task_fields`) with a JS twin and shared vectors. It never infers: no
  frontmatter, file times, git, or neighbors.
- **Additive JSON**: task rows in capture, `capture-complete`, walks, and plan output gain
  optional `created_at` and `closed_at`, omitted when unknown. The `((` closed list breaks
  same-day ties by `closed_at`.
- **`bob query`**: fix native DQL typing of `YYYY-MM-DDTHH:MM` values (date+time, `.hour`,
  duration subtraction) to match Dataview, with a vector.
- **Lints** (same family as `fresh_malformed`): `created_at_mismatch`,
  `closed_at_on_open_task`, `task_time_misplaced` (a companion inside or right of the Tasks
  suffix, which blinds Tasks), and `task_time_duplicate`.

### 4. Display: "say the minute only when it is today"

The mark family does not change: same glyphs, positions, tones, caret reveal, and toggle.
Only the label and tooltip gain precision.

| Field state | Label | Tooltip line 1 |
| --- | --- | --- |
| created today, minute known | `+ 19:15` | `Created Mon, Dec 14 at 19:15 · today` |
| created today, no minute (legacy) | `+ today` | `Created Mon, Dec 14 · today` |
| created another day | `+ yesterday` / `+ Dec 8` (unchanged) | `Created Sun, Dec 13 at 19:15 · yesterday` (with ` at HH:MM` when known) |
| closed today, minute known | `✓ 19:40` / `⊘ 08:03` | `Done Mon, Dec 14 at 19:40 · today` |
| closed, both minutes known | — | line 2: `1h 16m after it was created`, or `3 days after it was created` from dates alone |

Design choices and their reasons:

- **Today shows the time; any other day shows the day.** This is the exact rule note stamps
  already use, so `+ 19:15` on a task and `19:42 — …` on its note speak one language.
  Yesterday's minute lives in the tooltip (the stamp contract rejected `yesterday 22:10` as
  nearly as long as the source).
- **`HH:MM`, 24-hour, with a colon.** Every rendered Bob clock uses it. The `+` glyph is a
  mask, not a character, so the label never reads as `+1915`.
- **The label swaps `today` for `19:15`, both five characters, in tabular numerals.** No
  reflow, no new chrome, no new colors.
- **One mark per lifecycle edge.** The mark stays at the Tasks field (`created`,
  `completion`, `cancelled`), so the closed-row "timeline" order (`+ … ✓ …`) is unchanged.
  The companion folds to nothing, and caret reveal on either one reveals both raw fields so
  the pair is edited together. If the Tasks field is invalid but the companion is valid,
  the mark renders at the companion instead.
- **Midnight rollover is already solved.** `refreshDateMarksForRollover` relabels in place.
  Marks gain a `data-time` attribute so `19:15` becomes `yesterday` at midnight without a
  reload.
- **Tasks query results** (`dash.md`, `blocked.md`): the frame pass already decorates
  `span.task-created`. It also reads the companion from the row's description text,
  upgrades the label, and hides the companion text in the description. Short mode is
  unchanged (glyph only).
- **`api.dateMarks` v1 stays additive**: `model(field, date, today, { minute })`. Task Card,
  walk footers, and pickers can adopt it later at no extra cost.
- **Lead time stays in the tooltip.** It is one hover away when Bryan wants it and never
  adds noise to the line.

Before and after for a closed same-day task:

```text
Before:  ☑ Fix the parser crash  + today  ✓ today
After:   ☑ Fix the parser crash  + 09:12  ✓ 19:40      hover ✓ → "Done Mon, Dec 14 at 19:40 · today ⏎ 10h 28m after it was created"
```

### 5. Note stamps: a stamp only when it says something new

<div id="figure-note-stamp-rule">

```mermaid
---
title: "When does a note under a task get a minute stamp?"
accTitle: "Note stamp decision under the proposed rule"
accDescr: "Four questions decide whether Bob writes a minute stamp on a note filed under a task: written with the task, explicit date or agent signature, task minute recorded, and same minute as the task."
config:
  flowchart:
    rankSpacing: 10
    nodeSpacing: 10
    wrappingWidth: 200
---
flowchart TD
  Q1{{"`**With its task?**`"}}
  Q2{{"`**Date or agent lead?**`"}}
  Q3{{"`**Task minute known?**`"}}
  Q4{{"`**Same minute?**`"}}
  BORN["`**No stamp**<br/>Born with it`"]
  LEAD["`**Stamp**<br/>Says when or who`"]
  LEGACY["`**Stamp**<br/>Legacy rule`"]
  QUIET["`**No stamp**<br/>Task shows it`"]
  LATER["`**Stamp**<br/>New minute`"]
  Q1 -->|Yes| BORN
  Q1 -->|No| Q2
  Q2 -->|Yes| LEAD
  Q2 -->|No| Q3
  Q3 -->|No| LEGACY
  Q3 -.->|"Yes (new)"| Q4
  Q4 -.->|"Yes (new)"| QUIET
  Q4 -.->|"No (new)"| LATER
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef proposed stroke-dasharray:5 3
  class Q1,Q2,Q3 decision
  class Q4 decision
  class Q4 proposed
  class BORN,LEAD,LEGACY,LATER outcome
  class QUIET focus
  class QUIET proposed
```

_A note keeps a minute stamp only when the stamp adds information: a different minute from
the task's recorded birth, an explicit back-date, or an agent's signature. "With its task"
means the same capture draft or the Obsidian creation scaffold; dashed paths are new._

</div>

Rules, in order:

1. **Written with its task** (same capture draft: `planner.task_was_created`; or the
   Obsidian `O` → note scaffold: `creationNote`): no stamp, as today. In Rust capture a
   draft is one clock snapshot, so this is the same minute by construction.
2. **The typed lead carries information** (`2026-12-01: …` back-date, or an agent run that
   signs `· 🤖 host.agent`): stamp as today. Dropping a same-minute lead would erase the
   signature, which is provenance, not a time.
3. **The owning task has a valid `created_at`** (for a note under a requirement, the req's
   owning task; for a `^prj` note's `## Notes`, the `^prj` line, falling back to the project
   note's frontmatter `created` minute): stamp **iff** the gesture's minute differs from
   that minute.
4. **No recorded minute** (every legacy task): today's rule. The task already existed, so
   stamp.

**Why exact-minute and not a grace window** (as `^revert-datetime-notes` floated): with an
exact minute, "no stamp" means "born in the task's minute", and every note's minute stays
recoverable. A five-minute window would quietly lose information.

**Where it lands:**

- Rust: `capture/plan.rs:7076`. After the existing same-draft check, read the target
  task's `created_at` from `current` contents, which are already loaded at that point. That
  is one line lookup, with no per-keystroke vault scan.
- JS: `planOpenLineNoteStamp` (`199b-open-line-plan.js:887`). After the `creationNote`
  check, compare the owning task's companion minute with `stamp`. Put the helper
  `noteStampRedundant(taskLine, minute, signer)` in the note-stamp twin with a shared
  vector set. Four plugins carry the twin today.

The rule is independent of the note's byte form: it holds for today's italic leads and for
a trailing `created_at` once `^universal-create-prop` flips notes.

## Rollout

Readers ship before writers, on every machine. Each phase is shippable on its own.

1. **Phase 0: consolidate close-field writers** (Rust and JS). One add/replace/remove helper
   per language for `completion`, `cancelled`, and, later, `closed_at`. Byte-identical
   output today, proven by existing vectors.
2. **Phase 1: contract and readers (bob-cli).** `task_times` reader and vectors; placement
   §3 update; lints; additive JSON; native DQL datetime typing fix. Docs:
   `docs/date-marks.md` (labels, tooltip, vectors DM/DN/RO/T additions),
   `docs/freshness.md` §3, `docs/capture.md` §Task-note stamps,
   `docs/reference/vault-format.md`.
3. **Phase 2: display (bob-plugins).** Label and tooltip upgrade, companion fold and paired
   caret reveal, Tasks-result upgrade, rollover `data-time`, repair pill for stale
   companions. Deploy with `bob plugins sync` to **every** host before Phase 3, or stale
   hosts show raw companion pills.
4. **Phase 3: writers.** `created_at` in every gesture-born writer and Keep; `closed_at` in
   every Bob close and in close-settle; removal on reopen. Probably `feat!` under the
   release-train rule (documented task-line bytes change). Bench the capture lanes before
   and after.
5. **Phase 4: note-stamp minute rule** (Rust capture and JS open-line). Update the Note
   Bullet glossary entry ("a note written with the task, or in its creation minute, does
   not") through `/sase_memory_write`.
6. **Phase 5 (only if measured necessary): Tasks-path closes.** After a week, run a saved
   `bob query` that counts today's closes with and without `closed_at`. If direct-click
   closes are common, route `#task` checkbox clicks through Bob's close path, using the
   same capture-phase interception the mail-close guard already uses
   (`187-mail-close-guard.js:808`).

Record one decision via `/sase_memory_write` along these lines: *"Task lines carry their
birth and close minute in `created_at` / `closed_at` beside Tasks' dates; Bob writes a minute
only when it witnesses it."* Link it from `task-log-entries-are-stamped-at-write`.

## Acceptance criteria

- Capture at 19:15 writes `[created_at:: 2026-12-14T19:15] [created::2026-12-14]` left of
  any `priority`, `scheduled`, or `id`. Tasks still parses `created`, `scheduled`, `id`, and
  `priority` (native engine and real Tasks), and `dash.md`'s `sort by created` is
  unchanged.
- A freshness stamp on that line yields `[fresh::] [created_at::] [created::]`, never
  `[created_at::] [fresh::] [created::]`.
- Ctrl+Enter at 19:40 writes `[closed_at:: 2026-12-14T19:40]` and `[completion::
  2026-12-14]`; reopening removes both; a project-cancel cascade gives every row one shared
  `closed_at`.
- Completing a recurring task leaves exactly one `created` on the new occurrence and no
  companion on it; the closed original gains `closed_at`.
- Live Preview today: `+ 19:15`, `✓ 19:40`; after midnight: `+ yesterday`, `✓ yesterday`
  without reload; hover shows the minute and lead time; caret on either field reveals both;
  the toggle restores raw pills; `+ today` for legacy lines is unchanged.
- A note captured to that task at 19:15 (separate draft) is unstamped; at 19:16 it reads
  `*2026-12-14 19:16* — …`; an agent-signed note at 19:15 keeps its signed lead; a
  `2026-12-01: …` back-date keeps its lead.
- Hand-moving `created_at` right of `created` shows a repair pill and a
  `task_time_misplaced` lint; editing `created` to another day makes the companion a repair
  pill, never a lie.
- `bob query 'TABLE … SORT T.created_at'` orders same-day tasks by minute, and
  `T.closed_at - T.created_at` is a duration.
- Capture lanes stay within their budgets (bench before and after); any Mac Capture
  fixture drift is green on the exact-SHA macOS CI run.

## Risks and watch items

| Risk | Mitigation |
| --- | --- |
| A misplaced companion blinds Tasks | Writers only go through the helpers; misplacement lint; repair pill; vectors pin placement |
| Test churn: about 1,007 `[created::` occurrences in bob-cli src and tests, 279 in fixtures, about 280 in plugin sources and fixtures | Mechanical; most tests run under a fixed `BOB_NOW`; land each writer family in its own commit |
| Raw-source noise (GitHub, plugins off) | Accepted cost; the full date is the integrity check (option C over B) |
| Tasks-path closes lack `closed_at` | Expected; measure (Phase 5) before intercepting clicks |
| Stale clones of `created_at` on recurring lines | Never written there; date agreement catches cross-day clones; tidy cleans |
| Mac Capture previews show `task_line` bytes | Thin client: bob returns the bytes; confirm the preview treats `created_at` like `created`; macOS CI gate |
| Two minute keys if `^universal-create-prop` keeps `[created:: …T…]` on notes | Adopt A6; otherwise the shared reader accepts both forms |

## Open questions and recommended defaults

1. **Key names?** → `created_at` and `closed_at`. They are unused in the vault today; I
   checked `created_at`, `closed_at`, `completed_at`, `created_time`, `done_at`, `born`,
   `ctime`, and `at`.
2. **One close key or two (`completed_at` / `cancelled_at`)?** → One, `closed_at`. The
   checkbox says which kind of close it was.
3. **Time format in labels?** → `19:15`. Bryan's `1915` stays a typing grammar (ledger and
   snooze input), not a display form.
4. **Times on yesterday's labels?** → No, only in the tooltip, matching stamps.
5. **Birth notes under the strict "iff"?** → Keep the gesture exemption (A4). If Bryan
   prefers the pure minute rule, delete the `creationNote` branch. That is one line in each
   language, and Phase 4 is otherwise unchanged.
6. **Recurring tasks?** → No `created_at`; `closed_at` on the closed original only.
7. **Keep imports?** → Yes, from Keep's own instant (authoritative, not inferred).
8. **Notes' minute key (`^universal-create-prop`)?** → `created_at` (A6). Decide before that
   task's writer phase, not this one's.
9. **Lead time anywhere but tooltips?** → Not in v1. A later Stats or Day Strip view can use
   the same reader.

## Recommended solution

Ship **minute-precise birth and close times as two self-validating companion fields**, and
keep every existing byte that Tasks and Dataview depend on:

- **Store** `[created_at:: YYYY-MM-DDTHH:MM]` and `[closed_at:: YYYY-MM-DDTHH:MM]` directly
  left of the Tasks suffix (the freshness placement rule, extended). `created`,
  `completion`, and `cancelled` stay date-only. A companion is valid only when its date
  matches its Tasks date.
- **Write** them only when Bob witnesses the moment: every gesture-born task and every Bob
  close (Done or Cancelled), one clock snapshot per gesture, through one helper per
  language. Also write them from Keep's own timestamp. Never write them on recurring
  lines, sync reconstructions, migrations, or back-dated closes. Never backfill. Remove
  `closed_at` on reopen.
- **Show** them by upgrading the existing marks: today reads `+ 19:15` / `✓ 19:40`, other
  days keep `yesterday` / `Dec 8`, and the exact minute and "1h 16m after it was created"
  appear on hover. Same glyphs, same width, same quiet tone. The companion folds away and
  reveals with its partner.
- **Stamp** a note only when the stamp says something new: not when it is written with its
  task, not in the task's creation minute, always for back-dates and agent signatures.
- **Coordinate** with `^universal-create-prop` so `created_at` is the one creation-minute
  key for notes too. **Narrow** `^task-props-use-time` to "done" for instants and "won't
  do" for day-bucket properties.
- **Roll out** readers and display to every host first, then writers, then the note rule,
  and measure Tasks-path closes before deciding whether to intercept them.

## Sources and method

- Vault: `~/bob/bob.md` (`^task-create-close-times`, `^universal-create-prop`,
  `^task-props-use-time`, `^note-bullet-datetimes`, `^revert-datetime-notes`),
  `~/bob/2026/20261214.md`, `.obsidian/plugins/obsidian-tasks-plugin/{data.json,main.js}`
  (8.6.0: regex wrapper `zi`, `createNextOccurrence`, settings), per-day created and closed
  counts.
- bob-cli `2f5437d2`: `docs/date-marks.md` (label grammar, §Stamps, rejected alternatives,
  vectors), `docs/capture.md` §Sub-bullets and §Task-note stamps, `docs/freshness.md` §3,
  `docs/snooze.md`, `docs/snooze-marks.md`; `src/native/capture/plan.rs` (7076–7150,
  7277–7345), `src/native/note_stamp.rs`, `src/native/capture/sub_bullet.rs`,
  `src/native/task_complete/tree.rs:264–306`, `src/native/freshness/placement.rs`,
  `src/native/task_status_hooks/settle.rs:340–375`, `src/native/gkeep/render.rs:386–395`;
  commit `51867732`.
- bob-plugins `22e43ec8`: task-status-cycler `030-task-toggles.js`, `050-picker-and-links.js`,
  `141-plugin-open-line.js`, `143-plugin-close-settle.js`, `180-plugin-editor-edits.js`,
  `187-mail-close-guard.js`, `190-plugin-targets.js`, `199b-open-line-plan.js`;
  bob-ledger-tools `030-snippets.js`, `136-date-marks.js`; nav-hotkeys
  `100-yank-and-paths.js`, `110/111-project-seed*.js`, `257-task-split-apply.js`.
- Experiments (scratch vault, bob `0.9.0+24.g2f5437d` native engine): companion-left vs
  companion-right Tasks parsing; DQL `typeof(created_at)` = `string`, `.hour` and
  subtraction null; ISO sort order correct.
- Memory: decisions roster (125 records); `decisions:task-log-entries-are-stamped-at-write`,
  `decisions:task-block-anatomy`; glossary `note-bullet`, `task-split`, `event-task`.
- Prior research: `research:202612/universal_created_property/universal_created_property.md`
  (Tasks and Dataview verifications, note-field design, open question 2).
- Figure rendered with `@mermaid-js/mermaid-cli` 12.0.0 under the PDF-mirroring config:
  755 × 934 px, fit 86.5%.
