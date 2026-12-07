# Highlights Cmd+S latency and scoped reference synchronization

Researcher: **cdx** · 2026-12-07 · Independent investigation

## Recommendation

Make the automatic action after saving in Highlights synchronize the saved PDF, with a small coalesced set for saves to several documents. Retain a full-library scan for explicit maintenance and scheduled repair. Preserve the existing asynchronous save observer, file coordination, and write guards.

A new remote-work flag is not the best primary fix. The current Cmd+S integration invokes **`bob ref scan -a -w -f json`**, not `bob ref sync <pdf>`. The former examines the whole library. The old apollo/athena PDF-pull hook was removed in October; the Mac's latest recorded writing scan reports **863 PDFs, no hook, one coordinated PDF update**. A controlled local experiment also reproduced multi-second full scans with no remote work.

Treat two symptoms separately:

- **Long synchronization:** the full-library scope and repeated local validation are established costs. Even the single-PDF command has a vault-wide task-index cost.
- **Highlights appearing frozen:** coordinated PDF save/reload is the strongest integration-specific explanation, with CPU/I/O contention and Highlights' own save/export work also plausible. No live freeze was reproduced or stack-sampled in this investigation, so attribution remains provisional.

The best first product change is a safe, scoped save operation, accompanied by timing that distinguishes planning, locking, PDF coordination, and UI refresh. Simply backgrounding the command would repeat what the app already does.

## Scope and evidence quality

Inspected source revisions:

| Repository | Commit |
| --- | --- |
| `bobs-org/bob-cli` | `d2c2d05368fbabab75e1b1106472d1d0d4f40b38` |
| `bobs-org/bob-mac-capture` | `c688111e8a2a432d34d73a059b04b3a4cf36dd52` |
| `bbugyi200/dotfiles` (chezmoi) | `0943f0aa593ad6729209371112e55c19744ddeb5` |

All repository files and history were read from checkouts opened through SASE. I did not locate, read, or consult the other researchers' reports, transcripts, or findings. No application source, deployed settings, cron definitions, or real vault content was changed. Experiments used disposable synthetic vaults.

Evidence combines source tracing, three-run synthetic measurements on apollo, an execution trace, official Apple documentation, and read-only observations from the Mac. Both installed CLIs reported `bob 0.7.0`; that version string does not establish that either executable exactly matches the inspected source commit. The Mac app's installed build was not verified against its checkout.

## What Cmd+S actually does

The integration is in **Bob Mac Capture**, not the current Hammerspoon dotfiles.

1. `HighlightsSaveKeyMonitor` installs `NSEvent.addGlobalMonitorForEvents` while Highlights is frontmost. It notices a non-repeating Cmd+S without Shift/Option/Control. It does not consume, modify, or repost the event. Apple documents this API as asynchronous observation that cannot prevent delivery to the target application. [Mac save observer][mac-monitor]; [Apple global event monitor][apple-events].
2. The callback reads the current document through `tabsSession.refresh()`. The Accessibility reader runs on its own serial queue, with a nominal one-second snapshot budget and 0.4-second messaging timeout. The result is used only to decide whether the document is under `lib/` or `xlib/`; its path is not passed to the scan. Unknown scope is deliberately allowed to trigger a full scan. [App wiring][mac-wiring]; [AX reader][mac-ax].
3. `HighlightsSaveScanTrigger` waits for one second of quiet after a relevant library change, or a 2.5-second no-change fallback, with a ten-second deadline from the first save. These are scheduling delays, not synchronous blocks of Highlights. They are also not proof that every PDF/TextBundle write has finished. [Save trigger][mac-trigger].
4. `RefsPanelModel.requestScan(origin: .highlightsSave)` asks `RefsLibrary` for a scan. If a scan or rename is busy, saves coalesce into at most one follow-up full scan. The current pending state is a Boolean, not a collection of document identities. [Panel routing][mac-panel]; [Library scan lifecycle][mac-library].
5. `BobRefsFetcher.scan()` runs `bob ref scan -a -w -f json` asynchronously on the `refs-scan` lane. Older CLIs rejecting `-a` have a compatibility retry. The scan subprocess has a 300-second timeout. [Fetcher][mac-fetcher]; [Process client][mac-process].
6. After the CLI exits, the app waits for a post-scan library refresh before presenting the finished outcome. This includes a reference-list refresh and associated file/metadata work. Thus visible completion can lag CLI completion. [Library scan lifecycle][mac-library].

