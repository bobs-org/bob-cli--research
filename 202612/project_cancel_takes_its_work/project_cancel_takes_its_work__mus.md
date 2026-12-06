# Project cancel should cascade to child tasks — research (`__mus`)

## Summary

Yes — this is a good idea, and in its current form it is a bug fix, not a
feature. Canceling a `^prj` today **frees** its residents instead of
canceling them: the project note's open tasks go `Blocked → Ready` with
`[unblocked::]` and no successor offers, as if the project had been
*completed*. For an abandoned project that is exactly backwards: dead work
returns to the Ready lane. The `sase_blog_drafts` example in the request has
35 Blocked residents; canceling its `^prj` under today's rules would surface
35 tasks as actionable.

The right fix is narrow and note-local: **canceling `^prj` cancels every open
resident task in the same project note in the same atomic gesture, with an
explicit machine-readable reason; reopening `^prj` auto-reverses exactly the
tasks that cascade canceled, leaving no log residue.** Do not cascade across
the subproject tree, do not touch already-closed history, and keep the
existing cross-note dependent *recovery* (unblock) behavior for genuine
dependents outside the note.

This report traces the current mechanism, critiques the three sub-requirements
in `bob.md`, adjusts them where justified, and ends with a recommended
implementation shape.

## Request under study

From `~/bob/bob.md` (`^fix-project-cancel`):

> Fix project cancellations so all child tasks are marked as canceled at the
> same time!

Sub-bullets (the design contract being researched):

1. Cancel `sase_blog_drafts` (`[[sase_blog_drafts#^prj]]`) to verify this
   change.
2. These cancellations should be auto-reversed (by `bob task reconcile`?) if
   the `^prj` task is re-opened. They should not leave a cancel log bullet
   behind in this case.
3. Make it very clear to the user why each child task was canceled (because
   its project was canceled).

The user also asks for a lead design that is intuitive, reliable, and
beautiful, plus a critique and a recommended solution.

## Current behavior (traced in code and docs)

### What the docs promise today

`docs/projects.md` § *Cancelling a task* (around the `^prj` paragraphs) is
explicit:

- Each cancelled task is rewritten `[-]` with `[cancelled:: YYYY-MM-DD]`
  upserted before any trailing `^block-id`; `scheduled`, `dependsOn`, `id`,
  `priority`, `created`, `#hide` are untouched.
- A cancel-label commit on `^prj` (or Task Card `x` on `^prj`) maps via
  `bob projects sync` to frontmatter `status: canceled`.
- **Open residents stay open; recovery unblocks residents that were blocked
  only by the project, with no successor offers.**

That last line is the behavior the request wants to change.

### Where the behavior lives

Three planners cooperate; all three share the same recovery core:

- `src/native/task_cancel/mod.rs` — `plan_task_cancel` (pure cancel-label
  planner, `docs/task-relations.md` §17). `line::edit_source` flips one line
  to `[-]` + `[cancelled::]`; `recovery::recover_cancelled_source` then runs
  the successor/project rules in recovery-only mode.
- `src/native/task_cancel/recovery.rs` — `recover_cancelled_source` builds a
  `CompletedTask` for the canceled source and, when the source block id is
  `^prj` (`is_project_task_id`), seeds `cancelled_projects` with the source
  note path before calling `plan_recovery_only`.
- `src/native/task_complete/successors.rs` — `prepare_cancelled_project_contexts`
  temporarily reopens the just-canceled `^prj` row in the planning snapshot
  (terminal postimage is still used for writes) so project membership resolves;
  then clears that file's `ProjectBlockReasons` ("the project task itself is
  now terminal, so its former prerequisite/date reasons no longer block its
  residents") while keeping the inherited-parent marker ("cancellation never
  crosses a subproject boundary"). A synthetic
  `VerdictKind::Recover("cancelled_project")` verdict seeds resident
  classification via `classify_project_members`, and `apply_verdicts` writes
  `[unblocked::]` / strips `#prj_is_blocked` on eligible residents.
- `src/native/task_complete/offer_close.rs` — `edit_cancel_root` (used by the
  offer/close path) plus the same `plan_recovery_only` + `cancelled_projects`
  seeding. So both the relation-cancel path
  (`src/native/capture/relations_cancel.rs`) and the offer-close path behave
  the same way.

### Tests that lock in today's (wrong-for-cancel) recovery

