# Cancel a project with its open child tasks

**Researcher:** grk · **Date:** 2026-12-06 · **Swarm suffix:** `__grk`
**Question:** How should Bob cancel a project so every child task is cancelled at the same time, with a reverse path if `^prj` is reopened, and a clear reason on each child? Is the vault task a good idea, and what should change?
**Peer reports:** not consulted (per swarm instructions).
**Input material:** `~/bob/bob.md` `^fix-project-cancel`; `~/bob/sase_blog_drafts.md`; `docs/projects.md` (Cancelling a task); `docs/task-dependencies.md` PDT4 / PDC / PDS; `docs/task-archive.md`; `docs/task-requirements.md`; `src/native/task_cancel/` (`cancelling_a_project_does_not_reconcile_its_descendant_tree`, `cancelled_project_without_id_recovers_only_eligible_residents`); `src/native/task_complete/project_close.rs`; bob-plugins `planTaskCancelBatch` and the Task Card cancel-reason stage; glossary Project Task, Project Note, Leaf Project, Task Requirement, Task Relation; decisions `projects-block-from-prj-line`, `subprojects-inherit-project-blocking`, `task-reqs-are-met-with-their-task`, `task-log-entries-are-stamped-at-write`, `task-lanes-are-sticky`, `unblocked-tasks-are-offered`, `unblocked-tasks-resurface-as-ticklers`, `task-block-anatomy`, `bob-cli-releases-ride-a-daily-train`; prior research `research:202610/project_dependency_blocking/project_dependency_blocking.md`.

Figures rendered with mermaid-cli 12.0.0 under the Highlights PDF config (DejaVu Sans, `securityLevel: strict`).

## Bottom line

**Yes — ship cascade cancel of a project's open work, in the same write as the `^prj` cancel.** The vault task is right about the product hole. It is also slightly underspecified, and one of its suggested mechanics (a Cancel Log on every child) fights Bob's own log rules.

Today, cancelling `^prj` is the opposite of abandoning a project. `docs/projects.md` and PDT4 say open residents stay open; recovery strips `#prj_is_blocked` and turns eligible residents Ready. The test `cancelled_project_without_id_recovers_only_eligible_residents` encodes that. Cancelling `sase_blog_drafts#^prj` would therefore **release 35 blocked draft tasks into Ready**, stamp `[unblocked::]`, and feed them to the next TICKLER walk. That is the defect.

**Recommended solution:** treat project-cancel as a reversible, project-owned close of the open tree.

1. The gesture writes `[-]` and `[cancelled:: today]` on `^prj` as today, with the person's Cancel Log on **that** line.
2. In the same vault rewrite it writes `[-]`, `[cancelled:: today]`, and exact `#prj_is_canceled` on every **open** resident `#task`, nested `#task` descendant, and descendant-project `^prj` plus *its* open residents.
3. Each tagged child gets a display-only kicker, `Cancelled with [[note#^prj]]`. No Cancel Log on those children.
4. Reopening `^prj` (Alt+] or a hand edit that reconcile heals) restores only `#prj_is_canceled` rows to derived open rank in the same write, and removes the tag, the cancelled date, and the kicker. Person-authored cancels and completed work stay closed.
5. `bob task archive` skips `#prj_is_canceled` roots even after `^prj` is open again, so nightly cannot sweep them during the healer window.

That is OmniFocus "drop a project" with Bob's existing Cancelled-versus-Done split, plus an explicit reverse token so reopen is a first-class gesture.

## Critique of the plan

The plan as stated in `^fix-project-cancel`:

- Cancel `sase_blog_drafts#^prj` to verify.
- Child cancellations auto-reverse if `^prj` is reopened, possibly via `bob task reconcile`, with no leftover Cancel Log.
- Make it very clear each child was cancelled because its project was cancelled.

**The idea is good.** A blocked project already has no next actions (`decisions:projects-block-from-prj-line`, `research:202610/project_dependency_blocking/project_dependency_blocking.md`). A cancelled project has no remaining actions either. Completing a project still means the outcome happened; cancelling it means the remaining work is abandoned. PDT4 currently treats `done` and `canceled` as one terminal event ("strip the tag, leave residents open"). That is the correct complete path and the wrong cancel path.

