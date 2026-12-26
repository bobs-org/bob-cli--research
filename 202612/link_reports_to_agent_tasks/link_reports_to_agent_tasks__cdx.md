# Link the reading task to the task that commissioned the research

Independent research for bob-cli-188 · cdx · 26 December 2026

**Build the plain link. Keep the decision to close with Bryan.** I found the exact proposed direction on 27 of 29 matched research readings. In each of those 27, the saved label was `implemented by`. The useful automation is getting the right task under the cursor. Applying that label is a separate decision with real consequences.

My recommendation is to pass the **launch bead ID** through the existing research file hook. Bob can use it to find a verified dispatch claim and author one outgoing relation when the reading task is first inserted. Keep the current project routing, producer credit and keyboard commands.

## What Bryan would see

Suppose a task in `dev` requests research and the resulting reading goes to `platform`. The new reading in `platform.md` would look like this, with ordinary date fields omitted.

```markdown
- [ ] #task #ref [[ref/chat/queue_review|Queue review]] ^ref-queue-review
    - 🪢 **LINKS:** [[dev#^fix-queue]]
```

The original task keeps its existing robot link to its agent note. Normal reconciliation generates `LINKED FROM` on the original where writable. From the reading task, **Ctrl+Shift+L** opens Links to. The only outgoing relation is in CURRENT, selected first. **Ctrl+Enter** on it opens the label field. Choose `implemented by` and confirm the consequence to finish the reading, or press Esc and leave both tasks alone. Plain Enter on CURRENT removes the relation. With several links, select the right row first.

The two keys get to the editor. They do not by themselves commit a particular label. In Bryan's configuration, `implemented by` completes the **source** and attempts to move eligible open dependents to the target. Reversing the link could close the delegated task. Pre-applying the label could mark the report read before Bryan sees it. A plain relation does neither and adds no dependency, review answer, freshness stamp, schedule change, Pomodoro link or second agent assignment.

Evidence comes from chezmoi `home/dot_config/bob/config.yml:264–299`, bob-cli `docs/task-relations.md` §§2, 5–8, 18, 22–23 and LG3–6, and bob-plugins `docs/task-relations.md:111–161,237–262`. In `plugins/bob-navigation-hotkeys/src/`, see `304-relation-stage-view.js:575–605,738` and `426-picker-relation-stage.js:33–78,316–323`. This is a source review of the gesture. I did not exercise a live Obsidian session.

## Evidence from the vault

I used native, read-only `bob query` on the local vault. The figures below are aggregates. The starting set was 108 credited notes in `ref/chat` and 152 agent notes, including 136 dispatch claims, excluding agent values containing this bead ID. Only four credited names directly equalled an agent name, all outside research mode.

For a historical check, I generated the two expected publisher names **from each recorded dispatch bead** using sase-bob's dot-to-underscore rule and exact `.final` and `.linker` suffixes. I joined those to the reference's `agent` field before examining any task relations. This produced 29 unique research pairs across five projects, with reference creation dates from 21 to 26 December. Nineteen credited the lead and ten the linker.

| Observation on those 29 pairs | Count |
| --- | ---: |
| One reading embed and one resolvable claimed task, both with unique block IDs in their notes | 29 |
| Claim has `agent = bead`, `run = request`, and the task's own line links the claim note | 29 |
| Claimed line still carries a standalone `#agent` | 0 |
| Reading has one outgoing `implemented by` to that task, with its mirror | 27 |
| Reading has no outgoing LINKS | 2 |
| Original owns the reverse outgoing relation | 0 |
| Both tasks currently live in the same note | 8 |
| Reading task already archived / original task already archived | 19 / 5 |
| Agent note has `report_artifact` | 6 |

For reproducibility, the first DQL table selected `file.folder, agent, origin, mode, bead, request, project, state, file.frontmatter, file.outlinks` from `"ref/chat" OR "agents"` with `agent` set. I took the embedded block link and the claim's frontmatter `task`, queried `file.tasks, file.lists` for their exact homes, keyed by file and block ID, then checked direct children and resolved local links against their owner. I separately verified the literal single-entry LINKS grammar and the task-line backlink. The naming rule is in sase-bob `src/bob_sase/enforcement.py:197–234` and sase-research-artifacts `src/sase_research_artifacts/xprompts/research_swarm.md:159–170,204–205`. Dataview emitted 19 ambiguous-link warnings. None named a sampled endpoint, ref or claim note. Counts describe the current graph. They cannot establish who created an edge, when it appeared, the frequency of every dispatch type, or the accuracy of a future hook.

