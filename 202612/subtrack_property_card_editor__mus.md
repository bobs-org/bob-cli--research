# Subtracks in the property card editor: research report

*Researcher mus · 2026-12-06 · swarm 85 (independent report)*

## TL;DR

The premise of the request is out of date: **subtrack support in the card
editor has already shipped on both sides of the contract.** bob-cli accepts,
validates, and dry-runs choice parents (`choice.add` / `choice.set`
`parent`), and the bob-plugins Album Schema Card (`=` editor) has a Parent
picker (`p`) with descendant exclusion and a bob-previewed tracks
consequence. The remaining work is not a new feature but a small set of
polish items — the largest real gap is that **creating** a subtrack still
takes two steps (add the choice with `c`, then set its parent with `p`),
because the `choice-add` stage never offers a parent. My recommendation:
**do not launch a new build; verify the shipped flow on the live vault,
then file one small polish bead for single-step subtrack creation plus
discoverability copy.** Details and alternatives below.

## What "property card editor" covers (disambiguation)

"Property card editor" is ambiguous across three different editors. Only
one of them is the right home for subtrack parents:

| Editor | How opened | Subtrack role | Status today |
| --- | --- | --- | --- |
| Album Schema Card (`=` on an album note) | `=` / ⊞ Schema | Sets a choice's `parent` | Shipped (picker `p`, Dec 5) |
| Record Card editor (Edit record) | Edit record | Picks a subtrack *value* for a record | Shipped (breadcrumb tree picker) |
| Generic Property Editor (`+` on any note) | `+` | None — schema rows route to `=` | By design; needs no change |

Records deliberately keep their exact flat values (`section: macros`, never
a path), so there is correctly **no** parent editing on the record side.
The generic `+` editor routes the album `record` map to the `=` schema
editor rather than flattening it (`docs/reference/plugins/albums.md`:
"the `record` map opens the album schema editor"). That routing is the
right call — one writer per row — so the `=` Schema Card is the only
surface that needs subtrack support, and it already has it.

## Current state (verified in source, not assumed)

### bob-cli: the contract is complete

