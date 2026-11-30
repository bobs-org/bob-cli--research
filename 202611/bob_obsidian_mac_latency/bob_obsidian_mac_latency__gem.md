# Diagnosing and Speeding Up Bob Operations in Obsidian on macOS

**Date:** 2026-11-30  
**Scope:** End-to-end performance investigation across `bob-cli` (v0.6.0), `bob-plugins` (12 deployed custom plugins + 1 deprecated duplicate), `bob-mac-capture`, `chezmoi` macOS automation (`launchd`, `cron`, shell env), and the live Bob Obsidian vault (`~/bob`).  
**Measurement host:** Empirical `bob` timings, `strace` syscall profiles, and vault inventories were measured against the synced `~/bob` vault on `apollo` (Linux x86-64, warm page cache). macOS-specific amplification factors were derived from the exact `chezmoi` macOS configuration, `bob-mac-capture` Swift sources, and `bob-cli` / Obsidian code paths.

---

## Executive Summary

Bob operations in Obsidian on the MacBook have degraded **recently** because three forces compounded simultaneously during October–November 2026:

1. **Explosive plugin surface growth in `bob-plugins` ("lately").** Over the last 60 days, `bob-plugins` absorbed `+461,584` insertions (`+401,997` in November alone across 847 commits). Custom Bob plugins now ship **17.35 MB of unminified JS** (`22.14 MB` total with third-party plugins) into Obsidian's single renderer thread, registering **102 CodeMirror 6 extensions** (`86 ViewPlugin`s + `16 StateField`s; 46 in `bob-ledger-tools` alone), **32 Markdown post-processors**, **102 event listeners in `bob-ledger-tools` alone**, **13 `setInterval` timers**, and **6 `MutationObserver`s** — including a **Nov 28, 2026 document-wide `MutationObserver` on `document.documentElement`** (`240wg-plugin-cabinet-absorb-editor.js:461-476`) that runs a synchronous full-DOM `document.querySelector(...)` on *every DOM mutation anywhere in Obsidian*.
2. **Uncached, redundant multi-pass vault scans and a 210× `gdate` subprocess bug in `bob-cli`.** Almost every `bob` subcommand invoked by Obsidian plugins (Property Cards, Cabinets, Stats, Day/Period Strips, Reading Board, Property Editor) and `bob-mac-capture` (`walks`, `ref list`) re-opens and re-parses **6,000–20,000 vault files from scratch** on every call — **single-threaded and uncached** (contrast `bob logs list`, whose XDG mtime cache delivers an **89× speedup**: `6,234 ms` cold → `70 ms` warm). Worst offenders measured on fast Linux:
   - `bob props show bob.md -f json`: **1,430–1,457 ms**, **18,882 vault opens (3× full vault scan)**, **74,985 syscalls** — to inspect one file.
   - `bob ref list -s ready,next,wip -A -f json`: **865–1,143 ms**, **19,988 vault opens (3× full vault scan)**, **87,136 syscalls**.
   - `bob plan -f json`: **750–858 ms**, **15,474 vault opens (2× full vault scan, including 2,382 opens of `_generated/`)**.
   - `bob projects list -f json`: **650–771 ms**, **12,326 vault opens (2× full vault scan)** **plus 210 external `date`/`gdate` child-process spawns** triggered by `export DATE="gdate"` in `chezmoi/home/dot_profile:141` (`env.rs:483-496` + `projects/scan.rs:139`). Clearing `DATE` alone cuts `bob projects list` from **770 ms → 350 ms** on Linux and saves **1–3+ seconds per call on macOS** (`posix_spawn` + `dyld` + AMFI/XProtect on Homebrew `/opt/homebrew/bin/gdate`).
3. **macOS-specific multipliers and unfiltered vault bloat.** On macOS APFS, `openat`/`stat` syscalls are 3–10× slower than Linux ext4 page cache (TCC, Endpoint Security, XProtect, case-insensitive lookup). Simultaneously:
   - Mac-only LaunchAgent `com.bbugyi.bob-vault-sync` polls **`bob vault-sync -q` every 15 seconds** (240×/hr; Linux uses `inotifywait`) on a **2.3 GB `.git` repository** (`3,495` loose objects / `109 MiB`, `31` packfiles, `14,763` commits), holding exclusive **`bob_sync.lock`** across `git status` and network `git ls-remote` (`899 ms` no-op on wired Linux; `1–2+ s` on MacBook Wi-Fi) — stalling Obsidian `bob` writes (`LOCK_WAIT = 3s`).
   - Mac-only `bob tick` cron (`*/5 * * * *`, newly running `snooze` every 5m and settled `tidy` every 15m since Nov 29) and `bob-mac-capture`'s `FSEvents` watcher (`bob walks` + `bob capture-pomodoros`) add concurrent vault scans and lock contention on every Obsidian edit.
   - `~/bob/.obsidian/app.json` defines **zero `userIgnoreFilters`**, forcing Obsidian, Dataview, Obsidian Tasks, and Metadata Menu to index **10,174 files / 4.7 GB** — including `old_lib/` (`1.4 GB`), `lib/` (`839 MB`), `_generated/` (`1,131 .md` files, 0 tasks), `2023–2025/` (`2,442` historical daily notes, 0 tasks), and `done/` (`4,067` archived done `#task` lines = **67% of all tasks**, versus only `612` real open tasks). Meanwhile, deprecated `bob-copy-chips` (`174.5 KB`) is still enabled alongside `bob-chips`, and `obsidian-linter` runs `lintOnSave: true` solely for `add-blank-line-after-yaml`.

---

## 1. Empirical Baseline: Where the Time Actually Goes

### 1.1 Vault & Plugin Footprint (`~/bob`, measured 2026-11-30)

| Component | Measured Size / Count | Why It Hurts Obsidian on macOS |
|---|---:|---|
| Total vault footprint | `~4.7 GB` (`10,174` non-`.git` files; `7,576 .md`) | Zero `userIgnoreFilters` in `.obsidian/app.json`; Spotlight (`mds_stores`) also watches if unexcluded |
| `~/bob/.git` | `2.3 GB` (`14,763` commits, `3,495` loose objects = `109 MiB`, `31` packs) | Hit by `bob vault-sync` **every 15 s** on Mac (`git status` = `51 ms` on Linux, slower on APFS) |
| Archival / non-active trees | `old_lib/` `1.4 GB`, `lib/` `839 MB` (`202 .md`), `_generated/` (`1,131 .md`), `2023–2025/` (`2,442 .md`), `ref/` (`1,392 .md`), `_meta/` `26 MB`, `img/` `102 MB` | Indexed by Obsidian, Dataview (`excludedFolders: ["_conflicts"]` only), Metadata Menu (`[]`), Tasks, and `bob-cli` |
| `#task` distribution | `6,066` total (`4,067` in `done/` = **67%**); `612` real active open tasks (`608` `<root>` + `4` `2026/`) | `done/` is NOT excluded in Obsidian Tasks or `dash.md`, tripling Tasks memory & linear `isBlocked(all)` scans |
| Deployed custom Bob plugins | `17.35 MB` unminified JS (`bob-ledger-tools` `8.14 MB` / `224,223` lines; `bob-navigation-hotkeys` `5.28 MB` / `158,237` lines; `task-status-cycler` `1.54 MB`; `block-id-prompt` `781 KB`; dead `bob-copy-chips` `174.5 KB`) | Parsed & compiled on Electron's main thread every launch/reload (`22.14 MB` across all 21 plugins); `bob-copy-chips` duplicates `bob-chips` |
| `bob` binary (`/home/bryan/.cargo/bin/bob`) | `88 MB` (unstripped release build, no `lto`/`strip`) | Larger mmap/dyld/AMFI/XProtect verification overhead on macOS spawns |

