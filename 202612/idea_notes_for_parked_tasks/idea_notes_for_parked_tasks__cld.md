# Idea Notes: Moving Prioritized Tasks Out Of Big Area And Project Notes

**Researcher `cld`, 2026-12-31.** Request: bead `bob-cli-1bq`, Bob task
`bob.md#^ideas-notes`, including the note Bryan added at 12:26 about the card link.

## Bottom line

**Build it, with three changes.** The split is a good idea for keeping `sase.md` and
`bob.md` readable. It is only a partial fix for slowness.

1. **Decide from the task's state, not from the keypress.** One background pass,
   `bob ideas sync`, moves every Blocked task that has a priority to the idea note, and
   brings it home when that stops being true. No writer needs to know about idea notes, so
   none can be missed.
2. **Give a task whose date arrives until the end of that day before it goes home.** In the
   last 42 days, 89% of the tasks that left the parked state were parked again within three
   days. Moving each one home and back would cost 741 moves instead of 268, for the same
   file sizes.
3. **Make the idea note a new kind of note.** It belongs to its area or project the way
   `done/sase_done` does. It is not an area, a project, or a notebook.

Expect `sase.md` to shrink by 56% and `bob.md` by 62%. Expect work inside those notes to get
faster by tens of milliseconds. Do not expect `bob task reconcile`, `bob plan`, or the
review walk to get faster: they read the whole vault, and I measured no gain.

## What the data says

Timings ran on scratch copies of the vault on apollo. Sizes and history were read from the
live vault and its Git log without writing anything.

### What is in the big notes

"Parked" below means Blocked `[?]` with a `[priority::]`.

| | `sase.md` | `bob.md` |
| --- | ---: | ---: |
| Size today | 112 KB | 83 KB |
| Parked tasks | 88 | 73 |
| Bytes in parked tasks | 62 KB (56%) | 52 KB (62%) |
| Their Schedule Logs alone | 33 KB (29%) | 28 KB (33%) |
| Size after the split | 49 KB | 31 KB |
| Links to parked tasks | 108, in 70 files | 89, in 43 files |

Parked tasks are the lasting growth. Closed tasks come and go with the archive:

| Bytes | 2026-11-20 | 2026-12-31 |
| --- | ---: | ---: |
| `sase.md` parked / closed / everything else | 39 / 3 / 13 KB | 62 / 27 / 21 KB |
| `bob.md` parked / closed / everything else | 29 / 10 / 10 KB | 51 / 22 / 9 KB |

The number of parked tasks rose slowly (68 to 88, and 61 to 73). Each one also gets heavier,
because every roll adds a log entry.

Across the vault, 57 notes hold 470 parked tasks. After these two, the next four hold 19 to
26 each. This is a feature for a few big notes, so opting in per note is right.

`sase.md` is also unusually large today: it holds 34 closed tasks, and an archive dry run
would move 24 of them. That part fixes itself tonight.

### Does file size make things slow?

I compared the vault as it is with a copy whose parked tasks sit in separate notes. The
machine was busy (load about 20), so the `bob` rows show CPU time. They are medians of 5
runs, except reconcile, where both runs are shown. The settle rows are medians of 41 runs.

| Operation | Whole | Split | Verdict |
| --- | ---: | ---: | --- |
| Editor settle pass on `sase.md` (plugin code in Node) | 32.0 ms | 7.9 ms | 4× faster |
| Editor settle pass on `bob.md` | 16.0 ms | 4.4 ms | 3.6× faster |
| `bob capture --dry-run '@sase …'` | 78 ms | 53 ms | about a third less |
| `bob plan` | 648 ms | 576 ms | within noise |
| `bob walks` | 1,353 ms | 1,320 ms | no change |
| `bob freshness list` | 1,691 ms | 1,782 ms | no change |
| `bob task reconcile --dry-run` | 17.1, 17.6 s | 19.8, 19.2 s | no gain |

