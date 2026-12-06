# Numbered track sections: a readable outline, not a second identity system

Independent research by **cdx**, 2026-12-06. Status: design recommendation, not an accepted decision or implementation.

This investigation used the current bob-cli and bob-plugins checkouts, their tests and documentation, audited SASE decisions, and primary Obsidian/W3C documentation. No other report or researcher finding from this swarm was consulted. No vault notes or application code were changed.

## Assessment

**Yes, this is a good idea.** Track pages already read as chapters; numbers would make nesting easier to scan and give readers a short way to refer to a location. The strongest design is **a document-local outline written into generated Markdown**, with prose's `1.`, `1.1`, `1.1.1` syntax and restrained typography.

The qualification is that a section number is a position in this particular generated document, not a record identifier or an album-wide chapter identifier. Adding a record can renumber later material. The same record appears at different depths in a parent track and its own subtrack. Making its number permanent across these views would add complexity and make ordinary note reading less natural.

This is larger than adding an integer to two formatting strings. There are three kinds of heading, source navigation that depends on heading text, signed generated-file ownership, and a separate PDF projection. These are manageable boundaries if designed explicitly.

I recommend numbering the whole eligible heading outline, including projected record-body headings. A smaller alternative—number only generated record titles and child-track dividers—is viable, but the mixed numbered/unnumbered outline is less faithful to the requested prose convention. Use it only if realistic examples demonstrate that the complete outline is visually too dense.

## What the existing system establishes

| Finding | Evidence | Implication |
| --- | --- | --- |
| Tracks are stored, read-only projections; `bob albums sync` is their sole writer. | `decisions:album-tracks-are-stored-projections`; [C1], [C3] | Store numbers in Markdown. Do not add a plugin writer or run the prose formatter on tracks. |
| Choice-parent relationships define the recursive outline. Own records come first; children follow in choice order. | `decisions:album-subtracks-nest-by-choice-parent`; [C1], [C2] | Number the existing reading order, without a separate sorting rule or stored ordinal. |
| Own record titles and child-track headings are H2; records under children are H3; body headings nest beneath records. | `render_section`, `render_member`, `demoted_heading` in [C1]; [C4] | One sibling sequence includes both records and child-track dividers. |
| Prose counts eligible headings, leaves the preamble unnumbered, closes skipped levels, and uses a trailing dot only at outermost depth. | N1–N9 in [C5]; [C6] | Reuse the spelling, hierarchy rule, and protected-region classification. |
| Prose owns leading decimal tokens; records have no corresponding numeric-title ownership contract. | N6/N7 in [C5]; [C6] | Do not blindly strip source numbers. |
| Both track ownership classifiers currently recognize only `TRACK_VERSION`. | `classify_track`, `classify_orphan` in [C1] | A naive version bump makes untouched old pages appear “Edited.” |
| The Track Card reads headings from Obsidian metadata; source opening appends displayed heading text to the source route. | [P1], [P2] | Prefixing headings requires a coordinated source-navigation fix. |
| Normal track PDF editions load the album and source records independently. | [C8] | Changing stored Markdown does not automatically change normal PDF editions. |

The governing accepted rules are `decisions:album-tracks-are-stored-projections`, `decisions:album-subtracks-nest-by-choice-parent`, and `decisions:prose-notes-are-owned-prose`. For the existing cabinet, `decisions:cabinets-absorb-catalogs-at-render-time` reinforces presentation without changing stored content. None requires a prose type on tracks, editable numbering, or album-wide ordinals.

## The reader contract

