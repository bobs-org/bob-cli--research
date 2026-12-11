# `cmd+p` ref project filter — research (`__mus`)

Task: `~/bob/bob.md` `^cmd-p-ref-key` — "Add `<cmd+p>` keymap to ref panel that allows you to filter refs by project!"

Sub-requirements as written:

- `<cmd+p>` triggers a prompt from the `bob-mac-capture` ref panel to filter by a specific project.
- When already filtered by project, the first choice is `all`, which clears the filter; `all` is pre-selected so `<enter>` alone clears.

Question asked: is this a good idea, what should change, and what is the recommended implementation.

## Verdict in one paragraph

Yes, do it, but do it as a Mac-only client-side filter over the snapshot the panel already holds. No `bob-cli` change is needed: `bob ref list -P` already exists, and `decisions:mac-capture-is-a-thin-client` explicitly allows the Mac to filter and rank what `bob` returned. The prompt should filter on `parentRoute` (all distinct parents in the snapshot, projects first), not on "kind equals project", or one third of the visible library becomes unfilterable. Add one orthogonal `projectFilter` dimension to `RefsPanelModel` alongside `scope`, `tabsFilter`, and `listOrder`, wire `Cmd+P` in `RefsKeyRouter`, reuse the Change Parent picker pattern, and add a project token next to the scope token.

## What the code does today

Governing decisions consulted: `decisions:mac-capture-is-a-thin-client`, `decisions:reference-parent-is-projected-eagerly`, `decisions:route-scopes-cover-task-homes`.

- Bob Refs is a thin client. `docs/refs.md` in `bob-mac-capture` says it "filters, ranks, sections, and presents what `bob` returns, never parses frontmatter or note bodies, and never writes the vault". Snapshot command is `bob ref list -R all -A -f json` (schema 1), plus `-g` when rows lack `added` dates. The panel owns query, kind scope (`RefScope`: All, Chats, Papers, Articles, Docs, Meetings), `Newest`, and `Tabs` filtering in `RefsCore` (`RefsRanking`, `RefsModel`, `RefsTabsRanking`).
- Key routing is a pure function: `Sources/BobMacCapture/Refs/RefsKeyRouter.swift` maps keyCode plus modifiers to `RefsCommand`. `case KeyCode.p` currently handles only `.control` (move previous). `Cmd+P` returns `nil`, so it passes through to the search field, where it does nothing useful today. It is effectively free inside the panel.
- Search bar is `Sources/BobMacCapture/Refs/RefsSearchBar.swift`: magnifier, 20pt field, `Newest` or `Tabs` token, scope token when not All, count, spinner. There is a natural slot for a third project token.
- Model is `Sources/BobMacCapture/Refs/RefsPanelModel.swift`: `@Published scope`, `tabsFilter`, `listOrder`, frozen `RefsListing`, `resetView` (`Ctrl-C`), re-rank on query or scope edit, remember-view-across-shows. Ranking entry is `RefsRanking.rank` with `scope.contains(kind)` pre-filter at `RefsRanking.swift:642` (`let scoped = items.filter { scope.contains($0.kind) }`).
- Each row already carries the filter key. `Sources/RefsCore/RefsModel.swift` `RefItem` has `parentLabel: String?` and `parentRoute: String?`, decoded from `bob`'s `parent` field with brackets stripped (`parentRoute(from:)`, `parentLabel(from:)`). `parentLabel` keeps the v2 residence route verbatim and only legacy v1 rows get the `_ref` strip. `readingTaskPath` and inspector "Reading task" fact use the same residence.
- `bob-cli` already filters by parent server-side: `src/native/ref_library/cli.rs` `list_command` has `-P/--parent NOTE` ("an area or project route or a `project_name_aliases` entry ... other names match the frontmatter parent literally"), and `src/native/ref_library/list.rs` `matches_attributes` does case-insensitive parent equality with a `parent_alt` alias. The Mac does not need this flag if it filters locally; it is relevant only if a server-side variant is chosen.
- Project source of truth is `bob capture-targets -f json` (110 targets here): `route`, `label`, `kind` (`inbox`, `area`, `project`, `notebook`, `record`), `status`, `project_name_aliases`, `parent`. `BobProcessClient.captureTargets()` already fetches it for File under and Change Parent. Change Parent destination ranking is defined in `Sources/CaptureCore/CaptureRefFileUnder.swift`: current parent's children, then siblings, last-used, then cache order, filter narrows locally, `Return` previews via dry run. This is the picker pattern to copy.

## Measured library shape (why "project" needs a definition)

Ran on this host 2026-12-11 (vault `/home/bryan/bob`):

