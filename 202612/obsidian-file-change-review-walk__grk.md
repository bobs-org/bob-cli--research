# Obsidian stalls on file change because the morning review drains the vault freshness memo

**Bead:** bob-cli-17p · **Question:** why does changing files in Obsidian make the morning GTD review (`]s`) slow, and what should a fix change? · **Date:** 2026-12-26 · **Researcher:** grk

One `Alt+P` in the attached clip takes about nine seconds to land the next area note. The roll write is already on screen at about two seconds. The wait after that is two main-thread freshness drains: the review advance re-reads `api.freshness.queue()`, and opening the next note saves the current note first, which invalidates the memo the first drain just published. Both drains sign every task-bearing note with the slice budget turned off. This report diagnoses that path. The planner owns the bead and the code change.

## What the clip shows

Attachment `video-1.mp4` (sha256 `fa73c8454c188b3c22e9c6e758fe41d70ecfec6a1bf5c44ac14c1709b8bccaea`, 414,583 bytes). 14.8 seconds, 2560×1546, 30 fps, one scene. The only keystroke subtitle is `⌥P` from 0.0 s through 1.9 s. Frames were sampled at half-second steps and OCR'd, so each boundary below is about ±0.5 s. The screenshot is a Mac display.

`body` and `cash` are area notes. `body` shows a Restaurants album card and a READY badge. `cash` shows a Subscriptions album card. The gesture rolls one TICKLER on `body` and the walk's next row is a TICKLER in `cash`.

| Time | Active tab | Status bar and notices |
| --- | --- | --- |
| 0.0–0.5 s | `body` | `Review 1/15 · TICKS 1/9 · scheduled Dec 26 · Alt+P roll P1 1/1`. About 56 backlinks, 7 properties, 1,100 words, 8,077 characters. |
| ~1–5 s | `body` | Top-right notice: `P1 roll [priority:: high] scheduled in 5 days 2026-12-31 · Thu`. |
| ~2 s | `body` | Word count becomes 1,113 words / 8,160 characters (+13 words, +83 characters). Footer still says `Review 1/15`. |
| ~5.5 s | `body` | The roll notice is gone. Footer is the off-row form: `Review 14 due · 8 commitments · ]] next`, with TICKS / ROTTEN / POST still listed. READY on `body` goes from 1/5 to 0/5 around this sample. Word count is still 1,113 / 8,160. |
| 5.5–10.5 s | `body` | Same footer, same word count. The next note is not open. |
| ~11 s | `cash` | Same tab slot. Landing toast: `Review 1/14 · TICKLER 2/9 · scheduled Dec 26 · Alt+P decay P2 → P3 · 32–100d`. Backlinks, properties, words, and the review footer still show `body`. |
| ~11.5 s | `cash` | Backlinks 59, properties 5. Words still 1,113 / 8,160. |
| ~12 s | `cash` | Footer catches the landing: `Review 1/14 · TICKS 1/8`. Words still the old counts. |
| ~13 s | `cash` | Words 2,154 / 15,287. Holds through the end of the clip. |

Three gaps matter:

1. **Key to visible write, ~2 s.** The editor byte count changes while the roll notice is still up and the footer still says 1/15. The notice staying until ~5.5 s matches Obsidian's default Notice lifetime of about five seconds. It is not evidence that the write blocked until 5.5 s.
2. **Write visible until the queue footer admits the row left, ~3.5 s, still on `body`.** At ~5.5 s the footer is the off-row morning-review form (`Review N due · K commitments`, hint `]] next`). The cursor is not on a due row, and the next file is not open. The queue has dropped from 15 to 14.
3. **Footer already says 14 due until `cash` appears, ~5.5 s.** The landing toast and the `cash` tab arrive in the same frame. That toast is built only after the file open returns. The wait is inside the open, not in the cursor retries that run after it.

After `cash` is visible, core-looking widgets lag on their own: backlinks and properties within about half a second, the review footer within about a second, the word count within about two seconds. That lag is real and it is smaller than the nine-second landing.

## Root cause

`Alt+P` on a landed review row is quick-roll. It applies the recommendation, closes the Task Card, and on the next macrotask settles the review origin (`350-picker-task-card.js`, `onClose` schedules `settleReviewOrigin` at timeout 0). Settlement continues the walk (`536-plugin-review-advance.js`).

