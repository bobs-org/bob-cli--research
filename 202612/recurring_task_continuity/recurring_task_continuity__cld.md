# Better recurring tasks: carry the recipe, keep the record, link the last record

*Research for `^better-recur` in `~/bob/bob.md` · researcher cld · 2026-12-16*

## 0. The answer in one screen

**Build it, but not as written.** The vault shows the need clearly. Bryan has **24 open
recurring tasks, and none has a single child line or a `^id`**. Of **1,579 closed
occurrences, 3** have children. Anything typed under a recurring task disappears into
`done/` at the next completion, so Bryan has stopped putting anything there. Instead,
**14 of the 24 titles run 165–470 characters**: step lists, `run:` chips, and `copy[…]`
templates crammed into the title line (for example **Morning review** and **Bank**).
That is a recipe with nowhere to live.

Taken literally, the two requirements go wrong:

- **"Preserve task anatomy"** as *copy every child forward* would drag notes, logs, and
  Gmail wires across occurrences forever.
- **"Auto-link to previously completed task"** as *link every occurrence* would mint
  roughly 4,300 ids and links a year (11.7 recurring closes a day) that point at bare
  lines. 99.8% of past occurrences hold nothing to read.

The recommended design splits every closed occurrence in two:

| Part | What it is | At completion |
| --- | --- | --- |
| **Recipe** | requirements (steps) and one `**Pinned**` drawer (standing notes) | moves to the next occurrence |
| **Record** | notes, logs, wires, prerequisites, skipped steps | stays with the closed occurrence |
| **`repeats` link** | a Task Relation on the live occurrence | points at the latest occurrence that left a record |

Three reliability gaps surfaced along the way, and the design closes them:

- **R1.** A Task Link, transclusion, or Pomodoro close of a recurring task writes `[x]`
  with no next occurrence, so the series ends silently.
- **R2.** Cancelling a recurring task ends the series, because Tasks only spawns on Done.
  Bob's notices claim the next occurrence "is handled".
- **R3.** Ids minted on recurring occurrences reuse one slug and will collide inside
  `done/`.

**Architecture:**

- Obsidian Tasks stays the date engine.
- Bob asks Tasks for the next occurrence's bytes (`apiV1.executeToggleTaskDoneCommand`).
- One **carry planner** routes rows by their anatomy role: Rust is the authority, with a
  task-status-cycler twin on shared vectors.
- The result lands as **one write with one undo**.
- A strict hooks backstop repairs unmanaged closes, and anything it cannot pair is
  reported, never guessed.

## 1. The task as written

```markdown
- [*] #task Add much better support for recurring tasks! … [priority:: medium] ^better-recur
	- 🪢 **LINKED FROM:** [[#^recur-task-anatomy]] (merged into)
	- [ ] Auto-link to previously completed task!
	- [ ] Preserve task anatomy for recurring tasks! [💡](…Keep…) [created_at:: 2026-12-16T09:08]
	- **Notes**
		- *2026-12-16 08:33* — Support for pinned sub-bullets has been delegated to [[bob#^recur-task-anatomy]] (merged back into this task)!
```

**History.**

- Until this morning the task held two loose notes: "Support pinned sub-bullets!" and
  "Auto-link to previously completed task!".
