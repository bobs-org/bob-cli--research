# Album subtracks: stable identity, readable chapters

Independent research and design recommendation by **cdx**, 5 December 2026.

**Recommendation:** Build recursive choice hierarchies and generated subtree reading pages. Keep each track's existing stable `<album>/tracks/<field>/<choice>.md` address. Put the hierarchy in the schema, the Contents cabinet, breadcrumbs, and reading order. Do not make moving a section into a different chapter rename its file.

The feature is a good fit for the SASE Blog Zettel album. The principal risks are ambiguous rollup semantics, duplicated records in parent pages, broken links after reparenting, and existing plugin assumptions about headings. These are addressable. They are also substantial enough that “allow a parent and nest the folders” is not a sufficient specification.

![Proposed branch and child reading pages](album-subtracks-stable-identity-and-readable-chapters__cdx.png)

*Design concept, not an implemented screenshot. The branch's 45-record tally comes from the illustrative pilot below; placeholder body text demonstrates layout. The PNG is also preserved as `file:explicit:ce8f03d9db5619c4d0b8b769`; editable SVG source is preserved as `file:explicit:c21ab77d63edbf2f7dbad0b0`.*

## 1. What I inspected

I read the task `bob.md#^album-subtracks` through `bob query`, the live album report and the pilot's record assignments through read-only Bob interfaces, current CLI source and documentation, and the separately opened bob-plugins checkout. I consulted the decisions roster and the album/card glossary through audited memory reads. I independently checked primary external sources for hierarchy semantics, accessibility, Obsidian property limitations, and Markdown heading limits. I did not read or solicit any other researcher's findings or report.

The task asks for:

1. A choice to name another choice in the same field as its parent.
2. Subtracks stored under their parent track's directory.
3. Subtracks represented appropriately inside the parent's generated file.
4. A glossary entry for “Album Subtrack,” alias “subtrack.”
5. A first application to `sase_blog_zettel.section`.
6. Recursive nesting.

The live pilot has **66 records**, all currently `status: seed`, and **16 Section choices**. Both `walk_by` and `index_group_by` are `section`. The report exposes 22 existing track pages: six Status choices and sixteen Section choices. At inspection, 15 pages were current and seven stale; none were missing, edited, or orphaned. These are observations at research time, not permanent facts or evidence of a defect. Normal lazy refresh permits staleness. [L1–L3]

Current track behavior already supplies most of the foundation:

- Stable identity is album + field + choice key; labels are display text.
- `bob albums sync` alone writes complete stored Markdown projections.
- Exact choice membership selects records, including list-valued choices.
- Record H2s, source links, featured text, and sanitized bodies form a portable reading page.
- Generated-byte classification protects hand edits; refresh uses guarded transactions.
- Track Cards and cabinets frame those stored bytes without owning the data. [C1–C4, P1–P3]

The accepted constraints are **`decisions:album-tracks-are-stored-projections`** and **`decisions:cabinets-absorb-catalogs-at-render-time`**. They rule out making the plugin, embeds, or a query view the canonical content producer. This design preserves those decisions. The memory glossary describes current behavior; proposed changes below are not claims that the feature already exists.

## 2. Requirement adjustments I recommend

| Task requirement or omission | Recommended treatment | Reason |
|---|---|---|
| Nested physical filenames | **Change:** retain `<album>/tracks/<field>/<choice>.md` | Section moves should not break links, bookmarks, source references, or open tabs. |
| Example paths omit `<field>` | **Correct in every variant:** retain the field namespace | Different fields can have the same choice key. |
| “Rendered appropriately” inside the parent | **Define:** include all matching descendant record bodies once, organized by subsection; also include a navigable contents tree | A parent should be readable as a chapter, including outside Obsidian. |
| Any choice may have a parent | **Keep, with explicit constraints:** zero or one parent, same field, no cycles; parent remains a valid record value | This is an ordered forest, not an arbitrary graph. |
| Recursive hierarchy | **Keep at the data level; decouple from heading depth and visual indentation** | Markdown cannot express unbounded heading nesting, and a narrow pane cannot support unbounded indentation. |
| Counting and ordering unspecified | **Add:** direct versus subtree counts, set-union semantics, deterministic order | Summing child counts is wrong for overlapping list memberships. |
| Editing unspecified | **Add:** Parent selection in the existing Schema Card, previewed reparenting and Undo | YAML-only discovery would make a structural feature unnecessarily difficult. |
| Glossary request | **Keep as a proposed definition in this report** | Its final wording should reflect the implementation that is actually accepted and shipped. |

