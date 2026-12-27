# A local name that becomes the block ID

> **Research query:** How should Bob give task requirements and nested note
> bullets a block ID, so promoting and demoting them keeps that identity and
> links stay coherent? The bead suggests a task-local spelling such as
> `@foo`, because a real `^foo` might override the parent task's block ID.
> Critique the idea, call out requirement changes, and recommend a design.

**Researcher:** `grk` (independent swarm report). Bead `bob-cli-18w`, Bob
task `bob.md#^nested-block-ids`, created 2026-12-27. Peer reports were not
consulted. Vault files were not edited.

The lifecycle figure was rendered with mermaid-cli 12.0.0 under the
Highlights PDF config (DejaVu Sans, `securityLevel: strict`).

| Figure | SVG size | Fit |
| --- | ---: | ---: |
| Local name lifecycle | 451.793 × 890 px | 100.0% |

## The answer

**Build a task-local name. Spell it `^~name`. Promote it by deleting the
tilde. Fold it back only when nothing outside the promotion stub points at
the real block.**

This is a good idea, and most of the promotion half already exists. A
requirement and a first-level note may already end in a real `^anchor`, and
Task Split reuses that anchor as the new task's block ID
(`docs/task-requirements.md` §1 and §6, `docs/task-split.md` SP9 and SP38).
What is missing is a spelling Obsidian will not index, a name on nested
notes, a collision rule at the moment the name becomes a file-level block
ID, and a demote that does not break links.

`@foo` is the wrong spelling. `@` already means "where" in capture
(`decisions:capture-sigils-say-where-what-how`). The local name should be
the same caret family as the block ID it will become, with one extra mark
that both Bob's strict parser and Obsidian's block-ID grammar reject.

```text
- [ ] #task Ship the exporter ^export
	- [ ] Handles CRLF ^~crlf
	- *2026-12-15 12:24* — Morgan's fixture ^~windows-csv
```

Carry of the first requirement writes the name unchanged:

```text
- [ ] #task Ship the exporter ^export
	- [>] [[#^crlf|Handles CRLF]]
- [ ] #task Handles CRLF [created:: today] ^crlf
	- 🪢 **LINKED FROM:** [[#^export]] (💬 mentions)
```

The tilde leaves. The stub is the link. A later fold, while that stub is
the only inbound link, puts the requirement back and writes `^~crlf` again.

## What already works

Bob's task identity is the trailing token on the `#task` line.
`trailing_block_id` in `src/native/task_status_hooks/parse.rs` reads that
line. A child line with a different trailing token does not replace it.

Requirements already store a trailing `^anchor`. `clean_req_text` in
`src/native/task_reqs.rs` peels it, carry reuses it, and a Task Link aimed
at it is refused with `req_link`: "Requirements aren't planned — link the
owner, or Ctrl+Shift+T makes it a task." Note bullets may carry a trailing
`^id` too (`glossary:note-bullet`). Split of a first-level note, a drawer
entry, or a requirement reuses that anchor (`src/native/task_split/plan.rs`,
SP9, SP38, SP57). Ctrl+] already round-trips a real anchor between a note
lead and a requirement (`docs/task-requirements.md` §3.3: `^fb` survives
both directions). Birth minutes sit directly before that anchor
(`src/native/req_instants.rs`, `place_req_birth`).

Capture tells a different story. A `^id` or `:id` on a nested list line is
`misplaced_project_task_id` (`src/native/capture_language/item.rs`,
`docs/capture.md`). `lex_project_task_id` accepts a trailing `^` only when
the next character is a letter or digit
(`src/native/capture_language/project_tasks.rs`). `^~crlf` fails that test
and stays prose today. That is the hook.

Nested notes are not their own split targets. SP2 splits the owning
first-level note when the cursor is on a nested line. SP37 carries the
innermost requirement when the cursor is on that requirement's note.

Merge does the opposite of a round trip on purpose. The cancelled source
keeps its `^id` so every existing link still resolves, and the copied
requirement strips live anchors (`docs/task-merge.md` §1–§2). That rule
should stand.

## The override fear

Inside Bob, a child `^other` does not override the parent task's id. Three
real hazards remain, and they are why a child should not wear a real caret.

1. **The id is file-scoped.** `bob capture-task-id` rejects an id already
   used anywhere in the note, including non-task anchors and plain bullets
   (`docs/reference/cli/capture-task-id.md`). Two tasks cannot each have a
   child named `setup`. The parent's own `^export` and a child `^export`
   are a duplicate, not two views of one row.
