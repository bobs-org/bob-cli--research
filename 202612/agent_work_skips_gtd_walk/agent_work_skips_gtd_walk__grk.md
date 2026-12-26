# Agent-assigned tasks should leave the morning GTD walk

Bead `bob-cli-17u`. Anchor `sase_bob.md#^fix-sase-bob-task-freshness`. Researched 2026-12-26 against bob-cli, bob-plugins, sase, and sase-bob. Vault reads are read-only.

## Recommendation

Keep `[fresh::]` exactly as it is on claim, on return, and on failure. Change morning-walk membership in both freshness evaluators so a task whose agent is **working** (`claimed`, `queued`, or `running`) drops out of `]s`, and a task whose agent is **waiting** (`needs_you`, `failed`, `review`, `review_thin`) still enters REVIEW when the lane interval says it is due.

The goal is right. The proposed lever is wrong. `[fresh::]` records the last day a person confirmed the wording. It does not record who owns the next action. Using it as an assignment flag fights `decisions:fresh-confirms-at-birth` and `decisions:review-is-read-from-the-agent`, and with `pending_interval: 1` it only hides a stamped task until the next morning.

No change belongs in sase or sase-bob. Neither writes `[fresh::]`. sase-bob claim is `Draft._bind` (`src/bob_sase/draft.py`), which calls `bob.claim`. The task-line write is bob-cli's.

## What is actually happening

The filmed tasks were never stamped. Claim did not remove a property that was not there.

| Task | Line on 2026-12-26 | `[fresh::]` |
| --- | --- | --- |
| `bob.md#^wip-badge` | `- [/] #task Change the "PENDING” badge's name to "WIP!` plus `🤖 bob-cli-17s`, created 08:11 | absent |
| `bob.md#^green-done-agent-icons` | `- [/] #task Make it clearer which task links correspond to completed agents…` plus `🤖 bob-cli-17t`, created 08:13 | absent |
| `sase_bob.md#^fix-sase-bob-task-freshness` | the task under study, plus `🤖 bob-cli-17u`, created 09:10 | absent |

The same shape, still unstamped, is on `sase.md#^fix-zombie-answered-agent` and `sase.md#^fix-apollo-errors`. Claim preserves a stamp when one exists: `bob.md#^better-review-status` and `sase_bob.md#^use-hash-hash-for-gkeep` are `[/]` with an agent link and `[fresh:: 2026-12-26]`.

`docs/agents.md` ("Bind") and `src/native/agents/bind.rs` (`rewrite_line`, `raise_checkbox`) write the line once: consume the agent tag, put the robot link before the trailing inline fields, mint a block id when missing, and raise Ready `[ ]` or Next `[*]` to `[/]`. They do not read or write `[fresh::]`. Queued `claim_task` uses the same `link_agent`. The lane-raise hook in `src/native/task_status_hooks/sync.rs` clears `[keeps::]` only, so a Ready keep streak cannot open a false decay card (`decisions:task-decay-is-one-ladder`). That clear is intentional and is not this bug.

The walk path that matches the video:

1. Plain capture leaves the task unstamped (`decisions:fresh-confirms-at-birth`). Absence means "never confirmed" (`docs/freshness.md` §1).
2. While the task is linked from an **open** today Pomodoro, `is_today` keeps it out of `]s` (`decisions:today-is-read-from-the-ledger`).
3. `x*` closes that Pomodoro. On `2026/20261226.md` the 0705–0715 BUILD session is `[x]` and still lists `[[bob#^wip-badge]]` and `[[bob#^green-done-agent-icons]]` unstruck. A closed session is not an open Pomodoro, so `is_today` becomes false. The lane stays `[/]` because lanes are sticky (`decisions:task-lanes-are-sticky`).
4. Bryan's `~/.config/bob/config.yml` sets `freshness.pending_interval: 1` and `freshness.next_interval: 1`. The built-in default for both is also 1. In `src/native/freshness/state.rs` (`evaluate_without_checklist`) and the twin `plugins/bob-ledger-tools/src/100-freshness-evaluate.js`, a Pending or Next row with `fresh == null` is `laneDue` immediately.
5. REVIEW runs last and only regroups a row that is already PENDING when `waiting_on` says the agent waits (`overlay_in_review`, `112-freshness-in-review.js`). `src/native/walks/agents.rs` `read_run` waits for `needs_you`, `failed`, `review`, and `review_thin`. `claimed`, `queued`, `held`, `running`, `declined`, `unknown`, `accepted`, and `dropped` are settled. A running row therefore stays PENDING.
6. The walker footer says "never confirmed" because `fresh` is absent. The video on `bob.md` shows the two `[/]` rows with "Running on apollo" chips and that footer; `]]` is the `s` walk.