The pipeline is therefore:

```text
Cmd+S -> Highlights performs its normal save
      -> passive Bob observer
      -> scope read + settling delay
      -> full attended library scan
      -> optional coordinated PDF writes
      -> library refresh -> finished notification/status
```

The actual key observer is not an event tap that holds Cmd+S until a shell command exits. That hypothesis is contradicted by the current implementation.

## Remote synchronization: historical explanation, weak current diagnosis

The October 18 dotfiles commit **`9ee5fd2aa664f6986d0921b5bc15e3c3ae200253`**, titled `feat(chezmoi)!: retire cross-host highlights intake bridge`, deleted `bob_xlib_pull`, replaced the configured `pre_scan_hook` with a comment about per-host intake, and installed Linux intake timers. The preceding hook was `PATH="$HOME/bin:$PATH" bob_xlib_pull`. [Retirement commit][retirement].

This implements **`decisions:references-are-ingested-at-birth`**: the creating host files a reference; unsafe intake stays in that host's `xlib/`; the Mac remains responsible for annotation synchronization. Reintroducing remote collection into an interactive save would work against that separation.

Current behavior is more specific than “everything is local”:

| Operation | Network relevance |
| --- | --- |
| `bob ref sync <pdf>` | The inspected call path does not invoke the pre-scan hook or vault pull/push. It performs local planning and writes. |
| Full `bob ref scan` | Can invoke an arbitrary configured pre-scan hook. Current managed config has none. `-n/--no-hooks` already suppresses hooks, including environment overrides. |
| `bob ref scan --intake-only` / create-time ingest | Has its own vault pull/commit/push lifecycle; keep it separate from annotation save latency. |
| Refs panel show/refresh pull | The app has a distinct `refs-pull` lane invoking `bob vault-sync -q`; the save scan call itself does not prepend that pull. |
| Concurrent vault maintenance | May still delay a scan through the shared maintenance lock, even when the scan itself makes no network request. |

Sources: [CLI dispatch][cli-dispatch], [single-PDF synchronization][cli-sync], [hook execution][cli-hooks], [full-scan lifecycle][cli-apply], [reference documentation][cli-doc], [Mac fetcher][mac-fetcher].

A custom or stale Mac configuration can still set `highlights.pre_scan_hook` or `BOB_HIGHLIGHTS_PRE_SCAN_HOOK`. Diagnose that from the actual receipt/environment. If it is present, use the existing `-n`, or remove the obsolete hook through chezmoi. **`-n` is a hook switch, not a universal offline guarantee**: it does not eliminate waiting behind another process that is doing remote maintenance.

### Read-only Mac observations

- `bob --version`: `bob 0.7.0`.
- `cronctl status mac`: `in_sync`; reported dotfiles source was the inspected `0943f0aa…`; no unmanaged crontab lines. Its last `bob-tick` run was `2026-12-07T01:20:00Z`–`01:20:02Z`, exit 0.
- Current configured cron calls `bob tick` every five minutes. CLI source describes the `refs` step as `bob ref scan -w`, normally every fifteen minutes when relevant files change, with a six-hour repair fallback. Actual tick overrides were not audited, and a successful tick does not prove its refs step ran.
- The Mac's stored `bob-cli/ref/last-scan.json` reported `generated_at: 2026-12-06T20:18:04` (no timezone in that field), `ok: true`, `pdfs: 863`, `updated: 1`, `unchanged: 862`, `markers: 1`, and no failures or holds. `hook` was `{"status":"none","command":null}`. The marker update was `coordinated`, with `editor_saved_first: false`, and changed status from `next` to `wip`.