### 1.2 Recent Change Velocity ("Lately")

| Repo | Last 30 Days (`2026-11-01`–`11-30`) | Key Performance-Relevant Additions |
|---|---:|---|
| `bob-plugins` | `847` commits (`+401,997 / -144,628` in `main.js`; `+461,584` since Oct 1) | Property Cards + 6 Cabinets (`areas`, `projects`, `notebooks`, `albums`, `prose`, `records` with `open_up_to: 5`), Nov 28 global `MutationObserver` on `documentElement`, Prose Card & outline deks, Snooze cards, 54 `setup*()` subsystems in `bob-ledger-tools`, `bob-chips` (while `bob-copy-chips` remained enabled) |
| `bob-cli` | `1,029` commits | `bob props show`/`update` (18,882-open 3× scan), `bob walks`, `bob tick` snooze (5m) + settled `tidy` (15m, Nov 29), Prose summaries, capture directives |

### 1.3 `bob` CLI Subcommand Latency & Syscall Profiles (Measured on Linux `apollo`, Warm Cache)

> **macOS translation:** On Linux `apollo`, all `~6,000–7,500` `.md` files sit in warm kernel page cache (`4–6 µs` per `openat`/`statx`). On macOS APFS with TCC/XProtect/Endpoint Security and `DATE=gdate` (`/opt/homebrew/bin/gdate`), expect **2.5×–5× higher wall-clock latency** for high-openat and multi-spawn commands.

| Command | Triggered By | Wall Time (Linux) | Vault `openat` | Total Syscalls | Child `execve` | Primary Root Cause |
|---|---|---:|---:|---:|---:|---|
| `bob logs list --format json` | `bob-ledger-tools` startup prefetch & log recall | **6,234 ms** cold → **70 ms** warm | — | — | 0 | **Proof point:** XDG mtime cache (`log_history/scan.rs`) gives **89× speedup** |
| `bob props show bob.md -f json` | Property capability probe, Property Editor open, `update -d` (every 250 ms while typing!) | **1,430–1,457 ms** | **18,882** (3× vault) | **74,985** | 0 | Unconditional `RecordContext::discover` (1×) + `contract::Context` `VaultSnapshot::load` (2×) + `scan_capture_targets` (3×); single-threaded |
| `bob props show 2026/20261130.md` / `dash.md` | Same, on non-area/project notes | **422–427 ms** | ~6,300 (1× vault) | ~25,000 | 0 | Still runs `RecordContext::discover` even for daily/plain notes |
| `bob ref list -R all -A -f json` | `bob-mac-capture` Refs panel | **950–1,241 ms** | ~20,000+ (3× vault) | 87,000+ | 2× `date` | `RefTaskIndex` + `scan_capture_targets` + `blocked_by` = 3 vault walks; **1.50 MB** JSON |
| `bob ref list -s ready,next,wip -A -f json` | `bob-ledger-tools` Reading Board | **865–1,143 ms** | **19,988** (3× vault) | **87,136** | 2× `date` | Same 3× vault walk despite active-state filter |
| `bob freshness -f json` | CLI / review tools | **1,089 ms** | ~8,000+ | ~32,000 | `date` | Single-threaded `RichTaskIndex::read` incl. `_generated/`, `2023–2025/`, `ref/`, `done/` |
| `bob walks -f json` | `bob-mac-capture` on vault changes (`2 s` visible / `10 s` hidden) | **890–1,031 ms** | **8,107** (`1,211` `_generated/`) | **32,223** | 3× `date` | Single-threaded `RichTaskIndex::read` + `bank` scan, uncached |
| `bob plan -f json` | CLI / plan checks | **750–858 ms** | **15,474** (`2,382` `_generated/`) | ~60,000 | 3× `date` | `plan_budget/mod.rs:562-565` calls `dataview::query_matching_descriptions` **twice** (`NEXT` + `PENDING`), scanning entire vault twice |
| `bob projects list -f json` | `bob-ledger-tools` Projects cabinet/catalog (`300 ms` debounce) | **650–771 ms** (**350 ms** w/o `DATE`) | **12,326** (2× vault) | **56,860** | **210× `date`** (`4,621` `execve`) | `projects/scan.rs:139` calls `current_datetime()` inside per-project loop; `env.rs:483-496` spawns `date`/`gdate` + reparses `config.yml` **210 times** + 2× vault scan |
| `bob records list -f json` | `bob-ledger-tools` Record cards/cabinets | **440–661 ms** | ~6,300 | ~25,000 | — | Single-threaded `VaultSnapshot::load`, uncached |
| `bob ready -f json` | CLI / ready checks | **609 ms** | ~8,000+ | ~30,000 | `date` | Single-threaded `RichTaskIndex::read`, uncached |
| `bob stats show -a -f json` | `bob-ledger-tools` Stats Dash & Day Strip (`metadataCache.on("changed")`) | **470–569 ms** | **6,757** | **27,089** | 1× `date` | Zero on-disk cache; re-reads `2023–2025/` + `ref/` + `lib/` + `done/`; emits **523 KB** JSON |
| `bob periods show 2026-W49 -f json` | `bob-ledger-tools` Period Strip | **500–530 ms** | ~6,757 | ~27,000 | 1× `date` | Same uncached full-vault stats index |
| `bob albums list` / `notebooks list` / `areas list` | `bob-ledger-tools` Cabinets/catalogs | **360–423 ms** each | **6,101+** | **24,587+** | 1× `date` | Single-threaded `VaultSnapshot::load`, uncached |
| `bob bank list` / `gmail list` | `bob-ledger-tools` Bank / `bob-mail` | **433–462 ms** | ~6,000+ | ~24,000 | — | Uncached full-vault scan |
| `bob vault-sync -q` (no-op, 0 changed files) | Mac `launchd` **every 15 s** | **899 ms** | — | — | `git` | Holds `bob_sync.lock` during `git status` + network `git ls-remote origin refs/heads/master` |

---

## 2. Deep-Dive Findings by Layer

### 2.1 `bob-cli` Deep Findings

