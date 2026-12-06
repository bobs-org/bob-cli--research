# Numbered sections on generated track pages

- **Researcher:** grk
- **Date:** 2026-12-06
- **Swarm suffix:** `__grk`
- **Question:** How should Bob number the sections in generated track and subtrack note files so they look like prose notes (`1.`, `3.4`, …), and is that a good idea?
- **Peer reports:** not consulted (per swarm instructions).
- **Input material:** live vault track pages under `sase_blog_zettel/tracks/` and `eat/tracks/`; authored prose outline `sase_blog_contents.md`; `docs/prose.md` rules N1–N9; `docs/records.md` track heading table; `src/native/prose/sections.rs`; `src/native/albums/track_render.rs`; `src/native/highlights_ref/create.rs` (`has_manual_number`); bob-plugins Track Card (`249ze-track-card-model.js`, `241te-plugin-cabinet-track-records.js`) and Prose Card `.bob-secno` (`bob-articles`); glossary Album Track, Album Subtrack, Track Card, Prose Note; decisions `album-tracks-are-stored-projections`, `album-subtracks-nest-by-choice-parent`, `prose-notes-are-owned-prose`, `cabinets-absorb-catalogs-at-render-time`, `tree-notes-walk-sibling-rings`, `bob-cli-releases-ride-a-daily-train`; prior research `research:202612/album_track_notes/album_track_notes__grk.md`, `research:202612/album_subtrack_hierarchy/album_subtrack_hierarchy__grk.md`.

Figures rendered with mermaid-cli 12.0.0 under the Highlights PDF config (DejaVu Sans, `securityLevel: strict`).

| Figure | SVG size | Fit |
| --- | ---: | ---: |
| Today versus proposed | 580.6 × 530 px | 100% |
| Which headings number | 500.3 × 934 px | 95.6% |
| One writer | 460.9 × 366 px | 100% |

## Bottom line

**Build it, as house-style numbers on the generated outline, written by `bob albums sync`.** The product idea is right: a parent track already reads as a chapter, and a chapter without numbers is harder to scan, cite, and print than the prose notes Bryan already numbers. The naive reading of the request — run the prose formatter over every ATX heading on every track file — is the wrong design. It would number `### Notes` as `1.1`, turn 88 liked restaurants into a ranked list, and fight the Track Card, heading fragments, and PDF self-numbering gate.

The beauty target is already in the vault. `sase_blog_contents.md` numbers the SASE paper as `## 1. What is SASE?` / `### 1.1 Prompt language (macros)` / `## 2. How I use SASE`, and lists zettels as unnumbered `→` links under each section. Generated track pages should look like that outline once the records are expanded in place.

> Number **outline headings** with the prose house token (`1.` at depth 1, `1.1` at depth 2, `1.1.1` at depth 3). A nested subtrack heading always gets a number. Records under that heading continue the decimal. Own records on a parent chapter are the unnumbered lede (prose N2). Record-body headings (`Notes`, `Source`, `Idea`) stay bare. Leaf pages of an **outlined** Choices field number their records `1.`, `2.`, `3.`. Flat catalog fields (eat status, eat category, adventures slot) stay unnumbered in v1. `bob albums sync` is the only writer. Per-page counters restart at 1. Reuse the prose token grammar; do not run `bob prose format` on tracks.

![Proposed parent pages number nested subtrack headings and the records under them; the chapter lede and Notes stay bare.](numbered_track_sections__grk_assets/today_vs_proposed.png)

*Figure 1. What changes on a parent track page. Green is the proposal; grey is today. Source: `numbered_track_sections__grk_assets/today_vs_proposed.mmd`, Mermaid CLI 12.0.0 under the Highlights PDF config (SVG 581 × 530 px, fit 100%).*

## Critique of the plan

The request is a one-line product brief: start numbering sections in generated track and subtrack files, matching prose (`1.`, `3.4`). Leading the design means deciding **which headings are sections**, **who writes the token**, and **how far the number is allowed to travel**.

The brief is a good idea. Three facts make that clear.

