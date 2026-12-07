# Reference reparenting: one move for the reading task and its note

Independent research by **cdx**, 2026-12-07. Scope: implementation and product design; no product changes made. No other report or findings from this research swarm were consulted.

**Recommendation:** add `bob ref reparent <REF> <PARENT>` as a reference-oriented entry point to the existing task-move machinery. Make updating the reference note's residence a shared, planned consequence of moving its reading task. Deliver the Obsidian move integration and an actionable **Lives under** row with it. Keep the reference files and PDF unchanged.

The premise is good, but the main missing feature is **immediate, coherent filing**, not a new parent model. Bob already treats the reading task's location as authoritative and eventually repairs the reference note during a scan. Building a second parent authority—or calling a full scan after each move—would make the system harder to trust.

## What the current implementation already does

I inspected these source snapshots locally:

| Repository | Revision |
|---|---|
| bob-cli | `d2c2d05368fbabab75e1b1106472d1d0d4f40b38` |
| bob-plugins | `2570b7ecf189835a2ba9e160e5ad6afa12a9ca86` |
| bob-mac-capture | `c688111e8a2a432d34d73a059b04b3a4cf36dd52` |

The following findings materially change the design:

1. **A modern reference has an ordinary reading task elsewhere.** A v2 reading task has `#task #ref` and a link to its reference note. The note contains a managed task embed. Its parent is the reading task's residence. The locator selects one open task outside `done/`, refuses multiple open claimants, and otherwise can select historical closed tasks. A filename or a `ref-` block-ID prefix is not sufficient evidence of this relationship. [S1, S2]
2. **Automatic reparenting already exists in the scan path.** `plan_pdf_sync_v2` excludes `parent` from synchronized PDF/note projections, derives the note's parent and managed embed from the located task, and does not require a PDF write for a parent-only move. The PDF marker's parent remains a birth hint until an explicitly authorized marker write refreshes it. A regression test, `v2_parent_move_settles_without_pdf_opt_in`, covers this behavior. [S1, S3]
3. **The displayed parent can already be newer than the stored parent.** `ref_library::build_row` takes the selected task's residence as the public row parent, then emits `parent_mismatch` if the frontmatter differs. Its diagnostic currently promises that the next scan will fix it. A library result and a frontmatter-based breadcrumb can therefore disagree temporarily. [S4]
4. **Rust task moves already repair most of the difficult links.** The planner carries task children, repairs block links and canonical dependency IDs throughout the Markdown vault, handles block-ID collisions, and plans destination-before-source writes. Capture's inbox routing, project move bullets, and transfers reuse this machinery through staged snapshots. These are essential integration points; fixing only the new command would leave existing moves incomplete. [S5, S6]
5. **Obsidian does not simply invoke `bob task move`.** Its JavaScript `planTaskMoveAcrossFiles` and `planAndWriteTaskMoveFiles` implement a separate move flow. They use live editor snapshots, apply editor transactions or `vault.process`, and attempt rollback on failure. The wrapper parks the walk and follows the moved task. The plugin refuses destination block-ID collisions, while the ordinary CLI can suffix them. [S7]
6. **The best discoverability surface already exists.** The Ref Card's Reference editor has a **Lives under** row, but it is read-only and opens the reading task. Raw `bob props` updates intentionally refuse the reference's `parent`. The Mac Refs action menu has Rename and Link to Today but no move action. [S8, S9]
7. **Destination resolution is not yet uniform.** Task-move accepts eligible nested area/project paths. The reference task index's `push_candidate` currently gives a live residence only to root notes; non-root, non-archive tasks have no residence. The creation parent resolver also uses root capture targets and aliases. Reusing these APIs without reconciling their membership rules could produce a successfully moved task whose reference no longer has a recognized residence. [S2, S5, S10]

### Small executable check

Using the installed `bob 0.7.0`, I created synthetic source/destination area notes, a v2 reference note, and an inbound task link. I ran the dry-run and then an offline task move. No personal vault data was used. This checks the installed binary, not a newly compiled build of the source revisions above.

Input reference note:

```markdown
parent: "[[source]]"
...
![[source#^ref-sample]]
```

After `bob task move source dest -b ref-sample -o`:

