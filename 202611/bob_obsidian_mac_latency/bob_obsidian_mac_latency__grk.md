---
title: Speed up Bob operations in Obsidian on the MacBook
researcher: grk
date: 2026-11-30
status: complete
---

# Speed up Bob operations in Obsidian on the MacBook

**Question.** Why have Bob operations in Obsidian felt particularly slow on the MacBook lately, and which optimizations are worth making?

**Bottom line.** The MacBook is an 8 GB M1 (MacBookPro17,1) already in heavy swap (4.5 GB of 5.1 GB used at the time of measurement). Obsidian then runs **seven overlapping indexes** of a 7,575-note / 1,485-PDF vault, with **all-properties, backlinks, outgoing links, and the tag pane open**, while `bob-ledger-tools` alone registers **86 vault/metadata listeners** and loads **8.1 MiB of JavaScript**. A 15-second `bob vault-sync` LaunchAgent holds `bob_sync.lock` for about 0.8 s per cycle, and `bob tick` mutates the vault for ~33 s every 15 minutes. Spawn cost of `bob` itself is small (6–19 ms). The slowness is memory pressure plus index/decoration fan-out plus lock and file-watch contention, not a slow binary.

## 1. Method

Live measurements on 2026-11-30, ~12:45–12:51 UTC, over Tailscale SSH to `mac` (`Kellys-MacBook-Pro`, user `bbugyi`):

- `sysctl` / `vm_stat` / `vm.swapusage` / `ps` / `sw_vers` / `pmset`
- `bob --version`, timed JSON commands, `bob vault-sync status --json`, `bob tick` log
- LaunchAgent `com.bbugyi.bob-vault-sync` plist
- Obsidian `workspace.json`, plugin `main.js` sizes, community-plugin settings

Vault composition and plugin source were measured on the apollo checkout of `~/bob` and the linked `bob-plugins` repo. Prior research `research:202608/obsidian_sync_footprint_audit_bob-cli-1l.1_20260827.md` supplies the August 2026 file-count baseline. Governing records consulted: `decisions:mac-capture-is-a-thin-client`, `decisions:idle-capture-shows-ledger-agenda`, `decisions:idle-capture-mirrors-walk-attention`, `decisions:similar-tasks-are-a-settled-heads-up`, `decisions:cabinets-absorb-catalogs-at-render-time`, `decisions:bob-cli-releases-ride-a-daily-train`.

This report does not profile the Obsidian renderer with DevTools (that needs a GUI session on the Mac). Rankings below say where to point that profiler first.

## 2. What “Bob operations in Obsidian” actually is

Three different latencies share one complaint:

1. **Gesture / paint latency** inside Obsidian (`]s` walk, task cycle, property cards, chips, day strip, Live Preview marks). Most of this is JavaScript in `bob-ledger-tools`, `bob-navigation-hotkeys`, `task-status-cycler`, and `block-id-prompt`. Property cards paint from cached metadata and confirmed source and **do not spawn `bob`** (glossary: Property Card; `decisions:cabinets-absorb-catalogs-at-render-time`).
2. **Subprocess latency** when a plugin or Command Mode does spawn `bob` (catalog, stats, bank/areas/projects lists, `bob task restore`, plan-shaped reports). Command Mode runs `bob` with no shell (`glossary:Command Mode`).
3. **Writer-lock latency** when a live `bob` write waits on `bob_sync.lock`, which `bob vault-sync` holds for the whole Git cycle, including `git ls-remote`. Vault rewrites wait at most 3 s (`src/native/vault_rewrite/mod.rs`); `bob task reconcile --retry-timeout 120` (the tick child) waits up to two minutes.

Mac Capture is a separate process (`decisions:mac-capture-is-a-thin-client`). It is in the memory budget (~60 MB RSS) and it spawns `bob` for preview, but it is not the Obsidian UI. Idle-agenda refresh is supposed to be stale-while-revalidate with 2 s / 10 s debounce (`decisions:idle-capture-mirrors-walk-attention`).

## 3. The machine is the multiplier

| Fact | Value (2026-11-30) |
| --- | --- |
| Hardware | MacBookPro17,1, Apple M1, 8 GB unified memory, 8 cores |
| OS | macOS 26.5 (25F71) |
| Power | Battery, 75%, discharging, 2h14 remaining |
| Uptime | 3d 23h, load averages 4.24 / 3.89 / 4.18 |
| Swap | 5120 MB total, **4485 MB used**, 635 MB free (encrypted) |
| Free RAM pages | ~67–108 MB (`vm_stat` Pages free 4k–7k × 16 KiB) |
| Compressor | ~905k pages stored, ~176k occupied (~2.7 GB compressed) |
| Decompressions | 1.07 billion (days of thrash) |
| Disk | 460 GB APFS, **82% full**, 76 GB free |
| Vault path | `/Users/bbugyi/bob` (local home, not iCloud Desktop/Documents) |

