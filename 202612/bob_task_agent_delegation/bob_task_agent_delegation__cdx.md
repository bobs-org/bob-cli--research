# Bob tasks as a deliberate, observable interface to SASE

Independent research by **cdx**, 2026-12-15. This report was developed without reading or consulting the other members of the `research.9d` swarm or their reports. It is a design recommendation, not an implementation or an approved SASE plan. Commands, fields, and UI marked **proposed** do not exist today.

## Judgment

**This is a good idea, provided it is designed as delegation with a return path, rather than as two task trackers synchronizing checkboxes.** Bob is where you decide what matters; SASE already knows how to execute, recover, preserve artifacts, and report work. The useful new capability is a durable relationship between your intention, a particular execution request, the agents that handled it, and the resulting evidence.

I recommend **one new integration repository, `bobs-org/bob-sase`**, alongside focused changes to existing Bob and SASE repositories. Make it a SASE plugin and adapter, not a new agent runtime. Put generic dispatch eligibility, durable execution requests, and completion contracts in SASE's shared backend; put vault parsing and mutation in bob-cli; put the task-facing interaction in existing bob-plugins. A second integration daemon framework, a separate Obsidian plugin repository, and a new task database would add little value.

The most consequential requirement adjustment is this: **a bare `#sase` tag should initially identify a delegation candidate, not authorize execution.** The primary interaction should be one explicit **Delegate** action with remembered project/profile defaults. Once submitted, an eligible request launches automatically without another triage confirmation. You still get the friction reduction you want, without teaching an ambient tag to spend resources whenever it is copied, imported, restored, or misparsed.

The second adjustment is equally important: **successful agent execution should deliver a result for review, not automatically check off the Bob task.** Later, narrowly defined profiles can support automatic acceptance. That must remain separate from automatic launch.

## What I inspected

I inspected local checkouts opened through `sase repo open`, and current public documentation for a few architecture comparisons. I did not query live personal tasks, launch any agents, mutate the vault, or inspect swarm reports. This is source/documentation research, not a measured fleet reliability test.

| Repository | Inspected revision | Role in the investigation |
| --- | --- | --- |
| bob-cli | `2f5437d2fa51433c25cc7135e6a34cecea8f7f19` | Task identity, capture grammar, task anatomy, guarded writes, UI contracts |
| bob-plugins | `22e43ec87696003f3328d43f1856f16899df8beb` | Existing Task Card and rendering integration boundaries |
| sase | `936e015faa5ce0459c3a70d8cff423fc726bfae3` | Mirroring, task launch/triage, scheduler, plugin SDK, evidence, completion |
| sase-core | `3fcd576d58abe77a032f2f403ef7b136dae8dd9e` | Task-type schema and bead event reduction; matches SASE's inspected core pin |
| chezmoi | `d31da75a208dbbb8f66331dbd9ff5dea70ec6600` | Existing research-to-Bob capture hook and configured artifact roots |

I read both projects' decisions rosters. Governing Bob decisions include `decisions:task-block-anatomy`, `decisions:task-lanes-are-sticky`, `decisions:task-status-is-derived` with its supersessions, `decisions:today-is-read-from-the-ledger`, and `decisions:task-deps-are-depends-on-links`. SASE's relevant decisions include `decisions:rust-core-required`, `decisions:host-owned-completion`, `decisions:goals-host-binds`, and `decisions:machine-link-writes-off-primary`. These are constraints on the recommendation, not proposals to rewrite those records.

## Findings that materially change the design

### 1. Reuse the issue mirror's patterns, not its current issue model

The existing external-issue mirror already demonstrates useful techniques: identity-based reconciliation, locked rechecking before creation, bounded passes, attributed observations, and guarded handling of upstream closure. It intentionally creates **small, open drafts**, never ready beads, to prevent an imported backlog from flooding triage. Reference-only links do not confer ownership of bead status. [S1]

But its implementation is concretely tracker-oriented. Creation stamps task type `github` and requires the `sase-github` provider; identity indexing calls a normalizer that produces `bug:<project>#<issue>` identities. Bob delegation should not masquerade as a GitHub issue or use `task(bug)` just because a mirror exists. [S2]

Extract or extend the reusable external-identity upsert boundary. Keep the GitHub mirror's behavior intact. A Bob adapter should supply its own source identity and a plugin-defined type such as **`task(bob)`**, with `agent_creatable: false`. A request from the user is not an independently corroborated bug report.

A further limitation matters for multiple machines: sase-core resolves independently created beads with the same `external_ref` by choosing a deterministic winner during reduction; losing event streams remain on disk, but the losing bead disappears from the materialized projection. That restores a readable store. It cannot undo two workers already launched from disconnected clones. **Post-sync deduplication is not an execution lock.** [S3]

### 2. “Ready” is neither sufficient authorization nor a full eligibility test