```markdown
parent: "[[source]]"
...
![[dest#^ref-sample]]
```

The task moved, its dependency identity became `dest__ref-sample`, and inbound links were repaired. `bob ref list -A -R all -f json` reported `parent: "dest"` and the diagnostic `frontmatter parent source ≠ residence dest; the next scan sets it`. The dry-run left the synthetic vault bytes unchanged. Temporary experiment data was removed and the source checkout restored to its original clean revision.

This is strong evidence for a narrow improvement: add the missing stored-parent consequence to the existing move, and share the existing managed-embed rules. I inspected the scan regression test and implementation; I did not execute the Rust suite, open a live Obsidian instance, or run Mac acceptance tests for this research.

## Critique and requirement adjustments

**Keep the command.** `ref reparent` is a sensible discoverable name alongside `ref today` and `ref rename`: the user knows which reference they mean, and Bob can find its reading task. In graphical interfaces, label the action **Move to…** and the property **Lives under**. “Reparent” is useful in automation; “Move to” is easier to understand while filing a paper.

**Change the ownership of the implementation.** The CLI command should be a thin resolver and executor adapter. The semantic operation belongs below both reference commands and task moves. Implementing a private command-specific patcher and later attaching it to Ctrl+Shift+M would create two operations and a failure window.

**Call out these adjustments explicitly:**

| Adjustment | Reason |
|---|---|
| Reparent changes the task's residence and the note's parent/embed; it does not move the reference bundle | Physical paths already encode reference kind, and annotation identity depends on paths. Filing belongs to the task. |
| Do not rewrite the PDF marker as part of reparenting | V2 already separates parent from sync identity. PDF writes add open-document coordination, conflicts, and binary churn for no filing benefit. |
| Support annotated references immediately | The restrictions on annotated **renames** protect changed paths; this operation changes no annotation paths. |
| Do not require a present/readable PDF | A valid v2 task and note are sufficient for a Markdown-only operation. Missing media should not prevent organizing the library. |
| First release moves open v2 reading tasks | Closed, archived, missing-task, and v1 cases have different lifecycle semantics. Refuse with a specific explanation instead of silently reopening, migrating, or manufacturing tasks. |
| Existing independently filed annotation follow-ups stay where they are | They are ordinary tasks. Moving a reading task should not sweep up related work. Future unqualified follow-ups naturally use its new residence. |
| Same-destination reparent is an idempotent repair | If the task is already there, repair stale parent/embed only; if everything agrees, change no bytes or timestamps. |
| No new capture sigil or dedicated global hotkey | Existing move syntax and Ctrl+Shift+M already express the gesture. |
| Include nested destination consistency in implementation | A successful task move must remain recognizable by the library, sync, filters, and future follow-up routing. |

The open-only scope is a deliberate limitation, not an assertion that finished references never need reorganizing. Moving an archived reading would involve archive ownership and historical attribution. Design that separately if needed. Reparenting should not silently change which historical reading is selected, nor affect siblings in a reread family.

## Alternatives and their costs

| Approach | Advantage | Why I would or would not choose it |
|---|---|---|
| Keep using task move and wait for scan | Almost no implementation | Useful baseline, but leaves a stale stored parent and no direct reference interface. |
| Edit reference `parent:` directly | Very small UI change | Wrong authority: task residence still wins, and scan can undo it. |
| Move, then call full `ref sync` or `ref scan` | Reuses existing recovery | Couples a simple move to PDF availability, unrelated metadata conflicts, annotation import, and a second failure-prone operation. |
| New command owns separate task/note editing | Easy initial implementation | Duplicates movement, identity repair, and concurrency behavior; other move surfaces still drift. |
| Watch arbitrary file edits and automatically move tasks to match YAML | Broad automation | Adds competing parent authorities and can misread cut/paste, undo, sync, or transient duplicate tasks. |
| Shared residence projection composed into existing move plans | Immediate consistency with limited new semantics | Recommended. The editor adapter and snapshot protocol are the main engineering work. |
| Rewrite all Obsidian moves through a new Rust mutation service | Maximum eventual consolidation | A reasonable later direction, but too broad a prerequisite for this feature. It risks editor state and expands the project into every task-move policy. |

