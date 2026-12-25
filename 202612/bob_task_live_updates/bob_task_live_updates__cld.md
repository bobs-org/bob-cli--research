# Keeping a Bob task's bead current, and starting its agent sooner

> **Question.** What is the best way to pass every change of an Obsidian task on to its
> Bob bead, so that the running agent is reminded and not interrupted? How can an agent
> start as soon as possible after `#agent` is added, without bringing sync conflicts back?
>
> Researcher `cld`, 2026-12-25. Source task: `sase_bob#^live-bob-task-bead-mirroring`
> (bead `bob-cli-16u`).

## Short answer

**Build it.** Both halves are worth doing, and they belong together: once later edits
reach the agent, there is no longer a reason to wait before starting it.

- **Edits are being lost today.** The text of 15 of the last 72 dispatched tasks (21%)
  changed while the agent's run was open. None of those changes reached the bead.
- **The reminder exists already.** SASE reminds an agent about bead changes and refuses to
  let it finish until it has read them. What is missing is something that writes the changes
  to the bead.
- **An agent takes about 10 minutes to start.** Most of that is waiting on two timers: a
  "60-second" job that really runs every 150 seconds, and a 5-minute job. Removing those
  waits should bring it to about 3¼ minutes. The last 2 minutes are SASE's own launch.
- **Turn the note queue on first.** Starting faster means the server claims a task while you
  are still typing in it. The queue you built for this is ready but still switched off.
- **Decide one thing knowingly.** 71 of the 76 dispatched beads are in public stores. A
  line you add to such a task later will be published too.

## What you would see

You add a requirement to a task whose agent is running. About two minutes later the bead
has the new text and one note:

````text
Bob task updated

```text
+ Requirement 3: Show the old and the new value when a field changes.
~ Requirement 1
    was: Make launches fast
    now: Make launches start within 90 seconds of the tag
- Note: Try polling first
```

The Bob Task section above is the current version.
````

The agent sees this after its next command. It is SASE's existing notice, unchanged:

```text
◈ BEAD CHANGED · bob-cli-16u · 1 unread change
  + note from the user       10:19
  Read it before you continue:
    sase bead read bob-cli-16u -r "Review bead changes"
```

In Obsidian the agent chip gains one quiet mark, and only while there is something to say:

| Chip | Meaning |
| --- | --- |
| `● Running · 12m` | Nothing is waiting. The agent has read all you wrote |
| `● Running · 12m ✎` | A change was sent and the agent has not read it yet |
| `● Running · 12m ✎ not sent` (amber) | The change could not go to the bead. The Agent Card says why |
| `✓ Review · 3 · 1 change missed` (amber) | You edited too late for this run. Redo picks it up |

The Agent Card has the detail in one line: `Task changes  2 sent · last 10:19 · read 10:21`.

The last row matters most. An edit that comes too late is normal, but today nothing tells
you that the work you are reviewing does not include it.

## What I found

### The gap is real

| Fact | Evidence |
| --- | --- |
| 15 of 72 dispatched tasks changed during the run, 21 changes in all | Vault history against the dispatch ledger. Three of the 15 only reordered lines |
| The first change came 5 minutes after the request was taken, the median one after 79 | Same comparison |
| Nothing updates the task text on a bead | `late_links.py` adds linked tasks once an hour. No stage changes a drafted bead's text |
| SASE would refuse such an update | `_validate_issue_update` allows edits of `task_type_fields` on flag beads only. The Rust core has no such limit |

`research:202612/bob_bead_task_mirror/bob_bead_task_mirror__final.md` left live updates out
on purpose and asked for a renderer that could support them later. It is there:
`render_task_mirror` gives ordered text and a digest without logs, answers and warnings.

### SASE's half is mostly done

SASE's page on bead changes (`docs/reference/work-units/bead-changes.md`) describes what you
asked for in your 09:00 note:

- Claude agents are told after any tool call. Other agents are told after their next `sase`
  command.
- `sase final submit`, `sase plan propose`, `sase monitor start` and closing the bead are
  refused while a change is unread.
- Each note shows how far it got: Saved, Shown, Read or Too late.
- A `bridge` origin exists for exactly this case, "a plugin carrying a person's change in
  from another app".

**One hole matters.** An agent follows one bead only. When a `#plan` task has become an epic,
its planner is done, and the epic's agents follow their own beads. By the code I
read, a note on the Bob bead then reaches nobody. 50 of the 76 requests were plan requests.

