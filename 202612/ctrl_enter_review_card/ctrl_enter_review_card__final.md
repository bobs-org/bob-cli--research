# Ctrl+Enter on a task in review: show the agent's work, then close

Consolidated design for bead `bob-cli-16m`, task `sase_bob.md#^ctrl-enter-review-evidence`. 2026-12-25.
Merges four independent reports (`__cdx`, `__cld`, `__grk`, `__gem`, in this directory) with the lead's own
checks of the code and the vault.

## Verdict: build it

Ctrl+Enter on a task whose agent is waiting on you should open the **existing Agent Card**, redesigned so you can
judge the work in a few seconds. **Enter then accepts the run and closes the task**, through the same steps
Ctrl+Enter uses today. If the run failed or is asking you something, Enter does not close the task.

All four researchers reached the same core design: reuse the Agent Card, ask before writing, keep today's close
steps, and treat failed runs differently. They split on the details, which are settled below.

## Is this a good idea?

Yes. Ctrl+Enter is the moment you decide the work is good, and today it shows you nothing about the work.

The vault made the case while this research was running. The researchers counted 36 returned tasks still open.
By 08:57 there were 8, and 27 had been closed between 08:42 and 08:53.

| Returned runs in the vault (89) | Count |
| --- | --- |
| Task is Done, but the run was never accepted | 79 |
| Task still open | 8 |
| Task canceled or not found | 2 |