M1 8 GB RAM is soldered. The working set at measurement time included:

| Process | RSS |
| --- | --- |
| Obsidian renderer | 289 MB |
| Obsidian main + GPU + utility | ~170 MB |
| Google Chrome (main + several renderers) | ~550 MB |
| Wispr Flow (another Electron app) | ~110 MB |
| Bob Mac Capture | 60 MB |
| `bob` (when running) | ~40 MB |
| kitty, Hammerspoon, SASE Python workers | ~250 MB |

RSS understates cost once the compressor is full: pages look small because they are swapped, then every keystroke and every `bob` spawn pays swap-in. That matches “everything in Obsidian hitching, especially after a Bob write.”

Obsidian itself: bundle reports 1.14.4, loaded updated asar **1.15.1**. Application Support is **583 MB** (Code Cache 302 MB, Cache 148 MB, IndexedDB 72 MB). Plugins on disk 23 MB.

Battery power plus memory pressure is a second throttle: the M1 efficiency cores will keep the machine responsive enough to use and slow enough to feel.

## 4. The vault grew through the indexers

| Metric | 2026-08-27 (Sync footprint audit) | 2026-11-30 (this report) |
| --- | ---: | ---: |
| MacBook vault files | 6,945 | **10,910** (gitignored `.git` excluded) |
| Markdown notes | (year trees 2,964 live-remote) | **7,575** |
| PDFs | lib excluded on Mac Sync filters | **1,485** tracked (`lib` 787, `old_lib` 697) |
| `_generated/` | 1,131 files / 3.2 MiB | **1,131** markdown files still present |
| `ref/` | 393 live-remote | **1,392** markdown files |
| MacBook bytes | 2.95 GB | still dominated by `old_lib` (~1.65 GB in the August audit) |

`app.json` has **no `userIgnoreFilters`**. Obsidian, Dataview, Tasks, and metadata-menu therefore treat `old_lib/`, `_generated/`, `done/`, and the PDF trees as first-class vault content. Dataview excludes only `_conflicts`. Tasks’ `globalQuery` is `path does not include _conflicts`. metadata-menu has empty `fileIndexingExcludedFolders`.

`#task` appears **5,957** times in the vault (excluding `_generated` and `.bob`). `done/gtd_daily_done.md` is 254 KB / 1,364 lines; `done/bob_done.md` is 238 KB / 2,561 lines. Those remain `#task`-bearing notes the Tasks plugin will cache.

Today’s daily note is small (3 KB, 69 lines). The hitch is vault-global indexes, not one huge daily note. Open tabs at measurement: `dev.md`, `bob.md` (54 KB / 691 lines), `2026/20261130.md`, plus `dash.md` at 1,017 lines in the vault. The workspace keeps **four markdown leaves** and a full right sidebar (below).

Twelve `.base` files exist, including a default `Untitled.base`. Core plugin `bases` is enabled.

## 5. Seven indexes of the same notes, in one renderer

```mermaid
---
title: "What runs after a Bob vault write?"
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 18
    wrappingWidth: 240
---
flowchart TD
  WRITE["`**Bob write**<br/>tick, capture, reconcile`"]
  LOCK["`**bob_sync.lock**<br/>vault-sync every 15s`"]
  FS["`**Filesystem event**<br/>vault modify/create`"]
  CORE["`**Obsidian core**<br/>metadata, backlinks,<br/>outgoing, tags, properties`"]
  DV["`**Dataview**<br/>refresh 2.5s, LP fields`"]
  TASKS["`**Tasks plugin**<br/>#task cache, autosuggest`"]
  MM["`**metadata-menu**<br/>auto-calc, all panes`"]
  BOBJS["`**Bob plugins**<br/>86 ledger listeners,<br/>relation + wikilink indexes,<br/>mark decorations`"]
  LINT["`**Linter on save**`"]
  GPU["`**8 GB compressor**<br/>swap-in, then paint`"]
  WRITE --> LOCK
  WRITE ==> FS
  FS --> CORE
  FS --> DV
  FS --> TASKS
  FS --> MM
  FS --> BOBJS
  FS --> LINT
  CORE --> GPU
  DV --> GPU
  TASKS --> GPU
  MM --> GPU
  BOBJS --> GPU
  LINT --> GPU
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class WRITE,FS focus
  class LOCK,GPU risk
  class CORE,DV,TASKS,MM,BOBJS,LINT muted
