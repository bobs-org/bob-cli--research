# Speeding Up Bob in Obsidian on the MacBook

*Researcher: cld · 2026-11-30 · Measured live on `mac` (MacBookPro17,1, Apple M1, 8 GB
RAM, macOS 26.5, Obsidian 1.14.4 / Electron 43.7.7, bob 0.6.0) and on apollo against
its synced copy of the same vault.*

## Bottom line

Bob feels slow on the MacBook because three costs stack on top of each other. Each one
has grown in the last two months.

1. **The Mac is out of memory.** It is not out of CPU. At 07:42 it had 187 MB of free
   RAM, 2.4 GB in the compressor and 4.6 GB of its 5.1 GB swap in use. The SSD had
   served about 4.2 TB of reads in under four days of uptime. Obsidian's renderer had a
   1.4–1.8 GB footprint but only 323 MB of it was resident, so the code and data a Bob
   gesture touches often has to be paged back in first. Chrome (~5 GB) and a growing
   Hammerspoon (786 MB) are the other big tenants.
2. **The Bob plugins Obsidian has to run grew about 8× in two months.** The six largest
   plugins went from 2.1 MB of JavaScript on Oct 1 to 16.6 MB on Nov 30; the 13 deployed
   Bob plugins total 17.8 MB. `bob-ledger-tools` alone went from 427 KB to 8.1 MB. That
   code registers 85 CodeMirror ViewPlugins and over 100 keydown listeners. A
   stale copy of the renamed `bob-copy-chips` plugin is still enabled next to its
   replacement.
3. **Every `bob` subprocess re-reads the whole vault, and a save fans out to several of
   them.** Almost every read command opens 5.9–7k of the vault's 7.5k notes, often 2–3
   times, and takes 0.25–0.85 s. One Obsidian save starts `bob gmail list -a` (a
   whole-vault scan) and then redraws every open editor twice. Opening another note
   does the same. Bob Mac Capture, Hammerspoon and the 15-second `vault-sync` agent each
   start their own `bob` processes too.

Starting `bob` itself is cheap (13 ms). The build profile, git and disk space also
turned out not to be problems. The ranked list at the end starts with the free,
minutes-long fixes (free RAM, remove the stale plugin) and ends with structural ones (a
bob parse cache, slimmer plugins).

## How I measured

- **Mac, live, read-only, over SSH, while the user was active:** `vm_stat`, `sysctl
  vm.swapusage`, `top`, `footprint`, plugin manifests and settings, a 90-second poll of
  every `bob` process and its parent, timings of read-only `bob` commands, and git timings
  in `~/bob`.
- **apollo (same vault, 7,576 notes):** `strace -e openat` counts per `bob` command;
  best-of-3/5 wall times; an A/B of the `local-install` binary against the published
  v0.6.0 release binary.
- **Code:** I read `bob-plugins` (with a helper sweeping all fragments for spawn sites,
  event handlers and editor extensions), the Hammerspoon config in `chezmoi`, Bob Mac
  Capture's vault watcher, and bob-cli's vault scanning.
- **Not measured:** I could not attach DevTools to the running Obsidian, so I have no
  JavaScript main-thread profile. The in-renderer claims below are based on reading the
  code; the protocol at the end closes that gap in ten minutes.

## Finding 1 — The MacBook is out of memory

| Metric (07:42, uptime 3 d 23 h) | Value |
|---|---|
| Physical RAM | 8 GB: 7,445 MB used, of which 2,426 MB wired and 2,418 MB compressor; **187 MB unused** |
| Swap | **4,600 / 5,120 MB used** (4,363 MB at 08:07) |
| Swap-ins / swap-outs since boot | 39.1 M / 43.4 M pages (16 KB): ~640 GB swapped in |
| Disk reads since boot | **4,216 GB** (1,366 GB written) |
| Page reactivations / decompressions | 1.04 B / 1.07 B |

The largest consumers (`top` memory column, `footprint` where noted):

