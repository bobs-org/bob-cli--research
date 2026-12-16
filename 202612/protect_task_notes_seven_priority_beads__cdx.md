# Seven bob-cli fixes to protect task notes and restore everyday commands

Independent research by cdx · 2026-12-16 · bob-cli `edd11bf3c` · bob-plugins `6f216e074`

## Recommendation

Run one epic with **seven sequential phases**, in the order below. Four bugs remove Markdown or damage links as Bob cleans up the daily ledger. They share enough machinery that each phase can test the rules established by the preceding one. The next three have small, reproducible failures in the task editor and period reports. Stop after seven so the lander can verify both repositories and the actual Obsidian gestures.

| Rank and phase | Task bead | What I observed | Why here |
| --- | --- | --- | --- |
| 1 | `bob-cli-xc` | Reconcile deleted an indented paragraph and the enclosing session for both a canceled task and a future-scheduled task. | Unattended loss through two paths. Establish what counts as surviving content first. |
| 2 | `bob-cli-xd` | Duplicate cleanup erased prose, sometimes a second task's link, and sometimes the whole later session. | Unattended loss in two separate passes. Reuse phase 1's content check. |
| 3 | `bob-cli-xa` | A cancel label dropped a nested list. One project cancellation dropped notes in two generations of the project tree. | A single deliberate action has a wide reach. Requires an explicit change to the existing cancel contract. |
| 4 | `bob-cli-xb` | Pruning the first link before a comma broke the list marker. Reconcile then failed to promote the surviving task. | Finish the mixed-line case in the same cancel writer while its cross-repo tests are fresh. |
| 5 | `bob-cli-yk` | Done discarded authored text and the completion date after an unfinished field. | Silent loss with a narrower trigger. The fix belongs in both copies of the plugin helper. |
| 6 | `bob-cli-ye` | Same-note Split restored the original note on ordinary newline-terminated rows. | Blocks a whole gesture for common file shapes. The original survived. |
| 7 | `bob-cli-xe` | `bob periods brief` exited 101 on one non-date italic lead anywhere in a Work Log it scanned. | A single bad row can stop a whole report. The fix is local and easy to verify. |

**Ownership.** The planner should create the epic with a dependency from each phase to the previous one. Start a phase only after its predecessor finishes. Phase workers supply failing-before and passing-after evidence and finish their phase beads. The **epic lander alone** verifies the integrated changes and closes the original task IDs individually. I changed no tasks, plans, product code, deployments, or live vault files.

## How I selected and checked these

I scanned the non-closed inventory with `sase bead list -f json -n 0`, checked active plan titles and compared against `sase bead ready`. Of 499 tasks, 483 were ready, 15 snoozed and one a draft. The 483 included 152 bugs, 212 features, 40 CI failures, 39 flakes, 39 memory tasks and one untyped task. **482 were unblocked**. The difference was `bob-cli-nt`. All seven above were still on the unblocked list on recheck. I used audited bead reads for the candidates and checked the previous epic `bob-cli-x9` for scope decisions.

I weighted silent loss of authored work first, then reach, reproducibility, likely cost to verify and overlap between fixes. These are observed failure modes in synthetic inputs. I have no estimate of their frequency in Bryan's vault. Reporter counts help identify recurring test problems, but they do not measure how much text a single successful command can delete.

I reproduced the ledger cases first with installed Bob `0.9.1+34.g36c7ed8` and again at the checkout revision above. Two timed Cargo builds reached their limits. The second compiler invocation produced the checkout's library, so I linked `src/main.rs` against that library with Rust 1.95 and ran the probes with this local binary. I verified that the affected code in `task_status_hooks/`, `task_cancel/`, `project_cancel/`, `task_complete/retirement.rs` and `periods/brief.rs` matches the installed revision. I exercised committed plugin code through the Node harnesses, including a simulated editor, without running live Obsidian or either full test suite. These results establish the failures. Integrated verification remains with the lander.

## Reproduction and exit criteria by phase

For the ledger probes I used disposable vaults with isolated home, cache, state and locks, the equivalent of `tests/cli/support.rs::write_blocked_tasks_settings`, `BOB_NOW=2026-12-16 10:20:00` and `BOB_DAY_FILE` set to the scratch vault's `2026/20261216.md`. Put each example below `## Pomodoros` in a fresh day file. Run `bob task reconcile -r 0` where indicated. The project case needs a local Git fixture. No remote is needed for the offline writes.

### 1. Preserve surviving paragraphs · bob-cli-xc