```

**Caption.** One Bob write fans out to core panes, Dataview, Tasks, metadata-menu, Bob’s own indexes, and the linter; on 8 GB that cascade is paid in swap-ins.

Indexes in the renderer process:

| Index | Owner | Notes |
| --- | --- | --- |
| `metadataCache` | Obsidian core | 7,575 md + PDFs; `alwaysUpdateLinks: true` |
| Dataview cache | `dataview` 1.27 MB JS | `refreshInterval: 2500`, `enableDataviewJs: true`, `prettyRenderInlineFieldsInLivePreview: true` |
| Tasks cache | `obsidian-tasks-plugin` 1.03 MB JS | `globalFilter: #task`, `autoSuggestMinMatch: 0`, Dataview task format |
| metadata-menu | 0.98 MB JS | `isAutoCalculationEnabled: true`, overlays explorer/editor/backlinks/search/properties |
| Task wikilink index | `block-id-prompt` 0.78 MB JS | Cold-build budget 1.5 s / 16 ms chunks on a **6,500-note / 5,000-task** synthetic vault — the live vault is already that size |
| Relation index | `bob-ledger-tools` | `vault.on(create/modify/delete/rename)` schedules a file read per event |
| Areas/album/bank/home/day-strip services | `bob-ledger-tools` | Each has its own vault/metadata subscriptions |

`bob-ledger-tools/main.js` contains **86** `vault.on(` / `metadataCache.on(` call sites. That is one plugin. Marks that all paint in Live Preview include task-link, freshness, priority, date, drawer, blocked-reason, keep-moving, mail-link, off-clock, snooze, root, bank, dependency, event-time, calendar-event, and theme-color layers (command table in `docs/bob-ledger-tools.md`).

Custom plugin JavaScript loaded into Obsidian (Mac copy):

| Plugin | `main.js` |
| --- | ---: |
| bob-ledger-tools | **8,140 KiB** / 224,223 lines |
| bob-navigation-hotkeys | **5,314 KiB** / 157,324 lines |
| task-status-cycler | 1,542 KiB / 44,313 lines |
| dataview | 1,272 KiB |
| obsidian-tasks-plugin | 1,027 KiB |
| metadata-menu | 980 KiB |
| obsidian-linter | 977 KiB |
| block-id-prompt | 781 KiB |
| bob-chips | 406 KiB |
| bob-command-mode | 400 KiB |
| templater | 444 KiB |
| bob-emoji | 345 KiB (inline catalog) |

V8 keeps source, bytecode, and maps. An 8 MiB generated bundle is a load-time and heap event on 8 GB, every Obsidian start, and it stays resident.

Community plugins enabled: Dataview, Tasks, Templater, metadata-menu, Linter, Jump-to-link, relative line numbers, vimrc-support, plus twelve Bob plugins (including both `bob-chips` and `bob-copy-chips`). Core plugins enabled that scan or sit in the sidebar: file-explorer, global-search, graph, backlink, outgoing-link, tag-pane, properties, page-preview, outline, **bases**, **publish**, file-recovery, canvas.

## 6. The open workspace is an index dashboard

`~/bob/.obsidian/workspace.json` on the Mac (9.8 KB, 13 leaves):

| Leaf type | Count |
| --- | ---: |
| markdown | 4 |
| file-explorer | 1 |
| search | 1 |
| bookmarks | 1 |
| **backlink** | 1 |
| **outgoing-link** | 1 |
| **tag** | 1 |
| **all-properties** | 1 |
| outline | 1 |
| footnotes | 1 |

