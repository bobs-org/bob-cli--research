# Album references as complete, beautiful reading snapshots

Independent research by **cdx** · 3 December 2026

## Decision in brief

Yes: this is a good feature, particularly for the SASE blog zettel album. Build an **album-aware projection inside `bob ref create`**, producing one dated reference containing the album introduction, a navigable collection outline, and every record's typed fields and authored body. Keep the album editable as an album and keep the reference as a stable reading edition.

The central change is semantic, not cosmetic. Today the relevant snapshot is an attractive-print candidate built from a **catalog**, rather than a document assembled from its records. Making the catalog prettier cannot meet the task's requirement that all records appear in the PDF. Conversely, blindly embedding record Markdown misses the frontmatter where much of the writing lives.

Use the existing Pandoc → XeLaTeX snapshot engine. Give it a complete, source-aware document and a restrained collection layout. Do not introduce a new PDF engine, another authoring format, an automatic refresh service, or one reading task per record for this feature.

## Scope and evidence

This is research and a design recommendation, not an implementation or an approved SASE plan. I independently inspected the requested task, the specific album and existing reference through Bob's read-only interfaces, the current bob-cli source, and primary documentation. I did not read, locate, request, or consult the other swarm researchers' reports or findings.

The task in `bob.md`, identified by the user as `^fix-ref-album-notes`, says:

> Fix how `bob ref create` renders album notes!
> - All records generate beautifully in the PDF that `bob ref create` creates!
> - Re-generate `[[sase_blog#^ref-sase-blog-zettel-261203]]`!

There is no more detailed implementation plan in the supplied task to critique. The proposal below makes its implicit requirements explicit. I did not regenerate the live reference during research.

### What is true of the motivating album

Read-only inspection on this turn found:

| Property | Observed value | Design consequence |
| --- | --- | --- |
| Source | `sase_blog_zettel.md`, `type: [[album]]`, parent `sase_blog` | An existing vault-note target; no new command is necessary. |
| Title | SASE Blog Zettel | Reuse album title resolution, with an explicit `-T` still winning. |
| Summary | “Topic-sized pieces of my SASE posts, one claim per record, in my own voice.” | Preserve the author's words; this is a collection of pieces, not an automatically written essay. |
| Membership | 35 records; no album findings at inspection | The acceptance specimen is substantial enough to test real navigation and pagination. |
| Schema order | `status`, `claim`, `section`; all required | A body-only export would miss essential writing. |
| Status counts | 2 Inbox; 33 Seed | Status is useful secondary metadata, not the desired chapter order. |
| Outline | `index_group_by: section`, `walk_by: section` | Follow the declared section sequence, not status or alphabetical section names. |
| Nonempty outline | 11 of 18 declared sections | Omit empty groups from the reading outline while including every existing record. |
| Index facets | `status`, `claim` | These summarize catalog rows; they must not become the limit on full-record content. |
| Existing edition | `ref/notes/sase_blog_zettel_261203.md`; ready; 0 highlights reported | Replacement is plausible after implementation, but must re-check the live state then. |

The live checks were `bob query` for the task, `bob props show sase_blog_zettel -f json`, `bob albums list -r sase_blog -f json`, and a bounded query of four records. The installed CLI reported `bob 0.6.0`; the source checkout inspected was `2cd09bffc48ded14bdcef9a0a3e44195ce8c0846`. Treat live counts as a dated observation, not a permanent fixture assertion.

`bob ref create sase_blog_zettel -N album_research_probe -d` reported **36 resolved links, zero transclusions, zero images**, and sections `Content · Records`, ending with `writes: none`. The alternate name was only a dry-run probe, avoiding the existing-edition refusal.

Most decisively, `bob ref code sase_blog_zettel_261203 --source` returned the saved projected Markdown: a `NOTE` masthead, a capture/Base instruction, and one `[!records]` callout containing grouped title links, status labels, and claim summaries. Thus **claims already appear through the index facets**; they are not wholly absent today. What is absent from that saved input is a full record presentation and record bodies. This distinguishes the diagnosed problem from a vague “PDF styling bug.”

