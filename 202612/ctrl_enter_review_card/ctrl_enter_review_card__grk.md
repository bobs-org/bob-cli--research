# Ctrl+Enter on a REVIEW task should open the run, then close

> Independent design research for bob-cli-16m, vault task
> `sase_bob.md#^ctrl-enter-review-evidence` ("Start showing useful information about
> the agent's work/runtime when `<ctrl+enter>` is used on a task with review
> status"). Written 2026-12-25 by researcher grk, from bob-cli, the sase checkout,
> sase-bob, and the bob-plugins sources the keymap and Agent Card live in.
> This report does not read the other swarm reports.

## Verdict: build it, as a close-time reading of the existing Agent Card

Yes. This is a good idea. Ctrl+Enter is the key Bryan uses to finish the row
under the cursor, and a REVIEW row is finished only in the sense that an agent
is waiting on him. The key currently completes the task and never shows the
return. The Agent Card already holds the run, and it already binds Enter to
"Accept & close", but only after a click, only for a dispatch run, and only
behind `agent_card.actions`. It also hides the evidence list and settles the
task through `bob agents accept`, which skips the Took card, the mail
confirmation, question filing, successor offers, and the `]s` advance.

The feature should be that missing moment: Ctrl+Enter on a REVIEW task opens
one sheet, writes nothing, and lets the next key decide. Enter then performs
today's Ctrl+Enter close when the run has actually returned. After that close
commits, `bob agents accept` settles the agent note. Needs-you and failed runs
open the same sheet and do not close on Enter.

Extend the Agent Card. Do not add a second modal, a stored review checkbox, or
a live call into SASE.

## What "review status" already means

REVIEW is a lane Bob reads, not a checkbox Bryan sets
(`decisions:review-is-read-from-the-agent`). A task is in it when the line is
`[/]`, the row is visible, and its own line links an agent that waits on Bryan
by the agent-walk rule (`decisions:agent-walk-counts-waiting-tasks`):

| Walk group | Agent states | What Bryan is looking at |
| --- | --- | --- |
| Needs you | `needs_you` | The run is asking. It has not returned. |
| Failed | `failed` | The run ended without a usable return. |
| Review | `review`, `review_thin` | The run returned. `review_thin` means no evidence. |

`reviewLaneGroup` in bob-ledger-tools is that test, and `api.isInReview` is
`reviewLaneGroup(task) !== null`. A superseded note (`next`) does not count.
A returned run with a pending change request does not count either, except
while it is still `needs_you`. If the note is missing, damaged, or still
indexing, the task stays PENDING and today's Ctrl+Enter must keep closing it.
An invalid `agents:` config makes the lane unavailable; the key must fail open
to today's close, never to a blocked key.

`]s` does not know this lane. It still treats every `[/]` as PENDING.
`]a` visits these tasks and never writes or advances
(`decisions:agent-walk-counts-waiting-tasks`).

## What Ctrl+Enter does on that row today

`task-status-cycler` claims Ctrl+Enter in `handleToggleOpenDoneAfterBank`
after the bank-row and Gap Note claims. A `[/]` task, and a dedicated Task
Link to one, goes through the ordinary close: Tasks status, `[closed_at::]`,
the Mail Close Card, question filing, the Took card when the row is eligible,
successor offers, and one `]s` advance when the gesture started on a landing
(`decisions:answering-advances-the-walk`,
`decisions:closing-a-planned-task-asks-how-long-it-took`,
`decisions:ctrl-enter-leaves-pre`,
`decisions:questions-file-before-done`). Nothing in that path reads the agent
note.

The chip beside the agent link is the only on-row signal: `✓ review · 3`,
`✓ review · no evidence`, `? Needs you`, `✕ failed`. Its tooltip can carry the
summary. The evidence itself is on the agent note, in the managed region, as
`**Evidence (N)**` plus inert item lines. `bob agents show` returns those
items as `evidence_items` and the host-resolved suffixes as `evidence_links`.

The Agent Card (`142n-agent-card-model.js`, painted from
`buildAgentCardElement`) is a 36em column with tabular numerals, no animation,
a state pill, the summary, a "Check it" line from `verify`, a solid
Host-attested box, and a dashed Agent-says box. Agent-says is the outcome word
and the evidence *count*. The same cached note read that fills History parses
only the timeline. The commits, pull requests, and paths Bryan would use to
judge the work are not on the card. Dispatch chips open the card on click.
Manual-bind chips stay plain labels. Accept, Request changes, and Drop spawn
`bob agents accept|redo|drop`, and only when `agent_card.actions` is on and
`origin` is `dispatch`. Enter is Accept, and only in `review` or
`review_thin`.

`bob agents accept` completes an eligible open task and sets the note to
`accepted`. It refuses a recurring task, leaves an open Gmail Task open, and
refuses an unfiled question. It does not open the Took card, does not walk,
and does not offer successors. If the task is already Done, accept updates
only the note. That last rule is what makes the composition below safe.

Closing the task by the cycler already drops it out of REVIEW and off the
Agents Dash (`taskClosed` skips the row). The note can sit in `review` after
the line is `[x]`. The chip hides because the line is closed. The file still
says the run is waiting.

sase-bob is the writer of those facts, not a UI. A `done` or `partial` return
with evidence becomes `review`; without evidence, or with no return block, it
becomes `review_thin`; a failed run with no response becomes `failed`
(`docs/macro.md`). Harvest then stamps host-attested `host_outcome`,
`host_commits`, `host_artifacts`, `model`, `host`, `launched_at`, and
`ended_at` from the host's own completion record. The agent's summary,
verify, outcome, and evidence stay the agent's claims. SASE's
`aggregate_clan_runtime` can subtract plan and question waits from wall-clock
time for the TUI. That number is not on the agent note, and the Obsidian
plugin does not call SASE.

## Critique

The request is the right key and the right moment. Three readings of it would
ship the wrong product.

**A new panel that only displays, with Enter wired to `bob agents accept`.**
That matches the note "Enter should close the task" and matches the Agent
Card's current Enter. It also drops the close ritual the keymap exists to
run. A planned task would close with no Took card. A `]s` landing would not
advance. A Gmail Task would skip `y`. A question might file, because the card
already files before accept, but the rest of the pipeline would not run.
Two closes will drift the first time one of them grows a rule.

**Opening the Agent Card unchanged.** Chip-click already does this for
dispatch runs, and the card still shows "2 evidence items" where the work
is. Manual `#bob` binds, which are `origin: bind`, would get a view-only
card whose Enter does not close. The keymap would feel broken on the runs
Bryan launches by hand.

**Enter always closes, including Needs you and Failed.** The note suggests
this, and it is the adjustment to refuse. Needs you means the agent stopped
to ask. Failed means the return never arrived. The same Enter that means
"I have seen the work" would abandon an unanswered gate or bury a failure.
The sheet is there so those states can look different.

The approach I would take is the one below. It keeps one visual object (the
Agent Card), one task-close pipeline (the cycler), and one note-settle
(`bob agents accept` after the close). SASE and sase-bob stay as they are.

## Adjustments to the request

These change the note's sketch. Each one is a requirement, not an open option.

1. **Enter closes a returned run only.** On `review` and `review_thin`, Enter
   runs today's Ctrl+Enter close. On `needs_you` and `failed`, Enter does not
   close the task. The sheet is still the Ctrl+Enter result for every REVIEW
   state, because "review status" is the whole lane.
2. **The close stays the cycler's close.** Enter resumes the gesture
   Ctrl+Enter interrupted. Took, mail `y`, question filing, successors, and
   the `]s` advance stay where they are. `bob agents accept` runs only after
   that close has committed the task Done, and only for a non-recurring
   `review` or `review_thin` run, with `--expect-state` set to the state the
   sheet showed. Accept's existing "task already Done, update the note" path
   is the epilogue. A cancelled Took card, a refused mail confirm, or an
   unfiled question that stops the close accepts nothing.
3. **A fast second Ctrl+Enter does not confirm.** Reuse the walk's short
   settle, about 350 ms, and swallow Ctrl+Enter, Enter, and `]s` while the
   sheet is appearing. After that, a second Ctrl+Enter confirms only for a
   returned run. Needs-you and failed ignore it. The morning-review journal
   behind `decisions:ctrl-enter-leaves-pre` is why: extra presses land inside
   two seconds, and this sheet exists so a habitual press cannot finish the
   row unseen.
4. **`review_thin` says "Close anyway".** Same Enter. The evidence well is
   the warning, in the warning tone the thin pill already uses: "No evidence.
   The agent called this done without anything to open." The button label
   matches the well.
5. **This sheet's accept, redo, and drop follow bob's rules, for every
   origin.** `bob agents accept`, `redo`, and `drop` already allow a manual
   bind. The card's dispatch-only, default-off switch would make Ctrl+Enter
   a dead end on `#bob` runs. Gateway answers stay behind
   `agent_card.gateway_answers`. They talk to the network. The three note
   verbs do not.
6. **The Took card stays a second question.** When the close is eligible,
   Enter on the review sheet dismisses it and the Took card opens with its
   own Enter (five minutes ending now). One Enter must not both accept the
   work and record a duration.
7. **Desktop Obsidian is the v1 surface.** Mobile keeps today's close, as
   the Took card's v1 does. Mac Capture's `!note:id` + Return should grow
   the same sheet later, rendered from `bob agents show -f json`
   (`decisions:mac-capture-is-a-thin-client`). v1 still parses evidence from
   the managed region the show command already models, so a Swift client
   never grows a second parser.
8. **The sheet fails open.** A missing, damaged, or not-yet-indexed note, or
   an unavailable agents config, does not claim the key. Ctrl+Enter closes
   as it does today.
9. **Recurring rows close through the cycler and do not call accept.**
   Accept refuses them (`invalid_value`) and leaves the note in review. The
   sheet adds one muted line on a recurring row: "This closes one
   occurrence. The run stays in review."
10. **Chip-click Enter stays Accept & close for v1.** The keymap is the
    task. Changing the dash and the chip at the same time would give Enter
    two implementations of "settle" with no cursor to resume. The follow-up
    is to let Accept & close delegate to the cycler when an editor is
    already on that task line.
11. **No new config switch.** Esc, `q`, and Ctrl+[ leave the sheet and the
    task open (`decisions:q-and-ctrl-bracket-mirror-esc`). `q` types only
    inside the redo field.

One addition, called out because the note did not ask for it: after a
committed close of a returned run, the note becomes `accepted`. Today the
line goes to `[x]` and the note can remain `review`. The dash hides that
note because the task is closed, so the lie is quiet. Settling the note is
what "I accepted this work" means, and accept-after-Done is already the
supported write.

## The sheet

One column, the Agent Card's column: max-width 36em, 0.6em rhythm, tabular
numerals, no entrance animation, actions wrapping on a narrow window. Forced
colors keep the host box solid and the agent box dashed. Reduced motion stays
off. Agent-authored strings are `textContent`. Nothing the agent wrote is a
link or a button.

The close sheet leads with the task, not the bead id. The bead id is an
agent name. The task sentence is what the key was about to finish.

```text
Fix images from Google Keep                         ✓ Review · apollo

bob-cli-k3 · opus · athena · ran 32m · medium

Pictures copy into img/ and render inline.

Check it    Run bob gkeep pull on a note with a picture.

┌ Host-attested ─────────────────────────────────┐
│ ✓ completed · 2 commits · 1 artifact           │
└────────────────────────────────────────────────┘
┌ Agent says - - - - - - - - - - - - - - - - - - ┐
│ done · 2 evidence items                        │
└ - - - - - - - - - - - - - - - - - - - - - - - ─┘

Evidence
  abc1234                                  open ↗
  bob-cli pull 7                           open ↗

[↵ Close task]  [r Request changes]  [d Drop the run]  [o Note]

h history · esc keeps the task open
```

A thin return replaces the list with the amber well and relabels the primary
button "Close anyway". A failed run puts the reason in the status line under
the title ("launch failed") and has no primary close. A needs-you run with a
paired gate shows that gate's own option buttons in place of the evidence
well, using the card's existing five safety states (stale, already answered,
disconnected, unpaired, double-tap). Without a gate, one line names the
machine: "Answer in SASE on apollo."

### What the first screen shows

Show only facts the agent note already holds. Omit a field when it is empty.
Do not show a dash for a missing model.

| Region | Source | Content |
| --- | --- | --- |
| Title | The task line | Title with the agent link, tags, fields, and block id stripped, the same helper the card uses now. |
| Pill | Chip model | The chip's words, machine included. Thin uses the warning tone. Needs you uses the accent tone. |
| Context | Frontmatter | Bead or agent name, model, host, "ran 32m", size, Plan or Research when the mode is not direct. A host other than the assigned machine reads "seen on athena". |
| Summary | `summary` | The agent's one line, at most 160 characters, as the only large sentence. Empty copy: "No summary." |
| Check it | `verify` | At most 240 characters. Hidden when absent. |
| Host-attested | Host keys | Solid box. `host_outcome`, `host_commits`, `host_artifacts`, the report artifact as inert text, and `ended` on a dispatch note. Empty copy on a dispatch note: "Nothing attested yet." On a manual bind: "No host record." |
| Agent says | Agent keys | Dashed box. Outcome word and evidence count. These are claims. A host commit count never moves into this box, and an evidence SHA never moves into the host box. |
| Evidence | Managed region | Up to eight item lines. Item text stays inert. A suffix Bob already rendered (`open ↗`, `open in PROJECT ↗`, `current ↗`, `unverified ↗`, `` `not found` ``) may be a link when it matches that grammar. "+N more in the note" past eight. |
| History | Timeline | Collapsed, `h`, newest 30, as today. |

"ran 32m" is launch to `ended_at` for a finished run. A needs-you run with no
`ended_at` says "running 18m", launch to now. A terminal note with no
`ended_at` omits the duration. The bare "32m" the running chip uses is time
since `state_since`, which on a returned run would be how long Bryan has been
sitting on it. The sheet must not use that number unlabeled.

The evidence list and the host commit count are allowed to disagree. Three
host commits and one listed SHA means both are true. v1 does not reconcile
them, and it does not fetch the diff.

### What it refuses to show

- Token counts, tool traces, prompts, or the SASE fence. They are not on the
  note. Pulling them into Obsidian would cross the boundary sase-bob exists
  to keep, and a prompt does not belong in a close dialog.
- Wait-excised wall clock from `aggregate_clan_runtime`. Useful later as a
  host-attested field harvest already knows how to stamp. Not required to
  judge a return.
- Swarm member rows. The Agents Dash already folds a delegation.
- `gh_*` project keys. The card already drops them.
- The task body. It is on screen under the cursor. Repeating it makes the
  sheet a second editor.

### Keys

| Key | Returned run (`review`) | Thin return | Needs you | Failed |
| --- | --- | --- | --- | --- |
| Enter | Close task, then accept the note | Close anyway, then accept the note | Does not close. Activates a gate option only after ↑/↓ has focused one. Nothing starts focused. | Does not close. The hint flashes: "r sends it back · x closes the task". |
| Second Ctrl+Enter, after the settle | Same as Enter | Same as Enter | Ignored | Ignored |
| `r` | Request changes, existing feedback sheet | Same | Hidden. The state does not allow redo. | Request changes |
| `d` | Drop the run. The task stays open. | Same | Same | Same |
| `x` | Hidden. Enter already closes. | Hidden | Close the task through the cycler. Do not accept. Accept refuses this state. | Same as needs you |
| `o` | Open the agent note | Same | Same | Same |
| `]` | Next linked run, when the line has another waiting agent | Same | Same | Same |
| `h` | History | Same | Same | Same |
| Esc, `q`, Ctrl+[ | Sheet closes. Nothing is written. The walk stays. | Same | Same | Same |

The run on screen is the walk winner: Needs you, then Failed, then Review,
later link wins a tie. `]` cycles the others. "+1 more agent on this task"
uses the mark's existing sentence. Enter always means the run on screen.

Drop's label is "Drop the run". "Drop" alone reads as dropping the task, and
drop does not touch the task line.

```mermaid
---
title: "What does Enter do after Ctrl+Enter on a REVIEW task?"
accTitle: "Review sheet routing"
accDescr: "Ctrl+Enter on a task close either keeps today's close or opens a review sheet. Enter then closes only a returned run."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 8
    wrappingWidth: 200
---
flowchart TD
  KEY{{"`**Task close?**`"}}
  LANE{{"`**In REVIEW?**`"}}
  TODAY["`**Today's close**<br/>Unchanged`"]
  SHEET["`**Review sheet**<br/>Write nothing`"]
  STATE{{"`**Which run?**`"}}
  CLOSE["`**Close task**<br/>Accept the note`"]
  THIN["`**Close anyway**<br/>Accept the note`"]
  ASK["`**Enter waits**<br/>Answer the ask`"]
  FAIL["`**Enter waits**<br/>Send it back`"]
  KEY -->|No| TODAY
  KEY -->|Yes| LANE
  LANE -->|Unreadable| TODAY
  LANE -->|Waiting| SHEET
  SHEET ==> STATE
  STATE -->|Returned| CLOSE
  STATE -->|No evidence| THIN
  STATE -->|Needs you| ASK
  STATE -->|Failed| FAIL
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  class KEY,LANE,STATE decision
  class TODAY,CLOSE,THIN outcome
  class SHEET,ASK,FAIL focus
```

Enter on a returned run follows today's close, then accepts the note. Enter
on a needs-you or failed run leaves the task open. A note Bob cannot read
never opens the sheet.

Rendered with Mermaid CLI 12.0.0 at 760.8 × 868 px, fit 85.8%.

## How the close is composed

Ctrl+Enter reaches the cycler the way it does now. After the bank, Gap Note,
and requirement guards, and only when the close target's `isInReview` is
true, the cycler opens the sheet and returns. The target is the task under
the cursor, or the dedicated Task Link's target. Pomodoro entry lines, bank
rows, gap rows, requirement lines, relation lines, PRE and POST checklist
rows, counted ranges, and an already closed row keep today's key. Reopen
stays instant. Both the normal command and the Vim command claim the key
(`160-plugin-completion.js`, `140-plugin-vim.js`). Command-check mode reports
the key as handled so Obsidian still shows it.

The sheet remembers the stem, the state it rendered, whether the row is
recurring, and that a close gesture is in progress. Enter on a returned run
closes the sheet and calls the same function the key would have called. The
cycler then runs mail, questions, Took, successors, and the walk exactly
once. `]a` does not advance. A pinned successor still parks the walk
(`decisions:successor-jump-parks-the-walk`). A last PRE chore is not this
path: a checklist row is not a REVIEW task.

When that pipeline reports the same task Done, and the row was not recurring,
and the rendered state was `review` or `review_thin`, the card spawns
`bob agents accept -a STEM -s STATE`. Expect-state refuses a note that moved
while the Took card was open. Accept failure shows a notice and does not undo
the task. The task is done; `bob agents accept` still works later because a
Done task only updates the note. Gmail's mail card remains the guard. If
Bryan confirms and the task actually closes, the epilogue accepts. If he
backs out, it does not. Accept's special "leave the Gmail Task open" path is
the chip's Accept button, not this key.

Question filing stays inside the close that already files a complete answer
(`decisions:question-answers-file-under-their-root`). The sheet does not file
on its own. A line may say the answer is not filed yet. Enter still enters
the close, which refuses or files as it does today.

## What I would not build

- A stored `[R]` status. Already rejected. The lane is the membership test.
- A tooltip or popover under the chip. The close would still happen
  underneath it.
- A SASE TUI screen for this key. The key is in Obsidian.
- Live gateway polling on every Ctrl+Enter. The existing card fetches a gate
  once, only when the switch is on and the note has `gate_id`.
- Rewriting accept so bob-cli grows Took, successors, and walk state. That
  ritual is editor state. The plugin owns it.

## What the planner's workers need

v1 is bob-plugins. bob-cli, sase, and sase-bob do not need a contract change.
`bob agents show` already returns the evidence list, and `bob agents accept
-s` already guards the epilogue.

**bob-ledger-tools.** Extend the Agent Card model rather than cloning it.
Parse the evidence block from the same cached read as History, with the same
damage rules (markers duplicated, out of order, or unknown). Keep fragments
at or below 1000 lines; `142n-agent-card-model.js` is the likely split point.
Add the close-sheet posture: task title as the heading, "ran …" duration,
evidence well, "Close anyway", "Drop the run", and `x` for needs-you and
failed. Actions on this posture ignore `agent_card.actions` and `origin`.
Chip-click keeps today's posture. Paint with the classes already in
`styles.css` (`.bob-agent-card`, solid `.bob-agent-card-attested`, dashed
`.bob-agent-card-claims`). The thin well uses the thin pill's warning mix.
No new animation.

**task-status-cycler.** Claim Ctrl+Enter only after the existing bank, gap,
and requirement guards, and only when ledger-tools `isInReview` is true for
the close target. Fail open when the API is missing or the row is unindexed.
Resume the interrupted close on confirm. Run the accept epilogue only after
a committed Done. Swallow the short settle. Cover the Vim binding. Do not
call `reviewWalk` from the sheet.

**Docs.** Edit bob-plugins `docs/agent-chips.md` and `docs/task-status-cycler.md`,
then the docs check that repo already runs. The mounted bob-cli pages under
`docs/reference/plugins/` follow that source. Read `sase/memory/docs.md` in
bob-cli before editing its copies, and the plugin docs note before editing
plugin docs. Describe the key, the four states, the epilogue, and the
fail-open rule. Do not document a Mac sheet that v1 does not ship.

**Tests.** Pin at least: REVIEW task and Task Link open the sheet and write
nothing; Esc writes nothing; Enter on `review` runs the close; Enter on
`needs_you` and `failed` writes nothing; `x` closes those two without
accept; `review_thin` labels the button "Close anyway"; a second Ctrl+Enter
inside the settle does not close; after the settle it confirms a returned
run only; a `]s` landing advances once after the resumed close; `]a` does
not advance; an eligible planned row still gets the Took card after Enter;
mail still requires `y`; a question still files through the close; a PRE row
is unchanged; a recurring row closes one occurrence and does not spawn
accept; a missing note falls through to today's close; evidence text stays
inert; a Bob suffix renders as a link; host and agent boxes do not share
rows; "ran" uses launch-to-end.

**Decisions to cite in the plan.** `decisions:review-is-read-from-the-agent`,
`decisions:agent-walk-counts-waiting-tasks`,
`decisions:answering-advances-the-walk`,
`decisions:ctrl-enter-leaves-pre`,
`decisions:closing-a-planned-task-asks-how-long-it-took`,
`decisions:successor-jump-parks-the-walk`,
`decisions:questions-file-before-done`,
`decisions:question-answers-file-under-their-root`,
`decisions:q-and-ctrl-bracket-mirror-esc`,
`decisions:mac-capture-is-a-thin-client`.

**Follow-ups, not this bead.** Mac Capture renders the same `show` JSON.
Chip-click Accept & close delegates to the cycler when the editor is on that
line. A later harvest can stamp wait-excised active seconds. Neither is
required for the keymap to tell the truth.

## Recommended solution

Build the review sheet as a posture of the Agent Card. Ctrl+Enter on a
desktop task or Task Link in the REVIEW lane opens it and writes nothing.
The sheet shows the task sentence, the chip's state, how long the run
actually ran, the agent's summary and check line, the host's attested counts
in a solid box, the agent's claims in a dashed box, and up to eight evidence
rows. Enter closes the task through today's Ctrl+Enter pipeline when the run
on screen is `review` or `review_thin`, and then accepts the note. Enter
does not close a needs-you or failed run. Esc leaves everything as it was.
If Bob cannot read the note, the key closes the task exactly as it does now.
