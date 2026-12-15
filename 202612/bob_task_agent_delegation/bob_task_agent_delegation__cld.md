# Delegating Bob tasks to SASE agents: evidence, critique, and a recommended design

**Date:** 2026-12-15 · **Researcher:** cld (one of five independent reports)

**Request.** Bryan wants certain Bob tasks (a `#sase` tag?) to become sase task beads,
possibly through the existing bug-mirroring code, and wants those beads to auto-launch an
agent. The Bob task should show at a glance which agent took the work. Agents should then
store evidence on the bead, and that evidence should be linked or rendered back onto the
Obsidian task. He asked for a critique, adjusted requirements, an ambitious scope where it
pays, a design that is intuitive, reliable, and beautiful, and a final recommendation. He
floated a new repo (`bobs-org/bob-sase`).

---

## 0. Bottom line

**Build it.** The vault shows that delegating to agents is already Bryan's dominant way of
working. But it is still a manual loop: he types a prompt from a template, writes a Work
Log line that loses the agent's identity, and cross-checks by hand the next morning. The
integration removes real, measured friction. **Reshape four parts of the plan, though:**

1. **No new repo.**
   - The vault side belongs in **bob-cli**, as `bob agents …`, next to `bob gmail` and
     `bob gcal`. Bob already owns the hard part of every external integration: who owns
     which span, journals, tombstones, the task anatomy, and conflict-safe writes.
   - SASE gets a handful of **generic** task-bead features that are not specific to Bob.
   - The rendering goes in **bob-plugins**.
   - The glue is just two CLIs exchanging JSON.
   - A third repo would be a third release train and a third contract surface. It would
     also be the one component that must understand both the vault anatomy and SASE
     internals, which is the worst possible place for that knowledge.
2. **Not the bug-mirroring code.** The GitHub issue mirror has the wrong shape:
   - It pulls; we need bob to push.
   - It only talks to GitHub through the VCS provider.
   - It creates draft beads only and hard-wires the `github` task type.
   - It runs every 15 minutes and only adds notes to beads.

   Reuse its *ideas* (an idempotency key, a journal of upstream state, budgets and
   backoff), not its code.
3. **Not `#sase`.**
   - About 100 completed tasks already use `#sase` to mean "about SASE".
   - In capture, a free `#word` at the edge of an item is a task-type marker, so `#sase`
     would be misparsed.
   - Use a new tag, **`#agent`** (no task uses it today), with an optional recipe suffix
     such as `#agent/quick`.
   - Capture gets a **`%a`** directive that writes the tag, just as `%o` writes `#off`.
4. **The hand-back matters more than the launch.**
   - Launching saves about ten seconds of typing.
   - The hand-back, meaning which agent, what state, what evidence, and one keystroke to
     close, is where Bryan loses minutes every morning.
   - So "evidence" should be a required **close note plus auto-collected evidence**
     (commits, plan, report, artifacts, and the hosted bead page). The vault shows a
     compact summary and links to the full record instead of copying it.

**The recommended design in one paragraph.**
- **Request.** Bryan writes `#agent` on a task, by hand, with `%a` in capture, or from a
  Task Card action.
- **Pickup.** On the configured launcher host, `bob agents sync` (run by an AXE routine
  about once a minute) maps the task to a SASE project. It uses the task's root walk and
  the existing `project_name_aliases` (`bob.md` → `bob-cli`, `body.md` → `body`). It then
  creates a `bob`-typed task bead and launches it with `sase bead work <id> --yes-to-all`.
  That command is idempotent and already reproduces Bryan's hand-typed
  `#gh:… #plan %m:@xlarge` prompt.
- **Pickup writes.** In one guarded write, the sync consumes the tag into an **agent
  wire** (`- [[agents/2026/bob-cli-k3|🤖 bob-cli-k3]]`), sets the task to `[/]`, and logs
  `🤖 bob-cli-k3 picked up on athena`.
- **Status.** From then on, the sync keeps a Bob-owned **agent note** up to date, a
  projection like a mail note. Its frontmatter drives a beautiful **agent chip** on the
  task row: queued, running for 12 minutes, needs you (plan), failed (retry), or review
  (2 commits).
- **Identity.** The worker agent's name *is* the bead ID, and epic agents inherit it as a
  prefix (`bob-cli-k3.1.2`). One identifier therefore ties together the task, the SASE
  TUI, commit footers, and the hosted bead page.
- **Closing.** A bead closing never completes the task. The hand-back lands in the review
  walk Bryan already uses, and he closes the task there.

---

## 1. What Bryan does today (evidence)

**The manual loop is formulaic.** The prompts of the two most recent bob-cli task-driven
launches, from their `raw_prompt.md` files:

```text
#gh:gh_bobs-org__bob-cli Can you help me complete the work associated with the ^fix-images-gkeep task in
the ~/bob/bob.md file? #beau
#plan %m:@xlarge
```

```text
#gh:gh_bobs-org__bob-cli Can you help me complete the work associated with the ^fix-cancellation-reason-prompt task in the ~/bob/bob.md file? #plan %m:@xlarge
```

After launching, Bryan parks the task with an `x*` Pomodoro close and a one-word Work Log
entry. Here is `~/bob/bob.md` as of this morning:

```markdown
- [/] #task Fix images from Google Keep! [type:: FIX] [fresh:: 2026-12-14] [created::2026-12-14] ^fix-images-gkeep
	- The image should be rendered (like the `%c` capture directive does, for example) and the `Z` keymap should work on that line!
	- ![[img/20261214_181409.png|400]]
	- 🛠️ **WORK LOG**
		- *2026-12-14 18:32* — apollo agent
```

Of the 16 tasks currently in `[/]`, 9 in `bob.md` and 6 in `sase.md` follow this pattern.
Their Work Logs read `athena agent`, `apollo agent`, `athena research`, and
`apollo research`. **None names the agent.** This report itself was launched from
`^bob-sase` ("Implement v1 bob-sase integration!"), and that task's log says only
`apollo research (+sase and +bob-cli?)`.