- `bob ref list -R all -A -f json`: `matched 1510`, `library notes 1510`.
- Rows with `source_pdf` (the only rows `RefItem.make` keeps, via `isSafePDFPath`): 908. Rows without PDF: 602. Legacy era rows with PDF: 0.
- Parent distribution over the 908 visible rows: `obsidian_ref` 262, `bob` 247, `sase` 148, `sase_ref` 48, `dev` 41, `job` 39, `love` 29, `sase_blog` 23, plus a long tail (`sase_blog_v1_draft` 7, `sase_pypi_releases` 7, `books` 7, etc.).
- Joined against `bob capture-targets`: only 463 of 908 visible rows have a parent whose route is `kind == project`. 116 are `area`, 1 is `inbox`, and ~328 sit under non-routable parents (`obsidian_ref`, `sase_ref`, `dev_ref`, `bob_ref`, etc., mostly type `[[ref]]` collections, not areas or projects).

Two concrete rows illustrate the split:

- `ref/chat/just_install_pypi_dev_venv_split.md` → `parent obsidian_ref`, task inside its own note (frozen v1, `block_id ref`).
- `ref/chat/plugin_sync_unblocking.md` → `parent bob`, task `[[bob#^ref-plugin-sync-unblocking]]` (v2, residence `bob.md`).

`decisions:reference-parent-is-projected-eagerly` explains this: v2 rows live where the reading task lives; frontmatter-owned v1 rows keep `parent:` as truth. A filter named "project" that only offers `kind == project` strands 34% of the visible library (it can only be seen under All). That is the spec's biggest gap.

## Critique of the plan as written

Good parts:

- `Cmd+P` is the right chord. It is free in `RefsKeyRouter`, mnemonic for Project, parallel to `Cmd+T` (Tabs), `Cmd+0` (Newest), `Cmd+1…6` (kind scopes). No existing panel chord moves.
- "All first when filtered, Enter clears" is the right default. It mirrors `Backspace on empty query removes token first` and the scope token's click-to-clear in `RefsSearchBar`.
- Putting the prompt in the ref panel (not capture, not CLI) respects `decisions:mac-capture-is-a-thin-client`: presentation-side filtering, no vault write, no grammar change.

Gaps and risks:

1. "Project" is undefined. As measured, a strict project-kind list hides `obsidian_ref` (262 rows) and `sase_ref` (48 rows). The requirement must say whether the domain is parent routes, project-kind routes, or something else.
2. No interaction with existing dimensions. Query, kind scope, `Tabs`, `Newest`, and the new project filter must AND. The spec does not say what `Ctrl-C` does, whether the project filter persists across shows like query and scope do, or what the empty state says when the project has zero rows for the current query.
3. No source for the choice list. Two candidates: distinct `parentRoute` values from the snapshot (never empty, always in sync, carries counts) versus `capture-targets` project rows (stable ordering, labels, aliases, but includes empty projects and excludes ref collections). Each alone is wrong; the combination is right.
4. No latency or compatibility note. A server-side `-P` refetch per pick adds a subprocess per keystroke and a new failure mode. Client-side filtering over the already-fetched 908 rows costs nothing per keystroke and needs no capability gate. `docs/protocol.md` capability rules exist precisely to avoid gratuitous new gates.
5. Minor: `Ctrl+N/P` are already list navigation in the panel. The spec's "`<ctrl+n/p>` to select a project" presumably means inside the prompt's own list, not the main list. That must be stated, or reviewers will read it as a conflict.

## Alternatives considered

- Server-side `bob ref list -P <route>` refetch on every project pick. Rejected: slower, needs loading and error states, duplicates the case-insensitive match the Mac can do in memory, and still needs a separate project-list source. Keep `-P` as the CLI escape hatch, not the panel path.
- `capture-targets` projects only as the choice domain. Rejected alone: correct ordering and labels, but empty picks and stranded ref-collection rows. Useful as ordering metadata, not as the domain.
- Distinct snapshot parents only, alphabetical. Viable but loses the familiar Change Parent ordering (children, siblings, last-used) and alias handling (`bob-cli` matches `bob`, per `-P` help). Better to join the two.
- Typing `project:foo` in the search field instead of a picker. Rejected: undiscoverable, conflicts with tiered T0–T3 search (`RefsRanking`), harder to make accessible. A `Cmd+P` picker with a local filter field matches the Change Parent and File under patterns.
- `Cmd+Shift+P` or `Ctrl+P` instead of `Cmd+P`. No need: `Ctrl+P` is taken (move previous), `Cmd+Shift+P` is longer, and `Cmd+P` has no panel print action to displace. macOS print expectation does not apply inside this panel.