- **Bryan's suspicion is partly right.** Work on the open note does depend on its size, and
  the settle pass grows faster than the file does (2.2× the size, 4× the time).
- **The slowness measured in seconds has other causes.** Earlier studies traced it to
  repeated whole-vault reads, card repaints in every tab, and memory pressure on the Mac
  (`research:202611/bob_obsidian_mac_latency`, `decisions:walk-landings-take-half-a-second`).
- **Not measured:** real Obsidian on the Mac. The profiler needs athena. Phase 0 covers it.

### How often tasks would move

I replayed every commit to both notes since 2026-11-20 and applied each rule.

| Rule for what lives in the idea note | Moves in 42 days | Came home | Bytes moved out |
| --- | ---: | ---: | ---: |
| **A. As written:** Blocked with a priority | 741 | 290 | 114 KB |
| **B. Recommended:** A, plus Ready on its due day | **268** | **52** | 114 KB |
| C. Any prioritized task that is not started | 230 | 33 | 114 KB |
| D. Only P3 and P4 | 137 | 20 | 65 KB |
| E. Only dates 14 or more days away | 350 | 123 | 72 KB |

Under rule A, 280 of 290 homecomings were a task turning Ready with its priority still set,
which is what happens when its date arrives. 247 were parked again within 24 hours, and 257
within 72. That is the morning review: the date arrives, Bryan rolls it, it leaves again.

Limits: tasks are matched by title, so a reworded task counts as new. The first fill is
included in the move counts.

### What a move costs

A move rewrites links across the vault. With the current engine, a dry run took about 3 s of
CPU for one task and the same for twelve. So batching is free, and moving on each keypress would
break the half-second budget for the review walk.

## Is this a good idea?

**Yes, mainly for reading.** After the split, `sase.md` shows what is live: Ready, Next, In
Progress, Review, and unprioritized tasks blocked by other tasks. Parked text also keeps
growing, so the problem returns without a structural fix.

**The real cost is not the move.** Bob treats "the note a task sits in" as its home. That
decides its type, clock default, stats root, project blocking, project cancel, and Ready cap.
Area and project checks appear at about 210 places in 57 Rust files, and on about 180 lines
of plugin code. Most of the work is teaching the shared resolvers that `sase_ideas` means
`sase`.

### Alternatives

| Option | Effect on `sase.md` | Why not |
| --- | --- | --- |
| Do nothing | Shrinks tonight, then grows | Parked text is the lasting growth |
| Lower `archive_keep` | Up to 25% | Hides recent wins; leaves parked tasks |
| Trim old log entries | 9% keeping three, 23% keeping one | Decay counts rolls from the Schedule Log |
| Fold parked tasks on screen | 0% | The file and its processing stay the same |
| Split into more sub-projects | Varies | Good practice, but manual; most ideas have no project yet |
| Move on every keypress | 56% | Several engines to change, slow, and easy to miss one |
| **Background pass, new note kind** | **56%** | Recommended |

Making the settle pass linear is worth doing whatever is decided here. It helps every large
note.

## Changes to the requirements

| # | Asked | Recommended | Why |
| --- | --- | --- | --- |
| 1 | Prioritizing or rolling moves the task | A **Blocked** task with a priority moves, however it got that way | State covers every writer, hand edits and synced edits included |
| 2 | Unblocked by any method moves it home | Same, except that a task whose date arrives **today** may wait until tomorrow or until you answer it | Avoids 473 moves in 42 days |
| 3 | (Implied) it moves at once | It moves in the background, usually within 15 to 25 minutes | A move takes seconds and would disturb the review |
| 4 | Maybe configure it in frontmatter | Yes: `idea_note: "[[sase_ideas]]"` on the project or area | One key both turns it on and names the pair, like `done_tasks` |
| 5 | Use `sase_ideas` | Yes, after renaming the notebook that already has that name | It holds 61 old zorg notes, and notebooks never hold tasks |
| 6 | Card link with P1–P4 counts | As asked, plus a small `due` count | Under change 2, a due task can sit in the idea note for a day |
| 7 | Every prioritized task | A few kinds stay home (listed below) | Moving them would break other rules |

