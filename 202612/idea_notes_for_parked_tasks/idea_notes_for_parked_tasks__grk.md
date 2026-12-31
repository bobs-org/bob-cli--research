# Idea notes: park a priority deferral, bring it home when it is actionable

Researcher: `grk`. Independent report for bead `bob-cli-1bq`. The lead synthesizes the swarm.

- **Question:** When a task in a large area or project note is given a priority, or has that priority rolled, should Bob move it to a companion "idea note", and move it back when the task is unblocked? Is that a good idea, and what is the reliable, intuitive shape?
- **Evidence:** live vault `~/bob` on 2026-12-31 (`sase.md`, `bob.md`, `dev.md`, `love.md`, `cash.md`, `sase_art.md`, `sase_ideas.md`, `dev_ideas.md`, `gtd_ideas.md`, `work_ideas.md`, `bob.md#^ideas-notes`, `done/sase_done.md`); bob-cli `docs/task-move.md`, `docs/task-status-hooks.md`, `docs/decay-ladder.md`, `docs/randomize.md`, `docs/blocked-marks.md`, `docs/reference/capture-syntax.md`, `docs/props.md`, `src/native/task_move/plan.rs`, `src/native/randomize_plan.rs`, `src/native/capture_language/directive.rs`; bob-plugins `bob-navigation-hotkeys` (`040-priority-roll.js`, `250-task-move.js`, `270-counted-batches.js`, `310-task-card-previews.js`, `530-plugin-freshness-refresh-and-decay.js`, `548-decay-card-writers.js`, `580-plugin-properties-and-dependency-edit.js`).
- **Decisions read:** `decisions:notebook-routes-write-notes`, `decisions:projects-block-from-prj-line`, `decisions:task-status-is-derived`, `decisions:task-lanes-are-sticky`, `decisions:task-decay-is-one-ladder`, `decisions:unblocked-tasks-resurface-as-ticklers`, `decisions:unblocked-tasks-are-offered`, `decisions:task-move-never-advances-the-walk`, `decisions:reference-parent-is-projected-eagerly`, `decisions:mac-capture-is-a-thin-client`, `decisions:note-ready-cap-counts-the-lane`, `decisions:ready-is-freshness-gated`.
- **Date of evidence:** 2026-12-31. Nothing was implemented. Vault files were not edited.

## Recommendation

Build it. A priority that schedules a task after today is a decision to take that task out of the working note. The working note should show the work. A companion file should hold the deferral until the task is actually unblocked, and then the task should come home.

Do it as a new note kind, **idea note**, opted in on the area or project with `later: true`. Store the file at `later/<stem>.md` with `type: "[[idea]]"`, point `parent:` at the source, and record `later_tasks:` on the source the way `done_tasks:` records an archive. Park and return through the existing task-move engine, in the same write as the priority change or the unblock, with `bob task reconcile` as the backstop.

Leave `sase_ideas.md` alone. It is already a notebook.

## What the file actually contains

`sase.md` is 111,709 bytes and 1,254 lines. The `## Tasks` section is 105,192 of those bytes. The machine badge on the note matches a line count of the top-level tasks: 4 open, 2 review, 5 in progress, 4 next, **98 blocked**, 34 done or canceled. `## Future Work` is 489 bytes. The projects catalog is about 6 KB. The weight is the task list.

Of the 98 blocked tasks, **86** carry a ladder `[priority::]` and a `[scheduled::]` after 2026-12-31. Those blocks are about **61 KB**. Five of them also have a dependency. The other 12 blocked tasks are dependency-only and are about 6 KB. Closed tasks still sitting in the note are about 28 KB. Code fences tell the other half of the story: the note has 35 fenced tasks, and **none of the 86 parked candidates contains a fence**. The agent blocks Bryan is actually operating on stay either way.

The same shape shows up across the vault, not only on `sase`:

| Note | Bytes | Top-level tasks | Priority and future | About this many bytes | Other open-task bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| `sase.md` | 111,709 | 148 | 86 | 61,000 | 22,000 |
| `bob.md` | 83,135 | 111 | 71 | 50,000 | 8,000 |
| `dev.md` | 23,667 | 34 | 19 | 13,000 | 800 |
| `love.md` | 20,982 | 29 | 26 | 15,000 | 500 |
| `cash.md` | 18,131 | 25 | 19 | 14,000 | 2,000 |
| `sase_art.md` | 19,034 | 24 | 21 | 16,000 | 2,500 |

Counts are top-level `#task` lines. "Future" means `[scheduled::]` strictly after 2026-12-31. Block bytes run from one top-level task line to the next, so a following heading can be charged to the previous task. Treat the byte columns as about-right, not as an accounting identity. The badge on `sase.md` matching 98 blocked tasks is the check that the parser is counting the same rows Bob groups.

`bob task reroll` is the headless form of this backlog. Its own doc says the vault fills with overdue P1–P4 tasks that bury the work that needs attention. The files above are that backlog, still living in the note where the live work happens.

## The named destination is already taken

The task at `bob.md#^ideas-notes` names the destination as ``[[*_ideas]]`` files, for example `[[sase_ideas]]`. That file exists. So do `dev_ideas.md` (16,926 bytes), `gtd_ideas.md`, and `work_ideas.md`.

`sase_ideas.md` is `type: "[[notebook]]"`, `parent: "[[sase]]"`, with summary "Open ideas and proposals for SASE, captured in zorg (Oct 2025 – Feb 2026)." The project lists it in `## Notebooks`. The body is zorg prose (`@IDEA`, `tick::`, `@REJECTED`), not `#task` lines. `decisions:notebook-routes-write-notes` says notebooks hold only note bullets.

Putting live tasks into that file would mix a task residence with a prose notebook, and it would do it in a note Bryan already uses. The glossary term can still be **idea note**. The path must be something a person cannot confuse with `sase_ideas`.

## Is this a good idea?

Yes. The working set of `sase` is the small part. About half the file, and two thirds of `bob.md`, is work that has already been told to wait. Opening, scrolling, and re-grouping that note pays for rows the review will not visit until a date arrives. A muted "Later · 86" chip is a better picture of the project than 86 blocked rows under the tasks Bryan is doing today.

It is a good idea for a specific cost. Obsidian and the Bob editor widgets walk the note that is open. Priority marks, date marks, and the status-group rewrite all scale with the rows in that file. Moving about 86 plain task blocks out of `sase.md` cuts the file by about half and drops the task count from 148 to about 62. `bob.md` would drop harder, from a file that is mostly a parking lot to a file that is mostly the live work.

It is a weaker idea if the slowness Bryan feels is the 35 fenced agent blocks. Those stay. They are the tasks under operation. This feature does not make a `sase` fence cheaper to highlight, and it does not make a vault-wide scan cheaper: the bytes move, they do not disappear. `bob task reconcile` still reads every task. I did not profile Obsidian. The file shape supports the suspicion for the blocked list. It does not support a hope that the live agent tasks will get faster.

A park gesture itself can be as expensive as `Ctrl+Shift+M`. Task move repairs wikilinks, dependency ids, reference `parent:`, and agent-note `parent:` across the vault (`decisions:reference-parent-is-projected-eagerly`). The win shows up on the next open and the next edit of the working note, not inside the priority keypress. Rolls that stay inside the idea note must not pay for a vault scan. A first-time sweep of 86 tasks must be one scan, the way archive moves many blocks in one pass. Eighty-six separate moves would make enabling the feature feel broken.

Two smaller levers are real and are not this feature. Closed tasks still in `sase.md` are about 28 KB, and `done/sase_done.md` is already 370 KB, so archive is doing its job and then leaving a recent Done group behind. Shrinking that group helps less than parking, and it does not touch the 86 waiting tasks. Collapsing `### Blocked` inside the same file also fails the goal: the bytes and the widgets remain.

