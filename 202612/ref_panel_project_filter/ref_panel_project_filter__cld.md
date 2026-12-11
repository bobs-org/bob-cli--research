---
title: "Bob Refs ⌘P project filter — research, critique, and recommendation"
task: "^cmd-p-ref-key (~/bob/bob.md)"
researcher: cld
date: 2026-12-11
repos: bob-mac-capture, bob-cli
---

# Bob Refs ⌘P project filter (`^cmd-p-ref-key`)

## TL;DR

- **It's a good feature, and worth building.** Bob Refs shows 908 PDF-backed references.
  It can narrow them by *kind* (⌘1–⌘6), by *date* (⌘0), and to *open tabs* (⌘T), but it has
  no way to narrow by *where a reference lives*. That is how Bryan organizes the library:
  58% of the PDF refs sit under a project, almost all of them under `sase` or `bob`. Typing
  `sase` in the search field today is a weak substitute: it matches the parent name only at
  the lowest search tier, mixes in title hits, and collapses the browse sections (NEW, Now,
  Reading, Next, Ready) into one flat list.
- **The task's literal wording hides the hard part, which is deciding what counts as "in
  project X".** The panel only knows each ref's *direct* `parent`, and only
  `bob ref list -P` filters on it, by exact match. Filtering on the direct parent would show
  **9 of the 31 open refs** in the `sase` tree, and 148 of its 259 refs overall. The other 22
  open refs sit in nine `sase_*` sub-projects (`sase_blog`, `sase_post_blog`,
  `sase_pre_blog`, …). **Membership has to be "this project or anything under it."**
- **Bob should decide membership. The Mac app should not.** I recommend one additive field
  on `bob ref list` rows: `parent_chain`, the area and project notes above the ref, nearest
  first, computed by `HomeResolver`. Bob Refs then filters locally on "the chosen route is in
  the row's `parent_chain`". This follows
  [decisions:mac-capture-is-a-thin-client] and the reasoning in
  [decisions:route-scopes-cover-task-homes], which rejected re-deriving project roles from
  raw `parent` fields.
- **The UX should treat the project filter as a second scope axis that behaves exactly
  like the kind scope.** It gets a token in the search bar, Backspace-on-empty removes it,
  ⌃C resets it, and the remembered view keeps it. The ⌘P card follows the Change Parent
  card's pure-state pattern, with key-based selection, ⌃N/⌃P, Return, Esc, q, and ⌃[.
- **Adjusted requirements (§4):** sub-projects included (A1). Areas listed too, below
  projects (A2). Closed projects kept, dimmed (A3). "All" is preselected only while the
  card's query is empty (A4). Backspace and ⌃C also clear the filter (A5). ⌘P stays
  panel-local and is never a Highlights takeover (A6).

---

## 1. The task as written

From `~/bob/bob.md` (Next & In Progress):

> Add `<cmd+p>` keymap to ref panel that allows you to filter refs by project! `^cmd-p-ref-key`
> - [ ] This keymap should trigger a prompt from the bob-mac-capture app's ref panel that
>   allows the user to filter by a specific project.
> - [ ] When the panel is already filtered by project, the first choice of this menu should
>   be "all" (or something like that), which switches back to no project filtering (this
>   option should be selected if the user hits `<enter>` without using `<ctrl+n/p>` to
>   select a project first).

"Ref panel" is the [glossary:ref-panel] **Bob Refs**, the reference-library panel of
`bob-mac-capture`, documented in that repo's `docs/refs.md`.

## 2. What exists today (verified)

### 2.1 The panel side (bob-mac-capture @ `18f8b442`)

