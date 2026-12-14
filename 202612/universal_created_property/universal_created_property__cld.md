---
title: "One creation property for notes and tasks: use `created`, not `create`"
researcher: cld
date: 2026-12-14
task: "^universal-create-prop (bob.md)"
links:
  - "^note-bullet-datetimes (bob.md)"
  - "^datetime-shorthands (bob.md)"
  - "^revert-datetime-notes (bob.md)"
  - "decisions:task-block-anatomy"
  - "decisions:task-log-entries-are-stamped-at-write"
  - "decisions:notebook-routes-write-notes"
  - "bead:bob-cli-xy"
---

# One creation property for notes and tasks: use `created`, not `create`

## Bottom line

The idea is good, and this is the cheapest week to do it. I would change three
things about it.

1. **The property is `created`.** Tasks already use it, and so do notebook notes.
   A new `create` key would add a fourth spelling, one letter away from the
   existing one.
2. **Notes get a datetime; tasks keep a date.** A note ends with
   `[created::2026-12-14T08:28]`. A task keeps `[created::2026-12-14]`. The Tasks
   plugin cannot read a time there, and putting one in stops recurring tasks from
   recurring. I ran the installed plugin to confirm this.
3. **The `Ctrl+Shift+T` prompt becomes its own task.** It is a good idea, but it
   shares almost no code with this one.

Yesterday's italic lead on task notes (`*2026-12-13 17:05* — `) goes away. Only two
notes in the vault have one, so migrating is a two-line edit. Logs and record notes
keep their leads.

## What exists today

Creation time is stored in two ways, and note bullets alone use both.

| Line | Stored form | Precision | Can Dataview query it? |
| --- | --- | --- | --- |
| Task | `[created::2026-12-14]` | day | yes |
| Notebook note, plain captured bullet | `[created::2026-12-14]` | day | yes |
| Note added to an existing task (since Dec 13) | `*2026-12-14 08:28* — text` | minute | no |
| Record note in a dated album | `*2026-12-14 08:28* — text` | minute | no |

So the mismatch you noticed is also a mismatch between two kinds of note.

Counts from the live vault on 2026-12-14:

| Measure | Count |
| --- | --- |
| Task lines with a `created` date (including `done/` and conflict copies) | 5,829 |
| Live plain bullets that already carry `[created::DATE]` | 183, in 42 notes |
| Task notes with yesterday's minute lead | **2** (`bob.md` lines 67 and 77) |
| Record notes with a minute lead (excluding generated tracks) | 485 |
| …of those, backdated to `00:00` | 188 (39%) |

## The constraint that decides the design

### Tasks reads only a date

I loaded the vault's installed Tasks 8.6.0 bundle with your real settings, then
parsed and completed each candidate line.

| Line shape | What Tasks does |
| --- | --- |
| `[created::DATE]` (today) | Everything works |
| Datetime in `created`, normal task | Loses the created date |
| Datetime in `created`, after `priority` and `scheduled` | Loses those fields too |
| Datetime in `created`, after `repeat` | **Recurrence stops: completing the task creates no next one** |
| Datetime in `created`, moved left of every Tasks field | The next occurrence copies the old datetime *and* gains a second `created` |
| Same, with Tasks' own created-date setting turned off | No duplicate, but the next occurrence still has the old datetime |
| Date in `created`, time in a separate field to its left | Works, but a recurring task's next occurrence pairs the new date with the old time |

Tasks reads fields from the end of the line and stops at the first one it does not
recognize. That makes the recurrence failure real here: 23 of your 24 open recurring
tasks have `repeat` to the left of `created`.

Upstream is unlikely to loosen this soon. A request for configurable date formats was
closed as "not planned" in June 2026 [1]. The Tasks documentation shows only
`YYYY-MM-DD` values [2].

### Dataview needs the `T`

I ran the installed Dataview 0.5.68 value parser the same way.

| Value | Dataview type |
| --- | --- |
| `2026-12-13` | date |
| `2026-12-13T16:39` | date and time |
| `2026-12-13 16:39` | plain text |
| `2026-12-13T16:39-05:00` | plain text |

So the note form is `YYYY-MM-DDTHH:MM`: local time, no seconds, no offset. This
matches Dataview's documented ISO 8601 rule [3].

## Is this a good idea?

Yes, for four reasons.

- **One answer to "when was this written?"** You kept note stamps because agents can
  see which notes are most recent. Today an agent must know two syntaxes to do that.
- **The words come first.** The lead puts 21 characters of date before every note. At
  the end of the line, the date reads as metadata, as it already does on tasks.
- **`created` can stop being wrong.** A task note typed as
  `2026-12-01: Talked to Bob` is stamped `*2026-12-01 00:00*`. That is when it
  happened, not when it was created. One field cannot hold both facts.
- **It will never be cheaper.** Two notes need migrating today.

What I would push back on:

- **"All note bullets" is too broad.** In a log or a record note, the date is the
  subject. You scan down it, and 39% of record stamps are deliberate backdates.
  Turning those into `created` would make them false.
- **"Creation datetime" on tasks costs more than it returns.** Stats, briefs,
  freshness, and the walk all work in days. The one gain I found is finer ordering of
  same-day tasks in the walk.