1. **The `DATE=gdate` / `current_datetime()` Subprocess & Config-Parse Storm (`src/native/env.rs:468-508`, `src/native/projects/scan.rs:139`, `chezmoi/home/dot_profile:141`).**  
   Bryan's dotfiles export `export DATE="gdate"` on macOS (`dot_profile:141`, `dot_hammerspoon/init.lua:711`) and `export DATE="date"` on Linux (`dot_profile:155`). `bob_env::current_datetime()` checks `var("DATE")`, fails to parse `"gdate"`/`"date"` as a fixed datetime string, and falls through to `date_command_datetime(&date_value, configured_timezone())` — which **both** re-reads and YAML-parses `~/.config/bob/config.yml` *and* spawns an external OS subprocess (`gdate "+%Y-%m-%d %H:%M:%S"`). Because `projects/scan.rs:139` calls `bob_env::current_datetime().date()` inside `parse_project()`, a single `bob projects list -f json` spawns **`gdate`/`date` 210 times** (`4,621` `execve` syscalls including `PATH` searches). Because `bobSpawnJson` (`236-plugin-stats-data.js:535`) passes `{ ...process.env }`, any Obsidian session launched from terminal/Hammerspoon (and every `bob-tick` / `bob-mac-capture` / shell call) pays this tax. Even without `DATE` set, `configured_timezone()` still re-reads `config.yml` on every call instead of caching it in a `OnceLock`.

