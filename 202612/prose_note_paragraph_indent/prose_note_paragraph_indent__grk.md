# Render first-line indents in prose notes

> **Research query:** How should Bob start rendering indented paragraphs in
> prose notes (`bob.md` `^render-indent-para-prose`)? Critique the plan, say
> whether a different approach would be better, clearly call out any justified
> changes to the requirements, and end with a recommended solution.

## Bottom line

**Yes — do it. Do it as a Bob Prose look, not as a formatter or source change.**
Add a first-line indent on *classified body paragraphs* under the existing
`.bob-article` class. Leave the Markdown bytes, `bob prose format`, and the
zettel `→` outline alone.

The task as written is a good idea and a small one. The screenshot is Live
Preview of `sase_blog_contents` §6: two flush-left body paragraphs inside a
serif measure that already exists. The missing piece is print-style first-line
indent on those paragraphs. Naive `p { text-indent }` is the wrong
implementation. On 2026-12-11 that note has **4 body paragraphs, 21 `→` outline
blocks, and 13 `TODO` stubs**. Indenting every paragraph would mark the outline
tree, which is most of the note.

Recommended solution: a pure classifier plus CSS `text-indent: 1.5em` on a
positive class `.bob-article-indent`, in Live Preview and Reading view, scoped
to prose notes. No new setting, no CLI, no Rust, no decision record.

## Is this a good idea

**Yes**, on four conditions that the rest of this report spells out:

1. indent is **render-time look**, never stored;
2. only **body paragraphs** indent;
3. Live Preview and Reading view both get it, because the screenshot is Live
   Preview;
4. Source mode stays flush.

Why it is worth doing:

- The Bob Prose look already treats prose notes as documents: 40rem measure,
  1.65 line height, serif body, hanging section numbers
  (`research:202610/article_notes_formatting_and_section_numbering/article_notes_formatting_and_section_numbering.md`,
  `plugins/bob-articles/styles.css`). First-line indent is the next piece of
  that look, not a new product.
- `decisions:prose-notes-are-owned-prose` lets bob format *layout* and forbids
  changing words. CSS is layout. Leading spaces in the file are not.
- `decisions:cabinets-absorb-catalogs-at-render-time` is the same pattern:
  stored bytes stay bob's; the plugin paints.
- Blast radius is two real prose notes (`sase_blog_contents`, `word_of_day`)
  plus the `new_prose` template.

What would make it a bad idea:

- Writing indent into Markdown (four spaces become a code block; git churn;
  Vim line-wise editing fights it).
- Teaching `bob prose format` to emit indent (the word invariant and F-rules
  already refuse reflow).
- Indenting every `<p>` in `.bob-article` (the outline and TODOs dominate).
- Coupling this to `^better-prose-notes` (snapshots and agent PRs). That is a
  different epic.

![The Conclusion of sase_blog_contents in Live Preview, with two flush-left body paragraphs boxed in red. The zettel outline below them is already a tree of arrow links, not paragraphs.](prose_note_paragraph_indent__grk_assets/screenshot-conclusion-flush.png)

*Figure 0. The task's screenshot (`~/bob/img/20261211_161348.png`, 2026-12-11).
Left pane: Live Preview of `sase_blog_contents` §6, Vim relative line numbers.
The boxed region is two body paragraphs. The `→` tree under them is the zettel
outline, which must stay flush.*

## Critique of the plan

The plan is the WIP task itself:

```markdown
- [*] #task Start rendering indented paragraphs in prose notes!
  - ![[img/20261211_161348.png|400]]
```

That is the right *goal* and the wrong *level of detail*. Three gaps:

1. **"Rendering" is the important word, and it is easy to miss.** A first
   reading can look like "start indenting paragraphs," which agents will
   implement as leading spaces or a formatter rule. The screenshot, the
   existing `.bob-article` look, and owned-prose all say: paint it.
2. **The screenshot is Live Preview, not Reading view.** Reading view is the
   easy CSS (`p { text-indent }`). Live Preview is `.cm-line` with one source
   line per paragraph. A Reading-only ship would miss the pane Bryan boxed.
3. **The note is mostly not paragraphs.** A CSS rule that targets every
   paragraph will indent the thing the screenshot left *outside* the box.

I would not take a different *goal*. I would take a narrower *implementation*
than "indent paragraphs in prose notes," and I would not wait for snapshots,
extract/inline E2E, or a new note type.

## Changes to the requirements

Each adjustment lists the original ask, the change, and why.

