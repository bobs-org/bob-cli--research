# Running `sase-bob` on `apollo` (`^on-apollo`): Architecture Critique & End-to-End Design

**Task:** `~/bob/sase_bob.md#^on-apollo`
**Date:** 2026-12-21
**Scope:** `bob-cli`, `bob-mac-capture`, `bob-plugins`, `sase-bob`, `sase` / `sase-telegram`, `chezmoi`

---

## 1. Executive Summary & Verdict

**Verdict: Yes — running `sase-bob` directly on both `athena` and `apollo` with a machine-qualified `%sase:<machine>` envelope is the right architectural direction, provided we harden four non-obvious failure modes and make six targeted adjustments to the requirements.**

Why this beats trying to route Obsidian tasks through `%dispatch:apollo`:

1. **Why `%dispatch` failed when you tried it is structural, not a one-line bug.** In `sase` today, `sase bead work` (`launch_planned_bead_work_agents`) never calls `maybe_dispatch_launch`, so `%dispatch:apollo` in a single-worker `sase` block is silently parsed and ignored — running locally on `athena`. In a `#research_swarm` block, `work_sase_swarm.py` explicitly calls `scan_dispatch_directive`, which hard-fails because V1 `%dispatch` forbids `%clan`, `%wait`, `%queue`, and `%hold`. Even if remote launch worked, `sase-bob`'s entire harvest loop (`sase.agent.host_completion.lookup`, `lookup_research_clan`) reads `~/.sase/projects/` on the local filesystem only, leaving remote runs stuck in `Queued` → `Held · launch unproven`.
2. **Running `sase-bob` natively on `apollo` unlocks 100% of SASE immediately with zero `sase-core` fleet RPC changes.** `apollo` already has `bob 0.10.0+125`, editable `sase-bob 0.1.0`, `bob-vault-sync.service`, `sase.service` (with `gateway`), and the same project checkouts. Local `sase bead work` on `apollo` supports `#research_swarm`, `#plan` → epic → phase fan-out, `%q(...)`, `%w`, `enforcement`, and local `host_completion` on Day 1, and keeps `apollo` operational even when `athena` is offline or rebooting.
3. **However, Bryan's plan as drafted hits four real hazards that must be designed out up front:**
   - **Multi-writer vault races & single-writer pin (`agents.writer: athena`)**: widening the pin without strict per-task ownership enforcement and a single default owner for untargeted/invalid blocks will cause `athena` and `apollo` to race on refusal rows and adjacent-line Git conflicts in `~/bob`.
   - **Broken Obsidian Agent Card gate answering for `apollo` runs**: `bob-ledger-tools` currently stores exactly one `agent_card.gateway_url` (`https://athena.tail297af1.ts.net`) and one device-local bearer token; clicking an `apollo` `needs_you` Agent Card will 404 against `athena`.
   - **Silent Telegram gap for `apollo` gates**: `telegram_receiver` and `tg_outbound` run only on `athena`, `reconcile_remote_attention_inbox` runs only inside `sase tui` (not `sase axe`), and `sase-telegram` does not handle `action == "RemoteAttention"`. Every `apollo` plan/question gate will be invisible in Telegram until federated Telegram delivery is added (a gap that affects *all* `apollo` agents, regardless of architecture).
   - **Mixed-version wrong-machine execution**: adding a machine field additively to `bob agents requests` v2 would let an un-upgraded `sase-bob` on `athena` ignore `machine: "apollo"` and run `apollo` tasks on `athena`. Bumping `bob agents requests` to `schema_version: 3` fails closed.

The rest of this report audits `%dispatch`, evaluates the three architectural alternatives, lists every justified adjustment to `^on-apollo`, and specifies the recommended end-to-end design across config, vault contracts, capture UX, Obsidian visuals, `sase-bob`, and rollout order.

---

## 2. Root-Cause Audit: Why `%dispatch` Fails in `sase-bob` Today

Inspecting `sase` and `sase-bob` shows three stacked failures when `%dispatch:apollo` is placed inside a task's `sase` block:

| Layer | Code Path | What Actually Happens |
| --- | --- | --- |
| **1. Single-worker bead launch** | `sase-bob/src/bob_sase/sase_api.py:1209` → `sase/src/sase/bead/task_launch.py` (`sase bead work`) → `work_sase_block.py` → `cli_work_launch.py` → `launch_cwd_bead_work.py` (`launch_planned_bead_work_agents`) → `multi_prompt_launcher.py` | `compile_sase_block_task_prompt` leaves `%dispatch:apollo` in the compiled prompt body. `maybe_dispatch_launch` is called only by `sase run` (`query_handler/_launch.py:189`) and `launch_admission_runtime.py:253` — **never** by `launch_planned_bead_work_agents` or `multi_prompt_launcher.py`. `extract_prompt_directives` strips `%dispatch:apollo` into `directives.dispatch`, nothing reads it, and **the worker silently runs locally on `athena`**. |
| **2. Declared swarms (`#research_swarm`)** | `sase/src/sase/bead/work_sase_swarm.py:386` → `sase/src/sase/macro/_directive_scan.py:134` (`scan_dispatch_directive`) | `work_sase_swarm.py` validates every expanded segment through `scan_dispatch_directive`. Because `#research_swarm` emits `%clan` and `%wait` (and recipes often use `%q`), compilation hard-fails with `DirectiveError: "%dispatch cannot be combined with %wait, %queue, %clan, or %hold in V1 remote launch."` |
| **3. Harvest & gate observation** | `sase-bob/src/bob_sase/harvest.py` → `sase_api.py:1345` → `sase/src/sase/agent/host_completion.py:85–120` | `host_completion.lookup` and `lookup_research_clan` call `find_named_agent` and `scan_agent_artifact_dirs(projects_root(), ...)` against the **local** `~/.sase/projects/` directory only. A remote worker on `apollo` writes artifacts on `apollo`, so `athena`'s harvest sees no live process or completion record, holds the request as `launch unproven` (or leaves the chip in `◌ Checking`), and cannot publish `apollo`'s `pending_notification_id`. |

**Takeaway:** Fixing `%dispatch` inside `sase-bob` is not a minor bug fix; V1 `%dispatch` was designed for single stateless `sase run` prompts with a clean published Git HEAD, not multi-agent bead workflows with local artifact-index harvesting.