**The framing should tighten.** "Child tasks" means open `#task` residents of the project note, plus the descendant-project tree that already inherits Blocked. It does not mean requirements (already moot under a cancelled owner, `decisions:task-reqs-are-met-with-their-task`). It does not mean every dependent elsewhere in the vault.

**Reconcile-only reverse is too late.** Nightly runs `vault-sync` then `task archive` and never runs reconcile. Reconcile is a separate ~15-minute Mac job. If reverse waits for reconcile, a reopen plus nightly archive can move the still-cancelled children into `done/` before the healer runs. Forward cascade also has to be the same write as the cancel: a 15-minute Ready flood of 35 TICKLER rows is worse than the status quo.

**A Cancel Log on every child is the wrong "why".** Logs are append-only person history (`decisions:task-log-entries-are-stamped-at-write`, `decisions:task-block-anatomy`). Cascade cancel is a project fact. Thirty-five copies of "project cancelled" are noisy, and deleting them on reverse is an exception the user asked for only because the log was assumed. Put the human reason on `^prj`. Put the glance-reason on each child as a kicker backed by `#prj_is_canceled`.

I would take this tagged-close approach rather than a purely derived overlay (tag, leave the checkbox open) and rather than a hard cancel with a real log on every child. Derived overlay would miss `### Done & Canceled` grouping, Obsidian Tasks queries, and walk exclusion. Hard logs would make reopen either dishonest (history of a cancel that "never happened") or a special-case log delete.

### Adjustments to the requirements

Call these out as changes to the request as written.

**ADJ-1 — Same-write cascade, reconcile as healer.** The forward cancel of residents happens in the Task Card / cancel-label / capture write, the way Task Card already applies `#prj_is_blocked` on Depends-on changes. `bob task reconcile` re-derives the same rule for hand edits. The user asked "by `bob task reconcile`?" as a question; the answer is healer, not primary writer.

**ADJ-2 — Same-write reverse on reopen.** Alt+] (or any writer that opens a cancelled `^prj`) restores `#prj_is_canceled` children immediately. Reconcile heals a checkbox hand edit. Archive also skips the tag so a missed healer cannot archive the set.

**ADJ-3 — No Cancel Log on cascade children.** The project's own Cancel Log is the history of why the project died. Each child wears `#prj_is_canceled` plus a plugin kicker `Cancelled with [[sase_blog_drafts#^prj]]`. On reverse there is no log bullet to leave behind, which is what the vault task asked for.

**ADJ-4 — Restore derived rank, not the pre-cancel lane.** Blocked recovery already returns a task to derived rank, not Next or Pending (`decisions:task-status-is-derived`, `decisions:task-lanes-are-sticky`, `decisions:unblocked-tasks-resurface-as-ticklers`). Cascade reverse does the same: Blocked if a remaining project or dependency reason exists, else Ready with `[unblocked::]` under the existing WRITE skips. The 35 `sase_blog_drafts` rows would return to Blocked, because that `^prj` still has other prerequisites.

**ADJ-5 — Split PDT4.** Project becomes `done`: keep today's strip-and-offer path. Project becomes `canceled`: cascade-cancel the open tree. Completing leftover work would lie; those rows were not done. A later offer to cancel leftovers on complete is a follow-up, not this ship.

**ADJ-6 — Cascade descendant projects in the same write.** `decisions:subprojects-inherit-project-blocking` already walks `parent:` so a blocked ancestor cannot leak Ready work in a child note. Cancel must follow that tree. `close_recovers_subprojects = no` stays for *complete/unblock* recovery (that decision rejected expanding every close into a tree write). Cancel is a terminal abandon; the user asked for the children to change at the same time.

**ADJ-7 — Cascade nested `#task` children of each cancelled resident.** A cancelled parent with an open nested `#task` is an `open_subtask` archive hold and an ugly outline. Requirements stay `[ ]` and render moot.

**ADJ-8 — Recurring residents skip with a warning.** Ordinary cancel refuses the whole batch when any target is recurring. A project cancel of 35 rows must not fail because one resident repeats. Skip those rows, report them, leave them open. If `^prj` itself is recurring, keep today's whole-gesture refusal.

**ADJ-9 — Blast radius on the existing reason stage.** No second confirm. The cancel-reason preview already says "unblocks dependents". For `^prj` it should say `also cancels 35 open tasks in this project` (and `2 sub-projects` when the tree has them). Enter still commits; Esc still keeps the project open.

