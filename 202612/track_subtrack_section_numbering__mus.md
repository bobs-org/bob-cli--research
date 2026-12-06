# Numbered sections for track / subtrack notes

Researcher: mus (`__mus`) — independent report for the track-section-numbering
swarm. I did not read the `__cdx` / `__cld` / `__grk` / `__gem` sibling
reports.

## TL;DR and verdict

Numbering track and subtrack pages is a **good idea, with a narrowed scope**.
Do it, but number only the headings bob generates — the per-page chapter
spine — and reuse the prose house grammar (`1.`, `1.1`, `1.1.1`) without
reusing the prose formatter itself. Bodies copied from record notes must stay
byte-identical apart from today's demotion/neutralization.

Recommended solution (details in §5):

- Every stored track/subtrack page gets deterministic, stored, hierarchical
  numbers on its generated headings only: own-record `##` headings and
  `↓ <Field>` child-chapter `##`/`###`/… headings. Record-body headings
  pasted inside a member block are never numbered.
- Numbering is **per page, from 1, depth-relative to that page** (first
  generated `##` is depth 1 → `1.`). A subtrack page restarts at `1.`; it
  does not continue its parent's sequence.
- Reuse prose rules N4–N6 verbatim for the written form (`1.` at depth 1,
  `1.1` below, strip-then-write one owned token, bare numbers without a dot
  are not owned, `1\.` escape stays prose). Do not share `plan_headings`
  control flow; add a small track-specific counter in
  `src/native/albums/track_render.rs` next to `heading_at`.
- One writer stays `bob albums sync`
  (`decisions:album-tracks-are-stored-projections`). Numbers are part of the
  signed bytes (`TRACK_VERSION` bump + digest). No frontmatter opt-out in
  v1; numbering is always on for tracks because the page is Bob-owned and
  read-only.
- Keep heading identity de-numbered (today's
  `strip_section_number`/`heading_identity` behavior) so `[n`/`]n`, `↑`,
  Track Card, and in-note links do not break when numbers shift.

Adjusted requirements (justified, §6): drop "number everything on the page",
drop per-track `section_numbers` frontmatter, drop cross-page continuous
numbering, and add an explicit numeric-title collision rule for record titles
that already look numbered.

## 1. What was asked

> Number the sections in the generated track/subtrack note files the way
> prose notes are numbered (`1.`, `3.4`, …). Lead the design: intuitive,
> reliable, beautiful.

Interpretation: the generated pages under
`<album>/tracks/<field>/<ancestors…>/<key>.md` should carry visible,
stable, hierarchical section numbers on their chapter structure, matching
the look of `docs/prose.md` §§N1–N9. The request does not ask for
write-back, interactive renumbering, or numbering inside source record
notes.

## 2. Current state (evidence)

### 2.1 Prose numbering

- Contract: `docs/prose.md` §§N1–N9 + F1–F11. Grammar: depth 1 → `1.`,
  deeper → `1.1`, `1.1.1` (N5). Depth is `new level − base + 1` after N3
  level-closing; counters reset on shallower headings (N4); depth > 4 warns
  `deep-section`. Preamble before the first heading is unnumbered (N2).
- Implementation: `src/native/prose/sections.rs` — `SECTION_NUMBER` regex,
  `strip_section_number`, `heading_identity` / `heading_plain_identity`,
  `plan_headings(lines, numbering)`, `format_number`, `rewrite_heading`.
  Identity used for links/stubs is always the de-numbered title, so
  renumbering does not break `[[note#Section]]` resolution; `relocate.rs`
  and `convert/inline.rs` rely on this.
- Toggle: `section_numbers: true` default, `false` strips owned tokens
  (N9). Toggle is per prose note because the author owns the bytes
  (`decisions:prose-notes-are-owned-prose`).

### 2.2 Track / subtrack rendering today