1. **Each track or subtrack file starts at `1.`.** Its title card, breadcrumbs, walk rail, provenance callout, and introductory text remain unnumbered.
2. **Every eligible displayed section participates:** record titles, child-track dividers, and actual projected record-body headings. A callout title such as “Claim” is not a section.
3. **Numbers follow the document tree and current reading order.** Siblings increment; children start at one; leaving a branch resets deeper counters. A direct record and a child-track divider after it are peers.
4. **Use prose's exact spelling:** `1. Title`, `1.1 Title`, `1.1.1 Title`. No `§` in headings, zero components, padded counters, or trailing dot on nested numbers.
5. **A standalone subtrack restarts.** Its parent context already lives in the card and breadcrumb. Do not import the prefix it had in another document.
6. **Visible empty sections still count.** An entirely empty track has no numbers. Numbering does not invent placeholders or render descendants that today's renderer omits.
7. **Numbers are derived; sources remain unchanged.** No ordinal enters record metadata, choice keys, filenames, or aliases. Regeneration starts from source content, never the last numbered track.
8. **One default, no new UI control initially.** Per-track toggles would edit generated files; an album-level option is unnecessary until real use demonstrates a need.

A record can therefore be `2.1` in a parent and `1.` in its own subtrack. This is coherent: the number answers “where am I in this document?” A durable citation should use the source record or source heading.

### Concrete example from today's fixtures

The existing `chapter-what.golden.md` has one direct record, a populated subtrack, and an empty subtrack. Its proposed heading lines are:

```markdown
## 1. Breadth and Depth

### 1.1 Notes

## 2. 📜 Prompt language (macros)

### 2.1 Agent Control Flow

#### 2.1.1 Notes

## 3. 🛠️ Tools + Compute
```

The standalone macros subtrack contains:

```markdown
## 1. Agent Control Flow

### 1.1 Notes
```

Metadata, source links, featured claims, and prose stay in their current positions. No synthetic “Direct records” heading is needed. Empty Tools receives `3.` because it already appears in the chapter. [C4]

### What must not count

Use the prose classifier's distinction between real headings and heading-like syntax in frontmatter, fenced or indented code, math, comments, HTML blocks, blockquotes/callouts, list continuations, and footnote continuations. Single-line Setext headings count. Ambiguous multiline Setext should retain prose's conservative treatment and a finding rather than guessing. Empty real headings count. [C5], [C7]

A global `^#+` replacement is insufficient. The current track demotion loop explicitly tracks fences but is not the complete prose region classifier. Robust classification belongs at projection time; it does not justify applying the entire prose formatter to a generated file. [C1]

## Making it beautiful

The number should aid alignment; the title should remain the visual focus.

Existing prose CSS supplies a good starting point: muted text, normal weight, tabular numerals, hanging numbers in sufficiently wide Reading views, inline numbers in narrow and printed views. Its current wide-view threshold is `46rem`, with a `0.85rem` gap. Validate those values in track layouts instead of copying the whole stylesheet blindly. [P3]

- Keep actual numbers in text and wrap the generated prefix for styling. Do not use CSS counters as another numbering engine.
- Use a quiet gutter on wide Reading panes; keep numbers inline on narrow panes and at high zoom. Avoid cropping long prefixes or overlapping fold controls.
- Align the number with the first line of a wrapping title; keep continuation lines aligned with the title where practical.
- Preserve the existing visual distinction between child-track dividers and record headings. No extra badge, color, border, icon, or animation is needed.
- Show the same written number in the Records cabinet/outline. A small number column is appropriate, but never independently count its rows. Keep the full raw heading for reveal and link matching.
- Keep the number selectable, copyable, and available to assistive technology exactly once. Wrappers must preserve heading IDs and semantics. Muted text must remain legible in dark, light, and forced-color modes.
- When prefix ownership is uncertain, show plain numbered Markdown. A readable fallback is sufficient.

A useful target is:

```text
      1.  Breadth and Depth
          ↗ Zettel · Seed · Added …

     1.1  Notes
          Keep the surface wide.

      2.  📜 Prompt language (macros)
          ↓ Section · 1 zettel

     2.1  Agent Control Flow
```

Do not attach `.bob-article` wholesale: it also changes reading width, line height, and potentially fonts. Reuse the number treatment while preserving track identity. A historical prose cabinet screenshot was inspected, but it does not validate this proposed design; the recommendation is grounded primarily in the actual CSS and decoration code. Implementation needs fresh screenshots of numbered tracks.