---

## 3. Architectural Critique: Comparing the Three Options

Before accepting Bryan's proposal, we evaluate all three credible architectures:

- **Option 1 — Hardened Multi-Host `sase-bob` (Recommended):** Both `athena` and `apollo` run `bob_dispatch` against the Git-synced `~/bob` vault. Each task's SASE fence envelope (`sase:athena`, `sase:apollo`, or bare `sase` → default `athena`) partitions ownership cleanly. `bob-cli` enforces per-task and per-note writer authorization fail-closed.
- **Option 2 — Single-Writer `sase-bob` on `athena` + Fleet `bead_work` RPC to `apollo`:** `athena` remains the sole `agents.writer` and sole SQLite ledger. To launch an `apollo` task, `athena` pushes the drafted `bob` bead to `<project>--beads` and invokes a new authenticated gateway RPC (`bead_work`) on `apollo` to run `sase bead work <bead>` locally on `apollo`, then polls new remote `host_completion` / `research_clan` fleet RPCs from `athena` to harvest into `~/bob`.
- **Option 3 — Fix V1 `%dispatch` inside `sase` prompts:** Wire `maybe_dispatch_launch` into `launch_planned_bead_work_agents`, lift V1 `%dispatch` restrictions on `%clan`/`%wait`/`%queue`, and add remote harvest RPCs to `sase-bob`.

### Side-by-Side Comparison

| Dimension | Option 1: Hardened Multi-Host `sase-bob` | Option 2: Single-Writer `athena` + Fleet `bead_work` RPC | Option 3: Fix V1 `%dispatch` |
| --- | --- | --- | --- |
| **Swarms (`#research_swarm`), `#plan` epics, `%q`, `%w`** | Native on Day 1 (local `sase bead work` on `apollo`). | Native once `bead_work` RPC exists. | Blocked by V1 `%dispatch` architecture (`%clan`/`%wait`/`%queue` forbidden). |
| **Vault concurrency (`~/bob` Git sync)** | **Primary trade-off:** 3 writers (`Mac`, `athena`, `apollo`). Disjoint per-task ownership + staggered ticks eliminate task races; adjacent-line edits in the same note can still hit Git modify/modify conflicts (`vault_merge_union` merges pure insertions only), recovering via `sase-bob`'s existing `raced`/`reclaimed` paths. | **Best:** Preserves `agents.writer: athena` single-writer invariant; zero daemon-vs-daemon vault conflicts. | Same as Option 2. |
| **Fault isolation** | **Best:** `apollo` keeps picking up and completing `sase:apollo` tasks if `athena` is rebooting or down. | Single point of failure on `athena` for intake, launch, and harvest. | Same as Option 2. |
| **Cross-repo complexity** | **Moderate (5 repos):** `bob-cli`, `bob-mac-capture`, `bob-plugins`, `sase-bob`, `chezmoi`. Zero `sase-core` Rust gateway/federation RPC additions. | **High (7 repos):** Requires 4+ new versioned fleet RPCs across `sase-core` (`sase_gateway`, `sase_federation_worker`), `sase`, and `sase-bob` (`bead_work`, remote `host_completion.lookup`, remote `lookup_research_clan`, remote `lookup_research_report`). | **Highest:** Option 2's fleet work plus redesigning V1 `%dispatch`. |
| **Daily caps, pause, & `redo`** | Per-host SQLite ledgers (independent `daily_cap` and pause/trip; `unreviewed_hold` still sees the whole vault via `bob agents list`). `redo` runs on the note's owning host. | Unified single ledger, unified `daily_cap`, and cross-host `redo`. | Same as Option 2. |
| **Obsidian Agent Card & Telegram gates** | Needs multi-gateway URL routing in Obsidian Agent Card (clean, small) + optional federated Telegram follow-up. | **Exact same requirement** for worker gates (`PlanApproval`, `EpicApproval`, `UserQuestion`), because those gates live on `apollo`'s gateway either way. | Same as Option 2. |
| **Capture & Obsidian UX (`%sase:<machine>`)** | Identical and decoupled from execution transport. | Identical — the vault envelope (`sase:apollo`) works unchanged if you ever switch to Option 2 later! | Worse UX (`%dispatch:apollo` buried inside opaque recipe text; Bob cannot paint machine badges or menus without parsing SASE). |

### Why Option 1 Wins — and Why the Vault Format Future-Proofs Option 2

Option 2's single-writer elegance is genuinely attractive, **but its real cost is steep**: `sase-bob`'s enforcement, research-clan tracking, delegated parent close, and gate-ID projection rely heavily on rich local `sase.agent.host_completion` APIs (`HostCompletion`, `ResearchClanStatus`, `ResearchReportRecord`) that do not exist on today's fleet federation protocol. Building and maintaining four new Rust + Python fleet RPCs just to proxy `apollo` work through `athena` adds an entire distributed-systems layer *and* introduces `athena` as a single point of failure — all while still needing multi-gateway Agent Cards and federated Telegram for `apollo`'s own gates.

Meanwhile, `~/bob` is **already** a multi-writer Git-synced vault (Mac Obsidian/Capture + `athena` `sase-bob`), and `sase-bob` was engineered from Day 1 with `digest_mismatch`, `stale_note`, `raced`, `reclaimed`, and atomic `bob agents anchor`/`bind` retries specifically to survive asynchronous Git sync. With strict disjoint ownership enforced by `bob-cli`, Option 1 delivers full parity on `apollo` at a fraction of the complexity.