- Species: stored, Bob-owned, read-only projections; `bob albums sync` is
  the only writer (`decisions:album-tracks-are-stored-projections`).
  Subtrack nesting comes from the choice `parent` key and is shared by
  tracks, record order, indexes, and PDF editions
  (`decisions:album-subtracks-nest-by-choice-parent`).
- Renderer: `src/native/albums/track_render.rs`
  (`render_track_with_cache`, `TrackRenderCtx::render_section`,
  `render_member`, `heading_at`, `demoted_heading`,
  `demote_and_neutralize`, `chapter_children`, `track_tally_head`).
  Today's shape per page: frontmatter → walk line → `> [!track]` callout →
  own records as `## <Record>` (depth 0 → `heading_at(2 + depth)`) → each
  child track as `## <Label>` + `[[path|↓ Field]] · tally` + optional lede,
  then its own records, then grandchildren recursively at `###`, `####`, ….
  Past H6 headings clamp to `**Title**` bold.
- Record bodies are chrome-stripped projections, demoted by page depth
  (`level.max(2) + 1 + offset`), with self-links rewritten, footnotes
  namespaced, block ids stripped, and task lines neutralized. Bodies may
  contain their own `##`/`###` headings after demotion.
- Contract: `docs/records.md` §§ on track pages and subtrack chapters
  (`↓ <Field label>` caption, pre-order, byte-identical undescribed
  sections). Walk: `↑` climbs one level, `[n`/`]n` step siblings under one
  parent, `[N`/`]N` jump fields.

No numbering exists on tracks today; the `↓ Section` caption and tally
(`6 zettels · 🌱 6 seed` style) are the only generated prefixes.

## 3. Is this a good idea?

Yes, narrowed. Strengths:

- **Intuitive.** Tracks already read as chapters (own records, then one
  section per child, recursively). Numbers make that hierarchy explicit
  and give Bryan a stable spoken/written reference ("see 3.2") that the
  walk line (`↑`, `‹ ›`) and `↓` caption do not.
- **Portable.** Stored numbers travel to Source mode, GitHub, and PDF for
  free — the exact argument that won stored projections over
  render-time hydration in `decisions:album-tracks-are-stored-projections`.
- **Consistent.** Same `1.` / `1.1` grammar as prose notes means one house
  style to learn instead of two.
- **Cheap to keep correct.** The generator owns every numbered byte, so
  there is no author-vs-formatter fight like prose N6/N7. Sync already
  rewrites the whole page and signs it; numbers cannot drift.

Risks that force the narrowed scope (§5):

1. **Numbering bodies would corrupt evidence.** Record bodies are quoted
   source. Injecting numbers into demoted body headings changes quoted
   bytes, breaks the "edit the record, not this page" promise, and
   collides with the body's own numbering (a record that is itself a
   prose note may already carry `1.1`).
2. **Identity churn.** If link/walk identity ever includes the number,
   every reparent or sibling insert breaks links. Today's de-numbered
   identity avoids this; the design must keep it.
3. **Numeric record titles.** Titles like `2024 taxes` (safe: no dot) vs.
   `1.5 million users` (looks owned) already haunt prose (N6/N7). Tracks
   multiply the exposure because record titles are arbitrary. The
   generator must define collision behavior rather than inherit the
   author-facing escape burden silently.
4. **Depth + clamp.** Deep outlines + deep record bodies already clamp
   past H6 to bold. Numbers must stop at the clamp boundary instead of
   producing `####### 2.3.4.1.1 Title`.
5. **Churn vs. beauty.** Whole-page rewrite already happens on sync, so
   numbers add no extra write; but they do add diff lines on every
   sibling insert (renumbering). That is inherent to hierarchical
   numbering and acceptable — prose accepts the same — but cross-page
   continuous numbering would turn one insert into whole-album churn.
   Hence per-page numbering.

Net: number the spine, never the quoted flesh.

## 4. Design space considered

