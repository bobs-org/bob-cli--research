# Bulk capture dependencies · Let me pick the task I just wrote

**Design research for `bob.md#^local-dep-capture-syntax`** · cdx · 21 December 2026

**Yes, build it.** When I type `Publish &`, the most useful result may be the line I wrote five seconds ago. Put that line in the existing **Depends On** picker. One selection can give the earlier task a temporary name such as `%as:copy` and insert `&:copy` on Publish. I should be able to paste the result into the CLI, stash it, change its destination, or insert another task above it without changing what it means.

The task asks for dependencies within one bulk capture and leaves the interaction open. The following syntax and screens are proposals. The measurements and examples marked *current* use bob-cli `12682e39a` (grammar 52). I also reviewed bob-mac-capture `e706c6413`. I consulted the requested task through a read-only Bob query. All capture experiments used a separate synthetic vault.

## The interaction worth shipping

Imagine planning a release in one sitting. Type this much.

```text
@bob
- Draft announcement
- Check links
- Publish &
```

The panel stays at its usual eye line. The ordinary relationship card opens with a small group above **This note**.

```text
⛓  Publish depends on…

   This draft                                      2
 › Check links                                2   bob
   Draft announcement                         1   bob

   This note
   …existing vault rows…

   ↩ Use Check links           Adds %as:links and &:links
```

Press Return, type another `&`, filter for “draft”, and press Return. Here is one possible set of suggested names.

```text
@bob
- Draft announcement %as:announcement
- Check links %as:links
- Publish &:links &:announcement
```

The editor remains ordinary text. A quiet preview explains the consequence in reading order.

```text
3 tasks                                            bob
  1    Draft announcement
  2    Check links
  3    Publish                                 Blocked
       ⛓ Waits for  2 Check links  ·  1 Draft announcement
```

The numbers are wayfinding aids. The **names** bind the tasks. Insert “Pick a date” between items 2 and 3 and Publish still waits for exactly those two tasks. Rename “Check links” to “Verify every URL” and `&:links` still works. Delete that whole item and Bob should underline `&:links` and refuse to file anything.

**Discoverability is the feature.** The first edit takes the familiar `&` and one acceptance when the intended row is selected. No trip to another line, separate ID prompt, diagram, or trip through Obsidian. The CLI and paste path get the same notation. For someone who already names tasks, this is the entire lesson.

```text
@bob
- Check links ^links
- Publish &:links
```

## What already works and what is really missing

*Current.* The following works today. This is also the immediate workaround.

```text
@bob
- Check links ^links
- Publish &bob:links
```

Bob can see an earlier staged task given its note and block ID. The same is true across notes. If you think of the outcome first, `Publish @dev^ship` followed by a blank line and `Check links @bob *dev:ship` also works. This matters for the design. Bob already understands the graph, both authoring directions and transactional writes. The gap is **finding and naming an unsaved task without guessing its future vault identity**.

In a read-only census of `bob.md`, 87 non-completed, non-cancelled rows matched `contains(T.text, "#task")`, 67 had a block ID, 14 had a `T.dependsOn` field, and 8 of those 14 also had `T.scheduled`. Just 5 of the 14 contained the literal string `bob__` in that field. This is one note's current state, with a string check for a possible local target. It cannot tell us capture frequency, capture order or even how these links were made. It does suggest three useful checks. Respect existing IDs, allow a different destination, and keep scheduling independent of the new syntax.

### Experiments on the current build

I used `bob capture-parse -f json`, `bob capture-complete --cursor <UTF-8 byte offset> -f json`, and `bob capture -n -d -f json` with stdin. I repeated selected cases, including the graph matrix below, as actual writes confined to the scratch vault. It had empty `## Tasks` sections in `bob.md` and `dev.md`, Tasks status settings from `tests/reconcile_cache.rs`, and a day file with a placeholder for link tests.

