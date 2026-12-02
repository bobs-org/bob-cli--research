# Capture completion and preview: remove repeated work before changing transport

Independent research by **cdx**, 2026-12-02. No other report, transcript, or findings from this research swarm were consulted. This is research and a proposed implementation direction; no production code or accepted decision memory was changed.

**Recommendation:** pursue this work, with an explicit latency contract. First eliminate unnecessary catalog loading and repeated reads inside bob, then improve the Mac request schedule and reuse safe completion snapshots. Measure the complete interaction on the Mac before deciding whether an app-owned persistent bob process is needed. A daemon-first rewrite is not supported by the evidence collected here.

The strongest finding is concrete: in an isolated 2,000-task fixture, previewing a new task link made **815 Markdown open calls across 202 files**, plus **23 configuration-file opens**, in one invocation. Conversely, a plain new-task preview made only three Markdown opens. Treating every capture operation as one uniformly slow parser would obscure the opportunities.

## Evidence and limits

Source inspected:

- bob-cli at `e84753803a4083bbef69e4078ee5ad6f5a6e1f35`.
- bob-mac-capture at `54b02898cb0cdb79b338997f37e4ccfa4254e0c2`.
- Audited decisions: `decisions:mac-capture-is-a-thin-client`, `decisions:capture-expands-unique-type-prefixes`, `decisions:similar-tasks-are-a-settled-heads-up`, `decisions:hidden-walk-marks-refresh-on-show`, and `decisions:idle-capture-shows-ledger-agenda`. The decisions roster was also read.

Experiments ran on **apollo, Linux x86_64**, against installed `bob 0.6.0`, SHA-256 `ccbe4c1c3f5a123105a94fd305fbeb32f44562c9a763ed26e83debc246d8f924`, which returned grammar 41. That executable was not rebuilt from the inspected checkout; matching version/grammar does not establish exact source provenance. All vaults/config/cache/state paths were isolated fixtures. Commands used direct subprocess execution, with stdout/stderr captured, never a login-shell wrapper around bob. No real vault was used.

There are **no current Mac end-to-end measurements in this report**. These timings identify promising work and scaling behavior, not a promised Mac speedup. This was a shared research host, without CPU or page-cache isolation. Thirty samples give a useful exploratory p95 but do not establish a release-quality tail-latency baseline. No production implementation was modified or tested.

## What the current path actually does

The normal Mac analysis path is approximately:

```text
editor change
  -> cancel old analysis / live preview; clear preview outputs
  -> default 50 ms debounce
  -> bob capture-parse; apply semantic spans
  -> start eligible live dry-run preview
  -> request completion, unless absent or served by route cache
  -> publish each current result; discard superseded generations
```

Preview and completion can overlap **after parse**. Completion does not generally wait for preview, but both inherit parse latency. Some rewrite and record flows add further dependencies. An incomplete picker suppresses a doomed preview, and clipboard-enabled preview requires the current compatible parse's `%c` evidence. Those are intentional semantics, not dependencies to remove blindly. See [scheduleAnalysis](https://github.com/bobs-org/bob-mac-capture/blob/54b02898cb0cdb79b338997f37e4ccfa4254e0c2/Sources/BobMacCapture/CapturePanelModel.swift#L21956), [startLivePreview](https://github.com/bobs-org/bob-mac-capture/blob/54b02898cb0cdb79b338997f37e4ccfa4254e0c2/Sources/BobMacCapture/CapturePanelModel.swift#L23678), and [captureLivePreview](https://github.com/bobs-org/bob-mac-capture/blob/54b02898cb0cdb79b338997f37e4ccfa4254e0c2/Sources/CaptureCore/BobProcessClient.swift#L1759).

Several useful optimizations already exist:

