# "Starts after" and `%sase:auto`: pick the machine when the agent can start

> **Research query:** What is the best way to make the "starts after" relation label auto-launch an agent, with
> `%sase:auto` still picking a good machine, in a design that is intuitive, reliable, and beautiful? Is the plan a good
> idea, or would you take a different approach? Call out any justified changes to the requirements, and end with a
> recommended solution.

![Infographic titled "Pick the machine when the agent can start". Four of five waiting agents started within three minutes of the previous agent reporting done, and the fifth waited for a manual checkoff after a partial result. The proposed change for waiting tasks has three steps: wait on @auto and reserve no capacity, pick once when all holds clear, and launch on the chosen machine. In 360 launches replayed with a 13-hour wait, the preferred machine changed in 42%, and the saved machine was full while the other had room in 0.9%.](starts_after_deferred_machine_pick_infographic.png)

## Bottom line

- **Verdict: build it, but small.** The auto-launch you ask for [already works](#what-happens-today). Only the machine
  pick is missing.
- **You don't have to close the other task.** A waiting agent starts when the other task's agent finishes with `done`.
  Four of your five did.
- **Your `@auto` idea is right, with [one change](#changes-to-your-requirements).** Pick when the agent is free to start,
  not when the other task is closed. Waiting for the close would have come too late for those four.
- **Don't expect faster agents yet.** In [a replay](#whether-it-is-worth-building), the saved machine was full while the
  other had room about 1% of the time. The gains today are an honest preview and better picks for your _other_ tasks.
- **Fix the wording first.** It is cheap, and it addresses the confusion behind this task. The
  [recommended solution](#recommended-solution) starts there.

## What happens today

![Timeline of the five waiting agents. Four were picked up within three minutes of the other agent finishing, while the other tasks were closed 1.6 to 35.9 hours after it finished. The fifth, dev-48, was held because the other agent ended partial, and started two minutes after the task was closed.](starts_after_deferred_machine_pick__final-release.png)

The fifth case, `dev-48`, is the most recent and probably the one you remember. The other agent ended `partial`, so Bob
held the next one until you checked the task off. That is the rule you approved in `decisions:agents-wait-on-their-tag`.

The link alone never launches anything. The task also needs `#agent`.

Two things in your vault still suggest the old behavior:

- **The label's description is out of date.** It reads "a reminder, not a blocker", which was written before the label
  could hold agents.
- **You have a second task for this.** `sase_bob#^starts-after-return`, also from today, asks for a "starts after
  return" label. "Starts after" already does that. Its TODO, `%sase:auto` in the actual block, is what this report covers.
  Whether to close it is one of the [questions for you](#questions-for-you).

## Whether it is worth building

`%sase:auto` picks a machine when you save, even for an agent that can't start yet. I rebuilt the load on both servers
from their run records and picked again after different waits. [How I checked](#how-i-checked) covers the limits of that
replay.

![Line chart of 360 replayed launches. The share whose best machine changes rises from 14% after 3 minutes to 39% after 69 minutes and 42% after 13 hours. The share where the saved machine is full while the other has room stays between 0% and 1.1%.](starts_after_deferred_machine_pick__final-replay.png)

**The case against.** It rarely matters today. You had five waiting agents in six days, about 2% of launches. A later pick
would have moved two of them, but both machines were at least 75% free each time.

**The case for:**

- **The preview contradicts itself.** One line says the agent starts later. The next names its machine now.
- **A waiting task spoils the pick for a ready one.** In my test, a ready task saved after a waiting one saw apollo at 20%
  free instead of 40%, because the waiting agent was counted as already there.
- **It matters more when capacity is tight.** With a quarter less capacity, the saved machine was full in 3% of cases after
  69 minutes and 7% after 13 hours.
- **You will probably chain more** once you know an agent's `done` is enough.

That supports a small feature. It doesn't support live gauges, rebalancing, or a new scheduler.

## Changes to your requirements

| You asked for | I recommend | Why |
| --- | --- | --- |
| "Starts after" launches an agent | Keep today's rule and explain it better | It already launches on `done` |
| Resolve `auto` when the other task is **closed** | Resolve it when **nothing holds the agent** | It covers `done`, closing, several links, and removing a link |
| Keep `auto` if the other task is **open** | Keep it only if the agent **can't start yet** | An open task whose agent is already `done` holds nothing |
| Only for "starts after" | Also for Blocked tasks tagged `#agent` | The pick goes stale the same way, and one rule is easier to remember |
| _(not stated)_ | Only athena, the default machine, makes the pick | Two servers could otherwise pick differently and both launch |
| _(not stated)_ | Drafts without `#agent` still get a machine on save | You chose this in the pacing plan, and no open task is in that state now |

## The design

**The rule:** _Bob picks the machine when the agent can start. If that is now, it picks as you save. If not, the block
says `@auto` until then._

![Mockup. Today's preview shows "Starts after Fix the parser lands" above "runs on apollo, auto, 40% free". The proposed preview shows "runs on auto, picked when it can start" with a hollow dot. Below, a task moves through three states: waiting with a dashed @auto pill, picked with an orange @apollo pill, and running with its agent link.](starts_after_deferred_machine_pick__final-states.png)

### From save to launch

1. **Save.** Bob checks whether the agent could start now. If so, it writes a name, as today. If not, it writes
   `sase @auto` and doesn't count that agent against any machine.
2. **Wait.** Nothing is claimed. Mistakes in the recipe still show up at once.
3. **Pick.** When nothing holds the task, athena runs a new command, `bob agents place`. It uses today's pacing rules with
   a fresh reading and writes the real name.
4. **Launch.** The named machine starts the agent by the normal path.

**The cost is a slightly later start.** The new name has to settle, and sync when the pick is apollo. Today half of tagged
tasks start within 137 seconds, so I expect up to about two extra minutes. That is an estimate.

### How it looks and reads

Use a muted, dashed `@auto` pill. It must not borrow a machine's color or the "unknown machine" warning.

**Say what "lands" means.** Add one line to the `⧗` chip's tooltip:

| The other agent | Tooltip line |
| --- | --- |
| Is still working | Starts when its agent is done, or when you check it off |
| Ended `partial`, failed, or declined | Check it off to start this agent anyway |

### Edge cases

| Case | Result |
| --- | --- |
| Several agents released together | Each pick counts against the next, so they spread out |
| You type a machine's name first | Your name wins, and Bob never changes it back to `auto` |
| You add a link to a task that already names a machine | The name stays. Type `%sase:auto` again to defer it |
| No usable capacity reading, or pacing was turned off | It runs on athena and says why |
| Every machine is excluded from pacing | It is held, with a warning that names the setting |
| The other task is canceled, or the links form a loop | Today's warning row |
| The Mac is asleep | It still launches. The note shows the name once the Mac syncs |
| athena is down | It waits, like every task that names no machine today |

## Where the reports disagreed

| Question | Answer | Evidence |
| --- | --- | --- |
| Can any server pick, relying on the vault lock? (`grk`) | **No, only athena** | `bob_sync.lock` is a local file on each machine |
| Should capture also pick when it closes the other task? (`grk`) | **No** | The Mac and athena could then pick at the same moment |
| Does an open TODO hold the agent? (`cld`, `grk`) | **No** | A tagged task with a TODO tested as launchable. Waiting for the TODO would strand it on `@auto` |
| Mark it with a new `source: "auto"`? (`gem`) | **No, add `auto: true`** | The new value made today's `sase-bob` reject _every_ request. The extra key affected only that task |
| Who owns `@auto` while it waits? (`cdx`, `grk`: nobody) | **athena** | It already owns unknown names, so anchoring and warnings keep working |
| Defer untagged drafts too? (`gem`) | **Not now** | See the [requirements table](#changes-to-your-requirements). It is easy to add later |

## For the planner

### Order of work

Readers go first and the writer goes last.

| Step | Repository | Work |
| --- | --- | --- |
| 1 | bob-cli, bob-plugins | The [tooltip lines](#how-it-looks-and-reads). This ships alone and is a fair place to stop |
| 2 | bob-cli | `auto: true` in `bob agents requests`, `bob agents place`, a `place_task` queue change, and the shared vectors |
| 3 | sase-bob, bob-plugins | Call `place` once the waits are clear. Show the `@auto` pill and tooltip |
| 4 | bob-cli | Write `@auto` for held tasks, behind a switch that is off by default |
| 5 | chezmoi | Update every machine, sync the Mac twice, turn the switch on, and check one real chain |

Bob Mac Capture needs no change to be correct. It shows Bob's own words and already accepts a pick without a color.

### Five traps in the code

- **Capture picks too early.** `machine::resolve` runs at `capture/plan.rs:504`, but waits are judged at line 2139, and
  `judge_links` sees only new links. Decide at the end, from all of the task's waits in the staged notes, and keep
  previews within their latency budget.
- **A server could write a note directly.** `note_queue/enqueue.rs` falls back to a direct write until the Mac supports the
  new change type. `place` must refuse on a server in that case.
- **Check again under the lock.** `place` confirms the tag, lane, waits, and `@auto` itself before writing. A redo may have
  started since.
- **Insert the step in one place.** In `sase-bob`, it goes in `Intake._decide`, after the wait check and before `_reserve`.
  `@auto` must also stop counting as `unknown_sase_machine`.
- **Don't reuse `can_start`.** Bob's "starts 1 agent" preview uses it and skips tasks with a TODO, but dispatch starts
  them. Fix that mismatch in step 2 of the [order of work](#order-of-work).

### Tests that matter most

1. The other agent ends `done` and its task stays open. The block gets a name and the agent starts once.
2. It ends `partial`. Nothing is picked until the task is checked off.
3. A waiting task followed by a ready one: the ready task's pick ignores the waiting one.
4. A held task with a TODO still gets a machine and launches.
5. athena picks apollo while the Mac sleeps. apollo launches once, and the Mac later applies both changes cleanly.
6. You type a name while a pick is queued. Your name stays.
7. A task that nothing holds saves byte for byte as today.

### Records to update

This needs a new decision that replaces clause 1 of `decisions:capacity-pacing-picks-at-capture` for held tasks only, plus
an update to the `capacity-pacing` glossary term. Both need your approval.

## Questions for you

| Question | Default |
| --- | --- |
| Should Blocked tasks tagged `#agent` keep `@auto` too? | **Yes** |
| Should `partial` start the next agent? | **No.** Only 5 of 313 finished runs ended that way, and part of the work may be missing |
| Close `sase_bob#^starts-after-return` as covered by this task? | **Yes**, unless you want agents to start on _any_ return, even a failed one |
| Move the week and quarter review templates to `%sase:auto`? | **Later.** They name no machine today, so they run on athena |

## Recommended solution

1. **Now:** fix the label's description yourself, since agents don't edit the vault:

   ```bash
   bob relations describe "starts after" "Begins once the other task's agent is done, or you check it off."
   ```

2. **Next:** ship the [tooltip lines](#how-it-looks-and-reads).
3. **Then:** build [the deferred pick](#from-save-to-launch). Keep `@auto` while anything holds a tagged task, let athena
   pick once when nothing does, and change nothing after that.

Leave the launch rule alone. If you would rather not maintain another moving part for a 1% case, stop after step 2.

## How I checked

- **Start and closing times:** the agent notes of all five pairs, and the `closed_at` field of the tasks they waited for.
- **Replay:** run records from both servers, with 360 launches as stand-ins for save times. The rebuilt load matched
  athena's live gauge exactly (20 units) and was one unit high on apollo (11 against 10). It measures room for one agent,
  not speed, and your real chains may follow a different pattern.
- **Live tests:** the installed `bob` 0.11.0+3 and `sase bob scan --dry-run` on a throwaway vault. I tested three ways of
  reporting `@auto`, a TODO, a finished wait, and two tasks in one draft.
- **Code:** bob-cli `43b3eedd9`, sase-bob `84c89e1`, bob-plugins `5c688987`, and bob-mac-capture `1247101a`.
- **Not tested:** nothing here is built. The extra start time and the Mac app's handling of `auto` come from reading, not
  from a run.

## About this report

2027-01-01 · bead `bob-cli-1by` · lead report, merging `__cdx`, `__cld`, `__grk` and `__gem`

**The question as the lead framed it:** Should a "starts after" link launch an agent by itself, and how can `%sase:auto`
still pick a good machine when that launch is hours away?
