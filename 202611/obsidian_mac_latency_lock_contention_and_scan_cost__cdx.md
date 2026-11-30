# Speeding up Bob operations in Obsidian on the Mac

Independent research by **cdx**, 2026-11-30. No other report, transcript, or findings from this research swarm were consulted.

**The strongest finding is real contention for Bob's shared maintenance lock, combined with several seconds of reconciliation work even without writes.** In the Mac's retained Command Mode history, 15 of 45 reconciliation runs encountered lock contention; the slowest lasted 76.7 seconds. Separately, read-only reconciliation previews currently take about 3.8 seconds. These are stronger leads than generic advice to disable plugins or buy more RAM. Some editor operations also have plausible expensive paths, but I did not reproduce a user-triggered slow gesture and cannot yet attribute all perceived slowness to one cause.

## Evidence and scope

I inspected the bob-cli workspace at `308a71e9d9297b8dcd960425798b15a74a23dfca`, opened bob-plugins through SASE at `460476d895453be603be7ed09f5d1cdf15672535`, and opened chezmoi at `50dbbdb26295d914feb7306047155d37e9bdce34`. Source links below are pinned to those revisions. The Mac was reachable through its configured SSH alias. I used read-only OS probes, Obsidian's existing CLI and runtime APIs, retained command logs, `cronctl` status/logs, and Bob's explicitly read-only commands and reconciliation preview.

No plugin, vault note, scheduler, setting, or application state was deliberately changed to optimize performance. Short-lived event listeners used for the idle measurement were removed in `finally`. Read-only snapshot calls can warm application caches. No write command was benchmarked. I did not open or inspect another swarm researcher's output.

The running environment was:

| Item | Observation |
| --- | --- |
| Mac | macOS 26.5, arm64, 8 GiB RAM |
| Bob | 0.6.0; `/Users/bbugyi/.cargo/bin/bob` is a native arm64 executable |
| Obsidian | 1.15.1, installer 1.14.4; Electron 43.7.7 / Chromium 150.0.7871.250; runtime arm64 |
| Enabled community plugins | 20 |
| Visible vault | 9,251 files, including 7,066 Markdown files |
| Tasks plugin | 5,887 indexed tasks across 669 task-bearing paths; cache reported `Warm` |
| Workspace | Six Markdown leaves; one Bob plan block; zero dashboard collection widgets at the measured instant |
| Memory | About 4,576.5 MiB swap used; approximately 2.27 GiB occupied by the compressor; renderer RSS about 732 MiB in one sample |
| Other OS observations | `memory_pressure -Q` reported 37% system-wide memory free; about 76 GiB disk available; no recorded thermal/performance warning from `pmset -g therm` |

The six checked Bob plugin versions matched the opened source manifests: ledger-tools 1.181.1, navigation-hotkeys 2.108.0, block-id-prompt 1.46.0, task-status-cycler 1.65.2, command-mode 0.7.0, and chips 0.16.0. This is version agreement, not a byte-for-byte deployed-build or CLI commit verification.

## What is measurably slow

### Historical command latency and lock waits

I aggregated only command identifiers, durations, outcomes, and retry reasons from `~/.local/state/bob-cli/command-mode/runs/`; note bodies and command output were not reproduced in this report. The 142 retained records with durations contained:

| Command Mode entry | Runs | Median recorded duration | Maximum |
| --- | ---: | ---: | ---: |
| task-reconcile | 45 | 5.992 s | 76.712 s |
| gkeep-pull | 33 | 5.447 s | 36.668 s |
| gcal-sync | 31 | 6.871 s | 28.630 s |
| gmail-sync | 19 | 20.117 s | 34.309 s |
| bank-import | 12 | 4.485 s | 7.747 s |
| albums-sync | 1 | 2.092 s | 2.092 s |
| records-check | 1 | 0.483 s | 0.483 s |

The reconciliation records span **November 16–30, 2026**. Fifteen runs logged 36 retry decisions, all with `reason=lock_contention`. Their logged backoff delays sum to **211.180 seconds**. The 15 contended runs had a median of 9.551 seconds; the other 30 had a median of 5.267 seconds and a maximum of 8.546 seconds. The four longest reconciliation runs were 76.712, 55.504, 44.558, and 31.879 seconds, with six, five, five, and four contention retries respectively.