1. **Track pages are already chapters.** `decisions:album-subtracks-nest-by-choice-parent` says a parent track reads as a chapter: own records first, then each subtrack as a section one heading level deeper. Live `sase_blog_zettel/tracks/section/what.md` is that chapter: six own zettels, then nine nested `↓ Section` headings. Without numbers, the Obsidian outline, the Records cabinet, Source mode, and GitHub all show a flat wall of H2s.
2. **Prose already solved the look.** `docs/prose.md` N5 writes `#…# NUMBER TITLE` with `1.` at depth 1 and `1.1` deeper. The Prose Card hangs that token in a muted tabular-nums `.bob-secno`. Copying that grammar and that paint is how the pages stay in the same house.
3. **Stored projections have to carry the token.** `decisions:album-tracks-are-stored-projections` rejected render-time hydration. CSS counters or a plugin-only overlay would number Reading view and leave Source, mobile, GitHub, and `-M` PDF prints bare. The number belongs in the bytes `bob albums sync` already owns.

The brief is also incomplete in the way `^album-tracks` and `^album-subtracks` were incomplete: it names the feeling and leaves the heading species unspecified. Four traps sit in that gap.

| Trap | What goes wrong |
| --- | --- |
| Number every ATX heading | Live `what.md` has 76 headings, 17 of them `Notes`. `## 3. Recursive SASE Improvement` / `### 3.1 Notes` is mechanical, not book-like. Record bodies are almost entirely `Notes` and `Source` (143 + 106 across album record files). |
| Number every record on every track | `eat/tracks/status/liked.md` is 88 H2s. `## 1. 787 Coffee` … `## 88. …` reads as a ranking, and inserting a title-sorted restaurant rewrites every later heading. |
| Album-wide inherited numbers | Auto-numbering root tracks of `section` as intro=`1.`, what=`2.` disagrees with the authored contents note, which treats intro as an unnumbered lede and starts the paper at `## 1. What is SASE?`. The generator cannot know which root is a lede. |
| Run `bob prose format` on tracks | Tracks are `type: "[[track]]"`. The formatter refuses `not-article`. It would also promote skipped levels (N3), number Notes (N1), and claim word-invariant authorship over a Bob-owned projection. |

Would I take a different approach than “stamp `1.` onto every heading”? Yes. The rest of this report is that approach.

## Requirement adjustments

These preserve the request. Each one is a change to the prompt as written.

**ADJ-1 — “Section” means the generated outline, not every ATX heading.** Number nested subtrack headings and the record headings that continue them. Leave record-body headings (`Notes`, `Source`, `Idea`, and any other heading emitted by `demote_and_neutralize`) bare. Prose numbers every authored heading because the author owns those headings. Track body headings are chrome stripped out of source records; numbering them is noise.

**ADJ-2 — Own records on a parent chapter are the unnumbered lede.** Prose N2: text before the first section is an unnumbered lede. On `what.md`, the six zettels that belong to `what` itself are that lede. `sase_blog_contents.md` already lists them as `→` links under `## 1. What is SASE?` with no numbers of their own. Numbering them `1.`–`6.` would push `📜 Prompt language` to `7.` and desync the paper outline.

**ADJ-3 — Number records on outlined fields; leave flat catalogs bare in v1.** An outlined field is a single-value Choices field that has at least one `parent:` on a choice. Today that is `sase_blog_zettel.section` (71 track pages in the vault, one parent chapter). Eat status (88 liked), eat category (16 coffee), adventures slot — those are catalogs. Numbering them looks like a leaderboard and churns large diffs. If Bryan later wants `## 1. 787 Coffee` on a coffee track, add an album opt-in. Default off for flat fields.

**ADJ-4 — Per-page counters restart at 1.** Each stored page is one document, like a prose note. `what.md` numbers its nested sections `1.`, `2.`, `3.`. `macros.md` numbers its records `1.`, `2.`, `3.`. The same zettel can be `1.1` on the parent (nested under section 1) and `1.` on its own leaf. That is the extract analog: a child page is its own note. Album-wide prefixes (`2.7.1` on a leaf) look like a subsection without a parent heading on the page, and they encode a paper numbering the author already set by hand in `sase_blog_contents.md`.