**ADJ-10 — Archive skip for `#prj_is_canceled`.** Finished projects already skip archive entirely (`docs/task-archive.md`: closed `^prj` or terminal status). After reopen the note is live again. The tag is the hold until reverse lands.

**ADJ-11 — This is a `!` contract break.** Cancel of `^prj` currently unblocks residents. After this change it cancels them. Mark the CLI/JSON/docs break with `!` (`decisions:bob-cli-releases-ride-a-daily-train`). Write a new decisions strand; PDT4 is accepted documented behavior and must not be silently rewritten.

## What the vault task is aiming at

```62:67:~/bob/bob.md
- [*] #task Fix project cancellations so all child tasks are marked as canceled at the same time! …
	- [ ] Cancel [[sase_blog_drafts#^prj]] to verify this change!
	- [ ] These task cancellations should be auto-reversed (by `bob task reconcile`?) if the `^prj` task is re-opened! They should not leave a cancel log bullet behind in this case.
	- [ ] We should make it very clear to the user why each child task was canceled (because its project was canceled)!
```

`sase_blog_drafts.md` is the right specimen: one `^prj` (Blocked, `#hide`, four prerequisites including this fix), 35 open resident `#task` rows all `#prj_is_blocked`, no child project notes, and one external dependent `sase_blog#^v1-draft`. After a correct cancel the note's status chips go from `🔴 35 blocked` to `🟢 35 done/canceled`, `v1-draft` unblocks (its prerequisite is cancelled), and a later reopen of `^prj` puts the 35 back to Blocked.

Do that cancel only as the acceptance test after the writers land. It is a live vault mutation of 36 task lines.

## Today: cancel frees the work

![Today, cancelling a project task leaves residents open; the proposal cancels them with the project](project_task_cancel_cascade__grk_assets/today_vs_proposed.png)

Rendered size: 636.7 × 433 px; fit scale: 100%.

**Caption:** Today, cancelling `^prj` strips `#prj_is_blocked` and turns eligible residents Ready. The proposal cancels those residents in the same write, and a later reopen restores only that tagged set.

Evidence, in one place:

- `docs/projects.md`: "Open residents stay open; recovery unblocks residents that were blocked only by the project, with no successor offers."
- `docs/task-dependencies.md` PDT4: "project becomes terminal (`status: done` / `canceled`) → tag stripped from every open resident."
- `src/native/task_cancel/recovery.rs` feeds cancelled projects into `plan_recovery_only`.
- `cancelled_project_without_id_recovers_only_eligible_residents` asserts the Eligible resident becomes `[ ]` with `[unblocked::]` and loses `#prj_is_blocked`.
- `cancelling_a_project_does_not_reconcile_its_descendant_tree` asserts child-project notes are not even visited.
- Plugin `planTaskCancelBatch` rewrites only the listed targets; the picker then calls `api.recoverBlockedDependents`. The reason-stage effects line currently says "unblocks dependents".
- Complete of `^prj` is the sibling of this hole: residents stay open, recovery unblocks, and the close offers `project` successors (`decisions:unblocked-tasks-are-offered`). That complete path should stay.

The older project-blocking research was about inheritance of *Blocked*. It never asked what terminal `canceled` should do to residents, and PDT4 filled that gap with "the blocker is gone." For `done`, the blocker *is* gone. For `canceled`, the container is dead.

## Analogues

| System | Parent terminal | Reverse |
| --- | --- | --- |
| **OmniFocus** | Dropping a project drops remaining actions; completed actions stay completed | Reactivating the project restores dropped actions |
| **Todoist** | Completing a parent completes remaining subtasks | Uncompleting the parent leaves those subtasks completed |
| **Linear** | Optional team setting: parent done auto-closes remaining sub-issues | Manual reopen of each sub-issue |
| **GitHub** | Parent close leaves sub-issues open (third-party actions add cascade) | n/a |
| **SASE beads** | Non-cascading close (agent work graph) | Reopen is explicit on each bead |

OmniFocus is the match: Dropped versus Completed is Cancelled versus Done. Todoist's complete-cascade without reverse is what the vault task is trying to avoid. Beads close is a different domain (launch graph, not a GTD project note).

## Alternatives considered

