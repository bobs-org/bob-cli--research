# Command-P should filter Bob Refs by reading parent

Researcher: `grk`. Independent swarm report. Do not treat this as the synthesis.

- **Question:** How should Bob Mac Capture implement `^cmd-p-ref-key` — a Command-P prompt on the Bob Refs panel that filters the library by project — and is that the right product?
- **Evidence:** vault task `~/bob/bob.md` `^cmd-p-ref-key`; bob-mac-capture `Sources/BobMacCapture/Refs/{RefsKeyRouter,RefsPanelModel,RefsSearchBar,RefsPanelView,RefsChangeParentCardView,RefsActionsMenu}.swift`, `Sources/RefsCore/{RefsModel,RefsRanking,RefsTabsRanking,RefsReparentPresentation}.swift`, `docs/refs.md`, `docs/keyboard.md`, `docs/pickers.md`, `docs/develop/architecture.md`; bob-cli `docs/ref.md` (`bob ref list -P`, Reading Board `parent:`), `src/native/ref_library/cli.rs`, `src/native/parent_notes.rs`; live `bob ref list -R all -A -f json` (1510 rows) and `bob capture-targets -f json` (110 routes); glossary Ref Panel, Capture Panel, Project Note; `decisions:mac-capture-is-a-thin-client`, `decisions:reference-parent-is-projected-eagerly`, `decisions:bob-cli-releases-ride-a-daily-train`; `cli_rules.md`, `docs.md`.
- **Date of evidence:** 2026-12-11 (bob-cli `1fdef9b1`, bob-mac-capture `18f8b442`, live vault 1510 references / 74 parents).
- **Figures:** Mermaid CLI `@mermaid-js/mermaid-cli@12.0.0`, PDF-mirroring config, DejaVu Sans.

| Figure | Size | Fit |
| --- | --- | --- |
| Membership stack | 596.734 × 590 px | 100.0% |
| Bare Return default | 745.865 × 562 px | 87.5% |
| Picker candidate source | 470.703 × 502 px | 100.0% |

## Bottom line

**Ship the keymap. Broaden the domain from “project” to “reading parent,” and keep the work inside Bob Mac Capture.**

Command-P on Bob Refs is a good idea. The panel already has kind-scope tokens (Command-1…6), a Newest token (Command-0), and a Tabs token (Command-T). It has no membership cut for *where the reading task lives*. That is how this vault actually files reading work. A typed query’s T3 band already *scores* `parentLabel`, and that still keeps title hits from other homes. The missing gesture is a hard filter with a visible token, a type-to-filter prompt, and a one-key clear.

Do that as a client-side membership token on the cached `bob ref list -R all -A` snapshot, using the same overlay-card language as Change Parent, without a new bob-cli command and without refetching `bob ref list -P`.

![The cached library snapshot is cut by kind scope, then the new parent token, then Tabs, then the existing query ranker or browse sections.](cmd_p_refs_parent_filter__grk_assets/filter_stack.png)

**Caption.** Parent filtering is another membership token in the stack kind scope and Tabs already use. The T0–T3 ranker, browse sections, and Newest timeline run on whatever remains.

## The task as written

From `~/bob/bob.md`, Next & In Progress, created 2026-12-09, kept once:

> Add `<cmd+p>` keymap to ref panel that allows you to filter refs by project!
>
> - This keymap should trigger a prompt from the bob-mac-capture app's ref panel that allows the user to filter by a specific project.
> - When the panel is already filtered by project, the first choice of this menu should be "all" (or something like that), which switches back to no project filtering (this option should be selected if the user hits `<enter>` without using `<ctrl+n/p>` to select a project first).

Three claims sit in that text: the chord is Command-P, the surface is an in-panel prompt, and a live filter makes **All** the default Return target. Those three are right. The word **project** is too narrow for this library.

## Is this a good idea?

**Yes.** The panel is a 1510-row reading room with six kind scopes. Kind is the wrong axis for “show me the SASE reading” or “show me the agent-inbox queue.” Parent is the axis the rest of Bob already uses.

Checkable product facts on 2026-12-11:

| Fact | Source |
| --- | --- |
| Snapshot already carries `parent` on every row (0 missing of 1510) | `bob ref list -R all -A -f json` |
| 74 unique parents; 392 open (`queued`+`started`) across 43 of them | same snapshot |
| Kind scope is Command-1…6; Command-P currently falls through (`RefsKeyRouter` `KeyCode.p` handles Control-P only) | `RefsKeyRouter.swift`, `RefsKeyRouterTests.testControlMoves` |
| Search T3 matches `parentLabel` as “area” and still admits title/stem/author hits | `RefsRanking.matchSecondary` |
| CLI and the Obsidian Reading Board already filter with `-P` / YAML `parent:` | `docs/ref.md` |
| Thin-client rule allows the app to filter and rank what bob returned | `decisions:mac-capture-is-a-thin-client` |
| Change Parent already ships a type-to-filter overlay with Control-N/P | `RefsChangeParentCardView`, `RefsReparentPresentation` |

The open queue is the strongest argument. Today’s live top open parents are `agent_ref` (106), `claude_code_ref` (59), `nvim_ref` (34), `work_ref` (31), `xprompt_ref` (24). Those are reading inboxes, not `type: [[project]]` notes. A project-only picker would hide the work Command-P is for.

The chord is also free in-panel. Control-P already means “previous row,” matching Ctrl-N/Ctrl-P everywhere else. Command-N already opens Link to Today. Command-P as “parent” sits next to that mnemonic. Highlights Print (Command-P) stays with Highlights: Bob Refs is a non-activating key window only while visible, and this chord should register only there. No Highlights takeover.

## Live library, so the domain is parent

Unique snapshot parents on 2026-12-11, classified against `bob query` `type = [[project]]` (109 notes) and `type = [[area]]` (18 notes):

| Bucket | Parent notes | References |
| --- | --- | --- |
| `*_ref` inboxes (`obsidian_ref`, `agent_ref`, `work_ref`, …) | 25 | 836 |
| Projects (`bob`, `sase`, `sase_blog`, …) | 20 | 473 |
| Areas (`dev`, `job`, `love`, …) | 7 | 117 |
| Other (`prj_*`, book homes, `books`, `ref`, …) | 22 | 84 |
| **Total** | **74** | **1510** |

Largest finished piles: `obsidian_ref` 269 (261 finished), `bob` 247 (240 finished). Largest open piles: the `*_ref` inboxes. Twenty of 109 vault projects currently parent any reference.

`bob capture-targets -f json` lists 110 filing routes (46 project, 17 area, 38 notebook, 8 record, plus inbox flags). **22 of 74 snapshot parents appear there.** The missing 52 include every high-volume `*_ref` inbox. Change Parent correctly uses capture-targets, because it names *eligible move destinations*. Command-P names *homes that already hold references*. Those catalogs are different.

![Picker rows are unique snapshot parent routes with live counts; capture-targets may overlay title, kind, and aliases when the route is also a filing destination.](cmd_p_refs_parent_filter__grk_assets/picker_source.png)

**Caption.** The picker lists parents the library already uses. Capture-targets is an optional display overlay for the 22 routes it knows; it is the wrong candidate set.

## Requirement adjustments (called out)

The original bullets stay. These changes make the feature match the vault and the panel’s existing grammar.

1. **Filter by reading parent, keep the Command-P chord.** Eligible rows are area notes, project notes, `*_ref` inboxes, book homes, and any other route that already appears as `parent` on a snapshot row. This is the same domain as `bob ref list -P` and Reading Board `parent:` (`docs/ref.md`). The token caption can read the route (`sase`, `agent_ref`). Footer copy: “Filter by parent.”

2. **Client-side membership on the existing snapshot.** `RefsRanker.listing` already does `items.filter { scope.contains($0.kind) }` before browse/search/Newest (`RefsRanking.swift`). Add `parentRoute` the same way. Thread it through `RefsTabsRanker.listing` as well (`match.none` unmatched tabs stay only when the parent token is off, the same rule kind-scope All uses). A `-P` refetch would fork the cache, NEW marks, Today join, arrivals, and `-g` backfill for a filter the JSON already supports.