- A Keep capture on 2026-12-15 16:39 became `^recur-task-anatomy` ("Preserve task anatomy
  for recurring tasks!"). Vault commit `e76d2065d` (08:31) linked it, and `729b02bce`
  (08:32) delegated pinned sub-bullets to it.
- At 09:08 it was merged back as a requirement.

So the two asks are **pinned sub-bullets / preserved anatomy** and **a link to the
previous completed occurrence**.

The idea was already deferred to this task once. The requirements design said:

> Recurring owners may hold reqs, but the card skips them in v1; per-occurrence reqs
> ride `^better-recur`'s pinned sub-bullets.

(`research:202611/task_reqs_design/task_reqs_design__final.md` §5.5, row A13.)

## 2. How recurrence works today

| Fact | Evidence |
| --- | --- |
| Obsidian Tasks **8.7.0** generates occurrences. Settings: dataview format, `recurrenceOnNextLine: false` (the next occurrence goes **above**), `removeScheduledDateOnRecurrence: false`. | `~/bob/.obsidian/plugins/obsidian-tasks-plugin/{manifest,data}.json` |
| `createNextOccurrence` clones the task and blanks `blockLink`, `id`, and `dependsOn`. It sets a new `createdDate` and clears the done and cancelled dates. Inline fields in the description (`[fresh::]`, `[keeps::]`, …) are copied. | installed bundle `main.js` |
| **Tasks spawns only on Done.** `handleNewStatus` returns just the changed task unless the new status `isCompleted()`, which means `type === "DONE"`. A cancel never spawns. | installed bundle |
| Tasks replaces the one line with two (next, then closed). The indented children follow the second line, so **every child stays with the closed occurrence** and the new one is bare. | same; vault census §3 |
| Bob's managed closes (Ctrl+Enter, Alt+]/[ cycling, `completeTaskAtCursor`, the walk's PRE/POST close) run `obsidian-tasks-plugin:set-status-symbol-to-<sym>`. Bob then patches lines in **separate undo steps**: `[closed_at::]` on the closed row, `closed_at` stripped from the spawn, freshness, then settle. | bob-plugins `task-status-cycler/src/180-plugin-editor-edits.js:337-376`, `199f-tasks-command-instants.js` ("its own edit (a separate undo step…)") |
| bob-cli never spawns. It refuses recurring rows everywhere and tells Bryan to "complete it in Obsidian so Tasks writes the next one". The refusals cover capture completion, relation cancel/complete/merge labels, merge sources, and restore. | `docs/capture.md` §4330, `docs/task-relations.md` §17–§21, `docs/task-merge.md` (`merge_source_recurring`), `docs/task-archive.md:449` |
| Due recurring rows walk in their own RECURRING tier and are never stamped. | `decisions:recurring-occurrences-walk-when-due` |
| The nightly `bob task archive` keeps 7 days or 10 closed roots per note and moves the rest to `done/`, with link repair. It **holds** a root that has an open `#task` descendant. It flags `duplicate_block_id_in_done`. | `docs/task-archive.md` |
| Every child line already has exactly one role: subtask, req, drawer, managed link, wire, log, or note. Rust owns the classifier and plugin twins copy its vectors. | `decisions:task-block-anatomy`, `docs/task-anatomy.md` |

## 3. What the vault says

The census was read-only, over every `.md` outside dot, `_conflicts`, `_generated`, and
`_templates` folders.

| Measure | Value |
| --- | --- |
| Open recurring tasks | 24 (21 in `gtd_daily.md`, 2 in `recur.md`, 1 in `dev.md`) |
| …with any child line | **0** |
| …with a `^id` | **0** |
| Closed recurring occurrences | 1,579 |
| …with any child line | **3** (two notes and one superseded-by mirror) |
| Recurring closes, Nov–Dec 2026 | 538 over 46 days, **11.7 per day** |
| Rules in use | `every day when done` ×14, `every week on Monday when done` ×3, plus monthly, 28-day, quarterly, and yearly rules |
| Open titles over 160 characters | **14 of 24** (max 470) |

The long titles are recipes in disguise:

- **Quarterly review**: 470 characters.
- **Morning review**: 467 characters and a seven-clause procedure.
- **Weekly review**: 410 characters.
- **Bank**: 285 characters and six `·`-separated steps.
- **Email Jenika for new meds**: a thread link plus a `copy[template]` chip.

The three closed occurrences with children are telling. Two of them,
"Re-evaluate if this is really needed?" and "Kelly did this a few weeks ago!", are the
kind of note Bryan *would* want to see again next time. Both went to `done/`
and were never seen again.

**Verdict:** the problem is real and is shaping behavior today.

## 4. Reliability gaps found along the way

**R1. Link-based closes silently end a series** (confirmed by code reading, not
reproduced live).

These close paths write the bytes themselves through `rewriteTaskLineForLocalFallback`,
which has no recurring guard and never asks Tasks for a next occurrence
(`task-status-cycler/src/050-picker-and-links.js:566-597`):

- Ctrl+Enter on a Task Link (`161-plugin-completion-links.js`)
- transcluded closes
- Pomodoro linked-tree closes (`170-plugin-pomodoro.js`)
- every row after the first in a counted cycle range
- the fallback used when the Tasks command is missing

The walk's own RECURRING notice teaches "Ctrl+Shift+Enter today", which puts exactly
such a Task Link under today's Pomodoro. Today only `closed_at` is skipped on recurring
lines there (`022-task-close-fields-twin.js:84`).

**R2. Cancel ends the series, but the copy says otherwise.**

- Tasks 8.7 never spawns on `[-]` (§2).
- Four nav refusals say *"Recurring tasks are cancelled with Obsidian Tasks so the next
  occurrence is handled"*: `bob-navigation-hotkeys/src/240-cancel-and-lanes.js:111`,
  `040-priority-roll.js:151`, `241-relation-cancel-effects.js:117`,
  `540-plugin-decay-picker-and-cancel.js:817`.
- Alt+] cycling to `-` on a recurring row quietly ends the chore.
- There is no honest way to skip one occurrence. Bryan either fakes a completion or
  reschedules.

