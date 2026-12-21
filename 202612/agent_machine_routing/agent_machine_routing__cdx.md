# Run this Bob task on Apollo

**Independent design research · cdx · 21 December 2026**

For `sase_bob.md#^on-apollo` · Decision for Bryan

**Build the picker. Keep Athena responsible for the request. Let Apollo own execution of the whole task.** There should be one answer to “where will this run?” from the moment you type the first letter until you review the result. It should still be the same answer after a restart, a vault sync, a lost reply or a second attempt.

The shortcut is worth having even if ordinary `%dispatch` works perfectly. A task can wait for dependencies, survive an offline Mac, be edited before launch and be run again. You want the machine choice to survive all of that. The expensive part is making the promise true after capture. I would fund that part first.

## The experience I would ship

Imagine that the `work` note routes to the Bob project. Type `Fix preview @work %o:a`. As the tag completes, the cursor stays in the editor. The existing suggestion area changes in place.

```text
Fix preview @work %o:agent %sase:│

  RUN ON
  athena          Home server                       t
  apollo          Rendezvous server                 p

  ↑ ↓ Choose     ↵ Insert     Esc Dismiss
```

Press **p**, then type `Add a regression test`. The next thing you see is the ordinary preview.

```text
Fix preview @work %o:agent %sase:apollo Add a regression test│

  Request agent    ·    apollo    ·    bob-cli
  Add a regression test
```

These mockups show proposed copy. Use a resolved project label only when the bridge actually supplies it. A Bob note route alone does not prove the SASE project. The direct recipe here contains a real instruction. In the same slot, `+bob-cli #plan` would request a plan once remote planning is supported.

