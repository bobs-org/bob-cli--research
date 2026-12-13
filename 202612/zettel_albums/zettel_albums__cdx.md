# Zettel albums: a writing workflow that protects the writing

Researcher: **cdx** · 2026-12-13  
Request: `bob.md#^zettel-albums`  
Status: independent design research; no product or vault changes

## Judgment

**Build this, with a narrower and safer model than the task currently describes.** The valuable feature is the bridge between a collection of ideas and the prose those ideas inform. The strongest first version makes that bridge explicit: choose a section, arrange its anchors and folds, write, and mark ideas covered without losing their roles or relationships.

Call the feature a **Writing album** in the interface. Keep “zettel” as the record noun for the existing SASE collection. It is an album capability, not a new fundamental record type or a full Zettelkasten implementation.

I recommend three firm boundaries:

1. **Role survives disposition.** Anchor/Fold and Ready/Placed/Cut/Later are different facts.
2. **Every authored section stays authored, including parents.** Adding a child never converts a source file into generated content.
3. **The assembled draft is a separate, read-only edition.** Its input is section prose, not concatenated zettel bodies. The existing prose target remains an authored entry point.

The main risk is building an elaborate planning application that delays the SASE post. Ship the section writing loop first; earn the compiler and richer navigation by using that loop on the real post.

## 1. What the request and existing material actually say

I read the task through `bob query`, the live album schema through `bob records show` and `bob props show`, the manuscript through `bob prose outline`, and selected record notes through `bob query`. I independently inspected bob-cli source, bob-plugins documentation and a stored Prose Card screenshot. I did not consult another researcher's report, transcript, or findings.

The task asks for:

- Migration of `sase_blog_zettel` as the first use case.
- An album-to-prose binding, proposed as `zettel_prose_note`.
- A built-in status schema and a default/configurable section field.
- Sections ordered by the section choice outline.
- Automatically created source files and assembled prose pages, with nested paths for nested sections.
- Anchors/folds linked in writing order, with Placed/Cut/Later actions available from section prose.
- Glossary definitions.

The task's later notes explicitly invite changing the schema and name, and suggest separating Anchor/Fold from status. That suggestion is correct and central to the design.

### Observed baseline

| Observation | Design implication |
|---|---|
| The album contains **75 records: 20 anchor, 51 fold, 3 cut, 1 seed**, with no placed/later records in this snapshot. | This is already a substantially triaged writing project. Preserve that investment. |
| There are **15 section choices**, eight nested beneath `abstractions`; records occupy 14 choices. | Nested section structure is already real. The parent with no direct records still needs room for an authored introduction. |
| `walk_by` and `index_group_by` already name `section`. | Reuse the current choice outline as the editorial section order. |
| The schema defines Anchor as its own 100–300-word beat and Fold as 1–3 sentences inside a host anchor. | These are editorial roles, not mutually exclusive alternatives to “Placed.” Treat those word counts as guidance, not quotas. |
| Fold hosts and placement advice occur in dated note text. | Migration needs a reviewed extraction step; making every author re-enter all 51 relationships would be poor onboarding. |
| The current prose target reports **1,440 words**, including a **222-word preamble**. | The migration starts with existing writing, not an empty scaffold. |
| Its outline includes a **613-word “What's left for Software Engineers?” section absent from the album choices**. | A generator driven only by today's choices would omit material unless migration resolves this mismatch. |
| Album tracks already concatenate records into generated chapters. | Tracks are useful research reading, but are not the author's draft. Do not repurpose them as editable manuscript sections. |

Counts and word totals are read-time observations, not guarantees about the vault after this report. Bob's prose word measures include heading text and should be treated as approximate.

Concrete relationship evidence: `memory` and `audited_artifact_reads` each have a dated Fold link to `glossary_and_decisions_memory_webs`. `plan_mode_is_a_gate` has a dated seven-record “Carries” list. Those examples demonstrate that both sides of the intended relationship already exist in prose. They do not establish that all relationships are consistent.

I inspected the manuscript's structured outline rather than its complete body. A migration implementation must inspect all source bytes, links, footnotes, and annotations before producing its preservation proof.

## 2. Is this a good idea? What should be resisted?

The idea addresses a concrete problem: a record index answers “what ideas do I have?” but does not reliably answer “what am I writing next, what belongs inside this beat, and what have I already used?” The existing album is large enough for that distinction to matter.