**ADJ-5 — Emit the token at generation. Do not format tracks as prose.** `heading_at` in `track_render.rs` is the write point. Share `strip_section_number` / `format_number` with prose so the token grammar stays one regex: `^(\d{1,3}\.|\d{1,3}(?:\.\d{1,3})+\.?)(?:[ \t]+|$)`. Do not call `bob prose format`, do not add `section_numbers:` to track frontmatter, and do not type tracks `[[prose]]`.

**ADJ-6 — Always on for outlined pages; no per-note toggle in v1.** Prose needs `section_numbers: false` because the author owns those notes. Tracks are Bob-owned read-only projections. A toggle on generated frontmatter is a switch nobody can reach without editing a file sync will overwrite. An album-level opt-out for flat fields can wait; outlined pages always number.

**ADJ-7 — Empty stubs keep their number.** An empty child is already a two-line heading plus `No zettels yet`. Numbering `## 9. 🎮 TUI and Telegram` on the parent, including when the subtree is empty, keeps sibling numbers stable when the first record arrives *elsewhere*. Adding a record to an empty stub does not insert a new outline slot; the slot already existed.

**ADJ-8 — Plugin matching strips the house token; paint copies `.bob-secno`.** The Records cabinet and `recordSheetTrackAnchorFor` today treat the metadata-cache heading text as identity and as a `#fragment`. After numbering, fallback links of the form `track.md#Agent Control Flow` miss `## 1. Agent Control Flow`. Strip the prose token before comparing titles. Wrap the stored token with the same muted hanging `.bob-secno` the Prose Card already uses, so Reading view looks like a prose chapter. Identity stays the ↗ / ↓ wikilink on the meta line (`249ze-track-card-model.js` already classifies by that link, not by “every H2 is a record”).

**ADJ-9 — Track PDF editions emit the same tokens.** `bob ref create` on a track path builds a card edition from source records; `-M` prints the stored page. The Lua filter treats a document with any manual number (`1. Title`, `2.3 Details`) as self-numbered and prints author text only, including mixed headings. Stored pages with ADJ-1’s mix (numbered outline, bare Notes) already print correctly. Native track editions must call the same `format_number` when they write group and record headings, so the packet matches the note.

**ADJ-10 — No JSON contract change in v1.** The number lives in the heading line. Clients that already parse headings keep working once they strip the token (ADJ-8). An additive `tracks.items[].number` can wait. No `!`.

**ADJ-11 — Escape a record title that already matches the house token.** Zero live record titles match. Still, if a future title is `1. Introduction`, write `1\. Introduction` after the generated token so a later strip does not eat the title. Bare numbers without a dot (`30 Burger`, `2024 taxes`, `Track 5`) stay, matching prose N6.

## Evidence

Measured 2026-12-06 against `~/bob` and this bob-cli checkout, plus bob-plugins `sase/repos/linked/bob-plugins`.

### The prose house style is the look to copy

`docs/prose.md` N1–N9, implemented in `src/native/prose/sections.rs`:

- Token: `1.` at depth 1 (trailing period), `1.1` / `1.1.1` deeper (no trailing period).
- Written form: `{hashes} {number} {title}` with one space between parts (`rewrite_heading`).
- Ownership: strip one leading token matching `^\d{1,3}\.` or `^\d{1,3}(\.\d{1,3})+\.?` plus whitespace.
- Depth 1 counter resets deeper counters. Depth > 4 is `deep-section` info, not a hard cap.
- The Prose Card wraps the token in `.bob-secno` (muted, `font-variant-numeric: tabular-nums`, hanging into the margin at ≥46rem, inline on print).

That is the entire visual language. Track pages should emit the same bytes and reuse the same paint. They should not reuse the formatter, the word-invariant, link repair, or `section_numbers` frontmatter.

### Live track pages show two heading species

`docs/records.md` heading table, confirmed by `track_render.rs` `heading_at` / `render_section` / `render_member` / `demote_and_neutralize`:

| Element | Level today |
| --- | --- |
| Section (nested subtrack) at depth k ≥ 1 | H(1 + k) |
| Record heading | H(2 + k) |
| Record body heading of source level L | H(max(L, 2) + 1 + k) |

On a parent (k = 0 for own records, k = 1 for the first nested section) that means own records and nested subtracks share H2 — they are siblings of the page outline — and Notes under an own record is H3, Notes under a nested record is H4.

