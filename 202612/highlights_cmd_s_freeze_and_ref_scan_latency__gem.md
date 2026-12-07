# Highlights `<cmd+s>` Freezes and `bob ref scan` Latency: Root Causes and Recommended Fix

**Date:** 2026-12-07
**Researcher:** `gem`
**Scope:** `bob-cli`, `bob-mac-capture`, `chezmoi`, and read-only profiling of `~/bob`
**Governing Decisions:** `decisions:references-are-ingested-at-birth`, `decisions:open-pdf-writes-are-coordinated`

---

## 1. Executive Summary

### Bottom Line: The Apollo/Athena Remote-Sync Hypothesis Is Not the Cause

Neither the Highlights `<cmd+s>` freeze nor the slow sync is caused by SSH/rsync communication with `apollo` or `athena`:

1. **Cross-host `xlib/` syncing was already retired on 2026-10-18** (`chezmoi` commit `9ee5fd2aa6`, implementing `decisions:references-are-ingested-at-birth`). `home/dot_config/bob/config.yml` defines no `pre_scan_hook`, `home/.chezmoiremove` deletes `bin/bob_xlib_pull`, each host drains its own `xlib/` locally via `bob ref scan --intake-only`, and live `bob ref scan --dry-run -f json` reports `"hook": {"status": "none", "command": null}`.
2. **`bob ref scan` already accepts `-n`/`--no-hooks`** (`bob-cli:src/native/highlights_ref/cli.rs`), and live Dec 6 commits from the MacBook show newer chezmoi config is applied (`coordinate_pdf_writes: true` from `chezmoi` `62c47d0e`).
3. **Adding a CLI flag to skip remote machine sync would solve 0% of either symptom.** (A one-time `bob ref doctor` check on the Mac is still cheap insurance against a stray local `BOB_HIGHLIGHTS_PRE_SCAN_HOOK` env var, and passing `-n` from save-triggered scans is trivial defense-in-depth—not a fix.)

### What Is Actually Happening

Two distinct surprises explain both symptoms:

1. **Highlights `<cmd+s>` does not run `bob ref sync <pdf>`—it runs a full-library `bob ref scan -a -w -f json` across all 863 PDFs (880 MB).**
   `HighlightsSaveKeyMonitor` resolves the active document's path via Accessibility, confirms it is under `lib/` or `xlib/`, **discards the path**, and schedules a full-library attended scan (`bob-mac-capture:Sources/BobMacCapture/HighlightsSaveKeyMonitor.swift`, `RefsLibrary.swift:445`, `RefsFetching.swift:140`).
2. **Full-library `bob ref scan` regressed from ~8 s (350 PDFs in Oct 2026) to 85–215+ s (863 PDFs in Dec 2026)** due to four compounding bugs in `bob-cli`:
   - **P1:** 8× (dry-run) to **10× (write)** redundant full-library SHA-256 passes (~9.65 GB hashed per writing scan, 9 of 10 passes single-threaded, 2 of them while holding `bob_sync.lock`), introduced in the Nov 17–22 coherence refactor (`scan_plan.rs`, `scan_apply.rs`).
   - **P2:** `O(N_archived)` uncached calls to `parent_notes::resolve_parent` → `capture_targets::scan_capture_targets` inside `plan_pdf_sync_v2` (`sync.rs:829-837`)—**464 calls × 0.354 s ≈ 164 CPU-seconds** plus ~73 MB of concurrent `snapshot-facts.json` writes even during `--dry-run`—to compute `archive_source_open`, a boolean **only read when reopening an archived ref**.
   - **P3:** Uncached full-PDF `lopdf::Document::load_mem` across all 863 PDFs (102.5 CPU-s; a single 19.6 MB PDF, `lib/blogs/netclode.pdf`, takes **7.5–11.9 s** alone, creating a ~12 s wall-time floor).
   - **P4:** Coherence retry amplification under live 15 s `bob vault-sync` ticks (one mid-scan commit inflated `--dry-run` from 85 s to **215.5 s / 669 CPU-s / 677 MB RSS**) plus uncached `RefTaskIndex::build` walking all 7,172 Markdown files multiple times per scan.
3. **Highlights freezes for a few seconds on `<cmd+s>` because of three macOS-side / coordination mechanisms:**
   - **F1 (Immediate freeze on `⌘S`):** At the exact millisecond of `⌘S` keyDown—while Highlights' main thread is executing `NSDocument.saveDocument:`—`HighlightsSaveKeyMonitor` invokes `tabsSession.refresh()` (`AXHighlightsTabsReader.read()`), which walks **every** Highlights window, recursively traverses `AXChildren` to depth 3, and sends synchronous AX IPCs (`AXTitle`, `AXValue`, `AXDocument`) for **every open tab** directly to Highlights' busy main RunLoop.
   - **F2 (Intermittent multi-second freeze & mid-reading reload):** `BobRefsFetcher.scan()` passes **`-a` (`--attended`)** even on passive `⌘S` saves. That **disables the `editor_active` reading hold** (the exact safeguard designed by `decisions:open-pdf-writes-are-coordinated` to avoid interrupting active reading). Whenever *any* open Highlights tab needs a marker write-back (e.g., `status: next → wip` changed in Obsidian), `bob` calls `NSFileCoordinator` `.forMerging` (up to 10 s/PDF), forces Highlights to save & relinquish the document while `bob` runs up to **two** full `lopdf::Document::load_mem` parses + vault note writes + `SettleContext` + full PDF rewrite + re-hash + ref-note write inside the coordinator closure, and then forces Highlights to reload the PDF on its main thread.
   - **F3 (Background contention):** Unthrottled `bob ref scan -a -w` saturates all CPU cores (~677 MB RSS) during reading, and repeated `⌘S` presses queue back-to-back full scans (`queueIfBusy: true`).