The largest deviation is deliberate: **I would not ship hierarchy-derived filenames.** If physical directories are a firm preference, the nested alternative in section 4 is viable, but it should be accepted with its migration cost rather than treated as a free implementation detail.

## 3. A small, precise data model

### One parent pointer per choice

Continue accepting the current scalar label form. Add an object form for a choice that needs metadata:

```yaml
record:
  fields:
    section:
      label: Section
      required: true
      values:
        what: "🧱 What is SASE?"
        memory:
          label: "🧠 Memory"
          parent: what
        memory_webs:
          label: "Memory webs"
          parent: memory
```

This is an illustrative schema excerpt, not a complete replacement album declaration. Records still store one stable value, for example `section: memory_webs`. They do not store ancestor arrays, slash-separated label paths, or rewritten parent values.

An absent parent means a root choice. The parent is an exact **key**, not a display label, filename, or wikilink. Roots can also use `{label: ...}` without `parent`; do not let equivalent forms cause semantic churn. Treat null, empty strings, lists, unknown object properties, and duplicate keys as explicit validation cases rather than guessing intent. An editor's “No parent” action removes the key.

Why this representation: metadata is next to the choice it describes, existing choices remain compact, and old CLI schema parsers reject object labels instead of silently ignoring hierarchy. The current parser requires every choice label to be a string, so this failure behavior is visible in the code. That is useful during rollout, though it still needs a compatibility test. A separate `parents:` mapping is less disruptive to the scalar parser but separates related facts and may be ignored by old readers. Recursive YAML objects are readable for small trees but entangle identity, order, and containment. [C5]

Internally, normalize both forms to a choice with `key`, `label`, optional `parent`, and declaration position. Derive child adjacency, ancestor chains, roots, depth, and preorder once per schema fingerprint. Validate parent references after parsing the entire field, so a parent can appear later in YAML. Use an iterative traversal with cycle detection; do not trust recursive input to be shallow.

Reject self-parenting, cycles of any length, a missing parent, a non-string parent, and cross-field references. An error should name a source key path and, for a cycle, the complete offending chain. Treat malformed hierarchy as invalid album schema and hold that album's generated writes and removals under the existing safety model. Do not “repair” a cycle by dropping an edge. Other healthy albums remain usable.

A choice with children can still receive records directly. This avoids forcing an artificial “General” choice and allows gradual refinement of an outline. Removing a choice with children must refuse even when it has zero directly assigned records; moving or removing children is an explicit prior operation.

### Direct membership and descendant membership are different facts

Let `D(c)` be the set of records whose validated field value is `c`, or whose validated list contains `c`. Let `S(c)` be `c` and all its descendants. Define the generated page's membership:

```text
R(c) = union of D(x) for every x in S(c)
direct_count(c) = |D(c)|
subtree_count(c) = |R(c)|
```

Preserve current field validation rules: a malformed target field contributes no membership, while an unrelated invalid field does not exclude an otherwise matching record. Preserve exact direct values for editing, capture, and schema usage checks. Ancestors are inferred only for browsing and projection; never stamp them onto records.

This separation has a useful precedent in SKOS: immediate hierarchical relationships and their transitive closure are modeled separately. Bob should borrow that distinction, while imposing its own stricter single-parent, acyclic rules; SKOS itself does not require a tree. [E1]

For single-valued Section, a record has one exact location. For list-valued fields, parents count the **union**, not the sum. Example: A and B are siblings; a record tagged with both belongs to each child page but occurs once on their parent's page. A record tagged with both ancestor and descendant also occurs once per generated page. Album record totals always count source records, never generated occurrences.

