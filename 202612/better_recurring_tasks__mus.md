# Better recurring-task support (`^better-recur`): research

Researcher: mus (`__mus`). Independent report for the 5-researcher swarm.
Date: 2026-12-16. Reason: decide the best implementation for the `^better-recur`
task in `~/bob/bob.md`, critique it, and recommend a solution that is intuitive,
reliable, and beautiful.

## TL;DR

`^better-recur` is a good idea and should be built, but its two current
checkpoints under-specify it. As written it asks for:

- Auto-link to previously completed task.
- Preserve task anatomy for recurring tasks (with pinned sub-bullets delegated
  in, then merged back from the cancelled `^recur-task-anatomy` task).

Both are real gaps, not nice-to-haves. Today Obsidian Tasks owns recurrence and
bob-cli deliberately refuses to touch recurring lines, so every new occurrence
is born bare: one line, no children, no identity, no backlink. Everything Bryan
attached to the old occurrence — reqs, notes, drawers, subtasks — stays behind
on the completed row.

The fix should **not** reimplement recurrence in Rust. Keep Tasks as the
spawn engine and add a small, idempotent Bob post-step that heals the new
occurrence: copy the pinned template forward, mint its identity, and link it
back to the completed occurrence. That is the only option that stays intuitive
(one mental model: Tasks spawns, Bob heals), reliable (no rrule fork, no
double-spawn race), and beautiful (no new syntax on the happy path).

Recommended solution: **Tasks-spawns + Bob-heals ("pinned-anatomy carry")**,
shipped in three phases (backlink first, pinned carry second, polish third).
Details in §7.

## 1. What the task actually says

From `~/bob/bob.md` (as of 2026-12-16):

```markdown
- [*] #task Add much better support for recurring tasks! [fresh:: 2026-12-16] [created::2026-11-20] [priority:: medium] ^better-recur
  - Auto-link to previously completed task!
  - Preserve task anatomy for recurring tasks!
```

Plus a merged-back note: support for pinned sub-bullets was delegated to
`^recur-task-anatomy` (cancelled 2026-12-16, `LINKS: merged into #^better-recur`)
and then folded back in. The Google Keep source
(`Preserve task anatomy for recurring tasks!`) is not readable from here, so
"pinned" is reconstructed from context below — that reconstruction is marked
explicitly and needs Bryan's confirmation.

Governing context I consulted:

- `decisions:recurring-occurrences-walk-when-due` — the RECURRING walk tier.
- `decisions:task-block-anatomy` — the one-anatomy classifier and six zones.
- `decisions:unblocked-tasks-are-offered` — offers, never auto-links.
- `glossary:task-link`, `glossary:successor-offer`, `glossary:task-successor`,
  `glossary:task-dependency-link`.
- `docs/reference/vault-format.md` (`repeat` row), `docs/date-marks.md`
  (recurrence mark), `docs/task-instants.md` (never stamp recurring lines),
  `docs/freshness.md` (RECURRING tier, `recurring_undated` lint).

## 2. How recurrence works today

### 2.1 Tasks owns the spawn; Bob refuses the row

The contract is consistent across every Rust write path: a line with
`[repeat:: …]`, `(repeat:: …)`, or `🔁` is recurring and Bob will not close,
move, merge, or stamp it.

- Identity: `src/native/task_complete/mod.rs:69` (`is_recurring_task_line`).
  The same predicate gates the offer-close refusal
  (`src/native/task_complete/offer_close.rs:310`), the restore refusal
  (`src/native/task_move/plan.rs:1401`), the Gmail reopen refusal
  (`src/native/gmail/sync/reopen_plan.rs:209`), capture-complete merge
  (`src/native/capture_complete/merge.rs:54`), and project-cancel membership
  (`src/native/project_cancel/membership.rs:121`).
- Copy shown to the user: `"repeats — close it in Obsidian so Tasks writes
  the next one"` (`src/native/task_complete/offer_close.rs:180-182`).
- Minute companions are never written on recurring lines because "Tasks would
  copy the companion into the next occurrence"
  (`src/native/task_close_fields.rs:215`, `place_close_minute`). The same bar
  applies to every instant writer via `is_recurring_line`
  (`src/native/task_instants.rs:543`), and req birth stamps stay plain under a
  recurring owner (`src/native/req_instants.rs:229-290`).

