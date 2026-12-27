# Task stamps: press a capture draft, from a chip or from Capture

**Question.** What should “better task templates” and the “new task chip” be, given `%t` templates, copy chips, command chips, `#agent`, and `starts after`?

**Answer.** Build **stamps**: named, vault-synced capture drafts that one gesture presses into the vault. A **stamp chip** is the Obsidian button for a stamp. The capture panel gets the same shelf. Do not extend the `%t` shelf, do not put `#agent` on the standing GTD rows, and do not treat this as the habit-badge half of forever tasks.

This note is a design recommendation. The press rule in the figure is proposed, not shipped.

## Verdict

The request is a good idea, and most of the machinery already exists. The papercut on `gtd_daily` is real: a copy chip holds a one-line agent brief, and Bryan copies it by hand into a new task. Capture can already create that task, tag `#agent`, file a SASE block, link `starts after`, and link the task into today. What is missing is a named draft and a one-gesture press.

Ship that press. Keep mail-merge (`%t`) as mail-merge. Leave interactive terminal copy chips as copy chips. Leave habit counts and red badges as their own task.

## What is already true

### `%t` is a mail-merge shelf, not a task blueprint

`%t` on the first capture item expands one item per row (`{0}`…`{N}`). A successful capture stores only the block, never the rows, on a host-local shelf (`capture-templates`, default cap 36, path under `$XDG_STATE_HOME`). Bob Mac Capture opens that shelf with Control-T and inserts the block as one undo. Command-S saves the current `%t` draft. The app renders `bob capture-templates list` and does not parse the grammar (`decisions:mac-capture-is-a-thin-client`).

That shelf is the wrong store for a daily agent brief:

- It is per machine, mode `0600`, and trimmed by least-recent use. A chip in a vault note has to resolve on athena, apollo, and the Mac.
- Entries are unnamed content hashes. The face of a chip needs a stable id and a human label.
- `%t` refuses clips, `@@`, and Pomodoro operators, and a template draft is one of the drafts where Bob will not suggest an agent home. An `#agent` task needs a home and a block id (`agent_home_required`).
- Rows are the point of `%t`. A review brief has no row data.

Keep Control-T and `%t` for “Apply to {0}” waves. Stamps are a sibling, not a mode of that shelf.

### Chips already have a family, and Ctrl+Enter already has jobs

Copy chips (`copy:` / `copy[Label]:`, `bob-copy` fences) copy literal text. Command chips (`run:` / `bob-run`) run a `bob` command through Command Mode. Both are calm capsules: a solid well, a tinted body, geometry that does not grow the line. Copy is blue because links and command chips use the theme accent, inline code is cyan, and task lanes are red, green, and yellow. `⌘↵` runs the command chip under the cursor and never completes the task or advances the walk.

Ctrl+Enter already completes the task under the cursor (task status cycler), including a Blocked `[?]` row, and on the walk’s landing row it advances the walk (`decisions:answering-advances-the-walk`). In the capture panel, Control-Return captures and opens the note. In Command Mode, Ctrl+Enter runs or applies a preview.

The GTD rows in the screenshot are the walk’s checklist. A loose “only chip in this task” rule, which command chips use for `⌘↵`, would make Ctrl+Enter on **Summarize yesterday** spawn an agent instead of closing the chore. That is the wrong default.

### The GTD copy chips are three different things

Read-only query of `gtd_daily.md` (2026-12-27), checked against the task screenshot:

| What is on the row | Example payload | What it is |
| --- | --- | --- |
| Period prompt | `` `copy[summary prompt]: Summarize yesterday's daily note (…bob periods brief yesterday…). %m:@xlarge` `` | An agent brief, including a SASE model directive |
| The same shape, twice | `last-week prompt` appears on **Weekly review** without `%m:@xlarge`, and on **Start last week's review draft** with `%m:@xlarge` | Two buttons, one name, two payloads |
| Quarter and year | `last-quarter prompt`, `last-year prompt`, and the matching “start the draft” rows | Same split |
| Interactive command | `` `copy: bob gcal ack -n 7` `` with “a ack · n note · s skip” | A terminal session, not a task |
| Already a command chip | `` `run: bob task reconcile` ``, and the sync / Keep / bank chips in the screenshot | Leave them |

The standing rows are Tasks recurrences (`[repeat:: every day when done]`, Monday, quarter, year). The open lines shown have no block ids. Recurrence keeps reqs, named drawers, and open subtasks, and leaves relations behind (`decisions:bob-owns-recurring-occurrence-spawn`). A `starts after` link authored on this Monday’s row will not be on next Monday’s row.

