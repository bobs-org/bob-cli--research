# Project cancellation that restores cleanly — independent cdx research

Researcher: **cdx** · 2026-12-06 · Scope: design research, no implementation or live task mutation.

**Recommendation in brief.** Implement project cancellation as a reversible, inherited state with a real `[-]` checkbox projection. Cancelling a project's `^prj` should cancel its open owned work immediately; reopening should remove that inherited state and restore only the work Bob changed. Store the cause and restoration information durably beside each affected task. Show a quiet, linked **Cancelled by project** explanation instead of manufacturing Cancel Log entries. Use one shared planner for explicit gestures and `bob task reconcile`.

This is a good feature. A loop that calls today's ordinary task-cancel operation for every child would be the wrong implementation: it loses the distinction between an independent decision and an inherited consequence, and therefore cannot reliably satisfy reopening.

**What the actual task asks for.**

I read `bob.md#^fix-project-cancel` through `bob query`. Its requirements are:

- Mark all child tasks cancelled when their project is cancelled.
- Verify the eventual implementation by cancelling `sase_blog_drafts#^prj`.
- Reverse those child cancellations when `^prj` reopens, possibly through `bob task reconcile`, leaving no automatic Cancel Log behind.
- Clearly explain on each affected child that its project caused the cancellation.

The second and third bullets make this substantially more than a bulk status edit. Reopening must be a durable product behavior, not an undo stack that disappears when Obsidian restarts.

A read-only query of the named example found `sase_blog_drafts.md` at frontmatter `status: wip`, with a Blocked `^prj` and **35 ordinary `#task` rows, all Blocked and carrying `#prj_is_blocked`**. A parent-link query also returned `done/sase_blog_drafts_done.md`, containing one archived task. That archive is a useful real counterexample: a note pointing to this project is not automatically an active subproject. Counts are observations at research time, not constants for implementation tests. The query engine also reported unrelated ambiguous vault links; the observations above used exact file paths.

I did not cancel the example. This turn requests research; live verification belongs after the feature exists. I independently inspected the implementation and governing decisions, and did not consult any other report or researcher from this swarm.

**What exists today, and why the bug is understandable.**

| Evidence | Current behavior | Consequence for the design |
| --- | --- | --- |
| `docs/projects.md:1291–1375` | Task Card cancellation writes `[-]`, a cancelled date, optional Cancel Log, prunes today's links, and recovers dependents. The document explicitly says cancelling `^prj` leaves residents open. | This replaces an intentional shipped contract; it is not just a missing checkbox write. |
| `src/native/task_cancel/mod.rs`, `line.rs`, `recovery.rs` | The Rust planner edits one source, prunes its daily links, and invokes recovery. | Reuse the line/date and composition machinery, but do not repeat single-source recovery while building a cascade. |
| `src/native/task_complete/successors.rs:1659,2050` | Cancellation reconstructs project context and explicitly seeds `Recover("cancelled_project")`. | Cancelling a blocked project currently tends to free its residents. The new inherited state must take precedence over that branch. |
| `src/native/project_dependencies/blocking.rs:48` | `ProjectContext` recognizes a nonterminal project with an open `^prj`. | A cancelled project disappears from this recognition model. It cannot be the sole ownership model for either cancellation or restoration. |
| `src/native/project_dependencies/tree.rs` | Resolved scalar `parent:` links form the project tree; traversal is bounded at 16 levels. | Reuse identity and parent resolution, but validate cycles and depth rather than quietly truncating a destructive operation. |
| Navigation plugin `240-cancel-and-lanes.js`, `540-plugin-decay-picker-and-cancel.js` | JS has its own cancellation planner and editor application path. Cross-note daily cleanup may happen afterward and fail without rolling back the source. | Fixing only Rust or only Task Card would leave inconsistent behavior. |
| `src/native/task_status_hooks_write/apply.rs` | Guarded staged writes save recovery copies and can report `PartialApply` after some notes changed. | Existing infrastructure is valuable, but it is not a database transaction spanning files. |
| `docs/task-relations.md` §23 MD8 | Moving-label gestures already delegate to one Rust planner/command and expose guarded Undo. | There is an established model for delegating a complex cross-note gesture instead of maintaining another JS implementation. |
| `docs/projects.md:1475`, collect-done test `skips_finished_project_with_terminal_status` | Archiving skips terminal project notes. | Preserve and explicitly test this protection for inherited cancellations and transitional project state. |

