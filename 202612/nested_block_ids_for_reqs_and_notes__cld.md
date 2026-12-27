# Nested Block IDs: Keep `^foo`, Fix the Gaps, Add a Demote

*Research for `bob#^nested-block-ids`, "Add support for block IDs to task reqs and nested
note bullets!" (bead `bob-cli-18w`, researcher `cld`, 2026-12-27). Read at bob-cli
`d03fa4029`, bob-plugins `327dfce3`, capture grammar 64. Behavior was tested with bob
`0.10.0+307.g21e50e8`.*

## Bottom line

**The goal is good. The new syntax is not needed.** A `^foo` on a requirement or a nested
note already names only that row. It does not touch the parent task's ID, in Obsidian or in
the files Bob writes. I recommend keeping `^foo` as the only spelling and dropping `@foo`.

What is missing is smaller and more specific:

1. **Capture gets in the way.** In a list draft (`@bob`, then bullets), a nested `^foo` is
   refused, and a lone nested ` ^` offers to name the *parent task*. This is probably where
   the "it would override the parent" impression comes from.
2. **Demoting loses the ID.** Promoting a req keeps its ID, and its links follow. The only
   way back is a merge, which leaves the ID on a cancelled copy.
3. **Three existing bugs break links or duplicate IDs.** They are worth fixing even if
   nothing else here is built.

**Recommended solution:** fix the three bugs, make `^` in capture name the line it ends, and
add one new operation, `bob task demote`, that turns a task back into a req with the same ID.

## What happens today

I ran each row on a throwaway vault or in the plugin's own test harness.

| Action | Result | ID and links |
| --- | --- | --- |
| Capture `Ship it @bob`, then `- [ ] Docs ^docs` | Works | Req gets `^docs`; the task line is unchanged |
| Capture `@bob+existing`, then a req or note ending in `^id` | Works | Row gets the ID |
| Capture list: `@bob`, `- Ship it`, `  - [ ] Docs ^docs` | **Refused**: "move `^docs` to `- Ship it`" | – |
| Same list, nested line ends in a lone ` ^` | **Asks for the parent's ID** | – |
| Ordinary draft, child ends in a lone ` ^` | **Would write a literal `^`** (dry run) | – |
| `Ctrl+6` on a req or note | ID suggester returns `docs-cover-every` for a req line | Suggestion tested; key press not tested |
| `Ctrl+]` req ↔ note | Documented to keep `^id` | Not run here |
| Promote a req or note, same note | Works | ID reused, links unchanged |
| Promote from a daily note to another note | Works | Links repaired, including to IDs nested inside the branch |
| Move a task that has nested IDs | Works | Links repaired; a clash is renamed (`^named-note-1`) and its links follow |
| Merge a task into another task | Works as designed | **ID stays on the cancelled task; the new req has none** |

Obsidian agrees with this model. Its API gives each list item its own optional `id`,
"the block ID of this list item, if defined" ([ListItemCache]), and its help page says that
for lines within a list the identifier goes directly on the bullet ([Internal links]).

### The three bugs

| Bug | Evidence |
| --- | --- |
| **Capture accepts duplicate nested IDs.** `Ship @bob^export` with a child `^export` is accepted, and so is a new req reusing an ID already in the note. | Dry runs exit 0. A *task* ID that clashes with a nested ID is refused, so only child rows are unchecked. |
| **Promoting across notes can create a duplicate.** A req `^first-req` promoted from a daily note into `bob.md`, which already had `^first-req`, left two. The repaired link then points at an ambiguous ID. | `task_split/plan.rs:337` reuses the ID without checking the destination. The plugin twin does the same at `257-task-split-apply.js:512`. |
| **Promoting a task to a project strands nested links.** Links to `^design` and `^why-note` still named the old note after both rows moved to the new one. The link to the task itself was fixed. | Run in the promotion harness. `667-plugin-project-promotion.js:102` collects link rewrites for the task's own ID only. |

