# Ctrl+Enter should record a past Pomodoro

> **Research query:** Closing a task that has an open Task Link in today's
> daily note should prompt for a duration and time slot, on both Obsidian
> `Ctrl+Enter` and capture-panel `!`, reusing `x=` machinery. Is that a good
> idea? How should it be designed so it is intuitive, reliable, and beautiful?

**Bottom line.** Build it. Completing a today-planned task currently retires
the plan and records no minutes. The missing gesture is a one-card **Record**
prompt that compiles to a legal `x=` draft and submits it as one `bob capture`.
Enter accepts 5 minutes just now. That is one extra keystroke on the happy
path, and it is the same writer you already trust for past work.

## Is this a good idea

**Yes.** The task is the right product instinct, pointed at a real hole.

On 2026-12-16 the task itself sits here:

```markdown
- [ ] () — BUILD
	- [[bob#^ctrl-shift-p-to-space]]
	- [[bob#^ctrl-enter-creates-past-poms]]
```

`Ctrl+Enter` or capture `!` on that row would mark the task Done and, after
reconcile, drop an emptied untimed BUILD placeholder. Zero minutes would land
in the ledger. That is the opposite of how this day actually looks: nine of
the day's closed sessions are 5 or 10 minutes, and the rest are named bursts
with Task Links. Forgetting to start the timer, then finishing the task from
its home note, is the normal failure. `x=` already exists to repair it. The
habit at the moment of finishing is `Ctrl+Enter` / `!`, not `x=build1=!2`.

The 2026-11 research that landed `x=` already named this: forgetting to start
the timer is the normal way timeboxing fails, and `=N-M x` is the wrong
repair. This task is the editor-facing half of that design. The grammar is
done. The close keys still skip it.

**I would not take a different product approach.** Teaching `x=` harder, or
silently recording 5 minutes with no prompt, both lose. The first keeps the
hole. The second writes the wrong window on a day with six annotated gaps.

**I would take a tighter implementation approach than the task text.** The
paragraph under `^ctrl-enter-creates-past-poms` is directionally right and
under-specified in the places that make a close gesture dangerous. The
adjustments below are the design. They do not change the goal.

## Critique of the plan

The plan is four bullets. Each one is true, and each one hides a trap.

1. **"Iff that task corresponds with an open task link in today's daily
   file."** Today, per `decisions:today-is-read-from-the-ledger`, is dedicated
   Task Links under today's *open* Pomodoros. That set includes the running
   session. `x=` refuses to overlap a running session, and a running session
   already has a clock. Prompting for a past duration on a running-session
   link would either no-op into a refusal or double-count. The predicate has
   to be narrower: an open link under an *untimed placeholder*.

2. **"Prompt for a duration and pomodoro time slot" in Obsidian, "prompt for
   a duration" in the capture panel.** Slot is not optional on the Mac. This
   day's Gaps section already has six pins. A duration without a slot dumps
   5 minutes onto `T = ceil5(now)`, which may sit an hour after the last
   closed row. Both surfaces need the same card. The Mac already has a
   `Record past work` preview and a `pomodoro_past_segment` picker; a second
   duration-only prompt would be a worse version of those.

3. **"Use the same underlying machinery as `x=`."** That has to mean the
   *writer*, not a JS twin that emits similar bytes. Today's Obsidian
   `Ctrl+Enter` completes through Tasks' `set-status-symbol-to-x`, then
   `finalizeClosedTasks` (recovery, requirement card, successor picker),
   while capture `!` already goes through bob and strikes Task Links in the
   same batch. `x=` is a third path: it records a window, applies close
   selection, and already runs successor offers. The only reliable
   composition is: the card builds an `x=` draft, one `bob capture` writes
   it, clients consume the JSON. A cycler complete plus a later `x=` is two
   writes, a race with reconcile, and a way to attach the minutes to the
   wrong placeholder.

