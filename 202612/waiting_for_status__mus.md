# Waiting-for status (^waitng-status): should Bob add one, and in what shape?

**Date:** 2026-12-06
**Question:** The `^waitng-status` task in `~/bob/bob.md` says: add a new "waitng for" status, with the invariant "a task should either be able to be WIP and active (has an active task link in today's daily file) or Waiting, never Waiting and active or WIP and inactive." Is this a good idea? What is the best implementation?
**Scope:** `~/bob/bob.md:65` (`^waitng-status`), current vault Tasks statuses, `bob task reconcile` / `docs/task-status-hooks.md`, `docs/freshness.md`, `docs/snooze.md`, `docs/plan.md`, `docs/today-marks.md`, Tasks plugin `data.json` custom statuses, related vault tasks (`^snoozed-task-status`, `^assigned-task-status`, cancelled `[^]`/`[&]` proposals, implemented `starts-after-before` / `distinct-blocked-tasks` / `snoozed-tasks` / Gmail reply hold).
**Governing decisions:** `decisions:task-lanes-are-sticky`, `decisions:task-status-is-derived`, `decisions:task-decay-is-one-ladder`, `decisions:gmail-reply-wait-is-a-tagged-hold`, `decisions:unblocked-tasks-resurface-as-ticklers`, `decisions:unblocked-tasks-are-offered`, `decisions:today-is-read-from-the-ledger`, `decisions:projects-block-from-prj-line`, `decisions:review-walk-is-tiered`.

---

## Bottom line

> **The need is real; the proposed shape is wrong.** GTD Waiting-For (blocked on a person or an external event with no vault task and no known date) has no clean home today, and the workarounds all lie. But a **new checkbox status is the most expensive and most precedent-hostile way** to fill it. Implement Waiting as a **tagged Blocked overlay** — a `#waiting` tag (or `[waiting:: ...]` reason field) plus an optional `[scheduled::]` nudge that derives the existing `[?]` through the current Blocked machinery — not as a new `[w]` symbol. Enforce the "never Waiting and active" half with the existing Blocked-link-consumption path; drop the "never WIP and inactive" half because it contradicts sticky lanes.

Concretely:

1. Do **not** add a checkbox symbol now (no `[w]`, no Tasks `customStatuses` entry, no new lane/rung).
2. Add `#waiting` (exact tag, with an optional `waiting:: <who/what>` reason) as a **Blocked reason** alongside `dependsOn` / future `scheduled` / `#prj_is_blocked` / `#awaiting_reply`. While present (or while its nudge date is future), the task derives `[?]`; when it clears, the existing Unblock + `[unblocked:: today]` tickler recovery applies unchanged.
3. Treat a live Task Link on a Waiting task exactly like a live link on a Blocked task: **consume it** in `bob task reconcile` (and at capture/keymap write time), per the existing "Blocked task links are consumed" rule.
4. Ship a read report (`bob waiting` or `bob task waiting` per `cli_rules.md` membership — see §6) and a distinct Blocked-reason mark, reusing the `distinct-blocked-tasks` rendering path, so Waiting rows are visually separable from dependency/schedule blocks without a new lane.

If Waiting volume later proves it needs its own walk tier, cap, or decay rung, promote to a `[w]` checkbox behind a new decision record. That promotion is explicitly the reopen condition below — do not pay for it up front.

---

## 1. What the one-liner actually asks

The task as written (`~/bob/bob.md:65-66`):

```markdown
- [*] #task Add new "waitng for" status! [created::2026-12-06] ^waitng-status
  - [ ] A task should either be able to be WIP and active (has an active task link in today's daily file) or Waiting, never Waiting and active or WIP and inactive.
```

Unpacked, this contains three claims:

- **(a)** There should be a new status called "waiting [for]".
- **(b)** WIP implies active, where "active" means "has a Task Link under today's open Pomodoros" (i.e. is Today per `decisions:today-is-read-from-the-ledger` and `docs/today-marks.md`).
- **(c)** Waiting implies inactive, and the two couplings are exhaustive and exclusive.