**R3. Occurrence ids are slug-minted per note, so archived occurrences will collide.**

- `mint_block_id` checks only the owning note's ids (`src/native/capture_block_ids.rs:1017`;
  callers build `used` from the note, e.g. `src/native/capture/blocks_mirror.rs:265-280`).
- Tasks blanks the spawn's id. So after the archive moves `^pay-kelly-salary` out of
  `recur.md`, the next mint on that series returns `^pay-kelly-salary` again.
- `done/recur_done.md` then holds two copies of one anchor (`duplicate_block_id_in_done`),
  and inbound links become ambiguous.
- This is latent: no open recurring task has an id today. Any feature that links
  occurrences turns it on, so it must ship with a fix.

**R4. A recurring close takes several undos.** The Tasks write, the `closed_at`
follow-up, the freshness follow-up, and settle are separate undo steps. Adding a carry as
yet another follow-up would make the undo story worse.

## 5. Critique: is this a good idea?

**Yes.** Recurring tasks are Bob's most frequent closes, about 12 a day. They are also
the only tasks that cannot hold structure, which is why their titles have become
paragraphs. The prior requirements work assumed this task would land.

**But the plan as phrased is underspecified in three ways that matter.**

1. **"Task anatomy" is not one thing.** Under `decisions:task-block-anatomy`, a block
   mixes three kinds of rows:
   - rows that describe the chore: steps (reqs) and standing instructions;
   - rows that describe one occurrence: notes, Work/Schedule/Cancel logs, Gmail wires,
     prerequisites, a dropped step's Cancel Log;
   - generated mirrors.

   Preserving all of it duplicates history: Schedule Logs accumulate forever, a wire
   watches last month's thread, and a satisfied `DEPENDS ON` re-blocks the chore.
   Preserving none of it is today's bug. **The design must route by role.**
2. **"Link the previous completed task" is mostly noise if unconditional.** The census
   says 99.8% of occurrences leave nothing behind. A link is worth writing when there is
   something to read.
3. **Bolting a carry onto the existing "Tasks command, then follow-up edits" path
   inherits R1–R4.** The carry must go wherever a recurring close goes, in one write.

**Would I take a different approach?** I keep the goal and change the frame: from
"preserve the anatomy" to **"the recipe travels, the record stays, and the live
occurrence points at the last record."** I would *not* replace Obsidian Tasks as the
date engine now (see §9, "Bob owns recurrence"). The Tasks API that returns its bytes
makes Bob the single writer without re-implementing `every 3 months on the 1st Monday`.

## 6. The design

### 6.1 Vocabulary (proposed glossary terms)

- **Recurring recipe**: what every occurrence of a recurring task starts with. That is its
  requirements, its `**Pinned**` drawer, and its `repeats` pointer.
- **Occurrence record**: what a closed occurrence keeps. That is everything else.
- **Repeats link**: a Task Relation `repeats` from the live occurrence to the most recent
  occurrence that kept a record.

### 6.2 Routing by anatomy role

This rule is deterministic and uses Bob's existing classifier. It never inspects prose
to guess intent.

| Role (classifier kind) | At completion | Why |
| --- | --- | --- |
| **req** subtree, untouched (`[ ]`, the normal "met with owner" state) | **moves** to the next occurrence | Steps recur. A req is already met-or-moot with its owner (`decisions:task-reqs-are-met-with-their-task`), so its next instance starts open with no write. |
| **req** subtree containing a drop `[-]` or carry `[>]` | the original **stays** as record; a reset copy **moves** | *Drop means skip this time. Deleting the line removes the step from the recipe.* |
| **drawer** with key `PINNED` | **moves** | Bryan's "pinned sub-bullets", made explicit (§6.3). |
| any other **drawer**, including `**Notes**` | **stays** | It is the occurrence's journal, and the repeats link keeps it one hop away. |
| loose **note** (implicit Notes on a req-less task) | **stays** | Same reason. |
| open **subtask** (`#task` child) | **moves** | It is live work. Left behind, the archive would hold the root (`open_subtask`). |
| closed **subtask** | **stays** | It is part of the record. |
| Gmail **wire** | **stays** | It watches that occurrence's thread. |
| `DEPENDS ON`, `BLOCKS`, `MOVED` | **stay** | They concerned that occurrence. Tasks already blanks `dependsOn` on the spawn. |
| `LINKS` entries with other labels | **stay** | "Relations are history" (`docs/task-relations.md` §2). |
| `LINKS` `repeats` entry | moved or re-pointed (§6.4) | It is the pointer to the last record. |
| `LINKED FROM` | **stays** | Generated; reconcile owns it. |
| logs (Cancel, Schedule, Work, Rotten, Reopen) | **stay** | They are minute-stamped history of that occurrence. |

