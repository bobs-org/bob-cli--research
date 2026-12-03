# Album notes as ref PDFs: an "album edition" for `bob ref create`

*Researcher `cld` · 2026-12-03 · Task `bob#^fix-ref-album-notes` · bob-cli `master` at
`2cd09bff`, bob 0.6.0, the live vault (read-only), and a render spike on apollo that uses
bob's own note print profile, fonts, and Lua filter.*

## 0. Bottom line

- **Today's album PDF is broken, not just plain.** `lib/notes/sase_blog_zettel_261203.pdf`
  (2 pages) loses **22 of the 35 record titles**. The `[!records]` index is printed inside
  an unbreakable box, which overflows page 2 and is clipped. It also leaks escapes
  (`Turn \< Session`, `` \`#research_swarm\` ``), labels the album `NOTE`, spends page 1
  on one how-to sentence, and contains **no record content at all**: no Notes and no
  Draft prose.
- **There are three generic bugs and one missing feature.**
  1. `BobCallout` and `BobEmbed` are nested minipages, so they never break across pages.
  2. The snapshot inline parser has no CommonMark backslash-escape rule, so `\<` is
     escaped a second time.
  3. A box taller than a page triggers an `Overfull \vbox … while \output is active`
     error. That means the content was clipped, but bob reports it only as a width
     warning.
  4. Snapshots have no idea what an album is. An album note is classified `Ordinary`.
- **Recommendation: yes, build it, as an *album edition*.** `bob ref create <album>`
  detects `type: "[[album]]"` and compiles **every record** into one booklet:
  - masthead → tally → the album's own intro → **Contents with page numbers** → group
    dividers → one entry per record (title, chips, prose fields as leads, then the
    authored body);
  - records that hold nothing but fields collapse to **compact rows**;
  - PDF bookmarks per group and per record;
  - in-PDF jumps for links between records in the same album.

  It needs **zero new flags**. It reuses the existing xelatex note profile and bob's own
  album and record models.
- **Ship the generic fixes first (Phase 0).** They are the literal "FIX". They also repair
  area and project snapshots, whose long catalogs clip the same way.
- **The spike works** (§6, figures below):

  | Album | Records | Pages | Titles missing from the text layer | Render time |
  | --- | --- | --- | --- | --- |
  | `sase_blog_zettel` | 35 | 11 | 0 (today's PDF: 22) | 5.5 s |
  | `eat` | 107 | 14 with compact rows (30 if the legacy `## Source` blocks print) | 0 | 7.6 s |
  | `tv` | 23 | 2 | 0 | — |

  All fonts are CID Type0, with no Type 3, so the established Highlights text-layer gate
  holds.

![Today vs. a callout-only fix vs. the recommended album edition (same note, same engine)](album_notes_as_ref_pdfs__cld_assets/before_after.png)

---

## 1. What happens today (diagnosis, verified)

I reproduced the production render in a throwaway vault, using `-o` outside the library
so nothing was ingested. bob printed:
`warning: overfull: Overfull \vbox (1123.10912pt too high) has occurred while \output is active`.
1123 pt is about 1.5 pages of lost content.

| Symptom in `sase_blog_zettel_261203.pdf` | Root cause | Where |
| --- | --- | --- |
| Only 2 pages; the index runs over the footer and stops at "Turn …"; 22/35 titles missing from the text layer | `BobCallout` is `minipage` inside `minipage`, which can never break; `BobEmbed` has the same problem | `note_snapshot/note.tex:124,128` |
| Page 1 is the masthead plus one sentence | The unbreakable box does not fit the rest of page 1, so it jumps whole to page 2. The preamble prose also becomes a synthetic `# Content` section | `transclusion.rs` `sectionize_root` |
| `Turn \< Session \< Clan \< Tribe`, `` \`#research_swarm\` `` | `bob albums sync` writes Markdown-escaped labels and claims into the index. The snapshot parser keeps `\<` as literal text, and `escape_text` escapes it again | `obsidian.rs:1746` (`parse_inlines`, no escape construct), `serialize.rs:952` |
| Kicker says `NOTE`; meta and stats are empty | `classify_note_kind` knows only area, project, and ordinary notes | `classify.rs:414` |
| No record content | The snapshot prints the album note only. Records are separate files, and the index is a lossy one-line summary of each | by design |
| "Track zettels with `Name @sase_blog_zettel/`… browse every record in sase_blog_zettel.base" printed, with a dead-link warning | Obsidian how-to prose is printed as content, and `.base` targets do not resolve | `create` warning output |
| The clip was not an error | `collect_warnings` treats every `Overfull` as a width warning (> 20 pt), including a `\vbox` while `\output` is active | `profile.rs:475` |

The clipping bug is **not album-specific**. Any bob-owned catalog callout taller than a
page loses content: `[!albums]`, `[!notebooks]`, or `[!records]` on `eat` (107 rows).
The same holds for any long transcluded section (`BobEmbed`). With a plain
`-M` print, `eat`'s index alone would be about 5 pages in one box.

---

## 2. Is this a good idea? (critique)

**Yes. The current framing, "make album notes render well", undersells it.** An album
note is a schema plus a generated index. Printing it literally gives a list of
`obsidian://` links to content the PDF does not contain. The value is in the records.

The zettel album is a manuscript workbench (`research:202611/sase_blog_drafting_in_records`).
Its natural review loop is the Highlights loop: snapshot → read and annotate on the Mac →
annotations come back as tasks → fold them into records. The vault shows that loop is
real:

- `ref/notes/sase_blog_261116.md` has 21 highlights whose comments route to blog
  sections (`Comment prompts`, `Comment why not`, `Comment turns`).
- The closed project `sase_blog_annotations` was "Review sase_blog_done annotations and
  convert to sase_blog_zettel!"

The album edition makes that loop work for the records themselves.

Guardrails I would keep:

1. **This is a reading edition, not a blog compiler.** The PDF follows the album's index
   order, not the article spine (`sase_blog_contents.md`). The prior research's "no
   assembly/export script now" still holds. Do not let this grow a publish path.
2. **Keep it fix-sized.** The blog's bottleneck is words, not tooling (prior research
   §1). v1 adds no CLI flags and no schema keys.