What it does **not** specify: the checkbox symbol, the Tasks plugin `type` (`TODO` / `IN_PROGRESS` / `ON_HOLD` / `DONE` / `CANCELLED`), `nextStatusSymbol`, `availableAsCommand`, lane vs. overlay semantics, precedence against Blocked/Snoozed/Scheduled, recovery rank, freshness/walk/decay/cap behavior, link-consumption behavior, capture syntax, keymaps, CLI, or migration. Every one of those is load-bearing — a status that does not answer them is not shippable. The title typo ("waitng") is a small signal of the same thinness.

Related context in the same file sharpens the picture:

- `^snoozed-task-status` (Blocked, `scheduled:: 2026-12-16`): "Snoozed should be a new task status!" with Bryan's own `_2026-12-01_ — Why?` — the same checkbox-shaped instinct, already questioned.
- `^assigned-task-status` (Blocked): new `[@]` status "for tasks that agents are working?!" with Bryan's `_2026-10-27_ — I'm not sure I love this one now. Maybe an agent log bullet would be better?`
- Cancelled precedents in `done/bob_done.md`: `[^]` verify (`^needs-verify-status`), `[&]` blocked/scheduled split (`^scheduled-blocked-statuses`) — both cancelled; `[B]` Blocked retired unused before Next existed.
- Implemented alternatives that absorbed earlier status proposals: `starts-after-before` (successor relation + offer, superseding verify), `distinct-blocked-tasks` (reason marks instead of a second blocked symbol), `snoozed-tasks` (Snoozed **section + link rows**, deliberately **not** a checkbox), Gmail reply hold (`#awaiting_reply` + `scheduled` nudge deriving `[?]`, explicitly rejecting a `[w]` checkbox).

The pattern is consistent: **Bob keeps the checkbox set tiny (Todo / Next / WIP / Blocked / Done / Cancelled) and expresses "why it can't move" as inputs (links, dates, tags), not symbols.** The proposal swims upstream of that entire history without acknowledging it.

---

## 2. The current model the proposal lands in

Current Tasks plugin config (`~/bob/.obsidian/plugins/obsidian-tasks-plugin/data.json`):

| Symbol | Name | Type | Next |
| --- | --- | --- | --- |
| `[ ]` | Todo | TODO | `x` |
| `[/]` | In Progress (user-facing WIP / machine lane `pending`) | IN_PROGRESS | `x` |
| `[*]` | Next | ON_HOLD | `x` |
| `[?]` | Blocked | ON_HOLD | ` ` (space) |
| `[x]` | Done | DONE | ` ` |
| `[-]` | Canceled | CANCELLED | ` ` |

Derived-status rules (`docs/task-status-hooks.md`, `src/native/task_status_hooks/`):

- **Lanes are sticky** (`decisions:task-lanes-are-sticky`): linking under today's open Pomodoros raises Ready to Next; `=x` sets `[/]`; **removing a link never lowers Next/Pending** — only explicit release (Alt+N / Ctrl+Shift+P lane row) does. The single carve-out is daily-note residence (R9).
- **Blocked is derived and overriding** (`decisions:task-status-is-derived` as amended, `decisions:projects-block-from-prj-line`): open `dependsOn` target, future `[scheduled::]`, blocked `^prj`, or (via Gmail) `#awaiting_reply` + future nudge ⇒ `[?]`, overriding every lane. No pre-Block lane is stored; recovery is to Ready unless linked today / recent activity / stronger transclusion path.
- **Blocked links are consumed**: live Task Links to effectively-Blocked tasks under today's open Pomodoros are removed in the same reconcile run (the prerequisites rise instead, per `decisions:capture-link-drops-blocking-deps`). This is the existing enforcement of "never Blocked and active."
- **Today is read from the ledger** (`decisions:today-is-read-from-the-ledger`): Today = open tasks with a dedicated Task Link under today's **open** Pomodoros (`docs/today-marks.md`, `docs/plan.md` TODAY meter). No tag/field/file-path confers it.
- **Snoozed is a same-day link parking**, not a status (`docs/snooze.md`, `decisions` via `^snoozed-tasks`): the `## Snoozed` row waits; while waiting the task is **not** Today (no 🍅, absent from lineups/walks/dash sections/`max_links`); `bob snooze wake` moves it to an untimed open Pomodoro. Multi-day deferral is `[scheduled::]`.
- **Gmail hold is the closest shipped "waiting"** (`decisions:gmail-reply-wait-is-a-tagged-hold`): exact `#awaiting_reply` + one `[scheduled::]` nudge ⇒ future nudge stores `[?]`; reply/bounce lifts it; lift recovers to derived Ready and runs the unblocked-tickler writer. The decision **explicitly rejects** a `[w]` checkbox, a separate wait field, and `[wait::]`.
- **Unblock recovery resurfaces** (`decisions:unblocked-tasks-resurface-as-ticklers`): automatic Blocked→Ready writes `[unblocked:: today]` (WRITE skips aside), making the task TICKLER in the next review; a keep on it neither increments nor resets `[keeps::]`.
- **Decay is one ladder** (`decisions:task-decay-is-one-ladder`): rungs WIP → Next → Ready → P1 → … → P4. **Blocked is an overlay, never a rung.** Each rung has its own keep allowance; the N+1th due keep opens the consent card.