Use `- [-] #task Gone ^gone` and `- [ ] #task Future [scheduled:: 2027-01-01] ^future` in `tasks.md`. Try this once with each ID.

```markdown
- [ ] Later
  - [[tasks#^gone]]
    keep this paragraph
- [ ] Spare
```

Reconcile exited zero and left only Spare in both cases. Changing the paragraph to `    - keep this list` retained the session, clean task title and note. Whitespace alone correctly left only Spare. Repeating reconcile did not restore lost text.

In `src/native/task_status_hooks/structure.rs`, `bullet_block_end` already includes the indented paragraph. The canceled-link pass at 402–428 requires a list item. Blocked consumption at 533–610 uses `bullet_has_child` for both reporting and editing. Count **nonblank content that would otherwise be deleted** within the existing span. Exclude rows already deleted or moving away. Keep nested decisions bottom-up and make the action report agree with the bytes. Do not make every unrelated paragraph a ledger child globally.

Verify plain text, nested notes, blank-only content, moved children, fenced content, CRLF and an untouched empty placeholder. A retained parent becomes clean display text with no live link. Test the shared capture caller in `src/native/capture/project_deps.rs:392`. In bob-plugins, `161-pomodoro-cleanup-agreement.js:41–60` still checks for a list item. My Node probe with `keepNotes: true` kept the list and deleted the paragraph. Bring this same predicate into agreement for the existing keep-notes paths and exercise the dependency cleanup vectors.

### 2. Keep duplicate cleanup from erasing prose · bob-cli-xd

Give `tasks.md` a completed `- [x] #task Finished ^done`.

```markdown
- [ ] Current (0900-0930)
  - ~~[[tasks#^done]]~~
- [ ] Later
  - wrote it up in [[tasks#^done]]
```

Two distinct inputs both lost the last two lines on reconcile.

* With the open session shown, `src/native/task_status_hooks/sync.rs:742–764` passes a set of deleted lines to the structural planner. `plan_duplicate_line_removals` in `structure.rs:100–153` has already selected the **entire** later line on any identity collision. The output reported a duplicate line.
* Changing the first header to `- [x] Current (**0900-0930** [t:: 30m])` bypasses open-owner cleanup. The planner's destination check at `structure.rs:304–327` still deletes the sentence. The output reported the emptied session without a duplicate-line report. `src/native/task_complete/retirement.rs:182` calls this planner too.

A live-link control was worse. With Alpha in Current and `- wrote [[tasks#^alpha]] with [[tasks#^beta]]` in Later, the sentence and Beta disappeared. A nested note remained without its parent. A fix only to the later `bullet.dedicated` guard will miss the first path.

**Recommended policy for review.** Keep first-open ownership by resolved path plus block ID. Delete a whole duplicate only for a redundant link-only row with no surviving content. On mixed or parent rows, replace just the conflicting occurrence with readable inert text, preserving its visible label where possible, the rest of the sentence, unrelated links and children. Let surviving links participate in subsequent ownership. For completed fallback retirement, keep the existing move-and-strike behavior for prose if that preserves its full text and does not create a second live link. Check that a second pass leaves it alone. Test aliases, same-ID different files, struck links, unresolved neighbors and real dedicated duplicates.

This revises a deliberate rule in `docs/task-status-hooks.md:141–161,224–229`. Update that rule, the JSON example, the contradictory full-line tests in `task_status_hooks/tests/structure.rs:74,130` and `tests/cli/task_status_hooks/sync.rs:289–304`. Keep `removed_duplicate_lines` truthful for actual deletions. If reporting preserved edits separately, use an additive field and test its consumers. The planner should make the mixed-line choice explicit.

### 3. Keep notes on direct and cascading cancel · bob-cli-xa

The reviewer of `bob-cli-x9` chose `direct_cancel_notes = no`. That epic fixed reconcile and deliberately left direct cancellation alone. **Ask for an explicit yes in this epic's review** to extend preservation to Task Card Cancel, cancel labels and project cascades. If declined, skip that phase, leave the task open and continue in order with the remaining six. Leave deferral and merge semantics alone.

With open `Alpha ^alpha`, `Beta ^beta`, `Gamma ^gamma` tasks in `tasks.md` and `relations.cancel_labels: [duplicate of]` in config, run the following against an open Later entry containing `  - [[tasks#^alpha]]` with child `    - keep this list`.

```sh
bob task relate -o -l "duplicate of" -t tasks:gamma tasks:alpha
```