This is deliberate and correct: there is exactly one spawner, so there is no
double-occurrence race. Any design that adds a second spawner must answer the
race question first.

### 2.2 The walk already knows about recurrence

Per `decisions:recurring-occurrences-walk-when-due`, a non-checklist recurring
task whose occurrence date (earliest valid `scheduled`/`due`/`start`) has
arrived walks in RECURRING between NEXT and TICKLER, is never stamped, and
leaves only via complete, reschedule-past-today, link-to-Today, or cancel.
Undated recurring rows get a `recurring_undated` lint instead of walking.
`Ctrl+Alt+F` refuses on a landed RECURRING row by design — a reflexive key must
never mark "Pay salary" done.

Related pressure: `^forever-tasks` (multiple-times-per-day routines with
counts and red badges) and `^intention-rollovers` both orbit the same "the
obligation comes back" problem but are separate tasks. Recurrence is the
scheduled-date engine; forever-tasks are the intraday-counter engine. They
should share display language but not implementation.

### 2.3 What upstream Tasks actually copies

I read the pinned upstream checkout (`obsidian-tasks-group/obsidian-tasks`,
`src/Task/Task.ts`) rather than relying on docs summaries:

- `handleNewStatus` returns `[nextTask, toggledTask]` when a Done-typed toggle
  hits a task with a non-null recurrence (`Task.ts:391-441`).
- `createNextOccurrence` (`Task.ts:463-490`) spreads `...this` plus the new
  `Occurrence` dates, then **clears** exactly four things: `blockLink` (`''`),
  `id` (`''`), `dependsOn` (`[]`), and the done/cancelled dates. Status is
  forced through `getNextRecurrenceStatusOrCreate` (always TODO or
  IN_PROGRESS). `createdDate` is re-minted only if the user enabled it.
- The write itself is `replaceTaskWithTasks` (`src/Obsidian/File.ts:53`): one
  line becomes two adjacent lines. Children (indented list items under the
  task) are **not** part of the `Task` object — they stay in the file where
  they were. With the default "new task before" order, the children remain
  attached to the completed (second) row; with the "new task below" setting
  they end up attached to whichever row is second. Either way the template
  does not intentionally follow the new occurrence.

The docs confirm the line-local model (`Getting Started/Recurring Tasks.md`:
"a new task will be put one line above the original task"; dependencies
section notes `id`/`dependsOn` are stripped so blocked tasks do not block
forever). There is no notion of anatomy, pins, drawers, reqs, logs, or
backlinks upstream.

Consequence for Bob: every occurrence starts with amnesia. A recurring task
with a checklist of reqs, a `NOTES` drawer, a DEPENDS-ON line, or subtasks
loses all of it on completion. The completed row keeps the context but leaves
the walk; the new row walks but has no context. That is the bug `^better-recur`
names.

## 3. Critique: is this a good idea?

Yes — with two scoping corrections.

**Why it is worth doing.** Recurring obligations are the only tasks that must
survive their own completion. The current behavior punishes exactly the tasks
Bryan invests the most structure in: a weekly review with reqs, a monthly bill
with account notes, a daily chore with a how-to drawer. Rebuilding that
structure by hand every cycle is the opposite of reliable, and scattering
completed rows with no forward link is the opposite of beautiful. The RECURRING
tier already says these rows matter enough to walk; the spawn step should honor
that by giving them continuity.

**Why the task as written is under-specified.** "Auto-link" and "preserve
anatomy" each hide a policy choice that will otherwise be made by accident:

1. *Auto-link with what semantics?* `decisions:unblocked-tasks-are-offered`
   says managed Done gestures never auto-link successors — every link is an
   explicit pick. A backlink to the *previous completed* occurrence is not a
   successor (it points backward, to a Done row, and carries no unblock), so
   it does not violate that decision. But the task should say so explicitly,
   or a future reader will read the two as contradictory. The link must also
   be inert: never a dependency (which would block the new row forever),
   never a Pomodoro Task Link (which would double-count), and never a
   `MOVED` line (which is history-only). The natural home is a `LINKS` /
   `LINKED FROM` relation or a mention, not `DEPENDS ON`.

