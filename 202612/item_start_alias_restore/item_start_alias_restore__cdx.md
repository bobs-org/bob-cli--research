# Restore consistent item-start capture aliases

Independent research by **cdx**, 2026-12-04, for research.68.

## Recommendation

Approve the direction, with a precise scope: **`.` types `@` at an empty capture-item start; `\` types `#` there; `/` and `//` retain Go To Tasks and Go To Notes.** Keep the existing mid-line aliases and canonical capture syntax. This is a typing-assist correction, not a new parser spelling.

The strongest evidence is more specific than consistency as a general principle: **this mapping already existed in Bob.** Before the grammar-42/43 search changes, the source declared `route_item_start` as `.` → `@` and `hash_item_start` as `\` → `#`. The current Mac checkout retains compatibility implementations and tests for those mappings. Restore the narrow mapping on current code; do not revert the broad search-related commits. [S1, S2, S5]

The qualifications matter:

- “At the start” should mean the otherwise-empty first physical line of **each capture item**, as Bob's existing item splitter defines it, not just byte zero of the entire draft and not every line start.
- This improves route-entry consistency, but does not make punctuation globally consistent: `.` also means `^`, `&`, `*`, or `~` in other established contexts, and `\` remains `%` where the directive menu opens.
- Literal punctuation, native Undo, asynchronous double taps, typing tips, and mixed CLI/Mac versions are part of the change's acceptance criteria.
- The old epic is superseded; its already-landed changes are useful implementation scaffolding. There is no reason to undo unrelated repairs or to resume its original objective.

No product source was changed during this investigation. Implementation remains subject to the lead's synthesis and approval.

## Evidence and scope

I independently inspected the bob-cli checkout, the linked Mac repository opened through `sase repo open`, the governing memory, the original epic and its plan, local Git history, and external usability guidance. I did not consult another researcher's report, transcript, summary, or findings.

The examined versions were:

| Surface | Observed revision/state |
| --- | --- |
| bob-cli source | `76cb351580c394290dad9087b3ccdd70151816bc` |
| Bob Mac Capture source | `afe398d2440570327f5d4d5db2cb19b205c351c6` |
| Historical bob-cli comparison | `3acab4852dde5c79362981ae0155e64c85c8d087`, the parent of `a5d1823b` |
| Installed command used for read-only probes | `bob 0.6.0`, parse grammar 43; behavior predates the checkout's item-start backslash-to-at addition |
| Epic at initial inspection | `bob-cli-ud` in progress; `.1` closed/done; `.2` in progress |

The installed executable's exact build SHA was not established. Its version number must not be used as proof that it matches this checkout. I ran 22 rewrite cases and four distinct parse cases against an empty temporary vault, with argv-based subprocess invocation. These were observational probes of the installed binary, not tests of a newly built implementation. I inspected, but did not execute, the Rust and hosted Mac test suites.

## What is actually happening

### Current source behavior

`expand_sigil_alias` dispatches `\` to `expand_item_start_route_alias` and then to the existing directive fallback. Its `.` branch gives earlier priority to past-segment, Work Log, and block-ID meanings, then tries `expand_item_start_hash_alias`, followed by the existing route/dependency logic. The two item-start helpers already have almost exactly the guards needed for the proposed correction. [S1]

| Position / input | Current bob-cli source | Recommended result |
| --- | --- | --- |
| Otherwise-empty item: `.` | `#` / `hash_item_start` | `@` / `route_item_start` |
| Otherwise-empty item: `\` | `@` / `route_item_start` | `#` / `hash_item_start` |
| `Buy milk .` | `Buy milk @` | unchanged |
| `Buy milk /` | `Buy milk #` | unchanged |
| `Buy milk \` | `Buy milk %` | unchanged |
| `- \` where directive completion opens | `- %` | unchanged |
| `@route.` | `@route^` when eligible | unchanged |
| A spaced `.` on an already-routed item | Depends On `&` where eligible | unchanged |
| Whole draft `/query` / `//query` | Go To Tasks / Notes | unchanged |

