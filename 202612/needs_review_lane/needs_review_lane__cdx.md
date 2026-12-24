# Needs review · Give returned work its own place

Independent design research for Bryan · bob-cli-15t · 24 December 2026 · cdx

**Build it.** In two read-only samples, **38 of the 49** tasks that would appear under PENDING had already come back from an agent. Moving those 38 into REVIEW would put PENDING at **11/13**, under its limit. The useful action changes from “release work with Alt+N” to “inspect a result.” A second counter that leaves PENDING red would keep giving the wrong advice.

I recommend a real open **Needs review** checkbox, `[R]`, owned by Bob. A returned result is ready for a decision. Only Bryan decides whether the work is done. Let the existing agent note say what happened, the checkbox say where the task belongs, and the daily badge open the exact tasks it counts.

## What Bryan would see

The red outline in the supplied `image-1.png` marks the gap in the Work row below the day stats. The existing five chips already occupy about 965 of the 970 image pixels available there. A sixth chip at the same scale would cost roughly another 180 pixels. A loose wrap would leave CROWDED alone on a line. Give that space an intentional two-row layout. This mockup uses the observed split and illustrative neighbor counts.

```text
  TODAY   4/13       REVIEW  38/8       PENDING  11/13
  NEXT   15/21       READY  22/34       CROWDED   3 ↗

  30 over the review limit  ·  Open returns
```

Use the existing chip silhouette and align the three columns at their leading edges. The first row answers “what did I plan, what came back, what is still underway?” Keep the theme and root lines below the complete group. In a wide pane use one row. At the supplied width prefer two balanced rows. In a narrow split use two columns, then one, in the same reading order. Respond to the width of the note pane. Keep each label and fraction together at 200% zoom. If the optional snooze chip is present, keep it attached to TODAY as its forecast and wrap that pair internally before displacing REVIEW. No empty CROWDED slot when it disappears.

- **On a task**, give `[R]` a small outlined eye with a pupil, using a theme accent. Preserve a legible, unstruck title. Keep the existing agent link, machine, evidence count and click target. For this state, spell the agent chip “Needs review · 3 evidence links” or “Needs review · no evidence” with an amber evidence cue for the latter. Keep a visible “Partial” qualifier when applicable. Avoid a success check on an undecided task. In source mode the literal R is the fallback.
- **On the daily**, show `REVIEW n/8` immediately before PENDING. Use “Agent results awaiting review” in its accessible name and tooltip to distinguish it from the daily Reviewed statistic, the review-closed indicator, plan approval and the morning freshness walk. At 38, say “38 tasks need review, 30 over the limit. 2 more already planned today.” Compute the extra count from task identities, never from TODAY’s capped link meter. At zero show a quiet `REVIEW 0/8`. While data is unavailable show `REVIEW –` with a reason. The over-limit hint belongs below the chips. Do not add a toast for each return.
- **On activation**, open a compact, keyboard-accessible list headed “Needs review · 38”. Show the task title, short result, age, evidence and a source jump. Use the existing agent walk’s newest-first order with path and line as the tie break. Keep the oldest age visible in the header so an old result cannot hide behind the count. Enter opens the existing Agent Card for the exact link. Escape returns focus. Resolving a row refreshes the list and retains the nearest focus position, without auto-opening the next result or moving the editor. No bulk accept. A missing agent note leaves a working source jump and a clear repair message. An empty list says “All caught up.”
- **On a Today link**, retain the robot and machine. Show the same review mark in place of the WIP half-ring, including for off-clock links. The result remains discoverable through the agent walk even if it is hidden from the daily backlog.

The gradient should be the familiar stepped Work palette. Reuse `workBadgeTone` and `workToneClass` in ledger-tools `075-work-badge-tone.js`. Only the start border and soft fill change hue. Keep text at theme-normal contrast, tabular numerals, a visible focus outline and a text overage cue. Target 4.5 to 1 for small text against the composited fill in light and dark themes. [WCAG on contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) and [use of color](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html) explain the checks.