| Fact | Where |
| --- | --- |
| ⌘P is unbound. `KeyCode.p` maps only Ctrl-P (move up). No other app surface or doc claims ⌘P. | `Sources/BobMacCapture/Refs/RefsKeyRouter.swift:154`; `grep` of `docs/` and `Sources/` |
| The kind scope is applied before ranking: `items.filter { scope.contains($0.kind) }`. The project filter belongs on that same line. | `Sources/RefsCore/RefsRanking.swift:642` |
| Typed search already matches `parentLabel`, but only at **T3** (the "author/area/kind/outline heading" tier), and a typed query replaces browse sections with one ranked list. | `Sources/RefsCore/RefsRanking.swift:1862`; `docs/refs.md` "Sorting" |
| The remembered view holds query, scope, Newest, Tabs, selection, and offsets for the app's lifetime. ⌃C and the new-reference reset return to fresh defaults. | `RefsPanelModel.swift:888` (`RefsRememberedView`); `docs/refs.md` "Updates" |
| Backspace on an empty query removes the Tabs/Newest token, then the scope token. | `RefsPanelModel.swift:1605` |
| In Tabs mode, unmatched tabs show only under scope All. | `Sources/RefsCore/RefsTabsRanking.swift:56` |
| Each row carries `parentRoute` (Bob's raw `parent` without brackets) and nothing above it. | `Sources/RefsCore/RefsModel.swift` (`RefItem.parentRoute`) |
| Change Parent is a pure-state card that ranks Bob's cached `capture-targets` locally and selects **by route**. It is the obvious template for a picker. | `Sources/RefsCore/RefsReparentCard.swift` |
| `CaptureTarget.parent` is documented as "Display and ranking only — Bob alone resolves residence." | `Sources/CaptureCore/CaptureModels.swift:10048` |

### 2.2 The bob side (bob-cli @ `1fdef9b1`, bob 0.8.0)

| Fact | Where |
| --- | --- |
| `bob ref list` rows carry `parent` (direct, bare route) and a `task` object. Nothing describes ancestry. | `src/native/ref_library/row.rs` (`RefRow`) |
| `bob ref list -P NOTE` matches the row's `parent` **exactly** (case-insensitive). `-P sase` returns 148 rows, all with `parent == sase`. | `src/native/ref_library/list.rs:248`; live run |
| `bob capture-targets` lists only top-level areas and **non-terminal** projects (110 rows: 46 projects, 17 areas, 38 notebooks, 8 records, 1 inbox). | `bob capture-targets --help`; live run |
| `HomeResolver::resolve_note` walks `parent:` links (bounded, cycle-safe, canonical link resolution) and keeps the full `residence_chain` with each note's kind. ref_library already constructs one. | `src/native/pomodoro_homes/resolve.rs:496`; `src/native/ref_library/today.rs:657` |
| Snapshot cost today: `bob ref list -R all -A -f json` takes 0.79–0.97 s and emits about 1.7 MB (3 runs on apollo). | live run |

### 2.3 The live library (read-only snapshot, 2026-12-11)

There are 1,510 reference notes. **908** have a PDF, and those are the rows Bob Refs
shows. Their direct parents take 32 distinct values. Walking each parent up to `root.md`:

| Node | Type | Direct refs | Refs in subtree | Open refs (Ready/Next/Reading) in subtree |
| --- | --- | ---: | ---: | ---: |
| `sase` | project | 148 | **259** | **31** (only 9 direct) |
| `bob` | project | 247 | 250 | 1 |
| `sase_blog` | project | 23 | 35 | 10 (3 direct) |
| `sase_post_blog` | project | 5 | 10 | 7 |
| `sase_memory` | project | 3 | 9 | 4 |
| 13 more projects (2 are book projects) | project | 1–7 | 1–7 | 0–5 |
| `dev` | area | 41 | 557 | 34 |
| `job` / `love` / `gtd` / `cash` / `body` / inboxes | area | 0–39 | 1–50 | 0–2 |
| `obsidian_ref` (legacy v1 collection) | ref | 262 | 262 | 0 |

Things this table shows:

1. **The direct parent is the wrong grain.** `sase` is a tree of 13 projects. Exact-parent
   filtering would hide 111 of its 259 refs and 22 of its 31 open ones.
2. **Legacy `*_ref` collection notes sit in the middle of chains.** For example, 48 refs
   have `parent: sase_ref`, which is a `type: ref` note whose own parent is `sase`. They
   belong to `sase`, but no `capture-targets` row names them.
3. **`capture-targets` cannot be the source of the project list.** 10 of the 32
   direct-parent values (328 refs) are missing from it: closed projects (`job_update_cv`,
   `job_apply_to_databricks`, `job_2026_apply_29`, `sase_agent_history`,
   `book_algorithms_to_live_by`) and legacy ref collections.
4. **The library is mostly history.** Only 37 of 908 refs are open, and 813 are read. The
   filter's main value is browsing and searching past reading ("the chats I made for
   `bob`"), not triaging the queue.
5. **262 refs (29%) are under no area or project.** That is the frozen `obsidian_ref`
   collection (→ `zorg_ref` → `ref` → `root`). No project choice will ever show them, which
   is correct.
6. **Book projects are a special case.** Their projects (`book_<id>`) each contain exactly
   one ref, the book itself ([decisions:books-are-read-chapter-by-chapter]). As picker rows
   they are noise.

## 3. Critique: is this a good idea?

**Yes, with one real design question and some under-specified edges.**

Why it's worth doing:

- **It adds the missing dimension.** Bob Refs already composes kind, date order, Tabs, and
  a query. "Where it lives" is the one organizing axis Bryan actually uses (project and area
  notes, [decisions:reference-parent-is-projected-eagerly]) that the panel can't filter on.
- **It keeps browse mode.** With a project chosen and an empty query, Bryan still sees NEW,
  Now, Reading, Next, Ready, and Library, scoped to the project. Typing `sase` can't do that,
  because any query flattens the sections.
- **It composes.** "Papers in `sase_blog`", "Newest in `bob`", and "open Highlights tabs
  that belong to `job`" each take two keystrokes.
- **The cost is low.** Bob already computes the ancestry. The Mac change follows patterns
  that already exist: a pure-state card in `RefsCore`, a search-bar token, and a router
  entry.

Weak spots in the task as written:

1. **"Project" is ambiguous** in four ways: direct parent or subtree; projects only or
   areas too; open projects or all; and whether a book project counts as a project. §2.3
   answers each of these with data, and §4 records the answers as adjusted requirements.
2. **The "All is selected on Enter" rule is unsafe if taken literally.** If Bryan opens the
   card while filtered, types `bob`, and presses Return without touching ⌃N/⌃P, the literal
   rule would choose "All". The intent is clearly "All is the default *for an empty query*".
3. **Lifetime and reset aren't specified.** Does the filter survive hide/show? Does ⌃C
   clear it? What happens when a new reference arrives outside the project? The cheapest
   answer that won't surprise him: *behave exactly like the kind scope* (§6.2).
4. **The task names no data source.** A Mac-only shortcut (group by `parentRoute`) looks
   tempting and would ship the wrong semantics (§5, option A).

What I would not change: ⌘P itself. It's free, mnemonic ("**P**roject"), and sits beside
the ⌘K/⌘N/⌘Y card family. The ⌃N/⌃P navigation already matches every other Bob picker.

## 4. Requirement adjustments (explicitly called out)

| # | Adjustment | Why |
| --- | --- | --- |
| **A1** | **Choosing project X shows refs under X *or any project below it*** (subtree, by Bob's parent walk). | The direct parent shows 9 of 31 open `sase` refs (§2.3). This matches how Bob already groups work under top-level projects ([glossary:top-level-project]). |
| **A2** | **Also list areas**, in a second group below projects. The ⌘K label becomes "Filter by Project or Area…", but the key and the "project" wording elsewhere can stay. | 122 PDF refs sit directly in areas (`dev` 41, `job` 39, `love` 29) and can't be reached otherwise. The route-scope work already treats areas, including inboxes, as task homes ([decisions:route-scopes-cover-task-homes] D7). The data and the cost are the same. *If Bryan wants strictly projects, drop the area group; nothing else changes.* |
| **A3** | **Closed projects stay in the list**, dimmed and with a "closed" caption, ranked by their counts. | 813 of 908 refs are read. Past projects like `job_update_cv` are exactly what someone browsing history wants. |
| **A4** | **"All projects" is pinned first and preselected only while the card's query is empty.** Typing hides it, unless the query word-prefix-matches "all", and selects the top match. Navigating with ⌃N/⌃P, ⌃J/⌃K, or ↑/↓ then Return picks the highlighted row. | This keeps the intent of requirement 2 ("Return without navigating clears the filter") without breaking type-to-pick. |
| **A5** | **Two more ways to clear:** Backspace on an empty query removes the project token (after Tabs/Newest, before the kind scope), and ⌃C resets it along with everything else. Clicking the token's ✕ also clears it. | This is how every existing filter token works (`docs/refs.md` key table). ⌘P → Return still works as required. |
| **A6** | **⌘P is panel-local only.** It's never registered as a global or Highlights-takeover chord. | In Highlights, ⌘P is Print. The panel only sees it while it is key. |
| **A7** | **Book projects don't get their own rows.** The Mac omits a project whose only refs are its own book (`row.book.project` equals that project's path). The book stays reachable through its area. | A one-ref "project" that is the ref itself is noise ([decisions:books-are-read-chapter-by-chapter]). |

## 5. Options for deciding membership

| Option | How | Verdict |
| --- | --- | --- |
| **A. Mac-only, direct parent** | Picker = distinct `parentRoute` values; filter = `parentRoute == chosen`. | **Reject.** Wrong grain (9 of 31 open `sase` refs). Legacy `obsidian_ref`/`sase_ref` would appear as fake "projects", and the app can't tell a project from an area or a ref collection. |
| **B. Mac walks `capture-targets.parent`** | Join each ref's parent to the cached targets and walk `parent` upward in Swift. | **Reject.** The targets drop closed projects and ref collections, which breaks 328 refs' chains. It is also a second implementation of the parent walk, which [decisions:route-scopes-cover-task-homes] D6 rejected because the easy walk "misses `root: true`, orphans, inbox parents, and canonical link resolution". `CaptureTarget.parent` is documented as display-only. |
| **C. Bob reports `parent_chain` per row; Mac filters locally** | `bob ref list` adds an additive field computed by `HomeResolver`. Swift checks set membership. | **Recommend.** Bob is the only authority on ancestry, the filter stays instant and in memory like the kind scope, the cache decodes it automatically, and older bob degrades cleanly. |
| **D. Bob filters per choice** (`bob ref list --under X`, re-fetched on each pick) | Server-side filter. | **Reject as the panel mechanism.** It adds a ~0.8 s spawn per pick, a second snapshot cache, and a model unlike every other panel filter. It's still worth adding later as a *CLI* twin of C (§7, optional). |

## 6. Recommended design

### 6.1 bob-cli: one additive field (lands first)

Add `parent_chain` to every `bob ref list`, `bob ref find`, and `bob ref show` JSON row,
right after `parent`/`task`:

```jsonc
"parent": "sase_blog",
"parent_chain": [
  { "route": "sase_blog", "kind": "project", "closed": false },
  { "route": "sase",      "kind": "project", "closed": false },
  { "route": "dev",       "kind": "area" }
],
```

- **Semantics:** the area and project notes on Bob's parent walk from the row's parent
  note, nearest first. Intermediate `type: ref` collection notes are walked *through* but
  not emitted, so a `sase_ref` row reports `[sase, dev]`. Notebooks, records, and other
  non-home notes are skipped the same way. `root.md` is never emitted
  ([decisions:vault-root-is-path-canonical]). The field is `[]` when the parent is missing
  or unresolvable or the walk reaches no home; the `obsidian_ref` rows get `[]`.
- **Computation:** one `HomeResolver::new(DiskHomeSource::new(bob_dir))` per command,
  memoized per distinct parent path (32 distinct parents across 908 rows). Resolve the
  parent with the same rule `-P` uses, take `resolve_note(path).residence_chain`, and map
  each entry through `resolver.facts()` to keep `Area | Project`. `closed` comes from the
  project lifecycle helper `bob projects` already uses (`project_is_finished`). A task's
  `[root::]` field is ignored, because a reference files by residence.
- **Contract:** additive, `schema_version` stays 1, so the subject is `feat(ref): …` with no
  `!` ([decisions:bob-cli-releases-ride-a-daily-train]). Don't touch `Cargo.toml` versions
  or `CHANGELOG.md`. Document the field in `docs/ref.md`'s JSON section.
- **Budget:** bench `bob ref list -R all -A -f json` before and after. The resolver cost
  should be in milliseconds (the route-scope pass measured about 0.7 ms over 63 homes)
  against a ~0.8 s baseline.
- **Tests:** a synthetic vault covering subproject depth, `root: true`, a `type: ref`
  intermediate, an orphan, an inbox area, a closed project, a book project, a `done/`
  archived task, and a `[[bob.md|bob]]` path-link parent.

### 6.2 Bob Refs: the filter as a second scope axis

**Model (RefsCore, pure, testable without AppKit):**

- `RefRecord`/`RefItem` gain `parentChain: [RefHome]?`, decoded with `decodeIfPresent` and
  written by the custom `encode(to:)`, so `refs-snapshot.json` keeps it. `nil` means the bob
  is too old; `[]` means the ref has no home.
- `RefsProjectFilter` is a route or nil. `admits(item)` is true when the chain contains the
  route.
- `RefsRanker.listing(_:query:scope:project:order:signals:)` applies it on the same line as
  the kind scope (`RefsRanking.swift:642`). `RefsTabsRanking` applies the Tabs rule: with a
  project filter on, unmatched tabs are hidden, the same way they are under a non-All kind
  scope.
- `totalCount`/`openCount` therefore reflect kind scope plus project, so the search bar's
  "N open · M" and "k of M" counts are correct with no extra work.

**Panel model (`RefsPanelModel`):**

- `projectFilter` joins `RefsRememberedView`. It survives hide/show and Ctrl+Tab just as the
  scope does.
- ⌃C (`resetToDefaults`), the new-reference show reset, and Highlights-key sessions (⌘T/⌘Y
  from Highlights) all start unfiltered and restore the prior view afterward, exactly as
  they do for scope.
- `deleteBackwardOnEmpty` removes Tabs/Newest, then the project, then the kind scope.
- Changing the filter re-ranks and selects the first row (the same path as `.setScope`:
  `rerankSelectingFirst()`).
- Empty state: "No references in `sase`" plus the hint "⌘P changes project · ⌫ clears".

**Key router:** `KeyCode.p` with exactly Command (Caps Lock ignored, IME composition passes
through) maps to `.showProjectPicker`. With another card open it does nothing (beep), and
with the project card open it closes the card (toggle).

**The ⌘P card (`RefsProjectPickerCard`, modeled on `RefsReparentCard`):**

```
┌ Filter by project ──────────────────────────── sase ✓ ┐
│ ⌕ _                                                   │
│ ▸ All projects                     908 refs · clear   │  ← pinned + preselected only
│   sase           dev               259 · 31 open  ✓   │    when filtered and query empty
│   sase_blog      dev › sase         35 · 10 open      │
│   sase_post_blog dev › sase         10 · 7 open       │
│   bob            dev               250 · 1 open       │
│   job_update_cv  job                 5 · closed       │  ← dimmed
│   ── Areas ──                                         │
│   dev                              557 · 34 open      │
│   job                               50                │
│ ⌃N/⌃P move · ↵ filter · esc close                     │
└───────────────────────────────────────────────────────┘
```

- **Rows** are derived from the in-memory library, with no bob call on open. Each project
  or area appears if it is in some item's `parentChain` *within the current kind scope*,
  ignoring the query and the current project filter so Bryan can switch projects. Book
  projects are dropped per A7. Crumbs come straight from the chain: the entries after a row
  are its ancestors. That matches the crumbed task-home menus capture just gained
  (`18f8b442`).
- **Order (empty query):** "All projects" (only when filtered), then projects, then areas.
  Within each group: open-ref count descending, then total descending, then route. The
  active filter row wears ✓. An MRU boost is an optional later refinement.
- **Typed query:** local ranking with the panel's existing word-prefix and fuzzy matcher.
  Snake_case segments count as words, so `blog` → `sase_blog` and `post` →
  `sase_post_blog`. It also matches `project_name_aliases` if Bob later reports them on the
  chain.
- **Selection is by key** (route, or an `__all__` sentinel), never by index
  ([decisions:relation-card-tab-accepts-ctrl-d-hides]), so a library refresh under an open
  card never moves the highlight.
- **Keys:** ⌃N/⌃J/↓ and ⌃P/⌃K/↑ move (wrapping). Return or Tab applies and closes. Choosing
  the active project again just closes. Esc and ⌃[ close without change, and q closes
  through Esc's dispatch whenever the filter field isn't consuming text
  ([decisions:q-and-ctrl-bracket-mirror-esc]). ⌘P closes.
- **VoiceOver:** "Filtered to sase, 259 references", and "Project filter cleared".

**Surfaces:** the search-bar token is an accent capsule with a folder glyph, the route, and
✕, placed beside the scope token. The ⌘K menu gains "Filter by Project…". The widest footer
hint variant gains "⌘P Project". Update `docs/refs.md` (key table, Data, Updates, Tabs) and
`docs/keyboard.md`.

**Older bob:** if no row in the snapshot has `parent_chain`, ⌘P raises a one-line warning
banner ("Project filter needs a newer bob — update bob-cli") instead of opening a degraded
direct-parent picker. Bryan's hosts track master, so this window is short, and a single
code path is easier to keep correct.

### 6.3 Data flow

```mermaid
flowchart LR
  V[(Bob vault<br/>parent: links)] -->|HomeResolver walk| L["bob ref list -f json<br/>+ parent_chain per row"]
  L --> C[RefsLibrary snapshot<br/>refs-snapshot.json]
  C --> R["RefsRanker.listing<br/>kind scope ∧ project ∈ parent_chain"]
  C --> P["⌘P card rows<br/>union of chains + counts"]
  P -->|Return| F[projectFilter<br/>in remembered view]
  F --> R
```

*Figure: where project membership is decided. Bob decides the ancestry once per snapshot,
and the Mac only checks membership and counts rows.*

## 7. Implementation plan

**Phase 1, bob-cli (size S):** add `parent_chain` to `RefRow` and compute it in the
`list`/`find`/`show` assembly. Add tests on the synthetic vault, document it in
`docs/ref.md`, bench it, and land with `feat(ref):`.
*Optional:* add `bob ref list --under NOTE`, which filters on the same chain. It gives the
CLI an exact twin of the panel's membership rule, and a cheap oracle for Mac golden tests.

**Phase 2, bob-mac-capture (size M), after a bob carrying phase 1 is on the hosts:**
1. `RefsCore`: decode and encode `parent_chain`; add `RefsProjectFilter` and the ranker and
   Tabs filter parameter; add `RefsProjectPickerCard` pure state (rows, ordering, the
   pinned-All rule, key handling). Unit tests cover subtree membership, the A4 All rule,
   A7 book omission, the closed and area groups, key-based selection across a refresh, and
   decoding older-bob output.
2. App: router entry (with a router test), panel-model state and resets,
   `deleteBackwardOnEmpty` order, card view (reusing the Change Parent card chrome), search
   bar token, ⌘K action, footer hint, empty state, VoiceOver, and the older-bob banner.
3. `refs-rank --project ROUTE` so tuning output matches the panel.
4. Docs: `docs/refs.md` and `docs/keyboard.md`. Run `just docs-check`.
5. Verification per the repo's `AGENTS.md`: `just portable-check`, a scratch
   `bundle.sh` plus `just typecheck-tests` on the mac, `Scripts/macos-ci-check` before
   landing, and watching the exact-SHA macOS run to green after the push.

**Memory follow-up:** after the feature ships, the [glossary:ref-panel] definition should
name ⌘P and the project token. That change goes through `/sase_memory_write`. No new
decision record seems necessary unless Bryan rules on A1/A2 and wants the "membership is
Bob's parent walk" rule recorded.

## 8. Open questions for Bryan

1. **A1, subtree:** is "`sase` includes `sase_blog`'s refs" what you want? (Recommended:
   yes.)
2. **A2, areas:** include areas below projects, or keep it strictly projects?
3. **A3, closed projects:** keep them visible (dimmed)? (Recommended: yes, since the
   library is mostly finished reading.)
4. **The "All" label:** "All projects", "All", or "Clear project filter"?
5. **Later idea, not proposed now:** an inline `@sase` token typed in the Refs search field
   (echoing capture's "@ says where", [decisions:capture-sigils-say-where-what-how]). It
   could reuse the same filter state once ⌘P exists.

## 9. Recommended solution

Build ⌘P as **a second scope axis for Bob Refs, with membership decided by Bob.**

1. **bob-cli first:** add an additive `parent_chain` field to `bob ref list`/`find`/`show`
   rows, holding the area and project notes on `HomeResolver`'s parent walk, nearest first,
   with a `closed` flag on projects. Legacy `type: ref` collection notes are walked
   through, not emitted. `schema_version` stays 1 and the commit is `feat(ref):` with no
   `!`.
2. **Then Bob Refs:** ⌘P opens a local, key-selected picker of every project (then area)
   that has refs in the current kind scope, with crumbs and counts, closed projects dimmed,
   and book projects omitted. Choosing a row sets a `projectFilter` that admits a ref when
   the route is in its `parent_chain`. That gives subtree semantics, applied on the same
   line as the kind scope, so browse sections, Newest, Tabs, the counts, and search all
   compose with it unchanged.
3. **Honor the task's "All" requirement** by pinning "All projects" first whenever a filter
   is active, preselected while the card's query is empty. Typing selects the top match
   instead.
4. **Make it feel native:** add a search-bar token with ✕, Backspace-on-empty and ⌃C
   clearing, the remembered-view lifetime and resets the kind scope already has, "Filter by
   Project…" in ⌘K, "⌘P Project" in the footer, Esc/q/⌃[ handling, and VoiceOver
   announcements. Keep ⌘P out of the Highlights takeover.

This delivers what the task asks, fixes the one place a literal implementation would
mislead (direct-parent filtering), keeps [decisions:mac-capture-is-a-thin-client] intact,
and reuses existing patterns: the scope filter line, the token, the Change Parent card
state, and `HomeResolver`. The total is a small bob-cli phase plus a medium Mac phase.
