# Research & Critique: Configuring Within-Group Record Order (`^walking-tracks`)

**Date:** 2026-12-06  
**Task:** `^walking-tracks` in `~/bob/sase.md` (inspired by `~/bob/ref/chat/sase_blog_zettel_claims_review.md#^h-ee8d79bbc9ee`)  
**Scope:** `bob-cli`, `bob-plugins` (`bob-ledger-tools`, `bob-navigation-hotkeys`), and the Bob vault (first use-case: `~/bob/sase_blog_zettel.md`)  
**Governing decisions consulted:** `decisions:album-tracks-are-stored-projections`, `decisions:album-subtracks-nest-by-choice-parent`, `decisions:album-choices-carry-descriptions`, `decisions:album-fields-carry-descriptions`, `decisions:cabinets-absorb-catalogs-at-render-time`, `decisions:tree-notes-walk-sibling-rings`, `decisions:capture-keystrokes-have-latency-budgets`, `decisions:bob-cli-releases-ride-a-daily-train`.

---

## Executive Summary & Verdict

### Is this a good idea?

**Split verdict: Yes as a general Bob album capability; no as a prerequisite for writing the SASE blog post.**

1. **Product/timing caution:** The highlight that inspired `^walking-tracks` pointed out that `sase_blog_contents.md` inherited `walk_by: section`'s alphabetical within-section order and recommended: *"Sequence every link in the contents file by pedagogy, not alphabet."* Right now all 72 zettels in `~/bob/sase_blog_zettel/` are still `status: seed` and `sase_blog_contents.md` has `TODO` in every section. Sequencing `sase_blog_contents.md` by hand takes five minutes; building a cross-repo ordering feature before triaging the seeds risks productive procrastination.
2. **Real architectural merit:** That said, inspecting Bob's album stack reveals a genuine structural asymmetry. Bob already lets an album author exact **field order**, exact **choice order**, and a **nested subtrack chapter outline** (`decisions:album-subtracks-nest-by-choice-parent`), and renders that outline into stored chapter pages (`decisions:album-tracks-are-stored-projections`) and Highlights PDF editions (`bob ref create sase_blog_zettel`). Yet *inside every group*, records are hardcoded to alphabetical `title_order`. That fights both **narrative/outline albums** (`sase_blog_zettel` and future posts, talks, or study guides) and **data albums** across the vault (`subscriptions`, `eat`, `adventures`, `movies`, `tv`, `word_of_the_day`).

### Would I take a different approach?

**Yes.** The task description in `~/bob/sase.md` contains a hidden internal tension and runs into four concrete architectural traps in `bob-cli` and `bob-plugins`:

- **Tension between "defined in a track/group" and "sorting strategy":** Generated track files are read-only projections (`decisions:album-tracks-are-stored-projections`), and none of `sase_blog_zettel`'s 72 records carry any intrinsic field (`title`, `status`, or `created`) whose sort produces pedagogical order. Solving `sase_blog_zettel` requires **authored curated sequences**, while solving data albums requires **field-based sorting**.
- **Overloading `walk_by` into a YAML dict is the wrong surface:** It splits ordering across Bob's surfaces (leaving `[!records]` and Album PDF Editions alphabetical while walks and tracks are pedagogical), breaks Schema Card's `w` toggle (`walk_by.set` and `spans.rs`), collapses grouped walks back to flat alphabetical on un-upgraded `bob` hosts (`album_walk_by_invalid`), and forces YAML and JSON to diverge (because JSON `walk_by` must remain `string | null` for plugin compatibility).
- **Hidden plugin and write-path traps:** `bob-plugins` (`242t-plugin-record-walk-model.js`) currently recomputes record walks locally in JavaScript using hardcoded alphabetical sort; any non-alphabetical walk line causes `neighbors_mismatch` and locks the walk rail into `"syncing"`. Separately, `bob-plugins`'s `albumFingerprintNeedsSync` (`241l-plugin-album-data.js`) does not watch top-level `walk_by`, `index_group_by`, or `tracks`, and `bob records update` (`src/native/records/cli.rs`) only replans walk lines when group membership changes—not when a within-group sort key changes.

### Recommended Solution (Summary)

Keep `walk_by: section` as a clean scalar field selector and introduce one dedicated, additive top-level key **`record_order:`** on the album note that supports **both declarative field sorting** (e.g., `amount desc`, `visited desc`, `used_on desc`, `status`, `created desc`) **and curated per-group (or flat) record lists** (with unlisted records deterministically appending in the fallback sort order). Route **all four** album ordering surfaces—Record walks, Album Tracks & Track PDFs, `[!records]` index & Album Card, and Album PDF Editions—through one shared Rust ordering engine, expose `album_record_order_v1` additively in JSON while keeping `"walk_by": "section" | null` intact, and update `bob-plugins` to trust Bob's `album.walk.order` (eliminating duplicated JS sorting and fixing a pre-existing subtrack outline bug in `242t`). Keep v1 strictly **YAML-first** (no interactive drag/reorder UI until real usage earns it).

---

## 1. Context: Origin of `^walking-tracks` and Today's Architecture

### 1.1 The Task and Triggering Highlight

In `~/bob/sase.md` (`^walking-tracks`, lines 104–107):

> - Add support for configuring walking by the order that records are defined in a track/group!
>   - We should allow `walk_by` to accept a dict that specifies the sorting strategy used for records all within the same group.
>   - The `[[sase_blog_zettel]]` album should be configured as our first use-case for this.

Originating highlight in `~/bob/ref/chat/sase_blog_zettel_claims_review.md` (`^h-ee8d79bbc9ee`, lines 138–142):

> The alphabetical walk-order trap: `walk_by: section` sorts records alphabetically within each section, and `sase_blog_contents.md` inherited that order (hijack before single-turn; the taxonomy record last in its own section; gates reversed). Sequence every link in the contents file by pedagogy, not alphabet.  
> Comment: `#task Add support for walking tracks by pedagogy!`

### 1.2 Today's Four Record-Ordering Surfaces (Code Audit)

Inspecting `bob-cli` and `bob-plugins` reveals that **four distinct projections** render ordered records for an album—and they do **not** currently share one ordering pipeline:

| Surface | Authoritative Code Path | Current Group Order | Current Within-Group Order | Reads `walk_by`? |
| --- | --- | --- | --- | --- |
| **1. Record walk lines** (`‹ prev · ↑ Album · next ›`), `walk.order` / `walk.groups` JSON, `bob records show` | `src/native/albums/walk.rs` (`project_walk_with_outline`, lines 208–315) | `walk_by` choice outline pre-order (flat if unset) | Hardcoded `members.sort_by(title_order)` (lines 228, 234, 345) | Yes |
| **2. Album Tracks** (`<album>/tracks/.../*.md`), Track Card Records cabinet, **Track PDF Editions** (`bob ref create <track>`) | `src/native/albums/tracks.rs` (`project_track_membership`, lines 223–310); `note_snapshot/album.rs:872` | Track field outline pre-order | **Sorted by `album_walk_order` position**, tie-break `title_order` (lines 281–299) | Yes (indirectly via `walk_order`) |
| **3. `[!records]` index** on `<album>.md` and Album Card Records cabinet | `src/native/albums/grouping.rs` (`finish_group`, lines 515–549) → `index.rs` | `index_group_by` else auto `group_field` outline pre-order | `index_by` subgroups (if >12 and ≥2 distinct values), then hardcoded `title_order` (lines 530, 587, 602) | **No** |
| **4. Album PDF Editions** (`bob ref create <album>`, e.g., `ref/notes/sase_blog_zettel_261206`) | `src/native/highlights_ref/note_snapshot/album.rs` (`build_edition` → `edition_order`, lines 677, 915–944) | Equals `[!records]` index grouping | Equals `[!records]` index order (`grouping.rs`) | **No** |

Meanwhile, on the Obsidian client side in `bob-plugins`:

- **`plugins/bob-ledger-tools/src/242t-plugin-record-walk-model.js` (lines 61–169, 436–517, 561–579):** Re-implements walk projection locally in JavaScript from `vault.getMarkdownFiles()`, `metadataCache`, and `albumReport.fields`. It sorts every group with `recordWalkTitleOrder` (alphabetical), iterates `field.choices` in declared order (note: it does **not** currently call `albumChoiceOutlinePreorder`, which is a latent bug if choices in YAML are not already in pre-order), and compares its computed `previous.stem`/`next.stem` against the note's written walk line. Any mismatch forces `state = "syncing"` (`reason: "neighbors_mismatch"`), hides the healthy rail, breaks `[N` / `]N` group jumps (`296g-plugin-nav-groups-records.js:47`), and triggers `albumScheduleSync("record-walk-mismatch")`.
- **`plugins/bob-ledger-tools/src/241l-plugin-album-data.js` (lines 523–544, 634–649):** `albumFrontmatterFingerprint` and `albumFingerprintNeedsSync` watch `record:` (`recordSignature`), `index_by`, and `index_facets`, but **do not watch top-level `walk_by`, `index_group_by`, or `tracks`**. Hand-editing those top-level keys in Obsidian Source mode does not trigger automatic `bob albums sync`.

```mermaid
---
title: "Why changing only walk_by splits Bob's album surfaces"
accTitle: "Current split album ordering versus proposed shared record_order"
accDescr: "Today walk_by drives walks and tracks while the records index and album PDF hardcode alphabetical title order and bob-plugins re-sorts in JavaScript. Under proposed record_order, one shared Rust ordering engine feeds all four projections and bob-plugins reads walk.order."
config:
  layout: dagre
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 230
---
flowchart TB
  subgraph TODAY["Today: split ordering across surfaces"]
    direction TB
    T_WB["`**walk_by**<br/>Choices field`"]
    T_WALK["`**walk.rs**<br/>Groups + title_order`"]
    T_TRACK["`**Tracks & Track PDFs**<br/>Uses walk_order`"]
    T_JS["`**bob-plugins**<br/>Re-sorts in JS`"]
    T_INDEX["`**grouping.rs**<br/>Hardcoded title_order`"]
    T_PDF["`**[!records] & Album PDF**<br/>Stays alphabetical`"]
    T_WB -->|"groups"| T_WALK
    T_WALK -->|"walk_order"| T_TRACK
    T_WALK -->|"mismatches if<br/>non-alphabetical"| T_JS
    T_INDEX -->|"ignores walk_by"| T_PDF
  end

  subgraph PROP["Proposed: one shared record_order engine"]
    direction TB
    P_CFG["`**walk_by + record_order**<br/>Group + sort or curated list`"]
    P_ENG["`**Shared order engine**<br/>Pinned list, field sort, tie-break`"]
    P_WALK["`**Record walks**<br/>+ walk.order JSON`"]
    P_TRACK["`**Tracks & Track PDFs**<br/>Uses walk_order`"]
    P_JS["`**bob-plugins**<br/>Reads walk.order`"]
    P_IDX["`**[!records] & Album PDF**<br/>Matches group order`"]
    P_CFG ==>|"one rule"| P_ENG
    P_ENG -.->|"walk lines"| P_WALK
    P_WALK -->|"walk_order"| P_TRACK
    P_WALK -.->|"authoritative"| P_JS
    P_ENG -.->|"matching group"| P_IDX
  end

  TODAY ~~~ PROP

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3

  class T_WB,T_WALK,T_TRACK focus
  class T_INDEX,T_PDF,T_JS risk
  class P_CFG,P_ENG,P_WALK,P_TRACK,P_IDX,P_JS outcome
  class P_CFG proposed
  class P_ENG proposed
  class P_IDX proposed
  class P_JS proposed
  style TODAY fill:none,stroke:#C0392B
  style PROP fill:none,stroke:#2E7D4F
```

*Caption: Today, `walk_by` feeds only record walks and tracks while `[!records]` and Album PDF Editions hardcode alphabetical `title_order` and `bob-plugins` re-sorts in JavaScript; a shared `record_order` engine aligns all four surfaces and lets `bob-plugins` trust `walk.order`.* *(Verified via `mmdc` 12.0.0 with PDF-mirroring config: 696×1041 px, 85.8% fit scale.)*

