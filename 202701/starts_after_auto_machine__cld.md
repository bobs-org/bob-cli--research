# "Starts after" and `%sase:auto`: pick the machine when the agent starts

2027-01-01 · bead `bob-cli-1by` · researcher `cld`

> **Question:** Should a "starts after" link make an agent launch by itself, and how can `%sase:auto` still pick a good
> machine when that launch is hours away?

## Short answer

- **The auto-launch already works, and it does not wait for you to close the other task.** Since it shipped on
  2026-12-27, four of five waiting agents started one or two minutes after the other task's _agent finished_. You closed
  those tasks between 1.5 and 36 hours later.
- **The fifth one did wait for your close, and it is probably the one you remember.** Its predecessor's agent
  (`dev-44`) ended `partial`, not `done`. Bob holds the next agent in that case until you check the task off.
- **Your second note is the real gap, and it is worth building.** `%sase:auto` picks a machine when you save. For a task
  that has to wait, that pick is out of date before the agent starts.
- **Recommended:** keep `sase @auto` in the note while anything holds the agent. When nothing holds it any more, the
  default machine (athena) picks the freest machine, writes its name into the block, and that machine launches the agent
  as it does today.
- **One change to your plan matters most:** pick when the agent is _free to start_, not when the other task is _closed_.
  Picking on close would have missed four of your five real cases.

## What happens today

### When the next agent starts

Every task with a "starts after" link and an agent on both sides, from the vault and the agent notes:

| Waiting agent | Other agent finished | Result | Waiting agent picked up | Other task closed |
| --- | --- | --- | --- | --- |
| `sase-26h` (two links) | 12-27 22:46 (the later one) | `done` | 12-27 22:47 | 12-28 10:47 and 12-29 10:39 |
| `gtd-3` | 12-28 09:35 | `done` | 12-28 09:36 | 12-28 11:10 |
| `bob-cli-19u` | 12-28 18:30 | `done` | 12-28 18:32 | 12-29 11:09 |
| `bob-cli-1au` | 12-29 19:21 | `done` | 12-29 19:23 | 12-30 13:18 |
| `dev-48` | 12-30 02:33 | **`partial`** | 12-30 07:53 | **12-30 07:51** |

Four older tasks also have the label. They are from November and never had agents.

I ran the installed `bob` (0.11.0+3) on a throwaway vault, with the other task left open each time:

| Other task's agent | Verdict | Does the waiting agent start? |
| --- | --- | --- |
| Running | `waiting` | No |
| In Review, `done` | `finished` | **Yes** |
| In Review, `partial` | `needs_you` | No, until you check the task off |
| Failed | `needs_you` | No, until you check the task off |

This is the rule you approved in `decisions:agents-wait-on-their-tag`. The waiting task needs the `#agent` tag. The link
alone never launches anything.

### Which machine it starts on

On the same vault I previewed a waiting task with `%sase:auto`. Bob printed these two lines together:

```text
  ⧗ Starts after “Fix the parser” lands · running …
runs on ● athena · auto · checks again when you save
```

The first line says the agent starts later. The second picks its machine now. That is the flaw:

- **The reading expires first.** Bob trusts a capacity reading for three minutes. The five real waits lasted about
  6 minutes, 35 minutes, 35 minutes, 69 minutes, and 13 hours.
- **The pick leans the wrong way.** At save time the other agent is often still using its machine. By the time yours
  starts, that room is free again.

`%sase:auto` was only turned on this morning (01:58), so no waiting task has been hurt by this yet.

## Is this a good idea?

**Yes, at about half the size the title suggests.** The launch rule, the `⧗` chip, the `↳ 1 agent next` count, and the
link sentences all exist. What is missing is one deferred choice.

The case against it:

- **It is rare so far.** Five waiting agents in six days, against roughly 30 agent tasks a day.
- **A poor pick is cheap.** The agent queues on a busier machine. Nothing breaks.
- **It reverses a day-old decision.** `decisions:capacity-pacing-picks-at-capture` rejected keeping `@auto` in the note,
  because every reader would have to learn the word and no machine would own the request.

I still recommend it. That record names its own reopening condition: you want a saved task to move by itself. The
ownership objection also has a simple answer, because Bob already gives an unknown machine name to the default machine.
My test showed `@auto` owned by athena today. And chaining tasks is exactly when you are not there to fix a bad pick.

