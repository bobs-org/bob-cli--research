# Zettel albums: design research

> Researcher `mus` (independent swarm report). Sources: the `^zettel-albums`
> task in `~/bob/bob.md`, the live `sase_blog_zettel` album + `sase_blog_contents`
> prose note, `docs/prose.md`, `docs/records.md`, bob-cli album/track/record
> code, governing decisions (`album-subtracks-nest-by-choice-parent`,
> `album-tracks-are-stored-projections`, `prose-notes-are-owned-prose`,
> `record-plus-names-a-sibling`, `record-section-bullets-select-record-h2s`,
> `album-fields-carry-descriptions`, `bob-cli-releases-ride-a-daily-train`),
> `cli_rules.md`, `docs.md`, and prior research
> (`sase_blog_zettel_anchor_fold_triage`, `sase_blog_zettel_rec_note_pass`,
> `album_track_notes`, `books_as_chaptered_projects`, `album_reading_editions`).

## The request, restated

The vault task asks for a new album species — a **zettel album** — that binds an
album of zettel-like record notes to one author-owned prose note, so the album
can drive long-form writing. Concretely it proposes:

1. Migrate the existing `sase_blog_zettel` album as the first use-case.
2. New album frontmatter `zettel_prose_note: <prose_note_target>` naming the
   corresponding prose note.
3. An assumed `status` choice field, auto-added and "shown in a read-only state".
4. A normally-optional `placement_description` field, required (and prompted
   for) when a record's status is `anchor` or `fold` — possibly obsoleted by
   explicit anchor/fold schema support.
5. A `zettel_section_field` defaulting to `section`, naming the Choices field
   that partitions the prose.
6. Generated section headings in the prose target from that field's choice
   order, with section bodies generated from new `<prose>/<section>.md`
   "section prose notes" (nested as `<prose>/<parent>/<section>.md` for
   subtracks, with the parent prose generated accordingly).
7. Non-generated section files link their anchors/folds "in the appropriate
   order", with per-record placed/cut/later marking from the section prose.
8. New glossary entries for "zettel album" and "zettel record".
9. Goal: keep using / rearranging `sase_blog_zettel` to drive
   `sase_blog_contents`, generalized to future posts or any long prose.

Bryan's own notes add two doubts: the schema and the name are both uncertain,
and anchor/fold may deserve their own field(s) so a record keeps its
anchor/fold data after it is placed.

## Is this a good idea?

**Yes — with the design reframed.** The problem is real and well-evidenced:

- The triage research converges: 72+ seeds compress to ~14–16 anchors plus
  ~30 folds, and the manual triage + "whole-essay test" (read
  `tracks/status/anchor.md` top to bottom) already works. What is missing is
  exactly the album→prose bridge: today the spine (`sase_blog_contents.md`)
  is hand-assembled with `→ [[record]]` links, hand-maintained section
  headings, and no machine check that every anchor is covered or that a fold
  names its host.
- The album already has the hard parts: a validated Choices schema with
  descriptions, subtrack parents (`macros`/`memory`/… under their
  abstractions), `walk_by: section`, numbered sections, and stored track
  chapters. A zettel album should **reuse** that machinery, not invent a
  parallel hierarchy.
- Prior art points the same way: `books_as_chaptered_projects` shows the
  stored-projection chapter pattern works; `album_reading_editions` shows a
  pipeline from album to reading artifact is wanted; the rec-note pass shows
  per-record advisory notes scale fine as dated bullets, not schema.

The plan's shape is right (link album↔prose, section-partitioned, status-aware)
but three of its requirements as written would break load-bearing invariants.
The adjustments below keep every good idea while fitting the existing
decisions.

## Critique, requirement by requirement

### 1. First use-case: migrate `sase_blog_zettel` — keep, with care