The advance is required. `decisions:answering-advances-the-walk` says a committed write that takes the landed row out of today's walk advances once, plans from the pre-write anchor rather than the post-write cursor, and shows one landing toast. `decisions:review-walk-is-tiered` says `]s` walks one shared tiered queue. The footer is a read-only projection of that queue (`glossary:morning-gtd-review-footer`).

The slow part is how the advance and the file open obtain that queue.

### 1. The post-write queue read signs every task-bearing note on the UI thread

`advanceReviewWalkAfterAnswer` calls `readFreshnessQueue` before it lands (`536-plugin-review-advance.js`). That is `api.freshness.queue` (`170-plugin-lifecycle.js`), which is `apiFreshnessQueue` (`230-plugin-freshness-api.js`):

- `apiFreshnessQueue` calls `freshnessEnsureMemo()`.
- `freshnessEnsureMemo` always calls `freshnessMemoDrainToCurrent` when that method exists.
- `freshnessMemoDrainToCurrent` calls `freshnessMemoAdvanceJob(job, { unbounded: true })` unless the published memo already covers the current inputs (`227-plugin-freshness-memo-slice.js`).

Unbounded mode sets the note bound, the task bound, and the time bound to infinity (`226-plugin-freshness-memo-build.js`). The sliced budget is 8 notes, 160 tasks, and 8 ms, and it does not apply to this call. The sign phase walks every path in `job.paths`. Those paths are the keys of `freshnessGroupTasksByPath` over the whole Tasks list. For each path, `freshnessNoteInputSignature` snapshots every task on the note (`225-plugin-freshness-note-cache.js`). Only after that full sign does `freshnessMemoComputeDirty` keep signature mismatches and identity dependents for evaluation.

The memo misses after this roll. Two generations move as soon as the editor write hits the vault:

- `vault.on("modify")` calls `freshnessInvalidateNotePath`, which deletes one path and increments `freshnessNoteCacheGen` (`226-plugin-freshness-memo-build.js`).
- `obsidian-tasks-plugin:cache-update` increments `freshnessTasksGen` and calls `freshnessRequestBackgroundMemo`. The handler comment says the vault runs Tasks 8.4.0, which fires this on every cache update (`170-plugin-lifecycle.js`). The handler is synchronous.

A background slice does exist (`freshnessRequestBackgroundMemo`, 8 ms slices). It is not what the walk waits on. `queue()` drains immediately. There is a second door into the same drain: if the memo has been stale for `FRESHNESS_MEMO_MAX_STALE_MS` (1000 ms), the next background slice calls `freshnessMemoDrainToCurrent` too.

The gesture also reads the queue at key-down, when it snapshots `origin.queueBefore` (`buildReviewGestureOrigin` in `536-plugin-review-advance.js`). In this clip that read was cheap: the roll notice is up within the first second, so the memo still covered its inputs at key-down. The expensive read is the post-write one, after both generations have moved. The ~3.5 s freeze from the visible write (~2 s) until the footer can paint `Review 14 due` (~5.5 s) is that synchronous sign. The footer cannot paint until the drain returns and the walk hits its first await.

The status-bar lane is the exception that shows the mechanism. `freshnessMemoForPaint` does not drain when the active burst lane is `freshness-status-bar` or `freshness-marks`; it schedules a slice and returns the last memo (`227-plugin-freshness-memo-slice.js`). `api.freshness.queue()` does not use that path. After `cash` is on screen the review footer takes about a second to catch the new row, which is the sliced path. The file itself waited ~5.5 s, which is the draining path.

### 2. Opening the next note invalidates the memo again, then drains it again inside the open

`landOnWalkEntry` (`541-walk-landing.js`) awaits `openMarkdownFileWithLeafReuse` (`480-review-jump-and-nav-api.js`) before it returns. For a different path that calls `openWithLeafSwitchGuard` → `prepareActiveLeafSwitch` (`475-leaf-switch-guard.js`):

1. `await view.save()` on `body`.
2. `await vault.read` of `body`, and abort if the editor text and the disk text differ.
3. `await vault.read` of `cash`.
4. `await leaf.openFile(cash)`, then a clobber check (editor text equals the source text, plus a 2500 ms disk tripwire).

