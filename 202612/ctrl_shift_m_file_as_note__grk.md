# Ctrl+Shift+M should file a note under a heading

> **Research query:** What is the best way to give the Obsidian `Ctrl+Shift+M` keymap every destination the `>` capture syntax already supports, including filing the task under the cursor as a note bullet in an H2 of the same file or another file, creating that H2 when it is missing? Is the request a good idea, and what adjustments does it need? End with one recommended solution.

![Three steps of the move keymap. The first card still moves a task into an area with one Enter. The second card lists headings in the current note and offers New section “Ideas”. The third card previews that the task will be cancelled, its notes copied, and a tombstone left behind, before Enter writes.](ctrl_shift_m_file_as_note__grk_infographic.png)

## Recommendation

Build it on the keymap Bryan already presses, and keep today's one-Enter move.

`Ctrl+Shift+M` opens the same destination card it opens now. Enter on an area or an open project still moves the task, follows it, and parks the review walk. A pinned **This note** row, `#`, and `+` reach the rest of `>`: a heading (created when it is missing), a task, a drawer, a notebook, a record, or a prose section. Those paths copy the task into a note bullet and ask Bob to preview the write before Enter confirms.

The write stays in the engines that already exist. A plain move stays the in-editor move. Every filing goes through `bob task merge`, and every drilled menu comes from `bob capture-complete` on a real `>` draft. The plugin paints rows and consequences. It does not decide what a heading, a notebook, or a reading is.

## Is this a good idea?

Yes. The gap is specific and daily.

`>` can already file `@dev+noodle` under `## Ideas` in `dev`, or under a heading in another note, and it creates the heading in Title Case when nothing matches. The keymap people use while looking at the task cannot. Its picker is "Move tasks to note", its placeholder says "Filter areas and open projects", and `collectTaskMoveDestinations` drops the current file. Same-note task moves are refused on purpose (`move_same_note`). Same-note *filing* is already legal in the merge engine: a source may live in the same note as the destination. The keymap is the missing door.

Putting that door on a new chord would split the habit. Opening the capture panel with `@dev+noodle > ` typed in would also work, and it would still make Bryan finish an address by hand while he is standing on the task. The keymap should finish that address for him.

The dangerous version of the idea is one list where every Enter files and cancels. Today's move keeps the task, repairs its links, stamps it fresh, and follows it. A section merge cancels it, copies a plain title bullet, and leaves a tombstone so old links still resolve. Those are both right, and they need different keys inside the same card.

## Adjustments to the request

| # | Adjustment | Why |
| --- | --- | --- |
| 1 | Enter on an area or open project still **moves**. Filing is `#`, `+`, **This note**, or a note that holds no tasks. | The current card commits on Enter. A second confirmation on every move taxes the path Bryan already trusts. |
| 2 | "Migrate" means the existing **merge**. The source becomes a cancelled tombstone with a Cancel Log pointing at the heading. The heading receives a note bullet. | Links to the task still have to open. Deleting the line would strand them. `glossary:task-merge` is this contract. |
| 3 | Same-file means **file under a heading, into a task, or into a drawer**. A same-note task move stays refused. | `>` to a bare `@dev` from inside `dev` is `move_same_note`. `>` to `@dev#ideas` is a merge, and the engine already allows the source and the heading to share a file. |
| 4 | The sources are the task under the cursor and, with a count, the next N movable tasks. An arbitrary set from several notes stays a capture draft. | `N<Ctrl+Shift+M>` already means "this row and the next N". `@a+x @b+y > @c` remains the way to name tasks that are not neighbours. |
| 5 | `<`, which folds other tasks into a **new** task, stays in capture. | The keymap relocates the task under the cursor. `<` creates a different task. |
| 6 | A reading sent to a heading is **linked and stays open**. The preview says so. | That is the landed `>` rule. Reference sync treats a cancelled reading as abandoned. |
| 7 | Notebooks, records, and prose receive **plain note bullets**. Checkboxes copied into them become plain bullets, and the preview counts them. | `decisions:notebook-routes-write-notes`. Area and project headings keep child checkboxes; the new title line is still a plain note bullet. |
| 8 | An album is a list of records. The key creates a heading and never a record. Prose has headings and no top-level row. | A `>` line cannot carry the fields a new record needs. A prose note holds no tasks until it has a section. |
| 9 | `## Tasks` and the other reserved headings are absent from the heading list. | The section resolver refuses them. The Tasks intake is the move, and the move still refuses the current file. |
| 10 | Inbox routing and the Alt+N destination list stay areas and open projects. | Those gestures relocate a live task. A notebook is a legal filing target and an illegal task home. |
| 11 | Pomodoro-bullet moves and the reference-embed reparent stay on this chord in those contexts. | They already own the key there. This work starts when the cursor is on a movable task. |
| 12 | On mobile, filing shows the existing "merging needs the desktop app" and writes nothing. The move stays as it is. | `api.taskMerge` is desktop-only because it spawns `bob`. |

