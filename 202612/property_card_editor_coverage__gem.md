# Property Card Editor Coverage (`=`): Critique, Vault & Codebase Audit, and Recommended Solution

**Subject:** `~/bob/bob.md` task `^property-card` ("Every field (or sub-field) specific to a bob `[[type]]` that has a property card should support editing that field from that property card's editor (triggered w/ the `=` keymap)!")  
**Sub-tasks evaluated:**
1. Add `numbered` support to the Album Card editor (`=`).
2. Add a new `decisions:` memory strand recording the coverage invariant.
3. Get rid of "Minimum" / "Maximum" field properties unless they are truly useful (screenshot: `~/bob/img/20261209_072028.png`).

---

## Executive Summary

**Is this a good idea? Yes in spirit — no as a literal blanket rule.**

The pain that triggered `^property-card` is real and systemic. When `bob-cli` added `numbered` to album `Choices` fields (`e49923cd`) and wired it through `bob albums update` (`field.set`), `bob albums list -f json` (`album_track_numbers_v1`), track rendering, PDF editions, Track Card numbering, and even the Album Card's `"numbered"` display pill, nobody added a control to the Album Schema Card editor (`=`). Because `bob props` classifies `record:` as card-owned (`editor: "="`), there was **no non-YAML way to edit `numbered`**. Our audit of all **11 property-card species** across `bob-cli`, `bob-plugins`, and Bryan's live `~/bob/` vault shows this is not an isolated miss: Album top-level config keys (`index_group_by`, `index_by`, `index_facets`, `tracks`), Prose's `section_numbers`, and Bank's existing-account fields (`kind`, `start`, `alias`) exhibit similar drift.

However, four concrete adjustments to `^property-card` are justified before implementing anything:

1. **Narrow the invariant from "every field" to "every author-editable, species-specific field" — and broaden the target from "`[[type]]`" to "property-card species."** Fixed storage identities (`record.noun`, field keys/kinds/`list`, choice keys, `ref.id`), Bob-derived projections (all `[[track]]` keys, `project.status`/`scheduled`, `day` digests, `ref` sync bookkeeping), and universal note keys (`created`, `tags`, `template`) must stay out of `=`'s editable controls. Conversely, path-canonical untyped hubs (`bank.md`, `root.md`) are property-card species without `type:` and should be in scope.
2. **Keep `min` / `max` in `bob-cli`; fix the UI gating & control-bloat bug in `bob-plugins` instead of removing them.** In `~/bob/`, **100% of numeric album fields (2 of 2)** actively use them (`movies.year: 1888–2100`, `subscriptions.amount: min 0`). The reason they looked useless in `img/20261209_072028.png` is a **bug in `242c-plugin-album-schema-edit.js`**: it renders six `min`/`max` controls unconditionally on *every* field kind — including `Status` (a `choices` field), where `bob-cli` explicitly forbids `min`/`max` (`InvalidNumberBound`). Gating `min`/`max` strictly to `field.kind === "number"` and collapsing 6 controls into 2 optional blank-means-unset inputs eliminates the clutter completely without a breaking schema change.
3. **Adopt a 3-tier rollout instead of one giant cross-species rewrite.** Ship Tier 1 immediately (`numbered` in Album Schema Card + kind-gating/clutter cleanup + the new `decisions:` strand + parity tests), follow up with Tier 2's highest-ROI real gaps (Album top-level `index_group_by`/`index_by`/`index_facets`/`tracks` in `=`, plus `PROSE SETTINGS` with `section_numbers` routed through Bob Prose formatting), and deliberately defer Tier 3 low-ROI items (Notebook Settings contract, Bank existing-account edits, Record `title`).
4. **Back the `decisions:` strand with lightweight test guardrails.** Prose memory alone did not prevent `e49923cd` from omitting UI support; pairing the decision with key-partition unit tests in `bob-cli` and `bob-plugins` turns future drift into a CI failure.

---

## 1. Critique of the Plan in General

### What the plan gets right

- **Correct diagnosis of a real UX fracture.** Bob's property-card architecture already promises a clear two-key mental model (documented in `glossary:property-card` and `bob-plugins/docs/property-editor.md`):
  - `=` opens the **species editor** for the note's domain semantics.
  - `+` opens the **generic Property Editor** for arbitrary/universal YAML keys (`created`, `aliases`, `tags`, custom fields) and shows owned/locked status.
  When a domain-specific field (like `numbered` inside `record.fields.<k>`) is missing from `=`, the user hits a dead end: `=` lacks it, and `+` tells them `record:` belongs to `=`, forcing a raw `y` YAML excursion for an ordinary schema toggle.