2. *Preserve which anatomy?* `decisions:task-block-anatomy` gives seven roles
   across six zones. Copying all of them forward is wrong: managed logs
   (Schedule/Work/Rotten/Reopen rows) are history and must stay with the
   completed occurrence; `BLOCKS`/`LINKED FROM` mirrors are generated and
   must be recomputed, not copied; `id`/`dependsOn` must stay cleared (as
   upstream does) or every dependent blocks forever. What should carry
   forward is the *template*: reqs (reset to unmet), notes/drawers marked as
   reusable, subtask shells, and authored `LINKS`/`DEPENDS ON` lines — not
   their runtime state.

**Would I take a different approach?** I would not replace Tasks with a Rust
spawner (see §6, option B). The rrule surface (`every month`, `when done`,
start/scheduled/due priority, monthly edge cases in the upstream docs) is
large, well-tested upstream, and live in users' muscle memory. Forking it
trades one amnesia bug for a calendar-correctness liability. I would also not
fold this into successor offers: successors point forward to unblocked work,
while recurrence points backward to provenance plus forward a template. Keep
the two vocabularies distinct.

## 4. Adjustments to the requirements (proposed)

These are my adjustments, flagged for Bryan's approval. None changes the
spirit; all make the acceptance test writable.

1. **Rename "auto-link" to "backlink to the previous completion, inert by
   default."** New occurrence carries one generated `LINKED FROM`-style entry
   (or `LINKS` entry, whichever the relation registry prefers) pointing at
   the just-completed row's block ID. It is a mention/relation, never a
   dependency or Pomodoro link. Display it as a quiet "← previous" chip, not
   a full Task Link row.

2. **Rename "preserve anatomy" to "carry the pinned template; leave history
   behind."** Only explicitly pinned children carry forward (see §7). Logs,
   generated mirrors, close dates/minutes, freshness stamps (`fresh`,
   `keeps`, `unblocked`), and `closed_at` never carry. Reqs carry as unmet
   shells without birth minutes. This resolves the Keep-note ambiguity: "pinned"
   means "author marked this child as part of every occurrence," not "copy
   everything."

3. **Add a non-requirement: no second spawner.** Tasks remains the sole
   occurrence factory. Bob heals after the fact. This should be written into
   the task so a future implementer does not "fix" recurrence by adding a Rust
   `repeat` scheduler.

4. **Add identity to the acceptance bar.** The healed occurrence must have a
   fresh, valid block ID (so it can be linked, walked, and reconciled) and
   must not reuse the completed row's `^id`. Upstream clears `blockLink`; Bob
   must mint the replacement. Without this, backlinks and Task Links point at
   ghosts.

5. **Add idempotency to the acceptance bar.** Healing runs on file-save
   observation, so it will see the same pair twice. Healing the same pair
   twice must be a no-op (detect the backlink + template hash, then stop).

## 5. Design options considered

| Option | Spawner | Carry mechanism | Verdict |
|---|---|---|---|
| A. Tasks-spawns + Bob-heals (recommended) | Tasks (unchanged) | Post-save healer copies pinned template, mints `^id`, adds inert backlink | Best: smallest blast radius, no calendar fork |
| B. Rust owns recurrence | New Rust scheduler | Bob writes next occurrence directly | Reject: forks rrule, races Tasks, large contract break |
| C. Full-anatomy copy | Tasks + blind copy-all healer | Copy every child byte-for-byte | Reject: leaks logs/state, duplicates IDs, bloats occurrences |
| D. Template note per recurring task | Tasks + sidecar template | Recurring task points at a template note | Reject for now: new object type, new UI, overkill for two checkboxes |

Option B deserves one more sentence because it will be proposed: it looks
cleaner ("one owner for everything") but it requires reimplementing `when
done` vs schedule-relative date math, monthly rrule edge cases, custom-status
interaction (`Recurring Tasks and Custom Statuses.md`), and the
order-of-new-task setting — all while users still have Tasks installed and
toggling. The failure mode is two spawners writing two next-occurrences. Do
not take this road without first removing Tasks recurrence from the vault,
which is out of scope for this task.

