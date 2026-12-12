# Indented paragraphs in prose notes (`^render-indent-para-prose`)

*Researcher: cld · 2026-12-11 · Task: `bob.md` → "Start rendering indented paragraphs in
prose notes!" (`^render-indent-para-prose`, screenshot `img/20261211_161348.png`)*

## TL;DR

- **Build it, but treat it as a rendering change that follows Markdown, not a change
  to what counts as a paragraph.** A prose paragraph stays a blank-line-separated
  Markdown paragraph. Bob Prose (`bob-articles`) paints a book-style first-line indent
  on every paragraph that directly follows another paragraph. The first paragraph after
  a heading, list, quote, code block, or table stays flush, as books set it.
- **The screenshot is mainly a Markdown-semantics problem.** At 16:13 the two boxed
  "paragraphs" were adjacent source lines with no blank line between them. Markdown
  reads that as **one** paragraph. sase.sh's `tools/blog_import` keeps the single
  newline, and MkDocs (Python-Markdown, no `nl2br`) joins the two lines with a space.
  Indenting every source line would make Obsidian show paragraph breaks that the
  published post silently drops. Instead, show such a line as *joined* with a quiet
  marker, and let the blank line make the paragraph.
- **Implement it in the Bob Prose plugin only.** It needs one small classifier written
  as a pure function, Live Preview line decorations, a Reading-view post-processor, and
  one setting. It does not change bob-cli, the vault, the release train, or any JSON
  contract.
- **Protect the `→ [[…]]` zettel trail lines.** They make up 71 of the 88 classified
  paragraph lines in `sase_blog_contents.md`, and `blog_import` strips them. A CSS-only
  snippet or the third-party plugin would mangle them.
- **Keep Live Preview's blank lines at full height.** Collapsing them, as the
  Pretty-Paragraphs plugin does, conflicts with the relative line-number gutter and
  vim `j`/`k`. Reading view and export get true book style: indent, no gap.

## 1. What the task asks, and what actually happened

The task line is `- [*] #task Start rendering indented paragraphs in prose notes!
[created::2026-12-11] ^render-indent-para-prose`. Its only child is the screenshot. The
screenshot shows `sase_blog_contents` in Live Preview (vim mode, relative line numbers).
A red box surrounds the first two lines of **§6 Conclusion**, and the second line starts
flush left directly under the first. Nothing shows that a new paragraph begins there.

The vault's git history shows what the source looked like at that moment. Commit
`3f9519079` at 16:13:42 is 6 seconds before the 16:13:48 screenshot.

```text
156 ## 6. Conclusion
157
158 It is not enough to say … Let me clarify.
159 I'm not saying that we don't need to talk to users anymore …
```

About two minutes later, `2ade040b7` (16:15:45) inserted a blank line between them.
Today, line 157 is one merged paragraph and a second paragraph follows a blank line.
So Bryan pressed Return once, meaning "new paragraph", and saw no visual sign of a new
paragraph. The workaround was the Markdown-correct blank line.

**My reading of the intent:** prose notes should look like typeset prose, with paragraph
starts visible at a glance (a first-line indent). A line that *looks* like a new
paragraph but isn't one should stop being invisible.

## 2. Current state (evidence)