- **Right instinct to codify the rule in `decisions:`.** Under `decisions:decision-rules-are-read-at-planning-time`, planners must read `roster:decisions` and cite governing records before writing a plan. Recording a property-card editor coverage invariant ensures future plans for new frontmatter keys explicitly budget both `bob-cli` and `bob-plugins` editor support.
- **Right instinct to challenge UI bloat.** Questioning whether `Minimum` / `Maximum` earn their screen real estate caught a genuine, long-standing UX defect in the Album Schema Card's field editor (plus three companion gating bugs in the exact same file).

### Where the plan goes wrong if taken literally

| Blind spot in the raw requirement | Concrete failure mode if applied literally | Required correction |
| --- | --- | --- |
| **"Every field (or sub-field) specific to a bob `[[type]]`"** | Sweeps in **fixed storage identities** (`record.noun`, field keys/kinds/`list`, choice keys, `ref.id`, `ref.ref_type`, `record.legacy`) and **Bob-derived projections** (100% of `[[track]]` frontmatter, `project.status`/`scheduled`, `day` `*_digest`/`*_drafted`/`review_*`, `ref` `highlights_*`/`source_pdf*`/`source_markdown`/`earlier`/`narrator`/`duration_minutes`/`event*`, `done_tasks`, `zorg_*`). Making those editable in `=` would corrupt links, break record folders, or fight Bob's reconcilers. | Restrict editable controls in `=` strictly to **author-editable, species-specific** fields. Derived/identity keys stay locked (`y` YAML escape) or render as **read-only handoffs** when another workflow owns them (e.g., `^prj` rows, `bob ref reparent`, `bob ref rename`, Track → Album Schema Card). |
| **Keyed to "`[[type]]`"** | Excludes path-canonical untyped hubs (`bank.md` → **Bank Card**, `root.md` → **Root Card**), neither of which carries `type:` (`decisions:bank-hub-is-path-canonical-never-area`, `decisions:vault-root-is-path-canonical`). | Key the rule to **property-card species** (`PROPERTY_CARD_KINDS` in `240f-plugin-property-card-species.js`), not `type:` presence. |
| **Implies one uniform custom modal per species** | Building custom modals for 1–2 field species (`Root`, `Notebook`, `Prose`) would duplicate validation, undo/redo, stale-fingerprint guards, and keyboard navigation that `bob props` + `PropertyEditorModal` already provide. | Explicitly recognize Bob's **two legitimate `=` implementation tiers**: (1) **dedicated domain modals** for nested/structured schemas (`Album`, `Record`, `Bank`, `Day/Period`) and (2) **`bob props` Settings contracts** inside the shared Property Editor (`Area`, `Project`, `Ref`, and optionally `Prose`/`Notebook`), plus **delegation** (`Track` → Album). |
| **Assumes showing all sub-fields = complete support** | Showing every sub-field regardless of parent field kind produces the exact screenshot problem Bryan hit: `Minimum`/`Maximum` shown on `Status` (`choices`), `Default` shown on `status`, `Suggest` shown on non-`text`, `Initial choices` shown on non-`choices`. | Add an explicit **kind-gating corollary**: every conditional sub-field in `=` must render *only* when `bob-cli` permits it on the selected field/entity. |
| **Memory strand alone as enforcement** | `e49923cd` shipped in `bob-cli` without a companion `bob-plugins` editor phase because nothing in CI checked field-key parity between `records/schema.rs`, `albums/update/ops.rs`, and `242c-plugin-album-schema-edit.js`. | Pair the `decisions:` strand with lightweight schema-key parity tests in both repos. |

### The routing rule any future field should follow

Rather than a binary "put every field in `=`" rule, every frontmatter key or sub-field on a property-card note falls into exactly one of five buckets:

| Check | Result | Target surface | Concrete Bob examples |
| --- | --- | --- | --- |
| 1. Owned by an external workflow or note? | Yes | **Read-only handoff in `=`** | Project `status`/`scheduled`/`Goal`/`Depends on` → `^prj` Task Card; Ref `status` → reading task, `parent` → `bob ref reparent`, filename → `bob ref rename`; Track note `=` → parent Album Schema Card |
| 2. Bob-derived bookkeeping or migration-gated storage identity? | Yes | **Locked (`y` YAML escape)** | `type`, `record.noun`, field key/kind/`list`, choice key, `record.legacy`, `ref.id`, `ref.ref_type`, `highlights_*`, `source_pdf*`, `source_markdown`, `*_digest`, `*_drafted`, `review_*`, `done_tasks`, `zorg_*` |
| 3. Universal note property (not species-specific)? | Yes | **Generic Property Editor (`+`)** | `created`, `tags`, `template`, arbitrary user YAML (and `aliases` unless species-contracted like Ref) |
| 4. Author-editable, species-specific, **nested or custom schema**? | Yes | **Dedicated species modal (`=`)**, gated to valid kinds | Album (`record.*`, `walk_by`, `index_*`, `tracks`), Record (declared schema fields), Bank (`bank.*`), Day/Period (`intentions`, `summary`, `reflection`) |
| 5. Author-editable, species-specific, **flat top-level keys**? | Yes | **`bob props` Settings contract (`=`)** inside shared Property Editor (or focus-or-add when single-key like `root.md`) | Area (`AREA SETTINGS`), Project (`PROJECT SETTINGS`), Ref (`REFERENCE SETTINGS`), Root (`summary`), and candidate `PROSE SETTINGS` / `NOTEBOOK SETTINGS` |

