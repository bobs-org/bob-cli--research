# Why the morning review pauses between notes

Independent cdx investigation for `bob-cli-17p` · 26 December 2026

**Measure the automatic jump after a successful roll first.** A task visibly changes and the old note remains on screen for another **9.93 seconds**. A further 1.03 seconds passes before the destination footer catches up. The recording captures an edit plus a file change. A clean switch benchmark alone would miss work triggered by the edit.

I reproduced two sources of unnecessary work in the Bob plugins and one failure in the protection against repeat answers. A footer that intends to keep its current display can synchronously finish a vault-wide calculation. Six card controllers each refresh every Markdown editor on file open. During a slow jump, the busy flag can clear before the destination opens. **The dominant contributor to the filmed delay remains unmeasured.** The evidence supports fixing these specific paths and measuring the whole gesture before claiming a fix for the seconds-long stall.

## What the recording establishes

Input `attachment:bob-cli-17p/video-1.mp4`. I inspected the embedded key cue, frame differences and decoded frames around each transition. The 14.77 s recording contains 443 frames at 30 fps. Times below are media times from zero-based frame numbers. The single Option+P cue spans 0–1.903 s. It does not timestamp the OS input event or establish key repeat. No separate manual `]s` is visible.

| Frame | Seconds | Visible state |
| ---: | ---: | --- |
| 0 | 0.000 | Source note, Review 1/15, TICKS 1/9, P1 roll preview |
| 37 | 1.233 | The task has moved to Blocked. The roll notice and new schedule show a five-day deferral. |
| 59 | 1.967 | The character count updates from 8,077 to 8,160. |
| 168 | 5.600 | Still on the source. Footer shows 14 due, 8 commitments and 8 ticks, without the next landing. |
| 250 | 8.333 | The source READY count has fallen from 1/5 to 0/5. |
| 335 | 11.167 | First destination body. The landing notice appears with Review 1/14 and TICKLER 2/9. |
| 366 | 12.200 | Destination footer shows Review 1/14 and TICKS 1/8 with the new preview. |
| 387 | 12.900 | Destination character count shows 15,287. |

These are visible changes, with one-frame resolution. They do not establish disk persistence, editor readiness or a single uninterrupted main-thread block. The old note receives several updates while Bryan waits.

**The counters narrow the search.** Navigation filters handled identities before computing global rank and total, then formats tier rank and total from the chosen entry (`N/480:118–153,276–344`, `L/110:201–229`). An old 15-entry queue with one answered item removed gives exactly 1/14 and 2/9. I reproduced that pair below. The footer can independently project the answered row out of its published snapshot (`L/240:462–499,636+`). Seeing 14 due on the source therefore does not prove Tasks had caught up. A plausible sequence is that navigation selected a target from an earlier queue and spent substantial time reaching or painting it. Check the time from plan selection to the first usable destination, as well as the time taken to get to planning. Neither the toast nor the footage locates a particular slow await.

## Where the time can go

Code references use `bob-plugins` at `fb6fde07ea3c90bdedaeaebfe82fed8d5371219c`. `N/536` means the uniquely numbered source fragment under `plugins/bob-navigation-hotkeys/src/`, and `L/240` uses `plugins/bob-ledger-tools/src/`. Line numbers are local to the fragment. The host `bob-cli` revision was `2224ef8193ccfc4d8490f1b67472d2ae7e222cd6`. I could not verify the installed build in the video.

1. **Apply the recommendation.** `N/681` opens the Task Card with the apply intent. `N/457:45–110` checks the recommendation, including the explicit confirmation for cancellation. `N/350` and `N/390:468–546` dispatch the scheduled write with `settleNav`, logs and a rich notice. The future-date path in `N/219` can call `readDeferredPomodoroSnapshot` in `N/500:28–97`. This collects open buffers and builds a daily path and link-resolution index over Markdown **paths**, potentially reading one daily file. Avoid describing this as reading every note. If the pre-write interval is costly, measure this index and defer its construction until pruning actually needs it. Preserve same-file and ambiguous-buffer handling. This work precedes the observed long gap.
2. **Resolve the answer.** The card closes, schedules a zero-delay callback, resolves the final task by identity after regrouping, and calls `continueReviewWalkAfter`, which yields another turn for modal focus. See `N/350:834–922`, `N/538a:183+`, `N/536:446–573`. Both callbacks can sit behind other renderer work. The walk rejects stale gestures, records the answer once and builds an anchor from the pre-write queue. `advanceReviewWalkAfterAnswer` reads queue and counts, applies stop rules and plans the next entry, with one stale-target replan (`N/536:642–773`). There is no fixed wait here for Tasks to reindex.
3. **Reach the file.** `N/541:8–182` uses the editor directly within one note. For another note, it resolves the destination against open buffers or a cached read (`N/500:168–202`) before attempting to activate an existing leaf (`N/480:848–871`). If a leaf must change files, `N/475:50–182` saves the current view, cancels its pending save, verifies the source against disk, snapshots the destination, awaits `leaf.openFile` and checks for clobbering. The 2.5 s disk recheck is scheduled after opening. It cannot explain a pre-open wait. Treat save, read, open and time waiting to resume JS as separate suspects.
4. **Land and repaint.** Cursor placement can succeed immediately or retry on later frames (`N/650:655–846`). The 1.5 s fallback on the placement promise starts after opening. The review wrapper currently records success without consuming `.settled` (`N/536:779–792`). A resolved open, a notice, a visible task and a focused editor ready for the next answer can occur at different times. `L/170:193–210` and `L/290:669–690` schedule further work on active-leaf and file-open events.

