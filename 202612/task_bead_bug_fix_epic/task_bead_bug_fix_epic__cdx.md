**Verified task-bead bug priorities — independent cdx research**

Research date: 2026-12-12. Researcher: `cdx`.

Recommend the ten existing task beads below for a repair epic, executed through the eight strictly sequential phases specified near the end. The first priority is preservation of authored notes; the second is trustworthy build isolation. Each selected bead has a concrete present-day implementation defect. Nine have independent executable evidence, including a small Cargo reproducer for the build problem; the reference-overwrite defect is established by current source inspection and still needs an end-to-end PDF regression.

This investigation was independent. I did not read any `__cld`, `__grk`, or `__mus` report, peer transcript, or peer summary. I did not change product code, live vault content, task status, or task ownership. All executable product reproductions used synthetic vaults; Gmail used the repository's fake transport and made no Google requests.

**Scope and evidence limits**

The task inventory contained 798 tasks: 419 active and 379 closed. Active types were 108 bugs, 199 features, 40 CI failures, 33 flakes, 38 memory tasks, and one untyped task; statuses were 404 ready, 14 snoozed, and one open. I screened the active inventory's titles/types, audited 25 candidate beads in detail through `sase bead read`, checked relevant active-plan ownership, and inspected current implementations. This is a prioritized triage, not a claim to have reproduced all 108 bug-labelled tasks. A bug label, an old failing test, or a historical report alone did not qualify a candidate.

Source snapshots examined:

- bob-cli: `9ce4b7f35014b8adfdc89e194673a29445d60911`.
- bob-plugins: `27ad994a0ce52ee945616a0d9519bd5666f02e86`.
- bob-mac-capture: `b2e9b35e9f5fdb543bd23d7d0ce1bdc462d2feed`.

Runtime probes used the installed `bob 0.8.0`, SHA-256 `b709197bff5e3ee3b7df4564e21b5104d070667e02573f09b4f560025f0d5fe4`. Its version output does not establish a source commit. I did not rebuild the full application, so runtime observations and source confirmation are deliberately separate evidence. The planner should turn these probes into regressions against its actual checkout. I did not run the full CI suite or real Obsidian/macOS UI acceptance.

**Ranked shortlist**

All ten beads were still `ready` at the final audited read. Size is the bead's existing size, not a new estimate.

| Rank | Existing task | Size | Defect and impact | Independent evidence |
| --- | --- | --- | --- | --- |
| 1 | `bob-cli-v8` | M | Reconcile deletes authored child notes with a canceled task's ledger link | Scratch apply lost the note; current subtree-deletion code confirms it |
| 2 | `bob-cli-wx` | S | Plugin docs gate inherits another checkout's Cargo output directory, allowing the wrong binary to appear fresh | Script environment probe plus two-package Cargo reproduction |
| 3 | `bob-cli-u7` | S | Reference overwrite preserves pre-asset Markdown instead of the rendered source | Direct source ordering/dataflow proof |
| 4 | `bob-cli-ut` | S | Valid indentless YAML blocks every schema edit on an album | Reader accepted `record.legacy`; update refused `unsupported_yaml` |
| 5 | `bob-cli-ic` | S | One inaccessible Gmail thread discards the entire remote listing | Two synthetic saved threads; fake 404 removed both from output |
| 6 | `bob-cli-pe` | M | Valid task-list child modifiers have no completion picker or parse need | Incomplete selector had null completion; completed selector executed in dry-run |
| 7 | `bob-cli-ua` | M | Log Recall uses the host clock and persists day-dependent cached facts | Pinned clock ignored and cache written under `BOB_NO_CACHE=1`; source confirms stale-hit path |
| 8 | `bob-cli-rx` | S | Period briefs count sibling logs as Rotten keeps and select the wrong reason | Two Rotten entries plus one Work entry became three keeps with the Work reason |
| 9 | `bob-cli-m9` | S | Valid column-zero `index_facets` silently loses authored configuration | Equivalent inline/indented lists returned `claim`; indentless list returned empty with no schema error |
| 10 | `bob-cli-ws` | M | Accepting a notebook route immediately presents a false task-routing error | `@python` errored; `@python note` was clean in the same scratch vault |

**1. `bob-cli-v8`: preserve notes during canceled-link reconciliation**

This is the clearest user-data defect. In a synthetic daily note, I wrote:

```markdown
## Pomodoros

- [ ] () — FOCUS
  - [[tasks#^t]]
    - irreplaceable authored note
```

