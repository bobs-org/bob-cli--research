# Task TODOs in Bob · See what is missing before adding #agent

**Design research for Bryan · bob-cli-13l · cdx · 22 December 2026**

**Build this as a writing aid.** Use `TODO` to flag something Bryan still needs to clarify. Let that uncertainty show through a folded task and every link to it. Interrupt only when a gesture would add `#agent` to work that still carries a marker. Give Bryan a way to inspect it or send it as written.

Imagine opening today's note. You see the count before you follow the link. When you ask Bob to delegate, it shows you the two decisions you left open.

```text
Today
  ○  Prepare the release notes    TODO 2
  ○  Publish the migration guide

Prepare the release notes         TODO 2
  ◇  Confirm the supported versions
       • TODO: Check the oldest macOS version
  ▱  Notes
       • TODO(Sam): Get the screenshot

                    Add #agent with 2 TODOs?

  Prepare the release notes
  Requirement 1    Check the oldest macOS version
  Notes · Sam      Get the screenshot

  The agent may receive this task as written.

  [ Keep editing ]      Review first TODO      Add #agent anyway
```

In the first two views, a warm `TODO 2` carries the same count. Bob keeps its existing state marks. The third view shows what needs attention. Remove the last marker and the extra UI disappears. Keeping the marker can be the right decision when the agent is meant to investigate the question.

**The tradeoff to accept up front** is that Bob can ask before its own writes. Other editors and Git sync can introduce a tag without calling Bob. An intake rule would be a different, stronger product decision.

## What the evidence changes

I sampled the live vault through read-only `bob query`. In the final paired sample **687 open task rows** across 62 paths included 608 with children and 260 without a block ID. I matched all 687 back to list items by path and line. No task titles contained a standalone uppercase `TODO`. The 3,672 descendant list rows had three such matches, each under a different task. Two began with `TODO:`. The third was this very brief's phrase “a TODO”. A substring search would have added six plural hits, including the title of this task.

That is enough to reject a title-only badge, a substring search and a design requiring IDs on every task. It is weak evidence for a new dashboard or an elaborate workflow. **The brief itself is a false-positive test.** Someone writing about TODOs can trigger a warning. I would accept that small cost for compatibility with SASE, teach inline code for literal mentions, and avoid interrupting routine edits.

I used the native Tasks filters `not done` and `status.type is not CANCELLED`. I queried Dataview `file.lists` only for the resulting paths, traversed children up to the next `#task`, deduplicated physical rows, and counted the SASE header pattern in list text. The snapshot changed by one task between passes. These are text candidates, before all Bob masks, with no claim about unlisted continuations, true intent or future frequency. No private task text from the other matches is reproduced.

| Alternative | Why I would pass |
| --- | --- |
| Make every TODO a checkbox requirement | Requirements describe what success means. A missing screenshot or an unknown value often just needs an edit. Promote it to a requirement only when the work warrants one. |
| Recognize only `TODO:` at the start of a bullet | This would avoid the false positive here and match both likely reminders. It also misses a placeholder in a title or paragraph and breaks the habit built in SASE. Revisit this if prose warnings become common. |
| Hard-block delegation | Sometimes resolving the marked question is exactly the agent's job. A count, a preview and an explicit override keep that possible. |

### What SASE actually does

I ran the checked-out SASE detector on small examples and checked its tests, submission code and documentation. These distinctions matter.

| SASE behavior | What Bob should inherit |
| --- | --- |
| An uppercase whole-word `TODO` can have a parenthesized owner and a colon. Only a colon warms the body. A leading exact `- TODO:` can tint a whole Markdown list item. | Keep the four headers and the gold association. Limit body emphasis to one physical line so a parent annotation cannot tint a nested task. |
| A stack-wide `TODO N` appears even for inactive panes. A selected-pane launch checks only the submitted pane. | Count across folded contents. Scope confirmation to the actual additions, never every visible link, every selected task or an entire note. |
| A neutral confirmation focuses **Keep editing**. Approval checks generation, selection and literal pane text again. | Preserve the exact draft and all other staged choices. An approval expires when the content or recipients change. |
| The highlighter returns no spans above 80,000 UTF-8 bytes or 1,200 newlines. The launch check uses that same count. | Do **not** carry the display cutoff into a task write. Rendering may defer work. If a writer cannot verify a newly armed target, keep the draft and offer to retry. |

