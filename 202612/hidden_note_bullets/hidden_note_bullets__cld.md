# Hiding `#hide` note bullets in tracks and reference PDFs

> **Research query:** Hide any note bullet tagged `#hide` when Bob renders note bullets
> into album tracks and reference notes/PDFs. Tracks, ref notes, and ref PDFs should
> say how many notes were hidden. `bob ref create` gets `-H|--show-hidden` to restore
> today's behavior. Lead the design so it is intuitive, reliable, and beautiful;
> critique the plan, adjust requirements where justified (called out), and end with a
> recommended solution.
>
> **Researcher:** cld · **Date:** 2026-12-08 · **Repo state:** bob-cli `cfc1218d`
> (v0.8.0), live vault at `~/bob`, bob-plugins linked checkout (read-only).

## Bottom line

**Build it, but smaller and sharper than asked, with four requirement changes.**

1. **The short flag can't be `-H`.** In `bob ref create`, `-H` already means
   `--html <FILE>`, and the CLI rules forbid hard renames. Use **`-u, --show-hidden`**:
   `fd` and `rg` use `-u` (`--unrestricted`) to lift their hidden-file filtering.
2. **One rule, one seam.** A note bullet whose own text carries the whole tag `#hide`
   is left out of Bob's **projections** of its note, along with everything nested under
   it. The source note never changes, and checkboxes and `#task` lines never hide. A
   single pass runs on each record body before `record_chrome`. Both stored track
   pages and `bob ref create` album/track/record PDF editions already share that path.
3. **The count goes where the reader already looks, without adding lines.** Each record
   whose notes were hidden gets one extra segment on its existing muted meta line, e.g.
   `↗ Zettel · 🌱 Seed · Added 2026-12-03 · 1 hidden note`. The PDF masthead and
   dry-run gain `N hidden notes (-u shows)`. The reference note gets a
   `hidden_notes: N` property. **The `[!track]` callout and track frontmatter stay
   unchanged**: editing either breaks Track Card header ownership or the props
   contract (verified below).
4. **Track pages have no show-hidden mode.** They are stored projections with one writer
   and deterministic bytes. To see hidden notes, follow the `↗` link to the record or
   print with `-u`.

**Is it worth doing?** Bryan's own work log on the task asks *"Is this really
necessary?"* The measurements say yes. `#hide`-tagged Rec scaffolding is **40% of the
words on `tracks/status/seed.md` (7,387 → 4,403)** and **38% of the main `what`
section track (5,144 → 3,201)**. It is 36% of all track words in the album and 73 of
the 74 records. Tracks are the essay read-through surface, and the album's summary
says *"in my own voice"*. Hiding also beats deleting: no bob writer can delete an
existing note bullet, so cleanup would be 73 hand edits. Hiding also keeps each
record's rationale trail.

## What exists today (verified)