This receipt is a snapshot of the last recorded writing scan, **not proof that this specific scan followed Cmd+S**. Lock-free no-work scans do not replace that receipt. It has no total duration and cannot establish the cause of a freeze. It does establish a large actual library, no hook for that run, and a real coordinated PDF-write path. [Receipt implementation][cli-receipt]; [tick defaults][cli-tick].

## Why scans can take seconds locally

### Full scan work is proportional to much more than the saved PDF

`prepare_from_inputs_once()` in `scan_plan.rs` discovers the library and intake, captures pre-planning content evidence, builds a reference-task index, plans every selected PDF, captures evidence again, and builds a fresh index. `prepare_full_scan_with_retry_date()` then calls `classify_prepared_scan()`, which builds another index and refreshes PDF hashes. A writing mutation window validates again after acquiring its locks. Changes can trigger bounded subset refreshes or a full rebuild. [Scan preparation and evidence][cli-plan].

These reads protect against real races; they are not interchangeable with unnecessary work. But a full scan initiated by one saved document pays them across the library, vault Markdown, and source-store evidence. In particular:

- `read_pdf_marker()` reads the entire PDF, computes SHA-256, and uses `lopdf::Document::load_mem()` even though it needs a page-one annotation.
- Pre/post evidence and later validation hash PDF contents again. Unchanged PDFs still incur preparation costs; the no-work return happens after planning.
- `plan_pdfs()` can use a worker per available logical CPU, capped by `BOB_MAX_THREADS` and the number of PDFs. The Mac caller supplies no `-j` limit. More workers can improve throughput while competing with an active reader for CPU and memory bandwidth.
- Shared task discovery is not limited to the reference note: the reading task can live in another note or an archive. `RefTaskIndex::build()` performs a vault-wide inventory/census. A task-facts cache already exists, so saying that every task is necessarily parsed from scratch would be inaccurate. [PDF marker reader/writer][cli-marker]; [planning workers][cli-sync]; [index][cli-index]; [task-facts cache][cli-facts].

### The single-PDF command is narrower, but not constant-time

`plan_single_pdf_sync()` first constructs the shared `ScanContext`. It therefore still pays vault-index costs before processing one PDF. A large or complex target PDF, sidecar/image processing, dirty-file checks, or an actual coordinated marker rewrite can add time. A literal slow `bob ref sync <pdf>` should be profiled separately from Cmd+S's full scan. [Single-PDF synchronization][cli-sync]; [ScanContext][cli-model].

The current targeted command also does **not** use the full scan's two-lock/revalidation/receipt lifecycle. Its human output lacks the full scan's JSON interface. Consequently, changing the Mac argv directly from `scan` to today's `sync` would lose existing protocol and concurrency behavior.

### Lock waits and post-scan refresh can dominate the tail

A mutating full scan waits for `bob_sync.lock`, then `scan.lock`. Each acquisition can wait up to 120 seconds, with one diagnostic on stderr; a no-work full scan returns without these locks. Separately, the Mac waits for its library refresh before publishing completion. Those are distinct from PDF processing and remote-hook time. [Lock code][cli-json]; [Mac lifecycle][mac-library].

## Measurements

All timings below are wall-clock seconds, three runs per case, on this Linux x86_64 apollo session. The machine reported 16 online CPUs; these were not isolated performance-lab runs. Installed executable: `bob 0.7.0`, SHA-256 `290a35b605d9938347a185a991ff1c610ea93b56a81c560952d6e1fe3da59ff7`.

The generator created valid PDF 1.4 files with one page, one `/Text` marker (`status: wip`, `parent: topic`, unique title/id), and a 256 KiB uncompressed blank content stream. Each was 262,808 bytes. The synthetic vault had a valid `topic` area note, `lib/chat`, `ref/chat`, empty `xlib`, empty Bob config, and scratch state/cache directories. No real vault was used. `BOB_*` variables were cleared before setting scratch paths.

### Growth with unrelated PDFs

Commands: `bob ref sync <item0000.pdf> -d` and `bob ref scan -d -n -j 1 -f json`. These first cases planned creation of not-yet-filed reference notes; no synchronization writes were applied.