`src/native/task_cancel/tests.rs`:

- `cancelled_project_without_id_recovers_only_eligible_residents` — canceling
  `^prj` turns an eligible `[?] #prj_is_blocked` resident into
  `[ ]` + `[unblocked:: 2026-10-22]`; residents with their own open
  prerequisite or a future `scheduled` stay `[?]` (tag stripped); the
  `^prj` line itself becomes `[-]`.
- `cancelling_a_project_does_not_reconcile_its_descendant_tree` — canceling a
  parent `^prj` writes nothing to the child project note and recovers nothing
  there. This is the one part of today's behavior to **keep**.
- `another_project_dependency_keeps_a_resident_blocked`,
  `inherited_project_blocking_keeps_a_dependent_blocked` — cross-note and
  inherited blocking survive a cancel elsewhere, as they should.

In short: today's cancel reuses the *Done* recovery path verbatim. That reuse
is the root cause. Done-recovery frees work; cancel-recovery should end it.

### Concrete harm: `sase_blog_drafts`

`~/bob/sase_blog_drafts.md` today: `^prj` is `[?]` (blocked on upstream
annotations plus `bob__fix-project-cancel` itself) with 35 `[?] residents`
under `## Tasks` (wave reviews plus per-record draft tasks chained by
`DEPENDS ON`). Under current rules, canceling that `^prj` would strip
`#prj_is_blocked` and stamp `[unblocked::]` on every resident whose only
reason was the project — flooding Ready with ~35 abandoned draft tasks and
their wave chain. The request's instinct ("mark all child tasks canceled at
the same time") is the correct containment.

## Vocabulary and governing decisions

Read via `sase memory read` for this research:

- `glossary:project-task` (`^prj` carries the project's date and dep links;
  `bob projects sync` maps checked → `done`, canceled → `canceled`,
  reopened terminal → `wip`). `glossary:project-note` (the `^prj` line is the
  project's overall status; ordinary tasks are work toward that outcome).
- `glossary:task-dependency-link` (prerequisites live on one managed
  `DEPENDS ON` line; closing the dependent never closes its targets — note
  that cascade-cancel deliberately inverts this *within one note* for the
  project-abandoned case only).
- `glossary:task-successor` (successors are computed per gesture, never
  stored; only picked rows are linked — relevant because cascade-cancel must
  **not** produce successor offers for the tasks it kills).
- `decisions:projects-block-from-prj-line` (residence blocking; "a Blocked
  task keeps no Task Links under today's open Pomodoros"; lane loss is
  project-wide). Cascade-cancel is the mirror image: a *canceled* project
  keeps no open residents.
- `decisions:subprojects-inherit-project-blocking` (residence-only blocking
  retired in favor of ancestor inheritance via `#prj_is_blocked`; crucially,
  `close_recovers_subprojects = no` and "other writers respect the tag and
  leave descendant recovery to the next reconcile"). The existing test that
  cancel does not cross into the descendant tree follows directly from this.
- `decisions:unblocked-tasks-are-offered` (managed Done keeps automatic
  recovery but every would-be successor link becomes an explicit offer; only
  picked rows link/raise). Cascade-cancel must stay offer-free: nothing the
  project kills should appear as a successor offer.
- `decisions:task-deps-are-depends-on-links`,
  `decisions:task-status-is-derived` (+ sticky-lanes successor) — cancel is
  terminal like done; derived `[?]` must never resurrect a `[-]` row.

## What "child tasks" should mean (scope)

The request says "child tasks" loosely. For `sase_blog_drafts` the intended
set is the 35 resident tasks in the same note. I recommend this scope:

**In scope (same-note residents):** every open `#task` in the canceled
project's note except the `^prj` line itself — Ready `[ ]`, Blocked `[?]`,
Next `[*]`, In Progress `[/]` — regardless of whether its block reason is
the project, its own prerequisite, or a future date. Cancel overrides
blocking; a future-dated resident of an abandoned project is still abandoned.
Include `#hide` residents (visibility is not lifecycle) and residents with
their own `DEPENDS ON` / `scheduled` (leave those fields untouched on the
line, exactly as single-cancel does today).

**Out of scope (do not cascade):**

- Already terminal rows (`[x]`/`[X]` done, `[-]` canceled, custom closed):
  history is never rewritten (`task_block_layout` writers already refuse to
  touch done/canceled subtrees; keep that invariant).
- Recurring tasks (`[repeat::]` / `(repeat::)` / `🔁`): today's cancel
  verdict is `Recurring` refusal — never auto-cancel a recurring resident;
  leave it open and report it as skipped (same refusal surface as
  single-cancel).
- Nested `#task` subtasks under a resident: canceling the resident line does
  not today cascade to its indented subtask lines. Two readings are defensible;
  I recommend canceling the whole resident *block* root line only and leaving
  subtask lines byte-identical, because (a) subtasks have no independent lane
  presence, (b) the resident root already removes the work from every lane,
  and (c) block-level cascade would need new anatomy rules. If Bryan wants
  subtask lines flipped too, that is a follow-up anatomy decision, not part
  of this fix.
- Requirements / drawers / logs / notes under a resident: untouched except
  for the managed `CANCEL LOG` write described below.
- Subproject notes (child projects with `parent: "[[…]]"`): **never cascade
  across notes.** Keep `cancelling_a_project_does_not_reconcile_its_descendant_tree`
  green. Each subproject has its own `^prj` lifecycle; auto-canceling whole
  descendant projects from one gesture is destructive at vault scale and
  contradicts `close_recovers_subprojects = no`.
- Cross-note dependents of residents (e.g. `sase_blog#^v1-draft` BLOCKED BY
  the drafts `^prj`): do **not** cancel; keep today's *freeing* recovery for
  them (their prerequisite is gone, so they unblock normally). Only the
  canceled note's own residents are killed.

## Critique of the three sub-requirements

### 1. "Cancel `sase_blog_drafts` to verify"

Good verification target, bad verification *method* if taken literally right
now. That note is real work-in-flight with 35 chained tasks and a live
upstream BLOCKS edge into `sase_blog#^v1-draft`. Canceling it in the live
vault to test would (a) destroy review state that has no provenance to restore
under today's code, and (b) confuse the very dependency (`bob__fix-project-cancel`
itself blocks that `^prj`) the fix is meant to land. Verify instead on a
scratch copy or a dedicated fixture project with the same shape (blocked
`^prj` + chained residents + one cross-note dependent), then run the existing
`task_cancel` + `task_complete` suites. Keep `sase_blog_drafts` as the
*read-only* shape reference, not the scratch pad. (Adjustment #1.)

### 2. "Auto-reverse (by `bob task reconcile`?) if `^prj` is re-opened; no cancel log left behind"

Direction is right; the parenthetical mechanism is half-right. Reversibility
is what makes cascade-cancel safe to use: without it nobody will trust a
one-gesture kill of 35 tasks. But reconcile-only reversal is the wrong
primary path:

- Reconcile runs periodically / on demand, so there is a window where the
  project reads open but its children still read canceled — exactly the
  "not at the same time" defect in reverse.
- The Task Card already owns the `^prj` reopen gesture; doing the reversal in
  that same transaction gives one undo step, one picker notice, and no drift.
  Reconcile should be the *healer* for hand-edits (someone flips `[-]` → `[ ]`
  in an editor), not the primary writer.

"No cancel log left behind" is also slightly too strong as stated. The right
invariant is: **auto-added log entries are removed on auto-reopen, but
pre-existing history is preserved.** If the resident already kept a
`CANCEL LOG` (canceled → reopened → canceled-again), our cascade prepends one
entry; reversal removes exactly that entry. If we created the log header, we
remove the header too, restoring the preimage byte-for-byte. A blanket "no
log" would erase genuine prior history. (Adjustments #2 and #3.)

Provenance is the crux: reversal must distinguish *auto-canceled* rows from
rows the human canceled earlier by hand. A date match alone is insufficient
(a hand cancel the same day collides). The reason string itself must carry
the marker (see recommendation).

### 3. "Make it very clear why each child was canceled"

Agreed, and today's single-cancel log shape already supports it. Each
cascade-canceled resident should get the same managed log treatment as a
hand cancel — `[-]`, `[cancelled:: <project-cancel-date>]`, and a prepended
entry under a `❌ **CANCEL LOG**` (created when missing, exactly as
`edit_source_create_log` does for `bob gcal sync`). The entry must name the
project so Dataview / Tasks / search explain the row without opening the
`^prj` line. Keep the entry one line, keep the date calendar-only in the
field and `YYYY-MM-DD HH:MM` in the log (matching `task_log_stamp`), and keep
`scheduled` / `dependsOn` / `id` / `#hide` untouched so a later reopen
restores the lane inputs faithfully.

## Design options considered

| Option | What changes | Verdict |
|---|---|---|
| A. Same-gesture cascade (recommended) | `^prj` cancel flips all eligible same-note residents in the same atomic write; reopen flips back exactly those rows | Intuitive ("at the same time"), reliable (one undo, guarded preimage), beautiful (one reason everywhere) |
| B. Reconcile-only cascade | Cancel writes `^prj` only; a later reconcile pass kills residents | Rejected as primary: window of inconsistency, two undo steps, violates "at the same time"; keep reconcile only as hand-edit healer |
| C. Archive instead of cancel | Move residents to `done/` archive | Rejected: archive is for finished work with pairing resolvers; canceled work must stay queryable in place as `[-]` history |
| D. Status-only (no log entries) | Flip `[-]` + `[cancelled::]` but write no per-task log | Rejected: rows become mysterious; breaks the "kept history has no gaps" rule the Schedule/Cancel logs share |
| E. Deep tree cascade | Also cancel descendant subproject notes recursively | Rejected: destructive at vault scale; contradicts `close_recovers_subprojects = no` and the green descendant-tree test |

## Edge cases the implementation must handle

- **Recurring residents:** skip with the existing `Recurring` refusal and
  report `skipped_recurring` count; never auto-cancel the next occurrence.
- **Already closed rows:** skip silently (idempotent second cancel is
  already a no-op: `AlreadyClosed` returns the preimage unchanged and writes
  no duplicate log — `tests.rs: a_second_cancel_attempt_is_closed`).
- **Next / Pending with live Pomodoro links:** each cascade-canceled child
  must prune its own live links from today's open Pomodoros with the same
  dedicated-bullet/token semantics as `prune_daily` + `edit_cancel_root`
  side effects; otherwise dead tasks stay planned today. Aggregate counts for
  the notice card (`removed N Pomodoro links`).
- **Future `scheduled` / own `dependsOn`:** still cancel (cancel overrides
  blocking), but leave the fields on the line so reopen restores them.
- **`#hide` / `#prj_is_blocked`:** `#hide` stays; `#prj_is_blocked` on a
  canceled row is meaningless — single-cancel today leaves other fields
  untouched, but a `[-]` row drops out of every lane view anyway, so either
  keeping or stripping the tag is lane-neutral. Recommend stripping it on
  cascade-cancel (the row is no longer blocked, it is dead) and *not*
  restoring it on auto-reopen unless the project's block reasons still hold
  (reconcile re-derives tags authoritatively on the next pass regardless).
- **Cross-note dependents freed, not killed:** keep `plan_recovery_only`
  for dependents *outside* the canceled note (their blocker is gone). They
  must never receive the cascade reason and never appear as successor offers
  from the cancel gesture itself (today's cancel path already emits no
  offers — preserve that).
- **Hand-edit safety:** every write stays guarded by full-note preimages; a
  changed note aborts the gesture with no partial writes (the capture
  all-or-nothing rule). Reconcile heals only when its own preconditions hold
  and never resurrects a hand-canceled row (reason-marker mismatch = stay
  canceled).
- **Idempotency:** re-running cancel on an already-canceled project plans
  nothing (all residents terminal or skipped); re-running reopen on an open
  project plans nothing. Second-run-noop is already the contract for
  `task_tidy`, reconcile, and single-cancel — extend it here.

## Recommended solution

### Cascade-cancel (one gesture, one undo)

When a `^prj` line is canceled through any writer that already calls
`plan_task_cancel` / `edit_cancel_root` (Task Card `x`, cancel-label commit,
`bob gcal sync` creator path), and the source verdict is
`Cancels { project: true }`:

1. Write the `^prj` line exactly as today (`[-]` + `[cancelled:: today]` +
   reason log via `edit_source_create_log` semantics).
2. In the **same note postimage**, for every other open `#task` in that note
   (any status in `{' ', '?', '*', '/'}`; skip terminal, skip recurring with
   a reported count), apply the same line edit: `[-]` +
   `[cancelled:: <same-date>]` (upsert, replacing any existing field exactly
   as `upsert_cancelled_date` does today).
3. Give each cascaded row a managed `❌ **CANCEL LOG**` entry with a stable,
   greppable reason that names the project, e.g.:

   ```markdown
   - *2026-12-06 12:24* — 🧱 Project canceled ([[#^prj]])
   ```

   Concretely: `🧱` (the project/blocking glyph already used by BLOCKS) +
   `Project canceled` + a same-note `[[#^prj]]` link. One line, no prose.
   Create the log header with `edit_source_create_log` indentation rules when
   the resident has none; prepend under the existing header otherwise.
4. Strip `#prj_is_blocked` on rows cascade-cancel writes (they are dead, not
   blocked). Leave `scheduled`, `dependsOn`/`id`, `priority`, `created`,
   `#hide` untouched.
5. Prune every cascaded row's live links from today's open Pomodoros with the
   existing prune semantics; aggregate `removed_*` counts into the gesture's
   notice card alongside e.g. `canceled N tasks · skipped R recurring`.
6. Keep everything else: no successor offers from a cancel gesture, no writes
   outside the project note for the cascade itself, cross-note dependents
   still free via the existing `plan_recovery_only` (without the cascade
   reason), descendant project notes untouched.

### Auto-reverse on `^prj` reopen (same gesture first, reconcile as healer)

When the same `^prj` line is reopened (`[-]` → open) through the Task Card /
equivalent writer:

1. In the same transaction, for every `[-]` resident in that note whose
   Cancel Log's **newest** entry matches the cascade marker
   (`🧱 Project canceled ([[#^prj]])` — exact match on the marker + link,
   ignoring the stamp), reverse exactly our write: status back to the stored
   pre-cancel open status, remove `[cancelled::]` only if its date equals the
   `^prj` cancel date being reversed (safer: remove the field the cascade
   upserted; if the row had a prior `[cancelled::]` from an earlier
   hand-cancel cycle, that prior value is already in history — the cascade
   overwrote it, so reversal cannot restore it byte-perfectly; see risk
   below), and delete exactly that log entry (plus the header if the entry
   was the only child and we created it).
2. Rows whose newest log entry is anything else (hand cancel, decay cancel
   `🍂 decayed past …`, gcal `Declined …`) stay canceled. Rows already open
   stay open. Recurring skips from the forward pass are irrelevant in reverse.
3. Do **not** re-block or re-tag on reopen beyond what the line already
   carries: leave lane re-derivation to the existing hooks/reconcile
   (`#prj_is_blocked` + `[unblocked::]` WRITE rules), which already run after
   every gesture and on the 15-minute tick.
4. Add the same reversal as a reconcile healer for hand-edits: if reconcile
   sees an open `^prj` on a `status: canceled` project whose note still holds
   marker-matching `[-]` residents, it plans the same reversal (this is the
   only sense in which "by `bob task reconcile`" is correct).

Why the marker must be exact: date-only or "any cancel on cancel day"
heuristics will eventually resurrect a hand-cancel made the same morning.
The marker + newest-entry rule makes provenance explicit in the note itself,
readable in Dataview/Tasks, and robust without a hidden sidecar field (no
new inline field is proposed — hidden fields violate the sticky-lanes / no
hidden-pre-block-status lineage).

### What "beautiful" means here

- One reason string everywhere, rendering identically in the Task Card
  notice, the Cancel Log, and Dataview excerpts.
- Canceled residents read as a coherent group: same date, same reason, same
  `🧱` glyph family as the BLOCKS lines that previously explained why they
  were stuck.
- Reopen restores the note byte-for-byte when we created the log (no ghost
  headers, no `🤷 no reason given` filler on reversal — filler is only for
  forward writes that keep a log with an empty reason, per today's rule).
- Counts, not walls of text: `canceled 35 tasks · skipped 0 recurring ·
  removed N Pomodoro links`; per-row detail stays in the note where it
  belongs.

## Adjustments to the requirements (explicit)

1. **Verify on a fixture, not on live `sase_blog_drafts`.** Keep the drafts
   note as the shape reference; run the live verification against a scratch
   project with the same topology (blocked `^prj` + chained residents +
   one cross-note dependent) plus the repo's `task_cancel` /
   `task_complete` suites. Canceling the real 35-task chain pre-fix has no
   safe restore path.
2. **Reversal is same-gesture first, reconcile second.** The request's
   "(by `bob task reconcile`?)" becomes: Task Card reopen reverses
   immediately and atomically; reconcile additionally heals hand-reopened
   `^prj` lines. Reconcile alone is rejected as the primary path.
3. **"No cancel log" narrows to "no *auto-added* log residue".** Pre-existing
   Cancel Log history on a resident is preserved; only the entry (and header,
   if created) that the cascade added is removed on auto-reopen.
4. **Scope narrows to same-note open residents.** Subproject notes, archived
   `done/` history, already-closed rows, and recurring rows are explicitly
   excluded (recurring reports a skip count). Nested subtask lines are left
   byte-identical in v1.
5. **Cross-note dependents keep today's freeing behavior.** They unblock;
   they are not cascade-canceled and never receive the cascade reason.

## Verification plan (for the implementing agent)

- Unit: extend `src/native/task_cancel/tests.rs` — forward cascade on a
  blocked-`^prj` fixture (eligible + own-dep + future-date residents all go
  `[-]` with marker log; terminal/recurring untouched); reverse on `^prj`
  reopen (marker-newest rows reopen without residue; hand-cancel rows stay);
  descendant-tree test stays green; idempotency (second cancel/reopen noop).
- Integration: `bob task reconcile --dry-run` on a scratch vault copy of the
  drafts topology shows the same plan the gesture would write; a second run
  reports nothing.
- Vault (scratch only): create `scratch_cancel_probe` project mirroring the
  drafts shape, cancel `^prj` via the Task Card, confirm counts + log
  uniformity + Pomodoro-link pruning + `status: canceled` via
  `bob projects sync`, reopen `^prj`, confirm byte-identical restore of
  created logs and preserved history elsewhere.

## Risks and open questions

- **Prior `[cancelled::]` overwrite:** if a resident had a hand-cancel date
  and was reopened (date retained as history on the line? No — reopen today
  removes the field? Confirm in implementation), cascade overwrites whatever
  is there. Full byte-restore on reopen needs the pre-cancel status/field
  snapshot; the log entry alone does not store it. Mitigation: reversal
  restores status to `[?]`-or-`[ ]` via the standard recovery derivation
  rather than promising the exact pre-cancel lane symbol, and documents that
  lane inputs (`scheduled`/`dependsOn`) are preserved while the lane symbol
  itself re-derives. If Bryan requires exact lane-symbol restore, the design
  needs a stored snapshot (new field or gesture-local memory) — flag as a
  scope decision.
- **Picker copy:** the Task Card `x` reason stage should offer the cascade
  marker as the default previewed reason for `^prj` ("35 tasks will also be
  canceled — 🧱 Project canceled") with explicit confirm; the counted-session
  (`N<Ctrl+Shift+P>`) and Task-Link-session modes must refuse or scope out
  `^prj` targets to avoid mass kills from a multi-select.
- **Plugin parity:** `plan_task_cancel` is the Rust planner, but the Task Card
  itself lives in `bob-plugins`; both writers plus `docs/projects.md`
  (§Cancelling a task) and `docs/task-relations.md` §17 vectors must land
  together or the vault will show two behaviors depending on surface.

## Sources inspected

- `~/bob/bob.md` `^fix-project-cancel` (+ `~/bob/sase_blog_drafts.md` shape:
  blocked `^prj`, 35 blocked residents, `BLOCKS: [[sase_blog#^v1-draft]]`).
- `src/native/task_cancel/{mod,line,recovery,verdicts,tests}.rs`;
  `src/native/task_complete/{successors,offer_close,project_close}.rs`;
  `src/native/capture/relations_cancel.rs`;
  `src/native/projects/{model,edits,sync}.rs` + `tests/{edits,sync}.rs`.
- `docs/projects.md` §Cancelling a task; `docs/task-relations.md` §17;
  `docs/task-status-hooks.md` (reconcile + canceled references).
- Memory (via `sase memory read`): `roster:decisions`;
  `decisions:projects-block-from-prj-line`,
  `decisions:subprojects-inherit-project-blocking`,
  `decisions:task-lanes-are-sticky`, `decisions:unblocked-tasks-are-offered`,
  `decisions:task-deps-are-depends-on-links`,
  `decisions:task-status-is-derived`;
  `glossary:project-task`, `glossary:project-note`,
  `glossary:task-successor`, `glossary:task-dependency-link`.