---

## 3. Critique

### 3.1 The need is real

There is a genuine gap. Today, "I am waiting on X, with no date and no vault task for X" has no honest encoding:

| Workaround | What it lies about |
| --- | --- |
| Future `[scheduled::]` with a made-up date | Pretends a nudge date is a due date; pollutes ticklers |
| Fake `dependsOn` on a loosely related task | Invents a dependency; completion of the fake "unblocks" wrongly |
| `#awaiting_reply` on a non-Gmail wait | Hijacks the Gmail journal semantics; pollers ignore it |
| Leaving it Next/WIP with no link | Looks actionable in lane counts, caps, and walks when it is not |
| Snoozed | Same-day only by contract; unwoken rows become history at midnight |
| `starts-after` relation | Correct for vault-task handoffs, but an external person / shipment / approval has no task to point at; relations also never block by design |

GTD's Waiting-For list exists precisely for this: delegated / externalized items that are not actionable by Bryan right now but still need tracking and periodic review. The Neorg reference in the vault (`neorg_ref.md` ^i–^k_n) describes the same ontology. So: **yes, build something here.** The question is only what shape.

### 3.2 The invariant as stated contradicts sticky lanes

Claim (b) — "WIP implies active" — restates a pre-sticky-lanes world. Under `decisions:task-lanes-are-sticky`, **WIP-inactive is legal and intentional**: unlinking never lowers `[/]`/`[*]`; the lane protects dropped work by default ("sticky lanes protect dropped work by default, where #now did only if tagged before dropping"). The one bulk `#now` tagging covered exactly the 73 `[/]`+`[*]` tasks and was stripped the same day; the swarm-quiet-parking and Kanban pull-order rationales both assume parked-but-laned tasks exist.

Making "WIP and inactive" illegal therefore requires one of:

- **Auto-release on unlink** (WIP ⇒ release to Ready when the last live link goes): destroys the sticky protection the lanes were built for, reintroduces the status-lock trap the decisions reject, and would churn ~2–3 tasks/day of lane growth handling into silent forgetting.
- **Auto-link on WIP** (WIP ⇒ force a Today link): invents Today, contradicting "Today is read from the ledger, never written to tasks" and the retired-`#now` lesson.
- **A lint that nags about every parked WIP**: that is really a cap/review affordance, which already exists (`pendingBudget`/`nextBudget`, `w` lane-excess mark, daily review, decay ladder). It does not need a new status to work.

Claim (c) — "Waiting implies inactive" — is the sound half, but it is **already the Blocked rule**: "Blocked tasks keep no Task Links under today's open Pomodoros" (`decisions:projects-block-from-prj-line`), enforced by link consumption in reconcile. A Waiting status would need to re-specify exactly that consumption (which links, which notes are kept, what happens to prerequisites, what the recovery rank is) — i.e. re-derive Blocked. If Waiting does not consume, the invariant is unenforced; if it does, it duplicates Blocked's most delicate path.