The unmodified detector returned zero on the supplied plural title, one on the singular sentence, two on `TODO: A TODO(b): B`, and three on `#TODO [[TODO#^id]] ^TODO`. Inline code and an unclosed tilde fence suppressed their contents. Bob needs Markdown context before matching. SASE runs its warning in the **interactive prompt composer**. Bob intake follows a separate path.

I checked SASE `59382eae` in `docs/reference/tui/prompt-input.md:252–284`, `prompt-stacks.md:82`, `src/sase/ace/tui/widgets/_todo_highlight.py:32–126`, `_prompt_input_bar_status.py:30–65`, `_prompt_input_bar_submission_actions.py:188–375` and `tests/ace/tui/widgets/test_prompt_todo_highlight.py:53–155`. The behavior above is observed. The rest of this memo proposes changes to Bob.

## A marker people can predict

**Count every occurrence, even on the same line.** Scan eligible raw prose left to right, case-sensitive, against the original character boundaries. SASE's header expression is `(?<!\w)TODO(?!\w)(?:\([^()\n]+\))?:?`. Implement the neighbor checks explicitly in Rust and JS. Python's Unicode alphanumeric plus underscore differs from JS ASCII `\w` and Rust regex `\w`. Use letter and number categories plus underscore on adjacent code points and fixture-test the difference. Owners are literal text, with no people lookup, new assignee or directive. A malformed suffix still leaves a bare marker. Confine a header to one eligible prose run.

| Written text | Count | Explanation |
| --- | ---: | --- |
| `TODO`, `TODO:`, `TODO(Sam)`, `TODO(Sam):` | 1 each | Gold header, optional owner, optional body |
| `Ship TODO: date TODO(Lee): icon` | 2 | First body ends before the second header |
| `todo TODOs TODOS TODO2 preTODO TODO_key éTODO` | 0 | Case and identifier boundaries |
| `A "TODO" remains`, `TODO()`, `TODO-later` | 1 each | Quotes are prose. In the last two only `TODO` is marked |
| `` `TODO: example` ``, `%% TODO %%`, `~~TODO: old~~` | 0 | Code, comment or explicitly retired prose |
| `#TODO`, `^TODO` at line end, `[type:: TODO]`, `[[TODO#^a\|TODO]]` | 0 | Tags, anchors, fields and link tokens stay literal |

Teach **write `TODO:`, resolve by replacing or deleting the marker, quote a literal with backticks**. No stored counter, tag, new task kind, due date, auto-checkbox, generated warning row or migration. Bob already uses `TODO` as a Tasks status type for Ready (`docs/reference/vault-format.md:58`). A pending requirement and an open checkbox each contribute zero by themselves. Never change lane, dependency, freshness, review order, close eligibility, task text sent to the agent or any task identity.

### Ownership and deliberate adjustments to “any task”

Start with the nearest real task in Bob's physical Markdown index. Use the task's semantic title and its own prose. Apply masks against source spans, never join cleaned strings and then guess source offsets.