Task beads currently move from draft to ready, then through a human `TaskTriage` gate. The current triage implementation also has per-type corroboration thresholds: the documented defaults include 1 additional report for bugs and 3 for flakes, while feature/CI/memory use 0. The memory quick start simplifies this; the current detailed docs and implementation are the stronger evidence. Setting a new Bob type's threshold to zero would remove corroboration delay, but **would still not create an automatic launch policy**. [S4]

There is a sharper trap: `sase bead ready` excludes beads with open dependencies, but the scheduled triage scan and direct `sase bead work` currently do not apply that same dependency refusal. An unattended dispatcher must have a shared, explicit eligibility predicate and revalidate it at admission. It must not simply launch every stored `ready` bead. [S4]

### 3. Much of execution durability already exists

`sase bead work` has a deterministic worker name, live-agent duplicate suppression, pre-spawn checkpointing, publication, and rollback when dispatch fails before a worker starts. It force-reuses the task ID as the agent name, with separate confirmation for destructive stale-name cleanup. A real task launch becomes `in_progress` before spawning; it does not pass through the ordinary advisory `claimed` state. [S5]

AXE jobs already have a public SDK, structured proposals, durable launch batches, recovery after interrupted dispatch, and dedupe keys. Scripts emit proposals; the runner launches. Importantly, a failed agent can release a once-per key. **The new feature must enforce its own bounded request attempts rather than assume a dedupe key prevents an infinite failure/retry loop.** Uncertain launches already have a hold-and-reconcile pattern worth preserving. [S6]

The missing piece is a first-class, typed **“execute this bead under this authorization”** operation shared by auto-dispatch and manual launch. A job that builds a prompt string around `sase run` would bypass important bead-work semantics. A new runner action can reuse bead-work orchestration rather than invent a parallel path.

### 4. Evidence is already substantially supported

Beads have canonical artifact refs, structured attributed notes, note attachments, and typed artifact relationships. `sase bead close --note` writes its note and close in the same mutation. Attachments are content-addressed and have portable descriptors, upload state, private/public policy, and a durable upload outbox. Explicit artifact snapshots are immutable and permanent. [S7]

However, adding a string to `refs` does not prove that bytes are available: references intentionally need not resolve on the current machine. Nor does a free-text close note prove a particular acceptance criterion. The integration needs a **small structured result contract tied to a request and run**, layered on existing artifacts and finalizer evidence. It does not need a second attachment store.

SASE can reopen a bead after host completion fails, and its lifecycle classifier distinguishes owned, delegated, settling, stranded, blocked, and unknown states. A provider returning is therefore too early to show “done.” [S8]

### 5. Bob's checkbox and task block have existing meanings

Bob's Next and Pending lanes are sticky, Blocked is derived, and Today is read from the Pomodoro ledger. Agent activity should not manufacture a Pomodoro, change time accounting, or reuse `[?]` to mean “agent has a question.” Keep execution state orthogonal to the task lane. [B1]

The task-block registry is closed. A new managed SASE line needs an explicit classifier kind, placement, shared fixtures, and matching marks before writers emit it. Unknown generated bullets otherwise become ordinary notes and can be moved by tidy. This is not cosmetic: it protects task movement, merge, split, and note ownership. [B2]

Bob already has note-plus-block task locators and stale-safe task references for writes. Block IDs are unique **within a note**, not globally. File paths, line numbers, and title hashes are not sufficient durable external identities. [B3]

Finally, capture interprets free `#<type>` tokens at item edges as task types and rejects unknown names. `#sase` is not a universally safe cross-surface control syntax today. [B4]

### 6. There is an existing evidence-to-Bob precedent

The configured `research-highlights` file hook calls `bob_research_capture`. That script uses argv arrays and Bob's versioned JSON API, resolves stable reference families, and chooses overwrite versus reread based on existing annotations. It demonstrates a useful ownership boundary: integration code asks Bob to ingest/render content instead of writing vault Markdown itself. [C1]

It is not a complete task-result channel: it captures reports as references and may create reading tasks. Do not route every test log, screenshot, or result through that hook automatically. Reuse relevant ingestion primitives and keep “Save as a reference” as an optional result action.

## The interaction I would build

### Delegate once, then watch from the original task

From the existing Task Card, select **Delegate to SASE**. A compact stage shows:

- Target SASE project, explicitly mapped from the note/project configuration.
- Profile, initially **Research** or **Small code change**.
- A short success criterion, inferred visibly from the task and its requirement bullets where possible.
- A brief scope/budget description and **Delegate** as the primary action.

Remember the project/profile defaults. For an already configured task, this should be a single action, not a recurring multi-screen approval ritual. A future capture “delegate this task” control should call the same backend operation. Its exact grammar should be selected with Bob's CLI/capture conventions; this report does not reserve a new sigil.

A raw `#sase` task appears in a **Ready to delegate** view. It does not launch merely because an initial scan finds it. An optional tag-driven fast path can follow later, but only with explicit per-project enrollment, a no-launch baseline scan, and a way to distinguish trusted submissions from restored/imported material. Plain Markdown alone is a poor authentication mechanism.