Crucially, **the vault & capture contract (`%sase:<machine>` → ```` ```sase:<machine> ````) is transport-agnostic**: if Option 1's Git sync contention ever became irritating at higher volume, switching the backend to Option 2 later requires zero change to vault files, Bob Mac Capture, or Obsidian plugins.

```mermaid
---
title: "How do athena and apollo partition Bob tasks and gates?"
accTitle: "Multi-host sase-bob ownership and gate routing"
accDescr: "Synced Bob vault tasks route by SASE fence machine. Athena handles bare, athena, and invalid fences; apollo handles only explicit apollo fences. Both run local sase-bob loops against the shared bead sidecar and serve gates via per-host gateways."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 22
    wrappingWidth: 210
---
flowchart TD
  VAULT["`**Synced Bob Vault**<br/>Mac, athena, apollo via vault-sync`"]
  ROUTE{{"`**Task fence machine?**`"}}
  VAULT --> ROUTE

  subgraph ATHENA["athena · default host"]
    direction TB
    A_BOB["`**sase-bob (athena)**<br/>Own ledger · shared beads`"]
    A_GW["`**athena gateway**<br/>Local gates · Telegram`"]
    A_BOB --> A_GW
  end

  subgraph APOLLO["apollo · secondary host"]
    direction TB
    P_BOB["`**sase-bob (apollo)**<br/>Own ledger · shared beads`"]
    P_GW["`**apollo gateway**<br/>Local gates on apollo`"]
    P_BOB --> P_GW
  end

  ROUTE -->|"sase:athena, bare,<br/>or invalid"| A_BOB
  ROUTE -->|"sase:apollo<br/>only"| P_BOB

  CARD["`**Obsidian Agent Card**<br/>Routes by note host`"]
  TG["`**Unified Telegram (proposed)**<br/>athena axe polls RemoteAttention`"]

  A_GW -->|"host: athena"| CARD
  P_GW -.->|"proposed host map"| CARD
  A_GW -->|"local gates"| TG
  P_GW -.->|"proposed federation"| TG

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3

  class VAULT,A_BOB,P_BOB,A_GW,P_GW focus
  class ROUTE decision
  class CARD,TG outcome
  class TG proposed
  style ATHENA fill:none,stroke:#3B78C2
  style APOLLO fill:none,stroke:#2E7D4F
```
*Figure 1: Disjoint fence-based ownership lets `athena` and `apollo` run independent `sase-bob` loops without racing on the same task, while `athena` stays the sole handler for untargeted and invalid blocks.*

---

## 4. Justified Adjustments to the `^on-apollo` Requirements

Below is every adjustment we recommend to the requirements stated in `~/bob/sase_bob.md#^on-apollo`, with the concrete reason for each:

| # | Original Requirement in `^on-apollo` | Recommended Adjustment | Why It Is Justified |
| --- | --- | --- | --- |
| **A1** | *"Migrating the `%sase: <recipe>` bob capture syntax to `%sase:<machine> <recipe>`"* | **Make `<machine>` additive, not a breaking removal of `%sase: <recipe>`.** Support both `%sase:<machine> [recipe]` and bare `%sase: <recipe>` (space after `:`), and both ```` ```sase:<machine> ```` and bare ```` ```sase ```` in the vault, where omitted machine resolves to the configured default (`athena`). | Zero syntactic ambiguity (space after `:` = default machine; `[a-z0-9][a-z0-9_-]*` = explicit machine). Preserves existing vault tasks (e.g. `^remove-area-prj-allowlists`), preserves single-machine `dev-1e` ergonomics when `<2` machines are configured, and avoids forcing a bulk vault migration. |
| **A2** | *(Implicit gap in empty recipes)* | **Allow empty-body machine-qualified fences (`%sase:apollo` → ```` ```sase:apollo\n``` ````) to submit cleanly** as a plain direct agent on that machine. Keep bare `%sase:` (no machine, no recipe) refusing on submit. | Today empty `%sase:` refuses and empty ```` ```sase ```` is omitted (`decisions:task-owned-sase-blocks`). Without this adjustment, launching a default direct worker on `apollo` (no `#plan` or `%m:`) would be impossible without typing dummy recipe text — and the `%o:a` → `p` → `Return` flow would fail! |
| **A3** | *"Pressing the first unique character in a machine's name should auto-expand that machine name (`%sase:t` → `athena`, `%sase:p` → `apollo`)."* | **Use a 3-tier resolution rule:** (1) optional explicit `accelerator:` override in config, (2) unique prefix (`at`, `ap`, or `m` if `mac` is added), (3) first character unique to that machine's name across the full catalog (1-char queries: `t` → `athena`, `p` → `apollo`). | Delivers the exact 1-key `%sase:t` / `%sase:p` behavior requested while also handling prefix typing (`at`/`ap` with overtype absorption so typing `athena` doesn't produce `athenahena`), edge cases like `dev` vs `devbox` (no unique char), and future machine additions (an explicit `accelerator:` prevents a new `atlas` machine from silently stealing `t`). |
| **A4** | *"When `%o:a` is expanded to `%o:agent` at the end of a line that specifies a task with no current sase block, also expand `%sase:` (and trigger machine completion)."* | **Add 4 safety guardrails:** (1) only active when `≥ 2` machines are configured; (2) on `@route+id` existing-task edits, chain `%sase:` **only** when settled dry-run has already proved `existing_sase_block == "absent"` (never risk wiping a saved recipe on disk, and never read the vault in `capture-complete`, preserving `decisions:capture-keystrokes-have-latency-budgets`); (3) treat ` %sase:` as a **lead** (matching `type_leads`): immediate `Backspace` or `⌘Z` peels just ` %sase:`, leaving `%o:agent` ready to submit or add `%o:off`; (4) preserve `overtype: "gent"` unless `'g'` is a configured machine's 1-letter accelerator, so touch-typing `%o:agent` doesn't bleed into `%sase:g`. | Prevents accidentally overwriting saved recipes on existing tasks, keeps `capture-complete` vault-I/O-free (`≤ 50 ms` budget), gives a 1-key escape hatch for plain `#agent` / `%o:off` tasks, and avoids breaking fast touch-typing of `%o:agent`. |
| **A5** | *"`<machine>` needs to be configured (in bob's config?)"* | **Consolidate into a single `agents.machines` block in `~/.config/bob/config.yml`** that drives capture completion, dispatch writer authorization (`writer_pin.rs`), default-host routing, Obsidian card colors, and Obsidian Agent Card `gateway_url` per host. Surface `machines: { current_host, default, configured }` in `bob agents requests` v3 so `sase-bob` reads it from `bob` with zero config duplication in `sase.yml`. | Eliminates splitting machine definitions across three places (`agents.writer`, `capture.*`, `agent_card.gateway_url`, and `sase.yml`), keeps `bob-cli` 100% free of SASE internals, and stays backward-compatible with older `bob` builds (which ignore unknown keys under `agents:`). |
| **A6** | *(Missing operational pieces)* | **Include three required reliability components in scope:** (1) bump `bob agents requests` to `schema_version: 3` (fail-closed against old `sase-bob`), (2) record `dispatch_host` at `bob agents bind -s claimed` time so `bob` enforces per-note writer ownership and `sase-bob` partitions `reactions`/`harvest`, and (3) upgrade Obsidian's Agent Card to per-host `gateway_url` + per-host paired credentials. Track unified Telegram `RemoteAttention` delivery as an explicit follow-up epic in `sase` + `sase-telegram`. | Without (1), mixed-version rollout can run `apollo` tasks on `athena`. Without (2), `apollo` and `athena` fight over Agent Notes and pre-launch gates have no host. Without (3), clicking any `apollo` `needs_you` Agent Card in Obsidian breaks with 404. |

