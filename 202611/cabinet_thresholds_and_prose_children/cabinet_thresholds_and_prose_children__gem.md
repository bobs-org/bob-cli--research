# Cardinality-Based Cabinet Defaults and Child Prose Cabinet

**Date:** 2026-11-28
**Scope:** `bob-plugins` (`bob-ledger-tools`), `bob-cli` (docs/memory only in recommended path), `chezmoi` (`home/dot_config/bob/config.yml`), and empirical audit of Bryan's live vault (`~/bob`)
**Governing Decisions:** `decisions:cabinets-absorb-catalogs-at-render-time`, `decisions:prose-notes-are-owned-prose`, `decisions:notebook-routes-write-notes`, `decisions:tree-notes-walk-sibling-rings`, `decisions:bank-hub-is-path-canonical-never-area`

---

## Executive Summary

1. **Is cardinality-based default expansion a good idea?** **Yes — strongly.** Static `open`/`closed` defaults per card type fail on real hub notes where the same cabinet varies by an order of magnitude across notes (in `~/bob`, `Notebooks` has **1–4** items on 12 hosts and **18** on `dev.md`; `Projects` has **1–4** items on 19 hosts and **61** on `sase.md`). Threshold-based defaults turn small waypoint lists into zero-click navigation while keeping large encyclopedic catalogs folded out of the way of `## Tasks`.
2. **Is the new child Prose cabinet a good idea?** **Yes — with one decisive architectural adjustment (A1).** Build `Prose` as a **derived, render-time content cabinet backed by `bob-ledger-tools`'s existing `navGroupsTree` index**, *not* a bob-owned `## Prose` Markdown catalog. A stored `## Prose` section would violate `decisions:prose-notes-are-owned-prose` whenever a prose note parents another prose note, duplicate `bob prose extract` stubs, and exclude non-area/project parents. Meanwhile, `navGroupsTree` already maintains the exact sorted list of direct child prose notes for every note in the vault (`rings.get("prose||" + path)`) with zero subprocesses, zero vault writes, and exact parity with `]n`/`]N`.
3. **Key adjustments & hidden bugs found:** Seven explicit adjustments (**A1–A7**) tighten the config grammar (`{ max: N, min?: M }` instead of unquoted `<=`/`>=` strings that risk YAML folded-scalar parse errors), define exact per-cabinet cardinality and async fail-closed semantics, and fix **four concrete bugs** discovered in `bob-ledger-tools` (`outline` toggle broken in `240we`, `data-card-fold="prose"` collision, `🧩` owner-group headers miscounted in `241al`, closed projects mislabeled as `nested` in `241al`, and first-press `-`/`_` toggle no-op without live cardinality).
4. **Recommended `chezmoi` defaults:** Keep built-in plugin defaults `closed`; configure `all.{areas,projects,notebooks,albums,prose}: { max: 5 }` and keep `album.schema: open` while leaving `properties`, `outline`, `setup`, and `records` closed. Simulated across all ~5,800 notes in `~/bob`, every daily workhorse opens **1–5** waypoint rows, worst-case hub expansion is **9** compact rows (`love.md`), and every large catalog (`dev.md` 18 notebooks, `sase.md` 61 projects, `gtd.md` 6 nested areas, `bob.md` 8 projects, all 6 albums' 12–106 records) stays cleanly folded.

---

## 1. Current Architecture & Governing Decisions

### 1.1 Existing Cabinet System (`bob-plugins`)

Commit `15c2410d` (*"feat(ledger-tools): cabinets start closed, configurable per card type"*) established the current configuration and state architecture in `plugins/bob-ledger-tools/src/`:

- **Vocabulary & canonical stack order (`240wa-plugin-cabinet-model.js`):** Nine frozen kinds ordered by numeric `rank`:
  `areas` (10) → `projects` (20) → `notebooks` (30) → `albums` (40) → `records` (50) → `outline` (60) → `schema` (70) → `setup` (80) → `properties` (100, always last).
  Keyboard `_` numbers extras upward from `1` just above `Properties` (`__` toggles `1`, `-` toggles `Properties`).
- **Config loader (`240wn-plugin-cabinet-defaults.js`):** Reads `cabinets:` from Bob's `config.yml` using `fs.readFileSync` + Obsidian `parseYaml` with a `stat`-keyed cache (`mtimeMs` + `size`). Currently accepts only `"open"` or `"closed"` (case-insensitive, trimmed). Precedence is first-match-wins:
  `(type, cabinet)` → `(type, all)` → `(all, cabinet)` → `(all, all)` → built-in `closed`.
  Invalid entries warn once per config fingerprint and are ignored individually; mobile, missing file, non-mapping `cabinets`, or YAML parse errors fall back to `closed`. `bob-cli` ignores the `cabinets:` block (`docs/reference/configuration.md:116-128`).
- **Session state (`240wb`, `240p`, `241v`, `248c`, `249n`):** Open/closed is strictly session-only view state (never frontmatter, never a vault write, never a `bob` spawn). Only explicit user toggles are stored; untouched cabinets re-evaluate config on repaint (`docs/cabinets.md:76`).
- **Content providers vs. delegated folds (`240wc`, `240wl`, `241al`, `241tb`):**
  - `areas`, `projects`, `notebooks`, `albums`, and `records` are registered content providers that absorb bob-owned Markdown callouts (`[!areas]`, `[!projects]`, `[!notebooks]`, `[!albums]`, `[!records]`) at render time.
  - `schema` (album), `setup` (bank), and `outline` (prose) are delegated fold controls (`PROPERTY_CARD_CABINET_FOLD_KINDS: { album: "schema", bank: "setup", prose: "outline" }`) wrapped into the stack by `propertyCardCabinetsAssemble` (`240wl:318-331`).
  - `properties` is the shared foot (`240o`, `240p`, `240r`), appended by every Property Card species.
- **Tree-note index (`296h`, `296i`):** `BobLedgerToolsNavGroupsTreeMixin` already scans all Markdown files via `metadataCache`, classifies `area`, `project`, `notebook`, and `prose` (including legacy `[[article]]`, skipping `done/` and excluded dirs), resolves every note's `parent:` wikilink to a canonical path, and builds sorted sibling rings `rings.get("prose||" + parentPath)` updated incrementally on `vault` and `metadataCache` events.

### 1.2 Governing Decisions That Constrain This Design

| Decision | Binding constraint on this work |
| --- | --- |
| `decisions:cabinets-absorb-catalogs-at-render-time` | Existing bob-owned Markdown catalogs stay byte-for-byte bob's and fail open on any uncertainty. Does **not** require non-catalog cabinets (like `Outline`, or a derived `Prose` cabinet) to write Markdown catalogs. |
| `decisions:prose-notes-are-owned-prose` | Prose notes are author-owned writing: bob formats layout and section numbers **but never changes a word or adds structure**. Legacy `[[article]]` stays an alias. Therefore, bob **cannot** inject a machine-owned `## Prose` catalog into a parent prose note. |
| `decisions:tree-notes-walk-sibling-rings` | Area, project, notebook, and prose notes walk derived same-type sibling rings grouped by resolved `parent`, sorted by `(folded label, path)`, with **nothing written to the vault**. A derived `Prose` cabinet matches `]n`/`]N` order 1-to-1. |
| `decisions:notebook-routes-write-notes` | Notebooks hold only note bullets (`## Notebooks` is bob-owned on area/project hosts). Notebooks cannot host bob-owned structural catalog callouts. |
| `decisions:bank-hub-is-path-canonical-never-area` | `bank.md` is a single-owner Bank Card hub, never an Area; its `Setup` cabinet is a singleton config dashboard. |

---

## 2. Empirical Vault Audit (`~/bob`)

All design choices and `chezmoi` defaults below are grounded in measurements taken directly from Bryan's live vault on 2026-11-28 (`bob areas/projects/notebooks/albums/prose list -f json`, `bob bank config -f json`, and a read-only frontmatter scan excluding `done/` and system directories).

### 2.1 Card Species & Frontmatter Property Counts

| Card species | Live notes | Frontmatter keys (`Properties · N`) min / med / max | Notes |
| --- | ---: | :---: | --- |
| `area` | 18 | 3 / 5 / 8 | 13 host ≥1 content cabinet |
| `project` | 103 | 4 / 5 / 7 | 17 host ≥1 content cabinet (86 are leaves) |
| `notebook` | 39 | 3 / 10 / 10 | Many hold Zorg provenance keys under `Managed` |
| `album` | 6 | 7 / 8 / 10 | All 6 mount `Records` + `Schema` + `Properties` |
| `prose` | 1 | 3 / 3 / 3 | `sase_blog_contents.md` (`parent: "[[sase_blog]]"`, 14 sections, 306 words, 13 TODO, 4 findings) |
| `bank` | 1 | 4 / 4 / 4 | `bank.md` (`Setup`: 1 account, 25 categories, 10 rules) |
| `record` | 214 | 5 / 11 / 13 | 6 albums (`eat` 106, `sase_blog_zettel` 30, `subscriptions` 28, `tv` 23, `podcasts` 15, `movies` 12) |
| `ref` | 1,398 | 2 / 14 / 23 | Mostly sync-managed keys under `Managed` |
| `day` (+ periods) | 1,295+ | 5 / 9 / 14 | Temporal cards |
| `untyped` / other | 2,773 | 0 / 8 / 18 | No Property Card (includes `area.md`, mail, etc.) |

### 2.2 Every Area & Project Host With Content Cabinets

Counts show `total (direct d)` for `Areas`/`Notebooks`, `total (active a)` for `Projects`, and `total` for `Albums`/`Prose`:

| Host note | Kind | `Areas` | `Projects` | `Notebooks` | `Albums` | `Prose` (new) |
| --- | --- | :---: | :---: | :---: | :---: | :---: |
| `area.md` *(no card)* | root | 18 (6d) | — | — | — | — |
| `cash.md` | area | 1 (1d) | — | 3 (3d) | 1 | — |
| `dev.md` | area | — | 3 (3a) | **18 (9d)** | 1 | — |
| `gtd.md` | area | **6 (2d)** | 1 (1a) | 2 (2d) | — | — |
| `inbox.md` | area | 4 (4d) | — | 1 (1d) | — | — |
| `love.md` | area | 5 (5d) | — | 4 (2d) | — | — |
| `body.md` | area | — | — | 2 (2d) | 1 | — |
| `fun.md` | area | — | — | 1 (1d) | 2 | — |
| `job.md` | area | — | 3 (1a) | 1 (1d) | — | — |
| `abby.md`, `gkeep_inbox.md` | area | — | — | 1 (1d) | — | — |
| `kelly.md` | area | — | — | 2 (2d) | — | — |
| `meet_inbox.md` | area | — | — | 2 (1d) | — | — |
| `mac_inbox.md` | area | — | 1 (1a) | — | — | — |
| `vacation.md` | area | — | 1 (0a) | — | — | — |
| `sase.md` | project | — | **61 (23a)** | 1 (1d) | — | — |
| `bob.md` | project | — | **8 (4a)** | — | — | — |
| `sase_blog.md` | project | — | 3 (2a) | — | 1 | **1** (`sase_blog_contents`) |
| `sase_art.md`, `sase_memory.md` | project | — | 4 (2a) | — | — | — |
| `job_2026.md` | project | — | 2 (1a) | — | — | — |
| `sase_post_blog.md`, `sase_pre_blog.md` | project | — | 2 (2a) | — | — | — |
| 8 closed-child projects (`bob_projects`, `sase_clean`, …) | project | — | 1 (0a) | — | — | — |

### 2.3 Album Cabinets (`Records` + `Schema`)

| Album | `Records` total | `Records` groups | `Schema` fields | Current `chezmoi` |
| --- | ---: | ---: | ---: | --- |
| `movies.md` | 12 | 2 | 7 | `schema: open`, `records: closed` |
| `podcasts.md` | 15 | 2 | 3 | `schema: open`, `records: closed` |
| `tv.md` | 23 | 1 | 6 | `schema: open`, `records: closed` |
| `subscriptions.md` | 28 | 3 | 9 | `schema: open`, `records: closed` |
| `sase_blog_zettel.md` | 30 | 1 | 3 | `schema: open`, `records: closed` |
| `eat.md` | 106 | 3 | 5 | `schema: open`, `records: closed` |

**Key empirical takeaway:** There is a razor-sharp bimodal split in the live vault:
- `Notebooks`: 12 hosts have **1–4** items; 1 host (`dev.md`) has **18**.
- `Projects`: 19 hosts have **1–4** items; `bob.md` has **8**; `sase.md` has **61**.
- `Areas`: 3 carded hosts have **1–5** items; `gtd.md` has **6** (2 direct + 4 nested under `inbox`).
- `Albums`: all 5 hosts have **1–2** items.
- `Prose`: `sase_blog.md` currently has **1** child prose note (`sase_blog_contents.md`), currently reachable only via a manual `Draft: [[sase_blog_contents]]` line at line 172 below `## Tasks` and `## Notes`.

---

## 3. Critique of the Plan & Justified Requirement Adjustments

### 3.1 What Works Well

- **Solves the real pain point of static defaults:** Static `open`/`closed` forced an impossible trade-off between hiding 1–3 everyday links (on `body`, `cash`, `sase_blog`, `dev`'s projects/albums) or blowing up `dev.md` (18 notebooks) and `sase.md` (61 projects). Cardinality rules hit the natural split in the vault cleanly.
- **Preserves session-only view semantics:** Because default expansion is evaluated only when no explicit session choice exists, adding cardinality predicates preserves all passive guarantees — zero vault writes, zero frontmatter pollution, zero `bob` spawns.
- **Closes a real discoverability gap for prose notes:** `sase_blog_contents.md` has `parent: "[[sase_blog]]"`, and `~/bob/_templates/new_prose.md` automatically sets `parent:` to whichever note was active when creating a prose note, yet parent cards currently surface Areas, Projects, Notebooks, and Albums while leaving child Prose notes invisible on the card.

### 3.2 Real Risks & Pitfalls in a Naive Implementation

1. **Cumulative vertical height across stacked cabinets:** Per-cabinet thresholds evaluate independently. If a hub note has 3–4 small cabinets (e.g., `love.md` with 5 areas + 4 notebooks = 9 rows; `sase_blog.md` with 3 projects + 1 album + 1 prose = 5 rows), all of them open together.
   - *Alternative considered and rejected:* A **stack-wide row budget** (e.g., *"open cabinets in rank order until cumulative rows > 10"*). This fails on **predictability**: adding one Area to `love.md` would silently collapse `Notebooks` on next restart, and changing a cabinet's rank would flip unrelated cabinets. Tight per-cabinet limits (`<= 5` on child-navigation cabinets only, keeping `properties`, `outline`, `setup`, and `records` closed) bound cumulative height without cross-cabinet magic.
2. **YAML syntax footgun in shared `config.yml`:** If the config grammar allows bare operator strings (`<= 5`, `>= 5`, `> 5`), unquoted `> 5` or `>= 5` triggers YAML's folded block scalar (`>`) and causes a **fatal YAML parse error** that breaks `bob-cli` (`bob plan`, `bob capture`, `bob tick`) and all plugins — not just `cabinets:`.
3. **Zero-item cabinets & non-countable singletons:** Content catalogs do not mount when empty, but `outline`, `properties`, `schema`, `records`, and `setup` *can* mount with `0` items (or damaged catalogs with `0` stored rows). A naive `count <= 5` predicate would pop open an empty `Outline` on a heading-less prose note, an empty `Properties` drawer, or a damaged catalog (violating *"Problems never open a cabinet"* in `docs/cabinets.md:45`). Meanwhile, Bank `setup` combines 3 unrelated collections (`1 account + 25 categories + 10 rules`), so a single cardinality number is artificial.
4. **Async / cold-paint race condition:** `outline` (`bob-articles` snapshot), cold `navGroupsTree`, and Reading-view initial paints (`ensureSource`) do not always have a count on frame 0. Treating an unknown count as `0` causes false-open flicker; caching `false` into session state prevents the cabinet from opening once its count arrives.
5. **The `Prose` cabinet cannot safely copy the stored `## Notebooks` catalog pattern:** `decisions:prose-notes-are-owned-prose` prohibits bob from injecting generated sections into prose notes, yet `bob prose extract` explicitly supports extracting child prose notes from **area, project, and prose** notes (`docs/prose.md:167`) and already writes an authored stub link in place (`- [[stem|Title]]`). Furthermore, `_templates/new_prose.md` allows *any* active file to be the parent.
6. **Four existing/latent bugs in `bob-ledger-tools` directly collide with this feature** (detailed in §4.4).

### 3.3 Justified Requirement Adjustments (Called Out Explicitly)

| ID | Original / implied requirement | Proposed adjustment | Justification |
| --- | --- | --- | --- |
| **A1** | Add a new `Prose` cabinet alongside existing content cabinets | Implement `Prose` as a **derived render-time cabinet backed by `navGroupsTree`**, with **no** `## Prose` Markdown catalog and **no** `bob-cli` writer | Respects `decisions:prose-notes-are-owned-prose` on prose parents, avoids duplicating `bob prose extract` stubs, works on all 12 card species, requires zero sync/subprocesses, and matches `]n`/`]N` (`decisions:tree-notes-walk-sibling-rings`). |
| **A2** | *"prose notes that are children of the current file"* | Show **direct children** (`parent:` resolves to current path) on **every Property Card species** (all 12); untyped cardless notes stay cardless; no grandparent roll-up | Cabinets exist only on Property Cards. Direct-children-only matches `Projects`, matches `navGroupsTree` rings 1-to-1, and avoids double-counting across nested prose chains. |
| **A3** | Configure rules like *"iff it has ≤ 5 notebooks"* | Use structured YAML `{ max: N }` (with optional `min: M`, **default `min: 1`**) alongside `open`/`closed`, rather than unquoted operator strings or bare integers | Eliminates YAML `>`/`>=` parse-crash hazards in shared `config.yml`, prevents `notebooks: 5` from reading like a row cap, prevents 0-item/damaged cabinets from auto-opening, and supports `{ min, max }` intervals and future qualifiers cleanly. |
| **A4** | Cardinality applies to every cabinet | Unknown/pending counts **fail closed without latching session state**; Bank `setup` is non-countable (`count: null`, honors `open`/`closed` only) | Eliminates cold-paint flicker on `outline`/Reading view and avoids inventing a meaningless sum of accounts + categories + rules for `setup`. |
| **A5** | Extend `cabinets:` defaults cleanly | Fix **4 discovered bugs** in `bob-ledger-tools` (`240we`, `241al`, `240p`/toggles, `data-card-fold="prose"` collision) in the same effort | Without these fixes, `notebooks`/`albums` counts are inflated by `🧩` rows, `projects` mislabels closed rows as `nested`, `_` on Prose cards fails to toggle `Outline` or collides with `Prose`, and first `-`/`_` press on a cardinality-opened cabinet can no-op. |
| **A6** | `Projects` cardinality | Count **total rows** (open + blocked + warning + closed) to match both the header (`8 projects`) and current uncollapsed rendered height | Closed projects currently render uncollapsed inside the `[!projects]` callout (`bob.md` renders 9 lines, `sase.md` 64 lines). If `[!projects]` later auto-folds its `Closed` group, an optional `scope: active` qualifier can be added cleanly under the mapping syntax. |
| **A7** | Reasonable defaults in `chezmoi` | Target the **5 child-navigation cabinets explicitly** (`areas`, `projects`, `notebooks`, `albums`, `prose` at `{ max: 5 }`) plus `album.schema: open`; **do not** use `all.all: { max: 5 }` | `all.all: { max: 5 }` would silently expand `Properties` on 100% of prose notes and ~70% of areas/projects (duplicating card fields) and expand `Outline` on short prose notes (duplicating headings already visible below the card). |

---

## 4. Part A — Cardinality-Based Default Expansion Design

### 4.1 Config Schema Options Comparison

Four candidate YAML syntaxes for `cabinets.<type>.<cabinet>` in `~/.config/bob/config.yml`:

| Option | Example | Safety & YAML ergonomics | Clarity | Extensibility |
| --- | --- | --- | --- | --- |
| **Option 1 (Recommended): Mapping `{ max, min? }` + `open`/`closed`** | `notebooks: { max: 5 }`<br>`records: { min: 1, max: 10 }`<br>`schema: open` | **Best.** Native YAML, zero quoting traps; matches `freshness.decay` and `gcal.calendars`. | Clear inside `cabinets:` (which only governs default open/closed); `{ max: 5 }` reads *"open up to 5 items"*. | **Best.** Supports `min`+`max` intervals and future keys (e.g. `scope: active`) without breaking schema. |
| **Option 2: Operator string (`"<= 5"`) + `open`/`closed`** | `notebooks: "<= 5"`<br>`schema: open` | **Risky.** Unquoted `>= 5` or `> 5` is a YAML folded-scalar syntax error that breaks `config.yml` for all of `bob`. | Very clear mathematically (`<= 5`), cannot be read as row truncation. | Weak: cannot express `1 <= n <= 5` without a compound expression DSL. |
| **Option 3: Bare integer (`5`) + `open`/`closed`** | `notebooks: 5`<br>`schema: open` | Safe YAML. | **Ambiguous:** looks like *"display at most 5 items"* (pagination/truncation); `0` is confusing. | None. |
| **Option 4: Verbose mapping (`{ open_if_le: 5 }` / `{ max_items: 5 }`)** | `notebooks: { max_items: 5 }` | Safe YAML. | Marginally more explicit than `max`, noticeably noisier across 5+ lines. | Same as Option 1. |

**Recommendation:** **Option 1** — each `cabinets.<type>.<cabinet>` value is one of:
- `"open"` (case-insensitive, trimmed): always open by default.
- `"closed"` (case-insensitive, trimmed): always closed by default.
- A YAML mapping with integer bounds:
  - `max` (optional integer `>= 1`, upper bound inclusive)
  - `min` (optional integer `>= 0`, lower bound inclusive; defaults to `1` when omitted and `max` is present)
  - At least one of `min` or `max` must be present; when both are present, `min <= max`. Unknown keys, non-integers (floats, booleans, strings), `max < 1`, `min < 0`, or `min > max` make that single entry invalid (ignored with one warning per config fingerprint; sibling entries still apply).

> **Note if Bryan strongly prefers comparison strings:** If Bryan prefers `"<= 5"` aesthetically over `{ max: 5 }`, Option 2 can be made safe only by restricting the grammar to `<= N` and `< N` (rejecting `>`/`>=` so users are never tempted to write an unquoted `>`), or by accepting *either* `{ max: N }` or `"<= N"`. However, Bob's config philosophy favors one canonical, strictly validated form (`docs/reference/configuration.md`), and `{ max: N }` is safer, cleaner in YAML, and strictly more expressive.

### 4.2 Initial-State Resolution Flow

```mermaid
---
title: "How does a cabinet decide its initial open state?"
accTitle: "Cabinet default-expansion resolution flow"
accDescr: "Decision tree from session toggle through config precedence, rule kind, and cardinality check to open or closed."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 14
    wrappingWidth: 220
---
flowchart TD
  S{{"`**Session toggle?**`"}}
  R["`**Match cabinets: rule**<br/>Desktop only · most specific wins`"]
  K{{"`**Rule type?**`"}}
  N{{"`**Count known?**`"}}
  B{{"`**In [min, max]?**`"}}
  WIN["`**Session choice**<br/>Overrides config`"]
  OPEN["`**Open cabinet**<br/>Expand body`"]
  CLOSED["`**Closed cabinet**<br/>Header only`"]
  FAIL["`**Fail closed**<br/>Unlatched until count lands`"]

  S -->|Yes| WIN
  S -->|No| R
  R --> K
  K -->|open| OPEN
  K -->|"closed / none"| CLOSED
  K -->|"{ max, min? }"| N
  N -->|"No / uncountable"| FAIL
  N -->|Yes| B
  B -->|Yes| OPEN
  B -->|No| CLOSED

  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class S,K,N,B decision
  class OPEN,WIN outcome
  class R,CLOSED,FAIL muted
```

*Caption: An explicit session toggle always wins; otherwise the most specific `cabinets:` rule resolves to `open`, `closed`, or a `[min, max]` range check (default `min: 1`) that fails closed while counts are pending without latching state. Converging arrows mean any matching branch.* *(Verified with `@mermaid-js/mermaid-cli@12.0.0`, PDF config: 682.8 × 1072 px, fit 83.3%.)*

**Rule precedence** stays identical to `240wn-plugin-cabinet-defaults.js:211-221`:
1. `(species, cabinet)`
2. `(species, all)`
3. `(all, cabinet)`
4. `(all, all)`
5. Built-in `closed`

Note an important consequence of **first-match-wins**: if `all.notebooks: { max: 5 }` and `project.notebooks: open`, then on a `project` card the `(project, notebooks)` rule wins completely and opens unconditionally; if `album.all: closed` and `all.prose: { max: 5 }`, then `(album, all)` beats `(all, prose)` — preserving exact backwards compatibility with `docs/cabinets.md:70-71`.

**Live count changes during a session:** Because session maps (`propertyCardCabinetOpenStates`, `propertyCardFootOpenStates`, `albumHeaderExpanded`, `proseNoteCardExpanded`) store *only* explicit user toggles, an untouched cabinet re-evaluates its rule if its count crosses the threshold during a session (just as it already re-evaluates on live `config.yml` edits). Once the user toggles a cabinet manually, their choice is latched for the session and wins regardless of subsequent count or config edits.

### 4.3 Cardinality Contract Across All 10 Cabinets

| Cabinet | Role | Species | Cardinality (`count`) | Sync on frame 0? | Pending / unknown behavior |
| --- | --- | --- | --- | :---: | --- |
| `areas` | content | `area`, `project` | Total area rows (`direct + nested`), matching header `N areas` | Yes (stored `[!areas]`, else cached report) | `null` if source absent & report cold → fail closed |
| `projects` | content | `area`, `project` | Total project rows (`open + blocked + warning + closed`), matching header `N projects` | Yes (stored `[!projects]`, else cached report) | `null` if source absent & report cold → fail closed |
| `notebooks` | content | `area`, `project` | Total notebook rows (excluding `🧩` owner-group headers), matching header `N notebooks` | Yes (stored `[!notebooks]`, else cached report) | `null` if source absent & report cold → fail closed |
| `albums` | content | `area`, `project` | Total album rows (excluding `🧩` owner-group headers), matching header `N albums` | Yes (stored `[!albums]`, else cached report) | `null` if source absent & report cold → fail closed |
| `prose` *(new)* | content | All 12 card species | Direct child prose notes (`rings.get("prose\|\|" + path).length`) | Yes once `navGroupsTree` warms at layout-ready | Cabinet defers mount while index is cold (no false flash) |
| `records` | content | `album` | Total records (`album.records.total` from report, else parsed from stored `[!records]` callout) | Yes (callout head integer / leaf rows, or cached report) | `null` if unparseable → fail closed |
| `outline` | content | `prose` | Section count (`snapshot.outline.sections.length`) | **Async** (`bob-articles` `api.prose.snapshot`) | `null` while `snapshot === null` or `status === "refused"` → fail closed, unlatched; re-evaluates when snapshot lands |
| `schema` | config | `album` | Declared field count (`model.fields.length`, matching `Schema · N fields`) | Async (cached `bob albums list` report) | `null` when `model` absent or `schemaInvalid` → fail closed |
| `setup` | config | `bank` | **Non-countable (`null`)** — heterogeneous singleton (accounts + categories + rules) | N/A | Honors `open` / `closed`; stays closed under `{ max, min }` rules |
| `properties` | properties | All 12 card species | Top-level frontmatter key count (`inventory.count`, matching `Properties · N`) | Yes once source/cache settles (`state === "ready"`) | `null` while `inventory.state !== "ready"` → fail closed, unlatched |

**Consistency guarantee:** Every countable cabinet's `count` is the **exact integer already displayed in its closed header summary** (`N areas`, `N projects`, `N notebooks`, `N albums`, `N prose notes`, `N <records>`, `N sections`, `N fields`, `Properties · N`). A user never sees `Notebooks · 5 notebooks` closed under `{ max: 5 }` or `Notebooks · 6 notebooks` open under `{ max: 5 }`.

### 4.4 Four Concrete Bugs Uncovered in `bob-ledger-tools` (Fix Alongside This Change)

1. **`240we-plugin-cabinet-toggle.js:15-28` (`outline` broken on `_` toggle + `data-card-fold="prose"` collision):**
   - `PROPERTY_CARD_CABINET_KINDS.outline` has `role: "content"` (`240wa:10`), yet is wired as a delegated fold (`PROPERTY_CARD_CABINET_FOLD_KINDS.prose = "outline"`, `240wa:19`) with no registered provider (`propertyCardCabinetProviderFor("outline") === null`).
   - `240we:15` only checks `if (spec.role === "config")` before looking up `PROPERTY_CARD_CABINET_FOLD_KINDS`, so `propertyCardCabinetToggle(view, "outline")` skips the delegated-fold branch and returns `false` at line 28!
   - **Fix:** Check `foldKind` lookup in `PROPERTY_CARD_CABINET_FOLD_KINDS` directly (regardless of whether `spec.role` is `"config"` or `"content"`). Additionally, ensure the new `prose` content cabinet passes a non-colliding `foldKind` (e.g. `foldKind: "prose-children"` or scoping delegated-fold collection in `240wl:318` strictly to controls outside `.bob-property-card-cabinets` with `data-cabinet-kind !== "prose"`) so `Outline` (`data-card-fold="prose"`) and `Prose` (`data-cabinet-kind="prose"`) never collide on a Prose Card.
2. **`241al-plugin-cabinet-host-catalogs.js:38-51` (`🧩` owner-group headers inflate `notebooks` and `albums` counts):**
   - `propertyCardCabinetHostSourceCounts` counts any bullet matching `/^(\s*)[-+*]\s+.*\[\[[^\]]+\]\]/`. Descendant-owner group lines emitted by `bob notebooks sync` (`> - 🧩 [[proj]]`, `src/native/notebooks/catalog.rs:192`) and `bob albums sync` (`src/native/albums/catalog.rs:450`) contain `[[proj]]` and are miscounted as items!
   - **Fix:** Skip lines matching `/^\s*[-+*]\s+🧩/u`, mirroring `241ad:305` and `241p:154`.
3. **`241al-plugin-cabinet-host-catalogs.js:38-51,205` (closed projects mislabeled as `nested`):**
   - Because `bob projects sync` indents closed projects under `> - **Closed**`, `propertyCardCabinetHostSourceCounts` increments `result.nested` for closed rows, making `bob.md` display `8 projects · 4 nested` instead of `8 projects`.
   - **Fix:** For `kind === "projects"`, track whether scanning has entered the `- **Closed**` section and count those rows as `closed` (included in `total`, *not* `nested`).
4. **`240p-plugin-property-card-foot-state.js:61-72,404-416` & delegated fold toggles (`241v:122`, `249n:99`):**
   - `propertyCardToggleProperties(view)` calls `propertyCardFootToggle(path, effective)` without passing `inventory.count`. If `properties` (or `schema`/`outline`) is initially opened by a `{ max: N }` rule, calling `IsOpen` without `count` evaluates `false`, flips to `true`, and makes the first `-` or `_` press a silent no-op!
   - **Fix:** Store `count` on mounted foot records (or read the live mounted control's `aria-expanded` in `propertyCardToggleProperties`), and pass `count` from the live model/snapshot inside `albumHeaderIsExpanded` and `proseNoteCardIsExpanded` (including inside their `propertyCardRegisterFoldKind` toggle callbacks!).

---

## 5. Part B — The New Child `Prose` Cabinet Design

### 5.1 Architectural Fork: Derived (`navGroupsTree`) vs. Stored (`## Prose` Markdown Catalog)

| Dimension | **Option P-A (Recommended): Derived render-time cabinet (`navGroupsTree`)** | **Option P-B: Bob-owned `## Prose` Markdown catalog (`[!prose]`)** |
| --- | --- | --- |
| **Works on parent Prose notes** (`bob prose extract` from prose → prose) | **Yes** — touches zero note bytes, respects `decisions:prose-notes-are-owned-prose` | **No / Violation** — cannot inject `## Prose` into author-owned prose notes without violating the decision and corrupting section numbering |
| **Works on all 12 Property Card species** (`_templates/new_prose.md` sets `parent:` to any active note) | **Yes** — uniform across Area, Project, Prose, Notebook, Album, Record, Ref, Bank, Temporal | **No** — only Area/Project notes host bob-owned catalogs; Notebooks, Refs, Albums, Daily notes cannot |
| **Interaction with `bob prose extract` stubs** | Clean — shows child prose notes in the card cabinet without duplicating a second generated Markdown section | Awkward — creates *both* an authored stub bullet (`- [[stem\|Title]]`) *and* a generated `> [!prose]` catalog row in the same file |
| **Vault writes / sync / staleness** | Zero writes, zero drift, instant live update via Obsidian `vault`/`metadataCache` events | Needs `PROSE` in `host_catalog/region.rs`, `bob prose sync`, `bob nightly` step, extract/inline catalog hooks, Sync buttons, absorption/stand-down |
| **Parity with `]n` / `]N` link walk** | Exact 1-to-1 match with `navGroupsTree` `rings.get("prose\|\|" + path)` | Separate discovery implementation in Rust must be kept in lockstep |
| **Visibility in Source mode / Git / Mobile** | **Not in Markdown** (tradeoff: CLI/agents use `bob prose list`; mobile uses Obsidian Backlinks) | Visible in Source mode, git diffs, agents, and mobile (for Area/Project hosts only) |
| **Reversibility / forward path** | Can add a stored `## Prose` catalog later on Area/Project hosts without breaking cabinet key, config, or UI | Hard to unwind once generated callouts are committed across the vault |

**Verdict:** **Option P-A wins decisively.** There is currently 1 prose note in `~/bob`, prose notes are explicitly author-owned (`decisions:prose-notes-are-owned-prose`), and `bob-plugins` already built the exact write-nothing derived tree index for `decisions:tree-notes-walk-sibling-rings`. If CLI/agent visibility of prose parent edges is ever helpful, adding an additive `parent` field to `bob prose list -f json` is a 20-line independent `bob-cli` enhancement — no Markdown catalog required.

### 5.2 Exact Provider Model, Stack Position, and Visual Design

- **Cabinet registration (`240wa-plugin-cabinet-model.js`):**
  ```js
  prose: Object.freeze({ noun: "Prose", role: "content", rank: 45, defaultOpen: false }),
  ```
  - **Why `rank: 45` (between `albums: 40` and `records: 50` / `outline: 60`)?**
    - On Area & Project cards: `Areas (10)` → `Projects (20)` → `Notebooks (30)` → `Albums (40)` → **`Prose (45)`** → `Properties (100)`. Matches `navGroupsTreeKindRank` (`area < project < notebook < prose`).
    - On **Prose cards** with extracted child prose notes: **`Prose (45)`** sits above `Outline (60)`, keeping `Outline` at `_1` (`__`) so existing muscle memory for toggling a prose note's outline never shifts!
    - On Album cards (if an album ever parents a prose note): **`Prose (45)`** sits above `Records (50)` and `Schema (70)`, keeping `Schema` at `_1`.
    - Maximum possible extras on any card is 5, comfortably inside the 9-digit `_` pick budget.
  - **Config alias:** Accept `articles` (optional alias of `prose` in `240wn` cabinet-key normalization, mirroring card-type alias `article` → `prose` under `decisions:prose-notes-are-owned-prose`).
- **Membership & ordering (`applies`):**
  - Query `plugin.navGroupsTreeTables` when `plugin.navGroupsTreeTablesFresh()` is true; if cold, trigger `plugin.navGroupsTreeScheduleWarm()` and return `null` (so painting never blocks and never latches premature state).
  - Read `const children = tables.rings.get("prose||" + normalizedPath) || []`.
  - If `children.length === 0`, return `null` (empty catalogs mount no cabinet).
  - Return `{ count: children.length, summary: `${children.length} ${children.length === 1 ? "prose note" : "prose notes"}`, children }`.
  - **No absorption:** `onMounted` does nothing; `Prose` never hides or claims any heading, extract stub, or authored section (`## Contents`, etc.) in the parent note.
- **Row presentation (`buildBody`):**
  - Simple, clean list matching the visual language of `Notebooks`/`Albums` cabinets (no Markdown re-rendering needed — pure DOM text nodes, zero XSS/escape risk):
    - Pilcrow / prose dot accent in the host's root hue (or neutral prose accent).
    - Clickable internal link (`a.internal-link` with `data-href` = child path, hover-preview wired via Obsidian `hover-link`, Mod-click opens in new tab) displaying `node.label` (`title:`, else first alias, else stem).
    - Optional one-line `summary:` dek read synchronously from `metadataCache.getFileCache(childFile)?.frontmatter?.summary`, rendered as `— <summary>` (clamped to 1 line with full tooltip).
    - **Optional passive enrichment (only if already cached in memory):** If `bob-articles`'s `api.prose.snapshot(childPath)` already holds a cached snapshot for that child note in this session, optionally append compact quiet chips (`N sections` / `M to write` / `⚠ F`), omitting them silently when uncached ("omitted, never zeroed" per `glossary:prose-card`; never spawning `bob`).
    - Optional child-prose badge (`· K prose` if `tables.rings.get("prose||" + child.path)?.length > 0`) so nested prose hierarchies are discoverable without flattening grandchildren into the parent's cardinality.
- **Universal Property Card wiring (all 12 species):**
  - Today, `homeCardAppendFoot` (`area`/`project`), `proseNoteCardAppendFoot` (`prose`), `albumHeaderAppendFoot` (`album`), and `bankSetupAppendFoot` (`bank`) pass `{ plugin, view, component, repaint }` into `propertyCardFootAdapterAppend`, while `notebookCardAppendFoot` (`249j:165`), `refNoteCardAppendFoot` (`249t:177`), and `intentionCardAppendFoot` (`296da:109`) pass only `{ species }` and `recordSheetAppendFoot` (`242kc:221`) omits `view`.
  - **Required cleanup:** Thread `{ plugin: this, view, component: this, repaint }` into `249j`, `249t`, `296da`, and `view` into `242kc`, include a lightweight `proseCabinetDigest(plugin, path)` (sorted `[child.path, child.label, summary]` pairs) in `propertyCardFootAdapterExtra`, and subscribe the `Prose` provider once to `plugin.navGroupsTreeOnChange` to schedule refresh *only* for mounted card paths whose prose digest actually changed (preserving passive perf budgets!).

---

## 6. Part C — Recommended `chezmoi` Defaults (Empirical Simulation)

### 6.1 Proposed `chezmoi/home/dot_config/bob/config.yml` Block

```yaml
# Property-card cabinets (bob-ledger-tools; "Defaults" in bob-plugins
# docs/cabinets.md). Every cabinet starts closed the first time a note shows
# in a session. Map a card type (or `all`) to cabinets (or `all`) and `open`,
# `closed`, or `{ max: N }` (open when item count is 1..=N; optional `min`).
# The most specific entry wins, and a card-type entry beats an `all` one.
# bob-cli ignores this block.
cabinets:
  all:
    areas: { max: 5 }
    projects: { max: 5 }
    notebooks: { max: 5 }
    albums: { max: 5 }
    prose: { max: 5 }
  album:
    schema: open
```

### 6.2 Why Each Cabinet Gets This Exact Default

| Cabinet | Recommended default | Rationale backed by `~/bob` data |
| --- | --- | --- |
| `areas` | `{ max: 5 }` | Opens `cash` (1), `inbox` (4), and `love` (5); keeps `gtd` (6 rows: 2 direct + 4 nested inboxes already accessible via `inbox.md`) and future `area.md` (18) closed. |
| `projects` | `{ max: 5 }` | Opens 19 of 21 hosts (1–4 projects: `dev` 3, `job` 3, `sase_blog` 3, `sase_art` 4, `sase_memory` 4, etc.); keeps `sase.md` (61!) and `bob.md` (8 total: 4 open + 4 closed = 9 rendered lines) closed. *(Tuning lever: if Bryan specifically wants `bob.md` open by default, bump `projects` to `{ max: 8 }`; `bob.md` has no other content cabinets so 9 lines is tolerable, while `sase.md` stays closed.)* |
| `notebooks` | `{ max: 5 }` | Matches Bryan's example and splits the vault right in its natural gap (**4 vs. 18**): opens all 12 normal hosts (1–4 notebooks) while keeping `dev.md` (18 notebooks) folded. |
| `albums` | `{ max: 5 }` | Opens all 5 current album hosts (`body` 1, `cash` 1, `dev` 1, `sase_blog` 1, `fun` 2). Album rows carry high-value status chips (`🔖 12 to try`, last-added age) in 1–2 lines. |
| `prose` | `{ max: 5 }` | Opens `sase_blog.md`'s child manuscript (`sase_blog_contents.md`, 1 item) immediately and scales cleanly to small essay/chapter sets without flooding future multi-chapter books. |
| `album.schema` | `open` | Preserves Bryan's existing `chezmoi` setting. Albums have 3–9 schema fields (`tv` 6, `movies` 7, `subscriptions` 9); capping at 5 would unexpectedly close half his albums' capture contracts. |
| `records` | `closed` *(omitted)* | All 6 live albums have 12–106 records and already show `Schema` open at the top of the card; Bryan just explicitly switched `records` from open to closed in `15c2410d`. *(Optional alternative: `records: { max: 5 }` keeps all 6 live albums closed today while auto-expanding brand-new tiny albums.)* |
| `outline` | `closed` *(omitted)* | Inverse utility of child cabinets: on short prose notes (1–3 headings), the headings are already visible immediately below the card; on long prose notes (`sase_blog_contents.md`, 14 sections), an open outline pushes the opening paragraphs off screen. Clickable `13 to write` / `⚠ 4` chips and `_` open it on demand. |
| `setup` | `closed` *(omitted)* | Singleton config dashboard (`bank.md`: 1 account, 25 categories, 10 rules); its closed header already surfaces balanced/stale/delta attention chips. |
| `properties` | `closed` *(omitted)* | Property Cards exist to replace noisy raw YAML with clean visual cards. Opening `properties` at `{ max: 5 }` would expose redundant raw `parent`/`type`/`created` rows on 100% of prose notes and ~70% of areas/projects. |

### 6.3 Simulated Vault Impact (Every Multi-Cabinet Hub in `~/bob`)

| Note | Kind | Open by default | Closed by default | Total expanded rows above body |
| --- | --- | --- | --- | ---: |
| `dev.md` | area | `Projects` (3), `Albums` (1) | `Notebooks` (18), `Properties` | **4** |
| `gtd.md` | area | `Projects` (1), `Notebooks` (2) | `Areas` (6), `Properties` | **3** |
| `cash.md` | area | `Areas` (1), `Notebooks` (3), `Albums` (1) | `Properties` | **5** |
| `love.md` | area | `Areas` (5), `Notebooks` (4) | `Properties` | **9** *(vault max)* |
| `inbox.md` | area | `Areas` (4), `Notebooks` (1) | `Properties` | **5** |
| `job.md` | area | `Projects` (3), `Notebooks` (1) | `Properties` | **4** |
| `body.md` | area | `Notebooks` (2), `Albums` (1) | `Properties` | **3** |
| `fun.md` | area | `Notebooks` (1), `Albums` (2) | `Properties` | **3** |
| `sase.md` | project | `Notebooks` (1) | `Projects` (61), `Properties` | **1** |
| `bob.md` | project | *(none; `Projects` (8) if bumped to `max: 8`)* | `Projects` (8), `Properties` | **0** *(or 9 at `max: 8`)* |
| `sase_blog.md` | project | `Projects` (3), `Albums` (1), `Prose` (1) | `Properties` | **5** |
| `eat.md` (+ 5 albums) | album | `Schema` (3–9 fields) | `Records` (12–106), `Properties` | **3–9** *(unchanged)* |
| `sase_blog_contents.md` | prose | *(none)* | `Outline` (14), `Properties` (3) | **0** *(unchanged)* |
| `bank.md` | bank | *(none)* | `Setup`, `Properties` (4) | **0** *(unchanged)* |

---

## 7. Recommended Implementation Plan

### Repository Boundaries

| Repo | Required changes | Notes |
| --- | --- | --- |
| **`bob-plugins`** | Cardinality engine, 4 bug fixes, `Prose` cabinet provider, universal foot threading, docs (`docs/cabinets.md`, `docs/prose-card.md`), unit tests, `npm run build` + `npm test`, `bob plugins sync` | All runtime work lives here; zero `bob` binary version coupling. |
| **`bob-cli`** | **Docs & memory only:** update `docs/reference/configuration.md` (`cabinets` table) and `sase/memory/glossary/cabinet.md` (via `/sase_memory_write`). | No Rust changes needed! Optional future follow-up: add `parent` to `bob prose list -f json` if CLI/agent queries want it. |
| **`chezmoi`** | Update `home/dot_config/bob/config.yml` `cabinets:` block and run `chezmoi update -a --force`. | Land *after* (or safely alongside, since old `bob-ledger-tools` ignores invalid non-string entries individually while keeping `album.schema: open`!) `bob-plugins` deploys. |

### Phased Execution Order

#### Phase 1 — Cardinality Rule Engine & Pre-Existing Bug Fixes (`bob-plugins`)
1. **`240wn-plugin-cabinet-defaults.js`:**
   - Replace boolean rule storage with normalized rule descriptors: `{ kind: "open" }`, `{ kind: "closed" }`, or `{ kind: "range", min, max }` (`min` integer `>= 0` defaulting to `1` when omitted; `max` integer `>= 1` or `Infinity`; reject `min > max`, non-integers, unknown keys with per-entry warning).
   - Add `prose` (and optional `articles` alias) to valid cabinet keys.
   - Update `propertyCardCabinetConfiguredOpen(species, kind, options)` to accept `options.count` (non-negative integer or `null`/`undefined`). For `{ kind: "range", min, max }`, return `Number.isInteger(count) && count >= 0 && count >= min && count <= max` (returning `false` when `count` is `null`/`undefined`).
2. **`241al-plugin-cabinet-host-catalogs.js`:**
   - Fix `propertyCardCabinetHostSourceCounts(region, kind)`: skip `🧩` owner-group header bullets on `notebooks`/`albums`; track `- **Closed**` on `projects` so closed rows aren't mislabeled as `nested`.
   - Include exact numeric `count` on the `applied` object returned by `propertyCardCabinetHostApply`.
3. **`241tb-plugin-cabinet-records.js`:**
   - Extract numeric `count` (`album?.records?.total`, falling back to parsing the leading integer in `headTitle` or counting record rows in `regionLines`) and return it on `cabinetRecordsAppliesFor`.
4. **`240wa`, `240wb`, `240wl`, `240p`, `240r`, `240we`, `241v`, `248c`, `249n`:**
   - Pass `count: applied.count` through `propertyCardCabinetBuildProviderPanel` → `propertyCardCabinetIsOpen` → `propertyCardCabinetDefaultOpen`.
   - Pass `count: model?.fields?.length` (when `model && !model.schemaInvalid`) in `albumHeaderIsExpanded` (`241v`), `count: snapshot?.outline?.sections?.length` (when `snapshot && snapshot.status !== "refused"`) in `proseNoteCardIsExpanded` (`249n`), `count: null` in `bankSetupIsExpanded` (`248c`), and `count: inventory?.state === "ready" ? inventory.count : null` in `propertyCardFootIsOpen` (`240p`/`240r`/`242kc`).
   - Fix first-press toggle bugs in `240p` (`propertyCardToggleProperties`), `241v`, and `249n` so keyboard toggles flip the live state rather than re-evaluating without `count`.
   - Fix `240we:15-28` so all delegated folds in `PROPERTY_CARD_CABINET_FOLD_KINDS` (including `outline`) route through `propertyCardFoldKinds`.

#### Phase 2 — Derived `Prose` Cabinet Provider & Universal Card Threading (`bob-plugins`)
1. **`240wa-plugin-cabinet-model.js`:** Add `prose: Object.freeze({ noun: "Prose", role: "content", rank: 45, defaultOpen: false })`.
2. **New fragment (e.g. `241am-plugin-cabinet-prose.js`, registered in `fragments.json` & `170-plugin-lifecycle.js`):**
   - Register `propertyCardRegisterCabinetProvider(plugin, "prose", { applies, paintKey, buildBody })`.
   - `applies(context)`: check `plugin.navGroupsTreeTablesFresh()` (calling `navGroupsTreeScheduleWarm()` and returning `null` if cold); read `rings.get("prose||" + normalizedPath)`; return `null` if empty, else `{ count, summary, children }`.
   - `buildBody(context)`: render compact clickable list (`node.label` + optional `summary:` from `metadataCache` + optional passive cached `api.prose.snapshot` chips + optional nested child-prose badge), using safe text nodes, Obsidian hover previews, and Mod-click tab navigation. Never writes or spawns.
   - Ensure `foldKind` on the `Prose` cabinet button does not collide with Outline's `data-card-fold="prose"` on Prose Cards.
   - Subscribe once to `plugin.navGroupsTreeOnChange` and refresh only mounted cards whose prose digest changed.
3. **Universal foot threading (`240r`, `249j`, `249t`, `296da`, `242kc`):**
   - Pass `{ plugin: this, view, component: this, repaint }` in `notebookCardAppendFoot`, `refNoteCardAppendFoot`, `intentionCardAppendFoot`, and `view` in `recordSheetAppendFoot`.
   - Include `proseCabinetDigest(plugin, path)` in `propertyCardFootAdapterExtra` so every card species' DOM signature invalidates when child prose notes are added, renamed, deleted, or reparented.

#### Phase 3 — Docs, Tests, Deploy, and `chezmoi` Defaults
1. **Unit tests (`bob-plugins/scripts/`):**
   - Extend `test-ledger-tools-cabinet-defaults.cjs`: `{ max: N }`, `{ min: M, max: N }`, default `min: 1`, `min: 0`, invalid values (`max: 0`, `min > max`, floats, strings, unknown keys), precedence across mixed `open`/`closed`/`range` rules, unknown `count: null` failing closed without latching.
   - Extend `test-ledger-tools-cabinet-host-catalogs.cjs` & `test-ledger-tools-cabinets-keys.cjs`: verify `🧩` rows excluded from counts, closed projects excluded from `nested`, `outline` `_` toggle works both alone and alongside `Prose` on a Prose Card, first `-` toggle on cardinality-opened Properties works.
   - Add `test-ledger-tools-cabinet-prose.cjs`: direct children only, legacy `[[article]]` recognition, `done/`/`_templates` exclusion, cold-index defer + warm refresh, no absorption of authored stubs, live reactivity on create/delete/reparent, cross-species mounting (Area, Project, Prose, Notebook).
2. **Docs & memory:** Update `bob-plugins/docs/cabinets.md`, `bob-cli/docs/reference/configuration.md`, and `sase/memory/glossary/cabinet.md`.
3. **Deploy & apply:** Run `npm run validate` and `bob plugins sync` in `bob-plugins`; update `chezmoi/home/dot_config/bob/config.yml` and run `chezmoi update -a --force`.
4. **Live smoke check in Obsidian:** Inspect `sase_blog.md` (Projects 3 open, Albums 1 open, Prose 1 open → `sase_blog_contents`), `dev.md` (Projects 3 open, Notebooks 18 closed, Albums 1 open), `love.md` (Areas 5 open, Notebooks 4 open), `gtd.md` (Areas 6 closed, Projects 1 open, Notebooks 2 open), `bob.md` (Projects 8 closed, no `· 4 nested`), `sase_blog_contents.md` (Outline 14 closed, `_` toggles Outline), and `eat.md` (Schema open, Records 106 closed).