I would not build a second task database, and I would not move every blocked task. The 12 dependency-blocked rows in `sase` are still this project's live graph. They belong where the work is.

## Adjustments to the requirements

These are changes to the brief. Each one is load-bearing.

1. **The destination is `later/<stem>.md`, not `[[sase_ideas]]`.** The `*_ideas` notes stay notebooks. The new file is `type: "[[idea]]"`. The glossary term remains "idea note". "Later" is the path and the chip, because that is what a priority window means (P1 rolls days ahead, not into today).

2. **"That file being moved" is the task block.** The area or project note stays put. The open top-level `#task` block, with its children, moves. `^prj` never moves. Nested tasks, fenced examples, and closed tasks never park.

3. **Park only a real deferral.** The task is open, top-level, and not `^prj`. It has one canonical ladder priority and one scheduled date after today. A stale priority on a Ready task stays. A future date with no priority stays. A Gmail `#awaiting_reply` hold stays. A date copied from `^prj` stays. On 2026-12-31 this predicate matches all 86 future-scheduled priority tasks in `sase.md`, and it leaves the 12 dependency-only rows.

4. **Return when the task is no longer Blocked, whatever cleared the reason.** "Unblocked" keeps Bob's meaning: the derived checkbox leaves `[?]`. A dependency clearing while the priority date is still in the future does not return the task. Closing it does not return it. The return happens in the same write as the unblock.

5. **The source opts in, in frontmatter, and the default is off.** `later: true` on the area or project. This is the note Bryan already floated, and it is the right gate. Notes that are small, or that Bryan wants to read as one list, do not change.

6. **Turning the flag on sweeps.** The goal is a smaller file. If only new priority edits move a task, the 86 rows already in `sase.md` stay until each one is rolled again. The first reconcile after `later: true` parks every current match, in one vault scan, one commit.

7. **A parked task is still a resident of its project.** While `^prj` is blocked, idea-note tasks take the same `#prj_is_blocked` tag and the same reason as residents of the source note (`decisions:projects-block-from-prj-line`). Parking must not be a way out of a blocked project. When the project is the only reason and that reason clears, those tasks unblock and come home. When they also have their own future priority date, they stay parked.

8. **Time, type, and off-clock follow the parent.** An idea note is a satellite, like a `type: [[done]]` archive. Pomodoro home, inherited task type, and `offclock` walk through `parent:` to the area or project. A park must not relocate a Task Link because the new file looks untyped, and it must not start a new ready-cap count. Blocked rows already sit outside the Ready cap (`decisions:note-ready-cap-counts-the-lane`). When they come home as Ready, they count on the source note, which is where they count today.

9. **A task closed while parked archives to the parent's `done/` file.** There is no `later/sase_done.md`. One history per project.

10. **Do not clear priority on the way home.** Task move already preserves priority, schedule, freshness, and children. An unblock that retires the future schedule (the status cycler already does this) is what keeps reconcile from blocking the task again. A later `bob task reroll` of a task that is still prioritized and due will park it again. That is the existing reroll contract, and it is the right second act.

11. **Capture of a new `%p` task is born in the idea note.** Create-then-move flickers, mints the block id in the wrong file, and repairs links that never needed to exist. The capture batch writes the block straight into `later/<stem>.md`.

## How it should feel

The working note gets one new chip on the Tasks badge, beside the ones already there:

`Later · 86`

It uses a quiet ink, not the red of Blocked. It links to the idea note. After the sweep, `sase`'s blocked count falls from 98 to the dependency rows. The project reads as the work again.

The idea note is calm. Its title is the parent's name plus "Later". Under the title, one line: a link home, the count, and the next date that will surface. Tasks sit in four groups named with the configured priority labels (High, Medium, Low, Lowest), soonest date first inside each group. Priority bars and date marks stay, so the page is recognizable. There is no second copy of the Ready / Next / In Progress machinery. Almost every row would be Blocked, and that grouping would hide the only fact that matters here, which is how far out the task sits.

Empty state is one sentence and the link home. The file stays, so the chip never points at a missing note.