A duplicate is the one real case of a child "overriding" its parent. Obsidian's per-note
`blocks` map is keyed by ID ([CachedMetadata.blocks]), so two rows cannot both own one.
I did not test which one wins.

### How much this is used

From a read-only scan of the vault with my own parser, so treat counts as close, not exact:

| Measure | Count |
| --- | --- |
| Requirements, and how many have an ID | 436, 1 |
| Notes under tasks, and how many have an ID | about 17,200, 5 |
| Links that point at a nested note / at a req | 2 / 0 |
| Carried `[>]` stubs | 5 |

Use is close to zero. That partly reflects capture refusing it and nothing advertising it,
but it is also a reason to build small slices and skip anything speculative.

## Why not `@foo`?

| Option | Links work natively | ID survives promote and demote | Verdict |
| --- | --- | --- | --- |
| **`^foo`, unique in the note** | Yes, everywhere | Yes, unchanged | **Recommended** |
| `@foo`, unique in the task | No | Must be rewritten to `^foo` | Reject |
| `^task--foo` (prefix with the parent) | Yes | No, the prefix goes stale when the row moves | Reject |
| `[id:: foo]` or another field | No | Must be rewritten | Reject; `[id::]` already serves dependencies |

`@foo` works against both goals:

- **Links.** `[[bob#^foo]]` finds only `^foo`. An `@foo` target would need a Bob resolver for
  clicks, previews, embeds, backlinks and queries, and would still be dead text on mobile,
  on GitHub, and with plugins off.
- **Promotion.** `@foo` would have to become `^foo`, and every link to it would change. With
  `^foo`, promoting in the same note changes nothing.
- **Capture.** `@` already means "where this goes" (`decisions:capture-sigils-say-where-what-how`).
  `- [ ] Docs @docs-flags` is refused today as a second route.

What task-local names would buy is short, reusable names such as `^docs` in two tasks. That
is a small gain. When a name is taken, the prompt can suggest another.

## Requirement adjustments

| The brief says | I recommend | Why |
| --- | --- | --- |
| `^foo` isn't supported on nested rows, since it could override the parent's ID | **Correct the premise** | It is supported and does not override. Capture's list grammar is the exception. |
| Invent a local syntax such as `@foo` | **Drop it** | See above. |
| IDs are local to one task | **Unique in the note** | Links need it. It also means same-note promotion can never clash. |
| Resolve duplicates on promotion | **Only when the row changes notes** | Rename and repair links, as task move already does. |
| Glossary term "local block ID" | **"Nested Block ID"**, with "local block ID" as an alias | "Local" would teach the wrong scope. |
| Demote any task, keeping its ID | **Only when nothing uses it *as a task*** | Otherwise planning history would point at a req. Merge still covers those. |
| Work out how to keep links consistent | **Mostly done already** | Two of the three bugs are the remaining holes. |

## Design

### 1. One rule for capture: `^` names the line it ends

```text
@bob
- Ship the exporter ^export
  - [ ] Docs cover every flag ^docs-flags
  - Morgan asked for this ^why
```

- A nested ` ^id` names that row, in list drafts and new-project drafts too.
- A lone ` ^` opens the New ID prompt **for that row**, with suggestions from its own words.
  This applies to every child line, so capture never writes a stray `^`.
- ` :id` on a nested line stays an error, because `:` plans a task and a req cannot be planned.
- Every new ID is checked against the note, its archive, and the rest of the draft.
- This changes what a nested ` ^` means, so it is a breaking grammar change (65, marked `!`).

`bob-cli-18t` is already changing the capture panel's block-ID prompt. Land this after it.

### 2. Demote: the missing inverse

```text
bob task demote bob:docs-flags --into bob:export
```

**The rule.** The task line becomes `- [ ] <text> ^<same id>` under the target. No cancelled
copy is left behind. In the same note no link changes; across notes, task move's link repair
runs.