**If you want the smallest useful step,** do only the wording fix under [What you see](#what-you-see). It addresses the
confusion that prompted this task.

## Changes to your requirements

| You asked for | I recommend | Why |
| --- | --- | --- |
| "Starts after" should auto-launch an agent | No new launch behavior. Explain the current one better | It already launches when the other agent finishes with `done` |
| Resolve `auto` when the target task is **closed** | Resolve it when **nothing holds the agent** | Four of five launches came before the close. A task can also have several links, or be Blocked as well |
| Keep `auto` for a "starts after" link to an open task | Keep it when **anything** holds the agent: that link, `Depends On`, a future date, or an open TODO | One rule is easier to remember, and the later pick is the same code. Six tasks were Blocked when tagged between 12-21 and 12-24, though none since |
| _(same)_ | Do **not** keep it when the other task is open but its agent is already `done` | That agent starts at once, so Bob should pick at once |
| _(not stated)_ | The default machine makes the pick | Two machines reading slightly different numbers could both claim the task |
| _(not stated)_ | The note ends up with a real name, such as `sase @apollo` | Everything after the pick then works unchanged, and you can see where it ran |
| _(not stated)_ | The link alone still never launches an agent | Four of your nine tasks with this label never had an agent |

## The design

**The rule, in one sentence:** _Bob picks the machine when the agent can start. If that is now, it picks as you save. If
not, the block says `@auto` until then._

### How it runs

1. **Save.** Capture asks the same question dispatch asks: would this agent start now? If yes, it writes a name, as
   today. If not, it writes `sase @auto`.
2. **Wait.** The tag stays where it is. Nothing is claimed, and there is no bead.
3. **Release.** On its normal pass, athena sees an `@auto` task that nothing holds.
4. **Place.** athena calls a new command, `bob agents place`. Bob reads fresh capacity, applies the existing pacing
   rules, and writes the name.
5. **Launch.** The named machine claims the task by the normal path.

This looks at the current _state_, not at a "closed" _event_. So it also works when you remove the link, when a redo
finishes, when a merged task's replacement finishes, or when athena was down at the time.

### `bob agents place`

It is a sibling of `bob agents anchor`, with the same guards (locator, intent digest, note revision, occurrence).

- **Only the default machine may run it**, and only while the block still says `@auto`. If you typed a name meanwhile,
  yours wins and nothing is written.
- **It reuses `pick_machine`.** Room first, then the largest share free, then the shortest line. Machines with
  `capacity_pacing: false` stay out.
- **It counts agents that are about to start.** Ready tasks that name a machine but are not claimed yet count as one unit
  each. Without this, five tasks released by one finish would all land on the same machine.
- **It never gets stuck.** If no reading is usable, or pacing was turned off meanwhile, it uses the default machine and
  says so. That machine is up, because it is the one doing the picking.
- **It writes through the note queue**, as a new change type `place_task`. A later claim from apollo already waits for
  earlier changes to the same task, so the order is safe across machines.

### What you see

**While you type**, the preview stops contradicting itself:

```text
🪢 would link to "Fix the parser" · starts after   work.md ^fix-parser
  ⧗ Starts after “Fix the parser” lands · running 12m
runs on ○ auto · picks a machine when it starts
```

**In Obsidian**, the block gets a quiet `@auto` pill: muted text and a dashed outline, meaning "not decided yet". It
must not use a machine's color or the unknown-machine warning.

| Moment | Block | Tag tooltip |
| --- | --- | --- |
| Waiting | `sase @auto` (muted, dashed) | Bob picks the machine after “Fix the parser” lands |
| Released | `sase @apollo` (orange) | Will run on apollo |
| Picked up | `sase @apollo` | The normal agent chip |

**Say what "lands" means.** This is the cheapest fix here, and it targets the actual misunderstanding. Add one line to
the `⧗` chip's tooltip:

| Situation | Tooltip line |
| --- | --- |
| Other agent still working | Starts when its agent finishes, or when you check it off |
| Other agent ended `partial`, failed, or declined | Check it off to start this agent anyway |

### Edge cases

| Case | Result |
| --- | --- |
| Several "starts after" links | Picks once, after the last one is finished |
| You remove the link | Picks on the next pass |
| The other task is canceled | Existing warning row. The block keeps `@auto` |
| You remove `#agent` | The block keeps `@auto` and does nothing. Tagging it again works |
| You add a link to a task that already names a machine | The name stays. Bob never replaces a name with `auto` |
| The Mac is asleep | Servers still launch, because they read queued changes. The note shows the new name once the Mac wakes |
| athena is down | `@auto` tasks wait, like every task that names no machine today |
| You copy or duplicate the task | `sase @auto` is already valid in a draft, so it behaves like a new capture |

## Approaches I rejected

- **Pick when the other task is closed.** Most launches happen before the close. Capture, Obsidian, and the phone can
  all close a task, so each would need the code.
- **Keep picking at save time.** Free, but the choice is stale every time a task waits.
- **Let every machine work out the pick.** Their readings differ, so two could claim one task or none would.
- **Always write `@auto`, even for agents that start now.** This is a tidy rule, but it slows the common case. About 97%
  of your agent tasks start right away.
- **Hold `@auto` until some machine has room.** That turns Bob into a second queue beside SASE's.
- **Have SASE place the agent.** Possibly right in the long run, but much larger. Nothing here blocks it.
- **Launch from the link without `#agent`.** One missed label on a human task would start an agent.

## Costs and risks

- **A slower start on another machine.** Today's launches took one to two minutes. The new name has to sync and settle
  again, so I expect one or two minutes more when the pick is not athena. That is an estimate, not a measurement.
- **More depends on athena.** It already owns every task that names no machine, and ran about half of recent agents.
- **Version skew.** An older `sase-bob` rejects any new `machine.source` value, which would stop **all** intake on that
  host. So keep `source: "block"` and `known: false`, and add a new key, `auto: true`. An older `sase-bob` then only
  writes an "unknown machine auto" warning row on that one task.
- **Capture is the hardest part.** It picks the machine right after parsing, before it knows what the links point to.
  The pick has to move to the end, after `judge_links`, without slowing the preview.

## Order of work

Readers go first and the writer goes last, so no machine meets a word it does not know.

| Step | Repository | Work |
| --- | --- | --- |
| 1 | bob-cli | `auto: true` in `bob agents requests`, `bob agents place`, the `place_task` queue change, shared vectors |
| 2 | sase-bob | Call `place` for an `@auto` task that qualifies and that nothing holds. Show it in `dispatch status` |
| 3 | bob-plugins | The `@auto` pill in every copy of the shared pill code, and the new tooltips |
| 4 | bob-cli, Bob Mac Capture | Write `@auto` when held, behind a new switch that is off. Preview words and a hollow dot |
| 5 | chezmoi | Turn the switch on once every machine is updated, then check one real chain |

The released Mac app should cope with step 4: it already accepts a pick without a color and shows Bob's own words.

**Tests that matter most**

1. The other agent ends `done` with its task still open: the block changes from `@auto` to a name, and the agent starts.
2. It ends `partial`: nothing is picked until the task is checked off.
3. Three tasks released together spread across machines when room is tight.
4. No capacity reading: the task runs on the default machine and says why.
5. You type `@athena` while a pick is queued: your name stays.
6. A task that nothing holds saves byte for byte as it does today.

**Records to change**, through `/sase_memory_write` and with your approval: a new decision that supersedes clause 1 of
`decisions:capacity-pacing-picks-at-capture` for held tasks only, and the `capacity-pacing` glossary term. The term now
says Bob chooses once, when the capture is saved.

## Decisions for you

1. **Which holds keep `auto`?** I recommend all of them. The narrow choice is "starts after" only, and it saves almost no
   work.
2. **Should `partial` start the next agent?** I recommend **no**. Only 5 of 314 runs with a result ended `partial`. In at
   least three of those, part of the goal was missing or broken. In `dev-44` only a rollout was left, so there a "yes"
   would have saved you about five hours.
3. **Record the decision?** I recommend yes, because this changes one that is a day old.

## Recommended solution

Build the deferred pick, and leave the launch rule alone.

1. Keep `sase @auto` in the block while anything holds the agent.
2. When nothing does, athena picks with the existing pacing rules and fresh capacity, and writes the real name.
3. Everything after that stays as it is.
4. Fix the tooltip wording in the same change, so it is clear that an agent's `done` is enough and that `partial` waits
   for you.

## How I checked

- **Code and docs read:** bob-cli (`agents/waits.rs`, `agents/ownership.rs`, `agents/capacity/pick.rs`,
  `capture/machine.rs`, `capture/agent_waits.rs`, `note_queue/`, `docs/task-relations.md` §24, `docs/agents.md`,
  `docs/vault-git-sync.md`), sase-bob (`intake.py`, `scan.py`, `waits.py`, `models.py`), bob-plugins (machine pill and
  agent waits), and Bob Mac Capture (`SaseMachinePresentation.swift`).
- **Decisions and plan:** `decisions:agents-wait-on-their-tag`, `decisions:capacity-pacing-picks-at-capture`,
  `decisions:machine-owns-agent-request`, `decisions:servers-queue-note-writes`, and `plan:202612/capacity_pacing.md`
  (project `dev`).
- **Vault, read only:** 376 agent notes, every "starts after" link, and the vault's Git history since 12-20 (365 tagged
  tasks). When a tag was added comes from commit times, so wait lengths can be off by a few minutes.
- **Live:** both athena and apollo can read every machine's capacity, so athena can make this pick.
- **Not checked:** I built nothing. That `dev-44` is the case you remember is my inference. The `partial` counts come from
  one-line summaries, not the full runs.

**Housekeeping:** `bob-cli-1ae` ("send a task to the machine with the most room") is still open and looks delivered by
`dev-55`.
