# Album notes as excellent ref PDFs

- **Researcher:** grk
- **Date:** 2026-12-03
- **Swarm suffix:** `__grk`
- **Question:** How should `bob ref create` turn album notes into excellent reference notes with visually appealing Highlights PDFs? Is the `^fix-ref-album-notes` plan a good idea, and what should change?
- **Peer reports:** not consulted (per swarm instructions).
- **Input material:** vault task `bob#^fix-ref-album-notes`; live album `sase_blog_zettel.md` plus 37 record notes; filed ref `ref/notes/sase_blog_zettel_261203.md`; PDF `lib/notes/sase_blog_zettel_261203.pdf` and write-once source `.bob/ref-sources/notes/sase_blog_zettel_261203--8b25f7e43bdf/source.md`; `bob albums list -f json` (7 albums, 251 records); note-snapshot pipeline `src/native/highlights_ref/note_snapshot/`; album registry `src/native/albums/{report,walk,grouping,create,index}.rs`; `docs/highlights-create.md`; `docs/records.md`; glossary Album Note, Album Card, Record Note, Record Card, Property Card, Ref Card, Reference Note, Cabinet, Walker Footer; decisions `cabinets-absorb-catalogs-at-render-time`, `code-copy-reads-render-time-catalog`, `reference-sources-are-preserved-write-once`, `open-pdf-writes-are-coordinated`, `references-are-ingested-at-birth`, `tree-notes-walk-sibling-rings`, `reference-renames-keep-identity`; prior research `research:202610/area_project_note_reading_pdfs/area_project_note_reading_pdfs.md` and the multi-URL collection packet in `docs/highlights-create.md`.

Figures rendered with mermaid-cli 12.0.0 under the Highlights PDF config (DejaVu Sans, `securityLevel: strict`).

| Figure | SVG size | Fit |
| --- | --- | --- |
| Today versus proposed | 612.3 × 872 px | 100% |
| Include and omit | 691.5 × 562 px | 94.4% |
| Packet reading order | 501.5 × 726 px | 100% |

## Bottom line

**Build it. The idea is right. The implied implementation — prettier-print the album note — is wrong.**

`bob ref create sase_blog_zettel` already ran the house-style note snapshot path (Source Serif 4 / Inter / JetBrains Mono, CID Type 0 Identity-H, Highlights-clean). The typesetter is not the gap. The projection is. Albums classify as `NoteKind::Ordinary`, the masthead kicker is hardcoded `NOTE`, and the stored `[!records]` callout is serialized as Obsidian wikilinks. Record files are never opened. Fourteen of thirty-seven zettels have a `## Notes` body that does not exist in the PDF. Page 1 of the filed reading is the generated capture-teaching line and a nearly blank page.

**Recommended solution in one paragraph:** Give note snapshots two new species, **Album** and **Record**, on the existing XeLaTeX note profile. Assemble members from the album registry (`project_album_from_folder` / `project_walk`), never from the stored `[!records]` bytes. Print a masthead (kicker `ALBUM`, emoji, summary dek, live group chips), skip chrome (teaching intro, walk rails, schema, Source import dumps, the stored records callout), emit a contents list of internal PDF destinations, then packed record cards in walk order under group headings. Compact cards for title/claim/chips; expanded cards when `## Notes` has bullets. A single record target prints one `RECORD` card. Recapture the named zettel with `--force=overwrite`. Do not switch the typesetter, do not print through Chromium, do not mint one ref per record, and do not rewrite vault catalogs.

## Critique of the plan

The plan as stated: fix how `bob ref create` renders album notes; make every record generate beautifully in that PDF; re-generate `[[sase_blog#^ref-sase-blog-zettel-261203]]`. Lead a design that is intuitive, reliable, and beautiful.

**The product idea is good.** Bryan already reads in Highlights, annotates there, listens with `-L`, and files a reading task on the parent project. The zettel album is the SASE-blog outline: one claim per record, in his voice, grouped by post section. A dated packet of those claims-plus-notes is exactly the object `bob ref create` exists to mint. Keeping the command, the `notes` library folder, intake-at-birth, and the write-once source store is the right contract (`decisions:references-are-ingested-at-birth`, `decisions:reference-sources-are-preserved-write-once`).

