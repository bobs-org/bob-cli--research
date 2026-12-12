# Rendering indented paragraphs in prose notes — research report

- Task: `^render-indent-para-prose` in `~/bob/bob.md` ("Start rendering indented paragraphs in prose notes!", with screenshot `img/20261211_161348.png`).
- Scope: bob-cli prose engine (`src/native/prose/`) + `bob-articles` / `bob-ledger-tools` Obsidian rendering + `docs/prose.md` contract.
- Verdict: do the CSS-only book-style indent first; do not redefine 4-space indent. Details below.

## 1. What the task actually says

The whole task is one line plus a screenshot. There is no width, no view
(Reading vs Live Preview), no statement of what an "indented paragraph" is in
source, and no word on code blocks, the formatter, extract/inline, or docs:

```
- [*] #task Start rendering indented paragraphs in prose notes! [created::2026-12-11] ^render-indent-para-prose
- ![[img/20261211_161348.png|400]]
```

The screenshot shows `sase_blog_contents.md` §6 Conclusion side by side: on the
left the source paragraph beginning "It is not enough to say that understanding
how to build software factories…", on the right the rendered note. The source
line itself (line 157 of `~/bob/sase_blog_contents.md`, verified with
`cat -A`) starts at column 0 — it carries no leading indent. So the screenshot
does not demonstrate an indent syntax; at most it marks *which* paragraph Bryan
was looking at when he wanted indentation. Any implementation must therefore
first decide what the author writes to request an indent. That decision is the
whole project, and the task as written does not make it.

Two readings are plausible, and they lead to very different work:

- (A) Book typography: prose notes render follow-on paragraphs with a
  first-line indent (like a printed book), with no source change at all.
- (B) Author-signalled indent: leading whitespace in source (e.g. 2 spaces)
  renders as a visibly indented paragraph instead of being collapsed.

I recommend (A) now and (B) only as a later, Live-Preview-scoped follow-up. I
do not recommend touching the 4-space meaning under either reading.

## 2. How things work today (checked, not assumed)

Markdown baseline: CommonMark says 0–3 leading spaces are still a paragraph;
4+ spaces after a blank line is an indented code block; an indented code block
cannot interrupt a paragraph, so an indented line directly under text is a lazy
continuation, not code. Obsidian follows this in both views.

bob-cli's classifier mirrors it. `is_indented_code_line` in
`src/native/markdown.rs:174` is `4+ leading spaces on a non-blank line`, and
`src/native/prose/scan.rs:451` maps such a line (outside lists and footnotes)
to `Region::IndentedCode`. Consequences that already exist:

- `layout.rs:82-87` — the formatter trims only *trailing* whitespace on
  `Paragraph` lines, so a 1–3-space author indent already survives `bob prose`
  round-trips byte-for-byte today. No CLI change is needed to preserve it.
- `layout.rs:268-283` (rule F6) — blank runs *between two chunks of indented
  code* are preserved verbatim, while other multi-blank runs collapse to one.
- `verify.rs:50-52` — the word invariant tokenizes with `split_whitespace`,
  so leading-indent width is invariant-neutral: adding or removing indent can
  never trip `words-changed`.
- `links.rs:217`, `findings.rs:39`, `section_model.rs:1033` — indented code
  is excluded from link rewriting, findings, and the section model.
- `tests/mod.rs:223` (`indented_code_links_and_blank_runs_are preserved`) pins
  the current behavior: `    code [[#Alpha]]` keeps its indent, keeps its
  blank run, and its `[[#Alpha]]` is not link-rewritten.

Rendering today: the `bob-articles` plugin (`plugins/bob-articles/src/`) only
decorates section numbers (see `025-article-look.js`, `articleSecnoRangeOnLine`)
and sets reading rhythm in `plugins/bob-articles/styles.css` (`text-wrap:
pretty`, heading margins). Nothing touches paragraphs. The `Prose Card`
paints the title page, never the body. So an author indent has no visible
effect anywhere today: the parser strips 1–3 spaces, and 4+ spaces switch the
block to monospace code.

Vault state (checked 2026-12-12): the only `[[prose]]` notes are
`~/bob/AGENTS.md`, `~/bob/sase_blog_contents.md`, `~/bob/word_of_day.md` (plus
`_templates/new_prose.md`), and none contains a 4-space-indented line. There
is no existing indented-code content in any prose note to migrate, and many
non-prose notes do use 4-space continuation lines — so any redefinition of
4-space must be prose-scoped or it leaks everywhere.

## 3. Critique: is this a good idea?

Yes, with the scope cut down. Long-form prose notes are exactly where
book-style indentation earns its keep, and the screenshot's note
(`sase_blog_contents.md`, a real essay draft) is the right motivating case.
But the task as stated is not implementable: "render indented paragraphs"
without a source syntax is a look, not a feature, and the dangerous version of
this task — "4-space indent should mean indented paragraph" — would break
CommonMark code blocks, the F6 blank-run rule, the
`indented_code_links_and_blank_runs_are_preserved` test, link masking, and
every non-prose note that uses 4-space continuations. The plan needs a stated
syntax (or an explicit no-syntax decision), a per-view rendering story, and a
formatter/extract story before anyone writes code.

Two further cautions I would put in the plan:

- Reading view cannot see source indent. Obsidian's parser drops 1–3 leading
  spaces before the post-processor ever runs, so per-paragraph author indent
  in Reading view is impossible with CSS alone; it needs a CodeMirror
  decoration (Live Preview only) or a source encoding. A book-style rule
  (`p + p { text-indent: … }`) works in both views with none of that. This
  asymmetry is the main reason to do (A) first.