**Going home.** If an open task still holds the stub this task was promoted from, that stub
is the default target and the row goes back *in the stub's place*. A `[>]` stub becomes a req
again, and a plain note stub becomes a note again. So promote followed by demote puts the
row, its ID and its position back.

**When it refuses.** Something else treats the ID as a task:

- a Pomodoro link on any day;
- a dependency or an authored relation, in either direction;
- an agent link, an `#agent` tag, or a SASE block;
- a recurring, `^prj`, reading, event, Gmail, `#gtd` or question task;
- an open nested `#task`, or a closed task.

The message names the reason and offers the merge: *"Linked in 2 Pomodoros, so its history
needs the task. Merge keeps a cancelled copy."*

This answers the earlier objection. The merge research rejected demoting with the same ID
because Task Links would then point at a non-task. Refusing exactly those tasks removes the
problem. By my scan, about 371 of 687 open tasks would qualify.

**What happens to the rest of the task:**

| Part | Fate |
| --- | --- |
| Notes, nested reqs, nested IDs | Travel with the row, one level deeper |
| `**Notes**` drawer | Unwrapped, since a req has no Notes drawer |
| Schedule, Rotten and Work logs | Travel as children |
| Generated LINKED FROM line | Dropped; Bob rebuilds mentions |
| Lane, schedule, priority, type, freshness, keeps | Dropped, and named in the preview |
| `[created_at::]` | The stub's value if there is one, else the demote minute, under the existing req rule |

Keeping the logs is safe. I put a Schedule Log and a Rotten Log under a req: tidy left them
alone (a control case confirmed it reports real drift), and promoting the req made them the
task's own logs again. Add an anatomy vector to pin this, since I found none covering it.

### 3. In Obsidian: the Send card, not a new key

`Ctrl+Shift+M`, then `+`, already picks a target task and previews the result. Let it say
which outcome applies:

```text
 Send “Docs cover every flag” to…
 ─────────────────────────────────────────────────────
  BACK WHERE IT CAME FROM
  › Ship the exporter                          bob.md
  BECOMES A REQUIREMENT
    Fix the importer                           bob.md
 ─────────────────────────────────────────────────────
  ◇ Docs cover every flag  ^docs-flags
  Keeps its ID · 3 links still work · drops P2, Jan 6
  ↵ make it a requirement    ⌥↵ merge, keep a cancelled copy
```

When demoting is refused, Enter merges as it does today and the strip says why. The card
already runs `bob task merge` for this, so demote can run through bob too, with no second
JavaScript planner to maintain.

### 4. Polish: let the link show the change

A link to a task wears a lane ring; a link to a req wears nothing. Give a link to a req the
requirement diamond that readers already know:

```text
 ◇ bob › ^docs-flags     a requirement
 ◯ bob › ^docs-flags     after promoting it
```

The link text never changes, only the mark. Links to notes stay unmarked. This amends the
rule in `docs/task-link-marks.md` that non-task blocks get no mark.

### Draft glossary strand

> **Nested Block ID** (aka local block ID, req ID, note ID)
>
> A trailing `^id` on a [[task-requirement]] or [[note-bullet]]. It names that row alone and
> never its owner task. It is an ordinary Obsidian block ID, so `[[note#^id]]` opens it, and
> it must be unique in its **note**, not just in its task. The row keeps its ID when it is
> promoted ([[task-split]]), demoted, moved, or switched between req and note; Bob renames it
> only when it enters a note that already uses that ID, and repairs the links. A nested ID
> makes a row linkable, not plannable: [[task-link]]s, dependencies and [[task-relation]]s
> still need a real task. Bob never adds one on its own.

A decision record should go with it. `decisions:task-reqs-are-met-with-their-task` lists "IDs"
among the things reqs must not have, while the req contract and glossary allow a trailing
`^anchor`. The new record should say that a nested ID is an address, not a task identity.