## Adjustments to the requirements (explicit)

1. Filter key is `parentRoute` equality (ASCII case-insensitive, matching `bob ref list -P` semantics), display is `parentLabel`. Do not restrict to `kind == project`.
2. Choice domain is the union: every distinct `parentRoute` present in the current snapshot, sorted with `capture-targets` project rows first (in cache order), then areas, then other parents alphabetically, each with a count and a kind badge. `capture-targets` rows with zero refs are omitted (no empty picks). `All` leads if and only if a project filter is active, pre-selected so `Return` clears.
3. The project filter ANDs with query, kind scope, `Tabs`, and `Newest`. `Ctrl-C` clears it along with everything else. It persists in memory across shows like query and scope, is cleared by a new-reference reset, and never persists to disk beyond the existing in-memory model.
4. Picker keys inside the prompt: type narrows, `Up/Down` and `Ctrl+P/N` move, `Return` applies, `Esc` cancels without changing the filter, `Backspace` on an empty prompt filter does nothing. These mirror Change Parent, not the main list.
5. Empty and count states name the project: `No <scope> match "<query>" in <project> · ⌘R searches All` style, plus a project token with `xmark` to clear (same capsule style as scope and Tabs tokens).
6. No new `bob` contract, no capability gate, no `bob-cli` change. If a future server does this, it must be additive (`decodeIfPresent`) per the thin-client decision.

## Recommended solution

Mac-only change, roughly one model field plus one picker card:

1. Add `projectFilter: String?` (canonical `parentRoute`) to `RefsPanelModel`, alongside `scope`. Add `RefsCommand.setProjectFilter(String?)` and `showProjectFilterCard`. Extend `RefsKeyRouter` with `Cmd+P → .showProjectFilterCard` (respect `markedTextPresent` like `Cmd+N` and `Cmd+T` do). Add the project token to `RefsSearchBar` (clear via `.setProjectFilter(nil)`), and include the filter in `resetView`, show-restore, new-reference reset, VoiceOver announcements, and the count line.
2. Filter in `RefsRanking` before sections: `items.filter { projectFilter == nil || $0.parentRoute?.caseInsensitiveCompare(projectFilter!) == .orderedSame }`, applied before the existing `scope.contains(kind)` line, so `totalCount`, `openCount`, browse sections, `Newest` timeline, and Tabs mode all respect it. Keep content-refresh semantics (vanished ids stay dimmed, never slide).
3. Picker data: derive `(route, label, kind, count)` from the current snapshot's distinct `parentRoute` values joined to the shared `capture-targets` cache for labels, kind badges, and alias resolution. Filter locally as the user types. Order: `All` (when filtered), then matching project-kind rows in cache order, then areas, then the rest alphabetically. Show counts. `Return` on `All` or the token's `xmark` clears.
4. Docs and tests: add the `Cmd+P` row to `docs/keyboard.md` and the project token plus picker to `docs/refs.md`; add `RefsKeyRouter` unit tests (`Cmd+P` maps, `Ctrl+P` still moves, IME passthrough), ranking tests (project AND scope AND query AND `Newest` AND `Tabs`), and render fixtures for the token. Follow `bob-mac-capture/AGENTS.md`: `just portable-check`, `Scripts/macos-ci-check` before landing, watch the exact-SHA macOS run with `/sase_monitor` after every push.

Explicit non-goals: no `bob ref list` flag change, no new JSON schema version, no vault write, no Highlights-key variant, no persistence beyond the app lifetime.

## Files and symbols checked

- `bob-mac-capture/docs/refs.md`, `docs/keyboard.md`, `docs/protocol.md`, `docs/refs-inspector.md`, `docs/pickers.md`
- `Sources/BobMacCapture/Refs/RefsKeyRouter.swift`, `RefsPanelModel.swift`, `RefsPanelStates.swift`, `RefsSearchBar.swift`, `RefsPanel.swift`, `RefsChangeParentCardView.swift`
- `Sources/RefsCore/RefsModel.swift` (`RefItem.parentRoute`, `parentLabel`), `RefsRanking.swift:642`, `RefsFetching.swift`, `RefsReparentModels.swift`, `Sources/CaptureCore/CaptureRefFileUnder.swift`, `BobProcessClient.swift:1973` (`capture-targets`)
- `bob-cli/src/native/ref_library/cli.rs` (`-P/--parent`), `list.rs` (`matches_attributes`), `mod.rs` (parent projection), `row.rs` (`RefRow.parent`)
- Vault task `~/bob/bob.md` `^cmd-p-ref-key`; live counts from `bob ref list -R all -A -f json` and `bob capture-targets -f json` on 2026-12-11.
