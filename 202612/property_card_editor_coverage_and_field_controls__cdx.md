# Property-card editors: complete access without universal mutability

Researcher: **cdx** · Date: **2026-12-09** · Target: `bob.md#^property-card`

This report was researched independently. No other report, transcript, summary, or finding from the current research swarm was consulted. This is a recommendation, not an implementation or an accepted architecture decision.

## Assessment

**The intent is good: pressing `=` should be a dependable way to configure a note's type-specific behavior. The literal requirement that every field be editable is too broad.** Some fields are generated, some mirror an authoritative task, and others encode identities whose modification requires a migration. Making these ordinary inputs would violate existing contracts.

I recommend completing the existing editors, rather than building a new universal property editor. Define completeness as **every supported type-specific setting has an accessible control, an explicit route to its owning operation, or an explained read-only/migration boundary**. Include settings that have not yet been written to YAML. Preserve the separate generic `+` editor for arbitrary properties.

Two immediate conclusions are well supported:

- Add album field `numbered` to the existing `=` editor. The backend already supports its validation, preview, guarded update, and inverse operations.
- Keep numeric Minimum and Maximum. Both numeric fields in the current vault use bounds. Remove those controls from nonnumeric field editors; make them compact and conditional for numbers.

The larger task should not be considered complete after these two changes. There are other access gaps, notably album index settings, and the project needs a coverage check so future features cannot silently omit their editing surface.

## What the task actually requests

A read-only `bob query` against `bob.md` returned this task:

> Every field (or sub-field) specific to a bob type that has a property card should support editing that field from that property card's editor (triggered w/ the `=` keymap).

Its actionable children request:

1. `numbered` support in the album card.
2. A new decisions memory strand to preserve the rule for future type-specific fields.
3. Removal of Minimum/Maximum properties unless they are truly useful.

The third child references `img/20261209_072028.png`. I did not inspect that image or run a live Obsidian UI session. The control-visibility finding below comes directly from the current DOM-building code, not an interpretation of the screenshot.

I inspected bob-cli at `e26c249b36cc40999c35a16d48a8cf69ffcd7b96` and bob-plugins at `7209b9eb4710f24b5b0072042eabf1ce60564f76`. Read-only vault reports and dry runs used installed `bob 0.8.0`; the report advertised `album_track_numbers_v1`. Version-specific source findings and installed-command observations are distinguished below.

## Evidence that changes the implementation choice

### 1. This is a completion problem in an existing architecture

The current system already separates:

- **Property cards:** title-slot views and property cabinets.
- **Species editors (`=`):** album schema, record values, temporal intentions, Area/Project settings, Bank Setup, Reference settings, and simpler note-specific entry points.
- **Generic Property Editor (`+`):** loose properties and routes to owners.
- **Authoritative writers:** `bob props update`, `bob albums update`, `bob records update`, and other domain operations.