Fixture IR16 encodes the bug as current contract. `a.md:6` is `- [/] #task Pending [[agents/2026/busy|🤖 busy]]` with no stamp, and `agents/2026/busy` is `state: running`. The expected tier is `pending`, `pending_due` is 1, and `walk` is 12. IR2 expects the same for stamped-but-due `claimed`, `queued`, `held`, and `running` rows (`[fresh:: 2026-12-20]`, today in the fixture `2026-12-24`).

A stamp kept across claim would not have fixed the filmed rows. They had none. For a row that did have one, Ready's cadence is `freshness.interval` (3 days in this config, 7 by default) and Pending's is 1 day, so a stamp older than yesterday is due the moment the Today exclusion lifts. A stamp from today hides the row until tomorrow, including while the agent is still running. That is a one-day bandage, and it hides returned work the same way it hides running work.

Agent state also flips without a task-line write. `agents/2026/bob-cli-17t.md` went claimed → queued → running → `needs_you` (plan approval) → queued → running, all on 2026-12-26. The morning walk has to follow the note.

## Critique

This is a good product change. After `x*`, work an agent is actively doing should not sit in the morning commitment queue between projects and next actions. The queue is for decisions Bryan still has to make. `]a` and the agent chips already show the run.

It is a bad idea to implement that by writing `[fresh::]`.

- A stamp means "a person confirmed this wording on this date." Automation never stamps (`docs/freshness.md` §5; `decisions:fresh-confirms-at-birth`). An agent claim is automation.
- `decisions:review-is-read-from-the-agent` says an agent return never writes the task line, and no checkbox, tag, or field marks REVIEW. Clearing `[fresh::]` on return or failure is that forbidden write. It also lies: the wording was confirmed; the agent finishing does not un-confirm it.
- Clearing the stamp sticks. After `needs_you` flips back to `running`, the row stays "never confirmed" and therefore due for as long as the run continues. After drop or decline the checkbox stays `[/]`; a wiped stamp makes abandoned work look new.
- A new checkbox such as `[@]` (the someday task `bob.md#^assigned-task-status`) is a lane. Lanes are sticky, decay, capture syntax, and both evaluators. The agent note already has the state.

Keep-clearing on the raise to `[/]` should stay. It is decay bookkeeping, not freshness.

## Requirement adjustments

These differ from the two notes on the task. They are the recommended requirements.

