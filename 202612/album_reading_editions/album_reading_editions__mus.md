# Album notes → excellent ref PDFs: design research

Researcher: mus · 2026-12-03
Task: `^fix-ref-album-notes` in `~/bob/bob.md` — “Fix how `bob ref create` renders album notes”
Subtasks: (1) all records generate beautifully in the PDF, (2) re-generate `sase_blog#^ref-sase-blog-zettel-261203`.

This report answers: is the task a good idea, how to implement it intuitively,
reliably, and beautifully, what to change about the requirements, and what I
recommend.

## TL;DR recommendation

Yes, do it — but narrow it to one well-defined behavior: **a vault-note
snapshot of an album note becomes an album dossier PDF that contains every
record's readable content, grouped and ordered exactly like the `[!records]`
index, with the index itself demoted to a table of contents**.

Concretely:

1. Detect album notes in the snapshot classifier (frontmatter `type:
   "[[album]]"`), reusing the existing album/record inventory (`bob albums
   list -f json` order: `index_group_by` headings, `title_order` members,
   needs-group last).
2. Keep the album masthead + intro Content as-is. Replace the link-only
   `[!records]` callout body with full record sections: one bookmarked
   heading per record (H2 under an H1 group heading), each rendering title +
   status chip + field grid + claim + `## Notes` bullets. Strip walk lines
   (`‹ ↑ ›`) and legacy `## Source` provenance blocks. Keep images, code
   fences (so `bob ref code` keeps working), links (so `bob ref links` and
   return pills keep working), and dated-note bullets.
3. No new flags for v1. `bob ref create <album>` just works with existing
   `-N/-T/-P/-S/-C/-M/-L/-f` semantics (see §5 for the three small semantic
   notes). Add group/record filtering only as a fast follow if the 107-record
   `eat` dossier proves too long in practice.
4. Re-generate the sase-blog zettel with `bob ref create sase_blog_zettel -f
   overwrite -P sase_blog -b ~/bob` (same stem/id/task preserved).

The rest of this note is the evidence and the reasons.

## 1. What happens today (observed, not inferred)

I ran read-only probes against the live vault (`-b ~/bob`, dry runs only, no
writes):

- `bob ref create sase_blog_zettel -d -P sase_blog -b ~/bob -N
  tmp_album_probe_261203` reports:
  `sections: Content · Records`, `tasks: 0 shown (none)`, `links: 36
  resolved · 0 unresolved`, `embeds: 0 transclusions`.
- The preserved render input at
  `.bob/ref-sources/notes/sase_blog_zettel_261203--8b25f7e43bdf/source.md`
  contains exactly two sections: `# Content` (one paragraph) and `# Records`
  (a `::: {.callout kind="records" ...}` with 35 link rows grouped by
  `section`, each row `Title — 🌱 Seed · <claim>`).
- `strings` on `lib/notes/sase_blog_zettel_261203.pdf` confirms the PDF is
  that index: 35 `obsidian://open?...sase_blog_zettel%2F<stem>.md` link
  annotations, one per record, plus the `.base` link. No record `## Notes`
  text is in the PDF because it was never in `projected.md`.
- The filed note `ref/notes/sase_blog_zettel_261203.md` is therefore an empty
  reading shell: title + `![[sase_blog#^ref-sase-blog-zettel-261203]]` + empty
  `<!-- highlights -->` block.

Root cause in code (read, not guessed):

- `src/native/highlights_ref/note_snapshot/classify.rs` classifies every
  vault note as `Ordinary | Area | Project | TerminalProject`. Albums fall
  through to `Ordinary` (`classify_note_kind` has no album branch).
- `plan.rs:plan_snapshot` maps those four kinds to `source_kind`
  `note|area|project`. There is no album branch.
- `bob.rs:rewrite_projects_catalogs` filters `Projects` catalogs for the PDF
  (keep open rows, drop closed, omit empty). There is no equivalent for
  `[!records]` / `[!albums]` callouts — they pass through verbatim as a link
  list.
- So an album snapshot is byte-for-byte its intro plus its machine-owned
  index. The records themselves are never opened.