Live counts:

| Page | H2 | H3 | H4 | `Notes` | Bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| `sase_blog_zettel/tracks/section/what.md` | 15 | 45 | 16 | 17 | 21 147 |
| `…/what/macros.md` | 6 | 2 | 0 | 2 | 3 382 |
| `…/section/intro.md` | 3 | 1 | 0 | 1 | small |
| `eat/tracks/status/liked.md` | 88 | 40 | 0 | 40 | 19 711 |
| `eat/tracks/category/coffee.md` | 16 | 6 | 0 | 6 | 4 157 |

Vault-wide: 71 track pages; 1 parent chapter that inlines `↓` sections (`what.md`). Eight albums. Zero record titles match the house token. Record-note bodies are `Notes` (143) and `Source`/`Idea`/`Draft` (106).

A naive prose pass over `what.md` would number 76 headings. The outline Bryan actually wants is nine nested sections plus the records under them, with six lede zettels and seventeen Notes left bare.

### The contents note is the beauty spec

`sase_blog_contents.md` (type `[[prose]]`) already numbers this album as a paper:

```markdown
## 1. What is SASE?
→ [[sase_blog_zettel/breadth_and_depth|Breadth and Depth]]
→ [[sase_blog_zettel/mayor_vs_cockpit|Mayor vs Cockpit]]
…

### 1.1 Prompt language (macros)
→ [[sase_blog_zettel/agent_control_flow|Agent Control Flow]]
…

### 1.2 Agent CLIs
…
## 2. How I use SASE
## 3. Why SASE is still NOT ready?
## 4. Future Work
## 5. Conclusion
```

Intro is a preamble of three `→` links, unnumbered. TUI exists in the album schema and is absent from this note (the note lags the outline). Generated numbering should follow the schema, including empty stubs and TUI as `9.` on `what.md`, rather than freeze the contents note.

The same page in generated form, under this design:

```markdown
## Breadth and Depth

[[sase_blog_zettel/breadth_and_depth|↗ Zettel]] · 🌱 Seed · Added 2026-12-03

> [!quote] Claim
> …

## 1. 📜 Prompt language (macros)

[[sase_blog_zettel/tracks/section/what/macros|↓ Section]] · 6 zettels · 🌱 6 seed

*Prompts as a language: macros, alternations, waits, and deterministic control flow.*

### 1.1 Agent Control Flow

[[sase_blog_zettel/agent_control_flow|↗ Zettel]] · 🌱 Seed · Added 2026-11-21

> [!quote] Claim
> …

#### Notes

- *2026-11-21 00:00* — …

## 2. 🤖 Agent CLIs

[[sase_blog_zettel/tracks/section/what/the_agent_cli|↓ Section]] · 4 zettels · 🌱 4 seed
```

And the leaf `macros.md`:

```markdown
## 1. Agent Control Flow

[[sase_blog_zettel/agent_control_flow|↗ Zettel]] · 🌱 Seed · Added 2026-11-21

## 2. Alternations
…
## 3. Layers of Prompt Management

### Notes
```

The number sits in front of the emoji on a subtrack heading, which is how a hanging `.bob-secno` should read: muted `1.` then `📜 Prompt language (macros)` in the title weight.

### Plugin and PDF already assume this grammar

The Track Card Records cabinet rebuilds the chapter from heading levels and the first wikilink after each heading (`249ze-track-card-model.js`): a target under `<album>/tracks/` is a section, a record path is a record. It does not assume “every H2 is a record.” Adding a token to the title does not change that classification. It does change `#fragment` fallbacks that use the raw record title; those need ADJ-8.

The PDF Lua filter (`has_manual_number` in `create.rs`) already recognizes `1. Title` and `2.3 Details` as author numbers. A mixed document (some headings numbered, Notes not) prints every heading as `unnumbered` LaTeX with the author-written text, and keeps them in Contents and bookmarks. That is the print behavior we want: outline numbers survive, Notes stay `Notes`, pandoc does not add a second `1`.

Native album/track editions currently write unnumbered group labels with a `Section i of n` kicker. That kicker is position-in-siblings, a different language from house decimals. After this work, edition group and record headings should carry the same `1.` / `1.1` the stored page carries. Keep the kicker; it is a count, not a section number.