| Process | Memory | Notes |
|---|---|---|
| Google Chrome (about 18 processes) | ~5.1 GB | mostly compressed |
| Obsidian renderer | 1,368–1,795 MB footprint | 1,681 → 1,795 MB over 23 minutes of use, then GC to 1,368. About 1.47 GB is one Chromium-tagged region, most likely the V8 JavaScript heap. Resident was only 323 MB at 07:42 |
| Hammerspoon | **786 MB footprint** | 270 MB CoreAnimation + 229 MB IOSurface + 274 MB malloc. That is very large for a menu-bar automator and suggests leaked canvases or layers. Its config runs a ping task every **2 s** and a vault-wide FSEvents watcher |
| WindowServer | 464 MB | |
| kitty | 319 MB | |
| Wispr Flow (3 processes) | ~500 MB | |
| Highlights | 274 MB | |
| Bob Mac Capture | 146–152 MB | |

**Why this hurts Bob specifically.** A gesture like `]s`, Ctrl+Enter or a capture link
runs JavaScript across megabytes of plugin code and large in-memory indexes. With most
of the renderer compressed or swapped, the first touch of those pages costs page-ins
before any Bob logic runs. The vault's own files are evicted too. On the Mac, reading
all 32 MB of markdown took 0.86 s the first time and 0.43 s the second, so each `bob`
process pays SSD reads as well as parsing. On an 8 GB machine, memory pressure inflates
every other number in this report.

## Finding 2 — The Bob plugins Obsidian runs grew 8× in two months

Bundle sizes (`main.js`) at points in `bob-plugins` history:

| Date | ledger-tools | nav-hotkeys | status-cycler | block-id-prompt | chips | command-mode | **Six-plugin total** |
|---|---|---|---|---|---|---|---|
| 2026-08-01 | 64 KB | 507 KB | 235 KB | 104 KB | — | — | **0.9 MB** |
| 2026-10-01 | 427 KB | 1,124 KB | 341 KB | 191 KB | — | — | **2.1 MB** |
| 2026-11-01 | 2,455 KB | 3,275 KB | 728 KB | 596 KB | — | 349 KB | **7.4 MB** |
| 2026-11-15 | 4,535 KB | 3,858 KB | 1,032 KB | 630 KB | — | 350 KB | **10.4 MB** |
| 2026-11-30 | **8,139 KB** | **5,313 KB** | 1,542 KB | 781 KB | 405 KB | 400 KB | **16.6 MB** |

`bob-ledger-tools` got 158 commits in October and 409 in November. On the Mac, the 13
deployed Bob plugins (including the stale `bob-copy-chips`) total **17.8 MB** of JavaScript, plus 4.9 MB of third-party
plugins. `bob-ledger-tools` also ships a 555 KB `styles.css`.

What that code hooks into Obsidian (call-site counts across all plugin `src/`):

- **85 ViewPlugin definitions** and **15 StateFields** across the Bob plugins;
  `bob-ledger-tools` alone makes 46 `registerEditorExtension` calls. Every editor transaction (keystroke, cursor move, scroll,
  effect dispatch) runs each ViewPlugin's `update()`. 28 fragment files react to
  `selectionSet`, and 53 call `doc.toString()` somewhere.
- **32 markdown post-processors and 8 code-block processors** in `bob-ledger-tools`.
  The daily note's `bob-plan` block re-renders 150 ms after every metadata change
  (`290:312-315`).
- **109 `addEventListener("keydown")` sites** and about 52 metadataCache
  `changed`/`resolved` subscriptions in `bob-ledger-tools` alone.
- **51 files call `getMarkdownFiles()` and 56 call `cachedRead()`.** Most of these
  whole-vault JS walks are lazy or run at startup. Exceptions in gesture paths: the
  Ctrl+Shift+M picker walks every note (`640:719-725`), and a cold successor plan
  `cachedRead`s every note (`135:257-290`).
- The `]s` walk reads a memoized freshness queue (`230-plugin-freshness-api.js:350`).
  The memo is keyed on the identity of the Tasks-plugin task array, so the first walk
  or footer read after any edit rebuilds it over all ~6,000 `#task` lines on the main
  thread. This is a likely contributor to gesture latency; the DevTools protocol below
  would confirm or rule it out.

