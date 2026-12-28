# Running agents more than once on the same task

2026-12-28 · bead `bob-cli-19l`

> **Question:** Should one Obsidian task be able to go through several agent runs, one after another? If so, how should
> the finished runs be kept, and what should `d` on the Agent Card do?

## Short answer

- **Yes, build it, but keep it small.** Most tasks finish in one run: 173 of the 196 agent tasks I read are done, and
  only one shows a second run. The value is in the runs that go wrong, and in "research first, then build".
- **Give each task an Agent Log.** The task line names the current run. The log names the earlier ones, one folded line
  each, with the summary, evidence and recipe inside.
- **Make `d` mean "I'm done with this run, but not with this task".** It moves the run into the log, clears the task
  line, and stops any agent that is still working.
- **One rule has to change first.** Today, a task that has already run and lost its 🤖 link is refused when you tag it
  again. Without that change, your new `d` would make the task impossible to relaunch.
- **It also fixes a problem you may not have noticed.** 11 of your 14 failed runs still have an open bead.

## Is this a good idea?

Yes, for three reasons:

1. **Failed runs have nowhere to go.** Three tasks were cloned to get a second try, for example `closed-after` →
   `closed-after-2`. Each clone splits the history across two tasks.
2. **Old beads pile up.** Dropping a failed run today leaves its bead open on purpose. Of the 21 failed or dropped runs,
   13 beads are still `open` or `in_progress`, some of them a week old.
3. **The earlier run is worth keeping.** A follow-up agent should start from what the last one learned.