### Keep the task quiet and the answer close

The rendered task should retain its ordinary checkbox and title, then show one small SASE line. Proposed render sketches:

```text
□ Fix the empty-title crash
  ◇ SASE   Queued · small change                           Cancel

□ Fix the empty-title crash
  ◇ SASE   Working · bob-cli-ab · Codex                  Open run

□ Fix the empty-title crash
  ◇ SASE   Needs you · choose the intended empty-title behavior

□ Fix the empty-title crash
  ◆ SASE   Ready to review · bob-cli-ab
            Empty titles now keep their previous value.
            Change 8c2e…   Tests passed   Screenshot
                                             Review   Accept
```

These are interaction sketches, not proposed literal glyph assignments. The final mark should use Bob's existing monochrome stroke family, distinguish SASE from requirement diamonds, and reserve stronger ink for results and requests that need attention. Agent name is always visible while active; provider/model and full run identity can live in the tooltip/details. A returned result should fit in a few lines, not a transcript.

Use existing Task Card, link-chip, folding, and keyboard patterns. Do not add an unrelated dashboard design. At rest: one compact status line. On expansion: objective, short public progress, result, evidence, and attempt history. Provide meaningful link labels, keyboard focus, screen-reader state text, high-contrast/light/dark coverage, and reduced-motion behavior. Color must never be the only state signal. Avoid animated spinners that imply liveness when synchronization is stale.

The managed source should still be understandable with plugins disabled. Prefer a registered SASE managed link line with readable status/agent links, and an ordinary nonempty **Result** drawer containing a short summary and evidence links. Its machine-owned spans must have explicit ownership markers, so nearby human comments are never overwritten. Do not hide executable authority in an editable status label.

Use SASE's resolved hosted URLs where available and a readable canonical-ref fallback where they are not. Do not invent a supposedly working `sase://` protocol. For offline/mobile use, Bob should retain the compact result summary and materialize selected evidence as ordinary vault-accessible attachments or notes through a typed ingestion API. A Linux artifact path is not an Obsidian evidence link.

### Review and continuation are first-class

**Accept** checks the Bob task off through its normal completion operation, with a link to the accepted result. **Request changes** adds scoped feedback to the same delegation and creates a new authorized execution generation. **Retry** resumes a failed generation under its bounded retry policy. **Cancel** cancels queued work or requests running work to stop; it never promises to reverse side effects already performed.

An agent question should show **Needs you**, preserve the question's SASE gate/session identity, and let the user answer through the same host gate. Do not invent a separate Obsidian-only conversation engine. Agent prose is a progress summary, not private reasoning or a raw tool stream.

A small “Delegated” view is useful, with **Needs you**, **Ready to review**, **Working**, and **Held/failed** filters. It should be a projection over the original tasks; it must not become a second authored backlog. Show sync health once at the view level and detailed freshness on individual tasks when stale.

## Data ownership and state model

| Concern | Authority | Other side's role |
| --- | --- | --- |
| Task text, requirement bullets, Bob lane, scheduling, completion | Bob/user | SASE receives an approved snapshot |
| Delegation identity and user submission | Bob's typed delegation operation | Adapter transports idempotently |
| Bead lifecycle, dispatch policy, attempts, agent sessions | SASE | Bob displays a projection |
| Artifact bytes and finalizer evidence | SASE artifact/attachment systems | Bob resolves or ingests selected copies |
| Human acceptance of the Bob task | Bob/user | SASE records receipt if needed |
| SASE goal settlement | Existing human-owned goal workflow | No automatic settlement from a bead or checkbox |

Use one originating Bob task to one delegation bead initially. The bead can have multiple attempts and later child work, but do not launch every child checkbox or fan out a task tree implicitly. A task requirement is part of its owner's success criteria, not another agent job.

Proposed durable identities:

- `vault_id`: stable configured identifier shared across the user's machines.
- `delegation_id`: a UUID minted once and carried with the Bob task; independent of note path and block ID.
- `source_locator`: the current exact note path and block ID, useful for navigation and guarded writes.
- `generation`: incremented only by a deliberate new submission/request-changes action.
- `request_id`: stable for a submitted generation; retries do not invent new work identities.
- `attempt_id`, `agent_session_id`, `agent_turn_id`: SASE runtime identities, with agent name as a display/navigation field.
- `result_id`: immutable result identity bound to request, attempt, and source revision.

The current deterministic worker name is insufficient to distinguish retries because it can be reused. Show the familiar name but retain immutable runtime identity under it.

A namespaced source key such as `bob:<vault_id>:<delegation_id>` can underpin a generalized external-identity field. This spelling is proposed. Before adopting it, remove the assumption that every `external_ref` goes through `bug:` normalization and confirm artifact-ref provider support. Keep navigation location and identity separate.

