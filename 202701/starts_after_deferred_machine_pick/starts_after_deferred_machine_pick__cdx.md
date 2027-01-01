# “Starts after” already launches agents. Choose the machine when the wait ends

Independent research for `bob-cli-1by` · cdx · 1 January 2027

**Keep three decisions separate.** Adding `#agent` asks for a run. “Starts after” says when that run may begin. `%sase:auto` lets Bob decide where. A useful improvement here is to delay that last decision for a waiting task. I would build it, with a small change to the capture preview first. I would reject silently adding `#agent` when someone creates a relation.

## What actually happens

Imagine **Write the guide** starts after **Fix the parser**. The guide can be ordinary work for Bryan. With `#agent` it becomes a standing request for an agent. In Bryan’s configuration the label appears in both `relations.successor_labels` and `relations.agent_wait_labels`. The first can offer the guide to Bryan on a park or completion. The second holds the tagged request. Parking the parser alone cannot start the guide’s agent. A successful return on the parser can release it even while the parser task is still open.

I found two particularly useful examples in the vault. These are actual timestamps, in New York time, with task closure recorded to the minute. In both pairs, each task has a single dispatch run, the predecessor returned `done`, and the links in both directions agree.

| Predecessor run ended | Follow-up launched | Predecessor task closed | How early the follow-up ran |
| --- | --- | --- | --- |
| Dec 28, 09:34:44 | Dec 28, 09:39:09 | Dec 28, 11:10 | 1 h 31 min before close |
| Dec 28, 18:28:56 | Dec 28, 18:34:35 | Dec 29, 11:09 | 16 h 34 min before close |

Those observations contradict the idea that checking off the predecessor is always required. They cannot tell us when each link or tag was added, whether every waiting request worked, or how many minutes a later pick would have saved.

**How I checked.** A read-only native `bob query` over `file.tasks` and their direct list children selected exact `#task` rows whose `**LINKS:**` child contained case-folded `starts after [[`, outside the agents and conflict folders, including archives. I checked the ten candidates by path and block ID with read-only `bob agents requests -t`. Nine resolved, all completed. Five had a linked dispatch agent. Four archived sources had neither an agent link nor a reported logged run. I excluded one apparent open example that Bob could not resolve. The bulk request list then had no current tagged waits.

For the two rows above I paired same-note block IDs through the outgoing label and matching `LINKED FROM` mirror and compared `ended_at`, `launched_at` and `closed_at`. This is a small snapshot of surviving links. A missing agent link cannot prove nobody ever ran. It is enough reason to avoid turning old links into permission to execute.

### The actual release rule

Bob evaluates **every outgoing link on the task’s own managed LINKS line** whose normalized label has the wait role. A generated backlink, a mention, an inverse “starts before”, a draft recipe or an unrelated successor label cannot ask for a run. The rule is configurable. Avoid matching the English phrase in code.

| What Bob sees on the effective predecessor | What happens on the guide |
| --- | --- |
| Done, including in the archive, or current agent in Review, thin Review or Accepted with outcome `done` | That wait is finished. All waits must finish. |
| No agent, an active or unreadable run, an outstanding redo, a new request over an old result, or a logged run | Keep waiting, including across restarts. |
| Failed, partial, declined, unknown result, or needs an answer | Keep the tag and explain which task needs attention. |
| Canceled without replacement, missing, ambiguous, wrong target or a cycle | Refuse with the specific repair. No launch. |
| A qualifying move or merge replaced the predecessor | Follow the replacement chain. A closed original may still hold the agent. |

The wait leaves the source’s lane and `eligible` alone. Normal dispatch checks still apply. A real dependency, future date or project block can independently prevent pickup. For a human sign-off, use **Depends On** and check the predecessor off after review. A returned `done` can mean a pull request was opened. It does not prove merge or visibility of code on another host.

**Evidence.** `decisions:agents-wait-on-their-tag`, `docs/task-relations.md` §§20 and 24, `src/native/agents/waits.rs` (`judge`, `standing`, `run_reason`), and the 31 shared cases in `tests/fixtures/agent_waits/vectors.json`, especially AW3, AW7, AW14–25 and AW31. In `sase-bob`, `src/bob_sase/intake.py` checks qualification and impossible waits, then holds unfinished requests before reserve. `tests/test_intake.py` covers release once, restart, retry after failure, and removing a link or tag. The bridge can anchor a task and remember an observation while it waits. No request generation, budget charge, bead, agent note or workspace is needed.