**Delegation is the dominant reason a task is in WIP.** From the consolidated
`wip_vs_waiting` research (`research:202612/wip_vs_waiting/wip_vs_waiting__final.md`):
- From 2026-11-20 to 2026-12-06, 158 of 178 transitions into `[/]` (88.8%) were
  immediate off-Today parks.
- About 91% of October–December Work Log entries record delegated agent or async work.
- In the daily pending-tier walk, **63% of answers are `done`**. Bryan closes finished
  agent work during that walk, so the walk *is* the agent-completion sweep.

That report also listed a future trigger: "SASE automation wants a machine-writable wait
state … on epic landing." This request is that trigger.

**Gaps the loop leaves:**

| Step                   | Today                                                       | Cost                                                                  |
| ---------------------- | ----------------------------------------------------------- | --------------------------------------------------------------------- |
| Launch                 | Retype the template in the sase TUI, choose project and size | Seconds, but error-prone (wrong project, missing `#plan`)             |
| Record who took it     | `x* athena agent`                                           | Identity lost; the agent must be found in the TUI later               |
| Know state             | Open the TUI on the right host                              | No state on the task; an agent on athena is invisible from the Mac    |
| Find evidence          | Read the chat, git log, plan, or report by hand             | Minutes per task in the morning sweep                                 |
| Close                  | Close in the walk after cross-checking                      | Fine; this human check should stay                                    |

---

## 2. What already exists to build on

Each row was verified in code or on disk. The links are repo-relative.

| Need                           | Existing primitive                                                                                                                                                                                                                                           | Where                                                                                                                                  |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| Launch a task bead headlessly  | `sase bead work <id> --yes-to-all --json`. Accepts `open`/`ready`; "an `in_progress` task assigned to a live agent is an idempotent success"; recovers stale assignees; reports `agent_name`, `launch_state`                                                       | sase `docs/reference/work-units/bead-triage.md` §4; `src/sase/bead/cli_work_entry.py:339-353`                                          |
| Prompt shape                   | The worker prompt is `#gh:<project>` + `%id(!<bead>, bead=<bead>)` + `%m:<model or size alias>` + `#bd/work_task:<bead>` + `#plan` for large/xlarge, plus optional feedback text, which matches Bryan's template                                                     | sase `src/sase/bead/work_prompt.py:73-100`                                                                                             |
| Agent identity                 | The task worker is named after the bead ID (`assignee = <task_id>`). A worker's plan becomes child epic `<bead>.1`; the child's land agent closed parent task `bob-cli-jf` ("RESOLVED by epic bob-cli-jf.1")                                                     | `cli_work_task.py:299-312`; `docs/reference/work-units/plans.md:137-146`; bead `bob-cli-jf`                                            |
| Evidence dossier               | Hosted **bead pages** with agents, commits, phases, attachments, close history, and refs, e.g. `page_url = https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-jf/README.md`; commits get a `SASE_BEAD=` footer                                     | sase `src/sase/bead_pages/rendering.py`; `src/sase/sdd/hosted_links.py:217`                                                            |
| Typed task beads               | `bead.task_types[]` config: `label`, `glyph`, `accent_color`, `agent_creatable`, `default_size`, typed `fields[]`, `body_template`, `triage.min_plus_ones`                                                                                                     | sase `docs/reference/config/automation.md`                                                                                             |
| Agent status vocabulary        | Buckets: Starting, Queued, Running, Waiting, Stopped (QUESTION), Failed, Done                                                                                                                                                                    | sase `src/sase/agent/status_buckets.py:283-293`                                                                                        |
| Scheduling on agent hosts      | AXE routines and jobs run from config alone: `script`, `interval`, `trigger: fs`. The script is called as `<script> --context <file>`                                                                                                                                | sase `docs/reference/config/scheduler.md`; `docs/reference/automation/scheduler-jobs.md`                                               |
| Vault note → SASE project      | `project_name_aliases` frontmatter (`bob.md: [bob-cli]`, `dev.md: [tailnet]`) is already resolved by `bob ref create -P`. Area hub projects (`body`, `cash`, `dev`, `job`, `love`, `nut`, `tailnet`) are named after area notes                                     | bob-cli `src/native/parent_notes.rs`; `docs/ref.md:439-445`; `~/projects/github/bbugyi200/body/README.md`                               |
| External-system ownership      | Gmail wires, the tagged `#awaiting_reply` hold, `.bob/gmail/<host>.jsonl` journals; gcal per-span hashes, written once with tombstones; single-writer pins (`gmail.writer`, `gcal.writer`, `tick.writer`)                                                          | bob-cli `docs/gmail.md`, `docs/gcal.md:775-801`, `src/native/gcal/plan.rs:1345-1400`                                                    |
| Agent signatures               | `agent.name_env: [SASE_AGENT_NAME, AI_AGENT]` signs agent-written notes `*… · 🤖 NAME*`; plugins already accept `bob-cli.ab.cld`-style names                                                                                                                         | bob-cli `src/native/agent_signature.rs`; bob-plugins `LT/136-note-stamp-twin.js`                                                        |
| Row decoration from note state | Mail-link marks: a badge on a task row computed from the linked note's frontmatter via Obsidian's metadata cache, in Live Preview and Reading view, behind a toggle gate, never spawning a process at render                                                          | bob-plugins `LT/142i-mail-link-marks.js`, `LT/271e-…`, `LT/271f-…`                                                                      |
| Status-chip faces              | Command-chip faces: ready, queued (hourglass), running (spinner), completed, attention, failed, unavailable; capsule look; reduced-motion and forced-colors handled                                                                                                       | bob-plugins `plugins/bob-chips/src/041-command-chip-dom.js`                                                                             |

**Gaps found:**
- **bob-cli:**
  - No `bob task show <locator>` JSON or Markdown read of one task block.
  - No standalone cancel CLI.
  - Only Gmail has a wire role.
