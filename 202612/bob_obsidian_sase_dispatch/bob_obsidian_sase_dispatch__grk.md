# Dispatch Bob tasks to SASE agents

> **Research query:** Should Bryan create one or more new repos to integrate
> Obsidian/Bob tasks with SASE so tagged tasks auto-launch agents, show which
> agent picked up the work, and project evidence back onto the Bob task? Critique
> the sketch, lead the design, call out justified requirement changes, and end
> with a recommended solution.

Researcher: `research.9d.grk` (independent swarm member). Peer swarm reports were
not read.

Query time: 2026-12-15.

Trees checked: bob-cli `2f5437d2` (installed `bob 0.9.0+24.g2f5437d`), bob-plugins
`22e43ec8`, sase `936e015faa`, sase-github `cad13bc`, live vault `~/bob`.

## Bottom line

**Build the bridge. Do not create `bobs-org/bob-sase`.** The itch is already in
the vault as an In Progress row on `bob.md`:

```text
- [/] #task Implement v1 bob-sase integration! ^bob-sase
```

The same week has `^weekly-task-bead-epics` ("Create weekly task to run task bead
epics!") and a queued agent-report titled *%auto on Dec 7: the safety half
shipped, the "more powerful" half never started*
(`ref/chat/auto_directive_status`). Bryan is already the human scheduler between
two systems he lives in. A `#sase` tag should be that scheduler.

**Recommended shape:** one SASE plugin `sase-org/sase-bob`, one generic
auto-launch field in sase-core, a `bob sase` noun group in bob-cli, and
display-only marks in bob-plugins. Reuse the GitHub-mirror *ideas*
(`external_ref`, an agent-uncreatable type, an AXE chop, attributed notes). Do
not reuse the GitHub-mirror *code path*. `IssueWire.number` is an `int`; Bob
block IDs are strings such as `^bob-sase`; mirrored GitHub beads are created
`small`+`open` so they never auto-launch.

`#sase` is consent, not a Bob type and not a `%` directive. Small tagged tasks
auto-launch. Large ones wait on `TaskTriage`. The worker's name is the bead id.
bob is the only vault writer. Completing the Obsidian checkbox stays Bryan's
`Ctrl+Enter` after he sees the evidence.

## Question

The sketch to evaluate:

1. Certain Bob tasks (a `#sase` tag is the working example) mint a SASE task
   bead, possibly through today's GitHub issue-mirroring infrastructure.
2. That bead auto-launches a SASE agent. The auto-launch primitive should also
   work for non-Bob beads.
3. Looking at the Bob task, it is immediately obvious which agent took the work.
4. The agent stores evidence on the bead, and that evidence renders or links
   back onto the Obsidian task.
5. Lead the design: intuitive, reliable, beautiful. Be ambitious where extra
   surface would actually get used. Say what not to build.

## Method

1. Read SASE reference memory (`sase_beads`, `sase_artifacts`, `cli_rules`,
   `docs`) and the decisions roster, then the strands that govern tagged holds,
   anatomy, sticky lanes, thin-client capture, the daily release train, and
   managed child lines.
2. Read SASE sources for `TaskTriage`, `%auto`, `sase bead work`,
   `external_issue_mirror`, `IssueWire`, `normalize_external_ref`, the
   `sase_task_types` plugin hook, and the `work_task` prompt.
3. Read sase-github's agent-uncreatable `github` type and plugin entry points.
4. Read bob-cli contracts for capture jobs, command chips, task types, tag
   marks, and CLI noun groups.
5. Read live vault tasks with `bob query` and the WIP-vs-waiting research
   already on this sidecar (`research:202612/wip_vs_waiting/wip_vs_waiting.md`).
6. Peer swarm reports were not opened.

Governing decisions cited below: `decisions:gmail-reply-wait-is-a-tagged-hold`,
`decisions:task-block-anatomy`, `decisions:task-deps-are-depends-on-links`,
`decisions:task-lanes-are-sticky`, `decisions:today-is-read-from-the-ledger`,
`decisions:mac-capture-is-a-thin-client`,
`decisions:bob-cli-releases-ride-a-daily-train`,
`decisions:unblocked-tasks-are-offered`,
`decisions:task-log-entries-are-stamped-at-write`.

## Verdict

This is a good idea. I would take it, with the adjustments in the next section.

The cost of the status quo is a human in the loop on work that is already
small enough to be a tagged checkbox. `sase bead work <id>` is the launch;
`TaskTriage` is the gate; Launch is an unattributed proc of
`sase bead work --yes-to-all`
(`docs/reference/work-units/bead-work.md`). `%auto` auto-resolves *plan* and
*epic* gates. Questions always wait. Task beads still wait
(`docs/reference/macros/directive-launch.md`). That is the missing half, and it
is the half this feature should fill — **type-scoped**, not as a global
"every ready bead launches."

The sketch's failure mode is treating Bob tasks as GitHub issues and treating
auto-launch as a Bob-only hack. The durable primitive is a task-type field in
sase-core. Bob is one client of it. A later GitHub label, or a Telegram-origin
type, can opt into the same field without a second launch pipeline.

## Requirement adjustments

Each of these changes the sketch. All of them are load-bearing.

### 1. Do not create `bobs-org/bob-sase`

**Adjustment.** One new GitHub repo, `sase-org/sase-bob`, in the same family as
`sase-github` and `sase-telegram` (`INSTALL.md`, sase-github `README.md`). No
Bob-org plugin repo. No second repo for "the CLI half."

`sase plugin install bob` is how a SASE type and an AXE chop enter a managed
install. A `bobs-org` repo would sit on the wrong install surface and invite a
split brain between Bob's vault writers and SASE's bead store.

bob-cli still owns vault bytes. bob-plugins still own display. sase-core still
owns launch. The new repo owns the `bob` task type and the chop that *calls*
`bob sase list --json`.

### 2. Reuse the GitHub mirror's ideas, not its listing seam

**Adjustment.** Do not feed Bob tasks through `vcs_list_issues` /
`external_issue_mirror` as it exists today.

`IssueWire.number` is an `int`
(`src/sase/vcs_provider/_types.py`). Bob identities are strings
(`^bob-sase`). `normalize_external_ref` already accepts issue ids matching
`[A-Za-z0-9_.-]+` (`src/sase/bug_links.py`) — the bead side can store
`bug:bob-cli#bob.bob-sase`. The listing side cannot, because the provider wire
is numeric.

Mirrored GitHub beads are created explicitly `small` and `open`, never `ready`,
so a first-pass backlog never floods `TaskTriage`
(`docs/reference/work-units/bead-mirroring.md`,
`docs/reference/automation/scheduler-default-routines.md`
`#external_mirror-15-minute-interval`). That is the opposite of `#sase`. The
tag *is* consent. A Bob-origin bead should be born `ready` (and, if small,
auto-launched). Born-`open` GitHub beads would sit until a +1 and would never
auto-launch.

Reuse: `external_ref` as the idempotency key, an agent-uncreatable catalog
type, an AXE chop with a creation cap and attributed notes, close/reopen
mirroring of *status* (not of the Obsidian checkbox).

### 3. `#sase` is a dispatch tag, not a Bob type and not `%sase`

**Adjustment.** Keep Bob types as ALL-CAPS work kinds (`BUILD`, `FIX`, `READ`,
`docs/task-types.md`). `#sase` is consent, in the same family as
`#awaiting_reply` (`decisions:gmail-reply-wait-is-a-tagged-hold`).

A `%sase` directive collides with the `%` capture grammar (`%s` is already
schedule). A `[sase::]` field would be a second copy of bead state written onto
the task line, the pattern `decisions:today-is-read-from-the-ledger` retired
for `#today` / `#now`. Derived status belongs on a managed child line, the
same move `decisions:task-deps-are-depends-on-links` made for prerequisites.

`bob query --tasks '#sase'` today is a substring match: it returns every task
whose text contains `sase`, including `^bob-sase`, not a real tag. There is no
`#sase` tag in the vault yet. That is the right empty state.

### 4. Auto-launch is a sase-core type field, not a Bob special case

**Adjustment.** The sketch asked for a generic trigger. The generic trigger is
an optional `auto_launch` object on a `sase_task_types` spec, evaluated when a
bead becomes `ready`:

- the type opted in
- the bead was filed by a person (or by a trusted chop on a person's tag)
- stored size is at most `medium` (v1 Bob path: always `small`)
- `max_running_agents` still applies (default 10,
  `docs/reference/config/agents.md`)

Types that omit the field keep today's `TaskTriage` gate. The `github` type
stays opted out. Feature beads already use `triage.min_plus_ones: 0` so they
gate immediately — they still wait for a person. Auto-launch is a further,
explicit step.

Do not implement the unfinished "more powerful half" of `%auto` as "every
ready task bead launches." That would auto-start agent-filed bugs.

### 5. Command chips can run only `bob`, so the vault surface is `bob sase`

**Adjustment.** A command chip payload is one or more `bob …` steps. Unknown
commands, shell, and a leading `sase` are refused
(`docs/reference/plugins/bob-chips.md`, glossary Command Chip). Running a chip
never completes the task.

Therefore `run[Show]: sase bead read …` cannot exist. The Obsidian control
surface has to be:

```text
run[Show]: bob sase show bob-cli-ab
copy[agent]: bob-cli-ab
run[Stop]: bob sase stop bob-cli-ab
```

`bob sase` is a new Integrations noun group. `bob task <verb>` stays reserved
for vault-wide task-line rewrites (`cli_rules.md`). A bare `bob sase` may
default to flag-only `list`.

### 6. Park as In Progress `[/]`. Do not Block. Do not auto-complete

**Adjustment.** A dispatched task is started work waiting off Today's
Pomodoros: Parked `[/]`, with a Work Log line naming the agent. That is the
read-time WIP/Parked split already recommended by
`research:202612/wip_vs_waiting/wip_vs_waiting.md`, whose tooltip example is
literally `Parked · athena agent`. Bryan cancelled a stored Submitted /
Waiting checkbox; `decisions:task-lanes-are-sticky` keeps `[/]` as the started
lane; `decisions:gmail-reply-wait-is-a-tagged-hold` already rejected a `[w]`
waiting box.

Do not put dispatched tasks under today's open Pomodoros (that would make them
Today / WIP and steal plan slots). Do not derive Blocked. Do not tick the
Obsidian box when the bead closes. Completing a Bob task is a managed Done
with successor offers (`decisions:unblocked-tasks-are-offered`). The agent
closes the *bead* with `sase bead close --note` (already in `bd/work_task`).
Bryan closes the *checkbox* after he reads the projected evidence.

### 7. bob is the only vault writer. Capture never calls SASE on the hot path

**Adjustment.** Agents, plugins, and Mac Capture do not edit notes.
`decisions:mac-capture-is-a-thin-client`: the Mac app renders what bob
returns. `decisions:task-block-anatomy`: a new managed row needs a registry
entry, shared vectors, and a mark *before* any writer emits it.

Capture of a `#sase` item writes the tag (and mints a block id if missing) and
queues a background job, the same way a bare URL queues a ref job without
touching the network (`docs/capture.md`: "Submit never touches the network and
returns at once"). The 15-minute `external_issue_mirror` cadence is the
*backstop* for tags added in Obsidian, not the primary launch path. Fifteen
minutes is too slow for "I tagged it, go."

### 8. v1 size is always `small`. `#sase` does not mean "any work"

**Adjustment.** The sketch said "simpler tasks." Honor that mechanically.
Every `#sase` bead is `small` and auto-launches. A `^prj` outcome, or a task
Bryan would have sized `large` / `xlarge`, stays a SASE plan / `sase bead
work` from the TUI. A later `#sase/m` (medium, still auto) and `#sase/l`
(large, `TaskTriage` only) can extend the tag. Do not infer size from word
count.

### 9. Project allowlist. Life notes do not launch coding agents

**Adjustment.** Map the task's home note to a SASE project (`bob.md` →
`bob-cli`, `sase.md` → `sase`, and so on) through an explicit allowlist.
Default the allowlist to coding projects (bob-cli, sase, bob-plugins,
bob-mac-capture, chezmoi, and other enabled *code* projects). `body`, `cash`,
`job`, and `love` stay out until Bryan opts them in. A `#sase` on
`put-clothes-away` must fail closed with a preview diagnostic, not spawn a
coder.

### 10. Do not kill a running agent when the tag is removed

**Adjustment.** Removing `#sase` stops *new* projection and new launches for
that block id. A live worker keeps running until Bryan clicks `run[Stop]` or
stops it in SASE. Auto-kill from a vault edit is an availability attack on
Bryan's own agents and races with `bob plugins sync` / git sync.

## Recommended architecture

Four layers, one job each.

![Where should each layer of the bridge live?](bob_obsidian_sase_dispatch__grk_assets/ownership.png)

**Figure 1.** SASE owns auto-launch and `sase bead work` (the worker name is
the bead id). `sase-org/sase-bob` registers the `bob` type and the chop.
`bob sase` is the only process that writes vault bytes. bob-plugins fold the
tag and render chips. Source:
`bob_obsidian_sase_dispatch__grk_assets/ownership.mmd`. Mermaid CLI 12.0.0
under the Highlights PDF config (SVG 497.225 × 742 px, fit 100%).

### Layer A — sase-core: `auto_launch` on a task type

Extend `TaskTypeSpecWire` (`docs/contribute/plugin-api.md`, schema in
`src/sase/config/sase.schema.json`) with an optional object, default off:

```yaml
auto_launch:
  max_size: medium   # xsmall | small | medium; large and xlarge always gate
  human_origin: true # skip beads whose creator is an agent
```

On the transition to `ready`, if the type opted in and the predicates hold,
skip `TaskTriage` and submit the same proc the gate's Launch branch already
submits: `sase bead work <id> --yes-to-all`. Record a silent `launched`
artifact link (`docs/reference/artifact-links.md`) so the Beads pane still
shows that something started. `triage.min_plus_ones: 0` is the companion so a
human-tagged bead does not wait for a +1; the `github` type already uses that
bar and still does *not* auto-launch, because it is born `open`.

This layer is independently useful. It is also the only layer that is not
gated by bob-cli's daily release train
(`decisions:bob-cli-releases-ride-a-daily-train`). Land it first.

### Layer B — `sase-org/sase-bob`: type + chop

Copy the sase-github pattern (`src/sase_github/task_types.py`,
`sase_task_types` entry point, `agent_creatable: false`, glyph + accent,
`triage.min_plus_ones: 0`). Spec:

```python
{
  "task_type": "bob",
  "label": "Bob",
  "summary": "An Obsidian task Bryan tagged #sase; agents never create this type.",
  "agent_creatable": False,
  "default_size": "small",
  "triage": {"min_plus_ones": 0},
  "auto_launch": {"max_size": "medium", "human_origin": True},
  "fields": [
    {"name": "note", "type": "string", "required": True},
    {"name": "block_id", "type": "string", "required": True},
  ],
}
```

The chop is a job-script package (`docs/contribute/plugin-api.md`, Job Script
Packages), *not* a `vcs_list_issues` provider. Each pass:

1. Runs `bob sase list --json` (tagged, open, allowlisted homes).
2. Diffs against beads on `external_ref = bug:<project>#<note>.<block-id>`.
3. Creates missing beads as `task(bob)`, `small`, `ready`, title and body from
   the Bob task (description, reqs, notes — not the whole note file).
4. On Bob-side completion, closes the bead if it is still open, with an
   attributed note. On bead-side close, does **not** tick the checkbox; it
   only updates projection input for layer C.
5. Caps creations per pass the way the GitHub chop does (25), so a bulk tag
   cannot fork-bomb `max_running_agents`.

Idempotency is the block id plus note stem. Bob block IDs are unique per
note, not vault-wide, so the issue id is `bob.bob-sase`, not `bob-sase`
alone. Dots are legal in `normalize_external_ref`.

### Layer C — bob-cli: `bob sase` and a managed child line

New Integrations group, membership rule: "commands that speak to SASE about
tagged Bob tasks."

| Command | Role |
| --- | --- |
| `bob sase list` | Read-only JSON/text of `#sase` tasks and their bead projection |
| `bob sase show <id>` | One task: agent, status, evidence refs, stop/show chips as text |
| `bob sase sync` | Vault writer: mint the managed line, Work Log stamp, chips |
| `bob sase dispatch <id>` | Capture/tick entry: create-or-reuse the bead, then `sync` |
| `bob sase stop <id>` | Explicit stop; wraps the SASE stop path. Never from tag removal |

`bob sase dispatch` is what the capture background job and `bob tick` call.
It is the analogue of `bob ref create` for URL jobs.

**Anatomy.** Add one closed role
(`decisions:task-block-anatomy`, `docs/task-anatomy.md`): a managed SASE
line, one per task, sitting in the managed-link zone next to Depends-On.
Suggested bytes, plugins-off:

```text
- [/] #task #sase Implement v1 bob-sase integration! ^bob-sase
  - 🤖 **SASE:** running `copy[bob-cli-ab]: bob-cli-ab` `run[Show]: bob sase show bob-cli-ab`
  - 🛠️ **WORK LOG**
    - *2026-12-15 14:02* — Dispatched to bob-cli-ab
```

After the worker closes:

```text
  - 🤖 **SASE:** done · bob-cli-ab `run[Show]: bob sase show bob-cli-ab` `copy[evidence]: research:202612/…`
  - 🛠️ **WORK LOG**
    - *2026-12-15 14:18* — Evidence: research:202612/… — closed with note "…"
    - *2026-12-15 14:02* — Dispatched to bob-cli-ab
```

Work Log entries stay newest-first and minute-stamped
(`decisions:task-log-entries-are-stamped-at-write`). The SASE line is
regenerated; the log is append-only. That split is how Gmail's wire (current
watch) sits beside REOPEN LOG (history).