A leading slash is reserved by the whole-draft search grammar; it is not a general hash alias at a line start. Conversely, a slash in a later item is not automatically Go To just because it begins a line. Preserve the existing whole-draft search claim and line-start alias exclusion rather than introducing a new interpretation of later-item `/`. The existing exception for `@eat/` also matters: after an album route, `/` is record-route syntax, not a hash alias. [S1, S3]

### History changes the framing

At historical revision `3acab485`, `alias_tip.rs` explicitly documents the proposed mapping, and the backslash dispatcher tries the item-start hash helper before the directive helper. Commit `2cd09bff` subsequently restored slash-based search and, in the same broad change, reassigned item-start dot to hash and retired item-start route completion. Commit `76cb3515` reintroduced that route completion using backslash. [S2]

Thus the current inconsistency resulted from several successive changes. A blanket revert of `2cd09bff` would be wrong: it also restores the desired `/` and `//` search contract and repairs other grammar-42 leftovers. A blanket revert of `76cb3515` would throw away useful guards, coverage, and help repairs. A small forward correction is safer and easier to review.

### Runtime observations differ from checked-in source

The installed `bob` returned these results:

| Probe | Actual installed result |
| --- | --- |
| `capture-rewrite -c 1 -f json -- '.'` | `#`, `hash_item_start`, key `.` |
| Same command with one backslash | unchanged backslash; no alias |
| A typed `#` at cursor 1 | tip teaches `.` |
| A typed `@` at cursor 1 | no tip |
| `Buy milk .`, `Buy milk /`, `Buy milk \` | `@`, `#`, `%`, respectively |
| `Buy milk` + blank line + `.` | later-item dot becomes `#` |
| A continuation-line dot or backslash | unchanged |
| `\#fix` with cursor immediately after `\` | unchanged |
| `Buy milk .` without a cursor argument | unchanged |
| Parse `/fix` | `mode: incomplete`, `needs: [task_goto]` |
| Parse `//cash` | `mode: incomplete`, `needs: [note_goto]` |
| Parse `\fix` / `.fix` | ordinary task mode |

The checked-in source and its new tests establish the newer `\` → `@` behavior; the installed probe does not. This skew is a concrete reason to generate fixtures from the intended build and verify deployment explicitly.

## Critique of the request

### Why the change is justified

When the user wants to choose a destination, using dot before or after the title is easier to remember than switching from backslash to dot solely because text has already been entered. It also restores a previously supported interaction. This reasoning is consistent with NN/g's distinction between internal consistency and contextual variation: familiar actions should remain recognizable across a product. That guidance supports the reasoning, but does not experimentally prove which key is best for Bryan. [Maintain Consistency and Adhere to Standards](https://www.nngroup.com/articles/consistency-and-standards/)

Neither `/` nor `//` should be taken away to make the alias table symmetrical. They already have useful, distinct search semantics. Making an initial slash first expand to hash and later turn into search would add timing-dependent behavior and risk swallowing note-search entry.

### What the request does not resolve automatically

Backslash-to-hash is a pragmatic exception, not a memorable universal relationship. Backslash already serves as a literal escape and as the directive alias. The proposed table therefore still requires contextual teaching. Its advantage is that the empty-item boundary is easy for the grammar to prove and the Mac already knows how to undo it.

Dot remains overloaded too. Document “dot opens a route at an empty item start or after unrouted text,” not “dot always means at.” In particular, keep `@route.` block-ID entry, routed-item dependency entry, Work Log stars, and past-segment aliases.

Sequential typing and pasted text must be described separately. A pasted `\#fix` is already literal. When typing from an empty item, the first `\` will immediately propose `#`; a second `\` must restore one literal backslash before `#fix` is typed. Similarly, a dotfile or `./path` entered character by character begins by exercising the route alias, even though an already-present `.path` with the cursor after the dot should remain literal. These are real costs, not reasons to broaden parser recognition.

Automatic transformations should remain easy to reverse. NN/g's user-control guidance supports preserving Undo and a clear way out of the newly opened surface. [User Control and Freedom](https://www.nngroup.com/articles/user-control-and-freedom/)

### Alternatives considered

