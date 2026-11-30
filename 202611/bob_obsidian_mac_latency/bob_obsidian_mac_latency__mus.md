# Slow Bob operations in Obsidian on MacBook — research (`__mus`)

Question: Bob operations in Obsidian have been particularly slow on the MacBook.
Goal: explain where the time goes and rank optimizations worth trying.

Method: independent research on `apollo` (Linux, 16 CPUs, 31 GiB) against the
live `~/bob` vault plus `bob-cli`, `bob-plugins`, `bob-mac-capture`, and `chezmoi`
checkouts. No peer swarm report was opened or read. All vault numbers below were
measured on apollo on 2026-11-30; the MacBook vault is the same logical vault
synced through `bob vault-sync`, so scale conclusions transfer even though
absolute seconds will be worse on a thermally-limited laptop with fewer perf
cores, APFS, and macOS-only file coordination. `bob` measured here is `bob 0.6.0`.

## 1. Vault scale: the denominator for every slowdown

Measured on apollo (`~/bob`):

- `*.md`: 7,575 files (`find ~/bob -name "*.md" | wc -l`; broader `find` gives
  7,575 vs 6,916 at depth 4 — same order).
- All files: 13,793 (`find ~/bob -type f | wc -l`).
- Vault size: 4.7 GiB (`du -sh ~/bob`).
- `.git`: 2.3 GiB (`du -sh ~/bob/.git`); `git count-objects -v` reports
  `in-pack: 102322`, `packs: 31`, `size-pack: 2281282`, plus 7 `garbage`
  `tmp_obj_*` entries under `.git/objects` — sign of interrupted GC / failed
  git ops worth cleaning.
- Tracked files: 10,119 (`git -C ~/bob ls-files -s | wc -l`).
- `.obsidian`: 23 MiB; `.bob`: 24 MiB.

Breakdown that matters for Obsidian (all measured):

- `_generated/queries`: 1,131 `*.md` files, **tracked in git**
  (`git -C ~/bob ls-files | grep -c "^_generated"` = 1131, e.g.
  `_generated/queries/Index.md`,
  `_generated/queries/query/links/inbox_links.md` at 149,796 bytes / 3,100 lines).
  `git check-ignore` on that path exits 1 — it is **not** ignored. Every
  regeneration is therefore git churn + Obsidian reindex + sync churn.
- `lib/`: 1,022 tracked files (`git ls-files | grep -c "^lib/"`), 839 MiB on disk
  (`du -sh ~/bob/lib`). PDFs + MP3s, e.g. `lib/blogs/*.pdf`, `lib/blogs/*.mp3`.
  Git must hash them; Obsidian + Spotlight must index/watch them.
- `done/`: small file count but huge lines. `wc -l ~/bob/done/*.md`:
  `bob_done.md` 2,560 lines / 238,206 bytes, `sase_done.md` 2,020 lines /
  198,240 bytes, `gtd_daily_done.md` 1,363 lines / 253,549 bytes. History that
  every task indexer still scans.
- Monster notes: `mail/2025/250625_external_missed_appointment.md` 738,296 bytes /
  49,464 lines; `_generated/queries/zoq/all_read.md` 455,986 bytes;
  `_meta/migration/reports/conversion_summary.md` 203,302 bytes;
  `mail/2026/261030_product_engineer.md` 150,219 bytes;
  `_generated/queries/zoq/todos.md` 78,599 bytes.
- Extensions: 1,484 PDFs, 639 JSON, 261 PNG, 29 MP3, 26 MP4, 22 `*.zot`
  (`find ~/bob -type f | sed ... | sort | uniq -c`). This is a media-heavy vault,
  not a text-only vault.
- Obsidian Bases: 12 `*.base` files at vault root (`eat.base`, `mail.base`,
  `movies.base`, `notebooks.base`, `podcasts.base`, `projects.base`,
  `prose.base`, `refs.base`, plus `sase_blog_zettel.base`, `subscriptions.base`,
  `tv.base`, `Untitled.base`).

Takeaway: any design that scans "every markdown file" or "every task" pays for
~7.5k notes plus multi-hundred-KB monsters on **every** invocation. That is the
baseline the MacBook feels most.

