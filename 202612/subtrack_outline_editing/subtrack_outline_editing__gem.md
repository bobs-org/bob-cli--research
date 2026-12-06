# Designing First-Class Album Subtrack Support in the Property Card Editor

- **Date:** 2026-12-06
- **Author:** Researcher `gem` (independent analysis)
- **Repositories Audited:** `bob-cli` (`2e94f00f`), `bob-plugins` (`2c386ec2`)
- **Governing Decisions:** `decisions:album-subtracks-nest-by-choice-parent`, `decisions:album-tracks-are-stored-projections`, `decisions:album-choices-carry-descriptions`, `decisions:album-fields-carry-descriptions`, `decisions:cabinets-absorb-catalogs-at-render-time`, `decisions:q-and-ctrl-bracket-mirror-esc`, `decisions:bob-cli-releases-ride-a-daily-train`
- **Mermaid Verification:** Rendered and visually inspected with `@mermaid-js/mermaid-cli@12.0.0` (PDF-mirroring strict config, DejaVu Sans, fit scales 100.0% and 79.1%)

---

## 1. Executive Summary & Premise Check

Bryan's intuition — *"I don't think that subtracks can be specified in the property card editor currently"* — turns out to be **both technically surprising and experientially right**:

1. **The backend is already ~90% built.** `bob-cli` already validates, plans, applies, dry-run previews, and undoes choice nesting (`parent:`) through `bob albums update` (`choice.add`, `choice.set`, and `field.add`), enforces cycles, list-field refusals, child-guard removals, and the 16-level depth cap (`MAX_OUTLINE_DEPTH`), and advertises `album_subtracks_v1`.
2. **A minimal plugin hook exists, yet subtracks feel non-existent — and are actively broken.** `bob-plugins` shipped a narrow `p` Parent Picker (`30e550e5`, `241yh-plugin-album-schema-parent.js`), but:
   - Subtracks cannot be specified when **creating a choice (`c`)**, **editing a choice (`Enter`)**, or **adding a field (`a`)**, and flat fields give zero visual cue that nesting exists.
   - Even if a user discovers `p` buried in a 10-item footer after focusing a chip, the picker suffers from **four live interactive bugs**: typing in its filter box does not filter the list, arrow keys and `Enter` cannot select a different parent, digits are hijacked during filtering, and picking a row closes the stage into browse mode requiring a separate second `Enter` while `Save ⏎` sits broken.
   - Once a field *does* have nested choices, **reordering (`Alt+J`/`K`, `m`), drag-and-drop, add-placement ghosts, `Nearby ·` description context, and post-save track projection sync all break or drift**.
   - On the `bob-cli` side, **four small bugs** leave grouped walks un-replanned on reparent (`plan.rs:409–454`), ignore `TrackSelection` when computing track impact (`ops.rs:2955–2977`), over-report track page rewrites on pure description edits (`ops.rs:3046–3059`), and misformat new subtrack creation previews.

**Critique Verdict:** Adding first-class subtrack authoring to the **Album Schema Card (`=`)** is an **emphatically good idea** — provided we tighten the scope and guardrails rather than bolting another modal or cramming nesting into the generic `+` Property Editor. Hand-editing `parent:` in YAML is fragile (typos, cycles, scattered child declarations, and invisible track-path breakage). Making subtracks first-class inside `=` turns `bob-cli`'s existing safety engine into an **intuitive, reliable, and editorial-grade outline editor**.

**Recommended Solution (Option B):** Keep subtracks strictly in the **Album Schema Card (`=`)**, upgrade the schema card into a **progressive-disclosure hairline outline tree** (flat fields stay compact chip clouds; nested fields render with crisp tree rails, parent/leaf hierarchy, and subtrack counts), unify parent selection into **one shared inline Parent Picker** inside Edit Choice, Add Choice, one-step `Shift+C` / `+ sub` Subtrack Creation, and a fast `p` shortcut, enforce a clear **quiet sibling reorder vs. loud previewed reparent** boundary, auto-sync track projections post-apply (following an open Track Card if moved), and land the four surgical, strictly additive `bob-cli` fixes alongside it.

---

## 2. Terminology & Surface Boundary (`=` vs. `+`)

In Bob's vocabulary (`glossary:property-card`, `glossary:album-card`, `glossary:album-subtrack`, `bob-plugins/docs/albums.md`, `bob-plugins/docs/property-editor.md`), "the property card editor" spans two distinct modals with a deliberate ownership split:

| Surface | Key | Modal / Code | What It Owns on an Album Note | Should It Edit Subtracks? |
| --- | --- | --- | --- | --- |
| **Album Schema Card** ("album card editor") | `=` (on Album Note, Track Card, or climbing from Record Card) | `AlbumSchemaCardModal` (`241y-plugin-album-schema-card.js`) | `record:` schema — fields, choice labels/emojis/descriptions, order, `walk_by`, and choice **`parent:` (Album Subtracks)** | **Yes — sole authoring home** |
| **Generic Property Editor** | `+` | `PropertyEditorModal` (`bob-cli: src/native/props/roles.rs:264–299`) | Loose frontmatter keys (`tracks:`, `status`, `parent` note link via `Lives under`). Marks `record` as **card-owned** and hands off to `=`. | **No** — keep `record` card-owned |
| **Record Card** | `=` (on a Record Note) | `RecordCardModal` (`242o-plugin-record-card-dom.js:327–352`) | Selecting an existing choice/subtrack value on a record; already renders nested choices in pre-order with indentation and breadcrumbs. `=` climbs to Album Schema Card. | **Read/pick only** (already works) |

Two important boundaries follow immediately:

1. **Subtracks vs. top-level `tracks:` are different concepts.** Album Subtracks are choice-to-choice `parent:` links inside `record.fields.<field>.values` (`decisions:album-subtracks-nest-by-choice-parent`). Top-level `tracks:` (`true`, `false`, or `[field_a, field_b]`) decides *which* choice fields project Track Notes onto disk and is currently `Loose` in `+` (`roles.rs:264–299`). Do not conflate them into one scope; keep `tracks:` field selection as a separate concern while making sure subtrack previews accurately respect `tracks:`.
2. **List fields never nest.** `decisions:album-subtracks-nest-by-choice-parent` and `choice_outline.rs` explicitly prohibit `parent:` on `list: true` choice fields. All UI affordances must stay absent on list fields.

---

## 3. Current-State Codebase Audit

### 3.1 What Already Works in `bob-cli`

`bob-cli` already implements the core schema mutation contract needed by an editor:

- **Schema operations (`bob-cli: src/native/albums/update/protocol.rs`, `ops.rs`):**
  - `choice.add` accepts optional `parent: Option<String>` and `position: Option<usize>` (`protocol.rs:1024`, `ops.rs:1625`).
  - `choice.set` accepts `set.parent: Option<Option<String>>` (`Some(None)` clears `parent:` and compacts map entries back to scalar form when no description remains; `ops.rs:1775, 1850–1880`).
  - `field.add` accepts choices with optional `parent` (`protocol.rs:901–902`, `ops.rs:971–973`).
  - Multi-op atomic envelopes (`ops: [...]`) execute sequentially in one transaction and emit exact `inverse_ops` for single-step Undo.
- **Validation & invariants (`src/native/records/choice_outline.rs`, `ops.rs:2889`):**
  - Rejects `parent:` on list fields, self-parenting, unknown parent keys, cycles, depth above `MAX_OUTLINE_DEPTH = 16` (`choice_outline.rs:16`, `ops.rs:2889`), and `choice.remove` on any choice that still has children (`choice_has_children`).
  - Invalid hand-edited outlines emit a non-fatal `Warning` (`album_choice_parent_invalid`, `src/native/albums/mod.rs:644, 760`), holding track projection rather than locking out the album.
- **Capability advertisement (`report.rs:309`, `sync.rs:211`):** Both `bob albums report` and `bob albums sync` advertise `"album_subtracks_v1"`.

### 3.2 Four Verified Bugs in `bob-cli` Affecting Subtracks

| # | Location | Verified Defect | User Impact |
| --- | --- | --- | --- |
| **C1** | `src/native/albums/update/plan.rs:409–454` (`walk_needs_replan`) | Compares only declared YAML key order (`choices.iter().map(\|c\| &c.value)`) before vs. after. Because `choice.set { parent }` mutates in place without moving the YAML key, `before_choices == after_choices` returns `false`. | Reparenting a choice in the album's `walk_by` field **never replans record walk lines**, even though `src/native/albums/walk.rs:211, 1319` orders grouped walks by `ChoiceOutline` pre-order. |
| **C2** | `src/native/albums/update/ops.rs:2955–2977` (`build_tracks_consequence`) | Iterates all `FieldKind::Choices` fields without checking `entry.declaration.tracks` (`TrackSelection`). | Reparenting a choice on an album with `tracks: false` or selective `tracks: [other_field]` **falsely warns** that track pages will move and rewrite. |
| **C3** | `src/native/albums/update/ops.rs:3046–3059` (`tracks_for_field`) | Calls `ring_and_ancestors` for **every** choice `key` in `keys` unconditionally — outside the `if before_crumb != after_crumb \|\| before_path != after_path` check at line 3056. | On any nested field, **even a pure description edit** flags nearly every track page in the field in `rewrites`, causing false `"N pages rewritten"` noise in the preview strip. |
| **C4** | `src/native/albums/update/ops.rs:3029–3035` + `bob-plugins: 241we-plugin-choice-outline.js:298–327` | For `choice.add { parent }`, `before` is `[]` and `moves` is empty. `albumChoiceTracksPreviewText` joins `before` and `after` unconditionally with `→`. | Creating a new subtrack renders `"Section › → Section › Parent › New"`, looking like a broken root move rather than a clean new track creation. |

### 3.3 Eight Verified Gaps & Bugs in `bob-plugins`

