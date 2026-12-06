# Specify subtracks by editing the Schema Card as an outline

_Independent swarm report · researcher grk · 2026-12-06._

_Question: how should the property-card editor (`=`, the album Schema Card) let Bryan specify album subtracks, and is that a good idea?_

## Verdict

**Yes — build it, as a completion of the Schema Card, not as a new editor.**

The parent already lives on the choice (`decisions:album-subtracks-nest-by-choice-parent`). `bob albums update` already accepts `choice.add {parent}` and `choice.set {parent}`. The Schema Card already has a Parent picker (`p`) and paints nested chips with `data-depth`. Bryan’s sense that “subtracks cannot be specified in the property card editor” is still the right product diagnosis: the picker reparents an *existing* choice, `c` always adds a root, arrange is a flat declared-order list, and `=` from a Track Card lands on the field row, where Parent does not apply.

The missing product is an **outline**. Description authoring taught the Schema Card how to edit a sentence *about* a choice. Parent is the *shape* of the field. Treat the choice list as the table of contents of the album, so the gestures that already mean “make a nested heading” in every outliner — add under the selection, Tab / Shift-Tab, sibling reorder — write the ops bob already validates.

![Today a subtrack is an after-the-fact parent on an existing choice; the proposal makes the choice list the outline, so adding under a selection and indenting write the same parent the CLI already accepts.](schema_card_subtrack_authoring__grk_assets/today_vs_proposed.png)

*Figure 1. How a person specifies a subtrack. Gray is today’s Parent-picker path; the green frame is the proposed outline. Source: `schema_card_subtrack_authoring__grk_assets/today_vs_proposed.mmd`, Mermaid CLI 12.0.0 under the Highlights PDF config (SVG 618 × 634 px, fit 100%).*

## 1. What “property card editor” is

The glossary is exact: “Card” is the panel; “card editor” is what `=` opens. On an album, a record, or a track, `=` opens the **album Schema Card** (docs also call it the album card editor). `+` opens the generic Property Editor, which hands album-owned keys to that same Schema Card and never edits `record.fields.*.values.*.parent` as a loose YAML row.

Subtracks are not a new note type, a nested record folder, or a top-level property. An Album Subtrack is a choice of a single-value Choices field that names another choice of the same field as `parent`. The track page at `<album>/tracks/<field>/<ancestors…>/<key>.md` is a stored projection; `bob albums sync` is its only writer (`decisions:album-tracks-are-stored-projections`). The editor’s job is to author that `parent` pointer, preview the track moves, and apply one guarded envelope.

## 2. Current state — the picker landed, the outline did not

Verified against bob-cli master and the opened bob-plugins checkout (ledger-tools fragments cited below).

### What already works

- **Schema contract.** A choice is `key: <label>` or `key: {label, parent, description}`. Records keep a flat value. Invalid outlines hold that field’s tracks (`album_choice_parent_invalid`).
- **Update ops.** `docs/records.md` and `src/native/albums/update/mod.rs` document:
  - `choice.add` with optional `parent`
  - `choice.set {parent}` (`null` clears)
  - `choice.remove` refuses `choice_has_children`
  - turning an outlined field into a list refuses `choice_parent_list_field`
- **Plugin outline helper.** `241we-plugin-choice-outline.js` mirrors bob’s pre-order tree (depth cap 16, fail-open to declared order). `albumChoiceParentCandidates` excludes self and descendants and prepends **No parent**.
- **Parent picker.** `241yh-plugin-album-schema-parent.js` stages `choice-parent` on `p` / the Parent action, paints a filterable digit-coded list, queues `choice.set {parent}`, and appends bob’s `tracks` consequence (`old › crumb → new › crumb · N pages move`). Esc / `q` / Ctrl+`[` close it (`decisions:q-and-ctrl-bracket-mirror-esc`). Unit coverage lives in `scripts/test-ledger-tools-choice-pickers.cjs`; writer e2e has `--reparent-only`.
- **Nested display.** `albumHeaderPresentField` rewrites chips into outline pre-order with `depth` / `parent`. CSS indents `calc(var(--bob-choice-depth, 0) * 0.85em)` and switches the choice cloud to a column once any chip carries `data-depth`.
- **Docs.** `docs/albums.md` already describes Parent / `p`.