| PDFs | Single-PDF median | Full-scan median | Full-scan run range |
| ---: | ---: | ---: | ---: |
| 1 | 0.090 | 0.044 | 0.041–0.055 |
| 50 | 0.021 | 1.094 | 0.873–1.574 |
| 200 | 0.020 | 3.842 | 3.832–4.310 |

The noisy one-file row is not a claim that full scans are intrinsically cheaper. The material result is that unrelated PDFs make the full scan substantially slower while the same targeted PDF stays inexpensive.

### Already-filed library and Markdown growth

A separate fresh 200-PDF fixture was initialized with `bob ref scan -n -w -j 1 -f json`; it successfully created 200 notes, with zero marker writes, tasks, failures, or holds. Timings then measured dry-run work on this established library:

| Case | Median | Three samples |
| --- | ---: | --- |
| Single-PDF sync, existing notes | 0.045 | 0.055, 0.032, 0.045 |
| Full scan, `-j 1` | 4.524 | 4.174, 4.524, 5.529 |
| Full scan, default worker count | 3.261 | 4.389, 3.261, 3.252 |
| Same single-PDF sync after adding 5,000 unrelated ~1 KiB Markdown notes | 0.496 | 0.496, 0.472, 0.569 |

This shows both kinds of local cost: broad PDF scanning and shared Markdown indexing. It does not justify extrapolating an exact time for the Mac's 863 real documents. Real PDF complexity, sidecars, images, disk behavior, CPU load, and file coordination differ.

### Execution trace

In the established scratch fixture, a real `bob ref sync <item0000.pdf>` was run under:

```text
strace -f -e trace=network,execve
```

`BOB_HIGHLIGHTS_PRE_SCAN_HOOK` was deliberately set to `exit 73`. The sync succeeded, made zero recorded `AF_INET`/`AF_INET6` calls, and had only the Bob executable in its exec trace. This corroborates that targeted sync does not run that hook. The fixture was not a Git worktree; this trace does not claim a Git-backed real vault has no local Git subprocesses or that arbitrary custom hooks cannot use the network.

## What can freeze Highlights

### Coordinated save/reload is real and intentional

The managed config enables `highlights.coordinate_pdf_writes: true`. Both attended scans and explicit single-PDF sync are exempt from the “user is reading” hold. When a marker update is required, Bob uses `.forMerging` file coordination around the per-PDF operation, rechecks freshly saved marker bytes, and updates the PDF safely. Apple specifies that `.forMerging` gives file presenters an opportunity to save before the writer changes the file. [Configured setting][dot-config]; [marker coordination][cli-coordinate]; [Apple merging documentation][apple-merging].

A background process can therefore cause visible work in Highlights even though its launching UI is asynchronous: a save request, changed-file notification, and reload of the PDF. The marker writer itself parses and serializes the PDF, fsyncs a temporary file, renames it into place, and syncs its directory. It is not a tiny in-place edit of one text string. [Marker writer][cli-marker].

The current full attended scan may perform this work for **other open documents** as well as the one just saved. Restricting the operation to saved documents reduces both background work and the number of open tabs it can disturb.

Two cautions matter:

- Coordination happens only when `marker_write_needed` is true. A long marker-free scan cannot be blamed on coordination merely because the config is enabled.
- The nominal 10-second per-PDF / 30-second scan budgets bound acquisition waits. `file_coordination/attempt.rs` stops its watchdog once the accessor is granted; it does not abort an in-progress PDF write at ten seconds. End-to-end save/reload latency is not capped by that number. Current scan JSON reports mode and `editor_saved_first`, but not elapsed coordination, write, or reload time. [Coordination policy][cli-policy]; [acquisition gate][cli-attempt]; [JSON marker facts][cli-json].

The accepted **`decisions:open-pdf-writes-are-coordinated`** requires preserving `.forMerging`, fresh-byte rechecks, and safe holds. Turning coordination off, replacing it with `.forReplacing`, or scripting close/reopen would sacrifice the existing annotation-safety guarantees. The mechanism is a candidate to measure, not an excuse to remove those protections.

