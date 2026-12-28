# Closed after

**Design research for bob-cli-195 · cdx · 28 December 2026**

## The decision

Build it. Make the label a promise about **the next time Bob closes the other task**. Reading a report early should remain easy. Leaving the report untouched should cost no extra gesture when accepting the work. If closing one task could make Bob say you read something, show that consequence by name.

For example, a report called *Index options* accompanies *Choose an index*. The reading task is the source S. The decision task is the target T.

```text
Index options     ── closed after ──▶  Choose an index
     S                                      T
     ◀────── outcome travels this way ──────┘
```

In the ordinary case, accepting the work marks *Choose an index* Done and *Index options* read. If you already finished the report yesterday, it keeps yesterday's date. If you want to read it next week, clear the label and keep the link.

**The most important catch** is that Bob has no neutral closed state for a reading task. Done means `read`. Cancelled means `abandoned`. Both can flow to the reference note and PDF marker. This is a real reading-history choice, even if you only wanted to tidy the task list. I recommend matching outcomes for untouched reports, showing those exact words before the action, and protecting work in progress. If the assumption that acceptance normally finishes the reading obligation is wrong, change the report default to an explicit offer. Keep the general relation feature.

## What the brief adds, and what the evidence says

I used the Bob Task fields of `bead:bob-cli-195` and its predecessor `bead:bob-cli-194`. The replacement adds the agent-created reference default. The predecessor specifies the spelling `closed after` and asks for Bryan's chezmoi configuration. The `superseded by` link between the beads is context. It would be a mistake to change that label's behavior. Earlier `bead:bob-cli-188` explains why the existing hook adds a plain link. Bryan wanted to be able to finish a report manually with `implemented by`. Keep that route.

### An observed cost of waiting

I used read-only `bob query` against the local vault snapshot. Among **258** task rows tagged both `#task` and `#ref`, with `ref/chat/` in the task text and a creation date of December 1–26 inclusive, 245 were Done, 7 Cancelled, 2 Next and 4 Blocked. Of these, **168** had a direct child with a single canonical `implemented by` link. Every one of those 168 was Done.

| What I matched | Result | Design consequence |
| --- | ---: | --- |
| Distinct targets of the 168 links | 162 | Six targets had two reports. Name each one and deduplicate by source. |
| Target Done at observation | 151 | Completing the report fits a common existing outcome. |
| Target Cancelled | 12 | A completed report must never turn into an abandoned one. |
| Target still open | 5 | Early completion must work while the link remains. |
| Pairs with both close minutes | 80 | Use only these pairs to assess timing. |
| Report closed first | 78 of 80 | The new default may keep reports in the queue longer. |
| Target closed at least an hour later | 76 of 80 | Preserve the one-step early finish. Avoid automatic lane changes or hiding reports. |

The median signed difference, target close minus report close, was **22 h 21 min** across those 80 pairs. This is a selected historical sample. A stored label cannot prove which gesture produced it, whether a human read the PDF, or who produced the report. In particular, these counts describe a workflow that favored early completion. They do not predict how many reports Bryan will leave open under the new default.

**Method for reproduction.** The following is the cohort query, simplified to the fields needed for the first count. For the timing sample I required a block ID on each source and a single canonical `🪢 **LINKS:** implemented by [[…]]` child. I joined the literal target paths and block IDs to dated tasks created before December 27 in the same note scope. Empty target paths used the source note. I required a unique row, without title or fuzzy matching. All 168 resolved. Both timestamps were available on 74 pairs ending in target Done and 6 ending in target Cancelled. The native index emitted ambiguity warnings during the queries. A broader dated-task check before December 27 found no direct-child text containing both the standard LINKS heading and the phrase `closed after`. This screen can miss spelling variants and undated rows. Check the normalized catalog before enabling the label.

```dataview
TABLE WITHOUT ID key AS Mark, length(rows) AS Tasks
FROM -"ref" AND -"agents"
FLATTEN file.tasks AS t
WHERE contains(t.tags, "#ref") AND contains(t.tags, "#task") AND contains(t.text, "ref/chat/") AND t.created AND t.created >= date("2026-12-01") AND t.created < date("2026-12-27")
GROUP BY t.status
```

