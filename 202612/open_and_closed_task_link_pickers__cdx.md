# Open first, Closed on request

**Design research for `bob.md#^links-closed-tasks` · cdx · 21 December 2026**

**Ship the two-way switch.** Type a fragment once, press **⌘X** to find closed tasks with the same fragment, and press it again to get your place back. No match is a perfectly good answer. A miss should leave the scope unchanged.

The payoff is substantial. In one sample of Bryan’s vault, **6,059 of 6,727** task-link candidates belonged to history. A search for `picker` in the combined catalog placed the first open match **sixth**. This is a problem even when the ranking algorithm works exactly as designed.

There are two catches. Capture already teaches ⌘X in two pickers but still brings back history automatically in several places. And enabling the shortcut everywhere without changing Bob would give **Linked From** a Closed view with thousands of rows and **zero usable choices**. The key change is to filter eligible candidates before ranking or limiting the visible list.

For the decision, see the [design](#what-it-should-feel-like), [scope](#scope-and-explicit-changes-to-the-brief) and [recommendation](#critique-and-recommended-solution). The [measurements](#what-i-measured) and [implementation notes](#where-to-implement-it) explain the trade-offs.

## What it should feel like

Imagine referencing a previous widget launch while planning the next one. These are illustrative rows, adapted from the existing Obsidian ranking test in `scripts/test-navigation-relation-stage-render.cjs`. The caret and the query stay put.

```text
  Links to · Plan the release                      Open
  ─────────────────────────────────────────────────────
  Search   widget│                      ⌘X Show Closed

  RESULTS
  › ○  Polish the widget                  launch  ^polish

  ↵ Link     ⌃↵ Add label     ⇥ Mark     ~ Flip     esc
```

Press **⌘X** once. The matching historical task moves into reach without another search.

```text
  Links to · Plan the release                    Closed
  ─────────────────────────────────────────────────────
  Search   widget│                        ⌘X Show Open

  RESULTS
  › ✓  Widget launch                      launch  ^launch
    ⊘  Widget experiment           Archived  labs  ^trial

  ↵ Link     ⌃↵ Add label     ⇥ Mark     ~ Flip     esc
```

A miss is the most important teaching moment. Leave the list open and keep its height stable enough to read the hint.

```text
  Link to task                                     Open
  ─────────────────────────────────────────────────────
  Search   zanzibar│                    ⌘X Show Closed

  No open tasks match “zanzibar”.
```

### Visual contract

- Put **Open** or **Closed** beside the title, in the existing secondary type. Put one quiet action on the trailing edge of the search area, with a keycap followed by **Show Closed** or **Show Open**. Align it in the same place in both states. A short band can keep them together on one line, e.g. `LINK · Tasks · Open                  ⌘X Show Closed`. Move the existing Mac footer hint here, leaving the footer free for the selected row’s actions. On narrow cards shorten the owner or locator first. Keep the state and the verb visible.
- Use the existing accent for the focused row, a subtle border for the keycap, and normal text contrast for task titles. Reuse outcome glyphs and accessible names **Done** and **Cancelled**. An archived row can say **Archived** alongside its actual outcome. No strike-through on selectable history. Reserve disabled styling and the explanation line for a real refusal. Keep the result order native to each surface. Where Bob already sends close dates and minutes, use them as quiet trailing metadata.
- Make the hint itself a focus-safe button outside the results list. It invokes the same switch, never becomes a synthetic result, and remains usable without a hardware keyboard. Use an ordinary action button with a changing accessible name. Announce e.g. “Closed tasks, 2 matches” once when results settle. Keep focus and the active option synchronized. Use the existing live region or VoiceOver status path. Keep routine typing quiet. [W3C button guidance](https://www.w3.org/WAI/ARIA/apg/patterns/button/) and [search status guidance](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html) support these choices.
- Count matches **within the applied scope**, separately from existing links. A history count from Bob is catalog-wide. It cannot tell you whether a particular query has a single historical match. Skip the speculative “N more in Closed” prompt and the request needed to populate it.

## Scope and explicit changes to the brief

I read the task and its children via `bob query`. It asks for an open-only default, a closed-only alternate and a common gesture and hint in Obsidian and Capture. The anchor suggests Links, but the requirement explicitly extends to similar surfaces. I would apply it to **Bob task pickers where choosing history can do something useful**.

| Surface | Recommendation | Important boundary |
| --- | --- | --- |
| Obsidian Task Card **Links to** and **Linked from** | Both get the switch, including `l` / `⇧L`, L chords, Space on relation lines, chip ＋, and counted Links to | Preserve the direction, single-owner limits, Event Task rules, conversions and label effects. |
| Obsidian editor `((` and **Link a task here** | Same switch in the ordinary Task Wikilink Picker | A dedicated sub-bullet under an open Pomodoro still only takes open work. No switch there or in the per-note `^^` picker. |
| Obsidian prompt `((` | Apply once in the shared tasks mode of the LINK band | Covers Work and other reasons, successor cancel text and eligible Record Card fields. Keep the note band, NAME and host shortcuts independent. |
| Mac Capture `((` and `/` Go To Tasks | Retain ⌘X, use **Closed** consistently and remove implicit history | `/` navigates. Preserve its own open catalog and its own closed catalog. |
| Mac `~`, `~~`, and the `=` alias | Switch in both directions, subject to the Linked From fix below | The label card remains a label search. Flipping direction changes which task will own the link. |
| Mac `&` Depends On | Switch because Capture already supports recording a satisfied prerequisite | Show “Already satisfied · won’t block” for a closed prerequisite. Do not broaden Obsidian’s open-only Depends On suggestions or either Blocks picker. |
| Mac Pull-In reason `((` | Give its separate LINK band the same switch | Only while choosing a task. Keep `[[`, NAME, recall and offer verdicts intact. |

**Adjustments I would make**

1. **Explicit action, with an equivalent button.** A literal keyboard-only requirement would strand pointer and touch users. Filter mode is transient, scoped to this picker. No global preference, inferred mode from query text, automatic fallback, or “All” state.
2. **Respect Cut.** Use exact Command-X on macOS, platform Ctrl+X on non-Mac desktop Obsidian. Claim it only in the focused, eligible task list with a collapsed text selection. A selected span in the active field gets native Cut. The highlighted task is a different kind of selection. Hide the keycap while it would cut, keeping the button. An underlying selection that seeded “Link a task here” is irrelevant. Leave marked text, IME composition, extra modifiers and unrelated editors alone. Consume repeats of a toggle. If the first key-down was Cut, leave its repeats native until key-up. Never turn a held Cut into a toggle. [Apple](https://support.apple.com/en-us/102650) and [Microsoft](https://support.microsoft.com/en-us/accessibility/windows/keyboard-shortcuts-in-windows) define those Cut gestures. The [W3C combobox guidance](https://www.w3.org/WAI/ARIA/apg/patterns/combobox/) explains the risk of stealing editing keys.
3. **Keep relational context recoverable.** Scope the known task rows of CURRENT as well as RESULTS in the two relation pickers. In Open, show e.g. `CURRENT · 2 open · 1 closed` with only the two open names. In Closed, reveal the closed one in its original order. Keep unavailable or unresolved references in a small, separate repair group, with no guessed status. Preserve the complete backing set for deduplication, totals, mirrors, mentions and explicit clear-all commands. The card outside the picker, stored LINKS, rendered chips, task descriptions and logs stay intact. A closed owner can still open the picker.
4. **Keep action-only pickers narrow.** No new way to plan, block, complete, parent, transfer or reopen a closed task. Keep `:`, `^`, `+`, `!`, `*`, Pomodoro linking and successor offers under their existing eligibility rules. Keep `//` as the Notes/Archive switch, exact addresses such as `@route^id`, generic `[[` block search, shell completion and Similar tasks unchanged. The last one intentionally checks recent closed duplicates under `decisions:similar-tasks-are-a-settled-heads-up`.

## What I measured

I inspected bob-cli `caaddf0b7`, bob-plugins `b524bc36d`, and bob-mac-capture `e706c6413`. I used the installed `bob 0.10.0+116.g12682e3` for read-only completion probes and dry runs in an isolated fixture. The completion, task wikilink and dependency catalog sources matched the checkout in a Git diff. I did not operate live Obsidian or the Mac panel. The UI findings below come from source and tests. The vault is live, so counts changed slightly between runs.

### How much work is history?

One sweep of `bob capture-complete -a -f json`, with the UTF-8 cursor at the end of the indicated input. A disabled row has `disabled_reason`. A row needing an ID may require another explicit action.

| Input | Open rows with `-O` | Closed rows with `-C` | Disabled in Closed | JSON bytes, Open → Closed |
| --- | ---: | ---: | ---: | ---: |
| `((` | 668 | 6,059 | 2,432 | 310,871 → 3,191,195 |
| `Plan @bob+links-closed-tasks ~` | 668 | 6,059 | 2,432 | 284,685 → 2,756,730 |
| Same owner, `~~` | 668 | 5,308 | **5,308** | 285,140 → 2,379,959 |
| Same owner, `&` | 668 | 6,059 | 0 | 284,693 → 2,632,702 |
| `((` with `-L -T -S bob.md` | 668 | 6,059 | 2,432 | 311,583 → 3,191,195 |

The unflagged `((` response was 3,363,538 bytes. Of the closed rows, 3,526 already had an insertable link and **101** more needed an ID without reporting a disabled reason. History has real value. The relevant question is when to ask for it.

I also tried deliberately chosen search terms in the mixed catalog. Of the first ten results, history occupied 2 slots for `links`, 5 for `picker`, 6 for `capture`, all 10 for `archive`, and 0 for `task`. These examples show interference. Actual use frequency remains unknown. An automatic fallback only on zero matches would fail to help a user seeking history for **any** of those fragments, since each has open matches too.

### The Linked From discrepancy

In `src/native/capture_complete/candidates.rs`, `relation_picker_order` admits a reverse source if it is editable and open **or** read-only. The later `-C` filter removes open rows outside archives. What remains is read-only. The broad `omitted_closed_tasks` value was 6,059 even though the reverse result had only 5,308 rows. Source code and measurements agree.

I tested whether this is a necessary write restriction. In a temporary vault with the Tasks filter `#task`, I put an open `^owner` in `mac_inbox.md`, Done `^zanzibar` and Cancelled `^old` in `other.md`, and Done `^green` in `done/archive.md`. The following commands reproduce the decisive cases with `$fixture` set to the test vault path and the rest of its catalog free of “zanzibar” matches.

```sh
bob capture-complete -b "$fixture" -f json -O -c 14 -- 'See ((zanzibar'
bob capture-complete -b "$fixture" -f json -C -c 14 -- 'See ((zanzibar'
bob capture-complete -b "$fixture" -f json -C -c 32 -- 'Plan @mac_inbox+owner ~~zanzibar'
bob capture -b "$fixture" -d -- '@mac_inbox+owner ~~other:zanzibar'
bob capture -b "$fixture" -d -- '@mac_inbox+owner ~~other:old'
bob capture -b "$fixture" -d -- '@mac_inbox+owner ~~done/archive:green'
```

The first two returned zero and one match respectively, also with `-L -T -S mac_inbox.md`. The third returned **zero**. Both editable reverse links passed dry run. The archive source was refused. This agrees with `resolve_relation_target` and `refuse_from_target_path` in `src/native/capture/relations.rs`. The missing choices are a completion issue.

**Fix only the explicit reverse history request.** For `relation_from -C`, admit Done and Cancelled tasks in editable notes before the old open-only prefilter discards them. Retain existing disabled reasons for read-only, malformed, duplicate and self rows. Prioritize usable sources over the large read-only tail for equal scores. For an empty query, initially show usable rows and summarize read-only ones. With a specific query, keep matching disabled rows discoverable with their reason. If all matches are disabled, say “No editable closed sources” and explain why. Leave the flagless contract and `-O` alone. This makes an existing typed operation discoverable. It grants no new write authority.

One more fixture matters. An unchecked task under `done/archive.md` came back in `-C` with **`group: "open"`**, whereas `team/done/not-archive.md` stayed live. A bare `/` had three open candidates and `/ -C` three terminal rows, excluding the unchecked archive. `*` returned the same four open choices under both flags. Never infer the scope from a group title, a missing close date or the mere presence of a history option.

## Interaction rules worth testing

| Event | Result |
| --- | --- |
| New invocation | Open, even if the last invocation ended Closed. Preserve the host’s ordinary initial selection behavior. |
| Press ⌘X or activate the button | Change only the requested scope. Preserve exact query, caret, owner, direction, draft, trigger and replacement span. No undo entry. Restore the last still-valid selection and scroll position for this query in that scope, using identity. Otherwise focus the first usable new result. |
| CURRENT exists | Keep each action explicit. On a scope change never land automatically on an unlink, remove-source or mention action. If a saved selection was a CURRENT row, restore its scroll position only. If only CURRENT remains, require deliberate navigation to it. Never reinterpret a missing RESULT as row zero. |
| Tab marks exist | Refuse the switch with “Apply or unmark 2 tasks to switch”. Keep every mark. Do not commit invisible choices or silently erase work. Disarm pending conversion or destructive confirmations on a successful switch. |
| Flip direction | Preserve filter and scope within the same relation session. Recompute the other direction’s candidates, label verdicts and bounds. If the other direction lacks Closed on an older Bob, announce a return to Open. Keep counted-session refusal and existing flip rules, including mark clearing on a direction flip and Mac’s fast `==` escape. |
| Back out of naming or a label | Return to the same scope, query and row if valid. A collapsed picker chip restored for the same live token remembers its scope. A new token starts Open. Clearing a query keeps the current scope. Esc never secretly toggles scope. |
| No matches | Keep the switch reachable. In a full picker Enter, Tab and modified accept keys have no write, submission or navigation target. A prompt band can keep its existing Enter-to-dismiss and Tab passthrough rules, consuming the dismissal before the outer form can save. A miss never triggers a history request. |
| Request pending | Keep the applied scope and old rows visible with “Loading closed tasks…” and a busy state. Temporarily disable row activation by keyboard and pointer. The switch stays active. A second press cancels the intent and can immediately restore the still-valid applied view. |
| Failure, cancellation or stale response | Only the latest valid result can replace the list. On failure revert the requested scope, retain the query and previous valid rows, and show “Couldn’t load closed tasks · ⌘X Retry”. If the draft or identity changed, discard stale authorization completely. |

These rules preserve the existing key hierarchy in `decisions:q-and-ctrl-bracket-mirror-esc`, the direction behavior in `decisions:relation-equals-alias-and-flips`, and stable selection in `decisions:relation-card-tab-accepts-ctrl-d-hides`. They keep the user in control of what Enter will do even if a result changes mid-gesture.

## Where to implement it

### Bob CLI owns membership and permission

Use **Open** for open statuses outside root `done/` and **Closed** for Bob’s closed or archived history eligible for the action. Preserve Blocked and Next as open via status type, and `#hide` as an independent ranking rule. Keep the archive exception visibly labelled, even for an unusual unchecked archived row. The authoritative functions are `group_for`, `is_closed_or_archived` and `order_closed_for_picker` in `src/native/capture_dependency_tasks.rs`, plus `done_archive::is_archive_path`. The `/` implementation in `capture_complete/candidates.rs` deliberately uses a narrower routable open catalog and actual terminal statuses for Closed. Preserve it.

| Request | Open | Closed | Query and rank |
| --- | --- | --- | --- |
| `wikilink_task`, also `-L -T` | `-O` | `-C` | For a local full list request at opener start + 2 bytes. Retain the original token’s range, especially across spaces. |
| `task_dependency`, `relation_to`, `relation_from` | `-O` | `-C` | Request full list at replacement start. Keep Bob’s owner, tie annotations, direction, disabled reasons and replacement. |
| `task_goto` | ordinary `/` | `-C` | Use the existing Go To index and targeting. |

The flags are mutually exclusive. Keep unflagged mixed results for callers that request them today. No new grammar, task field, global shortcut, vault migration or generic search service is needed. Preserve existing relevance order **inside** each set, including newest valid close date and minute as applicable for `/` and `((` (`decisions:task-lines-carry-birth-and-close-minutes`). Keep dependency history inert under `decisions:task-deps-are-depends-on-links`.

Two safeguards need explicit attention.

- **Version skew.** A Mac talking to an old Bob can receive mixed results after `BobProcessClient` retries without `--open-first`. Project only positively known open rows from those typed candidates using their status type and exact archive boundary, or withhold ambiguous rows and show an update hint. Never label a mixed response Open or Closed. For `~~` expose an optional capability on the scoped Open response, e.g. `supports_closed_sources: true`, so a new client can explain “Update bob to find closed sources” before offering a useless list on older versions. Keep disabled/read-only safeguards even with that capability. Older clients retain their old automatic fallback until updated. If rollout must prevent an old client from automatically surfacing the new reverse rows, negotiate that behavior explicitly before expanding the result.
- **ID-less rows.** The Mac relation prompt hardcodes `dependencyAllowClosed = false` (`CapturePanelModel.swift`, around 22385). A Closed list could offer an ID and then fail. Pass the same deliberate Done/Cancelled opt-in used by the wikilink prompt **only** for eligible, revalidated relation choices. Reuse `capture-task-id` and its exact path, task ref and direction-specific replacements. Preserve all archive, duplicate, previous-day and subject guards particular to that action. `&` has a distinct tested archive naming path in `tests/cli/capture/complete_dependency.rs`. Do not generalize that exception. Opening or switching a list never assigns an ID.

### Obsidian shares one rule across three presentations

Work in **bob-plugins** source fragments. Keep the full index for identity resolution. Filter eligible rows **before** scoring, grouping, counts, windowing, “more”, selection and hit testing. Hiding DOM rows after ranking can leave an invisible task selected and a visible result outside the cap.

1. **Task Card.** In `plugins/bob-navigation-hotkeys/src/304-relation-stage-view.js`, thread the same scope through `planRelationStageItemsFromVault`, `planRelationStageView` and `planLinkedFromStageView`. The reverse path already admits closed editable non-daily sources. Preserve exclusions and `304a`’s empty-query meeting policy. Build dedupe keys from **all** current edges before projecting CURRENT. Preserve the original authored order and keep a usable result reachable even when CURRENT fills the current row cap. Store mode with the modal in `426-picker-relation-stage.js`, supply it to every refresh including `400` and `427`, and update `305` / `426b` copy and `450-picker-keydown.js`. Refreshes of incoming mentions or Pomodoro badges must never reset mode. Use a key that distinguishes an existing edge from an add candidate.
2. **Editor.** In `plugins/block-id-prompt/src/087-task-wikilink-picker-modal.js`, include scope in saved picker state and handle the local shortcut. In `088-task-wikilink-picker-view.js`, project the input to `buildTaskWikilinkPickerPlan` before `taskWikilinkSelectableRows`. Reuse `row.open` from `031` and `isDoneArchivePath` from `005`. Preserve Pomodoro-specific guards and raised rows. Update the visible count, live status, selection, row budget and empty text together.
3. **Prompts.** The separate `api.taskLinks` session in `132-plugin-task-links-api.js` has a fast rank cache. Offer a feature-detectable scoped method alongside v1 `rank(query)`, or partition its complete, ranked rows before the band slices them. Key any scoped result cache by scope **and** query, index revision and subject guards. Keep term-tier offsets aligned with the original snapshot. In nav’s `189e-prose-task-mode.js`, handle the switch before its Meta-key early return, only in list mode. Update `189c` / `189d` for the hint and announcement. A v1 fallback can project full rows by the supplied history group and archive path. A missing plugin still leaves literal text.

### Mac Capture shares the state machine, with a separate prompt adapter

- Extend `CaptureCore/CapturePickerPresentation.swift`’s `supportsClosedTaskScope` to the explicit allowlist above. In `CaptureKeyCommandRouter.swift` replace the independent source test near 1787 with the same eligibility rule. Check the focused field editor’s selection and marked text. Distinguish a zero-match list from a deliberately unselected ordinary picker. The present no-selection Return path can return `.submit`. Guard click and modified acceptance too.
- **Delete the automatic merge.** In `Sources/BobMacCapture/CapturePanelModel.swift` remove `loadClosedTaskHistoryIfNeeded` near 15090, its scheduling and merge-only state. Today it unions candidates after a miss and keeps them as the filter broadens. Reuse `CaptureClosedTaskScopeState`’s requested/applied scopes, session UUID and generation. Route Open, Closed, chip reopen, partial snapshots, direction flips and naming/label returns through the same scoped request and presentation logic. At 15330 returning to Open requests `-O` only for wikilinks. The generic chip refetch near 17846 can also request a mixed list.
- **Keep the correct index.** `taskCatalogIndex` near 13816 falls through to `.taskLink`. Merely enabling more sources would build the wrong presentation. Use `dependencyPickerIndex` with its direction and preserve `dependencyOwner` for the relation and prerequisite paths, including chip restores. Preserve marker bounds, query, warnings and authorization through `applyClosedTaskScopeSnapshot`. Apply the latest text filter to the arriving list. Reject replies from a different Bob executable, draft, session, context, direction, opener, range or request generation. Stamp background presentation results too.
- **Pull-In reasons.** `schedulePullInLinkFetch` near 9780 currently sends `-L -T` and optional source note without scope. Add scope to `PullInLinkState`, its generation checks, the separate `pullInLinkCommand` and `CapturePullInLinkBand`. Let Bob identify the active token. Keep the caret-based request for the band so Bob owns the exact edit. Use `-O` by default and `-C` only for the explicitly switched task token. Reset on leaving that token. Preserve the narrow `--task-links` fallback, naming and UTF-8/UTF-16 conversions. Never bind a second global listener.

## Cost and rollout

The common case should get simpler. Typing a miss, deleting a character, scrolling and repainting must start **zero** history requests. In the full Mac picker, refilter a validated snapshot locally. Fetch history once when explicitly requested. Retain the validated Open set for a quick return within this session, then release it. Invalidate on changed owner, direction, draft, Bob identity or vault revision. The reason band can keep its debounced Bob request per settled edit, scoped to the active token. Do not add a second scan or eagerly load both lists.

This distinction matters. With one warm-up and five sequential samples per command on this Linux host, median subprocess wall times including stdout were about 190/224 ms for `((`, 355/393 ms for `~` and 357/383 ms for `~~` (Open/Closed). These timings exclude UI work and cannot certify Mac performance. The CLI’s open-first path still discovers the full dependency catalog. It cuts transfer size, without guaranteeing proportional compute savings.

**A pre-existing budget issue needs attention.** The 310,871-byte Open response exceeds the project's 300 KB target even at 1,024 bytes per KB. Retest with `scripts/dev/bench_capture` and Mac `Scripts/capture-perf-report`. Follow `decisions:capture-keystrokes-have-latency-budgets` and `decisions:mac-capture-is-a-thin-client` for the before/after comparison, including first open ≤100 ms p95, local filter ≤16 ms, one latest-wins process per lane, and the 20% regression guard. Measure cold history swaps separately, from key-down to safely actionable results. Avoid a background fetch disguised as better initial latency.

If confirmed, my first size experiment would be a **negotiated compact response** for Mac. In a second 310,411-byte sample, removing only empty `block_id_suggestions` and false `hidden` members would save 19,811 bytes, yielding 290,600 bytes. Swift already defaults those two absent fields in `CaptureModels.swift`. Verify decoded equality, growth headroom and the applicable protocol gate. Do not silently remove required fields from existing JSON or truncate candidates. Treat any actual contract break as such. This experiment is separate from the scope semantics.

### Verification and release sequence

1. **Bob first.** Codify the eight-row fixture (three open at home, two terminal at home, two archived including the unchecked row, one nested live path), then add the reverse-link cases above. Extend `src/native/capture_complete/tests/relations.rs` beyond checking that history is nonempty. Assert a usable editable closed source, an independently refused archive source, complete candidate identity sets, mutually exclusive flags, and no regression in unflagged JSON. Cover dates, undated cancellations, hidden/blocked rows, `-L -T`, Unicode cursor positions, a no-match query and a task that changes status before acceptance. Keep direct dry runs aligned with the picker.
2. **Obsidian.** Replace the mixed-ranking expectation in `docs/task-relations.md` LG24 and in `scripts/test-navigation-relation-stage-render.cjs`. Use the same “Polish the widget” versus “Widget launch” example in both directions. Extend `test-navigation-relation-links-stage.cjs`, the Task Wikilink view/runtime tests, `test-block-id-prompt-task-links-api.cjs` and `test-navigation-prose-task-band.cjs`. Check late indexing, a window full of wrong-scope hits, marks, alias/ID return, mention and unresolved CURRENT rows, and LG25–29 daily exceptions. Build from fragments and check generated entrypoints. Test the editor, a reason field and a Record Card on a narrow window as well as desktop.
3. **Mac.** Replace `testOpenFirstLoadsClosedHistoryOnlyAfterAnOpenFilterMissAndMergesOnce` in `CaptureCompletionSnapshotPanelTests.swift` and `testAnOpenFilterMissStillLoadsCompletedHistory` plus the post-NAME merged-count assertion in `CaptureWikilinkTaskPanelTests.swift`. Check exact process arguments and request counts, including chip restoration and Pull-In. Delay Closed, type, press ⌘X again, flip direction, dismiss and reopen the same token. Force a failed fetch and an old executable. Verify there is no stale accept, empty-list submit, accidental Cut, or repeated verdict. Run portable checks, compile and test the macOS targets and verify the exact pushed SHA with macOS CI.
4. **Review the experience.** In both clients, try the same open/closed pair, a history-only term and nonsense. Without instruction, can the user see which list is active, find the older task in one gesture, then return without retyping? Check light and dark themes, text scaling, VoiceOver, native Cut, IME, key repeat and pointer-only use. Toggling alone must leave notes, draft, selection range, clipboard and undo stack unchanged. A new picker must always start Open.
5. **Update the contracts together.** In bob-cli, revise `docs/capture.md` around 3328 and 12345 and the relation gesture vectors. In bob-plugins, update `docs/task-relations.md`, `docs/block-id-prompt.md` and the shared API reference. In Mac Capture, replace the automatic fallback instructions in `docs/wikilink-completion.md` and `docs/protocol.md`. Ship the CLI capability before relying on it. Test a mixed-version installation.

## Critique and recommended solution

The price of a strict filter is one extra gesture for history and a potential false impression that an old task is missing. A visible, reversible action on **every** eligible search, including zero results, earns that gesture. Ranking open tasks first would still make history compete for space. Loading it automatically on a miss changes what Enter can do while the user is typing. A third Mixed state or a sticky preference would make the first press and the next invocation harder to predict. A separate history dialog would throw away useful query context.

**I recommend two exclusive, session-local views with a visible ⌘X Show Closed / Show Open action.** Start in Open. Keep the query, keep the user’s place and keep Cut working. Fix reverse-source eligibility and ID naming before exposing Closed in Linked From. Reuse Bob’s scoped responses, Obsidian’s existing task indexes and Capture’s requested/applied state. The defining acceptance test is simple. Type a term that matches only a closed task, wait as long as you like, then press ⌘X. That deliberate action should reveal the first historical result. The next press should return to the same empty Open search.