- Schema shape: a single-value Choices entry may name another choice of the
  same field as its parent (`key: {label, parent}`, block or flow style).
  Documented in `docs/records.md` ("field as its `parent`
  (`key: {label, parent}`...)"), governed by
  `decisions:album-subtracks-nest-by-choice-parent`.
- Update ops (`src/native/albums/update/protocol.rs`): `choice.add` takes an
  optional `parent` choice key; `choice.set` takes `parent` in `set`
  (`parent: null` clears while keeping every other mapping key).
  `optional_parent_value` rejects non-string / empty parents.
- Refusals: removing a choice with children refuses with
  `choice_has_children` even at zero records; turning an outlined field into
  a list refuses with `choice_parent_list_field`; unknown parents, self
  parents, and cycles invalidate the outline and **hold that field's
  tracks** (nothing created, moved, or deleted) via
  `album_choice_parent_invalid`. Landed across `475d3ca2` (outline),
  `d1741d25` (mapping-form through update), `00cf41b1` (nested pages),
  `25180b1d` (chapter pages), `3bc5da90` (walk/index order), `a36d67a6`
  (capture breadcrumbs), `0cf840d2`/`79ab7539` (nested editions).
- The `plan:202612/album_subtracks.md` epic (all 11 phases through
  `choice_pickers` and `pilot`) reports status `done`.

### bob-plugins: the picker is complete and genuinely well built

All in `plugins/bob-ledger-tools/src/` (shipped in commit `30e550e5`,
"nest choice pickers with breadcrumbs and Schema Parent", Dec 5):

- `241we-plugin-choice-outline.js`: canonical client outline (iterative
  pre-order, depth cap 16, fail-open to declared order),
  `albumChoiceParentCandidates` (self + descendants excluded, `No parent`
  row, padded digit codes), `albumChoiceTracksPreviewText` (renders the
  `old → new breadcrumb · N pages move · M rewritten` consequence).
- `241yh-plugin-album-schema-parent.js`: `p` opens a pre-order picker on a
  selected single-value choice; Enter queues `choice.set {parent}` through
  the guarded session and paints bob's `tracks` consequence before apply;
  Esc/`q`/Ctrl+`[` close. Wired into the hint strip (`p parent`), the All
  actions list (visible button equivalent, so mobile and keyboard-less use
  is covered), digit-prefix selection, filter with ancestor crumbs while
  filtering, depth indentation via `--bob-choice-depth` otherwise, and
  `aria-label`/`role=option`/`aria-selected` on rows.
- Choice chips render nested (`241x`, `241xb` + `albumSchemaApplyChoiceDepth`);
  the Record Card choice picker lists the outline in pre-order with depth
  indentation and dimmed ancestor breadcrumbs while filtering
  (`docs/record-card.md`); tracked-field chips link to the (sub)track.
- Safety rails observed in code: picker refuses to open while a session is
  applying, while the report is stale, or while arrange moves are pending;
  no-op parent selection cancels without writing; saves latch on the
  matching dry-run preview and paint `Waiting for another Bob vault
  maintenance run…` under lock contention.

In short, the shipped design already satisfies the brief's three adjectives
about as well as a first version could: **intuitive** (pre-order tree,
breadcrumbs, No parent, filter), **reliable** (dry-run consequence,
exclusion rules, guarded session, undo), **beautiful** (depth ink, crumbs,
two-line described rows, consistent Task Card idiom).

## Critique: is this a good idea?

Yes — with the scope adjustment below. Hand-editing mapping-form YAML to
maintain an outline is exactly the kind of task that rots: misspelled keys
create `unknown-parent` holds, cycles are invisible in source order, and
reparenting moves track pages and breaks hand-written links silently. A
picker that (a) excludes ineligible targets structurally, (b) previews page
moves before writing, and (c) refuses rather than half-applies is the
correct shape, and it matches how the editor already handles every other
dangerous op (dry-run → consequence → Enter). The alternatives are worse:

- **YAML-only (Source mode).** Zero new code, but every outline invariant
  becomes the author's problem with feedback only after sync. Rejected.
- **Drag-to-nest in the arrange engine.** The arrange engine exists
  (`Alt+J/K`, gap badges, pointer drag with `placeAtGap`), but drops
  "outside the item's scope" snap back today. Extending drag to reparent
  would overload a gesture whose mental model is *reorder*, and touch-drag
  precision on nested targets is poor. Keep reparenting explicit via the
  picker. Rejected.
- **Auto-infer parents from labels** (e.g. indentation or `Parent › Child`
  labels). Writes structure the author never confirmed; outline holds would
  fire mysteriously. Rejected.
- **Path-shaped choice keys** (`what/macros` as identity). Considered and
  explicitly rejected by the governing decision: the choice key remains
  identity so reparenting edits no record.
- **A second field or record-to-record parents.** Rejected by the decision
  record; the single `parent` key on the choice is the whole model.

The one critique that survives contact with the code: **creation is
two-step.** `241y-plugin-album-schema-card.js` compiles `choice-add` with
label/emoji/position only — no `parent` (and the description gate rides
along separately). To add a subtrack you press `c`, fill the stage, save,
re-select the choice, press `p`, pick the parent, and confirm. The CLI
already accepts `parent` on `choice.add` in one envelope, so this is purely
an editor-stage omission. It is minor (reparenting is rarer than adding),
but it is the one place where the editor undersells the contract — and for
a "beautiful" verdict, the add flow is where nesting should feel native,
not bolted on.

Secondary observations (verify, don't build blind):

1. **Held-outline UX in the editor is unverified.** When bob reports
   `album_choice_parent_invalid`, does the Schema Card explain that Parent
   edits are disabled until the outline parses, or does `p` just look
   broken? I did not find hold-specific copy in the schema model files.
   Worth one scripted check, not one epic.
2. **`+` editor teaching copy.** The `record`-map row routes to `=`;
   confirm its hint names subtracks ("parents are set in the album schema
   editor") so a user pressing `+` doesn't conclude the feature is missing
   — which is plausibly how this request was born.
3. **Reparent link-breakage warning.** The decision accepts that reparenting
   breaks hand-written links. The tracks consequence names moved pages;
   check that the confirmation copy says links *to moved pages* need
   attention, since that is the one irreversible-ish cost.

## Requirement adjustments (explicit, as asked)

1. **Scope is the `=` Schema Card only.** No parent editing in the `+`
   Property Editor (it routes schema rows to their owner — correct) and
   none in the Record Card editor (records keep flat keys — correct). The
   request's "property card editor" should be read as the album card
   editor.
2. **Single-value Choices fields only.** List-field outlines refuse with
   `choice_parent_list_field`; do not expand scope to lists (ordering
   semantics conflict with nesting).
3. **No new data model.** `parent` as an optional choice key, `null`
   clears, keys stay identity. The decision record already settled this;
   do not reopen it.
4. **Creation must be single-step (the one addition I endorse).**
   The `choice-add` stage should offer an optional parent picker inline
   (default: sibling-after-selection, i.e. today's position; or
   child-of-selected when invoked on a choice — pick one and document it),
   compiling one `choice.add` with `parent`, previewed once with the same
   tracks consequence.
5. **Do not build drag-to-nest.** Explicit picker only, for the reasons
   above.
6. **Acceptance is a live-vault walkthrough, not unit tests alone.**
   e2e coverage exists (`test-ledger-tools-choice-pickers.cjs`,
   album-schema-writer e2e); the remaining risk is feel (digit codes,
   crumbs, dark mode, screen reader), which only the real editor shows.

## Recommended solution

1. **Close this request as "already shipped" with a demo, not a build.**
   On the live vault: open an album with a Choices field, press `=` →
   select a choice → `p` → pick a parent → confirm the painted
   `old → new breadcrumb · N pages move` consequence → `bob albums sync`
   → read the chapter page. If that walkthrough passes, the feature the
   request asks for exists and the kindest outcome is ten minutes of
   orientation, not ten days of reimplementation.
2. **File one small polish bead** (single session, not an epic):
   (a) parent picker inside the `choice-add` stage (one op, one preview);
   (b) one-line `+`-editor teaching copy pointing at `=` for parents;
   (c) verify held-outline copy and reparent link-breakage wording, fixing
   only what the walkthrough proves is missing.
3. **Explicitly do not** rebuild the picker, add drag-to-nest, touch
   `Cargo.toml`/`CHANGELOG.md` (release train owns those), or extend
   outlines to list fields.

## Sources consulted (primary only)

- `sase/repos/plans/202612/album_subtracks.md` (epic, status `done`;
  phases `choice_outline`, `outline_updates`, `subtrack_pages`,
  `chapter_pages`, `outline_order`, `edition_chapters`,
  `capture_breadcrumbs`, `card_paths`, `card_outline`,
  `index_card_outline`, `choice_pickers`, `pilot`).
- `docs/records.md` (outline shape, op table, refusals, track rendering).
- `docs/reference/plugins/albums.md` (Schema Card `p` Parent action,
  tracks consequence, `=` routing) and `docs/record-card.md` (nested
  choice picker, breadcrumb chips).
- bob-cli: `src/native/albums/update/protocol.rs` (`choice.add` /
  `choice.set` parent wire + tests), `src/native/albums/update/run.rs`,
  `src/native/albums/mod.rs` (`album_choice_parent_invalid` hold).
- bob-plugins (via `/sase_repo` open): `241we-plugin-choice-outline.js`,
  `241yh-plugin-album-schema-parent.js` (394 lines, full picker),
  `241y-plugin-album-schema-card.js` (`choice-add` compiles
  label/emoji/position only), `241x/241xb/242c/242j/242n/242o` supporting
  files; commit `30e550e5` (Dec 5).
- Memory: `glossary:album-subtrack`,
  `decisions:album-subtracks-nest-by-choice-parent` (read in full; rejections
  and reopen conditions cited above).

*Independence note: this report was written without opening any swarm-85
peer report. Prior-swarm material on subtrack hierarchy was deliberately
not used as evidence; every claim above is grounded in the primary sources
listed. Filename existence in `202612/` was checked only to avoid
overwriting my own output.*
