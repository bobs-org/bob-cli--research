# What does this link mean?

**Required task relation descriptions · bob-cli-15m · cdx · 23 December 2026**

**Build it.** Give each relation label one short, editable definition. Show it when someone is choosing a label and let them inspect it wherever that label appears. Keep the sentence about **meaning** separate from Bob’s live account of **what will happen**. A person deciding between *duplicate of* and *superseded by* needs both. In this vault either choice can cancel a task and move its dependents.

The biggest design risk is interrupting the person who knows exactly which label to use. A familiar label should cost zero extra keystrokes. Only a missing definition needs a new interaction, once per distinct label. Keep making a plain link as easy as today.

For a quick decision, see the [sample definitions](#proposed-copy-for-the-default-list), [interaction sketches](#interaction-design) and [rollout](#rollout-and-proof). The [engineering handoff](#engineering-handoff) maps the behavior to all three repositories.

## How much work is this?

I compared the default list with the read-only `bob relations list -a -f json` on this host, using installed Bob `0.10.0+214.gf4227af`. I counted the returned rows and summed their `count` fields. I used aggregate label data and made no vault edits. The scanner’s cache can affect this snapshot. It tells us how many links carry each phrase, but cannot tell us which gestures created them or how many tasks actually closed. The full response had no warnings, zero-use rows or spelling variants.

| What the catalog reports | Keys | Labelled links | Share |
| --- | ---: | ---: | ---: |
| All | 17 | 527 | 100% |
| Currently configured to cancel, complete, merge or offer | 7 | 464 | 88.0% |
| Currently configured to cancel, complete or merge | 6 | 460 | 87.3% |
| Three most common labels | 3 | 450 | 85.4% |
| Hidden | 6 | 6 | 1.1% |

The groups overlap. The default list contains **10 rows**. Six more are hidden, each used once, and one is the system’s `recurred from`. A backfill based on the picker alone misses seven keys. Conversely, editing 527 stored edges would be wasted work. With three system defaults below, the current review queue could be just 14 definitions. A deliberate first pass is practical at this size.

### Proposed copy for the default list

Use a source-to-target sentence. In the UI, **A** is the source that owns LINKS and **B** is its target. Show real task names in the example line. The definitions below are editorial drafts for review, especially *extended by* and *idea for*. Link frequencies cannot tell us the author’s intended boundary.

| Stored label | Links | Suggested definition | Current policy cue |
| --- | ---: | --- | --- |
| implemented by | 321 | B delivers the change A asked for. | Completes A · moves dependents |
| superseded by | 76 | B replaces A with a newer approach to the same goal. | Cancels A · moves dependents |
| inspired by | 53 | B sparked the idea for A. The work can stand on its own. | — |
| merged into | 26 | B absorbs A’s work so it can continue in one place. | Merges A into B |
| verified by | 20 | B provides the evidence that A’s acceptance criteria are met. | Completes A · moves dependents |
| extended by | 9 | B builds on A’s result and takes it further. | Completes A · moves dependents |
| duplicate of | 8 | A and B describe the same work. B is the copy to keep. | Cancels A · moves dependents |
| starts after | 4 | A is a natural next step when work on B pauses or finishes. | Offers A |
| notes from | 2 | A contains the notes taken during meeting B. | — |
| idea for | 1 | A proposes a possible improvement to B. | — |

These cues summarize configuration. Actual verdicts depend on the direction, gesture, task state and destination. On an already-closed source the correct cue might be “Stays Done · link only.” Keep that verdict authoritative. On a historical chip avoid future-tense promises altogether. Don’t infer that a hidden label is disposable or that it was created with `||`. For the six hidden singletons, show the existing wording privately during review and ask for its meaning. Avoid automatic guesses from task text.

## Adjustments to the brief

1. **Require a definition per normalized label.** This covers typed, hidden, one-off, configured and generated labels. Plain unlabelled links remain valid. Mentions, dependencies, MOVED history, and generated inverse wording have no separate authoring obligation.
2. **Enforce on new uses.** After rollout, a managed add or relabel to an undefined key needs a definition, including reuse of an old gap. Existing text, unchanged edges, unlink, archive, reconciliation, sync and recovery remain usable. Hand-authored Markdown can always introduce a gap. Surface it for repair and keep mirroring. A vault-wide rejection would block unrelated work without making free text enforceable.
3. **Display according to the task.** Show definitions directly when deciding, and on keyboard, pointer or touch inspection on dense reading surfaces. Give static output one explanation per distinct key. Keep raw Markdown, copied links, command arguments, replacement strings and commit subjects unchanged. The intended exception is incidental references in logs and raw source. Every interactive label needs a way to inspect the definition.
4. **Save vocabulary explicitly.** Saving a definition is its own clearly named action. It survives a discarded draft. Accepting a suggestion, typing, previewing, hovering or pressing Escape never saves anything. This small trade-off avoids a second mutation protocol inside capture and gives CLI, Mac and Obsidian the same repair operation.

## Interaction design

### See the difference before pressing Return

Use the existing live sentence, with small A and B markers aligned to its endpoints. Give the active label a stable text area directly under that sentence. Keep the list compact and let the meaning change in place. Here is a proposed state with an explicit selection and illustrative tasks.

```text
🪢 Relation                                       6 hidden  ⌃H

 A  Export as PDF     duplicate of  →   B  Add PDF export
    A and B describe the same work. B is the copy to keep.

    dup│
  › duplicate of                ⇄ duplicated by        8    ⇥

    ⊘ Cancels “Export as PDF” · moves eligible dependents
    ⇥ Accept    ↵ Use selected    ⌃D Hide    ⌃R Rename    esc Back
```

Use the existing mint accent for the relation and the existing selected-row tint. Set the definition in ordinary sentence case, the same size as readable supporting text, aligned to the first task name. Keep status colors and icons for consequences. No new pill, gradient or explanatory icon per row. Reserve two lines at typical widths. Wrap the whole sentence with large text or narrow panels, scrolling the list first. The Mac list currently caps at **156 points** (`CapturePanelView.swift`, `RelationLabelPromptCard`). A mandatory paragraph in every row would consume much of the browsing area. In the wider Obsidian manager, full second lines make side-by-side comparison by eye easy.

The detail follows exactly what **Return** would use. Give priority to the explicit selection, then Bob’s fresh typed row. With empty input, keep the plain-link sentence. The top suggestion can carry a separate, labelled “⇥ …” preview of its definition. If the user types `dup`, Tab might accept *duplicate of* while Return would create *dup*. Show “New label ‘dup’ · ↵ Define” and the Tab preview separately. Never show *duplicate of*’s cancellation as the effect of *dup*. Pointer inspection can reveal another row’s detail without changing the active key or Return behavior.

Keep Ctrl+N/P, Tab, Return, Ctrl+D, Ctrl+H, Ctrl+R, flip, undo and back behavior. A flip swaps A and B, retains the chosen phrase, and refreshes direction-dependent verdicts. A stale response must never attach another key’s meaning to the sentence. An invalid label or a hard effect refusal still leads with its reason. A definition cannot make a forbidden action legal.

### Define at the point of need

```text
🪢 Define “tests”

 A  Run smoke test     tests  →   B  Export report
    When should I use this relation?
    A checks that B works under realistic conditions.│

    Saves for every use of “tests”, even if you discard this draft.
    ↵ Save definition                         esc Back
```

- Enter this mode on deliberate acceptance of a valid missing key, including clicks and Tab. Never interrupt a partial query. Retain label, query, selected key, direction, targets, caret, one-off flag and draft generation. Focus one text field. Here `~`, `=`, quotes and pipes are prose. Respect marked text and the existing Back gestures.
- Save through Bob, refresh the row and revalidate the original context. Return to the same selected row ready to accept. **Saving cannot link, cancel, complete, merge, or auto-submit.** Clear pending submits and stale confirmations. A stale draft, lock failure, validation error or conflict keeps recoverable input and offers retry. An explicit “Edit definition” action in the card and manager supports corrections, including hidden rows. Keep it outside the selectable option.
- A pasted or restored draft can bypass the card. Return one actionable issue per missing key in draft order, with item and byte span where available. “Define ‘tests’ to finish this link” opens the same field. Resolve duplicates once, rerun the settled preview, and require the original submit gesture. Keep the draft intact on failure.
- **Reading a mirror.** If B shows *duplicated by A*, open a small anchored card on the label with the canonical sentence “A Export as PDF → duplicate of → B Add PDF export” and its definition. Use the original key even if the inverse is itself a separately authored label. Keep the task chip’s normal click, Mod-click, preview and unlink controls. For an unknown inverse, retain the current “→ this” format. A broken or stale link keeps its diagnostic above the explanation. Use a tap/focusable pill, a stable accessible description and an Escape-dismissable popover that stays open when the pointer enters it. Don’t require a mouse or a long press.

### What informed this design

[GitHub’s label workflow](https://docs.github.com/en/issues/using-labels-and-milestones-to-track-work/managing-labels) separates the name and its usage guidance. [GitLab’s label documentation](https://docs.gitlab.com/user/project/labels/) illustrates a trap for Bob. Inline creation there can leave the description for later. That would recreate gaps at Bob’s most common authoring point. [Jira’s link types](https://support.atlassian.com/jira-cloud-administration/docs/configure-issue-linking/) distinguish inward and outward phrases. Bob already derives that phrasing. A single forward definition plus an example avoids maintaining two accounts of the same link.

The W3C [listbox guidance](https://www.w3.org/WAI/ARIA/apg/patterns/listbox/) favors concise option names and separate controls. The [combobox pattern](https://www.w3.org/WAI/ARIA/apg/patterns/combobox/) explains keeping input focus while exposing the active row. In Obsidian associate the active option with the detail via `aria-describedby` and test actual announcements. On Mac expose the same text as a separate accessible value or detail, preserving the keyboard hint. Test VoiceOver for duplicate speech. Follow [WCAG’s hover and focus guidance](https://www.w3.org/WAI/WCAG22/Understanding/content-on-hover-or-focus.html) for transient explanations. These sources inform the design. Usability still needs to be tested with both clients.

## Storage and behavior

### Options I would reject

| Approach | Appeal | Why I would pass |
| --- | --- | --- |
| Put prose in LINKS, mirrors or a new capture suffix | Each link is self-contained | Duplicates copy across history, complicates escaping and parsing, and makes a wording correction a vault rewrite. |
| Add a field to each effect mapping in config | Convenient for the seven policy labels | Misses free-form and hidden labels. Today unknown mapping keys can reject an effect entry. A mixed-version rollout could silently lose a close policy after a warning. |
| Maintain a separate shared YAML dictionary or a second config overlay | Easy to hand-edit | Adds another sync, precedence and rename problem. Mac would still need a Bob writer, and typed creation would still need an editor. |
| Generate text from the inverse or effect | Instant coverage | “Cancels source” cannot distinguish a duplicate from a replacement. An inert label may have no inverse. Automatically invented copy would give false confidence. |
| Warn forever, or exempt one-offs | Cheap initial rollout | Every undefined new label can reappear in history, including hidden ones. A one-off is a visibility choice. |

### One new event, independent of visibility

Use the existing per-host `.bob/relations/<host>.jsonl` journal. Add a v1 `relation_label.define` event. Bob remains the only writer. For example, the proposed serialized payload is

```json
{"v":1,"ts":"2026-12-23T13:40:00-05:00","host":"mac","kind":"relation_label.define","key":"tests","name":"tests","definition":"A checks that B works under realistic conditions.","via":"bob-mac-capture"}
```

- **Identity.** Use `relation_label_key` and the existing normalization rules. No new case, Unicode or punctuation equivalence. Keep `label` as the phrase, use `definition` for its meaning, and call it “Description” or “When to use” in UI. `docs/task-relations.md` §16 RV1 already reserves “description” for task text. The incoming phrase stays display-only. Never look up a key by reverse-translating an inverse.
- **Copy.** Prefer one short sentence that distinguishes the closest alternative. Proposed cap of 160 Unicode scalar values after trim, with copy usually under 90. Reject blank, multiline, control and unsafe invisible direction overrides. Render literally, including markup-like input, via text nodes or verbatim text. Escape shell display through the existing completion protocol. Keep definition validation separate from the 40-character label grammar. Older readers accept some long labels that writers refuse. Permit describing a verified existing legacy key without making it valid for new insertion.
- **Fold.** Use the existing deterministic order by timestamp instant, host, path and line, last valid definition wins. Keep a separate map of definitions and their event identities beside the hide preferences. This is critical. Today `has_explicit_state` affects visibility during rename and `Prefs::names()` can add zero-count rows. Defining a word must never change hidden state, ranking, counts, spelling, search text, effects or suggestions. In JS use a `Map` or null-prototype dictionary for arbitrary label strings. Skip malformed events with bounded warnings and keep the last good value.
- **Unused definitions.** Resolve by exact key even before any link exists. List these separately in management or an additive `unused_definitions` collection on `--all`. They do not create suggestion rows. This prevents an abandoned one-off definition from appearing as a visible suggestion. Existing journal-only visibility rows and configured overlays keep their current eligibility. Check the internal hide-with-unused-label path too. It must not create an undefined zero-use label. Allow hiding an already observed legacy gap for cleanup.
- **System defaults.** Supply reviewed fallback text for Bob’s `recurred from` (“A is the next occurrence of B”), `recurred to` when stored (“B is the next occurrence of A”), `merged into` and `notes from`. Preserve recurring-chain exclusions. Share defaults in fixtures or generated data across Rust and the JS reader. Allow user definitions to override general defaults. Keep system chain wording read-only. A custom meeting or merge label needs an actual definition before producing a new edge. Check at setup/preflight and again at the writer. Queue failures stay retryable. Preserve the meeting writer’s inert-label guard.
- **Durability.** Use the existing lock and append discipline, re-read under lock, reject a stale expected event for edits, make repeated identical saves idempotent, return the folded text, and report failures honestly. No empty-string deletion. Never use a placeholder sentence to satisfy the requirement. Local optimistic checks cannot prevent disconnected hosts from choosing different definitions. Deterministic fold plus recoverable event history is adequate here. Document that editing a definition changes the interpretation displayed on historical links. A new meaning deserves a new label.

### Rename is the awkward case

Preview both meanings and the resulting definition, alongside counts, visibility and effect warnings. Include the definition revisions in the client’s preview signature and recheck inside the transaction. A spelling-only rename keeps the definition. A move to an undefined new key normally carries the source definition. A merge keeps the target definition if present, with an explicit preview of what differs. Keep the existing visibility transfer rule independent. If both sides lack text, define first. A definition-only destination doesn’t by itself mean that there are links to merge. If the provisional destination wording differs, show it and require an explicit choice before applying.

A true `rename --reverse` swaps endpoints. Require a reviewed destination definition for a new key. Never move a directional sentence unchanged by accident. For a same-key reversal show the existing definition and require deliberate confirmation of symmetry. Ordinary editor direction flips continue to keep the phrase. Warn if an old key still configured to generate links will need a definition after the move. Do not rewrite config silently.

Encode the resolved definition disposition in the **same** rename event and verified commit, including reversal. The current normal and reverse writers emit indistinguishable rename payloads. Use an additive field to record the choice and replay it deterministically. An old event must not fabricate prose. Moving a definition removes its old binding unless an old row deliberately remains, such as retained visibility history. If an old name resurfaces without a binding, flag the gap and leave the old name independent. Verify fold results as well as note spans. Revert and crash-recovery tests must cover the journal too.

## Engineering handoff

These are proposed interfaces. Evidence below is from **bob-cli** `ada0801c`, **bob-plugins** `99a81b61` and **bob-mac-capture** `a9e58662`. Paths in the next three subsections are relative to each source repository.

### Bob owns the rule

Add `bob relations define LABEL TEXT` under the existing vocabulary group, with `-f/--format` and the internal client identifier. Make the result useful to both humans and machines. “Saved ‘tests’ · 3 links use this definition” needs no special explanation. Keep bare `bob relations` read-only. Present missing counts and an actionable review list via `bob relations list -a`. Audit the union of scanned LINKS keys, explicit visibility rows, the four effect lists, and configured producer keys, deduplicated before filtering or limiting. Distinguish “all defined” from “scan incomplete.” Manager changes must not alter the meaning of existing list counts.

Give v1 label rows additive `definition` and `definition_state` fields. Suggested states are `defined`, `builtin`, `missing` and `unavailable`. Absence of both fields means an older producer. Advertise feature support even on an empty catalog. For example

```json
{"label":"duplicate of","key":"duplicate of","definition":"A and B describe the same work. B is the copy to keep.","definition_state":"defined","cancels_source":true,"moves_dependents":true}
```

One resolver should decorate each **final** label row, including typed matches and overlays. Use `existing_label_definition` for an already-linked target and `previous_label_definition` where an old value is shown. For many repeated references, carry one response-local dictionary keyed by Bob’s canonical keys, with key references on the rows. Never attach all definitions or hidden names to unrelated drafts. Do not use `disabled_reason` as the only signal for a missing definition. A repairable choice needs an active Define action. A hard refusal remains disabled. Use distinct error codes such as `relation_definition_required` and `relation_definitions_unavailable`, with a human remedy, key and source position. Never treat an IO failure as an invitation to overwrite.

| Bob source under `src/native/` | Design consequence |
| --- | --- |
| `task_relations/{label,inverse}.rs`, `relation_labels/{mod,scan,journal,write}.rs`, `pref_journal/mod.rs` | Preserve the tolerant reader and stricter writer. Join fresh journal facts after the cached scan. The 60-second scan TTL must not delay a definition edit. |
| `relation_labels/{cli,rename,reverse}.rs`, `vault_rewrite/mod.rs`, `config/relations.rs` | Decorate the final list including zero-use policy rows. Keep policy parsing independent. Extend both rename event emitters and the existing post-write verification. |
| `capture_complete/candidates.rs` around 3245 and 3471–3620, `model.rs`, `render.rs`, `shell.rs`, `completion/providers.rs` | Cover already-linked targets, all four overlays, exact typed and hidden matches. The typed row replaces the ordinary row. Decorate it too. Keep shell insertion bytes unchanged, append definition to display detail, preserve consequence and refusal filtering. |
| `capture/plan.rs::typed_relations`, `capture/relations_close.rs::plan_item_relations`, `capture/relation_gesture.rs`, `task_relate.rs` | Collect keys once across items, project subrows and draft references. Gate actual added/relabeled updates after in-memory resolution and before close effects. Use the same planner on dry run and commit, including `bob task relate -l`. One refusal aborts the whole batch. |
| `capture/relations.rs`, `capture/commit.rs`, `capture/output.rs`, `capture/pull_in_copy.rs` | Include definitions in human output and JSON for labelled updates, old/new values, hides, offers and held reasons. Keep the post-success one-off hide and its retry warning. A newly required definition cannot use that best-effort path. |
| `task_recur/spawn.rs`, `task_merge/command.rs`, `capture/transfer.rs`, `highlights_ref/{meeting_birth,sync,meet/output}.rs` | Cover generated occurrences, merge retirement including configured transfer labels, and meeting reading tasks including deferred ingest. Only check where an edge is actually being created. Include meaning in generated relation summaries. |

Keep a small folded definition snapshot independent of the note scanner. Use one lazy load per relevant request. Cache by journal file set and fingerprints if needed, refresh on successful writes and sync changes, and revalidate affected keys on real writes. Keep the parser syntactic. For an editor span expose Bob’s canonical key or range and join the current draft’s definitions from the settled response. Do not scan notes or spawn an extra process on every keystroke. In particular, a typed key being absent from the scanned catalog is insufficient evidence of a missing definition.

### Obsidian

- In `plugins/bob-ledger-tools/src/`, extend `147-relation-label-model.js` and `172-plugin-relation-labels.js`. The plugin folds events itself and exposes a fixed set of v1 row fields. Add a direct lookup by stored key for historical chips and typed or configured labels, plus desktop `define` through the existing Bob subprocess bridge. A partial journal read must not replace good data with an empty map. Use change notifications, refresh after writes and recheck on opening or returning to the app. Verify sync from another host, including changes under the hidden directory.
- In `146-relation-chip-model.js`, `153-relation-widget.js` and `282-plugin-relation-render.js`, decorate both Reading view and Live Preview. Invalidate visible chip models when a definition changes with no note edit. Preserve height, collapse behavior, mention cards and stale-link diagnostics. Resolve by `chip.label` even when displaying `chip.inverse`.
- In `plugins/bob-navigation-hotkeys/src/`, use `storedLabel` in `304-relation-stage-view.js` for incoming rows. Carry the field through the projections in `428-picker-relation-label-vocabulary.js` and `429-relation-label-management.js`. Add “Needs a description” filtering and “Edit description” in the existing manager. Use a stable selected key across refreshes. Include definitions for typed, configured, hidden and temporarily hidden rows, current links, relabel and rename previews.
- **Guard the writer too.** `426-picker-relation-stage.js::commitRelationLabel` can branch early to merge or moving-close handlers before a local edit. Gate before those branches and defend local added/relabeled changes in `594-plugin-relation-edit.js::applyRelationEdit`. Revalidate before minting IDs or persisting. Keep manual edit mirroring (`594a`) independent. Use `task-status-cycler/src/089f-successor-relation-copy.js` and successor views to expose the same explanation on offers and held reasons. On mobile permit reading and use of defined labels. Missing ones get a clear desktop repair path and a plain-link option only when legal.

### Mac capture panel

- Decode the optional data in `Sources/CaptureCore/CaptureModels.swift` on both `CaptureCompletionCandidate` and `CaptureRelationLabelInfo`, relation updates and preview metadata. Use `BobProcessClient.swift` for explicit saves. Keep Swift free of vault reads and grammar inference. In `CompletionRowContent.swift`, cover the general relation completion and “Already linked” badge, using the existing detail treatment for field and choice descriptions as a precedent.
- In `Sources/BobMacCapture/CapturePanelModel.swift`, use the existing selected-or-fresh-typed rule. The hidden candidate reconstruction near line 21086 copies only a subset of fields. Preserve definitions through that conversion and the ghost path. A hidden list row lacks the current task’s verdict. Reuse the typed probe on deliberate acceptance if necessary, never on navigation. Also audit merge cues. The inspected `relationLabelSourceEffect` handles complete, cancel and offer, while Bob sends `merges_source` too.
- Update `CapturePanelView.swift` for the selected detail and rename preview. Handle editor focus and IME in `RelationLabelField.swift`, `CaptureKeyCommandRouter.swift` and the controller. Reuse generation checks for saves, rapid edits, pending Return and flips. Provide editor inspection at the active label span and a full definition in the settled preview. Cover `CaptureRelationshipPresentation.swift`, `CapturePullInChoice.swift`, `CaptureRelationHeldPresentation.swift` and `CaptureSuccessorPresentation.swift`. For transient receipts keep the summary short with the definition in an accessible detail or include a short second line when there is no inspection path.

## Rollout and proof

1. **Ship readers first.** Both Rust and JS currently classify unrecognized event kinds as malformed. Land tolerant readers and optional fields before the first new event. Show unavailable data distinctly from a true gap. Old Bob should keep working with an updated Mac. An older client cannot enforce a new writer rule, especially a local Obsidian writer. Inventory and update all writers before claiming enforcement.
2. **Turn on explicit authoring and review.** Show missing counts by key, link count and current effects. Review the seven high-impact meanings first, then the rest including hidden rows. Before enforcing, run a fresh full audit across the relevant configurations, verify system defaults and resolve unreadable inputs. An empty filtered result is insufficient. The aim is zero missing keys without changing a single task line. No definitions were written for this research.
3. **Enable the managed-write requirement.** Treat refusal of formerly valid CLI drafts as a breaking behavior change and mark it with `!`. Keep schema additions optional. Update `docs/task-relations.md` §§10, 12, 16–23, the link guide’s first-use examples, capture help, shell completion and both client guides. Keep the read and repair path through rollback. Never delete journal events on downgrade.

### Acceptance tests worth insisting on

| Exercise | Pass condition |
| --- | --- |
| Cross-client parity | Extend `tests/fixtures/relation_labels/vectors.json` with normalized spellings, Unicode, exact hidden and zero-use keys, long legacy labels, two hosts with tied timestamps, malformed events and definition-only keys. Rust and JS agree. Swift decodes real old and new Bob fixtures. |
| Safety | Compare scratch vault bytes around dry runs, failed batches, hand edits, double-pipe labels, missing definitions in project rows, same-draft targets, a moving close and a merge. No partial edge, status, ID, hide or definition writes. A previously explicit save survives. Existing-label results and replacement bytes match baseline. |
| Independence | Edit the definition of a hidden, effectful key. Both chip directions and the open panel refresh, visibility and existing policy stay the same, and no Markdown changes. Test ordinary rename, case change, merge with conflicting text, reversal, reappearing old key, stale preview, rollback and revert. |
| Usability | With a keyboard only, distinguish *duplicate of* from *superseded by*, try `dup` with Tab versus Return, define a new one-off, cancel from each step, and recover a pasted draft. Exercise narrow width, large fonts, light/dark, VoiceOver, touch and an unavailable provider. No clipped consequence or accidental confirmation. |
| Responsiveness | Compare before/after Mac measurements with `scripts/dev/bench_capture` and `Scripts/capture-perf-report`. Keep p95 first picker open ≤100 ms, local filtering ≤16 ms and settled preview ≤150 ms. Check payload growth, zero processes on navigation, one request per existing lane per keystroke, and no per-chip scans. |

Use the existing CLI capture parity suites, plugin chip and navigation rendering tests, Swift relation panel and flip tests, plus actual macOS builds and CI for implementation. The sketches are proposals and the timings are the project’s existing budgets. I inspected source and catalog data without running interactive clients or prototype benchmarks.

**Governing decisions.** Storage and lifecycle follow `decisions:relation-label-prefs-live-in-per-host-journal`, `decisions:relation-label-hide-is-suggestions-only` and `decisions:relation-label-rename-rewrites-history`. The new event extends the current vocabulary of events. Interaction follows `decisions:relation-card-tab-accepts-ctrl-d-hides`, `decisions:relation-equals-alias-and-flips`, `decisions:mac-capture-is-a-thin-client` and `decisions:capture-keystrokes-have-latency-budgets`. The closest precedents are `decisions:album-choices-carry-descriptions` and `decisions:album-fields-carry-descriptions`. This proposal goes further by requiring repair before a new managed use, justified by the small measured catalog and the prevalence of consequential labels.

## Recommended solution

**Adopt one editable, source-oriented definition per label in Bob’s existing relation journal.** Put it beside the live example and keep Bob’s consequence visible. Teach the same meaning on incoming chips, in the label manager, in the capture panel and in terminal output. Start with readers, review the small vocabulary, then require a definition on every managed addition or relabel, including one-offs. Keep historical links readable and plain links effortless. The success test is simple. Bryan can tell which task survives before pressing Return, and using a familiar label takes exactly as many keys as it does today.
