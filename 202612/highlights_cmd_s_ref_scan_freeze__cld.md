# Highlights ⌘S: why the save hook freezes Highlights and why the scan is so slow

*Researcher: cld · 2026-12-07 · bob-cli `d2c2d053`, bob-mac-capture `c688111e`, installed bob 0.7.0 on apollo and the Mac*

## TL;DR

1. **⌘S in Highlights does not run `bob ref sync`.** Bob Mac Capture's
   `HighlightsSaveKeyMonitor` watches for ⌘S passively. Once Highlights finishes
   saving, it runs a full library scan, **`bob ref scan -a -w -f json`**, over
   all **863 PDFs (944 MB)**, even though only one PDF changed. The toggle is
   *Settings › References › "Scan after ⌘S in Highlights"*, and it is on by
   default.
2. **No apollo/athena traffic is involved, so a "skip remote work" flag would
   change nothing.** The scan does no network or remote work:
   - The Mac has no pre-scan hook (`hook.status: "none"` in its last receipt).
   - The vault's Git remote is GitHub (`github-bob:bobs-org/bob.git`), not
     apollo or athena.
   - Git sync is a separate LaunchAgent (`bob vault-sync`, every 60 s, about
     0.3 s per run).
   - The scan only waits on `bob_sync.lock` while that LaunchAgent runs.
3. **The time goes into local work that scales with the whole library, plus
   one O(PDFs × vault) bug.**
   - **The bug.** For every PDF, reading-task planning calls
     `parent_notes::resolve_parent`. That rebuilds the vault-wide
     parent-candidate list each time, which since 2026-12-01 means a
     whole-vault `VaultSnapshot`: walk about 7,900 notes, parse a 7.2 MB cache
     JSON, and sometimes rewrite it. That happens about 1,900 times per scan.
   - **Prototype fix.** Caching that list once per `ScanContext` cut scan CPU
     from **303 → 101 user-seconds**, with byte-identical JSON output.
   - **What remains.** The rest is a mostly serial "coherence evidence"
     protocol that re-hashes all 944 MB of PDFs and re-inventories every ref
     note about four times per scan.
4. **The Mac can't absorb this.** It is an 8 GB M1 (MacBookPro17,1) that was
   **6.1 GB into swap** when measured.
   - The last scheduled full scan took **2 min 17 s**. An earlier bead
     recorded 78–307 s.
   - macOS logged a **disk-write resource violation against `bob`** (2.15 GB
     dirtied). Its heaviest stack is exactly the per-PDF
     `resolve_parent → parent_candidates → VaultSnapshot → vault_cache::persist → write`
     path.
   - A Highlights save-and-re-render that competes with minutes of all-core
     CPU, gigabytes of I/O, and swap is the most likely source of the
     "freezes for a few seconds".
5. **Recommended fix, in this order:**
   - **(A)** Make the ⌘S hook **targeted**. Mac Capture already resolves the
     saved document's path through Accessibility, so pass it to a new
     `bob ref scan --pdf <PATH>` mode. A one-PDF sync on the Mac measured
     **0.32–0.49 s**, versus about 137 s for the full scan.
   - **(B)** Fix the per-PDF parent-candidate rebuild. It's a two-line change
     that helps every full scan: cron/tick, the Bob Refs panel's ⌘S, and the
     fallback.
   - **(C)** Run GUI-launched *full* scans at `.utility` QoS so they never
     compete with Highlights.
   - **(D)** Later, attack the serial evidence floor and the existing
     incremental-scan bead `bob-cli-ne`.

## 1. What ⌘S actually triggers

