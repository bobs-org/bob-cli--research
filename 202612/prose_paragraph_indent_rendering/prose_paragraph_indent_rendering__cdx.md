# Prose paragraph indentation: semantics, implementation, and recommendation

Researcher: **cdx**. Task: `bob.md#^render-indent-para-prose`. Research date: 2026-12-11.

This investigation is independent. No other report, transcript, or findings from this research swarm were consulted. Research only: no production code, settings, or vault content was changed.

## Decision in brief

**Yes, add first-line indentation to prose-note body paragraphs in Bob Prose, in both Live Preview and Reading view. Keep Markdown paragraph semantics and make this a display-only feature.** Start with a modest `1.5em` indent on consecutive body paragraphs, leaving opening paragraphs flush left. Do not insert tabs/spaces into notes, indent every editor line, or hide blank editor lines.

There is an important qualification: **the screenshot's two apparent paragraphs were actually two adjacent source lines inside one Markdown paragraph.** A standards-compatible paragraph renderer cannot infer that those lines should be separate paragraphs. The implementation should require a blank line between intended paragraphs. This is an explicit adjustment to the loosely specified task, and the most consequential finding of this research.

## What the task and screenshot establish

The task contains one requirement—“Start rendering indented paragraphs in prose notes!”—and the attachment `img/20261211_161348.png`. There is no detailed implementation plan attached to critique.

I inspected that image. Its red rectangle surrounds body text beneath “6. Conclusion” in the left pane of `sase_blog_contents`. Visible relative line numbers show an editor surface, so **Reading-view-only CSS would not satisfy the demonstrated use case**. The right pane is a record note; its card and note bullets must remain unaffected.

I also checked the vault history, rather than inferring paragraph boundaries solely from the image. At vault commit `3f9519079dc9bcf4e7f4f7fb91b9ca246aec2acc`, the latest version of `sase_blog_contents.md` before 16:14 local time that day:

- Line 158 ends with “Let me clarify.”
- Line 159 begins “I'm not saying …”, with **no intervening blank line**.
- Line 160 is blank.

This matches the screenshot's content. The latest checked-out note has since changed: the conclusion's first two passages have been joined and a separate blank-line-delimited paragraph added. Therefore, do not automatically rewrite the current note to match the old screenshot.

CommonMark distinguishes paragraphs from line breaks; a sequence of ordinary nonblank lines is one paragraph. Obsidian's default rendering can show a single source newline as a `<br>` within that paragraph, without creating a second `<p>`. The isolated experiment below reproduced this. [CommonMark paragraph rules](https://spec.commonmark.org/0.31.2/#paragraphs)

The intended distinction should be explicit:

```markdown
First paragraph, possibly spread
across several source lines.

Second paragraph, whose first displayed line may be indented.
```

A soft wrap caused by pane width, a single source newline, and an explicit hard line break must not each become a new paragraph.

## Existing ownership and implementation

The governing decision is **`decisions:prose-notes-are-owned-prose`**. Prose notes are author-owned writing; `[[article]]` remains a permanent alias for `[[prose]]`. Prose sections inside area/project notes do not change those notes' primary role and do not enable note-wide prose formatting.

Relevant current implementation:

| Location | Finding and implication |
| --- | --- |
| `bob-cli:docs/prose.md` | Formatting preserves authored words and does not reflow paragraphs. Runtime `.bob-article` is not written to frontmatter. Keep this feature out of the formatter. |
| `bob-plugins:plugins/bob-articles/styles.css:3` | Already owns prose width (`40rem`), line height (`1.65`), serif body typography, heading layout, and `text-wrap: pretty`. This is the natural styling home. |
| `bob-plugins:plugins/bob-articles/src/020-article-core.js:76` | Existing prose/article type recognition. Preserve compatibility vocabulary. |
| `bob-plugins:plugins/bob-articles/src/030-plugin.js:183` | Applies `.bob-article` per Markdown leaf and refreshes it as metadata/views change. Reuse this ownership instead of adding `cssclasses` to notes. |
| `bob-plugins:plugins/bob-articles/src/035-plugin-look.js:1` | Already registers an editor extension and a Markdown postprocessor. Paragraph painting can use these lifecycle seams. |
| `bob-cli:src/native/prose/scan.rs:10` | Rust classifies paragraphs, lists, quotes, code, and other regions. Useful reference/fixtures, but not a ready-made synchronous editor API. |
| `bob-plugins:scripts/test-bob-articles.cjs` | Existing plugin tests cover scope and heading decorations. Existing CSS assertions alone do not prove paragraph rendering or editing behavior. |