```mermaid
flowchart LR
    B[Bob task and explicit delegation] --> O[Durable submission outbox]
    O --> U[Idempotent source-to-bead upsert]
    U --> D[SASE dispatch request]
    D --> E[Eligibility and atomic admission]
    E --> R[Existing SASE runner and recovery]
    R --> F[Host finalization and result evidence]
    F --> P[Retryable Bob projection]
    P --> H[Human review on original task]
    H -->|Accept| C[Normal Bob completion]
    H -->|Request changes| O
```

Keep three separate questions visible in the implementation: **What did the user request? What is SASE doing? Has the user accepted the result?** A single shared status field cannot answer all three.

## Generic SASE dispatch: the missing reusable feature

Add a typed, host-owned request API; for example, **proposed** `sase bead dispatch request --request <JSON-file>`. The exact CLI should follow SASE conventions. It must be callable by Bob, another integration, or a manual client and have the same semantics everywhere.

The request should carry bead/source identity, generation, immutable input snapshot ref/digest, profile ID and version, target project, authorization provenance, requested capabilities, execution limits, and the caller's idempotency key. Submission records intent; it does not ask the caller to mutate `claimed` or `in_progress`.

Reusing an idempotency key with identical parameters returns the existing receipt. Reusing it with a different input digest/profile is a conflict, not an accidental update. AWS's idempotent API guidance is a useful precedent for caller-selected request identity and semantically equivalent retries. [E1]

The generic dispatcher evaluates, then rechecks atomically at launch:

1. Request is active, authorized, and the approved snapshot still matches the submitted generation.
2. Project/profile exists and is enabled on the designated executor; required plugins/schema versions are supported.
3. Bead is eligible and has no unresolved dependencies, existing live owner, or conflicting request.
4. Bob's dependency/schedule/project blockers are satisfied according to a fresh source observation, unless an explicitly selected research profile permits work while implementation remains blocked.
5. Capacity and bounded execution budget are available.
6. Request has not been canceled, superseded, or exhausted its allowed attempts.

Do not use the human `TaskTriage` gate as an auto-approval service. Existing ordinary task beads keep their current behavior. Approved dispatch requests bypass that gate by a separate, auditable route; automatic dispatch and triage must share a predicate so the same bead cannot simultaneously solicit human launch and auto-launch. A new Bob task type may declare `triage.min_plus_ones: 0` for manual fallback, but that is distinct from authorization.

Put the policy/state/reducer/wire contract in **sase-core**, per `decisions:rust-core-required`. Python owns discovery, IO, plugin dispatch, and runner side effects. Extend AXE with a typed bead-dispatch proposal/action that calls the existing bead-work path and retains request identity, rather than emitting arbitrary prompts or running `sase run` in the adapter. The public SDK currently documents prompt proposals; this typed bead action is new work, not an existing API claim.

Use a fixed, allowlisted profile initially. **Research** permits research plus a durable report; **Small code change** permits a bounded repository change and required checks under the project's existing completion rules. Neither profile grants unrelated email, calendar, purchases, broad vault mutation, deployment, or permission widening. These are execution-scope boundaries established at submission, not recurring permission questions for routine work. Model/size routing should reuse existing SASE settings.

The narrow generic extension is a dispatch request and result contract. Do not turn it into a workflow language, a generic two-way tracker framework, or automatic LLM task selection before there is evidence those are needed.

## Reliable reconciliation without a new distributed system

Use **one configured dispatch authority** initially. Every client may submit requests; only that authority admits them. Reuse SASE service/scheduler lifecycle. A plugin can ship disabled-by-default service/job configuration; installation must not start scanning and launching work. [S9]

Do not rely on local PID files or Git-merged bead states as a distributed lock. If multiple active dispatchers are later required, add a host-authoritative claim with a fencing token and validate the token at launch and result publication. A timeout by itself cannot prove an old process stopped. The first version should avoid automatic cross-host failover.

The adapter needs a durable outbox and reconciliation cursor, not a second source of task truth. Bob persists intent before reporting “Queued”; SASE returns a durable request receipt; Bob eventually records the association. If the acknowledgment is lost, replay the same request key. Crash recovery works from durable records rather than from whether a filesystem event happened to fire.

Use event nudges for responsiveness and periodic reconciliation for repair. Kubernetes controllers offer the relevant pattern: compare desired and observed state repeatedly, report observations, and let each controller own a narrow responsibility. This is a design analogy, not a recommendation to deploy Kubernetes. [E2]

For a modest personal task set, start with bounded polling and explicit wakeups. AXE's existing filesystem trigger is shallow, not a recursive vault watcher; watching only the vault directory's mtime would miss edits. Have Bob expose a delegation change cursor/token or query the relevant task index. [S6]

Operational targets should be validated, not advertised as current performance: immediate local queued feedback; visible pickup within one healthy scan (target tens of seconds); terminal result projection within one scan after host completion. Keep live heartbeats in runtime state and UI caches. Write the vault on meaningful transitions, not every heartbeat or token.

