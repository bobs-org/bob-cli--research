# TODO support for Bob tasks

> **Request.** Lead the design of TODO support for Bob tasks (`bob-cli-13l`): warn
> before `#agent` is added to a task that contains TODOs, show how many TODOs a linked
> task has, and highlight the TODOs. Critique the plan, call out changed requirements,
> and end with a recommendation.

Researcher `cld`, 2026-12-22. Vault figures come from a read-only scan of `~/bob` that day.

## Bottom line

**Build it, but keep it small.** The warning is the valuable part. An agent handed an
unfinished task has to guess, and the best time to catch that is just before `#agent`
is added. The count and the highlight are cheap once the detector exists.

Three choices matter most:

1. **A TODO is `TODO:`, with the colon.** Don't copy sase's bare-word rule. It would
   flag this very task, which only talks about TODOs.
2. **Warn, never refuse.** Show the TODOs, then let a second Enter arm the task anyway.
3. **One detector for everything.** What is lit is what is counted, and what is
   counted is what triggers the warning.

![Mockup in light and dark themes: lit TODO markers in a task, a TODO 2 pill on the task line and after a task link, and the Delegate warning](task_todo_markers__cld_assets/todo_mock.png)

*Mockup rendered for this report, not a screenshot of working code.*

## What the vault says

| Measure | Result |
| --- | --- |
| Tasks scanned | 6,844 (689 open) |
| Tasks with a TODO, sase's rule | 4 (3 open) |
| Tasks with a TODO, colon rule | 2 (2 open) |
| Lines matched in all notes, sase's rule | 109 |
| Lines matched in all notes, colon rule | 12 |
| Tasks that link an agent now | 58, none with a real TODO |

- **Every real one uses the colon.** I found four real TODOs that Bryan wrote in tasks:
  the two open today, plus two in the git history of `bob.md` and `sase.md`. All four
  begin their row with `TODO:`. I only searched the history of the main task notes.
- **They can sit in a requirement.** On 2026-12-13 a row went from
  `- [ ] TODOThe section heading` to `- [ ] TODO: The section heading comes from…` to a
  finished requirement in about a minute.
- **They can also linger.** `bob.md#^capture-notifications` has said
  `TODO: describe what this would be used for!` since 2026-11-08. That is the task this
  warning is for.
- **sase's rule is wrong half the time here.** Its two extra tasks are this one
  ("Any task containing a TODO should…") and an old `@TODO:` import.

## What sase does

sase shipped this for its prompt composer in July
(`src/sase/ace/tui/widgets/_todo_highlight.py`, `docs/reference/tui/prompt-input.md`).

| sase behavior | For Bob |
| --- | --- |
| Chip, count, and warning share one detector | **Keep.** This is its best idea |
| Confirm before launch, with "Keep editing" focused; approval launches the text unchanged | **Keep** |
| Code spans and fences never count | **Keep** |
| Navy `#00005F` on gold `#FFD700`, after four color commits | **Keep.** Contrast is 12.9:1 in either theme |
| `TODO N` count pill | **Keep** the wording |
| Bare `TODO` counts | **Change.** Task notes discuss TODOs; draft prompts rarely do |
| Text after `TODO:` turns warm italic | **Drop.** Bob rows already carry links, chips, and italic timestamps |

## Critique of the plan

**It is a good idea, for a narrow reason.** TODOs are rare and no current agent task has
one, so this prevents a plausible mistake, not a frequent one. That argues for a warning
and two marks, and against new statuses, walks, or dashboards.

**The requirement as written has four gaps:**

- **"Containing TODOs" is undefined.** Matching the word would make the warning cry wolf.
- **`#agent` has several entrances.** Guarding only the Task Card misses capture and
  hand typing.
- **"Before" is impossible for hand typing.** A dialog in mid-word would be worse than
  the problem.
- **A warning can be right to ignore.** Research agents are often sent to answer the
  open question, so a hard block would be wrong.

### Approaches I rejected

| Approach | Why not |
| --- | --- |
| A `#draft` tag or a new status | A second fact to maintain; it goes stale. A TODO disappears when it is resolved |
| Make tasks with TODOs Blocked | Lanes are Bryan's or derived from dependencies (`decisions:task-lanes-are-sticky`) |
| Refuse `#agent` outright | Breaks the research case |
| Hold the request at dispatch | Dispatch cannot tell "armed anyway" from "typed by accident" without storing consent on the task |
| Turn each TODO into a requirement | A requirement describes the work. A TODO says the description is unfinished |
| Reuse sase's detector | Bob imports no SASE code, and the rule should differ |

## The design

### What counts as a TODO

A marker is either of these:

- `TODO:` or `TODO(name):` anywhere in live text, uppercase only;
- a row whose whole text is `TODO`, with an optional final `.`, `!`, `?`, or `…`.

```text
(?<![\w#@])TODO(?:\([^()\n]+\))?:(?!:)
```

The rule teaches itself, because the marker lights up when the colon is typed. To
mention one without counting it, use backticks.

| Text | sase | Bob |
| --- | --- | --- |
| `- TODO: good support for "took panel"` | 1 | 1 |
| `- [ ] TODO: The section heading comes from…` | 1 | 1 |
| `- TODO(bryan): pick a name` | 1 | 1 |
| `- TODO` | 1 | 1 |
| `- TODO write the copy` | 1 | **0** |
| `- Any task containing a TODO should be treated…` | 1 | **0** |
| `- @TODO: Finish this checklist` | 1 | **0** |
| `- any task containing TODOs!` | 0 | 0 |
| `` - ask about `TODO:` syntax `` | 0 | 0 |

`- TODO write the copy` is the one real cost: it looks like a TODO but stays unlit.

### Which rows count

**Count the text an agent would be handed.** Bob already defines that text as the title
and rows of the `bob agents requests` snapshot (`docs/agents.md`).

| Counts | Does not count |
| --- | --- |
| Task title | Nested `#task` rows, which carry their own count |
| Requirements still pending | Requirements dropped `[-]` or carried `[>]` |
| Notes, including notes in drawers | Drawer titles, so a drawer named TODO is fine |
| Unchecked checklist rows | Checked checklist rows |
| Continuation lines | Logs, managed link lines, `⚠️ AGENT:` rows |
| | Code, comments, link targets, URLs, field values, struck text |
| | The `sase` fence, whose payload Bob treats as opaque |

A closed task shows no count and no highlight. To resolve a TODO, delete the marker,
delete the row, or strike it through.

### How it looks

**The marker** is a gold chip on the literal text.

- Use a CSS mark, not a replacement widget. Text stays editable, Vim motions are
  unchanged, and the cursor needs no reveal behavior.
- Pad with about `0.18em` and an equal negative margin, so nothing shifts as it lights
  up. My first mockup used `box-shadow`, which left notched corners.
- Leave bullets and diamonds alone. Each row has one marker owner
  (`decisions:task-block-anatomy`).

**The count** is a small `TODO N` pill in the same colors. It appears in two places:

- after the title on the task's own line, so a folded task still shows it;
- after a task link, before any agent mark or `🔑`.

It never shows zero. The tooltip lists the first three TODOs, then `+N more`.

**Gold needs a decision on paper.** Bob's color table gives yellow to In Progress. I
would still use gold: the pill is solid and spells out "TODO", so color is not the only
signal, and it matches sase. Being rare, it can afford to be loud.

### Which links show the count

Reuse the rules for the existing agent mark: links that qualify for a status ring, plus
Task Link rows under Pomodoros. The target must be one open task. Embeds and the managed
`DEPENDS ON` / `BLOCKS` / `LINKS` rows stay unmarked at first, as they do for agent marks.

**Counting needs a new source.** The current link resolver knows the target's own line,
not its children, and marks may not read files while rendering. Add a small index:

1. Read a linked note once, off the render path, through `cachedRead`.
2. Skip it at once if it lacks the string `TODO`. Only 131 of 7,748 notes have it.
3. Store counts per block ID, and refresh when that note changes.
4. Use the live editor text for links within the same note.
5. Until a count is known, show nothing.

### The warning

It triggers only when `#agent` is **gained** by an open task with at least one TODO.
Removing the tag, or re-adding one already there, never asks.

| How `#agent` is added | What happens |
| --- | --- |
| Task Card → Delegate (`d`) | The banner shows the TODOs as soon as it opens. Choosing Do, Plan, or Research then asks for `↵` again |
| Task Card → Tags (`g`) | The footer names the TODOs; a second `↵` applies |
| Several tasks at once | One combined warning, reusing the second `↵` that batches already need |
| Capture (`%o:agent`, or a typed `#agent`) | The live preview shows the warning before Return |
| Typed by hand in Obsidian | When the cursor leaves the line: a notice with **Remove #agent** |

```text
2 TODOs left in this task
  TODO: good support for "took panel"
  TODO(bryan): pick the confirm copy

↵ arm anyway   ·   t go to first TODO   ·   Esc keep editing
```

- **Never ask twice.** Delegate already has a confirm screen for recipe changes. If both
  apply, show them on one screen.
- **In capture, one Return is enough if the warning was visible.** If Return beats the
  preview, Bob refuses once and shows it. `--refuse-override` already works this way.