Only 4 other runs have ever been marked accepted. (I can't see which gesture closed each task.)

Three cautions shaped the design:

- **Closes come in bursts.** 27 closes in 12 minutes is about one every 25 seconds. The card must be readable at a
  glance, and there must be a fast way through it.
- **Run statistics alone don't justify a card.** What changed and how to check it come first. Runtime is one
  quiet line.
- **It won't shrink the review pile by itself.** The REVIEW group in the `]s` walk, being built now in
  `bob-cli-16k.1`, does more for that. The two fit together: `]s` lands on a returned task, Ctrl+Enter shows the
  work, Enter closes it, and the walk moves to the next one.

I would not take a different approach. The main alternative, a new popup just for Ctrl+Enter, would put two
cards in charge of the same run.

## Changes to your requirements

| # | You asked for | Change | Why |
| --- | --- | --- | --- |
| 1 | Show useful information | Use the existing Agent Card, with a better layout everywhere it opens | One card to learn and maintain |
| 2 | Enter closes the task | Enter also marks the run accepted | The same card opened from the agent chip already does both on Enter. One key should not mean two things |
| 3 | Works on review status | Enter closes **only returned work**, not failed runs or runs that need you | There is nothing to accept, and a stray Enter would bury the problem |
| 4 | (not mentioned) | Pressing **Ctrl+Enter again** closes the task in every state | It is the fast way through, and the way out when you finished a failed task yourself |
| 5 | Show runtime | Read it from the run's timeline, not from the launch and end times | The time on today's card is usually wrong (see below) |

## What the card shows

![Today's card, the proposed card, and the proposed card for a failed run](ctrl_enter_review_card__cld_mockup.png)

*Mockup by researcher `cld`, drawn from two real runs. Two labels change in the final design: "Working" becomes
"Running", and "Waiting on you" becomes "Needs you".*

From top to bottom:

1. **State and age**, such as "Ready to review · came back 1d ago".
2. **The task title** as the heading. Today the heading is the bead ID.
3. **What the agent says it did.** One line. 88 of 89 returned runs have it.
4. **Check it.** How to verify the work, in the card's only accented block. Also present on 88 of 89.
5. **Evidence**, numbered 1 to 9: kind, short ID, repo. Pressing the number opens the link and keeps the card up.
   74 runs have evidence and 57 have a link that can be opened. Today's card shows only a count.
6. **Run.** One thin bar with text labels: "Running 3h 37m · Queued 13m · Needs you 3m". Below it, dates in local
   time, model, machine, size, and bead ID.
7. **History**, folded, as today. The "Host-attested" and "Agent says" boxes move in here. Keep them separate,
   and keep the line saying the summary and check are the agent's own words.

Variations:

- **Partial return** (2 of 89): an amber "Partial" beside the state. Enter still closes.
- **No evidence** (15 of 89): show the agent's reason in plain text, not as a warning. All 14 stated reasons are
  harmless. Seven say the commit is made after the agent's turn ends, and seven were read-only work.
- **Failed:** the failure reason replaces the summary, and Request changes becomes the main button.
- **Needs you:** the card's existing question or plan panel takes the place of the evidence.
- **Another agent also waiting on this task:** one line says so. The card shows the most urgent, as `]a` does.

Leave out token counts, costs, transcripts, live logs, and the raw artifact count. None of them help you decide.

### Why today's runtime is wrong

- **Old notes:** launch times were saved four or five hours early until sase-bob `a442db5` on December 23. In 62
  of 86 dispatched runs, the launch comes before the task was even claimed.
- **New notes:** SASE reports the start of the *last* turn only. `bob-cli-15y` shows 20 minutes, but its timeline
  has 1h 46m running and 6h 25m waiting for an answer.
- **Overall:** for 76 of 86 runs, the card's duration is more than an hour away from the time spent running.

The timeline fixes this for old and new notes alike. It has one limit: "Running" is elapsed time, not effort.
`tailnet-3n` has a single 23.5-hour running stretch while its epic was being built. That is why the labels should
use Bob's own state words. Leave the bar out when a run has no running time.

## Keys

| Key | Returned | Failed | Needs you |
| --- | --- | --- | --- |
| `Enter` | Accept & close | Nothing; the card says what to press | Nothing, unless an answer has focus |
| `Ctrl+Enter` again | Accept & close | Close anyway; the run stays failed | Close anyway; the card warns that the agent is still waiting |
| `r` | Request changes | Request changes | not offered |
| `1`–`9` | Open that evidence | same | same |
| `o` / `h` | Agent note / History | same | same |
| `Esc`, `q`, `Ctrl+[` | Keep the task open, change nothing | same | same |

- The second Ctrl+Enter counts only as a fresh press at least 350 ms after the card appears. A held key or a
  bounce does nothing. In a text box, Ctrl+Enter still sends the text.
- Enter follows focus. If you Tab to a button or an evidence row, Enter activates that. From reading the code,
  today's card runs Accept even when another button has focus, so this needs fixing.
- Drop is not offered here, because it leaves the task open. It stays on the card you open from the chip.
- Gmail, question, and planned tasks still show their own cards next, exactly as they do now.

**When the card appears:** on desktop, when Ctrl+Enter would close an open task whose own line links a waiting
agent (the `]a` rule), or a Task Link to such a task. Running agents, reopening, bulk closes, Pomodoro closes,
checkbox clicks, mobile, and Mac Capture stay as they are.

## How it works underneath

1. **Find the waiting agent** from data Obsidian already has in memory. If there is none, or the note is missing,
   damaged, or not indexed yet, close as today.
2. **Open the card at once** from that data. Fill in the evidence and run bar from one `bob agents show`. Bob
   already parses both, so the plugin needs no second parser. I read 102 notes this way in 0.3 seconds.
3. **You decide.** Nothing has been written yet.
4. **Run today's close**: mail check, answer filing, Took card, task write, follow-on offers, walk step.
5. **If the task really closed, mark the run accepted** with a new option, `bob agents accept --note-only`
   (`-n`). It updates the agent note and never reads or writes the task.

### Why accept needs a new option

`bob agents accept` closes the task itself unless the file on disk already says Done. Right after a close in
Obsidian the file may not be saved yet, so Bob would write the task underneath the editor. It also refuses
recurring tasks, even closed ones. Skipping the task entirely removes both problems. This is already how accept
treats an open Gmail Task.

### Risks and answers

| Risk | Answer |
| --- | --- |
| task-status-cycler's key guard (`164b`) swallows every Ctrl+Enter while a close is in progress | Let it through while this card is open. Without this, the second Ctrl+Enter fails, and so does sending text from Request changes or a plan answer |
| The row or run changes while the card is open | Compare the task line and the note's run and state again before closing. If either moved, redraw and ask again |
| The card fails | Before it is on screen, close as today. Once it is on screen, only a key press closes the task |
| The task closed but accepting failed, or `bob` is too old | Leave the task closed and show a notice. Never undo the close |
| The agent's note belongs to a different task | Close this task only, and don't accept the run |
| `agent_card.actions` is off | Enter closes without accepting. It is on in your config |
| Agent text contains a link | Keep the current rule: nothing an agent wrote is a link. Open only links Bob added, over `https`, on a host in `agents.evidence_link_hosts` |
| Stray backslashes (35 of 89 runs) | Undo Bob's own escaping and show the result as plain text |

**One cost to accept:** if you reopen a task after accepting, its run stays accepted, so Request changes no
longer applies. Tag the task for an agent again to send it back.

## Where the reports disagreed

| Question | Positions | Decision |
| --- | --- | --- |
| Does Enter accept the run? | `cdx`: only if you tick a box. Others: yes | **Yes.** The chip's card already does, and a box adds a choice to every close |
| How to accept safely | `cld`: only if Done on disk. `gem`: `--keep-open`. `cdx`: revision tokens. `grk`: no change | **`--note-only`.** It is `gem`'s idea with a clearer name. "No change" hits the unsaved-file problem |
| Closing a failed run | Ctrl+Enter again, `x`, `Shift+Enter`, or a focused button | **Ctrl+Enter again.** No new key: it means "close this task" everywhere |
| Return with no evidence | `cdx`: no default. `grk`, `gem`: amber warning | **Enter closes, no alarm.** Every stated reason so far is harmless |
| Gmail Task | `gem`: Enter accepts and leaves it open. Others: normal close | **Normal close.** You pressed the close key, and the mail card still asks |
| Clean up runs on tasks closed elsewhere | `cld`: automatic sweep. `cdx`: never | **Not in this work.** The stale state is nearly invisible today |
| Fix SASE's run data in the same project | `gem`: yes. Others: no | **Separate.** The card is correct without it |

Two corrections to the reports. Card actions are off by default, as `gem` says, but on in your config. And the
Took card does not need new key protection, as `cld` suggests: it already ignores key repeats, which is all a held
Enter produces.

## Notes for the planner

**Plan now, but start the two plugin parts only after `bob-cli-16k.1` lands.** That epic is changing both plugins,
and its plan makes `reviewLaneRow` expose the winning agent, which this feature needs. It may also update
`decisions:review-is-read-from-the-agent`, so workers should read that again.

Four parts. Parts 1 and 2 can run at the same time. Part 3 needs both.

1. **bob-cli.** Add `-n, --note-only` to `bob agents accept`. Keep the state check, the ban on agents running it,
   and the timeline entry. Skip `settle_bound_task` in `src/native/agents/accept.rs`. Update `docs/agents.md`. It
   reaches machines with the daily release, so the plugin must cope with an older `bob`.
2. **bob-ledger-tools.** Redesign the card (`142n`, `271l`). Add a small versioned API with three calls: check a
   row, open the card and return the decision, and accept the run. Compute the run bar from the whole timeline,
   not the 30 entries History shows. One run already has 38.
3. **task-status-cycler.** Ask at the start of `runCtrlEnterTaskRowGesture` (`164b`), before
   `toggleActiveCheckboxOpenDoneAndPropagate`, because recurring tasks branch off inside it. For Task Links, ask in
   `toggleSelectedTaskLink` (`161`) after the reopen branch and before the mail check. On cancel, return
   `{ resolved: true, changed: false }`; an unresolved result can complete the Pomodoro that holds the link. Accept
   in `finishCtrlEnterTaskGesture`. Follow the pattern in `188-question-close-guard.js`.
4. **Finish.** Update `docs/agent-chips.md` and `docs/task-status-cycler.md`, run `bob plugins sync`, and
   record a decision: Ctrl+Enter on a waiting task asks first, and Enter accepts returned work.

Fragments are capped at 1,000 lines. `160` (990) and `271l` (946) are nearly full, so add new ones.

**Tests that matter most**

- Each state with Enter, Ctrl+Enter twice, a held chord, and Esc. Esc must write nothing.
- Enter with focus on another button or an evidence row.
- Ctrl+Enter inside the Request changes box and a plan answer, opened from this card.
- Question, Gmail, recurring, and planned tasks. Cancelling any later card accepts nothing.
- A Task Link under an open Pomodoro, and a `]s` walk that advances exactly once.
- The row or note changing while the card is open. An older `bob`. A failed accept.
- Light, dark, high-contrast, and narrow windows, in the real Obsidian app.

**After two weeks,** compare accepted runs with closed ones. The baseline is 4 accepted and 79 not. If you mostly
press Ctrl+Enter twice without reading, show the card only for failed, needs-you, and partial runs.

## Open questions, with defaults

| Question | Default |
| --- | --- |
| Should Ctrl+Enter again close failed and needs-you tasks? | Yes |
| Should Enter accept the run as well as close the task? | Yes |
| Mark the 79 old runs accepted? | No. Your SASE config already lifts the unreviewed-work limit, so they block nothing. If you restore that limit, clean them up first |
| Should the chip's Accept button also run the full close, with the Took card? | Later. It needs a cursor on the task line |
| Same card in Mac Capture? | Later, from `bob agents show`, once this version has settled |

## Separate problem found

**SASE never reports commits to Bob.** All 89 returned runs have an empty host commit count. `sase-core`'s
`host_completion.rs` reads one field from the last turn's `agent_meta.json`, while SASE records commits in
`commit_results.json`. Of 316 recent run records on apollo, 175 have that file and none has the field. The same
function reports the last turn's start as the launch time. Fixing this could also clear about half of the "no
evidence" labels. It is filed as its own bug, `bob-cli-16s`.

## Decisions this respects

- `decisions:review-is-read-from-the-agent`: nothing about review is stored on the task.
- `decisions:agent-walk-counts-waiting-tasks`: `]a` still only moves the cursor.
- `decisions:answering-advances-the-walk`, `decisions:successor-jump-parks-the-walk`: `]s` steps as it does now.
- `decisions:closing-a-planned-task-asks-how-long-it-took`: the Took card still asks its own question.
- `decisions:questions-file-before-done`: answers are filed before the task closes. `--note-only` finishes no task.
- `decisions:q-and-ctrl-bracket-mirror-esc`: `q` and `Ctrl+[` cancel this card too.
- `decisions:mac-capture-is-a-thin-client`: the card's facts come from Bob, so Mac Capture can reuse them.

## Limits

- Vault counts are from one machine (apollo) at about 08:57 New York time on December 25. They were moving that
  morning, which is why the four reports give different totals.
- I read the plugin code but did not run it in Obsidian. The key handling needs a live check.
- I did not open the Mac Capture repo.

## Recommended solution

**Make the Agent Card the review step of Ctrl+Enter.** On a task whose agent is waiting on you, Ctrl+Enter opens
the card and writes nothing. It shows the task, what the agent did, how to check it, evidence you can open with a
number key, and an honest run time. Enter accepts returned work and closes the task through today's steps. Failed
and needs-you runs explain themselves and ignore Enter. A second Ctrl+Enter always closes, and Esc changes
nothing.

It takes one small `bob` option, a card redesign, and one new step in the existing close. Build those three
together, and leave SASE's data fix, old-run cleanup, and Mac Capture for later.
