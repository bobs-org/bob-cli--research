# Merge Beats into Outline: a unified view with explicit section reconciliation

Independent research by **cdx**, 2026-12-14. Task: `bob.md#^merge-beats-outline`. This report does not consult the other four swarm researchers or their reports.

**The cabinet merge is a good idea. The sync requirement needs a more precise model.** Build one Outline cabinet that shows the authored heading hierarchy and the beats associated with each section. Add a keyboard-first **Match sections** action. Treat a section as a container for zero or more beat records, not as a record itself. In the first version, matching changes album-side section mappings and explicitly selected schema additions; it does not generate or rewrite the manuscript.

The useful outcome is being able to answer, in one place, “What is in the draft, what material belongs here, and what still needs a decision?” A universal two-way synchronizer would make that answer harder by conflating planned structure, written structure, and coverage.

**What the task actually asks for.** I retrieved the task and its children through the read-only query `bob query --query 'TASK WHERE blockId = "merge-beats-outline"' --format markdown`. The task asks to merge Beats into Outline, add a button/keymap (tentatively `gB`)/CLI command to sync or match prose headings with album records, make this easy with very few keyboard gestures, add an album link beside the Outline title that works with Ctrl+L, make the relationship clearer from both ends, and distinguish sections represented in the album, in prose, or in both. The task also embeds `img/20261214_184110.png`; I did not inspect that image. The conclusions below rely on the task text, code, documented behavior, and live read-only data, not a visual assessment of that screenshot.

**Evidence and confidence.** I inspected bob-cli at `2f5437d2fa51433c25cc7135e6a34cecea8f7f19` and the opened bob-plugins checkout at `22e43ec87696003f3328d43f1856f16899df8beb`. I used `sase memory read` for the governing decisions and terminology, inspected the relevant Rust and JavaScript, and ran read-only commands against the current vault. I did not change application code, run UI acceptance tests, or modify vault notes. The proposed interaction and latency targets are recommendations, not measured improvements.

The live vault query found one prose binding: `sase_blog_zettel.md` feeds `sase_blog_contents.md`. At the time of inspection:

| Observation | Live result | Design consequence |
| --- | --- | --- |
| Authored headings | 14 | Outline must retain all authored headings. |
| Album section choices | 15, including the unheaded opening | Joining arrays by index is already incorrect. |
| Active beats | 71; 5 placed | One heading cannot mean one record. |
| Other beats | 2 seeds, 3 cut | The unified view still needs access to parked material. |
| “What is SASE?” | 10 active beats | Show record counts and expandable rows, not a binary record icon alone. |
| “SASE's Abstractions” | 0 direct beats, with eight child sections | An empty parent is valid, not a missing-record error. |
| Matching | 14 matched headings plus the opening; no beat attention notices | Today’s main benefit is consolidating navigation, not repairing a broken binding. |

These observations came from `bob prose cues sase_blog_contents -f json` and `bob prose outline sase_blog_contents -f json`. They are a dated sample, not a permanent statement about the vault. The actual key `plan` currently labels the Artifacts section, and `project` labels Agent Workbench: keys and displayed heading names already differ. Renaming keys from headings would be destructive churn.