Semantic nesting matters too. W3C describes headings as organizational and navigation structure and recommends avoiding skipped ranks where possible. Numbers should support that hierarchy rather than substitute for it. [W2]

## Implementation design

### A small semantic outline during rendering

Extend rendering with an internal heading representation:

```text
kind: child-track | record | body-heading
logical_parent / logical_depth
original_title
source: choice identity | record route + original heading path
output_line
number
```

This is a projection model, not a new stored note type or mandatory public JSON endpoint. A stream of heading events and an output buffer is enough; a general document framework is unnecessary.

Generate record and child-track nodes from membership. Classify each chrome-stripped record body into text and heading events. Nest real body headings beneath their record, closing skipped heading ranks using the prose rule within that body. Normalize only the projection. Never let a malformed body hierarchy escape its enclosing record.

Extract a small pure helper to spell counter vectors as `1.` or `1.2.3`. State belongs to one rendered track. Reuse useful prose classification and numbering primitives, not prose adoption, type checks, frontmatter rewriting, or ownership assumptions.

The existing `TrackBodyCache` caches source-derived bodies independently of placement. Keep that property. If it caches classified headings, cache unnumbered titles and source provenance: the same body may need `2.1.1` in a parent and `1.1` in a child. Caching already-numbered bodies would leak numbers between placements. [C1]

Use a dynamic counter vector, not prose's fixed counter array. Recursive tracks can exceed H6. Beyond H6, retain the existing bold-heading fallback and prefix the same logical number; do not emit H7 syntax or collapse distinct logical levels into one counter. This preserves today's fallback, but it does **not** make those paragraphs native Outline headings. State and test that limitation; solving arbitrary semantic heading depth is separate work.

### Literal-number ownership

`1.5 million users`, `3. Ways to debug`, `2024 taxes`, and `30 Burger` are source titles. Generated numbering precedes them:

```markdown
## 1. 1.5 million users
```

The two numbers have different meanings; muted styling distinguishes the first. Do not make records adopt prose's escape convention to protect existing text. Preserve manually numbered body headings too. The projection owns only its added prefix. If manual source outlines are common, a later explicit ownership policy could improve that appearance; a regex cannot infer it safely.

### Version the generation contract and recognize legacy ownership

I recommend a **v2 track generation contract** to distinguish newly owned prefixes from old literal numeric titles. Use the existing `bob:track` trailer instead of adding an editable-looking option or a prose type.

Separate **recognized owned versions** from **the version currently written**:

| Existing page | New reader's decision |
| --- | --- |
| Missing | Generate v2. |
| Valid v1 signature, unchanged content | Owned and stale; regenerate automatically. |
| Valid v2 signature matching planned output | Current. |
| Valid v2 signature, different planned output | Owned and stale; regenerate. |
| Failed v1/v2 signature or meaningful unsigned content | Edited; preserve and report. |
| Unknown future version | Preserve; do not infer ownership. |

Update `classify_track` **and** `classify_orphan`. Retain the existing link-blind digest semantics unless a separate requirement changes them. Sign final bytes after numbering and generated-link rewrites. Never format after signing.

This is explicitly **not** a recommendation to increment `TRACK_VERSION` alone: today's classifier would reject old signatures as edited. Retain actual v1 migration fixtures alongside new v2 goldens. Audit CLI and plugin acceptance fixtures that hard-code `v1`. [C1], [C9]

Deploy readers that understand both versions before enabling the v2 writer. Old binaries conservatively classify v2 as edited; document that downgrade behavior. Plugins must not strip number-looking literal text on v1 pages. For unknown versions, preserve text and offer source-note navigation without guessing fragments.

### Repair source navigation together with numbering

| Action | Destination |
| --- | --- |
| Reveal a row in the current track | The current raw numbered heading or its current source line. |
| Open a source record/body section | Source route and original source fragment, excluding exactly the generated prefix. |

