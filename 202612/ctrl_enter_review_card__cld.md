# Ctrl+Enter on a review task: show the Agent Card, then accept and close

Researcher `cld` · 2026-12-25 · bead `bob-cli-16m` · task `sase_bob.md#^ctrl-enter-review-evidence`

## Short answer

**Yes, build it, and let Enter close the task.** Don't build a new popup for it, though. Bob already has an
Agent Card with an "Accept & close" button on Enter. Almost nobody reaches it, because it opens only from the
agent chip or a command. Make Ctrl+Enter open that card, and redesign the card so it earns the extra key press.

Three facts from the vault decided this:

1. **Ctrl+Enter is how review tasks really get closed.** Of 54 Done tasks whose agent returned work, 50 still
   say "review" on the agent's note. Only 4 were ever accepted.
2. **Today's card shows a wrong run time.** For 30 of the 36 returned tasks still open, it is off by an hour or
   more.
3. **Today's card counts the evidence but doesn't link it.** 63 of 90 returned runs have at least one link that
   could be opened.

![Today's card, the proposed card, and the proposed card for a failed run](ctrl_enter_review_card__cld_mockup.png)

*A drawing, not a screenshot. The facts come from two real runs, `bob-cli-15e` and `sase-24v`. The left card
follows the output of the shipped card code for that run.*

## What happens today

| You do this | What happens |
| --- | --- |
| Ctrl+Enter on a review task | The task closes. You see nothing about the agent's work, and the agent's note stays at "review" for good. |
| Click the agent chip | The Agent Card opens. Enter runs `bob agents accept`, which closes the task and marks the run accepted. |
| `]a` | The cursor moves to the next task waiting on you. It never opens or writes anything. |

The two closing paths each skip something. Ctrl+Enter never marks the run accepted. The card's Accept closes
the task from the command line, so it skips the Took card, the offers for follow-on tasks, and the step to the
next task in a walk. **The best fix is one path that does both jobs**, whichever way you got there.

### What the data says

I read the vault through `bob` on one machine (apollo) on the morning of December 25.

- **The pile is real.** 39 tasks are waiting: 36 to review and 3 failed. The lane's limit is 8. The 36 have
  waited a median of 38 hours.
- **You often close in bursts.** 29 of the 45 closes with a recorded minute came within 5 minutes of another
  one. Any added step has to be skippable by habit.
- **The useful text is always there.** All 90 returned runs have a one-line summary and a "how to check it" line.
- **The "Host-attested" box says nothing useful.** It reads "completed" on all 86 runs still marked as in
  review, and never lists a commit. I did not find out why the commits are missing.
- **"Request changes" has been used once.**

## Critique of the idea

**What's right.** The moment you press Ctrl+Enter is the moment you decide whether the work is good. That is
the best time to show it. Enter to confirm also matches the Took, Answer, and mail cards.

**What I'd worry about.**

- **It slows down a fast key.** If you've already checked the work, the card is in the way. Pressing Ctrl+Enter
  a second time must close at once.
- **A card you always dismiss is worse than no card.** It must say what changed and how to check it in about
  two seconds. Run statistics alone would not justify it.
- **"Review status" covers four different states.** Two of them, failed and "needs you", have nothing to
  accept. Enter must not close those.
- **It doesn't shrink the pile by itself.** The grouped list in `bob-cli-16f` and the walk change in
  `bob-cli-16d` do more for that.

## Changes I made to your requirements

| # | You asked for | I recommend | Why |
| --- | --- | --- | --- |
| 1 | Show information on Ctrl+Enter | Reuse and redesign the **existing Agent Card** | Two cards about the same run would drift apart |
| 2 | Enter closes the task | Enter **accepts the run and closes the task** | Otherwise the note stays at "review", as on 50 tasks now |
| 3 | Works on review status | Enter closes **only returned work**. On failed or "needs you" runs it does nothing | There is nothing to accept, and a stray Enter would bury the problem |
| 4 | (not mentioned) | **Ctrl+Enter again always closes**, in every state | Keeps the fast habit and is the way out if you disagree with the card |
| 5 | Show runtime | Show time from the **note's timeline**: working, queued, waiting on you | The launch and end times on the card today are unreliable |
| 6 | (not mentioned) | Closing a task by **any** route later marks its returned run accepted | Checkbox clicks, bulk closes, and Mac Capture would otherwise keep leaving notes behind |

## What the card shows

In reading order:

1. **State and age.** "Ready to review · came back 1d ago".
2. **The task title, as the heading.** Today the heading is the bead ID.
3. **What the agent says it did.** One line.
4. **Check it.** The most useful line, so it gets the only accent block.
5. **Evidence**, one row per item, numbered 1 to 9. Pressing the number opens it and leaves the card up. Each
   row gives the kind (commit, CI run, report, plan), a short ID, and the repo.
6. **Run.** One thin bar plus "Working 3h 37m · Queued 13m · Waiting on you 3m", then a quiet line with dates,
   model, machine, size, and bead ID.
7. **A warning, only when something is off.** Partial result, no evidence, a missing link, or a host failure.
   A normal run shows no warnings and no "all fine" box.

Move the timeline, "Host-attested", and "Agent says" into the collapsed History section. History should also
say that the agent wrote both the summary and the check.

**Safety rule to keep:** "Nothing an agent wrote is ever a link or an action"
(`docs/agent-chips.md`). Open only links that Bob itself added, or plain `https` links whose host is on the
`agents.evidence_link_hosts` list. That list defaults to `github.com`.

### Two bugs to fix along the way

- **Times.** 72 of 100 dispatch notes have a launch time earlier than the claim, because New York time was
  labeled as UTC. sase-bob `a442db5` fixed this for new runs only. Even a correct launch time belongs to the
  *last* worker, so it understates longer jobs. The card also prints end times in UTC. The timeline is right in
  the runs I checked, so use it for everything and show local time.
- **Stray backslashes.** Bob escapes agent text to keep it harmless, and the card shows the escapes. `]a`
  appears as `\]a`. This affects 33 of 92 notes with a summary. Undo Bob's own escapes and show the result as
  plain text.

## Keys

| Key | Returned work | Failed | Needs you |
| --- | --- | --- | --- |
| `Enter` | Accept & close | Nothing. The card says what to press | Nothing, unless you're answering |
| `Ctrl+Enter` again | Accept & close | Close anyway. The run stays "failed" | Close anyway. The card warns that the agent keeps running |
| `r` | Request changes | Request changes | not offered |
| `1`–`9` | Open that evidence | same | same |
| `o` | Open the agent's note | same | same |
| `h` | History | same | same |
| `d` | Drop the run | same | same |
| `Esc`, `q`, `Ctrl+[` | Keep the task open, change nothing | same | same |

- "Needs you" keeps the card's existing answer and plan-reading actions.
- Keep `d` working but show it only inside History. It is rarely the right choice here.
- After a close, show a short message such as "Accepted and closed · 38 left · `]a` next". Don't jump there.
  `decisions:agent-walk-counts-waiting-tasks` keeps that walk to cursor moves only.
- If you came from a `]s` walk, it moves on as it does after any close.

### When the card appears

Use the same rule as `]a`: the task's own line links an agent that is waiting on you. That covers returned,
thin-evidence, failed, and needs-you runs, on task rows and on Task Links. It also covers the few waiting tasks
that aren't In Progress.

Version 1 leaves these alone: running agents, mobile, bulk and Pomodoro closes, checkbox clicks, and Mac
Capture. Change 6 still cleans up their notes.

## How it should work underneath

The order follows Bob's rule for this key: ask first, write last.

1. **Ctrl+Enter** finds the waiting agent from data already in memory, plus one read of its note. No network
   and no subprocess, so the card opens at once.
2. **You decide.** Cancelling writes nothing.
3. **The normal close runs**: mail check, Answer Card for questions, Took card, task write, follow-on offers,
   walk step.
4. **Then the run is marked accepted.** Wait until the file on disk shows the task Done, then call
   `bob agents accept` with a new option that refuses unless the task is already Done.

| Risk | Answer |
| --- | --- |
| One long key press goes through two cards | Ignore keys until Ctrl and Enter are both released. The Answer Card already does this. The Took card ignores only repeats, so it needs the same fix |
| The second Ctrl+Enter is swallowed | `registerCtrlEnterGestureGuard` blocks that chord while a close is under way. It needs an exception for this card |
| The task was closed but marking it accepted failed | Leave the task closed, say so in a notice that stays up, and let the cleanup sweep finish it |
| Bob and Obsidian both write the task | The new option means the command never writes the task line on this path |
| The agent note is missing or damaged, or card actions are off | Close as today. A broken card must never block a close |
| The run changed while the card was open | Check the state again before writing, and redraw if it changed |
| Recurring tasks | `accept` refuses them even when Done. Relax that for the new option only |
| You reopen a task you just closed | The run stays accepted, and Request changes no longer applies. Re-tag the task to send it back |

**The cleanup sweep** is the backstop for change 6. On the `agents.writer` machine, it finds returned runs
whose task is Done and marks them accepted, with a timeline entry that says "task closed" so it isn't mistaken
for a review. I would run it with the scheduled `bob task reconcile`. It should never touch task lines, failed
runs, or needs-you runs. Its first pass also fixes the 50 old notes.

## Alternatives I rejected

| Option | Why not |
| --- | --- |
| A new card just for Ctrl+Enter | Duplicates the Agent Card, with two sets of rules to keep in step |
| Open the agent's note instead | Leaves your place in the list, and the note is long |
| Expand details under the task line | Moves the text you're working in, and it's hard to give it keys |
| Close first, then show the evidence with Undo | Shows the work after the decision, and undoing a close with a Took entry is messy |
| Keep Ctrl+Enter as is and add a new key | The current habit skips review, and a new key wouldn't change it |
| Open the next review task's card automatically | Conflicts with the walk decision. Revisit after `bob-cli-16f` |
| Put the Took question on this card | Two different questions on one Enter. Keep them separate |

One cheap addition works well with this: show the agent's summary in the message `]a` already displays.

## Recommended solution

**Turn the Agent Card into the review step of Ctrl+Enter. Enter accepts and closes returned work, and a second
Ctrl+Enter always closes.** Build it in four parts, in this order:

1. **bob-cli.** Add the "only if already Done" option to `bob agents accept` (suggested name `--require-done`,
   with a short alias), and allow recurring tasks under it. Add the cleanup sweep. Update `docs/agents.md`.
2. **bob-ledger-tools.** Redesign the card: title, Check it, evidence rows, run bar, local times, no stray
   backslashes. Offer it to other plugins through a small versioned API: check a line, open the card and return
   the decision, mark the run accepted.
3. **task-status-cycler.** Show the card before the mail check, for task rows (`160-plugin-completion.js`) and
   Task Links (`161-plugin-completion-links.js`). Mark the run accepted at the end of
   `finishCtrlEnterTaskGesture`. Send the chip-opened card's Accept through this same path. Copy the structure
   of `188-question-close-guard.js`. Add release-before-press protection to the Took card.
4. **Finish.** Update `docs/agent-chips.md`, `docs/task-status-cycler.md`, and
   `docs/develop/plugin-apis.md`. Record a decision: Ctrl+Enter on a waiting task asks first, and closing a task
   accepts its returned run. Deploy with `bob plugins sync`.

Part 1 is useful alone, since it clears the 50 stale notes. Parts 2 and 3 should ship together.

**Tests that matter most:** Enter on each of the four states; Ctrl+Enter twice, quickly and held down; a
question, a Gmail Task, and a planned task with a Took card; a Task Link; a `]s` walk; a note that changes while
the card is open; a failed accept; light, dark, and high-contrast themes.

**Check after two weeks:** how many closed review tasks were accepted from the card rather than by the sweep.
If most cards get an instant second Ctrl+Enter, the card isn't helping. Shrink it, or show it only for failed,
partial, and no-evidence runs.

**Leave for later:** commit titles and change sizes on evidence rows, the missing host commits, the card in Mac
Capture, and accepting partial work while keeping the task open. The "no evidence" warning also needs work:
4 of the 5 open runs that carry it say the commit is made after the agent's turn ends.

## Decisions this rests on

- `decisions:review-is-read-from-the-agent`: the review lane is worked out from the agent's note, never stored.
  This design keeps that.
- `decisions:agent-walk-counts-waiting-tasks`: `]a` only moves the cursor. Kept.
- `decisions:closing-a-planned-task-asks-how-long-it-took`: the Took card still runs, after this one.
- `decisions:questions-file-before-done`: a question's answer is still filed before it closes.
- `decisions:q-and-ctrl-bracket-mirror-esc`: `q` and `Ctrl+[` cancel this card too.
- `decisions:ctrl-enter-leaves-pre`: the source of the short pause against accidental double presses.

## Limits of this research

- I did not run the plugins inside Obsidian. I ran the card's own code on two real notes in Node and read the
  rest.
- The vault numbers come from one machine on one morning.
- The colors of the run bar passed a color-blindness check on dark. On light, the amber is low in contrast, so
  the bar must always keep its text labels.
- I read bob-cli, bob-plugins, sase-bob, and sase. I did not open the Mac Capture repo.
- Earlier work: `research:202612/needs_review_lane/needs_review_lane__final.md` had already suggested settling
  agents on tasks closed by hand, and counted 22 of them.
