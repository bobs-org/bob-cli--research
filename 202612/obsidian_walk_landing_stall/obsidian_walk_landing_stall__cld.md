# Why changing files is slow in Obsidian, and what to fix

Researcher `cld`, 2026-12-26. Bead `bob-cli-17p`. Code read at bob-plugins `fb6fde07`
(`bob-navigation-hotkeys` 2.136.0). No vault, plugin or repository source was changed.

## Bottom line

`bob-ledger-tools` causes about 90% of the cost of a note switch. Every switch makes it
re-fetch catalog reports that almost never changed, then repaint every property card in
every open tab, hidden tabs included. Answering a review row is worse: the write starts
the same repaints before the walk has opened the next note, so the landing waits behind
them.

I reproduced the video's gesture (Alt+P roll, then the walk opens the next note) on a
scratch copy of the vault on athena, with 5 tabs open:

| Medians | Today | Prototype fixes |
|---|---:|---:|
| Alt+P to landing on another note | 3.7 s | 0.54 s |
| Main thread blocked per plain switch | 1.9 s | 0.33 s |

The prototypes were switches in the scratch copy, not finished code. They have not run on
the Mac. Five changes are worth planning, in this order:

1. Hold background refreshes until a walk landing has painted.
2. Stop forcing report refreshes on every switch.
3. Make the inbox-note check constant time.
4. Refresh cards only in visible editors, and catch hidden ones up when shown.
5. Don't notify or repaint when a report has not changed.

## What the video shows

Times are from frame differences in the 14.8 s recording.

| Time | Event |
|---:|---|
| 0.17 s | Alt+P shown |
| 1.23 s | "P1 roll" card appears; the roll is done |
| 5.6 s | Status bar changes from "Review 1/15" to "Review 14 due" |
| 11.17 s | `body` changes to `cash`, with the "Review 1/14" toast |

The gap from roll to landing is about 9.9 s. The recording shows only modifier chords, so
I can't rule out that a later plain `]s` caused the landing. The auto-advance is the
likelier cause: an answer clears the walk landing before it opens the next note
(`536-plugin-review-advance.js:515`), which would explain "14 due" during the wait.

## Root causes

Paths are under `plugins/bob-ledger-tools/src/` unless noted.

### 1. The answer's own write delays the landing

Before it opens the next note, the walk saves the current one, reads it back, and reads
the target (`bob-navigation-hotkeys/src/475-leaf-switch-guard.js:82-102`). Each step needs
a turn on the main thread. The save fires `modify`, which starts the refresh jobs, and
each step then waits behind them. From one traced gesture:

| After Alt+P | Step |
|---:|---|
| 1,259 ms | Save finished |
| 2,561 ms | Read-back of the saved note finished |
| 4,554 ms | Read of the target note finished |
| 5,668 ms | Landed |

The profiler was running, which adds about 1 s before the save. The main thread was idle
for 5 ms of the 4,470 ms landing phase, so this is queueing, not slow disk.

A burst coordinator already exists to postpone this work, but it starts only when two
different files change within 100 ms (`169-plugin-burst-refresh.js:123`). A review answer
usually changes one file, so nothing is postponed.

The delay is a race. In 3 of 12 baseline gestures the landing got through first and took
about 0.3 s; the other 9 took 3.3 to 4.6 s. That fits a walk that is only sometimes slow.

### 2. Every switch forces a refetch

Five services schedule a refresh on both `file-open` and `active-leaf-change`:

- notebooks: `241a-plugin-notebook-data.js:856`
- projects: `241ab-plugin-projects-data-service.js:711`
- areas: `241ag-plugin-areas-data-service.js:328`
- albums: `241m-plugin-album-data-service.js:696`
- bank: `241j-plugin-bank-data.js:600-601`

The four catalog services pass `force: true`, which skips the freshness check. The result
is 7 to 8 `bob` processes per switch. These handlers arrived between 2026-11-09 and
2026-11-15.

### 3. Unchanged reports still repaint everything

A forced refresh marks the report stale and notifies, then notifies again when the result
arrives (`241m-plugin-album-data-service.js:247-249`). In one baseline run, 207 of 213
notifications (97%) carried the same content as the one before. Only albums reuses the old
report object when the output is identical. The other three replace it, so the cabinet
digest cache (`241al-plugin-cabinet-host-catalogs.js:348`) misses and re-serializes whole
reports.

### 4. Hidden tabs are repainted too

`propertyCardHostRefreshEditors` (`240d-plugin-property-card-host-editor.js:95`) updates
every open Markdown editor for every card type. With 5 tabs, one switch caused 18 to 20
refreshes and 90 to 100 editor updates; 4 in 5 went to hidden tabs. Cost grows with tabs:
809 ms blocked per switch with 1 tab, 2,368 ms with 7.

### 5. The inbox check scans the vault

`isInboxNotePath` (`bob-navigation-hotkeys/src/655-plugin-inbox-route.js:559`) searches
the full list of about 7,900 notes twice per call and normalizes each path. Card rendering
called it 265 to 370 times per gesture, costing 0.8 to 1.1 s. On the Mac, one call took
3 to 19 ms.

### 6. Mac memory pressure probably multiplies all of this

The Mac had 6.2 of 7.2 GB of swap in use. Obsidian's renderer held 2.4 GB, of which
1.9 GB was compressed. This probably explains part of the difference between about 4 s in
the scratch copy and about 10 s in the video, but I did not test it.

## Evidence that these are the causes

