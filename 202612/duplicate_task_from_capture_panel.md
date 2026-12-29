---
title: "Duplicate a task from the capture panel"
date: 2026-12-29
question: >-
  What is the best way to duplicate an existing Obsidian task by inserting it in place
  from the capture panel?
---

# Duplicate a task from the capture panel

## Recommendation

**Press ⌘D in the capture panel, pick a task, press Return.** Its title, notes, drawers
and requirements land at your caret as ordinary text. You edit it like anything you
typed, and nothing reaches the vault until you capture.

![Mock-up in three steps: Command-D opens a task picker, Return inserts the task's text into the draft, and the edited copy is captured to a new home](duplicate_task_from_capture_panel_mockup.png)

*Three steps: find it, insert it, change it. This is a mock-up; nothing here is built yet.*

- **⌘D already means this on a Mac.** Finder uses it to
  [duplicate files](https://support.apple.com/en-us/102650), and Things uses it to
  [duplicate a to-do](https://culturedcode.com/things/support/articles/2785159/). The
  capture panel doesn't use it for anything today.
- **You already know the card.** It is the Go To task list with a different Return, so
  the order, the filter and ⌘X for closed tasks all carry over.
- **It doesn't need a block ID.** 261 of the 729 open tasks (36%) have none. The card
  must accept those as they are and never add an ID to the original.
- **It pairs with the copy option you approved.** ⌘Y then D is for when you are looking at
  the task in Obsidian. ⌘D is for when you are already in the panel. Both give you the same
  text.

## What gets copied

The approved plan for the copy option
(`plan:202612/copy_capture_draft.md`) already settles this, and ⌘D should follow it
exactly.

| Copied | Left out |
| --- | --- |
| Title and your own tags | Dates, priority, type, block IDs, `#agent` and other tags Bob manages |
| Notes and drawers | Date stamps at the start of notes |
| Open and met requirements, all open again | Dropped and carried requirements |
| | Subtasks, links, answers, logs and the agent recipe |

## Keys and edge cases

| When | What happens |
| --- | --- |
| **Return** | Inserts the text and puts the caret at the end of the title |
| Caret on an empty line | The copy goes there |
| Caret inside another item | The copy becomes the next item, so it never mixes with what you typed |
| **⌘Z** | Removes the whole insert in one step |
| ⌘D inside Go To | Switches to Duplicate and keeps your filter. Go To itself still never edits a draft |
| Bob can't copy the task exactly | The card stays open, says why, and your draft is untouched |
| Something was left out or moved | One line under the draft says so, in the same words as the Copy card |
| Similar tasks band | Hides the original. Otherwise every unedited copy is flagged **Same title** |

Also list it as **Edit → Duplicate Task…**, so the key can be found.

## Why the app can't just paste the task

A task's raw text isn't valid capture text. I turned all 729 open tasks into plain text
and dry-ran each one through `bob capture` in a scratch vault.

![Two bars. Of all 729 open tasks, 680 came back with the same words, 28 were nested too deep and 21 contained capture syntax. Of the 110 with notes, drawers or requirements, 80, 28 and 2](duplicate_task_from_capture_panel_round_trip.png)

*93% came back word for word. Of the tasks that have anything beneath the title, a
quarter are nested deeper than capture allows.*

Refusals are at least visible. The worse case is silent: a copied note that ends in
`@work` loses that word **and** moves the whole new task to `work.md`. The approved plan
handles this by checking every copy before you see it:

```mermaid
---
title: "How does the text stay a true copy?"
accTitle: "One bob command behind both ways to duplicate a task"
accDescr: "The capture panel and the Copy card both call bob capture-draft. It writes the text, checks that capture would write the same words, repairs and rechecks if not, and refuses with a reason when it cannot repair."
config:
  flowchart:
    rankSpacing: 26
    nodeSpacing: 30
    wrappingWidth: 260
---
flowchart TD
  CAP["`**Capture panel**<br/>⌘D, pick a task`"]
  COPY["`**Copy card in Obsidian**<br/>⌘Y, then D`"]
  REN["`**bob capture-draft**<br/>writes the plain text`"]
  Q{{"`**Same words back?**`"}}
  FIX["`**Repair**<br/>escape a word, raise a row`"]
  OK["`**Exact copy**<br/>into the draft or clipboard`"]
  STOP["`**Nothing copied**<br/>the row says why`"]
  CAP -->|"asks for a task"| REN
  COPY -->|"asks for a task"| REN
  REN -->|"checks the result"| Q
  Q -->|"Yes"| OK
  Q -->|"No"| FIX
  FIX -->|"check again"| Q
  FIX -->|"can't repair"| STOP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class CAP,COPY focus
  class REN,FIX,Q decision
  class OK outcome
```

*Both ways of duplicating call one bob command, so they can never disagree about what a
copy is.*

- **Repairs go a long way.** Escaping a stray `#word` and raising deep rows to the
  deepest level capture allows fixed 45 of the 49 refused tasks in my test, for 725 of
  729.
- **Raising a row keeps its words but loses the outline.** That affected 25 tasks. If it
  bothers you, the fix is to let capture accept deeper notes, which is a separate change.

## What is left to build

1. **`bob capture-draft`** comes with the copy option (`bob-cli-1ap`). Its plan was
   approved at 18:11 today, and the command isn't on master yet.
2. **One addition to that command.** The plan has Obsidian send the note's text to bob.
   Mac Capture never reads notes, so it needs bob to read the saved note itself, given
   the note and task references Go To already has. `bob capture-task-id` takes the same
   pair as `--note-path` and `--task-ref`. This is cheapest to add while the command is
   being written.
3. **The ⌘D card in Mac Capture:** the card, one undoable insert, and the Edit menu item.

Speed shouldn't be a problem. The card can reuse the task list Go To already keeps ready,
and the plan aims for under 50 ms to write the text.

**One cost to know about:** a copy goes to the inbox unless you type a home such as
`@work`. A second key that also adds the original's note and type would fix that. I left
it out because the approved plan rules out that variant; it is easy to add later.

## Options I ruled out

| Option | Why not |
| --- | --- |
| Only the Copy card, then ⌘V | From the panel it means leaving, finding the task and coming back |
| A typed marker such as `%d` | Adds grammar for something that is gone from the draft a moment later |
| An extra key in Go To | Go To promises never to change your draft |
| Write the copy to the vault at once | You get two tasks with the same title and no chance to edit first |
| Saved templates (Control-T) | Good for tasks you know you'll repeat, not for one you just thought of |

## How I checked

- **Task counts and text:** read-only `bob capture-complete --goto tasks` and `bob query`
  on 2026-12-29. No vault notes were changed for these checks.
- **Round trip:** a throwaway script, not the planned command, wrote the plain text. It
  kept note stamps, which the plan drops. "Same words" means the title and every row
  matched, with no new home or type.
- **⌘D is free:** I read the capture panel's key router and the app's menus at
  bob-mac-capture `3b0aba1d`. I haven't pressed it in the running app.
- **Design rules this follows:** `decisions:mac-capture-is-a-thin-client`,
  `decisions:capture-clip-modifiers-say-file-and-now`,
  `decisions:similar-tasks-are-a-settled-heads-up` and
  `decisions:capture-keystrokes-have-latency-budgets`.
- **Design rule this extends:** `decisions:task-pickers-toggle-closed-with-cmd-x` lists
  which pickers may show closed tasks. The ⌘D card would join that list.