## The operation and its invariants

For a selected modern reference `R`, a uniquely identified reading task `T`, and a legal destination `D`, success means:

- `T` exists exactly once as an eligible open reading task and resides in `D`.
- `R.parent` is the canonical vault-relative route for `D`, expressed as a scalar wikilink.
- The managed embed below `R`'s H1 addresses the final task path and block ID.
- Links and dependency identities that addressed the moved task still address that same task.
- The reference note path, reference ID, title, source URL, PDF, companion audio, saved-source pointer, annotation anchors, processed highlight IDs, and reread lineage remain unchanged.
- Task content and children travel with the task. Existing move-policy consequences are reported; reparenting does not invent reference-specific lane or freshness resets.

Use actual resolved identity to detect the reading task. A loose reference link in an ordinary task is not a reading task. A follow-up linking a `^h-…` anchor is not a reading task. A block named `ref-example` without the reading relationship is not a reading task. Consider all tasks carried inside a selected block, rather than assuming only its first line can reference a reading task.

**Collision policy:** preserve the block ID whenever possible. The normal Rust mover may suffix an incoming collision and must propagate the final ID to the embed and every repaired identity. Obsidian currently refuses collisions and should keep that behavior in this increment. Do not introduce a new reference-specific rename rule or claim that a block ID is absolutely immutable across moves. A later harmonization of these surface policies should be explicit.

**Freshness and blocking:** preserve existing entry-point policies. The legacy two-note CLI move preserves freshness; the `-t`/capture and Obsidian gesture paths stamp it. The CLI's conservative blocked-destination rule differs from the editor's interactive block/recovery handling. Initially make `ref reparent` use the conservative CLI move policy and document it: it does not mark a reference fresh merely because filing changed, and unsupported blocked moves refuse with a useful destination explanation. Ctrl+Shift+M retains its existing gesture semantics. These differences are existing move behavior, not reasons to implement another reference workflow. Any later uniform gesture policy should be shared by ordinary tasks too. The result must expose final status, freshness changes, live-link relocation, and pending reconciliation accurately. [S5, S7]

For destinations, prefer the existing eligible task-move area/project set, with unique aliases resolving to the same canonical route. Source inboxes are supported; destination inboxes are currently excluded from the move picker. Do not quietly use `ref create`'s larger root/inbox set as a replacement. If “put back in inbox” is desired, add it deliberately to the shared move contract. Nested eligible notes should work once residence resolution and downstream consumers share the canonical path; until that support lands, refuse nested reference destinations clearly rather than producing an inconsistent result.

## Architecture that keeps the change bounded

### 1. Extract a pure residence projection

Add a small shared module near `ref_tasks`, conceptually:

```text
plan_reference_residences(before_snapshot, final_snapshot, moved_identities)
    -> reference_note_edits + effects + diagnostics
```

The module selects affected references through the canonical task index, checks unique ownership, obtains each task's final address, and changes only the managed parent and embed. It must work from supplied text, including unsaved text and staged moves, without consulting an unrelated cached library result or opening PDFs.

Extract the managed-embed/residence pieces from the v2 implementation. Do **not** call `apply_v2_migration_note` directly: that helper also removes an open v1 tracker. Do not run the whole `plan_pdf_sync_v2` pipeline: it resolves status, parses media, and plans annotation work outside the operation's scope. Retain the parent-free hash/base contract rather than adding parent to those hashes. [S3]

Refactor the reference index/residence lookup enough to work from a staged snapshot and to support the chosen canonical path rules. A disk-only `RefTaskIndex::build` after an in-memory move would still see the old task or miss editor changes. This is necessary implementation work, not a detail to hand-wave away.

### 2. Compose before writing

Have the Rust move planner or its shared composition layer add residence edits after task addresses and link repair are finalized. The edits enter the same postimage map as the source, destination, daily links, and other repaired notes. In capture batches, calculate against the overlay containing prior staged changes; chained moves must yield the final parent, not an intermediate residence. The reference command calls this layer once and never shells out to another writer from inside an acquired lock.