## Alternatives I would not build

- **Dependencies or Pomodoro links on reqs.** Current policy refuses these for good reason:
  once a req needs one, it is a task. Only improve the wording. `~bob:first-req` says "is not
  a task" today; it should name the owner and `Ctrl+Shift+T`, as `@bob:first-req` does.
- **Automatic IDs on every req.** Noise on hundreds of rows for almost no links.
- **Changing `bob task merge` itself.** Merge is right for tasks with history.
- **Capture syntax for demote.** Wait until the card shows it is wanted.

## Recommended solution

Keep `^foo`, and ship in this order. Each slice is useful alone.

| Slice | Contents | Repos |
| --- | --- | --- |
| **1. Fix** | Duplicate check for child IDs; collision rename on cross-note promote; link repair for nested IDs in project promotion | bob-cli, bob-plugins |
| **2. Name** | `^` names the line it ends; New ID prompt for nested rows; grammar 65; clearer refusals; glossary strand and decision | bob-cli, small check in bob-mac-capture |
| **3. Demote** | `bob task demote`, home-stub return, Send card outcome | bob-cli, then bob-plugins |
| **4. Polish, optional** | Diamond on links to reqs; `@note+id text` to add a note under a req or note by its ID, as notebooks already allow | bob-plugins, bob-cli |

If only one slice is approved, take slice 1. If two, add slice 2, which removes the confusion
that prompted this task.

**Checks that would prove it works**

1. Promote then demote in one note restores the row's text, ID, children and position, and
   every other note is byte-identical.
2. The same round trip across notes leaves every link resolving to exactly one row.
3. No capture, promote, demote or move ever leaves two equal IDs in a note, ignoring case.
4. Promoting a task to a project leaves no link to a nested ID pointing at the old note.
5. Demoting a task with a Pomodoro link refuses, writes nothing, and names the reason.

**Two questions for Bryan**

1. **Should Enter on the Send card demote when it can?** I recommend yes. It avoids a
   cancelled copy of a task nobody used, and `⌥↵` still merges. It does change what Enter
   does today.
2. **Is it fine to drop priority and schedule on demote?** I recommend yes, because a req
   cannot have them and the preview names them. The alternative is to refuse those tasks,
   which would exclude many of the ones that qualify.

## Limits of this research

- I did not run Obsidian itself. Duplicate-ID behavior there, and the plugin gestures marked
  above, come from docs, source, or test harnesses.
- I tested a clash on the promoted row's own ID, not on IDs nested inside its branch. The
  code suggests they are unchecked too.
- The qualifying-task count uses simple text rules, not Bob's classifier.

## Sources

- Contracts: `docs/task-requirements.md` §1, §3, §6, §8; `docs/task-split.md` §2;
  `docs/task-merge.md` §1–2; `docs/task-move.md`; `docs/task-anatomy.md`;
  `docs/task-link-marks.md`; `docs/capture.md`; bob-plugins `docs/send-task.md` and
  `docs/block-id-prompt.md`
- Code: `src/native/capture_language/project_tasks.rs:330` and `:564` (nested ID refusal and
  the lone `^`), plus the lines cited above
- Decisions: `decisions:capture-sigils-say-where-what-how`,
  `decisions:task-reqs-are-met-with-their-task`, `decisions:task-block-anatomy`,
  `decisions:notebook-routes-write-notes`, `decisions:requirements-carry-their-birth-minute`
- Prior research:
  `research:202611/task_move_merge_split_design/task_move_merge_split_design.md`
- Obsidian: [ListItemCache], [CachedMetadata.blocks], [Internal links]

[ListItemCache]: https://docs.obsidian.md/Reference/TypeScript+API/ListItemCache
[CachedMetadata.blocks]: https://docs.obsidian.md/Reference/TypeScript+API/CachedMetadata/blocks
[Internal links]: https://obsidian.md/help/links