### Agent launch already has a contract

- `#agent` on a task with a block id and a home outside the inboxes links that task into today, under the first open untimed Pomodoro of its type, at most once a day (`decisions:agent-tasks-land-in-today`).
- A SASE fence is one direct child. Bob stores the bytes and does not interpret them. A missing fence still launches, by legacy routing. A present fence with empty text is only valid when the fence names a machine (`sase @apollo`); otherwise sase-bob treats that shape as a contract error. An empty fence is not a blank recipe.
- `starts after`, when listed in `relations.agent_wait_labels`, holds the source’s agent until the target has landed (Done, or an agent in Review / accepted with outcome `done`). The task itself is not Blocked (`decisions:agents-wait-on-their-tag`).
- One capture can create several tasks and relate them with `~-|"starts after"` or `~^id|"starts after"` (`decisions:same-capture-dependencies`). The label already has a description; a new label would need one before first use (`decisions:relation-labels-carry-descriptions`).

So the brief’s guess is right that the new tasks should go through capture, and wrong that the SASE block “can probably be empty.” For these prompts the copied text **is** the block, `%m:@xlarge` included. Where there is truly no recipe, omit the fence. Do not write an empty one.

## Critique

**The idea is sound.** The checklist should stay a human checklist (“done once the agent runs, or when the summary is already drafted”). The agent work should be a real task with `#agent`, a home, a block id, and a recipe. One press should replace copy-then-paste.

**A second template language would be a bad idea.** `%t`, snippets (Ctrl-G, S / Ctrl-G, T), copy chips, and command chips already overlap in people’s heads. Another stored draft that is “like templates, but more powerful” will be filed on the wrong shelf.

**Putting `#agent` on the recurring row would also be a bad idea.** The row is the reminder and the escape hatch. Its next occurrence does not inherit relations. Ctrl+Enter on that row means “I am done with this chore,” which must remain true when yesterday’s note was already written by hand. The agent task is a different object, created when the chip is pressed.

**“Any target file?” does not need a new chip field.** Capture’s `@route` is the home. `#agent` then links today. A chip parameter for “current vs somewhere else” would duplicate the route.

**Forever tasks are only half the same feature.** That note asks for on-demand pull at the start of capture, and for daily counts and red badges (water, pushups, GTD cleanup). Stamps cover the pull. They do not count repetitions or paint badges. `::` is also a poor sigil: a leading `:` opens the task-link picker, and `::` is already the move-choice teaching error. Do not obsolete the forever-tasks bead. Rephrase its first requirement as “use stamps,” and leave the badge requirement open.

**Multi-task chips are already bulk capture.** A stamp body can be several items separated by a blank line, with `~-|"starts after"` between them. No new list syntax.

## Adjustments to the requirements

These are deliberate changes to the bead’s wording. Each one is justified above.

1. **Name.** Call them **stamps**, not templates, saved tasks, routines, or “new task chips.” The chip is a **stamp chip**. The mail-merge shelf keeps the word template.
2. **Ctrl+Enter is only inside the chip.** Click always presses. Ctrl+Enter presses only when the caret is inside that chip’s span, and the command consumes the key before the task cycler. The “only chip on the line / in the task” fallback is for copy and for `⌘↵`, not for this chord. The capture panel does not use Ctrl+Enter for stamps.
3. **Recipes are the copied brief, or absent.** Do not migrate a prompt into an empty fence. Omit the fence when a stamp has no recipe.
4. **Migrate only the period-prompt chips.** `summary`, `last-week`, `last-quarter`, and `last-year`. Leave `` `copy: bob gcal ack -n 7` `` as a copy chip: the row is an interactive terminal session. Leave existing `run:` chips alone.
5. **Unify the duplicated prompts.** The human “still empty? launch …” chip and the “start the draft” chip for the same period should name one stamp, the one that carries `%m:@xlarge`. Today they share a label and differ by that directive.
6. **`starts after` only between stamps.** Week-draft waits on today’s summarize stamp. Quarter and year “finish the human review first” stay prose on the checklist. Those chores have no stable block id, and a relation on the recurring row will not survive the next spawn.
7. **Idempotent for the day, unless the stamp says `again`.** A second press jumps to today’s task. It does not file a twin. Habit stamps that should repeat opt into `again`.
8. **Catalog in the vault, bob-owned.** Not the host-local `%t` file, and not a per-host journal. Prompts are note content.
9. **No capture-grammar bump.** `bob capture-stamps press` expands a stamp into ordinary capture text (real block ids, real locators) and submits that text. `{^}` never reaches the capture parser.
10. **Vault migration is a gated command Bryan runs.** Implementing agents do not hand-edit `gtd_daily.md`.