---

## 5. Recommended End-to-End Design

### 5.1 Single-Source Configuration (`~/.config/bob/config.yml` & `chezmoi`)

Define machines once under `agents.machines` in `chezmoi/home/dot_config/bob/config.yml`:

```yaml
agents:
  # Retained for older bob builds; must match the `default: true` entry in `machines`.
  writer: athena
  machines:
    - name: athena
      default: true
      description: Home server
      # accelerator: t            # optional explicit 1-char override; auto-derived if omitted
      color: aqua                 # optional palette slot (blue|orange|aqua|yellow|magenta|green|violet|red)
      gateway_url: https://athena.tail297af1.ts.net
    - name: apollo
      description: Rendezvous server
      color: violet
      gateway_url: https://apollo.tail297af1.ts.net
```

Validation rules (fail closed with `config_invalid`, exit 2):
- `name` must match `^[a-z0-9][a-z0-9_-]*$` (normalized via `writer_pin::host_slug`); duplicates refuse.
- At most one entry may set `default: true` (if omitted, the first entry is the default). If both `agents.writer` and `agents.machines` are set, `agents.writer` must match the default machine's slug.
- Optional `accelerator` must be a single ASCII alphanumeric character appearing in `name` (case-insensitive) and unique across entries.
- Optional `color` uses Bob's existing 8-slot palette (`types:` palette).
- Optional `gateway_url` uses `bob-ledger-tools`'s existing `https://` or loopback `http://` validation (`agentGatewayNormalizeUrl`), falling back to `agent_card.gateway_url` when omitted.

On the SASE side (`chezmoi/home/dot_config/sase/`):
- Share invariant `bob_sase` settings (`public_ok`, `routes`, `enforcement.enabled: true`, `modes: { plan: true, research: true }`, `gateway.gate_id: true`) in `sase.yml` (or keep host overrides where `dispatch_ok` / `daily_cap` intentionally differ).
- In `sase_apollo.yml`, enable `axe.routines.bob_dispatch.jobs.dispatch_tick.enabled: true`, `bob_sase.dispatch.enabled: true`, `bob_sase.dispatch_ok`, and `feature_flags.approved_launch: true`.
- Keep `bob_sase.dispatch.daily_cap` tuned per host (e.g., `12` on `athena`, `12` on `apollo`) so each host protects its own quota.

---

### 5.2 Vault Format, Task Anatomy, & `bob agents` Contracts

#### Markdown Fence Representation
The task-owned Zone 3 SASE fence extends its info string from `sase` to `sase[:<machine>]`:

```markdown
- [ ] #task Research multi-host sync #agent
	```sase:apollo
	#research_swarm
	```
```

Plain direct task on `apollo` (empty body — Adjustment A2):

```markdown
- [ ] #task Fix cache invalidation race #agent
	```sase:apollo
	```
```

Existing / default-machine tasks keep bare ```` ```sase ```` (or explicit ```` ```sase:athena ```` when captured with `%sase:athena`):

```markdown
- [ ] #task Update capture docs #agent
	```sase:athena
	#plan %m:@xlarge
	```
```

#### Rules Across `bob-cli` Vault Operations
- **Parsing (`src/native/note_tasks/sase_blocks.rs` + JS twin `020-task-fences-twin.js` / `080b-task-fences-twin.js`):**
  - Match direct-child fences whose trimmed info string is `sase` (case-insensitive) or `sase:<rest>`.
  - `sase:` with empty `<rest>` or invalid characters (whitespace, punctuation outside `-`/`_`) reports `SaseBlock::Invalid` with code `invalid_sase_machine`.
  - Valid `sase:<slug>` normalizes `<slug>` to lowercase. If payload is empty and `machine` is `None`, report `SaseBlock::Absent` (unchanged). If payload is empty and `machine` is `Some(m)`, report `SaseBlock::Present { machine: Some(m), text: "", ... }`.
  - Hash `machine` (prefixed with a domain separator) into BOTH `digest` and `intent_digest` so changing `sase:athena` ↔ `sase:apollo` invalidates stale claims, anchors, and settle observations.
- **`tidy`, `move`, `archive`, `split`, `merge`, signed agents:**
  - `bob task tidy` normalizes `- ```SASE:Apollo` → bare tab-indented ```` ```sase:apollo ````; preserves empty ```` ```sase:apollo\n``` ````; omits empty bare ```` ```sase\n``` ````.
  - `move` and `archive` preserve the fence byte-for-byte; `split` excludes it as a managed line.
  - `merge` coalesces byte-identical payload **and** identical effective machine; differing machines refuse with `merge_sase_block_conflict`.
  - Signed agents (`agent.name_env`) remain refused from adding, editing, clearing, or re-targeting the block.

#### `bob agents` Schema v3 & Per-Task/Per-Note Writer Enforcement
1. **`bob agents requests` bumps to `schema_version: 3`:**
   - Top-level additive `machines` block:
     ```json
     "machines": {
       "current_host": "apollo",
       "default": "athena",
       "configured": ["athena", "apollo"]
     }
     ```
     (`machines` is `null` when `agents.machines` is unset and only legacy `agents.writer` is used, preserving simple single-host behavior.)
   - Each request's `sase_block` gains `"machine": "apollo" | "athena" | null`.
   - When `sase_block.state == "present"` and `text == ""` (machine-only empty fence), `revision` is the SHA-256 of the empty string (or canonical machine+payload hash — recommend keeping `revision` over `text` bytes and adding `machine` to `intent_digest` / ledger `target_machine` so existing revision checks remain pure payload hashes while ledger checks both `(machine, revision)`).
