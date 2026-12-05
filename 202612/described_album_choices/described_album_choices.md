# Described album choices: consolidated research and recommendation

> **Research query:** How should Bob best start requiring a description for every album
> note choice (such as the `section` and `status` fields of the sase_blog_zettel album),
> backfill excellent descriptions for all existing vault choices, and show them
> beautifully on track cards and in choice completion menus such as the album card editor
> and capture panel, redesigning interfaces if needed? How much of this can run in
> parallel with the in-progress `bob-cli-uj` epic, and is coordination with it even
> needed? Critique the plan, clearly call out any adjusted requirements, and end with a
> recommended solution that is intuitive, reliable, and beautiful.

![Infographic "A meaning beside every choice": one plain-text description per choice feeds track cards, choice menus, and stored pages; Mac choices become two-line rows; descriptions are required at creation and tolerated on read; the work builds in parallel with bob-cli-uj and migrates the vault last](described_album_choices_infographic.png)

## Bottom line

**Verdict: build.** All four researchers independently reached the same product
conclusion, and verification supports it: add one short, plain-text `description` to
every album choice, owned by the album schema, surfaced wherever a choice is read or
picked. The meanings already exist — scattered in `eat.md`'s body prose, a highlighted
reference PDF (the zettel status ladder), and a research report (the Adventures
statuses) — but none of them reach the point of choice. The open vault task
`bob_better_type_descs.md#^report-field-value-descs` ("These should be surfaced in
capture app and Obsidian!") has been decaying P0 → P2 unscoped; this work is that task.
Descriptions also double as classification guidance for the agents that write records
daily (cld's most underrated point: an agent picking `section` from 15 bare labels today
would pick from definitions instead).

Run it as **its own small epic beside `bob-cli-uj`, never inside it**, with per-surface
sequencing gates and two live-vault write barriers (see
[Coordination with bob-cli-uj](#coordination-with-bob-cli-uj)). The
[contract lane](#lanes-and-gates) can start today.

## Critique of the request

The brief is sound: choices need definitions, definitions belong at the point of choice
and on the pages that choices generate, and the copy quality is the feature.

### Six adjustments to the requirements

Six adjustments, each unanimous or near-unanimous across the reports and all adopted
here:

1. **"Required" means *born described, then flagged* — never invalid.** Writers (`bob
   albums update` `choice.add`, each `field.add` choice, album creation, and the Schema
   Card) refuse a *new* choice without a description. Readers treat a missing one as a
   warning (`album_choice_description_missing`) that never damages the index, never
   blocks sync, never refuses capture, and never deletes a generated page. A missing
   sentence is a schema-quality defect, not a record-value defect. (All four reports;
   severity consequence verified in
   [Verified facts](#verified-facts-and-which-reports-had-them-right).)
2. **One short, plain-text sentence.** Target ~100 characters; warn past 140 (the
   `summary` precedent); refuse multiline and blank-after-trim in authoring. No
   Markdown, links, or interpretation anywhere: `inert_text` on stored pages,
   `textContent` in plugins, plain `Text` in SwiftUI. The quality bar: state the
   **membership test and the boundary with the nearest sibling** ("Charged every 28
   days, so 13 times a year, not monthly"), never restate the label. Tautology is worse
   than absence and is caught in review, not by the parser.
3. **Scope is declared Choices fields only** — including unused choices, choices on
   `tracks: false` albums, and list-valued fields (`adventures.slot`). Open-vocabulary
   `suggest: true` text fields get nothing.
4. **Descriptions are metadata, not behavior.** They never enforce lifecycle
   transitions, change matching, alter defaults, or touch financial calculations
   (subscriptions). No hidden workflow engine to make the prose "true."
5. **Redesign exactly the surface that lacks room.** That surface is the **Mac Record
   Card's value strip** (verified in
   [Verified facts](#verified-facts-and-which-reports-had-them-right)) — not the generic
   completion list, and not the whole capture panel. Everything else either has a
   waiting slot (Track Card subtitle) or is being rebuilt by uj.11 anyway (Obsidian
   pickers).
6. **Add an optional field-level `description`** (cld's addition, adopted as the
   recommended default). This is the "how to choose" rule that belongs to no single
   choice — the evidence is `eat.md`'s body: "pick what we go there for; a cuisine beats
   a format." It is never required, parses in the same phase (one shared host-upgrade
   gate), and renders as one muted header line above choice menus. Cheap to decline
   without touching anything else.

### Alternatives rejected

Alternatives all four reports rejected, so the planner need not re-litigate: parse-time
`InvalidChoice` on missing descriptions (holds albums; rewrites all 82 entries; churns
every fingerprint); cramming definitions into labels (kills scanning everywhere labels
render); overloading capture `detail` (breaks uj.7's breadcrumb contract and older Macs);
authoring prose on track pages (tracks are Bob-owned read-only projections); a sibling
`descriptions:` map (drifts on rename); leaving descriptions optional with no
nag (today's ambiguity, forever); folding the work into `bob-cli-uj` (widens seven
in-flight phases).

## The contract

### Schema shape

Extend the mapping form uj.1 shipped. The key stays the stored value; records are
untouched; children never inherit a parent's prose.

```yaml
record:
  fields:
    status:
      required: true
      description: Climb Seed → Draft → Ready → Placed as it earns it; Later and Cut are parking.   # optional field rule
      values:
        seed:
          label: 🌱 Seed
          description: A title and a real one-sentence claim; no prose yet.
        macros:
          label: 📜 Prompt language (macros)
          parent: what
          description: Prompts as a language — macros, alternations, waits, and deterministic control flow.
```

- `RecordChoice.description: Option<String>` (and `RecordField.description:
  Option<String>`). String-form `key: label` stays legal and means "no description."
- Canonical key order `label`, `parent`, `description`; writers emit block style; an
  entry compacts to `key: label` **only when `label` is the sole remaining key** — the
  current `set_choice_entry` compaction on parent-clear must change so clearing a parent
  never discards a description (grk caught this writer trap; cdx confirmed).
- Whitespace collapsed and trimmed on read; folded scalars accepted; non-string or blank
  counts as missing plus `album_choice_description_invalid` (mirror the invalid-parent
  sentinel pattern). Unknown keys stay refused.
- Warnings, modeled on `summary_findings`, with `key_path` and source line:
  `album_choice_description_missing` (one per field, naming undescribed keys),
  `album_choice_description_long` (>140), `album_choice_description_invalid`
  (non-string / multiline). All warnings; `bob albums check` still exits 0 on
  warnings-only.
- **Fingerprint:** byte-stable when the description is absent (pin with a test — flat
  undescribed albums must not churn), tagged/4-tuple encoding when present so
  `(parent, description)` cannot collide with `[value, label, parent]`. Description
  edits then ride the normal `expect` concurrency guard, and a description-only edit
  stales the affected track pages through the ordinary sync path.

### Update protocol

- `choice.add` and each `field.add` choice **must carry `description`**; refusal
  `choice_description_required` with a message that teaches the writing guide. This
  enforcement commit is the one `!` contract break.
- `choice.set {description}` edits it; explicit `"description": null` is accepted as a
  deliberate, visible opt-out — Undo needs it, because the inverse of removing an
  undescribed legacy choice is a `choice.add` with no description (cld's mechanism; it
  satisfies cdx's "don't weaken normal validation" concern precisely because it is
  explicit). Omitting the key on an edit means **preserve**, never clear.
- The span writer patches/inserts the `description:` line in place, preserving comments,
  order, and untouched bytes (the uj.2 discipline). Inverses restore exactly; apply +
  inverse returns the original bytes. Field/choice remove-restore carries descriptions
  through.

[The authoring-and-legacy flowchart](#figure-authoring-and-legacy) follows a proposed
`choice.add` through each description branch, showing that explicit-null restores and
legacy gaps end only in read-time warnings.

<div id="figure-authoring-and-legacy">

```mermaid
---
title: "Proposed: descriptions, legacy reads, and Undo"
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 140
---
flowchart TD
  ADD["`**Add a choice**<br/>Authoring operation`"]
  PAYLOAD{{"`**Description?**`"}}
  VALID["`**Accept**<br/>Described choice`"]
  REFUSE["`**Refuse**<br/>Missing description`"]
  OPT["`**Allow null**<br/>Restore legacy choice`"]
  LEGACY["`**Legacy gap**<br/>No description`"]
  WARN["`**Warn only**<br/>Capture and sync still work`"]
  ADD -.->|"proposed validation"| PAYLOAD
  PAYLOAD -.->|"valid sentence"| VALID
  PAYLOAD -.->|"key omitted"| REFUSE
  PAYLOAD -.->|"explicit null"| OPT
  OPT -.->|"on read"| WARN
  LEGACY -.->|"on read"| WARN
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class PAYLOAD,REFUSE decision
  class VALID,OPT,WARN outcome
  class ADD,LEGACY muted
  class ADD,PAYLOAD,VALID,REFUSE,OPT,LEGACY,WARN proposed
```

_Normal additions require descriptions; either legacy gaps or explicit-null Undo produce warnings on read while capture and sync remain usable._

</div>

### JSON and capability

All additive, `skip_serializing_if None`, no `!`:

- `fields[].choices[].description` and `fields[].description` in album reports and `bob
  records show` schema JSON.
- `capture-complete` `record_value` rows: `description`, plus `depth` (outline depth,
  for the Mac list's indentation) and optional `record.field_description`. `detail`
  keeps its exact uj.7 breadcrumb meaning. **`capture-parse` is untouched** — the
  per-keystroke lane ships choices today and must not grow.
- Capability `album_choice_descriptions_v1` in `bob albums list|check|sync`. Clients
  gate authoring on it and decode reading with `decodeIfPresent`.
- Shell completion (`providers.rs` `record_sets`): zsh description column becomes
  `label — description`.
- Matching stays on key and label in v1. Description search is a named non-goal (short
  words would light up every row); revisit only after the copy exists.
- Payload math: ≤ ~1.8 KB extra on the largest album, far under the 300 KB budget; the
  plan still owes a before/after `bench_capture` run on the `capture-complete` lane,
  because every capture change states its lane cost
  (`decisions:capture-keystrokes-have-latency-budgets`, claim 6).

## Design surface by surface

One display rule everywhere (cld's formulation, adopted): **name first, meaning directly
under it, one step quieter.** The breadcrumb says *where* a choice lives; the
description says *what it means*; they never share a line or a key. Missing descriptions
show a repair affordance only where they can be fixed (Track Card, Schema Card) — never
filler text, and capture never nags.

### Mac capture redesign

This is the one real redesign.

For a **Choices** field with its value menu open, replace the Record Card's horizontal
capsule strip with a **vertical two-line choice list** spanning the card's width (~100
chars/line at the 620 pt minimum). Text, date, and link fields keep the strip.
[The Mac choice-paths diagram](#figure-mac-choice-paths) sets today's Record Card strip
and fallback row beside their proposed replacements, showing where breadcrumbs and
descriptions land on each path.

<div id="figure-mac-choice-paths">

```mermaid
---
title: "Why must both Mac choice paths change?"
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 160
---
flowchart LR
  subgraph TODAY["Today"]
    direction TB
    TDATA["`**Choice completion**<br/>Label and breadcrumb`"]
    TCARD["`**Record Card**<br/>One-line strip ignores breadcrumb`"]
    TFALL["`**Fallback row**<br/>Label and breadcrumb`"]
    TDATA -->|"Record Card shown"| TCARD
    TDATA -->|"fallback only"| TFALL
  end
  subgraph PROPOSAL["Proposed"]
    direction TB
    PDATA["`**Choice completion**<br/>Add description`"]
    PCARD["`**Record Card**<br/>Two-line choices; breadcrumb when filtering`"]
    PFALL["`**Fallback row**<br/>Description wraps on third line`"]
    PDATA -.->|"Record Card shown"| PCARD
    PDATA -.->|"fallback only"| PFALL
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class TDATA,PDATA focus
  class TCARD,TFALL muted
  class PCARD,PFALL outcome
  class PDATA,PCARD,PFALL proposed
  style TODAY fill:none,stroke:#6B7280
  style PROPOSAL fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_The primary Mac Record Card needs two-line choices; the generic fallback needs descriptions on its existing wrapping third line._

</div>

- Line 1: label, indented by `depth` (giving uj's outline tree somewhere to render),
  plus the dimmed `detail` breadcrumb shown only while filtering (indentation already
  shows ancestry unfiltered).
- Line 2: description in secondary `.caption`, clamped at 2 lines; stable row geometry
  during arrow movement; measured viewport of ~5 rows (the directive-menu precedent).
- Field rule, when present, as one muted line above the list.
- Keyboard behavior (↑↓, ↩, ⇥), accept path, and insertion text unchanged. VoiceOver
  reads "label, breadcrumb, description."
- The generic fallback row changes only its content mapping: `detail` stays
  `secondaryText` (the 46-char path renderer is built for breadcrumbs), description
  rides the existing wrapping `detailText` third line.

This single change also makes uj.7's breadcrumb visible for the first time (see the
[invisible-breadcrumb finding](#finding-to-hand-to-bob-cli-uj)), and gives the uj.11-era
outline a Mac home. Render fixtures at 620/760 pt in light, dark, and increased contrast;
hosted keyboard and height-policy tests; `Scripts/macos-ci-check` plus the exact-SHA CI
watch (macOS CI is the only gate for these targets).

### Track Card and stored track pages

- **Card:** fill the verified-empty subtitle slot. Paint local-first from the page's own
  bytes, patched by the report only when current — which requires `bob albums sync` to
  **project the description into track frontmatter `summary:`** (grk's mechanism: the
  kit already renders album `summary` in exactly this slot, so the card reads like a
  dictionary definition under the headword with near-zero new plumbing). Clamp at 2
  lines, full text in `title`. A missing description renders a quiet
  `＋ Add description` ghost that opens the Schema Card at that choice's edit stage.
- **Stored page:** the `[!track]` callout gains an italic lede paragraph (through
  `inert_text`), before the unchanged membership sentence, so the meaning survives in
  Source mode, on GitHub, and in PDFs where frontmatter is invisible (cdx and cld both
  insisted on visible body prose; grk's membership-sentence concern is honored by
  keeping it a separate paragraph). Undescribed choices render **byte-identical to
  today** — pin with goldens.
- **Chapter pages** (after uj.4): each child section gets its description as a lede
  under the section's meta line, derived from the album schema, never by opening the
  child track. **PDF editions** (after uj.6) put the same lede under group headings —
  include it if uj.6's renderer makes it a one-liner, else a fast-follow.
- Tooltips (render-time only, per `decisions:cabinets-absorb-catalogs-at-render-time`):
  Tracks-cabinet chips, the rail's prev/next arms, Record Card choice chips, Album Card
  `[!records]` group headings — form `🌱 Seed — description · 68 zettels`.

### Obsidian pickers and the Schema Card

These land after uj.11.

- **Record Card `=` picker:** two-line grid rows — `kbd · label · count`, then the
  description aligned under the label, 2-line clamp; the optional field rule leads the
  list; filtered matches keep uj.11's dimmed breadcrumb on line 1. If any choice on the
  field has a description, all rows go two-line so mixed fields don't jump layout
  (grk's detail). Optional extra: a compact add-from list for list-valued fields
  (`adventures.slot`), which have no visible picker today.
- **Schema Card:** chips stay compact for scanning (tooltip = description). The choice
  edit stage gains a required-on-add **Description** input under Label/Emoji, beside
  uj.11's Parent picker: a soft-line two-row field with the placeholder question ("What
  makes a zettel 🌱 Seed? One sentence."), a quiet counter (amber past 100, warn past
  140), and the two sibling choices' descriptions shown faintly underneath ("Nearby: ✍️
  Draft — …") so authors write boundaries, not slogans (cld's best UI idea). Inline
  required error on blur/save, not a banner on an untouched row. Undescribed chips wear
  a hollow dot; the Schema cabinet header carries an attention chip ("12 undescribed"),
  the missing-summary-chip pattern. The field edit stage gains the optional field-rule
  input. Esc/`q`/Ctrl+`[` behavior per `decisions:q-and-ctrl-bracket-mirror-esc`.
- Accessibility: keep the label as the accessible name with the description associated
  separately; no interactive descendants inside listbox options (W3C APG listbox/
  combobox patterns, cited by cdx); test announcements, 200% text, keyboard-only, IME.

## Coordination with bob-cli-uj

**Needed, but light: per-surface sequencing gates plus one shared seam (the mapping-form
choice parser and its writers). The epic's plan and beads need no change; do not fold
into it, reopen closed phases, or wait for the whole epic.** Updated for live phase
states (uj.5 now closed, so grk/cld's parser-lane gate is already satisfied).

### Lanes and gates

| Lane | Files | Gate | Start |
| --- | --- | --- | --- |
| Copy: all descriptions + field rules | None (an approved artifact) | Bryan's approval | **Now** |
| Mac Record Card choice list + fallback-row mapping | bob-mac-capture only | None — uj.7 closed; this lane *fixes* its invisible breadcrumb | **Now**, against fixture JSON with the field names from [the contract](#the-contract) frozen |
| bob-cli contract: parser, findings, fingerprint, JSON, capability, shell completion, docs | `schema.rs`, `RecordChoice` literals, `report.rs` | uj.5 **(closed — unblocked)** | **Now** |
| `albums update` ops, explicit-null, span writer, inverses | `albums/update/*` | None (uj.2 closed) | With the contract lane |
| Stored pages: callout lede, chapter ledes, edition ledes | `track_render.rs`, editions | uj.4 and uj.6 | When they land |
| Track Card subtitle + ghosts + tooltips | bob-plugins `249z*`, `241*` | uj.9 | When it lands |
| Pickers + Schema Card editor | bob-plugins `242*`, `241y*` | uj.11 + the update ops | When they land |
| Vault backfill | `~/bob` album notes + one sync | See barriers below | Last |

### Live-vault write barriers

**Two live-vault write barriers** (cdx's catch, the subtlest coordination fact):

1. **Host gate:** no `description:` reaches the vault until every vault-reading `bob`
   on apollo, athena, and the Mac reports `album_choice_descriptions_v1` — including
   scheduled jobs. The unknown-key rejection makes early writes fail closed (the album
   holds, capture refuses). On the daily release train that is at least a one-day lag.
2. **Baseline-proof window:** uj's remaining pre-pilot phases (uj.4, uj.6) must prove
   `bob albums sync -d` causes zero changes on the live vault. A description backfill
   changes generated bytes and would destroy that proof. Do not start any live
   migration until those proofs complete, or their owners explicitly rebase onto
   description-aware code. Preparing copy, code, fixtures, and dry-run envelopes stays
   parallel.
3. Additionally, **serialize the blog's actual write with uj.12**, which is editing
   `sase_blog_zettel.md`'s schema right now (it already removed `slop` mid-day today).
   Fresh fingerprint, patch descriptions only, preview once, abort on stale expect.

### Handoff agreement

The handoff agreement to record with the epic owner, in one sentence each: `description`
is a sibling of `label`/`parent`; `detail` stays the breadcrumb; clearing a parent
retains remaining metadata; the two live-vault writers take non-overlapping blog slots;
and the first live description write respects uj's zero-change proof window.

Once a description-bearing vault is synced, downgrading to an old `bob` is not a safe
rollback (the old parser holds every described album). Prefer forward fixes.

### Finding to hand to bob-cli-uj

One finding to hand to `bob-cli-uj` (cld's discovery, lead-verified): **uj.7's capture
breadcrumb is not visible in the live app's primary path.** `.recordValue` maps `detail`
onto the generic row's secondary text, but the Record Card's `valueScroller` — where
record values actually render — ignores `detail` entirely. The
[Mac redesign](#mac-capture-redesign) fixes this; uj.12's pilot acceptance should not
expect visible capture breadcrumbs before it lands.

## Rollout and backfill

### Rollout order

Order (condensed from cdx §6 and cld §8, consistent with both):

1. Land reader/report support (legacy scalars preserved byte-identically) together with
   all description-preserving writer paths, inverses, and fixtures. New authoring
   requires descriptions; legacy gaps warn.
2. Land client display/editor changes on their uj gates, capability-checked, with mixed
   version skew tolerated in both directions (`decodeIfPresent`; old plugin drops the
   key harmlessly — verified the normalizers tolerate unknown keys).
3. Ride the release train; wait for the host gate (barrier 1 in
   [Live-vault write barriers](#live-vault-write-barriers)).
4. Wait for the baseline-proof window (barrier 2); then **re-enumerate the live
   schema** and join reviewed copy by `(album, field, key)`, reporting any drift for
   review (today's truth: 82 choices / 17 fields; `slop` and `tools` are gone — never
   recreate a key from stale copy).
5. Apply one previewed, fingerprint-guarded envelope per album (dogfooding the new
   ops; one commit per album for reviewability). Blog last, serialized with uj.12.
   Keep inverse envelopes; a resumed run skips already-correct descriptions.
6. One explicit `bob albums sync`; review edited/protected tracks (existing restore
   flow, never forced replacement); second sync proves a no-op. The ~71 track pages
   rewrite once; thereafter a description edit stales only that choice's page and its
   ancestor chapters.
7. Require zero missing/invalid description warnings in `bob albums check`; keep reads
   tolerant forever. Verify keys, parents, order, defaults, record values, and counts
   unchanged.
8. Memory follow-ups via `/sase_memory_write`: a new decision record
   (`decisions:album-choices-carry-descriptions` or similar, covering
   born-described + warnings so no future planner re-litigates), glossary touches
   (Album Note, Album Track, Track Card), and resolve
   `^report-field-value-descs`.

### Acceptance test evidence

Test evidence that earns confidence (the union the reports agreed on): parser matrix
(scalar/mapping, nested/list, Unicode, folded, blank/null/non-string); write + Undo
round-trips including migration-undo restoring scalar form and byte preservation;
fingerprint stability for undescribed albums; concurrency (description edit invalidates
a stale preview; parent-only edit survives refresh); projection goldens (undescribed =
byte-identical; empty and occupied tracks; chapter ledes; protected-track exception;
second-sync no-op); completion (same replacement/offsets/matching; separate
breadcrumb/description; backward decoding); UI (light/dark, narrow/wide, 200% text,
keyboard-only, VoiceOver + a web screen reader, no layout shift on arrow movement, no
focus-commit); migration idempotence; and the capture-lane bench before/after.

## The copy

The feature is the copy; the parser can only keep it short.

### Writing guide

Writing guide (ships in `docs/records.md` and as the Schema Card placeholder): one
sentence from the chooser's point of view, stating what qualifies plus the boundary with
the nearest neighbour; present tense; never restate the label or emoji; lifecycle values
state their entry condition; verdicts state the bar; describe the category, not its
outline position (so copy survives uj.12's reparenting).

### Base draft

**Use cld's Appendix A as the base draft.** It is the only set grounded in Bryan's own
recorded definitions — the highlighted zettel-status guide ("🌱 Seed: a title and a real
one-sentence claim", "✍ Draft: at least 150 unedited words…"), the Adventures album plan
("`tried` = done, no strong verdict remembered — the honest backfill default"), `eat.md`'s
body rules, and `docs/bank.md` subscription semantics — and everything is ≤85
characters. cdx's appendix is a good cross-check (its `adventures.slot` and label-drift
observations are worth keeping); grk's terser set shows the floor. Drop the `slop` rows
(the choice no longer exists) and re-key everything at apply time.

### Semantic calls before the backfill

Three semantic decisions need Bryan's explicit call before the backfill, because the
vault's usage (68–69 Seed records and nothing else; all TV records To watch) cannot
settle them (cdx's catch):

- **Blog Ready vs Placed.** Default: Ready = "usable prose, not yet integrated";
  Placed = "pasted into the article spine; edit the article, not the zettel." Assigning
  a section must not imply Placed.
- **TV Watched.** Default: "finished the run we meant to finish" (a season counts), not
  every episode ever produced.
- **Subscriptions Variable.** Default: cld's wording tied to actual bank semantics
  ("Billed by usage; Bob averages the last three months and never flags price
  changes") — verified against `docs/bank.md` by cld; descriptions must never change a
  calculation.

## Open questions with recommended defaults

| Question | Recommended default |
| --- | --- |
| Enforcement level | Born-described + warnings (never an error, never `Damaged`). Revisit a strict flag only after the backfill lands, if ever. |
| Field-level `description` | Include, optional, same parse phase and host gate. |
| Mac surface | Vertical two-line Record Card choice list; fallback row gets description on the wrapping third line. Not a footer definition line (can't compare neighbours; competes with status text). |
| Stored pages carry descriptions | Yes: track frontmatter `summary:` projection + italic callout lede + chapter-section ledes. Edition group ledes if uj.6 integration is a one-liner, else fast-follow. |
| Copy source | cld Appendix A as base (minus `slop`), cdx as cross-check; Bryan approves via plan decision or gate, with the [three semantic calls above](#semantic-calls-before-the-backfill) explicit. |
| Length rule | Target ~100 chars, warn >140, refuse multiline/blank in authoring. No separate tooltip/long-form fields. |
| Undo of undescribed legacy choices | Explicit `"description": null` opt-out on `choice.add` (visible, deliberate), not weakened validation. |
| Matching/search | Key + label only in v1; description search is a measured follow-up. |
| Release marking | `!` only on the update-protocol enforcement commit; all JSON additions ride unmarked. |
| Naming | Authored key `description` (it defines, it doesn't summarize; matches `^theme-descs` and SASE enum inputs). The track-page projection key is `summary:` because that is the kit's existing subtitle channel — two names, two layers, each native to its layer. |
| Epic structure | New standalone epic (8 phases ≈ cld §8: copy, mac list, contract, update ops, stored pages, track card, pickers, backfill), gated per [Coordination with bob-cli-uj](#coordination-with-bob-cli-uj). No change to `bob-cli-uj`'s plan; hand it the [invisible-breadcrumb finding](#finding-to-hand-to-bob-cli-uj). |

## Verified facts and which reports had them right

The four reports were written against morning-of-2026-12-05 snapshots and disagreed on
several load-bearing facts. Lead verification results:

| Disputed fact | Resolution | Evidence |
| --- | --- | --- |
| Which Mac surface shows record-value choices | **cld is right.** With a Record Card up (the normal case), values render in `RecordCardView.valueScroller` — a horizontal, one-line capsule strip (`lineLimit(1)`) built from `display ?? label ?? recordValue ?? replacement` that **never reads `detail`**. The generic `CompletionRow` list is only a fallback. | `RecordCardView.swift:683-739` (verified) |
| Fallback-row line semantics | In `CompletionRow`, `secondaryText` middle-truncates at a 46-char budget (path renderer); `detailText` wraps (`fixedSize(horizontal: false, vertical: true)`). So prose descriptions must go on the wrapping `detailText` line; grk's proposal to put the description in `secondaryText` would middle-truncate prose. cld's mapping (secondary = breadcrumb, third = description) wins. | `CapturePanelView.swift:4446-4499`, `CompletionRowContent.swift:1277-1286` (verified) |
| `bob-cli-uj` phase states | Live now: **closed** uj.1, .2, .3, **.5**, .7, .8; **in progress** uj.4, .6, .9, .10, .11, .12. grk's snapshot was correct; cdx/cld/mus had uj.5 still open. Consequence: the contract lane (schema.rs plus the `RecordChoice` literals in `walk.rs`/`grouping.rs`/`index.rs` that uj.5 owned) is **unblocked today**. | `sase bead search bob-cli-uj` (verified live) |
| Choice inventory | Live now: **8 albums, 17 Choices fields, 82 choices**. The blog's `slop` section was removed by the in-flight uj.12 pilot *between the researchers' morning reads and this consolidation* (merged into `not_ready`; zero records still carry `slop`). cdx/cld counted 83 with `slop`; grk's 82 matches the live set. The deeper lesson is cdx's: the backfill must join reviewed copy to the **re-enumerated live `(album, field, key)` set at apply time** — never a hard-coded list. The old plan's `tools` key likewise no longer exists. | `bob albums list -f json`, `~/bob/sase_blog_zettel.md` frontmatter, Dataview slop query (verified) |
| Missing description as parse error | Any `Error`-severity album finding sets the index to `Damaged`; sync skips the album and capture into it refuses. A missing description must therefore be a **warning**, never an error. | `src/native/albums/report.rs:476-490` (verified) |
| Old-binary behavior | The choice parser rejects any unknown mapping key (`"has unknown key …; expected label and parent"`), so an old `bob` reading `description:` **holds the whole album**. This forces the all-hosts upgrade gate before any vault backfill. | `src/native/records/schema.rs:1461` (verified) |
| Warning-set precedent | `summary_findings` is the exact template: `album_summary_missing` / `album_summary_multiline` / `album_summary_long` (>140 chars), all warnings that never hold the album. | `src/native/albums/mod.rs:1059-1098` (verified) |
| Track Card has an empty slot waiting | The Track Card passes `subtitle: ""`; the property-card kit builds the subtitle element only when nonempty, and album headers already paint `summary` there. | `249zf1-track-card-build.js:444`, `240g…title-block-dom.js:236-240` (verified) |
| Plugin normalizers drop unknown keys | `albumChoiceEntry` normalizes to `{label, parent}` and would silently drop `description` before it reached any card or picker — additive to extend, but it must be extended. | `241l-plugin-album-data.js:72-110` (verified) |
| Capture lanes | `capture-parse` ships every choice `{value, label}` per keystroke (`ParseRecordChoice`); descriptions must ride only `capture-complete`, whose candidates already carry `detail: Option<String>`. | `capture_parse.rs:999-1003`, `capture_complete/model.rs:305-320` (verified) |
| `!` release marking | The release-train decision marks **contract breaks** with `!`. The new JSON response fields are additive (no `!`); making `choice.add`/`field.add` *refuse* undescribed choices is a behavioral break in the `bob albums update` protocol and that commit carries `!`. cdx's split is correct; mus over-marked, grk under-marked. | `decisions:bob-cli-releases-ride-a-daily-train` (read) |
| Installed-host skew | Installed `bob` here is 0.6.0 advertising `album_tracks_v1` but not `album_subtracks_v1` — "on master," "installed," and "applied to the vault" are three different states. Clients must check capabilities, not versions. | `bob --version`, capabilities array (verified) |

## Governing decisions

Read this research cycle:

`decisions:album-tracks-are-stored-projections` (one writer; portable stored pages);
`decisions:cabinets-absorb-catalogs-at-render-time` (stored callouts stay bob's bytes;
tooltips are render-time); `decisions:mac-capture-is-a-thin-client` (bob emits
`description`/`depth`; the Mac only paints, `decodeIfPresent`);
`decisions:capture-keystrokes-have-latency-budgets` (parse lane untouched; bench the
complete lane; budgets block landing);
`decisions:bob-cli-releases-ride-a-daily-train` (train-only shipping; `!` on the
enforcement break; no version/changelog edits); `decisions:q-and-ctrl-bracket-mirror-esc`
(editor dismissal keys); `decisions:decision-rules-are-read-at-planning-time` (the new
decision record in [rollout step 8](#rollout-order) exists so this isn't re-argued).

## Sources and method

Lead researcher consolidation, 2026-12-05. Merges four independent reports —
[cdx](described_album_choices__cdx.md), [cld](described_album_choices__cld.md),
[grk](described_album_choices__grk.md), [mus](described_album_choices__mus.md) — plus the
lead's own verification pass against bob-cli (this workspace, master after `8e2e3e3c`),
bob-plugins and bob-mac-capture (opened linked checkouts at `52cc0e31`), the live vault,
the live `bob-cli-uj` bead states, and the decisions web. Where the reports disagreed on
a fact, this report states which claim survived verification and how it was checked.

Source reports:

- [cdx — design and rollout](described_album_choices__cdx.md): fullest rollout/test
  matrix, the baseline-proof barrier, fingerprint tagging, editorial review decisions,
  83-choice appendix (pre-`slop`-removal).
- [cld — the meaning beside every name](described_album_choices__cld.md): the Record
  Card valueScroller discovery, field-level rules, vault evidence for wanting
  descriptions, grounded 83-choice copy, 8-phase epic sketch.
- [grk — optional at parse, required where a person authors](described_album_choices__grk.md):
  `summary` precedent and findings template, track `summary:` projection, subtitle slot,
  compaction trap, GitHub-labels/LSP analogues, sequencing figure.
- [mus — research](described_album_choices__mus.md): `ChoiceDraft`/protocol inventory,
  the `detail` collision framing, update-op consequence/inverse checklist, backfill
  budget critique.
