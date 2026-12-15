# Merge beats into outline cabinet — research (mus)

Date: 2026-12-15. Task: `~/bob/bob.md#^merge-beats-outline`.
Question: best way to implement it, critique, adjustments, recommended solution.

Sources inspected: `~/bob/bob.md` (task lines 42-53), `~/bob/img/20261214_184110.png`,
`docs/prose.md` ("Beats from an album", JSON contracts), `docs/records.md`
("Prose albums", "The beat plan", "Writing beats"), `docs/reference/plugins/prose-card.md`,
`docs/reference/plugins/beats-sheet.md`, `docs/reference/plugins/cabinets.md`,
`src/native/albums/prose_plan.rs`, `src/native/albums/prose_report.rs`,
`src/native/albums/prose_binding.rs`, `src/native/prose/cli.rs`,
`src/native/prose/cues.rs`, `src/native/prose/outline.rs`,
`sase/memory/cli_rules.md`, prior research `202612/prose_album_headings/prose_album_headings.md`
and `202612/zettel_albums/zettel_albums__final.md`. Audited memory reads:
`roster:decisions`, `decisions:prose-albums-bind-one-authored-note`,
`decisions:prose-notes-are-owned-prose`, `decisions:prose-snapshots-are-archive-first`,
`decisions:placement-facts-live-on-the-record`,
`decisions:record-section-bullets-select-record-h2s`,
`decisions:cabinets-absorb-catalogs-at-render-time`,
`glossary:cabinet`, `glossary:prose-album`, `glossary:prose-card`,
`glossary:prose-note`, `glossary:record-note`, `glossary:record-card`.

## 1. What the task actually asks

From `~/bob/bob.md` (`^merge-beats-outline`, Next & In Progress):

1. A button in "this cabinet", a keymap (`gB`?), and a CLI command that
   "syncs/matches the section headers in the prose note with records in the album".
   Must be keyboard-first, very few keypresses.
2. A link to the album note next to the "Outline" cabinet title, working with
   `<ctrl+l>`. "Think of other ways to make this connection clearer from both ends."
3. Note: "It should be clear which sections have a corresponding record note,
   which have a corresponding section in the prose note, and which have both."

Screenshot `img/20261214_184110.png` shows the Prose Card for `sase_blog_contents`
with two red boxes: (1) the **Beats** cabinet (`5 of 71 placed`, sections with
`placed/active` counts, `Parked` line) and (2) the **Outline** cabinet (numbered
sections with `to write` / `≈ N words`). They list the same ~14 sections twice,
with different per-row facts. That duplication is the real pain.

## 2. Governing rules (bind before planning)

- `decisions:prose-albums-bind-one-authored-note`: one album names one prose note,
  one way, no back-pointer. Bob reads the note for alignment and **writes zero
  bytes into it**: no headings, cues, managed regions, or section files.
  Rejected explicitly: headings generated from section choices; section files
  assembled into a generated post; a managed block inside the post.
- `decisions:prose-notes-are-owned-prose`: prose notes are author-owned writing.
  Bob may format layout/numbers but never changes a word or adds structure.
- `decisions:placement-facts-live-on-the-record`: `role`, `host`, `placement`
  (cue), `order` live on the record and survive status changes. Story order is
  sections in outline pre-order, then anchors by `order`, each followed by its
  folds. The post is authority for transitions/final prose only.
- `decisions:album-subtracks-nest-by-choice-parent` + `decisions:album-tracks-are-stored-projections`:
  choice parents are the one outline; stored tracks/index are read-only
  projections with one writer (`bob albums sync`). Write-back into tracks is a
  listed reopen trigger.
- `decisions:cabinets-absorb-catalogs-at-render-time`: cabinets render bob-owned
  catalogs at render time; stored callouts stay byte-for-byte bob's; nothing
  hides without a working cabinet. Source/mobile/print see stored sections.
- `decisions:card-editors-cover-authored-type-fields`: every authored key of a
  card species is edited from its `=` editor through a typed bob op.
- `decisions:record-section-bullets-select-record-h2s`: record H2 selection has
  one shared resolver across capture surfaces (precedent for "one resolver" rule).

CLI contract (`sase/memory/cli_rules.md`): new flags need short aliases, sorted
options, alphabetical subcommands, permanent hidden aliases (never rename/remove),
`bob task <verb>` reserved for vault-wide task rewrites (read-only reports stay
top-level), bare group defaults to flag-only read-only member only.

## 3. Current state