Preserve `fields[].choices[].count` as direct usage. A new track report should expose `direct_count` and `subtree_count` explicitly. Do not reuse a direct usage number for a subtree badge or for deletion safety. Status breakdown and latest-record date on a track use its unique projected set.

### Order must have one definition

Root choices and siblings retain their relative declaration order. Hierarchical display is depth-first preorder, even if a hand-authored child appears elsewhere in the YAML mapping. Parent-direct records come before children. Within one exact choice's bucket, preserve the current album walk's relative record order.

When `walk_by` selects a hierarchical single-value field, use this same preorder to visit exact record groups: parent-direct records, first child subtree, next child subtree. Missing/invalid assignments stay in the existing trailing needs group. The index can show a parent subtotal, but it must not duplicate child record rows under every ancestor. `walk_by` and `index_group_by` remain independent settings; hierarchy does not silently set either.

For list-valued fields, give each record one placement in a particular parent page: choose its deepest explicitly assigned choice inside that page's subtree, breaking equal-depth ties by preorder. Other matching sections show a short link to the already included record where useful. Child-page membership remains truthful even when a parent-page placement is elsewhere. This makes overlap deterministic without forcing users to invent a “primary tag.”

This placement rule is only presentation. It must not rewrite values or alter direct counts. In particular, a section's count can exceed the number of full bodies placed beneath its heading; label overlap with a cross-reference rather than pretending those records disappeared.

## 4. Filesystem design: stable addresses win

| Approach | Benefit | Cost | Verdict |
|---|---|---|---|
| Stable `<album>/tracks/<field>/<key>.md` | Existing links survive all reparenting; smallest migration | File explorer does not itself show the outline | **Recommend** |
| Nested `<album>/tracks/<field>/<ancestor…>/<key>.md` | Outline is visible in the file explorer | Every reparent can relocate a whole subtree and invalidate external links | Accept only if physical browsing is essential |
| Nested values such as `what/memory/webs` | Compact path-like input | Moves rename stored values; labels, membership, and structure become coupled | Reject |
| Arbitrary multi-parent graph | Supports intersecting classifications | No unique breadcrumb, path, sibling ring, or obvious body ordering | Reject for this feature |
| Parent is only an index of child links | Cheap and small | Cannot read a complete chapter without opening each child | Useful later as a deliberate overview mode, not the default |
| Plugin-only dynamic hierarchy | Fast visual experiment | Loses canonical portable pages and violates the stored-projection decision | Reject |

Keep note-level `parent: [[album]]` as it is today. That property belongs to the vault's ownership graph. Add a distinct generated `track_parent` link for the immediate choice parent when present, and a layout/version marker as needed. `album`, `track_field`, and `track_value` remain the identity. The track relationship should not accidentally change root attribution or teach generic note walkers that tracks own records.

A reparent changes schema, breadcrumbs, affected parent projections, and walk/contents order; it does not change source record values or filenames. Label and emoji edits also leave addresses intact. Existing stable keys are especially valuable in this album: `plan` is displayed as “Artifacts,” and `project` as “VCS.” A label-derived identity would already be misleading here. [L2]

If nested paths are chosen instead, retain the field segment and make the **full ancestor key chain** explicit. A parent page and its directory coexist (`section/what.md` and `section/what/memory.md`). Treat reparenting as a guarded migration: detect case/Unicode/path-length collisions, edited sources, existing destinations, symlinks, and dangling links; preflight the entire affected subtree; and never delete an old generated page merely because its new location is expected. Unedited legacy pages need a deliberate compatibility-link strategy, with one-hop redirects rather than growing chains. Aliases do not repair arbitrary old path-qualified links. That is a meaningful separate subsystem, and stable paths avoid needing it.

## 5. What the parent page should look like

The parent is a readable chapter. Its content comes directly from source records and the validated schema, **never by concatenating generated child files**. An edited or stale child page therefore cannot contaminate its parent's projection. The entire selected subtree is assembled afresh by the one writer.

