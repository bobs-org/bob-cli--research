# Waiting for, WIP, and Today: research and recommendation

Researcher: **cdx** · 2026-12-06
Source task: `bob.md#^waitng-status`
Scope: independent research and requirements critique; no product or vault changes.

**Recommendation:** pursue the distinction, but implement it as a consistent view of the existing started-work lane and Today membership. Keep `[/]` as the durable state; show **WIP today** when linked today and **Pending** when not planned today. Reserve **Waiting for** for an actual external condition. Do not introduce an automatically maintained `[w]` checkbox for absence from today's ledger.

The strongest evidence is local: Bob already implements most of the requested distinction. Its dashboard separates TODAY from PENDING, and its park operation records started work without carrying its link forward. The missing piece appears to be consistent presentation and vocabulary, rather than a missing lifecycle state.

## 1. What the task actually requests

I read the task through read-only `bob query`, selecting `bob.md` and block ID `waitng-status`, then inspecting its adjacent list items. It contains a title and one requirement:

> Add new "waitng for" status!
>
> A task should either be able to be WIP and active (has an active task link in today's daily file) or Waiting, never Waiting and active or WIP and inactive.

There is no specified checkbox, transition gesture, waiting reason, follow-up policy, migration, review cadence, or treatment of Blocked, Next, and snoozed tasks. Those are open design decisions, not requirements already agreed upon.

The title and the requirement describe different concepts:

- **Waiting for** normally means another person, process, delivery, or condition must change before the next action can happen.
- **Not linked today** means this task is absent from today's selected work. It can still be immediately actionable.
- **WIP** can mean started and unfinished, selected for today, or being worked on at this instant. Those sets differ.

A half-written document left for tomorrow is not waiting for another actor. An agent job running overnight may be progressing even when no human work is planned today. Conversely, a task can be linked under a planned afternoon Pomodoro without anyone currently working on it.

**Assessment:** the desire to distinguish today's engaged work from outstanding started work is sound. Treating the complement of Today as evidence of external waiting would misdescribe the work and make status changes depend on the calendar.

## 2. What Bob already does

### The existing state model

| Fact | Existing behavior and evidence |
| --- | --- |
| Started work | `[/]` remains In Progress; several interfaces call its lane PENDING or WIP. Unlinking does not clear it. `decisions:task-lanes-are-sticky`; `src/native/task_status_hooks/sync.rs::task_transition` and `transition`. |
| Today | Derived from resolved dedicated Task Links beneath today's open Pomodoros. It is not a task field. `decisions:today-is-read-from-the-ledger`; `docs/plan.md`, “Today”; `src/native/plan_budget/today.rs`. |
| Dashboard separation | PENDING excludes Today and snoozed planned-today work. TODAY contains linked tasks, including Next and In Progress. `docs/plan.md`, lane membership and Snoozed forecast; bob-ledger-tools `070-ready-and-review.js`. |
| Whole-lane pressure | CLI PENDING counts include Today; dashboard section counts exclude it. These are deliberately different measures. `src/native/plan_budget/mod.rs::LaneBudget`; `docs/plan.md`. |
| Parking | `x*2` records work on task 2 and does not carry that link forward. The task remains started `[/]`. Another live copy can still keep it Today. `docs/capture.md`, closing outcomes; `capture_pomodoro_close/selection.rs` and `linked_tasks.rs`. |
| Review | Due unplanned started tasks already enter the PENDING review tier. Started work participates in the consent-based decay ladder. `decisions:task-decay-is-one-ladder`; `src/native/freshness/state.rs`. |
| Blocking | Open prerequisites, future schedules, and inherited project reasons override the lane. Recovery does not restore a hidden pre-block lane. `docs/task-status-hooks.md`, “Derived Blocked status.” |
| Gmail waiting | Exact `#awaiting_reply` plus a scheduled nudge date. A future date blocks; a reply removes the hold and can surface an eligible Ready task as a tickler. `decisions:gmail-reply-wait-is-a-tagged-hold`; `docs/gmail.md`, “Watch.” |

The parking contract explicitly says that PENDING supplies the waiting place while parking remains a close outcome, not another task status. This is unusually direct evidence that a new checkbox would duplicate a deliberate design.

### A live snapshot

A read-only `bob plan -f json` for `2026/20261206.md` reported:

| Measure | Observed value |
| --- | ---: |
| Whole PENDING lane | 7, cap 13 |
| Whole NEXT lane | 18, cap 21 |
| Unique Today tasks | 12 |
| Today tasks with `[/]` | 0 |
| Today tasks with `[*]` | 12 |
| Snoozed planned tasks | 0 |

Thus, at that read, all seven visible started tasks were outside Today. This validates that the distinction is relevant. It does **not** prove those seven tasks were externally blocked: the report contains no such evidence. Nor do these numbers establish a persistent overload problem; PENDING was below its cap.

This was one snapshot of a changing vault, not a longitudinal study or a transactionally pinned view across every query. No unrelated task titles are reproduced here. `bob plan` was used for Today because the decision record specifically warns against relying on headless Dataview for that membership.

### Policies a new checkbox would reopen

`decisions:task-lanes-are-sticky` records that Submitted/Waiting was previously rejected in favor of WIP as the quiet place for unfinished work. `decisions:gmail-reply-wait-is-a-tagged-hold` separately rejects a waiting checkbox and a separate wait date. These do not make reconsideration illegitimate, but they show that a checkbox is a change in architecture, not a small omission being filled.

Other governing decisions are `decisions:today-is-read-from-the-ledger`, `decisions:projects-block-from-prj-line`, `decisions:subprojects-inherit-project-blocking`, `decisions:unblocked-tasks-resurface-as-ticklers`, `decisions:recurring-occurrences-walk-when-due`, and `decisions:task-decay-is-one-ladder`. A display projection can preserve their lifecycle rules. A new persisted status needs an explicit account of which rules it changes.

## 3. External evidence and what it implies

GTD's official setup guide describes Waiting For as tracking commitments dependent on someone else and recommends regular review, at least weekly, with the waiting-start date useful for follow-up. That supports recording a concrete external expectation, rather than inferring it from an empty daily selection. The same guide treats My Day as a temporary selection rather than a replacement for the full lists. [David Allen Company, Outlook setup guide, printed pp. 11 and 18](https://gettingthingsdone.com/wp-content/uploads/2018/08/GTD_Outlook_2013-2016_sample.pdf)

The Kanban Guide defines WIP across the interval between a workflow's start and finish. Work does not cease to count merely because it is parked. This is a reason to preserve a total outstanding-started measure even if a focused “WIP today” display is smaller. It is guidance about useful accounting, not a requirement that Bob adopt Kanban terminology everywhere. [The Kanban Guide, May 2025, workflow and flow metrics](https://kanbanguides.org/the-kanban-guide/2025.5/)

Obsidian Tasks supports `ON_HOLD` as an open type: `not done` includes it, and dependency checks still treat it as open. A custom waiting symbol is therefore technically possible upstream. That does not make it compatible with Bob's symbol-specific readers. [Tasks User Guide, Filters](https://publish.obsidian.md/tasks/Queries/Filters)

The combined lesson is to keep **commitment**, **daily selection**, and **external availability** distinguishable. A single additional checkbox cannot encode all three cleanly without extra rules.

## 4. Options and their costs

| Option | Benefit | Principal cost | Judgment |
| --- | --- | --- | --- |
| Automatically swap `[/]` and `[w]` based on Today | Literal raw-Markdown implementation of the proposed rule | A second stored copy of a ledger fact; midnight churn; broad parser and writer changes; misleading external-wait interpretation | Reject for this task |
| Explicit `[w]` for a real external wait | Clear source-visible external condition | Does not satisfy “no WIP while unlinked”; overlaps Blocked/Gmail holds; needs review and recovery policy | Consider only if real waits cannot be represented adequately |
| Derive WIP-today/Pending from existing `[/]` and Today | Matches the useful distinction, preserves commitment and history, cheap rollback | Raw Markdown retains `[/]`; consumers without ledger context cannot display the contextual split | **Recommended** |
| Leave behavior unchanged and only document it | Almost no implementation cost | Inconsistent labels and confusing cards remain | Useful baseline, but likely insufficient by itself |

### Why automatic status swapping is unattractive

1. **Midnight becomes a lifecycle event.** Yesterday's links stop being Today. Without carrying or recreating today's selection, yesterday's WIP becomes Waiting even if its real situation is unchanged.
2. **Missing data becomes consequential.** A missing daily note, an unready plugin cache, a stale sync, or an ambiguous link must never be interpreted as proof of a business-state transition.
3. **Repair authority becomes ambiguous.** Given `[w]` plus a live link, should reconcile remove the link or change the checkbox? The answer should depend on the last explicit user action, which the pair of fields alone does not reliably establish.
4. **Ordinary operations multiply transitions.** Parking, dropping a link, finishing a session, snoozing, moving between placeholders, and reopening can all change the supposed status. Preview, undo, logs, and stale-preimage checks must agree.
5. **Review can silently change.** If `[w]` is `ON_HOLD`, it does not automatically enter Bob's current pending lane. `freshness::state::lane_for_row` specifically maps `/` to Pending and `*` to Next. Waiting could become a place review never reaches.
6. **Older readers do not uniformly understand it.** Gmail's `sync/scan.rs` currently defines open symbols as exactly space, `*`, `/`, and `?`. Its hold logic and archive classification also depend on known symbols. Unknown statuses veto some archive conclusions rather than acting as ordinary open tasks. A new symbol requires auditing these paths, not just configuring Tasks.
7. **It may hide commitment pressure.** Excluding Waiting from the cap can make a crowded system look empty without finishing or releasing work.

These costs would be justified by a need to store new information. Absence from today's ledger is already available.

## 5. Recommended requirements, with changes called out

The following are recommendations, not claims about the original task's intent.

| ID | Requirement adjustment | Reason |
| --- | --- | --- |
| R1 | **Replace “new status” with “consistent contextual display.”** Preserve `[/]` and its configured In Progress type/name. | Avoid a new stored copy of Today and a vault migration. |
| R2 | **Use “WIP today” for linked started tasks and “Pending” for unplanned started tasks.** Explain Pending as “started, not planned today.” | “Waiting for” implies a condition the ledger cannot prove. |
| R3 | **Apply the split to the started lane, not all tasks.** Ready, Next, terminal, and Blocked retain their existing meanings. | Today contains queued Next tasks too; linkage does not prove work has begun. |
| R4 | **Keep Snoozed/Later distinct.** Snoozed work is planned today but can lack a live link. | The proposed binary rule otherwise mislabels work deliberately scheduled for later today. |
| R5 | **Keep review and total visible started-lane pressure.** Relabeling does not remove tasks from review or reset their streaks. | Pending must remain accountable, not become a dumping ground. |
| R6 | **Specify “active” as Today, not running right now.** Planned placeholders count; historical closed links do not. | This follows the task's daily-link definition and Bob's existing extractor. |
| R7 | **A real external wait needs explicit evidence.** Use existing dependencies or Gmail holds where applicable; do not infer a waiting reason from unlinking. | Protects the meaning of Waiting for and reuses established recovery behavior. |
| R8 | **State availability must be explicit.** Show a neutral/unavailable state when required data is not ready, rather than asserting Pending. | Avoid confidently wrong labels during startup and refresh. |

**The main compromise:** these changes satisfy the useful distinction in Bob's dynamic views, not a rule that every unlinked source checkbox must stop being `[/]`. A plain Markdown reader and an unmodified Tasks status display will still say In Progress. If source-visible `[w]` is essential, that is a separate requirement with the larger implementation cost described below.

### Precise projection

For an ordinary task eligible for the existing started lane, let:

- `S` mean the task belongs to that started lane under the surface's existing eligibility rules.
- `A` mean its resolved `(vault path, block ID)` belongs to the canonical Today set.
- `Z` mean it belongs to the existing snoozed planned-today set.

| Condition | Contextual display |
| --- | --- |
| Required data unavailable | Started · availability unknown, or existing unavailable treatment |
| Terminal or effectively Blocked | Existing terminal/Blocked presentation; do not claim actionable WIP |
| `S && A` | WIP today |
| `S && !A && Z` | Later today / existing snoozed presentation |
| `S && !A && !Z` | Pending · not planned today |
| Not `S` | Existing Ready/Next/etc. presentation |

Use Today rather than the on-clock link budget: off-clock and exempt entries still count. Deduplicate by resolved identity. Use the existing definition for embeds, direct-child indentation, closed entries, struck links, and mentions. Do not introduce a second regex that calls every daily-file link “active.”

Existing native `/` selection and dashboard `IN_PROGRESS` selection are not identical for custom status symbols. Preserve each contract initially; if unifying them, explicitly define custom-symbol behavior and test it rather than changing it as an incidental cleanup.

A physically linked Blocked row can exist transiently before reconcile consumes the link. Preserve the raw Today fact for diagnostic purposes, but give Blocked precedence in the contextual work display. Do not change the canonical Today contract to hide the inconsistency.

### Gestures and lifecycle behavior

| Event | Recommended behavior |
| --- | --- |
| Link an existing `[/]` task today | It displays WIP today; ordinary link semantics apply. |
| Link a Ready task | Existing promotion to Next remains; do not call it started merely because it was linked. |
| Start Next work | Existing lane gesture/outcome writes `[/]`; its display reflects the post-write Today membership. |
| Close with `x*2` | Preserve normal work history and `[/]`; show Pending only if no other live Today link or snooze keeps it planned. |
| Remove one of several live copies | Remain WIP today while any valid copy remains. |
| Remove the last live link | Become Pending in the view; preserve the existing durable lane. |
| Snooze a started task | Show Later using existing snooze semantics; do not relink early to satisfy a new status invariant. |
| Daily rollover | Recompute the view; no checkbox rewrites, freshness stamps, log entries, or keep resets solely because the date changed. |
| Add a prerequisite or future schedule | Existing derived Blocked behavior wins, including current lane-loss semantics. |
| Complete or cancel | Existing terminal behavior; historical work remains recorded. |
| Reopen or clear a blocker | Existing recovery and successor-offer rules; do not invent a remembered WIP state. |

Projection itself is read-only. Existing explicit gestures can still stamp freshness or write logs according to their established contracts. In particular, “no stamp on projection” does not mean suppressing the stamp already owned by a link gesture.

## 6. Implementation boundaries and verification

This is an implementation recommendation, not a staged SASE implementation plan.

### Where changes belong

| Layer | Likely work |
| --- | --- |
| Bob CLI read model | Reuse `src/native/plan_budget/today.rs` and existing lane/snooze inputs. Add contextual presentation data only where a consumer needs it; preserve raw `status_symbol` and `status_name`. Keep `pending.count` semantics stable. |
| Obsidian presentation | Reuse bob-ledger-tools `dashboardLaneBudgetFromTasks`, Today identity/cache, and existing lane visibility. Make task cards, source-view decorations, dashboard copy, and relevant tooltips consistent. Do not add another scanner. |
| Obsidian gestures | Keep task-status-cycler and navigation lane writers unchanged for the recommended first implementation. Existing park/unlink/release actions already provide the lifecycle behavior. |
| Mac Capture | Audit `CapturePullInChoice.swift`, `CaptureTogglePresentation.swift`, `CapturePickerTaskStatus` consumers, and status presentations that distinguish `/`. Consume Bob-provided contextual data when needed; do not parse the vault in Swift. |
| Documentation | Clarify Started/In Progress storage versus WIP-today and Pending presentation in plan, capture, freshness, and task-card help. Do not casually rename stable machine keys such as `pending` or `in_progress`. |

The Mac audit found concrete naming variation: pull-in presentation calls `/` Pending, while toggle presentation names it In Progress. This supports a terminology audit. It does not prove every difference is a bug: some screens describe a durable transition and others a destination group, so replacing every string mechanically would be wrong.

For JSON, prefer optional additive fields such as a contextual display state with a documented unavailable case, introduced only on relevant endpoints. Do not change a stable field from its configured Tasks name into a date-sensitive label. Existing clients must remain correct when new fields are absent. A true CLI/JSON contract break must be marked with `!` under the release policy.

The Mac stays a thin client under `decisions:mac-capture-is-a-thin-client`. Interactive work must also satisfy `decisions:capture-keystrokes-have-latency-budgets`: reuse validated snapshots, avoid vault-scale work per keystroke, and measure any affected capture lane. For a display-only Obsidian change there is no reason to expand into Mac capture writes or grammar.

### Acceptance cases that matter

Use shared fixture expectations for Rust and JavaScript and fixture-driven Mac presentation checks where changed:

1. A started task with an open-placeholder link is WIP today even when no timer is running.
2. A Next task with the same link remains queued/Next, not started.
3. A started task linked only in yesterday's note or a closed session is Pending today.
4. Off-clock and exempt open entries count as Today; mixed prose, deeper descendants, and struck links do not.
5. Duplicate aliases resolving to one task count once; removing one live copy does not make the task Pending.
6. `x*2` preserves work history and `[/]`, with display based on the complete post-write ledger.
7. A same-day snooze appears in Later, stays out of Pending review as currently specified, and wakes using the existing mechanism.
8. Midnight changes the contextual state without changing task bytes, keeps, or logs.
9. Unready Tasks/Today data produces unavailable state, not a false zero or mass Pending classification; refresh on show/day change repairs the display.
10. Dependency/project blocks override the contextual WIP display; clearing them follows existing recovery rules.
11. A PENDING task remains reviewable and contributes to the existing whole-lane count after the display change.
12. Old CLI/new client and new CLI/old client combinations preserve raw status and tolerate absent contextual fields.

For actual implementation, run the affected Rust and plugin suites, shared Today/lane conformance checks, and a manual open-edit/undo/day-rollover check. Plugin work must pass its build checks and deployment workflow. Swift changes must compile and pass the repository's macOS CI requirements; a Linux-only result is not verification of those targets. No implementation tests were run during this research because no implementation was changed.

### Rollout and decision criteria

Start with the existing dashboard split and contextual task presentation. No task-data migration is necessary. The smallest useful acceptance exercise is to inspect the current seven Pending tasks, link one for today, park it after work, and verify that the labels answer the intended question without changing its durable commitment.

After ordinary use, evaluate whether Bryan still needs to record “who/what am I waiting for?” separately. If the remaining pain is lost follow-ups rather than ambiguous labels, that is evidence for an explicit waiting workflow. Useful signs are missed reply/agent-result follow-ups, repeated manual waiting annotations, or real external waits that cannot be expressed adequately with current dependencies and holds. Do not broaden this feature merely because another status is technically available.

## 7. If a real Waiting status is still wanted

A distinct waiting state can be worthwhile, but define it positively: **“I am waiting for a named external event; my next action is follow-up or resumption.”** It should be entered explicitly, not inferred from lack of a Today link.

Minimum decisions before implementing it:

- The waiting condition and review/follow-up policy must be visible. A date alone is not a condition; an undated hold needs a reliable review queue.
- Specify whether the date is the earliest allowed work date or a reminder to check. A missed reply date does not prove that the dependency was fulfilled.
- Decide whether link-to-resume explicitly clears the wait, refuses with an explanation, or requires a separate resume action. Reconcile must not silently choose the winner of a contradictory state.
- Keep actual waiting out of today's execution list until explicitly resumed, but keep it visible in outstanding commitments and review.
- Define interaction with dependency and project blocking, Gmail reply holds, recurrence, `^prj`, snooze, capture, undo, and archive/reopen writers.
- Define whether Waiting preserves a prior lane. Current Blocked semantics do not; adding restoration would reopen a larger architectural decision.
- Update all symbol-specific readers before any writer emits `[w]`. If chosen, `ON_HOLD` is a plausible Tasks type, but a new Bob waiting review predicate and transition table are still required.
- Migrate existing `[/]` tasks by human classification, never by “not linked today.” Several may simply be unfinished work to resume tomorrow.

For existing true waits, use the established Gmail hold for mail and an ordinary prerequisite when there is already a separately tracked deliverable. Do not manufacture fake internal tasks for every short delay or add a generic waiting framework to solve a naming problem. A manually scheduled follow-up can be sufficient if its text makes the expectation clear. Gmail's current nudge-date ownership is specific to its hold; any generic feature would need an explicit field-ownership design before sharing that date.

A new checkbox is justified only if source-visible waiting carries information Bob does not otherwise have and the follow-up policy is part of the feature. If the actual desired meaning remains “started but not in today's plan,” the derived view is the simpler and more accurate design.

## 8. Evidence and limitations

Local source revisions inspected:

- **bob-cli:** `44a9e2c0e2a52ef10878f527cc3d780401926e05`.
- **bob-plugins:** `c2a8a6863f8d2eacdc7c23d1216dabaab6c329a0`.
- **bob-mac-capture:** `ed8fccc14bf11f3c3cab66cd3a203f27ff68c904`.

Key implementation references, relative to their repository roots:

- bob-cli: `src/native/plan_budget/today.rs`, `src/native/plan_budget/mod.rs`, `src/native/task_status_hooks/sync.rs`, `src/native/task_status_hooks/model.rs`, `src/native/task_status_hooks/settings.rs`, `src/native/freshness/state.rs`, `src/native/capture_pomodoro_close/selection.rs`, `src/native/capture_pomodoro_close/linked_tasks.rs`, `src/native/gmail/sync/scan.rs`, `src/native/gmail/sync/hold.rs`, `src/native/gmail/sync/archive_scan.rs`.
- bob-plugins: `plugins/bob-ledger-tools/src/070-ready-and-review.js`; `plugins/bob-navigation-hotkeys/src/245-task-link-lane.js` and `542-lane-walk-model.js`.
- bob-mac-capture: `Sources/BobMacCapture/CapturePullInChoice.swift`; `Sources/CaptureCore/CaptureTogglePresentation.swift`; status-related presentation call sites in the capture UI.

Contract references: bob-cli `docs/plan.md` (Today, lane membership, snoozed forecast, In Progress marks), `docs/capture.md` (parking and close outcomes), `docs/task-status-hooks.md` (derived Blocked), `docs/gmail.md` (Watch), and `docs/freshness.md`. Governing decision bodies were read through audited `sase memory read`, not inferred from the report titles they cite.

The vault task was read through `bob query`; `sase repo open bob` was unavailable because the vault is not a registered linked repository. Read-only query access supplied the requested task and its child requirement. Source repositories were opened through `sase repo open`. No peer report, peer transcript, or peer findings from this swarm were consulted. No prior research report was needed. External sources were checked during this research; repository source observations above come from the local checkouts.

Limitations: this is source/contract inspection plus a live read, not an interactive Obsidian usability test. I did not classify the seven individual Pending tasks or measure review outcomes. The recommendation therefore has high confidence on architecture and moderate confidence on the best final wording. The remaining product question is whether Bryan primarily wants daily-selection clarity or a true external-follow-up workflow; the task's only concrete rule supports the former.

## 9. Recommended solution

**Implement a consistent contextual distinction using the state Bob already has.** Retain `[/]`, existing park/unlink gestures, review, and whole-lane accounting. Show **WIP today** for started tasks in Today, **Pending — started, not planned today** for the unplanned remainder, and the existing **Later** treatment for snoozed work. Keep genuine blocking and Gmail waiting behavior intact.

Treat the original request for a new persistent status as the explicit requirement change. This avoids midnight checkbox churn and preserves unfinished work without calling every pause an external wait. If subsequent use exposes a real follow-up gap, design explicit Waiting for around its condition and review policy as a separate feature. I would implement the presentation distinction first and would not add `[w]` for the current task.
