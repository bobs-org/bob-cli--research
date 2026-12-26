# Keep delegated work out of the GTD walk while an agent works

Independent research for `bob-cli-17u` · cdx · 2026-12-26

**Build the walk change. Leave `fresh` alone on both claim and return.** I reproduced the symptom with the current Bob executable. The task can start without a stamp, and assignment changes which branch of Pomodoro close runs. A date answers “when did I confirm this?” while the linked agent note answers “whose turn is it?” Both facts matter.

## What happened

The attached `video-1.mp4` shows repeated walk landings. At about 4.3 seconds, a task marked Running appears alongside PENDING notices saying “never confirmed.” At 8.8 seconds the same block ID, `fix-apollo-errors`, appears under a closed Pomodoro. The keystroke track shows bracket navigation and a switch back to the daily note. The clip establishes the symptom. It does not show an earlier stamp or the close operation.

I used `bob 0.10.0+281.g04fbdb1` with disposable synthetic notes, isolated home, config, lock and state, Dataview task settings, default one-day WIP interval and a clock fixed to 2026-12-26 09:35 UTC. I exercised the real capture, dispatch bind, update, freshness and walks commands. No live vault access was needed.

1. I captured a new task with the draft `Audit service @work:probe %o:agent` during a running Pomodoro. It was born `[*]` with a request tag, a live Today link and **no** `fresh`.
2. A dispatch claim consumed the tag, linked the agent, raised the checkbox to `[/]` and logged pickup. The task still had no stamp. Setting the agent to `running` left the task alone. The GTD walk stayed empty while the Today link was live.
3. Parking the one numbered link closed the Pomodoro without carrying the link forward. The task immediately became the sole PENDING stop. Changing only the agent note to `review` moved it to REVIEW.

I then parked five links together using an explicit park list. These were the observed results before any fix. The first four were Next tasks before binding or parking. The fifth was a control.

| Sequence | Stamp after both operations | GTD on Dec 26 | GTD on Dec 27 if still working |
| --- | --- | --- | --- |
| Claim first, no stamp | absent | PENDING | PENDING |
| Claim first, stamped Dec 25 | Dec 25 | PENDING | PENDING |
| Claim first, stamped Dec 26 | Dec 26 | absent | PENDING |
| Park first, no stamp, then claim | Dec 26 | absent | PENDING |
| Already WIP, no agent or stamp | absent | PENDING | PENDING |

**The order matters.** Once claim has promoted the task, close sees WIP and skips its promotion and stamping code. If park wins the race, close promotes Next and stamps it, and the subsequent claim preserves that date. Both orders eventually expose running work. The control shows why changing close for every WIP task would affect unrelated work.

I also changed the first four notes to `failed`, `review_thin`, `review` and `needs_you` respectively. The task file stayed byte-identical. All four appeared in the agent walk immediately. Only the two already due joined GTD REVIEW that day. All four joined REVIEW the next day. In another run a failure for an older request returned `stale_run: true` and left the current run active. A failure for the current request did move the row into REVIEW.

## Where the behavior comes from

Paths below are relative to the named checkouts. I inspected source and tests in all five. The runtime evidence above is from Bob CLI fixtures, without a live SASE launch or Obsidian session.

| Checkout and revision | Evidence |
| --- | --- |
| sase `9a0afe815f58` | `src/sase/agent/host_completion.py:59–130` and `_host_completion_types.py:8–32` expose host verdicts, including waiting, failed and unknown. `src/sase/bead/cli_crud_return.py:19–59` records a return without closing the bead. A return alone cannot establish a usable result. |
| sase-bob `392f904d1fab` | `src/bob_sase/bob_client.py:530–565,672–726` calls Bob bind and update. `harvest.py:1050–1086,2050–2206,2796–2855` routes direct, plan and research work and publishes the agent note. `enforcement.py:275–317` maps host facts and bead evidence. Recovery may remain queued. Read the resulting note once rather than reconstructing those branches in GTD. |
| bob-cli `04fbdb1f7c54` | `src/native/agents/bind.rs:560–610,925–954` removes request tags and prior link spans and raises Ready/Next. There is no freshness deletion. Queued replay uses the same helper at `src/native/note_queue/dispatch.rs:465`. `agents/cli.rs:1155–1236` writes the agent note under its owner check. `agents/note.rs:842–907` guards older generations. |
| bob-cli, capture and review | `src/native/capture/plan.rs:7452–7478`, `docs/freshness.md:60–67,809–810` and `src/native/capture_pomodoro_close/linked_tasks.rs:636–692,1342–1345` explain birth and the early return for an already-started task. `src/native/freshness/state.rs:623–654,785–816` excludes Today and then makes unstamped or expired WIP due. `freshness/scan.rs:191–225` looks up agents only for rows still PENDING after Gmail. `freshness/state.rs:548–575` can promote a waiting row to REVIEW, but currently leaves a running row in PENDING. |
| bob-plugins `1dcfbded4043` | Under `plugins/bob-ledger-tools/src/`, `112-freshness-in-review.js:18–41,78–85` implements the same rule and watches for changes. `226-plugin-freshness-memo-build.js:253–297` applies it before queue and counts. `plugins/bob-navigation-hotkeys/src/470-keydown-and-freshness.js:5–16` consumes that queue. A Rust-only fix would leave the recorded Obsidian problem in place. |
| bob-mac-capture `f2ee9c51f134` | `Sources/CaptureCore/WalkAttentionModels.swift:103` uses `counts.walk` with a commitments fallback. `bob-cli/src/native/walks/mod.rs:139–173,187–211` already derives the mark from the shared review input. No Swift change is needed for the existing response shape. |