## Recommended design

### The object

A stamp is one capture draft plus a small header:

```yaml
# .bob/stamps.yml  — bob is the only writer; the vault syncs it
stamps:
  - id: summarize-yesterday          # letters, digits, hyphens
    label: Summarize yesterday
    again: false                     # default
    after: []                        # other stamp ids, in order
    draft: |
      Summarize yesterday's daily note @gtd_daily^{^} %o:agent #periods
      ```sase
      Summarize yesterday's daily note (`bob periods brief yesterday` prints the instructions and evidence).
      %m:@xlarge
      ```
  - id: last-week-draft
    label: Last week draft
    again: false
    after: [summarize-yesterday]
    draft: |
      Update the last-week period note @gtd_daily^{^} %o:agent #periods
      ```sase
      Update the last-week period note (`bob periods show last-week` prints its path).
      %m:@xlarge
      ```
```

`{^}` is a press-time mint, not a `%t` field. The stored file is the source of truth; the chip stores only the id. Editing the brief once changes every chip that names it. The spawned task’s fence is the historical copy of what the agent received.

`after` is expanded by press, not stored as a hardcoded block id. Press ensures each predecessor for today, then emits `~^<that id>|"starts after"` on the new item. Same-capture relations already know how to mint and wire that edge. If today’s predecessor has already landed, the new task is still created and the link is still written; agent-wait releases immediately because the target has landed. If the predecessor is still open, the new agent waits. That is the weekly-after-daily case, without a relation on the recurring checklist.

Quarter and year stamps follow the same shape and do not list `after`. Their checklist lines already say to finish the human review first.

### Press

```mermaid
---
title: "What does one stamp press do?"
accTitle: "Recommended stamp press rule"
accDescr: "A press jumps to today's open task, shows today's done task when the stamp is once-only, or captures a new task after ensuring any predecessor stamp."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 16
    wrappingWidth: 220
---
flowchart TD
  PRESS["`**Press**<br/>Chip click or shelf Return`"]
  TODAY{{"`**Today's task?**`"}}
  JUMP["`**Jump**<br/>No write`"]
  SHOW["`**Show done**<br/>No second task`"]
  PRED{{"`**Has after?**`"}}
  ENSURE["`**Press predecessor**<br/>Same rule, first`"]
  WRITE["`**Capture**<br/>One all-or-nothing draft`"]
  PRESS --> TODAY
  TODAY -->|Open| JUMP
  TODAY -->|"Done, once"| SHOW
  TODAY -->|Missing or again| PRED
  PRED -->|No| WRITE
  PRED -->|Yes| ENSURE
  ENSURE -->|Then| WRITE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class TODAY,PRED decision
  class WRITE,ENSURE outcome
  class JUMP,SHOW muted
```

*Recommended press rule, not current behavior.* One press jumps to today’s open task, shows today’s finished task when the stamp runs once, or captures a new task after any predecessor stamp. The two arrows into Capture are alternatives: exactly one of them writes.

Rendered with Mermaid CLI 12.0.0 at 679×826 px, fit 96.1%. The PNG was checked: each branch is labeled, and a second press of a once-stamp does not reach Capture.

Identity is the block id, so capture’s duplicate-id refusal stays the race backstop:

| Stamp | Block id Bob writes |
| --- | --- |
| `again: false` | `st-summarize-yesterday-20261227` |
| `again: true`, first today | `st-water-20261227-1` |
| `again: true`, next | `st-water-20261227-2` |

Ids use the existing alphabet: letters, digits, and `-`. A second press of a once-stamp looks up that id. Open: focus it in Obsidian, or in the capture panel report the locator and write nothing. Done: focus it and write nothing. Missing: capture. `again: true` allocates the next free suffix and always captures.

A chip press passes the source task when the row has a block id, so a later design can key off the occurrence. V1 keys off the calendar day. That matches “summarize yesterday” and “start Monday’s draft,” which are once per day even if the checklist occurrence id changes. It is the wrong key for “drink water” four times; those stamps set `again: true` and do not pretend to be daily reviews.

Press is one `bob capture` of the expanded draft. Failure writes nothing. A linking problem follows the agent-today rule: the tag still lands, and pickup can repair the link.

Home is whatever `@route` the draft names. These review stamps name `@gtd_daily`, which is an area note, not an inbox, so `#agent` is legal. The today link is the existing automatic one. A stamp with no route is refused at save time when the dry run reports `agent_home_required`. There is no silent “current file” special case beyond what the draft already says. From the capture panel, you edit the draft if you want a different home; you do not get a second target picker on the chip.