| Event or failure | Required behavior |
| --- | --- |
| Duplicate file events, lost receipt, adapter restart | Same request and bead; no second launch |
| Two machines submit the same task | Same stable delegation key; authority deduplicates before admission |
| Crash after reservation, before spawn | Recover the recorded intent and launch evidence |
| Crash after spawn, before acknowledgment | Find the recorded run; uncertain state holds instead of blind relaunch |
| Agent exits with a pending gate/monitor/successor | Show continuing/waiting state, not completion |
| Host finalizer fails after the model finishes | Show failure/recovery and retain evidence; no Bob completion |
| Evidence upload or Bob projection fails | Preserve completed work, retry delivery; never rerun the agent just to repair a link |
| Task moved or renamed | Follow delegation UUID; refresh locator; preserve run association |
| Task copy duplicates UUID | Hold both ambiguous candidates and request explicit adoption/new delegation; never guess |
| Task split/merge | Preserve history; do not clone authorization to new tasks; require explicit transfer or new submission |
| Task edited while queued | Invalidate or replace the approved snapshot through an explicit update action |
| Task edited while running | Keep the run's frozen input; show “task changed since delegation”; do not silently feed edits into the run |
| Task closed/canceled by the user | Cancel unstarted intent; request stop for active work, retaining late results and prior side effects |
| Task disappears or vault is unreadable | Distinguish missing from unreadable; hold launch/writeback, retain an orphan entry; never recreate deleted tasks automatically |
| Dependency changes while waiting | Recheck at admission; fail closed if current source state is unavailable |
| Retry exhaustion or ambiguous stale-agent cleanup | One visible “Needs attention” result; no endless relaunch or automatic `--yes-to-all` cleanup |
| Old event arrives after a newer result | Monotonic request/projection version prevents regression |
| Plugin/protocol unavailable | Readable stored status and evidence remain; dispatch holds with a useful reason |

Bob mutations must run through a typed CLI operation with fresh resolution, expected revision, existing lock/read-set checks, recoverable writes, and idempotent projection version. The integration package should never search-and-replace live Markdown. The existing guarded write substrate is useful but does not make every possible editor/sync race disappear; test open-editor and concurrent vault-sync cases explicitly. [B3, B5]

## Evidence as a product contract

Require a compact immutable **result manifest**, attached or registered through existing SASE mechanisms and linked from the bead. Proposed fields:

```json
{
  "schema_version": 1,
  "request_id": "<stable submitted generation>",
  "attempt_id": "<host attempt>",
  "input_digest": "<approved source snapshot digest>",
  "outcome": "completed",
  "summary": "Empty titles preserve their previous value.",
  "deliverables": [
    {"kind": "change", "ref": "<canonical durable reference>"}
  ],
  "validation": [
    {"criterion": "Empty-title regression", "status": "passed", "ref": "<test evidence reference>"}
  ],
  "limitations": [],
  "suggested_next_action": "review"
}
```

The host supplies authoritative attribution and completion metadata. An agent cannot self-assign a different run identity or claim host verification by writing JSON. Support explicit unsuccessful outcomes such as `blocked`, `failed`, and `canceled`; all should have useful summaries, but they are not successful completion.

For coding work, collect the immutable change identity and check outcomes for that change, plus screenshots when behavior is visual. For research, collect the report and sources or measurements relevant to the question. For a no-change finding, a substantive result explaining what was examined can be the deliverable. Require evidence appropriate to the work, not screenshots or green tests as ritual.

Extend the selected completion/finalizer contract to validate that the manifest belongs to this request, required references/bytes are durable, the expected validation evidence exists, and the host's completion settled successfully. Prefer an atomic result event/close association through the existing bead mutation machinery. The result can be uploaded before the final close; a crash leaves recoverable unattached evidence rather than a false close.

A syntactically valid report is not proof that its conclusions are correct; a passing test log is not proof of product acceptance. Host checks prove objective postconditions and provenance. Human review supplies the judgment they cannot.

For the new delegated-work contract, missing evidence should prevent a successful result verdict. Do not globally require every historical bead to have a result manifest. Do not allow a legacy close operation to bypass the new contract silently: either it produces a policy-valid result or the projection clearly reports **Closed without required evidence** and leaves Bob open.

The task projection should distinguish **result recorded**, **evidence available here**, and **accepted**. If an attachment is still uploading or only available on another machine, render that state and retry delivery. Raw `refs` presence cannot prove availability. [S7]

Privacy is part of correctness here. Bob task text may be personal, while a destination repository's bead store may be public. SASE's attachment privacy protects bytes, not note text, titles, or filenames. Before enabling a route, explicitly decide where the task description and result summary may be stored. Do not copy private vault context into a public bead description; use a safe summary and private context attachment, or a private work project. Selected evidence must not become public merely to make an Obsidian link convenient. [S7]

## Repository and interface placement