Today `trackCardOpenRecordTarget` constructs `targetPath + "#" + headingText`. After numbering it could open `record#2.1.1 Notes`, while the record still contains `## Notes`. Fix this and the cabinet fallback links together. For generated record-title rows, open the record itself rather than assuming a matching H1 exists; projection already removes redundant H1s. [P1], [P2], [C1]

For an identified v2 heading, remove **one known generated prefix** to recover the original title. Keep raw heading text, display title, number, and source destination separate. Do not pass a stripped display title into Reading-view heading matching. Preserve source ancestry when duplicate titles need it; fall back to opening the source note with an explanatory result rather than inventing a precise fragment.

Four-digit counters need explicit handling: prose's ownership regex currently permits only one to three digits per component. The generated-token parser must round-trip supported renderer output rather than silently losing styling and source navigation at `1000.`. This can be track-specific without changing authored prose's grammar.

Copied record self-links should keep their existing source-directed policy. Do not renumber their fragments globally: their destination headings remain unmodified. [C1]

### Inbound links are the principal reliability cost

Obsidian heading links encode heading text and can encode nested heading paths. Its documented automatic link update concerns file renames, not a guarantee that external regeneration repairs changed heading text. Numbering therefore creates a link migration problem even when filenames stay fixed. [W1]

For links **to generated track headings**, derive an old-to-new fragment map from verified old bytes and the new semantic outline. Identify records by source route and child tracks by field/choice identity; use heading ancestry within each source for body sections. Never match an arbitrary `Notes` across records by title alone.

Repair unambiguous local and inbound wikilinks, Markdown links, and heading embeds, preserving aliases, encoding, and embed syntax. Reuse prose link parsing/rewriting where appropriate, but adapt its identity and ownership inputs; the existing inbound pipeline is prose-specific. [C10]

Apply projection and linking-file edits in one preimage-checked write plan. A source record containing a link back into a track is itself an input to rendering: fold its planned fragment change into the source snapshot before generating and signing. Avoid an independent second pass that immediately makes the new track stale. Respect the writer boundaries of other generated note species.

Do not guess ambiguous targets. For initial rollout, hold renumbering of the affected page and report the linking file and ambiguity; independent pages can refresh. Later source renames or deletions are separate content changes, but this migration should not knowingly introduce silent broken links.

Batch inbound targets into one vault scan when emitted heading fragments change, not one scan per track or a scan on every unchanged sync. This adds sync work, not capture-keystroke work. Real-vault performance still needs measurement.

Do not introduce block IDs on every projected heading by default. They add another identity contract and do not repair existing heading links. Source-note links already offer a better durable home for authored content. [W1]

## Alternatives and explicit requirement adjustments

| Approach | Assessment |
| --- | --- |
| CSS counters only | Numbers disappear from stored Markdown and diverge across consumers. Conflicts with stored-track rationale. Reject. |
| Run the prose formatter on tracks | Imports author-owned semantics and can remove literal numbers; creates a second writer around signed pages. Reject. |
| Number only child-track dividers | Flat and leaf pages get no benefit. Too narrow. |
| Number record titles and child-track dividers only | Best smaller alternative, but leaves an inconsistent heading outline. Prefer complete numbering unless examples prove too dense. |
| Album-wide inherited prefixes | Potentially useful for a book edition; awkward across multiple fields, duplicated records, and standalone subtracks. Reject for note files. |
| Permanent ordinals | Conflates position with identity and adds gaps or a separate order system. Reject. |
| Local numbers stored in Markdown, decorated in the UI | Best fit with prose and track ownership. Recommend. |

Explicit clarifications/adjustments:

- **“Sections” includes real projected body headings**, not only record titles or choice dividers.
- **Numbers restart in each file**, including subtracks.
- **“Like prose” means spelling, hierarchy, and typography, not prose's source-number ownership.** Literal numbers survive.
- **Link repair, source navigation, and signed-file migration are acceptance requirements**, not optional polish.
- **No new numbering setting initially.** Generated frontmatter is not a user configuration interface.
- **Do not silently extend scope to album hubs, source records, breadcrumbs, rails, or all PDF editions.** The request concerns generated note files.

