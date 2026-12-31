# Idea Notes: Where Parked Tasks Should Live

> **Research query:** What is the best way to move prioritized tasks out of area and project notes that
> have many of them (such as `sase`) into matching "idea notes", however the priority was set, and back
> again when a task is unblocked by any method, so that work in the large notes gets faster? Is this plan a
> good idea, or would a different approach be better? The design should be intuitive, reliable, and
> beautiful, with any changes to the requirements called out and a recommended solution at the end.

![Infographic: Blocked P1–P4 tasks move from sase.md to sase_ideas.md and return when unblocked or when the priority is removed; tasks due today wait in the idea note; a history replay drops from 611 to 116 moves and two plugin passes from 29 to 11 ms](idea_notes_for_parked_tasks_infographic.png)

## Bottom line

**Build it, with three changes.** A **parked** task is Blocked and has a priority (P1–P4).
Give `sase.md` a second note, `sase_ideas.md`, that holds its parked tasks. This is a good
idea, mainly because the main note then shows only live work. It also makes
[work inside that note faster](#work-inside-the-note-gets-faster), but it will not fix waits
that last seconds.

The three [changes to the request](#changes-to-the-requirements):

1. **A background pass moves tasks, not the keypress.** It looks at
   [what each task is now](#one-rule), so it covers every way of setting or clearing a
   priority.
2. **A task whose date arrives waits in the idea note until you answer it, or until the day
   ends.** Then it goes home. This
   [removes four moves in five](#moving-a-task-home-the-moment-it-is-due-is-mostly-wasted-work).
3. **The idea note is a new kind of note.** The existing `sase_ideas.md` is a notebook, and
   notebooks never hold tasks, so it must be [renamed first](#rollout).

**Lead report for bead `bob-cli-1bq`, 2026-12-31.** It merges four independent reports
([cdx](idea_notes_for_parked_tasks__cdx.md), [cld](idea_notes_for_parked_tasks__cld.md),
[grk](idea_notes_for_parked_tasks__grk.md), [gem](idea_notes_for_parked_tasks__gem.md))
with new measurements. It covers the card request Bryan added at 12:26. The
[recommended solution](#recommended-solution) closes the report.

## What the data says

### Parked tasks fill both notes

![Stacked bars: sase.md goes from 112 KB to 56 KB and bob.md from 84 KB to 34 KB once parked tasks move out](idea_notes_for_parked_tasks__final-size.png)

- `sase.md` has 88 parked tasks and `bob.md` has 73. Across the vault, 57 notes have some,
  but the next largest hold only 19 to 26 each (cld). So this should be turned on per note.
- Version 1 leaves 10 reading tasks (`#ref`) at home, so it moves 80 and 71.

### Work inside the note gets faster

I timed the current plugin and `bob` code on the real notes, on apollo, with all parked
tasks moved out. Values are medians.

| Work | `sase.md` today | Closed tasks archived | Parked tasks moved |
| --- | ---: | ---: | ---: |
| Two plugin passes after a task change | 29 ms | 23 ms | **11 ms** |
| `bob capture` preview, new task | 66 ms | – | 47 ms |
| `bob capture` preview, note on a task | 85 ms | – | 58 ms |

- **Bryan's suspicion is partly right.** Those two passes take 60% less time after the split.
- **Commands that read the whole vault do not change.** cld saw no real gain for `bob plan`,
  `bob walks`, `bob freshness list`, or `bob task reconcile`.
- **The waits measured in seconds have other causes:** repeated vault scans, repainting, and
  memory pressure on the Mac (`research:202611/bob_obsidian_mac_latency`).
- **Not measured:** real Obsidian on the Mac. [Phase 0](#rollout) covers it.

### Moving a task home the moment it is due is mostly wasted work

![Bars for three rules. As written: 611 moves and 603 rewrites of other notes. Skipping P1: 360 and 220. Waiting on the due day: 116 and 109](idea_notes_for_parked_tasks__final-churn.png)

Each move also rewrites links in other notes, mostly old daily notes. My replay agrees
closely with cld's separate one (741 and 268 moves, which include the first fill).

## Changes to the requirements

| Asked | Recommended | Why |
| --- | --- | --- |
| Setting or rolling a priority moves the task | A **Blocked** task with a priority moves, however it got that way | Covers hand edits, synced edits, and writers added later |
| (Implied) it moves at once | It moves within about 15 to 25 minutes, or when you run `bob ideas sync` | Moves stay out of the way while you review |
| Unblocked by any method: goes home | Same, except on the day its own date arrives | See [the chart of moves](#moving-a-task-home-the-moment-it-is-due-is-mostly-wasted-work) |
| Maybe configure it in frontmatter | Yes, on projects and areas, off by default | Only a few notes are big enough |
| [Card link](#the-card-row) with P1–P4 counts | As asked, plus `5 due` when tasks are due today | Otherwise a due task could be missed |
| Every prioritized task | `^prj`, recurring, `#agent`, and `#ref` tasks stay home | Other rules depend on where they live. Only `#ref` matters today: 10 tasks |

"That *file* being moved" in requirement 1 is read as "that *task*".

## The design

### One rule

```mermaid
---
title: "Where does a task live?"
accTitle: "How the background pass places a task"
accDescr: "Any writer changes the task in place. A background pass reads the task and puts it in the idea note when it is Blocked with a priority, keeps it there on its due day until it is answered, and otherwise puts it in the main note."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 26
    wrappingWidth: 250
---
flowchart TD
  W["`**Any change to a task**<br/>keys, capture, reroll, agent, hand edit, sync, or a new day`"]
  S["`**bob ideas sync**<br/>reads both notes in the background`"]
  Q1{{"`**Blocked, with a P1–P4 priority?**`"}}
  Q2{{"`**Due today and not answered yet?**`"}}
  I["`**sase_ideas.md**<br/>parked, soonest first`"]
  D["`**Stays in sase_ideas.md**<br/>under Due today`"]
  H["`**sase.md**<br/>live work`"]
  W -->|"no writer knows about idea notes"| S
  S --> Q1
  Q1 -->|"yes"| I
  Q1 -->|"no"| Q2
  Q2 -->|"yes, and it is already there"| D
  Q2 -->|"no"| H
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class W,S focus
  class Q1,Q2 decision
  class I,D,H outcome
```

*No writer has to remember idea notes, so none can be missed.*

- The rule applies to open, top-level tasks. A task moves whole, with its notes and logs.
- **Answered** means you rolled it, kept it, picked it up, or closed it that day. A rolled
  task is parked again, so it stays. The others go home.
- A closed task goes home too. The nightly archive then handles it as usual.

### The idea note

```yaml
---
parent: "[[sase]]"
type: "[[idea_note]]"
---
```

- **It is storage, not a home.** Its tasks still belong to `sase`. Type, clock, and stats
  already resolve through `parent:`.
- **The type is `[[idea_note]]`, not `[[ideas]]`,** because an unrelated `ideas.md` exists.
- **Groups are Due today, then P1 to P4, soonest first.** Only the background pass sorts, so
  rows never jump while you read. Empty groups are left out.
- **You keep capturing to `@sase`.** `@sase+some-id` finds the task in either note.
  `@sase_ideas` is refused, with a hint to use `@sase`.

### The card row

![Mockup of the sase Project Card with a new row that links to sase ideas and shows P1 11, P2 14, P3 55 and 5 due, next to the idea note with its tasks grouped under Due today, P1, P2 and P3](idea_notes_for_parked_tasks__final-card.png)

*The card gains one row. A level with no tasks is left out, as requested.*

- The name opens the note. A count opens that level's group.
- Counts come from the Tasks data Obsidian already holds, like the Ready count. Painting never
  starts `bob` or reads a file. If that data is missing, only the link shows, never zeros.
- Due tasks do not count toward `4/5 ready`, because that cap counts tasks by the file they
  are in. No change is needed there.
- The idea note gets a small card: a link back, the total, and the next date.
- `idea_note` gets a control in the `=` settings editor, which previews the moves first.

### Commands

| Command | What it does |
| --- | --- |
| `bob ideas list` | Shows pairs, counts per level, and other notes with 20 or more parked tasks |
| `bob ideas enable <note>` | Creates the pair and moves the first batch. `-n` previews |
| `bob ideas sync` | Applies the rule. `bob tick` runs it after `tasks` and before `tidy` |
| `bob ideas disable <note>` | Brings every task home and removes the pair |
| `bob ideas check` | Reports broken pairs and misplaced tasks |

### What keeps it safe

1. **One machine moves tasks.** `bob tick` runs only on the Mac today. The servers refuse.
2. **It waits for quiet.** It skips a pair edited in the last 10 minutes, as `tidy` does. Other
   notes whose links it repairs get the short quiet check that moves already use.
3. **It finishes what it started.** It writes the new copy first. After an interruption, the
   next run removes the old copy only if both match exactly. The archive already does this;
   `bob task move` stops and asks for a manual check, so this part is new.
4. **It has a brake.** More than 25 moves in one run stops with a message. Only `enable`,
   `disable`, or an explicit override may move more.
5. **It never guesses.** Two priorities, a broken pair, or a duplicate ID leaves the task
   where it is and shows up in `check`. Deleting `idea_note` by hand moves nothing.
6. **IDs are unique across the pair,** so a move never renames one.
7. **A second run changes nothing.**

### Where most of the work is

The mover is the small part. Bob often treats the file a task sits in as its home, in
roughly 140 to 210 places depending on how you count. These must learn that `sase_ideas`
means `sase` **before any task moves**:

- blocking and unblocking a project's tasks, and canceling or reopening a project;
- a project's open-task count, and when its `^prj` line is shown;
- finding a task by `@sase+id`, and the capture and dependency pickers;
- the review walk and search, which should show `sase › ideas`.

Two things already work: status grouping and archiving skip any note that is not an area or
project, so neither will rearrange an idea note.

## Alternatives

| Option | Why not |
| --- | --- |
| Do nothing | Parked text keeps growing, because every roll adds a log entry |
| Archive closed tasks sooner | Saves about 6 of 29 ms and hides recent wins |
| Speed up the plugin code only | Worth doing anyway (cdx measured 14 to 10 ms on one pass), but the note stays crowded |
| Fold the Blocked section | The file and its processing stay the same size |
| More sub-projects | Good practice, but most parked tasks have no project yet |

## Where the reports disagreed

| Question | Positions | Decision and reason |
| --- | --- | --- |
| Build now? | cld, grk, gem: yes. cdx: speed up the editor first | **Build**, after a short profiling phase. No editor fix makes the note easier to read, and archiving saves far less |
| When does a task move? | grk: during the keypress. cld, cdx: in the background. gem: background, except capture and reroll | **Background.** The plugin's mover reads every note in the vault, about 10,000, for each move. That would break the half-second review budget and one-step undo |
| Move P1 tasks too? | gem: skip by default. Others: yes | **Yes.** Waiting on the due day saves more moves and still empties the note |
| Go home as soon as due? | cld: wait for the answer. Others: at once | **Wait.** 256 of 288 trips home ended with the task parked again within three days |
| Date has passed, but another task still blocks it? | cdx: home. cld, grk, gem: stay | **Stay.** It is not unblocked. Four tasks are in this state today |
| Where is the file? | cld, cdx: `sase_ideas.md`. gem: `ideas/`. grk: `later/` | **`sase_ideas.md`**, the name Bryan used. With the file in a folder, a stray `@sase_ideas` capture would create a second file at the top level |
| How is it turned on? | Link, `later: true`, or `ideas: P2` | **One link:** `idea_note: "[[sase_ideas]]"`. It turns the feature on and names the file |
| Colored priority counts? | gem: red, yellow, blue. cdx: quiet | **Quiet.** Reuse the signal-bar marks that tasks already have |

## Rollout

| Phase | Work | Done when |
| --- | --- | --- |
| 0 | Profile typing, saving, and rolling in `sase.md`, whole and split, in real Obsidian. Speed up the plugin pass | Bryan has before and after numbers |
| 1 | Teach every reader the new kind of note. Write the glossary strand and a decision record | All three machines run it. No vault note uses it |
| 2 | Add `bob ideas` and the `tick` step | Interrupted, repeated, and two-machine runs pass |
| 3 | Add the card row, the settings control, and the idea note's card | Counts match `bob ideas list` |
| 4 | Turn on `bob` for a week, then `sase` | No conflicts, and about three moves a day in total |

`bob` goes first because `bob_ideas` is free. Before `sase`, Bryan renames the old notebook in
Obsidian, for example to `sase_zorg_ideas`. Obsidian then updates its links; 23 notes mention
it. `dev_ideas` and `gtd_ideas` are notebooks too, but can wait.

## Open questions and defaults

| # | Question | Default |
| --- | --- | --- |
| 1 | May a due task wait in the idea note until you answer it? | **Yes.** "No" is one condition to drop, and about five times the moves |
| 2 | May the old `sase_ideas` notebook be renamed? | **Yes**, by Bryan, in Obsidian |
| 3 | If phase 0 shows no gain you can feel, is easier reading enough? | **Yes, continue.** "No" stops the work before the large phase |
| 4 | Should reading tasks move too? | **Not in version 1.** A reference's `parent:` must match its reading task's note |

## Glossary strand draft

Key `idea-note`, with the heading `# Idea Note`, to be added through `/sase_memory_write`:

> aka ideas note
>
> The second note of a large [[area-note]] or [[project-note]]. It holds the owner's parked
> tasks: open tasks that are Blocked and have a priority (P1–P4). For example, `sase.md` names
> `sase_ideas.md` with `idea_note: "[[sase_ideas]]"`, and the idea note points back with
> `parent:` and has `type: "[[idea_note]]"`. Without that key, nothing moves.
>
> It is storage, never a home. Its tasks still belong to the owner for [[task-type]], clock,
> [[root-parent]], and project blocking and cancel. Capture to the owner; `@owner+id` finds a
> task in either note.
>
> `bob ideas sync` is the only automatic mover. It reads what a task is now, never which key
> changed it. A task goes home when it is no longer Blocked, loses its priority, or closes. One
> whose date arrives today may stay under Due today until it is answered or the day ends.
> `^prj`, recurring, `#agent`, and `#ref` tasks never move there.
>
> The owner's [[project-card]] or [[area-card]] links to it with a count for each level
> present.
>
> Not a [[notebook]], which never holds tasks, and not a `done/` archive, which holds closed
> ones.

The `area-note` strand lists the only places a task may live outside an area or project, so it
needs this exception too. `project-card` and `area-card` should mention the new row.

## Governing decisions

- **Kept as they are:** `decisions:notebook-routes-write-notes`,
  `decisions:walk-landings-take-half-a-second`, `decisions:task-status-is-derived`,
  `decisions:note-ready-cap-counts-the-lane`,
  `decisions:reference-parent-is-projected-eagerly`,
  `decisions:card-editors-cover-authored-type-fields`, and
  `decisions:mac-capture-is-a-thin-client`.
- **Need a new record** that a pair of notes counts as one home:
  `decisions:projects-block-from-prj-line`, `decisions:subprojects-inherit-project-blocking`,
  and `decisions:project-cancel-takes-its-work`.

## Evidence and limits

- **Sizes and moves:** read from the live vault and its Git history, with no writes. The replay
  covers 1,643 commits to `sase.md` and 2,235 to `bob.md`. Tasks are matched by title, so a
  reworded task counts as new. Rewrites use today's links, so they are estimates.
- **Which tasks were replayed:** the first two rules use Blocked tasks with a future date. The
  recommended rule uses every parked task. The two sets differ by four tasks today.
- **Timings:** scratch copies, 50 runs per plugin pass and 13 per capture, load about 6. The
  29 ms is the sum of two medians, `taskSettleNote` and `taskAnatomyNoteModel`. gem's larger
  capture gain (257 to 43 ms) came from synthetic notes of 1,600 and 350 lines.
- **Checked in code or docs:** the vault-wide read in the plugin's mover
  (`655-plugin-inbox-route.js:251`), area-or-project grouping (`compose.rs:249`), home lookup
  through `parent:` (`pomodoro_homes/resolve.rs`), the manual check after an interrupted move
  (`docs/task-move.md`), and the only `bob tick` job (`cronctl list`).
- **Two editions of cdx:** this report uses the later one, which says it replaces the first.

## Recommended solution

Build idea notes as a new companion note, turned on with `idea_note:` in an area's or project's
frontmatter. Let one background pass place tasks by what they are now, and let due tasks wait
for an answer. Show the P1–P4 row on the card. Profile first, teach the readers second, move
tasks third, and try it on `bob` before `sase`.
