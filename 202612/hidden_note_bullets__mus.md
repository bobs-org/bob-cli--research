# Hiding `#hide` note bullets in tracks and ref snapshots

Research report (mus). Question: hide note bullets containing the `#hide` tag
when rendering note bullets in tracks and/or ref notes, show a hidden count,
and add a `bob ref create -H|--show-hidden` opt-out. Screenshot:
`~/tmp/screenshots/20261208_105531.png` (two album track pages whose `Notes`
sections carry triage bullets tagged `#hide` with `Why:`/`Where:`/`Alt:` or
`Fix:` child bullets).

## What the screenshot shows

- Both pages are stored album track projections with `##/### Notes` sections.
- The `#hide` bullets are top-level note bullets: a dated `Rec:` line
  (`2026-12-07 12:57 — Rec: Fold → … · split · triage p.12 #hide`) plus nested
  child bullets (`Why:`, `Where:`, `Alt:` / `Fix:`).
- So the unit to hide is a top-level note bullet **with its whole subtree**,
  not just the tagged line. Hiding only the parent line while keeping the
  `Why:`/`Where:` children would leak exactly the working notes Bryan wants
  gone.

## Is this a good idea?

Yes, with adjustments. Working/triage notes (`Rec:`, `Why/Where/Alt/Fix`)
are legitimately useful in the source record but noise in the published
reading surface (stored track page, ref snapshot, ref PDF). A tag-gated
render filter is the smallest mechanism that does this: no vault rewrite, no
new note kind, author keeps full data in source. Alternatives considered:

- **Delete or move the triage notes out of the record.** Destroys provenance;
  the triage rationale (`why fold`, `why split`) is worth keeping next to the
  record. Rejected.
- **A separate "private notes" section excluded from projections.** Heavier
  authoring burden than a tag, and the triage notes sit naturally inline in
  `Notes` (one per dated entry). Rejected as the default; still fine as an
  authoring convention on top.
- **Frontmatter flag per record (e.g. `hide_notes: true`).** Too coarse: the
  screenshot wants per-bullet hiding inside one `Notes` section, keeping
  sibling bullets visible. Rejected.
- **Reuse Obsidian folds / comments (`%% … %%`).** Comments are already
  hidden everywhere including source reading views and would hide the notes
  from Bryan too; `#hide` keeps them visible in the vault and hides them only
  in projections. The tag is the right layer.

Caveat: `#hide` as a *row-suppression* tag is new semantics. Today `#hide` is
in `STRUCTURAL_TAGS` (`src/native/highlights_ref/note_snapshot/obsidian.rs`,
`#task #ref #prj #hide #prj_is_blocked`) and the code comment is explicit:
`` `#hide` never suppresses a row `` — the tag is stripped from display text
and the row stays. This feature reverses that for one bullet class, so it
needs a decision record (see below), careful scope limits, and tests proving
the old stripping behavior is unchanged when the bullet is shown.

## Required adjustments to the request

1. **`-H` is taken. Do not ship `-H|--show-hidden`.** `-H/--html FILE`
   already exists on `bob ref create` (replay a browser-saved page; see
   `src/native/highlights_ref/create.rs` command builder and the `Vault
   notes`/`Web articles` after-help, which documents `-H saved.html`).
   Clap short flags must be unique per subcommand, so `-H|--show-hidden`
   cannot exist. Ship **long-only `--show-hidden`**, or pick a free short.
   Note `cli_rules.md` ("Give every public long option a short alias"),
   so a long-only flag needs a stated exception in the plan/decision.
   Candidate free shorts on `create` (used there: `A C a b d f H i k L l
   N n o P M S p r s T t x`): `-V` reads as version-adjacent, avoid;
   anything chosen must be checked against global `-h/-V` reservations.
   My recommendation: long-only `--show-hidden`, documented exception.
2. **Scope the hiding to note bullets, not tasks.** The request says "note
   bullets in tracks and/or ref notes". A `#hide` inside a `#task` line
   must not suppress the task (status, lanes, walks all depend on it).
   Recommended rule: only plain note bullets (track `Notes` list items /
   snapshot `Block::List` items, never `Block::Task` or any row the
   task-anatomy classifier owns) are eligible. This mirrors
   `decisions:task-block-anatomy` (closed role registry; unrecognized rows
   stay notes).