- **A1 — Render-time only**
  - *Original ask:* "Start rendering indented paragraphs"
  - *Adjustment:* CSS `text-indent` under `.bob-article`. The file stays
    blank-line-separated Markdown. `bob prose format` does not grow an indent
    rule.
  - *Why:* Four leading spaces are an indented code block. `&nbsp;` and
    Unicode em-spaces churn diffs and fail the word invariant. The formatter
    already promises it never reflows paragraphs (`docs/prose.md`).

- **A2 — Classify, do not indent every paragraph**
  - *Original ask:* indented paragraphs (unqualified)
  - *Adjustment:* Only a body paragraph gets `.bob-article-indent`. Exclude
    headings, lists, quotes, code, tables, frontmatter, blank lines, footnote
    definitions, lines matching `/^\s*→(\s|$)/`, and a line whose trimmed
    text is exactly `TODO`.
  - *Why:* `sase_blog_contents` on 2026-12-11: 4 body paragraphs, 21 outline
    blocks, 13 TODOs. The screenshot boxes the body pair and leaves the
    outline tree flush.

- **A3 — Indent the first paragraph after a heading**
  - *Original ask:* the boxed region includes the first paragraph under
    `## 6. Conclusion`
  - *Adjustment:* Indent every classified body paragraph, including the lede
    and the first paragraph after a heading.
  - *Why:* Classic book style leaves that first paragraph flush, *when
    paragraphs are packed with no extra gap*. Live Preview keeps the blank
    source line between paragraphs, so the gap stays. Mixing flush-first +
    blank-line gaps + indent-rest is the worst of both systems. With only
    four body paragraphs, the book exception would leave half the writing
    flush, including the first boxed paragraph.

- **A4 — Do not collapse Live Preview blank lines**
  - *Original ask:* implied "make these look like a book"
  - *Adjustment:* Keep empty `.cm-line` height in Live Preview. Optionally
    reduce Reading-view `--p-spacing` between consecutive indented
    paragraphs in a follow-up, not in v1.
  - *Why:* The formatter (F5/F6) writes one blank line between top-level
    blocks. Hiding those lines in Live Preview desyncs Vim relative numbers
    and the caret from the source. Reading view can pack paragraphs because
    Markdown already ate the blank line.

- **A5 — Both Live Preview and Reading; never Source**
  - *Original ask:* the screenshot is Live Preview
  - *Adjustment:* Apply indent in `.markdown-source-view.mod-cm6.is-live-preview`
    and `.markdown-preview-view`. Leave Source mode and non-prose notes
    alone. Print uses the same indent. Embeds of a prose note inside another
    type do not inherit the look (the class is on the prose view).
  - *Why:* Bryan writes in Live Preview. Reading view is what a visitor sees.
    Source mode is the bytes.

- **A6 — No new setting in v1**
  - *Original ask:* *(none)*
  - *Adjustment:* Reuse `.bob-article`. Do not add an indent toggle next to
    `articleTypeface`.
  - *Why:* Two notes. The typeface setting already exists if the whole look
    is too much. A third knob waits until a note wants flush body type.

- **A7 — Keep `^better-prose-notes` separate**
  - *Original ask:* both tasks are Next on the same day
  - *Adjustment:* Snapshots, cabinets of versioned files, and agent-proposed
    edits are out of scope.
  - *Why:* Indent is a look bug on today's spine. Snapshots are a product.

## What exists today

Bob Prose (`plugin id` `bob-articles` 0.6.1) already:

- Toggles `.bob-article` and `.bob-article-serif` on the Markdown view
  container when the note's type is `[[prose]]` or legacy `[[article]]`
  (`plugins/bob-articles/src/030-plugin.js`).
- Sets `--file-line-width: 40rem`, `--line-height-normal: 1.65`, a serif
  stack, heading margins, hanging `.bob-secno` numbers, and
  `p { text-wrap: pretty }` (`plugins/bob-articles/styles.css`).
  **There is no `text-indent`.**
- Decorates section numbers in Live Preview through a CodeMirror
  `ViewPlugin` and in Reading view through a Markdown post-processor
  (`025-article-look.js`, `035-plugin-look.js`). That is the hook the
  indent class should share.

`docs/prose.md` F-rules keep one blank line between top-level blocks and
never reflow paragraphs. Bryan writes **one paragraph per source line**.
That is what makes `text-indent` on a wrapping `.cm-line` indent only the
first visual line.

Vault prose notes (`bob query`, 2026-12-11):

| Note | Role |
| --- | --- |
| `sase_blog_contents` | The spine. Four body paragraphs (lede pair + conclusion pair). |
| `word_of_day` | One-line stub pointing at an album. |
| `_templates/new_prose.md` | Template, not writing. |

`sase_blog_contents` block mix (body after frontmatter, headings excluded):

