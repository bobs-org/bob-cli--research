# Ctrl+Enter on REVIEW tasks

**Design research · bob-cli-16m · cdx · 25 December 2026**

**Build it.** A person about to finish a delegated task should be able to see what changed, how to check it, and what still needs attention without leaving the line. Use the existing Agent Card in a **Finish task** mode. Make opening it free of task changes. On a clear return, a fresh **Enter** continues the familiar Bob close. On a pending gate, failure or incomplete return, let the content explain why there is no default close.

Bryan can finish a task without accepting a run. He can also accept a run on an email task while keeping the task open. Let the footer say exactly which of those decisions he is making.

## What I found in Bob

I used two read-only native `bob query` projections on December 25. One selected state, mode, counts, field presence and timestamps from the agents folder. The other flattened `file.tasks` outside `_templates` and `_conflicts`, kept exact `#task` rows mentioning `agents/`, and projected status and outgoing links. I excluded this request by bead or task text, joined on the returned note path, and retained counts here. I used metadata and counts, with no need to inspect task titles, return prose, feedback, chats or report contents.

| Observation | Implication |
| --- | --- |
| Of 113 candidate rows, 110 matched exactly one agent note. The 45 `[/]` matches comprised 31 review, 5 thin, 2 failed, 4 running and 3 queued. | A slash alone would interrupt seven moving tasks in this sample. Two more need a failure explanation. |
| Of the 36 returned `[/]` rows, all were dispatch runs. All had a summary, verification text, model and both timestamps. 21 were plan, 13 research and 2 direct. | Prioritize the result and the check. A code diff would be a poor universal starting point. |
| All 36 had host outcome completed. Agents reported done on 35 and partial on one. The partial return had evidence. | Neither a finished host nor attached files establish completion of the task. |
| Evidence counts across the 36 were 0 × 5, 1 × 7, 2 × 15, 3 × 4, 4 × 2, 5 × 2 and 7 × 1. Only two had `report_artifact`. All 36 had host artifact counts and none had a host commit count. | Three initial rows show the entire list for 26 of 31 returns with evidence. Show evidence even when the host has no commit count. Missing counts stay absent. |
| 52 distinct returned notes were linked from `[x]` rows (43 review, 9 thin). Four done rows linked to accepted notes. | A completed checkbox does not imply an accepted run. Leaving a run in Review needs to be a visible consequence. |

This is a snapshot of **links**, including historical rows. It does not recreate lane visibility, prove backlink ownership, establish how a row was closed, or measure Bryan's preferences. The native engine reported 19 ambiguous-link warnings per projection. I used resolved agent paths only and excluded the three unmatched rows from the joins. The dashboard applies additional filters and needs the live plugin. For the authoritative lane count use Bob's plan reader. Independently, `decisions:review-is-read-from-the-agent` records 41 of 54 in-progress rows waiting on December 24. That volume argues for one deliberate Enter after opening, with no additional “Are you sure?” on ordinary returns.

### Can we trust the clock?

All 36 spans were parseable and positive, yet **29 were at least five hours**. That is a warning about the data. In the wider set of 86 returned dispatch notes, all 66 with UTC end dates December 19–23 had spans of at least five hours. Eight of the 20 ending December 24–25 had shorter spans. The actual cause for any one run cannot be inferred from that split.

In sase-bob, commit `a442db5` on December 23 fixed a specific way to add four or five hours. Fourteen-digit artifact names had been interpreted as UTC even though they use New York time. The fix explicitly left existing notes alone. See `src/bob_sase/harvest.py::_rfc3339`, `tests/test_harvest.py::test_rfc3339_reads_artifact_timestamps_as_new_york_time` and `docs/dispatch.md` under Harvest. The commit date cannot tell us when each writer upgraded.

Use **Ended 18m ago** as the compact time cue and **Recorded span 42m** beside it when both endpoints are sound. Explain in Details that the span can include waits and that older launches may be several hours early. Show absolute start/end with date and zone there. Never subtract a guessed five hours, use this sample to estimate typical runtime, call it active compute, or put it into Bryan's Took card. A future trustworthy active-time metric would need its own producer contract.

