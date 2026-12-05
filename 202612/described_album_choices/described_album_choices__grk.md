# Album choice descriptions: optional at parse, required where a person authors

> **Research query:** Should album note choices (for example `sase_blog_zettel`
> `section` and `status`) be required to specify a description? Show those
> descriptions on Track Cards and in choice completion menus, add excellent
> copy to every existing vault choice, and sequence the work against the
> in-progress `bob-cli-uj` epic. Critique the plan, call out justified
> requirement adjustments, and recommend a design.

## Bottom line

**Build the feature. Do not hard-require the field at parse time.**

A one-line description on each choice is the missing prose slot that labels
already refuse to be. Labels carry emoji plus a short name so chips, kickers,
and capture rows stay scannable. Descriptions carry the discriminating
sentence: what *this* choice includes that its siblings do not. That is a
good idea for status ladders, overlapping categories, and the zettel outline.
It is a bad idea as `InvalidChoice`.

The parser today accepts `key: <label>` or `key: {label, parent}` and holds
the album on any other mapping key (`src/native/records/schema.rs`). All 82
live choices are the string form. A parse-time require would rewrite every
album, churn every schema fingerprint, and break `bob-cli-uj`'s invariant
that flat albums stay byte-identical. Treat "require" as authoring
discipline: Schema Card save for *new* choices, `bob albums check` warnings
for the rest, and a curated backfill of the vault.

Reuse chrome that already exists. The Track Card hardcodes `subtitle: ""`
while the property-card kit omits an empty subtitle and already paints album
`summary` in that slot. Mac capture rows already have three lines; uj.7
parked the outline breadcrumb in `detail`, which the Mac currently maps to
secondary text. Put the description in a new additive JSON field, paint it
as secondary text, and move the breadcrumb to the unused third line. Do not
overload `detail`.

Do not fold this into `bob-cli-uj`. The epic is in flight, with seven open
phases, including the Track Card, choice pickers, chapter-page renderer, and
the zettel-section pilot. Parser, JSON, update ops, and capture's new field
can start now. Surfaces that uj still owns wait for the named phase.

> Ship choice descriptions as an **optional mapping key** `description` on
> the same `RecordChoice` that already has `value`, `label`, and `parent`.
> Absent descriptions keep today's string YAML and today's fingerprints.
> Present descriptions write block-style mappings and project onto the
> track page's `summary:` so the Track Card can paint them local-first.
> Completions grow an additive `description` next to uj.7's `detail`
> breadcrumb. Capability `album_choice_descriptions_v1`.

![Parser, JSON, and update ops can start now. Track Card, pickers, zettel section copy, and track-page summary each wait for a named bob-cli-uj phase.](album_choice_descriptions__grk_assets/sequencing.png)

*Figure 1. Sequencing against `bob-cli-uj`. Work that rewrites the Track
Card, pickers, zettel `section` YAML, or stored track pages waits for that
phase. Parser, JSON, fingerprint, update ops, and capture's additive field
start now. Source: `album_choice_descriptions__grk_assets/sequencing.mmd`,
Mermaid CLI 12.0.0 under the Highlights PDF config (SVG 821 × 934 px, fit
79.2%).*

## Critique of the plan

The request is a sound product brief: choices need a definition, the
definition should appear where a person picks a choice and where they read a
track, and the vault copy should be excellent. Four of the bullets need
tightening, and one of them would hurt if taken literally.