- **Capture checks the result, not the syntax.** Compare tasks before and after the
  staged edit, as the Gmail close guard does. Every spelling is then covered by one rule.
- **Plain `bob capture` in a terminal** prints the warning and still writes.

### After "arm anyway"

Add a `todos` list and count to each `bob agents requests` record. The bridge can then
tell the agent: "This task has 2 open TODOs. Treat them as open questions, and say how
you resolved each." This also limits the damage when a hand-typed tag slips through.

I could not open the `sase-bob` repository, so that last step is unverified. This bead
does show that task notes reach the agent word for word.

## Changes to the requirements

| # | Change | Why |
| --- | --- | --- |
| 1 | **Narrowed:** a TODO is `TODO:`, `TODO(name):`, or a bare `TODO` row | The word alone is wrong for 2 of 4 tasks |
| 2 | **Clarified:** warn and confirm, never refuse | Research may be the way to resolve it |
| 3 | **Relaxed:** a hand-typed `#agent` warns just after, not before | Nothing sensible can interrupt typing |
| 4 | **Added:** capture is covered too | It is another way to add `#agent` |
| 5 | **Added:** the count also shows on the task's own line | "Rendered differently" should hold where the task lives |
| 6 | **Added:** subtasks, logs, code, and closed work don't count | Otherwise history and quotes inflate the number |
| 7 | **Added:** the agent is told about TODOs left in | Makes "arm anyway" safe |
| 8 | **Limited:** highlighting applies inside tasks only | Prose notes have their own TODO stub report in `bob prose` |

## Risks

- **Two languages, one rule.** Bob needs it in Rust and in two plugins. Shared test
  vectors are the established cure; put them in `tests/fixtures/task_todos/`.
- **A wrong count is worse than none.** Hence no pill while a count is unknown.
- **Capture speed.** New tasks need no extra reads, and tagging an existing task already
  loads its note. The plan must still show before-and-after timings
  (`decisions:capture-keystrokes-have-latency-budgets`).
- **Short window after hand typing.** This task was picked up five minutes after it was
  created. The notice has to appear promptly.

## Recommended solution

Build the design above in four steps. Each is useful by itself.

1. **The rule (bob-cli).** Add one pure module beside `task_anatomy.rs`, shared vectors,
   a `docs/task-todos.md` contract, and `todos` in `bob agents requests`.
2. **The warning in Obsidian (bob-navigation-hotkeys).** Cover Delegate, Tags, and the
   hand-typed notice. This delivers the one formal requirement, so it comes before the
   visuals.
3. **The marks (bob-ledger-tools).** Add the chip, the count pill, the link index, and a
   session toggle. This can run alongside step 2.
4. **Capture (bob-cli, then Bob Mac Capture).** Add the preview warning and the
   "must have been on screen" guard. Lit markers in the panel can follow.

Then ask `sase-bob` to pass open TODOs to the agent, and record two decisions: what
counts as a TODO, and that TODOs warn but never block.

**Leave out** a TODO walk, a dashboard section, lane or priority effects, `FIXME`/`TBD`,
and any hold at dispatch. Revisit them if open tasks with TODOs grow well past today's two.

**One question for Bryan:** should `- TODO write the copy`, with no colon, count? I
recommend no. If yes, count a bare `TODO` only when it starts a row; that still leaves
this task's own notes unlit.

## Evidence

- **sase:** `_todo_highlight.py`; commits `5839250965` (highlight), `6d6cf8e773` (navy),
  `da207ba769` (code excluded), `dc6ef5fade` (launch confirm).
- **bob-cli docs:** `agents.md`, `task-link-marks.md`, `frees-marks.md`,
  `task-tag-marks.md`, `capture.md`, `reference/mac-capture/capture-previews.md`.
- **bob-plugins:** `docs/task-card.md`, `docs/agent-chips.md`,
  `355-picker-task-card-delegate-stage.js`, `317-task-card-tags-stage.js`,
  `284a-plugin-task-link-marks-resolve.js`, `171-relation-index-lifecycle.js`.
- **Decisions that govern this:** `task-block-anatomy`, `task-owned-sase-blocks`,
  `task-card-tags-toggle-catalog`, `capture-tags-existing-tasks`,
  `capture-edits-sase-blocks`, `mac-capture-is-a-thin-client`,
  `capture-keystrokes-have-latency-budgets`, `similar-tasks-are-a-settled-heads-up`.
- **Vault scan:** excluded `.git`, `.obsidian`, `.bob`, `_conflicts`, `lit_review`, and
  `xlib`. Task counts come from a script that approximates Bob's parser.
- **Mockup source:** `task_todo_markers__cld_assets/todo_mock.html`.