Option D (a reusable template note, like a meeting template) is the right
long-term answer if pinned templates grow complex (multi-subtask weekly
reviews). For now it adds a link type, a resolver, and a picker to solve what
a pin marker solves inline. Defer; note as a next step.

## 6. What "pinned" should mean (reconstruction — needs confirmation)

Because the Keep note is unreadable here, I reconstruct "pinned sub-bullets"
from the anatomy registry and the merge-back note. If Bryan meant something
else, this section is the place to correct.

A child of a recurring task is either **template** (part of every occurrence:
the req checklist, the how-to note, the account drawer) or **instance**
(scratch for this occurrence: what actually happened, pasted output, one-off
sub-bullets). Today there is no marker, so the healer cannot tell them apart.
The design needs one explicit, beautiful marker — not a new field on every
row, but a single affordance:

- Preferred: a pin affordance on the child row (Task Card toggle or a `📌`
  suffix in the row's existing mark family), stored as one stable token the
  anatomy classifier already recognizes. Unpinned children stay with the
  completed occurrence. Pinned children are copied to the new occurrence with
  runtime state stripped.
- Rejected: copy-everything (bloat), copy-nothing (status quo), or a separate
  template note (heavy for this scope).

Open question for Bryan: should pinning default on for reqs (they are usually
the checklist) and off for notes/drawers, or default off everywhere with
explicit opt-in? I recommend default-off everywhere — one rule, no surprises —
with `bob task tidy` offering to pin all reqs on a recurring task in one
gesture.

## 7. Recommended solution

**Tasks-spawns + Bob-heals in three phases.** Each phase is independently
shippable and testable.

### Phase 1 — Inert backlink (small, high value)

After Tasks writes `[next, toggled]` (or `[toggled, next]`), Bob's vault
observer (or the next `bob task tidy` / reconcile pass — whichever owns
post-save healing today) detects an unhealed pair: a Done recurring row with
no forward healed marker adjacent to an open recurring row with the same
`repeat` rule and description stem, where the open row lacks a backlink.

Healer writes exactly:

- One inert relation on the new occurrence (`LINKS: [[<path>#^<completed-id>]]`
  or the mention-style `LINKED FROM` mirror — implementer picks the registry-
  consistent side and documents it), rendered as a quiet "← prev" chip.
- The mirror entry on the completed row if the relation family requires it.
- A healed marker the second run can detect (do not invent a visible field;
  reuse the backlink's presence as the marker).

Acceptance: complete a recurring task in Obsidian; the new occurrence shows
the previous chip within one sync/hook cycle; running the healer twice changes
nothing; no `DEPENDS ON`, Pomodoro link, or freshness stamp is added.

### Phase 2 — Pinned-template carry (the core)

Extend the healer to copy pinned children after the backlink lands:

1. Parse the completed row's block with the existing anatomy classifier
   (`decisions:task-block-anatomy` zones).
2. Select only pinned children: pinned reqs (reset to `[ ]`, strip birth
   minutes and any close state), pinned notes/drawers (copy bytes, strip
   log-like rows), pinned subtask shells (copy as open, without their own
   children unless those are also pinned), authored `LINKS` (copy) and
   `DEPENDS ON` (copy only if still open and still intended — default to copy
   with a lint if the target is Done, since upstream clears it for a reason).
3. Never copy: Schedule/Work/Rotten/Reopen logs, `BLOCKS`/`LINKED FROM`
   mirrors, `MOVED` lines, `completion`/`cancelled`/`closed_at`/`fresh`/
   `keeps`/`unblocked` fields, block IDs (mint fresh ones for copied subtasks
   that need them).
4. Zone-order the result per the anatomy zones; run the existing tidy
   normalization on the new block only.

Acceptance: a weekly review with 3 pinned reqs + 1 pinned `NOTES` drawer
completes; the new occurrence has the 3 unmet reqs and the drawer, no logs,
fresh IDs, and the backlink. An unpinned scratch note stays behind. Overdue
fixed-cadence tasks (`every week` without `when done`) heal one pair per
completion, never fan out.

### Phase 3 — Polish (beauty + reliability)

- Recurrence mark already exists (`docs/date-marks.md`); add the "← prev"
  chip beside it in the same quiet family, plus a pin glyph in the anatomy
  glyph set (consistent with `decisions:task-block-anatomy` display grammar).
- `recurring_undated` lint gains a companion: "recurring task has no pinned
  template" is informational only, never a repair nag.
- Capture and Task Card copy: "pin / unpin child" toggle, and a one-shot
  "pin all reqs" on recurring tasks.
- Docs: one short section in `docs/task-types.md` or the vault-format
  `repeat` row describing pin + backlink; no new top-level doc.

### Reliability notes (all phases)

- Single spawner invariant: never write a new occurrence; only heal one Tasks
  already wrote. Guard by pair-matching (same note, adjacent lines, matching
  rule + stem, one Done + one open) before touching bytes.
- Atomicity: reuse the existing all-or-nothing write path (cf. capture's
  snapshot-then-commit); a changed-on-disk note aborts the heal.
- `when done` vs schedule-relative dates are upstream's math — do not
  recompute or "fix" dates in the healer.
- Custom statuses: new occurrence must be TODO/IN_PROGRESS per upstream
  (`getNextRecurrenceStatusOrCreate`); healer must not re-stamp a lane.
- Freshness: healer writes no `[fresh::]`/`[keeps::]`/`[unblocked::]`
  (cf. RECURRING never-stamped rule).

## 8. Risks and open questions

1. **Keep-note fidelity.** I could not read the Google Keep source for
   "Preserve task anatomy." If "pinned sub-bullets" meant something narrower
   (e.g., only top-level bullets, or only drawers), §6 needs revision. Ask
   Bryan to paste the note or confirm the reconstruction.
2. **Insertion-order dependence.** Upstream's "new task above vs below"
   setting changes which row the file's children physically follow. The
   healer must pair by content (rule + stem + Done/open), not by line order,
   and must be tested under both settings.
3. **Backlink vocabulary.** `LINKS` vs mention vs dedicated relation label
   (`previous occurrence`?) needs a registry decision. Prefer the existing
   inert-relation family over a new label; a new label is a contract break
   that needs a plan citing `decisions:task-block-anatomy`.
4. **Subtask semantics.** A subtask with its own `repeat` rule under a
   recurring parent is a pathological case — define it as out of scope (healer
   copies the shell without its rule, plus a lint) rather than solving nested
   recurrence now.
5. **Scope control.** Forever-tasks and intention-rollovers are adjacent, not
   included. Say so in the plan so the epic does not accrete.

## 9. How I checked this

- Read the `^better-recur` and merged `^recur-task-anatomy` rows in
  `~/bob/bob.md`.
- Read the recurring-task gates in `src/native/task_complete/mod.rs`,
  `src/native/task_complete/offer_close.rs`, `src/native/task_move/plan.rs`,
  `src/native/gmail/sync/reopen_plan.rs`,
  `src/native/capture_complete/merge.rs`,
  `src/native/project_cancel/membership.rs`, plus the minute/stamp bars in
  `src/native/task_close_fields.rs` and `src/native/task_instants.rs`.
- Read upstream recurrence (`Task.ts:handleNewStatus/createNextOccurrence`,
  `Obsidian/File.ts:replaceTaskWithTasks`, `Recurring Tasks.md`,
  `Recurring Tasks and Custom Statuses.md`) in the `obsidian-tasks` checkout.
- Read `decisions:recurring-occurrences-walk-when-due`,
  `decisions:task-block-anatomy`, `decisions:unblocked-tasks-are-offered`,
  `decisions:task-reqs-are-met-with-their-task`,
  `decisions:existing-task-links-carry-notes`, and the glossary terms listed
  in §1, via `sase memory read`.

## 10. Bottom line

Build it. Keep Tasks as the spawner. Ship the inert backlink first (it pays
off on day one and exercises the pairing + idempotency machinery), then pinned
carry, then polish. Adjust the requirements per §4 so "auto-link" and
"preserve anatomy" become testable contracts instead of aspirations. The
result is intuitive (close in Obsidian, context follows), reliable (one
spawner, idempotent healer, no calendar fork), and beautiful (one pin, one
quiet chip, no new syntax on the happy path).