| # | As written | Verdict |
| --- | --- | --- |
| 1 | Require every choice to specify a description | **Soften.** Optional at parse. Required on Schema Card save for *new* choices. Warn with `bob albums check` for existing gaps. See [A1](#requirement-adjustments). |
| 2 | Work in parallel with `bob-cli-uj` as much as possible (but not more so) | **Keep, as a file-level gate.** Parser and JSON start now. Track Card, pickers, track-page projection, and zettel `section` YAML wait. Folding into the open epic is "more so." See [A3](#requirement-adjustments) and Figure 1. |
| 3 | Add excellent descriptions to all existing vault choices | **Keep, as a last vault phase, with one carve-out.** Non-pilot albums and zettel `status` can backfill as soon as the parser lands. Zettel `section` waits for uj.12 so the pilot's `parent:` diff stays reviewable. See [A8](#requirement-adjustments). |
| 4 | Show descriptions on the corresponding Track Card, visually appealing | **Keep, in the unused subtitle slot.** Project the text onto track `summary:` so local-first still works. Do not invent a new region or stuff prose into dek chips. See [A4](#requirement-adjustments). |
| 5 | Show them in choice completion menus (album card editor, capture panel); redesign if needed | **Keep, as a three-line row that already exists on the Mac.** Add a wrapping second line in Obsidian pickers after uj.11. Do not overload capture `detail`. See [A2](#requirement-adjustments). |
| 6 | Lead the design so it is intuitive, reliable, and beautiful | **Keep.** Intuitive means the album-`summary` analogue. Reliable means optional parse, additive JSON, stable fingerprints. Beautiful means one muted prose line under a strong title, not a denser chip. |

Would I take a different approach? I considered five, and I would not ship
any of them as v1.

| Approach | Why it loses |
| --- | --- |
| **Parse-time `InvalidChoice` if `description` is missing** | Forces mapping-form YAML for all 82 choices, churns every `album_schema_fingerprint`, and holds albums that today parse cleanly. uj.1's flat-fingerprint invariant is still the law for anything that is not a parent. |
| **Cram the definition into the label** (`🌱 Seed — a claim captured…`) | Chips, kickers, walk lines, and `[!track]` membership sentences all display the label. The name stops scanning. Matching still works; beauty does not. |
| **Overload capture `detail`** | uj.7 already defined `detail` as the outline breadcrumb (`in 🧱 What is SASE?`). Concatenating description and breadcrumb loses both. Older Mac clients would show the wrong line. |
| **Authored prose under the `[!track]` callout** | Breaks `decisions:album-tracks-are-stored-projections` (one writer) and `decisions:cabinets-absorb-catalogs-at-render-time` (the stored callout stays bob's). Capture and Schema Card would not see it. |
| **Fold into `bob-cli-uj` as extra phase scope** | uj.4, uj.9, uj.11, and uj.12 are in progress on the exact files this feature needs. Widening an open epic is how the Track Card outline and the zettel pilot pick up unrelated diffs. |

The approach I would take even if the task had said "require": GitHub labels
and LSP `CompletionItem` both keep identity (`name` / `label`) separate from
documentation (`description` / `documentation`), and both treat
documentation as optional on the wire. Org policy or a UI form can still
require it. That is the split this vault already uses for album `summary:` —
the parser warns when it is missing, it does not hold the album.

## Evidence from the vault and the code

Measured 2026-12-05 against `~/bob`, bob-cli in this workspace, bob-plugins,
and bob-mac-capture.

### The live schema has 82 unlabeled choices and no mapping form

Eight album notes, 17 Choices fields, 82 choices, 0 mapping-form values, 0
descriptions. `bob-cli-uj` has not yet written a `parent:`.

| Album | Choices fields | Choices | `tracks:` | Notes |
| --- | --- | ---: | --- | --- |
| `adventures` | status, category, slot, setting | 21 | default (all) | `slot` is `list: true` |
| `eat` | status, category | 12 | default | Category buckets overlap |
| `movies` | status, verdict | 6 | default | |
| `podcasts` | status | 3 | default | |
| `sase_blog_zettel` | status, section | 20 | default | 14 sections, 6 statuses |
| `subscriptions` | status, cadence, pricing | 10 | `[status, cadence]` | `pricing` untracked |
| `tv` | status, verdict | 8 | `false` | No track pages |
| `word_of_the_day` | status | 2 | `false` | No track pages |

A Dataview count of `sase_blog_zettel` records grouped by `status` returns
69 rows, all `seed`. The other five statuses exist only as schema. That is
exactly when a description earns its keep: the unused rungs of a ladder
need a sentence more than the emoji does, or they never get used.

Labels already do a lot of work. `Monthly`, `Indoor`, and `To watch` are
self-explanatory. `seed` / `draft` / `ready` / `placed` / `later` / `cut`
are not. Neither is `adventures.slot` (`morning` vs `daylight` vs
`evening`) nor `eat.category` (`coffee` vs `breakfast` vs `dinner`). The
backfill should spend its words on those boundaries and stay short
everywhere else. Tautology (`Indoor: Indoor setting`) is worse than a
missing description.

### The parser's allowlist is the whole model

`RecordChoice` is three fields (`src/native/records/schema.rs`):

```rust
pub(crate) struct RecordChoice {
    pub(crate) value: String,
    pub(crate) label: String,
    pub(crate) parent: Option<String>,
}
```

String form writes `parent: None` and continues. Mapping form accepts only
`label` and `parent`; any other key is `InvalidChoice` ("expected label and
parent"). `schema_json` emits `value`, `label`, `count`, and optional
`parent`. The fingerprint serializes `[value, label]` or
`[value, label, parent]` — so a flat album's fingerprint does not change
when the parser merely *grows* an optional key it never sees.

`bob albums update` matches that allowlist. `choice.set` accepts
`label|emoji|parent` (`src/native/albums/update/ops.rs`). Unknown set keys
are refused. `parent: null` clears the parent and **compacts the entry back
to a string**. A description that survived parse but not `choice.set` would
be silently dropped the next time someone reparents a choice. The compact
rule has to change with the parser: compact to a string only when `label`
is the sole remaining mapping key.

`docs/records.md` documents the same pair: `key: {label, parent}`, and
`choice.add` / `choice.set` name label, emoji, and parent. A description
belongs in that paragraph and in those op tables.

Plugins follow the parser. `albumChoiceEntry` in
`plugins/bob-ledger-tools/src/241l-plugin-album-data.js` normalizes a string
or `{label, parent}` and drops every other mapping key. uj.8 closed on that
helper; growing it with `description` is additive. The Schema Card still
paints compact chips (emoji + label + count) in
`241yc-plugin-album-schema-card-regions.js` and edits `choiceLabelN` /
`choiceEmojiN` only.

### Track Cards already have the right hole

The property-card title block builds a subtitle element only when the text
is nonempty (`240g-plugin-property-card-title-block-dom.js`). Album headers
put `summary` there (`241u-plugin-album-header-model.js`). Track Cards pass
`subtitle: ""` (`249zf1-track-card-build.js`). CSS is already waiting:
`.bob-track-card .bob-property-card-subtitle { margin-block-start: 0.35em; }`
with muted ui-small type and `overflow-wrap: anywhere`.

The stored track page has no `summary:` today. `track_render.rs` writes
`parent`, `type`, `album`, `track_field`, `track_value`, optional
`track_parent`, `title`, and `aliases`. The `[!track]` callout is the
membership sentence ("Every zettel in [[sase_blog_zettel|…]] whose Status
is 🌱 Seed"). That sentence should stay membership. The description is
"what this choice *means*," which is the album-`summary` analogue, which is
why it belongs in frontmatter `summary:` and in the subtitle, not in the
callout and not in a dek chip.

Local-first (`docs/track-card.md`, `glossary:track-card`) decides everything
the card hides from the page's own bytes. If the description lived only in
album-report JSON, a cold report would show a Track Card with no
definition. Projecting onto `summary:` keeps the subtitle honest when the
report is late, stale, or missing. `bob albums sync` remains the one writer
(`decisions:album-tracks-are-stored-projections`).

uj.9 is rewriting that header: ancestor crumbs in the kicker, tab offset,
`here · in subtracks` dek, nested Records cabinet, Tracks tree. Its plan
does not claim the subtitle. Wait for it to land, then fill the hole.

### Completions already have three slots, and `detail` is taken

`RecordValueCandidate` carries additive `detail` for nested Choices
(`src/native/capture_complete/model.rs`). `choice_suggestions` matches on
key and label only, never on the breadcrumb, and builds the outline from
the already-parsed schema so no catalog is read per keystroke
(`src/native/capture_complete/records.rs`). uj.7 closed on that contract.

Bob Mac Capture is a thin client (`decisions:mac-capture-is-a-thin-client`).
`CompletionRowContent.recordValue` maps `candidate.detail` onto
`secondaryText`. The panel already paints a third wrapping caption when
`detailText` is set (`CapturePanelView.swift`): directives already use
primary / secondary=`summary` / `detailText`=`detail`. Record values leave
that third line empty.

Command Mode already has a two-span row: `.bob-cmd-completion-value` plus a
muted 11px nowrap-ellipsis `.bob-cmd-completion-description`. That ellipsis
is too tight for a discriminating sentence. Schema Card chips are tighter
still. The redesign is: keep chips for scanning, stacked wrapping two-line
rows for picking and editing.

![Today the choice label is primary and the outline breadcrumb occupies secondary text. The proposal keeps the label primary, puts the description on the second line, and moves the breadcrumb to the existing third line.](album_choice_descriptions__grk_assets/completion_slots.png)

*Figure 2. Completion-row slots. uj.7's breadcrumb stays `detail`; a new
additive `description` takes the secondary line. Empty descriptions keep
today's one- or two-line layout. Source:
`album_choice_descriptions__grk_assets/completion_slots.mmd`, Mermaid CLI
12.0.0 (SVG 530 × 860 px, fit 100%).*

Capture latency budgets still apply (`decisions:capture-keystrokes-have-latency-budgets`).
Descriptions ride the parsed schema, the same as labels and parents. The
payload grows by one short string per visible choice, nowhere near the
300 KB opt-in ceiling. The plan still owes a before/after bench of the
`capture-complete` lane, because every capture change states its lane cost.

### Analogues that already split name from definition

- **GitHub labels.** Identity is `name`. `description` is optional on the
  API (100-character cap), shown in the picker and on hover. Search-in-description
  arrived later (2018) and is a follow-up, not v1.
- **LSP `CompletionItem`.** `label` is the row, `detail` is context (type,
  module, breadcrumb), `documentation` is the definition. Clients hide
  empty documentation. That is the three-slot layout Figure 2 adopts.
- **Album `summary:` in this vault.** One plain line, warn at 140
  characters, warn if missing, do not hold the album
  (`src/native/albums/mod.rs` `summary_findings`). Choice descriptions
  should copy that finding set, not invent a stricter one.

### `bob-cli-uj` is the reason to wait, not the place to land

Epic `bob-cli-uj` is in progress. Closed: uj.1 (parser + `ChoiceOutline`),
uj.2 (update ops + compact), uj.3 (nested paths + `album_subtracks_v1`),
uj.5 (outline order, two commits), uj.7 (capture breadcrumbs), uj.8
(plugin path parsers + `albumChoiceEntry`). In progress: uj.4 (chapter
pages / `track_render.rs`), uj.6 (editions), uj.9 (Track Card outline),
uj.10 (Album Card nested index), uj.11 (choice pickers + Schema Card
parent picker), uj.12 (pilot: nest zettel sections).

The live report in this workspace already advertises `album_subtracks_v1`
(`src/native/albums/report.rs`). Installed `bob` on PATH may lag; clients
decode capabilities, they do not assume the binary.

Coordination is a file-ownership question, not a product-coupling question.
Choice descriptions do not need parent pointers, nested paths, or chapter
inlining. They need the mapping-form parser that uj.1 already shipped, and
they must not fight the open editors of `track_render.rs`, the Track Card
header, the Schema Card, or `sase_blog_zettel.md`'s `section` map.

## Requirement adjustments

Called out explicitly; each row changes the task as written.

| # | As written | Adjusted to | Why |
| --- | --- | --- | --- |
| **A1** | Require every choice to specify a description | Optional at parse. Schema Card requires it when *adding* a choice. `bob albums check` warns `album_choice_description_missing` (and multiline / long) on every Choices value. Existing albums keep parsing. | Parse-time require rewrites 82 string-form entries, churns fingerprints, and holds albums. Album `summary:` is the precedent. |
| **A2** | Show descriptions in completion menus; maybe redesign | New additive JSON `description` on `RecordValueCandidate`. Mac: label → primary, description → secondary, uj.7 `detail` → existing `detailText` third line. Empty description keeps today's layout. Obsidian pickers get wrapping two-line rows after uj.11. Matching stays key+label in v1. | `detail` is the breadcrumb. Overloading it breaks uj.7 and older Mac clients. The Mac already has the third line. |
| **A3** | Parallel with `bob-cli-uj` as much as possible, but not more so | New epic. Start parser / JSON / fingerprint / update ops / capture field / Mac `decodeIfPresent` / `albumChoiceEntry` now. Wait: Track Card subtitle (uj.9), Schema Card editor + pickers (uj.11), track `summary:` projection (uj.4), zettel `section` copy (uj.12). | Folding is more-so. The open phases own those files. |
| **A4** | Show descriptions on the Track Card, visually appealing | Paint in the unused property-card subtitle. Sync writes the choice description to track frontmatter `summary:`. Omit the element when empty (the kit already does). Do not add a dek chip, a new cabinet, or a second `[!track]` sentence. | Local-first needs the bytes on the page. Album cards already use this slot for `summary`. Membership and definition are different sentences. |
| **A5** | *(unspecified: matching and search)* | v1 match is still key and label. Do not search descriptions. | Short words (`the`, `a`, `in`) would light up every row. GitHub's search-in-description is a later gift. |
| **A6** | *(unspecified: YAML shape)* | String form stays legal. Mapping allowlist becomes `label \| parent \| description`. Compact to a string only when `label` is the only remaining key. Block style when `description` or `parent` is present. Key order: `label`, `parent`, `description`. | uj.2 already compact-on-clear. A description must survive `parent: null`. Unknown keys stay refused. |
| **A7** | *(unspecified: fingerprint and JSON)* | Fingerprint stays `[value, label]` or `[value, label, parent]` when description is absent. With a description: `[value, label, parent_or_null, description]`. `schema_json` and capture JSON add `description` only when nonempty (`skip_serializing_if`). Capability `album_choice_descriptions_v1`. No `!`. | Flat albums without descriptions stay fingerprint-stable. Additive JSON on the daily train (`decisions:bob-cli-releases-ride-a-daily-train`). |
| **A8** | Backfill all existing vault choices | Backfill all 82, in two waves. Wave 1: every album except zettel `section`, after the parser lands. Wave 2: zettel `section`, after uj.12 writes `parent:`. Quality bar in the next section; proposed copy in the appendix. | Mixing description lines into the pilot's `parent:` diff makes uj.12 unreviewable. |
| **A9** | *(unspecified: quality bar)* | One plain line. No markdown, no wikilinks, no newlines. Warn at 140 characters (album `summary` rule). Discriminating: say what the siblings do not. Refuse tautology in review, not in the parser. | The feature is the copy. A parser cannot write it; a warning can keep it short. |
| **A10** | *(unspecified: docs and memory)* | `docs/records.md` Choice outlines + `choice.add`/`choice.set` tables. After landing, a decision record (`decisions:album-choice-descriptions-are-optional-at-parse` or similar) via `/sase_memory_write`. No new glossary species: it is a property of a choice, like `parent`. Track Card / Album Track strands gain a sentence once the subtitle ships. | `decisions:decision-rules-are-read-at-planning-time`. The next planner must not re-litigate parse-time require. |

## Recommended design

### Schema and writer

Extend `RecordChoice` with `description: Option<String>`. Trim; empty
becomes `None`. Mapping-form unknown keys still fail. String form is
unchanged.

```yaml
# still legal
seed: 🌱 Seed

# description without parent
seed:
  label: 🌱 Seed
  description: A claim captured; the zettel is not yet drafted.

# parent (uj) plus description
macros:
  label: 📜 Prompt language (macros)
  parent: what
  description: The prompt language: macros, expansion, and named phrases.
```

`choice.add` and `choice.set` grow optional `description`. Empty string
clears it. `parent: null` with a remaining description writes
`{label, description}`, not a string. Inverse ops restore the key.

Check findings, modeled on `summary_findings`:

| Code | When |
| --- | --- |
| `album_choice_description_missing` | Choices value with no description |
| `album_choice_description_multiline` | Newline in the text |
| `album_choice_description_long` | More than 140 characters |

None of these hold the album. Schema Card save refuses multiline and
refuses a blank description on `choice.add`. Editing an old choice's label
does not hostage the save behind a backfill.

`bob albums sync` copies a nonempty description onto the track page:

```yaml
summary: A claim captured; the zettel is not yet drafted.
```

Clearing the choice description removes the track `summary:` on the next
sync, the same way other generated keys come and go. Wait for uj.4 before
touching `track_render.rs`.

### Surfaces

**Track Card.** After uj.9: `subtitle: model.summary || ""` from local
frontmatter, with the report's choice `description` as a same-text patch
only when the report item is `current` (the same rule the dek already uses
for counts). CSS stays. Empty stays omitted. The kicker, tile, title, and
dek chips do not change.

**Schema Card.** After uj.11: keep the chip cloud for scanning (tooltip =
description). The editor list becomes stacked rows: emoji + label on line
one, wrapping description on line two, textarea when the row is selected.
If any choice on the field has a description, the whole list uses stacked
rows so mixed fields do not jump layout.

**Capture panel.** After the bob-cli field ships: Mac maps as in Figure 2,
`decodeIfPresent` so an older `bob` still works. Version skew is kind:

| bob | Mac | What the row shows |
| --- | --- | --- |
| old | old | label; breadcrumb as secondary (uj.7) |
| new | old | label; breadcrumb as secondary; description ignored |
| old | new | label; breadcrumb as secondary (no description field) |
| new | new | label; description as secondary; breadcrumb as third line |

**Obsidian Record Card picker.** After uj.11's tree picker: indent + label
on line one, wrapping description on line two, breadcrumb already in the
tree indent. Two lines max, ellipsis on line two.

**Command Mode.** Do not reuse the 11px nowrap ellipsis for this. Album
choice picking is the Schema Card and the Record Card picker, not the
command sheet.

### Sequencing (the "not more so" rule)

A new epic, not a uj phase. File-level waits only:

| Work | When | Why |
| --- | --- | --- |
| Parser, fingerprint, `schema_json`, check findings, `docs/records.md`, capability | **Now** | uj.1 is closed; `schema.rs` is free |
| `choice.add` / `choice.set` `description`, compact rule | **Now** | uj.2 is closed; ops must keep descriptions through later reparents |
| Capture `description` field; matching unchanged; lane bench | **Now** | uj.7 is closed; do not touch `detail` |
| Mac `decodeIfPresent` three-line mapping | **Now** (after the JSON field) | Thin client; uj.7's `secondaryText = detail` remap is this epic's |
| `albumChoiceEntry` pass-through | **Now** | uj.8 is closed; additive |
| Track `summary:` projection | **After uj.4** | `track_render.rs` is open |
| Track Card subtitle paint | **After uj.9** | Header rewrite is open |
| Schema Card textarea, picker two-line rows | **After uj.11** | Parent picker is open |
| Vault copy, all albums except zettel `section` | **After parser** | No uj file conflict |
| Zettel `section` copy | **After uj.12** | Pilot owns that mapping |

Release: additive JSON, no `!`, no `Cargo.toml` / `CHANGELOG.md` edits
(`decisions:bob-cli-releases-ride-a-daily-train`). Plugins and Mac decode
the new field with the same `decodeIfPresent` / missing-key discipline the
thin-client decision already requires.

### Quality bar for the backfill

One sentence. Present tense. Name the boundary the siblings share. Do not
repeat the label. Do not mention the emoji. Do not write "use this when."
Prefer "A claim captured; the zettel is not yet drafted." over "Seed status
for new zettels."

Spend length where the taxonomy is a judgment call (zettel status, eat
category, adventure slot/setting). Cadence labels (`Monthly`) get a
confirming clause, not an essay. The appendix is a starting draft for
Bryan's ear, not parser output.

## Recommended solution

Ship a small epic, `album_choice_descriptions`, that runs beside the rest
of `bob-cli-uj` and never inside it.

1. **bob-cli parser and writer.** Optional `description` on `RecordChoice`.
   Fingerprint and JSON additive. Update ops and compact rule. Check
   warnings. Capability `album_choice_descriptions_v1`. Docs.
2. **Completions.** Additive `description` on `RecordValueCandidate`. Mac
   three-line mapping. Bench `capture-complete`. Matching unchanged.
3. **Plugins, after uj.8 (already closed) and uj.11 (wait for pickers).**
   `albumChoiceEntry` grows now. Schema Card editor and two-line pickers
   wait.
4. **Track projection and card, after uj.4 and uj.9.** `summary:` on the
   stored page; subtitle on the card.
5. **Vault copy.** Wave 1 as soon as (1) is installed on the hosts that
   write the vault. Wave 2 after uj.12. Use the appendix, then edit by ear.

That is intuitive (the album-summary analogue, in the summary slot),
reliable (optional parse, additive JSON, local-first bytes, one writer),
and beautiful (one muted wrapping line under a strong title, chips left
alone, capture rows that grow only when there is something to say).

The original "require" survives as a form constraint on new work and as a
check warning on old work. It does not survive as a parser hold. That is
the adjustment I would insist on before writing the plan.

## Appendix: proposed vault copy

Drafts for all 82 live choices. Identity keys unchanged. Edit freely;
the bar is discriminating, not canonical.

### `sase_blog_zettel` · status

| Key | Proposed description |
| --- | --- |
| `seed` | A claim captured; the zettel is not yet drafted. |
| `draft` | Prose is underway; the argument is not ready to place. |
| `ready` | Drafted and ready to insert into the blog outline. |
| `placed` | Living in the blog manuscript at its section. |
| `later` | Worth keeping, but not for this pass of the blog. |
| `cut` | Rejected; keep the note so the claim is not recaptured. |

### `sase_blog_zettel` · section

Wait for uj.12 before writing these. The sentences describe what belongs
in the chapter, not the title.

| Key | Proposed description |
| --- | --- |
| `intro` | Why this blog exists and how to read it. |
| `what` | The abstractions that make SASE a system, not a prompt pack. |
| `macros` | The prompt language: macros, expansion, and named phrases. |
| `the_agent_cli` | How an agent CLI hosts a turn and talks to tools. |
| `memory` | Durable notes the agent reloads every turn. |
| `turn` | Nested units of work from one reply up to a tribe. |
| `gate` | Confirmation stops that keep dangerous actions explicit. |
| `plan` | Artifacts an agent writes and later agents resume from. |
| `project` | The workbench: repos, stitches, and the agent working copy. |
| `automation` | Config, plugins, and services that run outside a turn. |
| `how_i_use_sase` | The author's daily practice, not the spec. |
| `not_ready` | Honest limits; why SASE is not a product yet. |
| `future` | Work that is named and not yet built. |
| `close` | The ending argument and what to do next. |

### `adventures` · status

| Key | Proposed description |
| --- | --- |
| `to_try` | On the list; we have not gone yet. |
| `loved` | A hit; we would go again soon. |
| `liked` | Enjoyed; not a first pick next time. |
| `tried` | We went; no strong verdict yet. |
| `later` | Wait until the kids are older. |
| `not_for_us` | Tried or judged a miss; do not recapture. |

### `adventures` · category

| Key | Proposed description |
| --- | --- |
| `park` | Playgrounds, parks, and outdoor play structures. |
| `play` | Indoor play, sports, and classes with a session. |
| `animals` | Zoos, farms, aquariums, and nature walks. |
| `books` | Libraries, bookstores, and story times. |
| `treats` | The outing is the snack: bakeries, ice cream, bubble tea. |
| `shops` | Errands that are an adventure for the kids. |
| `sights` | Trains, planes, lookouts, and watching the world go by. |
| `seasonal` | Holidays, fairs, and once-a-year events. |
| `home` | An adventure we run at home. |

### `adventures` · slot

List field; a record may wear more than one. These three overlap on
purpose, so the copy has to draw the clock.

| Key | Proposed description |
| --- | --- |
| `morning` | Before lunch; nap-friendly timing. |
| `daylight` | The main daytime window, not early morning or evening. |
| `evening` | After dinner, or dusk. |

### `adventures` · setting

| Key | Proposed description |
| --- | --- |
| `indoor` | The whole outing is inside. |
| `outdoor` | The whole outing is outside. |
| `mixed` | Split between inside and outside. |

### `eat` · status

| Key | Proposed description |
| --- | --- |
| `to_try` | Not eaten there yet. |
| `liked` | Would go back. |
| `not_liked` | Would not go back. |

### `eat` · category

Buckets share restaurants; the copy names the *reason* for the visit.

| Key | Proposed description |
| --- | --- |
| `coffee` | Coffee shops and dessert stops, not a meal. |
| `breakfast` | Breakfast or brunch as the meal. |
| `salad` | Salads, grain bowls, and juice bars. |
| `sandwich` | Subs, cheesesteaks, and deli sandwiches. |
| `burger` | Burgers, hot dogs, and wings. |
| `pizza` | Pizza and Italian sit-down. |
| `mexican` | Mexican and other Latin. |
| `asian` | East and Southeast Asian. |
| `dinner` | Sit-down dinner and drinks that are not the other buckets. |

### `movies` · status and verdict

| Key | Proposed description |
| --- | --- |
| `to_watch` | In the queue. |
| `watched` | Finished. |
| `loved` | A favorite; would rewatch. |
| `liked` | Glad we watched it. |
| `meh` | Fine, not a recommendation. |
| `disliked` | Would not watch again. |

### `podcasts` · status

| Key | Proposed description |
| --- | --- |
| `to_try` | Not in the podcatcher yet. |
| `subscribed` | Currently subscribed. |
| `unsubscribed` | Was subscribed; left. |

### `subscriptions` · status, cadence, pricing

| Key | Proposed description |
| --- | --- |
| `to_cancel` | The decision is cancel; waiting on the act. |
| `to_decide` | Keep-or-cancel is still open. |
| `active` | Paying and keeping. |
| `cancelled` | No longer paying. |
| `monthly` | Billed once a month. |
| `four_weekly` | Billed every four weeks, not on a calendar month. |
| `quarterly` | Billed four times a year. |
| `yearly` | Billed once a year. |
| `fixed` | Same amount each period. |
| `variable` | Amount moves with usage. |

### `tv` · status and verdict

| Key | Proposed description |
| --- | --- |
| `to_watch` | In the queue. |
| `watching` | In progress across episodes. |
| `watched` | Finished the run we meant to finish. |
| `dropped` | Stopped before the end. |
| `loved` | A favorite; would rewatch. |
| `liked` | Glad we watched it. |
| `meh` | Fine, not a recommendation. |
| `disliked` | Would not watch again. |

### `word_of_the_day` · status

| Key | Proposed description |
| --- | --- |
| `to_use` | Learned; not yet used in the wild. |
| `used` | Spoken or written in real use. |

## Governing decisions

Consulted at research time (`decisions:decision-rules-are-read-at-planning-time`):

- `decisions:album-tracks-are-stored-projections` — sync is the only
  writer; the description reaches the Track Card through stored
  `summary:`, not a plugin-only overlay.
- `decisions:cabinets-absorb-catalogs-at-render-time` — do not hide or
  rewrite the `[!track]` callout to smuggle a definition.
- `decisions:mac-capture-is-a-thin-client` — bob emits `description`;
  the Mac only paints it.
- `decisions:capture-keystrokes-have-latency-budgets` — descriptions
  ride parsed schema; the plan still benches the complete lane.
- `decisions:bob-cli-releases-ride-a-daily-train` — additive JSON, no
  version or changelog edits, no `!`.

## Open follow-ups (not v1)

- Search-in-description for capture and Schema Card filters, after the
  copy exists and false positives can be measured.
- Printing `summary:` on track PDF editions (frontmatter is easy to
  drop in print).
- A tautology linter. Review is cheaper than a parser heuristic.
- Requiring descriptions on *every* save, including label-only edits of
  legacy choices. Too hostile until the backfill has landed.
