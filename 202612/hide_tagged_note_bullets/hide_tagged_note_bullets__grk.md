# Hide `#hide` note bullets from tracks and reading editions

> **Research query:** Hide note bullets that carry `#hide` when rendering tracks
> and/or ref notes (and ref PDFs); show how many were hidden; add
> `bob ref create -H|--show-hidden` to restore today's behavior. Lead the
> design. Critique the plan. Adjust requirements when justified. End with a
> recommended solution.

Researcher: `grk` (independent). Date: 2026-12-08. Workspace evidence is
bob-cli at this checkout plus
`research:202612/sase_blog_zettel_rec_note_pass/sase_blog_zettel_rec_note_pass__final.md`
and the screenshot `~/tmp/screenshots/20261208_105531.png`.

## Verdict

**Build it — as one omit-and-count filter on compiled reading surfaces, with
three requirement changes.**

The idea is good. The screenshot Rec trees (`🤖 Rec: … #hide` with Why / Where
/ Fix children) are scaffolding that should stay on the source record and
leave chapter tracks and reading PDFs. Bob already has the pattern: closed
tasks vanish from a snapshot, a count remains, and `-C/--closed` restores
them. Hidden note bullets should be the same shape for a different object.

Do not implement the request as written. `-H` is already `--html`. The vault
`type: [[ref]]` library note is the wrong hide target. Capture currently
refuses `#hide` on record notes, so the tag cannot be the everyday switch
until that refusal opens. Those three adjustments are below; the rest of the
request stands.

## Critique

This is the right feature, aimed at the right objects, a little too loosely
aimed at the CLI and the library note.

**What is already true.** The screenshot bullets live on record `## Notes`
sections (`Research Swarms`, `Types of Tokens`). `bob albums sync` copies
those bodies into stored tracks through `record_chrome` /
`projected_member_body`. `bob ref create <vault-note>` re-projects the same
bodies into a reading edition and a Highlights PDF. The Rec pass already
wrote trailing `#hide` on those first-level bullets because it is inert
today and was meant to become this switch
(`research:202612/sase_blog_zettel_rec_note_pass/sase_blog_zettel_rec_note_pass__final.md`,
Q2). `#hide` on a `#task` line already means "hidden from review and lanes"
and renders as a quiet eye-off (`docs/task-tag-marks.md`). Whole-token
matching already exists (`has_hide_tag`, `projects/tags.rs::contains_hide_tag`).

**What is a good idea.** One user-owned tag, one compiled-view filter, a
visible count, a restore flag. Authoring stays honest; reading stays clean.
That split matches `decisions:album-tracks-are-stored-projections`: tracks
are portable documents, not CSS overlays.

**What I would not do.**

- **CSS-only hide in Obsidian.** Tracks must remain clean in Source, GitHub,
  and PDF. A plugin fold would violate the stored-projection decision.
- **A new tag (`#private`, `#scratch`, `#rec`).** The Rec bullets already
  carry `#hide`. A second tag forces a retagging pass that no bob writer
  performs on existing note bullets.
- **Status-gated hide** (hide Recs only after a zettel leaves `seed`). Clever
  for one album, wrong as the product rule. The tag is the switch.
- **Folding this into `-C/--closed`.** Closed tasks and hidden notes are
  different restores. You will want Recs in a PDF without a Closed-tasks
  appendix, and the reverse.
- **Hiding `#hide` tasks from snapshots.** Task `#hide` is occupancy and
  review. Those rows still belong in a reading edition.

**The nightly-sync cliff.** Stored tracks have one writer, and that writer
runs on a schedule. The day this filter lands, the next `bob albums sync`
removes every tagged Rec tree from section tracks. The Rec-pass
consolidation already warned: ship hide after the sweeps, or the notes
vanish from the surface the sweeps read. The screenshot from this morning
still shows `Status: Seed` and the Rec trees on the records. Merge timing
is a release decision, not a design fork: the filter should be correct; the
train should not fire while those tracks are still the triage surface
unless Bryan is done with them.

## Requirement adjustments

Each of these is a change to the request. I would not ship without them.

