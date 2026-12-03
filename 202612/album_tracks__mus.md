# Album tracks: grouped reading files for record albums

Researcher: mus · 2026-12-03 · swarm report (`__mus`)

Task: `^album-tracks` in `~/bob/bob.md` — "Album Tracks":

- Any album field with a set of fixed values (e.g. status, category, section)
  results in a file named `<album>/tracks/<field>/<value>.md`!
- Track files render fast and lazily!
- Add a new "album tracks" glossary strand!
- Track files contain one H2 section for each record that uses that track!
  The entire record (including markdown sections, which should be leveled up)
  should be rendered under each of these H2 sections!

This report answers: is this a good idea, what should change, and what I
recommend. I worked independently and did not consult peer swarm reports.

## TL;DR recommendation

**Yes — build it, but change the storage from full-content copies to
embed-based reading files, and change the trigger from automatic-every-field
to opt-in per field.** The underlying need is real: the `[!records]` index is
a link list, `.base` files are tables, and neither gives a full-prose reading
experience grouped by a facet. The strongest case is `sase_blog_zettel`:
reading every `gate` zettel's full claim plus `## Notes` in outline order is
exactly how a blog section gets drafted, and nothing today does that.

Concretely, my recommended v1:

1. New opt-in top-level album key `track_by: [<field>, ...]` listing the
   single-value `Choices` fields that get track files. No key (today's state)
   means no tracks. This bounds git churn and file count.
2. Path stays as proposed: `<album>/tracks/<field>/<value>.md`, where
   `<value>` is the **stored choice key** (`liked`, `gate`, `burger`), never
   the display label. Stable across emoji/label edits.
3. Track files are **fully bob-owned generated files** (like the `[!records]`
   callout, not hand prose): a generated header, one `## [[album/stem|Title]]`
   section per member record in walk/index order, a one-line metadata chip
   row, then a single `![[album/stem]]` embed. **No duplicated record bytes in
   stored Markdown.** "The entire record is rendered" happens at Obsidian
   render time (the embed), not in the stored file. This is what makes the
   "fast and lazily" requirement actually true.
4. Ownership lives in `bob albums sync` (plus `check`/`list` reporting),
   reusing the existing index/walk transaction, lock, and commit shape.
   Record writes stage only affected track files. Track files are never
   `type: [[record]]`, so album membership scans, orphan checks, and every
   existing `.base` (`note.type == link("record")`) keep working unchanged.
5. One glossary strand `album-tracks` (draft in §8).

The rest of this note is the evidence and the reasons. All vault paths below
are live observations from 2026-12-03 (`-b ~/bob`, read-only probes and file
reads, no writes).

## 1. What exists today (observed)

### 1.1 The album system

Seven album notes exist at the vault root (stem = folder = capture route):

| Album | Records | Fixed-value (Choices) fields |
|---|---|---|
| `eat.md` (Restaurants) | 107 | `status` (3), `category` (9) |
| `movies.md` | 13 | `status` (2), `verdict` (4) |
| `tv.md` | 23 | `status` (4), `verdict` (4) |
| `podcasts.md` | 15 | `status` (3), `category` (required + `suggest`, open vocabulary) |
| `adventures.md` | 28 | `status` (6), `category` (9), `slot` (list, 3), `setting` (3) |
| `subscriptions.md` | 28 | `status` (4), `cadence` (4), `pricing` (2) |
| `sase_blog_zettel.md` | 45 | `status` (6), `section` (16, required) |

Album frontmatter already supports `walk_by` (single-value Choices field
driving `[n`/`]n` order) and `index_group_by` (headings of the `[!records]`
index), both validated with fall back to flat title order on ineligible
declarations (`docs/records.md`). `sase_blog_zettel.md` sets both to
`section`, so its index and its walk already follow outline order.

### 1.2 The reading gap

Three surfaces exist, none of them a grouped full-prose read:

- The `[!records]` index on the album note: grouped link rows with up to 3
  facets (`eat.md` shows `[[eat/x|Title]] — 🥢 Asian · cranford`). Links only,
  no body text.
- The `.base` files (`eat.base` has 7 views, `sase_blog_zettel.base` has 2):
  tables/cards grouped by a formula or raw `section` key, with raw stored keys
  (`not_ready`, `the_agent_cli`) and A→Z order in some views. No prose.
- The record notes themselves: full prose, but one file per record.

The prior research round on this exact gap (`research:202611/album_index_group_by_section`,
`research:202611/sase_blog_zettel_section_schema`, and the 2026-12-03
`research:202612/album_reading_editions` dossier work) converges on the same
finding: for `sase_blog_zettel`, coverage-by-section and drafting-by-section
have no surface. Track files would be the Markdown-vault analogue of the
album-dossier PDF recommended in `album_reading_editions__mus.md` (full
record sections grouped like the index, walk/strip chrome removed) — but
live, per-facet-value, and editable at the source.

### 1.3 Governing decisions consulted

Via `sase memory read roster:decisions` plus a batched strand read
(`glossary:album-card`, `album-note`, `record-card`, `record-note`,
`property-card`) before recommending:

- `decisions:cabinets-absorb-catalogs-at-render-time` — property-card
  cabinets render bob-owned catalogs at render time; stored callouts stay
  byte-for-byte bob's. Track files should follow the same split: **stored
  bytes are bob's; rich rendering happens in Obsidian** (embeds resolve at
  render time). Copying full record bodies into stored Markdown violates the
  spirit of this decision.