Correct pilot: it is the only album with this exact workflow, 75 records, a
live spine, and a triage paper trail. But "migrated" must mean **additive
schema + link, zero record rewrites**: add the prose link and any new optional
keys to the album frontmatter, run existing checks/sync, and keep every
record byte, walk line, track path, and `→` link stable. Anything that
renames sections, renumbers tracks, or rewrites the 75 records on day one
will collide with the in-flight triage (statuses moved seed→anchor/fold
during December) and should be explicitly out of scope for the migration
commit.

### 2. `zettel_prose_note: <target>` — keep the link, fix the direction and type

A link field is the right primitive, but as specified it has three defects:

- **Name.** `zettel_prose_note` is redundant on a zettel album (every key
  would start with `zettel_`) and bakes in prose-note targeting without
  saying what a missing/unresolvable target does. Prefer `prose_note:` —
  short, parallel to `parent:`/`record:` — holding one vault-relative stem
  (same resolution rules as record `parent`), validated like other album
  references: unknown target warns, it never holds the album.
- **Direction.** The album should point at the prose note (album owns the
  schema; prose stays author-owned). Do **not** also require a back-pointer
  on the prose note — derived reverse indexes (`bob prose` / album report
  can list "backed by album X") avoid a two-writer consistency problem.
- **Cardinality.** Exactly zero-or-one. Two prose notes per album reintroduces
  the "which spine is truth" split the feature exists to end. Multi-part
  posts are separate albums or separate prose notes behind one hub, not one
  album with two spines.

### 3. Assumed auto-added `status`, "read-only" — do not auto-add a fixed set

This is the plan's weakest requirement and should be **replaced, not
refined**:

- Every zettel workflow needs *placement* state, but the six blog values
  (seed/anchor/fold/placed/later/cut) are editorial policy for one post, not
  universal law. A book-margin zettel album or a second blog post may want
  `seed/drafted/placed` or keep the existing generic `seed/done`. Forcing
  one value set onto every future album repeats the mistake the decisions
  record warns about (schema version-skew churn).
- "Shown in a read-only state" is ambiguous: read-only where — the album
  declaration? the track? the editor? Status is authored per record today
  (`bob records update`, capture) and must stay writable there.
- **Replacement:** require the album to *nominate* its placement field
  (default key `status`), which must be a single-value Choices field; ship
  the blog's six values as the **default value set for the first migration**,
  not as a hardcoded constant. Reports treat the nominated field specially
  (progress rollups, spine coverage), whatever its values are. Missing
  nomination on a zettel album warns; it never blocks unrelated album
  operations (per `album-fields-carry-descriptions`: warn without holding).

### 4. `placement_description`, and Bryan's anchor/fold question — split the model

Bryan's 17:05 note is right, and the 17:16 sub-note points the same way:
**anchor/fold must survive placement.** Today "anchor" and "fold" are
*statuses*, so marking a record `placed` destroys the information that it was
an anchor carrying six folds. The triage's carry-lists (reconciled
anchor→fold lists on `mayor_vs_cockpit`, `agents_are_single_turn`) already
work around this with dated Notes bullets.

Recommended model (all existing field kinds — no new schema language):

- `status` (or the nominated placement field): `seed | placed | later | cut`
  — where the record *sits in the pipeline*.
- `role`: optional Choices `anchor | fold` — the record's *rhetorical weight*,
  retained after placement. Required when status is `placed` for this album's
  policy; absent for seeds.