| Option | What it numbers | Verdict |
|---|---|---|
| A. Stored spine numbers (recommended) | Generated `##`/`###` chapter + record headings only | Portable, stable, matches stored-projection decision |
| B. Stored numbers everywhere incl. bodies | Also demoted body headings | Rejected: corrupts quoted source, double-numbers prose records |
| C. CSS / plugin-only counters | Render-time decoration, bytes unchanged | Rejected as primary: invisible in GitHub/PDF/Source mode; acceptable as enhancement on top of A |
| D. Flat `1.` … `N.` per page | No dotted hierarchy | Loses parent/child signal that subtracks exist to convey |
| E. Global album-continuous numbers | Parent ends at 3.4, child page starts at 3.5 | Rejected: massive churn, breaks page independence, conflicts with per-page chapter reading |
| F. `section_numbers` frontmatter on tracks | Author toggle per track | Rejected for v1: tracks are read-only; an editable toggle fights `Stale`/`Edited` detection. Prefer always-on, revisit only with evidence |

## 5. Recommended design

### 5.1 Numbered set (exact)

Number exactly these emitted lines in `track_render.rs`, in emission
order, and nothing else:

- `TrackRenderCtx::render_member` heading: `heading_at(2 + depth, …)` →
  `## <N> <Record label>`.
- `TrackRenderCtx::render_section` heading: `heading_at(1 + depth, …)` →
  `## <N> <Child label>` / `### <N> …` recursively.

Do not number: frontmatter, walk line, `> [!track]` callout, tally line,
`↓ Field` link line, lede italics, meta `↗ Record` line, featured block,
or any line inside the projected body (including demoted body headings,
fenced code, Setext-converted lines, callouts, tables).

Rationale: the numbered set is precisely "one number per TOC entry."
Everything a reader would point at in the outline pane gets a number;
nothing quoted gets one.

### 5.2 Number grammar (copy prose N4/N5, fresh counter)

- On each page, maintain `counters: [0; 8]` over the numbered set in
  emission order. Depth of a numbered heading = its emitted `#` level
  minus 1 (first `##` → depth 1). Increment that depth's counter, reset
  deeper counters — identical to prose N4.
- Written form identical to prose N5: depth 1 → `1.` (trailing dot),
  deeper → `1.1`, `1.1.1` (no trailing dot). Title bytes preserved after
  one space. This gives `## 1. Macros`, `### 1.1 Agent Control Flow`,
  `#### 1.1.1 Notes`-style output and satisfies "look like prose notes."
- Preamble (frontmatter through callout) is the N2 lede: unnumbered.
- Depth > 4 numbered headings: keep numbering but the renderer should
  already be rare here (outline depth 4 = `######`); emit the same
  `deep-section`-style consideration in sync diagnostics only if the
  album already surfaces findings. Do not silently drop numbers.
- Clamp rule: if `heading_at` would clamp past H6 to `**Title**`, emit no
  number (bold lines are not sections). Bodies already clamp this way;
  spine headings at that depth indicate a pathologically deep outline
  and should stay unnumbered rather than fake a heading.

Do not call `plan_headings` from the track renderer. That function
implements author-owned semantics (base-level detection, Setext, N3
promotion, findings, `section_numbers: false` stripping) that do not
apply to a generator. Implement ~30 lines of counter logic beside
`heading_at` and unit-test it against prose N5 examples so the two
grammars cannot drift.

### 5.3 Titles that already look numbered

Generator rule (avoids pushing N7 escape work onto record authors):

- When composing `## <N> <Label>`, inspect `<Label>` with the existing
  `SECTION_NUMBER`-equivalent predicate (same regex as prose N6).
- If the label starts with an owned-looking token (`1.`, `1.2`, … with
  dot), keep the label bytes verbatim after the generated number:
  `## 2. 1.5 million users` is ugly but unambiguous and reversible.
  Never strip the record's own bytes — the track page must not destroy
  information, unlike the prose formatter which may rewrite author bytes
  with preview + undo.
