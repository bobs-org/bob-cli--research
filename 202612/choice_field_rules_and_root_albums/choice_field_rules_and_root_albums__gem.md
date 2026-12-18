# Choice-Field Rules and Root Albums — Design & Architecture Research

**Date:** 2026-12-18  
**Scope:** `^choice-field-rules` and `^root-albums` (`~/bob/bob.md` lines 37–44 and 93–103) across `bob-cli`, `bob-plugins`, `bob-mac-capture`, and the Bob vault.  
**Governing Decisions Cited:** `decisions:album-choices-carry-descriptions`, `decisions:album-fields-carry-descriptions`, `decisions:album-subtracks-nest-by-choice-parent`, `decisions:album-tracks-are-stored-projections`, `decisions:album-editor-reorders-stay-among-siblings-structure-changes-are-explicit`, `decisions:areas-hang-from-the-vault-root`, `decisions:vault-root-is-path-canonical`, `decisions:cabinets-absorb-catalogs-at-render-time`, `decisions:card-editors-cover-authored-type-fields`, `decisions:placement-facts-live-on-the-record`, `decisions:prose-albums-bind-one-authored-note`, `decisions:mac-capture-is-a-thin-client`, `decisions:capture-keystrokes-have-latency-budgets`, `decisions:q-and-ctrl-bracket-mirror-esc`, `decisions:bob-cli-releases-ride-a-daily-train`.

---

## 1. Executive Summary & Verdict

Both `^choice-field-rules` and `^root-albums` are strong, natural evolutions of Bob's album model, and sequencing `^choice-field-rules` ahead of `^root-albums` is the right dependency order:

- **Why `^choice-field-rules` earns its keep:** Across the 9 live albums in `~/bob/`, conditional field relationships already exist informally in at least 5 (`sase_blog_zettel`, `word_of_the_day`, `subscriptions`, `movies`, `tv`) plus the upcoming `question` album. First-class, single-choice-field rules simultaneously eliminate redundant typing during capture/editing (`set` auto-fills and locks a target field) and catch missing metadata at the exact moment it becomes mandatory (`require` promotes an optional field and prompts immediately).
- **Why `^root-albums` earns its keep:** Multi-area collections like `podcasts` and `question` currently sit arbitrarily under `parent: "[[dev]]"`. That hides GTD and comedy podcasts from `gtd.md` and `fun.md`, and forced `question.md` to duplicate the vault's Area list as a hand-maintained `topic` choices field (`dev`, `job`, `gtd`, `cash`, `body`, `love`, `ideas`)—losing area colors, hierarchy, backlinks, and live area completion. A dedicated `values: area` field kind plus `parent: "[[root]]"` solves both cleanly.

**However, a direct implementation of the raw task notes would hit several serious traps in the live vault and existing contracts.** Before writing code, eight concrete requirement adjustments are justified—summarized in Section 2 and carried through the recommended solution in Sections 3–6:

1. **`sase_blog_zettel` rules must NOT require `host` on `role: fold`:** 3 of the 76 live records are valid hostless folds in `intro` permitted by `src/native/albums/prose_rules.rs`. Use choice-field rules on `sase_blog_zettel` for `role: fold → require placement`, `status: placed → require [role, placement]`, and `status: to_write → require role` (0/76 records broken), while keeping cross-record `host`/anchor invariants in `prose_rules.rs`.
2. **`question.md` (singular stem) should make `topic` optional and remove its explicit `walk_by: topic`:** With `Paperclip` as the only initial topic, leaving `topic: required: true` would block capturing any non-Paperclip question; leaving `walk_by: topic` would override the root-album auto-walk-by-`area` default.
3. **`podcasts.md` migration requires a 15-record `area` backfill (including a call on `TED Radio Hour` / `ideas`) and should keep `category` as `suggest: true` for v1** unless Bryan explicitly wants to close `category` into a choice list with area rules.
4. **Area Cards should project root albums at render time—never write record-dependent rows into area notes' stored `## Albums` callouts:** Preserves Bob's core invariant (`docs/records.md`, `decisions:cabinets-absorb-catalogs-at-render-time`) that record creation/edits never rewrite area notes, while rendering root albums with clear badges and exact per-area counts even on areas with 0 owned albums.
5. **`root.md` should own a stored `## Albums` callout for `parent: "[[root]]"` albums only**, absorbed into a Root Card Albums cabinet—staying faithful to `decisions:vault-root-is-path-canonical` (direct children of `root.md`, not a vault-wide rollup of area-owned albums).
6. **Clarify the "if and only if" constraint & inbox-area exclusion:** Enforce strictly that `parent: "[[root]]"` is valid *if and only if* the album declares a scalar, required `area` field with `values: area`—while still permitting non-root albums to reuse `values: area` as a general field kind. Exclude inbox areas (`inbox`, `gkeep_inbox`, `gmail_inbox`, `mac_inbox`, `meet_inbox`) from `FieldKind::Area` so the picker stays crisp. Attribute records to their **direct** area (e.g. `fun.md`, not rolled up into `love.md`), matching `glossary:area-card` and owned-album catalog rules.
7. **Give `set` deterministic implication semantics (auto-fill + enforce) and materialize every `set` value into record YAML:** Keeps Obsidian Bases, Dataview, backlinks, and plain Markdown completely self-describing without a read-time rule engine. Ship `set` + `require` in v1 (extensible for `forbid`/`default` later), restricted to single-value choice fields with an acyclic static rule graph.
8. **Support `walk_by: false` as an explicit opt-out on root albums**, and order `FieldKind::Area` walks (and optional Area Tracks) by the vault's canonical `AreaGraph` outline pre-order.

---

## 2. Critique of the Plan & Justified Requirement Adjustments

### 2.1 Is This a Good Idea? What Alternative Approaches Exist?

Before endorsing the design, three legitimate alternative approaches deserve honest comparison:

| Alternative | How it would work | Why the proposed direction beats it |
|---|---|---|
| **Alt 1: Keep albums under areas + add "cross-area tags/links" only** | Leave `podcasts` and `question` under `[[dev]]`; add a plain `values: link` `area` field; no `parent: "[[root]]"`. | Fails the user's real mental model: `dev.md` falsely "owns" comedy podcasts and cash questions, `walk_by` cannot group by a plain `link` field, completion mixes non-area notes into `area`, and `gtd.md`/`fun.md` never surface them. |
| **Alt 2: Make `root-albums` just a frontmatter flag (`root: true`) without `parent: "[[root]]"`** | Keep `parent:` omitted or arbitrary; mark cross-area albums with a boolean flag. | Breaks Bob's universal structural tree where every album has a `parent:` (`decisions:areas-hang-from-the-vault-root`, `decisions:vault-root-is-path-canonical`). `parent: "[[root]]"` already fits `root.md` as the vault root, mirrors top-level areas, and gives `bob albums create root <stem>` a single unified verb. |
| **Alt 3: General predicate expression language for album rules** | Support arbitrary boolean formulas (`when: status == placed && role == fold`) or cross-record queries. | Massive complexity cost for almost no vault gain. Every real single-record rule across Bryan's 9 albums triggers from a single choice value; cross-record invariants (`prose_rules.rs`) need vault/section context that belongs in Rust, not YAML DSLs. |

**Bottom line:** The core plan is sound, tasteful, and structurally aligned with Bob's architecture. Every critique below sharpens edge cases rather than overturning the goal.

### 2.2 Detailed Critique & Justified Adjustments

#### Adjustment 1: `sase_blog_zettel` First Use Case — The `intro` Fold Trap

Auditing all **76 records** in `~/bob/sase_blog_zettel/` yields the exact distribution of `(status, role, host, placement)`:

| `status` | `role` | `host` present | `placement` present | Count | Notes |
|---|---|---|---|---:|---|
| `cut` | *(none)* | No | No | 3 | Dropped beats |
| `placed` | `anchor` | No | Yes | 3 | Live anchors in prose |
| `placed` | `fold` | Yes | Yes | 2 | Live folds in prose |
| `to_write` | `anchor` | No | Yes | 3 | Anchors with explicit cues |
| `to_write` | `anchor` | No | No | 14 | Anchors without cues |
| `to_write` | `fold` | Yes | Yes | 48 | Hosted folds |
| `to_write` | `fold` | **No** | Yes | **3** | **Hostless folds in `intro`** |

`src/native/albums/prose_rules.rs` **already** enforces the prose-album contract:
- `beat_role_required`: active beats (`to_write`, `placed`) must declare `role`.
- `prose_host_on_non_fold`: non-fold beats may not declare `host`.
- `prose_host_required`: folds must declare `host` **only when their section has an active anchor** (explicitly allowing hostless folds in `intro`, which has no anchor).