The new `ref reparent` wrapper resolves a reference with the established exact-reference resolver, selects its eligible reading task, and calls the combined planner. Ambiguous URL matches, duplicate titles, and reread families require an explicit reference path; a fuzzy best match is not permission to mutate.

Manual cut/paste remains supported by the existing scan repair. Re-running `ref reparent R <current-residence>` offers a targeted Markdown-only repair that does not require a PDF scan. Existing `parent_mismatch` diagnostics can teach that exact recovery command. This avoids adding a broad new repair daemon or bulk command in the first release.

### 3. Preserve Obsidian's editor-aware writer

Extend `planAndWriteTaskMoveFiles`, not merely `commitTaskMoveSessionWrite`, so inbox routing benefits too. After JavaScript has planned its task move and settle effects, obtain the reference projection from Bob over a small versioned planning protocol. Supply authoritative snapshots/overlays, including all open editor buffers and the final task addresses. Return exact before/after reference patches and read dependencies. Merge these into the same guarded change map before any destination write.

The precise private command spelling is an implementation choice. It should be a read-only JSON request over stdin, not shell-interpolated Markdown or a second live `ref reparent` call. Start with one request per committed gesture/batch, not one subprocess per selected reference and never one per picker keystroke. Reuse a single task/reference index. Expose a capability such as `ref_reparent_v1` through Bob's existing catalog so an old binary gives a clear disabled action instead of a failed mutation.

The plugin continues applying active-note edits through editor transactions and background-file changes through `vault.process`, with preimage checks and guarded rollback. This preserves cursor, fold, and edit state. Obsidian's official guidance recommends the Editor API for active notes and `Vault.process` for background updates; its asynchronous example explicitly rechecks the preimage inside the callback. Those guarantees are per file, not a cross-file transaction. [W1, W2]

Do not substitute a guessed save delay followed by a disk-writing CLI call. Unsaved source text, unsaved reference annotations, and another open destination tab must all participate in the plan. If the canonical projection cannot be obtained or validated, refuse the affected reference move before writes. Ordinary moves without reference consequences need no new dependency on Bob.

### 4. Treat persistence honestly

The CLI should reuse the task-move guarded writer, recovery records, scoped commit, and sync behavior. Coordinate with reference scans using the established lock order, `bob_sync.lock` before `scan.lock`, without recursive acquisition. Dry-run takes no locks, creates no cache/recovery state, and performs no sync or Git writes.

Obsidian's existing editor writer is a different execution adapter; a read-only planning subprocess does not hold a lock for the later editor writes. Preserve its preimage checks and rollback, revalidate the reference/task read dependencies immediately before applying, and verify the selected task plus parent/embed after apply. Test scan-versus-editor races explicitly. If lock ownership must span the editor apply, use a real scoped lock/lease protocol acknowledged by the adapter; do not claim that a planning call alone serialized the operation. This integration is the principal technical risk.

Destination-first, auxiliary-next, source-last remains the loss-averse order. It can leave duplicates after interruption. Report partial application with changed/deferred paths and recovery information; do not announce success or blindly replay selectors. Restore before-images only when current bytes still equal this operation's after-image, so rollback cannot erase concurrent user edits. If final verification fails, the UI remains in a repair state.

A local success followed by a sync failure must be distinguishable from a failed local move. Report `applied`/`committed` state and a sync warning so the client refreshes to the new residence and offers sync recovery instead of inviting a duplicate move. Preserve the chosen command family's exit conventions rather than interpreting any subprocess failure as “nothing changed.”

## CLI and JSON interface

Proposed public interface:

```sh
bob ref reparent <REF> <PARENT>
bob ref reparent ref/papers/attention bob -d -f json
bob ref reparent ref/papers/attention bob -o
```

Reuse standard `-b/--bob-dir`, `-r/--ref-dir`, `-d/--dry-run`, `-f/--format`, and `-o/--offline` conventions. If retry timeout is exposed, give it a free short alias such as `-T`; `-r` already means reference directory here. Options and subcommands stay alphabetically ordered in help. Complete references and eligible destinations with useful labels and paths. Honor `NO_COLOR` and keep JSON stdout to one envelope.

A concise human success:

```text
↪ Attention Is All You Need
  Reading → Bob
  Reading task and reference updated · 3 links repaired
```