3. **Picker candidates = unique `parentRoute` values that currently have ≥1 ref**, with open-count and total-count on the row. Skip the 89 projects and 11 areas that parent nothing, and skip notebooks/records from capture-targets. Enrich a row from the shared capture-targets cache when the route exists there (title, kind, `project_name_aliases`). `*_ref` rows still appear, labelled as inboxes.

4. **Type-to-filter in the prompt.** 74 rows need the same local AND-term filter Change Parent already uses (`RefsReparentPresentation.filterPlaceholder`). Match route, display name, aliases, and kind. Control-N/P and Up/Down move; printable keys stay in the filter field.

5. **Search-bar token, remembered for the app lifetime.** Draw it next to Newest/Tabs and the kind-scope capsule. Clicking the xmark clears it. Backspace on an empty query peels Tabs or Newest first, then the parent token, then kind scope. Control-C `resetView` and arrival reset clear it. Include it in `RefsRememberedView` so a Highlights Command-T session restores it. Disk persistence is out of scope; query and kind scope already live only in memory.

6. **Unfiltered default selection (the task left this open).** When no parent token is on, preselect the selected reference’s `parentRoute`. Command-P then Return keeps that family. When nothing is selected, preselect the parent with the most open (`queued`/`started`) rows — `agent_ref` in today’s vault.

7. **In-panel only.** Do not register a Highlights Command-P takeover. Print stays with Highlights while Bob Refs is hidden.

8. **Inspector parent as a pointing-device twin (optional, same token).** The inspector already prints `parentLabel` on the Reading task fact (`RefsInspectorView.readingTaskText`). A click or Return on that chip should set the same token. Keyboard-complete without it; mouse-complete with it.

9. **All copy.** First row, only while a token is on, selected until Control-N/P or Up/Down moves. Title **All**. Caption **Clear parent filter · N references**. Escape closes the picker and keeps the token.