## 2. `bob` CLI cost model: ~1 s per full-vault scan on a fast server

Timed on apollo (warm):

- `bob walks` → ~1.08 s wall (`user ~0.96 s, sys ~0.11 s`).
- `bob plan` → ~1.10 s wall.
- `bob plan --format json`, `bob ready`, `bob stats --help` similar order
  (~0.7–1.0 s for the scanning ones; `--help` alone ~8 ms).
- `echo "test task" | bob capture-parse` → ~0.1 s (cheap: no vault scan).
- `git -C ~/bob status --porcelain` → ~30 ms on apollo (clean tree, warm cache).
  Expect much worse on the MacBook with a cold dcache, Spotlight contention,
  and a 2.3 GiB `.git`.

Why each op costs a scan:

- `src/native.rs:12` defines `is_always_excluded_note_directory_name` and
  `ALWAYS_EXCLUDED_NOTE_DIRECTORY_NAMES = [".bob", ".git", ".obsidian",
  "_conflicts", "_generated", "_templates"]`. Bob's own walkers skip those —
  good — but **Obsidian indexers do not share that list** (see §4).
- Vault-wide `read_dir` recursion appears in dozens of modules:
  `src/native/log_history/scan.rs:52`, `src/native/notebooks/snapshot.rs:297`,
  `src/native/meetings/model.rs:119,364`, `src/native/stats/index.rs:154,334,1038`,
  `src/native/prose/vault.rs:214`, `src/native/projects/scan.rs:70`,
  `src/native/gmail/*`, `src/native/ref_library/*`, `src/native/capture_links.rs:1106`,
  and many more. `src/native/note_tasks.rs` (914 lines),
  `src/native/note_catalog/mod.rs` (1,878 lines), `src/native/vault_links.rs`
  (518 lines) are the hot paths for plan/walks/freshness/ready.
- `src/native/worker_threads.rs` sizes every pool from
  `thread::available_parallelism()` capped by `BOB_MAX_THREADS`. Apollo has 16;
  a MacBook has fewer perf cores and efficiency-core asymmetry plus thermal
  throttling, so the same parallel scan is slower and more variable. The env
  knob `BOB_MAX_THREADS` exists but is unset by default.
- Each `bob` process start pays Linux `exec` on apollo vs macOS libSystem +
  Foundation init + notarization/Gatekeeper path checks on the Mac. One second
  per op is fine for one CLI call; it stops being fine when Obsidian, Mac
  Capture, LaunchAgent, and tick each spawn `bob` in a tight loop (see §5).

Implication: Bob-in-Obsidian slowness is rarely one slow `bob`. It is N × ~1 s
scans overlapping Obsidian's own N × full-vault indexers plus git churn.

## 3. Obsidian plugin load: megabytes of JS + hundreds of post-processors

`~/bob/.obsidian/community-plugins.json` enables 21 community plugins. By
installed size (`du -sh ~/bob/.obsidian/plugins/*`):

- `bob-ledger-tools` 8.5 MiB (`main.js` 8,335,527 bytes), `manifest.json`
  `id: bob-ledger-tools, version 1.181.1, isDesktopOnly false`.
- `bob-navigation-hotkeys` 5.4 MiB.
- `task-status-cycler` 1.6 MiB, `dataview` 1.3 MiB,
  `obsidian-tasks-plugin` 1.1 MiB, `metadata-menu` 1.1 MiB,
  `obsidian-linter` ~1 MiB, `block-id-prompt` 832 KiB, plus
  `templater-obsidian`, `bob-chips` (460 KiB), `bob-command-mode` (440 KiB),
  `bob-emoji`, `bob-copy-chips`, `bob-mail`, `bob-articles`, vim helpers,
  `mrj-jump-to-link`, `obsidian-relative-line-numbers`.

Consequences on a MacBook (single-threaded Electron renderer):

- ~14 MiB of just the two big Bob plugins must parse/compile on startup and on
  every reload, before any vault work. That is an order of magnitude above a
  typical community plugin and is felt as slow launch + slow first-open.
