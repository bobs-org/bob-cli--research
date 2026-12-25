# Keep a Bob task's bead current, and start its agent sooner

> **Research query:** How should all Obsidian task changes be propagated to their
> corresponding bob task beads, reminding (not interrupting) the agent working each bead,
> and how can agent launches happen as quickly as possible after the `#agent` tag is added
> without re-introducing sync conflicts? Is this plan a good idea, or would a different
> approach be better? Lead a design that is intuitive, reliable and beautiful, clearly call
> out any justified changes to the requirements, and recommend a solution.

![Infographic: 15 of 72 tasks changed while an agent worked and none of those edits reached the bead. An edit in Obsidian would update the bead and remind the agent, and a start would drop from about 10 minutes to about 2.5.](bob_task_live_updates_infographic.png)

## Bottom line

**Build it, in [five steps](#order-of-work).** It is a good idea, and the two halves need
each other: once later edits reach the agent, there is little reason to wait before starting
it.

- **The problem is real.** 15 of 72 dispatched tasks changed while their agent was running,
  and none of those changes reached the bead (`cld`).
- **Keep one current task text on the bead, and add [one short note per
  edit](#live-updates).** The note triggers SASE's existing reminder, which never
  interrupts.
- **A start takes about 10 minutes today and can take about 2½.** Most of the wait is
  [timers and one slow job](#where-the-ten-minutes-go). The rest is mainly SASE's own
  launch, about 95 seconds.
- **[One conflict rule](#conflicts) has to change first.** With the note queue on, an edit
  you make after the server claims the task, but before the agent link arrives, becomes a
  red conflict. A faster start makes that more likely, because you may still be typing.

## What you would see

You add a requirement while the agent works. The bead's Bob Task section is replaced with
the current text, and the bead gets one note:

````text
Bob task updated

```text
+ Requirement 3: Show the old and the new value when a field changes.
~ Requirement 1
    was: Make launches fast
    now: Make launches start within 90 seconds of the tag
- Note: Try polling first
```

The Bob Task section is the current version.
````

The agent sees SASE's usual `BEAD CHANGED` notice after its next command. It has to read the
bead before it can finish.

In Obsidian, the chip changes only when there is something to say:

| Chip | Meaning |
| --- | --- |
| `● Running · 12m` | The agent has read everything you wrote |
| `● Running · 12m ✎` (muted) | Your edit is on the bead, and the agent has not read it yet |
| `● Running · 12m ✎ not sent` (amber) | The edit could not go to the bead. The Agent Card says why |
| `✓ Review · 1 change missed` (amber) | You edited too late for this run. Redo picks it up |

So `✎` appears when your edit has arrived and disappears when the agent has read it. The Agent
Card adds one row, `Task changes  2 sent · last 10:19 · read 10:21`, and hides it when there
were none. There are no pop-ups, and your own edits never light the agent walk.

## Changes I made to the requirements

Please check these. Each one narrows or adds to what you wrote.

| # | You asked for | I recommend | Why |
| --- | --- | --- | --- |
| 1 | All task changes | Every change to **what the task asks for** | Bob also edits lanes, logs and freshness. An agent stopped for those learns to skim |
| 2 | Corresponding beads | Only until the run is returned for review | A finished bead records what that run was asked. Redo reads the task again |
| 3 | As quickly as possible | A target: **half of all tags admitted within 90 s, nine in ten within 2 min** | Without one it slows down unnoticed, as [the 60-second job](#why-the-dispatch-job-is-slow) did |
| 4 | No new sync conflicts | Turn on the note queue, **and let a claim land on an edited task** | See [Conflicts](#conflicts) below |
| 5 | (not mentioned) | Before launch, an edit **updates** the bead instead of holding the request | Today it is parked as `task changed` for up to a day |
| 6 | (not mentioned) | A changed `sase` block does **not** affect a running agent | Model and workflow are fixed at launch. The card says "applies to the next run" |
| 7 | Remind the agent | Also reach the **epic** that a plan task became | Its agents follow the epic's beads, so a note on the Bob bead reaches nobody. 50 of 76 requests were plans |

### What each kind of edit does

| You change | Bead text | Agent reminded |
| --- | --- | --- |
| Title, requirements, notes, checklists, code, subtasks | yes | yes |
| A picture or file | yes, uploaded as at dispatch | yes |
| Task marked done | no | yes: "marked done in Bob". It is not stopped |
| Task canceled | as today | its agents are stopped, as today |
| Due date, priority, schedule, tags, the note it lives in | with the next real change | no |
| A note signed by one of the bead's own agents | yes | no |
| Logs, agent links, block ID, a question's answer | never | no |
| A link to another task | existing hourly path | as today |
| `agent_instructions` on a parent note | no: a bead keeps those it was drafted with, as documented | no |

## Where the ten minutes go

| Step | Today (median) | Cause | Goal |
| --- | --- | --- | --- |
| Saved on the Mac → pushed | about 30 s | The Mac syncs once a minute | 8 s |
| Pushed → on the server | 12 s † | The server checks about every 20 s | 12 s |
| On the server → request taken | 245 s † | Two sightings needed, from a job that runs every 125 s or so | 15 s |
| Request taken → granted | 22 s | Bead, claim and checks | 22 s |
| Granted → admitted | 186 s | SASE's TaskTriage job runs every 5 minutes | 5 s |
| Admitted → agent running | 95 s | SASE's own launch. The slowest tenth takes almost 5 minutes | 95 s |
| **Total** | **about 10 min** | | **about 2½ min** |

*Medians of 67 or 68 launches on athena, 19 to 25 December. † measured by `cld`; I did not
repeat it. The first row and the last column are estimates.*

### Why the dispatch job is slow

**New:** no report had found this. A run with nothing tagged and
five live agents took 65 seconds, and the next starts 60 seconds after it ends. In my stack
samples, 199 of 201 were in *harvest*, the stage that reports agent results back to Bob:

- **54% of a second profile was opening bead stores.** Harvest opens a fresh one for every live
  run, and each opening does two GitHub fetches, one of them for the whole code repository. I
  saw 10 fetches in 12 seconds.
- **34% was reading SASE's agent index,** again once per agent.

Opening each project once per run, and reading the index once, should remove most of that.
New tags wait behind harvest for the same lock, so [this fix](#a-faster-start) also speeds
up starts. [The harvest-lock diagram](#figure-harvest-lock) contrasts today's repeated reads
and shared-lock wait with the proposed harvest, which would release the lock between agents.

<div id="figure-harvest-lock">

```mermaid
---
title: "Why would new tags wait less for harvest?"
accTitle: "How reporting agent results affects new tags"
accDescr: "Harvest currently repeats store and index work and makes new tags wait for a shared lock. The proposal reuses each project store and the index and releases the lock between agents."
config:
  flowchart:
    rankSpacing: 32
    nodeSpacing: 24
    wrappingWidth: 260
---
flowchart TB
  subgraph NEXT["Proposed"]
    direction TB
    P["`**Harvest**<br/>Open store per project<br/>Read index once per run`"]
    F["`**New tags**<br/>Short job can proceed`"]
    P -.->|"Releases the ledger lock<br/>between agents"| F
  end
  subgraph NOW["Today"]
    direction TB
    N["`**Harvest**<br/>Open store per live run<br/>Read index per agent`"]
    T["`**New tags**<br/>Wait behind harvest`"]
    N -->|"Holds the ledger lock<br/>during harvest"| T
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class N,P focus
  class T muted
  class F outcome
  class P,F proposed
  style NOW fill:none,stroke:#6B7280
  style NEXT fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_Harvest would reuse each project’s bead store and release the ledger lock between agents so the job for new tags could run sooner._

</div>

## Recommended design

```mermaid
---
title: "Where does an edit in Obsidian go?"
accTitle: "Path of a task edit from Obsidian to an agent"
accDescr: "The Mac syncs a task to the server that owns it. The server starts an agent for a new tag, or updates the bead for changed text. The agent link goes back through the queue."
config:
  flowchart:
    rankSpacing: 34
    nodeSpacing: 40
    wrappingWidth: 260
---
flowchart TB
  TASK["`**Task in Obsidian**<br/>Bryan edits it on the Mac`"]
  SEE{{"`**What changed?**<br/>Owning server`"}}
  START["`**Start an agent**<br/>claim, grant, admit`"]
  BEAD["`**Update the bead**<br/>new text and one note`"]
  AGENT["`**Running agent**<br/>must read before finishing`"]
  TASK ==>|"vault sync"| SEE
  SEE -->|"new #agent tag"| START
  SEE -->|"task text"| BEAD
  START -.->|"queues its link<br/>for the Mac"| TASK
  START -->|"launches"| AGENT
  BEAD -->|"reminds"| AGENT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class TASK focus
  class SEE decision
  class START,BEAD,AGENT outcome
```

*The server that owns the task either starts an agent or updates the bead. It never writes the
task's note itself: the agent link goes back through the queue, and the Mac adds it.*

### Live updates

The bridge (`sase-bob`) renders the task as it is now and compares it with the text on the
bead. If what it asks for has changed, one commit does two things:

1. **It replaces the `bob_task` field** (and the title, if the bridge wrote it) with event
   origin `host`, which reminds nobody.
2. **It adds the note with the differences** with origin `bridge`, which reminds once. Before
   the launch is submitted, it skips the note.

[The requirement-reminder diagram](#figure-requirement-reminder) traces where a requirement
edit could end up before review: blocked by the privacy check, updated silently before
launch submission, or sent with one reminder.

<div id="figure-requirement-reminder">

```mermaid
---
title: "Would a requirement edit remind the agent?"
accTitle: "Proposed updates to a Bob task before review"
accDescr: "A failed privacy check blocks the update. Before launch submission the bridge only replaces the text. After submission one note reminds the agent after its next command."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 22
    wrappingWidth: 260
---
flowchart TD
  PRIV{{"`**Privacy check passes?**`"}}
  STOP["`**Bead unchanged**<br/>Chip shows “not sent”`"]
  SENT{{"`**Launch submitted?**`"}}
  QUIET["`**Update text silently**<br/>Skip the note`"]
  BOTH["`**One commit**<br/>Update text silently<br/>Add one change note`"]
  NOTICE["`**One reminder**<br/>After the next command<br/>The agent must read the<br/>bead before finishing`"]
  PRIV -.->|"No"| STOP
  PRIV -.->|"Yes"| SENT
  SENT -.->|"No"| QUIET
  SENT -.->|"Yes"| BOTH
  BOTH -.->|"Publish changes<br/>after pushing"| NOTICE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class PRIV,SENT decision
  class STOP risk
  class QUIET,BOTH outcome
  class PRIV,STOP,SENT,QUIET,BOTH proposed
```

_Once a launch is submitted, the change note would trigger one reminder and the agent would have to read the bead before finishing._

</div>

The bead itself is the memory, so a crash is harmless: the next run finds the same difference
or none. The ledger stores only digests, never vault text.

| Risk | Rule |
| --- | --- |
| Half-typed text is sent | Send after 60 s without a change, or after 5 min of constant editing |
| A sync briefly brings back an old version | Two equal readings with a completed vault sync between them, as cancel already does |
| Private text reaches a public bead | Repeat the dispatch privacy check before every write. If it fails, write nothing to the bead and show `✎ not sent` |
| Raw links slip through | Refuse that one update. Do not trip all intake |
| A new renderer makes every bead look changed | Store the renderer version. When it differs, refresh the text without a note |
| A new picture renumbers the others | A file keeps its label, and new ones get the next free number |
| A long list of differences | Cap the note at about 20 lines, then "and N more" |

**For a child epic,** the bridge adds the same note to the open epic bead. Its land agent
follows that bead and has to read it. Phase workers and swarm researchers are not reminded;
the land agent or the planner reconciles.

### Two changes needed in SASE

- **Allow the edit.** `update()` refuses `task_type_fields` changes on anything but flag beads.
  Add a `mutable` mark to a field's definition that only the `bridge` and `host` origins may
  use. The bridge must send the complete map, because the core replaces it as a whole.
- **Always signal.** The bridge pushes in a way that can skip the change signal. I tested the
  logic in a throwaway repository: a clone that never recorded a published commit stays silent,
  and one that did signals correctly. Call `publish_changes` after the push.

### A faster start

- **Fix [harvest](#why-the-dispatch-job-is-slow) first:** one store opening per project and
  one index read per run.
- **Give new tags and live updates their own short job.** Harvest releases the ledger lock
  between agents, so neither job waits long for the other.
- **Wake that job from vault sync.** Bob touches one empty marker file when a sync brings in a
  change to a task with `#agent` or an agent link. SASE's file trigger already supports such
  paths, and Bob still knows nothing about SASE. The 60-second run stays as a safety net.
- **Confirm after 10 seconds instead of 60,** with a completed sync in between. One rule for
  every tag.
- **Admit at once.** Move admission into its own job, woken by a grant. It must take the
  *same lock file* as TaskTriage, whose path depends on the job's state folder. The 5-minute
  job stays as a safety net, and SASE stays the only launcher.
- **Sync the Mac when it matters.** The Obsidian plugin runs `bob vault-sync` 5 seconds
  after the last edit of a task with `#agent` or a live agent.

### Conflicts

**Turn on the note queue.** Everything looks ready: athena and apollo run the same Bob
build, both see the Mac enrolled and able to make every kind of change, and nothing is
pending. Only `notes.servers` is still commented out. Until it is set, servers write claims
straight into your notes.

**Then relax one check.** A queued claim is held as a conflict if *anything* in the task
changed before it arrived. The test `an_edit_that_came_first_is_asked_about` fixes that
behavior. It made sense while the bead was a snapshot. With live updates the edit reaches the
agent anyway, so the claim only adds a link. It should land when:

- the block ID is unique, and the task is open and still belongs to this machine;
- no other agent was linked meanwhile, and the agent note is about this request.

All of those checks exist already. Only the full-text comparison goes, and only for claims, as
`claim_task v2` so that an older Bob does not misread it. New block IDs keep the strict rule:
they need it to tell identical tasks apart, and only 3 of 61 requests needed one.
[The queued-claim diagram](#figure-queued-claim) separates the two branches: a new block ID
would still need matching text, while a claim could land on edited text if every check
passes.

<div id="figure-queued-claim">

```mermaid
---
title: "Can the Mac add an agent link after an edit?"
accTitle: "Proposed rules for queued changes to edited tasks"
accDescr: "A new block ID still requires a text match. For a claim, the Mac would add only the link if every task and request check passes. Otherwise it would hold the claim as a conflict."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 22
    wrappingWidth: 260
---
flowchart TD
  KIND{{"`**What is queued?**`"}}
  STRICT["`**Keep the strict check**<br/>Text must match`"]
  CHECKS["`**Task**<br/>Unique block ID<br/>Task still open<br/>Same owning machine<br/><br/>**Request**<br/>No competing agent link<br/>Agent note matches request`"]
  PASS{{"`**All checks pass?**`"}}
  LINK["`**Add only the link**<br/>Keep the edited text`"]
  HOLD["`**Hold the claim**<br/>Show a conflict`"]
  KIND -->|"New block ID"| STRICT
  KIND -.->|"Agent claim (proposed)"| CHECKS
  CHECKS -.->|"Check both"| PASS
  PASS -.->|"Yes"| LINK
  PASS -.->|"No"| HOLD
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class KIND,PASS decision
  class LINK outcome
  class HOLD risk
  class CHECKS,PASS,LINK,HOLD proposed
```

_The Mac would keep the edit and add only the agent link when every task and request check passes._

</div>

**Stop committing heartbeats.** On 24 December, 3,425 of the vault's 5,078 commits changed only
an agent note's `observed_at` time. Write it with another change, or every 10 minutes, and let
the chip say "Checking" after 25 minutes instead of 3.

### Decisions that govern this

`decisions:machine-owns-agent-request`, `decisions:servers-queue-note-writes`,
`decisions:sync-merges-task-blocks`, `decisions:conflicts-stay-lit-until-answered`,
`decisions:task-owned-sase-blocks`, `decisions:review-is-read-from-the-agent`, and SASE's
`live-bead-not-snapshot` and `canceled-bead-stops-agents`. Two new records are needed: which
task changes reach the bead, and when a queued claim may land on an edited task.

## Questions for you

| Question | Default |
| --- | --- |
| May later edits go to public beads without asking? 71 of 76 beads are public, and removing a line later does not remove it from history | **Yes,** with the same checks as at dispatch |
| Should "done" in Obsidian remind the agent? | **Yes,** without stopping it |
| Should an agent that ignores a reminder be failed? SASE only logs it today | **Not yet.** Look at the log after a few weeks |
| Is 2½ minutes enough? | **Yes for this task.** SASE's own 95 seconds would be a separate task that helps every agent |

## Order of work

1. **Groundwork.** Turn on the note queue (`chezmoi`). Fix harvest (`sase-bob`). Independent of
   the rest, and useful alone.
2. **Fast admission** (`sase`). Saves about 3 minutes per start.
3. **[Live updates](#live-updates)** (`sase-core`, `sase`, `sase-bob`), with the epic note,
   plus [`claim_task v2`](#conflicts) (`bob-cli`).
4. **[Fast lane](#a-faster-start)** (`bob-cli`, `sase-bob`, `bob-plugins`): the marker, the
   10-second wait and the early Mac sync. **Only after step 3,** because until then a late
   edit is lost or becomes a conflict.
5. **Obsidian and heartbeats** (`bob-cli`, `sase-bob`, `bob-plugins`): [the `✎`
   mark](#what-you-would-see), the card row, the missed-change state and fewer commits.

Steps 1 and 2 can run in parallel. Each step needs its own off switch.

## How to check it

- Edit a task during a run: one note, one reminder, and `sase final submit` is refused until
  the bead was read.
- Tag a task and keep editing it while the server claims it: the agent starts, the link
  arrives, your words stay, and `bob conflicts` is empty.
- Change only a priority, a lane or a log: nothing is written to the bead.
- Move a task with a public bead under a private note: nothing is sent, and the chip says so.
- Edit a plan task whose epic is running: the epic's land agent has to read the note.
- Stop the bridge between commit and push: the next run finishes without a second note.
- `sase bob dispatch status` shows the median and slowest tenth from tag to admission, and
  `sase bob doctor` warns when the target is missed.

## Where the reports disagreed

| Topic | Positions | Decision |
| --- | --- | --- |
| Note with the differences? | `cld`, `grk` yes; `cdx`, `gem` replace the text only | **Yes.** You asked for notes, and without one the notice only says "task type fields edited" |
| Does SASE need changes? | `grk` none; the others yes | **Yes,** [the two above](#two-changes-needed-in-sase) |
| Is the change signal broken? | `gem` always; `cdx` in some cases; `cld` did not raise it | **In some cases.** Cheap to fix |
| Edited task, late claim | `gem` relax the check; `cdx` never; `grk` skip the claim | **Relax it [for claims](#conflicts).** The server cannot see an edit that is still on the Mac, so skipping does not help |
| Wait before a tag counts | `cdx`, `grk` 8 s; `cld` 10 s; `gem` 15 s; none for captures (`gem`, `grk`) | **10 s for all.** A second path saves 10 s of about 150 |
| Direct ping from Mac to server | `gem` yes; `cld` later | **No.** It adds a new entry point to save about 10 s |
| Create block IDs on the Mac | `gem` yes | **No.** 58 of 61 tasks already had one |
| Changed parent instructions | `cld`, `grk` send; `gem` does not | **Do not send.** One edit to `dev` would stop every running agent |

I also considered letting the agent read the live task through `bob query`. It is simpler, but
it depends on the agent remembering, and the bead stays wrong for everyone else.

## What nobody checked

- The Mac's real sync times. [That row](#where-the-ten-minutes-go) follows from its timer.
- Why some of SASE's launches take 5 minutes. This bead's own swarm took almost 6.
- How often a claim would be held today. The queue has never carried one. For scale, 4 of 63
  tasks changed between tag and launch (`cld`).

## Question and sources

**Question.** How should edits to an Obsidian task reach its bead and remind the running
agent? How can an agent start soon after `#agent` is added, without new sync conflicts?

This is the lead report for bead `bob-cli-16u`, 25 December 2026. It merges four independent
reports (`cdx`, `cld`, `gem`, `grk`) with my own checks of the code and the live data on
athena.

- **Reports:** [cdx](bob_task_live_updates__cdx.md), [cld](bob_task_live_updates__cld.md),
  [gem](bob_task_live_updates__gem.md), [grk](bob_task_live_updates__grk.md).
- **Measured on athena, read-only:** the dispatch ledger (76 requests), SASE's launch journal,
  1,944 agent run records, routine logs, stack samples of the dispatch job, and the vault's Git
  history. On apollo, only the Bob version, queue status and configuration.
- **bob-cli:** `src/native/note_queue/dispatch.rs` (`claimed`, `check_intent`),
  `tests/cli/agents_queue.rs`, `docs/vault-git-sync.md`, `docs/agents.md`.
- **sase-bob** `20bbfc9`: `src/bob_sase/tick.py`, `harvest.py` (`_child_plan` finds the epic),
  `sase_api.py` (`machine_store`, `_publish`), `cancel.py`, `mirror.py`.
- **sase** `87312d3`: `src/sase/bead/_project_mutations_crud.py`, `bead/changes/signals.py`,
  `bead/work_env.py`, `axe/chop_policy_snapshots.py`,
  `scripts/_bead_task_triage_{admission,reconcile}.py`.
- **sase-core:** `crates/sase_core/src/bead/changes/unread.rs`.