### Recommended Fix (Summary)

Fixing only `bob-mac-capture` leaves `bob ref scan` and `bob tick` broken at 85–215 s; fixing only `bob-cli` speed still lets `<cmd+s>` flood Highlights' main thread with AX IPCs and force `.forMerging` reloads on open tabs (in fact, making the scan fast causes F2 freezes to hit *immediately* 1 s after `⌘S` instead of 60 s later). **The right fix combines three clean, complementary changes:**

| Priority | Repo | Change | Impact |
| :--- | :--- | :--- | :--- |
| **1. Fix `<cmd+s>` trigger & eliminate AX + `-a` freezes** | `bob-mac-capture` + `bob-cli` | (a) Stop calling `tabsSession.refresh()` on `⌘S` keyDown; infer saved PDF path(s) from FSEvents `VaultChangeBatch` (`lib/`/`xlib/`) with a 2-call `AXFocusedWindow`→`AXDocument` fallback *after* save settles.<br>(b) Add targeted PDF selection to `bob ref scan` (e.g. `-p`/`--pdf <PATH>` repeatable) so `⌘S` syncs **only the saved PDF(s)** instead of all 863.<br>(c) Stop passing `-a` on passive Highlights `⌘S`; split reading-hold handling so **highlight/note import still succeeds immediately** while PDF marker write-back is deferred (`editor_active`) until Highlights deactivates/idles (flushed on `NSWorkspace.didDeactivateApplicationNotification` or `bob tick`). | `⌘S` sync drops from **60–215 s → ~0.3–0.6 s**; eliminates F1 AX burst, F2 mid-reading reloads, and F3 full-library contention. |
| **2. Fix `bob ref scan` catastrophic performance bugs (P1–P4)** | `bob-cli` | (a) Fix P2 (`sync.rs:829`): compute `parent_candidates` once in `ScanContext` (using existing `resolve_parent_in`) and evaluate `archive_source_open` **lazily** only on reopen.<br>(b) Fix P1 (`scan_plan.rs`, `scan_apply.rs`): replace 8–10× single-threaded full-library SHA-256 with stat-fingerprint change detection (like `vault_cache.rs` and `tick/gates.rs`), fix `complete_comparison_evidence` and `assign_tree_owner`, remove redundant post-convergence `classify_prepared_scan`, and narrow lock-window revalidation to planned/mutating inputs.<br>(c) Fix P3 (`vault_cache`): cache `(dev, ino, size, mtime_ns) → (sha256, PdfMarker)` so unchanged PDFs skip `lopdf::Document::load_mem` (eliminating the 11.9 s `netclode.pdf` floor) and reuse `RefTaskIndex::build_read_only` / cached facts where safe. | Full-library `bob ref scan` (manual Scan, CLI, `bob tick`) drops from **85–215 s → ~1–3 s** warm (~12–15 s cold); lock hold drops from ~10 s to milliseconds. |
| **3. Shrink the `NSFileCoordinator` critical section** | `bob-cli` | In `marker_write.rs` / `sync.rs`, reuse the `lopdf::Document` parsed during `recheck_marker` (eliminating the 2nd full parse), hash the serialized PDF bytes in memory instead of re-reading from disk, and release `NSFileCoordinator` immediately after the PDF atomic rename (before image asset copies and ref-note writes). | Cuts unavoidable coordinated-write pause (when manual `-a` or post-deactivate flush runs) by **50%+** while preserving `decisions:open-pdf-writes-are-coordinated` and crash-recovery ordering. |

---

## 2. Empirical Evidence & Live Vault Forensics

All measurements below were collected read-only on `apollo` (16 logical CPUs, warm OS page cache, `bob` v0.7.0) against `~/bob` on 2026-12-06/07.

### 2.1 Live Vault Scale

| Metric | Count / Size | Relevance |
| :--- | ---: | :--- |
| PDFs in `~/bob/lib` | **863** (879.7 MB) | Every full scan hashes & parses all 863 PDFs |
| Total `~/bob/lib` size (PDF + 29 audio + 213 sidecars) | **944 MB** | Re-hashed multiple times in `capture_shared_inventory` |
| Reference notes in `~/bob/ref` | **1,468** (13 MB) | 109 with highlights, 33 with removed, 3 `earlier:` |
| Archived v2 PDF-backed refs | **464** | Each one currently triggers a full `scan_capture_targets` |
| PDF-backed ref lifecycle states (864 total) | `finished: 774`, `dropped: 55`, `queued: 34`, `started: 1` | **95.9% (829/864) are terminal** and rarely change |
| Markdown files across vault | **7,172** | Re-walked by `RefTaskIndex::build` (`use_cache: false`) and hashed in `scan_plan.rs` |
| `.bob/ref-sources` files | **1,172** (26 MB) | Re-hashed on every shared inventory pass |

### 2.2 Benchmarks (Read-Only)