The case against is mostly about size. This touches three repos and the task format, for something you do rarely today.
Some of that is because it is awkward, so use should grow, but I would not build the larger versions listed under
[Other approaches](#other-approaches).

## What you already have

- **Run again** (`n` in the Task Card's Agent stage, `a`) opens the recipe for a new run. The new agent's link then
  replaces the old one, so the old run disappears from the task. The new bead gets no link to the old one.
- **Request changes** on the Agent Card sends feedback and starts a follow-up. It does link the two beads.
- **Drop** (`d`) marks the agent note as dropped. It never touches the task, is not offered while an agent runs, and
  never stops a live agent.
- **Canceling the task** cancels the bead and stops its agents. `d` can reuse this path.

So the missing parts are the history, a proper stop, and the link between beads.

## How it would look

A task on its third run (a run is one agent or one swarm). The values are made up:

````markdown
- [/] #task Fix login redirect [[agents/2026/demo-3|🤖 demo-3]] ^login
	```sase
	#beau #plan
	```
	- Users must land on the page they asked for.
	- 🤖 **AGENT LOG**
		- *2026-12-24 09:12* — ✕ Failed · plan rejected · [[agents/2026/demo-2|🤖 demo-2]] · 41m
			- Why again: the plan replaced the session store; keep the current one.
			- Proposed moving sessions into a new store.
			- Evidence: [plan ↗](https://example.com/plan)
			```sase
			#plan
			```
		- *2026-12-22 16:40* — ◐ Partial · [[agents/2026/demo-1|🤖 demo-1]] · 1h 5m
			- The redirect works until the session expires.
			- Check: sign in, wait for the session to expire, then sign in again.
			- Evidence: [1a2b3c4 ↗](https://example.com/commit)
			```sase
			#beau
			```
````

Entries are newest first and start folded, so each earlier run costs one line. A task that runs once never gets a log.

### What an entry keeps

| Line | Shown | Why it earns its place |
| --- | --- | --- |
| Result, reason, agent link, running time | Always | Answers "what happened?" without unfolding |
| Why again | If you typed one | The one fact no agent can supply |
| Summary | If the run returned one | What it did, at most 160 characters |
| Check | If the run returned one | How to test it, at most 240 characters |
| Evidence | If there is any | Direct links to commits, plans and reports |
| Missed changes, other bead | Rarely | Task edits the agent never saw, or a second bead the run worked on |
| Recipe | Always | The exact `sase` block, ready to reuse |

The returned text is short: summary, check and evidence together have a median of 333 characters, and 90% are under 428.

Leave out request IDs, model settings, the timeline, gates, progress and commit counts. They stay in the agent note, one
click away. Take running time from the timeline: on 119 of 183 runs, start-to-finish time is off by more than an hour.

Results read **✓ Done**, **◐ Partial**, **✕ Failed**, **⊘ Declined** or **⊘ Stopped**.

### Copy, not projection

Copy the return into the task. A finished run no longer changes, so the copy won't go stale. It also works on your
phone, in plain Markdown and in `bob query`, and it survives if the agent note moves.

The one exception is a run you stop while it works. Its entry says **Stopping** until the agents are gone, then
**Stopped**, with a note such as "1 commit landed" if work got through.

## What `d` does

Pressing `d` opens one small step in the card:

```text
Drop to log                                               Back
Fix login redirect

   ✕ Failed · plan rejected · 41m
   Why another run?  ▏optional

 ❯ ⏎  Drop to log          Keeps the summary, evidence and recipe
```

For a live run, the row turns amber and reads **Stop & drop to log**, and names the agents it will stop.

| Run is | What `d` does |
| --- | --- |
| Queued or held, never started | Takes the request back. No log entry, and the recipe stays on the task |
| Running or needs you | Logs it as Stopping, cancels the bead, stops the agents |
| Failed or declined | Logs it and cancels the bead if it is still open |
| In review | Logs it with its real result. A bead that closed as done stays done |
| Unknown | Same as running, because an agent may still be alive |
| Accepted | Not offered, except on a task that stayed open (Gmail tasks do), where it only logs the run |

`d` never changes the task's status, dates or place in today's note. The four choices stay distinct:

- **Accept:** done with the run and the task.
- **Request changes:** same job, with feedback.
- **Drop to log:** done with the run, but not the task.
- **Cancel the task:** done with both.

```mermaid
---
title: "What happens when you drop a live run?"
accTitle: "Dropping a live run to the Agent Log"
accDescr: "You confirm the drop. Bob moves the run into the Agent Log and clears the task in one write. sase-bob cancels the old bead and SASE stops its agents, then the entry changes from Stopping to Stopped. You can tag the task again at any time, but the new run starts only after the old one is gone."
config:
  sequence:
    actorMargin: 20
    width: 130
    messageMargin: 24
    wrap: false
---
sequenceDiagram
  autonumber
  participant Y as You
  participant B as bob<br/>writes your notes
  participant D as sase-bob<br/>runs the agents
  Y->>B: Confirm the drop
  B->>B: One write: log the run,<br/>clear the task line
  B-->>Y: Entry says Stopping
  Y->>B: Tag it again, any time
  D->>D: Cancel the old bead,<br/>stop its agents
  D->>B: Nothing is left running
  B->>B: Entry says Stopped
  D->>D: Start the new run,<br/>linked to the old bead
```

*You can tag the task again as soon as you drop a run, but the new run waits until the old agents are gone, so two never
work at once.*

## Changes I made to your requirements

| You asked for | I suggest | Why |
| --- | --- | --- |
| Add the next SASE block with `d` | Use the Agent stage, `a` | `a` replaced the old `d` there. `d` on the Agent Card means Drop |
| `d` removes `#agent` and the link | Same, but usually only the link is there | `#agent` is already removed when an agent picks up the task |
| Wait for the agent to return before starting another | You may tag early; the new run waits | Same guarantee, and you don't have to come back later |
| `d` cancels the bead | Only if the bead is still open | A finished run's bead should stay done |
| Every drop makes an entry | Not for a run that never started | There is nothing to record |
| Copy the SASE block | Move it | The task then has one live recipe at most, and old ones can't launch |
| Link the new bead to the last one | Also tell the new agent to read the last run first | The link alone doesn't make an agent look |
| *(not asked)* | Optional "Why another run?" | It is the best input for the next agent |
| *(not asked)* | **As last run** in the recipe box | `d` empties the recipe, so a plain retry needs one key |
| *(not asked)* | Run again logs the old run too | Otherwise `n` would still lose history |

## How it should work inside

- **One command writes everything.** Add `-l/--log` and `-r/--reason` to `bob agents drop`. In one locked write it adds
  the entry, moves the recipe's exact bytes, and clears the line. Plain `drop` keeps working as it does today. The new
  flag may act on a running agent, which plain `drop` refuses.
- **Repeating it is safe.** Entries are keyed by agent, so a second press or a retry never adds a duplicate.
- **The task carries its own history.** `bob agents requests` returns the logged runs. sase-bob then allows a new run
  when the last one is linked *or* logged, and links the new bead to the newest logged one. The history survives a moved
  task or a different machine, which sase-bob's local records do not.
- **Stopping reuses the cancel path.** sase-bob already closes a canceled task's bead, stops the agents and retries until
  nothing is left. A dropped run should go through the same code.
- **A new tag waits for the old run.** Today a new tag can join a run that hasn't ended. After a drop it must wait and
  say "waiting for demo-2 to stop".

## Risks to design for

| Risk | What to do |
| --- | --- |
| The task can't be relaunched after `d` | Ship the sase-bob rule before the new `d` |
| Old recipes and results leak into the next agent's task text | Register the log as a known part of a task. I tested an unregistered one: every row under it was sent to the agent as a note, old recipe included |
| A stop fails, or the other machine is offline | Keep saying Stopping, and hold the new run |
| The last bead is in another project | Bead links are checked inside one project, so name the old run in the new bead's text instead, unless the project is private |
| The task moves to another note | Bob updates only agents linked on the task line today. Include logged ones |
| Agent text contains links or tags | Write it as plain text, and link only evidence Bob has checked |
| Recurring tasks | The next occurrence should not inherit the log |

## Other approaches

| Approach | Verdict |
| --- | --- |
| **New task per run** (what you do now) | No code, but it splits notes, links and history. Still right when the goal itself changes |
| **Several links and recipes on one task** | No new log, but it is unclear which recipe runs next, and the line keeps growing |
| **Live view built from agent notes** | No copied text, but it only shows in Obsidian on a computer, and agent notes don't hold the recipe |
| **Rows under the Work Log** | No new section, but it mixes long results into short time entries |
| **Agent Log** | Recommended. Costs a new task section, and everything stays readable in one place |

## Building it

This is an epic, in this order. Each step is safe to ship alone:

1. **bob-cli:** register the Agent Log, add `drop --log`, and return logged runs from `bob agents requests`. Update the
   shared `vectors.json` that both repos test against, and every place that lists the four current logs.
2. **sase-bob:** accept a logged run for a new tag, link the new bead, cancel on drop, and make the new run wait. Two
   tests currently require the opposite: `test_drop_with_live_worker_never_kills_it` and
   `test_drop_after_review_moves_ledger_only`. They should stay true for plain `drop`.
3. **bob-plugins:** the confirm step, the log's look and folding, **As last run**, and Run again. If `bob` is too old for
   `--log`, keep today's Drop.
4. **Docs and memory:** `docs/agents.md`, `docs/task-anatomy.md`, the glossary entry below, and a decision record. The
   one-recipe rule (`decisions:task-owned-sase-blocks`) says to reopen it when "a task needs more than one recipe". The
   new record should keep one *live* recipe and allow old ones in the log.
5. **Later:** log the replaced run after Request changes too. That needs a new version of the queued claim command.

Test these on real notes before calling it done: a failed run, a live swarm, a drop while a machine is offline, a retry
after a crash halfway, a moved task, and a relaunch from another machine.

### Draft glossary entry

> **Agent Log** (*logged run*): The `🤖 **AGENT LOG**` section at the end of a task. It lists the agent runs you dropped
> from that task, newest first. Each entry keeps the result, a link to the agent note, the summary, how to check it, the
> evidence, and the exact `sase` block that ran. The 🤖 link on the task line is the current run and is never in the log.
> A recipe in the log can't launch. To run the task again, add a new `sase` block and `#agent`.

## What I checked, and what I didn't

- I read the code and docs of `bob-cli` (`34d1ae7c6`), `sase` (`d8dad2f99`), `sase-bob` (`a6e5caa68`) and `bob-plugins`
  (`229b939a4`), and the notes of 196 dispatched runs and their tasks. Vault reads were read-only.
- In a scratch vault, a `sase` block inside a log entry was ignored, as it should be, and a link inside the log did not
  count as the task's agent.
- I built nothing, so the look, the folding and stopping an unknown run are untested.
- I found no sign of Run again being used, but it leaves little trace, so it may have been.

## Recommended solution

**Build the Agent Log, with `d` as "Drop to log".**

- The task line shows the current run. The log shows earlier runs, one folded line each, with the summary, check,
  evidence and recipe copied inside.
- `d` asks once, with an optional reason. It logs the run, clears the line, cancels a bead that is still open, and stops
  live agents. The task itself stays as it was.
- You launch the next run from `a`, starting fresh or with **As last run**. It waits for the old agents to stop, links to
  the previous bead, and tells the new agent to read that run first.
- Ship it in order: bob-cli, sase-bob, then the plugin.

To go ahead, launch an agent with `#plan` on this report. Leave Request changes for later, and don't build a live view
or support several recipes at once.