This establishes that contention materially affected actual commands used from Obsidian. It does **not** establish which process owned the lock in each historical incident. Command Mode timestamps begin before editor-save and queue work, so recorded duration is an application-level measure rather than isolated child CPU time. Outcomes also differ: reconciliation included 29 completed, 15 attention, and one failed run. These are heterogeneous history, not controlled regression benchmarks. See the [run engine](https://github.com/bobs-org/bob-plugins/blob/460476d895453be603be7ed09f5d1cdf15672535/plugins/bob-command-mode/src/060-runner.js#L150) and [record timestamps](https://github.com/bobs-org/bob-plugins/blob/460476d895453be603be7ed09f5d1cdf15672535/plugins/bob-command-mode/src/050-run-store.js).

The retry policy explains how waits can become conspicuous: reconciliation defaults to a 120-second retry budget and uses jittered backoff ceilings of 2, 4, 8, 16, then 30 seconds. A lock released just after an unsuccessful attempt can leave an interactive command sleeping until its next retry. Setting the timeout to zero would merely fail faster; it would not make a successful operation cheaper. See [retry policy](https://github.com/bobs-org/bob-cli/blob/308a71e9d9297b8dcd960425798b15a74a23dfca/src/native/task_status_hooks/retry.rs#L54) and [CLI default](https://github.com/bobs-org/bob-cli/blob/308a71e9d9297b8dcd960425798b15a74a23dfca/src/native/task_status_hooks/mod.rs).

### Current command measurements

I timed native processes **on the Mac**, using Python `time.perf_counter()` around `subprocess.run`, capturing and discarding output. These numbers exclude SSH transport and interactive shell startup. Commands ran sequentially against the existing vault with ordinary applications/background work present; caches were not flushed.

| Read-only command | Samples, milliseconds | Median |
| --- | --- | ---: |
| `bob --version` | 7.09, 6.08, 6.18, 6.59, 6.07 | 6.18 ms |
| `bob plan -f json` | 1247.31, 571.39, 532.70, 572.22, 635.72 | 572.22 ms |
| `bob walks -f json` | 678.19, 596.01, 782.03, 592.81, 583.74 | 596.01 ms |
| `bob capture-pomodoros -t -f json` | 84.25, 70.57, 71.13, 71.06, 69.37 | 71.06 ms |
| `bob task reconcile --dry-run -f json` | 3847.18, 3851.80, 3670.55 | 3847.18 ms |

Every sample exited zero. The preview skips lock acquisition, waiting, staging, and writes; its cost demonstrates substantial planning/computation/I/O independent of writer contention. It is not directly subtractable from historical write timings because the inputs and execution paths differ. Process startup itself is a small fraction of the slower commands. A daemon justified only by eliminating a roughly six-millisecond spawn is premature.

### Current UI observations

An eight-second passive sample recorded zero vault modifications, zero metadata-change events, zero Tasks cache updates, and zero browser long tasks. A 100 ms timer had a maximum observed extra delay of 2.4 ms. JavaScript heap use was about 540 MiB. This is evidence of a quiet interval, not evidence that editing, closing tasks, or opening panels is fast.

Direct read-only method samples gave:

| Operation | Five samples, milliseconds | Interpretation |
| --- | --- | --- |
| Warm `freshnessEnsureMemo` | 0.3, 0, 0, 0.1, 0 | The existing memo is very effective when valid. |
| `dashboardCollectionsSnapshot` | 44.3, 11.9, 11.6, 11.5, 11.3 | Repeated full metadata counts have a real cost, but there were zero displayed collection widgets in this sample. |
| Already-built task-wikilink index `snapshot({})` | 103.1, 40.9, 8.3, 8.3, 9.7 | A first measured call can exceed an interaction budget even while the index reports ready; the cause of that first-call cost was not isolated. |

The task-wikilink index held 2,351 entries and returned 5,597 rows. That is a different index/scope from the Tasks plugin's 5,887 tasks; the difference alone is not a defect. The snapshot probe did not open a picker, add live-editor overlays, or measure a complete keypress-to-paint interaction.

Obsidian's retained startup report showed **2,665.2 ms total**, including 773.5 ms for community plugins. Ledger-tools accounted for 255.4 ms, navigation-hotkeys 106.1 ms, and Command Mode 66 ms. This was an existing startup record, not a fresh cold-launch experiment. Startup tuning can help, but cannot explain a 77-second reconciliation operation.

## Background maintenance is part of the problem surface

`cronctl status mac --all-schedulers --json` reported the managed crontab **in_sync**, with no unmanaged lines. The managed `bob-tick` job runs every five minutes; individual steps choose their own due times. A separate loaded `com.bbugyi.bob-vault-sync` LaunchAgent was verified with `launchctl print` to have a **15-second interval**. Its latest status sample showed a successful **2.102-second** sync cycle. One duration is not a long-term lock-duty-cycle measurement.

Recent tick logs on November 30 included:

| UTC start | Selected work | Whole tick duration |
| --- | --- | ---: |
| 12:05 | Gmail 29.8 s; projects 6.2 s; tasks 17.3 s, with projects/tasks reporting no changes | 55 s |
| 12:10 | Refs 171.1 s; projects 5.4 s; tasks 11.2 s, all reporting no changes | 190 s |
| 12:30 | Calendar 18.3 s; projects 7.2 s; tasks 12.2 s; tidy 6.2 s | 46 s |
| 12:45 | Projects 14.7 s; tasks 12.5 s; tidy 3.6 s | 33 s |

These observations make maintenance overlap a credible contributor, but elapsed step time is not lock-hold time. Important existing safeguards prevent simplistic conclusions:

- `bob tick` **already executes children in order and does not hold one vault lock across the whole pass**. Merely introducing sequential scheduling would duplicate existing behavior. [Tick contract](https://github.com/bobs-org/bob-cli/blob/308a71e9d9297b8dcd960425798b15a74a23dfca/docs/tick.md)
- Current reference-scan code runs preparation without the shared maintenance lock and returns without acquiring it on a no-work scan. Consequently, the 171-second unchanged scan is not evidence of a 171-second shared-lock hold. It can still compete for CPU, memory, and disk. [Reference scan mutation window](https://github.com/bobs-org/bob-cli/blob/308a71e9d9297b8dcd960425798b15a74a23dfca/src/native/highlights_ref/scan_apply.rs#L1)
- Reconciliation acquires its maintenance lock **before** scanning and computing its result. That gives a concrete place to investigate shortening the protected interval while retaining snapshot validation. [Reconciliation orchestration](https://github.com/bobs-org/bob-cli/blob/308a71e9d9297b8dcd960425798b15a74a23dfca/src/native/task_status_hooks/sync.rs#L315)
- Vault sync holds the shared lock across its cycle. Its frequency is therefore relevant to interactive wait probability. [Sync lock](https://github.com/bobs-org/bob-cli/blob/308a71e9d9297b8dcd960425798b15a74a23dfca/src/native/vault_sync.rs#L250), [managed LaunchAgent](https://github.com/bbugyi200/dotfiles/blob/50dbbdb26295d914feb7306047155d37e9bdce34/home/Library/LaunchAgents/com.bbugyi.bob-vault-sync.plist)

I did not change cadence, stop synchronization, or attempt to run overlapping writers. The specific historical lock owners remain unknown.

## Concrete code opportunities and existing optimizations

**Repeated native task indexing.** `count_lanes()` obtains Next and Pending counts through two independent `query_matching_descriptions()` calls. Each call constructs `TaskIndex::read`, which enumerates, reads, and parses Markdown files before executing its query. A reusable `RichTaskIndex` already exists, and the freshness scanner already shares one instance across several queries. Sharing an index for plan counts is therefore an incremental change with a clear precedent. It removes duplicated indexing work; it does not imply the entire command becomes twice as fast. The native scanner skips hidden directories and `_conflicts`, but otherwise visits Markdown recursively, so moving old files to another visible folder does not automatically reduce its input. [Lane counts](https://github.com/bobs-org/bob-cli/blob/308a71e9d9297b8dcd960425798b15a74a23dfca/src/native/plan_budget/mod.rs#L553), [query/index construction](https://github.com/bobs-org/bob-cli/blob/308a71e9d9297b8dcd960425798b15a74a23dfca/src/native/dataview/tasks/mod.rs#L219), [file scan](https://github.com/bobs-org/bob-cli/blob/308a71e9d9297b8dcd960425798b15a74a23dfca/src/native/dataview/tasks/index.rs#L23), [existing reuse](https://github.com/bobs-org/bob-cli/blob/308a71e9d9297b8dcd960425798b15a74a23dfca/src/native/freshness/scan.rs#L180).

**Conditional whole-vault reads in editor dependency operations.** `readDependencyRecoveryVaultContents()` walks all Markdown files and sequentially awaits cached reads, retaining their text in a Map, with open-editor contents taking precedence. Callers include dependency removals/recovery; adding a dependency does not universally take this path. The task cycler's successor machinery already has a warm Tasks-cache path that reads candidate notes only. Extend that established approach where semantics permit; do not claim every close currently scans the whole vault. The observed 669 task-bearing paths versus 7,066 Markdown files suggests useful selectivity, but is not a guaranteed 10× speedup. [Recovery snapshot](https://github.com/bobs-org/bob-plugins/blob/460476d895453be603be7ed09f5d1cdf15672535/plugins/bob-navigation-hotkeys/src/590-plugin-dependency-stage.js#L83), [conditional caller](https://github.com/bobs-org/bob-plugins/blob/460476d895453be603be7ed09f5d1cdf15672535/plugins/bob-navigation-hotkeys/src/580-plugin-properties-and-dependency-edit.js#L460), [existing warm pool](https://github.com/bobs-org/bob-plugins/blob/460476d895453be603be7ed09f5d1cdf15672535/plugins/task-status-cycler/src/135-plugin-successors.js#L193).

**Refresh breadth and repeated rendering.** Ledger-tools schedules plan refreshes on broad metadata events and Tasks cache updates, and has a five-second plan repaint timer. The scheduler coalesces work in a 150 ms window; that alone does not make successive changed-file batches cheap. Plan painting rebuilds the plan container, with special handling that preserves its stats-strip host. Dashboard collection snapshots enumerate metadata across the vault; they already share the count between chips within one refresh and avoid refresh work when no widgets exist. Potential improvements are dependency-specific dirty generations, one settled snapshot per event burst, visible-view gating, and skipping unchanged rendered output. They need a trace during the slow operation: the quiet UI sample gives no evidence of a current runaway refresh loop. [Lifecycle subscriptions/timer](https://github.com/bobs-org/bob-plugins/blob/460476d895453be603be7ed09f5d1cdf15672535/plugins/bob-ledger-tools/src/170-plugin-lifecycle.js#L484), [plan scheduling/painting](https://github.com/bobs-org/bob-plugins/blob/460476d895453be603be7ed09f5d1cdf15672535/plugins/bob-ledger-tools/src/290-plugin-today-and-location.js#L298), [collection counts](https://github.com/bobs-org/bob-plugins/blob/460476d895453be603be7ed09f5d1cdf15672535/plugins/bob-ledger-tools/src/200-plugin-dashboard.js#L40).

**Existing fast paths should be preserved.** Freshness already memoizes its task calculations and throttles configuration checks. Stats already has a cache and a queue that runs one fetch at a time. The wikilink picker already has an incrementally maintained index, task metadata prefilter, live-buffer overlays, and chunked warmup. It has CPU-budget tests for 6,500 notes/5,000 tasks, including 16 ms build chunks, 50 ms warm snapshot/order, and 12 ms rank work. These tests are useful regressions, but best-of warmed synthetic CPU samples do not establish Mac wall-clock tail latency or first-open latency. [Freshness memo/config](https://github.com/bobs-org/bob-plugins/blob/460476d895453be603be7ed09f5d1cdf15672535/plugins/bob-ledger-tools/src/230-plugin-freshness-api.js), [stats queue](https://github.com/bobs-org/bob-plugins/blob/460476d895453be603be7ed09f5d1cdf15672535/plugins/bob-ledger-tools/src/236-plugin-stats-cache.js), [picker index](https://github.com/bobs-org/bob-plugins/blob/460476d895453be603be7ed09f5d1cdf15672535/plugins/block-id-prompt/src/036-task-wikilink-index.js), [performance tests](https://github.com/bobs-org/bob-plugins/blob/460476d895453be603be7ed09f5d1cdf15672535/scripts/test-block-id-prompt-task-wikilink-index-performance.cjs).

## What to measure before a larger redesign

Capture one representative instance of each affected gesture: opening `((`, navigating `]s`, closing a task, removing a dependency, and running a Command Mode writer. Measure input-to-first-feedback, input-to-committed-result, and input-to-settled-paint separately. Record save time, writer-queue time, lock wait, computation, write/validation, and refresh time. For locks, record owning command/PID, acquisition/release, hold duration, and waiter delay; aggregate command names rather than private note contents.

Use short Chrome Performance recordings for editor operations and correlate them with Bob/tick timestamps. Inspect long tasks, parsing, style/layout, garbage collection, and repeated callbacks. Obsidian's CLI already exposes developer tools and startup diagnostics, so a new profiling plugin is unnecessary. [Obsidian CLI](https://obsidian.md/help/cli), [Chrome Performance reference](https://developer.chrome.com/docs/devtools/performance/reference).

For acceptance, compare the same gestures, vault, and open views before/after; collect enough repeated samples to report a meaningful median and p95, separating first-use from steady-state and busy-maintenance from quiet periods. The five-sample probes here cannot support a stable p95. Suggested interactive targets are first feedback under 100 ms and routine UI-only completion under 200 ms, with no avoidable >50 ms main-thread tasks; these are proposed targets, not measured guarantees. Keep completion/correctness checks separate from immediate feedback so a spinner is not mistaken for a speedup.

Memory is a worthwhile low-effort A/B experiment: compare the same operations after reducing browser/app load and unnecessary rendered panes, while recording Activity Monitor's Memory Pressure and swap *rate*. Used swap is historical and does not, by itself, prove current pressure. The quiet sample and 37% memory-free diagnostic argue against declaring RAM the sole cause. Hardware replacement should depend on repeatable pressure-correlated stalls after software work. [Apple's memory-pressure guidance](https://support.apple.com/en-us/guide/activity-monitor/actmntr34865/mac).

For display-only reads, Obsidian recommends `cachedRead`; mutation paths still need fresh/validated data. A cache optimization must preserve open-buffer precedence, cross-note dependency changes, external writes, rename/delete, settings changes, and date/snooze deadlines. [Obsidian Vault API guidance](https://docs.obsidian.md/Plugins/Vault). Governing Bob decisions reviewed include `decisions:today-is-read-from-the-ledger`, `decisions:task-lanes-are-sticky`, and `decisions:review-attention-follows-the-walk`: faster projections must not invent a second stored Today state, alter lane transitions, or omit review tiers.

Startup work can be deferred until layout is ready and optional views can load on demand, as Obsidian recommends. Given the observed 2.7-second startup, this ranks below runtime work. Blanket plugin removal, clearing all caches, disabling hardware acceleration, moving the vault to a remote disk, or adding another sync engine has no supporting evidence here. Dataview/Tasks are functional dependencies of several Bob views. Existing memory says Git sync is the sole active synchronization model. [Obsidian load-time guidance](https://docs.obsidian.md/plugins/guides/load-time).

## Ranked optimizations to consider

Ranked by present evidence, likely user-visible benefit, and implementation cost. The order should change if a gesture trace identifies a different dominant cost.

1. **Reduce shared-lock contention and interactive retry delay.** This is the strongest demonstrated source of very long waits: 15/45 reconciliation runs contended, with 211 seconds of logged backoff. Add lock-owner/hold-time evidence, then shorten reconciliation's protected interval by planning from a snapshot outside the lock and validating the complete read set under it, following the existing reference-scan pattern. Evaluate fairer access for interactive writers and bounded prompt wake-up when a holder releases. As a small reversible experiment, compare vault-sync's current 15-second cadence with 30–60 seconds; the tradeoff is slower cross-device propagation. Preserve exclusive writes, preimage checks, recovery, and one sync engine. **Confidence: high that contention matters; exact holder-specific fix still requires measurement. Effort: small cadence experiment, medium/high coordination changes.**

2. **Reuse parsed task data within a command, then optimize reconciliation's measured planning stages.** Start with one task index for both Next and Pending counts; `RichTaskIndex` already provides the needed pattern. Instrument reconciliation's scan, parse, graph/projection, and validation phases before optimizing its 3.8-second preview path. Share already-read text and derived indexes across stages where their inputs are identical. This benefits local report latency and can reduce time spent holding the maintenance lock. **Confidence: high for duplicate work and measurable baseline cost; speedup unquantified. Effort: small/medium for lane reuse, medium for reconciliation.**

3. **Reduce no-change background work while preserving due-time behavior.** Recent tick passes spent seconds in unchanged projects/tasks/tidy steps and nearly three minutes in an unchanged reference scan. Investigate dirty-input generations or content-addressed summaries and a longer cadence for expensive optional work during interactive sessions. Existing reference change gating and ordered tick execution already exist; improve missed cases rather than reimplement them. Date transitions, scheduled tasks, snooze deadlines, configuration changes, and failed/recovery states must invalidate any no-op shortcut. **Confidence: high that background work is substantial; impact on the reported gesture is conditional. Effort: medium; cadence trials small.**

4. **Replace remaining full-vault dependency-recovery reads with validated candidate-note reads.** Apply the cycler's existing warm Tasks-cache/overlay approach to dependency-removal paths that still gather every Markdown body. Retain a correct cold fallback and explicit handling of missing/stale indexes, unknown metadata, and external edits. Prioritize this if dependency edits or task-card commits are the slow gestures. **Confidence: high in source opportunity, medium/low in attribution without a gesture trace. Effort: medium.**

5. **Coalesce refreshes around changed inputs and skip unchanged or hidden renders.** Reuse one generation-tagged snapshot across badges, the plan view, and related widgets; restrict broad invalidation where dependencies are known; let time-driven labels update without reconstructing unrelated content. Keep user-requested refresh and rollover behavior. Profile first: warm freshness was already sub-millisecond, and no collection widgets were active during sampling. **Confidence: medium; strongest for post-write bursts or many open views. Effort: medium.**

6. **Run a memory-load A/B test and keep the lighter working set if it helps.** Close unnecessary heavy browser/app workloads and rendered Obsidian panes while preserving the working notes, then repeat the same gesture measurements. The 8 GiB machine and substantial compressed/swapped memory justify this inexpensive experiment. Recommend a higher-memory Mac only if current pressure and swap-rate measurements consistently track the remaining stalls. **Confidence: medium as an experiment, low as a proven root cause. Effort: low initially; hardware cost high.**

7. **Smooth first-use picker work and add Mac wall-clock regression coverage.** Investigate the 103 ms first measured snapshot of an already-ready task index, while preserving its 8–10 ms steady-state behavior. Consider idle preparation of the actual presentation snapshot, cached ordering keyed by index generation, and avoiding unnecessary work on selection-only updates. Add end-to-end first-open and typing measurements rather than relaxing existing CPU budgets. **Confidence: medium; one first-call sample is insufficient to establish a persistent fault. Effort: small/medium.**

8. **Tune startup and optional view loading only after runtime bottlenecks.** Defer expensive optional initialization and avoid restoring views that are not needed. The recorded startup budget suggests hundreds of milliseconds of opportunity, not the tens of seconds seen in contended commands. Matching Bob plugin versions and native arm64 binaries make blind redeployment or architecture changes poor first bets. **Confidence: medium for bounded startup gains, low for resolving general operation latency. Effort: small/medium.**

9. **Consider a persistent native task index/service only if profiling still justifies it after simpler reuse.** Cross-command incremental parsing could help if repeated full scans remain dominant. It also adds invalidation, crash recovery, versioning, bounded-memory, and multi-writer coordination obligations on an 8 GiB machine. First exploit within-command sharing and existing in-app indexes; the measured six-millisecond process baseline does not justify a daemon on its own. **Confidence: conditional. Effort: high.**