| Count with a limit of 8 | 0 | 1–3 | 4 | 5–6 | 7 | 8 | 9+ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Work tone | Grey | Blue | Green | Yellow | Orange | Magenta | Red |
| Over limit | No | No | No | No | No | No | Yes |

## Why this split earns a status

I compared the supplied image with two read-only `bob query` samples of the same day. The screen shows PENDING 49/13, a separate agent review indicator of 38 and an agent walk count of 39. Those three measures have different membership rules. Their numerical proximity is not proof of overlap.

| Observed on 24 December | First sample | Repeat sample |
| --- | ---: | ---: |
| Agent notes in review or review_thin before joining tasks | 80 | 81 |
| Visible WIP before excluding Today | 54 | 54 |
| Of those, linked to a current dispatch review | 39 | 40 |
| WIP linked into today's open ledger | 5 | 5 |
| Returned WIP already in that ledger | 1 | 2 |
| Estimated daily REVIEW after the split | **38** | **38** |
| Estimated daily PENDING after the split | **11** | **11** |

**Method and limits.** I joined open Tasks rows with own-line links under `agents/YYYY/` to exact agent-note paths and frontmatter. I excluded superseded and sent-back returns, used the visibility filters in `docs/plan.md`, and matched the day's dedicated links under open placeholders by note and block ID. Each of the 50 rows considered for the agent join in each sample had a single agent link. In the repeat sample all 40 returned tasks had distinct identities, reciprocal task links, dispatch origin, request and bead. The 40 included 27 plan, 10 research and 3 direct results, with 39 done and one partial. The 38 off Today included five thin reviews and **31 without a freshness stamp**. A “done with evidence only” rule or stamping everything on arrival would lose real signals.

Successive queries give estimates because the vault can change between reads. Dataview emitted ambiguous-link warnings elsewhere. I used exact paths for the agent joins and checked backlinks on the repeat sample. I did not reproduce the entire snooze resolver or the live editor cache. Counts can move. Use synthetic fixtures to check the arithmetic. I made no vault changes.

## Proposed adjustments to the brief

| Request | Proposed contract and reason |
| --- | --- |
| Switch when agents return | Switch only when the current **dispatch** result becomes `review` or `review_thin`. An agent exit, an open bead's return, a child close and a plan awaiting approval all mean different things. Manual binds keep their existing behavior. |
| Always from in progress? | The only automatic **entry** is `[/] → [R]`. All matched visible returns in the sample were WIP. That can change between claim and delivery. Preserve an intervening release, block, closure, cancellation or new assignment. The agent walk still surfaces the open exceptions. |
| Same freshness | Use the existing WIP clock, stamp and ordinary walk tier. No new interval, no automation stamp, no additional decay rung. A human freshness keep does not accept a result. |
| Badge and limit | Split the daily WIP section into two disjoint sets. Use `plan.max_review: 8` in chezmoi and a default of 8. A soft cap gives advice only. It never throttles dispatch, limits visible results or changes the ledger's plan status. |
| Queue changes | Use one versioned, guarded operation on the existing note queue. Explicitly stage activation because the checked-in server list is commented out. Keep the current agent reporting path working before activation. |
| Existing returns | Offer a one-time preview and explicit opt-in conversion through the same guards and queue. Future-only activation would leave most of the present overload in PENDING. |

## Where a result becomes trustworthy