- Document the companion guidance for record titles: prefer
  `1\.5 million users` in the source record if the doubled number
  offends; the track page then shows `## 2. 1\.5 million users`,
  rendering as `2. 1.5 million users`. Bare-year titles (`2024 taxes`,
  `30 Burger`) need no action — same as prose N6.
- Identity (walk, search, `[[#…]]` fragments) strips the *generated*
  prefix positionally (first token), then applies existing de-numbering
  to the remainder, so `## 2. 1.5 million users` still resolves to the
  record. Never persist the number into `track_value`, file paths,
  aliases, or frontmatter.

### 5.4 Links, walk, and identity

- Keep today's de-numbered identity everywhere: `sanitize_walk_label`,
  `track_link`, sibling-ring computation, and any heading-fragment
  rewriting must see the label without the generated token. Numbers are
  display chrome, like the tally.
- In-note heading links pointing into a track page (`[[track#Section]]`)
  resolve through the de-numbered identity, exactly as prose N8 links
  survive renumbering. No link-rewrite pass is needed on sibling insert;
  the next sync's fresh numbers are already correct.
- The `↓ <Field>` caption line and tally stay unnumbered so
  `track_tally_head` output and its tests do not change.

### 5.5 Sync, staleness, and `Edited` handling

- Numbers are part of `content` before `link_blind_digest` and the
  `<!-- bob:track vN sha256:… -->` trailer. Bump `TRACK_VERSION` 1 → 2
  with this change so existing signed pages classify `Stale` and the
  next sync adds numbers (established pattern per the `TRACK_VERSION`
  comment).
- `Stale`/`Missing` flow unchanged: open or sync regenerates with
  numbers. `Edited` pages (user touched a track file) stay untouched —
  never inject numbers into an edited page; the existing "preserve
  wanted edits in source records, delete, regenerate" recovery covers it.
- `chapter_children` order is already sibling order / outline pre-order;
  numbering follows that order, so walk order (`[n`/`]n`), index order,
  and PDF edition order automatically agree with numbers — a direct win
  from `decisions:album-subtracks-nest-by-choice-parent`.

### 5.6 What "beautiful" means here (concrete)

- **Portable first:** stored `## 1. Title` bytes look right in Obsidian
  Source/Live Preview, GitHub, `bob` PDF editions, and `git diff`
  without any plugin. That is the beauty that matters most for a
  stored projection.
- **Reading-view polish (plugin, additive only):** in the Track Card /
  `.bob-article`-style reading CSS, render the number in a muted
  hanging gutter (tabular numerals, slightly dimmed, never the heading
  color), exactly as prose reading view decorates written numbers.
  Do not restyle the Markdown bytes to achieve this; keep one space
  between number and title so the bytes stay clean.
- **Scannability:** `↓` caption + tally lines already create visual
  rhythm; numbers left-align with them rather than indenting. Keep the
  existing blank-line seams around numbered headings (prose F5 equivalent)
  — the renderer already emits `\n{heading}\n\n…`; do not collapse.
- **Dataview/outline hygiene:** numbers live inside heading text, so the
  Obsidian outline pane shows them — desired. No Dataview field changes;
  scanners already exclude generated pages per the stored-projection
  cost note.

### 5.7 Config and rollout

- v1: always on, no flag. Rationale: tracks have no author to opt out,
  and a per-track `section_numbers` key would be Bob-owned bytes the
  user cannot edit without tripping `Edited`. If Bryan later wants
  unnumbered tracks (e.g., tiny flat albums where numbers add noise),
  add an album-level `track_numbers: false` defaulting true — not a
  per-page key — with `just docs-gen` help and a `docs/records.md`
  contract row. Do not add it preemptively.
- Release: mark the commit `!` (CLI/JSON-visible output change on
  generated bytes) per `decisions:bob-cli-releases-ride-a-daily-train`;
  no version/CHANGELOG edits by hand. Expect golden-file churn in
  `track_render.rs` tests — update once, keep the new numbers covered.

## 6. Adjustments to the stated requirements

