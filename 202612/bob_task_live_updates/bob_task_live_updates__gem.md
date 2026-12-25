# Live Obsidian Task → `bob` Bead Mirroring & Fast Conflict-Free Agent Launches

**Bead:** `bob-cli-16u` (`sase_bob.md#^live-bob-task-bead-mirroring`)  
**Researcher:** `gem` (independent report)  
**Date:** 2026-12-25  
**Scope explored:** `bob-cli`, `sase-bob`, `sase`, `sase-core`, `bob-plugins`, `chezmoi`  
**Governing decisions consulted:** `decisions:servers-queue-note-writes`, `decisions:sync-merges-task-blocks`, `decisions:conflicts-stay-lit-until-answered`, `decisions:machine-owns-agent-request`, `decisions:task-owned-sase-blocks`, `decisions:task-todos-ask-but-never-block`, `decisions:review-is-read-from-the-agent`, `sase:decisions:live-bead-not-snapshot`, `sase:decisions:canceled-bead-stops-agents`

---

## 1. Executive Summary & Overall Verdict

**Verdict: Build it — this is a genuinely high-leverage feature, and its two halves (live task→bead mirroring and fast `#agent` launches) structurally unlock each other.**

Today, a Bob task and its `bob` bead **fork at draft time**. Once drafted, adding a requirement, clarifying a note, or attaching a screenshot in Obsidian never reaches the running agent; worse, making that same edit between `reserved` and `launched` actively penalizes Bryan by putting the request into `Held · task changed` (a 24-hour stall into manual triage). Meanwhile, launching an `#agent` task from the MacBook currently averages **~5.3 minutes** (and up to **~9.5 minutes** worst case), dominated by five stacked polling intervals — the single largest of which is **not** Git sync, but SASE's `bead_task_triage` sitting inside the 5-minute `checks` routine with no filesystem trigger on `approved_launch`.

The deepest architectural finding from reading all five repositories together is that **speeding up launches without modifying `bob-cli`'s Note Queue contract would re-introduce red conflict alarms in Obsidian**:

1. `bob-cli/src/native/note_queue/dispatch.rs` currently checks full `intent_digest` equality when delivering `AnchorTask` and `ClaimTask` on the enrolled Mac. If `athena` picks up `#agent` in 5 seconds and Bryan adds a clarifying note 2 seconds later on his Mac, `intent_digest` diverges and Note Queue **holds** the claim as a conflict (`The task was edited before athena's change arrived`).
2. **Live mirroring turns that conflict into a non-event.** Because post-arm body edits now propagate straight to the bead (and remind the running agent), `ClaimTask` no longer needs full-body `intent_digest` equality — only **launch-contract compatibility** (same `^block-id`, still open, still `#agent`, same `machine` owner, same `sase` block revision, no competing agent). Pair that with **local `^block-id` minting on the Mac at arm time** (eliminating `AnchorTask` for almost all dispatches) and **enabling `notes.servers: [athena, apollo]`** (currently still commented out in `chezmoi`), and launches drop from **~319s average to ~10–15s** with **zero new sync-conflict vectors**.

On the SASE side, the reminder machinery (`decisions:live-bead-not-snapshot`) is indeed ~80% built, **but inspecting the code revealed a critical latent bug**: `sase-bob` mutates beads with `bead_store_mutation(..., no_push=True)` followed by `publish_bead_claim()`, and **neither path calls `publish_changes()`**. As a result, bridge writes currently never write `~/.sase/bead_changes/signals/<bead>.json` for running agents on the same host! Fixing that, adding field-level diffs to `sase bead read`, and extending reminders cleanly to multi-agent topologies (research swarms and child-epic land agents) makes the loop genuinely airtight and pleasant to use.

---

## 2. Critique & Justified Requirement Adjustments

Bryan asked to critique the plan honestly and explicitly call out justified adjustments to the requirements. Taking *"Propagate all Obsidian task changes to corresponding bob task beads"* literally would introduce four subtle failure modes: historical audit mutation, privacy leaks, post-launch recipe drift, and agent reminder spam. Below are the **six concrete requirement adjustments** recommended.