- `host`: for `role: fold`, a same-album record link (the triage's "host
  note", writable today as a dated bullet, promotable to a real field). For
  anchors, the carried folds are derived from other records' `host` values —
  no manual carry-list maintenance.
- `placement_description` then becomes what its name says: an **optional
  free-text note** ("dictate the beat here, not in the zettel" reminder),
  never required, never prompted. The load-bearing data is `role` + `host`,
  not prose about placement. This directly answers both of Bryan's notes and
  keeps the "fold shares its host's section" rule declarative.

Prompting a required field at capture/update time also fights the capture
latency budgets (`capture-keystrokes-have-latency-budgets`): validation
should refuse-or-warn with a teaching message, never open an interactive
prompt mid-write.

### 5. `zettel_section_field` defaulting to `section` — keep, with validation

Good default, wrong name if (2) drops the prefix: `section_field:` with
default `section`. Validation must be strict and boring: the named field must
exist, be Choices, `list: false`; otherwise warn and fall back to no
partitioning (flat spine checklist). The field's choice order — including
`parent` outline order per `album-subtracks-nest-by-choice-parent` — is the
spine order. This reuses the one recursive outline instead of inventing a
second tree (see 6).

### 6. Generated headings + generated section bodies — the core objection

This is where the plan as written collides with two accepted decisions:

- `prose-notes-are-owned-prose`: bob formats layout and section numbers but
  **never changes a word or adds structure**. A writer that generates prose
  body text (headings *and* section contents) into the author's note breaks
  the ownership rule that makes prose notes trustworthy.
- `album-tracks-are-stored-projections`: tracks are the stored, bob-owned,
  read-only projection surface with **one writer** (`bob albums sync`).
  Giving the prose note a second bob-writer (spine generation) while tracks
  keep generating chapters from the same records yields two competing
  projections of one album with no stated precedence.

There is also a recursion problem: `<prose>/<parent>/<section>.md` plus
"the parent prose generated accordingly" is a second nested-page renderer
beside `<album>/tracks/<field>/<ancestors>/<key>.md`, with unanswered
questions (key vs. label slugs, collisions, who owns the section files, what
"generated accordingly" bytes are).

**Replacement — linkage plus one generated block, tracks reused:**

- The spine stays **authored, always**. Bob never writes body prose.
- Bob generates exactly one managed block inside the prose note (same
  ownership pattern as `[!records]` / `## Albums` / `## Chapters` in book
  projects): a coverage/outline block (e.g. `> [!zettel]` listing sections
  in choice-outline order, each anchor with its folds nested, each row with
  placed/unplaced state). Position is the author's; content is bob's.
  Stale/missing/damaged states and the one-writer rule mirror tracks and
  indexes exactly.
- Section scratch files (`<prose>/<section>.md`) become **optional,
  author-owned prose notes** (a hub pattern like book projects), never
  required, never generated. If Bryan wants per-section drafting surfaces,
  they are ordinary prose notes the author creates; bob's block can link to
  them when present.
- Per-section reading order comes free: parent tracks **already render full
  chapters** (own records, then each subtrack a heading deeper). The spine
  block and the track chapters share the outline, so the "whole-essay test"
  can run on either surface.

What is lost: the dream of `bob albums sync` drafting the post. What is kept:
everything the triage actually needed — order, coverage, host mapping — with
no ownership violation and no second renderer to maintain.

### 7. Marking placed/cut/later "from the section prose" — keep the direction one-way

Status writes must stay where they are today: `bob records update` and
record capture (`@album/<stem>` updates). A prose-surface gesture that
rewrites record frontmatter makes the prose note a record writer, breaks the
single-writer story, and needs a grammar that does not exist (prose `#`
headings are not record section selectors — cf.
`record-section-bullets-select-record-h2s`, which is scoped to record items
only). The generated block can *offer* next actions (deep links / copyable
commands), but the write path stays in records. If a prose-side affordance is
later wanted, it belongs in the plugin (which sends an undoable transaction,
like the prose formatter) — not in a file-watcher writer.

### 8. Glossary entries — agree, with drafted definitions

Needed and cheap. Drafts (to be moved to the glossary web by the
implementing plan):

- **Zettel album:** an album whose records are zettels (one claim each) bound
  to one prose note via `prose_note:`; the album partitions the prose by its
  section field and reports spine coverage. Not a notebook, not a track, not
  the prose note itself.
- **Zettel record:** a record note in a zettel album carrying a `claim`, a
  section value, and placement state (`status` + `role`/`host`); its prose
  lives in the spine, never in the record beyond the claim.

### 9. Naming — keep "zettel", narrowly

"Zettel album" is good *if* it means exactly the above (records are zettels:
one claim each, sectioned, spine-bound). Do not let it drift into "any album
with a prose note" — that general link (`prose_note:` on any album with a
coverage block) is worth building first, with zettel behavior (claim/role/
host reporting) layered on the nominated fields. If the general link ships
first, the zettel plan shrinks to a preset, which is a feature: smaller
contract break surface on the release train.