### Where the ten minutes go

| Step | Today, median | Why | After, estimated |
| --- | --- | --- | --- |
| Saved on the Mac → committed | about 30 s | The Mac syncs once a minute | 5 s |
| Committed → on the server | 12 s | Git; the slowest tenth takes 19 s or more | 12 s |
| On the server → request taken | about 245 s | Must be seen twice, 60 s apart, by a job that runs every 150 s | 12 s |
| Taken → granted | 22 s | Bead, claim, checks | 22 s |
| Granted → admitted | 190 s | SASE's TaskTriage job runs every 5 minutes | 25 s |
| Admitted → agent running | about 120 s | SASE prepares a workspace and boots the agent | 120 s |
| **Total** | **about 10 min** | | **about 3¼ min** |

*Medians of 47 to 93 launches or commits from 19 to 25 December. The first row follows from
the timer and was not measured. The last column comes from a small simulation that gives
237 s for today's commit-to-request time, against 257 s measured. From commit to recorded
launch, 53 requests took 694 s in the median.*

**The dispatch job is much slower than designed.** It ran over its 60 seconds in 1,451 of
1,831 runs. Reading the tags takes 0.1 to 0.4 seconds, and runs with nothing tagged still
took up to three minutes. So the time goes to the later stages, most likely harvest, which
reports agent results back to Bob. New tags wait behind them for the same lock.

**The waiting protects little.** Only 4 of 63 tasks changed between the tag and the launch
request. With live updates, those four edits would have arrived as updates anyway.

### Conflicts: two things to fix before going faster

1. **The note queue is off.** `notes.servers` is still commented out in the Bob config, so a
   server writes its claim straight into the note. Today it does that more than four minutes
   after your tag. A fast claim would come while you are most likely still in that note. With
   the queue on, the server leaves the claim for the Mac, and the agent starts without waiting
   for it, because queued claims already count as made
   (`decisions:servers-queue-note-writes`). The Mac is enrolled and can make every
   kind of change a claim needs.
2. **Two thirds of all vault commits are heartbeats.** On 24 December the vault got 5,078
   commits. 3,601 touched a single agent note, and in 140 of 151 that I sampled the only
   change was the `observed_at` time. They probably cause many of that day's 1,331
   merges. They touch other files than your tasks, but each one is another chance for a push
   to be rejected.

## Is this a good idea?

Yes, with limits. These are the objections I take seriously:

- **It publishes more, and later.** Tagging a task is a clear decision to hand it over. Adding
  a line three hours later does not feel like publishing, but on a public store it is, and
  removing the line afterwards does not remove it from history.
- **Most edits are not news.** Bob itself changes priorities, freshness, lanes and logs. An
  agent that is stopped for those will learn to skim the notices.
- **Mid-run changes cost something.** Each one makes the agent stop and read, and may undo
  finished work. That is right for a new requirement and wrong for a fixed typo in a tag.

### Other approaches

| Approach | Verdict |
| --- | --- |
| Update the text **and** add one note with the differences | **Recommended.** The bead is always right, and the agent sees what is new |
| Only replace the text | The notice would say "task type fields edited", and the agent has to guess what |
| Only add notes | The task section becomes wrong, and later readers must combine it with the notes |
| Let the agent read the live task itself | Simple and always fresh, but it depends on the agent remembering, and the bead stays wrong |
| Launch from the Mac through SASE's gateway, without Git | Saves about 15 s of 200 and adds a second way to launch, with its own checks |
| Ping the server after each push | Saves about 10 s. Add it later if you miss them |

## Changes I would make to the requirements

Please check these. Each one narrows or adds to what you wrote.

| # | You asked for | I recommend | Why |
| --- | --- | --- | --- |
| 1 | All task changes | Everything that changes **what the task asks for**. Bookkeeping never sends an update by itself | See the table below |
| 2 | Corresponding beads | **Open** beads only | A closed bead is the record of a finished run. Redo reads the task again |
| 3 | (not mentioned) | Changes to the `sase` block or machine do **not** apply to a running agent | Model and workflow are fixed at launch. The Agent Card says "applies to the next run" |
| 4 | As quickly as possible | A target: **half of all tags admitted within 90 s, nine in ten within 2 min** | Without a target it will slow down again, as the 60-second job did |
| 5 | (not mentioned) | Before launch, an edit **updates** the bead instead of holding the request as `task changed` | Otherwise a quick correction can delay the launch by a day |
| 6 | No sync conflicts | Turn on the **note queue first**, and stop committing heartbeats | See above |
| 7 | Remind the agent | Also reach the **epic** that a plan task turned into | Today that note reaches nobody |