At the top, keep the existing title-card language: album accent, choice identity, restrained typography, a short tally, and the familiar capture affordance. Add a breadcrumb through the choice ancestors. For the proposed pilot, the parent tally is:

> **45 zettels · 6 here, 39 in subtracks**

For list fields, use “45 distinct zettels · includes subtracks” when an additive breakdown would be false. A disclosure can reveal exact direct and overlapping membership counts.

Evolve the hierarchical track's Records cabinet into **Contents**, grouping record anchors under choices. Avoid introducing another competing giant tree beside a flat Records list. Show immediate children first; a branch disclosure reveals grandchildren. Separate a small disclosure button from the linked label: one expands, the other opens the child's track. Record rows scroll within the page; a secondary source link opens the authored record. On a branch, initially open the immediate contents; on a leaf, keep the existing compact closed-records behavior. Preserve fold state per pane and stable choice key, not by translated label or row number.

The underlying Markdown must store a readable contents list and all bodies. A mounted cabinet may absorb its owned contents region; uncertainty must restore the stored bytes. Do not remove source headings or hide a contents region merely because a plugin intends to mount later. This follows `decisions:cabinets-absorb-catalogs-at-render-time`.

### Heading depth is a real constraint

The current renderer makes every record an H2 and demotes its body below that. Several plugin consumers then assume **every H2 is a record**. Simply inserting a child-track H2 can make “Open source record” pick the wrong link. [C4, P2–P3]

I recommend two explicit layouts:

- **Leaf page:** retain today's H2-per-record document where possible.
- **Branch page:** use H2s for section buckets and H3s for record titles. A deeper bucket's H2 carries a relative breadcrumb, such as `Memory › Memory webs`, rather than growing to H7. Normalize body headings beneath the record; overflow becomes labeled bold paragraphs, following the existing renderer's flattening precedent.

The parent-direct bucket is “In this section” and appears only when it has content. A descendant bucket appears when it has a body or a cross-reference to show; empty descendants remain navigable in Contents with zero counts, without filling the chapter with blank headings. The stored contents tree preserves the exact recursive hierarchy even though document headings remain shallow.

This is an intentional distinction between hierarchical navigation and a legible linear document. CommonMark recognizes only one through six hashes as ATX headings. Unlimited semantic nesting cannot be represented by adding one hash forever. [E2]

Add writer-emitted section provenance: record identity and source heading mapping tied to generated section ranges. Plugin readers should consume that contract from the stored page, not infer a source from “first link after the nearest H2.” Version and validate the markers, escape values, and treat unknown markers as a reason to retain native rendering. Include stable anchors for repeated titles and labels. The final marker syntax is an engineering choice; the required behavior is unambiguous source navigation, not a specific comment spelling.

### Beauty comes from hierarchy that stays quiet

Use the existing album hue, not a new color for each depth. Use one thin guide and modest indentation in the Contents list. Keep body text at full reading width. Do not nest bordered cards or scroll containers inside one another.

Use human choice labels everywhere. A key appears in a tooltip or inspector when it helps disambiguate. Long ancestry collapses to `Album / … / Parent / Current`; the ellipsis reveals the complete trail. At narrow widths, put the immediate parent on a separate line, let labels wrap, and retain a visible count column. The concept image illustrates this composition but is not evidence of a tested responsive implementation.

Keyboard focus, hovered rows, selection, generation state, and current page should have distinct treatments. Color must not be the only signal. Show meaningful empty language: “No zettels in Memory or its subtracks yet”; do not show an invented zero while the report is loading. Edited and refresh-failed states retain the existing repair affordances.

For this compact navigation, nested lists with disclosure buttons and ordinary links are a better first choice than an ARIA tree widget. WAI's disclosure navigation example separates links from buttons and keeps ordinary Tab navigation; use `aria-expanded`, explicit button labels, and a visible focus ring. Test keyboard and screen-reader behavior rather than assuming example code is production-ready. [E3]

## 6. Interactions that feel like Bob

