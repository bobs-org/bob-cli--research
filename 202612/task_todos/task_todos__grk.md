# Task TODOs are draft markers, not a new kind of task

**Question.** How should a Bob task carry TODOs so a draft is obvious on the task and on its links, and so adding `#agent` asks first?

**Recommendation.** Treat an uppercase `TODO` as the same draft marker SASE already paints in a prompt. Bob scans the task's authored words and its SASE recipe, highlights each marker, and shows one `TODO N` count on the task line and on its links. Adding `#agent` through capture asks with the mail-close card. A deliberate `y` arms the task. Every other key leaves the tag off. The bytes of the task do not change to store the count.

The idea is sound. The warning, the highlight, and the count are one feature. A new checkbox, tag, or task role would fight the anatomy Bob already has.

![Draft markers on a task: gold TODO chips, a TODO 2 count on the task and on two kinds of link, and a confirm card whose safe action leaves the agent tag off.](task_todo_markers__grk_specimen.png)

Gold means "still a draft." The word `TODO` and the count travel with the task. Enter does not arm an agent.

## Is this a good idea?

Yes. A task handed to an agent is a prompt, and SASE already refuses to launch a prompt full of draft markers until you say so. Bob's `#agent` tag is that launch. The gap is that the tag can land on a half-written task, and nothing at the link or on the task line tells you the draft is still there.

The bead's only requirement is the warning. The notes are the rest of the product: render a task that contains a TODO differently, show the count on a task link, and highlight the markers. Shipping the warning alone would nag without showing the drafts. Shipping the paint alone would leave the arm gesture silent.

What I would not build is a second task system. Obsidian already uses the status type `TODO` for an open checkbox. A checkbox under a task is already a requirement (`decisions:task-reqs-are-met-with-their-task`). The role list on a task block is closed (`decisions:task-block-anatomy`). A draft marker is paint over words that are already notes, requirement text, or the recipe.

## What SASE does, and what Bob should copy

SASE's prompt composer treats uppercase `TODO` at a word boundary as a visual draft marker. The header forms are `TODO`, `TODO:`, `TODO(owner)`, and `TODO(owner):`. The header is deep navy `#00005F` on running gold `#FFD700`, the same gold as the Agents-tab running state. Only a header that ends in `:` paints the rest of that line in a quiet italic, the theme foreground blended 30% toward gold. When the first content of a dash-list item is the exact header `TODO:`, that italic runs through the rest of the item, including continuation lines Markdown assigns to it. A checklist, a `TODO(owner):`, and a `TODO:` later in the sentence stay on that one line.

Inline code and fenced code are skipped, so is a lowercase `todo`, and so are `TODOS`, `TODO2`, and `preTODO`. The prompt border shows a navy-on-gold `TODO N` pill for the whole stack. The pill disappears when the last marker is edited away. Selection, search, and the cursor sit above the chip.

Submitting a prompt with one or more markers opens a neutral confirmation, **Keep editing** focused. Approving launches the same text unchanged. The detector for the chip, the pill, and the warning is one function.

That grammar is the right inspiration. Two Bob facts change the shell around it.

Capture, Obsidian, and Bob Mac Capture already share a confirm card for a different dangerous write. Closing a Gmail task shows one calm card, and only a deliberate `y` (Mac: `Y`) confirms. Enter and every other key keep the task. The card is a digest: a dry run returns it and writes nothing; a real run without that digest refuses. Plugins copy the vectors byte for byte. The TODO warning should be that card, with SASE's detector and colors inside it. A new modal would teach a second set of fingers.

Bob Mac Capture draws only what `bob` returns (`decisions:mac-capture-is-a-thin-client`). The scanner and the card live in bob. The Mac paints the pill and the card. It does not detect markers itself.

## What Bob already decided

These records bound the design:

- `decisions:task-block-anatomy` — one closed role set, display-only marks, clients draw from bob's classification. An unrecognized row is a note. A new managed row needs a registry entry, shared vectors, and a glyph before any writer emits it.
- `decisions:task-reqs-are-met-with-their-task` — a non-`#task` checkbox is a requirement. It is met with its owner and is never a scratch checklist.
- `decisions:task-owned-sase-blocks` — a task owns at most one direct SASE fence, in its own zone. The payload stays opaque. Bob does not import SASE to interpret it.
- `decisions:machine-owns-agent-request` — `bob agents requests` is schema 3. Machine ownership is separate from the payload. Zone placement and the opaque payload stay as they were.
- `decisions:capture-edits-sase-blocks` — the bob write that adds `#agent` is capture: `%o:agent` on a marker-only edit, including beside a SASE fence.
- `decisions:task-tags-expand-unique-matches` — a unique prefix can expand to `#agent` inside that same capture path.
- `decisions:mac-capture-is-a-thin-client` — clients render spans and previews bob returns.

