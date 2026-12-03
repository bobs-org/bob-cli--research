# Album notes as reference reading editions

> **Research query:** How should Bob album notes render into excellent ref notes with visually appealing PDFs (context: the `^fix-ref-album-notes` task in `~/bob/bob.md`), designed to be intuitive, reliable, and beautiful? Is this plan a good idea, would a different approach be better, which requirement adjustments are justified (called out clearly), and what is the recommended solution?

![Infographic: album notes become reading editions — today only the stored index prints and tall boxes clip, while the proposed album edition reads every registry member into a masthead, grouped contents, adaptive record cards, and bookmarks, with completeness as the contract and delivery in Phase 0 (repair snapshots) and Phase 1 (album editions).](album_reading_editions_infographic.png)

## Bottom line

**Build it — all five researchers independently said yes, and so do I.** But the fix is
a *projection* change, not a styling change. Today's album PDF is not merely plain; it
is [broken and lossy](#what-is-actually-broken-today). The right shape is an
**[album edition](#phase-1-album-edition)**: `bob ref create <album>` detects the album,
compiles **every record** — typed fields *and* authored body — into one booklet in the
album's index order, and renders it through the existing Pandoc + XeLaTeX note profile.
No new CLI flags, no new PDF engine, no new ref type, no per-record reference notes.

Two researchers (`cld`, `gem`) independently built working render spikes against the
real note profile and fonts; both compiled every live album (including 107-record
`eat`) in under 8 seconds with zero Type 3 fonts, zero missing glyphs, and zero
clipping. [The design below](#recommended-design) is therefore demonstrated, not
speculative.

## What is actually broken today

The filed `lib/notes/sase_blog_zettel_261203.pdf` is a 2-page print of the album's
*catalog*, not its content, and even the catalog is damaged. I re-verified each root
cause in the source at `2cd09bff`:

| Symptom | Root cause | Verified at |
| --- | --- | --- |
| No record content at all — no `claim` beyond the index one-liner, no `## Notes`, no `## Draft` | Albums fall through to `NoteKind::Ordinary`; record files are never opened. `NoteKind` has only Ordinary/Area/Project/TerminalProject | `note_snapshot/classify.rs:40` |
| ~2/3 of record titles clipped off page 2; page 1 mostly blank | `BobCallout` and `BobEmbed` are nested `minipage`s, which can never break across pages; a box taller than a page silently clips | `note_snapshot/note.tex:124,128` |
| Clipping reported only as a width warning, not an error | `Overfull \vbox … while \output is active` is treated like any overfull warning | `note_snapshot/profile.rs` (`collect_warnings`) |
| Leaked escapes (`Turn \< Session`, `` \`#research_swarm\` ``) | `bob albums sync` writes Markdown-escaped index rows; the snapshot inline parser has no backslash-escape rule, so serialization escapes again | `note_snapshot/obsidian.rs` (`parse_inlines`), `serialize.rs` |
| Kicker says `NOTE`; no summary dek; teaching line as page-1 content | No album masthead branch; `summary:` is not in `COMMON_USER_FIELDS` | `plan.rs`, `highlights_ref/mod.rs:270` |
| `bob-bank` fence would dump raw YAML (subscriptions album) | `QUERY_FENCE_NAMES` lists only dataview/tasks/base fences | `note_snapshot/obsidian.rs:139` |

Three of these are **generic bugs** that damage area and project snapshots too: any
bob-owned catalog callout or embed taller than a page clips silently today. That makes
part of this task a true "FIX" with value beyond albums.

Two things are *not* broken: the typesetter (page 1's masthead is already
house-quality, all fonts CID Type 0, Highlights text layer clean) and the reference
lifecycle (identity, reading task, write-once source store, intake all behaved
correctly). The gap is entirely in what gets projected.

![Today the snapshot prints the stored index and clips; the proposed album edition assembles registry members into record cards and renders through the existing engine.](album_edition_pipeline.png)

*Today (left) an album classifies as an ordinary note, so the PDF prints only the
stored records index inside an unbreakable box that clips. The album edition (right)
classifies `NoteKind::Album`, loads members from the album registry, and renders a
contents list plus full record cards through the existing XeLaTeX note profile.*

## Critique of the request

**Is this a good idea? Yes — the request undersells itself.** The zettel album is a
manuscript workbench: one claim per record, grouped by blog section, in Bryan's voice.
Its natural review loop is the Highlights loop that already exists for every other
reference: snapshot → read and annotate on the Mac → annotations sync back as tasks →
fold into records. `ref/notes/sase_blog_261116.md` shows this loop is real (21
highlights routed to blog sections). The album edition extends it to the records
themselves, and `-L/--listen`, `bob ref code`, `bob ref links`, and dated editorial
checkpoints come along for free because the reference pipeline already provides them.

Boundaries that keep it a good idea (unanimous across reports):

- **One album → one reference edition.** Never one ref per record (35–107 reading
  tasks would pollute `ref list` and destroy the claim-map).
- **An authored collection, not synthesized prose.** Preserve wording, order, status,
  provenance. No AI summaries or transitions; this is not a blog compiler and must not
  grow a publish path. The blog's bottleneck is words, not tooling.
- **A snapshot, not a live mirror.** Record edits affect the next deliberate edition.
  No watch-and-rebuild. (The album grew from 35 to 38 records during this research
  alone — staleness is the reading model, made honest by a visible snapshot date and
  per-record source links.)
- **All members by default.** `cut`, `later`, inbox, and sparse records are schema
  states, not completion states; they print unless `-S` drops their group.
- **The vault stays untouched.** The dossier *reads* the album registry; it never
  rewrites `[!records]` bytes (`decisions:cabinets-absorb-catalogs-at-render-time`).

## Alternatives rejected

Consolidated across the reports:

| Approach | Why it loses |
| --- | --- |
| Restyle/fix the current callout only | Complete 4-page *index*; still zero record bodies. Ship as [Phase 0](#phase-0-generic-snapshot-fixes), not as the feature. |
| Expand catalog wikilinks as transclusions | Stale membership; `claim` lives in frontmatter, which embeds never print; walk rails and `## Source` leak; quote-box styling; caps hit the wrong unit. |
| One ref per record | 35–107 reading tasks; no booklet; listen and Highlights lose the claim-map. |
| New command (`bob albums pdf`) or export+create two-step | The use case *is* the Highlights loop inside `ref create`; loses `source_note` provenance; new CLI nouns need membership rules. |
| Chromium/HTML or Typst engine | Settled by `research:202610/area_project_note_reading_pdfs`: Chromium Type 3 damages the Highlights text layer; Typst reopens Lua-filter parity, fonts, listen, catalogs. The spikes prove XeLaTeX suffices. |
| Print the Obsidian card UI | Depends on plugin state; screen cards are not a pagination model. |
| Rewriting vault `[!records]` rows | Mutates bob-owned bytes; forbidden by `decisions:cabinets-absorb-catalogs-at-render-time`. |
| Generated prose article | Changes the author's voice; editorial work, not snapshotting. |

## The album corpus

*What the design must survive.* Live audit, 2026-12-03 (counts drifted during research
as Bryan worked — never hardcode them):

| Album | Records | Walk / index keys | Bodies | Character |
| --- | ---: | --- | --- | --- |
| `sase_blog_zettel` | 35→38 | `walk_by: section`, `index_group_by: section` (agree) | ~14 with `## Notes`, some `## Draft`; `claim` median ~140 chars, max 622 | Manuscript dossier — the acceptance target |
| `eat` | 107 | `walk_by: category`; **no** `index_group_by` (index auto-groups by `status`, `index_by: location` subgroups) | 90/107 carry legacy Zorg `## Source` fences | Large directory — the density/scale target |
| `adventures` | 28 | auto `status` | rich `## Notes`, URLs, dated bullets | Annotated field guide |
| `subscriptions` | 28 | auto `status` | notes + `bob-bank` fence in album body | Structured ledger |
| `podcasts` | 15 | auto `status` | 15/15 legacy `## Source` one-liners | Legacy catalog |
| `movies` / `tv` | 13 / 23 | unset | ~90% empty bodies, 1–3 short fields | Sparse watchlists |

Two consequences: a zettel-only layout fails everywhere else (one-page-per-record
would make `eat` unreadable), and `## Source` fences are migration residue that would
double some dossiers and pollute the code-copy catalog
(`decisions:code-copy-reads-render-time-catalog`).

## Requirement adjustments explicitly called out

The task as written is directionally right but under-specified. These adjustments
change the prompt as stated; each was converged on by multiple researchers:

1. **"Fix how album notes render" → "compile the album's records."** The reading
   object is the member set, not the album note's body. The album note supplies title,
   emoji, `summary:` dek, grouping, and any authored intro prose. Restyling the stored
   index cannot satisfy "all records generate beautifully."
2. **"All records" is an invariant, not an aspiration.** Every Markdown member of the
   album folder appears **exactly once** — as a card, in the Contents, and as a PDF
   bookmark — sourced from the album registry, never from the stored `[!records]`
   callout (which can lag `albums sync`; the filed source said 35 while the folder
   held 37). A render that loses a record **fails**; it never ships a short PDF.
3. **A record is fields plus body.** Render every declared schema field (not just the
   3 `index_facets`) plus the authored body. Omit chrome: walk/nav lines
   (`albums::walk::is_walk_or_nav_line`), the generated teaching intro
   (`render_intro`), the stored `[!records]` callout, frontmatter identity keys, and —
   by default — conservatively-detected legacy `## Source` dumps (an H2 titled
   `Source` whose body is solely one plain/text fence). Every omission is **counted
   loudly** in dry-run output and restorable where it's real content (`-C`).
4. **Scope widens to [Phase 0](#phase-0-generic-snapshot-fixes) generic fixes.**
   Breakable callouts/embeds, backslash escapes, and clip-as-error repair every
   area/project snapshot too, and are the literal "FIX" in the task title.
5. **Scope widens slightly to `NoteKind::Record`.** Once the record-card projector
   exists, `bob ref create sase_blog_zettel/ai_slop` rendering one clean card
   (`RECORD` kicker, album crumb, no walk line) costs ~40 lines.
6. **No new CLI flags in v1.** `-S` selects groups; `-C` restores `## Source` and full
   logs (it never filters members — record status is schema, not GTD); `-M` stays the
   literal-print escape hatch; `-L` narrates the projected dossier. Flags are forever
   (`cli_rules.md`); add a `print:` album key later only if a real album demands it.
7. **"Re-generate" has date-dependent semantics** (see
   [Regenerating the zettel snapshot](#regenerating-the-zettel-snapshot)): `-f overwrite`
   is only eligible for *same-day* vault-note snapshots per `docs/highlights-create.md`
   Recapture; on a later day the correct move is a fresh dated edition plus marking
   the stale `261203` reading `[-]`.
8. **No 20-member cap.** The collection-URL cap is a network bound; an album is a
   folder. Warn (and keep rendering) past ~200 members or ~512 KiB projected Markdown.

## Recommended design

### Phase 0 generic snapshot fixes

*Ship first; ~0.5–1 day.*

1. Rebuild `BobCallout`/`BobEmbed` on `framed.sty`'s `MakeFramed` (already installed
   **and** already declared in `RENDER_TEX_PACKAGES`; `tcolorbox`/`mdframed` are not
   installed) so they break across pages with the same visual.
2. Add the CommonMark backslash-escape construct to the snapshot inline parser so
   `\<` and `` \` `` round-trip once, not twice.
3. Treat `Overfull \vbox … while \output is active` as a **render error** (content was
   clipped), not a width warning.
4. Add `bob-bank` to `QUERY_FENCE_NAMES`.

`cld`'s spike shows Phase 0 alone turns today's broken 2-page PDF into a complete
4-page index — necessary but not sufficient.

### Phase 1 album edition

*The album edition; ~2–3 days.*

**Classification and membership.** Extend `NoteKind` with `Album` and `Record`,
detected from frontmatter (`type: "[[album]]"` / `"[[record]]"`; the
`frontmatter_is_album`/`frontmatter_is_record` helpers already exist in
`projects/scan.rs`). Membership, group order, subgroups, and the trailing
`⚠️ Needs <field>` group come from the canonical album model —
`albums::grouping::group_records` + `title_order` + the `LARGE_GROUP = 12` `index_by`
rule — the same code behind the `[!records]` index. **Read each member's full bytes
exactly once** (via `SourceStore`) and derive both typed fields and body from those
same bytes, so metadata and prose can't tear apart mid-capture
(`records::catalog::staged_record` is a promising existing seam). Re-validate
membership before publication; a changed/added/removed member during capture retries
from a fresh read set rather than shipping a mixed edition. Never hold vault locks
through minutes of typesetting.
[The publication-consistency diagram](#figure-publication-consistency) traces how a
proposed capture loops back to fresh reads when any member changes, and refuses the
create when PDF destinations mismatch frozen membership.

<div id="figure-publication-consistency">

```mermaid
---
title: "Proposed: when can an album edition publish?"
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 24
    wrappingWidth: 260
---
flowchart TD
  READ["`**Frozen read set**<br/>Read each member once`"]
  BUILD["`**Fields + body**<br/>Same frozen bytes`"]
  PDF["`**Rendered PDF**<br/>Record destinations`"]
  CHECK{{"`**Publication checks**<br/>Members + PDF destinations`"}}
  STOP["`**Refuse create**<br/>Report missing stems`"]
  READY["`**Publish edition**<br/>Both checks pass`"]
  READ -.->|"project"| BUILD
  BUILD -.->|"typeset"| PDF
  PDF -.->|"verify"| CHECK
  CHECK -.->|"Any member change:<br/>retry fresh reads"| READ
  CHECK -.->|"Destination mismatch"| STOP
  CHECK -.->|"Unchanged members<br/>and matching destinations"| READY
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class READ,BUILD,PDF,READY focus
  class CHECK decision
  class STOP risk
  class READ,BUILD,PDF,CHECK,STOP,READY proposed
```

_During capture, changed members trigger fresh reads; destination mismatches refuse publication. Both checks must pass._

</div>

**Document anatomy** (projected Markdown stays semantic — fenced divs handled by
`note.lua`/`note.tex`, never raw TeX, so `-L` narration and the write-once source
store stay clean):

1. **Masthead.** Kicker `ALBUM` (with parent crumb, e.g. `ALBUM · SASE Blog`), album
   emoji + display title, `summary:` as serif-italic dek, live tally line
   (`38 zettels · 12 of 18 sections populated · by section`), snapshot date + source
   link. Page 1 opens with content, never a teaching line and whitespace.
2. **Album intro.** Authored prose only; strip generated scaffolding (`Track … with`,
   `Schema: …`, the stored callout, walk lines). If nothing authored remains, no
   synthetic `# Content` section at all. If the machine-owned Records region's
   boundaries are damaged, refuse rather than delete plausible authored text.
3. **Contents.** Grouped record **titles** as internal PDF links with page numbers
   (two balanced columns via `multicol`, which ships in LaTeX's required tools
   bundle), built in `note.lua` *after* `return_links.lua` so TOC links earn no
   spurious return pills. One muted coverage line for empty declared groups
   (`No zettels yet (6): Tools · Fleet · …`) — high-value outline feedback for the
   zettel album. Printed contents from ~6 records up; PDF outline bookmarks
   (group → record) always.
4. **Groups.** H1 per nonempty group in index order, human choice labels with emoji
   and counts; `index_by` subgroups as quiet sub-kickers; `⚠️ Needs <field>` last.
   `\needspace` keeps a heading with its first record; missing subgroup values print
   `No <field>`, never `—` (which becomes `---` under `Ligatures=NoCommon`).
5. **Record cards, three automatic densities** (zero configuration, derived from
   schema + content):
   - **Full entry** (featured prose and/or body): title as bookmarked heading wrapped
     in an `obsidian://` link (charcoal ink, not hyperlink blue); status chip when
     status isn't the grouping field; flowing `·`-separated metadata strip (never
     LaTeX tables — macOS PDFKit's table detector hijacks text selection); the
     featured prose field as a breakable left-bar block (`CLAIM` micro-label +
     full-width serif); then the projected body.
   - **Compact row** (bodyless, 1–4 short fields): title + inline metadata on one
     tight line. Keeps `tv` at 2 pages and `eat` around 14–17.
   - **Bare row** (nothing but a title): single clean line.
   - *Featured-prose rule:* any non-list, non-`suggest` text field whose album-wide
     max length ≥ 80 chars (only `claim` qualifies across all 7 live albums; checked).
   - Placeholder claims (`...`) render as a quiet stub, never an empty quote box.
6. **Record bodies.** Through the existing Obsidian projection with the record as
   source identity (images, Mermaid, code fences, callouts all work; code is cataloged
   at render time per `decisions:code-copy-reads-render-time-catalog`). Record
   `## Notes`/`## Draft` headings demote to small-caps micro-kickers below the record
   title; dated-note prefixes style as muted short dates; anchors are namespaced by
   source stem (`#rec-<stem>`) so two records' `Notes` headings never collide.
7. **Links.** Contents and same-album wikilinks become internal `#rec-<stem>` jumps
   (earning `↩ p. N` return pills automatically); record titles and other vault links
   stay `obsidian://`. A member that is also explicitly embedded elsewhere renders
   fully once; the repeat becomes an internal link.
8. **Footer.** Short title + `n / N`; format the date as `Dec 3, 2026` (the current
   `YYYYMMDD` form emits PUA glyphs for hyphens in the text layer). No running group
   header — the LaTeX mark-timing trap mislabels pages that open mid-group; the
   bookmark sidebar covers navigation.

**Reliability contract:**

- Unreadable listed member, invalid album schema, or incomplete enumeration →
  **refuse the whole create** before installing anything. Readable-but-invalid
  records stay in with a stem-fallback title, a `⚠ invalid frontmatter` chip, and a
  warning. (Resolves `mus`'s skip-and-warn minority position; a silently short
  booklet is this feature's own failure mode.)
- **Coverage check:** after render, compare the PDF's named destinations
  (`pdf_dests::named_dest_pages`) against frozen membership; any mismatch refuses
  with the missing stems. Completeness becomes testable, not aspirational.
- **Composite provenance:** `source_digest` covers the album bytes *plus* each
  member's path + digest in order (today it hashes only the album file, so record
  edits are invisible to provenance). Store the manifest beside the preserved
  projected Markdown (`decisions:reference-sources-are-preserved-write-once`).
- **Dry run** stays pandoc-free and reports the contract:
  `kind: album · records: 38 shown (12 of 18 groups, 6 empty) · 14 expanded · omitted: 90 legacy Source sections (-C restores) · earlier: …`.
- Per-record transclusion caps truncate one oversized card with a warning; the
  one-level 64 KiB embed guard must **not** silently demote a long primary record to
  a link.
- Six verified XeLaTeX gotchas for the implementer: no TikZ/`\href` inside moving
  `\section` arguments (use `\phantomsection\pdfbookmark` + non-moving header
  macros); `framed` for all tall boxes; `\needspace{7\baselineskip}` +
  `\nopagebreak` after record headers; no running group header; `No <field>` not
  `—`; `~↗` (non-breaking) after shortened URLs.

**Ref note and ecosystem.** Keep `ref_type: notes`, the dated stem, parent walk
(album → `sase_blog`), single reading task, intake-at-birth, and coordinated PDF
writes — all unchanged. Add `"summary"` to `COMMON_USER_FIELDS` and stamp the album's
`summary:` into the ref note: the Obsidian Ref Card *already* renders
`frontmatter.summary` as its dek, so this lights up with zero plugin changes. No
Obsidian/Mac Capture work is required to ship the CLI feature. Release rides the
daily train: additive output, no JSON contract break, no `!`, no version/changelog
edits.

**Docs and tests.** Update `docs/highlights-create.md` (vault-note targets: album
edition subsection + the regenerate example) and `docs/records.md` (pointer); read
`sase/memory/docs.md` first. Golden `projected.md` fixtures: a small synthetic album
(groups, notes, `## Source`, walk line, invalid-YAML record, same-album links, code
fence, image, `\<` in a claim), an `eat`-shaped `index_by` case, and a stale-callout
fixture proving the extra folder member still prints. Extend the snapshot corpus gate
to render every vault album asserting coverage, zero Type 3 fonts, and zero clipping.

### Phase 2 and later

*Deliberately deferred.*

- `print:` album key (`omit_sections`, per-status omit) only when a real album asks.
- Ref Card surfacing of `source_note` outside the collapsed Managed drawer
  (bob-plugins) and `source_note`/`summary` in `bob ref show -f json`.
- **Record-aware Highlights** (own research): emit `records.json` (stem → page range)
  beside `code.json` so annotation sync can group highlights under the record they
  landed in instead of `Page 5` — turning "convert annotations into zettels" into a
  click-through. Phase 1's per-record destinations enable this without rework.
- Inlining albums into parent project snapshots (`[!albums]` stays a catalog row).

## Regenerating the zettel snapshot

**Regenerating `sase_blog_zettel_261203`.** Final acceptance step after Phases 0–1 land
and gates pass — not something this research turn performs. Recheck live state first
(`bob ref show`, highlights count, current member census).

- **If landing on the same NY day as the snapshot** (it won't be): `bob ref create
  sase_blog_zettel -f overwrite` replaces in place, preserving stem, id, reading task,
  and archiving authored prose to `ref_history/`.
- **Otherwise (the expected path):** run `bob ref create sase_blog_zettel -d`, then
  the real create. It mints a fresh dated edition (e.g. `sase_blog_zettel_261210`)
  with a new reading task, printing the existing
  `hint: earlier snapshot sase_blog_zettel_261203 is still unread (0 highlights)`.
  Then mark the stale `^ref-sase-blog-zettel-261203` reading task `[-]` — it has zero
  highlights, so nothing is lost. Never bypass the lifecycle by copying bytes over
  `lib/notes/…pdf`; annotated overwrites (not the case here, but in general) run only
  on the Mac under coordinated writes (`decisions:open-pdf-writes-are-coordinated`).
- A fresh edition is *desirable* anyway: the album gained records since `261203` was
  cut, and a dated new edition is the system's honest answer to a stale snapshot.
- *Optional later enhancement, not part of this fix:* allowing cross-day overwrite of
  a 0-highlight vault-note snapshot would stop unread dated editions from piling up,
  but it cuts against deliberate dated identity — raise separately if the pile-up
  annoys.

**Acceptance for the regenerated zettel edition:** kicker `ALBUM · SASE Blog`; summary
dek present; no teaching line, walk rails, or `.base` link; contents lists every live
member grouped by the populated `section` values with working internal jumps; every
card carries full claim text (no ellipsis) plus whatever body exists; all `## Notes`
bodies print; coverage check passes at the live member count (35→38 during research —
assert against the folder, never a frozen number); fonts all CID Type 0; and on the
Mac: select a wrapped claim in Highlights, annotate across a page boundary, follow an
internal link and a source link, and sync the annotation back. A dry run on `eat`
reports ~107 records, 90 `## Source` omissions, and renders around 14–17 pages.

## Open questions for Bryan

*Defaults already chosen.*

1. **`eat` reading order:** accept the status-grouped index default, or set
   `index_group_by: category` on `eat.md` so both the Obsidian index and the PDF read
   as a dining guide? *(Recommended: set the key — data change, no code fork.)*
2. **Legacy `## Source` suppression** (90/107 `eat`, 15/15 `podcasts`), restorable via
   `-C` — confirm the default-off. *(Recommended: suppress, loudly counted.)*
3. **Contents style:** grouped titles + page numbers (recommended) vs grk's
   record-level claim-map — a taste call; claims appear on cards either way.

## Where the researchers disagreed and the resolutions

1. **PDF grouping: `walk_by` (grk) vs the index (cdx, cld, mus, gem).** → **Index
   order** (`index_group_by`/auto group field + `index_by` + `title_order`). The
   contents page *replaces* the index, so it should read the same as the album note;
   one semantic authority prevents drift. Verified: the zettel sets both keys to
   `section`, so the acceptance album is unaffected. For `eat` (walks by category,
   indexes by status) the index default gives a To-try/Liked packet; if Bryan prefers
   a category-ordered dining guide, setting `index_group_by: category` on `eat.md`
   fixes the PDF *and* the Obsidian index together — a one-line vault change, not a
   code fork ([open question 1](#open-questions-for-bryan)).
2. **Regeneration mechanics: `-f overwrite` always (grk) / `-N <old> -f overwrite`
   cross-day (gem) vs same-day-only (cld, cdx).** → **Same-day-only is the contract.**
   Verified in `docs/highlights-create.md` Recapture: `-f overwrite` applies to
   "same-day vault-note snapshots"; a new-day snapshot is an ordinary dated create.
   See [Regenerating the zettel snapshot](#regenerating-the-zettel-snapshot).
3. **Contents density: claim-map (grk) vs titles+pages (cld) vs groups-only (cdx,
   gem) vs keep the old index (mus).** → **Grouped titles with page numbers.** Claims
   live once, on the cards (as deks), not duplicated in a multi-page contents; groups
   alone under-serve a 38-record booklet. Adopted gem's empty-group coverage line.
   Exact thresholds (when to print contents at all) are specimen-tuning, not config.
4. **Damaged members: skip-and-warn (mus) vs fail-closed (cdx, cld, grk).** →
   **Fail-closed** for unreadable members plus the destination coverage check;
   readable-but-invalid records stay in with explicit diagnostics. Today's failure was
   silent; the invariant is cheap.
5. **`-C` semantics: no-op warning (mus' table) vs restore-`## Source` (gem, mus §9).**
   → `-C` restores suppressed `## Source` sections and full logs; it never filters
   membership (grk's ADJ-9 holds: record status is schema, not a task state).

## Report provenance

**Consolidated report** · lead researcher · 2026-12-03

- **Task:** `bob#^fix-ref-album-notes` — "Fix how `bob ref create` renders album notes!
  All records generate beautifully in the PDF; re-generate
  `[[sase_blog#^ref-sase-blog-zettel-261203]]`."
- **Inputs:** five independent swarm reports (`__cdx`, `__cld`, `__grk`, `__mus`,
  `__gem`, siblings in this directory) plus my own verification against bob-cli
  `master` at `2cd09bff`, the live vault (read-only), `docs/highlights-create.md`, and
  the decisions roster.
- **Governing decisions:** `decisions:references-are-ingested-at-birth`,
  `decisions:reference-sources-are-preserved-write-once`,
  `decisions:reference-ids-follow-file-stems`,
  `decisions:reference-renames-keep-identity`,
  `decisions:open-pdf-writes-are-coordinated`,
  `decisions:code-copy-reads-render-time-catalog`,
  `decisions:cabinets-absorb-catalogs-at-render-time`, plus the release-train gotcha
  (`decisions:bob-cli-releases-ride-a-daily-train`).
- Sibling reports: `album_reading_editions__{cdx,cld,grk,mus,gem}.md` (with their
  asset/spike directories alongside). `cld` and `gem` contain the empirical render
  spikes and page images; `cdx` the consistency/freeze semantics and accessibility
  caveats; `grk` the walk-order dissent, chrome inventory, and PUA-hyphen find; `mus`
  the decision/doc cross-check and omit-loudly contract.
- My own verification this turn: `NoteKind` (`classify.rs:40`), `note.tex:124,128`
  minipages, `QUERY_FENCE_NAMES` (`obsidian.rs:139`), `COMMON_USER_FIELDS`
  (`mod.rs:270`), `albums/grouping.rs` (`group_records`, `title_order`,
  `LARGE_GROUP`), `albums/walk.rs` (`is_walk_or_nav_line`, `render_walk_line`),
  `albums/create.rs` (`render_intro`), `records/catalog.rs` (`staged_record`),
  `docs/highlights-create.md` (vault-note targets §82–170, Recapture §1134–1200),
  `~/bob/sase_blog_zettel.md` and `~/bob/eat.md` frontmatter, `bob#^fix-ref-album-notes`,
  and the decisions roster.
- Figure: `album_edition_pipeline.{mmd,svg,png}`, rendered with mermaid-cli 12.0.0
  under the Highlights PDF config (DejaVu Sans, `securityLevel: strict`); SVG
  676 × 745 px, fit 96.6%.