| Location | Responsibility | Explicit boundary |
| --- | --- | --- |
| **New `bobs-org/bob-sase`** | Installable SASE adapter; `task(bob)` spec; Bob-to-SASE mapping; reconciliation/projection delivery; profile templates; version compatibility | No Markdown parser, direct vault writes, private runner imports, or independent scheduler |
| **bob-cli** | Delegation identity; typed submit/update/cancel/query/projection operations; task snapshots; safe writes; source placement and task lifecycle handling | No SASE worker orchestration or model logic |
| **bob-plugins** | Existing Task Card delegation stage, compact managed row, result expansion, acceptance and questions UI | Calls typed Bob/integration APIs; does not own bead state |
| **sase-core** | Generic dispatch request/result wires, validation/reduction, authorization and eligibility semantics, durable attempt identity | No Bob-specific tags, Markdown, or paths |
| **sase** | CLI/SDK wrappers, AXE typed action, runner/finalizer integration, plugin loading and transport | Reuses core rules and existing completion/recovery |
| **chezmoi** | Explicit installation, executor enablement, per-host/profile configuration after implementation | No substantial orchestration hidden in shell scripts |
| **bob-mac-capture, later** | Thin UI for the same delegate operation and status | No duplicate grammar, vault scanning, or SASE logic |

Public versioned JSON/CLI contracts are the adapter boundary. Negotiate capabilities before accepting work and make incompatibility visible. The integration cannot be delivered solely in a new repository: core dispatch/result changes and Bob's task contract are essential. SASE's existing plugin surfaces already cover task types, config, commands, file hooks, finalizers, and job scripts. [S9]

### Alternatives considered

| Approach | Why tempting | Judgment |
| --- | --- | --- |
| Shell watcher: `#sase` → create bead → `sase run` | Very small first demonstration | Useful only as a throwaway experiment in a synthetic vault; insufficient identity, authorization, recovery, evidence, and UI |
| Put everything in bob-cli | One executable owns the user interaction | Couples the task tool to SASE execution internals; generic dispatch still belongs in SASE |
| Put all Bob behavior in SASE | Reuses the scheduler | Reimplements Bob semantics and makes vault safety a foreign subsystem |
| Several new repos/services | Clean-looking boxes | Premature packaging and more rollout/version skew; one adapter repo is enough |
| No new repo; user-config-only integration | Fast pilot | Acceptable for validating request/result schema manually, but not the durable home for the product |
| Full bidirectional task/bead synchronization | Appears convenient | Conflicting ownership of closure, descriptions, dependencies, and status; reject |
| Generic source plugin framework first | Future integrations may benefit | Extract only the reusable identity/upsert and dispatch contracts needed now; avoid designing every tracker abstraction |

Linear's agent API is a useful UI comparison: it models agent sessions separately and exposes working, awaiting-input, error, complete, and stale states plus links to the external run. Borrow the visibility and separation, not Linear as a dependency or replacement for Bob. [E3]

## Ambition worth keeping, and scope to defer

**Worth doing in the first useful release:** one-step delegation, explicit project routing, automatic launch under approved profiles, durable association, visible current agent, cancellation, bounded retry, questions, evidence-backed results, human acceptance, a focused attention view, and portable plain-Markdown fallback. Reliability and result visibility are the feature, not polish to bolt on after a tag watcher ships.

**Worth adding after usage proves the path:** delegation from Mac Capture, an evidence comparison between attempts, “Request changes” with selected annotations, saving a result into Bob's reference library, a task-to-result history, and narrowly configured automatic acceptance for objective maintenance work. Acceptance should require current-source agreement and independently checked completion; it must not automatically settle a human-owned SASE goal.

**Defer:** autonomous selection from the entire backlog, ML estimates of which chores are “simple,” multi-agent swarms by default, cross-host active/active dispatch, automatic project inference from prose, automatic recurrence, general dependency graph replication, bulk migration of all tagged tasks, arbitrary shell/profile text in Markdown, and automatic execution of tasks imported from email/web content. These multiply uncertainty before the basic loop is trustworthy.

Do support escalation gracefully: an ostensibly small task may need a plan or decision. It should surface **Needs a plan/decision** and preserve the same source link through the existing SASE handoff, rather than silently expand its scope or count an abandoned run as success.

## Delivery sequence and acceptance tests

This is a suggested sequence for implementation planning, not an approved execution plan.

1. **Prove the vertical slice in a fixture vault.** Explicitly delegate one research task; create one typed bead; run through the real bead-work host path; attach a result; project agent and evidence; accept via Bob. Establish source/result schemas before designing a broad framework.
2. **Land generic admission and result enforcement.** Add durable request IDs, shared eligibility, typed scheduler action, bounded recovery, finalizer integration, and unit/integration tests in sase-core and sase. Preserve existing task-triage defaults.
3. **Land Bob identity and mutation contracts.** Implement delegation UUIDs, safe source snapshots, managed row classification, update/cancel/result projection, and move/copy/merge behavior with shared vectors.
4. **Ship the adapter and native-feeling UI together.** Initial profiles, one executor, result/attention views, disabled-by-default installation, and clear setup. A new managed row should not ship without correct rendering and plugins-off behavior.
5. **Enable on a small explicit task set, then expand.** Review duplicate launches, time to pickup, delivery lag, intervention reasons, acceptance rate, and human effort saved. Add capture/tag shortcuts only after the basic behavior is predictably useful.