1. **SASE owns the return record.** `sase/src/sase/bead/_project_mutations_return.py::record_return` can replace it while open and leaves status alone. `bead/model.py::BeadReturn` stores the outcome, verification, evidence or its absence and provenance. `bead/cli_detail_json.py` exposes return and close requirements. A generic hook here would fire too early, include non-Bob work and miss finalizer failures. Leave SASE’s bead states alone.
2. **sase-bob judges the run.** In `src/bob_sase/`, `task_types.py` defines Bob dispatch tasks. `sase_api.py::BeadRecord.finished` covers a done close and the special answer-held case. In enforced mode `enforcement.py::map_enforced_note` requires settled host completion and checks the return. `map_question_note` accounts for the answer. `map_research_note` checks the publisher and canonical report. `harvest.py` also handles delegated plans, recovery and older requests. A planning swarm can publish a report long before the sponsoring work finishes. Use its **final mapped state** across modes. Reuse `_write_note → bob_client.py::dispatch_update`, including its stale-run handling. No separate “mark review” call from a worker, child, researcher or finalizer.
3. **Bob owns vault mutations.** `src/native/agents/bind.rs::link_agent` raises Ready and Next to WIP, preserves WIP and leaves Blocked alone. Normal intake rejects blocked requests, but blocking can happen later. `agents/cli.rs::execute_update` currently locks, checks the note's `dispatch_host`, applies the update and atomically writes **only the agent note**. `agents/note.rs::apply_update` can log a stale generation without changing current facts. The trigger must inspect the post-update state, previous state, request identity and `stale_run`. The `changed` flag alone can simply mean new timeline history. Current terminal-to-terminal correction is possible. Treat human Accepted and Dropped as absorbing for later machine reports of that generation, and keep legitimate Failed → Review recovery.
4. **Obsidian displays several different views.** The agent walk in `src/native/walks/agents.rs` and ledger-tools `073-agent-walk-model.js` counts open task lines, picking Needs you before Failed before Review. It includes blocked, hidden, scheduled and planned rows, plus manual runs. The Agents Dash in `244a-plugin-agents-dash-model.js` folds dispatch generations by delegation. Neither `counts.review` nor the existing filtered dash is the daily badge numerator. Keep both views intact. Feed the new list from the daily section itself.

### Alternatives compared

| Design | What it gets right | Deciding cost |
| --- | --- | --- |
| Paint another count using the agent walk | Fast, no task writes | Leaves the 49/13 warning in place, includes off-scope tasks and provides no new task status. |
| Derive a review substatus on every read of `[/]` | Least write risk, immediate removal on redo, picks up old returns automatically | The Tasks dashboard still selects `status.type is IN_PROGRESS`. To deliver a true split it needs cross-note joins and invalidation in the dashboard query, native budgets, plugin budgets and walks. Raw Markdown and ordinary Tasks queries still say WIP. This is my fallback if a real symbol cannot be deployed. |
| **One managed open checkbox** | Source, Tasks filters and offline readers can distinguish the two with no agent-note join per row. Can change independently of the result after a human decision. | More writers and compatibility work. Needs queue enrollment, guarded entry and exit, and reader-first rollout. Worth it for this measured split and the request for a native status. |

Use one custom status **R · Needs review · ON_HOLD**, next symbol `/`, out of the ordinary creation cycle and unavailable as a generic set-status command. A raw toggle means “resume work” and leaves the result accessible through the agent link. A checkmark or toggling the task must never mean “I verified the agent’s result”. Explicit task completion remains distinct from Accept. Reuse the Agent Card for that decision.