| Operation | Wall Time | CPU / I/O Notes |
| :--- | ---: | :--- |
| `bob ref scan --dry-run -f json` (clean single pass, `"hook": {"status": "none"}`) | **85.03 s** | `summary: {pdfs: 863, updated: 1, unchanged: 862}` |
| `bob ref scan --dry-run -f json` (`/usr/bin/time -v`, 1 live `vault-sync` commit mid-run) | **215.53 s** (3m 35.5s) | **669.3 s CPU** (`620.1s` user + `49.2s` sys), **677.5 MB RSS**, `0` fs inputs, **143,160 fs output blocks (~73 MB written during `--dry-run`!)** |
| All 863 PDFs `bob ref marker` (16-way parallel) | **11.93 s** | **102.47 s** summed CPU; median single PDF **0.087 s**; outlier `lib/blogs/netclode.pdf` (19.61 MB) = **7.5–11.9 s** alone |
| `bob ref sync <1 pdf> --dry-run` (normal PDF, no sidecar / with sidecar) | **0.60 s / 0.97–1.07 s** | Outlier `netclode.pdf`: **6.90 s** |
| `bob capture-targets -f json` (single call) | **0.354 s** | Called **464 times** during `plan_pdfs` (≈ **164 CPU-s**) |
| `bob ref list -R all -A -f json` (post-scan refresh) | **1.132 s** | Runs after every `BobMacCapture` scan |
| Single-pass OpenSSL SHA-256 over all 863 PDFs (879.7 MB) | **2.67 s** | Pure-Rust `sha2` 0.11 single-threaded is slower, and runs **8–10 passes** per scan |

### 2.3 Live Production Forensics from Bryan's MacBook (`git -C ~/bob log`, 2026-12-06 EST)

Recent vault-sync commits from `kellys-macbook-pro-local` confirm the exact production behavior:

- **67-second save-to-sync lag + marker rewrite on active PDF:**
  - `20:17:29 EST`: Highlights saves `lib/chat/sase_blog_zettel_anchor_fold_triage.md` + `.pdf`.
  - `20:18:36 EST` (commit `d9a1e0f81`, `highlights_synced_at: 01:18:04Z`): `bob ref scan -a -w` commits both a **PDF marker rewrite** (`status: next → wip`, stamping `highlights_marker_replaced_hash`) and the ref-note update—**35–67 seconds after save**.
- **Complete starvation during repeated saves while reading:**
  - `15:56:49`–`16:04:13 EST`: Bryan saved 6 times over 8 minutes while reading `sase_blog_zettel_claims_review.pdf`.
  - **Zero** ref-note updates landed during the entire 8-minute session because each in-flight ~60–85 s scan saw mid-scan edits (`inputs_changed` / coherence refreshes) and queued follow-ups; the update only landed at `16:05:18 EST` (**65 s after he stopped saving**).

---

## 3. Root Cause Analysis: Why `bob ref scan` Is So Slow

When `HighlightsSaveKeyMonitor` shipped on 2026-10-24 (`bob-mac-capture` commit `72cd721e`), `bob-mac-capture:docs/refs.md:157` documented *"About 350 PDFs take 8 seconds."* Between Oct 24 and Dec 6, the library grew 2.5× (to 863 PDFs) and a sequence of Nov 17–22 `bob-cli` commits (`1e8f77af`, `da13fee3`, `063a8768`, `33f6d08d`, `29d7fec7`, `15225a6a`) introduced severe algorithmic amplification.

### Bug P1: 8×–10× Redundant Single-Threaded Full-Library SHA-256 Hashing (~9.65 GB per Write Scan)

To validate plan coherence outside `bob_sync.lock`, `scan_plan.rs` snapshots every file in the library and vault by computing full SHA-256 digests (`sha256_file` using pure-Rust `sha2` 0.11, single-threaded). Tracing a single zero-retry scan shows how the same **880 MB of PDFs + ~170 MB of companions/vault notes** are hashed **8 times on `--dry-run` and 10 times on a writing scan**:

| Pass | Call Site | Scope Hashed | Threading / Locks |
| :---: | :--- | :--- | :--- |
| 1 | `capture_pre_scan_evidence` (`scan_plan.rs:1768`) | All 863 PDFs | Single-threaded, unlocked |
| 2 | `capture_pre_scan_evidence` → `capture_shared_inventory` → `snapshot_pdf_companion_states` (`scan_plan.rs:2049`) | All 863 PDFs **again** (via `track_owned(..., pdf)`) + 29 audio `.mp3` + 213 sidecars + assets + 7,172 vault `.md` + 1,172 `.bob/ref-sources` | Single-threaded, unlocked |
| 3 | `plan_pdfs` → `read_pdf_marker` | All 863 PDFs | Parallel, unlocked |
| 4 | Post-plan `capture_scan_evidence` (`scan_plan.rs:1129`) → `capture_shared_inventory` | All 863 PDFs + ~170 MB companions/notes/sources | Single-threaded, unlocked |
| 5 | `refresh_evidence_pdf_hashes` (`scan_plan.rs:1146`) | All 863 PDFs | Single-threaded, unlocked |
| 6 | `complete_comparison_evidence` (`scan_plan.rs:1209-1213`) | **Every key in `pre_evidence.file_states` unconditionally** (missing `!current.file_states.contains_key(path)` check!) = all 863 PDFs + ~170 MB | Single-threaded, unlocked |
| 7 | `prepare_full_scan_with_retry_date` (`scan_plan.rs:1578`) → `classify_prepared_scan` (runs **immediately** after `prepare_from_inputs` just converged!) → `capture_scan_evidence` | All 863 PDFs + ~170 MB | Single-threaded, unlocked |
| 8 | `classify_prepared_scan` → `refresh_evidence_pdf_hashes` | All 863 PDFs | Single-threaded, unlocked |
| 9–10 | `lock_validate_intake_and_execute` (`scan_apply.rs:332`) → `classify_prepared_scan` (on writing scans with any work) | All 863 PDFs × 2 + ~170 MB | **Single-threaded WHILE HOLDING `bob_sync.lock` + `scan.lock`!** |