A separate check outside that strict name pattern found a turn-suffixed linker with the same labelled relation, three direct-mode matches pointing to their claimed tasks (two labelled, one plain), and **one plan-mode match whose reading linked to a different task**. That last case is a reason to start with research dispatches, including planning swarms. It also shows why even perfect provenance cannot select the eventual implementation label. These small groups are outside the table.

## Where the information lives

| Component | Verified behavior and source |
| --- | --- |
| chezmoi | `home/dot_config/sase/sase.yml:53–58` sets a before-commit fixer and, separately, the `sase-research-artifacts@research-highlights` **file hook** running `bob_research_capture` with a 300 s timeout. Change the adapter if necessary. Keep the hook declaration. |
| sase-research-artifacts | `src/sase_research_artifacts/provider.py:105–146` selects research sidecar ADDs from commit, sdd and finalizer, excluding drafts, the lead's intermediate output, assets and companion files. The adapter further checks the canonical path. Registering an explicit snapshot alone does not fire this hook. |
| SASE | `src/sase/sdd/_commit_store.py:168–218` and `src/sase/finalizers/commit_validation.py:351–372` feed detached hook batches. `src/sase/file_hooks/dispatch.py:32–100,245–275` saves project and producer attribution. `src/sase/file_hooks/runner.py:339–363` clears inherited hook values before exporting saved ones. See the [published file hook contract](https://sase.sh/reference/config/prompts-and-tools/#file_hooks). There is no dedicated launch bead export today. |
| chezmoi adapter | `home/bin/executable_bob_research_capture:68–136,162–175,390–471` can substitute lead credit for a linker if the sibling and hosted URL checks succeed. It probes Bob capabilities, passes `-g/-u`, `-P` and a stable name, and selects first capture, reread or overwrite. A URL failure can leave linker credit. |
| sase-bob | `src/bob_sase/draft.py:1648–1660` and `docs/dispatch.md:1045–1062,1472–1490` show the claim with the published bead ID, request, project display name and mode. The owner can be the lead or planner. The canonical publisher can be the linker. Planning swarms retain research mode. `src/bob_sase/harvest.py:2217–2310,2364–2377` needs later settlement evidence to report delivery. |
| Bob | `docs/agents.md:357–451,988–1016` and `src/native/agents/bind.rs:738–819` show why the tag disappears. The claim records a task link and replaces the trigger with a link to the agent note. A filename can acquire a numeric suffix. Supported moves and archive retarget the claim. The task is the endpoint, never the note under `agents/`. |

The key distinction is already implemented in SASE. `src/sase/bead/work_env.py:126–156` gives every research member launch provenance. Only the owner gets the assignment variable `SASE_BEAD_ID`. `src/sase/agent/launch_bead.py:1–18,146–166` records `launch_bead_id` in the turn metadata and consumes the launch environment at boot. `src/sase/agent/bead_binding.py:99–117` also records a later binding for that turn. An independent lookup by name or a detached process's ambient environment can identify a different generation. A member without recorded provenance must simply miss.

## Changes I would make to the brief

1. **Define “corresponding” as a verified dispatch binding.** Treat `#agent` as the trigger that started the work. Do not search open tags, read the task locator from quoted bead prose, follow a successor by default, or guess from titles, filenames, nearby commits, timestamps or project membership. The test is about the binding, so a research claim made through another route with identical dispatch facts can qualify. Manual `origin: bind` records cannot.
2. **Start with canonical research reports for `mode: research`.** Include planner-owned swarms. Exclude incidental reports from other modes, phase and land work without the exact claim, ordinary clips, unrelated manual creates, meetings and books. This narrower first release misses some useful direct-mode links. Measure those separately before widening. No new keybinding, prompt or required user action.
3. **Offer the link once, on a new reading.** Include a genuinely new numbered reading with its own explicit launch context. Leave in-place overwrite, adopted or reopened tasks, old notes, and scans of existing readings alone. Removing or relabelling must stick. Overwriting with a different producer preserves the old relation and deserves a low-noise diagnostic. The operator can choose a reread for separate tracking.
4. **Keep capture successful when proof is missing.** A report can exist before the plan is accepted or even if implementation fails. A verified link records where it came from. Missing, conflicting or stale proof should cost only the optional link. No automatic label, completion, reassignment, backfill, or background attempt to recreate a removed edge.

## Implementation I would choose

### 1. Carry one identifier through the existing file hook

In SASE, add an optional saved run value `launch_bead_id` and export it as `SASE_FILE_HOOK_LAUNCH_BEAD_ID` for attributed runs. These names and the Bob flag below are proposals. Obtain the value at event production from the specific turn's trusted metadata, alongside the concrete producer name (`src/sase/agent/identity.py:126–146`). Require the metadata to belong to that producer and project. Handle the sdd, normal commit and finalizer recovery paths equivalently. If the original context cannot be established, omit it. Never look up today's occupant of a reused agent name on replay.

Keep this auxiliary value **out of the batch key**. `_batch_id` in `src/sase/file_hooks/dispatch.py` hashes `asdict(event)`. Simply extending `CapturedFileEvent` changes keys even when a new field is null and could recapture a report on reconciliation. Pass the fact separately into batch payload construction, like URL enrichment, or freeze the old identity projection explicitly. Reuse the first saved batch. Clear the inherited hook variable before optional export even for legacy, anonymous and replayed runs. Do not forward task text, paths, request secrets or a copy of the metadata.

In chezmoi, keep the existing path filters, display attribution rewrite and recapture policy. Forward the validated identifier via an independent capability probe on the same help output, e.g. `-G, --link-agent-task CLAIM`, alongside the existing raw `-P PROJECT`. Here CLAIM is Bob's dispatch agent key, the exact bead string, independent of the display credit. Supply it as a separate argv value only for eligible new captures. Do not derive it from `-g`, require a hosted URL, interpolate it into shell text or retry an ambiguous failed create. Preserve the old call unchanged when the value or flag is missing. Keep the normal hook exit status.

### 2. Let Bob prove the binding

Keep the Bob API about Bob dispatch claims. It needs no SASE imports, prompt parsing, separate lookup of the SASE ledger, or changes to swarm roles. The adapter already passes the project display name as its raw parent argument. Use that exact input for the hook's project guard before parent alias resolution or fallback. If the API needs a distinct project value, carry it explicitly. Never infer it from the reading's eventual home.

- Under the existing intake lock, look for one valid agent note in the configured folder with `origin=dispatch`, `mode=research`, `agent=bead=CLAIM`, matching project, and nonempty `request=run`. Require uniqueness across years and possible suffixed stems, or skip on uncertainty. Pin the matching request and note identity for delivery. Persist only the claim key and project if local intake had to defer before validation. Reject malformed, dropped, superseded (`next`) and pending-redo generations. No requirement for Review or a completed bead.
- Resolve the note's current `task` wikilink to one actual checkbox by note and block ID. Verify the task's own line links back to that exact agent note. Use Bob's scanner, configured folder and link resolver. Refuse ambiguous, absent, self, duplicate, reassigned or malformed targets. Do not mint a target ID. A closed or archived task with intact proof is valid history. Always qualify an archive path and never write there.
- Use the actual final source path and ID, and check dependencies in either direction before producing a plain link. A pre-existing dependency wins. Express the edge through the ordinary canonical link and LINKS formatter with label `None`. Keep one managed line in its proper slot before ordinary warnings. Reconcile owns the mirror when enabled. This follows the creation-only Highlights writer documented in `docs/task-relations.md` §8.

Useful Bob seams under `src/native/` are `agents/store.rs:107–132,226–264`, `agents/links.rs:60`, `agents/residence.rs:45–100` and the parse/resolve/check pattern in `agents/accept.rs:136–209`. Extract a read-only resolver rather than invoking acceptance. `agents/requests.rs:1524–1558` searches live notes, so explicitly cover archives. For plain-link semantics see `task_dependencies/format.rs:36`, `task_relations/format.rs:33,77`, `capture/relations.rs:267` and `docs/task-relations.md` §§3, 5 and 22.

### 3. Author the relation where the reading is actually inserted

There are **two independent delays**. A rendered PDF may wait locally in `xlib/`. After ingestion succeeds, a server may still have only reserved the task for the enrolled Mac. Bryan's `notes.servers` lists athena and apollo (chezmoi `home/dot_config/bob/config.yml:425–432`).

| Path | Proposed behavior |
| --- | --- |
| Immediate insertion | Thread the optional intent through create and intake. Restrict it to a fresh, open, non-book `ReadingTaskKind::Birth` with an `Insert` action. Compose the child with the new block, checking the target and claim reads on each guarded attempt. |
| Deferred local intake | Persist the minimal intent in Bob's local state keyed to vault, reference type, stem and installed PDF digest, following the pending book-birth precedent. Recover only the exact match during drain. Clear it after verified filing or durable queue transfer. Never stamp private task coordinates into the PDF or treat imported marker text as authorization. |
| Enrolled-machine delivery | Queue the ordinary base block plus a typed claim hint in a negotiated `insert_reading` v2. Validate against the current agent note and reciprocal task line at delivery, then format against the actual destination and allocated ID. If proof fails, deliver the ordinary block alone. Keep takeover of an existing reading unchanged. |

Under `src/native/`, the closest precedents are `highlights_ref/meeting_birth.rs:1–12,351–364`, `highlights_ref/sync.rs:2866–2996`, `highlights_ref/reading_execute.rs:53–132` and `ref_tasks/insert.rs:75–141,220–232`. The direct writer retries after allocating an ID, so a link computed once outside that loop can go stale. Use the same read guards as placement. The existing direct pipeline can adopt a task after an interrupted birth, as documented at the top of `reading_execute.rs`. There is no need to add a second transaction. For deferred intent see `highlights_ref/intake.rs:297–405,948–985` and `highlights_ref/book_birth.rs:1075–1129`. Attribution can be inherited by reread and overwrite (`highlights_ref/create.rs:411–426`). Link intent must never be inherited.

**Why spend a queue version on one child line?** `highlights_ref/reading_queue.rs:86–156` already carries arbitrary children. But `note_queue/reading.rs:182–260,371–401` can adopt another task, change the source note, or remint the ID. A pre-rendered `[[#^id]]` could then silently point at another task. Even a qualified target can move before delivery. `InsertReading` rejects unknown fields. Follow `claim_task` version negotiation in `note_queue/operation.rs:36–156` and `enqueue.rs:69–166`. Keep v1 bytes when no intent applies, explicitly strip the hint on downgrade, and issue a diagnostic for the missed link. Preserve the base block in the operation so the existing enqueue key and duplicate checks remain stable. Never use server writes to bypass queue compatibility.

Both the in-memory projection and delivery run the same operation planner. Resolve against its staged `Evidence` and track the evidence reads, including a preceding queued claim that repoints an agent note. Do not recursively open a fresh queue projection inside that planner. If the claim is still missing or held, omit the optional edge. **Do not put the claim in the reading's hard `after` list.** A dismissed prerequisite dismisses its dependents (`note_queue/mod.rs:159–192`). That could lose the entire reading. See `note_queue/{projection.rs:56–118,dispatch.rs:419–460,delivery.rs:310–406}` and `conflicts/evidence.rs:88–155`.

## Alternatives and costs

| Approach | Assessment |
| --- | --- |
| Run `bob task relate` after create | Smallest script, weakest lifecycle. It can run before either task exists and takes a second lock and sync cycle. Re-adding a plain entry can erase a human label. See `docs/task-relations.md` MD9 and `src/native/task_relations/plan.rs:99–124`. Keep it available for deliberate manual edits. |
| Match names in the adapter using `bob agents list -f json` | Viable for a read-only experiment. Forward-rendering candidates avoids trying to decode underscores. Names can still be reused, turn suffixes vary and role names do not prove launch identity. The historical join measures demand. It cannot authorize a write. |
| Link during sase-bob harvest from report evidence | Stronger evidence of settlement for some workflows, but only six matched notes carried that field. Planning can run long after publication. Harvest would also have to find the correct reading version and wait for both queues. |
| Always infer links from stored producer credits, or periodically repair them | Would change old readings, inherit stale credit, and recreate removed links. A suggestion-only UI avoids persistent edits but would need new behavior for CURRENT and would lose ordinary relation navigation. |

The cost of the proposed approach is one optional SASE field, one adapter change, one Bob option, and careful handling at both deferred write boundaries. No new service, recurring scan or plugin feature is needed. If delivery scope must shrink, skip uncertain queued links visibly until the reader is upgraded. Shipping an immediate-only solution would miss the configured server workflow.

There is a real secondary effect even with an inert label. A generated backlink can enter sase-bob's Linked Tasks context. Its hourly check can add a note and eligible attachments for a newly linked task without a bead after the run stops, up to three days later. That record is additive. Removing the Bob relation later does not retract it. Keep all existing visibility and attachment checks and verify the public/private cases before enabling the hook. Never copy the report body via this feature. See sase-bob `docs/bob-contracts.md:354–402,466–516` and `docs/dispatch.md:1400–1422`.

## Release and acceptance criteria

- Extend SASE `tests/test_file_hook_dispatch_regression.py` and `tests/file_hook_engine/test_hosted_agent_url.py`. Cover planner-owned and lead-owned launches, publisher roles, continuation turns, no metadata, stale ambient variables, legacy batches and identical event keys on finalizer replay. Assert one hook run.
- Extend chezmoi `tests/bash/bob_research_capture_test.sh` and Bob's `scripts/dev/ref_agent_acceptance` in isolated fixtures. Cover linker credit substitution with and without a hosted URL, old Bob, hostile argument characters, missing provenance, ordinary captures, draft exclusions, overwrite and genuine new readings. No retry that creates another reading.
- Exercise `tests/cli/reading_queue.rs` and `src/native/note_queue/reading_tests.rs` with same-note and cross-note links, a queued claim, moved and archived targets, renamed source, ID collision, reassignment, corrupt claim, dependencies, v1 downgrade, held/dropped claim, offline drain, adoption and replay. Assert exactly one new reading and zero or one correctly resolved plain relation. A link failure never invents a target or blocks an otherwise valid reading.
- Check the actual shortcut in a disposable vault. CURRENT should show the right task first. Esc leaves it plain. A confirmed label triggers the normal source-only completion and configured dependent handling. A manual unlink or relabel survives a second sync, reconcile and overwrite. Check the mirror switch, archived-target exception and absence of changes to agent state and review counts.
- Deploy Bob readers on **all** machines before sending v2. Confirm the enrolled machine advertises support and old rows still drain. Ship the SASE field independently and enable adapter forwarding last. Report `linked`, `queued` or `skipped` with bounded reasons in existing diagnostics, without vault text. Review the first small batch for wrong links, missed eligible reports and unexpected bead copies. Disable forwarding on any wrong link, drain pending v2 work before downgrade, and leave authored history alone.

## Evidence baseline

I inspected bob-cli `a86803d0d`, SASE `667e4b5f0`, sase-bob `eafaa870e`, chezmoi `b0bb35445`, sase-research-artifacts `12d91105b` and bob-plugins `d0d7759e9`. Paths above are repository-relative. This was a read-only investigation of the product and vault. The proposed flag, export, queue version and acceptance tests have not been implemented or run.

The governing Bob decisions are `decisions:references-are-ingested-at-birth`, `decisions:servers-queue-note-writes`, `decisions:reference-parent-is-projected-eagerly`, `decisions:machine-owns-agent-request`, `decisions:task-owned-sase-blocks`, `decisions:task-deps-are-depends-on-links`, `decisions:relation-labels-carry-descriptions` and `decisions:task-text-stays-live-on-its-bead`. SASE's `decisions:canceled-bead-stops-agents` explains launch identity and name reuse. `decisions:host-owned-completion` and `decisions:project-labels-never-keys` govern the producer context.

## Recommended solution

**Ship a one-time, unlabelled reading → requesting task relation for verified research dispatches.** SASE should preserve the launch bead in the file-hook batch. The existing chezmoi adapter should pass it separately from producer credit. Bob should check the exact claim and add the link when the reading is written, including on the enrolled Mac. If confidence is lost, file the reading without a link. Leave `implemented by` and its consequences to Bryan.