4. **"Few key presses" and "good defaults (e.g. 1 for 5 minutes)."** Agree,
   and this conflicts with two existing defaults. Bare `x=` is 25 minutes (5
   blocks). Suffix `~` starts at the last closed end, which on this day is
   13:55, not "just now." The card must emit an *explicit* count of `1` and
   *no* segment suffix for the happy path, so the token is `x=build1=!2`,
   not `x=` or `x=build~`.

`Ctrl+Enter` is already a crowded chord. Bank rows, gap rows, PRE/POST,
Mail Close Card, requirement close, successor offers, decay rolls, and
pomodoro-headline close all own it. A second sequential prompt on top of
Mail + successors would feel like a wizard. The Record card has to be one
surface, skippable, and off the path for every owner that is not this hole.

Capture `!` is a whole-item complete. `!sase:id=x` is already a teaching
error (`!` takes no `=` suffix; use `x!N` to complete the running session's
link). The card therefore *replaces* `!note:id` with an `x=` item. It does
not grow a suffix onto `!`.

## Requirement adjustments

Each item changes or tightens what the task asked for. Everything else is
kept: the prompt, both surfaces, `x=` as the writer, few keys, default 5
minutes.

### A1 Prompt only untimed-placeholder links

**Eligible:** a completable, non-recurring `#task` whose dedicated Task Link
sits under an open *untimed* `()` placeholder in today's `## Pomodoros`.

**Ineligible, keep today's complete:** running or already-timed sessions;
no today link; PRE/POST; bank rows; gap rows; pomodoro headlines;
requirement lines; bulk `!` drafts with two or more complete items;
recurring tasks.

Running-session links already track time. Completing them should keep
striking the link under the live row, which is what `!sase:fix-flaky`
already documents for a running CAPTURE session. Recording a past window
on top of that is a different gesture (`x x=…`).

### A2 Same card on both surfaces, duration and slot together

Obsidian `Ctrl+Enter` and capture-panel `!` open the same Record card.
The capture-panel bullet that mentioned only duration is too small. Slot
selection reuses bob's `pomodoro_past_segment` rows (tail, `~n`, head,
whole-gap `~HHMM`).

### A3 Default duration is 1 block, always explicit in the token

The card opens with `1` / `5m` focused. It never emits a count-less `x=`,
because that is 25 minutes. Digits `1`–`9` set 5–45 minutes. `0` means
skip recording (A5). This matches the day's actual 5-minute bursts.

### A4 Default slot is "just now", not the tail

No segment suffix: the window packs to `T = ceil5(now)`, which is what
unpinned `x=1` already does. Suffix `~` starts where the last closed
Pomodoro ended and can place the 5 minutes at 13:55 when you finished at
16:00. The slot list still offers the tail, numbered segments, and gap
fills for the cases where "just now" is the wrong story.

bob, not the client, chooses the default. If packing to `T` would overlap
a running session or closed history, bob returns the next legal slot
(usually the open tail or a whole-gap pin) or marks the row ineligible.

### A5 Esc and 0 skip recording and still complete

Recording is additive. The original chord meant Done. `Esc` / `q` /
`Ctrl+[` / `0` complete the task through today's `!` / cycler path and
write no `x=` window. They do not abort the close. Gmail confirmation
still runs first and can still keep the task (`decisions` for the Mail
Close Card: only `y` confirms).

### A6 One card, then one write

No duration prompt followed by a slot prompt. No Record card after the
task is already Done. Mail Close Card, when it applies, still runs first.
Requirement close and successor offers run *after* the `x=` write, from
the capture JSON, the way Mac Capture already handles `task_complete`
and `pomodoro_close` offers (`decisions:unblocked-tasks-are-offered`).

### A7 The write is one `x=` capture

The card compiles a draft bob already executes:

```text
x=<name><blocks><slot>=!<index>
```

On this morning's ledger, completing `^ctrl-enter-creates-past-poms` as
BUILD's second link, 5 minutes just now, is:

```text
x=build1=!2
```