- **SASE:**
  - **No auto-launch policy:** TaskTriage gates are human-only, and `%auto` covers only
    `plan`, `epic_plan`, and `question` (`src/sase/autonomy/gates.py:17-29`).
  - `external_ref` only accepts the `bug:` scheme (`src/sase/bug_links.py`).
  - No bead lifecycle hooks or "updated since" query.
  - No evidence contract at close.
  - `sase bead work --launch-feedback` exists but is hidden (`argparse.SUPPRESS`).

---

## 3. Critique: is this a good idea?

### 3.1 What the plan gets right

- **It targets the real bottleneck.** About 9 in 10 WIP transitions are delegations, and
  the daily sweep is built around closing them.
- **Beads are the right vehicle.** A bead gives a durable work order with a lifecycle,
  idempotent launches, recovery, an evidence store, a hosted dossier, and epics nested as
  children. Most important, it gives the agent a name equal to the bead ID, which solves
  the "which agent?" requirement by construction. Launching agents directly without beads
  would force bob to track lineages by hand.
- **It matches Bryan's existing principle.** The area-hub READMEs already say "the vault
  holds intent; this project holds the agent record" (`body/README.md`). The task is the
  intent and the bead is the record.

### 3.2 What is wrong or risky as written

1. **"Use the bug-mirroring infrastructure."** The code is GitHub-only (`IssueWire.number`
   is an int) and hard-wires the `github` task type (`_issue_apply.py:35-50`). It creates
   *open* drafts and deliberately never auto-readies them. It only notes reconciliation
   changes, its unique index is local to one store clone, and it runs every 15 minutes.
   Adapting it would mean adding a tracker-provider abstraction to SASE whose only
   consumer is Bob. Meanwhile the hard half, writing back into the vault, would still
   need bob.
2. **"A `#sase` tag."** It collides twice:
   - with historical topical use (100 done tasks, 94 of them in `done/mac_inbox_done.md`);
   - with capture grammar, where a free edge `#word` is a type marker
     (`decisions:capture-sigils-say-where-what-how`).

   It also names the *tool* rather than the *intent*. "Give this to an agent" is the
   intent and stays true even if the tool changes.
3. **"A new repo."** See §0. It would add a release train next to bob-cli's daily train
   (`decisions:bob-cli-releases-ride-a-daily-train`) and the plugins' sync. It would also
   need bob-cli to expose new write APIs anyway, because only bob may write task blocks
   safely.
4. **"Auto-launch" with no guardrails.** The trigger is a line of text in a file that git
   syncs. A bulk find-and-replace, a merge resolution, or an agent editing the vault could
   mass-launch agents. TaskTriage is human-only for exactly this reason. Auto-launch needs
   caps, a kill switch, and a rule that agents cannot file requests.
5. **"Agents store evidence → render it on the task."** Copying evidence into the task
   block would bloat the block, so the task should carry links and a one-line summary.
   Writing every bead note back would turn the block into a chat log. And rendering
   needs state on the Mac, where SASE's runtime state (on athena or apollo) is invisible.
   So the state has to travel through the vault itself, which every host already syncs.
6. **Unstated: what "done" means.** A bead closing is the agent's claim. The task closing
   is Bryan's verification. Merging the two would erase the human check behind the 63%
   done rate. It also contradicts the spirit of `decisions:unblocked-tasks-are-offered`:
   automation offers, and Bryan decides.

### 3.3 Requirement adjustments (explicitly called out)

| #   | Original                                                    | Adjusted                                                                                                                                                                                 | Why                                                                                                                                |
| --- | ----------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| A1  | A new repo (`bob-sase`)                                     | No new repo now. Vault side in bob-cli (`bob agents`); generic bead features in sase; rendering in bob-plugins; SASE config in chezmoi. Revisit as a small **sase plugin package** (`sase-bob`: task type, macro, routine) only if the config outgrows chezmoi | Each repo stays the authority over its own data; no third contract surface                                                          |
| A2  | Trigger tag `#sase`                                         | `#agent` (optional `#agent/<recipe>`), capture `%a`, a Task Card "Delegate" action, and a Command Mode chip                                                                                                             | Avoids topic and grammar collisions; names the intent; `%o` → `#off` is the precedent                                               |
| A3  | Reuse the bug-mirroring code                                | Bob pushes: `sase bead create` + `sase bead work`. Reuse only the mirror's patterns                                                                                                    | Wrong shape (§3.2-1)                                                                                                               |
| A4  | Any tagged task launches immediately                        | A request launches when its task is **unblocked**. A Blocked task's request waits, which gives free **scheduled and dependency-ordered delegation**                                       | Reuses Bob's derived Blocked state; "delegate this on Friday" or "after X" falls out                                                |
| A5  | Auto-launch, unqualified                                    | Auto-launch with caps (live count, launches per day), a kill switch, a dry-run mode, and **agent-authored requests refused** (`%a` refuses when an agent signature resolves; AGENTS.md rule)                           | Text in a synced file must not be an unbounded spawn trigger                                                                        |
| A6  | Agents store evidence and it is rendered on the task        | **Required close note + auto-collected evidence** (commits via footer, plan, report, artifacts, bead page), with an explicit "no artifact" reason allowed. The vault gets a one-line hand-back and links; the agent note holds the dossier summary | Keeps the task block small, the evidence trustworthy, and SASE the record                                                           |
| A7  | (implicit) bead done = task done                            | **Bead done → task "review".** Bryan closes it in the existing walk                                                                                                                       | Preserves the human verification step                                                                                              |
| A8  | (added) Make it generic                                     | Upstream five small, Bob-agnostic SASE features (§5.6): auto-launch policy, typed external refs, evidence JSON, close contract, public launch feedback / per-type work macro                                        | Answers "how to create a bead that auto-launches" for any source (Bob, GitHub labels, scripts)                                      |
| A9  | (added) Mapping a task to a project                         | Derive it from the root walk and `project_name_aliases`, with an optional `sase_project:` override; no per-task config                                                                    | Covers bob → bob-cli, sase, and every area hub with zero new data                                                                   |