- **Include** the title, pending requirements at any depth, their notes, loose and drawer notes, unchecked checklist prose and authored continuations. Include actual note bullets on event tasks. A nested `#task` starts its own count. Resume the parent's count at the next owned sibling. A task link never imports the target's count into its host. This also terminates cycles.
- **Exclude** drawer names (a drawer named `TODO` can group several reminders), managed lines and logs with their subtrees, wires, warning/refusal rows, stamps, agent links, metadata and attachments. Exclude dropped or carried requirement branches, checked checklist items and legacy-met requirement heads. Keep independently pending descendant requirements under a legacy tick. Recompute after drop, restore, split, merge and moves. A carried stub must not count the same prose twice.
- **Literal zones** include all ordinary fences, inline code, comments across lines, struck text, URLs, complete wiki/Markdown links including aliases, embeds and the direct `sase` recipe. Respect actual opener length, closing rules and indentation. A recipe is opaque to Bob and separately highlighted by Bob SASE. A recipe-only placeholder therefore gets **no task warning**. Adding a recipe check later belongs to its owning highlighter. Column-zero project `## Notes` entries lie outside the physically owned `^prj` block and are also outside this scope.
- **Closed tasks** retain a muted historical count for authored markers still present, with no alert on close. Use the retained source marks to compute this number, ignoring automatic met/moot due solely to closure. Reopening restores emphasis. Never imply that a closed task has become actionable.

These choices narrow SASE's raw text matching for vault syntax and resolve ambiguity in the brief. The count means **markers in retained task prose**. Counting unfinished children would duplicate the existing task model. Relevant contracts are `decisions:task-block-anatomy`, `decisions:task-reqs-are-met-with-their-task`, `decisions:task-owned-sase-blocks`, `docs/task-anatomy.md:23–96`, `src/native/task_reqs.rs:96–168` and `src/native/agents/requests/rows.rs:153–288`. The ordered request rows are a useful ownership precedent but include code and subtask stubs and omit source offsets. Counting the flattened request would be wrong.

## Make the count easy to see and easy to ignore

**One mark for the word, one count per representation.** Keep Bob's checkbox, ring, requirement diamond, drawer tray, note dot, link color and violet agent capsule. Never replace a task's icon or wash the whole row. Inside prose, put a slim gold underlay with a small radius and semibold ink behind the header only. For colon forms, gently warm the following prose to the next marker, excluded span or line end. Leave links, code, selection, find matches and caret visibility intact. Use an underline at the caret if the fill obscures the selection.

| Place | Appearance and behavior |
| --- | --- |
| Task row, folded or expanded | A compact `TODO 2` after the title, before the trailing metadata. When the caret enters the line, reveal ordinary source. The Task Card header also reports the total and can list locations. |
| A link in prose, a daily Pomodoro row, a rendered query result | Keep the existing leading marks. Put `TODO 2` in the trailing group for that target, outside the anchor and any strike wrapper. Preserve the robot's first position and click area. A struck ledger link still reports current target facts. |
| Dependency or relation chips | Put the count inside the existing target chip, outside its truncating title. The managed-row renderer owns the chip. Do not also run the prose decorator through its children. |
| Popover, table, callout or transclusion | Decorate eligible links inside rendered content using its source path. An embed of the task shows its own row once. No extra count on the embed wrapper, bank flag glyph, code or unresolvable block. |
| No markers | No badge, reserved gap or placeholder. While loading, defer the badge and refresh. Unknown cannot authorize a write. |

Use `TODO 1` even for one marker. A naked numeral could be a priority or a link count. Use tabular digits, approximately `0.82em` semibold type, normal letter spacing, `0.35em` inline padding and a modest `0.3em` radius. Keep the badge intact, at baseline, without extra line height. Let the title truncate first on cards. At very narrow widths let the whole badge move to the next line. No pulse or animated width. No copied badge text, added tab stop, tooltip-only detail or change to link navigation. Expose “2 TODO markers on Prepare the release notes” through accessible description. Read only the count on links to avoid leaking note excerpts through unrelated pages. Give **Review first TODO** the actual navigation behavior, including unfolding the right source row.

Use theme variables with tested fallback pairs. My sRGB contrast calculations gave **8.07∶1** for `#693F00` on `#FFF1C7` in light mode, **8.90∶1** for `#FFDC82` on `#453519` in dark mode and **12.85∶1** for SASE navy `#00005F` on `#FFD700`. Reserve that brighter gold for the focused occurrence. Recheck computed colors after hover, strike and muted-state rules. In forced colors use system ink and an outline. The words and numeral carry the meaning in grayscale. See [WCAG on color](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html) and [normal text contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html).