A scan of `AGENT_TAG` in bob-cli finds the catalog, the capture parser, teaching rewrites, and bind consuming the tag. Capture is the writer that adds `#agent`. Bind removes it. Retired `#agent_plan` and `#agent_research` already refuse. They are not a second arm path.

Hand-editing the line in Obsidian does not pass through capture. That path cannot grow a modal of its own without a new editor hook. The pill and the requests list cover it. See the adjustments below.

## What the vault shows today

A Dataview task query for the text `TODO` returned one task: this bead's own row, `sase_bob.md` `^tasks-todos`. A list-text query returned one other line, the bare word `TODO` in `prompts/sase_plan.md`, which is a prompt stub rather than a Bob task. This is the task and list corpus Dataview indexes, not a full-text pass over every paragraph.

That is enough to settle two rules.

The title "Add support to tasks for TODOs!" and the notes that say "TODOs" must not count. The character after `TODO` is `s`, so a word boundary rejects it. The note "Any task containing a TODO should be treated" is a real marker under the SASE rule: bare `TODO` between spaces, no colon, so a chip and no italic body. The detector is textual. It does not guess that the sentence is talking about the feature. That false-feeling hit is acceptable, and it is the same rule the prompt composer already uses. Requiring a colon would miss the stub form that prompt already contains, a line whose whole text is `TODO`.

Prose notes already have a different TODO. `bob prose` treats `TODO` and `TBD`, case-insensitive, as "this section is still empty." Highlight annotations have a third `todo` kind, a blue circled check. Neither is this feature.

## Adjustments to the requirements

The bead says: warn before adding `#agent` to any task containing TODOs; render such a task differently; on a task link, show how many; highlight the markers. These changes keep that goal and make it implementable. Each one is a change to the brief.

| Brief | Adjustment | Why |
| --- | --- | --- |
| "A TODO" is undefined | A TODO is SASE's draft marker: uppercase `TODO` at a word boundary, optional `(owner)`, optional colon | The status type `TODO`, a requirement checkbox, prose `TBD`, and the highlights `todo` mark are already taken |
| "Warned" | A mail-close-style card. `y` arms. Enter, Esc, and every other key leave `#agent` off | SASE focuses "Keep editing." Bob's shared card already makes the safe key the default across capture, Obsidian, and the Mac. A hard error would block the case where the marker is the assignment |
| "Any task containing a TODO" | Scan the title, requirement text, notes, drawer names and their notes, checklist rows, continuations, and the SASE recipe text. Skip code, comments, logs, managed link lines, mail wires, and nested tasks | The agent sees those words. A subtask is its own task. A work-log line that mentions TODO is history |
| The count is specified on task links | Also put `TODO N` on the task's own line | The link is a projection. The row you edit should wear the same count |
| Task links, unqualified | Prose links that already earn a status ring get the pill. Dedicated Pomodoro task-link rows get the pill too, and they still do not get a ring | Those Pomodoro rows are the Today surface, and the ring contract deliberately skips them (`docs/task-link-marks.md`) |
| Implied: one new behavior | One detector for the chip, the pill, the card, and `bob agents requests` | SASE's chip, pill, and warning share a function. Split copies will drift |

Rejected for this version, on purpose:

- A new anatomy role, glyph, tag, or checkbox. The closed role set stays closed. Marks stay display-only.
- Folding `TBD` in. Prose emptiness and draft markers are different jobs.
- Holding or skipping dispatch when a live request still has markers. A hand-typed `#agent` is already an explicit arm. Stalling the bridge would trap "TODO: fix the failing test."
- A second confirm inside `bob agents bind`. Bind is how the machine consumes the tag. The human confirm belongs at the moment the tag is added.
- Warning on the retired tags. They already fail closed.
- Rolling a subtask's markers into the parent count.

## The scanner

One Rust function. Plugins and the requests list consume its vectors. The pattern is the SASE header, anchored on a word boundary:

```text
(?<!\w)TODO(?!\w)(?:\([^()\n]+\))?:?
```

Before the pattern runs, drop the same regions task-link marks already ignore: fenced code, `%%` comments, and inline code, in that document order. Frontmatter never sits inside a task block, so the scanner does not look at it.

A match is one marker. The header is the whole match. The body is the rest of the line only when the header ends in `:`. Otherwise the body is empty and only the header chips. If the header is exactly `TODO:` and it is the first content of a dash bullet, the body runs to the end of that item, including continuation lines that belong to it. A checkbox bullet, `TODO(owner):`, and a `TODO:` that is not the first content stay on their own line. Structural list markers keep their own color.

The SASE fence is included as text. Schema 2 and 3 leave that fence out of `snapshot.rows`, so the scanner reads `sase_block.text` on its own. Counting a marker there does not parse the recipe and does not import SASE. Code fences inside the payload are still skipped. That keeps `decisions:task-owned-sase-blocks`: the payload stays opaque, and a draft word inside it is still visible.