| # | Original Wording / Implication | Recommended Adjustment | Justification (Code & Decision Evidence) |
|---|---|---|---|
| **A1** | *"Propagate **all** Obsidian task changes"* (unbounded in time) | **Mirror only while the bead is active/open** (`drafted` → `launched`, plus `held`/`revoked` and `sase bob claim` / `#bob(...)` runs). **Stop once terminal** (`review`, `review_thin`, `accepted`, `dropped`, `declined`, `failed`). | Mutating closed/accepted beads rewrites the historical record of what generation $N$ delivered and churns GitHub on old tasks. `bob agents redo` already re-reads the task fresh when drafting generation $N+1$. (Keep `late_links`'s 3-day post-end window for *bead-to-bead links only*, which are non-must-read graph edges.) |
| **A2** | *"all task changes"* (treating body edits and recipe/routing changes identically) | **Split changes into 4 categories**: (1) Scope/context edits mirror live; (2) `[-]` cancel stays with `CancelDesk`; (3) Pre-launch contract edits (`sase` block / machine / route) re-evaluate, while **post-launch `sase` block edits do not mutate the running bead's execution recipe**; (4) Exposure/privacy regressions (`private_sources` / Gmail on a public bead) **fail closed**. | Once a worker or swarm is running on `athena`, editing `%m:@xlarge` or `#plan` cannot retroactively change the live process, and overwriting `sase_block` / `sase_block_digest` breaks `block_reservation` and `$(...)` gate integrity. Moving a public-bead task under `body`/`cash`/`job`/`love` or adding an email link must **never** leak private text into a public bead store. |
| **A3** | *"all task changes"* (including generated backlinks and parent-note `agent_instructions`) | **Trigger live bead updates only on authored task changes** (task block, attachments, `origin: "authored"` relations, task move, `[x]` done). Do **not** fan out parent-note `agent_instructions` edits to all running beads, and treat `origin: "generated"` (`LINKED FROM` / `BLOCKS`) additions as silent bead-link-only updates. | Editing `dev.md`'s `agent_instructions` could simultaneously interrupt 10+ running agents with spurious recovery turns (`bob-cli/docs/agents.md` already specifies that a bead keeps the instructions it was drafted with; refresh them only if the task itself moves to a new parent note). Filtering `snapshot.relations` by `origin == "authored"` prevents unrelated mentions from other tasks from reminding a running agent. |
| **A4** | *"make launches happen as quickly as possible after `#agent` is added"* | **Use two-tier settling instead of universal `0s` settle:** `0s` settle for **explicit Bob arming gestures** (Task Card Delegate `d`, Tags `g`, Obsidian/Mac Capture, Google Keep), and **`15s` settle** (on a 5s tick) for **raw hand-typed `#agent`** in Obsidian. | When Bryan hand-types `#agent` on a task line and then hits Enter to type a ```` ```sase\n#plan\n``` ```` block over the next 8 seconds, launching at 1 second would start a `direct` worker before the recipe exists — and a `sase` block cannot be upgraded post-launch. Explicit gestures commit task + recipe together, so they safely launch in ~8–15s. |
| **A5** | *"without re-introducing sync conflicts"* | **Make enabling `notes.servers: [athena, apollo]` (from `bob-cli-13q`) a hard prerequisite**, plus mint `^block-id` on Mac and relax Note Queue `ClaimTask` checks to contract-only. | `chezmoi/home/dot_config/bob/config.yml:394` still has `notes.servers: [athena, apollo]` commented out. Speeding up dispatch before turning Note Queue on would guarantee direct-write collisions on task notes between MacBook and `athena`/`apollo`. |
| **A6** | *"These bead notes/updates should then be used to remind (not interrupt) the sase agent"* | **Update canonical bead fields in place (`title`, `bob_task`, `linked_tasks`, TODO line in `description`) and surface a computed cumulative diff in `sase bead read`** — rather than dumping patch notes onto the bead for every edit. Use notes only for new attachments and `[x]` done notices. | In-place canonical updates keep `sase bead show`, late-starting `.plan`/`.final` swarm members, and child epics reading one truthful `Bob Task` section. Computing the diff inside `sase-core` / `sase bead read` gives the running agent exact `+`/`-` visibility even across 4 rapid edits without cluttering the bead with patch notes. |

---

## 3. Current-State Forensics: Where the 5+ Minutes Actually Go

Inspecting the live configuration in `chezmoi`, `sase`, and `sase-bob` reveals six stacked latency hops between adding `#agent` on the MacBook and SASE spawning the worker process on `athena` or `apollo`:

| Hop | Current Implementation (Verified Source) | Min | Avg | Max | Root Cause |
|---|---|---|---|---|---|
| **1. Mac local edit → GitHub push** | `chezmoi/.../com.bbugyi.bob-vault-sync.plist` (`StartInterval: 60`) | 2s | **32s** | 62s | 60s LaunchAgent poll; no FSEvents watcher and no post-gesture sync trigger in Obsidian / `bob capture`. |
| **2. GitHub → Server pull** | `chezmoi/.../executable_bob_vault_sync_watch` (`inotifywait -t 15` + `sleep 5`) | 6s | **16s** | 23s | Unconditional `sleep 5` even when `inotifywait` exits `2` (timeout, no local writes) makes remote polling ~20s. |
| **3. Server pull → `bob_dispatch` sighting #1** | `sase-bob/.../default_config.yml` (`bob_dispatch.interval: 60`, no `fs` trigger) | 0s | **30s** | 60s | Blind 60s polling with no doorbell on vault updates. |
| **4. Settle wait (`settle_seconds: 60`)** | `sase-bob/.../ledger/rows.py:168` (`sightings >= 2 and spread >= 60`) | 60s | **90s** | 120s | **Hidden bug:** `interval == settle_seconds == 60` causes frequent `59.9s < 60` misses, adding a full second 60s tick! |
| **5. Intake → Draft → Claim → Grant** | `sase-bob/.../tick.py` (all run in one tick once settled) | 3s | **4s** | 6s | Already fast; queues `AnchorTask` + `ClaimTask` and writes grant to `approved_launch.sqlite`. |
| **6. Approved Launch grant → `sase bead work`** | `sase/.../default_config.yml:1680,1709` (`bead_task_triage` in `checks`, `interval: 300`) | 0s | **150s** | **300s** | **Single largest bottleneck (~47% of total latency):** waits up to 5 minutes for the slow `checks` routine! |
| **Total End-to-End** | | **~71s** | **~322s (~5.4m)** | **~571s (~9.5m)** | Observed in real life on `bob-cli-16u` itself (`created_at` 09:07:58 → launch 09:16:10 EST = **8m 12s**). |

*(Additionally, the reverse leg — `athena`'s Note Queue `ClaimTask` returning to the MacBook so the `🤖` chip appears in Obsidian — adds another 6–65s due to `sleep 5` on `athena` and the 60s LaunchAgent on Mac.)*

---

## 4. Pillar 1: Live Obsidian Task → `bob` Bead Mirroring

### 4.1 Change Routing Policy

Every active, non-terminal request with a bead in this host's dispatch ledger — covering **both `#agent` dispatches and `sase bob claim` / `#bob(...)` attached claims** — passes through one unified `mirror_sync` stage in `bob_dispatch`.

```mermaid
---
title: "Which Obsidian task changes mirror to a bob bead and remind the agent?"
accTitle: "Live Bob task change routing"
accDescr: "Four decisions route Obsidian task edits to stop mirroring, CancelDesk, fail-closed guards, silent link sync, or live bead mirroring with agent reminders."
config:
  flowchart:
    rankSpacing: 10
    nodeSpacing: 10
    wrappingWidth: 200
---
flowchart TD
  Q1{{"`**Bead active?**`"}}
  STOP["`**Stop mirroring**<br/>Redo rereads fresh`"]
  Q2{{"`**Task canceled?**`"}}
  CANCEL["`**CancelDesk**<br/>60s settle, stop agents`"]
  Q3{{"`**Contract or privacy?**`"}}
  GUARD["`**Fail closed**<br/>Re-check or warn`"]
  Q4{{"`**Authored edit?**`"}}
  SILENT["`**Silent link sync**<br/>Bead link only`"]
  MIRROR["`**Mirror to bead**<br/>Fields + signal`"]
  REMIND["`**Remind agent**<br/>Hook / stderr + diff`"]

  Q1 -->|No| STOP
  Q1 -->|Yes| Q2
  Q2 -->|Yes| CANCEL
  Q2 -->|No| Q3
  Q3 -->|Yes| GUARD
  Q3 -->|No| Q4
  Q4 -->|No| SILENT
  Q4 -->|Yes| MIRROR
  MIRROR ==>|"non-interrupting"| REMIND

  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3

  class Q1,Q2,Q3,Q4 decision
  class STOP,CANCEL,SILENT,MIRROR,REMIND outcome
  class GUARD risk
  class MIRROR proposed
  class REMIND proposed
```

*Caption: Route every detected change on a tracked Bob task through four guards so terminal history stays immutable, cancellations stop agents, privacy/contract drifts fail closed, generated backlinks stay quiet, and authored edits mirror live and remind the running agent.*

### 4.2 Detailed Change Matrix

| Obsidian Change | Pre-Launch (`reserved`–`launching`) | Post-Launch (`launched`, including plan/swarm/epic) | Bead Mutation (`origin="bridge"`) |
|---|---|---|---|
| **Title / reqs / notes / drawers / checklists / code / metadata / subtasks** | Update drafted bead in place; **no `task changed` hold!** | Debounce (`mirror_settle_seconds: 15`), update bead in place | `title`, `task_type_fields.bob_task` |
| **TODO markers added or resolved** | Update `description` TODO line + `bob_task` | Update `description` TODO line + `bob_task` | `description` (rebuilt deterministically from template + new `todo_count`), `bob_task` |
| **Attachments added / replaced / removed** | Upload new verified bytes; update `bob_task` + attachment note | Upload new verified bytes with monotonic labels; update `bob_task` + append clean attachment note | `bob_task` + note `"Attachments updated from the Bob task.\n\n@attachment:<label>"` |
| **Authored links (`Depends-On`, `LINKS:`, inline `[[task]]`)** | Update `linked_tasks` + bead links + copies | Update `linked_tasks` + bead links + copies (for non-bead linked tasks) | `task_type_fields.linked_tasks`, SASE links, copy note if needed |
| **Generated backlinks (`LINKED FROM`, `BLOCKS`) or linked-task lane/title change** | Add bead link; refresh `linked_tasks` silently | Add bead link only (**no** `linked_tasks` churn, **no** agent reminder); refresh `linked_tasks` opportunistically on next authored edit | SASE `derived` link only (`sase-core` already marks links non-must-read) |
| **Task moved (`bob task move`) within same visibility** | Follow via `agent_note.task`; update `Task:` header + `agent_instructions` if parent changed | Follow via `agent_note.task`; update `bob_task` header (+ `agent_instructions` if parent changed) | `bob_task`, optional `agent_instructions` |
| **Task moved into `private_sources` or gained Gmail link on a 🌐 public bead** | **Fail closed:** hold request (`private_source` / `gmail_private_required`), revoke unsubmitted grant, never update bead | **Fail closed:** pause mirroring for this bead, append safe non-leaking note (`"Mirror paused: task gained private content"`), set `mirror_warning` on Agent Note + 1 deduped notification | Safe warning note only — zero private bytes ever cross into the public store |
| **Task marked Done (`[x]`)** | Existing rule: drop request (`task closed`), cancel gate/grant | Existing rule: let agent finish, **plus** append one bridge note `"Task was marked done ([x]) in Bob."` so the agent notices without being killed | Bridge note only |
| **Task marked Canceled (`[-]`)** | Existing `CancelDesk` (60s + sync settle → cancel bead + drop) | Existing `CancelDesk` (60s + sync settle → cancel bead + stop agents); `mirror_sync` skips while `cancel_seen_at` is set | Handled by `CancelDesk` |
| **`sase` block edited** | Re-analyze block: if same destination/machine/visibility and no new `$(...)`, update bead's `sase_block` / `sase_block_digest` / `mode` / `size`; if machine changed, drop (`moved to <owner>`); if `$(...)` added or destination changed, hold cleanly | **Do not mutate** `sase_block`, `sase_block_digest`, `mode`, or `generation`. Optionally append one quiet note (`"Task sase recipe was edited after launch; redo to run with the new recipe."`) | Pre-launch only; post-launch immutable |

### 4.3 Eliminating `Held · task changed` via Two-Digest Separation

Today, `intake.py`, `draft.py`, and `launch_gate.py` all guard on full `intent_digest` equality, causing any note/requirement edit between reserve and launch to stall the request as `Held · task changed`. Replace that single digest with two explicit digests in the `sase-bob` ledger (schema v15):

1. **`contract_digest`** (structural launch contract): hashes `(machine.owner, sase_block.revision, requires_cmdsub_gate, destination.key, visibility, mode, size, research_linker, flags.gmail, flags.recurring, flags.prj_line, question_flag)`. Only a `contract_digest` mismatch ever holds, drops, or re-gates a pre-launch request.
2. **`mirror_digest`** (authored task content): hashes `(short_title, plain_bob_task, attachment_sha256_map, authored_relations_digest, todo_count, residence_header)`. Any `mirror_digest` change after `drafted` simply schedules a `mirror_sync` update!

*(Keep `bob`'s existing `intent_digest` intact for backward compatibility and anchor-twin disambiguation; `sase-bob` computes `contract_digest` from the v3 `AgentRequest` fields it already parses.)*

### 4.4 Stable Attachment Numbering & Incremental Sync

In `draft.py:_name_attachments`, attachments are numbered sequentially by kind (`image-1.png`, `image-2.png`) in document order. If Bryan inserts a new screenshot *above* an existing one after draft, naive re-rendering would swap `image-1.png` and `image-2.png`, conflicting with previously uploaded bead attachments!

**Solution:** Add a `mirror_attachments(request_id, sha256, kind, ext, label, uploaded_at)` table to `dispatch.sqlite`.
- Existing content hashes **always keep their assigned label** (passed via `render_task_mirror(..., attachment_labels=...)`, which `mirror.py` already supports!).
- New content hashes get the next monotonic `<kind>-<max+1>.<ext>` label, are exported via `bob agents requests -t <loc> -a <idx> -e <digest>`, verified, uploaded to the bead's attachment store (same audience), and attached via one clean bridge note before `bob_task` is updated in the same commit.
- Removed embeds simply leave `bob_task`; earlier uploaded attachments remain safely archived on their original note.

### 4.5 Unlocking Bridge-Mutable `task_type_fields` in `sase` & `sase-core`

- **Rust `sase-core` already supports `task_type_fields` updates** (`crates/sase_core/src/bead/mutation/notes_update.rs:669`, `events/reduction.rs:713`) and already classifies them in `unread_bead_changes` (`changes/unread.rs:204`).
- **Python `sase`** currently blocks them in `sase/src/sase/bead/_project_mutations_crud.py:333` (`_validate_flag_threshold_field_update`), which hardcodes `flag`'s `remove_by_date` and `remove_by_release`.
- **Clean generalization:** Add an optional `mutable_by: ["bridge"]` (or `mutable: true`) attribute to field specs in `TaskTypeSpecWire` (default immutable):
  - `flag` marks `remove_by_date` and `remove_by_release` mutable by `["human", "host", "bridge"]`.
  - `bob` marks `bob_task`, `linked_tasks`, and `agent_instructions` mutable by `["bridge"]` (and pre-launch `sase_block` / `sase_block_digest` / `mode` if pre-launch recipe updates are enabled, only while bead status is `open`).
  - Identity fields (`request_digest`, `generation`, `question`) stay **strictly immutable**.
- Every bridge update runs the existing privacy leak check (`leaks_links` + `bob_field_problems`) *before* committing, commits with `bead_event_origin("bridge")`, pushes via `_publish()`, and **immediately publishes the local change signal** (fixing Gap 1 below).

### 4.6 Cheap Batch Vault Inspection in `bob-cli`

Today `cancel.py` calls `bob agents requests --task <locator>` once per active request on every tick (spawning $N$ `bob` processes that each reload the vault). When `bob_dispatch` moves to a 5-second `fs`-triggered fast lane and also runs `mirror_sync`, spawning 15 subprocesses per vault edit is wasteful.

**Upgrade:** Add a batch flag to `bob agents requests` — e.g. `bob agents requests --tasks-stdin -f json` (or `--active-agents`, returning `requests[]` for every non-terminal agent note's bound task plus all live `#agent` tasks in **one** `VaultReadCache` pass!). That drops tick vault-read cost from $O(N)$ subprocesses to **1 subprocess (~50–80ms total)** and opens a project's SASE bead store **only** when a task's `mirror_digest` actually changed.

---

## 5. Pillar 2: Fast `#agent` Launches Without Re-Introducing Sync Conflicts

### 5.1 Why Naive Speedup Re-Introduces Conflicts (The 4 Conflict Vectors)

Before optimizing latency, we must respect every invariant established in `bob-cli-13q` (`decisions:servers-queue-note-writes` and `decisions:sync-merges-task-blocks`):

1. **Vector 1 — Direct server writes to task notes:** `chezmoi/home/dot_config/bob/config.yml:394` still has `notes.servers: [athena, apollo]` commented out. Enabling fast dispatch before enrolling the Mac and activating `notes.servers` would recreate the exact multi-writer collisions `bob-cli-13q` eliminated.
   - **Fix:** Complete the 5-step Note Queue rollout (`bob vault-sync enroll` on Mac → uncomment `notes.servers: [athena, apollo]` everywhere) as **Phase 0**.
2. **Vector 2 — Note Queue `Held` conflicts when Bryan edits right after arming:** In `bob-cli/src/native/note_queue/dispatch.rs:351,424,565`, both `AnchorTask` (via `twin(..., intent_digest)`) and `ClaimTask` (via `check_intent(..., intent_digest)`) **reject and hold** a queued claim if Bryan adds even a single note bullet before the Mac pulls `athena`'s queued claim! Faster launches shrink the window to seconds — meaning Bryan is *far more likely* to still have the note open and add one more thought right after arming!
   - **Fix A (Eliminate `AnchorTask`):** Mint the task's `^block-id` **locally on the Mac** at arm time in every Bob-owned arming path (`bob capture`, Task Card Delegate `d`, Task Card Tags `g`, `bob-sase`), and let `bob vault-sync` on the enrolled Mac anchor any quiet (>3s unmodified) id-less `#agent` task before pushing. Then `athena` receives an already-anchored `path#^id` and never queues `AnchorTask`.
   - **Fix B (Contract-scoped `ClaimTask` delivery):** Update `ClaimTask` in `bob-cli/src/native/note_queue/dispatch.rs` (additive optional field `sase_block_revision` or `ClaimTask` v2) so that when the task is found by `^block-id`:
     - Keep strict checks on: task open, `#agent` still present on line (unless already linked to this claim), same `machine` owner (`check_owner`), same `sase_block` revision, and `linked == claim.replaces`.
     - **Drop full-body `intent_digest` rejection** when those contract checks pass! `link_agent(...)` applies the claim cleanly on top of Bryan's new notes/requirements without creating a conflict, and the next push mirrors Bryan's new notes straight to the bead. Because `note_queue/projection.rs` calls the exact same `operation::plan()`, projected server reads stay 100% consistent automatically.
3. **Vector 3 — Launching mid-keystroke while hand-typing `#agent` + `sase` block:**
   - **Fix:** Separate **explicit Bob gestures** (immediate Mac push + authenticated nudge → `0s` settle) from **raw hand-typed `#agent`** (local Mac debounce of ~5–8s quietness + server `settle_seconds: 15` on a 5s tick → 15–20s settle, plenty of time to finish typing a `sase` block).
4. **Vector 4 — Concurrent Git / Obsidian buffer reloads:**
   - **Fix:** Every `bob vault-sync` continues to serialize through `bob_sync.lock`, preserve the 3s emptied-note grace period, and rely on `bob-plugins`'s `182-reload-history.js` (which keeps external reloads out of undo history). Pushing Mac → GitHub never rewrites files on disk; only incoming Note Queue deliveries touch a task note, and only when the file isn't mid-save.

### 5.2 Architecture Comparison for Cutting Launch Latency

| Approach | Typical Launch Latency | Sync-Conflict Risk | Architectural Fit | Verdict |
|---|---|---|---|---|
| **1. Fast Blind Polling Everywhere** (Mac 10s, Linux 5s, dispatch 10s, `checks` 15s) | ~30–45s | Low (with Note Queue) | Poor: constant GitHub SSH/API churn from 3 hosts + runs heavy `bead_task_triage` every 15s. | Rejected |
| **2. Direct HTTP/RPC Bypass** (Mac sends task payload straight to `sase_gateway`, bypassing Git) | ~3–6s | **High** (split-brain!) | Breaks `sase-bob` ownership boundary ("reads vault only through `bob`"), duplicates attachment/privacy/routing over HTTP, fails if Git push lags. | Rejected |
| **3. Event-Driven Git + Hint-Only Doorbell Pipeline** (Git + Note Queue remain sole data plane; fs triggers + optional HTTPS wakeup remove every idle wait) | **~10–15s** (gestures)<br>**~25–30s** (hand-typed) | **Zero new vectors** (Mac remains sole note writer; fails gracefully to normal Git sync when offline) | **Ideal:** reuses existing `bob_sync.lock`, Note Queue, AXE `provider: fs` doorbells, and existing paired `sase_gateway` tokens! | **Recommended** |

### 5.3 The Event-Driven Git + Doorbell Pipeline

```mermaid
---
title: "How does event-driven dispatch cut launch latency without sync conflicts?"
accTitle: "Fast conflict-free Bob dispatch pipeline"
accDescr: "Mac mints block IDs locally, pushes via Git, and sends an optional gateway nudge. The server pulls, queues ClaimTask in Note Queue, and rings the approved-launch doorbell."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 40
    wrappingWidth: 190
---
flowchart TB
  subgraph MAC["MacBook (sole note writer)"]
    direction TB
    ARM["`**Arm #agent**<br/>Mint block ID`"]
    MPUSH["`**vault-sync**<br/>Commit and push`"]
    DELIVER["`**Note Queue**<br/>Apply claim safely`"]
    ARM -->|"gesture"| MPUSH
  end

  REPO["`**Git Remote + Note Queue**<br/>Sole data plane`"]

  subgraph SRV["Owning Server (athena / apollo)"]
    direction TB
    SPULL["`**sync watch**<br/>Pull, ring bell`"]
    DISP["`**bob_dispatch**<br/>5s fs: draft, grant`"]
    ADMIT["`**approved_launch**<br/>5s fs: launch`"]
    SPULL -->|"vault doorbell"| DISP
    DISP ==>|"launch doorbell"| ADMIT
  end

  MPUSH -->|"push"| REPO
  MPUSH -.->|"optional nudge"| SPULL
  REPO -->|"pull"| SPULL
  DISP -->|"enqueue"| REPO
  REPO -->|"next pull"| DELIVER

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3

  class ARM,MPUSH,DELIVER focus
  class REPO muted
  class SPULL,DISP,ADMIT outcome
  class DELIVER proposed

  style MAC fill:none,stroke:#3B78C2
  style SRV fill:none,stroke:#2E7D4F
```

*Caption: Keep Git and the Note Queue as the sole data plane while eliminating all five idle polling waits through local block-ID minting, debounced Mac sync, optional hint-only HTTPS wakeups, and 5-second SASE filesystem doorbells.*

**Six concrete changes that eliminate every idle wait:**

1. **Split `approved_launch` admission out of the 5-minute `checks` routine (`sase`):**
   - Today `bead_task_triage` runs inside `checks` (`interval: 300`).
   - Add a dedicated fast job `bead_approved_launch` in a 5-second AXE routine (matching `telegram`'s `interval: 5` + `provider: fs` pattern in `sase_athena.yml`), triggered by `~/.sase/approved_launch/doorbell` with `max_quiet: "5m"` backstop.
   - `sase.bead.approved_launch.grant()` (and `resume()`) touches `approved_launch/doorbell`.
   - `bead_approved_launch` acquires the same TaskTriage file lock (exiting `busy` cleanly if `bead_task_triage` holds it) and loads bead stores **only for projects that have active grants** (instead of all enabled projects!).
   - **Latency saved: 0–300s (avg 150s) → 1–5s!**
2. **Convert `bob_dispatch` to a 5-second `fs`-triggered routine (`sase-bob` + `chezmoi`):**
   - Change `bob_dispatch` from blind `interval: 60` to `interval: 5` with `trigger: provider: fs` watching `bob_sase/vault_changed.doorbell` (plus `max_quiet: "60s"` backstop for harvest/timeouts — `sase`'s `chop_policy_snapshots.py:139` already supports both relative `$SASE_HOME` paths and `~` paths!).
   - **Latency saved: 0–60s (avg 30s) → 1–5s!**
3. **Fix `executable_bob_vault_sync_watch` on `athena` and `apollo` (`chezmoi` + `bob-cli`):**
   - Only run the local debounce `sleep` when `inotifywait` exits `0` (local write); on exit `2` (remote poll timeout) or on a wake-file event (`$XDG_RUNTIME_DIR/bob_vault_sync.nudge`), run `bob vault-sync -q` with **0s sleep**! Use a 1s debounce for `.bob/note-queue/` and `agents/` local writes so server→Mac claims push right away.
   - Whenever `bob vault-sync` advances `HEAD` from `origin/master` (or pulls new commits), have `bob vault-sync` (or the wrapper script checking `git rev-parse HEAD` before/after) touch `~/.sase/bob_sase/vault_changed.doorbell`.
   - **Latency saved: ~15s → 1–2s (with nudge) or ~7s avg (without nudge)!**
4. **Add a lightweight MacBook watcher + post-gesture sync trigger (`bob-cli` + `bob-plugins` + `chezmoi`):**
   - Replace/supplement Mac's 60s `StartInterval` LaunchAgent with a clean debounced macOS FSEvents watcher (`bob vault-sync watch` or a small `fswatch`/launchd helper with a 60s backstop): debounces ordinary `.md` edits by **5s** of quietness (so typing never triggers mid-sentence commits), and triggers immediately (**0s debounce**) when invoked explicitly by `bob capture` (`%o:agent`), Bob Mac Capture, or Obsidian Delegate `d` / Tags `g`.
   - **Latency saved: 0–60s (avg 30s) → 2s (gestures) / 6s (hand-typed)!**
5. **Optional hint-only Tailnet Gateway Nudge (`sase-core/crates/sase_gateway` + `bob-cli` / `bob-plugins`):**
   - Add one tiny authenticated route to `sase_gateway`: `POST /api/v1/bob/nudge` accepting `{"schema_version": 1, "sha": "<commit>", "armed_locators": ["path#^id"]}` (zero vault text!).
   - On receipt, the gateway touches `$XDG_RUNTIME_DIR/bob_vault_sync.nudge` (waking `bob_vault_sync_watch` in <10ms!) and records any `armed_locators` + `sha` in `~/.sase/bob_sase/armed_nudges.json` (short TTL, e.g. 120s).
   - Mac already holds `agents.machines[].gateway_url` (`https://athena.tail297af1.ts.net`, `https://apollo.tail297af1.ts.net`) and a paired gateway bearer token (`agent_card.gateway_answers: true`). After a Mac push that armed `#agent` (or edited an agent-linked task!), Mac sends a fire-and-forget nudge (2s timeout) to that task's owning machine's `gateway_url`.
   - **Fail-safe:** If Tailscale/gateway is unreachable, Mac simply ignores the nudge error; normal Git sync + `settle_seconds: 15` completes reliably ~15s later.
6. **Two-tier settling (`sase-bob`):**
   - Lower default `dispatch.settle_seconds` from `60` to `15` (on a 5s tick, so hand-typed `#agent` reliably settles in 15–20s — never 120s!).
   - If a task's `(locator, current_HEAD_sha)` matches a fresh authenticated entry in `armed_nudges.json` (and already has a `^block-id`), allow **immediate 0s settle**!

### 5.4 Before vs. After Latency Budget

| Path | Before (Avg / Max) | After — Explicit Gesture (Avg / Max) | After — Hand-Typed `#agent` (Avg / Max) |
|---|---|---|---|
| Mac → GitHub | 32s / 62s | 2s / 3s | 7s / 10s |
| GitHub → Server pull | 16s / 23s | 2s / 4s *(nudge)* | 2s / 4s *(nudge)* or 8s *(poll)* |
| `bob_dispatch` wake | 30s / 60s | 2s / 5s | 2s / 5s |
| Settle wait | 90s / 120s | **0s / 0s** | 15s / 20s |
| Draft + Claim + Grant | 4s / 6s | 3s / 5s | 3s / 5s |
| `approved_launch` wake | 150s / 300s | 2s / 5s | 2s / 5s |
| **Total to Launch** | **~322s (5.4m) / ~571s (9.5m)** | **~11s / ~22s** | **~31s / ~49s** |

---

## 6. Pillar 3: Reminding (Not Interrupting) the SASE Agent — Code Audit & 6 Objective Improvements

Auditing `sase/src/sase/bead/changes/`, `sase/src/sase/finalizers/bead_change_recovery.py`, `sase/src/sase/llm_provider/_claude_bead_change_hook.py`, and `sase-core/crates/sase_core/src/bead/changes/` confirms that SASE's live-bead infrastructure is remarkably well-architected (`bridge` origin is already classified as must-read and rendered as `"the user"`, Claude has a stdlib-only `PostToolUse` hook, all providers get `sase` CLI stderr reminders and end-of-turn refusal gates plus one bounded recovery turn, and `delivery.py` tracks `Saved → Shown → Read`).

However, inspecting the actual code uncovered **six concrete, objectively valuable improvements**:

### Improvement 1 (Critical Bug Fix): Publish Change Signals on `sase-bob` Machine-Store Writes
- **Verified gap:** `sase-bob/src/bob_sase/sase_api.py` runs `bead_store_mutation(..., no_push=True)` and pushes via `_publish()` → `publish_bead_claim()`. In `sase/src/sase/bead/cli_common.py:433`, `publish_changes()` runs *only* when `not no_push`, and `publish_bead_claim()` (`sase/src/sase/bead/sync.py:78`) never calls `publish_changes()`.
- **Consequence:** Live updates written by `sase-bob` never reach `~/.sase/bead_changes/signals/<bead>.json` for agents running on the same host until an unrelated `sidecar_auto_sync` happens to pull (30s–5m) or until the agent reaches end-of-turn `start_finishing`!
- **Fix:** Call `sase.bead.changes.signals.publish_changes(beads_dir, [bead_id])` after `_publish()` in `sase-bob/src/bob_sase/sase_api.py` (or centrally inside `sase`'s `publish_bead_claim()` so every machine writer gets it automatically).

### Improvement 2 (High Agent-UX Impact): Per-Key Field Names & Cumulative Diff in `sase bead read`
- **Verified gap:** `sase-core/crates/sase_core/src/bead/changes/unread.rs:204` collapses all section-field changes into `"task_type_fields"`, which `sase/src/sase/bead/changes/render.py:11` renders as `~ task type fields edited`. When the agent obeys the reminder and runs `sase bead read`, it receives the entire `Bob Task` block with **no diff** showing what changed since its last read.
- **Fix:**
  1. In `sase-core` (`unread.rs`), report changed keys individually when `task_type_fields` changes (e.g. `task_type_fields.bob_task`, `task_type_fields.linked_tasks`, `task_type_fields.agent_instructions`), and map them in `render.py` to human labels (`~ Bob Task edited`, `~ Linked Tasks edited`, `~ Instructions edited`).
  2. In `sase-core` / `sase bead read` (`cli_show_batch_render.py:262`), replay the issue state at the session's `seen` event set (already available right inside `unread_changes_from_streams`!) and render a compact unified/line-level diff under **`Changed since your last read`** for `title`, `bob_task`, `linked_tasks`, and `agent_instructions` (capped cleanly, e.g. ≤ 60 diff lines, with full canonical `Bob Task` printed right below). Multiple rapid edits between reads collapse into **one clean cumulative diff**.

### Improvement 3 (Coverage Gap): Multi-Agent Topologies (Research Swarms & Child Epics)
- **Verified gap:**
  - **Research swarms** (`sase/src/sase/bead/work_env.py:134–156`): Only the bead owner (`.plan` when `plan=true`, else `.final`) gets `SASE_BEAD_ID`. Researchers (`.gem`, `.cld`, `.cdx`, `.grk`) and `.final` (in planning swarms) receive `bob_task` statically inlined at launch and never receive reminders if Bryan clarifies the task mid-research.
  - **Child epics** (`sase/src/sase/assigned_bead.py:29`): Phase workers (`bob-cli-16u.1.1`) and the land agent (`bob-cli-16u.1`) resolve `SASE_PHASE_BEAD_ID` / `SASE_EPIC_BEAD_ID` and never watch their sponsoring `bob` bead (`bob-cli-16u`).
- **Fix (carefully scoped to avoid over-triggering):**
  - **Mandatory ancestor watch on child-epic `land` agents:** When a `plan`/epic bead's `parent_id` is a `bob` task bead (delegated parent close), `land` tracks changes on *both* its epic bead and the sponsoring `bob` bead before closing/returning the sponsoring bead.
  - **Advisory-only reminders for swarm researchers & phase workers:** When a worker has `SASE_LAUNCH_BEAD_ID` (already stamped on every swarm member and child-epic worker for cancel-stops-agents!) that differs from `assigned_bead_id`, check `signals/<launch_bead>.json` for unread changes and surface a single concise **advisory** reminder (`◈ SPONSOR BEAD UPDATED · bob-cli-16u · run sase bead read bob-cli-16u ...`) via the Claude `PostToolUse` hook and `sase` CLI stderr — **without** forcing blocking recovery turns on parallel researchers or phase workers!

### Improvement 4 (Provider Honesty): Non-Claude Reminder Reach
- **Verified gap:** `_claude_bead_change_hook.py` is wired only in Claude Code (`_claude_helper_channel.py`). Codex, AGY/Gemini, Qwen, and OpenCode currently see reminders only on `sase` CLI invocations (stderr) and at `sase final` / `settle_bead_changes`.
- **Recommendation:**
  - Verify that the *outer* `sase tool run` process (not the inner `SASE_TOOL_RUN_ID` child) emits stderr reminders right after `just check` finishes — giving non-Claude coding agents natural mid-turn checkpoints.
  - Keep `bead_change_reminder.py` + `sase final` refusal + `settle_bead_changes` as the universal provider-agnostic safety net, and plug the existing stdlib-only hook script into any other provider CLI as soon as that CLI exposes a `PostToolUse`-equivalent hook.

### Improvement 5 (Rollout Gate): Promote `bead.changes.enforcement` from `observe` to `enforce`
- **Verified gap:** `sase/src/sase/default_config.yml:2417` ships `bead.changes.enforcement: observe`, and `chezmoi` leaves it unset on `athena` and `apollo`. Right now an agent that ignores an Obsidian edit even after its recovery turn still lands and closes the bead.
- **Recommendation:** Keep `observe` during the first week of live Bob mirroring to validate zero false positives in `~/.sase/logs/bead_changes.jsonl`, then flip `bead.changes.enforcement: enforce` on `athena` and `apollo`.

### Improvement 6 (Intuitive & Beautiful Obsidian UX): Calm, Closed-Loop Visual Feedback
Right now, editing a delegated task in Obsidian feels like dropping a letter into a black box. Making the loop feel effortless and trustworthy takes only lightweight, conflict-free additions on the **server-owned** Agent Note (`agents/2026/<bead>.md`) and Obsidian's existing **Agent Card**:

1. **Sparse mirror delivery keys on the Agent Note (`bob-cli` + `sase-bob`):**
   - `mirror_synced_at`: RFC 3339 instant of the last post-draft task update mirrored to the bead.
   - `mirror_delivery`: `synced` (saved on bead) → `shown` (agent reminded) → `read` (agent read it!), populated by `sase-bob` harvest from SASE's existing `load_bead_delivery()` (`sase/src/sase/bead/changes/delivery.py`)!
   - `mirror_warning`: inert ≤ 60-char warning only when an edit could not mirror (e.g. `private content on public bead` or `missing attachment`), cleared automatically once fixed.
   - One crisp Agent Note timeline row per synced update: `- *YYYY-MM-DD HH:MM* — task updated · mirrored to bead` (never quoting raw vault text).
2. **Calm Obsidian display (`bob-plugins` — `bob-ledger-tools`):**
   - **Task line stays uncluttered at rest:** Keep the existing chip (`● Running on athena · 8m`). Show a subtle transient suffix only while an update is unread (`· ↻ update sent`, muted) or if `mirror_warning` is set (`· ⚠ sync paused`, amber); once `mirror_delivery: read`, clear the suffix quietly so the task line returns to calm rest (tooltip still shows `Task updated 09:12 · read by agent 09:13`).
   - **Agent Card shows full provenance:** One clean status row right under the callout: `Task mirror · synced 09:12 · read by agent 09:13` (or `waiting for agent to read`).
   - **Optimistic arming pulse + fast Mac return pull:** When Bryan confirms Delegate `d` or Capture `%o:agent`, Obsidian shows an ephemeral in-memory `syncing…` state on the `#agent @athena` capsule while the Mac push runs, and Mac schedules one lightweight follow-up `bob vault-sync -q` ~12 seconds after arming so the queued `ClaimTask` lands and flips `#agent` into `🤖 <bead> · ◌ Queued` / `● Running` automatically — no waiting 60 seconds to see if it worked!

---

## 7. Recommended Solution & Phased Rollout

Execute in **four small, independently verifiable phases** so each phase delivers immediate value and can be validated before the next unlocks:

### Phase 0: Prerequisite Rollout (`chezmoi` + MacBook)
- Enroll the MacBook (`bob vault-sync enroll`, two `bob vault-sync` cycles) and uncomment `notes.servers: [athena, apollo]` in `chezmoi/home/dot_config/bob/config.yml` per `bob-cli/docs/vault-git-sync.md`.
- **Gate:** Confirm `bob vault-sync status` shows `enrolled` Mac and `pending: 0` on all three hosts after a test claim.

### Phase 1: Fast Conflict-Free Launches (`bob-cli`, `sase`, `sase-core`, `sase-bob`, `bob-plugins`, `chezmoi`)
1. **`sase`:** Extract `bead_approved_launch` into a 5-second `fs`-triggered routine watching `approved_launch/doorbell` (touched by `grant()`/`resume()`), sharing the TaskTriage lock and loading only granted projects' stores. *(Cuts avg launch time from ~5.4m to ~2.9m on its own!)*
2. **`bob-cli` + `bob-plugins`:** Mint `^block-id` locally on Mac when arming `#agent` (Capture, Delegate `d`, Tags `g`, and quiet-file pre-push anchor on enrolled Mac); update `note_queue/dispatch.rs` `ClaimTask` delivery to verify contract invariants (`^block-id`, open, `#agent`, `machine`, `sase_block` revision, `replaces`) instead of rejecting on body-only `intent_digest` edits.
3. **`chezmoi` + `bob-cli` + `sase-core` (`sase_gateway`) + `sase-bob`:**
   - Remove `sleep 5` on timeout in `executable_bob_vault_sync_watch`; add wake-file watch + `vault_changed.doorbell` touch on remote pull.
   - Move `bob_dispatch` to `interval: 5` + `fs` trigger on `vault_changed.doorbell` (`max_quiet: "60s"`), default `settle_seconds: 15`.
   - Add Mac debounced FSEvents sync watcher + immediate push on arming gestures + one ~12s follow-up pull.
   - Add hint-only `POST /api/v1/bob/nudge` to `sase_gateway` for instant server pull + authenticated `0s` settle on explicit arming gestures (gracefully falling back to normal Git + 15s settle when offline).
- **Gate:** End-to-end test: arm `#agent` on MacBook, edit a note on that same task 3 seconds later → zero Note Queue conflicts, worker launches in **< 20s**, and `🤖 <bead>` lands back in Obsidian cleanly with the edited note intact.

### Phase 2: Live Task → `bob` Bead Mirroring & Signal Fix (`sase-core`, `sase`, `bob-cli`, `sase-bob`)
1. **`sase` + `sase-core`:**
   - Add declarative `mutable_by` on `TaskTypeSpecWire` fields (`bob`: `bob_task`, `linked_tasks`, `agent_instructions` mutable by `bridge`; `flag`: threshold fields).
   - **Fix `publish_changes()` signal bug** in `publish_bead_claim()` / `sase-bob`'s `sase_api.py`.
   - Emit per-key `task_type_fields.<key>` names in `unread_bead_changes` and render a compact cumulative before→after diff under `Changed since your last read` in `sase bead read`.
2. **`bob-cli`:** Add batch `bob agents requests --tasks-stdin` (or `--active-agents`) so `sase-bob` inspects all active tasks in one vault read.
3. **`sase-bob`:**
   - Split `contract_digest` vs `mirror_digest` (schema v15) and add `mirror_attachments` monotonic label table.
   - Add `mirror_sync` tick stage (subsuming `late_links` for active beads, filtering `origin == "authored"` vs `"generated"`, debouncing edits by `mirror_settle_seconds: 15`, failing closed on privacy/exposure regressions, and posting a bridge note on mid-run `[x]` done).
   - Remove pre-launch `Held · task changed` for body-only edits (update bead in place instead).
- **Gate:** Real-binary E2E drill (`sase-bob/tests/e2e/`): edit title, add requirement, add screenshot, add authored link, and add unrelated backlink while agent runs → verify bead updates in place, signal publishes immediately, `sase bead read` displays exact diff, unrelated backlink triggers no reminder, and moving task into `private_sources` fails closed without leaking to a public bead.

### Phase 3: Multi-Agent Reminders, Enforcement & Obsidian Delivery Polish (`sase`, `bob-cli`, `sase-bob`, `bob-plugins`, `chezmoi`)
1. **`sase`:** Add mandatory sponsoring-bead watch for child-epic `land` agents and non-blocking advisory reminders on `SASE_LAUNCH_BEAD_ID` for swarm researchers and phase workers.
2. **`bob-cli` + `sase-bob` + `bob-plugins`:** Add sparse `mirror_synced_at`, `mirror_delivery`, and `mirror_warning` fields on Agent Notes; surface calm delivery state in the Agent Card and transient chip suffix.
3. **`chezmoi`:** After inspecting `~/.sase/logs/bead_changes.jsonl` for one week with zero false `would_fail` entries, promote `bead.changes.enforcement: enforce` on `athena` and `apollo`.

---

## 8. Key Repository Touchpoints

| Repository | Responsibility in This Design |
|---|---|
| **`bob-cli`** | Local `^block-id` minting on arming; contract-scoped `ClaimTask` delivery in `src/native/note_queue/dispatch.rs`; batch `bob agents requests` read; sparse Agent Note mirror delivery keys (`mirror_synced_at`, `mirror_delivery`, `mirror_warning`); Mac debounced `vault-sync watch` + doorbell touch. |
| **`sase-core`** | `mutable_by` on `TaskTypeSpecWire`; per-key `task_type_fields.<key>` and cumulative diff computation in `bead/changes/unread.rs`; hint-only `POST /api/v1/bob/nudge` route in `sase_gateway`. |
| **`sase`** | Honor `mutable_by` in `_project_mutations_crud.py`; call `publish_changes()` on `publish_bead_claim()`; render field diffs in `sase bead read`; split fast `fs`-triggered `bead_approved_launch` job out of `checks`; ancestor watch on `land` + advisory `SASE_LAUNCH_BEAD_ID` reminders. |
| **`sase-bob`** | `contract_digest` vs `mirror_digest` + `mirror_attachments` ledger schema; `mirror_sync` stage (replacing hourly `late_links` for active beads, pre-launch in-place updates, fail-closed privacy guards, `[x]` bridge note, delivery status harvest); 5s `fs`-triggered `bob_dispatch` + two-tier settle (`0s` nudged / `15s` default). |
| **`bob-plugins`** | Mint `^block-id` on Delegate `d` / Tags `g` + trigger Mac sync & follow-up pull; optimistic arming state; calm Agent Card mirror delivery row and transient chip indicator. |
| **`chezmoi`** | Uncomment `notes.servers: [athena, apollo]` after Mac enrollment; remove `sleep 5` on timeout in `executable_bob_vault_sync_watch` + add nudge watch; Mac watcher launchd config; enable `bead.changes.enforcement: enforce` in Phase 3. |

---

*Mermaid rendering verification: both figures rendered cleanly via `@mermaid-js/mermaid-cli@12.0.0` under the PDF-mirroring neutral config and visually inspected via PNG (`Figure 1`: 689.2 × 1156 px, fit 77.2%; `Figure 2`: 803.2 × 1110 px, fit 80.4%).*