| Option | Benefit | Cost / assessment |
| --- | --- | --- |
| Keep current `.` → `#`, `\` → `@` | No additional key change | Preserves the exact route inconsistency the user reported; weak choice given the older mapping and retained support |
| Restore `.` → `@`, `\` → `#` only at empty item starts | Consistent route entry; both unshifted actions retained; existing client support | Still contextual; requires escape and tip migration verification; recommended |
| Restore dot-to-at, leave backslash literal, type `#` directly | Simplest literal escape story | Loses unshifted type entry; credible fallback if literal-backslash use outweighs type entry |
| Use slash for hash at the start | Same hash key before/after text | Conflicts with established search; reject |
| Make backslash mean hash everywhere | One key for hash | Breaks `%` entry and changes a much larger surface; outside the problem |
| Add configurable mappings or another prefix mode | Accommodates competing habits | Expands implementation, docs, tests, and support without evidence of multiple users' needs; defer |

There is no measured frequency study here comparing route-first capture, type-first capture, and literal punctuation. Confidence is high about the inconsistency and implementation seams, moderate about long-term preference. A short real-app walkthrough after implementation is more useful than pretending a generic heuristic selects the optimal key.

## Recommended behavior contract

For both item-start aliases, retain the current four-part proof:

1. Before the key, its physical line contains only spaces/tabs and is the item's first line according to `split_capture_draft`.
2. After the caret, only spaces/tabs remain before that physical line's end. Existing child lines are permitted.
3. The substituted canonical sigil opens the intended completion field: `Route` for `@`, `TaskType` for `#`.
4. The field's replacement range is exactly the expected range: `(cursor, cursor)` for route, `(start, cursor)` for task type. Preserve protected-context and wikilink guards.

Keep the top-level template exclusion and cursor requirement. Do not strip bullets or checkboxes to manufacture an empty item. Do not broaden aliases to continuation lines, existing title prefixes, pasted drafts, `capture-parse`, or capture execution. [S1, S3]

The approved `bob-cli-ud` plan selected `scope = item`. Retaining that boundary is preferable to inventing a whole-draft-only rule. Global `@@` declarations and blank-line items must continue to follow the actual splitter; test them rather than approximating item boundaries with a regular expression. [S4]

Illustrative target cases (each backslash shown is a literal character):

| Draft and caret | Expected target behavior |
| --- | --- |
| `.` at 1; `  .` at 3 | route alias |
| `\` at 1; tab then `\` at 2 | task-type alias |
| `Buy milk` + blank line + either key | the corresponding later-item alias |
| Either key followed by spaces, caret immediately after key | alias; preserve suffix and caret |
| Either key on parent line with `- child` below | alias if canonical completion proves it |
| `.Buy milk` / `\#fix`, caret after first character | literal |
| `Buy milk` + newline + either key | literal continuation |
| No cursor, template draft, code/wiki protected context | literal |
| Directly typed `@` / `#` at empty item | tip teaches `.` / `\` |

Keep the established escape policy rather than designing a new timing scheme:

- Dot-to-at: native Undo; fast second dot under the existing 350 ms gesture; Space or Escape/Ctrl+[ restoring the opener while eligible.
- Backslash-to-hash: native Undo; a second backslash at any speed, including before the first Bob reply; Space or Escape/Ctrl+[ restoring the empty type-menu opener through Bob's echoed key.
- Once text, selection, focus, or completion ownership changes, stale restore arms must not change the new draft.

The literal double-tap behavior belongs to the Mac event/rewrite state machine. Sending a precomposed `..` or `\\` string to the CLI does not simulate two native key events and is not an adequate escape test. [S5]

## Implementation guidance after approval

### CLI: change dispatch and provenance together

Use the current helpers, not a historical file replacement:

- In the backslash branch, call `expand_item_start_hash_alias(..., "\\")`, then the existing directive fallback.
- In the dot branch, replace the item-start hash attempt with the route helper, preserving earlier specialized dot branches and later route/dependency precedence.
- Update `expand_item_start_route_alias` to stamp key `.` rather than `\`. Keep `route_item_start` and `hash_item_start`: they describe the action/context, not a permanent keyboard key.
- Update the reverse-tip candidate sets to `@` from `.` and `#` from `/` or `\`. `%` remains from `\`. Keep the forward-rewrite proof; do not replace it with a second lookup table of context rules.
- Update comments, examples, alias enumeration fixtures, reverse proofs, negative tests, and JSON assertions together. Names such as `never_uses_backslash_as_the_item_start_hash_alias` must no longer obscure what the remaining negative cases actually prove.

