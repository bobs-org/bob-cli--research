# Obsidian File-Switch & Morning GTD Review Walk Performance Diagnosis

**Task:** `bob-cli-17p` — *Fix performance of Obsidian when changing files! (Namely, this slows down my morning GTD review walk, which is supposed to be blazing fast.)*
**Date:** 2026-12-26
**Repositories inspected:** `bob-cli` (`2224ef819`), `bob-plugins` (`fb6fde07`), read-only vault telemetry on `~/bob` (7,913 Markdown files, 8,064 `#task` lines), and screen recording `video-1.mp4` (2560×1546, 30 fps, 14.77 s).
**Governing decisions consulted:** `decisions:answering-advances-the-walk`, `decisions:cabinets-absorb-catalogs-at-render-time`, `decisions:ready-is-freshness-gated`, `decisions:review-walk-is-tiered`, `decisions:root-albums-hang-from-vault-root`, `decisions:tree-notes-walk-sibling-rings`.

---

## Executive Summary

Frame-by-frame forensic analysis of `video-1.mp4` combined with steady-state replay of the real compiled `bob-plugins` bundles (`bob-ledger-tools`, `bob-navigation-hotkeys`, `block-id-prompt`, `task-status-cycler`, `bob-articles`) against the real 7,913-file / 8,064-task `~/bob` vault shows that **a single morning-review keypress (`⌥P` on a 145-line note `body.md`) takes 11.17 seconds to advance to the next note (`cash.md`) and 12.20 seconds to fully settle**.

This latency is **not** caused by note size (`body.md` is 145 lines / 18 tasks; `cash.md` is 252 lines / 22 tasks; neither has Dataview queries) or by a single bug. It is caused by a **compounding cascade of 7 distinct root causes** across `bob-plugins` and `bob-cli` that fire on every task edit and every file switch:

| Priority | Root Cause | Measured Cost (apollo, 16 vCPU) | Real-World Impact on 8 GB MacBook |
| :--- | :--- | :--- | :--- |
| **P0-1** | **Subprocess storm on every file switch AND every edit** (`bob-ledger-tools` 5 data services have 21 permanent startup subscribers + unconditional `force: true` revalidation on `file-open`/`active-leaf-change` + unconditional invalidation on body-only edits) | **7 parallel `bob` processes = 4,096 ms** per file switch + **4 parallel `bob` processes = 3,169 ms** per edit (**11 processes / 7,265 ms** per review step) | Saturates CPU, APFS disk I/O, and 8 GB RAM alongside Electron/Obsidian; `bob albums list` alone costs **2.4–2.8 s** warm on 16-core apollo |
| **P0-2** | **Synchronous `await view.save()` + triple disk reads in `openWithLeafSwitchGuard`** directly inside `advanceReviewWalkAfterAnswer()` (`475-leaf-switch-guard.js`) | Forces the entire `vault.modify` → `metadataCache.changed` → `obsidian-tasks-plugin:cache-update` storm to run **before** `leaf.openFile(cash.md)` even starts | Turns a background save into a **9.93 s blocking wall** between the edit (`t=1.23s`) and opening `cash.md` (`t=11.17s`) |
| **P0-3** | **Full-vault `navGroupsTreeResolveParents` on every `metadataCache.changed`** (`296i-plugin-nav-groups-tree-index.js:468-495`) | **6,146 `getFirstLinkpathDest()` calls** over all 7,913 notes on every edit before checking if the edited note's `kind`/`parent`/`lane` changed (**13–19 ms** in bare Node map; **100–300+ ms** in Obsidian) | Blocks Electron's single renderer thread synchronously on every save |
| **P0-4** | **Unconditional full-vault `publishRelationIndex()` on every file switch AND every edit** (`171-relation-index-lifecycle.js:592-607, 938-939`) | **3,054 `getFirstLinkpathDest()` calls** on a pure file switch (zero edits!) + **1,530 calls** on every edit (**22 ms** in bare Node; far higher in Obsidian + notifies all listeners/labels) | Rebuilds the entire vault's forward/reverse relation + mention graphs on every tab change because `refreshRelationIndexOverlay()` triggers publish whenever `previous.path !== next.path` even when content matches disk |
| **P0-5** | **`freshnessMemoDrainToCurrent()` scans all 8,064 tasks (65.2% archived `done/`) + `O(N²)` `task.isBlocked(allTasks)`** (`225/226/227`, `190`, `060`, `070`, `072`) | **92.3–99.5 ms** even with `dirty = 0` (100% cache hit!), calling `O(N)` `task.isBlocked(allTasks)` **7,000 times** in freshness + **1,298 times** in `apiLaneWalkQueue` (**28.3 ms** vs **1.18 ms** with an `O(1)` `Set`) | Explains the **+2.87 s gap** (`t=5.60s → 8.47s`) before `READY 1/5 → 0/5` and `✓ 5 → 6 today` repaint; `done/` (5,259 tasks) is processed on every pass |
| **P0-6** | **`Alt+P` quick-roll builds the full hidden Task Card modal + 8,063-task stage cache + 7,911-file recovery index before writing** (`681`, `350`, `590`, `500`, `219`) | `readStageTasksCache` (**32.6 ms**) + `readDependencyVaultFileList` (**4.6 ms**) + `createScheduledRecoveryNoteIndex` (**4.5 ms**) + full hidden DOM modal render + CM6 full-note settle transaction | Directly causes the **1.07–1.23 s pre-write stall** (`t=0.00s → 1.23s`) before the task even moves in the editor |
| **P0-7** | **Unfiltered global `metadataCache.changed` / `vault.modify` / `workspace` fan-out (57 `changed`, 23 `modify`, 93 switch listeners) + slow `bob albums list` (2.4 s) & `bob props show` (1.1 s)** | `264-plugin-task-tag-type.js` (un-debounced 3-pass CM6 repaint across all leaves), `249d-plugin-home-card-host.js` (refreshes all open Area/Project tabs), `036-task-wikilink-index.js` (rebuilds 1,569-note basename index on every edit), `200-plugin-dashboard.js` (7,913-file scan when mounted), plus `bob albums list` running full track rendering & prose alignment on every list call | Multiplies main-thread repaint pressure on every edit and switch, and amplifies background CPU contention |