---

## 4. Options considered

### 4.1 Where the bridge lives

| Option                                                         | Verdict                                                                                                                                                                                                                      |
| -------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **A. bob-native (`bob agents`), generic SASE features, plugins render** | **Chosen.** Mirrors `bob gmail` and `bob gcal`. Bob owns anatomy, journals, guarded writes, tidy, the walk, and Mac Capture (`decisions:mac-capture-is-a-thin-client`). SASE stays vault-agnostic                               |
| B. SASE mirror provider (SASE polls `bob query`)               | Rejected. Puts vault semantics in SASE; still needs bob for every write back                                                                                                                                                |
| C. Standalone `bob-sase` daemon repo                           | Rejected for now (§0). Becomes reasonable only as a thin SASE *plugin package* holding config                                                                                                                                 |
| D. The plugin launches agents (button → ssh → `sase run`)      | Rejected. Desktop-only, no headless path, bypasses the vault journal; the Mac cannot see athena's runtime                                                                                                                   |
| E. SASE-TUI xprompt `#bob:<task>` as the main entry point      | Rejected as primary (the request belongs where the task lives). A later convenience could call `bob agents delegate` from the TUI                                                                                            |

### 4.2 How the request is written

| Option                                       | Verdict                                                                                                                                                                                                                             |
| -------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `#sase`                                      | Rejected (§3.2-2)                                                                                                                                                                                                                   |
| **`#agent` / `#agent/<recipe>` tag**         | **Chosen.** Typeable anywhere (mobile, any editor), shows in plain Markdown, and no task uses it. Pickup **consumes** it into a wire, just as a Gmail link becomes the watch. The tag means "please"; the wire means "taken" |
| Inline field `[agent:: …]`                   | Rejected. Fields hold data, and this request is a one-shot gesture                                                                                                                                                         |
| New checkbox status `[@]`                    | Rejected. Prior research and `decisions:task-lanes-are-sticky` reject new waiting statuses, and `[/]` plus the chip carry the state                                                                                               |
| Pomodoro-close sugar (`x* %a`)               | Deferred. Clever but redundant                                                                                                                                                                                                      |

### 4.3 How live status reaches Obsidian on the Mac

| Option                                                                    | Verdict                                                                                                                                                                                                |
| ------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Plugin calls `sase` locally                                               | Rejected. The Mac does not run the agents; runtime state lives on athena and apollo                                                                                                                      |
| Rewrite the task line or wire text on every transition                    | Rejected. Each rewrite is an edit to a user-owned line, which risks sync conflicts and churn                                                                                                                   |
| **Bob-owned agent note per bead (`agents/YYYY/<bead>.md`), updated only on transitions** | **Chosen.** Same pattern as mail notes and their reply badge. The plugin reads frontmatter from the metadata cache. Hover preview, Dataview/Bases queries, and backlinks come free. Updates are file-local, so they never conflict with the task line |

### 4.4 How the launch happens

| Option                                                         | Verdict                                                                                                                                                                      |
| -------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| TaskTriage gate (human tap)                                    | Rejected as the default, because the human already consented by writing `#agent`. Kept as a per-recipe `confirm: true` option via a custom gate                                       |
| **v0: bob calls `sase bead work <id> --yes-to-all --json`**    | **Chosen now.** Works today and is idempotent                                                                                                                                                    |
| **v1: a generic SASE `launch: auto` policy on the bead or type** | **Upstream.** SASE becomes the one authority over capacity and budgets, and any source can use it                                                                                                        |
| AXE `proposed_launches` from a job                             | Rejected. It bypasses bead assignment (`in_progress`, `assignee`)                                                                                                                          |

### 4.5 Where evidence lives

The bead stays the source of truth, and the hosted bead page is the full dossier. The
agent note holds a **summary**: outcome, the close note, and up to a handful of evidence
links. The task gets **one** hand-back Work Log line. Nothing is copied twice.

---

## 5. Recommended design

### 5.1 Vocabulary (proposed glossary terms)

- **Agent Request:** `#agent` or `#agent/<recipe>` on an open task. It is written by
  hand, by capture `%a`, by the Task Card **Delegate** action, or by
  `bob agents delegate`.
- **Recipe:** a named launch profile in bob config (size, model, plan or not, extras,
  host, confirm).
- **Agent Wire:** the Bob-owned direct child `- [[agents/2026/bob-cli-k3|🤖 bob-cli-k3]]`,
  written once at pickup. It generalizes today's Gmail wire role.
- **Agent Note:** `agents/<YYYY>/<bead-id>.md`, a Bob-owned projection of one bead, with
  a user-owned `## Notes` section.
- **Agent Chip:** the row decoration drawn from the agent note's frontmatter.
- **Hand-back:** what the sync writes when the bead closes: the agent note's outcome and
  evidence, plus one Work Log line on the task. ("Receipt" is avoided because SASE
  already uses it for tool-run proofs.)

### 5.2 What the vault looks like

**Before.** Bryan types `#agent`, or captures `@bob+fix-images-gkeep %a`:

```markdown
- [*] #task Fix images from Google Keep! #agent [type:: FIX] [created::2026-12-14] ^fix-images-gkeep
	- The image should be rendered (like the `%c` capture directive does) and the `Z` keymap should work on that line!
	- ![[img/20261214_181409.png|400]]
```

**After pickup**, about a minute later on the Mac. This is one guarded write: the tag is
consumed, `[*]` becomes `[/]`, and an insert-only wire and log entry are added.

