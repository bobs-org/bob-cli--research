# Delegating Bob tasks to SASE agents: consolidated design recommendation

> **Research query:** Is it a good idea to create one or more new repos
> (`bobs-org/bob-sase`?) that integrate bob-cli's Obsidian tasks with SASE, so that
> certain tasks (a `#sase` tag?) create a task bead — perhaps via the existing bug
> mirroring infrastructure — that generically triggers a SASE agent to auto-launch,
> makes it immediately clear on the Bob task which agent picked up the work, and
> requires the agent to store evidence on the bead that is linked or rendered on the
> Obsidian task? Critique the plan, clearly call out any justified requirement
> adjustments, and end with a recommended solution that is ambitious where genuinely
> useful and intuitive, reliable, and beautiful.

![Infographic of the proposed Bob-to-SASE delegation design: a request, pickup, work, and hand-back flow; existing homes with no new repo in v1; bounds on the automation; and bead done meaning ready to review, never an automatic task check](bob_task_agent_delegation_infographic.png)

## Bottom line

**Build.** All five researchers independently reached the same verdict, and the vault
data makes the case overwhelming: 88.8% of transitions into `[/]` (158 of 178 over 16
days) are immediate off-Today parks, about 91% of October–December Work Log entries
record delegated agent work, and 63% of answers in the daily pending-tier walk are
`done` — the walk already *is* a manual agent-completion sweep
(`research:202612/wip_vs_waiting/wip_vs_waiting__final.md`). Today each delegation costs
a hand-typed prompt template, a Work Log line that loses the agent's identity
(`athena agent`, `apollo agent` — none of the 16 current `[/]` delegations names its
agent), TUI polling on the right host, and a morning evidence hunt. The request's own
tracking task is live in the vault as `bob.md#^bob-sase`.