**Removing plugins** (1 tab, blocked time per switch): all plugins 750 ms; without
`bob-ledger-tools` 39 ms; no Bob plugins 33 ms; core Obsidian 0 ms. These ran in that
order in one session, so later rows also gain from a warmer app.

**Plain switches, 5 tabs**, 5 switches per run:

| Setup | Runs | Median blocked | Median settled |
|---|---:|---:|---:|
| Baseline | 3 | 1,895 ms | 2,535 ms |
| No forced refetch on switch | 1 | 681 ms | 802 ms |
| Cached inbox check | 1 | 1,377 ms | 2,205 ms |
| Visible editors only | 1 | 1,315 ms | 2,195 ms |
| No notify when unchanged | 1 | 1,263 ms | 1,623 ms |
| No forced refetch + cached inbox check | 1 | 387 ms | 427 ms |
| All four | 3 | 331 ms | 423 ms |

**Alt+P to landing on another note, 5 tabs:**

| Setup | Gestures | Median | Range |
|---|---:|---:|---:|
| Baseline | 12 | 3,666 ms | 261–4,581 ms |
| All four fixes above | 6 | 1,446 ms | 239–2,343 ms |
| Hold only | 5 | 1,170 ms | 233–2,653 ms |
| All four + hold | 5 | 537 ms | 256–1,217 ms |

Baseline gestures ran before and after the others and gave similar medians (3.7 s and
3.6 s), so session drift does not explain the gain.

## Recommended fixes

### 1. Hold refreshes during a landing

Give the burst coordinator an explicit hold that returns a release function. Take it when
an answer commits and in `landOnWalkEntry`, which `]s`, `]w` and `]b` share. Release it
after the target note paints, with a hard time limit so refreshes can't starve. The
prototype used a 2.5 s limit. Old card content stays visible meanwhile.

### 2. Refetch on switch only when something changed

In the five handlers, drop `force: true` and let the existing generation check decide.
Vault edits already advance the generation. For data outside the vault, such as bank data,
add a maximum age instead of refetching on every switch.

### 3. Make the inbox check constant time

Use `getAbstractFileByPath` for both lookups. Path normalization must keep its current
meaning. If the result is cached, clear it on create, delete, rename and metadata change;
an inbox note is also recognized by its `parent` field.

### 4. Refresh visible editors only

Skip editors that are not shown, mark them dirty, and refresh them when their tab is
shown. The prototype skipped them without the catch-up, so that part is untested.
`decisions:hidden-walk-marks-refresh-on-show` sets the precedent.

### 5. Stay quiet when nothing changed

Give notebooks, projects and areas the raw-output comparison albums already has. Skip the
notification when content, error and busy state are all unchanged, and don't show a
background check as "stale". One test asserts the opposite and must change on purpose:
`scripts/test-ledger-tools-albums-data.cjs:676`, "identical revalidate still notifies".
The `file-open` tests for albums, notebooks and projects also need review.

### Also fix: the walk lock can expire mid-landing

The answer lock lasts 3 s (`536-plugin-review-advance.js:14`), but landings took up to
4.4 s here. After it expires, an impatient `]s` is accepted while the first landing is
still running and could skip a row. I found this by reading the code and did not trigger
it. Hold the lock until the landing finishes. This keeps
`decisions:answering-advances-the-walk`: one answer, one advance.

### Add a guard

No existing performance test I found covers a note switch with several tabs open. Add one
with 5 tabs that checks counts, which are steadier than times:

- no `bob` processes on a switch when nothing changed
- no full-vault scans from card rendering
- no updates to hidden editors
- no refresh jobs between an answer's write and its landing

## How to check the result on the Mac

Open the same 5 tabs, start the walk, and answer ten rows with Alt+P that lead to other
notes. Today that can take up to about 10 s per row. I suggest a target of under 0.5 s
for the median and under 1 s for the worst. Those targets are my proposal, not an existing
budget.

Until the fix ships, closing extra tabs before the review should help, since cost grows
with tab count.

## Limits of this evidence

- **The Mac's 10 s is not fully explained.** The scratch copy shows the same pattern at
  3.3 to 4.6 s. I did not trace the gesture on the Mac.
- **Plain switches look cheaper on the Mac.** In a short live recording of 6 note opens,
  long tasks in the 4 s after each totalled 125 to 838 ms, against about 1.9 s blocked in
  the scratch copy.
- **Process launches cost more on athena.** They blocked about 0.3 s per switch there. On
  the Mac each launch blocks only 1.5 to 6.5 ms, so fix 2 will save less than the table
  suggests. Most of its gain comes from avoided repaints.
- **Samples are small**, and most single-fix rows are one run of five switches.
- **About 0.3 s per switch remains** with all fixes on. The largest leftovers I saw were
  the lane-budget and freshness rebuilds and the keep-moving marks, at roughly 0.2 s each
  after a write.
- **Bank data may refresh on notes with no bank card.** I saw those processes on every
  switch but did not prove a leak.

## Method

The scratch runs used the repository's sandboxed Obsidian harness
(`scripts/obsidian-perf.cjs`) with a copy of the vault, all 22 plugins, seeded test tasks
and real key events. Fixes were toggled inside one session. Mac checks were read-only:
Event Timing and long-task entries, `sample`, `footprint` and `vm_stat`. The scratch copy
and recorders have been removed.

The November report (`research:202611/bob_obsidian_mac_latency/bob_obsidian_mac_latency__final.md`)
ranked memory pressure first but had no trace of a switch. Its Gmail refresh finding is
already fixed.