The feature becomes less useful if it demands several forms before a sentence can be written, treats every idea as an obligation, or mistakes a linked record for an idea expressed in prose. An author must be free to write an unplanned paragraph, change the argument, cut an anchor, or leave several folds unused.

This is also not a general knowledge-base feature yet. The requested one-album/one-draft relationship is an appropriate first constraint. If the same idea later feeds several publications, its editorial placement will belong to a separate draft membership, rather than one universal status on the idea. Do not build that many-to-many system now, but name the current statuses as applying **to this draft**.

### Alternatives

| Approach | Strength | Limitation | Verdict |
|---|---|---|---|
| Keep the current album and manually link records from the manuscript | Lowest cost; can finish the post today | Host relationships, ordering, and coverage remain informal | Keep as the fallback; use as the baseline in usability testing |
| Add a Writing cabinet to the current prose note before splitting it | Immediate benefit, minimal migration, preserves writing flow | Still one large editor buffer | **First useful milestone** |
| Writing album with authored section sources and a separate compiled edition | Supports long prose, reliable ownership, ordered idea support | Requires a careful compiler and migration | **Recommended destination** |
| Implement the requested leaf-authored/parent-generated file tree literally | Familiar folder outline | A leaf becoming a parent changes write ownership; branch introductions have no safe home | Reject |
| Make album tracks editable or write their changes back to records | Reuses an existing attractive surface | Confuses research notes with finished prose; ambiguous reverse mapping | Reject |
| Build a Scrivener-like composite editor immediately | Seamless editing across sections | Large editor, selection, undo, and source-mapping project | Defer |

