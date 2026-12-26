# Keep agent-assigned tasks out of the GTD walk

**Date:** 2026-12-26 · **Task:** `sase_bob.md#^fix-sase-bob-task-freshness` (bead `bob-cli-17u`) ·
**Researcher:** cld

## Verdict

**The goal is right, but the cause is different, so the fix should be too.** Nothing removes `fresh` when
an agent claims a task. The claim stops `x*` from *adding* it.

**Build this:** while an agent is working on a WIP (`[/]`) task, the `]s` walk skips that task. When the
agent returns, fails, or asks something, the task walks again, in REVIEW. Bob works this out from the agent
note each time it builds the walk. It never adds or removes `fresh`.

On the 09:28 queue this takes the walk from 6 stops to 3. In your video, all 6 stops were tasks whose
agents were still running, so all 6 would have gone.

## What actually happens

| Step | Task line | In the walk? |
| --- | --- | --- |
| You capture a task linked to today's Pomodoro | `[*]`, no `fresh` | No, it is linked to Today |
| An agent claims it | `[/]`, still no `fresh` | No, still linked to Today |
| You type `x*` | unchanged | **Yes: PENDING, "never confirmed"** |

`x*` normally stamps `fresh`, but only on a task it moves from `[ ]` or `[*]` to `[/]`
(`src/native/capture_pomodoro_close/linked_tasks.rs:660`). The claim has already made that move, so the
close skips the task and its stamp. Closing a Pomodoro with Ctrl+Enter in Obsidian has the same condition
(`isNonTranscludedStartableStatus`, `task-status-cycler/src/030-task-toggles.js:32`).

I ran this in a throwaway vault with the installed `bob` (0.10.0+281):

| Task before the claim | After the claim | After `x*` | Walks? |
| --- | --- | --- | --- |
| `[*]`, no stamp, agent | no stamp | no stamp | **Yes** |
| `[*]`, stamped today, agent | **stamp kept** | stamp kept | No |
| `[ ]`, stamped 2 days ago, agent | stamp kept | old stamp kept | **Yes** |
| `[*]`, no stamp, no agent (control) | – | stamped today | No |
| `[/]`, stamped yesterday, no agent | – | old stamp kept | **Yes** |

- Row 2 rules out the "claim removes `fresh`" theory. The code agrees: `bob agents bind` never touches the
  field, and neither the sase nor the sase-bob source mentions it.