### Other plausible contributors

Highlights itself must save the PDF and exported annotation sidecar. The passive observer cannot make that native save instantaneous. The app also queries Accessibility for the scope, and its full snapshot query can exercise Highlights' accessibility machinery. The query runs off the main app queue and is bounded, which makes “synchronous shell command on the UI thread” an unsupported explanation, but it does not prove the query has zero cost inside Highlights. CPU/I/O contention from the full scan is another plausible source of sluggishness.

A useful reproduction distinguishes an immediate stall at Cmd+S from a second stall roughly one to several seconds later, when the debounced scan begins.

## Proposed product contract

The most practical implementation surface is an **additive scoped mode of `ref scan`**, because the app already consumes its JSON result and the command owns the stronger writer protocol. For example, add repeatable `-p/--pdf PDF`, then use:

```text
# Proposed syntax; --pdf/-p does not exist today.
bob ref scan -a -w -n -p /absolute/path/to/saved.pdf -f json
```

This spelling is a design recommendation, not an instruction to run an existing option. Keep the existing no-selector `scan` behavior and `ref sync` CLI intact. A carefully upgraded `ref sync` with JSON and the same writer protocol would also be viable, but requires more parity work than swapping argv suggests.

Essential behavior:

1. **Carry document identity.** Preserve the resolved PDF path through the save trigger and request queue. Coalesce saves by canonical identity; a save to B while A is syncing must not be lost, and a save to A during A's sync must cause one trailing refresh of A.
2. **Scope before expensive work.** Select PDFs before planning, PDF hashing, sidecar reads, and coordination. Filtering the final report after planning the whole library accomplishes little. Retain the shared Markdown lookups needed to resolve reading tasks correctly; separately optimize their measured cost.
3. **Separate maintenance.** Scoped annotation sync must not run a global hook, drain unrelated `xlib/`, or pull/push the vault. Use the existing `-n` for hook suppression. Leave explicit full scans and background repair available. The Mac's `bob tick` path already provides maintenance.
4. **Retain transactional safety.** Use the established maintenance-lock → scan-lock ordering and coherent read/write validation. Keep dirty-target protections, stale-save handling, sidecar/asset dependencies, coordinated marker writes, and hold outcomes. A short, explicit interactive lock budget should produce a queued/deferred outcome and retry; do not kill a writer midway through publication.
5. **Do not silently expand unknown scope.** If Accessibility cannot resolve the target, retry briefly or use a positively identified saved-document change. Otherwise leave repair to maintenance and show a quiet deferred status. A delayed scope read should not pick an unrelated tab that became frontmost after the original save. `xlib/` needs an explicit pending-intake outcome or narrowly scoped intake support; do not fall back to scanning everything.
6. **Keep receipts honest.** Add an explicit scope field so the app and receipt observer distinguish a partial library update from a complete sweep. Audit summaries, cached hold state, notifications, and “nothing new” wording. An older app/CLI mismatch must fail clearly or defer to maintenance; compatibility handling must not quietly restore a full scan on every save.
7. **Avoid mandatory full UI refresh while hidden.** Apply the scoped result or mark the hidden library snapshot dirty for its next show, where compatible with existing notification behavior. Measure this separately from CLI work.

Retaining `-a` for an explicitly saved target preserves current immediate status-reconciliation behavior. It also means a necessary marker update can still cause a local reload. If real-Mac sampling shows unacceptable stalls even for one document, the next decision should be to **defer that whole PDF's marker-changing transaction while the user is interacting**, with an explicit queued status or user-invoked apply. Do not implement a partial “skip PDF writes but claim everything synced” mode: today's planner can reject missing `-w`, and the accepted safety design holds the whole affected PDF when it cannot update safely.

An incremental full-scan cache is worthwhile later, especially for maintenance and literal `ref sync` index time. It has a larger correctness burden: cache dependencies include sidecars and their absence, assets, task residence/archive state, parent/routing notes, configuration, and source-store content. A PDF mtime alone is insufficient. Scope reduction provides immediate value without making cache validity the prerequisite for fixing Cmd+S.