Normal track PDF editions use independent source-backed projection and density choices; `-M` is described as printing the stored page as written. Verify that the stored-page path preserves written numbers exactly once and that normal editions remain unaffected. A later normal-edition feature should reuse the pure helper with an explicit edition-local outline. Do not assume byte parity or enable Pandoc numbering indiscriminately: the note snapshot profile currently tests that it omits `--number-sections`. [C8], [C11]

## Verification and delivery

This is source research, not an implemented or benchmarked prototype. I did not run the product test suite or inspect production-vault inbound links. Examples come from checked-in fixtures.

| Area | Acceptance checks |
| --- | --- |
| Outline | Flat track, leaf subtrack, direct records plus children, multiple nesting levels, visible empty section, entirely empty track. Use both chapter fixtures above. |
| Ordering/cache | Same source record in multiple ancestors gets different correct local numbers. Insert/delete/reorder updates relevant branches only. No numbered bytes leak from the cache. |
| Parser | ATX, Setext, skipped ranks, empty headings, fences, indented code, math, comments, HTML, callouts, lists, and footnotes. Sources remain byte-identical. |
| Literal content | Decimal titles, manual numbering, escaped dots, emoji, inline formatting, duplicate headings, and counters beyond 999. Remove exactly one generated prefix for source navigation. |
| Depth | Logical numbering beyond H6 stays coherent in bold fallback; no invalid hashes, zero components, or counter truncation. Native Outline limits remain explicit. |
| Ownership | Valid v1 becomes stale; edited v1 stays edited; v2 current/stale states work; unknown versions hold; orphans recognize legacy signatures. Second sync is byte-identical. |
| Links | Source opening, cabinet reveal, duplicate-heading ancestry, aliases, embeds, encoded Markdown fragments, ambiguity, and before-image drift. No wrong-record matches. |
| Appearance | Reading/Live Preview, narrow/wide, light/dark/forced colors, zoom, wrapping titles, folding, plugin unavailable, and mixed old/new pages. Preserve accessible text and heading IDs. |
| Export | Stored-page output numbers once; normal edition is tested independently without an accidental second numbering pass. |
| Cost | Many nested tracks; one body classification per cache key; one inbound scan per changed batch; no capture path work. |

Deliver bob-cli generation/sync and bob-plugins navigation/presentation as a compatible feature. Do not ship numbered bytes before source opening is fixed. Existing release-train and plugin deployment rules apply; do not edit Cargo versions or changelog manually, and mark actual CLI/JSON contract breaks according to repository policy.

## Source ledger

Local snapshots: bob-cli `2e94f00f7d4024cb22373bd3244a1f29eb4d0ded`; bob-plugins `cf7e183e662b28588e961851f6e964681c4f119b`. These links identify inspected checkout content; repository files were not fetched through the web.