1. **Do not "stop removing `[fresh::]` on claim."** Claim does not remove it. The filmed rows were born without it. Preserve that. Do not start stamping on claim either: a stamp is not "an agent is working," and a today stamp only hides the row until tomorrow.
2. **Do not remove `[fresh::]` when an agent returns or fails.** A due waiting row already moves to REVIEW. A row confirmed today stays out of `]s` until the lane interval elapses. That sentence is already in `docs/freshness.md` §4: "A task you already confirmed today does not come back when its agent returns later that day. `]a` covers it." Reversing it would make Alt+F unable to dismiss a waiting row, because the overlay would put the row straight back. `]a` and the REVIEW lane remain the same-day surface.
3. **Held is not "assigned" for this filter.** `]a` does not count `held`. A long hold should still surface on the one-day Pending cadence so Bryan can notice a parked run. `declined`, `dropped`, `unknown`, `accepted`, and a row with no readable agent stay on ordinary freshness. Unknown must not hide a row (`Waiting::Unknown` is not waiting, and `docs/freshness.md` §4 already says "if Bob cannot tell, the row stays in PENDING").
4. **Today-linked, hidden, snoozed, future-scheduled, and not-visible rows stay out of `]s`.** A running task on an open Pomodoro is the Today walk's. A waiting agent does not pull a Blocked `[?]` row into `]s`; `]a` already includes blocked, snoozed, scheduled, and hidden waits.
5. **`change_request` (except on `needs_you`) and a `next:` successor stay settled.** IR3 already says a sent-back or replaced run does not wait. Do not treat that gap as "working." Ordinary freshness applies until the next `claimed`, `queued`, or `running` note is linked. A short appearance between redo and the next claim is acceptable.
6. **Waiting wins when both are linked.** Use the same most-urgent, later-link-wins scan as `waiting_on`. One `needs_you` link keeps the row in REVIEW even beside a `running` link. An unreadable sibling does not keep a known-running row on the walk. If every linked note is unreadable, the row stays.
7. **Do not suppress PRE, POST, GMAIL, or PROJECTS.** Gmail and project grouping already took those rows. The filter applies to rows that would otherwise be PENDING or NEXT.
8. **No sase change, no sase-bob change, no vault edit.**

## The rule

After the existing evaluation, including the GMAIL overlay and before the REVIEW overlay:

| Agent reading on the line | PENDING or NEXT row that is otherwise due | Any other tier |
| --- | --- | --- |
| Waiting (`needs_you`, `failed`, `review`, `review_thin`), and no fresher rule already excluded it | PENDING moves to REVIEW, as today. NEXT stays NEXT (only PENDING moves today; leave that). | unchanged |
| Working (`claimed`, `queued`, `running`) and nobody is waiting | Drop the tier. The row leaves `]s`, `walk`, `pending_due` or `next_due`, and `due`. | unchanged |
| Held, declined, dropped, unknown, accepted, `change_request` on a non-question, `next:` successor, or no agent | Ordinary freshness. An unstamped `[/]` stays PENDING and the footer can still say "never confirmed." | unchanged |

`base_tier`, buckets, chips, decay, and lane release stay on the base tier for rows that remain in the queue. A suppressed row is absent, so it has no decay decision that day. `]a`, the REVIEW dash lane, and robot chips do not change.

This amends walk membership that `decisions:review-walk-is-tiered` and `decisions:review-walks-in-its-own-group` describe as "due PENDING, then REVIEW if waiting." Working rows that those records leave in PENDING will leave the walk. Add a new decision, suggested keyword `working-agents-leave-the-morning-walk`, and supersede the affected sentences. Do not edit the old records in place. Also cite, without reopening them: `decisions:fresh-confirms-at-birth`, `decisions:ready-is-freshness-gated`, `decisions:review-is-read-from-the-agent`, `decisions:agent-walk-counts-waiting-tasks`, `decisions:queued-claims-land-on-edited-tasks`, `decisions:task-lanes-are-sticky`, `decisions:today-is-read-from-the-ledger`, `decisions:task-decay-is-one-ladder`, `decisions:bob-cli-releases-ride-a-daily-train`.

Related research that should stay closed: `research:202612/wip_vs_waiting` refused a stored checkbox for "started but not on today's plan," and `research:202612/needs_review_lane` chose read-time agent state over a stored mark. This recommendation is that same read-time choice, applied to leaving the morning walk.

## Where the code changes

Both engines, in one change:

- Rust. Extend `read_run` with a working reading for `claimed`, `queued`, and `running`. `waiting_on_line` keeps treating that reading as not waiting, so `]a` counts do not change. Add a sibling used only by freshness: true when no link is waiting and at least one link is working. `src/native/freshness/scan.rs` `review_rows_with` currently looks up an agent only after `evaluate` already returned PENDING. Look up working as well for PENDING and NEXT, then clear the tier when the sibling says working. `overlay_in_review` stays "PENDING plus a waiting agent."
- JavaScript. Twin the classifier next to the agent-walk model (`073-agent-walk-model.js` already treats `change_request` on a non-`needs_you` group as not waiting). Apply the suppression in the ledger-tools freshness pipeline beside `112-freshness-in-review.js`, for `tier === "pending"` or `"next"`, and only when nobody is waiting. Edit the fragment, run the package build, and do not hand-edit generated `main.js`. Deploy with `bob plugins sync` from the implementer.