- `registerMarkdownPostProcessor` / `registerMarkdownCodeBlockProcessor`
  count across `bob-plugins/plugins`: **192** matches. Many belong to
  `bob-ledger-tools/src` (e.g. `142g-block-marks-reading.js:28`,
  `291-plugin-gcal-events.js:455`, `264-plugin-task-reqs.js:23`,
  `264-plugin-task-tag-marks.js:65`, `275-plugin-today-marks.js:117`,
  `280-plugin-dependency-render.js:746`, `240c-plugin-property-card-host.js:565`,
  plus day-strip/period-strip fences `239-plugin-day-strip-registry.js:89`,
  `239-plugin-period-strip-fence.js:162`). Every opened note runs this gauntlet
  in reading view; opening a monster note (738 KB mail, 150 KB inbox_links)
  multiplies DOM work.
- Vault API fan-out: **622** matches for
  `vault.read|vault.create|vault.modify|vault.getMarkdownFiles|vault.getAllMarkdown`
  across the plugin sources, plus pervasive
  `vault.getAbstractFileByPath`, `metadataCache.getFileCache/getCache`,
  `vault.getMarkdownFiles().map(...)`, e.g.
  `bob-ledger-tools/src/330-note-ready-model.js:11`,
  `279-plugin-pomodoro-themes.js:308` (`vault.getMarkdownFiles()` +
  per-path `metadataCache.getCache(path).frontmatter`),
  `271g-plugin-keep-moving-marks.js:420` (same full-list pattern),
  `294-keep-inbox-indicator.js:697` (`vault.read`), `040-editor-and-daily.js:171+`.
  Several paths enumerate **all** markdown files and then hit the metadata cache
  per file — O(N) per refresh, on the UI thread unless carefully deferred.
- Event subscriptions are broad: `vault.on("rename"/"delete")`,
  `metadataCache.on("changed"/"resolved")`, `workspace.on("layout-change")`,
  `workspace.onLayoutReady`, plus `obsidian-tasks-plugin:cache-update`
  listeners (e.g. `294-keep-inbox-indicator.js:264`,
  `271g-plugin-keep-moving-marks.js:61+`). Each vault write (including
  `_generated` churn and vault-sync pulls) can cascade into multiple refresh
  lanes.
- `bob-command-mode/src/060-runner.js:267 spawnRun` is an explicit detached
  file-backed run engine that `childProcess().spawn(resolution.path, spawnArgs)`
  (`060-runner.js:321`) for `bob` and friends, with read/write lanes
  (`238/246`). `bob-chips/src/050-live-preview.js`, `bob-command-mode` live
  widgets, and `bob-ledger-tools` fetch mixins (e.g.
  `279-plugin-pomodoro-themes.js:155` "a miss spawns bob", at-most-one-in-flight
  with shared callers; `236-plugin-stats-cache.js` FIFO + stale-while-revalidate)
  show the intended throttle, but concurrent lanes (chips + command-mode +
  ledger-tools + Mac Capture walks lane) still overlap full scans.

## 4. Indexer fan-out: four engines indexing what Bob skips

Bob skips `_generated` (see `src/native.rs`). Obsidian indexers mostly do not:

- **Dataview 0.5.68** (`~/bob/.obsidian/plugins/dataview/data.json`):
  `refreshEnabled true`, `refreshInterval 2500`, `enableDataviewJs true`,
  `excludedFolders ["_conflicts"]` only. 53 vault notes contain
  `dataview|TABLE|LIST WHERE`. Every 2.5 s refresh re-evaluates against a vault
  where `done/` monsters, `_generated` (1,131 files), `_meta/migration`, and
  49k-line mail notes are all visible. `prettyRenderInlineFields*` are on.
- **Tasks 8.6.0** (`obsidian-tasks-plugin/data.json`): `globalFilter "#task"`,
  `globalQuery "path does not include _conflicts"` — again only `_conflicts`
  excluded. `autoSuggestInEditor true`, `autoSuggestMaxItems 20`,
  `setCreatedDate/setDoneDate/setCancelledDate true`. Tasks must parse every
  `#task` line in `done/*_done.md`, every `_generated` task-like line, and the
  49k-line mail note on each index pass and on suggest. `recordTimings false`,
  so there is no built-in timing to prove it without enabling debug.