- Type expansion skips the normal debounce for a live typed character when Bob's previous completion context establishes an eligible type context. The first trigger and context changes still matter. Do not propose zero-debounce type completion as entirely new. [Code](https://github.com/bobs-org/bob-mac-capture/blob/54b02898cb0cdb79b338997f37e4ccfa4254e0c2/Sources/BobMacCapture/CapturePanelModel.swift#L5222)
- An open task picker filters an in-memory index; typing in its filter is not inherently another subprocess per character. First opening, refreshing, editor changes, and applying a choice are distinct workloads. Route completion also has a client cache. [Filter](https://github.com/bobs-org/bob-mac-capture/blob/54b02898cb0cdb79b338997f37e4ccfa4254e0c2/Sources/BobMacCapture/CapturePanelModel.swift#L13126), [route cache](https://github.com/bobs-org/bob-mac-capture/blob/54b02898cb0cdb79b338997f37e4ccfa4254e0c2/Sources/BobMacCapture/CapturePanelModel.swift#L25738)
- The process client already has independent lanes, cancel-previous behavior, task-cancellation termination, generation checks, concurrent stdout/stderr draining, and a timeout. Large task lists formerly exposed pipe-capacity concerns; removing concurrent drainage would reintroduce them. This is not a design with no cancellation. [Process runner](https://github.com/bobs-org/bob-mac-capture/blob/54b02898cb0cdb79b338997f37e4ccfa4254e0c2/Sources/CaptureCore/BobProcessClient.swift#L2099)
- Bob has per-file snapshot caches, completion-specific theme history, narrow theme lookups, and demand gates for some record/notebook work. A second undifferentiated “vault cache” would duplicate infrastructure. [Snapshot](https://github.com/bobs-org/bob-cli/blob/e84753803a4083bbef69e4078ee5ad6f5a6e1f35/src/native/notebooks/snapshot.rs#L119), [theme catalog](https://github.com/bobs-org/bob-cli/blob/e84753803a4083bbef69e4078ee5ad6f5a6e1f35/src/native/pomodoro_themes/mod.rs#L372)

## Specific opportunities

### 1. A drawer warning adds unrelated work to every parse

`capture_parse::run` unconditionally calls `load_drawer_catalog`. That loader reads and deserializes its disk cache; once its **60-second snapshot TTL** expires, it discovers note paths, fingerprints them, and aggregates drawer data. The parser only uses these known keys for a warning about a plain container bullet matching a drawer name. A simple one-line task has no such warning to produce. [Parse call](https://github.com/bobs-org/bob-cli/blob/e84753803a4083bbef69e4078ee5ad6f5a6e1f35/src/native/capture_parse.rs#L150), [loader](https://github.com/bobs-org/bob-cli/blob/e84753803a4083bbef69e4078ee5ad6f5a6e1f35/src/native/capture_drawers.rs#L386), [consumer](https://github.com/bobs-org/bob-cli/blob/e84753803a4083bbef69e4078ee5ad6f5a6e1f35/src/native/capture_language/editor_parse.rs#L4420)

**Implement first:** a Bob-owned needs check so drafts incapable of producing that warning do not touch the drawer catalog. Derive the check from the grammar or existing parsed structure; a loose string search for `#` is insufficient because the warning concerns plain bullets. Preserve the diagnostic for drafts that can need it. This removes irrelevant work from the shared predecessor of both preview and completion.

A two-stage internal parse is acceptable if measured cheaper: lexical parse identifies needed catalogs, then enriches affected diagnostics. Keep this inside Rust; do not teach Swift a competing grammar.

### 2. `+` still rescans all routable task bodies

`task_parent_candidates` reuses `capture_link_tasks::discover`. Discovery scans capture targets, then reads every eligible target note, parses tasks, builds used-ID sets, reads the current ledger, and constructs candidate metadata. The target snapshot cache does not eliminate this second body-reading/task-parsing pass. Fresh snapshot discovery itself still walks the vault and validates files. [Parent candidates](https://github.com/bobs-org/bob-cli/blob/e84753803a4083bbef69e4078ee5ad6f5a6e1f35/src/native/capture_complete/candidates.rs#L1826), [discovery](https://github.com/bobs-org/bob-cli/blob/e84753803a4083bbef69e4078ee5ad6f5a6e1f35/src/native/capture_link_tasks.rs#L108)

**Implement next:** let target discovery and task extraction share one request snapshot or read-through source. Reuse already retained body bytes. If parsing dominates after that, add task facts to the established per-file cache with an input fingerprint for Tasks settings and all relevant parser policy. Cache source facts, not today's final ordering: ledger position, date-dependent flags, eligibility, and query ranking need current inputs.

Retain complete task search. Returning only ten initial candidates without a query/pagination contract would make valid tasks disappear from the existing local picker. At large sizes, distinguish inventory-transfer cost from query-rendering cost before changing that contract.

### 3. Link previews repeatedly build rich catalogs

`capture` invokes the real batch planner, then budget/theme/presentation enrichment. That is the right semantic foundation: a preview must describe the transaction the writer will perform. The cost problem is repeated access within that path.

`apply_type_agreement`, task-theme lookup, `append_theme_refs`, and unconfigured-theme enrichment contain full `Catalog::load` paths. A full catalog can read every root Markdown note to determine area hues. Some consumers need only configured type sources, display names, or a small set of theme refs. In contrast, `load_for_completion` and `ThemeLookup::load_for_theme_keys` already demonstrate narrower access, though even the latter has a full-load fallback. [Agreement](https://github.com/bobs-org/bob-cli/blob/e84753803a4083bbef69e4078ee5ad6f5a6e1f35/src/native/capture/plan.rs#L1971), [budget and refs](https://github.com/bobs-org/bob-cli/blob/e84753803a4083bbef69e4078ee5ad6f5a6e1f35/src/native/capture/budget.rs#L77), [root hues](https://github.com/bobs-org/bob-cli/blob/e84753803a4083bbef69e4078ee5ad6f5a6e1f35/src/native/pomodoro_themes/scan.rs#L197), [narrow lookup](https://github.com/bobs-org/bob-cli/blob/e84753803a4083bbef69e4078ee5ad6f5a6e1f35/src/native/pomodoro_themes/mod.rs#L864)

The observed 815 opens establish duplication; attributing every open to one of these callers would require stage instrumentation or a stack profile. They do not prove filesystem I/O accounts for the entire duration.

**Implementation direction:** introduce a small, lazy request context for decoded configuration, captured note bytes, today's ledger, theme sources/history/preferences, and needed lookups. Reuse it through planning and response enrichment. Split lightweight vocabulary/display-name needs from full history/hue aggregation. Preserve staged-file overlays: later batch items must see earlier planned edits, and derived values must be invalidated or recomputed when those overlays change. A request cache that freezes the initial day file for the whole transaction would be incorrect.

Do not start by replacing the entire large capture planner. Extract and test the highest-fan-out shared inputs incrementally. `CaptureBatchPlanner` already retains loaded text and preimages; extend that design rather than bypassing it.

### 4. Type completion includes more than a static string list

`#` and `=name` can depend on configuration, theme preferences/history, today's names, inherited task type, leads, parser-safe replacements, and uniqueness rules. The new `auto_apply` decorator tests visible rows and reparses hypothetical replacements. Cache invariant vocabulary normalization/prefix competition where useful, but preserve draft-specific safety checks, hidden-type competitors, Today-name collisions, and UTF-8 ranges. [Type builder](https://github.com/bobs-org/bob-cli/blob/e84753803a4083bbef69e4078ee5ad6f5a6e1f35/src/native/capture_complete/task_types.rs#L45), [auto-apply](https://github.com/bobs-org/bob-cli/blob/e84753803a4083bbef69e4078ee5ad6f5a6e1f35/src/native/capture_complete/auto_apply.rs#L83)

In the small configured vocabulary tested here, warm type completion was already around 10–12 ms on Linux. That makes the scheduling path, first-use work, and realistic configuration sizes important investigations; it does not prove type completion is fast on Bryan's Mac. Do not remove the uniqueness safety checks merely because they appeared recently.

### 5. Measure publication and local filtering, not just child runtime

Current signposts wrap parse, completion, preview, and some type-expansion timing. Add a correlation ID from editor event through result publication and visible frame, with subspans for scheduling, process execution, decoding, index construction/filtering, model application, and layout. Cancellation and supersession should be classified outcomes rather than silently omitted slow samples. [Existing signposts](https://github.com/bobs-org/bob-mac-capture/blob/54b02898cb0cdb79b338997f37e4ccfa4254e0c2/Sources/BobMacCapture/Signposts.swift#L1)

The `+` response grew from about 66 KB to 655 KB in the scaling experiment. Even a zero-cost backend leaves decoding, constructing the local index, fuzzy scoring, and rendering to pay. `updatePickerFilter` synchronously calls `index.presentation`; profile it with a large candidate set. Move measured heavy filtering/index work off the main actor with immutable inputs and cancellation/generation guards; keep selected-row identity stable. Do not assume JSON decoding is on the main actor without checking executor behavior and profiling.

The model also clears preview outputs before the next debounce. That can make a modest delay feel like repeated disappearance. Consider retaining the last rendered card with an explicit updating state, but keep its generation separate from current semantic outputs and submit guards. Reusing stale visuals must not authorize a stale rewrite or write.

## Measurements

All durations below include launching the installed bob executable and capturing output. Each row has one initial invocation followed by 30 sequential warm invocations; p95 uses nearest rank. “Initial” is not an OS cold-cache measurement, and later rows may inherit catalogs populated by earlier rows.

Fixture A: 20 area notes, ten open identified tasks each, an empty `mac_inbox.md`, one daily note, and three configured types. Fixture B: 200 area notes with the same density. Types were BUILD, FIX, READ; default BUILD. Today's BUILD ledger contained `[[area000#^task0]]`. Each area began with `type: "[[area]]"` and `## Tasks`. The Tasks plugin fixture defined Todo, Done, In Progress, Next, and Blocked.

| Operation | A warm median / p95 (ms) | B warm median / p95 (ms) | B response bytes |
| --- | ---: | ---: | ---: |
| Parse `Example task @area000` | 9.010 / 9.922 | 8.075 / 12.651 | 236 |
| Parse `#F` | 9.128 / 11.184 | 9.569 / 11.669 | 502 |
| Complete `+`, `--all-tasks`, cursor 1 | 16.729 / 18.983 | 46.973 / 61.597 | 655,377 |
| Complete `#`, cursor 1 | 10.747 / 13.246 | 11.702 / 12.509 | 1,098 |
| Complete `=F`, cursor 2 | not measured | 9.733 / 12.088 | 545 |
| Dry-run `Example task @area000` | 11.628 / 15.050 | 11.507 / 16.581 | 1,093 |
| Dry-run repeat link `@area000:task0` | 32.282 / 46.580 | 36.208 / 44.603 | 2,031 |

The first small-fixture equals probe used bare `=` and returned no completion context; it is excluded rather than mislabeled as a type-completion measurement. The corrected `=F` probe returned `pomodoro_start_name`.

A separate 200-area/2,000-task copy tested actual new link effects:

| Operation | Initial (ms) | Warm median / p95 (ms) | Response bytes |
| --- | ---: | ---: | ---: |
| Link existing, previously unlinked task: `@area000:task1` | 140.224 | 88.523 / 125.185 | 2,446 |
| Create task and link: `New task @area000:new-task` | 80.503 | 66.583 / 255.451 | 2,340 |

These latter tails varied substantially; the p95 is an exploratory sample, not a reproducible Mac budget. Hashing every fixture file before/after all 62 dry runs verified that this synthetic vault remained unchanged.

Warm syscall traces were collected separately so tracing overhead did not contaminate the timing samples. Counts are `openat` calls matching the fixture's config/Markdown paths, not CPU time, physical disk reads, or all metadata operations.

| Operation, 200-area fixture | Config opens | Markdown opens | Distinct Markdown files |
| --- | ---: | ---: | ---: |
| Parse plain task | 5 | 2 | 1 |
| Complete `+` | 4 | 202 | 202 |
| Complete `#` | 6 | 2 | 2 |
| Complete `=F` | 5 | 2 | 1 |
| Plain task preview | 11 | 3 | 1 |
| Repeat-link preview | 15 | 408 | 202 |
| Fresh existing-task link preview | 23 | 815 | 202 |
| New task plus link preview | 23 | 815 | 202 |

For the drawer experiment, the fixture grew to 1,000 areas/10,000 tasks. Only its synthetic drawer cache's `last_scan_unix` was reset to zero before each of ten parse invocations. Median was **34.277 ms**; the first invocation, which also incorporated the new files, took **138.658 ms**. Ten subsequent unexpired-cache invocations had median **9.165 ms**, maximum **12.393 ms**. Both modes produced the same 236-byte parse response (SHA-256 `3cdb965177664ea8bdeca5d9a68f0ab39be4a0bf01020053e4991a301c77da09`). This isolates unnecessary catalog participation without claiming a tested code-change speedup.

For scale only, adding the ordinary 50 ms debounce to the B medians for parse and `+` completion gives roughly **105 ms before model/render costs**. That is an illustrative critical-path estimate, not a measured end-to-end percentile. A 100 ms feature can be missed even when each individual subprocess looks “fast.”

### Reproduction recipe

Use an isolated temporary directory, direct `subprocess.run`, and set `BOB_DIR`, `BOB_DAY_FILE`, `BOB_CONFIG_FILE`, `XDG_CACHE_HOME`, and `XDG_STATE_HOME` to it. Pin `BOB_NOW='2026-12-02 09:00:00'`. Do not redirect a benchmark at the real vault/cache. Generate the area files as:

```python
for i in range(area_count):
    text = '---\ntype: "[[area]]"\n---\n## Tasks\n'
    text += ''.join(
        f'- [ ] #task Example task {j} for area {i} ^task{j}\n'
        for j in range(10)
    )
    (vault / f'area{i:03}.md').write_text(text)
```

Config:

```yaml
plan:
  default_type: BUILD
types:
  BUILD: yellow
  FIX: blue
  READ: violet
```

Daily note `2026/20261202.md`:

```markdown
## Pomodoros
- [ ] () — BUILD
	- [[area000#^task0]]
```

Use the Tasks status fixture described above, and an empty area-style `mac_inbox.md`. Run each command once, then 30 times; compute elapsed milliseconds with `time.perf_counter_ns()` around the child invocation. Parse stdout and verify successful status/context as well as timing:

```text
bob capture-parse -f json -- 'Example task @area000'
bob capture-parse -f json -- '#F'
bob capture-complete --all-tasks -c 1 -f json -- '+'
bob capture-complete --all-tasks -c 1 -f json -- '#'
bob capture-complete --all-tasks -c 2 -f json -- '=F'
bob capture --dry-run --no-clip -f json -- 'Example task @area000'
bob capture --dry-run --no-clip -f json -- '@area000:task0'
bob capture --dry-run --no-clip -f json -- '@area000:task1'
bob capture --dry-run --no-clip -f json -- 'New task @area000:new-task'
```

For separate Linux tracing, prefix a single warmed call with `strace -f -e trace=openat,getdents64 -o TRACE`. Repeat performance work against a known release build of the exact change, with fixed hardware and controlled workloads, before claiming improvement. Existing `scripts/dev/bench_scans` is useful infrastructure, but its current command list does not cover these editor parse/complete/dry-run cases.

## Adjustments to the requested requirements

The idea is good: capture is a repeated, interactive workflow, and the implementation has measurable avoidable work. The requirement “make it faster” needs more definition to prevent an expensive change that improves the wrong metric. I recommend these explicit adjustments:

1. **Make user-visible latency the acceptance metric.** Measure trigger-to-first-usable completion, key-to-applied type expansion, last-edit-to-current authoritative preview, and picker-query-to-visible rows separately. Measure opening a picker separately from filtering it. Include the debounce and frame publication.
2. **Cover warm, first-use, and invalidated paths.** Include cache expiry, edits from Obsidian/sync, config/theme/settings changes, midnight, wake, vault switching, executable replacement, rapid typing and deletion, and Unicode/IME composition. A repeated exact draft benchmark alone is insufficient.
3. **Preserve semantic fidelity.** Preview and commit use the same planner. No Swift grammar, no omitted side effects disguised as complete previews, no hidden/ambiguous type auto-application, no truncation that silently removes searchable tasks.
4. **Add evidence and automated checks alongside memory.** A decision saying “consider performance” is too weak. Require per-change measurements and structural tests that fail on forbidden reads, redundant scans, and stale result publication.
5. **Keep transport conditional.** Authorize targeted optimization first. Escalate to a persistent helper only if a current Mac profile demonstrates an unmet budget and attributes a material part to repeated process/setup work.
6. **Treat the memory below as proposed.** Adopt it with the selected implementation and measured evidence. This research should not silently establish an accepted architecture choice before the lead synthesis/user decision.

Provisional acceptance targets for normal single-item captures on the smallest supported Mac and a representative vault:

| Interaction | Proposed warm target |
| --- | --- |
| Keystroke echo and local picker-filter main-thread work | p95 within 5 ms; avoid frame stalls |
| First usable completion and type expansion | end-to-end p95 ≤75 ms, p99 ≤150 ms |
| Current authoritative ordinary task/link preview | end-to-end p95 ≤100 ms, p99 ≤200 ms |
| First-use completion / preview | separately track; initial engineering goals ≤250 / ≤400 ms |

These are **proposals, not existing promises or measured feasibility**. Validate them early on the actual Mac; document an explicit exception for inherently larger bulk operations rather than quietly relaxing the ordinary path. Use at least hundreds of interactions for p95 and a larger sample, such as 1,000, before treating p99 as a gate. Record memory, CPU, cancelled-process counts, and background refresh cost as well as elapsed time. Avoid turning a fast menu into an always-running resource drain on an 8 GB machine.

Apple advises keeping continuous main-thread work within a display interval and suggests approximately 5 ms for preparing an update; discrete delays become noticeable around 100 ms. That supports a strict interaction budget, but does not itself mandate the product-specific percentiles above. [Apple: Improving app responsiveness](https://developer.apple.com/documentation/xcode/improving-app-responsiveness)

## Implementation sequence and safeguards

**First, establish a Mac baseline and remove proven unnecessary work.** Extend existing signposts, record actual app/bob versions and vault shape, and capture the user's slow examples. In parallel, land the drawer preflight with a test proving zero catalog access for ordinary drafts. Instrument full catalog construction, note reads, config decodes, and task scans. Keep telemetry metadata-only: no task text or raw paths in production logs.

**Second, reuse inputs inside bob.** Share config decoding and catalog construction per request, make theme enrichment narrow, and reuse snapshot bodies for `+`. Add task-fact caching only where measurements justify it. Reuse the existing cache's build/schema/input identity, race-aware fingerprinting, and graceful miss behavior; preserve current cache-bypass parity tests. Do not replace all caches with a new storage system to fix a few duplicate calls.

**Third, improve the interaction schedule and publication.** Keep preview and completion independently publishable, priority-order active editor work ahead of optional prefetch/related/idle scans, and bound concurrent obsolete work. Use immediate or very short coalescing for explicit triggers after eliminating needless work. Keep the longer settled lane for Similar Tasks, as required by its decision. Audit repeated parses caused by caret-only changes: the same draft's parse can be reused when its dependencies and semantic revision are unchanged.

The parse-before-completion dependency can be shortened in two ways. Prefer a narrowly scoped additive analysis response that returns authoritative parse plus requested completion from the same Rust request context if profiling shows serial setup still matters. Keep expensive preview independently publishable; a “one request” API that withholds completion until the whole preview finishes can be slower. Alternatively speculate completion concurrently only where authoritative prior metadata makes that safe and measurements show the extra work is affordable. Do not start every possible subprocess on every character.

**Fourth, add scoped client snapshot reuse where safe.** A snapshot for a parent-task inventory can make repeated openings cheaper, and a normalized type inventory can avoid repeated presentation work. Their cache identity must distinguish executable/grammar, vault, config/settings, theme preferences/history, day/clock-sensitive state, scope, and relevant revisions. Draft-specific replacement ranges, relations, and `auto_apply` proofs cannot be transplanted between drafts by row index or prefix alone. Keep catalog data and exact-draft response data separate.

Reuse the existing vault watcher and its overflow/root-change handling. Refresh on applicable note/config/journal/settings changes and after successful writes; invalidate on vault/executable changes and day/wake transitions. External config can live outside the vault and needs its own invalidation. Coalesce a burst into one refresh and detect lost events with reconciliation/show-time validation. Apple's filesystem-event guidance requires recursive rescan on dropped/coalesced events marked `MustScanSubDirs`; events are invalidation hints, not a complete transactional change feed. [Apple: Using the File System Events API](https://developer.apple.com/library/archive/documentation/Darwin/Conceptual/FSEvents_ProgGuide/UsingtheFSEventsFramework/UsingtheFSEventsFramework.html)

Stale presentation is different from executable authority. An old card may stay visible as updating; its spans/proposals must not overwrite the latest draft. A real submission replans against current state and retains guarded preimages/read dependencies. Do not simply replay a cached preview write-set. Preserve clipboard consent and priority-roll seed behavior, aggregate submission, and the existing close/override/choice guards. The writer's preimage checks are optimistic checks, not a claim of a fully serialized cross-process transaction. [Commit guards](https://github.com/bobs-org/bob-cli/blob/e84753803a4083bbef69e4078ee5ad6f5a6e1f35/src/native/capture/commit.rs#L167)

**Finally, evaluate transport only against the remaining gap.** If setup and repeated cache deserialization remain a major share after these changes, prototype an **app-owned, read-only persistent bob child over framed/versioned stdio**, not a machine-wide service. Share the same Rust handlers; identify requests by ID and draft revision; bound queues; discard/cancel superseded reads; keep completion from waiting behind expensive preview work. Include capability negotiation, executable replacement restart, EOF/crash recovery, bounded memory, dependency invalidation, and fallback to the existing commands. Keep writes on the existing one-shot authoritative capture path initially. Automatically retry only idempotent reads, never an uncertain write.

This transport would require a new decision partially superseding the current subprocess-specific rule while retaining Bob's sole semantic ownership. The thin-client decision explicitly names measured Mac spawn latency as a reopening condition. The historic approximately 5 ms spawn observation in that record is not evidence of today's exact Mac overhead.

## Alternatives and why I would not lead with them

| Approach | Assessment |
| --- | --- |
| Set every debounce to zero | May save 50 ms initially, but can multiply wasted scans and contention; eligible type edits already skip it. Use selectively after reducing work. |
| Increase debounce to reduce load | Can lower CPU while directly worsening the reported delay. Keep long settling for optional enrichment, not basic completion. |
| Cache final responses by draft text alone | Misses caret, settings, vault, date, hidden types, and source edits. Dangerous for ranges and auto-apply. |
| Move parser/preview logic into Swift | Violates the single semantic authority and creates the drift the thin-client architecture was chosen to eliminate. |
| New global daemon/database index now | Adds lifecycle and invalidation work before demonstrating that process startup is dominant. A future local helper is narrower. |
| Rust FFI/static library now | Could remove serialization/spawn overhead but introduces ABI/build/distribution coupling. Existing decision already considered it; measurements should reopen it. |
| Truncate completion rows or show a simplified “likely” preview | Changes search/semantic behavior. Only consider explicit incremental/paged results with a designed contract and authoritative final result. |
| Build everything concurrently | Exposes the 8 GB target to redundant scans and memory churn. Prioritize and bound work; parallelism is not a substitute for eliminating it. |

## What should prevent regression

Use deterministic tests for invariants and hardware measurements for time:

- Ordinary parse performs no drawer scan; unrelated record/notebook catalogs stay untouched. A relevant drawer draft retains the same warning.
- A capture request decodes each required config input once and builds each expensive catalog at most once per dependency revision. Source-read counts stay bounded by affected inputs, with explicit exceptions for operations whose semantics require broad scans.
- Warm/cold/cache-bypass results remain semantically equivalent. Exercise file creation/deletion/rename, same-size content replacement, recent-write races, settings changes, theme hides, and missing/corrupt caches.
- Inject slow obsolete reads followed by fast newer ones; only the newer generation publishes. Completion publication is independent of a slow preview. Cancellation must actually stop obsolete child work without killing a started write.
- Exercise large picker inventories, bulk drafts, emoji/combining characters, cursor movement, type-ahead, backspace/undo, and IME input. Preserve unique-prefix safety and current Return behavior.
- Compare dry-run and actual capture outcomes in disposable fixture vaults; no preview path mutates the vault. Preserve staged-batch dependencies and stale-preimage refusal.
- Run macOS builds and actual tests for Mac source changes. Portable Swift checks do not compile the AppKit target. Follow the repository's scratch-build and exact-SHA macOS CI requirements; do not land uncompiled Swift.

Measure realistic small/current/large vaults, large config/type vocabularies, and cache expiry on release builds. Keep relative regression checks and absolute user-visible goals separate. Ordinary shared CI should enforce the structural invariants; a controlled Mac performance lane should own tight wall-clock thresholds. A flaky 75 ms assertion on an arbitrary loaded runner does not protect the user.

## Proposed decision memory

Suggested new strand: `decisions:capture-feedback-has-a-latency-budget`, stored as a concise decision record in bob-cli's decisions web. Adopt after implementation choice/acceptance; do not rewrite accepted bodies of existing decisions. Re-publish generated memory with `sase memory init` when adopting. The accepted entry should link this report and exact implementing commits; detailed benchmark fixtures and tunable numeric targets belong in performance documentation/tests.

> **Capture Feedback Has A Latency Budget**
>
> **Applies to.** bob-cli capture parse/completion/preview and Bob Mac Capture scheduling, caching, and presentation.
>
> **Claim.** Capture feedback is an interactive performance contract. Changes affecting these paths must measure trigger-to-usable completion and edit-to-current preview on the supported Mac, including scheduling and publication, and preserve the documented latency budgets. First-use, warm, and invalidated performance are distinct results. Relevant CI checks enforce both semantic equivalence and bounded work.
>
> Bob remains the sole authority for grammar, candidate eligibility/replacement, and preview/write planning. The Mac owns timing, cancellation, cached presentation, and pixels. Ordinary typing must not introduce unrelated whole-vault discovery, repeated construction of the same catalog within one request, network work, or blocking main-thread work. Broad operations must identify their necessary scope and keep their work out of unrelated feedback paths.
>
> Cache reusable source facts with dependency identity; recompute draft-specific proofs and staged effects. Current results alone may apply semantic edits. Held visuals are visibly updating. Cache misses, corruption, external edits, day changes, and lost watcher events have a defined recovery path. Submission revalidates through the guarded writer; a cached preview never authorizes a stale write.
>
> **Why.** Capture is used while forming a thought. Delayed feedback and repeated disappearing cards interrupt that activity. Research found avoidable drawer scans on plain parses and repeated catalog/file reads on link previews despite existing caches. Selective loading, request reuse, and bounded scheduling address those costs without introducing a second grammar. More debounce hides work at the cost of response time; a persistent service adds lifecycle complexity before its benefit is measured.
>
> **Cost.** Maintainers must maintain dependency/invalidation rules, benchmark representative interactions, and keep a controlled Mac baseline. Memory alone is insufficient; structural regression tests and performance evidence are part of feature delivery.
>
> **Reopens when.** Measured Mac performance misses the documented budget after unnecessary work is removed, vault scale changes materially, or another frontend needs shared residency. Transport may change with evidence; semantic ownership and freshness guarantees remain.
>
> **Evidence.** `research:202612/capture_panel_latency_hot_paths_and_performance_contract__cdx.md`; add exact implementation and Mac measurement references before acceptance. Governing links: `[[decisions:mac-capture-is-a-thin-client]]`, `[[decisions:capture-expands-unique-type-prefixes]]`, `[[decisions:similar-tasks-are-a-settled-heads-up]]`, `[[decisions:hidden-walk-marks-refresh-on-show]]`.

This record makes a durable tradeoff and states reopening conditions. It avoids prescribing an unproven daemon or freezing every timing constant forever. Its on-demand roster summary should name capture feedback performance so future planners can find it. Because capture already requires consultation of the decisions roster, no large always-loaded core note is needed.

## Recommended solution

**Implement a measured, incremental performance pass across bob-cli and Bob Mac Capture, beginning with lazy drawer access and shared/narrow catalog reads.** The observed work amplification gives these changes a stronger basis than a transport rewrite. Then remove unnecessary scheduling delay and redundant same-draft work, profile large picker filtering/publication, and add scoped snapshot reuse with explicit freshness rules. Preserve the current authoritative planner and guarded submit path throughout.

Ship the decision memory together with structural regression checks and measured Mac interaction budgets. If those targeted changes cannot meet the budget and a current Mac profile identifies process/setup overhead as a substantial remaining cause, build an app-owned persistent read-only bob helper as the next step. That sequence improves the present implementation while making any larger architectural change a decision based on evidence.