| Surface | What exists today | Where |
| --- | --- | --- |
| Prose look | Runtime `.bob-article` class on prose-note views. It sets a 40rem measure, line-height 1.65, a serif face (setting `articleTypeface`), `text-wrap: pretty` on Reading-view `p`, heading rhythm, and hanging section numbers. It has **no paragraph rules**. | `bob-plugins/plugins/bob-articles/styles.css`, `src/030-plugin.js` (`articleRefreshViewClasses`), `src/040-modal-settings.js` |
| Editor painting | One CM6 `ViewPlugin` (section-number mark decorations built from bob's outline snapshot) and one Markdown post-processor (`articleRenderReadingSecnos`, which uses `ctx.getSectionInfo`) | `src/035-plugin-look.js`, `src/025-article-look.js` |
| Prior art in the repo | `Decoration.line` in ledger-tools (task anatomy, gcal events, reqs), and `syntaxTree` in bob-chips | `bob-ledger-tools/src/264-plugin-task-anatomy-marks.js`, `bob-chips/src/052-live-incremental.js` |
| bob-cli prose model | Formatter F1–F11 never reflows, never adds structure, and never changes a word. `scan.rs` already classifies `Region::Paragraph`. No paragraph roles leave bob. | `docs/prose.md`, `src/native/prose/scan.rs` |
| Obsidian | `strictLineBreaks` is unset (default off), so a single newline renders as `<br>` in Reading view. The Mac app runs Electron 43.7.7 / Chromium 150. | `~/bob/.obsidian/app.json`; the app's Electron framework |
| Publish path | `just blog-publish` → `tools/blog_import` → MkDocs Material. `ZETTEL_RE = ^\s*→\s*\[\[[^\]\n]+\]\]\s*$` lines are stripped. Body lines are joined with `"\n"`, and there is no `nl2br` in `mkdocs.yml`. | sase repo `tools/blog_import`, `mkdocs.yml` |

Governing decision: `decisions:prose-notes-are-owned-prose`. Formatting stays confined to
the prose note type, and bob never changes a word. Paint-only indentation is consistent
with it. `decisions:task-block-anatomy` sets a precedent: bob-cli owns line roles, and
plugin "twins" copy them through shared `vectors.json`. That precedent is discussed in §6.

The vault has exactly two prose notes. `word_of_day.md` is a one-line redirect, and
`sase_blog_contents.md` is the real one. That makes `sase_blog_contents.md` the
acceptance fixture.

## 3. Critique: is this a good idea?

**Yes, it is worth doing, cheap, and reversible.** The Bob Prose look already commits to a
book-like reading face: a serif face, a 40rem measure, `text-wrap: pretty`, and hanging
numbers. First-line indents are the natural next step, and they make paragraph starts
scannable in long sections. The change is pure paint: no bytes change, and plugins-off
is plain Markdown.

**But the literal request has three traps.**

1. **Indenting each source line would make Obsidian misrepresent the published post.**
   If "a new line = an indented paragraph", the screenshot would look right in Obsidian,
   and sase.sh would publish the two paragraphs as one. `blog_import`'s word-token
   invariant cannot catch this, because the words are identical. This is the strongest
   argument for keeping Markdown paragraph semantics.
2. **The trail lines.** In `sase_blog_contents.md`, 17 of the 17 multi-line paragraph
   blocks are `→ [[…]]` zettel trails (71 lines). In Markdown they are paragraphs. A
   generic "indent paragraphs" rule, whether a CSS snippet, Pretty Paragraphs, or
   `p + p`, would indent the first arrow of every trail and break the tree shape. A rule
   that indents every source line would shift every arrow.
3. **"Indent *and* space" is the classic typographic mistake.** Butterick's rule is to
   use first-line indents *or* space between paragraphs, not both ("belts and
   suspenders"). It also follows the standard book convention: the first paragraph
   after a heading is set flush. Live Preview always shows the source's blank line,
   so Live Preview will be "both" whatever we do. Removing the blank line there costs
   too much (§5, R6). Reading view and export can be done properly.

**Calibrate expectations.** The draft is mostly scaffolding today: TODOs and trails.
Under the recommended rules, only **2** paragraphs in the note would indent today (lines
12 and 159). The visual payoff grows as the draft fills in. In the screenshot state, the
rules would have shown line 158 flush and marked line 159 as **joined**, which is exactly
the signal that was missing.

## 4. Options considered

| Option | How | Verdict |
| --- | --- | --- |
| **A. CSS snippet** | `.cm-line` sibling selectors with `:has(> br:only-child)`, and `.el-p + .el-p > p` in Reading view | ✗ It cannot see trail lines (the decision depends on the content), it relies on Obsidian-internal classes and sibling adjacency that widgets and viewport gaps break, and `p + p` fails because of Obsidian's per-block `div` wrappers. |
| **B. Third-party "Pretty Paragraphs"** | Body-class CSS. Indents every line that follows a blank line, collapses blank lines with `line-height: 0`, and indents every Reading-view `p` | ✗ It is not scoped to prose notes, indents after headings and trails, and collapses lines under the gutter. Bob also owns its plugins in bob-plugins. |
| **C. Bob Prose: pure classifier + line decorations + post-processor** | One JS function maps source text to per-line roles. A CM6 `ViewPlugin` paints `Decoration.line` classes, and a post-processor tags `<p>` via `getSectionInfo` | ✅ **Recommended.** Instant (no bob spawn), handles trails, mobile-safe, unit-testable, and follows existing patterns in the repo. |
| **D. bob-owned paragraph map** | Add `paragraphs[]` to the `bob prose format --json` outline and paint from the snapshot, as section numbers do | ✗ for painting. The indent would pop in 400 ms+ after typing stops, and only after a spawn. It disappears when the plan is refused (for example `holds-tasks`). It would also teach bob-cli the sase-specific trail convention. It makes sense later, and only if bob gains a consumer (§9). |
| **E. "Return = paragraph" dialect** | Treat every source line in a prose note as a paragraph (`text-indent: … each-line` works in Chromium 146+), and teach `blog_import` to split on single newlines | ✗ as the model. Every other Markdown consumer (GitHub, pandoc/PDF, MkDocs, agents) still sees one paragraph, so it forks the prose dialect across repos. The ergonomic part (Return starts a paragraph) is available without the fork; see §9. |

## 5. Requirement adjustments (explicit)

> **R1 — ADJUSTED: "paragraph" means a Markdown paragraph, not a source line.**
> Adjacent non-blank lines form one paragraph. Only the first line of a paragraph can
> be indented. *Why:* this keeps Obsidian, sase.sh, and every other Markdown consumer in
> agreement (§3.1).

> **R2 — ADDED: book convention.** Indent a paragraph only when the previous flow block
> is also a prose paragraph. The note's first paragraph, and the first paragraph after a
> heading, list, quote/callout (including a `[!summary]`), code, math, table, HTML
> block, thematic break, or figure, stays flush.

> **R3 — ADDED: trail lines are transparent and never indented.** A line matching
> `blog_import`'s `ZETTEL_RE` (`^\s*→\s*\[\[[^\]\n]+\]\]\s*$`) is a trail line. It is
> never decorated. A block made only of trail lines is skipped when deciding whether
> the next paragraph follows a paragraph, which mirrors the published post, where
> trails vanish. Footnote definitions and `%%`/HTML comments are transparent too.
> Embed-only paragraphs (`![[img]]`) are figures: never indented, and they break the
> flow.

> **R4 — ADDED: make the screenshot's state visible.** In Live Preview, a continuation
> line of a prose paragraph (a soft break) gets a quiet "joined" marker, for example a
> faint dotted rule in the left margin. It means "this joins the line above". Add a
> blank line to start a paragraph. It is informational, not an error, because a
> deliberately hard-wrapped line, like the TODO at old line 137, is legitimately
> joined.

> **R5 — ADDED: scope.** Only prose notes (the existing `.bob-article` gate), and only
> the top-level body (not paragraphs inside list items or quotes). Live Preview and
> Reading view/export only; Source mode stays raw. Not prose *sections* inside
> area/project notes, consistent with `decisions:prose-notes-are-owned-prose`.

> **R6 — ADJUSTED: Live Preview keeps full-height blank lines.** Indent only. Collapsing
> the blank line would leave its line-number gutter cell nearly zero-height. I expect
> that to overlap the relative numbers Bryan uses for `5j`-style motions, and the vim
> caret would nearly vanish on that line. I inferred this from how CM6 sizes gutter
> cells and did not test it. **Reading view and PDF export get true book style:** indent
> plus zero margin between source-adjacent paragraphs.

> **R7 — ADDED: a setting, not frontmatter.** Add `paragraphStyle: "indented" |
> "spaced"`, default `indented`, in Bob Prose settings. A per-note frontmatter key would
> make `bob prose inline` refuse (`unknown-frontmatter`, rule I4), and it would need
> bob-cli option validation.

> **R8 — ADDED: paint is passive.** Classification runs locally and synchronously. It
> never spawns bob, never writes, and costs nothing on non-prose notes.

## 6. Recommended design

### 6.1 Paragraph roles (pure function)

`articleParagraphRoles(text) → Map<lineIndex, role>`, where role is one of `indent`,
`flush`, `joined`, `trail`, or `figure`. Other lines get no role.

1. Skip the frontmatter. Track fenced code (matching fence char and length), `$$` math,
   `%%` comments, `<!-- -->` comments, and HTML blocks.
2. Group the remaining lines into blocks, using the subset of bob's `scan.rs` rules the
   decision needs:
   - a blank line;
   - an ATX heading, or a setext heading (a paragraph followed by `===`/`---`; this
     matters before save, until F10 converts it);
   - list items and their lazy or indented continuation;
   - quotes and their lazy continuation;
   - tables, thematic breaks, footnote definitions, and indented code after a blank
     line;
   - everything else is a paragraph.
3. Walk the blocks with `prev = null`:
   - **Transparent** (`prev` unchanged): blank lines, footnote definitions, comments,
     and trail-only paragraphs.
   - **Paragraph:** trail lines get the `trail` role. Prose lines are the non-trail
     lines. An embed-only paragraph gets `figure`, and `prev` becomes figure. Otherwise
     the first prose line gets `indent` if `prev == paragraph`, else `flush`. Later
     prose lines get `joined`, and `prev` becomes paragraph.
   - **Anything else:** `prev` becomes that block's kind.

Put it in a new fragment `src/026-paragraph-roles.js` (pure, testable, comfortably under
the 1000-line fragment cap). Freeze the cases in
`scripts/fixtures/prose_paragraphs/vectors.json`, using the house vectors shape, so the
fixture can be promoted to a bob-cli canonical copy later (§9).

**On the task-anatomy precedent.** `decisions:task-block-anatomy` says "clients draw
from bob's classification", but it exists because split-brain *writers* corrupted
blocks. Nothing writes from paragraph roles, so drift costs a wrong indent and never
corrupts bytes. A local twin is justified for v1. If bob ever *uses* paragraph roles,
for example in a joined-lines finding, promote the vectors to
`bob-cli/tests/fixtures/prose_paragraphs/` as canonical, and add the copy-parity test
that `test-dependent-moves-vectors.cjs` already models.

### 6.2 Live Preview

- A new fragment `src/036-plugin-paragraphs.js` registers a `ViewPlugin`. On
  construction, `docChanged`, or a change of the prose gate or setting, it reclassifies
  the document and builds `Decoration.line({class: "bob-prose-indent"})` and
  `Decoration.line({class: "bob-prose-joined"})` decorations. For non-prose views it
  returns `Decoration.none` immediately.
- A whole-document scan is linear in line count and trivial at prose-note sizes
  (`sase_blog_contents.md` is 170 lines). Add a perf-suite case, for example a
  5,000-line prose document with a small per-update budget, plus an assertion that a
  non-prose editor update does zero classification work.
- CSS (sketch):

```css
.bob-article { --bob-prose-indent: 1.5em; }

.bob-article.bob-article-indented .markdown-source-view.is-live-preview
  .cm-line.bob-prose-indent { text-indent: var(--bob-prose-indent); }

.bob-article.bob-article-indented .markdown-source-view.is-live-preview
  .cm-line.bob-prose-joined { position: relative; }
.bob-article.bob-article-indented .markdown-source-view.is-live-preview
  .cm-line.bob-prose-joined::before {
  content: ""; position: absolute; left: -0.8em; top: 0.3em; bottom: 0.3em;
  border-left: 2px dotted var(--text-faint);
}
```

- Use `1.5em` as the default indent. That is within Butterick's "one to four times the
  point size" and near one line of the 1.65 leading. It is a CSS variable so a snippet
  can tune it.
- Positive `text-indent` on `.cm-line` is safe for CM6. Caret and motion positions are
  measured from the DOM, so vim `0`/`^` land on the indented first character.

### 6.3 Reading view, hover, and PDF export

- Register a post-processor. For each top-level paragraph block, call
  `ctx.getSectionInfo(el)`. This returns the full source text and the block's line
  range. Classify the text once per render pass (memoize on the text string), and tag
  the `<p>`:
  - `bob-prose-indent` on paragraphs whose role is `indent`;
  - `bob-prose-flows` on a paragraph whose *source-adjacent* successor is indented,
    with only blank lines between them.
- Use CSS that is not scoped to the view container, so Obsidian's PDF export (which
  renders outside `.bob-article`) keeps the look. The post-processor adds the classes
  only when the setting is `indented`:

```css
.markdown-rendered p.bob-prose-indent { text-indent: var(--bob-prose-indent, 1.5em); margin-block-start: 0; }
.markdown-rendered p.bob-prose-flows  { margin-block-end: 0; }
```

- If there is no section info (embeds, some hovers), do nothing, which leaves the text
  flush. That degrades safely, as with "anything uncertain shows the stored layout."
- Reading view does not re-render untouched sections. The existing
  `articleRefreshReadingViews` → `preview.rerender(true)` on each outline refresh already
  covers the "a heading above changed" case. Also rerender when the setting changes.

### 6.4 Setting and wiring

- `articleDefaultSettings()` gets `paragraphStyle: "indented"`, and a dropdown
  "Paragraphs: Indented (book) / Spaced (web)" goes next to "Prose typeface".
- `articleRefreshViewClasses()` toggles `bob-article-indented`. `onunload` removes it
  along with `bob-article` and `bob-article-serif`. A setting change refreshes the
  classes, dispatches an empty transaction to the CM views (as
  `articleRefreshSecnoViews` does), and rerenders Reading views.
- Update `docs/bob-articles.md`: add the setting row and a short "Paragraph look"
  section. Keep the generated inventory current (`npm run docs:check`).
- `npm run build`, then `npm test`, then `bob plugins sync`. bob-cli is not touched, so
  the release train does not apply.

### 6.5 Tests

- Vectors covering: note-first paragraph; paragraph→paragraph; heading→paragraph;
  `[!summary]`→paragraph; trail-only block between paragraphs (transparent); a trail
  line lazily inside a paragraph; footnote definitions between paragraphs; a fence
  containing blank lines and fake paragraphs; `$$` math; `%%` comments; setext before
  F10; list-lazy and quote-lazy continuation; a table; an embed-only figure; joined
  lines; CRLF and BOM.
- Run the real-note snapshots as fixtures: the current `sase_blog_contents.md` must give
  indent at lines 12 and 159 and leave all 71 trail lines untouched; the 16:13 version
  must give line 158 `flush` and line 159 `joined`.
- A CSS presence test in `scripts/test-bob-articles.cjs`, which already reads
  `styles.css`.
- Manual check: open the note in Live Preview and Reading view; type two adjacent lines
  (joined marker); insert a blank line (instant indent); check that relative numbers and
  vim motions are unchanged; check that non-prose notes are untouched; toggle the
  setting.

## 7. Prototype results on the real note

I prototyped the §6.1 rules in Python and ran them on the vault note:

| Version | `indent` | `flush` | `joined` | `trail` (untouched) |
| --- | --- | --- | --- | --- |
| Current (`sase_blog_contents.md`) | 2 (L12, L159) | 15 (L10, 13 TODOs, L157) | 0 | 71 |
| At screenshot (`3f9519079`, 16:13:42) | 1 (L12) | 15 | 2 (L137 hard-wrapped TODO, **L159 the boxed line**) | 71 |

The boxed line is caught exactly. The one other `joined` hit is a hard-wrapped TODO,
which is why R4's marker has to stay quiet and informational.

## 8. Risks and open questions for Bryan

1. **Reading-view density.** True book style (no gap) in Reading view and export, but
   blank lines in Live Preview. Is that divergence acceptable? I recommend yes: Live
   Preview is the working surface and Reading view is the proof.
2. **The joined marker.** Should it ship in v1? I recommend yes, because it answers the
   screenshot directly.
3. **Indent size.** Is 1.5em right? Tune after a week of use.
4. **sase.sh.** The published post stays block-paragraph (web convention). I would not
   indent there: narrow mobile columns plus no gaps hurt scanning.
5. **Coupling.** The trail pattern copies `blog_import`'s regex. Document it as a shared
   convention, so a change to one side is a known update to the other.

## 9. Follow-ups (out of scope for this task)

- **sase repo, `tools/blog_import`:** warn when a published paragraph has a non-trail
  soft break. That is where the meaning is actually lost (Obsidian shows `<br>`,
  sase.sh shows a space). It belongs to a different project, so file it there.
- **"Return starts a paragraph" ergonomics:** add an optional prose-note keymap in which
  Enter at the end of a paragraph line inserts a blank line. The community pairs Pretty
  Paragraphs with a "Paragraph Break" plugin for this. It needs care with vim `o`, so
  live with the indent first.
- **Promote to bob-cli:** only if bob gains a consumer, such as a `joined-lines` prose
  finding shown on the Prose Card lint chip, or note-snapshot PDF parity. The snapshot
  template currently uses `\parindent 0pt` and `\parskip 5pt`.
- **Decision record:** once this ships, record it, for example as
  `prose-paragraphs-are-markdown-paragraphs`: "a prose paragraph is a blank-line Markdown
  paragraph; Bob Prose paints book indents at render time; a soft break is shown as
  joined, never as a new paragraph." The rejected alternatives are D/E/A/B above. Write
  it through `/sase_memory_write`.

## 10. Recommended solution

Ship a **plugin-only "book paragraphs" look in Bob Prose (`bob-articles`)**:

1. A pure `articleParagraphRoles` classifier with `vectors.json` tests. It uses Markdown
   paragraph semantics, the book convention (flush after headings and other non-prose
   blocks), transparent trail lines, footnotes, and comments, and embed figures.
2. A CM6 `ViewPlugin` that adds `bob-prose-indent` and `bob-prose-joined` line
   decorations in Live Preview. Indent only; blank lines keep full height.
3. A post-processor that tags `<p>` for Reading view, hover, and export: indent plus no
   gap between source-adjacent paragraphs.
4. A `paragraphStyle` setting (default Indented), docs, a perf guard, then
   `bob plugins sync`.

That delivers the requested indented paragraphs. It also turns the screenshot's
invisible soft break into a visible "joined" line, so Obsidian never shows a paragraph
break that sase.sh would publish as a space. It touches no bytes, no bob-cli code, and
no contracts.

## Sources

- Vault: `~/bob/bob.md` task line; `img/20261211_161348.png`; `sase_blog_contents.md` at
  vault commits `3f9519079` (16:13:42), `2ade040b7` (16:15:45), and HEAD;
  `.obsidian/app.json`.
- bob-plugins: `plugins/bob-articles/{styles.css, src/025-article-look.js,
  src/030-plugin.js, src/035-plugin-look.js, src/040-modal-settings.js}`,
  `docs/bob-articles.md`, `scripts/test-dependent-moves-vectors.cjs`.
- bob-cli: `docs/prose.md` (F1–F11, I4 `unknown-frontmatter`),
  `src/native/prose/scan.rs` (`Region::Paragraph`),
  `src/native/highlights_ref/note_snapshot/note.tex`.
- sase repo: `tools/blog_import` (`ZETTEL_RE`, body join), `mkdocs.yml` (no `nl2br`),
  `Justfile` (`blog-publish`), `docs/contribute/writing-docs.md`.
- Memory: `decisions:prose-notes-are-owned-prose`, `decisions:task-block-anatomy`,
  `glossary:prose-note`, `glossary:prose-card`.
- Typography: [Butterick, first-line indents](https://practicaltypography.com/first-line-indents.html);
  [space between paragraphs](https://practicaltypography.com/space-between-paragraphs.html);
  [summary of key rules](https://practicaltypography.com/summary-of-key-rules.html).
- CSS support: [Chrome 146 beta (text-indent `each-line`/`hanging`)](https://developer.chrome.com/blog/chrome-146-beta);
  [caniuse text-indent each-line](https://caniuse.com/wf-text-indent-each-line);
  [Blink intent to ship](https://groups.google.com/a/chromium.org/g/blink-dev/c/E8lsWfkyWVk).
- Obsidian prior art: [Pretty Paragraphs](https://community.obsidian.md/plugins/pretty-paragraphs)
  ([source](https://github.com/meljadyn/obsidian-pretty-paragraphs));
  [forum: indentation in Source/Live Preview](https://forum.obsidian.md/t/paragraph-indentation-that-works-in-source-and-live-preview-modes-not-reading-view/89357);
  [forum: indent first line in Preview](https://forum.obsidian.md/t/indent-the-first-line-in-each-paragraph-in-preview-mode/2234).
