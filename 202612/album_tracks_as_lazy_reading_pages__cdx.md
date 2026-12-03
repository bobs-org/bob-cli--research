# Album tracks: durable pages for reading records together

Independent design research by **cdx**, 2026-12-03.

## Recommendation at a glance

**Build album tracks as generated, addressable reading pages over canonical record notes.** Keep the requested `<album>/tracks/<field>/<value>.md` shape for ordinary keys, and store a real H2 plus a lightweight source reference for every matching record. Bob Ledger Tools should load and render those records as the reader approaches them. Do not copy their prose into the track files.

The idea is good. Albums currently answer “what items do I have?” and individual records answer “what do I know about this item?” Tracks add “let me read these related items together.” That is particularly valuable for the SASE Blog Zettel album: reading all the pieces in one section is a different activity from looking at its index or walking individual files.

The important boundary is that a track is a **derived reading surface**, not another record, another place to author the same content, a task home, or a new schema. Its meaning is exactly one declared choice in one album field. I recommend retaining every declared choice, including empty ones, while making the default UI quiet about empty tracks.

The principal requirement adjustment is explicit: **the whole record is rendered, not duplicated into the generated Markdown**. This gives up a fully expanded plain-Markdown fallback in exchange for freshness, bounded initial work, and one authoritative editing location. Without the track renderer, the file remains an intelligible list of record headings and source links. If fully expanded content without Bob is a hard requirement, that changes the recommendation; native embeds are the next-best option, subject to a measured performance trial.

## What I investigated

I read the task through a read-only Bob query against `bob.md`. The task is `Album Tracks`, block `^album-tracks`, and its four requirements are:

1. Every album field with fixed values yields `<album>/tracks/<field>/<value>.md` files.
2. Track files render fast and lazily.
3. Add an Album Tracks glossary strand.
4. Each matching record gets an H2, with the entire record rendered beneath it and its Markdown sections shifted into that hierarchy.

I independently inspected bob-cli, the linked bob-plugins checkout, the live album report, the album/record glossary, the decisions roster and relevant decisions, and primary Obsidian/browser documentation. I did not consult any other report or findings from this research swarm.

Source baseline: bob-cli `768d7412962c2e29a2cdf04c804d5d480a79a357`; bob-plugins `e8ec152db39e374912ff76c352bde110c71cc552`. The installed CLI used for the live inventory reported `bob 0.6.0`; its build was not independently mapped to either source revision. No vault or product changes were made. This is a design investigation, not an Obsidian performance benchmark or a renderer prototype.

### The actual scale and use cases

The read-only `bob albums list -f json` result produced this inventory:

| Album | Records | Declared tracks | Nonempty tracks | Choice memberships reported |
|---|---:|---:|---:|---:|
| Adventures | 28 | 21 | 18 | 112 |
| Restaurants (`eat`) | 107 | 12 | 12 | 214 |
| Movies | 13 | 6 | 3 | 14 |
| Podcasts | 15 | 3 | 2 | 15 |
| SASE Blog Zettel | 45 | 22 | 16 | 90 |
| Subscriptions | 28 | 10 | 8 | 84 |
| TV | 23 | 8 | 1 | 23 |
| **Total** | **259** | **82** | **60** | **552** |

“Tracks” here is the sum of declared values across fields whose report kind is `choices`. Memberships are the sum of existing `fields[].choices[].count`, not a new validation pass. That count function deliberately includes raw matches even in invalid records, so these figures are a sizing observation rather than a guarantee of future strict track membership.

Three concrete implications:

- `adventures.slot` already has `list: true`. Multiple membership is a release requirement, not an exotic future case.
- The largest observed choice group is `eat.status=liked`, with 88 records. The SASE Blog Zettel album has 45 seed records and 16 declared section choices. Both long collection reading and short coherent sections need to feel good.
- Generating all declared choices creates only 82 pages today, including 22 empty ones. There is no present evidence that file count alone justifies surprising users with pages that exist only after first use. Copying record bodies, however, would represent 552 record occurrences across those pages and multiply edit churn.

The field named `category` is not inherently eligible: podcasts and subscriptions currently use text categories, while Restaurants uses fixed choices. Eligibility must follow the schema, not the field name or currently observed values.

## Assessment of the idea and alternatives

Tracks are useful when records have enough prose to read in sequence. They are less valuable for a collection whose records are mainly a few facts. Keep the existing Records index as the compact browsing surface; offer tracks as the reading destination. Do not replace all album browsing with long pages.