- **You are replacing something that shipped yesterday.** The stamp code stays useful
  for records and logs, but the task-note writers and their tests change again.

## Options compared

| Option | Same property? | Safe with Tasks? | Verdict |
| --- | --- | --- | --- |
| **A. `created` everywhere; datetime on notes, date on tasks** | Yes | Yes | **Recommended** |
| B. New `create` datetime on both | Yes | Tasks loses created dates, and keeps adding its own `created` to recurrences | Reject |
| C. `created` datetime on both | Yes | No: stops recurrence | Reject |
| D. Option A, plus a separate time field on tasks | Nearly | Yes, with a rule for recurring tasks | Possible later |
| E. Keep the lead; teach one reader both forms | No | Yes | Fallback if you like the lead |
| F. Replace Tasks with a fork that supports times | Yes | A different plugin | Reject: Bob mirrors Tasks' rules in Rust and in its marks |

## Recommended design

### The rule

> **In a log, the time is the headline. On a note or a task, it is metadata.**
> Headlines lead the line. Metadata trails it, in `created`.

| Line | Stored form |
| --- | --- |
| Task | `[created::YYYY-MM-DD]`, unchanged |
| Note added to an existing task | `[created::YYYY-MM-DDTHH:MM]` at the end, before any `^id` |
| New notebook note or plain captured bullet | Same datetime form |
| Note written by an agent | `[by::HOST.NAME]` just before `created` |
| Log row, record note | Italic lead, unchanged |
| Requirement, nested bullet, Gmail wire, note written along with its task | No stamp, unchanged |

Nothing in the vault uses a `by` field yet, so the name is free.

### What it looks like

Stored:

```markdown
- [/] #task Zettel Albums [created::2026-12-13] ^zettel-albums
	- Should anchor and fold be their own fields? [created::2026-12-13T17:05]
	- Checked the schema; both fit. [by::athena.foo] [created::2026-12-14T08:28]
```

Shown in Obsidian on Dec 14:

```text
[/] Zettel Albums                                      + yesterday
 •  Should anchor and fold be their own fields?        + yesterday
 •  Checked the schema; both fit.          🤖 athena.foo  + 08:28
```

(The marks follow the text inline. They are spaced out here only for reading.)

- It reuses the quiet `+` mark that tasks already have. No new glyph or color.
- It keeps yesterday's shorthand rule: **today shows the time; any other day shows
  the day.**
- Hovering shows `Created Sun, Dec 13 at 17:05 · yesterday`. The verb is now safe,
  because the value is always the real creation time.
- Moving the cursor onto the mark shows the stored field, as it does on tasks.
- A datetime on a `#task` line keeps the orange repair pill it gets today, because
  Tasks truly cannot read it.

### Behavior that makes it reliable

- **One reader.** Add a single function that returns the date, the optional time, and
  the optional author. It accepts the field first, then the old italic lead, and
  otherwise says "unknown". About 14 Rust files now handle `[created` text on their
  own. Build it on the existing `task_fields` module.
- **No guessing.** A note with no stamp is unknown, not "as old as its task". It may
  simply predate stamping.
- **Stamp when the note is finished,** as `Ctrl+Shift+O` does now. Adding to the end
  of the line also means the cursor no longer has to be shifted.
- **Typed dates stay as typed.** `2026-12-01: Talked to Bob` keeps its words and gains
  a true `created`. To backdate creation on purpose, type the field yourself.
- **Conversions stay clean:**

| Change | What happens to `created` |
| --- | --- |
| Note split out into a task | Field removed from the title; the task gets today's date, as now |
| Note promoted in place (`Ctrl+Shift+]`) | Cut back to the date |
| Note to requirement and back (`Ctrl+]`) | Kept, so toggling twice restores the line |
| Move, merge, tidy | Unchanged |

The requirement row needs one wording change. The contract says a requirement never
has `created`; it should say Bob never *adds* one and ignores one that is there.

### A bug to fix first

Task Split already mishandles this field. Splitting
`- Ping Alice [created::2026-12-01]` today plans the ID `ping-alice-created`, the
alias `Ping Alice created::2026-12-01`, and a task with two `created` fields. Tasks
then reads the older date. I filed this as `bob-cli-xy`. It must land before notes
start carrying the field.

In-place promotion has a matching gap: it would copy a datetime straight onto the
task line.

### Known cost: typing at the end of a note

With a trailing field, Vim's `A` puts the cursor after the date. On a note this is
harmless, because the field still works mid-line. On a task the same habit already
hides fields from Tasks. A smarter `A` that lands before the trailing fields would fix
both, and deserves its own task.

## The `Ctrl+Shift+T` prompt

I like it, with one caution: most of it exists. `Ctrl+]` already toggles a note and a
requirement, and `Ctrl+Shift+]` already toggles a task and a bullet. What is missing
is one place that shows the choices.

Make `Ctrl+Shift+T` open a small **Turn into…** sheet:

```text
 Turn into…                       Ping Alice about the cutover
 ▸ T  ◯ Task          splits out, leaves a link here
   R  ◇ Requirement   of Upgrade Postgres               Ctrl+]

 Enter, or Ctrl+Shift+T again, picks Task · Esc closes
```