I inspected that saved input, not the live PDF's rendered pages. I did not read every record's complete body. The proposed visual specimen below is a layout illustration, not evidence that the production renderer already produces it.

### Source map

These source links are pinned to the inspected bob-cli revision. They identify implementation evidence, not peer research.

| ID | Evidence | What it establishes |
| --- | --- | --- |
| L1 | [Snapshot classification](https://github.com/bobs-org/bob-cli/blob/2cd09bffc48ded14bdcef9a0a3e44195ce8c0846/src/native/highlights_ref/note_snapshot/classify.rs) | `NoteKind` has ordinary, area, project, terminal-project cases; albums currently fall through to ordinary. `SourceStore` caches exact bytes and confines source paths. |
| L2 | [Snapshot planning](https://github.com/bobs-org/bob-cli/blob/2cd09bffc48ded14bdcef9a0a3e44195ce8c0846/src/native/highlights_ref/note_snapshot/plan.rs), [transclusion](https://github.com/bobs-org/bob-cli/blob/2cd09bffc48ded14bdcef9a0a3e44195ce8c0846/src/native/highlights_ref/note_snapshot/transclusion.rs) | A structured projection is serialized before rendering; transclusion is source-aware and one-level, with 64 KiB / 1,500-line per-selection guards. Ordinary links do not include linked bodies. |
| L3 | [Album declaration](https://github.com/bobs-org/bob-cli/blob/2cd09bffc48ded14bdcef9a0a3e44195ce8c0846/src/native/albums/mod.rs), [grouping](https://github.com/bobs-org/bob-cli/blob/2cd09bffc48ded14bdcef9a0a3e44195ce8c0846/src/native/albums/grouping.rs), [projection](https://github.com/bobs-org/bob-cli/blob/2cd09bffc48ded14bdcef9a0a3e44195ce8c0846/src/native/albums/report.rs) | Existing pure rules own labels, choice order, member order, index grouping and subgrouping; `report.groups` alone is not the index outline. |
| L4 | [Record catalog](https://github.com/bobs-org/bob-cli/blob/2cd09bffc48ded14bdcef9a0a3e44195ce8c0846/src/native/records/catalog.rs), [record rendering](https://github.com/bobs-org/bob-cli/blob/2cd09bffc48ded14bdcef9a0a3e44195ce8c0846/src/native/records/render.rs), [record contract](https://github.com/bobs-org/bob-cli/blob/2cd09bffc48ded14bdcef9a0a3e44195ce8c0846/docs/records.md) | Membership is immediate-folder Markdown, including invalid records. The catalog reads frontmatter only; record title lives in frontmatter; a record may have no body. `staged_record` can parse indexed values from already supplied Markdown. |
| L5 | [PDF profile](https://github.com/bobs-org/bob-cli/blob/2cd09bffc48ded14bdcef9a0a3e44195ce8c0846/src/native/highlights_ref/note_snapshot/profile.rs), [print styling](https://github.com/bobs-org/bob-cli/blob/2cd09bffc48ded14bdcef9a0a3e44195ce8c0846/src/native/highlights_ref/note_snapshot/note.tex), [create contract](https://github.com/bobs-org/bob-cli/blob/2cd09bffc48ded14bdcef9a0a3e44195ce8c0846/docs/highlights-create.md) | Bundled fonts, selectable text, typed render warnings, source/code/link preservation, dated snapshots and dry runs already exist. Snapshot rendering is deliberately Pandoc/XeLaTeX. |
| L6 | [Reference lifecycle](https://github.com/bobs-org/bob-cli/blob/2cd09bffc48ded14bdcef9a0a3e44195ce8c0846/docs/highlights-ref-sync.md), [source store](https://github.com/bobs-org/bob-cli/blob/2cd09bffc48ded14bdcef9a0a3e44195ce8c0846/src/native/highlights_ref/source_store.rs) | Intake, stable reading tasks, preserved source, recapture history and coordinated annotated-PDF replacement already have contracts. |

Governing decisions read through audited memory: `decisions:reference-sources-are-preserved-write-once`, `decisions:code-copy-reads-render-time-catalog`, `decisions:references-are-ingested-at-birth`, `decisions:open-pdf-writes-are-coordinated`, and `decisions:cabinets-absorb-catalogs-at-render-time`. The last governs the Obsidian presentation, not PDF membership; the proposal does not remove or rewrite its stored catalog.

Primary external checks support three narrow points. Pandoc supports structural AST transformations in ordered Lua filters, which fits semantic record containers ([Pandoc Lua filters](https://pandoc.org/lua-filters.html)). Hierarchical bookmarks help people navigate long, subdivided PDFs ([W3C PDF2](https://www.w3.org/WAI/WCAG22/Techniques/pdf/PDF2)). Visual layout alone does not guarantee logical reading order, especially with multiple columns ([W3C PDF3](https://www.w3.org/WAI/WCAG22/Techniques/pdf/PDF3)). These are design inputs, not a claim that today's XeLaTeX output is tagged PDF or PDF/UA conformant.

## Is this the right product direction?

For a writing album, absolutely. The album remains the working surface for capture, classification and revision; a dated edition supports uninterrupted reading, highlighting and review. The existing reference pipeline already supplies filing, reading tasks, source provenance and annotation history. Reusing it avoids inventing another reading system.

The feature becomes a poor idea if “render into a ref” means changing the original album's type, continuously overwriting the PDF, or treating a PDF as the editable authority. Pagination changes can invalidate annotation geometry. A collection can also contain tentative or discarded material that should remain visible during review without becoming a supposedly finished article.

Keep these boundaries explicit:

- **One album → one reference edition.** No per-record reference notes or reading tasks. Source records retain their identities.
- **An authored collection, not synthesized prose.** Preserve wording, status, order and provenance. No AI summaries, transitions, proofreading or deduplication by textual similarity.
- **A snapshot, not a live mirror.** Changed source notes affect the next deliberate edition. They do not mutate the PDF being read.
- **All members by default.** `cut`, `later`, `seed`, malformed-but-readable records and sparse records are still members. Album statuses are schema values, not task completion states.

For a restaurant or subscription album, the same export is an occasional review document, not a replacement for its live table/card UI. Long prose fields should remain readable, while short facts can pack compactly. A schema-aware flowing layout serves both without building several album-specific themes.

## Explicit adjustments to the requirements

1. **Change “album notes render into ref notes” to “capture complete album reading editions.”** The original album is unchanged; the existing reference note wraps the PDF, reading task, source pointer and annotations. Do not duplicate the whole collection into the ref note's authored body.
2. **Define “all records” as exact structural membership.** Include each immediate Markdown member exactly once as a primary record, in the existing index's effective order. Nested folders and ordinary outbound links do not broaden membership. A deliberately selected subset must identify itself as `selected X of Y`, including its selected groups.
3. **Define a record as fields plus body.** Render every declared content field, not just `index_facets`, plus authored body content. Identity and presentation fields can be represented once by headings and metadata rather than repeated as YAML. Undeclared authored fields should appear in a quiet, labeled additional-properties area; opaque or malformed values need an explicit diagnostic, never silent disappearance.
4. **Make completeness observable.** A successful full edition cannot hide an unreadable member behind a link or a warning. Report member count, rendered count, source failures and explicit embed/asset limitations. Field-quality warnings may coexist with a complete record inventory.
5. **Preserve the existing snapshot lifecycle.** No watch-and-rebuild behavior. Prefer a new dated edition; use existing guarded overwrite only when deliberately replacing a selected edition.
6. **Make usability part of “beautiful.”** Full-length claims, good page breaks, useful bookmarks, correct internal links, readable field labels, text selection and annotation round-trips are acceptance criteria.
7. **Keep initial configuration small.** Automatic album detection; existing `-M` stays the plain escape hatch. No new export schema, theme picker, `--album`, or separate `albums export` command in the first version. Reuse `-S` only after defining album group selection clearly.
8. **Treat regeneration as the final implementation acceptance step.** The dated task target is not authorization for this research turn to replace a live PDF with an unimplemented design. Recheck state immediately before the eventual replacement.

## Reading experience and visual direction

![Album reading specimen: collection masthead, section heading, full-width record claims and understated metadata.](album-reading-snapshots__cdx/album-reading-specimen__cdx.png)

*Design specimen, not renderer output. It illustrates an excerpt from one section; body text is explicitly illustrative and the second claim is shortened only for this mockup. Production must preserve full wording. Fonts are the repository's bundled Inter and Source Serif 4. No PDF pagination, links or text extraction were tested by drawing this image.*

### Document anatomy

**Opening.** Use the album title, summary, owner breadcrumb, record/group counts and capture date. Say `ALBUM` instead of `NOTE`. Begin useful content on the first page; do not impose a mostly empty cover sheet. Preserve authored introduction and other album prose. Replace only the machine-owned Records region in the projected view. If it is missing, insert the generated collection at the normal Records location; if its boundaries are damaged or ambiguous, refuse rather than deleting plausible authored text.

**Navigation.** Provide a compact contents block linking to nonempty groups, with page numbers, and a PDF outline of group → record. For this 35-record album, a group-level printed contents block is sufficient; record-level bookmarks avoid several pages of duplicate catalog text. Small ungrouped collections can omit the printed contents while retaining record bookmarks. The exact threshold is a layout decision to settle with specimens, not a new frontmatter setting.

**Sections.** Use the schema's human labels in declaration order. In this example, Intro precedes What is SASE?, which precedes Prompt language. The schema's status counts can remain a compact masthead fact without controlling chapter order. Missing/unknown grouping values appear in the existing final `Needs <field>` group with a neutral explanation.

**Records.** Each record has a clear heading, a quiet status/facts line and a source-note link. Short scalar fields share a line when they fit. Long text fields become full-width labeled paragraphs. Lists retain their items. Dates/numbers/links use their typed display semantics. Keep field order from the parsed schema, and avoid repeating a grouping field already supplied by the enclosing section or a status already shown in metadata. In the zettel album, `Claim` becomes a readable paragraph followed by whatever body was actually authored. A record whose only content is its claim is a complete short entry, not a huge empty card.

**Bodies.** Preserve prose, nested lists, quotes, tables, code, diagrams and images through the existing supported projection. Remove only positively recognized machine navigation, such as the record walk rail; a suspicious or edited nav-like line must survive or produce an explicit finding. Preserve meaningful headings; suppress a leading title heading only when demonstrably redundant. Remap heading depth under each record, with a visible hierarchy even where the current three-level model needs extension. Do not turn an innocent checkbox in an invalid record into a hidden completed-task subtree.

**Links.** Record titles in contents navigate inside the PDF. A separate source link opens the vault note. Links between included records—and resolvable heading/block fragments—should target those PDF anchors; links outside the selected collection keep their normal Obsidian targets. Each record's anchors are namespaced by canonical source identity, not title or position. Two “Notes” headings from different records must never collide. A record included as a member and explicitly embedded elsewhere gets one primary full rendering; the repeated member embed becomes an internal link rather than duplicating its whole body.

### Concrete print rules

Use a single flowing column. Retain the current Letter page and approximately 1.1-inch side margins initially, along with its **10.75 pt / 14.75 pt** body type, ragged right, no automatic hyphenation, and disabled common ligatures. These already serve the text-selection contract. Use Inter for headings and labels, Source Serif 4 for reading text, and JetBrains Mono for code. The specimen exaggerates some display sizes to demonstrate hierarchy; the working profile needs real PDF tuning. [L5]

Use one subdued accent, dark body text, restrained hairlines and generous but controlled spacing. Prefer 8–9 pt readable metadata over making essential facts tiny chips. Never communicate status solely by color or emoji. Titles must wrap rather than truncate; URLs must break safely. Optional emoji can follow the existing fallback pipeline, but a missing glyph cannot replace the text label.

Do not place an entire record inside an unbreakable box. Keep the record heading, metadata and the beginning of its first content block together, then permit long entries to flow across pages. Avoid one page per record; 35 short entries should not imply 35 pages. Keep section headings with their first record and avoid orphan field labels. Code, tables and figures need the existing size handling plus explicit inspection of overflow warnings. A quiet running header identifies album and current group; the footer supplies page X of Y and snapshot date.

Selectable text is necessary but insufficient: exercise real highlight/selection behavior in Highlights/PDFKit. A single column reduces layout complexity, but does not prove accessible reading order or tagged-PDF compliance. Full accessibility conformance is a separate qualification effort, not something this proposal claims.

## Implementation architecture

The following is an implementation outline, not a staged SASE plan.

```text
existing create target + reference identity/lifecycle
        ↓
classify album and freeze album + direct-member source bytes
        ↓
existing album schema + grouping semantics
        ↓
album document: introduction → contents → groups → full records
        ↓
existing Obsidian projection + assets + namespaced link resolution
        ↓
projected Markdown / Pandoc AST → existing XeLaTeX profile
        ↓
source/code/link catalogs + verified PDF → existing guarded intake
```

### 1. Add a semantic album route at the projection boundary

Extend `NoteKind` with Album and dispatch inside snapshot planning. Do not fork `ref create`'s identity, marker, parent inference, recapture or intake machinery. An album is still a vault-note snapshot, defaulting to `notes`, with its dated stem and `source_note` provenance. Keep the existing `note_snapshot` source-store route unless an actual reader requires a distinct versioned discriminator. [L1, L2, L6]

Build a small typed album document model containing album metadata, ordered groups, records, fields, body blocks and source identities. A dedicated `AlbumRecord`/field-block representation is preferable to forcing each record into an incidental list item or opaque raw TeX. Extend serialization and the existing Lua/TeX contract for those blocks. Keep arbitrary user text in normal AST nodes and use fixed wrappers, as the current print profile does.

### 2. Reuse the domain rules without reusing a lossy report as the source

Use the canonical album parser and `group_records`. Specifically consume `index_headings` when present, otherwise normal groups/needs/ungrouped members. Reuse subgroup order for `index_by`, including its existing large-group threshold, and `title_order` as the tie-break. Do not sort JSON object keys or use `walk_by` as an undocumented replacement for index grouping. Here the two happen to agree; other albums may intentionally differ. [L3]

Do not parse `[!records]` rows to discover members. Their index can be stale and their facets are intentionally partial. Do not assemble a PDF from `bob albums list`'s three-item peeks or status `groups`. That report describes the collection; it does not contain full bodies or necessarily the desired outline.

The existing `RecordCatalog` reads only frontmatter. Calling it, then independently reopening each body, could pair old metadata with new prose. Prefer one full-byte source read per selected member through `SourceStore`, deriving typed indexed values from those same bytes. `records::catalog::staged_record` is a promising existing seam; inspect whether its visibility and diagnostics suffice before creating another parser. Reuse schema validation and canonical membership rules. [L1, L4]

### 3. Establish a coherent snapshot and a bounded failure policy

Enumerate direct member paths, read and hash their full bytes, and build the entire projection from that frozen set. Record an ordered manifest containing album identity/digest, member paths/digests, selection, relevant asset digests, projection version and profile version. The album file's hash alone cannot describe a collection whose child bodies change independently.

Validate the read set and folder membership again before publication. If a member changes or appears/disappears during capture, discard the attempt or retry from a fresh snapshot within a small bound. Do not produce a mixed edition. This is optimistic read consistency, not proof of an atomic filesystem snapshot; the implementation must fit the existing maintenance-lock boundary or document its remaining consistency model. Do not hold vault locks through minutes of typesetting merely to make a naïve implementation work.

An unreadable required member, incomplete enumeration, invalid album schema or impossible collection-size limit should stop before installing a PDF. Readable records with missing titles/invalid fields remain present with fallback identity and explicit findings. Missing optional images and guarded external embeds can retain the existing visible placeholders and warnings; include their counts so “35/35 records” is not mistaken for “all media rendered.”

The current one-level embed guard is not a suitable implicit album-membership limit. A long primary record must not silently become a source link at 64 KiB/1,500 lines. Primary records belong to the document; ordinary embedded notes still obey the transclusion policy. Give the whole album an explicit resource budget with a clear refusal if exceeded, and measure it before choosing numeric defaults. [L2]

### 4. Reuse rendering and preservation end to end

Pass the finished projection through existing asset staging, diagram support, code collection, return links and URI-link collection. Resolve member and fragment anchors before filters that need final targets. Preserve code bytes for the existing code-copy feature, including blocks originating in child notes.

Write the exact render-input Markdown into the existing content-addressed source store. Store the additive collection manifest beside it, paired with the rendered edition; do not point only to mutable live records. Keep old stores after recapture. Capturing every raw source file forever is not necessary for the initial feature if preserved projection plus manifests are enough for the agreed provenance contract; do not describe asset-dependent re-rendering as reproducible unless those assets and toolchain versions are also retained. [L5, L6]

Use existing dry-run output to show album kind, owner, full/selected record count, effective grouping, field/body counts and diagnostics. It must avoid render subprocesses and vault writes. This does not require a new CLI flag. Progress during a real render may report stages, but should not invent a number of completed pages before pagination exists.

### 5. Keep the reference wrapper and clients thin

The generated ref note should retain its normal title, reading-task embed, source album link, saved-source pointer and highlights sections. Its PDF is the readable collection. Record-source navigation belongs in that PDF and its link catalog; do not emit 35 separately actionable reading tasks or copy the collection into the annotations region.

No Obsidian or Mac Capture change is needed to prove the CLI feature. A later “Create reading snapshot” affordance could call the same command and show its receipt. Do not make the Obsidian DOM or plugin cache the export authority, and do not mutate source catalogs just to produce a PDF.

## Alternatives and tradeoffs

| Approach | Benefit | Cost / reason to reject or defer |
| --- | --- | --- |
| Restyle the current catalog | Small change; improves the current overview | Still excludes record bodies and schema fields absent from facets. Fails the core requirement. |
| Convert every catalog link into an embed | Fast prototype of body inclusion | Ordinary body projection omits record frontmatter; stale membership, duplicate navigation and embed guards create surprises. Useful as a throwaway diagnostic only. |
| Print the Obsidian album UI | Familiar visual vocabulary | Export becomes dependent on plugin state, collapsed cabinets and loaded content; it does not solve collection assembly. Screen cards are not a pagination model. |
| Album projector + existing PDF profile | Reuses identity, safety, fonts, text-layer work, annotations and catalogs | Requires real source/field composition and pagination tests. **Recommended.** |
| New HTML/CSS or Typst publishing engine | Could support a broader publishing system | Reopens text-selection, fonts, links, annotations and installation qualification. No demonstrated need here. Reconsider only if an actual specimen defeats the current engine. |
| Automatically generated prose article | May look cohesive | Changes the author's voice and turns rough seeds into inferred arguments. Separate editorial work, outside this feature. |

The principal tradeoff is more code in the snapshot projection versus keeping the reference subsystem cohesive. Keep the new model small and album-specific; avoid turning this fix into a universal document-publishing framework. If only a stopgap is affordable, improve the catalog honestly and label it an overview—do not claim the full album requirement is complete.

## Validation and delivery gates

Start with semantic fixtures, then render representative specimens, then touch the real reference. Visual approval alone cannot establish completeness.

| Gate | Required evidence |
| --- | --- |
| Exact membership | Primary record IDs equal the frozen immediate-folder membership set, with no duplicates. Include members absent from a stale index and malformed-but-readable members. |
| Source fidelity | Titles, declared fields, additional authored fields and body text survive; long claims are not ellipsized. Verify lists, inline code, escaped Markdown and choice labels from source bytes. |
| Ordering | Separate tests for `index_group_by != status`, differing `walk_by`, schema choice reorder, `index_by` groups above 12, unknown grouping values, duplicate titles and deterministic path ties. |
| Content boundaries | Zero records, field-only record, body-only legacy record, long record, explicit repeated member embed, nested external embed and cycle. Machine rails disappear only when positively recognized. |
| Links and catalogs | PDF destinations exist and are unique. Contents, cross-record fragments, source links and selected-out targets resolve correctly. Code/URI catalogs include child content with correct pages and unchanged code bytes. |
| Consistency and failure | Change a record body or album schema during capture; add/delete a member; inject read, render and install failures. No incomplete success, partially installed reference or mutation of source notes. |
| Visual/text quality | Raster inspection of opening, ordinary, dense and continuation pages; no cropped titles, isolated labels, empty cover, unreadable chips or giant blank areas. Text extraction retains prose order and key punctuation; missing glyph/overflow warnings are inspected. |
| Actual reading | Open in Highlights on the Mac; select a wrapped claim, annotate across a page boundary, follow an internal link and a source link, sync the annotation and verify its reference/page association. Extraction checks on Linux do not substitute for this. |
| Scale and regression | Real 35-record album, a synthetic 100-record mixed-field collection, and a long prose/code/image stress case; bounded reads per member and measured render time/peak memory. Existing area/project/ordinary snapshots, `-M`, recapture and code-copy remain correct. |

For the real album, the initial acceptance target is **35 primary entries in the 11 observed nonempty sections**, including all claims and whatever body each record contains. Capture a fresh inventory at test time and adjust that expected set if Bryan has edited it. Do not freeze “35” into production logic.

The Mac acceptance is essential for annotation behavior, but implementing this does not inherently require changes to the Mac Capture repository. Keep actual PDF inspection evidence distinct from a design mockup. No performance measurements or production PDF regression tests were run in this research turn.

### Regenerating the existing SASE blog reference

Once the implementation and PDF checks pass, resolve the exact reference from the task link and inspect its latest status, highlights, authored notes, audio and task state. At inspection it was unread with zero highlights, but this may change while development proceeds.

Preview the current implementation's existing overwrite route first, for example `bob ref create sase_blog_zettel -N sase_blog_zettel_261203 -f overwrite -d`. Confirm that the selected dated edition is the intended family member and that the current command accepts the selection. Do not assume a later calendar day still behaves like same-day overwrite; if the dated-family resolver refuses, use a deliberate new edition through the established lifecycle instead of manually replacing files. Explain the result and preserve the prior edition.

If replacement remains eligible, use the ordinary guarded transaction. It preserves the live reference identity and reading task and archives authored prose as specified. Annotated overwrite has stricter macOS/file-coordination requirements and must preserve the old annotated PDF and inbound highlight links; a Linux agent must honor its refusal. Never bypass this by copying bytes over `lib/notes/sase_blog_zettel_261203.pdf`. [L6]

### Remaining decisions that can wait for implementation evidence

The report makes the product decisions needed to start. A few numerical choices should follow real specimens: when printed contents is helpful; exact heading/metadata sizes; the bounded collection size; and whether continued record titles improve long entries. These do not need a configuration UI. Full tagged-PDF accessibility, reusable publishing themes and per-album field-hiding controls should be separately scoped if they become actual needs.

## Recommended solution

Implement **complete, immutable album reading snapshots through the existing `bob ref create` route**. Add an Album projection that freezes canonical membership, reuses the album's effective index order, renders each record's typed fields and authored body exactly once, preserves source identity, and feeds the current Pandoc/XeLaTeX reference pipeline. Give it a flowing single-column design with a strong masthead, clear section/record hierarchy, full-width claims, subtle metadata, internal navigation and working source links.

Ship only after proving completeness, readable pagination, searchable/selectable text, working catalogs and Highlights annotation behavior. Then regenerate the specific SASE blog edition using the existing guarded lifecycle after rechecking its live state. This solves the actual missing-content problem while delivering the intuitive and beautiful reading experience the task asks for, without creating a second authoring or reference system.