That is why the current PDF “works” (builds, links resolve, glyphs covered)
but reads terribly: it is a catalog, not a document. For `sase_blog_zettel`
(35 zettels, most with 1–2 `## Notes` bullets like “With a different name
than SASE?” or dated design notes) the substance is 100% missing. For `eat`
(107 restaurants), `movies` (13), `podcasts` (15), the omitted substance is
fields beyond the 3 facets plus `## Notes`.

## 2. Governing decisions (read before recommending)

Via `sase memory read roster:decisions` + batched strand reads:

- `decisions:reference-sources-are-preserved-write-once` — preserve exact
  render-input Markdown in `.bob/ref-sources/<type>/<stem>--<hash>/source.md`
  plus render-time `code.json`; write-once, content-addressed, note-local
  `source_markdown` pointer. Any album dossier must keep this: the expanded
  dossier Markdown is the preserved source, the code/link catalogs derive
  from it, old stores stay as history.
- `decisions:code-copy-reads-render-time-catalog` — capture code/Mermaid at
  pandoc render time, serve via `bob ref code`, never parse the PDF text
  layer. Record bodies with fences must flow through the same render so copy
  stays exact. Eating the `## Source` provenance fences into the dossier
  would pollute this catalog with legacy Zorg lines — another reason to omit
  `## Source`.
- `decisions:open-pdf-writes-are-coordinated` — Highlights PDF marker writes
  go through bounded `.forMerging` coordination. Dossier PDFs are ordinary
  library PDFs; no new write path is needed or allowed.
- `decisions:references-are-ingested-at-birth` — creating host files under
  `bob_sync.lock → scan.lock`, one scoped commit, push. Album dossiers reuse
  this; no new ingest path.
- `decisions:reference-ids-follow-file-stems` + `reference-renames-keep-identity`
  — `id` equals note stem (`_N` only for collisions). The re-generate step
  must use `-f overwrite` (keeps stem/id/task, moves prose to
  `ref_history/`), not a new `-N` (which would fork a `__v2` family).
- `decisions:bob-cli-releases-ride-a-daily-train` (gotcha) — no version or
  changelog edits in the fix; mark CLI/JSON breaks with `!` (the dossier
  changes `projected.md` shape and therefore the preserved source bytes, but
  not the JSON envelope — no `!` needed unless `-S` semantics change).

Glossary used: `glossary:album-note`, `glossary:album-card`,
`glossary:reference-note`, `glossary:ref-card` (one batched read). Albums own
one record schema + folder; refs are external-material notes with a reading
task; the dossier keeps that separation (album stays the vault source of
truth, ref stays the frozen reading snapshot).

## 3. Is “render all records beautifully” a good idea?

Yes, with one scope correction.

**Why it is right.** The user's mental model is already “album → reading
packet”: `bob ref create URL1 URL2 …` already merges 2–20 web articles into
one reference/PDF “for material you'll read as one unit.” An album is the
vault-native version of that packet (35 zettels = one blog-post packet; 107
restaurants = one town packet). The index-only PDF breaks that model — it is
a map with no territory. Expanding records fixes the model without a new
command.

**The legitimate worry — length.** A full `eat` dossier is ~100+ pages
(107 records × ~½–1 page with Notes/Source). That is fine for XeLaTeX (the
snapshot pipeline already handles long docs; profile tests cover 8+ page
docs) but heavy for Highlights reading. The answer is not to keep the
index-only PDF; it is to keep the dossier complete by default and add
subset selection only if real reading proves it necessary. The existing `-S`
section filter already selects projected sections — groups are sections, so
`-S` composes naturally (see §5). Do not pre-build `--status`, `--group`,
or per-record flags for v1; every new flag is a permanent CLI surface under
`cli_rules.md` (short alias, alphabetical, excellent help) and needs
`just docs-gen` + `docs-check`.

**What I would not do:**

- *One ref per record.* 35–107 new refs for one album pollutes `ref list`,
  forks reading tasks, and duplicates parents. The album is read as one unit;
  keep one reading task (the existing dossier note already has exactly one
  `^ref-sase-blog-zettel-261203` task — correct).