### 1.3 Empirical Survey of All 8 Vault Albums

Inspecting `bob albums list -f json` across Bryan's live vault (306 records across 8 albums) shows what ordering needs actually exist today:

| Album | Records | `walk_by` | `index_group_by` | `index_by` | `tracks` | Natural Within-Group Ordering Need |
| --- | ---: | --- | --- | --- | --- | --- |
| `sase_blog_zettel` | 72 | `section` | `section` | — | default (21) | **Curated pedagogical sequence** per section |
| `eat` | 107 | `category` | `category` | `location` | default (12) | Default `title`, or optional `status` / `visited desc` |
| `adventures` | 28 | `category` | — | `location` | default (21) | Default `title`, or `status` / `visited desc` |
| `subscriptions` | 28 | — | — | `category` | `[status, cadence]` (8) | **`amount desc`** (active/to_decide), **`ended desc`** (cancelled) |
| `tv` | 23 | — | — | — | off | `watched_on desc`, `verdict`, or `title` |
| `word_of_the_day` | 20 | — | — | — | off | `title` (`to_use`), **`used_on desc`** (`used`) |
| `podcasts` | 15 | — | — | — | default (3) | Alphabetical `title` (already ideal) |
| `movies` | 13 | — | — | — | default (6) | `watched_on desc`, `year desc`, or `verdict` |

Notice how cleanly the vault splits into two distinct needs: **1 narrative/curated album** (`sase_blog_zettel`, plus any future essays/talks/curricula) that needs **explicit hand-ordered lists**, and **5–6 data albums** that benefit from **field-based sorting** (including per-group sort overrides like `used: used_on desc` or `cancelled: ended desc`).

---

## 2. Critique of the Current `^walking-tracks` Plan

### 2.1 Product & Timing Critique

Before writing code, ask honestly whether this should happen *now* or *after* triaging `sase_blog_zettel`:

- **Why doing it before triage is risky:** In `~/bob/sase_blog_zettel.md`, `anchor` says *"dictate it in the spine, never here"* and `placed` says *"edit the article from now on, not this zettel."* All 72 zettels are still `seed`. If you spend a day implementing a cross-repo ordering engine before marking a single `anchor` or `fold`, you are polishing the staging area instead of moving to `sase_blog_contents.md`.
- **Why the feature still earns its keep:** Bryan actively reviews `sase_blog_zettel` through **Album PDF Editions** (`ref/notes/sase_blog_zettel_261206` via `bob ref create sase_blog_zettel`), **Album Track chapters** (`tracks/section/what.md`, `turn.md`, `gate.md`), and **`]n` walks** in Obsidian. Reading *Agent Hijack* before *Agents Are Single-Turn* and reading *Turn, Session, Clan, Tribe* last in its own section genuinely impairs both triage and structural review. More broadly, Bob's album-as-outline architecture (`album_tracks_v1` + `album_subtracks_v1` + `album_choice_descriptions_v1`) is incomplete without within-group ordering.
- **Practical takeaway:** Build it **lean and YAML-first** (no interactive drag/reorder UI, no new `bob albums update` ordering ops in v1) so it lands quickly, unblocks pedagogical reading across walks/tracks/PDFs, and works for data albums too.

### 2.2 Internal Contradiction: "Defined in a Track/Group" vs. "Sorting Strategy"

Re-read the two statements in `^walking-tracks`:

1. Title: *"configuring walking by the order that records are defined in a track/group"*
2. Sub-bullet 1: *"allow `walk_by` to accept a dict that specifies the sorting strategy used for records all within the same group"*

In Bob today, **neither statement resolves `sase_blog_zettel` on its own:**

- **Records are not defined in tracks or groups.** Track pages (`sase_blog_zettel/tracks/section/what/turn.md`) are Bob-owned read-only projections (`decisions:album-tracks-are-stored-projections`). Choices under `record.fields.section.values` store only `{label, parent, description}` (`src/native/records/schema.rs:1560`). Records live as independent files under `sase_blog_zettel/*.md`.
- **No algorithmic sorting strategy over existing fields yields pedagogical order.** Inspecting all 72 `sase_blog_zettel` files confirms their only frontmatter keys are `parent`, `type`, `title`, `status`, `claim`, `section`, and `created`. Every record currently has `status: seed`. Sorting `turn` by `created` gives: `multi_provider_swarms` (Nov 22) → `finalizers` (Nov 22) → `implemented_before_the_codex_app` (Nov 29) → `agents_are_single_turn` (Dec 3) → `subagents_are_not_enough` (Dec 3) → `the_fork_macro` (Dec 4) → `turn_session_clan_tribe` (Dec 4) → `agent_hijack` (Dec 4). Sorting `close` by `created` puts the final CTA (`out_of_tokens`) *first*. Brainstorm order is not pedagogy.

Therefore, `sase_blog_zettel` **must** author an explicit sequence somewhere—and a complete design must cleanly separate (while composing) **explicit curated sequences** and **algorithmic field sorting**.

### 2.3 Why Overloading `walk_by:` into a Dict Is the Wrong YAML Surface

Although putting everything under `walk_by: { ... }` is intuitive at first glance, checking the actual codebase exposes **four concrete hazards**:

1. **Split-brain across `[!records]` and Album PDF Editions:** `docs/records.md` explicitly establishes that `walk_by` selects walk grouping *"and does not change index order or grouping,"* while `docs/records.md:105` promises that *"With `walk_by` naming the same field [as `index_group_by`], the index order is exactly the `]n` walk order."* Today, `grouping.rs::finish_group` (which drives `[!records]`, the Album Card Records cabinet, and `bob ref create <album>` PDF Editions) never reads `walk_by`. If within-group order lives inside `walk_by:`, either `[!records]` and `sase_blog_zettel_261206.pdf` stay alphabetical (breaking Bryan's Highlights review workflow and the documented parity rule), or `[!records]` starts depending on `walk_by` (breaking separation of concerns).
2. **Destructive downgrade on un-upgraded hosts:** `src/native/albums/mod.rs:1109–1144` (`frontmatter_selector`) decodes `walk_by` strictly as `Value::String`. If `walk_by:` becomes a YAML mapping, any older `bob` host running `bob nightly` or `bob albums sync` emits `album_walk_by_invalid` and **silently collapses grouped `section` walks back to flat alphabetical order**, rewriting all 72 walk lines. By contrast, an unknown top-level sibling key (`record_order:`) is ignored by older `bob` hosts, leaving `walk_by: section` intact!
3. **Breaks Schema Card `w` toggle, `walk_by.set`, and Undo spans:** In `bob-plugins` (`241yg-plugin-album-schema-walk-by.js:24`), pressing `w` sends `{"op": "walk_by.set", "field": next | null}`. In `bob-cli` (`src/native/albums/update/spans.rs:544–665`), `patch_walk_by` assumes a single scalar line and either deletes the entire `walk_by` span or overwrites it with a scalar string. Turning `walk_by` into a 70-line dict means `w` either risks wiping curated lists, refuses with *"edit in YAML"*, or requires complex multi-line dict surgery and restoration logic in `spans.rs`.
4. **Forced YAML/JSON divergence and awkward ungrouped albums:** At least eight `bob-plugins` modules (`241u`, `241w`, `241x`, `241yg`, `242i`, `242t`, `242va`, `296g`) check `typeof album.walk_by === "string"`. Changing JSON `walk_by` to an object would be a breaking `!` contract change (`decisions:bob-cli-releases-ride-a-daily-train`), so JSON would have to split `"walk_by": "section"` and `"record_order": {...}` anyway. Moreover, an ungrouped album (`subscriptions`, `word_of_the_day`, `movies`) shouldn't have to author a fieldless `walk_by: { sort: ... }` just to sort its records.

### 2.4 Three Hidden Codebase Traps Missed by a Surface-Level Plan

1. **`bob-plugins` `242t-plugin-record-walk-model.js` will reject non-alphabetical walk lines:** Because `242t` re-sorts locally with `recordWalkTitleOrder` (line 106) and verifies `writtenPrev?.stem === previous?.stem && writtenNext?.stem === next?.stem` (lines 506–511), any non-alphabetical walk line traps every Record Card rail in `"syncing"` (`neighbors_mismatch`), disables `[N` / `]N` (`296g:47`), and repeatedly schedules `bob albums sync`.
2. **`bob-plugins` `241l-plugin-album-data.js` will not auto-sync edits to top-level walk/order keys:** `albumFingerprintNeedsSync` (lines 634–649) omits `walk_by`, `index_group_by`, and `tracks`. Adding `record_order` (plus those three existing keys) ensures saving `sase_blog_zettel.md` in Obsidian Source mode triggers sync within 3 seconds.
3. **`bob records update` only replans walks on group changes (`src/native/records/cli.rs:2825`):** `walk_membership_changed` compares only `group_value(field, before) != group_value(field, after)`. Once within-group sorting can read another field (e.g., `visited`, `amount`, `status`), updating that field on a record will leave walk lines stale unless `walk_membership_changed` is generalized to check whether the projected walk order itself changed.

---

## 3. Comparison of Architectural Approaches

Five credible approaches exist for where within-group order lives and how it is configured:

| Criterion | A1: Per-record numeric `order` field + field sort | A2: `records:` list inside `record.fields.*.values.<c>` | A3: Polymorphic `walk_by:` dict (task as written) | A4: External prose spine (`sase_blog_contents`) or write-back tracks | **A5 (Recommended): Dedicated top-level `record_order:` key** |
| --- | --- | --- | --- | --- | --- |
| **Editing pedagogical sequence of 8–10 zettels** | Poor (edit multiple files, BASIC numbering `10, 20, 15`) | Good (one file, Vim `ddp`) | Good (one file) | Fragile (cross-note or breaks read-only tracks) | **Good** (one file, Vim `ddp`) |
| **Clean record notes, Record Cards & PDFs** | No (`Order: 30` clutters cards & meta lines) | Yes | Yes | Yes | **Yes** |
| **Supports data albums (`amount desc`, `used_on desc`)** | Yes | No (must repeat or can't sort flat albums) | Awkward on ungrouped albums | No | **Yes** (scalar, flat list, or per-group rules) |
| **Aligns `[!records]` & Album PDF Editions** | Yes | Yes | Awkward (violates `walk_by` boundary) | Awkward | **Yes** (shared across all 4 surfaces) |
| **Preserves Schema Card `w` toggle & `walk_by.set`** | Yes | Yes (but breaks `choice.set` compacting & Undo) | **No** (conflicts with scalar `walk_by`) | Yes | **Yes** (100% untouched) |
| **Older `bob` host behavior** | Safe (plain number field) | **Hard error** (`InvalidChoice` holds entire album) | **Degrades badly** (`album_walk_by_invalid` flattens walk) | Unsafe / high churn | **Graceful** (ignored; keeps `walk_by: section` grouped) |
| **Obsidian Bases compatibility** | Native (`sort: order ASC`) | No | No | No | Field sorts match; curated lists are Bob-side |
| **Rename / recategorize drift** | Zero drift | Warns on drift (wikilink support mitigates rename) | Warns on drift (wikilink support mitigates rename) | High ambiguity (prose links vanish as drafted) | Warns on drift (**accepting wikilinks mitigates rename**) |
| **Keeps `decisions:album-tracks-are-stored-projections`** | Yes | Yes | Yes | Violated by write-back tracks | **Yes** |

### Why Each Rejected Alternative Loses

- **A1 (Numeric `order` field on records):** Technically clean for data albums and Obsidian Bases, and zero rename drift—but genuinely bad ergonomics for `sase_blog_zettel`. Pedagogical sequence is a *relational property of a section*, not an intrinsic fact about one zettel. Reordering 8 zettels forces editing multiple files or juggling fractional numbers (`15`, `12.5`), moving a zettel to another section leaves a colliding `order: 3`, and every zettel's Record Card, track meta line, and PDF card gets polluted with a meaningless `order` field. (Note: under A5, any album that *wants* a numeric `rank`/`order` field can still declare one and write `record_order: rank`—A5 subsumes A1 without forcing it on `sase_blog_zettel`!)
- **A2 (Lists inside `record.fields.section.values.<choice>`):** Mixes **instance data** (72 record filenames) into the **record type schema** (`record:`), hard-errors on older `bob` hosts (`src/native/records/schema.rs:1560`), complicates `bob albums update` (`choice.set` compacting, `choice.move`, `spans.rs`, Undo), cannot sort ungrouped albums, and creates ambiguity if two choice fields both define lists.
- **A3 (Polymorphic `walk_by:` dict):** Detailed in §2.3—splits `[!records]` / Album PDFs from walks/tracks, collapses walks on older hosts, breaks Schema Card `w` / `walk_by.set`, and forces YAML/JSON shape divergence.
- **A4 (External prose spine like `sase_blog_contents.md`, or editable write-back tracks):**
  - Reading order from `sase_blog_contents.md` introduces cross-note preimage guards across capture, record writes, album sync, PDF editions, and Obsidian plugin watchers; breaks on duplicate mentions, footnotes, or `cut`/`later` zettels absent from the spine; and **self-destructs as Bryan drafts**, because `placed` zettels replace `→ [[...]]` bullet links with prose.
  - Write-back tracks violate `decisions:album-tracks-are-stored-projections`, break the SHA-256 `edited` tamper guard, and create split-brain authorship between parent chapter tracks (`what.md`) and child subtracks (`what/turn.md`).

---

## 4. Explicit Requirement Adjustments

Every proposed departure from `^walking-tracks` as written is called out explicitly below:

| # | Original Requirement (`^walking-tracks`) | Recommended Adjustment | Justification |
| --- | --- | --- | --- |
| **R1** | Allow `walk_by` to accept a dict for within-group sorting | Keep `walk_by: <field>` as a scalar selector; add a dedicated top-level **`record_order:`** sibling key | Preserves Schema Card `w` / `walk_by.set` / Undo, avoids JSON `walk_by` break, avoids flattening walks on older hosts, and naturally supports ungrouped albums and index/PDF parity. |
| **R2** | Scoped to "walking" (`walk_by`) | Apply `record_order:` across **all four** projections: Record walks, Album Tracks & Track PDFs, `[!records]` index, and Album PDF Editions | Keeps `sase_blog_zettel.md`, `sase_blog_zettel_261206.pdf`, `tracks/section/*.md`, and `]n` in one coherent pedagogical order (matching `docs/records.md:105`). |
| **R3** | Conflates "defined in a track/group" with "sorting strategy" | Support **both** explicit curated lists (`groups.<choice>: [stem, ...]`) **and** declarative field sorting (`<field> [asc\|desc]`) under `record_order:` | Curated lists solve `sase_blog_zettel` without polluting records; field sorting solves `subscriptions`, `eat`, `adventures`, `movies`, `tv`, and `word_of_the_day` cleanly. |
| **R4** | Mentions "defined in a track" | Author curated lists in `<album>.md` YAML (accepting bare stems or wikilinks), never in generated track files | Preserves `decisions:album-tracks-are-stored-projections` and single-writer `bob albums sync`. |
| **R5** | Unspecified client/write-path updates | Update `bob-plugins` (`242t` to trust `walk.order`, `241l` to auto-sync top-level walk/order keys) and generalize `bob records update`'s walk-change check | Prevents `neighbors_mismatch` rail lockup, enables save-to-sync in Source mode, and keeps field-sorted walk lines current on record edits. |
| **R6** | Implicit scope of UI/authoring | Keep v1 **YAML-first** (no new `bob albums update` order ops or Obsidian drag/keyboard reorder UI yet) | Ships lean without blocking `sase_blog`; respects `decisions:corpus-before-mechanism`—add UI only if real authoring friction justifies it. |

---

## 5. Recommended Solution: Technical Specification

### 5.1 Album Frontmatter Syntax (`record_order:`)

`record_order` is an optional top-level frontmatter key beside `walk_by`, `index_group_by`, `index_by`, `index_facets`, and `tracks`. When absent, behavior is **100% byte-identical** to today (`title asc`).

It accepts **three clean shapes**:

#### Shape 1: Scalar sort spec (applies within every group, or to the entire flat album)

```yaml
# Example: subscriptions.md
record_order: amount desc
```

Grammar: `<key>` or `<key> asc` or `<key> desc` (case-insensitive direction, default `asc`). Valid `<key>` values are `title`, `created`, or any declared **scalar** (`list: false`) schema field.

#### Shape 2: Sequence of records (curated order for an ungrouped flat album)

```yaml
# Example: a flat curated/ranked album with no walk_by
record_order:
  - first_record
  - second_record
```

Unlisted members deterministically follow in `title asc` order.

#### Shape 3: Mapping (grouped albums with default sort and/or per-group overrides)

```yaml
walk_by: section
index_group_by: section
record_order:
  field: section          # optional: single-value Choices field that `groups:` keys belong to.
                          # Defaults to walk_by, else index_group_by, else auto group_field.
  default: title          # optional: sort spec for unlisted records and unconfigured groups (default: title).
  groups:                 # optional: map of <choice_key> -> sort spec OR list of record stems/wikilinks
    intro:
      - what_came_before
      - swes_build_the_software_factory
      - inspired_by_the_sase_paper
    turn:
      - turn_session_clan_tribe
      - agents_are_single_turn
      - finalizers
      - the_fork_macro
      - agent_hijack
      - subagents_are_not_enough
      - multi_provider_swarms
      - implemented_before_the_codex_app
```

Per-group **sort strategies** use the exact same `groups:` map:

```yaml
# Example: subscriptions.md
record_order:
  field: status
  default: amount desc
  groups:
    cancelled: ended desc
```

```yaml
# Example: word_of_the_day.md
record_order:
  field: status
  default: title
  groups:
    used: used_on desc
```

**Why flat choice keys work cleanly with subtracks:** Per `decisions:album-subtracks-nest-by-choice-parent`, every choice key in a field is unique and flat (`what`, `turn`, `gate`—never `what/turn`), and a parent chapter renders its own direct records before its child subtracks. Keying `groups:` by flat choice key means reparenting a subtrack never breaks `record_order`.

**Accepting both bare stems and wikilinks in curated lists:** Normalize each list entry by stripping optional `[[...]]`, `|alias`, `#heading`, `.md`, and a matching `<album>/` prefix to its bare record stem (rejecting links that explicitly point to a *different* folder with a warning). Bare stems (`agent_hijack`) keep YAML concise and quote-free; wikilinks (`"[[sase_blog_zettel/agent_hijack]]"`) give authors optional Obsidian rename-tracking when desired.

### 5.2 Exact Comparator & Sort-Key Semantics

Every comparison is total, deterministic, and always breaks ties with `title_order` (lowercase title, then vault-relative slash path in Unicode scalar order):

| Key / Field Kind | `asc` Order | `desc` Order | Missing / Blank / Invalid Value |
| --- | --- | --- | --- |
| `title` | `title_order` | Reverse lowercase title, then `path` asc | Never missing (fallback humanized stem) |
| `created` | Parsed RFC3339 / `%Y-%m-%dT%H:%M:%S%z` timestamp (fallback `YYYY-MM-DD` at `00:00:00`) | Reverse chronological | **Always last** (`NULLS LAST`) |
| `Choices` (`list: false`) | **Choice outline pre-order index** (or declared order if flat) | Reverse choice index | **Always last** |
| `Date` (`list: false`) | Parsed `NaiveDate` chronologically | Reverse chronological (newest first) | **Always last** |
| `Number` (`list: false`) | Finite `f64::total_cmp` ascending | Largest first | **Always last** |
| `Text` / `Link` / `Url` (`list: false`) | Case-folded display text (`fold_display`) | Reverse case-folded display text | **Always last** |
| `list: true` field | Rejected with warning (`album_record_order_list_field`), falls back to `title asc` | — | — |

**Note on `GroupingRecord.created`:** Today `src/native/albums/grouping.rs:699` truncates `created` to `NaiveDate` (`..10`). Because `GroupingRecord.fields` already retains the raw `created` scalar string, parsing the full timestamp (falling back to `NaiveDate`) enables exact same-day chronological sorting without extra file I/O.

**Note on pinned lists + fallback:** Within a group configured with a pinned list `[a, b, c]`, any member in that group whose stem is in the list sorts first by its 0-based list position; all remaining (unlisted) members of that group sort after the pinned members using `record_order.default` (default `title asc`).

### 5.3 Shared Semantics Across All Four Ordering Surfaces

Introduce one pure ordering helper (e.g., `src/native/albums/order.rs`) consumed identically by all four surfaces:

1. **Record walks (`src/native/albums/walk.rs`):**
   - Grouped (`walk_by: F`): groups stay in `F`'s outline pre-order (plus trailing `⚠️ Needs <F>`). Within each choice group `c`, apply `groups[c]` if `record_order.effective_field == Some(F)`, else `record_order.default`. Within `⚠️ Needs <F>`, apply `record_order.default`.
   - Flat (`walk_by` unset): apply `flat` pinned list (if any), else `record_order.default`.
2. **Album Tracks & Track PDF Editions (`src/native/albums/tracks.rs`):**
   - When `walk_by` is set and matches `record_order.effective_field` (e.g., `sase_blog_zettel` with `walk_by: section`), `tracks.rs` **already** sorts every track's `members` and `direct_members` by `album_walk_order`! That gives pedagogical order inside every `section` track, inside parent chapter tracks (`what.md`), inside Track PDF Editions (`bob ref create sase_blog_zettel/tracks/section/what`), *and* puts `tracks/status/anchor.md` in full essay reading order automatically.
   - When `walk_by` is unset (e.g., `subscriptions.md` with `record_order: { field: status, default: amount desc, groups: { cancelled: ended desc } }`), `project_track_membership` should additionally apply `groups[c]` when rendering a track whose `field == record_order.effective_field`.
3. **`[!records]` Index (`src/native/albums/grouping.rs` & `index.rs`):**
   - Pass the album's effective `RecordOrder` into `group_records_with_outlines` / `finish_group`:
     - For a heading group `c` of field `H`: if `record_order.effective_field == Some(H)` and `groups[c]` exists, use `groups[c]`; otherwise use `record_order.default` (or `flat` for ungrouped albums).
     - When `index_by` subgrouping is active (>12 direct records and ≥2 distinct subgroup values, as in `eat.md`), `index_by` still owns the subgroup headings and `record_order` sorts records *inside each subgroup* instead of hardcoded `title_order`.
   - `peek` (first 3 titles in Album Card / owner catalog) automatically reflects the ordered head of each group.
4. **Album PDF Editions (`src/native/highlights_ref/note_snapshot/album.rs`):**
   - Already derives `edition_order(&grouping)` directly from `grouping.rs`, so `bob ref create sase_blog_zettel` (body, Contents, and PDF bookmarks) automatically prints in pedagogical order with zero duplicated logic.

### 5.4 Validation & Fail-Soft Diagnostics

Follow Bob's established non-holding warning convention (`decisions:album-fields-carry-descriptions`, `docs/records.md`): malformed or drifted `record_order` never damages or holds the album, never blocks capture, and never blocks sync:

| Warning Code | Trigger | Behavior |
| --- | --- | --- |
| `album_record_order_invalid` | Wrong YAML type, unknown mapping key, or invalid sort direction | Warn and fall back to `title asc` for the invalid entry |
| `album_record_order_field_unknown` | `field:` or a sort key names an undeclared field | Warn and fall back to `title asc` |
| `album_record_order_not_choices` | `field:` names a non-Choices or list field | Warn and ignore `groups:` |
| `album_record_order_list_field` | Sort spec names a `list: true` field | Warn and fall back to `title asc` |
| `album_record_order_group_unknown` | A key in `groups:` is not a declared choice of the target field | Warn and skip that group entry |
| `album_record_order_record_unknown` | A stem/link in a curated list does not match any record in the album folder (e.g., deleted or renamed) | Warn naming stem + group and skip it |
| `album_record_order_record_wrong_group` | A stem in `groups.<c>` exists in the album, but its actual `<field>` value is `<other>` | Warn naming stem, expected group, and actual group; skip it (record remains in `<other>`) |
| `album_record_order_record_duplicate` | A stem appears more than once in the same list | Warn and keep first occurrence |

**Crucial UX choice — unlisted records emit NO warning:** When Bryan captures a new zettel (`New Idea @sase_blog_zettel/ - section:: turn`), it deterministically appends to the end of `turn` in `default` (`title`) order without turning the Album Card amber. Only real drift (missing, moved, or duplicated references) warns.

### 5.5 Write Paths, `bob albums update`, and `schema_fingerprint`

- **`bob records new` & `bob capture`:** Already call `plan_album_walk_radius` and `plan_album_write` using the shared projection. An unlisted new record lands at the end of its group, rewriting at most 3 walk lines and rebuilding `[!records]` in the same guarded transaction—zero capture latency impact (`decisions:capture-keystrokes-have-latency-budgets`).
- **`bob records update` (`src/native/records/cli.rs:2745–2852`):** Replace `walk_membership_changed` (which checks only `group_value` change) with `walk_order_changed` comparing `album_walk_order(before) != album_walk_order(after)` over the already-loaded `FolderIndex` + overlay. That handles group moves, title changes, and within-group sort-field edits uniformly in microseconds.
- **`bob albums update` (`src/native/albums/update/`):**
  - `walk_by.set` and Schema Card `w` remain completely unchanged!
  - `schema_fingerprint` (`src/native/albums/report.rs:668`): absent `record_order` keeps today's hash byte-identical; present `record_order` appends a domain-separated `"bob-album-record-order-v1"` hash layer (matching `bob-album-walk-by-v1` and `bob-album-tracks-v1`).
  - `field.remove` (`ops.rs:1443`) refuses if `record_order` names that field (`key_path: "record_order"`, hint `edit in YAML (y)`), matching `index_by` and `index_group_by`.
  - `choice.remove` refuses if `record_order.groups` still names that choice (`key_path: "record_order.groups.<choice>"`).
  - `walk_needs_replan` (`plan.rs:406`) continues to replan when `walk_by` or its outline pre-order changes; manual YAML edits to `record_order` are synced by `bob albums sync` (or Obsidian's auto-sync watcher).

### 5.6 Additive JSON Contract & `bob-plugins` Updates

- **JSON contract (`bob albums list|check -f json`):**
  - **Keep `"walk_by": "section" | null` unchanged** (zero breaking `!` change!).
  - **Keep `"walk": { state, total, counts, order, groups }`** unchanged in shape (`walk.order` and `walk.groups[].head` now reflect `record_order`).
  - Add `"album_record_order_v1"` to top-level `capabilities[]`.
  - Add `"record_order": null | { field, default, flat, groups }` to each album entry for inspection and subtle Album Card / Schema Card display (e.g., quiet `· custom order` or `· sorted by amount desc` badge).
- **`bob-plugins` (`242t-plugin-record-walk-model.js`):**
  - Stop re-sorting in JavaScript when `albumReport.walk.order` is authoritative!
  - Specifically, notice that in `walk.rs`, `albumReport.walk.order` is the exact concatenation of contiguous slices of length `albumReport.walk.groups[i].count`. When `albumReport.walk.order` contains the exact same set of stems as the vault folder's current Markdown members, and every member's cached `frontmatter[walkBy]` agrees with its slice's `group.value`, `242t` can construct `ordered` and `groups` **directly from `albumReport.walk.order` + `albumReport.walk.groups`**!
  - This eliminates Rust/JS ordering drift forever, works for every `record_order` mode (curated lists, dates, numbers, choice outlines) with zero duplicated comparator code in JS, and fixes `242t`'s pre-existing latent bug where out-of-order subtrack declarations weren't run through `albumChoiceOutlinePreorder`.
  - When local vault membership or a record's `walk_by` value has just changed before the report refreshes, fall back to `"syncing"` until the 3-second debounced `bob albums sync` lands (or local fallback when `record_order` is absent).
  - Also gate on `"album_record_order_v1"` if `albumFrontmatter.record_order` is present and the CLI report lacks that capability (mirroring `RECORD_WALK_GROUP_CAPABILITY`), showing a clear syncing/upgrade state instead of looping `neighbors_mismatch`.
- **`bob-plugins` (`241l-plugin-album-data.js`):**
  - Add `walkBy`, `indexGroupBy`, `tracks`, and `recordOrder` (canonicalized with `albumStableStringify`) to `albumFrontmatterFingerprint` and `albumFingerprintNeedsSync` so editing `record_order:` in `sase_blog_zettel.md` triggers automatic `bob albums sync` and refreshes walk lines, `[!records]`, and tracks within 3 seconds.

### 5.7 Multi-Host Rollout Safety

1. Land `bob-cli` changes and wait for the daily release train (`decisions:bob-cli-releases-ride-a-daily-train`) or install on every host (`athena`, `apollo`, `mac`) until `bob albums list -f json` reports `"album_record_order_v1"`.
2. Land `bob-plugins` changes and run `bob plugins sync` on each desktop host.
3. Add `record_order:` to `~/bob/sase_blog_zettel.md` and run `bob albums sync`.

Even if an older host accidentally runs `bob albums sync` during rollout, it ignores top-level `record_order:` and keeps `walk_by: section` intact (only temporarily sorting within sections alphabetically—never holding the album and never collapsing to flat ungrouped).

---

## 6. Worked First Use-Case: `~/bob/sase_blog_zettel.md`

Stress-testing the proposed YAML on all 72 live records in `~/bob/sase_blog_zettel/` (incorporating the sequencing notes from `sase_blog_zettel_claims_review.md` and `sase_blog_anchor_fold_playbook.md`):

```yaml
walk_by: section
index_group_by: section
record_order:
  groups:
    intro:
      - what_came_before
      - swes_build_the_software_factory
      - inspired_by_the_sase_paper
    what:
      - sase_is_a_meta_harness
      - mayor_vs_cockpit
      - why_a_tui
      - breadth_and_depth
      - recursive_sase_improvement
      - sase_is_many_abstractions   # claim literally bridges into the sub-sections below
    macros:
      - layers_of_prompt_management
      - the_prompt_composer
      - model_alias_pools
      - alternations
      - agent_control_flow
      - the_wait_directive
    the_agent_cli:
      - microsoft_ceo_thinks_model_agnostic_architecture_is_good
      - agent_cli_installs_and_updates
      - usage_limits_and_api_costs
      - auto_retry_agent_failure
    memory:
      - memory                      # AGENTS.md Files are Not Enough
      - glossary_and_decisions_memory_webs
      - skills_should_be_procedural_memories
    turn:
      - turn_session_clan_tribe     # taxonomy first, not last!
      - agents_are_single_turn
      - finalizers
      - the_fork_macro
      - agent_hijack
      - subagents_are_not_enough
      - multi_provider_swarms
      - implemented_before_the_codex_app
    gate:
      - plan_mode_is_a_gate         # familiar anchor first, worked payoff last!
      - a_gate_never_blocks_an_agent
      - a_gate_is_an_or_of_ands
      - gate_answers_carry_inputs
      - plan_gates_have_five_outcomes
    plan:
      - repos_vs_directories
      - audited_artifact_reads
      - artifact_links
      - beads_and_birds
      - bead_lifecycle
      - plans_that_scale
    project:
      - one_workspace_per_agent
      - host_owned_completion
      - commit_tags
      - every_command_is_a_record
      - the_machine_is_the_bottleneck
      - monorepo_tools_are_trending
    automation:
      - five_layers_of_yaml
      - everything_is_a_plugin
      - jobs_are_deterministic
      - mentors
    how_i_use_sase:
      - areas_of_responsibility
      - types_of_tokens
      - research_swarms
    not_ready:
      - sase_is_too_complex
      - ai_slop
      - fighting_slop
    close:
      - swes_only_build_factories_now
      - tree_shaker_not_a_jelly_maker
      - out_of_tokens               # CTA last (optimal_experience moves to `what` on revision)
```

Notice three ergonomic wins right away:

1. **Compact & scannable:** ~75 lines of clean, quote-free YAML—reordering any section is a 1-second Vim edit.
2. **Partial curation works cleanly:** `tui` (singleton) and `future` (10 brainstorming items) are omitted and automatically fall back to `title asc` with zero warnings.
3. **Every surface updates together:** `]n` walk lines, `tracks/section/what.md` (with `sase_is_many_abstractions` bridging directly into `## 📜 Prompt language (macros)`), `tracks/section/what/turn.md`, `tracks/status/anchor.md` (all anchors in full essay reading order!), `sase_blog_zettel.md`'s `[!records]` index, and `bob ref create sase_blog_zettel` PDF Editions all share the exact same pedagogical sequence.

---

## 7. Implementation Roadmap & File Map

### Phase 1 (Recommended v1 — Lean, Complete, YAML-First)

1. **`bob-cli` — Parsing, ordering engine, and diagnostics:**
   - New module `src/native/albums/order.rs`: `RecordOrder`, `SortSpec`, `SortDirection`, `GroupOrder`, record-stem/wikilink normalizer, total comparator (pinned list + typed field sort + `NULLS LAST` + `title_order` tie-break), and drift/validation warnings.
   - `src/native/albums/mod.rs`: parse top-level `record_order:` from its own YAML span into `AlbumDeclaration` (preserving fail-soft warnings).
   - `src/native/albums/grouping.rs`: retain full `created` timestamp on `GroupingRecord` (or parse from `fields`), thread `RecordOrder` into `group_records_with_outlines` and `finish_group` (so `[!records]`, peeks, and Album PDF Editions honor `record_order`).
   - `src/native/albums/walk.rs`: thread `RecordOrder` into `project_walk_with_outline` / `album_walk_projection`.
   - `src/native/albums/tracks.rs`: ensure tracks inherit `album_walk_order` (already true) and apply per-field `record_order.groups` even when `walk_by` is unset.
   - `src/native/albums/report.rs`: add `"album_record_order_v1"` capability, additive `"record_order"` JSON field (keeping `"walk_by"` as `string | null`), and domain-separated `schema_fingerprint` layer; emit drift warnings (`record_unknown`, `record_wrong_group`, `record_duplicate`) once folder members are loaded.
   - `src/native/records/cli.rs`: generalize `walk_membership_changed` to `walk_order_changed`.
   - `src/native/albums/update/{ops.rs,plan.rs}`: guard `field.remove` / `choice.remove` when referenced by `record_order`.
   - `docs/records.md` & `docs/highlights-create.md`: document `record_order:` and its cross-surface contract.
2. **`bob-plugins` — Authoritative `walk.order` & auto-sync:**
   - `plugins/bob-ledger-tools/src/242t-plugin-record-walk-model.js`: prefer `albumReport.walk.order` + `albumReport.walk.groups` slices when local folder stem set and `walk_by` values agree; gate on `album_record_order_v1` when `albumFrontmatter.record_order` is authored.
   - `plugins/bob-ledger-tools/src/241l-plugin-album-data.js`: include `walk_by`, `index_group_by`, `tracks`, and `record_order` in `albumFrontmatterFingerprint` and `albumFingerprintNeedsSync`.
   - `plugins/bob-ledger-tools/src/241u-plugin-album-header-model.js` & `241x-plugin-album-schema-dom.js`: optional quiet display pill when `record_order` is active.
   - `npm run build`, `npm test`, `npm run docs:check`, and `bob plugins sync`.
3. **Vault adoption:**
   - After upgrading `bob-cli` and `bob-plugins` on all hosts, add `record_order:` to `~/bob/sase_blog_zettel.md` and run `bob albums sync` + `bob albums check`.

### Phase 2 (Deferred — Only If Earned by Real Usage)

- `bob albums update` ops for reordering (`order.set` / `order.move`) and interactive `J`/`K` reordering in the Album Card / Track Card Records cabinet.
- Decision record candidate if adopted: `decisions:album-record-order-governs-within-group-sequence` (leaving `decisions:album-tracks-are-stored-projections` and `decisions:album-subtracks-nest-by-choice-parent` untouched).