1. **Do not use `-H` for this flag.** `bob ref create -H/--html FILE` already
   replays a saved browser page (`src/native/highlights_ref/create.rs`).
   CLI rules forbid taking that short alias. Recommended spelling:
   **`-U/--show-hidden`**. It is a Vault-notes flag, sibling of `-C/--closed`
   and `-M/--plain`, conflicts with `-M`, and requires a single vault-note
   TARGET. Help heading `Vault notes`. Sort it with the other long options.

2. **Hide in the reading edition (projected Markdown → PDF), not in the
   vault ref note.** `bob ref create` of a vault note writes a Highlights
   PDF from a snapshot. The library `type: [[ref]]` note is the reading
   card (task embed, highlights, provenance). It should not grow a second
   copy of source notes, hidden or not. "Ref notes and ref PDFs" in the
   request maps onto that edition plus its PDF. Tracks are the other
   compiled surface.

3. **Allow `#hide` on record (and notebook) note bullets in capture.**
   Today a trailing `#hide` on a record note refuses the whole draft:
   `` `{marker}` is a task marker, and record notes take none outside field
   values `` (`src/native/capture_language/record.rs`). `bob records update
   -n` already passes the token through. A tag Bryan cannot type in capture
   will rot. Open `#hide` as a note-level tag on note lines; keep refusing
   other `#TYPE` markers on records.

Two smaller, still explicit, adjustments:

4. **Source notes stay visible.** The screenshot is the authoring surface.
   Hide compiled views only. Paint the existing eye-off on the tag so the
   source says what will happen downstream; do not fold the bullet away in
   Live Preview.

5. **No `bob albums sync --show-hidden` in v1.** Tracks are reading
   chapters. To see a hidden tree, open the source record. `-U` on
   `bob ref create` is enough, because a track edition re-projects from
   source records rather than from stored track bytes
   (`album_projection.rs`: generated track pages are a route marker).
   `-M` already prints the stored page as written.

## Current system (evidence)

| Surface | What happens to note bodies today |
| --- | --- |
| Record / notebook / project source | `## Notes` bullets are authored prose. `#hide` on a plain bullet is inert. Plugin HD5 / HR2: no hide mark on non-task lines (`docs/task-tag-marks.md`). |
| Stored album track | `projected_member_body` strips empty `## Notes`, a redundant H1, walk chrome, and legacy `## Source`; the rest of the body, including Rec trees, is copied (`track_render.rs`, `albums/projection.rs::record_chrome`). |
| Track Card | Dek chips come from the stored `[!track]` title line. That line may hold **only** the record tally (plus an optional italic lede). Extra tokens can fail the header recognizer (`docs/records.md`, `docs/reference/plugins/track-card.md`). |
| `bob ref create` vault note | Snapshot visibility already omits closed tasks and self-snapshot `#ref` rows, counts them, and restores with `-C`. Masthead `bob-omitted` prints as a stats-line chip in the PDF (`visibility.rs`, `note.lua`, `create.rs` `omitted: N closed · …`). Album editions already say `N legacy Source sections (-C restores)`. |
| Task `#hide` | Whole-token, case-sensitive, not `#hidden` / `#Hide` / `#hideaway`. Review and lanes skip the row. Snapshots still show it. |

The Rec example from the screenshot is the acceptance case:

```markdown
- *2026-12-07 12:57* — 🤖 Rec: ⚓ Anchor · ★ 5A · triage p.5 #hide
  - Why: …
  - Where: …
  - Fix: …
```

One tagged parent, three untagged children. Hiding the parent without the
children would leave orphan Why/Where/Fix lines. That is the tree rule.

## Design options

| Option | Keep? | Why |
| --- | --- | --- |
| **A. Shared omit-and-count filter** on stored tracks and reading editions | **Yes (recommended)** | One rule, two writers already share `record_chrome`. Matches closed-task UX. Portable bytes. |
| B. CSS-only hide in Obsidian | No | Breaks Source / GitHub / PDF. Conflicts with stored projections. |
| C. New tag | No | Recs already tagged; no sanctioned retag writer. |
| D. Extend `-C` | No | Two restore intents. |
| E. Hide only from PDFs | No | Tracks are the daily chapter surface; they are the worse bloat. |
| F. Album schema key to opt in | No | Extra field for a tag that already exists. Merge timing handles the sweep cliff. |