The sampled registry has `/` as IN_PROGRESS, `*` and `?` as ON_HOLD, and `-` as CANCELLED. R was absent from the registry and all 731 open rows returned by the filtered Tasks query. Recheck for collisions on every client, including existing theme styles and excluded content, before enabling. The [Tasks filter contract](https://publish.obsidian.md/tasks/Queries/Filters) treats ON_HOLD as open and capable of blocking dependencies. A second IN_PROGRESS symbol would leak into the dashboard’s type-based PENDING query even as Bob’s slash-only `PENDING_QUERY` excluded it. TODO would leak into Ready. [Tasks status settings](https://publish.obsidian.md/tasks/Getting%20Started/Statuses/Status%20Settings) warn that duplicate symbols can be ignored. Bob's `dataview/tasks/task.rs::by_symbol_or_create` defaults unknowns to TODO. Require exactly one compatible registered definition, following `task_status_hooks/settings.rs::validate_blocked_status`. Fail closed on writing R when that check fails. Leave existing commands usable in unconfigured vaults. Validate the loaded settings on each client independently of repository fixtures.

## The state machine

Treat R as “this task is waiting for my review of this return”. It is at WIP strength for dependency propagation and freshness. Never propagate **R itself** to prerequisites, successors, repeats or children. Make entry a one-time event per qualifying transition. A periodic rewrite of every linked slash would undo Bryan's choice to resume work.

| Event or condition | Checkbox and result |
| --- | --- |
| Current claim on Ready or Next | As today, bind, log pickup once, raise to `[/]`. Existing WIP stays. |
| Claimed, queued, running, held, unknown, needs_you, failed or declined | No new review. Failed and needs_you retain their own attention channels. A corrected failure may enter Review later. |
| Valid review or review_thin on the bound current slash | Queue `/ → R`. A partial result qualifies if the bridge put it in review. Full ↔ thin and metadata-only updates cause no additional move. |
| Return after release to Ready or Next, block, cancellation or completion | Keep the current checkbox. An open row still participates in the agent walk under its own rules. A missing or ambiguous target needs investigation. Never resurrect a closed task. |
| Later block or future schedule | Derived `[?]` wins. Use existing recovery and tickler rules, with no saved previous status. The unresolved result stays visible through the agent link. |
| Link into Today or snooze | Keep R. Leave the daily backlog while planned. Re-enter it when no longer planned if still R and otherwise visible. |
| Human Accept | Use existing guarded completion and `accepted`. Already Done stays idempotent. Refuse canceled, recurring or unfiled questions as today. For an open Gmail task settle only the delegation and return a still-owned R to WIP so the reply remains open. |
| Request changes | `change_request` alone suppresses Review even though the note can still say `review`. Return a still-owned R to WIP in the human action. N+1 replaces the link through the existing superseding claim. Late N cannot move it again. |
| Human Drop or corrected non-review result | Remove only this generation's R, to WIP. Drop ends delegation and leaves the task open. Preserve any later human lane. |
| Explicit release, step down, task close, re-arm or manual resume | Honor the gesture and the normal work-log, dependency, recurrence and close rules. No implicit acceptance. A fresh valid claim starts in WIP. Reopening a task does not replay its old return. |
| Detached or damaged link on a stored R | Still count the visible R and offer a source jump and repair notice. Disable unsafe actions. Resolve by relinking or resuming work explicitly. Never manufacture review from a bare robot link. |

For Accept, redo and drop, re-read the current generation under lock. Validate the backlink and own-line link before touching a task, especially if the card was left open during reassignment. A bound task may have moved. Resolve a unique path and block with the existing move machinery. Never guess from a title, bare stem or a matching block ID elsewhere. Multiple links may still produce one read-only agent walk stop. An ambiguous assignment confers no write authority.

## Make queued transitions safe to replay

**The deployment trap.** `chezmoi/home/dot_config/bob/config.yml:395–400` has the `notes.servers` example commented out. I did not verify the installed settings or Mac enrollment. `note_queue/enqueue.rs::route` permits direct writing before a server has seen support for an operation. Merely using the helper does not guarantee queueing. Keep server-side review writes disabled until the applier supports them. Preserve normal agent-note updates and show a clear “Review status waiting for setup” diagnostic. Never silently convert a server-side review into a direct edit.

**Suggested implementation in bob-cli** (paths under `src/native/`)

1. **Decide under the existing maintenance lock.** For dispatch review transitions only, give `agents/cli.rs::execute_update` the queue projection used by `open_for_writing`. Preserve owner validation against the claiming note's `dispatch_host` and legacy default. Compare the persisted request with the incoming request. Require dispatch origin, nonempty bead and request, live exact link and matching bound identity, no `next` or `change_request`, and a real transition into the review pair. Skip stale timeline events. Keep ordinary progress updates cheap.
2. **Record one operation.** Add e.g. `agent_review_task` v1 to `note_queue/operation.rs`, with a typed planner in `dispatch.rs`. Include the existing one-task before/after evidence, target path and block ID, exact agent-note path, bead, request, transition identity and allowed source/destination. Validate that only the status byte differs. The semantic guard is stronger than a generic `edit_task`. Use the projected post-claim block, including queued anchors and links. Order after anchor → claim and all dependent changes even across a move. A held predecessor stays held. Do not append a pickup log, consume links, touch the recipe, stamp freshness or rewrite siblings.
3. **Commit together.** Use the `agents/queued.rs` pattern with `vault_rewrite::write_locked` for agent note and stream append as one recoverable batch. Keep a stable operation key per request and review transition, shared by full and thin review. Reuse an existing event on retry, including a delivered or dismissed one. Avoid the generic numbered retry loop for a replay. A correction out and back in needs a new transition identity, for example a persisted state-change ordinal in the request history. If the batch fails, no half-success reaches harvest. A retry must see both or neither. Expose `queued: true` additively as on claims. Keep `stale_run` and the schema-1 update envelope usable by current sase-bob.
4. **Replay by meaning.** Use the same pure planner for `projection.rs` and enrolled `delivery.rs`. Revalidate source symbol, note state, claimant, generation, backlink and exact live link on the latest block. Recompute against current bytes, allowing unrelated title, note and log edits. Respect a new block or schedule. Follow only proven moves. Already satisfied is successful. A proven later release, closure, supersession, redo or drop makes the old intent obsolete with an explicit no-change outcome. Ambiguous identities, competing edits to the binding, missing target or corrupt evidence become held conflicts. An unavailable capability waits. Reuse the conflict journal and delivery commit. Teach `delivery.rs::split_by_effect` to recognize legitimate supersession after a rejected push so it does not report a lost review for a task just accepted.
5. **Guard exits too.** For local human actions on the enrolled writer, settle the agent note and the matching R exit as one guarded change, or use the existing recoverable completion path for Accept. On a queueing server, route non-closing exits through the same ordered operation in reverse. Never bypass `check_nothing_queued` for acceptance. Ask the user to retry after sync if an earlier write would be overtaken. A pending redo changes the note facts, so replay must not paint an old R over the replacement claim. For a held or dismissed claim keep the result accessible and diagnose the mismatch. Never automatically redraft or force it.

**Concrete race.** The Mac sleeps while a server queues an anchor and a claim. The agent finishes. The server sees the projected slash and queues R behind the claim. Bryan adds a child note. On wake the applier rechecks the request, preserves the child and changes only the checkbox if all prior guards pass. If that edit invalidates the *claim's* existing intent digest, the claim holds and R waits too. If the task was instead completed after claim delivery, the review operation leaves it closed. The agent note can arrive first. Until the actual checkbox lands, the daily counts follow the stored task, and the agent chip or walk can already announce the result. Never optimistically add a second copy to REVIEW.

## Implementation impact and boundaries

| Surface | Required work |
| --- | --- |
| Task status | Add R to the open-symbol and completable sets in `agents/requests.rs`, `task_complete/mod.rs`, `agents/accept.rs`, `walks/agents.rs`, capture selection including `capture_active_tasks.rs`, and their plugin counterparts. Preserve the existing WIP-compatible machine lane and picker group where contracts require it, carry the raw symbol and add a distinct review flag for consumers needing it. Keep re-dispatch eligible so `sase-bob/src/bob_sase/scan.py::task_refusals` and `reactions.py::_redo_check` do not label it blocked. A replacement bind must explicitly clear R. Audit completion, cancellation, dependencies, project propagation, sync merge, archive, undo and picker filters for hardcoded symbol sets. |
| Reconcile and grouping | In `task_status_hooks/{model,sync,settings}.rs` distinguish the actual glyph from its effective rank. Preserve R on ordinary link, unlink and reconciliation. Blocked wins. Keep R in the existing active group in `task_status_groups/mod.rs`, counting it once in the combined group with an inclusive label. Avoid moving sections during the queue edit. Audit `task-status-cycler/src/010-core.js` open and close sets separately from its fixed manual cycle. |
| Freshness | Add an R query beside `dataview/tasks/mod.rs::PENDING_QUERY`. Include R in `freshness/scan.rs` review inputs and map it to Pending for `freshness/state.rs` and ledger-tools `100-freshness-evaluate.js` only where WIP behavior is intended. Keep its real symbol for counts. Extend the explicit symbol checks in `freshness/scan.rs::upkeep_today` and the checklist scope, and mirror those in JS. A human keep on `[R]` remains outside upkeep. `pending_interval` overrides ordinary intervals when enabled (1 day here). Missing stamp is due immediately in scope, today's stamp suppresses today's stop, and `false` disables ordinary lane review. Preserve project, Gmail, checklist, recurring, hidden, blocked, planned and snooze rules. Keep WIP decay by consent, with the result still reachable through the agent walk after a step down. |
| Counts | For the daily, use the same base visibility as PENDING, exact R, exclude dash itself and the union of Today and planned snoozes. Count each task once. Keep whole-lane counts inclusive of planned rows for tooltips and `plan_budget/mod.rs`. Give `bob plan` an additive review meter, including an over-cap warning only for strict excess. Keep PENDING slash-only. Filter R out of `walks/mod.rs::lanes_family` and the plugin WIP walk. Keep `]w` focused on excess WIP/NEXT/READY and `]a` on waiting tasks. No fourth pressure term or new key. |
| Daily UI | In `bob-plugins/plugins/bob-ledger-tools/src/` extend `050-plan-budget.js`, `070-ready-and-review.js`, `180-plugin-plan-and-ready.js`, `340-dashboard-views-and-plan-block.js` and `290-plugin-today-and-location.js`. Use a separate `reviewTasks` model. The existing `review` input is the NEW/ROTTEN breakdown. Avoid reusing its CSS or lint. Include the accessible summary, placeholder, list and live refresh on older dailies. Reuse the warm Tasks snapshot, Today and snooze caches. Use cached agent facts for detail, with invalidation on frontmatter and link changes, never a subprocess per paint. Build from fragments. |
| Actions and navigation | Reuse `142m-agent-chips.js`, `149a-task-link-agent-marks.js`, `271l-plugin-agent-card.js` and existing gated actions. Add R to `073-agent-walk-model.js` and matching navigation guards. Keep `]a` read-only. The new list is reachable without introducing a vault page or changing dashboard files. R is outside the existing dashboard PENDING query. If dashboard parity is desired, expose the same list through a plugin view. |
| Configuration and clients | Add `plan.max_review` beside `max_pending` in Rust `config/plan.rs` and the JS parser. Require a positive integer in the shared range, missing/null defaults to 8, invalid values follow existing strict CLI and warned UI fallback. Set **8** explicitly in `chezmoi/home/dot_config/bob/config.yml`, retain the 13/21/34 caps and `freshness.pending_interval: 1`. Keep positional `walks` and Mac counts stable. Check Mac pickers, glyph presentation and strict decoding of any affected payload. Compute no new review logic in Swift. |

## Rollout and proof

**Start with readers.** Add fixtures and all open-task support before emitting R. Register the compatible Tasks status through the owner's normal settings workflow. Check for collisions in loaded settings, source, Live Preview, Reading view and Tasks results. Add the cap independently. Update the Bob contract docs, especially the current guarantee that update, redo and drop leave task lines alone. Preserve wire compatibility where possible. Mark any CLI or JSON break with `!` and use the scheduled release train.

**Enable queueing separately.** Follow `docs/vault-git-sync.md` under “Turning it on”. Update and sync all machines first. The owner enrolls the Mac and syncs twice. Each server must see one active published applier and the new v1 capability alongside the existing ones before enabling `notes.servers`. That key also changes claim, refusal and reference intake behavior, so keep it separate from the cap edit. Verify one test return through delivery. A sleeping or downgraded applier must leave work queued. Never use a timeout to write through. This study made no enrollment or settings changes.

**Bring existing work along carefully.** Preview reciprocal, current, unambiguous dispatch review links on slash tasks, including planned rows. Report counts and reasons for skipped tasks. Let the owner select the conversion once, through each original dispatch owner, with the same request keys and revalidation at delivery. Skip evidence of intervening release or reassignment. Never run a nightly sweep. If rolling back, stop producing transitions, drain or resolve queued changes first, keep readers installed and explicitly preview any remaining R → slash conversion before removing registry support.

**Acceptance cases for synthetic vaults**

- Run the bridge matrix against `sase-bob/tests/test_enforcement.py`, `test_harvest.py` and `test_reactions.py`. Include raw return before close, failed finalizer, approval gate, researcher publication with planner still active, missing report, verified project completion, partial, thin, declined, special question and legacy paths. Assert a single qualifying transition.
- Extend Bob's `agents/{dispatch_tests,claim_tests,accept_tests,redo_tests,drop_tests}.rs` and `note_queue/dispatch_tests.rs` with delayed claims, owner mismatch, repeated and stale updates, superseding bind, fresh child edit, move, twin IDs, stale card, Gmail, unanswered question, redo before delivery and refused enrollment. Crash between files, retry, simulate a failed push and check for one outcome, no lost edits, no extra pickup, no reactivation of a dismissed transition.
- Pin shared Rust and JS cases beside `tests/fixtures/walks/{agent-attention,planned-today}.json`. A fixture of 54 WIP-family tasks with 40 returns, 5 planned and 2 in both yields whole REVIEW 40, whole PENDING 14, section REVIEW 38 and section PENDING 11. If other lanes are below cap, `w` is quiet and the review chip alone shows this excess. Verify the same result if one planned row is both snoozed and linked. A fresh stamp changes due membership only. Compare missing stamp, 1-day, multi-day and disabled lane review and the consent-based decay behavior.
- Extend plugin tests for `work-badge-tone`, `agent-walk`, `lane-walk`, day-strip hosting and the new list. Cover 0–9, large counts, invalid cap, cold index, midnight, an older daily, with/without snooze or CROWDED, light/dark, zoom and keyboard. Verify every displayed count equals the number of reachable rows from that chip. Validate Mac `a` and `w` against shared JSON. Use the project check workflow and the Mac CI gate if Swift changes.

### Evidence and governing decisions

Source revisions inspected, with paths in the relevant sections above.

| Repository | Revision | Boundary |
| --- | --- | --- |
| bob-cli | `b36229fa84cf` | Task files, agent notes, queue, freshness and plan budgets |
| sase | `25ab53dd15d5` | Generic returns and close guards |
| bobs-org/sase-bob | `f4851c67bf73` | Dispatch, harvest, reactions and publisher checks |
| bob-plugins | `da8191dede1b` | Ledger Tools, navigation and task-status-cycler |
| chezmoi | `793ce5b0b6be` | Bob settings source |
| bob-mac-capture | `f2189e9563d1` | `Sources/CaptureCore/WalkAttentionModels.swift` and `CaptureAgendaPresentation.swift` |

Respect `decisions:machine-owns-agent-request`, `decisions:servers-queue-note-writes`, `decisions:sync-merges-task-blocks` and `decisions:conflicts-stay-lit-until-answered`. The proposed operation extends today's limited list of dispatch writers. Keep `decisions:task-lanes-are-sticky`, `decisions:projects-block-from-prj-line`, `decisions:today-is-read-from-the-ledger`, `decisions:ready-is-freshness-gated` and `decisions:questions-file-before-done` in view. The new checkbox distinguishes returned work from WIP, extending the earlier choice to let WIP cover waiting work. It does not introduce a Submitted lane.

Keep `decisions:agent-walk-counts-waiting-tasks`, `decisions:w-count-reads-lane-excess`, `decisions:review-walk-is-tiered`, `decisions:recurring-occurrences-walk-when-due`, `decisions:gmail-tasks-walk-in-their-own-group`, `decisions:review-attention-follows-the-walk` and `decisions:task-decay-is-one-ladder` governing their respective walks and actions. This report proposes a product change for approval. It does not change those decisions, the repositories’ behavior or the vault. I inspected source, the supplied image and aggregate data. The UI and queue changes still need implementation and testing.

## Recommended solution

Ship **Needs review** as an open `[R]` status for current, returned Bob dispatches. Move only a still-bound WIP task through the existing enrolled queue, keep the WIP freshness clock, and let Bryan decide the outcome in the Agent Card. Put **REVIEW** between TODAY and PENDING with a soft limit of **8**, the shared Work colors and a direct route to the tasks counted. The clearest sign of success is that the same morning can show **38 reviews waiting and just 11 tasks pending**, with every task accounted for once.