- *A new `bob albums export` + manual `bob ref create file.pdf` two-step.*
  Two commands where one suffices, plus a detached PDF that loses
  `source_note` provenance and the album→ref parent chain. The snapshot route
  already records `source_note: [[sase_blog_zettel]]` — keep it.
- *Render `## Source` provenance or walk lines.* `## Source` code fences
  (`- 250828 … LID::… ^z-…`) are migration archaeology, not reading content;
  including them doubles dossier length and pollutes the code-copy catalog.
  Walk lines (`‹ ↑ ›`) are navigation chrome for Obsidian, dead in print
  (`↑ SASE Blog Zettel` points at the album, not the PDF). Strip both,
  loudly (dry-run `omitted:` line already exists for closed tasks — extend it
  to `0 walk lines · N source blocks omitted` so the omission is visible, not
  silent).
- *Change the album index/catalog writers.* `bob albums sync` owns `[!records]`
  and `[!albums]` callouts byte-for-byte (`cabinets-absorb-catalogs-at-render-time`
  renders them at paint time). The dossier reads the inventory; it never
  writes the album. No sync changes.

## 4. What “beautiful” means here (concrete visual design)

Do not invent a new print template. Reuse the snapshot template that already
makes note snapshots clean (ragged right, no hyphenation,
`Ligatures=NoCommon`, Inter/InterDisplay + SourceSerif4 + JetBrainsMono +
NotoEmoji, code catalog, return-link pills, prose-tables-as-records) and apply
it to record sections. Beauty comes from structure, not a new font stack.

Proposed dossier outline (in `projected.md` order, therefore in PDF order):

1. **Masthead (existing).** Album emoji + title + one-line `summary:` dek +
   tally line (`35 zettels · 📫 2 inbox · 🌱 33 seed`) as today. Keep
   `bob-kicker: NOTE` vs a new `ALBUM` kicker? Recommend `ALBUM · <Label>`
   (e.g. `ALBUM · Zettel`) — one-line change in `plan.rs:source_kind`, gives
   Highlights/Refs clients a stable kind without a JSON break (additive
   string).
2. **Content (existing, unchanged).** Album intro prose + `## Notes` if any
   (`podcasts.md` has real `## Notes`; `sase_blog_zettel.md` has the
   `Track zettels…` line). This is the dossier's introduction.
3. **Records index → Contents.** Keep the grouped link list but retitle it
   as the dossier's contents page (it already has group headings + counts +
   facets). Each row links to its record heading via same-document `#` links,
   which the pipeline already upgrades to raised-letter tags + `↩ p. N`
   return pills. No behavior change, just keep it — it becomes genuinely
   useful once the targets exist below.
4. **One section per index group (new).** H1 per group in index order
   (`index_group_by` headings in declared YAML order, needs-group last; for
   `eat`, that is status groups with `index_by` location subgroups — render
   subgroups as H2, records as H3; for `sase_blog_zettel`, 8 section groups →
   8 H1s). Groups larger than 12 already subgroup in the index; mirror that
   in the dossier so the PDF outline matches the index the user knows.
5. **One card per record (new, the core).** Per record, in `title_order`:
   - H2/H3 heading: emoji-status + title (e.g. `🌱 AGENTS.md Files are Not
     Enough`), bookmarked for TOC/outline.
   - Field line: status chip + remaining fields as `key: value` definition
     mini-grid (wikilink display text, lists joined with `, `, numbers plain,
     empty omitted — same rules as `index_facets`, §records.md:99-107 — but
     *all* fields, not just 3 facets). `claim:` renders as a blockquote
     directly under the heading (it is the record's thesis; in `sase_blog_zettel`
     it is often the only substantive line).
   - `## Notes` bullets verbatim (dated notes keep dates; `eat` notes keep
     `LID::` and `%kelly` prose — they are the review content). Nested
     bullets, images (existing 1600px downscale + SVG placeholder rules),
     fences, and tables flow through the existing asset/code/table passes.
   - Omit: walk line, `## Source` block, frontmatter. (Rationale §3.)
