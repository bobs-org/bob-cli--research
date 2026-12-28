# Can you create a standing task from Obsidian?

2026-12-28 · bead `bob-cli-19j`

> **Question:** How will I create a new standing task from Obsidian after `sase-26h` is done? Will it be possible? If
> not, what are my options?

## Short answer

- **Not directly.** The approved plan creates standing tasks with `sase standing new`, in a terminal. Nothing in it adds
  an Obsidian command, and Obsidian has no way to run a `sase` command that you type.
- **Indirectly, yes.** Write the statement as a normal Bob task and hand it to an agent. The agent does the setup, and
  you approve the last step. No new code is needed.
- **Recommended:** once the epic lands, add a **Standing** recipe to the Task Card. It is a few lines of config, and it
  makes this about as quick as starting any other agent.

## How it would work

```mermaid
---
title: "How does an Obsidian task become a standing task?"
accTitle: "From an Obsidian task to a standing task"
accDescr: "You write the statement as a Bob task and start an agent on it. The agent plans, then writes the check and the scheduled job. It asks for approval, because agents cannot create standing tasks. When you approve, sase standing new creates the bead and the job may start agents."
config:
  layout: dagre
  flowchart:
    rankSpacing: 26
    nodeSpacing: 30
    wrappingWidth: 260
---
flowchart TD
  A["`**You write the statement**<br/>as a task in Obsidian`"]
  B["`**You start an agent**<br/>from the Task Card`"]
  C["`**The agent plans it**<br/>and you approve the plan`"]
  D["`**The agent builds it**<br/>a check and a scheduled job`"]
  E{{"`**You approve<br/>creating it?**`"}}
  F["`**Standing task exists**<br/>the job may start agents`"]
  G["`**Nothing is created**<br/>the job starts no agents`"]
  A --> B
  B --> C
  C --> D
  D --> E
  E ==>|"yes"| F
  E -->|"no"| G
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class A,B,C,D focus
  class E decision
  class F,G outcome
```

*You start in Obsidian and finish with an approval. The agent does everything in between.*

## Why there is no simple button

A standing task needs three parts, and the bead is the easy one:

| Part | Example | Where it lives | Who can make it |
| --- | --- | --- | --- |
| **A check** that finds what is false | `bugyi_chop_toobig_split` | A script | An agent |
| **A scheduled job** that names the key | `standing: file-size` | Your SASE config, in chezmoi | An agent |
| **The bead** with the statement | "Python files stay within 700 lines" | The project's bead store | You, with `sase standing new` |

`sase standing new` starts from a job that is already configured. A button that made only the bead would leave you with a
statement that nothing checks.

Two rules also block the shortcuts:

- **Obsidian's command chips and Command Mode run only `bob` commands**, and `bob` knows nothing about SASE by design.
- **Agents can't create standing tasks.** The rule is already in `sase-core`. An agent has to ask you through a gate.

## Your options

| Option | Start in Obsidian? | Extra work | Best for |
| --- | --- | --- | --- |
| **1. A Standing recipe on the Task Card** ⭐ | Yes | A few lines of config | Any new statement |
| **2. A plain `#agent` task** | Yes | None, but you write the instructions each time | The first one or two |
| **3. `sase standing new` in a terminal** | No | None | A job that is set up but has no standing task. `sase standing` will list those |
| **4. A real "create" button** | Yes | Changes in sase-bob, bob-cli and bob-plugins | Only if you create them often |

```mermaid
---
title: "Which way should you create it?"
accTitle: "Choosing how to create a standing task"
accDescr: "If a scheduled job already checks the statement, run sase standing new in a terminal. If not, use the Standing recipe in Obsidian when it is set up, or a plain agent task with the instructions written out."
config:
  layout: dagre
  flowchart:
    rankSpacing: 26
    nodeSpacing: 30
    wrappingWidth: 240
---
flowchart TD
  Q1{{"`**Does a job already<br/>check it?**`"}}
  Q2{{"`**Is the recipe<br/>set up?**`"}}
  T["`**Use a terminal**<br/>sase standing new`"]
  R["`**Use the Task Card**<br/>pick Standing`"]
  P["`**Use an #agent task**<br/>paste the instructions`"]
  Q1 -->|"yes"| T
  Q1 -->|"no"| Q2
  Q2 ==>|"yes"| R
  Q2 -->|"not yet"| P
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class Q1,Q2 decision
  class T,R,P outcome