3. **Do both surfaces or neither: stored track pages *and* ref snapshots.**
   "Tracks and/or ref notes" understates the coupling: an album track
   edition in a ref PDF is rendered by the snapshot pipeline
   (`note_snapshot/album_projection.rs`), while the stored track page is
   rendered by `bob albums sync` (`albums/track_render.rs`). Hiding in one
   but not the other produces the confusing state where the vault track
   page shows a bullet the PDF hides. One shared predicate, two call
   sites, one count convention.
4. **The `#hide` tag itself stays stripped in both modes.** When shown
   (`--show-hidden` / stored page always shows? see below), today's
   `STRUCTURAL_TAGS` stripping applies unchanged; the flag only controls
   row suppression, never tag visibility. No new visible `#hide` chips.

## Codebase map (where the work lands)

### Surface A — stored track pages (`bob albums sync`)

- `src/native/albums/track_render.rs`: `render_track_with_cache` →
  per-member `cache.projected(path, raw, album_stem)` →
  `projected_member_body` (strips empty `Notes`, redundant H1, then
  `record_chrome`, whose `body_text` is the member body) →
  `demote_and_neutralize` (heading demotion, link/footnote namespacing,
  `neutralize_task_line`). Bodies are plain Markdown strings here, so the
  hide filter is a **fence-aware Markdown bullet filter** applied to the
  projected body (best point: inside `projected_member_body`, after
  `record_chrome`, before return — so both the stored page and every
  downstream consumer agree).
- Shared chrome helper: `src/native/albums/projection.rs::record_chrome`
  (already counts `walk_lines_removed`, `legacy_omitted` — the precedent
  for counted omissions; hidden-bullet counts join this family).
- Empty-section rule: `src/native/records/notes_section.rs::
  strip_empty_notes_sections` already removes an emptied `## Notes`. If
  `#hide` filtering empties a `Notes` section, today's rule should apply
  (section disappears rather than rendering a bare heading + "N hidden"
  line — or the count line keeps it alive; decide in design, see below).
- Single-writer rule: `decisions:album-tracks-are-stored-projections`
  (`bob albums sync` is the only writer). The filter runs at sync time;
  stored bytes change on next sync (existing pages go stale → `TrackState`
  picks it up the same way as any projection change).

### Surface B — ref snapshots → `projected.md` → PDF (`bob ref create`)

- Entry: `src/native/highlights_ref/create.rs::create_vault_note_route`
  passes `options.closed` into `note_snapshot::plan_snapshot`
  (`src/native/highlights_ref/note_snapshot/plan.rs`), which threads
  `include_closed` through `SnapshotProjectionOptions` /
  `BobVisibilityContext` into `transclusion.rs::project_edition_body` /
  `project_snapshot_from_syntax` and `visibility.rs::
  apply_bob_visibility`. A `show_hidden: bool` (or `hide_hidden`) flag
  rides this exact path.
- The suppression point is the **Bob-layer list filter**, next to the
  closed-task omission in `visibility.rs` / `transclusion.rs`
  (`finalize_bob_sections` already renders `" · {omitted_closed} closed
  not shown"` inside the Tasks empty-state — the closest existing
  hidden-count UI, in `transclusion.rs`). Counts land in
  `view.rs::SnapshotSummary` (`omitted_closed_tasks`,
  `omitted_self_snapshot_tasks` are the pattern; add
  `omitted_hidden_notes`) and surface in dry-run/summary text plus the
  masthead `omitted:` line (`serialize.rs::ProjectedMetadata::bob_omitted`;
  `docs/highlights-create.md` documents that `omitted:` line shape).