## The card

One modal, the current filtered picker, three moments. The title tells the truth about the highlighted row: **Move** while Enter keeps the task, **File as a note** when it will not.

### 1. Where

The list opens instantly from the note kinds the plugin already knows. No spawn on an empty query.

| Row | Enter | Other keys |
| --- | --- | --- |
| **This note**, pinned first | Its headings | `#` is the same |
| Area or open project | Move, exactly as today | `#` headings, `+` tasks in that note |
| Notebook | Places: top of the notebook, then its H2s | `#` jumps to the headings |
| Record, or a record matched by name | Places: `## Notes` first, then its other sections | `#` jumps to the sections |
| Prose | Headings only | `#` is the same |
| Album | Its records | `/` in the query does this too |

The footer is `↵ keep as task · # headings · + into a task`. On **This note** the keep-as-task hint is absent, because that move is refused.

The query is also an address, in the capture spelling. `cash` filters notes. `cash#fut` is the heading menu for `cash`. `lab+` is the note-bullet menu for that notebook. A `#` or `+` with no note in front of it means **This note**. `#` is the place sigil capture already uses (`decisions:capture-sigils-say-where-what-how`).

<div id="figure-enter">

```mermaid
---
title: "What does Enter do after Ctrl+Shift+M?"
accTitle: "Enter keeps a task on an area or project and previews every other destination"
accDescr: "Enter on an area or project moves the task. Enter on this note, a notebook, a record, or prose opens a place and then Bob's preview."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 16
    wrappingWidth: 220
---
flowchart TD
  KEY["`**Move chord**<br/>One task, or the next N`"]
  Q{{"`**Which row?**`"}}
  MOVE["`**Area or project**<br/>Enter keeps it a task`"]
  HERE["`**This note**<br/>Headings, created if new`"]
  NOTE["`**Notebook, record, prose**<br/>The place capture uses`"]
  ASK["`**Preview**<br/>Then file the note`"]
  KEY ==> Q
  Q ==>|Enter| MOVE
  Q -.->|Enter| HERE
  Q -.->|Enter| NOTE
  HERE -.-> ASK
  NOTE -.-> ASK
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class KEY,MOVE focus
  class Q decision
  class HERE,NOTE,ASK outcome
  class HERE,NOTE,ASK proposed
```

_Enter on an area or project still moves the task. This note, a notebook, a record, and prose open a place, and Bob previews the filing before it writes._

</div>

Rendered with Mermaid CLI 12.0.0. The SVG is 775×564 px and fits a research page at 84.2%.

### 2. The place

The drill builds one capture draft and asks `bob capture-complete` to finish it:

```text
@dev+noodle > @dev#ideas
```

The cursor is at the end. The source is the task under the cursor. The right-hand side is whatever the card has selected. Bob returns the rows, the create row, the near-miss copy, and `place_menu` where the grammar already sends one (drawers, notebook sections). The plugin renders that copy. It does not invent a second heading matcher.

A typed query with an exact title or slug selects that heading. A query with no match appends **New section “Ideas”**, Title Case, created at the end of the note, which is the merge rule. A near miss selects the existing heading and says "did you mean ## Future Work?" The create row is present and unselected, and its selector is the quoted exact title so the dry-run cannot bind a different heading. `## Tasks`, status groups, and other reserved headings never appear.

Esc returns to Where. A second Esc closes the card and writes nothing.