### Why it still feels impossible

| Gap | Evidence | What Bryan hits |
| --- | --- | --- |
| **`c` never creates a subtrack** | `schemaBuildOp` for `choice-add` sends `label`, `position`, optional `emoji`. No `parent`. Position is declared-order index + 1. | Select 🧱 What is SASE?, press `c`, add 📜 Macros: it is a new root sitting in the middle of the tree. |
| **No indent** | `schemaOnKeyDown` does not handle Tab. ArrowLeft/Right already move selection. | The universal “make this a child” key does nothing. |
| **Arrange fights the tree** | `schemaArrangeScopesFromAlbumModel` stores `choices:<field>` in *declared* order. Paint uses *pre-order* (`albumSchemaPaintedChoiceOrder`). | Alt+J / drag on a nested chip moves it in YAML order. On the next paint it snaps back under its parent. The gesture looks like a reparent and is a no-op on the outline. |
| **Track Card `=` lands on the field** | `trackCardOpenSchemaAt` calls `openAlbumSchemaCard(…, { field })`. `openAlbumSchemaCard` selects `field:<key>`. Parent requires `target.kind === "choice"`. | From `what/macros.md`, `=` opens Schema on Section. `p` announces “Parent applies to a single-value choice.” The choice chip for Macros is one `j` away and unselected. |
| **Depth paint waits for existing nesting** | `albumSchemaChoiceDepthOf` returns null unless `field.hasNesting === true`. | The first parent save is what turns the wrap-cloud into a tree. Until then the field still looks like a flat chip row. |
| **No capability gate** | Descriptions gate on `album_choice_descriptions_v1`. Parent does not check `album_subtracks_v1`. | An old bob refuses the op after the picker has already committed the draft. |
| **`+` cannot see `parent`** | Generic Property Editor groups album schema under “On the Album card” and hands off. | Anyone who opens `+` looking for a Subtrack row finds nothing. |
| **Choice edit stage is label / emoji / description** | `schemaBuildOp` for `stage.kind === "choice"` sets those three. Parent is a sibling stage. | Enter on a chip never offers “nested under”. |

The original subtrack plan’s phase `choice_pickers` asked for nested display, the Parent action, and a dry-run preview. Those three shipped. The phase did not make adding, indenting, or arranging outline-aware. That is the remaining design.

## 3. Critique of the request

The request is a good idea. The outline is already the navigation, the chapter pages, the index, and the PDF. Authoring it only in YAML, or only by reparenting after the fact, leaves the Schema Card as a label-and-emoji editor with a hidden structural verb.

Three critiques of a naive reading of “add support for subtracks in the property card editor”:

1. **The CLI work is done.** A new op, a new JSON key, or a `!` contract break would relitigate `decisions:bob-cli-releases-ride-a-daily-train` for no gain. The editor should emit the ops that already exist.
2. **Parent is not a description.** `decisions:album-choices-carry-descriptions` put a sentence on the choice-edit stage, with Nearby siblings and a 100/140 counter. That pattern is right for copy. Nesting is a tree edit. Putting a Parent dropdown on the same form as Label / Emoji / Description would hide the outline inside a property sheet, which is how the current picker already fails to feel like “specifying subtracks.”
3. **The generic Property Editor is the wrong surface.** `+` owns loose keys and typed settings. Album schema is species-owned. Teaching `+` to deep-edit `record.fields` would duplicate the Schema Card and bypass the tracks preview.

I would take a different approach from “add a Parent field to the card editor”: **make the choice list the outline**, keep `p` as the jump tool, and stop arranging nested choices as a flat array.

## 4. Requirement adjustments (explicit)