A same-place repair says “Updated reference filing”; a complete no-op says “Already under Bob.” Preview uses future-tense language and names meaningful consequences such as a changed task anchor or blocked destination. It should not require confirmation for each ordinary move; selecting a destination and pressing Enter is the deliberate gesture.

Use schema version 1 for the new response, with fields along these lines:

```text
ok, schema_version, command, dry_run, changed, outcome
ref {path, title}
task {from, to, old_block_id, new_block_id, destination_line}
parent {from, to}
effects {reference_notes, repaired_links, renamed_block_ids,
         freshness_changes, status_changes, relocated_links, needs_reconcile}
applied_paths, deferred_paths, recovery_directory, git, warnings, error
```

Outcomes should distinguish `moved`, `repaired`, and `unchanged`. Errors should distinguish ambiguous reference, duplicate reading tasks, legacy tracker, no reading task, closed/archive task, invalid destination, stale plan, and partial apply. Return candidates with paths where the user can resolve ambiguity. Include a server-issued expectation fingerprint for previews used by graphical clients, or equivalent read-dependency checks: submitting a destination must not silently apply to a different reading task after a concurrent edit.

## Interfaces: make the common action feel effortless

| Surface | Proposed behavior |
|---|---|
| Obsidian Ctrl+Shift+M on a reading task | Keep the current destination picker; add its reference consequence to the same guarded move. Follow the task and park the review walk exactly as today. |
| Ref Card / Reference editor | Make **Lives under** offer **Change…**, opening the same destination picker for the linked reading task. Keep raw YAML parent editing owned by Bob; this is an action dispatch, not a writable property. |
| Reference note command palette | Add **Move reference to…**, resolving the current reference. This makes the feature discoverable without learning a shortcut. |
| Obsidian Reading Board | Offer the same Move to action in the row's existing action surface. Refresh from one updated library snapshot; preserve the current reading/filter context. |
| Mac Bob Refs | Add **Move to…** beside Rename and Link to Today in the actions menu, plus an inspector affordance. Use a native destination card backed by Bob's candidates, preview, and result. |
| Capture and inbox routing | Existing route and move syntax gains the same reference updates. No new sigil. |
| `ref show`, `list`, `find`, doctor | Show coherent residence after the move; retain `parent_mismatch` for external drift with a targeted repair hint. |
| Reference title card / parent breadcrumbs | Update parent labels and root hue from the committed result and refreshed snapshot; do not make the card jump or replace its title. |

The destination card should reuse current picker typography, spacing, keyboard behavior, and project hues. One compact arrangement is enough:

```text
Move reference
Attention Is All You Need
Lives under  Reading

Search areas and projects…

  Bob              Project · Work / Tools
  Research         Area

Reading → Bob                  Enter Move   Esc Cancel
```

Show paths/breadcrumbs to distinguish repeated labels. Mark the current home as “Current.” Use root color as a quiet cue, never as the only information. State disabled reasons inline. Keep long titles truncated visually with full accessible text. Avoid a second, visually unrelated “reference administration” dashboard.

On a reference-note action, remain on the reference and update its breadcrumb; optionally provide **Open task** after success. On the task hotkey, follow the task as the accepted walk decision requires. On the Mac, keep the same reference selected because its path did not change. If a parent filter excludes it after the move, show a brief “Moved to Bob” result and focus the nearest remaining row rather than resetting the list.

The Mac already serializes rename/scan activity and refreshes after mutation; generalize that mutation lane for reparenting. Closing the card must not kill an already-started write. Watcher events should collapse into one post-operation refresh. No Swift implementation of parent resolution or Markdown writes. [S9]

**Undo should be real or absent.** A reversible move is attractive, but a generic editor undo can restore only one file. Offer Undo only when the adapter can apply the inverse composite operation with current-state checks. A simple reverse reparent is “Move back,” not exact Undo: it may change insertion order, collision suffixes, or freshness. The CLI's scoped commit and existing recovery provide the initial safety net; do not promise a new general undo service as a prerequisite.

## Implementation sequence and acceptance

This is a proposed implementation sequence, not an approved SASE implementation plan.

