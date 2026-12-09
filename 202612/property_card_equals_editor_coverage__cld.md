# Should every type-specific field be editable from its Property Card's `=` editor?

*Research for the `bob#^property-card` task, researcher cld, 2026-12-09.*

> **Task (verbatim):** "Every field (or sub-field) specific to a bob [[type]] that has a
> property card should support editing that field from that property card's editor
> (triggered w/ the `=` keymap)!"
> Subtasks: (1) add `numbered` support to the album card; (2) add a decisions memory
> strand recording the rule; (3) get rid of the "Minimum" / "Maximum" field properties
> unless they are truly useful.

## TL;DR

- **Yes, do it, but narrow the wording.** Most species already meet the rule. Area,
  Project, Ref, Day/Period, Bank, Record (schema values), and Track `=` editors cover
  every key a person writes. The gaps sit almost entirely in **album** top-level keys and
  field attributes, plus the record `title` and the shallow `=` on Notebook and Prose.
- **The drift is real and repeats.** Of the seven album keys added to bob since
  2026-11-11, five shipped "edit it in YAML". Only one (`walk_by`) got an editor later,
  nine days on. The one that shipped *with* its editor (field descriptions) is the one
  whose plan required it. A rule with a check fixes the cause; patching keys one by one
  does not.
- **Subtask 1 (`numbered`) is plugin-only and small.** bob already reports
  `fields[].numbered`, accepts `field.set {numbered}`, advertises
  `album_track_numbers_v1`, and previews track-page rewrites. The Schema Card toggle was
  deliberately deferred (`plan:202612/track_section_numbering.md`, A6).
- **Subtask 3: keep min/max, but show them only on number fields.** They are in real use
  (`movies.year` 1888–2100, `subscriptions.amount` ≥ 0). bob *refuses* them on any
  non-number field (`schema.rs:1442`), yet the field editor shows them on every kind,
  including the Choices field in your screenshot. The same stage also offers "Use a
  default" on `status`, which bob also refuses (`schema.rs:1480`). Fix both with kind
  gating, and merge each "Use X / X / Unset X" trio into one input where blank means unset.
- **Subtask 2: write the decision, and back it with a test.** A memory record works at
  planning time. A small bob-cli coverage test catches the moment someone adds a key to
  `FIELD_KEYS` without classifying it.

## 1. What I looked at

- **bob-plugins** (linked repo):
  - the `=` dispatcher (`248m-plugin-schema-double-equals.js`) and species hand-offs
    (`298m-plugin-property-editor-entrypoints.js:44-51`)
  - the album Schema Card (`241y*`, `242c-plugin-album-schema-edit.js`)
  - settings-mode Property Editor rows (`298w`–`298z`, `298aa`)
  - the Notebook, Prose, Root, and Ref card hosts (`249i`, `249n`, `249zc`, `249s`)
  - `docs/albums.md`
- **bob-cli:**
  - `docs/records.md` and `docs/props.md`
  - `src/native/records/schema.rs` (key lists and validation)
  - `src/native/albums/update/ops.rs` (the `field.set` attribute set)
  - `src/native/props/roles.rs` (ownership roles)
- **Vault:** a frontmatter-key census across every typed note (script output summarised in
  §3), the eight album notes, and the screenshot `img/20261209_072028.png`.
- **Memory:** glossary strands for every Property Card species, Cabinet, Album
  Track/Subtrack, and Record Note. Decisions roster plus
  `decisions:album-fields-carry-descriptions` and
  `decisions:album-editor-reorders-stay-among-siblings-structure-changes-are-explicit`.
- **History:**
  - beads `bob-cli-va` (numbered track sections), `bob-cli-v5`, and `bob-cli-ur`
  - `plan:202612/track_section_numbering.md`
  - git history of `docs/records.md` and the Schema Card fragments

## 2. Today's `=` landscape: three families