| # | Request / implied requirement | Adjusted to | Why |
| --- | --- | --- | --- |
| 1 | “Subtracks can be specified in the property card editor” | Specify them in the **album Schema Card** (`=`). `+` keeps handing album rows off. | Glossary: card editor = what `=` opens. Parent is not a loose property. |
| 2 | Greenfield UI for subtracks | **Complete** the existing Parent picker, nested paint, and update ops. | The contract and the picker already exist; the creation and arrange loops do not. |
| 3 | A Parent control on the choice form | Outline gestures first (`c` as child, Tab / Shift-Tab). `p` stays for a distant parent. A quiet “Nested under …” crumb on the add/edit stage may link to `p`. | Nesting is structure. Description stays the form field. |
| 4 | `c` on a choice stays “add after, as a root” | On a **single-value** Choices field, `c` on a selected choice adds a **child** of that choice (`choice.add` with `parent` and `position` after the last current child, else immediately after the parent). `c` on the field row or `+ choice` still adds a root. List fields keep today’s add. | Selecting a chapter and adding a section is the first-use-case gesture. Declaring the child under the parent also matches the YAML authoring convention. |
| 5 | Alt+J/K / drag keep working unchanged | Nested fields arrange **among siblings**. Crossing a parent boundary is a reparent (`choice.set parent`) with the tracks preview, or a refusal with a teaching line, in v1. Do not mix `choice.move` and `choice.set parent` in one drag. | Declared-order arrange on a pre-order paint is a lying gesture. |
| 6 | Track Card `=` opens the field | `=` from a track lands on **that choice** (`choice:<field>:<key>`), so Parent / Tab / `c` apply immediately. Field-level `=` (⊞ Schema on the album) still lands on the field. | Description ghosts already pass `choice`. Track Card does not. |
| 7 | Any choice, any field | Single-value Choices fields only, same eligibility as `walk_by`. List fields keep the current “Parent applies to a single-value choice” miss. | `decisions:album-subtracks-nest-by-choice-parent`. |
| 8 | Always show Parent | Gate authoring on `album_subtracks_v1`, the same way descriptions gate on `album_choice_descriptions_v1`. Reading nested chips may stay ungated. | Old bob refuses mapping-form parents after the fact. |
| 9 | Plugin writes YAML | Plugin still only queues envelopes. bob remains the validator and the only schema writer. | Matches every Schema Card gesture today. |
| 10 | Visual depth color | Keep one album hue. Depth from indent, a quiet stem, a child tally, and the existing tile tab on Track Cards. | Hierarchy stays quiet; grayscale still reads. |

## 5. Alternatives considered

**A. Leave YAML as the authoring path.** `y` already jumps to the field. Reliable, and how the zettel pilot was applied. It fails the brief: it is neither intuitive nor beautiful, and it skips the tracks preview the picker already knows how to paint.

**B. Parent dropdown on the choice-edit stage.** Lowest code cost (one more `schemaBuildOp` key). It treats parent like emoji. People looking at a chip cloud will not open Enter to nest. Rejected as the *primary* gesture; a crumb + “change” that opens `p` is fine secondary chrome.

**C. Generic Property Editor row for `parent`.** Would invent a nested YAML widget for one mapping key, with no tracks preview. Species ownership already sends album keys to Schema.

**D. A Subtracks cabinet or a second card.** Splits one fact (the choice’s parent) across two UIs. Cabinets absorb catalogs at render time (`decisions:cabinets-absorb-catalogs-at-render-time`); they do not author schema.

**E. Drag-indent as the only nest.** Beautiful when it works, easy to misfire (diagonal drag = move + reparent). v1: Tab indents; drag stays sibling-scoped; a later phase may accept a drop-on-chip reparent with the same preview as `p`.

**F. `c` always adds a sibling, Tab nests (pure Workflowy).** Also good. I prefer `c` on a selected chapter to add a child because the first-use-case sentence is “add a section under What is SASE?”, and because Tab is easy to miss beside the Emoji Slot’s Tab-to-search. Sibling add remains on the field row and `+ choice`. If dogfooding shows people add stray children, invert: `c` inherits the selection’s parent (sibling), Tab demotes the new chip.

## 6. Recommended design

### Intuitive — the list is the book

The Schema Card’s choice row is the outline of that field. Human labels stay on the chips; keys stay in tooltips. One album hue.

**Creation**

- `c` on a selected single-value choice opens `choice-add` with a crumb `Nested under <parent label>` and a draft `parent` of that choice’s key. Save sends `choice.add {parent, position}` where `position` is after the last current child of that parent (so the YAML reads as the outline). Description rules already on that stage stay required when `album_choice_descriptions_v1` is advertised.
- `c` on the field, or the `+ choice` ghost, adds a root.
- Shift+`c` (optional, only if we need an explicit sibling-under-same-parent without leaving the chip) may add a sibling that inherits `parent`. Not required in v1 if field-row `c` covers roots and selection-`c` covers children.