Bob Prose has no paragraph-indent option today. Its current outline-driven section-number decoration is not a paragraph model. Do not make indentation depend on a successful CLI outline request or on the stale-number-hints setting.

## Direct experiment in Obsidian 1.15.1

I launched an isolated Obsidian profile and synthetic vault through the repository's existing CDP harness utilities. Only the scratch copy of Bob Prose was instrumented; format-on-save, format-on-leave, and stale hints were disabled. The real vault was not opened by this experiment.

The fixture contained a two-source-line opening paragraph, another paragraph, a heading, a summary callout, two further paragraphs, a loose list with a continuation paragraph, fenced code, and a final body paragraph.

### Reading-view structure

Actual body paragraphs were wrapped separately:

```html
<div class="el-p"><p>Opening paragraph.<br>Continued source line.</p></div>
<div class="el-p"><p>Second paragraph.</p></div>
```

Consequences:

1. Plain `p + p` does **not** select the consecutive top-level body paragraphs in this DOM.
2. A loose list does contain sibling `<p>` elements. A broad `p + p` rule can therefore miss the body and indent a list continuation instead.
3. Headings, the summary callout, the list, and code have different top-level wrappers and naturally interrupt a body-paragraph run.

For this fixture, the following narrow prototype selected the intended two continuation paragraphs:

```css
.bob-article .markdown-preview-view > .markdown-preview-sizer
  > .el-p + .el-p > p {
  text-indent: 1.5em;
}
```

| Fixture paragraph | Computed indent after prototype |
| --- | --- |
| Opening paragraph, including its second source line | `0px` |
| Second paragraph | `24px` |
| First body paragraph after heading + summary | `0px` |
| Second body paragraph after summary | `24px` |
| List lead and list continuation paragraph | `0px` |
| First body paragraph after code | `0px` |

The note bytes were unchanged after the experiment. This validates the basic mechanism, **not a finished selector**: image-only paragraphs, embedded notes, renderer virtualization, supported older Obsidian versions, and export were not covered by this prototype.

### Live Preview structure

Live Preview represented ordinary text lines as `.cm-line`, including both the first and second source line of the same paragraph. Its syntax tree contained HyperMD formatting nodes for headings, frontmatter, quotes, lists, and code, but **no ordinary `Paragraph` nodes for this fixture**.

That invalidates two tempting implementation shortcuts:

- `.cm-line { text-indent: ... }` indents physical source lines and unrelated structures.
- “Find every Lezer `Paragraph` node” assumes a tree shape this Obsidian instance does not provide.

The list lines already carried inline negative `text-indent` and positive `padding-inline-start` values. A global override would also compete with Obsidian's existing list layout.