![When a parent token is already on, All is first and selected so Return clears it. Otherwise Return keeps the selected reference's parent, or the parent with the most open reading work.](cmd_p_refs_parent_filter__grk_assets/enter_default.png)

**Caption.** Command-P then Return is a toggle: clear a live filter, or keep the family under the selected row.

## Alternatives, ranked

| Approach | What it does | Cost in this vault |
| --- | --- | --- |
| **A. Overlay picker + membership token (recommended)** | Command-P opens a Change Parent–shaped card; Return writes a search-bar token; ranker ANDs with kind/Tabs/query | Mac Capture only; additive tests and docs |
| **B. `p:sase` / `@sase` in the search field** | Power-user prefix, no extra card | Hidden; collides with title search; no All-on-Return |
| **C. Refetch `bob ref list -P`** | Server-side filter, matches CLI/Reading Board argv | Forks the 1510-row cache, NEW, Today, arrivals, `-g`; slower; empty-parent flicker |
| **D. Reuse Change Parent’s capture-targets list** | One picker implementation | Drops 52 of 74 parents, including `agent_ref` 106 open |
| **E. Command-1-style cycling of recent parents** | No prompt | 74 parents; 43 open; cycling is unusable |
| **F. Project-typed notes only** | Matches the task’s noun | Hides 836 `*_ref` refs and most of the open queue |
| **G. New `bob ref parents` JSON** | A dedicated catalog | Snapshot already has the field; extra contract and spawn |

A is the one that fits `decisions:mac-capture-is-a-thin-client` (“It may filter or rank what `bob` returned”) and the panel’s token grammar. C would be the right call if parent were missing from the snapshot. It is present. D would be the right call if Command-P were a filing gesture. It is a *view* gesture.

I would still take A if the task had not specified a prompt. A 74-row domain wants a filterable list. I would also ship adjustment 8 (inspector chip) in the same change, because the parent string is already on screen.

## Recommended design

### Chord and router

`RefsKeyRouter` already has `KeyCode.p = 35`. Today:

```swift
case KeyCode.p:
    return flags == .control ? .move(.previous) : nil
```

Add Command-P, ignoring Caps Lock, passing through during IME composition — the same shape as Command-N / Command-Y:

```swift
case KeyCode.p:
    if flags == .control { return .move(.previous) }
    if flags.subtracting(.capsLock) == .command, !context.markedTextPresent {
        return .showParentFilterCard
    }
    return nil
```

`RefsCommand.showParentFilterCard` opens the card. While `isMutationBusy`, consume. While Copy / Rename / Link to Today / Change Parent is open, close that card and open this one (the same replacement order `RefsPanelView.columns` already uses). Footer hints gain **⌘P Parent**.

### Membership

`RefsPanelModel.parentRoute: String?` (canonical route, nil = All). `RefsRanker.listing` and `RefsTabsRanker.listing` take `parentRoute: String? = nil` and keep rows whose `item.parentRoute` matches case-insensitively after stripping `[[…]]`. Match `parentRoute`, not `parentLabel`: v1 `_ref` stripping is a display heuristic (`RefsModel.parentLabel`). Book rows whose parent is `book_<id>` match that route.

Kind × parent × Tabs × query are AND. Newest regroups the remaining rows. Arrivals while the panel is open join only when they pass the live parent token.

### Picker chrome

Clone Change Parent’s header / filter field / 52-pt rows / footer hints. Drop the dry-run consequence strip and the apply/move-back machinery. Header: **Filter by parent**. Filter placeholder: **Filter parents**. Row title: display name or route. Row detail: `kind · N open · M total` (kind from capture-targets when known, else `inbox` for `*_ref`, else `parent`). Sort: All first when present; then the preselected parent; then open-count descending, total-count descending, route ascending.

Keys: type filters; Control-N/P and arrows move and wrap; Return applies; Escape / Ctrl-[ closes; q outside the filter closes, matching Change Parent; Backspace on an empty filter stays in the card (it does not peel the panel token).

### Token and empty state

Capsule in `RefsSearchBar` after Newest/Tabs and before the kind-scope capsule, using the folder symbol Change Parent already uses. Label is the route (`sase`, `agent_ref`). Existing empty copy (“No references match”) stays; add a second line when a parent token is on: **⌘P All clears the parent filter**.

### Docs, tests, releases

- Mac Capture: `docs/refs.md` (The panel key table), `docs/keyboard.md` (Bob Refs shortcuts). New hotkey → Mac Capture reference (`docs.md`).
- Tests: `RefsKeyRouterTests` (Command-P, Caps Lock, IME); `RefsCore` ranking (parent ∩ kind ∩ query, Newest, Tabs unmatched); `RefsPanelModelTests` (All default, selected-parent default, peel order, Control-C, remembered view); one design fixture for the card and the token.
- **No bob-cli change.** JSON stays additive. No `feat!`. Daily train (`decisions:bob-cli-releases-ride-a-daily-train`) is uninvolved. Gate is bob-mac-capture `Scripts/macos-ci-check` and exact-SHA macOS CI.

## Risks

| Risk | Handling |
| --- | --- |
| Closed / non-routable `prj_*` and book homes have weak display names | Show the route; overlay capture-targets when present |
| Reparent while filtered | Existing vanished-row dim + “No longer in your library”; the token stays until All / Backspace / Control-C |
| 74-row picker feels long | Type-to-filter plus open-count sort; All is one Return away |
| Command-P muscle memory from Obsidian’s command palette | In-panel only, footer **⌘P Parent**, token makes the mode visible |
| Parent token + kind scope both on, tiny result set | Honest empty state; either token’s xmark peels independently |

## Recommended solution

Implement `^cmd-p-ref-key` in **bob-mac-capture only** as a **Command-P parent-filter card** that writes an in-memory **search-bar token**.

1. Command-P (in-panel, Caps Lock ignored, IME passes through) opens a Change Parent–shaped picker over unique snapshot `parentRoute` values, with live open/total counts and local type-to-filter.
2. While a parent token is on, **All** is first and preselected so bare Return clears it. Otherwise preselect the selected row’s parent (or the highest open-count parent).
3. The token ANDs with kind scope, Tabs, and the existing T0–T3 / browse / Newest ranker. Control-C, arrival reset, token xmark, and empty-query Backspace (after Newest/Tabs) clear it.
4. Keep Highlights Command-P as Print. Skip a new bob-cli endpoint. Skip capture-targets as the candidate list. Treat “project” in the task as **reading parent**.

That is the smallest change that matches the keymap request, the vault’s real filing, and the panel Bryan already knows.