```

*Use the terminal only when a job already exists. Otherwise start in Obsidian.*

**Why not build option 4 now?** It is possible: `sase-core` refuses only agents, so sase-bob could create the bead for
you. But somebody still has to write the check, and that is most of the work.

## The recipe

This is a draft. I haven't run it, because `sase standing` doesn't exist yet.

**1. The instructions**, as a macro in `sase.yml`. For option 2, paste this text into the task's `sase` block, below
`#plan`.

```yaml
new_standing: |-
  This task's title is a statement that should stay true. Set up a standing task for it.
  1. Read SASE's page on standing tasks. If the statement can never become true, such as a daily quota, stop and say so.
  2. Reuse a job that already checks this. Otherwise write a check that lists what is false, with evidence.
     "Can't tell" must start nothing.
  3. Add the scheduled job in chezmoi with a `standing:` key and a daily limit. Use `runs.review: each` if I should review
     every run in Obsidian.
  4. Try it with `sase axe job run -n <job>` and show me what it found.
  5. Ask me with /sase_gate to run `sase standing new`. Never create the standing task yourself.
```

**2. The button**, under `agent_card.recipes` in Bob's config:

```yaml
- id: standing
  name: Standing
  hint: Keep this statement true
  text: "#new_standing #plan"
  mode: plan
```

Then write a task such as "Every past week has a summary" in the project's note, open its Task Card, choose **Agent**,
and pick **Standing**.

## What else Obsidian can do

| After it exists | From Obsidian? | How |
| --- | --- | --- |
| Start one run | Yes | A task with `#for(<bead>, keep=true)` in its `sase` block |
| Review each run | Yes, if you turn it on | `runs.review: each` makes every run a Bob task |
| Pause, resume or close it | No | The terminal or SASE's TUI |

## Where the work stands

**3 of 13 phases are done.** The rules and the start logic have landed in `sase-core`.

`sase standing new` belongs to phase 4. That phase was closed at 3:29 this morning and reopened at 10:00, because its
code isn't on `master`. An agent is recovering it now. All nine remaining phases wait for it.

## What to do

1. **Nothing now.** Let `sase-26h.1` land.
2. **Create the first one or two with option 2.** They will show what the instructions miss.
3. **Then add the recipe.** Ask any agent to do it from this report.

## How sure I am

- **Checked in code:** agents can't create standing tasks, sase-bob is not blocked by that rule, and chips and
  Command Mode run only `bob` commands.
- **Taken from the plan, not running yet:** every `sase standing` command, and reviewing runs in Obsidian. Details may
  change before they land.
- **Read but not tested:** that a gate you approve counts as you and not as the agent. The plan relies on this too, to
  create the first standing tasks. Also untested: starting a run of a standing task with `#for`.

## Sources

- **Plan and design:** `plan:202612/standing_tasks.md`,
  [lead report](https://github.com/sase-org/sase--research/blob/main/202612/standing_tasks_for_scheduled_work/standing_tasks_for_scheduled_work__final.md),
  beads `sase-26h.1` and `sase-26h.1.4` as of December 28, 10:45 AM
- **sase-core** at `b93cd578`:
  [who may create one](https://github.com/sase-org/sase-core/blob/b93cd578/crates/sase_core/src/bead/mutation/standing.rs)
- **sase** at `cb5a3708e2`:
  [who a write counts as](https://github.com/sase-org/sase/blob/cb5a3708e2/src/sase/bead/changes/origin.py),
  [scheduler jobs](https://github.com/sase-org/sase/blob/cb5a3708e2/docs/reference/automation/scheduler-jobs.md)
- **sase-bob** at `a6e5caa`:
  [who owns what](https://github.com/bobs-org/sase-bob/blob/a6e5caa/README.md#ownership-rules),
  [`#for`](https://github.com/bobs-org/sase-bob/blob/a6e5caa/docs/dispatch.md#working-on-an-existing-bead)
- **bob-cli** at `34d1ae7c6`:
  [Task Card recipes](https://github.com/bobs-org/bob-cli/blob/34d1ae7c6/docs/reference/plugins/task-card.md#agent-recipes),
  [running Bob from Obsidian](https://github.com/bobs-org/bob-cli/blob/34d1ae7c6/docs/guides/run-bob-from-obsidian.md)
- **Decisions:** `decisions:task-owned-sase-blocks`, `decisions:task-chips-name-a-template`