6. **Back matter (existing).** Highlights `<!-- -->` block, footer
   `Source: <stem> · <date>`, page-1 scan marker, `.bob` source + code/link
   catalogs. No change.

Why this is beautiful without being novel: the group/record headings give
Highlights a real outline (today: 2 entries `Content · Records`; after: 2 +
8 groups + 35 records = navigable); the claim-blockquote + field-grid gives
every record the same scannable rhythm as the existing Projects-catalog chips
(`scheduled`/`blocked`/`needs ^prj`) and prose-record tables; return pills
make the index↔record loop closable on paper.

Length sanity: `sase_blog_zettel` dossier ≈ 35 records × ~⅓ page ≈ 12–15
pages + 2 pages index/intro. `eat` ≈ 107 × ~½ page ≈ 50–60 pages. Both are
well within the snapshot pipeline's tested range.

## 5. Intuitive + reliable CLI semantics (v1: no new flags)

`cli_rules.md` says: excellent `-h`, alphabetical options with short aliases,
no hard renames, never add under `bob capture`. The dossier needs none of
that because it reuses the vault-note route:

| Input | V1 behavior (recommend) |
| --- | --- |
| `bob ref create sase_blog_zettel` | Dossier PDF + note + reading task, parent defaults to album's `parent:` chain (`sase_blog`), name `<stem>_YYMMDD`, title `<Title> · <date>` — identical to today. |
| `-S/--section` | Selects projected sections. After the change, groups *are* sections, so `-S intro -S memory` yields a subset dossier. Document this; no code change beyond ensuring group headings are real sections. |
| `-C/--closed` | Records have no tasks; `-C` is a no-op with a `warning: -C has no effect on album dossiers` (not an error — keeps scripts composable). |
| `-M/--plain` | Existing escape hatch: original Markdown through the legacy renderer. Keep byte-identical; album dossiers only change the default (projected) route. |
| `-L/--listen`, `--audio` | Unchanged: `{target}` is the dossier `projected.md`, as for other vault notes. |
| `-f` / `-f overwrite` | Unchanged: bare `-f` rereads as `<stem>__vN`; `-f overwrite` replaces in place. The sase-blog re-generate is an overwrite (see §7). |
| `-d/--dry-run` | Must show `records: N shown · M groups · K source blocks omitted · L walk lines omitted` alongside existing `tasks:/omitted:/links:/glyphs:` lines. This is the reliability contract made visible. |

Reliability rules the implementation must honor (all exist today, just
extended to records):

- **Snapshot from one coherent inventory.** Reuse the `bob albums` record
  inventory (schema-validated stems, `title_order`, group order), not a fresh
  folder walk, so the dossier matches the index the user sees in Obsidian.
  Broken/missing records behave like broken index rows: warn
  (`album_index_damaged`-family), skip the record section, continue the
  dossier, exit 1 — never treat an unreadable folder as empty (§records.md).
- **Transclusion, not concatenation.** Each record body goes through the same
  `project_obsidian_syntax → project_snapshot → serialize` passes as the host
  note (callout filtering, chip conversion, image staging, `bob-tables`,
  code-catalog, return-links). Do not string-concatenate raw Markdown; that
  would fork the parser and break `decisions:code-copy-reads-render-time-catalog`.
  Practically: build one synthetic section per record from its parsed syntax
  tree, then serialize once — the same way `-S` selection already splices
  sections in `plan.rs`.
- **Omit loudly.** Walk lines and `## Source` blocks are omitted *with counts*
  in dry-run and in `bob-omitted` frontmatter, mirroring how closed tasks are
  counted today. Silent omission is the failure mode to avoid.
- **Preserve write-once.** The dossier `projected.md` bytes are the preserved
  `source.md`; digest mismatch refuses replacement per
  `reference-sources-are-preserved-write-once`. Overwrite keeps the same
  `source_markdown` pointer family (new hash dir, old kept as history).
- **Glyphs + links gates unchanged.** `glyphs: all covered` and link
  resolution must pass over record bodies too (record claims contain backticks,
  `→`, emoji — the existing `fonts::GlyphCoverage` pass already handles this
  for snapshots; records add no new font needs).