bob-cli side (read-only plan, two writers elsewhere):

- `bob prose cues NOTE` (`src/native/prose/cues.rs`, help in
  `src/native/prose/cli.rs:121`): prints the beat plan "from the note's side",
  writes nothing. `-s SECTION` narrows; `-f json` prints the same `prose` object
  as `bob albums list -f json`. Held binding / no album / no match are distinct
  exit-2 cases.
- `bob prose outline NOTE` (`src/native/prose/outline.rs`): numbered outline with
  word counts, `stub`/`to write`, `line`/`end_line`/`output_line`,
  `sections[].summary`, `empty_outline`, optional `outline.snapshots`.
- `bob albums check` findings: `album_prose_heading_missing` (info: note "has no
  heading for …; add the heading, or set prose.sections to preamble/another
  heading's words", `src/native/albums/prose_report.rs:116-134`),
  `album_prose_heading_duplicate` (info), `album_prose_placement_missing` (info),
  plus warning-level beat notices. Drift is **reported, not fixed** — by design.
- Writers today: prose note via `bob prose format` / Bob Prose on save (numbers,
  layout); album schema via `bob albums update` (`prose.set`, `choice.*`,
  `field.*`); beats via `bob records update` / `bob records reorder`.
  `bob albums sync` is the only writer of index/tracks/walk lines.

Plugin side (render-time, no vault writes on paint):

- Prose Card (`docs/reference/plugins/prose-card.md`): measure row, `📇 N/M
  placed` pill (opens Beats sheet), **Beats** cabinet (between Prose and
  Outline, starts closed, `placed/active` per section, `Needs a fix` strip,
  row actions 📌/⏭️/✂️/↗ via `bob records update`, Undo), **Snapshots**
  cabinet, **Outline** cabinet (lists every section in place, rows are anchors
  for `Ctrl+L` Jump-to-link, jump checks saved line then pairs by order).
- Beats sheet (`docs/reference/plugins/beats-sheet.md`): desktop modal, `gb`,
  same cached `prose_albums_v1` plan, writes through guarded record session
  (`J/K` reorder siblings, `h` re-host, `m` move section, `c` cue, `p/P/l/x/u`).
- Prior art `202612/prose_album_headings/prose_album_headings.md`: "Yes, you type
  them. Bob never adds a heading." Missing heading is a note in `check`, never a
  block. Rename does not carry over; capture does not create headings.

## 4. Critique: good instinct, wrong pairing as written

The instinct is right: two cabinets listing the same section spine with different
facts is wasteful, and the three-way question (which sections exist where, which
have beats, which have prose) has no single glanceable answer today. The album↔note
link is also genuinely undiscoverable (pill tooltip only).

But "sync section headers with records" pairs the wrong two layers. There are
**three** layers, not two:

| Layer | Home | Writer |
| --- | --- | --- |
| Section choices (the outline) | album schema `section` field + `prose.sections` exceptions | `bob albums update` / Schema Card |
| Headings + words | prose note H2s | Bryan (bob formats numbers/layout only) |
| Beats | records (`status/role/host/placement/order` + `section`) | `bob records update/reorder` |

Headers do not correspond to records; headers correspond to **choices**
(normalized match + `preamble`/words overrides, `prose_binding.rs`), and beats
correspond to **sections**. A "sync headers↔records" command therefore cannot be
one dumb двусторонний sync. It must answer two separate questions: (a)
choice↔heading alignment (missing/duplicate heading), (b) section↔beat coverage
(no beats, no anchors, unplaced). Conflating them repeats the pre-`order`-field
mistake the `zettel_albums__final.md` consolidation already retired.

Further objections to the task as written:

- **A CLI that inserts headings violates two accepted decisions.** Both
  `prose-albums-bind-one-authored-note` ("writes nothing into it: no headings")
  and `prose-notes-are-owned-prose` forbid bob-owned bytes in the note. A sync
  that silently writes H2s needs a decision reopen, not just code. The safe
  framing is an **authoring assist**: previewed insertions applied as the author's
  own edit (same undo as typing), never a silent `sync` side effect.
- **Full cabinet merge loses the writer separation.** Outline rows answer "where
  is the prose, how long, what is stub, where do I jump"; Beats rows answer
  "what is the plan, what is placed, what do I triage, which record do I open".
  Actions on one write records; jumps on the other move the caret. One cabinet
  with mixed row actions risks breaking the cabinets-absorb-catalogs guarantee
  (stored sections must remain visible when the cabinet fails) and the passive
  card guarantee (painting never spawns bob).
- **`gB` as "do the sync" is one key for a two-direction choice.** `gb` opens
  the Beats sheet; `gB` as its Shift-sibling reads naturally, but firing a write
  from it skips the destination picker the Beats sheet deliberately uses for
  `m`/`h` moves. Keyboard-first should mean fewer steps to a **previewed**
  choice, not one key that guesses direction.
- **`Ctrl+L` needs a spec.** Outline rows are already link-hint anchors. Adding
  an album link next to the Outline title is good, but which hint gets `Ctrl+L`
  focus, what happens in Source mode/mobile (no cabinets), and what the reverse
  link looks like from the album card (`prose:` block has no back-pointer by
  decision) all need answers. One link alone does not make the connection
  "clear from both ends".

## 5. Required adjustments to the requirements

1. **Split "sync" into two named operations.** `align-headings` (choice↔heading:
   propose missing H2 insertions at the right outline position, or propose
   `prose.sections` exception edits) vs `cover-section` (section↔beat: triage
   seeds, move loose beats, place). Never "headers↔records".
2. **No silent writes into the prose note.** Any heading insertion is a previewed
   authoring edit (explicit `--write` / `Enter` in a sheet, one undo, exact diff),
   defaulting to preview. It must not run inside `bob albums sync`, nightly jobs,
   or format-on-save. If Bryan wants bob-owned heading generation, write a new
   decision superseding `prose-albums-bind-one-authored-note` first.
3. **Do not merge the cabinets into one writer.** Merge the **section spine**
   (one row per section, joint facts) but keep row actions routed to their true
   writers: jumps move the caret; beat actions run the guarded record session.
   The stored `## Outline`-adjacent callouts (where present) must still render
   when the cabinet is unavailable, per cabinets-absorb-catalogs.
4. **Four-state coverage, not two.** Each section row shows: (a) heading present
   or missing (`preamble` is valid, not missing); (b) beats present or not;
   (c) placed fraction (`placed/active`); (d) stub state (`to write` vs words).
   A section with beats but no heading and a heading with no beats are different
   rows with different fixes. Parked (`seed/later/cut/other`) stays a footer,
   not per-section noise.
5. **Album link both ways, without a back-pointer.** Forward: album link chip
   next to Outline header + existing `📇 placed` pill (keep both; the pill is the
   tactile target, the header link is the discoverable one). Reverse: derive the
   bound note link in the Album Card/Tracks surfaces at render time from the
   `prose` report (already available as `note`/`note_title` in
   `prose_report.rs:ProseProjection`), never a stored key on the note.
6. **Keymap: `gB` opens the joint story view, it does not execute.** `gb` =
   Beats sheet (triage beats); `gB` = joint section view (align + cover) landing
   on the caret's section; `gs` stays snapshots; `=` stays editors. All writes
   inside keep the Beats sheet's guarded envelope + Undo semantics.

## 6. Options considered

| Option | Shape | Upside | Downside |
| --- | --- | --- | --- |
| A. Joint "Story" section rows | One spine; per row: heading words + words/stub + placed/active + needs-fix dot; expand for beats | Kills duplication; one resolver; preserves writers | Bigger cabinet; needs careful focus/jump map |
| B. Keep two cabinets, cross-link | Coverage ticks in each; click jumps to the other | Cheapest; zero contract change | Duplication remains; two scroll regions |
| C. CLI-first auto-sync | `bob prose sync -w` writes headings + moves beats | Fewest keypresses | Violates owned-prose; guesses direction; unreviewable |

B alone does not answer the task. C alone should not ship. A with a previewed
assist (not auto-sync) is the right target, with B's ticks as the cheap first
slice.

## 7. Recommended solution (phased)

**Phase 0 — discoverability + coverage ticks (no contract break).** Plugin-only,
no CLI, no decisions change.

- Add the album link chip next to the Outline cabinet title (same target as the
  `📇` pill). It participates in `Ctrl+L` link-hints as the first hint; in
  Source/mobile it degrades to the existing stored link context. Add the reverse
  derived link ("Feeds `[[note]]`") to the Album Card prose block row (rendered
  from the cached `prose_albums_v1` plan, not stored).
- Add per-section joint badges reading the already-cached plan: Outline rows gain
  `placed/active` + missing-heading marker; Beats rows gain `≈ words / to write`.
  Both cabinets keep their writers; paint never spawns bob. This directly answers
  "which has what, which has both" before any merge.

**Phase 1 — one spine, two action families (plugin + read-only JSON).**

- Replace the two stacked lists with one **Story/Outline joint cabinet** on bound
  prose cards: sections in post-outline order (same order `cues` uses), each row
  showing de-numbered title, `≈ words` or `to write`, `placed/active`, and a
  needs-fix dot. Click title = jump; click row body = expand beats (same rows as
  today: ⚓ lead + cue, 📎 title—cue, `✓ placed` dim, parked footer).
  `No heading yet` rows render from `SectionMatch::Missing` with the same copy
  as `album_prose_heading_missing`; duplicate headings reuse
  `album_prose_heading_duplicate` wording. Closed header keeps `N of M placed`
  plus `K to write` so nothing hides.
- No new write path: beat actions keep the Beats sheet session; heading fixes
  jump to the insertion point (cursor lands where the H2 goes, with the exact
  heading text on the clipboard / in a ghost), they do not write.
- bob-cli: extend `bob prose cues -f json` / `bob prose outline -f json` only by
  documenting the join key (section key + normalized heading + `line`), no schema
  version bump; clients join render-side. Reuse the one normalized section-title
  rule (`record-section-bullets` resolver precedent) so completion, parse, and
  plan agree.

**Phase 2 — previewed alignment assist (CLI + button + `gB` sheet).**

- New command `bob prose align NOTE` (name: `align` sorts after `adopt`, states
  intent better than `sync`, avoids collision with `bob albums sync`'s stored
  meaning; `sync` would imply stored-projection repair). Read-only by default;
  `--write` applies. Sub-shape:
  `bob prose align NOTE [-s SECTION] [--headings-only | --sections-only] [-w] [-f human|json]`.
  Short flag for `--write` per CLI rules (`-w` matches `adopt`/`snapshot`
  precedent). Alphabetical placement after `adopt`, before `cues`.
  - `--headings-only`: for each `Missing` section, print exact H2 insertion
    (position by outline pre-order, `##` depth by nesting, words from choice
    label, honoring `prose.sections` overrides). Never invents beats.
  - `--sections-only`: for each note heading with no choice, print the
    `prose.set`-compatible `choice.add` + optional `sections` mapping preview
    (applied via `bob albums update`, not by this command writing schema
    directly — one writer per surface).
  - Never moves beats, never sets `order`, never touches tracks/index (those stay
    `bob albums sync`'s job). Exit codes mirror `cues`: 0 plan, 1 with unreadable
    records, 2 on held binding / no match / refusal. JSON reuses `ArticlePlan`
    `edits[]` shape (`line/delete/insert`) so the plugin applies the same undo
    envelope as format.
- Plugin: button in the joint cabinet ("Align…") + `gB` opens an alignment
  sheet (same look as Beats sheet, lands on caret section): missing-heading
  rows offer `Insert heading` (previewed diff, one undo), orphan-heading rows
  offer `Propose section` (opens Schema Card editor prefilled, no direct
  write). Closing restores caret/scroll like the Beats sheet.
- Docs/tests: `docs/prose.md` + `docs/reference/cli/prose.md` via `just docs-gen`;
  plugin reference for the joint cabinet + `gB`; refusal/held-binding cases in
  `src/native/albums/prose_report.rs` tests and `src/native/prose/` golden tests;
  keep `just docs-check` green. New behavior ships behind bound-album gating so
  unbound notes render exactly as today.

## 8. What I would not do

- Do not auto-create beats from stub sections. Stubs are a prose fact ("nothing
  written yet"), not a triage decision. Creating `seed` beats for every stub
  would flood the album with 11+ unasked records on this very post.
- Do not put heading generation into `bob albums sync` or format-on-save. Both
  run unattended; owned-prose violations must be interactive and explicit.
- Do not add a back-pointer key on the prose note, a second section tree, or a
  `placed:` date (dated notes + git already answer "when"). Each was rejected in
  the cited decisions/final reports for concrete drift or ownership reasons.

## 9. Bottom line

Build it, but build **A phased as above, not a blind merge + auto-sync**: Phase 0
ticks + album link (days, no risk), Phase 1 joint spine (kills the duplication in
the screenshot while preserving writers), Phase 2 previewed `bob prose align`
with a `gB` sheet (the "incredibly easy, few keypresses" payoff without breaking
`prose-albums-bind-one-authored-note`). The task's core complaint is valid; its
proposed mechanism needs the three-layer split, the four-state coverage model,
and the preview-not-sync guarantee to be safe.

