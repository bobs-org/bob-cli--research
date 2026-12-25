# Let Ctrl+Shift+M file a task as a note

**Consolidated design for bob-cli-16l (`bob.md#^better-ctrl-shift-m`), 25 December 2026.**
Merges four independent reports with new checks of my own.

## Verdict

**Build it.** Keep the key, keep today's instant move, and add one idea: press `#` to file the
task under a heading.

> `Ctrl+Shift+M`, `#ideas`, Enter. The task becomes a bullet under `## Ideas` in this note, and
> the heading is created if it isn't there.

The engine already exists. `bob task merge` has reached every `>` destination since
bob-cli-152, so most of the work is a picker. Two things come first:

1. **`bob task merge` has bugs this key would expose.** One leaves the filed task linked in
   Today. Another creates headings with the wrong capitals.
2. **37% of your open tasks have no block ID** (262 of about 700), and merging refuses them.
   They don't need one to become a note, so Bob should stop asking.

## Is this a good idea?

**Yes, for headings.** You decide where a task belongs while looking at it, and that happens in
Obsidian. Today you have to open capture and type the task's address and the destination's.

**I'm less sure about "all of the functionality".** Your notes hold about 31 merges into tasks.
The reports found no real merge into a section, and none into a drawer. Headings earn their
place because you asked for them by name. The other destinations are worth having only because
one list makes them cheap. If one needs special code, cut it.

## Changes to the request

| # | Change | Why |
| --- | --- | --- |
| 1 | **The original task stays, cancelled**, with a link to its new home. | That is what `>` does. Nothing is lost, and old links still open. |
| 2 | **Reading tasks are linked and stay open.** | Also what `>` does. Cancelling one records that you gave up on the reading. |
| 3 | **"Another file" means areas, projects, notebooks, prose notes and records.** | Bob refuses reference, daily and untyped notes. Nearly all your open tasks live in an area or project, so "the same file" works. |
| 4 | **Match the destinations, not the typing.** The source is the task under the cursor, plus a count. | Gathering tasks from several notes is what capture is for. |
| 5 | **`<` stays out.** | It creates a new task. This key sends an existing one. |
| 6 | **Filing needs the desktop app.** Moves still work on mobile. | Filing runs `bob`. |

Change 3 is the one most worth your veto.

## The design

### One key, one box

The command becomes **Send task to…**, because "move" is no longer always true. Its ID and
hotkey stay the same.

| You type | Enter does this |
| --- | --- |
| `sase` | Moves the task there, exactly as today |
| `#ideas` | Files it under `## Ideas` in **this note** |
| `sase#ideas` | Files it under `## Ideas` in `sase` |
| `dev_ideas` | Adds a note to that notebook |
| `question/disk` | Adds a note to that record |
| `sase+upg` | Merges it into that task, as `>` does |

Three rules cover the keyboard:

- **Enter does what the highlighted row says.** Every row names its outcome.
- **`#` or Tab looks inside the highlighted note.** With an empty box, `#` means this note.
  An exact name wins over the highlight, so `dev#` always means `dev`.
- **Backspace on an empty box, or Esc, goes back one step.** Esc on the first screen closes.
  `Ctrl+[` and `q` follow Esc as they do elsewhere.

### What you see

```text
+--------------------------------------------------------------+
|  Send task to…                                               |
|  Try the noodle place · 2 notes                              |
|  > dev                  type # for a section in this note    |
+--------------------------------------------------------------+
|  STAYS A TASK                                                |
|  [dev_plex_hack_patch   WIP                          move ]  |
|  BECOMES A NOTE                                              |
|   dev                   this note          pick a section >  |
|   dev_ideas             Notebook                     note    |
|   dev_tools             Notebook                     note    |
+--------------------------------------------------------------+
|  Enter move     # sections     + tasks     Esc close         |
+--------------------------------------------------------------+
```

After `#ideas`:

```text
+--------------------------------------------------------------+
|  Send task to…                                               |
|  Try the noodle place · 2 notes                              |
|  [ dev > section ]  ideas                                    |
+--------------------------------------------------------------+
|  [+ Ideas                                    new section  ]  |
+--------------------------------------------------------------+
|  ## Ideas                                                    |
|  - Try the noodle place                                      |
|      - 2 notes copied                                        |
|  The task here is cancelled and links to the note.           |
+--------------------------------------------------------------+
|  Enter file it     Backspace back     Esc back               |
+--------------------------------------------------------------+
```

- **Today's rows stay first**, so your habits keep working. One report tested 155 name prefixes
  against your vault. Mixing in other note types changed the top match for 13 of them. Listing
  those types afterwards changed none.
- **The row shows the exact heading Bob will write.** Lowercase text becomes Title Case, as in
  capture. If you type any capital, your spelling is kept.