A gap fill at 11:30 would be `x=build1~1130=!2`. Sibling
`^ctrl-shift-p-to-space` carries to a BUILD continuation, which is
existing `x=` placeholder reuse
(`decisions:named-clock-pins-record-their-placeholder`,
`decisions:open-pomodoro-names-follow-task-links`).

Never unnamed `x=1=!2`. Unnamed `x=` takes the first untimed placeholder.
Today that is FIX, not BUILD.

Never an all-link tail `@bob:ctrl-enter-creates-past-poms` for a task
already in the lineup. That appends a second link. Use the lineup index
bob reports.

### A8 This gesture witnesses `[closed_at::]` at now

`docs/capture.md` currently says an `x=` complete writes the date alone,
never `[closed_at::]`, because "the recorded close ends the session, not
the task." That is wrong for this gesture. The session span is in the
past; the person marked the task done *now*. Capture `!` and Obsidian
`Ctrl+Enter` already witness the minute
(`decisions:task-lines-carry-their-birth-and-close-minutes`). The `x=`
complete used here must write `[closed_at:: <gesture clock>]` beside
`[completion:: today]`. Prefer making that true for every `x=` complete,
not a special flag: completing a task is always a now-event.

### A9 Recurring tasks skip the card

Capture `!` already refuses recurring lines so Obsidian Tasks can spawn
the next occurrence. Keep that split. A today-linked recurring row uses
the existing Tasks complete. Recording its minutes is a later task.

### A10 No Work Log field in v1

The task did not ask for a log. A third field costs the "few keys" goal.
People who want a log already type `x=build1=!2 wired the lexer`. The
card can grow a quiet log line later without changing the token.

### A11 No gap-note prompt after this write

A late `x` close currently offers a Gap Note for the tail it left. This
gesture *is* placing time. Asking to annotate the leftover gap in the
same breath is a second card and the wrong question. Skip
`offerForLine` when the write was `pomodoro_past`.

### A12 Clients never compute windows

`decisions:mac-capture-is-a-thin-client` and
`decisions:capture-keystrokes-have-latency-budgets` apply. bob returns
the recommended draft, the slot list, the live range, and whether `!`
repair is needed. The card renders that and submits the string. Growing
`capture-complete` additively is the protocol; do not add a subcommand
under `bob capture` (`cli_rules.md`).

## Figures

**Reader question:** When does `Ctrl+Enter` record a past Pomodoro?

**Caption:** The Record card opens only for a non-recurring task whose
open today link sits under an untimed placeholder. Gmail confirmation
still runs first. Running sessions and every other `Ctrl+Enter` owner
keep the existing complete.

![When does Ctrl+Enter record a past Pomodoro?](eligibility.png)

Rendered size: 637 × 1086 px; fit scale: 82.2%. Mermaid CLI 12.0.0.

**Reader question:** How does the Record card write?

**Caption:** The card asks bob for a legal `x=` draft, the person
confirms duration and slot, and one `bob capture` records the
placeholder and completes the task.

![How does the Record card write?](write-path.png)

Rendered size: 313 × 542 px; fit scale: 100%. Mermaid CLI 12.0.0.

## Recommended solution

### The Record card