| # | Location | Verified Defect / Gap | User Impact |
| --- | --- | --- | --- |
| **P1** | `241y-plugin-album-schema-card.js:413–452`, `242c-plugin-album-schema-edit.js:490–557` | Edit Choice (`Enter`), Add Choice (`c`), and Add Field (`a`) expose only Emoji, Label, and Description. No `+ sub` / `+ child` affordance exists on choice rows. | Subtracks are invisible in every primary authoring path and require a 2-commit create-then-reparent dance even though `choice.add { parent }` already exists. |
| **P2** | `241yh-plugin-album-schema-parent.js:123–171, 200–318`, `241yd-plugin-album-schema-card-paint.js:192–194` | Four stacked bugs inside the `p` Parent Picker stage: **(a)** typing in `parentFilter` invokes `paintSchemaCard("session")`, which skips stage repaint because `stageKey === this.schemaStagePaintKey` — **filter is completely dead**; **(b)** `schemaOnKeyDownParent` ignores `↑`/`↓`/`Ctrl+N`/`P` and nothing ever mutates `stageDraft.selectedParent`, so **`Enter` always re-picks the current parent and cancels as a no-op**, while digits are hijacked even during filter typing; **(c)** picking a candidate calls `schemaQueueOp`, closing the stage (`stage = null`) and dumping a bare op into browse mode requiring a second `Enter`, while `Save ⏎` never gets an active preview; **(d)** `albumChoiceParentCandidates` (`241we:225–253`) omits the depth-16 cap check (`candidate.depth + 1 + subtreeHeight(self) <= 16`) and CSS combines `width: 100%` (`styles.css:13881`) with `margin-left: calc(depth * 0.85em)` (`styles.css:10935`), causing horizontal overflow. | The sole existing subtrack UI is practically unusable from the keyboard and visually clips on nested items. Existing tests in `scripts/test-ledger-tools-choice-pickers.cjs` missed these because they only clicked a row and never typed into `parentFilter` or pressed `Enter`. |
| **P3** | `241u-plugin-album-header-model.js:261–264` | Checks `record_walk_groups_v1`, `album_choice_descriptions_v1`, and `album_field_descriptions_v1`, but **never checks `album_subtracks_v1`**. | Older `bob` binaries show parent controls that fail at apply time instead of degrading gracefully. |
| **P4** | `241xb-plugin-schema-arrange-dom.js:5–14, 408–411`, `241yb-plugin-album-schema-arrange.js:485–496`, `241ye-plugin-album-schema-place.js:8–23`, `styles.css:10928–10932` | `schemaArrangeScopesFromAlbumModel` seeds `choices:<field>` in raw YAML order rather than outline pre-order; moving a parent detaches it from its children while dirty and snaps back on save with `"bob saved a different order; showing bob's."`; `schemaDragScopeOrientation` hardcodes `"horizontal"` even though `.bob-album-schema-choice-cloud:has([data-depth])` switches to `flex-direction: column`; `schemaGhostDefaultFor` ignores parent/depth. | Reordering (`Alt+J`/`K`, `m`), drag-and-drop, and add-placement ghosts actively fight the visual tree on outlined fields. |
| **P5** | `242a-plugin-album-update-service.js:125–184`, `241m-plugin-album-data-service.js:351–359` | `bob albums update` intentionally does not write track files (`decisions:album-tracks-are-stored-projections`), and `apiAlbumUpdateApply` suppresses `albumScheduleSync` for `ownPath`. Contrast `298aa-plugin-property-editor-parent-stage.js:128, 471–531`, which explicitly triggers `apiAlbumSync` after `Lives under` parent moves. | Dry-run promises *"1 page moves · 3 pages rewritten"*, user hits Save, and **nothing moves on disk** until an unrelated manual sync runs. If `=` was opened from a Track Card, its file can later vanish underneath the open tab. |
| **P6** | `241yi-plugin-album-schema-descriptions.js:150–186` | `albumSchemaNearbyChoices` grabs adjacent items in flat array order across branch boundaries. | Editing a subtrack's description shows unrelated choices from another branch under `Nearby ·` instead of its parent and true siblings. |
| **P7** | `241x-plugin-album-schema-dom.js`, `styles.css:10921–10940` | Nested choices are bare stacked chips indented by `margin-left: calc(depth * 0.85em)` with no tree connectors, no parent/leaf hierarchy, no subtrack counts, no subtree totals, and no depth compression for narrow panes. | Deep or wide outlines look like misaligned pills rather than a structured taxonomy. |
| **P8** | `241yb`, `241yf`, `241yg`, `241ye`, `241yh`, `241yi` | Six stacked IIFE fragments monkey-patch `AlbumSchemaCardModal.prototype` and global paint functions (`albumSchemaStageBuildEl`, `albumSchemaCardPaintStatus`, etc.). | Directly caused the `241yh`/`241yd` repaint bug and makes every new stage interaction brittle to reason about. |

```mermaid
---
title: "How does the proposed subtrack flow fix today's split-brain path?"
accTitle: "Current versus proposed album subtrack editing flow"
accDescr: "Compares today's broken two-step parent picker and stale track files against the proposed unified schema stage with live track preview and automatic sync."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 16
    wrappingWidth: 230
---
flowchart LR
  subgraph TODAY["Today (241yh + 242a)"]
    direction TB
    T_OPEN["`**Open p picker**<br/>Hidden in footer only`"]
    T_PICK["`**Pick parent**<br/>Filter and arrows dead`"]
    T_EXIT["`**Closes to browse**<br/>Needs second Enter`"]
    T_STALE["`**Stale track files**<br/>Own-path sync skipped`"]
    T_OPEN -->|"click or digit"| T_PICK
    T_PICK -->|"queues bare op"| T_EXIT
    T_EXIT -->|"YAML only"| T_STALE
  end
  subgraph PROP["Proposed unified flow"]
    direction TB
    P_OPEN["`**Open choice stage**<br/>Edit, Add, Shift+C, or p`"]
    P_PICK["`**Pick parent inline**<br/>Live filter and arrows`"]
    P_PREV["`**Preview and save**<br/>Track impact, one Enter`"]
    P_SYNC["`**Auto track sync**<br/>Follows open Track Card`"]
    P_OPEN -->|"live draft"| P_PICK
    P_PICK -->|"dry-run"| P_PREV
    P_PREV -.->|"post-apply"| P_SYNC
  end
  TODAY ~~~ PROP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class T_OPEN focus
  class T_PICK,T_EXIT,T_STALE risk
  class P_OPEN,P_PICK,P_PREV,P_SYNC outcome
  class P_OPEN proposed
  class P_PICK proposed
  class P_PREV proposed
  class P_SYNC proposed
  style TODAY fill:none,stroke:#C0392B
  style PROP fill:none,stroke:#2E7D4F
```