---

## 2. Full 11-Species Audit (`bob-cli`, `bob-plugins`, and `~/bob/`)

We inspected all 14 kinds in `PROPERTY_CARD_KINDS` (`bob-plugins/plugins/bob-ledger-tools/src/240f-plugin-property-card-species.js`, collapsing the four temporal periods into one species), `src/native/props/roles.rs`, `src/native/props/contract/settings.rs`, every `registerPropertyCard` hook, and all ~6,000+ Markdown notes in `~/bob/` (excluding `_templates/`, `_conflicts/`, `done/`, `ref_history/`).

*(Three `[[type]]` children have no property card and are excluded by scope: `done` archives, `mail` Gmail threads, and `bank_month` monthly ledgers. `all_time.md` is typed `[[day]]` but intentionally has no Day/Period Card and no editable period fields.)*

| Species (`~/bob/` count) | Current `=` target | Author-editable domain keys **in `=`** | Author-editable domain keys **missing from `=`** | Rightly excluded / handoff-only |
| --- | --- | --- | --- | --- |
| **1. Album** (`[[album]]`, 8 notes) | `AlbumSchemaCardModal` (`bob albums update`) | `record.{label, plural, dated_notes}`; `record.fields.<k>.{label, required, suggest, default, min, max, description}` + add/move/remove; choice `{label+emoji, description, parent}` + add/move/remove; top-level `walk_by` (`w`) | **High:** `record.fields.<k>.numbered` (backend ready, UI missing). **Medium:** `index_facets` (5/8 albums), `index_by` (3/8), `tracks` (3/8), `index_group_by` (2/8) — all currently unvalidated `Role::Loose` in `+`! **Low/Med:** `emoji` (8/8), `summary` (8/8), `title` (8/8; locked `Role::Identity` in `+`, currently YAML-only!). **UI bugs:** `min`/`max` shown on non-`number`; `default` shown on `status`; `suggest` shown on non-`text`; initial choices shown on non-`choices`. | Fixed identity: `type`, `parent`, `record.noun`, field keys/kinds/`list`, choice keys, `record.legacy`. Universal (`+`): `created`, `aliases`, `tags`. |
| **2. Record** (`[[record]]`, 310 notes) | `RecordCardModal` (`bob records update`) | **100% of declared schema fields** across all kinds (`text`, `choices`, `date`, `number`, `url`, `link`, `list`, `suggest`), plus unset & undo | None for schema fields. (`title` is editable in `+` / H1, not Record Card `=`; keep there unless unified retitling with `bob records tidy` is wanted.) | Identity: `type`, `parent`. Legacy/universal (`+`): `created`, `aliases`, `tags`, `record.legacy` keys (`recur_id`, `zorg_id`, `source_*`). |
| **3. Track** (`[[track]]`, 71 notes) | Delegates `=` to parent **Album Schema Card** at the track's field/choice | Edits the owning album schema directly | **None.** Every key on a track file (`album`, `track_field`, `track_value`, `track_parent`, `title`, `summary`, `aliases`, `section_numbers`) is a `Role::Derived` projection written by `bob albums sync`. | 100% read-only projection (`roles.rs:239`). Deliberate `=` delegation is the right design. |
| **4. Area** (`[[area]]`, 18 notes) | Shared Property Editor → `AREA SETTINGS` (`props_contract_v1`) | `summary`, `parent`, `color`, `task_type` (migrates `theme`), `clock` (`offclock` + `offclock_types`), `ready_cap`, `task_refresh`, `project_name_aliases` | **None** — 100% coverage of all 8 Area settings. | Identity: `type`. Derived: `done_tasks`, `zorg_*`. Universal: `created`, `aliases`, `tags`. |
| **5. Project** (`[[project]]`, 106 notes) | Shared Property Editor → `PROJECT SETTINGS` (`props_contract_v1`) | `parent`, `color`, `task_type` (`theme`), `clock` (`offclock` + `offclock_types`), `root`, `ready_cap`, `task_refresh`, `project_name_aliases` + read-only `^prj` handoffs (`Goal`, `Starts`, `Depends on`, `status`) | **None.** (`summary` is intentionally omitted because `^prj` supplies the card subtitle; `~/bob/project.md` still mentions `priority: <integer>`, which is **unused dead prose** in `bob-cli`.) | Identity: `type`. Derived: `status`, `scheduled`, `done_tasks`, `zorg_*`. Universal: `created`, `aliases`, `tags`, `template`. |
| **6. Ref** (`[[ref]]`, 1,503 notes) | Shared Property Editor → `REFERENCE SETTINGS` (`props_ref_contract_v1`) | `title`, `summary`, `author`, `published`, `source` (`source_url`/`url`), `aliases` + read-only handoffs (`Reading`, `Lives under` → `bob ref reparent`, `File name` → `bob ref rename`) | **None** for core author-editable citation fields. (Importer-stamped `narrator`, `duration_minutes`, `audio`, `source_markdown`, `earlier`, `recaptured`, `highlights_*`, `source_pdf*`, `pipeline_version`, `event*`, `source_*` are explicitly `Role::Derived` in `roles.rs:157-223`.) | Identity: `type`, `id`, `ref_type`. Derived/external: `status`, `parent`, sync/importer/zorg/meet bookkeeping. Universal: `created`, `tags`, `captured`. |
| **7. Day & Period** (`[[day]]`, 1,308 notes) | `IntentionCardEditorModal` (`bob periods update`) | `intentions`, `summary`, `reflection` | **None** — 100% coverage of all 3 author-editable temporal fields. | Identity: `type`. Derived: `parent`, `summary_digest`, `summary_drafted`, `review_digest`, `review_drafted`, `done_tasks`, `zorg_*`. Universal/template: `created`, `aliases`, `tags`, `id`, `date`, `end`, `template`, `alt_file`. |
| **8. Bank** (`bank.md`, 1 note) | `BankSetupCardModal` (`bob bank config update`) | `bank.categories.<k>.{label+emoji, group, hotkey, hidden}` + add/move/remove/reset + group rename/move; `bank.rules[].{match, cat, payee, link}` + add/move/remove; `bank.accounts.<alias>.label` + add (all 4 fields) + remove; `bank.stale_after` | **Low (1 account in vault):** editing existing account `kind`, `start`, `alias`, order, and default (`248j:586` defers to YAML even though `bob bank config update` already implements `account.set`, `account.rename`, `account.default`, `account.move` in `protocol.rs:144-165`). Top-level `summary` is loose in `+`. | `parent: "[[cash]]"` (display affinity only, never Area), `created`. |
| **9. Prose** (`[[prose]]` / `[[article]]`, 2 notes) | Shared Property Editor focusing/adding `title` (`249n:111`) | Opens generic `+` editor on `title` (`summary` / `parent` visible only if present) | **Medium:** `section_numbers` (the one Prose-specific frontmatter key!) is invisible in `=` when absent (default `true`), and editing it in raw YAML/`+` does **not** renumber body headings (unlike clicking the card's `§` chip, which invokes Bob Prose's format command). Also `Prose` is missing from `NoteKind` in `src/native/props/roles.rs`, so there is no `PROSE SETTINGS` contract (`title`, `summary`, `parent`, `section_numbers`). | Identity: `type`. Universal: `created`, `aliases`, `tags`. |
| **10. Notebook** (`[[notebook]]`, 38 notes) | Shared Property Editor focusing/adding `summary` (`249i:204`) | Opens generic `+` editor on `summary`; `parent` sits directly below as a loose text key | **Low:** No `NOTEBOOK SETTINGS` contract (so `parent` is plain text instead of a typed Area/Project/Notebook home picker that auto-runs `bob notebooks sync`, and `summary` lacks inline 140-char contract validation). | Identity: `type`. Derived: `zorg_*`, `generated_from_zorg`. Universal: `created`, `aliases`, `tags`, `template`. |
| **11. Root** (`root.md`, 1 note) | Shared Property Editor focusing/adding `summary` (`249zc:279`) | `summary` (focus-or-add) | **None** — `summary` is the only author-editable Root domain key. | Forbidden & linted: `type`, `parent`. Universal: `aliases`, `created`. |