One card, shared visual language with Mac Capture's existing `Record past
work` preview and the Close card. Obsidian gets the same contract through
navigation-hotkeys, the way Mail Close Card, the requirement card, and
successor offers already share a picker.

```text
╭──────────────────────────────────────────────────────────╮
│  Record  ·  BUILD                                        │
│  Closing tasks with task links should create past poms   │
│                                                          │
│            1                                             │
│           5m                                             │
│           just now · 1555–1600                           │
│                                                          │
│  ▓ PLAN ▓ FIX ░ gap ▓ BUILD ░············▌ now           │
│                                                          │
│  1  just now · 1555–1600                                 │
│  2  tail since FIX · 1355–…                              │
│  3  ~1130 gap 1100–1120 · whole 20m                      │
│                                                          │
│  completes this task · carries ctrl-shift-p-to-space     │
│                                                          │
│  ↵ record   0 skip time   - pick slot                    │
╰──────────────────────────────────────────────────────────╯
```

Beauty rules:

- The duration is the hero, a single digit over `5m`, not a form field.
- The host Pomodoro name wears its theme hue
  (`decisions:theme-hue-is-config-pin-exempt-area-hash`).
- The mini ribbon is the idle-agenda day ribbon
  (`decisions:idle-capture-shows-day-ribbon`,
  `decisions:start-now-shows-the-gap-it-brackets`) with the proposed
  span as the one filled bead. The person sees where 5 minutes will
  land before they confirm.
- Slot rows are bob's `pomodoro_past_segment` labels, newest-first,
  with whole-gap clock pins after their legacy row
  (`decisions:gap-fill-tokens-pin-the-clock`).
- Sibling carry is one quiet line, never a second question.
- Repair `!` is not a checkbox. If the chosen window needs it, bob
  puts `!` in the draft and the card shows one amber "trims FIX
  0840–0845 → 0840–0840" line, the same warning `x=` already prints.

### Keys

| Key | Action |
| --- | --- |
| `Enter` | Submit the recommended draft (default: 1 block, just now) |
| `1`–`9` | Set duration in 5-minute blocks; stay on the card |
| `1`–`9` then `Enter` | Record that many blocks in the selected slot |
| `0` | Skip recording; complete through `!` / cycler |
| `Tab` / `-` / `j` `k` | Slot list (same rows as the `x=` segment picker) |
| `Esc` `q` `Ctrl+[` | Skip recording; still complete |
| `!` on a slot that needs repair | Accept bob's `!` in the draft; do not type repair by hand |

Happy path: `Ctrl+Enter`, `Enter`. Two chords. Duration 5 minutes, just
now, named placeholder, correct index.

The 15-minute path: `Ctrl+Enter`, `3`, `Enter`.

A gap fill: `Ctrl+Enter`, `-`, digit or `j` to the gap row, `Enter`.

### Protocol

Grow `capture-complete` `task_complete` candidates additively with a
`past_record` object. Older bob omits it; clients skip the card. Sketch:

```json
"past_record": {
  "eligible": true,
  "host_name": "BUILD",
  "host_line": 71,
  "index": 2,
  "lineup": 2,
  "carry": ["ctrl-shift-p-to-space"],
  "default_blocks": 1,
  "default_draft": "x=build1=!2",
  "default_range": "1555-1600",
  "default_minutes": 5,
  "slots": []
}
```

`slots` is the existing `pomodoro_past_segment` payload. The recommended
`default_draft` is the source of truth. Clients do not concatenate name,
count, and suffix themselves.

Obsidian `Ctrl+Enter` on an eligible row fetches this object (one bob
spawn; reuse the Mac's warm `capture-pomodoros --tasks` facts if they
are already in memory, but eligibility still comes from bob). Ineligible
rows stay on the current cycler path with no extra spawn on the hot
path once the candidate cache says `eligible: false`.

On confirm, both surfaces run:

```bash
bob capture --format json -- 'x=build1=!2'
```

On skip (`0` / `Esc`), both surfaces run today's complete (`!note:id` or
the cycler's Tasks command).

After a confirmed `x=` write, Obsidian must **not** also call
`finalizeClosedTasks` for the same identities. Capture already recovers
dependents and reports successor offers. Present those offers with the
existing picker. Continue the `]s` walk from nav
(`decisions:answering-advances-the-walk`,
`decisions:ctrl-enter-leaves-pre`,
`decisions:successor-jump-parks-the-walk`).

### What stays byte-identical

- Completing a task with no today link.
- Completing a task under a running or timed Pomodoro.
- `x=` typed by hand, including stacks, clock pins, and `!` repair.
- Mail Close Card, requirement close, successor offers, PRE/POST,
  bank filing, gap-row claims.
- Capture grammar: no new sigil. The card is a compiler in front of
  `x=`.

### What changes

- Eligible `Ctrl+Enter` / `!` opens the Record card before the write.
- Confirmed eligible closes become `pomodoro_past` writes that also
  complete the task.
- `x=` completes used here (preferably all `x=` completes) write
  `[closed_at::]` at the gesture clock.
- Emptied untimed placeholders with a recorded span stay in the ledger
  (`decisions:consumption-keeps-notes-and-recorded-time` already keeps
  closed rows that have `[t::]` / `[off::]`).

## Alternatives considered

| Alternative | Verdict |
| --- | --- |
| Status quo (`Ctrl+Enter` / `!` retire the plan, no minutes) | Rejected: today's BUILD placeholder is the counterexample |
| Teach `x=` harder; leave the keys alone | Rejected: the habit at finish is Done, not a past-record token |
| Silent 5 minutes just now, no card | Rejected: six gaps on this day; silent placement lies |
| Two prompts (duration, then slot) | Rejected: wizard; fights "few keys" |
| Duration-only on the Mac, slot only in Obsidian | Rejected: the Mac already has the better slot picker |
| Cycler completes, then a second `x=` | Rejected: two writes, reconcile race, wrong-placeholder risk |
| Rewrite `!` into `x=` in the draft and rely on live preview | Beautiful on the Mac, no Obsidian equivalent; the card is the shared surface, and it can still insert the token into an open capture draft |
| Prompt on every open today link, including running sessions | Rejected: time is already tracked; `x=` overlap refuses |
| Default 25 minutes (bare `x=`) | Rejected: this day's sessions are mostly 5–15 minutes; 25 is the grammar default, not the close-key default |
| Default slot `~` (tail) | Rejected: tail starts at last close, not at now |
| Unnamed `x=1=!n` | Rejected: unnamed `x=` binds the first placeholder |
| New `bob pomodoro record` or `bob capture record` | Rejected: `cli_rules.md` forbids subcommands under `bob capture`; capture is where this work already lives |
| Let `!note:id` grow an `=x` suffix | Rejected: already a teaching error; `!` is whole-item complete |

The strongest rival is the Mac-only rewrite: picking a today-untimed
task in the Complete picker inserts `x=build1=!2` into the draft, the
existing Past card and segment picker take over, and Return captures.
Keep that as the Mac's *internal* implementation of the Record card if
it is cheaper — the person still sees one card with duration and slot,
not a raw token. Obsidian still needs the card, because there is no
draft.

## Implementation sketch

1. **bob-cli, eligibility and draft.** Additive `past_record` on
   `task_complete` candidates. Shared vectors: this morning's BUILD
   lineup; a running-session link; no today link; recurring; two
   placeholders of the same name; overlap with a running row; a default
   that must move from just-now to a gap pin. Pin `x=build1=!2` against
   a dry-run of the same token typed by hand (byte-identical plan).
2. **bob-cli, `closed_at` on `x=` complete.** Witness the gesture
   minute. Vectors against capture `!` for the same task without a
   today link, so the two completes agree on the task line and disagree
   only on the ledger window.
3. **Mac Capture.** On submit of a single-item `!` whose candidate has
   `past_record.eligible`, open the Record card. Confirm rewrites the
   draft to `default_draft` (or the edited count/slot) and captures.
   Skip submits the original `!note:id`. Respect the 100 ms picker-open
   budget: the candidate was already fetched for the Complete picker.
4. **bob-plugins.** On eligible `Ctrl+Enter` (task line or dedicated
   Task Link), after Mail Close Card, before Tasks. Confirm spawns
   `bob capture`. Skip keeps `toggleActiveCheckboxOpenDoneAndPropagate`.
   Consume successor JSON; do not double-finalize. Walk continue
   unchanged. Recurring, PRE/POST, bank, and gap claims stay in front.
5. **Docs and a decision.** `docs/capture.md` (Ctrl+Enter column for
   `x=` is currently `—`; this fills it), Mac capture-panel / previews,
   task-status-cycler plugin reference. One new decision: *Eligible
   Done of an untimed today link records through `x=`.* Cite this
   report. Read `docs.md` before those edits.

Do not ship the Obsidian half as a JS `x=` planner. If macOS CI is the
gate for the Swift card, land bob-cli and the plugin against the JSON
contract first; the Mac decodes additively.

## Tests to pin first

- **Today's BUILD case:** `x=build1=!2` records BUILD, completes
  `^ctrl-enter-creates-past-poms`, carries `^ctrl-shift-p-to-space`,
  writes `[closed_at::]` at `BOB_NOW`.
- **Golden identity:** the card's `default_draft` dry-run equals typing
  that token.
- **Ineligible:** running session, timed closed row, no link, recurring,
  PRE chore, bulk `!`.
- **Skip:** `0` / `Esc` equals today's `!` / cycler complete, no new
  `## Pomodoros` span.