2. **Triple & Double Full-Vault Scans Within Single Invocations.**
   - **`bob props show` (`src/native/props/cli.rs:489-515`, `props/contract/mod.rs:38-45`):** Unconditionally calls `RecordContext::discover(vault)` → `AlbumRegistry::discover` → `VaultSnapshot::load` (Scan #1: ~6,300 opens) *before* checking the target note's own frontmatter. For Area/Project/Ref notes (`bob.md`), `load_contract()` then calls `props::contract::Context::load(vault)` which calls `VaultSnapshot::load(vault)` a **second time** (Scan #2) and `scan_capture_targets(vault)` a **third time** (Scan #3) = **18,882 vault opens** (`1.45 s` on Linux).
   - **`bob ref list` (`src/native/ref_library/mod.rs:178,232`, `ref_tasks/walk.rs:202`):** Runs `RefTaskIndex::build_read_only` (Scan #1), `scan_capture_targets` (Scan #2), and `blocked_by::apply_blocked_by` (Scan #3) = **19,988 vault opens**.
   - **`bob plan` (`src/native/plan_budget/mod.rs:562-565`):** Calls `count_lane(bob_dir, NEXT_QUERY)` and `count_lane(bob_dir, PENDING_QUERY)`, each rebuilding `RichTaskIndex::read` from scratch = **15,474 vault opens** (2× scan).
   - **`bob projects list` (`src/native/projects/scan.rs`):** Scans the vault twice (`12,326` opens), completely single-threaded.

3. **Unfiltered & Single-Threaded Rust Walkers.**
   - `src/native/dataview/tasks/index.rs:155-168` (`TaskIndex::read`, used by `walks`, `plan`, `freshness`, `ready`) skips **only** dot-directories and `_conflicts`. It walks and reads all **1,131 `_generated/` files** (0 tasks), `old_lib/` (`1.4 GB` directory tree), `lib/` (`202 .md` files, 0 tasks), `2023–2025/` (`2,442` historical daily notes, 0 tasks), `ref/` (`1,392` files, 0 open tasks), and `done/` (`4,067` closed tasks) — single-threaded (`cpu=92%–100%`).
   - `src/native/notebooks/snapshot.rs:82-104` (`VaultSnapshot::load`, used by `props`, `areas`, `albums`, `notebooks`, `records`) reads every `.md` file in `ref/`, `2023–2025/`, `lib/`, etc. **single-threaded**, even though `src/native/worker_threads.rs` already exists and is used by `stats` and `ref_tasks`.

4. **Missing Shared Incremental Cache (Proven 89× Win Exists in-Tree).**
   - `src/native/log_history/scan.rs` caches per-note `(mtime_ns, size)` in `$XDG_CACHE_HOME/bob-cli/log-history`, cutting `bob logs list` from **6,234 ms → 70 ms**. `src/native/pomodoro_themes/cache.rs` caches yearly fingerprints (`58 ms`).
   - By contrast, `stats`, `periods`, `props`, `walks`, `plan`, `freshness`, `ready`, `ref list`, `projects`, `areas`, `albums`, `notebooks`, `records`, `bank`, and `gmail` have **zero on-disk incremental cache**, re-reading 6,000–20,000 untouched files (including immutable `2023/`–`2025/` daily notes) on every subprocess launch.

### 2.2 Obsidian Renderer & `bob-plugins` Deep Findings

1. **Nov 28 Document-Wide `MutationObserver` (`bob-ledger-tools/src/240wg-plugin-cabinet-absorb-editor.js:454-479`).**  
   Added in commit `2333aa72` (Nov 28, 2026) to detect when Find is opened, this installs a permanent, never-disconnected `MutationObserver` on `document.documentElement` with `{ childList: true, subtree: true }`. On *every DOM mutation anywhere in Obsidian* (every keystroke, CodeMirror span repaint, cursor blink, status bar tick, hover tooltip), it synchronously invokes `doc.querySelector(".document-search-container, .cm-panel.cm-search")` — traversing the entire Obsidian DOM tree whenever Find is closed (99.9% of the time). Five additional `MutationObserver`s exist on property-card/reading scopes (`240b`, `240e`, `240i`, `240q`, `142g`).

2. **CodeMirror 6 Extension Proliferation (102 Extensions; Full-Doc Scans & Per-Cursor-Move Rebuilds).**  
   Across `bob-plugins`, **86 `ViewPlugin`s + 16 `StateField`s** are registered (`46` `registerEditorExtension` calls in `bob-ledger-tools` alone, plus `block-id-prompt`, `bob-articles`, `bob-chips`, `bob-copy-chips`, `bob-navigation-hotkeys`, `task-status-cycler`, `bob-vim-yank-flash`, and third-party Vim/relative-line-numbers/Dataview/Tasks/Metadata Menu):
   - **13+ `ViewPlugin`s allocate `view.state.doc.toString()` or loop `1..doc.lines` without checking `view.visibleRanges`**: `275-plugin-today-marks.js`, `271i-plugin-gmail-open-hint.js`, `279-plugin-pomodoro-theme-chips.js`, `273-plugin-pomodoro-home-chips.js`, `291-plugin-gcal-events.js`, `220-plugin-heading-and-review.js`, `241ae/aj/d/g/hg/q` catalog/header plugins, `bob-articles/src/035-plugin-look.js`, `bob-mail/src/055-plugin-archive-banner.js`.
   - **10+ `ViewPlugin`s rebuild decorations on every `update.selectionSet`** (every Vim `j`/`k`/`h`/`l` motion!): `050-live-preview.js` (`bob-chips`), `241p-plugin-bank-marks.js`, `264-plugin-task-drawer-marks.js`, `264-plugin-task-reqs.js`, `268-plugin-ledger-type-marks.js`, `271i-plugin-gmail-open-hint.js`, `272d-plugin-block-mark-folds.js`, `278-plugin-relation-model.js`, `279-plugin-root-marks.js`, `291-plugin-gcal-events.js`.
   - ~25 separate per-line task/ledger mark `ViewPlugin`s each independently iterate the editor's visible lines on every update rather than sharing a single viewport pass.

3. **Event Amplification, Background `bob` Spawns, & Auto-Sync Lock Collisions.**
   - `bob-ledger-tools` registers **32 `vault.on` + 30 `metadataCache.on` + 40 `workspace.on` = 102 event listeners** (`54` `setup*()` calls in `170-plugin-lifecycle.js:713-754`).
   - Editing a note fires `metadataCache.on("changed")` across Stats (`bob stats show -a`, `523 KB` JSON), Day Strip, Period Strip (`bob periods show`), Reading Board (`bob ref list`, 19,988 opens), Projects (`bob projects list`, 210× `gdate`!), Areas (`bob areas list`), Notebooks (`bob notebooks list`), Albums (`bob albums list`), Bank (`bob bank ...`), and `task-status-cycler`'s `scheduleActiveEditorDependencyNormalize` + `scheduleVaultFileDependencyNormalize` (`110-plugin-lifecycle.js:125-134`, full-note line join + regex scan on every typing pause and disk modify).
   - **Automatic background git-locking syncs:** `241ab-plugin-projects-data-service.js:533`, `241a-plugin-notebook-data.js:704`, and `241m-plugin-album-data-service.js:458` schedule `bob projects sync` / `bob notebooks sync` / `bob albums sync` (`3,000 ms` after edits). Those commands acquire `bob_sync.lock`, run a full `vault-sync` pre-sync, commit, and rewrite catalog callouts — triggering Obsidian's entire file-modify cascade a second time!
   - **Property Editor preview spam:** `298c-plugin-property-update-session.js` debounces `bob props update -d` at **`250 ms`**, launching a `420–1,457 ms` (1×–3× vault-scan) `bob` process while typing in the property editor.
   - **Always-on timers:** `bob-command-mode/src/090-plugin.js:310` runs a **`250 ms` `setInterval`** forever even when zero commands are running; `bob-ledger-tools/src/170-plugin-lifecycle.js:697` runs `rerenderPlanBlocks()` every **`5,000 ms`** forever.

4. **Startup Thundering Herd & Unminified Bundle Weight.**
   - `17.35 MB` of unminified custom JS (`22.14 MB` total) parsed on launch, including deprecated **`bob-copy-chips`** (`174.5 KB`, `5,545` lines, registering duplicate Live Preview + Reading processors alongside `bob-chips`).
   - `bob-ledger-tools/src/171-relation-index-lifecycle.js:588-625` (`startRelationIndexScan`) prefilters `vault.getMarkdownFiles()` down to `3,256+` files (measured `1,323 ms` on `apollo`!) and reads them in 24-file `setTimeout(..., 0)` chunks — calling **`this.scheduleRelationIndexPublish(false)` after every single chunk (~136 publishes during startup!)**, causing repeated decoration repaints while simultaneously competing with `block-id-prompt`'s `warmUpFromVault()`, `noteReadyRefreshEligibility()`, `dashboardCollectionsCountOnce()`, startup `bob` spawns (`themes`, `logs`, `__catalog`, `props show`), and third-party Dataview/Tasks/Metadata Menu indexing.

5. **Interactive Gesture Full-Vault Serial Reads & Uncached Synchronous `config.yml` Reads.**
   - Multiple interactive handlers in `task-status-cycler` (`120-plugin-dependency-ids.js:238,279,471`, `135-plugin-successors.js:266`, `130-plugin-references.js:910`) and `bob-navigation-hotkeys` (`140-scheduled-recovery.js:175`, `427-relation-stage-plugin.js:226,461`, `590-plugin-dependency-stage.js:91,697`, `455-picker-inbox-route-gate.js:188,255`) iterate `vault.getMarkdownFiles()` with **serial `for (...) { await vault.cachedRead(file); }`** loops! `SUCCESSOR_EXCLUDED_DIR_NAMES` excludes `.bob`, `.git`, `.obsidian`, `_conflicts`, `_generated`, `_templates` — but **does not exclude** `old_lib/`, `lib/`, `done/`, `ref_history/`, or historical `2023/`–`2025/` daily notes (thousands of files with 0 open tasks).
   - **25+ uncached synchronous `fs.readFileSync(configPath)` + `parseYaml()` calls** (`bob-navigation-hotkeys/src/020-config-load-and-tasks.js:153`, `021`, `022`, `063`, `102`; `bob-ledger-tools/src/090-freshness-config.js:520`, `236`, `320`; `task-status-cycler/src/089e`) synchronously block Electron's main thread reading and YAML-parsing the `15 KB` `~/.config/bob/config.yml`.

### 2.3 Third-Party Obsidian Plugins, `dash.md`, & Vault Config

1. **`.obsidian/app.json` has zero `userIgnoreFilters`:** Obsidian tracks and watches all `10,174` files (`old_lib/` `1.4 GB`, `lib/` `839 MB`, `_generated/` `1,131 .md`, `_meta/` `26 MB`, `ref_history/`, `xmind/`).
2. **`metadata-menu` (`data.json`):** `fileIndexingExcludedFolders: []`, `frontmatterOnly: false` (parses inline fields in all `7,068` non-dot `.md` files!), `enableEditor/FileExplorer/TabHeader/Backlinks/Links/Search: true`, and a preset `dvQueryString: "dv.pages().where(...)"` over the whole vault.
3. **`dataview` (`data.json`):** `excludedFolders: ["_conflicts"]` only, `refreshInterval: 2500`, `prettyRenderInlineFieldsInLivePreview: true`.
4. **`obsidian-tasks-plugin` (`data.json`) & `dash.md` (`1,016` lines):** `globalQuery` excludes only `_conflicts`, so `plugin.getTasks()` loads **`~5,600` tasks including `4,067` archived done tasks in `done/` (67%)**. In `dash.md`, lines 58 and 93 call `t.isBlocked(all)` (which performs linear `all.find(s => s.id === n && !s.isDone)` over all `~5,600` tasks for every `dependsOn` edge) inside a `944`-line `dataviewjs` script alongside 5 `tasks` blocks, re-running on Dataview's `2,500 ms` refresh cycle.
5. **`obsidian-linter` (`data.json`):** `lintOnSave: true` parses and lints every saved note on the main thread solely for **one** enabled rule (`add-blank-line-after-yaml`).

### 2.4 macOS Background Automation & Lock Contention

1. **`com.bbugyi.bob-vault-sync.plist` (`StartInterval: 15`):** Unlike Linux's event-driven `inotifywait` (`executable_bob_vault_sync_watch`), macOS runs `bob vault-sync -q` every **15 seconds unconditionally**. `vault_sync.rs:251` acquires **`bob_sync.lock`** *first*, then runs `git status` across `10,174` files in the `2.3 GB` repo and runs network **`git ls-remote origin refs/heads/master`** (`vault_sync.rs:1369`) while holding the lock (`899 ms` on wired Linux, `1–2+ s` on Mac Wi-Fi). Every Obsidian `bob` write (`props update`, `themes`, `relations`, `bank`, `gmail`, `task merge`, `notebooks create`) and `bob-mac-capture` write contends for this exact lock (`LOCK_WAIT = 3s`).
2. **`bob tick` (`*/5 * * * *` on `mac` only):** Runs `snooze` (every 5m), `refs`/`projects`/`tasks`/`tidy` (every 15m), and `gcal`/`gmail` (every 60m) — taking `bob_sync.lock`, scanning the vault, and rewriting files that trigger Obsidian's full `vault.on("modify")` / `metadataCache.on("changed")` cascade.
3. **`bob-mac-capture` (`VaultTargetWatcher.swift`, `WalkAttentionRefreshPolicy.swift`):** Watches `~/bob` with `FSEvents` (`latency: 0.3s`). On every relevant Markdown save in Obsidian, it debounces (`2 s` visible, `10 s` hidden) and spawns `bob capture-pomodoros --tasks` (`95 ms` Linux) and **`bob walks -f json`** (`890–1,031 ms` / `8,107` opens on Linux; `~2–3 s` on macOS) even while the capture panel is hidden!

---

## 3. Architectural Constraints Checked (SASE Decisions)

All recommendations below preserve accepted Bob architecture decisions:
- `decisions:mac-capture-is-a-thin-client` & `decisions:idle-capture-shows-ledger-agenda` & `decisions:idle-capture-mirrors-walk-attention`: Bob Mac Capture never reads the vault directly; speedups come from making `bob` itself fast and adjusting hidden-panel refresh policy.
- `decisions:cabinets-absorb-catalogs-at-render-time`: Cabinets remain render-time over byte-for-byte Bob callouts; we fix the absorption observer (`240wg`) and data-fetch latency without altering stored bytes.
- `decisions:today-is-read-from-the-ledger` & `decisions:tree-notes-walk-sibling-rings`: Today and sibling-ring order stay derived at read time.
- `decisions:bob-cli-releases-ride-a-daily-train`: `bob-cli` fixes ship via normal commits (no manual `Cargo.toml` version or `CHANGELOG.md` edits).

---

## 4. Ranked List of Optimizations

Ranked by **Expected MacBook Speedup × Breadth of Operations Improved ÷ Effort/Risk**. Tiers indicate execution sequence: **Tier 0** (do today — minutes to 1 hour), **Tier 1** (high-ROI surgical fixes — 1–3 days), **Tier 2** (structural speedups — 3–7 days), **Tier 3** (evaluate after measuring Tiers 0–2).

| Rank | Optimization | Layer | Effort | Impact | Primary Operations Accelerated |
|---:|---|---|---|---|---|
| **1** | Fix `DATE=gdate` subprocess storm & cache `configured_timezone()` in `bob-cli` | `bob-cli` | Trivial (~20 LOC) | **Very High** | `bob projects list` (**2–5× faster on Mac**, eliminates 210 `gdate` spawns + 210 `config.yml` parses), all `bob` commands |
| **2** | Replace Nov 28 global `documentElement` `MutationObserver` in `bob-ledger-tools` (`240wg`) | `bob-plugins` | Trivial (~30 LOC) | **Very High** | Every keystroke, cursor move, scroll, and UI paint across all of Obsidian |
| **3** | Immediate Vault & Obsidian config cleanup (`userIgnoreFilters`, disable dead `bob-copy-chips`, exclude `done/`/`_generated/`/`old_lib/` in Dataview/Tasks/Metadata Menu, disable Linter `lintOnSave`, exclude `~/bob` from Spotlight) | Vault / Obsidian / macOS | Trivial (15 min) | **Very High** | Obsidian startup, RAM, live typing/save latency, `dash.md`, macOS background CPU (`mds_stores`) |
| **4** | Eliminate 2×–3× duplicate vault scans & `_generated/` scans in `bob-cli` (`props`, `plan`, `walks`, `ref list`, `projects`) + parallelize `VaultSnapshot` & `RichTaskIndex` | `bob-cli` | Low–Med (1–2 d) | **Very High** | `bob props show` (`1,457 ms` → `<15 ms` for non-records!), `bob plan` (2×→1×), `bob walks`, `bob ref list` (3×→1×), `bob projects list` |
| **5** | Build a shared incremental `(mtime_ns, size)` vault cache in `bob-cli` (like `log_history/scan.rs`) | `bob-cli` | Medium (3–5 d) | **Transformational** | **Every** `bob` read command (`400–1,450 ms` Linux / `1.5–5 s` Mac → **`20–80 ms`**; proven **89×** on `bob logs list`) |
| **6** | Replace Mac's 15 s `launchd` `bob vault-sync` poll with FSEvents watch + move `git status`/`ls-remote` outside `bob_sync.lock` + `git gc`/commit-graph/fsmonitor + SSH `ControlMaster` | `chezmoi` / `bob-cli` / Git | Low (2–4 hr) | **High** | Eliminates periodic `1–2 s` `bob_sync.lock` stalls every 15 s on MacBook; faster git commits/syncs |
| **7** | Audit & consolidate `bob-ledger-tools` CodeMirror 6 extensions (remove `doc.toString()` / full-doc loops, gate `selectionSet` rebuilds, merge ~25 line-mark `ViewPlugin`s into 1 viewport pass) | `bob-plugins` | Medium (2–4 d) | **High** | Typing, Vim `j`/`k`/`h`/`l` motion, scrolling on `bob.md` and daily/project notes |
| **8** | Gate background `bob` spawns to visible views, add scoped `bob stats show --days N`, stop eager 3 s auto-`sync` commits (`projects`/`notebooks`/`albums`), and raise `props update -d` preview debounce | `bob-plugins` / `bob-cli` | Low–Med (1–2 d) | **High** | Note editing, tab switching, Property Editor typing, eliminates `523 KB` stats JSON churn & lock spikes |
| **9** | Fix startup thundering herd (`startRelationIndexScan` 136× publish storm + exclude archive dirs) and minify/strip `bob-plugins` `main.js` bundles (`17.35 MB` → `~6–7 MB`) | `bob-plugins` | Low (1 d) | **Med–High** | Obsidian launch/reload speed and startup UI responsiveness |
| **10** | Replace 25+ uncached synchronous `fs.readFileSync(config.yml)` calls with one mtime-cached loader; pause idle `250 ms` (`bob-command-mode`) & `5 s` (`bob-ledger-tools`) timers | `bob-plugins` | Low (0.5–1 d) | **Medium** | Gesture latency (`Ctrl+Shift+P`, `Alt+F`, `]s`), main-thread idle CPU & MacBook battery |
| **11** | Replace serial `await vault.cachedRead` full-vault loops in `task-status-cycler` & `bob-navigation-hotkeys` with bounded concurrency + narrower dir exclusions + guard `editor-change` dependency normalizer | `bob-plugins` | Medium (1–2 d) | **Medium** | `Ctrl+Enter` closes, `Ctrl+Shift+B/L`, inbox routing, typing pause overhead |
| **12** | Optimize `dash.md` `dataviewjs` (`Set`-based `O(1)` blocked check, filter `!t.isDone` first) & raise Dataview `refreshInterval` (`2500 ms` → `5000–10000 ms`) | Vault | Trivial (1 hr) | **Medium** | `dash.md` render latency and background CPU while `dash.md` tab is open |
| **13** | Dial back hidden-panel `bob walks` refreshes in `bob-mac-capture` (`WalkAttentionRefreshPolicy.hiddenDebounce` → lazy on show or `60 s`) & add cheap dirty gates to `bob tick` | `bob-mac-capture` / `bob-cli` | Low (2–3 hr) | **Medium** | MacBook background CPU and FSEvents/lock collisions during active Obsidian sessions |
| **14** | Add `strip = true`, `lto = "thin"`, `codegen-units = 1` to `bob-cli` release profile (`88 MB` → `~15–25 MB`) | `bob-cli` | Trivial (5 LOC) | **Low–Med** | macOS `bob` cold-spawn dyld/AMFI latency & ~5–15% faster Rust parsing |
| **15** | *(Re-evaluate after #1–#5)* Persistent lazy local `bob serve` Unix-socket worker | `bob-cli` / `bob-plugins` / `bob-mac-capture` | High (1–2 wk) | **Conditional High** | Eliminates residual macOS `posix_spawn`/AMFI cost entirely if `20–50 ms` cached CLI calls still lag interactive previews/completions |

---

### Detailed Implementation Notes per Ranked Item

#### #1 — Fix `DATE=gdate` Subprocess Storm & Cache `configured_timezone()` (`bob-cli`)
- **Where:** `src/native/env.rs:468-508`, `src/native/projects/scan.rs:139`.
- **Change:**
  1. In `current_datetime()`, treat `DATE` values `"date"` and `"gdate"` (bare command names representing live wall-clock time, not fixed test overrides) as equivalent to unset — fall straight through to `localized_datetime(Utc::now(), configured_timezone())` (`~50 ns`, zero subprocesses).
  2. Cache `configured_timezone()` in a `OnceLock` (keyed on config path + `BOB_CONFIG_FILE` if tests override it) so `config.yml` is parsed once per process instead of 210×.
  3. Hoist `let today = bob_env::current_datetime().date();` out of `parse_project()` (`projects/scan.rs:139`) into `scan_projects()` and pass `today: NaiveDate` down.
  4. Optional belt-and-suspenders in `bobSpawnJson` (`236-plugin-stats-data.js:535`): strip `env.DATE` when it equals `"date"` or `"gdate"`.

#### #2 — Eliminate the Global `documentElement` `MutationObserver` (`bob-plugins`)
- **Where:** `plugins/bob-ledger-tools/src/240wg-plugin-cabinet-absorb-editor.js:454-479`.
- **Change:**
  1. Do **not** observe `document.documentElement` with `{ childList: true, subtree: true }`.
  2. Instead, observe only the immediate workspace leaf container (`.view-content` or `.markdown-source-view`) of views that actually have an active cabinet absorption claim (`propertyCardCabinetAbsorbOwners`), check `mutations` for added/removed `.document-search-container` / `.cm-search` nodes (avoiding full-tree `querySelector`), debounce via `requestAnimationFrame`, and disconnect all observers cleanly on `teardown`/unload.
  3. Audit the other 5 `MutationObserver`s (`240b`, `240e`, `240i`, `240q`, `142g`) to ensure each is scoped strictly to its own header/property element and coalesces via microtask/rAF.

#### #3 — Instant Vault, Obsidian Plugin, & macOS Spotlight Cleanup (15-Minute Win)
- **`~/bob/.obsidian/app.json`:** Add `"userIgnoreFilters"` for non-note / archive / generated trees that Obsidian does not need to live-index:
  ```json
  "userIgnoreFilters": [
    "^old_lib/",
    "^_generated/",
    "^_meta/",
    "^ref_history/",
    "^xmind/",
    "^_conflicts/"
  ]
  ```
  *(Verify whether any Obsidian wikilinks target `lib/` PDFs before adding `^lib/`; `old_lib/` alone is `1.4 GB` and `_generated/` is `1,131 .md` files.)*
- **`~/bob/.obsidian/community-plugins.json`:** Remove `"bob-copy-chips"` and delete `~/bob/.obsidian/plugins/bob-copy-chips/` (superseded by `bob-chips`; already absent from `config.yml` `plugins.sync`).
- **`~/bob/.obsidian/plugins/dataview/data.json`:** Expand `excludedFolders` to `["_conflicts", "_generated", "old_lib", "lib", "ref_history", "_meta", "done"]` (plus `"2023"`, `"2024"`, `"2025"` if no Dataview queries target past years' daily notes).
- **`~/bob/.obsidian/plugins/metadata-menu/data.json`:** Populate `fileIndexingExcludedFolders` with `["_conflicts", "_generated", "old_lib", "lib", "done", "ref", "2023", "2024", "2025", "ref_history", "_meta"]`; set `frontmatterOnly: true` if Metadata Menu is only used for frontmatter fields (like `type`), and disable unused UI injections (`enableFileExplorer`, `enableBacklinks`, `enableSearch`, `enableTabHeader`) if not actively used.
- **`~/bob/.obsidian/plugins/obsidian-tasks-plugin/data.json`:** Update `globalQuery` to exclude `done/` and `_generated/` (`path does not include _conflicts\npath does not include done/\npath does not include _generated/`), instantly dropping `4,067` archived tasks (**67%**) from Tasks queries (keep `done/` searchable via global search / `bob` CLI).
- **`~/bob/.obsidian/plugins/obsidian-linter/data.json`:** Set `"lintOnSave": false` (or disable `obsidian-linter` altogether — only `add-blank-line-after-yaml` is enabled, which is trivially handled by templates/Bob).
- **macOS Spotlight:** Add `~/bob/.git`, `~/bob/old_lib`, and `~/bob/.bob` (or all of `~/bob` if you search Bob via Obsidian/Alfred/`bob`) to System Settings → Siri & Spotlight → Search Privacy (or place `.metadata_never_index` in ignored subdirs) so `mds_stores` stops thrashing on every 15 s git sync.

#### #4 — Eliminate 2×–3× Redundant Scans & Parallelize Walkers in `bob-cli`
- **`bob props show` (`src/native/props/cli.rs:489-515`, `props/roles.rs:285-410`, `props/contract/mod.rs:38-45`):**
  1. Parse the target note's own frontmatter **first**. If path/frontmatter resolves immediately to `Day`, `Period`, `Bank`, `Area`, `Project`, `Notebook`, `Reference`, or plain `Note` (not `Record` and not `Album` and not an ambiguous folder-type candidate), **do not call `RecordContext::discover(vault)` at all!** That cuts `bob props show 2026/20261130.md` and `dash.md` from **425 ms / 6,300 opens → <10 ms / 2 opens**!
  2. When a contract *is* needed (Area/Project/Reference), load `VaultSnapshot` **at most once** and derive capture targets from that same snapshot instead of scanning 3× (`18,882` opens → `≤6,000`, and `~10` opens once #5 lands).
- **`bob plan` (`src/native/plan_budget/mod.rs:562-565`):** Load `dataview::RichTaskIndex::read(bob_dir, now)` **once** and evaluate both `NEXT_QUERY` and `PENDING_QUERY` against it in memory (matching `freshness/scan.rs:180-204`), immediately halving `bob plan` opens (`15,474` → `~7,500`, and `<2,000` after excluding non-task dirs).
- **`dataview::tasks::index` (`src/native/dataview/tasks/index.rs:144-175`):** Exclude `_generated`, `_templates`, `_meta`, `old_lib`, `lib`, `ref_history`, `img`, `vid`, `xmind` (and skip `done/` plus past-year `YYYY/` folders for open-task queries like `NEXT`/`PENDING`/`READY`/`OPEN` when no closed tasks can match). Parallelize file reads with `worker_threads::available(4)`.
- **`bob ref list` (`src/native/ref_library/mod.rs:178,232`, `ref_tasks/walk.rs:202`):** Merge `RefTaskIndex`, `capture_targets`, and `blocked_by` into a single parallel vault scan (eliminating 2 of the 3 full-vault passes = cutting `19,988` opens by ~67%).
- **`VaultSnapshot::load` (`src/native/notebooks/snapshot.rs:82-104`) & `projects/scan.rs`:** Parallelize reads using `worker_threads::available(4)`, and only read the first `4–8 KB` (frontmatter header) of non-matching notes instead of `fs::read_to_string()` on whole files!

#### #5 — Shared Incremental `(mtime_ns, size)` Vault Cache in `bob-cli`
- **Architecture:** Follow the proven pattern in `src/native/log_history/scan.rs` (which achieved an **89× speedup**: `6,234 ms → 70 ms`) and `src/native/pomodoro_themes/cache.rs`, using a single shared cache file (or SQLite DB via `rusqlite` — already in `Cargo.toml` for macOS, or fast binary/JSON per-vault cache in `$XDG_CACHE_HOME/bob-cli/vault-index-v1/`):
  - Key each vault-relative `.md` path by `(mtime_ns, size)` (and optionally `inode`).
  - Store a compact per-note summary: parsed frontmatter fields (`type`, `parent`, `status`, `aliases`, `summary`, `record` schema flags, `ref_type`), extracted `#task` / `^prj` / `#ref` lines with line numbers, and daily Pomodoro/stats metrics for `YYYY/YYYYMMDD.md` notes.
  - On any read command (`walks`, `plan`, `freshness`, `ready`, `props`, `stats`, `periods`, `ref list`, `projects`, `areas`, `albums`, `notebooks`, `records`, `bank`, `gmail`), `readdir` + `stat` only to find the 1–5 changed files since last run, re-parse only those, and serve the rest from cache.
  - **Immutable-year fast path for `stats` & `periods`:** Key `2023/`, `2024/`, `2025/` directories by directory/year fingerprint (exactly like `pomodoro_themes/cache.rs`) so historical years cost zero file opens on `bob stats show` and `bob periods show`.
  - **Expected result:** `400–1,450 ms` Linux / `1.5–5 s` macOS commands drop to **`20–80 ms`** consistently across the board!

#### #6 — Fix Mac 15 s `bob vault-sync` Polling, Lock Scope, & 2.3 GB `.git` Hygiene
- **`chezmoi/home/Library/LaunchAgents/com.bbugyi.bob-vault-sync.plist`:**
  - Replace `StartInterval: 15` with a lightweight FSEvents watcher (e.g., `fswatch` or a small Rust/LaunchAgent `bob vault-sync watch` subcommand using `notify`/FSEvents with a 5 s trailing debounce + 60–120 s periodic remote pull check), matching Linux's `executable_bob_vault_sync_watch` (`inotifywait`).
- **`src/native/vault_sync.rs:250-256, 1364-1384`:**
  - Run a fast read-only pre-check (`git status --porcelain=v1` + `git ls-remote` over a multiplexed SSH connection) **before** taking `bob_sync.lock` when idle; acquire `bob_sync.lock` only when local changes exist or remote SHA differs from `origin/master`! (Re-verify state after acquiring the lock.) That drops idle lock-hold time from **~10% of wall time to 0%**.
  - Enable SSH `ControlMaster auto` / `ControlPersist 10m` for GitHub in `~/.ssh/config` on the MacBook so `git ls-remote` drops from ~800 ms (full SSH handshake) to ~40 ms.
- **Compact `~/bob/.git` on the MacBook (and Linux hosts):**
  ```bash
  git -C ~/bob config core.fsmonitor true
  git -C ~/bob config core.untrackedCache true
  git -C ~/bob commit-graph write --reachable --changed-paths
  git -C ~/bob gc --prune=now
  ```
  *(Consolidates the `3,495` loose objects / `109 MiB` and `31` packfiles, and makes `git status` near-instant on APFS via macOS's built-in `git-fsmonitor--daemon`!)*

#### #7 — Consolidate & Viewport-Scope `bob-ledger-tools` CodeMirror 6 Extensions
- **Target the 13+ full-doc `ViewPlugin`s first:** Replace `view.state.doc.toString()` and `for (let i = 1; i <= doc.lines; i++)` with `for (const { from, to } of view.visibleRanges)` iteration in `275-plugin-today-marks.js`, `271i-plugin-gmail-open-hint.js`, `279-plugin-pomodoro-theme-chips.js`, `273-plugin-pomodoro-home-chips.js`, `291-plugin-gcal-events.js`, `220-plugin-heading-and-review.js`, `241ae/aj/d/g/hg/q`, `bob-articles/src/035-plugin-look.js`, and `bob-mail/src/055-plugin-archive-banner.js`.
- **Target the 10+ `selectionSet` rebuilders:** Only rebuild when `update.selectionSet` actually crosses into/out of a decorated line or chip range (compare old vs new active line number or affected range), instead of rebuilding the full decoration set on every Vim `j`/`k`/`h`/`l` motion.
- **Consolidate per-line task/ledger mark plugins:** Merge the ~25 single-purpose task/ledger `ViewPlugin`s in `bob-ledger-tools` (`250`, `264*`, `265`, `266`, `268*`, `270`, `271*`, `272*`, `273`, `275`, `277a`, `278*`, `279*`, `280`, `281`, `282`, `284`, `291*`) into 1–2 shared viewport decorator passes that inspect each visible line once and emit all applicable marks/chips in a single `RangeSetBuilder`.

#### #8 — Throttle & Scope Background `bob` Spawns in `bob-ledger-tools`
- **Lazy-on-visible gating:** Ensure `bob stats show -a`, `bob ref list`, `bob periods show`, `bob projects list`, `bob areas list`, `bob albums list`, `bob notebooks list`, and `bob bank` only mark their cache dirty on `metadataCache.on("changed")` and **only spawn `bob` when a mounted/visible leaf actually displays that block or cabinet**.
- **Shrink Stats payload:** Add a `--days N` or `--day YYYY-MM-DD` flag to `bob stats show` so Day Strip fetches `<5 KB` instead of parsing `523 KB` of all-time JSON on every edit.
- **Stop eager 3 s auto-`sync` commits (`PROJECTS_SYNC_DEBOUNCE_MS`, `NOTEBOOK_SYNC_DEBOUNCE_MS`, `ALBUM_SYNC_DEBOUNCE_MS`):** Let `bob tick` (every 15m) or an explicit button/command run locking catalog syncs rather than contending on `bob_sync.lock` 3 seconds after every note edit in Obsidian.
- **Debounce Property Editor previews:** Raise `PROPERTY_UPDATE_PREVIEW_DEBOUNCE_MS` from `250 ms` to `500–600 ms` (and once #4 + #5 land, `bob props update -d` will drop from `1.45 s` to `<40 ms`).

#### #9 — Fix Startup Thundering Herd & Minify `bob-plugins` Bundles
- **`171-relation-index-lifecycle.js:588-625`:**
  - Exclude `old_lib/`, `lib/`, `done/`, `_generated/`, `_meta/`, `ref_history/`, and historical `2023–2025/` from `relationIndexIsMarkdownFile`.
  - Publish **once** when the cold scan completes (or at most every `500 ms`), eliminating ~135 redundant startup repaints.
  - Yield between chunks with `requestIdleCallback` (or `setTimeout(..., 16)`) instead of `setTimeout(..., 0)`.
- **Stagger `onLayoutReady` `bob` spawns:** Defer non-urgent prefetches (`scheduleLogHistoryPrefetch`, `schedulePomodoroThemesFetch`) by `1–3 s` so Obsidian's initial render and workspace restore finish unobstructed.
- **Minify/strip `plugins/*/main.js`:** Add `esbuild` minification (or comment/whitespace stripping) to `bob-plugins/scripts/build-plugins.mjs`, shrinking `17.35 MB` of custom JS to `~6–7 MB` for faster V8 parse/compile at launch (keep source maps or readable `src/` fragments for debugging).

#### #10 — Consolidate Synchronous `config.yml` Reads & Eliminate Idle Polling Timers
- Replace the 25+ separate `fs.readFileSync(configPath)` + `parseYaml()` helpers across `bob-ledger-tools`, `bob-navigation-hotkeys`, and `task-status-cycler` with a single `mtimeMs + size`-cached config reader (plus a short `1–2 s` TTL so even `fs.statSync` isn't hit on every keystroke/frame).
- In `bob-command-mode/src/090-plugin.js:310`: start the `250 ms` status-chip `setInterval` only when a command begins running and `clearInterval` once `activeRecords().length === 0`.
- In `bob-ledger-tools/src/170-plugin-lifecycle.js:697`: replace the unconditional `5,000 ms` `rerenderPlanBlocks()` timer with event-driven updates plus a 60 s minute-rollover timer active only when a `bob-plan` block is mounted.

#### #11 — Eliminate Serial Full-Vault JS Reads on Interactive Gestures
- Add `old_lib`, `lib`, `done`, `ref_history`, `_meta`, and past-year daily folders (`2023`, `2024`, `2025`) to `SUCCESSOR_EXCLUDED_DIR_NAMES` (`task-status-cycler/src/085-successor-plan.js:378`) and equivalent exclusions in `bob-navigation-hotkeys`.
- Replace serial `for (const file of files) { await vault.cachedRead(file); }` loops (`120-plugin-dependency-ids.js`, `135-plugin-successors.js`, `427-relation-stage-plugin.js`, `590-plugin-dependency-stage.js`, `140-scheduled-recovery.js`) with bounded concurrency (`16–32` concurrent reads) and prefilter via `metadataCache.getFileCache(file)` (as `block-id-prompt/src/036-task-wikilink-index.js` already does!).
- In `task-status-cycler/src/110-plugin-lifecycle.js:125-134`, bail out immediately from `scheduleActiveEditorDependencyNormalize` unless the note actually contains `[id::` or `[dependsOn::` (cheap substring check).

#### #12 — Optimize `dash.md` `dataviewjs` & Dataview Refresh Rate
- Filter `all` to open, non-`done/` tasks once at the top of `dash.md`, build `const openIds = new Set(openTasks.map(t => t.id).filter(Boolean))`, and check dependency blocking in **`O(1)`** (`t.dependsOn.some(id => openIds.has(id))`) instead of calling `t.isBlocked(all)` (`O(N)` `Array.find`) twice per task across `5,600` tasks.
- Raise Dataview `refreshInterval` from `2500 ms` to `5000–10000 ms` in `~/bob/.obsidian/plugins/dataview/data.json`.

#### #13 — Reduce MacBook Background Load (`bob-mac-capture` & `bob tick`)
- In `bob-mac-capture/Sources/CaptureCore/WalkAttentionRefreshPolicy.swift`: when the capture panel is **hidden**, mark the walk-attention snapshot dirty on vault events without spawning `bob walks` every `10 s`; refresh lazily when the panel opens (or increase `hiddenDebounce` to `60 s`), while preserving instant stale-while-revalidate display (`decisions:idle-capture-mirrors-walk-attention`).
- In `bob-cli` `bob tick`: skip vault scans and lock acquisition on `snooze` (5m) and `tidy` (15m) when no daily/task file `mtime` has changed since the last run.

#### #14 — Strip & Optimize `bob` Release Binary (`Cargo.toml`)
- Add to `[profile.release]` in `bob-cli/Cargo.toml`:
  ```toml
  [profile.release]
  lto = "thin"
  codegen-units = 1
  strip = "symbols"
  ```
- Shrinks the binary from **`88 MB` to `~15–25 MB`**, reducing macOS `dyld` page-in and AMFI verification cost on every spawn while improving parser throughput ~5–15%.

#### #15 — Conditional Long-Term Option: Lazy Local `bob serve` Unix-Socket Worker
- Only pursue **after** measuring Tiers 0–2 (#1–#14) on the MacBook.
- If the shared incremental cache (#5) brings `bob` CLI latency down to `20–50 ms` on macOS, the stateless CLI architecture remains clean and simple. If macOS `posix_spawn`/AMFI overhead alone still produces noticeable lag during rapid completions/previews (`bob-command-mode`, Property Editor, `bob-mac-capture`), introduce an auto-exiting local Unix-domain-socket worker (`bob serve --idle-timeout 10m`) holding the hot vault index in RAM for `<5 ms` responses.