| Fact | Evidence |
| --- | --- |
| 73 of 74 `sase_blog_zettel` records carry exactly one `#hide` Rec bullet (`- *2026-12-07 12:57* — 🤖 **Rec: …** · … #hide` + 2–4 nested children). They were tagged at write time in anticipation of this feature. | `grep` over `~/bob/sase_blog_zettel/*.md`; `research:202612/sase_blog_zettel_rec_note_pass/sase_blog_zettel_rec_note_pass.md` (Requirement adjustment 7) |
| Hiding them would remove 36% of all track words (21,460 → 13,774 including chapter duplication). It would also **empty the `## Notes` section of 45 records**, leaving 33 human first-level notes. | measurement script over the stored track pages and records (Appendix A) |
| Bryan's task: `bob.md#^hide-record-notes` *"Add support for a new tag that hides a note bullet from tracks"*, P1, scheduled 2026-12-12; work log 11:08 today: *"Is this really necessary?"* | `~/bob/bob.md:81` |
| Stored tracks and PDF editions share one chrome stripper. `projected_member_body` (track) and the album-edition member loop both call `albums::projection::record_chrome`, which strips the walk line and legacy `## Source` and counts what it removed. | `src/native/albums/track_render.rs:865`, `src/native/highlights_ref/note_snapshot/album.rs:749`, `src/native/albums/projection.rs:557` |
| Track rendering already strips **empty** `## Notes` sections first (`strip_empty_notes_sections`). The PDF edition path does not. | `track_render.rs:867`; grep shows no other caller outside `records/tidy.rs` |
| PDF edition density (`Full`/`Row`/`Bare`) is decided from `body_text`, so hiding has to happen before density is computed. | `note_snapshot/album.rs:774`, `album_projection.rs:1364` |
| The edition masthead already has an "omitted" slot: `N legacy Source sections (-C restores) · N hidden keys · N walk lines removed`. It is shown for **Album** editions only. Area/project snapshots print `Omitted: N closed · N self-snapshot`. | `album_projection.rs:635-655`, `transclusion.rs:1395`, `create.rs:3674` |
| A reference note's **body never renders the source's note bullets**: it holds frontmatter, an H1, the reading-task embed, and `## Highlights`. Provenance such as `return_links: true` rides the PDF marker and projects into note frontmatter. | `~/bob/ref/notes/sase_blog_zettel_261208.md`; `create.rs:6031`, `stamp.rs:72` (`MARKER_EXTRA_ORDER`) |
| **`-H` is taken**: `bob ref create -H, --html <FILE>` replays a saved page. Free short letters include `-u`, `-U`, `-W`, `-I`. | `bob ref create --help` (v0.8.0) |
| CLI rules: every public long option needs a short alias, and never hard-rename. | `sase/memory/cli_rules.md` |
| `#hide` already has a meaning on **tasks**: hidden from review, lanes, and dashboards. `bob projects sync` writes and removes it on `^prj` automatically (765 occurrences in the vault, almost all on task lines). The snapshot-PDF design explicitly says *"`#hide` never hides a task"*. | `docs/freshness.md:597`, `docs/task-tag-marks.md:554-600`, `src/native/projects/sync.rs`; vault `.bob/ref-sources/chat/area_project_note_reading_pdfs--*/source.md:286` |
| Bob has **at least six `#hide` matchers** with different rules: exact whitespace token (`capture_dependency_tasks.rs:516`, `gmail/sync/hold.rs:651`), Tasks-plugin tag boundaries (`projects/tags.rs:tag_span`), and case-insensitive substring (`freshness/scan.rs:397`, `fresh_policy.rs:121`). | grep |
| The plugin's `#hide` pill marks task lines only. HD5 says `- #hide bullet` gets no mark. | `docs/task-tag-marks.md:778` |
| `bob capture` **refuses** `#hide` on a record note bullet (*"`#hide` is a task marker, and record notes take none…"*). `bob records update -n` passes it through. | `src/native/capture_language/record.rs:1411`; prior rec-note-pass research |
| **Track Card constraints.** The header recognizer fails open on *"an extra or missing quote line … an edited tally, membership, or provenance sentence"*. All track frontmatter keys are a locked, bob-owned set. The record meta line is found by position (heading + 2, column 0, first link aliased `↗`), and the featured-value quote must sit *immediately* below it. | `docs/reference/plugins/track-card.md:108-190`; bob-plugins `249zf0-track-card-header-region.js:110-130`, `249ze1-track-card-numbering.js:33-55` |

## Critique of the plan

### Verdict: a good idea, as a projection rule rather than a display trick

The core insight is right. A record holds two kinds of notes: **authored content**
that belongs in the essay read-through, and **scaffolding** (agent recommendations,
process notes, TODO-ish asides) that belongs on the record but not in its
projections. A per-bullet tag is the lightest switch that:

- lives with the bullet (moves, splits, and copies carry it);
- needs no schema, album config, or section convention;
- is reversible by deleting six characters;
- is visible in source, so nobody wonders why a note vanished.

The prior research already chose `#hide` and wrote it on 73 notes, so the switch exists.

### Risks, and how the design neutralizes each