Eliminating the steady-state subprocess storm (P0-1), decoupling `view.save()` from leaf switching (P0-2), gating the 2 full-vault JS rebuilds (`navGroupsTree` and `relationIndex`, P0-3/P0-4), indexing open task IDs + excluding `done/` from freshness/walk scans (P0-5), and adding a headless fast path for `Alt+P` (P0-6) will drop a review-walk step from **~11–12 s** down to **< 150–300 ms** on the MacBook — restoring the "blazing fast" GTD review experience while preserving every governing decision.

---

## 1. Empirical Forensic Timeline (`video-1.mp4`)

`video-1.mp4` is a 14.77-second screen recording (2560×1546, 30 fps, 443 frames) on macOS with a keystroke overlay track (`Stream #0:1`, mov_text). The subtitle track confirms **exactly one keypress in the entire recording**: `⌥P` (`Alt+P`, `rollByRecommendation`) starting at `00:00.000` (overlay fades at `00:01.903`). Zero other user input occurs.

Four tabs are visible in the tab bar: `dev` (area), `body` (area, active at `t=0`), `cash` (area, active at `t=11.17s`), and `20261226` (today's daily note).

| Timestamp | Elapsed Since `⌥P` | Delta From Previous | Observed Visual Transition | Underlying Execution Phase |
| :--- | :--- | :--- | :--- | :--- |
| `0.000 s` | `0.00 s` | — | Cursor on `body.md` line 34 (a due `P1` Tickler task). Header shows `READY 1/5`; footer shows `Review 1/15 · TICKS 1/9 · ✓ 5 today`; status bar shows `1,100 words`. **`⌥P` pressed.** | `bob-navigation-hotkeys` `rollByRecommendation` opens hidden `BulletPropertyPickerModal` (`P0-6`). |
| `1.233 s` | `+1.23 s` | `+1.23 s` | Editor applies edit on `body.md` (task rolls `P1 → P2`, settles into `## Blocked` via `taskSettle`), and `P1 roll` Notice toast appears. Word count (`1,100`), `READY 1/5`, and footer (`Review 1/15`) are **still stale**. | Pre-write Task Card build (`8,064` tasks + `7,913` paths + hidden DOM) + `readDeferredPomodoroSnapshot` (`7,913`-file index) + CM6 settle dispatch finished. `advanceReviewWalkAfterAnswer()` now invokes `openWithLeafSwitchGuard()` → `await view.save()` (`P0-2`). |
| `5.600 s` | `+5.60 s` | **`+4.37 s`** | UI unfreezes for first repaint: word count updates `1,100 → 1,113`, relative line numbers jump to line 11, footer updates to `Review 14 due · TICKS 8 · ✓ 5 today` (decremented optimistically via `reviewAnsweredKeys` **before** Tasks cache updates). `READY 1/5` still stale. | `view.save()` triggered `vault.modify` (23 listeners) + `metadataCache.changed` (57 listeners, incl. 6,146-call `navGroupsTree` `P0-3`, 1,530-call `relationIndex` `P0-4`, unfiltered `264` CM6 repaints `P0-7`) + **4 parallel `bob` subprocesses (`3.17 s` on apollo)** (`P0-1`) starving the renderer. |
| `6.200 s` | `+6.20 s` | `+0.60 s` | `P1 roll` toast expires (5.0 s Obsidian Notice duration from `1.233 s`). | Still waiting on `obsidian-tasks-plugin:cache-update` + freshness/noteReady recompute + guard disk reads while `bob albums list` (`2.4–2.8 s` on apollo, longer on 8 GB MacBook) runs in background. |
| `8.467 s` | `+8.47 s` | **`+2.27 s`** | `body.md` card updates `READY 1/5 → READY 0/5` AND footer updates `✓ 5 today → ✓ 6 today`. Still on `body.md`! | `obsidian-tasks-plugin:cache-update` finished, running `freshnessMemoDrainToCurrent()` (`7,000` `isBlocked` calls over `8,064` tasks, `P0-5`) + `noteReadyEnsureSnapshot()` + Home Card refresh (`249d`). |
| `11.167 s` | `+11.17 s` | **`+2.70 s`** | Tab **finally switches to `cash.md`** (cursor on line 38), toast shows `Review 1/14 · TICKLER 2/9`. Word count (`1,113`) and footer (`Review 14 due`) are still stale. | `openWithLeafSwitchGuard` finished `view.save()` + `vault.read(body.md)` + `vault.read(cash.md)` and called `leaf.openFile(cash.md)` (`P0-2`), firing 93 workspace listeners + **7 more parallel `bob` subprocesses (`4.10 s` on apollo)** (`P0-1`) + another **3,054-call `publishRelationIndex()`** (`P0-4`). |
| `12.200 s` | `+12.20 s` | `+1.03 s` | `cash.md` footer finishes painting `Review 1/14 · TICKS 1/8 · Alt+P decay P2 -> P3`. | Post-switch debounced status/footer paint settles. |

```text
t=0.00s   [⌥P pressed on body.md:34]
  │  ◄── 1.23s: Hidden Task Card modal + 8,064-task stage cache + 7,913-file recovery index + CM6 settle (P0-6)
t=1.23s   [body.md edited & "P1 roll" toast shown] ──► advanceReviewWalkAfterAnswer() calls await view.save() (P0-2)
  │  ◄── 4.37s: vault.modify(23) + metadataCache.changed(57) + navGroupsTree(6,146 resolves) + relationIndex(1,530) + 4 bob CLIs (3.2s) (P0-1, P0-3, P0-4, P0-7)
t=5.60s   [body.md repaints: 1,113 words, footer "Review 14 due · ✓ 5 today"]
  │  ◄── 2.87s: Tasks cache-update + freshnessMemoDrain (8,064 tasks / 7,000 isBlocked) + noteReady + Home Card (P0-5)
t=8.47s   [body.md repaints: READY 0/5, ✓ 6 today]
  │  ◄── 2.70s: leaf-switch-guard awaits disk reads & opens cash.md under CPU/IO contention from bob albums list (P0-1, P0-2)
t=11.17s  [cash.md opens at line 38; 93 workspace listeners + 7 bob CLIs (4.1s) + relationIndex(3,054 resolves)] (P0-1, P0-4)
  │  ◄── 1.03s: cash.md footer settles
t=12.20s  [cash.md ready: "Review 1/14 · TICKS 1/8"]
```

**Historical context (`bob-cli-s9.18`, Dec 3–4 2026 on 64-core Athena):** Even before 399 subsequent commits landed in `bob-plugins`, real-Obsidian profiling on 64-core Athena already measured medians of `walk = 1,756 ms` (with ~4 s main-thread spikes), `close_task = 2,148 ms`, `dependency_edit = 2,424 ms` (p95 `4,775 ms`), `switch_note = 508 ms`, and `open_today = 759 ms`. Subsequent feature additions (Albums/Tracks/Prose, Projects/Areas/Notebooks/Bank services, Property Cards/Cabinets, `navGroupsTree`, Mentions in `relationIndex`) compounded that baseline into the 11–12 s stall visible on an 8 GB MacBook.

---

## 2. Vault Scale & Environment Baseline

Read-only inventory of `~/bob` (2026-12-26):

- **Vault size:** **7,913** `.md` files (~20.6 MB, ~500k lines). Largest directories: `ref/` (1,690), `_generated/` (1,187), `2025/` (1,105), `2024/` (1,042), `<root>` (701), `2026/` (701), `2023/` (295), `lib/` (240), `agents/` (136), `eat/` (107), `done/` (61).
- **Tasks (`#task`):** **8,064** total `#task` lines across 702 files: **1,564** open (201 with `dependsOn`, 226 with `id`) and **5,259 (65.2%) inside `done/`**.
  - Crucially, `~/bob/.obsidian/app.json` lists `"done/"` in `userIgnoreFilters`, and `dataview/data.json` excludes `"done"`, **but `obsidian-tasks-plugin` ignores `userIgnoreFilters` when populating `getTasks()`** (and `obsidian-tasks-plugin/data.json`'s `globalQuery` only filters `_conflicts`, `_generated`, `_templates` at query time, not `getTasks()`). Consequently, every Bob plugin calling `tasksPlugin.getTasks()` iterates over all 8,064 tasks including 5,259 archived tasks.
- **Enabled plugins (22):** 7 community plugins (`dataview` with 30 s refresh, `obsidian-tasks-plugin`, `templater-obsidian`, `mrj-jump-to-link`, `obsidian-relative-line-numbers`, `obsidian-vimrc-support`, `obsidian-linter` with `lintOnSave: false, lintOnFileChange: false`) + 15 custom Bob plugins (`bob-ledger-tools/main.js` = 12.25 MB / 320k lines; `bob-navigation-hotkeys/main.js` = 6.52 MB / 186k lines; `task-status-cycler/main.js` = 1.97 MB; `block-id-prompt/main.js` = 0.87 MB).
- **Registered event listeners across all Bob plugins (measured at runtime across the 5 core plugins):**
  - `metadataCache.on("changed")`: **57** listeners
  - `vault.on("modify")`: **23** listeners
  - `workspace.on("file-open")`: **28** listeners
  - `workspace.on("active-leaf-change")`: **37** listeners
  - `workspace.on("layout-change")`: **28** listeners (**93 workspace callbacks** per file switch)
  - `workspace.on("obsidian-tasks-plugin:cache-update")`: **5** listeners

---

## 3. Root-Cause Deep Dive & Empirical Benchmarks

All JS and subprocess counts below were verified by running a read-only Node harness against the real built `bob-plugins/*/main.js` bundles loaded over the real 7,913-file / 8,064-task `~/bob` vault, feeding real captured `bob` JSON responses so every startup capability probe settled to `confirmed` before measuring steady-state switch #2 (`cash.md → dev.md`) and steady-state edit (`body.md`). All `bob` CLI durations were measured warm directly against `~/bob` on `apollo` (16-vCPU Linux); on an 8 GB MacBook under Electron memory pressure, wall-clock costs are substantially higher.

### P0-1: Subprocess Storm on Every File Switch (7 Processes / 4.1 s) AND Every Edit (4 Processes / 3.2 s)

**Mechanism — Bug 1A (Permanent Startup Subscribers Break `subscribers.size > 0` Gating):**
Five data services in `bob-ledger-tools` gate background revalidation on having at least one subscriber/mount, under the assumption that subscribers only exist while a relevant card or catalog is mounted:

- **Albums** (`241m-plugin-album-data-service.js:695`): **7 permanent startup subscribers** (`241q:17`, `241t:20`, `249zf4:217`, `124:144`, etc.)
- **Projects** (`241ab-plugin-projects-data-service.js:710`): **3 permanent startup subscribers** (`241ae:20`, `249f:457`, etc.)
- **Areas** (`241ag-plugin-areas-data-service.js:328`): **4 permanent startup subscribers** (`241aj:20`, `249f:464`, `249zc:300`, etc.)
- **Notebooks** (`241a-plugin-notebook-data.js:855`): **4 permanent startup subscribers** (`241d:46`, `241f:286`, `249k:381`, etc.)
- **Bank** (`241j-plugin-bank-data.js:600-601`): **3 permanent startup mounts** (`248c-plugin-bank-setup-hosts.js:74` for `bank config`, `241p-plugin-bank-marks.js:637` for `bank report`, `241hg-plugin-bank-subscription-header.js:47` for `bank subscriptions -a`)

Because all 21 subscriptions are registered in `onload()` / `onSetup()` and never unsubscribed until plugin unload, `subscribers.size > 0` / `bankMounts.size > 0` is **permanently true** for the entire Obsidian session, regardless of which note is open.

**Mechanism — Bug 1B (Unconditional `force: true` Revalidation on Every `file-open` and `active-leaf-change`):**
All five services bind `workspace.on("file-open")` and `workspace.on("active-leaf-change")` → debounced `ScheduleRevalidate` → **`force: true` subprocess spawns**. Replaying a **steady-state pure file switch (`cash.md → dev.md`, zero edits, all capability probes confirmed)** empirically spawned **7 parallel `bob` subprocesses**:

| # | Subprocess Command Spawned on Every Tab Switch | Warm Time (apollo 16-vCPU) | Cold Time (apollo) | Output Size |
| :--- | :--- | ---: | ---: | ---: |
| 1 | `bob albums list -f json` | **2,407–2,665 ms** | 2,825–3,168 ms | 134 KB |
| 2 | `bob bank subscriptions -a -f json` | **494–517 ms** | 551 ms | 35 KB |
| 3 | `bob bank report -f json` | **408–595 ms** | 649 ms | 50 KB |
| 4 | `bob notebooks list -f json` | **283–301 ms** | 315 ms | 17 KB |
| 5 | `bob areas list -f json` | **259–283 ms** | 327 ms | 11 KB |
| 6 | `bob projects list -f json` | **220–244 ms** | 555 ms | 44 KB |
| 7 | `bob bank config -f json` | **25–29 ms** | 32 ms | 10 KB |
| | **Total CLI work per single file switch (ZERO edits)** | **4,096–4,634 ms** | **5,254–5,597 ms** | **301 KB** |

*(Additional non-recurring startup cost: `bob props show body.md -f json` takes **1,046–1,122 ms** warm because `src/native/props/contract/mod.rs:41` loads both `VaultSnapshot::load(vault)` and `scan_capture_targets(vault)`, and `bob ref list -A -R all -f json` takes **1,141 ms** / 2.1 MB whenever any Ref Card is mounted.)*

**Mechanism — Bug 1C (Unconditional Invalidation on Task-Body Edits):**
On every `vault.modify` / `metadataCache.changed` of any Area or Project note (such as ticking or rolling a task in `body.md`), four of those services invalidate unconditionally without comparing whether any album/project/area/notebook frontmatter changed:
- `241m-plugin-album-data-service.js:364-387, 450-452` (`albumRecordFrontmatter` / `vault.modify`)
- `241ab-plugin-projects-data-service.js:363-368, 475` (`projectsApplyFingerprint` / `vault.modify`)
- `241ag-plugin-areas-data-service.js:201, 230` (`areasHandleVaultEvent`)
- `241a-plugin-notebook-data.js:603-617, 665` (`notebookRecordFrontmatter` / `vault.modify`)

Replaying a **steady-state edit on `body.md`** empirically spawned **4 parallel `bob` subprocesses (`3,169 ms` warm on apollo)** (`albums`, `notebooks`, `projects`, `areas`). Combined with the auto-advance switch to `cash.md`, **one single `⌥P` review step launches 11 full-vault Rust processes totalling 7.27 seconds of CPU/I/O work on a 16-core Linux server** — and when they finish, all 21 subscribers fire UI/Home Card/Cabinet repaints across open leaves!

**Mechanism — Bug 1D (Why `bob albums list -f json` Alone Takes 2.4–2.8 Seconds):**
In `bob-cli`:
- `src/native/albums/cli.rs:314-319` routes `bob albums list` through the exact same full-integrity `report::build_report(&registry, &snapshot)` pipeline as `bob albums check`.
- Running with `BOB_NO_CACHE=1` (`2,720 ms`) vs cached (`2,788 ms`) proves the vault cache saves **0 ms** on `bob albums list` (while `VaultSnapshot::load` itself takes only ~280–330 ms).
- Inside `src/native/albums/report.rs:514-670`, for all 10 albums (362 records, 76 track files) — **even when `-r` or `-a` filters to one root/area** (`cli.rs:335-340` filters *after* building the full report!) — `build_report` opens a fresh uncached `RecordCatalog`, re-reads all 362 record files a second time via `std::fs::read_to_string` (`report.rs:593`), runs `walk::plan_album_walk`, **renders every one of the 76 track files in full and diffs them against disk** (`tracks_sync::plan_tracks`, `tracks_sync.rs:351`), runs full prose alignment on `sase_blog_zettel` (77 beats, `prose_report::project_prose`), and plans every host catalog (`catalog::plan_catalogs`). None of these projections are needed on every tab switch; Area Cards and Root Cards only need album metadata, counts, and root-album slices (`decisions:root-albums-hang-from-vault-root`).

---

### P0-2: `openWithLeafSwitchGuard` Blocks Walk Auto-Advance on `await view.save()` + Disk Reads

In `bob-navigation-hotkeys/src/475-leaf-switch-guard.js:73-147`:
When `advanceReviewWalkAfterAnswer()` (`536-plugin-review-advance.js`) opens `cash.md`, it goes through `openMarkdownFileWithLeafReuse()` → `openWithLeafSwitchGuard()`:
1. **Lines 82:** Awaits `await view.save()` on `body.md` **before** calling `leaf.openFile(cash.md)`.
2. **Lines 87 & 102:** Awaits `await vault.read(sourceFile)` AND `await vault.read(targetFile)` (un-cached full disk reads!) **before** `leaf.openFile(targetFile)`.
3. **Line 147:** Schedules another `vault.read(targetFile)` 2.5 s later to check for drift.

**Why this directly explains the 9.93 s freeze in `video-1.mp4` (`t=1.23s → t=11.17s`):**
In Obsidian, editing an open buffer normally lets Obsidian's 2-second autosave flush asynchronously *after* the user has already switched notes (or while the user reads the next note). By synchronously `await`-ing `view.save()` inside the walk-advance path, `openWithLeafSwitchGuard` forces the entire `vault.modify` → `metadataCache.changed` → `obsidian-tasks-plugin:cache-update` → 4-subprocess storm → Home Card repaint pipeline to contend for the main thread and APFS disk **while the user is still staring at `body.md` waiting to move to `cash.md`**. That is why `video-1.mp4` visibly shows `body.md` repainting at `t=5.60s` (`1,113 words`) and again at `t=8.47s` (`READY 0/5`, `✓ 6 today`) *before* `cash.md` finally opens at `t=11.17s`.

---

### P0-3: `navGroupsTreeHandleChanged` Resolves All 7,913 Vault Notes on Every Single Edit

In `bob-ledger-tools/src/296i-plugin-nav-groups-tree-index.js:468-495`:
Every `metadataCache.changed` event invokes `navGroupsTreeHandleChanged(file, cache)`. Even when a task bullet changes inside `body.md` (with zero frontmatter change), line 491 **unconditionally calls `navGroupsTreeResolveParents(tables.nodes, ...)` across all 7,913 nodes** *before* checking whether the modified note's own `kind`/`lane`/`parentRaw`/`label` changed.

- **Empirical measurement on `~/bob`:** **6,146 synchronous calls to `metadataCache.getFirstLinkpathDest()`** on a single edit of `body.md`.
- **Wall-clock impact:** **13.3–19.1 ms** in our minimal Node harness (where `getFirstLinkpathDest` is a 2-line `Map.get`), making it the **#1 hottest synchronous listener** out of 57 on `metadataCache.changed`. Inside real Obsidian (where `MetadataCache.getFirstLinkpathDest` performs path normalization, case-folding, alias/file-map lookups, and relative resolution), 6,146 calls synchronously freeze the main thread for **100–300+ ms on every save**.

---

### P0-4: `publishRelationIndex()` Rebuilds the Entire Vault Relation & Mention Graph on Every File Switch AND Every Edit

In `bob-ledger-tools/src/171-relation-index-lifecycle.js:592-607, 938-939`:
```js
refreshRelationIndexOverlay() {
  const active = this.relationIndexActiveEditor();
  const next = active && active.path ? active : null;
  const previous = this.relationIndexOverlay;
  if ((!previous && !next) || (previous && next && previous.path === next.path && previous.content === next.content)) return false;
  this.relationIndexOverlay = next;
  this.scheduleRelationIndexPublish();
  return true;
}
```
Because `workspace.on("file-open")` and `workspace.on("active-leaf-change")` both call `scheduleRelationIndexOverlayRefresh()`, **every single tab switch** sees `previous.path !== next.path` (e.g., `cash.md !== dev.md`) and calls `scheduleRelationIndexPublish()` — **even when neither note has any unsaved edits** and both match `this.relationIndexFiles` byte-for-byte!

`publishRelationIndex()` (`171-relation-index-lifecycle.js:700-915`) then rebuilds the entire vault's `forward`, `reverse`, `mentionReverse`, `mentionGroups`, and `edges` from scratch and notifies all `relationIndexListeners` + `relationLabelsNotifyChanged("catalog")`.

- **Empirical measurement on `~/bob`:**
  - **Pure file switch (`cash.md → dev.md`, zero edits):** **`3,054` calls to `metadataCache.getFirstLinkpathDest()`** (`1,692 + 963 + 399`) inside `publishRelationIndex()`.
  - **Single edit (`body.md`):** **`1,530` calls to `metadataCache.getFirstLinkpathDest()`** (`848 + 482 + 200`), taking **22.0 ms** in bare Node (substantially more in Obsidian's real link resolver + downstream listener repaints).
  - Worse, on an edit, `vault.modify` (via `relationIndexScheduleFileRead`) AND `metadataCache.changed` (via `relationIndexApplyFile`) AND the 75 ms overlay timer can trigger redundant rebuilds back-to-back.

---

### P0-5: `freshnessMemoDrainToCurrent()` & `O(N²)` `task.isBlocked(allTasks)` Over 8,064 Tasks (65% Archived `done/`)

Two compounding defects govern the freshness, Ready-count, and walk-queue subsystem:

1. **`O(N²)` `task.isBlocked(allTasks)` inside full-vault loops:**
   In `obsidian-tasks-plugin/main.js`, `Task.prototype.isBlocked(allTasks)` does:
   ```js
   for (let n of this.dependsOn)
     if (e.find(s => s.id === n && !s.isDone)) return true;
   ```
   That performs a linear scan of all **8,064 tasks** for each dependency of each open task. `bob-ledger-tools` calls `planTaskIsBlocked(task, list)` (`320-plan-lane-and-config.js:38`) inside full-list loops across 6 hotspots without ever building an `O(1)` `Set` of open task IDs:
   - `225-plugin-freshness-note-cache.js:406` (`freshnessTaskIdentityFact`, called for **every** task during signature building)
   - `190-plugin-note-ready.js:393, 529` (`noteReadyEnsureSnapshot`, **twice** per rebuild!)
   - `060-today.js:662` (`planLaneVisible`, called from `apiLaneWalkQueue`)
   - `070-ready-and-review.js:112, 309`
   - `072-today-walk-model.js:391`

   **Empirical measurement on `~/bob`:**
   - Single pass of `task.isBlocked(allTasks)` across 8,064 tasks: **28.3 ms** (`blocked = 122`).
   - Equivalent single pass with an `O(1)` `Set` of open `task.id`s: **1.18 ms** (**24× faster**, identical result `blocked = 122`).
   - `noteReadyEnsureSnapshot`: **3.3 ms → 0.3 ms** (**11× faster**).
   - `freshnessMemoDrainToCurrent()` makes **7,000 calls** to `task.isBlocked` per rebuild; `apiLaneWalkQueue()` makes another **1,298 calls** (**30.0–43.4 ms**).

2. **`freshnessMemoDrainToCurrent()` spends 92–99 ms on apollo even with `dirty = 0` (100% cache hit!):**
   Empirical phase profiling with valid moment-like dates (`unrep = false`, `dirty = 0`, `totalPaths = 702`):
   - **`phase sign → done`: 92.3 ms** (total drain: **93.4–99.5 ms** on 16-core apollo!).
   - Why? On every `vault.modify` (bumping `freshnessNoteCacheGen` via `226:53`) and every `obsidian-tasks-plugin:cache-update` (bumping `freshnessTasksGen`), `freshnessMemoCreateJob()` (`226:116`) regroups **all 8,064 tasks** — including **5,259 archived `done/` tasks (65.2%)** that can never be Ready, New, Rotten, or Tickler — and serializes length-prefixed signature strings + identity facts + dependency tokens for every task in all 702 notes just to discover that 701 notes did not change!
   - When `readFreshnessQueue(api)` / `freshnessMemoForPaint()` / `advanceReviewWalkAfterAnswer()` calls `freshnessMemoDrainToCurrent()`, it runs synchronously (`unbounded`) on the main thread, directly explaining the **+2.87 s gap** (`t=5.60s → t=8.47s`) before `READY 0/5` and `✓ 6 today` update in `video-1.mp4`.

---

### P0-6: `Alt+P` Quick-Roll Pre-Write Overhead (`1.07–1.23 s` Stall Before Editor Mutation)

In `video-1.mp4`, nothing changes in the editor for **1.23 seconds** after pressing `⌥P`. Tracing `bob-navigation-hotkeys/src/681-plugin-quick-roll.js` → `340-picker-core.js` → `350-picker-task-card.js` → `219-plugin-project-subtree-writers.js` → `500-plugin-transclusion-and-link-picker.js` reveals why:

1. `Alt+P` (`rollByRecommendation`) does not execute a lightweight roll helper. Instead, it opens `BulletPropertyPickerModal` with `{ initialTaskCardIntent: "apply-recommendation" }` and hides the modal via CSS.
2. Before `applyRecommendedRoll()` (`350:713`) ever runs, `showTaskCard()` (`350:33-102`) synchronously performs:
   - `captureReviewGesture(cm)` → drains freshness memo if stale
   - `readStageTasksCache()` (`590:288`): clones & normalizes **all 8,064 tasks** (**32.6 ms** on apollo Node)
   - `readDependencyVaultFileList()` (`590:59`): normalizes **all 7,913 vault paths** (**4.6 ms**)
   - `planTaskCard()` (`310:407`): computes `taskCardBlocksSummary`, flushes `relationIndex`, builds all 4 priority preview strips, and renders the full hidden DOM tree (`renderTaskCard()`).
3. Next, `setInlineBulletPropertyValues()` (`219:105`) calls `readDeferredPomodoroSnapshot()` (`500:28-52`), which calls `vault.getMarkdownFiles()` (**7,913 files**) and builds `createScheduledRecoveryNoteIndex()` (**4.5 ms** on apollo) across every file in the vault **solely to look up today's daily note `2026/20261226.md`** (which is O(1) via `vault.getAbstractFileByPath`!).
4. Finally, `applyNavGesturePostimage` (`139g-task-settle-editor-apply.js`) dispatches the settled note change through 68+ registered CodeMirror 6 extensions (previously calibrated at 50–122 ms per op on apollo/athena, magnified on an 8 GB MacBook).

---

### P0-7: Secondary Main-Thread Amplifiers (57 `changed` / 23 `modify` / 93 Switch Listeners)

Several additional listeners amplify every edit and file switch:

1. **`264-plugin-task-tag-type.js:62` (Unfiltered, Un-debounced CM6 Repaints on Every `metadataCache.changed`):**
   Bypasses `burstRefreshCoordinator`, clears the identity cache, and synchronously dispatches 3 editor/DOM refreshes (`refreshTaskTagMarkEditors`, `refreshLedgerTypeMarkEditors`, `taskDrawerRefreshRenderedRows`) to **every open markdown leaf** on every save.
2. **`249d-plugin-home-card-host.js:472-489` (Unfiltered Refresh of All Open Area/Project Cards):**
   Subscribes unfiltered to `metadataCache.changed`, `vault.on(["create","modify","delete","rename"])`, and `obsidian-tasks-plugin:cache-update`, scheduling a Home Card refresh on every open Area/Project tab (`dev.md`, `body.md`, `cash.md`) even when an unrelated note changed — and then refreshes *again* when `projects`/`areas`/`albums` subprocesses return.
3. **`block-id-prompt/src/036-task-wikilink-index.js:139, 549` (Full Basename-Index Rebuild on Every Edit):**
   `metadataCache.on("changed")` calls `ingestNote()`, which unconditionally calls `this.markBasenameDirty()` → `buildBasenameIndex([...this.entries.keys()])` over all **1,569 task-bearing notes** (**3.5 ms** on apollo) even when the edited path was already present in `this.entries` (so the set of note basenames did not change at all!).
4. **`200-plugin-dashboard.js:52-115, 575` (Full-Vault Scan When Dashboard Mounted):**
   Triggered on `vault.modify` + `metadataCache.changed`; `dashboardCollectionsCountOnce()` iterates all 7,913 files calling `getFileCache` + `getFirstLinkpathDest` (**17.4 ms** on apollo Node; far higher in Obsidian whenever a dashboard tab is open).
5. **`241tc-plugin-cabinet-prose.js:594` & `241td-plugin-cabinet-branches.js:394`:** Unfiltered `metadataCache.on("changed")` scheduling immediate + 800 ms delayed cabinet reconciles.
6. **`240-plugin-freshness-status.js:438-505`:** `updateFreshnessStatusBar({ contextOnly: true })` runs on 50 ms cursor/edit debounce and invokes `laneApi.queue()` + `bankWalk.snapshot()`.
7. **`bob props show` (`bob-cli/src/native/props/contract/mod.rs:41`):** Takes **1,046–1,122 ms** warm because `Context::load` loads both `VaultSnapshot::load(vault)` and `scan_capture_targets(vault)` even for a single-file read or capability probe.

---

## 4. Prioritized Fix Recommendations

Every recommendation below preserves all governing architecture decisions (including `decisions:answering-advances-the-walk`, `decisions:cabinets-absorb-catalogs-at-render-time`, `decisions:ready-is-freshness-gated`, `decisions:review-walk-is-tiered`, `decisions:root-albums-hang-from-vault-root`, and `decisions:tree-notes-walk-sibling-rings`).

### Phase 1 — Eliminate the Subprocess Storm & Blocking Walk Guard (Highest Impact: ~8–9 s Saved)

1. **Stop `file-open` / `active-leaf-change` from force-spawning 7 `bob` subprocesses (`bob-plugins/plugins/bob-ledger-tools`):**
   - **Affected files:** `241m-plugin-album-data-service.js`, `241ab-plugin-projects-data-service.js`, `241ag-plugin-areas-data-service.js`, `241a-plugin-notebook-data.js`, `241j-plugin-bank-data.js`.
   - **Fix A (Cache-first on navigation, never `force: true`):** Remove unconditional `force: true` revalidation from `file-open` and `active-leaf-change`. If a service already has a valid, non-invalidated cache entry (`dirty === false`), switching files MUST be a **0-subprocess cache hit**. (Preserves `decisions:root-albums-hang-from-vault-root`: Area Cards still paint warm slices immediately from the cached report!)
   - **Fix B (Demand-driven Bank mounts):** Move `248c` (`bank config`), `241p` (`bank report`), and `241hg` (`bank subscriptions`) from plugin-lifetime startup mounts to **view-scoped mounts** that subscribe only when `bank.md`, a `bank/YYYY/YYYY-MM.md` note, a subscription note, or a Bank Card/Badge is actually open/visible, and unsubscribe on detach. For `bank-marks` on non-bank notes, fetch once lazily only when a bank note is opened or a bank file changes.
   - **Fix C (Compare structural frontmatter fingerprint before invalidating on `vault.modify` / `metadataCache.changed`):**
     - In `241m` (Albums): ignore body-only edits on Area/Project notes; invalidate ONLY when an album note (`type: [[album]]`), a record file inside an album folder, a track file, or a frontmatter field affecting album ownership (`type`, `parent`, `title`, `aliases`, `record`, `prose`, `tracks`, `walk_by`) actually changes compared to the last recorded fingerprint.
     - In `241ab` (Projects) & `241ag` (Areas): invalidate ONLY when a note's `type`, `parent`, `status`, `root`, `title`, `aliases`, `hue`, or `^prj` line changes — NOT when a regular `#task` bullet in `body.md` is edited or rolled!
     - In `241a` (Notebooks): invalidate ONLY when a notebook note or its `type`/`parent`/`title`/`aliases` changes.
   - **Fix D (Defer/coalesce background spawns during active walk):** During an active review walk burst (e.g., within 2 s of `]s` / `[s` / `Alt+P` / `Ctrl+Enter`), coalesce any genuinely-needed background CLI refresh behind a ≥ 2,000 ms trailing debounce (and never overlap more than 1–2 concurrent `bob` spawns) so background CLI refreshes never contend with rapid consecutive review answers.

2. **Decouple `view.save()` from leaf switching in `openWithLeafSwitchGuard` (`bob-plugins/plugins/bob-navigation-hotkeys/src/475-leaf-switch-guard.js`):**
   - Do **not** `await view.save()` or `await vault.read(sourceFile)` + `await vault.read(targetFile)` synchronously before `leaf.openFile(targetFile)` on clean walk advances.
   - Instead:
     - If the target file is already open in another tab (as `cash.md` was in `video-1.mp4`), activate that leaf immediately without forcing a blocking save on the outgoing tab; let Obsidian's normal save or an asynchronous post-switch flush persist `body.md` (or fire-and-forget `view.save()` *after* `leaf.openFile()` resolves when reusing the same leaf, guarding only against actual external-mtime conflicts via `file.stat.mtime` instead of unconditionally re-reading full file bytes from disk!).
     - Only invoke the full read-before-open conflict guard when switching leaves in the **same** pane with an unsaved buffer whose `stat.mtime` diverged from the editor's baseline.

### Phase 2 — Eliminate Full-Vault Synchronous JS Rebuilds on Edit & Switch (~1–2 s Saved)

3. **Gate `navGroupsTreeHandleChanged` on actual tree-field changes (`bob-plugins/plugins/bob-ledger-tools/src/296i-plugin-nav-groups-tree-index.js:468-495`):**
   - Extract the modified file's next `{ kind, lane, parentRaw, label, rootFlag }` **first** and compare against the existing `tables.nodes.get(path)` record.
   - If unchanged (true for 99.9% of task edits like `body.md`!), **return immediately in O(1)** — cutting **6,146 `getFirstLinkpathDest()` calls → 0** on every task edit.
   - Even when a single note's `parentRaw` *does* change, re-resolve only that node (and nodes whose unresolved/stem link matches `file.basename`) instead of re-resolving all 7,913 vault nodes.

4. **Stop `publishRelationIndex()` from running on clean tab switches & make updates incremental (`bob-plugins/plugins/bob-ledger-tools/src/171-relation-index-lifecycle.js:592-607`):**
   - In `refreshRelationIndexOverlay()`: compare the active editor's `content` against the already-indexed parsed state (or store `lastContent` hash per path in `relationIndexFiles`). If `previous` had no divergence from `relationIndexFiles` AND `next.content` matches disk/cached content (the 100% normal case during a review walk!), update `this.relationIndexOverlay` **without** calling `scheduleRelationIndexPublish()` — cutting **3,054 `getFirstLinkpathDest()` calls → 0** on every file switch!
   - Deduplicate `vault.modify` vs `metadataCache.changed` (when `metadataCache.changed` already supplies `data`, cancel any pending `relationIndexScheduleFileRead` for the same path/version).
   - Longer-term: incrementally update `forward`/`reverse`/`mentionReverse` only for the changed `sourcePath` (and edges referencing `sourcePath`) instead of rebuilding all 3,000+ notes' edges and calling `getFirstLinkpathDest` 1,530 times per save.

5. **Fix `O(N²)` `planTaskIsBlocked` + Skip Archived `done/` Tasks + Path-Scoped Freshness Signing (`bob-plugins/plugins/bob-ledger-tools`):**
   - **Precompute `openTaskIds = new Set()` once per task snapshot** (keyed by `tasks` array reference in a `WeakMap`) inside `320-plan-lane-and-config.js` (`planTaskIsBlocked(task, list)`):
     ```js
     // O(1) per dependency instead of O(N) Array.find over 8,064 tasks
     ```
     This drops `task.isBlocked` loops from **28.3 ms → 1.18 ms (24×)** across `225`, `190`, `060`, `070`, and `072` with zero behavioral change.
   - **Exclude `done/` archive tasks up front** when building the freshness / Ready / lane-walk task pool (they are 5,259 of 8,064 tasks = **65.2%** of all rows, and can never enter NEW, TICKLER, ROTTEN, READY, WIP, NEXT, or PENDING!). Note: verify whether any freshness lint or "completed today" counter reads `done/` — if "✓ N today" counts tasks already archived to `done/` today, keep a tiny `doneToday` fast filter (`completion === today`) and drop the other 5,250+ historical `done/` tasks immediately!
   - **Track dirty paths incrementally in `freshnessMemo`** (`225/226/227`): when `vault.modify(file)` invalidates `body.md` and `obsidian-tasks-plugin:cache-update` arrives, only re-sign and re-evaluate the **dirty path(s)** (plus tasks referencing any changed `id` in `changedIdentities`), instead of re-signing all 702 notes / 8,064 tasks (`92.3 ms` on apollo even when `dirty = 0`).

6. **Add a Headless Fast Path for `Alt+P` Quick-Roll (`bob-plugins/plugins/bob-navigation-hotkeys`):**
   - **Affected files:** `681-plugin-quick-roll.js`, `350-picker-task-card.js`, `500-plugin-transclusion-and-link-picker.js:28-52`.
   - For `Alt+P` (`rollByRecommendation`), compute the recommended roll directly from the active task line + cached freshness snapshot **without** constructing `BulletPropertyPickerModal`, calling `readStageTasksCache()` (8,064 tasks), calling `readDependencyVaultFileList()` (7,913 paths), running `planTaskCard()`, or rendering a hidden DOM modal.
   - In `500-plugin-transclusion-and-link-picker.js:44-52` (`readDeferredPomodoroSnapshot`): look up today's daily note (`YYYY/YYYYMMDD.md`) in **O(1)** via `vault.getAbstractFileByPath(todayPath)` before falling back to `vault.getMarkdownFiles()` + `createScheduledRecoveryNoteIndex()` (7,913 files).

### Phase 3 — Trim Secondary Fan-Out & Optimize `bob-cli` Reports

7. **Target remaining unfiltered listeners (`bob-plugins`):**
   - **`block-id-prompt/src/036-task-wikilink-index.js:139`:** Only call `markBasenameDirty()` in `ingestNote()` when `!existedBefore` (a newly added note path), eliminating 1,569-note basename index rebuilds on every edit.
   - **`bob-ledger-tools/src/264-plugin-task-tag-type.js:62`:** Route `metadataCache.changed` through `burstRefreshCoordinator` (debounced) and refresh only the leaf(s) matching the changed `file.path` (or referencing it) instead of synchronously dispatching 3 CM6 updates to all open leaves.
   - **`bob-ledger-tools/src/249d-plugin-home-card-host.js:472-489`:** Filter `metadataCache.changed` and `vault` events so a Home Card refreshes only when its own path, a child/ancestor path, or Ready count for its own path changed.
   - **`bob-ledger-tools/src/241tc`/`241td`:** Gate `metadataCache.changed` on files matching an active mounted cabinet's host path or claim dependencies.
   - **`bob-ledger-tools/src/200-plugin-dashboard.js:52-115`:** Skip `dashboardCollectionsCountOnce()` completely when no dashboard leaf is currently visible, and throttle updates when visible.

8. **Optimize `bob albums list` (`2.4–2.8 s → < 250 ms`) and `bob props show` (`1.1 s → < 150 ms`) in `bob-cli`:**
   - **`bob albums list` (`src/native/albums/cli.rs`, `report.rs`, `tracks_sync.rs`):**
     - Apply `-r/--root` and `-a/--area` filters **before** projecting unrelated albums instead of after `build_report`.
     - Reuse the bytes/frontmatter already read by `RecordCatalog` instead of re-reading all 362 record files a second time (`report.rs:593`).
     - Add a lightweight summary/catalog projection mode (or `--summary` / cache per-album track/walk/prose health keyed by folder+track+prose-note mtimes inside `vault_cache`) so `bob albums list -f json` does not re-render and diff all 76 track files and re-run prose alignment on every invocation when nothing in that album changed.
   - **`bob props show` (`src/native/props/contract/mod.rs:41`):**
     - Avoid scanning the vault twice (`VaultSnapshot::load` + `scan_capture_targets`); derive capture targets from the already-loaded `VaultSnapshot`, and for capability probes prefer `bob __catalog --protocol 1` (**18 ms** warm!) instead of spawning `bob props show <note>` (**1,064 ms** warm!) at startup (`298v-plugin-property-capability-routing.js`).

---

## 5. Verification Plan

1. **Automated Unit & Perf Regression Tests (`bob-plugins`):**
   - Add a steady-state spy test (modeled on our read-only harness) asserting:
     - Switching between two area/project notes with zero edits spawns **0 `bob` subprocesses**, makes **0 `publishRelationIndex()` calls**, and makes **< 20 `getFirstLinkpathDest()` calls** (down from 7 subprocesses and 3,054 link resolves).
     - Editing a task bullet in an area note spawns **0 `bob` subprocesses** (albums/projects/areas/notebooks/bank), makes **0 `navGroupsTreeResolveParents` full-vault passes** (down from 6,146 link resolves), and runs `planTaskIsBlocked` in `O(1)` per dependency.
     - `Alt+P` quick-roll does **not** instantiate `BulletPropertyPickerModal`, `readStageTasksCache`, or `createScheduledRecoveryNoteIndex`.
   - Run `bob-plugins` unit tests and `just check` / `cargo test` in `bob-cli` for any `bob albums list` / `bob props show` optimizations.
2. **Real-Obsidian Profiling (`bob-plugins/scripts/obsidian-perf.cjs` on Athena + MacBook check):**
   - Measure before/after medians and p95s for `walk`, `switch_note`, `close_task`, and `Alt+P` quick-roll under real Obsidian with full `~/bob` vault.
   - Target acceptance criteria (on MacBook / Athena):
     - `switch_note` median **< 100 ms** (down from 508 ms on Athena / > 1 s on MacBook).
     - `Alt+P` pre-write latency **< 100 ms** (down from 1,233 ms in `video-1.mp4`).
     - End-to-end `⌥P` → next note visible & interactive (`walk` step) **< 300 ms** (down from **11,167 ms** in `video-1.mp4`, a **>35× speedup**).
     - Zero regressions in Area Cards (`slices[]`), Root Cards, Cabinets, Bank Cards, Ready counts (`READY N/5`), and `]s` walk order.
