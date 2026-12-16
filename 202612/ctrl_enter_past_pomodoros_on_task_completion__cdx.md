# Ctrl+Enter and the five minutes I forgot to start

**Design research · cdx · 16 December 2026**

**Task** `bob.md#^ctrl-enter-creates-past-poms` · Obsidian and Bob Mac Capture

**Build it. Make a past Pomodoro an explicit part of finishing one task.** In the common case, press Ctrl+Enter, then **1 ↵** to log five minutes and finish. **↵** alone keeps the usual completion. **Esc** leaves the task open. Show exactly where those minutes will land before a write.

The strongest case is small work done between timers. The weakest is closing a task already attached to a running timer. A link proves an intention to work on something. It tells us neither when it happened nor whether the clock already counted it. That distinction should drive both the interaction and the write.

## What the ledger suggests

I read the task and its four child bullets via `bob query`. I also sampled the 15 calendar dates from December 1 through 15, using read-only `bob capture-pomodoros --all -f json` with each date selected via `BOB_NOW`, and `bob gaps list -D <date> -f json`. Only aggregate counts are included.

| Observation | Design implication |
|---|---|
| 287 completed rows with ranges, all endpoints on five-minute boundaries. One zero-length row. Of 286 positive sessions, 120 lasted 5 minutes, 54 lasted 10 and 27 lasted 25. | Preserve the grid. Put 5 and 10 first. Five minutes is the mode, ten the median. |
| Of 252 Worked sessions, 120 lasted 5 minutes. Of 34 off-clock sessions, none lasted 5 minutes and 14 lasted 15. | Show the clock and make 15 equally easy to reach. Avoid a learned duration that surprises the user. |
| 103 of 176 closed gaps had a Gap Note. Of the remaining 73, 33 lasted 5 minutes and 22 lasted 10. | A small unannotated gap is common. A large empty-looking gap may already have an explanation. Surface that explanation before filling it. |
| 40 completed rows had multiple children, across 14 of 15 days. | Protect unrelated bullets. Child counts include notes as well as links. |

Two days had a partial-quality warning for an open past Pomodoro. Excluding both still gives 109 five-minute sessions out of 251 positive sessions. These are descriptions of the saved ledger. They cannot establish how frequently Bryan forgot to start a timer, what a particular gap meant, or how often a prompt would help.

## Where the shortcut breaks down today

I compared dry runs and real writes in **12 independent disposable vaults**, with both note contents checked on refusals. The installed executable reported `bob 0.9.1+61.gf029624`. I checked the implementation separately at bob-cli `702041dc`, bob-plugins `cd471020`, and bob-mac-capture `f9e0fe51`. The experiments describe the installed CLI. I inspected the clients in source and did not run their UIs.

The baseline fixture freezes `BOB_NOW` at 2026-11-04 09:13. An area note has two Next tasks, `^a` tagged `#off` and `^b` untagged. The daily file starts like this.

```markdown
## Pomodoros
- [x] (**0730-0800** [t:: 30m]) — PLAN
- [x] (**0830-0900** [t:: 30m]) — BUILD
    - a note
- [ ] () — MAIL
    - [[work#^b]]
    - [[work#^a]]
    - for later
```

| Input | Observed consequence |
|---|---|
| `!work:a` | Done at 09:13. The struck link moved to BUILD, the last completed row with children. No new minutes. |
| `x=1mail~0908=!2` | MAIL became a closed 09:08–09:13 off-clock row with A. B carried. **The “for later” note moved into history too.** The task had a completion date only. |
| `x=1~0908=!1 @work:a` | A fresh unnamed row recorded A. **The original unstruck A link remained under MAIL.** Appending a separate `!work:a` item produced identical note bytes because A was already Done. |
| `x=1=!2` | 09:10–09:15, both here and with only the placeholder on the day. The end rounds up. |
| `x=1~0913+=!1 @work:a` | Refused. An end pin at the exact current minute is outside the pin domain. A start pin at 09:08 works only with timed history. |
| Add a running CODE row beginning at 09:05 | Unplaced five minutes overlap and refuse. A start pin at 09:00 permits exactly 09:00–09:05. |
| Pin inside BUILD, or append a nonexistent completion to an otherwise valid recording | Refused with both original notes intact. |

The two shortcuts fail in different ways. Named `x=` owns a session and its lineup. A numeric completion defers ordinary unselected links, yet prose and authored outcomes still matter. Unnamed clock pins create an independent row. A subsequent reconcile is too late to choose the intended history reliably. Ordinary completion also has a destination policy of its own. In `src/native/task_status_hooks/structure.rs::plan_structural_changes`, both the current and fallback entries require children. An empty running row can be bypassed.