![A nested subtrack heading is numbered; Notes and a parent chapter's own records are skipped; remaining records number only on an outlined field.](numbered_track_sections__grk_assets/which_headings.png)

*Figure 2. Which headings receive a house number. Any inbound Yes to the grey box skips numbering; any inbound Yes to the green box writes a token. Source: `numbered_track_sections__grk_assets/which_headings.mmd`, Mermaid CLI 12.0.0 (SVG 500 × 934 px, fit 95.6%).*

## Alternatives considered

| Approach | Verdict |
| --- | --- |
| **Prose-format the stored page** | Reject. Wrong type, numbers Notes, N3 would try to “fix” the intentional H2 collision of own records and nested sections. |
| **CSS counters / plugin-only** | Reject. Violates `decisions:album-tracks-are-stored-projections`. Source, GitHub, mobile, and `-M` prints stay bare. |
| **Number every record, every field** | Reject for v1. 88-item catalogs read as rankings and churn. Offer later as an album opt-in. |
| **Album-wide inherited numbers** (`what` = 2, macros = 2.1, zettel = 2.1.1) | Reject. Fights the authored contents note’s lede; a leaf that opens at `2.1.1` looks unfinished; adding an own-record to `what` would renumber every nested chapter. |
| **Number only nested `↓` headings, never records** | Close, but a 6-zettel leaf stays a wall of H2s. Records on outlined leaves *are* that chapter’s sections. |
| **Store the number in frontmatter / JSON as identity** | Reject. Numbers are projection, like the rest of the page. Identity remains `(album, field, key)` and the ↗ / ↓ links. |
| **`<ol>` / ordered Markdown lists instead of heading tokens** | Reject. Loses heading outline, bookmarks, Records cabinet jumps, and the prose look. |

## Recommended solution

Ship numbered outline headings as part of the existing stored-track writer. One function, one token grammar, three readers.

![bob albums sync writes the house token into the stored page; the Track Card styles it and the PDF keeps author numbers.](numbered_track_sections__grk_assets/one_writer.png)

*Figure 3. Who writes the numbers so every reader agrees. The thick arrow is the only vault write. Source: `numbered_track_sections__grk_assets/one_writer.mmd`, Mermaid CLI 12.0.0 (SVG 461 × 366 px, fit 100%).*

### T-rules (track numbering)

Copy the prose house, scoped to generated outline nodes.

| Rule | Behavior |
| --- | --- |
| T1 — Species | Number two species: nested subtrack headings (`render_section`) and record headings (`render_member`) that T3–T4 allow. `demote_and_neutralize` never prefixes a token. |
| T2 — Token | Identical to prose N5: depth 1 writes `1.`; deeper writes `1.1`, `1.1.1`. `{hashes} {number} {title}`. Share `format_number` / `strip_section_number`. |
| T3 — Parent chapter | Own records are the lede: no token. Then each child in sibling (declaration) order, including empty stubs: depth-1 numbers `1.`, `2.`, …. Records assembled under a child take depth 2 (`1.1`, `1.2`). Grandchild sections take the next depth. |
| T4 — Leaf of an outlined field | No nested `↓` sections. Each own record is depth 1: `1.`, `2.`, `3.`. |
| T5 — Flat field | No `parent:` on any choice of that field. Write today’s titles. |
| T6 — Page scope | Counters live on the page being rendered. They restart at 1. Child files are assembled from source records, never by copying numbered headings out of the parent file, so a leaf’s `1.` is computed on that leaf. |
| T7 — Past H6 | Today’s bold-paragraph fallback stays. If that node would have been numbered, prefix the token on the bold line (`**1.2.3 Title**`). Rare; the zettel tree is well under the H6 budget. |
| T8 — Title collision | If `strip_section_number(title).token` is some, write the rest escaped when the rest would still parse as a token; otherwise write the rest. Live vault: zero hits. |
| T9 — Idempotency | Sync already replaces the whole body. Re-running with unchanged outline bytes is a no-op. Numbers are a pure function of (field outline, sibling order, member order, T3–T5). |

### Writer

`src/native/albums/track_render.rs`:

- Thread an outline counter through `render_own_records` / `render_section` / `render_member`.
- `heading_at(level, title)` gains an optional number: `heading_at(level, number, title)` calling shared `rewrite_heading`.
- Detect “this field is outlined” from the same `ChoiceOutline` `render_section` already takes.
- Golden fixtures: `chapter-what.golden.md` becomes the specimen above; `chapter-macros.golden.md` and leaf goldens gain `1.` on record H2s; `eat-liked.golden.md` stays unnumbered.

Extract `format_number`, `strip_section_number`, and the regex from `prose/sections.rs` into a small shared module (for example `src/native/markdown/section_number.rs`) so prose, tracks, and any edition caller cannot drift.

`src/native/highlights_ref/note_snapshot/serialize.rs` `render_edition_group_heading` / `render_edition_record`: prefix the same token. Group depth `d` uses the outline depth, not the Markdown clamp. Record numbers continue under their group. Flat album editions (eat) stay unnumbered, matching T5.

No new CLI flag. `bob albums sync` is already the writer (`decisions:album-tracks-are-stored-projections`). Help text in `albums/cli.rs` can mention numbered outline headings in one sentence.

### Readers

- **Source / GitHub / mobile:** the bytes are the design. Hanging `.bob-secno` is optional paint.
- **Track Card:** strip the token when comparing a heading to a record title or building a no-cache fragment. Display may keep the token. Wrap it with `.bob-secno` in Reading and Live Preview, copying `bob-articles` styles onto the track note class so the number sits in the margin on a wide pane and stays inline on print. Records cabinet rows can show the token; jumps stay level + occurrence.
- **PDF:** stored-page `-M` already does the right thing once tokens exist. Native editions must emit them (above). Mixed Notes headings keep the self-numbered path.
- **Walk:** `[n` / `]n` remain sibling rings of choices. Numbers are not walk identity (`decisions:tree-notes-walk-sibling-rings`).

### Docs and memory

- `docs/records.md` track heading table: add a Number column and the T-rules. Behavior change belongs in this contract (`docs.md`).
- Plugin reference `docs/track-card.md`: strip rule, `.bob-secno`, cabinet titles may include the token.
- Glossary Album Track / Album Subtrack: one sentence that outline headings carry house numbers.
- After the plan lands, a decision record: generated track outline headings use the prose house token; record-body headings and flat catalogs do not. Cite this report.

### What v1 does not do

- Number eat / adventures / other flat catalogs.
- Inherit album-wide prefixes onto leaf pages.
- Add a Contents block at the top of the track (Obsidian outline + Records cabinet + PDF Contents already cover it).
- Put `section_numbers:` on track YAML.
- Number the Track Card title itself (the page *is* the section; body headings start at `1.`).
- New JSON fields.
- Write-back editing of numbers.

## Is this a good idea?

Yes. A generated chapter that already inlines a paper outline, sitting next to a prose note that already numbers that outline, should wear the same numbers. The cost is real and contained: outlined-field goldens and a plugin strip, plus one shared token helper. The cost of the naive version — numbering Notes and 88 restaurants — is ugliness and churn for no citation benefit.

The first sync after this ships will rewrite `what.md` and every zettel section leaf. That is one guarded `albums: sync` commit, the same shape as the chapter-pages landing. Flat albums stay byte-identical, which is the reliability test: eat liked does not move.

## Implementation order

1. Extract the token helpers; prove prose tests still pass.
2. Number `render_section` headings on outlined fields; update `chapter-what.golden.md`.
3. Number nested `render_member` headings under those sections; number outlined leaves; update leaf goldens.
4. Confirm eat goldens unchanged.
5. Plugin: strip + `.bob-secno`; extend `test-ledger-tools-cabinet-tracks.cjs` and track-card UX tests with numbered headings.
6. Edition serializer uses the same helper; add a fixture that a track edition heading equals the stored-page heading.
7. `docs/records.md` + track-card plugin reference + glossary sentence.
8. Decision record once the behavior is on master.

No CLI contract break. No `!`. One writer. The pages get quieter, not louder: muted `1.` in the margin, title in the same weight they have today, Notes still named Notes.