### 3. The preview

A move has no preview step. A filing does. Enter on a place calls `bob task merge --dry-run` and paints Bob's sentences in the same card, so the eye stays put.

| Dry-run | The band | Enter |
| --- | --- | --- |
| Ordinary source | Amber. Cancels the task, copies N notes, leaves the tombstone, names the heading, and says when the heading will be created. | Writes |
| Reading | Quiet. Stays open, links the reference, notes stay on the task. | Writes |
| Offers | The existing successor-offer picker, before the write. | Writes with the picks |
| Refusal | Bob's message, including "merge into a task so the dependent can wait there" and "open subtasks". | Does nothing |
| Already filed | "Already merged — nothing to do." | Does nothing |

Esc returns to the place list. The band uses `transfer_copy` and `consequences[]`. A count previews every source in one band. One refusal refuses the whole batch.

The success notice is Bob's one-line header. **Undo filing** restores the preimage bytes through the guarded undo notice the Links-stage merge already uses. A mis-file is one click, and the git commit the command also makes is the durable record.

## Where `>` goes on this key

| `>` destination | On the card | Verb |
| --- | --- | --- |
| `@cash`, `@proj` | Enter on that row | Move. Identity kept. Current file refused. |
| `@dev#ideas` | **This note** or `#`, then the heading or **New section** | Merge into the H2. Create it when missing. |
| `@proj+id` | `+`, then the task | Merge into that task as a requirement. |
| `@proj+id#drawer` | `+`, then `#` on the task | Merge into the drawer. Create it when missing. On `^prj` the drawer is an H2. |
| `@album/record` | The record, `## Notes` first | Merge into the record's notes. |
| `@album/record#section` | The record, then the section | Merge. Create the section when missing. |
| `@notebook` | The notebook, **Top** | Merge as a top-level note with `[created::…]`. |
| `@notebook#section` | The notebook, then the H2 | Merge. Create the H2 when missing. |
| `@notebook+note` | `+` on the notebook | Merge beneath that note bullet. No stamp. |
| `@prose#section` | The prose note, then a heading | Merge. Create the heading when missing. |

A task with no block id can still move. Filing needs a locator (`note:block-id`), so the card runs the existing new-block-id prompt and then the preview. It does not mint an id silently inside the picker.

## After it lands

`decisions:task-move-never-advances-the-walk` stands for moves: the caret follows the task, and the next `]s` / `[s` resumes at the neighbour. Filing extends that decision to the second verb. It does not reuse the Links-stage settle, which completes the walk the way a cancel does. Here Bryan asked to put the material somewhere and keep working on it.

| Verb | Caret | Walk | Back / forward |
| --- | --- | --- | --- |
| Move | The task in its new note | Parked on the pre-write neighbour | `Ctrl+O` source seam, `Ctrl+I` the task. Unchanged. |
| Merge | The new note bullet (`target.line` when Bob reports one) | Parked on that same neighbour | `Ctrl+O` the tombstone, `Ctrl+I` the new bullet |
| Reading link | The new link bullet | Parked | `Ctrl+O` the task, which is still open |

The neighbour is snapshotted before the write. A merge rewrites the source line to `[-]`, and the walk finds rows by path and original line text. Looking up the old line after the cancel would miss it.

A notebook's top-level filing omits `target.line`. The caret then goes to the new title bullet by the title Bob reports.

<div id="figure-land">

```mermaid
---
title: "After the key lands, does review advance?"
accTitle: "The review walk stays parked and the caret follows the landing"
accDescr: "A move follows the task. A merge follows the new note. A reading follows the new link. The walk stays parked in every case."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 16
    wrappingWidth: 220
---
flowchart TD
  Q{{"`**Which verb?**`"}}
  MV["`**Move**<br/>Follow the task`"]
  MG["`**Merge**<br/>Follow the new note`"]
  RD["`**Reading**<br/>Follow the new link`"]
  PK["`**Walk stays parked**<br/>Next review resumes next door`"]
  Q ==>|Task kept| MV
  Q -.->|Task cancelled| MG
  Q -.->|Task stays open| RD
  MV ==> PK
  MG -.-> PK
  RD -.-> PK
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class Q decision
  class MV,PK focus
  class MG,RD outcome
  class MG,RD proposed
```

