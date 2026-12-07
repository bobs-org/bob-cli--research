# Highlights ⌘S freeze and slow `bob ref sync`: consolidated findings and recommended fix

> **Research query:** The `<cmd+s>` keymap in Highlights, believed to trigger
> `bob ref sync`, sometimes freezes Highlights for a few seconds, and `bob ref sync`
> seems to take far longer than expected. What is the best way to fix both issues — for
> example, if the cause is communication with apollo and athena (syncing PDF files from
> those machines), should that remote-machine work become conditional on a command-line
> flag used by the Highlights `<cmd+s>` integration, or is a different fix more
> appropriate?

![Infographic for the Highlights ⌘S freeze and slow ref scan research](highlights_cmd_s_scoped_ref_scan_infographic.png)

## Bottom line

**Build — but not the flag the request proposed.** All five researchers independently
reached the same two conclusions, and my code verification confirms them:

1. **The remote-machine hypothesis is wrong.** `<cmd+s>` in Highlights never talks to
   apollo or athena, so a "skip remote work" CLI flag would gate
   [work that no longer exists](#facts-all-five-researchers-agree-on) and change
   nothing. **Don't build that flag.**
2. **The right fix is to scope the save gesture to the saved PDF**
   ([a targeted mode of `bob ref scan`](#phase-1-scopes-the-save-gesture), driven from
   Bob Mac Capture), plus
   [one small, verified bob-cli performance fix](#p2-eager-per-pdf-whole-vault-parent-resolution)
   that benefits every remaining full scan. **Build that**, with
   [full-scan performance work](#phase-2-improves-full-scan-performance) and
   [coordinator-window shrinking](#phase-3-adds-polish-and-hardening) as staged
   follow-ups.

## Facts all five researchers agree on

*(High confidence.)*

**⌘S does not run `bob ref sync`.** The keymap is Bob Mac Capture's
`HighlightsSaveKeyMonitor`: a *passive* `NSEvent.addGlobalMonitorForEvents` observer
installed while Highlights is frontmost (the key always reaches Highlights; it is never
consumed). On ⌘S it reads the front tab's path via Accessibility, checks it is under
`lib/`/`xlib/`, **discards the path**, waits for the save to settle (1 s quiet / 2.5 s
fallback / 10 s cap in `HighlightsSaveScanTrigger`), then runs a **full-library**
`bob ref scan -a -w -f json` (`RefsFetching.swift`, 300 s timeout, all cores, default
QoS). A second ⌘S during a scan queues another full scan. The toggle is
*Settings › References › "Scan after ⌘S in Highlights"*, on by default.
`bob ref sync <pdf>` is a separate one-PDF command that nothing on this path calls, and
`bob ref scan` accepts no PDF operand today (verified: `with_scan_args` in
`src/native/highlights_ref/cli.rs:241-255`).

**No apollo/athena work exists on this path.** The old cross-host PDF pull
(`bob_xlib_pull` via `highlights.pre_scan_hook`) was retired by chezmoi commit
`9ee5fd2a` (2026-10-18, implementing `decisions:references-are-ingested-at-birth`).
Live config has no hook; the Mac's `last-scan.json` receipt shows
`hook: {status: "none"}`; strace on a real sync showed zero network calls; the vault's
git remote is GitHub, and writing scans never run vault-sync themselves. `-n/--no-hooks`
already exists for the hook seam. The only grain of truth in the hypothesis: a writing
scan can **wait behind `bob_sync.lock`** (up to 120 s) while background vault-sync does
git network I/O — a lock-ordering cost, not a removable remote step.

**The cost is local and scales with the whole library.** The live library is 863 PDFs
(~880 MB; ~944 MB with audio/sidecars), 1,468 ref notes, ~7,200–7,900 vault Markdown
files. Measured full scans: 85 s clean / 215 s with one mid-scan vault-sync commit
(apollo, gem); 73–90 s wall / ~300 user-s (apollo, cld); ~260 s (apollo live vault,
mus); 137 s on the Mac's last tick-driven scan, 78–307 s historically (cld, from
receipts and bead `bob-cli-ne`). A targeted one-PDF `bob ref sync` is **0.3–1 s**
(0.32–0.49 s on the Mac). When the monitor shipped in October the scan took ~8 s at
~350 PDFs; the library grew 2.5× and Nov/Dec bob-cli changes added algorithmic
amplification ([why the scan is slow](#why-the-scan-is-slow)).

**The freeze is plausibly multi-causal, and the full-library scan is the common
amplifier** ([why Highlights freezes](#why-highlights-freezes)).

## Why the scan is slow

*(Root causes, merged and verified.)*

Labels P1–P4 follow the gem report; cld independently found and prototyped P2.

### P2 eager per-PDF whole-vault parent resolution

**Verified in code; highest ROI.** `plan_pdf_sync_v2` eagerly computes
`archive_source_open` for every archived PDF via `parent_notes::resolve_parent`
(`src/native/highlights_ref/sync.rs:826-837`, plus the resolver closure at
`:877-880`). Each call rebuilds the full parent-candidate list:
`resolve_parent` → `parent_candidates(bob_dir)` → `scan_capture_targets` with a
hard-coded **`SnapshotCachePolicy::Writable`** whole-vault `VaultSnapshot` load
(verified, `src/native/capture_targets.rs:256,281`) — walk ~7,900 notes, parse (and
often rewrite) a 7.2 MB `snapshot-facts.json`. I verified gem's key claim: the result
is **only ever read under `signal.reopen`**
(`src/native/highlights_ref/reading_plan.rs:687-690`), so for the 464 archived,
almost-always-terminal refs this is dead work (~164 CPU-s, ~73 MB of cache writes
during a *dry run*, and a false `consulted_parent` dependency that attaches all root
notes to all archived PDFs, inviting spurious coherence invalidation).
`resolve_parent_in` already exists for scan-once reuse (`parent_notes.rs:245,252`).
cld's prototype (a per-`ScanContext` `OnceLock` cache) cut a full dry scan from
**303 → 101 user-CPU-s** with byte-identical JSON; gem's lazy-closure variant
additionally drops the work to zero for non-reopen refs. The per-PDF call dates to
`b1512d64` (2026-10-09); `e7d91c19` (2026-12-01) made each call vault-wide. This is
the macOS disk-write violation's heaviest stack (2.15 GB dirtied on the Mac).
[The parent-resolution diagram](#figure-parent-resolution) contrasts today's eager
whole-vault rebuild for every archived PDF with proposed lazy resolution, which runs
only when a task reopens and reuses candidates cached once per scan.

<div id="figure-parent-resolution">

```mermaid
---
title: "When is parent resolution needed for archived PDFs?"
config:
  layout: dagre
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 130
---
flowchart TD
  subgraph NEXT["Proposed: lazy resolution"]
    direction TB
    QNEW{{"`**Task reopening?**`"}}
    CACHE["`**Resolve parent**<br/>Reuse scan's candidate cache`"]
    NEWUSE["`**Use result**`"]
    SKIP["`**Skip resolution**`"]
    QNEW -.->|Yes| CACHE
    CACHE -.->|Compute when needed| NEWUSE
    QNEW -.->|No| SKIP
  end
  subgraph TODAY["Today: eager resolution"]
    direction TB
    LOAD["`**Resolve parent**<br/>Rebuild whole-vault candidates`"]
    QNOW{{"`**Task reopening?**`"}}
    USE["`**Use result**`"]
    WASTE["`**Unused result**<br/>Work already paid`"]
    LOAD -->|Compute result| QNOW
    QNOW -->|Yes| USE
    QNOW -->|No| WASTE
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class LOAD focus
  class QNOW,QNEW,WASTE decision
  class USE,CACHE,NEWUSE,SKIP outcome
  class QNEW,CACHE,NEWUSE,SKIP proposed
  style TODAY fill:none,stroke:#3B78C2
  style NEXT fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_Resolve archived-PDF parents only when tasks reopen, using candidates cached once per scan; today's eager work is usually unused._

</div>

### P1 redundant full-library SHA-256 passes

**8–10 redundant, mostly single-threaded full-library SHA-256 passes per scan**
(~9.65 GB hashed per writing scan; two passes while holding
`bob_sync.lock`+`scan.lock`). Verified one instance: `complete_comparison_evidence`
(`scan_plan.rs:1205-1222`) unconditionally re-fingerprints **every** previous
evidence key, including paths already fingerprinted in the current pass. Caution for
the planner: its doc comment shows the re-read is partly deliberate (removed/edited
destinations must stay visible), so the fix is de-duplication and stat-fingerprint
change detection, not deletion. Also `assign_tree_owner` is O(N_pdfs × N_files).

### P3 uncached full-PDF parse

Every scan runs `lopdf::Document::load_mem` on all 863 PDFs to read a page-1 marker
(~102 CPU-s); one 19.6 MB PDF (`lib/blogs/netclode.pdf`) alone takes 7.5–11.9 s, a
wall-time floor. No `(dev,ino,size,mtime)` → `(sha256, marker)` cache exists.

### P4 coherence retry amplification

A 60–215 s pass overlaps frequent vault-sync commits and further ⌘S saves, triggering
subset refreshes / full rebuilds (each repeating the P1 passes) and sometimes
`inputs_changed`; `RefTaskIndex::build` runs with `use_cache: false`, re-reading all
vault Markdown several times per scan. gem's git forensics show the user-visible
result: six saves over 8 minutes produced **zero** note updates until 65 s after the
last save (starvation), and a routine save-to-note lag of 35–85 s.

### Wrong granularity

A save changes one PDF + sidecar; the gesture pays for all 863 — and then `bob tick`'s
refs step re-runs a full scan within 15 minutes anyway, because the save changed the
`lib/` fingerprint.

## Why Highlights freezes

*(Ranked; the one real disagreement.)*

No researcher captured a live stack of a freeze, so attribution is mechanism-based:

1. **Resource contention (consensus top cause).** The scan starts 1–2.5 s after the
   save — exactly when Highlights re-renders — then pegs all cores for minutes,
   holds 350–680 MB, streams ~1 GB of PDFs repeatedly, and (P2) rewrites a 7.2 MB
   cache file hundreds of times, on an 8 GB M1 measured 6.1 GB into swap. Repeat
   saves queue back-to-back full scans.
2. **Coordinated marker write → forced save/reload of the open tab (intermittent;
   matches "sometimes").** `-a` sets `ReadingHoldMode::Exempt`, disabling the
   `editor_active` reading hold on precisely the gesture guaranteed to fire while
   reading. When any open PDF needs a marker write (e.g. a pending Obsidian
   `status: next → wip`), bob runs a `.forMerging` coordinated write (10 s/PDF,
   30 s/scan budget): Highlights saves, relinquishes, bob does an oversized critical
   section (double `lopdf` parse, disk re-hashes, note writes inside the accessor),
   then Highlights reloads the tab on its main thread. This is decided behavior
   (`decisions:open-pdf-writes-are-coordinated`) pointed at the wrong trigger.
3. **The AX read at keyDown (disputed).** gem argues `tabsSession.refresh()` fires a
   multi-tab Accessibility tree walk (synchronous IPCs serviced on Highlights' main
   run loop) at the exact millisecond Highlights executes `saveDocument:`; cld deems
   the reader bounded (0.4 s messaging timeout, depth ≤ 3) and unlikely. Unresolvable
   without on-Mac sampling — but moot if the fix defers/narrows the AX read, which is
   cheap ([recommended default below](#open-questions-with-recommended-defaults)).
4. **Highlights' own native save** of a large annotated PDF hitches at the key with
   bob idle; bob cannot remove this component.

[The coordinated-write diagram](#figure-coordinated-write) shows the handoff order when
an open PDF needs a marker write: Highlights saves and relinquishes it, bob finishes its
accessor, then Highlights reloads the tab.

<div id="figure-coordinated-write">

```mermaid
---
title: "What happens during an open-PDF marker write?"
---
sequenceDiagram
  autonumber
  participant H as Highlights
  participant B as bob scan
  Note over H,B: Current save scan uses -a -w<br/>Reading hold is bypassed
  opt Open PDF needs a marker write
    B->>H: Request coordinated write
    H->>H: Save open PDF
    H-->>B: Relinquish file
    activate B
    Note over B: Inside coordinated accessor:<br/>double PDF parse, disk re-hashes,<br/>and note writes
    B-->>H: Complete coordinated write
    deactivate B
    H->>H: Reload tab on main thread
  end
```

_Coordinated marker writes force a save and reload; this is a plausible intermittent freeze mechanism, not a captured freeze trace._

</div>

Warning the planner must respect (gem): **fixing scan speed alone makes freeze cause 2
worse** — coordinated reloads would fire ~1 s after ⌘S instead of a minute later. The
gesture's write semantics must change together with its scope.

## Recommended fix

*(Merged design.)*

### Phase 1 scopes the save gesture

*Scope the ⌘S gesture — bob-cli + bob-mac-capture, one plan.*

**bob-cli: targeted selection for `bob ref scan`.** Add a repeatable PDF selector
(recommended default spelling: `-p`/`--pdf <PATH>`; `-p` appears free on `scan`, but
`ref sync` uses `-p` for `--prefer` — if the plan values sibling consistency, pick
`-o/--only`; per `cli_rules.md` every public long option needs a short alias, options
sorted alphabetically). Semantics when operands are present:

- Canonicalize paths in bob (today `required_path` only expands `~`); reject paths
  outside `lib/` with a clear error.
- Plan, capture evidence, lock-validate, and write **only** the named PDFs plus their
  companions (sidecar, assets, ref note, reading-task files). Never hash the other 862
  PDFs or walk unrelated notes beyond what task resolution genuinely needs.
- Skip the pre-scan hook and global `xlib/` intake; do not overwrite global
  `intake_status` for a lib-only targeted run.
- Keep everything else identical: `bob_sync.lock` → `scan.lock` order, coherence
  revalidation (scoped), holds, receipt, Darwin `scan-finished` notification, schema-1
  JSON envelope plus one **additive** `scope` field so clients and receipts distinguish
  a targeted run from a full sweep. Additive only → no `!` marker, rides the daily
  release train untouched (`decisions:bob-cli-releases-ride-a-daily-train`).

**Why extend `scan` rather than call `bob ref sync`** (unanimous): `sync` has no JSON
envelope, no receipt, no Darwin notification, no `-a`/`-n`, no lock lifecycle (verified:
`run_sync` takes no locks), and a second decode path in Mac Capture would violate
`decisions:mac-capture-is-a-thin-client`. Reuse the single-PDF planner
(`plan_single_pdf_sync`) under the scan protocol rather than inventing a third path.

**bob-mac-capture: origin-aware argv and path carry-through.**

- Carry `documentPath` (already resolved via AX, currently discarded) through
  `onScan` → `requestScan(origin:pdf:)` → the fetcher; coalesce queued saves **by path
  set**, not "one more full scan".
- Highlights-save argv: `bob ref scan -n -w -f json -p <abs-path>` — **no `-a`**.
  Panel ⌘S stays `bob ref scan -a -w -f json`; the 15-minute tick stays
  `bob ref scan -w`. Gate the new argv on CLI support (the existing
  `attendedFlagKnownUnsupported` pattern) so an older bob falls back cleanly.
- Add a **flush on Highlights deactivate**: when a targeted scan reports an
  `editor_active` hold, remember the path(s) and rerun one targeted scan when
  Highlights deactivates (the monitor already observes
  `NSWorkspace.didDeactivateApplicationNotification`).
- Unknown AX path: **skip the scan** (recommended default; tick converges within
  15 min) instead of today's permissive full scan. If freshness is preferred, run the
  fallback full scan at `.utility` QoS.
- Stop calling `tabsSession.refresh()` at keyDown; resolve the saved path after the
  settle window (and/or primarily from the FSEvents `VaultChangeBatch` paths, with a
  narrow focused-window AX fallback). This removes
  [freeze-cause 3](#why-highlights-freezes) by construction.
- Housekeeping: shrink `scanTimeout` for targeted scans (300 s is a hook-era fossil),
  fix the `SettingsView`/`docs/refs.md` copy that hard-codes the old command, and
  remember the macOS-only CI gate (`scripts/dev/macos-ci-check` / exact-SHA Actions
  run) for any Swift change.

**Why drop `-a` but keep `-w` (resolving the swarm's three-way split).** I verified the
two constraints that decide this:

- A scan **without `-w`** fails per-PDF with `needs_write_pdfs` when a marker write is
  needed (`sync.rs:562-576`, `:1010-1019`) — so grk's "just drop `-w`" is not clean
  today without new bob-cli semantics.
- With `-w` but without `-a`, a needed marker write while reading produces a clean
  `editor_active` **hold of the entire per-PDF sync** — note import included
  (`marker_write.rs:452-458`). cld's "keep `-a -w`" avoids that lag but re-arms the
  coordinated save/reload freeze on exactly the pending-status case.

[The hold-and-flush diagram](#figure-hold-and-flush) traces the proposed branch: a
marker write needed while reading holds the whole per-PDF sync, note import included,
until Highlights deactivates and triggers a targeted retry.

<div id="figure-hold-and-flush">

```mermaid
---
title: "When does the proposed save scan defer note import?"
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 20
    wrappingWidth: 220
---
flowchart TD
  SCAN["`**Proposed save scan**<br/>Saved PDF; -w, no -a`"]
  NEED{{"`**Marker write while reading?**`"}}
  IMPORT["`**Import note**<br/>No marker-write hold`"]
  HOLD["`**editor_active hold**<br/>Entire PDF sync; note import too`"]
  PATHS["`**Remember held paths**<br/>Wait for Highlights deactivate`"]
  RETRY["`**Retry targeted scan**<br/>Remembered paths`"]
  SCAN -.->|Proposed check| NEED
  NEED -.->|No| IMPORT
  NEED -.->|Yes| HOLD
  HOLD -.->|Record paths| PATHS
  PATHS -.->|Highlights deactivates| RETRY
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class SCAN,PATHS focus
  class NEED,HOLD decision
  class IMPORT,RETRY outcome
  class SCAN,NEED,IMPORT,HOLD,PATHS,RETRY proposed
```

_The proposed reading hold defers note import too; leaving Highlights triggers a targeted retry, with tick as the backstop._

</div>

Dropping `-a`, keeping `-w`, and flushing held paths on deactivate (gem's "simpler v1")
is the only variant that is freeze-free *and* clean under today's hold machinery. The
cost: the minority of saves with a pending Obsidian→PDF status change defer the whole
import until the user leaves Highlights (seconds-to-minutes; tick is the backstop).
If that lag proves annoying, the follow-up is gem's **note-first split** in bob-cli:
under an `editor_active` hold, still import sidecar highlights into the note while
preserving the old marker hashes honestly, and defer only the PDF write. File that as
a candidate [Phase 3](#phase-3-adds-polish-and-hardening) item, not a Phase 1 blocker.

**Phase 1 also ships the [P2](#p2-eager-per-pdf-whole-vault-parent-resolution) fix**
(small, prototype-verified): cache parent candidates once per `ScanContext`
(`OnceLock`, using the existing `resolve_parent_in`), make `archive_source_open` a lazy
closure evaluated only under `signal.reopen`, and use a read-only snapshot-cache policy
during planning. Expected: ~3× less CPU, ~5× less sys, 40% less RSS on every remaining
full scan (tick, panel, fallback), and the end of the dry-run cache-write storm the
Mac's OS flagged. Add an N-vs-4N scaling-guard test in the spirit of
`decisions:capture-keystrokes-have-latency-budgets` so a per-PDF vault-wide load cannot
creep back.

Expected Phase 1 result for ⌘S: ~1–2.5 s settle wait + **~0.5–1.5 s** of bob work on
one PDF (extrapolated from measured 0.3–1 s single-PDF syncs; not yet measured as a
scan), replacing a 1.5–4-minute all-core scan, with no coordinated reload while
reading.

### Phase 2 improves full-scan performance

*Separate plan; benefits tick and panel ⌘S.*

[P1](#p1-redundant-full-library-sha-256-passes) (consolidate hash passes;
stat-fingerprint `(dev,ino,size,mtime_ns)` change detection with a racy-mtime window,
hashing only on metadata change or actual mutation; fix `complete_comparison_evidence`
duplication while preserving its removed-destination semantics; fix
`assign_tree_owner`; narrow the lock-window revalidation so `bob_sync.lock` holds drop
from ~10 s to milliseconds), [P3](#p3-uncached-full-pdf-parse) (persistent
`pdf-marker-facts` cache so unchanged PDFs skip `lopdf` and hashing),
[P4](#p4-coherence-retry-amplification) (`RefTaskIndex` caching / `build_read_only`
during unlocked planning). Target: full scan ~85–215 s → low seconds warm. Overlaps
open bead `bob-cli-ne` (incremental scan); Phase 2's plan should resolve against it
rather than duplicate it.

### Phase 3 adds polish and hardening

*File as beads; pick up opportunistically.*

- Shrink the `NSFileCoordinator` critical section: parse the PDF once, hash serialized
  bytes in memory, release the coordinator right after the atomic rename, move asset
  and note writes outside the accessor (preserves
  `decisions:open-pdf-writes-are-coordinated` ordering).
- `.utility` QoS for GUI-launched *full* scans (one line; targeted scans stay default).
- Refresh the tick's refs fingerprint after a successful writing scan so tick doesn't
  immediately re-scan a library ⌘S just synced.
- Audit `vault_cache`'s "leftover forces a rewrite" ping-pong (`needs_persist`).
- Note-first deferral split ([above](#phase-1-scopes-the-save-gesture)), if held-save
  lag annoys in practice.
- Skip Mac Capture's full post-scan `bob ref list` refresh when a targeted scan
  changed nothing.

## Rejected alternatives

| Option | Why rejected |
| --- | --- |
| Remote-work CLI flag (the request's hypothesis) | No remote work exists on this path since 2026-10-18; `-n/--no-hooks` already covers the hook seam; the measured cost is local planning. Unanimous reject. |
| Switch the keymap to `bob ref sync <pdf>` | No JSON envelope/receipt/notification, no locks (races vault-sync/tick), different hold rules; adds a second Mac decode contract. |
| Only fix scan performance (P1–P4), keep full `-a -w` on ⌘S | Leaves the coordinated-reload freeze and makes it fire sooner; gesture still scales with the library. |
| Only drop `-w` on the save path | Verified: pending marker changes then *error* (`needs_write_pdfs`) rather than hold; needs new semantics to be clean. |
| Keep `-a` on the targeted scan | Preserves the forced save/reload of the tab the user just saved whenever a status change is pending — one of the two credible freeze causes. |
| Turn off "Scan after ⌘S" | Valid *stopgap today* (tick converges within 15 min) and a useful A/B diagnostic, but loses save-to-note immediacy; not a design. |

## Open questions with recommended defaults

1. **Selector spelling** — default: repeatable `-p/--pdf` on `scan`; if the plan
   weights the `ref sync -p/--prefer` collision, use `-o/--only`. (Positional operands
   are grk's alternative; `cli_rules.md` expresses no positional preference, so prefer
   the explicit option.)
2. **⌘S argv** — default: `-n -w -f json -p <path>`, no `-a`, plus deactivate flush.
3. **Unknown AX path** — default: skip the scan (tick backstops); do not full-scan at
   default QoS.
4. **Saved PDF under `xlib/`** — default: fall back to today's full scan (rare;
   preserves ingest-at-birth leftover handling). Targeted xlib intake is a later nicety.
5. **AX-read freeze attribution (disputed)** — default: don't settle the dispute;
   defer/narrow the AX read in Phase 1 and optionally confirm with
   `spindump Highlights` during a repro before/after.
6. **Mac env sanity** — default: run `bob ref doctor` on the Mac once before coding to
   rule out a stray `BOB_HIGHLIGHTS_PRE_SCAN_HOOK` env override (cheap; receipts
   already say `hook: none`).
7. **Phase 2 scoping** — default: separate plan, reconciled with bead `bob-cli-ne`;
   P2 alone ships in Phase 1.
8. **Note-first split** — default: defer to Phase 3 unless held-save lag is reported
   after Phase 1.

## Governing decisions and constraints

- `decisions:mac-capture-is-a-thin-client` — semantics stay in bob (new scan scope);
  the app only forwards a path it already reads and decodes the same envelope.
- `decisions:open-pdf-writes-are-coordinated` — preserved untouched; the fix changes
  *when* coordinated writes fire (attended/explicit and idle flushes), never bypasses
  `.forMerging`, fresh-byte rechecks, or holds.
- `decisions:references-are-ingested-at-birth` — intake stays per-host
  (`--intake-only` timers on athena/apollo); the Mac's full scan remains the scheduled
  annotation backstop; ⌘S becomes a scoped fast path, not a second full-scan trigger.
- `decisions:capture-keystrokes-have-latency-budgets` — precedent for "nothing a
  gesture triggers scales with the vault"; the P2 fix should carry a scaling guard.
- `decisions:bob-cli-releases-ride-a-daily-train` — additive CLI option and envelope
  field; no version/CHANGELOG edits; no `!` needed.
- `sase/memory/cli_rules.md` — short alias for any new long option; alphabetical
  option order; excellent help.
- `sase/memory/docs.md` must be read before the docs changes
  (`docs/highlights-ref-sync.md`, generated clap help; bob-mac-capture `docs/refs.md`,
  `docs/keyboard.md`); bob-mac-capture changes must watch the exact-SHA macOS CI run.

## Verification plan for the implementation

1. bob-cli: unit/integration tests for targeted scan (single/multi PDF, out-of-lib
   rejection, lock contention, envelope `scope` field, hold-and-flush round trip);
   P2 tests (candidates computed once; `consulted_parent` false for unchanged archived
   refs; byte-identical scan JSON vs baseline — cld's prototype already demonstrated
   this); file-access check that a targeted scan never reads unrelated PDF bytes.
2. bob-mac-capture: tests for path carry-through, path-set coalescing, no-AX-at-keyDown,
   skip-on-unknown-path, deactivate flush, old-CLI fallback; green exact-SHA macOS CI.
3. On-Mac acceptance: save a library PDF — highlight lands in the note in ~2–4 s total
   with no freeze; save with a pending `status_sync` — hold reported, marker converges
   on deactivate/tick; A/B the old toggle to confirm freeze disappearance; optional
   `spindump` during any residual stall.
4. Re-measure the full scan after P2 on the Mac (expect ~3× CPU reduction) and record
   p50/p95 for save-to-note latency.

## Provenance

Lead-researcher consolidation of five independent reports (`__cdx`, `__cld`, `__grk`,
`__mus`, `__gem`, all in this directory) plus the lead's own code verification on
bob-cli `d2c2d053`/`9645fe88` (2026-12-07). Companion repos inspected by the swarm:
bob-mac-capture `c688111e`, chezmoi `0943f0aa`.

- `__cdx` (Codex): source-trace of the full pipeline, synthetic-vault scaling
  benchmarks, strace network trace, Apple API documentation, product-contract rigor
  (coalescing by identity, honest receipts, unknown-scope rules).
- `__cld` (Claude): deepest performance forensics — P2 root cause with a working
  prototype (303→101 user-s, byte-identical output), Mac swap/diag evidence, QoS and
  tick-redundancy recommendations, option matrix.
- `__grk` (Grok): cleanest gesture-split framing (save vs panel vs tick), chezmoi/
  systemd evidence for hook retirement, argv-per-origin design, Mermaid pipeline
  diagrams (kept with its report in this directory).
- `__mus` (Mistral): live-vault full-scan measurement, lock-serialization nuance (the
  only true remote-adjacent cost), release-train/docs checklist.
- `__gem` (Gemini): widest root-cause net — P1 hash-pass table, P2 lazy-evaluation
  insight, P3 `netclode.pdf` floor, P4 starvation forensics from vault git history,
  freeze mechanisms F1–F3, coordinator-critical-section analysis.
- Lead verification (this report): confirmed in bob-cli source the P2 call sites and
  reopen-only consumption, the Writable cache policy, the whole-PDF `editor_active`
  hold (`marker_write.rs:452`), the `needs_write_pdfs` refusal without `-w`, the
  unconditional re-fingerprint in `complete_comparison_evidence`, and the absence of
  any PDF operand on `scan`; read the decisions roster and `cli_rules.md`.