- `is_indented_code_line` counts spaces only, not tabs
  (`markdown.rs:174-177`). A tab-indented line in a prose note is classified
  `Paragraph`, keeps its tab through layout, and then renders as a normal
  paragraph — silently different from the 4-space case one key away. Whatever
  is decided, the tab behavior should be pinned by a test; today it is an
  accident, not a rule.

## 4. Options

| Option | Source change | Views covered | Risk |
|---|---|---|---|
| A. Book-style CSS | none | both | lowest |
| B. 1–3-space author indent + CM decoration | convention only | Live Preview first | medium |
| C. Redefine 4-space as prose | formatter + docs + tests | both | highest, reject |
| D. Blockquote/callout/HTML for asides | none, already exists | both | none, no work |

- (A) Add to `bob-articles/styles.css` under `.bob-article` something like
  `.markdown-preview-view p + p { text-indent: 2em; margin-block-start: 0; }`
  (and the Live Preview `.cm-line` equivalent), first paragraph after a
  heading unindented. Zero vault writes, zero formatter interaction, fully
  reversible, works identically in Reading and Live Preview. It changes the
  look of every prose note at once — which, for three existing prose notes,
  is a feature, not a migration.
- (B) Document "1–3 leading spaces = author indent, 4+ = code (unchanged)",
  keep the formatter as-is (it already preserves them), and add a CodeMirror
  decoration in `bob-articles` that paints `margin-left`/`text-indent` on
  Live Preview lines with that prefix. Accept that Reading view stays flush
  until/unless a source encoding is chosen. Small, opt-in per paragraph, but
  split-brain across views until phase 2.
- (C) Reject: it forks CommonMark inside prose notes, invalidates F6/F7
  wording, the preserved-code test, link masking, and the section model's
  `IndentedCode` arm, and forces extract/inline (X3/X7 verbatim-body rules) to
  carry a new indent normalization with its own L1–L3 losslessness burden.
  All to reclaim a syntax whose job fenced code already does.
- (D) Note for the plan: asides already have homes — `>` quotes,
  `[!summary]`-style callouts, fenced code, raw HTML blocks (all protected
  regions today). If Bryan's real need is "set this paragraph off," part of
  the answer may be guidance, not code.

## 5. Requirement adjustments (proposed)

1. State the syntax explicitly: no source change in phase 1 (book style); if
   phase 2 happens, 1–3 spaces, never 4, never tab — and pin the tab
   classification with a test either way.
2. State the views: phase 1 both views via CSS; any per-paragraph indent is
   Live-Preview-only until a Reading-view encoding is designed.
3. Add negative requirements: 4-space lines after a blank line still render
   as code; the formatter preserves author indent bytes but never adds or
   removes them; extract/inline move indent bytes verbatim (no new
   normalization, so X3/X7 and L1–L3 need no changes).
4. Add the release-train constraints as plan context, not requirements:
   `decisions:bob-cli-releases-ride-a-daily-train` (no `Cargo.toml`/
   `CHANGELOG.md` edits, `!` on CLI/JSON breaks) — phase 1 touches neither,
   since it is plugin CSS + `docs/prose.md` wording.
5. Docs route per `sase/memory/docs.md`: behavior change goes to the
   `docs/prose.md` contract (F-rules/F-indents wording) plus only the guide
   steps made incorrect; plugin reference for the look. No README front-door
   change.

## 6. Recommended solution

Phase 1 only: book-style first-line indent for prose-note bodies, done
entirely in `plugins/bob-articles/styles.css` (both Reading and Live Preview
selectors), documented with two or three sentences in `docs/prose.md`, behind
no flag. Suggested acceptance: open `sase_blog_contents.md` §6 in both views;
every paragraph after the first under a heading shows a first-line indent;
fenced and indented code blocks, lists, quotes, callouts, and tables are
visibly unchanged; `just check` (or the repo's configured gate) passes;
screenshots of both views attached to the bead.

Explicitly defer: per-paragraph author indent (needs the Live/Reading split
designed), any `scan.rs`/`layout.rs` change (nothing in phase 1 requires it),
and any tab-vs-spaces reclassification (pin with a test, change nothing).

Why this slice: it answers the screenshot — the §6 paragraphs read as
indented book prose — with the smallest reversible change, zero formatter and
contract risk, and no migration. If Bryan then says "no, I meant *this one
paragraph* indented," that is phase 2 (option B), and this report already
scopes it.

## 7. Evidence and gaps

- Read in full: `docs/prose.md` (F1–F11, word invariant, extract/inline
  X1–X7/I1–I9/L1–L3), `src/native/prose/scan.rs` (classification),
  `src/native/prose/layout.rs` (F6/F7 mechanics), `src/native/prose/verify.rs`
  (whitespace-neutral invariant), `src/native/markdown.rs:160-177`
  (blockquote/indented-code predicates), `src/native/prose/tests/mod.rs:223`
  (preserved-code test), `plugins/bob-articles/src/020-article-core.js` and
  `025-article-look.js`, `plugins/bob-articles/styles.css`.
- Ran: source inspection of `~/bob/sase_blog_contents.md:157` (`cat -A`,
  column-0 start confirmed); vault-wide grep for `type: "[[prose]]"` (3 live
  notes + 1 template, none with 4-space lines); 4-space-continuation grep
  showing non-prose notes rely on the current meaning.
- Memory: `decisions` roster + `decisions:prose-notes-are-owned-prose`,
  `glossary:prose-note`, `glossary:prose-card`, `cli_rules.md`, `docs.md`
  consulted. No plan cites beyond those named here.
- Not verified (Obsidian not scriptable from here): pixel-level rendering of
  the candidate CSS in Reading vs Live Preview, and the exact `.cm-line`
  selector for Live Preview paragraphs. The implementer should confirm both
  with screenshots in both views before closing the bead.