_Review stays parked. The caret follows the task, the new note bullet, or the new reading link._

</div>

Rendered with Mermaid CLI 12.0.0. The SVG is 626×476 px and fits a research page at 100%.

The plan should record that extension beside `decisions:task-move-never-advances-the-walk`. Reopen it if Bryan finds he wanted the tombstone, or wanted the walk to advance, after filing.

## What I would build differently

Three approaches lose.

**A capture draft, prefilled.** It is the thin-client ideal taken one step too far. The panel is how a `>` line that names several distant sources should be written. For the task under the cursor it adds a mode change and an address Bryan can already see. Keep capture as the escape hatch. Give the keymap a card.

**A second chord.** It protects the move by hiding the new verb. The request is that this key can file the task. A footer and a preview protect the move more honestly than a chord nobody remembers.

**A JavaScript merge.** The Links stage already refused this. `plan_task_merge` is the planner for capture `>`, `bob task merge`, and relation labels. A plugin twin would drift the moment readings, notebooks, or heading creation change. `decisions:mac-capture-is-a-thin-client` is about the Mac app, and the same cost applies here: one semantic implementation.

## Seams for the implementer

The current card is `TaskMoveDestinationPickerModal` in `plugins/bob-navigation-hotkeys/src/200-filtered-picker-modals.js`. Enter calls `commitTaskMoveSession`. Destinations come from `collectTaskMoveDestinations` in `240-cancel-and-lanes.js`, which keeps areas and open projects and drops the source path. That function stays the move list.

`api.taskMerge` in `plugins/bob-ledger-tools/src/174-plugin-task-merge-api.js` can preview and apply only `note:block-id` into another task. It never passes `-s` or `--drawer`, and a note without a block id is "Merging needs source tasks and one target task." Relation labels in `429a-relation-merge-commit.js` are the pattern to copy: dry-run, `taskMergePreviewSummary`, the successor-offer picker, apply, then `showGuardedUndoNotice`. Extend that API so a heading, a drawer, a record, a notebook, and a notebook note are legal `-i` targets, and leave the existing task-into-task call alone.

`docs/reference/plugins/notebook-gestures.md` says this key never offers a notebook, because a notebook holds no tasks. After this work the move verb still never does. The filing verb does. Inbox routing still does not. That sentence needs the distinction.

## Evidence and limits

I read the landed contract, the plugin, and the prior design for `>`. I did not run a merge against the vault, and I did not re-count how often headings are used.

- `docs/capture.md`, "Moving and merging tasks with `>`", including the destination tables and grammar 62.
- `docs/task-merge.md` §§1–4 and the command in §9. Same-note sources are allowed. `## Tasks` is not a section. Readings are linked. Record, notebook, and prose copies drop checkboxes.
- `docs/task-move.md`. Bare area and project moves, and `move_same_note`.
- `docs/reference/plugins/bob-navigation-hotkeys.md`. The chord moves, parks the walk, and lists areas and open projects.
- `decisions:task-move-never-advances-the-walk`, `decisions:notebook-routes-write-notes`, `decisions:task-block-anatomy`, `decisions:capture-sigils-say-where-what-how`, `decisions:mac-capture-is-a-thin-client`.
- `research:202612/transfer_tasks_into_notes/transfer_tasks_into_notes.md`, which shipped the destinations this key should now reach and said the Obsidian follow-up should call `bob task merge`.
- Plugin: the move picker, `collectTaskMoveDestinations`, `api.taskMerge`, and the relation-merge preview, offer picker, undo notice, and walk settle.

## The decision

Keep `Ctrl+Shift+M` as the place a task goes.

Enter on an area or an open project moves it, in one keystroke, and the walk stays parked. **This note**, `#`, and `+` file it as a note bullet under a heading, into a task or drawer, or into a notebook, record, or prose section. A missing heading is created. Bob previews every filing, including a same-file heading, and Enter confirms. The plugin draws the card. `bob capture-complete` names the rows. `bob task merge` writes them. The caret follows the new bullet, and the next review step resumes next door.