2. **Obsidian indexes a real caret as a block.** Help says a block id is
   letters, digits, and dashes, and that a list's id belongs on its own
   line with blank lines around it
   ([Internal links](https://obsidian.md/help/links)). A 2025 report shows a
   parent block with no id of its own adopting the last block id inside it,
   so the nested target is ignored and the preview shows the parent
   ([Link nested block](https://forum.obsidian.md/t/link-nested-block/98667)).
   I did not run Obsidian against a Bob task, so this report does not claim
   the current list cache always mis-assigns nested ids. The spelling below
   does not depend on that cache being right.
3. **A real child caret is a trap.** `[[note#^crlf]]` can jump to a
   requirement in Obsidian, and Bob then refuses the same target as
   `req_link`. The link looks valid and the planner says the row is not a
   task.

Vault sync does not have the override bug. Each list item is one line
(`src/native/vault_block_merge/outline.rs` pushes `Kind::Item` over
`at..at + 1`), and the item's block id comes from that line through the
strict parser. A local spelling must keep failing that parser, so a
requirement stays an ordinary list item and the task line remains the
block sync keys on (`decisions:sync-merges-task-blocks`).

There is a loose stripper to fix in the same change.
`strip_trailing_block_id` in `src/native/projects/tags.rs` removes any
trailing `^…` token that contains no space. Fed `^~crlf`, it would treat
the anchor as `~crlf`. Callers must use one recognizer that knows three
endings: a real block id, a local name, and prose.

## Spelling

The name is one token, last on the line, same slot as today's anchor, after
any `[created_at::]`. The characters after the mark are a block id:
letters, digits, and hyphens, non-empty. `^~` alone is unfinished, the way
a lone `^` is unfinished.

| Spelling | What it does on a requirement | What promotion can do |
| --- | --- | --- |
| `^crlf` | A real Obsidian block. File-scoped. Capture rejects it on a nested line. | Already reused. Keeps the link trap and the file-wide name. |
| `@crlf` | Looks like a capture route. `@` is "where". A trailing `@crlf` on a bullet is a route marker or a mention. | Must translate `@` into `^`. The eye learns two glyphs for one name. |
| `[local:: crlf]` | A second identity channel beside the caret slot. Dataview indexes inline fields. The birth minute already owns the field just before the anchor. | Must delete a field and append a caret. The rejected `[req::]` field was this shape (`decisions:task-reqs-are-met-with-their-task`). |
| `^~crlf` | Not a block id. Strict parser returns none, because `~` is not a block-id byte. Obsidian's published alphabet excludes it. Capture's task-id lexer already treats a non-alphanumeric character after `^` as prose. | Delete one character. `^~crlf` becomes `^crlf`. |

`^_crlf` would also fail the block-id alphabet. Capture already documents
`^_^` as a lookalike that stays prose (`docs/capture.md`), so an underscore
reads as "not an id" rather than as a fold. The tilde is one mark, unused
at the end of a line, and it reads as folded: the block is there, not yet
open.

Reserved `prj`, in any letter case, is refused as a local name. Promoting
it would mint a second project tracker.

## Lifecycle

**Reader question:** What happens to a local name when its row is promoted
or folded back?

**Caption:** The name stays. Promotion drops the tilde when the note can
hold that block id, and writes a numbered suffix when it cannot. Folding
back puts the tilde on again only when no link from outside the promotion
stub points at the block. Either real block may fold; the two dashed arrows
are that choice.

```mermaid
---
title: "What happens to a local name?"
accTitle: "Local block ID lifecycle"
accDescr: "A caret-tilde name stays on a requirement or note. Promotion removes the tilde when the name is free, or writes a numbered suffix when it is taken. Folding back restores the tilde only when no outside link points at the block."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 18
    wrappingWidth: 220
---
flowchart TD
  LOCAL["`**Local name**<br/>^~crlf on a req or note`"]
  FREE{{"`**Is crlf free?**`"}}
  REAL["`**Real block**<br/>^crlf on the new task`"]
  SUFFIX["`**Suffixed block**<br/>^crlf-2 and a notice`"]
  LINK{{"`**Any outside link?**`"}}
  BACK["`**Folded back**<br/>^~crlf, stub consumed`"]
  STAY["`**Stays a task**<br/>links keep ^crlf`"]
  LOCAL ==>|promote| FREE
  FREE -->|Yes| REAL
  FREE -->|No| SUFFIX
  REAL -.->|fold back| LINK
  SUFFIX -.->|fold back| LINK
  LINK -->|No| BACK
  LINK -->|Yes| STAY
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class LOCAL,REAL,BACK focus
  class FREE,LINK decision
  class SUFFIX,STAY outcome
```

Rendered size: 451.793 × 890 px; fit scale: 100.0%.

### Where the name may sit

A local name belongs on a requirement or a note bullet inside a task block,
at any depth, including a drawer entry. It belongs to that row's owning
task. A nested `#task` subtask is its own owner and has its own local names.

These rows stay unnamed by this feature:

- the task line, which already has `^id`;
- managed link lines, the answer, logs, and drawer headers;
- a notebook's top-level notes, which are already real `^id` blocks
  (`glossary:notebook`);
- a column-0 section bullet, which is not inside a parent task and already
  promotes by reusing a real `^anchor` (SP22, SP60).

Uniqueness is per owner. Two requirements under one task cannot both be
`^~setup`. A child cannot wear the owner's real id: `^~export` under
`^export` is refused at write time with "That's this task's id." The same
`^~setup` under two different tasks is allowed. That is what "local" means.

### Promotion

Carry, split, and project promotion (`Ctrl+Shift+Alt+N`) all peel the same
way.

- `^~crlf` becomes `^crlf` on the new task when `crlf` is free in the
  destination note.
- A legacy real `^crlf` on a requirement or note keeps today's reuse.
  Leave those bytes alone. Do not migrate the vault.
- When the name is taken, use the same free-suffix idea as
  `mint_block_id`, write `^crlf-2`, and show one notice: "`crlf` is already
  a block in this note — this task is `^crlf-2`." Update the stored local
  spelling to `^~crlf-2` only on the fold-back path, so the task Bryan sees
  and the name he can fold agree. Today's carry inserts a reused anchor
  into the used set without checking it was free
  (`src/native/task_split/plan.rs`). That path must learn the check. A
  colliding legacy anchor suffixes the same way, with the same notice.
- A missing local name still mints, as split mints today. The new task's
  id is the minted one. Fold-back then writes `^~` plus that minted id, so
  a second promotion can hit the same name when it is free.
- Project promotion drops the requirement's birth minute and note-stamp
  lead from the new title, as it does now
  (`docs/task-requirements.md` §8,
  `docs/reference/plugins/bob-navigation-hotkeys.md`). The local name is the
  exception: it becomes the new task's block id. Descendant local names
  stay local under that task. I did not read the plugin source. The
  contract above is the one the writer has to meet.

The new task is a normal task. Lanes, links, walks, and Today apply to it.
The requirement or note it left behind is the existing stub:
`- [>] [[#^crlf|Alias]]` for a carry, or the plain split stub for a note.
Nothing about local names changes stub shape.

### Folding back

This is the demote. It is smaller than "rewrite every link in the vault,"
and it is the whole of the link promise this feature should make.

A fold is legal when every inbound wikilink to the block is a promotion
stub: the carry `[>]` stub or the split stub whose body is that one link.
The generated `LINKED FROM` mention points the other way and does not
count. Today links, Depends-On, relations, and any other wikilink do count.
If any of those exist, the task stays a task and the notice is "Linked —
merge it, or unlink it first." Merge already keeps `^id` on the cancelled
line so those links keep resolving. Do not undo that.

A legal fold is one write:

- the stub's line becomes the requirement or the note again, with `^~`
  plus the task's block id;
- the task's children return under that line, re-indented;
- the task line and its mention go away;
- the cursor lands on the restored row.

Refuse the fold when the task has grown into something a requirement or a
note cannot hold: a Depends-On line, a schedule, a priority, a freshness
stamp, a type, or a managed log other than a Cancel Log the requirement
already knew. The notice names the thing: "This task has a dependency — it
stays a task." Notes and nested requirements travel back. They are the
branch split already moves.

Ctrl+Shift+] on a task that has no inbound links is the in-place form of
the same fold: drop `#task` and the checkbox, write `^~` plus the old id,
leave the children where they are. A task that still has a link stays a
task. Ctrl+] between a note and a requirement preserves `^~name` exactly,
the way it already preserves `^fb`.

Project reversal (`Ctrl+Shift+Alt+N` on `^prj`) writes `^~` plus the task's
id back onto each restored requirement whose id this promotion assigned.
Links that reversal already retargets to `^prj` stay retargeted. This
report does not redesign reversal beyond that peel.

### What "consistent links" means

Promotion creates the link. The stub and every later `[[note#^name]]` use
the name the author already chose. There is nothing old to repair.

Demotion does not retarget foreign links onto the parent, and it does not
invent a wikilink form for `^~name`. Obsidian cannot resolve that token,
and a Bob-only link syntax would fork the link model
(`glossary:task-link`, `decisions:task-deps-are-depends-on-links`). A local
name is a name. It becomes a link target at the moment it becomes a task.

That is more reliable than a vault-wide rewrite, and it matches the bead's
uncertainty about how much link work is worth doing. The expensive rewrite
is the part to leave out.

## Adjustments to the bead

These are deliberate changes to the ask.

1. **The spelling is `^~name`, not `@foo`.** `@` stays the capture route
   sigil. Called out above.
2. **Local names are not Obsidian block IDs and are not task links.** Reqs
   still have no lane, freshness, schedule, dependency, walk row, or Today
   membership (`decisions:task-reqs-are-met-with-their-task`). The new
   decision records the name. It does not reopen "reqs are small tasks."
3. **Nested notes become their own split targets.** A cursor on a nested
   note splits that note. SP2 and SP37 change for that case. A cursor on
   the requirement still carries the requirement. This is the behavior the
   bead is asking for: the nested bullet has its own identity.
4. **Demote folds, and only when the promotion stub is the sole inbound
   link.** Linked tasks stay tasks. Merge remains the way to file a linked
   task under another task. There is no vault-wide link rewrite.
5. **A grown task does not fold.** Dependencies, schedule, priority,
   freshness, type, and extra logs refuse the fold.
6. **Legacy real `^anchor` values stay.** New authoring writes `^~`. Carry
   of an old anchor still reuses it, with the collision check it lacks
   today. A tidy pass that rewrites old anchors is a follow-up, not this
   change.
7. **Duplicate local names are refused inside one task and suffixed across
   tasks at promotion.** No silent rename of a name that is still local.
   The notice fires when the suffix is chosen.

## Display

The marker column does not change. A requirement keeps its diamond. A note
keeps the dot (`decisions:task-block-anatomy`). The name sits at the end of
the line, in the same faint ink as a block id.

At rest, Live Preview and Reading view show a dim `^crlf` and hide the
tilde, so the row reads as the name it will have. On the caret line, the
source shows `^~crlf`. That is the anatomy rule: bytes never change, and
the caret line shows source. The name is not a link and not a cm-blockid
that Obsidian will offer in `[[#^` completion. Plugins off, the bytes
`^~crlf` are ordinary text and cannot steal a block.

The block-id prompt on a requirement or a note is titled "Local id" and
writes `^~name`. On a task line it still writes `^name`. Mac Capture stays
a thin client (`decisions:mac-capture-is-a-thin-client`): it renders the
span Bob returns and does not learn a second grammar.

Card text, row keys, and aliases keep using semantic text. Peel `^~name`
in the same place `clean_req_text` peels `^anchor`, so the diamond card
never shows the token (`docs/task-requirements.md` §4).

## Glossary strand

Add one strand, `glossary:local-block-id`, through the memory-write skill
when the plan lands. Draft:

> **Local block ID**
>
> aka local id, folded block id
>
> A name for one requirement or note bullet inside a task, written as a
> trailing `^~name`. The name uses the block-ID alphabet (letters, digits,
> and hyphens). It is local to that task: unique among that task's own
> requirements and notes, and free to repeat under a different task. It is
> not an Obsidian block ID, not a [[task-link]] target, and not a lane,
> schedule, or dependency.
>
> Promotion to a task (carry, split, or project promotion) deletes the
> tilde and writes `^name` when that id is free in the destination note.
> A taken name becomes `^name-2` and says so. Folding back writes the tilde
> again only when the promotion stub is the only inbound link; any other
> link leaves the task in place so those links still resolve. A legacy
> trailing `^name` on a requirement or note remains a real anchor and still
> promotes by reuse.
>
> Not the task's own trailing `^id`, not a notebook note's `^id`, and not a
> `[local::]` field.

## Decision

Write a new decision, `local-block-ids-fold-to-caret`. Do not edit
`decisions:task-reqs-are-met-with-their-task` or
`decisions:task-block-anatomy` in place. The claim to record:

A requirement or note bullet inside a task may end in one `^~name`. The
name is unique per owning task, invisible to Obsidian's block index and to
Bob's strict block-ID parser, and becomes `^name` only when that row
becomes a task. Folding back requires that no link outside the promotion
stub targets the block. Rejected alternatives: `@name`, a `[local::]`
field, and giving the child a real `^name` while it is still a requirement
or a note.

## Where the work lands

One recognizer, next to `trailing_block_id_in_line` in
`src/native/collect_done/transform.rs`. Real ids stay exactly what they are.
Local ids are `^~` plus that same alphabet. Prose is everything else,
including `^~` with an underscore or a space.

| Surface | Change |
| --- | --- |
| Requirements | Peel `^~name` in `clean_req_text`. Place `[created_at::]` before it. Semantic text and row keys omit it. |
| Split and carry | Peel local and legacy anchors. Suffix when the id is already used. Notice on a suffix. |
| Fold | New planner beside split: consume the stub, restore the row, refuse when the task has grown or when an outside link exists. |
| Capture | A nested `^~name` is a local id. A nested `^name` stays refused, and the copy teaches `^~name`. A first-level task bullet still uses `^name`. `^~name` on the task line itself is refused: "The task's id is `^name`." Bump the capture grammar version. An additive span kind `local_block_id` does not by itself need a `!` changelog mark; a `!` is for a JSON field that changes meaning. |
| Project promotion and reversal | Same peel and fold. Plugin writer, contract in `docs/task-requirements.md` §8. |
| Ctrl+] and Ctrl+Shift+] | Preserve `^~name` across the note/requirement toggle. In-place fold only when nothing links the id. The cycler lives in bob-plugins; this report scoped it from `docs/reference/plugins/task-status-cycler.md` and did not read the plugin tree. |
| Display | Faint name at rest, raw `^~name` on the caret line, in bob-plugins. |
| Tidy | Report two `^~setup` rows under one task. Do not auto-rename. |
| Docs and memory | `docs/task-requirements.md`, `docs/task-split.md`, `docs/capture.md`, the glossary strand, the new decision. |
| Mac | No parser. Spans only. |