Logs, managed link lines, mail wires, and generated agent rows are out. A nested `#task` is scanned when someone looks at that task, not as part of its parent.

## How it paints

Identity by shape, the draft by the word and the count. Color is not the only signal. Gold is close to the in-progress amber, so the capsule and the letters `TODO` do the work. The ring, the requirement diamond, and the note dot stay what they are.

| Piece | Paint |
| --- | --- |
| Header | Bold `#00005F` on `#FFD700`. Same chip in light and dark. It styles the existing characters. It is not a widget, so the caret still edits the word |
| Colon body | Italic. Theme foreground blended 30% toward `#FFD700` |
| Count | A navy-on-gold capsule reading `TODO N`, including `TODO 1`. Absent when the count is 0. It does not change line height, and copy ignores it |
| Task line | The capsule after the title content and before a trailing block id. If an agent link is also on the line, the capsule comes first, then the link and its state chip |
| Prose task link | After the link text, before the robot mark, before an off-clock chip. Same eligibility as the status ring: block links only, no embeds, no code, no comments, no managed edge rows |
| Pomodoro task link | The row in a daily note's `## Pomodoros` that is only a task link. No ring, same as today. The capsule sits after the link. Other ledger rows stay unmarked (`ledger_rows = skip`) |
| Tooltip | Up to four excerpts, then "and N more." No `::` in the tooltip, because Dataview re-scans `innerHTML` |

Selection, search, and the caret win over the chip, which is the bug SASE already fixed once. `prefers-reduced-motion` drops animation. `forced-colors` draws the capsule as `CanvasText` on `Canvas` with a border so the word survives.

Nothing is written into the note. Plugins-off, GitHub, and a phone still show the words `TODO:`.

The paint index follows the task-link mark rules. Render reads memory. A same-note edit updates from the live editor document on that frame. Other files update from a coalesced refresh, on the order of the existing 120 ms task-link pass, and that pass does not read the vault from disk while drawing. The Mac never builds this index. A capture preview and a task-link payload from bob include the count, and the Mac draws the capsule bob describes.

`bob agents requests` gains `todo_count` and a short `todos` list of header plus excerpt on each schema 3 request. Human output shows the same count beside the task. That is an added field on the current schema. Bump the schema only if the sase-bob bridge rejects unknown keys. I did not verify that consumer.

## The warning

```mermaid
---
title: "What happens when capture would add #agent?"
accTitle: "Confirm before arming a task that still has TODO markers"
accDescr: "Capture scans the task. With no TODO markers it writes #agent. With markers it shows one confirm card. A deliberate y writes the tag. Any other key writes nothing."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 16
    wrappingWidth: 220
---
flowchart TD
  CAPTURE["`**Capture**<br/>would add #agent`"]
  SCAN["`**One scanner**<br/>title, notes, recipe`"]
  Q{{"`**Any TODO markers?**`"}}
  ARM["`**Write #agent**<br/>same as today`"]
  CARD["`**Confirm card**<br/>count and excerpts`"]
  Q2{{"`**Deliberate y?**`"}}
  KEEP["`**Write nothing**<br/>#agent stays off`"]
  CAPTURE --> SCAN --> Q
  Q -->|No| ARM
  Q -->|Yes| CARD --> Q2
  Q2 -->|Yes| ARM
  Q2 -->|No| KEEP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class CAPTURE,SCAN,CARD focus
  class Q,Q2 decision
  class ARM outcome
  class KEEP risk
```

Capture writes `#agent` immediately when the task has no TODO markers. When it has any, one card asks, and only a deliberate `y` arms the task.

![Confirm gate: no markers writes the tag, markers show a card, and only y arms.](task_todo_markers__grk_gate.png)

Rendered with Mermaid CLI 12.0.0 at 456×874 px, fit 100% of the research PDF text box.

The card uses the mail-close grammar (`docs/mail-close-card.md`, `docs/capture.md` "Confirming email-task closes"):

- It appears when a capture plan would put `#agent` on a task that does not yet have it, and the scan of the resulting block is greater than zero. A task created in that same capture counts. Unique-prefix expansion to `#agent` counts. A task that already wears `#agent` does not ask again.
- A dry run returns a `todo_agent` object and writes nothing: digest, title, the residence, the count, and the excerpts.
- A real run without that digest exits 1 with `todo_agent_confirmation_required` and writes nothing. A digest that does not match this plan exits 1 with `todo_agent_confirmation_mismatch`.
- The digest hashes the ordered marker spans, header and body text. It does not hash the clock minute. A dry run from a minute ago still confirms. Editing a marker invalidates it.
- One card per gesture. A batch lists every task in that plan that would gain the tag and still has markers. `y` applies the whole gesture. Any other key writes nothing from that step.
- Zero markers: the write stays synchronous and matches today's bytes.
- The card does not jump the queue. If the plan already refuses for mail close, pull-in, or an inbox route, that existing refusal stays the answer.