`tasks.md` held `- [-] #task Cancelled [cancelled:: 2026-12-12] ^t`. With `BOB_NOW=2026-12-12 12:00:00`, an explicit scratch `BOB_DIR`, and that day's `BOB_DAY_FILE`, `bob task reconcile -f json` exited 0. It reported both a removed canceled reference and a removed empty Pomodoro. The daily file was reduced to its heading and an empty Pomodoros section: the authored note was gone.

The cancellation pass in [structure.rs](https://github.com/bobs-org/bob-cli/blob/9ce4b7f35014b8adfdc89e194673a29445d60911/src/native/task_status_hooks/structure.rs#L208) adds the entire bullet range to `deleted_lines`. It runs before token-level edits and has no keep-notes treatment. Existing cancellation tests explicitly expect whole-row deletion, including a row containing both live and canceled references; implementation work must review those expectations, not simply add a happy-path test.

Fix scope: make cancellation reconciliation preserve authored child notes and unrelated surviving content, following the existing cancel-prune/consumption behavior. Preserve recorded closed time and untouched placeholders. Acceptance: direct versus reconcile cancellation agree, authored nested notes survive, custom canceled statuses and resolved link aliases work, and a second reconcile is a no-op. Governing decision: `decisions:consumption-keeps-notes-and-recorded-time`; its explicit keep-notes rule and the existing immediate cancel writer are the preservation precedent.

**2. `bob-cli-wx`: isolate Cargo output for the docs runner**

The plugin [docs-check.sh](https://github.com/bobs-org/bob-plugins/blob/27ad994a0ce52ee945616a0d9519bd5666f02e86/scripts/docs-check.sh) resolves a bob-cli checkout and executes `just docs-check` there without isolating `CARGO_TARGET_DIR`. A harmless `just` stub confirmed that the inherited caller target reaches the child unchanged. The stub used an explicit `BOB_CLI_DIR`; the same invocation block is used after cache-clone selection.

I also reproduced the underlying Cargo failure independently, without building Bob or involving sccache: two tiny packages had identical names/manifests but different `main.rs` output, `workspace` versus `cache`. Both shared one target directory; compiler wrappers were disabled. After building the workspace package, touching and building the cache package, building the original workspace again completed in 0.05 seconds and its executable printed **cache**. Thus an ordinary shared Cargo target can silently supply another checkout's implementation; a compiler-cache hypothesis is unnecessary to demonstrate this mechanism.

Fix scope: give the resolved docs checkout a stable, distinct output directory, at minimum for the managed cache and preferably for any resolved checkout different from the caller. Do not solve this by routinely cleaning the caller's builds. Acceptance: script tests inspect child environment for explicit/sibling/cache resolution paths; a two-source behavioral canary proves a docs invocation cannot replace the caller's implementation. `bob-cli-ug` may share this cause, but this experiment does not establish that its historical benchmark failure had the same cause. Do not close `ug` automatically.

**3. `bob-cli-u7`: preserve the actual overwrite render input**

In [create.rs](https://github.com/bobs-org/bob-cli/blob/9ce4b7f35014b8adfdc89e194673a29445d60911/src/native/highlights_ref/create.rs#L2747), `overwrite_vault_note` clones `snapshot.projected_markdown` into `store_bytes_owned` around line 2823. The non-plain branch then runs `note_snapshot::assets::prepare(&mut snapshot)` around line 2917, renders the prepared snapshot, and finally stages the source store using the earlier clone around line 2994. Asset preparation rewrites `projected_markdown`; a clone made earlier cannot reflect those rewrites. Ordinary creation prepares the assets before preserving its render source.

This is a definite dataflow error when an asset transformation changes the Markdown. It produces a saved reference source that differs from the rendered input, impairing later copy/re-render behavior. I did not execute a complete PDF overwrite/render in this turn.

Fix scope: capture the non-plain source bytes at the same effective preparation stage as ordinary creation, preserving the plain branch's semantics. Acceptance: same-day overwrite of a note containing an image saves the actual prepared render bytes; ordinary create and overwrite agree; old content-addressed stores remain intact, and reuse/collision checks still hold. Governing decision: `decisions:reference-sources-are-preserved-write-once`. Check ownership overlap with the still-in-progress `bob-cli-87` and `bob-cli-d2` before assigning the phase; their status is not evidence this specific defect has been repaired.

**4. `bob-cli-ut`: accept valid indentless sequence values in schema edits**

A scratch album with the following nested YAML was accepted by `bob albums list`, which returned `legacy: ["lid"]` and a schema fingerprint:

```yaml
record:
  noun: restaurant
  legacy:
  - lid
  fields:
    status:
      values:
        to_try: To try
        liked: Liked
```

Using that exact fingerprint, a dry-run `choice.set` renaming `liked` to `Loved` exited 2 with `unsupported_yaml`, line 9, “a block mapping line has no unambiguous key span.” It refused before making changes. The cause remains in [albums/update/spans.rs](https://github.com/bobs-org/bob-cli/blob/9ce4b7f35014b8adfdc89e194673a29445d60911/src/native/albums/update/spans.rs#L444): every nonblank line at mapping indentation must parse as a key; an indentless sequence item does not.

Fix scope: preserve these sequence spans as their owning key's value, retaining safe rejection of genuinely ambiguous YAML. Acceptance: list/update agree on inline, indented, and indentless sequences; preview and inverse operations preserve unrelated comments and bytes; the equivalent bank span parser is checked before claiming parity. Existing live-vault reindentation was a workaround, not a parser fix. Governing decision: `decisions:card-editors-cover-authored-type-fields`.

**5. `bob-cli-ic`: retain healthy rows when a remote Gmail lookup fails**

I created two synthetic mail-note frontmatters, `good` and `gone`. Offline `bob gmail list -a -f json` returned both. The repository's `tests/gmail_support/fake_gog.py` returned a healthy first thread and a 404 for the second. `bob gmail list -a -r -f json` exited 1 and returned only:

```json
{"error":{"hint":null,"kind":"not_found","message":"Google has no matching Gmail item"},"ok":false,"schema_version":1}
```

The healthy result disappeared too. The fake's log confirmed the two thread reads in order. In [gmail/list.rs](https://github.com/bobs-org/bob-cli/blob/9ce4b7f35014b8adfdc89e194673a29445d60911/src/native/gmail/list.rs), `report` still uses `remote_message_count(...)?` inside its row loop, so one row's failure aborts the report.

Fix scope: distinguish per-thread unavailability from global setup/authentication failure. Keep readable rows and expose an explicit per-row failure without inventing a zero new-message count. Acceptance: good+404 and good+transient-failure fixtures preserve rows, human and JSON outputs identify uncertainty, and no body or credential leaks into diagnostics. Choose and document partial-result exit behavior; keep new JSON fields additive where possible.

**6. `bob-cli-pe`: make accepted child syntax completable**

With `work.md` containing `- [ ] #task Other work ^wo`, I used this 29-character draft:

```text
@work
- task one
  - note &wo
```

`capture-complete -f json -c 29` returned `context: null` and no candidates. `capture-parse -f json` recognized an `interactive_placeholder` at the selector but returned `needs: []`. After replacing it with `&work:wo` and adding ordinary synthetic Tasks settings, `capture -d -f json` succeeded and previewed the new task as Blocked with the expected dependency. This is a disagreement among existing endpoints, not a request for new grammar.

[completion.rs](https://github.com/bobs-org/bob-cli/blob/9ce4b7f35014b8adfdc89e194673a29445d60911/src/native/capture_language/completion.rs#L2588) rejects nested authored lines unless there is an earlier first-level authored item. The task-list parent's own leading line is not counted by that guard. A related orphan guard appears in `tokens.rs::parent_task_selector_tokens`.

Fix scope: use the actual owning task/list context consistently across parse, completion, and token discovery. Acceptance: `&`, `*`, `~`, and `@` work on admitted note/requirement children; incomplete forms report needs; complete forms retain execution parity; real orphans and unsupported nesting still refuse. Governing decision: `decisions:mac-capture-is-a-thin-client`. Check the still-active `bob-cli-3j` ownership before assignment; this is capture completion, not a blanket expansion of that shell-completion epic.

**7. `bob-cli-ua`: make Log Recall clock-correct and cache-safe**

A scratch Schedule Log held `*2030-01-01* — future scheduling reason`. Running `bob logs list -l schedule -f json` with `BOB_NOW=2020-01-01 12:00:00` returned `last_used: "2026-12-12"`, the host's actual day. With `BOB_NO_CACHE=1`, the command also created a `log-history/catalog-v3-….json` cache.

[scan.rs](https://github.com/bobs-org/bob-cli/blob/9ce4b7f35014b8adfdc89e194673a29445d60911/src/native/log_history/scan.rs#L86) parses misses and ranks entries using `Local::now()`. A cache hit reuses a `NoteScan` solely by mtime/size. [parse.rs](https://github.com/bobs-org/bob-cli/blob/9ce4b7f35014b8adfdc89e194673a29445d60911/src/native/log_history/parse.rs#L235) clamps legacy Schedule dates to the supplied day. Therefore an unchanged note's cached day clamp cannot advance after midnight. The clock/bypass faults were executed; the midnight-staleness conclusion follows from the current hit path, not an overnight observation.

Fix scope: persist date-independent facts, apply day/ranking calculations after loading using Bob's clock/timezone, honor the cache bypass, and use the established cache identity/admission/retention conventions. Acceptance: pinned day, configured timezone, rollover without note edits, warm/cold parity, and bypass behavior. Preserve legacy date-only log compatibility under `decisions:task-log-entries-are-stamped-at-write`. Do not silently rewrite old log entries.

**8. `bob-cli-rx`: bound each Rotten Log and choose its newest entry**

A scratch task contained newest-first Rotten entries for Dec 11 and Dec 10, followed by a sibling Work Log with one Dec 11 entry. With valid Dataview Tasks settings, `bob periods brief 2026-12-11 -f json` reported:

```json
{"keeps":3,"link":"[[tasks#^sticky|Sticky]]","reason":"wrong work reason"}
```

There were only two Rotten entries. The third came from the Work Log, causing the task to cross the three-keep reporting threshold. Current [brief.rs](https://github.com/bobs-org/bob-cli/blob/9ce4b7f35014b8adfdc89e194673a29445d60911/src/native/periods/brief.rs#L2009) contains two walkers that remain `in_rotten` past sibling child/log boundaries; the reason walker overwrites `latest` while walking, and the closed-period row takes `entries.last()`.

Fix scope: scope entries to the actual Rotten Log subtree and select the newest eligible entry under the established newest-first format. Acceptance: sibling Work/Schedule/Cancel/Reopen logs never count; following tasks never leak in; the newest as-of-period reason wins; both timestamped and legacy date-only rows work. Governing decisions: `decisions:task-block-anatomy` and `decisions:task-log-entries-are-stamped-at-write`. This changes brief extraction, not task freshness or decay policy.

**9. `bob-cli-m9`: preserve indentless `index_facets` semantics**

In an otherwise valid scratch album with a declared `claim` field, three equivalent YAML spellings produced:

| YAML spelling | `albums list` result | Schema errors |
| --- | --- | --- |
| `index_facets: [claim]` | `["claim"]` | none |
| `index_facets:` followed by `  - claim` | `["claim"]` | none |
| `index_facets:` followed by `- claim` | `[]` | none |

[parse_top_level_list](https://github.com/bobs-org/bob-cli/blob/9ce4b7f35014b8adfdc89e194673a29445d60911/src/native/albums/mod.rs#L1362) stops on the first non-indented nonblank line, including a valid column-zero sequence item. It reports an empty explicit list instead of the authored facet selection.

Fix scope: parse the valid list spellings identically, respecting comments, subsequent top-level keys, order, and normal validation. Acceptance: all three cases produce the same facets and index, and `field.remove` still refuses fields referenced by the authored facets. The bead also predicts a removal-guard bypass; I confirmed that the guard consumes parsed `index_facets`, but did not reproduce an actual destructive removal. The span writer can currently refuse the same YAML first. This is why `m9` and `ut` belong in one sequential phase: do not unblock the writer while leaving the read-side index references invisible.

**10. `bob-cli-ws`: represent an incomplete notebook draft as incomplete**

For a synthetic `python.md` notebook under area `work`, `capture-parse -f json -- '@python'` returned `mode: notebook_note`, a zero-count task list, no needs, and the error `notebook_holds_no_tasks`. Adding the note text (`@python note`) cleared the error with the same destination. Accepting a legitimate route should not immediately accuse the user of trying to create a task.

The contradiction is explicit in [auto_apply.rs](https://github.com/bobs-org/bob-cli/blob/9ce4b7f35014b8adfdc89e194673a29445d60911/src/native/capture_complete/auto_apply.rs#L707): `awaits_first_notebook_note` special-cases that very error so route-scope expansion can accept the destination. The task-route diagnostic is constructed in `capture_language/notebook.rs::notebook_task_route_error`.

Fix scope: return the benign pending-note state/need for an empty notebook header, while retaining errors for actual forbidden tasks. Acceptance: direct route, menu-selected route, scope expansion, trailing newline, subsequent note/list items, and genuine checkbox/task refusal. Remove the workaround only after parity tests cover its callers. Governing decision: `decisions:notebook-routes-write-notes`.

**Beads deliberately kept out of this epic**

- `bob-cli-tp` is stale for its reported decoder defect. Current Mac code defaults a missing `running` key to false and includes missing-key regression cases. Local history identifies fix `b05e8c2f` (“decode gap note offers with fallback notice”). Reverify/resolve its tracking state; do not implement the same fix again. This finding is source/history based, not a new macOS UI acceptance run.
- `bob-cli-j7` did not reproduce in its principal advertised path: scratch project sync included both `[[proj.md|proj]]` and `[[proj]]` children. Current project graph/catalog code resolves parents through the vault note index. The old low-level stem helper still exists, so this is a reason to narrow/reverify the bead, not proof every historical consumer is fixed.
- `bob-cli-vr` explicitly describes an optional fsmonitor-enabling change with no known defect while fsmonitor is off. It does not belong in a concrete-bug repair list.
- `bob-cli-wl` has observed rename incidents but no established triggering path; it needs an investigation before a bounded fix phase. `bob-cli-ug` similarly needs attribution to its actual benchmark setup, despite the independently demonstrated shared-target failure above.
- `bob-cli-k4` remains a credible mail-draft recovery trap by source inspection, but I did not independently exercise the full stale remote-draft lifecycle. Its larger recovery-policy surface is less bounded than the ten selected repairs. It is not declared fixed or false.
- `bob-cli-mq` needs a design decision about native Bases edits; do not slip a new editor/write-ownership policy into this repair epic. `p2`, `ql`, `vx`, and the remaining visual/performance candidates were not proved absent; they simply did not displace the selected evidence-backed scope.
- CI/flake/memory tasks were screened separately. Old wall-clock failures, changed UI fixtures, missing executables, word budgets, and documentation drift do not by themselves demonstrate a current product bug. This does not authorize weakening their gates or treating a baseline failure as a pass.

**Sequential epic recommendation for the planner**

Use these eight phases, with an explicit dependency from every phase to the immediately preceding phase. Numbering or a prose instruction alone must not be relied on to prevent concurrent execution. There should be one active implementation phase at a time, and each phase's acceptance evidence must settle before its successor begins.

| Phase | Existing task beads | Focus and required result |
| --- | --- | --- |
| 1 — Build isolation | `bob-cli-wx` | Isolate resolved docs-check Cargo output; pass behavioral cross-checkout canary |
| 2 — Reconcile preservation | `bob-cli-v8` | Canceled-link cleanup retains authored content and recorded time; repeat reconcile is clean |
| 3 — Reference source parity | `bob-cli-u7` | Overwrite's preserved source matches its prepared render input |
| 4 — Album YAML parity | `bob-cli-m9`, `bob-cli-ut` | Fix list reading before/with span writes; prove facet removal guard and undo round trip |
| 5 — Gmail partial results | `bob-cli-ic` | One failed remote row leaves healthy rows available with explicit uncertainty |
| 6 — Capture editor parity | `bob-cli-pe`, `bob-cli-ws` | Valid child selectors complete; incomplete notebook drafts produce the correct pending state |
| 7 — Recall clock/cache | `bob-cli-ua` | Pinned/timezone day, warm/cold results, rollover, and bypass agree |
| 8 — Brief log boundaries | `bob-cli-rx` | Correct log subtree, count, and newest as-of-period reason |

The total order is **1 → 2 → 3 → 4 → 5 → 6 → 7 → 8**. Phase 1 precedes the top user-impact fix to protect the subsequent verification environment; alternatively the planner can use a fresh isolated Cargo target immediately while preparing phase 1. Grouping the two album beads prevents exposing a reader-side guard gap when the writer starts accepting the syntax. Grouping the two capture beads keeps parse/completion parity under one verification pass. These are eight phases covering exactly ten task beads, with no extra feature phase.

For each phase, implement its focused regression first, then make the smallest repair that satisfies the existing contract. Use the repository's required checks; final CLI integration must run `just check` on the resulting source. Plugin work must follow its AGENTS.md checks and sync requirement, including running the docs gate with the new isolation. If capture endpoint changes affect pinned Mac fixtures, compile and validate those changes through the Mac repository's required gates; this report does not waive them. Keep CLI/JSON changes compatible where possible and mark any actual break with `!`; do not manually bump Cargo versions or edit CHANGELOG.md.

Before creating/claiming phase beads, refresh the ten task statuses and active ownership, especially `3j`, `87`, and `d2`. Reference these existing task IDs in the epic rather than creating duplicate task reports. Do not close them from this research alone. The strongest closure evidence is the matching failing-before/passing-after regression on the implemented SHA, plus the phase's stated behavioral acceptance.