**Design consequence.** Keep the explicit task as the root of the operation. Share the time planner with `x=`. Give the completed link a specific destination during retirement. Neither manufacturing a capture string nor running two commands provides that contract.

Sources in bob-cli include `docs/capture.md` under “Recording a past Pomodoro” and “Completing tasks with '!'”, `tests/cli/capture/pomodoro_past_links.rs`, and `docs/task-instants.md` under the witness rule. See `decisions:named-clock-pins-record-their-placeholder`, `decisions:close-selections-list-explicitly` and `decisions:task-lines-carry-birth-and-close-minutes`.

## The interaction

Imagine finishing a reply at 09:13. BUILD ended at 09:00. In Obsidian the matched task opens a compact card. In Mac Capture, `!work:a` gets a quiet “↵ Choose time” hint in the existing completion preview. A normal submit opens the same choice in the panel. Return in the task picker still accepts a selection without submitting.

On entry, **No new time** is selected. The first duration key changes the card in place. Here is the state after pressing **1**.

```text
  Finish task                                         MAIL
  Reply to the editor                             ◌ Off clock

  0  No new time     [1  5m]    2  10m    3  15m    5  25m

  BUILD          09:00              09:10          09:15
  ━━━━━━━━━━━━━━━━━┛ · · · · · · · · └┄┄┄ 5m ┄┄┄┄┄┘

  ● Just finished         09:10 – 09:15       rounded +2m
  ○ After BUILD           09:00 – 09:05
  ○ Before BUILD          08:25 – 08:30       ◦ Breakfast

  ↑↓  Choose time          Esc  Cancel      ↵  Finish + 5m
```

The three rows are alternatives. The breakfast annotation is illustrative. The ribbon zooms to the selected interval and its neighbours. Occupied time uses the day ribbon's muted type colours. A thin outline marks the proposed interval, solid for Worked and dashed with `◌` for off-clock. Use the task title as the headline, tabular times, one selection ring, and the existing theme tokens. Let the shape, clock label and exact times carry the meaning without colour. Keep the footer and the Mac editor at fixed heights as the selection changes. Show three rows, then scroll, with full labels available to assistive technology.