### Additional cross-cutting inconsistencies discovered during the audit

1. **`walk_by` ownership mismatch in `src/native/props/roles.rs`:** `roles.rs:264` only marks `record` as `Role::Card` on `NoteKind::Album`. Even though `walk_by` is already edited by the Album Schema Card (`walk_by.set` via `w`), `+` still treats `walk_by` as `Role::Loose` instead of handing off to `=`. (The same will apply to `index_by`, `index_group_by`, `index_facets`, and `tracks` if moved into `bob albums update`.)
2. **Stale `priority: <integer>` documentation in `~/bob/project.md`:** Lines 14–15 of `~/bob/project.md` document `priority: <integer>` on project frontmatter, but `bob-cli` never reads it in `src/native/projects/` or `src/native/props/`. It should not be added to `PROJECT SETTINGS`; instead, clean up the stale bullet in `~/bob/project.md`.

---

## 3. Deep Dive: "Minimum" / "Maximum" Field Properties

**Question:** *"Get rid of 'Minimum' / 'Maximum' field properties unless they are truly useful!"* (`~/bob/img/20261209_072028.png`)

### Evidence from the live vault and code

1. **Are `min` and `max` actually used and useful?** **Yes — 100% of numeric fields in `~/bob/` use them:**
   - `~/bob/movies.md` → `year: {values: number, min: 1888, max: 2100}` (guards against 2-digit or 5-digit year typos).
   - `~/bob/subscriptions.md` → `amount: {values: number, min: 0}` (guards against negative subscription charges).
   - Both bounds actively validate writes in `src/native/records/schema.rs:1779` (`parse_number` → `NumberOutOfRange`), `bob records check`, and `bob albums update` `newly_invalid` impact previews (`src/native/albums/update/ops.rs:5148`).
   - Deleting `min` and `max` from `bob-cli` would be a **breaking schema change (`!`)** requiring migrations to `movies.md` and `subscriptions.md` while weakening validation for future numeric fields (e.g., 1–5 ratings, quantities, prices).

