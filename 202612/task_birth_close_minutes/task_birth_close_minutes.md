# Task birth and close minutes — consolidated design research

> **Research query:** How should Bob implement the `^task-create-close-times` task in
> `~/bob/bob.md` so the feature is intuitive, reliable, and beautiful? Is it a good idea,
> would a different approach be better, and which requirement adjustments are justified
> (called out clearly), ending with a recommended solution?

![Infographic for task birth and close minutes, verdict build: Tasks dates stay date-only beside created_at and closed_at companions, Bob records only witnessed minutes, the mark reads + 19:15 / ✓ 19:42 / ⊘ 08:03 today, redundant note stamps are removed, and the rollout runs from field-leak fix through readers, display, and writers to the note-stamp gate](task_birth_close_minutes_infographic.png)

## Bottom line

**Verdict: build.**

All five researchers independently reached the same verdict, and the lead concurs.
This is the last missing piece of a pattern Bob already committed to: logs, note
stamps, snooze marks, and project frontmatter are minute-precise
(`decisions:task-log-entries-are-stamped-at-write`), while a task's two most important
instants — birth and close — are still rounded to a day. At the vault's current rate
(roughly 26–71 tasks born and 27–57 closed per day in the Dec 8–14 window, per cld's
live census), dozens of `+ today` rows per day are indistinguishable. The feature also
replaces a fragile session-state heuristic (the capture draft check and Obsidian's
in-memory `creationNote` flag) with a pure function of bytes that every writer can
share.