| Kind | Count | Indent? |
| --- | ---: | --- |
| Body paragraph | 4 | Yes |
| `→ [[…]]` outline | 21 | No |
| Exact `TODO` | 13 | No |
| Footnote definitions | 4 | No |

## Recommended design

![Three decisions route paragraph indent away from Markdown source and the formatter. The surviving path is a Bob Prose look class plus CSS text-indent.](prose_note_paragraph_indent__grk_assets/indent_home.png)

*Figure 1. Where indent should live. Source spaces become code blocks; a
formatter rule fights the word invariant; CSS on every `p` indents the
outline. The surviving path is a positive class under `.bob-article`.
Source: `prose_note_paragraph_indent__grk_assets/indent_home.mmd`, Mermaid
CLI 12.0.0 under the Highlights PDF config (SVG 796.5 × 736 px, fit 82.0%).*

![Only classified body paragraphs get a 1.5em first-line indent. Headings, lists, quotes, code, zettel arrow outlines, and TODO stubs stay flush.](prose_note_paragraph_indent__grk_assets/indent_class.png)

*Figure 2. What gets an indent. A top-level paragraph that does not start
with `→` and is not an exact `TODO` is a body paragraph. Everything else
stays flush. Source:
`prose_note_paragraph_indent__grk_assets/indent_class.mmd`, Mermaid CLI
12.0.0 (SVG 796.5 × 736 px, fit 82.0%).*

### Classifier

A pure function, unit-tested, shared by Reading view and Live Preview:

```
articleParagraphShouldIndent(lineText) → boolean
```

Return false when any of these hold; otherwise true:

- blank or whitespace-only
- ATX/Setext heading, list marker, block quote, fence, table row, thematic
  break, frontmatter delimiter, footnote definition
- `/^\s*→(\s|$)/` (zettel outline, including two-space children)
- trimmed text is exactly `TODO`

Live Preview can also skip lines HyperMD already classed
(`.HyperMD-header`, `.HyperMD-list-line`, `.HyperMD-quote`,
`.HyperMD-codeblock`, `.HyperMD-frontmatter`, `.HyperMD-table-row`) and
empty lines (`:has(> br:only-child)`). The `→` / `TODO` tests still have to
run on remaining `.cm-line`s, because those lines have no HyperMD paragraph
class.

CSS cannot match "starts with `→`". A length heuristic also fails: outline
titles such as "Microsoft CEO thinks model-agnostic architecture is good"
are long. The prefix is the discriminator.

### Painting

- **Reading view.** The existing Markdown post-processor walks `p` nodes,
  reads `textContent`, and toggles `.bob-article-indent`.
- **Live Preview.** The existing `ViewPlugin` adds `Decoration.line({ class:
  "bob-article-indent" })` on lines the classifier accepts. Rebuild on
  document change. Same plugin already rebuilds section-number marks.
- **CSS.**

```css
.bob-article {
  --bob-article-text-indent: 1.5em;
}

.bob-article .markdown-preview-view p.bob-article-indent {
  text-indent: var(--bob-article-text-indent);
}

.bob-article .markdown-source-view.mod-cm6.is-live-preview
  .cm-line.bob-article-indent {
  text-indent: var(--bob-article-text-indent);
}
```

Use `text-indent`, not `padding-inline-start`. Padding indents every wrapped
line. `1.5em` is the Obsidian-snippet consensus and about two characters in
the serif stack; a variable keeps it tunable. Do not use `text-indent:
each-line` (every wrap) or `hanging` (the opposite shape).

### Caret

Community snippets apply `text-indent` to `.cm-line` in Live Preview.
CodeMirror 6 can desync the caret when CSS shifts the first line. Verify by
placing the caret at column 0 of an indented conclusion paragraph. If the
caret sits in the indent gutter, skip indent on `.cm-active` as a fallback
(ugly while typing, honest). Do not ship a `display: table` indent hack.

### Docs

One paragraph on the Bob Prose plugin reference
(`docs/reference/plugins/bob-articles.md`, mounted from
`bob-plugins/docs/bob-articles.md`): prose notes indent the first line of
body paragraphs in Live Preview and Reading view; outline `→` lines and
`TODO` stubs stay flush; Source mode is unchanged. That is a behavior
change on a plugin reference (`docs.md`). No CLI help. No new decision
record; this extends the existing `.bob-article` look from the 202610
article-notes research.

## Alternatives considered