2. **Why did they look absurd in `~/bob/img/20261209_072028.png`?**
   - In the screenshot, Bryan opened **`Status`** on `sase_blog_zettel.md` — a **`choices` field**, NOT a `number` field!
   - `bob-cli` **forbids** `min`/`max` on non-`number` fields (`src/native/records/schema.rs:1442`: `"min and max are only valid for number fields"`).
   - Yet `bob-plugins/plugins/bob-ledger-tools/src/242c-plugin-album-schema-edit.js:429-436` renders **six controls unconditionally on every field kind**:
     ```js
     albumSchemaControl(doc, panel, "Use minimum", "checkbox", "minPresent", ...);
     albumSchemaControl(doc, panel, "Minimum", "number", "fieldMin", ...);
     albumSchemaStageAction(doc, panel, "Unset minimum", "unset-minimum", "is-quiet");
     albumSchemaControl(doc, panel, "Use maximum", "checkbox", "maxPresent", ...);
     albumSchemaControl(doc, panel, "Maximum", "number", "fieldMax", ...);
     albumSchemaStageAction(doc, panel, "Unset maximum", "unset-maximum", "is-quiet");
     ```
   - Worse, the exact same file has **three sibling gating/clutter bugs**:
     - `Use a default` + `Default value` + `Unset default` (`242c:422-428`) are rendered even on `field.key === "status"`, where `bob-cli` refuses defaults (`schema.rs:1480`, `ops.rs:1191`: `"status fields cannot have a default"`).
     - `s` / `Suggest existing values` (`241y:849`, `242c:498`) is offered on every field kind even though `src/native/capture_record.rs:784,795` only uses `suggest` on `FieldKind::Text` (and `albums/grouping.rs:459` only uses it as a default facet tie-breaker).
     - `Initial choices` rows (`242c:499-517`) are rendered in `field-add` even when `newFieldKind !== "choices"`.

### Verdict on `Minimum` / `Maximum`

**Keep `min` and `max` in `bob-cli`; fix the UI in `bob-plugins`:**
1. Render `Minimum` and `Maximum` **only when `field.kind === "number"`** (0 controls on `choices`, `text`, `date`, `url`, `link`).
2. Collapse the 6-control triplet (`Use minimum` checkbox + `Minimum` input + `Unset minimum` button × 2) into **2 plain optional number inputs** (`Minimum` and `Maximum`, placeholder `None`), where **blank means unset** (`unset: ["min"]` / `unset: ["max"]` when clearing a previously set bound; no-op when already absent). Unlike `default` (where `""`, `false`, or `[]` are valid non-absent values), an empty string is *never* a valid number, so no separate checkbox or `Unset` button is needed!
3. While touching `242c-plugin-album-schema-edit.js`, fix the three companion bugs in the same pass:
   - Hide `default` controls when `field.key === "status"`.
   - Gate `s` (`toggle-suggest`) and `Suggest existing values` to `field.kind === "text"`.
   - Show `Initial choices` in `field-add` only when `newFieldKind === "choices"`.

---

## 4. Deep Dive: Adding `numbered` Support to the Album Card Editor (`=`)

Good news: **`bob-cli` is already 100% done.** Zero CLI changes are required to ship `numbered` editing in the Album Schema Card:

- **Schema & validation:** `src/native/records/schema.rs:1458-1465` parses `numbered: true|false` on `FieldKind::Choices` (both scalar and list) and refuses non-choices kinds.
- **Update protocol:** `src/native/albums/update/ops.rs:1031,1041,1173,1268` already handles `field.set` with `set: { numbered: bool }` and `unset: ["numbered"]`, generates exact semantic inverses for Undo, and updates track-page signatures (`2d96ff35`) so dry-run previews and post-save `schemaFollowTrackConsequences` (`241ym`) refresh affected track pages automatically.
- **Report & capability:** `src/native/albums/report.rs:312` already advertises `"album_track_numbers_v1"`, `schema.rs:480` emits `field.numbered` when authored, and `241u-plugin-album-header-model.js:181` + `241w-plugin-album-schema-model.js:65` already parse `field.numbered` and paint the `"numbered"` pill on the field row!

