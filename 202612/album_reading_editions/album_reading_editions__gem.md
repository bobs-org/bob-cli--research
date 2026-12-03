# Album Notes as Reference Notes and Reading PDFs

**Status:** Design Research & Recommendation  
**Date:** 2026-12-03  
**Context:** `~/bob/bob.md#^fix-ref-album-notes`, `~/bob/sase_blog.md#^ref-sase-blog-zettel-261203`  
**Governing Decisions:** `decisions:references-are-ingested-at-birth`, `decisions:reference-sources-are-preserved-write-once`, `decisions:reference-ids-follow-file-stems`, `decisions:reference-renames-keep-identity`, `decisions:open-pdf-writes-are-coordinated`, `decisions:code-copy-reads-render-time-catalog`, `decisions:prose-notes-are-owned-prose`  
**Related Research:** `research:202610/area_project_note_reading_pdfs/area_project_note_reading_pdfs__final.md`, `research:202611/album_index_group_by_section/album_index_group_by_section.md`

---

## Executive Summary

**Verdict: Yes — build this, and build it as a first-class `NoteKind::Album` inside the existing `note_snapshot` Pandoc + XeLaTeX pipeline.**

Today, running `bob ref create sase_blog_zettel` produces a two-page PDF (`lib/notes/sase_blog_zettel_261203.pdf`) that is broken in six compounding ways: the album falls through to `NoteKind::Ordinary`, none of its 38 record notes are ever loaded, the entire generated `[!records]` index callout wraps inside an unbreakable `\begin{minipage}` that leaves page 1 85% blank and silently clips ~20 zettels off the bottom of page 2, double-escaped Markdown prints raw backslashes (`\'#research_swarm\'`, `Turn \< Session`), vault scaffolding leaks into a synthetic `Content` section, and the resulting ref note drops the album's `summary:` dek.

**Why the idea is fundamentally strong — with clear eyes on its trade-offs:** Turning an album into a reading PDF unlocks something Obsidian's card grid and Bases table cannot do: a linear, print-typeset editorial pass over an entire structured collection (reading `sase_blog_zettel` end-to-end in Highlights, sketching `#task` revision notes in the margins, or listening via `-L/--listen`). Its real risks — snapshot drift on living albums, a one-way annotation loop back to individual record files, and huge structural heterogeneity across the vault's 7 live albums (from 2-field watchlists like `tv` to 622-character prose `claim` + `## Draft` essays in `sase_blog_zettel` to 107-record Zorg-migrated restaurants in `eat`) — are all solvable through clean design defaults rather than configuration knobs.

**Recommended solution at a glance:**
1. **Promote `NoteKind::Album` (plus low-cost `NoteKind::Record`)** in `src/native/highlights_ref/note_snapshot/` instead of patching callouts or inventing a second rendering engine.
2. **Reuse the album domain model directly:** parse the album with `albums::parse_album_declaration`, load members via `records::RecordCatalog`, and order them via `albums::grouping::group_records` (`index_group_by`, `index_by` subgroups over 12 items, `⚠️ Needs <field>` last).
3. **Render adaptive, zero-config record dossiers** that flex gracefully across all three album archetypes in the vault:
   - *Manuscript / prose-field albums* (`sase_blog_zettel`): full-width serif breakable `CLAIM` left-bar block + projected `DRAFT`/`NOTES` bodies + clickable `obsidian://` record titles + internal cross-record `#rec-<stem>` jumps with automatic `↩ p. N` return pills.
   - *Rich multi-field albums* (`adventures`, `subscriptions`, `podcasts`, `eat`): flowing muted-key metadata strips + cleaned bodies (suppressing legacy Zorg single-fence `## Source` dumps by default, restorable via `-C/--closed`).
   - *Sparse catalog / watchlist albums* (`movies`, `tv`): compact inline metadata beside the record title so 23 TV shows read cleanly across 2 crisp pages instead of bloated half-empty cards.