- **Metadata Menu** (`metadata-menu/data.json`): `fileIndexingExcludedFolders []`,
  `fileIndexingExcludedExtensions [".excalidraw.md"]` only,
  `isAutoCalculationEnabled true`, `showIndexingStatusInStatusBar true`.
  Frontmatter indexing covers the whole vault including `_generated`,
  `_meta`, `done/`.
- **Templater** (`templater-obsidian/data.json`): `templates_folder "_templates"`,
  `folder_templates [{"folder": "/", "template": "_templates/new_note.md"}]`,
  `trigger_on_file_creation_mode "folder"`, `syntax_highlighting true`,
  `intellisense_render "1"`. Every new note (including generated/query notes if
  created via Obsidian APIs) triggers template evaluation.
- **Core plugins** (`core-plugins.json`): `graph true`, `backlink true`,
  `outgoing-link true`, `tag-pane true`, `properties true`, `page-preview true`,
  `file-recovery true`, `bases true`, plus `editor-status`, `bookmarks`,
  `word-count`, `workspaces`. Graph + Backlinks + Bases + File Recovery on a
  7.5k-note, 4.7 GiB vault is a known laptop killer. 12 `*.base` files mean 12
  live queries over the same corpus. File Recovery snapshots add write IO that
  in turn wakes watchers.

Net: one user keystroke can wake Dataview (2.5 s loop), Tasks reindex,
Metadata Menu recalc, Bases refresh, Graph/Backlinks update, 192 Bob
post-processors on the visible note, plus any `vault.on` refresh lanes — all
while `bob` child scans compete for the same cores and disk.

## 5. Background loops that overlap on the MacBook

- **Vault sync every 15 s.** `chezmoi/.../Library/LaunchAgents/com.bbugyi.bob-vault-sync.plist`:
  `ProgramArguments [/bin/sh, -c, exec ~/.cargo/bin/bob vault-sync -q]`,
  `WorkingDirectory /Users/bbugyi/bob`, `StartInterval 15`, `RunAtLoad true`.
  `docs/vault-git-sync.md:339-355` confirms: LaunchAgent runs `bob vault-sync -q`
  every 15 s and at load; Bob Mac Capture also runs `bob vault-sync -q` on Refs
  open (throttled to one pull per 5 s) and before ⌘R. Each run does Git
  fetch/commit/push/pull bookkeeping on a 2.3 GiB repo with 31 packs. On apollo
  the quiet run took 531 ms (`bob vault-sync status --json: duration_ms 531`);
  on a laptop with cold cache + Spotlight + APFS it will be longer and far more
  frequent than the vault content warrants.
- **`bob tick` cadence.** `docs/tick.md` + `~/.config/bob/config.yml:tick`:
  `snooze 5m`, `gcal 1h`, `gmail 1h`, `gkeep manual`, `refs/projects/tasks/tidy
  15m`. `bob tick` runs due steps in fixed order without holding the shared
  vault lock across steps (`docs/tick.md`), so steps overlap with the 15 s
  sync and with Obsidian writes. `tidy` calls `bob task tidy -a --settle 10m`;
  `refs` scans when `lib/`/`xlib/` changed or every 6 h. On a laptop this is a
  steady background load even when Bryan is just reading.
- **Mac Capture walks lane.** `Sources/BobMacCapture/WalkAttentionStore.swift:30`
  keeps an in-memory date-guarded `bob walks` snapshot on its own lane, never
  sharing/delaying the agenda request; `Sources/BobMacCapture/VaultTargetWatcher.swift:35+`
  uses `FSEventStreamCreate` with `FileEvents|NoDefer|UseCFTypes` — no deferral,
  so every `_generated` write, sync pull, and File Recovery snapshot wakes the
  client. Decision `review-attention-follows-the-walk` and
  `w-count-reads-lane-excess` mean the `s`/`w` marks re-derive from `bob walks`
  output; cheap per call, but another periodic `bob` spawn overlapping the rest.