- **C1:** [Track renderer](https://github.com/bobs-org/bob-cli/blob/2e94f00f7d4024cb22373bd3244a1f29eb4d0ded/src/native/albums/track_render.rs): cache and rendering; `heading_at` around 487; body projection around 817; self-links around 967; signature classification around 1079–1127.
- **C2:** [Membership and ordering](https://github.com/bobs-org/bob-cli/blob/2e94f00f7d4024cb22373bd3244a1f29eb4d0ded/src/native/albums/tracks.rs).
- **C3:** [Track sync planning](https://github.com/bobs-org/bob-cli/blob/2e94f00f7d4024cb22373bd3244a1f29eb4d0ded/src/native/albums/tracks_sync.rs).
- **C4:** [Parent fixture](https://github.com/bobs-org/bob-cli/blob/2e94f00f7d4024cb22373bd3244a1f29eb4d0ded/tests/fixtures/albums/tracks/chapter-what.golden.md) and [subtrack fixture](https://github.com/bobs-org/bob-cli/blob/2e94f00f7d4024cb22373bd3244a1f29eb4d0ded/tests/fixtures/albums/tracks/chapter-macros.golden.md).
- **C5:** [Prose specification](https://github.com/bobs-org/bob-cli/blob/2e94f00f7d4024cb22373bd3244a1f29eb4d0ded/docs/prose.md): N1–N9, links, plugin behavior.
- **C6:** [Prose numbering](https://github.com/bobs-org/bob-cli/blob/2e94f00f7d4024cb22373bd3244a1f29eb4d0ded/src/native/prose/sections.rs).
- **C7:** [Prose classifier](https://github.com/bobs-org/bob-cli/blob/2e94f00f7d4024cb22373bd3244a1f29eb4d0ded/src/native/prose/scan.rs).
- **C8:** [Album/track PDF projection](https://github.com/bobs-org/bob-cli/blob/2e94f00f7d4024cb22373bd3244a1f29eb4d0ded/src/native/highlights_ref/note_snapshot/album_projection.rs).
- **C9:** [Album sync compatibility tests](https://github.com/bobs-org/bob-cli/blob/2e94f00f7d4024cb22373bd3244a1f29eb4d0ded/tests/cli/albums_sync.rs).
- **C10:** [Prose inbound-link pipeline](https://github.com/bobs-org/bob-cli/blob/2e94f00f7d4024cb22373bd3244a1f29eb4d0ded/src/native/prose/inbound.rs).
- **C11:** [Note snapshot profile](https://github.com/bobs-org/bob-cli/blob/2e94f00f7d4024cb22373bd3244a1f29eb4d0ded/src/native/highlights_ref/note_snapshot/profile.rs): no-number-sections assertion around 843.
- **P1:** [Track heading-row model](https://github.com/bobs-org/bob-plugins/blob/cf7e183e662b28588e961851f6e964681c4f119b/plugins/bob-ledger-tools/src/249ze-track-card-model.js), `trackCardMemberRows` around 892; [Records cabinet](https://github.com/bobs-org/bob-plugins/blob/cf7e183e662b28588e961851f6e964681c4f119b/plugins/bob-ledger-tools/src/241te-plugin-cabinet-track-records.js).
- **P2:** [Track source navigation](https://github.com/bobs-org/bob-plugins/blob/cf7e183e662b28588e961851f6e964681c4f119b/plugins/bob-ledger-tools/src/249zg-track-card-ux.js), `trackCardOpenRecordTarget` and its link around 141.
- **P3:** [Prose decoration](https://github.com/bobs-org/bob-plugins/blob/cf7e183e662b28588e961851f6e964681c4f119b/plugins/bob-articles/src/025-article-look.js); [prose CSS](https://github.com/bobs-org/bob-plugins/blob/cf7e183e662b28588e961851f6e964681c4f119b/plugins/bob-articles/styles.css).
- **P4:** [Track Card contract](https://github.com/bobs-org/bob-plugins/blob/cf7e183e662b28588e961851f6e964681c4f119b/docs/track-card.md).
- **W1:** [Obsidian: Internal links](https://obsidian.md/help/links), checked 2026-12-06: heading text, nested paths, file-rename updates, and block references.
- **W2:** [W3C WAI: Headings](https://www.w3.org/WAI/tutorials/page-structure/headings/), checked 2026-12-06: semantic hierarchy and navigation.

## Recommended solution

**Implement file-local hierarchical numbering in `bob albums sync`, covering generated record titles, subtrack dividers, and real projected body headings.** Restart every file at `1.`, retain reading order, preserve literal source numbers, and reuse prose's restrained number styling without replacing track identity or layout.

Use a small shared numbering primitive and source-aware heading projection, a v2 generation contract that still recognizes valid v1 ownership, coordinated source-navigation fixes, and conservative inbound-link repair. Numbers remain presentation; source routes remain identity. Ship these behaviors together with migration and visual acceptance tests. This yields an intuitive, attractive outline without turning generated tracks into another editable numbering system.
