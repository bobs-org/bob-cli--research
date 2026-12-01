# Task anatomy marks and note bullets

Independent research by **cdx**, 2026-12-01. Research and design recommendation only; no product code or canonical memory was changed. No peer report, peer transcript, or peer findings were consulted.

## Recommendation in brief

**Yes: reserve the familiar dot for ordinary notes in the normal rendered task outline.** Extend the existing requirement and drawer marks into a small, consistent vocabulary. Keep the Markdown grammar, task ownership, state, ordering rules, and native editing affordances. A note containing a link remains a note; a log entry is history even when its body is prose.

Use a source-backed row-role model in Bob Ledger Tools, grounded in bob-cli's classifiers and shared fixtures, to drive Live Preview and Reading view. This needs more than CSS selectors, but is much less disruptive than replacing the task outline with cards.

Two important discoveries: **the Notes placement policy already exists**, and **Reopen Log is missing from the shared child classification inspected here**, despite being a real writer-produced log. The requirement adjustments in §3 address these and other boundaries.

![Proposed task anatomy in light and dark themes](task_anatomy_marks_and_note_bullets__cdx.svg)

*Figure 1. Design specimen, not an Obsidian screenshot. It illustrates hierarchy, alignment, and relative emphasis. Exact geometry still needs validation inside Obsidian.*

## 1. Evidence and current behavior

### The screenshot

I inspected `/home/bryan/tmp/screenshots/20261201_101300.png`. The requirement diamond and Notes tray already establish a coherent direction. The remaining problems are specific:

- The relation group has a default dot on a visually separate line above its header and pills. Replacing that dot without fixing alignment would leave the biggest blemish intact.
- Schedule and Rotten Log headers combine a default dot, an emoji, and a bold label.
- Their entries use the same dot as notes beneath a requirement or inside Notes.
- A task link inside an ordinary note already has an inline status ring. Reclassifying that whole note as a link row would erase a useful distinction.

This demonstrates visual ambiguity, not a need for a new data format. I did not reproduce the detached relation marker in a running Obsidian instance. The existing relation widget leaves the list prefix outside its replacement range, which is a concrete integration seam to inspect.

### Existing anatomy rules

The governing contracts are `docs/task-requirements.md` §3, `docs/task-drawers.md`, `docs/task-relations.md`, and the accepted decisions in §7.

| Existing rule | Consequence |
| --- | --- |
| A req is a non-`#task` checkbox whose structural parent is a task or another req. | Parent context matters; any checkbox somewhere under a task is insufficient. |
| Req state derives from its owner; Bob never writes completion ticks. | Preserve diamond states and click protection. |
| Reqs may own notes, child reqs, and a Cancel Log. | The note under the screenshot's req keeps its dot. A req-local Cancel Log needs log treatment too. |
| Any owned req, including dropped/carried reqs, gives task-level notes a Notes home. | “No reqs” does not mean merely “no pending reqs.” A nested task owns its own reqs. |
| The first-req gesture scoops loose direct notes into Notes; later writes use `note_home`. | This is already implemented policy. Do not invent an editor-time mover. |
| Notes is born only when a note lands there. | Do not create empty Notes headers for visual uniformity. Existing authored empty drawers and project reversal remain supported. |
| A project's `^prj` task always uses the note's `## Notes` section. | An unconditional task-child Notes rule would be wrong. |
| Non-project zero-req tasks may interleave loose notes and drawers. | “Implicit Notes” is a semantic collection, not a new visible wrapper or reorder instruction. |
| Cancel Log comes first; links precede reqs; other logs come later. | Do not decree “all logs go last.” |
| Layout is a writer/tidy rule, not a validity rule. | A manually misplaced note is still a note; fresh edits are not immediately reshuffled. |
| Drawer titles are verbatim `**Title**`; ALL-CAPS alone is ordinary content. | No capitalization-based classifier. Deeper bold bullets and `__Title__` are ordinary note content. |
| Split replaces a note with a sole-task-link stub, including inside a drawer. | “Anything allowed in a drawer” is not an exact definition of note bullet. |

The broad writer layout is:

```text
Task line: identity, state, task-level fields
  Cancel Log, when present
  Managed links: Depends-On, Blocks, Moved, legacy Sub-projects, Links, Linked From
  Requirements, each with its intact subtree
  Authored content, including nested real #task boundaries
  Drawers, Notes first on a req-owning task
  Remaining logs
```

