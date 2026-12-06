# Subtracks in the property card editor: finish the authoring experience

Independent research by **cdx**, 2026-12-06. No other report, transcript, or findings from this swarm were consulted.

**Decision in brief**

Yes, this is a good feature, but the implementation should start from a corrected premise: **subtrack reparenting already exists in the current album Schema Card; creating a subtrack directly does not.** The opportunity is to make the hierarchy discoverable and support creation beneath a chosen parent in one save.

I recommend extending the album schema editor with **Add subtrack**, a visible **Parent** control in choice creation/editing, and a clearer nested outline. Keep the generic Property Editor as a route into that owner editor. Reuse the existing choice-parent model, guarded updates, descriptions, preview, and undo. Do not introduce another hierarchy or make generated track pages editable.

This is source-level research, not a diagnosis of Bryan's installed Obsidian build. The deployed plugin/binary versions and live interaction were not inspected. A deployment mismatch remains one possible explanation for the apparent absence; hidden affordances and the missing create-with-parent form are directly supported by the source.

**What exists, with evidence**

Inspected revisions: bob-cli `b0cf3efb4d90c7e80c40e5242dc39f79298e17ee`; bob-plugins `2c386ec21a5c93da6c3fe75723ee7b52e55bd622`. Source links below pin those revisions.