It reported a successful cancellation and one removed link. Only the Later header remained. In a scratch Git vault with the parent and child shapes from `tests/cli/projects/cancel_reopen.rs`, `bob projects cancel Alpha -o` removed two links and both notes, one list under `Alpha#^d1` and one paragraph under `Kid#^k1`.

* Rust deletes the whole interval in `src/native/task_cancel/prune.rs:156–169`. Provide clean display text keyed by resolved identity from staged source rows to the cancel and cascade paths in `task_cancel/mod.rs:179` and `project_cancel/cascade.rs:193`. Reuse `kept_notes_display_text` and phase 1's surviving-content rule. A cancel-specific option or wrapper protects `task_merge/plan.rs:148` and the removed-slot calculations. Check same-file writes and nested targets canceled together.
* In the navigation plugin's `src/`, inspect `540-plugin-decay-picker-and-cancel.js:905,927`, `550-plugin-cancel-and-counted-property.js:67` and `596-relation-cancel-compose.js:300–321`. Supply both `keepNotes` and `displayText` using the pattern in `216-project-dependency-stage.js:584`. Turning on the flag alone can leave a bare block ID. Keep project planning in Rust.
* Update `docs/task-relations.md` §17 CL4, `docs/projects.md:1410` and `docs/task-status-hooks.md:231` together. Keep struck links and closed sessions protected on immediate cancel. Preserve all non-target content and report the link removed with zero bullets removed when its parent stays. Check that project reopen still restores the right residents and lanes.

The current `dedicated-bullet-with-children` vector specifically expects deletion of a note **and another link**. Regenerate per `tests/fixtures/task_cancel/README.md` after agreeing CL4, add list, paragraph, nested-target and blank controls, and copy the file byte-for-byte to `plugins/bob-navigation-hotkeys/scripts/fixtures/task_cancel/`. I confirmed the two source fixtures match today. Update both harnesses to pass the policy and titles. Rust pins nine prune vectors at `src/native/task_cancel/tests.rs:287`. Isolate existing differences in empty-entry policy with a sibling control.

### 4. Protect list markers · bob-cli-xb

Run the same label command with `  - [[tasks#^alpha]], [[tasks#^beta]]`. Rust wrote `  -, [[tasks#^beta]]`. The plugin planner produced `  - , [[tasks#^beta]]` with either setting of `keepNotes`. With fresh Ready Beta tasks, only the plugin form and the plain `- [[tasks#^beta]]` control promoted Beta to Next on reconcile.

`remove_token_and_normalize_gap` in `task_cancel/prune.rs:305–331` trims into marker whitespace when the suffix starts with punctuation. Protect the entire marker and indentation span. Adapt `structure.rs::link_removal` for the adjacent gap. Keep punctuation and unrelated bytes. Add a shared vector for the exact plugin result, then prove promotion with a CLI test. Cover adjacent removals, tab indentation, tail tokens, CRLF and no final newline. Keep the existing mixed-prose vector green. Verify the merge slot tests on the shared helper as well.

### 5. Protect unfinished fields during Done · bob-cli-yk

The cycler harness returned `- [ ] #task Unclosed` from `taskCloseSet("- [ ] #task Unclosed [cancelled:: oops", "x", "2026-12-16", null)`. This helper runs before the checkbox flip. With `[cancelled:: oops [priority:: high] ^abc` it also swallowed the priority. A complete cancellation date worked.

In `plugins/task-status-cycler/src/022-task-close-fields-twin.js:123–135` the cancellation regex can run through the next field's closing bracket. Remove only complete cancellation fields before appending the new date and prevent matching across a new opening bracket. Preserve malformed text, unrelated fields, the trailing ID and one valid completion. Check repeated application and witnessed minutes. Update the byte-identical navigation `016` copy and the pinned Unclosed case in `task_close_fields/vectors.json:456`. Test through the dispatcher too. Leave `bob-cli-yl`'s separate reversal policy for review.

### 6. Resolve same-note Split anchors · bob-cli-ye

I called `NavigationHotkeysPlugin.prototype.applyTaskSplitSameNote` from `scripts/navigation-hotkeys-harness.cjs` with a pass-through settled write and a restore counter. A new third line ending in `^ping-alice` followed by LF or CRLF returned false and restored once. Without a final newline it returned true, restored zero times and focused zero-based line 2. This narrows the bead's “always” claim.