The critical tests are adversarial transitions, not only happy-path snapshots:

- Replay one request many times; exactly one bead association and one active attempt result.
- Crash around every outbox/receipt/checkpoint/spawn/result/projection boundary; recovery does not duplicate work.
- Duplicate a request from another machine and restore an old vault snapshot; stale generations do not launch.
- Cancel while admission is in flight; admission rechecks the cancellation fence.
- Keep a dependency open; no unattended launch. Remove it; the same request becomes eligible.
- Edit/move/split/merge/copy a task while queued or active; human text is preserved, authorization is not copied, and ambiguous identity holds.
- Make the worker finish while its host finalizer fails; Bob never renders an accepted/done result.
- Lose an attachment upload or Bob writeback; retry delivery without invoking another model.
- Exercise a pending gate, monitor, successor, and stranded worker; the task shows the correct owner/attention state.
- Supply unsupported schemas, malformed results, missing refs, and an old attempt's late result; fail visibly and preserve the last valid state.
- Test private context against a public bead route and untrusted text containing SASE directives; no unintended publication or executable macro expansion.
- Validate light/dark/high-contrast, Reading/Live Preview, keyboard-only, long names, narrow width, plugin-off Markdown, and ordinary task tidy/archive behavior.

Acceptance metrics should include **zero observed duplicate admission in the fault matrix**, no lost human edits, evidence availability on the user's reading machine, and time/attention saved per accepted task. These tests do not prove arbitrary external side effects occur exactly once. The honest guarantee is one admitted active attempt per authorized generation at the authority, with idempotent transport/projection and explicit uncertainty when execution cannot be established.

## Open decisions and limitations

The implementation still needs a concrete transport choice between the vault-owning machine and SASE's executor. Prefer an existing authenticated SASE service/gateway path if its required operations are exposed; otherwise start with durable local submission on one machine rather than inventing unauthenticated remote webhooks. I have not verified the fleet deployment or all gateway endpoints.

The main user choice is which project/profile routes should be preauthorized, and whether acceptance ever becomes automatic. The defaults above deliberately preserve one-step submission and explicit result review. No live task inventory was sampled, so the best starting profile mix should be selected from a handful of your actual intended tasks during implementation.

A copied Markdown UUID and the provenance of a hand-edited tag are not magically solvable. Hold ambiguous copies; make delegation an explicit typed operation. Likewise, the inspected Git-backed mirror merge algorithm is not evidence of linearizable multi-host admission. That is why this recommendation begins with one authority.

Source inspection supports the reuse claims; it does not establish current end-to-end latency, run cancellation latency, or cross-machine byte availability. Those are acceptance tests for the vertical slice.

## Evidence index

Repository links below are pinned to inspected revisions. They were read locally through authorized checkouts, not fetched from GitHub file URLs. Local memory records were read through `sase memory read`.