**Copy hygiene.**

- Copies and moved rows never duplicate a `^id`. A moved row keeps its id; a reset copy
  drops it.
- Copies carry no req `[created_at::]`. Req minutes already stay plain under recurring
  owners (`docs/task-requirements.md`, `decisions:requirements-carry-their-birth-minute`).

**Placement.** Carried rows land in the tidy zone order: links, then reqs, then authored
rows (open subtasks), then drawers. Bob's writers already follow that order.

### 6.3 Pinning

**Representation.** A `- **Pinned**` drawer on the recurring task:

- Its identity key is `PINNED`, with the title kept verbatim (`decisions:drawers-keep-their-names`).
- It holds standing notes such as amounts, links, templates, and "how to" text.
- It is the one drawer that travels.
- On a non-recurring task it is an ordinary drawer with no special meaning.

**Three ways in, two of them free today:**

1. Type it.
2. In capture, `@note+id#pinned` already routes notes into a drawer and creates it on
   demand (the Task Drawer glossary entry).
3. **New: a Pin / Unpin gesture** on a note row of a recurring owner, offered in the Task
   Card and Command Mode. It moves the note and its subtree into `**Pinned**` (creating
   the drawer) or back out to the Notes home. On a non-recurring owner it refuses with
   *"Pinned notes only travel with recurring tasks"*.

**Why a drawer, not a per-line 📌 or `#pin`:**

- The anatomy registry is closed. A new attribute needs grammar, vectors in Rust and every
  twin, and a mark.
- A drawer already has capture routing, tidy placement, promotion to an H2, and a Mac
  rendering.
- It groups the standing material visibly, and with plugins off it reads as plain English.

The cost is that pinning moves the note rather than flagging it in place. I think that
cost is right: a note that will be there every time belongs together with the others.

**Display (optional polish).** On a recurring owner, the Pinned drawer's tray mark gets a
small stroke pin from the existing glyph family. This follows the anatomy marker grammar:
display only, identity by shape, bytes unchanged.

### 6.4 The `repeats` link

**Rule.** At each completion, after the routing in §6.2:

- **The closed occurrence kept any record row.** Mint its id if it lacks one (§6.5). Then
  give the next occurrence `🪢 **LINKS:** repeats [[…#^that-id]]`, replacing any older
  `repeats` entry it inherited.
- **It kept nothing.** Its own `repeats` entry, if any, moves forward unchanged. The
  closed line stays a single bare line with no id.

The live occurrence therefore always points at **the latest occurrence with something to
read**. Records chain backward through `done/`, each pointing at the previous one.
Bare daily chores ("Brush teeth") never gain an id or a link line.

**Mechanics: all existing relation machinery.**

- **Label.** The label is `repeats`, configured as a new `relations.recurrence_label` in the
  same style as `successor_labels`. It needs a named inverse pair `repeats → repeated by`,
  because the participle rule cannot derive it (`docs/task-relations.md` §10).
- **Effect.** It has no commit effect. It is not a Pomodoro Task Link, so
  `decisions:unblocked-tasks-are-offered` ("never auto-linked") is untouched: relations
  never count as Task Links (`docs/task-relations.md` §2).
- **Archive.** The nightly archive rewrites the link to the explicit `[[done/…#^…]]` form
  that relations require for archived targets.
- **Mirror.** Reconcile writes the `LINKED FROM` mirror on the record while it is still in
  the live note. That needs a source id on the live occurrence, so that mint also uses §6.5.

**Chip.** For this label only, the chip shows the record's close date and a summary in
place of the (identical) title:

```text
↗ links to   REPEATS → ✓ Mon, Dec 1 · 1 note · 1 log
```

The hover is Obsidian's native block preview, so last time's notes are one hover away,
with or without plugins.

### 6.5 Occurrence-dated ids (fixes R3)

Any id Bob mints on a recurring occurrence, for whatever reason, is
`<slug>-<YYYYMMDD>`:

- The date is the occurrence date: the earliest of scheduled, due, and start, else created.
- On a collision it takes `-2`, `-3`, and so on, checked against **the note and its paired
  `done/` archive**. `when done` rules can give an early completion the same date as its
  successor.

Example: `^pay-kelly-salary-20261201`. Existing ids are never rewritten.

### 6.6 One pipeline for every close (fixes R1, R4)