```markdown
- [/] #task Fix images from Google Keep! [type:: FIX] [created::2026-12-14] ^fix-images-gkeep
	- The image should be rendered (like the `%c` capture directive does) and the `Z` keymap should work on that line!
	- ![[img/20261214_181409.png|400]]
	- [[agents/2026/bob-cli-k3|🤖 bob-cli-k3]]
	- 🛠️ **WORK LOG**
		- *2026-12-15 09:12* — 🤖 bob-cli-k3 picked up on athena · plan · opus
```

**After the hand-back.** Only one log line is added; the task stays `[/]` until Bryan
closes it:

```markdown
	- 🛠️ **WORK LOG**
		- *2026-12-15 10:40* — 🤖 bob-cli-k3 handed back: Keep images render inline; `Z` opens them · 2 commits · [[agents/2026/bob-cli-k3|evidence]]
		- *2026-12-15 09:12* — 🤖 bob-cli-k3 picked up on athena · plan · opus
```

**The agent note** (`agents/2026/bob-cli-k3.md`) holds a Bob-owned region between
markers, like mail notes:

```markdown
---
parent: "[[bob]]"
type: "[[agent]]"
task: "[[bob#^fix-images-gkeep]]"
bead: bob-cli-k3
project: bob-cli
recipe: plan
host: athena
model: opus
state: review            # requested|queued|running|needs_you|failed|review|canceled
state_since: 2026-12-15T10:40
launched: 2026-12-15T09:12
finished: 2026-12-15T10:40
evidence_count: 4
bead_url: https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-k3/README.md
---
<!-- bob:agents:begin v1 -->
> [!agent] bob-cli-k3 · handed back after 1h 28m
> Keep images now render inline and `Z` opens them. Verified with the plugin
> tests and a fresh screenshot of the gkeep note.

| When  | What                                                      |
| ----- | --------------------------------------------------------- |
| 09:12 | Picked up on athena · plan recipe · opus                  |
| 09:31 | Needs you: plan bob-cli-k3.1 (2 phases) — approved 09:44  |
| 10:40 | Handed back · done                                        |

**Evidence**
- commit [2f5437d](…) fix(gkeep): render images inline
- commit [9a1c0e2](…) fix(nav): Z opens image lines
- plan [bob-cli-k3.1](…) · full record [bead page](…)
<!-- bob:agents:end -->

## Notes
```

Mobile and plugins-off readers still see self-explanatory Markdown: a `🤖 bob-cli-k3`
link and plain log lines. The task-anatomy promise that "plugins-off is plain Markdown"
holds (`decisions:task-block-anatomy`).

### 5.3 Lifecycle

```mermaid
---
title: "What states does a delegated task pass through?"
accTitle: "Lifecycle of a bob agent delegation"
accDescr: "A request waits while the task is blocked, is picked up into a running bead, may stop for Bryan's input, and ends in a hand-back that Bryan reviews; failures can be retried; only Bryan closes the vault task."
---
stateDiagram-v2
  direction TB
  state "Requested: #agent on the task" as REQ
  state "Waiting: task still Blocked" as WAIT
  state "Picked up: bead filed, task [/]" as PICK
  state "Running: worker or epic agents" as RUNNING
  state "Needs you: plan gate or question" as NEEDS
  state "Failed: retry offered" as FAILED
  state "Handed back: evidence on the task" as BACK
  state "Reviewed: Bryan closes or follows up" as DONE
  [*] --> REQ
  REQ --> WAIT: task is Blocked
  WAIT --> REQ: dependency or date clears
  REQ --> PICK: next sync pass
  PICK --> RUNNING: sase bead work
  RUNNING --> NEEDS: gate raised
  NEEDS --> RUNNING: Bryan answers in sase
  RUNNING --> FAILED: agent fails or stalls
  FAILED --> RUNNING: Retry
  RUNNING --> BACK: bead closed
  BACK --> DONE: Bryan's gesture
  DONE --> REQ: follow-up request
```

_Caption: A request waits while its task is Blocked. Agents act only between pickup and
hand-back. Only Bryan's gesture finishes the vault task, and a follow-up starts a new
request rather than reviving the old bead. (Rendered with Mermaid CLI 12.0.0 under the
PDF config: 819 × 1064 px, fit 79.7%.)_

### 5.4 Who writes what

```mermaid
---
title: "Who writes what when a vault task is delegated?"
accTitle: "Delegation handoffs between the vault, bob's sync, SASE, and the plugins"
accDescr: "Bryan's request lives in the vault; bob's sync on the launcher host files and launches a task bead, consumes the request into a wire, and later projects SASE's record and evidence back; the plugins only read the vault."
---
sequenceDiagram
  autonumber
  participant V as Vault
  participant B as bob sync
  participant S as SASE
  participant P as Plugins
  V->>B: agent tag on<br/>an unblocked task
  B->>S: bead create,<br/>bead work
  B->>V: wire, [/],<br/>log, agent note
  S->>S: agents run,<br/>close with evidence
  B->>S: each pass:<br/>read bead state
  B->>V: on change: note<br/>status, log entry
  P->>V: read note<br/>frontmatter
  P-->>P: draw chip<br/>and cards
```

_Caption: Bob's sync is the only writer on both sides of the bridge. SASE never touches
the vault, and the plugins never write; they draw from the agent note that the vault
already syncs to every host. (Rendered: 868 × 787 px, fit 75.2%.)_

### 5.5 `bob agents sync`: the reconciler

**Where and when it runs.**
- It runs on each SASE host as an AXE routine in chezmoi's global SASE config, for
  example `interval: 60`, `script: bob-agents-sync`. That wrapper calls
  `bob agents sync --host <label> --context <file>`. A `trigger: fs` on the vault's
  `.git/FETCH_HEAD` can make it react right after `bob vault-sync` pulls.
- Each host claims only requests whose recipe resolves to it (`agents.hosts.default`,
  plus per-recipe `host:`). The hosts partition the requests deterministically, so no
  cross-host locks are needed. This follows the single-writer pins bob already uses for
  Gmail and gcal.