Additional quadratic overhead in the same code:
- `assign_tree_owner` (`scan_plan.rs:2079-2090`) linearly scans **all ~10,000 keys** of `evidence.file_states` twice per PDF (`O(N_pdfs × N_files)`).
- Holding `bob_sync.lock` during passes 9–10 stalls `bob vault-sync` and capture commands for seconds on every writing scan.

### Bug P2: `O(N_archived)` Uncached Full-Vault `scan_capture_targets` Inside `plan_pdfs` (~164 CPU-s + 73 MB Dry-Run Writes)

In `bob-cli:src/native/highlights_ref/sync.rs:826-837`:

```rust
let consulted_parent = std::cell::Cell::new(false);
let preliminary = ref_tasks_mod::select_for_ref(&candidates, &v1_hits, None);
let archive_source_open = match &preliminary.task {
    Some(ref_tasks_mod::Selected::V2(located)) if located.archived => {
        located.residence.as_deref().is_some_and(|route| {
            consulted_parent.set(true);
            parent_notes_mod::resolve_parent(&config.bob_dir, route).is_ok()
        })
    }
    _ => false,
};
```

This creates a **quadruple bug**:

1. **Runs for every archived PDF (464 of 863):** `parent_notes::resolve_parent` (`parent_notes.rs:252`) calls `capture_targets::scan_capture_targets(bob_dir)` (`capture_targets.rs:388-410`), which reads the root directory, loads `VaultSnapshot::load(..., SnapshotCachePolicy::Writable)`, builds the full `AlbumRegistry` + record catalog, and parses root targets—taking **0.354 s per call** (≈ **164 CPU-seconds** across 464 PDFs), even though `parent_notes::resolve_parent_in(&candidates, route)` already exists specifically for scan-once reuse!
2. **Completely dead work for unchanged archived refs:** In `reading_plan.rs:687-691`, `inputs.archive_source_open` is **only ever read inside `if signal.reopen { ... }`**! For all 464 terminal unchanged archived refs, the result is thrown away.
3. **Mutates cache during `--dry-run` under 16-way contention:** Because `scan_capture_targets` hard-codes `SnapshotCachePolicy::Writable`, 464 parallel worker calls race to rewrite `snapshot-facts.json`—explaining the measured **143,160 filesystem output blocks (~73 MB written)** during a read-only `bob ref scan --dry-run`.
4. **False coherence invalidation of 464 PDFs on any root-note edit:** Setting `consulted_parent.set(true)` unconditionally causes `scan_plan.rs:766-768` to attach all root `.md` notes (`bob.md`, `sase.md`, etc.) as dependencies of all 464 archived PDFs—so any unrelated root-note edit mid-scan marks 464 archived PDFs dirty!

### Bug P3: Uncached Full-PDF `lopdf::Document::load_mem` on All 863 PDFs (11.9 s Wall Floor)

Every scan calls `lopdf::Document::load_mem` (`marker.rs:19`) on all 863 PDFs (880 MB) solely to extract one `/Text` annotation on page 1—with zero persistent cache keyed by `(dev, ino, size, mtime_ns)`. Even though 96% of refs are terminal and typically 862 of 863 PDFs have not changed since the last scan, parsing all 863 PDFs burns **102.5 CPU-seconds**, and a single 19.6 MB PDF (`lib/blogs/netclode.pdf`) takes **7.5–11.9 s** alone, imposing a ~12 s wall-time floor regardless of CPU core count.

### Bug P4: Coherence Thrashing & Repeated Uncached `RefTaskIndex::build`

- Because a single pass takes ~60–85 s while `bob vault-sync` runs every ~15 s (and Bryan may press `⌘S` again while reading), live vault edits routinely hit mid-scan, triggering `refresh_prepared_once` (+5 hash passes + uncached `RefTaskIndex::build` twice) or `full_rebuild_prepared` (2× everything, as in our 215.5 s measurement) or failing with `inputs_changed`.
- `ScanContext::build` (`model.rs:644`) calls `RefTaskIndex::build` (`ref_tasks/walk.rs:51`), which passes `use_cache: false` and re-reads all 7,172 vault Markdown files from disk on every build and every coherence refresh.

---

## 4. Root Cause Analysis: Why Highlights Freezes on `<cmd+s>`

Bryan specifically noted that `<cmd+s>` **"sometimes causes Highlights to freeze for a few seconds."** Tracing the exact macOS call path from keystroke to PDF reload reveals three mechanisms—with F1 and F2 directly explaining both immediate stalls and intermittent multi-second freezes.

### End-to-End `<cmd+s>` Path Today