```mermaid
---
title: "Every close path ends at one carry planner"
accTitle: "Proposed recurring close pipeline"
accDescr: "Managed and link-based closes ask Tasks for the next occurrence bytes, run the carry planner, and write once; unmanaged closes are repaired by the hooks backstop or reported."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 16
    wrappingWidth: 260
---
flowchart TD
  MANAGED["`**Managed Done**<br/>Ctrl+Enter, cycle, walk`"]
  LINKED["`**Link-based Done**<br/>Task Link, Pomodoro close`"]
  RAW["`**Unmanaged Done**<br/>checkbox click, Tasks modal`"]
  ASK["`**Ask Tasks for bytes**<br/>toggle API, open status normalized`"]
  TASKSWRITE["`**Tasks writes alone**<br/>bare next line above`"]
  PLAN["`**Carry planner**<br/>Rust authority, JS twin`"]
  WRITE["`**One write, one undo**<br/>next + record + link`"]
  HOOKS{{"`**Adjacent pair?**`"}}
  LINT["`**Lint, never guess**<br/>recipe stranded warning`"]
  MANAGED ==>|"proposed"| ASK
  LINKED -.->|"proposed fix"| ASK
  RAW --> TASKSWRITE
  ASK --> PLAN
  PLAN --> WRITE
  TASKSWRITE -->|"15-min hooks"| HOOKS
  HOOKS -->|"yes"| PLAN
  HOOKS -->|"no"| LINT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class ASK,PLAN,WRITE focus
  class ASK proposed
  class PLAN proposed
  class WRITE proposed
  class HOOKS proposed
  class LINT proposed
  class HOOKS decision
  class LINT risk
  classDef proposed stroke-dasharray:5 3
```

*Figure 1.* Dashed boxes and lines are new; solid ones exist today. Every close (managed,
link-based, or caught later by the hooks) runs the same carry planner. A pair the
backstop cannot prove is reported, not repaired. Rendered with mermaid-cli 12.0.0 at
825.7 × 860 px, a 79.1% PDF fit.