The landing toast is created only after this returns (`composeReviewWalkLandingNotice`, then `new Notice`). The clip's toast and the `cash` tab appear together, so the ~5.5 s after the footer update is inside this open. `WALK_LANDING_SETTLE_TIMEOUT_MS` (1500 ms) and `TASK_MOVE_DESTINATION_JUMP_RETRIES` (8 next-frame tries) run after `openFile` resolves. They are not this gap.

`view.save()` of `body` is a second vault modify. That calls `freshnessInvalidateNotePath` again and increments `freshnessNoteCacheGen` again. A Tasks cache update on that save increments `freshnessTasksGen` again. The memo the advance just published no longer covers its inputs.

The editor that then builds `cash` asks for a current memo. Freshness marks prefer `freshnessMemoForPaint`, and fall back to `freshnessEnsureMemo` (`250-plugin-freshness-mark-model.js`). During a file open the active burst lane is not the status-bar or marks lane, so `freshnessMemoForPaint` also drains. Other mark and model paths call `freshnessEnsureMemo` directly (dependency model, block marks, note-ready, keep-moving marks). Each of those, while the generations are ahead of the memo, runs the unbounded sign again on the UI thread, inside the update that has to finish before `cash` paints.

The leaf-switch save is the right clobber guard. The damage is that the save's invalidation is defined as a vault-wide generation bump, and the next reader treats any generation bump as "sign every task-bearing note before returning."

A same-note answer skips `openFile` (`landOnWalkEntry` moves the cursor when the path matches). It still pays the post-write drain. The clip is the cross-note case the task describes: the morning walk changes files, and that change pays the drain twice.

### 3. A new document misses the typing caches, and that shows up after the tab has changed

`docs/develop/plugins/editor-performance.md` times typing, selection, viewport, and cursor work on an already-open fixture (2,020 daily lines plus bank lines). The expanded workload covers 58 of 68 production registrations. Accepted expanded typing on that fixture is tens of milliseconds. A file switch replaces the document, so every provider cache misses, and several card hosts still read the full note text on a document change. The gate does not measure `view.save` or `leaf.openFile`.

The clip's post-open lag is this residue, plus core plugins: word count and backlinks are core, and the word count stays on `body`'s 1,113 / 8,160 for about two seconds after `cash` is the active tab. That is the "changing files feels slow" the eye still sees once the walk has landed. It is not the nine-second stall.

`decisions:capture-keystrokes-have-latency-budgets` is the precedent that vault-scale work does not belong on a keystroke, and that a budget miss blocks landing. It applies to Bob Mac Capture and the `capture-*` lanes, not to this Obsidian path. A hard file-switch budget for the review walk would be a new decision.

## What this clip does not blame

- **The 3 s gesture lock and the 350 ms settle.** `takeReviewWalkLock(3000)` runs at capture and again at the start of the advance. `reviewWalkBusy` swallows a second `Alt+P` ("Review walk still settling"). The clip has one key. The lock rides along with the stall. It does not create the five-second sits on `body`.
- **The linter.** It is enabled. `lintOnSave` and `lintOnFileChange` are both false in the vault's linter data.
- **A synchronous `bob` subprocess.** Plugin JavaScript has no `execFileSync`, `spawnSync`, or `execSync`. Areas, albums, and bank reports are asynchronous.
- **Areas, album, and bank revalidation as the reason the next note is late.** They subscribe to `file-open` and `active-leaf-change` and, when they have subscribers, debounce 300 ms (areas, albums) or 400 ms (bank) and then force a report (`241ag-plugin-areas-data-service.js`, `241m-plugin-album-data-service.js`, `241j-plugin-bank-data.js`). The clip shows area cards, so the areas service is live. That work starts after the file event. It does not hold `leaf.openFile`. Property-card hosts also schedule a refresh on file-open unless an adapter replaces it; a full refresh on every file-open has already been recorded as breaking the bank walk (`240c-plugin-property-card-host.js`).
- **The relation index.** A modify schedules an asynchronous read and parse of that one file (`171-relation-index-lifecycle.js`). The comments record a cold vault scan (6,432 notes / 256.87 ms on 2026-10-20; 6,795 notes / 1,322.85 ms chunked on 2026-10-29) and a warm large-daily update of 13–23 ms. The cold scan is startup, 24 files per turn. It is not this per-edit stall. The same comment notes that Obsidian 1.60's vault-load create replay read about 3.5 GB and OOM-crashed the renderer. That is load, not each file change.
- **Burst refresh as the cause of the word-count lag.** Burst mode arms when two distinct paths change within 100 ms, then defers lanes for up to `maxDeferralMs` (2000 ms) (`169-plugin-burst-refresh.js`). The landing can arm it, because `view.save` of `body` and `openFile` of `cash` are two paths. Word count is a core plugin, not one of those lanes. The 2 s word-count lag lines up with the deferral cap numerically and still has a core-plugin explanation.
- **Turning Tasks, Dataview, or the linter off.** Tasks 8.4.0's cache update is the generation bump that makes the memo stale. The cost is our reaction to that event, a full synchronous re-sign, not the existence of the Tasks index.