**Restructure**

- **Tab** while browsing a selected choice: parent becomes the nearest preceding sibling that is a legal parent (previous sibling, else the previous sibling’s parent — standard outliner indent). Queues `choice.set {parent}` and paints the tracks preview. Repeat Tab deepens one level, capped at 16 by bob.
- **Shift-Tab**: parent becomes the current parent’s parent, or null at a root.
- **`p`**: today’s picker, for a jump that is not the previous sibling. Keep digit codes, filter, **No parent**, exclusion of self and descendants.
- **Alt+J/K / Move to… / drag**: sibling ring only. A drop that would change parent is either refused (`Nest with Tab or p`) or, if we ship drop-on-chip in the same epic, converted to a `choice.set parent` preview. Crossing into another field stays illegal.

**Entry points**

- Album `=` / ⊞ Schema: field row, as today.
- Track Card `=` / ⊞ Schema: that track’s choice chip selected, browsing (not already in the description stage).
- Track Card `＋ Add description` ghost: keep opening the choice-edit stage focused on Description.

**List fields and ineligible targets.** Parent hint is absent. `p` still teaches with the existing miss announcement.

### Reliable — bob writes, the picker already knows the preview

![Add-as-child and indent write parent; sibling arrange stays a move; every gesture still goes through bob albums update.](schema_card_subtrack_authoring__grk_assets/gesture_to_op.png)

*Figure 2. Which gesture writes which op. Converging arrows mean any matching gesture. Source: `schema_card_subtrack_authoring__grk_assets/gesture_to_op.mmd`, Mermaid CLI 12.0.0 (SVG 780 × 800 px, fit 83.7%).*

- Every nest/promote/add-as-child is one envelope through the existing guarded session: dry run, `tracks` consequence, Enter applies, `u` undoes. Reuse `albumChoiceTracksPreviewText`. Loud previews (page moves, rewritten chapters) keep the two-Enter confirm arrange already uses.
- Pending arrange continues to block Parent (`schemaArrangeDirty`). Indent is blocked the same way, with the pending-bar flash.
- Capability: hide Parent / Tab / child-`c` unless the album report lists `album_subtracks_v1`. Older hosts keep today’s add-as-root.
- Invalid parents never reach the vault as flattened trees; bob holds the field. The picker already excludes cycles; Tab must use the same candidate set as `albumChoiceParentCandidates`.
- `choice.add` with parent must still carry `description` (or explicit `null`) when that capability is on. Extend the descriptions wire in `241yi`, do not fork a second add path.
- Flat albums stay byte-identical until the first parent is written. No fingerprint churn from UI-only work.

### Beautiful — quiet tree, same language as the Record Card picker

- **Flat fields stay a wrapping chip cloud.** eat’s Status remains compact.
- **The first parent turns that field into a column tree.** Animate with the existing 140 ms FLIP (`prefers-reduced-motion` disables it). Optional polish: overlay the pending `parent` onto painted depth so the tree appears at preview, not only after apply.
- Indent steps from 0.85em to **1.15em**. Add a 1px vertical stem in the album hue at ~20% opacity, from parent chip to last child — form, not a new color.
- Parent chips wear a muted child tally (`▾ 9`) in the same voice as `here · in subtracks` on Track Cards.
- Parent picker rows reuse the Record Card choice-list geometry: digit badge, indented label, description on line two when present, ancestor crumb only while filtering. One visual language for “pick a choice.”
- Empty legal parent list (singleton field) paints “Add another choice first, then nest.” — never a blank listbox.
- No nested bordered cards inside the Schema Card. Full width, same as chapter pages.

## 7. What I would not do

- A new Subtrack note type, a stored `[!subtracks]` callout, or write-back on track pages.
- Capture grammar for parents. Completion may keep showing breadcrumbs; Mac Capture stays a thin client.
- List-field outlines.
- Repairing hand-written links when a reparent moves a page (already an accepted cost of nested paths).
- Teaching the generic `+` editor this mapping key.

## 8. Phasing

Plugin-first. No `!`. No Cargo.toml / CHANGELOG edits.