### Recommended `bob-plugins` design for `numbered`

1. **Capability gate (`241u-plugin-album-header-model.js`):** Add `trackNumbersCapable: capabilities.includes("album_track_numbers_v1")` on `albumHeaderModel`, plus preserve authored presence (`numberedAuthored: Object.prototype.hasOwnProperty.call(field || {}, "numbered")` or `numberedRaw: field?.numbered`) so unchecking an absent key is a clean no-op while unchecking an authored `true` emits `unset: ["numbered"]` (keeping YAML tidy instead of littering `numbered: false`).
2. **Field edit stage control (`242c-plugin-album-schema-edit.js` + `241y-plugin-album-schema-card.js`):**
   - Inside `stage.kind === "field"`, when `field.kind === "choices"` and `model.trackNumbersCapable === true`, render one checkbox: **`Number track sections`** (`fieldNumbered`, checked when `field.numbered === true`).
   - On build (`schemaBuildStageOp`):
     - Checked and `field.numbered !== true` → `set.numbered = true`.
     - Unchecked and `field.numbered === true` → `unset.push("numbered")` (cleanly removes the key rather than writing `numbered: false`; if the YAML already had explicit `numbered: false`, leaving it unchecked is a no-op).
3. **Browse-mode toggle + `⋯` All actions entry (matching `!` required, `s` suggest, and `w` walk_by):**
   - Bind **`#`** (verified unused across all `241y*` fragments; mnemonic for numbering and avoids colliding with Vim `n`) on a selected `choices` field when `trackNumbersCapable === true` to queue `{ op: "field.set", field: field.key, set: { numbered: true } }` or `{ op: "field.set", field: field.key, unset: ["numbered"] }` (or `set: { numbered: false }` only if needed — `unset: ["numbered"]` is cleaner because absent means false in `schema.rs:486`).
   - Add `"Number track sections"` / `"Stop numbering track sections"` to `albumSchemaCardAllActions` (`241ycb`) and `# number` / `# unnumber` to the field hint strip (only on `choices` fields when `trackNumbersCapable`).
   - Confirm `schemaFollowTrackConsequences` (`241ym`) triggers track regeneration automatically when `numbered` changes, because `bob albums update` already reports the track consequences (`2d96ff35`).
4. **Do NOT add `numbered` to `field-add`:** `bob-cli` deliberately excludes `numbered` from `field.add` (`protocol.rs:1404`), and track numbering is an opt-in choice-field refinement; keeping it on `field.set` avoids an unnecessary protocol change and keeps `field-add` uncluttered.

---

## 5. Deep Dive: The New `decisions:` Memory Strand (Draft + Guardrails)

### Proposed decision record

Slug: `property-card-editors-cover-type-fields` (under `sase/memory/decisions/`, landed via `/sase_memory_write`).

> **Title:** Property Card Editors Cover Author-Editable Type Fields
>
> **Applies to.** `bob-cli` frontmatter contracts (`props`, `albums`, `records`, `periods`, `bank`, `prose`, `notebooks`) and `bob-plugins` property-card editors (`=`).
>
> **Claim.** Every author-editable, species-specific frontmatter field or sub-field on a property-card species (including path-canonical hubs such as `bank.md` and `root.md`) MUST be editable through that species' `=` editor — either a dedicated species modal for nested/custom schemas or a `bob props` Settings contract for flat top-level keys — and its controls MUST be gated to the field kinds and capabilities `bob-cli` accepts. When a new author-editable field or sub-field is added to a property-card species, its `=` editor control ships in the same plan/epic, never deferred to raw YAML.
>
> Four classes are explicitly outside `=`'s editable controls: (1) fixed storage identities requiring migration (`type`, `record.noun`, field keys/kinds/`list`, choice keys, `ref.id`, `ref.ref_type`, `record.legacy`), (2) Bob-derived projections and sync bookkeeping (all `[[track]]` keys, `project.status`/`scheduled`, temporal digests, `ref` sync/importer/lineage keys, `done_tasks`, `zorg_*`), (3) keys owned by an external workflow or note, which appear in `=` as read-only handoffs rather than duplicate writers (`^prj` Task Card, reading task, `bob ref reparent`/`rename`, Track → parent Album Schema Card), and (4) universal note keys (`created`, `tags`, `template`, arbitrary custom YAML), which stay in `+`.
>
> **Why.** `=` is the user's primary keyboard route for configuring a property-card note, and `bob props` locks card-owned blocks (`record:`, `bank:`, temporal fields) out of `+`. Omitting a new type-specific field from `=` (as happened when `numbered` shipped in `e49923cd`) strands users in raw YAML; conversely, showing sub-fields on ineligible kinds (as happened with `min`/`max` on `choices` fields) clutters the modal with controls `bob-cli` refuses. Rejected alternatives:
> - **Requiring *every* frontmatter key of a `[[type]]` in `=`.** Sweeps in derived/identity keys that break vault invariants, omits path-canonical hubs (`bank.md`, `root.md`), and duplicates `+` for universal keys.
> - **Requiring a bespoke modal for every species.** Unnecessarily duplicates `bob props` validation, undo, and keyboard stages for flat-key species (`Area`, `Project`, `Ref`, `Root`, `Prose`, `Notebook`).
> - **Relying on `+` or YAML for minor species-specific keys.** Splits a species' configuration across two keys and bypasses type-specific validation, consequence previews, and post-write syncs (`bob albums sync`, `bob prose format`).
>
> **Cost.** Every plan that adds an author-editable field to a property-card species spans both `bob-cli` and `bob-plugins` (plus capability gating for older `bob` binaries) and adds a parity test entry.
>
> **Reopens when.** A species' editor becomes too dense for infrequent expert knobs (justifying an explicit "Advanced" fold inside `=`), or `bob-plugins` adopts schema-driven form generation directly from `bob-cli` metadata.
>
> **Evidence.** `research:202612/property_card_editor_coverage__gem.md`; `bob-cli` `e49923cd` (`numbered` added without Schema Card UI); `src/native/props/roles.rs`; `src/native/props/contract/settings.rs`; `bob-plugins` `242c-plugin-album-schema-edit.js`.