| Gesture | Result |
|---|---|
| ↵ on entry, or 0 then ↵ | Finish as usual. “No new time” promises zero **additional** minutes. Show any ordinary ledger move Bob predicts, e.g. “Link goes to BUILD”. |
| 1–9 | Stage that many five-minute blocks. One digit replaces the previous selection. Each visible chip is clickable. Show “1–9 × 5m” in the duration group’s accessible label and tooltip. No timer, double tap or automatic commit. Use explicit `x=` for longer or more complex adjustments in the first release. |
| ↑ / ↓ or Ctrl+P / Ctrl+N | Select a placement for the chosen duration. From the initial state, moving into the list stages five minutes. A click selects the same row. Use a labelled slot radio group with normal Tab, arrow and Space behaviour. |
| ↵ after choosing | Accept the displayed interval. If more choices remain, say “Continue” and carry the choice forward. Only the final confirmation writes. |
| Esc, Ctrl+[ or q | Back one layer via the existing escape handler. From this card restore the cursor or unchanged draft. Preserve q as text in text controls. |

Swallow the opening key until key-up and ignore repeats while busy. Duration keys belong only to the focused card. Announce selection changes together, e.g. “Five minutes off clock, 09:10 to 09:15, rounded up two minutes.” In a narrow view drop the ribbon before dropping the range or action. Keep the last valid preview visible during refresh with confirmation disabled.

These choices follow [Apple’s guidance on scoped sheets](https://developer.apple.com/design/human-interface-guidelines/sheets) for one decision surface and a clear cancel path, [WAI’s dialog pattern](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/) for focus return, [radio group guidance](https://www.w3.org/WAI/ARIA/apg/patterns/radio/) for choosing one slot and [WCAG’s focus exception for single-character shortcuts](https://www.w3.org/WAI/WCAG22/Understanding/character-key-shortcuts.html). The actual Bob keys follow `decisions:q-and-ctrl-bracket-mirror-esc`.

## Requirement changes I recommend

1. **Narrow “if and only if” to an explicit Done with an untimed plan.** Reuse Today’s definition from `src/native/plan_budget/today.rs::today_links` and `capture_pomodoro_start.rs::list_queued_links`. Match the open root by resolved vault-relative path and block ID in today’s staged daily note. A dedicated direct child can be plain or embedded, including an alias. Ignore struck links, mentions, nested notes, fences, dependency and relation lines as evidence, snoozed-only rows and closed history. A task already logged earlier can still have a fresh plan. Show its last recorded time as context.
2. **Skip the extra question when the same task is in a running row.** Normal completion already has a timed home. Never end or shorten the timer. If a different task is running, an earlier free slot remains possible. Ambiguous identity, duplicate live placements, multiple running timers or malformed timing disable the recording branch with a reason. Keep normal Done available wherever already safe. Never infer eligibility from Next or Pending.
3. **Ask once for the directly chosen task.** Cover desktop Ctrl+Enter on the task and on its planned Task Link, and Mac Capture’s explicit whole-item `!note:id`. Preserve native recurring, event, PRE/POST, project lifecycle and special-row handlers. Exclude reopen, cancel, already-Done cleanup, Pomodoro close, `x=`, automatic descendants, relation effects, successor verdicts and unattended CLI use. A child closed by a tree operation receives no independent time. In a multi-item Mac draft collect explicit eligible roots in one list, initially all at zero. Allow “Finish all without new time” and replan later choices against earlier ones.
4. **Opt into minutes.** An automatic five-minute record makes the quickest completion quietly invent work. With zero selected, normal completion costs one extra Return for an eligible task. Logging five costs two extra keys. The proposed exceptions and those costs should be checked against a short personal trial.

## Which time slots to offer

Bob should return concrete options for a fixed local day, sampled minute and ledger revision. A slot means a wall-clock interval. The planned Pomodoro supplies the link, never a guessed time.

1. **Just finished.** Use the same unplaced single-member preflight as `x=N`. At 09:13 one block is [09:10, 09:15). Display the rounding, never call 09:15 “now”. I prefer the familiar rounding over a new exact-minute default because every sampled endpoint was on the grid. The trade-off is up to four minutes beyond the sampled minute. This also works on a day containing only placeholders. Allow the existing end-of-day midnight boundary, reject a start before midnight. Only preselect this slot after a digit if it fits and has no annotation or buffered event conflict.
2. **Earlier.** Use `day_span/stretch.rs::uncovered_stretches` and clock pins. For each uncovered stretch, offer the latest fitting slice ending at its far edge, then the earliest starting at its near edge. Deduplicate identical ranges. Order stretches newest first and label edges by neighbours. Include the gap before a running row. A settled 08:00–08:30 gap with a 5m choice offers 08:25–08:30 (`~0830+`) and 08:00–08:05 (`~0800`), each with one explicit block. For the open tail use the start edge and the rounded quick choice above. Before the first session, offer one explicit “Before first” end-aligned slice at the bottom. Never propose the whole midnight-to-morning stretch.
3. **Require the exact duration.** Run the same placement and overlap checks as `x=` on both clocks. Require a full fit, no cuts, no repairs, no erasure, no splitting and no shifting other rows. Touching endpoints are fine. Occupancy through now matters even for an overdue running row. Also check the proposed rounded end against future timed rows. For the quick card I would exclude conflicts with open buffered events using Bob’s existing event-span predicates. This is deliberately stricter than manual recording.
4. **Never silently jump backward.** If the quick slot fails, show “5m won’t fit here · choose an earlier time” and require selection. Show a `◦` and the relevant Gap Note excerpt on annotated rows. Require explicit selection there too. If a changed duration invalidates the chosen edge, clear the selection and explain. No fit means “No free 10m slot · try 5m or finish without time”. Disable that recording action until corrected. Leave cancellation and 0 available.
5. **Keep the accepted clock fixed.** An older gap uses a clock edge and absolute interval, never `~2` or a row index. Recheck the rounded boundary on submit. If the time would move, redisplay it and ask again. A day change invalidates the entire choice. Recompute gap metrics from the final ledger. An older fill can shrink Gap Time, while a new tail row can bracket previously uncounted time. Avoid promising a fixed reduction. Run normal Gap Note follow, covered-note retention and empty-bullet maintenance. Preserve the usual optional post-success offer for qualifying unplaced records only.

The relevant code is `src/native/capture/pomodoro_past.rs` (`compute_preflight`, `compute_pinned_preflight`, `preflight_overlaps`), `src/native/capture/event_conflict.rs`, and `docs/gap-notes.md`. The governing records include `decisions:gap-fill-tokens-pin-the-clock`, `decisions:gap-time-is-read-from-the-ledger`, `decisions:gap-notes-follow-their-stretch` and `decisions:empty-gap-bullets-track-unnoted-gaps`.

## One completion with an explicit ledger destination

For the fixture, the intended result of **1 ↵** is below. Assume the effective task type is MAIL for this illustration. The old BUILD note, the B plan and “for later” keep their homes. The struck link still counts for attribution via `session_links_from_scan` in `src/native/capture_pomodoro_start.rs`.

```markdown
- [x] (**0830-0900** [t:: 30m]) — BUILD
    - a note
- [x] (**0910-0915** [off:: 5m]) — MAIL
    - ~~[[work#^a]]~~
- [ ] () — MAIL
    - [[work#^b]]
    - for later
```

**Keep two clocks distinct.** This is a witnessed Done now with a separate work interval. Preserve ordinary completion and its eligible `[closed_at:: 2026-11-04T09:13]` stamp if confirmed at 09:13, even if the chosen interval ended at 08:30. An explicit historical `x=` completion stays date-only. Never forge the task’s close minute from the slot.

### Rust owns the change

- Add a typed optional selection to the existing explicit completion path in `src/native/capture/task_complete.rs`. Resolve eligibility **before** closing, against the staged items so far. Capture the exact occurrence, its child subtree, current clock and type facts and successor anchors. Resolve identity via the shared staged vault view. Reuse the dedicated-link parser with one prepared scan per day.
- Extract reusable time planning and closed-row filing from `pomodoro_past.rs`. Avoid invoking `record_one_member` wholesale. It resolves a session target, attaches links and runs its own close and successor pass. A new recording should use a fresh row with only the chosen task. Apply the usual `settle_closed` naming rule to that worked set and eligible labels, respecting configured types and unnamed cases. Logging must leave task type, prerequisites and schedule untouched. Stamp the final retained link’s clock via the existing close clock resolver, including inherited policy. Off-clock takes space and adds zero Worked minutes.
- Run the ordinary close once with the caller’s scope. A plain-link action must never acquire embedded-tree effects simply because the historical row now contains the link. Recover dependents and let picked successors or carried requirements use the original open slot before retirement. Extend `task_complete/retirement.rs` with a per-identity destination override. Route only the chosen dedicated occurrence and its attached detail there, retaining alias and indentation semantics, and render the canonical struck history form. Suppress its ordinary move to current/last. Strike other mentions in place where appropriate. Process other completions against the original destination set so the new row cannot become their fallback. Never bulk-move siblings. Remove only a placeholder this operation emptied. Keep old recorded spans and unrelated empty entries. File chronologically via `ledger_place::closed_insert_at` and recheck name agreement on touched open rows. Assert one new session, one historical occurrence **in it**, no remaining live copy, unchanged unrelated minutes, and no duplicate after reconciliation.
- Include the new row, true duration, clock, affected notes and shifted anchors in the same preview and final result. Bind decisions to a digest of the draft/item, day, task, original occurrence, relevant preimages, slot and consequences. Replan and compare on apply. Commit through capture’s guarded batch in `capture/commit.rs`. It rechecks inputs and attempts rollback on partial failure. A process crash can still interrupt a multi-file write. On lost acknowledgement, inspect current state before retrying. If compensation fails, report affected paths and stop. Never replay the close blindly.

This preserves `decisions:today-is-read-from-the-ledger`, `decisions:consumption-keeps-notes-and-recorded-time`, `decisions:off-clock-note-defaults-filter-by-task-type`, `decisions:open-pomodoro-names-follow-task-links` and `decisions:unblocked-tasks-are-offered`.

### Two client entry points

**Mac Capture.** Keep the draft unchanged. Add a versioned capability and optional structured field on the whole-item `task_complete` dry run. For example, Bob could return this proposal, with the actual selection sent back by opaque key using an internal choice argument. Names here are illustrative.

```json
{
  "completion_time": {
    "version": 1,
    "item": 1,
    "expect": "opaque-preview-digest",
    "default": "none",
    "options": [
      {"key": "none", "label": "No new time"},
      {"key": "opaque-slot", "blocks": 1, "minutes": 5,
       "start": "09:10", "end": "09:15", "label": "Just finished",
       "rounded_by": 2, "clock": "off_clock", "can_preselect": true}
    ]
  }
}
```

Follow `CapturePanelModel.swift`’s `submit` → move choice → `continueSubmit` pipeline. Insert time before Pull-In and inbox routing, after any move choice that changes the target. Carry it through requirement answers, jump, open/copy intent and Mail Close retries. Invalidate it on draft, executable, vault or generation changes. Mirror the positive `--require-pull-in-choice` capability check to detect newly eligible links between preview and apply. Never pass an unadvertised flag to an old binary. A real submit with missing required choices must refuse before any writes. Keep old clients and bare CLI behavior unchanged. Missing support before the gesture keeps the existing workflow. Once a time choice is made, losing support blocks submission. No suffix on `!`, interactive stdin or second mutating capture.

Use `CaptureCore/CaptureTaskCompletePresentation.swift`, the existing panel view and key router. Bob supplies allowed rows and labels. Swift renders and filters. Fetch no vault data on a digit. Compute choices only for eligible items. Deduplicate shared day context and use one latest-wins preview per lane. Benchmark before and after with `scripts/dev/bench_capture` and `Scripts/capture-perf-report`. Preserve Mac p95 limits of 100 ms for first picker open, 16 ms local filtering and 150 ms settled preview. See `decisions:mac-capture-is-a-thin-client` and `decisions:capture-keystrokes-have-latency-budgets`.

**Obsidian desktop.** Intercept the resolved root before the first mutation in Task Status Cycler’s `160-plugin-completion.js` and `161-plugin-completion-links.js`. Preserve Vim dispatch in `140-plugin-vim.js` and the mail guard. A canceled time card must count as **handled** so it cannot fall through and close the parent Pomodoro. Waiting until `130-plugin-references.js::finalizeClosedTasks` is too late. That pass follows the status write and does best-effort work.

Use the Today mirror in Ledger Tools’ `060-today.js` as a cheap candidate check. A stale cache cannot authorize a recording. Follow the desktop delegation precedent in `174b-plugin-task-relate-api.js`, Navigation’s `429b-relation-move-commit.js` and Rust’s `capture/relation_gesture.rs`. Introduce a typed adapter to the shared planner with explicit root-only versus embedded-tree scope. Plain-link Ctrl+Enter currently closes only the root. Translating every gesture into `!note:id` would expand that scope.

For a timed choice, flush pending edits, save and verify affected buffers, preview planned paths and hashes, gather existing choices, revalidate and apply once through Bob. Refuse divergent split views. Refresh by identity, skip duplicate local toggle, strike and successor passes, and land the jump or continue the walk exactly once. Release the walk lock on cancellation too. Offer guarded Undo using verified before/after images for all affected paths. Any intervening change must disable whole-operation Undo. Never imply undoing a file edit reverses mail actions. A later ordinary reopen preserves recorded time. See `decisions:answering-advances-the-walk` and `decisions:successor-jump-parks-the-walk`.

The largest cost is preserving editor semantics, including cross-note references, Tasks commands and undo. Require parity tests before enabling each scope. Unsupported cases and mobile keep their ordinary handlers. If the bridge fails after time is selected, keep the choice with Retry, Finish without new time and Cancel. Never silently downgrade. For a deliberate zero, continue the original handler exactly once.

## How I would decide whether to keep it

1. **Prove the writer first.** Freeze the fixture above. Test shared placeholders, duplicate names, nested detail, aliases, merged types, same-file edits, multiple clock policies, an overdue timer, midnight, noted gaps, a stale choice and a later batch failure. Compare dry-run and final bytes, then run reconcile twice. Check attribution, Worked, Gap Time and successor placement. Fault-inject a failed second file replacement.
2. **Test both surfaces with the same vectors.** Include ordinary and Vim commands, plain versus embedded scope, mail confirmation, declined offers, draft edits, double Return, undo after another edit, stale previews and an older executable. Verify focus, contrast, light and dark appearances and spoken time ranges. Compile the Mac targets and verify the exact-SHA macOS build before release.
3. **Try it for 20 eligible closes.** Tally timed picks, ordinary finishes, corrections and extra keypresses locally. If most prompts go unused, move the same choice behind an explicit “Finish with time” action and leave plain completion immediate. Any duplicate, accidental parent close or overwritten note blocks release regardless of usage.

## Recommended solution

Ship **one optional time choice for a planned task**, initially for straightforward explicit completions on desktop and in Mac Capture. Keep **↵** for the familiar finish, **1 ↵** for five minutes in the visible recent slot, and **Esc** for no change. Use Bob’s existing `x=` time calculations with a task-specific destination in the ordinary completion transaction. I would ship the shared Rust behavior and Mac choice first, then enable the Obsidian paths as their scope and undo tests pass. The feature earns its place if a forgotten timer takes two keys to fix and the rest of the day stays trustworthy.