## What breaks if we just save the word “auto”

I used the installed `bob 0.11.0+3.g5bdc7df` in an isolated temporary fixture derived from AW3 and the capture pacing tests. No dispatch process ran. I used read-only requests and dry runs and verified that the fixture notes stayed unchanged.

1. **The wait already works.** With the three predecessor checkboxes still `[/]`, schema 4 returned `finished / agent_done` for Review, thin Review and Accepted. An untagged manual successor was absent. A tagged task waiting on an idle open target was still `eligible: true` with `not_started / no_agent`.
2. **A persisted `sase @auto` currently looks like a typo.** Bob reported a present empty recipe, `name: "auto"`, `source: "block"`, `known: false`, `owner: "athena"`. The default owns the refusal. Today’s bridge checks `unknown_sase_machine` before the hold. Letting every host interpret the token from its own cache instead would allow two different winners.
3. **A waiting task can already skew another pick.** In one dry run I gave Apollo 2 of 5 units free and Athena 1 of 5. The guide waited on an idle parser task. An independent task followed it in the same capture. Both requested automatic placement.

| Capture order | Current dry run | Proposed preview |
| --- | --- | --- |
| Write the guide, held | Apollo · 40% free | After “Fix the parser” · machine chosen later |
| Independent task, ready | Athena · 20% free | Apollo · 40% free |

The first pick currently promises a unit to Apollo. At 1/5 each the default wins the tie. The stale choice affects both tasks. An agent that cannot start should consume **zero** of the draft’s capacity estimate.

The approved `dev-55` design explicitly guaranteed a concrete name on save, even for unarmed drafts. Its prior replay of 267 captures compared placement rules under historical load. It did not compare placement times for this small population. The case for this change is preserving useful choices through a long wait. The extra handoff may cost more time than it saves on a short wait. Keep the change narrow.

I checked `dev-55` through its bead, approved `plan:202612/capacity_pacing.md` and `research:202612/capacity_pacing_auto_machine/capacity_pacing_auto_machine__final.md` in project `dev`. The governing record is `decisions:capacity-pacing-picks-at-capture`.

## The experience I would ship

Capture already has the necessary vocabulary. Here is the sample draft with a second task waiting on a first one in the same submission.

```text
@work^parser Fix the parser %o:agent %sase:auto

@work^guide Write the guide %o:agent ~^parser|"starts after" %sase:auto
```

The first task gets a colored machine name. The second gets one quiet line beneath the title. Save a normal direct `sase @auto` fence for the second, even if the body is empty. The fence remains inspectable and editable. There is no timer to maintain.

| Moment | Visible copy | Detail on focus or hover |
| --- | --- | --- |
| Link without a request | Offers “Write the guide” · add #agent to run automatically | Open the existing Agent stage to prepare a run |
| Armed and waiting | ⧗ after “Fix the parser” · auto | Bob will choose a machine when the parser work lands. A successful return is enough. |
| Multiple waits | ⧗ after “Fix the parser” +1 · auto | Name every remaining task and its reason |
| Incomplete result | ⧗ after “Fix the parser” · needs you | The result was partial. Retry it or mark the task done. |
| Last wait cleared, assignment pending | Ready · choosing a machine | Waiting for Athena to assign this run |
| Assigned | ● apollo · auto · 40% free | Assigned at 10:04. Waiting for pickup on Apollo. |
| No valid capacity readings | ● athena · capacity unavailable | Used the default eligible machine |
| Claimed | Existing robot link and machine | Existing Agent Card, result and log |

Use the existing wait glyph and muted text for normal waiting. Reserve amber for a repair or a decision. Keep the name in text alongside the colored dot. Show the percentage only with the assignment receipt, never as a live gauge on a pinned task. No second chip repeating the same wait, no perpetual spinner while offline, no notification per poll. Preserve the full title and action in the accessible label. If an agent can never start, lead with the repair, for example **“Fix the parser” was canceled · change or remove the link**. Use the bridge’s existing privacy-safe wording in persisted warning rows.