- **Performance budget.** Dry-run stays pandoc-free (inventory + projection
  summary only). Real render runs pandoc+xelatex once over the concatenated
  dossier, not once per record. Gate: `eat` dossier must render on athena in
  the existing `bob ref create` timeout; if not, land `-S` group selection
  first and document “render the group you need” rather than blocking v1.

## 6. Plan critique and requirement adjustments

The `^fix-ref-album-notes` task as written (“all records generate beautifully”
+ “re-generate the zettel”) is directionally right but under-specified in
exactly the ways that cause ugly PDFs. I would adjust it thus (each is a
deviation to confirm, not a silent reinterpretation):

1. **CHANGE: define “all records” as “all records in index order, full Notes +
   all fields, no Source/walk”.** The task text does not say what “beautifully”
   includes. Without this line, an implementer could satisfy “all records” by
   enlarging the index font. State the dossier contract explicitly (see §4–5).
2. **CHANGE: keep the index as Contents; do not delete it.** A plausible
   reading of “fix rendering” is “replace the ugly index with record cards.”
   Deleting the index destroys in-PDF navigation. Keep it as the contents page
   (it is already grouped, counted, and linked).
3. **ADD: dry-run/record-count contract.** Require `records: N shown · M
   groups` + omission counts in dry-run and `bob-omitted`. Without this the
   feature is untestable (“did my Notes make it in?”).
4. **ADD: docs + tests, not just code.** Per `docs.md`: behavior change →
   update `docs/highlights-create.md` (vault-note targets: album dossier
   subsection) + `docs/records.md` (snapshot rendering pointer) via
   `just docs-gen`/`docs-check`; per repo convention add golden
   `*.projected.md` fixtures for one small album (2 groups × 2 records, with
   Notes/Source/walk/image/table/code cases) and one `eat`-shaped grouping
   case. The task lists no tests — add them.
5. **DEFER: no new CLI flags, no per-record refs, no album-list PDFs.** If
   Bryan wants “render only 🌱 seed” or “one PDF per group,” that is a
   follow-up (`-S` already covers groups; a `--status` filter would be new
   surface). Do not bundle it into the fix.
6. **CONFIRM: re-generate means `-f overwrite`, not a new dated snapshot.**
   A new-day snapshot would fork `sase_blog_zettel_261204` and leave the
   broken `261203` as the unread `ready` row with a `hint: earlier snapshot …
   still unread` warning. Overwrite keeps stem/id/task and moves authored
   prose to `ref_history/` per the recapture contract. (If Bryan actually
   wants history preserved as a separate reading, say so — then it is `-f`
   reread to `__v2`, not overwrite.)

Open question I could not resolve from the repo alone: whether `eat`-scale
dossiers should cap images at 1600px long-edge (current snapshot rule) or
downscale more aggressively for 100-page PDFs. I recommend keeping the rule
(consistency beats special-casing) and revisiting only if the `eat` render
proves slow.

## 7. Concrete implementation sketch (for the implementer)

Smallest change that satisfies §§4–5; no new crates, no new write paths:

- `classify.rs`: add `NoteKind::Album` (frontmatter `type: [[album]]`,
  same tolerant parsing as areas/projects). `SnapshotTarget::VaultNote`
  carries it; `source_kind` becomes `"album"`, kicker `ALBUM · <Label>`.
- New `note_snapshot/album.rs` (or extend `bob.rs` beside
  `rewrite_projects_catalogs`): `rewrite_records_callout(blocks, inventory)` —
  locate the `[!records]` callout, keep it as Contents, then append one
  synthetic H1-per-group + H2/H3-per-record section built from each record's
  parsed syntax (strip walk line = first body line matching the walk-line
  shape that `bob albums sync` owns; strip `## Source` + its fence; keep
  everything else). Order = inventory order. Damaged records → warning +
  skip.
- `plan.rs`: after `project_snapshot_from_syntax`, invoke the album rewrite
  when `note.kind == Album`; recompute `summary.sections`/`task_counts` (records
  add no tasks) and `warnings`; serialize once. `-S` filtering applies after
  expansion (groups are sections, so selection composes).