- `decisions:reference-sources-are-preserved-write-once` — the dossier PDF
  work preserves exact render-input Markdown write-once. Track files are the
  opposite lifecycle (regenerated, not frozen), so they must never live under
  `.bob/ref-sources/` and must carry a "do not edit" header like the
  `[!records]` region.
- `decisions:reference-ids-follow-file-stems` — stable stored keys are
  identity. Track paths must use stored choice keys for the same reason:
  labels and emoji are freely editable; keys are not.
- `decisions:bob-cli-releases-ride-a-daily-train` (gotcha) — no `Cargo.toml`
  version or `CHANGELOG.md` edits; mark CLI/JSON breaks with `!`.
- `decisions:decision-rules-are-read-at-planning-time` — this roster read.

## 2. Is this a good idea? Critique

**Yes, with the two adjustments above (embeds, opt-in).** Clause by clause:

**Intuitive?** Mostly yes. The name is a good pun (an LP's tracks; a
collection's tracks) and the path `<album>/tracks/<field>/<value>.md` reads
exactly like the grouping it shows. `eat/tracks/category/burger.md` needs no
manual. The unintuitive part is scope: "any field with fixed values" would
generate ~21 track files for `adventures` alone (6 statuses + 9 categories +
3 slots + 3 settings) and ~12 for `eat`. That is not a track list, it is a
second vault. Opt-in per field keeps the mental model ("I asked for section
tracks on my zettel album") and the file count (1 field → N value files).

**Reliable?** As literally specified (full-content copies), no. Four concrete
failure modes, each verified against current code or vault bytes:

1. **Stale copies.** Every record body edit would need to rewrite every track
   file containing that record (a record with `status` + `category` + `slot`
   lives in 3 track files). Any missed regeneration — a crash mid-sync, a
   held `bob_sync.lock`, a preimage race — leaves two truths. Embeds have no
   second truth: the track file stores one `![[...]]` line per record and the
   body always renders current.
2. **Block-id collisions.** Record `## Notes` bullets carry vault-wide block
   ids (`^z-240603-1c`, `^z-261116-*`). Copying them into track files
   duplicates every id; `[[eat/x#^z-...]]` links become ambiguous. Embeds
   duplicate nothing.
3. **Membership-scan pollution risk.** `collect_orphan_records`
   (`src/native/records/check.rs`) treats nested canonical `[[record]]`
   notes as `record_outside_album`. Copies that carry (or are given) record
   frontmatter would trip this; even without record frontmatter, any future
   scan that walks `eat/` descendants must know to skip `tracks/`. Embed
   files dodge the current scan entirely by never being `type: [[record]]`
   (verified: the orphan collector only inspects `type == record` notes),
   but the skip still needs a test so a later scan does not regress it.
4. **Git churn.** `eat/tracks/status/liked.md` as copies would hold all 88
   liked restaurants with notes and legacy `## Source` provenance fences —
   on the order of 100 KB in one file, rewritten on every liked-record edit.
   As embeds it is ~88 H2 + 88 embed lines (a few KB) rewritten only on
   membership changes (add/remove/retitle/re-group), never on body edits.

**Beautiful?** Yes, and this is where the proposal earns its keep — provided
beauty is defined as *header + H2 link + metadata chips + full body*, not as
raw concatenated Markdown. The copy-based spec ("level up markdown sections")
produces correct-but-dead text: `### Notes` under each H2, duplicated Source
fences, duplicated walk lines (`‹ Prev · ↑ Up · Next ›` inside every
section). The embed-based file renders the living record (Record Card,
chips, folds) under a clean H2, with the walk rail and card supplied by the
plugin at render time. The one beauty gap embeds cannot close in v1 is the
walk line leaking inside each embed (each record's first body line is its
`‹ ↑ ›` walk row). §6 proposes the v1 stance and the follow-up.

## 3. The four subtasks, one by one

### 3.1 "Any fixed-value field → `<album>/tracks/<field>/<value>.md`"

Keep the path; change "any" to opt-in. Recommendation: new top-level album
key `track_by: [<field>, ...]` (a list, unlike singular `walk_by` /
`index_group_by`, because tracks are useful on several axes at once).

- **Eligible field:** declared `Choices`, `list: false` — the same test as
  `walk_by`/`index_group_by`. Rationale: `list: true` fields (`adventures`
  `slot`) would place one record in several track files per field, which is
  defensible but multiplies churn and confuses "one H2 per record" counting.
  Exclude lists in v1; revisit if `slot` tracks are actually wanted.
- **Open-vocabulary (`suggest: true`) fields excluded in practice:**
  `podcasts.category` and `eat.location` accept free text, so "every value
  gets a file" is unbounded. v1 should refuse (with a `check` finding)
  tracking a non-`Choices` field at all, which covers suggest-text and
  date/link/url/number kinds in one rule.
- **`<value>` is the stored key** (`burger`, `gate`, `liked`), matching how
  `walk_by` groups and how `bob albums update` preserves keys across label
  edits. A label/emoji edit must not rename files; a `choice.remove` on a
  tracked field refuses while `count > 0` (existing rule), so tracked-value
  deletion is already guarded.
- **Needs group:** records with missing/unknown values for a tracked field
  go in `<field>/needs_<field>.md` under a `⚠️ Needs <Label>` H2 group
  heading, reusing the `needs_group_label` convention from grouping. Do not
  silently drop them — the needs track is the review queue.

File-count reality check with opt-in: `eat` with `track_by: [status]` → 3
files + 1 needs file; `sase_blog_zettel` with `track_by: [section]` → 16
files; `adventures` with `track_by: [status]` → 6 files. Automatic-everything
would be 60+ files across the vault on day one. Opt-in is the difference
between a feature and a migration.

### 3.2 "Track files render fast and lazily!"

This is the requirement the copy-based reading contradicts. Two distinct
performance axes:

- **Bob-side (fast):** track regeneration must be incremental and
  membership-gated like walk lines are today (one create rewrites ≤3 record
  files; one retitle reorders ≤5). A record body edit that changes no tracked
  value must rewrite **zero** track files under the embed design (the embed
  line is unchanged). A create/delete/retitle/re-group rewrites only the
  affected value file(s). `bob albums sync` stays quiet in the steady state:
  a second sync is byte-identical. Copies can never be this quiet — every
  `## Notes` bullet edit rewrites every track file holding that record.
- **Obsidian-side (lazily):** a file of 88 full-record copies (~100 KB,
  hundreds of H2/H3s, dozens of provenance fences) parses and renders as one
  synchronous unit. This vault is already performance-sensitive (the live
  `^optimize-slow-obsidian` task; `.obsidian/` watches ~10k files). A file of
  88 embeds renders the chrome synchronously and resolves each embed as the
  renderer reaches it — Obsidian's native lazy path, the same reason the
  `[!records]` link list opens instantly today. No new plugin virtualization
  is needed for v1.

So: keep the sentence, change the mechanism. "Fast" = incremental bob-owned
regeneration, only on membership change. "Lazily" = stored embeds resolved by
Obsidian at render/scroll time.

### 3.3 'Add a new "album tracks" glossary strand!'

Yes — draft in §8. One strand, `album-tracks`, with `track note` / `track
file` / `album track` aliases, defining both the generated file and the
grouping it shows. It should cross-link `album-note`, `record-note`, and the
`walk_by` / `index_group_by` vocabulary (grouping field vs. heading field vs.
track fields).

### 3.4 "One H2 per record; entire record rendered, sections leveled up"

Keep "one H2 per record"; reinterpret "rendered … leveled up" as render-time
behavior, not stored bytes. Recommended stored shape per record (3 lines):

```markdown
## [[sase_blog_zettel/a_gate_never_blocks_an_agent|A Gate Never Blocks an Agent]]

🌱 Seed · 🎯 Creating a gate ends the agent's turn; …

![[sase_blog_zettel/a_gate_never_blocks_an_agent]]
```

- The H2 is a real link (navigates to the source record), not plain text.
  Plain-text H2s strand the reader; linked H2s make each track file a hub.
- The metadata line is the track-appropriate facet row: status chip + claim
  for zettels; status + category + location + visited chips for `eat`. Keep
  it to the album's `index_facets` order so tracks and index agree.
- The embed renders the entire record — including its `## Notes` and any
  `###` subsections — under the H2 with **no stored heading rewriting**.
  Stored "leveling up" (`## Notes` → `### Notes` in bytes) is lossy
  (breaks `[[record#Notes]]` section links, breaks `bob ref code` page
  anchors derived at render time per
  `decisions:code-copy-reads-render-time-catalog`) and doubles the
  staleness surface. If leveled rendering is wanted visually, it belongs in
  a plugin render hook (demote transcluded headings one level inside track
  contexts), not in stored bytes. v1 ships without it; the file reads
  correctly regardless.

What is deliberately **not** in the embed: nothing is stripped in v1, which
means each embed shows its source record's walk line (`‹ Prev · ↑ Up ·
Next ›`) and, for `eat`, any legacy `## Source` provenance fence. Both are
noted as known v1 warts with a defined follow-up (§6): a track-context render
rule that dims/hides the walk rail and folds `## Source` inside embeds. The
PDF-dossier recommendation (`album_reading_editions__mus.md`) strips both at
build time because a frozen PDF has no live renderer to do it; a live
Markdown track file does, so stored stripping would be the wrong layer.

## 4. Alternatives considered

| Alternative | Verdict |
|---|---|
| **A. Copies as specified** (full bytes duplicated, headings leveled in storage) | ✗ Reliable-beautiful-fast trilemma fails: stale copies, block-id collisions, Source/walk duplication, churn on every body edit. |
| **B. Embed-based track files (recommended)** | ✓ Fresh by construction, minimal churn, lazy Obsidian rendering, no id collisions. Walk-line/Source warts handled at render layer later. |
| **C. No files: virtual plugin view** (Records cabinet gains a "group by any field, expand all" mode) | ~ Best long-term UX (no git objects at all), but needs bob-plugins work, no mobile/Source-mode story, and nothing linkable (`[[eat/tracks/status/liked]]` would not exist). Revisit after file-based v1 proves the reading pattern. |
| **D. Dataview/Bases only** (new `.base` views with expanded prose) | ✗ Bases tables/cards do not render full `## Notes` prose with headings; Dataview `LIST`/`TABLE` has the same ceiling. The drafting use case needs real Markdown. |
| **E. One file per field** (`tracks/section.md` with H2-per-value groups) | ~ Fewer files, but a 16-section zettel track file reintroduces the giant-file problem; per-value files stay small, linkable, and lazily opened. Keep per-value. |
| **F. Tracks outside the album folder** (`tracks/<album>/<field>/<value>.md`) | ~ Avoids all descendant-scan questions, but breaks the mental model (tracks belong to the album) and every `file.inFolder("<album>")` Base that wants to *exclude* tracks must still list the outside path. Inside-folder + non-record frontmatter is strictly cheaper (see §5). |

## 5. Reliability design (the details that decide it)

- **Frontmatter:** track files carry `parent: "[[<album>]]"` (graph/backlink
  home) plus machine keys (`track_field`, `track_value`, and a
  `generated: bob albums sync` marker), and **no `type` key at all** — never
  `[[record]]`. Consequences, all verified against current code: the orphan
  collector (`check.rs:596`, only inspects `type == record`) ignores them;
  `is_immediate_album_member` (only immediate children are members) ignores
  them as nested paths regardless; every existing `.base`
  (`file.inFolder + note.type == link("record")`) keeps returning identical
  rows. Add one regression test pinning each of these.
- **Walk lines:** track files get **no** walk line (they are not records).
  Record walk lines are unchanged; when a tracked field *is* the `walk_by`
  field, track order equals walk order within the file, which is a feature
  (the track reads in `]n` order).
- **Ordering:** members sort by the album's existing title order
  (`title_order`: lowercase title, then path), or by walk-group order when
  the tracked field is the `walk_by` field. The `index_group_by`/`index_by`
  subgroup machinery does not apply inside a track file (the file *is* one
  group).
- **Empty values:** a choice with zero members produces **no file** (mirrors
  "empty groups are omitted" in the index). Deleting the last member of a
  value deletes its track file in the same sync transaction. The needs file
  appears only when at least one record needs it.
- **Schema edits:** `choice.add` on a tracked field creates the file on next
  sync (empty → no file until a member arrives, so effectively nothing);
  `choice.move` reorders nothing inside files but may reorder nothing else
  either (each file is one value); `choice.remove` is already refused at
  `count > 0`; renaming a stored key is already refused (kind/key renames are
  prohibited intent). Label/emoji edits change the H2-group heading text and
  the file's title line only — paths stay put.
- **Field removal:** removing a tracked field (allowed only at `filled == 0`)
  deletes its whole `tracks/<field>/` directory in the same transaction.
  Removing `track_by` itself (YAML edit) deletes all track files. Both need
  the albums-update guard treatment: refuse when the scan cannot prove
  completeness.
- **Capture / records writes:** `bob capture` (`@eat/` routes) and
  `bob records new|update` stage track-file changes for created/renamed/
  re-grouped records exactly like they already stage neighbour walk lines —
  same guarded transaction, same `walk_files[]`-style `track_files[]` report
  with before/after Markdown. Body-only updates stage zero track files.
- **Git:** one scoped commit per sync (`albums: sync-tracks (N notes)` or
  folded into the existing `albums: sync` commit), vault pre-sync and
  post-sync identical to index/catalog handling. Track files are vault-synced
  like any note; they are not `.gitignore`d and not Obsidian-Sync-excluded
  (Sync is not the live channel per `docs/obsidian-sync-exclusions.md`).

## 6. Beauty design (what "beautiful" means here)

A beautiful track file, v1:

```markdown
---
parent: "[[sase_blog_zettel]]"
track_field: section
track_value: gate
---

# 🚦 Gate — SASE Blog Zettel tracks

> [!tracks] 3 zettels · `section: gate` · generated by `bob albums sync`, do not edit.
> Source album: [[sase_blog_zettel]] · All sections: [[sase_blog_zettel/tracks/section/intro|Intro]] · …

## [[sase_blog_zettel/a_gate_never_blocks_an_agent|A Gate Never Blocks an Agent]]

🌱 Seed · Creating a gate ends the agent's turn; …

![[sase_blog_zettel/a_gate_never_blocks_an_agent]]

## [[sase_blog_zettel/plan_mode_is_a_gate|Plan Mode is a Gate]]

🌱 Seed · Plan mode is a gate that …

![[sase_blog_zettel/plan_mode_is_a_gate]]
```

- Title: the choice **label** (`🚦 Gate`), not the key, plus the album name.
  Labels are the human vocabulary; keys are the file vocabulary.
- The `> [!tracks]` header names the count, the field/value, the owner
  command, and links back to the album plus sibling tracks. Generated-file
  headers are how `[!records]` teaches ("No restaurants yet"); tracks should
  teach the same way.
- Record H2s use `## [[link|Title]]` so the file works as navigation, hover
  previews resolve, and the graph shows real edges.
- The metadata line mirrors `index_facets` so the track file and the index
  row say the same thing.

Known v1 warts (accepted, with owners):

1. Walk lines inside embeds. Accept: when track field == walk field the links
   are in-order neighbours. Follow-up: plugin hides the walk rail inside
   `tracks/` embeds (same family as `cabinets-absorb-catalogs-at-render-time`).
2. Legacy `## Source` fences inside `eat` embeds. Accept: they are truthful
   provenance. Follow-up: fold `## Source` by default inside track embeds.
3. No heading demotion in storage. Accept: `## Notes` inside an embed under an
   H2 reads correctly (embeds are transclusion, not outline surgery).

Mobile and Source mode fall back to raw embeds (one line per record) — the
same fail-open posture as every card/cabinet surface.

## 7. Requirement adjustments (called out)

| # | As written | Adjustment | Why |
|---|---|---|---|
| A1 | "Any … fixed-values field → track file" | **Opt-in `track_by: [fields]`**; empty/absent = no tracks | Automatic-everything is 60+ files on day one (`adventures` alone → 21). Opt-in bounds churn and lets each album pick its reading axes. |
| A2 | "`<value>`" | **Stored choice key**, never label | Labels/emoji edit freely; keys are identity (`decisions:reference-ids-follow-file-stems` analog). |
| A3 | "`list` fields with fixed values" (e.g. `slot`) | **Excluded in v1** (`list: false` required, same test as `walk_by`) | One record in N files per field breaks "one H2 per record" counting and multiplies churn. Revisit with evidence. |
| A4 | "Entire record … rendered … leveled up" in stored bytes | **Stored embeds; rendering at Obsidian time** | Stored copies duplicate bytes/ids, rot, and churn; leveling in storage breaks section links and `ref code` anchors. Render-layer demotion later if wanted. |
| A5 | (implicit) track files are just Markdown | **Fully bob-owned generated files** with header, no `type: [[record]]`, no walk line | Keeps membership scans, orphan checks, Bases, and counts byte-identical; hand edits would be clobbered anyway — say so in the file. |
| A6 | "Render fast and lazily" as file property | **Fast = incremental regeneration; lazily = Obsidian embed resolution** | Copies are neither; embeds are both. Pin with a steady-state test (body edit → zero track rewrites) and a cold-open check. |

## 8. Glossary strand draft (`album-tracks`)

Proposed strand file `sase/memory/glossary/album-tracks.md` (aliases:
`track note`, `track file`, `album track`):

> **Album Tracks** — generated per-value reading files for an album's
> tracked choice fields. Enabled by the album note's `track_by: [...]`
> (single-value `Choices` fields only); each value gets
> `<album>/tracks/<field>/<value>.md` (stored choice key in the path),
> holding one linked `## [[album/stem|Title]]` section per member record in
> title/walk order plus a one-line facet row and a `![[album/stem]]` embed —
> the record's full body rendered at Obsidian time, never duplicated in
> storage. Fully owned by `bob albums sync` (like the `[!records]` index and
> owner `## Albums` catalogs); never hand-edited, never `type: [[record]]`,
> never walk-carrying. Missing/unknown values collect under
> `needs_<field>.md`. Not a `.base` view (tables, not prose), not the
> `[!records]` index (links, not bodies), not a reference reading edition
> (frozen PDF, not live Markdown). See `docs/records.md`.

## 9. Recommended implementation (phased)

1. **Phase 0 — schema key + validation.** Parse `track_by` beside
   `walk_by`/`index_group_by` in `src/native/albums/mod.rs` (same warn-and-fall-back
   shape); `bob albums list|check -f json` reports effective `track_by`;
   `check` warns `album_track_by_invalid` / `album_track_field_unknown` /
   `album_track_by_not_choices` and `album_track_needs_sync`-style staleness.
   Unit tests mirroring the `index_group_by` suite.
2. **Phase 1 — generation core.** `group_records`-style bucketing per tracked
   field; render function emitting header + H2-link + facet + embed; ordering
   per §5. `bob albums sync` (and `-d` dry run) plans track files alongside
   indexes/walk lines in one snapshot; `changes[]` gains `kind: "track"`;
   human sync output adds one line per album (`eat — 3 tracks`). Steady-state
   no-op test: body-only record edit → zero track diffs.
3. **Phase 2 — writer integration.** `bob albums update` refuses removing /
   renaming a tracked field's key (extend the existing `index_by` guard);
   capture + `records new|update` stage affected track files in-transaction
   with `track_files[]` before/after; `records tidy` ignores `tracks/`.
   Regression tests: orphan scan ignores `tracks/`; Bases fixture with
   `note.type == link("record")` unchanged; nested non-record files never
   counted as members.
4. **Phase 3 — docs + glossary.** `docs/records.md` (track key, path rule,
   embed shape, ownership, needs files, list-field refusal), the
   `album-tracks` strand, and one worked example (`sase_blog_zettel` with
   `track_by: [section]`, 3–4 files shown). No `Cargo.toml`/`CHANGELOG.md`
   edits (daily train).
5. **Phase 4 (follow-up, not v1) — render polish in bob-plugins.**
   Track-context CSS: dim the walk rail inside `tracks/` embeds, fold
   `## Source`, optionally demote transcluded headings. Fail-open: without
   the plugin the files read correctly as plain embeds.

Sizing: phases 0–2 are a few beads of bob-cli work reusing the
`index_group_by`/`walk_by` code paths; phase 4 is optional plugin polish. Do
**not** bundle the virtual-view idea (alternative C) into v1.

## 10. Open questions for Bryan

1. First tracked field per album: `sase_blog_zettel → [section]` is clearly
   yes. Is `eat → [status]`, `[category]`, or both? I would start with one
   (`status`: 3 files) and add `category` only after living with it.
2. Should the needs file be per-field (`needs_section.md`) or one per album?
   I recommend per-field (it is the review queue for that axis), but a single
   `needs.md` is fewer files.
3. `podcasts.category` is `suggest: true` (open vocabulary). If you want
   category tracks there, the field must first become closed `Choices` — is
   that vocabulary actually closable, or should podcasts track `status` only?

## 11. How this was verified

- Read `~/bob/bob.md#^album-tracks` (4 subtasks quoted verbatim above);
  `~/bob/eat.md`, `~/bob/sase_blog_zettel.md`, `~/bob/adventures.md`,
  `~/bob/movies.md`, `~/bob/tv.md`, `~/bob/podcasts.md`,
  `~/bob/subscriptions.md` frontmatter (`record.fields`, `walk_by`,
  `index_group_by`); `~/bob/eat/blaze_burgers.md` (walk line, `## Notes`,
  `## Source`, block ids); `~/bob/sase_blog_zettel.base` and `~/bob/eat.base`
  (filters, raw-key/A→Z grouping limits); `docs/records.md` (album contract,
  walk/index/tidy/capture semantics); `src/native/records/check.rs`
  (`collect_orphan_records`, `is_immediate_album_member`); prior research
  `research:202611/album_index_group_by_section`,
  `research:202611/sase_blog_zettel_section_schema`, and
  `research:202612/album_reading_editions/album_reading_editions__mus.md`
  (dossier expansion precedent, strip-walk-and-Source rationale).
- No vault writes were made from this session; all `bob` references are to
  documented behavior and read source, not to new probe runs.
- Deliberately **not** consulted: peer `album_tracks__{cdx,cld,grk,gem}.md`
  reports (did not list for, open, or read them; verified only that no
  `album_tracks*` file existed before choosing this filename).
