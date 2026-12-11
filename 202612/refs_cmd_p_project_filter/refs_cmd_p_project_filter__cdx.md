# Cmd-P project filtering in Bob Refs: independent design research

Researcher: **cdx** · 2026-12-11 · Task: `bob.md#^cmd-p-ref-key`

## Verdict

**Implement this.** A deliberate scope filter is useful alongside the existing fuzzy reference search. Build a small, searchable in-panel picker on **⌘P**, operating on the already-cached reference list. Keep the main reference query intact, display a removable scope token, and preserve the requested **⌘P → Return clears the active filter** behavior.

My principal requirement adjustment is to define the initial feature as **exact effective-parent filtering**, with the UI title **“Filter by parent”** and helper text **“Projects, areas, and other reference parents.”** This includes project notes without falsely excluding area-owned and legacy references. It does **not** mean “this project and every descendant.” That wider interpretation would require a separate, explicit backend contract.

No new CLI endpoint, per-keystroke subprocess, vault migration, or plugin change is needed for this version. The main implementation belongs in `bob-mac-capture`.

## 1. What the task actually asks

I read the task through `bob query`; the structured result confirmed the link `bob.md#^cmd-p-ref-key`, status `*`, and these requirements:

> Add `<cmd+p>` keymap to ref panel that allows you to filter refs by project!

Its two requirement children specify that the prompt belongs to the **bob-mac-capture app's ref panel**, and that when already filtered, the first/default option clears project filtering when Return is pressed without navigating with Ctrl-N/P.

This concerns native **Bob Refs**, not Obsidian's command palette or Bob Command Mode. The source task remains unchanged. This report is research, not an implementation or a completed-task claim.

## 2. Evidence and scope of investigation

I investigated independently; I did not inspect other reports, chats, or findings from this swarm.

Source revisions inspected:

| Repository | Revision | Relevant evidence |
| --- | --- | --- |
| bob-cli | `1fdef9b165a028a7d752ace19cc6ee6921dddfa9` | Reference parent resolution, existing `ref list -P`, capture targets, docs |
| bob-mac-capture | `18f8b442c92bda45d6653b20b965cdd05aac6c9a` | Reference decoding/model, rankers, panel state, key router, card controls, tests |
| bob-plugins | `140fe104ba11a9ab6be4eaefcdb5e4b2b30df2bd` | Initial surface identification only; not an implementation dependency |

I also consulted the decisions roster and the governing records listed below, read the current Apple guidance linked in §4, and ran read-only queries using the installed `bob`. I did not run macOS UI acceptance, modify product code, or benchmark the proposed interaction. Live-library counts are observations on this date, not permanent invariants or latency measurements.

### Existing data already supports the narrow feature

`bob ref list -R all -A -f json` returns a `parent` per reference. The Rust index chooses the selected v2 reading task's effective residence when available and otherwise uses the frontmatter parent. This already handles the distinction between live task residence and historical/frontmatter-owned references. The Mac decodes that field and exposes both `RefItem.parentRoute` and `parentLabel`. [CLI row construction](https://github.com/bobs-org/bob-cli/blob/1fdef9b165a028a7d752ace19cc6ee6921dddfa9/src/native/ref_library/mod.rs#L573), [Mac model](https://github.com/bobs-org/bob-mac-capture/blob/18f8b442c92bda45d6653b20b965cdd05aac6c9a/Sources/RefsCore/RefsModel.swift#L277).

**Use `parentRoute`, never `parentLabel`, as membership identity.** For legacy rows, the label deliberately strips `_ref`; the route preserves it. Grouping on the label would merge different parents such as `sase_ref` and `sase`. Do not infer residence from `task.path`: it can name a `done/` archive or the reference note itself. Do not infer project membership from filenames, prefixes, or a reference's folder. [Route and label conversion](https://github.com/bobs-org/bob-mac-capture/blob/18f8b442c92bda45d6653b20b965cdd05aac6c9a/Sources/RefsCore/RefsModel.swift#L497).

