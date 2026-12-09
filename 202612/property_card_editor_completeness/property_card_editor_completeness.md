# Property-card `=` editor completeness: consolidated verdict and plan

> **Research query:** Is completing the work in the `^property-card` task in
> `~/bob/bob.md` a good idea, and what is the best way to implement it? Critique the
> plan, say whether a different approach would be better, clearly call out any
> justified adjustments to the requirements, and end with a recommended solution.

![Infographic summarizing the property-card editor completeness verdict, the evidence behind it, and the phased recommendation](property_card_editor_completeness_infographic.png)

## Bottom line

**Verdict: BUILD — with the headline requirement rewritten.**

All five researchers independently reached the same verdict, and my verification
confirms it: **do the work, but narrow "every field" to
[authored, species-specific fields](#requirement-adjustments-explicitly-called-out).**
Taken literally, the task would demand write paths for derived projections
(every key on a Track page, project `status`), identity keys (album `title`/`parent`,
ref `id`), and migration-gated storage keys (`record.noun`, field keys/kinds, choice
keys) — each of which has an owner that would fight a direct edit.

Within the narrowed rule, the immediate work is small and almost entirely in
**bob-plugins**: bob-cli 0.8.0 already implements everything `numbered` needs, and the
Minimum/Maximum complaint is a
[UI kind-gating bug](#the-screenshot-is-a-kind-gating-bug-rather-than-feature-bloat),
not a useless feature. The deeper problem is
[systemic drift](#the-drift-is-systemic-rather-than-a-one-off) (five of seven recent
album keys shipped YAML-only), which the decision strand plus a mechanical coverage
test should fix.

- **Subtask 1 (`numbered`): yes, plugin-only.**
  [Backend is 100% ready](#the-numbered-flag-is-ready-below-the-editor).
- **Subtask 2 (decision strand): yes, narrowed**, paired with a
  [CI parity test](#phase-2-adds-a-decision-strand-and-mechanical-guard),
  because memory alone did not prevent the `numbered` omission.
- **Subtask 3 (Min/Max): keep, don't delete.** Both numeric fields in the vault use
  bounds; the bug is that the controls render on every field kind.

## The task under review

Subject: `~/bob/bob.md` task `^property-card`:

> Every field (or sub-field) specific to a bob [[type]] that has a property card should
> support editing that field from that property card's editor (triggered w/ the `=`
> keymap)!

Subtasks: (1) add `numbered` support to the album card; (2) add a decisions memory
strand recording the rule; (3) get rid of "Minimum"/"Maximum" field properties unless
truly useful (screenshot `~/bob/img/20261209_072028.png`).

## What the evidence shows

### The screenshot is a kind-gating bug rather than feature bloat

`img/20261209_072028.png` is the Album Schema Card's field-edit stage open on
**Status** — a *Choices* field — on `sase_blog_zettel.md`. The stage builder
(`bob-plugins` `242c-plugin-album-schema-edit.js:430-437`, lead-verified) renders six
bound controls (Use minimum / Minimum / Unset minimum, and the maximum trio)
**unconditionally for every field kind**, while bob-cli refuses bounds on anything but
Number (`src/native/records/schema.rs:1442-1449`: "min and max are only valid for
number fields", lead-verified). The same stage renders Default controls even on
`status` fields, which bob also refuses (`schema.rs:1480-1484`), and the field-add
stage renders "Initial choices" rows regardless of the chosen kind (both
lead-verified).
[The field-control gating diagram](#figure-field-control-gating) sets these ungated
controls beside the proposed repair: bounds only on Number fields, no Default on
`status`, and Initial choices only for new Choices fields.

<div id="figure-field-control-gating">

```mermaid
---
title: "Proposed: show controls only where bob accepts them"
config:
  flowchart:
    rankSpacing: 30
    nodeSpacing: 24
    wrappingWidth: 220
---
flowchart LR
  subgraph TODAY["Today: field edit / field add"]
    direction TB
    B0["`**Minimum / Maximum**<br/>Six controls, every kind`"]
    D0["`**Default**<br/>Shown even on status`"]
    C0["`**Initial choices**<br/>Shown for every new kind`"]
  end
  subgraph PROPOSED["Proposed: field edit / field add"]
    direction TB
    B1["`**Minimum / Maximum**<br/>Number only; two optional inputs`"]
    D1["`**Default**<br/>Hidden on status`"]
    C1["`**Initial choices**<br/>New Choices fields only`"]
  end
  B0 -.->|proposed fix| B1
  D0 -.->|proposed fix| D1
  C0 -.->|proposed fix| C1
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class B0,D0,C0 risk
  class B1,D1,C1 outcome
  class B1,D1,C1 proposed
  style TODAY fill:none,stroke:#C0392B
  style PROPOSED fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

*Proposed gating removes invalid controls: Number-only bounds, no status Default, and Choices-only Initial choices; blank bounds unset, and zero stays valid.*

</div>

Meanwhile the bounds are genuinely used: the vault's only two Number fields both carry
them — `movies.year` `{min: 1888, max: 2100}` and `subscriptions.amount` `{min: 0}`
(42 of 44 declared fields are non-numeric and can never use them; cdx's census). So:
**keep the feature, gate the controls to `field.kind === "number"`, and collapse each
six-control stack into two blank-means-unset inputs** (an empty string is never a
valid number, so no checkbox or Unset button is needed — gem).

### The numbered flag is ready below the editor

Lead-verified in bob-cli at `e26c249b`:

- Schema: `RecordField.numbered: Option<bool>`, Choices-only
  (`schema.rs:1460-1465`), effective flag is authored `true` only
  (`is_numbered()`, `schema.rs:486-489`); absent and explicit `false` both mean off.
- Writer: `field.set` accepts `set: {numbered}` / `unset: ["numbered"]` with exact
  inverse ops (`albums/update/ops.rs:1031-1268`); `field.add` deliberately refuses
  `numbered` (protocol test `field_add_does_not_take_numbered`, `protocol.rs:1404`).
- Capability: `album_track_numbers_v1` (`albums/report.rs:312`); dry-run previews
  list every affected track page.

In bob-plugins the flag is **paint-only**: `241u-plugin-album-header-model.js:181`
normalizes it (`field?.numbered === true`, losing authored presence),
`241w-plugin-album-schema-model.js:65` shows a "numbered" pill, and neither the
field-edit stage (`242c`) nor the op builder (`241y`) mentions it at all
(lead-verified: zero `numbered` hits in both files). The header model exposes
capability booleans for descriptions/subtracks/walk groups but **not**
`album_track_numbers_v1` (`241u:262-291`) — that gate must be added.

The vault already uses the feature: `sase_blog_zettel.md` has `numbered: true` on both
`status` and `section`, necessarily via hand-edited YAML.

### The drift is systemic rather than a one-off

This is cld's key finding. Of the seven album keys added to bob-cli since 2026-11-11,
five shipped "edit it in YAML": `index_by`/`index_facets` (never got editors),
`index_group_by` (docs still say "there is no `index_group_by` update op";
lead-verified in `docs/records.md`), `tracks` (no op), and `numbered` (editor
explicitly deferred as out-of-scope in `plan:202612/track_section_numbering.md`,
decision A6). Only `walk_by` got an editor later (9 days), and the one key that
shipped *with* its editor (field descriptions) was the one whose plan required it.
Hand-edited YAML skips preview, inverse ops, and track/walk replanning, and an older
bob rejects unknown keys and holds the album. This is why the decision strand needs a
mechanical test behind it.

### Coverage is mostly an album problem

Consolidated from cld's vault census and gem's 11-species audit (they agree): Area,
Project, Ref, Day/Period, Bank, Root, Record (schema values), and Track (delegation to
the owning album) already cover their authored type-specific keys through `=`. The
real gaps:

| Gap | Size | Disposition |
| --- | --- | --- |
| Album field `numbered` | Backend done, UI missing | **Phase 1 (this epic)** |
| Min/Max (+ Default-on-status, initial-choices) kind gating | UI bug, same file | **Phase 1** |
| Album top-level `summary`, `emoji` (8/8 albums), `index_group_by` (2/8), `index_by` (3/8), `index_facets` (5/8), `tracks` (3/8) | No update ops exist — bob-cli + plugin work | Phase 3 follow-up beads |
| Record `title` (310/310 records; no `records update` op; raw `+` edit skips walk/index replanning) | bob-cli + plugin | Phase 3 bead (gem would defer indefinitely; cld would build it — defer, let usage decide) |
| Notebook `parent` / Prose settings (raw focused rows, no typed contract) | 39 + 3 notes | Phase 3 bead, low priority |
| Bank existing-account `kind`/`start`/`alias` (ops exist, UI defers to YAML) | 1 account in vault | Phase 3 bead, lowest priority |

## Resolved disagreements

Lead verification: the five reports disagreed on five points. I verified each against
source:

1. **Browse-toggle key: `n` (grk) vs `#` (cld, gem).** Lead-verified the full
   browse-mode keymap in `241y:822-853` plus all `241y*` sibling fragments: bound keys
   are Enter, Alt+J/K, Ctrl+J/K, digits 1–9 (field jump), arrows, j/k, Ctrl+D, `a`,
   `c`, `!`, `s`, `y`, `u`, plus `w` (241yg), Alt+M, `>`/`<`. **Both `n` and `#` are
   free** (`n` appears only as Ctrl+N inside picker sub-stages). **Recommend `n`**: it
   matches the existing plain-letter toggle convention (`s`, `w`), needs no Shift
   chord, and there is no search-repeat in this modal to collide with. `#` is the
   acceptable fallback if the plan finds a conflict.
2. **gem's proposal to gate Suggest to text-only fields: REJECTED.** Lead-verified:
   `suggest` parses with **no kind restriction** (`schema.rs:1429` — unlike min/max
   and numbered, there is no refusal), and while capture suggestion-indexing is
   text-only (`capture_record.rs:784,795`), **`albums/grouping.rs:459` consumes
   `field.suggest` on any kind as a default index-facet tie-breaker**. Hiding the
   control on non-text fields would remove a meaningful setting. Keep `s` and the
   checkbox on all kinds; at most clarify the hint copy.
3. **Toggle-off semantics: cdx's three-state preservation vs unset-on-off (others).**
   Merge: an untouched field emits **no op** (preserving authored absent/false/true
   exactly — add an authored-presence flag such as `numberedRaw`/`numberedAuthored` to
   the model, since `241u:181` currently destroys it); toggle on emits
   `set: {numbered: true}`; toggle off emits `unset: ["numbered"]` (absent means off,
   keeps YAML tidy). No visible three-state widget needed.
4. **Phase-1 scope: grk's minimal (numbered + bounds gating only) vs gem's companion
   bugs.** Include the Default-on-status hiding and the field-add initial-choices
   gating: same file, same root cause, trivial cost, all lead-verified as real. Do
   **not** include the suggest gating (see #2).
5. **`field.add` accepting `numbered`:** keep the two-step add-then-edit (gem, cdx,
   grk; mus's open question defaults to no). The protocol test encodes this as a
   deliberate choice; widening the envelope buys little.

## Requirement adjustments explicitly called out

| # | Original | Adjustment | Why |
| --- | --- | --- | --- |
| R1 | "Every field (or sub-field) specific to a bob [[type]]" | Scope to **authored, species-specific** keys; key the rule to **property-card species** (which includes untyped hubs `bank.md`, `root.md`), not `type:` presence. Derived, identity, and migration keys appear in `=` read-only with owner and route, never as in-place edits. | Prevents writers that fight owners (`decisions:album-tracks-are-stored-projections`, `decisions:reference-parent-is-projected-eagerly`); includes the two path-canonical hubs the literal wording misses. |
| R2 | Implicit: visible in editor = done | "Editable from `=`" means a **typed bob op with validation, dry-run preview, and exact inverse**, surfaced in that species' editor (modal, chip, or gesture — `!`, `s`, `w`, prose `§` all count). A raw focused row in the generic `+` editor does not count. | `+` has no domain preview, inverse semantics, or catalog/track sync. |
| R3 | Add `numbered` | Add a **Choices-only** control gated on `album_track_numbers_v1`, with authored-presence handling, preview, and undo; keep creation two-step. | Backend contract (lead-verified). |
| R4 | "Get rid of Minimum/Maximum unless truly useful" | **Keep them**; render only on Number fields; collapse six controls to two blank-means-unset inputs. Removing them would strand live vault data (`movies.year`, `subscriptions.amount`) and be a breaking `!` change for zero gain. | 2 of 2 numeric fields use bounds; the complaint is a gating bug. |
| R5 | Decision strand alone | Decision strand **plus a mechanical coverage test**; allow YAML-first shipping only with a filed task bead and a read-only "not yet editable here" row in `=` (cld's deferral valve). | The drift history shows prose rules alone fail; an unconditional co-ship rule would add 10–30% to every schema-key epic and block features. |
| R6 | (implicit single shot) | Phase the work; file beads for the real backend gaps (album top-level keys, record title, prose/notebook contracts) rather than folding them in. | The gaps need new update ops — a different size of work than the plugin repair. |

## Recommended solution

### Phase 1 repairs the Album Schema Card

Album Schema Card repair: bob-plugins only, one agent session. No bob-cli changes, no
release-train implications, no `!`.

1. **Capability + presence in the model** (`241u-plugin-album-header-model.js`): add
   `trackNumbersCapable = capabilities.includes("album_track_numbers_v1")` beside the
   existing capability booleans, and preserve authored presence of `numbered`
   (don't collapse to a plain boolean).
2. **Numbered control**: browse-mode toggle **`n`** on a selected Choices field
   (reuse `schemaToggleSelected`-style wiring; refuse with the existing hint style on
   other kinds), plus a field-edit-stage checkbox labeled **"Number track sections"**,
   rendered only when `field.kind === "choices"` and `trackNumbersCapable`. Ops:
   on → `field.set {set: {numbered: true}}`; off → `field.set {unset: ["numbered"]}`;
   untouched → no op. Add the action to the hint strip and the `⋯` All-actions list.
   When `=` arrives from a Track Card landed on a *choice*, resolve the toggle to the
   owning field (recommended default: yes — the numbered track page is where the user
   just was). Keep the existing dry-run preview as the confirmation text; it already
   lists affected track pages. Have the preview/copy name held ("edited by hand")
   pages so the toggle doesn't look broken — the `status/anchor.md` case is the
   separate FIX `^fix-missing-track-sect-nums`, not this task. Hint copy should teach
   the consequence: numbers follow title order unless the field groups the walk.
   **Placement**: a new fragment modeled on `241yg-plugin-album-schema-walk-by.js`
   (the 72-line `w` toggle) — `241y` is at 977 of the 1000-line fragment limit
   (lead-verified) and cannot absorb this inline.
3. **Kind gating in the field stages** (`242c-plugin-album-schema-edit.js` + the
   draft/op-builder in `241y`): render Minimum/Maximum only when
   `field.kind === "number"`, collapsed to two optional inputs where blank means
   unset (and ensure `schemaBuildStageOp` never emits bound ops for other kinds even
   from a stale draft); hide Default controls when `field.key === "status"`; show
   field-add "Initial choices" only when `newFieldKind === "choices"`. Do **not**
   gate Suggest ([lead finding #2](#resolved-disagreements)). Zero must remain a
   valid bound; never clamp existing records client-side — bob stays the validator
   and reports newly invalid records.
4. **Copy**: replace the three "Edit keys or kinds in YAML (y)" teaching lines with
   "needs a migration (not yet supported)" wording that still offers `y` with a
   warning (renaming keys in YAML orphans record values).
5. **Tests** (existing style, `scripts/test-ledger-tools-album-*.cjs`): numbered
   toggle on/off/no-op across authored absent/false/true; capability-absent hosts
   show no control and emit no op; choice→field resolution; no bound controls on
   non-number kinds; `subscriptions.amount` still writes `{default: 0, min: 0}`; no
   Default on `status`; blank-means-unset diffs.
6. **Docs + sync**: update `docs/albums.md` (bob-plugins) and the bob-cli
   `docs/records.md` numbering recipe to mention the card route (consult
   `sase/memory/docs.md` first); follow the fragments build (`npm run build`,
   `build:check`) and finish with `bob plugins sync` per the repo's AGENTS.md.

[The numbered write-routing diagram](#figure-numbered-write-routing) traces when the
proposed Choices-only, capability-gated control emits an op: untouched fields keep
their authored value, while toggles map to `field.set` set or unset.

<div id="figure-numbered-write-routing">

```mermaid
---
title: "Proposed: when does numbered emit an operation?"
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 16
    wrappingWidth: 220
---
flowchart TD
  ELIGIBLE{{"`**Choices + capability?**<br/>Both required`"}}
  HIDDEN["`**No numbered control**<br/>No operation`"]
  ACTION{{"`**Numbered action?**`"}}
  KEEP["`**Untouched: no operation**<br/>Preserve absent / false / true`"]
  SET["`**field.set**<br/>Set numbered: true`"]
  UNSET["`**field.set**<br/>Unset numbered`"]
  ELIGIBLE -.->|No| HIDDEN
  ELIGIBLE -.->|Yes| ACTION
  ACTION -.->|Untouched| KEEP
  ACTION -.->|Toggle on| SET
  ACTION -.->|Toggle off| UNSET
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class ELIGIBLE,ACTION decision
  class SET,UNSET outcome
  class HIDDEN,KEEP muted
  class ELIGIBLE,ACTION,HIDDEN,KEEP,SET,UNSET proposed
```

*Choices plus album_track_numbers_v1 gate the proposed control; untouched values preserve absence, false, or true, while toggles set true or unset.*

</div>

### Phase 2 adds a decision strand and mechanical guard

- **Decision record** (via `/sase_memory_write`, from the implementing plan — not
  from research): [merged draft below](#merged-decision-draft).
- **bob-cli parity test** (small, one bead): assert every key in `FIELD_KEYS`,
  `ALBUM_RECORD_KEYS`, the album top-level selector keys, and each props
  `contract.settings[].keys` is explicitly classified as
  `Op(name) | Derived(owner) | Identity(route) | Migration | Generic | Deferred(bead)`.
  A new key fails CI until someone decides where it is edited — exactly the
  "don't forget" moment the task asks for. This is cld's option C / gem's guardrail;
  prefer it over cdx's runtime inventory JSON (start test-time, not a new protocol).
- Optional same-bead fix (gem): classify `walk_by` as `Role::Card` in
  `props/roles.rs` so `+` hands off to `=` consistently (verify no props-contract
  consumer depends on the current `loose` role before changing).

#### Merged decision draft

Proposed keyword `card-editors-cover-authored-type-fields`:

> Every authored type-specific key of a property-card species — top-level or nested
> (album field and choice attributes included) — is edited from that species' `=`
> editor through a typed bob op with validation, preview, and exact inverse; chips and
> gestures the editor owns count. Controls render only where bob accepts the setting
> (kind- and capability-gated). Derived, identity, and migration keys appear read-only
> with their owner and route, never as in-place YAML edits. A new authored key ships
> with its editor control in the same epic, or ships YAML-first only with a filed task
> bead and a read-only "not yet editable here" row. Generic keys (`created`, `tags`,
> `aliases`, `template`) stay on `+`. Enforced by the coverage parity test.

### Phase 3 files follow-up beads

File now, implement later. In vault-usage priority order (cld + gem): album
`summary`/`emoji` ops (8/8 albums), `index_group_by.set` (closes the documented
YAML-only gap), `tracks.set` (with created/retired track-page preview; bob stays sole
writer), `index_by`/`index_facets`, record `title.set` (with walk/index replanning),
Prose settings contract (`section_numbers` must renumber body headings atomically, not
just flip YAML), Notebook parent picker, Bank existing-account edits. Each needs new
bob-cli ops — additive capabilities riding the daily release train
(`decisions:bob-cli-releases-ride-a-daily-train`), no `!` expected. None blocks
[Phase 1](#phase-1-repairs-the-album-schema-card).

### Explicitly out of scope

Deleting `min`/`max`; per-page numbered toggles or any Track Card write-back
(`decisions:album-tracks-are-stored-projections`); auto-refusing `numbered` on
unordered status/category fields (Bryan already opted in on `status`; teach the
title-order consequence instead); `^record-to-record-links` and
`^fix-missing-track-sect-nums` (sibling tasks); a 14-species YAML mega-audit; any
universal schema-to-form framework.

## Open questions and recommended defaults

1. **Browse toggle key?** Default: `n`
   ([lead-verified free](#resolved-disagreements); fallback `#`).
2. **Toggle from a selected choice resolves to the owning field?** Default: yes.
3. **Approve the merged decision wording and the deferral valve?** Default: yes as
   [drafted above](#merged-decision-draft); written via `/sase_memory_write` in the
   implementing plan.
4. **Build the coverage parity test now
   ([Phase 2](#phase-2-adds-a-decision-strand-and-mechanical-guard)) or defer?**
   Default: now — it is one small bob-cli test module and is the actual fix for the
   recurring drift.
5. **Record `title` op?** Default: defer to a
   [Phase 3](#phase-3-files-follow-up-beads) bead (gem's position); revisit if
   retitling friction shows up.
6. **Prose/Notebook settings contracts?** Default: defer to Phase 3 beads; the
   focus-a-row shims are acceptable for 39 + 3 notes today.

## Governing decisions

Preserved by this recommendation (all read via the decisions roster):
`album-tracks-are-stored-projections`, `cabinets-absorb-catalogs-at-render-time`,
`album-fields-carry-descriptions`, `album-choices-carry-descriptions`,
`album-editor-reorders-stay-among-siblings-structure-changes-are-explicit`,
`album-subtracks-nest-by-choice-parent`, `reference-parent-is-projected-eagerly`,
`q-and-ctrl-bracket-mirror-esc`, `decision-rules-are-read-at-planning-time`,
`bob-cli-releases-ride-a-daily-train`, `vault-root-is-path-canonical`,
`bank-hub-is-path-canonical-never-area`. No existing decision covers editor coverage;
the proposed strand is new, not a revision.

## Provenance and method

Lead consolidation of five independent research reports (`__cdx`, `__cld`, `__grk`,
`__mus`, `__gem`, all in this directory) plus the lead researcher's own source
verification, 2026-12-09.

Inputs: the five swarm reports in this directory (each researched independently;
grk's rendered routing figures live in
`property_card_species_editor_coverage__grk_assets/`). Lead verification (this
report) re-checked every contested claim directly against bob-cli at `e26c249b`
(schema validation, `field.set`/`field.add` envelopes, capability, suggest
consumers) and the bob-plugins checkout at origin/master (browse keymap across all
`241y*` fragments, 242c stage builders, 241u capability list, fragment line counts),
plus the vault task block and the decisions roster. No vault notes, plugin source,
CLI source, or memory files were modified. The researchers' read-only dry runs (cdx)
confirmed the writer behavior end-to-end; nothing was applied.