| Step | Where | Evidence |
| --- | --- | --- |
| A passive `NSEvent` global keyDown monitor, installed only while Highlights is frontmost and Accessibility is trusted | `bob-mac-capture/Sources/BobMacCapture/HighlightsSaveKeyMonitor.swift` | `HighlightsSaveKey.matches` accepts ⌘S only. The event is never consumed. |
| On ⌘S, reads the front tab's document path through AX and skips the scan when the document is outside `lib/` or `xlib/` | same file, `handle(_:)`; `RefsCore/HighlightsSaveScan.swift` (`HighlightsSaveScanScope`) | An unknown path is "deliberately permissive", so it scans anyway |
| Waits for the save to settle: 1 s after the last library change, 2.5 s fallback, 10 s cap | `HighlightsSaveScanTrigger` | Constants `quietInterval`, `fallbackInterval`, `maximumInterval` |
| `model.requestScan(origin: .highlightsSave)` → `bob ref scan -a -w -f json` | `RefsCore/RefsFetching.swift:137-149` | A full-library writing scan with a 300 s timeout (`scanTimeout`). Another ⌘S while it runs **queues a second full scan** (`RefsPanelModel.requestScan`, `queueIfBusy: true`). |
| Process spawned with no QoS, so `Process.qualityOfService = .default` | `CaptureCore/BobProcessClient.swift:2196` | Can use all P-cores. `-j` defaults to every core. |
| The setting defaults to **on** | `AppSettings.swift:268-271`; `defaults read` on the Mac shows no explicit value | n/a |

`bob ref sync <PDF>` is a different, single-PDF command. Nothing in the ⌘S path
calls it. Hammerspoon (chezmoi `dot_hammerspoon/`) binds no ⌘S for Highlights.

## 2. The apollo/athena hypothesis

The hypothesis was that the slowness comes from syncing PDFs to or from apollo
and athena. Every way that could happen checks out negative:

- **Pre-scan hook.** This is the only "run external work" seam in `ref scan`.
  It isn't configured on the Mac: there's no `pre_scan_hook` in chezmoi's
  `dot_config/bob/config.yml` or in the Mac's live config, no
  `BOB_HIGHLIGHTS_PRE_SCAN_HOOK` env var, and `last-scan.json` shows
  `hook: {status: "none"}`. It already has a flag, `-n/--no-hooks`.
- **Git.** The vault's remote is GitHub. PDFs produced on apollo or athena
  (`bob ref create`) reach the Mac through `bob vault-sync`. That's a separate
  LaunchAgent (`com.bbugyi.bob-vault-sync`, `StartInterval 60`); its last run
  took `duration_ms: 263`. Writing scans *never* run vault-sync. They take
  `bob_sync.lock` only for the write window, and a converged scan takes no lock
  at all (`docs/highlights-ref-sync.md` § Writer lock).
- **Intake pre-sync.** `IntakeSession::pre_sync` (a git pull) runs only when
  `xlib/` holds a queued PDF. `xlib/` is gitignored and is normally empty on
  the Mac (`intake: []` in the last receipt).
- **Other subprocesses.** The scan's only other subprocesses are `git status`
  for the dirty-target guard, and `lsappinfo`/`ioreg` for the reading probe,
  which `-a` makes moot. Neither touches the network.
- **No cross-host file sync.** No cron or LaunchAgent rsyncs PDFs between
  machines. The Mac's crontab runs only `bob tick` every 5 minutes.

**Conclusion:** a `--no-remote` flag would change nothing. The real lever is
the *scope* and *cost* of the local scan.

## 3. Where the scan's time goes

### 3.1 Measurements