Code observations refer to bob-cli `14d02c199cd1609e7a83c442c70f70a1ebef71b9` and bob-plugins `189250b90229e686f66b6411285073a175155537`. This was source and contract inspection, not a runtime reproduction or performance benchmark.

**Critique: the useful idea is cancellation inheritance, not universal tree closure.**

A project cancellation means its remaining work is no longer being pursued. Leaving those tasks in Ready, Next, or Pending contradicts that intent. The proposed feature resolves a real mismatch between the project and the work queue.

But “child” needs a firm boundary. Bob has physical task ownership, project parent links, prerequisites, relations, mentions, Task Links, and task requirements. They are not interchangeable. In particular, `fix-project-cancel` itself appears as a prerequisite of the example project. Cancelling the example must not cancel the prerequisite that implemented this feature.

Completion should remain separate. Marking an outcome achieved does not prove every open follow-up was done; automatic completion would falsify work history. This research recommends changing **cancellation only**.

External products reinforce that these are distinct product choices, rather than a universal parent-child rule. Asana documents that tasks assigned to you remain in My Tasks after their project is archived, and archive does not update project status. That is suitable for archival organization, but does not satisfy this request to retire work. [Asana: Understanding projects](https://help.asana.com/s/article/understanding-projects?language=en_US)

The interaction should make reversal both available and discoverable. Nielsen Norman Group recommends clear exits, understandable labels, and support for undo; this supports a visible project-reopen path and a named immediate Undo action. It does not establish the correct task semantics; Bob's requirements and ownership model do that. [NN/g: User Control and Freedom](https://www.nngroup.com/articles/user-control-and-freedom/)

| Approach | Attractive property | Main failure | Assessment |
| --- | --- | --- | --- |
| Hide tasks belonging to cancelled projects | Small change, naturally reversible | Markdown and external Tasks queries still see open tasks; every reader must learn an extra exclusion | Reject as the primary implementation |
| Call ordinary Cancel on all descendants | Real cancelled checkboxes | No reliable cause ownership; reopening can resurrect independently cancelled work; creates unwanted log history | Reject |
| Reopen all `[-]` rows when `^prj` opens | Very simple | Cannot distinguish old independent cancellations, completed work, and newly inherited cancellations | Reject |
| Local receipt/cache only | Easy instant Undo | Breaks across restart, other machines, moves, and later reconcile | Useful only for immediate Undo |
| Durable inherited state plus normal checkbox projection | Queries stay compatible; cause and restoration are precise | Requires a small metadata contract and lifecycle integration | Recommend |

**Explicit requirement adjustments.**

1. **Ownership scope:** “all child tasks” should mean all open real `#task` residents of the project and its active subproject subtree. Include nested `#task` rows, hidden rows, and scheduled rows. Do not traverse arbitrary task links, dependencies, references, aliases, folders, or `[root::]` attribution. Recursive subprojects are a deliberate extension of the underspecified wording; they avoid work escaping cancellation merely by moving into a child project note.
2. **Restoration scope:** restore only tasks bearing valid inherited-cancellation provenance. Preserve tasks already Done or independently Cancelled. Do not infer provenance from dates, similar descriptions, or proximity to `^prj`.
3. **Restoration outcome:** resume the saved open lane, then apply current blocking rules. A previously Blocked task is not promised to become Ready, and a saved Next task may now be Blocked. Do not restore historical Today placements or automatically schedule work.
4. **Explanation:** inherited cancellations create no Cancel Log entry at all. Their temporary explanation disappears on restoration. Authored cancellation reasons on the project itself retain ordinary history semantics; existing child logs are preserved.
5. **Timing:** managed gestures settle the entire affected set before reporting success. Raw edits, external tools, and sync converge on the next reconciliation. “At the same time” should not promise simultaneous filesystem writes or instantaneous agreement across machines.
6. **Undo versus reopening:** immediate guarded Undo reverses the exact gesture where safe; reopening is a longer-lived semantic operation that respects later edits and current dates. They must not share an implementation that blindly restores old whole-file snapshots.
7. **No completion expansion:** marking `^prj` Done does not mark children Done. The new automatic state exists only while an owning project is cancelled.

These changes preserve the intent while making it implementable and safe to use repeatedly.

**The ownership model.**

Build a lifecycle-neutral project ownership graph from typed project notes, their unique exact `^prj` identity, and resolved scalar `parent:` links. Resolve exact paths first and otherwise only unique basenames, as the accepted subproject decision requires. Do not use the current open-only `ProjectContext` predicate to decide whether a cancelled project exists.

The `parent:` relationship is authoritative. Generated Projects catalogs and legacy Sub-projects rows can be stale and should not enlarge cancellation scope. There is a noteworthy existing inconsistency to avoid copying: project-finished pull-in currently reads catalog child membership, whereas blocking uses `parent:`. Cancellation needs one ownership rule, not whichever helper is easiest to call.

For an explicitly cancelled project P, traverse the active project tree captured before the edit. Already Done child projects are boundaries. Independently Cancelled child projects already own their own cancellation state; do not overwrite their lifecycle or claim their old terminal tasks for P. An inherited-cancelled child project remains structurally traversable because its recorded base state is open. A `root: true` statistics boundary does not sever project parentage.

A task elsewhere that merely links to P is excluded. An archive note whose parent is P is excluded. Non-project notes between projects break this project-only tree. Do not turn generic note ancestry into lifecycle ownership.

Unknown statuses, duplicate `^prj`, ambiguous ownership, cycles, malformed provenance, or a depth overflow in the affected component must produce an actionable refusal for a managed gesture. Do not turn a truncated traversal into a successful cancellation. Unrelated damaged components should not block a valid project operation.

**A concrete state model.**

Each task has a base state and, optionally, an inherited project-cancellation record. Most tasks need no extra metadata. The record is created only when an open task first becomes cancelled by a project and is removed when that condition is successfully reversed or explicitly superseded.

Logical record, independent of its eventual text encoding:

| Datum | Purpose |
| --- | --- |
| Schema version | Reject unknown future forms rather than guess |
| Resolved cause project link(s) | Human explanation and stable scope; path plus `^prj`, never title matching |
| Saved open status symbol/type | Restore Ready, Next, or Pending; remember that Blocked must be recomputed |
| Prior cancelled-field value or absence | Remove only the projected date, preserving any pre-existing bytes/semantics |
| Projected cancelled-field value and ownership marker | Detect edits to the fields Bob owns before restoring them |

Preserve description, IDs, schedules, priority, repeat rules, freshness, notes, requirements, relations, and existing logs in place. This is a patch of owned fields, not a backup of the whole task block. A separate operation receipt may retain whole-note preimages for guarded immediate Undo, but it is not the authority for future reopening.

My preferred storage shape is **one compact managed child line**, not several long inline fields appended to an already crowded task. Illustrative human-facing shape:

```markdown
- [-] #task Draft the article [cancelled:: 2026-12-06] ^draft
  - ⊘ **PROJECT CANCELED:** [[sase_blog_drafts#^prj]] · resumes Blocked
```

This illustrates presentation, **not a sufficient serialized record**: the production grammar must encode every datum above unambiguously, including absent versus existing date fields and versioning. Keep that encoding in the same synced Markdown block, behind a concise rendered label. A machine-only local database or an opaque HTML comment is a poorer sole authority for a vault that must remain inspectable.

Register this row with Bob's shared task-anatomy classifier, fixture vectors, and mark before any writer emits it. Otherwise tidy, move, split, or promotion could treat it as a user note or drawer. Prefer the existing managed-link zone, after Depends-On; never impersonate a Cancel Log. This is a concrete addition to the closed anatomy registry, not permission to invent ad hoc child rows.

An inline namespaced field representation is a reasonable fallback if the implementation spike proves that the managed row adds excessive parsing complexity. The important decision is synced, task-local, versioned provenance; the exact spelling is the remaining contract-design detail.

The state transitions should be explicit:

| Before | Event | Required result |
| --- | --- | --- |
| Open child, no record | Owning project cancelled | Save base state once; materialize `[-]` and date; attach cause |
| Inherited-cancelled child | Reconcile again | Byte-identical no-op; do not overwrite saved status with `[-]` |
| Inherited-cancelled child | Additional ancestor cancellation applies | Update cause set; preserve the original base state |
| Inherited-cancelled child | One cause disappears | Remain cancelled if any applicable cause remains |
| Inherited-cancelled child | Last cause disappears | Remove only managed projection; restore base then recompute current blocking |
| Independently Done/Cancelled child | Parent cancelled or reopened | Leave terminal state and history unchanged |
| Inherited-cancelled child | Explicit “Keep cancelled” | Convert to independent cancellation; discard automatic restoration claim; record only the user's optional reason |
| Inherited-cancelled child | Authored description or note edited | Keep the edit; restoration remains possible |
| Inherited-cancelled child | Cause cannot be resolved or record is damaged | Preserve current data and report conflict; missing is not evidence of reopening |

Compute causal roots from **base** project states, not projected `[-]` states. Otherwise a child project's inherited cancellation becomes a new independent cause, and the subtree never reopens. Multiple causes must work for nested independent cancellations and overlapping batch selections. Deduplicate task identities before counting or writing them.

A managed reopen of an inherited-cancelled child while its parent remains cancelled should explain the cause and offer navigation to the project or moving the task out. It should not silently create a permanent “ignore parent” exception. A managed independent-cancellation action is different and must be available even though the effective checkbox is already cancelled. A raw edit that changes a cancellation-owned field is not safe proof of intent: report a conflict or a repair choice, never silently overwrite it. A raw `[-]` rewritten identically is fundamentally unobservable; documented explicit actions are needed to change that intent.

On a valid task move or project reparenting, reevaluate ownership. Release an old cause only when the changed relationship is resolved and proven, then apply any new cause. An unresolved rename or deleted parent is a conflict, not an automatic mass reopening. Move/split/merge writers need explicit rules for transferring or clearing the record; ordinary task merge must not duplicate it into unrelated work. The existing prohibition on merging a `^prj` source should remain.

Changing a root from Cancelled to Done also removes the cancellation condition. Its formerly inherited children resume according to the same rule; they are not completed. The UI should disclose this count just as it does for reopening, because this is a consequence of keeping completion semantics unchanged.

**Reopening without erasing work.**

For saved Ready, Next, and Pending, restore that status if the cancellation-owned spans still match, then let current prerequisites and project dates override it with Blocked when necessary. Saved Blocked is a request to re-evaluate the block, not to recover a forgotten older lane. This does not reintroduce pre-block lane persistence, which the existing sticky-lane decision rejected.

Do not restore old freshness or schedule snapshots: those fields should not have been changed merely to cancel the task. Do not create a fresh review commitment just because the project reopened. Apply existing unblock-stamp rules only when there is a real corresponding unblock transition.

Most importantly, do not automatically rebuild the old Pomodoro plan. Reopening a project next week does not mean last week's daily arrangement is today's intent. The task should return in its appropriate lane, with no new Task Links or successor selection. Immediate Undo can restore untouched daily links from its guarded receipt; ordinary reopening cannot.

The parent project's authored Cancel Log can remain historical after a later reopen, just as ordinary cancellation history does. Children gain no automatic log to clean up. If exact immediate Undo reverses that parent gesture, it can remove the parent entry that gesture wrote when the receipt still matches. “No cancel log left behind” is therefore satisfied for inherited child cancellations without deleting user history.

**The interaction should be quiet and explicit.**

Keep the existing Task Card `x` entry and optional reason stage. When the target is a recognized project, relabel the action **Cancel project** and let that same stage show the effect. No second generic “Are you sure?” modal is needed: the existing stage is the review point.

For the current example, the shape would be:

```text
Cancel project
SASE blog drafts

35 open tasks will be cancelled with this project.
Reopening the project restores these tasks.

Reason (optional)
[                                                   ]

▸ Review 35 tasks

Esc  Keep project                 Enter  Cancel project
```

Subprojects add a line such as “Includes 2 subprojects,” with affected rows grouped beneath their owning project. Show separate counts for project lifecycle rows and ordinary tasks; never make `36 tasks` ambiguously include the root. Disclose independently closed work in an expandable explanation, not a wall of disabled checkboxes. The sample count is illustrative and must come from the authoritative plan at gesture time.

A child row should retain its normal cancellation checkbox and show a small linked caption **Cancelled by SASE blog drafts**. Use the same monochrome stroke family as the managed task marks. Do not strike the cause link, dim it into unreadability, or communicate the distinction through red alone. Keyboard focus reveals the source just as existing task decorations do. Reading view, Live Preview, task cards, and plain Markdown should all make the cause intelligible.

The project card can summarize **Cancelled · 35 tasks follow this project**. Reopening previews **35 tasks resume; 0 independently cancelled tasks change** with the actual counts. A completed operation produces one notice with **Undo cancellation** and **View project**, then advances the review walk at most once. Keep explanatory state visible on the child after the toast disappears.

For a relation such as `superseded by`, preview the project effect in the existing relation confirmation. Do not retain a strip that says only “cancels source” when it now retires a subtree. If the relation target lies inside that subtree, refuse the composed gesture: the promise that the replacement survives would otherwise be false.

**Implementation architecture and integration boundaries.**

Use one pure Rust planner over staged snapshots, returning changed fields/postimages, affected identities, causes, counts, conflicts, and cleanup effects. Both preview and commit consume that plan. Its lifecycle-neutral ownership view should be separate from active blocking recognition; share the existing resolver rather than duplicate its semantics.

The planner's conceptual order is:

1. Resolve and validate ownership and current provenance from a consistent read set.
2. Apply explicit root intent and relation dependency transfers in the staged snapshot.
3. Derive all inherited cancellation/restoration outcomes from base states.
4. Materialize the full set of task/status/provenance edits.
5. Prune today's affected live Task Links and re-evaluate external dependents against the final set.
6. Settle note grouping and project/catalog projections; publish one guarded result.

Do not recover a resident halfway through this pipeline and then cancel it. Do not emit successor offers for cancellation. External dependents retain existing “terminal prerequisite no longer blocks” semantics, and reopening re-evaluates those dependencies too. A moving cancel label still moves the source's dependents to its replacement before closing; it must not silently transfer every child's dependents as an additional feature.

Add the same projection pass to `bob task reconcile`. It must run before generic terminal-task exclusion, before the old cancelled-project recovery branch, and before irreversible archival decisions. It needs to read terminal project notes and restoration records, even when normal project blocking ignores them. Project sync should project frontmatter and catalogs from settled task state, without becoming a second independent cancellation writer.

| Surface | Required integration |
| --- | --- |
| Task Card, counted selections, Task Link selections, decay cancellation | Preview project expansion and delegate project operations to the shared planner |
| Status cycler, transclusions, supported checkbox interactions | Route managed project cancellation/reopening through the same service; raw edits heal in reconcile |
| Capture cancel labels and `bob task relate` | Compose subtree changes with relation edits/transfers before any recovery |
| Reconcile after raw Markdown edits or sync | Derive and reverse inherited state idempotently; preserve authored terminal rows |
| Mac Capture | Render Bob's preview/counts/conflicts and submit the result; no client-side graph or provenance logic |
| Task views, badges, requirements, status groups | Understand effective cancelled checkbox plus explanatory provenance; no auto-written requirement checkboxes |
| Archive, tidy, move, split, merge, project promotion | Preserve ownership metadata correctly and never strand restorable work in an archive |
| Gmail/recurrence writers | Respect inherited state and update base intent deliberately; never silently defeat or duplicate cancellation |

A desktop delegation path should account for open unsaved buffers. A subprocess reading older disk content must not overwrite a newer editor: stage editor snapshots through the established guarded interface, or refuse and request a refresh. Capability-gate older binaries/plugins; do not silently fall back to root-only cancellation after displaying subtree effects. Mobile needs either the same supported planner or an honest deferred/raw-edit reconciliation behavior; do not claim immediate parity where no backend exists.

Recurrence and Gmail deserve explicit conformance, not accidental treatment as ordinary rows. Inherited cancellation should suspend the child's current open state without producing a new recurring occurrence or authorizing any email-side action. Preserve repeat metadata and existing mail-close policy. If a writer cannot guarantee this, the managed project gesture must refuse before writing and name the unsupported rows. “Succeeded except for several live children” would violate the feature. These cases are an implementation release gate, not a recommendation to weaken the final product semantics.

**Reliability: reuse the writer, but describe its limits accurately.**

Preflight the complete scope and all notes that determine it, including unchanged project parents. Guard against tasks being added, moved, or reparented after preview; checking only the files with proposed writes is insufficient. Replan from current snapshots on bounded retries. If the affected set materially changes, refresh the preview and require a fresh commit gesture.

The existing writer stages temporary files, keeps originals, validates before replacement, and reports partial application. Reuse it. Do not advertise strict multi-file atomicity that its source does not provide. The practical guarantee should be: no normal successful response until the complete planned state is installed; failures name applied/deferred work and preserve recovery evidence.

For a direct cancellation, making root intent durable before child projection allows reconcile to finish a crash-interrupted operation. Reopening similarly makes the removal of root intent durable before all children restore. Cancellation provenance must be installed in the same note write as each child's `[-]`; there must never be a successfully written child with no restoration record. Relation transactions require an explicitly tested ordering around dependency transfers and root intent rather than copying root-first blindly.

Application locks and a pending operation indicator should keep Bob's participating writers from treating intermediate state as settled. Nonparticipating readers can still see transitional files. If the process dies, reconcile derives the remaining work from durable root intent and per-task records; the local write journal supplies extra repair evidence, not the only copy of semantic state. Conflicting later edits stop automatic repair for the affected record. Do not blindly roll back over another writer.

Daily-note cleanup needs particular care. Existing cancellation docs say dedicated link bullets lose their subtrees, while the accepted consumption decision preserves authored notes when retiring blocked links. For this reversible project operation, deliberately choose the latter preservation principle: remove live scheduling links, retain authored note content and recorded closed-session time, and delete only entries this operation actually empties. Align immediate and reconcile cleanup for inherited cancellations so a later generic cancelled-reference pass cannot remove content the first pass preserved. This is an explicit narrow behavior adjustment, not a claim that today's cancellation already preserves it.

A guarded **Undo cancellation** should restore the operation's root edit, child projections, and associated daily edits only where the complete receipt remains applicable. If intervening edits prevent exact Undo, say so and offer **Reopen project**, which does semantic restoration. Do not promise one cross-file `Ctrl+Z`: current Task Card documentation explicitly limits native editor Undo across notes.

**Decisions that govern the design.**

- `decisions:subprojects-inherit-project-blocking`: scalar parent resolution and owned subtree semantics. Its existing terminal-parent and delayed-descendant-recovery rules concern blocking; cancellation needs a distinct lifecycle view, not a silent reinterpretation of that predicate.
- `decisions:projects-block-from-prj-line`: project intent originates on `^prj`, not new frontmatter policy flags.
- `decisions:task-deps-are-depends-on-links`: dependencies are not ownership and must never be recursively cancelled.
- `decisions:task-reqs-are-met-with-their-task`: non-`#task` requirements become moot with the owner; do not write `[-]` or `[x]` into all nested checkboxes.
- `decisions:task-block-anatomy`: a new managed provenance row requires classifier/mark/vector support and must survive structural writers.
- `decisions:task-lanes-are-sticky`: restore actual saved open intent; current blocking wins; do not invent persistence of a lane that was already lost to Blocked.
- `decisions:unblocked-tasks-are-offered`: restoration never silently replans the day.
- `decisions:task-log-entries-are-stamped-at-write`: genuine authored logs use one write-minute stamp; inherited state is not a log.
- `decisions:consumption-keeps-notes-and-recorded-time`: preserve authored material and recorded work during cleanup.

The departure from today's root-only cancellation, the transient saved cancellation state, immediate descendant restoration, and the cleanup adjustment should be explicit in the implementation contract. They should not be smuggled in as mere refactoring.

**Validation that would make this trustworthy.**

Use shared deterministic vectors consumed by Rust and any JS presentation/classifier twin, plus integration tests of actual write composition. Important cases are:

| Case | Expected assertion |
| --- | --- |
| Named example | Root plus 35 currently open residents cancel; archived sibling note stays unchanged; later reopen restores only recorded children |
| Mixed open/Done/independent Cancelled | Only open owned rows gain provenance; terminal history remains byte-identical |
| Ready/Next/Pending/Blocked | Saved lanes resume subject to current blocks; Blocked is recomputed |
| Nested `#task` versus requirement/checklist | Real tasks cancel; requirement and authored checklist bytes do not change |
| Child projects and `root: true` | Parent ownership controls scope; statistics roots do not stop it |
| Nested independently cancelled project | Reopening an ancestor does not reopen the independently cancelled branch |
| Two cancellation causes and overlapping batches | Removing one cause is insufficient; each task is counted and written once |
| Repeated reconcile/cancel/reopen cycles | Second reconciliation is byte-identical; no duplicated records or cancellation dates |
| Restart and another machine | Reopening works from synced Markdown without the initiating process's memory |
| Edited description, moved task, renamed project | Preserve authored edits; resolve identity correctly; ambiguous/missing causes do not auto-reopen |
| Independent cancellation while inherited | Explicit Keep cancelled prevents future automatic reopening |
| Cancelled root changed to Done | Remove inherited cancellation without completing children |
| Recurrence and Gmail | No unintended new occurrence, remote action, or auto-reopen loop; unsupported shapes refuse before a managed write |
| Relation cancellation | Moving dependents is composed correctly; replacement inside subtree refuses; no transient internal recovery/offers |
| Daily note | Mixed prose, authored children, closed timed entries, other days, and unrelated empty placeholders survive as specified |
| Drift/failure | Add a task after preview, edit a parent, fail the Nth write, or terminate between notes; no false success, no overwritten foreign edit, recoverable convergence |
| CRLF, no final newline, custom recognized status | Preserve unrelated bytes and classify status by configured type, not just one hard-coded symbol |
| Old clients and raw edits | No falsely advertised immediate cascade; reconcile repairs supported raw project state changes |

The live acceptance exercise should first use a fixture matching the observed example. After implementation and successful checks, take a fresh preview for `sase_blog_drafts#^prj`, exercise cancel/reopen through the actual UI, and verify both `bob task reconcile --dry-run` and project sync have no unexpected repairs. Do not hard-code today's count or assume the project's current blocker will still be open then.

Measure graph planning once per gesture/reconcile pass. Do not scan the vault on each reason-field keystroke. Reuse a snapshot/index, deduplicate expanded roots, and return counts and display rows from the same plan that writes. No benchmark result is claimed here.

**Evidence and remaining uncertainty.**

Primary evidence was the requested vault task; exact-path Dataview queries of the example; the versioned local code and docs named above; and audited reads of the cited decisions and glossary definitions. Reproduction queries:

```text
bob query --format markdown --query 'TASK WHERE file.path = "bob.md" AND blockId = "fix-project-cancel"'
bob query --format markdown --query 'TABLE WITHOUT ID file.path AS Note, status AS Status, parent AS Parent, length(file.tasks) AS TaskRows WHERE file.path = "sase_blog_drafts.md" OR parent = [[sase_blog_drafts]]'
bob query --format markdown --query 'TABLE WITHOUT ID t.status AS Checkbox, t.blockId AS Block, t.text AS Description WHERE file.path = "sase_blog_drafts.md" FLATTEN file.tasks AS t WHERE contains(t.text, "#task")'
```

The core failure and existing cancellation/undo boundaries are well supported by source. The exact provenance grammar, oldest supported client capability, and behavior of recurrence/mail integrations still need focused implementation spikes and conformance tests. I did not inspect Mac Capture source or run the test suites; its role here follows the established thin-client contract, not an assertion of current implementation readiness. No project sources or live vault notes were changed for this research.

**Recommended solution.**

Ship **reversible project-owned cancellation**: one authoritative planner, real cancelled task checkboxes, a synced per-task cause/restoration record, and a quiet linked explanation. Apply it immediately through managed project gestures and repair it through reconcile. Reopening removes only inherited consequences, respects current blocking and later edits, and leaves independently closed work and authored history intact. Include recursive active subprojects, preserve notes and recorded time, and expose guarded Undo separately from later reopening.

For the user, the rule becomes simple: **cancel the project and its remaining work retires with it; reopen the project and only the work it retired comes back.** The implementation should spend its complexity on proving that last clause.