`bob freshness` and the Obsidian `]s` walk share this queue. Suppressing in only one of them would desync the footer from the CLI.

### Contract

No new JSON field is required. The meaning of existing counts changes: a due `[/]` row with a running agent is no longer in `pending_due` or `walk`. Schema 18 was bumped for the same class of change when REVIEW stopped counting every due In Progress task as `pending`. Bump schema 18 to 19, and `api.freshness.version` 16 to 17, and mark the landing commit with `!`. Do not edit `Cargo.toml` versions or `CHANGELOG.md` (`decisions:bob-cli-releases-ride-a-daily-train`).

`docs/freshness.md` §4's formula gains the working case. The sentence that a same-day confirmation does not bring a return back into `]s` stays. §10's IR table and the schema-history paragraph change with the vectors. The glossary sentence for Task Freshness that describes walk membership is updated through the memory-write skill. Read `sase/memory/docs.md` before the doc edit.

### Vectors (`tests/fixtures/freshness_in_review/vectors.json`)

Today in that file is 2026-12-24.

- **IR2.** Summary today: "An agent in any other state leaves the task in PENDING." After the change, `claimed`, `queued`, and `running` leave the walk. `held`, `declined`, `unknown`, `accepted`, and `dropped` stay `pending`. Update `order` and `expect`.
- **IR10.** `a.md:1` "Moving" links `agents/2026/busy` (`running`) and is expected `pending`, last in the note. It leaves the walk. The case summary still needs a PENDING row in that note so "PENDING rows wait for their own group" has a subject. Replace that row with a `held` agent rather than deleting the assertion.
- **IR16.** `a.md:6` (unstamped running) leaves `order`. Recompute counts from the harness: `pending_due` 1 → 0, `walk` 12 → 11, and `due` drops by one if that row was inside `due`.
- **Add one case** that pins the adjustments: unstamped running `[/]` is absent; unstamped held `[/]` is `pending`; waiting with `[fresh::]` equal to today is absent from REVIEW; waiting unstamped `[/]` is `in_review`; a Today-linked running row stays absent; a line with both a running link and a `needs_you` link is `in_review`.

IR1 and IR3 stay. IR11 (`pending_interval: false` yields no REVIEW) stays, because nothing is due to suppress or regroup.

## What the implementers need

- Implement the rule above in bob-cli and bob-plugins together. Do not patch sase or sase-bob. Do not edit the vault.
- Write `decisions:working-agents-leave-the-morning-walk` through the memory-write skill, superseding only the walk-membership sentences this change falsifies. Update the Task Freshness glossary sentence the same way.
- Update `docs/freshness.md`, the IR vectors, and the schema/version numbers. Landing commit subject carries `!` if the schema bumps.
- Verify with `sase tool run check`, not a hand-rolled parallel runner. Then `bob plugins sync` so Obsidian matches the CLI.
- Check on the live vault, read-only: while `^green-done-agent-icons` and `^wip-badge` are Running and not linked from an open today Pomodoro, `bob freshness` omits them. A returned or failed agent on a lane-due task appears under REVIEW. A `[/]` task stamped today whose agent returns the same day stays out of `]s` and shows on `]a`. An unstamped held `[/]` stays in PENDING.

## How Bryan checks

Dismiss a Running assigned task with `x*`. Step `]s`. The task is gone from PENDING, and the footer no longer counts it as never-confirmed work he must triage. Open `]a` or wait until that agent asks, fails, or returns: the row comes back in REVIEW once the lane interval says it is due, without anyone deleting `[fresh::]`.