Scrivener provides useful precedent for separate source documents, combined reading, and compilation. Its Scrivenings view can expose several documents as one editing experience, while Compile assembles output. That supports the separation, but is not evidence that Bob should implement composite editing in its first release. [Scrivenings documentation](https://www.literatureandlatte.com/blog/view-and-edit-multiple-documents-with-scrivenings), [Compile layouts](https://www.literatureandlatte.com/blog/using-section-layouts-to-compile-your-scrivener-project).

Zettelkasten.de describes moving from linked ideas into an outline and draft. This supports a bridge from notes to writing; it does not justify making the note archive and manuscript one synchronized text. “Writing album” describes Bob's narrower product more clearly. [Zettelkasten overview](https://zettelkasten.de/overview/).

## 3. Explicit changes to the requirements

| Original requirement | Recommended adjustment | Why |
|---|---|---|
| “Zettel album” and “zettel record” | UI: **Writing album**; existing album and record types remain. “Zettel album/record” can be glossary aliases for this workflow. | Communicates the purpose without requiring familiarity with a method. |
| `zettel_prose_note`, `zettel_section_field` | Use one album `writing:` configuration containing `prose_note` and `section_field`. | Keeps one capability together and leaves room for a small number of genuine options. This is proposed syntax, not an existing API. |
| Fixed status including Anchor/Fold | Separate persistent role and fold host from disposition. | Marking Placed must not destroy the plan. |
| Required `placement_description` for every anchor/fold | Require structural information where necessary; keep a human placement note optional. | A host picker is actionable; a mandatory sentence often repeats information already visible. |
| “Read-only status” | Lock the system schema's definitions, but allow record values to change through validated actions. | A read-only record value would defeat Placed/Cut/Later. |
| Root prose target generated in place | Keep the prose target authored; generate a **separate reading edition**. | Preserves the existing ownership contract and avoids two editors for the same text. |
| Nested authored source paths | Prefer stable flat source paths; express nesting through the choice outline and `parent` links. | Reparenting a section should not rename its writing or break inbound links. |
| Parent section files generated | Parent source files remain editable and hold their introduction before their children. | Adding or removing children must not change who owns existing words. |
| Auto-create every possible file immediately | Preview creation, create missing sources exclusively, and distinguish an empty source from a missing/unreadable source. | No file collision may become an overwrite; no read failure may look like an empty draft. |
| “Linked in appropriate order somehow” | Define stable, explicit anchor order and per-host fold order; no automatic prose rearrangement. | Order is a core requirement, not a UI detail. |
| Add glossary entries | Supply concise definitions when implementation names settle; preserve existing album/record concepts. | Avoid adding vocabulary for architecture that may still change. |

The separate reading edition is the largest departure. If retaining the exact old path as the assembled document is essential, migration must explicitly convert that path to a generated document with a distinct ownership/type contract. **Do not keep calling it an ordinary authored prose note while silently replacing its body.** I prefer preserving the authored target.

## 4. The data model

### Album capability

Illustrative future configuration:

```yaml
type: "[[album]]"
parent: "[[sase_blog]]"
writing:
  prose_note: "[[sase_blog_contents]]"
  section_field: section
  opening_section: intro
```

`section_field` defaults to `section`. It must name a valid, single-value Choices field with a valid outline. The choice key is identity; its order and parent define manuscript structure. Do not introduce a second section tree.

`opening_section` is optional. For the real SASE migration it maps the existing unheaded opening to `intro`, without adding an unwanted “Intro” heading. It must name a root choice rendered first. This is an explicit exception with a clear purpose, not a second ordering mechanism.

One writing album owns one prose target in v1, and one target has at most one owner. Reject cycles, self-targets, ambiguous links, and unsuitable note types. Existing unrelated albums stay unchanged. Enabling the capability is an explicit migration operation, never a side effect of merely reading YAML.

The system supplies a fixed writing schema through the ordinary record schema/report interfaces. Install it explicitly during setup, show which fields Bob manages, and refuse incompatible pre-existing field definitions with a mapping preview. Do not silently override a custom `status` field. Preserve custom fields such as `claim`.

### Record facts

| Fact | Values / meaning | Validation |
|---|---|---|
| `status` | `seed`, `ready`, `placed`, `later`, `cut` | Disposition in this draft. |
| `role` | `anchor` or `fold`; initially absent | Required for a normal transition into Ready or Placed. Remains after Placed/Cut/Later. |
| `section` | Choice from the configured section field | Required when preparing a record for writing; unknown manual values remain visible as findings. |
| `fold_into` | Link to a same-album anchor record | Required for an active fold; not a self-link, fold-to-fold chain, or cross-album link. |
| `position` | Ordinal within an anchor's section or a fold's host group | Changed through reorder actions; users need not type numbers. |
| `placement_note` | Optional short editorial instruction | Plain text; never parsed to determine a host or section. |
| `placed_at` | Optional link to the source section or a specific passage | Navigational evidence of coverage, not proof that the idea was expressed correctly. |

The keys are a proposed contract, not a claim that these fields exist today. Existing scalar Choices, Link, Number, and Text kinds cover much of the storage. Cross-field and cross-record invariants need a writing-specific validator; the current generic field parser alone cannot enforce them.

Use simple integer positions and deterministic ties, not a CRDT or fractional-ranking service. An explicit reorder may renumber only the affected sibling group in one transaction. Missing positions append in a documented stable order; duplicate positions warn and use a stable record-path tie-breaker. Never reorder prose because a record's position changed.

One active fold belongs to one anchor. Its section agrees with the anchor's section. Store the ordinary record section for compatibility, but update it with the host move in the same transaction and validate consistency on reads. Do not maintain a second authoritative “Carries” list on anchors: derive that display from the folds.

Changing an anchor into a fold, moving it to another section, or marking it Later/Cut must preview the effect on active dependants. Offer explicit alternatives: move the group, reassign folds, or change their dispositions. Do not leave active folds pointing into an unusable host. Retain historical host links for inactive records, with clear findings if their target disappears.

### Status behavior

- **Seed:** captured idea, not yet committed to a beat. Capturing should not require a placement essay.
- **Ready:** triaged and available to write; has a valid role, section, and host where relevant.
- **Placed:** Bryan has explicitly judged the idea covered in prose. Role, host, position, notes, and source links survive.
- **Later:** retained for another draft or another pass; does not schedule a task.
- **Cut:** deliberately excluded from this draft; does not delete the record or its prose.

“Mark placed” never inserts prose. Inserting a link never marks placed. Marking an anchor placed does not automatically mark its folds placed; offer a checked list of exactly which ideas were covered. Undo restores the exact prior fields after checking that they have not since changed.

A record can be reopened without losing its role. A placed passage being edited does not automatically unplace it. If a `placed_at` link becomes unresolved, show “Check placement” while retaining the author's disposition. Software cannot infer semantic coverage reliably from text similarity or word counts.

**Implementation trap:** the current schema rejects `default:` on a field named `status` (`src/native/records/schema.rs`). If writing capture starts new records as Seed, the writing profile must explicitly stamp `seed` through the planner. Do not propose an unsupported `status: {default: seed}` schema or change defaults for every album.

## 5. Authored sources and assembled output

The target `sase_blog_contents.md` stays the authored entry point. After an approved split, it can hold the existing opening body and a derived Writing cabinet that leads to the rest of the draft. The `intro` opening choice maps to that body. Other source notes use stable paths:

```text
sase_blog_contents.md                       authored opening / entry point
sase_blog_contents/what.md                  authored section
sase_blog_contents/abstractions.md          authored parent introduction
sase_blog_contents/macros.md                authored subsection
sase_blog_contents/memory.md                authored subsection
...
_generated/writing/sase_blog_zettel/draft.md assembled reading edition
```

This changes the requested nested-path convention deliberately. `memory` remains the same source file when moved beneath another section. Its semantic `parent` link changes; its filename does not. Keys remain stable when headings change. Key renames are explicit migration operations with link repair.

A source note remains `type: "[[prose]]"`, with its required `parent` and summary, plus a verified binding identifying its writing album and section key. The top-level sources parent to the prose entry point; child sources parent to their parent section's source. Identity/binding metadata is managed through the owning operation, not casually edited by two different cards.

Every node can contain authored prose. Compilation emits a node's heading, then its own source body, then each child recursively. The opening node omits its heading. The parent introduction never becomes generated merely because the parent gained a child.

The root reading edition contains normal assembled Markdown and a verifiable generated-ownership marker. It is excluded from authored prose maintenance and record discovery; it must not carry ordinary `type: [[prose]]`. A small generated-document frame can identify it and offer **Edit section** without introducing another editable note species in v1. The exact `_generated` location is a proposed convention and must be checked against export and indexing consumers.

**Store only one whole-draft edition initially.** Parent read-throughs can be views over the same source model. Creating a stored assembled copy for every ancestor multiplies duplicated text and maintenance work without improving the core writing loop.

Use the choice label as the default visible section title after removing its decorative leading icon. Where the existing draft intentionally differs, allow an explicit `prose_heading` choice attribute, with an editor and preview. Do not assume the UI label and publishable heading will always be identical. Global numbering belongs to compilation; source notes should not carry hard-coded global section numbers.

### Assembly is more than concatenation

The compiler must parse Markdown structure and handle:

- Local heading levels and numbering without interpreting headings inside code, quotes, or comments.
- Duplicate footnote and reference-definition names across section files.
- Relative attachments and links whose base path changes when assembled.
- Links to source headings and block IDs, duplicate heading titles, and duplicate block IDs.
- A precise source map from each compiled section to its authored file.
- Blank sections, deliberate omissions, and heading depth beyond Markdown's six levels.
- References and code fences without modifying the author's words.

Namespace footnotes/reference definitions and resolve link targets deterministically; never strip meaningful source text to make assembly pass. Refuse an unsafe compilation and retain the last good edition. Distinguish “Current,” “Needs refresh,” “Source problem,” and “Output edited.” A last-good edition must show that it is stale when sources cannot be compiled.

Obsidian supports native note, heading, and block links, which are appropriate for source navigation. Block links are Obsidian-specific, so published output needs resolved or translated links rather than assuming those targets work outside the vault. [Obsidian internal links](https://obsidian.md/help/links).

## 6. The writing experience

There should be one obvious loop:

**Open the album → Write a section → See the next anchor and its folds → Write ordinary prose → Mark the covered ideas placed → Read the assembled draft.**

The album card gets a small Writing area: target title, **Continue writing**, **Read draft**, and a secondary outline action. Continue returns to the last authored section when available; otherwise it offers the first section with Ready work. It does not force a task-review queue or automatically advance while the author is thinking.

A section's existing Prose Card gains a **Writing** cabinet. Its compact closed state says, for example, `Writing · 1 anchor · 4 folds · 2 placed`. Expanded, it shows anchor titles in writing order, with folds directly beneath their hosts. The actual prose editor remains the principal surface.

Conceptual wireframe; titles draw on the current Memory section, while progress is illustrative:

```text
PROSE  /  Why I built SASE  /  Abstractions
Memory                                      Read draft ↗
How agents remember beyond AGENTS.md.

▾ Writing · 1 anchor · 4 folds

  ⚓ Glossary and Decisions Memory Webs           Ready
     The claim appears here when selected.
     📎 Memory                                  Ready
     📎 Audited artifact reads                  Ready
     📎 Memory and docs are the same            Placed
     📎 Skills should be procedural memories    Ready

     [Mark placed]  [Later]  [Cut]                 More…

─────────────────────────────────────────────────────

Your prose begins here. The planning controls can
collapse completely while you write.
```

Selecting a row reveals its claim and optional placement note. Opening the record shows its full source notes. A fold's host is a real link and a picker, not an instruction buried in prose. Placed items collapse together but remain findable; untriaged or structurally invalid items appear in a separate, clearly labelled section rather than disappearing.

Actions operate on the selected record or an explicitly selected set. Reorder buttons move only among siblings. Reparenting or changing a host uses a named destination and preview. Reordering the writing plan after prose exists explains that the plan changed and the prose did not; it never pretends to have edited the argument.

On the compiled draft, **Edit section** opens the correct source. V1 does not offer an editable imitation of the combined document. A small source label is visible on focus/hover or through keyboard navigation; publication/export removes that frame and every planning control.

### What “beautiful” means here

Build on the existing quiet Prose Card: its title hierarchy, restrained accent, italic summary, and collapsible cabinets. I inspected the stored light-theme Prose Card screenshot rather than assuming a new visual language was needed.

- Keep the prose column comfortable, approximately 65–75 characters wide; use a single-column cabinet before introducing another permanent pane.
- Preserve the editor's caret and scroll position when a record action completes.
- Use icons plus words for Anchor, Fold, Ready, and Placed. Color may reinforce state, but cannot carry it alone.
- Use one accent for navigation, muted green for Placed, and warning color for actual problems. Avoid turning every record into a colored badge.
- Use spacing and indentation to show host relationships; avoid a grid of nested cards.
- At narrow widths, show one column with the Writing cabinet above the editor. Do not create an inner scrolling list inside the card.
- When a refresh fails, keep the last usable rows with a clear stale indicator and disable writes requiring fresh evidence.
- Preserve Source mode and plugin-off readability. The source prose and record fields remain ordinary Markdown/YAML; typed CLI operations remain available even when the cabinet is not.

Reordering needs visible Move up/Move down/Move to actions as well as keyboard support. A keyboard alternative alone is not a substitute for a single-pointer alternative to dragging. Target sizes should meet at least WCAG's 24-by-24-CSS-pixel minimum or its spacing provisions; use more generous targets where space allows. These are design acceptance goals, not a claim of audited conformance. [Dragging movements](https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements.html), [Target size](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html).

## 7. Reliability and ownership contracts

| Concern | Required behavior |
|---|---|
| Two albums name one target | Refuse setup and identify both owners. |
| A proposed section source already exists | Adopt only after an explicit mapping preview; never overwrite it because its name matches a choice. |
| A source is missing or unreadable | Hold compilation. Only explicit scaffold creation creates an empty source. |
| A leaf gains children | Preserve the source body byte-for-byte; add children beneath it in the compiled view. |
| A choice is renamed or reparented | Preserve source identity; update verified metadata/links in one transaction. |
| A section is removed with writing still in it | Preserve the source as unassigned; require reassignment or explicit exclusion before a complete new edition. |
| Someone edits generated output | Hold it as Edited; offer compare, save a copy, and regeneration after preservation. No silent overwrite. |
| A fold's host is missing, invalid, or inactive | Keep the fold visible with a specific corrective action; do not guess another host. |
| A stale cabinet submits an action | Re-read and compare expected fingerprints; refuse stale writes with a refresh path. |
| A process fails partway through a multi-file change | Journal, rollback/recover, and expose the actual state. Do not report success after partial writes. |
| Two machines change the same editorial facts | Preserve conflicts through the existing Git workflow; regenerate only after a coherent source snapshot exists. |
| Unsaved editor text exists | Save/settle before operations that rewrite that file, or refuse with a clear prompt. Disk freshness does not prove buffer freshness. |
| An old client opens the new profile | Render safe read-only information where supported; capability-gate mutations rather than silently dropping unknown data. |

Use one planner and validator for CLI, capture, and the plugin. Bob owns cross-record semantics, previews, inverse operations, and filesystem changes. Plugins present those facts; they do not independently calculate fold membership or maintain another authoritative order.

Keep generation out of the capture keystroke path. A record capture may validate its local writing facts and mark the draft dirty; compiling the whole article is an explicit or settled background operation. Scope graph/index reads to the selected album and patch caches after writes.

Re-use the existing transactional foundation rather than adding ad hoc file writes. `vault_rewrite` already provides a lock, recovery journal, pre-sync planning, stale checks, verified writes, and one commit. This is not a claim that a sequence of filesystem renames is globally atomic: the journal/recovery protocol is what must make interruptions understandable.

There must be a single writer for the compiled edition, separate from `bob prose format`. The latter currently promises word-preserving layout changes and must not acquire hidden assembly behavior. Album sync may invoke or schedule the same assembly planner after the ownership boundary is explicit; it must not compete with a second compiler implementation.

## 8. Migration of the real SASE post

Migration should be a previewable operation over a frozen set of source preimages, followed by a user-reviewed mapping. Research alone does not authorize running it now.

1. **Inventory and preserve.** Capture the exact album declaration, 75 records, manuscript, heading identities, inbound links, attachment references, and existing generated tracks. Record the baseline commit and content hashes. A stale preview refuses before writes.
2. **Resolve manuscript/outline mismatches.** Map the 222-word preamble to the opening `intro` choice. Present the extra “What's left for Software Engineers?” section explicitly. My default proposal is to add an adjacent section choice with its existing heading, preserving all of its text; merging it into Conclusion requires an editorial decision. Match renamed headings through a reviewed mapping, not fuzzy silent adoption.
3. **Convert dispositions without erasing roles.** The 20 Anchor records become Ready + Anchor; the 51 Fold records become Ready + Fold; the three Cut records stay Cut; the Seed stays Seed. There are no legacy Placed records to reverse-engineer in the observed snapshot. A general migration must preserve an unknown prior role as a review finding instead of inventing it.
4. **Propose hosts from explicit evidence.** Extract direct Fold arrows and their wikilink targets, report the source note/line, and compare reverse Carries lists. Contradictory or missing evidence goes into a review list. Do not interpret an arbitrary mention or hidden recommendation as an automatically accepted host. Preserve every historical note.
5. **Introduce the Writing cabinet on the existing manuscript.** Resolve records by the selected mapped section before requiring a split into files. Bryan can test the useful part immediately.
6. **Split only after the loop proves useful.** Move each mapped section's own body to its source; move child bodies separately so they are not copied into the parent twice. Preserve the opening at the existing target. Create missing files exclusively and repair links with a validated relocation map.
7. **Compile and compare.** Compare ordered non-whitespace authored tokens, preserved code/quote spans, footnote and link targets, and source-map coverage. Account for intentional heading/number changes explicitly. No authored range may go unassigned or appear twice.
8. **Commit and offer guarded undo.** Apply the entire accepted migration transaction with recovery evidence. An inverse must refuse if later author edits would be overwritten; offer a recovery copy or a new reviewed merge instead.

Unresolved fold hosts should not prevent migration of safe facts or continued writing. They should prevent a new operation from claiming that the affected fold is fully Ready. Mark these as migration findings until repaired; do not silently demote the author’s decisions to Seed.

## 9. Implementation boundaries and delivery sequence

This is a design recommendation, not a proposed SASE execution plan. Command names and JSON shapes need the normal CLI review before implementation.

### Reuse

- `src/native/records/schema.rs`: existing field kinds, descriptions, value validation, semantic fingerprints.
- `src/native/albums/mod.rs` and `records/choice_outline.rs`: album declarations and the authoritative section outline.
- `src/native/albums/grouping.rs` and `walk.rs`: current group and outline behavior; keep the new writing order scoped so ordinary record walks do not change accidentally.
- `src/native/albums/track_render.rs` / `tracks_sync.rs`: generated-file classification, source caching, deterministic rendering patterns. Reuse primitives, not the record-concatenation product semantics.
- `src/native/prose/section_model.rs`, `relocate.rs`, `convert/extract.rs`, and `verify.rs`: structural boundaries, link relocation, preview/fingerprint conventions, and word-preservation checks. Existing extraction does not by itself prove multi-section migration is safe.
- `src/native/vault_rewrite/`: transaction and interruption recovery.
- bob-plugins' Prose Card, Album Schema Card, and Record Card: the existing homes for author-facing controls. Add a focused Writing cabinet rather than a second general editor framework.

A bounded writing model should return sections, ordered beats, relationships, dispositions, findings, source links, capabilities, and expected fingerprints. A typed mutation handles one editorial intention, such as role/host assignment, movement, disposition, or setup. Generic record updates must enforce the same writing constraints, so callers cannot bypass them with a field patch.

### Deliver in useful increments

1. **Model and migration preview:** schema/profile ownership, role/host/disposition validation, current-data audit, and read-only section/beat report.
2. **First complete user loop:** Writing cabinet on the existing prose target; host picker; explicit record order; Placed/Cut/Later; guarded undo. Test with the Memory and Gates sections, which have real host evidence.
3. **Section sources and compilation:** reviewed split, stable file identity, source maps, separate generated edition, changed-output protection, and export link/footnote handling.
4. **Polish and rollout:** outline editing consequences, responsive visual acceptance, failure recovery, plugin-off fallback, compatibility, documentation, and settled glossary definitions.

Do not ship invisible authored keys with no editing path. `decisions:card-editors-cover-authored-type-fields` requires the matching typed UI or a specifically tracked deferral. New profile/heading/source settings must be included in that inventory.

No dedicated top-level `bob zettel` family is needed. The existing album/record/prose domains can expose setup, record actions, and assembly under clear ownership; bare commands must stay read-only where the CLI rules require it. CLI options require short aliases and alphabetical help. Contract breaks follow the project's release rules rather than a manual version bump.

## 10. Acceptance criteria that matter

**Usefulness:** Bryan can open Memory, see its anchor and four folds, inspect one source, write a paragraph, mark exactly the covered items Placed, undo, and return to the same caret position without editing YAML. Moving the Memory section changes the outline while retaining source links and words. A fold can be reassigned without retyping its claim or placement note.

**Preservation:** adding the first child to a written section preserves the parent's complete source; removing the last child does too. Splitting and assembling the actual SASE draft accounts for every authored span, including the unmatched 613-word section and opening. Link/footnote fixtures cover collisions, local references, attachments, nested headings, code fences, and duplicate titles.

**Safety:** stale metadata, unsaved buffers, path collisions, broken hosts, missing sources, interrupted migrations, two owners, and edited output all produce actionable states without losing bytes. Read-only reports never scaffold or migrate. A second compile of unchanged input produces no diff or commit.

**Compatibility:** ordinary albums and prose notes retain existing behavior. Generated editions cannot become record inputs, capture destinations, or ordinary prose-format targets. An incompatible client cannot mutate the profile. Source Markdown remains readable without plugins.

**Visual quality:** inspect light and dark themes, narrow and wide layouts, keyboard focus, 200% zoom, and long titles. The cabinet should have no horizontal overflow, no nested scroller, no unexplained icon-only state, and no caret/scroll jump after an action. Reorder controls have both keyboard and non-drag pointer routes.

**Performance:** local selection/reordering should feel immediate from a warm section snapshot; no whole-vault read or compiler starts per keystroke. Measure existing capture lanes before and after any capture change against the project's frozen budgets. Any new visual latency targets are goals until measured, not established results.

A good stopping rule is whether this reduces the effort needed to write two real sections. If the pilot mostly generates schema editing and housekeeping, simplify before building publication automation or a composite editor.

## 11. Scope exclusions and unresolved editorial choices

Defer AI prose generation, automatic coverage inference, graph visualization, task-lane integration, publication scheduling, collaboration CRDTs, many-draft reuse of one record, arbitrary per-paragraph write-back from a compiled page, and an elaborate percentage-complete dashboard. None is needed to finish this post.

The recommended defaults are opinionated, but these choices remain worth confirming during the eventual migration preview:

- Preserve “What's left for Software Engineers?” as its own section by default, or deliberately combine it with Conclusion.
- Preserve an unheaded opening, rather than adding a visible Intro heading.
- Use the existing prose path as the authored entry point, with **Read draft** opening the separate edition. Keeping that path as the compiled output would require a more disruptive ownership conversion.
- Decide whether the ordinary album record walk should also adopt writing beat order. My v1 default is **no**: keep its established behavior and make writing order explicit only in the Writing cabinet.

These are not blockers to researching the design or prototyping the cabinet. They are decisions about actual authored material that a migration should make concrete before asking for approval.

Suggested glossary meaning, for a later implementation:

- **Writing album (zettel album):** an album connected to one authored prose entry point, whose section outline and records support planning and tracking coverage in that draft.
- **Zettel record:** a record used as an idea in a Writing album; its role and host describe its planned contribution, while disposition describes whether that contribution is ready, covered, deferred, or excluded.

If a generated-reading-edition term is needed, define it separately from Prose Note and Album Track. No canonical memory was edited in this research.

## 12. Evidence and governing decisions

Local implementation inspected at bob-cli **`6ba4b8b797a2fe2001cb256765cf93fa564b2d9a`** and bob-plugins **`dacaaf511a6cea68a09679f6d93e625016bb66fd`**. Live vault queries are a separate observation and may reflect a different installed CLI revision. This report did not run an implementation, migration, or test suite.

| Evidence | What it establishes |
|---|---|
| `bob query` task selection from `bob.md` | Current requirements and the later invitation to factor Anchor/Fold out of status. |
| `bob records show sase_blog_zettel`; `bob props show … -f json` | Existing described fields, status meanings, section outline, and configured walk/index. |
| Read-only DQL over typed records in `sase_blog_zettel/` | 75-record count and status/section distribution. The query emitted unrelated ambiguous-link warnings, which were not treated as evidence for the target album. |
| `bob prose outline sase_blog_contents -f json` | Existing writing, unheaded preamble, and unmatched manuscript section. |
| Read-only list-text query for `memory`, `audited_artifact_reads`, `plan_mode_is_a_gate` | Explicit host relationships and reverse carry-list examples in dated notes. |
| bob-cli `docs/records.md`, `docs/prose.md`, and source modules listed above | Existing schema, tracks, prose ownership, extraction, and transaction contracts. |
| bob-plugins `docs/prose-card.md`; `.acceptance/cabinets-e2e/attempt-7/shots/prose-live-light-wide.png` | Existing title/cabinet design and its documented fallback behavior; a stored screenshot, not a live current-session UI test. |

Governing decisions consulted through audited memory reads:

- `decisions:prose-notes-are-owned-prose`: authored prose must remain authored. The separate edition preserves this boundary.
- `decisions:album-tracks-are-stored-projections`: tracks remain read-only research projections with one writer.
- `decisions:album-subtracks-nest-by-choice-parent`: reuse choice identity and outline; the proposed flat paths apply to **new authored prose sources**, not existing track paths.
- `decisions:album-editor-reorders-stay-among-siblings-structure-changes-are-explicit`: separate order changes from structure/host changes.
- `decisions:album-fields-carry-descriptions`: new writing fields need clear descriptions and matching authoring behavior.
- `decisions:card-editors-cover-authored-type-fields`: authored settings ship with typed editing routes.
- `decisions:cabinets-absorb-catalogs-at-render-time`: do not hide native content without a working rendering owner or casually rewrite stored catalogs.
- `decisions:tree-notes-walk-sibling-rings`: preserve existing navigation semantics; an album-specific editorial order must be deliberate.
- `decisions:record-plus-names-a-sibling` and `decisions:record-section-bullets-select-record-h2s`: existing record capture/link grammar remains meaningful and bounded.
- `decisions:capture-keystrokes-have-latency-budgets`: do not add whole-draft generation or vault scanning to typing.

External references are linked at the claims they support. They provide interaction precedents and accessibility guidance, not measured evidence that this proposal will improve Bryan's writing speed. That needs the real-section pilot.

## Recommended solution

**Implement Writing albums as a focused extension of albums and prose: persistent Anchor/Fold roles, explicit fold hosts, separate disposition, ordered section support, and a quiet Writing cabinet. Pilot it on the existing SASE manuscript before splitting anything.**

Then add stable authored section files—including editable parent introductions—and a separate generated reading edition with source navigation and strict preservation checks. Migrate the actual post through an explicit mapping that protects its opening, unmatched section, historical notes, and existing links.

This retains the user's core idea while removing its two most dangerous ambiguities: status changes that erase editorial structure, and files that change from authored to generated when the outline changes. The feature succeeds when it helps Bryan write the next paragraph confidently and then gets out of the way.