*Figure 1: Comparing today's plugin flow (`241yh-plugin-album-schema-parent.js` and `242a-plugin-album-update-service.js`) against the proposed unified schema stage. Moving parent selection into the choice stage with live dry-run preview and post-apply track sync removes the dead keyboard/filter loop, the two-step browse-mode detour, and stale track projections on disk.*

---

## 4. Critique of the Plan & Justified Requirement Adjustments

### 4.1 Is This a Good Idea?

**Yes — strongly so.** Every alternative leaves Bryan with a worse workflow:
- Hand-editing `parent:` in album YAML breaks Bob's core promise that schema changes are validated and previewed before touching the vault, and it hides the track-file move blast radius (`decisions:album-subtracks-nest-by-choice-parent`).
- Keeping `p` as a patched-up sidecar still forces a two-commit workflow just to create a subtrack and still leaves outlines looking flat and breaking under reorder/drag.

However, **two real design traps** need deliberate guardrails:

1. **Trap 1 — Making reparenting feel as casual as drag-reordering tags.** Per `decisions:album-subtracks-nest-by-choice-parent`, changing a choice's `parent:` moves its track `.md` path (`<album>/tracks/<field>/<ancestors>/<choice>.md`) and **can break hand-written wikilinks** across the vault. Drag-and-drop reparenting or silent `Alt+L` indenting would turn an accidental twitch into broken vault links. Therefore:
   - **Subtrack creation** should be 1-step and effortless (zero existing links can break).
   - **Sibling reordering** (`Alt+J`/`K`, `m`, sibling drag) should stay fast and quiet (track paths do not change).
   - **Any parent change** (`p`, Edit Choice Parent, or `Alt+L`/`H` indent/outdent) must stay **loud and explicitly confirmed** with `bob`'s inline track-impact preview, and must call out subtree size (*"Brings 3 subtracks along"*) whenever moving a parent node.
2. **Trap 2 — Bloating flat choice fields with tree chrome.** Most fields on most albums (e.g., `status`, `rating`, `priority`) are flat 3–6 item lists. Adding indent columns, collapse triangles, or parent badges to flat fields would hurt scan density across the whole vault. **Progressive disclosure is non-negotiable:** flat fields stay compact wrapping pill clouds with zero extra clutter until they actually contain a nested choice.

### 4.2 Eight Justified Requirement Adjustments