### 3.3 A new checkbox is the highest-cost shape

A `[w]` (or any new symbol) touches every layer that learned the six current symbols:

- Tasks plugin `customStatuses` (symbol, name, type, `nextStatusSymbol`, `availableAsCommand`) on every host + sync-exclusion handling;
- `bob task reconcile` transitions, ranks, recovery, consumption, recent-activity grace, `🍅` markers (`src/native/task_status_hooks/`);
- ledger-tools freshness/walk (`reviewModel`, tiers PRE→…→TICKLER→ROTTEN→POST, `returned_on`/`returned_by`, `[unblocked::]`, `[keeps::]`);
- decay ladder (is Waiting a rung? an overlay like Blocked? what are its allowances? — the decision says Blocked is never a rung, so a second overlay needs its own precedence rule against Blocked/Snoozed/Scheduled);
- `bob plan` / dash TODAY·PENDING·NEXT·READY meters, lane budgets/caps, `blocked.md` / PROJECTS "Active & Waiting" Base (note: that Base name already uses "Waiting" to mean something else — project-note waiting lists — a collision to resolve);
- capture grammar (`%` directives are line-owned; `%w` is free but `%wait` in `sase.md` already wants `%wait` for global-var waits — another collision), nav keymaps, Mac thin client (which never parses grammar and must render the new state);
- docs contracts (`task-status-hooks.md`, `freshness.md`, `decay-ladder.md`, `snooze.md`, `plan.md`, `blocked-marks.md`) + `just docs-check` gate + decision record (immutable once accepted);
- release train (at most one version per NY day after full CI on the exact SHA; no release PR; never edit `Cargo.toml` versions).

History says this cost is usually declined: `[B]` retired unused, `[^]`/`[&]` cancelled, `[@]` doubted by Bryan himself, snoozed-as-status stuck at "Why?". Each rejection funneled into a cheaper shape (relation, reason mark, section, tag+date). The proposal offers no reason the same funnel fails here.

### 3.4 Waiting vs. Blocked vs. Snoozed vs. Scheduled is undefined

Without a precedence table the status cannot reconcile. Candidate conflicts:

- Waiting + open `dependsOn` ⇒ which reason wins the mark? (Recommend: keep all reasons; Blocked is Blocked — the mark shows the conjunction, as `distinct-blocked-tasks` already does for multi-reason blocks.)
- Waiting + future `[scheduled::]` ⇒ is the nudge the wait's review date or an independent deferral? (Recommend: the nudge **is** the wait's review date; one date, not two.)
- Waiting + Snoozed row ⇒ can a task wait on a person *and* be due at 15:30 today? (Recommend: Snoozed wins intraday — it has a time; Waiting resumes after wake if the hold is still present.)
- Waiting + project-block (`#prj_is_blocked`) ⇒ project reason wins display; both clear independently.
- Waiting + Gmail `#awaiting_reply` ⇒ same shape by construction (see §5); display both tags, one Blocked derivation.

A checkbox proposal must also answer: does Waiting survive Blocked (the `task-lanes-are-sticky` reopen condition: "lanes must survive Blocked — then Blocked becomes an overlay")? If yes, that reopens a sticky-lanes cost assumption (no automatic forgetting, caps/lints/review load). If no, Waiting does not survive its closest neighbor and the lane-vs-overlay distinction collapses back into "Blocked with a reason."

---

## 4. Options