| Risk | Why it is real | Mitigation in this design |
| --- | --- | --- |
| **Tag overloading.** `#hide` on a task means "out of review and lanes", is often Bob-written, and must never hide a task from a PDF. | Hiding a `^prj` line (Bob writes `#hide` on it) would erase a project's own goal from its snapshot. | One family meaning with a strict scope: *"`#hide` keeps a line in its note but out of Bob's derived views: review and lanes for a task, tracks and PDFs for a note."* Checkboxes and `#task` lines **never** hide. Bob never writes `#hide` on a note. |
| **Silent loss.** Content disappears and nobody notices, which is the classic failure of hide features. | Mid-sentence false positives could vanish unnoticed. | A count at two levels: per record and per page/edition. The reveal is one step away (`↗` in Obsidian, `-u` on paper), and the source is untouched. |
| **Ugly residue.** 45 records would show an empty `### Notes` heading. | Measured. | Drop a `## Notes` section that hiding emptied, on both surfaces. |
| **Breaking the Track Card.** | The callout recognizer fails open on any extra or edited quote line, and the featured quote must follow the meta line directly. | The count rides the existing meta line as one more `·` segment. No new lines, no callout edit, no new frontmatter key. |
| **Scope creep / matcher sprawl.** | Six `#hide` matchers already disagree. | Reuse the Tasks-boundary matcher `projects::tags::tag_span` (promote to `pub(crate)`) plus code-span exclusion, and write it down once with shared vectors. |
| **Churn.** | Every track containing a hidden note re-renders once (16 of 21 tracks in this album). | One-time, expected for a stored projection. The second sync is a no-op. |

### Alternatives considered

| Alternative | Verdict | Why |
| --- | --- | --- |
| **Delete the Rec notes after the triage sweep** | Rejected as the general answer, though acceptable for this album alone | No bob writer deletes an existing bullet, so cleanup means 73 hand edits and loses the rationale trail. The agent-recommendation pattern will recur. |
| **Move scaffolding under a `## Triage` section + album `hidden_sections:`** | Rejected | Requires moving 73 notes. Dated-note stamping and `bob records update -n` target `## Notes`. It becomes per-album config instead of an authoring gesture. |
| **Obsidian comments `%% … %%`** | Rejected | They also hide the notes on the record itself, where Bryan reads them (screenshot). Tracks copy `%%` bytes while PDFs strip them, so behavior is inconsistent. |
| **`> [!hide]` callout wrapper** | Rejected | Heavy syntax, breaks dated-note grammar, and callouts are already a styled surface in PDFs. |
| **Status-driven hiding (hide Rec notes once the record leaves `seed`)** | Rejected | Magic. The note's visibility would depend on an unrelated field. |
| **Render-time hiding in the Track Card only** | Rejected | Violates `decisions:album-tracks-are-stored-projections`: the stored page must be the clean document in Source mode, GitHub, mobile, and `-M`. |
| **Per-bullet `#hide` tag** (this plan) | **Chosen** | Lightest, local, reversible, already written on the data. |

## Requirement adjustments (explicit)

- **A1 — Flag spelling: `-u, --show-hidden`, not `-H`.** `-H` is `--html`. Re-lettering
  `--html` would be a `!` contract break for a cosmetic gain. `-u` borrows `fd`/`rg`'s
  "unrestricted" mnemonic. It belongs in the help's **Vault notes:** section beside
  `-C`, `-M`, and `-S`.
- **A2 — `-u` conflicts with `-M/--plain`** (exit 2), the same way `-C` does. `-M`
  already prints a note as written. For a track it prints the *stored* page, which no
  longer contains hidden notes, so `-M -u` would promise something it cannot deliver.
- **A3 — Tracks always hide.** There is no flag on `bob albums sync`, and no album
  `hide_notes: false` switch until a real need appears. One writer, deterministic
  bytes.
- **A4 — "Ref notes indicate the count" means a property, not body text.** The
  reference note's body never renders the source's note bullets, so the honest home
  is a `hidden_notes: N` property. It rides the PDF marker the way `return_links`
  does, so it survives scans and `-f overwrite`, and the Ref Card can paint it.