Three controls are sufficient. **Take back** removes the tag before reservation and leaves the recipe. **Remove link** lifts just that wait. **Choose machine** pins a host and keeps every wait. Keep Backspace after the automatic fill, explicit host selection, and the Task Card’s Enter-to-launch rule. Never encourage removing the wait just to fix a machine.

### Adjustments to the brief

- **Make the launch promise explicit.** Leave ordinary links alone. When no tag is present, teach the one missing action right where the link is made. No retroactive arming, even for a task with a recipe. A relation by itself can be added by automation, and a saved recipe is deliberately inert.
- **Release when every wait is finished.** This covers open successful runs, closed-but-replaced tasks, missing targets, loops and redos with one existing verdict. Removing the last wait deliberately lets an armed task proceed. Closing or canceling the source withdraws it. An explicit dependency remains the way to require closure.
- **Defer only an explicit automatic choice with an unfinished wait in the final draft.** Treat the inline form, a separate recipe line and the draft fence alike. Include existing-task edits and a held recipe saved before tagging. An untagged held recipe stays inert at `@auto` until armed. Ordinary unarmed autos still pick on save. An explicit host always stays pinned, including when manually naming an excluded machine. An unaddressed recipe keeps the default. A wait added after a concrete pick cannot recover its origin. Reapply `%sase:auto` to opt back in. Do not rewrite old tasks.
- **Separate waiting from queued work.** Skip every tagged item held by these relations when calculating the draft’s immediate promises, including a held named or default request. Preserve the ordinary accounting otherwise. Once a delayed assignment is made, it sticks through queueing, a newly discovered wait and temporary host outages. No background rebalancing.
- **Make the scope visible.** The existing week and quarter review templates already use waits and explicit tags but plain `%sase:`. They still run on the default. Converting those templates or changing Google Keep, ordinary dependencies, all future-dated tasks or every unarmed draft would be separate choices.

This narrows the save-time guarantee in `decisions:capacity-pacing-picks-at-capture` and adds a pre-ownership case to `decisions:machine-owns-agent-request`. Record those exceptions explicitly. Preserve `decisions:agent-tasks-land-in-today` (including Today links while relation-held), `decisions:task-card-agent-stage`, `decisions:agent-log-keeps-earlier-runs`, `decisions:task-deps-are-depends-on-links` and `decisions:unblocked-tasks-are-offered`.

## Where to choose the machine

| Option | What it buys | Deciding cost |
| --- | --- | --- |
| Keep picking at capture, improve copy only | Smallest useful release, no added latency | The assignment can age for hours and distort the next item |
| Resolve in a close handler or an Obsidian plugin | Immediate on that gesture | Misses remote returns, edits, restarts, other close paths and multiple waits |
| Resolve only on the enrolled Mac during sync | One writer, simple physical edit | The chain stops whenever the Mac sleeps. Waiting on the Mac would undo a key property of queued dispatch. |
| Let each dispatcher compute the owner from live capacity | No durable handoff | Divergent readings and clocks can yield two claims or none. The same request could move between scan and bind. |
| **One coordinator assigns through the note queue** | One durable pick, works with the Mac asleep, existing host checks after selection | A new dispatch operation and an extra sync/settle interval. Automatic chains depend on the coordinator being up. |

