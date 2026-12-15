---
title: "Integrating Bob Obsidian Tasks with SASE Auto-Launched Agents"
date: 2026-12-15
author: researcher-gem
status: proposal
tags:
  - research
  - bob-cli
  - bob-plugins
  - bob-sase
  - sase
  - beads
  - obsidian
---

# Integrating Bob Obsidian Tasks with SASE Auto-Launched Agents

## Executive Summary

**Verdict: Strongly worth building — with six deliberate adjustments to the initial sketch.**

Bryan's own vault data validates the problem overwhelmingly. Prior analysis of `~/bob` (`research:202612/wip_vs_waiting/wip_vs_waiting.md`) found that **88.8% of transitions into `[/]` (158 of 178 over 16 days)** park immediately off Today, **~91% of October–December Work Log entries** track delegated SASE runs (`"athena agent"`, `"apollo research"`, `"Waiting on bob-cli-o6 to finish!"`), and the daily WIP (`PENDING`) review walk is effectively a manual agent-completion sweep (430 answers since November 1, **63% closed as `done`**). Today, Bryan pays a recurring manual tax on every simple delegated task: writing the task in Obsidian, switching to a terminal or SASE TUI to create a bead or launch an agent, hand-typing `"Waiting on <agent>"` into a drawer or work log, polling ACE to see if it finished, hunting down the PR/report/screenshot, and returning to Obsidian to check off `[x]`.

Automating that loop through task beads is the right core architecture because **beads already own durable multi-machine state, agent claiming, lifecycle tracking, attachments, and Bead Pages**. Where the initial sketch needs course-correction is in *how* the two worlds meet:

1. **Do not reuse SASE's `external_issue_mirror` (`src/sase/external_mirror/issues.py`) directly.** It is hardcoded to one-way VCS issue polling (`provider.list_issues`, `task_type="github"`, `bug:<project>#<n>`, `status=open`, 15-minute cadence, no write-back). Instead, model the bridge after `sase-telegram` (bidirectional AXE job + plugin config) and `sase-github` (plugin-registered non-agent-creatable `sase_task_types` entry).
2. **Build exactly one new repo (`bobs-org/bob-sase`)**, not multiple. Put sync, the `bob` task type, macros, and the evidence finalizer in `bobs-org/bob-sase`; add small, *strictly generic* primitives to `sase` core and `bob-cli` core (preserving both repos' zero-coupling rule); and put the Obsidian UI in the existing `bobs-org/bob-plugins` monorepo so it deploys cleanly via `bob plugins sync`.
3. **Never let a bare `#sase` tag fire instantaneously on file save.** Mac `com.bbugyi.bob-vault-sync.plist` commits and pushes every 15 seconds (`bob-cli: docs/vault-git-sync.md:369`). Without a **90-second quiet settle window** for passive tag detection — paired with an explicit instant **Delegate to SASE** modal in Obsidian — agents will launch on half-typed tasks before requirements are written.
4. **Mirror Bob Gmail's companion-note + wire-bullet + `metadataCache` pattern**, not raw multi-line mutation inside task lists. Each mirrored bead gets an inert vault note `sase/<bead-id>.md` (plus `sase.base`), and the task gets **one stable wire child** `- [[sase/<id>|🤖 <agent>]]`. Intermediate status ticks mutate only `sase/<id>.md`, eliminating Git modify/modify merge conflicts on hot files like `bob.md`, while Obsidian renders live status pills, icons, and evidence counts instantaneously from `metadataCache` (even offline and on mobile).
5. **Enforce evidence hard at two layers, and pull private attachments locally.** Add generic `TaskTypeSpec.close_policy` in `sase` core plus a `bob-sase@evidence` `sase_finalizers` provider that blocks empty closes and triggers a recovery turn. Because SASE's GitHub Bead Pages deliberately never publish hosted URLs for private (`🔒`) attachments (`sase: src/sase/bead_pages/rendering_identity.py:132,207`) — and personal life-area projects (`+body`, `+cash`, `+love`, `+job`) must stay private — copying/rendering bead attachments into `sase/<bead-id>.md` and `img/sase/<bead-id>/` is essential for evidence to be viewable in Obsidian at all.
6. **Keep `[/]` sticky and never auto-check `[x]`.** When an agent closes a bead with verified evidence, flip the Obsidian badge to green `✓ ready to verify` while keeping the task `[/]`. Bryan verifies the rendered evidence (PR, screenshot, or report) and ticks `[x]` himself — turning the morning WIP walk into a fast, high-trust approval queue.

---

## 1. Critique of the Proposed Plan

### 1.1 What Is Spot-On

- **Beads as the durable handoff substrate:** Routing Obsidian tasks through SASE task beads instead of directly calling `sase run` gives you free multi-machine persistence (`<project>--beads` sidecars), claim locking, dependency graphs (`sase bead dep`), attachments, Bead Pages, ACE visibility, and full audit history.
- **Generic auto-launch in SASE core:** Making task-bead auto-launch a first-class, generic SASE capability (rather than a Bob-specific hack) unlocks value beyond Obsidian — scheduled maintenance beads, trusted external webhooks, or CLI-created `sase bead create --launch auto` one-shots all benefit from the same single-runner, dependency-aware launch loop.
- **Requiring structured evidence before completion:** Without an enforced evidence gate, auto-launched agents routinely close beads with vague notes ("Updated the config and verified") that force Bryan to dig through `git log` or chat transcripts anyway. Making proof mandatory — and rendering it directly onto the Bob task's companion view — is what makes "fire and forget for simple tasks" trustworthy.
- **Ambitious craft on Obsidian UX:** Bryan lives in Obsidian (`bob-ledger-tools`, `bob-mail`, `bob-chips`, Task Cards, `bob` walks) and SASE ACE every day. A half-baked raw markdown link dump would feel foreign beside Bob's quiet-pill typography and task anatomy; a native-feeling companion note + inline live marks will feel effortless.

### 1.2 Six Concrete Traps in the Current Codebases

Inspection of `bob-cli`, `bob-plugins`, and `sase` revealed six traps that would break a naive implementation:

1. **Bug mirroring (`external_issue_mirror`) is the wrong abstraction to extend directly.**
   In `sase`, `src/sase/external_mirror/issues.py:132` calls `provider.list_issues(workspace_dir, state="all", limit=0)` per project workspace (`for_each: projects`), `src/sase/external_mirror/_issue_apply.py:35,106` hardcodes `_MIRRORED_ISSUE_TASK_TYPE = "github"` and opens beads in `status=open` (never `ready`), `src/sase/bug_links.py:13–34` forces every `external_ref` into `bug:<project>#<issue-id>`, and the cadence is 15 minutes with **strictly one-way** ingestion (zero upstream write-back). Forcing Bob's single cross-project vault (`~/bob` routes into 10 SASE projects: `bob-cli`, `sase`, `body`, `cash`, `dev`, `job`, `love`, `nut`, `tailnet`, `yogi-interview`) plus bidirectional status/evidence write-back into `external_issue_mirror` would distort a clean VCS-issue mirror into an over-abstracted framework.
2. **Bare `#sase` collides with both Mac vault auto-sync and Bob Capture's strict tag grammar.**
   - **Auto-sync race:** On macOS, `bob-vault-sync` commits and pushes every 15 seconds (`bob-cli: docs/vault-git-sync.md:369`); on Linux, `bob_vault_sync_watch` pushes 15 seconds after inotify (`docs/vault-git-sync.md:353`). Typing `- [ ] Refactor parser #sase` and pausing 20 seconds to think through sub-bullets would sync the incomplete line and launch an agent with zero requirements.
   - **Capture refusal:** In `bob capture` and Bob Mac Capture, a free `#tag` at an item edge is rejected with `type_not_configured` unless configured as a task type (`bob-cli: docs/reference/capture-syntax.md:147,1610`; `decisions:capture-sigils-say-where-what-how`). Worse, `SASE` is already a `plan.inventory_labels` value, not a `#type`. Without a small generic passthrough-tag allowlist in `bob-cli`, typing `@bob Fix retry race #sase` in Bob Mac Capture will error out.
3. **`bob-cli`'s task anatomy classifier will relocate non-`mail/` wire bullets during `bob task tidy`.**
   `bob-cli: src/native/task_children.rs:102–194` classifies a child wikilink as `TaskChildKind::Wire` **only** when its target starts with `settings.gmail_folder` (`mail/`). Any `- [[sase/bob-cli-4a|...]]` bullet placed under a task that owns requirement bullets (`- **Reqs**`) will be misclassified as a loose note and scooped into `- **Notes**` on the next 15-minute `bob task tidy` pass (`docs/vault-git-sync.md:383`) — breaking the visual wire slot and fighting with the sync bridge.
4. **Public bead sidecars vs. private vault content is a silent data-leak hazard.**
   `~/bob` is a private personal vault containing Gmail wires (`mail/YYYY/*.md`), health/finance/relationship tasks (`body`, `cash`, `love`), and private notes. Meanwhile, SASE bead stores such as `bob-cli--beads` and `sase--beads` can live on **public** GitHub repositories, and `sase bead attach --help` explicitly warns: *"Filenames and note prose stay as public as the bead even when bytes stay private."* Mirroring a Bob task verbatim — or resolving transcluded vault notes into a bead description — without checking target bead-store visibility could leak private vault prose onto public GitHub.
5. **Private SASE attachments have no hosted URL on Bead Pages.**
   In `sase: src/sase/bead_pages/rendering_identity.py:132,207`, private attachments never receive a hosted URL and render only as an unlinked chip `🔒 name · mime · size (private attachment)`. If the Obsidian task merely links out to the Bead Page URL, Bryan will click into a dead end for every screenshot, PDF, or Markdown report attached privately on personal projects (`+body`, `+cash`, `+love`, `+job`). Local materialization into `~/bob/sase/<bead-id>.md` and `~/bob/img/sase/<bead-id>/` via `sase bead attachment path` solves this cleanly and makes evidence work offline and on Obsidian Mobile.
6. **Generic task-bead auto-launch is a privilege-escalation vector if agents can trigger it.**
   SASE deliberately separates task creation from execution via `TaskTriage` (`min_plus_ones`) and `LaunchApproval` so a rogue or mistaken agent cannot spawn an unbounded tree of self-authorizing worker agents. If `sase bead create --launch auto` were open to agent callers (or if `bob` task types were `agent_creatable: true`), any running agent could mint self-launching beads and bypass every launch gate. Auto-launch *must* enforce an explicit caller trust boundary.

---

## 2. Summary of Requirement Adjustments

Every adjustment below modifies or tightens an assumption in the original prompt, with the concrete justification:

| Prompt Assumption | Recommended Adjustment | Rationale |
|---|---|---|
| Possibly "one or more new repos (`bobs-org/bob-sase`?)" | **Exactly one new repo (`bobs-org/bob-sase`)**, plus small generic extensions in `sase` and `bob-cli`, and UI inside existing `bobs-org/bob-plugins`. | Avoids plugin-deployment drift (Obsidian already deploys via `bob plugins sync` from `bob-plugins`) and preserves zero coupling between `bob-cli` and `sase` cores (`bob-cli: docs/records.md:1444`). |
| "using existing bug mirroring infrastructure?" | **Do NOT extend `external_issue_mirror`.** Build a dedicated bidirectional bridge (`sase_job_bob_sync`) in `bobs-org/bob-sase`; generalize only `external_ref` namespacing (`bob:` alongside `bug:`) in `sase` core. | `external_issue_mirror` is 1-way, VCS-workspace-scoped, hardcoded to `github` + `status=open` + 15m interval. `sase-telegram` is the true bidirectional SASE pattern. |
| "tasks with a `#sase` tag?" | **Support `#sase` (with optional modifiers `#sase/xs`, `#sase/m`, `#sase/l`, `#sase/research`, `#sase/plan`, `#sase/triage`) PLUS an instant Obsidian Delegate modal.** Passive `#sase` waits for a **90-second quiet settle window**; the modal launches immediately. | Prevents 15s Mac `bob-vault-sync` from launching half-typed tasks, lets Bryan steer size/workflow cleanly, and keeps `#sase` ergonomic in plain Markdown and Bob Mac Capture (via generic `capture.passthrough_tags`). |
| Auto-launch any created/updated task bead | **Trust-bounded two-layer auto-launch** (`launch_policy: auto` or `TaskTypeSpec.triage.mode: auto_launch`), **blocked for agent callers**, gated on **all dependencies closed**, **single-host active runner**, **no crash-relaunch loops**, and `large`/`xlarge` routing to `#plan` (`PlanApproval`). | Prevents agent self-spawn cascades, eliminates multi-host double-launch races, fixes the existing blocker gap in `bead-triage.md`, and keeps high-blast-radius tasks under human plan review. |
| "a link / rendering of that evidence to be added to the corresponding Obsidian task" | **Companion note `sase/<bead-id>.md` + single stable wire bullet `- [[sase/<id>\|🤖 <agent>]]` + `metadataCache` inline marks.** Keep task `[/]` (never auto-close `[x]`). | Mirrors Bob Gmail's proven architecture (`mail/YYYY/*.md` + `bob-mail`/`bob-ledger-tools` marks), avoids Git merge conflicts on `bob.md`, renders private attachments offline/mobile, and preserves Bryan's human verification step (`decisions:task-lanes-are-sticky`). |
| "store some kind of evidence to that bead" | **Hard two-layer enforcement** (`TaskTypeSpec.close_policy` in `sase bead close` + `bob-sase@evidence` `sase_finalizers` provider) accepting **4 typed evidence classes** covering both code and non-code life-area projects. | Soft prompt instructions fail silently. Enforcing at `/sase_final` triggers SASE's native recovery turn automatically, and supporting Markdown reports/attachments makes `+body`/`+cash`/`+love`/`+job` first-class citizens. |

---

## 3. Repository & Ownership Architecture

Both `bob-cli` and `sase` enforce clean separation of concerns: `bob-cli` explicitly notes that *"bob itself has no SASE coupling"* (`bob-cli: docs/records.md:1444–1445`), and `sase` pushes external integrations into installable Python plugin packages (`sase-github`, `sase-telegram`, `sase-research-artifacts`, `sase-listen`) discovered via `importlib.metadata` entry points (`sase: docs/contribute/plugin-api.md`).

Creating **one** bridge repository — **`bobs-org/bob-sase`** — matches that architecture cleanly while keeping generic capabilities inside their rightful cores:

| Repository | Owns | Must NOT Own | Public Interface / Seam |
|---|---|---|---|
| **`bobs-org/bob-sase`** *(new Python SASE plugin)* | • `sase_job_bob_sync` bidirectional AXE sync loop<br>• `bob` task type (`sase_task_types`, `agent_creatable: false`)<br>• `bob-sase@evidence` finalizer (`sase_finalizers`)<br>• Prompt macro `#bob_task` (`sase_macros`)<br>• Default config (`sase_config`) & CLI (`sase_commands`: `sase bob ...`)<br>• Companion note renderer (`sase/<id>.md`, `sase.base`, local `img/sase/<id>/`)<br>• Privacy guard & project router | • Obsidian JS/CSS UI<br>• Direct raw edits to task lines in vault Markdown (must call `bob` CLI)<br>• Generic bead auto-launch scheduling | Standard SASE plugin entry points + subprocess calls to `bob` CLI & `sase` CLI/API |
| **`sase`** *(existing core — small generic additions)* | • Namespaced `external_ref` (`<scheme>:<id>`, preserving `bug:` and allowing `bob:`)<br>• `launch_policy: triage \| auto` on task beads + `TaskTypeSpec.triage.mode: gate \| auto_launch`<br>• `bead_auto_launch` AXE job + `bead_task_triage` dependency filter<br>• `TaskTypeSpec.close_policy` (`require_note`, `require_evidence`)<br>• `-P/--project` flag on `sase bead create` | • Any knowledge of Obsidian, `~/bob`, `#sase`, or `bob-cli` | Generic bead model, CLI flags, `sase_task_types`, `sase_finalizers`, `sase_gateway` |
| **`bob-cli`** *(existing core — small generic additions)* | • Configurable `task_anatomy.wire_folders` (default `["mail"]`; user adds `"sase"`) in `src/native/task_children.rs`<br>• Generic `bob task wire <target> --folder <dir> --note <path> --label <text>` (locked under `bob_sync.lock`, atomic write, auto-mints `^block-id` if missing)<br>• Generic `capture.passthrough_tags` allowlist (e.g. `["sase"]`, matching `decisions:capture-reserves-clock-tags`)<br>• JSON export helper `bob task query --tag <tag> --json` (exposing block-id, checkbox, text, reqs, notes, blockers, wire, root/parent chain, mtime) | • Any knowledge of SASE, beads, agents, or `bob-sase` | Generic `bob` CLI + `bob.toml` config |
| **`bobs-org/bob-plugins`** *(existing monorepo)* | • New `plugins/bob-sase/` plugin (Delegate modal, Task Card SASE actions, `⌘↵ SASE` jump, optional v2 `sase_gateway` SSE & `#fork`)<br>• Display-only `#sase` pill & `sase/` wire marks in `bob-ledger-tools` (mirroring `bob-mail` marks) | • Sync daemon, bead creation, git mutations, or shell-out polling | Reads `sase/<bead-id>.md` frontmatter from Obsidian `metadataCache` (zero subprocesses); deployed via `bob plugins sync` |

**Why not put `bob-sase` inside `bob-cli` or `sase`?**
- Putting SASE logic in `bob-cli` breaks `bob-cli`'s documented zero-SASE-coupling invariant and forces Rust releases (which ride a once-per-day release train; `decisions:bob-cli-releases-ride-a-daily-train`) for every SASE integration tweak.
- Putting Bob vault logic in `sase` core pollutes a general-purpose agent orchestrator with personal Obsidian conventions.
- Splitting Obsidian UI into a *second* new repo would break `bob plugins sync` and duplicate the shared `bob-ledger-tools` mark infrastructure already built for `bob-mail` (`bob-plugins: plugins/bob-mail/src/050-plugin.js`).

---

## 4. Generic Task-Bead Auto-Launch in SASE Core

Bryan explicitly asked for auto-launch to work *generically* — *"how to update/create a task bead that triggers an auto-launch of a sase agent."* Designing this cleanly in `sase` core pays dividends far beyond Bob.

### 4.1 Model & Policy: Do Not Add a New `Status`

SASE's task lifecycle (`open -> ready -> in_progress -> closed`, `sase: docs/reference/work-units/bead-triage.md:15`) already represents "ready to work" with `status = ready`. Adding a fifth status like `auto_ready` would ripple across ACE, `sase bead ready`, Bead Pages, and every SQL/JSONL filter.

Instead, add **two orthogonal, generic controls**:

1. **Per-bead `launch_policy: Literal["triage", "auto"] = "triage"`** (nullable/defaulted on `Issue` in `sase/src/sase/bead/model.py`):
   - Exposed on `sase bead create --launch {triage,auto}` and `sase bead update <id> --launch {triage,auto}`.
   - Automatically promotes `status` to `ready` when `--launch auto` is passed on create (or requires `--status ready` on update unless already `ready`).
   - Records `launch_requested_by` and `launch_attempts: int` (or derives launch attempts from bead notes/work history) so crash loops cannot spin forever.
2. **Per-task-type default in `TaskTypeSpec.triage`** (`sase/src/sase/task_types/_models.py`):
   ```yaml
   triage:
     mode: gate | auto_launch   # default: gate (existing behavior)
     min_plus_ones: 1           # existing field; 0 for auto_launch types
     allowed_auto_sizes: [xsmall, small, medium]  # larger sizes stay gated or inject #plan
   ```
   - Owners can override any task type's `triage.mode` in `sase.yml`, just as they can override `triage.min_plus_ones` today.
   - `bobs-org/bob-sase` registers the `bob` task type with `agent_creatable: false`, `triage: { mode: auto_launch, min_plus_ones: 0, allowed_auto_sizes: [xsmall, small, medium] }`.

### 4.2 Mandatory Trust Boundary (Anti-Self-Escalation)

Because SASE agents run with access to `sase bead create` and `sase bead update`, `--launch auto` **must check caller authority**:

- **Human CLI / trusted host daemon (`SASE_AGENT` unset, or trusted service token):** permitted to pass `--launch auto` and create `agent_creatable: false` task types.
- **Running agent (`SASE_AGENT` set):** `sase bead create --launch auto` and `sase bead update --launch auto` are **refused** with a clear error instructing the agent to either leave the bead in `triage` (for `TaskTriage`) or propose it through `/sase_gate` / `LaunchApproval`.
- Likewise, a `TaskTypeSpec` with `triage.mode: auto_launch` is validated at registry load time to require `agent_creatable: false` (unless an explicit unsafe opt-in `allow_agent_auto_launch: true` is configured by the user in `sase.yml`).

This guarantees that **only Bryan** (via Obsidian, CLI, or a trusted bridge he configured) can cause autonomous agent launches.

### 4.3 Fast Scheduler Loop, Dependency Filtering, and Multi-Machine Safety

Today, `bead_task_triage` runs on a 30-minute AXE lane (`sase: src/sase/default_config.yml`) and explicitly ignores open blockers (`sase: docs/reference/work-units/bead-triage.md:43–56`). Waiting up to 30 minutes after clicking "Delegate to SASE" in Obsidian would feel broken.

Add a dedicated, generic AXE job **`bead_auto_launch`** in `sase` core:

1. **Cadence & instant doorbell:** Runs on a lightweight 15–30s AXE lane (cheap local JSONL scan across enabled projects; no network calls unless launching) AND watches a local doorbell touch file (`~/.local/state/sase/auto_launch.wake`) that `sase bead create --launch auto`, `sase bead update --launch auto`, and `sase bead close` (when unblocking dependents!) touch immediately. Result: **sub-2-second launch latency** on the runner host without burning CPU polling.
2. **Eligibility predicate (all must hold):**
   - `issue.issue_type == "task"` and `issue.status == "ready"`.
   - `effective_launch_policy(issue) == "auto"` (either bead `launch_policy == "auto"` or its task type's `triage.mode == "auto_launch"` and bead hasn't explicitly downgraded to `triage`).
   - **All `issue.dependencies` are `closed`** (also fix `bead_task_triage` to share this exact `is_unblocked()` helper so blocked tasks aren't offered for premature triage either).
   - Not snoozed (`snooze_until` absent or passed).
   - No live running agent/proc for `issue.id`, and no prior failed/stranded auto-launch attempt (`launch_attempts < max_auto_attempts`, default **`1`** — fail once, mark `stranded`, require explicit retry rather than burning tokens in a crash loop).
   - `issue.size` is within `allowed_auto_sizes` (for `large` or `xlarge`, auto-launch either injects `#plan` so SASE pauses cleanly at `PlanApproval` before editing, or downgrades to `TaskTriage` depending on task-type policy).
3. **Single-host active runner + synchronous CAS claim:**
   - Bryan runs SASE across multiple machines (`athena`, `apollo`, Mac). To avoid two AXE daemons racing to spawn duplicate agents on the same bead, `bead.auto_launch.enabled` defaults to `false` in `default_config.yml` and is enabled on **one designated host** (e.g., `athena` or `apollo`) via its machine-specific SASE config overlay.
   - As defense-in-depth, `bead_auto_launch` delegates to SASE's existing `submit_task_launch_task` / `sase bead work <id> --yes-to-all`, which already performs a **synchronous preclaim (`status -> in_progress`, `assignee -> <agent>`, commit + git push)** before spawning the agent process. If a push conflict occurs because another machine claimed the bead first, the launch aborts cleanly before spending a single LLM token.
4. **Circuit breakers (in `sase.yml` under `bead.auto_launch`):**
   - `max_concurrent: 3` (total live auto-launched agents across projects)
   - `max_per_tick: 2` (prevents a sudden storm if Bryan tags 10 tasks at once)
   - `max_per_hour: 15` (runaway-loop protection)
   - `pause_file: ~/.local/state/sase/auto_launch.paused` (instant global kill switch exposed as `sase bead auto-launch pause|resume`)
5. **CLI ergonomics:** Add `-P/--project <name>` to `sase bead create` so both humans and `bob-sase` can create a bead in any enabled project (`bob-cli`, `body`, `cash`, `sase`, etc.) from any working directory without `cd`-ing into a checkout.

---

## 5. Triggering, Capture Compatibility, and Project Routing

### 5.1 Trigger Syntax: Passive `#sase` + Instant Delegate Modal

Tagging a task with `#sase` in Obsidian is natural, searchable via Dataview and `bob query`, and works everywhere Markdown is edited (desktop, mobile, Mac Capture). To make it both **safe** and **expressive**, layer three mechanisms:

1. **Tag grammar (simple default, optional power modifiers):**
   - `#sase` — default: `size: small`, auto-launch via `#bd/work_task` (or `#bob_task` wrapper).
   - `#sase/xs`, `#sase/s`, `#sase/m`, `#sase/l` — explicit bead size (`xsmall`, `small`, `medium`, `large`). For `#sase/l`, automatically appends `#plan` so SASE drafts an implementation plan and waits for Bryan's `PlanApproval` before editing!
   - `#sase/research` — routes to a research-oriented prompt preset (read-only analysis + Markdown report attachment; ideal for `+body`, `+cash`, `+love`, `+job`, or codebase investigation).
   - `#sase/plan` — explicitly requests `#plan` gate even on `small`/`medium` tasks.
   - `#sase/triage` — creates the bead in `launch_policy: triage` (appears in `TaskTriage` instead of auto-launching immediately; useful when capturing a delicate task on mobile).
2. **The 90-second quiet settle window (critical safety rail):**
   When `sase_job_bob_sync` sees a newly `#sase`-tagged task without a `sase/` wire child, it records `first_seen_at` and a content hash of the entire task block (headline + requirement bullets + drawer notes). It only creates the bead once **the task block's hash has remained unchanged for `settle_seconds` (default 90s)** *and* the file's mtime is at least 45s old.
   - Because Mac `bob-vault-sync` pushes every 15s, Bryan can type the task, add 4 requirement bullets, fix a typo, and move on — and 90 seconds later the agent launches with the complete specification.
   - During the 90s countdown, `bob-sase` does *not* dirty the task file (zero git noise); if Bryan removes `#sase` during those 90 seconds, nothing is ever created.
3. **Instant "Delegate to SASE" modal in Obsidian (`Alt+A` or Task Card button):**
   When Bryan is done writing a task and wants it launched *now* (no 90s wait), he triggers **Delegate to SASE** from the command palette, hotkey, or Task Card:
   - Shows a compact, pre-filled confirmation sheet:
     - **Project:** auto-resolved (e.g. `bob-cli` from `bob.md`, overridable from enabled SASE projects)
     - **Size:** `xs` / **`s`** / `m` / `l (+plan)`
     - **Mode:** `Work` / `Research` / `Plan first` / `Triage only`
     - **Privacy check:** green `Private store` or amber `Public store (bob-cli--beads) — 0 private links`
     - **Preview:** exact title + requirement bullets that will become the bead description
   - Confirming adds `#sase` (if absent), ensures a stable `^block-id`, and either sets an immediate-launch marker in `bob-sase` local state (if running locally / over Tailscale `sase_gateway`) or stamps a subtle `[sase::go]` / immediate signal so the sync daemon bypasses the settle window on its very next 10s tick.

### 5.2 Making `#sase` Work in Bob Capture & Mac Capture

Today, `bob capture` refuses unknown `#tags` at an item edge with `type_not_configured` (`bob-cli: docs/reference/capture-syntax.md:147,1610`). Rather than hardcoding `#sase` inside `bob-cli`, add a tiny generic setting to `bob.toml` (following the exact precedent of `decisions:capture-reserves-clock-tags`):

```toml
[capture]
passthrough_tags = ["sase"]   # also allows nested subtags like #sase/m, #sase/research
```

When a trailing `#tag` (or `#tag/...`) matches `capture.passthrough_tags`, `bob capture` leaves it verbatim on the captured task line instead of rejecting it as an unknown task type. Because Bob Mac Capture delegates capture grammar and preview to `bob-cli`'s JSON interface, `@bob Fix flaky retry test #sase` and `@cash Compare HYSA rates #sase/research` work identically from macOS menu-bar quick capture with **zero SASE coupling in `bob-cli` or `bob-mac-capture`**.

### 5.3 Hard Pre-Mirror Safety Filters

`sase_job_bob_sync` must **refuse or hold** tasks in these states:

| Task Condition | Behavior | Why |
|---|---|---|
| Checkbox is `[x]` or `[-]` | Ignore (never create bead) | Already completed or dropped. |
| Checkbox is `[?]` (blocked) | **Hold** (do not launch yet); see §8.2 for optional `sase bead dep` mirroring | Launching a blocked task wastes an agent turn. Pre-tagging a `[?]` task with `#sase` lets it auto-launch the moment the blocker clears! |
| Has `#prj`, `#gtd`, `#hide`, or is a `#gtd` review card | Ignore | Structural project/routine headers (`bob-cli: docs/task-anatomy.md`), not delegatable leaf work. |
| Lives in an inbox note (`mac_inbox.md`, `inbox.md`, etc.) without explicit project override | **Hold & flag** (`⚠ route inbox task first`) | Unrouted inbox captures have no project context and often contain raw half-thoughts. |
| Already has a `sase/<bead-id>` wire bullet | Sync state only (never double-create) | Idempotent 1:1 linkage via both wire bullet and `bob:<note-id>#<block-id>` `external_ref`. |

### 5.4 Deterministic Project Routing

Bryan's vault already mirrors his SASE project topology remarkably closely. Inspecting the live vault (`bob areas list`, `bob projects list`) against `sase project list --json` shows:

- Enabled SASE projects (10): `bob-cli`, `sase`, `body`, `cash`, `dev`, `job`, `love`, `nut`, `tailnet`, `yogi-interview`.
- Bob vault already encodes aliases and SASE mappings! `bob.md` declares `project_name_aliases: [bob-cli]`; `sase.md` has stem `sase` (with 30+ `sase_*` child projects via `parent:` / `[root::]`); `body.md`, `cash.md`, and `love.md` explicitly note *"Agent questions, research, and tasks for this area run in the `+<area>` SASE project"*.

Therefore, project resolution walks a clean **5-step hierarchy** (identical in spirit to Bob's existing `task_type` root walk):

1. **Explicit task override:** Inline `[sase-project::tailnet]` (or modal selection) wins.
2. **Frontmatter `sase_project:` up the note ancestry chain:** Check current note → `parent:` → `[root::]` → area note. (Allows sub-projects like `job_interview.md` to declare `sase_project: yogi-interview` once in frontmatter.)
3. **Exact match on note stem or `project_name_aliases` against enabled SASE projects** while walking up the ancestry chain. This immediately resolves `bob.md` & all `bob_*` projects → `bob-cli`, `sase.md` & all `sase_*` projects → `sase`, `body` → `body`, `cash` → `cash`, `dev` → `dev`, `job` → `job`, `love` → `love` with **zero per-file configuration**.
4. **Explicit mapping table** in `~/.config/bob-sase/config.yml` (e.g. `nutrition: nut`, `homelab: tailnet`).
5. **Fail closed (never guess a default project):** If unresolved (e.g., a note under `gtd` or `today` with no project link), create no bead and surface a quiet amber `⚠ needs project` chip on the task until Bryan assigns a project or moves the task.

---

## 6. Visibility, Lane Semantics, & Visual Craft in Obsidian

Bryan's goal — *"immediately clear from looking at the bob task which sase agent picked up the work"* and *"intuitive, reliable, and (last but not least) beautiful"* — has an extraordinarily strong precedent right inside his own vault: **Bob Gmail** (`bob-cli: docs/mail-link-marks.md`, `docs/gmail.md`; `bob-plugins: plugins/bob-mail/`).

### 6.1 Why the Companion-Note + Wire-Bullet Pattern Wins

Bob Gmail solves the exact same problem (surfacing live external thread state and attachments on a Bob task without bloating Markdown or causing Git sync conflicts):

1. **One companion note per bead:** `~/bob/sase/<bead-id>.md` (e.g. `~/bob/sase/bob-cli-4a.md`).
   - Holds rich, machine-maintained YAML frontmatter (`bead_id`, `sase_project`, `task_ref`, `bead_status`, `agent_name`, `agent_host`, `agent_model`, `agent_state`, `bead_url`, `agent_url`, `evidence_count`, `evidence_kind`, `evidence_headline`, `evidence_primary_url`, `updated`).
   - Holds a clean human-readable body: status callout, **Rendered Evidence** (summary, commit/PR links, embedded screenshots copied into `~/bob/img/sase/<bead-id>/`, inline or linked Markdown report), **Timeline**, and a preserved `## Notes` section Bryan can write in freely.
   - Paired with a `~/bob/sase.base` Obsidian Base (mirroring `mail.base`), giving Bryan a native filterable dashboard of all active, gated, ready-to-verify, and completed SASE tasks right inside Obsidian!
2. **One stable wire bullet on the task block:**
   When `bob-sase` creates the bead and again when the agent claims it (and optionally at terminal evidence), it updates **one** direct child line via `bob task wire` (locked under `bob_sync.lock`):
   ```markdown
   - [/] Fix flaky retry race in queue worker #sase ^t8k2m
     - [[sase/bob-cli-4a|🤖 apollo.bob-cli-4a]]
     - **Reqs**
       - Reproduce with 20 concurrent workers
       - Add regression test in `tests/test_queue.py`
   ```
   - **Why this eliminates Git conflicts:** The task's source file (`bob.md`, `sase.md`, `2026-12-15.md`) is touched at most **twice** in the entire lifecycle (1: initial wire + `[/]` park when picked up; 2: updating the wire alias once the agent name is known, e.g., `🤖 queued · bob-cli-4a` → `🤖 apollo.bob-cli-4a`, if not already claimed synchronously). All 15-second live progress changes (`running` → `waiting: PlanApproval` → `evidence ready` → `closed`) write **only** to the dedicated, low-contention file `sase/bob-cli-4a.md`!
   - **Why `bob-cli` needs one tiny generic upgrade:** Generalize `is_gmail_wire_bullet_in_folder` (`bob-cli: src/native/task_children.rs:140–194`) to iterate `settings.task_anatomy.wire_folders` (default `["mail"]`; Bryan adds `"sase"` in `bob.toml`). Then `bob task tidy` automatically preserves `- [[sase/...]]` right at the top of the task block above `- **Reqs**`, exactly like `- [[mail/...]]`, with zero SASE code in `bob-cli`.

### 6.2 Lane Semantics: Keep `[/]`, Never Auto-Check `[x]`

Following `decisions:task-lanes-are-sticky` and the `wip_vs_waiting` findings:

- **Do not invent a new checkbox symbol** (like `[a]` or `[>]`). Bob's five symbols (`[ ]`, `[/]`, `[?]`, `[x]`, `[-]`) are baked into walks, stats, decay, Dataview, and muscle memory.
- **On bead claim (`in_progress`):** `bob-sase` transitions `[ ]` → `[/]` (matching how Bryan manually parks delegated tasks today) and keeps the task in whatever file/lane it lives in (no unexpected line moves).
- **On bead close (`closed`, `resolution=done`, evidence verified):** **Keep the task `[/]`**! Never auto-mark `[x]`. Instead, `sase/<bead-id>.md` sets `agent_state: verified` and `evidence_headline: "PR #142 · 2 shots"`, flipping Obsidian's inline badge to a crisp emerald **`✓ ready`**. During his WIP walk (or whenever he glances at the project note), Bryan presses `⌘↵` to inspect the rendered evidence right inside Obsidian, and ticks `[x]` himself — closing the trust loop.
- **When Bryan manually ticks `[x]`:** `sase_job_bob_sync` marks `sase/<bead-id>.md` as `verified_by_user: true` (and if the bead is somehow still `open`/`ready`, cancels it gracefully rather than launching stale work).

### 6.3 Visual Design: Quiet-Pill Typography & Native Obsidian Craft

Obsidian's `bob-ledger-tools` and `bob-mail` have already established a refined visual language (`bob-cli: docs/mail-link-marks.md`, `docs/task-tag-marks.md`): monochrome 16×16 stroke icons, quiet tinted pills, hiding raw emoji prefixes at rest, and compact `⌘↵` open-hint chips. `bob-sase` should feel like it was designed by the same hand.

Because Obsidian's `app.metadataCache.getFileCache(companionFile).frontmatter` lives in memory, the display plugin reads `sase/<bead-id>.md`'s frontmatter in **microseconds with zero subprocesses**, working seamlessly on macOS, Linux, and Obsidian Mobile:

**How the task looks at each lifecycle stage (Live Preview & Reading View):**

```text
1. Settling (first 90s after typing #sase — quiet, cancellable)
   [ ] Fix flaky retry race in queue worker  [ ◌ settling · bob-cli ]

2. Queued / launching (bead created, waiting for claim)
   [ ] Fix flaky retry race in queue worker  [ ◌ queued · bob-cli-4a ]
       ↳ [bot-icon] bob-cli-4a                                  ⌘↵ SASE

3. Running (agent claimed on apollo; task auto-parked to [/])
   [/] Fix flaky retry race in queue worker  [ ◐ apollo · bob-cli-4a ]
       ↳ [bot-icon] apollo.bob-cli-4a · claude-opus             ⌘↵ SASE

4. Waiting on Bryan (PlanApproval or Question gate active!)
   [/] Fix flaky retry race in queue worker  [ ⏸ plan ready · bob-cli-4a ]
       ↳ [bot-icon] apollo.bob-cli-4a · PlanApproval            ⌘↵ SASE

5. Complete with verified evidence (ready for Bryan's [x] sign-off)
   [/] Fix flaky retry race in queue worker  [ ✓ PR #142 · 2📎 ]
       ↳ [bot-icon] apollo.bob-cli-4a · Fix retry race + tests  ⌘↵ SASE

6. Failed / stranded (never loops silently)
   [/] Fix flaky retry race in queue worker  [ ✕ stranded · Retry ]
       ↳ [bot-icon] apollo.bob-cli-4a · exit 1 (tests failed)   ⌘↵ SASE
```

**Typography & interaction polish:**
- **Raw `#sase` tag transformation:** In Live Preview (when cursor is outside the token) and Reading View, `#sase` (and `#sase/*`) renders as the single compact state pill on the task line itself — zero visual duplication between tag and status. Putting the cursor on `#sase` reveals the raw Markdown cleanly for editing.
- **Monochrome wire glyph:** Just as `bob-mail` hides `📧 ` at rest behind a monochrome envelope SVG (`bob-cli: docs/mail-link-marks.md`), `bob-sase` hides `🤖 ` behind a crisp 16×16 monochrome spark/agent stroke icon tinted subtly by state (muted slate = queued, cool blue = running, warm amber = waiting on human gate, emerald = evidence ready, crimson = stranded/error).
- **Zero-friction hover & click:**
  - Hovering the wire bullet triggers Obsidian's native **Page Preview** popover of `sase/bob-cli-4a.md` — so Bryan can glance at the evidence summary, PR link, and embedded screenshot **without even switching tabs**!
  - Pressing `⌘↵` on the task (or clicking the `⌘↵ SASE` hint chip) opens `sase/bob-cli-4a.md` in a split pane.
- **Task Card `SASE` section:** Inside Bob's existing Task Card sheet (`Ctrl+Shift+P` / click task), add a compact action row:
  - When unlinked: **`Delegate to SASE…`** (`s`)
  - When running / gated: **`Open Evidence Note`** · **`Open in ACE / Bead Page`** · **`Approve / View Gate`** *(v2 via `sase_gateway`)* · **`Cancel Bead`**
  - When evidence ready: **`Open Evidence`** · **`Request Follow-Up (#fork)…`** · **`Verify & Done [x]`**

**Companion note layout (`~/bob/sase/bob-cli-4a.md`):**

```markdown
---
bead_id: bob-cli-4a
sase_project: bob-cli
task_ref: "bob.md#^t8k2m"
bead_status: closed
resolution: done
agent_name: apollo.bob-cli-4a
agent_host: apollo
agent_model: claude-opus-4-6
agent_state: verified
bead_url: "https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-4a.md"
evidence_count: 2
evidence_kind: pr+attachment
evidence_headline: "PR #142 · 2📎"
updated: 2026-12-15T14:22:08-05:00
---

> [!success] Verified by `apollo.bob-cli-4a` · Ready for your `[x]`
> **Task:** [[bob#^t8k2m|Fix flaky retry race in queue worker]]
> **Links:** [PR #142](https://github.com/bobs-org/bob-cli/pull/142) · [Bead Page](https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-4a.md) · `sase chat show apollo.bob-cli-4a`

## Evidence

**Summary:** Eliminated the lock-order race in `queue::Worker::retry` by acquiring the backoff table before state transition; verified with 20-worker stress test (50/50 green).

- **Change:** `PR #142` (`abc1234`, checks passing)
- **Verification:** `just check` green (`tests/test_queue.py::test_concurrent_retry_20`)
- **Attachments:**
  ![[img/sase/bob-cli-4a/stress-test-summary.png|560]]

## Timeline
- `14:11` Mirrored from [[bob#^t8k2m]] (`size: small`, `auto`)
- `14:11` Claimed by `apollo.bob-cli-4a` (`claude-opus-4-6`)
- `14:22` Closed (`done`) with 2 verified evidence artifacts

## Notes
<!-- User-owned section: preserved verbatim across sync updates -->
```

Notice the `## Notes` boundary: `bob-sase` updates everything *above* `## Notes` idempotently while strictly preserving anything Bryan writes below `## Notes`.

---

## 7. Evidence Contract, Hard Enforcement, & Privacy Boundary

### 7.1 Four Verifiable Evidence Classes (Code *and* Life Areas)

Bryan uses SASE heavily across both **software repos** (`bob-cli`, `sase`, `dev`, `tailnet`) and **personal life areas** (`body`, `cash`, `love`, `job`, `nut`, `yogi-interview`). An evidence contract that only accepts Git commits or PRs would break half of Bryan's tasks!

A `bob` task bead satisfies the evidence requirement if it carries **at least one** machine-verifiable proof item before closing with `resolution=done`:

| Evidence Kind | How the Agent Records It | Best For | How `bob-sase` Renders It in Obsidian |
|---|---|---|---|
| **1. Code Change / Patch** | `sase stitch create` / linked `Patch` / `PR` URL or commit SHA recorded on the bead | `bob-cli`, `sase`, `dev`, `tailnet` bug fixes & features | Clickable PR/commit chip (`PR #142 · CI green`) + concise diff stat summary |
| **2. Bead Attachment** | `sase bead attach <id> [-K] <file>` (images, PDFs, HTML/CSV tables, Markdown reports) | Screenshots, UI before/afters, test logs, spreadsheets, research summaries | Copies bytes via `sase bead attachment path` into `~/bob/img/sase/<id>/` (images/PDFs embedded via `![[...]]`) or inlines short `.md` reports directly under `## Evidence`! |
| **3. Bead-Linked Explicit Artifact** | `sase artifact create -b -p <file> -l <label>` | Durable reports, generated charts, research docs (`research:` / `file:` refs) | Pulls snapshot into `sase/<id>.md` (with link to full artifact + optional 1-click `bob ref create` promotion for long reports) |
| **4. Structured `EVIDENCE:` Note** | `sase bead close <id> --note "EVIDENCE: <verifiable answer/URL/command output>"` *(allowed for `#sase/research` or answer-only tasks; disallowed for code-change tasks unless a commit/attachment is also present)* | Quick lookups, external appointments/lookups, config checks where no file changed | Renders the structured answer block directly inside the `## Evidence` section & hover preview |

### 7.2 Hard Two-Layer Enforcement (No Silent Hand-Waving)

Prompt reminders alone ("please remember to attach evidence") degrade over long agent turns. Enforce evidence structurally at **two layers**:

1. **Generic `TaskTypeSpec.close_policy` in `sase` core:**
   Extend `TaskTypeSpec` (`sase: src/sase/task_types/_models.py`) with an optional declarative close policy enforced inside `sase bead close` whenever `resolution == "done"` (`canceled` and `superseded` bypass it cleanly):
   ```yaml
   close_policy:
     require_note: true
     require_evidence: true   # passes if bead has >=1 patch/commit, attachment, artifact ref, or EVIDENCE: note
   ```
   If an agent calls `sase bead close bob-cli-4a` with no evidence, `sase bead close` exits nonzero with an actionable message listing the exact commands (`sase bead attach`, `sase artifact create -b`, or linked patch).
2. **`bob-sase@evidence` finalizer via `sase_finalizers` (`sase: src/sase/finalizers/providers.py:26`):**
   Even better: when an agent works a `bob` task bead and submits `bead_action: "close"` through `/sase_final`, `bobs-org/bob-sase`'s registered `sase_finalizers` provider inspects the bead + turn outputs *at finalization time*. If evidence is missing (or fails the code-vs-research rule), the finalizer rejects the close and triggers SASE's existing **automatic recovery turn**, telling the agent: *"This Bob task requires verifiable evidence (PR/commit, `sase bead attach`, or `sase artifact create -b`) before closing."* The agent attaches proof and finishes cleanly without Bryan ever seeing an empty close.

### 7.3 The End-to-End Lifecycle & Safety Gates

The figure below traces how a tagged Bob task moves through local pre-mirror gates, generic SASE auto-launch, mandatory evidence enforcement, and Obsidian companion rendering.

```mermaid
---
title: "How does a #sase task become verified evidence?"
accTitle: "End-to-end Bob task to SASE agent evidence lifecycle"
accDescr: "Flowchart from tagging a Bob task through local safety, routing, and privacy gates, generic SASE auto-launch, mandatory evidence verification, and vault rendering for manual sign-off."
config:
  layout: dagre
  flowchart:
    rankSpacing: 20
    nodeSpacing: 18
    wrappingWidth: 260
---
flowchart TD
  TAG["`**Obsidian Task**<br/>#sase or Delegate modal`"]
  G1{{"`**Safe to mirror?**`"}}
  HOLD["`**Hold or Flag**<br/>Wait 90s, unblock, or warn`"]
  BEAD["`**Create Bead + Wire**<br/>bob: ref + auto launch`"]
  RUN["`**SASE Auto-Launch**<br/>bead_auto_launch runs agent`"]
  G2{{"`**Evidence attached?**`"}}
  RECOV["`**Block Close**<br/>Recovery via finalizer`"]
  RENDER["`**Render to Vault**<br/>sase/{id}.md + images`"]
  DONE["`**Ready to Verify**<br/>Keep [/] + badge; tick [x]`"]

  TAG -->|"sync scan"| G1
  G1 -.->|"No: unsettled, blocked,<br/>or bad route"| HOLD
  G1 -->|"Yes: settled, routed,<br/>privacy OK"| BEAD
  BEAD -->|"ready, deps closed"| RUN
  RUN -->|"agent finishes"| G2
  G2 -.->|"Missing"| RECOV
  RECOV -.->|"retry"| RUN
  G2 -->|"Verified"| RENDER
  RENDER -->|"write-back"| DONE

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24

  class TAG,BEAD,RUN,RENDER focus
  class G1,G2,HOLD,RECOV decision
  class DONE outcome
```

*Caption: Every `#sase` task passes local settle, blocker, routing, and privacy gates before creating an auto-launched bead, and `bob-sase@evidence` blocks completion until verifiable proof renders into `sase/{id}.md` for Bryan's manual `[x]` sign-off. (Rendered & verified at 627 × 902 px, 99.0% PDF fit with `@mermaid-js/mermaid-cli@12.0.0`.)*

### 7.4 Privacy & Public-Sidecar Guardrails

Because `~/bob` is private while some project bead stores (`bob-cli--beads`, `sase--beads`) may be public GitHub repos, `bob-sase` must enforce four fail-closed privacy rules:

1. **Check target bead-store visibility before mirroring:** Query/cache whether `<project>--beads` is private or public.
   - **Personal-area rule:** Projects marked `private_only: true` in `bob-sase` config (default: `body`, `cash`, `love`, `job`, `nut`, `yogi-interview`) **refuse** to mirror if their bead store is public.
   - **Public-store sanitization (e.g. `bob-cli`, `sase`):** Never resolve or inline `[[mail/...]]` links, private vault transclusions, or local filesystem paths into the bead title/description. Run SASE's existing secret/PII scanner over the candidate title + requirements; if anything trips, hold and show `🔒 private content — inspect before mirroring` in Obsidian.
2. **Attachment visibility defaults:** The `#bob_task` prompt macro instructs agents on personal projects to always pass `-K/--private` to `sase bead attach` (and keeps note prose high-level, since filenames and note prose inherit bead visibility).
3. **Local materialization solves Bead Pages' private-chip limit:** On completion (and whenever new attachments appear), `sase_job_bob_sync` resolves local bytes via `sase bead attachment path <bead-id> <name>` and copies media into `~/bob/img/sase/<bead-id>/` (bounded by a sensible size cap, e.g., 10 MB per file / 25 MB per bead, downscaling giant raw PNGs if configured). Thus private screenshots, charts, and Markdown reports display richly inside Obsidian and sync privately through `~/bob`'s private Git repo without ever touching public GitHub Pages.

---

## 8. Failure Modes, Multi-Machine Sync Safety, and Edge Cases

| Failure / Edge Case | Exact Safeguard |
|---|---|
| **Half-typed task pushed by 15s Mac `bob-vault-sync`** | 90s content-hash quiet settle window for passive `#sase`; instant bypass only via Obsidian Delegate modal. |
| **Git modify/modify conflicts on hot files (`bob.md`, `today.md`)** | `bob-sase` only mutates the task's source file via `bob task wire` under `bob_sync.lock` (at most twice: wire creation & agent-name stamp). All live status/evidence writes go to isolated `sase/<bead-id>.md` files. |
| **Dual-host duplicate agent launch (`athena` + `apollo`)** | Both `sase_job_bob_sync` and `bead_auto_launch` run on **one designated active host** via machine config overlay; `sase bead work`'s synchronous preclaim commit+push CAS provides a second hard lock. |
| **Task moved to another file or archived while agent runs** | Every mirrored task gets a stable Obsidian `^block-id` minted at mirror time and stored in `external_ref: bob:<block-id>` (plus note path hint). On write-back, `bob task wire` resolves by `^block-id` vault-wide if the task moved from `today.md` → `bob.md` or archive! |
| **Bryan edits requirement bullets *after* the bead launched** | `sase_job_bob_sync` hashes the task block at mirror time. If the requirements change while the bead is `open`/`ready`, it updates the bead description before launch; if already `in_progress`, it appends a timestamped `TASK UPDATED IN OBSIDIAN:` note to the bead (never clobbering or silently re-launching). |
| **Bryan removes `#sase` or marks `[x]` / `[-]` before launch** | If bead is `open`/`ready` (not yet claimed), `sase_job_bob_sync` closes it with `resolution=canceled` (`"Un-tagged or closed in Obsidian"`). If already `in_progress`, it appends a note and flags `⚠ task closed while agent running` in `sase/<id>.md` rather than silently killing mid-commit work (Bryan can click Cancel in the Task Card or ACE if desired). |
| **Agent crashes, times out, or hits rate limit** | `launch_attempts >= 1` stops auto-relaunch immediately; `sase/<bead-id>.md` renders `agent_state: stranded` with the error excerpt and a one-click **`Retry`** action (which resets `launch_attempts` / triggers fresh `sase bead work`). |
| **15s–45s Mac↔Linux sync lag feels sluggish when testing** | On the host running `sase_job_bob_sync`, trigger a fast `bob vault-sync -q` before/after writing companion notes (respecting `bob_sync.lock`). In v2, Obsidian connects directly to `sase_gateway` over Tailscale for live SSE status updates even before Git sync lands! |
| **Vault bloat from old screenshots / evidence** | Keep `sase/<bead-id>.md` lightweight; cap copied media size; add a `bob-sase prune` / retention option (e.g., prune local media copies >90 days after task `[x]` close while keeping the Markdown summary and SASE bead attachment pointer intact). |

---

## 9. Scope Discipline: What to Build vs. What NOT to Build

Bryan asked us to *"think hard about what should and should not be implemented, but be ambitious about scope where you deem additional functionality would be genuinely useful."*

### 9.1 Must-Have v1 (Ship First — High Trust, Low Surface Area)

1. **Generic SASE core auto-launch + evidence close policy:**
   - Namespaced `external_ref` (`<scheme>:<id>`), `-P/--project` on `sase bead create`, `launch_policy: triage | auto` (trust-checked), `TaskTypeSpec.triage.mode` + `close_policy`, shared `is_unblocked()` filter, and `bead_auto_launch` AXE job with doorbell + circuit breakers.
2. **Generic `bob-cli` seams:**
   - Configurable `task_anatomy.wire_folders`, `bob task wire` (locked under `bob_sync.lock`, block-id minting + vault-wide block-id resolution), `bob task query --tag <tag> --json`, and `capture.passthrough_tags`.
3. **`bobs-org/bob-sase` plugin:**
   - `bob` task type (`agent_creatable: false`, `auto_launch`, `close_policy`), `#bob_task` prompt macro, `bob-sase@evidence` `sase_finalizers` provider, `sase_job_bob_sync` (with 90s settle window, project router, privacy guard, companion note + local evidence renderer), and `sase bob status|sync|retry|cancel` CLI.
4. **Obsidian craft in `bobs-org/bob-plugins`:**
   - `bob-ledger-tools` quiet pills for `#sase` + monochrome `sase/` wire marks + `⌘↵ SASE` chip (driven purely by `metadataCache`).
   - `plugins/bob-sase/`: **Delegate to SASE** modal (`Alt+A`), Task Card `SASE` section, and `sase.base` view.

### 9.2 Ambitious v1.5 / v2 Expansions (Genuinely High-Leverage for Bryan)

These build cleanly on v1 without muddying its core invariants and directly amplify how Bryan already uses both Bob and SASE:

1. **Real-Time Live Status & In-Obsidian Gate Approvals via `sase_gateway` (Tailscale):**
   SASE *already* ships a Tailscale-served mobile gateway API with SSE live agent state and action endpoints (`sase: docs/contribute/mobile-gateway-api.md`). Teaching the Obsidian `bob-sase` plugin to optionally subscribe to `sase_gateway` gives Bryan:
   - Sub-second live badges (`◐ running 2m 14s`, `⏸ PlanApproval waiting`) without waiting for 15s Git sync!
   - **Approve / Reject `PlanApproval` and answer `Question` gates directly inside Obsidian** (while reading the task's surrounding project context).
   - **Zero-latency "Delegate now" button** (calls gateway directly instead of waiting for Git sync + daemon tick).
2. **One-Click Feedback Loop (`#fork` from Obsidian):**
   When Bryan inspects `sase/<bead-id>.md`, notices one small thing off in a PR or report, and doesn't want to check `[x]` yet: click **`Request Follow-Up`** in the Task Card or companion note → type 1 sentence of feedback → `bob-sase` launches a `#fork` successor agent on the exact same bead (`sase bead work` / `#fork` continuation) with the prior context intact, flips the pill back to `◐ iterating`, and updates `sase/<bead-id>.md` with the revised evidence! This turns Bob + SASE into an asynchronous review loop.
3. **Cross-Task Dependency Chaining (`[?]` → `sase bead dep`):**
   Bob already models task dependencies as explicit links (`decisions:task-deps-are-depends-on-links`, `bob-cli: docs/blocked-marks.md`). When Task B is `[?] ... #sase` and depends on Task A which is *also* a `#sase` task (`bob-cli-4a`), `bob-sase` can create Task B's bead immediately with `sase bead dep add <B> <A>`. The moment Agent A closes with verified evidence, SASE's `bead_auto_launch` automatically wakes and launches Agent B! (Simple chained multi-step workflows straight from an Obsidian outline.)
4. **Seamless `#sase/research` → Bob Reference Library (`bob ref`) Handoff:**
   For `#sase/research` tasks producing long-form Markdown reports (which Bryan reads and annotates in Highlights PDF via `bob ref`), add a one-click **`Promote to Bob Ref`** button inside `sase/<bead-id>.md` that runs `bob ref create` on the generated report and links the resulting reference note right onto the task.
5. **Morning WIP Walk Integration:**
   Because Bob's morning WIP walk (`bob walk`) sweeps `[/]` tasks and `sase/<bead-id>.md` carries `agent_state: verified` + `evidence_headline`, the walker can surface `"✓ Ready to verify"` tasks first with their evidence headline inline — turning the 63%-done WIP review sweep into a crisp 2-minute verification pass.

### 9.3 Explicit Non-Goals (What NOT to Build)

1. **No automatic `[x]` closing of Obsidian tasks.** Agents produce evidence; Bryan verifies and closes.
2. **No new Obsidian checkbox symbol.** `[/]` is already the parked/delegated lane (`decisions:task-lanes-are-sticky`).
3. **No general two-way rich Markdown syncing between Obsidian and bead descriptions.** Obsidian is the human authoring surface; the bead is the immutable-plus-notes execution ledger. Trying to two-way merge arbitrary prose edits creates endless conflict bugs.
4. **No bypassing beads to call `sase run` directly from Obsidian.** Every Obsidian delegation must produce a bead so multi-machine state, ACE, attachments, and audit trails stay unified.
5. **No auto-launching full multi-phase epics without `PlanApproval`.** Simple tasks (`xs`, `s`, `m`) auto-launch straight to execution; anything `large` or tagged `#sase/plan` *must* pause for Bryan's plan sign-off.
6. **No embedding SASE code in `bob-cli` or Bob vault code in `sase` core.** Keep the boundary crisp through `bobs-org/bob-sase` and `bobs-org/bob-plugins`.

---

## 10. Recommended Solution & Phased Implementation Roadmap

### Recommended Architecture in One Paragraph

Create **one** new SASE plugin repository, **`bobs-org/bob-sase`**, paired with small generic core additions in **`sase`** (trust-bounded `launch_policy` + `TaskTypeSpec.triage.mode` + `close_policy` + dependency-aware `bead_auto_launch` + namespaced `external_ref` + `sase bead create -P`) and **`bob-cli`** (`task_anatomy.wire_folders`, locked `bob task wire`, `bob task query --tag --json`, and `capture.passthrough_tags`), plus native Obsidian UI inside **`bobs-org/bob-plugins`** (`bob-sase` plugin + `bob-ledger-tools` `metadataCache` marks). Tasks tagged `#sase` (after a 90s quiet settle window, or immediately via Obsidian's **Delegate to SASE** modal) route deterministically up the Bob project hierarchy, pass privacy and blocker gates, create an auto-launched `bob` bead, attach one stable wire bullet `- [[sase/<id>|🤖 <agent>]]`, enforce verifiable evidence via `close_policy` + `bob-sase@evidence` finalizer, and materialize status + embedded private/public evidence into `~/bob/sase/<id>.md` while keeping the task `[/]` with a green `✓ ready` pill until Bryan ticks `[x]`.

### Phased Build Order

| Phase | Repo(s) | Concrete Deliverables | Acceptance Criterion |
|---|---|---|---|
| **Phase 1: Generic Core Foundations** | `sase`, `bob-cli` | **In `sase`:** namespaced `external_ref`, `sase bead create -P`, `launch_policy` (human-only guard), `TaskTypeSpec.triage.mode` & `close_policy`, shared `is_unblocked()` filter, `bead_auto_launch` AXE job + doorbell + circuit breakers.<br>**In `bob-cli`:** `task_anatomy.wire_folders`, `bob task wire` (under `bob_sync.lock` + block-id resolution), `bob task query --tag --json`, `capture.passthrough_tags`. | `sase bead create -P bob-cli -T 'task(bug)' --launch auto ...` launches within 5s on active host, refuses when `SASE_AGENT` is set, waits for blockers, and rejects empty `done` closes. `bob capture "@bob Test #sase"` succeeds and `bob task tidy` preserves `- [[sase/...]]` wires. |
| **Phase 2: `bobs-org/bob-sase` Bridge & Evidence Gate** | `bobs-org/bob-sase` | New SASE plugin repo registering `bob` task type, `#bob_task` macro, `bob-sase@evidence` finalizer, `sase_job_bob_sync` daemon (90s settle, project router, privacy guard, `sase/<id>.md` + `img/sase/<id>/` renderer, `sase.base` generator), and `sase bob` CLI. | Tagging a task `#sase` in `bob.md` waits 90s, creates a `bob-cli` bead, auto-launches an agent, blocks empty close via recovery turn, copies private/public evidence locally into `sase/<id>.md`, and stamps `- [[sase/<id>\|🤖 <agent>]]` cleanly with zero Git conflicts. |
| **Phase 3: Obsidian Beauty & Ergonomics** | `bobs-org/bob-plugins` | `bob-ledger-tools` live `#sase` state pills + monochrome `sase/` wire icons + `⌘↵ SASE` chip (via `metadataCache`); new `plugins/bob-sase/` with **Delegate to SASE** modal (`Alt+A`) and Task Card `SASE` action strip; deploy via `bob plugins sync`. | Visually indistinguishable in craft from `bob-mail`; hover preview shows rendered evidence + images inline; works offline and on mobile; Delegate modal launches in <5s with route + privacy preview. |
| **Phase 4: Live Power Loop (v1.5 / v2)** | `bobs-org/bob-sase`, `bobs-org/bob-plugins` | Optional Tailscale `sase_gateway` SSE live badges + in-Obsidian `PlanApproval`/`Question` actions, one-click `#fork` feedback loop, `[?]` cross-task `sase bead dep` chaining, `#sase/research` → `bob ref create` promotion, and WIP walk "ready to verify" sorting. | Bryan can delegate, answer a mid-run gate, review rendered evidence, request a `#fork` revision, and sign off `[x]` without ever leaving Obsidian. |

### Decisions to Record Before Implementation

Once you approve this direction, codify three short decision records in `bob-cli`'s `decisions` memory web (and matching docs in `sase`):

1. `decisions:bob-sase-lives-in-a-sase-plugin` — why `bobs-org/bob-sase` is a standalone SASE plugin while `bob-cli` and `sase` cores stay strictly generic and uncoupled.
2. `decisions:sase-tasks-use-companion-notes-and-stay-parked` — why delegated tasks keep `[/]`, never auto-check `[x]`, and render status/evidence via `sase/<bead-id>.md` + a single `Wire` bullet.
3. `decisions:task-bead-auto-launch-is-trust-bounded` — why `launch_policy: auto` is refused for agent callers, guarded by `max_auto_attempts: 1`, single-host runner selection, and mandatory close-time evidence.

---

## References & Verified Sources

- **Bob vault empirical evidence:** `research:202612/wip_vs_waiting/wip_vs_waiting.md` (WIP/Waiting transition rates, agent Work Log share, WIP walk closure stats)
- **`bob-cli` architecture & decisions:**
  - `bob-cli: docs/records.md:1444–1453` (zero SASE coupling via `agent.name_env`)
  - `bob-cli: src/native/task_children.rs:92–225` (`TaskChildKind::Wire` currently tied to `gmail_folder`)
  - `bob-cli: docs/vault-git-sync.md:12,40,235–244,353–408` (`bob_sync.lock`, 15s Mac LaunchAgent & Linux watch cadence)
  - `bob-cli: docs/reference/capture-syntax.md:147,1610` (`type_not_configured` refusal on unconfigured `#tag`)
  - `bob-cli: docs/mail-link-marks.md`, `docs/task-tag-marks.md`, `docs/task-anatomy.md`, `docs/blocked-marks.md`
  - Bob decisions: `decisions:task-block-anatomy`, `decisions:task-lanes-are-sticky`, `decisions:task-deps-are-depends-on-links`, `decisions:capture-sigils-say-where-what-how`, `decisions:capture-reserves-clock-tags`, `decisions:bob-cli-releases-ride-a-daily-train`
- **`bob-plugins`:** `bob-plugins: plugins/bob-mail/src/050-plugin.js` (`metadataCache`-driven mark pattern)
- **`sase` architecture & plugin APIs:**
  - `sase: src/sase/external_mirror/issues.py:132`, `_issue_apply.py:35–106`, `src/sase/bug_links.py:13–34` (why `external_issue_mirror` is 1-way VCS-specific)
  - `sase: docs/reference/work-units/bead-triage.md:15–56` (task lifecycle & dependency filtering gap)
  - `sase: src/sase/bead_pages/rendering_identity.py:132,207,276` (private attachment non-publishing rule)
  - `sase: docs/contribute/plugin-api.md` & entry-point registries (`sase_task_types`, `sase_finalizers`, `sase_macros`, `sase_config`, `sase_commands`)
  - `sase: docs/contribute/mobile-gateway-api.md` (Tailscale SSE gateway for v2 live UI)
  - `sase: sase bead attach --help`, `sase bead create --help`, `sase bead close --help`, `sase artifact create --help`