1. **Core and contracts:** implement the snapshot-based residence projection and canonical path support; compose it into shared Rust moves; add `ref reparent`, same-parent repair, JSON effects, diagnostics, and capability discovery.
2. **Obsidian delivery:** add the editor snapshot planning adapter and integrate it into the shared move writer, including counted/mixed moves and inbox routing. Add the Reference editor action and palette entry. This is part of the minimum useful release, not optional follow-up polish.
3. **Mac and remaining reference entry points:** add the native action/card, mutation-lane handling, Reading Board action, and command completion. Reuse returned semantics and existing visual language.
4. **Acceptance and documentation:** exercise the race/recovery cases below, update the behavior contracts and generated CLI docs, and validate the existing move behaviors stayed intact. Measure picker and submit latency on realistic vault sizes; target no extra work per keystroke and one reference-planning request per committed batch. No latency numbers are claimed by this research.

Required acceptance cases:

| Case | Expected evidence |
|---|---|
| Ordinary v2 move, annotated or missing PDF | Task, parent, and embed agree immediately; PDF bytes and annotation anchors are unchanged. |
| Existing inbound links, dependencies, authored children | Links still resolve; children and fields retain the chosen move policy. |
| Existing follow-ups and future follow-up intake | Existing tasks stay filed; subsequent unqualified intake uses the new residence without duplication. |
| Same destination, once stale then already consistent | First run repairs only the note; second run changes no bytes or mtimes. |
| Missing/deleted/duplicated managed embed | Heal the managed slot without altering unrelated authored embeds or annotations. |
| Block-ID collision | CLI propagates its final suffix everywhere; editor refusal happens before writes. |
| Duplicate claimants, v1 tracker, missing task, closed/archived reading | Clear typed refusal; no inferred winner, replacement task, or reopening. |
| Nested area/project and alias ambiguity | Canonical full path survives list/show/filter/scan and follow-up routing; ambiguous names refuse. |
| Blocked project, inherited type/clock change, Today links | Existing move consequences remain correct; closed time records are unchanged. |
| Mixed/count-selected tasks and chained capture moves | One complete preflight; only affected references update; final residence wins. |
| Unsaved source, destination, and reference editors | User text survives; stale plan refuses or replans; cursor/folds and review parking remain correct. |
| Scan race, external edit, failure after each replacement | No silent lost text; exact applied/deferred state and guarded rollback/recovery. |
| Retry after a completed or partially completed call | Completed move becomes no-op; partial write never blindly duplicates the reading task. |
| Old Bob binary, malformed JSON, capability mismatch | Action unavailable with a useful reason; no partial move. |
| Parent-filtered Mac/Reading Board and reread family | Stable selection or deliberate neighbor focus; no change to sibling readings. |

Relevant suites include Rust task-move, capture move, reference selection, and v2 scan integration tests; plugin task-move plan/history tests and Ref Card acceptance fixtures; and RefsCore/macos action, decode, busy-state, and selection tests. Run repository-required checks for the code actually changed. Swift work must compile and pass the exact-SHA macOS CI gate; portable checks alone do not verify AppKit targets. Plugin changes require their generated build checks and `bob plugins sync` deployment. Update `docs/task-move.md`, `docs/ref.md`, the v2 sync contract, plugin Ref Card/hotkey docs, and Mac Refs docs. The daily release train owns version bumps.

## Governing decisions and evidence

Audited memory consulted included the decisions roster, CLI and documentation rules, artifact rules, reference vocabulary, and these applicable decisions:

- `decisions:task-move-never-advances-the-walk`: the hotkey follows the task and parks the walk.
- `decisions:reference-renames-keep-identity`, as amended by `decisions:reference-ids-follow-file-stems`: distinguish bundle renames from residence changes; do not re-key reference IDs for a reparent.
- `decisions:reference-sources-are-preserved-write-once`: preserve saved sources and their pointers.
- `decisions:references-are-ingested-at-birth`: respect maintenance/scan coordination and keep annotation sync separate.
- `decisions:mac-capture-is-a-thin-client`: Bob owns semantics and vault mutation; Swift presents the result.
- `decisions:task-lanes-are-sticky`, `decisions:projects-block-from-prj-line`, and `decisions:subprojects-inherit-project-blocking`: preserve established lane/blocking semantics and avoid stale Today links.
- `decisions:off-clock-note-defaults-filter-by-task-type` and `decisions:open-pomodoro-names-follow-task-links`: residence can affect future clock/type attribution; reuse the existing move/ledger mechanisms and preserve closed history.