Groups are optional. Link writers own their finer order. Req children retain authored order and can interleave notes and reqs without an inner Notes drawer. Preserve the zero-req interleaving and `^prj` exceptions above.

### Source anchors

Inspected bob-cli revision: `125ba7fce9e8f9f6eae184b8a85ab3939c7d1b66`.
Inspected bob-plugins revision: `d507182a4337cce0e452f89b3aba55078660e309`.

| Source | Evidence |
| --- | --- |
| [task_children.rs](https://github.com/bobs-org/bob-cli/blob/125ba7fce9e8f9f6eae184b8a85ab3939c7d1b66/src/native/task_children.rs) | Existing authored/drawer/managed-link/managed-log/nested-task/req categories. Single-line candidates still need structural validation. |
| [task_reqs.rs](https://github.com/bobs-org/bob-cli/blob/125ba7fce9e8f9f6eae184b8a85ab3939c7d1b66/src/native/task_reqs.rs) | Recursive ownership, derived state, exclusion boundaries, depth bound. |
| [task_block_layout.rs](https://github.com/bobs-org/bob-cli/blob/125ba7fce9e8f9f6eae184b8a85ab3939c7d1b66/src/native/task_block_layout.rs) | Zones, note homes, insertion and tidy. |
| [drawer reader twin](https://github.com/bobs-org/bob-plugins/blob/d507182a4337cce0e452f89b3aba55078660e309/plugins/bob-ledger-tools/src/138a-task-drawers-twin.js) | Source/parent-aware drawer recognition shared across four plugins. |
| [req renderer](https://github.com/bobs-org/bob-plugins/blob/d507182a4337cce0e452f89b3aba55078660e309/plugins/bob-ledger-tools/src/264-plugin-task-reqs.js) | Document caching, viewport decorations, reading attributes, state labels, and click guards. |
| [drawer renderer](https://github.com/bobs-org/bob-plugins/blob/d507182a4337cce0e452f89b3aba55078660e309/plugins/bob-ledger-tools/src/264-plugin-task-drawer-marks.js) | Display-only line attributes, source-mapped Reading rows, toggles, teardown. |
| [renderer CSS](https://github.com/bobs-org/bob-plugins/blob/d507182a4337cce0e452f89b3aba55078660e309/plugins/bob-ledger-tools/styles.css) | Native marker suppression, SVG masks, active-line source reveal, owner ink, reading-mode placement. |
| [relation extension](https://github.com/bobs-org/bob-plugins/blob/d507182a4337cce0e452f89b3aba55078660e309/plugins/bob-ledger-tools/src/278-plugin-relation-model.js#L289) | Replacement begins after the list prefix; coordinate the new marker with the existing widget. |

### Reopen Log: a real coverage gap

`ManagedLogKind` in `task_children.rs` lists Schedule, Work, Rotten, and Cancel. The general log parser knows Schedule, Work, Rotten; Cancel is handled separately. Gmail already writes `📬 **REOPEN LOG**` through its own recognizer in [reopen_plan.rs](https://github.com/bobs-org/bob-cli/blob/125ba7fce9e8f9f6eae184b8a85ab3939c7d1b66/src/native/gmail/sync/reopen_plan.rs#L539). The accepted timestamp decision includes Reopen Log.

A read-only probe against the existing JavaScript navigation harness returned:

```text
  - 📬 **REOPEN LOG**  -> {type: "authored"}
  - 🥀 **ROTTEN LOG**  -> {type: "managed-log", log: "rotten"}
  - **REOPEN LOG**     -> {type: "drawer", title: "REOPEN LOG"}
```

This confirms a classification mismatch, not a reproduced vault-corruption incident. Include Reopen in the managed-role inventory, reserved-name policy, and vectors before promising all-log coverage. Audit classifier consumers: changing `authored` to `managed-log` changes scoop/split/tidy eligibility. Do not recognize arbitrary headings ending in “LOG”; explicitly decide any newly reserved spelling.

## 2. Is this a good idea?

Yes, with restraint. A tiny marker can distinguish scope, supporting material, connections, and history without taking over the task outline.

The risk is making every line emphatic. Calendar, hammer, rose, cross, mailbox, dependency chain, brick, incoming arrow, outgoing arrow, and folder would become a crowded icon dictionary. Separate colors for every kind would compete with task-type hues. Most precision belongs in existing labels.

Keep ordinary prose quiet. Give structural headers recognizable silhouettes, and log entries a small dash rather than another full icon. This should be a refinement, not a new task-card UI, Markdown syntax, or vault-wide cleanup.

## 3. Explicit requirement adjustments

1. **The dot guarantee applies to recognized rows in settled rendering.** Source mode, active source reveal, marks disabled, missing source mapping, and unknown syntax retain readable Markdown. A truthful fallback matters more than hiding every unexplained dot.
2. **Top-level means direct child of the owning task.** Notes under reqs remain dots. A nested real task begins fresh ownership.
3. **Define note bullet positively, not by drawer eligibility.** Preserve existing drawer stubs and pasted checklist payloads. Checkbox content under a note/drawer remains an ordinary checklist, not a req or a dot to replace.
4. **Separate placement from identity.** The root-note restriction is already a writer/tidy rule. Manual drift is repaired by that policy, not by painting or new typing hooks.
5. **Clarify link bullet.** Managed edge rows and sole task-reference stubs are visual link rows. Explanatory notes containing links stay notes; ordinary web/document links are not automatically task structure.
6. **Retain `^prj` and Cancel exceptions.** Project Notes lives in a section; Cancel Log stays first.
7. **Preserve source and history.** Consolidate duplicated header symbols only in rendering. Do not remove stored emojis, rewrite labels, or backfill timestamps.
8. **Start with Obsidian.** Design roles for reuse without silently expanding this into Mac Capture work. If parity is approved, Bob emits additive role metadata following its `req`/`drawer` annotations; the Mac must not parse another grammar.

## 4. Visual design

| Row | Mark | Treatment |
| --- | --- | --- |
| Real task, including nested `#task` | Existing task control | Own identity and behavior; outside this replacement. |
| Requirement | Existing diamond family | Preserve all derived states, including carried arrow. |
| Note bullet | Native dot | Prose under reqs, inside drawers, and permitted loose task notes; inline links retain their marks. |
| Drawer | Existing outline tray | Verbatim semibold title, fold count, empty-drawer treatment. |
| Managed link row | Outline link/chain | One family; text explains Depends-On, Blocks, Moved, Links, Linked From, legacy Sub-projects. |
| Sole task-reference stub | Existing resolved task-state ring in the marker slot | Coordinate with inline marks to avoid a duplicate ring. A carried req keeps its existing carried mark. |
| Log header | Outline history/clock-turn | Same shape for Schedule, Work, Rotten, Cancel, Reopen; text names the kind. |
| Log entry | Short horizontal dash | Quiet history mark, distinct from notes. |
| Authored numbered list/checklist | Native number/checkbox | Preserve ordering and checklist affordances. |

A visual family does not determine authority. `MOVED` is frozen history; BLOCKS and LINKED FROM are generated projections. Preserve their semantics and interactions.

A sole task stub borrows a state ring only after the existing resolver proves a unique task target. Unresolved/ambiguous targets keep the truthful native fallback. Do not copy the split planner's broad string heuristic as a rendering parser. `Review [[note#^task]] before shipping` remains a dot plus inline ring. A document-reference bullet remains note content.

Use the existing drawer/req scale: roughly a 0.95em marker slot and 0.10em apparent stroke for structural silhouettes. Start with a 0.35–0.4em log dash. These are proposed targets, not measurements. Align marks to the first text baseline; wrapped text hangs under text, not the icon.

Keep headers semibold and entries normal-weight. Reuse existing requirement/drawer ink and neutral theme ink for other structure. Do not encode new meaning only in color. Shape and labels follow the principle in [W3C's Use of Color guidance](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html).

Add no new boxes, rails, backgrounds, animation, or separators. Native indentation and folding already group the content. Quiet marks must remain legible in both themes and high-contrast mode.

### One header marker, not dot + emoji + icon

In the finished rendered state, replace the native dot and consolidate the leading managed-header emoji into the gutter glyph. Stored Markdown stays unchanged. Suppress only an exact source prefix whose role is known, never an emoji found somewhere in prose.

Coordinate relation prefix and widget so the marker and label share the first visual line. Preserve chip actions, links, tooltips, add buttons, and keyboard behavior. When a header is edited or cannot be fully painted, show its original source and native marker together.

This is the main visual polish beyond marker replacement. It needs explicit source-span/widget coordination, not text-stripping CSS. For log entries, mark the entry level. Further indented commentary remains note content unless the log grammar identifies another record; do not restyle every descendant based only on DOM ancestry.

## 5. Implementation recommendation

### Classify once, then paint

Extend the established recognition path rather than inventing a selector per visual case. The exact internal API is an implementation choice; this is the proposed model:

```text
TaskAnatomyRow
  owner: source task identity / line
  line and source spans
  role: task | requirement | drawer | managed-link | link-stub |
        log-header | log-entry | note | native-checklist | native-ordered | unknown
  kind: optional dependency/relation/log subtype
  source marker range and optional managed-prefix range
  parent, content context, optional req state
```

Separate **content role** from **source marker form**. Ordered numbers and real checklist controls must not disappear just because their enclosing content is note-like. Keep placement diagnostics separate from role: a loose note beside a req is still `note` even if tidy will relocate it.

Recognition should proceed from source context:

1. Establish fenced, quoted, commented, and frontmatter regions using the existing context machinery. Exclude fake bullets inside these regions.
2. Establish actual task boundaries and structural parents. Respect the configured task filter where the existing reader supports one; do not introduce another hard-coded approximation.
3. Recognize managed edge/log headers with established grammar and parent constraints, including Reopen and req-local Cancel Log. Recognized malformed managed rows must not become notes or drawers; keep raw text and no misleading interactive chips.
4. Recognize requirements with the existing forest/state logic, then true-case drawers with the existing direct-child recognizer.
5. Identify log-entry rows by recognized header ownership, not a timestamp regex. Both stamped and valid legacy entries need the same dash. Keep wrapped continuation lines with the entry.
6. Refine otherwise authored content into ordinary notes or link-only stubs; use the existing target resolver to decide whether a task-state ring is justified. Preserve real nested task boundaries and native checklist/numbered content.

Do not make one giant new parser or copy all writer code into the renderer. Reuse the existing pure fragments; share a small role vocabulary and conformance fixtures with Rust. Existing JS twins and byte-copy checks provide a practical precedent. `task_children` alone is insufficient because it classifies direct children, while this display also needs req-local notes, log entries, and stubs.

### Live Preview

Use CodeMirror line decorations/attributes for marker styling, as drawers already do. Use precise existing widget/prefix replacement integration where needed to remove duplicate header emojis. Do not mutate CodeMirror's content DOM in a global observer. Obsidian documents decorations for editor presentation, and CodeMirror explicitly distinguishes line attributes from content replacement. [Obsidian decorations](https://docs.obsidian.md/Plugins/Editor/Decorations), [CodeMirror decoration example](https://codemirror.net/examples/decoration/)

Cache classification against the document version, with access to complete ancestor context even when a parent is outside the viewport. Render visible rows. Reuse the cache for selection-only changes; selection may change source reveal but must not reparse the entire document. Invalidate on source, task filter, relevant target state, and supported feature-setting changes.

Keep line height and wrapping unchanged. Any future widget that changes vertical block structure must use the appropriate directly provided decorations; it cannot be bolted into a viewport-dependent pass. [CodeMirror reference](https://codemirror.net/docs/ref/#view.EditorView%5Edecorations)

### Reading view and embedded tasks

Use source-mapped list-item attributes and the existing Markdown postprocessor approach. Share the row model with Live Preview. Avoid deriving roles from flattened `textContent`, which mixes a header with its descendants and loses source distinctions.

Handle section offsets, partial task embeds, and popout windows explicitly. If the source mapping lacks the task's ancestor context, obtain that context through the existing source infrastructure or leave the item native. Never guess a role from a DOM row index alone. Repeated processing should be idempotent; unload/toggle must restore only this feature's own attributes and nodes.

### Coordinate marker ownership

The req checkbox renderer, drawer renderer, relation/dependency chip widgets, and inline task-link ring renderer already own overlapping presentation territory. Give each row exactly one marker owner. New rules must not paint over req states or create a second ring on a stub. Active-line reveal should also reveal the managed emoji again, with no clipping or caret trap.

Retain current preferences. New managed-row/log marks can default on while honoring existing independent drawer/task-link toggles. Avoid silently repurposing the existing drawer-only toggle to control unrelated marks. A larger settings consolidation is unnecessary for this feature.

Keep semantic labels in the accessibility tree; decorative SVGs should not create extra focus stops. Where text already names the role, do not make a screen reader announce it twice. Keep the existing requirement state explanation and readonly/click guards. Marker replacement must leave native list hierarchy, fold targets, text selection, copy, undo, links, and existing buttons intact.

### Delivery shape

1. Establish the row taxonomy and shared edge-case fixtures; close the Reopen classification gap deliberately.
2. Extend Bob Ledger Tools' current renderers with the link/log marks and single-marker header presentation. Preserve req/drawer machinery.
3. Add targeted real-Obsidian acceptance using the supplied screenshot's anatomy and a compact stress sheet.
4. Add the requested glossary and anatomy decision after the design is accepted, linking their governing decisions; update relevant contracts and regenerate memory with `sase memory init`.
5. Build committed plugin fragments, run appropriate checks, and deploy with the repository's required `bob plugins sync` workflow. No version bump or CLI flags are needed solely for this visual change. If a CLI/JSON break is introduced, apply the existing release-train policy and breaking-change marker.

This is a staged recommendation, not a SASE implementation plan or an approval request. It requires no destructive vault migration. A Mac parity phase, if chosen, should emit role annotations from Bob and verify the exact pushed SHA through the project's prescribed macOS CI workflow.

## 6. Acceptance criteria and risks

The main risk is incorrect semantics, not drawing SVG paths. A CSS-only implementation can look correct on the sample while wrongly changing a pasted checklist, a deeper bold note, an unresolved link, or a log nested under a dropped req.

| Acceptance case | Expected result |
| --- | --- |
| Screenshot anatomy in Live Preview and Reading, light/dark | Notes are the only native unordered dots among recognized normal rows; relation mark shares its label's first line; no duplicate header emoji. |
| Req-owner note, zero-req loose note, explicit drawer note | Correct dots; rendering changes no source or placement. |
| Req note, nested req, dropped req's Cancel Log | Note dot, existing derived req mark, log header and entry marks respectively. |
| Last req is dropped or carried | Task still owns a req; note home does not revert merely because no pending req remains. |
| Nested real `#task` | Independent owner; its reqs are not attributed to the outer task. |
| `^prj` with and without reqs | Existing project Notes section behavior remains intact. |
| All managed edge families, including MOVED and legacy Sub-projects | Non-dot mark without changing dependency, mirror, or frozen-record behavior. |
| All five log kinds and old date-only entries | Log header/entry roles recognized; no date rewriting. |
| Log-entry continuation and nested commentary | No extra marker on continuation; explanatory sub-bullet remains note content. |
| Inline task link vs sole-task stub inside/outside drawer | Dot plus inline ring vs one coordinated stub ring, when resolvable. No duplicate ring. |
| Missing/ambiguous task target | Current neutral fallback; no invented task state. |
| Pasted checklist, ordered list, ordinary web/document link | Native checklist/number/document-note behavior. |
| `__Title__`, ALL-CAPS prose, deep `**Title**`, malformed managed row | No false drawer or requirement; managed malformed syntax stays visibly raw. |
| Fences, quotes, comments, frontmatter, tabs, CRLF | Source-context correctness; no cross-boundary marks or offset corruption. |
| Active line, selection across marker, IME, undo/redo, fold/unfold | Source remains reachable, stable selection/copy, no surprise mutations. |
| Partial embed, viewport scroll, popout, plugin unload/reload | Correct ownership or native fallback; no orphaned replacement nodes. |
| Narrow pane, long wrapped relation/log line, zoom, forced colors | Consistent baseline/indent, no clipping, intelligible shapes. |

Use the current RQ/RL/drawer vector infrastructure for semantics. Extend the existing `obsidian-task-drawers-look-e2e.cjs` style of computed-geometry and screenshot checks: it already measures actual marker geometry and checks native-dot suppression. Also exercise relation-chip actions and inline link navigation; a pretty static screenshot cannot prove these survived.

There should be no vault read or command invocation per row, no whole-document rescan on each cursor move, and no persisted derived role fields. Compare large-note scroll/edit behavior against the unchanged baseline rather than inventing a performance number without measuring the current app.

Validation performed for this research: source and contract inspection, audited decision/glossary reads, screenshot inspection, and the focused JavaScript classification probe above. The design specimen is not an implemented rendering test. No full test suite, Mac build, or live Obsidian usability test was run.

## 7. Memory design: preserve the historical decisions accurately

I consulted the decisions roster and these governing records through audited reads:

| Accepted record | What the new anatomy strand must preserve |
| --- | --- |
| `decisions:task-reqs-are-met-with-their-task` | Structural ownership; derived met/moot; drop/restore/carry; notes under reqs; nonempty-on-birth Notes; promotion boundary. |
| `decisions:drawers-keep-their-names` | Whole-bold direct header; exact display spelling; case-insensitive identity; retirement of uppercase inference; lossless section round-trip. |
| `decisions:task-deps-are-depends-on-links` | Authored Depends-On source of truth; derived fields/mirrors; no inference from arbitrary links or transclusions. Its capture-link behavior has a newer supersession and must not be copied as current policy. |
| `decisions:task-log-entries-are-stamped-at-write` | All five kinds, one gesture/one minute stamp, tolerant legacy readers, no backfill. |
| `decisions:capture-bullets-mirror-the-task-block` | Draft/committed outline correspondence, as amended by req and true-case drawer decisions. Never revive its superseded ALL-CAPS grammar. |
| `decisions:existing-task-links-carry-notes` | Non-close existing-task capture links can file child notes using the shared grammar. |

I also read `decisions:consumption-keeps-notes-and-recorded-time` to check preservation principles. Its ledger-specific cleanup details do not belong in a task-anatomy strand. Likewise, the new strand should not become a duplicate catalog of every lane, freshness, Pomodoro, relation-label effect, or key binding. Include the decisions defining ownership, content roles, preservation, placement, and the visible structure; link out for detailed operational contracts.

The decision record should be a concise synthesis with explicit boundaries, not a historical claim that every implementation currently agrees. The Reopen gap demonstrates why. Reasons below are either recorded in the cited decisions or the rationale for this proposed synthesis; no missing historical motivation is invented.

### Proposed glossary strand: `glossary:note-bullet`

Suggested title: **Note Bullet**. Alias: **task note bullet**. Avoid the generic alias “note,” which already names whole vault documents.

Proposed body (publish after acceptance; this report does not edit canonical memory):

> An ordinary, author-owned bullet of supporting content: an observation, explanation, reference, example, or idea. It has no independent task identity and carries no requirement or managed-record meaning. In a task outline it keeps Obsidian's native dot. It may contain inline formatting and links, and may have further notes, quotations, code, or an ordinary checklist beneath it.
>
> A note bullet can live inside a [[task-drawer]], beneath a [[task-requirement]], or beneath another note bullet. On an ordinary task with no owned requirements, direct note bullets are its implicit Notes: no header is required. Once the task owns any requirement, task-level notes belong in its **Notes** drawer, created only when a note lands there; notes attached to requirements stay attached. On a project's `^prj` task, the Notes home is the project's `## Notes` section.
>
> A note containing a link is still a note. A requirement, drawer header, managed link row, sole task-reference stub, log header, or log entry is not a note bullet. A checkbox under note content remains an ordinary checklist item, never a requirement. Drawer eligibility alone is not the definition: splitting a drawer note can leave a link stub in its place. See [[task-split]] and [[decisions:task-anatomy-separates-scope-notes-links-and-history]].

This definition says what a note is before describing exclusions. It explains why the screenshot's req-attached note retains its dot, avoids conflating notes with tasks, and makes “implicit Notes” precise without inventing a stored container. Source-mode and disabled-rendering exceptions belong in the anatomy/display contract, not in a long glossary caveat.

### Proposed decision strand: `decisions:task-anatomy-separates-scope-notes-links-and-history`

Suggested title: **Task Anatomy Separates Scope, Notes, Links, and History**.

**Applies to.** bob-cli task-block readers/writers, Obsidian task rendering, and any client presenting Bob's task structure. The new marker implementation initially targets Obsidian.

**Claim.** A task is one real `#task` row plus its structurally owned outline. Content roles are derived from source syntax and parentage, never from capitalization alone, screen position, or decorative glyphs. A nested real task begins another ownership boundary.

- **Scope is requirements.** A checkbox directly beneath a task or another requirement, without `#task`, is a requirement. It becomes met or moot with its owner without completion writes; drop, restore, and carry retain their established semantics. Notes may attach to requirements, and a dropped requirement may own a Cancel Log. Checkboxes under notes/drawers are ordinary checklist content. Requirements never acquire separate task lanes, fields, planning identity, or stats.
- **Supporting content is notes and drawers.** A drawer is a direct non-checkbox whole-bold title, displayed verbatim and identified by its folded key. ALL-CAPS alone is not structure. Task-level notes use implicit Notes while an ordinary task has no reqs; after its first req, loose task notes are scooped into Notes in the same managed write. Req-attached notes stay attached; explicit drawer destinations win; Notes is born only with content. A project's `^prj` notes belong in its `## Notes` section. Existing empty authored drawers and reversible section mappings are retained.
- **Connections are explicit.** Depends-On is authored dependency input; its fields and BLOCKS are projections. LINKS is authored relation input; LINKED FROM is generated and can include mentions. MOVED is frozen history. Arbitrary prose links, stubs, and embeds do not become dependency declarations. Splitting a note may leave a link stub in its original drawer or outline position; carrying a req retains its carried form.
- **History is separate from notes.** Schedule, Work, Rotten, Cancel, and Reopen are managed logs, not drawers. New entries use the shared write-time minute stamp; legacy entries are never backfilled. Preserve existing log event semantics and entry ordering.
- **Writers preserve outline structure.** The broad order is Cancel Log, managed links, req subtrees, authored content, drawers, other logs. Link writers own their exact slots. Within-zone authored order survives; zero-req note/drawer interleaving and req-local interleaving remain supported. Placement is a writer/tidy rule, not a validity requirement or an editor rendering side effect. Capture mirrors the committed outline; promotion raises outer reqs to tasks and drawers to sections while preserving content and title spelling.
- **Rendered markers express role.** Ordinary unordered note bullets keep the native dot; recognized structural rows and log entries receive consistent non-dot marks. Real task/checklist controls and ordered-list numbers keep their native meanings. Marks do not change bytes, meaning, folding, selection, or actions. Source editing, disabled features, and uncertain mapping retain readable native Markdown.

**Why.** Requirements carry completion scope without creating another task; drawers preserve author vocabulary; explicit link rows avoid accidental dependency inference; history remains recognizable as records. These choices are already established separately in the records below. The new synthesis makes those boundaries available in one place and uses a small shape vocabulary to expose them at a glance.

**Rejected alternatives.** Treating every checkbox descendant as a req; inferring drawers from uppercase text; treating any task link as a dependency; putting reqs inside a drawer; forcing empty Notes onto every task; replacing the outline with cards; assigning a new emoji/color to every subtype; immediately rewriting hand-edited notes to achieve visual uniformity.

**Cost.** Several parsers/renderers must agree through shared vectors. Source views can differ from enhanced views. Legacy history and uncertain input keep readable fallbacks. Marker/prefix coordination adds complexity, and the Reopen registry must be brought into agreement.

**Reopens when.** Requirements need independent state or task fields; drawers need a representation beyond one title line; a new managed row cannot fit the role model; or real use shows the small marks do not improve scanning enough to justify their complexity.

**Evidence and links.** [[decisions:task-reqs-are-met-with-their-task]], [[decisions:drawers-keep-their-names]], [[decisions:task-deps-are-depends-on-links]], [[decisions:task-log-entries-are-stamped-at-write]], [[decisions:capture-bullets-mirror-the-task-block]], [[decisions:existing-task-links-carry-notes]]; current `docs/task-requirements.md` §3, `docs/task-drawers.md`, `docs/task-relations.md`, `docs/task-split.md`; this report, `research:202612/task_anatomy_marks_and_note_bullets__cdx.md`. Add the eventual accepted implementation plan/commit as evidence when this proposal lands.

This strand consolidates existing decisions without declaring them obsolete. Do not mark those records superseded merely because a summary now exists. If the approved implementation actually changes a policy, identify that change and apply explicit partial supersession to the affected old record. The new term and this strand are explicitly requested; use the memory-write workflow and regenerate memory after their final text is approved with the feature.

## 8. Recommended solution

**Implement a modest extension of the existing source-aware task renderer: native note dots; existing req diamonds and drawer trays; one link family for structural connections; one history family for log headers; and short dashes for log entries.** Treat sole task stubs through the existing truthful task-ring resolver, preserve inline-link notes, and keep native checklist/ordered-list behavior.

Consolidate duplicate header emojis only in rendered output, and fix the detached relation-marker alignment shown in the screenshot. Reuse existing note homes and tidy behavior, include Reopen Log deliberately, preserve source reveal and uncertain fallbacks, and validate semantics plus actual Obsidian geometry before shipping. Publish the concise Note Bullet definition and the anatomy decision as the durable explanation of those boundaries. This achieves the user's goal without adding new Markdown syntax, decorative noise, or a migration.