The sketch's core instincts are right: beads are the correct durable vehicle (lifecycle,
idempotent launch, recovery, attachments, hosted bead pages, and — decisive for the
"which agent?" requirement — a deterministic worker **named by the bead ID**), and
generic auto-launch belongs in SASE, not in a Bob-only hack
([generic SASE features](#generic-sase-features-to-upstream)). Four parts of the sketch
need reshaping, [below](#requirement-adjustments-explicitly-called-out).

Commands, fields, tags, and UI marked **proposed** do not exist today.

### The recommended solution in one paragraph

Bryan writes **`#agent`** (or `#agent/<recipe>`) on a task — by hand, via capture
**`%a`**, or from a Task Card **Delegate** action ([the request](#requesting-an-agent)).
On one configured launcher host, a **proposed** `bob sase sync` reconciler (AXE routine,
~60s cadence, plus an immediate capture background job) finds open, unblocked, settled
`#agent` tasks, maps each to a SASE project by root walk + `project_name_aliases`,
creates-or-adopts an agent-uncreatable **`task(bob)`** bead keyed by an idempotent
`bob:<note-stem>.<block-id>` external ref, and launches it through the existing
`sase bead work` path (v0: `--yes-to-all`; v1: a generic type-scoped `auto_launch`
policy in sase core) ([dispatch](#dispatch-on-one-host)). In one guarded write, pickup
consumes the tag into a written-once **agent wire**
(`- [[agents/2026/bob-cli-k3|🤖 bob-cli-k3]]`), parks the task `[/]`, and stamps the
Work Log. The worker's name *is* the bead ID, so the wire chip, the SASE TUI, commit
footers, and the hosted bead page all share one identifier. A Bob-owned **agent note**
(`agents/<YYYY>/<bead-id>.md`) is the stored projection of the bead; its frontmatter
drives a quiet **agent chip** on the task row (queued / running / needs you / failed /
review) rendered from Obsidian's metadata cache with zero subprocesses, on every device
the vault syncs to ([identity and status](#identity-and-status-on-the-task)). The
worker must close the bead with a note saying what changed and how it was verified plus
at least one durable evidence ref; the sync projects that hand-back as one Work Log line
and an evidence list on the agent note ([evidence contract](#evidence-contract)). The
checkbox stays `[/]` until Bryan reviews the evidence and closes it himself
([completion](#completion)).

```mermaid
---
title: "Who writes what in the delegation loop?"
accTitle: "Delegation handoffs between Bryan, the vault, bob's reconciler, and SASE"
accDescr: "Bryan tags a task in the vault; bob's reconciler on one launcher host creates an idempotent bead, SASE auto-launches a worker named by the bead id and enforces evidence at close, bob projects status and evidence back into the vault, and Bryan alone closes the checkbox."
config:
  sequence:
    actorMargin: 28
    messageMargin: 28
    diagramMarginX: 8
---
sequenceDiagram
  autonumber
  actor Y as Bryan
  participant V as Vault
  participant B as bob sase sync
  participant S as SASE
  Y->>V: #35;agent on a task<br/>(hand, %a, Task Card)
  B->>V: read tagged,<br/>unblocked tasks
  B->>S: create task(bob),<br/>idempotent key
  B->>V: consume tag: wire,<br/>park [/], log
  S->>S: auto-launch,<br/>worker = bead id
  S->>S: close needs note<br/>+ evidence ref
  B->>S: read bead<br/>each pass
  B->>V: agent note +<br/>hand-back line
  Y->>V: review evidence,<br/>close checkbox
```

*Caption: bob's reconciler is the only writer on both sides of the bridge — SASE never
touches the vault, and bob-plugins only read the agent note the vault already syncs.
Only Bryan's gesture completes the task. (Rendered with Mermaid CLI 12.0.0 under the
Highlights PDF config: 793 × 854 px, fit 82.3%.)*

## Requirement adjustments explicitly called out

| # | Sketch said | Adjusted to | Why |
|---|---|---|---|
| A1 | New repo(s) `bobs-org/bob-sase` | **No new repo in v1.** Vault side in bob-cli (`bob sase` group); generic primitives in sase core; rendering in bob-plugins; the `bob` task type + AXE routine as config in chezmoi. Extract a `sase-bob` plugin package later **only if** a Bob-specific Python entry point (finalizer, macro, custom chop) becomes genuinely necessary | The swarm split 3–2 here; [resolution below](#resolving-the-a1-repo-split) |
| A2 | `#sase` tag | **`#agent`** (optional `#agent/<recipe>`), written by hand, by **proposed** capture `%a`, or by a Task Card **Delegate** action | 100 historical topical `#sase` tasks; capture grammar treats a free edge `#word` as a task type (`decisions:capture-sigils-say-where-what-how`); names the intent, not the tool |
| A3 | Reuse bug-mirroring infrastructure | **Reuse its ideas only**: external-ref idempotency, agent-uncreatable type, capped passes, attributed notes. Bob *pushes*; the mirror *pulls*, is GitHub-`int`-keyed, and creates never-launching `open` drafts | Unanimous across all five reports |
| A4 | Tag ⇒ immediate launch | Tag is consent, but dispatch waits for: task **unblocked** (Blocked requests wait — free scheduled/dependency-ordered delegation), a **settle window** for editor-typed tags, caps, a project allowlist, and human origin | A line of text in a git-synced file must not be an unbounded spawn trigger |
| A5 | Auto-launch, unqualified | **Type-scoped auto-launch in sase core with a trust boundary**: agents can never create or auto-launch `task(bob)` beads; bounded attempts (default 1); live/day/per-pass caps; single enabled launcher host; pause switch; dry-run | Prevents self-escalating agent cascades and multi-host double launches |
| A6 | "Store some kind of evidence" → rendered on the task | **Required close note + at least one durable evidence ref** (or an explicit no-evidence reason), enforced per task type at close; the task gets a one-line hand-back + links, the agent note gets the summary dossier; never transcripts | Soft prompt reminders decay; the task block must stay small |
| A7 | (implicit) bead done = task done | **Bead done = "ready to review."** Only Bryan's gesture completes the Obsidian task, in the walk he already uses | Preserves the human check behind the 63% done rate; `decisions:unblocked-tasks-are-offered` |
| A8 | (added) Make the trigger generic | Upstream five Bob-agnostic SASE features ([below](#generic-sase-features-to-upstream)) so *any* source — Bob, a GitHub label, a script — can mint a bead that auto-launches and must hand back evidence | Directly answers the "make this work generically" requirement |

### Resolving the A1 repo split

cdx and gem recommended one new `bobs-org/bob-sase` SASE-plugin repo; grk recommended
`sase-org/sase-bob`; cld and mus recommended none. The disagreement collapses once the
work is sorted by owner: **every vault byte must be written by bob-cli** (locks,
anatomy, journals, tidy — all five agree), **launch policy must live in sase core**
(all five agree), and **rendering must live in bob-plugins** (all five agree). What
remains for a new repo is only the `bob` task type declaration, the scheduler routine,
and glue — and cld verified that task types are declarable in SASE config
(`bead.task_types[]`, `docs/reference/config/automation.md`) and routines in scheduler
config, both of which chezmoi already distributes as the global SASE config source.
A new repo would add a third release train and a third contract surface to carry what
is, in v1, configuration. grk's strongest counterargument — plugin-registered types
survive `sase memory init` and degrade honestly — argues against *hand-editing
generated files*, not against first-class config. gem's finalizer argument is defused
by making the close contract a **generic** `TaskTypeSpec` feature
([S3 below](#generic-sase-features-to-upstream)) instead of a Bob-specific
`sase_finalizers` provider. **Decision: no new repo in v1; revisit a small `sase-bob`
plugin package the first time a Bob-specific Python entry point is truly needed.** The
extraction is cheap later; the premature repo is not.

## Recommended design

### Requesting an agent

- **`#agent`** on an open task is the request. `#agent/<recipe>` picks a non-default
  recipe. The tag is **consumed at pickup** into the wire, exactly as a Gmail link
  becomes the watch: the tag means "please," the wire means "taken."
- **Capture `%a`** (proposed) writes canonical `#agent` onto the new task, mirroring
  `%o` → `#off`. It **refuses when an agent signature resolves** via `agent.name_env`
  — agents cannot file delegation requests through capture. Mac Capture needs no new
  grammar; it renders the preview span bob returns
  (`decisions:mac-capture-is-a-thin-client`).
- **Task Card "Delegate"** stages project + recipe with remembered defaults and writes
  the same tag through a bob command (command chips may only run `bob`, never `sase` —
  verified by grk against the closed chip catalog).
- **Settle rule:** a tag that appears from an ordinary editor save dispatches only
  after the task block's content hash has been stable for ~90 s (Mac vault sync pushes
  every 15 s; without this, agents launch on half-typed tasks before the requirement
  bullets exist — gem's finding). Capture `%a` and the Delegate action skip the settle:
  a submitted draft and an explicit action are complete gestures.
- **Blocked requests wait.** A `#agent` task whose derived state is Blocked (open
  dependency, future date, blocked project) is skipped each pass with a visible
  "waits for …" chip, then dispatches when it unblocks. "Delegate this after X / on
  Friday" falls out of existing Bob semantics for free.
- **Removing the tag (or the wire)** stops new launches and projection; it never kills
  a running agent. Stop is an explicit action (`bob sase stop`, closing the bead as
  canceled). Tag removal as kill would race with git sync and plugin deploys.

### Recipes

Bob config (proposed), defaults mirroring Bryan's actual hand-typed template
(`#gh:<project> … #plan %m:@xlarge`, verified in the two most recent task-launch
`raw_prompt.md` files by cld):

```yaml
agents:
  enabled: true
  host: apollo                 # the single launcher host
  folder: agents
  caps: { live: 8, launches_per_day: 30, per_pass: 3 }
  default_recipe: plan
  recipes:
    plan:  { size: xlarge }            # adds #plan; pauses at PlanApproval
    quick: { size: small }             # the "simpler tasks" straight-work path
```

The `plan` default keeps a built-in human checkpoint (plan approval) on big work; the
`quick` recipe is the fire-and-forget path for genuinely small tasks. This deliberately
rejects a v1 "always small" cap (grk) because Bryan's dominant measured pattern is
xlarge-with-plan delegation; the plan gate, not a size cap, is the safety mechanism
there.

### Dispatch on one host

Dispatch runs as `bob sase sync` on one host.

New **Integrations** noun group **`bob sase`** (membership rule: commands that speak to
SASE about delegated Bob tasks): `list` (bare default, flag-only), `show`, `sync`,
`dispatch`, `stop`, `retry`, `detach`, `doctor`. Each pass:

1. `bob query` finds open `#agent*` tasks (one call); skip Blocked and unsettled ones.
2. Resolve the SASE project: nearest note up the root walk with `sase_project:`
   frontmatter, else a stem/`project_name_aliases` match against enabled SASE projects,
   checked against a **coding-project allowlist** in v1 (bob-cli, sase, bob-plugins,
   bob-mac-capture, chezmoi, dev/tailnet). No resolution ⇒ fail closed with a visible
   problem child (the `⚠️ GMAIL ROUTE:` precedent); life areas (`body`, `cash`, `job`,
   `love`, `nut`) stay out until explicitly opted in.
3. Journal intent to `.bob/agents/<host>.jsonl` (the Gmail/gcal single-writer journal
   discipline), then **adopt or create** the bead: search on
   `external_ref = bob:<note-stem>.<block-id>`; otherwise
   `sase bead create -T 'task(bob)' -z <recipe size> -x bob:… -f …` with title from the
   task line and description from the task block snapshot (never the whole note file).
4. One guarded vault write (capture-style preimage check; a failed check just retries
   next pass): consume the tag, park `[ ]`/`[*]` → `[/]`, insert the wire and the Work
   Log pickup line, create the agent note.
5. Launch: v0 `sase bead work <id> --yes-to-all --json` (idempotent; a crash between
   any two steps converges next pass); v1 the bead is born `ready` and sase core's
   `auto_launch` policy launches it.
6. Refresh pass: one batched `sase bead read`, one `sase agent list -j` filtered to the
   bead lineage (`<bead>`, `<bead>.*`); derive
   queued/running/needs_you/failed/review/canceled; rewrite the agent note **only when
   the state hash changes**; add Work Log lines only for milestones (picked up, first
   needs-you, failed, handed back).

Safety rails: per-pass/live/daily caps with overflow shown as "queued (cap)";
`agents.enabled: false` and a pause command as kill switches; `--dry-run` previews a
pass; `task(bob)` is `agent_creatable: false` so agents cannot mint requests bead-side
either; deterministic single-host ownership (no cross-host locks needed — the
`gmail.writer`/`gcal.writer` pin precedent); bob-typed beads go `open → in_progress`
and never sit in `ready` under the human triage pile (which currently holds ~424 ready
beads).

### Identity and status on the task

- **The worker's name is the bead ID** (`bob-cli-k3`), inherited by its epic children
  (`bob-cli-k3.1.2`), stamped into commit footers (`SASE_BEAD=`), and the stem of the
  hosted bead page. The wire chip label *is* the agent name — "which agent picked this
  up" is answered by construction, with no nickname layer to drift.
- **Agent note** `agents/<YYYY>/<bead-id>.md` (proposed): Bob-owned frontmatter
  (`task`, `bead`, `project`, `recipe`, `host`, `model`, `state`, `state_since`,
  `evidence_count`, `bead_url`) plus a Bob-owned marked region (summary callout,
  timeline, evidence links) and a user-owned `## Notes` section — the mail-note
  pattern. File-local updates never conflict with the task line, and the note syncs to
  the Mac and mobile where SASE's runtime is invisible.
- **Agent chip** (bob-plugins, display-only, mail-link-marks architecture: pure model,
  CM6 widget + Reading-view sweep, metadata-cache reads, toggle gate, no spawned
  processes; command-chip faces for state): `requested · waits for ^prep · queued ·
  running 12m · needs you · failed · ✓ review · 2 commits · canceled`. Elapsed time
  from `state_since` via the minute ticker — the vault is never rewritten for a clock.
  Monochrome stroke glyph, color never the only signal, static under reduced motion.
  Hover = native page preview of the agent note; click opens it; ⌘-click opens the
  bead page.
- **Anatomy first.** The agent wire needs a registry entry, shared vectors, and a mark
  *before* any writer emits it (`decisions:task-block-anatomy`); generalize the wire
  classifier (`wire_folders: ["mail", "agents"]`-style setting) rather than adding a
  second Gmail-shaped special case. Plugins-off must read as plain, self-explanatory
  Markdown.
- **Lanes and ledger stay untouched.** `[/]` + chip carry delegation state; no new
  checkbox, no stored waiting status, no manufactured Pomodoros, no Today linkage
  (`decisions:task-lanes-are-sticky`, `decisions:today-is-read-from-the-ledger`).

### Evidence contract

- **At close (generic, per task type):** a close note stating *what changed and how it
  was verified*, plus at least one durable evidence ref — a commit/PR/stitch, an
  artifact (`sase artifact create -b`), a bead ref, or a report — or an explicit
  no-evidence reason for pure-answer tasks (the note then *is* the evidence). v0
  enforces via the `task(bob)` `body_template` prompt; v1 enforces structurally with a
  generic `close_policy` on the task type
  ([S3](#generic-sase-features-to-upstream)).
- **Auto-collected:** commits bearing the bead footer (including epic children), the
  plan and child epics, attached artifacts, research reports, and always the hosted
  bead page URL.
- **Rendered:** the agent note gets the summary callout plus up to ~6 evidence links;
  the task gets exactly one hand-back Work Log line
  (`🤖 bob-cli-k3 handed back: … · 2 commits · [[agents/2026/bob-cli-k3|evidence]]`).
  Never transcripts, never bead-note streams. Beauty is omission.
- **Privacy (gem's findings, adopted):** private attachments have no hosted URL on
  bead pages, so for private/personal projects the sync materializes small evidence
  files locally (size-capped, e.g. `img/agents/<bead-id>/`) so they render in Obsidian
  at all; and because bead stores can be public repos, task text is never mirrored
  into a public bead store for projects marked private-only, and vault transclusions /
  `[[mail/…]]` links are never resolved into bead descriptions. Fail closed with a
  visible "private content — inspect before mirroring" state.
- **Projection distinguishes** *result recorded*, *evidence available on this machine*,
  and *accepted* (cdx). A `refs` entry is not proof the bytes are reachable here; an
  uploading or remote-only attachment renders as such and retries delivery — never by
  re-running the agent.

[The result-review diagram](#figure-result-review) traces the proposed path from a
finished worker to acceptance: failed finalization withholds review, and delivery
retries reach available evidence without rerunning the agent.

<div id="figure-result-review">

```mermaid
---
title: "Proposed: when is work accepted?"
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 20
    wrappingWidth: 200
---
flowchart TD
  FINISHED["`**Worker finished**<br/>Acceptance still pending`"]
  WITHHELD["`**No review**<br/>Finalization failed`"]
  REVIEW["`**Ready to review**<br/>Checkbox stays [/]`"]
  REMOTE["`**Delivery pending**<br/>Uploading or remote-only`"]
  AVAILABLE["`**Evidence available**<br/>Reachable on this machine`"]
  ACCEPTED["`**Accepted**<br/>Bryan closes the task`"]
  FINISHED -.->|"finalization fails"| WITHHELD
  FINISHED -.->|"bead closes done"| REVIEW
  REVIEW -.->|"bytes not yet reachable"| REMOTE
  REVIEW -.->|"bytes reachable"| AVAILABLE
  REMOTE -.->|"retry delivery succeeds;<br/>never rerun worker"| AVAILABLE
  AVAILABLE -.->|"Bryan reviews and closes"| ACCEPTED
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class FINISHED,REVIEW focus
  class WITHHELD,REMOTE risk
  class AVAILABLE,ACCEPTED outcome
  class FINISHED,WITHHELD,REVIEW,REMOTE,AVAILABLE,ACCEPTED proposed
```

_A bead (SASE work item) can finish before evidence arrives; failed finalization blocks review, delivery retries preserve results, and Bryan alone accepts._

</div>

### Completion

Bead closed with `done` ⇒ task state **review**, checkbox stays `[/]`. Bryan closes in
the review walk; recommend the hand-back makes the task due in the pending walk that
day (lights the `s` attention mark) — this needs a small decision record against
`decisions:review-walk-is-tiered`. If Bryan completes or cancels the task first, the
sync closes an unclaimed bead with an attributed note; for a running agent it notes the
bead and flags the state instead of silently killing mid-commit work. Deleting the wire
tombstones it (never recreated); the agent is not killed.
[The withdrawal diagram](#figure-withdrawal) splits Bryan's two withdrawals: completing
or canceling closes an unclaimed bead but flags a running agent, while removing the tag
or wire never kills the worker.

<div id="figure-withdrawal">

```mermaid
---
title: "Proposed: what happens after withdrawal?"
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 20
    wrappingWidth: 180
---
flowchart TD
  CHANGE{{"`**What did Bryan change?**`"}}
  RUNNING{{"`**Worker running?**`"}}
  FLAG["`**Note + flag**<br/>Keep worker running`"]
  CLOSE["`**Close unclaimed bead**<br/>Add attributed note`"]
  DETACH["`**Detach request**<br/>Stop launches + projection;<br/>never kill worker`"]
  TOMBSTONE["`**Tombstone wire**<br/>Never recreate it`"]
  CHANGE -.->|"task completed<br/>or canceled"| RUNNING
  CHANGE -.->|"tag or wire<br/>removed"| DETACH
  RUNNING -.->|"Yes"| FLAG
  RUNNING -.->|"No: unclaimed"| CLOSE
  DETACH -.->|"if a wire was deleted"| TOMBSTONE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class CHANGE,RUNNING decision
  class FLAG,DETACH focus
  class CLOSE,TOMBSTONE outcome
  class CHANGE,RUNNING,FLAG,CLOSE,DETACH,TOMBSTONE proposed
```

_Completion closes only unclaimed SASE work items; request removal preserves running work, and a deleted wire (the task’s agent link) stays deleted._

</div>

## Generic SASE features to upstream

All of these are Bob-agnostic.

| # | Feature | Why generic |
|---|---|---|
| S1 | **Type-scoped auto-launch policy** — an `auto_launch` opt-in on a task-type spec (max size, `human_origin: true`), honored when a bead becomes `ready`, submitting the same `sase bead work` proc the triage gate's Launch branch submits; refused for agent-created beads; bounded attempts (default 1, then stranded + explicit retry); shared dependency predicate with `sase bead ready` (today triage/work skip it); per-project caps and a pause switch; enabled on one host | The direct answer to "how does creating/updating a bead trigger an agent, generically" — a future GitHub `agent:auto` label or script client reuses it; strictly safer than finishing `%auto` as "every ready bead launches" |
| S2 | **Namespaced external refs** — `<scheme>:<id>` beyond `bug:` (here `bob:`), keeping the unique index | Hard idempotency for any external source |
| S3 | **Per-type close contract** — `close.require_note`, `close.require_evidence`, with an explicit `--no-evidence "<reason>"` escape | Makes "agents must leave evidence" enforceable without trusting prompts, for every task type |
| S4 | **Evidence JSON** — `sase bead evidence <id> -f json` (commits, artifacts, plan/children, refs, page URL — the data the bead page renders) | Any consumer renders evidence without scraping pages |
| S5 | **Public launch feedback + per-type work macro/model defaults** (promote the hidden `--launch-feedback`) | Recipes and typed worker prompts without hacks |
| S6 | `sase bead list --updated-since` | Cheap polling for any mirror |
| S7 | `-P/--project` on `sase bead create` | Create in any enabled project without `cd`-ing into a checkout |

cdx's fuller typed dispatch-request API (idempotency receipts, generations, fencing
tokens) is the right long-term shape if this ever becomes multi-writer or multi-host,
but is deliberately deferred: one launcher host + external-ref dedupe + bead-work
idempotency covers the single-user case with far less machinery.

## What NOT to build

These are unanimous or near-unanimous.

- No auto-completing the Obsidian checkbox, ever.
- No new checkbox symbol, no `[sase::]`/`[agent::]` stored-state field, no `%`-grammar
  collision (`%s` is schedule).
- No reuse of the GitHub mirror code path; no tracker-provider abstraction in SASE with
  one consumer.
- No mirroring SASE's bead backlog into the vault (the bridge is one-way for requests),
  and no full two-way prose sync.
- No agents writing the vault — not even "one child bullet." bob is the only writer;
  plugins are display-only; Mac Capture grows no grammar.
- No live state on the task line, no per-row subprocess spawning, no vault rewrites per
  heartbeat.
- No auto-launch of agent-filed beads, mirrored GitHub `open` beads, or every `ready`
  bug; type opt-in only.
- No killing workers on tag removal; no routing delegation through Blocked or
  `#awaiting_reply` (those holds belong to people and dates).
- No inferring eligibility from type/priority/freshness/word count; no autonomous
  backlog selection, ML "simplicity" estimates, cross-host active/active dispatch, or
  auto-execution of tasks imported from email/web.
- No new repo until a Bob-specific Python entry point forces one.

## Phasing

Each slice is shippable alone.

0. **Decision records first** (`sase_memory_write` flow): agent requests are consumed
   into wires; agent notes are stored projections; bead-done-is-review-not-done; tasks
   map to SASE projects by root walk; auto-launch is type-scoped and trust-bounded.
1. **sase core (not gated by bob's daily train — start here):** S1 auto-launch policy,
   S2 `bob:` external refs, S3 close contract
   ([generic SASE features](#generic-sase-features-to-upstream)); prove with a fixture
   type. Independently valuable for non-Bob sources.
2. **bob-cli read-only:** `bob task show <locator> -f json|markdown` (a gap today —
   useful to every agent immediately), `bob sase list|show`.
3. **Config in chezmoi:** the `task(bob)` type (label, glyph, `agent_creatable: false`,
   `body_template` telling workers to read the live task via `bob task show`, never
   edit the task block, and close with note + evidence) and the AXE routine.
4. **bob-cli write path (the vault-write epic):** `bob sase sync|dispatch|stop|retry|
   detach|doctor`, `agents:` config + journal + agent notes, wire registry entry +
   shared vectors, capture `%a`, caps/kill switches/dry-run. Acceptance: tag-to-pickup
   visible on the Mac within ~2 minutes; crash injected after `bead create` converges
   without a duplicate; a Blocked request waits then launches; caps hold under a
   20-task bulk tag; plugins-off Markdown reads correctly.
5. **bob-plugins:** agent chip, wire glyph, Task Card Agent section (Delegate / Retry /
   Stop / Open evidence / Open bead page via `bob` commands only).
6. **v2 (ambition that pays rent):** evidence JSON (S4) rendering; close-contract
   enforcement surfaced in the UI; hand-back surfacing in the review walk and a status
   bar (`🤖 2 running · 1 needs you · 3 to review`); in-Obsidian gate answers and
   sub-second badges via the existing Tailscale `sase_gateway` SSE API; **Follow up…**
   filing a chained bead with prior context; `[?]`→`sase bead dep` chaining so a
   dependent tagged task launches the moment its blocker's evidence lands; research
   reports promoted into `bob ref`; Mac Capture preview span; per-recipe hosts;
   life-area projects opted in one at a time with the private-store requirement.

Adversarial tests that matter most (from cdx, trimmed to the single-host design):
replay one request many times ⇒ one bead, one live worker; crash at every
journal/create/write/launch boundary ⇒ convergence without duplicates; edit/move/
complete/untag the task while queued and while running ⇒ human text preserved, no
silent kill, no stale launch; worker finishes but host finalization fails ⇒ task never
shows review; evidence upload or vault writeback fails ⇒ retry delivery without
rerunning the agent; light/dark/reduced-motion/plugins-off/mobile rendering.

## Open questions with a recommended default for each

1. **Tag spelling** → `#agent`, with `#agent/<recipe>`. (`#sase` rejected: 100
   historical topical uses, grammar collision, names the tool.)
2. **New repo?** → None in v1. Extract a `sase-bob` plugin package only when a
   Bob-specific Python entry point is required
   ([the repo split](#resolving-the-a1-repo-split)).
3. **CLI noun** → `bob sase` (Integrations section, service-named like `gmail`/`gcal`).
   `bob agents` is the fallback if Bryan prefers intent naming in the CLI too.
4. **Launcher host** → one host; default **apollo** (the always-on rendezvous server).
   Per-recipe hosts deferred.
5. **Default recipe & caps** → `plan` (xlarge + plan gate) default, `quick` (small) as
   the fast path; caps live 8 / 30 per day / 3 per pass — Bryan should confirm spend
   comfort.
6. **Settle window** → 90 s content-hash stability for editor-added tags; none for
   capture `%a` or Task Card Delegate.
7. **Agent note home** → `agents/<YYYY>/<bead-id>.md` (intent-named, matches the tag;
   gem's `sase/` spelling works too if Bryan prefers tool-named folders).
8. **External-ref key** → `bob:<note-stem>.<block-id>` (block IDs are note-unique);
   sync mints missing IDs and loudly skips ambiguous duplicates (truthful-or-neutral).
   cdx's vault-ID/delegation-UUID scheme deferred until a second vault or machine-
   generated requests exist.
9. **Hand-back walk behavior** → yes: a hand-back makes the task due in that day's
   pending walk and lights the `s` mark (write the decision record).
10. **v1 project allowlist** → coding projects only; life areas opt-in in v2 behind the
    private-bead-store check.
11. **Bryan completes while the bead is open** → unclaimed bead: close with attributed
    note; running: note + flag, never auto-kill.
12. **v0 launch path** → bob calls `sase bead work --yes-to-all` directly (works
    today); migrate dispatch authority to the S1 core policy in v1.
13. **Verify in the first spike** (flagged unverified by cld): `sase bead create -x`
    scheme handling in the Rust core; the exact lineage/evidence JSON available before
    S4; whether `bead.task_types[]` config fully covers the type registration (if not,
    that is the trigger for the plugin package, per Q2); and that a child epic's land
    agent reliably closes its parent *task* bead (observed once, undocumented — file
    the sase docs/test gap).

## Facts the lead verified to resolve swarm disagreements

1. **`#sase` is already taken.** A live Dataview query (`contains(tags, "#sase")`)
   returns exactly **100 tasks tagged `#sase`, all completed or cancelled, 0 open** —
   historical topical use meaning "about SASE", mostly in done archives. cld's
   collision claim is confirmed; grk's "there is no `#sase` tag in the vault yet" is
   wrong. **`#agent` returns 0 tasks** — it is free.
2. **`%a` is a free capture directive letter.** `docs/capture.md` uses
   `%c %f %l %n %o %p %s %t %z`; `%a` is unclaimed. The `%o` → `#off` precedent
   (`decisions:capture-percent-o-writes-off`) covers a directive that writes a canonical
   tag.
3. **`[?]` is the derived Blocked checkbox** (`docs/task-status-hooks.md:28`), never a
   candidate for "agent has a question" or any new stored waiting state.
4. **The wire classifier is Gmail-only today.**
   `src/native/task_children.rs` classifies a child wikilink as `Wire` only under
   `settings.gmail_folder` (`is_gmail_wire_bullet_in_folder`). Any new wire bullet
   emitted before a registry entry + shared vectors land will be tidied into Notes —
   this already bit the Gmail wire (`bob-cli-rt`, `bob-cli-sn`).
5. **`project_name_aliases` exists** (`docs/projects.md` §External Names), so note→SASE
   project routing needs no new per-task data for the common cases
   (`bob.md` → `bob-cli`, area hubs → area projects).
6. **CLI conventions support a `bob sase` Integrations group.** `bob --help` has an
   Integrations section whose members name the external service (`gmail`, `gcal`,
   `gkeep`); nouns need a stated membership rule; a bare group may default only to a
   flag-only read-only member (`sase/memory/cli_rules.md`). The intent-named tag +
   service-named command split has exact precedent: `#awaiting_reply` + `bob gmail`
   (`decisions:gmail-reply-wait-is-a-tagged-hold`).

Where all five reports agreed on SASE-side facts with file-level citations, this report
treats them as established without re-verification: `sase bead work <id> --yes-to-all`
is idempotent, recovers stale assignees, and force-reuses the bead ID as the worker
name; every launch today passes a human `TaskTriage` gate (no auto-launch path exists;
`%auto` covers only plan/epic/question gates); `external_ref` parses only the `bug:`
scheme (`src/sase/bug_links.py`); the GitHub issue mirror is one-way, `int`-keyed,
hardcodes the `github` type, and deliberately creates `open` (never `ready`) beads;
beads already carry notes, artifact refs, attachments, close-note requirements, and
hosted bead pages; private attachments get no hosted URL on bead pages; task types are
registrable via config/plugins with `agent_creatable: false`.

## Where the five reports stood

| Question | cdx | cld | grk | mus | gem | Consolidated |
|---|---|---|---|---|---|---|
| Build? | Yes | Yes | Yes | Yes | Yes | **Build** |
| New repo | `bobs-org/bob-sase` | No | `sase-org/sase-bob` | No | `bobs-org/bob-sase` | **No (v1)**; plugin later if entry points demand |
| Trigger | Explicit Delegate; tag = discovery | `#agent` + `%a` | Keep `#sase` | `#sase` + suffixes | `#sase` + settle + modal | **`#agent`** + `%a` + Delegate + settle |
| Mirror code reuse | Ideas only | Ideas only | Ideas only | Same pattern, new kind | Ideas only | **Ideas only** |
| Auto-launch home | Typed dispatch API, sase-core | v0 bob-driven, v1 core policy | `auto_launch` type field | Bead marker + job | `launch_policy` + type mode | **Type-scoped core policy (S1); v0 bob-driven** |
| Status to Obsidian | Managed row + result drawer | Agent note + wire + chip | Managed SASE line + chips | Managed row + Work Log | Companion note + wire + pills | **Agent note + wire + chip + Work Log milestones** |
| Bead done ⇒ task | Review | Review | Review | Review | Review | **Review; never auto-`[x]`** |

cdx is the reference for adversarial failure-mode tests and multi-writer rigor; cld for
vault evidence, the recipe/agent-note design, and the no-new-repo case; grk for
decision-grounding, chip-catalog constraints, and the type-scoped-launch framing; mus
for loop-safety (non-triggering writebacks, truthful-or-neutral identity) and gating
auto-launch on a quiet mirroring week; gem for the settle window, privacy/public-store
hazards, private-attachment materialization, and the gateway-powered v2.

## Inputs and sources

Lead researcher consolidation, 2026-12-15. Inputs: five independent swarm reports
(`bob_task_agent_delegation__cdx.md`, `__cld.md`, `__grk.md`, `__mus.md`, `__gem.md`,
all in this directory) plus the lead's own verification queries against the live vault,
the bob-cli checkout at `2f5437d2`, and the decisions roster.

- Swarm reports: the five `bob_task_agent_delegation__{cdx,cld,grk,mus,gem}.md` files
  beside this report (grk's figures in `bob_obsidian_sase_dispatch__grk_assets/`); each
  carries its own pinned file-level citations into bob-cli `2f5437d2`, bob-plugins
  `22e43ec8`, sase `936e015f`, sase-core `3fcd576d`, sase-github `cad13bc`, chezmoi
  `d31da75a`, and the live vault.
- Lead verification (2026-12-15): `bob query` tag counts (100 done `#sase`, 0 open, 0
  `#agent`); bob-cli `docs/task-status-hooks.md` (`[?]` derived Blocked),
  `src/native/task_children.rs` (Gmail-only wire classifier), `docs/projects.md`
  (`project_name_aliases`), `docs/capture.md` (free `%a`), `docs/records.md:1444`
  (`agent.name_env` genericism — narrower than a no-integration invariant);
  `sase/memory/cli_rules.md`; decisions roster via `sase memory read roster:decisions`.
- Governing decisions cited: `decisions:task-block-anatomy`,
  `decisions:task-lanes-are-sticky`, `decisions:task-status-is-derived`,
  `decisions:today-is-read-from-the-ledger`, `decisions:task-deps-are-depends-on-links`,
  `decisions:capture-sigils-say-where-what-how`,
  `decisions:capture-reserves-clock-tags`, `decisions:capture-percent-o-writes-off`,
  `decisions:mac-capture-is-a-thin-client`,
  `decisions:bob-cli-releases-ride-a-daily-train`,
  `decisions:unblocked-tasks-are-offered`,
  `decisions:gmail-reply-wait-is-a-tagged-hold`,
  `decisions:task-log-entries-are-stamped-at-write`, `decisions:review-walk-is-tiered`,
  `decisions:type-accelerators-claim-one-letter`,
  `decisions:decision-rules-are-read-at-planning-time`.
- Prior research: `research:202612/wip_vs_waiting/wip_vs_waiting__final.md`.