**What is already implemented.** Outline is a view of the authored note. Its section entries include title, number, depth, heading level, input/output line positions, word count, stub status, and optional summary. Beats is a view of the album’s plan: choice identity and hierarchy, heading correspondence, anchors, folds, loose records, parked records, coverage counts, and problems. The two views overlap, but neither contains all of the other’s information. See the [prose outline model](https://github.com/bobs-org/bob-cli/blob/2f5437d2fa51433c25cc7135e6a34cecea8f7f19/src/native/prose/outline.rs) and [beat planner](https://github.com/bobs-org/bob-cli/blob/2f5437d2fa51433c25cc7135e6a34cecea8f7f19/src/native/albums/prose_plan.rs).

The current Beats plan enumerates **album choice preorder**, even though the cabinet documentation describes sections as following the post’s outline. Those orders agree in the observed draft, but the implementation does not guarantee that they agree after author edits. The authored outline’s top-level depth is 1 in this example, whereas album root choices have depth 0. Neither array position nor raw depth is a shared identity. A merge must choose which order it is presenting instead of inheriting whichever response arrived first.

Heading matching is already in Rust. `match_sections` compares normalized words, uses `prose.sections` exceptions, recognizes the preamble, selects the first duplicate heading, and records later occurrences. The JSON projection publishes matched text and line but **does not publish the duplicate occurrence list**. Duplicate information appears in album findings instead. Consequently, a client that only reads the existing `albums[].prose` object cannot reliably know whether an apparently matched section was ambiguous. This is a concrete reason for a small additive backend contract, not another JavaScript matcher. See [matching implementation](https://github.com/bobs-org/bob-cli/blob/2f5437d2fa51433c25cc7135e6a34cecea8f7f19/src/native/albums/prose_plan.rs#L953) and [projection and findings](https://github.com/bobs-org/bob-cli/blob/2f5437d2fa51433c25cc7135e6a34cecea8f7f19/src/native/albums/prose_report.rs).

The plugin already provides most needed interaction primitives: hintable heading links, disclosure buttons, record links, guarded status writes, optimistic display, refusal recovery, Undo, and a more powerful Beats sheet. Reuse those. The existing cabinet automatically collapses a section when its final active beat becomes placed. In a combined view, that must collapse only the beat details, never the authored heading or its child heading navigation. See [Outline renderer](https://github.com/bobs-org/bob-plugins/blob/22e43ec87696003f3328d43f1856f16899df8beb/plugins/bob-ledger-tools/src/249p-plugin-prose-note-card-outline.js), [Beats cabinet controller](https://github.com/bobs-org/bob-plugins/blob/22e43ec87696003f3328d43f1856f16899df8beb/plugins/bob-ledger-tools/src/241tn-plugin-cabinet-beats.js), and [shared beat rows](https://github.com/bobs-org/bob-plugins/blob/22e43ec87696003f3328d43f1856f16899df8beb/plugins/bob-ledger-tools/src/241tm-plugin-beats-rows.js).

**The governing decisions support a view merge, but constrain synchronization.**

| Decision consulted | Consequence for this task |
| --- | --- |
| `decisions:prose-albums-bind-one-authored-note` | The album binds one prose note; reverse discovery is derived. Album behavior writes zero manuscript bytes and reports heading drift. |
| `decisions:placement-facts-live-on-the-record` | Role, host, cue, and order remain record facts. Status changes preserve them. Do not infer coverage from heading existence. |
| `decisions:prose-notes-are-owned-prose` | Authored text remains the author’s work; this task must not silently turn prose into a generated projection. |
| `decisions:album-subtracks-nest-by-choice-parent` | Choice parents already define album structure. New choices and reparents can affect tracks, indexes, walks, and editions. |
| `decisions:album-editor-reorders-stay-among-siblings-structure-changes-are-explicit` | The existing Schema Card distinguishes order changes from parent changes; preserve that explicitness in reconciliation. |
| `decisions:album-tracks-are-stored-projections` | `bob albums sync` remains the track writer. Reconciliation must not invent a second track-writing path. |
| `decisions:album-choices-carry-descriptions`, `decisions:album-fields-carry-descriptions` | Adding a choice needs a description or an explicit null opt-out; do not fabricate editorial meaning from its title. |
| `decisions:card-editors-cover-authored-type-fields` | Prefer existing mapping fields and typed operations over introducing YAML-only linkage fields. |
| `decisions:cabinets-absorb-catalogs-at-render-time` | Keep fixed cabinet conventions and no nested card scroller. Its stored-catalog rule does not mean that derived prose Outline must get a stored callout. |

These are the current constraints, not reasons to abandon the task. A future explicit manuscript insertion command could be useful, but it would require a narrowly revised decision rather than being smuggled into “sync.” This report proposes no memory edits.

**Critique of the proposed requirements, with changes called out.**

1. **Keep the merge, but merge the view rather than the ownership model.** One Outline cabinet can show both written structure and planned material. It should still be a useful plain outline on an unbound note or when album support is unavailable.
2. **Change “match headings with records” to “match authored headings with album section choices, then show their records.”** This is the main semantic adjustment. There are zero-to-many records per section, and a beat need not have a heading of its own. A link to a record means “material assigned here,” not “this is the exact passage that realizes it.”
3. **Change “sync” to an explicit, previewed reconciliation action named Match sections.** Exact matches can be displayed automatically without writing anything. Resolving an unmatched choice can update the existing `prose.sections` mapping. Creating a choice is a separate, explicit proposal. Do not silently copy structure in both directions.
4. **Do not auto-create records or mark them placed.** Both actions require an editorial decision. A heading is not evidence that its associated beats have been covered; similarly, written prose with no album beats is perfectly legitimate.
5. **Add ambiguity and freshness states to the requested three-way distinction.** “In prose,” “in album,” and “both” are not sufficient when multiple headings normalize to the same words or two cached reports describe different drafts.
6. **Keep `gb` and the existing Beats sheet.** The sheet is a working surface for reordering, hosting, cue editing, and multi-record gestures. Consolidating cabinets does not justify losing that focused workflow. Use tentative `gB` for Match sections only after testing the actual key routing and user mappings; absence from a source search is not proof that the key is free.
7. **Keep the album link and add reciprocal derived navigation.** Beside Outline, show a real internal link such as `Album: SASE Blog Zettels`. On the album card, make the existing binding visibly link to the prose note with a small coverage summary. Derive both from the same binding; add no back-pointer to the prose file.

**Recommended display.** Retain the cabinet name **Outline**, its stable bottom content position, and the `-1` behavior. Its closed summary can read `14 sections · 5/71 beats placed`; the album link remains visible while collapsed. Keep Snapshots and Properties independent. The new header has separate controls for disclosure, album navigation, Match sections, and Open beats, with accessible names. Clicking the album link must not also toggle the cabinet.

When open, list every authored heading in document order and indentation, with existing summaries, approximate word counts, and stub indicators. A matched heading adds a coverage label and an independent beat disclosure. Anchors and folds retain their existing presentation. The unheaded opening is a distinct Opening row when it carries prose or mapped beats. The following is a schematic, not a rendered prototype:

```text
Outline   Album: SASE Blog Zettels ↗       Match sections   Open beats

Opening                       ~210 words       0/2 beats placed
▸ 1. What is SASE?             to write         0/10 beats placed
▸ 2. How I use SASE            to write         0/9 beats placed
  3. SASE's Abstractions       umbrella         no direct beats
    ▸ 3.1 Prompt language     to write         0/5 beats placed
    ▸ 3.2 Memory              to write         0/5 beats placed
...
Plan sections without headings (when present)
Needs a section (when present)
Parked: 2 seeds · 3 cut                     Open beats
```

The schematic’s “umbrella” wording is illustrative; the implementation can retain the existing policy of omitting a parent’s misleading “to write” indicator. Do not recalculate or roll up word and beat counts in the renderer. Existing section counts are direct counts, not subtree totals. If a later design wants rollups, expose and label them separately.

| Row state | Display and action |
| --- | --- |
| Heading plus matched choice, with beats | Heading jump, beat disclosure, counts, record links. |
| Heading plus matched choice, no direct beats | Valid empty container; retain children. No warning and no implied need to create a record. |
| Heading without a matched choice | `No album section`; offer optional Match or Add section. Written-only material is allowed. |
| Choice without a heading | Show in `Plan sections without headings`, retaining album hierarchy, beats, and choice identity. Offer Match heading. No fake manuscript jump. |
| Missing or invalid record section | Preserve the existing unsectioned/problem group. Never drop the record from the view. |
| Duplicate or conflicting match | `Needs matching`; show candidate headings with ancestor context. Do not duplicate the same records beneath every candidate. |
| Parked records | Keep a visible count and keyboard route into the existing sheet; do not count them as active work. |
| Unavailable or stale album data | Preserve authored Outline. State that beat details are unavailable or updating; do not portray missing data as zero beats. |

Authored order governs navigation in this cabinet. Album choice order continues governing the canonical story plan, generated tracks, indexes, and the Beats sheet. When their hierarchy or order disagrees, disclose that fact in Match sections; never reorder the album as a side effect of viewing the note. This is a deliberate presentation adjustment and should be documented explicitly.

**Keyboard behavior should be simple and testable.** Keep ordinary links and buttons in a nested list/disclosure structure. The heading title jumps; the adjacent button opens beat details. Ctrl+L must discover visible heading links, record links, and the album link. Enter/Space on a disclosure must toggle it without navigating. Avoid assigning `role="tree"` merely because the display is indented: a true ARIA tree requires coordinated arrow navigation and focus behavior that a collection of independently actionable links does not get for free. The [W3C disclosure pattern](https://www.w3.org/WAI/ARIA/apg/patterns/disclosure/) specifies button semantics and expanded state; its [tree-view pattern](https://www.w3.org/WAI/ARIA/apg/patterns/treeview/) documents the additional keyboard model.

`gB` should open a small reconciliation sheet at the caret’s section. `j`/`k` or arrows move between discrepancies, Enter opens the suggested choice, `/` filters candidates, and Esc/q/Ctrl+[ back out according to existing sheet conventions. Text inputs keep letter keys as text. For one clear mapping change, aim for `gB`, Enter to accept the named mapping, then Enter to apply the visible preview. That is a proposed interaction budget, not a guarantee for ambiguous cases. If everything already matches, report that immediately and write nothing. Adding a described section or changing hierarchy may legitimately require more input.

Obsidian’s own [Outline documentation](https://obsidian.md/help/plugins/outline) describes heading navigation and drag rearrangement. Reuse the navigation expectation, but do not borrow drag-to-rearrange for the combined cabinet: it would be unclear whether a drag moves manuscript text, a section choice, or a beat. Keep those editing gestures in their existing explicit surfaces.

**Backend design: one alignment result, existing write owners.** A small Rust alignment layer should combine the full authored outline with the existing beat plan from the **same note bytes**. It should retain heading occurrence identity, choice identity, direct record membership, all unmatched items, source revision, and explicit duplicate/conflict diagnostics. Reuse `post_outline`, `heading_words`, and the existing planner; do not implement matching or story ordering again in the plugin.

One plausible additive public command is `bob prose align NOTE`. It would produce a read-only human report by default, and `-f/--format json` would provide the same alignment data used by the plugin. A guarded apply mode can accept explicit selected actions with `-w/--write` and an expected revision (`-e/--expect`); the exact request-envelope spelling should follow the existing typed-command conventions. This is a proposed command, not something currently available. The existing `bob prose outline`, `bob prose cues`, and `prose_albums_v1` shapes should retain their meaning. Advertise any new contract explicitly, for example `prose_alignment_v1`.

The new result should contain the complete authored heading sequence, references to corresponding album choices, nonmatched choices, ambiguity candidates, and the existing beat plan or stable references to it. A full, lossless result matters more than exposing a single flattened list that silently discards one side. Use heading occurrence IDs scoped to the reported source revision, not line numbers as permanent identity. Keep stored choice keys stable.

For a straightforward first implementation, allow these actions:

- **Match existing choice to a unique heading:** propose an existing `prose.set` mapping update while preserving other exceptions and choice labels. If the derived match already exists, there is nothing to persist.
- **Add a section for a selected authored heading:** propose `choice.add`, a description, and explicitly previewed parent/order placement. Offer a nonblank section summary as editable description input where appropriate; otherwise request a description or explicit undescribed opt-out. Do not create a beat along with it.
- **Keep unmatched:** leave prose-only headings and plan-only sections visible without forcing convergence.
- **Open the existing editor:** use the Schema Card for structural repairs and existing record tools for beat assignment. A bulk reconciliation can compose those typed operations later, but should not bypass their invariants.

The existing string-valued `prose.sections` mapping cannot durably distinguish two headings with identical normalized words. A picker must not pretend otherwise. In the initial contract, duplicate targets remain unresolved until the author makes them distinguishable, or selects a different unique heading. Persisting occurrence/ancestor selectors would be a separate schema extension requiring validation, editor support, and compatibility work. Likewise, two choices selecting the same heading must remain explicitly distinct or be flagged for review, rather than being silently merged.

A future **Insert missing heading** action could preview an author-requested Markdown edit in the editor, but it is outside the recommended first release. It changes the accepted zero-write rule for bound prose. It must not copy record bodies into the post, introduce managed regions, or make a heading rename bidirectional. Deletion, rename, reorder, and reparent propagation are also out of the initial reconciliation default.

**Concurrency is the main engineering risk after semantics.** Today, Bob Prose can obtain a snapshot from the live editor buffer while the album report reads the saved note. Bob Prose snapshots carry a local generation counter; the album plan has a separate digest. Those values do not certify that the heading lists describe the same source. See [the Bob Prose snapshot service](https://github.com/bobs-org/bob-plugins/blob/22e43ec87696003f3328d43f1856f16899df8beb/plugins/bob-articles/src/035-plugin-look.js) and [album-side file read](https://github.com/bobs-org/bob-cli/blob/2f5437d2fa51433c25cc7135e6a34cecea8f7f19/src/native/albums/prose_report.rs).

The combined read service should therefore request a coherent alignment for one source revision, including unsaved buffer text through an internal read-only transport when available. Cache it and subscribe to both prose changes and affected album/record changes. Cabinet painting must remain synchronous and spawn no process. Coalesce refreshes, retain the last usable rows with an updating state, and do no whole-vault scan for each keystroke. If the initial rollout cannot supply coherent alignment, retain plain Outline plus the existing separate Beats access until it can; do not use fuzzy cross-snapshot joins as a substitute.

For Match sections apply, first settle/save relevant editor buffers using the established write-session machinery, then refresh the preview. At commit, revalidate the prose bytes, album schema, binding uniqueness, and any records that the operation depends on. A stale preview produces no partial change. Reuse the existing album operation planner, file guards, and exact inverse operations. Generated pages remain a subsequent `bob albums sync` responsibility, with saved-but-sync-failed treated as saved local work rather than an invitation to replay the mutation. Preserve the existing guarded record-write, stranded-fold, and Undo paths for beat actions.

**Implementation seams and rollout.** This is a moderate cross-repository feature, not a CSS-only cabinet rename. The basic display is small; reliable matching, source coherence, and refresh behavior account for most of the risk.

| Area | Existing seam to reuse or extend |
| --- | --- |
| Authored headings and measures | bob-cli `src/native/prose/outline.rs`, `post_outline.rs`, and section parsing. |
| Canonical beat ordering and alignment | `src/native/albums/prose_plan.rs`, especially `match_sections`; `prose_report.rs` for additive read data. |
| Album mutations | `src/native/albums/update/{prose_op,ops,plan,run,protocol}.rs`; use existing `prose.set`, `choice.add`, `choice.set`, and `choice.move` semantics. |
| Cached read ownership | bob-plugins Bob Prose `035-plugin-look.js`, existing album report subscriptions, and a narrowly scoped shared alignment cache. |
| Combined rendering | `249p-plugin-prose-note-card-outline.js`, `249n-plugin-prose-note-card-host.js`, `249o-plugin-prose-note-card-foot.js`, and shared `241tm-plugin-beats-rows.js`. |
| Status changes and Undo | `241tn-plugin-cabinet-beats.js` and existing record-update/batch services. Do not duplicate the writer in a new component. |
| Arrangement workflow | Keep `242sd`–`242sh` Beats-sheet modules and their entrypoints. |
| Navigation and configuration | Preserve `outline` cabinet identity, fixed ladder position, and hintable links. Define how existing `cabinets.beats` defaults behave when the standalone cabinet disappears; explicit `outline` policy should win. |

The similarly named `241tb-plugin-cabinet-records.js` currently supplies **Track Card** Outline behavior. It is not the Prose Card renderer. Keep track behavior isolated rather than changing the wrong shared-looking provider.

Land a read-only, capability-gated alignment contract first, then the combined cabinet with existing beat actions, then the Match sections sheet and guarded apply path. This sequence keeps each change reviewable while still delivering the requested command and keymap in the completed task. On older CLI versions, keep existing behavior. On supported versions, do not render duplicate Beats and Outline cabinets. Removing the standalone cabinet must not remove `gb`, the progress pill, or record-card entrypoints.

Plugin work must edit source fragments, rebuild generated entrypoints, pass the repository’s checks, and deploy with `bob plugins sync`. Do not edit deployed vault plugin files. Any CLI flags need short aliases and help/completion coverage under `cli_rules.md`; existing command spellings remain compatible. This research has performed none of those implementation or deployment actions.

**Acceptance checks that justify the design.**

| Case | Required result |
| --- | --- |
| Current SASE draft | 14 authored headings plus its opening; 71 active beats and all parked records remain reachable exactly once in the relevant groups. |
| Ordinary prose without an album | Existing plain outline, word counts, summaries, findings, and keyboard jumps remain usable. |
| Headings/choices added, removed, or reordered independently | Both sides survive in the model; authored navigation order remains correct; no implicit schema or manuscript write. |
| Parent with no direct records; populated descendants | Parent remains visible and is not falsely called complete or erroneous. |
| Duplicated normalized headings or competing mappings | Explicit ambiguity; no silent duplicate record rendering or write to an arbitrary occurrence. |
| Numbering, punctuation, Unicode, ATX/Setext headings, fenced text | Shared parser and matching rules; correct heading navigation and no code-fence false positives. |
| Unsaved edit, external record edit, second binding, or edit after preview | Refresh or guarded refusal; no mixed-revision join presented as certain; no partial mutation. |
| Place/cut/park, stranded folds, Undo, close during a write | Existing safeguards hold; undo restores the affected records; prose bytes are unchanged. |
| Ctrl+L and keyboard-only flow | Album and record links are discoverable, disclosure does not navigate, focus survives repaint, and `gB` works without a mouse. |
| Cold cache, API failure, disabled/reloaded plugin, split panes | Outline still works; no empty-data-as-zero lie, duplicate cabinet, lost focus, or cross-note result. |
| Large outline and repeated refresh | No process spawn or vault scan during paint, no nested scroller, no unbounded repeated decoding. Measure before claiming a latency improvement. |
| Apply, repeat, and Undo | Apply is guarded; repeating reconciliation is a no-op; inverse operations restore album metadata when still valid. |

Useful existing suites include bob-cli `tests/cli/albums_prose.rs`, `albums_story.rs`, `albums_update.rs`, and the planner’s unit tests; bob-plugins `test-ledger-tools-cabinets-beats.cjs`, `test-ledger-tools-beats-sheet.cjs`, `test-ledger-tools-prose-note-card-stub.cjs`, `test-command-mode-beats-surface.cjs`, and `obsidian-beats-e2e.cjs`. Extend behavior coverage there rather than writing tests that merely mirror a new renderer. The existing Beats E2E already checks unchanged post bytes and exact record restoration after undo; retain that standard.

**Alternatives considered.** Keeping both cabinets but adding cross-links is the lowest-effort improvement, but leaves the duplicated section navigation that motivated the task. Replacing Outline with the existing Beats cabinet loses unmatched authored headings, prose summaries, and measures. Creating a record for each heading adds empty editorial objects and breaks the observed many-to-one workflow. Full bidirectional synchronization needs stable heading identity, rename and delete semantics, conflict resolution, and a new ownership decision; it is disproportionate to this request. A fully custom treegrid adds keyboard and focus complexity without clear benefit over the existing disclosures and focused Beats sheet.

The two genuine product decisions to settle before implementation are whether the user accepts the section-choice interpretation of “corresponding record,” and whether any manuscript insertion is actually wanted. My recommended defaults are the interpretation and scope stated here. The research can support a decision without treating either open question as permission to build a synchronizer.

**Recommended solution.** Build a single **Outline** cabinet that preserves the complete authored outline and reveals the existing record-based beat plan beneath matched sections. Add a visible, Ctrl+L-compatible album link and reciprocal prose navigation on the album. Keep the Beats sheet for arrangement. Deliver **Match sections**, tentatively on `gB`, backed by one coherent Rust alignment result and a previewed, guarded `bob prose align` operation that changes existing album mappings or explicitly selected section choices. Preserve unmatched material, surface ambiguity, and keep all prose bytes and placement statuses untouched. This meets the useful intent of the task with a clear mental model and a substantially smaller maintenance burden than automatic two-way sync.