- **A near miss offers both.** Typing `futur` puts **Future Work** first and an exact `futur`
  below it, so a typo can't quietly create a second heading.
- **A note with no sections suggests your usual ones**, Future Work and Notes. 22 of your 50
  open projects have no section besides Tasks.
- **The strip shows the real result** from a dry run, including any refusal. Typing never waits
  for it.
- **It should look like the pickers you have.** Reuse their styling, and the purple that merges
  already use for "becomes a note".

### When Enter asks twice

One Enter is enough when the row told you everything. Enter asks once more only if:

- you are filing two or more tasks,
- filing has another effect worth knowing, such as stopping an agent or re-pointing a task that
  waits on this one, or
- Bob offers a task to take its place in Today.

Ctrl+Shift+L merges already ask again for two or more tasks. If you press Enter before the
preview arrives, the picker says "Checking…", then files the task only if nothing above applies.

### After Enter

| | Move | File as a note |
| --- | --- | --- |
| Speed | Instant | About 1.7 s, showing "Filing…"; stays open if refused |
| Original | Leaves the note | Cancelled in place |
| Cursor | Follows the task | Follows to the new bullet |
| `]s` review | Pauses; resumes at the next row | Same. A linked reading is still due, so review returns to it. |
| Way back | `Ctrl+O` | `Ctrl+O`, plus an **Undo** button |

A count such as `3 Ctrl+Shift+M` files all four tasks or none.

About 9% of the tasks this key can move today would be refused for a section, because they
repeat or because other tasks wait on them. The refusals are right. For the second kind, Bob
already suggests merging into a task instead.

## Fix these first

I reproduced the first four in scratch vaults with bob `0.10.0+253.g5284715`. The merge code is
unchanged since.

| Problem | What happens | Fix |
| --- | --- | --- |
| **The filed task stays linked in Today** | Into a task: 1 link removed. Into a section or notebook: 0. The next reconcile removes it, though the contract says reconcile has nothing left to do. `>` in capture does the same. | Remove the link in the same write. |
| **Exact headings come out wrong** | In an area, `-s 'ideas for iOS'` writes `## Ideas For Ios`, and `-s '"Future"'` writes the quotes into the heading. Capture gets both right. | Honour quoted titles in every note type. The picker always sends the title its row shows. |
| **The reported line is wrong** | Bob reported line 14. The heading was at 18 and the bullet at 25. A notebook's top level reports none. | Report where the bullet and the cancelled original ended up in the final text. |
| **Notes can land under a subheading** | If `## Future Work` contains `### Hidden`, the bullet goes under Hidden. Plain capture puts it above. | Match plain capture. None of your sections has a subheading today, so this is cheap to fix now. |
| **Undo misses Today** | From the code: Ctrl+Shift+L's Undo saves only the source and target notes, so a removed Today link never comes back. This affects you now. | Have Bob list every file it will change, as `bob task relate` already does, and restore them all or none. |

A smaller one: `bob task merge` ignores a custom `merge_labels` setting. Yours is the default,
so nothing is wrong today.

**Fix the first and last rows even if you build nothing else.**

## Where the reports disagreed

| Question | Positions | Decision |
| --- | --- | --- |
| Confirm every filing? | cdx, grk: always. cld: never. gem: only for batches or warnings. | **Only when there is something to add.** You asked for this to be easy, the row names the outcome, and Undo is there. |
| Tasks with no block ID? | cld: add one silently. Others: prompt. | **Neither, for notes.** Nothing links back to the original, so it needs no ID. Merging into a task does need one, so that keeps the pre-filled prompt you asked for in bob-cli-vu. |
| Where do rows come from? | gem: Obsidian's memory, because Bob took 568 ms. cld: Bob, because it took 20 ms. | **Both.** They timed different lists. I got 620–750 ms for all notes and 20–75 ms inside one note. List notes from Obsidian and their contents from Bob. |
| Which engine writes? | cdx: a new `bob task transfer`. Others: extend `bob task merge`. | **Extend it.** Capture shares the same planner, so these fixes also repair `>` and Ctrl+Shift+L. |
| Pin "this note" at the top? | grk, gem: yes. cdx: beside the list. cld: among the notes. | **No pin.** It would change what Enter does today. The hint in the box teaches `#`. |
| Shift+Enter to file and stay put? | gem: yes. | **No.** `decisions:task-move-never-advances-the-walk` already rejected staying put and a per-press switch. |
| Add more source tasks inside the picker? | cdx: yes. | **No.** See change 4. |

## Recommended solution

**1. Repair bob (bob-cli).** Make the fixes above, each with a test. Also:

- Accept tasks with no ID, using the `note@hex8` key that `bob agents` already takes. For note
  destinations, write no ID.
- Add to the JSON: the final lines, every planned file with before and after hashes, and a
  one-line summary to display.