## Evidence and targeted changes

I used Node v24.15.0 on apollo with the repository's hermetic harnesses and synthetic data. This host lacked the Obsidian executable, Xvfb runner and bubblewrap required for the desktop profiler. No live desktop CPU or disk timings are inferred. A read-only Bob query returned 26,804 indexed Markdown task rows in 1,740 files. A substring filter for `#task` gave 6,999 rows in 704 files, of which roughly 685 were unchecked and non-cancelled. Those are scale estimates from Dataview. The active Tasks filter, distribution in the recording, dependencies and exact open-pane count are unknown.

### 1. A footer that keeps its old display can force synchronous review work

An observed Tasks update invalidates the filtered array cache, bumps `freshnessTasksGen`, requests background calculation and schedules widget refreshes (`L/170:690–715`, `L/220:647–746`). The inspected Tasks 8.4.0 source, `src/Obsidian/Cache.ts:49–52,125–126,298–364`, exposes a held array and debounces changed task lists. The version comes from the integration comment. Count actual updates in the trace instead of assuming each file-open produces one. Bob's burst coordinator requires two distinct changed paths inside 100 ms (`L/169:8–10,110–134`). A lone edited path can miss that protection.

The context timer runs after 50 ms outside the special sliced paint lanes. Even in review mode with an answer in progress and the previous footer visible, `updateFreshnessStatusBar` asks for the **lane** queue before checking whether it should keep the display (`L/240:328–345,407–499`). That calls `readyReviewGate` before testing the lane cache (`L/180:225–241,914–994`). Outside the paint lanes this can reach `freshnessMemoDrainToCurrent` and advance a pending job with `unbounded: true` (`L/230`, `L/227:467–525`). One changed note still means signing all input groups and assembling the result (`L/226`). The READY snapshot also calls `freshnessEnsureMemo` before its own cache check (`L/190:267–318`). Measure it separately when the home card requests READY (`L/249d:184–208,311`).

**Experiment.** With 7,000 rows in 700 files, 685 open and 15 due, warm the caches. Replace one row in a new array and bump the generation. Queue background work but hold its slices so a context paint wins the race. Ten iterations produced the following wall times. Each call held the visible footer and requested one recheck.

| Context call in each iteration | Median | Range |
| --- | ---: | ---: |
| Substitute the previous lane result only for this held paint | 0.03 ms | 0.02–0.07 ms |
| Restore production code, still pending | 80.85 ms | 69.85–117.96 ms |
| Repeat with the calculation now complete | 0.16 ms | 0.13–0.32 ms |

Within the middle call the median synchronous drain was 69.45 ms. Every iteration signed 700 notes and reevaluated one. Median signing took 38.55 ms, evaluation 0.29 ms and assembly 18.37 ms. Timings nest. The first row measures an experimental control. The production code is unchanged. A warm poll is cheap. Multiplying 81 ms by the number of timer ticks would greatly overstate the cost.

**Fix first.** Move the existing held-review decision ahead of the unused lane queue and caps. Keep the Today, agent and projected review attention updates and the eventual repaint. Use the latest published snapshot for passive context work, schedule bounded refresh for misses, and repaint from publication or answer settlement with a coalesced fallback. Keep authoritative reads for actions. Add a regression in `scripts/test-ledger-tools-freshness-slicing.cjs` asserting zero unbounded drains on a held paint, unchanged visible content and correct counts after publication. Count drains by caller and generation. If a real action pays the entire deferred cost anyway, optimize the measured signing and assembly work there, preserving day, config, dependency, same-array mutation and other invalidations.

### 2. Six separate card refreshes reach each open editor