- `profile.rs`: no template change for v1 (existing masthead/Contents/return
  pills/code-catalog cover the dossier). Only verify `tables:`/`links:`
  summary lines count record bodies.
- `create.rs` help text: extend the `Vault notes:` paragraph with 3 lines:
  album dossiers, `-S` group selection, `-C` no-op warning. Regenerate docs
  (`just docs-gen`), update `highlights-create.md` + `records.md` cross-links.
- Tests: golden dossiers for (a) tiny album with groups/Notes/Source/walk,
  (b) empty album teaching line, (c) damaged record skip. Plus one CLI
  dry-run test asserting `records: N shown` line.
- Rollout: land behind no flag (default-route change, but the old output was
  unanimously agreed broken — index-only was never a designed reading
  surface), then `bob ref create sase_blog_zettel -f overwrite -P sase_blog`
  on the creating host (ingest-at-birth commit), verifying `source_markdown`
  pointer + `code.json` + reading task unchanged.

Estimated shape: ~300–500 lines Rust + fixtures + docs. No `Cargo.toml` /
`CHANGELOG.md` edits (daily train), no new dependencies (XeLaTeX/pandoc
already required), no vault writes beyond the single overwrite commit.

## 8. Evidence list (what I actually ran/read)

- `~/bob/bob.md:^fix-ref-album-notes` + `sase_blog.md:^ref-sase-blog-zettel-261203`
  (task + reading-task embed).
- `~/bob/sase_blog_zettel.md` (album def: `noun: zettel`, `walk_by/index_group_by:
  section`, 8 groups) + 35 `sase_blog_zettel/*.md` records (frontmatter
  `status/claim/section`, walk line, `## Notes`, no `## Source`) vs
  `~/bob/eat/*.md` records (richer fields + `## Notes` + `## Source` provenance
  fences) vs `movies`/`podcasts` albums.
- `docs/records.md` (album/record contract, index rules §§70–143), 
  `docs/highlights-create.md` (vault-note snapshot contract §§82–169,
  collections §§205+, recapture), `docs/ref.md` (library/index/identity).
- `sase memory read roster:decisions` (104 records) + batched
  `glossary:album-note/album-card/reference-note/ref-card` +
  `decisions:reference-sources-are-preserved-write-once`,
  `code-copy-reads-render-time-catalog`, `open-pdf-writes-are-coordinated`,
  `references-are-ingested-at-birth`, `reference-ids-follow-file-stems`;
  `cli_rules.md`, `docs.md`.
- Code: `highlights_ref/create.rs` (vault-note preflight/classify), 
  `note_snapshot/{classify,plan,transclusion,bob,profile,serialize}.rs`,
  `notebooks/snapshot.rs` (album declarations), `records/` + `albums/`
  inventory CLIs. Key negative findings: no `album` branch in
  `classify_note_kind`/`source_kind`, no `[!records]` rewrite beside
  `rewrite_projects_catalogs`, no TOC/numbering for snapshots (profile tests
  assert `--toc`/`--number-sections` absent).
- Live read-only probes: `bob ref create sase_blog_zettel -d …` (sections
  `Content · Records`, 36 links), preserved
  `.bob/ref-sources/notes/sase_blog_zettel_261203--…/source.md` (index-only),
  `strings lib/notes/sase_blog_zettel_261203.pdf` (35 record link annots, no
  Notes text).

## 9. Risks / what would reopen this

- If the `eat` dossier renders too slowly or reads poorly at 100 pages,
  revisit deferred filtering (`--status`/`--group` or per-group PDFs) — but
  ship the complete dossier first and measure.
- If `## Source` proves to be wanted in print (e.g. restaurant provenance for
  offline use), add it behind `-C` (today's “full logs” flag) rather than by
  default — keeps the default dossier clean and the code catalog clean.
- If a future renderer breaks the code-catalog↔PDF agreement
  (`decisions:code-copy-reads-render-time-catalog` reopen condition), record
  dossiers inherit the same break and fix — no album-specific fallback.

---

*Written for the `research:202612` swarm; sibling reports `__cdx/__cld/__grk/__gem` not consulted.*