2. **Fail-closed host enforcement in `writer_pin.rs` and `bob agents` dispatch verbs:**
   - A host is an authorized dispatch writer iff its `hostname_slug()` matches `agents.writer` (legacy) or any entry in `agents.machines`.
   - **Per-task ownership gate on `anchor`, `refuse`, and `bind --origin dispatch`:**
     - If the task's `sase_block` has `machine: Some(m)` where `m` is in `agents.machines`, **only** host `m` may write; any other host exits 2 with `wrong_machine`.
     - If `sase_block.machine` is `None`, or `sase_block.state == "invalid"`, or `m` is not in `agents.machines`, **only** the default machine (`athena`) may write; secondary hosts exit 2 with `wrong_machine`.
   - **Per-note ownership gate on `bind -s claimed` and `update --origin dispatch`:**
     - `bob agents bind -s claimed --origin dispatch` records sparse frontmatter key **`dispatch_host: <current_host>`** (derived automatically from `hostname_slug()`, never caller-spoofable).
     - `bob agents update --origin dispatch` checks that `note.dispatch_host` (falling back to `default` machine for legacy notes lacking `dispatch_host`) matches `hostname_slug()`, refusing mismatches with `wrong_machine`.

---

### 5.3 Capture Grammar, Keystroke Flow, & Machine Accelerators

Building directly on top of `dev-1e.1` (`expand_sase_directive`, `SpanKind::Directive`, `capture_language/sase_block.rs`):