### Alternatives

| Approach | What it buys | Why I would choose or reject it |
| --- | --- | --- |
| Put `closed after` in `complete_labels` | Tiny config change | Wrong instant. An explicit link can complete S immediately, and reference birth bypasses that gesture. |
| Use `starts after` or a dependency | Existing machinery | A successor is an offer after parking or Done. A dependency gates work. Neither expresses retirement. |
| Enforce `T closed ⇒ S closed` on every reconcile | Covers raw edits and late sync | A config change, a historical rename or reopening S can silently finish work. Repeated passes also turn a supposed one-hop rule into a transitive one. |
| Ask about every related task at close | Explicit consent | Makes a recurring chore out of the most common case. Use visible consequences and an escape for exceptions. |
| Observe a managed terminal transition | One clear cause, previewable, retries can be inert | Best fit. Requires wiring more than one writer and being honest about unobserved closes. |

Two useful precedents support making the event and outcome explicit. [GitHub ties automatic issue closure to a merge into the default branch](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue#about-linked-issues-and-pull-requests). A link can exist long before it acts. [Linear separates upward and downward automation and distinguishes completed and cancelled children](https://linear.app/docs/parent-and-sub-issues#status-automation). Bob links independent tasks, so I would borrow the explicit direction and outcome vocabulary without adopting ownership of a subtree.

## Proposed behavior and explicit changes to the brief

The request leaves cancellation, multiple links, timing and reopening open. The following are my design choices. **Limiting automatic writes to managed closes, one hop and safe sources narrows the literal request.** It prevents background edits from certifying work or causing a chain of cancellations.

1. **Configure the behavior, retain ordinary Markdown.** Default `relations.close_after_labels` to `[]`. In Bryan's `home/dot_config/bob/config.yml` add that key to the existing mapping.

   ```yaml
   relations:
     close_after_labels: [closed after]
   ```

   The reading task carries exactly one ordinary authored entry for this pair.

   ```markdown
   - [ ] #task #ref [[ref/chat/index-options|Index options]] ^ref-index
     - 🪢 **LINKS:** closed after [[work#^choose-index]]
   ```

   Use the existing key normalization, including case, spacing and a trailing colon. Reject reserved chain and mention labels. Warn and ignore invalid entries. Use bare strings, with no dependent-move policy. Remove an overlapping key from **every** effect list with one warning. Keep the sole existing successor plus agent-wait exception and the existing dispatch refusal for a damaged wait list. Hidden labels still act. A configured label appears at zero uses. Its explanatory sentence belongs to the existing journal. Suggested wording is “The other task decides when this work is finished.” The sentence never controls behavior.

2. **The link alone does nothing.** Author normally from either side using `~`, `~~`, Links to, Linked from or `bob task relate`. Resolve direction before showing a preview. Keep the edge through close, archive, restore and moves. Hand-authored valid LINKS can govern a future close. Adding a link to an already terminal T is history only until T reopens and closes again. Show “Already closed · Index options stays open.” No retroactive sweep on config, rename, sync, archive or reconcile. No implicit blocking, tag changes, freshening, scheduling, agent launch condition or Pomodoro link.

3. **Only an actual open → Done or open → Cancelled event counts.** Use Tasks status semantics and Bob's supported marks. The target must have been an identifiable open task. A closed-at-birth row, an already-closed retry, an agent reaching Review, a bead return, a timer ending, a parked task, a dropped ledger link and a raw checkbox edit supply no managed event. Dropping a run is different from cancelling its task. No need to wait for another click after a successful managed close.

4. **All of S's configured targets must be closed.** One must have crossed the boundary in this gesture while the edge existed. Check the others in the final staged view, including unambiguous explicit archives. Any open, missing, ambiguous, non-task or unreadable target holds S open. If all are Done, finish S. If any was Cancelled, cancel S. This conservative mixed rule avoids certifying partial success and gives the same answer in either order. Keep this policy fixed in v1. No automatic substitution through `superseded by` or a merge. Show the actual target outcome. Existing dependent transfer and agent-wait replacement rules retain their own meanings.

5. **Only direct sources participate.** If A points to B and B to C, explicitly finishing C can finish B. A stays open. In a two-way pair, an explicit close can close the other member once. Loops generate nothing on their own. If several roots close together, group by canonical S identity, retain all reasons and close S once. Order results by primary event, then source path and block ID. An explicit action on S wins, including an early manual Done, a conflicting cancellation, a park or a deliberate keep. Reopening T never reopens S. Reopening S never replays the old close. Relabel or unlink to remove the promise for future gestures.

6. **Protect work that needs its own decision.** Start with writable, uniquely identified, ordinary leaf tasks and v2 reading tasks. Eligible examples are Ready or Next, with no live link today and no remaining block. Evaluate a Blocked source against its real remaining prerequisites, project and schedule after the primary gesture. A source blocked only by T can qualify. Keep a still-blocked, actively worked, planned or snoozed source open. Hold a linked active or uncertain agent or an outstanding `#agent` request. An agent credit on a reference is different from an agent working on S.

   Also hold a question, Gmail task, event, `^prj`, book chapter, checklist, recurring occurrence, legacy in-note reading tracker, custom unsupported status, pending requirement owner or task with an open nested or embedded task. Preserve the ordinary guarded close flow for each. A TODO alone remains advisory. Never write archives or yesterday's daily note. If a source lacks an ID with mirrors off, explain how to name it and offer the normal ID step when authoring. A hold is a named result, never a hidden retry that completes S next week. Already terminal S is a quiet no-op with every date and log intact.

## What Bryan sees

Use the existing relation row, effect slot, task chip, agent card and close receipt. The text in the right column describes timing. The second line describes meaning. Reserve checkmarks and success color for actions that actually landed.

```text
Links to                                      Choose an index
  implemented by                               completes now
› closed after                                 closes later
  The other task decides when this work is finished.

  Index options stays open until Choose an index closes.
  Done marks it read. Cancel marks it abandoned.
```

On the target's live chip use “Closes Index options” with accessible text naming both ends. Distinguish that effect hint from a display-only inverse such as `closed before`. Typing the inverse can suggest flipping direction. It never becomes a trigger on its own. Use one quiet outlined badge in the existing relation color, an amber reason only when held, full titles on hover or keyboard focus, and an unambiguous verb even in monochrome. On a narrow card truncate the title first. Never hide the action. Keep the row heights and key bindings.

```text
Choose an index                                       Review
  Accept & close
    Also mark read    Index options                Keep open
    Stays open        Storage benchmarks           In progress

✓ Choose an index done  ·  Index options marked read
```

* **Keep open** suppresses this automatic action for the named source only. It leaves the edge intact. Removing just the label is the lasting opt-out while the link remains. The ordinary early-finish gesture still works. Relabelling to `implemented by` also keeps Bryan’s existing dependent transfer behavior, which a plain manual Done avoids. Esc cancels a pending card. No new modal on a quick close. If that surface has no preview, show the pending consequence on the target before the gesture and a named receipt with guarded recovery afterward.
* For several sources, show the total plus the first name and an expandable list, grouped by result. Give each source a path when names collide. In CLI human reports use the same verbs with “Would” on dry run. For more than one automatic close, show the list before committing in interactive clients. Keep one review advance and one existing successor picker. These rows take no pull-in numbers.
* Where an entire gesture has guarded postimages, offer Undo only if all affected files still match. Otherwise offer Open task and the existing reopen action. Reopening a report cannot undo accepting an agent, unsend mail or reverse a PDF already synced.

## Implementation findings

### Put the default where the assignment is known

The production handoff is already present. In chezmoi, `home/dot_config/sase/sase.yml:57–60` selects `bob_research_capture`. In `home/bin/executable_bob_research_capture:131–226`, `task_of_agent` looks up the author's agent note. `create_with_metadata` independently chooses a credited producer and passes `-R TASK` only for a new reading task and a valid assignment when the binary supports it. The author and credited lead can differ. The latter can even be inherited on recapture in `highlights_ref/create.rs:395–438`. A producer string is poor evidence of assignment.

**Preferred interface.** Give `bob ref create` an additive `-E, --close-after-label LABEL` modifier requiring `-R`. In the hook's successful `if task` branch, probe both option spellings using `supports_flags` and append the pair `["-E", "closed after"]` as separate argv elements. Keep one create invocation. Older binaries retain plain `-R`, and a binary lacking `-R` continues to file the report. Log the fallback. This deliberately limits the new default to the verified assignment path. Other agent publishers with the same proof should send the same pair. Keep manual `-R` plain, including with `-g`. No inference from environment, title, parent, a live `#agent` tag, or filename. No changes to the dispatch bridge are needed for this path.

The flag repeats the configured label in the hook. The benefit over using the first configured label is that list order cannot select a different automation. An alternative `highlights.agent_task_relation` would avoid a flag but would need an equally unambiguous caller signal and must exclude inherited credit. Avoid changing `highlights.annotation_task_relation`, which links annotation follow-ups in another direction.

* Validate argument shape before fetching or writing. For a syntactically valid but disabled or conflicted label, keep the valid plain link and issue one reason. Never substitute a different effect. An unresolved `-R` keeps today's warning and files without a link. If T is already closed at birth, keep the labelled history with the already-closed warning. This avoids silently discarding a newly arrived report.
* In `src/native/highlights_ref/relate_to.rs:25–157`, `Relation` currently holds a bare link or a reason. Pass a typed link with an optional label through `intake.rs:650–652` and `model.rs:778`. Use `format_links_line` with a distinct label argument. Keep `relate_to.link` a wikilink, add optional `label` and warning/verdict data only for the new request, and show the same label on dry run and success. Plain output has exact-equality tests.
* The shared branch in `sync.rs:2948–2986` already passes extra children into both writers. `reading_execute.rs:111` and `reading_queue.rs:94–120` render the same block. The enrolled machine uses `note_queue/reading.rs:48–73,187–217` to retain its children even after an ID collision. **No new queue field is necessary**. `InsertReading` denies unknown fields. Never add a second post-create `task relate` call. It can race intake, target a missing or renumbered row, and override a manual edit.
* Label only a real new reading-task birth, including a new reread. Preserve existing exclusions for adoption, overwrite, audio-only attachment, books, meetings, external output and a PDF left in `xlib/`. The deferred PDF drain currently forgets `-R`. Keep that warning visible and treat durable deferred intent as separate work. Never reinstate a removed label on scan. Never write the PDF, parent, reference frontmatter or managed embed from the close logic. Let normal Highlights conflict checks and sync do their job.

### A single policy with several writers

**Separate the label from immediate close effects.** Add a deferred variant to `LabelEffect` in `src/native/config/relations.rs`. Its `close_effect()` stays `None` and it never moves dependents. Include it in `effect_labels`, `has_effect`, inverse hints, catalog, completion, rename diagnostics and `capture/relations_mirror.rs::ClosePolicy`. Extend `capture/dependencies.rs::has_label_effect` too. Update `task_merge/retirement.rs::overlapping_effect_keys` around line 1332, whose fallback warning hardcodes three old list names. Preserve `agent_wait_error` on overlap. Add the named inverse in sorted order to `task_relations/inverse.rs`, which uses binary search. Keep `relation_labels/standing.rs` and the existing distinction between a configured label and a described one.

**Plan from identities and transaction state.** Put a pure classifier beside `task_complete/relation_successors/classify.rs`. Return ordered source decisions with triggering targets, all reasons and intended outcomes. The caller stages the corresponding managed writes. Use the following order.

1. Gather genuine primary transitions with before/after task lineage. `capture/agent_waits.rs:164–217` has a useful Done-only comparison that handles moved lines. Extend the idea for cancellation and distinguish explicit primary work from derived writes. A task already closed before the batch, or created closed, is no event. An existing S linked before T closes in a draft can qualify. A link added later cannot. Remove or relabel away before final commit to veto it. Resolve explicit conflicts first.
2. Read incoming candidates from accepted direct-child `LINKS` only. Reuse `task_relations/parse.rs` and `resolve.rs`, with unique vault-relative path plus block ID. Ignore mirrors, mentions, plain links, dependency lines, MOVED, fenced examples and inverse display strings. Hold uncertain identity, malformed and conflicting duplicates. Require complete inputs for automatic writes. A warm reverse index can supply hints. A missing or stale mirror can never prove absence.
3. Reuse the capture byte scan, staged overlays and read guards. There is a trap in `capture/relation_sources.rs:52–109` and `capture/dependencies.rs:207–249`. Today retention depends on successor labels **and** `plan.link_unblocked`. Event tokens are remembered once. Enable retention independently for close-after and collect the union of event IDs before narrowing, or retain all LINKS-positive candidates once if later items are unknown. Otherwise an early item can hide a later item's sources. Neither `linked_from_lines: false` nor `link_unblocked: false` disables this feature. Empty config or no terminal event must cost no extra scan.
4. Compute the immutable direct set, apply source protections, then plan Done or Cancel through shared primitives. Reuse `task_complete/tree.rs`, `task_close_fields.rs` and `task_cancel/{mod,line}.rs`. Guard against newly discovered descendants. A cancellation can use `edit_source_create_log` for one stamped reason naming the causal link, distinct from the project restore marker. Keep Done free of invented Work Logs. Share the gesture clock, and never transplant a target's older minute.
5. Resolve recovery and today's link retirement against the combined result. Preserve notes and time. Avoid a transient unblocked stamp or successor offer for an S being closed. Ordinary dependents of S recover once. Existing offers remain explicit picks. Compute agent starts, question/mail checks, notices, final lane grouping and walk advance from the final state. `capture/task_complete.rs::apply_successor_net_post_pass` can remove stale offers, but appending checkbox edits after recovery would miss dependents of S. Plan before those effects become final.
6. Guard source, target, config, queue evidence and any other decision inputs. Revalidate before commit. When the displayed set or outcome changes, refresh before accepting newly affected tasks. Use one staged batch where the writer owns all files. Refuse stale preimages and test failure between file writes. A repeated successful gesture produces no new log, stamp, offer or source close.

### Where a close must be observed

| Writer | What to do |
| --- | --- |
| CLI and Mac Capture | Include `!`, actual task completions on current or past Pomodoro closes, embedded tasks genuinely closed by the primary action, explicit offer outcomes and immediate relation completes or cancels. Respect the user's numbered choices. A task explicitly deferred, carried or parked must survive. Ensure `bob task relate` uses the same composition. |
| Agent Card | `bob-ledger-tools/src/271l-plugin-agent-card.js:854–900` delegates to `bob agents accept`. `src/native/agents/accept.rs:249–324` calls `complete_task_tree` directly and then writes changed files. Wire it separately under its existing lock. An already-Done retry or a Gmail acceptance that leaves T open causes no close. Preserve the filed-answer requirement and agent restrictions. |
| Obsidian task line, Task Card and ledger | Ctrl+Enter, an actual cycle into Done, explicit cancel, and local relation closes need coverage. `task-status-cycler/src/130-plugin-references.js:52` runs after some writes and cancel can use a different recovery-only API. Hook before the action for preview. Delegate the decision and guarded source writes to Bob on desktop, following `bob-ledger-tools/src/177-plugin-project-lifecycle-api.js`. Avoid a separate JS graph engine. |
| Replacement and bulk operations | A direct user-requested cancellation of T via a cancel label counts, including `superseded by`. A merge tombstone, project cascade member, automatic calendar settlement, sync and imported history are outside the v1 event list. Leave project lifecycle and recurrence ownership intact. |
| Unsupported client, raw edit, missed cross-device event | Keep ordinary task behavior. Display “Linked task still open” on a resolvable open S pointing to terminal targets and offer its existing manual close. Never infer consent to replay. |

**Two non-atomic boundaries matter.**

* Agent acceptance already has a tested crash point after task writes and before the agent note. Prevent an unrecoverable partial batch by extending guarded write and rollback coverage to the complete set of task files before marking the run accepted. In fault tests, retry must either finish a recorded pending write set or report a named unresolved source. Inferring a fresh event from an already-Done task could undo a later reopen.
* A local Obsidian write followed by a subprocess has two commits. Prefer delegation of the whole gesture when already available. For a local-only gesture, preview before writing, save edited views and request one guarded follow-up with the exact expected target transition and approved source identities. Recheck T's postimage, S's preimages, edge, config and hold predicates. Refuse additions and changed inputs. If the follow-up fails, keep the real target result and name the open sources. Where discovery is incomplete, report “Couldn’t check linked tasks” instead of a zero count. Do not silently repeat the target action or claim global Undo. Run recovery once against the resulting state. No CLI on mobile means no promise of immediate closure there.

**The queue race is the price of this design.** At 09:00 a server queues a report. At 09:01 Bryan accepts the task before the source is writable. At 09:02 the Mac inserts the report. A later scan of the two checkboxes cannot distinguish that sequence from a deliberate reopen. When the projection is available, the close preview should name the queued report as held. When the new block actually lands against a closed target, show the same open-source action. For a report first seen after an offline close, that action is the recovery path too. Do not mutate server queue records or write on behalf of the enrolled Mac. Include this case in the pilot. If automatic catch-up is essential, add a versioned, single-use intent tied to the exact queued insertion and target transition. Generic polling cannot recover that information. `vault-sync` drains the queue, while `bob tick` runs task reconciliation separately, subject to daily readiness and change gates. Neither guarantees an immediate close.

### Minimal presentation contract

Keep existing `completes_source`, `relation_completes`, `relation_cancels` and successor fields specific to their current actions. Add an optional `closes_after_target` capability on catalog and completion entries, a directional authoring explanation on relation updates, and optional `relation_closures[]` for actual close planning and receipts. For example, one **proposed** dry-run row is

```json
{
  "source": "research.md#^ref-index",
  "targets": ["work.md#^choose-index"],
  "label": "closed after",
  "outcome": "done",
  "reason": "all_done",
  "message": "Would mark Index options read"
}
```

Use stable identities for choices, never display indices. A held row might have `outcome: "held"` and `reason: "in_progress"`. Omit empty fields. Keep legacy decoders tolerant and preserve old output when disabled. Pass any one-gesture keep choices back with the validated preview. Have Bob produce the words and decision. Verify the deployed UI supports them before enabling Bryan's default.

In bob-plugins check the **three** policy readers in navigation `022-relations-close-labels.js`, cycler `089e-successor-relation-policy.js` and ledger `142u-agent-waits-model.js`. The last one matters for conflicts even if the new effect never holds agents. Also update the picker, live inverse model, badge and agent receipt. In bob-mac-capture the relevant files are `Sources/CaptureCore/CaptureModels.swift`, `CaptureRelationLabelDescription.swift`, `CompletionRowContent.swift` and the panel's relation slot and receipt rendering in `CapturePanelModel.swift` and `CapturePanelView.swift`. Preserve the thin client. No vault scan per keystroke.

## Verification and rollout

Write the behavioral examples in `docs/task-relations.md` first, including the lifecycle and existing guarantees, and keep one set of fixture vectors across Rust and client tests. Update `docs/highlights-create.md`, `docs/agents.md`, CLI help and generated reference. Do not enable automation until these tests pass.

| Case | Required observable result |
| --- | --- |
| Empty policy, old binary, manual `-R`, missing author task | Existing output and filing survive. A capability downgrade never invokes create twice. |
| Config parsing, hidden and renamed labels, wrong direction, overlapping agent wait | No unintended action, accurate warning and dispatch safety. Config changes never sweep history. |
| S linked to T in either direction of the picker, same note or moved | Link alone changes no status. Real T Done closes S once. Real T Cancel cancels S once. Manual S Done first preserves its minute. |
| Two sources, two targets, mixed outcomes in reverse order, diamond and cycle | Stable order, all-target rule, one hop, no repeated writes. An unrelated second target in a later draft item is found. |
| Missing mirror, stale mirror, disabled offers, explicit archive, malformed LINKS, ambiguous IDs | Authored valid links work with both switches off. Uncertainty never guesses. No writes to protected notes. |
| Blocked only by T, another open prerequisite, scheduled, started, planned, Gmail, question, recurring, project | Correct close or named hold. No fabricated time, silent child closure, unintended mail archival or false answer. |
| Agent acceptance, capture, local cancel, stale preview, injected mid-write failure, retry | Identical outcomes where supported, accurate receipts on partial failure, no duplicate recovery, one walk advance. |
| Direct and queued report birth, ID collision, late arrival, reread, adoption, overwrite, deferred intake, removed label | Exactly one correct child or a named exception. No double insertion. Reconcile twice and rescan never re-arm a removed edge. |
| Reopen either side, replay, explicit keep | No status changes until a new qualifying gesture. Report remains available to read. |

Use disposable fixtures through `sase tool run check`. Include `tests/cli/highlights/relate_to.rs`, `tests/bash/bob_research_capture_test.sh` in chezmoi, and the existing acceptance crash fixture. Measure capture p95 and walk latency before and after. Compare the no-label, no-match and several-source paths. Apply the Mac repository's portable and macOS CI gates for any Swift changes.

Ship the engine and client support disabled. Audit normalized existing uses, then enable the label in chezmoi. Try a disposable end-to-end agent report before enabling the hook default. Review the first few real receipts for unwanted read/abandoned changes, held reports and queue races. No bulk conversion of plain links or `implemented by` history. To roll back, remove the hook arguments and disable the list. Existing links and actual close history survive.

### Evidence and boundaries

Inspected bob-cli `747567317`, chezmoi `d06a8c2c`, bob-plugins `caef84ee` and bob-mac-capture `7eeaa765`. The original plain-link implementation is bob-cli `7badef5c5` and chezmoi `f9f54577`. Key contracts are `docs/task-relations.md` §§5–7, 13–20 and 23–24, `docs/task-dependencies.md` §12.18, `docs/highlights-create.md` lines 108–136, `docs/highlights-ref-sync.md` lines 2215–2271 and 2532–2556, `docs/agents.md` lines 472–514 and `docs/tick.md`. This is source inspection, comparative research and historical measurement. The proposed behavior has not been implemented or timed.

Key governing decisions include `decisions:relation-labels-carry-descriptions`, `decisions:relation-label-hide-is-suggestions-only`, `decisions:relation-label-rename-rewrites-history`, `decisions:agents-wait-on-their-tag`, `decisions:servers-queue-note-writes`, `decisions:references-are-ingested-at-birth`, `decisions:reference-parent-is-projected-eagerly`, `decisions:unblocked-tasks-are-offered`, `decisions:project-cancel-takes-its-work`, `decisions:questions-file-before-done`, `decisions:bob-owns-recurring-occurrence-spawn`, `decisions:task-reqs-are-met-with-their-task`, `decisions:closing-a-planned-task-asks-how-long-it-took`, `decisions:task-lines-carry-birth-and-close-minutes`, `decisions:consumption-keeps-notes-and-recorded-time`, `decisions:mac-capture-is-a-thin-client` and `decisions:capture-keystrokes-have-latency-budgets`.

## Recommended solution

Ship **`closed after` as an opt-in, one-hop effect on a managed close**. Make it the default for new reports whose publisher has verified the requesting Bob task. Show “Also mark read” or “Also mark abandoned” where Bryan closes that task. Honor an early finish, keep active reading open, and make exceptions easy to find. Start with the acceptance and report-birth paths as the end-to-end test. A successful demo ends with the right reading state, the original link and no extra cleanup gesture.