**Pass 1: pick up requests.**
1. Find open `#agent*` tasks with `bob query --tasks` (one call). Skip any whose
   `isBlocked` is true; the chip will read "waits for …".
2. Resolve the project. Walk from the task's note toward the vault root. The nearest
   note wins if it has `sase_project:` frontmatter, or if its stem or one of its
   `project_name_aliases` names an enabled SASE project (`sase project list --json`).
   Examples:
   - `bob.md` → alias `bob-cli`
   - `sase_art.md` → parent `sase`
   - `gym.md` → `body`

   If nothing resolves, add a visible problem child (the Gmail `⚠️ **GMAIL ROUTE:**`
   precedent) and stop.
3. Write intent to the journal: `.bob/agents/<host>.jsonl` gets
   `{kind: "agents.claim", task, recipe, project, nonce}`.
4. **Adopt or create** the bead:
   - First search for an existing `bob`-typed bead whose `vault_task` field matches
     (later: `-x` with the typed external ref, §5.6 S2).
   - Otherwise create one:
     `sase bead create -T 'task(bob)' -t "<task text>" -z <recipe size> [-m <model>] -w "Delegated from the Bob vault by Bryan's #agent request" -d @<snapshot> -f vault_task=bob:fix-images-gkeep -f vault_note=bob.md -f recipe=plan`.
     It runs from the project's primary checkout, so the bead lands in that project's
     store.
5. One guarded vault write (capture-style preimage check):
   - consume the tag, set `[ ]`/`[*]` → `[/]`, add the wire and the Work Log entry;
   - create the agent note.

   A failed preimage check (Bryan is editing that line) just retries on the next pass.
6. `sase bead work <id> --yes-to-all --json`. It is idempotent, so a crash between any
   two steps converges on the next pass.

**Pass 2: refresh the live delegations this host launched.**
1. One `sase bead read <ids…> -f json` (several IDs return an array).
2. One `sase agent list -j`, filtered to names in the bead's lineage (`<bead>`,
   `<bead>.*`).
3. Derive the state:

   | Condition                                          | State       |
   | -------------------------------------------------- | ----------- |
   | Bead closed, resolution `done`                     | `review`    |
   | Bead closed, `canceled` or `superseded`            | `canceled`  |
   | Any lineage agent Stopped/QUESTION, or a plan pending | `needs_you` |
   | Newest lineage agent Failed, or the assignee is stale | `failed`    |
   | Running or Starting                                | `running`   |
   | Otherwise                                          | `queued`    |

4. Write the agent note **only when the state hash changes**; the journal keeps the last
   hash.
5. Add a Work Log line only for **milestones**: picked up, the first needs-you of an
   episode, failed, and handed back. Running and queued transitions write nothing to the
   task.

**Ownership rules (the gcal and Gmail discipline):**
- **Task line.** Bryan owns it. Bob edits it exactly once, at pickup, and never reasserts.
- **Wire.** Bob owns it and writes it once.
  - If Bryan deletes it, bob writes a tombstone, never recreates it, and adds a note on
    the bead ("vault task detached"). The agent is not killed.
  - Moves carry the wire byte for byte, as they do Gmail wires.
- **Agent note.** Bob owns the region between the markers; Bryan owns `## Notes`.
- **Task lifecycle.**
  - When Bryan completes or cancels the task while an agent runs, bob adds a note on the
    bead and never kills the agent silently.
  - Stopping an agent is an explicit action (Task Card → **Stop agent** →
    `bob agents stop`, which closes the bead as `canceled` and stops the lineage).