## Alternatives and tradeoffs

| Option | Benefit | Limitation / verdict |
| --- | --- | --- |
| Add a new remote-sync flag | Useful only if a real remote operation must be made optional | Current hook already has `-n`; historic pull bridge is gone. Not the primary fix. |
| Add `-n` to the current save-triggered full scan | Small compatibility-preserving isolation from custom hooks | Good defensive interim change; no improvement to the hook-free scan measured here. |
| Run the scan asynchronously | Protects the caller from waiting synchronously | Already implemented. Cannot prevent coordinated reload or resource contention. |
| Remove `-a` from save scans | Reduces writes while reading | Still scans everything; can hold the whole PDF and delay annotation import. Potential mitigation, not a complete performance fix. |
| Remove `-w` | Avoids PDF writes | Can fail when marker reconciliation is required; changes behavior without fixing full scan cost. |
| Limit workers | Can reduce CPU contention | May increase completion time; benchmark responsiveness on the Mac. Secondary tuning. |
| Scoped save sync with existing safety guarantees | Work follows the saved documents; fewer reloads; fits user intent | Recommended. Requires a real protocol/queue change, not a one-line shell replacement. |
| Persistent incremental scan engine | Helps repeated full scans and indexing | Larger invalidation/concurrency project; follow measured bottlenecks after narrowing save scope. |

For immediate relief without shipping code, Bob Mac Capture already has **“Scan after ⌘S in Highlights”** in its References settings. Temporarily switching it off isolates the automatic scan from Highlights' native save; explicit scans and maintenance remain available. This was not changed during research. [Settings UI][mac-settings].

## Validation that would settle the remaining uncertainty

Use the existing guided `scripts/dev/highlights_coordination_acceptance` machinery with scratch copies of one small and one large PDF. Instrument monotonic timestamps for key observation, scope lookup, debounce completion, process launch, hook completion, index/planning, lock wait, coordinator acquisition, writer completion, CLI exit, and post-scan refresh. Correlate that with a sample of Highlights during an actual stall; do not infer a UI freeze solely from a slow CLI.

Compare:

- Native save with the automatic-scan setting off, then on.
- Marker-free annotation save versus a save requiring marker reconciliation.
- One saved document with all other PDFs unchanged, at small and large library sizes.
- One active tab versus multiple open tabs, including unrelated marker changes.
- Repeated saves, saves to A then B, a long PDF save exceeding the fallback delay, and sidecar changes arriving late.
- Maintenance lock contention, sleep/wake, unknown document path, and CLI compatibility failure.

Correctness acceptance should include unchanged annotations, task/note convergence, no stale marker restoration mistakes, no writes to unrelated PDFs, and explicit holds rather than false success. Extend existing save-trigger/queue tests and CLI scan interleaving tests. Confirm at the file-access level that scoped saves do not read/hash unrelated PDF bytes. A successful performance result is little or no sensitivity to unrelated library PDF size; total time may still reflect the selected PDF and necessary shared Markdown state.

Record p50/p95 for import completion and separately for visible input stalls. Suggested initial product goals, not existing guarantees: small-document import within roughly one second after its sidecar has settled, and no additional visible pause for a marker-free save. Real PDF size and native-save baselines should determine larger-document budgets.

Any future implementation touching macOS targets must follow bob-mac-capture's compilation/CI requirements; portable checks cannot validate AppKit behavior. This research did not modify Swift or claim macOS tests had passed.

## Governing constraints

- **`decisions:references-are-ingested-at-birth`**: producer-host intake and Mac annotation ownership remain separated.
- **`decisions:open-pdf-writes-are-coordinated`**: preserve bounded `.forMerging` acquisition, fresh-byte checks, and whole-PDF holds. Do not bypass coordination for apparent speed.
- **`cli_rules.md`**: additive public options need short aliases, sorted/helpful documentation, and existing command spellings remain available.
- Source changes and documentation belong in their source repositories. The current save integration change belongs primarily in bob-mac-capture plus bob-cli, not a Hammerspoon keymap edit.