1. **Ask Tasks for the bytes.** Tasks 8.7 exposes
   `apiV1.executeToggleTaskDoneCommand(line, path)`, which returns its toggle result
   (next and closed, in the user's order) without touching an editor.
   - **Caveat:** with Bob's status config, `[?]` (Blocked) toggles to `[ ]`, not Done,
     while `[ ]`, `[/]`, and `[*]` toggle to `x`. Most open recurring occurrences are
     `[?]`.
   - Bob therefore normalizes the open status to `[ ]` in the string it passes.
     Settle re-derives the spawn's `[?]` from its future date, as it does today.
   - If the API is missing, Bob **refuses** with copy. It never writes a bare `[x]` on a
     recurring line.
2. **Plan the carry.** A pure function takes the closed block, the next line, the clock
   sample, and the used ids (note plus archive). It returns the final lines: next
   occurrence plus recipe plus `repeats`, then the record plus `[closed_at::]` plus its
   minted id.
   - **Rust is the authority:** a new `recur_carry` module over `task_anatomy`, with
     vectors in `tests/fixtures/recur_carry/`.
   - **task-status-cycler carries a byte-for-byte twin** on the same vectors, the pattern
     `decisions:task-block-anatomy` already uses for the classifier.
3. **Write once.** Managed closes write one editor transaction, so Ctrl+Z restores
   everything. Link-based closes write through the existing preimage-checked
   `vault.process`. Settle, successor offers, and `finalizeClosedTasks` then run exactly
   as today.
4. **Backstop.** Raw checkbox clicks and the Tasks modal bypass Bob. During
   `task-status-hooks`, before regrouping and long before the nightly archive, Bob
   applies the same Rust planner, but only when the pair is provably one Tasks spawn:
   - the open line sits directly above the closed line at the same indent;
   - descriptions match after normalization, and the `[repeat::]` rule is identical;
   - the next occurrence's `created` equals the record's `completion`;
   - the next occurrence holds no recipe rows yet, and the record still does.

   Anything else gets a `recurring_recipe_stranded` finding in `bob task tidy` and health
   output, naming both lines. That follows Bob's "never prune on uncertainty" stance.

### 6.7 Reopen (protects the recipe)

Today's idiom after an accidental completion is to reopen the closed line and delete the
spawn. Because the spawn now holds the recipe, the managed reopen gestures (Ctrl+Enter
and Alt+[ on the closed occurrence) handle it:

- **The paired next occurrence is still byte-identical to what the carry wrote.** Bob
  reverses the carry in one write: the recipe returns, the spawn and any new `repeats`
  entry go, and the minted id stays (harmless).
- **The next occurrence was edited.** Bob leaves it and says *"Next occurrence kept — its
  steps stay with it."*

Ctrl+Z right after the close also reverses everything, because of §6.6.

### 6.8 What it looks like

**`recur.md`, before** (today's line):

```markdown
- [?] #task Pay [[kelly]] salary (see [[kellys_salary_info]])!  [repeat:: every month on the 1st]  [created:: 2026-12-01]  [scheduled:: 2027-01-01]
```

**After a few months of use.** This is the live occurrence, as stored:

```markdown
- [?] #task Pay [[kelly]] salary!  [repeat:: every month on the 1st]  [created:: 2026-12-01]  [scheduled:: 2027-01-01]
	- 🪢 **LINKS:** repeats [[recur#^pay-kelly-salary-20261201]]
	- [ ] Send the transfer
	- [ ] Log it in [[kellys_salary_info]]
	- **Pinned**
		- Amount, schedule, and tax notes live in [[kellys_salary_info]].
```

The record it points at stays in `recur.md` for the keep window, then moves to
`done/recur_done.md` and the link is repaired:

```markdown
- [x] #task Pay [[kelly]] salary!  [repeat:: every month on the 1st]  [created:: 2026-11-01]  [scheduled:: 2026-12-01]  [closed_at:: 2026-12-01T09:12]  [completion:: 2026-12-01] ^pay-kelly-salary-20261201
	- *2026-12-01 09:10* — Paid two days late; the bank held the transfer.
```

**Rendered in Obsidian** (glyphs approximated):

```text
☐⟲ Pay kelly salary!   ⟲ monthly · 1st   + Dec 1   ⧗ Jan 1
     ↗ REPEATS → ✓ Mon, Dec 1 · 1 note
     ◇ Send the transfer
     ◇ Log it in kellys_salary_info
     ▭ Pinned
         • Amount, schedule, and tax notes live in kellys_salary_info.
```

**`gtd_daily.md` Bank chore, after Bryan rewrites it.** The rewrite is manual or
agent-assisted, never automatic:

```markdown
- [?] #task #gtd #pre #browser **Bank**  [repeat:: every day when done]  [created:: 2026-12-16]  [scheduled:: 2026-12-17]
	- [ ] [Wells Fargo](https://www.wellsfargo.com) → Checking → Quicken (QFX), default dates
	- [ ] On the Mac: `run: bob bank import -D ~/Downloads/*.qfx`
	- [ ] In [[bank]], Ctrl+Enter each waiting row — balanced?
	- [ ] One line in last week's note: what surprised me?
```

Each morning's close leaves a one-line record and no link, and the next day starts with
the same four steps. Suppose Bryan writes "QFX export broke, used CSV" on one day. That
day becomes a record, and the next morning's Bank shows `REPEATS → ✓ Wed, Dec 16 · 1 note`.

**Close notice** (one line, in the walk's existing tone):

```text
Done · next Fri, Jan 1 — 2 steps and Pinned came along · ↩ Dec 1 kept 1 note
```

A bare chore shows only `Done · next tomorrow`.

## 7. Adjusted requirements

Every item below changes or adds to what Bryan wrote.

| # | Original or new | Adjusted requirement | Justification |
| --- | --- | --- | --- |
| **A1** | "Preserve task anatomy for recurring tasks!" | **Carry the recipe, keep the record.** Route each child row by its anatomy role (§6.2), never copy everything. | Copying all rows smears logs, wires, and prerequisites across occurrences. |
| **A2** | "Support pinned sub-bullets!" | **Reqs carry themselves.** Standing notes live in one `**Pinned**` drawer, and a Pin/Unpin gesture moves a note in or out. No per-line pin marker. | No new grammar or row role; reuses drawer routing and tidy (§6.3). |
| **A3** | "Auto-link to previously completed task!" | **Link to the latest occurrence that left a record.** Bare occurrences get no id and no link line. | 99.8% of occurrences are bare; linking every one costs about 4,300 ids and links a year. |
| **A4** | *new* | **No close path may end a series by accident.** Link-based closes ask Tasks for the bytes; a missing API refuses. | Fixes R1. |
| **A5** | *new* | **Say what cancel does.** Fix the four notices: "Cancelling ends this series; use Ctrl+Enter or reschedule to keep it." | Fixes R2's misleading copy. The Skip gesture is optional (§10). |
| **A6** | *new* | **Occurrence-dated ids** for every mint on a recurring line, checked against the archive. | Fixes R3, which this feature would otherwise trigger. |
| **A7** | *new* | **A recurring close is one write and one undo**, and a managed reopen reverses a pristine carry. | Fixes R4 and protects the recipe from the old "delete the spawn" idiom. |
| **A8** | *new* | **Merge into a recurring task's req zone refuses** with a hint to target its Notes drawer (`#notes`), which merge already supports. | Today a merged source becomes a req; under A1 that one-off would recur forever. |

## 8. Edge cases

| Case | Behavior |
| --- | --- |
| Early completion from `[?]` | The status is normalized before asking Tasks (§6.6.1). The spawn's `[?]` is re-derived by settle. |
| `when done` rules where the successor lands on the same date | The occurrence-dated id takes a collision suffix (§6.5). |
| PRE/POST `#gtd` checklist rows | Same carry. Walk rules are unchanged: they still resolve only by completion, and `decisions:ctrl-enter-leaves-pre` still holds. |
| Fixed-cadence rule, overdue by several periods | Unchanged: one answer per missed occurrence, or a reschedule (`decisions:recurring-occurrences-walk-when-due`). |
| A Task Link to the closed occurrence under today's Pomodoro | It keeps pointing at the record, which is correct for the ledger. The carry never moves the record's id. |
| A pair moved or regrouped before the hooks saw it | No adjacency, so a `recurring_recipe_stranded` finding. The recipe is still on the record and visible. |
| Spawn deleted by hand to stop the series (raw edit) | Tasks then wrote no adjacent spawn, so there is nothing to pair. If deleted *after* a carry, the recipe goes with it. That is intentional when stopping a series; otherwise git history recovers it. |
| A `[>]` carried req | The stub stays on the record and a reset copy moves forward. |
| Undated recurring row (`recurring_undated` lint) | The dated id falls back to the created date. |
| `#awaiting_reply` hold on a recurring line | Out of scope. Flag it for the Gmail owner: a nudge date on a recurring line competes with the recurrence date. |
| Mobile, or no bob binary | The JS twin runs in the plugin, so no `bob` spawn is needed. |

## 9. Alternatives considered

| Alternative | Verdict | Reason |
| --- | --- | --- |
| Copy every child forward (the literal reading) | Rejected | Duplicates logs and wires; a satisfied `DEPENDS ON` re-blocks the chore. |
| Flip `recurrenceOnNextLine: true` so the children follow the new line for free | Rejected | Unmanaged closes would smear the record into the live occurrence, and a repair could not tell old rows from new ones. With `false`, repair moves recipe rows identified by role alone. |
| Copy the recipe forward **and** keep it on the record | Close second | Safest against hand deletion. But every occurrence becomes a "record", gtd `done/` grows about 3×, and the live notes' Done sections get heavy. A one-step undo plus reopen reversal covers most of the risk. |
| Per-line `📌` / `#pin` / `[pin::]` marker | Rejected | New grammar and a new row attribute against a closed registry. A drawer does the same job with existing machinery. |
| Every drawer except Notes carries | Open question (§11) | Simple, and "How to" drawers would travel. But it is implicit; I prefer "Pinned says what it does." |
| A `[series:: key]` field, copied by Tasks onto every occurrence | Rejected for now | A new identity field on every line. Adjacency already proves pairing, and the `repeats` chain already gives history. Revisit for a cross-note history view. |
| Link every occurrence | Rejected | The numbers in §3. |
| A derived "last time" chip with no stored link | Rejected | Invisible with plugins off, and not what was asked. The `+ created` mark already shows when the previous occurrence closed. |
| **Bob owns recurrence** (a Rust `every …` engine and Bob-written spawns) | **Defer** | It would lift about ten bob-cli and Mac refusals and end the dependence on Tasks internals. But it means a second recurrence grammar that must match rrule.js text parsing, and a raw checkbox click would still make Tasks spawn on its own. Revisit if the refusals start to bite or Tasks drops `executeToggleTaskDoneCommand`. |

## 10. Plan sketch

**Phase 0: spike** (hours).

- Pin `executeToggleTaskDoneCommand` output against the `set-status-symbol-to-x` command
  for each open symbol (` `, normalized `?`, `/`, `*`).
- Cover lines with and without `^id`, `[id::]`, Bob fields, and each rule in use.
- Freeze the results as vectors.

**Phase 1: bob-cli.**

- `recur_carry` planner and vectors.
- Occurrence-dated minting, a `mint_block_id` mode with archive-aware `used`.
- `relations.recurrence_label`, the inverse pair, and chip summary data.
- `docs/recurring-tasks.md` as the contract page.
- The merge refusal (A8). Its new refusal code changes `bob task merge` behavior, so mark
  it `!` per the release-train rule.

**Phase 2: bob-plugins.**

- Cycler twin.
- Ask-Tasks-for-bytes on managed and link-based closes, with one transaction.
- Reopen reversal and close notice.
- Nav copy fix (A5).
- The `repeats` chip, and the Pin/Unpin gesture in the Task Card and Command Mode.
- Then `bob plugins sync`.

**Phase 3: backstop.** The strict-pair repair in `task-status-hooks`, plus
`recurring_recipe_stranded` in tidy and health.

**Phase 4: optional.**

- **Skip this occurrence.** Ask Tasks for the Done bytes, then write the closed line as
  `[-]` with a Cancel Log reason. The recipe carries, and the record says ⊘ skipped
  honestly. Task Card Cancel on a recurring row would then offer *Skip this one* and
  *Stop repeating*.
- `bob task history <ref>`, which walks the `repeats` chain.

**Memory.**

- A new decision record, "Recurring tasks carry their recipe". It cites
  `decisions:task-block-anatomy`, `decisions:task-reqs-are-met-with-their-task`,
  `decisions:drawers-keep-their-names`, and
  `decisions:recurring-occurrences-walk-when-due`.
- Glossary terms Recurring Recipe, Occurrence Record, and Repeats Link.

**Migration.** None is required, since no open recurring task has children. Offer Bryan a
one-time, reviewed rewrite of the 14 long titles into title + reqs + Pinned. It should be
agent-assisted and never automatic.

## 11. Open questions for Bryan

1. **What travels:** only `**Pinned**` (recommended), or every drawer except `**Notes**`?
2. **Link policy:** link the latest *record* (recommended), or every occurrence despite
   the cost in §3?
3. **Cancel on a recurring row:** keep "cancel ends the series" with honest copy
   (recommended for v1), or ship Skip / Stop repeating now?
4. **Open subtasks at close:** move them forward (recommended), or refuse the close?
5. **Label word:** is `repeats` right, read as "this occurrence repeats that one"?

## 12. Recommended solution

1. **Keep Obsidian Tasks as the date engine**, but make Bob the single writer of every
   recurring close. Bob asks Tasks for the next occurrence's bytes through
   `apiV1.executeToggleTaskDoneCommand`, normalizing the open status first, then writes
   the whole result in **one transaction with one undo**.
2. Route each child row through **one carry planner keyed on Bob's anatomy roles**:
   - **Requirements and the `**Pinned**` drawer travel** to the next occurrence, along
     with any open subtasks. A dropped or carried step leaves its record behind and
     travels reset.
   - **Everything else stays** as the closed occurrence's record.

   Rust is the authority and the task-status-cycler carries a twin; both pass the same
   vectors.
3. When the closed occurrence kept a record, give it an **occurrence-dated id**. Point the
   live occurrence's **`🪢 LINKS: repeats`** relation at it, with a chip reading
   `REPEATS → ✓ Mon, Dec 1 · 1 note`. Bare occurrences stay single lines.
4. Close the reliability gaps:
   - Link-based closes go through the same pipeline (R1).
   - The misleading cancel copy is fixed (R2).
   - Every recurring mint is dated and archive-aware (R3).
   - A managed reopen reverses a pristine carry (R4).
   - A strict hooks backstop repairs raw-click closes and reports anything it cannot pair.
5. Defer a Bob-owned recurrence engine, Skip, and history views. Revisit them once Bryan
   has lived with recipes for a few weeks.

**Result.** Recurring chores get short titles with real checklists. Standing notes stay
put. Last time's notes are one hover away. No completion can silently end a series or
lose its steps.

---

**Evidence index.**

- **Vault:** `~/bob/bob.md` (task); `gtd_daily.md`, `recur.md`, `dev.md`, and `done/`
  (census scripts were read-only); vault commits `e76d2065d` and `729b02bce`.
- **Obsidian Tasks 8.7.0:** installed `main.js` (`createNextOccurrence`,
  `handleNewStatus`, `isCompleted`, `apiV1.executeToggleTaskDoneCommand`) and `data.json`
  (status table, `recurrenceOnNextLine`).
- **bob-plugins:** `task-status-cycler/src/{050,161,170,180,199f,022}` and
  `bob-navigation-hotkeys/src/{040,240,241,540}`.
- **bob-cli:** `src/native/capture_block_ids.rs:1017`,
  `src/native/capture/blocks_mirror.rs:265-280`, and the docs `task-anatomy.md`,
  `task-relations.md`, `task-archive.md`, `task-merge.md`, `task-requirements.md`,
  `date-marks.md`, `blocked-marks.md`, `capture.md`.
- **Decisions:** `task-block-anatomy`, `task-reqs-are-met-with-their-task`,
  `recurring-occurrences-walk-when-due`, `drawers-keep-their-names`,
  `task-lines-carry-birth-and-close-minutes`, `requirements-carry-their-birth-minute`,
  `unblocked-tasks-are-offered`, `ctrl-enter-leaves-pre`.
- **Prior research:** `research:202611/task_reqs_design/task_reqs_design__final.md`.