## The experience

Bryan lands on a blue eye row, by `]a` or directly. Ctrl+Enter opens this version of the Agent Card. The example uses invented data, with agent actions enabled.

```text
  ◉  REVIEW                                    Ended 18m ago    ×
  Restore the last tab after search

  Agent says   Done
  Closing search now returns to the tab you started from,
  even when a result opened in a split.

  Check it     Open search from tab 2. Preview a result in
               a split, press Esc, and check that tab 2 has focus.

  Evidence · 2
    1   8fb214a             bob-plugins                 Open ↗
    2   Test notes                                    Copy ref

  Host         Completed  ·  3 artifacts  ·  Recorded span 42m
  ▸ Run details and history   h                  Open note   o

  ☐ Also accept this run   a              Request changes   r
    Run stays in Review
  ────────────────────────────────────────────────────────────
  Esc  Keep open                            ↵  Close task
```

Put the task title first in the type hierarchy. Label the dismiss control “Keep task open”. Give the result a natural sentence, with “Check it” directly underneath. The check is an instruction supplied by the agent. Never turn it into a “Tests passed” badge or a run button. Use the agent’s bounded wording (160 and 240 characters), wrapping at word boundaries. Let the outcome word interrupt the layout only if it matters, as in **Partial**. Keep host facts in a compact solid band and the agent's claims in a lightly dashed group, preserving the current card's source labels and forced-color styling. A host can report completion even when the answer is partial.

Use the existing 36em measure, theme surfaces, tabular time numerals, one small blue eye for REVIEW and one filled primary button. Avoid a second filled “Open note” and the duplicate strip of shortcuts. A muted rule separates the action bar from one scrolling body. At narrow widths stack the check and evidence actions below their labels. Keep the title, current concern and exit reachable at 200% zoom, let long references wrap, and avoid moving the footer as evidence arrives. Use words and shape with each accent, following [W3C guidance on color](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html).

**Three rows, then “Show all 7” for a seven-item return.** Keep the original evidence order and show a short identifying label, destination project where supplied, and a precise action. Expand to full selectable text. Distinguish “No evidence supplied” with the actual waiver, “Nothing reported”, “Not found”, and “Couldn’t load evidence · Retry”. A filed or proposed question answer may itself be the evidence. Show an available local answer with its own label and leave filing to the Answer Card. A report identifier is copyable even when no link exists. Copy the exact supplied reference only when one exists, otherwise label the action “Copy text”.

**History stays folded.** Put the project display name, visibility, agent/bead, assigned machine, different observed host, mode, size, model, exact instants, host counts, report reference and latest 30 timeline entries there. Use “Waiting 18m” from `state_since` on a gate and “Failed 18m ago” on a failure. For a returned run use `ended_at` for return age, or label the fallback “In review for …” from `state_since`. Omit absent, invalid, future or reversed times. Compute intervals using offset-aware instants. Never use `observed_at` as an end time. No live timer, cost estimate, token counter or transcript is needed.

### What Enter does

| Situation on the selected task | First view and default | Intentional alternatives |
| --- | --- | --- |
| One current `review`, agent says `done`, no contradictory host result, identity and return intact | Show result and evidence. **Enter · Close task**. Downstream confirmations still apply. | Open evidence, request changes or opt in to acceptance when eligible. |
| `review_thin`, even with `done` | Amber “No evidence supplied” and reason, or “No return details” when the report itself is missing. No default completion. | Focus **Close anyway** and activate it, or request changes. Allow explicit acceptance on eligible thin returns. |
| Partial, absent verdict, inconsistent host/return, incomplete evidence read or several waiting agents | Lead with the concern. No default completion. Show “2 agents waiting” and the selected name where relevant. | Inspect each result, retry, request changes, or focus **Close task only** with the consequence shown. No implicit approval of any run. |
| `failed` | Failure reason, last reliable event, any evidence. No default completion. | **Request changes** when available. Open the note. A secondary **I finished it myself · Close task only** preserves a way out. |
| `needs_you` | Show the actual question, launch request or plan through the existing gate panel when available. Otherwise show the reason and where to answer. No default approval or close. | Use the gate's own options, `p` to read when offered, or open the note and answer in SASE. Keep task-only close behind an explicit warning about the outstanding request. |
| Stale identity, task moved, ambiguous target, note changed under the card | “This task or run changed. Reopen review.” | Refresh or dismiss. No write based on the old view. |

