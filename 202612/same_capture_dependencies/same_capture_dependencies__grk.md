# Depending on another task in the same capture

A bulk capture should be able to say "this task waits on that task I am capturing with it" without inventing a route and a block id twice, and without caring which line comes first. The vault already stores that wait as one Depends-On link. The missing piece is a draft-local way to name the other task.

**Recommended spelling.** `&-` means "this task needs the previous task in this capture." `&^id` means "this task needs the task in this capture whose block id is `id`," in either order. `*-` and `*^id` are the same edges written from the other end. Bob resolves those tokens to ordinary `&note:block-id` / `*note:block-id` edges, mints a block id when the target has none, and writes the same Depends-On line, `[dependsOn::]` field, `[?]` status, and BLOCKS mirror it writes today. The full spelling, the planner order, and the preview are in [Recommended solution](#recommended-solution).

This is a good idea. The useful version is small. Several nearby versions would feel clever and then feel wrong.

## The task

`bob.md` ^local-dep-capture-syntax, captured 2026-12-21, says: add capture syntax for depending on tasks that are captured in the same bulk capture, and think hard about the UX. The note under the task is the whole spec. This report turns that into a design.

"Bulk" here means one `bob capture` draft with more than one item: a blank-line batch, or an `@route` list whose bullets are items. It includes a draft Bryan types in the capture panel. It does not mean only a `%t` template.

## What already works

Dependencies are one managed line on the dependent, `⛓️ **DEPENDS ON:**`, and the task stays Blocked `[?]` while any prerequisite is open (`decisions:task-deps-are-depends-on-links`). Capture already writes that line:

- `&note:block-id` means the task being captured needs that existing task.
- `*note:block-id` means that existing task needs the task being captured.

Both are documented in `docs/capture.md` ("Adding prerequisites with '&'", "Blocking existing tasks with '*'"). Bob Mac Capture only renders what `bob capture-parse`, `bob capture-complete`, and `bob capture --dry-run` return (`decisions:mac-capture-is-a-thin-client`).

A same-draft edge is already possible when the prerequisite is planned first and both tasks carry block ids. The list chapter says so: a later bullet may name a task an earlier bullet creates, because items plan in order against staged content (`docs/capture.md`, the list table row for `- Deploy &dev:build`). `resolve_prerequisites` in `src/native/capture/dependencies.rs` looks the block id up in staged note text, and `staged_note_index` includes notes created earlier in the batch.

I confirmed that with `bob capture --dry-run` against a temporary vault whose Tasks plugin data defines Blocked `[?]`. Grammar reported by `bob capture-parse` was 52.

This draft:

```text
@bob
- Design the parser ^design
- Implement the parser &bob:design
```

plans both tasks into `bob.md`. Design stays Ready `[ ]` with `^design`. Implement is born Blocked, with a minted `^implement-parser`, `[dependsOn:: bob__design]`, and a Depends-On child `[[#^design]]`. The dry-run says it would depend on "Design the parser".

The blank-line form does the same when the ids are fully spelled:

```text
Design the parser @bob^design

Implement the parser @bob^impl &bob:design
```

Implement keeps the typed `^impl` and `[id:: bob__impl]`. A second item with no route lands in `mac_inbox.md` and links `[[bob#^design]]`. The batch really does see the earlier task.

Putting the Pomodoro link on the root, `- Design the parser :design`, links Design as Next under today's plan and leaves Implement Blocked. Putting the link on the dependent instead, `- Implement the parser :impl &bob:design`, does not link Implement. The dry-run says `not linked (waits on [[bob.md#^design]])`, with `link_guard.reasons: ["local_dependency"]`, and Design's prerequisite row moves `[ ] → [*]`. That promotion is the existing rule: a new task that would have been Next raises its open prerequisites, and a Blocked new task is not linked (`docs/capture.md`, Pomodoro-linked tasks, and `docs/task-dependencies.md` §13.5).

Two limits showed up in the same runs.

Forward references fail. This draft:

```text
@bob
- Implement the parser &bob:design
- Design the parser ^design
```

refuses item 1 with `no task with block ID ^design in bob.md` before Design is planned. `*bob:impl` on the earlier line fails the same way: `*` cannot name a task that appears later in the draft. There is no way today to write the goal first and the prerequisite second, even if both ids are typed.

Unnamed tasks have nothing to point at. This draft writes two Ready tasks and no carets:

```text
@bob
- Design the parser
- Implement the parser
```

A plain new task gets a block id only when something already needs one: a typed `^id` or `:id`, a `*` / `~~` / snooze / merge-in, or an open `&` whose BLOCKS mirror mints the dependent (`src/native/capture/plan.rs`, `needs_new_task_id`, and `plan_new_task_dependencies`). The prerequisite of a chain is none of those, so it is born without an id unless Bryan types one.

`&-` and `&^design` are not syntax today. `bob capture-parse` reports both as an open prerequisite picker (`needs: ["task_dependency"]`). `bob capture` refuses `&-` with: finish typing the `&note:block-id` modifier. The tokens are free. No successful capture uses them.

## Critique

The task is worth doing. Capture is where a chain is born: design, then implement, then tests, typed as one breath. The working draft above asks Bryan to pick a route, invent an id, repeat both on the next line, and keep the prerequisite above the dependent. That is storage identity leaking into the moment of composition. Block ids belong on the vault line. The draft should talk about the other task in the draft.

I would not take a different product path.

A second picker after submit ("which of these wait on which") matches the spirit of `decisions:unblocked-tasks-are-offered` for closes, and it is the wrong gesture here. The draft is the choice. A later picker cannot be retyped, stashed, or passed to `bob capture` as text. The panel is a thin client of that text.

Nested bullets are the wrong model. A first-level bullet under a task is a note, a drawer, or a requirement (`decisions:capture-bullets-mirror-the-task-block`, `decisions:task-reqs-are-met-with-their-task`). Those children are met with the parent. A prerequisite is a task of its own, with its own walk row, and closing the dependent must not close it (`decisions:task-deps-are-depends-on-links`).

An automatic chain across every item in the draft would make three unrelated errands a pipeline. Silence is the wrong default for an edge that Blocks a task and can pull a link out of today's Pomodoro.

Title matching ("depend on the line that says Design") fails the moment two titles share a word, and it repeats a lesson already recorded: on real dependency pairs, wording found the true prerequisite in the top 5 only about 20% of the time, which is why the similar-tasks band is a duplicate heads-up and not a relation finder (`decisions:similar-tasks-are-a-settled-heads-up`). The band's `&` action may still insert a vault `&note:id` for an existing task. A sibling in this draft is a different row.

Item numbers (`&2`) look tidy and rot while typing. Inserting a line above both tasks changes what `2` means without changing who sits next to whom. The separate task ^numbered-capture-refs wants numbers for existing picker rows (`2#read`). Draft syntax should leave that namespace alone.

Reordering the planner so prerequisites are inserted first would scramble the note. People expect the draft's order to be the note's order. The fix for forward references is to reserve identities, insert in draft order, and apply a forward mirror when the later task lands. It is not to capture the tasks in dependency order.

## Requirement adjustments

The task states the goal and leaves the UX open. These are the adjustments I would hold the implementation to. Each one is a change to the implied requirement, not a restatement of it.

1. **The syntax is capture-time only.** The vault gains no new line, field, tag, or status. A resolved token is an ordinary dependency edge. Calling the feature `local_dependency` in JSON would collide with the Blocked reason of that same name (`link_guard.reasons` already uses `local_dependency` for "blocked by its own Depends-On line"). The parse field should be `draft_ref`.

2. **Both draft shapes, one grammar.** List bullets and blank-line items share `&-` and `&^id`. Today the short `^id` exists only under an `@route` list; a blank-line item spells `@route^id`. The new tokens must not grow a third spelling per shape.

3. **Either order, on purpose.** `&-` is relative: it means the task directly above, so inserting a task between them retargets it, and the preview must show the new title before Return. `&^id` is stable across inserts and across order. Forward `&^id` is part of the feature. A design that only legalizes the workaround ("later line, earlier id") will feel broken the first time the goal is typed first.

4. **Do not promote the root just because a chain exists.** A plain chain leaves the root Ready and the rest Blocked. Starting the chain is the existing `:id` on the root, which links that task as Next. `:id` on a task that is Blocked by the chain still refuses the link and raises the open prerequisite, and the preview says `not linked` before Return. That is current behavior. The new tokens inherit it.

5. **Show the status the batch will actually write.** In the `:impl &bob:design` dry-run, item 1's `task_line` stays `[ ]` while item 2's prerequisite row says Design is `[*]`. The staged note is right and the first card is stale. Once `&-` makes this common, every card in the dry-run shows the checkbox after the whole batch, including promotions caused by later items.

6. **Templates do not grow draft refs in this change.** A `%t` row is an independent capture after expansion. `&-` on every row would make row 1 illegal and would chain people who wanted copies. Refuse `&-`, `&^`, `*-`, and `*^` in a template with a teaching error that points at a list. Vault `&note:id` inside a template stays valid.

7. **The Mac change is part of the feature, and it stays a renderer.** Bob parses, completes, and previews. The panel draws titles. An older panel already decodes `note` and `block_id` as optional and ignores unknown keys (`CaptureParseRelationshipMarker` in bob-mac-capture). It will show the raw token until it learns `draft_ref`. Ship the panel in the same effort so the raw token is not the lasting UI.

8. **No new sigil.** `@` says where, `#` names a place or a type, `%` says how (`decisions:capture-sigils-say-where-what-how`). `&` already means "this needs that" and `*` already means "that needs this." The new tokens are forms of those two sigils. `^` inside `&^id` is the block id it already is.

## Alternatives I would not ship

| Spelling | What it does well | Why it loses |
| --- | --- | --- |
| Keep today's `&note:id` and document the list trick | Zero grammar, and the dry-run above already works | The id is typed twice, the route is typed twice, and the prerequisite has to be planned first |
| `&2`, item ordinals | Short | Inserting a line retargets the edge, and it crowds ^numbered-capture-refs |
| Match another item's title | No ids to invent | Ambiguous, and title similarity is a poor dependency finder |
| `%chain` on the whole draft | One mark for a pipeline | Unrelated items become a pipeline, and a diamond has no spelling |
| Post-submit picker | Explicit, like successor offers | The draft stops being the source of truth |
| Nested tasks | Reads like an outline | Children are notes and requirements, not blocking tasks |
| Topological insert | Forward refs fall out | The note order stops matching the draft |

## Recommended solution

### The draft Bryan types

A chain, no ids:

```text
@bob
- Design the parser
- Implement the parser &-
- Write the tests &-
```

Design is Ready. Implement needs Design. Write the tests needs Implement. Bob mints the three block ids. The note order is the draft order.

Start that chain today by linking the root:

```text
@bob
- Design the parser :design
- Implement the parser &-
- Write the tests &-
```

Design is Next, with a Task Link. The other two are Blocked and unlinked. Their open prerequisite is Design, which is already Next, so nothing else is promoted.

A diamond, named because the edges are not "the line above":

```text
@bob
- Design the grammar ^grammar
- Design the preview ^preview
- Implement both &^grammar &^preview
```

Goal first, named:

```text
@bob
- Ship the parser &^impl
- Implement the parser ^impl &^design
- Design the parser ^design
```

The same goal-first chain written from the prerequisite's end:

```text
@bob
- Ship the parser
- Implement the parser *-
- Design the parser *-
```

`*-` on Implement means Ship needs Implement. `*-` on Design means Implement needs Design. This is the `*` dual, and the docs should teach it in one sentence under the `&-` examples. Leading `*` stays a bullet or literal, which is the rule that protects `*italic*` and list markers, so `*-` is a trailing token. `&-` may lead or trail, because `&` already may.

Blank lines are the same tokens. The route lives wherever it already lives:

```text
Design the parser @bob

Implement the parser &-

Write the tests @bob &-
```

`&-` and a vault prerequisite compose. The vault token is unchanged:

```text
@bob
- Implement the parser &bob:choice-field-rules &-
```

That task needs the existing `bob.md` ^choice-field-rules and the previous item in the draft.

### What each token means

| Token | Edge | Target |
| --- | --- | --- |
| `&-` | This task needs the previous task item | Nearest earlier item that creates or names a task. An earlier Pomodoro operator, note pull, or other non-task is an error, not a skip |
| `&^id` | This task needs the draft task whose block id is `id` | Exactly one item in this draft that requests `^id` or `:id`. Any position |
| `*-` | The previous task item needs this task | Same "previous task item" rule |
| `*^id` | The draft task `id` needs this task | Same unique-id rule |

`&-` is the whole token. `&-foo` stays an ordinary unfinished `&` query. `&^` with nothing after it opens the draft-anchor picker. A typed id uses the existing block-id alphabet: letters, digits, and `-`.

Repeating `&-` on one item is one edge, the same idempotent repeat `&note:id &note:id` already is. `&^id` on the item that declares `^id` is a self-dependency and uses the existing self-dependency refusal, with the task's title in the message.

A child line's trailing `&-` belongs to that item's parent task, which is where a trailing `&note:id` already lands. List bullets are separate items, so `&-` on a bullet means the previous bullet.

### Resolution

Parse is still lexical and vault-free.

1. Classify exact `&-`, `&^id`, `*-`, and `*^id` before the "no colon means the picker is open" branch in `scan_modifier_with_sigil` (`src/native/capture_language/dependencies.rs`).
2. Emit a normal `dependencies[]` or `blocked_tasks[]` entry plus `draft_ref`.
3. Before any item is inserted, reserve a route and a block id for every new task the draft creates. A typed `^id` or `:id` wins. A task that is the target of `&-` or `*-` and has no id is minted with `mint_block_id`, the same helper `*` uses, against ids already reserved in the destination note.
4. Bind every `&^id` / `*^id` to that table. Then plan items in source order. When the target is already staged, write the edge with today's `plan_new_task_dependencies` / blocked-task pass. When the target is later in the draft, write the dependent with the resolved id on its Depends-On line and queue the target's `[id::]` stamp, BLOCKS mirror, resident effects, and promotion until that item is inserted.
5. Cycles, including a cycle that runs through a forward edge, refuse the batch before any write. The message names titles.

Insertion order stays source order. Only the mirror and the lane update move later, and only until the target item lands. External `&note:id` is untouched: its target must exist on disk or in an earlier staged note, as today.

```mermaid
---
title: "How does a same-draft dependency get stored?"
accTitle: "Same-draft dependency storage"
accDescr: "A draft token reserves a route and block id. Tasks are inserted in draft order. The Depends-On line is written immediately when the target is already staged, and the mirror is applied when a later target lands."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 18
    wrappingWidth: 220
---
flowchart TD
  TOKEN["`**Draft token**<br/>&- or &^id`"]
  RESERVE["`**Reserve identity**<br/>route and block id`"]
  INSERT["`**Insert in draft order**<br/>note order unchanged`"]
  Q{{"`**Target already staged?**`"}}
  NOW["`**Write the edge now**<br/>Depends-On and mirror`"]
  LATER["`**Queue the mirror**<br/>apply when it lands`"]
  STORE["`**Ordinary Depends-On**<br/>same vault edge as today`"]
  TOKEN ==> RESERVE ==> INSERT ==> Q
  Q -->|Yes| NOW ==> STORE
  Q -->|No| LATER --> STORE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class TOKEN,RESERVE focus
  class Q decision
  class INSERT,NOW,LATER,STORE outcome
```

A draft token becomes an ordinary Depends-On link. Tasks stay in draft order, and a forward target receives its mirror when that later item is staged.

Rendered with Mermaid CLI 12.0.0: 465.062 × 788 px, fit 100%.

### Refusals

The batch stays all-or-nothing. Copy names the token the user typed.

| Situation | Message, in substance |
| --- | --- |
| `&-` or `*-` on the first task item | `&-` depends on the previous task in this capture, and this is the first one |
| Previous item is not a task | `&-` depends on the previous item, and that item is not a task. Name one with `&^id` |
| `&^missing` and no item requests that id | no task in this capture is named ^missing. Add ^missing to that task, or depend on an existing task with `&note:missing` |
| Two items request `^design` | ^design names 2 tasks in this capture (bob.md and mac_inbox.md). Give one of them a different id |
| Cycle | these tasks would wait on each other: Ship the parser and Design the parser |
| Template row | `&-` belongs on a list or a blank-line task, not in a template |
| Project `^prj` needs a resident of its own note, or a descendant project | the existing refusal. A draft ref does not loosen `decisions:projects-block-from-prj-line` |

A `^id` that already exists in the destination note still fails the existing duplicate-id check. Re-running the same draft after a successful capture fails that way, which is what we want.

### Preview and the panel

The dry-run is the picture. Return stays a submit, the same rule the similar-tasks band uses. Cards after the batch plan:

```text
1/3  Design the parser                         [ ] Ready
     blocks  Implement the parser

2/3  Implement the parser                      [?] Blocked
     needs  Design the parser
     blocks  Write the tests

3/3  Write the tests                           [?] Blocked
     needs  Implement the parser
```

With `:design` on the first line, card 1 shows `[*] Next` and the Pomodoro row, and cards 2 and 3 stay Blocked. With `:impl` on a blocked line, that card shows `not linked (waits on Design the parser)` and card 1 shows the promotion. The words are the ones human output already prints (`⛓ would depend on`, `⛔ not linked`). The new part is that card 1's checkbox matches card 2's story.

The panel draws that from bob. A chain is a quiet "needs" row on each card, the sibling's title, and the item index as a caption (`2 · Implement the parser`). No graph, no new color, no modal. The index is display-only. It is never written back into the draft as `&2`.

Typing `&` in a multi-item draft opens the existing prerequisite picker with a first section, "In this capture," ahead of the vault:

- The previous task item is first, badge `above`, and accepting it inserts `&-`.
- Another item that already has `^id` inserts `&^id`.
- Another item with no id inserts `&^<slug>` and a companion edit that appends `^<slug>` to that item. The slug is `mint_block_id` of its current title, so the caret Bryan sees and the caret the vault gets are the same one. `bob capture-complete` returns the companion as an additive `companion_edits` array of `{start, end, text}` beside the existing replacement. The client applies it. Bob chooses the text.

`*` gets the same section, inserting `*-` or `*^id`.

A fading row can say "Named that task ^design-parser" when a companion edit lands. That is the same kind of "next time" hint capture aliases already use.

### Wire

`schema_version` stays 1. Fields are additive. This is not a `!` contract break under `decisions:bob-cli-releases-ride-a-daily-train` as long as old clients keep decoding. The grammar revision advances.

```json
{
  "raw": "&-",
  "quoted": false,
  "range": { "start": 40, "end": 42 },
  "draft_ref": { "kind": "previous" }
}
```

```json
{
  "raw": "&^grammar",
  "quoted": false,
  "range": { "start": 16, "end": 26 },
  "draft_ref": { "kind": "anchor", "block_id": "grammar" }
}
```

`note` and `block_id` stay present once resolution has filled them, and they stay absent while the token is only lexical. `CaptureParseRelationshipMarker` already treats both as optional. `blocked_tasks[]` uses the same `draft_ref` for `*-` and `*^id`. There is still no direction flag on `dependencies[]`.

`capture-complete` context values stay `task_dependency` and `blocked_task`. Draft rows are ordinary candidates with an additive `draft_ref` and the replacement string (`&-`, `&^grammar`, `*-`, `*^grammar`). Vault rows are unchanged.

Dry-run and real capture share the planner. JSON `task_line` on every item is the final staged line. `dependency_update` stays the structure documented today, with resolved notes and block ids, never the raw `&-`.

### Docs and decisions

- `docs/capture.md`: one grammar-at-a-glance row for `&-` / `&^id`, a short section under "Adding prerequisites with '&'", and the `*-` sentence under "Blocking existing tasks with '*'". The list table gains a row whose draft is `- Implement &-`.
- `docs/guides/add-prerequisites.md`: one extra step, "A task in the same capture," with the three-line `@bob` chain and the `:design` variant for starting it.
- A new decision when the behavior lands: draft tokens `&-` and `&^id` resolve to ordinary Depends-On edges, forward mirrors wait for the target item, and the note order is the draft order. The decision cites this report and `decisions:task-deps-are-depends-on-links`.

### Tests that lock it

| Id | Draft, in substance | Result |
| --- | --- | --- |
| D1 | `@bob` list, second bullet `&-` | Second task Blocked on the first. First has a minted id. Note order matches the draft |
| D2 | Blank-line `&-` across `bob.md` and the inbox | Link is `[[bob#^…]]` |
| D3 | Goal first, `&^design`, anchor on a later line | Edge exists. Implement is Blocked. Design is Ready |
| D4 | Two anchors, one fan-in | Depends-On lists both, in typed order |
| D5 | `*-` goal-first chain of three | Stored edges run bottom toward the top. Titles in the cycle message if closed into a loop |
| D6 | `:id` on the root, `&-` below | Root linked Next. The rest Blocked and unlinked |
| D7 | `:id` on the blocked task, `&-` above a Ready root | `not linked`. Root promoted to Next. Both cards show the final checkbox |
| D8 | First item `&-` | Teaching error. Vault unchanged |
| D9 | Previous item is `+2` | Teaching error. No skip |
| D10 | `&^id` declared twice | Ambiguous. Names both routes |
| D11 | `&^id` plus a vault `&note:id` | Both edges |
| D12 | Cycle through a forward anchor | Batch refused. Files byte-identical |
| D13 | `%t` row containing `&-` | Teaching error |
| D14 | `^prj` in the draft depending on a new resident bullet | Existing project refusal |
| D15 | Second capture of the same ids | Duplicate block id. No second edge |
| D16 | `capture-parse` of `&-` and `&^id` | `draft_ref` set, `needs` empty, spans cover the token |
| D17 | Picker accept on an unnamed sibling | Replacement plus one companion edit. The sibling line gains the minted caret |

## What I would leave alone

Successor offers, the similar-tasks band, numbered picker refs, relation `~` / `~~`, and capture's own-prerequisite drop (`decisions:capture-link-drops-blocking-deps`) stay as they are. A later `@route:id` in the same batch may still drop a prerequisite this draft just added, which is the documented interaction of a link gesture with a Blocked target. The preview has to show that drop if both gestures are in one draft. I would not special-case it.

Plugin keymaps stay on their current dependency picker. This feature is capture text.

## Evidence

- Task text: `~/bob/bob.md` ^local-dep-capture-syntax.
- Contract: `docs/capture.md` (multi-item capture, lists, `&`, `*`, requested block ids) and `docs/task-dependencies.md` §13.5 and §14.
- Planner: `src/native/capture/dependencies.rs` (`staged_note_index`, `resolve_prerequisites`, `plan_new_task_dependencies`) and `src/native/capture/plan.rs` (`needs_new_task_id`, `format_task_line_with_status`).
- Lexer: `src/native/capture_language/dependencies.rs`. A token with no colon is an open picker, which is why `&-` currently refuses instead of capturing.
- Live dry-runs on 2026-12-21, grammar 52, temporary vault, Tasks Blocked status configured. Backward `@bob` / `&bob:design` captured as described. Forward `&bob:design` refused with `no task with block ID ^design in bob.md`. Unnamed siblings had no carets. JSON item 1 kept a `[ ]` task line while item 2 reported the prerequisite status as `*`.
- Panel decode: bob-mac-capture `Sources/CaptureCore/CaptureModels.swift`, `CaptureParseRelationshipMarker`.

Decisions that govern the recommendation: `decisions:task-deps-are-depends-on-links`, `decisions:capture-link-drops-blocking-deps`, `decisions:projects-block-from-prj-line`, `decisions:unblocked-tasks-are-offered`, `decisions:similar-tasks-are-a-settled-heads-up`, `decisions:mac-capture-is-a-thin-client`, `decisions:capture-sigils-say-where-what-how`, `decisions:capture-bullets-mirror-the-task-block`, `decisions:task-reqs-are-met-with-their-task`, `decisions:bob-cli-releases-ride-a-daily-train`.