The generic editor already consumes ownership, reasons, source positions, and fingerprints. Area/Project/Reference contracts already describe settings, controls, declared/effective values, availability, and owner routes. There is no need to replace that machinery with a second validation system. [Code: property ownership](https://github.com/bobs-org/bob-cli/blob/e26c249b36cc40999c35a16d48a8cf69ffcd7b96/src/native/props/roles.rs), [setting reports](https://github.com/bobs-org/bob-cli/blob/e26c249b36cc40999c35a16d48a8cf69ffcd7b96/src/native/props/contract/read.rs), [Property Editor reference](https://github.com/bobs-org/bob-cli/blob/e26c249b36cc40999c35a16d48a8cf69ffcd7b96/docs/reference/plugins/property-editor.md).

Native Obsidian properties are not a complete substitute: its current help explicitly lists nested properties as unsupported in the native editor. That matters for `record.fields.<field>` and nested choice definitions. Bob's existing specialized controls are justified here. [Obsidian Properties](https://obsidian.md/help/properties).

### 2. `numbered` is implemented below the editor

The Rust field schema recognizes `numbered`, permits it only for Choices, and distinguishes absent, `false`, and `true`. Both single-value and list Choices support it. `field.set` can set and unset it; inverse operations restore its prior state. The backend already tests these cases and track consequences. `field.add` deliberately does **not** accept `numbered`; creating a field and editing its settings are separate supported steps. [Schema](https://github.com/bobs-org/bob-cli/blob/e26c249b36cc40999c35a16d48a8cf69ffcd7b96/src/native/records/schema.rs#L1396), [operations](https://github.com/bobs-org/bob-cli/blob/e26c249b36cc40999c35a16d48a8cf69ffcd7b96/src/native/albums/update/ops.rs#L1009), [protocol test](https://github.com/bobs-org/bob-cli/blob/e26c249b36cc40999c35a16d48a8cf69ffcd7b96/src/native/albums/update/protocol.rs#L1404).

The plugin already displays a `numbered` flag, but its field-edit stage and operation builder do not offer or submit it. This is a missing editing path, not a missing storage feature. [Display model](https://github.com/bobs-org/bob-plugins/blob/7209b9eb4710f24b5b0072042eabf1ce60564f76/plugins/bob-ledger-tools/src/241w-plugin-album-schema-model.js#L48), [stage controls](https://github.com/bobs-org/bob-plugins/blob/7209b9eb4710f24b5b0072042eabf1ce60564f76/plugins/bob-ledger-tools/src/242c-plugin-album-schema-edit.js#L385), [draft/operation builder](https://github.com/bobs-org/bob-plugins/blob/7209b9eb4710f24b5b0072042eabf1ce60564f76/plugins/bob-ledger-tools/src/241y-plugin-album-schema-card.js#L352).

There is a subtle prerequisite: `albumHeaderFieldModel` normalizes `numbered` to `field?.numbered === true`. A small Node experiment against that function confirmed that absent and explicit `false` both become `false`, with no presence flag. That is sufficient for display but insufficient for an editor that offers Reset and preserves untouched declarations. Add authored-presence information to the editing model; do not infer it from the normalized Boolean. [Normalization](https://github.com/bobs-org/bob-plugins/blob/7209b9eb4710f24b5b0072042eabf1ce60564f76/plugins/bob-ledger-tools/src/241u-plugin-album-header-model.js#L169).

### 3. Minimum/Maximum are useful, but the form shows them in the wrong places

The current field-stage builder renders six bound-related elements for **every** existing field: Use minimum, Minimum, Unset minimum, Use maximum, Maximum, Unset maximum. It does not condition them on `field.kind`. Meanwhile Rust rejects bounds on every kind except Number. The form therefore invites requests the writer necessarily refuses. The same stage also exposes a default control generically, although the schema forbids defaults on `status`; that applicability rule belongs in the same audit. [Stage builder](https://github.com/bobs-org/bob-plugins/blob/7209b9eb4710f24b5b0072042eabf1ce60564f76/plugins/bob-ledger-tools/src/242c-plugin-album-schema-edit.js#L416), [schema validation](https://github.com/bobs-org/bob-cli/blob/e26c249b36cc40999c35a16d48a8cf69ffcd7b96/src/native/records/schema.rs#L1438).

A read-only `bob albums list -f json` inventory found:

| Observation | Current vault result |
| --- | --- |
| Albums | 8 |
| Declared fields | 44 |
| Field kinds | 17 Choices, 12 Text, 7 Date, 6 URL, 2 Number |
| `movies.year` | Minimum 1888, Maximum 2100 |
| `subscriptions.amount` | Minimum 0, no maximum |
| Authored numbering | `sase_blog_zettel.status: true`; `sase_blog_zettel.section: true` |

Thus **42 of 44 fields cannot use the bounds currently shown in their edit form**, while **both actual numeric fields do use them**. This is stronger evidence for conditional presentation than for feature removal. These are a point-in-time inventory, not usage-frequency telemetry; they do not prove either bound is frequently edited.

The movie-year ceiling is a schema choice that could eventually need adjustment. That is an argument for keeping the control available, not hard-coding the current range or deleting the feature.

### 4. The existing writer was verified with dry runs

All three calls below used `bob albums update --dry-run --format json --input -`, with each album's current `schema_fingerprint`. Nothing was applied.

| Proposed edit | Observed result |
| --- | --- |
| Set `sase_blog_zettel.section.numbered` to `false` | Success; 74 filled records, 0 newly invalid; preview lists 15 track-page rewrites and no moves. |
| Set `movies.year.min` to 1889 | Success; 2 filled records, 0 newly invalid; 13 records scanned. |
| Set `eat.location.min` to 0 | Refused, exit 2, `invalid_bounds`: bounds are valid only for Number fields. |

The first result is a **consequence preview**, not proof those pages are rewritten by the schema update. The existing contract keeps `bob albums sync` as the sole writer of stored Track pages. Schema save and track refresh must remain distinct truthful states in the UI. [Writer dry-run contract](https://github.com/bobs-org/bob-cli/blob/e26c249b36cc40999c35a16d48a8cf69ffcd7b96/src/native/albums/update/run.rs#L1), [track consequences and ownership](https://github.com/bobs-org/bob-cli/blob/e26c249b36cc40999c35a16d48a8cf69ffcd7b96/docs/records.md#updating-an-album-schema).

## Critique of the blanket requirement

### “Every field” conflates four different operations

A field being visible on a card does not make it directly authored there:

| Category | Examples | Correct experience from `=` |
| --- | --- | --- |
| Ordinary authored setting | Album numbering; numeric bounds; summary | Typed edit with preview, save, and reset where supported. |
| Owned by another operation | Reference parent; project lifecycle | Navigate to the owner action, preserving its consequences and safeguards. |
| Derived/generated value | Track properties; period parents; imported provenance | Explain ownership and offer the relevant source/refresh action, when one exists. |
| Identity or migration boundary | Album noun; stored field/choice keys; Bank account identity | Explain the restriction. A migration needs a separate design; a text input is not a substitute. |

For example, a reference's parent is projected from its reading-task residence. Editing the YAML scalar alone is not a valid reparent. The current plugin already routes the Reference editor's Lives under row to the shared `bob ref reparent` picker when its capability is available. Preserve that route. [Current routing](https://github.com/bobs-org/bob-plugins/blob/7209b9eb4710f24b5b0072042eabf1ce60564f76/plugins/bob-ledger-tools/src/249v-plugin-ref-note-card-editor-routing.js#L72).

Bank Setup also deliberately refuses changes to existing account aliases, kinds, starts, and defaults because they affect historical attribution and journal identity. “Every subfield editable” must not erase those refusals. [Bank update contract](https://github.com/bobs-org/bob-cli/blob/e26c249b36cc40999c35a16d48a8cf69ffcd7b96/docs/bank.md#bob-bank-config-update).

### Complete access does not require one enormous form

A user should not have to memorize YAML names, infer missing fields, or leave the editor for routine settings. But showing every advanced, invalid, and managed value as a peer increases the work of finding the useful ones.

Keep common fields visible; show kind-specific controls only where applicable; disclose infrequent options in a named section. Already-set options and validation problems should stay discoverable even when that section is collapsed. This follows progressive disclosure: defer secondary options without removing access. [Nielsen Norman Group](https://www.nngroup.com/articles/progressive-disclosure/).

A delegation counts as coverage only if it is explicit, targets the right setting, works by keyboard, and preserves a clear return path. A generic “edit YAML” link does **not** count as completion for an ordinary supported setting. YAML remains a repair escape hatch.

### A memory rule alone will not stop this recurring

The current code already has the new backend field and a display test asserting a read-only `numbered` pill. An editing omission can survive a successful parser/rendering change. A decision record helps future agents understand the policy, but executable coverage is what will catch the next missing control.

Do not turn this into a universal schema-to-form framework merely to enforce coverage. The existing editors encode meaningful workflows—choice hierarchy, task routing, inheritance, bank history—that a generic JSON tree would lose.

## Requirements I would change explicitly

| Original direction | Recommended adjustment | Reason |
| --- | --- | --- |
| Every field/subfield is editable | Every supported type-specific path is accounted for as editable, delegated, derived/read-only, or migration-required. | Preserves actual ownership and identity contracts. |
| Everything lives in that card's own editor | `=` is the entry point; shared stages and precise owner handoffs are allowed. | Reuses working editors without forcing one giant modal. |
| Add `numbered` | Add a Choices-only control, authored-presence handling, capability gating, preview, undo, and truthful refresh feedback. | Storage support already exists; lifecycle and fidelity are the remaining work. |
| Remove Minimum/Maximum unless useful | Keep them for Number fields, hide them elsewhere, and simplify their presentation. | Both current numeric fields already use bounds. |
| Cover fields already in YAML | Include supported absent settings as add/override rows, with their effective defaults. | Otherwise users still need YAML knowledge to discover features. |
| Add a permanent decision | Record the revised ownership-aware rule after adoption, backed by a coverage check. | An unconditional mutability rule would contradict accepted decisions. |
| Finish once the obvious control is present | Close the task only after the supported card-family inventory has routes or explicit justified exceptions. | `numbered` is a useful first slice, not proof of completeness. |

These are recommended changes to the requested scope and acceptance criteria; none has been silently implemented or recorded as an accepted decision.

## Recommended implementation design

### A. Repair the album field editor first

For Choices, add **Number headings on track pages** with a short explanation: it numbers generated subtrack sections and record headings; it does not number the record's own body headings. Do not label it merely “Numbered” without explaining the target.

Use an ordinary checkbox plus **Reset to default (off)** rather than a custom three-state widget. Internally retain all three authored states:

| User action | Desired operation |
| --- | --- |
| Open/cancel, or change an unrelated label | No `numbered` operation; retain absent/false/true exactly. |
| Turn numbering on | `field.set`, `set: {numbered: true}`. |
| Turn numbering off | `field.set`, `set: {numbered: false}`. |
| Reset | `field.set`, `unset: ["numbered"]`. |

Keep the raw authored value or a presence flag separately from the effective value. On an old Bob without `album_track_numbers_v1`, show an explanation rather than emitting an unsupported update. On a Choices field excluded by the album's `tracks` selection, explain that numbering has no current generated-page effect; do not enable tracks silently. New-field creation can remain add-then-edit initially, because `field.add` does not take this option.

For Number fields, replace the duplicated switches/buttons with a compact **Allowed range** section containing Lower bound and Upper bound. Each bound is independently optional; show “No lower limit”/“No upper limit” when absent. Expand it when a bound exists or a validation error points there. Explicit clearing maps to `unset`; zero must remain a valid value. Validate finite numbers and `lower ≤ upper`, then let Bob perform authoritative validation and report newly invalid records.

For other kinds, omit the range controls and any generated bound operations. Hide or explain other inapplicable settings, including `status` defaults. This is conditional presentation, not deletion of YAML support.

Do not clamp existing records or silently remove a bound when another control changes. Show consequences for changes that invalidate existing values. Retain accessible labels and validation feedback; client-side checks supplement the writer. [W3C form validation guidance](https://www.w3.org/WAI/tutorials/forms/validation/).

### B. Add a small coverage inventory, not another write engine

Create a machine-readable inventory of supported type-specific paths. A conceptual entry could be:

```json
{
  "path": "record.fields.*.numbered",
  "note_kind": "album",
  "classification": "editable",
  "applicability": "choices",
  "owner": "albums.update",
  "operation": "field.set",
  "capability": "album_track_numbers_v1",
  "editor_route": "album-field-numbering"
}
```

This is an illustrative proposed structure, not an existing protocol. Start with test/build-time metadata and existing settings contracts. Only expose additional runtime descriptors if a concrete UI needs them. Keep semantic validation in Bob and interaction details in the plugin.

The inventory should cover recognized configuration keys, not arbitrary imported YAML or every internal JSON response field. Include nested maps with wildcard paths, creation-only fields, reset behavior, capability requirements, and a substantive reason for each exception.

Tests should compare that inventory against the authoritative parser/setting key lists and exercise representative routes. A new supported field should fail the coverage check until it has an editor route or an explicit justified disposition. Do not merely snapshot the current UI or compare two manually copied lists: the parser's accepted surface and writer operations must participate. Expand this per domain; do not block the immediate album repair on refactoring every parser.

Unknown fields from a newer backend must survive older clients unchanged. They should never be deleted because an older form reserialized only the keys it knew.

### C. Use the existing dispatch and guarded sessions

Preserve `=` for the note-specific editor and `+` for the generic editor. Put note settings and album schema settings into clearly labeled groups, with focusable routes to existing controls. A minimal extension is preferable to renaming or replacing all editors.

For every newly exposed write path, reuse the current sequence:

1. Read its current report and ownership/capability evidence.
2. Draft a narrow domain operation, retaining the user's current text.
3. Preview that exact draft and surface consequences.
4. Apply only the matching successful preview with its fingerprint.
5. Refresh from the confirmed result and retain inverse operations for Undo.
6. On stale data, failure, or uncertain apply status, preserve the draft and use the existing recovery path.

Opening a card or editor must remain read-only. Do not bypass these writers with direct Obsidian frontmatter mutation. Do not replay a mutation merely because post-save sync failed. The existing album update helper explicitly makes saved-local recovery run `bob vault-sync` only. [Update helper](https://github.com/bobs-org/bob-plugins/blob/7209b9eb4710f24b5b0072042eabf1ce60564f76/plugins/bob-ledger-tools/src/241z-plugin-album-update.js#L1).

Track refresh still uses `bob albums sync`, following the existing guarded/lazy refresh lifecycle. After a numbering save, communicate that the schema is saved and generated pages may need refresh; do not claim the preview's page list has already been written.

## Scope audit: where to look beyond `numbered`

This is a source-backed starting inventory, **not a claim of exhaustive runtime coverage**. The implementation should turn it into the checked coverage ledger described above.

| Family | Existing editing path | Required audit or explicit boundary |
| --- | --- | --- |
| Album schema | Album details; field/choice add/edit; required/suggest toggles; descriptions; parent/reorder gestures; defaults/bounds; walk grouping | Add numbering. Check set/reset parity for every mutable subfield. Existing field keys, kinds, list shape, record noun, and legacy patterns have explicit writer restrictions. |
| Album presentation/settings | Several top-level properties are loose or protected; `=` primarily edits the nested schema | Account for `summary`, `emoji`, title/home restrictions, `index_by`, `index_group_by`, `index_facets`, and `tracks`. Provide typed routes and defaults, not a raw map dump. |
| Record | `=` edits values from its album schema | Verify every supported value kind, list, missing value, and unset route; parent/type and schema changes belong to their owners. |
| Day/week/quarter/year/all-time | Intentions, summary, reflection editor | Keep provenance/digest fields and derived hierarchy read-only. Summary edits must preserve the writer's provenance rules and inverse semantics. |
| Area and Project | Typed settings contract with declared/effective values | Reuse it. Project lifecycle, goal, schedule, and prerequisites route to `^prj`/Task Card; do not create competing frontmatter inputs. |
| Reference | Typed metadata editor plus owner routes | Keep reading-task routing, real reparent, and rename operations. Importer/Highlights bookkeeping remains managed. |
| Notebook and Root | `=` focuses summary in the generic editor | Audit absent authored settings and navigation to all supported properties. Root identity remains its path; do not invent a mutable note type/home. |
| Prose | `=` focuses title; summary action; section-numbering chip | Make type-specific options discoverable from `=` even when absent. `section_numbers` defaults **on**, unlike album field `numbered`, which defaults off. |
| Bank | Bank Setup for categories/accounts/rules/staleness | Check nested route coverage while retaining explicit account migration and in-use restrictions. |
| Track | `=` routes to the owning album schema | All generated properties stay locked; offer the source edit/refresh route. This is correct coverage, not a missing editor. |

A concrete additional gap is already documented: `index_group_by` requires a YAML edit because the album writer has no operation for it. The current ops also treat `tracks` selection as unchanged input. These are ordinary configuration features worth bringing under a guarded settings route; they are broader backend work than adding the numbering control. Their absence should not be hidden behind a generic “advanced YAML” exemption. [Album editor reference](https://github.com/bobs-org/bob-cli/blob/e26c249b36cc40999c35a16d48a8cf69ffcd7b96/docs/reference/plugins/albums.md#L105), [album operation inputs](https://github.com/bobs-org/bob-cli/blob/e26c249b36cc40999c35a16d48a8cf69ffcd7b96/src/native/albums/update/ops.rs#L127).

For those settings, extend the existing domain contract narrowly, including appropriate index/track consequences and undo, rather than teaching a new UI to write YAML directly. Keep collection reparenting, noun/key renaming, and list-shape migration out of a routine field editor unless a dedicated migration contract is separately designed.

## Delivery order and completion evidence

**First slice — album repair.** Add numbering and authored-state preservation; show ranges only for Number; keep existing validators, preview, undo, and capabilities. This should largely be bob-plugins work because the relevant Rust operations exist. Backend changes are justified only if verification reveals a missing report or contract fact.

**Second slice — finish the inventory and real gaps.** Enumerate every supported card type and nested path. Complete album presentation/index routes and absent-setting discovery; reuse existing shared controls elsewhere. Explicitly classify generated and migration-only fields. Do not report the full task done while ordinary authored settings still have only YAML routes.

**Third slice — keep coverage from regressing.** Land the cross-layer coverage tests, document the editing contract, and record the accepted ownership-aware policy in one concise decisions strand. The memory request in the original task is sensible, but acceptance should apply to the revised wording rather than the blanket statement.

Suggested decision wording, **proposed only**:

> Every supported type-specific setting on a note with a Property Card is discoverable through its `=` editor, including absent settings. User-authored settings use typed controls or explicit owner routes. Generated fields remain read-only, and identity changes require their migration operation. New supported settings include editing coverage or a documented disposition in the same change. Controls appear only where their settings apply; writers own validation, effects, and undo.

Concrete verification should include:

- Choices with numbering absent/false/true; opening and unrelated saves preserve each state; on/off/reset and undo work, including list Choices.
- Old capability reports: no unsupported op, no optimistic claim of success.
- Nonnumber fields: no bound controls or bound ops. Number fields: absent/zero/negative/decimal bounds, one-sided limits, reversed bounds, nonfinite input, and existing invalid records.
- `status` cannot acquire a default through the form.
- A new parser-recognized field without an inventory entry fails the coverage check; an entry without a working route also fails.
- Owner routes reach the correct setting and never write derived fields. Cover generated Tracks, project lifecycle, reference reparent, and Bank identities.
- Stale fingerprint, superseded preview, cancel, undo, and saved-local sync failure retain existing behavior.
- In real Obsidian, keyboard-only access, `Esc`/`q`/`Ctrl+[` layering, focus/caret through previews, narrow panes and 200% zoom, missing optional fields, Source fallback, and plugin unload.
- Numbering save followed by the authorized track-refresh path changes only the expected generated pages; edited/held pages retain existing protection.

For the first slice, use the existing album editor and writer harnesses plus targeted UI acceptance. Follow the plugin repo's fragment build, dependency, test, and `bob plugins sync` workflow when implementing. The cross-family completion work needs its own representative integration checks, not a claim that one album unit test covers every card.

## Governing decisions and research limits

The recommendation preserves these audited decisions:

- `decisions:album-tracks-are-stored-projections`: Tracks are read-only projections with one writer.
- `decisions:cabinets-absorb-catalogs-at-render-time`: presentation must preserve stored catalogs and restore native content when ownership fails.
- `decisions:album-fields-carry-descriptions`: new fields retain the required description contract.
- `decisions:album-editor-reorders-stay-among-siblings-structure-changes-are-explicit`: hierarchy changes keep their separate explicit gestures and previews.
- `decisions:reference-parent-is-projected-eagerly`: reference home changes use the residence operation, not an isolated scalar edit.
- `decisions:q-and-ctrl-bracket-mirror-esc`: new stages preserve the established one-layer back-out behavior.
- `decisions:tree-notes-walk-sibling-rings` and `decisions:prose-notes-are-owned-prose`: editor additions do not rewrite derived navigation or authored prose.

No Bob vault notes, plugin source, CLI source, or decision memory were changed during this research. I ran read-only reports, three read-only update previews, and the small pure-model experiment; I did not run the full test suite, deploy plugins, validate live Obsidian layout, or audit every cross-family subfield. The current numeric-bound usage is direct evidence; projected UX improvements and delivery ordering are engineering recommendations, not measured usability results. External references establish native-editor limitations and general form design principles, not proof of Bob-specific usability.

## Recommended solution

**Proceed, with the requirement changed from universal editability to complete, ownership-aware access through `=`.** First add the existing backend's `numbered` operation to the album editor, preserving absent/false/true and preview/undo behavior. Keep Minimum/Maximum, restrict them to Number fields, and simplify their controls. Then complete the remaining ordinary settings routes against an explicit per-type inventory, including absent settings and album index configuration. Preserve generated values and migration boundaries as explained exceptions, and enforce the accepted rule with coverage tests plus one concise decision record.

This addresses the concrete friction without creating another editor framework, weakening the writers, or turning every internal property into a user-facing input.