- **Dataview 2.5 s + Tasks autosuggest + File Recovery** create a tight inner
  loop even with no `bob` running: type → File Recovery snapshot → FSEvents →
  Dataview/Tasks/Metadata/Bases reindex → more IO → slower typing.

## 6. macOS-only taxes apollo never pays

- `src/native/file_coordination.rs: IS_COORDINATED = cfg!(target_os = "macos")`.
  `coordinate_merging_write` runs every coordinated `bob` write through a
  `.forMerging` Foundation coordination (`macos::coordinate`). Apollo
  short-circuits to a direct call. On the MacBook every `bob` write pays
  presenter save/reload negotiation, and "hold when uncertain or while you
  read" can stall a write behind an open note/PDF.
- `config.yml:highlights.coordinate_pdf_writes true` + `docs/highlights-ref-sync.md`:
  Highlights PDFs use bounded `.forMerging` coordination around the whole
  per-PDF write. Reading a reference PDF in Highlights while `bob ref sync`
  runs serializes on that coordination.
- `bob ref create --listen` / `clip --listen` shell `sase listen render`
  (`config.yml:highlights.listen_command`); `bob gkeep` spawns
  `uv run --script` (`docs/gkeep.md:63`); `bob command-mode` spawns arbitrary
  `bob` verbs. Spawn latency on macOS (libSystem, Security, Python shim) is
  higher than on Linux, and failures surface as `hook_failed/spawn_failed`
  retries.
- APFS + Spotlight + (possible) iCloud: a 13k-file vault with 1,484 PDFs is
  indexed by Spotlight unless `~/bob/.git`, `lib/`, `xlib/`, and PDF-heavy dirs
  are excluded in System Settings. If `~/bob` sits under iCloud Drive on the Mac
  (check before assuming), Bird/nsync contention compounds FSEvents storms.
  Time Machine backing up `~/bob/.git` (2.3 GiB, 31 packs) during work adds IO
  spikes. These are host settings, not repo bugs, but they dominate laptop feel.

## 7. What is *not* the problem (to save the lead time)

- `bob vault-sync status --json` is healthy (`last_success` == `last_attempt`,
  `duration_ms 531`, no conflicts/clobbers/task losses on apollo now).
- `_conflicts/` exclusion is already wired in all three places that matter:
  Bob (`src/native.rs`), Tasks (`globalQuery`), Dataview (`excludedFolders`).
- Core Sync is off (`core-plugins.json: "sync": false`) per the retired-Sync
  decision; git sync is the only engine — do not re-enable Obsidian Sync.
- `capture-parse` itself is ~0.1 s; capture grammar is not the bottleneck.
  Suspect the preview/spawn/indexer fan-out around capture, not the parser.

## 8. Ranked optimizations (highest leverage first)

Rank by (expected MacBook UI relief) ÷ (risk × effort). Earlier = do first.

### 1. Exclude archival/generated/monster paths from every Obsidian indexer
**Why first:** one setting change cuts work for four engines at once, no code,
reversible in seconds. Bob already excludes `_generated`; Obsidian does not.
- Dataview `excludedFolders`: add `done`, `_generated`, `_meta`,
  `_conflicts` (keep), plus `lib`/`xlib` if present on the Mac and `mail`
  monsters if Bryan can live without querying them (measure first).
- Tasks `globalQuery`: extend `path does not include _conflicts` with
  `path does not include done/`, `path does not include _generated/`,
  and ideally `path does not include mail/2025/250625_external_missed_appointment.md`.
  Keep `#task` globalFilter.
- Metadata Menu `fileIndexingExcludedFolders`: mirror the same list (currently
  `[]`).
- Obsidian Settings → Files & Links → Excluded files: add
  `_generated/`, `done/`, `_meta/migration/`, and the two 700 KB/150 KB monsters
  if search can live without them; this also quiets Graph/Backlinks/Bases.
- Verify: `recordTimings true` in Tasks debug settings for one session, or
  simply time note-open + typing latency before/after with the same note open.
  Expected: largest single drop in typing/open latency.

