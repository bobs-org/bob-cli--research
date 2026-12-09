# Species editors should own authored type-specific fields, starting with Schema Card `numbered`

> **Research query:** Should the `^property-card` work in `~/bob/bob.md` be completed?
> The task asks that every field (or sub-field) specific to a bob type with a property
> card be editable from that card's `=` editor; that album cards gain `numbered`
> support; that a decisions strand record the rule; and that Minimum / Maximum leave
> the Schema Card unless they are truly useful. Critique the plan, call out justified
> requirement adjustments, and recommend a design.

## Bottom line

**Do the work. Narrow it.**

The principle is already the property-card architecture: `=` is the species editor,
`+` is the generic Property Editor, identity and derived keys stay locked, and
cabinets absorb catalogs at render time. The live gap is smaller than the task
sounds. bob-cli 0.8.0 already accepts `numbered` on Choices fields and rewrites
opted-in track pages. The Schema Card paints that flag as kind text and already
previews track rewrites when the flag changes. It still cannot *write* the flag.
Minimum and Maximum are useful on number fields — `movies.year` is 1888–2100 and
`subscriptions.amount` has `min: 0` — and noise on every other kind, which is
exactly the boxed Status form in `~/bob/img/20261209_072028.png`.

Treat “every type-specific field” as **authored type-specific keys that already
have a writer op**, including chips and gestures (`!`, `s`, `w`, a new `n`, the
prose `§` chip). Leave identity and derived keys locked. Leave generic loose keys
on `+`. Leave YAML-only keys (`index_group_by`, `tracks:`, `noun`, `emoji`) on
`y` until a writer ships. Do not audit every YAML key on every species in this
epic. Do not fold `^record-to-record-links` or `^fix-missing-track-sect-nums`
into it.

Immediate implementation is a **bob-plugins Schema Card change**. Then a **narrow
decision** so the next field option cannot land CLI-only again.

> Ship Schema Card write for `numbered` on Choices fields, gated on
> `album_track_numbers_v1`: browse toggle `n` plus a field-edit checkbox, both
> sending `field.set`. Hide Minimum / Maximum unless the field kind is `number`.
> Keep the schema option. Record a checklist decision that a species `=` editor
> owns each authored type-specific field once a writer exists.

![Authored type-specific fields with a writer go to the species equals editor. Identity and derived keys stay locked. Remaining loose keys stay on the generic plus editor.](property_card_species_editor_coverage__grk_assets/editor-routing.png)

*Figure 1. Where an authored type-specific field should be edited. Identity and
derived keys stay locked. Type-specific keys with a writer op go to the species
`=` editor (modal, chip, or gesture). Remaining loose keys stay on `+`. YAML `y`
is the fallback until a writer ships. Source:
`property_card_species_editor_coverage__grk_assets/editor-routing.mmd`, Mermaid
CLI 12.0.0 under the Highlights PDF config (SVG 744.208 × 736 px, fit 87.7%).*

## Critique of the plan

The request is a sound product brief: the card you are looking at should be able
to edit the facts that belong to that type. Four of the bullets need tightening,
and one of them would hurt if taken literally.

