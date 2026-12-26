# Arm an agent and put the task in today’s daily note

Independent design research for Bryan · bob-cli-183 · 26 December 2026 · cdx

**Build it. Make the everyday case one keystroke.** When I ask Bob to hand off a task, I want to see where it will live and where it will appear today. If both are clear, Return should do the work. If something is missing, let me fill in just that part. The task, its block ID, and the daily link should agree the instant Bob reports success.

The larger design risk is **adding a second commitment**. A link under an open Pomodoro changes the plan. A link under a completed session already records work. If I spent ten minutes preparing a task, closed my session, and then asked for an agent, my daily file already tells that story.

| Decision | Default | When to choose otherwise |
|---|---|---|
| Which day? | The day Bryan requests help | Use launch day for an execution audit. |
| What counts? | An existing live link or a completed timed session | Require a fresh open slot only if the goal is a new commitment every time. |
| Where does a missing link go? | A matching untimed Pomodoro | Explicit placement wins, including a running session. |
| What if Bob cannot safely link it? | Leave the draft intact and explain the conflict | Keep the recipe alone if the user chooses to defer. |

## Does it solve a real problem?

I measured the gap using read-only native `bob query` results. For December 20–26 inclusive, I found **76 distinct task and pickup-date pairs** in the sample. All seven daily files were present. Matching the task’s current note and block ID against that day’s list rows gave the following breakdown.

| At the time of the snapshot | Pairs | What that tells us |
|---|---:|---|
| Under an open Pomodoro | 18 | Keep the existing placement and any child notes. |
| Under a closed or cancelled Pomodoro | 46 | Check for recorded work separately from live membership. 45 matches had a 🍅 marker, 12 were struck, and 11 had both. |
| No matching daily list link | 12 | A real gap worth addressing. Three of these fell on the 26th. |
| **Total** | **76** | **16% had no match.** All 64 matches were singles. |

**Method and limits.** I selected root-level Markdown notes, flattened `file.tasks`, kept `#task` rows with `blockId` and an `[[agents/` link in the title, then their direct Work Log children and entries containing “picked up”. I joined by the date in the entry, root file stem and ID against `file.lists` in `2026/YYYYMMDD.md`, accepting an optional `.md` and alias, case-insensitively. I checked the matches for Pomodoros section, direct checkbox parent and link-only text after removing markers. I verified the parent by the child line in its children array. Counts are aggregate. Dataview strips some markup. This is a proxy, with fewer identity checks than the proposed production rule.

The snapshot cannot tell us whether a link existed **when the tag was added**. Some may have been added later, retired, deliberately removed, or missed after moves. Pickup can follow a request across midnight or come from a manual bind. This sample excludes archived and nested files, and today is incomplete. The 12 gaps cannot be attributed to one client or treated as 12 guaranteed saves.

A second count of root-level `#task` rows in open checkbox states found 676, including 51 `^prj` rows. **261 of 262 rows missing IDs were Blocked**. Of the remaining 88 Ready, Next or In Progress rows, one lacked an ID. The five familiar inbox filenames had no open rows at this snapshot. That says little about new captures or how often inboxes empty. It does suggest a useful ordering for existing tasks. Explain a known blocker before asking for an ID the user cannot use.

## Which action owns it?

| Action | What actually happens | Design consequence |
|---|---|---|
| Add a live `#agent` | Bob records a request. A recipe alone is inert. A task can be held or refused. | Use the requesting person’s Bob day. Acknowledge “Requested”, never “Launched” here. |
| Observe, anchor, reserve, claim | The owning machine settles the request. Even a refused task may be anchored. A claim consumes the tag, links an agent note, raises Ready/Next to In Progress and writes pickup history. Server writes may be queued. | Claim is too late for a route prompt. Its agent-note link and Work Log entry serve different purposes from the daily Task Link. |
| Admit a launch, retry, harvest, redo | SASE can delay or decline a launch. One request can produce several runs. | None should add a daily link again. Do not require a SASE process or network round trip for ordinary capture. |

Evidence from the five checkouts, with paths relative to each repository