I read "that *file* being moved" in requirement 1 as "that *task*".

**If Bryan wants requirement 3 exactly as written,** drop the due-day exception. It is one
condition, and everything else stays the same.

## Recommended design

### The rule

For each top-level open `#task` in a paired area or project note:

- **Goes to the idea note** when it is Blocked and has exactly one valid priority.
- **Comes home** when it is no longer Blocked, no longer has a priority, or is closed.
- **Exception:** a Ready task in the idea note whose date is today, and which has not been
  reviewed today, stays until it is answered or the day ends.

**Stays home always:** `^prj`, recurring tasks, tasks with `#agent` or a running agent, and
`#ref` reading tasks. A reference's `parent:` must match where its reading task lives
(`decisions:reference-parent-is-projected-eagerly`). Reading tasks are 10 of the 161 parked
tasks here, so they can wait for a later version.

### Why this covers "any method"

| Way a task gets parked or freed | Handled by |
| --- | --- |
| Task Card `1`–`4`, Alt+P, Ctrl+Enter roll, decay card, counted batches, property picker | State |
| Capture `%p2`, `bob task reroll`, Highlights, Gmail and Keep imports | State |
| Hand edit, mobile, or a change synced from another machine | State |
| Date arrives, date removed, dependency closed, project unblocked, Gmail reply | Reconcile updates the checkbox, then state |
| Linked into today, started, completed, or canceled | State |

### The note

```yaml
---
parent: "[[sase]]"
type: "[[idea_note]]"
---
```

- **It has no identity of its own.** Stats, type, clock, color, project blocking, project
  cancel, and the Ready cap all resolve to the owner.
- **Names keep working.** `@sase+some-id` finds the task in either note. New tasks still go
  to `@sase`; capturing a task straight into `@sase_ideas` is refused with that hint.
- **Block IDs are unique across the pair,** so a move never renames one.
- **It reads soonest first.** Tasks sit under `### Due`, `### P1`, `### P2`, `### P3`, and
  `### P4`, by date, and empty groups are left out. A roll from P1 to P2 then moves a task
  within one file.

### The card row

It sits under the subtitle on the Project or Area Card. With today's numbers for `sase`:

```text
◤ PROJECT · dev                              2/5 ready · 4 today
sase has received >=1000 stars on GitHub!

💡 sase ideas    P1 13    P2 16    P3 59
```

- The name opens the note. A chip opens it at that level's heading.
- P4 is missing because no P4 task exists, as asked. An empty idea note shows only the link.
- When tasks are due today, a final `2 due` chip appears.
- Levels and labels come from the configured priority levels, not from fixed names.
- Counts use the same local data as the Ready count, so painting never starts `bob`. If that
  data is missing, the link shows without counts, never with zeros.
- `idea_note` gets a control in the `=` settings editor
  (`decisions:card-editors-cover-authored-type-fields`).

The idea note gets a small card of its own: a link back to `sase`, the total, the next date,
and a five-week strip of how many tasks come back each week.

### Commands

| Command | Does |
| --- | --- |
| `bob ideas list` | Shows pairs, counts per level, and unpaired notes with 20 or more parked tasks |
| `bob ideas enable <note>` | Creates the pair and moves the first batch; `-n` previews |
| `bob ideas sync` | Applies the rule; runs in `bob tick` after `tasks` and before `tidy` |
| `bob ideas disable <note>` | Brings every task home and removes the pair |
| `bob ideas check` | Reports broken pairs, misplaced tasks, and held tasks |

### Keeping it reliable

1. **One writer.** Only the machine that runs `bob tick` moves tasks. Hosts in
   `notes.servers` refuse. This matters because sync turns "edited here, moved there" into an
   open conflict (`decisions:sync-merges-task-blocks`).