**Trap avoided:** Adding a naive choice-field rule `role: fold → require host` would **immediately mark 3 valid `intro` folds invalid** and fight `prose_rules.rs`.

**Recommended rules for `sase_blog_zettel` (76/76 live records pass with 0 violations):**
- `role: fold` → `require: [placement]` (53/53 folds carry a placement cue; 14/17 `to_write` anchors rightly omit it—currently unenforced anywhere in `bob-cli`!).
- `status: placed` → `require: [role, placement]` (5/5 placed beats carry both; currently `placement` on `placed` is unenforced!).
- `status: to_write` → `require: [role]` (73/73 active beats obey it; declaring it as a choice-field rule makes `bob capture`, `next_missing_field`, and the Record Card prompt for `role` automatically without duplicating cross-record checks!).

**Clean architectural boundary:** Generic choice-field rules govern **single-record, field-to-field invariants** (`role: fold → require placement`, `topic: paperclip → set area: "[[dev]]"`). `prose_rules.rs` continues to own **cross-record beat invariants** (anchor existence in the same section, host resolution, non-fold host prohibition).

> **Bonus validation across Bryan's other 8 live albums:** Without writing a line of custom Rust, the same two primitives (`set`, `require`) also unlock natural rules Bryan could later add to:
> - `word_of_the_day`: `status: used → require [used_on]`
> - `subscriptions`: `status: cancelled → require [ended]`, `cadence: yearly → require [renews]`
> - `movies` & `tv`: `status: watched → require [verdict]`
> - `adventures`: `category: home → set { setting: indoor }`

#### Adjustment 2: `question.md` Migration — Singular Stem, `topic` Optionality, and `walk_by`