**Set or change a parent.** In the existing choice editor, add `Parent: None` or the parent's breadcrumb. The chooser searches labels and keys in that same field. Exclude the choice itself and all its descendants. “No parent” promotes it to the root. Show parent context for duplicate display labels.

**Reorder.** The hierarchical editor moves a branch with its descendants. Reorder within siblings and reparenting are separate explicit intents; dragging should not be the only control. Preserve the existing flat choice-move behavior on flat fields. A new operation can carry a parent key and sibling insertion position without redefining old flat-array positions.

**Preview and save.** Reuse the Schema Card's exact-fingerprint preview/apply/Undo flow. A parent change preview should name the old and new breadcrumb, number of descendants moved, direct and subtree records affected, tracks to refresh, and any record walk changes. State explicitly when no record values or filenames change. A stale preview needs renewed review; never silently rebase a structural edit. Deleting an occupied branch must not cascade through records.

**Navigation.** On hierarchical tracks, `[n` and `]n` walk immediate siblings in order, wrapping, including declared empty choices. The rail's up link goes to the immediate parent; for a root it goes to the album. Keep a separate album breadcrumb available at every depth. The rail says `3 of 9` in that sibling set, not position in the whole flat field. `[N` and `]N` retain field switching, landing on the first root track in the adjacent tracked field. Clearly document this hierarchy-specific change from today's flat ring. Do not overload `=`; it still opens the album schema at the track's field and can focus its choice.

**Capture.** `+ Zettel` on Memory seeds the exact existing key `section: memory`; on a child it seeds that child. Parent inclusion is inferred, not additional stored values. No new capture sigil or grammar is needed. Completion can show `What is SASE? › Memory` as context while inserting the same key. Cache hierarchy with the schema rather than traversing the vault per keystroke. This respects `decisions:capture-keystrokes-have-latency-budgets`; the source-record writer still never renders tracks.

**Index and source-record cards.** Where Section drives the index, show the same tree and direct record groups, with separate subtree totals. A record card can show its full choice breadcrumb without changing the stored field. This keeps assigning, browsing, reading, and walking consistent. Bases and native Properties can continue showing the exact raw choice. Obsidian's native property UI does not support nested properties, so the existing Bob schema editor and Source mode remain the appropriate schema interfaces. [E4]

## 7. Reliability and compatibility

This feature should extend the existing transaction architecture rather than create a second writer.

| Concern | Required behavior |
|---|---|
| Bad hierarchy | Structured diagnostics; hold that album's generated writes and deletions. Never flatten it silently. |
| Hand-edited track | Preserve its bytes; report edited state. Other pages derive from source records, not that edited page. |
| Partial or unreadable input | Do not replace a parent chapter with a deceptively complete partial projection. Hold affected work with diagnostics. |
| Source or schema changes during sync | Guard every dependency and affected directory membership through installation; refuse a stale plan. |
| Repeated sync | Deterministic order and bytes; unchanged inputs produce no writes. |
| Parent removed or tracks disabled | Delete only proven unedited Bob-owned obsolete pages under the existing rules. |
| Missing child page | Request the shared sync and open when present; never create a generic note through the missing-link path. |
| Restore | Preserve the existing edited-page recovery semantics and trash protection. |
| Reparent Undo | Restore parent/order metadata, recalculate derived pages, and reject stale fingerprints. |
| Duplicate labels | Use stable choice and record identities, never heading text alone. |
| Older CLI/plugin | Refuse unsupported structure or fail open to stored Markdown; never misrender it as an old flat track. |

The backend integration points are not hypothetical: `RecordChoice` currently has only value and label; the parser requires scalar labels; `TrackMembership` holds one flat member list; sync renders each choice independently; record groups and walks have flat choice assumptions. The plugin's track-path parser expects exactly four path components, its Records cabinet selects H2 headings, and its source-record action derives targets from those headings and nearby links. Stable paths remove one compatibility problem; explicit section provenance addresses the larger content-layout problem. [C2–C6, P1–P4]