**The key change from the brief** is a conditional default. An ordinary successful review takes Ctrl+Enter, then Enter. Thin and partial work ask for deliberate focus on the labeled action, without a second confirmation dialog. A failure is never presented as success. A gate can have real consequences on the other machine. Finishing a task before launch can cancel the draft, and a worker already running may finish. Never describe task closure as answering or stopping a worker.

For a failed run, move the reason into the space usually occupied by the summary.

```text
  ×  FAILED                                      4m ago
  Restore the last tab after search

  The finalizer failed
  No completed change was confirmed by the host.

  ▸ Last events   h                       Open note   o
  ────────────────────────────────────────────────────
  Esc  Keep open                 r  Request changes
  I finished it myself · Close task only
```

Keep `r` on eligible dispatch runs behind `agent_card.actions`. Show project and visibility before sending, disable Send while either is unknown, preserve drafts on failure and reuse the existing 1–2,000 character, stdin-based feedback path. A successful request keeps the task open. It queues work for the bridge. The new agent may still need launch approval. Keep Drop in the ordinary Agent Card. A one-letter abandonment shortcut beside everyday completion is too easy to hit, and Drop has very different effects before and after launch. The distinction between reviewing, requesting changes and approving also has a familiar precedent in [GitHub's review decisions](https://docs.github.com/en/pull-requests/reference/pull-request-reviews).

**Focus is part of the contract.** Initially focus the static title inside a named modal. A bare, fresh, unmodified Enter from that starting context may take the displayed default. When a button, link, checkbox or disclosure has focus, leave Enter and Space to the native control. Never let typing, composition, repeats or an existing reader’s keys reach the close action.

Keep Tab and Shift+Tab inside the current layer, provide a visible dismiss button and return focus to the invoking editor on cancel. Follow the [WAI modal dialog](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/) and [disclosure](https://www.w3.org/WAI/ARIA/apg/patterns/disclosure/) patterns. Esc, `q` and `Ctrl+[` back out one layer through the shared handler. In a text field `q` types. An explicit open-note action should navigate once and keep focus at the destination.

### The optional checkbox

**The default completion action always goes through the task close Bryan asked for.** On an uncomplicated return the unchecked position reads “Close task” and leaves the agent note alone. In dispatch mode, add the quiet consequence “Run stays in Review” when applicable. Manual binds and installations with agent actions disabled keep all agent operations read-only. Their task close still works.

For a single, correctly bound, eligible dispatch result, offer **Also accept this run** only when `agent_card.actions: true` and the guarded operation below are available. Pressing `a` toggles the choice without writing anything, changes the button to **Close & accept**, and leaves Enter available from the title. For a thin return this still requires deliberate focus on the completion button. The choice lasts for this review only. Nothing is checked on a new open or after a change. Suppress the choice on Gmail, recurring, ambiguous, superseded, pending-redo or conflicting cases. A deliberate close of a Gmail task still needs the usual mail confirmation. The normal Agent Card can separately accept the run while leaving the email task open.

Why pay for a checkbox? The bridge's `tick.py::_report_admission` counts notes in `review` and `review_thin` even when the task has disappeared from Bob's open-task walks. Its `reactions.py` moves a reviewed generation to accepted on the **note's** accepted state. SASE's `bead/approved_launch.py` and `bead/config.py` carry a separate configurable backlog limit. It may affect grants depending on the host settings. Bob's `max_review` warning is a different count. I did not inspect Bryan's settings or infer that admission is blocked. The 52 closed pairs show why acceptance deserves a path here. Never backfill old work or assume future consent.

Keep the regular chip, dash and “Open agent card” behavior intact. Visually distinguish this mode by its task-first heading, explicit finish footer and absence of the ordinary card's direct Accept shortcut. Never render two competing Enter actions.

## Where the work belongs

I traced these checkouts independently. Paths below are relative to the named repository. The code and fixtures establish the current behavior. The API additions that follow are proposals.

| Checkout | Evidence and design consequence |
| --- | --- |
| **sase** `f9cb349df2` | `src/sase/bead/return_codec.py` carries the agent's outcome, summary, verification, evidence or waiver. `src/sase/agent/host_completion.py::lookup` independently observes session completion, model, host, timestamps, commits, artifacts and gate facts. Incomplete history yields unknown. There is no reason to open live SASE sessions from Obsidian. |
| **sase-bob** `20bbfc98` | `src/bob_sase/enforcement.py` maps host and return together. A question with an answer can be full Review with zero attached items. A failed finalizer or missing required return can be Failed. `returns.py` covers the older path, where a missing block may be thin. `harvest.py::_completion_facts` omits empty counts and `_research_facts` can combine a lead's launch with a publisher's end. `evidence_links.py` can fall back to plain strings. Use the projected state and label each source. |
| **bob-cli** `8996147f` | `src/native/walks/agents.rs`, `docs/plan.md` and `docs/agents.md` define membership and the returned data. `src/native/agents/cli.rs:790–910` exposes the detailed note, including evidence and timeline. `accept.rs:75–240` explains why using Accept to implement the normal editor close is unsafe. |
| **bob-plugins** `a350707f` | In `plugins/bob-ledger-tools/src/`, `073-agent-walk-model.js`, `180b`, `180c` and `180d` already find and paint the winning run. `142m`, `142n` and `271l` already supply the chip, bounded summary, check, duration, separated sources, history, feedback and card. `271m` and `271ma–mc` own the optional gateway and reader. In `plugins/task-status-cycler/src/`, `140`, `160`, `161` and `164b` own the actual close. |

### 1. Ask the same question as the blue eye

Define “on a task” as the **explicit task being closed**. Cover its own editor row, including TODAY, and a selected Task Link once it resolves to that target. I would include the link for parity with Took. No fan-out of cards for incidental children, bulk or Pomodoro cascades. No change to reopen, status cycling, bank, gap, requirement, PRE/POST, checklist or non-task handling. Keep the existing keymap. No new Mac Capture surface or global shortcut.

For the row, follow the eye in Live Preview. Use the live `originalMarkdown` and path, the same syntax exclusions, `reviewLaneRow` and the exact `agentWalkWaitingAgent` winner. `api.isInReview` is the boolean contract. It deliberately omits the dashboard's separate visibility checks, so a waiting slash hidden from the dashboard can still have the eye in its own editor. **I would honor the eye there**. This is an explicit scope choice. Preserve the dashboard filters and count. A Ready, Next or Blocked task reached by `]a` retains its old close.

Use only the task's own non-embedded agent links outside code. Respect the configured folder, exact path, excluded files, supersession and pending changes. The winner is Needs you, then Failed, then Review including thin, with the later link winning ties. Do not call the generic card command, which prefers the link under the caret or the first one. A single agent can appear on two tasks. Verify the back-link against the actual target before offering a write to the agent. A known mismatch gets an explanation, read-only inspection of the run and no default completion. Show other waiting links as secondary inspection choices, never settle the whole line.

### 2. Put one asynchronous decision inside the existing gesture

Add a feature-detected `api.taskReview` v1 on Ledger Tools, leaving its root v3 compatible. Model it on the Took API. A synchronous probe can decline a nonmatch immediately. A claim opens the Agent Card in finish mode and returns a promise for a typed result. Follow `249zd-plugin-took-card-api.js` for the promise pattern and `241xc-plugin-card-close-keys.js` for dismissal. Carry the task path, block ID where present, original line, origin view and link, winner path, generation and reviewed facts. The card can return **continue close** (with an optional acceptance request), **handled without close**, or **cancelled**. Only the first authorizes the existing writer. Resolve exactly once even on modal replacement, unload or error.

- In `164b-plugin-completion-took-lifecycle.js::runCtrlEnterTaskRowGesture`, ask inside the busy guard before `toggleActiveCheckboxOpenDoneAndPropagate`. Both Vim and the editor command converge here. Keep `checking` side-effect free. The existing `160` method branches early for recurrence, then handles Gmail, questions, Took, propagation and finalization.
- In `161-plugin-completion-links.js::toggleSelectedTaskLink`, ask after resolving the target and handling cancellation, stale retirement and reopen, before mail or any write. On dismissal return `{resolved: true, changed: false}`. An “unresolved” answer can accidentally complete the owning Pomodoro. Preserve root-only versus embedded-tree semantics and verify `rootClosed` independently of child success.
- Continue inside the original call. Never dispatch another Ctrl+Enter or replay against the current cursor. Hold the original walk capture and release it once through `finishCtrlEnterTaskGesture` and its `finally`. Cancel, feedback, note navigation, refusal and gate answers yield a null walk outcome. On success keep successor offers, the pinned jump, Took settlement, same-day take-back and the one composed `]s` continuation. Never auto-advance `]a`.
- **Resolve a real key conflict.** The capture-phase guard in `164b:108–152` suppresses Ctrl+Enter while busy and can swallow its keyups. The feedback form in `271l:185–193` needs a new Ctrl+Enter to send. Have the guard track release of both opening keys, expose that state to the card, and allow a fresh chord owned by the active feedback control after release. Keep editor re-entry blocked. Do not wait on a bubbling keyup that the guard has already consumed. Test a command palette invocation with no physical chord, blur, and release in either order. Stop the confirming Enter from leaking into the next prompt.

### 3. Paint from local facts and check the exact result

Use cached facts on the first paint. As a proposed performance budget, aim for a visible title and status within 100 ms at p95 on a warm desktop. Measure evidence-ready time separately. No process starts on an ordinary nonmatch.

Preserve the current one-read History path as fallback. Add the model from frontmatter to the details view. On desktop enrich the selected return with one bounded `bob agents show -a STEM -f json` via the existing argv-based `bobSpawnJson`. Use the active vault, validated stem and schema 1 `agent_note`, never a shell or a vault-wide list. While checking, keep the content, Retry and exit available. Consume an early Enter without queuing it. Never swap a live default from close-only to combined. For a gate use only the existing opt-in gateway on the assigned machine. No per-keystroke work or network evidence resolution.

Match path (including year), stem, task binding, request where present, run, state and relevant content before enabling an action. `show` resolves by stem and can refuse ambiguity. The walk may temporarily reuse last readable facts during indexing. Cache and CLI disagreement warrants a refresh, never silent retargeting. Compare the live row, view, cursor target, open copies, block identity, winner and result again on submit and after asynchronous prompts before the first write. Invalidate on metadata changes including a same-state redo or late correction. Track per-open request IDs, ignore late replies and retain focus and drafts. The CLI and editor write independently. These checks catch visible local changes. Another machine may still be syncing.

A stable nonmatch follows the normal path, including running and already answered runs. With no Ledger Tools, preserve legacy behavior. With only the old boolean API and a known match, consume and give a useful update/open-card hint. For a recognized link still indexing, pause this gesture briefly and offer Retry, without creating a new lane. Invalid configuration or permanently missing notes remain outside REVIEW under today's rules. Once a card claims the gesture, failure to load or render must never fall through to completion. Where the CLI is unavailable, retain local information and note navigation. For intact local identity provide a deliberate task-only action. Suppress unsupported agent writes.

Read `evidence_reported`, `evidence_items`, `no_evidence` and sparse `evidence_links` by **zero-based index**. Do not zip the lists, autolink raw text or turn a reference into a guessed URL. Agent-authored strings stay text nodes. Only explicitly activated, validated `linked` and `linked_other` destinations get Open. Keep `unverified` and `current` clearly qualified and copy-only here. `missing` stays plain. Show destination host and project before opening. Keep `report_artifact` inert.

A subtle code distinction matters. Bob's writer in `cli.rs::validate_evidence_url` enforces the configured HTTPS allowlist, while `note.rs::parse_evidence_item` recognizes stored suffixes with fewer checks. For clickable actions add a small read-side validation result using Bob's existing validator and current policy. An older CLI without that signal gets copy and Open note only. No HTML, Markdown execution, remote previews, auto-copy, raw feedback logs or hidden transcript reads.

### 4. Accept only by deliberate choice, after the task is durably Done

Calling today's `bob agents accept` instead of continuing the gesture changes Gmail, recurrence, embedded close scope and the editor's post-close behavior. Calling it blindly **after** the gesture can close a reopened task, act on a changed binding or write underneath an unsaved editor. A matching `--expect-state review` alone cannot detect a different return in the same state.

I would add a narrow optional Bob contract for this action. These names are proposals.

1. Return a capability and an opaque review revision from `show`, covering the exact note, generation, binding, state, supersession, pending feedback, visibility and reviewed contents. Reuse that precondition for feedback from this view. Check eligibility again on Send. On an older CLI, keep the regular card available for feedback through its existing state check. Check the same identity before treating a replay as success.
2. Add a guarded `--after-close` mode to the existing human-only accept verb, carrying the expected task locator and requiring the review revision. Under Bob's lock, verify the same note and generation, no pending redo, replacement or queued task change, unique backlink and current **Done** row, and the existing applicable restrictions. This mode can update only the agent note and its timeline. It must never invoke task completion. Return a typed conflict on drift. Preserve the existing unguarded command's semantics for other callers.
3. The cycler first executes the requested task close and obtains proof the intended root is Done in the saved note, with agreeing open views. Only then attempt the guarded acknowledgment once. Use the same confirmation data for the original return, never a refreshed token obtained silently after closing. Keep the walk outcome tied to the real task write, even if acknowledgment fails. Report “Task closed · Run still in Review” on confirmed refusal or “Task closed · Check acceptance” on an uncertain response. Retry only the guarded acknowledgment after re-reading, never the task close. A later reopen restores the existing task and ledger behavior, without revoking an acceptance or relaunching work.

Ship the reading and normal close independently if this extension trails the plugin. Hide the combined choice until supported. Keep the standard card’s gate and feedback paths available according to their existing settings. If the user has already selected it and support disappears, stop before writing when possible. Never silently substitute the older accept verb. SASE and sase-bob already understand the resulting note states.

## Critique and trade-offs

| Approach | Strength | Trade-off |
| --- | --- | --- |
| Improve only the `]a` toast or show a receipt after close | No extra key | The toast already shows age and a reason or summary. It misses direct editor use and gives no chance to inspect evidence before closing. |
| Bind Ctrl+Enter directly to Open agent card | Smallest patch | Wrong winner on some lines. Enter can be disabled by configuration or invoke the other writer. |
| New reviewer with live SASE queries, logs and a diff browser | Deep inspection | Duplicates the reader, gateway and bridge. A machine outage would affect a local decision. |
| Existing Agent Card in Finish task mode | One new decision in the normal gesture. Local and reusable. | Requires careful focus, invalidation and an extra press. A guarded acknowledgment adds CLI work only for users who want it. This is my choice. |

**Requirements I would change or make explicit**

- Interpret REVIEW as the waiting eye on the target row. Include explicit selected Task Links. Keep other lanes and automatic child closes unchanged.
- Treat Enter as permission to **continue** the managed close on a complete result. Never make it a universal approval. Retain every existing downstream veto and keep partial, thin and failed work actionable.
- Preserve user control over agent settlement. Add an unchecked acceptance option for supported dispatch returns and leave old records alone.
- Treat runtime as secondary, recorded wall time. Defer active compute, costs, full transcripts, new gate controls and any historical repair.

## How to verify the design

Start with the shared `tests/fixtures/walks/review-lane.json` L1–L12 and `agent-attention.json` A1–A16 in bob-cli. Include L8 versus L10 for visibility, A5/A16 for winning links, A7 for a shared note and A15 for exact paths. Extend the live plugin harness in `scripts/test-ledger-tools-review-lane.cjs`, `test-ledger-tools-agent-card.cjs` and `test-task-status-cycler-ctrl-enter.cjs`. Exercise the following cases in fixture vaults.

| Scenario | Required observation |
| --- | --- |
| Vim and editor command, chip display off, ordinary direct task, selected link, `]a` and `]s` | Same return as the eye. Zero task or agent changes on open or dismissal. Fresh Enter closes exactly once where eligible. Only a qualifying `]s` landing advances. |
| Hold the chord, press Enter while loading, Tab to evidence or History, compose text, send feedback, dismiss a nested reader | No accidental close, approval or double submission. Focus returns to the right layer. Feedback survives errors. |
| Rebind, move, edit title, change active split, redo in the same state, late failed-to-review correction, unload or delayed reads | No stale close or agent action, no leaked busy state. Next gesture works. |
| Mail, question, recurrence, planned Took, successor pin, parent with embed, link under open Pomodoro, same-day reopen | Original prompts and vetoes still work. No timer prefill from runtime. Cancelled link never completes its parent. No acceptance on veto or child-only success. |
| Actions off, manual bind, offline gateway, older CLI, invalid timestamps, mixed evidence indices, HTML-like text, forged suffix | Honest fallback, no unexpected action or external navigation. Test light, dark, forced colors, narrow layout and keyboard only. |
| Combined action interrupted between writes, already accepted, queued edit or reopened task | Guarded retry cannot write any task, repeat a close or accept a replacement. Observe the bridge's next reaction without changing its rules. |

In a short trial of 20 reviews, record only counts of ordinary closes, evidence opens, requests for changes, intentional acceptance, immediate reopens and exits to find missing information. Check that Bryan can name the result, the check, and exactly what Enter will change from the first screen. Any unintended completion or approval is a release blocker. If most reviews require opening the note, improve the evidence presentation before adding more commands.

For implementers, use new ordered source fragments in bob-plugins. The existing `160` and `271l` are already 990 and 946 lines against the 1,000-line ceiling. Update the plugin API, Agent Card and cycler references together.

Preserve the close and navigation rules in `decisions:review-is-read-from-the-agent`, `decisions:agent-walk-counts-waiting-tasks`, `decisions:answering-advances-the-walk`, `decisions:ctrl-enter-leaves-pre`, `decisions:successor-jump-parks-the-walk`, `decisions:unblocked-tasks-are-offered`, `decisions:closing-a-planned-task-asks-how-long-it-took`, `decisions:questions-file-before-done`, `decisions:question-answers-file-under-their-root`, `decisions:bob-owns-recurring-occurrence-spawn` and `decisions:q-and-ctrl-bracket-mirror-esc`. Machine choice follows `decisions:machine-owns-agent-request`. Host attribution follows SASE's `decisions:host-owned-completion` and `decisions:project-labels-never-keys`.

This is a design study based on source, fixtures, project decisions, published interaction guidance and read-only aggregate queries. The wireframes are illustrative. I did not exercise an Obsidian build, benchmark the proposed interaction or change any application, vault or bead state.

## Recommended solution

Give Ctrl+Enter a **Finish task** view of the existing Agent Card on the row Bryan already sees in REVIEW. Put the result, check and first three evidence items in reading order, with a quiet host and timing line. **Ctrl+Enter → Enter** should finish the ordinary case through Bob's existing close path. Let exceptions lead with what needs Bryan's attention. Keep acceptance a separate, explicit choice protected by a note-only operation. This gives Bryan a fast way to see the work and preserves his control over both the task and the agent.