3. **Catalog albums matter too, and they stress the design.**
   - `eat` has 107 records, 90 of which carry a migrated `## Source` fence.
   - `tv`, `movies`, and `podcasts` records are mostly fields only.
   - A layout tuned only for zettels would give a 30-page restaurant PDF that is 40%
     code blocks.
   - Compact rows (v1) and a per-album omit knob (v2) handle this.
4. **"All records" must be testable, not aspirational** (adjustment R1).

---

## 3. Requirement adjustments (explicit)

| # | Original or implicit requirement | Adjustment | Why |
| --- | --- | --- | --- |
| R1 | "All records generate beautifully" | **Invariant:** every Markdown member of the album folder appears **exactly once**: as a full entry or compact row, in the Contents, and as a PDF bookmark. Records with missing or invalid group values go in a trailing `⚠️ Needs <field>` group. A render that loses a record **fails**; it never ships a short PDF. | Today's failure was silent. The invariant is cheap to check: count named destinations vs. folder members. |
| R2 | Fix how the album note renders | An album snapshot is an **album edition**: it compiles the records. The bob-owned `[!records]` callout is replaced at render time by a Contents block with page numbers. `-M/--plain` keeps the literal print. | Mirrors `decisions:cabinets-absorb-catalogs-at-render-time`: stored callouts stay byte-for-byte bob's, and renderers present them better. |
| R3 | (scope widen) | **Phase 0 fixes every snapshot:** breakable callouts and embeds, backslash escapes, clip detection as an error. | These are the actual defects behind the "FIX". Area and project snapshots share them. |
| R4 | (scope widen, small) | `bob ref create sase_blog_zettel/memory` snapshots one record as a **one-record edition**, using the same renderer (`RECORD` kicker, album crumb, no walk line). | Nearly free once the record renderer exists. Today a record prints its walk line and hides its fields. |
| R5 | (scope cut) | **No new flags in v1.** `-S` selects album groups. No field filters, no section omission, no "skip cut records". Those become a `print:` album key only when a real album needs them (eat's `## Source`, zettel `cut`/`later`). | Zero `cut`/`later` zettels exist today. Flags are forever (`cli_rules.md`). |
| R6 | (implicit) order | Order and headings mirror the album's `[!records]` index: `index_group_by` → Grouping field, `index_by` subgroups, title order. This is **not** `walk_by`. | Contents replaces the index, so it should read the same. For outline albums (zettel), the documented pairing `walk_by` = `index_group_by` makes them identical. One knob controls both views. |
| R7 | "Re-generate the zettel ref" | Same day: `bob ref create sase_blog_zettel -f overwrite`. Later day: a new dated snapshot, then mark the empty 261203 reading `[-]`. It has 0 highlights, so nothing is lost. | `-f overwrite` covers same-day vault-note snapshots only (`docs/highlights-create.md` Recapture). |

---

## 4. Options considered

| Option | What it is | Verdict |
| --- | --- | --- |
| **A. Callout-only fix** | Make `BobCallout`/`BobEmbed` breakable, fix escapes | **Necessary, not sufficient.** Spike: 4 pages, 35/35 titles present (middle panel above). It is still only a list of claims, with no Notes or Draft, escapes still need the parser fix, and it still says `NOTE`. Ship as Phase 0. |
| **B. Synthetic transclusion** | Build a virtual note of `![[album/record]]` embeds and feed the existing transclusion engine | **Rejected.** A zettel's main content, its `claim`, lives in **frontmatter**, which embeds never print. Embeds render as left-ruled quote boxes (the unbreakable `BobEmbed`). Walk lines would print. Transclusion is one level deep. Each record would be styled as quoted material, not as content. |
| **C. Structured album projection** | A new `NoteKind::Album`. The view is built from bob's album model (grouping, fields) plus each record parsed by the existing Obsidian projection | **Recommended.** One semantic authority (the same code as `bob albums list` and `bob records show`), schema-driven, engine-neutral, and it composes with return links, the code catalog, listen, and the source store. |
| D. Different engine (Typst / Chromium) | — | **Rejected.** Settled by `research:202610/area_project_note_reading_pdfs` (xelatex text layer: about 0.2% damaged quote words vs. 5.4% for Chrome Type 3). The spike shows the note profile is beautiful enough. |
| E. New command (`bob albums pdf`) | — | **Rejected.** The use case is the Highlights loop inside `ref create`. `-o` already exports anywhere. The CLI rules discourage new nouns or verbs without a membership rule. |
| F. Generated "print" note in the vault | — | **Rejected.** Vault clutter and a second source of truth. |

---

## 5. Recommended design (spec)

### 5.1 Command surface: nothing new to learn

```sh
bob ref create sase_blog_zettel          # album edition (auto-detected)
bob ref create sase_blog_zettel -d       # dry run: album summary, no writes
bob ref create sase_blog_zettel -S Memory -S "Future Work"   # only these groups
bob ref create sase_blog_zettel -M       # literal print of the album note (Phase 0 makes it unclipped)
bob ref create sase_blog_zettel/memory   # one-record edition (R4)
```

- **Detection.** `type: "[[album]]"` is detected through the existing
  `frontmatter_is_album` (`projects/scan.rs:343`). A note with `type: "[[record]]"`
  whose parent is an album is a record.
- **Defaults are unchanged.** Parent is the album's area or project. The name is
  `<stem>_<YYMMDD>`, `ref_type: notes`, and the title is `<Album title> · <date>`.
- **`-S`** matches a group by choice label or value, case-insensitively and ignoring a
  leading emoji, so `Memory`, `memory`, and `🧠 Memory` all work. An unknown name exits
  2 and lists the groups.
- **The dry run adds one line:**
  `album: 35 zettels in 11 sections · 14 with notes · 1 with a draft · 20 compact · 0 need a section`.

### 5.2 Data sources (one semantic authority each)

| Need | Source (existing code) |
| --- | --- |
| Members, title order, groups, `index_by` subgroups, `⚠️ Needs` group | `albums::grouping` (`group_records`, `title_order`), the same code as the `[!records]` index |
| Field kinds, labels, choice labels, display values (link display text, dates, numbers, URLs), `state` (set / missing / invalid) | `records::show::record_json_for` properties, the same as `bob records show` |
| Legacy and unrelated keys (`lid`, `source_*`, `zorg_id`, `recur_id`) | `other[]` with legacy flags: hidden, counted in the dry run |
| The album intro prose | The album body minus the bob-owned Records region, located with `albums::index::records_spec`, never by heading text |
| Each record body | The existing Obsidian projection, with the **record** as source identity, so its links, images, and embeds resolve relative to the record |
| The walk line to drop | `albums::walk` classification of the bob-owned line, not a regex |

### 5.3 Document anatomy

```text
ALBUM · SASE Blog                                         kicker (label style, parent crumb)
📇 SASE Blog Zettel                                       display title + album emoji
Topic-sized pieces of my SASE posts, one claim per…       dek = album summary (serif italic)
SASE Blog › SASE Blog Zettel · 35 zettels · by section     meta
📫 2 inbox · 🌱 33 seed                                    tally = the [!records] title counts
────────────────────────────────────────────────────────
<authored album intro prose>
CONTENTS                         (two balanced columns, group → records, dotted page numbers)
SECTION 5 OF 11 · 2 zettels                               group kicker
🧠 Memory                                                 H1 group heading (bookmark level 1)
AGENTS.md Files are Not Enough                            H2 record title (bookmark level 2, #r-memory)
[🌱 Seed]  Added Nov 17, 2026                             chips + muted meta
CLAIM  AGENTS.md files are not enough. SASE adds…         prose field: label + 11.5pt serif lead
NOTES  · Nov 22 I've implemented memory every wrong…      authored body, sections as small-caps labels
┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄ hairline (discarded at page tops)
787 Coffee  [☕ Coffee & treats]  Location westfield · Visited 2025-12-23   compact row
```

| Zettel: masthead + Contents | Zettel: entries with claims, notes, draft |
| --- | --- |
| ![](album_notes_as_ref_pdfs__cld_assets/after_zettel_p1.png) | ![](album_notes_as_ref_pdfs__cld_assets/after_zettel_p5.png) |
| **Eat (107): full entries mixed with compact rows** | **TV (23): a catalog album** |
| ![](album_notes_as_ref_pdfs__cld_assets/after_eat_p4.png) | ![](album_notes_as_ref_pdfs__cld_assets/after_tv_p1.png) |

*(Spike-only artifacts visible in the eat page: legacy `^z-…` block IDs and
`240627 240603#1G LID::5` prefixes in notes. The real Obsidian projection already hides
block IDs, but the zorg prefixes are authored text and stay. The eat page also lacks the
`index_by` location subgroups the real renderer would add, and the TV crumb reads `Tv ›
TV`. The real crumb uses the parent note's title.)*

**Layout rules:**

- **Groups never force a page break.** `\needspace` keeps the kicker, heading, and first
  entry together.
- **Each entry keeps its title, meta, and first lines together.** Separators are
  vertical `\leaders`, so TeX drops them at a page top.
- **No minipages anywhere.** Nothing in an album edition can be taller than a page and
  unbreakable.
- **One occupied group means no group headings.** The masthead tally already says
  "23 to watch". Contents appears for albums with at least 6 records.
- **Compact row:** a record with no prose-field value and no body prints as one line:
  bold title, chips, muted meta. Catalogs read like a well-set index, and zettels keep
  their room. `tv` drops from 3 pages to 2, and `eat` from 17 to 14.

### 5.4 Field rendering (schema-driven, no new schema keys)

| Field | Rendering | Example |
| --- | --- | --- |
| The heading field (`index_group_by` → Grouping) | not repeated per entry; it *is* the heading | `section` |
| Choices (scalar or list) | chips with the choice label, in schema order | `🌱 Seed` |
| **Scalar text without `suggest`** | **prose field:** small-caps label + serif lead paragraph (inline Markdown parsed, so `` `code` `` works) | `Claim` |
| Text with `suggest`, list text | meta `Label value` | `Location Clark` |
| Link | meta with display text; an **in-PDF jump** when it targets a record in this album | `Location cranford` |
| URL | meta `host ↗`, linked | `mcloonesboathouse.com ↗` |
| Date / number | meta, formatted the way `records show` displays it | `Visited May 19, 2025` |
| `created` | meta tail | `Added Nov 30, 2026` |
| Missing required value | muted italic `Claim — missing` (useful drafting signal) | |
| Invalid value | raw value + `⚠` chip | |
| Legacy and other keys | hidden; counted in the dry run | `lid`, `source_*` |

I checked the prose rule against all 7 vault albums. Only zettel's `claim` qualifies.
Subscriptions' `match` is excluded because it is a list: bank-match strings, which are
metadata. **Reopens if** an album declares a short identifier as plain non-suggest text,
such as an `isbn`. It would print as a labelled lead: odd, but never wrong or lost. The
fix then is a `print:` override, not a heuristic.

### 5.5 Record body rules

1. **Drop the bob-owned walk line.** `‹ prev · ↑ album · next ›` duplicates the PDF's own
   navigation.
2. **Demote the record's `##` sections beneath the record heading.** They render as
   small-caps labels (`NOTES`, `DRAFT`) and stay out of the PDF outline.
3. **Same-album wikilinks become `#r-<stem>` in-PDF jumps,** so they earn return pills.
   Other links stay `obsidian://` URIs, as today.
4. **In albums with `dated_notes: true`,** a first-level `YYYY-MM-DD:` lead prints as a
   muted short date (`Nov 22`). bob wrote that format, so it is reliable.
5. **Everything else uses the ordinary snapshot projection:** code blocks (still
   cataloged per `decisions:code-copy-reads-render-time-catalog`), images, callouts,
   embeds, Dataview fields, and block-ID hiding.
6. **Records never contain tasks** (`record_checkbox`), so `-C` and task lanes do not
   apply.

### 5.6 Projected-Markdown contract: semantic, never raw TeX

`projected.md` is preserved write-once as the reference source
(`decisions:reference-sources-are-preserved-write-once`). It is also what `-L`
narrates. So it must stay clean Markdown, and `note.lua` alone turns it into TeX. My
spike used raw-LaTeX stand-ins; the implementation must not.

```markdown
::: {.bob-contents}
- [🪝 Intro](#g-intro)
  - [SWEs Build the Software Factory](#r-swes_build_the_software_factory)
:::

# 🧠 Memory {#g-memory .bob-group position="5" of="11" members="2 zettels"}

## AGENTS.md Files are Not Enough {#r-memory .bob-record}

::: {.bob-record-meta}
[🌱 Seed]{.chip} [Added Nov 17, 2026]{.muted}
:::

::: {.bob-field label="Claim"}
AGENTS.md files are not enough. SASE adds structure to agentic memory.
:::

#### Notes

- [Nov 22]{.muted} I've implemented memory every wrong way possible…

::: {.bob-record-row target="r-787_coffee"}
[787 Coffee]{.title} [☕ Coffee & treats]{.chip} [Location westfield · Visited Dec 23, 2025]{.muted}
:::
```

- **Contents.** The Contents list is a pure link list, so `return-links.lua`'s
  `is_nav_list` leaves it untagged. `note.lua` runs *after* return-links and adds the
  page numbers (`\pageref*`) and the two-column `multicol`. `multicol` ships in LaTeX's
  required `tools` bundle.
- **Emoji stay in the AST.** Glyph fallback (Noto Emoji) then covers chips, group
  labels, and bookmarks. In the spike, raw-TeX strings bypassed the fallback and
  produced tofu until I wrapped them.
- **New TeX macros** (`BobContents*`, `BobGroupKicker`, `BobRecord*`, `BobField*`,
  `BobRecordRow`) live in `note.tex` and add **no new packages**. Prototypes are in
  `album_notes_as_ref_pdfs__cld_assets/spike/album-profile.tex`.

### 5.7 Reliability guarantees

1. **Coverage check (R1).**
   - After the render, read the PDF's named destinations with the existing
     `pdf_dests::named_dest_pages`.
   - Require one `r-<stem>` destination per album member.
   - On a mismatch, refuse with `album edition lost N records (<first stems>)` and
     write nothing.
2. **Clip tripwire, for every snapshot.** `Overfull \vbox … while \output is active` is
   a **render error**, not a warning.
3. **Escapes.** The inline parser gains the CommonMark backslash-escape construct
   (`\` + ASCII punctuation → literal), so index rows, claims, and task text round-trip.
4. **Never silently drop content.**
   - An unreadable record file refuses the whole create. This mirrors albums' own rule:
     "an unreadable or incomplete source is never treated as an empty folder."
   - A record with invalid YAML still prints its title (stem fallback), a `⚠ invalid
     frontmatter` chip, and its body.
5. **Determinism.**
   - Anchors derive from stems, which are unique per folder.
   - Order derives from the index rules.
   - The projected bytes are stable for unchanged inputs, so the source store dedupes.
6. **Gates.**
   - Extend `scripts/dev/note_snapshot_corpus_gate` to render every vault album.
   - Assert coverage, zero Type 3 fonts, and no clipping.
   - Add a fixture album with:
     - 40 records;
     - a callout longer than a page;
     - `\<`, `&`, and `#` in titles and claims;
     - a `⚠️ Needs` record and an invalid-YAML record;
     - same-album links;
     - a code fence and an image.

### 5.8 Interactions (all compatible)

- **Ingest at birth, intake, dedupe:** unchanged (`decisions:references-are-ingested-at-birth`).
- **Overwrite or regenerate:** the existing coordinated PDF write path
  (`decisions:open-pdf-writes-are-coordinated`).
- **Return links:** same-album jumps get letter tags and `↩ p. N` pills. The Contents
  list is exempt.
- **Listen (`-L`):** narrates title → claim → notes → draft, in Contents order.
- **Ref Card / Refs panel:** no change. `ref_type: notes`.
- **Release:** ships on the daily train. Dry-run and human output are additive, and no
  JSON contract changes (`decisions:bob-cli-releases-ride-a-daily-train`).

---

## 6. Spike evidence (how the claims above were measured)

- **Harness.**
  - I copied the album, its records, and its parents into a throwaway git vault and ran
    `BOB_HIGHLIGHTS_KEEP_WORKDIR=1 bob ref create '[[sase_blog_zettel]]' -b <tmp> -o <tmp>.pdf`.
    `-o` outside the library means no intake and no vault writes; the dry run reported
    `writes: none`.
  - That retained bob's real `note.lua`, note-profile preamble, glyph table, and bundled
    fonts.
- **Generator** (`spike/gen_album.py`).
  - Reads `bob albums list -f json` (fields, choice labels, grouping) and the record
    files.
  - Emits the layout in §5.3, with raw-TeX stand-ins for the future `note.lua`
    handlers.
- **Build** (`spike/build.sh`): pandoc 3.1.3 with bob's `note.lua`, then xelatex
  (TeX Live 2026), two passes.
- **Coverage** (`spike/check_records.py`): every record title must appear in the
  `mutool` text layer, with curly quotes normalized.

| Measurement | Result |
| --- | --- |
| Production zettel PDF | 2 pages; **22/35 titles missing** (clipped) |
| Same TeX with breakable `BobCallout` (framed `MakeFramed`, which is already a doctor-checked package: `render_tex.rs:129`) | 4 pages; 35/35 present; escapes still wrong |
| Album edition, zettel (35) | 11 pages; 35/35; 5.5 s |
| Album edition, eat (107), faithful | 30 pages; 107/107 (the legacy `## Source` fences account for 13 of the 30 pages) |
| … without `## Source` / with compact rows | 17 / **14** pages |
| Album edition, tv (23) | 3 → **2** pages with compact rows; 23/23 |
| Fonts (zettel edition) | 9 fonts, all Type0/CID; **0 Type 3** |
| PDF outline | groups → records, emoji preserved (`🪝 Intro › SWEs Build the Software Factory`) |

(`eat`'s "missing" `B-Unos` and `Sushi Nichi (Wonder)` are a `mutool` punctuation
artifact. They extract as `BUnos` and `Sushi Nichi Wonder` and are present.)

---

## 7. Implementation plan

**Phase 0: generic snapshot fixes (the FIX; about 0.5–1 day).**

1. `note.tex`: rebuild `BobCallout` and `BobEmbed` on `framed`'s `MakeFramed` with a
   2 pt `BobEmbedRule` `\FrameCommand`, so they break across pages. Keep the visual
   unchanged.
2. `obsidian.rs` `match_construct`: add a backslash-escape construct, emitting
   `Inline::Text(punct)`. Code spans already respect `is_escaped`.
3. `profile.rs` `collect_warnings`: an `Overfull \vbox` while `\output` is active
   becomes a render error.
4. Tests:
   - a callout longer than a page;
   - `\<` in a title;
   - a regenerated zettel fixture whose text layer contains every row.

**Phase 1: album edition (about 2–3 days).**

1. **Classification.** `classify.rs` gains `NoteKind::Album` and `NoteKind::Record`.
2. **Projection.** `transclusion.rs` gains an album branch beside `is_bob`. It builds a
   view from §5.2's sources, applies the body rules in §5.5, and keeps the anchors and
   assets of every record.
3. **View and serializer.**
   - `view.rs` gains `Block::AlbumContents`, `Block::RecordEntry`, and
     `Block::RecordRow`. The view stays engine-neutral.
   - The serializer emits §5.6's fenced divs.
4. **Masthead.** Kicker `ALBUM`, dek, meta, tally, and `bob-nav: false`; the Contents
   block replaces the H1 nav line.
5. **TeX side.** `note.lua` handlers and `note.tex` macros, with page refs and
   bookmarks.
6. **Selection and checks.**
   - `-S` group selection.
   - The dry-run `album:` line.
   - The coverage check (§5.7.1).
7. **Docs.** Update `docs/highlights-create.md` (Vault note targets) and
   `docs/records.md` (Related).

**Phase 2: small follow-ups (as needed).**

- One-record edition polish (R4).
- A `print:` album key, only when a real album asks for it:

  ```yaml
  print:
    omit_sections: [Source]   # eat, podcasts: migrated provenance fences
    omit: {status: [cut]}     # zettel, once cut records exist
  ```

**Phase 3: separate research.** Record-aware Highlights.

- At render time, write a `records.json` catalog beside `code.json`: stem, path, title,
  dest, and page range.
- Highlights sync could then group a reference's annotations under
  `### [[sase_blog_zettel/memory|AGENTS.md Files are Not Enough]]` instead of
  `### Page 5`.
- That would turn the "convert annotations into zettels" chore into a click-through.
- It touches the established sync renderer and Annotation Sections, so it gets its own
  study. Phase 1's per-record named destinations make it possible without rework.

**Re-generate step for the task (after Phase 0+1 land).**

```sh
bob ref create sase_blog_zettel -d                 # check: album line, 0 lost, earlier: hint
bob ref create sase_blog_zettel -f overwrite       # same day as the 261203 reading
# later day: bob ref create sase_blog_zettel, then mark ^ref-sase-blog-zettel-261203 [-]
```

---

## 8. Open questions for Bryan

1. **Order for albums whose walk and index differ** (`eat`: walk by category, index by
   status). I recommend the index (R6). If you would rather read restaurants by
   category, set `index_group_by: category`; Obsidian's index then changes to match.
2. **Prose-field inference** (scalar text without `suggest`). Is it acceptable, or do
   you want an explicit opt-in later?
3. **Regenerating an evolving album.** Should `-f overwrite` also replace the *newest
   earlier* snapshot of the same note when it has 0 highlights, instead of only
   same-day ones? That would stop unread dated snapshots from piling up. It conflicts
   with the deliberate dated identity of snapshots, so I left it out.

---

## 9. Recommended solution

**Build an album edition inside `bob ref create`, after a small generic fix.**

1. **Phase 0 (fix now).**
   - Make snapshot callouts and embeds breakable (`framed`, no new dependency).
   - Honor Markdown backslash escapes.
   - Treat a clipped page box as a render error.

   On its own, this already turns today's broken 2-page PDF into a complete 4-page
   index, and it protects every area and project snapshot.
2. **Phase 1 (the feature).**
   - Auto-detect albums and compile every record, in `[!records]` index order, into a
     booklet: album masthead → Contents with page numbers → group dividers → schema-
     driven entries.
   - Entries: choice chips, prose fields as leads, meta line, authored body without the
     walk line.
   - Compact rows for field-only records.
   - Per-record bookmarks and in-PDF jumps.

   Keep the projected Markdown semantic. Reuse bob's album and record models as the
   single source of truth. Enforce "every record exactly once" with a destination count
   that fails closed. No new flags: `-S` selects groups, and `-M` stays the literal
   print.
3. **Later, only on demand:** the `print:` album key, and record-aware Highlights
   grouping as its own research.

---

### Sources

- **bob-cli `2cd09bff`:**
  - `src/native/highlights_ref/note_snapshot/{note.tex,note.lua,classify.rs,obsidian.rs,serialize.rs,transclusion.rs,profile.rs}`
  - `src/native/highlights_ref/{render_tex.rs,pdf_dests.rs,sections.rs}`
  - `src/native/albums/{mod.rs,grouping.rs,index.rs,walk.rs,report.rs}`
  - `src/native/records/show.rs`
  - `src/native/projects/scan.rs`
  - `docs/highlights-create.md`, `docs/records.md`
- **Vault, read-only:**
  - `bob.md` (`^fix-ref-album-notes`), `sase_blog.md`
  - `sase_blog_zettel.md` and its 35 records
  - `eat.md`, `tv.md`
  - `ref/notes/sase_blog_zettel_261203.md` and its source store
  - `lib/notes/sase_blog_zettel_261203.pdf`
  - `ref/notes/sase_blog_261116.md`
  - `bob albums list -f json`
- **Memory:**
  - `roster:decisions`;
  - `decisions:{reference-sources-are-preserved-write-once, code-copy-reads-render-time-catalog, references-are-ingested-at-birth, cabinets-absorb-catalogs-at-render-time}`;
  - glossary `album-note`, `record-note`, `record-card`, `album-card`, `reference-note`, `annotation-section`, `cabinet`, `property-card`, `reference-task`;
  - `cli_rules.md`.
- **Prior research:**
  - `research:202610/area_project_note_reading_pdfs/area_project_note_reading_pdfs__final.md` (engine and content policy)
  - `research:202611/sase_blog_drafting_in_records/sase_blog_drafting_in_records__final.md` (how the zettel album is used)
- **Spike:** `album_notes_as_ref_pdfs__cld_assets/spike/` (generator, build script,
  coverage check, TeX macros) and the PNGs in `album_notes_as_ref_pdfs__cld_assets/`.
