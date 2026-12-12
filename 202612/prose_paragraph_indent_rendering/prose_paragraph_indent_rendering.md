# Rendering indented paragraphs in prose notes — consolidated report

> **Research query:** What is the best way to implement the `^render-indent-para-prose`
> task in `~/bob/bob.md`? Is the plan a good idea, would a different approach be better,
> which requirement adjustments are justified (called out clearly), and what solution is
> recommended?

![Prose paragraphs research overview infographic: recommendation to build; a blank line, not a single newline, starts a paragraph; a book-style first-line indent with spacing unchanged; classify body paragraphs before styling; paint in Live Preview and Reading view with no file writes; and guardrails](prose_paragraph_indent_rendering_infographic.png)

## Bottom line

**Verdict: BUILD.**

**Build it — as a display-only "book paragraphs" look inside the existing Bob Prose
plugin (`bob-plugins/plugins/bob-articles`).** All four researchers independently
reached the same core design: paint a first-line indent on classified body paragraphs
at render time; never touch the Markdown bytes, the `bob prose format` contract, or
bob-cli at all. The work is small, reversible, plugin-only (so the bob-cli release
train is not implicated), and consistent with the
[governing decisions](#ground-truth).

One [semantic adjustment](#requirement-adjustments) must be settled before
implementation, and it is the most important finding of the swarm: **a paragraph is a
blank-line-separated Markdown paragraph, and the feature must not reinterpret single
newlines as paragraph breaks.** The screenshot itself demonstrates why
([next section](#ground-truth)).

## Ground truth

Lead-verified. Facts every claim below rests on; where researchers disagreed, the lead
re-verified:

1. **The screenshot shows Live Preview, not Reading view** (vim relative line numbers
   visible). A Reading-view-only CSS rule would miss the surface Bryan boxed.
   Confirmed by direct image inspection.
2. **The two boxed "paragraphs" were one Markdown paragraph at screenshot time.**
   Vault commit `3f9519079` (16:13:42, six seconds before the 16:13:48 screenshot)
   shows "…Let me clarify." and "I'm not saying…" as adjacent source lines with **no
   blank line between them**. Bryan pressed Return once, saw no visual paragraph
   break, and worked around it ~2 minutes later by inserting a blank line
   (`2ade040b7`, 16:15:45). Verified independently by cdx, cld, and the lead. (grk's
   caption calling the boxed region "two body paragraphs" is incorrect for the
   screenshot-era source.) So the incident behind this task is partly an *invisible
   soft break*, not only missing indentation.
3. **The vault has exactly two live prose notes**: `sase_blog_contents.md` (166
   lines, the real essay) and `word_of_day.md` (a one-line redirect stub), plus
   `_templates/new_prose.md`. mus's third hit (`AGENTS.md`) is a body-text *mention*
   of the type string, not a typed note — lead-verified. Blast radius is tiny;
   `sase_blog_contents.md` is the acceptance fixture.
4. **The real note is mostly not body paragraphs.** Current composition: 71 zettel
   trail lines (`→ [[…]]`), 13 exact-`TODO` stubs, 4 body paragraphs, 4 footnote
   definitions. All 71 trail lines match sase.sh `tools/blog_import`'s strict
   `ZETTEL_RE` (`^\s*→\s*\[\[[^\]\n]+\]\]\s*$`) — lead-verified. A naive
   "indent every paragraph" rule would chiefly indent the zettel outline tree, which
   the screenshot deliberately left *outside* the red box.
5. **Plugin seams exist and are confirmed**: `bob-articles` 0.6.1 (minAppVersion
   1.8.7) already registers a CodeMirror `ViewPlugin` (section-number decorations)
   and a Markdown post-processor in `src/035-plugin-look.js`, toggles the
   `.bob-article` scope class per Markdown leaf in `src/030-plugin.js`, and owns the
   prose look in `styles.css` (40rem measure, 1.65 leading, serif, `text-wrap:
   pretty`) with **no `text-indent` today**. Hand-edited fragments must stay ≤ 1000
   lines (bob-plugins `AGENTS.md`).
6. **Governing decisions** (lead-read): `decisions:prose-notes-are-owned-prose`
   (formatting confined to the note type; bob never changes words — CSS paint is
   layout), `decisions:cabinets-absorb-catalogs-at-render-time` (render-time paint
   over stored bytes is the house pattern), `decisions:task-block-anatomy`
   ("clients draw from bob's classification" — but that rule exists because
   split-brain *writers* corrupted bytes; a display-only plugin-local classifier
   risks only a wrong indent, never corruption, so a local twin is acceptable for
   v1; see "Promote to bob-cli" under [follow-ups](#follow-ups)).
7. **Publish-path coupling**: sase.sh's `tools/blog_import` strips `ZETTEL_RE` lines
   and joins paragraph lines; MkDocs has no `nl2br`. Obsidian renders a single
   newline as `<br>` (`strictLineBreaks` off). Any scheme that promotes single
   newlines to paragraphs would make Obsidian show breaks the published post
   silently drops (cld).

## Where all four reports agree

Consensus — treat as settled.

- Build it; the look fits the existing serif/measure "document" treatment of prose
  notes and makes paragraph starts scannable.
- **Display-only.** No leading spaces/tabs/`&nbsp;` in files (4 spaces = indented
  code block; diff churn; word-invariant hazards), no formatter rule, no frontmatter,
  no vault migration, no bob-cli change, no new JSON contract. Plugins-off degrades
  to plain Markdown.
- **Markdown paragraph semantics.** Blank line = paragraph boundary. Soft breaks,
  hard breaks, and soft wraps never create a new indent.
- **First-line indent via `text-indent`** (not padding, which shifts every wrapped
  line), exposed as a CSS custom property. Scope through the existing `.bob-article`
  gate (prose + legacy `[[article]]` notes only; not prose *sections* in area/project
  notes; not embeds of foreign notes; not the record pane).
- **Both Live Preview and Reading view; Source mode stays raw.**
- **Never redefine 4-space indented code** (mus): it would break CommonMark, F6
  blank-run rules, the pinned `indented_code_links_and_blank_runs_are_preserved`
  test, link masking, and every non-prose note using 4-space continuations.
- **Keep Live Preview blank lines at full height**: collapsing them desyncs the vim
  relative-number gutter and caret that the screenshot shows in active use.
- Vault CSS snippets and the third-party Pretty Paragraphs plugin are rejected
  (unscoped, content-blind to trail lines, collapse blank lines, bypass
  bob-plugins ownership and `bob plugins sync`).

## Disagreements resolved

1. **Pure CSS vs classifier.** mus proposed CSS-only (`p + p` plus a `.cm-line`
   equivalent). cdx disproved this empirically in a real Obsidian 1.15.1 probe:
   Reading view wraps each block in `div.el-p`, so `p + p` never matches top-level
   body paragraphs (the working form is `.el-p + .el-p > p`, and even that misses
   list-continuation traps); Live Preview's syntax tree has **no Paragraph nodes**
   for plain text, and list lines carry inline `text-indent` CSS would fight.
   Independently, cld and grk showed the exclusions are *content-dependent* (trail
   lines, `TODO` stubs) and inexpressible in CSS. **Resolution: a pure JS
   [classifier](#classifier) feeding `Decoration.line` in Live Preview and a
   post-processor in Reading view. CSS only paints classes.** This is unanimous once
   cdx's DOM evidence is on the table.
2. **Book convention (flush after headings) vs indent-all.** cdx, cld, and mus
   recommend the book rule: indent only a paragraph that directly follows another
   paragraph; the first paragraph after a heading/callout/list/code stays flush. grk
   dissents: with blank-line gaps retained, mixing flush-first with gaps is "the
   worst of both", and today only ~2 paragraphs would indent. **Resolution
   (recommended default): book convention.** It is the typographic standard (W3C,
   Butterick), three of four researchers converge on it, and the classifier computes
   previous-block context anyway, so flipping to indent-all later is a one-line
   change. Do set the expectation with Bryan: on today's draft only 2 paragraphs
   indent (lines 12 and 159); the payoff grows as TODOs become prose. If that feels
   too sparse in practice, switch to indent-all — a trivial, reversible tweak.
3. **The "joined" soft-break marker.** Only cld proposes it: a quiet Live Preview
   affordance (e.g. a faint dotted left-margin rule) on continuation lines of a
   multi-line paragraph, meaning "this joins the line above — add a blank line to
   start a paragraph." **Resolution: include it in v1** (clearly an addition beyond
   the literal ask — flag it to Bryan). It is the only part of the design that
   answers the *actual incident*: at screenshot time the indent feature alone would
   have shown nothing, because there was no second paragraph. The classifier already
   computes the role, so the cost is one decoration class and a few CSS lines. It
   must stay informational, not an error — a deliberately hard-wrapped line (e.g.
   the old line-137 TODO) is legitimately joined. Cheap to drop if vetoed.
4. **Reading-view spacing compaction (true book style: indent + no gap).** cld wants
   it in v1 for Reading view/export; cdx explicitly defers it; grk defers; mus's
   sketch included `margin-block-start: 0`. **Resolution: defer.** v1 is indent-only
   in both views with spacing unchanged. This isolates the requested feature,
   avoids a Live Preview/Reading divergence debate, and stays reversible. The
   classifier classes make compaction a later pure-CSS follow-up.
5. **Setting vs none.** cld proposes a `paragraphStyle` dropdown; grk and cdx say
   no new setting. **Resolution: no settings UI in v1.** Two prose notes don't earn
   a knob; the `--bob-prose-indent` custom property is the override (set it to 0 in
   a snippet to disable). Revisit only if a prose note wants flush body type.
6. **Trail-line pattern.** cld uses `blog_import`'s strict `ZETTEL_RE`; grk a looser
   `^\s*→(\s|$)`. All 71 current trail lines match the strict form (lead-verified).
   **Resolution: use the strict `ZETTEL_RE` for publish parity**, and document the
   cross-repo coupling so a change to either side is a known update to the other.
7. **Indent size.** 1.5em (cdx, cld, grk) vs 2em (mus). **Resolution: 1.5em**
   default via the CSS variable (within Butterick's 1–4× point size; near one line
   of the 1.65 leading). Tune after a week of use.

## Requirement adjustments

Consolidated — all beyond the task's one sentence.

1. **ADJUSTED — "indented paragraphs" means first-line indents on Markdown
   paragraphs.** Blank-line boundaries only; single newlines are soft breaks and
   never indent. If "one Enter = new paragraph" authoring is actually wanted, that
   is a separate proposal (keymap/dialect) — do not smuggle it into rendering.
2. **ADDED — book convention.** Indent only when the previous flow block is also a
   body paragraph (recommended default; see
   [disagreement 2](#disagreements-resolved)).
3. **ADDED — eligibility.** Only top-level body paragraphs. Excluded: headings,
   lists and their continuations, quotes/callouts (incl. `[!summary]`), fenced and
   indented code, math, tables, frontmatter, thematic breaks, footnote definitions,
   `%%`/HTML comments, embed/image-only blocks (figures), trail lines (`ZETTEL_RE`),
   and exact-`TODO` stubs. Inline emphasis/links/code inside prose do not
   disqualify.
4. **ADDED — transparency.** Trail-only blocks, footnote definitions, and comments
   are transparent when computing "follows a paragraph" (mirrors the published post,
   where trails vanish).
5. **ADDED — surfaces.** Live Preview + Reading view (and hover/PDF export where the
   post-processor classes reach). Source mode untouched. Non-prose notes, embedded
   foreign notes, and the prose note's own cards unaffected.
6. **ADJUSTED — spacing unchanged in v1.** Live Preview blank lines keep full
   height; Reading-view paragraph gaps stay. Book-style compaction is a
   [named follow-up](#follow-ups), not part of this task.
7. **ADDED — joined marker** (quiet, informational, Live Preview only). Addition
   beyond the literal ask; see [disagreement 3](#disagreements-resolved).
8. **ADDED — no settings UI; one CSS custom property** (`--bob-prose-indent:
   1.5em`).
9. **ADDED — passive paint.** Classification is local, synchronous JS: no `bob`
   subprocess, no vault writes, zero work on non-prose editors. Indentation must not
   depend on the CLI outline snapshot or stale-hints machinery.
10. **ADDED — negative requirements.** 4-space-indented lines still render as code;
    the formatter neither gains nor loses indent behavior; extract/inline carry
    bytes verbatim; no `Cargo.toml`/`CHANGELOG.md` edits (nothing in v1 touches
    bob-cli, so the release train is irrelevant).

[The paragraph-context diagram](#figure-paragraph-context) traces how the classifier
carries previous-block context, so trail-only blocks, footnote definitions and comments
pass through without changing whether the next body paragraph is flush or indented.

<div id="figure-paragraph-context">

```mermaid
---
title: "Proposed: context for eligible body paragraphs"
---
stateDiagram-v2
  direction TB
  state "Flush next<br/>body paragraph" as FLUSH
  state "Indent next<br/>body paragraph" as INDENT
  [*] --> FLUSH: Note start
  FLUSH --> INDENT: Body paragraph / flush
  INDENT --> INDENT: Body paragraph / indent
  INDENT --> FLUSH: Heading, callout, list or code
  FLUSH --> FLUSH: Transparent block
  INDENT --> INDENT: Transparent block
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class FLUSH focus
  class INDENT outcome
  class FLUSH proposed
  class INDENT proposed
```

_Body paragraphs advance context; headings, callouts, lists and code reset it; transparent trail-only blocks, footnote definitions and comments preserve it._

</div>

## Recommended design

All work in **bob-plugins**, plugin `bob-articles`. No bob-cli changes.

### Classifier

New pure fragment (e.g. `src/026-paragraph-roles.js`, well under the 1000-line cap):
`articleParagraphRoles(text) → Map<lineIndex, role>` with roles
`flush | indent | joined | trail | figure`. Skip frontmatter; track fences, `$$` math,
`%%`/HTML comments; group lines into blocks (headings incl. pre-save setext, lists +
lazy continuation, quotes, tables, footnote defs, thematic breaks, indented code); walk
blocks with previous-block context, treating transparent blocks per
[adjustment 4](#requirement-adjustments). Freeze cases in a `vectors.json`-style
fixture so the suite can later be promoted to a bob-cli canonical copy if bob ever
consumes paragraph roles. Plain text has no syntax node in Live Preview, so absence of
a token is not proof of eligibility — the classifier works on buffer text, with syntax
tokens used only to exclude protected regions. When a region is uncertain, leave it
unindented.

### Live Preview

New fragment (e.g. `src/036-plugin-paragraphs.js`) registering a `ViewPlugin` through
the existing look lifecycle: on construction/`docChanged`/gate change, classify the
document and emit `Decoration.line({class: "bob-prose-indent"})` and
`…"bob-prose-joined"` on the first physical source line of eligible paragraphs / on
continuation lines. `Decoration.none` immediately for non-prose views. A
whole-document rescan is linear and trivial at real prose sizes (166 lines); add a
perf-suite case (e.g. a 5,000-line fixture with a per-update budget) before building
incremental machinery, and never use a short fixed look-behind (long fences/lists
break it).

### Reading view

Post-processor beside `articleRenderReadingSecnos`: per top-level paragraph block, use
`ctx.getSectionInfo(el)` for source text + line range, classify once per render pass
(memoize on text), and tag `<p>` with `bob-prose-indent`. Do **not** keep
cross-callback "previous paragraph" state — rendering is chunked (cdx). No section
info (some embeds/hovers) → leave flush; degrade safely.
[The source-derived rendering diagram](#figure-source-derived-rendering) shows Live
Preview classifying the document buffer and Reading view classifying section source,
so neither relies on render order; missing section info leaves Reading view flush.

<div id="figure-source-derived-rendering">

```mermaid
---
title: "Proposed: how do both views get context?"
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 170
---
flowchart TB
  subgraph LP["Live Preview · Bob Prose plugin"]
    BUFFER["`**Document buffer**<br/>Current source text`"]
    LPROLES["`**Paragraph classifier**<br/>Document-wide context`"]
    LPAINT["`**Line decorations**<br/>Indent and joined marker`"]
    BUFFER -.->|"Classify on construction,<br/>edits or gate changes"| LPROLES
    LPROLES -.->|"Apply line roles"| LPAINT
  end
  subgraph RV["Reading view · Bob Prose plugin"]
    INFO{{"`**Source section available?**`"}}
    RPROLES["`**Paragraph classifier**<br/>Section source and line range`"]
    RPAINT["`**Paragraph class**<br/>Indent eligible paragraphs`"]
    FLUSH["`**Leave flush**<br/>Missing source context`"]
    INFO -.->|"Yes: classify source,<br/>memoize on text"| RPROLES
    RPROLES -.->|"Tag paragraph elements"| RPAINT
    INFO -.->|"No"| FLUSH
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class BUFFER,LPROLES,RPROLES focus
  class INFO decision
  class LPAINT,RPAINT,FLUSH outcome
  class BUFFER,LPROLES,RPROLES,INFO,LPAINT,RPAINT,FLUSH proposed
  style LP fill:none,stroke:#3B78C2
  style RV fill:none,stroke:#3B78C2
```

_Both views derive paragraph roles from source; Reading view leaves paragraphs flush when section information is unavailable._

</div>

### CSS

`styles.css`: `.bob-article { --bob-prose-indent: 1.5em; }`; indent rules for
`.cm-line.bob-prose-indent` under `.markdown-source-view.mod-cm6.is-live-preview` and
for `p.bob-prose-indent` in rendered Markdown; a faint dotted `::before` rule for
`.bob-prose-joined`. Use `text-indent`, never `each-line`/`hanging`/padding.

### Docs

A short "Paragraph look" passage in `docs/bob-articles.md` (plugin reference), keep the
generated inventory current (`npm run docs:check`). Document the `ZETTEL_RE` coupling
with sase.sh `blog_import`.

### Tests

Classifier vectors covering: note-first paragraph; paragraph→paragraph;
heading→paragraph; `[!summary]`→paragraph; trail-only block between paragraphs
(transparent); a trail line lazily inside a paragraph; footnote defs; fences containing
blank lines/fake paragraphs; math; comments; setext; list/quote lazy continuation;
tables; embed-only figure; joined lines; CRLF/BOM. Plus two real-note snapshot
fixtures: current `sase_blog_contents.md` → indents at lines 12 and 159 only, all 71
trail lines untouched; the screenshot-era version (`3f9519079`) → line 158 `flush`,
line 159 `joined`. Extend the existing CSS-presence test. One real-Obsidian acceptance
pass on a scratch vault (cdx's probe harness exists): both views, light/dark, narrow
pane, caret at column 0 of an indented paragraph, vim motions and relative numbers
unchanged, toggle modes, non-prose note untouched, unchanged note hashes.

### Ship

`npm ci`/`npm run build` (regenerate `main.js`, never hand-edit), `npm test`,
`bob plugins sync`. After it settles, record the decision (e.g.
`prose-paragraphs-are-markdown-paragraphs`) via `/sase_memory_write`.

## Risks and verification points

- **Caret behavior with `text-indent` on `.cm-line`** (grk): community snippets use
  it and CM6 measures from the DOM, but verify the caret at column 0 of an indented
  line; fallback is skipping indent on `.cm-active`. No indentation flicker on mere
  cursor entry (cdx); IME must keep working.
- **Version span**: cdx's DOM probe ran on Obsidian 1.15.1; the manifest supports
  ≥ 1.8.7. Verify the `.el-p` wrapper and token assumptions on the supported floor
  or document the tested boundary.
- **Chunked/virtualized rendering**: no cross-callback state in the post-processor;
  establish Live Preview context from the document, not DOM siblings at the
  viewport edge.
- **Hard-wrapped paragraphs** will show joined markers — correct and informational,
  but it is why the marker must stay quiet.
- **Coupling**: the trail regex mirrors `blog_import`; document it as a shared
  convention (a change on either side is a known update to the other).
- **Expectation**: only 2 paragraphs indent in today's draft. The feature's value
  shows as the essay fills in; don't judge it dead on arrival.

## Open questions and recommended defaults

For the planning agent:

| # | Question | Recommended default |
| --- | --- | --- |
| 1 | Flush-first (book) or indent every body paragraph? | Book convention; flip is a one-line classifier change if too sparse. |
| 2 | Ship the joined soft-break marker in v1? | Yes, quiet and informational (flag as an addition Bryan can veto). |
| 3 | Compact Reading-view paragraph spacing (true book style)? | Defer to a follow-up; v1 keeps spacing in both views. |
| 4 | Indent size? | `1.5em` via `--bob-prose-indent`; tune after a week. |
| 5 | Settings UI? | None in v1; CSS variable is the override. |
| 6 | Indent the published sase.sh post too? | No — web convention (gaps) stays on mobile-width columns. |
| 7 | Trail-line pattern? | `blog_import`'s strict `ZETTEL_RE`; document the coupling. |
| 8 | Decision record after shipping? | Yes: paragraph = Markdown paragraph; paint-only; soft break shows as joined. |

## Follow-ups

Out of scope; file separately.

- sase repo `tools/blog_import`: warn when a published paragraph contains a
  non-trail soft break — that is where meaning is actually lost (different project).
- "Enter starts a paragraph" ergonomics (prose-note keymap inserting a blank line);
  needs vim `o` care — live with the indent + joined marker first.
- Promote `→` outlines to nested lists so they stop being paragraphs at all.
- Reading-view/export spacing compaction once the indent is trusted.
- Promote the classifier + vectors to bob-cli only if bob gains a consumer (e.g. a
  `joined-lines` prose finding, or note-snapshot PDF parity — the LaTeX template
  currently sets `\parindent 0pt`).
- Optional bob-cli test pinning the tab-indent classification accident (mus): a
  tab-led line classifies as Paragraph today by accident, not rule.

## Task and inputs

- Task: `~/bob/bob.md` → `^render-indent-para-prose` — "Start rendering indented
  paragraphs in prose notes!" (`[created::2026-12-11]`, screenshot
  `img/20261211_161348.png`).
- Inputs: four independent researcher reports (`__cdx`, `__cld`, `__grk`, `__mus`,
  sibling files in this directory) plus the lead's own verification of every disputed
  fact (vault git history, prose-note inventory, note composition, plugin seams,
  governing decisions).
- Date: 2026-12-11. Lead: consolidation agent for dispatch `research.6e`.

## Sources

- Sibling reports: `prose_paragraph_indent_rendering__{cdx,cld,grk,mus}.md` (grk's
  figures live in `prose_note_paragraph_indent__grk_assets/`).
- Vault (lead-verified): `~/bob/bob.md:52`; `img/20261211_161348.png`;
  `sase_blog_contents.md` at `3f9519079`, `2ade040b7`, and HEAD (71 strict-`ZETTEL_RE`
  trail lines, 13 `TODO` stubs, 166 lines); `AGENTS.md:15` (type *mention*, not a
  prose note); `word_of_day.md` frontmatter.
- bob-plugins (lead-verified): `plugins/bob-articles/src/` fragments 010–050,
  `035-plugin-look.js` (ViewPlugin + post-processor seams), `styles.css` (no
  `text-indent`), `manifest.json` (0.6.1, minAppVersion 1.8.7), `AGENTS.md`
  (1000-line fragment cap).
- bob-cli: `docs/prose.md` (F-rules, word invariant, X/I/L rules),
  `src/native/prose/scan.rs`, `layout.rs`, `verify.rs`, `markdown.rs:174`,
  `tests/mod.rs:223` (per mus/cdx).
- sase repo: `tools/blog_import` (`ZETTEL_RE`, line join), `mkdocs.yml` (no `nl2br`)
  (per cld).
- Memory (lead-read): decisions roster; `decisions:prose-notes-are-owned-prose`;
  `decisions:task-block-anatomy`; `decisions:cabinets-absorb-catalogs-at-render-time`.
- External: CommonMark §paragraphs; MDN `text-indent`; Obsidian decorations docs;
  W3C paragraph-indent example; Butterick (first-line indents; space between
  paragraphs); Obsidian forum first-line-indent threads; Pretty Paragraphs plugin
  (rejected prior art).