1. **Land and gate.** Track Card `=` selects `choice:<field>:<key>`. Gate Parent / child-`c` / Tab on `album_subtracks_v1`. `c` on a single-value choice adds a child (crumb + `parent` on the op). Extend choice-picker unit tests and the schema-writer e2e with an add-as-child case.
2. **Indent and sibling arrange.** Tab / Shift-Tab queue `choice.set {parent}` with the tracks preview. Nested arrange scopes become the sibling ring (rebuild `schemaArrangeScopesFromAlbumModel` from `albumChoiceOutline`, one scope per parent including `""` for roots). Crossing a parent with Alt+J refuses with a teaching line in this phase.
3. **Paint.** Stronger indent, stem, child tally, picker two-line rows, optional pending-depth overlay. Light/dark screenshots in the schema e2e.
4. **Docs.** `docs/albums.md` (already mentions `p`) gains `c` as child, Tab / Shift-Tab, sibling-only arrange, and Track Card landing. Mounted plugin docs stay the source (`docs.md` memory: behavior change → plugin reference).

A later fast-follow may accept drop-on-chip reparent. It is not required to make the feature feel specifiable.

## 9. Risks

| Risk | Mitigation |
| --- | --- |
| Changing `c` on a choice surprises people who add roots from a chip | Field row and `+ choice` still add roots; Shift-Tab promotes a mistaken child; Undo is one `u`. |
| Tab collides with Emoji Slot | Tab indents only while browsing, no stage, not in an input — the same rule navigation letters already use. |
| Arrange-scope rewrite mis-compiles `choice.move` | Simulate the envelope before preview, as arrange already does; pin nested goldens: moving a child does not emit parent changes. |
| First nest jumps layout from cloud to column | FLIP; keep clouds for flat fields. |
| Old bob | Capability gate. |
| Tracks preview is easy to skip | Keep the two-Enter loud confirm when `tracks.moves` is nonempty. |

## 10. Governing decisions

- `decisions:album-subtracks-nest-by-choice-parent` — parent lives on the choice; single-value fields; holds on invalid outlines; one writer.
- `decisions:album-tracks-are-stored-projections` — the editor authors schema; sync paints pages.
- `decisions:cabinets-absorb-catalogs-at-render-time` — cabinets do not become a second schema editor.
- `decisions:album-choices-carry-descriptions` / `album-fields-carry-descriptions` — copy stays on the form; child-`c` still sends `description`.
- `decisions:q-and-ctrl-bracket-mirror-esc` — picker and indent preview dismiss the same way.
- `decisions:bob-cli-releases-ride-a-daily-train` — additive client work; no `!`.
- `decisions:mac-capture-is-a-thin-client` and `capture-keystrokes-have-latency-budgets` — no capture-lane change in this feature.

## 11. Recommended solution (one paragraph)

Keep the Schema Card as the only authoring surface. On a single-value Choices field, `c` on a selected choice adds a child, Tab / Shift-Tab indent and outdent, Alt+J/K arrange siblings, and `p` remains the distant-parent picker with bob’s tracks preview. Track Card `=` lands on that choice. Gate the new gestures on `album_subtracks_v1`. Leave `+`, YAML `y`, list fields, and capture grammar as they are. That is the intuitive, reliable, and beautiful way to specify subtracks: the outline you read on the track page is the outline you edit on the card.

## Sources

- Glossary: Album Subtrack, Album Track, Track Card, Property Card, Album Card (audited `sase memory read`).
- Decisions listed in §10 (audited reads).
- `plan:202612/album_subtracks.md` phase `choice_pickers`.
- `research:202612/album_subtrack_hierarchy/album_subtrack_hierarchy__final.md`.
- `research:202612/described_album_choices/described_album_choices__final.md` (Schema Card description analog).
- bob-cli: `src/native/albums/update/mod.rs`, `docs/records.md` (choice parent ops).
- bob-plugins: `241yh-plugin-album-schema-parent.js`, `241we-plugin-choice-outline.js`, `241w-plugin-album-schema-model.js`, `241y-plugin-album-schema-card.js`, `241xb-plugin-schema-arrange-dom.js`, `242c-plugin-album-schema-edit.js`, `249zf1-track-card-build.js`, `docs/albums.md`, `scripts/test-ledger-tools-choice-pickers.cjs`.