**2. Ship the picker (bob-plugins).** Grouped rows, `#` and Tab, the create row, the strip and
Undo. Cover sections, notebooks, prose notes and records. This delivers what you asked for by
name.

**3. Add tasks and drawers**, plus filing from a project's own `^prj` task, which the key
refuses today. Same list, same write. Cut this step first if it needs special cases, since
Ctrl+Shift+L already merges into tasks.

**4. Update the docs and record the decision.** Moves stay in the plugin, everything else goes
through `bob task merge`, filing pauses review, and new destinations rank after moves.

### Done when

- For every prefix that matches today, the top row and what Enter does are unchanged.
- `#`, a new name, Enter creates the heading in this note and leaves the cursor on the bullet,
  including for a task with no ID, which gains none.
- A task linked in Today leaves Today, and `bob task reconcile` then finds nothing to do.
- Undo restores every changed file exactly, or refuses and names the file that changed since.
- A refused task leaves the picker open, says why, and writes nothing.
- A second Enter during "Filing…" does nothing.
- With an older bob, or on mobile, moves still work and note rows say what is missing.

### For the planner

- **Picker:** `TaskMoveDestinationPickerModal` in `200-filtered-picker-modals.js`, opened from
  `640-plugin-notes-and-task-move.js`. It closes before committing; filing must keep it open.
  Leave `collectTaskMoveDestinations` alone. Pomodoro moves, reference embeds and inbox routing
  also stay as they are.
- **Rows inside a note:** `bob capture-complete` on a `>` draft returns the heading, its outcome
  text and a `creates` flag. The source need not exist, so tasks with no ID work. Sending the
  typed text in quotes (`#"futur"`) already returns both near-miss rows, Future Work and an
  exact `futur`. Without the closing quote, Bob returns nothing.
- **Merge call:** extend `174-plugin-task-merge-api.js`, keeping today's calls working. Pass
  `-r 10`: the plugin gives up after 20 s, but Bob retries for up to 60 s.
- **Previews:** run one at a time, and only while the notes involved are already saved.
  Otherwise save on Enter, so moving through rows never writes a file.
- **Reuse:** `relationMoveBuildUndoRestores` (`429b`) for Undo, `reqCloseStableTaskKey` (`699`)
  for the key, and `537-plugin-review-move-park.js` for review.
- **Bob:** `merge_container` in `task_merge/command.rs` tests the wrong argument for quotes.
  `apply_retirement` in `retirement.rs` cancels the line before calling `cancel_source`, which
  is the likely cause of the Today bug. `section_container` in `containers.rs` picks the line.
- **Order:** bob must ship first, on its daily release. The plugin should check for the new
  fields rather than a version.
- **Unproven:** the planner tracks every source by block ID, so supporting tasks without one may
  reach further than it looks. If it does, fall back to the pre-filled prompt, which costs one
  extra Enter.

## Questions for you

| Question | My default |
| --- | --- |
| Should reference, daily or untyped notes be allowed? | **No.** It can be added later, mostly in bob. |
| Is one Enter enough for a single, ordinary task? | **Yes** |
| Should a task with no ID stay without one after filing? | **Yes** |
| Should the cursor follow a task that became a note? | **Yes**, so the key always behaves one way. |
| Is about 1.7 s acceptable for filing? | **Yes.** If it grates, speed up bob rather than write a second engine. |

## Evidence and limits

**Checked for this report:** the first four bugs, completion rows and times, and dry-run times
(about 1.0 s into a section, 1.5–1.7 s into a task). I also counted tasks, IDs, refusals and
headings with read-only scans of your vault. I read the plugin code for Undo, confirmation and
review.

**Taken from the reports:** the 1.7 s filing time, the 155-prefix test, the count of past
merges, and the projects without sections (all cld); the custom label probe (cdx).

**Not tested by anyone:** Obsidian itself, speed on your Mac, and merging a task with no ID. All
times are from apollo, which was busy when I measured. I wrote nothing to your vault.

**Governing decisions:** `decisions:task-move-never-advances-the-walk`,
`decisions:reference-parent-is-projected-eagerly` (why moves stay in the plugin),
`decisions:notebook-routes-write-notes`, `decisions:prose-notes-are-owned-prose`,
`decisions:q-and-ctrl-bracket-mirror-esc`,
`decisions:task-pickers-toggle-closed-with-cmd-x`,
`decisions:capture-keystrokes-have-latency-budgets`,
`decisions:bob-cli-releases-ride-a-daily-train`.

**Source reports**, in this directory: `__cdx` (edge cases, failure handling, test list),
`__cld` (ranking test, bug evidence), `__grk` (destination table, where the cursor lands),
`__gem` (stage-by-stage keys, visual detail). Earlier design:
`research:202612/transfer_tasks_into_notes/transfer_tasks_into_notes__final.md`.