| Probe | Observed result | Design consequence |
| --- | --- | --- |
| List above, caret just after `Publish &` | Correct owner and picker context, **zero** candidates in the empty vault, even with `^links` above | Completion needs a separate source of rows. |
| `Sketch @bob` then `Ship @dev &bob:sketch` | Missing ID. With an existing matching vault ID, the full locator can instead succeed against that old task. | Guessing a title slug can create a valid, wrong edge. Local lookup must stay closed. |
| `Ship @dev &bob:sketch` before `Sketch @bob^sketch` | Item 1 fails. Swapping the items works. | Keep the sequential planner. |
| `Sketch ^sketch` in an ordinary blank-line item, even with `@@bob` | The free caret token stayed in the body. `@^sketch` needed a route. A task-list bullet accepted the trailing `^sketch`. | Blindly appending `^id` is unsafe across draft forms. |
| `&1`, `&^`, `&.`, `&-1` | Incomplete prerequisite queries. `&:links` and `*:links` at eligible edges instead failed with an empty-note diagnostic. | Use the empty note slot. Keep query strings searchable. |
| `Build ^build` then `Ship &bob:build` in a list | Ship got `[?]`. With mirrors enabled it also got a generated `^ship` despite the absence of a top-level `block_id` on its item. | Track the writer's identity, never infer it from just one output field. |
| `Ship ^ship` then `Build *bob:ship` in a list | Same dependency direction. Ship also got a `[fresh:: …]` stamp through the existing-target path. | The two authoring orders have observably different side effects. |
| Append a separate `@bob:ship` link to a draft that blocked `^ship` on `^build` | The later link dropped the new prerequisite. The earlier result still described a blocked birth. | Preview the final state and surface the drop. |

**Exhaustive small case.** I generated all 64 subsets of the six possible directed edges between distinct tasks A, B and C. The order stayed A, B, C, each under `@bob` with a typed ID. For each pair, put the operator on the later bullet. Use `&bob:earlier` when the later task waits and `*bob:earlier` when the earlier one waits. Independently check every two- and three-node cycle. For each draft run dry and real capture from the same clean preimage, then restore it.

| Expected | Current result |
| --- | --- |
| 25 acyclic graphs | All 25 committed the exact requested Depends-On pairs, reverse BLOCKS pairs and blocked owner set. |
| 39 cyclic graphs | All 39 returned a cycle error in preview and execution. All Markdown preimages matched after refusal. |
| Freshness check on the 25 successes | In every case the fresh tasks were precisely the targets of `*`. Seventeen drafts used that direction. |

This tests the existing full locators, with ordinary new tasks, default mirrors and no intervening operations. It is a useful oracle for the proposed syntax. **Every ordering of a task graph is expressible using earlier targets** because either endpoint can carry the operator. That claim concerns edge direction only. The freshness result rules out promising identical history for different gestures.

A successful two-note write for Design, Copy and Publish produced these actual managed lines under three tasks. Bob projected `[dependsOn:: bob__art, dev__copy]` on Publish.

```text
bob.md   Design   ^art        🧱 **BLOCKS:** [[dev#^publish]]
dev.md   Copy     ^copy       🧱 **BLOCKS:** [[#^publish]]
dev.md   Publish  ^publish    ⛓️ **DEPENDS ON:** [[bob#^art]] • [[#^copy]]
```

**A separate reliability finding.** At this revision a task list with `- Draft copy %xyz` reported `unknown_directive` in the editor but succeeded in dry run and a real scratch write with the token silently removed. A bare `%` and repeated `%n %n` also slipped through dry run. The list branch at `capture_language/item.rs:876–937` discards an item-resolution error via `.ok()` before returning early. I filed `bob-cli-11u`. Test this boundary before adding a naming directive. A misspelling must never quietly lose the user's intent.

## Alternatives and adjustments to the request

The strongest lower-cost option is to add draft rows that insert today's full `&note:id` and add a real ID to the producer. It would reuse the grammar and nearly solve this for short routed lists. Its disadvantages become visible after the first edit. Moving the producer to another route leaves a stale locator, an inbox item may acquire a route purely to host the ID, and a name chosen from a preview can collide on commit. Most importantly, deleting the producer can leave a locator that refers to an unrelated vault task. A distinct draft reference earns its place by making that last failure impossible.