Source links below identify the locally inspected revisions; no repository files were fetched through web endpoints. External browsing was limited to the Obsidian documentation.

- **S1:** [V2 reading-task contract](https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/docs/highlights-ref-sync.md#reading-tasks-in-parent-notes-v2).
- **S2:** [Task selection](https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/src/native/ref_tasks/select.rs), [index and residence](https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/src/native/ref_tasks/walk.rs), [line parsing](https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/src/native/ref_tasks/line.rs).
- **S3:** [V2 sync planner](https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/src/native/highlights_ref/sync.rs), [reading planner and migration helper](https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/src/native/highlights_ref/reading_plan.rs), [scan integration tests](https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/tests/cli/highlights/scan_integration.rs).
- **S4:** [Library row construction and mismatch diagnostic](https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/src/native/ref_library/mod.rs).
- **S5:** [Move contract](https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/docs/task-move.md), [move planner](https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/src/native/task_move/plan.rs), [move command](https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/src/native/task_move/command.rs).
- **S6:** [Capture move composition](https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/src/native/capture/batch_move.rs).
- **S7:** [Plugin move planner](https://github.com/bobs-org/bob-plugins/blob/2570b7ecf189835a2ba9e160e5ad6afa12a9ca86/plugins/bob-navigation-hotkeys/src/250-task-move.js), [shared move writer](https://github.com/bobs-org/bob-plugins/blob/2570b7ecf189835a2ba9e160e5ad6afa12a9ca86/plugins/bob-navigation-hotkeys/src/655-plugin-inbox-route.js), [editor/file write primitive](https://github.com/bobs-org/bob-plugins/blob/2570b7ecf189835a2ba9e160e5ad6afa12a9ca86/plugins/bob-navigation-hotkeys/src/642-task-move-write.js), [move focus/park wrapper](https://github.com/bobs-org/bob-plugins/blob/2570b7ecf189835a2ba9e160e5ad6afa12a9ca86/plugins/bob-navigation-hotkeys/src/650-plugin-move-commit.js).
- **S8:** [Ref Card contract](https://github.com/bobs-org/bob-plugins/blob/2570b7ecf189835a2ba9e160e5ad6afa12a9ca86/docs/ref-card.md), [Reference property settings](https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/src/native/props/contract/settings.rs).
- **S9:** [Mac reference actions](https://github.com/bobs-org/bob-mac-capture/blob/c688111e8a2a432d34d73a059b04b3a4cf36dd52/Sources/BobMacCapture/Refs/RefsActionsMenu.swift), [mutation and refresh orchestration](https://github.com/bobs-org/bob-mac-capture/blob/c688111e8a2a432d34d73a059b04b3a4cf36dd52/Sources/BobMacCapture/Refs/RefsLibrary.swift).
- **S10:** [Parent resolver](https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/src/native/parent_notes.rs), [reference mutation helpers](https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/src/native/highlights_ref/reference_mutation.rs).
- **W1:** [Obsidian plugin guidelines](https://docs.obsidian.md/plugins/releasing/guidelines), accessed 2026-12-07: active-editor writes, background-file writes, and avoiding unnecessary default hotkeys.
- **W2:** [Obsidian Vault API guide](https://docs.obsidian.md/Plugins/Vault), accessed 2026-12-07: per-file processing and asynchronous preimage validation.

## Recommended solution

Build `bob ref reparent` and the shared Markdown residence projection together, then integrate that projection into Rust moves, capture moves, and Obsidian's existing editor-aware move writer before presenting the feature as complete. Make **Lives under → Change…** the primary reference-note affordance and **Move to…** the native Refs action. Keep the reading task as the authority, repair parent and embed immediately, leave PDFs and annotation identities alone, and retain scan repair for external edits. This gives Bryan one understandable action with consistent filing, while spending the engineering effort on the actual hard part: safe composition with existing task movement and live editor state.