| Surface or contract | Current behavior | Implication |
| --- | --- | --- |
| Generic Property Editor, normally `+` | Album-owned properties route to the album editor; `record` is not flattened into arbitrary YAML rows. | Improve routing, not duplicate schema ownership. [Documentation](https://github.com/bobs-org/bob-cli/blob/b0cf3efb4d90c7e80c40e5242dc39f79298e17ee/docs/reference/plugins/property-editor.md) |
| Album Schema Card, normally `=` on an album | A selected single-value choice exposes **Parent** in All actions and `p` in contextual hints. The picker excludes self/descendants, offers **No parent**, and queues `choice.set` with `set.parent`. | Reparenting is already implemented. [Parent picker](https://github.com/bobs-org/bob-plugins/blob/2c386ec21a5c93da6c3fe75723ee7b52e55bd622/plugins/bob-ledger-tools/src/241yh-plugin-album-schema-parent.js#L106) |
| Nested choice display | Choices use outline preorder and depth metadata. Nested fields switch from wrapping chips to an indented vertical presentation. | Refine an existing representation. [Model](https://github.com/bobs-org/bob-plugins/blob/2c386ec21a5c93da6c3fe75723ee7b52e55bd622/plugins/bob-ledger-tools/src/241w-plugin-album-schema-model.js#L80), [styles](https://github.com/bobs-org/bob-plugins/blob/2c386ec21a5c93da6c3fe75723ee7b52e55bd622/plugins/bob-ledger-tools/styles.css#L10921) |
| Add/Edit Choice form | Label, emoji, and capability-gated description exist. The add builder supplies field, label, position, and optional emoji; the description extension supplies description. No parent control appears in the form. | New children require adding a root and then reparenting it. [Form](https://github.com/bobs-org/bob-plugins/blob/2c386ec21a5c93da6c3fe75723ee7b52e55bd622/plugins/bob-ledger-tools/src/242c-plugin-album-schema-edit.js#L509), [builder](https://github.com/bobs-org/bob-plugins/blob/2c386ec21a5c93da6c3fe75723ee7b52e55bd622/plugins/bob-ledger-tools/src/241y-plugin-album-schema-card.js#L435) |
| CLI schema writer | `choice.add` accepts `parent`; `choice.set` sets or clears it. Validation rejects unknown/self/descendant parents, list-field parents, and excessive subtree depth. | Direct creation needs no new CLI operation or format. [Add implementation](https://github.com/bobs-org/bob-cli/blob/b0cf3efb4d90c7e80c40e5242dc39f79298e17ee/src/native/albums/update/ops.rs#L1620), [validation](https://github.com/bobs-org/bob-cli/blob/b0cf3efb4d90c7e80c40e5242dc39f79298e17ee/src/native/albums/update/ops.rs#L2816) |
| Capabilities | The album report advertises `album_subtracks_v1` and description capabilities. | Gate new parent-writing controls on the actual binary's capability. [Report](https://github.com/bobs-org/bob-cli/blob/b0cf3efb4d90c7e80c40e5242dc39f79298e17ee/src/native/albums/report.rs#L300) |
| Track generation | The integration fixture reparents, explicitly syncs albums, then verifies the nested path. | Schema saved and track pages refreshed are distinct states. [Integration fixture](https://github.com/bobs-org/bob-plugins/blob/2c386ec21a5c93da6c3fe75723ee7b52e55bd622/scripts/obsidian-album-schema-writer-e2e.cjs#L575) |

Verification performed: `npm ci --ignore-scripts --no-audit --no-fund`; `npm run build:check`; and `node --test` on `test-ledger-tools-choice-pickers.cjs`, `test-ledger-tools-album-schema-place-drag.cjs`, and `test-ledger-tools-album-entrypoints.cjs`. **Build consistency passed; all 36 tests passed.** These tests use doubles, not live Obsidian. I did not run the full Rust suite or the cited integration fixture. No application source was changed.

**The model to preserve**

Audited memory reads established the governing decisions: `decisions:album-subtracks-nest-by-choice-parent`, `decisions:album-tracks-are-stored-projections`, `decisions:album-choices-carry-descriptions`, and `decisions:album-fields-carry-descriptions`. Glossary reads covered Album Subtrack, Album Track, and Property Card.

A subtrack is a choice in a **single-value Choices field** whose parent is another choice in that same field. It is not a sub-album, another field, or a folder of records. The relationship can recurse:

```yaml
record:
  fields:
    section:
      description: Where this topic belongs in the handbook.
      values:
        foundations:
          label: Foundations
          description: The concepts on which the handbook builds.
        macros:
          label: Macros
          description: Reusable expansions within those foundations.
          parent: foundations
```

A record still stores `section: macros`. Its generated track page becomes `<album>/tracks/section/foundations/macros.md`. Parent chapters include their own records and descendant chapters. Choice keys remain identity; labels and emoji are presentation. The existing maximum depth is **16 edges from a root at depth 0**, not a three-level product limit. [Outline implementation](https://github.com/bobs-org/bob-cli/blob/b0cf3efb4d90c7e80c40e5242dc39f79298e17ee/src/native/records/choice_outline.rs#L14)

Reparenting preserves classification values, but do not advertise it as “no record files change.” The planner can replan managed record-walk content when affected. Authored content and classification identity should remain intact. [Update planner](https://github.com/bobs-org/bob-cli/blob/b0cf3efb4d90c7e80c40e5242dc39f79298e17ee/src/native/albums/update/plan.rs#L349)

**Critique and explicit requirement adjustments**

There is no detailed implementation plan in the request to review; this critiques the proposed feature and scope.

The idea is sound: normal editing should expose a structure already shared by tracks, indexes, walks, and editions. One-save child creation avoids an intermediate root choice that could be synced before the next edit. But easy reparenting also makes substantial changes easier to trigger: descendant paths, chapter contents, and navigation can change. A tiny indentation gesture alone is insufficient feedback. Routine creation of an empty child, conversely, should not require multiple warning dialogs.

I would adjust the requirements as follows:

1. **Finish and expose existing support.** Preserve `p` and add direct creation. Verify installed capabilities when reproducing the user's experience before claiming that their build has this implementation.
2. **Use the album Schema Card as the owner.** Generic properties route there. A record picker selects a category; it should not silently reorganize the album. Track Cards may launch the editor but must not write their generated `parent` property.
3. **Parent belongs in the creation draft.** Add subtrack produces one `choice.add` with `parent`, one preview, and one undo item.
4. **Retain recursive nesting and current limits.** Encourage shallow outlines through legibility, without imposing a new two- or three-level restriction.
5. **Include compatibility, consequences, and recovery from the start.** These make the feature reliable; reuse existing mechanisms.
6. **Defer drag-to-reparent, bulk outline editing, cascading deletion, and migrations.** They are unnecessary for this gap and substantially increase ambiguity. Flat choice fields should retain their compact presentation.

**Alternatives**

| Approach | Assessment |
| --- | --- |
| Only document `p` | Useful immediate guidance, but direct creation remains missing. |
| Only add a Parent dropdown | Small improvement, but users looking for “subtrack” may still miss it. Pair it with an explicit action. |
| Separate Tracks editor | Duplicates schema ownership and becomes confusing for disabled tracks or several choice fields. Reject. |
| Drag-first tree | Visually appealing, but nesting versus ordering is ambiguous and keyboard/touch equivalents add substantial work. Defer. |
| Extend the Schema Card | Best fit: exposes creation and structure while retaining the model and safeguards. Recommend. |

**Proposed interaction**

Keep the existing album card, field headings, emoji slot, descriptions, and accent. For a selected single-value choice, expose **Add subtrack** in its contextual actions and All actions, and inside the choice edit stage. Keep `p` as the expert shortcut for changing Parent. Do not invent another single-letter binding before auditing the current keymap.

Use **Parent** as the form label and **Top level** for the empty value. Help text: “Choosing a parent makes this choice a subtrack.” If track pages are disabled for that field, call the action **Add child choice** and explain that the choice hierarchy still applies while track pages are off. Never turn tracks on as an invisible side effect. All non-list Choices fields are eligible, not just the current walk/index grouping field.

Creation should work like this:

- Field-level **Add choice** starts at Top level; **Add subtrack** on a choice preselects that choice as Parent. Both open the same form.
- Focus Label. Keep emoji and the required one-sentence Description familiar. Show the parent's breadcrumb persistently, not only through indentation.
- Append new children after existing children by default. Appending to declaration order already gives a new last sibling in the computed outline. Omit arbitrary placement controls for parented additions until their source-order mapping is verified.
- Show an outline row marked **Draft** while typing. It is presentation state; cancel writes nothing.
- Preview the complete operation, including parent and description. Save applies only that exact successful revision. Then reveal and focus the new choice.

Add Parent to ordinary choice editing too. Selecting a different parent updates that draft without losing label, emoji, or description. The `p` shortcut opens the same control directly. Candidate selection is not a vault write; Save commits after preview. Escape closes the picker first, then cancels the stage according to existing conventions.

The picker should offer Top level followed by eligible same-field choices. Search labels, keys, and ancestor labels. Filtered results need breadcrumbs because hidden ancestors make indentation alone ambiguous. Show the current parent, exclude self/descendants, and exclude or explain destinations that exceed the subtree depth limit. Bob remains authoritative. Invalid existing outlines show diagnostics and source-repair access rather than silently masquerading as healthy flat choices.

Deleting a parent stays blocked while children exist. Do not delete descendants or promote them automatically. Reparenting a branch changes only the chosen choice's parent; its descendants stay attached. Choosing Top level clears that parent and keeps the branch. Parent choices remain valid record values, not unselectable folders.

**Visual direction**

Use a quiet outline within the existing card, rather than another file-manager window. Flat fields retain chips. Nested fields use aligned rows, restrained indentation guides, existing emoji, readable labels, and muted metadata. Selection uses the album accent plus a visible focus outline. Avoid a separate colored card around every child.

Proposed composition, not an implemented screenshot; counts below are illustrative direct assignments:

```text
  ALBUM · Handbook
  Schema

  1  Section                         Choices · Walks records
     Where this topic belongs in the handbook.

     ▾ Foundations                              3 direct
       │  Macros                                8 direct    ⋯
       │  CLI                                   5 direct
     ▸ Practice                                 2 direct

     Selected: Macros
     Foundations › Macros
     [Edit]   [Add subtrack]   [Parent…]

     + Add top-level choice
```

```text
  Add subtrack
  Section › Foundations

  [emoji]  Label         [Macros                         ]
           Description   [Reusable expansions within    ]
                         [those foundations.             ]
           Parent        [Foundations                  ▾]

  Preview
  Foundations
    └ Macros · Draft

  [Cancel]                                      [Save ↵]
```

Descriptions deserve room in editing and classification, but repeating every description in the browsing outline makes large schemas hard to scan. Show the selected description or retain the existing accessible description affordance for unselected choices. Do not quietly change direct-use counts into descendant totals: a parent can have zero direct records but substantial chapter content.

Optional branch disclosures can help larger outlines; initially keep branches expanded. Fold state belongs to session/choice identity, never YAML or generated paths. Search and post-save reveal expose the target. At 375 px, wrap descriptions/breadcrumbs, keep Save reachable, and cap visual indentation so a valid deep branch cannot consume the pane; preserve full ancestry in accessible text and the selected breadcrumb.

Use theme tokens and the album accent. Approximately 16 px indentation and 36–40 px row rhythm are design starting points to validate, not invariants. Make touch targets comfortably larger and avoid tiny chevrons as the sole action. WCAG's minimum target-size criterion is 24 × 24 CSS pixels with exceptions; larger controls are a deliberate usability choice here. [W3C target-size guidance](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)

Prefer semantic nested lists, ordinary action buttons, and disclosure controls for the browsing form. Visual nesting does not require `role="tree"`, which brings its own directional-key and focus model. If choosing that role, implement it fully. Disclosures expose expanded state and respond to Enter/Space. [W3C Tree View pattern](https://www.w3.org/WAI/ARIA/apg/patterns/treeview/), [Disclosure pattern](https://www.w3.org/WAI/ARIA/apg/patterns/disclosure/)

For the parent selector, verify Up/Down, Home/End, focus restoration, selected-state announcement, and normal text input. Do not put independently interactive edit/delete controls inside listbox options. Numeric text typed into the filter must remain text rather than becoming an accelerator. [W3C Listbox pattern](https://www.w3.org/WAI/ARIA/apg/patterns/listbox/)

If drag-to-reparent arrives later, retain keyboard and click/tap alternatives. Keyboard support alone does not satisfy the single-pointer alternative requirement for dragging. [W3C dragging guidance](https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements.html)

**Implementation and reliability boundaries**

The existing creation contract is sufficient:

```json
{
  "schema_version": 1,
  "expect": "<current-schema-fingerprint>",
  "ops": [{
    "op": "choice.add",
    "field": "section",
    "label": "Macros",
    "description": "Reusable expansions within the foundations.",
    "parent": "foundations"
  }]
}
```

Omit `parent` for a new root. For an existing choice, `choice.set` with `set.parent` changes the relationship and `null` clears it. Let Bob derive and validate new keys. If parent, label, emoji, and description change together, include them in one `choice.set` and one undo item.

Concentrate implementation in the existing draft, form, operation builder, and parent-picker fragments. Reuse `albumChoiceOutline` and its candidate helper. Edit source fragments and regenerate `main.js` through the build. The description, parent, and placement extensions wrap common editor methods; integration between them deserves tests. A field that looks correct but loses its parent during a description preview is not complete.

Five boundaries matter most:

1. **Declaration order versus displayed order.** CLI `position` addresses the complete declaration list; UI rows use tree preorder. Valid hand-authored YAML can make these differ. Never pass a visible row index as a source position without translation. New children can append without `position`; reparenting can preserve declaration order and preview the resulting sibling order. Later placement controls should compile stable keys against declared order. [Placement extension](https://github.com/bobs-org/bob-plugins/blob/2c386ec21a5c93da6c3fe75723ee7b52e55bd622/plugins/bob-ledger-tools/src/241ye-plugin-album-schema-place.js#L9)
2. **Preview versus apply.** Include parent in draft revision identity. Late previews cannot enable Save for another selection. Preserve stale-fingerprint handling: retain the draft, refresh evidence, and preview again without silently rebasing. Keep existing lock waiting and unknown-write handling. [Editor contract](https://github.com/bobs-org/bob-cli/blob/b0cf3efb4d90c7e80c40e5242dc39f79298e17ee/docs/reference/plugins/albums.md)
3. **Saved versus refreshed.** After successful schema apply, request the existing shared album-sync service, coalescing with normal refresh. Show `Saved · refreshing tracks…`, then actual completion or a held/edited outcome. A projection retry runs album sync only. A vault replication failure uses the existing vault-sync retry; neither replays `choice.add`.
4. **Logical consequences versus physical results.** The `tracks` consequence calculates breadcrumb changes and prospective moves/rewrites from schema structure. It is not proof that physical files moved. Account for disabled tracks, absent pages, edited pages, and destinations; label preview counts as planned impact and show actual sync results separately. [Consequence calculation](https://github.com/bobs-org/bob-cli/blob/b0cf3efb4d90c7e80c40e5242dc39f79298e17ee/src/native/albums/update/ops.rs#L2977), [sync protections](https://github.com/bobs-org/bob-cli/blob/b0cf3efb4d90c7e80c40e5242dc39f79298e17ee/src/native/albums/tracks_sync.rs#L300)
5. **Capabilities and ownership.** Confirm `album_subtracks_v1` for the binary performing preview/apply, preserving description capability rules too. Older binaries get a clear unavailable explanation while supported editing remains usable. Never silently drop a requested parent. Generated pages stay owned by `bob albums sync`.

A reparent preview should lead with the meaningful change:

```text
Move Macros under Practice
Foundations › Macros  →  Practice › Macros
Includes 2 descendant choices.
3 track paths will change when tracks refresh.   [Details]
Record category values stay the same.
Links using the old track paths may need updating.
```

Counts must come from current evidence. Details expose paths and other planned rewrites. Keep the warning within the normal preview, rather than adding another mandatory modal. New empty children without moved existing paths do not need it. If sync protects an edited old page, describe that result honestly: an existing test explicitly covers retaining the old edited page while creating the new one. [Protection test](https://github.com/bobs-org/bob-cli/blob/b0cf3efb4d90c7e80c40e5242dc39f79298e17ee/src/native/albums/tracks_sync.rs#L1032)

Undo uses Bob's inverse operations and post-save fingerprint. A new child's inverse removal may later refuse if records use it. Reparent undo restores the relationship and refreshes projections; it cannot promise to repair hand-written links or erase subsequent authored edits.

**Release scope and acceptance**

The first release should deliver direct child creation, Parent in the ordinary form, visible actions, faithful previews/drafts, and accurate saved/refresh states. A more elaborate collapsible outline and contextual Track Card launcher can follow if they threaten that scope; existing nested rendering is already usable. Entry-point improvements can reuse the schema opener's field/choice context, but distinguish selection-only opening from automatically opening the description stage. [Contextual opener](https://github.com/bobs-org/bob-plugins/blob/2c386ec21a5c93da6c3fe75723ee7b52e55bd622/plugins/bob-ledger-tools/src/241yi-plugin-album-schema-descriptions.js#L855)

| Acceptance scenario | Required outcome |
| --- | --- |
| Add child and grandchild | One mutation/undo item; parent, emoji, and description persist; no intermediate root saved. |
| Cancel nested stages | No vault writes; closing the picker preserves outer draft and caret. |
| Reparent branch or promote to root | Stable keys/classification values; descendants follow; path consequences appear before Save. |
| Duplicate labels, Unicode, changed labels | Identity uses field plus key, not label; candidates remain distinguishable. |
| Self, descendant, missing, over-depth, list-field parents | Clear guidance plus authoritative refusal; no partial writes. |
| Concurrent parent deletion or movement | Draft retained; new preview required; no automatic fallback to Top level. |
| Declaration order differs from preorder | Saved placement matches proposal; visual indices are never mistaken for declaration indices. |
| Enter during preview, late responses, lock contention | Only matching confirmed drafts apply; no duplicate saves. |
| Tracks disabled, edited, stale, refresh failure | Schema success and projection state remain distinct; retry never repeats the mutation. |
| Undo after new record use/schema edits | Safe refusal or fresh preview, not blind reversal. |
| Keyboard, pointer, screen reader, narrow pane | Full flow works without dragging, hovering, hidden shortcuts, or YAML knowledge. |

Use an isolated integration fixture to check schema bytes, track paths after sync, managed navigation, authored content preservation, and undo. Include a parent with no direct records but populated descendants. Inspect light/dark themes at 375 px and desktop width, long labels, deep outlines, and reduced motion. Keyboard checks should include numeric filter text, IME input, Enter in the picker, and Escape over the emoji picker.

Finally, run a short usability check without teaching `p`: ask Bryan to add “Macros” under “Foundations,” move the branch, and undo it. Observe whether the parent relationship is apparent before saving and whether the refresh state is understood. A beautiful static outline does not establish an intuitive workflow. This research has not performed that live validation.

**Recommended solution**

Implement a focused enhancement of the existing album Schema Card: **Add subtrack** opens the current choice form with Parent preselected; **Parent** also appears in ordinary choice editing; both reuse guarded `choice.add` / `choice.set`. Keep `p`, improve selection and breadcrumbs in the nested outline, and retain compact flat fields. Explain branch/path consequences when relevant and distinguish saved schema from refreshed pages. This closes the actual authoring gap with the smallest coherent change, preserves the architecture, and leaves a clear route to further visual refinement.