- **bob-cli `d345828de`** — `src/native/agents/requests.rs`, `src/native/agents/anchor.rs` and `src/native/agents/bind.rs::link_agent`, `docs/agents.md` sections Requests, Anchor, Bind and Claim mode, `src/native/note_queue/dispatch.rs`.
- **sase-bob `eafaa87`** — `src/bob_sase/intake.py` steps 1–5 and `_anchor`, `draft.py::_claim/_bind`, `bob_client.py::claim`, `scan.py` lines 314–434, `commands.py::run_preview` and `docs/dispatch.md`. Eligibility includes checks on project routing, exposure, mode and task kind. Location can change the project, inherited instructions and visibility.
- **sase `bfc3ac45f4`** — `src/sase/bead/approved_launch.py` separates grant, reservation and admission checks. `src/sase/agent/bead_binding.py::bind_turn_bead` binds run metadata to a bead. Neither has the user’s edited note, prompt choices or daily ledger snapshot.
- **bob-mac-capture `f2ee9c51`** and **bob-plugins `b7a3d8d1`** — the UI paths below. I inspected the plugin repo’s fetched `origin/master` because the local branch was older and lacked the current Delegate implementation.

### Requirements I would change or clarify

1. **Use the first deliberate addition**, including a new task with a live tag, `%o:agent`, its accelerator and valid typed variants, existing-task edits, and Obsidian Task Card **Tags** and **Delegate**. The same rule belongs in CLI capture so an older panel or a script cannot bypass it. Use Bob’s parsed task semantics. Ignore recipe text, child prose, code, links, retired tags and near misses. Repeating the tag, changing only the recipe, moving an already armed task, or removing the tag leaves the daily plan alone. Deliberate re-tagging after consumption is a new request and still deduplicates by day.
2. **Distinguish a record from a plan.** A dedicated live link or a dedicated link under a completed timed session today satisfies “logged today”. In the latter case say “Already recorded today” and leave the lane alone. A cancelled entry, a struck link under an open entry, and incidental mentions do not qualify. If Bryan wants an actionable slot after a recorded session, the existing explicit link gesture still does that. This choice avoids silently re-queuing work. It does mean some successful requests will have a daily record without a TODAY badge.
3. **Give a new task its final home at birth.** An unrouted draft normally goes to `mac_inbox.md`. Ask for its home and create it there directly. Move an existing inbox block, with its subtree and incoming references, in the submission. In both cases there must be no armed inbox copy on disk.
4. **Treat an unavailable live link as a visible conflict.** Preserve prerequisites, future holds and snoozes. For a new request that cannot be safely filed or linked, keep the draft and offer a deliberate edit to remove the request and keep the recipe. This tightens the current ability to pre-arm a Blocked task. I would make this trade for interactive requests and explicitly call it out in release notes.
5. **Limit automatic writes to explicit requests through Bob.** Raw Markdown edits, imports, Keep’s separate `##` pipeline, sync replay, recurring spawns, restores, and conversions that inherit a historical tag are outside the initial guarantee. This narrows “when we add” to explicit arming. Do not silently change these workflows, make today depend on which machine first noticed a tag, or sweep old tags. For manual or missed requests, offer **Add to daily note** on an eligible task using the same safe link operation without re-arming. If universal launch accounting is the real priority, see the alternative below.

## What Bryan should see

For `@work+preview %o:agent` on an eligible, unlinked task, the existing preview gains one quiet line under the task title. Use the familiar violet robot, machine color, indigo ID and the destination’s existing type swatch. Keep the daily note itself ordinary Markdown. The mockups assume the configured machine is apollo and the task type is BUGS.

```text
Fix the preview
  agent @apollo    work  ^preview
  Today   + BUGS   ·   Ready → Next                       ↵ Request agent
```

For `Fix the preview %o:agent` with both inputs missing, show `Choose a home and block ID` in the same place. Never interrupt typing or the machine menu. On submit, reuse the panel in place.

```text
Request agent                                      Home and block ID
Fix the preview

File in         Search areas and projects…
                › work       Project  ·  dev
                  home       Area     ·  root

Block ID        ^fix-preview                     Tab  Next suggestion
Today           + BUGS   ·   New placeholder

Esc  Back                                   ↵ File and request agent
```