- **On a note:** Task or Requirement. **On a requirement:** Task or Note.
- **The old habit survives.** Pressing the chord twice does what one press does now.
- **Blocked choices stay visible,** dimmed, with the reason. An example is a
  requirement that has nested requirements and so cannot become a note.
- **Counts, visual selections, and task lines** keep their current behavior.
- `q` and `Ctrl+[` close it, per `decisions:q-and-ctrl-bracket-mirror-esc`.

Your note can also be read as "on a note, skip the prompt and make it a requirement".
I would not do that. It would leave no chord for splitting a note, and `Ctrl+]`
already does it in one press.

## Changes to your requirements

| You asked for | I recommend | Why |
| --- | --- | --- |
| A property named `create` | `created` | Already on tasks and on 183 live bullets |
| A datetime on tasks | Date only | Tasks cannot read a time, and recurrence breaks |
| All note bullets | Not log rows or record notes | Their date is the subject, and is often backdated |
| (not mentioned) | Agent names move to `[by::]` | The name lived inside the lead that is going away |
| (not mentioned) | Typed dates on task notes stay as prose | `created` should never be backdated by accident |
| `Ctrl+Shift+T` prompt as part of this task | A separate linked task | Different code, and it should not hold this up |

## Rollout

Readers ship to every machine before any writer changes. Otherwise a machine with old
plugins shows raw datetime pills.

1. **Contract and reader (bob-cli).** Fix `bob-cli-xy`. Add the shared reader and test
   vectors. Update the contract docs. Make Split and promotion handle the new form.
2. **Display (bob-plugins).** Teach the `created` mark about times and `by`. Port the
   reader and the Split and promotion fixes. Deploy to all machines.
3. **Writers (both repos).** Switch capture, notebook notes, and `Ctrl+Shift+O`. Edit
   the two existing notes. Record a decision named something like
   `created-is-the-one-creation-key`, and update the Note Bullet glossary entry.

The Turn into… sheet can follow at any time after that.

Nothing else is backfilled. Bob Mac Capture should need no code, because it shows the
bytes Bob returns; I did not test it.

**Done means:**

- `bob capture 'Ping Alice @foo+bar'` at 15:02 writes
  `- Ping Alice [created::2026-12-13T15:02]`.
- Splitting that note gives the ID `ping-alice` and exactly one `created` date.
- Promoting it in place gives a task whose created date Tasks can read.
- Completing a recurring task still creates the next one.
- One query lists notes by creation time. Test `bob query` here specifically: my one
  attempt with the native engine returned an empty table, and I did not find out why.
- Record notes and all logs are byte-for-byte unchanged.
- Capture stays inside its latency budgets, with bench numbers before and after.

## Decisions for you

1. **Are dates enough on tasks?** I recommend yes. If you want `+ 16:39` on today's
   tasks, option D is the safe way: a separate time field to the left of `created`,
   never written or read on recurring tasks. The catch is a second field on every new
   task.
2. **Should task notes lose the leading date?** I recommend yes. If you like scanning
   dates down the left edge, choose option E instead: keep the lead and share only the
   reader.

## Confidence and limits

- **High:** the Tasks and Dataview results. They come from the exact installed
  bundles, but with Obsidian's own API stubbed out. I did not test in a running
  Obsidian.
- **High:** the Split bug for a note under a task, reproduced with
  `bob 0.9.0+17.gf3f35b3` in a throwaway vault.
- **Medium:** that a trailing mark looks better than a lead. I have no rendered mockup.
  Check it on a long, wrapped note and on an image note before phase 3.
- **Counts** are from one scan on 2026-12-14 and will drift.

## Sources

Local evidence:

- Vault: `bob.md` (`^universal-create-prop` and its linked tasks), and the installed
  Tasks and Dataview plugins with their settings.
- bob-cli `f3f35b3e`: `docs/date-marks.md` (Stamps, vector DN7), `docs/capture.md`
  (Task-note stamps), `docs/task-split.md`, `docs/task-requirements.md`,
  `docs/notebooks.md`, `docs/records.md`, `docs/freshness.md`,
  `src/native/note_stamp.rs`, `src/native/task_split/plan.rs`.
- bob-plugins `d61306de`: `030-task-toggles.js`, `136-date-marks.js`,
  `199b-open-line-plan.js`, `257-task-split-apply.js`, `653-plugin-task-split.js`,
  `docs/task-status-cycler.md`.
- `plan:202612/note_bullet_datetimes.md`, which introduced the lead on task notes.

Web, read 2026-12-14:

1. Tasks issue 3372, "Make date format configurable", closed as not planned on
   2026-06-09. It is about formats in general, not times specifically.
   <https://github.com/obsidian-tasks-group/obsidian-tasks/issues/3372>
2. Tasks, Dataview Format.
   <https://publish.obsidian.md/tasks/Reference/Task+Formats/Dataview+Format>
3. Dataview, Types of Metadata.
   <https://blacksmithgu.github.io/obsidian-dataview/annotation/types-of-metadata/>