**A. Derived overlay (`#prj_is_canceled`, checkbox stays open).** Reverse is a tag strip. Lanes survive. Status groups, Tasks queries, the review walk, and archive all still see an open task unless every reader grows a new exception. Too many engines. Reject.

**B. Hard cancel with a real Cancel Log on each child.** Matches "marked as canceled" and "very clear why" in source. Reopen then either leaves 35 logs of a cancel that was undone, or deletes log history. The vault task asked for no leftover log, which is a tell that these closes are not person history. Reject as the child-side why.

**C. Tagged close (recommended).** Write `[-]` + `[cancelled::]` + `#prj_is_canceled`. Glance why is a kicker. Reverse is mechanical. Grouping, walk, and Tasks all see Cancelled. Archive of a still-cancelled project already skips the whole note; the tag covers the reopen window.

**D. Confirm dialog, then ordinary counted cancel of every resident.** Works once, for one note, with no reverse token, no subproject walk, and a second UI step the Task Card already avoided by putting consequences on the reason stage. Reject.

**E. Wait for reconcile to cascade.** Violates "at the same time" and creates a Ready/TICKLER flood. Reject as the primary writer; keep as healer.

## Membership

![Which tasks cancel with a project](project_task_cancel_cascade__grk_assets/cascade_membership.png)

Rendered size: 678.3 × 674 px; fit scale: 96.2%.

**Caption:** Ordinary cancel still touches only the target. A cancelled `^prj` cascades to open residents, nested `#task` rows, and descendant projects. Done work, person-authored cancels, requirements, and recurring rows stay put. External dependents unblock.

| Row | Outcome |
| --- | --- |
| Open resident `#task` of the cancelled note | Cascade: `[-]`, `[cancelled:: today]`, `#prj_is_canceled`, kicker |
| Nested `#task` under a cascade target | Same cascade |
| Descendant project `^prj` and its open residents | Same cascade, kicker names the originating `[[note#^prj]]` |
| Already `[x]` / `[X]` | Untouched |
| Already `[-]` without `#prj_is_canceled` | Untouched (person-authored or merge/gcal cancel) |
| Requirement checkbox | Stays `[ ]`, renders moot |
| Recurring open resident | Skip + warning |
| Task in another note that **depends on** a cascade target | Recover / unblock as today's cancel already does; `dependsOn` bytes stay so reverse re-blocks |
| Live Pomodoro Task Links to cascade targets | Prune as today's cancel already prunes the source |

`#prj_is_blocked` comes off a row as it becomes cancelled. Blocked and cancelled are different facts.

A later independent cancel of a tagged child (Task Card `x` on that row) strips `#prj_is_canceled` and may add a real Cancel Log. That row then stays cancelled when the project reopens. Alt+] on a still-tagged child while the project is cancelled refuses with `Cancelled with the project · reopen [[note#^prj]] first`.

## Reverse

![What happens when a cancelled project is reopened](project_task_cancel_cascade__grk_assets/reopen_reverse.png)

Rendered size: 724.8 × 628 px; fit scale: 90.1%.

**Caption:** Reopening `^prj` restores only children tagged `#prj_is_canceled` to derived open rank in the same write. Person-authored cancels and completed work stay closed. Reconcile heals a hand edit; archive skips the tag until then.

On restore:

- Strip `#prj_is_canceled` and `[cancelled::]`.
- Re-derive status: `[?]` + `#prj_is_blocked` when the project or the row still has a reason; else Ready and `[unblocked::]` per the WRITE skips.
- Drop the kicker with the tag.
- Re-apply ordinary dependent blocking: rows that still `dependsOn` a restored-open task become Blocked again, because those links were never removed.

The originating project is the owner of the tag. Reopening a descendant `^prj` while an ancestor is still cancelled is re-cancelled by reconcile, the way a hand-unblocked `#prj_is_blocked` row is.

## Beauty

Intuitive: cancelling the project checkbox abandons the project's open work. The reason stage says so before Enter. The Tasks section chips move from blocked to done/canceled in one glance.

Reliable: one rewrite, a machine token, a healer, and an archive skip. Reverse cannot strand 35 logs or lose lanes it never promised to keep.

Beautiful, in the vault's own grammar:

- `[-]` is already the grey cancelled box (`docs/task-tag-marks.md`).
- `#prj_is_canceled` folds like `#prj_is_blocked` on `^prj` rows (the chevron already speaks). On cascade children the plugin paints a muted kicker after the title, `Cancelled with [[sase_blog_drafts]]`, in the same family as blocked-reason marks: shape on the box for Blocked (`[^]`), kicker on the already-cancelled box for this.
- Plugins-off still reads: checkbox `[-]`, date field, tag, and the project's Cancel Log.
- The `^prj` Cancel Log remains the one place a person types *why* ("album moved into records", "superseded by ^fix-project-cancel").

Do not invent a new managed log kind, a `PROJECT CANCEL` drawer, or a `cancelled_by::` field. Anatomy is closed (`decisions:task-block-anatomy`); a new managed row needs a registry entry, vectors, and a glyph. The tag-plus-kicker reuses the `#prj_is_blocked` pattern that already exists.

## Implementation sketch

Authority stays in Rust, with a JS twin, matching cancel-label shared vectors (`tests/fixtures/task_cancel/vectors.json`).

1. **Contract.** Replace PDT4 with PDT4-done (strip tag, residents open, offers) and PDT4-canceled (cascade). Add vectors for reverse, nested `#task`, descendant projects, recurring skip, reqs, external dependents, archive skip, and hand-edit heal. New decisions strand, for example `cancelled-projects-cancel-their-residents`.
2. **Planner.** Extend `plan_task_cancel` so a `^prj` source expands targets through `ProjectContext` + `parent:` (the PDS walk). Write the child edits with `edit_source` / a sibling that **does not** create a Cancel Log. Collect `#prj_is_canceled` identities for Pomodoro prune. Flip `recover_cancelled_source` from `plan_recovery_only` on the project note's residents to cascade-then-recover-externals.
3. **Plugin Task Card.** `planTaskCancelBatch` today only edits listed targets. After a `^prj` target, expand same-note residents in that batch; for other notes, reuse the cycler multi-file write that recovery already performs, with cascade instead of unblock. Reason-stage effects line reads the blast radius from the plan. Decay Drop of `^prj` uses the same plan.
4. **Cancel-label and capture.** `src/native/capture/relations_cancel.rs` already calls `plan_task_cancel`; it inherits the planner. Counted and Task-Link sessions cascade each `^prj` target independently.
5. **Reconcile.** If `^prj` is cancelled, every open membership row that should be tagged becomes cancelled. If `^prj` is open, every `#prj_is_canceled` row in that tree is restored. Closed rows without the tag stay closed.
6. **Archive.** `#prj_is_canceled` is a hold, beside `open_subtask` and `prj`.
7. **Display.** bob-ledger-tools kicker from the tag; fold the pill. Cycler refusal copy when someone Alt+] a tagged child.
8. **Docs.** `docs/projects.md` cancel section, `docs/task-dependencies.md` PDT4, `docs/task-archive.md`, `docs/task-relations.md` §17 on `^prj`, `docs/task-status-hooks.md`. Mark the release `!`.

`bob projects sync` already maps `[-]` on `^prj` to `status: canceled` and an opened `^prj` on a terminal project back to `wip`. Leave that mapping. It does not touch residents.

Merge of an open `^prj` with open residents is out of scope: refuse with "cancel the project first", or inherit cascade if merge already composes `plan_task_cancel`. Call it out in the plan; do not let merge keep today's unblock.

## Recommended solution

Ship **tagged cascade cancel** of a project's open tree in the same write as cancelling `^prj`.

- **Mark:** `[-]` + `[cancelled:: today]` + `#prj_is_canceled`.
- **Why, for a person:** kicker `Cancelled with [[note#^prj]]`; human prose lives on the project's Cancel Log.
- **Why, for a machine:** the tag.
- **Reverse:** reopen `^prj` restores tagged rows to derived rank and strips the tag; no child Cancel Log ever existed.
- **Complete:** unchanged (unblock + successor offers).
- **Verify:** after the writers are in, cancel `sase_blog_drafts#^prj`. Expect 35 tagged cancels, chips at `🟢 35 done/canceled`, `v1-draft` recovered, and a reopen that returns the 35 to Blocked with no leftover log bullets.

This is the smallest design that is intuitive (abandon the project, abandon its open work), reliable (token, same-write, healer, archive skip), and beautiful (one cancelled checkbox family, one kicker, one log on the project).
