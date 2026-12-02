# Capture Panel Performance: Empirical Bottleneck Audit, Plan Critique, and Recommended Solution

**Date:** 2026-12-02  
**Scope:** `bob-mac-capture` (`54b02898`) and `bob-cli` (`3acab485`), measured against Bryan's live vault on his M1 MacBook Pro (`Kellys-MacBook-Pro.local`, Apple M1, 8 GB RAM, macOS 26.5, 7,128 non-dot Markdown files, ~609 open linkable tasks, 5,701 total tasks including `done/` archives) and profiled via `strace` / `gdb` on Linux (`apollo`).  
**Governing Decisions Reviewed:** `decisions:mac-capture-is-a-thin-client`, `decisions:similar-tasks-are-a-settled-heads-up`, `decisions:idle-capture-shows-ledger-agenda`, `decisions:idle-capture-mirrors-walk-attention`, `decisions:idle-capture-shows-day-ribbon`, `decisions:hidden-walk-marks-refresh-on-show`, `decisions:capture-expands-unique-type-prefixes`, `decisions:capture-type-expansion-types-the-lead`, `decisions:decision-rules-are-read-at-planning-time`, `decisions:bob-cli-releases-ride-a-daily-train`.

---

## Executive Summary

The capture panel (`Bob Mac Capture` backed by `bob-cli`'s versioned JSON CLI contract) is genuinely slow, and the slowness is **not** caused by the subprocess boundary (`bob` spawns and returns warm JSON in **6.8–11.8 ms** on Bryan's M1 MacBook). Instead, production `OSSignpost` traces from Bryan's real typing sessions and controlled benchmarks isolate **seven concrete bottlenecks spanning both `bob-cli` and `bob-mac-capture`**, ranging from **60 ms to 3.45 seconds** per interaction:

1. **Post-commit drawer cache deletion + unconditional parse-time rebuild (`bob-cli`)**: Every capture commit deletes the drawer catalog cache file (`src/native/capture/commit.rs:92`), forcing the next `capture-parse` keystroke to read **5,981 vault files (2.3–2.75 s)** — and because rapid typing SIGTERMs in-flight parses, Bryan hit **17 consecutive killed parses over 7.4 seconds** in a live session before the cache finally persisted.
2. **$O(L^2)$ mention comment-span scanning + unguarded `extra_targets` loading in preview (`bob-cli`)**: `bob capture --dry-run` on `@sase new` (**1.64 s**) or `@bob new` (**0.99 s**) runs `plan_mention_mirrors` whenever the target note contains `#^` anywhere — even when the new draft adds zero `#^` links — and re-scans from line 0 to `line_index` on every task line (`src/native/task_relations/mentions.rs:129,348`).
3. **Uncached 686-file root-area scans + repeated reads during task-link previews (`bob-cli`)**: `bob capture --dry-run` on `@bob:speed-up-capture` takes **236 ms** (**2,269 vault file opens** across 831 unique files) because `Catalog::load` calls uncached `scan_root_areas` (reading all 686 root `.md` files) repeatedly, `NoteCatalog::walk` walks the entire vault, and budget planning builds two uncached `CloseVault`s.
4. **Uncached ~6,000-file scanners and bloated payloads in `capture-complete` and `capture-related` (`bob-cli`)**:
   - `+`, `:`, `/`, and `@` cost **134–201 ms** because `capture_link_tasks` calls `scan_capture_targets` (loading 6.6 MB `snapshot-facts.json`, statting 6,265 files, and opening ~250 record notes in `eat/`, `sase_blog_zettel/`, `adventures/`, etc.) only to discard every `Record` and `Notebook` target.
   - `&`, `*`, `!`, `~`, `((`, and `[[` bypass `vault_cache` completely, reading **6,100–7,500 files sequentially (250–837 ms)** and shipping up to **2.75 MB of JSON (5,701 rows)** — mostly closed `done/` archives — on every picker open.
   - `capture-related` takes **267–549 ms** (**13,564 `statx` calls**), regressing **5×–11× past its own 50 ms reopen gate** in `decisions:similar-tasks-are-a-settled-heads-up`.
5. **60–90 ms `@MainActor` SwiftUI rebuild on every `parse` (`bob-mac-capture`)**: `CapturePanelModel` (26,827 lines, **94 `@Published` properties**) drives `CapturePanelView` (8,291 lines). Every `applyParse` stalls `@MainActor` for **60–90 ms**, making even a **10 ms** `#` or `=` completion feel like **70–90 ms** — and delaying preview launch until the main thread unblocks.
6. **Alias double-debounce + serial waterfall + double `captureComplete` + missing warm caches (`bob-mac-capture`)**: Typing a sigil alias (e.g. `/` → `#`) runs `capture-rewrite` (~9 ms), then calls `scheduleAnalysis` *without* `debounceNanoseconds: 0` (`CapturePanelModel.swift:23130`), inserting a **125–144 ms gap** before `parse` even starts. Fast typing into pickers triggers a second unfiltered `captureComplete` call. Only `@` and `//` have app-memory warm caches; `#`/`=#` and `+`/`:`/`/` do not.
7. **Show-time layout stall + hidden `refs-refresh` storms (`bob-mac-capture`)**: Opening the panel takes **186 ms p50 (303 ms max)** in `panel-order`, while `RefsLibrary.handleWatcherChange()` (`RefsLibrary.swift:479-485`) runs a **1.90–2.50 s** `bob ref list` + Spotlight sweep on vault writes even while the Refs panel is hidden.

### Recommended Decision

**Do not start by building a persistent daemon or Rust FFI bridge.** Neither fixes Bottlenecks 1, 2, 5, 6, or 7, and a long-lived stateful worker adds coherence and memory risk on Bryan's 8 GB M1 MacBook (currently sitting at 5.75 GB swap used). Instead, execute a **three-phase plan** paired with an enforceable performance decision record:

- **Phase 1 (Immediate, zero breaking contract changes):** Fix Bottlenecks 1–7 across `bob-cli` and `bob-mac-capture`. Expected impact: **80–95% p95 latency reduction** across parse, preview, completion, related-task lookup, and panel show — dropping preview from **1.64 s → 15–40 ms**, `+`/`:`/`/` from **141–201 ms → 15–30 ms**, `#`/`=` via alias from **200–260 ms → 25–35 ms**, and eliminating the **2.75–7.4 s** post-commit parse stall completely.
- **Phase 2 (Warm thin client & bounded payloads):** Extend `NoteGotoSnapshotStore`'s existing stale-while-revalidate pattern to open tasks (`+`/`:`/`/`) and task types (`#`/`=#`) in app memory for **< 16 ms** picker opens; default `&`/`~`/`((` to open tasks first (~250 KB vs 2.75 MB) with lazy closed-history expansion.
- **Phase 3 (Conditional escalation gate):** Only reopen `decisions:mac-capture-is-a-thin-client` to add a stdio worker (`bob capture-serve`) if post-Phase-2 Mac `OSSignpost` p95 still misses the hard budgets defined below.
- **Decision Memory + Mechanical Guardrails:** Add `decisions:capture-panel-stays-within-latency-budgets` with falsifiable Mac p95 budgets and five structural invariants, **backed by CI read-count and large-note regression tests** (extending `bob-cli`'s existing `FULL_ROOT_SCAN_COUNT` / `THEME_CATALOG_LOADS` / `catalog_walks` test-counter pattern) plus per-context `completion` signposts on Mac. A prose reminder alone will decay — as `decisions:similar-tasks-are-a-settled-heads-up` already proved.

---

## 1. Empirical Evidence & Measurements

All measurements below were captured on **2026-12-02** against installed `bob 0.6.0` (built 06:19:37 EST) and `Bob Mac Capture.app` (built 06:20:04 EST) on Bryan's M1 MacBook (`Kellys-MacBook-Pro.local`, 56% `memory_pressure` free — not memory-thrashing during measurement). Note that the earlier `DATE=gdate` fork-storm bug noted in prior research (`research:202611/bob_obsidian_mac_latency/bob_obsidian_mac_latency.md`) is already fixed in `src/native/env.rs:492-502` (verified `execve=1` even with `DATE=gdate` set).

### 1.1 Live Production `OSSignpost` Latencies on Bryan's MacBook (Last 24h, N = 911 events)

Extracted directly from macOS unified logging (`/usr/bin/log show --last 24h --signpost --info --predicate 'subsystem == "org.bobs.bob-mac-capture"'`), capturing real interactive typing sessions at 07:18–07:24 EST immediately preceding this request:

| Signpost Interval | N | p50 (ms) | p75 (ms) | p90 (ms) | p95 (ms) | Max (ms) | > 100 ms | > 300 ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `parse` | 56 | 16.0 | 121.6 | 428.1 | **1,702.8** | **2,477.3** | 15 | 9 |
| `preview` | 28 | 130.8 | 394.5 | **1,162.6** | **1,265.8** | **1,703.6** | 16 | 9 |
| `completion` | 8 | 64.1 | 68.7 | 70.7 | 70.7 | 88.6 | 0 | 0 |
| `rewrite` | 6 | 8.5 | 8.5 | 9.3 | 9.3 | 9.7 | 0 | 0 |
| `capture-related` | 19 | 11.2 | 235.6 | 321.5 | **497.8** | **549.2** | 9 | 3 |
| `panel-order` | 6 | **186.0** | 234.0 | 243.9 | 243.9 | **302.8** | 6 | 1 |
| `targets` | 13 | 363.3 | 410.6 | 440.1 | 565.3 | 831.3 | 13 | 9 |
| `agenda-refresh` | 18 | 169.5 | 322.7 | 445.6 | 478.7 | 636.6 | 15 | 6 |
| `refs-refresh` | 8 | **1,904.8** | 2,105.9 | 2,122.5 | 2,122.5 | **2,504.5** | 8 | 8 |
| `submit` | 2 | 153.6 | — | — | — | 1,825.2 | 2 | 1 |

Two live session traces immediately expose non-obvious interaction effects:

- **Post-commit typing livelock (Session 10):** Right after a capture commit deleted `~/.cache/bob-cli/drawers/`, Bryan began typing. Each keystroke cancelled the in-flight `parse` subprocess via `SIGTERM` before its 2.3–2.75 s full-vault drawer scan could finish and write the cache — resulting in **17 consecutive cancelled parses over 7.4 seconds** before a 2.32 s pause allowed the cache to land, after which `parse` immediately dropped to **10.4 ms**.
- **Hidden `@MainActor` wall (Session 8 + plain typing):** Even on 12/12 plain keystrokes with zero completion, `begin preview` started **60–90 ms after `end parse`**. On 6/6 `#` completion keystrokes in Session 8, `CaptureSignpost.measure("completion")` (wrapping a ~10 ms `bob` call in an async closure inheriting `@MainActor`) recorded **61–71 ms** and finished within **3 microseconds** of `begin preview` (`07:21:12.730807` vs `07:21:12.730810`), proving both lanes were blocked behind `@MainActor` UI layout work. Furthermore, after `end rewrite` (~9 ms on alias `/` → `#`), `begin parse` did not start for **125–144 ms**.

### 1.2 Controlled MacBenchmarks Across All Capture Subcommands & Contexts

Executed directly on Bryan's M1 MacBook with `DATE=gdate` matching `BobMacCapture`'s runtime environment, paired with Linux (`apollo`) `strace -f -c` syscall counts on the identical vault snapshot:

#### Parse & Preview (`bob capture-parse`, `bob capture-rewrite`, `bob capture --dry-run --no-clip -f json`)

| Operation / Draft Shape | Mac Wall Time (ms) | Apollo `openat` / `statx` | Root Bottleneck |
|---|---:|---:|---|
| `capture-rewrite` (sigil alias) | **6.8** | minimal | Subprocess floor (~7–10 ms) |
| `capture-parse` (warm drawer cache) | **9.3** | minimal | Subprocess floor |
| `capture-parse` (>60 s expired, warm fingerprints) | **41.0** | stat sweep | 60 s drawer snapshot TTL |
| `capture-parse` (**empty / post-commit drawer cache**) | **2,754.3** | **5,981 reads** | `commit.rs:92` deletes drawer cache file |
| `dry-run`: `new inbox task` | **9.3** | 24 opens / 30 stats | Subprocess floor |
| `dry-run`: `@sase_blog_drafts+what-came-before` (137 lines) | **33.5** | small | Scales with note length² |
| `dry-run`: `@bob new` (715-line note) | **985.2** | O(L²) CPU | `plan_mention_mirrors` + `comment_spans` |
| `dry-run`: `@bob new #build` | **1,048.5** | O(L²) CPU | `plan_mention_mirrors` + `comment_spans` |
| `dry-run`: `@bob+speed-up-capture` | **972.0** | O(L²) CPU | `plan_mention_mirrors` + `comment_spans` |
| `dry-run`: `@sase new` (747-line note) | **1,639.3** | O(L²) CPU | `plan_mention_mirrors` + `comment_spans` |
| `dry-run`: `@sase+prune-decision-webs` | **1,587.9** (5,207 ms Linux) | O(L²) CPU | `plan_mention_mirrors` + `comment_spans` |
| `dry-run`: `@bob:speed-up-capture` (existing task link) | **236.3** | **2,269 opens** (831 files) | Uncached 686-file `scan_root_areas` × N + `NoteCatalog::walk` |
| `dry-run`: `@bob:speed-up-capture=` | **229.7–269.9** | ~2,269 opens | Same as above + budget `CloseVault`s |
| `dry-run`: `@sase:prune-decision-webs` | **85.0** | partial | Route-dependent theme/area work |
| `dry-run`: `bulk 3 items` | **149.4** | mixed | Aggregate planning |
| `capture-related` (settled similar-task check) | **266.6** (live p95 **498 ms**) | **13,564 stats** | 2× full vault stat walks (violates 50 ms gate) |

#### Completion (`bob capture-complete --all-tasks -f json`)

| Trigger / Context | Mac Warm (ms) | Mac Cold / Sweep (ms) | Rows | JSON Payload | Apollo Syscalls (Opens / Stats) |
|---|---:|---:|---:|---:|---|
| `#` (plain task type) | **9.6–11.8** | **100.0** (>60 s sweep) | 7 | 2.2 KB | Warm minimal; >60 s daily sweep |
| `=#` / `=#b` / `x=` / `x=#` | **9.5–17.8** | **33–39** (>60 s sweep) | 7 | 2.2 KB | Same 60 s theme sweep |
| `- #` (drawer completion, post-commit) | ~10 | **3,445.7** | 12 | ~2 KB | 5,981 reads after cache deletion |
| `@bob+` / `@bob:` (route-scoped) | **9.2 / 15.1** | — | 88 / 69 | 31 / 38 KB | Single note read (fast!) |
| `+` (vault-wide parent task) | **140.9–200.9** | — | 609 | 248.7 KB | **484 opens / 6,265 stats** |
| `+bob` (vault-wide parent query) | **141.0–149.5** | — | 232 | 99.7 KB | 484 opens / 6,265 stats |
| `:` (vault-wide task link) | **139.2–154.8** | — | 609 | 270.6 KB | **484 opens / 6,265 stats** |
| `@` (route target) | **133.9–146.1** | — | 109 | 19.0 KB | **417 opens / 6,248 stats** |
| `/` (goto task) | **158.1–162.8** | — | 609 | 254.4 KB | ~484 opens / 6,265 stats |
| `//` (goto note) | **132.0–154.4** | — | 3,883 | 813.0 KB | Cached in Swift `NoteGotoSnapshotStore` |
| `~ label` (relation label) | **178.2** | post-commit nuke | 9 | 3.1 KB | 389 opens / 6,226 stats |
| `!` (complete existing task) | **274.5–452.2** (max **592**) | — | 612 | 269.1 KB | **6,188 opens / 12,083 reads** |
| `*` (blocks task) | **678.7** | — | 610 | 253.2 KB | **7,496 opens / 14,700 reads** |
| `&` (dependency task) | **248.7–834.2** | — | **5,701** | **2.38 MB** | **6,792 opens / 13,291 reads** |
| `~` (relate task) | **414.8–434.4** (max **765**) | — | **5,701** | **2.48 MB** | **7,440 opens / 14,587 reads** |
| `((` (wikilink task) | **269.0** | — | **5,701** | **2.75 MB** | ~6,800 opens |
| `[[` (wikilink note) | **837.1** | — | 20 | 2.1 KB | **6,128 opens / 11,747 stats / 11,963 reads** |

---

## 2. Root-Cause Diagnosis (7 Verified Bottlenecks)

```mermaid
---
title: "Where does keystroke latency go today vs. the proposed hot path?"
accTitle: "Capture hot path today versus proposed"
accDescr: "Side-by-side comparison of today's serial capture hot path on the left against the proposed cached, edit-scoped hot path on the right."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 14
    wrappingWidth: 190
---
flowchart TB
  subgraph PROP["Proposed (Phases 1-2)"]
    direction TB
    P_KEY["`**Input / alias**<br/>0 ms alias handoff`"]
    P_PARSE["`**capture-parse**<br/>~10 ms (patch cache)`"]
    P_MAIN["`**Scoped UI state**<br/><15 ms MainActor diff`"]
    P_LANES["`**Snapshots & scoped**<br/><16 ms UI; 15-80 ms I/O`"]
    P_KEY ==>|"immediate"| P_PARSE
    P_PARSE -->|"diff"| P_MAIN
    P_MAIN -.->|"parallel"| P_LANES
  end
  subgraph TODAY["Today (M1 MacBook)"]
    direction TB
    T_KEY["`**Input / alias**<br/>50 ms (+130 ms alias)`"]
    T_PARSE["`**capture-parse**<br/>9 ms warm; 2.75 s nuke`"]
    T_MAIN["`**@MainActor UI**<br/>60-90 ms SwiftUI stall`"]
    T_LANES["`**Complete & dry-run**<br/>141-1,640 ms scans`"]
    T_KEY -->|"serial"| T_PARSE
    T_PARSE -->|"publishes"| T_MAIN
    T_MAIN -->|"unblocks"| T_LANES
  end
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef proposed stroke-dasharray:5 3
  class T_KEY,T_MAIN focus
  class T_PARSE,T_LANES risk
  class P_KEY,P_PARSE,P_MAIN,P_LANES outcome
  class P_KEY proposed
  class P_PARSE proposed
  class P_MAIN proposed
  class P_LANES proposed
  style TODAY fill:none,stroke:#C0392B
  style PROP fill:none,stroke:#2E7D4F
```
*Caption: Today's keystroke pipeline stacks serial debounce, cache-nuke rebuilds, a 60–90 ms `@MainActor` SwiftUI stall, and uncached vault/preview scans; Phases 1–2 cut every stage to single- or low-double-digit milliseconds without abandoning the thin-client boundary. (Rendered with Mermaid CLI 12.0.0: 620 × 673 px, fit 100.0%.)*

### Bottleneck 1 — Post-Commit Cache Deletion + Unconditional Drawer Catalog Load (`bob-cli`)
- **Evidence:** `bob-cli:src/native/capture/commit.rs:91-92` calls `relation_labels::invalidate_scan(bob_dir)` and `capture_drawers::invalidate_drawer_catalog(bob_dir)` on **every** capture commit. Both call `fs::remove_file(cache_path)` (`src/native/capture_drawers.rs:378-380`, `src/native/relation_labels/scan.rs:384-386`), wiping all 5,981 cached file fingerprints (`~/.cache/bob-cli/drawers/` was literally empty on Bryan's Mac right after a capture commit).
- **Amplifier:** `src/native/capture_parse.rs:141-142` unconditionally calls `capture_drawers::load_drawer_catalog(&bob_dir)` on **every keystroke**, even when the draft has no drawer syntax or note bullets. Moreover, `DRAWER_SNAPSHOT_TTL_SECS = 60` (`src/native/capture_drawers.rs:218,406`) re-stats all vault files on keystrokes every 60 s.
- **User impact:** Every capture session immediately following a commit hits a **2.75 s** parse stall (or **3.45 s** on drawer completion), amplified into a **7.4 s livelock** under active typing because `BobProcessClient` (`Sources/CaptureCore/BobProcessClient.swift:2238`) sends `SIGTERM` to the superseded `parse` subprocess before it can finish writing the cache.

### Bottleneck 2 — $O(L^2)$ Mention Scanning & Redundant `extra_targets` Loading in Preview (`bob-cli`)
- **Evidence:** Confirmed by live `gdb` backtrace during `bob capture --dry-run` (`bob_cli::native::task_relations::mentions::comment_spans` → `TwoWaySearcher::next`).
- **Two compounding bugs:**
  1. `src/native/capture/relations_mentions.rs:47-93` runs `plan_mention_mirrors` whenever any touched note contains `"#^"` anywhere in its existing 700+ lines — **even when the newly drafted task adds zero `"#^"` links**. It collects all `extra_targets` referenced anywhere in `bob.md`/`sase.md`, scans **every** extra target twice (`pre_files` and `post_files`), and then `tracked_pairs` (`relations_mentions.rs:396,420`) discards every pair whose source isn't in `written_relatives`!
  2. `src/native/task_relations/mentions.rs:108-131,348-391` invokes `comment_spans(&refs, &fenced, line_index)` on **every line of every task** (even lines with no `#^`!), and `comment_spans` loops from **line 0 to `line_index`** computing `inline_code_spans` and searching for `"%%"` — an $O(L^2)$ loop per file (on 747-line `sase.md`, ~280,000 line scans per pass × 2 passes!). Worse, `id_counts_for` (`mentions.rs:189`) re-scans the full target file with `block_ids_in_markdown` for every individual link instead of caching counts per target file.
- **User impact:** **0.99–1.64 s** on Mac (**5.2 s** on Linux) for ordinary previews targeting `bob.md` or `sase.md` (`@bob new`, `@sase new`, `@sase+...`), directly explaining the user's report that previewing new tasks and task links is painfully slow.

### Bottleneck 3 — Uncached 686-File Root Scans & Repeated Reads in Task-Link Previews (`bob-cli`)
- **Evidence:** Confirmed via `gdb` catchpoints on `openat` #150, #850, #1600 during `dry-run @bob:speed-up-capture` (Mac **236 ms**, Linux **2,269 opens** across 831 unique files).
- **Mechanics:**
  - `src/native/pomodoro_themes/scan.rs:186-245` (`scan_root_areas_matching(vault, None)`) reads **all 686 root `.md` files in full** with `fs::read_to_string` and zero disk cache.
  - `CaptureTaskThemeContext::load_catalog` (`src/native/capture/task_theme.rs:1363-1366`) calls `Catalog::load(&self.root, self.today, false)`, which enters `mod.rs:447` (`scan::scan_root_areas(vault)`) even though `scan_root_areas_for_keys` already exists at `scan.rs:190` and `mod.rs:444`!
  - `budget.rs:110,192,368-381` triggers additional catalog loads and creates two uncached `CloseVault` instances (`DiskCloseVault` + `SnapshotCloseVault`), `.obsidian/plugins/obsidian-tasks-plugin/data.json` is opened 9×, and `capture/dependencies.rs:154-155` runs `NoteCatalog::walk(&self.bob_dir)` across the whole vault.
- **User impact:** **230–270 ms** per task-link preview (`@bob:task`, `@bob:task=`).

### Bottleneck 4 — Wasteful Route Discovery, Uncached 6,000-File Scanners, and 2.75 MB Completion Payloads (`bob-cli`)
- **Route/task completion (`+`, `:`, `/`, `@` — 134–201 ms):** `capture_link_tasks::discover_at` (`src/native/capture_link_tasks.rs:114-123`) calls `capture_targets::scan_capture_targets(bob_dir)` (loading 6.6 MB `snapshot-facts.json` with a writable `VaultSnapshot::load`, statting 6,265 files, and reading ~250 record notes across `eat/`, `sase_blog_zettel/`, `adventures/`, `subscriptions/`, `tv/`, `podcasts/`, `movies/`) — and immediately `continue`s past every `CaptureTargetKind::Record | CaptureTargetKind::Notebook`!
- **Dependency / relation / complete / wikilink completion (`&`, `*`, `!`, `~`, `((`, `[[` — 250–837 ms):**
  - `capture_dependency_tasks::discover` (`src/native/capture_dependency_tasks.rs:113`) walks and reads all ~6,000 `.md` files sequentially with **zero `vault_cache`**. For `*` and `!`, it reads all 57 `done/` archive files only to throw closed tasks away. For `&`, `~`, and `((`, it serializes **all 5,701 tasks** (~5,100 closed archive tasks) into **2.38–2.75 MB of JSON** on every picker open!
  - `capture_links::NoteIndex::read` (`src/native/capture_links.rs:217`) reads 6,128 files + 11,747 stats with zero cache just to return **20 rows (2.1 KB)** for `[[` (**837 ms**).
- **Theme sweep jitter (`#`, `=#` — 100 ms every 60 s):** `SWEEP_INTERVAL_SECS = 60` (`src/native/pomodoro_themes/cache.rs:15,127,387`) runs synchronous daily-note sweeps directly inside `#` / `=#` completion.
- **`capture-related` regression (267–549 ms):** `src/native/capture_related/corpus.rs:98,280` runs **both** `scan_capture_targets` (statting the whole vault + opening record files) **and** `ArchivePairIndex::read_vault_cached` (**13,564 `statx` calls** total), blowing past the **50 ms** reopen threshold in `decisions:similar-tasks-are-a-settled-heads-up` by **5×–11×**.

### Bottleneck 5 — 60–90 ms `@MainActor` SwiftUI Stall on Every Parse (`bob-mac-capture`)
- **Evidence:** `Sources/BobMacCapture/CapturePanelModel.swift` is **26,827 lines** with **94 `@Published` properties**, observed directly by `Sources/BobMacCapture/CapturePanelView.swift` (**8,291 lines**).
- **Mechanics:** Every `applyParse` (`CapturePanelModel.swift:25154`) mutates multiple `@Published` properties (`attributedDraft`, `latestParse`, `parseDiagnostics`, etc.), causing SwiftUI to re-evaluate the monolithic view body and panel layout metrics synchronously on `@MainActor` for **60–90 ms**.
- **Critical insight for `#` and `=` completion:** Even though `bob capture-complete` for `#` / `=#` takes only **9.5–17.8 ms** when warm, `CaptureSignpost.measure` (`Sources/BobMacCapture/Signposts.swift:67`) takes a non-`@Sendable` closure that inherits `@MainActor` under `.swiftLanguageMode(.v5)` (`Package.swift:23`). When completion returns from `bob`, resuming on `@MainActor` queues behind `applyParse`'s **60–90 ms** SwiftUI rebuild — which is why live Mac signposts showed `completion` at **64–71 ms** and finishing 3 µs before `preview` could even begin! Fixing Rust alone will still leave `#` and `=` feeling noticeably sluggish.

### Bottleneck 6 — Alias Double-Debounce, Serial Waterfall, Double `captureComplete`, and Missing Warm Caches (`bob-mac-capture`)
- **Double debounce on sigil aliases (+125–144 ms):** `scheduleAnalysis` (`CapturePanelModel.swift:21955-21964`) defaults to a **50 ms** debounce (`L2101`). When Bryan types a sigil alias (e.g. `/` → `#`, `,` → `+`, `;` → `:`, `=` → `~`), `bob capture-rewrite` runs (~9 ms), then `applyNativeRewrite` (`CapturePanelModel.swift:23130-23136`) calls `scheduleAnalysis(...)` **without passing `debounceNanoseconds: 0`**. Live traces show a **125–144 ms dead gap** between `end rewrite` and `begin parse` — turning a 10 ms `#` completion into a **200–260 ms** perceived wait!
- **Serial waterfall:** `scheduleAnalysis` waits for `capture-parse` → `@MainActor` rebuild → only *then* fires `capture-complete` and `capture --dry-run`.
- **Redundant unfiltered `captureComplete`:** Ten sites in `CapturePanelModel.swift` (`L10818, 11088, 11185, 11291, 11460, 11610, 11830, 11961, 12041, 12156`) issue a **second** `captureComplete(draft, cursor: r.start)` call to fetch the unfiltered candidate pool whenever the user types quickly past the trigger sigil (e.g. `+a`, `:a`, `&a`, `~a`), doubling subprocess and vault-scan cost.
- **Inconsistent app-memory caching:** `bob-mac-capture` already implements stale-while-revalidate caches for `@` (`Sources/CaptureCore/CaptureTargetsCache.swift`) and `//` (`Sources/CaptureCore/NoteGotoSnapshotStore.swift`) wired to `VaultTargetWatcher` (`AppDelegate.swift:1275-1288`), yet **neither `#`/`=#` (7 items, 2.2 KB) nor `+`/`:`/`/` (~609 open tasks, 250 KB)** has an app-memory snapshot cache!

### Bottleneck 7 — Show-Time Layout Cost & Hidden `refs-refresh` Storms (`bob-mac-capture`)
- **`panel-order` (186 ms p50, 303 ms max):** Every hotkey press runs `replayLatestContentMetricsForPresentation()` (`CapturePanelController.swift:529-540,671`) and synchronous `panel.setFrame(frame, display: true, animate: false)` (`L774`) over the Liquid Glass host (`NSGlassEffectView`), spending nearly a fifth of a second before the user can even see the cursor.
- **Hidden `refs-refresh` storms (1.90–2.50 s):** Unlike `WalkAttentionStore` — which obeys `decisions:hidden-walk-marks-refresh-on-show` (mark dirty while hidden, refresh only on show) — `RefsLibrary.handleWatcherChange()` (`Sources/BobMacCapture/Refs/RefsLibrary.swift:479-485`) unconditionally runs `refresh(reason: .watcher)` → `bob ref list` + Spotlight metadata sweep whenever FSEvents fires, **even when the Refs panel is hidden**. Live signposts caught two back-to-back ~2.0 s `refs-refresh` passes colliding directly with Capture open/typing, and `AppDelegate.swift:1255-1258` fires `refs-refresh`, `agenda-refresh`, `walk-refresh`, `targets`, and `templates-refresh` simultaneously right after capture submit, starving the next capture on Bryan's 8 GB M1 machine.

---

## 3. Critique of the Proposed Plan & Justified Requirement Adjustments

The user's diagnosis ("the capture panel is way too slow — especially completion and preview — and we should add an excellent decision memory so future agents keep performance in mind") is **fundamentally right on the problem and direction**, but implementing it literally as stated would leave major lag behind and repeat an architectural pattern that already failed once. Below is a candid critique and **four explicit, justified adjustments** to the requirements.

### What the Plan Gets Right
1. **Targeting completion and preview first:** Those are indeed the primary user-visible interactive surfaces where latency breaks flow during typing.
2. **Recognizing institutional drift as a root risk:** Capture latency did not come from one bad decision — it accumulated across dozens of feature additions (drawers, mentions, theme budgets, record targets, refs panel, 94 `@Published` properties) where each feature worked cleanly in unit tests on 5-file temp vaults while regressing Bryan's 7,128-file real vault.

### Where the Plan Needs Correction (4 Justified Requirement Adjustments)

#### Adjustment 1 — Broaden Scope Beyond `+`/`#`/`=` + Preview to the Full Capture Hot Path
- **Original framing:** Focus specifically on completion (`+`, `#`, `=`) and preview (new tasks / task links).
- **Why adjust:** Live Mac signposts prove two of the worst perceived stalls happen **before** completion or preview even run:
  - `capture-parse` post-commit drawer cache deletion (**2.75 s** single call; **7.4 s** typing livelock).
  - `panel-order` (**186–303 ms** on every show) and hidden `refs-refresh` (**1.90–2.50 s** stealing CPU/disk I/O during capture).
  - In completion itself, the worst Rust offenders aren't `#`/`=` (already 10 ms warm) — they are `&`/`*`/`!`/`~`/`((`/`[[` (**250–837 ms**, up to 2.75 MB JSON) and `capture-related` (**267–549 ms**).
- **Adjusted requirement:** Treat the **entire interactive capture loop** (panel show → alias rewrite → parse → MainActor diff → completion across *all* sigils → preview → settled related check → post-submit background refreshes) as one unified latency budget.

#### Adjustment 2 — Require Coordinated Changes Across Both `bob-cli` and `bob-mac-capture`
- **Original framing:** Implies a single unified optimization pass (easy for an agent to treat as purely Rust-side).
- **Why adjust:** Even if `bob capture-complete` for `#` and `=` took **0 ms**, Bryan would still wait **~200–240 ms** on `/` → `#` because of `bob-mac-capture`'s 130 ms post-rewrite debounce gap + 60–90 ms `@MainActor` SwiftUI stall. Conversely, fixing Swift scheduling alone still leaves `@sase new` preview at **1.64 s** and `+` completion at **141–201 ms**.
- **Adjusted requirement:** Every phase must land coordinated `bob-cli` and `bob-mac-capture` changes (with additive, backwards-compatible JSON fields so `decisions:bob-cli-releases-ride-a-daily-train` never blocks either repo).

#### Adjustment 3 — Upgrade the Decision Memory from General Guidance into Hard Budgets, Structural Invariants, and Paired Mechanical CI Guardrails
- **Original framing:** "Add an excellent decision memory that helps make sure that future agents keep performance in mind when working on the capture panel."
- **Why adjust (sharpest critique):**
  1. **A decision memory alone does not stop regressions.** `decisions:decision-rules-are-read-at-planning-time` explicitly warns that compliance is social, and `decisions:similar-tasks-are-a-settled-heads-up` **already wrote a hard 50 ms performance rule** — yet `capture-related` silently regressed to **267–549 ms** because no test enforced it!
  2. **Vague reminders ("keep performance in mind") fail the Bob decisions rubric.** The `decisions` web requires falsifiable claims, rejected alternatives, costs, and reopen triggers — not admonitions. And putting it in core memory (`gotchas.md`) would waste tokens on every unrelated turn.
- **Adjusted requirement:**
  - Add ONE sharp, falsifiable record in the `decisions` web (`decisions:capture-panel-stays-within-latency-budgets`) specifying **hard per-lane Mac p95 budgets** and **five non-negotiable structural invariants** (Section 5).
  - **Pair it with mechanical CI enforcement in the same change**, extending the exact pattern `bob-cli` already pioneered (`FULL_ROOT_SCAN_COUNT` in `src/native/pomodoro_themes/scan.rs:50`, `THEME_CATALOG_LOADS` in `src/native/capture/budget.rs:57`, `catalog_walks` in `src/native/capture/dependencies.rs:84`): assert bounded file-open/scan counts and 1,000-line-note linear scaling in `cargo test`, plus add per-context completion signpost metadata and an automated Mac signpost summary script so regressions are caught on the first PR.

#### Adjustment 4 — Defer Transport Replacement (`bob capture-serve` Daemon) Behind a Measured Post-Fix Gate
- **Potential temptation:** Jump straight to rewriting `bob-mac-capture` → `bob-cli` communication into a persistent background worker or Rust FFI library because "spawning a process per keystroke sounds slow."
- **Why adjust:** Empirical data refutes that hypothesis as the primary cause: process spawn + JSON parse is **6.8–11.8 ms** on Bryan's M1 MacBook, while the measured bugs are **60–2,754 ms**. A persistent worker would fix **none** of Bottlenecks 1, 2, 5, 6, or 7 while adding resident RAM pressure on an 8 GB machine already using 5.75 GB of swap, cache-coherence bugs with external editors/Obsidian/CLI writes, and crash/restart lifecycle complexity.
- **Adjusted requirement:** Keep the subprocess contract (`decisions:mac-capture-is-a-thin-client`) through Phases 1 and 2; only reopen the transport clause for a stdio worker (`bob capture-serve`) if post-Phase-2 Mac `OSSignpost` p95 still misses the budgets.

---

## 4. Architecture & Implementation Options Comparison

| Option | Description | Expected Mac p95 (Keystroke → Picker / Preview) | Pros | Cons / Risks on 8 GB M1 Mac | Interaction with Governing Decisions |
|---|---|---|---|---|---|
| **Option A (Recommended): Fix Root Causes + Warm Thin-Client Snapshots (Phases 1–2)** | Fix all 7 Rust/Swift bottlenecks; patch caches incrementally instead of deleting; narrow `@MainActor` SwiftUI state; add app-memory stale-while-revalidate snapshots for open tasks (`+`/`:`/`/`) & types (`#`/`=#`); default `&`/`~`/`((` to open-first payloads. | **Picker:** < 16 ms (warm cache hit), 15–80 ms refresh<br>**Parse:** ~10 ms<br>**Preview:** 15–40 ms | Eliminates 80–95% of real latency with lowest complexity; zero permanent background RAM; zero cache-coherence state machine; also speeds up CLI `bob capture` everywhere; strictly additive JSON changes. | Still pays ~8–10 ms subprocess spawn on `parse` and `dry-run` (acceptable at < 15 ms parse / < 45 ms preview, though sets a hard ~10 ms floor). | **100% aligned** with `decisions:mac-capture-is-a-thin-client`, `decisions:hidden-walk-marks-refresh-on-show`, and `decisions:bob-cli-releases-ride-a-daily-train`. |
| **Option B (Conditional Phase 3): Stdio Worker (`bob capture-serve`)** | Long-lived JSON-RPC child process owned by `BobMacCapture` over stdin/stdout keeping parsed `VaultSnapshot`, drawer/theme caches, and note indexes in RAM; invalidated via FSEvents or per-request stat check. | **Picker:** < 10 ms<br>**Parse:** 1–3 ms<br>**Preview:** 5–20 ms | Removes 7–10 ms spawn floor and avoids re-deserializing 6.6–7.6 MB disk caches per call; stays process-isolated from Swift. | **Fixes zero Swift MainActor/UI bugs and zero $O(L^2)$ bugs** unless Option A is done first; adds resident memory on 8 GB RAM (5.75 GB swap); cache invalidation bugs against Obsidian/git/CLI edits; restart/hang supervision; duplicates CLI vs daemon code paths. | **Reopens** the transport clause of `decisions:mac-capture-is-a-thin-client` (requires explicit superseding or amended record). |
| **Option C (Rejected): Rust FFI (`staticlib` / UniFFI)** | Link `bob-cli` core directly into `BobMacCapture.app` as a C/Swift FFI library. | **Parse:** < 1 ms<br>**Preview:** 5–15 ms | Zero IPC/serialization overhead. | Severe build/release coupling (breaks independent `bob` daily release train vs macOS app builds); Rust panic/abort crashes whole menu-bar app; duplicates memory resident in app; painful macOS CI matrix. | **Violates** `decisions:mac-capture-is-a-thin-client` and complicates `decisions:bob-cli-releases-ride-a-daily-train`. |
| **Option D (Rejected): Port Grammar / Completion to Swift** | Re-implement capture parsing, alias rewrites, or completion indexing natively in Swift. | < 5 ms UI | Instant local execution. | Guaranteed semantic drift against `bob-cli` grammar, alias rules, and task decay/theme semantics; doubles maintenance surface for every future capture feature. | **Directly violates** `decisions:mac-capture-is-a-thin-client`. |

```mermaid
---
title: "When should Bob escalate from subprocess fixes to a worker?"
accTitle: "Phased capture performance escalation path"
accDescr: "Phased decision flow from Phase 1 root-cause fixes and Phase 2 warm snapshots to a Mac p95 gate and conditional Phase 3 stdio worker."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 12
    wrappingWidth: 215
---
flowchart TD
  P1["`**Phase 1: Fix root causes**<br/>Rust cache/scan bugs + Swift MainActor`"]
  P2["`**Phase 2: Warm thin client**<br/>App snapshots + open-first payloads`"]
  GATE{{"`**Mac p95 within budgets?**`"}}
  DONE["`**Keep subprocess design**<br/>Thin-client decision holds`"]
  P3["`**Phase 3: bob capture-serve**<br/>Stdio worker; reopen thin-client`"]
  P1 ==>|"80-95% drop"| P2
  P2 ==>|"measure signposts"| GATE
  GATE -->|"Yes (expected)"| DONE
  GATE -.->|"No (missed budget)"| P3
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class P1,P2 focus
  class GATE decision
  class DONE outcome
  class P3 focus
  class P3 proposed
```
*Caption: Execute Phase 1 root-cause fixes and Phase 2 warm thin-client snapshots first, then gate any persistent `bob capture-serve` worker strictly on measured Mac `OSSignpost` p95 budgets. (Rendered with Mermaid CLI 12.0.0: 574 × 860 px, fit 100.0%.)*

---

## 5. Proposed Decision Memory & Paired Mechanical Guardrails

Per `/sase_memory_write`, the new decision record belongs in the on-demand `decisions` memory web (not in core `gotchas.md`) so every future plan touching capture, preview, completion, or Mac Capture pulls it in when reading `roster:decisions`.

### 5.1 Draft Decision Record: `decisions:capture-panel-stays-within-latency-budgets`

> **Keyword:** `capture-panel-stays-within-latency-budgets`  
> **Applies to:** `bob-cli` (`capture-parse`, `capture-rewrite`, `capture-complete`, `capture --dry-run`, `capture-related`, `capture/commit`, and their backing caches/scanners) and `bob-mac-capture` (`CapturePanelModel`, `CapturePanelView`, `CapturePanelController`, `RefsLibrary`, and vault watcher refresh scheduling).
>
> **Claim:** Every keystroke-hot capture path must stay within explicit M1 MacBook p95 latency budgets and obey five structural invariants, enforced by CI read-count/large-note regression tests and macOS `OSSignpost` measurements — not prose reminders alone.
>
> **Latency Budgets (Bryan's M1 MacBook Pro, warm vault, ~7k files):**
> - `panel-order` (hotkey show): **p95 ≤ 60 ms** (baseline: 244 ms p95, 303 ms max)
> - `rewrite` (sigil alias): **p95 ≤ 15 ms**, handoff to `parse` **≤ 10 ms** (baseline: 9.3 ms rewrite + 130 ms dead gap)
> - `parse` (including immediately post-commit): **p95 ≤ 25 ms** (baseline: 1,703 ms p95, 2,477 ms max)
> - `@MainActor` UI diff per `parse`: **p95 ≤ 16 ms** (baseline: 60–90 ms)
> - `completion` UI open (warm snapshot for `@`, `#`/`=#`, `+`/`:`/`/`, `//`): **p95 ≤ 20 ms**; fresh CLI refresh **p95 ≤ 40 ms** (`#`/`=`, `@`, `+`, `:`, `/`) and **p95 ≤ 80 ms** (`&`, `*`, `!`, `~`, `((`, `[[`)
> - `preview` (`bob capture --dry-run`): **p95 ≤ 50 ms** for new/appended tasks and **≤ 75 ms** for existing task links on 750+ line notes (baseline: 1,266 ms p95, 1,704 ms max)
> - `capture-related` (settled heads-up): **p95 ≤ 50 ms** (reaffirming `decisions:similar-tasks-are-a-settled-heads-up`; baseline: 498 ms p95)
>
> **Five Non-Negotiable Structural Invariants:**
> 1. **Zero uncached whole-vault scans on keystroke-hot commands.** `capture-parse`, `capture-complete`, `capture --dry-run`, and `capture-related` must never walk or read thousands of vault files outside `vault_cache` or narrow fingerprinted caches. Never read `Record`/`Notebook` files or `done/` archives when the query only needs open tasks or specific area keys.
> 2. **Patch caches on commit; never delete full-vault fingerprint caches.** `capture/commit.rs` (and any vault mutator) must update or mark-stale only the touched file entries in drawer, relation-label, and task caches — never `fs::remove_file` the whole cache and trigger a multi-second rebuild on the next keystroke.
> 3. **Preview work is linear in the touched note and scoped to the edit.** Never scan unchanged lines or unrelated `extra_targets` with $O(L^2)$ passes; compute comment/fence spans in a single $O(L)$ pass and early-exit mention mirroring when the draft delta adds/removes no `#^` links.
> 4. **Default completion payloads stay bounded (< 300 KB).** Never ship 5,000+ closed `done/` archive rows on default `&`/`~`/`((` opens; default to open tasks and load archive rows only on explicit query/toggle. Never issue duplicate unfiltered `captureComplete` calls when a warm snapshot or single response suffices.
> 5. **Protect `@MainActor` and keep hidden panels lazy.** Keep SwiftUI view invalidation narrow (never trigger full-panel layout from unrelated `@Published` mutations on every keystroke), avoid re-debouncing after programmatic alias rewrites, and extend `decisions:hidden-walk-marks-refresh-on-show` to **all** hidden auxiliary panels (including `RefsLibrary`) so vault writes never trigger multi-second background scans while Capture is active.
>
> **Why this beat credible alternatives:**
> - *Vague "keep performance in mind" note:* Rejected because `decisions:decision-rules-are-read-at-planning-time` is advisory and `decisions:similar-tasks-are-a-settled-heads-up`'s 50 ms rule already silently regressed 10× without CI tests.
> - *Putting budgets in core memory (`gotchas.md`):* Rejected because core memory is paid on every unrelated turn; the `decisions` web is already mandatory before any capture or Mac Capture change.
> - *Immediate daemon rewrite:* Rejected as premature because subprocess spawn is 7–10 ms while actual bugs are 60–2,754 ms.
>
> **Cost:** Every new capture feature or completion context must include a file-open/scan-count or large-note regression test, and Mac UI features must keep observable state scoped rather than adding `@Published` properties to `CapturePanelModel`.
>
> **Reopens when:** Measured Mac `OSSignpost` p95 still misses any budget above *after* all five invariants hold (in which case consider a stdio `bob capture-serve` worker and amend `decisions:mac-capture-is-a-thin-client`), or vault size grows > 3× (~20,000+ notes) and cached `stat` sweeps exceed 30 ms.

### 5.2 Mechanical Guardrails to Pair with the Decision Record

`bob-cli` already established the exact test-harness pattern needed: thread-safe `AtomicUsize` / `VaultCounter` counters asserted directly inside `cargo test` (`FULL_ROOT_SCAN_COUNT` in `src/native/pomodoro_themes/scan.rs:50`, `THEME_CATALOG_LOADS` in `src/native/capture/budget.rs:57`, `catalog_walks` in `src/native/capture/dependencies.rs:84`). Extend this pattern rather than inventing fragile wall-clock CI benchmarks (which flake on GitHub runners):

1. **Deterministic I/O & scan-count unit tests (`bob-cli`):**
   - Assert `capture-parse` performs **0 drawer catalog loads** on drafts without drawer/note-bullet syntax, and **≤ 2 file reads** immediately after `bob capture` commit (proving incremental cache patching).
   - Assert `capture --dry-run` on a synthetic **1,000-line target note with 100 existing `#^` links** triggers `0` `extra_targets` reads when the draft contains no `#^` link, `FULL_ROOT_SCAN_COUNT == 0`, `THEME_CATALOG_LOADS ≤ 1`, and completes well under a generous CI ceiling (e.g. < 100 ms debug / < 25 ms release) to catch $O(L^2)$ regressions immediately.
   - Assert `capture-complete` for `+`, `:`, `/`, and `capture-related` opens **0 `Record`/`Notebook` files** and **0 `done/` archive files**, and that default `&`, `*`, `!`, `~`, `((`, `[[` stay under strict vault-cache-backed open budgets and payload-size caps (< 350 KB).
2. **Swift scheduling & state tests (`bob-mac-capture`):**
   - Unit-test that `applyNativeRewrite` schedules analysis with **0 ns debounce** (no double-debounce gap).
   - Unit-test that `RefsLibrary.handleWatcherChange()` marks dirty without spawning `bob ref list` while the Refs panel is hidden (mirroring `WalkAttentionStore`'s existing hidden-panel tests).
   - Unit-test that typing `+a` / `:a` issues at most **1** `captureComplete` call when warm (no redundant `cursor: r.start` refetch).
3. **Enhanced `OSSignpost` observability + one-command Mac verification script:**
   - Tag `CaptureSignpost` `"completion"` intervals with the completion context kind (`task_type`, `parent_task`, `task_link`, `dep_task`, `wikilink_note`, etc.) and add a dedicated `"apply-parse-ui"` signpost around `applyParse` so `@MainActor` UI stalls are directly separated from `bob` subprocess wall time.
   - Add a small dev script (e.g. `scripts/dev/capture-perf-report`) in `bob-mac-capture` that queries `/usr/bin/log show --signpost` and prints the p50/p95 table against the decision record's budgets.

---

## 6. Recommended Phased Implementation Plan

### Phase 1 — Fix the 7 Verified Root Causes (Highest ROI, Zero Breaking Changes)

#### `bob-cli` Workstream
1. **Incremental cache patching + lazy drawer loading (fixes 2.75 s / 7.4 s livelock):**
   - Replace `invalidate_drawer_catalog` / `invalidate_scan` (`src/native/capture/commit.rs:91-92`) `fs::remove_file` calls with **per-path patch-or-mark-stale** updates for only the files written by the commit.
   - Make `capture_parse.rs:141-142` load the drawer catalog **lazily** — only when the draft actually contains drawer/note-bullet syntax — and serve stale drawer/relation-label snapshots while revalidating asynchronously or via explicit mtime check rather than blocking keystrokes on a 60 s full-vault TTL sweep.
2. **Linearize `comment_spans` & edit-scope `plan_mention_mirrors` (fixes 1.0–1.64 s previews):**
   - In `src/native/task_relations/mentions.rs:108-131,348-391`, precompute `%%` comment spans for each file in **one linear $O(L)$ forward pass** carrying multiline comment state, skip mention scanning on lines without `#^`, and cache `block_ids_in_markdown` counts per target file instead of re-running inside `id_counts_for` (`L189`).
   - In `src/native/capture/relations_mentions.rs:47-93`, short-circuit early when the diff between pre- and post-edit lines in `written` neither adds nor removes `#^` links; only load `extra_targets` referenced by *changed* lines, and never scan `extra_targets` as sources since `tracked_pairs` discards them.
3. **Eliminate full-root scans & redundant reads in task-link previews (fixes 236 ms / 2,269 opens):**
   - Switch `CaptureTaskThemeContext::load_catalog` (`src/native/capture/task_theme.rs:1366`) and `budget.rs` to pass the touched area keys (`Catalog::load_for_keys` → `scan_root_areas_for_keys`, `src/native/pomodoro_themes/scan.rs:190`), or cache root area frontmatter in `vault_cache`.
   - Reuse a single `Catalog`, single `obsidian-tasks-plugin/data.json` read, and scoped dependency resolution (avoiding `NoteCatalog::walk` at `capture/dependencies.rs:155` unless an unresolved bare note link actually requires full-vault resolution).
4. **Fix `capture-complete` & `capture-related` vault scanning (fixes 134–837 ms completions & 549 ms related):**
   - Add a **task-notes-only, read-only** target discovery path (`SnapshotCachePolicy::ReadOnly`, skipping `RecordContext`/`RecordCatalog` and `Notebook` files completely) for `capture_link_tasks.rs:114` (`+`, `:`, `/`) and `capture_related/corpus.rs:98`.
   - Reuse `vault_cache` (`tasks.json` / `snapshot-facts.json` read-only) in `capture_dependency_tasks.rs:113` (`&`, `*`, `!`, `~`, `((`) and `capture_links.rs:217` (`[[`) instead of raw 6,000-file walks; skip `done/` entirely for `*` and `!`.
   - Deduplicate `capture-related`'s double vault walk (`corpus.rs:98,280`) into a single cached snapshot read, bringing `capture-related` back below **35 ms** (inside `decisions:similar-tasks-are-a-settled-heads-up`'s 50 ms gate).
   - Decouple `pomodoro_themes` `SWEEP_INTERVAL_SECS = 60` (`pomodoro_themes/cache.rs:15`) from interactive `#`/`=#` completion: serve the cached catalog immediately (or check only today's daily note mtime) so `#`/`=#` stays < 15 ms consistently.

#### `bob-mac-capture` Workstream
5. **Break the 60–90 ms `@MainActor` SwiftUI bottleneck:**
   - Extract hot keystroke state (draft parse tokens, picker rows, preview card model, agenda/walk strips) out of the 94-`@Published` `CapturePanelModel` monolith into fine-grained `@Observable` / isolated sub-models so `applyParse` only invalidates the editor/status strip rather than re-evaluating all 8,291 lines of `CapturePanelView`.
   - Ensure `CaptureSignpost.measure` (`Signposts.swift:67`) and `BobProcessClient` JSON decoding execute off `@MainActor` (detached/`nonisolated` decode, hopping to `@MainActor` only for the minimal state diff).
6. **Eliminate alias double-debounce, serial blocking, and double `captureComplete`:**
   - In `applyNativeRewrite` (`CapturePanelModel.swift:23130`), pass `debounceNanoseconds: 0` (immediate analysis handoff after rewrite), cutting ~130 ms off every `/` → `#`, `,` → `+`, `;` → `:`, `=` → `~` gesture.
   - Start `capture-complete` and `capture --dry-run` in parallel as soon as `capture-parse` finishes (without waiting for SwiftUI layout), and eliminate the redundant second `captureComplete(draft, cursor: r.start)` call (`L10818–L12156`) by filtering locally against the active/cached candidate snapshot.
7. **Fix `panel-order` (186–303 ms) and hidden `refs-refresh` storms (1.90–2.50 s):**
   - Gate `RefsLibrary.handleWatcherChange()` (`RefsLibrary.swift:479-485`) on Refs panel visibility (mark dirty when hidden, refresh on show — matching `decisions:hidden-walk-marks-refresh-on-show`), and stagger/defer non-visible post-submit refreshes in `AppDelegate.swift:1255-1258`.
   - Profile and optimize `CapturePanelController.swift:529-540,774`: avoid redundant `setFrame(display: true)` / full layout passes when cached content metrics haven't changed since the panel was last hidden, targeting `panel-order` p95 ≤ 60 ms.

### Phase 2 — Warm Thin-Client Snapshots & Bounded Payloads
1. **App-memory stale-while-revalidate caches for open tasks & types (`bob-mac-capture`):**
   - Generalize `NoteGotoSnapshotStore`'s proven pattern to hold warm in-memory snapshots of:
     - **Task types** (`#`/`=#`, 7 rows, 2.2 KB) — refreshed on startup, vault config change, or post-commit.
     - **Open tasks** (`+`, `:`, `/`, `!`, `*` — ~609 rows, ~250 KB) — refreshed lazily via `VaultTargetWatcher` when the panel is idle or post-commit.
   - Pressing `+`, `:`, `#`, or `=` renders the picker in **< 16 ms (one frame)** from the warm snapshot and silently reconciles if a background `bob capture-complete` returns a diff — preserving `bob-cli` as single source of truth (`decisions:mac-capture-is-a-thin-client`).
2. **Open-first payloads for archive-capable sigils (`bob-cli` + `bob-mac-capture`):**
   - Default `&`, `~`, and `((` completions to **open tasks first** (~250 KB instead of 2.38–2.75 MB) with an additive opt-in flag (`--include-closed`) fetched only when the user types a query with no open match or toggles closed history.
3. **Optional additive compound step (`bob capture-step` or `capture-parse --with-complete`):**
   - Only if Phase 1+2 telemetry still shows the sequential `parse` → `complete` spawn gap (~10 ms) as visible.

### Phase 3 — Conditional Escalation (`bob capture-serve` Stdio Worker)
- **Trigger condition:** Re-run the Mac `OSSignpost` suite after Phases 1 and 2 on Bryan's M1 MacBook. **Only** if p95 still misses any budget in Section 5.1 — and the remaining time is genuinely dominated by subprocess spawn + `vault_cache` JSON deserialization rather than Rust algorithms or Swift UI — introduce a single-flight JSON-RPC stdio child worker (`bob capture-serve`) with a bounded idle timeout/RSS cap and explicitly amend `decisions:mac-capture-is-a-thin-client`.

---

## 7. Expected End-to-End Impact Summary

| User Action (M1 MacBook Pro) | Measured Today | After Phase 1 | After Phase 2 | Budget Gate |
|---|---:|---:|---:|---:|
| Hotkey show (`panel-order`) | 186 ms p50 / **303 ms max** | ~40–60 ms | ~40–60 ms | **≤ 60 ms** |
| First keystroke after commit (`parse`) | **2,754 ms** (**7.4 s** livelock) | **~10–15 ms** | **~10–15 ms** | **≤ 25 ms** |
| Type `/` → `#` (type completion via alias) | **200–260 ms** (100 ms on sweep) | **~25–35 ms** | **< 16 ms UI** | **≤ 20 ms UI / ≤ 40 ms CLI** |
| Type `+` or `:` (vault task completion) | **141–201 ms** (+ MainActor stall) | **~25–40 ms** | **< 16 ms UI** | **≤ 20 ms UI / ≤ 40 ms CLI** |
| Type `&`, `*`, `!`, `~`, `((`, `[[` | **250–837 ms** (up to 2.75 MB) | **~40–90 ms** | **< 16 ms UI** / **≤ 60 ms CLI** | **≤ 80 ms CLI** |
| Preview `@bob new` / `@sase new` | **985–1,639 ms** | **~15–35 ms** | **~15–35 ms** | **≤ 50 ms** |
| Preview `@bob:speed-up-capture` (task link) | **236–270 ms** | **~25–50 ms** | **~25–50 ms** | **≤ 75 ms** |
| Settled similar tasks (`capture-related`) | **267–549 ms** | **~25–35 ms** | **~25–35 ms** | **≤ 50 ms** |
| Hidden Refs watcher churn during capture | **1,905–2,505 ms** | **0 ms** (deferred) | **0 ms** (deferred) | **0 ms while hidden** |

---

## Verification & Evidence Index

- **Production telemetry:** macOS unified logs on `Kellys-MacBook-Pro.local` (`subsystem == "org.bobs.bob-mac-capture"`, 2026-12-01 to 2026-12-02, 911 signposts across live interactive sessions).
- **Controlled benchmarks & profiling:** 24 `capture-complete` contexts, 23 `capture-parse` draft shapes, 10+ `capture --dry-run` shapes, cold `XDG_CACHE_HOME` runs on M1 MacBook; `strace -f -c` syscall audits and `gdb` live backtraces / `openat` catchpoints on Linux (`apollo`).
- **Key source citations:**
  - `bob-cli`: `src/native/capture/commit.rs:91-92`, `src/native/capture_drawers.rs:218,378-386,406`, `src/native/relation_labels/scan.rs:384-386`, `src/native/capture_parse.rs:138-142`, `src/native/capture/relations_mentions.rs:47-93,329-396`, `src/native/task_relations/mentions.rs:108-131,189,348-391`, `src/native/pomodoro_themes/scan.rs:50,186-245`, `src/native/pomodoro_themes/mod.rs:441-449`, `src/native/pomodoro_themes/cache.rs:15,127,387`, `src/native/capture/task_theme.rs:1363-1385`, `src/native/capture/budget.rs:57-72,110,192,368-381`, `src/native/capture/dependencies.rs:84,154-155`, `src/native/capture_link_tasks.rs:114-123`, `src/native/capture_dependency_tasks.rs:113`, `src/native/capture_links.rs:217`, `src/native/capture_related/corpus.rs:98,280`.
  - `bob-mac-capture`: `Sources/BobMacCapture/CapturePanelModel.swift:2101,10818-12156,21955-21964,22912-23139,25154`, `Sources/BobMacCapture/CapturePanelView.swift`, `Sources/BobMacCapture/CapturePanelController.swift:529-540,671,774`, `Sources/BobMacCapture/Signposts.swift:7,67`, `Sources/BobMacCapture/Refs/RefsLibrary.swift:479-485,768-813`, `Sources/BobMacCapture/AppDelegate.swift:1255-1290`, `Sources/CaptureCore/BobProcessClient.swift:2231-2244`, `Sources/CaptureCore/CaptureTargetsCache.swift`, `Sources/CaptureCore/NoteGotoSnapshotStore.swift`, `Package.swift:23`.