- **A5 — Precise matching instead of "contains".** Match the whole tag `#hide` with
  Obsidian/Tasks boundaries, case-sensitive like every Bob `#hide` writer. Ignore it
  inside code spans, links, and `\#hide` escapes. It may appear anywhere in the
  bullet's own text (not its children's), the same rule tasks use. `#hidden`,
  `#hide/x`, and `#Hide` do not count.
- **A6 — Hiding takes the whole subtree** (nested bullets, continuation lines, fences
  inside the item) and counts **one note per hidden root**, so "1 hidden note" means
  the Rec bullet, not 1 + 3 children.
- **A7 — Checkboxes and tasks never hide**, even under a hidden parent. In v2 (task-
  bearing notes), a hidden note whose subtree contains a `#task` stays visible and warns
  `hidden_note_holds_task`.
- **A8 — An emptied `## Notes` section disappears** from both surfaces.
- **A9 — Scope by phase.** v1 covers record bodies everywhere Bob projects them: stored
  tracks plus album, track, and record PDF editions. That is all 73 live uses. Plain,
  notebook, area, and project snapshots get the same rule in v2 (classifier-aware for
  task blocks). Until then, the docs scope the rule to records explicitly.
- **A10 — With `-u`, render exactly today's bytes** (the tag stays visible as the
  marker), as asked. I considered muting shown-hidden notes, the way Finder dims hidden
  files and Bob's pickers mute `#hide` rows, and rejected it: whoever passes `-u` wants
  to *read* those notes.

## Design

### The rule, in one sentence

> A **hidden note** is a note bullet whose own text carries the tag `#hide`. Bob keeps
> it in its note but leaves it, and everything nested under it, out of every projection
> of that note (album tracks, and `bob ref create` PDFs unless `-u`), and says how
> many it left out.

### Matching vectors (ship as `tests/fixtures/hidden_notes/vectors.json`)

| # | Source line (first line of the item) | Hidden? | Note |
| --- | --- | --- | --- |
| H1 | `- *2026-12-07 12:57* — 🤖 **Rec: ⚓ Anchor** · … [[…\|triage p.9]] #hide` | yes | The live shape; children go with it |
| H2 | `- #hide private aside` | yes | Leading position |
| H3 | `- aside #hide ^abc123` / `- aside #hide [created:: 2026-12-08]` | yes | Trailing block ID or field is fine |
| H4 | `- aside #hide.` / `- (see #hide)` | yes | Tasks-plugin boundaries |
| H5 | `- aside #hidden` / `#hideaway` / `#hide/x` / `#Hide` | no | Whole, exact tag only |
| H6 | ``- aside `#hide` `` / `- aside \#hide` / `- [[x#hide]]` | no | Code, escape, link fragment |
| H7 | `  - **Alt:** … #hide` (nested child) | yes | Hides that child's subtree; parent stays |
| H8 | child of a hidden bullet, also tagged | (hidden) | Counted once, as part of its root |
| H9 | `- [ ] buy milk #hide` / `- [ ] #task Ship #hide ^prj` | no | Checkboxes and tasks never hide |
| H10 | `1. step #hide` | yes | Ordered items are note bullets too |
| H11 | `Paragraph text #hide` / `## Heading #hide` | no | v1 hides list items only |
| H12 | `#hide` inside a fenced block under a visible bullet | no | Fences are opaque |
| H13 | every bullet under `## Notes` hidden | yes | The heading is dropped too (A8) |

### Indicators: one phrase, two levels, no new chrome

The design principle: **silent where hidden, a whisper where it matters.** The count
uses the same words on every surface (`1 hidden note`, `3 hidden notes`). It always
sits on a line that already exists and is already muted, beside the door that reveals
what was hidden.

**Stored track page.** This uses the real `research_swarms` and `types_of_tokens`
records from the screenshot. Before:

```markdown
## 2. Research Swarms

[[sase_blog_zettel/research_swarms|↗ Zettel]] · 🌱 Seed · Added 2026-12-03

> [!quote] Claim
> My progression using agents looks something like this: …

### Notes

- *2026-12-03 00:00* — Maps to the following SWE journey: …
- *2026-12-07 12:57* — 🤖 **Rec: ⚓ Anchor** · ★ 5A · [[lib/chat/…#page=9|triage p.9]] #hide
  - **Why:** Personal swarm ladder with critique loop; strongest workflow evidence.
  - **Where:** How I use lead beat, after taxonomy diagram. …
  - **Fix:** Claim about swarms, not the ladder; merge to one personal ladder.

## 3. Types of Tokens

[[sase_blog_zettel/types_of_tokens|↗ Zettel]] · 🌱 Seed · Added 2026-12-04

> [!quote] Claim
> There are several "types of tokens" that you use while coding: …

### Notes

- *2026-12-07 12:57* — 🤖 **Rec: 📎 Fold → [[sase_blog_zettel/research_swarms|Research Swarms]]** · … #hide
  - **Why:** Token-type costs only if differentiated.
  - …
```

After:

```markdown
## 2. Research Swarms

[[sase_blog_zettel/research_swarms|↗ Zettel]] · 🌱 Seed · Added 2026-12-03 · 1 hidden note

> [!quote] Claim
> My progression using agents looks something like this: …

### Notes

- *2026-12-03 00:00* — Maps to the following SWE journey: …

## 3. Types of Tokens

[[sase_blog_zettel/types_of_tokens|↗ Zettel]] · 🌱 Seed · Added 2026-12-04 · 1 hidden note

> [!quote] Claim
> There are several "types of tokens" that you use while coding: …
```

Why this exact spot:

- The meta paragraph is already styled small and muted by the Track Card, so the
  segment inherits quiet styling for free.
- The `↗ Zettel` link at the start of the same line opens the record, where the hidden
  notes live.
- The plugin finds the meta line by position and its first `↗` link, so a trailing
  text segment is invisible to that logic.
- A new line here would detach the featured `[!quote]` from the meta line and lose its
  album-hue bar.

The segment is plain text, not a link. A second wikilink to the same record would
duplicate the record's backlink entry. The trailer digest is link-blind anyway.

**Page total for the Track Card (optional, v1b).** Add `hidden_notes` to
`bob albums list|check` → `tracks.items[]`. Count it inclusively over the subtree like
`count`, behind a new capability `album_track_hidden_notes_v1`. The Track Card can
then join a quiet `73 hidden` chip to the dek when the report item is `current`,
under its existing "report numbers join only when current" rule. **Do not** put the
total in the `[!track]` callout (the header recognizer fails open) or in track
frontmatter (a tenth locked key and a props-contract change for a convenience).

**PDF editions (album, track, record).**

- *Card meta strip:* the same `· 1 hidden note` segment, muted, on each affected card.
  Density is computed *after* hiding. A card whose only body was hidden notes falls to
  `Row`, which is the truth about what is printed.
- *Masthead:* the existing omitted slot, extended from Album to Track and Record
  editions: `73 hidden notes (-u shows) · 74 walk lines removed`. Hidden notes come
  first because they are the omission a reader cares about. The `(-u shows)` hint
  copies the existing `(-C restores)` precedent.
- *With `-u`:* today's bytes, and the masthead says `73 hidden notes shown`, so the
  edition stays self-describing.
- *Dry run:* `omitted: 73 hidden notes (-u shows) · …` for all three edition kinds, or
  `hidden: 73 notes shown` under `-u`.
- *Narration (`-L`)* reads `projected.md`, so hidden notes are not narrated unless `-u`.
  The saved source Markdown (`source_markdown`) and the code catalog follow the same
  projected text automatically.

**Reference note.** A marker extra `hidden_notes: 73` (a number, written only when
N > 0 and hiding applied) goes after `return_links` in `MARKER_EXTRA_ORDER`. It is
registered as a standard field, so the scan projects it into the note's frontmatter
like `return_links: true`. The Ref Card can paint a foot chip `73 hidden notes` (bob-plugins
follow-up). With `-u` nothing is written, because the PDF is complete.