| Family | Species | What `=` opens | How coverage is decided |
| --- | --- | --- | --- |
| **Bespoke card editor** | Album, Track, Record, Day/Week/Quarter/Year, Bank | Album Schema Card (Track opens it at its choice), Record Card editor, Intentions editor, Bank Setup | Hand-built per key; every new key needs UI work |
| **Contract-driven settings** | Area, Project, Ref | Property Editor in settings mode, rows from `bob props show` `contract.settings[]` | bob describes the rows, but the plugin's list is closed. `PROPERTY_EDITOR_SETTING_ORDER` must match bob's exactly (`298w:78-87`), so a setting added only in bob fails the shape check |
| **Focus-a-row shim** | Notebook (`summary`), Prose (`title`), Root (`summary`) | The generic Property Editor with one row focused | Raw value edit only: no domain validation, preview, or catalog sync |

Sources: `248m` registers the built-in kinds `bank`, `album`, `record`, and `track`.
Extension kinds come from `298z` (area/project), `297d` (intentions), `249s` (ref),
`249i:195-205` (notebook → `summary`), `249n:106-113` (prose → `title`), and
`249zc:234,279` (root → `summary`).

## 3. Coverage matrix: authored type-specific keys vs the `=` editor

Vault census of top-level frontmatter keys by note species. Counts are notes carrying the
key. I classified roles with `bob props` (`docs/props.md` "Ownership roles",
`roles.rs:150-262`).

| Species (notes) | Authored type-specific keys (vault use) | Edited from `=` today | Gaps |
| --- | --- | --- | --- |
| **Area** (18) | summary 18, parent 18, color 7, task_type 6, ready_cap 5, offclock 2, offclock_types 2, project_name_aliases 1, task_refresh | All, through the settings contract | none |
| **Project** (107) | parent, color 1, task_type/theme 2, root 1, ready_cap, task_refresh, project_name_aliases 1, `^prj` line | All, through the settings contract and virtual `prj` rows | none (`status`/`scheduled` are derived) |
| **Ref** (1503) | title 1431, summary, author 36, published 31, source_url/url, aliases | All, through `props_ref_contract_v1`; reading, residence, and file name route to the reading task, `bob ref reparent`, and `bob ref rename` | none (`audio`, `narrator`, `duration_minutes`, `highlights_*`, and `source_*` are importer-owned) |
| **Day/Period** (1309 days) | intentions 25, summary 45, reflection 23 | All, through the Intentions editor and `bob periods update` | none (`parent` is derived; `zorg_*` is provenance) |
| **Bank hub** (1) | `bank` mapping | Bank Setup | none |
| **Root** (1) | summary, aliases | `summary` focused in the generic editor | none worth fixing |
| **Track** (71) | none (every key is a projection) | `=` opens the Schema Card at the track's choice: label, emoji, description, parent | **`numbered` is not reachable**, though the track page is where numbering shows |
| **Record** (310) | schema field values; **title 310** | Schema values, through the Record Card editor | **`title`** has no `bob records update` op and no Record Card row. It is only editable raw through `+`, which skips walk-line and index replanning |
| **Album** (8) | `record.{label, plural, dated_notes}`; field attrs `{label, required, suggest, default, min, max, description, numbered}`; choices `{label, emoji, description, parent}`; top-level walk_by 3, index_group_by 2, index_by 3, index_facets 5, tracks 3, summary 8, emoji 8 | Label/plural/dated_notes; label/required (`!`)/suggest (`s`)/default/min/max/description; all choice attrs; walk_by (`w`); order and structure | **`numbered`**, **`index_group_by`**, **`tracks`**, **`summary`**, **`emoji`**, `index_by`, `index_facets`. Also: min/max offered on non-number kinds and default offered on `status`, both of which bob refuses |
| **Notebook** (39) | summary 39, parent 39 | `summary` focused (raw) | **`parent`** is raw text: no area/project/notebook kind check and no `## Notebooks` catalog sync |
| **Prose** (3) | title, summary 3, section_numbers, parent 3 | `title` focused (raw); `§` chip toggles `section_numbers` | No typed editor. `bob props` classifies prose as plain `note`, so its summary rule (one line, ≤140 chars) and parent rule are not enforced on edit |