| Measurement | Host | Result |
| --- | --- | --- |
| Library size | both | 863 PDFs, 944 MB under `lib/`; 1,468 ref notes; ~7,900 Markdown files; 689 root notes |
| Last scheduled writing full scan (`bob tick` refs step, `1 PDF changed · 1 note updated`) | Mac (M1, 8 cores, 8 GB) | **137 s** (01:25:07 → 01:27:24Z) |
| Earlier Mac full scans (bead `bob-cli-ne`) | Mac | 78–307 s per run |
| macOS diag `bob_2026-12-06-072116…diag` (cron coalition) | Mac | Sampled scan ran ≥ 305 s on E-cores at utility QoS on battery; **disk-writes violation, 2.15 GB dirtied**; 25/26 samples in `vault_cache::persist → write` under `resolve_parent` |
| `bob ref sync -d <one pdf>` | Mac | **0.32–0.49 s** wall, 3 runs |
| `bob ref list -R all -A -f json` (Mac Capture's post-scan refresh) | Mac | 1.5–1.8 s |
| Memory state during measurement | Mac | 6,089 MB of 7,168 MB swap used; ~111 MB free pages |
| `bob ref scan -d -n -f json` (dry run, baseline build of HEAD) | apollo (16 cores) | 73–90 s wall, **292–303 user-s**, 21 sys-s, 588 MB RSS (cold run: 214 s wall, 614 user-s) |
| Same, with the prototype parent-candidate cache (§3.3) | apollo | 64–66 s wall, **100–101 user-s**, 4.2 sys-s, 353 MB RSS; **JSON identical** to baseline apart from `generated_at` |
| File opens during one dry-run full scan (strace, baseline) | apollo | 924 K `openat`, 437 K of them `.md`; record-folder directories such as `tv/` and `movies/` were each opened **1,888 times**, about 2.2 per PDF |
| File opens for one `bob ref sync -d` | apollo | ~7,950 `openat` (whole-vault `RefTaskIndex` build plus one parent-candidate walk), ~19,600 `statx` |

### 3.2 Root cause 1: per-PDF whole-vault parent resolution

The call chain inside `plan_pdf_sync_v2` (`src/native/highlights_ref/sync.rs`):

- line ~833: the `archive_source_open` check →
  `parent_notes_mod::resolve_parent(&config.bob_dir, route)`
- line ~879: the `plan_reading_task` resolver →
  `parent_notes_mod::resolve_parent(&config.bob_dir, hint)`

`resolve_parent` is `resolve_parent_in(bob_dir, &parent_candidates(bob_dir), input)`,
and `parent_candidates` → `capture_targets::scan_capture_targets` → since
**`e7d91c19` (2026-12-01, "reuse cached snapshot facts for targets")**, a
whole-vault `VaultSnapshot::load`. That load does three things on every call:

- walks the vault tree and stats every `.md`;
- loads and deserializes `~/.cache/bob-cli/vault-cache/<vault>/snapshot-facts.json`
  (**7.2 MB** on both hosts);
- re-reads the retained area/project bodies;
- and, whenever any entry is changed or racy, **re-serializes and rewrites the
  7.2 MB file** (`vault_cache::persist_session`, where
  `needs_persist = changed || !leftover.is_empty()`).

The per-PDF call has existed since `b1512d64` (2026-10-09). The Dec 1 change
made each call vault-wide.

`parent_notes.rs` already ships the fix's building block. Its doc comment on
`resolve_parent_in` says it exists "so resolving many inputs in one run scans
the vault root once". The scan just doesn't use it.

On the Mac the cache is less stable than on apollo. Obsidian edits, vault-sync
lands commits every 60 s, Mac Capture runs its own `bob` lanes, and the scan
itself lasts minutes. So many of those ~1,900 loads also *write* 7.2 MB. That
is what macOS flagged: 2.15 GB of writes from the cron coalition, with the
heaviest stack `plan_pdf_sync_v2 → resolve_parent → parent_candidates →
scan_capture_targets_inner_with_cache_policy → VaultSnapshot::load_with_cache_policy
→ vault_cache::load_namespace_lenient → vault_cache::persist → write`.

### 3.3 Prototype: cache parent candidates once per `ScanContext`

The prototype was built in `/tmp` from `git archive HEAD` with
`cargo build --profile local-install`, and nothing was committed. The change:

```diff
--- src/native/highlights_ref/model.rs
 pub(super) struct ScanContext {
     pub(super) index: crate::native::ref_tasks::RefTaskIndex,
     pub(super) invocation_date: String,
+    pub(super) parents:
+        std::sync::OnceLock<Vec<crate::native::parent_notes::ParentCandidate>>,
 }
 impl ScanContext {
+    pub(super) fn parent_candidates(&self, bob_dir: &std::path::Path)
+        -> &[crate::native::parent_notes::ParentCandidate] {
+        self.parents.get_or_init(|| crate::native::parent_notes::parent_candidates(bob_dir))
+    }
--- src/native/highlights_ref/sync.rs  (both call sites)
-                parent_notes_mod::resolve_parent(&config.bob_dir, route).is_ok()
+                parent_notes_mod::resolve_parent_in(&config.bob_dir, ctx.parent_candidates(&config.bob_dir), route).is_ok()
-            parent_notes_mod::resolve_parent(&config.bob_dir, hint)
+            parent_notes_mod::resolve_parent_in(&config.bob_dir, ctx.parent_candidates(&config.bob_dir), hint)
```

The ten `ScanContext { … }` literals in `scan_plan.rs` also gain
`parents: Default::default()`.

**Results on apollo:**

| | Baseline | Prototype |
| --- | --- | --- |
| User CPU | 303 s | 101 s (**3×** less) |
| Sys CPU | 21 s | 4.2 s (**5×** less) |
| Peak RSS | 588 MB | 353 MB (**40%** less) |
| `snapshot-facts.json` reads per scan | 467 | 7 |
| Output | — | Identical JSON |

**Why this is safe:**

- Every coherence pass already builds a *fresh* `ScanContext` (the
  `classify_prepared_scan`, `refresh_prepared_once`, and
  `full_rebuild_prepared` paths), so the cache can't outlive a pass.
- Parent-note edits are still detected through the existing
  `consulted_parent_targets` observation.
- The per-scan `OnceLock` is `Sync`, so parallel planning threads share it.

**A real patch should also:**

- route the remaining single-shot callers through the same helper;
- add an N-vs-4N counting guard, in the style of the capture-latency
  decision's scaling guards, so a per-PDF vault-wide load can't creep back.

### 3.4 Root cause 2: the coherence protocol's serial whole-library passes

With the prototype, wall time fell only from about 73–90 s to 64–66 s on
apollo. A timestamped `openat` trace of the prototype scan (89 s under strace)
shows the per-PDF planning is now about **6 s of parallel work**. The remainder
is mostly *single-threaded* passes that run several times per scan:

- hashing every library PDF (`capture_pre_scan_evidence` → `io::sha256_file`
  for all 863 PDFs, 944 MB per pass) — seen at 0–6 s, 52–56 s, 60–64 s, and
  84–89 s;
- inventorying every plan's ref note, sidecar, and assets
  (`capture_scan_evidence` / `capture_shared_inventory`) — seen at 6–16 s,
  34–46 s, and 70–80 s;
- rebuilding the whole-vault `RefTaskIndex` (about 7,900 notes), four to five
  times (`prepare_full_scan`, `classify_prepared_scan`, refresh, post-ctx).

This is the optimistic-planning "coherence contract" in
`docs/highlights-ref-sync.md`. It is correct and valuable, but its cost is
O(library) per pass with no parallelism.

Two things make it worse:

- **A long scan invites retries.** The longer the scan, the more likely
  vault-sync or Obsidian changes an input mid-scan. That triggers a subset
  refresh or a full rebuild (budget: 4 refreshes plus 1 rebuild), which repeats
  these passes.
- **The memory profile is hostile to an 8 GB machine.** Repeatedly reading
  944 MB of PDFs evicts Highlights' page cache, and the Mac is already 6 GB
  into swap.

### 3.5 Root cause 3: wrong granularity for a save hook

A Highlights save changes exactly one PDF and its exported sidecar. Everything
else the full scan does is redundant on ⌘S:

- note→marker propagation for other references;
- `xlib/` intake, which is filed at birth per `decisions:references-are-ingested-at-birth`;
- repair of other notes.

`bob tick` already runs that full scan every 15 minutes whenever `lib/` changed,
and at least every 6 hours (`tick.steps.refs: 15m`). It will *also* re-run a
full scan after every ⌘S, because the save changed the `lib/` fingerprint and
the tick only compares against its own last fingerprint
(`src/native/tick/gates.rs::refs_gate`).

## 4. Why Highlights freezes

These are ranked by evidence. I could not attach to Highlights itself (no
Highlights hang reports exist in `DiagnosticReports`), so the ranking rests on
the mechanisms and the measurements above.

1. **Resource contention from a minutes-long full scan (most likely).** The
   ⌘S scan starts 1–2.5 s after Highlights saves, which is exactly when
   Highlights reloads and re-renders the annotated document. The scan then:
   - pegs all 8 cores (`-j` defaults to every core; the process has default
     QoS, so it lands on P-cores);
   - holds 350–600 MB;
   - streams about 1 GB of PDFs several times;
   - on the Mac, rewrites a 7.2 MB cache file hundreds of times.

   All of that hits a machine already 6 GB into swap. When Highlights' pages
   have been evicted or swapped, the UI stalls until they come back. That
   matches "sometimes, for a few seconds". A second ⌘S during the scan queues
   another full scan, which stretches the contention window.
2. **Coordinated marker write → by-design reload (occasional).**
   `highlights.coordinate_pdf_writes: true` is on (chezmoi config). When a scan
   must rewrite the open PDF's page-1 marker, bob holds an `NSFileCoordinator`
   `.forMerging` write around the whole per-PDF write (up to a 10 s budget).
   Highlights saves first and then reloads the document in place
   (`decisions:open-pdf-writes-are-coordinated`). A large PDF can visibly pause
   during that reload.
   - This happens only when `marker_write_needed` is true: a frontmatter-side
     status change, status normalization, or a stale-save restore. It is *not*
     every ⌘S.
   - The Mac's last receipt shows `markers: 0`.
   - If freezes line up with an "Updated in Highlights" notification, this is
     the cause. If they line up with the Refs scan spinner, it's cause 1.
3. **The Accessibility read on ⌘S (unlikely).** `AXHighlightsTabsReader` is
   bounded (0.4 s messaging timeout, tree depth < 3) and reads only window and
   tab-group attributes.

How to confirm cause 1:

- During a freeze, run `sudo spindump Highlights 5 -file /tmp/highlights.spindump`
  on the Mac, or watch Activity Monitor's Memory Pressure and `bob` CPU.
- A/B test by turning off "Scan after ⌘S in Highlights" for a day. Freezes
  should disappear, and the tick still syncs annotations within 15 minutes.

## 5. Options and recommendation

| Option | Fixes slowness? | Fixes freeze? | Cost/risk | Verdict |
| --- | --- | --- | --- | --- |
| **0. Flag to skip apollo/athena work** (the original hypothesis) | No: there is none | No | — | Reject; there is no remote work to skip |
| **A. Targeted ⌘S scan: `bob ref scan -a -w -f json --pdf <PATH>`** | ⌘S path ~137 s → ~0.5–1.5 s on the Mac | Yes: no library-wide CPU, I/O, or memory burst | Medium: one new scan option (additive JSON), Mac Capture passes the AX path it already reads | **Do first** |
| **B. Cache parent candidates once per `ScanContext`** | 3× less CPU, 5× less sys, 40% less RSS for every full scan; removes the Mac cache-rewrite storm | Helps the remaining full scans (tick, panel ⌘S, fallback) | Small; prototype verified byte-identical | **Do first, alongside A** |
| **C. Run GUI-launched full scans at `.utility` QoS** (`process.qualityOfService = .utility` for the `refs-scan` lane when it is a full scan) | No (it makes them slower) | Yes for full scans: E-cores plus throttled I/O, so Highlights keeps P-cores and disk | Tiny, Mac-only | **Do** (one line). Keep the targeted scan at default QoS. |
| **D. Shrink the serial evidence floor**: parallelize evidence capture, reuse planner PDF hashes in pre-scan evidence, prefer (size, mtime, inode) plus a racy window over re-hashing 944 MB, build `RefTaskIndex` once per pass | ~64 s → probably 10–20 s for full scans | Indirectly | Medium-large; touches the coherence contract, needs its own plan | Later |
| **E. Incremental per-PDF skip cache (`bob-cli-ne`, open)** | Full scans become proportional to change | Indirectly | Large | Later; A+B+D cover most of it |
| **F. Lower `-j` for attended GUI scans** (e.g. `-j 2`) | No | Partly | Tiny | Superseded by C |
| **G. Just turn the ⌘S hook off** | n/a | Yes | Annotations land up to 15 min later | Stopgap only |

### 5.1 Recommended design for A

**bob-cli:** add a repeatable `--pdf <PATH>` to `bob ref scan`.

- *Short alias.* Per `cli_rules.md`, every public long option needs one. `-p`
  is free on `scan`, but `ref sync` already uses `-p` for `--prefer`, so the
  plan should choose deliberately, for example `-P` or `-o/--only`.
- *Scope.* Plan, hold, coordinate, and write only the named library PDFs.
  Reject paths outside `lib/` with exit 2. Skip `xlib/` intake and the pre-scan
  hook, as `--intake-only` already skips the annotation pass.
- *Unchanged semantics.* Keep the lock order (`bob_sync.lock` → `scan.lock`,
  taken only when writing), the coherence revalidation, holds, `-a`, the scan
  receipt, and the Darwin notification. Mac Capture's notification and footer
  logic then keep working unchanged.
- *Envelope.* Report the same schema-1 envelope plus one additive field, for
  example `"scope": {"kind": "pdfs", "pdfs": ["lib/…pdf"]}`, so clients can
  tell a targeted receipt from a library-wide one. Per the release-train rule,
  this is additive, so no `!` is needed.
- *Collision checks.* The existing `bob ref sync <PDF>` already proves
  single-PDF planning is safe against cross-library collisions. Reuse
  `plan_single_pdf_sync` / `write_single_pdf_sync` rather than inventing a
  third path.

**bob-mac-capture:**

- `HighlightsSaveKeyMonitor` already holds `documentPath` from
  `tabsSession.refresh()`. Carry it through
  `onScan` → `requestScan(origin: .highlightsSave, pdf:)` →
  `RefsFetching.scan(pdfs:)`.
- Coalesce queued follow-ups by *set of paths*, not "one more full scan".
- When AX can't resolve the path (`nil`), keep today's fallback (a full scan),
  but at `.utility` QoS (option C).
- Gate the argv on bob support with the same "flag known unsupported" pattern
  used for `-a` (`attendedFlagKnownUnsupported`), so an older bob still works.

**Why a targeted *scan* rather than having Mac Capture call `bob ref sync -w <PDF>`?**
`ref sync` has no JSON envelope and no receipt or Darwin notification. It also
fails with `dirty_targets` where scan holds, and has different hold rules. Mac
Capture's Refs panel decodes only the scan envelope
(`decisions:mac-capture-is-a-thin-client`). One envelope and one receipt keep
the Mac a thin client and avoid a second contract.

**Expected result:** ⌘S → about 1–2.5 s settle wait → about 0.5–1.5 s of bob
work on one core → the note updates. That replaces a 2–5 minute all-core scan.
The 15-minute tick remains the backstop for note→PDF marker propagation, intake,
and repair.

### 5.2 Smaller follow-ups worth filing

- **The `vault_cache` "leftover forces a rewrite" behaviour.**
  `EnvelopeSession::needs_persist` is true whenever the previous envelope holds
  entries the current caller didn't request, and the rewrite then drops them.
  Two callers that share a namespace with different path sets would therefore
  ping-pong rewrites. That is worth an audit even after fix B, given the Mac's
  2.15 GB/day write flag.
- **Tick redundancy.** After a successful targeted or full writing scan, the
  tick's refs fingerprint could be refreshed (or derived from the receipt), so
  the next tick doesn't re-scan a library the ⌘S scan just synced.
- **Bob Refs panel ⌘S** still runs a full scan. After B and C it is cheaper and
  gentler, but D/E remain the real cure for full-scan latency.

## 6. Governing decisions

- `decisions:mac-capture-is-a-thin-client`: the fix keeps the semantics in bob
  (new scan scope). Mac Capture only passes the path it already reads.
- `decisions:open-pdf-writes-are-coordinated`: unchanged. A targeted scan still
  coordinates marker writes. The occasional reload is by design and rare on ⌘S.
- `decisions:references-are-ingested-at-birth`: annotation sync "remains the
  Mac's full scan". With A, the full scan stays the scheduled backstop, and ⌘S
  becomes a scoped fast path rather than a second full-scan trigger.
- `decisions:capture-keystrokes-have-latency-budgets`: its principles ("nothing
  per keystroke scales with the vault", caches patched not rewritten) are the
  precedent here. A per-PDF vault-wide load is the same anti-pattern, and the
  regression came from that epic's `e7d91c19`. Fix B should carry a scaling
  guard.
- `decisions:bob-cli-releases-ride-a-daily-train`: the new `--pdf` option and
  the additive `scope` field ship through the train. No version or CHANGELOG
  edits.

## 7. Method notes and limits

- All Mac measurements were read-only: dry-run `ref sync`, `ref list`, receipts,
  tick state, diagnostic reports, `vm_stat`. I did **not** run a full scan on
  the Mac, to avoid loading Bryan's laptop. Its full-scan figure comes from the
  tick's own timing and the macOS diagnostic report.
- The apollo baseline and prototype were built from the same HEAD
  (`d2c2d053`) with the `local-install` profile, and run alternately on a warm
  cache. Apollo is a busy 16-core host, so wall times vary ±15%; CPU-seconds
  are the stable comparison.
- `perf` was unavailable (`perf_event_paranoid=4`), so attribution comes from
  `strace` opens and timelines plus the macOS microstackshot.
- The targeted-scan latency estimate (≈0.5–1.5 s) is extrapolated from the
  one-PDF `ref sync` measured on the Mac (0.32–0.49 s), plus one evidence pass
  and lock/receipt overhead. It has not been measured as a scan.