| Alternative | Attractive property | Test that changes the decision |
| --- | --- | --- |
| `&1`, `&-1`, “previous” | Fewest characters for a chain | Insert, delete or reorder a bullet, or expand several template values on one line. A valid number may silently point elsewhere. Some forms also take over picker queries. |
| Match a title or its inferred slug | One visible edit | Two “Review” tasks, a renamed title or changed slug rules. Use fuzzy text for finding a task only. |
| Declare an explicit permanent ID for every task | Easy to explain in one routed list | The user has to pre-plan identities for incidental tasks. Plain inbox and inherited destinations get awkward. |
| Arbitrary forward references with a second dependency pass | Reads naturally when starting with an outcome | A close, link, promotion or move between the two tasks can now see the wrong state. A late edge may recreate a deliberately dropped dependency. Reordering the items also changes session semantics. |
| Infer edges from indentation or list order | No syntax | An ordinary checklist becomes a chain. Existing child notes and requirements already have meaning. |

Two outside precedents support the distinction between lookup and storage. [JSON:API Atomic Operations](https://jsonapi.org/ext/atomic/) lets a later operation refer to a prior creation by a local identity, with ordered, all-or-nothing processing and error locations. [Todoist Sync](https://developer.todoist.com/api/v1/) resolves temporary IDs inside a request and returns their mappings, though its batch can partially succeed. Bob already has a stronger write contract. [TaskJuggler's dependency syntax](https://taskjuggler.org/manual/depends.html) is a useful example of scoped names for prerequisites. A single draft scope is sufficient here. None of these precedents establishes a preferred keystroke for Bob.

### Requirements I would change or add

1. **Make selection the primary experience.** Manual syntax is the portable representation. Ship CLI, help, error recovery and the Mac picker together as a usable feature. A syntax-only release would solve the least painful part.
2. **Allow both directions, with earlier targets only.** Keep `&` for “I wait for” and `*` for “I block”. Teach the reverse gesture for outcome-first drafts. Never flip the gesture automatically. In particular, `*` can confirm the earlier task and consume its live links.
3. **Keep the first release to items that create one addressable task.** Include blank-line items, ordinary task lists across headers, inbox, `@@`, explicit routes and qualifying template expansions. A true new Pomodoro-linked task may participate under its current link guard. Exclude project creations with multiple outputs, merge targets, fan-out runs, requirements, notes, references, existing-task actions and session operators as draft names. Retain existing locators everywhere. Restrict the item *using* a local name to a single new task initially too. Editing existing owners through local names can wait for explicit demand, especially given project and ledger effects.
4. **Keep storage and policy unchanged.** No local labels in notes, new graph database, automatic scheduling, local `!` completion, parent selection or `~` relationships. Ordinary non-blocking associations can continue to use relations. An actual prerequisite matters because it can remove a task from today's work.

## The proposed language

| Spelling | Meaning |
| --- | --- |
| `%as:copy` | Name the task created by this line for this draft only. |
| `&:copy` | This task waits for the earlier task named `copy`. |
| `*:copy` | This task blocks the earlier task named `copy`. |
| `&bob:copy`, `*bob:copy` | Existing vault locator behavior, including already staged tasks. |

**One effective name per task.** An explicit `%as:name` wins for local use. Otherwise an explicitly authored new-task block ID supplies the name, including `@route^id`, eligible `@route:id` and list `^id` or `:id`. A generated ID never implicitly declares a name. A task with `@dev^api %as:server` is called `server` in this draft and still gets `^api` on disk. The name never demands that Bob mint a particular ID.

Use Bob's block-ID alphabet, ASCII letters, digits and hyphens, nonempty and exact case. Even `&:2` means the literal name `2` and requires it to be declared. Do not offer numeric names by default. `%as` and `%as:` need a name. Keep the exact retired `%a` error. Let the `%` menu teach **Name in draft** beside other task directives. I favor the readable `%as:` over `%:` because an out-of-context stashed draft should explain itself.

**Scope and ambiguity.** Collect names over the entire expanded draft, across destinations. A reference must have exactly one eligible definition and it must precede the owner. Duplicate explicit `%as` declarations, multiple names on one line, and explicit names colliding with another task's effective name are errors. Two legal `^copy` IDs in different notes stay legal until a local reference needs to distinguish them. Name one explicitly to disambiguate, or use the full locator. No preference for the nearest or same-note match. No fallback to the vault, even when it has an exact ID. An unused, unique `%as` is harmless and requests no ID. Show a quiet unused hint after settling, so removing the last edge never forces a cleanup step.

**Placement.** Accept `%as` at a task-producing line edge with the other line-owned directives. A note beneath a task cannot name another task. Admit `&:` and `*:` wherever the corresponding relationship already belongs to the eligible owner, including an admitted child tail. Preserve existing middle-of-sentence text, escaping, star emphasis and list protections, code, wikilinks, quoted locators, opaque SASE payloads and session syntax. Keep the short prefixes incomplete and open the relevant picker. Exact names are complete. While typing a possible prefix, keep the picker open and suppress the doomed dry run. An unmatched name is a repairable draft diagnostic and a hard failure on submit. Prefix matches never commit.

**Useful compositions**

```text
@bob
- Sketch interaction %as:sketch
- Build picker &:sketch %as:picker
  - Keep the caret in the current line
@dev
- Write tests &:picker &bob:fixture
- Publish screenshots &:picker
```

Here `&bob:fixture` assumes that task exists. Repeating the same resolved prerequisite through local and full forms has the current idempotent effect. Source order controls each direction's order. Keep the existing `&`-before-`*` execution order within a mixed item.

```text
Publish release notes @dev %as:release

Verify links @bob *:release

Check screenshots @bob *:release
```

Both checks block the release. If the release was created with a live link, show what will be removed. This is a good reason to lead the tutorial with prerequisite-first `&`.

### How errors should feel

| Situation | Copy and recovery |
| --- | --- |
| Just typed `&:` | “Choose an earlier task in this draft.” No error flash. |
| No matching name | “No task named ‘art’ in this draft. Pick a task or add %as:art to an earlier one.” Offer a reviewed replacement for a close match. |
| Duplicate name | “Two tasks are called ‘art’ on lines 2 and 5. Give one a different draft name.” Highlight both definitions. |
| Forward `&:art` | “Artwork comes later. Move it above Publish, or name Publish %as:ship and add *:ship to Artwork.” Keep edits explicit. |
| Self or cycle | “Publish can’t wait for itself.” For a cycle show “Publish waits for Proof, which waits for Publish” with both source lines. |
| Non-task declaration | “This line writes a note. Put %as:art on the task line.” |
| Lost identity during staging | “Artwork moved or changed during this capture. Review the draft.” Refuse if Bob cannot prove the new endpoint. |

Names follow the text when pasted or stashed. Deliberately reusing a deleted name in edited text will bind to the newly declared task. There is no hidden object identity across edits. The picker should reserve dangling reference names when inventing new suggestions so it cannot make that choice accidentally.

## Implementation that preserves Bob's behavior

The governing decisions are `decisions:capture-sigils-say-where-what-how`, `decisions:capture-task-directives-are-line-owned`, `decisions:capture-star-blocks-existing-tasks`, `decisions:task-deps-are-depends-on-links`, `decisions:capture-link-drops-blocking-deps`, `decisions:fresh-confirms-at-birth`, `decisions:task-lanes-are-sticky`, `decisions:mac-capture-is-a-thin-client` and `decisions:capture-keystrokes-have-latency-budgets`. The most useful contract sections are “Adding prerequisites”, “Blocking existing tasks”, “Bulk templates” and “Task blocks” in `docs/capture.md`, plus sections 5, 13 and 14 in `docs/task-dependencies.md`. Source paths below are relative to `src/native/` in bob-cli unless qualified.

### 1. Parse once per surface and share the binding rules

- Add a task-scoped declaration to `capture_language/directive.rs`. Carry it with the task's line markers. In `capture_language/dependencies.rs`, classify an unquoted, immediately empty note slot for `&` and `*` only, inside the existing protected-range, modifier-run and escape machinery. Keep `!:`, `&"":x`, `~:x` and malformed path validation unchanged. The low-level scanner is shared with `!`, so relaxing `validate_note` globally would be unsafe.
- Represent a reference internally as a tagged choice such as `Vault(locator, block_id)` or `Draft(name)`, retaining raw token and byte range. Audit `ItemDependencySet`, both ownership paths in `capture_language/item.rs`, `editor_parse.rs` and `completion.rs`. A local-only modifier must trigger the same target checks and incomplete states as a vault one. Keep one source-ordered sequence per direction until resolution.
- Build a small shared index over typed **items** after ordinary/list framing, template expansion, classification and route inheritance. `capture_language/draft.rs` has distinct `parse_ordinary_draft` and `parse_template_expansion` paths. The latter parses instances separately. Resolve names across instances only after collecting them all. Preserve `capture -E` parity and map errors back to row, value and source range. Offer no edit that would rename every generated row by changing a shared template body. Suggest expanding first for interactive edits.
- Key the index by effective name and keep source identity and line information. A header is metadata, each ordinary task-list bullet owns one item and a child note contributes no ordinal. Fan-out can repeat an internal index. Template values can share a physical line. Use an internal unique occurrence key, with human numbers solely for presentation. During editing return needs and diagnostics. Strict execution validates before staging any item.

### 2. Bind to a real staged identity at creation

The key boundary is `capture/plan.rs::plan_capture_batch_inner`. Preflight marks exactly which earlier items need real IDs. Leave the ordinary ordered loop intact.

```text
index declarations and references, validate, mark referenced producers
for each item in its original position
    resolve local targets from already staged creations
    plan the ordinary item, requesting one ID if it will be referenced
    record the resulting canonical path and block ID against its occurrence
settle normal moves, relationships and previews
commit once through the existing guarded batch
```

1. Extend `needs_new_task_id` near `capture/plan.rs:4905`. Reuse `capture/blocks_mirror.rs::mint_staged_block_id`, including when BLOCKS is disabled. Honor typed IDs first and coalesce snooze, star, dependency mirror and other mint reasons into one ID. Set the dependency owner's block ID before cycle checks. Keep a local mint reason separate from the directional mint reports. Avoid reserving an ID for an unused label. Protect later explicitly requested IDs in the known destination when choosing generated ones, or reject a real collision with both source lines. Never silently rename an authored ID.
2. Extend the birth tracking in `capture/batch.rs:471–498` with a mapping from the occurrence to its exact canonical `(relative path, block ID)`. Its current set can prove a creation occurred, but cannot tell which draft name owns it. Carry the mapping through `remap_created_task` and final inbox routing, including ID changes. If identity disappears, is replaced or cannot be proved, refuse. Never recover using the title or a stale line number.
3. Feed the verified exact pair into the normal resolution path. Factor a resolved-path branch into `capture/dependencies.rs::resolve_prerequisites` and `capture/blocked_tasks.rs::resolve_blocked_task_target` to bypass basename lookup for draft names. Keep staged lookup, writability, closure, project guards, plain-relation overlap, deduplication and graph checks. `&` may name a now-closed prerequisite under existing rules. `*` needs an open editable target. Do not pass a fabricated note string through the catalog. Preflight alone cannot prove there is no cycle involving vault tasks.
4. Keep `plan_new_task_dependencies` and `plan_blocked_task_writes` authoritative. The latter can link the new blocker before consuming the old target's live link, preserve authored notes and transfer commitment up to Next. Preserve that ordering. Reuse `capture/commit.rs` preimage validation, staged-file install and rollback. No per-item subprocess, early write or repair sweep. Preview and commit both rebind from the draft. Commit-only archive reservations can change a suggested ID, so bind every use to the **actual** ID for that run.

### 3. Keep the wire additive

Bump `GRAMMAR_REVISION` from 52 to the next available revision. Keep `schema_version: 1` and existing required fields for old shapes. The current `capture_parse.rs::ParseDependency` requires real note and ID strings. Avoid fake values and avoid breaking consumers by silently making those fields nullable. Example additions for a draft containing `Sketch %as:art`, a blank line, then `Ship &:art` are shown below. These are illustrative item fragments. Read `needs` on the active item. In the three-task picker example I observed `items[2].needs` containing `task_dependency` while the first-item projection at the top still had an empty array.

```json
[
  {"index":1,"draft_name":{"name":"art","source":"directive","range":{"start":7,"end":14}}},
  {"index":2,"draft_references":[{"raw":"&:art","kind":"depends_on","name":"art","target_item":1,"range":{"start":21,"end":26}}]}
]
```

Keep the conventional first-item projection and ordered `items[]`. Existing `dependencies[]` and `blocked_tasks[]` carry vault markers only. New clients can merge by source range. Preserve existing owner, mode and needs semantics. Editor spans distinguish the declaration and reference name without overlapping the sigil. Expose the resolved name, producer item, actual path and ID in an optional capture binding summary. Keep `captures[]`, `dependency_update == dependency_updates[0]`, consumption, drops and final `task_blocks` truthful. A short human annotation can say “Publish waits for Check links · draft 2”. Make the existing human preview useful even without color.

In `capture_complete/engine.rs:960–1034` and `candidates.rs`, the existing source is a discovered task catalog. Add a separate optional **draft candidates** array to `task_dependency` and `blocked_task` replies. Keep legacy `candidates` safe for an old app that only inserts one string. Every draft row needs a snapshot-local key, title, item, line, destination, direction, effective or proposed name, action text, any disabled reason and a Bob-authored edit. Preserve token-start refetch, chip reopen and open-first/history behavior. A typed `&:` or `*:` requests draft-only results and can bypass vault discovery. Because the card captures filter keys, include Bob-authored filter narrowing metadata for `:` on the initial snapshot. Use the same rule for a pasted prefix and preserve it on token-start refetch. In `capture_complete/shell.rs` offer only already named, single-replacement rows that the shell can apply safely. Teach manual `%as` for the rest.

### 4. Make the Mac interaction predictable

- **Browse.** In the empty filter group eligible earlier tasks nearest first. Hide the entire section when empty. Show the title first, a dim source number and route second. Duplicate titles stay distinct. Use the same filter as the rest of the picker, retain a “Draft” cue in flat results and keep exact vault matches accessible. Preserve selection by key through refresh. Avoid switching the highlighted row under Return. Self, repeats and known-invalid choices carry an explanation and cannot insert. A later row can be shown as disabled on a matching search with a reverse-direction hint.
- **Accept.** Reuse a unique declared name. Otherwise Bob proposes a short readable unused name from the title, with a deterministic suffix for collisions and a fallback for non-Latin text. Reuse the word handling in `capture_block_ids.rs` against draft names only. Insert `%as:name` at a legal edge of the earlier task, before an opaque tail if needed, and replace the current token. Show **both edits** in the action line. For example `Sketch` + blank line + `Ship &` needs insertion of ` %as:art` at byte 6 and replacement of bytes `[13,14)` by `&:art` if the proposed name is `art`. Bob supplies the final caret, including any normal trailing space. Offer the edit only for a syntactically proven insertion site. Reparse the combined draft to check that the owner and target still match before authorizing a submission. Never run `capture-task-id` on an unsaved row.
- **One undo.** Return/Tab inserts, Command-Return inserts and captures, Control-Return also opens, Escape cancels per the usual filter rules. Apply the supplied non-overlapping edits to the exact original draft in descending UTF-8 offset order. Collapse to a single native replacement over the affected span, keeping intervening text byte-for-byte intact. Validate draft generation, exact UTF-8 bytes, field range, current selection and boundaries before accepting. Reject a stale result and refresh. One Undo restores both lines. Do not send the entire intervening draft once per candidate.
- **Feedback.** Keep the existing typography and status colors. While the caret is on a name, lightly underline the matching endpoint and use the same subtle accent for the pair. Include words for direction, VoiceOver labels with task, destination and consequence, and an explicit “No longer waiting · linked later” if a subsequent gesture drops the edge. Use final settled task facts for the summary. An item-level birth preview alone can be obsolete. Retain full diffs for ledger removals, freshness and moves.

Relevant Mac sources are `docs/relationship-pickers.md`, `Sources/CaptureCore/DependencyPickerPresentation.swift` (its key currently combines note and task ref, which would collapse unnamed rows), `CaptureModels.swift`, `CaptureBlockIDSplice.swift` and `Sources/BobMacCapture/CapturePanelModel.swift` around 14319, 15870 and 16442. The existing block-ID splice and native undo bridge are useful precedents. Keep the model's authorization and stale-draft guards. Bob owns syntax and edits. Swift owns display, filtering and native text application. Old Bob omits this group. Old Mac receives no draft rows in the legacy array. Ship Bob first and feature-detect the optional payload. Refresh `docs/capture.md`, `docs/reference/capture-syntax.md`, `docs/reference/json-capture.md`, generated help and the Mac relationship picker guide with the same examples. Verify the release diff for any CLI or JSON break and mark such changes with `!` on the normal train.

## What would convince me to ship

**Prove equivalence.** First pin the full-locator examples using `tests/cli/capture/{parse_dependency,blocked_tasks,list_children,complete_dependency,inbox_route}.rs` as models. Run the same 64 cases using local names. For each accepted case, replay a control draft with the same realized block IDs and full locators in the same order from an identical vault and frozen clock. Compare final Markdown, links, status, freshness, consumption, offers and settled line coordinates. Allow differences in the new provenance and mint metadata. For every refusal compare all input files byte-for-byte.

| Risk | Required check |
| --- | --- |
| Wrong binding | Reorder independent items, delete an anchor, collide with an unrelated vault ID, duplicate a title, use the same ID across routes, and move a named task through a destination ID conflict. Either prove identity or refuse. |
| Hidden semantics | One prerequisite shared by two dependents, two prerequisites in typed order, a mixed local/full repeat, transitive mixed cycle, earlier `*` target with a live link, later deliberate link drop, scheduled or fresh birth, mirrors off, forced route, and plain-link overlap. |
| Grammar drift | Pair list and blank-line cases with inherited routes, nested children, escaped tokens, inline code, emphasis, star logs, `%sase:`, CRLF, emoji, one-placeholder templates and multi-value rows. Include a bad last item and malformed `%as`. |
| Stale interaction | Verify an older client never sees a half-applicable edit. Exercise filter, token-start refetch, history load, Escape, stale async reply, IME composition, one Undo, stash/reopen, paste and submit-and-open. |
| Partial writes | Inject preimage drift and a later install failure in a two-note draft. Check rollback of notes, ledger, mirrors and clip outputs. |

**Protect speed.** A rough host check on the small scratch vault timed `bob capture -n -d -f json` from process launch through stdout, one warmup and seven measured runs per case. Each list had explicit `^tN` IDs. The chain added one ordinary `&bob:tN` for the preceding task on each later row.

| Items | Plain median | Chain median |
| ---: | ---: | ---: |
| 2 | 8.6 ms | 9.7 ms |
| 8 | 9.9 ms | 13.2 ms |
| 16 | 10.5 ms | 20.7 ms |
| 32 | 14.4 ms | 51.5 ms |

These are current-build host samples, with sequential runs, a tiny vault and no Mac UI. They give no acceptance result or estimate of future latency. The gap at 32 items is reason to measure the existing graph work before promising large batches. Keep the added name index linear in draft bytes plus references, build it once per request, generate compact edit ranges and avoid a planner pass per picker row. Count catalog walks, graph builds, note scans and candidate payload bytes. Do not add a vault scan or process on each filter keystroke.

Use `scripts/dev/bench_capture` before and after against plain, ordinary dependency and local drafts. Include a long chain and many tasks waiting on one prerequisite. Verify in-app signposts with the Mac's `Scripts/capture-perf-report`. The frozen warm Mac p95 limits in `docs/develop/capture-performance.md` include 100 ms picker open, 16 ms filtering, 150 ms settled preview and 25 ms first parse after a commit. Keep the open-first payload below 300 KB. A miss or a regression above 20% blocks landing under the current decision. Run the Mac project's portable checks, compile the app and tests, and require its macOS CI gates.

**Try the design with Bryan.** Give him “Write copy, approve art, publish after both” without explaining names. Then ask him to insert a fourth task, change the route, and capture an outcome-first pair. Success means he can find the other tasks from `&`, predict exactly which row will be blocked, see the effect of `*`, undo the selection once and finish without managing a permanent ID. If he misses the second edited line, improve the action preview. If he repeatedly thinks in outcomes first and the freshness or consumption behavior surprises him, reconsider a separate forward-reference design before extending the grammar. This usability check and native Mac measurements remain unperformed.

## Recommended solution

**Ship a “This draft” group in Depends On and Blocks.** Let Bob insert a stable `%as:name` only when a usable name is missing, and let `&:name` or `*:name` address that earlier creation across routes. Keep the draft as portable text, make both edits one Undo, and show the final waiting relationship in words. Reject ambiguous, missing and forward names before any write. Bind verified creations to the existing staged dependency writer and leave the vault format alone.

The payoff is that a user can write a list, type `&`, pick the task they just wrote, and get back to thinking about the work.