**Exempt by nature** (these are not gaps; they should be shown and explained, never edited):

- **Migrations:** album `record.noun`, field `key`/`values` kind/`list`, choice keys.
- **Identity:** album `title` and `parent`, record `parent`, reference `id` and `ref_type`.
- **Derived and importer-owned:** every key on track pages, project `status`, ref
  `highlights_*`, and the like.
- **Generic:** `created`, `aliases`, `tags`, and `template`. These belong to `+`.

## 4. Drift: how type-specific keys have shipped

Dates are each key's first appearance in bob-cli `docs/records.md` and the bob-plugins
commit that let the Schema Card edit it.

| Album key | Shipped in bob | Editable from `=` | Lag |
| --- | --- | --- | --- |
| `index_by`, `index_facets` | 2026-11-11 (`ba9867a5`) | never | 28+ days |
| `walk_by` | 2026-11-21 (`020ad4e6`) | 2026-11-30 (`bee22015`, `w`) | 9 days |
| `index_group_by` | 2026-11-22 (`a21fd556`) | never. The docs say "There is no `index_group_by` update op: edit the key in YAML" | 17+ days |
| `tracks` | 2026-12-04 (`f418a5b9`) | never | 5+ days |
| `numbered` | 2026-12-06 (`e49923cd`) | never: "A Schema Card toggle for `numbered`" is listed under *Follow-ups (out of scope)*, decision A6 | 3+ days |
| field `description` | 2026-12-05/06 | 2026-12-06 (`e71130c0`), **same epic**, because the plan required it | 0 |

The pattern is clear. When the plan required editor coverage, it shipped. When the plan
did not, the key stayed YAML-only, and the gap is visible only to the person who later
reaches for `=`. Hand-editing YAML is not harmless here:

- It skips bob's preview, inverse ops, and track/walk replanning.
- For `numbered`, the docs warn that an older bob "rejects the unknown key and holds the
  album".
- Agents doing the same work have to hand-edit YAML too, because there is no typed op.

## 5. The three subtasks

### 5.1 `numbered` in the album Schema Card

**bob is ready, so this is plugin-only work:**

- `bob albums list -f json` already reports `fields[].numbered`. I verified this on
  `sase_blog_zettel`: both `status` and `section` report `numbered: true`.
- `field.set` accepts `numbered` (`ops.rs:1028-1046, 1173-1175`), with exact inverse ops
  (`ops.rs:1268-1273`).
- The capability is `album_track_numbers_v1`.
- The dry run already lists every track page whose numbering changes (`docs/records.md`
  "every page of a tracked nested field when its `numbered` flag" changes).
- The Schema Card model already reads the flag (`241u:181`) and paints a read-only
  `numbered` bit (`241w:65`).

**Recommended shape:**

- **Key:** `#` on a selected Choices field toggles numbering. `#` is unbound in the Schema
  Card keymap today; check against the `241y*` handlers. **Adjustment:** `#` on a
  selected *choice* toggles its owning field. `=` from a Track Card lands on a choice, and
  the numbered track page is exactly where the user just was. `!`, `s`, and `w` stay
  field-only.
- **Write:** off → on sends `field.set {numbered: true}`. On → off sends
  `field.set unset: ["numbered"]`, which returns the key to absent. An authored
  `numbered: false` reads as off.
- **Gate:** `numberedEditable = capabilities.includes("album_track_numbers_v1")`, mirroring
  `walkEditable` (`241u:263`). On a non-Choices field the key refuses with the same
  `schemaFieldJumpMiss` hint style `w` uses.
- **Surfaces:**
  - the `numbered` pill becomes the toggle's visible button equivalent
  - the Edit-field stage gains a "Number track sections" checkbox on Choices fields only
  - the hint strip and `⋯` list gain the action
  - the preview shows bob's track-page list before Enter
