# Property-card `=` coverage: every type-specific field editable from its card editor?

Research report (mus). Question: should the `^property-card` task be done as stated —
"every field (or sub-field) specific to a bob type that has a property card should
support editing that field from that property card's editor (triggered with `=`)",
plus its three sub-bullets (add `numbered` to the album card; add a decisions strand;
remove Minimum/Maximum unless truly useful)? Critique, adjustments, recommended solution.

## TL;DR

Directionally yes, literally no. Adopt the principle in its narrow, enforceable form —
**every card-owned (`role: card`) key has an `=` path; loose keys stay in `+`** — and
do not literally force every type-specific frontmatter key into `=`. Within that
framing there is one clear small win (album `numbered` support + gating Minimum/Maximum
to number fields), one clear yes (the decisions strand, written narrowly), and one
clear don't (deleting Minimum/Maximum). The rest of "every field" needs new
`bob albums update` ops and is a separate, larger, contract-breaking phase.

## What the task actually says

From `~/bob/bob.md` (`^property-card`, In Progress):

> Every field (or sub-field) specific to a bob type that has a property card should
> support editing that field from that property card's editor (triggered w/ the `=` keymap)!

Sub-bullets:

1. Add `numbered` support to album card!
2. Add a new decisions memory strand recording this decision (so future type-specific
   fields don't forget it)!
3. Get rid of "Minimum" / "Maximum" field properties unless they are truly useful!
   (screenshot `img/20261209_072028.png`: album Schema editor on a `Status` choices
   field showing Minimum/Maximum inputs with Unset buttons, boxed in red.)

## Method

- Read the task text and screenshot in `~/bob/bob.md` + `~/bob/img/20261209_072028.png`.
- Read `sase memory read glossary:property-card` and `sase memory read roster:decisions`.
- Read the card/editor contracts in this repo: `docs/props.md`,
  `docs/reference/plugins/property-editor.md`, `docs/reference/plugins/albums.md`,
  `docs/reference/plugins/record-card.md`, `docs/reference/plugins/track-card.md`,
  `docs/reference/plugins/notebook-card.md`, `docs/reference/plugins/intention-card.md`,
  `docs/records.md`.
- Read the writers: `src/native/albums/update/protocol.rs`,
  `src/native/albums/update/ops.rs` (`apply_album_set`, `apply_field_set`),
  `src/native/records/schema.rs`, `src/native/albums/report.rs` capabilities.
- Checked real vault usage: `~/bob/eat.md`, `~/bob/movies.md`, `~/bob/tv.md`,
  `~/bob/subscriptions.md`, `~/bob/sase_blog_zettel.md`, etc.

## Background: what `=` vs `+` already mean

The family contract (glossary `property-card`, `docs/reference/plugins/property-editor.md`)
is already a division of labor, not "everything in `=`":

- `=` opens the species editor (album Schema, Record editor, Reference editor, Bank
  Setup, Area/Project settings, intentions editor, focus-or-add on `summary`/`title`).
- `+` opens the generic Property Editor over the guarded `bob props show` /
  `bob props update` report. It hands card-owned rows back to `=` and keeps
  identity/derived rows locked with a YAML escape (`y`).
- The `On this card` vs `On the <Kind> card` vs loose/managed groups in
  `docs/props.md` ownership roles are the authority for which key belongs where.

So the task's principle is best read as: **close the gaps where a card-owned key has
no `=` path and the user must drop to `+`/YAML.** It should not mean moving loose,
identity, derived, or intentionally read-only keys into `=`.

## Inventory: which cards cover their type-specific fields today

| Card | `=` today | Gaps / notes |
|---|---|---|
| Album (`docs/reference/plugins/albums.md`) | Schema editor: label-ish album details (`album.set`: `label`, `plural`, `dated_notes`), field label/required/suggest/default/description, choice label/emoji/parent/description, `walk_by` (`w`) | **Largest gap.** No `numbered` control; Minimum/Maximum shown even for non-number fields; no `tracks:`, `index_by`/`index_group_by`, `emoji`, `summary`, `noun` paths in `=` (see below) |
| Record (`record-card.md`) | Record editor: every schema field value via `bob records update` | Good. Title/values covered; identity/leftover keys correctly read-only |
| Track (`track-card.md`) | Read-only by design; `=` opens the parent album Schema at this track's choice | Not a gap: `decisions:album-tracks-are-stored-projections` — `bob albums sync` is the only writer |
| Day / Period (`intention-card.md`) | Card editor for `intentions`, `summary`, `reflection` | Good; `summary_drafted`/managed keys correctly stay out |
| Area / Project (`area-and-project-cards.md`) | Settings editor on `props_contract_v1` | Good |
| Bank (`bob-ledger-tools.md`) | Bank Setup | Good; `bank.md` correctly has no Area settings (`decisions:bank-hub-is-path-canonical-never-area`) |
| Root | `=` focuses `summary` | Good; root is path-canonical, untyped/taskless (`decisions:vault-root-is-path-canonical`) |
| Notebook (`notebook-card.md`) | `=` focuses `summary` | Minor: `parent` has no card-editor path (generic `+`/move flow instead) |
| Prose (`prose-card.md` via glossary) | `=` focuses `title`; `§` chip toggles `section_numbers`; summary ghost opens Property Editor on `summary` | Minor: `summary` is type-specific but reached via `+`, not `=` |
| Ref (`ref-card.md`) | Reference editor (Title, Summary, Authors, Published, Source, Aliases) on `props_ref_contract_v1`; Reading/residence/file-name rows route to task/reparent/rename | Good; read-only rows are intentional |

Bottom line: everything except the album card is either covered or intentionally
read-only. The "every field" task is really an album-card task with a principle
attached.

## Sub-bullet 1: `numbered` — real gap, small fix, do it

Evidence the backend already supports it but the card editor does not expose it:

- `src/native/records/schema.rs`: `RecordField.numbered: Option<bool>`,
  `is_numbered()` = authored `true` only; `schema_json()` emits `numbered`; the
  fingerprint includes it. `min`/`max` are `Option<f64>` beside it.
- `src/native/albums/update/protocol.rs` + `ops.rs::apply_field_set`: `field.set`
  allows `set`/`unset` of `label, required, suggest, default, min, max, description,
  numbered`. Restore key-paths include `record.fields.<field>.numbered`.
- But `field.add` (`parse_field_add`) accepts only
  `label, kind, list, suggest, description, position, choices, restore_key,
  restore_values` — and there is an explicit test that `field.add` with
  `numbered: true` **refuses** (`field_add_does_not_take_numbered`).
- `src/native/albums/report.rs` capabilities already advertise
  `album_track_numbers_v1` (beside `album_choice_descriptions_v1`,
  `album_field_descriptions_v1`, `album_subtracks_v1`), and `docs/records.md`
  documents the upgrade rule: every host must report `album_track_numbers_v1`
  before writing `numbered:`.
- Vault usage is real, not hypothetical: `~/bob/sase_blog_zettel.md` sets
  `numbered: true` on two Choices fields (`status`, `section`) with
  `walk_by: section` + `index_group_by: section`. Those were necessarily YAML edits.
- The plugin Schema editor (`docs/reference/plugins/albums.md`, "Defaults and
  numeric bounds edit through typed inputs with explicit Unset") documents
  defaults/bounds inputs but no `numbered` toggle. The screenshot corroborates:
  Minimum/Maximum present, `numbered` absent.

Recommendation: add a Choices-only `numbered` toggle to the album Schema editor's
field edit stage (and ideally to field-add), gated on the report's
`album_track_numbers_v1` exactly the way descriptions gate on
`album_choice_descriptions_v1` / `album_field_descriptions_v1`. Keep the effective
rule (only authored `true` counts; absent and explicit `false` both mean off). This is
the one sub-bullet to implement as stated.

Open question for the implementer: whether to also accept `numbered` in `field.add`.
Today creation + `field.set numbered` is two steps. Accepting it at creation is nicer
but widens the protocol; at minimum the edit-stage toggle closes the reported gap.

## Sub-bullet 3: Minimum/Maximum — do NOT delete; gate instead

Three facts point against deletion:

1. **They are valid and used.** `src/native/records/schema.rs` enforces
   `min`/`max` only for number fields (`min and max are only valid for number
   fields`, `min must be less than or equal to max`). Real vault data uses them
   correctly: `movies.md` year `{min: 1888, max: 2100}`, `subscriptions.md` amount
   `{min: 0}`. The `eat.md`/`adventures.md` albums have no bounds because they have
   no number fields — consistent, not missing.
2. **The screenshot shows a display bug, not a useless feature.** Minimum/Maximum
   inputs appear on a `Status` **choices** field, where the backend would refuse
   them. The fix is gating (show bounds if and only if `kind == number`), not removal.
3. **Removal would strand data and validation for zero UX gain.** Existing bounds
   would need migration, `field.set min/max` is a documented op, and the writer
   contract (`docs/records.md`, `docs/props.md`) plus the release train
   (`decisions:bob-cli-releases-ride-a-daily-train`, `!` for contract breaks) make
   deletion the most expensive option with the least user benefit.

Recommendation: keep the ops and validation; change the Schema editor to hide
Minimum/Maximum unless the field is a number field (and ideally collapse them into an
advanced row, since only 2 of ~8 vault albums use them). If Bryan still dislikes the
clutter after gating, the follow-up is a display-density tweak, never a protocol
removal.

## The broad principle: adopt it narrowed, with explicit non-goals

As literally stated ("every field or sub-field"), the task is larger than its three
sub-bullets suggest, because several album-level keys have **no update op at all**:

- `apply_album_set` allows only `label`, `plural`, `dated_notes`. `noun` and `legacy`
  are explicitly refused (`noun_change_prohibited`, `legacy_change_prohibited`).
- `Op::ApplyInputs` carries `tracks: &TrackSelection` with the comment "Schema ops
  cannot change it". There is no `tracks.set` op.
- `field.remove` refuses fields named by `index_by`/`index_group_by` ("remove the
  index reference in YAML first") — there is no op to set them either
  (`docs/reference/plugins/albums.md`: "there is no update op" for `index_group_by`).
- `emoji`, `summary`, `parent`, `title`, `created` on album notes are loose/identity
  keys edited via `+`/YAML, not the Schema editor — correctly, under the current
  ownership roles.

Extending `=` to those would mean designing `tracks.set`, `index_by.set`,
`index_group_by.set`, album-identity/detail ops, migration of existing YAML, new
capabilities, plugin editors, and docs — a contract-breaking (`!`), release-train-sized
project (`decisions:bob-cli-releases-ride-a-daily-train`), not a card-polish task. The
same applies to intentionally read-only surfaces: track pages
(`decisions:album-tracks-are-stored-projections`), ref reading-state rows, noun/legacy
immutability, and `list`/`kind` changes (refused by design in `apply_field_set`).

There is also a shaping choice the task elides: `=` (species editor) vs `+` (generic
Property Editor) is a feature, not a failure. Notebook `parent`, prose `summary`, and
album `emoji`/`summary` are all editable today — just not from `=`. Forcing all of
them into `=` would duplicate the Property Editor inside every card. The defensible
rule is narrower: **every key with `role: card` / `editor: "="` in `bob props show`
must have a working `=` path; everything else keeps its current owner.** That rule is
already nearly satisfied except for album `numbered` (+ bounds gating).

Suggested adjustments to the requirements (all justified above):

1. Restate the headline as the card-ownership rule, with a per-card table of
   `=`-owned vs intentionally-out-of-`=` keys (track pages, ref reading state,
   noun/legacy/kind/list, `tracks:`/`index_by`/`index_group_by` deferred).
2. Split the work: Phase 1 = `numbered` toggle + bounds gating + strand (small, no
   `!`); Phase 2 (separate plan) = any `tracks:`/`index_by`/album-details ops, with
   explicit `!` capability design if Bryan still wants them.
3. Change sub-bullet 3 from "get rid of Minimum/Maximum" to "show Minimum/Maximum
   only for number fields".
4. Allow `field.add` to accept `numbered` (and ideally `min`/`max`/`default`/
   `required`) or document why creation stays two-step — don't leave the asymmetry
   unexplained.

## Sub-bullet 2: decisions strand — yes, but write it after the narrowing

Agree with recording the decision so future fields comply. Since decision records are
immutable once accepted and bind at planning time
(`decisions:decision-rules-are-read-at-planning-time`), write the strand narrowly:

- Normative: new card-owned (species-specific, `=`-owned) sub-fields ship with an `=`
  editing path behind the relevant capability, or the plan says why not.
- Non-goals (cite): track pages stay read-only
  (`decisions:album-tracks-are-stored-projections`); releases ride the train with `!`
  for contract breaks (`decisions:bob-cli-releases-ride-a-daily-train`); descriptions
  stay required where the capabilities say so
  (`decisions:album-fields-carry-descriptions`,
  `decisions:album-choices-carry-descriptions`); subtrack parenting stays under the
  outline rules (`decisions:album-subtracks-nest-by-choice-parent`).
- Reopen conditions: a new card species, a new update op family (`tracks:` etc.), or
  evidence that `=`/`+` division confuses more than it helps.

Use the `/sase_memory_write` skill to create it; do not hand-edit memory files.

## Risks and costs if done literally

- Scope blowup: "every field" without the ownership table commits to half a dozen new
  ops plus plugin work, each needing capability gating, golden tests, docs
  (`just docs-check`), and full CI on the exact SHA.
- Contract churn: removing `min`/`max` or loosening `noun`/`kind`/`list` immutability
  breaks the guarded-writer contract and needs `!` + train discipline.
- Plugin complexity: stuffing `tracks:`/`index_by`/album-identity editing into the
  Schema card duplicates the Property Editor and risks the passive-painting invariant
  (cards never write except through explicit editors).

## Recommended solution

1. **Phase 1 (do now):** album Schema editor `numbered` toggle (Choices-only, gated
   on `album_track_numbers_v1`, both add and edit stages if the protocol allows, else
   edit stage + documented two-step); gate Minimum/Maximum to number-kind fields;
   write the narrowed decisions strand above.
2. **Explicitly not now:** deleting `min`/`max`; any `tracks:`/`index_by`/
   `index_group_by`/`emoji`/`summary`/`noun` ops; moving notebook-`parent` or
   prose-`summary` into `=`; any change to track-page read-only status.
3. **If Bryan still wants full "every field in `=`"** after Phase 1, commission a
   second plan scoped to the missing ops family with `!` handling, capability names,
   migration of existing YAML (notably the two `numbered: true` fields and the two
   bounded number fields), and per-card UI design — don't smuggle it into this task.

## Key files

- Task + screenshot: `~/bob/bob.md` (`^property-card`), `~/bob/img/20261209_072028.png`
- Ownership + editors: `docs/props.md`, `docs/reference/plugins/property-editor.md`,
  `docs/reference/plugins/albums.md`
- Protocol: `src/native/albums/update/protocol.rs`, `src/native/albums/update/ops.rs`,
  `src/native/records/schema.rs`, `src/native/albums/report.rs`
- Vault evidence: `~/bob/sase_blog_zettel.md` (`numbered: true` x2),
  `~/bob/movies.md` (`min: 1888, max: 2100`), `~/bob/subscriptions.md` (`min: 0`)
- Memory: `decisions:bob-cli-releases-ride-a-daily-train`,
  `decisions:album-tracks-are-stored-projections`,
  `decisions:album-fields-carry-descriptions`,
  `decisions:album-choices-carry-descriptions`,
  `decisions:decision-rules-are-read-at-planning-time`
