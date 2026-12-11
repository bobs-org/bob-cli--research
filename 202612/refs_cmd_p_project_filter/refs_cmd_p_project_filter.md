# Cmd-P scope filter for Bob Refs — consolidated research

> **Research query:** What is the best way to implement the `^cmd-p-ref-key` task in `~/bob/bob.md`, and is the plan a good idea at all? Critique it, say whether a different approach would be better, clearly call out any justified adjustments to the requirements, and end with a recommended solution.

![Infographic: Cmd-P for Bob Refs, build it with project subtrees and legacy collections — design for the 908 PDF-backed refs the panel shows (37 open, 32 direct parents); direct-parent matching is too narrow, since picking sase would hide 22 of its 31 open refs; one hybrid rule matches the direct parent or an ancestor in parent_chain; a familiar panel-local picker lists projects, areas, then legacy parents; ship in two phases, bob-cli adding parent_chain and then the Mac app filtering the cached snapshot.](refs_cmd_p_project_filter_infographic.png)

## Bottom line

**Build it**, in two phases:

1. **[bob-cli](#phase-1-in-bob-cli) (size S, lands first):** add one additive JSON field, `parent_chain`, to
   `bob ref list` / `find` / `show` rows — the area and project notes on
   `HomeResolver`'s parent walk from the row's parent, nearest first, with a `closed`
   flag on projects. No schema bump, no `!`.
2. **[bob-mac-capture](#phase-2-in-bob-mac-capture) (size M):** Cmd-P opens a local, key-selected picker in Bob Refs;
   committing a route sets a scope filter that behaves exactly like the kind scope
   (token, Backspace peel, Ctrl-C, remembered view). Membership is one [hybrid
   predicate](#legacy-collections-must-stay-reachable): a ref is in scope when the chosen route **equals its direct
   `parentRoute`** or **appears in its `parent_chain`**.

The task's interaction spec (Cmd-P prompt; "All" first and preselected when filtered so
bare Return clears) is kept verbatim. The one requirement adjusted in substance is what
"filter by project" means: [subtree membership decided by bob](#direct-parent-vs-subtree), not direct-parent string
equality, plus areas and legacy ref collections in the picker. The [adjusted
requirements](#adjusted-requirements) section calls out every adjustment.

## The task as written

`~/bob/bob.md:57` (Next & In Progress, created 2026-12-09, kept once):

> Add `<cmd+p>` keymap to ref panel that allows you to filter refs by project!
>
> - [ ] This keymap should trigger a prompt from the bob-mac-capture app's ref panel
>   that allows the user to filter by a specific project.
> - [ ] When the panel is already filtered by project, the first choice of this menu
>   should be "all" (or something like that), which switches back to no project
>   filtering (this option should be selected if the user hits `<enter>` without using
>   `<ctrl+n/p>` to select a project first).

"Ref panel" is Bob Refs, the reference-library panel of bob-mac-capture
(`docs/refs.md` there). This is not Obsidian's palette and not Bob Command Mode.

### Inputs and evidence

Task: `~/bob/bob.md` `^cmd-p-ref-key`. Lead consolidation of four independent reports
(`__cdx`, `__cld`, `__grk`, `__mus`, siblings in this directory) plus the lead's own
verification. Evidence date 2026-12-11: bob-cli `1fdef9b1`, bob-mac-capture `18f8b442`,
live snapshot `bob ref list -R all -A -f json` (1,510 rows, 1.66 MB). Every load-bearing
number below was recomputed by the lead, not inherited.

## Agreed facts

All four reports and the lead's re-verification agree on the following:

- **The panel shows only PDF-backed rows.** `RefItem.make` returns nil without a safe
  `source_pdf` (`Sources/RefsCore/RefsModel.swift:399`). Visible set today: **908 of
  1,510** rows, with **32 distinct `parent` values** and **37 open** (35 queued, 2
  started); 813 finished, 58 dropped. The library is mostly history, so the filter's
  main value is scoped browsing and search of past reading, with the open queue second.
- **Cmd-P is free in the panel.** `RefsKeyRouter.swift:154` maps `KeyCode.p` only for
  Control (move previous). Events are gated on the panel being key, so Highlights keeps
  Cmd-P as Print; no global chord is involved.
- **There is an obvious seam for the filter.** The kind scope is applied before
  ranking at `RefsRanking.swift:642` (`items.filter { scope.contains($0.kind) }`);
  browse sections, Newest grouping, Tabs, counts, and search all run on what remains. A
  second membership filter belongs on that same line.
- **Typed search is not a substitute.** `parentLabel` is only a T3 secondary field, so
  typing `sase` mixes in title hits and, worse, any query flattens the NEW / Now /
  Reading / Next / Ready browse sections into one ranked list. A scope filter keeps
  browse mode.
- **Identity must be `parentRoute`, never `parentLabel`.** The label strips `_ref` on
  legacy rows for display, which would conflate `sase_ref` with `sase`.
- **The picker pattern already exists.** Change Parent (`RefsReparentCard`) is a
  pure-state, type-to-filter card with Ctrl-N/P and key-based (never index-based)
  selection; its write/dry-run machinery is the part *not* to copy.
- **`bob ref list -P` exists** and does ASCII case-insensitive **direct-parent**
  equality (`src/native/ref_library/list.rs`), with alias resolution on input.
- **Governing decisions:** `decisions:mac-capture-is-a-thin-client` (bob owns
  semantics; the app "may filter or rank what `bob` returned"; JSON grows additively
  via `decodeIfPresent`), `decisions:reference-parent-is-projected-eagerly` (the
  `parent` field is authoritative residence), `decisions:route-scopes-cover-task-homes`
  (D6: ancestry/roles come from `HomeResolver`, never a re-derived client walk),
  `decisions:books-are-read-chapter-by-chapter`, `decisions:q-and-ctrl-bracket-mirror-esc`,
  `decisions:bob-cli-releases-ride-a-daily-train`.

## Where the reports disagreed and how each conflict resolves

### What the panel shows

**grk's premise corrected.** grk analyzed all 1,510 snapshot rows and concluded the open queue lives in `*_ref`
inboxes (`agent_ref` 106 open, `claude_code_ref` 59, …) across 74 parents. Verified:
those rows have **no PDF and never reach the panel**. The visible open queue is 37
rows, led by `sase` (9) and its sub-projects. grk's project-only-is-too-narrow point
survives in reduced form: legacy ref collections still hold **318 visible rows**
(`obsidian_ref` 262, `sase_ref` 48, `memory_ref` 4, `bob_ref` 3, `dev_ref` 1), so a
strict `type: project` picker is wrong — but the picker domain is the 32 visible
parents, not 74.

### Direct parent vs subtree

**The central design call.** cdx, grk, and mus recommended Mac-only exact `parentRoute` equality; cld recommended
subtree membership via a new bob-computed `parent_chain`. The lead recomputed cld's
numbers from the snapshot plus vault frontmatter walks, and they are right:

| Scope | Direct refs | Subtree refs | Direct open | Subtree open |
| --- | ---: | ---: | ---: | ---: |
| `sase` | 148 | **259** | 9 | **31** |
| `bob` | 247 | 250 | 1 | 1 |
| `dev` (area) | 41 | **557** | 2 | **34** |

The single most likely pick, `sase`, under direct-parent semantics silently hides 111
of its 259 refs and **22 of its 31 open refs**, which sit in nine sub-projects
(`sase_blog`, `sase_post_blog`, `sase_pre_blog`, `sase_memory`, …) and in the legacy
`sase_ref` collection (48 refs whose chain is `sase_ref → sase → dev`). A "filter by
project" whose headline answer is wrong for the project Bryan files most reading under
is not worth shipping narrow-first and re-educating later.

The direct-parent camp's real objection was cost, not semantics: cdx warned subtree
"requires a separate, explicit backend contract" and all three wanted to avoid a
cross-repo phase. That cost is small and the machinery is sanctioned: `HomeResolver`
already keeps a `residence_chain` (`src/native/pomodoro_homes/resolve.rs:154`) and
`ref_library/today.rs:657` already constructs a resolver. `decisions:route-scopes-cover-task-homes`
D6 explicitly rejected re-deriving ancestry with an "easy walk" (it misses
`root: true`, orphans, inbox parents, canonical link resolution), which rules out a
Swift-side walk and makes bob the only legitimate ancestry authority — exactly the
thin-client split. The daily release train means roughly one day between phases.

**Resolution: subtree membership, computed by bob (cld's architecture).** cdx's warning
against shipping *both* a direct mode and a recursive mode as user-facing choices
stands: there is one membership rule, [below](#legacy-collections-must-stay-reachable).

### Legacy collections must stay reachable

**The lead's adjustment to cld.** Under cld's pure-chain predicate, `obsidian_ref` rows (262 refs, 29% of the panel) get
`parent_chain: []` (their walk — `obsidian_ref → zorg_ref → ref …` — never reaches an
area or project) and would be reachable under no pick at all; cld called that correct,
but it deletes a browse capability the direct-parent designs had. The fix is the
**hybrid predicate**, one rule with no modes:

```
member(route, ref) =
    equalFold(route, ref.parentRoute)  OR  route ∈ ref.parent_chain
```

Picking `sase` gives the subtree (259, including `sase_ref` rows); picking
`obsidian_ref` or `sase_ref` gives that collection directly (262 / 48). Comparison is
ASCII case-insensitive, matching `-P`; no fuzzy matching, alias expansion, prefix
ancestry, or suffix stripping in membership (fuzzy matching is for *finding* picker
rows only).

### Picker candidate source

**Unanimous.** All four reports converge: candidates come from the **in-memory snapshot** (union of
visible rows' `parentRoute` and `parent_chain` entries), never from `capture-targets`,
which lists filing destinations — only 22 of the 32 visible parents appear there; it
drops closed projects (`job_update_cv`, `job_apply_to_databricks`, …) and every legacy
collection. `capture-targets` may *enrich* rows it knows (title, kind badge,
`project_name_aliases` for picker search) but never decides which rows exist.
`CaptureTarget.parent` is documented display-only; also do not infer residence from
`task.path` (it can name a `done/` archive or the ref note itself).

## Adjusted requirements

Every change is called out.

**R0 (kept verbatim).** Cmd-P, while Bob Refs is key, opens a searchable in-panel
prompt; when a scope filter is active, "All" is the first row and preselected so bare
Return clears the filter, closes the prompt, and returns focus to the search field —
and does nothing else (never also opens a PDF).

**A1 — membership is the hybrid subtree predicate (see [legacy
collections](#legacy-collections-must-stay-reachable)), decided by bob's
`parent_chain`.** This is the substantive change from the literal "filter by project".

**A2 — picker domain: projects, then areas, then legacy/other parents**, each row with
a kind badge, ancestor crumb (from the chain), and counts. Areas earn their place:
`dev` scopes 557 refs, and `job` / `love` hold 39 / 29 direct. Label the card
**"Filter by project or area"**; the token shows the bare route (e.g. `sase`).

**A3 — closed projects stay, dimmed with a "closed" caption.** 813 of 908 refs are
finished; past projects are exactly what history browsing needs.

**A4 — "All" is pinned first always, and preselected while the picker query is
empty.** Filtered + empty query + Return → clear (R0). Unfiltered + empty query +
Return → close unchanged (cdx's rule: an empty-query Return never changes anything).
Typing a query selects the best-matching real row; Return with zero matches does
nothing — "All" must never become the accidental default of a failed search. (grk's
alternative — preselect the selected ref's parent when unfiltered — is a nice later
refinement, not v1.) [The picker Return diagram](#figure-picker-return) lays the four
Return outcomes side by side, showing how an empty or typed query and an active scope
decide between them.

<div id="figure-picker-return">

```mermaid
---
title: "Proposed: Return before manual picker navigation"
accTitle: "Return before manual picker navigation"
accDescr: "Alternative branches show how an empty query, active scope, and real matches control Return. This is the automatic selection behavior before manual navigation."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 12
    wrappingWidth: 160
---
flowchart TD
  EMPTY{{"`**Picker query empty?**`"}}
  ACTIVE{{"`**Scope active?**`"}}
  MATCH{{"`**Any real matches?**`"}}
  CLEAR["`**All**<br/>Clear scope; close`"]
  CLOSE["`**All**<br/>Close unchanged`"]
  COMMIT["`**Best match**<br/>Commit route`"]
  KEEP["`**No match**<br/>Do nothing`"]
  EMPTY -.->|Yes| ACTIVE
  EMPTY -.->|No| MATCH
  ACTIVE -.->|Yes| CLEAR
  ACTIVE -.->|No| CLOSE
  MATCH -.->|Yes| COMMIT
  MATCH -.->|No| KEEP
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class EMPTY,ACTIVE,MATCH decision
  class CLEAR,CLOSE,COMMIT outcome
  class KEEP muted
  class EMPTY,ACTIVE,MATCH,CLEAR,CLOSE,COMMIT,KEEP proposed
```

_Default selection makes Return clear an active scope, close unchanged, choose the best match, or do nothing when no match exists._

</div>

**A5 — the filter is a second scope axis with exact kind-scope parity.** Stored
separately from query/kind/order; combined as
`usable ∧ scope-filter ∧ kind ∧ query` at the ranker seam; removable token in the
search bar (after Tabs/Newest, beside the kind capsule); Backspace on empty query peels
Tabs/Newest, then the scope token, then kind; Ctrl-C resets it; it joins
`RefsRememberedView` (survives hide/show and Ctrl-Tab, resets on the existing
fresh-default paths and qualifying new-arrival resets, restored by temporary
Highlights-key sessions); memory-only, never persisted to disk.

**A6 — Cmd-P is panel-local only.** Never a global or Highlights-takeover chord; ignore
Caps Lock; pass through during IME composition; Ctrl-P stays "move previous".

**A7 — book projects get no picker rows.** A `book_<id>` project whose only ref is its
own book is noise (`decisions:books-are-read-chapter-by-chapter`); the book stays
reachable through its ancestors via the chain (e.g. `book_four_thousand_weeks` under
`gtd`).

**A8 — bob owns ancestry; the contract grows additively.** No `schema_version` bump,
`feat(ref):` with no `!`, no `Cargo.toml`/`CHANGELOG.md` edits, ships on the daily
train (`decisions:bob-cli-releases-ride-a-daily-train`). Do **not** change
`bob ref list -P`'s direct-parent semantics.

## Recommended design

![Bob computes each row's ancestry once per snapshot; the Mac derives picker rows and
checks membership locally with one predicate. Dashed pieces are
new.](refs_cmd_p_project_filter__final_assets/membership_split.png)

**Caption.** Which repo decides scope membership: bob-cli emits `parent_chain` on every
`ref list` row (phase 1, dashed); Bob Refs derives picker rows from the cached snapshot
and applies `route == parentRoute OR route ∈ parent_chain` at the existing ranker seam
(phase 2, dashed). Rendered 420×1168 px, fit 76.4%, Mermaid CLI 12.0.0 with the
PDF-mirroring config.

### Phase 1 in bob-cli

Size S. Add `parent_chain` to every `bob ref list` / `find` / `show` row, after `parent`:

```jsonc
"parent": "sase_blog",
"parent_chain": [
  { "route": "sase_blog", "kind": "project", "closed": false },
  { "route": "sase",      "kind": "project", "closed": false },
  { "route": "dev",       "kind": "area" }
]
```

- **Semantics:** area and project notes on `HomeResolver`'s walk from the row's parent
  note, nearest first, including the parent itself when it is a home. Intermediate
  `type: ref` collections, notebooks, and records are walked *through* but not emitted
  (a `sase_ref` row reports `[sase, dev]`). `root.md` is never emitted. `[]` when the
  parent is missing, unresolvable, or the walk reaches no home (the `obsidian_ref`
  rows). `closed` from the same project-lifecycle helper `bob projects` uses.
- **Computation:** one `HomeResolver::new(DiskHomeSource::new(bob_dir))` per command,
  memoized per distinct parent (32 across 908 PDF rows; 74 across all 1,510). Bench
  `bob ref list -R all -A -f json` before/after against the ~0.8 s / 1.66 MB baseline;
  the route-scope role pass measured ~0.7 ms over 63 homes, so expect noise-level cost.
- **Tests:** synthetic vault covering sub-project depth, `root: true`, a `type: ref`
  intermediate, an orphan, an inbox area, a closed project, a book project, a `done/`
  archived task, a path-link parent (`[[bob.md|bob]]`), and a cycle.
- **Docs:** `docs/ref.md` JSON section. Planner must read `sase/memory/cli_rules.md`
  and `sase/memory/docs.md` before this phase.
- **Deliberately deferred:** a `--under NOTE` CLI flag (cld's optional twin). Tests can
  assert on the field directly; add the flag only if a real CLI workflow asks for it.

### Phase 2 in bob-mac-capture

Size M, after a bob carrying phase 1 is deployed.

**RefsCore (pure, portable-testable):**

- `RefRecord`/`RefItem` gain `parentChain` via `decodeIfPresent` (and the custom
  `encode(to:)` so `refs-snapshot.json` round-trips it). `nil` = older bob; `[]` = no
  home.
- A scope-filter value (`all` or one route) with the hybrid `admits(item)` predicate in
  one small shared comparison helper.
- `RefsRanker.listing` (and `RefsTabsRanker.listing`) take the filter and apply it at
  the `RefsRanking.swift:642` seam, **before** counts, browse sections, search ranking,
  and Newest grouping — never as a post-filter on rendered rows, which would skew
  section counts and caps. Ranking scores are unchanged. Tabs under an active filter
  follows the existing non-All kind-scope rule: only tabs unambiguously matched to an
  admitted ref; collision and unmatched tabs appear only with no filter. Matching runs
  against the full library *before* filtering so filtering can never turn a collision
  into a false unique match.

[The Tabs identity diagram](#figure-tabs-identity) shows the check order: identity
resolves against the full library first, so only an unambiguous match to an admitted
ref survives an active scope.

<div id="figure-tabs-identity">

```mermaid
---
title: "Proposed: which tabs survive an active scope?"
accTitle: "Resolve tab identity before scope filtering"
accDescr: "Match each tab against the full library first. Under an active scope, only unambiguous matches to admitted references survive. Filtering cannot manufacture a unique match."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 200
---
flowchart TD
  FULL["`**Match each tab**<br/>Use the full library`"]
  UNIQUE{{"`**Unambiguous reference match?**`"}}
  ADMIT{{"`**Matched reference admitted?**`"}}
  SHOW["`**Show tab**`"]
  HIDE["`**Exclude tab**`"]
  FULL -.->|Resolve identity first| UNIQUE
  UNIQUE -.->|Yes| ADMIT
  UNIQUE -.->|Collision or unmatched| HIDE
  ADMIT -.->|Yes| SHOW
  ADMIT -.->|No| HIDE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class UNIQUE,ADMIT decision
  class SHOW outcome
  class FULL,HIDE muted
  class FULL,UNIQUE,ADMIT,SHOW,HIDE proposed
```

_Resolve tab identity before filtering; an active scope shows only unambiguous matches to admitted references._

</div>

**Picker card (new files, modeled on Change Parent's chrome and pure state; no
write/dry-run machinery):**

- Rows derived on open from the in-memory items: union of `parentRoute` values and
  chain entries, within the current kind scope, ignoring the query and the current
  scope filter (so you can switch scopes); counts per row computed the same way. Omit
  book-project rows (A7). Snapshot rows and counts on open so a background refresh
  cannot move the highlight; commit a frozen **route key**, never an index; revalidate
  against the latest snapshot on commit and keep the picker open with a brief note if
  the route vanished.
- Order: All; then projects (open first, closed dimmed); then areas; then legacy/other
  parents — within each group open-count desc, total desc, route asc. Enrich labels,
  kind badges, and alias search terms from the shared capture-targets cache when the
  route is known there.
- Keys: type to filter (snake_case segments count as word starts, so `blog` finds
  `sase_blog`); Ctrl-N/P and ↑/↓ move (wrapping); Return commits; Esc and Ctrl-[ cancel
  one layer; `q` closes via Esc's dispatch except inside the filter field
  (`decisions:q-and-ctrl-bracket-mirror-esc`); repeated Cmd-P focuses/toggles rather
  than stacking; opening while another card is open replaces it per the existing
  rules; Tab must not fall through to the panel's "open PDF".
- Commit preserves the selected ref when still eligible, else selects the first result;
  cancel changes nothing. Selecting the active route again just closes.

**Panel model:** filter state per [A5](#adjusted-requirements) (remembered view, resets, Backspace peel order,
re-rank-select-first on change). Empty state names the scope and offers the clear:
"No references in `sase` — ⌘P or ⌫ clears". VoiceOver announces "Filtered to sase,
259 references" / "Scope filter cleared".

**Refresh correctness (cdx's catalogue — these are acceptance criteria, not polish):**

- On library publication, reconcile eligibility while preserving row order where
  possible; a row moved out of scope stops being actionable.
- A selected row turned ineligible by a background refresh clears actionable selection
  rather than letting the next Return open whichever row inherited its index; guard
  `openSelected` on current eligibility as well as identity.
- Arrivals are admitted (and announced) only when they pass the active filter; the open
  picker counts as user interaction for the untouched-show arrival reset, and joins the
  existing "card open" guards.
- After Change Parent moves the selected ref out of scope, keep the scope and explain;
  never auto-clear the filter to follow it. A scope whose last ref disappears keeps its
  token and shows zero results with the clear hint.
- Failed refreshes keep the last good snapshot and its scope; a transport failure is
  never an empty catalog.

**Older bob:** if no snapshot row carries `parent_chain`, Cmd-P shows a one-line banner
("Scope filter needs a newer bob") instead of a degraded direct-parent picker — one
code path, and the window is about one release-train day.

**Surfaces and docs:** search-bar token with ✕; "Filter by Project or Area…" in the ⌘K
menu; "⌘P Scope" in the widest footer-hint variant; optional `refs-rank --project`
flag for tuning parity; `docs/refs.md` (key table, Data, Updates, Tabs) and
`docs/keyboard.md`; `just docs-check`. The main repo's mirrored Mac docs are not the
edit location.

### Verification and delivery

- **Phase 1:** cargo tests on the synthetic vault; bench before/after; normal bob-cli
  CI; ships on the next daily release automatically — no release PR, no version edits.
- **Phase 2 tests:** router (Cmd-P maps, Ctrl-P unchanged, Caps Lock, IME); RefsCore
  identity (`sase`/`sase_ref`/`sase_blog` distinct; hybrid predicate; nil vs `[]`
  chain; case behavior); picker (A4 rules, zero-match Return, cancel, refresh under
  open card); listings (filter × kind × query × Newest × Tabs with consistent counts);
  panel model (peel order, Ctrl-C, remembered view, Highlights-key session, arrival
  reset); plus a design fixture for token and card. Extend the existing
  `RefsModelTests` / `RefsRankingTests` / Tabs / `RefsPanelModelTests` /
  `RefsKeyRouterTests` suites; synthetic fixtures only, no live-vault content.
- **Process:** per bob-mac-capture `AGENTS.md` — `just portable-check`, scratch-copy
  compile/typecheck on the Mac when available, `Scripts/macos-ci-check` before landing,
  and watch the exact-SHA macOS CI run to green with `/sase_monitor` after every push
  (GitHub Actions is the only gate for macOS targets).

## Alternatives rejected

| Approach | Why rejected |
| --- | --- |
| Type the project into the existing search | Fuzzy T3 match is not membership; flattens browse sections; mixes title hits. |
| Direct-parent equality only, Mac-only (cdx/grk/mus) | [Verified wrong grain](#direct-parent-vs-subtree): `sase` would hide 111/259 refs and 22/31 open ones; re-teaching semantics later is worse than one extra small phase now. |
| Pure chain membership, legacy collections unreachable (cld as written) | Deletes the ability to scope to `obsidian_ref` (29% of the panel); hybrid predicate keeps it at no extra concept. |
| Swift-side ancestry walk over `capture-targets.parent` | Second implementation of the walk, rejected by `decisions:route-scopes-cover-task-homes` D6; targets drop closed projects and collections (22 of 32 parents covered); `CaptureTarget.parent` is display-only. |
| Re-fetch `bob ref list -P` per pick | ~0.8 s subprocess per pick; forks the snapshot cache, NEW marks, arrivals, `-g` backfill; new failure modes. Keep `-P` as a diagnostic oracle. |
| `capture-targets` as the candidate list | Wrong catalog: filing destinations, not holdings. Enrichment only. |
| `project:foo` / `@foo` query operator | Undiscoverable, adds a query language; revisit only as a later power-user alias for the same filter state. |
| Separate user-facing "direct" and "recursive" modes | Adds a decision to every use; one hybrid predicate covers both needs. |
| New `bob ref parents` catalog command | The row field is simpler, keeps one snapshot, and serves any future client. |

## Open questions with recommended defaults

1. **Subtree membership (A1)?** Default **yes** — hybrid predicate; the [verified `sase`
   numbers](#direct-parent-vs-subtree) decide this.
2. **Areas in the picker (A2)?** Default **yes**, grouped after projects; drop the
   group later if unwanted — nothing else changes.
3. **Legacy collections pickable ([see above](#legacy-collections-must-stay-reachable))?** Default **yes**, grouped last with an
   "inbox/collection" badge.
4. **Closed projects (A3)?** Default **keep, dimmed**.
5. **Book-project rows (A7)?** Default **omit**; reachable via ancestors.
6. **Unfiltered empty-query Return (A4)?** Default **close unchanged**; grk's
   "preselect the selected ref's parent" is a candidate follow-up.
7. **Card/label wording?** Default title "Filter by project or area", token = bare
   route, footer "⌘P Scope". Pure cosmetics; the planner may defer to Bryan.
8. **Older-bob behavior?** Default **banner, no degraded picker**.
9. **`--under` CLI flag?** Default **no** for v1.
10. **New decision record?** Default **yes, after shipping**: record "reference scope
    membership is bob's parent walk (`parent_chain`), hybrid with direct parent" so the
    next surface reuses it; goes through the normal memory-write path.

## Follow-ups outside this task

- Update the `glossary:ref-panel` strand (name ⌘P and the scope token) after shipping —
  via `/sase_memory_write` or a memory task bead, never a direct edit.
- Later refinements parked: grk's inspector parent-chip as a mouse twin of the same
  filter; cld's `@route` search-field token; MRU ordering in the picker.

## Recommended solution

Ship `^cmd-p-ref-key` as a two-phase feature. Phase 1 in bob-cli adds the additive
`parent_chain` field (HomeResolver ancestry, areas and projects only, `closed` flags,
`[]` when no home) to `bob ref list` / `find` / `show` rows — `feat(ref):`, schema 1,
daily train. Phase 2 in bob-mac-capture adds Cmd-P (panel-local, Caps-Lock-insensitive,
IME-safe) opening a Change-Parent-styled, key-selected picker over the snapshot's
projects, areas, and legacy parents with counts and crumbs; committing a route sets a
scope filter applied at the kind-scope seam with the hybrid predicate
`route == parentRoute OR route ∈ parent_chain`, surfaced as a removable search-bar
token with full kind-scope lifecycle parity; "All" is pinned first and preselected on an
empty picker query so bare Return clears an active filter, exactly as the task asks.