What counts as a change:

| You change | Bead text | Agent reminded |
| --- | --- | --- |
| Title, requirements, notes, checklists, code, subtasks, due date | yes | yes |
| A picture or file | yes, uploaded as at dispatch | yes |
| Agent instructions on a parent note | yes | yes |
| Task marked done | no | yes, "marked done in Bob" |
| Task canceled | existing path | its agents are stopped, as today |
| Priority, schedule, lane, freshness, tags, note it lives in | with the next real change | no |
| Logs, agent links, block ID, a question's answer | never | no |
| A link to another task | existing path (late links) | as today |

## Recommended design

```mermaid
---
title: "How does an edit in Obsidian reach the agent?"
accTitle: "Path of a task edit from Obsidian to a running agent"
accDescr: "The Mac syncs a task to the server. The server starts an agent for a new tag, or updates the bead for changed text. Only the Mac writes the task's note."
config:
  flowchart:
    rankSpacing: 30
    nodeSpacing: 30
    wrappingWidth: 260
---
flowchart TB
  TASK["`**Task in Obsidian**<br/>Bryan edits it on the Mac`"]
  subgraph SRV["Server that owns the task"]
    SEE{{"`**What changed?**`"}}
    START["`**Start an agent**<br/>claim, grant, admit`"]
    BEAD["`**Update the bead**<br/>new text and one note`"]
  end
  AGENT["`**Running agent**<br/>must read before finishing`"]
  TASK ==>|"Git sync"| SEE
  SEE -->|"new #agent tag"| START
  SEE ==>|"task text"| BEAD
  START -.->|"queues its link<br/>for the Mac"| TASK
  START -->|"launches"| AGENT
  BEAD ==>|"reminds, never interrupts"| AGENT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class TASK focus
  class SEE decision
  class START,BEAD,AGENT outcome
  style SRV fill:none,stroke:#C77C02
```

*The server reacts to each synced change once. It either starts an agent or updates the
bead, and never writes the task's note itself.*

### 1. Compare, do not track edits

On each relevant change, the bridge renders the task as it is now and compares it with the
`bob_task` text on the bead. If they differ in substance, it writes the new text.

- **The bead is the memory.** The differences for the note come from the old and the new
  text. The ledger keeps only digests, so it still holds no vault text.
- **Crashes are harmless.** Running it again finds either the same difference or none.
- **One commit, one reminder.** The new text is written with origin `host`, which reminds
  nobody, and the note with origin `bridge`, which does. Both land in one commit.
- **Before the launch is submitted, only the text changes.** From then on there is always a
  note too, because an agent may already have read its prompt.

Rules that prevent false alarms:

| Risk | Rule |
| --- | --- |
| Half-typed text is sent | Send after 60 s without a change, or after 5 min of constant editing |
| A sync briefly brings back an old version | The two readings must have a completed sync between them, as for canceled tasks |
| An agent's own signed note comes back to it | Rows signed by the bead's own agents update the text without a note |
| A new version of the renderer makes every bead look changed | Store the renderer's version. When it changes, refresh the text without a note |
| A new picture renames the others | A file keeps its name, and new ones get the next free number |
| A task moves under a private note, or gains a private link | Repeat the dispatch exposure check before each write. If it fails, send nothing and show `✎ not sent` |
| Raw links slip through | Refuse that one update. Do not set the trip that stops all intake |

### 2. A fast lane for new tags

- **Separate new tags from harvest.** Intake, draft, claim and grant become their own short
  run. Harvest gives up the ledger lock between requests, so a tag never waits behind it.
- **Start it from the sync.** A new optional setting, `agents.on_change`, names a command
  that `bob vault-sync` starts in the background when a request or a task with a running
  agent has changed. Bob still knows nothing about SASE. The 60-second job stays as a
  safety net.
- **Confirm after 10 seconds instead of 60.** That still catches a second save.
- **Admit at once.** SASE gets an admission pass that can run by itself. The bridge starts it
  after a grant. SASE still decides and is still the only one that launches.