Extend the semantic schema fingerprint to include parent relationships and sibling ordering. Schemas with no hierarchy should retain existing fingerprint and projection behavior where practical. Update source-span preservation and inverse operations for both scalar and object choices, including comments, CRLF, and restoring the original scalar form after Undo. Choice removal must inspect both usage and child references.

Expose hierarchy metadata through a versioned capability/report: parent, ancestors, depth, children, direct count, subtree count, section provenance, and layout version. Do not claim `album_tracks_v1` compatibility for a branch layout that old H2-based consumers cannot understand. One safe transitional strategy is to advertise only the new track capability when a report includes hierarchical layouts; old plugins then retain native pages. Updated readers can accept both flat v1 and hierarchical v2. This temporarily costs old clients card enhancements even on flat tracks in that report, which is preferable to wrong source navigation. A more granular negotiated report could avoid that cost but should not be invented casually.

Ship compatible readers before enabling the pilot schema. New object choices should make an old CLI visibly refuse the unsupported album, and tests must verify that its maintenance paths cannot delete or rewrite the new pages. Preserve the existing signed-page classification when introducing a new layout; do not bump a trailer version in a way that turns all legitimate old files into unrecognized hand edits. CLI or JSON contract breaks must follow the project's `!` convention and daily release policy, `decisions:bob-cli-releases-ride-a-daily-train`.

### Cost of a recursive rollup

There is still one generated file per choice, not one per ancestor/descendant pair. Record copies increase: a single-valued record appears in its chosen node and each ancestor. Roughly, output size follows the sum of selected ancestor closures, not just record count. A list record requires unioning those closures before writing.

The current pilot produces 132 record-body occurrences across its Section and Status tracks: 66 in each field. The illustrative first hierarchy below adds 39 occurrences to the `what` page, for 171 total, about 30% more. This is a calculation from the inspected memberships, **not a measured file-size or latency benchmark**. Real byte growth depends on body lengths.

Read and sanitize each source record once per sync where possible, then assemble the necessary projections. Use graph/adjacency indexes and reusable record sets; do not repeatedly rescan every source for every ancestor. Benchmark report generation as well as writes, since readers may ask for the album report frequently. The accepted stored-projection decision says to reconsider at roughly 5 MB of track volume; use that as a review trigger, not permission to silently truncate chapters or discard content. Deep or large examples need explicit resource bounds and diagnostics.

## 8. A concrete, reversible pilot

A conservative first outline nests the existing explanatory sections under `what`, preserving all 66 assignments and all current keys:

```text
Intro                                                   3
What is SASE?                                          45 total / 6 direct
  Prompt language (macros)                               6
  Agent CLIs                                            4
  Memory                                                3
  Turn < Session < Clan < Tribe                          8
  Gates                                                 2
  Artifacts                                             6
  VCS                                                   4
  Tools + Compute                                       2
  Config, Plugins, and Services                          4
How I use SASE                                           2
Why SASE is still NOT ready?                             1
Defining "AI Slop"                                       2
Future Work                                             9
Conclusion                                              4
```

This outline has seven root choices and nine immediate children under `what`. Memory is `3 of 9` siblings. The parent has `45 total / 6 direct`; the seven root subtree totals sum to the same 66 source records.

This editorial grouping is a recommendation, not an inferred requirement. It may make “What is SASE?” too broad for the final article, so it should be reviewed as writing structure. It nevertheless tests the product without gratuitously renaming values or reclassifying source notes.

For a meaningful recursive case, add a candidate `memory_webs` choice under Memory and consider moving only the existing `glossary_and_decisions_memory_webs` record there. That yields `what → memory → memory_webs`, a zero-ambiguity parent/child example based on an actual record title. This assignment is proposed, not applied, and its author should review the body before accepting it. The root remains 45; Memory remains 3 total and becomes 2 direct. Do not generate an elaborate deep taxonomy just to demonstrate recursion.

After trying it, judge the design with actual writing tasks: open the whole What chapter, jump to Memory, edit a source zettel, reparent Memory, undo it, and verify that the same saved link opens it throughout. If the only valued operation is folding headings on the album index, a smaller hierarchy-in-index feature might suffice. The full rollup earns its additional complexity when reading and exporting whole chapters is genuinely useful.