The shared property-card controller schedules work per adapter (`L/240c:585–600,770–805`). Each default refresh visits its known editors **plus all Markdown leaves**, deduplicates only inside that call, then sends its own CodeMirror effect (`L/240d:21–62,95–107`). The six workspace subscribers tested were home, notebook, prose, reference, root and track (`L/249d,249i,249n,249s,249zc,249zf`). Record and intention have different workspace refresh behavior. Counting every subscriber as a full editor refresh would be misleading.

I reused `FakeTimers`, `Events`, `markdownLeaf` and `pluginWithEvents` from `scripts/test-ledger-tools-card-refresh.cjs`. I attached a dispatch counter to each fake `view.editor.cm`, set up the six controllers, advanced 200 ms, zeroed counters, emitted file-open and advanced 100 ms. **1, 4 and 8 leaves produced 6, 24 and 48 dispatches.** Repeating with file-open, layout-change and active-leaf-change together gave the same numbers. Existing debounce works within a controller. The probe counts real dispatch requests against stubs. It cannot price CodeMirror extensions, layout or paint, or show that each request rebuilds a card.

**Fix next if visible in the trace.** Coalesce workspace refreshes per editor and flush all applicable [CodeMirror transaction effects](https://codemirror.net/docs/ref/#state.TransactionSpec.effects) together. Start by preserving the effect set and reducing dispatch count. Then track the old and new card owners, skip unchanged inactive editors and refresh on activation. Include visible splits. Release scopes, hidden frontmatter, inline titles and reading view decorations on ownership changes and unload. Retain invalidations driven by real data changes. Extend the same fixture to require at most one workspace refresh dispatch per affected editor per flush, with assertions for both removal and adoption. Test real Live Preview with a large plain note and with each card family.

Also time `L/171:485–502,590–605,701–817`. The active editor overlay refresh is debounced 75 ms. A changed overlay can trigger a publish that rebuilds the task lookup and walks indexed relations. This is a separate potential contributor, with no measured ranking here.

### 3. A pending advance can look finished at three seconds

This defect increases the risk of a second action during the delay. It does not by itself account for the delay. `N/536:14–16,126–180,644,772` uses an expiring 3,000 ms gesture lock. `N/536c` derives the answer's public `inFlight` flag from that lock. The normal 350 ms guard **after** a write is distinct.

I used `makePlugin` and `land` from `scripts/test-navigation-review-advance.cjs` with leaf switching tracked and 15 entries, one per note, including nine ticklers. I captured the first landing, edited its synthetic schedule five days ahead, and passed a resolving card outcome and its original handled ref to `continueReviewWalkAfter`. I kept the queue unchanged, restored the real destination loader and held the target disk-read promise in the guard. This starts at the card outcome, bypassing picker UI. The fixture executes the post-open timer immediately. The observed order was

```text
cachedRead(target) → save(source) → cancel pending save → read(source)
→ read(target) [held] → open(target) → read(target) [post-open tripwire]
```

| Fake elapsed time in the advance | Active file | Busy | Published inFlight |
| --- | --- | --- | --- |
| 2,999 ms | Source | true | true |
| 3,000 ms | Source | false | false |

Releasing the read then landed on the right file with one notice, Review 1/14 · TICKLER 2/9. Holding the read was a deliberate way to expose the race. Storage speed on the recording device remains unknown. The lock expiry offers one explanation for the mid-switch footer change. The clip shows no second keypress.

**Correctness fix.** While an actual answer continuation owns the jump, keep an explicit scoped hold through verified placement. Distinguish abandoned captures, which should still expire as tested at `scripts/test-navigation-review-advance.cjs:635–665`. The successor picker test immediately following it supplies a precedent. Bind ownership to the gesture and destination. Check for supersession, day change, lost focus or unload across awaits. Release only the owner's hold on success, refusal, cancellation, failure and bounded timeout. Invalidate late callbacks so they cannot steal focus. Surface a failed placement without claiming a successful landing. Retain the post-write guard and PRE crossing rules. Test a deliberately slow save, target read, open and deferred cursor separately, including a second answer during each hold. Verify a single write, jump, history entry and notice, then a usable next gesture. Simply increasing the three-second constant leaves the race.

**Protect data.** If tracing shows target reads matter, consider resolving an unopened target from the guard's fresh snapshot immediately before opening, with an explicit validation failure path and a single stale replan. A cached read can already be cheap. Keep live-buffer precedence, ambiguous splits, active-leaf reuse, save/cancel/verify, both clobber checks and Vim jump origin. Preserve the failure behavior covered by `scripts/test-navigation-leaf-switch-guard.cjs`. The [Obsidian Vault guide](https://docs.obsidian.md/Plugins/Vault) explains the cached and direct read distinction. Never substitute a cache hit for disk verification.

## How to establish the dominant cause and verify the fix

Extend the existing scratch-only profiler in `bob-plugins`. `scripts/obsidian-perf.cjs:1782–1798,1926–1930` measures three real `]s` presses together and a separate quick-switcher operation. `scripts/obsidian-quick-roll-e2e.cjs:642–703` covers a roll and lock behavior with a controlled clock and programmatic initial landing. Neither gives a real-clock, per-answer, cross-file breakdown. `docs/develop/profiler.md:126–205,310–349` already documents multi-second walk samples and substantial run-to-run drift. Use a matched baseline and candidate on one frozen input. The historical numbers cannot attribute this clip.

| Matched operation | What the comparison isolates |
| --- | --- |
| Quick-switcher between two unchanged notes, then dirty source and repeat | Generic open/render costs, save and cache effects |
| Single real `]s` within one note, to an existing leaf, to an unopened file | Queue selection, activation and guarded replacement |
| Real Alt+P on an eligible landed tickler, same three destinations | Extra work from roll, regroup, cache invalidation and auto-advance |
| Same edit without a resolving walk, plus a non-editing open | Edit-only and open-only controls |
| One pane versus several, plain notes versus cards, quiet versus recently started | Editor fan-out, card rendering, unfinished indexing and background activity |

Use a deterministic fixture with 15 due entries including nine ticklers, representative task volume, a P1 five-day roll, and similar note sizes to the clip. Import the minimum roll configuration from the synthetic quick-roll fixture. Verify that the desired row and queue position are real before each trial. Reset outside timing and wait for settled caches. Keep the existing all-enabled and ablation controls. Use third-party-only for ordinary switches, since Bob gestures are unavailable there. Add one-variable trials with a held-footer shortcut and combined card dispatches independently. Test on the affected platform with a disposable copy if the Linux harness cannot reproduce the delay. Preserve the sandbox, private config and read-only source. Publish only aggregate timings and opaque sample IDs.

1. Start the timer **before** key dispatch. Record renderer handler entry, commit start/end, first painted source change, each zero-delay timer enqueue/run, identity resolution, queue reads, plan selection and retry. Mark cache-update generations and every unbounded drain with caller, dirty groups and time.
2. Separate live-buffer collection, cached read, save, disk reads, existing-leaf activation, `openFile` entry/return, workspace events, cursor placement, first painted focused target, correct footer and next accepted input. Pair animation-frame observations with expected file, task identity, cursor and focus. Exclude reset. Record the intentional settle window separately.
3. Overlay per-stage Long Tasks, event-loop delay, renderer CPU stacks, card dispatch counts, READY and relation publishes. A long await with a responsive renderer points toward I/O or host waiting. Long callback gaps with CPU samples point toward main-thread work. Attribute inclusive timings only once. For heavy `openFile` intervals compare identical ordinary switches, then isolate the top plugin or layout work in scratch. For pre-plan gaps isolate callback starvation and foreground queue drains.
4. Report first use separately, then warm median, p95, worst case and failures for each route. Keep the existing matched matrix and add at least 30 repetitions of the problematic route. Proposed targets for agreement are warm p95 under 500 ms from visible answer to a painted, focused destination and under 250 ms for a clean single jump, with no unexplained multi-second tail. Track input-to-answer and time-to-next-accepted-key as well so shifting latency between phases cannot pass. Require repeatable improvement with stable ordinary navigation and zero mislandings or lost edits.

Use the linked repository's build and check workflow, including the review advance, gesture, quick-roll, leaf guard, freshness slicing and card refresh tests. Implement in source fragments and rebuild generated bundles. Compare candidate builds in the scratch profiler before deployment. No vault edits, plugin deployment, or implementation changes were made in this investigation.

## Behavior to preserve

- `decisions:answering-advances-the-walk`, `decisions:alt-n-answers-from-due-rows`, `decisions:ctrl-enter-leaves-pre` and `decisions:successor-jump-parks-the-walk` govern deliberate answers, special entry points and stops. Keep exactly one advance on a qualifying answer, no passive cache-driven jump, and existing no-op, escape, cancellation and manual stay behavior.
- `decisions:review-walk-is-tiered`, `decisions:recurring-occurrences-walk-when-due`, `decisions:gmail-tasks-walk-in-their-own-group` and `decisions:review-walks-in-its-own-group` govern ordering and membership. Preserve handled identities across regrouping and stale cache delivery. For consistent tier counters derive notice ranks from the same filtered membership as the global rank, with regression tests for wrap and tier boundaries. Avoid waiting for a refresh just to update a label.
- `decisions:review-attention-follows-the-walk` and `decisions:task-move-never-advances-the-walk` constrain repaint and navigation changes. Keep attention tied to the walk, preserve move and pin behavior and test Vim return to the actual answered task after regrouping.

## Reproducing the footer measurement

Save this standalone CommonJS probe in scratch and run it with Node from the pinned `bob-plugins` root. The hermetic harness supplies the plugin and fake app. It isolates the held-paint branch with an empty answer-ref list, ready caches and no real CodeMirror or DOM. The previous lane result is injected only for the first call of each trial. Compare the counts and call paths before interpreting machine-dependent wall times.

```js
const { LedgerToolsPlugin, makeFreshnessApp, makeFreshnessTask, makeStatusEl } = require(
  process.cwd() + "/scripts/ledger-tools-harness.cjs",
)
const n = Number(process.argv[2] || 7000),
  k = Number(process.argv[3] || 700),
  open = Number(process.argv[4] || 685)
const app = makeFreshnessApp()
const p = new LedgerToolsPlugin(app, {})
let rows = Array.from({ length: n }, (_, i) => {
  let x = i >= open
  return makeFreshnessTask({
    path: "n" + Math.floor((i * k) / n) + ".md",
    lineNumber: i % Math.ceil(n / k),
    description: "task " + i,
    originalMarkdown:
      "- [" +
      (x ? "x" : " ") +
      "] #task task " +
      i +
      (i < 15 || x ? "" : " [fresh:: 2026-12-26]") +
      " ^row-" +
      i,
    blockLink: " ^row-" + i,
    status: x
      ? { type: "DONE", name: "Done", symbol: "x" }
      : { type: "TODO", name: "Todo", symbol: " " },
    isBlocked: () => false,
    done: x,
  })
})
app.plugins.plugins["obsidian-tasks-plugin"].getTasks = () => rows
p.freshnessTodayText = p.todayLocalDate = () => "2026-12-26"
p.isTodayCacheReady = () => true
p.reviewLaneHasSettled = true
p.freshnessSliceSetTimeout = () => 123
p.freshnessSliceClearTimeout = () => {}
p.scheduleFreshnessFooterContext = () => {
  hold++
}
p.freshnessSliceMeasure = true
p.freshnessStatusEl = makeStatusEl()
p.agentWalkLast = { available: false }
p.freshnessFooterLastView = { visible: true }
p.dependencyNavApi = () => ({
  walkMode: { version: 1, current: () => "s" },
  reviewWalk: { version: 3, answers: () => ({ refs: [], inFlight: true }) },
})
let hold = 0,
  stats = {}
for (const name of [
  "freshnessMemoDrainToCurrent",
  "freshnessMemoAdvanceJob",
  "apiLaneWalkQueue",
  "freshnessMemoAssemble",
]) {
  const orig = p[name]
  p[name] = function (...args) {
    const t = performance.now()
    const z = orig.apply(this, args)
    stats[name] = (stats[name] || 0) + performance.now() - t
    if (name === "freshnessMemoAdvanceJob")
      Object.assign(stats, {
        notes: z.signIndex,
        dirty: z.dirtyPaths.length,
        full: z.unrepresentable,
        sign: z.timings?.signMs,
        eval: z.timings?.evalMs,
      })
    if (name === "apiLaneWalkQueue") stats.lane = z.reason || z.entries.length
    return z
  }
}
function clock(label, f) {
  stats = {}
  hold = 0
  const t = performance.now()
  let v = f()
  console.log(
    label,
    JSON.stringify(
      { ms: performance.now() - t, ...stats, queue: p.freshnessMemo?.queue.length, hold },
      (k, x) => (typeof x === "number" ? +x.toFixed(2) : x),
    ),
  )
  return v
}
const ctx = () => p.updateFreshnessStatusBar({ contextOnly: true })
clock("cold", () => p.apiFreshnessQueue())
clock("firstCtx", ctx)
clock("warm", ctx)

for (let i = 0; i < 10; i++) {
  rows = rows.slice()
  rows[i] = { ...rows[i], originalMarkdown: rows[i].originalMarkdown + " more" }
  p.freshnessTasksGen = (p.freshnessTasksGen || 0) + 1
  p.freshnessRequestBackgroundMemo()
  const orig = p.laneWalkApi
  const old = p.laneWalkMemo.result
  p.laneWalkApi = () => ({ version: 2, queue: () => old })
  clock("ctxReuse", ctx)
  p.laneWalkApi = orig
  clock("ctxCurrent", ctx)
  clock("ctxWarm", ctx)
}
process.exit()
```