## Source references

Links below pin the source revisions examined locally; they were not used to web-fetch repository files.

[cli-dispatch]: https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/src/native/highlights_ref/mod.rs
[cli-sync]: https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/src/native/highlights_ref/sync.rs
[cli-hooks]: https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/src/native/highlights_ref/hooks.rs
[cli-apply]: https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/src/native/highlights_ref/scan_apply.rs
[cli-plan]: https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/src/native/highlights_ref/scan_plan.rs
[cli-marker]: https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/src/native/highlights_ref/marker.rs
[cli-coordinate]: https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/src/native/highlights_ref/marker_write.rs
[cli-policy]: https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/src/native/highlights_ref/pdf_write_policy.rs
[cli-attempt]: https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/src/native/file_coordination/attempt.rs
[cli-index]: https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/src/native/ref_tasks/walk.rs
[cli-facts]: https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/src/native/ref_tasks/facts.rs
[cli-model]: https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/src/native/highlights_ref/model.rs
[cli-json]: https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/src/native/highlights_ref/scan_json.rs
[cli-receipt]: https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/src/native/highlights_ref/scan_receipt.rs
[cli-doc]: https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/docs/highlights-ref-sync.md
[cli-tick]: https://github.com/bobs-org/bob-cli/blob/d2c2d05368fbabab75e1b1106472d1d0d4f40b38/src/native/tick/mod.rs
[mac-monitor]: https://github.com/bobs-org/bob-mac-capture/blob/c688111e8a2a432d34d73a059b04b3a4cf36dd52/Sources/BobMacCapture/HighlightsSaveKeyMonitor.swift
[mac-wiring]: https://github.com/bobs-org/bob-mac-capture/blob/c688111e8a2a432d34d73a059b04b3a4cf36dd52/Sources/BobMacCapture/AppDelegate.swift
[mac-ax]: https://github.com/bobs-org/bob-mac-capture/blob/c688111e8a2a432d34d73a059b04b3a4cf36dd52/Sources/BobMacCapture/Refs/AXHighlightsTabsReader.swift
[mac-trigger]: https://github.com/bobs-org/bob-mac-capture/blob/c688111e8a2a432d34d73a059b04b3a4cf36dd52/Sources/RefsCore/HighlightsSaveScan.swift
[mac-panel]: https://github.com/bobs-org/bob-mac-capture/blob/c688111e8a2a432d34d73a059b04b3a4cf36dd52/Sources/BobMacCapture/Refs/RefsPanelModel.swift
[mac-library]: https://github.com/bobs-org/bob-mac-capture/blob/c688111e8a2a432d34d73a059b04b3a4cf36dd52/Sources/BobMacCapture/Refs/RefsLibrary.swift
[mac-fetcher]: https://github.com/bobs-org/bob-mac-capture/blob/c688111e8a2a432d34d73a059b04b3a4cf36dd52/Sources/RefsCore/RefsFetching.swift
[mac-process]: https://github.com/bobs-org/bob-mac-capture/blob/c688111e8a2a432d34d73a059b04b3a4cf36dd52/Sources/CaptureCore/BobProcessClient.swift
[mac-settings]: https://github.com/bobs-org/bob-mac-capture/blob/c688111e8a2a432d34d73a059b04b3a4cf36dd52/Sources/BobMacCapture/SettingsView.swift
[dot-config]: https://github.com/bbugyi200/dotfiles/blob/0943f0aa593ad6729209371112e55c19744ddeb5/home/dot_config/bob/config.yml
[retirement]: https://github.com/bbugyi200/dotfiles/commit/9ee5fd2aa664f6986d0921b5bc15e3c3ae200253
[apple-events]: https://developer.apple.com/documentation/appkit/nsevent/addglobalmonitorforevents(matching:handler:)
[apple-merging]: https://developer.apple.com/documentation/foundation/nsfilecoordinator/writingoptions/formerging