Gestures:

- **Decay Enter, Task Card priority, Space on the priority mark, capture `%p`, `bob task reroll`.** If the resulting date is after today and the source has `later: true`, the task leaves. A quiet notice names the destination and the date: "Later · High · Tue Jan 6". The review walk stays where it is. `decisions:task-move-never-advances-the-walk` follows a manual `Ctrl+Shift+M` because Bryan then works in the destination. An automatic park is the opposite: he is done with this row for now. Following him into the idea note would drop him in the parking lot in the middle of review.
- **A roll of a task that is already parked** rewrites the date in place and, if the level changed, moves the block into the matching group. No vault-wide link repair.
- **An interactive unblock** (option-bracket / `Alt+]` retiring the schedule, a Task Card or Space gesture that brings the date to today or clears it, a capture edit that removes the last blocking reason) moves the task home and follows it, the way a manual move follows. He just asked for the task.
- **A background unblock** (`bob task reconcile` when a date arrives, a Gmail reply lift, a project unblock) moves the task home and does not steal focus. The morning walk finds it as a tickler via `[unblocked::]` (`decisions:unblocked-tasks-resurface-as-ticklers`). Reconcile already runs unattended. It should keep doing that.
- **Capture preview**, including Bob Mac Capture, shows the destination before submit. Mac stays a thin client (`decisions:mac-capture-is-a-thin-client`): bob's preview JSON gains the destination note. No new Mac parser.
- **`Ctrl+Shift+M` of a still-deferred task back onto the project** is the human overriding the park. Treat it as an unblock: retire the future schedule in that same move, stamp freshness the way a pull-in does, and leave the task in the project. A silent re-park on the next reconcile would feel like the app fighting him. A move the other way, of an actionable task onto the idea note, does not stick: the return rule brings it home. The idea note is not a junk drawer.

`^prj` stays in the project note. The project task is the project, not an idea about the project.

## Every way a priority is given or rolled

The brief says to be thorough. These are the writers that assign a ladder priority or roll its date today. Each one parks when the source has `later: true` and the new date is after today.

| Writer | Where it lives | What it does |
| --- | --- | --- |
| Capture `%p` / `%p<N>` (`%p` is `%p1`) | Rust capture plan, including an existing-task edit and project-note capture | Writes `[priority::]` and a rolled `[scheduled::]`. `$` and `p:` are retired spellings. |
| Decay card Enter | `bob-navigation-hotkeys` `548-decay-card-writers.js`, planner `052-decay-ladder-step-planner.js` | Ready steps to P1. A P-level steps one rung. P4 Enter rolls again at P4. |
| Counted-batch priority roll | `270-counted-batches.js` | Same roll, several targets. |
| Task Card priority row and its same-level roll | `310-task-card-previews.js` and the property commit | The card is the interactive picker. `bob task reroll` is its headless twin. |
| Space on the priority mark, and the property editor | `040-priority-roll.js`, `580-plugin-properties-and-dependency-edit.js` | "Space to reschedule or change priority." |
| `bob task reroll` | Rust `randomize_plan.rs` | Due Ready or Blocked tasks with one priority and one schedule. `--level` and `--until` included. |

`bob task reroll` already skips `^prj`, duplicate fields, hard dates (`due`, `repeat`, `📅`, `🔁`), Next, and In Progress. One parked-eligible recurring task exists today, in `dev.md`. A hard-date task that capture still prioritizes should park with its recipe traveling inside the block. Reroll will keep skipping it, which is the current contract.

These write a future date and must **not** park by themselves:

- Gmail `#awaiting_reply` (it resets `scheduled` and does not set priority).
- `^prj` date propagation through `bob projects sync`.
- A hand-set `[scheduled::]` with no ladder priority.
- A priority field whose date is today or earlier.