The route helper and hash helper have similar guards; factoring only that shared guard is optional. A generalized alias engine is unnecessary for this small correction. Retain the one-edit byte range and cursor contract, and verify idempotence. [S1, S3]

### Mac: reuse behavior, verify current defaults

At the inspected Mac SHA, `modifierAliasOpeners` already includes `(., @)`. The backslash literal arm and fast probe already accept `#`, and the `hash_item_start` restore arm checks and restores the key returned by Bob. The old item-start-dot tests explicitly assert route completion, Space restore, Escape restore, and a fast double tap. This is unusually strong evidence that the proposed mapping needs little new gesture machinery. It is not a substitute for running those tests against the new default fixtures. [S5]

Promote the relevant legacy fixtures and tests into current-default coverage; retain historical compatibility coverage where useful. Generate fixtures with the new CLI build, not the installed binary. Audit `CapturePanelModel.swift`, the controller/router integration, `CaptureDotRouteAliasTests`, `CaptureHashAliasTests`, `CaptureHashAliasDoubleTapTests`, decoding tests, and tip tests.

Do not add an alias grammar in Swift. The app may validate Bob's echoed alias metadata and native event provenance, but Bob remains the semantic authority. The old epic's proposed widening of the backslash escape to `@` is no longer required for the target mapping; if that repair lands independently, assess and retain harmless compatibility support rather than reflexively reverting it. [S4, D1]

### Saved tips need a migration decision

The Mac lesson ledger currently keys fluency by alias ID only. Both affected IDs survive this change, but their keys change. A user fluent in dot-to-hash could therefore remain marked fluent for backslash-to-hash and initially miss the corrective lesson. Existing misses can eventually lower fluency, so this is a transition-quality risk, not permanent inability to learn. [S6]

Recommended small fix: reset only the two affected lessons once when the new mapping is actually observed from Bob. Keep other lessons and aggregate diagnostics. For robust mixed-version support, record a key/sigil fingerprint from Bob's responses and reset the affected lesson when that proven mapping changes; do not infer it from `grammar >= 43`. Prefer this local state handling over renaming the wire IDs. Include an already-fluent persisted-ledger test. If the team chooses a one-time migration instead, document that downgrade/re-upgrade behavior receives less protection.

### Compatibility and release contract

Leave `capture-rewrite` schema version 1 and canonical parse syntax intact unless implementation discovers a real structural contract change. A parser grammar bump is not inherently necessary for an editor-only remap. However, reversing existing `capture-rewrite` input/output behavior is a user-visible semantic break: use a Conventional Commit `!` under the release policy, even though the JSON shape is unchanged. [D5]

Grammar 43 alone cannot distinguish the old dot-to-hash behavior, the inspected source's added backslash-to-at behavior, and a future remap if it leaves parser grammar unchanged. Test compatibility through actual response metadata or exact builds. Update the current Mac documentation table that groups all `43 or newer` together. The app's existing metadata-driven behavior makes a new wire capability unnecessary unless an actual consumer requires it. [S3, S5]

Ship and verify both surfaces in a coordinated sequence. Client coverage may land before the server remap because it can accept both responses; Bob remains the owner of the new behavior and contract. If deployment stays CLI-first, explicitly verify the currently installed Mac's retained escape paths before releasing the remap. Avoid a rollout that teaches keys the installed CLI does not yet provide.

## Acceptance and gates

The acceptance matrix should cover behavior, boundaries, and races rather than just the two obvious positive strings:

| Area | Required evidence |
| --- | --- |
| Forward rewrite | Empty/indented/later items, child lines, trailing whitespace, exact byte offsets, correct ID/key/sigil, idempotence |
| Reverse tips | `@` teaches dot at the start and after text; `#` teaches backslash at the start and slash mid-line; no stale opposite-key tips |
| Preserved meanings | `@route.`, routed-item `&`, Work Log `*`, past-token `~`, `- \` and mid-line `%`, album `@eat/`, whole-draft `/` and `//` |
| Literal boundaries | Continuations, bullets/checkboxes, existing text after caret, code, wikilinks, exact-name literals, templates, no cursor, paste and capture execution |
| Native escapes | Fast and slow double taps, Undo/Redo, Space/Escape/Ctrl+[, no duplicate literal character, no false alias-hit credit |
| Async safety | Reply arriving after another key, selection move, dismissal, paste, IME composition, repeat key, process-client replacement; no stale draft overwrite |
| Actual workflows | Type `.eat/` into an album route; type a task-type prefix after `\`; test literal `.env`, `./path`, `...`, and `\#fix` recovery |
| Type expansion | Choosing a type retains marker/lead edits and existing submit guards; do not change the unique-prefix/type-lead contract |
| Version skew | New CLI/current Mac, new Mac/older CLI, response from the superseded backslash-to-at build, known older dot-to-at/backslash-to-hash responses |
| Learning state | Previously fluent state for both affected IDs starts teaching the changed key; unrelated lessons remain intact |

Use the established Rust checks and documentation gate (`just fmt`, `just lint`, `just test`, `just docs-check`). New implementation test failures must be resolved or attributed with baseline evidence. No such implementation tests were run for this research-only deliverable.

For Mac changes, follow its `AGENTS.md`: portable checks, best-effort scratch compile/typecheck on the Mac, and exact-SHA macOS CI before landing and after pushing. Portable tests alone cannot validate the AppKit target. Do not declare the interaction verified solely because compatibility tests exist in the tree.

The affected hot lane is `capture-rewrite`, with the same lexical item-start and completion probes already used today. No additional vault reads, extra process lanes, or timing delay are warranted. Benchmark both initial keys before/after, plus a representative unchanged rewrite lane and parse control, using enough repetitions and both run orders. Respect the frozen Mac budgets and >20% regression rule; athena observations are floors, not Mac acceptance. Also verify ordinary-speed and quick typing in the real app. [D2]

Update bob-cli's help, `docs/capture.md`, `docs/reference/capture-syntax.md`, generated CLI references and compatibility wording, plus the linked Mac's `docs/keyboard.md`, `docs/capture-panel.md`, and `docs/typing-tips.md`. Mounted Mac pages are edited in their source repository. The future plan should include the appropriately scoped memory decision for `glossary:capture-alias`, whose current dot-to-hash and backslash-to-at claims will become false. The superseded plan's memory authorization is not authorization for an unrelated new plan. [D6]

## Epic disposition and remaining uncertainty

At the user's explicit request, I ran:

```sh
sase bead close bob-cli-ud --force --resolution superseded --reason \
  "User requested supersession by capture-alias reconsideration in research.68. Retire the item-start backslash-to-at work plan while the replacement dot-to-at and backslash-to-hash design is researched and reviewed; preserve already-landed code and completed phase history."
```

The command completed successfully and reported closing `bob-cli-ud.2` and `bob-cli-ud`. The already-done `.1` phase was not swept into a new implementation outcome. This is administrative supersession, not evidence that the replacement has been implemented. Closing a bead was not used as a claim that an already-running process had stopped; this research did not send messages to or cancel other agents.

Before implementation, refresh both checkouts and check whether the superseded Mac work landed meanwhile. This report's conclusions are pinned to the SHAs above. The key outstanding empirical questions are the real-app typing/escape walkthrough and before/after latency, followed by Bryan's preference after using the restored mapping. None requires a broad parser redesign.

## Source index

Repository files were read from authorized local checkouts; links below identify the inspected revisions for later reviewers. SASE artifacts and memories were read through their audited commands.

- **S1 — Current rewrite authority:** [rewrite.rs at 76cb3515](https://github.com/bobs-org/bob-cli/blob/76cb351580c394290dad9087b3ccdd70151816bc/src/native/capture_language/rewrite.rs), especially `expand_sigil_alias`, `item_start_alias_position_ok`, `expand_item_start_route_alias`, `expand_item_start_hash_alias`, and `expand_directive_alias`; [alias_tip.rs](https://github.com/bobs-org/bob-cli/blob/76cb351580c394290dad9087b3ccdd70151816bc/src/native/capture_language/alias_tip.rs).
- **S2 — Historical mapping and changes:** [alias IDs at 3acab485](https://github.com/bobs-org/bob-cli/blob/3acab4852dde5c79362981ae0155e64c85c8d087/src/native/capture_language/alias_tip.rs); commits [2cd09bff](https://github.com/bobs-org/bob-cli/commit/2cd09bffc48ded14bdcef9a0a3e44195ce8c0846) and [76cb3515](https://github.com/bobs-org/bob-cli/commit/76cb351580c394290dad9087b3ccdd70151816bc), inspected with local Git.
- **S3 — Contract and test corpus:** [CLI rewrite JSON tests](https://github.com/bobs-org/bob-cli/blob/76cb351580c394290dad9087b3ccdd70151816bc/tests/cli/capture/rewrite.rs), [lexical rewrite tests](https://github.com/bobs-org/bob-cli/blob/76cb351580c394290dad9087b3ccdd70151816bc/src/native/capture_language/tests/rewrite.rs), and [capture-rewrite implementation/help](https://github.com/bobs-org/bob-cli/blob/76cb351580c394290dad9087b3ccdd70151816bc/src/native/capture_rewrite.rs).
- **S4 — Shared input context:** `bead:bob-cli-ud`, `bead:bob-cli-ud.1`, `bead:bob-cli-ud.2`, and `plan:202612/backslash_item_start_route_alias.md`, all read through SASE. The selected plan branch is item scope.
- **S5 — Mac retained support:** [CapturePanelModel.swift](https://github.com/bobs-org/bob-mac-capture/blob/afe398d2440570327f5d4d5db2cb19b205c351c6/Sources/BobMacCapture/CapturePanelModel.swift), specifically `applyHashAliasProbeRewrite`, the opener setup near lines 24788–24855, and `hashItemStartOpenerRestorable`; [CaptureDotRouteAliasTests.swift](https://github.com/bobs-org/bob-mac-capture/blob/afe398d2440570327f5d4d5db2cb19b205c351c6/Tests/BobMacCaptureTests/CaptureDotRouteAliasTests.swift), older-Bob cases from line 736; [typing-tip docs](https://github.com/bobs-org/bob-mac-capture/blob/afe398d2440570327f5d4d5db2cb19b205c351c6/docs/typing-tips.md).
- **S6 — Tip persistence:** [CaptureAliasTip.swift](https://github.com/bobs-org/bob-mac-capture/blob/afe398d2440570327f5d4d5db2cb19b205c351c6/Sources/CaptureCore/CaptureAliasTip.swift), lesson IDs, `AliasTipLessonState`, and `isDue`/`recordHit`/`recordMiss`; model tip handling checks `isDue(id:)` before presenting a tip.
- **D1:** `decisions:mac-capture-is-a-thin-client` — Bob owns grammar and completion; the client applies returned edits.
- **D2:** `decisions:capture-keystrokes-have-latency-budgets` — measured lane costs, no new vault scaling, Mac p95 budgets, >20% regression gate.
- **D3:** `decisions:capture-sigils-say-where-what-how` — preserve canonical `@`, `#`, `%` meanings.
- **D4:** `decisions:capture-type-expansion-types-the-lead` — preserve type/lead native edits and submit guards.
- **D5:** `decisions:bob-cli-releases-ride-a-daily-train` — scheduled release train, no manual package-version/changelog edits, `!` for CLI/JSON contract breaks.
- **D6:** `docs.md`, `glossary:capture-alias`, `sase_beads.md`, `sase_artifacts.md`, and the `/sase_memory_write` skill — documentation, terminology, administrative supersession, artifact registration, and memory authorization.