- Use one compact form. Only the missing fields are editable. Route first, because it determines ID collisions, task type, clock and project. Show the current inbox and final path for moves. For a nested request show **Move parent and 2 subtasks** with both titles before accepting. Resolve multiple children of one root with one home choice, retaining each child’s own ID. For ambiguous names show the parent and path. A previous destination is a suggestion, never consent.
- Return in the destination list chooses, then advances to the ID if needed. Preselect the first Bob suggestion. Allow typing, Tab cycling and inline collision feedback. An existing ID is read-only unless the move would rename it. Show `^preview → ^preview-2` before acceptance. Don’t treat a background mint as consent. An already authored valid ID needs no extra prompt. Suppress **Keep in inbox** and its shortcuts for required rows only.
- For a batch, Return advances to the next unresolved task. The last primary action submits the whole reviewed draft. A changed destination or collision refreshes the consequence before confirmation. Preserve all other selections. Esc backs out with the draft, selection and focus intact. Honor the existing q and Ctrl+[ behavior outside text controls. Latch the initiating key so a held Return cannot accept a suggestion, approve a TODO or double-submit.
- Use short, distinct outcomes in the same slot. `Today · Already linked in BUGS`, `Recorded today · BUGS 09:20–09:45`, `Later today · 15:30`, or `Blocked by a prerequisite · Review dependency`. Announce changes to assistive technology and keep text labels at small widths. Reserve amber for a decision or refusal. Keep the agenda visible while refreshing. A stale preview cannot authorize a write.
- Preserve the existing mail and final TODO confirmations, including their safe defaults. A combined Delegate preset and TODO review should still ask once. The receipt for success could read **Agent requested · Filed in work · Added to BUGS**. Batch receipts count added, already linked and recorded separately. Show the ordinary TODAY budget change when appropriate. Never add a second permanent badge. The existing status chip takes over after claim.

These choices follow [Apple’s guidance on alerts](https://developer.apple.com/design/human-interface-guidelines/alerts) about keeping routine information in context. A task’s `^id` belongs at the end of the specific list item and accepts ASCII letters, digits and dashes, matching [Obsidian’s block link syntax](https://obsidian.md/help/links) and `src/native/capture_block_ids.rs`.

### Surface checklist

| Surface | Concrete work |
|---|---|
| TAGS menu and completion | Teach “Request an agent · adds a daily link if needed” in `capture_complete/task_tags.rs` and the tag description consumed by clients. Preserve the accelerator, overtype, signed-agent disabled reason and machine continuation. No destination scans here. |
| Mac Capture | Extend `CapturePanelModel.swift` submit context, `CaptureModels.swift`, `BobProcessClient.swift` and the error decoder. Reuse `CaptureInboxRoutePresentation.swift`, the File under picker, `BlockIDField.swift`, existing preview rows, `CaptureAgentTodoCardView.swift` and notification builder. Carry open-notes and copy-text actions through the choice. Refresh agenda and links from final results. |
| Obsidian | Handle both `bob-navigation-hotkeys/src/353-picker-task-card-tags-commit.js` (also counted, mixed and Task Link batches) and `355-picker-task-card-delegate-stage.js` (optional Do/Plan/Research). Reuse `402-picker-mint-confirm.js`. Update consequence, footer, notice and help. Keep `bob-ledger-tools` request capsule, Today marks, agent-link marks, dashboard, walks and review counts derived. Expose the manual repair only from current resolved facts. A tooltip must never imply that every typed tag has already been filed. |
| CLI and help | Preserve the item kind and add the outcome to human dry run, success, JSON, failures and rerun text. Update `docs/capture.md` Tags, recipes, inbox routing and examples, `docs/agents.md`, `docs/task-todos.md`, `docs/plan.md`, syntax/JSON references and the affected guides. Also update Mac `docs/{capture-panel,capture-previews,task-pickers,keyboard,sase-recipes,protocol}.md` and the plugin’s `docs/task-card.md` at source. Regenerate CLI docs if flags change. |

## The implementation I would trust

### 1. Collect deliberate requests without scanning the whole vault

In bob-cli, share a small Rust planner for new requests. Keep it separate from the existing command to link a task. Feed it task handles from capture and typed Task Card edits. Index by original identity and follow moves through to the final row. Prove the task **gained** a live tag with `task_todos.rs::is_armed/newly_arms` and `agent_tags::line_tags` plus the writer’s intent.

The TODO rule also includes reopen and carry, which is broader than explicit tag addition. Use `capture/agent_todos.rs::TaskLineage` and `task_todos/confirm.rs::newly_armed_tasks` as the starting point. Extract the identity comparison before the TODO-specific fast exit. Otherwise tasks without TODOs will quietly miss the feature.

Resolve ordinary parsing, tag conflicts, invalid targets and signed-agent refusals before prompts. Preserve the final signed-agent check on all staged bytes. Handle multi-target `@route+id`, tags plus notes and SASE edits, templates, list rows, project child tasks, aliases, `@@` defaults, forced destinations and tasks given IDs by other directives. For combined edits keep `sub_bullet` and `task_edit`. A draft ending closed or with contradictory link/drop instructions needs an explicit resolution, never an automatic resurrection. If it ends untagged there is no new request.

### 2. Ask for missing inputs before publication

Existing routing misses precisely the cases here. `capture/inbox_route.rs::detect_inbox_routes` compares original and current checkbox symbols. New tasks and tag-only edits of Next or WIP can slip through. `capture/mod.rs::capture_finish` currently requires answers only under a caller guard. `keep` and `KEY=` are real answers.

- For **new** tasks, identify missing home and ID after target resolution and before ID reservations and dependency binding. Return one need per expanded row keyed by its draft origin, including the concrete title. Resolve the chosen fields into the parsed item for the next planning pass. Leave unrelated items and default routes untouched. The `ref_parent_required` batch refusal in `capture/plan.rs` and `capture/output.rs` is a useful precedent. Use `capture_targets.rs` with `is_inbox` and the actual task-route domain. No blind string append after a recipe tail or inside a template.
- For **existing** tasks, merge required root moves into the existing route report, deduplicated by original root, even without a status delta. Reuse `-i/--inbox-route KEY=NOTE`, opaque keys and `apply_inbox_routes`. Reject missing or keep answers for these roots on every real run, including CLI with no guard. Keep ordinary candidates optional. Never let batch-wide keep or an offer verdict discard the stricter flag on a surviving request. Bind answers to the reviewed subject and draft. A stale ordinal or reused ID must never select a sibling. Recheck after a successor choice, a move, a destination change or cancellation.
- Use `task_complete/successors.rs::is_inbox_note` on staged frontmatter. This means `inbox.md` and **direct area children** whose parent resolves there. A project under that area and an untyped child are counterexamples. A basename suffix test breaks both ways. Reuse `task_move/plan.rs::list_task_move_destinations` for moves. Exclude invalid destinations and disable ones whose effective project hold prevents a live link. Do not assume every eligible note has a SASE mapping.
- An existing `@route+id` already has an ID by construction. The Mac `+` picker’s separate **Add block ID** command (`capture_task_id.rs`) currently writes immediately. Do not call that command as a hidden step of this form. When agent intent is known, retain the stale-safe task reference and ID as a pending picker choice. Let Bob render the draft token but resolve that reference and stage the ID before the plus lookup on the same submission. Invalidate the choice if the token changes. A previously completed standalone ID assignment remains a separate explicit edit. Keep its “edits now” wording. Cancelling the request must never leak a new ID from this form.

### 3. Stage the move and link in the right order

Use one planned change set and one mutating invocation. A preview or a declined question should yield zero file changes. A concrete sequence in `src/native/capture` follows.

1. **Resolve choices.** Keep draft identities stable across expansion, same-capture references, and fan-out. Use `capture_block_ids.rs::suggest_ids_with_used` and Bob’s validator. Check non-task anchors, reservations, archive rules, sibling selections, `prj` and collisions at the destination. Distinguish an authored ID from an incidental generated one. For an existing inbox task, keep source lookup valid for other items until all source-relative edits are planned. Defer applying the live tag to the final destination. An in-memory intent can participate in conflict checks immediately.
2. **Project final identities.** In `plan.rs` around lines 1709–1766, finish ordinary items, offers and explicit ledger operations, then apply route answers before trackers finish. Use `batch_move.rs::apply_batch_move_from_snapshot` and the move engine’s repair, stamp and lineage recording. Use `plan.rs::edit_existing_task` and `batch.rs::apply_existing_task_tag_and_sase` to keep combined edits intact. The move may rename a root or child. Follow exact landing maps through later moves, including tags inside notes and new projects. Require a unique open row, a valid unique ID and non-inbox residence **on the landed row**. Apply the guarded catalog edit there. Preserve recipe, machine, links, notes and protected fields. Preserve the existing signed-agent and recipe-edit rules even when a tag’s application was deferred.
3. **Evaluate the resulting batch.** Work against the staged day selected once with Bob’s clock and `pomodoro::day_file_for`. For each distinct eligible new request, first respect an explicit link or session the user supplied. A previous or later item can already satisfy it. Deduplicate on each insertion against the latest overlay. Resolve final identities before deduplication. Only then add the missing link and relevant lane change. Feed changes into the existing task and Pomodoro trackers before mention mirrors, type agreement, final settle and diff generation. Preserve the semantics of intermediate item numbering. Do not inject a fake item that shifts session selectors. Revalidate the final outcome after settle, before freezing writes.
4. **Report actual consequences.** Provide final path, ID, status, route renames, file repairs, the daily row and existing `task_blocks`, `pomodoro_blocks`, `plan_budget`, jump, `open_notes` and copy results. Use the guarded final task text for `agent_todo`, including late clipboard edits, with mail approval first. Carry accepted choices into `confirm_command.rs` reruns. A stale answer or a changed approval subject demands fresh review.
5. **Commit once.** `commit.rs::write_staged_files_guarded` checks preimages and rolls back ordinary failures. Its own comment at lines 180–185 explicitly limits the guarantee. Preserve ordering constraints such as installing a move destination before removing the source. Guard read-only inputs including an unchanged day that supplied a duplicate match. Cooperate with vault sync and dispatch using a bounded maintenance lock during final revalidation and install of arming batches only. Avoid nesting the existing project-cascade lock. Never hold it over a picker or remote preview.

   For crash safety, evaluate the existing journaled `vault_rewrite/locked.rs::write_locked` for the Markdown set, recovering pending writes before reading under lock. It needs vault-relative files, compatible order and guarded inputs. It does not by itself cover capture’s clip files or queued reference jobs. Keep their cleanup paths and test crash recovery before claiming cross-file atomicity. Never expose an armed inbox row, even briefly.

A useful test invariant is that every newly added live tag in an accepted interactive batch can be resolved at its **final** path and ID and has observable daily evidence in the same final snapshot. No dispatch-time append, client-side second write, or background “fix missing links” loop should be necessary.

### 4. Make “if necessary” precise

Use `capture_pomodoros::scan` plus one `capture_pomodoro_start::prepare_session_scan` per day snapshot. For live matches use `list_queued_links_from_scan`, the same rule as `plan_budget/today.rs::today_links`. For completed timed sessions use `session_links_from_scan`, which includes struck history for attribution. Resolve targets with the staged note index to the exact (vault-relative path, block ID) pair. Never use substring presence, ID alone, an agent-note backlink, or title equality. A lone embed, alias, path with `.md` or 🍅 decoration follows the shared parser. Mixed prose, fences, dependencies, deeper bullets and yesterday’s file do not count.

| Final state, in decision order | Outcome |
|---|---|
| Explicit session/link action | Preserve its destination and all its authored effects. Verify it satisfied the request. Reject a deliberate same-batch unlink or snooze that would be silently reversed. |
| Live link already present | **Already linked**. Preserve location, indentation and child notes. If duplicates already exist, add none and flag them. Defer normalization to the normal repair path. A move can still require target rewriting or type agreement. |
| Only completed timed history today, including struck history | **Already recorded**. No new queue item, no edits to historical time or lane solely for this check. A move may repair the historical target. Distinguish cancelled entries by status. |
| Pending snooze and no qualifying link | Show the wake time. Require explicit Link now or leave the request unsubmitted. Reuse `capture/snooze.rs::finish_link_now` behavior to preserve child notes. Never create a competing live link beside the pending row. |
| No qualifying link, safe open task | Add exactly one dedicated child under an open **untimed** Pomodoro. Ready becomes Next. Keep Next and In Progress. Apply ordinary freshness rules for that write and preserve birth semantics. |
| Missing day, missing Pomodoros heading, ambiguous identity, unsafe destination, conflicting instructions | Show the specific fix. Fail the batch with no partial tag, move, timer or link. A valid empty Pomodoros section may gain a placeholder. Never invent a partial daily file. |

**Guard before placement.** For newly requested tasks, check current status and the actual final dependency/project context, including inherited holds, even when a stale link is visible. Blocked or future-held requests should explain what to resolve. Refuse known nondispatchable `^prj` and recurring targets in these arming gestures, with a pointer to an ordinary task. Other SASE policies remain authoritative at dispatch. A local preview cannot guarantee a launch.

`capture/link_guard.rs::assess_link_target` provides a useful read step. Only take the ordinary safe link verdict for implicit placement. Calling `resolve_link_guard` or Ensure Next wholesale can drop local prerequisites, promote other tasks, consume links, retire a future schedule or relocate a queue. `capture_task_toggle/task_update.rs::plan_task_link` itself removes a future field. Enforce the preconditions even when reusing its lane code. `capture/pomodoro_link.rs` has a raw `contains` check for a new explicit link, and `capture_task_toggle/links.rs` has duplicate cleanup. Neither implements this evidence test.

**Why untimed?** Delegating during a running session can otherwise change its attribution and clock. Take the final type from `capture/task_theme.rs::placement_for_task`. Extract the existing untimed selection in `snooze/plan.rs::resolve_or_create_destination`, which uses `pomodoro_themes/routing.rs::place` with `never_running: true`. Prefer an exact untimed match, then a containing match, then a new typed placeholder. Use the existing untyped fallback, including unnamed creation. Respect explicit placements and existing running links. Do not introduce an AGENT theme, a fabricated duration, a new timer, an extra Work Log, or a special status.

A planned link can affect TODAY capacity and later trigger the normal Took question on close. It can also be removed later. Preserve existing exemptions and never increase a cap automatically. It records a daily association without proving minutes worked.

```markdown
## Pomodoros
- [ ] () — BUGS
    - [[work#^fix-preview]]
```

In this example the new task is `[*]` with `#agent` and the trailing `^fix-preview`. The same daily link survives claim. The request tag then becomes the task’s ordinary agent-note link, and Bob takes care of the pickup log.

### 5. Keep one implementation behind both clients

**Proposed contract, illustrative field names.** Preserve schema 1, add a feature capability and advance the grammar revision from the observed 63 to the next available revision for changed capture semantics. A previously successful invocation can now refuse, so mark the CLI behavior break with `!`. Keep ordinary tag results unchanged.

```json
{
  "agent_daily": {
    "supported": true,
    "day": "2026-12-26",
    "requests": [
      {
        "key": "opaque-review-key",
        "item": 0,
        "needs": ["home", "block_id"],
        "suggestions": ["fix-preview"],
        "status": "needs_input"
      }
    ]
  }
}
```

After choices, return final identity, outcome (`added`, `present` or `recorded`), placement and lane delta. A pending choice is never a success receipt. An unanswered real submit returns a structured no-write error such as `agent_choice_required` with the same payload, even without a matching preview. Give CLI users a corrected draft, e.g. `@work^fix-preview Fix the preview %o:agent`, and the exact existing inbox answer syntax.

For multi-item or template needs that cannot safely be edited inline, support repeatable keyed answers, e.g. proposed `-a/--agent-choice KEY=route^id`, separate from existing `-A/--agent-todos`. Existing move answers stay in `-i`. Check for conflicts on both paths and retain all answers over re-previews. Avoid new capture sigils.

Bind answers to the draft version, expanded row, original subject, chosen home and reviewed outcome, including renamed IDs, clock day and relevant destination facts. Recalculate the plan on submit. Re-prompt on material changes. Avoid binding to incidental line offsets or a timestamp that ticks every minute. Guard against stale success after midnight, a duplicate submit after a lost reply, and a claim that consumed the tag between preview and commit. A second stale action must never re-arm a claimed task. Use the final stored task’s revision as evidence even for a no-prompt client.

For new submissions use a client submission ID retained across uncertain retries or require a fresh preview before retrying. An unreviewed raw CLI rerun has no such identifier. Explicit IDs and duplicate checks protect new tasks, but a re-tag after claim can be a fresh user request. Do not promise exactly-once launch from a check for daily links.

**Mac.** Reuse the executable-scoped capability approach of `docs/copy-task-text.md`. Require proof for the enhanced flow. When an older Bob lacks proof, explain “Update bob to request an agent with a daily link” on agent drafts identified by Bob’s semantic spans or preview. Do not parse the recipe or draft in Swift. Ambiguous older previews, especially generated or raw tags, cannot prove the guarantee. Set a paired minimum version for full coverage. A new Bob must enforce missing choices independently even with an old app. Preserve unrelated captures. Submit one aggregate capture, retaining clip digest, machine and recipe edits, Pull-In and other answers. Refresh the route and link preview when the home changes.

**Obsidian.** The current `455-picker-inbox-route-gate.js::runInboxRoutedCommit` has stay and fallback paths and runs the write before `commitInboxRoute`. Simply adding a second callback creates a window for a misplaced or orphaned request. Intercept only drafts that add the live tag. For desktop, send the structured tag operations, any recipe change, exact task references and expected preimages to a Bob-owned preview/apply adapter using the shared planner. Do not translate a mixed Tags batch into capture text. It supports removals, swaps and skip reporting. Preserve the established skip set for ineligible rows and commit the reviewed actionable rows together.

Check dirty open editors, including the daily note and repaired files. Reconcile saved bytes before apply, refuse a mismatch, refresh editor state, settle the walk once and support guarded undo of the entire change while its postimages are current. Once claimed, direct the user to normal agent controls. A partial editor undo is unsafe.

**Offline behavior.** When the backend is absent, leave ordinary tags and offline recipe editing available, but disable new automatic arming with a clear explanation. This is an explicit cost to today’s JS-only Tags fallback.

**One cross-repo change matters for Delegate.** `319-task-card-delegate-model.js` calls `sase bob preview` on a saved locator or note and line. `sase-bob/src/bob_sase/commands.py::run_preview` reads that saved task. A move can change both routing and public/private exposure. Do not authorize the new home from the inbox banner.

Factor `_preview_request` to accept a Bob-built, read-only candidate for the reviewed final location, authored mode and machine, e.g. via a local stdin preview adapter. Retain all exposure checks. Bind its answer to the candidate revision and invalidate it on edits. Do not add a write or accept a synthetic request in dispatch. If this cannot land together, require explicit filing and a fresh preview for affected Delegate moves until it can. Mac’s recipe and machine preview must describe the chosen final home. Core SASE has no daily-note changes.

## Release decisions and proof

The proposed exception to the “tag edits leave the ledger alone” rule needs explicit review under `decisions:capture-tags-existing-tasks` and `decisions:capture-edits-sase-blocks`. Document the change to the Tags fallback and clarify that the extra link is a distinct effect of adding `#agent`. Retain the combination and ownership rules in `decisions:capture-percent-o-tags-tasks`, `decisions:capture-notes-carry-task-edits`, `decisions:task-card-tags-toggle-catalog` and `decisions:task-todos-ask-but-never-block`. Preserve `decisions:machine-owns-agent-request` and `decisions:servers-queue-note-writes`.

Today and history remain separate under `decisions:today-is-read-from-the-ledger`, `decisions:open-pomodoro-names-follow-task-links` and `decisions:task-lanes-are-sticky`. Keep the destructive parts of `decisions:capture-link-drops-blocking-deps` confined to explicit gestures and respect `decisions:projects-block-from-prj-line`. Test downstream effects under `decisions:closing-a-planned-task-asks-how-long-it-took`.

Follow `decisions:mac-capture-is-a-thin-client` and `decisions:capture-keystrokes-have-latency-budgets`. No new per-key process or vault scan. Only compute daily effects on settled, relevant drafts. `batch_move.rs::destination_snapshot` reads every link-repair file. Keep that off the typing path, use warm target metadata for suggestions and reserve full move planning for a deliberate choice. Compare before/after with the existing capture bench and Mac signposts. Check p95 menu ≤50 ms, picker open ≤100 ms, local filtering ≤16 ms, settled preview ≤150 ms and first post-commit parse ≤25 ms. A budget miss or over 20% bench regression needs resolution.

### Acceptance cases worth shipping together

| Exercise | Pass condition |
|---|---|
| ID-less default capture, explicit inbox, direct area child, misleading filename, ordinary non-inbox task | Only missing inputs appear. Cancelling at any step writes nothing. Reopening shows the draft. Submit lands at the exact chosen ID and home. |
| Existing Next or WIP inbox item, nested request, two identical titles, collision with a heading, moved block with references | One root prompt, correct child landing, reviewed rename, repaired incoming links and no armed inbox bytes. A keep answer cannot bypass the guard. |
| `%o:a` expansion, raw valid tag, recipe only, notes plus recipe, multi-target run, project child, generated template and clipboard TODO | Same detection in preview and final commit. One approval for the actual final markers. Protected text and ordinary tags unchanged. Signed writers still refuse. |
| Running exact match, empty section, typed and untyped placeholders, off-clock, live embed with children, closed struck timed link, prose mention, equal IDs in other notes | At most one insertion, no invented duration, accurate plan budget and first-link order. No implicit retiming, relocating or duplicate cleanup. |
| Dependency, project hold, future date, snooze, malformed day, stale answer, missing capability | Specific recovery, original task and ledger intact. Explicit link behavior retains its own documented rules. |
| Simultaneous edit, failure after first install, interrupted move, queue replay, claim across midnight, double Return, claim before retry | No lost concurrent edit, orphaned request or second day entry. Test restart and recovery in a disposable fixture. |
| Task Card Tags from a linked row, counted mixed tags, Delegate replacement with changed project visibility, Mac alternate submit chords | Same final link, permission preview, truthful notice, single walk settlement and correct destination after redirects. |

Start with regression fixtures beside `capture/tests/sase_blocks.rs` (currently expects an ID-less armed Ready row), `notes_task_edits.rs`, `capture/agent_todos/tests.rs`, inbox IR/IRA vectors and `docs/plan.md` Today vectors. Mirror the outcomes in Mac decoder, focus and stale-response tests and in JS gesture fixtures. Add a bridge test that a moved candidate’s project and exposure differ from the source. Check launch and replay on fixture notes only. These are proposed tests. This study inspected source, contracts and aggregate data without running a new implementation.

## Alternatives and recommended solution

An actual launch audit would answer a different question. Derive it from agent launch timestamps and stable task identity, with an explicit repair action for missing daily links. It would cover more entry points, but could land on a different day, and it cannot collect missing capture choices.

The plugin’s `bob-ledger-tools/src/271o-plugin-agent-edit-sync.js` explains why the tempting save hook is unsafe. Incoming sync changes look like local edits to that watcher. A repair loop would risk restoring a link deliberately removed. A safe extension for people who type tags by hand is a local editor command or completion that invokes the same reviewed arm action before inserting the tag.

A separate “Delegated” section would avoid the planning effects but would be invisible to the existing Today workflow.

**Recommendation.** Ship the explicit capture and Task Card paths together. File first, confirm only missing identity, then add the request and ensure one daily reference in the same guarded operation. Reuse an existing live link or completed timed record. Otherwise add an untimed, correctly typed placeholder link. Keep the normal case at one Return, make exceptional cases explain themselves, and let claim and launch remain independent. The success criterion is simple. After requesting an agent, Bryan can open the daily note, follow one link to the right task, and find his current timer exactly as he left it.