- Reuse the Tag menu's type, side margins, focus treatment and key hints. Underline the **t** in a**t**hena and the first **p** in a**p**ollo. Use the existing agent violet on the tag, a quiet secondary treatment for the marker and a readable, semibold machine name. Keep the two rows in configuration order. No default highlight, latency badges, traffic lights or animated resorting.
- Accepting a suggestion edits the draft. Arrow keys or Ctrl-N/P navigate, Return accepts a selected row, Esc closes suggestions and preserves the draft. Keep focus and normal editing in the text view. Announce “Run on, two choices”, then the full name and key, and “Apollo selected, enter recipe”. Respect contrast and reduced motion. This adapts the reversible navigation model in the [W3C combobox guidance](https://www.w3.org/WAI/ARIA/apg/patterns/combobox/) for AppKit.
- With `%sa` alone, expand at an eligible position into `%sase:│` and open the same menu. No space yet. Picking the machine adds **one** separating space when needed. Without `%o:agent`, the preview says **Draft recipe · apollo**. Nothing launches. No hidden activation by choosing a machine.
- On the task, use the existing `< >` SASE card. Keep the machine visible in its header even when folded, alongside project, public exposure and any gate. On the agent chip distinguish intent from evidence. **Queued for apollo** → **Running on apollo** → **Review · apollo**. If a reply goes missing, show **Checking apollo · seen 4m ago**. While held, name the next action, for example **Apollo unavailable · Check connection**. Never offer an optimistic second Launch button.
- Capture success means saved. The current tick is scheduled every 60 seconds, requires two observations separated by the settle interval (default 60 seconds), and approved launches can wait for another TaskTriage cycle. Vault sync adds delay. A capture toast saying “Running” would routinely be false. See `sase-bob/docs/dispatch.md`, Tick, Intake and Approved launch.

## Findings that change the design

I read the task through `bob query`, and the referenced work through the audited bead reads for `dev-1e`, `dev-1e.1` and `dev-1e.1.1`. The parent is a task. Its child epic implements the marker. At inspection the Bob phase was closed and the Mac phase was in progress. The Bob phase describes a single shared, validated edit inserting `%sase: ` with a space, a directive span, a zero-width payload span and an end-position menu row. Rebase onto that behavior and change the insertion endpoint when machines are enabled. Preserve its eligibility checks, Schedule (`%s`, `%s3`), `%sase!`, overtyping and undo. The primary checkout and the installed binary I tested predate that complete pair.

### Two ways the wrong machine could win

I ran read-only probes with installed `bob 0.10.0+125.gba5652b` (grammar 53). The table shows the current interpretation.

| Probe | Observed today |
| --- | --- |
| `bob capture-parse -f json -- 'Fix %sase:apollo #plan'` | Valid task. Payload bytes [10,22) are **apollo #plan**. |
| Same with `Fix %sase: #plan` | Payload [11,16) is **#plan**. |
| Same with `Fix %sase:#plan` | Also valid. Glued recipes already exist in the grammar. |
| `bob capture-complete -f json -c 11 -- 'Fix %sase:p'` | No context, no candidates. The parser already put `p` in the recipe. |
| `bob capture-parse -f json -- 'Fix %sase:'` | Incomplete, needs `sase_payload`. |

I also created a disposable workspace fixture containing one open `#task Demo #agent ^demo`, with a tab-indented direct fence around `#plan`. I varied only its opener and ran `bob agents requests -b <fixture> -f json -t test:demo`. The plain `sase` info string returned **present**. Both `sase:apollo` and `sase machine=apollo` returned **absent**, with **eligible true** and mode `agent` in all three cases. I removed the fixture. No real request was submitted.

Thus an old **author** can save the machine as prose. An old **reader** can lose the entire recipe while seeing an armed task. The bridge's absent-block branch deliberately falls back to the ordinary route. Both failures can look successful to a user. A visual change alone is unsafe. Relevant code is in Bob's `src/native/capture_language/directive.rs::scan_sase_tail_in_line`, `capture_complete/engine.rs`, `note_tasks/sase_blocks.rs` and the bridge's `src/bob_sase/sase_block.py::decide_sase_block`.

### Why the existing directive is a poor fit here

I did not reproduce Bryan's particular failed launch or inspect a live Athena-to-Apollo enrollment. There are two different paths through the source.

1. Ordinary SASE prompt launches have a remote selector and an enrolled fleet gateway. V1 excludes combining `%dispatch` with `%wait`, `%queue`, `%clan` or `%hold` and excludes local-only inputs. See SASE's `docs/reference/integrations/remote-dispatch.md`, `src/sase/main/query_handler/_launch.py`, `agent/launch_admission_runtime.py` and `macro/_directive_scan.py`.
2. Bob turns a request into a **task bead**. The gate path (`sase-bob/src/bob_sase/sase_api.py::SaseLauncher`) and approved path (SASE `src/sase/scripts/_bead_task_triage_admission.py::_submit_task_launch`) both call `submit_task_launch_for_project`. In `bead/task_launch.py` this takes a local lease and starts `sase bead work`. The normal VCS path in `bead/cli_work_launch.py` and `agent/launch_cwd_bead_work.py` uses the preplanned multi-prompt launcher. I found no equivalent remote handoff there. The compiler test in `tests/test_bead/test_work_sase_block.py` proves a literal `%dispatch:mac` survives compilation. It does not prove the machine received the task. The swarm test in `test_work_sase_swarm.py` even expects a conflicting dispatch to fail.

This distinction also matters on return. Enforced harvest calls `sase.agent.host_completion.lookup`, which consults local named-agent history and artifact directories. Approved launch reconciliation scans local evidence, and the Rust evaluator can settle an outstanding reservation from an in-progress bead. None of those alone proves the requested host ran the worker. See `sase-bob/src/bob_sase/harvest.py`, SASE `src/sase/agent/host_completion.py`, and `sase-core/crates/sase_core/src/bead/approved_launch.rs`.

### Why I would keep one writer

In the checked-in chezmoi configuration, `home/dot_config/bob/config.yml` pins `agents.writer` to Athena and points Agent Card answers at Athena. `home/dot_config/sase/sase_athena.yml` enables the dispatch routine, intake, enforcement, plan/research modes, gateway IDs and the approved-launch feature flag. The ledger still selects gate versus approved authority. `sase_apollo.yml` names Apollo and enables its gateway. These settings describe the intended deployment. They cannot confirm the health of the live services.

Bob pins anchor, claim, refuse, guarded attachment reads and dispatch updates to one writer. The bridge keeps a host-local SQLite ledger, lock, baseline, budget, random request IDs and generation counters. Two hosts can each see a different revision of the same unclaimed, synced task, especially during a retarget. Each can successfully take its own lock. A later Git merge cannot undo a second launch. Filtering by current machine only hides this race in the common case.

| Approach | What it buys | Deciding cost |
| --- | --- | --- |
| Enable another full intake loop on Apollo | Local execution and harvest, potential independence from Athena | Needs cross-host ownership transfer, shared admission, budgets and conflict recovery. Violates the current writer pin. |
| Have capture inject ordinary `%dispatch` | Smallest UI change, useful for normal prompt launches | Misses task-level ownership, swarm composition and return evidence. A prefix can also displace the required leading `+project`. |
| Move the sole writer to Apollo | Reasonable if every request should run there | Requires ledger and gateway migration. Selecting Athena still needs remote execution. |
| **One writer, remote task execution** | One request, budget, agent note and review history. Apollo builds workers in its own environment. | Requires a task-aware SASE launch and observation contract. Athena must be available to admit work. |

If the real product requirement becomes “Apollo must start new tasks while Athena is down”, revisit controller placement or coordinated failover explicitly. The design below queues through that outage.

## Capture contract

### Two names, two responsibilities

Give Bob a short, ordered list in the shared, chezmoi-managed Bob config. Keep personal values out of shipped defaults. These example keys are proposed.

```yaml
agents:
  writer: athena
capture:
  sase_machines:
    - name: athena
      detail: Home server
    - name: apollo
      detail: Rendezvous server
```

Bob owns discoverability and exact spelling. Athena's SASE configuration owns authorization. Use a separate explicit bridge allowlist of execution machines, initially just the writer, and check remote aliases against Athena's enrolled, pinned installations. Resolve Athena locally by configured identity. Verify the SASE machine identity agrees with the Bob writer identity. Never put endpoints, paths, credentials or automatic fallback rules in the vault. Do not derive the Mac's list from the Mac's remote peers. SASE's `dispatch/machine_catalog.py` projects the calling machine's configuration, which can differ from the writer's and contains fields this menu does not need.

Use a lower-case subset of SASE's alias syntax, `[a-z0-9][a-z0-9_.-]{0,63}`, reserving `local`. Reject duplicates, case collisions and invalid entries together. A malformed configured list disables targeted authoring with a repair hint. It must never silently switch to legacy mode. Cache no live health in the editor.

### What typing means

| Input in an enabled profile | Contract |
| --- | --- |
| `%sa` or the SASE directive row | At a proven eligible end position, insert through the colon, enter `sase_machine` context and show the full list. |
| `%sase:`, `%sase:a` | Keep both choices, none selected. No implicit first host even with one configured row. |
| `%sase:t`, `%sase:p` | One typed key expands to `%sase:athena ` or `%sase:apollo `. An unexpanded abbreviation is incomplete on submit. |
| `%sase:at`, `%sase:ap` | Unique name prefix also works. Typing a full name and its space continuously produces exactly the same draft. |
| `%sase:apollo` | Machine selected. A recipe is still required. Empty submit keeps the draft open. |
| `%sase:apollo +bob-cli #plan` | Machine, project and recipe mode are independent. Only the suffix starting at `+` reaches SASE. |
| `%sase:apolo #plan` | Refuse with “Unknown machine ‘apolo’. Choose apollo or athena.” Never autocorrect a destination on submit. |
| `@work+fix %o:agent` | Exact tag-only action remains legal. Reuse the stored block and machine if any, otherwise ordinary writer-local direct work. |
| `@work+fix %sase!` | Clear the entire recipe including its machine, subject to the armed-target safeguard below. |

For each name, scan its letters left to right and take the first occurring in **no other name**, counting distinct names regardless of repeated letters. For `athena` and `apollo`, `a` is shared, then `t` and `p` work. Compute across the full catalog including disabled rows, never the filtered list. A one-letter query auto-applies only a displayed accelerator. For names with no unique letter, show a unique prefix or leave the key blank. Longer queries use unique prefixes. Exact names win without another rewrite. If `atlas` joins, `t` no longer expands Athena. `ath` still does. Recompute hints and leave ambiguity to the user. An explicit one-letter alias always wins as an exact name. Do not match arbitrary interior substrings.

Only a single typed edit at token end can trigger auto-apply. Reparse the proposed replacement once. Prove the same owner, same recipe bytes if already present and no new error beyond the intentional missing recipe. Pasting, IME composition, selection replacement, caret motion, undo and stale results never auto-apply. Support overtyping the rest of `sase:`, `agent`, a full machine name and its generated space. Take care that the `!` in a fully typed `%sase!` still reaches clear. One Backspace immediately after machine expansion peels back to the colon and reopens choices. One undo reverses the corresponding edit. Add a short hint, “Backspace to change machine”, while the inserted space is untouched. A machine change replaces only that token, never the recipe or its meaningful spaces.

### The `%o:a` shortcut needs evidence

Keep Bob's current tag proof. Attach a separate, optional continuation edit to its successful `agent` expansion. This is an editor assist, so a CLI command, pasted `%o:agent` or deliberately typed tag-only edit keeps its existing meaning.

1. For a new task, Bob checks the **whole item**, including following child fences, and the caret at the end of its own physical header. Offer the combined `%o:agent %sase:` edit only if that task could accept the tail and has no draft block. Skip a mid-line tag, child bullet, conflicting operation, duplicate request, ineligible target or signed-agent write. Other items in a bulk draft stay untouched.
2. For an explicit `@route+id`, the draft cannot prove absence. Use the existing settled dry run. Require a unique open target, a verified absence and an unchanged draft/target generation. Present block → complete only the tag and show **Reuse · apollo** plus **⇧⌘E Edit recipe**. Invalid → show repair. Unknown → keep the tag, never guess absence.
3. On a cold target, apply the tag immediately and let the ordinary preview return the optional continuation. Apply it only while this specific expansion is still pending with the original caret, item, generation and no intervening action. Backspace, typing, submit, dismissal or focus change cancels the pending edit permanently. Keep this a single undo group where possible. While the check is pending, consume Return and show “Checking saved recipe”. On a bounded timeout, cancel the continuation and show “Recipe unknown · %sa to choose a machine”. Never replay the consumed Return. Peeling the inserted suffix keeps just the tag.
4. Bind the automatic absent-block edit to an expectation checked against the staged target at submit. If a recipe appeared meanwhile, refuse the entire capture and show the new block. A fresh explicit edit may replace it. Never let a previously displayed preview authorize a write.

There is a subtle source issue here. `capture/plan.rs::attach_dry_run_sase_context` maps some unresolved and unloaded cases to **absent** and reads the original text. A reused card or that enum alone is insufficient. Return an affirmative, item-scoped continuation from Bob after successful resolution against staged data, with a revision or explicit absent precondition. Do not read the vault on completion keystrokes. `SasePreload.existingBlockCapture` also searches for a first matching result, which is insufficient for multiple targets.

### Store the choice with the recipe

I favor one optional, tightly specified fence attribute, after every reader understands it. Here is the proposed stored result for a planning request. The actual fence is one tab beneath its task.

````markdown
- [ ] #task Fix preview #agent ^preview
	```sase machine=apollo
	+bob-cli #plan
	```
````

It keeps the target readable in plain Markdown, preserves `sase` as the first word, and leaves the exact payload available to the language server and SASE. [CommonMark §4.5](https://spec.commonmark.org/0.31.2/#fenced-code-blocks) allows additional info-string text but leaves its interpretation to consumers. Verify both Obsidian views. This is a deliberate format change, as the fixture demonstrates.

- Recognize plain `sase` and exactly one `machine=<name>` on a direct opener. Treat malformed or duplicate machine attributes, empty targeted blocks, ambiguous indentation, conflicting blocks and unclosed candidates as invalid for dispatch. Keep nested examples inert. Preserve tolerant bullet openers and dynamic fence length. Use the same syntax for multiline capture. Reject tail plus fence. A configuration change never erases an unknown machine from a stored block.
- Keep one Zone 3 block. Move, archive, tidy, split, preset edits and claim preserve its machine. Merge coalesces only equal pairs of machine and exact payload. Equal text on different machines is a conflict. Signed agents cannot alter the attribute or arm a request. A target without a recipe is incomplete. For direct work, a short instruction suffices.
- Avoid a second machine field on the task line, a parallel family of trigger tags and a special first recipe line. Those can drift, complicate tag consumption, or interfere with `+project`, language-server offsets and the opaque payload contract. An explicit machine in an armed block combined with an active `%dispatch` is an error even when both names agree. For legacy blocks with active `%dispatch`, hold and teach migration instead of running them locally. Use SASE's analyzer and the rendered control checks, including macro expansion, so literal quoted examples stay data.

### Wire and editor seams

Keep capture `schema_version: 1`, increment the grammar to the next available revision and advertise a distinct machine capability. In `capture_language/{directive,sase_block}.rs` isolate the selector before masking the payload. Skip exactly one ASCII separator. Preserve extra spaces, CRLF, empty lines, emoji and marker-looking recipe bytes. For `Fix %sase:apollo #plan` the proposed half-open UTF-8 spans are marker [4,10), machine [10,16), payload [17,22). At a bare colon, the machine menu owns the caret. Only after the separator may the macro language server take over.

Have `capture_complete/engine.rs` recognize that bounded slot ahead of the current blanket SASE early return. Reuse `capture_complete/auto_apply.rs` for replacement bounds, initial selection, accelerator, peel and overtype. Expose the owner, marker extent, machine, payload map and Bob-authored edits to Mac Capture. `Sources/CaptureCore/SasePayload.swift` currently expects literal `%sase: ` or `%sase:` immediately before the payload. `SasePreload.swift` rebuilds plain markers on preload and Shift-Return. Update both, `CaptureGrammarGate` and the panel/key router. Tab accepts an explicitly highlighted machine. On a bare colon with no selection, retain Tab to preload a verified saved recipe. Use Shift-Command-E as the always-visible alternative when available. If a saved block has no machine, show Athena as the explicit suggestion during a new edit in Bryan’s profile. Never let preload discard a just-selected target. Scope preview caches by target as well as locator and recipe revision.

For the vault, update Bob's `note_tasks/sase_blocks.rs`, `task_block_layout/sase.rs`, capture planner/batch and `agents/requests.rs`, plus the shared vectors and all plugin fence/layout/writer twins. In bob-plugins pay special attention to `bob-sase/src/{020-task-fences-twin,060-documents,069-card}.js` and `bob-navigation-hotkeys/src/319a-task-card-delegate-recipes.js`. Today document reuse can depend on unchanged recipe text. Switching only the machine must invalidate the preview and repaint the badge. Keep payload highlighting stable.

## Making the promise reliable

### One admission, one execution owner

Use the same decision for scan, preview, intake, recovery, gate approval, automatic admission and redo. No new task-scanning job on Apollo.

```text
Mac or Obsidian       Athena · writer                     Apollo · executor
draft + machine  ──►  settle → qualify → claim
                      gate or approved grant
                      recheck → record operation  ──────► reserve → bead work
                      queued                       ◄───── receipt
agent chip       ◄──  reconcile                    ◄───── worker + gate facts
review           ◄──  verify return and evidence   ◄───── completion
```

1. **Qualify on Athena.** Resolve the project, allowed destinations, private-source and output-store visibility, attachments, mode, command-substitution policy and budgets exactly as today. Resolve the machine separately. Check the bridge allowlist, pinned enrollment, project identity, required mode and compatible target software before publishing a new remote request. A missing or quarantined alias refuses with the existing managed reason-and-fix row. A known but unreachable host waits visibly. No network work belongs on the typing path. Bound background checks so an unavailable Apollo cannot stall local work or hold the bridge lock across long calls.
2. **Freeze intent.** Use a versioned `bob agents requests` schema 3 with an explicit nullable `sase_block.machine` and mandatory presence of that field in v3. Keep `revision` the exact payload hash. Bob already frames raw direct fences into `digest` and `intent_digest`, so a recognized opener change should affect both. Test it. Persist explicit/default provenance, effective machine, pinned installation and generation in the bridge ledger. Include machine identity in the reservation fingerprint, grant and evidence checks. Keep credentials and installation details out of public bead stores. Bind the approved bead to the target through an immutable execution reference and a target-aware launcher check. A manual `bead work` or a revoked grant returning to ordinary triage must never evade that check.
3. **Recheck before sending.** Handle both the individual gate and TaskTriage submitters at their common task-launch boundary. Re-read the current reservation, published bead, exact block, machine, approval and destination policy. Repeat the check after grant delay. Existing `$(...)` confirmation remains individual and shows the machine. If the target or permission changed, hold. The old request cannot mutate into a new one. Keep the current local path for Athena.
4. **Launch the whole bead on Apollo.** Add a capability-negotiated, authenticated fleet operation for an approved task and a matching read-only observation. Reuse existing enrollment, project eligibility and durable receipt machinery. The present fleet launch payload is a text prompt, and the gateway turns it into `MobileAgentTextLaunchRequestWire`. A task operation is new work. Share the Rust contract in sase-core, gateway route and contract snapshots, then update the SASE binding pin and Python adapters. Avoid a raw command endpoint, SSH string interpolation or an agent whose only job is to call another agent.
5. **Execute locally there.** Apollo validates the controller and its authorization, installation, project, published bead revision, generation, expected recipe digest, required policies and mode. Resolve the same published source and mirrored attachments there. Hold on stale stores, incompatible macro analysis, missing provider or insufficient workspace capacity. Invoke the normal leased task launcher locally under this authorization, with no forwarding recursion. Let Apollo own compilation, checkpoint, workers, gates and successors. Verify the bridge task type and enforcement settings are installed there without turning on intake. Neither a second vault claim nor a second budget debit is needed.
6. **Observe from Athena.** Return target-scoped proc, worker/session identity, host verdict, timestamps, waiting state, gate reference and bounded outcome facts. Correlate by installation, project, bead, request, generation and operation. Require a matching worker or terminal record from Apollo before counting a targeted launch as proven. Keep the existing return and closure requirements for Review. Preserve the distinction between requested machine and observed `host` on agent notes. A claim has no actual host yet. Only Athena applies Bob writes, handles card reactions and reconciles the vault.

For implementation, the proposal extends `sase-bob/src/bob_sase/{bob_client,models,sase_block,intake,block_reservation,draft,claim,launch_gate,harvest,reactions}.py` and the ledger migrations. In core, start with `crates/sase_core/src/fleet_contract/launch.rs`, `bead/approved_launch.rs` and `crates/sase_gateway/src/routes/{fleet_handlers,router}.rs`. Add the shared execution contract at task submission, before the task compiler. A change confined to the bridge's gate launcher misses approved launches.

### A lost reply is the important test

Persist an operation key **before** sending. Scope it to the controller, request and generation. Bind the target installation, published bead identity and approved parameters into the payload fingerprint. The target durably reserves the operation and associates it with a recoverable local launch record before spawning. On replay, return the existing result or reconcile that record. Same key with changed parameters is a conflict. A crash between reservation and spawn needs a provably safe resume or a hold, never a blind second spawn. This follows the [AWS guidance on idempotent retries](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) and the existing fleet replay decisions.

| Failure or edit | User-visible outcome and safe next step |
| --- | --- |
| Apollo offline before submission | Wait for apollo, retry preflight with bounded backoff, keep Athena available. |
| Reply lost after submission | Checking apollo. Query the same key. After expiry, hold for reconciliation from durable target evidence. No fresh key, fallback or automatic release. |
| Received a proc acknowledgement only | Queued for apollo. Integrate target proof into approved-launch reconciliation. A local proc timeout, same-name agent or synced `in_progress` alone cannot settle it. |
| Target changed before reservation | Restart ordinary settling. After reservation, hold for a new authorized request. Once running, a recipe edit affects future work only. |
| Drop or redo | Drop before send cancels authorization. After send, reconcile and preserve existing drop semantics. Redo captures the current machine once for N+1 and deduplicates by change request. |
| Apollo asks a question | Show Needs you with the host. Offer Open in SASE until a tested, host-scoped answer route exists. Never send an Apollo notification ID to the Athena-only Agent Card endpoint. |

The last row matters even for “direct” work. An agent can ask a question or produce a child plan. Eventually relay validated remote gate answers through the controller using the existing fleet attention facilities. Verify host, generation, live gate and expected revision on each answer. Check `bob-ledger-tools/src/142o-agent-gateway-model.js` and `271m-plugin-agent-gateway.js`. For remote planning, verify approval, phase and land progress and delegated close. For research, verify the entire clan, lead, optional linker and canonical report evidence before declaring parity.

## Explicit changes to the request and rollout

1. **Run the worker on Apollo while retaining Athena as sole writer.** This is the biggest adjustment. It preserves one admission history. Fix ordinary prompt dispatch separately if a standalone launch reproduces a failure.
2. **Make migration explicit.** In a machine-enabled profile, require a full machine for new inline recipe writes and new fenced capture recipes. A bare colon remains a preload opportunity. Teach `%sase:athena #plan` for the old `%sase: #plan`. Without machine configuration retain the spaced legacy form and its editor assist. Reserve the glued slot for machine names in the new grammar, refuse unknown names even if unconfigured, and teach the spaced form for old `%sase:#plan` where applicable. Never reinterpret already stored payloads. Existing untargeted blocks and plain `#agent` still mean writer-local. Hold suspect legacy armed recipes starting with a machine name or shortcut for review during migration. Do not infer a destination from prose.
3. **Keep a deliberate escape from the shortcut.** Auto-append only on proven absence. Retain explicit tag-only requests and the empty-recipe submit refusal. For a still-armed targeted task, require disarming before clearing its machine with `%sase!`. Otherwise clearing could silently request work on Athena. Preserve ordinary untargeted clear semantics.
4. **Version the envelope and stage execution modes.** Adding one fence attribute changes the exact opener rule in `decisions:task-owned-sase-blocks`. Requiring a machine in the enabled profile and guarding targeted clear narrow `decisions:capture-edits-sase-blocks`. Get those changes accepted before implementation. Preserve `decisions:capture-tags-existing-tasks`, `decisions:task-tags-expand-unique-matches`, `decisions:mac-capture-is-a-thin-client` and `decisions:capture-keystrokes-have-latency-budgets`. Follow the daily release train and mark contract breaks with `!`.

### Delivery order and acceptance tests

- **Prove the round trip first.** From Athena check `sase bob doctor`, `sase bob dispatch status`, actual ledger authority, `sase machine status apollo -j` and project eligibility. Use an isolated test project, a synthetic published bead, and a non-production controller. Test both submitters. Kill the connection after target acceptance, restart each side and demonstrate one bead, one budget debit, one target worker, zero local workers and one truthful return. Test missing, stale, duplicate and mismatched receipts, drop, re-tag, alias replacement, paused authority and an unreachable target. In a separate control, compare a normal remote prompt with the same project’s task launch. Record the target receipt and worker identity for each to distinguish enrollment trouble from an ignored selector. Do not enable the UI until an actual end-to-end test passes.
- **Readers before writers.** Update the bridge to understand v2 during transition and require v3 when targeting is enabled. The current bridge explicitly accepts only v2. Deploy the schema-aware Bob reader, plugin twins, safe preset edits and a startup/submit interlock against old readers on the dispatch host. For example, pin the routine to a checked executable pair and refuse to start if the requests schema or the targeted-launch capability regresses. Verify no old worker, scheduled binary or alternate desktop writer can silently downgrade the format. Inventory open requests and stashed drafts. Gate Mac machine edits and submission on the negotiated grammar, including restored drafts. An old binary cannot be made safe by a newer menu. Keep authoring disabled until compatible installations are verified. An older Mac client can also rebuild a bare opener during promotion. Require a capability on targeted writes from interactive clients or upgrade them before exposing those blocks.
- **Prove text fidelity.** Golden cases for both hosts, absent/present/invalid/stale and multi-item existing targets, shortcuts, catalog collisions, rapid typing, overtyping, undo, paste, IME, `%s`, `%s3`, clear, emoji, CRLF, embedded backticks, promotion/preload, same-text different-host merge, signed writes, target-only digest changes and release-skew refusals. Check reading and editing views, keyboard-only use and VoiceOver.
- **Measure the new costs.** Machine lookup is bounded by catalog text and one proposal reparse. The existing settled preview can return the guarded continuation. No vault scan, subprocess fan-out or gateway probe per key. Compare Mac p95 before/after with `scripts/dev/bench_capture` and `Scripts/capture-perf-report`. Aim for menu ≤50 ms and settled preview ≤150 ms. Budget misses or >20% regressions block landing. Require exact-SHA macOS CI.
- **Pilot only proven capabilities.** Start with one allowed private project and direct work, with a working way to see and answer unexpected gates. Explicitly refuse unsupported modes before claim. Next verify `#plan` and `#research_swarm` including their return paths, then expand the allowlist. Roll back by blocking new remote admissions and sends on **both** paths, keeping observation and compatible readers alive until all outstanding requests reconcile. Intake pause alone leaves other stages active. Never roll back to a reader that mistakes targeted fences for absent ones.

**Scope of evidence.** Source snapshots were bob-cli `3a2718667`, bob-mac-capture `a830ce43`, bob-plugins `7334c955`, sase-bob `e9a7716`, sase `0e140835f4`, sase-core `8281196d` and chezmoi `148a2b02`. Additional references are Bob's `docs/{agents,capture,vault-git-sync}.md`, the SASE remote dispatch runbook and the bridge's `docs/dispatch.md`. Tests here were parser, completion and disposable-vault probes. The wire changes, UI, performance targets and remote failure drills above are proposals. The real vault and fleet configuration were left unchanged. No agent was launched.

## Recommended solution

Ship **one machine picker and one dispatch writer**. Make **p** mean Apollo and **t** mean Athena, show the choice on the saved recipe, and keep that choice through approval, execution and review. Have Athena send one approved, published task to Apollo using a recoverable SASE operation. Have Apollo run the entire task and report its own outcome. The first milestone is a lost-reply test that ends with one Apollo worker and one correct Bob note. Once that passes, the shortcut is a promise worth putting in the editor.