**Recipes** (bob config; the defaults mirror Bryan's habit):

```yaml
agents:
  enabled: true
  hosts: { default: athena }
  folder: agents
  caps: { live: 8, launches_per_day: 30 }
  default_recipe: plan
  recipes:
    plan:   { size: xlarge }                    # = today's "#plan %m:@xlarge" (size xlarge adds #plan)
    quick:  { size: small, model: "@xlarge" }   # simple task, no plan; the "simpler tasks" fast path
    beau:   { size: xlarge, extras: "#beau" }   # needs a public --feedback flag (S5)
    research: { extras: "#research" }           # v2: needs agent-launchable research swarms
```

### 5.6 The SASE side

**Needed for v0 (configuration only, in chezmoi's global SASE config):**
- A `bob` task type:
  - `label: Bob task`, a glyph, `accent_color`, `agent_creatable: false`;
  - fields `vault_task` (pattern `^[a-z0-9_/.-]+:[A-Za-z0-9_-]+$`), `vault_note`, and
    `recipe` (enum);
  - a `body_template` that tells the worker: "Read the live task with
    `bob task show {{ vault_task }} -f markdown` (the live task wins over this snapshot);
    view its images; do not edit the task block, because bob writes your status back;
    close with a note that says what changed and how you verified it."
- The AXE routine.
- Because the type is not agent-creatable, agents cannot file Bob requests through
  SASE either.
- Bob beads go `open → in_progress` through `bead work` and never sit in `ready`. They
  therefore stay out of bob-cli's existing triage pile, which holds 424 `ready` task
  beads out of 828.

**Generic upgrades (upstream, ranked by value):**

| #   | Feature                                                                                                                                                                                                                       | Why generic                                                                                                                  |
| --- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| S1  | **Auto-launch policy.** `launch: auto` on a task type (or `--launch auto` at create). Honored at create or when the bead becomes `ready`, with the triage chop as backstop. Respects dependencies and per-project caps. Refused for beads created inside agent runs unless the type opts in | The direct answer to "how do I create a bead that auto-launches?" for Bob, GitHub issues labeled `agent:auto`, scripts, phones |
| S2  | **Typed external refs.** `<scheme>:<namespace>#<id>` beyond `bug:`, e.g. `bob:vault#bob__fix-images-gkeep`, keeping the unique index and giving the TUI a per-scheme chip and link                                                                             | Hard idempotency for any external source; today only `bug:` parses (`bug_links.py`)                                          |
| S3  | **Evidence JSON.** `sase bead evidence <id> -f json` (or a `read` JSON field) listing commits, artifacts, plans or child epics, refs, and `page_url`, the same data the bead page renders                                                                     | Any consumer (bob, Telegram, a web UI) can render evidence without scraping pages                                             |
| S4  | **Close contract per task type.** `close.require_note` and `close.require_evidence`, with `--no-evidence "<reason>"` as the escape hatch                                                                                                    | Makes "agents must leave evidence" enforceable without trusting each prompt                                                   |
| S5  | **Public launch feedback + per-type work macro.** Promote the hidden `--launch-feedback` flag to a public `-F/--feedback`, and let a type name its `work.macro`, default model, and autonomy (today the `work_task_bead` override is per project) | Recipes such as `#beau` or `%auto` without hacks; vault-aware worker prompts                                                  |
| S6  | `sase bead list --updated-since`                                                                                                                                                                                              | Cheap polling for any mirror (today `--since` filters by creation)                                                            |
| S7  | Document (and test) that a child epic's land agent closes its parent **task** bead. This was observed for `bob-cli-jf`, but the land macro's parent paragraph names only phase and plan parents                                                                         | Bob's hand-back depends on the task bead closing                                                                             |

### 5.7 Evidence: contract, collection, rendering

- **Contract (prompt in v0, enforced by S4 later):**
  - The close note must say *what changed and how it was verified*.
  - There must be at least one evidence item, or an explicit no-evidence reason (for
    pure answers, the note *is* the evidence).
- **Collected automatically:**
  - commits with `SASE_BEAD=<id>` footers, including those of epic children;
  - the plan and child epics;
  - artifacts attached with `sase artifact create -b`;
  - research reports (when a ref note exists, link `[[ref/chat/…]]`, else the hosted
    URL);
  - the bead page URL, always.
- **Rendered:**
  - the agent note: summary callout, timeline, and up to about six evidence links;
  - one hand-back line in the task's Work Log;
  - the chip count ("2 commits").
  - Small image evidence (screenshots of UI fixes) could later be copied into
    `img/agents/` so it renders inline (v3; size-capped).
- **Not rendered:** bead notes and chat transcripts. Those belong to the full record.

### 5.8 Rendering in Obsidian (bob-plugins)

**Agent chip on the task row.** It follows the mail-link-marks architecture: a pure
model, a CM6 widget, a Reading-view sweep, a toggle gate, and metadata-cache data, with
no spawned processes. It uses the command-chip faces and inks:

| State      | Chip                                   | Glyph                                     | Ink                    |
| ---------- | -------------------------------------- | ----------------------------------------- | ---------------------- |
| requested  | `🤖 requested` (on the `#agent` pill)  | hourglass                                 | muted                  |
| waiting    | `🤖 waits for ^prep` / `· Fri`         | clock                                     | muted                  |
| problem    | `🤖 no SASE project for gym`           | alert                                     | orange                 |
| queued     | `🤖 bob-cli-k3 · queued`               | hourglass                                 | muted                  |
| running    | `🤖 bob-cli-k3 · 12m`                  | spinner (static under reduced motion)     | accent                 |
| needs you  | `🤖 bob-cli-k3 · needs you · plan`     | alert                                     | orange                 |
| failed     | `🤖 bob-cli-k3 · failed · retry`       | cross                                     | red                    |
| review     | `🤖 bob-cli-k3 · ✓ review · 2 commits` | check                                     | green                  |
| canceled   | `🤖 bob-cli-k3 · canceled`             | ban                                       | muted                  |

**Other surfaces:**
- **Elapsed time** comes from `state_since` via the minute ticker, so the vault is not
  rewritten every minute.
- **Hover:** Obsidian's native page preview of the agent note works for free. A custom
  hover card (relation mention card pattern) can come later.
- **Click:** opens the agent note; ⌘-click opens the bead page.
- **Wire glyph.** The anatomy registry gains the agent wire as a wire subtype: a
  monochrome robot stroke, emoji hidden at rest, following the existing shared-vectors
  rule (`decisions:task-block-anatomy`).
- **Task Card "Agent" section.** Shows state, model, host, the timeline, and evidence
  links. Actions run `bob agents …` through Command Mode: **Retry**, **Stop agent**,
  **Detach**, **Follow up…**, **Open bead page**, **Copy `sase` command**. Command chips
  only run `bob` commands, which is exactly why every action is a bob verb.
- **Status bar** (Command Mode run-chip pattern): `🤖 2 running · 1 needs you · 3 to
  review`; clicking it walks the review items.
- **Agent Card** (v3): a property card on agent notes (glyph tile, title, rail with state
  and model, plus Evidence and Timeline cabinets), so agent notes look like the rest of
  Bob.

### 5.9 Guardrails and failure handling

| Risk                                                             | Handling                                                                                                                                                                       |
| ---------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Mass launch from a bulk edit or merge                            | `caps.live`, `caps.launches_per_day`, and at most N pickups per pass; anything beyond becomes "queued (cap)". `agents.enabled: false` and `bob agents pause` act as kill switches. `bob agents sync --dry-run` previews a pass |
| Agents delegating to agents through the vault                    | `%a` refuses when `agent.name_env` resolves; an AGENTS.md rule; the `bob` type is not agent-creatable; caps                                                                                    |
| Crash between bead create and vault write                        | The journal records intent; the next pass adopts the bead by field (S2 makes this a unique key); `bead work` is idempotent                                                                    |
| Two hosts claiming one request                                   | Deterministic host partition by recipe                                                                                                                                         |
| Sync conflicts with Bryan's edits                                | Only one line edit (pickup), behind a preimage guard; everything else is inserts or Bob-only files                                                                                   |
| Agent stalls, machine restarts                                   | State `failed`; **Retry** runs `sase bead work --yes-to-all`, which recovers stale assignees                                                                                                       |
| Task moved, renamed, deleted                                     | Block ID plus wire; moves carry it; a missing wire tombstones and adds a bead note, never a kill                                                                                                 |
| Child epic lands but the task bead stays open                    | Treat "all lineage closed and the bead open after 1h" as `needs_you · close bead`, and file S7                                                                                         |
| `sase` missing or not logged in                                  | `bob agents doctor`; the chip shows "problem"; nothing is lost                                                                                                                             |

### 5.10 What not to build

- **Do not auto-complete the vault task** when the bead closes (A7).
- **Do not mirror SASE task beads into the vault.** The 424 ready beads would swamp it;
  the bridge stays one-way for *requests*.
- **Do not sync bead notes or chats into the task block.** Only milestones and the
  hand-back go there.
- **Do not add a checkbox status** for delegated work. `[/]` plus the chip is enough,
  consistent with the `wip_vs_waiting` conclusions.
- **Do not put live state on the task line**, and never have a plugin spawn processes
  per row.
- **Do not build a `bob-sase` daemon or repo now**, and do not build a tracker-provider
  abstraction in SASE for a single consumer.

---

## 6. Rollout

Each phase is shippable alone. bob-cli changes ride the daily train, with `!` on any
contract break. Plugin changes deploy through `bob plugins sync`.

1. **v0: the loop, no SASE code changes.**
   - **bob-cli:**
     - `bob task show <locator> -f json|markdown`, which is useful to every agent today;
     - `bob agents sync|list|delegate|retry|stop|detach|doctor`;
     - the `agents:` config, journal, agent notes, and wire classification (registry plus
       vectors);
     - capture `%a`.
   - **chezmoi:** the `bob` task type and the AXE routine.
   - **bob-plugins:** the agent chip and wire glyph.
   - **Acceptance:**
     - `#agent` on a Ready task picks up within 2 minutes on the Mac;
     - a crash injected after `bead create` converges without a duplicate;
     - a Blocked request waits and then launches when its date arrives;
     - `--dry-run` writes nothing;
     - caps hold under a 20-task bulk tag;
     - plugins-off Markdown reads correctly.
2. **v1: generic SASE pieces.** S1 (auto-launch policy) and S2 (typed external refs);
   bob switches to them. Also S5, so the `beau` recipe and `%auto` work, and S7.
3. **v2: evidence quality.**
   - S3 (evidence JSON) and S4 (close contract);
   - the Task Card Agent section and status-bar summary;
   - the hand-back appears on the walk landing card;
   - research recipe support once agents can launch research swarms (the vault's own
     `^sase-re…` task for a `/sase_research` skill).
4. **v3: delight.**
   - the Agent Card property card and a project-card "Agents" cabinet;
   - inline screenshot evidence;
   - **Follow up…** files a chained bead (`derives-from`) with the previous bead's
     context, or continues the agent session if SASE exposes that;
   - Mac Capture idle-agenda marks for needs-you and review.

Each phase writes a decision record in the governed domains. At minimum:
- `agent-requests-are-consumed-into-wires`
- `agent-notes-are-stored-projections`
- `bead-done-is-review-not-done`
- `tasks-map-to-sase-projects-by-root-walk`

---

## 7. Risks and open questions

- **Agent volume and cost.** Easier launches will mean more launches. The caps are a
  floor; Bryan should pick the defaults.
- **Prompt quality.** Bob tasks are terse (title plus a screenshot). `bob task show`
  should include the parent project note's summary and linked tasks so workers get
  enough context. This is no worse than today's prompts, which point at the same block.
- **Which host by default?** Today's logs mix athena and apollo. v0 should use one host
  (athena); per-recipe hosts come later.
- **Should a hand-back make the task due in today's walk** even if `pending_interval` has
  not elapsed? This needs a decision against `decisions:review-walk-is-tiered`. I lean
  yes for `review`, so the `s` attention mark lights when an agent finishes.
- **Spelling of the `%a` recipe suffix** (`%a/quick` or one-letter accelerators, per
  `decisions:type-accelerators-claim-one-letter`) is left to the plan.
- **Unverified:**
  - whether `sase bead create -x` normalizes in the Rust core;
  - the exact JSON for lineage evidence before S3. Both should be checked in the v0
    spike.

---

## 8. Recommended solution

1. **Keep the idea; change the plumbing.** No new repo, no bug-mirror reuse, no `#sase`.
2. **Request:** `#agent` or `#agent/<recipe>` on a task, also writable by capture `%a`
   and the Task Card **Delegate** action. A Blocked task's request waits until it is
   unblocked.
3. **Bridge:** `bob agents sync` in bob-cli, run by an AXE routine on the launcher host.
   - It maps the task to a SASE project through the root walk and `project_name_aliases`.
   - It creates a non-agent-creatable `bob`-typed task bead and launches it with
     `sase bead work --yes-to-all` (v0), then the generic `launch: auto` policy (v1).
   - It consumes the request into a written-once **agent wire** and logs the pickup.
4. **Identity:** the worker's name is the bead ID (`bob-cli-k3`), shared by its epic
   agents, commit footers, and the bead page. One name everywhere.
5. **Status and evidence:** a Bob-owned **agent note** per bead, updated only on state
   transitions.
   - The plugin's **agent chip** shows queued, running, needs you, failed, or review from
     its frontmatter.
   - A **hand-back** line in the Work Log plus the note's evidence list (close note,
     commits, plan, report, artifacts, bead page) close the loop.
   - SASE upstreams a per-type close contract so the evidence is required, not hoped for.
6. **Human finish:** bead done means *review*. Bryan closes the task in the walk he
   already uses for exactly this.
7. **Upstream to SASE, all Bob-agnostic:**
   - auto-launch policy;
   - typed external refs;
   - evidence JSON;
   - close contract;
   - public launch feedback and per-type work macro;
   - an `--updated-since` query.

   Together these make "a bead that launches itself and hands back evidence" a SASE
   feature any source can use.