| Approach | Strength | Main cost | Assessment |
|---|---|---|---|
| Copy each record’s full Markdown into every track | Easy to inspect as text; ordinary static-document export | Stale copies, repeated search hits and task syntax, rewritten links, synchronization churn, ambiguous edits | Reject as the live representation; acceptable only for an explicit export snapshot |
| H2 plus native `![[record]]` embeds | Small files; core Obsidian transclusion; source remains authoritative | Whole-note chrome and heading treatment need work; no verified guarantee of lazy body parsing; nested embeds can amplify cost | Strong low-cost candidate to benchmark, but insufficient evidence to promise the requested speed |
| H2 plus Bob-controlled lazy record slots | Exact reading layout, source-aware rendering, controllable body reads, familiar real files | Custom renderer; link-only fallback; must explicitly handle Find, lifecycle, and render context | **Recommended** |
| A virtual filter panel with no track files | Least generated-file maintenance | Weakens the requested file identity, normal note links, Source view, and navigation | Useful later for ad hoc intersections; not the primary feature |
| A general database/query-view system | Broad flexibility | Far larger design and maintenance burden; hides a simple feature inside configuration | Do not build for this request |

Native Obsidian embeds display linked content and update when the source changes; they also support heading and block targets. That establishes native transclusion as a credible fallback, but the documentation does not establish a performance budget for dozens of whole-note embeds. [Obsidian embed documentation](https://obsidian.md/help/embeds).

**Do not assume that hiding embeds makes them lazy.** A postprocessor that hides an already-rendered embed can save paint while still paying for body reads, Markdown parsing, nested processors, and attachment work. A short instrumented native-embed experiment should precede committing to a larger renderer, but the production decision must be based on those costs, not a visually blank offscreen region.

## Explicit requirement adjustments

| Requested or implicit behavior | Recommended interpretation/change | Reason |
|---|---|---|
| Every fixed value creates a file | Keep all declared `choices`, including empty choices; reconcile through Bob’s existing write/sync lifecycle | Stable links and predictable availability; no write triggered just by opening a view |
| `<value>.md` | Use the stored value, never its display label; encode unsafe values deterministically | Existing choice keys are not restricted to safe filenames |
| Entire record under H2 | Render schema facts and all authored body content; replace YAML/title/walk chrome with a concise source-aware header | Avoid repeating full note furniture dozens of times while preserving information |
| Full content “in” track files | Store source references; render saved source content on demand | Prevent duplicated authoring, stale body snapshots, and unnecessary Git writes |
| “Leveled up” sections | Nest sections deeper: usual source H2 → displayed H3, preserving relative hierarchy | The record H2 is the parent; promotion toward H1 would break the page structure |
| Unspecified editing | Track content is read-only; open/edit the source explicitly | Avoid wrong-note writes and confusing cross-track edits |
| Unspecified malformed membership | Display a diagnostic, never invent a choice or an empty collection from unreadable input | Reliability needs a distinction between no matches and unavailable evidence |
| Glossary addition | Include the proposed definition below; publish it when the behavior ships | Avoid documenting an unimplemented contract as current behavior |

The custom-renderer dependency, read-only presentation, and heading/search limitations below are real tradeoffs. They should be accepted as part of design approval, not discovered during implementation.

## Product experience

### A continuous reading page

The page should look like the album’s collection opened to one chapter. Use the existing album accent, typography, emoji, and link behavior. Avoid a dashboard of independently boxed cards.

```text
Restaurants  ›  Status                         Album ↗

💚 Liked
88 restaurants

Status:   To try 12    [Liked 88]    Not liked 7
Jump to restaurant…                 Collapse all
────────────────────────────────────────────────────

▾ Ambeli Greek Taverna                       Open ↗
  Category  Dinner & drinks     Location  Cranford
  Visited   Nov 12

  Notes
  The full source notes appear here, with their
  paragraphs, lists, pictures, and nested sections.

────────────────────────────────────────────────────

▾ Ani Ramen House                            Open ↗
  …
```

This is a layout sketch using illustrative record details, not a screenshot or a claim about the contents of those records.

One page title, one small explanatory count, one sequence of H2 record titles, and one scrolling surface. The section title is a source link; a separate disclosure control folds the body. `Open` should have the accessible name “Open record: <title>.” Use ordinary Obsidian modifier behavior for a new tab or split. Do not make the same click both navigate and collapse.

Each record starts with a compact facts region in schema order. Short choices can use the existing chips, but long text such as a zettel’s `claim` needs a full-width paragraph. Do not silently truncate it. Body text uses the normal note measure, around 65–75 characters when space permits. Separate records by whitespace and a subtle rule, not heavy borders or repeated large icons. Optional and loose properties may sit behind a familiar disclosure, with every source property still inspectable.

At 375 px, header controls wrap, facts become one column, and source actions stay reachable without hover. Use text as well as color for state, visible focus, theme variables, and reduced-motion handling. Native buttons with `aria-expanded`, Enter, and Space are the appropriate disclosure model. [WAI disclosure pattern](https://www.w3.org/WAI/ARIA/apg/patterns/disclosure/).

### Discovery without changing established gestures

- Add an explicit **Read track** action to choice-group headings in the Records presentation, where the index already groups by that field.
- Offer all eligible fields and values in a small **Tracks** destination/picker from the album header. Use field order, then choice declaration order; show nonempty choices first only as a visibility treatment, not a new persisted ordering. A “Show empty” control reveals empty choices in their declared positions.
- Preserve existing owner-card group-chip behavior: it currently jumps to the album group. Do not silently repurpose that gesture to open a different file.
- Preserve schema choice-chip editing. Put **Read track** in the field’s existing actions or a distinct link; do not make editing and navigation compete for the same click.
- Start with visible previous/next track controls and a local title-jump control. Reusing `[n`/`]n` or `[N`/`]N` needs an explicit navigation contract and tests; opening a track must not rewrite or override a source record’s album walk.

Tracks should not introduce a new cabinet position or alter existing cabinet keyboard numbers merely to become discoverable. If a later design adds a Tracks cabinet, that is a separate layout decision.

### Useful empty and failure states

An empty declared track says “No restaurants marked Not liked” and links back to the album. It does not look broken. A missing source says “This record is unavailable” with the source path and retry/open actions. A stale membership list says it needs an album refresh and offers the existing sync workflow. An invalid schema shows the actual diagnostic rather than zero items. A retired choice says that the value is no longer declared and keeps a way back to the album.

Preserve the last successful content during refresh. Apply title and membership reordering at a safe boundary; keep the reader anchored to the current source record. If an external edit removes the record being read, show a brief “No longer in this track” state and reconcile when the reader refreshes or leaves that section. Do not silently move the viewport to another record.

## Data and file contract

### Identity and membership

Identity is the tuple **(album identity, field key, exact stored choice value)**. Labels and emoji are presentation. A label change never renames a track. Two fields both containing `active` produce separate tracks.

Eligible fields are schema `FieldKind::Choices`, both scalar and list-valued. Scalar membership is exact equality. List membership includes each distinct valid stored choice once; repeated identical list entries never duplicate a record section. Keep membership separate from index grouping: tracks overlap, whereas the existing grouping logic tries to put each record in one bucket.

Use schema validation to distinguish malformed shapes. A list supplied for a scalar field is not a silent match. For a correctly shaped list containing both valid and undeclared strings, include valid members once and report the unknown members as diagnostics; do not hide a valid `morning` match because a sibling token is misspelled. The record may have an invalid unrelated property and still belong to its valid status track. Missing/null/unknown target values create findings, not automatically invented value files. No synthetic “missing” track in v1.

Use one pure membership projector for reports, files, counts, and tests. Do not use today’s raw schema-impact counts as track membership without resolving the invalid-shape differences. Do not port the semantic filter independently into JavaScript.

For order, filter the album’s canonical record walk sequence to the matching members. That preserves `walk_by` when present and otherwise uses the existing title-then-path order. The compact index can have `index_by` subgroups and a different presentation order; document that distinction instead of quietly making track order depend on a group crossing the 12-record threshold. No manually persisted per-track sequence in the first release.

### A small generated file

Illustrative proposed format, not an existing command/schema contract:

````markdown
---
parent: "[[eat]]"
type: "[[album_track]]"
title: "Liked · Restaurants"
track:
  version: 1
  field: status
  value: liked
---

<!-- bob-owned album track; edit the linked record notes -->

## [[eat/ambeli_greek_taverna|Ambeli Greek Taverna]]

```bob-track-record
source: eat/ambeli_greek_taverna.md
```

## [[eat/ani_ramen_house|Ani Ramen House]]

```bob-track-record
source: eat/ani_ramen_house.md
```
````

The native H2 links keep Source view, normal navigation, and the top-level Outline useful without any custom renderer. The fence has exactly one job: render this canonical record in a track context. It is not a general query language. Each source must be an immediate record in the owning album’s folder; validate identity before loading it. Do not allow the generated slot to recursively target tracks or arbitrary filesystem paths.

All generated content is Bob-owned. Detect manual changes and refuse to overwrite them, naming the file and a recovery action. Do not assume a file at the expected path belongs to Bob. A title or membership change can update a small wrapper; a paragraph edit should update **zero track files**.

Use complete vault-relative source paths. Quoting and Markdown escaping must be separate from filename encoding. Do not derive identity from the rendered H2, whose title can change or be duplicated. Internal UI selection/scroll state is keyed by source path; duplicate titles get a quiet distinguishing path. Stable shareable sub-record anchors are optional follow-up scope, not an excuse to mint IDs on every source record now.

### Paths and lifecycle

The current schema accepts arbitrary nonempty string choice keys. Literal concatenation can therefore encounter `/`, `..`, control characters, case collisions, reserved device names, normalization collisions, or overlong components. Use readable existing lowercase tokens when portable; otherwise derive a bounded safe slug plus a digest of the exact value, checking collisions against full identities. Never silently lower-case the stored value. Persist the exact identity in frontmatter so a path is not the only evidence of what it means.

Check all path components, existing files and directories, symlinks, and case-insensitive collisions before applying a transaction. Fail visibly on an unowned occupant. A codec/version change requires a migration strategy; it must not randomly rename pages on the next sync.

Lifecycle rules:

- New declared choice: create its wrapper, even if empty.
- Record added, removed, renamed, or reclassified: update only affected membership wrappers from a coherent snapshot.
- Record body-only edit: invalidate the displayed body; no wrapper write.
- Choice display-label/emoji edit: preserve path and identity; refresh presentation.
- Choice key or field key changed manually: treat it as a new identity unless an explicit future rename operation provides a migration. Do not infer a rename from similar labels.
- Removed field/value: retain an owned retired page with a clear notice and album link. Do not automatically delete a possibly bookmarked file. Garbage collection can be an explicit later operation.
- Invalid/incomplete album input: preserve generated pages and report that they could not be reconciled. Never use partial discovery as proof that records vanished.

A track is a distinct generated note kind, not `[[record]]`. The parent remains the album as requested by the vault’s parent convention. Update the album-child classifier so this legitimate nested child is not flagged for moving into the immediate record folder.

## Reliable lazy rendering

### Separate membership, content, and rendering revisions

There are three different change domains:

1. **Membership revision:** album schema, relevant record values, title/path/order, and folder membership.
2. **Content revision:** actual record bytes, including authored body and properties.
3. **Presentation revision:** renderer/theme/heading-projection version and dependencies such as resolved attachments.

The existing semantic record fingerprint explicitly ignores body bytes. It is suitable for guarded property edits, not for a track body cache. Observe saved-source modifications and invalidate by content generation/hash; keep that independent from membership regeneration. Track readers display saved content, not a speculative mixture of unsaved editor buffers.

### Work that happens on open and on scroll

Read the small wrapper and establish its H2 structure first. Schedule record-body reads only for visible and near-visible sections, using the pane’s scroll container as the observer root and roughly one viewport of lookahead. Use a small shared work queue, initially one render at a time, with deduplicated reads for the same source across panes. Hidden editor surfaces and background panes must not start a second set of body renders.

Intersection Observer provides asynchronous intersection notifications and supports an ancestor scroll root and prefetch margins. It is an appropriate scheduling trigger; it does not itself limit parsing work or make a large Markdown render preemptible. [MDN Intersection Observer](https://developer.mozilla.org/en-US/docs/Web/API/Intersection_Observer_API).

Give each mounted record a lifecycle-owned component. Dispose render children, observers, subscriptions, and delayed callbacks on close/replacement; ignore completions from older generations. Share cached source bytes or parsed facts, not a live DOM subtree between two panes. Obsidian specifically documents the leak risk of unattached rendering components and recommends attaching them to a component whose lifetime matches the view. [Obsidian lifecycle guide](https://docs.obsidian.md/plugins/guides/lifecycle-management).

Use height estimates for unloaded sections, then remember measured heights. Preserve a source-keyed scroll anchor while content arrives. Avoid loaders that continually animate down the page. A large individual record is a separate problem: a queue around one monolithic render cannot prevent its long task. Include long-record and heavy-attachment fixtures before promising a latency budget.

For v1 I favor lazy-once hydration within an open page, with bounded shared caches and full disposal when the page closes. Do not immediately add aggressive unmount/remount virtualization that breaks text selection and accessibility. This means total DOM can grow with all content actually visited; it is **not** a constant-memory guarantee. Measure a full traverse and a return traversal. If the agreed stress fixture exceeds the memory budget, add careful offscreen eviction with measured placeholders, retaining focused/selected sections, before claiming that scale is supported.

`content-visibility: auto` can reduce layout/paint cost of already-created offscreen sections while retaining DOM and accessibility-tree content. It does not eliminate source reads or Markdown processing; it is complementary, not the lazy-loading architecture. [MDN content-visibility](https://developer.mozilla.org/en-US/docs/Web/CSS/content-visibility).

### Render source Markdown in its own context

Use Obsidian’s Markdown renderer with the **record’s path** as source context. Rendering all snippets as if authored at `eat/tracks/status/liked.md` risks changing relative attachments and same-note references. Verify wikilinks, Markdown relative paths, heading links, block links, and hover previews in the actual app; an API parameter alone is not proof that every postprocessor respects it.

Remove only recognized frontmatter, a recognized Bob-owned walk line, and a provably redundant leading title from the displayed projection. Never strip arbitrary leading prose. Show the record’s facts separately using the existing schema-aware formatting. Keep differing authored H1s and all authored sections.

Transform heading semantics in the rendered projection or a Markdown-aware token pass, not by globally replacing `#` in source text. Preserve fenced examples, Setext headings, callouts, lists, code, and inline formatting. Choose one offset for the record’s body so its shallowest surviving heading is at least H3; keep relative depth. Ordinary source H2 becomes H3. For depth beyond H6, retain heading semantics with `role=heading` and the calculated `aria-level`, and test assistive behavior rather than flattening silently. Keep IDs unique within the rendered page; links to original heading/block targets should open the original record unless an explicit local navigation adapter exists.

Record previews must carry an explicit read-only embedded context. Full Record Cards, navigation rails, task mutations, and executable Bob command controls must not initialize against the track file. Disable checkboxes and route editing to the source. Ordinary safe Markdown remains readable. Unsupported interactive plugin blocks should retain their source representation or a clear “Open source to use this block” affordance; do not claim perfect compatibility with every third-party renderer.

Prevent recursive record/track transclusion with a render ancestry/depth guard, and bound nested attachment/embed work. A self-embedding record must leave a useful source link rather than an endless render queue.

### Native Find, Outline, export, and fallback

This is the custom-renderer option’s weakest area and must be visible in the acceptance criteria:

- The stored H2 record titles can populate native Outline. Dynamically inserted inner headings are not automatically part of Obsidian’s file metadata/Outline.
- Do not promise that native Find searches transcluded body text. In an editor-based view it may search the wrapper source, even after all visible DOM is hydrated.
- Provide title jump from the full lightweight membership list. A later **Search this track** can scan canonical source text and jump by source path without rendering every body. Ordinary vault search remains available against canonical records.
- Printing/PDF export must either explicitly materialize every member in a dedicated export flow and wait for completion, or clearly report unsupported full-track export. A screen-lazy page must not silently produce a partial PDF.
- With Bob’s renderer unavailable, Source mode or another Markdown reader shows headings, clickable record links, and transparent slot instructions. It does not display full record bodies. Native Obsidian embed fallback would need a separate design; do not store eager `![[...]]` copies alongside the slots and accidentally defeat laziness.

For the first release, promise full reading in supported Obsidian Reading and Live Preview contexts, title navigation, source opening, and an honest link fallback. Do not advertise full-text track Find or PDF export before their specific implementations are tested.

## Integration findings that change the engineering approach

| Existing component | Evidence | Consequence |
|---|---|---|
| Record catalog | `src/native/records/catalog.rs`, module contract and `RecordCatalog::folder` | Immediate Markdown members; frontmatter-only reads. Preserve this boundary. Nested track pages need not become records. |
| Group projection | `src/native/albums/grouping.rs`, `bucket_choice_members`, `group_value` | Multiple list choices cannot be represented by the existing one-bucket return value. Add a separate overlapping-membership projection. |
| Choice usage | `FolderIndex::field_usage` in `records/catalog.rs` | Raw matches deliberately include invalid record shapes; do not equate this with validated track counts. |
| Choice parsing | `src/native/records/schema.rs`, `parse_field_kind` choice mapping branch | Choice keys only need to be nonempty strings; safe path encoding is essential. |
| Record fingerprint | `src/native/records/fingerprint.rs`, module contract | Ignores body bytes and formatting; introduce content revision tracking for rendered bodies. |
| Album write composition | `src/native/albums/write.rs`, `overlay_folder_members`, `plan_album_write` | Use the staged postimages already present in a record transaction; do not re-scan per track. |
| Album synchronization | `src/native/albums/sync.rs`, combined sync plan | Extend existing guarded sync and nightly integration, including dry-run diffs and completeness checks. |
| Album report | `src/native/albums/report.rs` | Add lightweight track descriptors/capabilities; do not insert full record Markdown into `albums list`. |
| Album ancestry lint | `src/native/albums/registry.rs`, `add_child_reparent_findings` | Today every album-parented nested track would trigger a move-to-folder diagnostic. Recognize the generated track kind explicitly. |
| Shared plugin service | `241m-plugin-album-data-service.js` | Reuse generation checks, one in-flight refresh, cached-state retention, and subscriptions. |
| Metadata event membership | `241l-plugin-album-data.js`, `albumIsMember` | Parent-linked generated tracks can be mistaken for record changes; prevent generated-write → sync → generated-write feedback. |
| Cabinet rendering | `240wj-plugin-cabinet-catalog-body.js`, `240wl-plugin-cabinet-stack.js` | Existing lifecycle and hidden-view deferral patterns help, but track bodies need source-specific link handling and independent component ownership. |
| Record identity and appearance | `242ia-plugin-record-sheet-identity.js`; `docs/reference/plugins/record-card.md` | Reuse formatting and visual language; do not mount a whole standalone title/rail/editor for each embedded record. |

Plugin paths above are relative to `bob-plugins/plugins/bob-ledger-tools/src/`. CLI paths are relative to bob-cli. Current user-facing album behavior is documented in `docs/records.md` and `docs/reference/plugins/albums.md` at the source baseline.

### Writer and API boundaries

Use the existing album/record writer lifecycle: locks, coherent snapshots, expected preimages, scoped changes, and sync outcomes. Compose affected track wrapper edits in record create/update/capture and schema update transactions, and reconcile external edits in `albums sync`. Do not block saving a canonical record forever because a derived wrapper was manually damaged: surface the damaged track and retain its bytes; define and test a degraded-success outcome for that derived-view failure. This is a deliberate softer failure boundary than the existing critical album-index write path, and needs explicit implementation design.

The membership projector should run once per affected album over cached/staged metadata, distributing matches into buckets in approximately `O(records × eligible fields + memberships)`, plus deterministic sorting/output. Do not multiply full folder scans or body reads by the number of tracks. Existing capture latency decisions still apply: show before/after capture benchmarks and algorithmic counter tests for any writer/preview integration.

If a scoped track read endpoint is needed, give it a typed versioned descriptor/membership result. The exact command spelling can follow the CLI design rules later. Do not turn `capture-targets` into a track-body endpoint or require a subprocess for every section scrolled into view. Bob owns membership and file generation; the plugin may read canonical Markdown for presentation through the vault API.

Separate outcomes: source saved, derived pages current/stale/damaged, publication pending/failed. A post-sync failure must not cause a retry to repeat the original record mutation. An ordinary render, scroll, fold, or peek writes no vault bytes.

### Governing decisions

- `decisions:cabinets-absorb-catalogs-at-render-time`: existing stored catalogs remain intact and fail open. Tracks are additive destinations, not justification to replace the Records callout with a hidden-only report view.
- `decisions:capture-keystrokes-have-latency-budgets`: no new per-keystroke vault/body scan, no wholesale cache deletion, and measured capture-lane regressions gate integration.
- `decisions:mac-capture-is-a-thin-client`: any capture consequences remain in bob-cli; this feature does not need a second membership/grammar implementation in Swift.
- `decisions:q-and-ctrl-bracket-mirror-esc`: any new track picker follows existing close behavior and text-entry exceptions.
- `decisions:tree-notes-walk-sibling-rings`: it governs the named tree-note families, not tracks directly. Its consistency is useful precedent, but extending its key behavior to a new kind requires an explicit design, not an assumed mandate.

## Acceptance evidence and implementation scope

A valuable first delivery contains the all-choice projector, safe generated wrappers, existing-writer integration, the lazy reader, album entry points, source editing, diagnostics, and the requested glossary definition. It does not need arbitrary Boolean filter combinations, custom track ordering, a new capture sigil, a new record kind with its own editable schema, or a standalone plugin.

Before committing to the renderer approach, run a small native-embed versus controlled-slot spike in an isolated test vault. Compare a two-record prose track, the 88-record shape, and a deliberately heavy 1,000-record fixture. Inspect source reads, renderer calls, main-thread long tasks, active components, memory after full traversal, and cleanup after repeated open/close. No private record bodies are needed in performance fixtures.

Proposed initial performance targets, **not measured results**:

- Warm header and first useful content within 150 ms on the reference Mac for representative prose; cold open within 400 ms for the agreed fixture.
- Initial body reads/renders depend on the visible lookahead window, not total track size. Increasing record count 10× should not multiply initial body-render calls 10×.
- Zero hidden-pane body renders; no subprocess-per-record behavior; no long task caused by an eager all-record loop.
- Smooth sequential scrolling with no anchor loss. A single huge record is measured separately and does not get hidden inside an average.
- Closing panes returns component/subscription counts to baseline. Lazy-once memory growth after visiting all records is measured and reported honestly.
- Unchanged second sync writes zero files; a body-only source edit writes zero track files.

Correctness scenarios must include scalar and multi-choice membership, duplicate list values, invalid target shapes, unknown list entries, unrelated invalid fields, duplicate titles, missing files, renamed paths, label-only changes, deleted choices, unsafe/case-colliding filenames, preimage races, partial directory reads, user-edited wrappers, and interrupted writes.

Rendering scenarios must include ATX and Setext headings, differing H1s, H6 depth, literal `#` inside fences, links to same-note headings and blocks, relative attachments, tables, long code, images, nested embeds/cycles, and unsupported interactive blocks. Check that actions never mutate the wrapper or the wrong source.

Visual/app acceptance needs desktop Reading, Live Preview, two panes of the same track, light/dark themes, 375 px width, keyboard-only use, reduced motion, screen-reader headings/disclosures, plugin-disabled fallback, and native Outline/Find behavior as actually shipped. A static screenshot cannot establish lazy loading or source-write correctness.

I would use the SASE Blog Zettel `section` tracks as the qualitative reading test and Restaurants `liked` as the initial scale test. These exercise the strongest intended use and the largest current group without expanding product scope.

## Proposed glossary definition

For publication with the feature, following the SASE memory-write workflow:

> **Album Track** (plural: Album Tracks): A Bob-generated reading page for one declared choice value of one field in an Album Note’s record schema. It lives under the album’s `tracks/<field>/<value>.md` hierarchy, with portable encoding where required, and presents each matching Record Note beneath its own H2. A list-valued field can place a record in several tracks. Bob owns track membership and generated pages; the Obsidian reader loads saved record content on demand, and edits go to the original record. A track is neither a record, a task home, nor a second copy of authored prose.

This is proposed wording, not a published memory change. The implementation’s plan should carry the requested memory decision and publish the definition once behavior and terminology are settled.

## Recommended solution

**Proceed with album tracks as a focused reading feature.** Keep the user’s stable file hierarchy, fixed-choice scope, and one-H2-per-record structure. Generate small reference pages for all declared choices, including empty ones; render complete saved record content lazily in Bob Ledger Tools; make source provenance and editing obvious; and preserve ordinary record notes as the only authored truth.

Use the existing album card vocabulary to make the page quiet and readable: a restrained track header, schema facts that suit their content, full-width prose, clear source links, and one continuous scroll. Invest first in correct overlapping membership, safe paths, source-aware links, body invalidation, and lifecycle cleanup. Those details determine whether the attractive surface remains trustworthy.

The design choice to accept explicitly is the **link-only fallback outside the track renderer**, together with honest native Find/Outline/export limits. If that is acceptable, the controlled lazy-slot design is the strongest fit. If full transclusion with Bob disabled is essential, choose H2 plus native embeds after the performance spike, accepting its rendering constraints. I would not ship copied record bodies or a general database-view framework for this task.