| # | Original / Implicit Assumption | Adjusted Requirement | Justification |
| --- | --- | --- | --- |
| **A1** | "Specify subtracks in the property card editor" could mean `+` Property Editor or `=` Album Schema Card. | **Scope strictly to the Album Schema Card (`=`).** Keep `+` handing `record` off to `=` (`roles.rs:274`) and treat top-level `tracks:` (`true`/`false`/`[fields]`) as a separate follow-up. | Respects Bob's card-ownership architecture (`glossary:property-card`) and prevents split UX between `+` and `=`. |
| **A2** | Every choice-creation stage, including `Add field` (`a`), should allow picking parents. | **Defer inline parent assignment inside `Add field` (`field-add`).** Keep `Add field` focused on field name, list flag, description, and top-level choices; create subtracks right after via `Shift+C` or `Enter`. | Unsaved choices inside `field-add` have volatile derived keys that collide/change as you type, and each row already carries Emoji + Label + required Description (`decisions:album-choices-carry-descriptions`). |
| **A3** | Drag-and-drop / arrange should freely move choices anywhere in the tree. | **Separate quiet sibling reorder from loud structural reparent.** Sibling reorder (`Alt+J`/`K`, `m`, vertical drag) is strictly scoped within the current parent and moves a parent together with its descendants as one block. Changing parents always previews `tracks` impact before explicit save. | Prevents accidental path-changing drags that silently break hand-written wikilinks (`decisions:album-subtracks-nest-by-choice-parent`) and eliminates the `"bob saved a different order"` snap-back bug (`241yb:493`). |
| **A4** | Reparenting only calls `choice.set { parent }`. | **Keep YAML outline-contiguous atomically.** `choice.add { parent }` defaults `position` to the end of the parent's subtree; reparenting emits one atomic envelope `[choice.set { parent }, ...choice.move]` moving the choice and its descendants directly beneath the new parent. | Honors `bob-cli/docs/records.md:326` (*"Declare each child under its parent"*), keeps hand-read YAML clean, and preserves single-step Undo. |
| **A5** | Saving the schema card is enough; sync happens whenever the user runs it later. | **Auto-sync track projections after outline-changing apply (and Undo), and follow an open Track Card if moved.** Keep `bob albums sync` as the sole writer (`decisions:album-tracks-are-stored-projections`), invoking `apiAlbumSync({ automatic: true })` post-apply (matching `298aa`'s `Lives under` pattern). | Closes the jarring gap where dry-run promises moved track pages and then leaves stale files on disk. |
| **A6** | This is a pure `bob-plugins` UI feature. | **Include the four surgical `bob-cli` fixes (C1–C4)** in the same initiative (strictly additive, no `!` contract break). | Without C1–C4, reparenting breaks grouped walks (`walk_by`), `tracks: false` albums show false move warnings, description edits claim bogus track rewrites, and subtrack creates render garbled breadcrumbs. |
| **A7** | Invalid hand-edited `parent:` links must be repaired in raw YAML. | **Surface held outlines (`album_choice_parent_invalid`) as in-card repairable.** Show a calm inline notice on the affected choice and allow `Enter` / `p` to pick a valid parent or top level right inside `=`. | `album_choice_parent_invalid` is a `Warning`, not a hard error (`mod.rs:760`), so the schema card already opens on held albums — repairing in-card is safer and faster than editing raw YAML. |
| **A8** | Extend `241yh-plugin-album-schema-parent.js` in place. | **Retire the 6-layer IIFE monkey-patch pattern for parent editing.** Wire explicit stage/paint hooks in `241y`, `241yc`, `241yd`, `242c` backed by one shared Parent Picker module (≤ 1000 lines per fragment per `bob-plugins/AGENTS.md`). | Monkey-patching `AlbumSchemaCardModal.prototype` across six fragments directly produced the `241yh`/`241yd` dead-filter and dead-Enter bugs. |

```mermaid
---
title: "Which subtrack edits stay quiet and which preview track impact?"
accTitle: "Subtrack gesture routing and confirmation boundary"
accDescr: "Decision tree routing choice edits between refusal on list fields, quiet sibling reorder, and loud previewed structural operations."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 16
    wrappingWidth: 260
---
flowchart TD
  Q_LIST{{"`**Is field a list?**`"}}
  Q_PARENT{{"`**Does parent change?**`"}}
  Q_KIDS{{"`**Has subtracks?**`"}}
  NO_NEST["`**No nesting**<br/>Flat chips; parent hidden`"]
  QUIET["`**Quiet sibling reorder**<br/>Alt+J/K, m, or drag`"]
  CREATE["`**Create or reparent**<br/>Preview new path and moves`"]
  SUBTREE["`**Subtree reparent**<br/>Warn child count + moves`"]
  Q_LIST -->|Yes| NO_NEST
  Q_LIST -->|No| Q_PARENT
  Q_PARENT -->|No| QUIET
  Q_PARENT -->|Yes| Q_KIDS
  Q_KIDS -->|No| CREATE
  Q_KIDS -->|Yes| SUBTREE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class Q_LIST,Q_PARENT,Q_KIDS decision
  class NO_NEST,QUIET outcome
  class CREATE,SUBTREE risk
  class QUIET proposed
  class CREATE proposed
  class SUBTREE proposed
```

*Figure 2: Routing rule separating safe, quiet edits from path-changing structural edits. List fields never expose nesting; sibling reorders stay quiet inside their parent scope; every parent change previews `bob`'s track moves and highlights carried descendants before saving.*

---

## 5. Design Options Evaluated

| Option | Summary | Intuitive | Reliable | Beautiful | Verdict |
| --- | --- | --- | --- | --- | --- |
| **A. Patch `p` Picker Only** | Fix filter repaint, arrow keys, `Save ⏎`, and depth cap in `241yh`. | Poor — still hidden from Edit/Add Choice; still 2 commits to create a subtrack. | Partial — arrange, drag, `walk_needs_replan`, `TrackSelection`, and post-apply sync stay broken. | Poor — flat misaligned chips remain. | **Reject** (band-aid) |
| **B. Unified Inline Stage + Outline-Native Tree in `=`** | Progressive hairline tree for nested fields; shared inline Parent Picker inside Edit Choice, Add Choice, `Shift+C` Subtrack, and `p`; sibling-scoped arrange; auto-sync + `bob-cli` fixes. | **Excellent** — 1-step subtrack creation, zero hidden modes, obvious parent control everywhere you expect it. | **Excellent** — single preview/save path, depth/cycle pre-filtering, atomic YAML order, truthful previews, auto-sync. | **Excellent** — compact chip clouds when flat, editorial hairline tree when nested. | **Recommended** |
| **C. Dedicated "Outline Mode" / Full-Screen Tree Drawer** | Separate tab or modal dedicated to tree surgery, drag-reparenting, and bulk nesting. | Mixed — splits choice editing into two modes; heavy ceremony for common 1–2 level outlines. | Good, but duplicates rename/description/delete flows and increases state surface. | Good for 50+ node trees, overbuilt for typical 6–20 choice album fields. | **Reject for v1** (branch folding inside Option B handles large trees cleanly) |
| **D. Add Subtracks to `+` Property Editor** | Expose choice `parent:` controls inside `PropertyEditorModal`. | Confusing — violates the `record` ownership handoff to `=` and splits schema editing across two cards. | Poor — duplicates `AlbumUpdateSession` locking and preview plumbing. | Poor — cramped inside generic key-value rows. | **Reject** |

---

## 6. Detailed Design of the Recommended Solution (Option B)

### 6.1 Visual & Aesthetic Craft ("Beautiful")

The guiding aesthetic is **editorial restraint**: zero extra clutter on flat fields, and quiet architectural clarity the instant a field nests.

1. **Progressive Disclosure (Flat Cloud → Hairline Outline Tree):**
   - **Flat field** (zero choices have `parent:`): renders identically to today's compact wrapping pill cloud. Discovery comes gently from the subtle inline `+ sub` action on a focused/hovered choice (single-value fields only) and the `Parent` row inside Edit/Add Choice.
   - **Nested field** (at least one choice has `parent:`): smoothly transitions to a vertical outline list with **1px hairline guide rails** (`var(--background-modifier-border)`), gentle vertical rhythm, and clear typographic hierarchy:
     - **Branch parents** carry slightly firmer weight (`font-weight: 560`) and a muted subtrack count pill (`↳ 2`) right beside the record count so you can distinguish containers from leaves at a glance.
     - **Active-branch illumination:** focusing or hovering any choice subtly tints its ancestor guide rail with `var(--interactive-accent)` (at ~35% opacity) and shows a crisp ancestor breadcrumb micro-header on deep rows — your eye immediately traces the lineage without loud borders.
     - **Direct vs. subtree counts:** branch rows show direct + rolled-up context quietly in tabular numerals (e.g., `4 · 12 total` or `12`, matching existing track-card conventions without visual noise).
     - **Quiet inline `+ sub` affordance:** appears on focus/hover at the trailing edge of single-value choice rows (always muted until hovered/focused), inviting one-click subtrack creation right where the user is looking.
2. **Narrow-Pane & Deep-Tree Resilience (375px safe):**
   - Eliminate the `width: 100%` + `margin-left` horizontal overflow bug (`styles.css:10935, 13881`) by using `box-sizing: border-box` and left padding/grid rail columns inside a full-width row container.
   - Cap visual rail indentation at **5 visual steps** (`min(depth, 5) * 18px` on desktop, `min(depth, 4) * 14px` below `480px`). For depths 6–16, render a tiny muted ancestor pill (`··· depth 6`) before the label so deep rows never collapse into unreadable 2-character slivers.
   - Optional branch fold chevrons (`▸` / `▾`) appear only when a nested field exceeds ~12 choices or depth ≥ 2, keeping small outlines serene.
3. **Theme & Accessibility Fidelity:**
   - Every surface uses native Obsidian tokens (`--background-primary`, `--background-secondary`, `--background-modifier-border`, `--background-modifier-hover`, `--interactive-accent`, `--text-normal`, `--text-muted`, `--text-faint`, `--text-warning`), guaranteeing first-class light and dark legibility.
   - Respect `prefers-reduced-motion: reduce` (disable rail-tint / expand transitions).
   - Expose tree depth cleanly to assistive technology (`aria-level`, `aria-describedby` pointing to the ancestor path, clear `:focus-visible` ring).

#### Visual Mockup — Nested Field & Unified Inline Stage

```text
┌────────────────────────────────────────────────────────────────────────────┐
│  Album Schema · Reading Notes                                  [Undo ⌘Z]   │
├────────────────────────────────────────────────────────────────────────────┤
│  SECTION  (single choice · walk_by)                      [+ choice] [···]  │
│                                                                            │
│  ┌─ 📚 Non-Fiction                                 ↳ 2 · 18    [+ sub] ──┐ │
│  │  │  🧠 Cognitive Science                              7     [+ sub]   │ │
│  │  │  🏛️ History                                  ↳ 1 · 8     [+ sub]   │ │
│  │  │  │  ⚔️ Ancient Rome  ◀ focused                     3     [+ sub]   │ │
│  │  └────────────────────────────────────────────────────────────────────┘ │
│  │  📖 Fiction                                           5     [+ sub]     │
│                                                                            │
│  ┌─ Edit Choice · ⚔️ Ancient Rome ───────────────────────────────────────┐ │
│  │  Label        [ ⚔️ ] [ Ancient Rome                                 ] │ │
│  │                                                                       │ │
│  │  Parent       [ 🏛️ History  (Non-Fiction › History)              ▾ ] │ │
│  │               ┌─────────────────────────────────────────────────────┐ │ │
│  │               │ Filter parents…  (↑↓ move · Enter pick · Esc close) │ │ │
│  │               │   ○ None (top level)                                │ │ │
│  │               │   1  📚 Non-Fiction                                 │ │ │
│  │               │   2  │  🧠 Cognitive Science                        │ │ │
│  │               │ ● 3  │  🏛️ History  (current)                       │ │ │
│  │               │   4  📖 Fiction                                     │ │ │
│  │               └─────────────────────────────────────────────────────┘ │ │
│  │                                                                       │ │
│  │  Description  [ Republic through late Empire monographs and primary ] │ │
│  │  Nearby · Parent: History — Human societies across eras.              │ │
│  │           Siblings: (none yet under History)                          │ │
│  │                                                                       │ │
│  │  ⚡ Track impact (live preview from bob):                             │ │
│  │     Moves 1 track page · Rewrites 3 neighbour/ancestor pages          │ │
│  │     reading/tracks/section/non-fiction/history/ancient-rome.md        │ │
│  │       → reading/tracks/section/non-fiction/ancient-rome.md            │ │
│  │                                                                       │ │
│  │                                          [ Cancel esc ]  [ Save ⏎ ]   │ │
│  └───────────────────────────────────────────────────────────────────────┘ │
│  Enter edit · c sibling · Shift+C subtrack · p parent · Alt+J/K reorder    │
└────────────────────────────────────────────────────────────────────────────┘
```

### 6.2 Intuitive Interaction & Keyboard Grammar ("Intuitive")

Every action works symmetrically via mouse and keyboard, preserves Bob's existing card conventions (`decisions:q-and-ctrl-bracket-mirror-esc`), and removes the current browse-mode detour:

| Gesture / Control | Context | Behavior | Confirmation Tier |
| --- | --- | --- | --- |
| `Enter` / click chip | Choice row | Opens **Edit Choice** with Emoji+Label, inline **Parent** combobox, and Description. | Quiet for label/desc; **Loud preview** if Parent changes |
| `Shift+C` / `+ sub` button | Single-value choice row | Opens **Add Choice** pre-bound with `Parent = <focused choice>` and focus straight in Label (**1-step subtrack creation**). | Live preview showing exact new track path; 1 `Enter` saves |
| `c` / `+ choice` button | Focused choice row (or field header) | On a choice: opens **Add Choice** pre-bound to the focused choice's **parent** (creates a sibling, like a standard outliner), with Parent chip one `Tab` away. On a field header: `Parent = None (top level)`. | Live preview; 1 `Enter` saves |
| `p` | Single-value choice row | Fast shortcut that opens **Edit Choice** with focus straight on the inline **Parent** combobox (dropdown already open). Same preview, same `Save ⏎` — zero split-brain stage. | **Loud preview** (`tracks` moves + carried child count) |
| `Alt+J` / `Alt+K` / `m` / vertical drag | Choice row | **Sibling reorder** strictly within the choice's current parent scope. Moving a parent carries its entire descendant subtree visually as one contiguous block. | **Quiet** (track paths do not change) |
| `Alt+L` / `Alt+H` | Single-value choice row | **Indent** (nest under previous sibling) / **Outdent** (promote to grandparent). Never writes silently — opens the live reparent preview bar ready for a single `Enter` to confirm or `Esc` to cancel. | **Loud preview** (path moves + child count) |
| `d` / `Backspace` | Parent choice with subtracks | Explains clearly (*"Has 2 subtracks — move or remove them first"*) and offers a one-key/click jump to the first child instead of an opaque error. | Refusal with recovery action |
| `Esc` / `q` / `Ctrl+[` | Anywhere in card | Clean retreat ladder: close open Parent dropdown → cancel inline stage → exit arrange/reparent preview → close Album Schema Card (`q` never fires while typing in text inputs). | Standard Bob retreat ladder |

**Two subtle ergonomics wins:**
- **Smart `Nearby ·` context (`241yi:150–186`):** When editing or creating a subtrack's description, show its **Parent** description first (explicitly tagged `Parent:`) followed by up to 3 **siblings under the same parent** (not pre-order neighbours from an unrelated branch). This keeps descriptions mutually distinct at the exact taxonomic level where the user is classifying.
- **In-card repair for held outlines (`album_choice_parent_invalid`):** If `bob` reports a warning on a choice's `parent:` (e.g., after a manual YAML edit introduced a typo or cycle), display a calm amber badge on that choice (*"Invalid parent `foo` — outline held"*) and open the inline Parent Picker with `None (top level)` and all valid parents ready so one `Enter` repairs the album cleanly.

### 6.3 Reliability & End-to-End Architecture ("Reliable")

1. **Capability Gating (`241u-plugin-album-header-model.js`):**
   - Expose `supportsSubtracks = capabilities.includes("album_subtracks_v1")`.
   - When `false`, hide `Parent` controls, `+ sub`, `Shift+C`, `p`, and `Alt+L`/`H` cleanly so mixed CLI/plugin versions never fail unexpectedly.
2. **One Shared Inline Parent Picker Widget (Retiring `241yh` Monkey-Patching):**
   - Replace `241yh-plugin-album-schema-parent.js`'s 11 monkey-patched functions with explicit lifecycle hooks in `241y`, `241yc`, `241yd`, `242c` plus a dedicated, self-contained widget module (staying well under `bob-plugins`'s 1000-line per-fragment limit).
   - **Pre-filtering (`241we-plugin-choice-outline.js`):** Upgrade `albumChoiceParentCandidates` to reject:
     - `list: true` fields (returns `[]`),
     - self and all descendants (cycle prevention), and
     - any candidate where `candidate.depth + 1 + subtreeHeight(self) > 16` (`MAX_OUTLINE_DEPTH`), with a muted footnote when deep candidates are hidden so the cap feels predictable rather than mysterious.
   - **Keyboard & Filter Correctness:**
     - Typing in the filter input updates a dedicated widget state and re-renders **only** the candidate list region (never gated on `schemaStagePaintKey`, and preserving input focus/caret).
     - Matching searches both choice label and full ancestor breadcrumb (`"Non-Fiction › History"`).
     - `↑`/`↓` and `Ctrl+N`/`Ctrl+P` move the highlighted candidate smoothly and trigger a debounced (~120ms) `bob albums update --dry-run` preview of that candidate right inside the stage.
     - Digit hotkeys (`1`–`9`) fire **only** when the filter input is empty, so filtering for `"2026"` or `"v2"` works normally.
     - `Enter` inside the open dropdown selects the highlighted candidate (updating the draft parent and closing the dropdown, with live track-impact preview visible); `Enter` in the stage (or clicking `Save ⏎`) commits the single atomic transaction directly — **one confirmation, zero browse-mode detour**.