**Restyling today's dump cannot succeed.** The filed PDF is a faithful print of the *index*, which is the wrong document.

![Today's album snapshot, page 1: NOTE kicker, teaching line, almost empty](album_notes_as_ref_pdfs__grk_assets/today_page1.png)

*Today's page 1. The house masthead is already beautiful. The body is the generated capture intro, then whitespace. Records have not started.*

![Today's album snapshot, page 2: records callout as a linked catalog](album_notes_as_ref_pdfs__grk_assets/today_page2.png)

*Today's page 2. A `[!records]` callout with Obsidian links and status chips. No record body, no `## Notes`, no PDF destinations into cards. The footer collides with the last row.*

That is the same class of failure the October area/project research named: a working file wearing a typesetting costume. For albums the working file is a Bob-owned catalog (`glossary:album-card`, `decisions:cabinets-absorb-catalogs-at-render-time`). Cabinets hide that catalog in Live Preview; the PDF currently *is* that catalog.

**`[!projects]` is the wrong analog.** Area/project snapshots rewrite `[!projects]` into a compact linked block of open children and drop the Closed group (`note_snapshot/bob.rs`). That is correct for subprojects: the children are *other working notes*, and inlining them would recurse the vault. Album records *are* the reading material. Treating `[!records]` like `[!projects]` would ship a prettier index and still drop the fourteen zettel notes.

**The right analog is a multi-URL collection packet, with one density change.** Several web URLs become one reference, one PDF, a linked contents list, and member bodies in argument order (`docs/highlights-create.md`, `MAX_COLLECTION_URLS = 20`). Album records are the same shape of membership. They are short, so they pack as cards instead of starting every member on a fresh page. Eat has 107 restaurants; one-page-per-record would be unreadable.

**Do not transclude the wikilinks in the stored callout.** Today's transclusion expands `![[embed]]` one level. Catalog rows are `[[record|title]]`, so they stay links. Expanding those links from the callout would still (1) follow a possibly stale catalog, (2) pull walk rails and `## Source` dumps into the PDF, and (3) hit `MAX_TRANSCLUSION_BYTES = 64 KiB` / `MAX_TRANSCLUSION_LINES = 1500` on the wrong unit. Membership belongs to the registry; each record gets its own card projector.

![Today the snapshot prints the index; the proposal assembles registry members into cards](album_notes_as_ref_pdfs__grk_assets/today_vs_proposed.png)

*Today classifies the album as an ordinary note and prints the records callout. The proposal classifies Album, loads folder members from the registry, and emits contents plus record cards.*

I would take this species-plus-registry approach rather than a heavier one (Chromium print of the Record Card, a Typst rewrite of the note profile, N separate refs, rewriting vault embeds to `![[record]]`, or shipping a kicker-only classify change).

## Requirement adjustments explicitly called out

These preserve the request. Each one is a change to the prompt as written.

**ADJ-1 — The reading object is the album's records, not the album note's body.** "Fix how album notes render" names the *target*. The PDF body is the walk-ordered member set. The album note supplies title, emoji, summary, grouping, and optional authored notes.

**ADJ-2 — Source of truth is the registry, not `[!records]`.** The filed source.md still says `35 zettels · 📫 2 inbox · 🌱 33 seed` while the live album lists 37 files and the live callout says 37 / 2 / 35. Printing the stored callout reprints a catalog that can lag `albums sync`. Load members through `project_album_from_folder` / `project_walk`. Leave the stored callout byte-for-byte (`decisions:cabinets-absorb-catalogs-at-render-time`).

**ADJ-3 — Group the PDF by `walk_by`, not by the status tally and not by `index_group_by`.** Walk is how Bryan already reads the album (`glossary:record-note`, `]n` finishing a group before the next). Zettel sets both keys to `section`, so the booklet follows the blog outline. Eat sets `walk_by: category` while the auto-picked chip field is `status`; the restaurant packet should be Coffee, Breakfast, Pizza — not To-try / Liked. Albums with no `walk_by` (movies, tv) print a flat title-ordered stream.

**ADJ-4 — Omit chrome. Print authored fields and `## Notes`.** Walk rails, the generated intro from `render_intro`, the `[!records]` heading and callout, the `record:` schema, and `## Source` zorg/import dumps do not belong in a reading packet. The grouping field is owned by the group heading and is not repeated as a chip.

![Chrome is omitted; authored body prints, and the grouping field is owned by the group heading](album_notes_as_ref_pdfs__grk_assets/include_omit.png)

*Walk rails, teaching lines, the stored records callout, and Source dumps are chrome. Remaining authored fields print as chips unless they are the grouping field.*

**ADJ-5 — Two densities, one projector.** Compact card: title, optional claim/dek, chips. Expanded card: the same plus `## Notes` bullets (keep dated-note timestamps). Auto-choose from whether notes exist. Do not add `--cards=` flags.

**ADJ-6 — Pack short cards; new page per walk group; never one record per page.** Collection packets start each article on a fresh page because articles are long. Zettel claims and restaurant rows are short. `needspace` so a card header does not orphan at the bottom of a page. `\clearpage` before each walk group after the first. Eat at 107 packed cards is in scope.

**ADJ-7 — Recapture the named ref with `--force=overwrite`, not bare `-f`.** Bare `-f` is reread (`<stem>__vN` beside the old reading). The task names `[[sase_blog#^ref-sase-blog-zettel-261203]]`, so replace that identity in place. A new-day `bob ref create sase_blog_zettel` would mint `sase_blog_zettel_261204` and leave the named task pointing at the old PDF. Overwrite uses coordinated PDF writes (`decisions:open-pdf-writes-are-coordinated`) and preserves the old source store as history.

**ADJ-8 — `-S` filters walk groups, not arbitrary headings.** Today's `--section` / `-S` keeps named projected headings. On an album it matches walk-group labels or values (case-insensitive, repeatable; unknown name exits 2). One record is `bob ref create sase_blog_zettel/ai_slop`, which is a Record species, not a section filter.

**ADJ-9 — `--closed` does not apply to records.** Record `status` (seed, cut, to_try, watched) is a schema field, not a GTD task. All members print. Cut and later zettels belong in the booklet unless `-S` drops their group.

**ADJ-10 — Stay on the note-profile XeLaTeX path.** The October research recommended Typst. What shipped is a Bob-owned XeLaTeX profile with the web-article faces and a clean CID text layer. Today's page-1 masthead already looks like a Bob document. Chromium/Skia still embeds Type 3. Do not reopen the typesetter for this feature.

**ADJ-11 — Do not ship classify-only.** Changing the kicker from `NOTE` to `ALBUM` without inlining records would fail "all records generate beautifully." One user-visible release includes cards.

**ADJ-12 — No 20-member cap.** The collection URL cap is a network/compose bound. Albums already hold 107 records. Warn in dry-run and on write if projected Markdown exceeds 512 KiB or member count exceeds 200, and hint `-S`. Still render eat.

**ADJ-13 — Fail the create if a listed member is unreadable.** Collections are all-or-nothing. Silently dropping a zettel would ship a lying booklet. Per-record transclusion caps still truncate a huge `## Notes` with a warning.

**ADJ-14 — Do not inline albums into a parent project snapshot.** `bob ref create sase_blog` keeps `[!albums]` as a compact catalog row. The zettel packet is its own ref. Rewriting `[!albums]` like `[!projects]` is a follow-up, not this feature.

**ADJ-15 — Out of scope for v1.** Auto-refresh when records change; a `--full` that prints Source dumps; plugin screenshots; Typst; Chromium; a new `albums/` library folder; listen-script changes beyond narrating `projected.md`; mobile card print.

## What the vault actually shows

Live `bob albums list -f json` on 2026-12-03, plus a folder scan of `## Notes` / `## Source`.

| Album | Records | `walk_by` | Notes H2 | Source H2 | Character |
| --- | ---: | --- | ---: | ---: | --- |
| SASE Blog Zettel | 37 | `section` (12 groups) | 14 | 0 | Claim booklet. 2 inbox rows still have claim `...`. |
| Restaurants (`eat`) | 107 | `category` (9 groups) | 49 | 90 | Catalog. Source dumps are one-line zorg imports. |
| Adventures | 28 | category walk (8 groups) | 28 | 0 | Annotated catalog. Median 1 note bullet. |
| Subscriptions | 28 | (flat) | 28 | 0 | Annotated catalog. |
| Movies | 13 | unset | 2 | 0 | 11 claimless stubs. |
| TV | 23 | unset | 1 | 0 | Almost empty bodies. |
| Podcasts | 15 | unset | 4 | 15 | Source dumps are one-line show URLs. |

**251 records across 7 albums.** The zettel packet is the acceptance target and the densest prose. Eat is the size/density acceptance target. Podcasts and eat prove that `## Source` is import residue, not reading material:

```text
- 250828 240718#06 Ferraros | Italian / Dine-in | Westfield | LID::ferraros ^z-240718-06
```

```text
- 241001#0M ID::talk_python Talk Python to Me: https://talkpython.fm ^z-241001-0m
```

A zettel with notes (the body today's PDF never opened):

```markdown
title: "AI Slop"
status: seed
claim: "I have noticed several different types of AI slop. …"
section: not_ready

[[…‹ Monorepo Tools are Trending]] · [[sase_blog_zettel|↑ …]] · [[…SASE is Too Complex ›]]

## Notes
- 2026-11-17: See the corresponding [[ref/notes/sase_blog_261116|…]] task for the categories!
```

The walk line is Bob-owned navigation (`albums::walk::render_walk_line`). Tree notes rejected stored walk lines (`decisions:tree-notes-walk-sibling-rings`); records are the exception, and they are chrome in a PDF.

## Why today's PDF looks like that

Pipeline: classify → transclude → serialize → pandoc + XeLaTeX note profile → stamp → intake.

| Stage | What happens for `sase_blog_zettel` |
| --- | --- |
| `classify_note_kind` | Frontmatter `type: [[album]]` is not area/project, so `NoteKind::Ordinary`. `frontmatter_is_album` / `frontmatter_is_record` already exist in `projects/scan.rs` and are unused here. |
| `note_masthead` | Kicker is hardcoded `"NOTE"` (`plan.rs`). Area/project later overwrite via `compose_bob_masthead`; albums never get that branch. |
| Transclusion | Expands `![[embed]]` one level. Catalog rows are wikilinks, so record files are not read. Caps 64 KiB / 1500 lines would be the wrong unit even if they were. |
| `[!records]` | No rewrite. Serialized as `::: {.callout kind="records" …}` with `obsidian://open?vault=bob&file=sase_blog_zettel%2F…` links. |
| `[!projects]` | Linked catalog of children, Closed dropped. Wrong analog, as above. |
| Typesetter | `note.tex`: Inter Display 26 pt title, Source Serif 4 body, chips, needspace, Noto Emoji, CID Type 0. Page 1 proves this layer is already good. |
| Source store | Write-once `source.md` is the *projected* Markdown, 11 KB of callout, digest `8b25f7e43bdf`. Overwrite will keep it as history. |
| Identity | Stem `sase_blog_zettel_261203`, parent walked through the album to project `sase_blog` (albums are not root parents). That parent walk is already correct. |

Fonts in the filed PDF (`mutool info`): Inter-SemiBold, InterDisplay-SemiBold, Inter-Regular, SourceSerif4SmText-Regular/Semibold, JetBrainsMono-Regular, NotoEmoji-Regular — all Type 0 Identity-H. Highlights-class. The October Chromium Type-3 failure is not in play.

A related text-layer nick: `mutool draw -F text` shows the footer date hyphens as PUA (`20261203`) while the raster still looks like a hyphen. The snapshot line already says `Dec 3, 2026`. Prefer that date shape in `\@title` when touching the profile.

## Alternatives considered

| Approach | Why it loses |
| --- | --- |
| Restyle the current dump (kicker, fonts, callout bar) | Records still unread. Page 1 still a teaching line. |
| Expand callout wikilinks as transclusions | Stale catalog; walk rails and Source dumps print; caps hit the wrong unit. |
| Rewrite vault rows to `![[record]]` | Mutates Bob-owned catalog bytes; cabinets already absorb them at render time. |
| `[!projects]`-style linked catalog | Correct for subprojects; here the members *are* the document. |
| One ref per record | 37 reading tasks on `sase_blog`; no booklet; listen and Highlights lose the claim-map. |
| Chromium print of the Obsidian Record Card | Type 3 / PDFKit quote damage; not the note-profile text layer. |
| Switch this path to Typst | Reopens a settled typesetter. House faces already ship on XeLaTeX. |
| One record per page (literal collection layout) | Eat becomes ~107 pages. Zettel claims are one-dek cards. |
| Apply the 20-URL collection cap | Eat is already 107. This is a folder, not a fetch. |
| Plugin "Export to PDF" / screenshot | Skips marker, scan, listen, code catalog, intake. |
| `--plain` / `-M` as the fix | Dumps the album Markdown without a snapshot view. Still an index. |

## Recommended design

![Masthead, optional album notes, contents, group headings, packed cards, then the existing XeLaTeX engine](album_notes_as_ref_pdfs__grk_assets/packet_order.png)

*A reader meets kicker and dek, optional authored album notes, a contents list of internal PDF destinations, then group headings with packed record cards, all rendered by the existing note-profile XeLaTeX engine.*

### Species

Extend `NoteKind` with `Album` and `Record`, classified only from frontmatter (`frontmatter_is_album`, `frontmatter_is_record`). Kickers match the Obsidian cards: `ALBUM` and `RECORD`, with a parent crumb when one resolves (`ALBUM · SASE Blog`, `RECORD · SASE Blog Zettel`). `ref_type` stays `notes`. Dated stem and default-parent walk stay as today.

### Album packet

1. **Masthead.** Emoji + display title. Dek = `summary`. Meta = live registry tally (`37 zettels · grouped by section`) and occupied walk-group chips. Snapshot line names the album route and date.
2. **Album notes.** Any authored body that is not the generated intro (`render_intro`), not `## Records` / `[!records]`, and not a walk/nav line. Omit the heading when empty. Zettel has none today.
3. **Contents.** Grouped list of record titles as internal PDF destinations (`#record-<stem>`). When the schema has a nonempty `claim` (or a required long text used as dek), wrap title plus claim on one line — a claim-map, which is today's page 2 put to work. Catalog albums without claims list title plus the primary non-grouping chip. Titles in contents are PDF links, not `obsidian://`.
4. **Groups.** For each occupied walk group: `\clearpage` (except the first after contents), H2 `emoji label · N`. The grouping field does not reappear on cards.
5. **Cards.** See density below. `needspace` at the header. Hairline under each card. Return-link pills stay on: contents `#` links get a `↩ p. N` under the card, which is what a booklet wants.
6. **Typesetter.** Existing `note.tex` / `note.lua`. Add `BobRecordCard` / `BobGroupHeading` environments next to `BobChip` and `BobCallout`. Do not reuse `BobCallout` for cards (that is today's blue bar around the index).

### Record card

Print, in order:

- Title as an H3 with dest `record-<stem>`.
- Claim as italic dek when nonempty and not `...`.
- Chip row: every filled schema field except the grouping field. URLs are links. Dates stay ISO in chips, human in running text.
- `## Notes` bullets when present. Resolve wikilinks to display text (and to a library PDF when `bob ref find` hits). Keep dated-note prefixes.
- Omit: walk/nav line, `## Source`, frontmatter identity keys (`parent`, `type`, `lid`, `source_note`, `source_anchors`, …), empty sections.

Compact example (Ferraros): **Ferraros** · chips `💚 Liked` `Westfield` `2024-07-17`. No notes, no Source.

Expanded example (AI Slop): title, claim dek, chip `🌱 Seed`, one dated note with the inner ref as display text.

Inbox with claim `...`: title plus `📫 Inbox` only.

### Record target

`bob ref create sase_blog_zettel/ai_slop` classifies Record. One expanded card, no sibling contents, muted meta `Record 16 of 37 in SASE Blog Zettel`. Parent of the reading task is still `sase_blog`.

### CLI and reliability

- Default: `bob ref create sase_blog_zettel` (and `[[sase_blog_zettel]]`) just works.
- Dry-run prints `kind: album`, member count, walk field, group labels, omitted-chrome counts, and earlier snapshots of this album. Additive JSON; no `!`.
- `-S intro -S macros` keeps those walk groups. Values (`intro`) and labels (`Intro`, `🪝 Intro`) all match.
- `-d` does not run pandoc. `-L` narrates `projected.md`, so listen reads claims and notes, not walk rails.
- Code/Mermaid catalog is captured at pandoc time (`decisions:code-copy-reads-render-time-catalog`). Zettels rarely have fences; the contract stays.
- Unreadable listed member: exit 1. Per-record over-cap: truncate that card, warn, continue.
- Size warning at 512 KiB projected Markdown or 200 members; still write.

### Beauty rules (the actual print design)

- Page 1 is masthead plus the start of contents. Never a teaching line and whitespace.
- Group chips in the masthead preview the booklet the way the album card previews the cabinet.
- Contents is a claim-map you can annotate; cards repeat the claim as dek so a highlight on the card still has its sentence.
- Compact cards share a tight vertical rhythm (`BobCompact`-like vspace). Expanded cards breathe around notes.
- Emoji already work (Noto Emoji in the profile). Keep group-label emoji; they are the album's visual language.
- Footer: short title and `n / N`. Format the date as `Dec 3, 2026` so the text layer does not emit PUA hyphens.
- Status glyphs stay TikZ (they already keep task status out of the text layer). Record status is a chip of words plus emoji, which *should* extract.

### Implementation sketch (for the later plan, not this turn)

Reuse, do not re-scan:

- `albums::report::project_album_from_folder` and `albums::walk::project_walk` for membership and order.
- `albums::walk::is_walk_or_nav_line` to drop rails.
- `albums::create::render_intro` (or its prefix) to drop the teaching line.
- `SourceStore` so each record is read once.
- Existing title selection, parent walk, stamp, intake, overwrite.

New work is a small album assembler beside transclusion (do not generic-transclude wikilinks), `NoteKind` variants, view blocks, serialize, and two TeX environments. Tests: a 3-record synthetic album (one with notes, one Source dump, one empty claim), `-S` group filter, a Record target, and a stale-callout fixture that proves the extra folder member still prints.

Docs: `docs/highlights-create.md` vault-notes section gains an album/record paragraph and the overwrite example for this zettel.

## Acceptance for the named zettel

After `--force=overwrite` of `sase_blog_zettel_261203`:

- Kicker `ALBUM` (crumb `SASE Blog` if the parent resolves).
- Summary dek: "Topic-sized pieces of my SASE posts, one claim per record, in my own voice."
- No teaching line, no `.base` link as body content, no walk rails.
- Contents lists all **37** live members, grouped by the twelve `section` values, each title a PDF dest.
- Each card carries title + claim; the fourteen `## Notes` bodies print; inbox `...` claims omit the dek.
- Highlights can select claim sentences and notes (CID text layer unchanged in kind).
- The reading task `^ref-sase-blog-zettel-261203` still points at this stem; id unchanged (`decisions:reference-renames-keep-identity` / stem identity).
- Old `source.md` remains as history; new projected Markdown is the assembled packet.

A dry-run on `eat` should report 107 records, 9 category groups, 90 Source dumps omitted, 49 expanded cards, and a size warning only if the projection actually crosses 512 KiB.

## Risks

- **Stale snapshots.** Dated album packets lag new records (already true: 35 in the filed PDF, 37 on disk). That is the reading model. Do not auto-refresh.
- **Eat size.** Packed compact cards should land around 12–18 pages. If a first render overshoots, tighten compact vspace before adding a cap.
- **Emoji in the text layer.** Group labels need their words, not only emoji, so Highlights search still works. Keep the label text.
- **Overwrite while Highlights has the PDF open.** Use the existing coordinated writer; do not invent a new install path.
- **`-S` name matching.** Accept value, label, and emoji-stripped label. Document the exit-2 unknown-name behavior.

## Recommendation

Ship Album and Record snapshot species on the current XeLaTeX note profile. Assemble from the registry in walk order. Print a claim-map contents plus packed cards. Omit chrome. Overwrite `sase_blog_zettel_261203`. Treat eat as the density test. Leave the typesetter, the vault catalogs, and parent-project snapshots alone.

This is a good idea in that form. A kicker-only or callout-restyle release would not be.