- **Sync the Mac when it matters.** The Obsidian plugin runs `bob vault-sync` 5 seconds after
  the last edit of a task that has `#agent` or a running agent. All else keeps its minute.

### 3. Fewer commits

Write `observed_at` only together with another change, or after 10 minutes. The chip then
says "Checking" after 25 minutes instead of 3. One run in ten already comes more than 3
minutes after the last, so the chip can say "Checking" about a healthy agent.

### Who changes what

| Repository | Change |
| --- | --- |
| `sase-core`, `sase` | A `mutable` mark on task-type fields, which only the `bridge` and `host` origins may use. Admission that runs by itself |
| `sase-bob` | The update stage, the fast lane, shorter locks, and notes on child epics. Ledger columns for the text's digest, its renderer version, and the time a tag was first seen |
| `bob-cli` | `agents.on_change`. Several `-t` in one `bob agents requests` call. The counts for the chip |
| `bob-plugins` | The sync after an edit, the `✎` mark, the line on the Agent Card |
| `chezmoi` | `notes.servers`, `agents.on_change` |

It follows `decisions:machine-owns-agent-request`, `decisions:task-owned-sase-blocks`,
`decisions:servers-queue-note-writes` and SASE's `live-bead-not-snapshot`. It needs one new
decision record: which task changes reach the bead, and which never do.

### Order of work

1. **Turn on the note queue**, by the steps in `docs/vault-git-sync.md` "Turning it on".
   Configuration only. Check first that Bob is current on the second server. I did not.
2. **Fast lane and direct admission,** still with the 60-second wait. Admission after about
   2½ minutes instead of 8.
3. **Live updates,** with the note, the rules above and the child epics. Then shorten the wait
   to 10 seconds: about 1¾ minutes.
4. **Obsidian:** the early sync, the `✎` mark, and the missed-change state. About 1¼ minutes.
5. **Fewer heartbeat commits.** Independent of the rest, so it can also go first.

Steps 2 and 3 can be built in parallel. The wait must stay at 60 seconds until step 3 is
live, because until then a late edit is still lost.

### How to tell that it works

- `sase bob dispatch status` shows the median and the slowest tenth from tag to admission,
  for the last 7 days, and `sase bob doctor` warns when the target is missed.
- An end-to-end test edits a task during a run and expects one note, one reminder, and a
  refused `sase final submit` until the bead was read.
- A test edits the same line on the Mac while the server claims the task, and expects no
  conflict.
- Changing only a priority, a lane or a log writes nothing to the bead.

## Recommendation

**Build all five steps, in that order.** If you want less, build 1, 2 and 3. Together they
stop edits from being lost and cut the start from about 10 minutes to under 4.

Three questions for you, each with the default I would use:

1. **May later edits go to public beads without asking?** Default: yes, under the same checks
   as at dispatch. You allowed that for the handoff, and asking for each edit would defeat the
   purpose. If not, updates should stay off for public stores, which is 71 of 76 beads.
2. **Should "done" in Obsidian tell the agent?** Default: yes, as a reminder. It does not stop
   the agent.
3. **Is 3¼ minutes enough?** The remaining 2 minutes are SASE's own launch. I would file that
   as a separate task, because it would speed up every agent and not only Bob's.

## What I did not check

- Which stage makes the dispatch job slow. The logs show only that it is not intake.
- The Mac's own sync times and the second server's configuration.
- How often agents ignore a reminder. SASE's log of such cases does not exist on this machine,
  so there seem to be none yet.

## Sources

- **Measured on the dispatch server, read-only:** the dispatch ledger (76 requests), SASE's
  launch journal (68 launches), agent run metadata, routine logs from 21 to 25 December, and
  the vault's Git history.
- **bob-cli:** `docs/agents.md`, `docs/vault-git-sync.md`, `src/native/agents/requests.rs`.
- **sase-bob:** `docs/dispatch.md`, `docs/bob-contracts.md`, `src/bob_sase/{tick,intake,late_links,mirror,harvest,sase_api,task_types}.py`.
- **sase:** `docs/reference/work-units/bead-changes.md`, `src/sase/bead/changes/`,
  `src/sase/bead/_project_mutations_crud.py`, `src/sase/assigned_bead.py`,
  `src/sase/scripts/_bead_task_triage_admission.py`.
- **sase-core:** `crates/sase_core/src/bead/changes/unread.rs`,
  `crates/sase_core/src/task_type/spec.rs`.