3. **Atomic, Outline-Contiguous YAML Mutations:**
   - **Create subtrack (`choice.add`):** Compute `position` immediately after the parent's last descendant in declared order so the new child lands cleanly inside its parent's block in YAML (`docs/records.md:326`).
   - **Reparent (`choice.set` + `choice.move`):** Emit one atomic envelope containing:
     1. `{ op: "choice.set", field, value, set: { parent: newParent } }`, followed by
     2. `{ op: "choice.move", ... }` ops placing the moved choice and its descendants (in their preserved relative order) at the end of `newParent`'s subtree.
     Because `bob-cli` executes the full `ops` array atomically and synthesizes `inverse_ops`, Undo restores both the previous `parent:` *and* the exact previous YAML order in one step.
4. **Post-Apply Track Projection Sync & Open Track Card Following:**
   - Preserve `decisions:album-tracks-are-stored-projections`: `bob albums update` stays YAML-only and `bob albums sync` remains the sole track-file writer.
   - In `242a-plugin-album-update-service.js` (or the modal's post-apply handler): whenever an apply or Undo succeeds with `wrote === true` and `report.tracks` is non-empty (or the applied ops touched `parent` / added/removed a choice on a tracked field), invoke `await this.apiAlbumSync({ automatic: true })` right after `albumRevalidateAfterSync()` — reusing the exact precedent established in `298aa-plugin-property-editor-parent-stage.js:128, 471–531` for `Lives under`.
   - If `AlbumSchemaCardModal` was opened from a Track Card whose file path matches `move.from` in `report.tracks[].moves`, navigate that leaf to `move.to` once sync finishes so the user lands smoothly on the moved Track Card instead of a stale/deleted path.
   - If sync fails (e.g., lock busy or disk error), keep the schema save intact and show a non-destructive retry notice (`apiAlbumSync` retry button) so the user always knows whether tracks on disk are caught up.
5. **Four Surgical, Strictly Additive `bob-cli` Fixes (No `!` Contract Break):**
   - **Fix C1 (`src/native/albums/update/plan.rs:409–454`):** In `walk_needs_replan`, compare effective outline pre-order (`ChoiceOutline::build(...).map(|o| o.preorder_keys())`, falling back to declared keys for list/invalid fields) so reparenting inside `walk_by` replans record walk lines.
   - **Fix C2 (`src/native/albums/update/ops.rs:2955–2977`):** Pass `&entry.declaration.tracks` (`TrackSelection`) into `build_tracks_consequence` and skip fields for which tracks are disabled.
   - **Fix C3 (`src/native/albums/update/ops.rs:3046–3059`):** Only insert `ring_and_ancestors` into `rewrite_keys` for keys whose breadcrumb, path, parent, or sibling-ring order actually changed — eliminating bogus `"N pages rewritten"` noise on description or label-only edits.
   - **Fix C4 (`src/native/albums/update/protocol.rs`, `ops.rs` + `241we`):** Add an optional additive `creates: Vec<TrackCreate>` (`#[serde(default, skip_serializing_if = "Vec::is_empty")]`) on `TracksConsequence` (while keeping existing fields untouched so older clients never break), and update `albumChoiceTracksPreviewText` to format creations cleanly as `"Creates 1 track page: <path>"` (falling back gracefully when `before.is_empty()`).

---

## 7. Phased Implementation & Verification Plan

| Phase | Repo | Scope & Primary Files | Verification Gate |
| --- | --- | --- | --- |
| **1. Backend Precision** | `bob-cli` | `src/native/albums/update/plan.rs` (`walk_needs_replan`), `ops.rs` (`build_tracks_consequence`, `tracks_for_field`), `protocol.rs` (additive `creates`). | `cargo test` covering: reparenting inside `walk_by` triggers walk replan; `tracks: false` / selective `tracks: [...]` yields empty `tracks` consequence; pure description edit on nested field yields 0 rewrites; `choice.add { parent }` emits clean `creates`. |
| **2. Unified Stage & Shared Picker** | `bob-plugins` | `241u` (`album_subtracks_v1` gate), `241we` (depth-cap pre-filter + create formatting), `241yh` (rewrite as shared inline Parent Picker widget, remove monkey-patches), `241y`, `241yc`, `241yd`, `242c` (wire Parent into Edit Choice, Add Choice, `Shift+C`, `p`, atomic `[choice.set, ...choice.move]`, held-outline repair), `241yi` (parent+sibling `Nearby ·`). | Expand `scripts/test-ledger-tools-choice-pickers.cjs` to exercise live typing in `parentFilter`, `↑`/`↓` + `Enter`, digit-vs-filter arbitration, depth-16 exclusion, 1-step `Shift+C` subtrack create, atomic reparent + Undo, and held-outline repair. |
| **3. Outline-Native Craft & Sibling Arrange** | `bob-plugins` | `241x`, `241xb`, `241yb`, `241ye`, `styles.css`: hairline outline rails, parent/leaf weight, `↳ N` badges, active-branch rail accent, 375px depth compression, CSS overflow fix, sibling-scoped pre-order arrange & vertical subtree drag, previewed `Alt+L`/`H` indent/outdent. | Unit tests on `schemaArrangeScopesFromAlbumModel` (pre-order + subtree carry + sibling bounds) and `schemaDragScopeOrientation` (`vertical` when nested); desktop + 375px light/dark visual screenshot check in real Obsidian. |
| **4. Post-Apply Track Sync & E2E** | `bob-plugins` | `242a-plugin-album-update-service.js` + `241y`: automatic `apiAlbumSync({ automatic: true })` after outline-changing apply/Undo + open Track Card leaf navigation on move; update `bob-plugins/docs/albums.md`. | Real-Obsidian CDP E2E test: create subtrack with `Shift+C`, verify YAML & track file created; reparent with `p` from an open Track Card, verify dry-run preview matches disk move, track leaf follows to new path, and `Undo` restores both YAML and track file. |

---

## 8. Open Decisions for Bryan

Before writing the implementation plan (`/sase_plan`), four crisp choices settle the exact UX:

1. **Default `Parent` when pressing `c` (Add Choice) on a focused choice:**
   - **Recommended:** **Sibling default** (`parent = focused.parent`, matching standard outliners, with `Shift+C` for child and `c` on the field header for top-level).
   - *Alternative:* `c` always creates a top-level choice and `Shift+C` creates a child.
2. **Automatic track sync after saving an outline change:**
   - **Recommended:** **Auto-run `apiAlbumSync({ automatic: true })`** right after apply and Undo (matching `Lives under` in `298aa`), and follow an open Track Card leaf to its new path.
   - *Alternative:* Show a manual `"Sync tracks now"` action banner after saving.
3. **`Alt+L` / `Alt+H` indent/outdent shortcuts in v1:**
   - **Recommended:** **Include in v1**, strictly routed through the live track-impact preview + explicit `Enter` confirmation (never silent).
   - *Alternative:* Defer `Alt+L`/`H` to v2 and ship v1 with `Enter`, `Shift+C`, and `p`.
4. **Top-level `tracks:` (`true`/`false`/`[fields]`) editing:**
   - **Recommended:** Keep out of scope for this change so subtrack authoring ships cleanly and fast, and track field-level `tracks:` toggles in the Album Schema Card as a small independent follow-up if desired.