### Lightweight CI guardrails (so the rule actually sticks)

A decision record helps planners, but **two small unit tests** make regressions mechanically impossible:
1. **`bob-cli` (`src/native/albums/update/ops.rs`):** Add a test asserting that every key in `records::schema::FIELD_KEYS` is accounted for in either `ALLOWED_SET` or an explicit `FIXED_FIELD_IDENTITY_KEYS` list (`["values", "list"]`), and every key in `ALBUM_RECORD_KEYS` is accounted for in either `album.set`'s `ALLOWED_SET` or `FIXED_ALBUM_KEYS` (`["noun", "legacy"]`). Adding a new key to `FIELD_KEYS` will fail tests until the author explicitly wires or exempts it.
2. **`bob-plugins` (unit test over `albumSchemaStageBuildEl`):** Render `stage.kind === "field"` across all 6 field kinds (`text`, `choices`, `date`, `link`, `url`, `number`, plus `key: "status"`) and assert:
   - `fieldNumbered` renders **iff** `kind === "choices"` and `trackNumbersCapable`.
   - `fieldMin`/`fieldMax` render **iff** `kind === "number"`.
   - `fieldDefault` is **absent** on `key === "status"`.
   - `toggle-suggest` is enabled **iff** `kind === "text"`.

---

## 6. Explicitly Called-Out Requirement Adjustments

| # | Original `^property-card` requirement | Recommended adjustment | Justification |
| --- | --- | --- | --- |
| **A1** | "Every field (or sub-field) specific to a bob `[[type]]`..." | Narrow to **author-editable, species-specific** fields; broaden target to **property-card species** (including `bank.md`, `root.md`); allow both species modals and `bob props` Settings contracts; carve out read-only handoffs (`Track`, `^prj`, `Ref`). | Prevents corrupting derived/identity fields, avoids redundant bespoke modals on flat-key species, and includes path-canonical hubs. |
| **A2** | "Get rid of 'Minimum' / 'Maximum' field properties unless they are truly useful!" | **Keep `min`/`max` in `bob-cli`**; instead gate them to `field.kind === "number"` in `bob-plugins` and replace the 6-control stack with 2 blank-means-unset number inputs. Also fix sibling gating bugs (`default` on `status`, `suggest` on non-`text`, `initialChoices` on non-`choices`). | 2/2 numeric fields in `~/bob/` (`movies.year`, `subscriptions.amount`) actively use `min`/`max`. Removing them is a breaking change (`!`); the screenshot bug was rendering them on `Status` (`choices`). |
| **A3** | Implicit single-shot scope across all types | Split delivery into **Tier 1 (now)**, **Tier 2 (high-ROI backlog)**, and **Tier 3 (explicit deferrals)**. | Prevents scope explosion while immediately fixing Bryan's daily pain (`numbered` + `min`/`max` clutter) and laying down a clear roadmap for the real remaining gaps (`index_*`/`tracks` on Albums, `section_numbers` on Prose). |
| **A4** | Decision memory strand alone | Add **schema-key parity & kind-gating unit tests** alongside the `decisions:` strand. | Turns the policy from a reminder into a self-enforcing guardrail. |

---

## 7. Recommended Solution (Phased Implementation Plan)

### Tier 1 — Ship Immediately (Small, high-value, zero breaking changes)