- Critical ordering detail: `obsidian.rs::parse_inlines` **drops**
  `STRUCTURAL_TAGS` (`#hide` included) from `Inline`s, so the view model
  no longer carries the signal. Detection must use the pre-strip source:
  `ListItem.source: Option<TaskSource>` (`raw_line` / `semantic_line` in
  `view.rs`) with the existing `match_tag` scanner (`obsidian.rs`), which
  already encodes the tag boundary rules (word boundary, `#` + alnum/`_`
  `-`/`/` with an alphabetic). Match **exact lowercase `#hide`**,
  consistent with `STRUCTURAL_TAGS` ("an unfamiliar capitalization stays
  visible rather than being deleted"). Fences: the projector is
  fence-aware; the filter must only inspect list-item source lines, never
  fenced code content.
- Album-track editions in snapshots go through
  `note_snapshot/album_projection.rs` + `album.rs` (engine-neutral model
  shared with `bob albums` so editions "can never disagree"). If the
  stored-body path (surface A) already filters, the edition model must
  apply the same predicate to `AlbumMember.body_text` rather than
  double-filtering — one predicate function shared by both crates paths.

### CLI + docs + config

- `create.rs::command()`: add `--show-hidden` (long-only recommended;
  `conflicts_with("plain")`? No — `-M/--plain` prints stored Markdown
  as-is, so hiding does not apply; document that). Plumb
  `matches.get_flag("show-hidden")` → `CreateOptions` (new field, default
  false) → `plan_snapshot`. Mirror the `-C/--closed` help-heading style
  (`help_heading("Vault notes")`).
- `docs/highlights-create.md` + `just docs-gen` per `docs.md` (new CLI
  flag route); behavior contract in the reference page (default hide,
  opt-out flag, count line, `-M` exemption). `just docs-check` gates.
- Decision record required (memory-web `decisions` is immutable-once
  accepted; write a new record): tag semantics, exact-match rule, scope
  (notes only), both surfaces, count convention, flag name + long-only
  exception to `cli_rules.md`.

## Design: semantics (reliability)

- **Eligible bullet**: a top-level note-bullet list item in a record
  `Notes` section (tracks) / snapshot `Block::List` item whose **own
  source line** contains an exact `#hide` tag per `match_tag`
  boundaries. The whole item **including nested children** is suppressed
  (screenshot: `Why:`/`Where:`/`Alt:`/`Fix:` go with the parent).
- **Not eligible**: `Block::Task` items and any task-anatomy managed row
  (reqs, drawers, link lines, wires, logs); `#hide` on those keeps
  today's behavior (tag stripped, row kept). Nested note bullets under a
  *task* (req notes, drawer notes): recommend excluding from v1 — the
  request is about record/track/ref `Notes`, and task-subtree surgery
  risks lane/freshness readers. Call it out as a non-goal.
- **Matching**: exact lowercase `#hide`, word-boundary, outside code
  spans/fences and HTML comments (reuse `match_tag`; add unit tests for
  `#hideout`, `#HIDE`, `` `#hide` `` in code span, `%% #hide %%`,
  fenced blocks — none of these hide).
- **Determinism**: pure function of source bytes; counts are exact, not
  estimates; filter runs before heading demotion/serialization so all
  outputs (stored md, projected md, PDF, dry-run) agree.

## Design: the hidden count (intuitive + beautiful)

Precedents: `" · {omitted_closed} closed not shown"` (Tasks empty-state),
masthead `omitted: N legacy Source sections (-C restores) · N hidden keys
· N walk lines removed` (`docs/highlights-create.md`), per-section
`track_tally_head` counts. Recommendation:

- **Tracks (stored pages)**: at the end of each `Notes` section that hid
  ≥1 bullet, one muted line: `*N hidden notes (#hide)*` (italic muted
  prose, Markdown-portable: reads fine in Source mode, GitHub, and PDF).
  If a `Notes` section hides *everything*, keep the section alive with just
  that line (exception to `strip_empty_notes_sections`, which only strips
  *empty* sections — a count line means non-empty). Per-section placement
  beats a page-level total because track pages are long multi-record
  chapters; the reader learns *which* record hid notes.
- **Ref snapshots/PDF**: same muted line at the end of the affected
  `Notes` section in `projected.md` (flows into the PDF through the
  existing Lua/TeX path — "folds print open", callouts are tinted boxes;
  a plain muted line needs no template change), plus the count in the
  masthead `omitted:` segments and the dry-run summary, mirroring the
  `legacy_omitted`/`hidden_keys`/`walk_lines_removed` trio. Zero-count →
  no line, byte-identical to today (stale-page churn stays minimal).
- **Wording**: `N hidden notes` (noun matches the glossary `note-bullet`;
  "hidden" matches the flag `--show-hidden`). Never show the tag itself
  (stays stripped).

## Design: flag behavior matrix

| Target | default | `--show-hidden` | `-M/--plain` |
|---|---|---|---|
| Stored track page (`albums sync`) | hides + count line | n/a (sync has no such flag; pages always hide) | n/a |
| Ref snapshot/PDF (`ref create`) | hides + count line | shows all (today's bytes) | shows all, no filtering (as-is) |
| Dry run (`-d`) | reports hidden count in summary | reports 0/show-all | unchanged |

Note the asymmetry: stored pages always hide (they are the reading
surface; the source record keeps everything), while `ref create` gets the
opt-out because PDFs are sometimes built for audit/archival where
completeness matters. If Bryan instead wants stored pages to keep showing
everything until he opts in, flip the track default — but the screenshot
ask ("hiding when rendering") reads as default-hide.

## Edge cases and risks

- **Stale-page churn**: first sync after landing rewrites every track page
  containing `#hide` (count lines added). Expected; flag it in the plan,
  same as any projection change. Pages without `#hide` must be
  byte-identical (gate with a corpus test).
- **PDF template**: count line must be plain Markdown (no raw LaTeX), so
  `note.lua`/`note.tex` need no change. Verify with one real
  `bob ref create` run on a `#hide`-bearing note.
- **`-S/--section` + hidden counts**: section filtering keeps named
  groups; hidden counts are computed post-section-filter (count what the
  reader would otherwise see).
- **Backlinks/excerpts**: `replace_tags_for_excerpt` already strips
  `#hide`; hidden bullets should also be excluded from excerpt/label text
  where the excerpt derives from a hidden bullet (check call sites during
  implementation).
- **`bob ref code` / `bob ref links` catalogs**: recorded from the
  rendered Markdown; hidden bullets' code/links drop out of catalogs
  automatically once filtered pre-serialization. Confirm in tests; if
  catalogs are built pre-filter, move the filter earlier.
- **Mobile/plugins-off**: count line is plain Markdown, degrades
  gracefully (unlike the anatomy glyphs, which fall back to dots).

## Tests to require (implementation plan must include)

1. `match_tag`-level: `#hide` vs `#hideout` vs `#HIDE` vs code span vs
   fence vs HTML comment.
2. Track level (`track_render.rs` tests): member with mixed visible +
   `#hide` bullets → hidden parent+children gone, count line present,
   sibling order kept; all-hidden `Notes` → section kept with count line
   only; no-`#hide` member → byte-identical to today.
3. Snapshot level (`note_snapshot` tests): hidden bullets absent from
   `projected.md`, `SnapshotSummary.omitted_hidden_notes` exact,
   masthead `omitted:` segment, dry-run text; `--show-hidden` →
   today's bytes; `-M` bypasses.
4. CLI level: `--show-hidden` help text, `-H` still means `--html`
   (regression: `-H saved.html` routes to web-article engine), dry-run
   `writes: none` unchanged.
5. Docs gate: `just docs-gen`, `just docs-check`.

## Recommended solution

1. Add a shared fence-aware predicate `line_hides_note_bullet` (exact
   `#hide` via `match_tag` semantics) plus a Markdown bullet-subtree
   filter usable on both string bodies (tracks) and `Block::List` items
   (snapshots, keyed on `TaskSource::semantic_line`).
2. Apply it in `projected_member_body` (stored tracks) and in the
   Bob-visibility pass (snapshots, both ordinary notes and album
   editions via `AlbumMember.body_text`), each emitting a per-`Notes`-
   section `*N hidden notes (#hide)*` muted line and bumping a counter
   that joins the existing `omitted:` family.
3. Add long-only `--show-hidden` to `bob ref create` (documented
   `cli_rules` exception), threaded as `show_hidden` through
   `CreateOptions` → `plan_snapshot` → projection options; `-M` implies
   show-all.
4. Records: new `decisions:` entry (tag semantics, scope, count
   convention, flag + exception); `docs/highlights-create.md` contract
   update; `CHANGELOG.md`/version untouched (release train owns them).
5. Verify with the repo gates (`just check`, docs gate) and one real
   snapshot + PDF + stored-page render of a `#hide`-bearing record,
   including the screenshot's own record shape (dated `Rec:` parent +
   `Why/Where/Alt/Fix` children).

Open questions for Bryan: (a) should stored track pages always hide, or
should `bob albums sync` also get an opt-out? (b) per-section count lines
vs one page-level line — I recommend per-section; (c) extend to
task-subtree note bullets later, or never?