- **Where:** a new fragment modeled on the 72-line `241yg-plugin-album-schema-walk-by.js`,
  which wraps `schemaAction`/`schemaOnKeyDown`. `241y-plugin-album-schema-card.js` is at
  977 of the 1,000-line fragment limit, so it cannot absorb this inline.
- **Known interaction:** a hand-edited track page (the `status/anchor.md` "edited by hand"
  banner in your screenshot) will be held, not renumbered. That is `^fix-missing-track-sect-nums`,
  a separate bug, but the preview should name held pages so the toggle does not look
  broken.

### 5.2 Minimum / Maximum: keep them, but kind-gate and simplify

- **They are useful.** `movies.md` bounds `year` to 1888–2100. `subscriptions.md` bounds
  `amount` (label "Charged") to ≥ 0, which matters because a negative charge on a bank
  subscription record would be a data error. Removing the controls would also strand
  bob's `field.set` min/max inverse ops with no UI.
- **The bug is that they appear everywhere.** bob documents and enforces min/max as
  "Inclusive numeric bounds for `number` fields" ("min and max are only valid for number
  fields", `schema.rs:1439-1449`). The field stage still renders
  `Use minimum / Minimum / Unset minimum / Use maximum / Maximum / Unset maximum` for
  every kind (`242c:429-435`). Your screenshot is the Choices field `Status`.
- **The same stage has a second invalid control.** It always offers
  `Use a default / Default value / Unset default` (`242c:422-428`). For a field keyed
  `status`, bob refuses with "status fields cannot have a default" (`schema.rs:1479-1484`).

**Recommendation:**

1. Show a **Range** row (Min and Max inputs, blank means unbounded) only when
   `field.kind === "number"`.
2. Hide Default on `status`. Render Default as a choice select on Choices fields and a
   typed input elsewhere. Blank means no default.
3. Replace each checkbox-plus-value-plus-unset trio with a single input whose blank value
   means unset. The stage computes `set` or `unset` from the diff.

For the Status field in the screenshot, the stage drops from 11 controls to 3: Label,
Number track sections, and Description.

### 5.3 The decision record

Write it, but understand what it buys. `decisions:decision-rules-are-read-at-planning-time`
means planners read the roster and cite governing records. That is exactly where A6-style
deferrals happen, so the record would have flagged `numbered`, `tracks`, and
`index_group_by` at planning time. It will not catch an unplanned direct change, so pair
it with the mechanical check in §8, Phase 4. A draft is in §9. Writing it must go through
`/sase_memory_write`. New decision records have been approved per plan (the numbering
plan asked `memory_decision_record = yes/no`), so this needs your explicit yes.

## 6. Critique of the plan as written

**What's right:**

- `=` is documented as *the* species editor: "Card" means the panel and "card editor"
  means what `=` opens. A key it cannot edit breaks that promise and pushes you into YAML.
- The evidence in §4 shows this is a systemic gap, not a one-off.
- Typed ops are bob's real asset. Requiring them makes the CLI, agents, and Mac
  surfaces safer, not only Obsidian.

**What I'd change:**

1. **"Every field (or sub-field)" is too absolute.** Read literally, it would demand write
   paths for derived keys (track pages, ref `highlights_*`, project `status`), identity
   keys (album `title`/`parent`, ref `id`), and migrations (field key, kind, list; record
   noun). Each of those has an owner that would fight a direct edit. The rule should
   cover *authored* keys, and require derived, identity, and migration keys to be
   *reachable and explained* from `=` (read-only, with owner and route), never editable
   in place.
2. **A raw focused row should not count as "editable from `=`".** The Notebook and Prose
   shims technically let you edit `parent` from `=`, but with no kind validation, no
   preview, and no `## Notebooks` catalog sync. "Editable" should mean typed, validated,
   and previewed by bob.
3. **The rule needs a deferral valve, or it will block features.** Co-shipping UI adds
   roughly 10–30% to each schema-key epic. Allow YAML-first *only* when the plan files a
   task bead for the editor and the `=` editor shows the key read-only, labelled "not yet
   editable here". That keeps the goal ("don't forget") without making every key a
   two-repo gate.
4. **Memory alone does not prevent forgetting.** It helps at planning time. A failing
   test helps at the moment of change.
5. **Stop teaching "Edit keys or kinds in YAML (y)"** (`242c:409, 419, 522`). Renaming a
   field key or choice key in YAML does not migrate record values; it orphans them. Those
   rows should say "needs a migration (not yet supported)" and still offer `y`, with that
   warning.
6. **Watch the UI budget.** Coverage pressure grows the Schema Card. Kind gating, merged
   inputs (§5.2), and keyboard toggles for booleans (as `!`, `s`, and `w` already do) keep
   it calm.

## 7. Alternatives considered

| Option | Verdict |
| --- | --- |
| **A. Patch only the three subtasks** | Necessary but not sufficient; the drift resumes with the next key. |
| **B. Decision record only** | Catches planned work; misses unplanned edits. Cheap, so do it anyway. |
| **C. Decision plus a bob-cli coverage manifest test** | **Recommended guard.** About one small test module. It fails when `FIELD_KEYS`, `ALBUM_RECORD_KEYS`, the album top-level selectors, or a props contract gain an unclassified key. |
| **D. bob describes each field's settable attributes** (`fields[].settable`, kind-aware), and the plugin renders the field stage from it, with a generic control for unknown boolean/number/text attributes | Best long-term fix for album field attributes. It removes the plugin's copy of bob's kind rules (the root cause of the min/max and `status` default bugs), and new attributes appear without UI work. Medium cost; do it after Phase 1. |
| **E. Make `+` (the generic Property Editor) the coverage floor and drop the `=` requirement** | Rejected. `+` has no domain preview, inverse semantics, catalog/track sync, or schema awareness for nested `record:` keys. |
| **F. Open-world settings contracts** (render unknown `contract.settings[]` rows by `stage` kind instead of failing the exact-order check) | Worth a look for Phase 3, but the strict check exists so the plugin never writes a setting it does not understand. Keep it strict and pair bob/plugin changes. |

## 8. Recommended solution

**Phase 0: decide.** Accept the adjusted requirements below and approve the decision
record (§9).

**Adjusted requirements (changes from the task as written):**

- **R1. Scope.** The rule applies to *authored* type-specific keys of every Property Card
  species: top-level frontmatter keys and schema sub-keys such as album field and choice
  attributes. In `bob props` terms these are `card` or `loose` keys specific to the
  species, excluding generic keys (`created`, `aliases`, `tags`, `template`).
- **R2. "Editable from `=`"** means a typed bob op with validation, dry-run preview, and
  exact inverse, surfaced in that species' `=` editor. A raw focused row in the generic
  editor does not count.
- **R3. Derived, identity, and migration keys** are visible from `=` read-only, with owner,
  reason, and route (rename, reparent, sync, or "needs migration"), never "edit in YAML"
  for keys that would orphan data.
- **R4. Deferral valve.** A key may ship YAML-first only if its plan files a task bead for
  the editor work and the `=` editor shows it read-only as "not yet editable here".
- **R5. Enforcement.** The decision record plus a bob-cli coverage test (Phase 4).
- **R6. Min/max stay.** They are number-only, rendered only on number fields, as one Range
  row. (Changes subtask 3 from "remove" to "gate".)
- **R7. Default** is hidden on `status` and typed by kind. (New, same root cause as R6.)

**Phase 1: plugin only. Closes subtasks 1 and 3 and needs no bob release.**

1. `#` numbered toggle, pill, and stage checkbox, capability-gated, with choice → owning
   field resolution (§5.1). New fragment beside `241yg`.
2. Field-stage kind gating and merged inputs for Range and Default (§5.2) in
   `242c-plugin-album-schema-edit.js` and the draft-diff code in `241y:380-390, 726-727`.
3. Replace the three "edit in YAML" teaching lines with migration wording (§6.5).
4. Update the bob-plugins `docs/albums.md` key list, and the bob-cli `docs/records.md`
   "Add `numbered: true` under…" recipe so it mentions `#`.
5. Tests in the existing style (`scripts/test-ledger-tools-album-schema-*.cjs`):
   - toggle on, toggle off, and the capability-absent refusal
   - choice → field resolution
   - no Range on text, choices, date, link, or url fields
   - no Default on `status`
   - blank-means-unset diffs

**Phase 2: bob ops plus UI for the remaining album and record gaps.** Ordered by vault use;
every capability is additive with no `!`, per the release train.

1. `album.set` gains `summary` and `emoji` (8 of 8 albums use both). Their effect lists
   the owner's `## Albums` catalog sync. Surfaces in "Edit album details".
2. `index_group_by.set`, mirroring `walk_by.set`, as a toggle on single-value Choices
   fields. This closes the documented "pairing an outline album's index with its walk
   still needs a YAML edit".
3. `tracks.set` (`true` | `false` | field list), as a per-field "tracked" toggle on
   Choices fields. The preview lists track pages created or retired (bob stays the only
   writer).
4. `bob records update` gains a `title.set` op. It replans walk lines and the index per
   the documented retitle churn, and the stem stays. Adds a Title row to the Record Card
   editor (310 of 310 records carry `title`).
5. Lower priority: `index_by.set` and `index_facets.set` (3 and 5 albums).

**Phase 3, optional: make the Notebook and Prose `=` real editors.** Extend the `bob props`
settings contract to `notebook` (Summary; Lives under, limited to area/project/notebook,
with `## Notebooks` catalog sync effects). Add a `prose` kind (Title; Summary, one line
and ≤140 chars; Section numbers; Lives under, limited to host notes). `=` then opens
"Notebook settings" and "Prose settings" through the existing settings-mode Property
Editor (`298w`–`298z`, `298aa` parent stage), like Area and Project. This needs the
plugin's closed settings lists extended in the same change.

**Phase 4: the guard.** Add a bob-cli test module with a small coverage table:

```rust
// key path → Op(name) | Derived(owner) | Identity(route) | Migration | Generic
("record.fields.*.numbered", Op("field.set")),
("record.fields.*.values",   Migration),
("record.noun",              Migration),
("index_group_by",           Op("index_group_by.set")),
("tracks",                   Op("tracks.set")),   // Deferred(bead) until Phase 2 lands
```

It asserts that every entry in `FIELD_KEYS`, `ALBUM_RECORD_KEYS`, the album top-level
selector keys, and each props `contract.settings[].keys` is classified. A new key fails
CI until someone decides where it is edited, which is exactly the "don't forget" moment.
Optionally, bob can emit the `Op` set in the album report, and a bob-plugins test can check
that the Schema Card renders a control for each. Option D can later replace that test with
coverage by construction.

**Effort, roughly:** Phase 1 is one agent session in bob-plugins. Phase 2 is 4–5 beads
across both repos. Phase 3 is 2 beads. Phase 4 is 1 small bob-cli bead.

## 9. Draft decision record

> Proposed keyword `card-editors-cover-authored-type-fields`. It must be written through
> `/sase_memory_write` after your approval; this is a draft only.

**Every Authored Type-Specific Field Is Edited From Its Card's `=` Editor**

**Applies to.** bob-cli writer ops and reports for every Property Card species (album,
record, track, day/period, bank, root, area, project, notebook, prose, ref); bob-plugins
card editors; the Bob vault.

**Claim.** Every authored key a card species owns, top-level or nested (album field and
choice attributes included), ships with a typed bob op and a control in that species'
`=` editor in the same epic. Derived, identity, and migration keys appear in the `=`
editor read-only with their owner and route, never as an in-place YAML edit. A key may
ship YAML-first only when its plan files a task bead for the editor and the editor shows
the key read-only as not yet editable.

**Why.**

- Five of the seven album keys added between 2026-11-11 and 2026-12-06 shipped YAML-only.
  The one co-shipped with its editor was the one whose plan required it.
- Hand-edited YAML skips preview, inverse ops, and track or walk replanning. It can also
  hold an album on an older bob.

Rejected:

- the generic `+` editor as the only path, because it has no domain validation, preview,
  or sync
- a docs-only reminder, because it already failed
- a literal "every key" rule, because derived and identity keys would gain writers that
  fight their owners

**Cost.** Each new key costs a bob op, a card control, and tests. Strict plugin contract
lists require paired releases, and cards grow unless controls are kind-gated.

**Reopens when.** A bob-described generic editor makes coverage automatic, or co-shipping
measurably delays features you want sooner than the editor.

**Evidence.**

- `research:202612/property_card_equals_editor_coverage__cld.md`
- `plan:202612/track_section_numbering.md` (A6 and the out-of-scope follow-ups)
- bob-cli `docs/records.md` ("There is no `index_group_by` update op")
- bob-plugins `bee22015` (`w` walk toggle, nine days after `walk_by`) and `e71130c0`
  (co-shipped field descriptions)

## 10. Open questions for Bryan

1. Approve the decision record and its wording (§9), and the R4 deferral valve?
2. Is `#` the right key for numbering, and should it act on the owning field when a choice
   is selected (§5.1)?
3. Should the record title get an `=` edit (Phase 2.4)? The stem would stay. Retitle
   churn is already specified, but the filename and title would diverge.
4. Are Notebook and Prose worth typed settings (Phase 3), or is focusing `summary`/`title`
   enough for 39 + 3 notes?

## Appendix: key evidence pointers

- bob-plugins:
  - `plugins/bob-ledger-tools/src/242c-plugin-album-schema-edit.js:416-435`: the field
    stage renders Default and Min/Max for every kind.
  - `241y-plugin-album-schema-card.js:737-738, 848-849`: the `!`/`s` toggles. The file is
    977 lines long.
  - `241yg-plugin-album-schema-walk-by.js`: the `w` toggle pattern.
  - `241u-plugin-album-header-model.js:181, 263`: `numbered` read and the walk capability
    gate.
  - `298m-plugin-property-editor-entrypoints.js:44-51`: species hand-offs.
  - `248m-plugin-schema-double-equals.js`: the `=` registry and built-ins.
  - `298w-plugin-property-editor-settings-rows.js:4-17, 78-87`: closed settings lists and
    the exact-match shape check.
  - `298aa-plugin-property-editor-parent-stage.js`: the typed parent stage (settings
    contract only).
  - `249i-…-notebook-card-host.js:192-205`, `249n-…-prose-note-card-host.js:106-113`,
    `249zc-…-root-card-host.js:234`: the focus-a-row shims.
  - `docs/albums.md:111-114`: "still needs a YAML edit of `index_group_by`".
- bob-cli:
  - `src/native/records/schema.rs:22-47`: the `ALBUM_RECORD_KEYS`, `RECORD_KEYS`, and
    `FIELD_KEYS` lists.
  - `schema.rs:1439-1449, 1460-1465, 1479-1484`: min/max number-only, numbered
    choices-only, and no default on `status`.
  - `src/native/albums/update/ops.rs:1028-1046, 1148-1180, 1268-1294`: `field.set`
    attributes and their inverses.
  - `src/native/props/roles.rs:150-262`: identity, derived, card, and loose roles,
    including ref importer keys.
  - `docs/props.md` ("Ownership roles", "Area and project settings", "Reference settings")
    and `docs/records.md` (album update op table, Schema options, `index_group_by`).
- Vault:
  - `movies.md` (`year` min 1888 / max 2100) and `subscriptions.md` (`amount` min 0)
  - `sase_blog_zettel.md` (`numbered: true` on `status` and `section`; `walk_by` and
    `index_group_by` both `section`)
  - screenshot `img/20261209_072028.png`