1. **`bob-plugins`: Album Schema Card `numbered` + kind-gating cleanup**
   - Expose `trackNumbersCapable` (`album_track_numbers_v1`) and authored-presence info in `241u-plugin-album-header-model.js`.
   - Add **`Number track sections`** checkbox in `242c-plugin-album-schema-edit.js` (`stage.kind === "field"`, gated to `field.kind === "choices"` + `trackNumbersCapable`) and wire `schemaBuildStageOp` (`241y`) to emit `set: { numbered: true }` or `unset: ["numbered"]`.
   - Add **`#`** browse-mode shortcut + `⋯` All actions entry (`toggle-numbered`, gated to `choices` + `trackNumbersCapable`), verifying automatic track regeneration through `241ym-plugin-album-schema-track-sync.js`.
   - Gate `Minimum` / `Maximum` strictly to `field.kind === "number"` and simplify the 6 controls (`Use minimum` + input + `Unset minimum` × 2) down to 2 optional number inputs (blank = unset).
   - Fix companion gating bugs in `242c` / `241y` / `241ycb`: hide `default` on `status`, gate `suggest` (`s` and `field-add`) to `text`, and hide `Initial choices` in `field-add` when `newFieldKind !== "choices"`.
   - Add unit tests covering all 6 field kinds + `status` + `trackNumbersCapable` on/off.
2. **`bob-cli`: Parity test + small ownership fix**
   - Add a compile/test-time parity test in `src/native/albums/update/ops.rs` ensuring every key in `FIELD_KEYS` and `ALBUM_RECORD_KEYS` is explicitly categorized as editable or fixed-identity.
   - Classify `walk_by` as `Role::Card` (`owner: "album", editor: "="`) in `src/native/props/roles.rs` so `+` hands off to `=` consistently.
   - Clean up the dead `priority: <integer>` bullet in `~/bob/project.md` (optional housekeeping).
3. **SASE Memory (`/sase_memory_write`)**
   - Land `decisions:property-card-editors-cover-type-fields` using the draft in Section 5.

### Tier 2 — Recommended Follow-Up Epics (Closes the real pre-existing gaps)

4. **Album top-level display & track controls in `=` (`bob-cli` + `bob-plugins`)**
   - Extend `bob albums update` (following the exact `walk_by.set` top-level span + `schema_fingerprint` + `tracks` consequence pattern in `albums/update/`) to support:
     - `index_group_by` (single-value `Choices` field or unset)
     - `index_by` (any declared field or unset)
     - `index_facets` (ordered list of up to 3 declared fields or unset)
     - `tracks` (`default`/`true`, `false`, or explicit list of `Choices` fields — with dry-run preview of created/removed track pages!)
     - *(Optionally `emoji`, `summary`, and `title`, which unlocks `album.title` from YAML-only editing while running `bob albums sync` to keep walk lines and catalogs aligned.)*
   - Mark those top-level keys `Role::Card` (`album`) in `src/native/props/roles.rs` so `+` hands off to `=` instead of allowing unvalidated edits.
   - Surface them in `AlbumSchemaCardModal` (`stage.kind === "album"` and/or field-row actions).
   - *Why worth doing:* In `~/bob/`, `index_facets` (5/8 albums), `index_by` (3/8), `tracks` (3/8), and `index_group_by` (2/8) are used far more frequently than `numbered` (1/8) or `min`/`max` (2/8).

5. **Prose Settings contract (`bob-cli` + `bob-plugins`)**
   - Add `NoteKind::Prose` to `src/native/props/roles.rs` and a compact `PROSE SETTINGS` contract (`props_prose_contract_v1`) exposing `title`, `summary`, `parent`, and `section_numbers`.
   - **Critical detail for `section_numbers`:** Toggling `section_numbers` must NOT just flip the YAML boolean silently (which leaves body `## 1. …` headings out of sync until the next manual format). Either run `bob prose format` as the `setting.set section_numbers` effect in `bob-cli` (returning the formatted heading count in `effects`), or route the `section_numbers` row in `PROSE SETTINGS` to Bob Prose's toggle command — keeping YAML and body headings atomically aligned.

### Tier 3 — Deliberate Deferrals (Skip for now; revisit only on demand)

- **`NOTEBOOK SETTINGS` contract:** `=` on a Notebook Card already opens the Property Editor focused on `summary` with `parent` visible right beneath it. Adding a dedicated home picker + auto-`bob notebooks sync` is nice polish, not urgent.
- **Bank Setup Card existing-account `kind`/`start`/`alias`/order/default:** The `bob bank config update` ops already exist (`protocol.rs:144-165`), so wiring UI later is straightforward if Bryan adds more bank accounts; with only 1 account (`checking`) in `~/bob/bank.md`, YAML escape is sufficient today.
- **Record Card `title`:** Keep `title` in `+` / H1 so Record Card `=` remains a tight, fast editor for album schema values.
