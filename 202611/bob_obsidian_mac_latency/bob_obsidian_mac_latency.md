# Why Bob Feels Slow in Obsidian on the MacBook — Consolidated Findings

> **Research query:** Bob operations in Obsidian have been running particularly slowly
> on my MacBook lately. How can I speed them up, and which optimizations, ranked,
> should I consider making?

![Infographic: three stacking costs behind slow Bob operations on the 8 GB M1 MacBook (memory pressure, renderer overload, repeated scans and lock waits) and the report's ranked priorities, from start-today fixes to structural improvements](bob_obsidian_mac_latency_infographic.png)

## Bottom line

Bob operations in Obsidian are slow because **three costs stack**, and all three grew
during October–November 2026:

1. **The 8 GB M1 MacBook is in [sustained memory pressure](#memory-pressure-multiplies-everything).** 4.4–4.6 GB of its 5.1 GB
   swap is in use, the compressor holds ~2.3–2.7 GB, the machine has performed over a
   billion page decompressions, and the SSD served ~4.2 TB of reads in under four days
   of uptime. Every other number in this report is inflated by page-ins before any Bob
   logic runs.
2. **The Obsidian renderer is [overloaded](#the-renderer-runs-seven-overlapping-indexes-plus-17-mb-of-bob-js).** The deployed Bob plugins grew roughly 8×
   in two months to ~17.4 MB of JavaScript (ledger-tools alone 8.1 MB), registering
   ~86 CodeMirror ViewPlugins, 32 Markdown post-processors, and 100+ vault/metadata
   listeners — next to four third-party full-vault indexers (Dataview, Tasks,
   Metadata Menu, Linter), an open all-properties/backlinks/outgoing/tags sidebar,
   and **zero index exclusions** on a vault that grew to ~7.5 k notes / ~10–11 k files
   where **67% of all `#task` lines sit in `done/` archives**.
3. **Every scanning `bob` subprocess [re-reads the whole vault](#full-vault-subprocess-scans-with-fan-out-and-one-contended-lock) — often 2–3× per
   invocation — and several clients spawn them concurrently.** Scanning commands cost
   0.25–1.5 s each on the Mac (spawn itself is only 6–15 ms); one 90-second active
   sample saw **47 `bob` processes** start; a 15-second `vault-sync` LaunchAgent holds
   `bob_sync.lock` across its whole git cycle including network `ls-remote`; and
   15 of the 45 retained `task-reconcile` runs hit lock contention, with 211 s of
   logged backoff and a worst case of **76.7 s** for one reconcile.

Correspondingly, the fixes rank: free memory and cut the indexing surface today
(no code), then land three [verified](#what-the-lead-verified-independently) surgical
fixes (the `DATE=gdate` subprocess storm, the global `MutationObserver`, the ungated
Gmail refresh), then the structural bob-cli work (scan deduplication, a shared
incremental vault cache, a smaller lock window).
[The full ranked list](#ranked-optimizations) is at the end.

## Consolidated diagnosis

### Memory pressure multiplies everything

The machine is a MacBookPro17,1 (Apple M1, 8 GB soldered RAM, macOS 26.5), measured
on battery with load averages ~4. Consistent across all probes: swap 4.4–4.6 GB used,
compressor ~2.3–2.7 GB, ~70–190 MB truly free, 1.07 B decompressions, ~640 GB swapped
in since boot. Reports disagreed on per-process numbers (Chrome "~5.1 GB" vs
"~550 MB") only because one measured `footprint` and another RSS; RSS badly
understates cost once pages are compressed. The big tenants: Chrome (~18 processes),
the Obsidian renderer (1.4–1.8 GB footprint, of which only ~300 MB resident — so Bob
gestures pay page-ins first), **Hammerspoon at 786 MB** (dominated by
CoreAnimation/IOSurface — a likely canvas/layer leak in the ping/keycast/recorder
overlays, with a 2-second ping timer), Wispr Flow (~500 MB, a third Electron runtime),
and kitty. One quiet-interval probe (cdx) found no current runaway loop and 37%
"memory free" by `memory_pressure`'s accounting — used swap is historical, not proof
of present pressure — which is why relief is ranked as a cheap A/B experiment rather
than a proven root cause.

### The renderer runs seven overlapping indexes plus 17 MB of Bob JS

The vault is ~7.5 k markdown notes (~7,066 Obsidian-visible), ~10–11 k files
(1,485 PDFs; `old_lib/` ~1.4 GB; `_generated/` 1,131 generated notes; 12 `.base`
files), with a `.git` of ~2.3 GB / ~31 packs. **No `userIgnoreFilters`**; Dataview
excludes only `_conflicts`; Tasks' `globalQuery` excludes only `_conflicts`; Metadata
Menu excludes nothing and indexes inline fields vault-wide with auto-calculation and
every UI overlay on. Of ~6.0 k `#task` lines, ~4.1 k (67%) are archived in `done/`;
only ~600 are open. Monster notes exist (one 738 KB / 49 k-line mail note).

On top of that corpus: Obsidian core indexes (metadata, backlinks, outgoing, tags,
properties — with the **all-properties pane open**, the pane associated with
multi-hundred-ms `getAllPropertyInfos()` stalls on large vaults), Dataview on a 2.5 s
refresh with Live-Preview pretty inline fields, Tasks with autosuggest at
`minMatch: 0`, Metadata Menu, Linter on save, and the Bob plugins: 8× bundle growth
in two months (2.1 MB → 16.6 MB for the six largest; 847 bob-plugins commits in
November), ~86 ViewPlugins (13+ doing full-document scans without `visibleRanges`,
10+ rebuilding decorations on every cursor move), 32 post-processors, 100+ listeners,
a 136-publish startup storm in the relation index, 25+ synchronous `config.yml`
reads, and serial full-vault `cachedRead` loops in some dependency-edit gestures. The
renamed `bob-copy-chips` plugin is **still deployed and enabled** next to its
replacement `bob-chips`, duplicating editor extensions and processors (`bob plugins
sync` has no retirement step). Obsidian startup is ~2.7 s (773 ms community plugins)
— real but secondary to runtime costs.

### Full-vault subprocess scans with fan-out and one contended lock

Spawn is cheap (6–15 ms; the daily-train binary is native arm64). The cost is scans:
every scanning command enumerates, reads, and parses ~6–7 k files per call, with no
persistent cache and frequent repeat reads *within* one invocation (`ref list` ~3.3×,
`props show` 3×, `gmail list -a` ~2.4×, `plan` and `projects list` 2×). Mac wall
times: `plan` ~0.6 s, `walks` ~0.5 s, `stats` ~0.3 s, `ref list` ~0.7 s,
`task reconcile --dry-run` ~3.8 s. A stat-only walk of the vault costs 68–99 ms — the
floor an incremental cache could approach.

These scans arrive in bursts. One note save fans out to several independent clients:

```mermaid
---
title: "What runs after one note save on the Mac?"
accTitle: "Per-save process fan-out"
accDescr: "A single Obsidian save triggers bob subprocesses from Obsidian plugins, Bob Mac Capture, Hammerspoon, and the vault-sync LaunchAgent; the red ones re-read the whole vault."
config:
  flowchart:
    rankSpacing: 30
    nodeSpacing: 10
    wrappingWidth: 230
---
flowchart LR
  SAVE["`**One note save**<br/>in Obsidian`"]
  MAIL["`**Obsidian: gmail list -a**<br/>whole vault, then redraws<br/>every editor twice`"]
  STRIP["`**Obsidian: stats, periods**<br/>whole vault, if strip<br/>visible and 30 s stale`"]
  CAPW["`**Mac Capture: walks**<br/>whole vault, 10 s<br/>debounce while hidden`"]
  CAPA["`**Mac Capture: agenda**<br/>686 notes`"]
  POM["`**Hammerspoon: pomodoro**<br/>daily note only`"]
  SYNC["`**launchd: vault-sync**<br/>git commit, push`"]
  SAVE -->|"resolved"| MAIL
  SAVE -->|"changed"| STRIP
  SAVE -->|"FSEvents"| CAPW
  SAVE -->|"FSEvents"| CAPA
  SAVE -->|"FSEvents"| POM
  SAVE -->|"15 s tick"| SYNC
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class SAVE focus
  class MAIL,STRIP,CAPW risk
  class CAPA,POM,SYNC muted
```

*Figure 1 (carried over from the cld report; re-rendered at 632.7 × 798 px, fit
100%). One save triggers four independent clients; arrows mean "triggers", and
"resolved"/"changed" are Obsidian metadataCache events. Red nodes are `bob` processes
that each re-read ~6–7 k notes. The gated triggers (visible strip, hidden-panel
debounce) fire less often than every save.*

Background maintenance adds contention windows. The 15-second `vault-sync`
LaunchAgent holds `bob_sync.lock` for its whole cycle (0.8–0.9 s when healthy; longer
during the DNS failures observed the same morning) — live writers wait 3 s typically,
and tick's reconcile up to 120 s with jittered backoff (ceilings 2→30 s), which is
how a contended reconcile reached 76.7 s. Recent tick passes spent 33–190 s per pass,
including a 171-second reference scan that reported **no changes**. The vault took
285 commits across hosts in 24 hours. Important nuances from cdx: `bob tick` already
runs children sequentially without holding one lock across the pass; the reference
scan already avoids the shared lock on a no-work pass (its 171 s is CPU/I/O
competition, not lock hold); and reconciliation acquires its lock **before** scanning
— which is exactly the window to shrink. macOS also adds taxes Linux never pays:
`.forMerging` file coordination on every coordinated write
(`file_coordination.rs`, per `decisions:open-pdf-writes-are-coordinated`), slower
APFS syscalls, and Spotlight unless excluded.
[The lock-contention sequence diagram](#figure-lock-contention) shows the order in
which an overlapping reconcile waits: sync holds `bob_sync.lock` through its git cycle,
so reconcile backs off before acquiring the lock and scanning.

<div id="figure-lock-contention">

```mermaid
---
title: "How can vault sync delay reconciliation?"
config:
  sequence:
    actorMargin: 25
    noteMargin: 8
    messageMargin: 25
    diagramMarginX: 8
---
sequenceDiagram
  autonumber
  participant S as Vault sync
  participant L as Shared lock
  participant R as Reconcile
  S->>L: Acquire bob_sync.lock
  L-->>S: Acquired
  Note over S,L: Held across the git cycle,<br/>including network ls-remote
  R->>L: Try to acquire during sync
  L-->>R: Busy
  Note over R: Jittered retries<br/>Ceilings: 2–30 s<br/>Wait budget: up to 120 s
  S->>L: Release after git cycle
  R->>L: Retry
  L-->>R: Acquired
  R->>R: Scan while holding lock
```

_When sync holds the shared lock, reconcile backs off; after acquiring it, reconcile scans under the lock. Illustrative overlap, not scaled timing._

</div>

### What measurement ruled out

- **Process spawn overhead** — 6–15 ms; no daemon is justified by spawn alone
  (consistent with `decisions:mac-capture-is-a-thin-client`'s reopen clause, which
  keys on measured latency: today the problem is *scan*, not spawn).
- **Build profile** — A/B of `local-install` vs the published release binary showed
  ≤0.08 s differences. Binary strip/LTO is at best a minor macOS spawn nicety.
- **Plugin minification** — comments are ~9% of bytes and all bundles compile in
  ~0.4 s cold; this is a startup/heap item only, not a gesture item.
- **Disk space** (76 GB free), **capture-parse** (~0.1 s), **the 3-second tmux
  pomodoro poll** (~1.6% of a core), and **iCloud placement** (`~/bob` is not under
  Desktop/Documents) — all fine.
- **Obsidian Sync** stays off; git sync is the only engine.

## What the lead verified independently

Because several high-impact findings appeared in only one report, the lead re-checked
each against source before ranking. All verified:

- **`DATE=gdate` subprocess storm** (gem only): `src/native/env.rs:483-496` falls
  through to `date_command_datetime()` — an external process spawn — whenever `DATE`
  is set to a non-datetime value, and `configured_timezone()` re-reads and re-parses
  `config.yml` on every call. `src/native/projects/scan.rs:139` calls
  `current_datetime()` inside per-project parsing, so one `bob projects list` spawns
  `gdate` ~210 times. `chezmoi` really exports `DATE="gdate"` on macOS
  (`home/dot_profile:141`, `home/dot_hammerspoon/init.lua:711`). Measured effect:
  770 ms → 350 ms on Linux just from clearing `DATE`; larger on macOS where each
  spawn pays `posix_spawn` + dyld + Gatekeeper.
- **Global `MutationObserver`** (gem only):
  `bob-ledger-tools/src/240wg-plugin-cabinet-absorb-editor.js` observes
  `document.documentElement` with `{childList: true, subtree: true}`, runs a full-DOM
  `querySelector(".document-search-container, .cm-panel.cm-search")` on every
  mutation batch anywhere in Obsidian, and is never disconnected once armed. Added
  Nov 28 — squarely inside the "lately" window.
- **Ungated Gmail archive-receipt refresh** (cld only):
  `bob-ledger-tools/src/271e-plugin-mail-link-marks.js` subscribes to
  `metadataCache.on("resolved")` with **no relevance filter** (its `changed` sibling
  has one) and to `workspace.on("active-leaf-change")` with reason `"activation"`,
  which the scheduler treats as explicit → **0 ms delay**. The refresh runs
  `bob gmail list -a -f json` — a whole-vault scan (~14 k file opens, 0.3–0.8 s on the
  Mac) — then editors redraw. Obsidian fires `resolved` after every file modification,
  so this fires on every save and every note switch. Shipped Nov 13.
- **Duplicate scans inside one command** (cdx + gem):
  `plan_budget/mod.rs` `count_lanes()` runs two independent full-vault task queries
  (NEXT, PENDING); `props/cli.rs:489` unconditionally runs `RecordContext::discover`
  and then `contract::Context::load` does `VaultSnapshot::load` + `scan_capture_targets`
  again (3× scans, 18,882 opens, ~1.45 s to inspect one file).
- **Lock-first vault sync** (grk + gem): `vault_sync.rs` `run_cycle()` acquires the
  lock before everything, including `git ls-remote` over the network (~0.8–0.9 s per
  successful cycle, worse on Wi-Fi or DNS failure), every 15 seconds via LaunchAgent.
- **The in-tree 89× cache precedent** (gem): `log_history/scan.rs` keys per-note work
  by `(mtime_ns, size)` in XDG cache, taking `bob logs list` from 6,234 ms cold to
  70 ms warm. No other scanning command has such a cache.
- **Conflict resolved — `_generated/` is scanned by the task engine.** mus stated
  Bob's walkers skip `_generated` via `ALWAYS_EXCLUDED_NOTE_DIRECTORY_NAMES`; gem's
  strace showed `bob plan` opening 2,382 `_generated/` files. The lead read
  `dataview/tasks/index.rs`: `collect_markdown_paths()` skips **only** dot-directories
  and `_conflicts` and does not use the shared exclusion helper. gem is right; the
  task index (plan, walks, freshness, ready) reads `_generated/`, `_templates/`,
  `done/`, `lib/`, and all past-year notes on every run.

## Measure before the code-level work

*Time needed: 10 minutes.*

The [renderer-side attributions](#the-renderer-runs-seven-overlapping-indexes-plus-17-mb-of-bob-js)
above are code-read-based; no researcher captured a DevTools profile of a slow gesture
(cdx's quiet-interval probe explicitly showed no *current* runaway loop). Before plugin
refactors: open DevTools → Performance, record `]s` ×3, one Ctrl+Enter close, and a
typed sentence in the daily note; read self-time by plugin URL and Long Tasks >50 ms.
Repeat once with Metadata Menu + `bob-copy-chips` disabled, and once in Restricted
Mode to split Bob plugins from third-party indexers. Watch Activity Monitor's Memory
Pressure graph (pressure and swap *rate*, not used swap) before/after the
[memory steps below](#ranked-optimizations). Turn on Tasks' `recordTimings` for one
session. For acceptance, compare the same gestures before/after with medians and p95,
separating first-use from steady-state.

## Ranked optimizations

Ranked by expected felt improvement ÷ effort, with confidence. Items 1–5 are
no-code/minutes; 6–9 are small verified code or config changes; 10–14 are structural;
15 is conditional. Re-order below item 9 if the
[DevTools trace](#measure-before-the-code-level-work) fingers a different dominant
cost.

1. **Relieve memory pressure today (no code, minutes, high confidence).** Restart
   Hammerspoon (786 MB, likely leaking CoreAnimation/IOSurface layers — then hunt the
   leak and slow its 2 s ping to ≥10 s), trim or quit Chrome, quit Wispr Flow when
   not dictating, restart Obsidian daily until its heap shrinks, and run Bob-heavy
   sessions plugged in. On a machine with 4.5 GB swapped, this speeds up every
   gesture at once. If swap stays >1 GB with only Obsidian + Capture running, the
   items below matter all the more.
2. **Remove the stale `bob-copy-chips` plugin (minutes, high confidence).** Disable
   it, delete `~/bob/.obsidian/plugins/bob-copy-chips/`, and teach `bob plugins sync`
   a retirement step for renamed/removed plugins so this cannot silently recur. It
   currently duplicates `bob-chips`' editor extensions and processors on every
   transaction.
3. **Exclude cold trees from every indexer (today, high confidence).** Set
   `userIgnoreFilters` (`old_lib/`, `_generated/`, `_meta/migration/`, `done/`,
   `ref_history/` — verify no needed wikilinks first), and mirror the list in
   Dataview `excludedFolders`, Tasks `globalQuery`, and Metadata Menu
   `fileIndexingExcludedFolders` (they do **not** inherit core exclusions). This
   drops ~67% of indexed tasks (the `done/` archives) and over a thousand generated
   notes from four engines at once. Quarantine or split the monster notes (the
   738 KB mail note above all). Add `~/bob/.git` (and `old_lib/`) to Spotlight's
   privacy list. Aligns with `bob task archive` owning `done/`.
4. **Tame third-party indexer settings (today, medium-high confidence).** Disable
   Metadata Menu for a day (no Bob plugin uses it; if a fileClass workflow needs it,
   turn off auto-calculation and the explorer/backlinks/search/properties overlays).
   Dataview: `prettyRenderInlineFieldsInLivePreview: false`, raise `refreshInterval`
   to ≥30 s, DataviewJS off unless the few fences need it. Tasks: autosuggest off or
   `minMatch: 2` (keep the plugin — Bob depends on its cache). Linter: `lintOnSave`
   off (Bob writers save constantly; only one rule is enabled). Close the
   all-properties, backlinks, outgoing-links, and tag sidebars (the all-properties
   pane is the one tied to `getAllPropertyInfos()` renderer stalls on large vaults);
   disable unused core plugins (Publish, Canvas, Graph-with-orphans, stray `.base`
   tabs).
5. **Git housekeeping for the vault (minutes, small-but-real).** `git repack -ad` /
   `gc` (29–31 packs, thousands of loose objects, leftover `tmp_obj_*` garbage), then
   `core.fsmonitor true`, `core.untrackedCache true`, and a commit-graph. Shaves
   every 15-second sync cycle and tick step on APFS.
6. **Fix the `DATE=gdate` subprocess storm in bob-cli (~20 LOC, verified, very high
   Mac impact).** Treat bare command values `date`/`gdate` as "live clock" and skip
   the subprocess; cache `configured_timezone()` in a `OnceLock`; hoist
   `current_datetime()` out of `parse_project()`. Optionally strip `DATE` from the
   env the plugins pass to spawned `bob`. Eliminates ~210 process spawns + 210 YAML
   parses per `bob projects list` (measured 2× faster on Linux; more on macOS where
   each spawn pays Gatekeeper). Ships via the daily train
   (`decisions:bob-cli-releases-ride-a-daily-train`).
7. **Gate the Gmail archive-receipt refresh (small plugin change, verified, high
   confidence).** Apply the existing `mailArchiveReceiptRelevantFile` filter to the
   `resolved` subscription (or drop it), give `active-leaf-change` a TTL instead of
   the explicit 0 ms path, stop bypassing the 60 s freshness gate via the `api`
   reason, and collapse the two editor redraw rounds. Removes a whole-vault
   `bob gmail list -a` (0.3–0.8 s) plus all-editor redraws from **every save and
   every note switch**. Landed Nov 13 — inside the "lately" window; no decision
   governs this cadence.
8. **Replace the global `documentElement` MutationObserver (small plugin change,
   verified, high confidence).** Scope the Find-panel watcher in `240wg` to the
   claimed views' leaf containers, inspect the mutation records instead of running a
   full-DOM `querySelector` per batch, debounce via rAF, and disconnect on teardown.
   Audit the five sibling observers for scope. Removes synchronous DOM-wide work from
   every mutation anywhere in Obsidian (added Nov 28). Preserves
   `decisions:cabinets-absorb-catalogs-at-render-time`.
9. **Slow and de-scope the vault-sync LaunchAgent (config + small code, high
   confidence for lock contention).** Raise `StartInterval` from 15 s to 60–120 s (or
   replace with an FSEvents-driven watcher like Linux's `inotifywait` unit) — change
   it in chezmoi, the source of truth. In `vault_sync.rs`, run the read-only
   pre-check (`git status`, `ls-remote`) *before* taking `bob_sync.lock` and acquire
   it only when there is work (re-verify under the lock); add SSH
   `ControlMaster`/`ControlPersist` for GitHub. Cost: cross-host propagation lag
   grows to ~1–2 min; capture still writes locally immediately.
10. **Deduplicate scans inside each bob command (1–2 days, verified sites, high
    confidence).** `plan`: evaluate NEXT and PENDING against one `RichTaskIndex`
    (the freshness scanner already shares one — clear precedent). `props show`:
    don't run `RecordContext::discover` when the target's own frontmatter resolves
    its type, and load `VaultSnapshot`/capture targets at most once (1.45 s → tens of
    ms for common notes). `ref list`: merge its three walks. Align
    `collect_markdown_paths()` with `ALWAYS_EXCLUDED_NOTE_DIRECTORY_NAMES`
    (today it reads `_generated/` and `_templates/`; the lead
    [verified this gap](#what-the-lead-verified-independently)), and
    consider skipping `done/`+past-year trees for open-task queries. Parallelize
    `VaultSnapshot::load` with the existing `worker_threads` pool. Also reduces time
    spent *holding* the maintenance lock.
11. **Shared incremental vault cache in bob-cli (3–5 days, transformational if it
    lands).** One content-keyed `(path, mtime_ns, size)` store of parsed per-note
    facts in `$XDG_CACHE_HOME`, following the in-tree `log_history` pattern that
    already delivers 89× (6,234 → 70 ms). Commands stat the vault (~68–99 ms floor on
    the Mac) and re-parse only changed notes; immutable past-year directories get a
    fingerprint fast path. Expected: scanning commands drop from 0.25–1.5 s to
    roughly 0.1–0.2 s for **every** caller (Obsidian, Mac Capture, Hammerspoon,
    tick, sync checks). Keeps the thin-client subprocess model; a stale entry is a
    correctness bug (`decisions:today-is-read-from-the-ledger` semantics must hold
    exactly), so validation and invalidation tests are part of the work.
12. **Shrink reconciliation's lock window and retry latency (medium, high confidence
    that contention matters).** The strongest demonstrated long-wait mechanism:
    15/45 reconciles contended, 211 s of logged backoff, worst 76.7 s. First add
    lock-owner/hold-time instrumentation; then plan from a snapshot *outside* the
    lock and validate the read set under it (the reference scan already models
    this), and give waiters a bounded wake-up on release instead of full jittered
    backoff. Preserve exclusive writes, preimage checks, and recovery.
13. **Put the Bob plugins on a performance budget (ongoing, medium confidence until
    the DevTools trace).** Viewport-scope the 13+ full-document ViewPlugins, gate
    `selectionSet` rebuilds, merge the ~25 per-line mark plugins into shared passes,
    make the freshness memo incremental over changed files, replace serial full-vault
    `cachedRead` loops in dependency gestures with the cycler's warm candidate-note
    pattern, fix the 136-publish startup storm, cache the 25+ synchronous
    `config.yml` reads behind one mtime-keyed loader, stop the always-on 250 ms and
    5 s timers, and coalesce refresh lanes behind one "vault busy" gate during
    tick/sync windows. Then add CI guardrails: per-plugin bundle ceilings and a
    ms-per-synthetic-keystroke budget — without a budget, the 8×-in-two-months
    growth will erode whatever the other items win back.
14. **Cut no-change background work (medium).** Dirty-input gates for tick steps
    (a 171 s reference scan that changed nothing; 12–17 s projects/tasks steps
    reporting "no changes"), and lazy hidden-panel `walks` refresh in Mac Capture
    (dirty-flag + refresh-on-show instead of the 10 s debounce — this cadence is
    fixed by `decisions:idle-capture-mirrors-walk-attention`, so it needs a new
    decision record; `decisions:review-attention-follows-the-walk` and
    `decisions:w-count-reads-lane-excess` govern what the marks must still show).
    Date transitions, snooze deadlines, and config changes must invalidate any
    no-op shortcut.
15. **Conditional, after the above:** (a) a resident `bob serve` index daemon —
    all five reports agree it is the *scan*, not the spawn; revisit only if the
    incremental cache still leaves interactive gaps, since a daemon adds memory and
    lifecycle cost on this 8 GB machine and reopens
    `decisions:mac-capture-is-a-thin-client` transport; (b) untracking `_generated/`
    from git to quiet sync churn — real payoff, but it changes the sync contract and
    needs a decision record first; (c) a 16 GB+ Mac — the workload has genuinely
    outgrown 8 GB, but buy hardware only if pressure-correlated stalls persist after
    items 1–13.

[The incremental-cache diagram](#figure-incremental-cache) contrasts today's
read-every-file commands with item 11's proposed shared cache, which stats the vault
but re-parses only changed notes and reuses parsed facts for the rest.

<div id="figure-incremental-cache">

```mermaid
---
title: "What would a shared cache avoid redoing?"
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 16
    wrappingWidth: 180
---
flowchart TB
  subgraph PROP["Proposed · shared cache"]
    direction TB
    PSCAN["`**Vault scan**<br/>Stat note metadata`"]
    CHANGED{{"`**Note changed?**`"}}
    PPARSE["`**Parse notes**<br/>Read changed files`"]
    PCACHE["`**Cached facts**<br/>Reuse unchanged entries`"]
    PFACT["`**Parsed facts**<br/>Changed or cached`"]
    PSCAN -.->|compare cache key| CHANGED
    CHANGED -.->|Yes| PPARSE
    CHANGED -.->|No| PCACHE
    PPARSE -.->|produce| PFACT
    PCACHE -.->|reuse| PFACT
  end
  subgraph TODAY["Today · uncached commands"]
    direction TB
    TSCAN["`**Vault scan**<br/>Enumerate notes`"]
    TPARSE["`**Parse notes**<br/>Read every file`"]
    TFACT["`**Parsed facts**<br/>Rebuilt each invocation`"]
    TSCAN -->|read all| TPARSE
    TPARSE -->|produce| TFACT
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class TSCAN,TPARSE,TFACT focus
  class PSCAN,PPARSE,PCACHE,PFACT outcome
  class CHANGED decision
  class PSCAN,PPARSE,PCACHE,PFACT,CHANGED proposed
  style TODAY fill:none,stroke:#3B78C2
  style PROP fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_The proposed cache still stats the vault; each note either reuses unchanged facts or takes the read-and-parse branch._

</div>

## Constraints that bound all of the above

Faster projections must not invent stored state or second engines:
`decisions:today-is-read-from-the-ledger` (Today stays read-time),
`decisions:task-lanes-are-sticky` (no lane transitions from caching),
`decisions:cabinets-absorb-catalogs-at-render-time` (cards paint from cache, never
spawn to paint), `decisions:mac-capture-is-a-thin-client` (no second grammar; daemon
only via its reopen clause), `decisions:idle-capture-mirrors-walk-attention` /
`decisions:idle-capture-shows-ledger-agenda` (hidden-panel cadence is decided),
`decisions:similar-tasks-are-a-settled-heads-up` (50 ms related-lane budget —
re-measure on this host), `decisions:open-pdf-writes-are-coordinated` (keep
`.forMerging` coordination), and `decisions:bob-cli-releases-ride-a-daily-train`
(CLI fixes ride the train; plugin and chezmoi changes do not).

## Report provenance

**Lead consolidation, 2026-11-30.** Merges five independent swarm reports
(`__cdx`, `__cld`, `__grk`, `__mus`, `__gem`, in this directory) plus the lead's own
source verification of every load-bearing single-source claim. All five researchers
measured the same live system (the 8 GB M1 MacBook over SSH, and apollo's synced copy
of the `~/bob` vault) within hours of each other on 2026-11-30.

- `__cdx` — Mac-side history and locks: Command Mode run records (reconcile
  contention, 211 s backoff), reconcile dry-run 3.8 s, quiet-UI probe, startup
  record; the most careful caveats about attribution without a gesture trace.
- `__cld` — syscall-level per-command open counts, the 90 s / 47-process sample, the
  plugin growth timeline (8× in two months), the Gmail-refresh trace, Hammerspoon
  and memory footprints, the build-profile A/B, Figure 1.
- `__grk` — workspace and settings inventory (sidebars, core plugins, Dataview/
  Tasks/Metadata Menu/Linter settings), vault growth vs the August audit, the
  15-item trial order, timed Mac commands.
- `__mus` — vault composition (monster notes, `_generated` tracked in git, `.git`
  health), macOS file coordination and Spotlight taxes, `BOB_MAX_THREADS`, tick/sync
  overlap.
- `__gem` — deepest code findings: the `DATE=gdate` storm, `props show` 3× scan,
  the global MutationObserver, the 89× cache precedent, per-command strace table,
  detailed implementation notes for most ranked items.
- Lead — source verification of every single-source claim above (bob-cli at
  `86600313`, bob-plugins and chezmoi at origin as of 2026-11-30), resolution of the
  `_generated` scanning conflict, decisions-roster review, figure re-render.