| Option | Shape | Cost | Fit with precedent |
| --- | --- | --- | --- |
| **A. Tagged Blocked overlay (recommended)** | `#waiting` + optional `[scheduled::]` nudge ⇒ derives `[?]`; unblock ⇒ `[unblocked::]` tickler | Low: one tag + reason mark + report + reconcile/writer rules | Mirrors `gmail-reply-wait-is-a-tagged-hold`; reuses `distinct-blocked-tasks` marks, `unblocked-tasks-resurface-as-ticklers`, Blocked consumption |
| B. Relation-based wait | `waiting-on <person/context>` relation or association note; no block, successor offer on resolve | Medium: relation label + offer plumbing; **does not block**, so needs A or D alongside | Extends `starts-after-before` / `unblocked-tasks-are-offered`; matches Neorg "association" idea, but relations never block by design |
| C. New `[w]` checkbox | New `customStatuses` entry (likely `w`, ON_HOLD); derived overlay or 4th lane | High: every layer in §3.3 + decision record + migration of existing waits | Repeats the cancelled `[^]`/`[&]`/`[@]` pattern; only justified if A proves insufficient (own walk tier / cap / decay rung needed) |
| D. Status quo (scheduled tickler + prose note) | No model change; document the workaround | Zero code, nonzero lying (see §3.1 table) | Cheapest; acceptable as an interim only if A is deferred, not as the answer |

**B is a complement, not an alternative**: a `waiting-on` relation to a person/context note is a fine "who" pointer (and a future agenda-by-person view could read it), but because relations never block, the task would still need A (or C) to leave the actionable lanes. Recommend allowing an optional relation alongside A, not instead of it.

---

## 5. Recommended solution (Option A, specified)

### 5.1 Model

- **Waiting is a Blocked reason, not a lane or rung.** A task is Waiting while it carries the exact `#waiting` tag. It derives `[?]` through the existing Blocked pipeline, with the same override (over Ready/Next/WIP) and the same recovery (derived rank; `[unblocked:: today]` tickler via existing writers).
- **One date, not two.** An optional `[scheduled:: YYYY-MM-DD]` on a Waiting task is the wait's review nudge (same field Gmail's hold uses). No `[wait::]` field, no second date (rejected for the same reason as in the Gmail decision: writers and marks would have to learn a parallel date).
- **Reason pointer (optional).** `waiting::<who/what>` as free text in the task line (e.g. `[waiting:: Ada — Yogi interview notes]`), mirroring how schedule reasons ride description bullets. It is display-only; derivation reads only the tag + date. An optional `waiting-on` relation to a person/context note may accompany it and never blocks.
- **Precedence.** Waiting composes with other Blocked reasons (dependency, schedule, project-block, `#awaiting_reply`): any present reason ⇒ `[?]`. Display shows the conjunction via the blocked-reason marks. Clearing the last reason recovers normally. Snoozed intraday state wins display while a `## Snoozed` row is active; the tag persists underneath.
- **Freshness/decay/walk.** No changes: Waiting tasks are Blocked, so they do not walk actionable tiers; unblock ticklers behave exactly as today (keep neither increments nor resets; no decay card for the unblock row). Decay rungs are untouched — Waiting is an overlay, never a rung, exactly like Blocked.

### 5.2 Enforcement of the sound half of the invariant

- **"Never Waiting and active"**: extend the existing Blocked-link consumption to Waiting rows — live Task Links to Waiting tasks under today's open Pomodoros are consumed in `bob task reconcile` (prerequisites rise per `capture-link-drops-blocking-deps`; notes/kept-time preserved per `consumption-keeps-notes-and-recorded-time`), and capture/keymaps refuse to create them with the same teaching rewrite used for Blocked. Releasing the wait never auto-links (mirroring the Gmail "no auto-Next" rule).
- **"WIP and inactive"**: do **not** enforce. Parked WIP is sticky by design. Cover the underlying worry (stale WIP accumulating) with the existing levers: lane caps + `w` excess mark, daily review with release, and the decay ladder — not a new illegality.

### 5.3 Surface

- **Capture**: `%w <who/what>` (line-owned, either edge, mirroring `%z`/`%s`/`%p`) stamps `#waiting` (+ optional nudge via existing `%s`); document the `%wait` global-var collision from `sase.md` and keep `%w` task-scoped. Teaching refusal for `w:`/`wait:` trailing forms, mirroring the `%s`/`%z`/`%p` rule.
- **Keymap**: one toggle (propose Alt+W, pending keymap audit) that adds/removes `#waiting` (+ optional nudge prompt), releases/keeps lane per sticky rules, and prunes live Today links on set (like the Ctrl+Shift+P schedule path that prunes before reconcile runs).
- **Report**: read-only `bob waiting` top-level list (per `cli_rules.md`, read-only reports stay top-level; `bob task <verb>` is reserved for vault-rewriting commands) grouping by waiter + nudge date; plus a reason-distinct mark in `blocked.md`/dash (reuse `distinct-blocked-tasks`).
- **Tasks config**: none. No `customStatuses` change — this is the point.