4. **Ship with zero new TeX packages and full Highlights PDFKit fidelity:** stay on Pandoc + XeLaTeX with the existing bundled static fonts (`Source Serif 4`, `Inter`, `Inter Display`, `JetBrains Mono`, `Noto Emoji`) and already-declared `framed.sty` + `bookmark.sty`. Fix `BobCallout` and `BobEmbed` in `note.tex` to use breakable `framed.sty` rules at the same time so tall callouts never clip on *any* note.
5. **Upgrade the Ref Note & CLI surface with restraint:** keep `ref_type: notes`, stamp the album `summary:` into ref-note frontmatter (so Obsidian's `Ref Card` renders the dek automatically), compute a composite `source_digest` over the album plus included records, let `-S/--section` match group titles without emoji or by choice key, and preserve full compatibility with `bob ref code`, `bob ref links`, `-L/--listen`, and `-f overwrite`.

**Empirical proof:** A working end-to-end Pandoc + XeLaTeX prototype using only bundled fonts and already-installed `RENDER_TEX_PACKAGES` compiled **all 7 real albums in `~/bob/` (252 live records)** in 3.6–5.6 seconds each with **0 missing glyphs and 0 overfull boxes**.

---

## 1. Root-Cause Diagnosis: Why `sase_blog_zettel_261203.pdf` Failed

Direct inspection of `~/bob/lib/notes/sase_blog_zettel_261203.pdf`, `~/bob/ref/notes/sase_blog_zettel_261203.md`, its preserved `source.md`, and the snapshot pipeline in `src/native/highlights_ref/note_snapshot/` exposes six distinct failure mechanisms. Fixing only one of them (e.g., making callouts breakable) would still yield an ugly, lossy PDF.

### 1.1 Structural Blindness in Classification
In `src/native/highlights_ref/note_snapshot/classify.rs:414-430`, `classify_note_kind()` inspects frontmatter for `area` and `project` only:

```rust
pub(crate) enum NoteKind {
    Ordinary,
    Area,
    Project,
    TerminalProject,
}
```

An album note carries `type: "[[album]]"` (plus `records_dir`, `schema`, `index_group_by`, `walk_by`, `summary`), none of which are recognized. It falls through to `NoteKind::Ordinary`, which stamps a generic `NOTE` kicker, omits the `summary:` dek from the masthead, drops `bob-meta` / `bob-stats`, and treats the album file as plain markdown prose.

### 1.2 Record Notes Are Never Loaded
An album file like `~/bob/sase_blog_zettel.md` only stores its frontmatter schema, intro text, and the generated `[!records]` summary index callout. None of the actual record notes under `sase_blog_zettel/*.md` are opened. Consequently:
- Every record's `## Draft` and `## Notes` sections are completely absent from the PDF.
- Embedded images, Mermaid diagrams, code fences, and cross-record links inside record notes never appear.
- Schema fields outside the 3-facet index cap (such as `claim` on albums where other facets take precedence, or `url`, `notes`, `location`, `price`, `recommended_by` across other albums) are truncated or missing.

### 1.3 Catastrophic Unbreakable `minipage` Overflow (`note.tex:124, 128`)
`src/native/highlights_ref/note_snapshot/note.tex` defines both `BobEmbed` (line 124) and `BobCallout` (line 128) using nested `\begin{minipage}` blocks:

```latex
\newenvironment{BobCallout}[1]{\par\medskip\noindent\begin{minipage}{\linewidth}
  \textcolor{BobEmbedRule}{\vrule width 2pt}\hspace{0.6em}
  \begin{minipage}{\dimexpr\linewidth-2pt-0.6em\relax}}
  {\end{minipage}\end{minipage}\par\medskip}
```

A LaTeX `minipage` **cannot break across pages**. Because the `[!records]` index callout is taller than the remaining space on page 1, XeLaTeX pushes the entire callout to page 2 — leaving **~85% of page 1 blank** — and because the 35-item index is taller than a full letter page, the box collides with the page-2 footer and **silently clips ~20 zettels completely off the bottom of page 2**. Note that this latent bug affects *any* note snapshot containing a tall Obsidian callout or tall `![[...]]` embed, not just albums.

### 1.4 Double-Escaping Corruption on Index Text
`src/native/albums/index.rs` builds `[!records]` bullet lines through `inert_text()`, which backslash-escapes Markdown metacharacters inside single-line index rows (writing `` \`#research_swarm\` `` and `Turn \< Session \< Clan \< Tribe`). When the ordinary-note snapshot projects that file, `obsidian.rs` preserves those backslashes as literal text and `serialize.rs` escapes them again. The rendered PDF prints corrupted artifacts like `\'#research_swarm\'` and `Turn \< Session \< Clan \< Tribe`. Reading the record frontmatter and bodies directly eliminates this entire class of escaping bugs.

### 1.5 Vault Scaffolding and Live-Widget Leaks
Album notes contain Obsidian-only chrome that makes no sense in a printed reading PDF:
- Generated scaffolding lines such as `Track zettels with \`Name @sase_blog_zettel/\`; browse every record in [[sase_blog_zettel.base]].` and `Schema: \`bob records show sase_blog_zettel\`.`.
- Live plugin fences like ```` ```bob-bank ```` in `subscriptions.md`: `QUERY_FENCE_NAMES` in `note_snapshot/obsidian.rs:139-140` lists only `["dataview", "dataviewjs", "tasks", "task", "base"]`, so `bob-bank` dumps raw YAML config into the PDF as a code block.
- Because `sase_blog_zettel.md` has no headings outside the callout, `bob.rs` wraps all pre-callout text under a synthetic `# Content` heading.

### 1.6 Ref-Note & `Ref Card` Fidelity Gaps
Comparing `~/bob/ref/notes/sase_blog_zettel_261203.md` against `bob-plugins/plugins/bob-ledger-tools/src/249q-plugin-ref-note-card-model.js` reveals three subtle gaps:
- **`summary:` is dropped:** `Ref Card` (`249q-plugin-ref-note-card-model.js:217`) already displays `frontmatter.summary` prominently as the card's subtitle/dek! Yet `COMMON_USER_FIELDS` (`src/native/highlights_ref/mod.rs:270-283`) does not include `"summary"`, and `bob ref create` never carries the album's `summary:` field into the marker/ref-note frontmatter.
- **`source_digest` misses record edits:** `SnapshotPlan::source_digest` (`plan.rs:107`) hashes only the album `.md` file. Editing a zettel's `claim` or `## Draft` changes zero bytes in the album file if the index callout wasn't regenerated, making provenance digests blind to actual content changes.
- **`source_note` is buried:** On the ref note itself, `source_note: "[[sase_blog_zettel]]"` is stored in frontmatter, but `Ref Card` hides it inside the collapsed `Managed` drawer (`249q:105`) and `bob ref show -f json` omits it from its JSON payload.

---

## 2. Critique of the Plan & Justified Requirement Adjustments

Before designing the implementation, it is worth stepping back and challenging the premise: **is rendering album notes into ref notes and PDFs actually a good idea?**

### 2.1 Where This Idea Genuinely Shines
For albums like `sase_blog_zettel` (a 38-zettel book/blog outline with thesis `claim` statements and `## Draft` prose) or `adventures` / `subscriptions` (collections you periodically audit), turning an album into a ref PDF delivers four capabilities Obsidian cannot match:
1. **Linear editorial reading:** You can read an entire argument arc (`Intro` → `History` → `Architecture` → `Memory` → `Workflows` → `Critique`) front-to-back in Highlights on Mac or iPad, spotting redundant claims, narrative gaps, and ordering problems in one sitting.
2. **Margin-to-task feedback via Highlights:** Highlights annotations sync back into `ref/notes/<stem>.md`, where you can tag revision items with `#task` (just like `ref/notes/sase_blog_261116.md`), turning a reading session directly into actionable vault tasks without context-switching across 38 separate files.
3. **Audio listening (`-L/--listen`) and code/link catalogs for free:** Because `bob ref create` stores the projected Markdown in `.bob/ref-sources/notes/<stem>--<hash>/source.md`, `bob ref code`, `bob ref links`, and `-L/--listen` narration automatically cover every record in the album.
4. **Dated editorial checkpoints:** Because snapshots follow `decisions:reference-sources-are-preserved-write-once`, `sase_blog_zettel_261203` becomes a durable checkpoint of how the outline stood on Dec 3 — while later snapshots (`sase_blog_zettel_261220`) let you compare progress over time.

### 2.2 Honest Risks & Failure Modes
The plan is **not** free of traps. Four structural tensions must be designed around explicitly:

1. **Living-collection staleness (the "PDF drift" trap):** Unlike an external article or a completed meeting, albums are living databases (`sase_blog_zettel` grew from 35 to 38 zettels during this investigation alone). A PDF snapshot is frozen at creation time. *Mitigation:* Make the snapshot date, live tally, and one-click `obsidian://` deep link back to every individual record file prominent; support smooth re-snapshot via `-f overwrite` and make composite `source_digest` honest about what was captured.
2. **One-way annotation loop:** Highlights sync writes annotations into `ref/notes/sase_blog_zettel_261203.md`, **not** back into `sase_blog_zettel/foo.md`. Readers who want to edit a zettel after reading a highlight must jump to the record file. *Mitigation:* Make every record's PDF title a direct `obsidian://open?...` link to that exact record note (styled cleanly in dark charcoal ink, never noisy hyperlink blue) so one click opens the right file in Obsidian.
3. **Extreme corpus heterogeneity across the 7 live albums:** Auditing all 7 albums (252 records) in `~/bob/` proves that a single rigid card layout fails badly:

| Album | Records | Grouping (`index_group_by` / auto) | Fields | Bodies & Special Characteristics | Natural Archetype |
|---|---:|---|---|---|---|
| `sase_blog_zettel` | 38 | `section` (18 choices, 6 empty) | `claim` (prose, median ~140c, max 622c), `status`, `section` | 15+ records have `## Draft`/`## Notes`, 20+ claim-only; cross-links between zettels | **Manuscript / Essay Dossier** |
| `adventures` | 28 | `status` (auto) | `location`, `url`, `recommended_by`, `when`, `notes` | Rich `## Notes` on ~50% of records, URLs, dated bullets | **Annotated Field Guide** |
| `subscriptions` | 28 | `status` (auto) | `cadence`, `cost`, `category`, `url`, `payment`, `notes` | `bob-bank` fence in album body; structured financial metadata + notes | **Structured Ledger** |
| `podcasts` | 15 | `status` (auto) | `url`, `host`, `category`, `legacy` (`lid`, `zorg_id`) | 15/15 have legacy Zorg `## Source` (` ```text ` dump) | **Annotated Catalog (Legacy)** |
| `eat` | 107 | `status` (auto) + `index_by: location` (>12 items) | `cuisine`, `location`, `meal`, `url`, `recommended_by`, `legacy` | 90/107 have legacy Zorg `## Source` raw dumps; large group triggers `index_by` subgroups | **Large Multi-Facet Directory** |
| `movies` | 13 | `status` (auto) | `recommended_by`, `year`, `streaming` | 90%+ empty bodies; 1–3 short fields | **Sparse Watchlist** |
| `tv` | 23 | `status` (auto) | `recommended_by`, `streaming`, `seasons` | 90%+ empty bodies; 1–2 short fields | **Sparse Watchlist** |

4. **Legacy Zorg `## Source` noise:** In `eat` (90/107 records) and `podcasts` (15/15 records), nearly every record ends with a legacy Zorg migration dump (`## Source` containing a single ` ```text ` code fence of raw org-mode lines). Printing those verbatim turns a clean 17-page dining guide into a ~40-page wall of monospace noise.

### 2.3 Justified Requirement Adjustments (Clearly Called Out)

Based on the audit above, I recommend **seven explicit adjustments** to the initial task assumptions (`^fix-ref-album-notes`):

| # | Original Assumption | Recommended Adjustment | Justification |
|---|---|---|---|
| **A1** | *"All records generate..."* literally means every declared schema group and every raw section prints verbatim. | **Omit empty groups from the dossier body** (listing empty `index_group_by` choices in a single muted coverage line under Page-1 Contents, e.g., `No zettels yet (6): Tools · Fleet · ...`) and **omit legacy Zorg single-fence `## Source` sections + `record.legacy` keys by default** (restorable via `-C/--closed`). | Printing 6 empty sections in `sase_blog_zettel` wastes space and breaks narrative flow, yet knowing *which* blog sections still lack zettels is high-value editorial feedback on Page 1. Suppressing 105 legacy Zorg dumps keeps `eat` and `podcasts` crisp without throwing away data (opt-in via `-C`). |
| **A2** | Treat all albums with one fixed template (or force users to configure per-album PDF YAML). | **Use automatic, deterministic 3-density adaptation** driven purely by existing schema + content (no new required frontmatter keys): featured prose block for long-text fields (e.g., `claim`), full entry for body-bearing records, compact single-row inline metadata for bodyless sparse records (`tv`, `movies`). | Zero configuration burden and works immediately for future albums. Measured result: `tv` (23 records) fits cleanly on 2 pages while `sase_blog_zettel` (38 records) reads like a 10-page literary book outline. |
| **A3** | Only `bob ref create <album>` needs special handling. | **Also handle `NoteKind::Record` (`type: "[[record]]"`) in the same pass** (minimal incremental code sharing the exact record formatter) and **fix `BobCallout` / `BobEmbed` page-breaking globally in `note.tex`**. | Sharing the record formatter gives single-record snapshots clean mastheads, field strips, and `CLAIM` blocks almost for free, and replacing `\begin{minipage}` in `note.tex:124,128` with breakable `framed.sty` rules eliminates silent PDF truncation across *all* note snapshots. |
| **A4** | Album PDFs might need a new `ref_type: albums` shelf or new CLI flags. | **Keep `ref_type: notes` and add zero new CLI flags.** Reuse `-S/--section` (upgraded to match emoji-free titles and choice keys), `-C/--closed` (re-includes legacy `## Source` and terminal/closed statuses if filtered), `-M/--plain`, `-L/--listen`, and `-f overwrite`. | Preserves identity compatibility with existing `sase_blog_zettel_261203` (`decisions:reference-ids-follow-file-stems`, `decisions:reference-renames-keep-identity`), respects `sase/memory/cli_rules.md` (no unnecessary flags), and keeps the shelf taxonomy simple. |
| **A5** | Re-generating `[[sase_blog#^ref-sase-blog-zettel-261203]]` is always `bob ref create sase_blog_zettel -f overwrite`. | **Flag the date-stem nuance explicitly:** on `2026-12-03` itself, `-f overwrite` targets `sase_blog_zettel_261203`; on **any later date**, default dated stems rotate (`sase_blog_zettel_261204+`), so updating the existing `261203` ref in place requires `-N sase_blog_zettel_261203 -f overwrite` (optionally `-T "SASE Blog Zettel · 2026-12-03"`). | Prevents accidentally creating a duplicate ref note while leaving `sase_blog_zettel_261203` stale when the implementation lands after Dec 3. |
| **A6** | "Make excellent ref notes" only requires fixing the PDF. | **Upgrade ref-note frontmatter (`summary:`) and composite `source_digest` in `bob-cli`**, and track **optional `Ref Card` `source_note` surfacing (`bob-plugins` + `bob ref show -f json`) as a clean companion follow-up**. | Stamping `summary:` immediately lights up `Ref Card`'s existing dek slot with zero plugin changes; surfacing `source_note` outside the collapsed `Managed` drawer is nice polish but crosses repo boundaries (`bob-plugins`) and shouldn't block the core `bob-cli` change. |
| **A7** | Records link out to Obsidian only. | **Resolve links between two records inside the same album to internal PDF anchors (`#rec-<stem>`)**, while keeping record titles and external-vault links as clickable `obsidian://` deep links. | Cross-record references inside `sase_blog_zettel` become instant in-PDF jumps that automatically gain Highlights-friendly `↩ p. N` return pills from `return_links.lua`, while non-member vault links still open in Obsidian. |

---

## 3. Architectural Alternatives Evaluated

Five concrete architectures were weighed against the existing `bob-cli` codebase, governing decisions, and the prior reading-PDF study (`research:202610/area_project_note_reading_pdfs/area_project_note_reading_pdfs__final.md`):

| Approach | Summary | Strengths | Fatal / Major Drawbacks | Verdict |
|---|---|---|---|---|
| **1. Patch `BobCallout` only** | Replace `minipage` in `note.tex:128` with `framed.sty` leftbar; unescape `[!records]` text. | Tiny diff (~30 lines). Stops page-2 clipping immediately. | Still renders only the 3-facet index summary — **zero `## Draft` / `## Notes` bodies**, truncated claims, no images/diagrams, generic `NOTE` masthead, vault scaffolding still leaks. Does not meet the "all records generate beautifully" goal. | **Reject** (though *do* fold the breakable `BobCallout` fix into the recommended solution). |
| **2. General `![[...]]` transclusion expansion** | Have the album file embed records via transclusion or auto-inject `![[record]]` blocks. | Reuses `transclusion.rs`. | `transclusion.rs` enforces a 1-level embed cap, wraps every embed in a heavy `BobEmbed` indented frame, knows nothing about `schema` / `index_group_by` / `claim` blocks / sparse inline rows, and strips frontmatter fields. Visually awful for 28–107 records. | **Reject.** |
| **3. Chromium HTML/CSS (`paged.js` / headless Chrome)** | Generate semantic HTML + CSS Paged Media for rich grid/card layouts. | Familiar CSS styling; flexbox/grid cards. | **Disqualified by prior empirical research** (`research:202610/area_project_note_reading_pdfs`): Skia + variable woff2 causes 2.4–6.4% Highlights quote word-splitting on macOS PDFKit, adds a heavyweight browser dependency, and drifts from all other `bob ref` PDFs. | **Reject.** |
| **4. Typst rendering engine** | Add Typst templates specifically for albums. | Fast compilation (~200 ms), clean scripting. | Introduces a **second PDF engine, toolchain check, Lua-filter parity problem** (`return_links.lua`, `code_catalog` per `decisions:code-copy-reads-render-time-catalog`, `-L/--listen`, `table_layout`), and visual divergence from `note_snapshot` and `meeting_profile`. | **Reject.** |
| **5. First-class `NoteKind::Album` inside `note_snapshot/`** | Classify `type: "[[album]]"` in `classify.rs`, assemble an album `SnapshotView` via `albums::grouping` + `records::RecordCatalog`, render through existing `note.tex` + `note.lua` + `render_note_pdf`. | **Zero new dependencies or TeX packages**; 100% Highlights PDFKit text fidelity; inherits `return_links.lua`, `code_catalog`, `-L/--listen`, Mermaid diagram rendering, image downscaling, `GlyphCoverage`, and `source.md` provenance automatically; compiles 252 live records in 3.6–5.6s. | Requires careful XeLaTeX macro engineering (`framed.sty`, `\pdfbookmark`, `\needspace`) and keeping `note.lua` / `note.tex` clean. (Both already proven in our working prototype.) | **Recommended.** |

### 3.1 Pipeline Contrast: Today vs. Proposed

```mermaid
---
title: "How does bob ref create render an album note?"
accTitle: "Album note snapshot pipeline, today versus proposed"
accDescr: "Today an album is classified as an ordinary note so only its records index renders inside an unbreakable callout box. The proposed pipeline classifies NoteKind::Album, projects all record notes in schema order, and renders a breakable dossier through the existing Pandoc and XeLaTeX engine."
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 18
    wrappingWidth: 220
---
flowchart TB
  subgraph PROPOSED["Proposed: first-class NoteKind::Album"]
    direction TB
    P_IN["`**bob ref create album**<br/>Detects type: [[album]]`"]
    P_DATA["`**Album + RecordCatalog**<br/>Groups via index_group_by`"]
    P_PROJ["`**Album SnapshotView**<br/>Adaptive fields + bodies`"]
    P_PDF["`**Pandoc + XeLaTeX**<br/>Breakable dossier PDF + ref`"]
    P_IN ==>|"NoteKind::Album"| P_DATA
    P_DATA ==>|"per-record syntax"| P_PROJ
    P_PROJ ==>|"zero new TeX pkgs"| P_PDF
  end
  subgraph TODAY["Today: ordinary-note fallthrough"]
    direction TB
    T_IN["`**bob ref create album**<br/>Reads album .md only`"]
    T_KIND["`**NoteKind::Ordinary**<br/>Drops schema and summary`"]
    T_BOX["`**Unbreakable BobCallout**<br/>Clips records off page 2`"]
    T_IN -->|"falls through"| T_KIND
    T_KIND -->|"prints index text"| T_BOX
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class T_IN,P_IN focus
  class T_KIND,T_BOX risk
  class P_DATA,P_PROJ,P_PDF outcome
  class P_DATA proposed
  class P_PROJ proposed
  style TODAY fill:none,stroke:#C0392B
  style PROPOSED fill:none,stroke:#2E7D4F
```

*Figure 1 — Today (`left`, red), an album falls through `classify_note_kind` to `NoteKind::Ordinary` and prints only its generated `[!records]` callout inside an unbreakable `\begin{minipage}` box. In the proposed architecture (`right`, green; dashed boxes mark the new album projection seam), `NoteKind::Album` loads the album schema and `RecordCatalog`, orders records with the shared `albums::grouping` module, and feeds a breakable dossier `SnapshotView` into the existing Pandoc + XeLaTeX engine with zero new TeX packages.*

### 3.2 Why Not a Separate `album_profile/` Sibling to `meeting_profile/`?
`meeting_profile/` exists because meeting dossiers start from structured external inputs (Google Calendar events, Gmail threads, attendee notes) rather than a single vault markdown note. An album note *is* a vault note routed through `note_snapshot`: it shares the exact same `SourceStore`, `AttachmentIndex`, `project_obsidian_syntax`, Mermaid/image budgeting, bundled fonts, `GlyphCoverage`, `note.tex` typography, `return_links.lua`, and `code_catalog` pipeline. Adding a dedicated `src/native/highlights_ref/note_snapshot/album.rs` module (plus additive macros/handlers in `note.tex` and `note.lua`) avoids duplicating ~1,500 lines of profile plumbing while keeping album logic cleanly isolated from area/project task-lane logic.

---

## 4. Visual & Typographic Design Specification

The aesthetic goal is **editorial print clarity aligned with Bob's existing `note.tex` and `meeting.tex` family** — warm, calm, scannable, and designed specifically for **reading and highlighting in Highlights on macOS/iOS**, not mimicking an Obsidian dark-mode UI card grid.

### 4.1 Hard Environment & PDFKit Constraints (Verified)
1. **Zero new TeX packages:** Checking the installed TinyTeX environment via `kpsewhich` confirmed that `tcolorbox.sty` and `mdframed.sty` are **not** installed, whereas **`framed.sty` and `bookmark.sty` are already installed and already declared in `render_tex::RENDER_TEX_PACKAGES`** (`src/native/highlights_ref/render_tex.rs:129, 137`), alongside `titlesec.sty`, `enumitem.sty`, `fancyhdr.sty`, `lastpage.sty`, `refcount.sty`, `xurl.sty`, `needspace.sty`, and `tikz.sty`. The entire album aesthetic builds strictly on this existing package set.
2. **Bundled static fonts only:** `Source Serif 4` (body & featured claims), `Inter Display` (display title & group headings), `Inter` (kickers, metadata strips, badges, TOC, running footers), `JetBrains Mono` (code spans/blocks), and `Noto Emoji` (via `note.lua`'s cmap-driven `GlyphCoverage` wrapper). Zero variable fonts → zero PDFKit word-splitting.
3. **Never use LaTeX tables for record metadata or prose fields:** As documented in `research:202610/area_project_note_reading_pdfs`, macOS 26 PDFKit's visual table detector hijacks text-selection drags across tabular grids. All record metadata uses flowing inline text (`·`-separated), and all prose claims use breakable `framed.sty` left-bar blocks — 100% linear reading order for Highlights selection.

### 4.2 Page 1: Editorial Masthead, Intro Prose, and Contents
1. **Masthead (consistent with `note.tex` & `meeting.tex`):**
   - **Kicker:** `ALBUM` (or `ALBUM · <PARENT DISPLAY>` when `parent:` is set, e.g., `ALBUM · SASE BLOG`), tracked uppercase Inter 7.5pt in accent indigo (`BobNextWip`).
   - **Display Title:** Inter Display 26pt in charcoal (`BobInk`), e.g., `SASE Blog Zettel`.
   - **Dek:** Album `summary:` in 13pt Source Serif 4 italic (skipped gracefully if absent).
   - **Tally & Snapshot Line:** Compact Inter 8.5pt muted line mirroring `albums::grouping` tallies, e.g.:
     `38 zettels · 12 of 18 sections populated · 29 drafted · 9 outline`  
     followed by `Snapshot 2026-12-03 · Source: sase_blog_zettel.md` (with `sase_blog_zettel.md` clickable via `obsidian://`).
   - **Signature Accent Rule:** A crisp `2.4em × 1.5pt` accent bar (echoing `meeting.tex`) above a subtle full-width `0.5pt` rule.
2. **Album Intro Prose (cleaned):**
   - Preserve any genuine author-written prose from the album note body (outside the `[!records]` callout).
   - Strip generated scaffolding lines:
     - `Track <item>s with ...; browse every record in [[<stem>.base]].`
     - `Schema: \`bob records show <slug>\`.`
     - The generated `[!records]` callout itself (since the dossier *is* the expanded records).
     - Live query fences (including newly added `"bob-bank"` in `QUERY_FENCE_NAMES`).
     - If nothing meaningful remains after stripping scaffolding, emit **no** synthetic `# Content` section at all.
3. **Compact Page-1 `CONTENTS` (for albums with ≥2 non-empty groups):**
   - Built inside `note.lua` **after** `return_links.lua` runs (identical to `note.lua:18-19`), so TOC links jump smoothly to `#group-<slug>` with **zero** spurious `↩ p. N` return pills on group headers.
   - Styled as a calm two-column or clean dotted-leader list (`Group Name` · `count` ····· `p. N`).
   - **Quiet coverage line for empty `index_group_by` choices:** When an album sets `index_group_by` (like `sase_blog_zettel`'s 18-section `section` field) and some declared choices have zero records, print one unobtrusive muted line beneath Contents:
     `No zettels yet (6): Tools · Fleet · Evaluation · Security · Future · Appendix`
     This gives immediate editorial visibility into outline gaps without polluting the reading flow with empty pages.

### 4.3 Grouping, Subgrouping, and Ordering (100% Parity with `bob albums`)
Use `albums::grouping::group_records` directly so the PDF never drifts from `bob albums` or the Obsidian `[!records]` callout:
- **Primary groups:** Use `index_headings` when `index_group_by` is set (`section` on `sase_blog_zettel`), else `group_field` (`status` or first choices field), else `ungrouped` (title-then-path order).
- **Group header typography:** Inter Display 15pt charcoal with an inline right-aligned muted item count (`6 zettels`), bottom hairline (`0.5pt BobRule`), and `\needspace{9\baselineskip}` so a group heading is never stranded at the bottom of a page without its first record.
- **Subgroups (`index_by`):** Triggered identically to `albums::grouping::LARGE_GROUP` (>12 items and ≥2 distinct values, e.g., `eat`'s `Active` grouped by `location`). Render as quiet tracked uppercase Inter 8.5pt sub-kickers. For records missing the `index_by` value, render muted italic `No <field>` (e.g., `No location`) instead of Unicode em-dash `—` (which Pandoc converts to TeX `---` and fails to ligature under `Ligatures=NoCommon`!).
- **Triage group last:** Any `⚠️ Needs <field>` group renders last with a subtle warm amber accent so incomplete records are obvious without disrupting the primary narrative.

### 4.4 Adaptive Per-Record Layout (3 Densities, Zero Config)
Every record in the album is classified automatically into one of three visual densities based solely on its schema fields and body content:

#### Density A: Full Editorial Entry (records with a featured prose field and/or body prose)
Used for `sase_blog_zettel`, annotated `adventures`, `subscriptions`, `podcasts`, and body-bearing `eat` entries.
1. **Record Header (`\BobRecHeadBegin` … `\BobRecHeadEnd`):**
   - Anchor via `<div id="rec-<stem>">` (return-capable in `return_links.lua:109`!) paired with `\phantomsection\pdfbookmark[2]{<plain title>}{rec-<stem>}` (using `bookmark.sty`) so Highlights' PDF sidebar shows a clean two-level outline (`Group` → `Record Title`).
   - **Title:** Inter SemiBold 11.5pt in dark charcoal (`BobInk`), wrapped in an `obsidian://open?vault=...&file=...` link (unstyled charcoal color, clickable on Mac/iPad).
   - **Inline Status / Group Badge(s):** When the album groups by a field other than `status` (e.g., `sase_blog_zettel` groups by `section`, so `status` varies per record), render `status` as a crisp muted/tinted inline pill chip beside the title (e.g., `Drafted`, `Outline`, `Reviewed`). When the album *already* groups by `status`, omit the redundant status chip.
2. **Flowing Metadata Strip (`\BobRecMetaBegin` … `\BobRecMetaEnd`):**
   - Inter 8.3pt: muted key (`BobMuted`) + charcoal value (`BobInk`), separated by ` · `.
   - Automatically omits: empty values, the active primary group field, the active `index_by` subgroup field, any badge field already printed in the header, any featured prose field (printed below), and `record.legacy` keys (`lid`, `zorg_id`, `source_*`, `recur_id`).
   - Formats values cleanly:
     - `url` fields shorten to readable host + concise path with a non-breaking arrow (`example.com/guide~↗`, clickable `https://...`) so `↗` never wraps alone onto the next line.
     - Wikilinks resolve to human display text (clickable `obsidian://` or internal `#rec-<stem>` if pointing to a sibling record).
     - Dates format consistently (`2026-11-21`).
   - If no secondary metadata fields remain (common in `sase_blog_zettel` where `section` is the group, `status` is the badge, and `claim` is the featured prose block), skip the metadata strip entirely — zero wasted vertical whitespace.
3. **Featured Prose Field Block (`BobClaim` environment):**
   - **Deterministic album-wide rule:** Any non-list, non-`suggest` `FieldKind::Text` schema field whose maximum value length across the album is **≥ 80 characters** (such as `claim` in `sase_blog_zettel`, where median length is ~140 chars and max is 622 chars) is promoted to a featured prose block across the entire album.
   - Styled using `framed.sty`'s breakable `leftbar` geometry: `2pt` indigo-slate left border, subtle `0.7em` left padding, tracked 7pt uppercase micro-label (`CLAIM`), and full **10.5pt Source Serif 4** body text — **completely breakable across pages** and trivially highlightable in Highlights.
   - Placeholder values (`"..."` or `"TBD"`) render as a single quiet italic stub (`Claim pending.`) instead of an awkward empty quoted box.
4. **Projected Record Body:**
   - Run through `note_snapshot::obsidian::project_obsidian_syntax` (exact same engine as ordinary notes, so images, code fences, Mermaid diagrams, callouts, and inline formatting all work identically).
   - **Cleanup applied before projection:**
     - Strip walk/nav chrome via `albums::walk::is_walk_or_nav_line`.
     - Strip redundant leading `# <Record Title>` H1 when it duplicates the record header.
     - Suppress legacy Zorg `## Source` sections (detected conservatively: an H2 literally titled `Source` whose body is solely a single `text`/plain fenced code block) unless `-C/--closed` is passed.
   - **Internal heading demotion:** Record-internal `## Draft`, `## Notes`, etc. render as quiet tracked 7.5pt uppercase micro-kickers (`DRAFT`, `NOTES`) in muted sans rather than giant document-level headings that compete with album group headings.
   - **Dated bullets:** Leading `YYYY-MM-DD:` date prefixes in note bullets style subtly in muted sans (`2026-11-21 · ...`), making chronological logs (`adventures`, `subscriptions`) effortless to scan.
   - **Cross-record internal linking:** Before falling back to `obsidian://`, resolve wikilinks targeting another included record in the same album to `#rec-<target-stem>`. Because `<div id="rec-<stem>">` is return-capable in `return_links.lua`, cross-referenced zettels automatically gain paired `↩ p. N` return pills!
   - **Separation:** Subtle `0.35pt` light hairline rule between entries; **omitted after the final record in each group** so group boundaries stay airy and clean.

#### Density B: Compact Annotated Row (bodyless records with 1–4 short metadata fields, no featured prose field)
Used automatically for `movies`, `tv`, and bodyless rows in `eat` / `adventures`.
- Instead of burning 3 vertical lines per movie/show, render **Title + inline metadata on a single tight paragraph** (`1.5pt` vertical spacing, no heavy separator rules):
  **Designated Survivor** · *Recommended By:* eric · *Streaming:* Netflix
- Preserves clickable `obsidian://` title links and PDF bookmarks while keeping `tv` (23 shows) at **2 crisp pages** and `movies` (13 films) at **2 crisp pages** instead of sprawling 5–6 sparse pages.

#### Density C: Bare Checklist Row (bodyless records with zero remaining secondary fields)
- Renders as a clean single line with clickable title (and badge if applicable), keeping dense backlogs scannable.

### 4.5 Critical XeLaTeX Engineering Gotchas (Discovered & Solved in Prototyping)
Building and visually inspecting rendered PDFs across all 7 real albums uncovered six concrete LaTeX pitfalls that an implementation **must** respect:

1. **Never place TikZ chips or `\href` inside moving `\section` / `\subsection` arguments:** Putting a TikZ badge macro inside `\subsection{...}` crashes XeLaTeX with `! Undefined control sequence. <recently read> \tikz@origsemi`. **Fix:** Emit record headers as non-moving `\BobRecHeadBegin ... \BobRecHeadEnd` paragraphs preceded by `\phantomsection\pdfbookmark[2]{<plain text title>}{rec-<stem>}` (using `bookmark.sty`).
2. **Global breakable `BobCallout` and `BobEmbed` via `framed.sty`:** Replace `\begin{minipage}` in `note.tex:124,128` with a `framed.sty` `MakeFramed` leftbar definition (`\def\FrameCommand{\textcolor{BobEmbedRule}{\vrule width 2pt}\hspace{0.6em}}`). Both callouts and embeds break cleanly across arbitrary page counts with zero clipping.
3. **Prevent orphaned record notes across page breaks:** `\needspace{5\baselineskip}` still allowed a record's Title + Metadata strip to sit at the bottom of a page while its `NOTES` kicked to the next page (observed on `adventures.pdf` page 8). **Fix:** Use `\needspace{7\baselineskip}` before full entries plus `\nopagebreak[4]` immediately after `\BobRecHeadEnd` and `\BobRecMetaEnd`.
4. **Running-header group mark timing caveat:** Testing running headers on `podcasts.pdf` page 2 revealed a classic LaTeX pitfall: `\renewcommand` reflects the *last* group on a page, while `\markright` / `\rightmark` (`\firstmark`) reflects the *first new group introduced mid-page* (so page 2, which opened mid-`Subscribed` and introduced `Unsubscribed` halfway down, mislabeled its top header `Unsubscribed`!). **Fix:** Keep the top running area clean and headerless — matching `note.tex:136` (`\fancyhead{}`) and `meeting.tex` — and rely on the clear footer (`Album Title · Date` left, `n / N` right) plus the Highlights PDF bookmark sidebar. (If a running group header is ever added later, it must use e-TeX `\topmarks` or standard `\leftmark` via `\markboth`, never `\rightmark`.)
5. **Prevent `---` literal hyphens under `Ligatures=NoCommon`:** Always emit explicit muted italic `No <field>` for missing `index_by` subgroups rather than `—` (`albums::grouping::MISSING_SUBGROUP`).
6. **Bind external-link arrow with non-breaking space:** Always emit `~↗` (`\u00a0↗`) after shortened URLs so the arrow never strands alone on a wrapped line.

---

## 5. Empirical Prototype Results Across All 7 Vault Albums

To validate both aesthetics and runtime reliability before recommending this design, I built a standalone Pandoc + XeLaTeX prototype strictly limited to `bob-cli`'s bundled static fonts (`crates/bob-obsidian-assets/assets/print_fonts/`) and already-declared `RENDER_TEX_PACKAGES` (`framed.sty`, `bookmark.sty`, `needspace.sty`, `fancyhdr.sty`, `xurl.sty`, `tikz.sty`) and compiled **all 7 live albums (252 real records)** from `~/bob/`:

| Album | Live Records | Layout Mix | Compile Time (Pandoc + 2× XeLaTeX) | Pages | PDF Size | Missing Glyphs | Overfull Boxes (>20pt) |
|---|---:|---|---:|---:|---:|---:|---:|
| `sase_blog_zettel` | 38 | Featured `CLAIM` blocks + `DRAFT`/`NOTES` + status badges + 6 empty sections noted on p. 1 | 5,574 ms | 10 | 74 KB | **0** | **0** |
| `adventures` | 28 | Full metadata strips + `NOTES` + clickable `~↗` URLs + dated bullets | 4,648 ms | 9 | 65 KB | **0** | **0** |
| `subscriptions` | 28 | Structured financial metadata strips + notes (`bob-bank` stripped) | 4,440 ms | 9 | 50 KB | **0** | **0** |
| `podcasts` | 15 | Metadata strips + notes (15/15 legacy `## Source` suppressed) | 3,861 ms | 3 | 36 KB | **0** | **0** |
| `movies` | 13 | Adaptive compact inline rows | 3,720 ms | 2 | 28 KB | **0** | **0** |
| `tv` | 23 | Adaptive compact inline rows | 3,626 ms | 2 | 27 KB | **0** | **0** |
| `eat` | 107 | `status` groups + `index_by: location` subgroups (`No location` for unset) + mixed compact/full rows (90/107 legacy `## Source` suppressed) | 5,464 ms | 17 | 93 KB | **0** | **0** |

**Visual inspection takeaways across rendered pages (`sase_blog_zettel`, `adventures`, `podcasts`, `tv`):**
- `sase_blog_zettel` reads like a calm, publication-grade manuscript dossier: Page 1 opens with the `ALBUM · SASE BLOG` masthead, italic `summary:` dek, tally, dotted-leader Contents, and the quiet `No zettels yet (6)` line; long 600-character claims break gracefully across page boundaries inside `BobClaim` left-bar frames; `DRAFT` and `NOTES` sub-kickers stay subordinate to record titles; and every zettel title is clickable back to Obsidian.
- `eat` scales to 107 records in 5.5 seconds at 17 crisp pages (93 KB) with `location` subgroups and zero overfull lines.
- `tv` compresses 23 sparse shows into 2 balanced pages instead of wasted vertical whitespace.

---

## 6. Ref Note, CLI, and Ecosystem Integration

Designing the PDF is only half the request — the **ref note**, **CLI ergonomics**, and **vault ecosystem** must feel just as cohesive.

### 6.1 Ref Note Frontmatter & `Ref Card` Integration
1. **Keep `ref_type: notes`:** Album snapshots live in `ref/notes/<stem>_<YYMMDD>.md` and `lib/notes/<stem>_<YYMMDD>.pdf` (matching `sase_blog_zettel_261203`). No new shelf or routing table is needed, preserving `decisions:reference-ids-follow-file-stems` and `decisions:reference-renames-keep-identity`.
2. **Stamp `summary:` into ref-note frontmatter:**
   - Add `"summary"` to `COMMON_USER_FIELDS` in `src/native/highlights_ref/mod.rs:270-283` so `bob ref` preserves it as a first-class user field rather than stripping or reordering it.
   - When `note_snapshot` creates a ref note for an album (or any note carrying frontmatter `summary:`), copy `summary:` into the generated ref-note frontmatter (`create.rs` / `frontmatter.rs`).
   - **Immediate payoff:** `bob-plugins`'s `Ref Card` (`249q-plugin-ref-note-card-model.js:217`) *already* reads `frontmatter.summary` and renders it right beneath the card title as a polished dek — zero plugin edits required for this win!
3. **Preserve `source_note` and upgrade provenance:**
   - Continue stamping `source_note: "[[<album_route>]]"` and `parent: "[[<resolved_parent>]]"`.
   - Compute `SnapshotPlan::source_digest` as a deterministic SHA-256 over the album file bytes **plus** each included record's `(relative_path, sha256)` in rendered order, so `source_digest` accurately reflects edits to any record note.
   - Preserve `source.md` (which already stores `projected_markdown` under `decisions:reference-sources-are-preserved-write-once`), giving `bob ref code`, `bob ref links`, and `-L/--listen` full coverage of every record in the album.
4. **Optional companion polish (separate follow-up, not a `bob-cli` blocker):**
   - In `bob-plugins` (`249q-plugin-ref-note-card-model.js:105` and `249t-plugin-ref-note-card-foot.js`), promote `source_note` out of the collapsed `Managed` drawer into a visible quiet `Source` link chip on `Ref Card` for note/album snapshots.
   - In `bob-cli` (`ref_library` `bob ref show -f json`), expose `source_note` and `summary` in the JSON view so CLI tooling and agents can inspect snapshot provenance without parsing raw frontmatter.

### 6.2 CLI Ergonomics & Flag Semantics (Zero New Flags)
Following `sase/memory/cli_rules.md`, all album behaviors map naturally onto existing `bob ref create` flags:
- **Default invocation:** `bob ref create sase_blog_zettel` detects `NoteKind::Album`, renders all non-empty groups and records, and prints album-native summary telemetry (replacing the misleading `tasks: 0 shown` line with `records: 38 shown (12 of 18 groups, 6 empty)` and, when applicable, `omitted: 90 legacy Source sections (-C to include)`).
- **`-S/--section <name>` (enhanced matching for albums):** Match album group headings case-insensitively by:
  1. exact heading text (`"🧠 Memory"`),
  2. emoji-stripped heading text (`"Memory"`), or
  3. schema choice key (`"memory"`).
  This lets Bryan run `bob ref create sase_blog_zettel -S memory -S workflows` to build a focused review packet for two blog chapters without typing Unicode emoji.
- **`-C/--closed`:** For albums, includes legacy Zorg `## Source` sections (and any future terminal-status filtering if ever introduced).
- **`-M/--plain`:** Keeps exact existing meaning — bypasses album dossier projection and renders raw Markdown as plain text when explicitly requested.
- **`-L/--listen`:** Works automatically on the projected album dossier (speaking titles, claims, and notes linearly).
- **`--dry-run`:** Reports `kind: album`, resolved record count, group count, featured prose fields detected (e.g., `claim`), and any suppressed legacy `## Source` count before invoking Pandoc/XeLaTeX.

### 6.3 Regenerating `[[sase_blog#^ref-sase-blog-zettel-261203]]`
Because `decisions:open-pdf-writes-are-coordinated` handles in-place overwrites safely even when Highlights has the PDF open, regenerating the existing ref note cleanly depends only on the date when the command runs:
- **On `2026-12-03`:**
  ```bash
  bob ref create sase_blog_zettel -f overwrite
  ```
- **On any later date (to update `sase_blog_zettel_261203` in place rather than creating a new dated stem):**
  ```bash
  bob ref create sase_blog_zettel -N sase_blog_zettel_261203 -T "SASE Blog Zettel · 2026-12-03" -f overwrite
  ```
Both preserve the ref ID `sase_blog_zettel_261203`, update `lib/notes/sase_blog_zettel_261203.pdf` and `ref/notes/sase_blog_zettel_261203.md` (adding `summary:`), preserve any existing user notes/annotations below the managed block, and keep `[[sase_blog#^ref-sase-blog-zettel-261203]]` valid without broken links.

### 6.4 Bonus: `NoteKind::Record` (Single Record Snapshots)
Because `album.rs` already builds a clean record projection helper (header, metadata strip, featured prose block, cleaned body), adding `NoteKind::Record` for `type: "[[record]]"` in `classify.rs` takes ~40 additional lines. Running `bob ref create sase_blog_zettel/some_zettel` then renders a single record with its album parent kicker (`RECORD · SASE BLOG ZETTEL`), clean field strip, `CLAIM` block, and projected body instead of dumping raw YAML frontmatter.

---

## 7. Recommended Implementation Plan & Verification Checklist

### 7.1 Phased File-by-File Change Map (`bob-cli`)

**Phase 1 — Breakable Callouts/Embeds & Classification Seam (Foundation)**
- `src/native/highlights_ref/note_snapshot/note.tex`:
  - Replace `\begin{minipage}` in `BobCallout` and `BobEmbed` (`note.tex:124,128`) with breakable `framed.sty` left-bar environments.
  - Add album-specific macros (`\BobAlbumRule`, `\BobTocBegin`/`\BobTocEnd`, `\BobGroupHeadBegin`/`\BobGroupHeadEnd`, `\BobSubgroupBegin`/`\BobSubgroupEnd`, `\BobRecHeadBegin`/`\BobRecHeadEnd`, `\BobRecMetaBegin`/`\BobRecMetaEnd`, `BobClaim` framed environment, `\BobRecSubkickerBegin`/`\BobRecSubkickerEnd`, `\BobRecCompactBegin`/`\BobRecCompactEnd`, `\BobRecRule`).
- `src/native/highlights_ref/note_snapshot/obsidian.rs`:
  - Add `"bob-bank"` to `QUERY_FENCE_NAMES` (`obsidian.rs:139`).
  - Add an optional internal-link override hook (`album_member_anchors: HashMap<PathBuf, String>`) so links between sibling records in the same album emit `#rec-<stem>` instead of `obsidian://`.
- `src/native/highlights_ref/note_snapshot/classify.rs`:
  - Extend `NoteKind` with `Album` (detecting `type: "[[album]]"` via `albums::parse_album_declaration` or canonical wikilink check) and `Record` (`type: "[[record]]"`).

**Phase 2 — Album Projection Module (`album.rs`) & Planner Integration**
- `src/native/highlights_ref/note_snapshot/album.rs` *(new)*:
  - Load album declaration + `records::RecordCatalog::load_album(...)` + `albums::grouping::group_records(...)`.
  - Detect featured prose fields (`FieldKind::Text`, non-list, non-`suggest`, album-wide max length ≥ 80 chars).
  - Clean album intro prose (strip generated `[!records]` callout, `.base` scaffolding line, `Schema: \`bob records show ...\`` line).
  - Project each record body via `project_obsidian_syntax`, stripping walk lines (`albums::walk::is_walk_or_nav_line`), redundant leading H1s, and (unless `-C`) single-fence legacy `## Source` sections.
  - Select Density A/B/C per record; format URLs (`~↗`), wikilinks, dates, and placeholder claims (`"..."` → `Claim pending.`).
  - Support album-aware `-S/--section` filtering (exact, emoji-stripped, or choice key).
  - Compute composite `source_digest` over album + included records.
- `src/native/highlights_ref/note_snapshot/plan.rs`, `view.rs`, `serialize.rs`, `note.lua`:
  - Wire `NoteKind::Album` (and `NoteKind::Record`) dispatch in `plan_snapshot`.
  - Add album metadata (`bob-album-empty-groups`, `bob-toc-counts`) and AST-div handlers in `note.lua` so Page-1 `CONTENTS` builds **after** `return_links.lua`, `<div id="rec-<stem>">` preserves return-link capability, and record titles emit `\phantomsection\pdfbookmark[2]{...}{rec-<stem>}` cleanly outside moving arguments.
  - Extend `SnapshotSummary` with album stats (`record_count`, `group_count`, `empty_group_count`, `omitted_legacy_sources`) for `--dry-run` and CLI output.

**Phase 3 — Ref Note Frontmatter & Docs**
- `src/native/highlights_ref/mod.rs`, `create.rs`, `frontmatter.rs`:
  - Add `"summary"` to `COMMON_USER_FIELDS` (`mod.rs:270`) and stamp album/note `summary:` into generated ref-note frontmatter.
- `docs/highlights-create.md`:
  - Document `NoteKind::Album` (and `NoteKind::Record`), adaptive record layout, `-S/--section` emoji-free/key matching, `-C/--closed` legacy `## Source` inclusion, and composite digest behavior (reading `sase/memory/docs.md` first per project rules).

**Phase 4 — Optional Companion Polish (Separate Follow-Up)**
- `bob-plugins` (`249q-plugin-ref-note-card-model.js`, `249t-plugin-ref-note-card-foot.js`): surface `source_note` visibly on `Ref Card` outside the collapsed `Managed` drawer.
- `bob-cli` (`bob ref show -f json`): expose `source_note` and `summary` fields.

### 7.2 Verification Matrix
1. **Unit & golden snapshot tests (fast, offline):**
   - Classification of `type: "[[album]]"` and `type: "[[record]]"` (including quoted/unquoted wikilink forms).
   - Featured prose field detection threshold (≥ 80 chars, excluding lists and `suggest` fields) and `"..."` placeholder handling.
   - Legacy Zorg `## Source` detection (suppress single plain/text code fence by default; keep real prose `## Source` sections; restore all under `-C`).
   - Scaffolding stripping (`[!records]`, `.base` line, `Schema:` line, `bob-bank` fence) while preserving real author intro prose.
   - `-S/--section` matching across emoji title, stripped title, and choice key.
   - Cross-record internal link resolution (`#rec-<stem>`) vs. external vault link (`obsidian://`) and composite `source_digest` sensitivity to record edits.
   - Breakable `BobCallout` and `BobEmbed` LaTeX output test (regression guard for `note.tex:124,128`).
2. **End-to-end XeLaTeX compile tests (fixture + real-vault smoke check):**
   - Compile synthetic fixtures covering all 3 densities (manuscript/claim, rich multi-field + legacy `## Source` + `index_by` subgroups, sparse watchlist) plus edge cases: TikZ status chips in headers, missing `index_by` values (`No location`), Unicode emoji in group headings, long URLs (`~↗`), Mermaid diagrams inside a record note, and tall callouts spanning 2+ pages.
   - Assert **0 missing glyphs**, **0 overfull boxes >20pt**, valid PDF bookmarks (`pdfinfo` / `mutool show`), and valid `bob-return-links-report` (0 pills on Page-1 TOC, paired pills on cross-record links).
3. **Real-world Highlights & Obsidian check (final sign-off):**
   - Re-generate `sase_blog_zettel_261203` (`bob ref create sase_blog_zettel ... -f overwrite`).
   - Verify in Obsidian that `Ref Card` on `ref/notes/sase_blog_zettel_261203.md` displays the album's `summary:` dek cleanly.
   - Verify in Highlights on macOS that: (a) dragging across a multi-line `CLAIM` block and `DRAFT` paragraphs copies clean, unbroken words; (b) clicking a record title opens the exact zettel in Obsidian; (c) clicking an internal cross-record link jumps cleanly and offers its `↩ p. N` return pill; and (d) `bob ref scan` round-trips a highlight back into `ref/notes/sase_blog_zettel_261203.md`.

### 7.3 What Explicitly Not to Build
- **No per-album PDF config schema in frontmatter** (`pdf_layout`, `pdf_fields`, `pdf_hide_empty`, etc.) until real usage proves a concrete need — the 7-album corpus shows schema-driven adaptation already covers every live album cleanly.
- **No separate Chromium or Typst renderer** — stay on one Pandoc + XeLaTeX print stack.
- **No automatic sync of Highlights annotations back into individual record files** — Highlights owns the ref note, and clickable `obsidian://` record titles bridge reading to editing cleanly without fragile write-back heuristics.
- **No new `ref_type: albums` shelf** — `notes` already fits dated vault snapshots and preserves existing ref identities.

### 7.4 Open Questions for Bryan (Low-Risk Defaults Already Chosen)
1. **Empty `index_group_by` sections:** Is the quiet one-line Page-1 coverage note (`No zettels yet (6): Tools · Fleet · ...`) the right balance, or would you prefer empty sections printed as placeholder headings in the body? *(Default recommended: quiet Page-1 coverage line.)*
2. **Legacy Zorg `## Source` sections (`eat`, `podcasts`):** Confirm suppressing single-fence `## Source` blocks by default (restorable via `-C/--closed`). *(Default recommended: suppress by default.)*
3. **Ref Card `source_note` visibility (`bob-plugins`):** Worth bundling as a quick companion PR after `bob-cli` lands so every note/album ref card shows a direct link back to its source album? *(Default recommended: yes, as a clean Phase-4 follow-up.)*