The plugin writers edit the buffer directly. Decay's own e2e treats `Ctrl+Z` as restoring the task line. The park has to be inside that same editor transaction, using the existing `planTaskMoveAcrossFiles` path, or undo will restore the priority and leave the task in the other file. Rust writers (`capture`, `reroll`, `reconcile`) already commit one batch. They should call `plan_task_move` in that batch rather than grow a third mover.

Reconcile is the backstop, on the same pattern as the reference residence scan. A hand edit, an import, or a writer the table missed gets healed on the next run: a matching deferral in a configured note parks; an idea-note task that is no longer Blocked comes home. Reconcile does not reshuffle the idea note on every 15-minute pass. It inserts on park and moves across a priority group only when a roll changed the level. A 15-minute reorder would make the later file a noisy git citizen for no change a person can see.

## Every way a task becomes unblocked

Blocked is derived (`decisions:task-status-is-derived`, as updated by `decisions:task-lanes-are-sticky`). A task is `[?]` while it has an open dependency, a future schedule, a project reason, or any combination. It returns to Ready, Next, or In Progress only when every reason is gone. The return home is tied to that transition, not to the priority field disappearing.

Writers that can produce it, and that must move an idea-note task home in the same write:

1. `bob task reconcile`, when the date has arrived and no dependency or project reason remains. This is the ordinary "the deferral came due" path. `bob task reroll` is manual, not part of nightly, so a due priority task does sit in Ready until somebody rerolls it. Home is where that Ready task should sit.
2. The Task Status Cycler option-bracket / `Alt+]` on a `[?]` task, which retires the future schedule so reconcile will not re-block it.
3. `Alt+]` / `Alt+[` on `^prj` when the project reason clears, for residents whose only reason was the project. Idea-note residents are in that set once adjustment 7 is in place.
4. `Ctrl+Enter` and capture close, which recover a dependent that names the closed task and has no other open dependency and no future schedule. Successor offers stay as they are (`decisions:unblocked-tasks-are-offered`). The residence change happens whether or not the offer is picked. Picking still raises Next.
5. A capture link that drops the last prerequisites, when no future schedule remains.
6. A Gmail reply or bounce that lifts the hold, when that hold was the last reason.
7. Space, the Task Card, or capture bringing the scheduled date to today or clearing it.

A roll to a new future date is not an unblock. The task stays parked. A close is not an unblock. The closed block waits for archive and then joins the parent's `done/` file.

## What reconcile must not do to the later file

Status grouping is part of reconcile and of `bob task reroll`. It rewrites `###` groups inside `## Tasks` and it already refuses `done/`. `later/` needs the same exclusion. Otherwise the next reconcile will fold the four priority groups back into one Blocked group and fight the page. The idea-note grouper is a small sibling of that code, owned by the park and roll writers, not by the status grouper.

The vault walker that skips `done/`, `_templates/`, `_generated/`, and `_conflicts` should still **read** `later/`. These tasks are open. Reroll, reconcile, freshness, and the review walk have to see them. Only status grouping and "this is a pomodoro home of its own" skip the directory.

## Proposed glossary strand

The bead asks for this strand. The implementation plan should carry one memory decision defaulting to yes, because the request asks for it in so many words: "As a part of this change, we should add an excellent new glossary memory strand for idea note." A new decisions-web record for the residence rule is worth writing and was not requested. Its memory decision should default to no until a person accepts it. Publish the strand through `/sase_memory_write` and `sase memory init`. Do not hand-edit `AGENTS.md`.

Proposed body, in the voice of the Snoozed Task strand:

> **Idea note.** Also called a later note or later file.
>
> The later-file of one area note or project note. It is where that note's open tasks live while a ladder priority has them scheduled after today. The working note keeps tasks that can be done. The idea note keeps the ones that have been deliberately deferred.
>
> It is not a notebook. `sase_ideas` and the other `*_ideas` notes are notebooks of prose proposals. An idea note is a task residence: `type: "[[idea]]"`, `parent:` the area or project, path `later/<stem>.md`. The source names it with machine-owned `later_tasks:`, the way `done_tasks:` names an archive. The source opts in with authored `later: true`. Without that key, a priority never moves a task.
>
> A task parks when a priority is given or rolled and the rolled date is after today, whatever the writer: capture `%p`, the decay card, the Task Card, Space on the priority mark, a counted batch, or `bob task reroll`. The whole task block moves. `^prj`, nested tasks, fenced examples, and closed tasks do not. A dependency with no priority stays in the working note. A future date with no ladder priority stays. A same-day snooze stays in the working note too: snooze moves a Task Link, not the task.
>
> A parked task comes home when it is unblocked by any method, in that same write. Unblocked means the derived checkbox leaves Blocked. A date arriving, a retired schedule, a cleared dependency, a Gmail reply, and a project unblock all count. A new roll to a future date does not. A close does not: the closed task archives to the parent's `done/` file.
>
> While it is away, the task is still a resident of the parent for project blocking, inherited type, off-clock, and pomodoro home. The working note shows a Later chip with the count. The idea note groups rows by priority label, soonest first.
>
> See `decisions:task-decay-is-one-ladder`, `decisions:projects-block-from-prj-line`, `decisions:unblocked-tasks-resurface-as-ticklers`, and `docs/task-move.md`.

## Contract and tests

No new command. The behavior hangs off writers that already exist, plus the frontmatter key. `docs/props.md` should list `later` as authored and `later_tasks` as derived, owner the park writer, on the `done_tasks` pattern. `docs/projects.md` and `docs/task-move.md` own the residence rule. `docs/task-status-hooks.md` owns the exclusion of `later/` from status grouping and the inclusion of idea-note residents in the project-block rule. An additive preview field for the destination note is not a break. A change to the meaning of an existing JSON field would be, and should be marked `!`. Versions and `CHANGELOG.md` stay on the release train.

The tests that matter:

- Each writer in the table parks a configured note and leaves an unconfigured note untouched.
- A new capture `%p` is born in `later/<stem>.md` with its block id minted there.
- A roll of a task already in the idea note does not scan the vault for link repair and does not change the block id.
- Each unblock writer returns the task, including a date that merely arrived, a cycler schedule retirement, a last dependency, a Gmail lift, and a `^prj` recovery.
- A dependency that clears while the priority date is still future leaves the task parked.
- `^prj` never parks. A fenced example never parks. A nested task never parks.
- A blocked project still blocks its idea-note tasks, and they carry `#prj_is_blocked`.
- Reference `parent:` and agent-note `parent:` follow the block, in the same batch.
- Inherited type and off-clock match the parent, so a park does not move a Task Link for type reasons. The Blocked rule still removes a link under today's open Pomodoros.
- `Ctrl+Z` on a decay step restores the task to the source note.
- Enabling `later: true` parks the current matches in one commit.
- A task closed in the idea note archives to the parent's `done/` file.
- The review walk does not follow an automatic park and does not advance. An interactive unblock focuses the task at home.
- Status grouping does not rewrite idea-note headings.
- Mac capture renders the destination bob already computed.

## What I would not do

- Reuse `sase_ideas.md`, or any notebook, as the task file.
- Move every blocked task, including dependency-blocked ones.
- Park on a timer, or wait for the next 15-minute reconcile, for an interactive priority edit. The row should leave while the gesture is still on screen. Reconcile heals drift. It is not the gesture.
- Follow the cursor into the parking lot during review.
- Add a second move implementation. Both sides already have one, and they already have to stay equal.
- Expect this to speed vault-wide reconcile, or to speed the fenced agent tasks that remain in `sase.md`.

## How Bryan would know it worked

On `sase`, after `later: true` and one reconcile: the working note's blocked badge drops from 98 to the dependency-only rows, a Later chip shows the parked count, and `later/sase.md` holds those tasks grouped by priority. Giving a Ready task a priority, from capture, the decay card, the Task Card, or Space, removes it from `sase.md` immediately. When that date arrives, or when `Alt+]` retires the schedule, the task is back in `sase.md` and the morning review can see it. `sase_ideas.md` is unchanged.