Three concrete details in the live `/home/bryan/bob/question.md` (currently 0 records, created 2026-12-18):
1. **Filename is singular `question.md`** (`stem: question`, `title: Questions`, `noun: question`, plural inferred as `questions`)—not `questions.md`.
2. **`topic` is currently `required: true`:** Today `topic` holds the 7 fake-area choices (`dev`, `job`, `gtd`, `cash`, `body`, `love`, `ideas`). Once `question.md` switches to real topics with `paperclip: Paperclip` as the sole initial topic, keeping `topic: required: true` would **prevent capturing any non-Paperclip question** until a new topic is added to the album schema!
   - **Recommended adjustment:** Make `topic` **optional** (`required: false`), and place `topic` **before `area`** in `record.fields`. Result:
     - Capturing a Paperclip question (`@question/`, pick `topic: paperclip`) **auto-sets `area: "[[dev]]"`** and skips the `area` prompt entirely—zero redundant typing!
     - Capturing an ad-hoc question in `cash` or `body` simply skips `topic` and picks `area` directly—zero schema friction!
     - Whenever a recurring theme emerges (e.g., `sase`, `taxes`, `health`), Bryan presses `=` → `a` on `topic` to add it with its `area` rule in ~4 keypresses.
   - *(Alternative if Bryan wants every question to have a topic: keep `topic: required: true`, seed a small initial topic list or a `general` catchall without an `area` rule, and rely on inline topic creation. Flagged explicitly for Bryan's confirmation.)*
3. **`walk_by: topic` is explicitly set on line 46 of `question.md`:** Under `^root-albums`, root albums only auto-group walks by `area` when `walk_by` is **absent**. Migrating `question.md` should **remove `walk_by: topic`** so `question` inherits the automatic `area` walk grouping (especially if `topic` becomes optional!).

#### Adjustment 3: `podcasts.md` Migration — 15-Record Backfill & `category` Field Choice

Auditing `/home/bryan/bob/podcasts.md` (`parent: "[[dev]]"`, 15 records):
- `category` is currently `suggest: true` (free text, NOT a `Choices` field) with 7 values across 15 records.
- Migrating `podcasts.md` to `parent: "[[root]]"` with required `area` requires backfilling `area` on all 15 records cleanly via a single atomic `bob records update -i` batch (exact 15-record table in Section 4.6):
  - 11 tech podcasts (`ai`, `python`, `programming`, `tech`) → `"[[dev]]"`
  - 2 productivity podcasts (`Getting Things Done`, `ProductivityCast`) → `"[[gtd]]"`
  - 1 comedy podcast (`The Pete and Sebastian Show`) → `"[[fun]]"`
  - 1 ideas podcast (`TED Radio Hour`, `category: ideas`) → **needs Bryan's call** (`[[fun]]` vs `[[love]]` vs `[[dev]]`).
- **Recommended adjustment:** Keep `podcasts.md`'s `category` as `suggest: true` during this migration (matching the task note, which asks for topic→area choice rules on `question`, not on `podcasts`). Note cleanly that Bryan can optionally convert `podcasts.category` to a `Choices` field with area rules later if he wants `category` to auto-set `area`.

#### Adjustment 4: Stored `[!albums]` vs Render-Time Area Cabinet Projection

Today, `bob albums sync` writes stored `## Albums` (`> [!albums]`) callouts strictly into structural owners (`area` / `project` notes), and `docs/records.md` + `decisions:cabinets-absorb-catalogs-at-render-time` uphold two vital invariants:
1. **Owner notes never store dynamic record counts/peeks** ("Counts, dates, freshness, peeks, and colors are never written").
2. **Record writes never rewrite owner notes** ("Record capture and `records new|update` never rewrite owner notes").

If root albums were written into each linked area's stored `## Albums` callout whenever records pointed to that area, **capturing one podcast with `area: [[fun]]` would mark `fun.md` stale and trigger edits across area notes**, causing git noise, sync churn, and stale-state flashes.

**Recommended adjustment:** Keep stored `## Albums` strictly structural (`root.md` owns root albums; areas own their structural albums), and **project root albums into each referenced Area Card's Albums cabinet at render time** using `bob albums list -f json`'s new `by_area` aggregation.
- Works automatically even on areas with **0 structurally owned albums** (`gtd.md`, `fun.md`, `body.md`, `cash.md`, `job.md`): the Area Card's Albums cabinet mounts whenever `ownedRows.length + projectedRootRows.length > 0` (just like `Prose`, `Branches`, `Links`, and `Snapshots` cabinets already mount dynamically without stored callouts!).
- **Trade-off accepted explicitly:** In raw Source mode or plain GitHub preview, `dev.md` won't list `podcasts` or `question` inside its static `[!albums]` block—only `root.md` will. In Obsidian Reading/Live Preview mode (where Area Cards live), every linked area shows them with live area-scoped counts and badges.

#### Adjustment 5: Where Root Albums Appear on `root.md`

`decisions:vault-root-is-path-canonical` rejected *vault-wide rollup cabinets* on `root.md` (so `root.md` does not become a mega-dashboard duplicating every area's albums or projects). Root albums are different: they have `parent: "[[root]]"` and are **direct structural children of `root.md`**, exact siblings of top-level areas.

**Recommended adjustment:**
- Let `bob albums sync` maintain a stored `## Albums` (`> [!albums]`) callout on `root.md` containing **only `parent: "[[root]]"` albums** (2 rows initially: `podcasts`, `question`)—never rolling up area-owned albums like `eat` or `movies`.
- Absorb that callout into an **Albums cabinet** on `root.md`'s Root Card (positioned cleanly right after `Branches`, before `Links` / `Properties`).
- Give `root.md` a canonical browsable home for empty or newly created root albums (like `question` when it has 0 records) while preserving `decisions:vault-root-is-path-canonical`'s anti-rollup rule.

#### Adjustment 6: Refining the "If and Only If" Rule, Sub-Areas, and Inbox Areas

1. **Exact biconditional vs reusable field kind:**
   - **Enforced contract:** An album may set `parent: "[[root]]"` (resolving strictly to `root.md` via `vault_root::is_vault_root_path`) **if and only if** its schema declares a field with key `area`, kind `FieldKind::Area` (`values: area`), `required: true`, and `list: false` (scalar).
   - **Reusable field kind:** Non-root albums (owned by an area or project) **should still be allowed** to declare `values: area` fields (named `area` or anything else, optional or required) when useful. Restricting `values: area` exclusively to root albums would needlessly cripple a clean general field type. *(Call out: if Bryan literally wants the field key `area` reserved exclusively for root albums, that check is a 3-line toggle—recommended default is allowing `values: area` everywhere while requiring scalar required `area` for `parent: "[[root]]"`.)*
2. **Sub-areas vs Inbox areas in `FieldKind::Area`:**
   - The live vault has **18 area notes**: 6 top-level (`body`, `cash`, `dev`, `gtd`, `job`, `love`), 7 non-inbox sub-areas (`recur` under `cash`; `gtd_daily` under `gtd`; `abby`, `family`, `fun`, `kelly`, `vacation` under `love`), and **5 inbox areas** (`inbox` under `gtd`, plus `gkeep_inbox`, `gmail_inbox`, `mac_inbox`, `meet_inbox` under `inbox`).
   - Non-inbox sub-areas MUST be valid (`podcasts` already has a `comedy` show belonging in `[[fun]]`!).
   - **Recommended adjustment:** Exclude **inbox areas** (the `inbox` subtree: `inbox` and any area descending from `inbox`, matching `src/native/meetings/parent.rs` which already rejects inbox parents!) from `FieldKind::Area` validity and completion. Capture queues are triage buffers, never semantic areas for classifying podcasts or questions. *(Also worth confirming with Bryan whether `gtd_daily` should stay selectable or be excluded; keeping non-inbox sub-areas valid by default avoids hardcoding one stem.)*
3. **Direct area attribution (no subtree double-counting):**
   - A podcast with `area: "[[fun]]"` appears in **`fun.md`'s** Albums cabinet (`1 in Fun · 15 total`), **not** rolled up into `love.md`. This matches `glossary:area-card` (*"It does not show inherited policies or subtree counts"*) and matches structurally owned albums (`adventures.md` has `parent: "[[abby]]"` and appears in `abby.md`, not `love.md`).

#### Adjustment 7: `set` Implication Semantics, Materialized YAML, and Static Safety

- **`set` = deterministic implication (auto-fill + enforce):** When `topic: paperclip` declares `rules: { set: { area: "[[dev]]" } }`:
  1. Selecting `topic: paperclip` automatically supplies `area: "[[dev]]"` (zero typing).
  2. Trying to store `topic: paperclip` with `area: "[[cash]]"` (or empty `area`) is **refused** with an explicit rule diagnostic naming `topic: paperclip`.
  3. **`area: "[[dev]]"` is materialized into the record's YAML frontmatter** on write—never kept virtual—so Obsidian Bases, Dataview, backlinks, `bob albums sync`, and raw Markdown stay truthful and self-describing.
- **V1 action set = `set` + `require` (not `default` or `forbid` yet):**
  - `set` and `require` directly satisfy 100% of Bryan's requirements with zero semantic overlap.
  - Shipping both `set` (locked) and `default` (mutable) in v1 would add UI cognitive load for no current vault use case, and `forbid` isn't needed on `sase_blog_zettel` because `prose_rules.rs` already owns `host` rules. Putting `set:` and `require:` under a `rules:` mapping keeps the schema cleanly extensible if `forbid:` or `default:` ever earns a concrete use case.
- **Single-value choice fields only, acyclic static graph:**
  - Rules may only be declared on single-value (`!list`) `Choices` fields (matching *"from a single album record choice field"* and `album_subtracks_v1`).
  - Static schema checks refuse self-targeting (`topic → topic`), cyclic `set` chains (`A → B → A`), unknown target fields, invalid target values (checked with `validate_scalar` / `validate_field_values`), and redundant `set` + `require` on the same target field.

#### Adjustment 8: `walk_by` Defaulting vs Explicit Override vs Explicit Opt-Out (`walk_by: false`)

- Root albums auto-default effective `walk_by` to `"area"` when `walk_by` is **absent**.
- Setting `walk_by: topic` explicitly overrides it.
- Adding **`walk_by: false`** (YAML boolean, which can never collide with field identifiers `[a-z][a-z0-9_]*`) gives root albums an explicit opt-out to a flat alphabetical walk if ever desired, without conflating "absent" with "disabled".

---

## 3. Part 1: Choice-Field Rules (`^choice-field-rules`)

### 3.1 Schema Design & Concrete YAML

Place rules directly on each choice entry inside `record.fields.<choice_field>.values.<choice_key>.rules`, alongside the existing choice metadata keys (`label`, `parent`, `description` per `decisions:album-subtracks-nest-by-choice-parent` and `decisions:album-choices-carry-descriptions`):

```rust
// src/native/records/schema.rs
const CHOICE_ENTRY_KEYS: &[&str] = &["label", "parent", "description", "rules"];
const CHOICE_RULE_KEYS: &[&str] = &["set", "require"];
```

#### Why Choice-Nested `values.<choice>.rules` Beats Alternatives

| Criterion | Choice-nested `values.<k>.rules` (Recommended) | Field-level `fields.<f>.rules.<k>` | Album-level `record.rules: [...]` |
|---|---|---|---|
| **Consistency with existing schema** | Mirrors `parent:` and `description:` inside `values.<k>` | Introduces a second map keyed by choice IDs | New top-level predicate list paradigm |
| **Orphan-key safety** | Impossible by construction | Orphan choice keys possible on YAML hand-edits | Orphan field & choice keys possible |
| **Choice rename / reorder / remove** | Rules ride automatically with the choice entry | Must patch two separate YAML blocks | Must scan and rewrite predicate array |
| **Schema Card locality** | Choice stage edits label, parent, description, and rules together | Requires cross-block edits | Needs a separate global rule editor |
| **Readability on simple choices** | Choices without rules stay plain `seed: Seed` scalars | Slightly flatter `values:` map | Verbose (`- when: ...`) |

#### Concrete YAML Examples

**1. `~/bob/question.md` (root album with `topic → area` `set` rule):**
```yaml
---
type: "[[album]]"
parent: "[[root]]"
summary: Questions to ask, investigate, or prepare for across areas.
emoji: ❓
title: Questions
created: 2026-12-18 09:04
record:
  noun: question
  fields:
    topic:
      label: Topic
      description: Specific subject or interview track
      values:
        paperclip:
          label: Paperclip
          description: Upcoming Paperclip interview questions
          rules:
            set:
              area: "[[dev]]"
    area:
      label: Area
      description: Life area this question belongs to
      values: area
      required: true
    ask:
      label: Question
      description: The question itself
      required: true
    answer:
      label: Answer
      description: Answer or notes once resolved
---
```

**2. `~/bob/sase_blog_zettel.md` (first live use case, 0/76 existing records broken):**
```yaml
    status:
      label: Status
      values:
        seed: Seed
        to_write:
          label: To write
          rules:
            require: [role]
        placed:
          label: Placed
          rules:
            require: [role, placement]
        later: Later
        cut: Cut
      default: seed
    role:
      label: Role
      values:
        anchor: Anchor
        fold:
          label: Fold
          rules:
            require: [placement]
```

*(Note: `set:` accepts a scalar value for scalar target fields and a YAML list for `list: true` target fields; `require:` accepts a non-empty YAML list of distinct target field keys.)*

### 3.2 Rust Data Model & Static Schema Validation

```rust
#[derive(Debug, Clone, PartialEq)]
pub(crate) struct ChoiceRules {
    /// Target field key -> validated canonical value (ordered by target field declaration).
    pub(crate) set: Vec<ChoiceSetRule>,
    /// Target field keys promoted from optional to required when this choice is active.
    pub(crate) require: Vec<String>,
}

#[derive(Debug, Clone, PartialEq)]
pub(crate) struct ChoiceSetRule {
    pub(crate) field: String,
    pub(crate) value: RecordValue,
    /// Canonical formatted string(s) for JSON/UI display and deterministic YAML emission.
    pub(crate) canonical: JsonValue,
}
```

#### Static Schema Validation Rules (checked in `parse_album_record_schema` + `registry.rs`)

| Rule | Diagnostic Code | Rationale |
|---|---|---|
| Source field must be `FieldKind::Choices(_)` with `!field.list` | `album_rule_source_invalid` | Single-choice-field scope; avoids multi-select intra-field conflicts. |
| `rules:` must be a non-empty mapping with keys in `["set", "require"]`; neither `set` nor `require` may be empty | `album_rule_invalid` | Matches Bob's strict schema hygiene (no dead empty maps). |
| Target field must exist in `record.fields` and `target != source_field` | `album_rule_target_unknown` / `album_rule_self_target` | Prevents typos and trivial self-loops. |
| Target field cannot appear in both `set` and `require` on the same choice | `album_rule_redundant` | `set` already guarantees the field is populated. |
| `require` target must be an optional field (`!target.required`) | `album_rule_require_already_required` (warning in `check`, refusal in `albums update`) | Eliminates no-op rules and gives immediate authoring feedback. |
| `set` value must pass `validate_field_values` / `validate_literal_values` for the target field | `album_rule_value_invalid` | Guarantees every rule produces a legal value (and rejects relative dates like `today`/`yesterday` in `set` rules so rules stay deterministic across days!). |
| For `set` targeting `FieldKind::Area`, vault-aware validation verifies the target resolves to a live non-inbox area note in `AreaGraph` | `album_rule_area_missing` | Catches renamed/deleted areas without coupling pure YAML parsing to disk I/O. |
| Directed dependency graph of `source_field -> set_target_field` must be acyclic | `album_rule_cycle` | Guarantees deterministic fixed-point evaluation in at most `fields.len()` passes. |

#### Guardrails in `bob albums update`

Existing schema-mutation ops must respect rule references (just as they already respect `index_by`, `walk_by`, and `prose:`):
- **`field.remove <target>`**: Refused (`field_referenced_by_rule`) if any choice rule targets `<target>` via `set` or `require`, naming the referencing choice(s).
- **`field.set_type` / `field.set_list` / `field.set_bounds` on `<target>`**: Refused if any existing `set` rule's value becomes incompatible with the new field type/shape; `field.set_list true` on a rule *source* field is refused if any of its choices carry rules.
- **`choice.remove <field> <choice>`**: Refused if another field's `set` rule targets `<field> = <choice>` (`choice_referenced_by_rule`).
- **`field.set_required <target> true`**: Either refuses if a `require` rule targets `<target>` or cleanly auto-prunes redundant `require` references in the same batch (with exact `inverse_ops` for Undo)—refusing with a 1-line hint or explicitly listing pruned rules in dry-run preview keeps Undo lossless.

### 3.3 Deterministic Runtime Evaluation Across All Surfaces

```mermaid
---
title: "How do choice-field rules cut typing while keeping YAML self-describing?"
accTitle: "Choice-field rule resolution flow"
accDescr: "Selecting a choice checks for set and require rules, resolves conflicts or prompts for conditionally required fields, and writes materialized values into record YAML."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 18
    wrappingWidth: 240
---
flowchart TD
  PICK["`**Select choice value**<br/>e.g. topic: paperclip or role: fold`"]
  HAS{{"`**Choice has rules?**`"}}
  SET["`**Apply set rule**<br/>Auto-fill target; skip capture prompt`"]
  CONF{{"`**Conflicts with value?**`"}}
  REFUSE["`**Refuse edit**<br/>Name rule source and required value`"]
  REQ["`**Apply require rule**<br/>Promote optional field; prompt next`"]
  YAML["`**Write materialized YAML**<br/>Store explicit fields on the record`"]
  DOWN["`**Consumers read YAML directly**<br/>bob records check, Bases, backlinks`"]

  PICK ==> HAS
  HAS -->|No rules| YAML
  HAS -.->|set rule| SET
  HAS -.->|require rule| REQ
  SET --> CONF
  CONF -.->|Yes| REFUSE
  CONF -->|No| YAML
  REQ --> YAML
  YAML --> DOWN

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3

  class PICK,SET,REQ focus
  class HAS,CONF decision
  class YAML,DOWN outcome
  class SET,REQ,REFUSE proposed
```

*Caption: Selecting a choice evaluates its `set` and `require` rules during capture and editing; any non-conflicting branch writes explicit fields into record YAML so `bob records check`, Obsidian Bases, and backlinks read records directly without evaluating rules.*  
*(Verified with Mermaid CLI 12.0.0 PDF config: 778.5 × 994 px, fit 83.9%.)*

#### Shared Pure Resolver (`src/native/records/rules.rs`)

One pure Rust function `resolve_record_rules(record_type, explicit_inputs, mode)` drives **every** surface—`plan_fields` (capture & `bob records new`), `bob records update` (single & batch), `bob records check`, and `bob albums update` (`newly_invalid` dry-run scan):

1. **Topological fixed-point pass (bounded by `fields.len()`):**
   - Start from the current/effective value of each single-value `Choices` field (explicitly supplied value, else existing value on update, else field `default`).
   - Collect every triggered `set(target, val, provenance)` and `require(target, provenance)` from active choices.
   - **Rule-vs-Rule conflict:** If two active choices both `set` the same target field to *different* values → fail with `record_rule_conflict` naming both source choices (`topic: paperclip` wants `[[dev]]`, `x: y` wants `[[gtd]]`). If they agree on the same value → valid.
   - **Explicit-vs-Rule handling (crucial ergonomic distinction by surface!):**
     - **Create / Capture (`bob records new`, `bob capture`):**
       - If target is absent (or only filled by a generic `field.default`), **apply the rule's `set` value** (`source: "rule"`, `rule_by: { field, choice, label }`). Rule `set` cleanly overrides a lower-priority `field.default`.
       - If the user *explicitly typed* a value equal to the rule's `set` value → valid (no complaint!).
       - If the user *explicitly typed* a *different* value → fail with `record_rule_mismatch` ("`topic: paperclip` requires `area` to be `[[dev]]`, got `[[cash]]`").
     - **Update (`bob records update -s` and `-i`):**
       - **Case A — User changes the *source* choice field** (e.g. `topic` changed to `paperclip`) and did **not** explicitly supply `area` in the same command:
         - **Auto-cascade `area` to `"[[dev]]"`** in the same write! Report the cascaded field in JSON (`cascaded_fields: [{ field: "area", value: "[[dev]]", by: "topic:paperclip" }]`) and include the previous `area` value in `inverse_ops` so Undo (`u`) restores *both* `topic` and `area` cleanly!
         - *Why auto-cascade on source change?* Without auto-cascade, changing a record's `topic` from `sase` to `taxes` via `bob records update question q1 -s topic=taxes` would annoyingly fail with "area must be `[[cash]]`" and force the user to type `-s area=[[cash]]` manually—defeating minimal typing!
       - **Case B — User tries to edit or clear a *locked target* field** directly while its source choice is still active (e.g. `bob records update question q1 -s area=[[cash]]` while `topic` stays `paperclip`):
         - **Refuse** with `record_rule_locked` ("`area` is set to `[[dev]]` by `topic: paperclip`; change or clear `topic` first").
       - **Case C — User clears the *source* choice field** (e.g. `topic` unset):
         - Leave the previously materialized `area: "[[dev]]"` in place (valid, never silently deletes data!).
       - **Case D — Choice triggers `require` on an empty target field** (e.g. `role` set to `fold` when `placement` is empty):
         - Refuse unless the same command/batch also populates `placement` (`record_rule_field_required`, with structured `missing_required_by: [{ field: "placement", by_field: "role", by_choice: "fold" }]` so the Record Card can seamlessly prompt inline!).
     - **Validation (`bob records check` & `bob albums update` dry-run):**
       - Read stored YAML strictly: every triggered `set(target, val)` must match the stored value (`record_rule_mismatch`); every triggered `require(target)` must be non-empty (`record_rule_field_required`).

### 3.4 Minimal-Typing UX Design Across All Three Surfaces

#### Surface A: Album Schema Card (`=`) & `bob albums update` — Authoring Rules in ~4 Keypresses

Per `decisions:card-editors-cover-authored-type-fields`, `src/native/props/editor_coverage.rs` requires every key in `CHOICE_ENTRY_KEYS` to have a typed `bob albums update` op and live Schema Card coverage.

1. **Typed `bob albums update` ops (with lossless `inverse_ops` for Undo):**
   - `choice.rule_set`: `{ op: "choice.rule_set", field, choice, target, value }` (sets/updates one `set` rule on `field.values[choice]`).
   - `choice.rule_unset`: `{ op: "choice.rule_unset", field, choice, target }` (removes one `set` rule).
   - `choice.rule_require`: `{ op: "choice.rule_require", field, choice, target, required: true|false }` (adds/removes `target` in `require`).
   - Also allow optional `rules` inside `choice.add` (`ChoiceDraft`) so adding `Paperclip` **and** its `area → [[dev]]` rule commits in **one atomic write and one Undo step**!
   - Dry-run preview returns `newly_invalid` (count of existing records that violate the proposed rule) and never mutates records behind the user's back.

2. **Schema Card Browse & Stage UX (`241y-plugin-album-schema-card.js`):**
   - **Free hotkey `r`:** Verified unclaimed in `241y-plugin-album-schema-card.js` (`a`, `c`/`C`, `p`, `!`, `s`, `w`, `n`, `b`, `m`, `u`, `y`, `q` are used; `r` is completely free!).
   - **Read-mode visual polish:** Choices carrying rules show a compact, muted rule pill inline after the choice label:
     ```text
     Topic (choices · optional)
       Paperclip   → ● Dev                 Upcoming Paperclip interview questions
     
     Role (choices · optional)
       Anchor
       Fold        ✦ requires Cue
     ```
     (`● Dev` renders using Dev's actual area hue dot from `241af-plugin-areas-data.js`!)
   - **Zero-YAML inline rule builder (inside `a` Add Choice AND `r` Edit Choice Rules):**
     1. Press `=` on `question.md`, navigate to `Topic`, press `a`.
     2. Type `Paperclip`.
     3. Press `Tab` / `r` on the **Rules** row right inside the choice stage:
        - Step 1: Pick target field (`1 Area`, `2 Question`, `3 Answer`) — 1 keypress (`1`).
        - Step 2: Pick action (`1 Set to…`, `2 Require` — `Require` is hidden for already-required `Area`, so `Set to…` is auto-focused immediately!) — 0–1 keypress!
        - Step 3: Target field's **native typed picker** opens immediately! For `Area`, the colored Area Graph picker opens (`d` → `● Dev` → `Enter`). For a `Choices` field, its choice list opens (`1-9`).
     4. Bottom consequence bar confirms: `Adds Paperclip · sets Area → Dev · 0 records affected`. Press `Enter` to commit.
   - **Field-level Rules Matrix:** Pressing `r` while focused on a single-value `Choices` field header opens a clean summary view listing every choice's rules side-by-side (`Paperclip  →  set Area = ● Dev`), letting Bryan audit or add rules across all topics in one sweep.
   - Follows `decisions:q-and-ctrl-bracket-mirror-esc` (`q`, `Ctrl+[`, `Esc` all back out cleanly).

#### Surface B: Capture (`bob capture` & Bob Mac Capture) — Auto-Skip & Live Feedback

Per `decisions:mac-capture-is-a-thin-client` and `decisions:capture-keystrokes-have-latency-budgets`, all rule intelligence lives in `bob-cli`'s JSON (`bob capture-preview` / `bob capture-complete`), and Swift renders the structured payload cleanly with zero duplicated logic:

- **Extended `CaptureRecordField` JSON payload (`src/native/capture_record.rs`):**
  - Add `source: "rule"` alongside `"explicit" | "default" | "missing" | "optional"`.
  - Add optional `rule_by: { field, field_label, choice, choice_label }` (set both when a `set` rule auto-populated the value AND when a `require` rule promoted an optional field to `missing`!).
  - Add `required_effective: bool` (true if `field.required` OR promoted by an active `require` rule).
- **Smart `next_missing_field` (`src/native/capture_complete/records.rs`):**
  - Automatically **skips** any field already satisfied by an active `set` rule (`area` is skipped the instant `topic: paperclip` is picked!).
  - Automatically **queues** any optional field promoted to required by an active `require` rule (`placement` is queued next the instant `role: fold` is picked!).
- **Bob Mac Capture `RecordCardView.swift` visual design:**
  ```text
  ❓ Question · Interview prep
  ┌───────────────────────────────────────────────────────────┐
  │ Topic    Paperclip                                        │
  │ Area     ● Dev  ⚡ from Paperclip                         │
  │ Question _  (required · next)                             │
  │ Answer   optional                                         │
  └───────────────────────────────────────────────────────────┘
  ```
  - When `topic: paperclip` is chosen, the `Area` row smoothly animates from amber "required" to green/neutral `● Dev` with a quiet `⚡ from Paperclip` badge—and the cursor/next-field completion jumps straight to `- ask:: `!
  - When `role: fold` is chosen on `sase_blog_zettel`, `Cue` smoothly highlights with `required by Fold` and `Tab` advances straight to `- placement:: `!
  - Latency impact: rule evaluation is a pure O(F) pass over already-loaded in-memory `RecordType` fields (< 0.1 ms, far inside `decisions:capture-keystrokes-have-latency-budgets`).

#### Surface C: Obsidian Record Card (`=`) — Seamless Cascade & Inline Follow-Up

- **Choice stage preview hints:** Inside the choice picker (`242r-plugin-record-card-typed-stages.js`), choices with rules display a subtle right-aligned gloss:
  - `Paperclip` `→ ● Dev`
  - `Fold` `✦ Cue`
- **Auto-cascade on `set`:** Picking `Paperclip` bundles `field.set topic=paperclip` (and relies on `bob records update`'s auto-cascade or explicit bundled op) in one atomic write, showing a brief status toast `Topic → Paperclip (Area → Dev)`. `u` (Undo) reverts both atomically.
- **Locked target display:** On the Record Card, `Area` displays `● Dev` with a subtle `↳ Topic` pill. Pressing `=` → `Area` while locked shows a calm inline notice (`Set to Dev by Topic: Paperclip — press Enter to change Topic`) instead of a dead-end error.
- **Inline follow-up stage on `require`:** Generalize the exact multi-step stage pattern already proven in `242sb-plugin-record-card-beats.js` (`role: fold → host`)! When picking a choice whose `require` target(s) are currently empty, automatically advance into that target field's stage and commit both `field.set` ops in one atomic `bob records update`.

### 3.5 Capability Gating & Schema Fingerprint

- `src/native/records/schema.rs` strictly rejects unknown keys in `CHOICE_ENTRY_KEYS`, so older `bob` binaries would hold any album containing `rules:` as `album_schema_invalid`.
- Per `decisions:bob-cli-releases-ride-a-daily-train`, ship `bob-cli` first advertising `"album_choice_rules_v1"` in `bob albums list -f json` `capabilities[]`.
- Gate Schema Card rule-authoring affordances in `bob-plugins` on `capabilities.includes("album_choice_rules_v1")` (read-only view falls back gracefully without failing `albumChoiceEntry()`).
- Include `rules` in `album_schema_fingerprint` (domain-separated) so guarded `bob albums update` envelopes never apply across stale schema versions.

---

## 4. Part 2: Area Field Kind & Root Albums (`^root-albums`)

### 4.1 `FieldKind::Area` (`values: area`) — Type, Storage, Validation, Completion

Add `Area` as a first-class built-in field kind alongside `date`, `link`, `url`, and `number`:

```yaml
area:
  label: Area
  values: area
  required: true
```

| Property | Specification |
|---|---|
| **YAML declaration** | `values: area` (parsed in `parse_field_kind` alongside `"date"`, `"link"`, `"url"`, `"number"`). |
| **Storage shape** | `PropertyStorageKind::String` (exact same Obsidian property type as `link` and `text`, so cross-album property-shape clash checks stay harmonious!). |
| **Stored YAML value** | Canonical quoted wikilink `"[[dev]]"`, `"[[fun]]"`, etc. (identical to `parent:` and `FieldKind::Link`, using `link_destination(&index, &area_path)`). |
| **Permissive input parsing** | Accepts bare stem (`dev`), wikilink (`[[dev]]`), quoted wikilink (`"[[dev]]"`), case-insensitive stem (`Dev`), or display title (`Development` if unique)—normalized on write to canonical `"[[stem]]"`. |
| **Validation** | Pure syntax check in `schema.rs` + live `AreaGraph` check (`src/native/areas/graph.rs`) in `plan.rs` / `check.rs` / `records update`: must resolve to an existing `LiteKind::Area` note **outside the `inbox` subtree** (diagnostics: `record_area_unknown`, `record_area_not_area`, `record_area_inbox_forbidden`). |
| **List support** | Allow `list: true` on non-root albums (general reusable kind), while root albums strictly require scalar `list: false` on their mandatory `area` field. |
| **Editor & Schema Card** | Add `"area"` to the `field.set_type` allowed types in `bob albums update` and `241w-plugin-album-schema-model.js` (with capability gate `"album_area_field_v1"`). |

#### First-Class Area Completion Everywhere (Minimal Typing!)

Because `AreaGraph` (`src/native/areas/graph.rs`) already knows every area's canonical tree order, parent, title, emoji/color (`241af-plugin-areas-data.js`), and inbox membership:

1. **Bob Capture Completion (`src/native/capture_complete/records.rs` & Bob Mac Capture):**
   - For `FieldKind::Area`, return all non-inbox areas in **Area Graph pre-order** (top-level areas alphabetically, each followed immediately by its sub-areas with parent context):
     - Value inserted: `[[dev]]` (or bare `dev` normalized on save—inserting `[[dev]]` mirrors `FieldKind::Link` while fuzzy-matching on both stem `dev` and title `Dev`!).
     - Rich candidate metadata: `stem`, `title`, `parent_stem`, `depth`, `hue` / `color_token` (so Mac Capture renders the exact area color dot and nested breadcrumb `Love › Fun`!).
   - Typing `- area:: fu` → immediately matches `● Fun (Love)` → `Enter`!
2. **Obsidian Record Card Area Stage (`242r-plugin-record-card-typed-stages.js`):**
   - Dedicated `area` picker stage (reusing `apiAreas` from `241af-plugin-areas-data.js`):
     - Hierarchical list with real area color dots (`● Body`, `● Cash`, `  ↳ Recur`, `● Dev`, `● GTD`, `● Job`, `● Love`, `  ↳ Abby`, `  ↳ Family`, `  ↳ Fun`, ...).
     - Instant prefix/substring filter as you type (`d` → `Dev`), `j/k` navigation, `1-9` quick jump for top-level / filtered items, `Enter` saves `"[[stem]]"`. Zero brackets or quotes ever typed!
3. **Zsh / CLI Completion (`src/native/completion/providers.rs`):**
   - Add `Kind::AreaNote` (non-inbox areas from `AreaGraph`, with parent gloss like `sub-area of love`) for `bob records new|update -s area=<TAB>`!

### 4.2 Root Album Contract (`parent: "[[root]]"`)

#### Exact Invariant & Discovery Changes

1. **Parent resolution (`src/native/albums/registry.rs`):**
   - Currently `registry.rs` only accepts `LiteKind::Area` and `LiteKind::Project { .. }` as album parents; any other note emits `album_parent_unsupported`.
   - Extend `registry.rs` using `crate::native::vault_root::is_vault_root_path(&parent_path)` (per `decisions:vault-root-is-path-canonical` — strictly exact-path `root.md`, never a nested copy!):
     - When `is_vault_root_path(&parent_path)`:
       - Set `parent_kind: Some("root")`, `is_root_album: true`, `root_area: None`.
       - **Validate the mandatory `area` field contract:** The album's `RecordType` MUST contain a field keyed `"area"` with `matches!(field.kind, FieldKind::Area)`, `field.required == true`, and `!field.list`.
       - If missing or misconfigured, emit a clear error finding (`album_root_area_field_required`, severity `error`, holding the album from writes until fixed, with actionable suggestion: *"Root albums require a scalar required `area` field with `values: area`"*).
2. **Creating a Root Album (`bob albums create root <stem>`):**
   - Update `src/native/albums/create.rs` (lines 530–580) to accept `root` / `[[root]]` when it resolves via `is_vault_root_path`.
   - **Minimal-typing scaffolding:** When creating a root album, automatically scaffold the required `area` field (`area: { label: Area, values: area, required: true }`) in the generated `record.fields` block so `bob albums create root quotes --noun quote --summary "..."` works in **one command** with zero manual YAML editing!
   - Add `root` (with gloss `vault root · root album`) to `Kind::AlbumParent` completion (`src/native/completion/providers.rs`).
3. **Schema-edit guardrails (`bob albums update`):**
   - While an album's `parent` is `[[root]]`:
     - Refuse `field.remove area` (`root_album_area_locked`).
     - Refuse `field.set_type area <not-area>` (`root_album_area_locked`).
     - Refuse `field.set_required area false` (`root_album_area_locked`).
     - Refuse `field.set_list area true` (`root_album_area_locked`).
   - Clear hint on all four: *"Root albums require a scalar required `area` field; reparent the album off `[[root]]` in YAML first."*
4. **Cross-cutting compatibility audit (checked across `bob-cli`):**
   - `src/native/props/roles.rs`: Album `parent` is already `Role::Identity` (locked in Properties cabinet)—no conflict.
   - `src/native/albums/output.rs`: `bob albums list` groups albums by root area; add a dedicated top-level **`Root`** group (or `root.md` header) for `parent_kind == Some("root")`, plus `--area <stem>` filtering that matches both owned albums under that area AND root albums containing records in that area (with clear `[root]` marker in text output).
   - `src/native/albums/report.rs` & `241l-plugin-album-data.js`: `parent_kind` is already `Option<&'static str>` in Rust and `albumNullableString` in JS—returning `"root"` is completely wire-compatible!

### 4.3 Automatic `walk_by: area`, Area Outline Ordering, and Optional Area Tracks

#### Walk & Index Grouping for `FieldKind::Area`

Today `walk_field()` (`src/native/albums/walk.rs`), `grouping.rs`, `mod.rs` (`effective_selector`), and `ops.rs` (`apply_walk_by_set`) accept **only** single-value `FieldKind::Choices(_)`.

Extend grouping cleanly to accept **both** single-value `FieldKind::Choices(_)` AND scalar `FieldKind::Area`:
- **Group ordering for `FieldKind::Area`:** Reuse `AreaGraph` (`src/native/areas/graph.rs`) in **canonical outline pre-order** (top-level areas alphabetically: `Body`, `Cash`, `Cash › Recur`, `Dev`, `GTD`, `Job`, `Love`, `Love › Abby`, `Love › Fun`, ...)—identical in spirit to `ChoiceOutline`!
  - Groups are only emitted for **occupied areas** (areas that have ≥1 record in the album), keeping walks and indexes compact and clean.
  - Records with an unresolved/missing area (e.g., broken link during a check) land in the standard `Needs area` tail group (matching `Needs <field>` for choice fields).
- **Effective `walk_by` resolution on root albums:**
  ```text
  walk_by: <field>   --> effective = Some(<field>),  walk_by_source = "authored"
  walk_by: false     --> effective = None (flat),    walk_by_source = "disabled"
  walk_by: (absent)  --> if is_root_album {
                           effective = Some("area"), walk_by_source = "root_default"
                         } else {
                           effective = None (flat),  walk_by_source = "none"
                         }
  ```
- **Record Walk Group Rail (`242va-plugin-record-walk-group-rail.js`)**: Already consumes `walk.group` generically! With `walk_by = "area"`, `[N` and `]N` jump smoothly between areas (`⏮ Dev   ▮■▮   GTD ⏭`), and the Record Card can optionally tint the area group pill with that area's hue!
- **Album Schema Card `Walk by` line (`241yg-plugin-album-schema-walk-by.js`)**:
  - Displays `Walk by: Area (root default)` when omitted on a root album.
  - Pressing `w` lets Bryan pick any single-value `Choices` field, `Area (root default)`, or `None (flat)` (which writes `walk_by: false` on a root album, or unsets `walk_by` on a normal album).
- **`index_group_by` & `[!records]` index (`src/native/albums/index.rs`)**:
  - Allowing scalar `FieldKind::Area` as a valid `index_group_by` (and optionally defaulting `[!records]` headings on root albums when `index_by` is absent, just like `podcasts` and `question` which have no `index_by`!) makes `podcasts.md`'s and `question.md`'s `[!records]` index automatically grouped by Area (`### Dev (11)`, `### GTD (2)`, `### Fun (1)`)!
  - *Check:* On `podcasts.md`, `index_by` is `status` (`listening`, `occasional`, `queued`, `paused`, `dropped`), so its `[!records]` stays grouped by `status` unless `index_group_by: area` is set, while its **walk** groups by `area` automatically! On `question.md`, `index_by` is absent, so `question.md` can cleanly group its index by `area` too (or keep flat until `index_group_by: area` is set—recommended: keep `[!records]` defaulting rules untouched unless `index_group_by: area` is explicitly supported and chosen, so existing `index_by` semantics stay completely predictable!).
- **Bonus — Area Tracks (`tracks: [area]` or `tracks: true`):**
  - Extending `src/native/albums/tracks.rs` to support scalar `FieldKind::Area` (producing `<album>/tracks/area/dev.md` or `<album>/tracks/area/love/fun.md` using the exact nested subtrack layout from `decisions:album-subtracks-nest-by-choice-parent` and `decisions:album-tracks-are-stored-projections`) is a natural phase-2 follow-up: clicking a root album inside `dev.md`'s Albums cabinet can land directly on `podcasts/tracks/area/dev.md`!

### 4.4 Area Albums Cabinet & Root Card Visual Design

```mermaid
---
title: "How do root albums appear in Area Cards without rewriting area notes?"
accTitle: "Root album storage versus render-time Area Card projection"
accDescr: "Root albums live structurally under root.md while records store area links. bob albums list aggregates per-area counts so Area Cards merge root albums at render time without modifying area Markdown."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 14
    wrappingWidth: 260
---
flowchart TB
  subgraph VAULT["Vault Markdown (Stored)"]
    direction LR
    AREAMD["`**Area notes**<br/>Stored Albums keeps owned rows only`"]
    ALBUM["`**Root album + records**<br/>parent: root; records store area links`"]
    ROOT["`**root.md**<br/>Stored Albums lists root albums`"]
    ALBUM -->|structural owner| ROOT
  end

  subgraph CLI["bob-cli Report (Read-Only)"]
    direction LR
    LIST["`**bob albums list -f json**<br/>Aggregates by_area counts, peeks, freshness`"]
  end

  subgraph UI["Obsidian Cards (Render-Time)"]
    direction LR
    AREACARD["`**Area Card Albums cabinet**<br/>Owned rows plus root-badged rows`"]
    ROOTCARD["`**Root Card Albums cabinet**<br/>Root albums with area distribution dots`"]
  end

  AREAMD -->|absorbed by| AREACARD
  ALBUM -->|scanned per area| LIST
  ROOT -->|absorbed by| ROOTCARD
  LIST -.->|projects by_area| AREACARD
  LIST -.->|decorates totals| ROOTCARD

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3

  class ROOT,ALBUM focus
  class AREAMD muted
  class LIST,ROOTCARD,AREACARD outcome
  class ALBUM,LIST,ROOTCARD,AREACARD proposed
  style VAULT fill:none,stroke:#3B78C2,stroke-width:1.5px
  style CLI fill:none,stroke:#2E7D4F,stroke-width:1.5px
  style UI fill:none,stroke:#2E7D4F,stroke-width:1.5px
```

*Caption: Record writes update only the root album's folder and index, never area notes; `bob albums list -f json` aggregates per-area counts so each referenced Area Card projects root albums at render time alongside owned albums.*  
*(Verified with Mermaid CLI 12.0.0 PDF config: 698 × 1086.3 px, fit 82.2%.)*

#### Extended `bob albums list -f json` Payload (per Root Album)

```json
{
  "stem": "podcasts",
  "path": "podcasts.md",
  "parent": "root.md",
  "parent_kind": "root",
  "is_root_album": true,
  "walk_by": "area",
  "walk_by_source": "root_default",
  "record_count": 15,
  "by_area": [
    {
      "area_stem": "dev",
      "area_path": "dev.md",
      "area_title": "Dev",
      "count": 11,
      "latest_created": "2026-04-12",
      "lead_choice": { "value": "listening", "label": "Listening", "count": 6 },
      "track_path": "podcasts/tracks/area/dev.md",
      "first_record_path": "podcasts/talk_python_to_me.md"
    },
    {
      "area_stem": "gtd",
      "area_path": "gtd.md",
      "area_title": "GTD",
      "count": 2,
      "latest_created": "2026-04-08",
      "lead_choice": { "value": "occasional", "label": "Occasional", "count": 2 },
      "track_path": null,
      "first_record_path": "podcasts/getting_things_done.md"
    },
    {
      "area_stem": "fun",
      "area_path": "fun.md",
      "area_title": "Fun",
      "count": 1,
      "latest_created": "2026-04-09",
      "lead_choice": { "value": "listening", "label": "Listening", "count": 1 },
      "track_path": null,
      "first_record_path": "podcasts/the_pete_and_sebastian_show.md"
    }
  ]
}
```

#### Visual Design Mockups (Obsidian Area Card & Root Card)

**1. Inside `dev.md`'s Area Card → Albums Cabinet** (mix of owned albums + root albums):
```text
▾ Albums · 3                                           (1 owned · 2 root)
  ───────────────────────────────────────────────────────────────────────
  ✍️  SASE Blog Zettel              76 beats   · 68 to write      2d ago
      🧩 SASE Blog v1
  ───────────────────────────────────────────────────────────────────────
  🎙️  Podcasts          [🌳 Root]   11 in Dev  · of 15 · 6 listening
  ❓  Questions         [🌳 Root]    4 in Dev  · of 9
```

**2. Inside `gtd.md`'s Area Card → Albums Cabinet** (0 structurally owned albums, 1 root album!):
```text
▾ Albums · 1
  ───────────────────────────────────────────────────────────────────────
  🎙️  Podcasts          [🌳 Root]    2 in GTD  · of 15 · 2 occasional
```

**3. Inside `root.md`'s Root Card → Albums Cabinet** (direct structural children of `root.md` only):
```text
▾ Branches · 6
  ● Body   ● Cash   ● Dev   ● GTD   ● Job   ● Love

▾ Albums · 2
  ───────────────────────────────────────────────────────────────────────
  🎙️  Podcasts          15 podcasts   ● 11  ● 2  ● 1         (Dev, GTD, Fun)
  ❓  Questions          9 questions  ● 4   ● 3  ● 2
```

#### Why This Visual Language Works
- **Immediate structural clarity:** Every root album inside an Area Card carries a quiet, crisp **`🌳 Root`** pill (using Bob's muted pill styling—paralleling the existing `🧩 <Project>` owner chip for descendant project albums, with a crisp SVG/glyph icon so it feels native to Bob's palette rather than loud).
- **Zero count ambiguity:** Putting **`11 in Dev`** in primary ink and **`· of 15`** in muted ink answers both *"how many are in this area?"* and *"is this the whole album?"* at a single glance.
- **Area-scoped intelligence:** Lead status chip (`6 listening`) and freshness (`2d ago`) come from `by_area[area]`, not global totals—so `gtd.md` never falsely shows Dev's counts or timestamps.
- **Clean click target:** Clicking a root album row in `dev.md` opens `track_path` (if Area Tracks are enabled for that album) or opens `podcasts.md` (scrolling/jumping to the `Dev` section or first `Dev` record when tracks are off), with tooltip naming the exact destination (`Open Dev podcasts (11 of 15) · Shift-click for album`).
- **Keyboard & cabinet ergonomics:** Root-album rows join the same `241o/241p` Albums cabinet list (`j/k` and `Enter` work identically; no second redundant cabinet cluttering the Area Card!).

### 4.5 Proposed Glossary Strand: `sase/memory/glossary/root-album.md`

Draft strand ready to add via `/sase_memory_write` during implementation (distinct from `root-note`, `root-card`, `root-parent`, and ordinary `album-note`):

> **Root Album** (`root album`)
>
> An [[album-note]] whose `parent` is the vault [[root-note]] (`parent: "[[root]]"`), used for cross-area collections that do not belong structurally to a single [[area-note]] or [[project-note]] (such as `podcasts` and `question`).
>
> - **Schema contract:** An album may take `[[root]]` as its parent **if and only if** it declares a scalar, required `area` record field using the built-in `area` kind (`values: area`), whose values resolve to existing non-inbox area notes.
> - **Walk default:** When `walk_by` is not explicitly configured on a root album, record walks automatically group by `area` in canonical area-graph outline order (set `walk_by: false` to opt out to a flat walk).
> - **Cabinet projection:** `root.md` owns the root album structurally (in its stored `## Albums` catalog and [[root-card]] Albums cabinet), while each [[area-card]] whose area is referenced by one or more records projects the root album into its Albums cabinet at render time—marked with a root-album badge and showing the area-scoped count alongside the album total—without rewriting area note files on record edits.

### 4.6 Concrete Migration Plans for `question.md` and `podcasts.md`

#### 1. `~/bob/question.md` (0 live records)
1. Change `parent: "[[dev]]"` → `parent: "[[root]]"`.
2. Remove explicit `walk_by: topic` (so it automatically inherits root-album `walk_by: area`).
3. Add `area` field (`label: Area`, `values: area`, `required: true`).
4. Replace the 7 area-mirroring `topic` choices with `paperclip: { label: Paperclip, description: "Upcoming Paperclip interview questions", rules: { set: { area: "[[dev]]" } } }`.
5. Make `topic` optional (`required: false`) and order `topic` before `area` in `record.fields` so picking `topic: paperclip` auto-fills `area: "[[dev]]"` without prompting for `area` first.
6. Run `bob albums sync` (removes `question` from `dev.md`'s stored `## Albums`, adds `question` to `root.md`'s stored `## Albums`).

#### 2. `~/bob/podcasts.md` (15 live records)
1. Backfill `area` across all 15 records via a single atomic `bob records update podcasts -i <batch.json>` once `area` is added to `podcasts.md`:

| Record Stem | Title | Current `category` | Proposed `area` | Notes |
|---|---|---|---|---|
| `dwarkesh_podcast` | Dwarkesh Podcast | `ai` | `"[[dev]]"` | |
| `latent_space` | Latent Space | `ai` | `"[[dev]]"` | |
| `python_bytes` | Python Bytes | `python` | `"[[dev]]"` | |
| `real_python_podcast` | The Real Python Podcast | `python` | `"[[dev]]"` | |
| `talk_python_to_me` | Talk Python To Me | `python` | `"[[dev]]"` | |
| `change_log` | The Changelog | `programming` | `"[[dev]]"` | |
| `corecursive` | CoRecursive | `programming` | `"[[dev]]"` | |
| `rustacean_station` | Rustacean Station | `programming` | `"[[dev]]"` | |
| `syntax` | Syntax | `programming` | `"[[dev]]"` | |
| `darknet_diaries` | Darknet Diaries | `tech` | `"[[dev]]"` | |
| `hard_fork` | Hard Fork | `tech` | `"[[dev]]"` | |
| `getting_things_done` | Getting Things Done | `productivity` | `"[[gtd]]"` | |
| `productivitycast` | ProductivityCast | `productivity` | `"[[gtd]]"` | |
| `the_pete_and_sebastian_show` | The Pete and Sebastian Show | `comedy` | `"[[fun]]"` | Sub-area of `love` |
| `ted_radio_hour` | TED Radio Hour | `ideas` | **`"[[fun]]"`** *(confirm)* | Confirm `[[fun]]` vs `[[love]]` vs `[[dev]]` |

2. Change `parent: "[[dev]]"` → `parent: "[[root]]"` and add `area: { label: Area, values: area, required: true }`.
3. Keep `walk_by` absent → automatically walks by `area` (`Dev` → `GTD` → `Fun`).
4. Run `bob albums sync` → moves `podcasts` from `dev.md`'s stored `## Albums` to `root.md`'s stored `## Albums`; immediately appears with `[🌳 Root]` badge in `dev.md` (`11 in Dev · of 15`), `gtd.md` (`2 in GTD · of 15`), and `fun.md` (`1 in Fun · of 15`)!

---

## 5. Recommended Solution & Phased Implementation Roadmap

Because `bob-cli` ships on a daily release train (`decisions:bob-cli-releases-ride-a-daily-train`) and strict schema parsers reject unknown keys, roll out in **4 crisp, gated phases**:

### Phase 1 — `bob-cli`: Choice-Field Rules Core (`album_choice_rules_v1`)
1. **Schema & fingerprint (`src/native/records/schema.rs`):** Add `rules` to `CHOICE_ENTRY_KEYS`, `ChoiceRules { set, require }`, static validation (single-choice source, target existence, value validation, non-relative dates, acyclic `set` graph, no `set`+`require` overlap), and fingerprint coverage.
2. **Pure rule resolver (`src/native/records/rules.rs`):** Shared fixed-point evaluator wired into:
   - `plan.rs` / `capture_record.rs` / `capture_complete/records.rs` (`source: "rule"`, `rule_by`, `required_effective`, smart `next_missing_field`).
   - `records/cli.rs` & `records/update_batch.rs` (auto-cascade on source choice change with full `inverse_ops`, lock refusal on direct target edit, structured missing-required refusal).
   - `records/check.rs` (`record_rule_mismatch`, `record_rule_field_required`, `record_rule_conflict`).
3. **Album update ops (`src/native/albums/update/` + `props/editor_coverage.rs`):** Add `choice.rule_set`, `choice.rule_unset`, `choice.rule_require`, optional `ChoiceDraft.rules`, dry-run `newly_invalid` counts, referential guards on `field.remove`/`choice.remove`/`field.set_type`, and full `editor_coverage.rs` parity tests.
4. **Report & capability (`src/native/albums/report.rs`):** Emit `choice.rules` and `"album_choice_rules_v1"` in `bob albums list -f json`.

### Phase 2 — `bob-cli`: `FieldKind::Area` & Root Albums (`album_area_field_v1`, `root_albums_v1`)
1. **`FieldKind::Area` (`values: area`):** Parsing, `PropertyStorageKind::String`, wikilink normalization, live `AreaGraph` non-inbox validation, `capture_complete` hierarchical area candidates (with hue/parent metadata), `Kind::AreaNote` shell completion, and `field.set_type` support.
2. **Root-album discovery & creation (`registry.rs`, `create.rs`, `catalog.rs`, `sync.rs`, `output.rs`):**
   - Accept `vault_root::is_vault_root_path` in `registry.rs` iff scalar required `area` (`values: area`) exists (`parent_kind: "root"`, `is_root_album: true`).
   - Support `bob albums create root <stem>` with auto-scaffolded `area` field; guard `area` in `bob albums update`.
   - Maintain `## Albums` on `root.md` for `parent: "[[root]]"` albums only; never write root-album rows into area notes' stored `## Albums`.
   - Compute `by_area` (count, latest created, lead choice, first record / optional track path) in `bob albums list -f json`.
3. **Walk grouping & opt-out (`walk.rs`, `grouping.rs`, `mod.rs`, `ops.rs`):**
   - Accept scalar `FieldKind::Area` in `walk_by` and `index_group_by`, ordered by `AreaGraph` pre-order.
   - Default absent `walk_by` to `"area"` on root albums (`walk_by_source: "root_default"`); support `walk_by: false` (`"disabled"`).
   - *(Optional Phase 2b)* Support `FieldKind::Area` in `tracks.rs` (`<album>/tracks/area/...`) so Area Card root-album rows can jump directly to an Area Track Card.

### Phase 3 — `bob-plugins` & `bob-mac-capture` (Gated on Host Capabilities)
1. **`bob-plugins` (`bob-ledger-tools`):**
   - **Album Schema Card (`241w`, `241y`, `241yg`):** Inline rule pills on choices, `r` hotkey (choice rules stage + field rules matrix), inline rule builder inside Add/Edit Choice using native typed pickers, `area` field type picker, and `Walk by: Area (root default)` / `Off (flat)` display.
   - **Record Card (`242q`, `242r`, `242sb`):** Native colored Area Graph picker stage, rule glosses in choice pickers (`→ ● Dev`, `✦ Cue`), auto-cascade bundling + atomic Undo, locked-field explanation with jump-to-source, and generalized inline follow-up stage for `require` rules.
   - **Area Card & Root Card Cabinets (`241o`, `241p`, `241al`, `249za`):** Mount/merge `by_area` root-album rows into Area Cards' Albums cabinet with `[🌳 Root]` badge, `N in <Area> · of M` counts, and area-scoped lead chips/freshness; add Root Card Albums cabinet on `root.md` with area distribution dots.
2. **`bob-mac-capture` (Swift, validated via `scripts/dev/macos-ci-check` / macOS GHA):**
   - Render `source == "rule"` badge (`⚡ from <Choice>`) and `required_by` hints in `CaptureRecordPresentation.swift` & `RecordCardView.swift`.
   - Render hierarchical area completion rows with area hue dots and parent breadcrumbs for `FieldKind::Area`.

### Phase 4 — Vault Migrations, Docs & Glossary
1. Wait for `bob-cli` release train (host currency verified with `album_choice_rules_v1`, `album_area_field_v1`, `root_albums_v1`).
2. Add `sase/memory/glossary/root-album.md` (via `/sase_memory_write`), update `docs/records.md` and `docs/reference/plugins/{albums,record-card,root-card}.md`, and record key architecture decisions (`decisions:choice-field-rules`, `decisions:root-albums-require-area-field`).
3. Apply `sase_blog_zettel.md` choice-field rules and verify `bob records check sase_blog_zettel` passes 76/76 cleanly.
4. Migrate `question.md` (adding `Paperclip → [[dev]]`) and `podcasts.md` (backfilling 15 records), then run `bob albums sync` and `bob albums check`.

---

## 6. Open Decisions for Bryan Before Implementation

1. **`question.md` `topic` field:** Confirm making `topic` **optional** (recommended, so non-Paperclip questions can be captured immediately without pre-creating a topic) and removing `walk_by: topic` so it walks by `area`.
2. **`podcasts.md` `ted_radio_hour` (`category: ideas`) & `category` kind:** Confirm which area `TED Radio Hour` should map to (`[[fun]]`, `[[love]]`, or `[[dev]]`), and confirm keeping `podcasts.category` as free-text `suggest: true` for now (vs converting to a `Choices` field with area rules).
3. **`FieldKind::Area` scope:** Confirm (a) excluding the `inbox` subtree (`inbox`, `*_inbox`) from `values: area`, and (b) allowing non-root albums to also use `values: area` while enforcing the strict scalar required `area` contract for `parent: "[[root]]"`.
4. **Area Tracks for Root Albums:** Confirm whether clicking a root album row in an Area Card should open an Area Track page (`podcasts/tracks/area/dev.md` — requires extending `tracks.rs` in Phase 2b) or jump straight to the album note (`podcasts.md`).