There is also an existing CLI filter: `bob ref list -P PARENT`. Its row predicate compares effective parents with ASCII case-insensitive equality; it does not walk descendants. CLI input resolution additionally accepts normalized/resolved parent spellings. A picker selecting values already present in the snapshot does not need to port that freeform input resolver. [CLI filter](https://github.com/bobs-org/bob-cli/blob/1fdef9b165a028a7d752ace19cc6ee6921dddfa9/src/native/ref_library/list.rs#L252), [input resolution](https://github.com/bobs-org/bob-cli/blob/1fdef9b165a028a7d752ace19cc6ee6921dddfa9/src/native/ref_library/cli.rs#L540).

### Live-library observations

The read-only full listing returned **1,510 references**. **908 rows had a nonempty `source_pdf`**, with **32 distinct nonempty parent values** and no missing parents among those PDF-backed rows. These are input-row counts, not a measured screenshot of the Mac's current cache.

| Effective parent | PDF-backed rows |
| --- | ---: |
| `obsidian_ref` | 262 |
| `bob` | 247 |
| `sase` | 148 |
| `sase_ref` | 48 |
| `dev` | 41 |
| `job` | 39 |
| `love` | 29 |
| `sase_blog` | 23 |

A second query, `bob ref list -P sase -R all -A -f json`, returned **148 rows**, all with parent `sase`. Thus an exact `sase` filter demonstrably excludes `sase_ref` and `sase_blog`.

`bob capture-targets -f json` identifies `bob` and `sase` as projects under `dev`, and `sase_blog` as a project under `sase`. It does not offer the legacy parents `obsidian_ref` and `sase_ref` in the inspected subset. Its help explicitly describes **non-terminal project notes** as capture destinations. Therefore **capture targets must not be the authoritative candidate list for browsing historical references**: capture eligibility and reference membership are different questions. Existing target metadata could enrich labels later, but must never decide which parent groups exist.

### Relevant decisions

- `decisions:mac-capture-is-a-thin-client`: Bob owns vault semantics; the app may filter and rank returned data. Local filtering of reported parent routes fits this boundary.
- `decisions:reference-parent-is-projected-eagerly`: live reference parent follows reading-task residence, while frontmatter-owned references retain their own parent. Consume Bob's resolved value.
- `decisions:books-are-read-chapter-by-chapter`: a chaptered book's reading task lives in its `book_<id>` project. An exact parent filter will show that book under the book project, not automatically under an ancestor project. This is a real limitation to document, not an invitation to invent a Swift exception.
- `decisions:q-and-ctrl-bracket-mirror-esc`: the new picker must use Esc's dismissal behavior for Ctrl-[ and for `q` outside text controls; `q` remains literal text inside its search field.

## 3. Critique: the useful idea and the ambiguous part

The useful idea is **separating search scope from search terms**. Today the ranker's secondary fields include `parentLabel`, alongside author, kind, and outline headings. Typing `bob` can therefore match a title about Bob as well as a reference filed under Bob. That is useful discovery, but it cannot express reliable membership. A separate parent facet lets the user keep a project fixed while trying several title queries. [Existing secondary search](https://github.com/bobs-org/bob-mac-capture/blob/18f8b442c92bda45d6653b20b965cdd05aac6c9a/Sources/RefsCore/RefsRanking.swift#L1851).

The ambiguous part is **“project.”** It could mean a strict `type: project` note, any current filing parent, the nearest project ancestor, or a complete project subtree. Those produce different answers. In the observed library, excluding legacy and area parents would hide useful scopes; merging legacy names would misrepresent identity; subtree membership cannot be established from a single parent string.

My choice is exact parent for the first version because it is already authoritative, matches the existing CLI filter, and directly handles the large `bob` and `sase` groups. Its cost is explicit: selecting `sase` omits child projects and the separate legacy `sase_ref` group. If “all research anywhere under SASE” is the intended workflow, this narrow feature should not be presented as satisfying that broader requirement. In that case, add backend-resolved ancestry first, as described in §7.

The other risk is **invisible persistent filtering**. A cached filter can make the library appear empty or incomplete on a later visit. A visible token, a targeted clear action, and a clear empty-state explanation are part of the feature, not cosmetic follow-up work.

## 4. Proposed requirements, with adjustments called out

### Retain the requested interaction

1. **⌘P opens a searchable in-panel picker** while Bob Refs is the key window. It works with no reference selected and with an empty result list.
2. When a parent filter is active and the picker query is empty, **“All parents” is first and selected**. Return clears only the parent filter, closes the picker, and returns focus to the reference search. It must not also open a PDF.
3. Ctrl-N/P and Down/Up navigate picker rows; Return or clicking commits a choice. Main-list navigation must not receive those events while the picker owns them.

### Adjustment A — precise scope and wording

Call the picker **“Filter by parent”**, not a strict project-only picker. Offer distinct effective parent routes represented in the full usable reference snapshot, including legacy, area, and finished-project parents. Show the full route, or an unambiguous route subtitle, rather than collapsing `_ref` labels. The active token can read **“Parent: bob”**.

Membership is exact route equality, with the existing CLI's ASCII case-insensitive comparison behavior. Use one small shared comparison function in RefsCore. Do not apply fuzzy matching, alias expansion, prefix ancestry, suffix stripping, or locale-sensitive folding to membership. Fuzzy/prefix matching is appropriate only for finding picker choices.

References whose parent is absent remain visible under All. Do not add a synthetic “No parent” scope in the first version; the current PDF-backed sample has none, and it is not required by this task.

### Adjustment B — independent filter state, not inserted query text

Store the committed parent separately from the main reference query and kind scope. Combine membership as:

`usable reference AND parent filter AND kind filter AND existing text search`

Newest changes ordering only. Tabs adds its existing open-tab restriction. Selecting or clearing a parent preserves the main query, kind selection, and current Newest/Tabs mode.

Use a removable token and an accessible “Filter by parent…” entry point near the search field. Apple describes tokens as a way to express discrete filters and recommends letting people narrow a broad initial scope; this supports the token's role, not any particular Bob implementation. [Apple search-field guidance](https://developer.apple.com/design/human-interface-guidelines/search-fields.md).

### Adjustment C — define the picker rather than leaving Enter ambiguous

- Snapshot the candidate routes/counts when opening the picker so an unrelated refresh cannot move the highlighted choice beneath Return.
- Sort routes deterministically; add a count labelled as references **in the library**, independent of the main query, kind, or Tabs mode. Reusing only currently visible rows would trap the picker inside its current parent scope.
- With an empty picker query, keep All parents first and selected, even when already unfiltered; in that case Return simply closes unchanged.
- Once the user types a nonempty picker query, select the best matching real parent. Keep the clear action available, but do not let it silently become the default on “no matching parents.” Return with no match does nothing.
- Freeze and commit a route key, never a row index. Revalidate the chosen route against the latest snapshot before applying. If it disappeared, keep the picker open with a brief explanation.
- On commit, preserve the selected reference if it remains eligible; otherwise select the first result and reset the list position. On cancel, leave the committed filter, query, selection, and scroll untouched.
- Esc and Ctrl-[ cancel one layer. `q` cancels outside the picker text field. Repeated ⌘P focuses the existing picker rather than stacking another one; ignore auto-repeat for opening.
- Preserve normal editing and IME behavior. Consume Tab/Shift-Tab in the card or give them deliberate card-local behavior; neither may fall through to the panel's “Tab opens PDF” action.

### Adjustment D — lifecycle and visibility are acceptance requirements

Follow the panel's existing in-memory view lifetime: ordinary hide/show and Ctrl-Tab preserve the committed filter; restart starts at All. Include the filter in the temporary Highlights-key session's saved/restored view. Existing fresh-default entry points, Ctrl-C reset, and qualifying-new-arrival resets also reset it. This report does not propose changing the general new-arrival policy.

Opening or using the picker counts as user interaction, disabling the untouched-show arrival reset for that interaction. Hide or panel switch cancels an uncommitted picker without changing the committed filter.

Retain the current empty-query Backspace priority for Tabs/Newest and kind, then clear the parent token. Also give the parent token its own explicit clear action; it must work even with a nonempty main query. “All parents” must never reset kind or text search. An empty filtered list should say which parent is active and offer **Clear parent filter**.

⌘P is normally Print on macOS. Keep the requested shortcut **local to the key Refs panel**; do not add a global hotkey or Highlights takeover. Existing `RefsPanelController.handleKeyDown` already gates events on `panel.isKeyWindow`. Verify that closing Refs returns ⌘P to the frontmost app. [Apple shortcut reference](https://support.apple.com/en-us/102650), [existing event gate](https://github.com/bobs-org/bob-mac-capture/blob/18f8b442c92bda45d6653b20b965cdd05aac6c9a/Sources/BobMacCapture/Refs/RefsPanel.swift#L416).

## 5. Recommended implementation shape

### Pure state and filtering in RefsCore

Introduce a small parent-filter value (`all` or a selected route) and pure picker state with separate query, choices, and selected key. Build candidates from `RefsCatalog`'s usable `RefItem` values, not raw files or every routable capture destination. This keeps no-PDF and otherwise rejected rows from creating phantom choices.

Extend the central listing APIs to accept this filter with an All default. Apply it **before** counts, browse sections, search ranking, and Newest grouping. Do not filter the rendered rows afterward: that would leave section counts and caps such as Recently opened inconsistent. Keep ranking scores unchanged. [Library ranker](https://github.com/bobs-org/bob-mac-capture/blob/18f8b442c92bda45d6653b20b965cdd05aac6c9a/Sources/RefsCore/RefsRanking.swift#L630).

Tabs needs an explicit companion change. `RefsTabsRanker` currently handles matched, collision, and unmatched tabs separately. Under an active parent filter, offer only **unambiguously matched tabs whose reference passes the filter**. Hide collision and unmatched rows because their parent cannot be determined reliably; All retains today's behavior. This is an intentional conservative choice, not a claim that the tab has no parent. Keep matching against the complete library before filtering: filtering candidate identities first must not turn a collision into a supposedly unique match. [Tabs ranker](https://github.com/bobs-org/bob-mac-capture/blob/18f8b442c92bda45d6653b20b965cdd05aac6c9a/Sources/RefsCore/RefsTabsRanking.swift#L29).

### Integrate with the existing panel

Touchpoints are `RefsPanelModel`, `RefsKeyRouter`, the controller's card-routing and focus helpers, `RefsPanelView`, `RefsSearchBar`, and footer/empty-state presentation. Reuse the existing filter text-field component and the small key-map patterns from the Change Parent card. **Do not reuse that card's write/preview state machine**: changing a browse filter performs no reparent operation and needs no dry run or confirmation.

Put picker state and presentation in dedicated files; `RefsPanelModel.swift` already has several thousand lines. Keep orchestration hooks in the model without making this task an unrelated general card-framework rewrite.

### Refresh correctness is the nontrivial part

The current model refreshes row content while often retaining a frozen listing order. Its membership set currently tracks existence in the library, not a new parent facet. Adding a parameter to the initial ranker alone is therefore insufficient. [Refresh handling](https://github.com/bobs-org/bob-mac-capture/blob/18f8b442c92bda45d6653b20b965cdd05aac6c9a/Sources/BobMacCapture/Refs/RefsPanelModel.swift#L4428).

Required behavior:

- On a successful library publication, reconcile parent eligibility while preserving remaining row order where possible. A row moved out of the active parent must stop being an actionable member.
- If the selected row becomes ineligible during a background refresh, clear its actionable selection rather than silently opening whichever row inherits its index. The next deliberate navigation can choose a new row. Keep the existing vanished-row safeguards.
- Guard `openSelected` with current eligibility as well as current identity. Eligibility-changing refreshes and user Return must not race into an unintended open.
- Admit new rows through the existing arrival mechanism only when they pass the active filter; compute arrival announcements from rows actually admitted to that view. Add the new picker to the existing “card open” guards.
- After **Change Parent** moves the selected reference elsewhere, retain the scope and show a completion message explaining why it left the results. Do not automatically clear the parent filter to follow it.
- If a selected parent no longer has any references, retain its token and show zero results with Clear available. Do not silently broaden the search.
- Failed refreshes retain the last good snapshot and its scope choices. Never treat a transport failure as an empty successful catalog.

A straightforward implementation scans the in-memory items once to group parent choices and performs the existing listing pass on commit. Picker typing searches about 32 groups in the observed library, not the vault. Measure responsiveness in a real Mac build, but there is no evidence here justifying a new cache service, daemon, or index.

## 6. Verification and delivery criteria

This is primarily a UI-state change, so test interaction boundaries rather than merely checking that a field was added.

| Layer | Required evidence |
| --- | --- |
| RefsCore identity | `sase`, `sase_ref`, and `sase_blog` remain separate; duplicate display labels do not merge; case behavior matches the chosen comparator; nil parent passes All only |
| Picker | Active-filter ⌘P then Return clears; typing selects a matching parent; empty match cannot clear accidentally; cancel preserves view; refreshed/reordered choices cannot change the submitted key |
| Listings | Parent × kind × query across ranked, Newest, and Tabs; counts and section membership agree; unmatched/collision Tabs behavior is explicit |
| Refresh | Incoming references outside scope, selected ref moved out, deleted/renamed parent, stale snapshot, failed refresh, active picker during arrival, and Change Parent completion |
| State lifetime | Ctrl-C; token clear with a typed query; Backspace priority; hide/show; Ctrl-Tab; temporary Highlights-key session restoration; current new-arrival reset policy |
| Real key routing | ⌘P only while Refs is key; Ctrl-P stays previous-row navigation; picker Return never opens PDF; IME and Caps Lock; repeated key events; text-field `q` versus unfocused `q`; mutually exclusive cards |
| Visual/accessibility | Long route at compact width; token crowding with kind and Tabs/Newest; active-filter empty state; focus restoration; selected row announcement and debounced counts |

Extend existing `RefsModelTests`, `RefsRankingTests`, Tabs tests, `RefsPanelModelTests`, `RefsKeyRouterTests`, and hosted/design tests where relevant; add a small parent-picker test file. A synthetic fixture should include a legacy parent, an area, a child project, a book project, duplicate labels, and a missing parent. Do not commit private live-vault content as a test fixture.

Implementation must follow the opened Mac repository's instructions: compile the Swift changes; run `just portable-check` for portable targets; compile/typecheck a scratch Mac copy when available; use `Scripts/macos-ci-check` before landing and watch exact-SHA macOS CI after pushes through `/sase_monitor`. Portable checks cannot verify AppKit/SwiftUI targets. Update the Mac source docs (`docs/refs.md`, `docs/keyboard.md`, and diagnostics if the `refs-rank` tool gains a filter option) and run `just docs-check`. The main repository's mirrored Mac documentation is not the authoritative edit location.

No product tests were run for this report because no product changes were made. The implementation is not verified by this research alone.

## 7. Alternatives and when to choose them

| Approach | Assessment |
| --- | --- |
| Tell the user to type the project in existing search | No implementation cost, but fuzzy text matches are not membership and legacy label normalization can conflate scopes. Insufficient for the task. |
| Insert `project:...` or another operator into the query | Adds a query language, parsing, escaping, and chip synchronization. Useful only if a larger advanced-search design is already wanted. Not needed here. |
| Fetch `bob ref list -P ...` every time | Reuses existing semantics, but makes view changes wait on a process and complicates the shared full-library snapshot and switching back to All. Keep this as a diagnostic oracle. |
| Populate only from `capture-targets` | Convenient UI metadata but wrong coverage: the catalog excludes terminal projects and is designed for capture destinations. Not acceptable as browsing authority. |
| Exact reported-parent filter | Recommended first version: cached, predictable, and compatible with existing JSON and CLI behavior. Explicitly narrower than a subtree. |
| Recursive project/area filter | Better if the real goal is “everything under SASE,” including child projects and book projects. Requires Bob to return resolved parent ancestry and node metadata, including closed/legacy cases. The app filters these returned identities; it must not walk Markdown or infer prefixes. |

If recursive scope is chosen instead, expose an additive ancestry/membership field in the reference snapshot (or a coherent Bob-owned catalog joined to that snapshot), with explicit path identities, type/label metadata, cycle/dangling-parent handling, and older-Bob behavior. Do not silently change existing `ref list -P` from direct-parent to recursive semantics. Estimate and validate that as a cross-repository feature. Avoid adding both direct and recursive modes just to avoid choosing: they add a new interaction decision to every use.

## Recommended solution

**Ship a local, single-select effective-parent picker on ⌘P in Bob Refs, using `RefItem.parentRoute` from the existing snapshot.** Name it **Filter by parent**, preserve the main search and other filters, show a removable token, and make **⌘P → Return** reliably clear only that filter. Keep legacy routes distinct, apply the filter in both rankers and refresh handling, and include it in the panel's existing view-state lifecycle. Defer recursive ancestry, multi-select, persisted settings, and new CLI contracts until the broader workflow actually requires them.