- **Default legality:** with WORK running 09:00–09:25, just-now 5
  minutes that would overlap refuses inside bob; the card's default is
  the adjacent legal slot or `eligible: false`.
- **Named vs unnamed:** FIX is the first placeholder, BUILD is the
  host; the draft still names BUILD.
- **Repair:** a just-now window that trims a closed edge includes `!`
  in `default_draft` and the amber trim line; an unneeded `!` is not
  offered.
- **Walk:** a landed `]s` eligible close still advances once; a pinned
  successor still parks.
- **Mail:** a Gmail today-untimed task asks `y` first; any other key
  writes nothing.

## Open questions for you

1. **Skip vs abort on Esc.** I recommend skip-and-still-complete,
   because the chord already meant Done. Abort-the-close would be
   safer against fat-fingers and would *change* today's Ctrl+Enter.
2. **General `closed_at` on every `x=` complete,** or only this
   gesture. I recommend every `x=` complete. Completing a task is a
   now-event even when the session ended at 09:10.
3. **Mac internal rewrite vs a dedicated modal.** Same card either
   way. A rewrite that leaves `x=build1=!2` in the editor is nicer for
   people who then want a Work Log bullet; a modal is nicer in
   Obsidian. Both can emit the same token.
4. **Digit-then-auto-submit.** `3` then a 150 ms pause could submit
   without `Enter`. I would not. The Close card and Mail Close Card
   both wait for an explicit confirm, and a pause-submit races with
   wanting `3` then a slot change.

