# Choice-Field Rules and Root Albums — Consolidated Design & Architecture Report

> **Research query:** How should the `^choice-field-rules` and `^root-albums` tasks in `~/bob/bob.md` be designed and implemented so the feature is intuitive, reliable, and beautiful? Critique the plan overall—whether it is a good idea and whether a different approach would be better—call out any justified adjustments to the requirements, and conclude with a recommended solution.

![Infographic summarizing the Choice-Field Rules and Root Albums design, requirement adjustments, and phased implementation plan](choice_field_rules_and_root_albums_infographic.png)

## Bottom line

**Verdict:** **BUILD** — implement both features in dependency order (`^choice-field-rules` first, then `^root-albums`, followed by a [host-currency gate and guarded vault migrations](#host-currency-gate-and-live-vault-migrations) for `sase_blog_zettel.md`, `question.md`, and `podcasts.md`), adopting the [eight justified requirement adjustments](#eight-justified-requirement-adjustments) below.

**Yes — both features solve real structural distortions already visible in the live vault, and sequencing `^choice-field-rules` ahead of `^root-albums` is the exact right dependency order.**

1. **Multi-area collections are currently forced to lie about ownership.** `~/bob/podcasts.md` (15 records) and `~/bob/question.md` (0 records, created 2026-12-18) both declare `parent: "[[dev]]"`. That places comedy (`The Pete and Sebastian Show`), ideas (`TED Radio Hour`), and GTD (`Getting Things Done`, `ProductivityCast`) under `Dev`, hides them from `fun.md` and `gtd.md`, and forced `question.md` to duplicate the vault's top-level areas as a hand-kept `topic` choices field (`dev`, `job`, `gtd`, `cash`, `body`, `love`, plus `ideas`, which is not an area).
2. **Choice-driven field dependencies already exist informally in 6 of the 9 vault albums.** In `word_of_the_day` (`used` → *"set the date we used it"*), `subscriptions` (`cancelled` → *"set the ended date"*; `yearly` → *"set renews"*), `movies` and `tv` (`watched` → *"add a verdict"*), `sase_blog_zettel` (`to_write`/`placed` → `role`; `fold`/`placed` → `placement`), and the planned `question` album (`paperclip` → `area: "[[dev]]"`), choice descriptions currently carry prose reminders because the schema cannot express the dependency.
3. **Today's capture picker has a verified blind spot that choice rules close cleanly.** Probing the installed CLI on `sase_blog_zettel` with a draft containing `status:: to_write`, `claim`, and `section:: intro` returns `ok: true`, `missing: []` in `capture-parse`, and zero candidates from `capture-complete -n` — yet `capture -d` subsequently fails with `prose_role_required`. Making conditional requirements visible to the shared field planner prompts at the exact moment a choice makes a field mandatory.

**Date:** 2026-12-18  
**Tasks:** `~/bob/bob.md#^choice-field-rules` (blocks `^root-albums`) and `~/bob/bob.md#^root-albums`  
**Scope:** `bob-cli`, `bob-plugins` (`bob-ledger-tools`), `bob-mac-capture`, and the Bob vault (`~/bob/`)  
**Governing Decisions Cited:** `decisions:album-choices-carry-descriptions`, `decisions:album-fields-carry-descriptions`, `decisions:album-subtracks-nest-by-choice-parent`, `decisions:album-tracks-are-stored-projections`, `decisions:album-editor-reorders-stay-among-siblings-structure-changes-are-explicit`, `decisions:areas-hang-from-the-vault-root`, `decisions:vault-root-is-path-canonical`, `decisions:cabinets-absorb-catalogs-at-render-time`, `decisions:card-editors-cover-authored-type-fields`, `decisions:placement-facts-live-on-the-record`, `decisions:prose-albums-bind-one-authored-note`, `decisions:mac-capture-is-a-thin-client`, `decisions:capture-keystrokes-have-latency-budgets`, `decisions:q-and-ctrl-bracket-mirror-esc`, `decisions:bob-cli-releases-ride-a-daily-train`.

---

## Critique of alternative approaches

| Alternative considered | Why the recommended design beats it |
| --- | --- |
| **1. Keep albums under `[[dev]]` and add a generic `values: link` `area` field** | Verified in a disposable vault fixture: `values: link` offers non-areas (`root.md`, the album itself, projects), accepts nonexistent targets (`area:: bogus`) on dry-run, cannot group `]n` record walks, and still leaves `dev.md` falsely owning non-Dev records while `gtd.md` and `fun.md` show nothing. |
| **2. Split cross-area collections into one album per area (`dev_questions`, `job_questions`, …)** | Duplicates schemas across areas, fractures the single `@question/` route and unified `]n` walk ring, and forces an upfront routing choice before typing the item. |
| **3. Keep rule-assigned values virtual (computed at read time, omitted from record YAML)** | Breaks raw Markdown, `.base` views (`question.base`, `podcasts.base`), Dataview, backlinks, and native Properties unless every reader re-implements rule evaluation. Materializing `set` values into record frontmatter keeps every file self-describing. |
| **4. Build a general boolean/expression DSL (`when: status == placed && role == fold`)** | High complexity and poor UX reversibility for zero vault gain. Cross-record checks (whether a prose section has an active anchor) belong in Rust (`prose_rules.rs`), while every single-record rule across all 9 live albums triggers cleanly from a single choice key. |
| **5. Add a `root: true` flag instead of `parent: "[[root]]"`** | Breaks Bob's universal `parent:` tree (`decisions:areas-hang-from-the-vault-root`, `decisions:vault-root-is-path-canonical`) and overloads project `root: true` (`glossary:root-note`). `parent: "[[root]]"` integrates naturally with `bob albums create root <stem>` and Root Card `Branches`. |

---

## Eight justified requirement adjustments

Auditing all **9 albums**, **316 records**, and **18 area notes** in `~/bob/`, alongside the source code of `bob-cli`, `bob-plugins`, and `bob-mac-capture`, justifies eight concrete adjustments to the literal task wording.

### Use single-record role and placement rules on the prose album

**Do NOT add `role: fold → require host` on `sase_blog_zettel.md`; use single-record rules for `role` and `placement` instead.** Across the 76 live records in `~/bob/sase_blog_zettel/` (68 `to_write`, 5 `placed`, 3 `cut`), 50 folds carry `host`, **3 `to_write` folds in `intro` (`inspired_by_the_sase_paper`, `swes_build_the_software_factory`, `teach_to_learn_quote`) legitimately have no `host`** because `intro` has no anchor (`docs/records.md` line 1087; `prose_rules.rs`), 53/53 folds carry `placement`, 5/5 `placed` beats carry `role` + `placement`, and 14/17 `to_write` anchors omit `placement`. A blanket `fold → require host` rule would break those 3 valid `intro` folds. Instead, author:

- `status.to_write` → `rules: { require: [role] }`
- `status.placed` → `rules: { require: [role, placement] }`
- `role.fold` → `rules: { require: [placement] }`

All **76/76 live records pass with zero edits**, `capture-complete -n` immediately closes the [`prose_role_required` blind spot](#bottom-line), and cross-record `host` validation stays in `prose_rules.rs`. [The missing-role capture diagram](#figure-missing-role) compares today's picker offering no suggestion before the dry run fails against the proposed picker prompting for Role upon choosing "To write".

<div id="figure-missing-role">

```mermaid
---
title: "When does capture catch a missing role?"
accTitle: "When does capture catch a missing role?"
accDescr: "A To write draft gets no role prompt today and fails a dry run. The proposed picker prompts for Role and, for Fold, for missing Placement."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 22
    wrappingWidth: 250
---
flowchart TB
  subgraph NEXT["Proposed"]
    direction TB
    D2["`**To write**<br/>Role missing`"]
    P2["`**Field planner**<br/>Role required`"]
    C2["`**Picker**<br/>Choose a role`"]
    F2["`**Placement**<br/>Prompt if empty`"]
    D2 -.->|Evaluate choice| P2
    P2 -.->|Ask for next field| C2
    C2 -.->|Choose Fold| F2
  end
  subgraph NOW["Today"]
    direction TB
    D1["`**To write**<br/>Role missing`"]
    P1["`**Parser**<br/>Nothing missing`"]
    C1["`**Picker**<br/>No suggestions`"]
    F1["`**Dry run fails**<br/>Role required`"]
    D1 -->|Parse draft| P1
    P1 -->|Ask for next field| C1
    C1 -.->|Try dry run| F1
  end
  style NOW fill:none,stroke:#3B78C2,stroke-width:1.5px
  style NEXT fill:none,stroke:#2E7D4F,stroke-width:1.5px,stroke-dasharray:5 3
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class D1,P1,C1,D2 focus
  class F1 risk
  class P2,C2,F2 outcome
  class D2,P2,C2,F2 proposed
```

_Choosing “To write” would prompt for Role during capture, and choosing Fold would prompt for Placement if it’s missing._

</div>

### Scope initial rules to single-value choices with opt-in completeness

**Scope v1 rules to `rules: { set, require }` on single-value `Choices` entries, paired with an opt-in field-level `always_sets: [<field>]` completeness guard.** Multi-select (`list: true`) choice fields cannot carry rules (two selected choices could assign conflicting areas). Nesting `set` and `require` under one `rules:` key on the choice entry (`CHOICE_ENTRY_KEYS`) avoids mandatory `keep` boilerplate on unrelated choices (e.g., `adventures` `category.home → set setting: indoor` need not touch the other 8 categories), while an optional field-level `always_sets: [area]` on `question.md`'s `topic` field enforces *"links every topic to a specific area"* at schema time and auto-prompts for `Area` whenever a new topic is added in the [Schema Card](#obsidian-album-schema-card-experience).

### Preserve the question stem and topic walk while defaulting podcasts to area

**Preserve `question.md`'s singular stem (`question.md` / `@question/`) and explicit `walk_by: topic`, while `podcasts.md` omits `walk_by` to use the automatic `area` walk.** The live vault file is `~/bob/question.md` (not `questions.md`), with 7 untouched `bob:track v1` pages under `question/tracks/topic/*.md` and **zero external inbound links** anywhere in `~/bob/`. Keeping `topic: required: true`, `always_sets: [area]`, and `walk_by: topic` preserves topical grouping and track pages (`question/tracks/topic/paperclip.md`) while `bob albums sync` cleanly retires the 7 unused area-copy track files. Leaving `walk_by` absent on `podcasts.md` exercises the automatic root-album `area` walk default; add `walk_by: false` as an explicit flat-walk opt-out if a future root album wants title order.

### Project root-album slices into Area Cards at render time

**Project root-album slices into Area Cards at render time — never write record-dependent rows into area notes' stored `## Albums` callouts.** `docs/records.md` line 154 establishes that *"Record capture and `records new|update` never rewrite owner notes."* Writing root albums into `gtd.md` or `fun.md`'s stored `[!albums]` callout when the first record links there would make area notes go stale (`album_catalog_stale`) on ordinary record captures and churn git history. Instead, `bob albums list -f json` emits per-area `slices[]`, and `241al-plugin-cabinet-host-catalogs.js` mounts the [Area Card Albums cabinet](#storage-versus-render-time-projection-across-cards) whenever `ownedRows + sliceRows > 0` (even on areas with zero structurally owned albums, such as `gtd.md`), omitting zero-count slices in accordance with Bob's no-zero card rule.

### Rely on the Root Card Branches cabinet instead of a root Albums catalog

**Keep `root.md` free of a stored `## Albums` callout or separate `Albums` cabinet; rely on the Root Card's derived `Branches` cabinet.** `decisions:vault-root-is-path-canonical` and `docs/reference/plugins/root-card.md` place every direct child of `root.md` in `LIFE` (areas), `TIME` (`all_time.md`), or `Branches` (all other direct children, currently `type.md` and `legacy_org.md`) **exactly once**. Because root albums have `parent: "[[root]]"`, `241td-plugin-cabinet-branches.js` automatically lists `Podcasts` and `Questions` (even when `question.md` has 0 records) with zero bytes written to `root.md` and no duplicate cabinet.

### Enforce the root-to-area biconditional and direct-area attribution

**Enforce the strict biconditional `parent: "[[root]]"` ⇔ scalar `required: true` `area` (`values: area`), exclude inbox areas, and attribute counts strictly to the direct area.** Validate exact path `root.md` via `vault_root::is_vault_root_path` (never nested `*/root.md`), refuse `values: area` on non-root albums (`album_area_needs_root`) and `parent: "[[root]]"` without scalar required `area` (`album_root_needs_area`), and disallow `default:` on `area` so records are never silently misfiled. Exclude the 5 triage inbox notes via Bob's existing `is_inbox_note` classifier (`inbox`, `mac_inbox`, `gkeep_inbox`, `gmail_inbox`, `meet_inbox`), leaving the 6 top-level life areas and 7 semantic sub-areas (`recur`, `gtd_daily`, `abby`, `family`, `fun`, `kelly`, `vacation`). Do **not** roll sub-area records (`[[fun]]`) up into ancestor cabinets (`love.md`), matching `glossary:area-card`.

### Separate capture contradiction refusal from update cascade

**Distinguish capture contradiction refusal from update source-change cascade.** In `bob capture` / `bob records new`, omit-or-equal succeeds and an explicit contradiction (`topic:: paperclip` + `area:: [[job]]`) **refuses** (`record_rule_mismatch`) rather than silently discarding user-typed text. In `bob records update` / [Record Card](#obsidian-record-card-experience), changing the **controlling choice** (`topic`) without specifying `area` **auto-cascades** `area` in the same transaction (recording the prior `area` in `inverse_ops` so Undo `u` reverts both atomically), while directly editing a currently rule-locked target (`area`) refuses with `record_rule_locked` and routes focus to `topic`.

### Extend existing schema ops and keep capture field states compatible

**Extend existing `choice.set` / `choice.add` and `field.set` / `field.add` ops rather than inventing new protocol verbs, and keep `CaptureRecordField.state` backward-compatible.** `src/native/props/editor_coverage.rs` enforces parity across `CHOICE_ENTRY_KEYS` and `FIELD_KEYS` (`decisions:card-editors-cover-authored-type-fields`), and marks `field_identity.kind` as `Coverage::Migration` (there is no `field.set_type` op). Carrying `"rules"` on `choice.set`/`choice.add` and `"always_sets"` on `field.set`/`field.add` keeps `ALBUM_UPDATE_OP_NAMES` minimal with exact `RestoreSpan` Undo. Likewise, keeping `CaptureRecordField.state` within `"set" | "default" | "missing" | "invalid" | "none"` while setting `source: "rule"`, effective `required: true`, and additive `rule_by` metadata keeps `CaptureRecordPresentation.swift` working cleanly across version skew.

---

## Resolution of cross-report disagreements

The three independent reports (`cdx`, `grk`, `gem`) agreed on the overall **BUILD** verdict, single-choice-only triggers, materialized YAML values, direct-area-only counts, and the host-currency deployment order (`decisions:bob-cli-releases-ride-a-daily-train`). Their five substantive disagreements resolve as follows:

| Topic | `cdx` | `grk` | `gem` | Consolidated Resolution |
| --- | --- | --- | --- | --- |
| **Rule keys & sibling completeness** | `sets`, `requires`, plus opt-in field `always_sets: [area]` | `assign`, `clear`, `require`, plus mandatory `keep` on all siblings | `rules: { set, require }`, no sibling completeness key | **`rules: { set, require }` on choices + opt-in `always_sets: [...]` on the field.** Keeps `CHOICE_ENTRY_KEYS` to one new key (`rules`), avoids noisy `keep` boilerplate on partial mappings, and enforces 100% topic→area coverage on `question.md`. |
| **`sase_blog_zettel` pilot rules** | Synthesize `to_write`/`placed → require role` from `prose:` binding only | `role.anchor → clear: [host]` only | Authored `to_write → require [role]`, `placed → require [role, placement]`, `fold → require [placement]` | **Author the three `require` rules (`gem`) on `sase_blog_zettel.md`.** Verified 0/76 record violations; exercises real authored rules in [Phase 1](#core-cli-choice-field-rules); fixes `cdx`'s live `capture-complete -n` missing-`role` blind spot; `prose_rules.rs` already owns `host`. |
| **Area cabinet storage vs render-time projection** | Write stored `[!albums]` rows into linked area notes via `bob albums sync`; show `0 here` for empty mapped topics | Render-time `slices[]` only (`count > 0`); zero writes to area notes | Render-time `by_area[]` only (`count > 0`); zero writes to area notes | **Render-time `slices[]` (`count > 0`) with zero writes to area notes (`grk` + `gem`).** Stored rows in area notes violate `docs/records.md`'s rule that record writes never make owner notes stale, and `count > 0` honors Bob's no-zero card rule. |
| **`root.md` & Root Card display** | No `## Albums` on `root.md`; Root Card `Branches` lists root albums | No `## Albums` on `root.md`; Root Card `Branches` lists root albums | Add stored `## Albums` to `root.md` + new `Albums` cabinet on Root Card | **Use existing Root Card `Branches` (`cdx` + `grk`).** `241td-plugin-cabinet-branches.js` already derives every non-area, non-`all_time` direct child of `root.md` once; adding an `Albums` cabinet would duplicate rows or alter `root.md`'s contract. |
| **`question.md` `topic` & `walk_by`, and `podcasts.md` records** | Keep `topic: required: true` and `walk_by: topic`; audited real 15 podcasts | Keep `topic: required: true` and `walk_by: topic`; audited real 15 podcasts | Make `topic` optional and drop `walk_by: topic`; table listed 10 non-vault podcast titles | **Keep `topic: required: true` + `always_sets: [area]` + `walk_by: topic` on `question.md`, and use the verified 15 live `podcasts/` stems (`cdx` + `grk`).** Flag `topic` optionality as [Open Question 1](#open-questions-with-recommended-defaults) with a clear default. |

---

## Choice-field rules design

Part 1 design for `^choice-field-rules`.

### Schema and static validation

Rules live inside mapping-form choice entries alongside `label`, `parent`, and `description`, with optional field-level `always_sets` on single-value `Choices` fields:

```yaml
# Excerpt from ~/bob/question.md
record:
  noun: question
  label: Question
  dated_notes: true
  fields:
    topic:
      label: Topic
      required: true
      description: Pick the subject or interview track this question serves; it sets the life area.
      always_sets: [area]
      values:
        paperclip:
          label: 📎 Paperclip
          description: Questions to ask in the upcoming Paperclip interview.
          rules:
            set:
              area: "[[dev]]"
    area:
      label: Area
      values: area
      required: true
      description: The life area served by this question, filled automatically from its topic.
    ask:
      label: Ask
      required: true
      description: The exact question to answer or revisit, phrased as a standalone question.
    answer:
      label: Answer
      description: The current best answer in brief; leave empty until resolved.
```

```yaml
# Excerpt from ~/bob/sase_blog_zettel.md (0/76 existing records broken)
    status:
      required: true
      numbered: true
      description: "Where this stands: triage each seed once, then mark it Placed when the piece covers it."
      values:
        seed:
          label: 🌱 Seed
          description: Not yet triaged for this piece.
        to_write:
          label: ✍️ To write
          description: Triaged and wanted; its prose isn't in the piece yet.
          rules:
            require: [role]
        placed:
          label: 📌 Placed
          description: Covered by prose in the piece, not just linked; edit the piece from now on.
          rules:
            require: [role, placement]
        later:
          label: ⏭️ Later
          description: Kept for a future piece, not this one.
        cut:
          label: ✂️ Cut
          description: Dropped from this piece, but kept on record.
    role:
      label: Role
      description: Whether this earns its own beat or lives inside another; choose Fold when torn.
      values:
        anchor:
          label: ⚓ Anchor
          description: Earns its own 100–300 word beat because the piece or its folds lean on it.
        fold:
          label: 📎 Fold
          description: Earns 1–3 sentences inside its host anchor's beat.
          rules:
            require: [placement]
```

**Static schema invariants (`src/native/records/schema.rs` & `albums/registry.rs`) — errors hold the album without affecting sibling albums:**

- **Source eligibility (`album_rule_source_invalid`):** `rules:` and `always_sets:` are valid only on `FieldKind::Choices(_)` with `list: false`. Rules never inherit across subtrack choice `parent` edges (`decisions:album-subtracks-nest-by-choice-parent`).
- **Well-formed `rules:` (`album_rule_invalid`):** `rules` must be a non-empty mapping containing only `set` (non-empty mapping of target field key → literal value) and/or `require` (non-empty list of distinct target field keys).
- **Target validity (`album_rule_target_unknown`, `album_rule_self_target`, `album_rule_redundant`):** Every target in `set`, `require`, or `always_sets` must exist in `record.fields`, cannot equal the source field, and cannot appear in both `set` and `require` on the same choice. A `require` targeting a field that is already `required: true` warns in `check` and refuses in `albums update` (`album_rule_require_already_required`).
- **Single writer & acyclic graph (`album_rule_writer_conflict`, `album_rule_cycle`):** At most one source field in an album may `set` a given target field (multiple `require` rules may converge), and no `set` target may itself be a rule-bearing source field that creates a cycle (`A → B → A`), guaranteeing one-pass topological evaluation.
- **Literal validation (`album_rule_value_invalid`, `album_rule_area_missing`):** Every `set` literal must pass the target field's scalar/list validator (`0` and `false` count as non-empty; relative date keywords like `today` are rejected so schemas never change meaning overnight). For `FieldKind::Area`, registry validation verifies the target resolves to a live non-inbox area note.
- **Completeness (`album_rule_incomplete`):** For every target listed in a field's `always_sets`, every declared choice of that field must include a `set` entry for that target.
- **Referential integrity in `bob albums update`:** Removing a field or choice referenced by a rule (`field_referenced_by_rule`, `choice_referenced_by_rule`), changing numeric bounds so an existing `set` literal falls out of range, or enabling `list: true` on a rule source refuses unless the same envelope updates or clears the referencing rule. Include `rules` and `always_sets` in `schema_fingerprint`.

### Runtime evaluation and write contract

```mermaid
---
title: "How does a choice rule resolve another field?"
accTitle: "Choice-field rule evaluation and write contract"
accDescr: "Selecting a choice checks set and require rules, fills omitted targets, refuses conflicting typed values, prompts empty required fields, and writes explicit YAML."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 14
    wrappingWidth: 230
---
flowchart TD
  PICK["`**Pick source choice**<br/>capture or Record Card`"]
  QSET{{"`**Has set rule?**`"}}
  QCONF{{"`**Typed conflict?**`"}}
  FILL["`**Supply fixed value**<br/>skip prompt and lock row`"]
  REFUSE["`**Refuse write**<br/>name choice and repair`"]
  QREQ{{"`**Has require rule?**`"}}
  QEMPTY{{"`**Target still empty?**`"}}
  PROMPT["`**Queue next prompt**<br/>mark required for choice`"]
  WRITE["`**Write explicit YAML**<br/>self-describing record file`"]

  PICK ==> QSET
  QSET -->|Yes| QCONF
  QCONF -.->|"Yes (capture)"| REFUSE
  QCONF -->|No| FILL
  FILL --> WRITE
  QSET -->|No| QREQ
  QREQ -->|Yes| QEMPTY
  QEMPTY -->|Yes| PROMPT
  QEMPTY -->|No| WRITE
  QREQ -->|No| WRITE
  PROMPT --> WRITE

  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3

  class QSET,QCONF,QREQ,QEMPTY decision
  class PICK,FILL,PROMPT,WRITE outcome
  class REFUSE risk
  class FILL,PROMPT,REFUSE proposed
```

*Selecting a choice evaluates its `set` and `require` rules in one shared Rust pass; any non-refused branch (converging arrows mean **any** valid branch) writes explicit fields into record frontmatter so downstream readers need no rule engine. Rendered with `@mermaid-js/mermaid-cli` 12.0.0 PDF config: 837.45 × 980 px, fit 78.0%.*

One pure evaluator (`src/native/records/rules.rs`) serves `records/plan.rs`, `capture_record.rs`, `capture_complete/records.rs`, `records/update_batch.rs`, `records/check.rs`, and `albums/update` dry-run previews, independent of bullet order:

| Operation | Behavior |
| --- | --- |
| **Create / Capture (`bob capture`, `bob records new`)** | Apply ordinary `default:` only to omitted inputs; an active choice's `set` beats a target `default:`. Fill omitted `set` targets before computing missing fields. Accept an explicit target equal to the normalized `set` value; **refuse** a conflicting explicit value or explicit empty (`record_rule_mismatch`) naming the choice and expected value. |
| **Completion (`capture-complete -n` / `-F`)** | Evaluate the **hypothetical** draft after a candidate choice before computing `continuation` (`remaining_missing`), prioritizing an unresolved controlling choice ahead of any target its `always_sets` or `set` rules control. Thus picking `topic: paperclip` skips `area` and jumps straight to `ask`, while picking `status: to_write` on a zettel immediately opens `role`. |
| **Update (`bob records update`, [Record Card](#obsidian-record-card-experience))** | Changing the **source choice** when the target is omitted in that request **auto-cascades** the target to the new `set` value in the same write, reporting the paired change in dry-run preview and `inverse_ops` (one Undo `u` restores both). Directly editing or clearing a currently locked `set` target while its source choice stays active **refuses** (`record_rule_locked`). Clearing an optional source choice leaves the persisted target value untouched. |
| **Existing drift (`bob records check`, unrelated edits)** | Check stored YAML without simulating a fill: flag `record_rule_mismatch` or `record_rule_field_required` as warnings/findings on hand-edited drift. Unrelated note-only edits pass without rewriting fields; edits touching the implicated fields require or apply the consistent state. |

### Capture and Bob Mac Capture experience

**Capture & Bob Mac Capture (`CaptureRecordPresentation.swift`):**

- Typing `First month @question/` opens `Topic`; pressing `Enter` (or `1`) on `📎 Paperclip` fills `Area` (`● Dev · from Paperclip`) without inserting a redundant `- area::` bullet into the draft text, and advances straight to `- ask:: `.
- Wire contract stays backward-compatible: `CaptureRecordField` keeps `state` in `"set" | "default" | "missing" | "invalid" | "none"` (`state: "set"`, `source: "rule"`, `display: "Dev"`, plus additive `rule_by: { field, field_label, choice, choice_label }`), and sets `required: true` (`source: "rule"`) for conditionally required fields so both current and upgraded Mac clients show the exact row visibility and status marks (`decisions:mac-capture-is-a-thin-client`).

### Obsidian Record Card experience

**Obsidian Record Card (`=`, `242q`/`242r`/`242sb`):**

- Choice rows show compact right-aligned rule glosses (`📎 Paperclip` `→ ● Dev`; `📎 Fold` `✦ Placement`).
- Selecting a choice with a `set` rule commits both fields atomically (`Topic → Paperclip · Area → Dev`). On the Record Card body, the locked target row displays `● Dev` with a muted `from Paperclip` tag; pressing `Enter` on that row jumps focus to `Topic` with an inline explanation rather than opening a dead-end text box.
- Selecting a choice whose `require` target is currently empty transitions immediately into that target's stage in the same sheet (generalizing `242sb-plugin-record-card-beats.js`'s `fold → host` multi-step flow) and saves once.

[The locked-area routing diagram](#figure-locked-area) traces both proposed Record Card paths—Enter on a locked Area or a refused direct edit—to Topic, where one change can update both fields.

<div id="figure-locked-area">

```mermaid
---
title: "How can I change a locked Area?"
accTitle: "How can I change a locked Area?"
accDescr: "Either pressing Enter on the locked Area or a refused direct edit leads to Topic. Changing Topic alone updates both fields in one undoable write."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 24
    wrappingWidth: 280
---
flowchart TD
  ROW["`**Proposed Record Card**<br/>Area locked by Topic`"]
  BLOCK["`**Edit refused**<br/>Area stays locked`"]
  SOURCE["`**Topic**<br/>Edit the controlling choice`"]
  SAVE["`**One save**<br/>Topic and Area change together`"]
  REVERT["`**One Undo**<br/>Both prior values return`"]
  ROW -.->|Edit or clear Area| BLOCK
  ROW -.->|Press Enter on Area| SOURCE
  BLOCK -.->|Focus returns to Topic| SOURCE
  SOURCE -.->|Change Topic only| SAVE
  SAVE -.->|Press u| REVERT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class ROW,SOURCE focus
  class BLOCK risk
  class SAVE,REVERT outcome
  class ROW,BLOCK,SOURCE,SAVE,REVERT proposed
```

_On the proposed Record Card, changing Topic updates its locked Area in the same save, and one Undo restores both._

</div>

### Obsidian Album Schema Card experience

**Obsidian Album Schema Card (`=`, `241w`/`241y`):**

- Browse mode paints inline rule pills after choice labels (`📎 Paperclip` `→ ● Dev`; `📎 Fold` `✦ Placement`) and `Always sets: Area` on fields with `always_sets`.
- Inside Add Choice (`c` / `a`) and Edit Choice (`Enter`, or `r` — verified free in `241y-plugin-album-schema-card.js`), a compact **When selected** builder lets Bryan pick `Set value` or `Require field`, pick an eligible target field by digit (`1`–`9`), and — for `Set value` — use that target field's native typed picker (`● Dev` in 1 digit). When `always_sets: [area]` is active on `Topic`, Add Choice automatically includes the `Area` picker step so adding a new topic and its area rule takes one save and one Undo (`choice.add` / `choice.set` + `field.set`).
- Before saving a rule edit on a populated choice, dry-run consequence text reports `N existing records would need review` without mutating records behind Save (`decisions:q-and-ctrl-bracket-mirror-esc`).

---

## Root albums and area field design

Part 2 design for `^root-albums` and `FieldKind::Area`.

### Root album identity and area field contract

Contract for root albums and `values: area`:

- **Exact biconditional:** An album note may declare `parent: "[[root]]"` (resolved strictly to exact vault-root `root.md` via `vault_root::is_vault_root_path`, never basename fallback to nested `*/root.md`) **if and only if** `record.fields` declares a field keyed `area` with `values: area` (`FieldKind::Area`), `required: true`, and `list: false` (`default:` forbidden).
  - `parent: "[[root]]"` without scalar required `area: { values: area }` emits error `album_root_needs_area`.
  - Any non-root album declaring `values: area` emits error `album_area_needs_root`.
  - Both full snapshot discovery (`AlbumRegistry::from_snapshot` / `analyze_direct_parent`) and hot-path route resolution (`resolve_route_head`, using one bounded frontmatter head check on `parent`) enforce the same contract.
  - While `parent` is `[[root]]`, `bob albums update` locks `area` against removal or weakening (`root_album_area_locked`).
- **Scaffolding (`bob albums create root <stem>`):** Update `src/native/albums/create.rs` to accept `root` (`parent_kind = Some("root")`, `owner = Some("root")`, `root = None`), bypass the ordinary area/project catalog-row requirement (`affected.is_empty()` is expected for `root.md`), and auto-scaffold the described required `area` field plus `<stem>.base` in one command.
- **`FieldKind::Area` storage, validation, and completion:**
  - **Storage:** `PropertyStorageKind::String`, written as canonical quoted wikilink (`"[[dev]]"`, `"[[fun]]"`), compatible with Obsidian Properties and `.base` files.
  - **Validation:** Must resolve via `AreaGraph` (`src/native/areas/graph.rs`) to a single existing `LiteKind::Area` note that is **not** an inbox file (`!is_inbox_note`: refuses `inbox`, `mac_inbox`, `gkeep_inbox`, `gmail_inbox`, `meet_inbox` with `record_area_inbox_forbidden`, and projects/non-areas with a teaching message `bob is a project — pick an area`).
  - **Completion (Capture, Record Card, and Zsh `Kind::AreaNote`):**
    1. Top-level life areas in `root.md` forest order (`body`, `cash`, `dev`, `gtd`, `job`, `love`) — six items, each selectable in **one digit (`1`–`6`)** on the Record Card, rendered with the area's hue dot, title, and 1-line summary (reusing the Root Card `LIFE` visual language), with areas already used in the album annotated with their count.
    2. Non-inbox nested sub-areas (`Cash › Recur`, `GTD › GTD Daily`, `Love › Abby`, `Love › Family`, `Love › Fun`, `Love › Kelly`, `Love › Vacation`) in canonical `AreaGraph` outline pre-order, filterable by stem, title, alias, or breadcrumb (`fu` → `● Fun · Love › Fun`).

### Storage versus render-time projection across cards

```mermaid
---
title: "Where does a root album store bytes versus paint slices?"
accTitle: "Root album storage and render-time cabinet projection"
accDescr: "Records store canonical area links inside the root album folder while area notes stay untouched; bob albums list aggregates slices so Area Cards paint root rows at render time."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 14
    wrappingWidth: 220
---
flowchart TB
  subgraph STORED["Stored Vault Markdown"]
    direction LR
    REC["`**Record note**<br/>stores area wikilink`"]
    ALB["`**Root album note**<br/>parent is root.md`"]
    ROOTMD["`**root.md**<br/>no Albums callout`"]
    AREAMD["`**Area note**<br/>owned albums only`"]
    REC -->|member of| ALB
    ALB -->|direct child| ROOTMD
  end

  subgraph REPORT["Read-Only CLI Report"]
    LIST["`**bob albums list**<br/>computes per-area slices`"]
  end

  subgraph CARDS["Obsidian Cards at Render Time"]
    direction LR
    BRANCH["`**Root Card Branches**<br/>lists root albums`"]
    CAB["`**Area Albums cabinet**<br/>owned plus ROOT slice`"]
  end

  ALB ==>|scanned by| LIST
  REC -->|counted by area| LIST
  ROOTMD -->|derived children| BRANCH
  AREAMD -->|absorbed callout| CAB
  LIST -.->|"proposed slice<br/>(count > 0)"| CAB

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3

  class REC,ALB focus
  class LIST,BRANCH,CAB outcome
  class ROOTMD,AREAMD muted
  class ALB,LIST,CAB proposed
  style STORED fill:none,stroke:#3B78C2,stroke-width:1.5px
  style REPORT fill:none,stroke:#2E7D4F,stroke-width:1.5px
  style CARDS fill:none,stroke:#2E7D4F,stroke-width:1.5px
```

*Arrows show data and ownership flow: record edits touch only the root album's folder and `[!records]` index, while `bob albums list -f json` aggregates per-area slices that Area Cards merge at render time alongside any absorbed `[!albums]` callout. Rendered with `@mermaid-js/mermaid-cli` 12.0.0 PDF config: 665.3 × 1177.1 px, fit 75.8%.*

**Area Card Albums Cabinet visual & data design (`bob albums list -f json` + `241al`/`241o`/`241p`):**

- **Report extension:** Each root album entry in `bob albums list -f json` emits `root_album: true`, `parent_kind: "root"`, `walk_by_effective`, `walk_by_origin` (`"authored" | "root_default" | "disabled"`), `needs_area: usize`, and `slices: [{ area_path, area_stem, area_title, count, last_record, lead, first_record_path }]` (satisfying `sum(slice.count) + needs_area == records` without multiplying global `counts`). In CLI human/filter output, `bob albums list` gains a **Root** group, and `-r <area>` remains structural while a dedicated slice view or `--area` flag surfaces shared slices cleanly.
- **Cabinet row anatomy (e.g., inside `dev.md` after migrating `question` with 1 Paperclip question and `podcasts` with 11/15 in Dev):**
  ```text
  ▾ Albums                                     3 albums · 2 root     −2
    🧩 SASE Blog v1
      📇 SASE Blog Zettel            76 zettels · ✍️ 68 to write    1d
    ───────────────────────────────────────────────────────────────────
    🎙️ Podcasts         🌳 ROOT     11 in Dev / 15 · 🎧 7 subscribed 4m
       Podcasts to try, subscriptions, and notes from listening.
    ❓ Questions        🌳 ROOT      1 in Dev / 1                    now
       Questions worth asking and the best answers so far, organized by topic.
  ```
- **Visual & interaction details:**
  - Keep the album's own emoji (`🎙️`, `❓`) as primary identity; add one quiet outlined **`🌳 ROOT`** badge (reusing the Root Card's `tree-deciduous` glyph + `ROOT` kicker register) so root provenance is unmistakable without clashing with album or area icons.
  - Paint the local count in the host area's hue with tabular numerals and the album total as a muted denominator (`11 in Dev / 15`, accessible label `"Podcasts, root album, 11 records in Dev of 15 total"`). Scope the lead status chip, 3-record hover/focus peek, and age chip strictly to that area's slice — never global totals from other areas.
  - Clicking the album title opens the album note (`podcasts.md`); clicking the local count or lead chip opens `first_record_path` (the first record for that area in effective walk order).
  - Areas with zero owned albums (e.g., `gtd.md` with `2 in GTD / 15`, `fun.md` with `2 in Fun / 15` alongside `Movies` and `TV`) mount the Albums cabinet dynamically when `slice.count > 0`; zero-count areas mount nothing, and cold reports omit slice rows rather than painting fake zeros.

[The area-row decision diagram](#figure-area-row) traces the checks showing a proposed root album only for confirmed direct matches and branching to the album or its first local record.

<div id="figure-area-row">

```mermaid
---
title: "When does a root album appear on an Area Card?"
accTitle: "When does a root album appear on an Area Card?"
accDescr: "Either an unavailable report or no matching records hides the row. Otherwise the title opens the album and the count or lead chip opens the first local record."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 28
    wrappingWidth: 250
---
flowchart TD
  REPORT{{"`**Album report available?**`"}}
  MATCH{{"`**Any direct area matches?**`"}}
  OMIT["`**Omit shared row**<br/>No zero count`"]
  ROW["`**Proposed ROOT row**<br/>Local count and total`"]
  ALBUM["`**Album note**<br/>Entire collection`"]
  RECORD["`**First local record**<br/>In walk order`"]
  REPORT -.->|No| OMIT
  REPORT -.->|Yes| MATCH
  MATCH -.->|No| OMIT
  MATCH -.->|Yes, even without owned albums| ROW
  ROW -.->|Click title| ALBUM
  ROW -.->|Click count or chip| RECORD
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class REPORT,MATCH decision
  class OMIT muted
  class ROW,ALBUM,RECORD outcome
  class REPORT,MATCH,OMIT,ROW,ALBUM,RECORD proposed
```

_The proposed card hides the shared row if the report is unavailable or the area has no direct matches._

</div>

### Automatic area walk grouping

- **Resolution rule (`albums/walk.rs`, `albums/grouping.rs`, `albums/mod.rs`, `242t-plugin-record-walk-model.js`):**
  - `walk_by: <field>` (valid single-value `Choices` **or** scalar `FieldKind::Area`) → `effective = Some(<field>)`, `origin = "authored"`.
  - `walk_by: false` → `effective = None` (flat title order), `origin = "disabled"`.
  - `walk_by` absent → `Some("area")` (`origin = "root_default"`) on a root album; `None` (`origin = "none"`) on an ordinary album. (Never write implicit `walk_by: area` into YAML.)
- **Ordering & plugin consumption:** Group `FieldKind::Area` walks by canonical `AreaGraph` outline pre-order (`Body`, `Cash`, `Cash › Recur`, `Dev`, `GTD`, `Job`, `Love`, `Love › Fun`, …), omitting empty areas and placing unresolved/missing links last under `⚠️ Needs area`, with title/path tie-breaking inside each area. Update `242t-plugin-record-walk-model.js` (which currently rejects non-`choices` fields at line 67) to consume Bob's ordered walk groups/area order and tint the Record Card's walk-group rail pill (`242va`) with the area's hue while keeping stored first-body walk lines (`‹ · ↑ · ›`) byte-compatible. Keep `[!records]` index grouping (`index_group_by` / auto-`status`) independent so `podcasts.md` keeps its `Subscribed` / `Unsubscribed` index shelf.

### Proposed glossary strand

To be added at `sase/memory/glossary/root-album.md` via `/sase_memory_write` alongside updating the `parent` sentence in `glossary:album-note`:

> **Root Album** (`root album`)
>
> An [[album-note]] whose `parent` is the exact vault root (`root.md`, `parent: "[[root]]"`), used for collections whose records span multiple life areas (such as `podcasts` and `question`). An album may parent `[[root]]` if and only if its schema declares a required, scalar `area` field of kind `values: area`, so every [[record-note]] links to one existing non-inbox [[area-note]].
>
> The Root Card lists a root album in its derived Branches [[cabinet]], never in a stored `root.md` catalog. Each [[area-card]] whose area has at least one matching record paints a slice row in its Albums cabinet at render time — marked with a `ROOT` badge and showing the area's count alongside the album total — without writing rows into area notes. When `walk_by` is omitted, `[n` / `]n` group records by `area` in area-tree order (`walk_by: false` opts out to title order). A root album is neither a task home nor a [[root-parent]].

---

## Recommended phased implementation and vault migrations

Because older `bob` binaries reject unknown keys in `CHOICE_ENTRY_KEYS`, `FIELD_KEYS`, and `parse_field_kind` (`album_schema_invalid`), ship code across all hosts before editing live vault schemas (`decisions:bob-cli-releases-ride-a-daily-train`).

### Core CLI choice-field rules

**Phase 1 — `bob-cli` Choice-Field Rules (`album_choice_rules_v1`):**

- Parse & validate `rules: { set, require }` on choices and `always_sets` on single-value `Choices` fields (`records/schema.rs`, `albums/registry.rs`, `schema_fingerprint`).
- Implement shared `records/rules.rs` evaluator across `records/plan.rs`, `capture_record.rs` (backward-compatible `state` + `source: "rule"` + `rule_by`), `capture_complete/records.rs` (hypothetical choice evaluation in `next_missing_field` / `-F`), `records/update_batch.rs` (source-change cascade + `inverse_ops`; `record_rule_locked`), and `records/check.rs`.
- Extend `choice.add`, `choice.set`, `field.add`, `field.set` (`albums/update/`) with referential guards, dry-run `newly_invalid` counts, and `props/editor_coverage.rs` parity tests.

### Core CLI area field and root albums

**Phase 2 — `bob-cli` `FieldKind::Area` & Root Albums (`album_area_field_v1`, `root_albums_v1`):**

- Add `values: area` (`PropertyStorageKind::String`, canonical wikilink normalization, `AreaGraph` + `!is_inbox_note` validation, hierarchical completion in `capture_complete` and Zsh `Kind::AreaNote`).
- Enforce the two-way `root.md` ⇔ scalar required `area` contract in `albums/registry.rs` (`analyze_direct_parent` and `resolve_route_head`), scaffold `bob albums create root <stem>` in `albums/create.rs`, lock `area` in `albums/update/`, add `slices[]` to `albums/report.rs`, and add `AreaGraph`-ordered automatic `area` walks + `walk_by: false` in `albums/walk.rs` & `albums/grouping.rs`.

### Capability-gated plugin and Mac Capture updates

**Phase 3 — `bob-plugins` & `bob-mac-capture` (Capability-Gated):**

- **`bob-ledger-tools`:** Schema Card (`241w`/`241y`/`241yg`) rule pills, inline rule builder (`r` / Add Choice auto-step for `always_sets`), `area` kind & `Walk by: Area (root default)`; Record Card (`242n`–`242t`) 1-digit life-area picker with hue dots + nested sub-areas, rule glosses, atomic cascade + Undo, locked-row jump, inline `require` follow-up stage, and `area` walk-group support; Area Card Albums cabinet (`241al`/`241o`/`241p`) render-time `🌳 ROOT` slice rows (`N in <Area> / M`), even when owned count is 0. Deploy with `bob plugins sync`.
- **`bob-mac-capture`:** Render `source == "rule"` (`from <Choice>`), conditional requirement hints, and area hue/breadcrumb candidates in `CaptureRecordPresentation.swift` & UI views. Verify with `scripts/dev/bench_capture` / `Scripts/capture-perf-report` (`decisions:capture-keystrokes-have-latency-budgets`), `Scripts/macos-ci-check`, and exact-SHA macOS GitHub Actions.

### Host-currency gate and live vault migrations

**Phase 4 — Host-Currency Gate, Glossary/Docs, and Live Vault Migrations:**

- Verify `bob-host-currency` confirms `album_choice_rules_v1`, `album_area_field_v1`, and `root_albums_v1` across `apollo`, `athena`, and Mac, plus deployed plugins.
- Publish `glossary:root-album`, `glossary:album-note` update, decision records, and `docs/records.md` + plugin reference updates.
- **Migration A (`~/bob/sase_blog_zettel.md`):** Add the three `require` rules via `bob albums update sase_blog_zettel`; verify `bob records check` reports 0 errors/warnings across all 76 zettels.
- **Migration B (`~/bob/question.md`, 0 records):** Stage `parent: "[[root]]"`, required `area: { values: area }`, `topic` with `always_sets: [area]` and `paperclip` (`label: "📎 Paperclip"`, `rules: { set: { area: "[[dev]]" } }`) replacing the 7 unused area choices, keeping `walk_by: topic`, `ask`, and `answer`. Run `bob albums sync` to remove `question` from `dev.md`'s stored `[!albums]` and delete the 7 unused `question/tracks/topic/{body,cash,dev,gtd,ideas,job,love}.md` track files and create `question/tracks/topic/paperclip.md`.
- **Migration C (`~/bob/podcasts.md`, 15 verified live records):** Atomically stage `parent: "[[root]]"`, required `area: { values: area }` (leaving `walk_by` absent so automatic `area` walk activates, and keeping `category: { required: true, suggest: true }`), and backfill `area` across all 15 records before running `bob albums sync`:

| Target Area | Count | Verified Live Record Stems in `~/bob/podcasts/` (`category`) |
| --- | ---: | --- |
| `"[[dev]]"` | 11 | `ai_daily_brief`, `practical_ai` (`ai`); `corepy`, `python_bytes`, `talk_python` (`python`); `java_pub_house`, `programming_throwdown`, `the_changelog`, `the_stackoverflow_podcast` (`programming`); `techmeme`, `twit` (`tech`) |
| `"[[gtd]]"` | 2 | `gtd_podcast`, `productivity_cast` (`productivity`) |
| `"[[fun]]"` | 2 | `the_pete_and_sebastian_show` (`comedy`), `ted_radio_hour` (`ideas` — see [Open Question 2](#open-questions-with-recommended-defaults)) |

---

## Open questions with recommended defaults

Every design question for `research.9r.plan` has a concrete default so planning can proceed immediately without blocking:

1. **Should `topic` on `question.md` remain `required: true` (with `walk_by: topic`) or become optional (`walk_by` omitted → `area`)?**  
   - **Recommended default:** **Keep `topic: required: true`, `always_sets: [area]`, and `walk_by: topic`.** Matches `question.md`'s current schema (`"organized by topic"`), generates topic tracks (`question/tracks/topic/paperclip.md`), and guarantees filing a question never asks for `Area` separately; adding a new topic in the [Schema Card](#obsidian-album-schema-card-experience) prompts for its `Area` in one digit. *(If Bryan wants ad-hoc topic-less questions without adding a topic first, flip `topic.required` to `false` and remove `walk_by: topic`.)*
2. **Which area should `podcasts/ted_radio_hour.md` (`category: ideas`) map to during the 15-record backfill?**  
   - **Recommended default:** **`"[[fun]]"`** (leisure listening alongside `the_pete_and_sebastian_show`, giving `dev: 11`, `gtd: 2`, `fun: 2`). Surface the [15-row table](#host-currency-gate-and-live-vault-migrations) in the migration plan preview so Bryan can switch `ted_radio_hour` to `"[[dev]]"` or `"[[love]]"` in one line if preferred.
3. **Should `values: area` exclude inbox notes (`inbox`, `*_inbox`) and be restricted strictly to root albums in v1?**  
   - **Recommended default:** **Yes to both.** Exclude `is_inbox_note` triage queues from `FieldKind::Area`, and enforce the literal [two-way `parent: "[[root]]"` ⇔ scalar required `area` (`values: area`) invariant](#root-album-identity-and-area-field-contract) in v1; relaxing `values: area` onto non-root albums later is purely additive.
4. **Should root albums generate stored Area Track pages (`<album>/tracks/area/<area>.md`) in v1?**  
   - **Recommended default:** **No in v1.** `tracks:` remains `Choices`-only (`decisions:album-tracks-are-stored-projections`); clicking a root album title in an [Area Card](#storage-versus-render-time-projection-across-cards) opens the album note, and clicking the area slice count/chip opens the first matching record in that area's walk group. Area tracks can be evaluated later only if chapter-style per-area reading pages are wanted.