In navigation `653-plugin-task-split.js:833–841`, use `taskSplitStripEnding` from `256-task-split-plan.js:470` on the staged line before both ID extraction and text comparison. Keep the file's actual line endings. Test a settle that reorders tasks, the three endings, stale and ambiguous anchors, rollback, a cross-note control and a real Ctrl+Shift+T gesture. Verify the new task, source stub, backlink, cursor and undo.

### 7. Ignore non-date italic text safely · bob-cli-xe

```markdown
- [ ] #task Live ^live
  - **WORK LOG**
    - *the—italic lead* then prose
```

`bob periods brief 2026-W29 -f json` panicked at `src/native/periods/brief.rs:2113`. Byte 4 of the italic lead falls inside the em dash. An ASCII hyphen control exited zero. `stamped_entry` calls `dated_entry_text` before checking the date. Validate with `src/native/task_log_stamp.rs::parse_task_log_stamp` before slicing, as the Rotten Log reader already does. Add a regression in `tests/cli/periods.rs` with italic Unicode text that is not a date alongside valid date-only and minute entries. Require valid JSON, the valid entries preserved and no spurious rows. Keep Rotten Log reason extraction green.

## Lander's verification and closure

1. Re-read the seven task beads and review decisions at integration. For each ID, tie a failing baseline case to its fix commit, passing command and resulting bytes or editor state. Run combined cancellation, blocked consumption and completed-duplicate cases in one day file. Compare dry-run predictions to writes, then run reconcile twice. Require stable bytes, correct receipts, preserved time and no duplicate live identities. Keep already-empty placeholders, recorded closed sessions, other days and unrelated notes intact.
2. Run the focused Rust structure, retirement, task cancel, project cancel, merge and periods tests, then `just check` and `just docs-check`. For capture paths record affected lanes and before/after measurements per `decisions:capture-keystrokes-have-latency-budgets`. In bob-plugins follow its AGENTS instructions, rebuild from fragments, run `npm run build:check`, the focused harnesses (`test-navigation-task-cancel-vectors.cjs`, `test-navigation-dependency-link-consumption.cjs`, `test-task-close-fields-twin.cjs`, `test-navigation-task-split-gesture.cjs` under `scripts/`), `npm test` and relevant docs checks. Compare the shared vectors and twin copies. Sync changed plugins via `bob plugins sync` and verify deployed bytes and actual gestures in a scratch Obsidian vault. Retain the normal daily release process under `decisions:bob-cli-releases-ride-a-daily-train` and `decisions:release-bumps-merge-back`. Mark any CLI or JSON contract break with `!`.
3. The lander should use `sase bead close <task-id> --note "<fix SHA, regression, integrated result>"` only for verified fixes. Leave declined, partial or unverified work open and record what is missing. Do not sweep stale tasks or rely on parent closure. Close the epic after its phases are settled and the original IDs are accounted for.

Governing decisions include `decisions:consumption-keeps-notes-and-recorded-time`, `decisions:project-cancel-takes-its-work`, `decisions:projects-block-from-prj-line`, `decisions:task-lanes-are-sticky`, `decisions:today-is-read-from-the-ledger`, `decisions:task-block-anatomy`, `decisions:task-lines-carry-birth-and-close-minutes` and `decisions:task-log-entries-are-stamped-at-write`. The preservation decision supports the direction. Extending it to paragraph continuations, mixed duplicates and direct cancel is a recommendation here.

## Cut line

* **Check early for CI interference.** `bob-cli-zc` has two reported counterexamples in `albums/prose_rules.rs:1235–1291`. The first involves an unchanged edit counted as touched. The second involves a fold losing its anchor. Save and replay both seeds from the bead before changing any assertion. I did not replay them. `bob-cli-xp` records two Ubuntu release timeouts in eight inspected runs with missing logs. It merits a separate instrumented full CI investigation. Neither issue has a demonstrated connection to these seven fixes.
* **Separate recurring tooling work.** `bob-cli-3w` (+36) and `bob-cli-m1` (+13) warrant a plugin performance-test pass under load. `bob-cli-tf` has contrary evidence in commit `48400385c`. This host's Pandoc 3.1.11.1 lists alerts, so it cannot establish that `bob-cli-ul` is fixed on a 3.1.3 host.
* **Next product candidates.** `bob-cli-xz` and `bob-cli-y0` concern Undo after uncommon prior values or YAML shapes. `bob-cli-y1` affects escaped emoji in guarded requests. `bob-cli-y4` produces a retryable refusal during saves. These merit focused follow-up without mixing new envelope or lock behavior into this round.
