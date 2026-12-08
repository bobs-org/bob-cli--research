# Hiding `#hide` note bullets from tracks and reading editions

> **Research query:** How should Bob hide note bullets containing the `#hide` tag when
> rendering note bullets in tracks and/or ref notes (and ref PDFs), with those surfaces
> indicating how many bullets were hidden and a new `bob ref create -H|--show-hidden`
> option restoring today's behavior? Lead an intuitive, reliable, and beautiful design,
> critique the plan (is it a good idea, or is a different approach better?), call out any
> justified requirement changes, and end with a recommended solution.

![Infographic: hide the scaffolding, keep the source. Evidence for building (73 of 74 zettel records already tagged, 36% fewer words across the album's tracks), one tag hides one subtree, quiet hidden-note counts on stored tracks, PDF editions, and reference notes, reveal on demand with bob ref create -U, and the complete change to ship](hide_tag_reading_surfaces_infographic.png)

## Bottom line

**Verdict: [build it](#recommended-solution-for-the-planner).** All five researchers
independently reached the same verdict, and the evidence is unusually strong:

- **Bryan already asked for it.** `~/bob/bob.md:81` (`^hide-record-notes`) is a P1
  task scheduled 2026-12-12: *"Add support for a new tag that hides a note bullet from
  tracks."* His work log asks *"Is this really necessary?"* — the measurements below
  answer yes.
- **The data is already tagged.** 73 of 74 `sase_blog_zettel` records carry exactly one
  `#hide` Rec bullet (verified by the lead with a vault grep). A prior research pass
  (`research:202612/sase_blog_zettel_rec_note_pass/…`) wrote those tags *in
  anticipation of this feature*. Today the tag is inert on note bullets.
- **The payoff is measured** (cld): hiding removes **40% of the words** on
  `tracks/status/seed.md` (7,387 → 4,403), 36% of all track words in the album
  (21,460 → 13,774), and affects 16 of 21 tracks. Tracks are the essay read-through
  surface; the Rec trees are triage scaffolding, not prose.
- **Hiding beats deleting.** No bob writer deletes an existing bullet (cleanup would be
  73 hand edits), and the Rec rationale is provenance worth keeping beside each record.

The shape every report converged on: **a per-bullet `#hide` tag is a compiled-view
filter.** The source note keeps every bullet; Bob's *projections* of that note (stored
album tracks and `bob ref create` reading editions/PDFs) [drop tagged
subtrees](#the-consolidated-rule) and [say how many they
dropped](#where-the-counts-appear). This matches Bob's existing closed-task pattern:
omit, count, restore with a flag.

## Rejected alternatives

Unanimous across reports:

- Obsidian `%%…%%` comments (hide the notes from Bryan too, and kill the
  Linked-mentions workflow visible in the screenshot).
- A new tag (`#triage`/`#private` — the data is already tagged `#hide`, and no writer
  retags).
- A dedicated `## Triage` section (forces moving 73 notes; per-album config instead of
  an authoring gesture).
- Status-gated hiding (magic).
- CSS/plugin-only hiding (violates `decisions:album-tracks-are-stored-projections` —
  stored pages must be clean in Source mode, GitHub, mobile, and PDF).
- Folding this into `-C/--closed` (two different restore intents that must
  compose).

## Required requirement changes

1. **The short flag cannot be `-H`.** `bob ref create -H, --html <FILE>` already
   replays a browser-saved page (`src/native/highlights_ref/create.rs:516`), and
   `cli_rules.md` forbids hard renames. All five reports found this independently.
   **Recommended: `-U, --show-hidden`** — uppercase matches the existing Vault-notes
   family (`-C/--closed`, `-M/--plain`, `-S/--section`), and the letter reads as
   "Unhide"/"unrestricted" (`fd`/`rg` precedent). Long-only (mus) is ruled out:
   `cli_rules.md` requires a short alias for every public long option. `-u` (cdx, cld)
   is an acceptable fallback if Bryan prefers lowercase; both letters are free.
2. **"Ref notes indicate the count" means a property, not body text.** A Reference
   Note's body never renders the source's note bullets (it is frontmatter, H1, the
   reading-task embed, and `## Highlights`). The honest home is a **`hidden_notes: N`
   marker extra** on the PDF page-1 marker (after `return_links` in
   `MARKER_EXTRA_ORDER`, `stamp.rs:72`), registered as a standard field so scans
   project it into the ref note's frontmatter, where the Ref Card can paint it.
   Written only when `N > 0` and hiding applied; an `-f overwrite -U` re-create drops
   it cleanly.
3. **There is a live bug between the count and the PDF.** gem found, and the lead
   verified in `note_snapshot/note.lua` (~line 1080), that the `bob-omitted` masthead
   renders only inside `if is_meta_list(stats)`, and `is_meta_list` returns false for
   an **empty** `bob-stats` — which is always the case for Album, Track, Record,
   Ordinary, and Notebook PDFs. Separately, `album_projection.rs:635` assembles the
   omitted line **only for `EditionKind::Album`** (lead-verified). Fixing `note.lua`
   and extending the omitted slot to Track and Record editions is a **mandatory
   prerequisite**, or the requested PDF count will silently never print.
4. **Capture must learn the tag.** `bob capture` currently **refuses** `#hide` on a
   record note bullet (*"`#hide` is a task marker, and record notes take none outside
   field values"*, `capture_language/record.rs:1411`, lead-verified). Open `#hide` as a
   note-level tag on record (and notebook) note lines in the same change, or the tag
   can only ever be hand-edited or written via `bob records update -n` and will rot.
5. **Tasks never hide.** `#hide` on a `#task` line already means "out of review, lanes,
   and dashboards" and is often Bob-written (`bob projects sync` on `^prj`). The
   snapshot design comment is explicit: *"`#hide` never suppresses a row"*
   (`obsidian.rs:134`, `STRUCTURAL_TAGS`). This feature reverses that for **non-task
   note bullets only**; checkboxes and `#task` lines keep today's behavior exactly.
   One family meaning, documented once: *"`#hide` keeps a line in its note but out of
   Bob's derived views — review and lanes for a task, tracks and reading editions for
   a note."*
6. **Tracks always hide; no `bob albums sync` flag.** Stored tracks are deterministic
   one-writer projections. The reveal paths are the `↗` link to the source record and
   `bob ref create <track> -U` (editions re-project from source records, not stored
   track bytes, so `-U` works even after tracks are filtered). `-M/--plain` prints the
   stored page as written.

[The omission-count gate diagram](#figure-pdf-omission-count-gate) contrasts today's
path, where an empty `bob-stats` list blocks the `bob-omitted` masthead, with the
proposed `note.lua` fix that renders the count without that gate.

<div id="figure-pdf-omission-count-gate">

```mermaid
---
title: "Why can a PDF silently lose an omission count?"
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 18
    wrappingWidth: 180
---
flowchart TB
  subgraph FIX["Proposed fix: render independently"]
    B["`**Omitted text**<br/>Count already assembled`"]
    KEEP["`**PDF masthead**<br/>Count printed without stats`"]
    B -.->|"proposed: no stats gate"| KEEP
  end
  subgraph CURRENT["Current: stats control omission text"]
    A["`**Omitted text**<br/>Count already assembled`"]
    Q{{"`**Stats list nonempty?**`"}}
    SHOW["`**PDF masthead**<br/>Count printed`"]
    LOST["`**PDF masthead**<br/>Count silently lost`"]
    A -->|"render gate"| Q
    Q -->|"Yes"| SHOW
    Q -->|"No"| LOST
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class A,B,SHOW,KEEP focus
  class Q decision
  class LOST risk
  class B,KEEP proposed
  style CURRENT fill:none,stroke:#3B78C2
  style FIX fill:none,stroke:#3B78C2,stroke-dasharray:5 3
```

_Render omission counts independently of stats so an empty stats list cannot silently suppress the PDF masthead count._

</div>

## The consolidated rule

> A **hidden note** is a non-task list item whose own text carries the whole tag
> `#hide`. Bob keeps it in its note but leaves it — and everything nested under it —
> out of every compiled projection of that note, and says how many it left out.

- **Matching:** exact lowercase whole-token `#hide` with Obsidian/Tasks tag boundaries
  (reuse `projects::tags::tag_span` / the snapshot `match_tag` semantics — Bob already
  has at least six `#hide` matchers with different rules (cld); this feature must
  consolidate on one shared predicate, not add a seventh). `#hidden`, `#hide/x`,
  `#Hide` do not match (cdx's case-insensitive proposal is outvoted 4–1: every Bob
  `#hide` writer and `STRUCTURAL_TAGS` are deliberately exact-lowercase). Ignore the
  token inside inline code, fenced blocks, `\#hide` escapes, HTML/Obsidian comments,
  URLs, and link/wikilink targets.
- **Unit:** the tagged item's **entire indented subtree** (the screenshot's Rec parent
  takes its untagged `Why:`/`Where:`/`Fix:` children with it). Count **one per hidden
  root**, never per line; a tagged child under a hidden parent is not double-counted; a
  tagged child under a *visible* parent hides only that child's subtree and counts 1.
- **Never hidden:** checkboxes, `#task` lines, and task-anatomy-managed rows (reqs,
  drawers, managed links, wires, logs — `decisions:task-block-anatomy`). Headings and
  paragraphs containing the token are untouched in v1 (bullets are the unit Bob calls
  a note).
- **Emptied sections disappear:** a `## Notes` heading whose every bullet hid is
  dropped (run the filter **before** `strip_empty_notes_sections`, which currently
  runs first in `projected_member_body`, `track_render.rs:865`). This is load-bearing:
  hiding empties the Notes section of **45 of 74** zettels; a bare `#### Notes`
  heading is the ugly failure mode.
- **Scope, v1:** record bodies everywhere Bob projects them — stored album tracks plus
  `bob ref create` album/track/record editions. That covers all 73 live uses through
  one shared seam (`record_chrome` is already shared by `track_render.rs` and
  `note_snapshot/album.rs`). **Phase 2** extends the same predicate to ordinary,
  notebook, area, and project snapshots (AST pass over `Block::List` items using
  `ListItem.source`, next to the closed-task omission in `visibility.rs`). Never
  applied to web articles or external PDFs (`-u`/`-U` on those targets exits 2), and
  old already-created PDFs are never retrofitted (cdx: the count is a frozen fact of
  the edition that produced it).
- **Determinism:** pure function of source bytes; zero hidden notes ⇒ byte-identical
  output to today; the filter runs before edition **density** is computed
  (`member_density_for_edition`), so an all-hidden record compacts to a clean `Row`
  card instead of an empty-looking `Full` card (gem); filtered text feeds the PDF, the
  `-L` narration, the preserved `source.md`, and the code/link catalogs alike, so no
  hidden code block or link leaks into Copy Chips or catalogs
  (`decisions:code-copy-reads-render-time-catalog`,
  `decisions:reference-sources-are-preserved-write-once`).

![Where does #hide act, and where is the count shown?](hide_tag_reading_surfaces__final_assets/hide_pipeline.png)

Rendered size: 834.375 × 1036 px; fit scale: 78.2%. Mermaid CLI 12.0.0.

**Caption:** Each record body passes once through the shared hidden-note pass (tagged
subtrees dropped, roots counted, emptied Notes headings removed) before chrome
stripping; stored track pages always consume the filtered body, PDF editions consume it
unless `-U`, and every surface reports the same count.

## Where the counts appear

**The beauty spec.** Design principle (shared across reports): **silent where hidden, a
whisper where it matters.** One phrase everywhere — `1 hidden note` / `N hidden notes`
— always on a line that already exists and is already muted, always next to the door
that reveals the hidden content. Zero prints nothing, byte-identical to today.

### Stored track page

Always filtered.

- **Per-record:** one extra segment on the existing muted record meta line:
  `[[sase_blog_zettel/research_swarms|↗ Zettel]] · 🌱 Seed · Added 2026-12-03 · 1 hidden note`.
  Lead-verified safe: the Track Card finds the meta line positionally (first non-blank
  non-quote line with a `[[…]]` after a heading, `249zf0-track-card-header-region.js`)
  and a trailing plain-text segment is invisible to that logic while inheriting the
  muted `bob-track-card-record-meta` styling for free. The `↗` link at the start of
  the same line opens the record where the hidden notes live. Plain text, not a link
  (a second wikilink would duplicate the backlink entry).
- **Page total:** one segment on the `[!track]` tally line:
  `> [!track] 12 zettels · 2 hidden notes`. Lead-verified: the header recognizer's
  fragment regex (`/^(?:[^\s\d]\S* )?\d+(?: \S.*)?$/`,
  `trackHeaderParseTally`) **already accepts** `2 hidden notes`, so absorption cannot
  fail even before any plugin update. (cld's and grk's caution about the callout was
  overturned by reading the recognizer; gem's reading is correct.) A bob-plugins
  follow-up teaches the Track Card to style that fragment as a muted eye-off chip
  instead of a generic group chip.
- **Not in v1:** no new track frontmatter key (the key set is locked and
  plugin-coupled; the tally carries the fact), no body count lines. Optionally (1b), a
  `hidden_notes` field on `bob albums list|check` track items behind a capability, as
  the clean machine channel for a Track Card dek chip.

### PDF editions

Filtered unless `-U`.

- **Masthead:** the existing omitted slot, extended beyond Album editions:
  `2 hidden notes (-U restores)` joining `N legacy Source sections (-C restores) · …`,
  [after the `note.lua` fix](#figure-pdf-omission-count-gate). Hidden notes print
  first; the `(-U restores)` hint copies the `(-C restores)` precedent.
- **Per-record card:** the same `· 1 hidden note` meta segment; `serialize.rs` already
  emits `bob-record-meta` on both `Full` and `Row` cards, so an all-hidden record
  shows a sleek `Row` card that still says `· 1 hidden note` — no new LaTeX macro
  needed.
- **Dry-run / create summary:** `omitted: 2 hidden notes (-U restores) · …`; under
  `-U`, `hidden: 2 notes shown` so the run is self-describing.
- **With `-U`:** render exactly today's bytes. cld considered and rejected muting the
  revealed notes; whoever passes `-U` wants to *read* them, and byte-identity to
  today's output is the strongest regression guard. (gem's alternative — a quiet muted
  `hidden` cue on revealed bullets so they can be spotted — is a reasonable later
  option, not v1.)

### Reference note

`hidden_notes: N` frontmatter via the marker extra ([requirement change
2](#required-requirement-changes)). The Ref Card paints a quiet `N hidden notes`
readout when present (bob-plugins follow-up). An external `-o` PDF still prints the
masthead count even though it has no library note.

## Risks

- **The sweep cliff (release timing).** The moment this lands, the next nightly
  `bob albums sync` strips every Rec tree from the stored tracks that the remaining
  `sase_blog_zettel` triage reads. The prior rec-note-pass research already warned:
  ship after the sweeps finish, or accept that leftover triage happens on the source
  Record Cards (where the notes stay visible). This is a release decision, not a
  design fork — and bob-cli ships on the daily train, so merging the PR is shipping
  it.
- **Matcher drift.** Tracks filter Markdown strings; Phase-2 snapshots filter
  `ListItem` trees. One shared predicate (`line_hides_note_bullet`) used by both, plus
  a shared vector fixture file, is the reliability bar; two copy-pasted matchers will
  drift (Bob already has six `#hide` matchers that disagree).
- **Silent loss.** The classic hide-feature failure. Mitigated by counts at two levels
  (per record and per page/edition), reveal one step away (`↗` or `-U`), and an
  untouched source.
- **Track churn and classification.** First sync rewrites the 16 affected tracks once;
  second sync must be a byte-identical no-op. Keep `TRACK_VERSION = 1` — old signed
  pages classify `Stale` and regenerate; bumping the version would misclassify valid
  old pages as `Edited` (cdx).
- **Footnotes/anchors.** A link targeting a hidden bullet's `^id` degrades to the
  existing readable fallback; a footnote referenced only from a hidden note leaves an
  orphan definition on track pages (rare; accept in v1).

## Test obligations for the planner

1. Shared vectors (cld's H1–H13 table in the cld report is the canonical list): the
   live Rec shape, leading/mid/trailing tag, boundaries (`#hidden`, `#hide/x`,
   `#Hide`), code span/fence/escape/link-target negatives, tagged child under visible
   parent, tagged child under hidden parent (count once), checkbox/`#task` negatives,
   ordered items, all-hidden Notes section drops its heading.
2. Track goldens: mixed notes; all-hidden; singular/plural; no-`#hide` member
   byte-identical; second sync no-op; proptest that output lines are a subsequence of
   input lines and zero tags is the identity.
3. Edition tests: density downgrade, masthead on Album *and* Track *and* Record kinds,
   `note.lua` renders `bob-omitted` with empty `bob-stats` (the bug fix, against a
   real pandoc run), coverage check unaffected, `-S` composes (count what the reader
   would otherwise have seen, post-section-filter).
4. **The strongest single test:** `bob ref create X -U` produces projected Markdown
   byte-identical to today's output for any input.
5. CLI: `-U -M` exits 2; `-U` with URL/collection targets exits 2; `-H saved.html`
   regression-guarded; help lists `-U` under Vault notes, alphabetically.
6. Marker/scan: `hidden_notes` stamps only when `N > 0`, projects into frontmatter,
   survives scan, disappears on `-f overwrite -U`.
7. Capture: record/notebook note line with trailing `#hide` accepted; other `#TYPE`
   markers still refused.
8. Docs gates: `just docs-gen`, `just docs-check`.

## Open questions with recommended defaults

| # | Question | Recommended default |
| --- | --- | --- |
| Q1 | Short flag spelling? | **`-U, --show-hidden`** (uppercase Vault-notes family; `-H` is `--html`). `-u` acceptable if Bryan prefers. |
| Q2 | `-U` vs `-M/--plain`? | **Conflict, exit 2** (4 of 5 reports): `-M` prints stored bytes, which no longer contain the notes; the combo would promise what it cannot deliver. |
| Q3 | `-U` output styling? | **Byte-identical to today** — no muted pill on revealed notes (v1). |
| Q4 | Case-insensitive matching? | **No.** Exact lowercase, matching every existing Bob `#hide` writer. |
| Q5 | Count nested lines? | **No.** Count hidden roots (subtrees). |
| Q6 | Where does the stored-track count live? | **`[!track]` tally segment + per-record meta-line segment** (both lead-verified plugin-safe). No frontmatter key, no body lines. |
| Q7 | `bob albums sync --show-hidden`? | **No.** Tracks always hide; `-U` on a track target re-projects from sources. |
| Q8 | Ref-note indication? | **`hidden_notes: N` marker extra → frontmatter property**, written only when `N > 0` and hiding applied. |
| Q9 | Open capture's `#hide` refusal in the same PR? | **Yes** (note-level tag on record/notebook note lines only; other `#TYPE` markers stay refused). cld's `%h` capture directive is a Phase-3 nicety. |
| Q10 | Hide in other snapshot kinds (ordinary/notebook/area/project)? | **[Phase 2](#the-consolidated-rule)**, same predicate, task-anatomy-aware, with a `hidden_note_holds_task` guard keeping any note subtree containing a real task visible. Docs scope v1 to records explicitly. |
| Q11 | Source-note ergonomics in Obsidian? | **Follow-up, not v1:** extend the task eye-off pill to note bullets with tooltip *"hidden from tracks and reading editions"*; never fold/conceal on the authoring surface. |
| Q12 | Breaking-change marker? | **Not a `!` break:** additive flag; track/edition bytes are projections, not CLI/JSON contracts. No `Cargo.toml`/`CHANGELOG.md` edits — the daily train owns releases. |
| Q13 | Release timing vs. zettel triage? | **Coordinate:** merge after the [remaining `sase_blog_zettel` sweeps](#risks), or consciously accept the overnight hide (triage then continues on Record Cards). |
| Q14 | Memory updates after acceptance? | **Yes, via `/sase_memory_write`:** a new decision record (*hidden notes stay out of compiled projections* — claim, rejected alternatives, cost, reopens-when) and a Display paragraph on `glossary:note-bullet`. |

## Recommended solution for the planner

Ship one bob-cli change: a shared **hidden-note pass** (`strip_hidden_note_bullets` on
one whole-token `#hide` predicate; subtree drop; root count; never tasks) applied to
every record body before empty-Notes stripping, `record_chrome`, and edition density —
so **stored album tracks always hide** (count as a `[!track]` tally segment and a
`· N hidden note(s)` record-meta segment) and **`bob ref create` album/track/record
editions hide by default** (count on card meta, the masthead omitted slot —
after fixing the `note.lua` empty-`bob-stats` bug and extending omitted beyond Album
editions — the dry-run line, and a `hidden_notes: N` marker extra that projects into
the reference note). Add [**`-U, --show-hidden`**](#required-requirement-changes)
(conflicts with `-M`, composes with `-C`, Vault-notes help section) restoring today's
bytes exactly, and open capture's refusal so `#hide` can be typed on record/notebook
note lines. Hold ordinary-snapshot coverage, the Track/Ref Card chips, and
authoring-surface polish as explicit follow-ups. After acceptance, record the decision
and the glossary addition through the memory-write skill.

## About this report

> **Request, as the lead restated it:** Hide note bullets carrying the `#hide` tag when
> rendering note bullets into tracks and/or ref notes (and ref PDFs). Those surfaces
> should say how many bullets were hidden. `bob ref create` gets `-H|--show-hidden` to
> restore today's behavior. Lead the design; critique the plan; adjust requirements
> where justified; end with a recommended solution.

**Lead researcher consolidation** of five independent reports (`cdx`, `cld`, `grk`,
`mus`, `gem`), 2026-12-08, plus the lead's own verification against bob-cli
`982ae298`, the bob-plugins linked checkout, the live vault, and audited SASE memory.
Sibling reports: `hide_tag_reading_surfaces__{cdx,cld,grk,mus,gem}.md` in this
directory.

## Sources

- Sibling reports in this directory: `__cdx` (visibility contract, provenance
  freezing, acceptance matrix), `__cld` (vault measurements, meta-line placement,
  marker extra, vectors, phased plan), `__grk` (capture refusal, sweep cliff, plugin
  tooltips, implementation seams), `__mus` (STRUCTURAL_TAGS reversal, `match_tag`
  reuse, catalog implications), `__gem` (note.lua bug, density/Row compaction,
  recognizer regex, ref-note field path).
- Lead verification on bob-cli `982ae298`:
  `src/native/highlights_ref/create.rs` (short-flag inventory; `-H/--html`),
  `note_snapshot/note.lua` (~1080, `is_meta_list` gate — bug confirmed),
  `note_snapshot/album_projection.rs:635` (omitted gated to Album),
  `note_snapshot/obsidian.rs:130-138` (`STRUCTURAL_TAGS`, "never suppresses a row"),
  `capture_language/record.rs:1411` (record-note marker refusal),
  `albums/track_render.rs:38,865` (`TRACK_VERSION`, `projected_member_body` ordering),
  `highlights_ref/stamp.rs:72` (`MARKER_EXTRA_ORDER`), `highlights_ref/mod.rs:273`
  (`COMMON_USER_FIELDS`).
- Lead verification on bob-plugins (linked checkout):
  `plugins/bob-ledger-tools/src/249zf0-track-card-header-region.js` (tally fragment
  regex accepts `N hidden notes`; positional meta-line detection),
  `249ze-track-card-model.js` (managed keys).
- Vault: `~/bob/sase_blog_zettel/*.md` (73/74 tagged, lead-corroborated),
  `~/bob/bob.md:81` (`^hide-record-notes`, P1, scheduled 2026-12-12), screenshot
  `~/tmp/screenshots/20261208_105531.png`.
- Memory (audited): `roster:decisions`;
  `glossary:{note-bullet,album-track,album-subtrack,reference-note,ref-card,annotation-section,task-drawer}`;
  `cli_rules.md`. Governing decisions: `decisions:album-tracks-are-stored-projections`,
  `decisions:task-block-anatomy`,
  `decisions:reference-sources-are-preserved-write-once`,
  `decisions:code-copy-reads-render-time-catalog`,
  `decisions:recurring-occurrences-walk-when-due`,
  `decisions:bob-cli-releases-ride-a-daily-train` (core gotcha).
- Prior research: `research:202612/sase_blog_zettel_rec_note_pass/…` (tags
  pre-written; capture refusal; hide-after-sweeps warning).