### Pipeline

```mermaid
---
title: "Where does #hide act, and where is the count shown?"
accTitle: "Hidden note pipeline"
accDescr: "Each record body passes once through a shared hide pass before chrome stripping; the stored track page and the PDF edition both consume the filtered body and the hidden-note count."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 14
    wrappingWidth: 260
---
flowchart TD
  SRC["`**Record note**<br/>source keeps every bullet`"]
  HIDE["`**Hidden-note pass**<br/>drop tagged bullets, count them`"]
  EMPTY["`**Emptied Notes heading**<br/>dropped too`"]
  CHROME["`**record_chrome**<br/>walk line, legacy Source`"]
  Q{{"`**Which surface?**`"}}
  TRACK["`**Track page**<br/>always hides`"]
  PDF["`**PDF edition**<br/>hides unless -u`"]
  TMETA["`**Meta line**<br/>· 1 hidden note`"]
  TREP["`**albums report**<br/>per-track total`"]
  PMETA["`**Card meta + masthead**<br/>N hidden notes (-u shows)`"]
  PREF["`**Ref note property**<br/>hidden_notes: N`"]
  SRC ==> HIDE
  HIDE --> EMPTY
  EMPTY --> CHROME
  CHROME --> Q
  Q -->|"bob albums sync"| TRACK
  Q -->|"bob ref create"| PDF
  TRACK --> TMETA
  TRACK -.->|"optional"| TREP
  PDF --> PMETA
  PDF --> PREF
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class HIDE,EMPTY focus
  class Q decision
  class TMETA,PMETA,PREF,TREP outcome
  class TREP proposed
```

*One pass on each record body feeds both surfaces. Tracks always hide, PDFs hide unless
`-u`, and every surface reports the same count. The dashed report total is optional.*
(Rendered: `hidden_note_bullets__cld_assets/hide_pipeline.png`, 789×1012 px, 82.8%
fit, mermaid-cli 12.0.0.)

### Edge cases and reliability

- **Staleness.** Adding `#hide` to a record body is a body edit, so it does not trigger
  an immediate track sync. The album report still classifies the page `stale` because
  it re-renders to compare. Opening the track in Obsidian requests the refresh, and
  nightly sync repairs it anyway. No new trigger is needed.
- **Edited tracks.** Classification is unchanged. A hand-edited page is still left
  intact.
- **Idempotency.** With unchanged inputs, a second `bob albums sync` is a
  byte-identical no-op. The hide pass is pure and stays cached in `TrackBodyCache`
  per record.
- **Chapters.** A record shown on its own track and on every ancestor chapter carries
  the same meta segment everywhere. Page totals sum over the members on that page.
- **Numbering.** `numbered: true` section numbers count records and sections, never
  notes, so they are unaffected.
- **Anchors.** Tracks already strip block IDs. In PDFs, a link to a hidden bullet's
  `^id` degrades to a readable label, the existing behavior for omitted targets.
- **Footnotes.** A footnote referenced only from a hidden note leaves its definition
  behind. Pandoc drops unreferenced definitions in PDFs. On track pages it shows as an
  orphan definition. Accept this in v1; it is rare and the fix is local.
- **Coverage check.** The edition's "lost N records" check counts records, not notes,
  so it is unaffected.
- **`-u` regression guard.** `bob ref create X -u` must produce projected Markdown
  byte-identical to today's for any input. This is the strongest single test.

## Implementation plan