### Give the renderer the right facts

The key engineering risk is a convincing, incorrect count of zero. The current link resolver can prove a target using just a checkbox, a tag and a block ID. Even a cached first line misses **all three** candidates in the sample.

1. Add a pure Rust `task_todos` reader over `note_tasks::scan`, `task_reqs::forest_for_note` and `task_anatomy::anatomy_for_note`. Build per-note role, parent and excluded-branch maps once. Traverse physical lines once, carrying ownership and literal state. Return a per-owner total and ordered hits with row kind, one-based line, and zero-based half-open UTF-8 header and optional body spans **relative to that raw line**. Never trim or normalize first. An absence-of-`TODO` fast path is safe on the entire source. Searching just changed text misses unmasking and reparenting.
2. Publish fixtures beside `tests/fixtures/task_anatomy/vectors.json`. Give both Obsidian plugins one shared JS implementation tested against them, following the existing twins. Keep Tags usable offline without a spawn or a dependency on the ledger plugin being active. With CodeMirror, map to UTF-16 offsets using the original line. Use [Obsidian mark decorations for text and widgets for counts](https://docs.obsidian.md/Plugins/Editor/Decorations). In Reading view use section source and mapped text nodes. Skip a dubious mapping, preserve native text and anchors, and make repaint and teardown idempotent.
3. Reuse `taskLinkMarkResolve` for normalized path and unique block ID. Live editor text wins, including open targets in other panes. For a cold saved target, enqueue one background load per visible target **note**, coalescing waiters. Compute all its counts in one pass. Key by path, revision and parser settings, with an owner-line index for ID-less rows and a unique-ID map for links. Cache zeros only after a complete scan. Keep a bounded cache, drop late results, and invalidate on child-only edits, save, rename, deletion, index changes and editor close. Repaint all subscribed Live Preview and Reading locations. Never read disk during paint or spawn per link.
4. Use the agent mark's **link coverage** including dedicated ledger rows, independently of whether an agent exists. The normal ring skips those rows. Use the badge's own display setting independently of safety. Preserve robot, unblocked, frees, keep-moving and off-clock ordering. Define one tested trailing placement helper for both views. For contiguous links, put the first target's entire suffix before the second ring. Test for duplicate widgets after query rows remount.

See Bob CLI `453140b9`, `docs/task-link-marks.md:54–141,244–298`. At bob-plugins `838d92cc` see `docs/agent-chips.md:133–155,207–214` and `plugins/bob-ledger-tools/src/` fragments `264-plugin-task-anatomy-model.js:413–480`, `284a-plugin-task-link-marks-resolve.js:275–326`, `284b`, `285a` and `271d`. The source cache in `279-plugin-task-theme-api.js:709–800` already demonstrates a bounded cache, live text preference and in-flight read coalescing. Extend that pattern with generation checks.

## Give the warning a precise trigger

**Evaluate the intended final task for each newly armed owner immediately before any write.** Use Bob's live tag recognition, including its case and punctuation rules, after directive expansion. Do not search for the six characters `#agent`. Use the writer's target mapping, before and final, across the whole operation.

```text
newly_armed = final has live #agent AND
              (new task OR previously untagged OR closed tagged task reopened)

warn = newly_armed AND final owned marker count > 0
```

A promotion that turns a tagged bullet into a task qualifies. A copied task with the tag is a new owner. A move of an already armed task, repeated tag addition, tag removal, recipe-only edit, claim, redo feedback or adding a TODO to an already armed task does not qualify. In that last case show a quiet **Already tagged #agent** next to the marker on the source task. Do not strip the tag. Warn even on a Blocked task when a valid operation adds the tag. A changed lane alone does not add it. Existing refusals, including retired tags, unsupported destinations and `agent_request_refused` for a signed writer, take precedence. A confirmation can never bypass them.

**Stage edits freely and ask once per gesture.** On commit, show the warning only for affected targets. Combine existing multi-tag confirmation and recipe changes into that same review. Example for a batch of five with one skipped and one already armed, “Add #agent to 3 tasks? 2 of them contain 4 TODOs.” List affected titles, per-task counts, first two short plain-text excerpts and locations, then an expandable remainder. Show other staged changes and skips. Avoid rendering Markdown or executing links or directives in excerpts.

- **Keep editing** is focused. Enter there cancels the write. Esc and Bob's back equivalents return to the same draft and selection. A held key cannot approve. A cancelled gesture creates no field, undo step, history entry, inbox route or review movement.
- **Review first TODO** cancels the write and selects the first source marker. When the source belongs to another note, name it before opening. In capture, focus a mapped draft range if available. For an existing note offer to open that note while preserving the draft. Never pretend a generated preview position is a draft offset.
- **Add #agent anyway** must be intentionally focused and activated or clicked. Repeat the original operation with exactly the reviewed input. Restore focus after dismissal, contain Tab in the dialog, and use a named heading with a real list of targets. Follow [WAI's modal dialog guidance](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/). Preserve `decisions:q-and-ctrl-bracket-mirror-esc` in Bob panels. Never add “always allow”.

An unchanged count does not imply an unchanged decision. Bind confirmation to the selected targets **and their contents**, including child text, recipe, machine and relevant options. Reject approval if even one marker was replaced by another. A prior clean preview also needs a fresh pre-write check.

## Where the checks belong

### Obsidian

**Task Card Tags** opens with `g`. A staged toggle, a click, a shortcut and Enter on an unstaged highlighted row converge on `applyTaskCardTagsStagePlan`. Today two or more additions set `confirmArmed` and a second Enter accepts a key made from path, line and before/after **head lines**. A note child can change invisibly. Resolve actionable edits against complete current documents, group by path, compose the final per-note text, and evaluate all targets **before** `runInboxRoutedCommit` and the first write. Use a full revision per source plus the edit plan and picker generation. If there are no TODOs, preserve the existing behavior. If there are, replace that extra Enter with the single explicit choice. Honor the in-flight latch, skip semantics, undo grouping and landed `#hide` review behavior.

Recheck in the editor transaction or inside the synchronous `vault.process` callback. Never wait for a dialog inside the callback. [Obsidian's Vault API](https://docs.obsidian.md/Plugins/Vault) recommends comparing the current data with the snapshot after an asynchronous step. Preflight the whole batch, then honor the current one-write-per-note boundary. If a race happens between writes, stop on stale data and report exactly which notes succeeded. There is no cross-note rollback today. Never auto-apply the rest.

**Delegate** should use `commitTaskCardDelegateSelection` to evaluate the proposed `plan.updated` after preset validation. Keep the destination/visibility preview and show any recipe diff in the same decision. Reuse its generation and exact-document check at apply. The offline `e` edit and removing `#agent` stay free. Delegate is optional and single-target. A guard there alone misses ordinary Tags users.

See bob-plugins `docs/task-card.md:253–343`, `plugins/bob-navigation-hotkeys/src/318-task-card-tags-stage-model.js:107`, `354-picker-task-card-tags-stage.js:432–497`, `353-picker-task-card-tags-commit.js:270–445` and `355-picker-task-card-delegate-stage.js:446–520`. See `decisions:task-card-tags-toggle-catalog`.

### Bob writers and Mac Capture

**Apply the same rule to every writer.** Check new tasks, raw edge tags accepted by capture, `%o:agent` with any supported casing, an existing `@route+id`, same-write `%sase:` changes, and expanded bulk/template input. A later item can add or remove the only TODO. Check the final staged Markdown after all items, including clipboard expansion. For edits reuse `TaskBlockTracker` and move provenance. Also track births explicitly. Ordinary new task rows are not guaranteed to appear in `task_blocks`. For a new ID-less item, use its draft item, physical row and destination. For existing ID-less targets require unambiguous occurrence and the input revision. Never mint an ID for this feature.

At `capture_finish`, keep the signed-agent refusal first, then check the proposed write set before `commit_capture_batch` creates clips or jobs. Reuse the normal stale-write guards afterward. Do not rely on aggregate family-tag deltas. Removing one request and adding one elsewhere can give a zero net change. Preserve the existing signed-agent rule separately. The same policy should handle tagged task restoration, promotion, copied recurring occurrences and imports where the writer can create an armed task. Inventory `task_status_hooks_write/apply.rs`, `task_move/restore.rs`, `task_recur/spawn.rs`, `gkeep/pull.rs` and equivalent plugin writers. For an unattended addition with TODOs and no way to ask, hold the affected operation with an actionable reason before writing. A human must be able to remove the marker or retry with a reviewed key on the originating command. Do not silently strip the tag or let an unattended override become the default. Unrelated maintenance stays untouched.

**Keep dry-run usable.** Add an optional `agent_todo_review` object to the aggregate preview. A missing answer on live submission returns exit 2 before any capture write, with the existing flat error envelope. Illustrative values follow.

```json
{
  "ok": false,
  "code": "agent_todo_confirmation_required",
  "error": "2 TODOs remain on 1 task. Nothing was written.",
  "agent_todo_review": {
    "version": 1,
    "key": "<opaque plan key>",
    "adding": 1,
    "targets": [
      {
        "item": 0,
        "path": "work.md",
        "line": 42,
        "title": "Prepare the release notes",
        "count": 2,
        "first": { "line": 44, "text": "TODO: Check the oldest macOS version" }
      }
    ]
  }
}
```

Use a proposed `-A/--ack-agent-todos KEY` **before** capture text, with a human-readable retry hint. Neither stdin nor JSON should prompt. Re-plan and compare a versioned key over the actual draft, target identities, original revisions, exact authored content, recipe and routing, selected choices and clipboard identity. Exclude only writer-generated nondeterminism such as the current stamp, using typed provenance. Pin the existing priority seed. Test across a minute boundary. Reject stale or unexpected keys even when the new count is zero. The key guards against stale approvals. It grants no permissions and leaves no durable “reviewed” flag. A user choosing to send still writes exactly the normal data.

Advertise a versioned capability on every supported preview so a clean result differs from an unsupported client. Keep per-row `todo_spans` and per-owner `todo_count` separate from the approval object, patterned on `req` in `capture/block_diff.rs` and `capture_pomodoros_agenda.rs`. Absence of review on a capable clean preview means no prompt. A live recheck is mandatory even if Return beat preview. Register any new option in `capture/cli.rs` **and** `capture_flag_guard.rs`, help, completions and compatibility tests. The change to formerly successful live submissions warrants Bob's `!` contract marker. No new capture sigil or subcommand is needed.

**On Mac,** decode optional fields, present the same review after existing route and other choices, and keep the draft, selection and choices if dismissed. Display only Bob-supplied spans on the correct version of the displayed string. Send the key with one aggregate submission to the same capable executable. If the live refusal arrives first, surface it and require explicit approval before retry. Never retry without the key after an option error. On an old executable show a clear upgrade requirement for known arming actions and keep unrelated capture working. Older clients against new Bob get a safe refusal. Older Bob itself cannot guarantee the check.

See Bob CLI `src/native/capture/mod.rs:480–608`, `capture/commit.rs:57–91`, `capture/plan.rs:8567–8600`, `capture/task_blocks.rs:1–104`, `capture/output.rs:8885–8974` and `agent_tags.rs:325–365`. Mac `e1c70167`, `Sources/BobMacCapture/CapturePanelModel.swift:8174–8314` and `Sources/CaptureCore/BobProcessClient.swift:2411–2465`. This follows `decisions:capture-tags-existing-tasks`, `decisions:capture-edits-sase-blocks` and `decisions:mac-capture-is-a-thin-client`.

### The limit on “before”

**I would promise pre-write confirmation for Bob-controlled additions.** Direct typing, paste, Git sync, other plugins and an external editor can all put a live tag on disk. A vault watcher discovers it too late. In the editor, give an early quiet hint while typing a possible request tag on a marked task. Give explicit tag completions the same confirmation when Bob owns the edit. For already tagged tasks show the source warning immediately. Avoid cancelling and replaying arbitrary edits. At the final `t` of `#agent` the user may still be typing `#agents`. CodeMirror filters are synchronous, can be bypassed with `filter: false`, and replay risks losing composition, paste, selection or undo state (CodeMirror state `9c801279`, `src/extension.ts:22–24` and `src/transaction.ts:343–389`).

**This is the main requirements adjustment.** Direct edits can still dispatch. If Bryan instead needs “no unattended handoff with TODOs from any source”, the decisive control must live at intake, before reservation or disclosure. That requires a separate decision on durable, owner-visible acknowledgment bound to the reviewed intent, expiry after edits and cross-machine sync. A local retry key alone cannot prove that a remote tag was approved. Do not introduce that state for a warning-only feature.

Bob's bridge sees settled tags from any source. The optional launch gate occurs after claim and can be absent in approved mode. No prompt-composer check runs there. Keep task qualification, owner selection, digest rules, claims and recipe validation unchanged. See `decisions:machine-owns-agent-request`, `docs/agents.md:493–582` and sase-bob `0b300264`, `docs/dispatch.md:331–366,557–580` and `src/bob_sase/scan.py:278–356`.

## How to decide it is ready

| Test | Required outcome |
| --- | --- |
| Shared Rust and JS vectors, including Unicode before the marker, emoji, CRLF, unclosed fences and comments, nested tasks, logs, dropped ancestors and two markers on one line | Identical owners, counts and mapped header ranges. A marker past the SASE display cutoff still warns. |
| Fold a child-only marker, link twice, use an alias and a same-note link, open another pane, delete the last marker without saving | Task and links follow the live owner. No stale zero, extra badge, copied text or changed link behavior. A duplicate ID stays neutral. |
| Tags single, mixed batch, highlighted Enter, Delegate recipe swap, blocked task, already armed task, signed agent | One decision for real additions. Existing hard refusals still win. Cancel is byte-identical. Approval writes once. |
| Change a child without touching its title or changing its count while the dialog is open. Swap an add and remove across two tasks | Stale approval cannot pass. New target is checked despite zero net tag change. |
| New ID-less capture, existing target, later bulk item, clipboard drift, fast Return, old/new app combinations, stale reply, repeated keypress | No unreviewed write, partial capture, side job or stripped guard. Successful result matches normal approved bytes. |
| Light, dark, forced colors, keyboard only, screen reader, long title, narrow screen, adjacent links and all competing trailing marks | Count stays legible at 1, 12 and 100. Focus and selection survive cancellation. No overlap, double speech or extra row height. |

Start with shared fixtures and policy. Land the display and both Obsidian write paths together, then the capture guard and Mac presentation in coordinated releases. For rollback, disable visual decoration independently and retain CLI enforcement while clients update. Keep the writer inventory and any uncovered cases visible until tested. Compare the existing 1,000-line, 2,000-link viewport benchmark before and after, aiming to retain the roughly 25 ms bound. Measure Mac settled preview against the 150 ms p95 budget and block a regression above 20% under `decisions:capture-keystrokes-have-latency-budgets`. No per-keystroke vault scan, extra process or per-link file read. These are acceptance targets. I did not deploy plugins, run a Mac build or test a new UI.

## Recommended solution

**Ship SASE-style prose markers, a small gold `TODO N` on the owner and its links, and one confirmation focused on Keep editing before Bob adds `#agent`.** Spend the implementation effort on correct ownership, fresh child text and one coherent choice across every writer. Keep Markdown portable and the warning reversible. Defer a new task lifecycle, global queue, special recipe parsing and cross-machine launch enforcement unless experience shows a concrete need.