### The chip

Syntax, same grammar as copy and run:

```markdown
launch an agent with `stamp[Summarize yesterday]:summarize-yesterday`
```

- Prefix `stamp`, lowercase, first in the code span. Optional `[Label]:`. Payload is the stamp id, then nothing else.
- With the plugin off, the span still reads as code. Source mode stays source.
- An unknown id renders dimmed, like a refused command chip, and a click shows Bob’s reason. It does not copy and does not write.
- The face is the label, or the stamp’s configured label when the span has none. The id is not the reading text.
- A multi-line body stays in the catalog. The chip does not become a fence. Prompt length is why the face is a label.

Look, matching the copy-chip capsule so the line does not move:

- Well: solid indigo, independent of the theme accent, glyph Lucide `plus` in the on-accent color. CSS variable `--bob-stamp-chip-hue`, same override pattern as `--bob-copy-chip-hue`.
- Body: 10% fill, 50% border, label in the text font at weight 500. Unlabeled face uses the configured label, still in the text font, because an id is not a command you read.
- Hover, press, focus, and failure match the copy chip’s state table, including one Notice on failure and no toast on success. Reduced motion, print, and PDF keep the copy-chip rules: print as plain code.
- When today’s task is open, the well’s glyph swaps to `arrow-up-right` in the same box. Tooltip: “Open today’s task”. When today’s task is done and `again` is false, the glyph is `check` and the tooltip names the done task. No persistent pulse.
- Tooltip otherwise: “Click or ⌃↩ to create”, plus the dry-run capsule Bob returns (“1 task · #agent · waits on Summarize yesterday” / “2 tasks”). The keycap sits inside the chip, tertiary ink, and is drawn only while the caret is in the span. It does not sit at the end of the checklist line, where `⌃↩` already means done.
- Click: primary release inside the chip, under 4 px, same as copy. Alt+Click opens the authoring card. Live Preview does not move the caret on mousedown.

Authoring reuses **Make or edit chip** (Mod+Shift+Y). The Kind row gains a third segment, Copy | Run | Stamp, with the same Tab cycle and the same header well. Stamp’s text field is the capture draft. A live dry run sits under it: task count, homes, `#agent`, waits. Save is blocked when the dry run would refuse. Save writes the catalog through Bob, then writes the span in one editor transaction. Switching kind keeps the label and does not invent a draft from a copy payload; converting a prompt chip is an explicit “Use as recipe” action that wraps the copy text in a one-task draft (`@gtd_daily^{^} %o:agent` plus a `sase` fence). That is the migration gesture, used by the gated command below, not by a drive-by click.

### Capture panel

Ctrl-G’s leader today is `U` (line case), `S` (insert snippet), `T` (new snippet). **Ctrl-G, P** opens the stamp shelf. `P` is free on that leader.

The shelf is a thin client of `bob capture-stamps list`:

- Rows show the label, the id, and Bob’s one-line dry-run capsule. Letter accelerators come from a unique label prefix, the same way type accelerators claim a letter.
- Return presses the selected stamp.
- `e` checks that stamp’s draft into the editor as one undo, without pressing. Command-S, while a stamp is checked out, saves the definition. Discard releases the checkout. This is parallel to the `%t` checkout and does not share its slot: a draft is either a `%t` checkout or a stamp checkout.
- A nonempty ordinary draft can be saved as a new stamp from the same shelf (“Save draft…”). Bob refuses the save when `--dry-run` would refuse the press.
- Control-T stays the mail-merge shelf. The two lists are not tabs of one window.

From a cold capture that is four keys after the global hotkey: hotkey, Ctrl-G, P, unique letter, Return. On the chip it is one click, or Ctrl+Enter with the caret in the span.

Keystroke budgets (`decisions:capture-keystrokes-have-latency-budgets`) apply to typing in the editor, not to the press. The shelf list is cached the way the template shelf is cached. Press is a writer, sequenced like Command Mode: save open Markdown editors, then one `bob` write, then let Obsidian reload. A press never completes the checklist row and never advances the walk.

### CLI

Do not add a subcommand under `bob capture`. Free text would swallow it. Add a sibling group, on the pattern of `capture-templates`:

```text
bob capture-stamps                 # bare = list, read-only
bob capture-stamps list
bob capture-stamps show ID
bob capture-stamps save            # stdin or --id, writes .bob/stamps.yml
bob capture-stamps delete ID
bob capture-stamps press ID        # expand, then one bob capture
```

`press` accepts `--dry-run` and `--format json`. JSON includes the expanded draft, the block ids, `action` (`create`, `jump`, `show-done`), and the capture result when it wrote. Help follows the CLI rules: alphabetical options, a short alias for every public long option, color where it helps. Old spellings are not required on day one; do not nest this under `bob task` (that noun is for vault-wide task rewrites).

Mac Capture and Bob Chips call `list` and `press`. They do not expand `{^}` themselves.

### First migration

One gated `bob capture-stamps seed-gtd-daily` (name flexible), dry-run by default, writes the four stamps and replaces the prompt spans. It does not touch `run:` chips, the `gcal ack` copy chip, or the backtick keystroke examples (`` `==` ``, `` `r` ``).

| Stamp id | Chips that should name it | `after` |
| --- | --- | --- |
| `summarize-yesterday` | The daily **Summarize yesterday** prompt | none |
| `last-week-draft` | **Weekly review** “still empty?” and **Start last week's review draft** | `summarize-yesterday` |
| `last-quarter-draft` | **Quarterly review** “still empty?” and **Start last quarter's review draft** | none |
| `last-year-draft` | **Yearly review** “still empty?” and **Start last year's review draft** | none |

The quarter row’s sentence “when last week’s draft is due too, one agent can do both, week first” stays inside that stamp’s fence as instructions to the agent. It is one task, not two stamps. The checklist title can shrink to “launch `stamp[Last week draft]:last-week-draft`” once the seed has run; the seed should do that shrink so the row stays readable.

After a press, the human still checks the chore off when the agent has run or the note was already drafted. V1 does not auto-complete the source row. That coupling can be a later offer; it is not required to make the chip trustworthy.

### What the implementer should not build

- A `%t` flag that means “this template is a stamp.”
- A `::` capture sigil.
- Habit counts, red badges, or period-note tallies. Point the forever-tasks bead at stamps for on-demand creation only.
- Empty `sase` fences, `#agent` on the recurring checklist line, or `starts after` aimed at the checklist occurrence.
- A stamp press that uses the task-scoped Ctrl+Enter rule.
- Client-side capture parsing in the plugin or the Mac app.

## Why this is the reliable, pleasant version

The reading line stays a short labeled capsule, in the same geometry as the chips already on that page. The well is a plus, so it does not look like copy (blue) or run (accent play). The key that creates work is visible on the control that creates work, and the key that finishes the chore keeps the rest of the line. A second press the same morning opens the task you already made. Weekly after daily is a real agent wait between two tasks born in capture, which is the path `relations.agent_wait_labels` and same-capture `~` already implement. The prompt lives in one vault file both machines sync, and the task that actually runs keeps its own copy of the fence.

## Decisions

- `decisions:mac-capture-is-a-thin-client` — shelf and chip call Bob; they do not parse or write the draft themselves.
- `decisions:agent-tasks-land-in-today` — `#agent` plus a home and a block id is how the new task enters the day.
- `decisions:agents-wait-on-their-tag` — `starts after` holds the agent, not the task.
- `decisions:task-owned-sase-blocks` — one fence, opaque bytes, Zone placement Bob already owns.
- `decisions:bob-owns-recurring-occurrence-spawn` — relations do not travel with the next occurrence, so the wait cannot live on the checklist row.
- `decisions:same-capture-dependencies` — `~-` / `~^id` already wire tasks born together.
- `decisions:relation-labels-carry-descriptions` — reuse `starts after`; do not invent a label.
- `decisions:capture-keystrokes-have-latency-budgets` — press is a command, not an editor keystroke.
- `decisions:answering-advances-the-walk` — Ctrl+Enter on a landing row completes and advances; the chip must not take that chord for the whole line.

## Open points for the plan, not for another research pass

- Confirm Ctrl-G, P against the Mac keyboard page at implementation time. If `P` has been taken, pick another free leader letter. Do not take Control-T, Control-S, or Control-Return.
- Stamp id length is bounded only by the block-id alphabet today. If a limit shows up in review, truncate the date form, not the human label.
- Whether a done once-stamp should offer “Run again” on a second modifier click. Default is no: the tooltip shows the done task, and a new stamp id is how you mean a different brief.