2. **Nothing can be lost.** The destination is written first. If a run stops halfway, the
   next one recognizes the exact copy and removes the original, as `bob task archive` does.
   `bob task move` lacks this step, so it must be added.
3. **It waits for quiet.** Notes edited in the last 10 minutes wait, as `tidy` already does.
   The morning review is never disturbed.
4. **It has a brake.** A sync that would move more than 25 tasks stops and asks for
   `enable` or an explicit run. A wrong clock cannot scatter the notes.
5. **It settles.** A second run changes nothing.
6. **A missing key moves nothing.** Deleting `idea_note` by accident is reported by `check`.
   Only `disable` empties an idea note.

## Rollout

| Phase | Work | Done when |
| --- | --- | --- |
| 0 | Profile typing, saving, and rolling in `sase.md` whole and split, in real Obsidian on athena. Make the settle pass linear | The gain is known before the large work starts |
| 1 | Teach every reader the new note kind, in Rust and the plugins, with shared test vectors. Write the glossary strand and decision | Every machine runs it; no vault note uses it yet |
| 2 | `bob ideas` commands and the tick step | Interrupted, repeated, and two-machine runs pass |
| 3 | Card row, settings control, idea note groups and card | Counts match `bob ideas list` |
| 4 | Turn on `bob` for a week, then `sase` | No conflicts from moves; about 3 moves a day per note |

Start with `bob`, because the name `bob_ideas` is free. For `sase`, first rename the old
notebook in Obsidian (for example to `sase_zorg_ideas`), which updates its links; 14 files
mention it.

**If phase 0 shows no gain Bryan can feel,** the feature is still worth building for
readability, but it is no longer urgent. That is a good moment to ask him.

## Glossary strand (draft for requirement 2)

To be added through `/sase_memory_write`, with the key `idea-note`:

> # Idea Note
>
> aka ideas note, parked tasks note
>
> The companion note where an [[area-note]] or [[project-note]] keeps its parked tasks: open
> tasks that are Blocked and have a priority (P1–P4). It exists so that a large owner note
> shows only live work. The owner opts in with `idea_note: "[[<stem>_ideas]]"`; the idea note
> points back with `parent:` and has `type: "[[idea_note]]"`.
>
> It is storage, never a home. A task in it still belongs to the owner for its
> [[task-type]], clock, [[root-parent]], project blocking and cancel, and Ready cap, and
> `@owner+id` still finds it.
>
> `bob ideas sync` is the only automatic mover, and it reads the task's state, never the
> gesture that set it. A task leaves when it is no longer Blocked, loses its priority, or
> closes. A task whose date arrives today may stay, under Due, until it is answered or the
> day ends, because most are rolled again. `^prj`, recurring, `#agent`, and `#ref` tasks
> never move there.
>
> Tasks are grouped by level, soonest first. The owner's [[project-card]] or [[area-card]]
> links to the note with a count for each level present.
>
> Not a [[notebook]], which holds notes and never tasks; not a `done/` archive, which holds
> closed tasks; and not a [[snoozed-task]], which waits for a time today.

The `area-note` strand says every task lives in an area or project note, so it needs this
exception. The design also needs a decision record, because it changes what "residence" means
for `decisions:projects-block-from-prj-line`, `decisions:project-cancel-takes-its-work`,
and `decisions:note-ready-cap-counts-the-lane`. It keeps
`decisions:notebook-routes-write-notes` intact.

## Questions for Bryan

1. **May a task whose date arrives today wait in the idea note until you answer it?** I
   recommend yes. No means about 2.8 times as many moves.
2. **May the old `sase_ideas` notebook be renamed?** I recommend yes. No means choosing
   another suffix for `sase`.

## Recommended solution

Build idea notes as a new companion note, turned on per area or project with `idea_note:`,
and filled by one background pass that reads task state. Use rule B, show the P1–P4 row on
the card, and pilot on `bob` before `sase`. Profile first and make the settle pass linear,
because that is the part of the speed goal this split actually touches.