- **[B1]** Bob lane and ledger contracts: [task status/reconcile](https://github.com/bobs-org/bob-cli/blob/2f5437d2fa51433c25cc7135e6a34cecea8f7f19/docs/task-status-hooks.md); governing memory `decisions:task-lanes-are-sticky`, `decisions:today-is-read-from-the-ledger`.
- **[B2]** [Task anatomy and closed role registry](https://github.com/bobs-org/bob-cli/blob/2f5437d2fa51433c25cc7135e6a34cecea8f7f19/docs/task-anatomy.md), [Task Card interaction](https://github.com/bobs-org/bob-cli/blob/2f5437d2fa51433c25cc7135e6a34cecea8f7f19/docs/reference/plugins/task-card.md).
- **[B3]** [Task locator implementation](https://github.com/bobs-org/bob-cli/blob/2f5437d2fa51433c25cc7135e6a34cecea8f7f19/src/native/task_locator.rs), [stale-safe block-ID assignment contract](https://github.com/bobs-org/bob-cli/blob/2f5437d2fa51433c25cc7135e6a34cecea8f7f19/docs/reference/cli/capture-task-id.md), [current task navigation URI](https://github.com/bobs-org/bob-cli/blob/2f5437d2fa51433c25cc7135e6a34cecea8f7f19/docs/reference/plugins/goto-task-uri.md).
- **[B4]** [Capture grammar](https://github.com/bobs-org/bob-cli/blob/2f5437d2fa51433c25cc7135e6a34cecea8f7f19/docs/capture.md), particularly free task types and task-note behavior.
- **[B5]** [Guarded vault writer](https://github.com/bobs-org/bob-cli/blob/2f5437d2fa51433c25cc7135e6a34cecea8f7f19/src/native/task_status_hooks_write.rs) and its apply/preflight modules.
- **[S1]** [External issue mirroring contract](https://github.com/sase-org/sase/blob/936e015faa5ce0459c3a70d8cff423fc726bfae3/docs/reference/work-units/bead-mirroring.md).
- **[S2]** [Mirror create/apply](https://github.com/sase-org/sase/blob/936e015faa5ce0459c3a70d8cff423fc726bfae3/src/sase/external_mirror/_issue_apply.py), [bug-only identity normalization](https://github.com/sase-org/sase/blob/936e015faa5ce0459c3a70d8cff423fc726bfae3/src/sase/bug_links.py).
- **[S3]** [Duplicate external-ref reduction](https://github.com/sase-org/sase-core/blob/3fcd576d58abe77a032f2f403ef7b136dae8dd9e/crates/sase_core/src/bead/events/reduction.rs), `collapse_duplicate_external_refs`.
- **[S4]** [Task triage and dependency limitations](https://github.com/sase-org/sase/blob/936e015faa5ce0459c3a70d8cff423fc726bfae3/docs/reference/work-units/bead-triage.md), [corroboration predicate](https://github.com/sase-org/sase/blob/936e015faa5ce0459c3a70d8cff423fc726bfae3/src/sase/bead/task_triage_policy.py).
- **[S5]** [Bead-work contract](https://github.com/sase-org/sase/blob/936e015faa5ce0459c3a70d8cff423fc726bfae3/docs/reference/work-units/bead-work.md), [task launch implementation](https://github.com/sase-org/sase/blob/936e015faa5ce0459c3a70d8cff423fc726bfae3/src/sase/bead/cli_work_task.py), [launch checkpoint](https://github.com/sase-org/sase/blob/936e015faa5ce0459c3a70d8cff423fc726bfae3/src/sase/bead/cli_work_commit.py).
- **[S6]** [Scheduler jobs, dedupe, interrupted batches, and filesystem triggers](https://github.com/sase-org/sase/blob/936e015faa5ce0459c3a70d8cff423fc726bfae3/docs/reference/automation/scheduler-jobs.md).
- **[S7]** [Bead artifact references](https://github.com/sase-org/sase/blob/936e015faa5ce0459c3a70d8cff423fc726bfae3/docs/reference/work-units/bead-artifacts.md), [attachments, availability, and privacy](https://github.com/sase-org/sase/blob/936e015faa5ce0459c3a70d8cff423fc726bfae3/docs/reference/work-units/bead-attachments.md), [atomic close note](https://github.com/sase-org/sase/blob/936e015faa5ce0459c3a70d8cff423fc726bfae3/docs/reference/work-units/bead-cli-records.md); audited `sase_artifacts.md` memory for explicit snapshot permanence.
- **[S8]** [Bead lifecycle and host-completion recovery](https://github.com/sase-org/sase/blob/936e015faa5ce0459c3a70d8cff423fc726bfae3/docs/reference/work-units/bead-lifecycles.md); governing memory `decisions:host-owned-completion`, `decisions:goals-host-binds`.
- **[S9]** [Plugin API: task types, service procs, job SDK, finalizers](https://github.com/sase-org/sase/blob/936e015faa5ce0459c3a70d8cff423fc726bfae3/docs/contribute/plugin-api.md), [current task-type schema](https://github.com/sase-org/sase-core/blob/3fcd576d58abe77a032f2f403ef7b136dae8dd9e/crates/sase_core/src/task_type/spec.rs).
- **[C1]** Chezmoi revision `d31da75a208dbbb8f66331dbd9ff5dea70ec6600`: `home/dot_config/sase/sase.yml` (artifact roots and configured research hook), `home/bin/executable_bob_research_capture` (versioned JSON/argv integration, stable-family handling). No public URL assumed.
- **[E1]** AWS Builders' Library, [Making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/), accessed 2026-12-15.
- **[E2]** Kubernetes documentation, [Controllers](https://kubernetes.io/docs/concepts/architecture/controller/), accessed 2026-12-15.
- **[E3]** Linear developer documentation, [Developing the Agent Interaction](https://linear.app/developers/agent-interaction), accessed 2026-12-15.

## Recommended solution

**Build `bobs-org/bob-sase` as a thin, installable adapter around a new generic SASE dispatch-request/result contract.** Use one explicit Delegate action in Bob, one stable source identity, one authoritative dispatcher, existing bead-work execution/recovery, and evidence enforced at host completion. Return a compact, attractive status-and-result projection to the original task, showing the actual agent and durable evidence, with Accept and Request changes as the natural next actions.

Start with research and small code changes on an explicitly enrolled project set. Keep `#sase` as discovery until a trusted tag-submission path is designed, keep Bob's lanes and time ledger independent of agent activity, and keep human acceptance distinct from a worker finishing. This delivers the useful ambition—turning everyday tasks into observable delegated work—without creating a second task manager or a fragile background loop.