## Governing decisions

- `decisions:today-is-read-from-the-ledger`
- `decisions:mac-capture-is-a-thin-client`
- `decisions:capture-keystrokes-have-latency-budgets`
- `decisions:open-pomodoro-names-follow-task-links`
- `decisions:named-clock-pins-record-their-placeholder`
- `decisions:gap-fill-tokens-pin-the-clock`
- `decisions:consumption-keeps-notes-and-recorded-time`
- `decisions:close-selections-list-explicitly`
- `decisions:unblocked-tasks-are-offered`
- `decisions:answering-advances-the-walk`
- `decisions:ctrl-enter-leaves-pre`
- `decisions:successor-jump-parks-the-walk`
- `decisions:task-lines-carry-their-birth-and-close-minutes`
- `decisions:idle-capture-shows-day-ribbon`
- `decisions:start-now-shows-the-gap-it-brackets`

## Sources and method

Independent design report, 2026-12-16, researcher `grk`.

Vault task `[[bob#^ctrl-enter-creates-past-poms]]`; today's daily note
`2026/20261216.md` (untimed BUILD lineup, 5-minute closed sessions, six
gap pins). bob-cli `docs/capture.md` (`x=`, `!` task complete, Past
card, `pomodoro_past_segment`). bob-plugins Task Status Cycler
`toggleActiveCheckboxOpenDoneAndPropagate` and `completeActivePomodoroTask`.
Bob Mac Capture Complete picker, Past card, and `TaskCompleteToday`.
Prior accepted design `research:202611/recording_past_pomodoros` for the
`x=` writer this card must call, not for this close-key UX. CLI rules
and `docs.md` for the protocol and documentation route.

No product code was changed.