## Requirement adjustments and tradeoffs

**1. Silence ordinary delegated WIP only.** Define “assigned” from a valid, current agent note linked on the task's own line, for both manual binds and dispatch. Use the following precedence for an otherwise due PENDING row. The first applicable rule wins.

| Linked evidence | Proposed GTD result | Reason |
| --- | --- | --- |
| Any current `needs_you`, `failed`, `review` or `review_thin` winner | REVIEW, base PENDING | A question, launch approval, failure or result needs Bryan. A second running agent cannot hide it. Use the existing urgency and later-link tie break. |
| A current `held` or `unknown` state, damaged or missing evidence, unresolved indexing without usable facts, or invalid config | Ordinary PENDING | Uncertainty should never hide an actionable row. A held launch can have been handed to triage for good. |
| At least one current `claimed`, `queued` or `running` agent | No GTD stop or decision | This is the Running group already used by Agents Dash. The task remains WIP and accessible. |
| Everything else | Ordinary PENDING | A bare `#agent` request, refusal, completed history, `declined`, `accepted` or `dropped` does not establish active ownership. |

Ignore superseded notes with `next` and ignore returned runs sent back with `change_request` under the existing agent-walk rule. A current question still wins. During the gap before a replacement is linked, use ordinary cadence. Begin suppression as soon as the valid link and note are visible locally. A server's queued claim can precede that point. Do not hide by tag, task name, an unlinked note, or an inferred future generation.

This deliberately preserves independent obligations. A newer mail reply already in GMAIL, PRE/POST, a due project or recurring occurrence, and a task explicitly moved back to Next or Ready keep their own rules. A broader “hide every linked task” would lose those reminders. Today, snooze, blocked, hidden, scheduled and disabled-lane rules still apply. WIP capacity, the lane walk, the REVIEW badge and `]a` retain their current meanings. Sources include `docs/dispatch.md:1162–1201,1216–1228,1282–1308` in sase-bob, and `244a-plugin-agents-dash-model.js:47–55` in Ledger Tools.

**2. Resume normal review on return or failure.** An unstamped or overdue task like the ones in the recording will be immediately eligible for REVIEW when the waiting note arrives. For a task confirmed today, use `]a` immediately and GTD on its ordinary due date. This also handles “confirmed while the agent was working.” Clearing the stamp would undo that human answer and require a second task-file writer, with move, sync, retry and stale-generation hazards. A date-only stamp cannot distinguish confirmation before a return from confirmation after it on the same day. If every new result must independently interrupt GTD once, make that a separate product decision with per-generation acknowledgment. Comparing calendar dates or always promoting waiting tasks would either miss a return or bring the same answered row back.

**3. Keep assignment separate from liveness.** I would trust the stored state in the first change. Checking is a chip shown after an old observation. The underlying state remains running. Harvest may preserve the last observation on lookup gaps and normally writes quiet heartbeats only every ten minutes. A 25-minute presentation timer in GTD would require clock-driven invalidation in both clients and still miss manual runs without observations. The cost is that a stranded active note can suppress GTD indefinitely. Keep those tasks visible in WIP, the lane walk where eligible, and agent lists. If stranded work is common, surface it separately with bridge evidence. See sase-bob `docs/dispatch.md:1236–1254` and Bob `docs/agents.md:545–549`.

### Why this is a deliberate behavior change

The current behavior matches the December 25 contract. `decisions:review-walks-in-its-own-group` explicitly makes REVIEW a regrouping and leaves same-day returns to the agent walk. `decisions:review-walk-is-tiered` supplies daily review. The narrow change is an eligibility exception for delegated PENDING rows. After applying that exception, REVIEW still only regroups eligible rows. Document the exception and replace the old invariant that removing agent data always preserves the whole queue. Preserve `decisions:agent-walk-counts-waiting-tasks`, `decisions:review-is-read-from-the-agent`, `decisions:review-attention-follows-the-walk`, `decisions:today-is-read-from-the-ledger`, `decisions:task-lanes-are-sticky`, `decisions:gmail-tasks-walk-in-their-own-group` and `decisions:queued-claims-land-on-edited-tasks`.