## 9. Acceptance evidence worth requiring

No implementation was changed or product test suite run during this research. The following are specific acceptance cases, not claims of completed validation.

| Area | Evidence needed |
|---|---|
| Flat compatibility | Existing scalar-only albums retain record values, paths, order, and deterministic output; no unwanted global migration. |
| Recursive model | Three levels, later-declared parents, isolated roots, empty branches, and deep chains; explicit diagnostics for self-parent, cycles, missing/cross-field parents, and malformed metadata. |
| Counts | Parent-direct records, child-only records, parent+child list selection, two sibling selections, and repeated list values; unique counts and no duplicate bodies per page. |
| Placement | Deepest-selected-node rule and preorder tie-break yield stable bodies and useful overlap cross-references. |
| Markdown | H1–H6, setext headings, fences, footnotes, internal links, repeated record titles, empty bodies, and deep choice paths remain readable and traceable. |
| Source navigation | Clicking or editing under a child heading or record heading resolves the correct source, including duplicate titles and shifted heading depth. |
| Transactions | Edited pages, source races, new files during scan, unreadable sources, failed installation, and rerun after interruption do not lose data. |
| Editor | Parent picker excludes cycles; move carries a subtree; preview reports consequences; Undo preserves semantic structure and authored formatting. |
| Navigation | Sibling and field rings, singleton roots, empty children, missing pages, two panes, and jump history behave predictably. |
| Presentation | Light/dark, desktop Reading and Live Preview, narrow panes, Source mode, plugin unavailable, keyboard-only and screen-reader use. No hidden content after a failed mount. |
| Performance | Measure sync/report time and generated bytes on the 66-record pilot plus broad and deep synthetic fields. Confirm no per-keystroke vault scans or new capture rendering work. |
| Deployment | Old/new CLI and plugin combinations hold or fail open safely; disabling hierarchy and Undo recover the flat presentation without renaming sources. |

A standalone model calculation verified this overlap fixture: direct parent record P; record X assigned to child A and its descendant A1; record Y assigned to both A and sibling B; record Z assigned to B. Parent union is four, A subtree is two, B subtree is two, A1 is one. Parent direct plus child counts would falsely total five. Placement gives P to the parent, X to A1, Y to A by preorder, and Z to B, with a Y cross-reference under B. The same calculation checked the pilot totals. This validates the example arithmetic and proposed set rule, not a Bob implementation.

## 10. Proposed glossary wording

**Album Subtrack** — *alias: subtrack.* An Album Track whose choice declares another choice in the same album field as its immediate parent. Subtracks can themselves have subtracks. A track's generated reading page includes the distinct source records assigned to its choice or any descendant choice, while each source record retains its exact stored choice value. The hierarchy is defined by the album schema; it is separate from the vault note's `parent` property. `bob albums sync` remains the only projection writer.

This is draft wording for the accepted design. The existing Album Track glossary would also need to describe descendant membership and hierarchical navigation accurately when shipped. No canonical memory was changed in this research turn.

## 11. Evidence ledger and confidence

**Local evidence, read independently**