| Approach | Verdict |
| --- | --- |
| Leading spaces / tabs in the file | Four spaces are a code block. Reject. |
| `&nbsp;` or U+2003 in the file | Diff noise, copy-paste junk, word-invariant risk. Reject. |
| `bob prose format` emits indent | Fights F-rules and the word invariant; Live Preview would still show the bytes. Reject. |
| CSS `p { text-indent }` on every paragraph | Indents 21 outline blocks and 13 TODOs. Reject for v1. |
| Forum "indent the next `.cm-line` after a content line" | That snippet indents a line *without* a blank line before it. Bryan's paragraphs *are* blank-line-separated, so it would indent nothing he boxed. Reject. |
| Convert `→` outlines to nested lists, then indent every `p` | Structurally right later. It is a formatter/source change and a product decision about the zettel spine. Follow-up, not this task. |
| Reading view only | Misses the screenshot. Reject. |
| Vault CSS snippet | Bypasses plugin tests and `bob plugins sync`. Reject. |
| New `cssclass:` / frontmatter flag | `.bob-article` already is that flag. Reject. |

## Implementation sketch

All work is in **bob-plugins**, plugin `bob-articles`:

1. `articleParagraphShouldIndent` in `src/025-article-look.js` with table
   tests in `scripts/test-bob-articles.cjs` (lede, conclusion, `→` parent,
   two-space `→` child, `TODO`, heading, list, quote, fence, footnote,
   blank, a paragraph that contains a wikilink).
2. Reading post-processor next to `articleRenderReadingSecnos`.
3. Live Preview `Decoration.line` next to the section-number marks.
4. CSS as above; extend the existing "article styles scope the reading look
   under `.bob-article`" test to require `--bob-article-text-indent` and
   `.bob-article-indent`.
5. Docs sentence on the Bob Prose reference.
6. Visual pass on `sase_blog_contents`: Live Preview and Reading, light and
   dark, narrow pane, print preview, caret at column 0 of an indented
   paragraph. Confirm the `→` tree and every `TODO` stay flush, and that
   `word_of_day`'s one sentence indents.

No `bob-cli` change. No `Cargo.toml`. No settings key. Sync with
`bob plugins sync` after the plugin build.

## Risks

- **Caret offset in Live Preview.** Verify; fallback is `.cm-active` skip.
- **Hard-wrapped paragraphs.** A body paragraph split across source lines
  would indent each line. The formatter does not wrap, and Bryan does not
  wrap. Document the assumption.
- **A future paragraph that should start with `→`.** Escape hatch: do not
  put `→` in column 0, or wait until outlines become lists.
- **Contextual typography wrappers.** Reading view may wrap blocks in
  `div.el-p`. Classifying the inner `p` still works; sibling selectors
  (`h2 + p`) do not, which is why v1 does not use the first-after-heading
  exception.
- **Plugin disabled.** Native Properties return and indent disappears with
  the rest of the look. Acceptable: the look is already gated on Bob Prose.

## Follow-ups (not this task)

- Promote `→ [[…]]` outlines to nested lists so they stop being paragraphs
  at all.
- Reduce Reading-view `--p-spacing` between consecutive indented
  paragraphs once Live Preview indent is trusted.
- Revisit first-after-heading flush if Reading view is packed and Bryan
  wants a title-page lede.
- An indent toggle only if a third prose note wants flush body type.

## Sources

- Task: `~/bob/bob.md` `^render-indent-para-prose`; screenshot
  `~/bob/img/20261211_161348.png`.
- Spine: `~/bob/sase_blog_contents.md` (type `[[prose]]`).
- Glossary: `glossary:prose-note`, `glossary:prose-card`.
- Decisions: `decisions:prose-notes-are-owned-prose`,
  `decisions:cabinets-absorb-catalogs-at-render-time`.
- Contract: `docs/prose.md` (F-rules, word invariant).
- Plugin: `bob-plugins` `plugins/bob-articles/styles.css`,
  `src/025-article-look.js`, `src/030-plugin.js`, `src/035-plugin-look.js`,
  `scripts/test-bob-articles.cjs`.
- Prior look research:
  `research:202610/article_notes_formatting_and_section_numbering/article_notes_formatting_and_section_numbering.md`
  (beauty: measure, serif, hanging numbers; no indent).
- Obsidian CSS practice: forum threads on first-line indent in Live Preview
  via `.cm-line` `text-indent`, and why Reading view uses `p` instead
  ([indent first line](https://forum.obsidian.md/t/indent-first-line-of-paragraph/68934),
  [paragraph indentation that works in Source and Live Preview](https://forum.obsidian.md/t/paragraph-indentation-that-works-in-source-and-live-preview-modes-not-reading-view/89357)).
  The second thread's "indent the next line" rule does not apply to
  blank-line-separated paragraphs.