Stamping every claim would count automation as confirmation and only buy one interval. Stamping every park would also change the unassigned control and miss tasks never linked to Today. Turning off WIP review would remove human WIP and due REVIEW together. Filtering only at navigation time would leave false counts and potentially a lit selector with nowhere to land.

## Implementation guidance

- **Rust.** Extend the cached frontmatter reading behind `src/native/walks/agents.rs::read_run` and the existing line scan. Today `Reading::Settled` collapses running and finished states, and `Waiting::agent()` collapses unknown and no waiter. Preserve enough detail for the table above in one pass. Keep the current waiting-only projection for `]a`, lane counts and section placement, including its distinction between known and unknown. Reuse exact folder, path, code masking, frontmatter and generation checks.
- **Review evaluation.** Pass the richer result from `freshness/scan.rs::review_rows_with` to `freshness/state.rs` for post-Gmail PENDING candidates. Give the active case no walk tier and set `decide = false` before queueing, grouping, ranking, limiting or counting. Preserve raw dates, keeps, lints and lane. The counts loop at `state.rs:1401–1456` counts decisions independently of tier. Merely skipping queue insertion leaves phantom decisions. Do not filter the underlying lane scan.
- **Obsidian.** Extend the shared lookup in `073-agent-walk-model.js` and `180c-plugin-review-lane.js` with the same internal distinction. In `112-freshness-in-review.js` return a copy for a suppressed row, with null tier, no decision, and an internal flag identifying the suppressed candidate. Keep base evaluations in the per-note cache untouched. Both memo assembly and single-row fallback use `freshnessRegroup` (`226-plugin-freshness-memo-build.js:257–274` and `230-plugin-freshness-api.js:530–537`).
- **Invalidate hidden rows too.** `freshnessReviewAgentsMoved` currently skips any tier except PENDING and REVIEW and compares just the waiting agent. It would miss both a suppressed row becoming visible and a PENDING row becoming active with a null waiter on both sides. Compare the effective disposition plus the winning agent for all three kinds of candidates in the full memo. Keep `227-plugin-freshness-memo-slice.js:307–323` coalescing. A heartbeat alone should do nothing. Check status and selector repaint even when the set of waiting links stays empty.
- **Compatibility.** Keep the eleven groups and existing wire fields. I would retain freshness schema 18 and walks schema 1 for an eligibility-only change under the version rule in `src/native/freshness/cli.rs:39–46`. Explicitly document the changed membership and totals in `docs/freshness.md` and `docs/walks.md`. Consumers that added PENDING and REVIEW to infer all date-due WIP must account for the exclusion. Coordinate the CLI and built Ledger Tools rollout. No migration, vault rewrite, new switch, or SASE protocol change is needed.

## Acceptance tests for the change

1. Repeat both operation orders above for no, old and current stamps, including a queued claim applied after a human edit. Check the exact stamp survives pickup, replay, supersession, return and failure. Include a task never linked to Today, a second open Today link, a midnight crossing, a disabled interval and unassigned WIP.
2. On a single overdue task with enough keeps to trigger decay, go from claimed to launch approval to queued to running to failed. Expect GTD counts **0 → 1 → 0 → 0 → 1**, with both stops in REVIEW, only those two snapshots counting a decision, and no change in the underlying checkbox or keep streak. A failure from an earlier request leaves the queue unchanged. Repeat with today's stamp and expect only `]a` to signal the waits.
3. Keep `tests/fixtures/freshness_in_review/vectors.json` in sync with `plugins/bob-ledger-tools/scripts/fixtures/freshness_in_review/vectors.json`. Change IR2, give IR10 and IR16 a real human PENDING control, retain IR4's waiting winner, and add active plus missing, held, redo, custom folder and agent-linked Gmail cases. Preserve the “regroup only” assertions for eligible rows in Rust `freshness/in_review_tests.rs` and JS `scripts/test-ledger-tools-freshness-in-review.cjs`. Separately assert that only the active subset disappears.
4. Update `tests/cli/freshness.rs::list_gathers_due_waiting_tasks_in_review` and `tests/cli/walks.rs` S10/S12. S10 should drop from four stops and three commitments to three and two. With invalid config S12 still has four and three. Assert `walk = sum(by_tier)` before limits, Ready-only `due` unchanged, WIP capacity unchanged and attention off for an active-only queue.
5. In the plugin harness, change only the linked note, including running → held → running → review, deletion, reindexing, and a burst of updates while rebuilding. Check queue, ranks, next landing, footer, selector and `isDue` agree without editing the task or reloading Obsidian. Keep existing agent-walk and review-lane vectors green.

## Recommended solution

Ship one read-time rule in Bob CLI and Bob Ledger Tools. Skip an otherwise due ordinary PENDING row while its current agent is claimed, queued or running. Give any waiting agent precedence, and keep uncertain or held work visible on its normal schedule. Preserve the human confirmation date through the whole lifecycle. This removes the repeated GTD prompts in the recording and lets a genuine result, failure or question reach Bryan through the existing review channels.