- **L1:** `bob query` over `bob.md`, task block ID `album-subtracks`, including its six children. This supplies the task requirements.
- **L2:** `bob albums list -f json`, selected `sase_blog_zettel`, 2026-12-05. This supplies counts, labels, exact keys, walk/index configuration, and freshness states.
- **L3:** `bob query` over immediate record notes in `sase_blog_zettel`, selecting filenames and Section. This supplies the concrete recursive pilot candidate. Native-query warnings named unrelated ambiguous links; the task and pilot rows were returned explicitly. I did not interpret those unrelated warnings as defects to fix.
- **C1:** [Album tracks reference](https://github.com/bobs-org/bob-cli/blob/2c83b5b72434ecbbb32d4a79836136c37ec5a11d/docs/records.md#album-tracks).
- **C2:** [Track membership and path model](https://github.com/bobs-org/bob-cli/blob/2c83b5b72434ecbbb32d4a79836136c37ec5a11d/src/native/albums/tracks.rs).
- **C3:** [Track reporting, generation planning, and orphan handling](https://github.com/bobs-org/bob-cli/blob/2c83b5b72434ecbbb32d4a79836136c37ec5a11d/src/native/albums/tracks_sync.rs).
- **C4:** [Stored rendering, headings, and signatures](https://github.com/bobs-org/bob-cli/blob/2c83b5b72434ecbbb32d4a79836136c37ec5a11d/src/native/albums/track_render.rs).
- **C5:** [RecordChoice and choice parsing](https://github.com/bobs-org/bob-cli/blob/2c83b5b72434ecbbb32d4a79836136c37ec5a11d/src/native/records/schema.rs).
- **C6:** [Walk model](https://github.com/bobs-org/bob-cli/blob/2c83b5b72434ecbbb32d4a79836136c37ec5a11d/src/native/albums/walk.rs) and [schema-edit operations](https://github.com/bobs-org/bob-cli/blob/2c83b5b72434ecbbb32d4a79836136c37ec5a11d/src/native/albums/update/ops.rs).
- **P1:** [Track Card model and exact path parser](https://github.com/bobs-org/bob-plugins/blob/2c0b411a2d3c12bfd19b7db4f97327f862646f48/plugins/bob-ledger-tools/src/249ze-track-card-model.js).
- **P2:** [Source-record navigation and edit protection](https://github.com/bobs-org/bob-plugins/blob/2c0b411a2d3c12bfd19b7db4f97327f862646f48/plugins/bob-ledger-tools/src/249zg-track-card-ux.js).
- **P3:** [Records cabinet's H2 assumption](https://github.com/bobs-org/bob-plugins/blob/2c0b411a2d3c12bfd19b7db4f97327f862646f48/plugins/bob-ledger-tools/src/241te-plugin-cabinet-track-records.js).
- **P4:** [Missing-track link guard](https://github.com/bobs-org/bob-plugins/blob/2c0b411a2d3c12bfd19b7db4f97327f862646f48/plugins/bob-navigation-hotkeys/src/641-album-record-link-guard.js).

These repository links identify the locally inspected snapshots; they were not substitutes for opening the repositories through `sase repo`.

**External primary sources, consulted 2026-12-05**

- **E1:** [W3C SKOS Reference, semantic relations and transitivity](https://www.w3.org/TR/skos-reference/#semantic-relations). Supports the direct-edge/closure distinction, not a recommendation to adopt RDF or SKOS's graph rules.
- **E2:** [CommonMark 0.31.2, ATX headings](https://spec.commonmark.org/0.31.2/#atx-headings). Supports the six-level Markdown constraint.
- **E3:** [WAI APG disclosure navigation with top-level links](https://www.w3.org/WAI/ARIA/apg/patterns/disclosure/examples/disclosure-navigation-hybrid/). Supports separate navigation/disclosure controls and semantic list structure; its accessibility caveats require real testing.
- **E4:** [Obsidian Properties](https://help.obsidian.md/Editing+and+formatting/Properties). Supports the limitation of native nested-property editing.

Confidence is high about current architectural assumptions and the advantages of stable addresses; medium about the best chapter layout until it is tried with actual long record bodies. The proposed editorial hierarchy is intentionally provisional. No user research, runtime performance measurement, or implemented accessibility test was performed.

## Recommended solution

**Proceed with album subtracks as ordered, recursive choice hierarchies backed by stored subtree reading pages.** Store an optional immediate parent beside each choice label, preserve exact record values, and generate deduplicated parent chapters directly from source records. Keep canonical paths stable and field-qualified. Put the visible hierarchy in Contents, breadcrumbs, sibling navigation, and previewed schema editing. Add explicit section provenance before changing the H2 contract.

Begin with the existing SASE Blog Zettel Section field and a small, reversible outline. Make the reader/editor compatibility work part of the feature, not cleanup after enabling it. This gives Bryan the valuable experience—reading a coherent chapter, opening a subsection, and reshaping an outline—without turning every editorial move into a filesystem migration.