## Beautiful, intuitive, reliable — what that means here

- **Intuitive:** one link field, one section field, one placement field; every
  new state visible where Bryan already looks (album card → linked prose +
  `placed X/Y anchors`; prose card → backing album + unplaced anchors; track
  chapters unchanged). No new top-level noun, no second hierarchy to learn.
  New CLI surface (if any) hides under `bob albums` / `bob records` /
  `bob prose` verbs with `-h` that reads like the existing reports
  (per `cli_rules.md`: sorted options, short aliases, no hard renames, never
  under `bob capture`).
- **Reliable:** same state machine as tracks/indexes (current / stale /
  missing / damaged), same transactionality as record writes (plan-then-write
  all-or-nothing), same refusal style (unknown prose target, bad section
  field, damaged block region — each names the fix command). Coverage counts
  are rendered live like walk position counts, never stored.
- **Beautiful:** the spine block should read like the existing track chapters
  and book `## Chapters` catalogs — quiet nested lists, state painted live
  (⚓/📎/📌 glyphs already in the schema), zero duplicated record bytes in the
  common case. The Obsidian cards frame it; they do not reimplement it.

## Requirement adjustments (explicit)

1. `zettel_prose_note` → `prose_note:`, zero-or-one, album→prose only.
2. Drop auto-added fixed `status` set; nominate the placement field (default
   `status`), blog values as migration preset.
3. Drop required `placement_description`; adopt `role` + `host` (+ optional
   free-text note). No interactive prompting.
4. `zettel_section_field` → `section_field:`, default `section`, strict
   Choices/single-value validation with graceful fallback.
5. Drop generated body prose and `<prose>/<section>.md` generation; spine
   stays authored; bob owns one coverage block; section files optional and
   author-owned.
6. Drop nested parent-prose generation; reuse subtrack track chapters for
   per-section reading.
7. Drop prose-surface status writes; writes stay in records/capture.
8. Keep the migration pilot and the two glossary entries.

## Recommended solution

**Phase 0 — link + report (no prose writes).** Add optional `prose_note:` (and
optional `section_field:`, `placement_field:`) to the album schema with
check-time validation; extend `bob albums` reporting (`show`/`check`) with
link resolution and a spine-coverage rollup (anchors placed/total, folds with
missing hosts, unsectioned records); add the reverse line to `bob prose`
reports. Docs: `docs/records.md` + `docs/prose.md` contract lines,
`just docs-gen`/`docs-check`. Release-train note: schema additive, no `!`
unless JSON keys change.

**Phase 1 — one managed block in the spine.** Specified like `[!records]`:
delimited region, bob-owned content, author-owned position; states
current/stale/missing/damaged; single writer (`bob albums sync`,
same lock/pre-post-sync discipline as tracks); never touches a word outside
the region. Section order = choice-outline order; rows = anchors with nested
folds via `host`; placed state painted live from the nominated field.

**Phase 2 — role/host migration for the pilot.** Add `role` + `host` to
`sase_blog_zettel` (descriptions required per
`album-fields-carry-descriptions`); backfill folds' hosts from the accepted
dated verdict notes in one bulk `bob records update` (the rec-note pass
already proved the writer); keep `status` values; freeze capture of new
seeds during the pass per the triage's freeze rule. Retire carry-list bullets
only after the derived lists agree.

**Phase 3 (only if Phase 1 proves insufficient) — plugin affordances.**
"Open unplaced anchor", "insert host link", per-row update intents sent as
ordinary record writes through the existing writer — never a second
file-writer.

Success looks like: triage finishes in the album, the spine shows a live
coverage block, `tracks/status/anchor.md` and the spine agree, and no prose
word was ever machine-written. That is the smallest build that earns the
name "zettel album".