The [one-paragraph design](#recommended-design): **keep `[created::]`, `[completion::]`,
and `[cancelled::]` date-only forever; add two optional Bob-owned companions,
`[created_at:: YYYY-MM-DDTHH:MM]` and `[closed_at:: YYYY-MM-DDTHH:MM]`, placed
[left of the entire Tasks suffix](#the-tasks-parser-cliff-makes-the-literal-reading-impossible);
render the pair as one upgraded date mark (`+ 19:15` / `✓ 19:42` / `⊘ 08:03` today, the
existing day labels otherwise, the exact minute on hover); write a minute only when
[Bob witnesses the moment](#writers-and-the-witness-rule) or an authoritative source
reports it; and [suppress a note bullet's automatic stamp](#the-note-stamp-gate) only
when its write minute provably equals the task's recorded birth minute.** No backfill,
no companions on recurring lines, no datetime ever inside a Tasks date field.

## What the task asks and what survives

1. **Store creation time for all new tasks** → survives, as a companion field, with
   "all tasks" scoped to *witnessed* creations (see
   [the witness rule below](#writers-and-the-witness-rule)).
2. **Display it on the create mark, e.g. `+1915` instead of `+today`** → survives as
   **`+ 19:15`** (colon), shown **only when the task was created today**.
3. **Stamp a task's note bullet iff the current minute ≠ the creation minute** →
   survives, read as a comparison of full absolute minutes,
   [layered on top of the existing birth-gesture exemption](#figure-note-stamp-gate),
   failing open (stamp) when the minute is unknown.
4. **Store completion time too** → survives, widened to *close* time: one `closed_at`
   key covering Done **and** Cancelled.

### Requirement adjustments explicitly called out

| # | As filed | Adjusted to | Why |
| --- | --- | --- | --- |
| A1 | Store the time (implicitly inside the date fields) | Companions `[created_at::]` / `[closed_at::]`; Tasks fields stay date-only | [Parser cliff](#the-tasks-parser-cliff-makes-the-literal-reading-impossible); recurrence corruption; `decisions:task-log-entries-are-stamped-at-write` |
| A2 | "All tasks that are created" | Every **witnessed** creation (gesture-born through any Bob writer) plus authoritative sources (Google Keep's own instant); never recurrence spawns, sync reconstructions, migrations, or backdated writes | Never invent precision; false minutes look exact |
| A3 | `+1915` | **`+ 19:15`**, today only; other days keep `yesterday` / `Dec 8` with the minute in the tooltip | [Matches the shipped stamp grammar](#the-display-language-already-exists); avoids year/integer misreads; same width as `today` |
| A4 | Stamp iff current minute ≠ creation minute | Stamp **unless** written with its task (draft/scaffold) **or** in its recorded creation minute; backdates and agent-signed leads always keep their lead; unknown minute → stamp | Keeps one-gesture births stable across minute boundaries; lossless; preserves provenance |
| A5 | "Completion time too" | **Close time**: one `closed_at` for Done and Cancelled | The block ID says *close*; blank-reason cancels currently lose their minute (verified) |
| A6 | (unstated) history | **No backfill, ever**; legacy lines keep today's behavior | Unknown stays unknown — same call as every neighboring rollout |
| A7 | (unstated) scope vs neighbor beads | Coordinate the minute key with `^universal-create-prop` (one `created_instant` reader; same value grammar); narrow `^task-props-use-time` to instants only — `scheduled`/`fresh`/`unblocked` stay day-bucket decisions | One spelling for one concept; minutes on day-bucket fields are false precision |
| A8 | (unstated) prerequisite | Fix bead `bob-cli-xy` (Split field leak) before adding keys | Every new trailing key widens that leak's blast radius |

## Unanimous findings

_All five reports, independently verified._

### The Tasks parser cliff makes the literal reading impossible

Obsidian Tasks 8.6.0 (installed; `taskFormat: dataview`, `setCreatedDate`,
`setDoneDate`, `setCancelledDate` all on, `globalFilter: #task`) parses `created::`,
`completion::`, `cancelled::`, and `scheduled::` with end-anchored
`(\d{4}-\d{2}-\d{2})` regexes and strips recognized fields right-to-left, stopping at
the first value it does not recognize (mus traced the exact `extractField` loop: an
unrecognized field blinds every recognized field to its *left*).
[The parser-boundary diagram](#figure-tasks-parser-boundary) traces both paths: a
datetime inside a Tasks date stops parsing and recurs as duplicate fields, while the
proposed left-side companions keep Tasks' dates readable.

<div id="figure-tasks-parser-boundary">

```mermaid
---
title: "Why keep minutes outside the Tasks date suffix?"
accTitle: "Rejected datetime fields versus proposed minute companions"
accDescr: "Putting a datetime in a Tasks date stops right-to-left parsing and duplicates unknown fields during recurrence. Proposed Bob companions sit left of the date-only Tasks suffix, preserving its parsing."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 175
---
flowchart TD
  subgraph BAD["Rejected: datetime in created"]
    DT["`**Datetime in created**<br/>Tasks cannot recognize it`"]
    STOP["`**Parser stops**<br/>Left-hand fields unread`"]
    BREAKS["`**Created sorting degrades**<br/>Reschedule editor breaks`"]
    CLONE["`**Recurrence copies unknown bytes**<br/>Duplicate fields accumulate`"]
    DT -->|"right-to-left parsing"| STOP
    STOP -->|"missing dates"| BREAKS
    DT -->|"next occurrences"| CLONE
  end
  subgraph SAFE["Proposed: minute companions"]
    PAIR["`**Minute companions**<br/>Left of Tasks date-only suffix`"]
    PARSE["`**Tasks reads its dates**<br/>Right-to-left parsing preserved`"]
    PAIR -.->|"keeps suffix recognizable"| PARSE
  end
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class DT,STOP,BREAKS,CLONE risk
  class PAIR focus
  class PAIR proposed
  class PARSE outcome
  class PARSE proposed
  style BAD fill:none,stroke:#C0392B
  style SAFE fill:none,stroke:#3B78C2,stroke-dasharray:5 3
```

_Left-side companions preserve Tasks date parsing; datetimes inside Tasks date fields hide earlier fields and accumulate duplicates during recurrence._

</div>

Consequences of a datetime inside `[created::]`, verified from the installed `main.js`
and by cdx's executable regex experiment and cld's scratch-vault test:

- Tasks loses `created` and everything left of it; `dash.md:993`'s `sort by created`
  degrades; short-mode boards and the reschedule editor break.
- Recurrence (`createNextOccurrence` spreads `{...this}` and appends a fresh
  date-only `created`) clones the unrecognized bytes forward — duplicate fields on
  every occurrence. The vault has 37 open recurring tasks (grk).
- Upstream closed configurable date formats as "not planned"
  ([obsidian-tasks#3372](https://github.com/obsidian-tasks-group/obsidian-tasks/issues/3372),
  June 2026), so waiting is not a plan and forking is a permanent cost.
- Bob's own mirrors (`src/native/dataview/tasks/task.rs`,
  `task_status_hooks/parse.rs::valid_task_date`) and the date-marks contract
  (`docs/date-marks.md` vector DN7: a datetime in a date key renders a dashed-orange
  repair pill, not a mark) enforce the same boundary.
- `decisions:task-log-entries-are-stamped-at-write` states it as policy: *"Field dates
  stay dates from their current sources."*

So the companions sit **left of the entire Tasks suffix**, exactly where `fresh` /
`refresh` / `keeps` / `unblocked` already live (`src/native/freshness/placement.rs`,
JS twin `080-freshness-placement.js`) — a layout the vault already proves works.

### The display language already exists

`docs/date-marks.md` §Stamps (line 267): **"Today shows the time. Any other day shows
the day."** — with the exact datetime on hover and in copies. Every rendered clock in
Bob is colonated 24-hour `HH:MM` (stamps `16:39`, snooze `⏰ 15:30`, Day Strip, Work
Logs). All five reports rejected `+1915`: beside a `+` glyph it reads as a signed
number or a year (`+2026` at 8:26 PM), it belongs to the daily-note event-range voice
(`[start::1700]`), and gem verified Dataview coerces bare four-digit values to
integers, silently dropping leading zeros (`0815` → `815`). `19:15` and `today` are
both five characters — with tabular numerals the swap costs zero layout shift.

### Shared ground rules

- **No backfill, ever.** A date without a companion is valid day-precision history,
  not a defect. Never infer minutes from file times, git, or sync observations.
- **`00:00` is a real midnight.** Unknown time = absent companion, never a sentinel.
- **One clock snapshot per gesture** (already the rule for logs): a draft, a cascade,
  or a sync run stamps one minute everywhere it touches.
- **Readers and display ship before writers, on every machine** (`bob plugins sync`),
  or stale hosts render raw companion pills.
- **Writers strict, readers tolerant**, one shared resolver per language with shared
  conformance vectors (the freshness/anatomy precedent).
- The writer phase is probably **`feat!`** under
  `decisions:bob-cli-releases-ride-a-daily-train` (documented capture bytes change);
  no `Cargo.toml`/`CHANGELOG.md` edits.
- Mac Capture stays a thin client (`decisions:mac-capture-is-a-thin-client`): bob
  returns the bytes; JSON changes are additive optional keys; exact-SHA macOS CI
  gates any fixture drift. Capture lanes must stay inside their latency budgets
  (`decisions:capture-keystrokes-have-latency-budgets`) — the work is O(1) string
  formatting from an already-sampled clock.

## Where the reports split and how the lead adjudicated

| Question | Positions | Adjudication |
| --- | --- | --- |
| **Companion value shape** | Time-only `HH:MM` (grk, mus, gem) vs full local datetime `YYYY-MM-DDTHH:MM` (cld) vs RFC 3339 with offset+seconds (cdx) | **Full local datetime, `YYYY-MM-DDTHH:MM`.** [See below](#why-full-local-datetime-beats-time-only). |
| **Key names / close-key count** | `at`/`done_at` (grk), `created_at`/`completion_at` (mus), `created_time`/`closed_time` (gem), `created_at`+`completed_at`+`cancelled_at` (cdx), `created_at`/`closed_at` (cld) | **`created_at` / `closed_at`** — one close key; the checkbox already says which kind of close it was. Both names are unused in the vault (cld checked eight candidates). |
| **Do cancels get a time?** | No — the Cancel Log already has the minute (grk, mus) vs yes (cdx, cld, gem) | **Yes.** Lead verification: `task_cancel/line.rs::edit_source` returns `CancelLogOutcome::None` when the reason is blank — **a blank-reason cancel writes no log entry and loses its minute entirely.** And rendering `⊘ 08:03` from a child log row instead of a line-local field would be a cross-line join in every renderer. |
| **Strict minute vs grace window** | Strict equality, gesture exemption kept (cdx, cld, grk, mus) vs 1-minute grace sampled at note-open (gem) | **Strict, with the gesture exemption kept.** The existing same-draft/scaffold exemption already absorbs the "typed the birth note across `:59 → :00`" cliff gem worries about; strict equality is lossless (an unstamped note provably shares the task's minute, so no information is destroyed — cld) and is literally the filed "iff". Keep gem's grace as a documented one-line fallback knob if boundary stamps prove annoying in practice. |
| **Recurring tasks** | Never write companions on `[repeat::]` lines (cld, mus, gem) vs clone gets a fresh `at` via adapter (grk) vs adapter+verification gate (cdx) | **Never write `created_at` on a `repeat` line** — mirrors freshness's existing `Refusal::Recurring` ("Tasks would copy the stamp into the next occurrence", verified at `placement.rs:49`). `closed_at` goes on the closed occurrence only, written by close-settle *after* Tasks spawns the next occurrence, so it is never cloned. |
| **Retrospective gcal closes** | Use the meeting's buffered end minute (grk, gem) vs date-only in v1 (cdx, cld) | **Date-only in v1.** `decisions:ended-synced-meetings-are-born-done` and `decisions:past-day-sync-closes-bob-filed-meetings` deliberately attribute completion to the note day; a precise minute needs a declared choice between raw end, buffered end, and clipped ledger end (cdx), plus attendance remains unknowable. Event-end precision is a clean later bead. |
| **Does Task Split leak fields into titles/IDs?** | Yes, READY bug `bob-cli-xy` (mus) vs `clean_description` already strips fields generically (gem) | **mus is right where it matters.** Lead verification: bead `bob-cli-xy` is READY and documents Split leaking `[created::]` into the new task's title, block ID, and stub alias (183 live bullets affected). gem's `note_tasks.rs::clean_description` covers capture-preview surfaces, not Split's ID minting. **Fix `bob-cli-xy` first** — every new key widens the leak. |

### Why full local datetime beats time-only

_The biggest split, 3–2 the other way._

The three time-only votes argue byte weight (+23/+45 chars per open/closed line vs
+32/+63) and DRY (no second date copy to drift). The lead sides with the full
datetime, for reliability reasons that go to the heart of the brief:

1. **It fails safe; time-only fails silently.** The companion's embedded date must
   equal its Tasks date, or readers ignore it, the mark falls back to the plain day,
   and the stale companion shows the standard repair pill. A hand edit of
   `[created::]` (including Tasks' own click-to-edit modal), a cross-day clone, or a
   Tasks un-toggle is *detected*. A time-only `[created_at:: 19:15]` silently
   reattaches to whatever date now sits beside it — confident false history, which
   every report agreed is worse than missing history.
2. **The note-stamp gate needs an absolute minute.** Requirement 3 compares full
   instants (19:15 *yesterday* must not suppress today's stamp — grk). Full datetime
   makes the comparison self-contained and fail-open by construction.
3. **Dataview types it.** `YYYY-MM-DDTHH:MM` parses as a DateTime (verified against
   Dataview 0.5.68); `HH:MM` and offset-bearing forms stay text. That also rules out
   cdx's RFC 3339-with-offset shape — offsets *defeat* the typing, add 9 bytes, and
   the vault's stamp convention already rejects seconds and offsets
   (`decisions:task-log-entries-are-stamped-at-write`).
4. **One minute grammar.** The `^universal-create-prop` research already settled on
   trailing `[created:: YYYY-MM-DDTHH:MM]` for *notes*; task companions in the same
   value shape share one `created_instant` reader instead of two spellings.

The cost — ~16 extra source characters per field, duplicated date information, and
lifecycle cleanup — is real but folded away in Live Preview and Reading view. If raw
Markdown weight proves intolerable after a few weeks, the documented fallback is
time-only values with an explicitly narrower local-wall-clock promise (cdx), not
datetimes inside the Tasks fields.

Known gap either way (cld, lead-corroborated): bob's native DQL engine carries
`Value::DateTime` as a string — `T.created_at.hour` and duration subtraction return
null even though sorting works lexically. The plan should include a small
`bob query` datetime-typing parity fix.

## Recommended design

### Storage contract

```markdown
- [ ] #task Call the dentist [created_at:: 2026-12-14T19:15] [created::2026-12-14] ^dentist
- [x] #task Call the dentist [closed_at:: 2026-12-14T19:42] [created_at:: 2026-12-14T19:15] [created::2026-12-14]  [completion:: 2026-12-14] ^dentist
```

- Values: local 24-hour `YYYY-MM-DDTHH:MM`, zero-padded, no seconds, no offset.
- **Placement is contract:** both keys join the run-extending non-Tasks set in
  `tasks_suffix_start` (Rust and JS twins), canonical order `[fresh::] [refresh::]
  [keeps::] [unblocked::] [closed_at::] [created_at::]` then the Tasks suffix —
  `closed_at` left of `created_at` so `created_at` stays physically adjacent to
  `[created::]` even after close (gem measured adjacency holds on ~90% of existing
  non-recurring tasks, enabling a single folded span). A freshness stamp can never
  wedge between companion and date.
- **Validity:** exactly one canonical instance per key; its embedded date equals its
  partner date (`created` for `created_at`; `completion` on `[x]`, `cancelled` on
  `[-]` for `closed_at`); `closed_at` is inactive on open lines. Anything else is
  ignored by readers, shown as the standard dashed-orange repair pill, cleaned by
  `bob task tidy`, and caught by new lints (`task_time_mismatch`, `task_time_misplaced`,
  `task_time_duplicate`, `closed_at_on_open_task`).
- One shared resolver per language — `task_instants(line) -> { created: {date,
  minute?}, closed: {status, date, minute?}, issues[] }` — with shared vectors; it
  never infers from frontmatter, file times, or inherited page fields (cdx verified
  Dataview task rows inherit page `created`, which must not be read as task birth).
- Requirements, drawers, managed rows, and logs gain neither key
  (`decisions:task-block-anatomy`, `decisions:task-reqs-are-met-with-their-task`).

### Writers and the witness rule

> **Bob writes a minute only when the write is the moment, or an authoritative source
> reports the moment. Otherwise it writes the date alone.**

| Writer | `created_at` | `closed_at` |
| --- | --- | --- |
| Gesture-born creation: capture (CLI / Mac / agents), `O` open-line, `#task` snippet, split, promote, project seed/reversal, `bob ref create` reading tasks, book chapters, successor/Close Card creations | yes — the gesture's one clock | — |
| Google Keep import | yes — Keep's own creation instant, projected to Bob's day zone (`gkeep/render.rs` already parses it) | — |
| Bob closes: `=x`, Ctrl+Enter, Close Card, complete-label, successor-offer close, decay Drop, project-cancel cascade (one stamp), mail close, `bob task complete/cancel` | — | yes, **iff the written close date equals the wall-clock date**; a close attributed to another day gets the date alone |
| Recurring (`[repeat::]`) lines | **never** | on the closed occurrence only, added by close-settle *after* Tasks spawns the next occurrence |
| gmail/gcal sync reconstructions, born-done and past-day event closes, ref-library migration, template copies | no | no (v1) |
| Reopen (any writer that strips `completion`/`cancelled`, incl. gmail reopen, project-cancel restore) | — | **stripped in the same helper** |
| Direct Tasks-plugin checkbox clicks / edit modal | no (out of Bob's hands) | no in v1 — degrade to `✓ today`; measure before intercepting |

Build this on consolidated pair-helpers (one add/replace/remove function per language
for the completion/cancelled/closed_at family) rather than today's scattered
string-appends — a worthwhile cleanup on its own (cld's Phase 0), and the only way the
reopen-strips-closed_at invariant stays enforced everywhere.

### Display

**One mark, more precise.** Same glyphs, quiet tones, resting-closed styling, caret
reveal, toggle, and midnight rollover as today (`docs/date-marks.md` owns the
contract). For today, Dec 14:

| Stored | Label | Tooltip |
| --- | --- | --- |
| Created today 19:15 | `+ 19:15` | `Created Mon, Dec 14 at 19:15 · today` |
| Created today, no minute (legacy) | `+ today` | `Created Mon, Dec 14 · today` |
| Created yesterday 09:12 | `+ yesterday` | `Created Sun, Dec 13 at 09:12 · yesterday` |
| Done today 19:42 | `✓ 19:42` | `Done Mon, Dec 14 at 19:42 · today` + line 2: `27m after it was created` |
| Cancelled today 08:03 | `⊘ 08:03` | `Cancelled Mon, Dec 14 at 08:03 · today` |
| Created today at midnight | `+ 00:00` | real midnight, never "unknown" |

```text
Before:  ☑ Fix the parser crash  + today   ✓ today
After:   ☑ Fix the parser crash  + 09:12   ✓ 19:42
```

- The companion never gets its own chip: it folds into its date's mark (adjacent
  single-span fast path; pair-linked reveal when fields are separated), so the caret
  always exposes both fields together and copy stays exact.
- Tasks query results (`dash.md`, `blocked.md`, `rotten.md`, `crowded.md`): the
  companion lives in `.task-description` DOM; the existing frame pass hides it via a
  carrier span and upgrades Tasks' own `.task-created`/`.task-done` spans — Tasks'
  click-to-edit and postpone handlers stay intact; short mode stays glyph-only.
- Midnight rollover reuses `refreshDateMarksForRollover` with a `data-time` attribute:
  `+ 19:15` becomes `+ yesterday` in place, no timers, no vault writes.
- Accessibility: the accessible name is the full sentence, not `+ 19:15`; inspection
  must work from keyboard and touch, not hover alone.
- Lead time ("27m after it was created") stays tooltip-only in v1 — it is wait time,
  not work time; Pomodoros remain the work-time source (cdx).
- `api.dateMarks` v1 stays frozen; time is an additive options extension.

### The note-stamp gate

Rules, in order (one shared helper, Rust + JS twins, shared vectors):

1. **Written with its task** (same capture draft or the `O` → note scaffold): no
   stamp, as today — one creation gesture has one result even across a minute
   boundary.
2. **The lead carries information** (explicit `YYYY-MM-DD:` backdate, or an
   agent-signed `· 🤖 host.agent` lead): keep it. Same-minute noise reduction never
   outranks provenance.
3. **No valid `created_at` on the owning task** (every legacy task): stamp — today's
   rule, zero regression. Never interpret a missing time as `00:00` or compare only
   the day.
4. **Otherwise**: suppress the automatic lead **iff** the gesture's minute equals the
   task's recorded absolute minute (full `YYYY-MM-DDTHH:MM` comparison, sampled at the
   defined write/commit point).

<div id="figure-note-stamp-gate">

```mermaid
---
title: "When does a note under a task get a minute stamp?"
accTitle: "Note stamp decision under the proposed rule"
accDescr: "Four questions decide whether Bob stamps a note filed under a task: written with the task, explicit backdate or agent signature, creation minute recorded, and same absolute minute."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 200
---
flowchart TD
  Q1{{"`**Written with its task?**`"}}
  Q2{{"`**Backdate or agent lead?**`"}}
  Q3{{"`**Creation minute known?**`"}}
  Q4{{"`**Same absolute minute?**`"}}
  BORN["`**No stamp**<br/>Born with the task`"]
  LEAD["`**Keep the lead**<br/>Provenance wins`"]
  LEGACY["`**Stamp**<br/>Today's rule`"]
  QUIET["`**No stamp**<br/>The task line says it`"]
  LATER["`**Stamp**<br/>A new minute`"]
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

_A note keeps its minute stamp only when the stamp adds information: a different
absolute minute from the task's recorded birth, an explicit backdate, or an agent's
signature. "Written with its task" means the same capture draft
(`planner.task_was_created`) or the same Obsidian creation scaffold; dashed paths are
the new behavior. Rendered under the PDF-mirroring config at 835 × 1006 px, fit 78.2%
(`@mermaid-js/mermaid-cli` 12.0.0)._

</div>

Ownership resolves through the anatomy classifier (notes under reqs belong to the
req's owning task; a `^prj` note's `## Notes` resolves to the `^prj` line). Moves,
tidies, splits, and merges never restamp history. The gate is byte-level, so it
survives the `^universal-create-prop` writer flip unchanged.

Bonus over today: a second same-minute capture onto a just-born task — and an
Obsidian note opened after `Esc` dropped the fragile `creationNote` flag (gem traced
how easily it drops) — now stays correctly plain.

### Sequencing

_Shippable phases, readers before writers._

1. **Phase 0 — prerequisites.** Fix `bob-cli-xy` (Split/promote field stripping, Rust
   + JS twins). Consolidate the scattered completion/cancelled writers into one
   pair-helper per language, byte-identical today.
2. **Phase 1 — contract + readers (bob-cli).** `task_instants` resolver + vectors;
   `tasks_suffix_start` extension; lints; additive JSON (capture, walks, plan,
   `((` closed-list tie-break by `closed_at`); native DQL datetime-typing parity fix.
   Docs: `docs/date-marks.md`, `docs/freshness.md` §3, `docs/capture.md` §Task-note
   stamps, `docs/reference/vault-format.md`.
3. **Phase 2 — display (bob-plugins).** Label/tooltip upgrade, companion fold +
   pair-linked reveal, Tasks-result carrier pass, rollover `data-time`, repair pills.
   Deploy to **every** host before Phase 3.
4. **Phase 3 — writers.** [The witness-rule table above](#writers-and-the-witness-rule);
   one clock per gesture; reopen strips; recurrence close-settle. Probably `feat!`.
   Bench capture lanes before/after; exact-SHA macOS CI if Mac Capture fixtures drift.
5. **Phase 4 — the note-stamp gate** (capture + open-line). Update the Note Bullet
   glossary entry and record the decision (*"task lines carry their birth and close
   minute in `created_at`/`closed_at` beside Tasks' dates; Bob writes a minute only
   when it witnesses it"*) via `/sase_memory_write`, linked from
   `task-log-entries-are-stamped-at-write`.
6. **Phase 5 — measured, optional.** After a week, count closes lacking `closed_at`
   (one saved `bob query`). Only if direct Tasks-click closes are common, route
   `#task` checkbox clicks through Bob's close path (the mail-close-guard interception
   precedent). Do not build this speculatively.

### Condensed acceptance criteria

- Capture at 19:15 writes `[created_at:: 2026-12-14T19:15] [created::2026-12-14]`
  left of any `priority`/`scheduled`/`id`; Tasks still parses every field; `dash.md`
  `sort by created` unchanged; a later freshness stamp lands left of both companions.
- Ctrl+Enter at 19:42 writes the `closed_at`/`completion` pair; reopen removes both;
  a project-cancel cascade shares one `closed_at`; restore clears it.
- Completing a recurring task leaves exactly one date-only `created` and no companions
  on the next occurrence; the closed original gains `closed_at`.
- Live Preview today shows `+ 19:15` / `✓ 19:42`; after midnight `+ yesterday`
  without reload; hover shows the exact minute; caret reveals both raw fields; legacy
  `+ today` unchanged; plugins-off shows plain readable fields.
- Note vectors: born-with-task unstamped; same-minute second gesture unstamped;
  19:16 stamped; legacy task stamped; yesterday-19:15 + today-19:15 stamped;
  backdated and agent-signed leads preserved.
- Editing `created` to another day turns the companion into a repair pill — never a
  silent lie; `bob task tidy` repairs orphans.
- `bob query` orders same-day tasks by `created_at` and computes
  `T.closed_at - T.created_at` as a duration after the typing fix.
- Capture latency within budgets (before/after numbers); no history rewritten; no
  version/CHANGELOG edits.

## Open questions with recommended defaults

1. **Key names?** → `created_at` / `closed_at` (unused in the vault; self-describing).
2. **One close key or two?** → One; the checkbox disambiguates. (Known trade-off: a
   raw `[-]`→`[x]` flip outside Bob keeps `closed_at` attached to the new close —
   acceptable; the date-agreement check plus tidy covers the rest.)
3. **Value shape?** → [Full local `YYYY-MM-DDTHH:MM`](#why-full-local-datetime-beats-time-only)
   (self-validating, Dataview-typed). Fallback if source weight grates: time-only
   `HH:MM` with documented caveats.
4. **Grace window for the note gate?** → None; strict minute plus the kept gesture
   exemption. gem's `0–1 min` grace is the documented one-line fallback.
5. **Recurring tasks?** → No `created_at` ever; `closed_at` on the closed occurrence
   via close-settle only.
6. **Keep imports?** → `created_at` from Keep's own instant (authoritative source).
7. **Retrospective gcal closes?** → Date-only in v1; event-end precision is a later
   bead that must first choose raw vs buffered end.
8. **Agent note in the task's birth minute?** → Keep the signed lead (provenance).
9. **Cancel time?** → Yes, via `closed_at` (blank-reason cancels otherwise lose their
   minute — verified).
10. **Coordination with `^universal-create-prop`?** → Don't block either bead; share
    one `created_instant` reader and the same value grammar. Decide the single
    minute-key spelling (recommend `created_at`) before *that* bead's writer phase.
11. **Lead-time display anywhere beyond tooltips?** → Not in v1; the bytes make any
    later Stats view a query away.
12. **Narrow `^task-props-use-time`?** → Yes: instants get times (done by this bead);
    day-bucket properties (`scheduled`, `fresh`, `unblocked`) never do.

## Scope and provenance

**Subject:** `~/bob/bob.md#^task-create-close-times` — *"Start automatically storing the
creation time for all tasks that are created!"* plus its three sub-requirements
(display the time on the create mark, gate note-bullet stamps on the creation minute,
store completion time too).

**This report** consolidates five independent swarm reports — `cdx`, `cld`, `grk`,
`mus`, `gem`, filed beside this report as `task_birth_close_minutes__<suffix>.md` — and
the lead researcher's own verification pass (decisions roster and four decision records
via audited memory reads; spot-checks of `src/native/task_cancel/line.rs`,
`src/native/freshness/placement.rs`, `src/native/capture/plan.rs`,
`src/native/dataview/value.rs`, `docs/date-marks.md`; bead `bob-cli-xy` via
`sase bead read`). Evidence base across the swarm: bob-cli `2f5437d2`, bob-plugins
`22e43ec8`, installed Obsidian Tasks 8.6.0 + Dataview 0.5.68 with the vault's own
settings, the live vault, upstream obsidian-tasks source, and prior research
`research:202612/universal_created_property/universal_created_property.md`.
Date: 2026-12-14.

- Swarm reports (this directory): `task_birth_close_minutes__cdx.md` (upstream regex
  experiment, RFC 3339 analysis, lifecycle/recurrence gates),
  `task_birth_close_minutes__cld.md` (installed-Tasks + scratch-vault placement
  verification, vault volume census, DQL typing gap, rollout phases),
  `task_birth_close_minutes__grk.md` (vault census, issue #3372, three figures —
  assets under `task_create_close_times__grk_assets/`),
  `task_birth_close_minutes__mus.md` (`extractField` mechanism, writer/reader census,
  `bob-cli-xy` sequencing), `task_birth_close_minutes__gem.md` (field-order
  statistics, Dataview integer coercion, surface-by-surface rendering mechanics,
  writer/bypass audit).
- Lead verification at bob-cli `2f5437d2`: `src/native/task_cancel/line.rs:58-64`
  (blank-reason cancels write no log), `src/native/freshness/placement.rs:30-55`
  (TASKS_KEYS, `Refusal::Recurring`), `src/native/capture/plan.rs:7059-7080`
  (`stamp_capture_note_block`, `task_was_created`), `src/native/dataview/value.rs:12`
  (`Value::DateTime(String)`), `docs/date-marks.md:267,502` (stamp rule, DN7); bead
  `bob-cli-xy` (READY). Audited memory reads: decisions roster;
  `decisions:task-log-entries-are-stamped-at-write`, `decisions:task-block-anatomy`,
  `decisions:ended-synced-meetings-are-born-done`,
  `decisions:past-day-sync-closes-bob-filed-meetings`.
- Figure rendered and reviewed under the PDF-mirroring config
  (`@mermaid-js/mermaid-cli` 12.0.0): 835 × 1006 px, fit 78.2%.
