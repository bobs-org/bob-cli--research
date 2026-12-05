# Album choice descriptions: research (`__mus`)

Researcher: mus (4-researcher swarm, independent report).
Request: require a `description` on every album-note choice (e.g. the
`sase_blog_zettel` album's `section` and `status` fields), backfill excellent
descriptions for all existing choices, show them on track cards, show them in
choice completion menus (possibly redesigning an interface or two), lead the
design, coordinate with the in-progress `bob-cli-uj` epic as much as parallel
work allows, and critique the plan.

## 1. How album choices work today

### 1.1 Schema shape (`bob-cli`, `src/native/records/schema.rs`)

- One choice is `RecordChoice { value, label, parent }` (`schema.rs:625`).
  There is **no description, no emoji, no help text** at the schema layer.
- Vault frontmatter form, parsed by `parse_choice_kind` (`schema.rs:1384-1498`):
  `values: {key: Label-string | key: {label, parent}}`.
  Unknown mapping keys are **rejected** (`schema.rs:1457-1464`, error
  `"choice {choice:?} has unknown key {key:?}; expected label and parent"`).
  This strictness matters — see §4.1.
- `parent` is the subtrack mechanism `bob-cli-uj` just built: any choice of a
  single-value Choices field may name another choice of the same field
  (`key: {label, parent}`), with `ChoiceOutline` (`src/native/records/choice_outline.rs`,
  `MAX_OUTLINE_DEPTH = 16`) deriving one canonical pre-order tree.
- The live example: `~/bob/sase_blog_zettel.md` declares `status` (6 flat
  choices: `seed/draft/ready/placed/later/cut`) and `section` (15 choices:
  `intro/what/macros/the_agent_cli/memory/turn/gate/plan/project/automation/how_i_use_sase/not_ready/slop/future/close`),
  with `walk_by: section` and `index_group_by: section`.

### 1.2 The parallel `update` protocol has a *different* choice shape

`bob albums update` (`src/native/albums/update/protocol.rs:194-208`) uses
`ChoiceDraft { label, emoji, parent }` — note **`emoji` exists here but not in
`RecordChoice`**, and `description` exists in neither. The accepted-keys list at
`protocol.rs:844` (`label | emoji | parent`) will also need the new key, plus
`choice.set` support (`protocol.rs:1023`), consequence rendering
(`run.rs:849-885`, `plan.rs:425-431`), and inverse ops for Undo.

### 1.3 JSON surfaces that already expose choices

- `RecordField::schema_json` (`schema.rs:386-422`) emits each choice as
  `{value, label, count, parent?}`. This is what `bob albums list/show -f json`
  reports carry (`report.rs:77-100`), and therefore what the Obsidian plugins
  and Bob Mac Capture *could* read without a new endpoint. A `description`
  key slots in here naturally.
- `schema_fingerprint` (`report.rs:667`) tracks semantic changes. Description
  text must be folded in (it changes rendered output), or fingerprint-gated
  flows (`show` vs `update -i expect`, track `Current`/`Stale`) will disagree.

### 1.4 Every consumer that would have to display a description

| Consumer | Current choice display | Description slot |
|---|---|---|
| Track page (`track_render.rs:render_track`) | `[!track]` callout: tally + "Every N whose F is L" + member list | New dek line under the title; frontmatter has `title` but no summary slot — needs one or a body convention |
| Track Card plugin (`249ze-track-card-model.js`, `249zf1`) | kicker, tally, rail from frontmatter + cached report item | The uj `card_outline` phase already plans a "dek split" — description feeds it |
| Record Card `=` choice picker (`242n/242o` plugin) | label rows | Second-line / dimmed suffix per row; uj.11 `choice_pickers` rebuilds this picker as an indented pre-order tree — same rows |
| Schema Card choice display + Parent picker (`241w/241x/241yc/242c`) | nested labels | Same redesign as above |
| Capture panel `capture-complete` record values (`capture_complete/records.rs:choice_suggestions`, `model.rs:305-320`) | `display` = label, `detail` = breadcrumb (uj.7, commit `a36d67a6`) | **Collision: `detail` is taken.** Needs a second field or a combined format |
| Shell completion (`completion/providers.rs:255-290`) | `field=value` line, description = label | Append description to the description column |
| Mac Capture completion rows | `secondaryText` ← `detail` (per uj plan) | Same single-slot collision as capture panel |
| Album PDF editions (`highlights_ref/note_snapshot/album.rs`) | group headings | Optional: group subtitle; defer |

### 1.5 The `detail` collision is the crux of the "redesign an interface" ask

uj.7 (already landed in this checkout, `a36d67a6`) gave `RecordValueCandidate`
an optional `detail: "in <ancestor labels joined with ›>"`, rendered as
secondary text. A choice can now need **two** pieces of secondary text at once:
*where it lives* (breadcrumb) and *what it means* (description). The capture
panel and Mac Capture both expose exactly one secondary line today. So yes —
at least one interface needs a redesign, but it is a small one: either a
second optional JSON key with two-line rows, or one composed line. §5
recommends the second key with a composed fallback.

## 2. Coordination with `bob-cli-uj`: what can run in parallel and what cannot

`bob-cli-uj` (epic, `IN_PROGRESS`) adds subtracks: mapping-form choices,
nested track paths, chapter pages, outline-order walk, nested `[!records]`
groups, capture breadcrumbs (done), card outline, choice pickers, and a pilot
that nests the SASE blog's abstraction sections under `what`. I read the epic
bead and `sase/repos/plans/202612/album_subtracks.md`.

Phases already landed in this checkout: `choice_outline` (uj.1),
`outline_updates` (uj.2), `subtrack_pages` (uj.3), `capture_breadcrumbs`
(uj.7), plugin `card_paths` (uj.8). Still in flight: `chapter_pages` (uj.4),
`outline_order` (uj.5), `edition_chapters` (uj.6), `card_outline` + Track Card
outline (uj.9/10), `choice_pickers` (uj.11), `pilot` (uj.12).

### 2.1 Parallel-safe now (touches files uj is done with or never touches)

- `RecordChoice` gains `description: Option<String>`; `parse_choice_kind`
  accepts the `description` key; `schema_json` emits it; fingerprint folds it
  in. uj's remaining phases touch `tracks.rs`, `projection.rs`,
  `grouping.rs`, `walk.rs`, `track_render.rs` (chapters), and edition
  templates — not the choice parser. Low conflict risk.
- `bob albums update`: `ChoiceDraft.description`, `field.add`/`choice.set`
  validation, plan/run consequences, inverse ops, tests. uj.2 (outline-safe
  update) is closed; remaining uj work does not touch the update protocol.
- `bob albums check`: a missing-description hint (warning, never error —
  see §3.1). New code.

### 2.2 Must sequence *after* uj lands (same lines, same rows)

- **Capture completion rows** (`capture_complete/records.rs`,
  `model.rs`): uj.7 just wrote `choice_suggestions` + `detail`. Description
  work edits the same function and the same struct. Parallel edits here =
  guaranteed merge conflict plus a confused `detail` semantic.
- **Track rendering** (`track_render.rs`): uj.4 `chapter_pages` is rewriting
  parent-track bodies right now. A dek line added in parallel would fight it.
- **All plugin picker/card work** (`249ze/249zf1`, `242n/242o`,
  `241w/241x/241yc`, Records cabinet `241te/241tb`): uj.9/10/11 own these
  files and their e2e suites. The description display is a follow-up diff on
  top of the uj.11 tree picker, not a parallel edit.
- **Vault authoring** (the backfill): uj.12's pilot nests `macros`,
  `the_agent_cli`, `memory`, `turn`, `gate`, `plan`, `project`, `tools`,
  `automation` (plus `slop → not_ready`) under `what` through `bob albums
  update`. Authoring descriptions for those same `section` choices before or
  during the pilot means writing envelopes against a moving outline and
  re-reviewing every consequence. Do the backfill after the pilot's outline
  is accepted — with one exception in §5.4.

Net: roughly half the work (schema, protocol, JSON, fingerprint, check,
docs, plus authoring the *flat* `status` descriptions) can run parallel to
uj today; the display half must queue behind uj.7/uj.4/uj.11 respectively.
That is "as much as possible but not more so": the boundary is real, drawn
at shared structs and shared UI rows, not at team preference.

## 3. Critique of the plan as stated

### 3.1 "Require" is too strong — make it required-by-lint, not required-by-parser

The request says choices should "specify a description", i.e. mandatory.
A hard requirement (parse error on missing `description`) would:

- break every existing album in the vault until backfilled, turning `bob
  albums sync/check` red across the board on upgrade day;
- punish third-party or legacy albums Bryan imports;
- conflate *meaning* (needed for correctness) with *documentation* (needed
  for clarity) — the parser should enforce the former, nudge the latter.

Adjustment: `description` is **optional in the grammar, required by
convention**. Enforcement is `bob albums check` emitting a per-choice hint
(`choice X of field Y has no description`) plus the Schema Card surfacing an
empty-description affordance. This matches how `summary` behaves on albums
today and how uj treats outline problems (hold the field, don't fail the
world). If Bryan wants teeth later, add a strict flag — do not ship strict
on day one.

### 3.2 Cap the length and the markup

"Excellent descriptions" plus "visually appealing" pulls toward prose; every
target surface (picker row, secondary text, track dek, shell column) fits
about one sentence. Unbounded markdown in a description guarantees truncation
bugs and layout breakage in at least one client.

Adjustment: one line, plain text, ≤ 140 characters, non-empty after trim,
enforced at parse (`InvalidChoice` on violation, same as labels today).
No links, no markup; render through the existing `inert_text` paths. If a
choice genuinely needs an essay, that essay belongs in the track page body
or a record — the description stays a gloss. The 140 cap mirrors picker-row
ergonomics, not a moral judgment.

### 3.3 Do not redesign more interface than the `detail` collision demands

The request anticipates redesigning "an interface or two to give us more room".
The honest accounting: only the completion rows (capture panel + Mac Capture
+ shell completion) have a one-secondary-line constraint, and uj.7 just spent
that line on breadcrumbs. Everything else (track dek, picker rows, Schema
Card) has natural room already or is being rebuilt by uj.11 anyway.

Adjustment: exactly one interface change — completion candidates gain an
optional second descriptor — and even that ships with a composed single-line
fallback (`description · in breadcrumb` / breadcrumb-only / description-only)
so older Mac Capture builds degrade gracefully. No new panels, no new cards,
no picker redesign beyond what uj.11 already owns.

### 3.4 Backfill quality needs a budget, not just an instruction

"Excellent descriptions for all existing album choices" is vault-wide
authoring across every album, and quality varies with effort. Unbounded,
it blocks the feature; underspecified, it ships filler ("Seed posts",
"Intro section").

Adjustment: scope the backfill explicitly — every Choices field of every
album gets a description per choice, drafted in `bob albums update` dry-run
envelopes per album, reviewed in the Schema Card, one commit per album.
Start with `sase_blog_zettel` (`status` × 6 + `section` × 15) as the exemplar,
since Bryan reads those tracks daily. Filler check: a description that
restates the label ("Draft: draft posts") fails review; each must say what
*belongs* in the choice (e.g. `seed`: "one claim per record, not yet
argued, safe to cut or promote").

### 3.5 Forward-compatibility is a release-train issue, not just a code issue

Per `decisions:bob-cli-releases-ride-a-daily-train`, at most one release per
New York day after full CI on the exact SHA, no release PR, and CLI/JSON
contract breaks ride with `!`. Two consequences:

- The strict unknown-key rejection (§1.1) means vault frontmatter carrying
  `description` **fails to parse on older bob binaries**. Vault authoring
  must wait for the release carrying the parser, and — following the uj.12
  pilot pattern — every host (apollo, athena, Mac) must report the new
  capability before the vault is touched. Recommend a capability token in
  the `bob albums list -f json` capabilities (uj uses
  `album_subtracks_v1`; this work wants e.g. `album_choice_descriptions_v1`).
- Adding `description` to `schema_json` choice entries and to
  `RecordValueCandidate` is additive (`skip_serializing_if None`), so old
  readers ignore it — but the uj.11-era plugin normalizer
  (`trackCardChoiceEntry`: string | `{label, parent}`) must be audited once
  more so a `{label, parent, description}` entry never renders
  `[object Object]` anywhere the first audit missed.

## 4. Design details

### 4.1 Grammar and validation (bob-cli)

```yaml
values:
  seed:
    label: 🌱 Seed
    description: One claim per record, not yet argued; safe to cut or promote.
  macros:
    label: 📜 Prompt language (macros)
    parent: what
    description: SASE's prompt-language abstraction and its macro set.
```

- `description`: optional string, trimmed non-empty, single line, ≤ 140
  chars. Reuse the `InvalidChoice` diagnostics and the unknown-key error
  (which then reads `expected label, parent, and description`).
- Bare-string form (`key: Label`) stays valid and means "no description" —
  this is what keeps every existing album parsing on upgrade day.
- `RecordChoice { value, label, parent, description: Option<String> }`.
  All constructors updated (`schema.rs:1423`, `:1492`, walk tests,
  `ChoiceOutline::build` callers take it through unchanged).
- `schema_json` emits `"description"` only when set (mirrors the
  `parent`-only-when-set precedent, `schema.rs:2966` test).
- `schema_fingerprint` folds descriptions in. Rationale: descriptions render
  onto Bob-owned pages (track dek), so a description edit must flip track
  state to `Stale` and re-sync — otherwise `show`'s fingerprint and the
  stored page disagree silently. This also makes description-only edits
  undoable/reversible through the normal sync path.
- `bob albums update`: `ChoiceDraft` gains `description: Option<String>`;
  accepted keys become `label | emoji | parent | description`;
  `choice.set` accepts a description-only set; dry-run consequences render
  old → new description; inverse ops restore it. Validation identical to
  the parser (length/line).

### 4.2 Track Card display

- Track pages are Bob-owned stored projections
  (`decisions:album-tracks-are-stored-projections`): one writer
  (`bob albums sync`), `TRACK_VERSION`-pinned bytes. Render the description
  as a one-line dek directly under the title/alias block, before the
  `[!track]` callout — or as the callout's first line if the uj.4 chapter
  rewrite owns the header by then (coordinate with whoever lands first;
  uj.4 owns the header today).
- Missing description renders nothing (no "No description" placeholder —
  placeholders train authors to ignore them; the `albums check` hint and
  the Schema Card affordance are the prompts).
- Track Card plugin: feed the dek from the cached album report item
  (frontmatter + report, never a vault read — the model's local-first rule,
  `249ze` header comment). Style: quiet tone, same treatment the uj
  `card_outline` phase gives section rows.
- Chapter pages (uj.4): children keep their own deks; the parent chapter
  does not inline child descriptions beyond section headings (prevents a
  wall of glosses on the `what` chapter, which will have ~9 subsections).

### 4.3 Completion menus (capture panel, shell, Mac Capture)

- `RecordValueCandidate` gains `description: Option<String>`
  (`skip_serializing_if None`), populated from the already-parsed schema —
  no new I/O per keystroke, same budget discipline uj.7 established
  (`choice_suggestions` builds from `&RecordChoice`, outline already in
  hand).
- Rendering rule (all clients): if both present, one composed secondary
  line — `description` first, then `in breadcrumb` (e.g.
  `Prompt-language macros · in 🧱 What is SASE?`). If space allows two
  lines (Record Card tree picker post-uj.11), split them: description as
  the dimmed second line, breadcrumb as today. `detail` keeps its exact
  uj.7 meaning; nothing that reads `detail` changes behavior.
- Shell completion (`providers.rs:record_context`): description column
  becomes `"{label} — {description}"` truncated to terminal width; no
  structural change to candidate lines.
- Mac Capture: `decodeIfPresent` for the new key (old builds ignore it —
  additive and safe); set secondary text to the composed line. No layout
  change, no new row type. This is the entire "interface redesign": one
  optional string, one composed line.
- `docs/completion.md` documents the new key alongside `detail`.

### 4.4 What "excellent" means for the backfill (concrete bar)

Each description must answer "what belongs here" in ≤ 140 chars, never
restate the label, and stay stable across the uj.12 nesting (describe the
category, not its position — `macros` is about prompt language whether it
is a root or a child of `what`). Draft exemplar set for `sase_blog_zettel`:

- `status`: `seed` "One claim per record, unargued; safe to cut or promote."
  `draft` "Claim accepted, prose not yet written." `ready` "Reviewed prose,
  awaiting placement." `placed` "Published into the draft sequence."
  `later` "True but out of scope for v1; revisit, don't argue now."
  `cut` "Argued out; kept as a record of what the post doesn't claim."
- `section`: one line each in the same spirit (e.g. `what` "The core
  abstractions money-quote: what SASE is, not how to use it."; `slop`
  "The definitional fight over 'AI slop' and why SASE rejects the frame.").

Bryan reviews these in the Schema Card; his edits are the taste calibration
for the remaining albums.

## 5. Recommended solution

**Do it, with the four adjustments above (lint-not-parser, 140-char plain
text, one-line completion composition, explicitly scoped backfill).**
It is a good idea: choice labels carry emoji + a few words, and nobody can
tell `later` from `cut` or `gate` from `plan` without tribal knowledge —
exactly the kind of tacit vault lore that should live in the vault, rendered
where the choice is offered. The cost is one optional string plumbed through
shapes that already exist, plus authoring time.

### Phasing (respects the uj boundary in §2)

1. **Core (parallel-safe, start now).** Parser + `RecordChoice.description`
   + `schema_json` + fingerprint + `bob albums update` protocol/consequences/
   inverses + `albums check` missing-description hints + `docs/records.md`
   + capability token `album_choice_descriptions_v1`. Mark JSON additions
   with `!` per the release-train decision. No uj file overlap.
2. **Authoring, flat fields (parallel-safe).** `status`-style flat-choice
   descriptions for all albums via per-album update envelopes. Flat fields
   are untouched by uj.12's nesting (which targets `section`-style
   outlines), so no rework risk.
3. **Completion (after uj.7 — already landed, so next).**
   `RecordValueCandidate.description`, composed secondary line, shell
   completion column, Mac Capture `decodeIfPresent`, bench the lane
   (uj.7's bench procedure), `docs/completion.md`.
4. **Track dek (after uj.4 lands).** `TRACK_VERSION` bump, dek rendering,
   Track Card model/build/reading + Live Preview twin, e2e assertions,
   `docs/track-card.md`-side updates.
5. **Pickers (on top of uj.11).** Record Card tree-picker description
   lines + Schema Card nested display, Parent-picker preview carries
   descriptions, e2e reparent step asserts descriptions survive a move.
6. **Vault pilot (after uj.12 accepts the outline).** Author `section`
   descriptions against the *nested* outline, one `bob albums update`
   envelope, `sync -d` review, single commit, second sync no-op, then the
   remaining albums one commit each. Gate on every host reporting the new
   capability first (apollo, athena, Mac) — same gate uj.12 uses.

### Explicit non-goals

- No required-at-parse descriptions; no strict flag in v1.
- No description on list-field choices beyond the same optional key (lists
  share the grammar for free; no special UI).
- No PDF edition subtitles in v1 (revisit if the dek proves its worth on
  cards).
- No new panels, cards, or picker redesigns beyond uj.11's tree + the
  composed completion line.

### Biggest risks

1. **Vault-before-binary**: authoring `description` before all hosts ship
   the parser breaks old reads (strict unknown-key rejection). Mitigated by
   the capability gate in phase 6.
2. **uj drift**: uj.4/uj.11 are mid-flight in the same files phases 4–5
   need. Mitigated by the ordering above; if uj stalls, phases 1–3 still
   ship standalone value (JSON + completion + check hints).
3. **Filler backfill**: mitigated by the §4.4 bar + Bryan-reviewed exemplar
   + one-commit-per-album reviewability.