## Recommended solution

One filter, two compiled surfaces, source notes untouched, restore on
`bob ref create` only.

### Matching rule

A **note bullet** is a list item that is not a task checkbox (the
`glossary:note-bullet` remainder: not `#task`, not a req checkbox). The
filter looks at that item's source line.

- **Whole-token `#hide`**, same boundaries as task `#hide`
  (`projects/tags.rs::tag_span` / `has_hide_tag`): `#hidden`, `#hideaway`,
  `#hide/x`, `#Hide` do not match.
- Skip the token inside inline code and fenced code.
- **Drop the item and its nested children as one tree.** Count **1** per
  dropped top-of-tree item, not per nested line. A tagged child under a
  visible parent is its own tree (count 1). A tagged parent that also has a
  tagged child counts 1.
- `#hide` on a `#task` line keeps today's task meaning. This filter does
  not omit tasks.
- Paragraphs, headings, and quotes that happen to contain the word are
  left alone.

![Which lines disappear with #hide?](matching.png)

Rendered size: 478.525 × 780 px; fit scale: 100.0%. Mermaid CLI 12.0.0.

**Caption:** A whole-token `#hide` on a non-task list item drops that item
and its nested children as one counted tree. Tasks, code, and untagged
siblings stay.

### Where it runs

Put the filter in one shared helper (suggested:
`src/native/records/hidden_notes.rs`) and call it from both compiled
writers after chrome strip and **before** empty-`## Notes` strip.

1. **Stored tracks** (`projected_member_body` / `render_member`). Always
   on. `bob albums sync` is the only track writer
   (`decisions:album-tracks-are-stored-projections`).
2. **Reading editions** (note-snapshot list pass, sibling of
   `apply_bob_visibility`). On by default. Off when `-U/--show-hidden`.
   Album / record / track editions already rebuild member bodies from
   source records, so `-U` on a track TARGET restores Recs even after
   stored tracks are filtered. `-M` still prints the stored page, which
   will be filtered once sync has run.

![Where does a #hide note bullet appear?](surfaces.png)

Rendered size: 794.375 × 534 px; fit scale: 82.2%. Mermaid CLI 12.0.0.

**Caption:** Source notes stay visible. Stored tracks always omit tagged
trees. Reading editions and their PDFs omit them unless `--show-hidden`
is passed.

Empty `## Notes` after filtering must disappear. The Rec-pass
consolidation counted ~45 zettels whose only `## Notes` content is the Rec
tree; leaving a bare `#### Notes` heading is the ugly failure mode. Reuse
`strip_empty_notes_sections` **after** the filter, not before.

### How the count appears (the beauty spec)

Reuse the voice Bob already uses: quiet, counted, restorable.

**Reading edition / PDF / `bob ref create` summary**

- Add `omitted_hidden_notes` next to `omitted_closed_tasks` on
  `SnapshotSummary`.
- Masthead `bob-omitted` joins the existing parts:
  `2 notes hidden (-U restores)` alongside
  `8 closed not shown` and `N legacy Source sections (-C restores)`.
- CLI dry-run / create summary:
  `omitted: … · 2 notes hidden (-U restores)`.
- Footer, when `-U` is on: `· hidden notes included`, parallel to
  `· closed tasks included`.
- Empty Notes after a total hide: no heading. The count lives on the
  masthead and, for a multi-record edition, on the record.

**Stored tracks — do not stuff the `[!track]` title line in v1 unless the
Track Card ships in the same change.** That title is a closed grammar
("containing only the record tally"). Extra tokens can refuse header
ownership and leave the stored callout under a broken card.

v1 page-level count that is safe without a plugin parse change:

- A muted italic line **in the body**, after the callout, before the first
  record heading: `*12 notes hidden.*`
- The Track Card hides walk + callout, not this body line, so the count
  remains under the card. That is acceptable for v1; it is not the
  beautiful end state.

v1 per-record count, which is the useful one when scanning a chapter:

- Some notes remain: keep `#### Notes` and append a quiet suffix on that
  heading, `#### Notes · 2 hidden`.
- All notes hidden: strip the heading; one muted line under the record
  meta, `*2 notes hidden.*`
- Zero hidden: no decoration.

**Beautiful follow-up (same design, later PR):** teach the Track Card a
`notes hidden` dek chip and add `· 12 notes hidden` to the tally line
**in the same bob-plugins change**. Do not land the tally suffix first.

Zero counts print nothing. `1 note hidden` / `N notes hidden`.

### CLI

```text
-U, --show-hidden
        Also print note bullets tagged #hide
        [Vault notes]
```

- Conflicts with `-M/--plain`.
- Requires one vault-note TARGET (same gate as `-C` / `-M` / `-S`).
- Composes with `-C`: `-C -U` restores closed tasks **and** hidden notes.
- Help after-text: name `-U` next to `-C` in the Vault notes paragraph;
  example `bob ref create sase_blog_zettel/tracks/section/what -U -d`.
- Alphabetical among long options; short alias required (`cli_rules.md`).
- Docs: `just docs-gen` plus the vault-note contract in
  `docs/highlights-create.md` / `docs/records.md`. Behavior change, not a
  `!` CLI break: additive flag, existing tagged bullets start hiding on
  compiled surfaces.

### Capture and the plugin

- **Capture:** `#hide` on a record or notebook note line is a note tag, not
  a type marker. Trailing or mid-line whole token, same as tasks. Field
  values stay opaque.
- **Plugin:** extend the hide-tag mark to note bullets. Tooltip splits:
  - Task: `#hide · hidden from review and lanes`
  - Note: `#hide · hidden from tracks and reading editions`
  Live Preview still reveals the raw tag on caret. Do **not** fold the
  bullet to zero width on the source note (the task-tag-marks doc already
  rejected that for tasks; it is worse for notes Bryan still edits).

### What not to build in v1

- `bob albums sync --show-hidden`
- Album schema / frontmatter opt-out
- Hiding on the source record body
- Rewriting vault `type: [[ref]]` notes
- Auto-tagging Recs, `🤖`, or any marker other than `#hide`
- Changing task `#hide` review semantics

### Implementation seams (for the planner)

| Seam | Work |
| --- | --- |
| `src/native/records/hidden_notes.rs` (new) | Fence-aware list walker; whole-token match excluding code; tree drop; counts. Unit tests on the screenshot Rec shape, nested tagged child, code span, `#hidden`, task line, empty-Notes leftover. |
| `src/native/albums/track_render.rs` | Filter in `projected_member_body`; cache filtered body + count; page-level italic; per-record Notes heading / muted line; golden track fixtures. |
| `src/native/albums/projection.rs` | Keep `record_chrome` shared; do not bury hide inside chrome (legacy `## Source` is a different omit). |
| `note_snapshot/visibility.rs` or a sibling pass | Filter `Block::List` items via `ListItem.source`; add `omitted_hidden_notes`; skip when `include_hidden`. |
| `note_snapshot/view.rs` `SnapshotSummary` | New counter. |
| `note_snapshot/plan.rs` / `album_projection.rs` | Masthead omitted text; footer when `-U`. |
| `highlights_ref/create.rs` | `-U/--show-hidden`; thread into `plan_snapshot` / edition projection; CLI omitted line; after-help; refuse with URL / collection / `-M`. |
| `capture_language/record.rs` | Allow `#hide` on note lines. Tests next to `marker_families_refuse_outside_field_values`. |
| bob-plugins hide-tag marks | Note-bullet eligibility; tooltip. Track Card chip is the follow-up, not v1. |
| Docs | `docs/records.md` track body contract; `docs/highlights-create.md` vault-notes paragraph; `docs/task-tag-marks.md` HD5/HR2 inverted for note bullets; `just docs-gen`. |
| Decision | New record: note-bullet `#hide` omits from compiled reading surfaces. Cite this report. |

### Tests that must exist

- Rec parent `#hide` + untagged Why/Where/Fix: children gone, count 1.
- Tagged child under visible parent: only that subtree gone, count 1.
- `#hidden` / `` `#hide` `` in code / `#Hide`: kept.
- `#hide` on `- [ ] #task …`: task stays; review semantics unchanged.
- Record whose only notes were hidden: no `#### Notes` heading; count
  still on the track page / masthead.
- Track golden: existing `tests/fixtures/albums/tracks/*.golden.md`.
- `bob ref create … -d` JSON/text: omitted line; `-U` restores bytes of
  the Rec tree; `-U -M` exits 2.
- Capture `@album/stem` with a nested note carrying `#hide`: accepted.

## Risks

- **Sweep cliff.** Nightly track sync will hide Recs. Coordinate the
  release with remaining `sase_blog_zettel` triage, or accept that leftover
  triage happens on Record Cards. Do not add a schema gate for one album.
- **Track Card recognizer.** A tally-line suffix without a plugin update
  can drop header ownership. v1 keeps the three-line callout intact.
- **Dual meaning of `#hide`.** Document both in the hide-tag mark tooltips
  and in `docs/task-tag-marks.md`. The word is the same on purpose: "this
  row is out of this view."
- **Capture vs `records update`.** Until capture allows the tag, new Recs
  created with `bob capture` cannot be hidden without a hand edit. Open
  that refusal in the same PR as the filter.
- **Duplicated walkers.** Tracks filter Markdown strings; snapshots filter
  `ListItem` trees. One helper that both call (string walker for tracks;
  AST walker that uses the same `line_is_hidden_note` predicate) is the
  reliability bar. Two copy-pasted matchers will drift.

## Open questions (defaults for the planner)

| # | Question | Default |
| --- | --- | --- |
| Q1 | Short alias for `--show-hidden`? | **`-U`**. `-H` is `--html`. `-I` pairs with `-i/--include-id` but reads as "include id-like." `-U` is free on `create`. |
| Q2 | Hide from stored tracks in the same PR as reading editions? | **Yes, one engine.** Merge after the zettel sweeps, or accept the overnight hide. |
| Q3 | Track Card dek chip in v1? | **No.** Body italic + per-record count. Chip + tally suffix in a follow-up that touches bob-plugins. |
| Q4 | Hide on source records in Live Preview? | **No.** Eye-off on the tag only. |
| Q5 | Count nested lines? | **No.** Count dropped trees. |
| Q6 | `bob albums sync` restore flag? | **Not in v1.** `-U` on `bob ref create <track>` re-projects from sources. |
| Q7 | New decision record? | **Yes.** Compiled-view omit is governed behavior (tracks, refs, capture). |

## Sources

- Screenshot `~/tmp/screenshots/20261208_105531.png` (Rec trees on
  `Research Swarms` / `Types of Tokens`, both still Seed).
- `src/native/highlights_ref/create.rs` (`-H/--html`, `-C/--closed`,
  `-M/--plain`, omitted summary).
- `src/native/highlights_ref/note_snapshot/{visibility,plan,album_projection,serialize,view,transclusion}.rs`
  and `note.lua` (closed-task omit, `bob-omitted`, track editions re-project
  from records).
- `src/native/albums/{track_render,projection}.rs` (chrome strip, `[!track]`
  tally, body copy).
- `src/native/capture_language/record.rs` (record note marker refusal).
- `src/native/capture_dependency_tasks.rs::has_hide_tag`,
  `src/native/projects/tags.rs` (whole-token `#hide`).
- `docs/task-tag-marks.md` HD5/HR2; `docs/records.md` album-tracks callout
  contract; `docs/reference/plugins/track-card.md` dek/recognizer.
- Memory: `glossary:note-bullet`, `glossary:album-track`,
  `glossary:reference-note`, `glossary:track-card`;
  `decisions:album-tracks-are-stored-projections`,
  `decisions:task-block-anatomy`,
  `decisions:code-copy-reads-render-time-catalog`;
  `cli_rules.md`; `docs.md`.
- Prior research (unrelated swarm, audited):
  `research:202612/sase_blog_zettel_rec_note_pass/sase_blog_zettel_rec_note_pass__final.md`
  (Rec notes pre-tagged `#hide`; capture cannot write it; hide-after-sweeps
  warning; empty-Notes-after-filter warning).