- It can look random, because it depends on whether the claim or the `x*` comes first.
- Dropping a link with `x~` also puts an agent's task straight into the walk.
- Row 5 is the same gap without an agent. See [Left out](#left-out-on-purpose).

## Your two questions

**Should a claim keep `fresh`?** Yes, and it already does. Keeping it is not enough, though. A WIP task is
due again after one day, so in the same test every agent task was back in the walk the next morning with
its agent still running. That is common: 22 of the 130 finished runs with recorded times (17%) crossed
midnight, and the median run took 5.3 hours.

**Should a return or failure remove `fresh`?** The aim is right, but I would not delete the field:

- **It is rarely needed.** With no stamp, or one from an earlier day, the task is due as soon as the agent
  stops working. The three returned tasks in today's queue all had no stamp.
- **It loses a fact.** `fresh` records when *you* last confirmed the task. Deleting it makes the row say
  "never confirmed".
- **It goes against accepted decisions.** An agent's return never writes the task line
  (`decisions:review-is-read-from-the-agent`), partly because about 30 returns a day would edit lines you
  are also editing. Moving claims off the servers (`decisions:servers-queue-note-writes`) was meant to
  stop that kind of conflict.

One case is left: you confirm a task today and its agent returns later today. `]s` shows it tomorrow, and
`]a` shows it right away. That is today's documented rule
(`decisions:review-walks-in-its-own-group`, claim 4), and I would keep it.

## Options

| Option | `x*` | `x~` | Overnight runs | Returns the same day | Writes to task lines |
| --- | --- | --- | --- | --- | --- |
| As written: keep on claim, delete on return | Not fixed | Not fixed | Not fixed | Yes | Every return |
| Stamp on claim | Fixed | Fixed | Back next morning | No, only `]a` | Every claim |
| Stamp on every `x` close | Fixed | Not fixed | Back next morning | No, only `]a` | Every close |
| **Skip while an agent works** | **Fixed** | **Fixed** | **Fixed** | **Yes, unless confirmed that day** | **None** |

- **Stamp on claim** also breaks the rule that automation never stamps (`docs/freshness.md` §5).
- **Stamp on every close** is the smallest patch, a few lines in each engine. But the stamp would then hide
  a same-day return from `]s`, which is the opposite of your second point.

## Recommended solution

One rule, applied where REVIEW is already decided, to rows that are still in PENDING after GMAIL:

```text
an agent waits on Bryan            → REVIEW      (as today)
else an agent is working on it     → not in the walk
else                               → PENDING     (as today)

working = state is claimed, queued, or running
          and the later of observed_at and state_since is today or yesterday
```

**The time limit matters.** Without it, a dead run would hide its task forever. One exists now: `dev-1e`
still says `queued` but was last seen on Dec 22. sase-bob refreshes a live run's `observed_at` about every
10 minutes, so long epics stay hidden and dead runs come back within two days. Using whole days means
neither engine needs a timer.

**These still walk:**

- `held` runs. They can be stuck (`dev-1r` has been held since Dec 22, "launch unproven").
- Tasks whose agent note is missing or damaged. If Bob cannot tell, the task stays in PENDING, as today.
- PRE, POST, PROJECTS, RECURRING, NEXT, and email tasks with a new reply.

**These do not change:** the WIP badge and its cap, the dash sections, `]a`, and decay.

**Show what was skipped.** `bob freshness` and the `s` footer should say something like `3 with agents`, so
a shorter walk never looks like lost tasks.

### Where the work is

| Repo | Change |
| --- | --- |
| bob-cli | `walks/agents.rs`: `read_run` (line 328) reports every non-waiting state as `Settled`; add a "working" answer. `freshness/scan.rs:217` and `overlay_in_review` in `state.rs` use it. Add the count (schema 19). |
| bob-plugins | The same rule in `bob-ledger-tools` (`073`, `112`, `180c`), plus the footer count. |
| sase-bob, sase | No code. sase-bob already writes the states and `observed_at`. |
| Mac Capture | Probably none. It shows the counts `bob walks` reports. |

**Traps for the implementer:**

1. `freshnessReviewAgentsMoved` in the plugin only rechecks rows now in PENDING or REVIEW. A skipped row is
   in neither, so **its agent's return would not bring it back** until something else rebuilt the walk.
   Skipped rows need a marker that this check includes.
2. On startup the plugin treats every agent as "not waiting" until its notes load. Skipped tasks must not
   flash into the walk during that time.
3. Leave `waiting_on_line` alone. Task settling uses it to choose a task's section.
4. These say REVIEW never changes what is due, and must change: `docs/freshness.md` §4 (lines 600–606),
   vector IR2, and the Rust test that removes the agents and expects the same rows.
5. This needs a new decision record that partly supersedes `decisions:review-walks-in-its-own-group`
   (claim 2), and an update to the Task Freshness glossary entry.

**Test at least:** each agent state; waiting beats working on one line; last seen today, yesterday, and two
days ago; a manual run with no `observed_at`; a return with no stamp, an old stamp, and today's stamp; and
in the plugin, a return while the walk is open.

## Changes to your requirements

1. **Dropped:** "stop removing `fresh` on claim". It is not removed.
2. **Replaced:** "remove `fresh` on return or failure". The task comes back without it, except when you
   already confirmed it that day.
3. **Widened:** from `x*` to every way a task leaves Today, including `x~` and overnight runs.
4. **Added:** the time limit and the visible count.

## Left out on purpose

- **Stamping plain WIP tasks on `x`.** Row 5 of the test shows that `x*` on a WIP task with no agent also
  sends it into the walk. It is worth fixing, but as its own task. If you do it, skip tasks with a working
  agent, or their same-day returns will be hidden from `]s`. A test pins today's behavior
  (`linked_task_tests.rs:289`).
- **Runs you sent back for changes.** Their note keeps its returned state until the next run is claimed, so
  they walk in PENDING for that gap.

## Questions for the plan review

1. If you confirm a task and its agent returns the same day, is `]a` enough? *Recommended: yes.* Bringing it
   back in `]s` would need a time on the stamp, not just a date.
2. Should `x*` also stamp WIP tasks that have no agent? *Recommended: yes, as a separate task.*

## How sure I am

- **Checked directly:** the cause, the sandbox results, today's queue, and the code named above.
- **Read but not run:** the Ctrl+Enter close and the plugin traps.
- **Not built:** the recommended rule. The "6 to 3" figure comes from applying it by hand to the queue
  Bob reported at 09:28.
- **Thin data:** I could not measure how often a task is confirmed and returned on the same day.