### 5.4 Migration and rollout

- No vault migration: there are no Waiting rows today. Document the three workarounds being retired (fake dates, fake deps, `#awaiting_reply` misuse) with a one-time lint that suggests `#waiting` where a scheduled date has a "waiting on X" note but no real due semantics. Leave existing rows untouched (writers never rewrite Bryan's holds between messages, per the Gmail precedent).
- Docs: `docs/task-status-hooks.md` (Blocked reasons), `docs/freshness.md` (§4/§10b unblock writers gain one trigger), `docs/blocked-marks.md`, `docs/capture.md` (`%w`), guide touch-ups only where steps become incorrect; `just docs-check` gate. Decision record for the overlay (immutable once accepted), superseding nothing, citing this research.
- Gates: Rust tests for derive/consume/recover/unblocked-tickler, ledger-tools evaluator parity, macOS exact-SHA CI (mac is a thin client but must render the new reason mark), `just check`-equivalent per repo config.

---

## 6. Adjustments to the requirements (explicit)

1. **Fix the title**: "waitng for" → "waiting for". Choose `waiting-for` as the keyword (not `waitng-status`) for any bead/branch/decision naming.
2. **Downgrade the checkbox to a tag**: requirement (a) becomes "add `#waiting` as a Blocked reason," not "add a status symbol."
3. **Strike the WIP-inactive ban**: requirement (b/c) becomes "Waiting tasks are never Today (links consumed); WIP-inactive remains legal (sticky)." The exhaustive/exclusive coupling is rejected.
4. **Forbid the second date**: no `[wait::]` / `[waiting-date::]` field; the nudge reuses `[scheduled::]`.
5. **Forbid auto-Next/auto-link on wait lift**: recovery is to derived rank + tickler offer, never an automatic lane promotion (same rule as Gmail lift and successor recovery).
6. **Resolve name collisions up front**: the `projects.base#Active & Waiting` Base, `sase.md` `%wait` global-var wait, and Snoozed-lane / bank-row "waiting" wording must be disambiguated in docs before implementation.
7. **Add the missing acceptance set**: derive ⇒ `[?]`; consume live Today links; no new Tasks config; unblock ⇒ `[unblocked::]` tickler; reason-distinct mark; `%w` capture + keymap toggle + `bob waiting` report; reconcile idempotence; mixed-version safety (older hosts treat it as an ordinary scheduled/tagged hold).

---

## 7. Risks and open questions

- **Tag vs. field auditability**: a bare `#waiting` without a reason is as opaque as a blank Rotten Log reason (which logs 🤷). Mitigate by prompting for the `waiting::` reason at set time (blank allowed, logged as such) rather than requiring it.
- **Nudge-date edits**: like the Gmail hold, polling/reconcile must not reassert a nudge Bryan edited or removed between messages — his line edits win; only an explicit re-wait re-arms it.
- **Person-centric agendas** ("everything I'm waiting on Ada for") want the optional relation in §5.1; without it the report groups by free text only. Acceptable for v1; do not block A on a relations design.
- **If Waiting rows accumulate**: the same caps/review/prune load the sticky-lanes decision already prices (~2–3 tasks/day growth without review). If review shows Waiting needs its own cap/walk tier/decay rung, that evidence — not this task — justifies promoting to `[w]` and reopening `decisions:task-lanes-are-sticky` ("lanes must survive Blocked").

---

## 8. Verdict

**Good idea, wrong shape.** Approve the need; redirect the implementation from a new checkbox status to a tagged Blocked overlay per §5, with the requirement adjustments in §6. The report's invariant should be rewritten as: *"Waiting tasks are never Today; WIP tasks may be parked (inactive) by design."*