1. **"Number the sections" → "number the generated spine only."**
   Justified in §3/§5.1: numbering bodies corrupts quoted record bytes
   and double-numbers prose-sourced records.
2. **"Like prose notes" → "same written grammar, separate counter."**
   Reuse N4/N5/N6 definitions but not `plan_headings` control flow;
   tracks have no base-level detection, Setext, or author-toggle
   semantics. Prevents refusal-code leakage (`not-article`,
   `bad-option`) into album sync.
3. **No per-page `section_numbers` toggle.** Tracks are read-only
   projections; the toggle belongs to owned prose. An album-level
   default is the correct later escape hatch, not a page key.
4. **Per-page sequences, not album-continuous.** Each page restarts at
   `1.`. Cross-page continuity would couple every page's bytes to
   sibling inserts elsewhere in the album.
5. **Explicit numeric-title rule (§5.3).** The prompt's "intuitive"
   requirement fails if `1.5 million users` silently becomes `2.`
   something. Generator never strips record bytes; doubling is
   documented, escape is opt-in polish.

## 7. Edge cases and test checklist

- Empty track (no members, no children): no numbers emitted; page still
  valid, instruction line unchanged.
- Flat field (no outline): own-record `## 1. …`, `## 2. …` sequence.
- Single-child parent: child still gets its number (`## 1. …` under
  parent's own records) — numbers reflect position, not ring size.
- Reparent (`choice.set parent`): paths move; both old and new parents
  renumber deterministically on next sync; links resolve via
  de-numbered identity.
- Invalid outline: field held (no create/move/delete per subtrack
  decision) — no numbers written anywhere for that field.
- Deep nesting to H6/bold clamp: numbers stop at the clamp.
- Record title collisions: `2024 taxes` untouched; `1.5 …` doubled per
  §5.3 with tests for both; `1\.5 …` escape renders singly.
- Fenced code / math / callout / table headings inside bodies: never
  numbered (already excluded from spine set).
- `Edited` track file: sync leaves it alone; numbers arrive after the
  documented delete-and-regenerate recovery.
- `TRACK_VERSION` bump test: v1 page classifies `Stale`, v2 page
  verifies clean.
- Golden tests: parent chapter with two children + grandchildren,
  flat track, empty track, numeric-title track, deep-clamp track.

## 8. Alternatives if Bryan says no to stored numbers

If stored-number diff noise proves annoying on large albums, fall back
to (C): keep bytes unnumbered and add outline-pane / Reading-view
counters in the plugin only. Accept the GitHub/PDF gap explicitly.
Do not fall back to (B) body numbering or (E) global continuity —
both cost more than they add under the current outline and
single-writer decisions.

## 9. Open questions for Bryan (non-blocking)

- Should the `> [!track]` callout or the `↓ Field` caption ever carry
  the top-level number (e.g., `↓ 2 Section`)? Recommendation: no —
  headings carry numbers, captions carry navigation.
- Album-level `track_numbers` default: ship always-on first; add the
  flag only on complaint.
- Should PDF editions print a dotted-leader mini-TOC per track page
  using these numbers? Cheap once numbers are stored; defer to the
  editions work.

## 10. Files and symbols grounding this report

- `src/native/prose/sections.rs`: `SECTION_NUMBER`,
  `strip_section_number`, `heading_identity`, `plan_headings`,
  `format_number`, `rewrite_heading`.
- `src/native/albums/track_render.rs`: `render_track_with_cache`,
  `TrackRenderCtx::render_section`, `render_member`, `heading_at`,
  `demoted_heading`, `demote_and_neutralize`, `chapter_children`,
  `track_tally_head`, `TRACK_VERSION`.
- `docs/prose.md` §§N1–N9, F1–F11; `docs/records.md` track/subtrack
  chapter contract.
- `decisions:album-subtracks-nest-by-choice-parent`,
  `decisions:album-tracks-are-stored-projections`,
  `decisions:prose-notes-are-owned-prose`,
  `decisions:bob-cli-releases-ride-a-daily-train`.