Compiling all the bundles costs about 0.39 s cold (V8 `vm.Script` on apollo's Xeon). That
is a startup cost, not a per-gesture one. Comments are only ~9% of the bytes, so
minifying would not help much.

**Stale duplicate plugin.** `bob-copy-chips` was renamed to `bob-chips` on Nov 20
(`bf13f430`), but `bob-copy-chips` v0.5.0 is still deployed and enabled on the Mac
(`community-plugins.json` lists both). It adds 4 editor extensions, 3 ViewPlugins, 2
post-processors and a duplicate `bob-copy` code-block processor. `bob plugins sync` has
no retirement step for renamed plugins.

## Finding 3 — Each `bob` call re-reads the vault, and each save starts several

### Per-command cost

These are syscall-level counts on apollo, with the cache warm and the same vault. The
heavy commands are CPU-bound and mostly single-threaded (85–112% CPU, 0.4–1.3 s user time
under load):

| Command | `.md` opens | Unique notes | Best wall (apollo) | Wall on the Mac |
|---|---|---|---|---|
| `bob --version` | 0 | 0 | 0.007 s | 0.013 s |
| `bob pomodoro tmux` | 30 | 16 | 0.026 s | 0.047 s |
| `bob capture-pomodoros --tasks` | 752 | 686 | 0.094 s | 0.076 s |
| `bob gmail list -a -f json` | **14,123** | 5,921 | 0.353 s | 0.31–0.83 s |
| `bob stats show -a -f json` | 6,607 | 5,922 | 0.480 s | 0.31–0.43 s |
| `bob periods show <week> -f json` | 6,622 | 5,928 | 0.448 s | 0.256 s |
| `bob projects list -f json` | **11,869** | 5,865 | 0.593 s | 0.283 s |
| `bob albums list -f json` | 6,301 | 5,865 | 0.425 s | 0.259 s |
| `bob capture-targets --format json` | 7,476 | 5,865 | 0.471 s | 0.266 s |
| `bob plan -f json` | **14,921** | 7,059 | 0.751 s | 0.600 s |
| `bob walks --format json` | 7,739 | 7,058 | 0.834 s | 0.455 s |
| `bob ref list -R all -A -f json` | **19,507** | 5,922 | 0.848 s | 0.689 s |

Two consequences follow:

- **There is no persistent index between invocations.** Every call stats, reads and
  parses about 6–7k files (32 MB). On the Mac, a stat-only walk of the same 7,575 notes
  takes **68–99 ms**. So most of each command's cost is re-reading and re-parsing files
  that haven't changed.
- **The same files are read more than once inside one command.** `ref list` opens each
  note about 3.3 times, `gmail list -a` about 2.4 times, and `plan` and `projects list`
  about 2 times. bob-cli already has a single-pass prefix reader (`note_catalog::scan`);
  most commands don't use one shared snapshot.

### What one save starts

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

*Figure 1. One save triggers four independent clients. Arrows mean "triggers";
"resolved" and "changed" are Obsidian metadataCache events. The red nodes are `bob`
processes that each re-read about 6–7k notes. Gated triggers (visible strip, hidden-panel
debounce) fire less often than every save.*

In a 90-second sample at about 08:00 while the user was active, the Mac started **47
`bob` processes**:

- 30 × `bob pomodoro tmux` from tmux, one every ~3 s. They are cheap at 47 ms each.
- 6 × `bob vault-sync -q` from launchd.
- 7 from the Obsidian renderer: `projects`, `notebooks` and `albums list` twice each,
  plus `gmail list -a`.
- 4 from Bob Mac Capture: `walks`, `ref list -R all`, `plan`, `capture-targets`.

During that 90 s sample the Obsidian renderer used 10.8 s of CPU. In a separate 60 s
window it used 12.2 s (about 20% of a core), and `ps` showed it at 98.5% at one
instant. The vault also took 285 commits (all hosts) in the previous 24 hours.

### The one hot path that fires on every save and every note switch

`bob-ledger-tools/src/271e-plugin-mail-link-marks.js:140-175` sets up Gmail
archive-receipt refreshes:

- `metadataCache.on("resolved")` → refresh after 400 ms. The Obsidian API fires
  `resolved` again after every file modification once the vault has loaded. Unlike the
  `changed` handler next to it, this handler has **no relevance filter**.
- `workspace.on("active-leaf-change")` → refresh with **0 ms delay**. Every `]s` landing
  that opens a different note counts.
- The refresh goes through bob-mail's shared API as `api.refresh()`
  (`bob-mail/src/055-plugin-archive-banner.js:146`). Its reason `"api"` counts as
  explicit, so it skips the 60 s freshness gate in `mailArchiveScheduleSnapshotRefresh`
  (`:375-381`).
- Each refresh runs `bob gmail list -a -f json`, a whole-vault scan of 14k opens and
  0.3–0.8 s. When it returns, bob-mail dispatches a refresh effect to every markdown
  editor (`:422-440`). bob-ledger-tools then redraws mail-link marks, block marks and
  no-reply pills in every editor (`271e:546-564`). Both rounds re-run all ViewPlugins.

This arrived with `e102fe2d` ("render Gmail archive receipts") on Nov 13, during the
period the slowdown was noticed. In-flight dedupe and one queued rerun
(`142l-mail-archive-receipts.js:216-240`) cap the rate, but not the per-save cost.

Other Obsidian spawners are better gated:

- The day strip (`stats show`) and period strip (`periods show`) only fetch for visible
  strips that are dirty and at least 30 s old.
- Projects, notebooks and albums `sync` run only when a structural fingerprint changes,
  after a 3 s debounce.
- Mail and gcal syncs happen when today's daily note is created.

Most everyday gestures (`]s`, Ctrl+Enter, Alt+N/F, the status cycler) spawn **no** `bob`
process at all. Their latency is in-renderer JavaScript plus whatever page-ins memory
pressure forces.

## Finding 4 — Third-party indexers duplicate Bob's work

Enabled on the Mac: Dataview, Tasks, Templater, Metadata Menu, Linter, vimrc-support,
Jump to Link, relative line numbers.

- **Metadata Menu (1.0 MB).** No Bob plugin references it. Its settings index every
  file, including inline fields (`frontmatterOnly: false`, no excluded folders; the
  vault has about 18k `[field:: ]` occurrences). Every UI integration is on: links, tab
  header, editor, backlinks, starred, file explorer, search, properties. Auto-calculation
  is on, and its one preset field (`type`) is driven by a vault-wide `dv.pages()` query.
  It is the most likely third-party contributor to editor and explorer latency.
- **Dataview (1.3 MB).** No Bob plugin uses its API. It refreshes every 2.5 s and has
  DataviewJS enabled. Only 19 files contain `dataview`/`dataviewjs`/`tasks` blocks:
  four dashboards (`dash`, `rotten`, `crowded`, `blocked`), a dozen June 2026 daily
  notes, and two ref sources. Metadata Menu requires Dataview, so the two go together.
- **Tasks (1.05 MB).** Keep it. `bob-ledger-tools`, `bob-navigation-hotkeys` and
  `task-status-cycler` read its cache, for example in `planBlockTasks`, the successor
  plan and the freshness memo. It indexes about 6k `#task` lines.
- **Linter.** Lint-on-save only, not on file change, so it is cheap.

## What is *not* the problem (ruled out with measurements)

| Suspect | Evidence | Verdict |
|---|---|---|
| Process spawn overhead | `bob --version` takes 12–15 ms on the Mac | Not significant. This matches `decisions:mac-capture-is-a-thin-client`, which measured spawns at about 5 ms |
| `local-install` profile (release plus incremental, 256 codegen units) | A/B on apollo: local-install vs published release, best of 5, 7 commands. Differences ≤ 0.08 s, within noise | No measurable gain from switching |
| Git or vault-sync speed | `git status` 58–106 ms; last sync 826 ms; runs every 15 s | Small background cost, not a latency source. The pack is fragmented (29 packs, 5.7k loose objects), so housekeeping is a minor win |
| Plugin parse time | All bundles compile in about 0.39 s cold | Startup only |
| Disk space | 76 GB free on the system volume | Fine |
| `bob pomodoro tmux` cadence | 30 runs per 90 s × 47 ms | About 1.6% of one core. Leave it |

## Measure before the bigger changes (≈10 minutes)

1. In Obsidian press ⌥⌘I, open **Performance**, and record. Press `]s` three times,
   Ctrl+Enter once, then type a sentence in the daily note. Stop recording. In
   **Bottom-Up**, group by URL and read the self time for `plugin:bob-ledger-tools`,
   `plugin:bob-navigation-hotkeys`, `plugin:metadata-menu` and `plugin:dataview`, plus
   any Long Tasks over 50 ms.
2. Disable Metadata Menu (and the stale `bob-copy-chips`) and repeat step 1.
3. Watch Activity Monitor's Memory Pressure graph before and after freeing memory
   (optimization 1). Yellow or red while using Bob means item 1 alone will be felt.

## Ranked optimizations to consider

Ranked by expected felt improvement per unit of effort, with confidence noted.

1. **Free memory today: no code, minutes, high confidence.**
   - Restart Hammerspoon (786 MB and growing). Then look for the leak: its footprint is
     dominated by CoreAnimation and IOSurface, which points at canvases (ping window,
     keycast, recorder overlays) that are created but never deleted. Also slow the 2 s
     ping task to 10 s or more.
   - Trim Chrome (~5 GB), or move heavy tabs to another machine.
   - Restart Obsidian once a day until its heap is smaller.
   - On an 8 GB M1 with 4.4–4.6 GB of swap in use, this is the cheapest way to speed up
     every Bob gesture at once.
2. **Remove the stale `bob-copy-chips` plugin: minutes, high confidence.**
   - Disable it in Community plugins and delete `~/bob/.obsidian/plugins/bob-copy-chips`.
     It duplicates `bob-chips` hooks on every editor transaction.
   - Follow-up: teach `bob plugins sync` to retire plugins renamed or removed from
     `bob-plugins`, so this can't silently happen again.
3. **Gate the Gmail archive-receipt refresh: small code change, high confidence.**
   - In `bob-ledger-tools` 271e: drop the unfiltered `resolved` subscription, or apply
     the same `mailArchiveReceiptRelevantFile` filter the `changed` handler uses.
   - Make `active-leaf-change` honour a TTL instead of the explicit 0 ms path, and stop
     calling `api.refresh()` with a gate-bypassing reason.
   - Collapse the two editor redraw rounds into one, and skip the redraw when no visible
     editor shows a mail mark.
   - This removes a whole-vault `bob gmail list -a` (0.3–0.8 s on the Mac) and two
     all-editor redraws from every save and every `]s` landing on a new note. No
     decision record governs this cadence.
4. **Turn off Metadata Menu, then decide on Dataview: minutes, medium confidence.**
   - No Bob plugin uses either. Disabling Metadata Menu removes a whole-vault
     inline-field index and its explorer, link and tab decorations.
   - Dataview then serves only four dashboards and some June daily notes. Either keep it
     for those, or move them to `bob-plan` / `bob query` blocks and disable it.
   - Confirm with the DevTools protocol above. Keep Tasks; Bob depends on it.
5. **Give bob-cli a persistent, content-keyed vault parse cache: large, high confidence
   in the mechanism.**
   - Build one shared snapshot layer: per-note parsed facts keyed by (path, mtime, size,
     inode), stored outside the synced tree (for example `$XDG_CACHE_HOME/bob/`).
     Commands stat the vault (68–99 ms on the Mac) and re-parse only changed notes,
     instead of reading 32 MB and parsing 6–7k notes per call.
   - At the same time, remove the repeated reads inside one command: `ref list` 3.3×,
     `gmail list -a` 2.4×, `plan` and `projects list` 2×.
   - Expected effect: whole-vault commands drop from 0.25–0.85 s to roughly 0.1–0.2 s.
     This is an estimate from the stat-walk floor, not a measurement. It helps every
     caller at once: Obsidian, Mac Capture, Hammerspoon, tmux and vault-sync's checks.
   - It keeps the subprocess model of `decisions:mac-capture-is-a-thin-client`; only a
     daemon would reopen that decision, and only its transport. It must stay exact so
     `decisions:today-is-read-from-the-ledger` read-time semantics hold; a stale cache
     entry is a correctness bug.
   - It ships through the daily train (`decisions:bob-cli-releases-ride-a-daily-train`),
     though the Mac installs from a checkout with `just install` anyway.
6. **Put the Bob plugins on a performance budget: large, medium confidence until
   profiled.**
   - Make the freshness memo incremental, so it re-evaluates only changed files' tasks
     instead of the whole task set after every Tasks-cache change.
   - Audit the 85 ViewPlugins: rebuild only on `docChanged`/`viewportChanged` for the
     visible range, and avoid `doc.toString()` per update.
   - Lazy-load rarely used surfaces (bank, albums, records, highlights, schema cards)
     instead of registering them at load.
   - Add CI guardrails to `bob-plugins`: a bundle-size ceiling per plugin and a
     transaction-cost test (for example ms per synthetic keystroke over a large note).
   - Without a budget, the 8× growth in two months will keep eroding whatever the other
     items win back.
7. **Back off the background pollers: small effort, low-to-medium impact.**
   - `com.bbugyi.bob-vault-sync` `StartInterval` 15 s → 30–60 s, or make it idle-aware.
     The vault took 285 commits across hosts in the last 24 h.
   - Bob Mac Capture's hidden-panel `walks` debounce 10 s → 60 s. That number is fixed
     by `decisions:idle-capture-mirrors-walk-attention` (and the agenda lane by
     `decisions:idle-capture-shows-ledger-agenda`), so changing it needs a new decision
     record.
   - The Hammerspoon ping cadence (see item 1).
8. **Vault git housekeeping: minutes, small impact.**
   - Run `git maintenance start` (or a one-off `git repack -ad` / `git gc`) in `~/bob`
     to merge 29 packs and 5.7k loose objects.
   - Consider `core.untrackedCache=true` and `feature.manyFiles=true`. This shaves
     vault-sync's 15-second runs but won't change gesture latency.
9. **Longer term: hardware headroom.** The workload has grown to a 1.4–1.8 GB Obsidian
   renderer, four independent `bob` clients and a 32 MB / 7.5k-note vault. 8 GB is the
   binding constraint, and a 16 GB+ Mac would remove the swap problem rather than
   manage it. Items 1–6 should come first because they are free or reusable.

**Not recommended:**

- Switching the bob install profile (the A/B showed no gain).
- Minifying plugin bundles (comments are 9%; parsing is a one-time ~0.4 s).
- Removing the Tasks plugin (Bob depends on it).
- A resident bob daemon before trying the on-disk cache. A daemon adds lifecycle and
  memory cost on the constrained Mac, and the cache gets most of the benefit without
  reopening any decision.

## Sources

- Live measurements on `mac` and apollo, 2026-11-30 07:42–08:10 EST. Commands are
  described in "How I measured".
- `bob-plugins` @ origin/master:
  - `plugins/bob-ledger-tools/src/236-plugin-stats-data.js:473` (`bobSpawnJson`)
  - `271e-plugin-mail-link-marks.js:140-260,546-564`
  - `142l-mail-archive-receipts.js:8,216-240`
  - `230-plugin-freshness-api.js:350-395`
  - `bob-mail/src/055-plugin-archive-banner.js:135-160,339-440`
  - `task-status-cycler/src/120-plugin-dependency-ids.js`
  - commits `e102fe2d` and `bf13f430`
- `bob-mac-capture`: `Sources/BobMacCapture/VaultTargetWatcher.swift`,
  `AppDelegate.swift:1269-1300`, `CaptureAgendaStore.swift:165`,
  `WalkAttentionStore.swift:113`.
- `chezmoi`: `home/dot_hammerspoon/init.lua:79-82,700-975`, `ping_window.lua:10-28`.
- bob-cli: `Cargo.toml` (`profile.local-install`), `justfile` `install` recipe,
  `src/native/note_catalog/mod.rs:171`, `src/native/vault_rewrite/mod.rs:45,215`.
- Decisions consulted: `decisions:mac-capture-is-a-thin-client`,
  `decisions:idle-capture-shows-ledger-agenda`,
  `decisions:idle-capture-mirrors-walk-attention`,
  `decisions:today-is-read-from-the-ledger`,
  `decisions:bob-cli-releases-ride-a-daily-train`.
- External:
  - [Obsidian API — MetadataCache](https://docs.obsidian.md/Reference/TypeScript+API/MetadataCache)
    (`resolved` fires after each modification once the vault has loaded)
  - [MetadataCache timing notes](https://saberzero1.github.io/obsidian-extended-metadatacache/obsidian-quirks/metadatacache-timing)
  - [Cargo profiles](https://doc.rust-lang.org/cargo/reference/profiles.html) (256
    codegen units when incremental)
  - [Rust perf book — build configuration](https://nnethercote.github.io/perf-book/build-configuration.html)
  - [Obsidian forum: renderer stall from `getAllPropertyInfos()` in large vaults](https://forum.obsidian.md/t/performance-280-ms-renderer-stall-every-2-seconds-in-large-vault-caused-by-getallpropertyinfos/117693)