A targeted CodeMirror line decoration is still the right painting mechanism. It must receive **actual paragraph-start positions** from a tested classifier working on the current buffer. Obsidian documents line decorations and viewport-oriented view plugins for this kind of editor styling. [Obsidian decorations documentation](https://docs.obsidian.md/Plugins/Editor/Decorations)

## Critique and explicit requirement adjustments

The idea fits the existing serif reading style and can improve paragraph boundaries in sustained prose. It is a preference, not an established universal readability improvement. Technical writing with many headings, lists, and short paragraphs often already has enough separation.

Traditional book typography usually uses indentation instead of substantial inter-paragraph space, and often leaves the opening paragraph unindented. The W3C example uses `1.5em` on paragraphs following paragraphs; Butterick recommends sizing relative to the font and warns against redundant large gaps plus indents. These are design guidance, not a mandate to hide source blank lines. [W3C paragraph indentation](https://www.w3.org/Style/Examples/007/indent), [Butterick on first-line indents](https://practicaltypography.com/first-line-indents.html)

I would adopt the following contract. Everything beyond the task's one sentence is a proposed clarification or adjustment:

| Requirement | Recommended interpretation / adjustment |
| --- | --- |
| “Indented paragraphs” | **First-line** indentation, not shifting the entire paragraph. Use `1.5em` initially; expose a CSS custom property for tuning. |
| Paragraph boundaries | **Adjustment:** require normal blank-line-delimited Markdown paragraphs. Do not reinterpret every newline. This matters for the actual screenshot. |
| Opening paragraphs | **Adjustment:** keep the first body paragraph after the title, heading/summary, or another distinct block flush left. Indent subsequent paragraphs in the same run. |
| Surfaces | Include desktop Live Preview and Reading view. Keep Source mode as a literal editing view. Reading-only is a prototype, not task completion. |
| Scope | Prose notes and legacy article notes only. No inherited styling of the record pane, project/area prose sections, cards, or embedded non-prose notes. |
| Eligible content | Ordinary top-level body paragraphs. Exclude headings, lists and continuations, quotes/callouts, code, math blocks, tables, footnotes, generated UI, and image/embed-only blocks. Inline emphasis, links, and inline code inside ordinary prose should not disqualify it. |
| Spacing | **Scope adjustment:** preserve existing paragraph spacing for the initial feature. Do not hide, shrink to zero, or replace source blank lines. A compact book-style spacing pass can be a separate deliberate change. |
| Authored bytes | No tabs, spaces, HTML wrappers, new frontmatter, content migration, formatter changes, or automatic splitting of the old screenshot's text. |
| Interaction | Keep indentation stable when the cursor enters a paragraph; no focus-triggered jump. Typing, selection, undo, Vim movement, and IME must remain usable. |
| Settings | No new settings panel or per-note schema required. A variable such as `--bob-prose-paragraph-indent: 1.5em` provides a simple zero-indent override. |

Preserving the current gaps is an intentional engineering compromise: it is less compact than book typography, but it isolates the requested feature from CodeMirror blank-line geometry and editing behavior. If dense book layout is the real objective, make that a separately specified requirement rather than smuggling it into indentation.

## Implementation approach

### Reading view: scoped CSS with narrowly assigned eligibility

Use `.bob-article` and a shared indent variable. Target the host note's direct paragraph wrappers rather than all descendant `<p>` nodes. The prototype above establishes the wrapper-aware adjacency mechanism.

Before making it production code, distinguish text paragraphs from image/embed-only wrappers and ensure a foreign note embedded in a prose note does not inherit the host's eligibility. If CSS selectors cannot express this clearly, use a small, idempotent Markdown postprocessor to mark eligible **top-level** paragraphs, then let CSS perform indentation. Do not replace text, insert whitespace, or reconstruct paragraph DOM.

Scope processing to the rendered source note; do not infer a nested embed's type from its outer leaf. Do not keep a global “previous paragraph” variable across postprocessor callbacks: rendering can be chunked and callbacks need not establish whole-document sequence. Wrapper adjacency is simpler where the observed DOM supports it; otherwise use source positions with an explicit note-local model.

### Live Preview: current-buffer classification plus line decorations

Register a dedicated extension through the existing look lifecycle. Gate it on the note's prose identity and Live Preview mode. Add a class at the start of the **first physical source line** of an eligible indented paragraph via `Decoration.line`; CSS supplies positive `text-indent`. Wrapped visual lines and subsequent source lines get no paragraph-start class.

Keep a compact paragraph-start model: source range, start-line offset, and whether the immediately preceding relevant top-level block was another ordinary paragraph. Derive it from the current editor document with the available syntax tokens used to exclude structural/protected regions. Plain text often has no token node, so absence of a node is not itself proof of paragraph eligibility. Account for blank-line boundaries, list/quote continuations, Setext headings, definitions, comments, and standalone embeds explicitly.

This classifier is the main implementation uncertainty. First prove it against the acceptance fixture in real Obsidian. Use the Rust scanner's region fixtures as a reference for tricky cases without porting the entire formatter or assuming its output is already available in JavaScript. If a region is uncertain or incompletely parsed, leave it unindented until classified rather than styling code or a list incorrectly.

Cache per editor document, map unaffected positions through edits, and invalidate the affected block plus neighboring paragraph boundaries. Update for parser progress, document edits, viewport changes, mode changes, and note identity changes. Establish context before the first visible line from document/model state; DOM siblings at the viewport edge are insufficient. Avoid vault-wide work and CLI subprocesses for this decoration.

Initially rebuild a small note's classification if necessary, then measure a large fixture before adding sophisticated incremental machinery. Do not impose an arbitrary short look-behind that fails inside long fences, comments, lists, or paragraphs. Existing IME-aware hooks are useful, but the new feature must remain independent of section-number hints.

Add a separate source fragment if this would overfill an existing file; the repository requires hand-edited fragments to remain at or below 1,000 lines. Regenerate `main.js` through the build, not by editing it directly.

### Why not extend the CLI outline contract?

`src/native/prose/scan.rs` could supply paragraph ranges, but doing so couples passive text styling to an external executable, delayed/stale outline responses, and availability on each host. A line split or inserted blank line can change paragraph roles without a fresh outline. It also broadens this visual task into a CLI/JSON contract change.

That is a credible fallback if a future feature needs shared paragraph semantics for substantive editing or publishing. It is disproportionate as the first approach to indentation alone.

## Alternatives considered

| Alternative | Assessment |
| --- | --- |
| Insert literal tabs/spaces or change `bob prose format` | Reject. Changes authored Markdown and can create indented code; not needed for presentation. |
| Global `.cm-line, p` rule | Reject. Wrong scope and physical-line semantics; conflicts with list layout. |
| CSS based only on neighboring editor DOM lines | Reject for completion. Virtualization, blank-line DOM, and continuation contexts make this brittle. |
| Treat each single newline as a paragraph | Closest to the historical screenshot's authoring gesture, but changes Markdown semantics and breaks manually wrapped prose. Would require a separately chosen writing convention across rendering/export. |
| Reading-view-only wrapper-aware CSS | Excellent small prototype; insufficient for the screenshot's editor use case. |
| Hide blank lines with CSS | Reject for this task. It changes visible cursor stops and layout without defining the corresponding editor behavior. |
| Plugin-owned CSS plus semantic line decorations | Recommended balance: uses existing ownership, leaves text portable, and covers the demonstrated surface. |

## Acceptance and rollout

Use one mixed-content fixture rather than many tests that merely assert CSS strings. Cover these behaviors:

1. Two blank-line-separated body paragraphs: opener flush; successor indented. Two adjacent source lines remain one paragraph. Long soft wraps and explicit hard breaks do not create extra indents.
2. Headings, heading summaries, lists/continuations, blockquotes/callouts, tables, fenced and indented code, math, comments, footnotes, and image/embed-only blocks interrupt or exclude paragraph runs correctly.
3. `[[prose]]` and `[[article]]` behave alike. Ordinary project/record notes, card text, and embedded foreign notes stay unchanged. Opening two different note types in split panes does not leak styling.
4. Insert/delete a blank line, split/join a paragraph, edit the first character, undo/redo, paste, select across paragraphs, and navigate with Vim. No indentation flicker on mere cursor entry; IME remains functional.
5. Scroll into the middle of a paragraph or long protected block, resize to a narrow pane, change font size, and toggle modes. Check actual layout and pointer/cursor positions, not just decoration counts.
6. Light/dark screenshots, read-only paint with unchanged note hashes, plugin unload cleanup, and an unavailable `bob` executable. Painting must not require the formatter.

The real-app probe used 1.15.1, while the plugin manifest advertises minimum Obsidian 1.8.7. Verify the relied-on wrapper/token behavior against the supported compatibility target or document a tested support boundary; do not claim this research validated all versions. Native mobile, print/PDF, and other publishing pipelines remain unverified and should not be claimed covered by an Obsidian-only implementation.

For implementation, follow the plugin repo's workflow: `npm ci` before tests, focused semantic tests plus real-Obsidian scratch acceptance, regenerate the committed build, run the relevant build/docs checks, then deploy with `bob plugins sync` under its existing deployment rules. Do not edit deployed vault plugin files. This research did not deploy anything or run the full repository test suite.

## Evidence and limits

Pinned local sources, so findings remain checkable as the repositories advance:

- **Vault:** `bobs-org/bob` at `fc57bbe420525e4af141def8501f946397fc67e8`: `bob.md:52`, `img/20261211_161348.png`, and current `sase_blog_contents.md`. Historical screenshot-matching content: `3f9519079dc9bcf4e7f4f7fb91b9ca246aec2acc:sase_blog_contents.md:156–160`.
- **bob-cli:** `9ce4b7f35014b8adfdc89e194673a29445d60911`: `docs/prose.md`, `src/native/prose/scan.rs`, and `src/native/prose/section_model.rs`.
- **bob-plugins:** `a71680b5c2704dc81f0a195a1f086c95c7ef3f40`: files identified above, `docs/bob-articles.md`, the fragment manifest, and `scripts/obsidian-section-map-e2e.cjs` / `scripts/obsidian-startup-smoke-lib.cjs` used for the isolated probe.
- **Audited memory:** decisions roster; `decisions:prose-notes-are-owned-prose`; `glossary:Prose Note`; `glossary:Prose Card`; `obsidian.md`; `sase_artifacts.md`.
- **External references:** [MDN `text-indent`](https://developer.mozilla.org/en-US/docs/Web/CSS/text-indent) documents first-line indentation and inheritance; [Obsidian decorations](https://docs.obsidian.md/Plugins/Editor/Decorations) documents line styling; [CommonMark](https://spec.commonmark.org/0.31.2/#paragraphs), [W3C](https://www.w3.org/Style/Examples/007/indent), and [Butterick](https://practicaltypography.com/first-line-indents.html) support the semantics and typography discussion.

Confirmed empirically: actual DOM/token shapes for the stated fixture, wrapper-aware Reading-view indentation, and unchanged scratch note bytes. Proposed, not implemented or validated here: the full Live Preview classifier, all exclusions, incremental updates, cross-version behavior, and production rollout.

## Recommended solution

**Implement a display-only first-line paragraph treatment in the existing Bob Prose plugin: `1.5em` continuation-paragraph indents in Live Preview and Reading view, opening paragraphs flush left, normal Markdown boundaries, and no source rewriting.** Reuse the runtime prose scope, use wrapper-aware CSS for Reading view and targeted CodeMirror line decorations for Live Preview, and keep spacing/editor blank-line behavior unchanged in the first delivery.

The requirement to settle before implementation is semantic rather than cosmetic: **an intended new paragraph needs a blank line in Markdown.** The historical screenshot does not have that boundary. If one-Enter paragraphs are actually desired, treat that as a different authoring-mode proposal; do not silently build it into this rendering task. With that explicit adjustment, this is a useful, contained improvement. Without it, a visually successful patch could conceal the underlying paragraph problem and make editing, Reading view, and publication disagree.