### 2. Split or quarantine the three monster notes
**Why second:** a single 49k-line file defeats every line-oriented indexer.
- `mail/2025/250625_external_missed_appointment.md` (738 KB / 49k lines),
  `_generated/queries/query/links/inbox_links.md` (150 KB / 3.1k lines),
  `_generated/queries/zoq/all_read.md` (456 KB).
- Options in order: (a) exclude just these paths from Tasks/Dataview/Bases
  (see #1) and confirm; (b) split the mail note by thread/day and leave the
  original as an attachment-style archive outside the indexed tree; (c) cap
  `_generated` link dumps (top-N + "see query" pointer) instead of full dumps.
- Do not hand-edit history without a vault-sync; prefer `bob`-owned moves so
  block IDs and LINKS stay intact.

### 3. Stop tracking `_generated` in git (or stop generating it into the vault)
**Why third:** 1,131 tracked generated files turn every query refresh into git
IO + sync IO + FSEvents IO. `git log -- _generated` shows bulk commits touching
hundreds of files. Candidates: gitignore `_generated/` and generate on demand;
or keep the source query + cache outside the vault (`.bob/` is already excluded
from notes but synced as journals — follow that pattern); or reduce to one
`Index.md` pointer per family. Needs a decision record (`decisions:*`) because
it changes the release/sync contract — propose via `/sase_plan` + roster read
before changing. Payoff: quieter 15 s syncs, smaller `.git`, fewer FSEvents
storms.

### 4. Make the 15-second sync and `tick` cheaper on the laptop
- Confirm the Mac still needs `StartInterval 15`. If Bryan mostly works on one
  host at a time, 60–120 s plus on-open pull (Mac Capture already pulls on Refs
  open/⌘R) feels identical and halves git pressure. Change is one plist integer
  + `launchctl bootout/bootstrap` — host setting, not repo code.
- `git gc --auto` / one manual `git gc --prune=now` + `git repack -ad` on the
  Mac to clear the 7 `tmp_obj_*` garbage files and 31 packs; then add a Spotlight
  exclusion for `~/bob/.git` and pause Time Machine on `~/bob/.git` during work
  hours. Measure `time git status` and `bob vault-sync` before/after.
- Stagger `tick` steps on the Mac (`snooze 5m` is fine; push
  `refs/projects/tasks/tidy` from 15 m to 30–60 m during diagnosis) and avoid
  running `tick -a` while typing in Obsidian. Config lives in
  `~/.config/bob/config.yml:tick.steps`.

### 5. Cut Obsidian startup + per-note render cost
- Startup: 8.5 MiB + 5.4 MiB (`bob-ledger-tools`, `bob-navigation-hotkeys`)
  dominate. Short term: disable on the Mac any of the 21 plugins not needed for
  daily review (measure with the existing
  `scripts/cpu-work-perf-support.cjs` / `ledger-tools-harness.cjs` harnesses in
  `bob-plugins/scripts`). Candidates to trial-disabled one at a time:
  `obsidian-linter` (writes on save → reindex), `metadata-menu` autosuggest,
  `templater` folder-template on `/`, `mrj-jump-to-link` if unused.
- Render: 192 post-processor registrations is the count to drive down. Ask
  owners to (a) merge per-note passes into one DOM walk, (b) skip
  `done/`/`_generated`/monster paths early (mirror `is_always_excluded_*`),
  (c) gate reading-view decorations behind `metadataCache.getFileCache`
  null-checks already present in `330-note-ready-model.js` but not everywhere.
- `bob-ledger-tools` stats/themes fetchers already do stale-while-revalidate +
  single-flight (`236-plugin-stats-cache.js`, `279-plugin-pomodoro-themes.js`).
  Keep that pattern; extend it to any lane that still spawns `bob` per
  keystroke (chips live preview, command-mode sequence runner).

### 6. Debounce the spawn fan-out (walks lane + Refs + chips)
- Mac Capture `WalkAttentionStore` + `VaultTargetWatcher(NoDefer)` + Refs
  5 s throttle + 15 s LaunchAgent can all fire `bob` within the same second
  after a pull. Add a small settle delay (e.g. coalesce FSEvents for 2–5 s
  before re-running `bob walks`/`vault-sync -q`) and serialize `tick` vs sync
  vs Refs refresh behind the existing vault/scan locks instead of overlapping
  them. `BOB_MAX_THREADS` can cap scan parallelism on the laptop if `bob`
  competes with Electron (try `BOB_MAX_THREADS=4` for a session and compare),
  but do not ship a global cap without measuring — apollo wants 16.
- Long term (code): incremental `note_catalog` cache with mtime invalidation
  instead of a full 7.5k-file scan per `walks`/`plan`/`ready`. That is the only
  fix that lowers the ~1 s floor itself; everything above lowers how often the
  floor is paid and how much competes with it.

### 7. Turn down heavy core plugins on the MacBook
Trial, in order, with typing latency as the metric: `graph false` (or keep
closed — Graph still indexes when open in a tab), `backlink false` while
diagnosing, `page-preview` hover off, `file-recovery` longer interval or off
during work blocks, `bases` — close unused `.base` tabs (12 live queries is a
lot) before disabling the plugin. Keep `file-explorer/search/switcher` on.
Each is a Settings toggle; record which ones actually move the needle so the
lead can make them per-host defaults.

### 8. macOS filesystem hygiene (10-minute checks)
- Spotlight: System Settings → Spotlight → Privacy → add `~/bob/.git`,
  `~/bob/lib`, `~/bob/xlib`, `~/bob/.obsidian`. Verify with `mdutil -s ~/bob`.
- Confirm `~/bob` is **not** under iCloud Drive / Desktop & Documents sync.
- Keep reference PDFs closed in Highlights during `bob ref sync` (the
  `.forMerging` coordination in `file_coordination.rs` serializes them), and
  prefer the bundled `.bob` ref-source store over duplicating PDFs into indexed
  notes.
- Native ARM `bob` on the Mac (no Rosetta), and launch Obsidian with only the
  work vault open (close help/test vaults; each adds watchers).

## 9. Suggested verification order on the MacBook (30 minutes)

1. Baseline: quit Obsidian, `time bob walks`, `time bob plan`,
   `time git -C ~/bob status`, note 3 typing-latency samples in today's note.
2. Apply #1 (excludes) → restart Obsidian → same 3 samples. Expect the biggest
   typing/open win.
3. Apply #7 (core toggles) → same samples. Expect second-biggest win.
4. `BOB_MAX_THREADS=4` for one Obsidian-from-terminal session → same samples.
   Keep only if it helps.
5. Reschedule sync to 60 s for one work block → note fan noise / Activity
   Monitor Electron + `bob` CPU. Revert if collaboration lag appears.
6. Only then consider #3 (untrack `_generated`) via a plan citing
   `decisions:bob-cli-releases-ride-a-daily-train` and the sync contract —
   it is the highest-payoff structural fix but needs an accepted decision, not
   a hot setting.

## 10. Open questions for the lead synthesizer

- Is `_generated/` consumed by Dataview/Tasks queries users actually open, or
  can it leave git and/or the vault? The answer decides #3.
- What is the MacBook model / RAM / free SSD / Rosetta status, and is
  `~/bob` under iCloud? That determines how much of §6 applies.
- Which of the 21 plugins can be Mac-disabled by default? Needs Bryan's
  workflow call (especially `obsidian-linter`, `metadata-menu`, `templater`).
- Should `BOB_MAX_THREADS` or the LaunchAgent interval become per-host config
  (chezmoi template) rather than a global default? Currently global.

---
*Researcher `mus`. Sources: `~/bob` live vault + `.obsidian/*.json`,
`src/native.rs`, `src/native/worker_threads.rs`,
`src/native/file_coordination.rs`, `src/native/note_tasks.rs`,
`src/native/note_catalog/*`, `docs/tick.md`, `docs/vault-git-sync.md`,
`bob-plugins/plugins/*/src`, `bob-mac-capture/Sources/BobMacCapture/*`,
`chezmoi/home/Library/LaunchAgents/com.bbugyi.bob-vault-sync.plist`,
`~/.config/bob/config.yml`. Timings: `bob walks ~1.08 s`, `bob plan ~1.10 s`,
`capture-parse ~0.1 s`, `git status ~30 ms`, `vault-sync status 531 ms` on apollo.*