| # | As written | Verdict |
| --- | --- | --- |
| 1 | Every field (or sub-field) specific to a bob type with a property card should be editable from that card's `=` editor | **Soften.** Scope to authored type-specific fields that already have a writer. Identity, derived, and generic loose keys keep today's routing. See [A1](#requirement-adjustments). |
| 2 | Add `numbered` support to the album card | **Keep, as Schema Card write.** CLI already accepts the key. The card paints it and cannot set it. See [A3](#requirement-adjustments). |
| 3 | Add a decisions strand so new type-specific fields are not forgotten | **Keep, as a checklist, not a catch-all.** A strand that says “every YAML key forever” would force UI for keys with no writer. See [A7](#requirement-adjustments). |
| 4 | Get rid of Minimum / Maximum unless they are truly useful | **Keep the option; hide the widgets off number fields.** They are useful on `number`. The screenshot is Status (Choices) showing six unused controls. See [A2](#requirement-adjustments). |

The screenshot (`~/bob/img/20261209_072028.png`) is the Schema Card field-edit
stage for **Status** on `sase_blog_zettel`. The red box is Minimum / Maximum /
Use / Unset on a Choices field. The same stage also shows “Use a default” for
`status`, which the schema forbids (`docs/records.md`: `status` cannot have a
default). That default row is optional polish, not this task. The grey notice
above the form reports `sase_blog_zettel/tracks/status/anchor.md` as edited by
hand — the same page named by the sibling FIX `^fix-missing-track-sect-nums`.

Would I take a different approach? I considered six, and I would not ship any of
them as v1.

| Approach | Why it loses |
| --- | --- |
| **Literal every-YAML-key mega-audit across 14 species** | Most species already route their card-owned keys. The remaining album keys (`index_group_by`, `tracks:`, `noun`, `emoji`) have no update op. Building UI for them in this epic invents writers. |
| **Delete `min` / `max` from the schema** | Live vault data uses them (`movies.md` year 1888–2100; `subscriptions.md` amount min 0). The contract is inclusive numeric bounds for number fields (`docs/records.md` schema table). |
| **Track Card per-page numbered toggle** | Contradicts `decisions:album-tracks-are-stored-projections` and prior numbering research A6: no per-page toggle, no Track Card button, no write-back. `=` on a track already opens the album Schema Card at that field. |
| **Leave `numbered` as YAML-only** | That is today's gap. Description authoring already proved the pattern: CLI + capability + Schema Card form in the same release (`decisions:album-fields-carry-descriptions`, plugin `241yi-plugin-album-schema-descriptions.js`). |
| **Auto-refuse `numbered` on unordered status / category fields** | The CLI allows it on every Choices field. Bryan already set `numbered: true` on both `status` and `section` in `sase_blog_zettel.md`. Teach title-order consequence; do not second-guess the flag. |
| **A decision that every future YAML key must have a `=` widget** | Forces UI for YAML-only keys and for derived projections. The useful rule is a shipping checklist tied to writer ops. |

The architecture already matches the principle. The work is to close the Schema
Card lag behind bob-cli 0.8.0 and to write down the routing rule so the next
additive field option cannot ship CLI-only.

## Requirement adjustments

These adjustments to the request as written are explicitly called out.

| # | Adjustment | Why |
| --- | --- | --- |
| **A1** | Scope `=` coverage to **authored type-specific fields that already have a writer op**. Identity and derived stay locked. Generic loose keys, including `created`, stay on `+`. YAML `y` remains the fallback until a writer ships. | `docs/props.md` and `src/native/props/roles.rs` already encode this split. Album card-owned key is `record`; day/period card-owned keys are `intentions` / `summary` / `reflection`; bank `bank`; record schema *values*; tracks are derived. Figure 1. |
| **A2** | **Keep `min` / `max` for `number` fields. Hide the six widgets on every other kind. Do not delete the schema option.** | Inclusive numeric bounds are the documented contract. Two live albums use them. The screenshot clutter is Status (Choices) showing unused bounds. |
| **A3** | **`numbered` belongs on the Schema Card**, Choices-only, gated on `album_track_numbers_v1`. Browse toggle `n` (same helper as `!` / `s`) plus a field-edit checkbox. Writes go through `field.set`. `field.add` still refuses `numbered`. | CLI 0.8.0 already accepts the key (`CHANGELOG.md`, `docs/records.md` `field.set`). The card paints `numbered` in kind text (`241w-plugin-album-schema-model.js`) and has no control. Protocol test `field_add_does_not_take_numbered` is the add-path constraint. |
| **A4** | Species editor means **modal, chip, or gesture**, not only the field form. `!` required, `s` suggest, `w` walk_by, proposed `n` numbered, prose `§` for `section_numbers` already count. | The task says “from that property card's editor (triggered w/ the `=` keymap)”. The album editor already mixes a modal with one-key toggles. Prose already owns section numbers with a chip, not a YAML form. |
| **A5** | Do **not** pull `index_group_by`, `tracks:`, `emoji`, `summary`, or `noun` into this epic. | `docs/records.md` and `docs/reference/plugins/albums.md`: there is no `index_group_by` update op. Album-stage copy already sends `noun` to YAML (`242c-plugin-album-schema-edit.js`). |
| **A6** | Track Card `=` already opens the album Schema Card at the track's field. **Do not add a Track Card numbered control.** | `docs/reference/plugins/track-card.md`; `decisions:album-tracks-are-stored-projections`; prior research A6 in `research:202612/track_section_numbering/track_section_numbering.md`. |
| **A7** | The new decision is a **shipping checklist**, not “every field forever”. | New type-specific options must land with: a writer op, a capability when the key is vault-incompatible, a `=` control (form, chip, or gesture), tests, docs, and a glossary touch. YAML-only keys stay on `y`. |
| **A8** | Keep `^record-to-record-links` and `^fix-missing-track-sect-nums` as sibling tasks. | Record-to-record links are a new cabinet, not a missing `=` control. Missing status-track numbers are a render / Edited-page FIX. `sase_blog_zettel.md` already has `numbered: true` on both `status` and `section`. The screenshot names `tracks/status/anchor.md` as edited by hand, which `bob albums sync` will not overwrite. |
| **A9** | Allow `numbered` on unordered Choices fields (status, category) and **teach title-order consequence** in the hint. Do not auto-disable. | Prior numbering research: 56 of 71 live track pages belonged to unordered categorical fields; records sort by title, so numbering Liked numbers the alphabet. Bryan enabled status numbering anyway. The Schema Card should say what will happen. |

Optional polish, **out of this task**: hide Default on `status`; hide Suggest on
Choices if it stays unused; collapse the six min/max widgets on number fields
into two bound inputs. Root / Notebook / Prose `=` focus-or-add is enough for
their card-owned keys. Area and project Settings already cover the contract.

## What the architecture already does

The property-card family is fourteen species
(`240f-plugin-property-card-species.js`): album, record, day, week, quarter,
year, bank, root, area, project, notebook, prose, ref, track. Shared chrome is
`.bob-property-card`. `=` is the species-editor dispatcher
(`248m-plugin-schema-double-equals.js`); built-ins are bank, album, record, and
track, with the others registered as extensions. `+` opens the generic Property
Editor (`docs/reference/plugins/property-editor.md`). Cabinets stack under the
card; Properties is always last and numbered 0
(`decisions:cabinets-absorb-catalogs-at-render-time`).

Ownership (`docs/props.md`, `src/native/props/roles.rs`):

| Role | Examples | `=` / `+` |
| --- | --- | --- |
| identity | `type`; album/record `parent`; album `title` | Locked. YAML `y` for identity. |
| derived | track pages (every key except `type`); day/period `parent`; project `status` / `scheduled` | Locked. Named writer. |
| card | album `record`; record schema *values*; day/period `intentions` / `summary` / `reflection`; bank `bank` | Species `=` editor. |
| loose | `created`, `template`, area/project settings, leftover keys | Generic `+`. Area/project `=` still opens Settings on the contract rows. |

That table *is* the principle in the task. Most species already satisfy it.

| Species | `=` editor today | Type-specific authored surface | Gap for this task |
| --- | --- | --- | --- |
| Album | Schema Card | `record` schema, field options, choices, `walk_by` | `numbered` is paint-only; min/max show on every kind |
| Record | Record Card editor | Schema field *values*, including ghosts | None. A second `=` climbs to the album Schema Card on the same field (`docs/reference/plugins/record-card.md`) |
| Track | Album Schema Card at this field | None — every key is derived | None. Numbered is an album field flag |
| Day / week / quarter / year | Intentions editor | `intentions`, `summary`, `reflection` | None |
| Bank | Bank Setup | `bank` | None. Path-canonical hub (`decisions:bank-hub-is-path-canonical-never-area`) |
| Root | Focus-or-add `summary` | `summary` (loose) | None. Path-canonical hub (`decisions:vault-root-is-path-canonical`) |
| Area / project | Settings (`props_contract_v1`) | Contract rows; settings stay `loose` so `+` can edit them too | None |
| Notebook | Focus-or-add `summary` | `summary` | None |
| Prose | Focus-or-add `title`; `§` chip flips `section_numbers` | `title`, `section_numbers` | None. Precedent for a chip as the species editor |
| Ref | Reference editor under `props_ref_contract_v1` | Title, summary, authors, published, source, aliases | None. Identity `id` / `ref_type` stay locked |

A cross-species mega-audit is not the job. The job is the album Schema Card's
lag on `field.set` options, plus a decision that names Figure 1 as the rule.

## Schema Card versus `field.set`

`bob albums update` `field.set` already accepts label, required, suggest,
default, min, max, description, and numbered (`docs/records.md` operations
table). `field.add` takes label, kind, list, suggest, and a required
description; it **does not take numbered**
(`src/native/albums/update/protocol.rs` `field_add_does_not_take_numbered`,
refusal `envelope_unknown_key`). Inverse restore of an authored `numbered` flag
is an ordinary `field.set` after the field is re-added
(`ops.rs` `numbered_set_unset_inverse_and_remove_restore`).

What the Schema Card can write today:

| `field.set` option | Schema Card today | Proposed |
| --- | --- | --- |
| `label` | Field-edit form | Keep |
| `required` | Browse `!` via `schemaToggleSelected("required")` | Keep |
| `suggest` | Browse `s` via `schemaToggleSelected("suggest")` | Keep |
| `default` | Field-edit form | Keep; later hide on `status` |
| `description` | Field-edit form when `album_field_descriptions_v1` | Keep. Precedent for capability-gated form wiring (`241yi-plugin-album-schema-descriptions.js`) |
| `min` / `max` | Field-edit form **always**, any kind (`242c-plugin-album-schema-edit.js` ~429–436; `241y-plugin-album-schema-card.js` `schemaCreateStageDraft` / `schemaBuildStageOp`) | Show only when `field.kind === "number"` |
| `numbered` | Kind-text bit only (`241w-plugin-album-schema-model.js` `albumHeaderKindText`; model flag in `241u-plugin-album-header-model.js`) | Browse `n` + field-edit checkbox, Choices-only, gated on `album_track_numbers_v1` |
| `walk_by` (separate op) | Browse `w` on eligible single-value Choices (`241ycb-plugin-album-schema-card-status.js`) | Keep. Already the right shape for `n` |

`schemaToggleSelected` already queues
`{ op: "field.set", field, set: { [property]: field[property] !== true } }`
(`241y-plugin-album-schema-card.js`). Reuse it for `"numbered"`, gated to
Choices plus the capability. After `field.add` of a Choices field, numbered is
a follow-up `field.set`, matching the CLI.

The header model already reads `album_choice_descriptions_v1`,
`album_field_descriptions_v1`, `album_subtracks_v1`, and
`record_walk_groups_v1`. It does **not** yet expose
`album_track_numbers_v1` (`241u-plugin-album-header-model.js` ~262–291). That
boolean is the missing gate.

When `numbered` changes, `bob albums update` already lists every page of that
tracked nested field under `tracks[].rewrites`, and “this preview is the Schema
Card's confirmation text” (`docs/records.md`). Keep that preview. Hint copy
should say numbers follow title order unless the field groups the walk.

Plugin tests already cover `field.set` `{default:0, min:0}` for amount
(`bob-plugins/scripts/test-ledger-tools-album-header.cjs` ~1497–1503) and
required/suggest toggles on status. Extend those: numbered toggle on a Choices
field, numbered hidden on a number field, min/max hidden on Status, min/max
still written on amount.

![Label, required, suggest, default, and description already write. Min and max always show. Numbered is painted only.](property_card_species_editor_coverage__grk_assets/field-set-coverage.png)

*Figure 2. Which `field.set` options the Schema Card can write. Label, required,
and suggest already write from the form and the `!` / `s` toggles. Default and
description write from the edit-field form. Min and max always show, on any
kind. Numbered is painted only — the dashed gap this task should close. Source:
`property_card_species_editor_coverage__grk_assets/field-set-coverage.mmd`,
Mermaid CLI 12.0.0 under the Highlights PDF config (SVG 500.516 × 478 px, fit
100.0%).*

## Numbered is a Schema Card problem, not a CLI problem

bob-cli 0.8.0 (2026-12-07) already:

- accepts a numbered Choices-field key
- numbers sections on opted-in track pages
- includes the numbered flag in track page signatures
- reports capability `album_track_numbers_v1` from `bob albums list` / `sync`

The documented enable path (`docs/records.md`) is still YAML: upgrade every
host, then add `numbered: true` under `record.fields.section`, then a guarded
`bob albums sync`. The vault has already gone further. `~/bob/sase_blog_zettel.md`
sets `numbered: true` on **both** `status` (line 38) and `section` (line 99).
The Schema Card cannot show or change that without opening YAML.

Prior numbering research
(`research:202612/track_section_numbering/track_section_numbering.md`) already
settled the hard questions this task must not reopen:

- Numbers are stored bytes from `bob albums sync`, the one writer
  (`decisions:album-tracks-are-stored-projections`).
- Opt-in per Choices field; absent means off; invalid on other kinds.
- No per-page toggle, no Track Card button, no write-back (A6).
- Numbering unordered categorical fields (status, category) ranks title order.
  That is a teaching problem for the Schema Card, not a reason to hide the
  control after Bryan opted in.

The sibling FIX `^fix-missing-track-sect-nums` names status tracks such as
anchor. The Schema Card screenshot already reports
`sase_blog_zettel/tracks/status/anchor.md` as edited by hand. An Edited page is
protected from rewrite. That is a restore-or-render problem on athena, not a
missing `numbered:` flag, and not a Schema Card write bug.

`decisions:album-subtracks-nest-by-choice-parent` and
`decisions:album-editor-reorders-stay-among-siblings-structure-changes-are-explicit`
stay in force: numbered does not change outline structure. Reorder stays among
siblings. Parent changes stay explicit. Numbered only asks `bob albums sync` to
stamp page-local tokens onto the generated outline.

## Minimum and Maximum are useful on number fields

`docs/records.md` schema table: `min`, `max` are inclusive numeric bounds for
**number** fields. Live vault:

- `~/bob/movies.md` `year`: `min: 1888`, `max: 2100` (original release year,
  to tell remakes apart).
- `~/bob/subscriptions.md` `amount`: `min: 0` (one posted charge, tax included).

The Schema Card always paints six widgets on the field-edit stage: Use minimum,
Minimum, Unset minimum, Use maximum, Maximum, Unset maximum
(`242c-plugin-album-schema-edit.js` ~429–436), with no `field.kind === "number"`
guard. `schemaBuildStageOp` will `set` / `unset` min and max for whatever field
is open (`241y-plugin-album-schema-card.js` ~387–396). On Status that is dead
weight; a stray value would be a schema error (numbered is Choices-only; min/max
are number-only). Hide the widgets. Keep the option. Keep the amount/year tests.

Simplifying those six widgets on number fields is polish for a later pass.

## The decision strand

The task asks for a decisions memory strand so new type-specific fields are not
forgotten. That is the right kind of record. This research turn does **not**
write it (`sase_memory_write` authorizes memory writes from a user request, an
approved plan memory decision, or a bead — not from a research recommendation).

Recommended claim, for a later plan to author:

> A property-card species editor (`=`, including chips and gestures that editor
> owns) is the authoring surface for every authored type-specific field that
> already has a writer op. Identity and derived keys stay locked. Generic loose
> keys stay on `+`. A new type-specific field or field option ships in the same
> release as its writer, a capability when the key is vault-incompatible, the
> `=` control, tests, docs, and a glossary touch. YAML `y` remains the fallback
> until that writer exists.

That checklist is how descriptions shipped
(`decisions:album-fields-carry-descriptions`,
`decisions:album-choices-carry-descriptions`) and how numbered should finish.
It refuses a catch-all that would demand UI for `index_group_by` or `tracks:`
before those ops exist.

Cite in the strand: this report; Figure 1; `docs/props.md`;
`decisions:cabinets-absorb-catalogs-at-render-time`;
`decisions:album-tracks-are-stored-projections`;
`decisions:album-fields-carry-descriptions`.

## Recommended solution

**Build a narrow Schema Card change in bob-plugins. Then record the checklist
decision in a follow-up plan. Leave bob-cli alone.**

### Phase 1 — Schema Card (bob-plugins, then `bob plugins sync`)

1. **Capability gate.** Thread `album_track_numbers_v1` into the album header
   model next to `descriptionsCapable` / `fieldDescriptionsCapable` /
   `subtracksCapable` (`241u-plugin-album-header-model.js`). Hide every numbered
   control when the report omits the capability.
2. **Browse toggle `n`.** On a selected Choices field, add a hint-strip key `n`
   and an All-actions item, using `schemaToggleSelected("numbered")` the same
   way `!` and `s` already toggle required and suggest
   (`241y-plugin-album-schema-card.js`, `241ycb-plugin-album-schema-card-status.js`).
   Ignore `n` on non-Choices fields.
3. **Field-edit checkbox.** On the field stage, show “Number track sections”
   only for Choices fields when capable. The checkbox queues `field.set`
   `{ numbered: true }` or `unset: ["numbered"]`. After `field.add`, numbered
   is a second op — the envelope refuses `numbered` on add.
4. **Kind-gated bounds.** Paint Use/Minimum/Unset and Use/Maximum/Unset only
   when `field.kind === "number"`. Keep `schemaBuildStageOp` from emitting min
   or max for other kinds even if a stale draft holds values.
5. **Preview and copy.** Keep the existing track-rewrite preview when the
   numbered flag changes (`docs/records.md` `tracks[].rewrites`). Hint:
   “Numbers follow title order on this field unless it groups the walk.” On a
   `walk_by` field, say the outline order is the walk order.
6. **Tests.** Extend `scripts/test-ledger-tools-album-header.cjs`: numbered
   toggle on a Choices field writes `field.set` `{ numbered: true }`; numbered
   is absent from a number-field stage; min/max are absent from Status; amount
   still writes `{ default: 0, min: 0 }`; a host without
   `album_track_numbers_v1` shows no numbered control.
7. **Docs.** Schema Card keys and the `n` toggle in
   `docs/reference/plugins/albums.md`. Point `docs/records.md`'s enable-numbering
   steps at the Schema Card as well as YAML. Consult `sase/memory/docs.md` in
   the implementing plan. No `Cargo.toml` or `CHANGELOG.md` edits
   (`decisions:bob-cli-releases-ride-a-daily-train`).

### Phase 2 — Decision strand (separate plan, `/sase_memory_write`)

Author the checklist claim in [The decision strand](#the-decision-strand). One
glossary touch: Property Card's `=` sentence should name chips and gestures as
part of the species editor, so `n` and `§` count.

### Out of scope

- New bob-cli ops (`index_group_by`, `tracks:`, `noun` migration, `emoji`).
- Track Card numbered button or per-page `section_numbers` write-back.
- Deleting `min` / `max` from the schema.
- Auto-disabling numbered on status/category.
- `^record-to-record-links` cabinets.
- Diagnosing or repairing `^fix-missing-track-sect-nums` (Edited `anchor.md`
  and/or render). The YAML flag is already on.
- Hiding Default on `status` and collapsing six bound widgets (later polish).
- A 14-species YAML-key audit.

### Acceptance

- On `sase_blog_zettel`, Schema Card browse of Status or Section shows `n` and
  the current numbered state; toggling it previews track rewrites and saves
  through `field.set`.
- Field-edit of Status shows no Minimum / Maximum. Field-edit of
  `subscriptions` Charged (`amount`) still shows them and can set `min: 0`.
- Field-edit of a number field shows no numbered checkbox.
- Track Card `=` still opens this Schema Card at the track's field; no new
  Track Card control appears.
- A host without `album_track_numbers_v1` cannot write `numbered:` from the
  card.
- `+` still edits `created` and other loose keys. `y` still opens YAML.

This is a good idea at that scope. The property-card family already routes
species facts to `=`. Numbered is the one shipped CLI option the album editor
cannot yet author, and Minimum / Maximum are the one form region that lies
about being useful on Status. Close those two. Write the checklist so the next
option cannot lag the same way.

## Sources and method

Independent researcher `grk` in the 2026-12-09 property-card swarm. Vault,
bob-cli, linked bob-plugins, SASE decisions, and prior numbering research only.
No peer swarm reports (`__cdx`, `__cld`, `__mus`, `__gem`) were opened.

- Vault: `~/bob/bob.md` `^property-card` (created 2026-12-09, in progress);
  screenshot `~/bob/img/20261209_072028.png`; `~/bob/sase_blog_zettel.md`
  `numbered: true` on `status` and `section`; `~/bob/movies.md` year bounds;
  `~/bob/subscriptions.md` amount `min: 0`.
- bob-cli: `docs/props.md`, `docs/records.md` (schema table, `field.set` /
  `field.add`, numbered enable steps, update preview),
  `docs/reference/plugins/{property-editor,albums,record-card,track-card,prose-card}.md`,
  `src/native/props/roles.rs` (~264–269), `src/native/albums/update/{protocol,ops}.rs`,
  `CHANGELOG.md` 0.8.0 numbered entries.
- bob-plugins: `240f-plugin-property-card-species.js`,
  `248m-plugin-schema-double-equals.js`, `241u-plugin-album-header-model.js`,
  `241w-plugin-album-schema-model.js`, `241y-plugin-album-schema-card.js`,
  `241ycb-plugin-album-schema-card-status.js`,
  `241yi-plugin-album-schema-descriptions.js`,
  `242c-plugin-album-schema-edit.js`,
  `scripts/test-ledger-tools-album-header.cjs`.
- Decisions read this session: `decisions:album-fields-carry-descriptions`,
  `decisions:album-choices-carry-descriptions`,
  `decisions:album-tracks-are-stored-projections`,
  `decisions:album-subtracks-nest-by-choice-parent`,
  `decisions:album-editor-reorders-stay-among-siblings-structure-changes-are-explicit`,
  `decisions:cabinets-absorb-catalogs-at-render-time`,
  `decisions:vault-root-is-path-canonical`,
  `decisions:areas-hang-from-the-vault-root`,
  `decisions:bank-hub-is-path-canonical-never-area`. Roster scanned for further
  governing records. Glossary: Property Card, Cabinet, Album Card, Album Track,
  Album Subtrack.
- Prior research: `research:202612/track_section_numbering/track_section_numbering.md`
  (A6 no Track Card toggle; unordered-field numbering caution).
- Figures rendered this session with `@mermaid-js/mermaid-cli@12.0.0` under the
  Highlights PDF config (`securityLevel: strict`, DejaVu Sans, `useMaxWidth:
  false`) plus Puppeteer `--no-sandbox`.