**Phase 1: records (bob-cli, one stitch, ships the user's need)**

1. Create `src/native/markdown/hidden_notes.rs` with
   `strip_hidden_notes(body) -> HiddenNotes { text, hidden }`. It is a fence-aware,
   indentation-based list-subtree scanner (reuse `fence_marker`/`closes_fence`). The
   tag predicate is `projects::tags::tag_span(text, "#hide")` (promote to
   `pub(crate)`) minus `task_dependencies::inline_code_spans`. Skip checkbox and
   `#task` lines. Unit-test it against the shared vectors.
2. In `albums/track_render.rs`, `projected_member_body` hides first, then
   `strip_empty_notes_sections`, then strips the H1 and calls `record_chrome`.
   `TrackBodyCache` stores `(body, hidden)`. `render_member_meta` appends
   `· N hidden note(s)`.
3. In `note_snapshot/album.rs`, hide before `record_chrome`. Strip `## Notes` sections
   that hiding emptied (only when `hidden > 0`, so other records keep today's bytes).
   Add `AlbumMember.hidden_notes` and `AlbumCounters.hidden_notes`, and compute density
   after hiding. Honor `show_hidden`.
4. In `note_snapshot/album_projection.rs`, add the card meta segment and extend the
   masthead `omitted` to Track and Record editions (`hidden notes` first).
5. In `highlights_ref/cli.rs` and `create.rs`:
   - add `-u, --show-hidden` (conflicts with `-M`) with help text in **Vault notes:**;
   - extend `album_omitted_line` to all edition kinds;
   - print `hidden: N notes shown` under `-u`;
   - add the marker extra `hidden_notes` (`MARKER_EXTRA_ORDER`, `is_standard_user_field`).
6. Docs:
   - `docs/records.md` → *Album tracks*: a "Hidden notes" paragraph in the body-projection
     rules;
   - `docs/highlights-create.md` → *Vault note targets*, *Album editions*, *Track
     editions*: the rule, the counts, `-u`;
   - `just docs-gen` for clap help.
7. Tests:
   - vectors (H1–H13);
   - track golden (mixed notes, all-hidden notes drop the heading, singular and
     plural, second sync is a no-op);
   - edition (density, masthead, coverage, `-u` byte-identical to pre-feature
     output);
   - CLI (`-u -M` exits 2, help lists `-u`);
   - proptest: output lines are a subsequence of input lines, zero tags is the
     identity, the pass is idempotent.
8. Memory, after acceptance, via `/sase_memory_write`:
   - a decision record, *Hidden Notes Stay Out Of Projections* (claim, rejected
     alternatives above, cost, reopens-when);
   - a one-paragraph **Display** addition to `glossary:note-bullet`.

This is not a `!` change: the flag is additive, and track bytes are a projection, not a
CLI/JSON contract. Do not touch `Cargo.toml` versions or `CHANGELOG.md`; the release
train handles both.

**Phase 1b (optional, small):** `tracks.items[].hidden_notes` with capability
`album_track_hidden_notes_v1`.

**Phase 2 (bob-cli, when a second use appears):** apply the same rule to plain,
notebook, area, and project snapshots, including transclusions. Notebooks are trivial
because they hold no tasks. Inside task blocks, use the `task_anatomy` classifier so
only note bullets hide, and add the `hidden_note_holds_task` guard. The masthead reads
`Omitted: N closed · N self-snapshot · N hidden notes`.

**Phase 3 (bob-plugins + capture, polish):**

- **Track Card:** a dek chip from 1b.
- **Ref Card:** a foot chip from `hidden_notes`.
- **Live Preview:** render `#hide` on note bullets as the same muted pill tasks get,
  with the tooltip *"hidden from tracks and PDFs"* (task-tag-marks HD5 → new vector).
  This gives the author feedback at write time.
- **Capture:** a `%h` line directive that writes a trailing `#hide` on a note line, for
  record and notebook routes. Free `#hide` is a type marker in capture grammar, and
  `%` already "says how" (`decisions:capture-sigils-say-where-what-how`). `%h` is
  unused today.

## Open questions with recommended defaults

| Question | Recommended default |
| --- | --- |
| Short flag? | `-u` (A1). `-U` if Bryan prefers capitals for "lifts a filter". |
| Case-insensitive `#Hide`? | No. Exact, matching every Bob `#hide` writer and the task pill. Revisit if Bryan types `#Hide`. |
| Mid-sentence `#hide`? | Yes, it counts. This matches task `#hide` and Obsidian list-item tags, and the meta-line count makes false positives visible. |
| Hide headings or paragraphs too? | Not in v1. Bullets are the unit Bob calls a note. |
| Record `-u` on the ref note? | No. Only `hidden_notes: N` when notes were left out. |
| Album-level opt-out? | Not until asked (YAGNI). |

## Recommended solution

Ship **Phase 1** as one bob-cli stitch:

- A single shared **hidden-note pass** (exact `#hide` tag, whole subtree, never
  checkboxes or tasks) runs on every record body before `record_chrome`. Emptied
  `## Notes` headings are dropped.
- **Stored album tracks** always hide. Each affected record's existing meta line gains
  `· N hidden note(s)`. The callout and frontmatter stay byte-identical.
- **`bob ref create` album, track, and record editions** hide by default. Cards carry
  the same meta segment, the masthead and dry-run say `N hidden notes (-u shows)`, and
  the reference note gets `hidden_notes: N` through the PDF marker.
- **`-u, --show-hidden`** (not `-H`, which is `--html`) restores today's bytes exactly
  and conflicts with `-M`.
- Record the rule as a decision and a glossary line once accepted. Hold notebook,
  area, and project snapshots (Phase 2) and the plugin, capture, and report polish
  (1b/3) until a second use asks for them.

The result: the essay tracks lose roughly 40% of their words, the Rec notes stay on
each record where Bryan works with them, and every surface states in one muted phrase
how many notes it left out.

## Appendix A — measurement

Script (scratch, not committed): it scans each file for list items whose
whitespace tokens include `#hide` (skipping checkbox and `#task` lines) and removes
each item with its more-indented subtree. The script is a slightly simpler matcher
than the proposed one, but it agrees with it on all 73 live notes.

| Track page | Hidden roots | Words before → after |
| --- | --- | --- |
| `tracks/status/seed.md` | 73 | 7,387 → 4,403 (−40%) |
| `tracks/section/what.md` (chapter) | 50 | 5,144 → 3,201 (−38%) |
| `tracks/section/what/turn.md` | 8 | 903 → 590 (−35%) |
| `tracks/section/intro.md` | 3 | 424 → 274 (−35%) |
| `tracks/status/{anchor,cut,fold,later,placed}.md` | 0 | unchanged |
| **All 21 tracks** | — | **21,460 → 13,774 (−36%)** |

Records: 74 with `## Notes`. Hiding empties 45 of them, and 33 human first-level notes
remain.

## Appendix B — sources read

- bob-cli:
  - `src/native/albums/{track_render,projection}.rs`
  - `src/native/highlights_ref/note_snapshot/{album,album_projection,visibility,view,transclusion,mod}.rs`
  - `src/native/highlights_ref/note_snapshot/note.lua`
  - `src/native/highlights_ref/{create,stamp,model}.rs`
  - `src/native/records/notes_section.rs`
  - `src/native/projects/tags.rs`
  - `src/native/capture_dependency_tasks.rs`
  - `src/native/capture_language/record.rs`
- Docs: `docs/records.md` (Album tracks, Notes), `docs/highlights-create.md` (Vault note
  targets, Album and Track editions), `docs/task-tag-marks.md`, `docs/freshness.md`,
  `docs/reference/plugins/{track-card,ref-card}.md`.
- bob-plugins (read-only): `plugins/bob-ledger-tools/src/249zf0-track-card-header-region.js`,
  `249ze1-track-card-numbering.js`.
- Memory: `glossary:{note-bullet,album-track,album-subtrack,record-note,reference-note,track-card,ref-card,annotation-section}`;
  `decisions:{album-tracks-are-stored-projections,task-block-anatomy,reference-sources-are-preserved-write-once}`;
  `cli_rules.md`; `docs.md`.
- Prior research (not this swarm):
  `research:202612/sase_blog_zettel_rec_note_pass/sase_blog_zettel_rec_note_pass.md`.
- Vault:
  - `sase_blog_zettel/{research_swarms,types_of_tokens}.md`
  - `sase_blog_zettel/tracks/**`
  - `ref/notes/sase_blog_zettel_261208.md`
  - `bob.md:81`
  - screenshot `~/tmp/screenshots/20261208_105531.png`