## What a fix should change

Keep one advance per answer, the pre-write anchor, the landing toast, the tier order, and the leaf-switch clobber check. `decisions:ready-is-freshness-gated` still requires a correct freshness memo for READY. The change is when that memo is built, and how much of the vault is signed to build it.

1. **Stop unbounded drains on the UI thread.** `freshnessEnsureMemo` and the 1 s stale deadline should keep the 8 ms slices. A reader that can show the last published memo should do what the status bar already does. `api.freshness.queue()` should be one of those readers. Fixing only `queue()` leaves the deadline and the mark builders able to drain during `openFile`.
2. **Land from `origin.queueBefore`.** The gesture already froze that snapshot before the write. Drop the answered key and plan the successor from it, which is the anchor-only rule in `decisions:answering-advances-the-walk`. Re-read on the existing stale-landing retry, and make that re-read use the last published memo rather than a drain. Do not plan from the post-write cursor.
3. **Keep `view.save()` and the disk compare.** After step 1, the save's `freshnessNoteCacheGen` bump and any Tasks `freshnessTasksGen` bump only schedule a slice. They must not sign the vault again before `leaf.openFile` returns.
4. **Sign the dirty note, not every path.** A generation bump currently starts a job in the sign phase over every task-bearing path, and only then throws away unchanged signatures. The invalidated path and its identity dependents are the set `freshnessMemoComputeDirty` already knows how to keep. The sign loop should visit that set.
5. **Add a file-switch measurement next to the typing gate.** Time `view.save` plus `leaf.openFile` on an area note the size of this clip (`body` at about 8,100 characters, `cash` at about 15,300). Run it with the drains removed, on the Mac, where this clip was taken. If the open is still seconds, the next target is full-document work on the new editor, not another freshness guess. A numeric budget that blocks landing belongs in a new decision; the capture budget does not already cover it.
6. **Leave vault-wide card reports off the landing.** Areas, album, and bank forced reports, and property-card full refreshes, can run after the cursor is on the next row. They are not the first patch.

## How Bryan checks

On a morning `]s` walk, press `Alt+P` once on a tickler whose successor lives in another area note, as in this clip (`body` → `cash`). The next note's tab and the landing toast (`Review 1/N · TIER …`) should appear in the same moment the roll write is visible, within a couple of frames, not about nine seconds later. The status-bar word count should show the new note within a short beat, not stay on the previous note's counts for about two seconds. A second `Alt+P` during the landing should be swallowed only for the short post-advance settle (about 350 ms), not for several seconds.

A Mac profile, or a temporary log of `freshnessMemoAdvanceJob` phase timings plus `view.save` and `leaf.openFile`, should show the sign phase no longer running to completion on the UI thread during that gesture. This clip cannot split the second 5.5 s between that second drain and Obsidian's own `openFile` work; the call order says both happen before the toast, and the drain is the part we control.

## Limits

This is one gesture on one morning, read from OCR, not a CPU profile. The task-bearing path count was not measured today. The October 2026 relation-index samples put the vault near 6,400–6,800 markdown notes; the sign loop walks the task-bearing subset of that. The Tasks plugin's own reindex inside `obsidian-tasks-plugin` was not traced. The ledger-tools handler on `obsidian-tasks-plugin:cache-update` was.

No plugin or vault file was edited for this report.