Use `agents.writer` (Athena in this configuration) as the sole coordinator. It can still coordinate if excluded from the pool of destinations. It already handles unknown names and has a scheduled dispatch tick. Keep the choice in Bob, the decision to request that choice in the bridge, and actual admission in SASE. The assigned machine’s dispatcher remains the only one allowed to launch. This is the same useful distinction between readiness and placement illustrated by [Kubernetes scheduling gates](https://kubernetes.io/docs/concepts/scheduling-eviction/pod-scheduling-readiness/). Bob must also cope with editable waits.

## Implementation boundaries

### 1. Ask about the task after the draft has been applied in memory

Today `capture/plan.rs:504` calls `machine::resolve` immediately after parsing. It overwrites `Auto` with `Named` and starts counting promises. `agent_waits::judge_links` runs around line 2139 after forward edges, moves and edits. It examines **new and relabeled links only**. Neither location in isolation has the right inputs.

Keep the original selection and draft position through staging. Give the fence renderer a spelling for pending auto, separate from `SaseMachine::name()`, which currently returns `None` for Auto. Otherwise a machine-only fence can disappear or an inline edit can inherit an old host. Use the final source identity and the shared `DraftVault` / `Waits::waits_for` over the final notes, even for `@work+guide %sase:auto` with a link from yesterday. A reverse gesture may change a different task. Include same-draft completion, replacement and multiple incoming edits.

Then walk original draft order once. Leave held autos pending, skip held promises and resolve the rest with the existing shared snapshot. Update the actual staged opener, human and JSON results, preview rows and marks from the same decision before committing anything. A bounded second plan for affected drafts is a reasonable fallback if in-place updates invalidate spans. Check that final identities and holds still agree and reuse the snapshot. Never write an intermediate file. Preserve existing payload-only edits, `%sase: auto` as literal text, the armed clear guard, block-ID and home requirements and signed-agent protections.

Keep the fast path for drafts with no possible wait effects. Read only affected sources and their reachable tasks. Avoid `DraftWaits::startable()`, which enumerates live notes. Preview stays cache-only, and a wholly delayed save needs no gateway call. The MACHINE menu cannot know the final graph cheaply. Label any forecast **“if ready now”** and let the settled preview be authoritative. Benchmark normal and linked drafts against the 150 ms preview and 25 ms parse budgets in `docs/develop/capture-performance.md` and `decisions:capture-keystrokes-have-latency-budgets`.

### 2. Give pending work a safe read contract

- Capture can send optional `machine_pending: {kind: "auto", summary: "Bob picks when ready"}` and omit the concrete `machine` and `machine_pick`. Keep the existing wait details and add the same explanation for previously linked targets. Completion copy such as “starts 1 agent” should say “1 agent ready for assignment” when placement is still pending. Never return “runs on auto”. Adapt Bob’s own `task_link_marks/agent.rs` and `agents/waits/words.rs` as well as the result line.
- For `bob agents requests`, prefer preserving the block origin while making pending work **unclaimable on every host**. A possible wire shape is `machine: {source: "block", name: "auto", known: false, owner: null, owned: false}` plus `placement: {state: "pending", coordinator: "athena"}`. Here `known` still means a configured real machine. Treat an absent or contradictory pending record as unsafe. Ordinary misspellings retain the default’s refusal route.
- Add a narrow right for the coordinator to observe, anchor if needed, write or clear refusals and assign. Keep pending bind, guarded export, reservation and hand-claim paths closed. For a deliberate manual run, choose a concrete machine first. This avoids a second path racing placement. Keep `eligible` about the lane.
- The current bridge accepts request schemas 3 and 4, checks `source` against `block|default`, and requires `block` to read an empty machine-only fence. Its intake skips `owned: false` and its scan checks ownership before waits. Test the proposed shape with old readers. If any can act on it, roll out an explicit new schema with fail-closed readers first. Treat any changed public guarantee as a contract break. Do not put a network request or mutation in `requests`.

### 3. Insert one step before reservation

In `sase-bob/src/bob_sase/intake.py`, recognize “mine to coordinate” separately from “mine to run” before partitioning foreign lines. Cover baseline, settling, the resting check, scan, preview and status. Keep the current check for an existing run and unsettled logged runs. Preserve early recipe diagnostics, route/privacy checks and wait refusals. Host-specific capability checks and the final authority to run belong to the selected host. Pending must never appear launchable in a dry run.

At the point where a fresh, settled and otherwise eligible tag would reach `_reserve`, put pending items in one ordered batch. Have a guarded Bob write operation (working name `bob agents assign`) take task identities and expected revisions, never a caller-selected winner. Return a per-item outcome such as assigned, waiting, changed, or needs attention. The coordinator stops there for these rows. Keep the normal tick active while any pending observations remain, including across a restart. No speculative reservation, counter increment, bead or workspace.

**Read capacity once per ready batch.** Use Bob’s `collect_capacity(rows, false)` outside the vault lock to share the 20-second cache and bounded parallel refresh. Only the coordinator fetches, only when there is a candidate. Under the lock, reload effective config and projected task data, recheck ownership, block ID, occurrence, revisions, direct opener, live tag, open eligible lane, run history, and *all current wait verdicts*. A predecessor can change without changing the source digest. A valid removal of the last link can release a request even when the waits array is now empty. Discard stale candidates and retry through normal observation. Do not allow a malformed config or unreadable queue to look like a release.

Apply `agents/capacity/pick.rs` unchanged to the still-ready rows in a stable order, e.g. by locator. Count one promised unit after each successful assignment in that batch. With room for one, highest remaining free fraction wins. If all are full, minimize `(used + promised + queued) / limit`. Break ties by allowed default then configuration order. Keep the current exclusions, failed-check and three-minute stale filters. If nothing is measurable, use the allowed default or first allowed and report the fallback. Pacing disabled, invalid configuration and zero allowed machines are different from missing readings. Hold existing pending work with a fix in those cases. Hypnos remains manual-only. No polling for a perfect host, no new capacity mathematics and no SASE scheduler change.

### 4. Make the choice durable before anyone runs

Use the existing note queue with a typed, versioned operation such as `assign_machine`. The server should establish one decision even while the Mac sleeps. This is the main implementation cost.

1. Under the same lock use Bob’s native transaction path to persist the decision. On a queueing server append one event, with target, original intent and opener guard, selected real name, reason, assignment time and a stable attempt ID. Give each new arming observation a persistent nonce or equivalent generation key. Reuse it across retries, excluding the sampled capacity and winner. A locator plus a text digest alone can repeat after an intentional re-arm. On a lost reply, read back the first choice. This follows the [AWS guidance on retry identity and atomic recording](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/).
2. In projection and delivery, verify the coordinator and unique target and replace only the machine token of the live direct fence. Preserve indentation, line endings, payload bytes, nested examples and the Agent Log. A different explicit host, removed tag, changed recipe, ambiguous identity or competing assignment must never be overwritten. Check for an existing agent link separately since the intent digest omits those links. Hold unresolved conflicts visibly and suppress another automatic assignment for that outstanding generation. A matching record already applied is success. Avoid generic whole-task `edit_task` replay and avoid weakening the signed-agent guard.
3. All hosts now read the projected concrete owner. The queue must order anchor → assignment → claim, including a move between notes. Link the claim explicitly to its assignment event when necessary. The Mac eventually materializes the same pick without recalculating capacity or replaying historical waits. Keep the guarded assignment separate from the more permissive version 2 claim of a run already underway.
4. Changing the opener changes `digest` and `intent_digest` even though the payload revision stays the same. Discard pre-assignment records. Let the selected dispatcher observe fresh bytes, settle across sync, and qualify again, including another wait check before reservation. This holds even when the writer picked itself. Normal claim consumes `#agent`, keeps the real name and stamps `dispatch_host`. Later requests or edits cannot migrate that run.

**Limits.** If a wait reappears before reservation, the selected host keeps the tag and waits there. After reservation, preserve current dispatch lifecycle rules. A cancellation or edit unseen on another machine cannot be guaranteed to win a race. Local locks do not provide a distributed transaction. Keep one configured writer across machines, suspend placement during a writer change, and surface disagreements or a missing assignment instead of allowing a timeout takeover. Carry the chosen reason in dispatch status or a receipt so the no-readings fallback is observable even after the physical fence has settled.

## Rollout and proof

**Order matters.** First ship the explanation for an untagged link and the readers. Then support assignment in the queue, dispatch bridge and both clients. Enable new pending writes last, for example with a default-off `agents.defer_auto_on_wait` during rollout. Check the writer can read both servers’ capacity and the enrolled installation advertises the assignment operation. Today `note_queue/enqueue.rs::route` can choose direct writes before a new operation is supported. For this rollout, hold on a configured server until support is confirmed. Keep normal direct semantics for a deployment with no server queue. Before enabling, inventory existing reserved `@auto` openers, including inert drafts, so a previously refused hand edit cannot unexpectedly become a run. Require an explicit re-arm for any such legacy requests. Turn off new pending writes first on rollback and drain or explicitly pin existing ones before downgrading. Never remove the wait-label list to roll back. An empty list releases waiting tags under the existing contract.

On the Mac, decode the optional pending summary in `CaptureModels.swift` and use it in `SaseMachinePresentation.swift`, preloading, accessibility and save notices. Show assigned and pending items separately in a bulk save. In Obsidian update the shared machine pill, `138c-agent-requests.js`, wait marks and Task Card composer. Keep a selected pending value through a recipe edit. Show a known assignment from the projected request when available, and let the claimed agent note win thereafter. No client should score machines or run a close hook.

| Acceptance scenario | Required observation |
| --- | --- |
| One ordinary manual successor, one unarmed auto recipe, one tagged auto, one explicitly named | Only tagged requests launch. A held auto remains pending. The pin survives. Plain unheld auto still resolves on save. |
| Open Review with `done`, thin Review, Done by hand, two targets, failed then redone, canceled with and without replacement, log, loop | Match AW1–31 and the shared refusal copy. No second definition of “finished”. |
| Deferred first item plus independent item, then two simultaneous releases | With the fixture above the ready item gets Apollo. In an independent release batch with the same reading the first gets Apollo, the second Athena. No gateway access on preview or a held-only save. |
| Reverse link, same-draft finish, existing target, payload-only edit, empty body and mixed-case auto | Final notes, preview, marks and machine summary agree. No payload alteration. |
| Crash after enqueue, restart, two dispatchers with opposite readings, Mac asleep then awake | One assignment, one projected owner, one reservation and one claim. No repeated capacity choice on replay. |
| Take back during fetch, pin before assignment, reopen after assignment, move, old reader or unsupported queue | Stale actions do nothing or produce a specific conflict. Never silently fall through to the default. |
| Offline gateways, pacing disabled, all excluded, writer absent | Distinguish visible fallback from a hold. A non-owner never takes over. |

Compare time from **last wait finished to reservation** with ordinary named waits, then reservation to admission. Count duplicate or missed reservations, fallback choices and assignment conflicts. If elapsed time gets worse for short chains, optimize the sync wake-up before weakening confirmation. The normal full tick provides recovery after a missed wake-up.

### Evidence map

- **Bob CLI** at `43b3eedd9` uses these paths under `src/native/`. Capture uses `capture/{plan,machine,batch,agent_waits}.rs`, `capture_language/sase_block.rs`, `capture_complete/machines.rs` and `agents/requests/draft.rs`. See `tests/cli/capture/sase_blocks.rs`. Dispatch uses `agents/{requests,ownership,bind}.rs`, `agents/requests/{notes,waits}.rs` and `note_queue/{dispatch,enqueue,operation,projection}.rs`. See `tests/cli/agents_queue.rs` and `docs/agents.md` sections on waiting, capacity and queued dispatch.
- **sase-bob** at `84c89e1d` is covered by `src/bob_sase/{models,bob_client,scan,intake,claim,rest}.py`, `ledger/store.py`, `docs/dispatch.md` and `tests/test_{intake,machine_routing,bob_client}.py`. The `agent_starts[]` completion preview is advisory. In particular, Bob’s `NoteView::can_start` filters outstanding TODOs there. Do not import that heuristic into placement. Under `decisions:task-todos-ask-but-never-block` arming may need confirmation and a TODO on an armed task does not stop dispatch.
- **Configuration and presentation** include Chezmoi `57792dfa`, `home/dot_config/bob/config.yml` (agents, relations, task templates and note servers) and `home/dot_config/sase/sase_{athena,apollo}.yml`. Bob Mac Capture `1247101a`, `Sources/CaptureCore/`. Bob plugins `5c688987`, `plugins/bob-{sase,ledger-tools,navigation-hotkeys}/src/`.
- **Additional constraints** from `decisions:servers-queue-note-writes`, `decisions:queued-claims-land-on-edited-tasks`, `decisions:machine-is-known-by-its-row`, `decisions:bob-reads-capacity-from-the-gateway`, `decisions:task-owned-sase-blocks` and `decisions:mac-capture-is-a-thin-client`. I inspected source and tests and exercised the current CLI. The proposed changes, timings and race handling remain to be tested.

## Recommended solution

**Ship the clearer promise first.** When the link is created, say either “Add #agent to run automatically” or “Starts after ‘Fix the parser’ lands.” That addresses the launch confusion immediately.

**Then defer the choice for held automatic requests.** Save `sase @auto` only when the final task has an unfinished agent wait and the user chose auto. Exclude waiting work from current capacity estimates. At release let the default writer use Bob’s existing picker once and publish the real machine through the note queue. Only that machine can reserve and claim. If the handoff cannot be made safe, keep today’s save-time pick until it can. A stale pick costs time. A duplicate launch can do the work twice.