#### Grammar (`GRAMMAR_REVISION = 53`, `feat(capture)!`)
- **Inline tail forms:**
  - `%sase: <recipe>` — default machine (`machine = None`), non-empty recipe required on submit.
  - `%sase:<machine>` — explicit machine, empty recipe allowed on submit (writes empty ```` ```sase:<machine>\n``` ````).
  - `%sase:<machine> <recipe>` — explicit machine + raw recipe tail (skips at most one separating space after `<machine>`).
  - `%sase!` — unchanged clear marker (clears the task's SASE block regardless of machine; leaves `#agent` untouched).
- **Child fence forms:**
  - Standalone ```` ```sase ```` or ```` ```sase:<machine> ```` child fence (empty body valid iff `<machine>` is present).
- **Diagnostics:**
  - When `agents.machines` is configured, `%sase:<unknown>` refuses with `unknown_sase_machine` (and a did-you-mean suggestion if within edit distance 2), rather than silently treating `<unknown>` as recipe text.
  - Bare `%sase:` (no machine, no recipe) emits `Need::SaseMachineOrPayload` (preview hint: *"Choose a machine (`t` athena, `p` apollo) or press Space for default"*), refusing on submit.
- **Spans (`bob capture-parse`):**
  - `%sase:` → `SpanKind::Directive` (directive teal, unchanged from `dev-1e`).
  - `<machine>` → new `SpanKind::SaseMachine` (carrying `color` slot from `agents.machines`, so `athena` and `apollo` tint cleanly in their distinct hues).
  - `<recipe>` → `SpanKind::SaseBlockPayload` (unchanged virtual document for `sase lsp` and Snipstop).
  - Extend `SasePayloadSourceInfo` with additive `tail_marker_start` / `tail_marker_end` byte offsets so `bob-mac-capture`'s `SasePayload.swift` stops hard-matching literal `"%sase: "` and stays a 100% thin client (`decisions:mac-capture-is-a-thin-client`).

#### Completion Context (`sase_machine`) & 3-Tier Accelerator Algorithm
When `agents.machines` is non-empty and the caret sits at `%sase:▌` or inside `%sase:<partial>▌` (before any whitespace):
1. `bob capture-complete` returns context `sase_machine` with `SaseMachineCandidate` rows in config order:
   `{ name, description, is_default, accelerator, color, replacement, cursor_after }`.
   Each `replacement` includes one trailing space (e.g. `"%sase:apollo "`) so the caret lands directly inside the recipe payload with `sase lsp` ready!
2. **Accelerator derivation (computed in Rust, zero vault I/O, `O(|machines|)`):**
   - **Tier 1 (Explicit):** `machine.accelerator` in `bob/config.yml` claims that 1-letter query outright and blocks every other machine from using it.
   - **Tier 2 (Unique prefix):** If `query` (case-insensitive) is a prefix of exactly one machine name (e.g. `at` → `athena`, `ap` → `apollo`, or `m` → `mac`), auto-apply with `overtype = remaining_suffix + " "`.
   - **Tier 3 (First unique character):** For 1-character queries that match no Tier 1/2 target, each machine without an explicit accelerator claims the **first** ASCII letter/digit in its name that appears in **no other** configured machine's name and is not claimed by Tier 1. For `[athena, apollo]`, `athena` claims **`t`** and `apollo` claims **`p`**. Auto-apply with `overtype = " "` (absorbs one redundant trailing space).
   - **Display `accelerator` on each menu row:** Tier 1 letter, else shortest Tier 2 prefix if length 1, else Tier 3 unique char, else shortest Tier 2 prefix. For `[athena, apollo]`, the menu underlines `a`<u>`t`</u>`hena` and `a`<u>`p`</u>`ollo`.
   - **Reparse proof:** Just like `decorate_task_tag` (`decisions:task-tags-expand-unique-matches`), Bob verifies the spliced draft parses cleanly with `SpanKind::SaseMachine` and no new diagnostics before emitting `auto_apply`.

#### Keystroke Flow (`%o:a` Chaining, `%sa`, `Backspace`, `Shift-Return`, `⇧⌘E`)

```mermaid
---
title: "How do %o:a and %sa flow through machine selection?"
accTitle: "Capture panel keystroke flow for %o:a and %sa machine selection"
accDescr: "Typing %o:a at line end without an existing SASE block chains into %o:agent %sase:, while %sa expands to %sase:. Both open the machine menu where t or p picks an explicit machine, Space picks the default machine, and Backspace peels the chained lead."
config:
  layout: dagre
  flowchart:
    rankSpacing: 18
    nodeSpacing: 16
    wrappingWidth: 210
---
flowchart TD
  OA["`**Type %o:a at EOL**<br/>New task, no SASE block`"]
  SA["`**Type %sa at EOL**<br/>New or @route+id task`"]
  MENU{{"`**%sase: machine menu**<br/>athena (t) · apollo (p)`"}}

  OA -->|"chains lead"| MENU
  SA -->|"expands"| MENU

  EXPLICIT["`**%sase:athena / apollo**<br/>Trailing space added`"]
  DEF["`**%sase:**<br/>Default machine + space`"]
  PEEL["`**%o:agent**<br/>Plain default task`"]

  MENU ==>|"t, p, at, or ap"| EXPLICIT
  MENU -->|"Space"| DEF
  MENU -.->|"Backspace<br/>(from %o:a)"| PEEL

  DIRECT["`**Return → Submit**<br/>Empty-body fence allowed`"]
  RECIPE["`**Type recipe → Return**<br/>LSP + Snipstop (#plan, swarm)`"]

  EXPLICIT -->|"Return"| DIRECT
  EXPLICIT -->|"recipe text"| RECIPE
  DEF -->|"recipe required"| RECIPE

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24

  class OA,SA,EXPLICIT,DEF focus
  class MENU decision
  class PEEL,DIRECT,RECIPE outcome
```
*Figure 2: Both `%o:a` at line end and `%sa` converge on the same `SASE MACHINES` menu, where one unique character picks a host, `Backspace` peels the chained lead, and `Return` submits even an empty machine-qualified recipe.*

#### Capture Panel UI Mockup (Mac)

```text
┌──────────────────────────────────────────────────────────────────────┐
│  Fix cache race @bob-cli %o:agent %sase:▌                            │
├──────────────────────────────────────────────────────────────────────┤
│  SASE MACHINES                                                       │
│  ▸ a̲t̲hena    default   Home server                                 t │
│    a̲p̲ollo              Rendezvous server                           p │
│                                                                      │
│  Type t or p to pick · Space for default (athena) · ⌫ keep %o:agent  │
└──────────────────────────────────────────────────────────────────────┘
```

After pressing **`p`**:

```text
┌──────────────────────────────────────────────────────────────────────┐
│  Fix cache race @bob-cli %o:agent %sase:apollo ▌                     │
├──────────────────────────────────────────────────────────────────────┤
│  PREVIEW · bob-cli.md                                                │
│  - [ ] #task Fix cache race #agent                                   │
│      < > apollo  (default direct recipe · type # or % to customize)  │
└──────────────────────────────────────────────────────────────────────┘
```

Keystroke interaction details:
- **`%sa` when `≥ 2` machines configured:** `expand_sase_directive` inserts `se:` (no trailing space, caret at `%sase:▌`), immediately triggering `sase_machine` completion. When `< 2` machines are configured, `expand_sase_directive` keeps `dev-1e`'s `%sase: ` unchanged.
- **`%o:a` chaining:** In `auto_apply::decorate_task_tag`, when expanding `agent` on a **new-task** line at physical EOL with no draft SASE block (`%sase:`, `%sase!`, or child fence) and `≥ 2` configured machines, emit replacement `"%o:agent %sase:"` with a dedicated `lead_length: 7` (for `" %sase:"`) so the Mac applies it in one undoable edit (or two nested undo steps like `type_leads`): immediate `Backspace` peels `" %sase:"` back to `"%o:agent"`, second `Backspace`/`⌘Z` peels back to `"%o:a"`. Keep `overtype: "gent"` whenever `'g'` is not any machine's 1-letter accelerator.
- **Existing tasks (`@route+id %o:a`):** Do **not** chain `%sase:` inside `capture-complete` unconditionally (since `capture-complete` must never read vault notes). Only chain on `@route+id` if the Mac's already-settled dry-run proved `existing_sase_block == "absent"`; otherwise expand to `%o:agent` only, preserving any saved recipe on disk and keeping `⇧⌘E` available.
- **`Shift-Return` promotion & `⇧⌘E` / `Tab` preload:**
  - `Shift-Return` inside `%sase:apollo #plan▌` promotes to a ```` ```sase:apollo ```` child fence (preserving the machine).
  - `⇧⌘E` on bare `@work+foo` preloads both the stored machine (`%sase:apollo …`) and recipe.
  - `Tab` at an empty `%sase:athena ▌` tail on an existing task preloads the stored recipe text while **keeping** the newly typed `athena` machine — a 2-keystroke machine re-target!
- **Performance (`decisions:capture-keystrokes-have-latency-budgets`):** Zero vault reads, zero new subprocesses, `O(|machines|)` in-memory config lookup already loaded alongside `capture.tags`. Leaves all Mac p95 budgets (`≤ 50 ms` menu, `≤ 150 ms` settled preview) untouched; implementation plans must still record paired `scripts/dev/bench_capture` and Mac `Scripts/capture-perf-report` measurements.

---

### 5.4 Multi-Host `sase-bob` Execution & Disjoint Ownership

Inside `sase-bob` (`src/bob_sase/`), the loop remains almost entirely unchanged — each host simply scopes every stage to its own partition:

1. **Contract upgrade (`bob_client.py`, `models.py`):** Require `bob agents requests` `schema_version == 3`; decode top-level `machines` (`current_host`, `default`, `configured`) and per-request `sase_block.machine`. Decode `dispatch_host` on `AgentNote`.
2. **Ownership predicate (one shared helper across `scan`, `intake`, `draft`, `claim`):**
   - `owner_of(request, machines)`:
     - `sase_block.state == "present"` and `sase_block.machine in machines.configured` → `sase_block.machine`
     - otherwise (absent block, bare block with `machine=None`, invalid block, or unknown machine) → `machines.default`
   - A host processes a request in `intake` iff `owner_of(request, machines) == machines.current_host`.
   - `sase bob scan --dry-run` shows **all** requests across all machines by default, annotated with their target machine badge (`[athena]` / `[apollo]`), plus an optional `--mine` filter.
3. **Unknown machine refusal:** On the default host (`athena`), a task with `sase_block.machine` not in `machines.configured` refuses cleanly at intake with:
   `⚠️ AGENT: unknown machine '<x>' · use athena or apollo, or remove the tag`
4. **Machine-only empty recipes (`sase_block.py`, `draft.py`):** When `sase_block.state == "present"` and `sase_block.text == ""`, derive `effective_mode = "direct"`, `size = "medium"`, `output_stores = ("beads", "agents", "primary")`, and omit `sase_block` from `bead.task_type_fields` so `sase bead work` executes the standard direct `#bd/work_task` worker cleanly (while still mixing `target_machine` into `request_fingerprint` and persisting `target_machine` in the ledger!).
5. **Agent-note ownership (`reactions.py`, `harvest.py`):**
   - Filter `reactions` (`accept`/`drop`/`redo`) and `harvest` to notes whose `dispatch_host == current_host` (or, for pre-upgrade notes with `dispatch_host is None`, `current_host == machines.default` and `note.request` exists in the local ledger).
   - Keep `unreviewed_hold` counting **all** `review`/`review_thin` notes across both hosts so Bryan's review queue remains globally bounded.
   - On `claim` (`bob agents bind -s claimed`), clear any leftover `⚠️ AGENT:` refusal row automatically so switching a refused task from `athena` to `apollo` cleans up without `athena` and `apollo` racing to write.
6. **Sync hygiene & conflict minimization:**
   - Stagger `bob_dispatch` ticks (e.g., `athena` vs `apollo` offset by 30s) or trigger `bob vault-sync -q` immediately after any tick with vault mutations (`anchored + claimed + rows_written + notes > 0`) to collapse the 5–15s `inotifywait` debounce window!
   - Remember: Agent Notes (`agents/2026/<bead>.md`) never collide across hosts because bead IDs are serialized by the shared GitHub `<project>--beads` sidecar repo.
   - `sase bob doctor` adds a `dispatch.machines` check verifying `current_host in configured`, `bob agents requests` v3, and (on `apollo`) that `sase.service` gateway is healthy.

---

### 5.5 Obsidian Visual & Interaction Polish (`bob-plugins`)

1. **Compact SASE Block Card (`plugins/bob-sase/src/069-card.js` + `styles.css`):**
   - Extend the shared fence twin (`020-task-fences-twin.js` & `080b-task-fences-twin.js`) to parse `sase[:<machine>]` and expose `fence.machine`.
   - Render a subtle, crisp **machine pill** in the card header right after the `< >` glyph:
     - Explicit non-default machine (e.g. `apollo`): tinted pill using its configured `agents.machines[].color` slot (`color-mix(in srgb, var(--color-purple) 14%, transparent)` — soft, legible in both light & dark themes).
     - Explicit default machine (`athena`): quiet muted pill (`athena` in `--text-muted` tint) so `apollo` tasks stand out visually without making `athena` tasks noisy.
     - Legacy bare ```` ```sase ````: omit pill (zero visual noise on existing tasks).
   - **Machine-only empty fence (```` ```sase:apollo\n``` ````):** omit `.bob-sase-body` completely so the card renders as one sleek single-line strip:
     ```text
     ╭─────────────────────────────────────────────────╮
     │ < >  [apollo]  ↳ bob-cli                        │
     ╰─────────────────────────────────────────────────╯
     ```
   - **Recipe fence (```` ```sase:apollo\n#research_swarm\n``` ````):**
     ```text
     ╭─────────────────────────────────────────────────╮
     │ < >  [apollo]  +bob-cli ↗  [Public]  #research_swarm │
     ╰─────────────────────────────────────────────────╯
     ```
   - **Click-to-switch machine (bonus delight):** Clicking the machine pill in Live Preview opens a tiny inline switcher (or cycles configured machines when 2 are configured) editing only the fence opener info string — making it effortless to redirect an Obsidian task from `athena` to `apollo` without opening Capture or hand-editing raw Markdown!
2. **Obsidian Agent Card & Multi-Gateway Answering (`plugins/bob-ledger-tools/src/142n-agent-card-model.js`, `142o-agent-gateway-model.js`, `271m-plugin-agent-gateway.js`):**
   - **Header metadata:** Surface `host` (`facts.host || facts.dispatchHost`) in the Agent Card header strip (`bob-cli-123 · apollo · Plan · Medium · Public`) and in the `Agents Dash` table; keep the inline task-line Agent Chip concise (add `host` to its hover tooltip and optionally a quiet `· apollo` suffix only for non-default hosts so you can tell at a glance where a running task lives!).
   - **Multi-gateway URL & credential map (`v2`):**
     - Resolve a note's gateway URL from `agents.machines` matching `facts.host || facts.dispatchHost`, falling back to `agent_card.gateway_url`.
     - Upgrade Obsidian's device-local storage (`bob-ledger-tools:sase-gateway-auth:v2`) from one credential object to a map keyed by normalized gateway URL (`{ version: 2, byUrl: { "https://athena...": {...}, "https://apollo...": {...} } }`), auto-migrating any existing `v1` credential transparently so `athena` stays paired!
     - Update the **Pair SASE gateway** command/modal to let Bryan pick which configured machine (`athena` or `apollo`) to pair, showing each machine's pairing status (`paired` / `unpaired`). When an `apollo` Agent Card opens on `needs_you`, it talks directly to `https://apollo.tail297af1.ts.net` using `apollo`'s bearer token!

---

### 5.6 Gate Answering & Notifications Across Surfaces

| Surface | `athena` Tasks | `apollo` Tasks (After This Feature) |
| --- | --- | --- |
| **Obsidian Agent Card** | Works today (`athena` gateway). | **Works cleanly** via `agents.machines[].gateway_url` + `v2` per-URL pairing. |
| **`sase tui` (on `athena`)** | Works today (local). | **Works today** via `dispatch.machines.apollo` federation (Agents tab + `RemoteAttention` modal). |
| **Telegram (`sase_athena2_bot`)** | Works today (`athena` `tg_outbound` + `telegram_receiver`). | **Follow-up required:** Add an `axe` remote-attention sync job on `athena` (calling existing `fetch_remote_attention_inventory` + `reconcile_remote_attention_inbox`) and add `RemoteAttention` formatting/callback routing to `sase-telegram` (`sase machine attention answer\|approve`). *Interim workaround if needed immediately:* configure a dedicated `sase_apollo_bot` in `sase_apollo.yml` or answer `apollo` gates in Obsidian / `sase tui`. |

---

## 6. Governing Decision Records & Required Updates

This design interacts with the following accepted `bob-cli` decision records:

- **`decisions:task-owned-sase-blocks`** *(partly superseded — record new decision)*: Extend Zone 3 direct SASE fences to allow an optional `:machine` qualifier on the info string (`sase:<slug>`), allow empty-bodied machine-qualified fences as valid `Present` blocks, and reject machine mismatches on `merge`.
- **`decisions:capture-edits-sase-blocks`** *(partly superseded — record new decision)*: Extend `%sase:` grammar to `%sase:<machine> [recipe]` (with bare `%sase: <recipe>` preserved as default machine), allow empty-recipe submit when `<machine>` is explicit, and bump `GRAMMAR_REVISION` to `53`.
- **`decisions:mac-capture-is-a-thin-client`** *(honored)*: Bob owns machine vocabulary, 3-tier accelerator calculation, `auto_apply` reparse proof, `SaseMachine` spans, and `SasePayloadSourceInfo` tail-marker bounds; Swift renders what Bob returns and never parses machine grammar.
- **`decisions:capture-keystrokes-have-latency-budgets`** *(honored)*: All machine completion, rewrite, and `%o:a` chaining logic is pure in-memory `O(|machines|)` over config with zero vault reads.
- **`decisions:task-tags-expand-unique-matches`** *(partly extended)*: Preserves TAGS catalog resolution; adds optional EOL lead chaining (` %sase:`) for `agent` when `≥ 2` machines are configured and no block exists, using `type_leads`-style `Backspace` peel.
- **`decisions:type-accelerators-claim-one-letter`** *(honored)*: Optional `agents.machines[].accelerator` follows the same explicit-claim precedence and underline contract.
- **`decisions:capture-tags-existing-tasks`** *(honored)*: Existing-task `@route+id %o:a` never reads vault files during completion and only chains `%sase:` when settled dry-run already proved `existing_sase_block == "absent"`.

---

## 7. Recommended Phased Implementation & Safe Rollout Order

**Critical rollout invariant:** Upgrade `bob-cli` and `sase-bob` on `athena` *before* writing any ```` ```sase:apollo ```` block into `~/bob`, because an older `bob-cli` ignores ```` ```sase:apollo ```` as an unrecognized fence and would report `sase_block: absent` on an `#agent` task — causing `athena` to execute it as a bare direct task!

### Phase 1 — `bob-cli` (Vault Format, Config, Contracts v3, Capture Grammar 53)
1. Parse and validate `agents.machines` in `config.rs`; update `writer_pin.rs` for multi-host authorization + per-task/per-note ownership (`wrong_machine`).
2. Extend `note_tasks/sase_blocks.rs` (and shared test vectors) for `sase[:<machine>]`, empty machine-qualified fences, `digest`/`intent_digest` hashing, `tidy`, `merge`, and signed-agent guards.
3. Bump `bob agents requests` to `schema_version: 3` (adding top-level `machines` and `sase_block.machine`); add sparse `dispatch_host` stamped by `bob agents bind -s claimed` and verified by `bob agents update -O dispatch`.
4. Extend capture grammar (`GRAMMAR_REVISION = 53`), `SpanKind::SaseMachine`, `SasePayloadSourceInfo` marker bounds, `sase_machine` completion with 3-tier accelerators, `%sa` → `%sase:` rewrite (when `≥ 2` machines), and `%o:a` → `%o:agent %sase:` EOL lead chaining.
5. Run `scripts/dev/bench_capture` before/after, `just check`, `just docs-check`, and wait for the daily release train (or install matching `bob` on `athena`, `apollo`, and Mac).

### Phase 2 — `sase-bob` (v3 Contract & Disjoint Multi-Host Dispatch)
1. Upgrade `BobClient` & `models.py` to `bob agents requests` `schema_version: 3` and `dispatch_host`.
2. Add shared `owner_of(request, machines)` partitioning across `intake`, `draft`, `claim`, `reactions`, `harvest`, and `scan --dry-run`; handle empty machine-only blocks as direct tasks; add `unknown_machine` refusal on the default host.
3. Add post-mutation `bob vault-sync -q` nudge (optional/guarded) and `dispatch.machines` check in `sase bob doctor`.
4. Deploy to `athena` first and verify `sase bob doctor` is green before enabling `apollo`.

### Phase 3 — `bob-mac-capture` (Thin-Client UI, `SasePayload`, & Menu Polish)
1. Update `SasePayload.swift` to use Bob's `tail_marker_start`/`tail_marker_end`, decode `SaseMachine` spans with palette colors, and render the `SASE MACHINES` completion card with underlined accelerators and `default` badge.
2. Wire `Backspace` lead peel and `gent` overtype handling for chained `%o:a` → `%o:agent %sase:`, preserve machine across `Shift-Return` fence promotion and `⇧⌘E`/`Tab` preloads, and gate `@route+id %o:a` chaining on settled `existing_sase_block == "absent"`.
3. Record genuine Phase 1 fixtures, run `Scripts/capture-perf-report`, and verify green macOS CI.

### Phase 4 — `bob-plugins` (Obsidian Cards & Multi-Gateway Pairing)
1. Update `020-task-fences-twin.js` / `080b-task-fences-twin.js` to match Phase 1 vectors; render machine pills, single-line empty machine cards, and click-to-switch in `bob-sase`.
2. Upgrade `bob-ledger-tools` Agent Card to show `host` / `dispatch_host`, resolve `agents.machines[].gateway_url` per host, and migrate device-local gateway credentials to `v2` (per-URL map) with machine selection in **Pair SASE gateway**.
3. Deploy via `bob plugins sync` and pair Obsidian on Mac with `apollo`'s gateway.

### Phase 5 — `chezmoi` Activation & Verification
1. Add `agents.machines` (`athena` default + `apollo`) to `dot_config/bob/config.yml` and enable `bob_dispatch` + `bob_sase` in `dot_config/sase/sase_apollo.yml`.
2. Run `sase bob doctor` on both `athena` and `apollo`, then E2E-test:
   - `%o:a` → `p` → `Return` (direct task on `apollo`)
   - `%o:a` → `p` → `#research_swarm` → `Return` (research swarm on `apollo`)
   - `%o:a` → `t` → `#plan` → `Return` (plan task on `athena`)
   - Obsidian Agent Card gate approval on an `apollo` `needs_you` task.

### Phase 6 — Separate Follow-Up Epic (`sase` + `sase-telegram`)
- Add an `axe` remote-attention sync job on `athena` + `RemoteAttention` delivery/callback handling in `sase-telegram` so `apollo` plan/question gates appear and can be answered in Bryan's single Telegram chat without requiring `sase tui` to stay open.