Copy, for two markers:

```text
Arm #agent on a task with TODOs?
sase_bob.md · 2 markers

  TODO: name the digest field
  TODO: confirm Enter does not arm

y arms the task · Enter, Esc, and every other key leave #agent off
[ Keep untagged ]  [ Arm anyway  y ]
```

One marker says "1 marker." More than four excerpts end with "and N more." The tone stays neutral. Gold is the accent. The card does not scold, and it does not rewrite the markers. After `y`, the agent receives the same text, markers included, which is what SASE does on Launch.

A line someone types `#agent` onto by hand skips the card. The capsule still appears, and `bob agents requests` still reports the count. Dispatch eligibility does not change. The requests warning is information for Bryan and for the bridge, not a hold.

## Conformance vectors

These are the cases the Rust scanner, the plugin twin, and the card should share. Expected count is the number of chips.

| Text | Count | Body |
| --- | --- | --- |
| `TODO` | 1 | header only |
| `TODO:` plus words on that line | 1 | rest of the line, italic |
| `TODO(bryan): pick one` | 1 | rest of the line |
| `- TODO:` as the whole bullet, with a continuation line | 1 | the whole item |
| `- [ ] TODO: measure p95` | 1 | that line only |
| `TODOs`, `TODO2`, `preTODO`, `todo` | 0 | plain |
| `` `TODO: not this` `` and a fenced `TODO:` | 0 | plain |
| `TODO:` inside `%% comments %%` | 0 | plain |
| The same words inside a direct `sase` fence, outside code | 1 | as usual |
| The same words in a Work Log row | 0 | out of the scan |
| A nested `#task` whose own note says `TODO:` | 0 on the parent, 1 on the child | each task owns its count |

The live task `sase_bob.md` `^tasks-todos` is the acceptance note. Its title and the "TODOs" notes contribute nothing. The sentence "containing a TODO should" contributes one bare chip. Arming it with `%o:agent` raises the card. Enter leaves the line untagged. `y` writes `#agent` and leaves the sentence in place.

## Build order

1. The scanner, the vectors, and `todo_count` / `todos` on `bob agents requests`.
2. The capture card, wired like mail close, with the same digest on the CLI, in Obsidian, and on the Mac.
3. The paint: task line, prose links, Pomodoro task-link rows. The plugin copies the vectors. The Mac draws bob's count.

That is a large bead because it crosses capture, requests JSON, and two renderers. The contract above is small: one detector, one card, one capsule.

## Recommended solution

Add no new task role, tag, checkbox, or stored count.

Detect SASE's draft marker in the task title, in authored child text that is not a nested task, and in the SASE recipe as raw text. Skip code, comments, logs, and managed lines. Highlight the header in navy on gold. Highlight a colon-body in warm italic, extending through a dash item only when the item starts with the exact header `TODO:`.

Show `TODO N` on the task line and on task links, including Pomodoro task-link rows, which keep their current lack of a status ring. Hide the capsule at zero.

When capture would newly add `#agent` and the count is positive, show one mail-close card. `y` writes the tag and keeps the markers in the text the agent will read. Any other key writes nothing. A task with no markers is unchanged from today. Report the same count on `bob agents requests`. Do not stall dispatch, and do not ask a second time at bind.

## Sources

- SASE prompt contract: `docs/reference/tui/prompt-input.md` in the sase repo. Detector and colors: `src/sase/ace/tui/widgets/_todo_highlight.py`. Confirm: `src/sase/ace/tui/widgets/_prompt_input_bar_submission_actions.py` (`Keep editing` focused, Launch on approve). Gold `#FFD700` is `RUNNING_COLOR`.
- Bob anatomy and agent arming: `decisions:task-block-anatomy`, `decisions:task-reqs-are-met-with-their-task`, `decisions:task-owned-sase-blocks`, `decisions:machine-owns-agent-request`, `decisions:capture-edits-sase-blocks`, `decisions:task-tags-expand-unique-matches`, `decisions:mac-capture-is-a-thin-client`.
- Paint and confirm contracts: `docs/task-link-marks.md`, `docs/agents.md` (agent chip, task-link robot, requests schema), `docs/mail-close-card.md`, `docs/capture.md` (email-task close confirmation).
- Prose stubs, a different feature: `src/native/prose/outline.rs` (`TODO` and `TBD`, case-insensitive).
- Vault, 2026-12-22, read-only Dataview: the only task text containing `TODO` is `sase_bob.md` `^tasks-todos`. The only other indexed list line is the bare `TODO` in `prompts/sase_plan.md`.
