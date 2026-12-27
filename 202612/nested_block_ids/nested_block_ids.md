# Name any row under a task, and keep that name for life

> **Research query:** What is the best way to support block IDs on task requirements and nested note bullets, for example
> with a new "local block ID" syntax such as `@foo`, so that a requirement or note can be promoted to a task and demoted
> back with the same ID and consistent links? Is this a good idea, or would you take a different approach? Design it to be
> intuitive, reliable, and beautiful, call out any changes to the requirements, add a "local block ID" glossary strand, and
> end with a recommended solution.

![Infographic: each row under a task has its own block ID, one link follows the work from requirement to task and back, and the build order is six bug fixes, naming rows in capture, then demote](nested_block_ids_infographic.png)

## Bottom line

**Build it, without new syntax.**

The goal is good. The worry behind it turns out to be wrong, which makes the feature smaller:

- **`^foo` already works on a requirement or a nested note.** It never touches the parent task's ID. I
  [checked this](#testing-the-override-worry) in Obsidian 1.16.2 itself. So
  [no `@foo` is needed](#which-spelling-to-use), and `@foo` would break the links you want to keep.
- **Promoting already keeps the ID. Going back doesn't exist.** Today a round trip leaves three rows for one piece of
  work. The missing piece is a real [**demote**](#bringing-a-task-back-with-demote).
- **[Six bugs](#fix-these-first) need fixing first.** They stay hidden only because almost nothing under a task
  has an ID yet (6 rows in the whole vault). One of them fuses two requirements into one line.

**Recommendation:** fix the bugs, let capture name any row with `^`, and add `bob task demote`. Then
`[[db#^empty-input]]` keeps pointing at the same work while that work changes from requirement to task and back.

The [recommended solution](#recommended-solution) splits the work into slices and lists the
[questions for you](#questions-for-you). Where I would depart from what you asked for,
[changes to your brief](#changes-to-your-brief) says why. Below, cdx, cld, grk, and gem are the
[reports this one merges](#about-this-report).

## What it will feel like

Name a requirement, link to it from anywhere, promote it with `Ctrl+Shift+T`, then bring it back with the same key on
the row it left behind.

```text
1  a requirement                          2  promoted
- [ ] #task Ship import ^ship             - [ ] #task Ship import ^ship
    - [ ] Accept an empty file ^empty-input   - [>] [[#^empty-input|Accept an empty file]]
        - Example from support ^sample    - [ ] #task Accept an empty file ^empty-input
                                              - Example from support ^sample

3  brought back: identical to 1           Links to ^empty-input and ^sample never changed.
```

(Date fields and the generated "linked from" line are left out.)

Today, step 3 can only be a merge. I ran one, and it leaves:

- a `[>]` stub that points at a cancelled task,
- a new requirement with no ID,
- the cancelled task, which keeps the ID and all the links.

[The same-link diagram](#figure-same-link-two-targets) sets today's merge beside the proposed demote, so you can follow
the same link to the row that holds the ID in each case.

<div id="figure-same-link-two-targets">

```mermaid
---
title: "Where does the same link land?"
accDescr: "After a merge the carried row and an existing link both open the cancelled task. Demote would restore the requirement in place of the carried row."
config:
  layout: dagre
  flowchart:
    rankSpacing: 32
    nodeSpacing: 20
    wrappingWidth: 260
---
flowchart TB
  subgraph FUTURE["Proposed demote"]
    direction TB
    LINK["`**Existing link**<br/>[[db#^empty-input]]`"]
    REQ["`**Restored requirement**<br/>In the carried row’s place`"]
    LINK -.->|would open| REQ
  end
  subgraph NOW["Merge today"]
    direction TB
    OLD["`**Existing link**<br/>[[db#^empty-input]]`"]
    STUB["`**Carried row**<br/>Under the task`"]
    TASK["`**Cancelled task**<br/>Keeps ^empty-input`"]
    OLD -->|opens| TASK
    STUB -->|opens| TASK
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class OLD,STUB,LINK focus
  class TASK risk
  class REQ outcome
  class LINK,REQ proposed
  style NOW fill:none,stroke:#C0392B
  style FUTURE fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_After a merge, either link opens the cancelled task, while demoting within the same note would restore the original link to the requirement._

</div>

## Testing the override worry

Does a nested ID "override" its parent? I ran Obsidian's own parser on small notes, then clicked links in
the live app on a disposable vault.

| Question | Result |
| --- | --- |
| Does a nested `^id` change the parent's? | No. Task, requirement, note, and a note three levels deep each kept their own. |
| Does an unnamed task pick up a child's ID? | No. |
| Does each link land on its own row? | Yes, all four did, in Live Preview. |
| Does the same link survive a promotion? | Yes. It landed on the new task, and the link to its nested note still worked. |
| What if a child repeats its parent's ID? | **The last one wins.** `[[d#^export]]` went to the child. This is the one real "override". |
| Are `^QA` and `^qa` different? | Not to Obsidian. Bob treats them as different, so it misses that clash. |
| Can Obsidian follow `^~docs` or `@docs`? | No. The link opened the note at the top. |

grk cited a forum thread where a parent takes the last ID inside it. That thread is about [quotes and
callouts][forum], which Obsidian doesn't support linking into. It doesn't apply to lists.

**Where the impression probably comes from:** capture. In a list draft, a nested `^docs` is refused with "move `^docs` to
`- Ship it`", and a lone nested ` ^` asks you to name the *parent*.

## Which spelling to use

Why `^foo`:

| Spelling | Clickable everywhere | Survives promote and demote | Problem |
| --- | --- | --- | --- |
| **`^foo`** | Yes | Unchanged | Must be unique in its note |
| `@foo` | No | Rewritten each way | `@` already means "where" (`decisions:capture-sigils-say-where-what-how`); capture refuses it as a second route |
| `^~foo` (grk) | No | Rewritten each way | A requirement could never be linked, only a task |
| `^task--foo` | Yes | Goes stale when the row moves | Long |
| `[id:: foo]` | No | Rewritten each way | Already used for dependencies |

Truly task-local names would buy one thing: `^docs` under two tasks in the same note. But `[[bob#^docs]]` has no room to
say which one you meant. When a short name is taken, Bob can suggest `^export-docs` before `^docs-2`.

## Changes to your brief

| You asked for | I recommend | Why |
| --- | --- | --- |
| A new syntax such as `@foo` | **Plain `^foo`** | It already works, and nothing else keeps links alive |
| IDs local to one task | **Unique in the note, ignoring case** | Links need it. Promoting within a note can then never clash |
| Resolve duplicates when promoting | **Only when the row changes notes** | Same rule as task move: add a suffix and fix the links |
| The term "local block ID" | **"Nested Block ID"**, with "local block ID" as an alias | "Local" would teach the wrong scope. Your own anchor for this task is `^nested-block-ids` |
| Demote any task | **Only if nothing uses it *as a task*** | A Pomodoro or dependency can't point at a requirement. Merge still covers those |
| – | **Added: fix six bugs first** | Naming more rows would trigger them |

IDs stay optional. Bob never adds one to a nested row by itself.

## Fix these first

| # | Bug | Effect | Evidence |
| --- | --- | --- | --- |
| 1 | **A recurring task's reset copy fuses lines** | `- [ ] Fill the can ^can` and the step below it became one line. Without `^can` it was fine | New. I ran both. `strip_trailing_id` drops the line ending (`task_recur/spawn.rs:1449`) |
| 2 | **The same reset copies note IDs** | `^green` ended up on both the closed and the new task | I ran it. Only requirement lines are stripped (`spawn.rs:1350`) |
| 3 | **Promoting into another note ignores clashes** | The inbox got two `^first-req` and two `^kid`, and the "repaired" links now point at either | I ran it for real, not as a dry run. `task_split/plan.rs:337`; same in the plugin, `257-task-split-apply.js:513` |
| 4 | **`Ctrl+Shift+T` across notes doesn't repair links** | Links in other notes still name the old note. The CLI repairs them, the plugin doesn't | cdx's test; I found no repair step in the plugin's split code. cld's "works" was the CLI |
| 5 | **Promoting a task to a project strands nested links** | Only links to the task itself are fixed | cld ran it. `667-plugin-project-promotion.js:102` |
| 6 | **Capture accepts duplicate nested IDs** | A child can repeat its parent's ID, or one already in the note. `^SHIP` is accepted beside `^ship` | I ran all three |

Two related gaps: with `^qa` on two siblings, split doesn't notice and reports the wrong line (cdx, and I saw the same).
cdx also found it can pick an `^id` inside a code fence.

**One rule fixes 2, 3, and 6:** a single "IDs in use" check, ignoring case, shared by capture, split, and demote. For 4,
reuse the plugin's own move repair (`rewriteTaskMoveBlockLinks` in `250-task-move.js`).
[The ID-clash diagram](#figure-block-id-clashes) separates the two paths through the proposed check: a new ID in
capture, and one that moves with its requirement or task.

<div id="figure-block-id-clashes">

```mermaid
---
title: "How would Bob handle block IDs?"
accDescr: "Proposed rules for capture and for moving a named row. All name checks ignore case and are scoped to one note."
config:
  layout: dagre
  flowchart:
    rankSpacing: 18
    nodeSpacing: 12
    wrappingWidth: 260
---
flowchart TD
  OP{{"`**Which operation?**`"}}
  NEW{{"`**ID already used?**`"}}
  MOVE{{"`**Changing notes?**`"}}
  USED{{"`**ID in use?**`"}}
  STOP["`**No write**<br/>Offer free ID`"]
  SAVE["`**Name row**<br/>Use given ID`"]
  SAME["`**Keep ID**<br/>Links stay`"]
  SUFFIX["`**Add suffix**<br/>Repair links`"]
  FREE["`**Keep ID**<br/>Repair links`"]
  OP -.->|Capture| NEW
  OP -.->|Promote or demote| MOVE
  NEW -.->|Yes| STOP
  NEW -.->|No| SAVE
  MOVE -.->|No| SAME
  MOVE -.->|Yes| USED
  USED -.->|Yes| SUFFIX
  USED -.->|No| FREE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class OP,NEW,MOVE,USED decision
  class SAVE,SAME,SUFFIX,FREE outcome
  class STOP risk
  class OP,NEW,MOVE,USED,SAVE,SAME,SUFFIX,FREE,STOP proposed
```

_Bob would reject a duplicate during capture and add a suffix only when a move encounters a clash in another note._

</div>

**Don't add a vault-wide duplicate check.** 507 older notes already hold 1,261 repeated IDs, mostly from 2024 and 2025.
None involve a task. Check only the rows Bob is about to write.

## The design

### Naming a row in capture

**`^` names the row it ends.**

```text
@db
- Ship import ^ship
  - [ ] Accept an empty file ^empty-input
  - Morgan asked for this ^why
```

- This holds in every kind of draft: single task, list, existing task, and new project.
- A lone ` ^` opens the ID prompt **for that row**, with suggestions from its own words. Today an ordinary draft writes
  the stray `^` into the note.
- ` :id` on a nested row stays an error. `:` plans a task, and a requirement can't be planned.
- A clash is refused before anything is written, and the message offers a free name.
- This changes what a nested ` ^` means, so it is grammar 65 and a breaking change (`!`). The Mac app needs no new parser.
- `bob-cli-18t` is reworking the same prompt right now. Land this after it.

In Obsidian, `Ctrl+6` already names and renames these rows. The Copy card's `B` row should also offer to name a
requirement, as it does for a note.

### Bringing a task back with demote

**Move the task back, don't copy it.**

```text
bob task demote db:empty-input                 back to the row it left
bob task demote db:empty-input --into db:ship  under a task you choose
```

**Going home.** If an open task still holds the `[>]` row, the task goes back exactly there, with its ID. If several do,
Bob asks for `--into`. A plain link bullet left by promoting a *note* looks just like one you typed, so Bob replaces it
only when you act on that very row.

**What happens to each part**

| Part | Result |
| --- | --- |
| ID, nested IDs, notes, nested requirements | Kept, one level deeper |
| `**Notes**` header | Removed, its notes stay. Other drawers become ordinary notes |
| Schedule and Rotten Logs | Travel along, and become the task's logs again if you promote it later |
| Priority, schedule, type, lane, freshness | Dropped, and listed in the preview first |
| Birth minute | The one on the `[>]` row. In a new home, the normal rule for a new requirement |
| Generated "linked from" line | Dropped. Bob rebuilds these |

**When it refuses.** Nothing is written, and the message names the reason and offers a merge:

- a Pomodoro links to it, on any day;
- it has a dependency or relation in either direction;
- an agent, `#agent` tag, or SASE recipe is attached, or it has a Work Log;
- it is recurring, `^prj`, a reading, an event, an email, a question, or a `#gtd` row;
- it is closed, holds an open nested task, or its new owner is closed;
- it is going back to a *note* but has requirements, which would turn into a plain checklist.

This answers the November objection to demoting with the same ID: Task Links would point at something that isn't a
task. Refusing exactly those tasks removes the problem.

**About 389 of your 690 open tasks qualify** (cld counted 371 of 687 separately). cdx and grk would also refuse
scheduled tasks and ones with logs. That would leave at most 36, because nearly every backlog task has both.

**Merge doesn't change.** It is still right for a task with history. Demote gets its own command because it breaks merge's
main promise, that the original stays. Inside, it should reuse merge's planner and move's link repair, so there is still
one engine.

### In Obsidian

**The same key both ways.**

`Ctrl+Shift+T` on a `[>]` row is refused today ("Carried — open the linked task"). Let it offer the way back:

```text
 Bring back                                   Ship import
 ──────────────────────────────────────────────────────────
  ◯  Accept an empty file                     ^empty-input
  ↓
  ◇  Accept an empty file                     ^empty-input
     1 note comes along · 2 links still work
     Drops P2 and Jan 6
 ──────────────────────────────────────────────────────────
  ↵ bring back      esc keep the task
```

For a task that never was a requirement, use the existing Send card (`Ctrl+Shift+M`, then `+`). **Enter keeps merging**,
and `⌥↵` makes it a requirement when that's allowed. If it isn't, the strip says why. Both show Bob's own dry run, so the
plugin never decides by itself. Undo restores every note.
[The Enter-key diagram](#figure-bring-back-and-send) traces each key on both cards, including where Send would branch on
whether the task can be demoted.

<div id="figure-bring-back-and-send">

```mermaid
---
title: "What would Enter do on each card?"
accDescr: "Bring back restores a requirement on Enter. Send still merges on Enter, with Option plus Enter reserved for eligible demotions."
config:
  layout: dagre
  flowchart:
    rankSpacing: 18
    nodeSpacing: 12
    wrappingWidth: 260
---
flowchart TD
  BACK["`**Proposed Bring back**<br/>Ctrl+Shift+T on a carried row`"]
  SEND["`**Send**<br/>Ctrl+Shift+M then +`"]
  KEEP["`**Keep task**<br/>No change`"]
  RETURN["`**Requirement**<br/>Back in place`"]
  MERGE["`**Merge**<br/>Retire task`"]
  OK{{"`**Eligible?**`"}}
  REQ["`**Demote**<br/>To requirement`"]
  BLOCK["`**Refuse**<br/>Explain why`"]
  BACK -.->|Esc| KEEP
  BACK -.->|Enter| RETURN
  SEND -->|Enter| MERGE
  SEND -.->|Demote option| OK
  OK -.->|"Yes · Option+Enter"| REQ
  OK -.->|No| BLOCK
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class BACK,SEND,KEEP,MERGE focus
  class OK,BLOCK decision
  class RETURN,REQ outcome
  class BACK,KEEP,RETURN,OK,REQ,BLOCK proposed
```

_Enter would restore an eligible requirement on Bring back and still merge on Send, where Option+Enter would demote._

</div>

### Links that show what they point to

A link to a task wears a small status ring. A link to a requirement wears nothing. Give it the diamond you already know:

```text
◇ db › ^empty-input    a requirement
◯ db › ^empty-input    after promoting it
```

The link text never changes, only the mark. The diamond shapes (open, met, dropped, moved out) are already in the plugin's
styles. Links to notes stay plain, because a note has no state. This is polish, so it comes last.

## Glossary and decisions

> **Nested Block ID** (aka local block ID, req ID, note ID)
>
> A trailing `^id` on a [[task-requirement]] or a [[note-bullet]] under a task. It names that row alone and never its
> owner. It is an ordinary Obsidian block ID, so `[[note#^id]]` opens it. That is also why it must be unique in the whole
> **note**, ignoring case, and not just in its task.
>
> The name stays with the row when it is promoted ([[task-split]]), demoted, moved, or switched between requirement and
> note. Bob renames it only when it enters a note that already uses that ID, and then repairs the links. A
> [[task-merge]] is different: the cancelled original keeps the ID and the copy has none.
>
> A name makes a row linkable, not plannable. [[task-link]]s, dependencies, and [[task-relation]]s still need a real
> task. Bob never adds one by itself.

Write two decisions:

1. **A nested row's name is an Obsidian block ID, unique in its note.** Records why `@foo` and `^~foo` lost.
2. **Demote moves, merge retires.** This changes `decisions:filing-a-task-goes-through-bob`, which today sends every
   filing through `bob task merge` and rejected a second engine. It keeps that spirit by sharing the planner.

`decisions:task-reqs-are-met-with-their-task` says requirements must not have subtask IDs, while the glossary allows a
trailing `^anchor`. The first decision should settle it: a nested ID is an address, not a task identity.

## Recommended solution

Build slices 1 to 3 as one epic. Each is useful alone.

| Slice | What | Size | Repos |
| --- | --- | --- | --- |
| **1. Make it safe** | The six bugs, and one shared "in use" check | Medium | bob-cli, bob-plugins |
| **2. Name any row** | Capture `^`, better suggestions, Copy card `B`, glossary, first decision | Medium | bob-cli, bob-plugins; check only in bob-mac-capture |
| **3. Bring it back** | `bob task demote`, `Ctrl+Shift+T` on the `[>]` row, `⌥↵` on the Send card, second decision | Large | bob-cli, then bob-plugins |
| **4. Show it** (optional) | Diamonds on links to requirements | Small | bob-plugins |

If you approve only one, take slice 1. If you don't want the feature at all, file slice 1 as bugs anyway:
[bugs 1 and 2](#fix-these-first) can already damage a recurring task.

### It works when

1. Promote then demote in one note, with no edits between, gives back the same bytes, and no other note changes.
2. The same trip across two notes leaves every link landing on exactly one row, in both the CLI and the plugin.
3. No capture, promote, demote, or recurrence leaves two equal IDs among the rows it wrote, ignoring case.
4. A recurring task with a named requirement and a dropped step keeps its line breaks.
5. Demoting a task with a past Pomodoro writes nothing and says why.
6. In real Obsidian, one pasted link is followed before promoting, after promoting, and after bringing it back.

### Questions for you

Each comes with what the plan should assume:

1. **Drop priority and schedule on demote?** Yes, and show them first.
2. **Keep Enter as merge on the Send card?** Yes, with `⌥↵` for demote.
3. **Refuse when only a *past* Pomodoro links the task?** Yes. That time belongs to a task, and 131 open tasks have a
   Pomodoro link of some kind.
4. **"Nested Block ID" as the name?** Yes, with "local block ID" as an alias.
5. **Include slice 4?** Yes, last, and drop it if the epic runs long.

### Not worth building

Automatic IDs on every row, dependencies or Pomodoro links on requirements, a capture sigil for demote, or any
second kind of link.

## Where the reports disagreed

| Question | Positions | Settled |
| --- | --- | --- |
| Spelling | cdx, cld, gem: `^foo` · grk: `^~foo` | `^foo`. In the live app `^~docs` can't be linked, and grk's reason applies only to quotes |
| Demote a task that has ordinary links | grk: refuse · others: allow | Allow. With `^foo` those links still work |
| Scheduled tasks and logs | cdx, grk: refuse both · gem: refuse work history · cld: keep logs, drop the schedule | cld, plus refusing a Work Log (only 2 of the 389 have one) |
| Command | cdx: option on merge · cld, gem: `bob task demote` | Own command, shared planner |
| Enter on the Send card | cld: demote when possible · cdx: leave it | Leave it. The same key shouldn't do different things depending on history you can't see |
| A clash in another note | cdx: ask first · others: suffix | Suffix and say so, as task move already does |
| Promoting a deeper note by itself | cdx, grk: add it · cld, gem: not raised | Later. Today it takes the whole note above it. First-level notes and drawer notes already work |
| Requirements in the `((` picker | gem: add a toggle | Later. `Ctrl+6` and the Copy card cover it |
| How many rows have IDs | gem: 0 · cdx: 3 direct children · cld: 6 | 6 (1 requirement, 5 notes), with 2 links to them |

## How this was checked

- **Obsidian:** version 1.16.2 on this machine. I ran its `worker.js` parser on seven small notes, then drove the real app
  on a disposable vault. I didn't test mobile, or Reading view beyond embeds. An embed of a requirement shows its notes too.
- **Bob:** installed `0.10.0+307.g21e50e8`, read against checkout `6233c56ed` and bob-plugins `a6cb8d3b`, on throwaway vaults.
- **Not run by me:** the project promotion bug (cld), the fence case, and the plugin's missing repair (cdx). I read the
  code for the first and last. The demote card and diamonds are designs only.
- **Counts:** my own read-only scan with simple text rules, so treat them as close, not exact.
- **Sync:** Bob's merge check finds tasks by ID whatever kind of row holds it (`vault_block_merge/proof.rs`), so keeping
  the ID should help there. Test a demote on one machine against an edit on another.

### About this report

**Date:** 2026-12-27 · **Task:** `bob.md#^nested-block-ids` (bead `bob-cli-18w`)
**Merges:** the cdx, cld, grk, and gem reports in this folder, plus new tests in real Obsidian and on throwaway vaults

### Sources

`docs/task-requirements.md`, `docs/task-split.md`, `docs/task-merge.md`, `docs/task-move.md`,
`docs/recurring-tasks.md`, `docs/task-link-marks.md`, and bob-plugins `docs/send-task.md` and `docs/copy-card.md`.
`decisions:task-block-anatomy`, `decisions:requirements-carry-their-birth-minute`, `decisions:sync-merges-task-blocks`,
`decisions:task-deps-are-depends-on-links`, and `decisions:mac-capture-is-a-thin-client`. The November objection is in
`research:202611/task_move_merge_split_design/task_move_merge_split_design.md`. Obsidian help: [Internal links][help].

[forum]: https://forum.obsidian.md/t/link-nested-block/98667
[help]: https://obsidian.md/help/links