`all-properties` is the expensive one. Obsidian forum report [“~280 ms renderer stall every ~2 seconds … `getAllPropertyInfos()`”](https://forum.obsidian.md/t/performance-280-ms-renderer-stall-every-2-seconds-in-large-vault-caused-by-getallpropertyinfos/117693) (Aug 2025, closed Sep 2025 as addressed in core) describes exactly this pane on a large vault. This vault uses Dataview inline fields on tasks (`[fresh::]`, `[created::]`, `[id::]`, `[dependsOn::]`, …), so the property namespace is huge. Keeping **all-properties + backlinks + outgoing links + tags** open means every Bob write refreshes four core indexes in the visible UI.

Graph settings have `showOrphans: true`. Graph is not in the current workspace; opening it on 7,575 notes with orphans shown is a stall of its own.

## 7. Background Bob vs live Bob

### 7.1 `com.bbugyi.bob-vault-sync` every 15 seconds

```text
StartInterval = 15
Program = bob vault-sync -q
WorkingDirectory = /Users/bbugyi/bob
RunAtLoad = true
```

`bob vault-sync` takes `bob_sync.lock` for the **entire** cycle (`run_cycle` in `src/native/vault_sync.rs`), including `git ls-remote origin master`. A successful cycle at 07:51 local was **829 ms** (`duration_ms` in the status record). The LaunchAgent does not wait for the previous run; a contended acquire exits quietly (`acquire_lock_quiet_if_held`).

Earlier the same morning the agent was failing DNS:

```text
error: git ls-remote failed: ssh: Could not resolve hostname ssh.github.com:
nodename nor servname provided, or not known
```

Network-class errors are recognized as `kind: network`, but the lock is still held while Git tries. Live writers then wait (3 s typical, 120 s for tick’s reconcile).

Git status of a clean vault is cheap (~20 ms). The 15-second cadence is still ~4 process starts per minute, ~5% of wall clock in the lock when cycles succeed, and a file-watch storm whenever a cycle actually commits.

### 7.2 `bob tick` every 5 minutes, heavy steps every 15

From `~/.local/state/cron/bob-tick.log` at 07:45 local:

| Step | Result | Time |
| --- | --- | ---: |
| snooze | nothing due | 1.5 s |
| projects | **1 note changed** | **14.7 s** |
| tasks | no changes | **12.5 s** |
| tidy | no changes | 3.6 s |
| **total** | | **32.6 s** |

Cadence (`docs/tick.md`): snooze 5 m; projects / tasks / tidy 15 m. A 33-second mutation window, while Obsidian has four markdown leaves and the property/backlink sidebars open, is a guaranteed decoration and index rebuild. Tick does **not** hold `bob_sync.lock` across steps; each child takes it. Vault-sync can interleave between steps.

### 7.3 Timed `bob` commands on the Mac (warm, sequential)

| Command | Wall ms | Exit |
| --- | ---: | ---: |
| `bob --version` | 6.2 | 0 |
| `bob __catalog --protocol 1` | 18.8 | 0 |
| `bob capture-complete` (bad args) | 11.3 | 2 |
| `bob capture-pomodoros --tasks -f json` | **66.3** (a prior contended run was **1330**) | 0 |
| `bob stats -f json` | 283 | 0 |
| `bob walks -f json` | **472** | 0 |
| `bob plan -f json` | **590** | 0 |

Spawn is not the problem. Vault-scanning commands are. That matters for the reopen clause of `decisions:mac-capture-is-a-thin-client` (“Spawn latency measured on the Mac breaks live preview”) and of `decisions:similar-tasks-are-a-settled-heads-up` (50 ms related-lane gate; research-era Mac spawn was 4.7 ms and open-task scan 21 ms). `capture-pomodoros --tasks` at 66 ms warm / 1.3 s under contention is already in the user-visible range for an idle-agenda refresh if the in-app cache misses.

Command Mode catalog refresh at 19 ms is fine. Stats-dash and plan-shaped UI that wait on `bob stats` / `bob plan` will feel like a half-second hitch on this machine, longer under swap.

Plugin spawn timeouts are 20 s (`BOB_SPAWN_TIMEOUT_MS`); `bob-project-tasks` snapshot timeout is **120 s**. Timeouts that long mean a stuck child can freeze a gesture for seconds before failing.

## 8. Community-plugin settings that tax every keystroke

**Dataview.** Only three `dataview` fences and three `dataviewjs` fences exist in the vault. The cost is not queries. It is the global indexer plus `prettyRenderInlineFieldsInLivePreview: true` plus a CSS snippet (`dataview-properties.css`) that restyles every inline field with `color-mix`. `refreshEnabled: true` at 2.5 s rebuilds even when Bob is the one writing. DataviewJS is on. Known issue: Dataview + Tasks on ~9k-note Mac vaults peg CPU ([dataview#1280](https://github.com/blacksmithgu/obsidian-dataview/issues/1280)); Tasks maintainers documented that Dataview-generated task queries recreate work on every Dataview refresh ([tasks#891](https://github.com/obsidian-tasks-group/obsidian-tasks/issues/891)).

**Tasks.** `autoSuggestMinMatch: 0` offers suggestions with an empty prefix. `autoSuggestInEditor: true`. `features.INTERNAL_TESTING_ENABLED_BY_DEFAULT: true`. `debugSettings.recordTimings: false` — turn this **on** for a day to get numbers. Global filter `#task` includes `done/` archives. Tasks has a long history of making large-vault editing lag ([tasks#697](https://github.com/obsidian-tasks-group/obsidian-tasks/issues/697)).

**metadata-menu.** Auto-calculation plus overlays on file explorer, editor, backlinks, search, and properties, with **no folder exclusions**. This is a second property engine next to Obsidian Properties, Dataview inline fields, and Bob property cards.

**Linter.** `lintOnSave: true`. Tick, capture, and reconcile all save Markdown. Each save re-lints.

**Templater.** Folder template on `/` (`_templates/new_note.md`). Cheap unless a template does Dataview/Tasks work.

**Vim.** `vimMode: true` plus `obsidian-vimrc-support` plus Bob’s own Vim gates on property cards. Extra keymap layers, usually not the dominant cost.

## 9. What the architecture already got right

These are constraints, not free optimizations:

- Property cards **must not spawn `bob` to paint** (`glossary:Property Card`, `decisions:cabinets-absorb-catalogs-at-render-time`). Keep that. Speed work on cards is cache quality and fewer invalidations, not more subprocesses.
- Mac Capture **must not grow a second grammar** (`decisions:mac-capture-is-a-thin-client`). A resident daemon or FFI is the documented reopen path if measured Mac spawn breaks preview. Today spawn is 6 ms; **scan** is 66–590 ms. Any daemon would be an index daemon, not a spawn-avoidance daemon.
- Similar-tasks is already settle-gated (~350 ms) with a 50 ms related-lane budget (`decisions:similar-tasks-are-a-settled-heads-up`). Re-measure on this 8 GB host before adding an in-app index.
- Wikilink index already yields every 12–16 ms (`block-id-prompt` `TASK_WIKILINK_INDEX_*` constants). The budget assumed 6,500 notes; the live vault is there. Watch cold-build time on the Mac, not the Linux CI host.
- `bob-cli` releases ride the daily train (`decisions:bob-cli-releases-ride-a-daily-train`). Performance fixes in the CLI still wait for that train; plugin-side settings and LaunchAgent interval do not.

## 10. Ranked optimizations

Rank is expected relief for **Bob-in-Obsidian on this 8 GB MacBook**, combining impact, confidence, and how quickly Bryan can try it. “Try this week” items are configuration or process. Code items are later.

### 1. Get off the swap cliff while Obsidian is in front — try today

**Why.** 4.5 GB swap and ~70 MB truly free RAM make every index rebuild and every `bob` spawn hitch. Chrome (~550 MB) + Wispr Flow (~110 MB, a third Electron runtime) + four SASE Python workers are optional during a Bob session.

**Do.** Quit Wispr Flow when not dictating. Collapse Chrome to one window or quit it. Plug the MacBook in. Keep Bob Mac Capture (needed for capture). After that, Activity Monitor → Memory should show swap falling; if swap stays above ~1 GB with only Obsidian + Capture, the vault/plugin set still does not fit and the items below matter more.

**Confidence.** High. This is the measured constraint. RAM cannot be upgraded on MacBookPro17,1.

### 2. Close the index sidebars — try today, 30 seconds

**Why.** The live workspace keeps **all-properties, backlinks, outgoing links, and tags** open. `all-properties` is the pane associated with multi-hundred-millisecond `getAllPropertyInfos()` renderer stalls on large vaults. Each Bob write (tick, capture, `]s` answer) invalidates all four.

**Do.** Collapse the right sidebar, or keep Outline only. Leave Properties on the note’s Bob card (`_` / cabinets) rather than the core All properties view. File explorer on the left is fine.

**Confidence.** High for UI hitching; this is the cheapest experiment.

### 3. Exclude cold trees from Obsidian, Dataview, and Tasks — try today

**Why.** 697 `old_lib` PDFs (~1.65 GB historically), 1,131 `_generated` markdown files, `_meta/migration`, and `done/` archives are in every indexer. `userIgnoreFilters` is empty. Excluded files in Settings → Files & Links write `userIgnoreFilters` in `app.json`. Dataview and Tasks have their own exclusion lists and **do not inherit** core exclusions completely, so set all three.

**Do.**

```json
"userIgnoreFilters": [
  "old_lib/",
  "_generated/",
  "_meta/migration/",
  "done/"
]
```

Dataview `excludedFolders`: add the same. Tasks `globalQuery`: `path does not include _conflicts` AND `path does not include old_lib` AND `path does not include _generated` AND `path does not include done`. metadata-menu `fileIndexingExcludedFolders`: the same.

Rebuild the Dataview/Tasks caches once (reload app). Quick Switcher will hide those trees; Bob CLI and git still see them.

**Risk.** Notes that wikilink into `done/` or `_generated` become unresolved in the UI. `bob task archive` already owns `done/`; excluding it from Obsidian is aligned with that split.

**Confidence.** High for startup and Tasks cache size. Core “Excluded files” is historically a UI/search filter more than a parse skip; Dataview/Tasks exclusions do skip work. Do both.

### 4. Turn off metadata-menu, or disable auto-calculation and pane overlays — try this week

**Why.** It is a second full-vault property indexer with auto-calculation and overlays on explorer, editor, backlinks, search, and properties — the same surfaces Bob already owns via property cards and Dataview fields. 980 KB JS plus a live index.

**Do.** Disable the plugin for a day. If a fileClass workflow still needs it, set `isAutoCalculationEnabled: false` and turn off `enableFileExplorer`, `enableBacklinks`, `enableSearch`, `enableProperties`, leaving at most the editor.

**Confidence.** High. This plugin is a frequent large-vault regressor; Bob’s property cards already replaced most of its UX.

### 5. Stop Dataview from pretty-painting every inline field in Live Preview — try this week

**Why.** The vault has six Dataview code fences. Almost all Dataview cost is the indexer plus LP widgets on `[field::]` tokens that Bob and Tasks already parse. `prettyRenderInlineFieldsInLivePreview: true` plus the `dataview-properties` snippet restyle every field. `refreshInterval: 2500` plus `enableDataviewJs: true` keep a 2.5 s timer alive.

**Do.** Set `prettyRenderInlineFieldsInLivePreview: false` (keep Reading-view pretty fields if useful). Raise `refreshInterval` to 30000 or 300000. Turn `enableDataviewJs` off unless a fence still needs it (three `dataviewjs` fences — check those three notes first). Temporarily disable the `dataview-properties` snippet to A/B paint cost.

**Confidence.** High for LP typing lag on task-heavy notes (`bob.md`, daily notes, `gtd_daily.md`).

### 6. Neutralize Tasks autosuggest and shrink its cache — try this week

**Why.** `autoSuggestMinMatch: 0` runs the suggester on every caret move. Combined with Dataview format and 6k `#task` lines, that is editor-thread work Bob gestures also need.

**Do.** `autoSuggestInEditor: false`, or `autoSuggestMinMatch: 2`. Add the folder exclusions from item 3. Set `debugSettings.recordTimings: true` for one session and read the console. Set `features.INTERNAL_TESTING_ENABLED_BY_DEFAULT: false` unless something still needs it.

**Confidence.** Medium-high. Tasks is required for Bob’s checkbox UX; disabling the whole plugin is the diagnostic, not the destination.

### 7. Slow the Mac vault-sync LaunchAgent from 15 s to 60–120 s — try this week

**Why.** A successful cycle is 829 ms inside `bob_sync.lock`, four times a minute. DNS failures the same morning still took the lock. Live Bob writes wait on that lock. Obsidian’s file watchers run even when the cycle is a no-op `git status`.

**Do.** Change `StartInterval` from 15 to 60 or 120 in the LaunchAgent source of truth (chezmoi / whatever generates `com.bbugyi.bob-vault-sync.plist`). Keep `RunAtLoad`. Capture and tick still push via the next cycle. If GitHub DNS flaps, a longer interval also reduces error-log spam and lock hold during `ls-remote`.

**Risk.** Cross-host note delay grows from ~15 s to ~1–2 min. Capture on the Mac still writes locally immediately; only remote visibility lags.

**Confidence.** High for lock contention and background CPU; medium for perceived Obsidian paint (helps when cycles commit).

### 8. Plug in, then treat battery+swap as a known bad profile — try today

**Why.** Measurement was on battery at 75%. Combined with the compressor, that is the slowest hardware profile this machine has.

**Do.** Use Bob-heavy sessions on power. macOS 26.5 Low Power Mode (if on) should be off for those sessions.

**Confidence.** Medium (power) sitting on high (swap). Easy.

### 9. Disable core plugins that are not in the daily Bob loop — try this week

**Why.** Enabled: graph, canvas, publish, bases, page-preview, file-recovery. Twelve `.base` files include `Untitled.base`. Publish is unused with git sync (`obsidian.md`: Obsidian Sync is retired). Graph with `showOrphans: true` is a stall if opened.

**Do.** Disable **Publish**, **Canvas**, and **Graph** unless used that day. Disable **Bases** if the twelve `.base` files are experiments (`Untitled.base` is an empty table). Keep file-recovery; consider capping its history in settings. Page-preview on a property-heavy vault adds hover work — disable if unused.

**Confidence.** Medium. Bases/Graph are burst costs; Publish is idle but still loaded.

### 10. Stop lint-on-save while Bob is the writer — try this week

**Why.** `obsidian-linter` `lintOnSave: true` runs on every tick/capture/reconcile save, on top of the index fan-out in §5.

**Do.** Turn lint-on-save off; lint from the command palette when editing prose. Keep `lintOnFileChange: false` (already false).

**Confidence.** Medium. Cheap to try; the linter bundle is 977 KB even when idle.

### 11. Keep `alwaysUpdateLinks` for now; do not hunt it first

**Why.** It is on, and it costs on rename. Bob operations are mostly in-note writes, not mass renames. Turning it off would break wikilink hygiene for a small gain.

**Confidence.** N/A (anti-recommendation).

### 12. Re-measure similar-tasks and idle-agenda on this host — this week, before code

**Why.** Research-era Mac numbers (4.7 ms spawn, 21 ms open-task scan, 43 ms p95 related lane) predate the current vault size, 8.1 MB ledger-tools bundle, and 4.5 GB swap. `capture-pomodoros --tasks` was 66 ms warm and 1.3 s once. If idle-agenda or similar-tasks hitch, the documented reopen is an in-app index or a daemon (`decisions:similar-tasks-are-a-settled-heads-up`, `decisions:mac-capture-is-a-thin-client`) — **after** items 1–7, because those numbers were taken on a thrashing machine.

**Do.** Time `bob capture-pomodoros --tasks -f json` and `bob capture-related` ten times after items 1–3. Compare to the 50 ms gate.

### 13. Debounce Bob plugin invalidation across tick windows — code, next

**Why.** `bob-ledger-tools` has 86 vault/metadata subscriptions. Tick’s 33 s projects/tasks/tidy pass is a modify storm. Each service already has some debounce (album 3 s, record preview 250 ms, freshness docs mention a debounced refresh); they are not one shared “vault is being maintained, wait” gate.

**Do.** A single `vaultBusy` / `bob_sync.lock` observer that coalesces relation-index, day-strip, mail-marks, keep-moving, areas, bank, and property-card `scheduleRefresh` for the duration of tick/sync, then one paint. Stay within “paint from cache, never spawn to paint.”

**Confidence.** High for hitch-during-tick; needs a plan and tests (`test:perf` already exists).

### 14. Split or lazy-load the 8.1 MiB ledger-tools and 5.3 MiB navigation bundles — code, later

**Why.** Those two files are 13.4 MiB of JS parsed on every Obsidian load, plus 542 KB of ledger-tools CSS. Species that are not on the screen (bank schema editor, album arrange, mail archive, stats dash) still load.

**Do.** Keep fragment concatenation, but delay-register heavy mixins until the note’s species matches (album host on album notes, bank host on `bank.md`, stats fetch on `dash_stats.md`). Performance tests already gate copy-chips at 35 ms CPU and the wikilink index at 16 ms chunks — add a load-time budget.

**Confidence.** Medium for RAM; high for startup. Large engineering. Does not require a CLI release train (`decisions:bob-cli-releases-ride-a-daily-train` applies to bob-cli, not plugins).

### 15. Warm index / daemon for `plan` and `walks` — code, only if item 12 fails

**Why.** `bob plan` 590 ms and `bob walks` 472 ms are vault scans. A resident daemon was rejected when spawn was 5 ms (`decisions:mac-capture-is-a-thin-client`). The reopen condition is measured Mac latency, not taste. An index daemon that answers plan/walks/stats from a snapshot would help Command Mode and any Obsidian UI that waits on those commands. It would not help property-card paint (already spawnless) and it would add a process on an 8 GB machine — so only after swap is gone.

**Confidence.** Medium. Right problem (scan, not spawn), wrong time until RAM is free.

### 16. Move the PDF library out of the Obsidian vault root — later, operational

**Why.** 1,485 tracked PDFs. Highlights and `bob ref` need `lib/`; Obsidian does not need `old_lib/` in the same folder tree. August audit: Mac Sync once excluded `lib`, `lit_review`, and `old_lib`. Core Obsidian still walks them.

**Do.** After item 3, if PDF entries still dominate the file explorer and cache, relocate `old_lib/` outside `~/bob` (or keep the git worktree but hide it from Obsidian with a leading-dot rename, which core already skips). Keep `lib/` if Highlights + `bob ref scan` require it; exclude it from Tasks/Dataview.

**Confidence.** Medium. Item 3 may be enough.

### 17. Archive `done/` harder so Tasks stops chewing closed work — later

**Why.** `done/gtd_daily_done.md` and `done/bob_done.md` alone are ~0.5 MB of `#task` lines. `bob task archive` exists; the remaining files are still in the live vault.

**Do.** Align with whatever `done_notes_archiving` research already proposed; exclude from Obsidian (item 3) even if git still tracks them.

### 18. Profiler pass in Obsidian DevTools — before more plugin code

**Why.** This report infers from sizes, settings, and host metrics. A 10-second Performance recording while doing `]s` / closing a task / opening `bob.md` will show whether the stall is `getAllPropertyInfos`, Dataview, Tasks cache, or a Bob decoration plugin.

**Do.** Obsidian → View → Toggle Developer Tools → Performance. Repeat in Restricted Mode with only `bob-ledger-tools` + `task-status-cycler` + vimrc. Restricted Mode vs full plugins is the fastest way to split “Bob plugins” from “Dataview/Tasks/metadata-menu.”

**Confidence.** Diagnostic, not an optimization. It should precede items 13–15.

## 11. Suggested trial order (one afternoon)

1. Plug in. Quit Wispr Flow and extra Chrome. Confirm swap dropping.
2. Collapse the right sidebar (item 2). Repeat a `]s` walk and a task close.
3. Add the four-folder exclusions (item 3) and reload.
4. Disable metadata-menu. Reload.
5. Dataview LP pretty-fields off; Tasks autosuggest off.
6. If still slow: Restricted Mode binary search (Bob plugins only vs community plugins only).
7. Only then change the LaunchAgent interval (item 7) and file a plugin-side debounce plan (item 13).

If step 1 alone makes Bob feel normal, stop. The rest is insurance as the vault keeps growing (6.9k → 10.9k files in three months).

## 12. What this report did not measure

- Obsidian renderer CPU profiles (needs GUI).
- Exact heap of the Electron renderer (RSS 289 MB is after compression).
- `bob capture-related` p95 on this host.
- Whether `mdutil` “unknown indexing state” means Spotlight is off for `~/bob` (`mdfind` returned 0 items — likely excluded, so Spotlight is probably not the tax).
- iCloud offload (vault is not under Desktop/Documents; brctl showed iCloud Drive sync disabled). macOS 26.1 had a famous Obsidian freeze from Desktop iCloud offload; that is **not** this machine’s layout.
- Plugin-by-plugin Restricted Mode timings.
- Whether Bases views are open in any hidden workspace.

## Sources

- Live Mac: `vm_stat`, `vm.swapusage`, `ps -axo rss`, `sw_vers`, `pmset`, LaunchAgent plist, `bob vault-sync status --json`, `bob tick` log, `workspace.json`, timed `bob` commands (2026-11-30).
- Vault: `~/bob` file counts, `.obsidian/community-plugins.json`, plugin `data.json` for Dataview / Tasks / metadata-menu / Linter / Templater, `app.json`, `core-plugins.json`.
- Code: `bob-plugins` plugin sizes and `vault.on` density; `src/native/vault_sync.rs` lock-then-`ls-remote`; `src/native/vault_rewrite/mod.rs` 3 s lock wait; `docs/tick.md`; `docs/stats.md` (340–370 ms `bob stats` on 2026-10-11).
- Decisions: `mac-capture-is-a-thin-client`, `idle-capture-shows-ledger-agenda`, `idle-capture-mirrors-walk-attention`, `similar-tasks-are-a-settled-heads-up`, `cabinets-absorb-catalogs-at-render-time`, `bob-cli-releases-ride-a-daily-train`.
- Prior research: `research:202608/obsidian_sync_footprint_audit_bob-cli-1l.1_20260827.md`.
- External: Obsidian forum `getAllPropertyInfos` stalls; Dataview#1280; Tasks#697, #891; macOS 26.1 iCloud-offload report (ruled out for `~/bob`).