```text
User presses ⌘S in Highlights
  ├─► Highlights main thread starts NSDocument.saveDocument: (writes PDF + exports .md sidecar)
  └─► BobMacCapture HighlightsSaveKeyMonitor.handle(_:) [passive global .keyDown monitor]
        │  (Hammerspoon highlights_tab_keys.lua ignores Cmd chords and passes ⌘S through)
        ├─► [IMMEDIATELY, t = 0ms] AppDelegate.swift:1149 → await tabsSession.refresh()
        │     └─► AXHighlightsTabsReader.read() walks ALL windows, AXChildren (depth 3),
        │         and ALL tabs (AXTitle + AXValue + AXDocument) synchronously on Highlights' main thread  ◄── FREEZE F1
        ├─► Checks isLibraryDocument(path) — then DISCARDS documentPath!
        ├─► Waits for VaultTargetWatcher FSEvents quiet period (1.0s quiet / 2.5s fallback / 10s cap)
        └─► RefsPanelModel.requestScan(origin: .highlightsSave)
              └─► RefsLibrary.requestScan(queueIfBusy: true)
                    └─► BobRefsFetcher.scan() → `bob ref scan -a -w -f json` (ALL 863 PDFs, ALL cores)  ◄── FREEZE F3
                          ├─► `-a` DISABLES `editor_active` reading hold!
                          ├─► For ANY open PDF whose marker differs (current tab OR another open tab):
                          │     └─► NSFileCoordinator `.forMerging` (up to 10s/PDF, 30s cap):
                          │           1. Highlights saves + RELINQUISHES document
                          │           2. bob runs up to 2× lopdf::load_mem + vault task/settle writes
                          │              + full PDF rewrite + re-hash + ref-note write INSIDE accessor
                          │           3. Highlights RELOADS & re-renders PDF on main thread             ◄── FREEZE F2
                          └─► Post-scan: bob ref list (1.1s) + bob plan + Spotlight sweep
                                + RefsScanReceiptObserver may trigger ANOTHER tabsSession.refresh()!
```

### Freeze Mechanism F1: Immediate Full-Tree AX IPC Flood During `saveDocument:`

- In `bob-mac-capture:Sources/BobMacCapture/HighlightsSaveKeyMonitor.swift:234` → `AppDelegate.swift:1146-1153`, pressing `⌘S` immediately calls `await tabsSession.refresh()`.
- `AXHighlightsTabsReader.read()` (`AXHighlightsTabsReader.swift:448-553`) does not read a single attribute; it queries `AXWindows`, recursively walks `AXChildren` up to depth 3 for `AXTabGroup`, and queries `AXTitle` + `AXValue` for **every open tab across every window** (`AXUIElementSetMessagingTimeout` = 0.4 s per IPC, 1.0 s total budget).
- macOS Accessibility IPCs are serviced **synchronously on the target app's main RunLoop**. Firing a multi-tab AX tree walk at the exact millisecond Highlights' main thread is executing `saveDocument:` (and writing a multi-MB PDF + sidecar via `NSFileCoordinator`) directly contends with Highlights' UI thread—and scales with the number of open Highlights tabs.

### Freeze Mechanism F2: Passive `⌘S` Passes `-a` (`--attended`), Forcing `.forMerging` Relinquish + Double `lopdf` Parse + Reload While Reading

This is why the freeze is **intermittent ("sometimes") and lasts several seconds**:

1. **The `-a` paradox:** `decisions:open-pdf-writes-are-coordinated` introduced the `editor_active` reading hold specifically so `bob` does not force Highlights to save and reload while Bryan is actively reading (`bob tick` runs `bob ref scan -w -f json` **without `-a`** in `tick/catalog.rs:174`). Yet `BobRefsFetcher.scan()` (`bob-mac-capture:Sources/RefsCore/RefsFetching.swift:140`) shares one command (`bob ref scan -a -w -f json`) between manual user clicks on "Scan" and passive `HighlightsSaveKeyMonitor` triggers—passing `-a` on the **exact trigger guaranteed to fire while Bryan is actively reading in Highlights!**
2. **Collateral damage from full-library scanning:** Because `⌘S` scans all 863 PDFs with `-a -w`, *any* open Highlights tab whose status or metadata changed in Obsidian (even a completely different tab from the one Bryan saved!) triggers a `.forMerging` coordinated write and reload in Highlights.
3. **Oversized `NSFileCoordinator` critical section (`marker_write.rs:489-513`, `sync.rs:2409-2528`):** While Highlights has relinquished the document (`relinquishPresentedItemToWriter:`), `bob` executes **all of the following before releasing the coordinator**:
   - `replaced_capture_hold` (archive/source digest lookup)
   - `recheck_marker`: reads entire PDF into RAM + SHA-256 + **`lopdf::Document::load_mem` (#1)** (if Highlights saved first)
   - `revalidate_located_task` + `execute_v2_reading_action` (reads/edits parent note)
   - `execute_routed_intents` (writes routed notes + calls `SettleContext::for_vault`)
   - `write_planned_pdf_marker`: re-hashes the PDF from disk (`marker_write.rs:325`) + **`write_pdf_marker_from_bytes` → a SECOND `lopdf::Document::load_mem` (#2)** on the exact same bytes + `document.save()` + `fsync` + `rename` + `fsync(dir)`
   - Image asset writes
   - **Re-hashes the written PDF from disk again** (`sync.rs:2474`) + renders and atomically writes the ref note.
   - Only then does `NSFileCoordinator` return, triggering Highlights' main-thread `presentedItemDidChange` full PDF reload!
4. **Crucial interaction:** Today, F2 often fires 35–85 s after `⌘S` (when the slow scan finally reaches the write phase). **If we speed up scanning without fixing F2, coordinated writes with `-a` will fire 1 second after `⌘S`, making the Highlights freeze feel *more* directly tied to `<cmd+s>`!**

### Freeze Mechanism F3: CPU/Memory Contention & Back-to-Back Queued Full Scans

`BobRefsFetcher.scan()` runs `bob ref scan` with `default_jobs()` = all logical cores (consuming up to ~677 MB RSS and ~9.65 GB of hashing I/O). Because `HighlightsSaveKeyMonitor` invokes `requestScan(queueIfBusy: true)`, saving again while an 85 s scan is in flight queues another full-library scan back-to-back.

---

## 5. Evaluation of Approaches

| Approach | Fixes `⌘S` Speed? | Fixes Highlights Freeze? | Fixes Full `bob ref scan` / `bob tick`? | Verdict |
| :--- | :---: | :---: | :---: | :--- |
| **A. Gate remote `apollo`/`athena` sync behind a CLI flag** (initial hypothesis) | No (already retired) | No | No | **Reject.** `bob_xlib_pull` was retired in `chezmoi` `9ee5fd2aa6`; `-n`/`--no-hooks` already exists. |
| **B. Only switch `⌘S` to existing `bob ref sync <pdf>`** | Partially (~0.6–1 s), single PDF only | No (still hits F1 AX flood; `sync` is always explicit/attended → F2; no `bob_sync.lock`/`scan.lock` → races with `vault-sync` & `tick`!) | No (`bob ref scan` & `bob tick` remain 85–215 s) | **Reject.** Leaves `bob ref scan` broken and introduces lock races. |
| **C. Only fix `bob ref scan` performance (P1–P4), keep `⌘S` running full `bob ref scan -a -w`** | Good (~1–3 s warm, ~12 s cold) | **No!** Keeps F1 AX flood on `⌘S`, and makes F2 reloads hit *sooner* across all open tabs | Yes (~1–3 s warm) | **Insufficient alone.** Solves half the problem and can worsen perceived `⌘S` freezes from F2. |
| **D. Drop `-a` on passive `⌘S` without decoupling highlight import from marker write-back** | Yes (if paired with targeted scan) | Yes (zero F2 freezes while reading) | N/A | **Tradeoff.** If the active PDF has a pending Obsidian status change (e.g. `next → wip`), `marker_write.rs:452` holds the *entire* PDF as `editor_active`, delaying highlight import into Obsidian until Highlights deactivates (acceptable with a deactivate flush, but blocks side-by-side Highlights+Obsidian workflows). |
| **E. Layered Root-Cause Fix (Recommended):** Targeted `bob ref scan` + zero-AX-on-`⌘S` + non-blocking passive `⌘S` + `bob ref scan` P1–P4 fixes + smaller coordinator critical section | **Best (~0.3–0.6 s)** | **Eliminates F1, F2, F3** | **Best (~1–3 s warm)** | **Recommended.** Fixes every root cause cleanly without breaking any invariant. |

---

## 6. Recommended Fix Architecture

### Layer 1: Make Highlights `<cmd+s>` Fast, Targeted, and Non-Freezing (`bob-mac-capture` + `bob-cli`)

#### 1A. Remove Synchronous AX Flood on `⌘S` (`bob-mac-capture`)
In `HighlightsSaveKeyMonitor.swift` and `AppDelegate.swift`:
- **Stop calling `tabsSession.refresh()` on `⌘S` keyDown.** Do zero AX IPC while Highlights is executing `saveDocument:`.
- **Use FSEvents `VaultChangeBatch` as the primary path source:** `VaultTargetWatcher` already passes exact changed file paths under `lib/` and `xlib/` (`RefsWatcherRelevance.swift:24-37`). While `HighlightsSaveScanTrigger` is armed, accumulate concrete library PDF paths from changed `.pdf`, sibling `.md` sidecars, and `.textbundle` directories.
- **Tiny post-settle fallback only when FSEvents yields no paths** (e.g., user hit `⌘S` on an already-clean PDF, or FSEvents emitted `mustScanSubDirs`/`kernelDropped`): add a lightweight 2-call helper on `AXHighlightsTabsReader` that reads **only** `kAXFocusedWindowAttribute` → `kAXDocumentAttribute` (2 IPCs instead of walking every window and every tab), executed *after* the quiet/fallback window rather than at `t = 0 ms`.
- Pass the resolved target PDF path(s) through `onScan([URL])` instead of discarding them.

#### 1B. Add Targeted PDF Selection to `bob ref scan` (`bob-cli`)
Why extend `bob ref scan` rather than retrofitting `bob ref sync`?
- `bob ref scan` **already owns** the complete production integration contract: `bob_sync.lock` + `scan.lock` serialization, `-f json` envelope (`RefsScan.swift`), `MarkerWriteSession::for_scan(attended)` hold reporting, `last-scan.json` receipt, and `org.bobs.bob.ref.scan-finished` Darwin notification.
- Extending `bob ref scan` with a repeatable `-p` / `--pdf <PATH>` option (per `sase/memory/cli_rules.md`: short alias `-p`, sorted alphabetically in `cli.rs`, additive and backwards-compatible) lets `bob-mac-capture`:
  1. Reuse the exact existing JSON decoder and receipt machinery with minimal Swift changes.
  2. Sync 1 or N PDFs saved within the same 1 s debounce window in one invocation.
  3. Never touch the other 862 PDFs or other open Highlights tabs.
- **Behavior when `-p`/`--pdf` is supplied:**
  - Normalize each path with existing `rebase_onto_library` (`mod.rs:575`) and reject paths outside `lib/` / `xlib/`.
  - Skip `pre_scan_hook` (equivalent to `-n`) and skip global `xlib/` queue draining (unless a targeted path itself lives in `xlib/`), and do **not** overwrite global `intake_status` (`record_scan_status`) for a `lib/`-only targeted scan.
  - Scope planning, coherence evidence, and lock-window revalidation strictly to the target PDF(s), their companion sidecars/assets/ref notes, and their reading-task files—never hashing the other 862 PDFs or 7,172 notes.
  - Keep the JSON envelope backwards-compatible (optional additive `"scope": "targeted"` field so UI copy can say `"Synced 1 PDF"` instead of `"Scanned 1 PDF"`).
  - *(Bonus hygiene)*: Also have standalone `bob ref sync <pdf>` acquire `bob_sync.lock` + `scan.lock` so manual Terminal runs cannot race `bob vault-sync` or `bob tick`.

#### 1C. Stop Passing `-a` on Passive Highlights `⌘S` — and Decouple Highlight Import from Deferred Marker Writes
Passive `⌘S` in Highlights should **never** bypass `editor_active` (`-a` belongs only on explicit user-initiated clicks like the Bob Refs panel's "Scan" button or `bob ref scan -a -w` in Terminal):

- **Recommended behavior (`bob-cli` + `bob-mac-capture`):**
  1. `BobMacCapture` differentiates `ScanOrigin.manual` (`bob ref scan -a -w -f json`) from `ScanOrigin.highlightsSave` (`bob ref scan -n -w -f json -p <saved_pdf>...`, **no `-a`**).
  2. **Note-first deferral under `editor_active` (strongly recommended):** When `marker_write_needed == true` AND `session.policy.should_hold_for_reading()` is true (`marker_write.rs:452`), instead of holding the *entire* PDF sync and blocking Bryan's new highlights from reaching Obsidian:
     - Still import the sidecar highlights, image assets, annotation tasks, and reading-task updates into `ref/.../<stem>.md` (zero PDF touch, zero `NSFileCoordinator`, zero freeze—even if Bryan has Obsidian open side-by-side on a second monitor!).
     - Preserve the pre-existing `highlights_marker_hash`, `highlights_marker_base`, and `highlights_marker_replaced_hash` so the ref note honestly records that the PDF marker still holds the old projection. (This mirrors the existing `skip_stale_restore_without_write_opt_in` precedent in `sync.rs:563, 1004`.)
     - Emit a hold entry (`reason: "editor_active"`, e.g. `"highlights synced; PDF marker write waiting while you read in Highlights"`) so the next idle scan cleanly sees `marker_hash == last_hash` and `frontmatter_hash != last_hash`, writes the marker via `.forMerging`, and converges 3-way merge without conflict.
  3. **Automatic flush on Highlights deactivate (`bob-mac-capture`):** `HighlightsSaveKeyMonitor` already observes `NSWorkspace.didDeactivateApplicationNotification` (`HighlightsSaveKeyMonitor.swift:130`). When a targeted save scan records any `editor_active`-held PDF(s), remember those path(s) and automatically run one targeted `bob ref scan -n -w -f json -p <held_pdf>...` as soon as Highlights deactivates (when `reading_activity()` is `Away`, so `.forMerging` succeeds immediately with zero disruption while Bryan is in Obsidian!).
  - *Simpler v1 fallback if keeping per-PDF sync strictly all-or-nothing:* Omit `-a` on `highlightsSave` + flush held PDF(s) on Highlights deactivate without splitting note-write vs marker-write. Zero freeze while reading, and 90%+ of saves (no pending Obsidian→PDF marker change) still sync in ~0.4 s; only saves with a pending Obsidian→PDF status change wait until Bryan Cmd-Tabs away from Highlights.

---

### Layer 2: Fix `bob ref scan` Performance Bugs P1–P4 (`bob-cli`)

Even after Layer 1 makes `<cmd+s>` sub-second, full-library `bob ref scan` is still run by `bob tick` (every 15–30 m on Mac), manual Bob Refs "Scan", and CLI users. Fixing P1–P4 brings full-library scan time from **85–215 s down to ~1–3 s warm (~12–15 s cold)**:

1. **Fix P2 immediately (highest ROI per line of code — ~164 CPU-s + 73 MB dry-run writes saved):**
   - Add a `OnceLock<Vec<ParentCandidate>>` (or lazily populated `parent_candidates`) on `ScanContext` using `capture_targets::scan_task_bearing_targets` / read-only cache policy (never `Writable` during dry-run/planning!).
   - In `sync.rs:826-881`, remove the eager `preliminary` + `archive_source_open` block completely; pass a lazy closure `archive_source_is_open: &|route| { consulted_parent.set(true); ...resolve_parent_in(...) }` into `ReadingTaskPlanInputs` so it is **only called inside `if signal.reopen`** (`reading_plan.rs:687`).
   - Result: 464 archived PDFs do **0** target scans, **0** dry-run cache writes, and **0** false `consulted_parent` root-note dependencies!
2. **Fix P1 (eliminate 8–10× single-threaded SHA-256 passes — ~40–60 s wall saved + fast lock window):**
   - **Short-term surgical fixes (`scan_plan.rs`):**
     - Remove duplicate PDF hashing between `capture_pre_scan_evidence` (`:1768`) and `snapshot_pdf_companion_states` (`:2049`).
     - In `complete_comparison_evidence` (`:1209-1213`), skip paths already present in `current.file_states` (`if current.file_states.contains_key(path) { continue; }`).
     - Remove the redundant `classify_prepared_scan` call at the end of `prepare_full_scan_with_retry_date` (`:1578`) when `prepare_from_inputs` just converged.
     - Replace `assign_tree_owner`'s `O(N_pdfs × N_files)` linear scan (`:2079-2090`) by tracking ownership directly during `track_tree_contents` (or via `BTreeMap::range`).
   - **Structural fix (`FileState` stat-fingerprinting):**
     - Store `(dev, ino, size, mtime_ns)` in `FileState` (just like `vault_cache.rs` and `tick/gates.rs:refs_fingerprint` already do), and only compute SHA-256 when metadata differs, when `mtime` is within a 2 s racy-stat window of `now`, or when a file is actually selected for mutation.
     - Inside `lock_validate_intake_and_execute` (`scan_apply.rs:332`), validate stat fingerprints (fast `stat()` calls) plus exact byte/SHA-256 verification only for plans with actual writes—reducing `bob_sync.lock` hold time from ~10 s to milliseconds.
3. **Fix P3 (persistent PDF marker & SHA-256 cache — eliminates 102 CPU-s & 11.9 s `netclode.pdf` floor):**
   - Add a `pdf-marker-facts` namespace to `vault_cache` keyed by `(rel_path, dev, ino, size, mtime_ns) → (source_pdf_sha256, PdfMarker)` (skipping cache entries within the 2 s racy-stat window; invalidating on cache schema/pipeline version bump).
   - Unchanged PDFs (typically 862 of 863) skip both `lopdf::Document::load_mem` and `sha256_file` completely—turning `plan_pdfs` from 12 s wall / 102 CPU-s into **<0.2 s**!
   - *(Note: `marker_write.rs` still reads/verifies live PDF bytes inside the write path whenever a PDF is actually mutated, so caching read-only planning facts never weakens write safety.)*
4. **Fix P4 (reduce `RefTaskIndex::build` & coherence churn):**
   - With passes dropping from ~85 s to ~1–3 s, mid-scan `bob vault-sync` collisions drop by >30× automatically.
   - In `ScanContext::build`, use `RefTaskIndex::build_read_only` (`use_cache: true`, leveraging cached `archive-pairs`) during unlocked planning, or cache per-file ref-task extractions in `vault_cache` alongside `snapshot-facts.json` (verifying only the targeted task file's live bytes at write time, which `revalidate_located_task` in `sync.rs:2422` already does!).

---

### Layer 3: Shrink the `NSFileCoordinator` Critical Section & Polish Mac UX

Even with Layers 1 and 2, coordinated `.forMerging` writes still occur during manual Scans, post-deactivate flushes, and `bob tick`. Shrinking the coordinator hold minimizes any Highlights reload pause without altering `decisions:open-pdf-writes-are-coordinated` or crash-recovery ordering (`sync.rs:2404-2408`):

1. **Eliminate the 2nd `lopdf::Document::load_mem` inside the coordinator (`marker_write.rs:355-387`, `marker.rs`):**
   - When `editor_saved_first == true`, `recheck_marker` parses the PDF once (`read_pdf_marker_from_bytes`) and then `write_planned_pdf_marker` → `write_pdf_marker_from_bytes` parses the exact same byte buffer a **second time** (and re-hashes the file from disk at `marker_write.rs:325`!).
   - Keep the parsed `lopdf::Document` in `ResolvedMarkerWrite` (or parse once on demand), mutate the annotation, serialize to an in-memory `Vec<u8>`, compute `source_pdf_sha256` from that buffer directly (removing the post-write disk re-read at `sync.rs:2474`), and atomically write + rename.
2. **Release `NSFileCoordinator` right after the PDF atomic rename (`marker_write.rs:489-513`, `sync.rs:2409-2528`):**
   - Keep `validate_v2_asset_preconditions`, image asset writes, and ref-note rendering/writing **outside** the `coordinator.run(...)` closure (after Highlights is released!). Ordering invariants stay identical: reading-task & routed writes still precede marker write; ref-note write still follows marker write and reruns idempotently if interrupted.
3. **Minor `bob-mac-capture` cleanups:**
   - Remove the outdated SSH/pre-scan-hook comment in `Sources/RefsCore/RefsFetching.swift:62`.
   - Skip `runPostScanRefresh()`'s full `bob ref list` + Spotlight sweep when a targeted scan changed 0 notes (and pass `-j` capped to e.g. `min(4, cores)` on background/save scans if desired, though Layer 1+2 makes scans sub-second).

---

## 7. Verification Plan

1. **Immediate Mac sanity check (before coding):**
   - Run `bob ref doctor` on the MacBook to confirm `pre_scan_hook: none` and `coordinate_pdf_writes: true` in the live Mac environment (ruling out any local env-var override).
2. **`bob-cli` unit & integration tests + benchmarks:**
   - Unit tests for lazy `archive_source_open` (verifying `consulted_parent == false` for unchanged archived refs and `true` only on reopen), `complete_comparison_evidence` non-rehash, `pdf-marker-facts` cache hit/invalidation/racy-window behavior, targeted `bob ref scan -p <PDF>` (single/multi PDF, `xlib/` vs `lib/`, lock contention, JSON envelope), note-first deferral under `editor_active` + subsequent convergence, and single-parse coordinated marker write.
   - Re-benchmark on `~/bob` (read-only `--dry-run`): target **<0.5 s** for `bob ref scan --dry-run -p <1 pdf>`, **<3 s** warm for full `bob ref scan --dry-run` (down from 85–215 s), and **0** filesystem write blocks during `--dry-run`.
3. **`bob-mac-capture` tests + live Mac verification:**
   - Unit tests for `HighlightsSaveKeyMonitor` confirming: zero AX calls on `⌘S` keyDown, FSEvents path extraction (`.pdf`, `.md`, `.textbundle`) passing `-p` without `-a`, 2-call focused-window AX fallback only on empty FSEvents, and automatic deactivate flush when `editor_active` holds occur.
   - Run `scripts/dev/macos-ci-check` / exact-SHA GitHub Actions macOS CI.
   - Manual verification in Highlights with 10+ open tabs (including a large PDF like `netclode.pdf` and a tab with a pending Obsidian `status: next → wip` change): press `⌘S` rapidly and confirm zero UI freeze, sub-second highlight arrival in Obsidian, and clean marker write-back upon switching away from Highlights.