`bob task tidy` must classify the SASE line. Until the registry entry exists,
do not emit the line — an unrecognized row becomes a note and gets a dot
(`decisions:task-block-anatomy`).

### Layer D — bob-plugins: fold the tag, paint the line

Display-only, same contract as `#task` → teal hash (`docs/task-tag-marks.md`):
bytes never change, cursor reveals source, plugins-off is plain Markdown.

- Exact `#sase` on a task line folds to a small spark glyph in a distinct ink
  (not the teal `#task` hash, not type ink, not lane ink). Hover:
  `#sase · dispatched to SASE`.
- The 🤖 emoji on the managed line hides at rest into a monochrome stroke
  mark, like Depends-On's chain.
- Chips already render. No new chip protocol. Status well (running / done /
  failed) is CSS on the managed line, driven by bob's classification, never
  by the plugin parsing bead ids itself.

Mac Capture grows only the preview span bob already returns
("will dispatch to SASE · project bob-cli · small"). No Swift grammar.

## End-to-end flow

![What happens after a Bob task is tagged #sase?](bob_obsidian_sase_dispatch__grk_assets/dispatch_pipeline.png)

**Figure 2.** The tag is consent. A background mirror mints a `bob`-typed
bead. Medium-or-smaller beads auto-launch; large beads wait on TaskTriage.
The worker's name is the bead id, and bob projects that worker's evidence
back onto the task. Source:
`bob_obsidian_sase_dispatch__grk_assets/dispatch_pipeline.mmd`. Mermaid CLI
12.0.0 (SVG 455.828 × 1026 px, fit 87.0%).

Happy path, timed the way Bryan actually captures:

1. Capture `Fix the chip hover copy #sase @bob` (or add `#sase` on an
   existing line). Preview names the SASE project and the word `small`.
   Submit writes the tag and queues `bob sase dispatch`. No SASE import on
   the capture thread.
2. The job (or, for an Obsidian-only edit, the next `bob tick` / AXE chop)
   creates `task(bob)` with `external_ref=bug:bob-cli#bob.<id>`, status
   `ready`, size `small`.
3. sase-core auto-launch fires `sase bead work <bead-id> --yes-to-all`.
   Deterministic worker name is the bead id
   (`docs/reference/work-units/bead-work.md` step 1: "Force-reuses the task
   ID as the deterministic agent name"). Assignee is that same id. Looking
   at the Bob task, the copy chip *is* the agent.
4. `bob sase sync` parks the checkbox `[/]` if it was `[ ]`, writes the SASE
   line, stamps the Work Log. The task stays off Today's Pomodoros, so the
   dash reads it as Parked, not WIP.
5. The worker runs `#bd/work_task`, which already requires
   `sase bead close <id> --note "<what you verified>"`
   (`src/sase/default_config.yml`). Tighten the Bob-origin prompt with one
   extra sentence: attach at least one artifact or bead ref (`sase artifact
   create` / `sase bead ref add`) before close. That is the evidence trigger.
6. Sync projects the close note and refs onto the SASE line. The checkbox
   stays `[/]`. Bryan reads Show, then `Ctrl+Enter`.
7. If he completes first, the chop closes the bead with an attributed
   "closed from Bob" note, the same direction GitHub uses when the upstream
   issue closes.

![When should a ready task bead launch without a person?](bob_obsidian_sase_dispatch__grk_assets/auto_launch.png)

**Figure 3.** Auto-launch is three predicates, not a global %auto. A type that
did not opt in, an agent-filed bead, or a large/xlarge bead still hits
TaskTriage. Source: `bob_obsidian_sase_dispatch__grk_assets/auto_launch.mmd`.
Mermaid CLI 12.0.0 (SVG 533.984 × 684 px, fit 100%).

## What the Bob task should look like

Beauty here is *quiet identity*, the same bar `docs/task-tag-marks.md` set for
`#task`. The line is still a task. The spark says "an agent has this." The
copy chip is the name you would type into `sase tui`. The run chip is the
only verb, because a click that ran `sase` directly is illegal.

Plugins on, Live Preview, a running small fix:

```text
- [/] ⌗ ✦ Fix the chip hover copy   copy[bob-cli-ab]  ▶ Show
      ── SASE  running · parked
```

Done, waiting on Bryan:

```text
- [/] ⌗ ✦ Fix the chip hover copy   copy[bob-cli-ab]  ▶ Show
      ── SASE  done · research:202612/chip_hover__a.md
```

Failed:

```text
- [/] ⌗ ✦ Fix the chip hover copy   copy[bob-cli-ab]  ▶ Show  ▶ Stop
      ── SASE  failed · see Show
```

The spark is `#sase`. The teal hash is `#task`. Type ink (FIX, BUILD) stays
in its slot when present. Lane ink stays on the checkbox. Three signals, no
new checkbox.

`copy[bob-cli-ab]` is how "which sase agent picked up the work" is
*immediately* clear: the worker name equals the bead id equals the chip
label. Do not invent a friendlier nickname. Nicknames drift; ids do not.

## Evidence contract

The sketch said "some kind of evidence." Make it one contract, enforced on
the bead, projected by bob:

1. **Close note (already required).** `work_task` will not close without
   `--note "<what you verified>"`. Project that sentence onto the Work Log.
2. **At least one durable ref.** A `research:`, `file:explicit:`, `plan:`,
   or stitch/PR url, attached with `sase bead ref add` or `sase artifact
   create`. Empty-ref closes are allowed only when the note itself *is* the
   evidence (a one-line config fix) and Show still renders the note.
3. **No transcript dump.** Chat logs stay in the agents sidecar. The Bob
   task gets the ref and the one-line note, not a paste.
4. **Show is the deep link.** `bob sase show` prints status, assignee,
   close note, refs, and the `sase bead read` excerpt. That is what the run
   chip opens (bob already has confirm/preview patterns for write commands;
   Show is read-only).

Projection is pull: `bob sase sync` / tick reads the bead and writes the
line. Agents never append to `~/bob`. That keeps git sync, tidy, and the
anatomy classifier on one writer.

## Capture, tick, and AXE

Three clocks, one idempotent `dispatch`:

| Clock | When | Why |
| --- | --- | --- |
| Capture background job | Immediate, after a successful `#sase` capture | Matches URL ref jobs; the point of the feature is *now* |
| `bob tick` | Existing freshness/reconcile cadence | Obsidian-only tag edits, missed jobs, projection refresh |
| AXE chop | 15-minute backstop, per allowlisted project | Survives a laptop lid; same isolation lane as `external_issue_mirror` |

Capture preview (dry-run) names the destination project, the size `small`,
and `would dispatch` / `already dispatched <bead-id>`. An allowlist miss is
an item error and rolls the batch back, same as an unresolvable `@route`.

Do not add a `bob capture` subcommand (`cli_rules.md`). `capture-*` stays
frozen siblings. The job lives next to `bob ref jobs`.

## What not to build

- **A new Bob checkbox, `[sase::]` field, or `%sase` directive.** Tag +
  managed line + Work Log are enough, and each rejected alternative has a
  named decision against it.
- **A Bob task type `SASE`.** Types are pomodoro kinds. `S` as an
  accelerator would steal a letter from a real type.
- **Agents writing the vault.** Including "just one child bullet."
- **Auto-completing the Obsidian task.** Successor offers, freshness, and
  reqs all assume a person at `Ctrl+Enter`.
- **Routing agents through Blocked or `#awaiting_reply`.** Those holds are
  for people and dates.
- **Linking dispatched tasks under today's Pomodoros.** They would consume
  `plan.max_links` and show as Today while a model is the one working.
- **Auto-launching agent-filed beads, GitHub-mirrored `open` beads, or
  every `ready` bug.** Type opt-in only.
- **Killing workers on tag removal.** Stop is a chip.
- **Inferring size, or dispatching `^prj` outcomes.**
- **Life-area auto-launch in v1.**
- **A `sase` command chip exception.** Keep the catalog closed; wrap in
  `bob sase`.
- **Full two-way sync of every Bob task into beads.** Only `#sase`.
- **Dumping agent transcripts into Notes drawers.**
- **A second grammar in Mac Capture or bob-plugins.**
- **Shipping this as a bob-cli-only feature that registers a SASE type by
  editing `sase/task_types.json` by hand.** The plugin hook exists so the
  type survives `sase memory init` and degrades honestly when the plugin is
  missing (`docs/contribute/plugin-api.md`).

## Ambition worth keeping

These extras pay rent. They are v1.5 / v2, not v1 blockers.

- **`#sase/m` and `#sase/l`.** Medium still auto-launches; large creates a
  `ready` bead and a TaskTriage gate, with a Launch chip on the SASE line
  (`run[Launch]: bob sase dispatch --launch …` wrapping `sase bead work`).
- **GitHub label opt-in.** Once `auto_launch` exists, a `sase-launch` label
  can flip a *filtered* GitHub issue to `ready` instead of `open`. That is
  the generic payoff of layer A, and it does not belong in v1 of the Bob
  tag.
- **Telegram close notices.** `sase-telegram` already exists as a sibling
  plugin. A close can notify. The Bob task remains the system of record for
  "am I done."
- **Show as a tiny card, not only a CLI dump.** `bob sase show --format
  markdown` that Command Mode already knows how to open. No new plugin
  surface.
- **Opt-in life projects**, one stem at a time, for tasks that are actually
  software ("fix the cash CSV exporter" on `cash.md`).
- **A `bob sase doctor`.** One page: tagged-without-bead, bead-without-tag,
  allowlist misses, projection drift. Same spirit as the Beads pane's
  drift badge.

## Phasing

Land in this order so each slice is usable alone, and so bob-cli's daily
train does not gate the SASE primitive.

1. **sase-core `auto_launch`.** No Bob code. Prove it with a fixture type in
   tests, then a manual `sase bead update --status ready` on a throwaway
   type. Independently closes the "generic trigger" half of the sketch.
2. **`bob sase list` / `show` (read-only).** Ships on the train. Lets Bryan
   see tagged tasks before any write path exists. Bare `bob sase` = `list`.
3. **`sase-org/sase-bob`.** Type + chop creating `ready` small beads.
   Combined with step 1, tagging in Obsidian and waiting one tick launches
   an agent, even before projection is pretty.
4. **`bob sase dispatch` / `sync`, anatomy role, Work Log stamp, capture
   job.** This is the vault write epic. It needs a decision record (new
   managed row; anatomy is closed) and shared vectors in bob-cli +
   bob-plugins.
5. **bob-plugins spark + line mark.** Display-only. Can trail the writer by
   a day; plugins-off is still readable Markdown.
6. **Mac preview span** for `#sase` (decodeIfPresent, additive JSON).
7. **Stop / Launch chips, `#sase/m`/`#sase/l`, doctor, GitHub label.**

v1 is steps 1–5. Step 1 is the only piece that should start this week if the
goal is "figure out generic auto-launch." Steps 2–5 are the Bob product.

The live `^bob-sase` task is the right first customer: dogfood the tag on
itself once list/show exist, then let it dispatch the remaining phases as
small tagged children rather than one large auto-launched blob.

## Risks

- **Runner saturation.** Mitigate with always-`small`, a creation cap, the
  existing `max_running_agents` budget, and the allowlist. A bulk `#sase`
  on twenty FIX rows should queue, not spawn twenty workers in one chop.
- **Wrong project.** Fail closed when the home note is not allowlisted or
  maps to more than one enabled SASE project. Preview the project in
  capture.
- **Anatomy regressions.** A new managed row without vectors gets tidied
  into Notes (this already happened to Gmail's wire: `bob-cli-rt`,
  `bob-cli-sn`). Do not emit the line until the registry entry lands.
- **Release lag.** bob-cli can trail sase-core by a day. That is why
  auto-launch ships first and `bob sase` second. Mark CLI/JSON breaks with
  `!` (`decisions:bob-cli-releases-ride-a-daily-train`).
- **Stale projection.** Treat the SASE line like Depends-On: bob is source
  of rendered truth, regenerated from the bead, hand edits re-adopted
  rather than honored as a second protocol.
- **People launching huge work with a tag.** v1's always-`small` rule is
  the guard. Document it on the spark's hover.

## Is a different approach better?

Three credible alternatives, and why they lose.

**A. Only a capture alias that runs `sase bead work` and pastes the id.**
Zero architecture, ships this afternoon, no plugin. It fails the "looking at
the Bob task, it is obvious which agent" requirement the moment the id is
not pasted, and it has no evidence projection, no idempotency, no Obsidian
edit path, and no generic auto-launch. It is a demo, not a system.

**B. Put the chop inside bob-cli and skip `sase-org/sase-bob`.** bob would
call `sase bead create -T task(bob)` and hope the type exists. When the
plugin is missing, create fails with a worse diagnostic than the catalog's
built-in "install package X" path, and `sase memory init` never snapshots
the type. The GitHub precedent is a plugin. Follow it.

**C. Global auto-launch of every `ready` task bead (the unfinished %auto
half).** That would launch agent-filed bugs and every +1'd flake. The
generic primitive the sketch asked for is *type-scoped* auto-launch, which
is strictly more powerful for Bob, GitHub labels, and Telegram, and strictly
safer than a global.

## Recommended solution

Ship a **tag-to-bead-to-agent-to-line** loop:

1. Bryan tags a small coding-project task `#sase` (capture or editor).
2. `bob sase dispatch` mints or reuses an agent-uncreatable `task(bob)` bead
   in the allowlisted SASE project, `external_ref` keyed by
   `note.block-id`, size `small`, status `ready`.
3. sase-core `auto_launch` on that type runs `sase bead work --yes-to-all`.
   The agent name is the bead id and is copied onto the task as a chip.
4. The task parks as `[/]` off Today, with a managed SASE line and a Work
   Log stamp. bob-plugins fold `#sase` to a spark.
5. The worker's close note plus at least one artifact/ref project back onto
   that line. Bryan reads Show and completes the checkbox himself.

Create **one** repo, `sase-org/sase-bob`. Add **one** sase-core field,
`auto_launch`. Add **one** bob noun group, `bob sase`. Add **one** anatomy
role. Do not create `bobs-org/bob-sase`. Do not reuse `vcs_list_issues`. Do
not invent a waiting checkbox. Do not let agents touch the vault.

Start with sase-core auto-launch this week; it is the generic gap, it is not
on the bob-cli train, and every later client — Bob tag, GitHub label,
Telegram — hangs off it.

## Sources

- sase: `docs/reference/work-units/bead-mirroring.md`, `bead-work.md`,
  `bead-triage.md`, `docs/reference/macros/directive-launch.md`,
  `docs/reference/automation/scheduler-default-routines.md`,
  `docs/contribute/plugin-api.md`, `docs/reference/artifact-links.md`,
  `docs/reference/config/agents.md`, `src/sase/vcs_provider/_types.py`,
  `src/sase/bug_links.py`, `src/sase/external_mirror/issues.py`,
  `src/sase/default_config.yml` (`bd/work_task`), `sase/task_types.json`
  (`github` type).
- sase-github: `README.md`, `src/sase_github/task_types.py`,
  `docs/architecture.md`.
- bob-cli: `docs/capture.md` (URL jobs), `docs/task-tag-marks.md`,
  `docs/task-anatomy.md`, `docs/task-types.md`,
  `docs/reference/plugins/bob-chips.md`, `sase/memory/cli_rules.md`.
- Decisions as cited in Method.
- Prior research: `research:202612/wip_vs_waiting/wip_vs_waiting.md`.
- Live vault, 2026-12-15: `bob.md#^bob-sase`,
  `sase.md#^weekly-task-bead-epics`,
  `sase.md#^ref-auto-directive-status` /
  `ref/chat/auto_directive_status`.