Vectors to extend: RQ (local peel, duplicate inside one task, parent-name
refusal), SP (local reuse, suffix, nested-note split, fold of a bare carry,
refusal when a Today link exists), and a capture case that a nested
`^~crlf` is accepted while a nested `^crlf` still teaches the local form.

## What to leave out

- A second link syntax, `[[#^~name]]`, or any Bob-only target for a folded
  name.
- Rewriting inbound Task Links, Depends-On lines, or relations onto the
  parent at demote time.
- Auto-reversing a task that has gained a dependency, a schedule, or a log.
- A vault migration that rewrites existing `^anchor` values on requirements.
- Local names on notebook notes, section bullets, managed lines, or the
  task line.
- Treating the local name as a reason to give requirements lanes or
  completion state.

## Sources

- `docs/task-requirements.md` §1, §3.3, §4, §6, §8
- `docs/task-split.md` §1–§2 and SP2, SP9, SP37, SP38, SP57
- `docs/task-merge.md` §1–§2
- `docs/capture.md` (nested `^id` is `misplaced_project_task_id`; `^_^` stays prose)
- `docs/reference/cli/capture-task-id.md`
- `docs/reference/plugins/task-status-cycler.md`
- `docs/reference/plugins/bob-navigation-hotkeys.md` (project promotion and reversal)
- `src/native/task_reqs.rs` (`clean_req_text`, `req_anchor_owner`)
- `src/native/task_split/plan.rs` (anchor reuse)
- `src/native/collect_done/transform.rs` (`trailing_block_id_in_line`)
- `src/native/projects/tags.rs` (`strip_trailing_block_id`)
- `src/native/capture_language/project_tasks.rs` (`lex_project_task_id`)
- `src/native/req_instants.rs` (`place_req_birth`)
- `src/native/vault_block_merge/outline.rs`
- `decisions:task-block-anatomy`, `decisions:task-reqs-are-met-with-their-task`,
  `decisions:requirements-carry-their-birth-minute`,
  `decisions:capture-sigils-say-where-what-how`,
  `decisions:mac-capture-is-a-thin-client`,
  `decisions:sync-merges-task-blocks`,
  `decisions:task-deps-are-depends-on-links`
- `glossary:note-bullet`, `glossary:task-requirement`, `glossary:task-split`,
  `glossary:task-link`, `glossary:task-merge`, `glossary:notebook`
- Obsidian Help, [Internal links](https://obsidian.md/help/links)
- Obsidian Forum, [Link nested block](https://forum.obsidian.md/t/link-nested-block/98667)
  (2025; parent block adopts an inner block id)
