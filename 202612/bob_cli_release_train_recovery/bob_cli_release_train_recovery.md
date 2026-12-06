# bob-cli's release train: why it stalled, and what got v0.7.0 out

> **Research question:** bob-cli's daily release train shipped nothing for two weeks
> after v0.6.0. Why did it stall, what fixed it, and what still needs fixing? This
> report closes the epic plan `plan:202612/ship_bob_cli_release_train.md` (bead
> `bob-cli-us`). Every figure is drawn from committed GitHub Actions data in
> [`data/`](data/).

![Infographic: bob-cli's release train, unstuck. v0.7.0 shipped on Dec 6, 2026 on the first dispatch and merged back over one raced commit. Four causes of the stall: master stayed red (40 of 64 release runs failed CI on the exact SHA), the push race (7 green runs lost the fast-forward push), the schedule fires late (median 8.2 hours), and infrastructure (11 runs lost to runners or deadlines). It lists the four fix commits, a before-and-after sketch of the race, how the release was verified, and six follow-ups](bob_cli_release_train_recovery_infographic.png)

## TL;DR

- **What shipped.** `bob-obsidian` **v0.7.0** shipped on **2026-12-06**. The release
  started with a manual dispatch at 16:23 UTC, and the GitHub Release was published at
  17:24 UTC. It shipped on the first dispatch, with no reruns. The tag `v0.7.0` points
  at the bump commit `ce758da7`. That commit's parent is the CI-tested SHA `73676be1`.
  The release notes have 294 entries: 184 added, 75 fixed, 27 breaking, and 8
  performance. They cover the 481 commits that landed since v0.6.0.
- **Why it stalled.** From v0.6.0 (Nov 22) to the v0.7.0 dispatch, 24 scheduled
  runs shipped nothing:
  - 20 failed full CI on the exact SHA;
  - 3 never got a runner;
  - 1 passed CI and then lost the fast-forward push race.

  Four causes worked together; [each is measured below](#why-it-stalled-four-causes):
  1. Master stayed red. No master push run was green for 11 straight days.
  2. The bump push raced every other landing. Seven green runs lost it.
  3. GitHub created the scheduled runs at least 8.2 hours late (median). That put
     them in master's busiest landing hours.
  4. macOS runners were scarce, and the job deadline was too short.
- **What fixed it.**
  - Two macOS root-cause fixes: a fake clock for the lock-wait test (`ba961817`) and
    "never enable Git fsmonitor" (`f0e1dbca`). The second was a real product bug: on
    the Mac, deleting a note bob had created was never synced.
  - A pandoc fixture landed the day before (`29654ba9`).
  - **Merge-back** (`14d02c19`): the train now tags the bump on the tested SHA, then
    merges it into whatever master has become.

  v0.7.0 needed merge-back at once. A commit landed 19 seconds after dispatch, and
  under the old fast-forward rule the release would have been lost.
- **What remains.** Master still accepts landings while it is red. Runner-acquisition
  failures still need a manual rerun. Phase notes also list four smaller
  [follow-ups](#what-remains).

## How the train is meant to work

The rules live in `decisions:bob-cli-releases-ride-a-daily-train`:

- bob-cli ships only through the release train.
- It ships at most once per New York day.
- It ships only after full CI passes on the exact SHA.
- There is no release PR, and release-plz owns the version and the changelog.

`.github/workflows/release.yml` carries the rules out in one serialized run:

1. **plan** resolves the SHA and runs the daily guard (`tools/release/train_guard.py`).
2. **ci** runs the reusable `ci.yml` with `full: true` on that exact SHA. Its four
   jobs are lint, Ubuntu tests (with pandoc, poppler, and TeX), macOS lint plus
   tests, and package.
3. **release** runs `release-plz update`, commits the bump B, integrates B into
   master, and tags B with `release-plz release`.
4. **binaries** builds the Linux and macOS archives from the tag.

The trigger is a schedule at 08:17 and 10:47 UTC (03:17 and 05:47 New York in
winter). The slots were chosen for New York's quiet hours. The second slot is a retry,
and the guard turns it into a no-op after a release.

Until Dec 6, step 3 could only fast-forward:
`git push origin HEAD:refs/heads/master`. If any commit had landed while CI ran, the
push was rejected, nothing was tagged, and the day was lost.

## Why it stalled: four causes

### The ledger

![Ledger of all 64 release.yml runs from Nov 5 to Dec 6. One column per New York day, squares in run order, colored by outcome. Three runs shipped: v0.5.0 on Nov 7, v0.6.0 on Nov 22 and v0.7.0 on Dec 6. Forty were CI red, eleven were infrastructure failures, seven lost the bump push race, and three were guard skips or a dry run. A bracket marks the 24 scheduled runs between v0.6.0 and the v0.7.0 dispatch, none of which shipped](figures/fig1_release_ledger.png)

*Figure 1 ([SVG](figures/fig1_release_ledger.svg); table:
[`data/derived/release_ledger.csv`](data/derived/release_ledger.csv)). **Which runs
shipped, and what stopped the rest?** Three of 64 runs shipped. Most of the rest
failed CI on the exact SHA. In the letters, M (macOS) appears in 35 of the 40 red
runs. Push rejections cluster on Nov 19–24, when CI was briefly green.*

| Outcome, Nov 5 – Dec 6                  | Runs | Between v0.6.0 and the v0.7.0 dispatch (scheduled) |
| --------------------------------------- | ---: | -------------------------------------------------: |
| Shipped                                 |    3 |                                                  0 |
| CI red on the exact SHA                 |   40 |                                                 20 |
| Runner never acquired                   |    6 |                                                  3 |
| Job timed out (45-minute deadline)      |    5 |                                                  0 |
| Bump push rejected (master moved)       |    7 |                                                  1 |
| Guard skip or green dry run (by design) |    3 |                                                  0 |
| **Total**                               |   64 |                                                 24 |

### Cause 1: master stayed red, and push CI rarely gave a verdict

Many agents land directly on master. Push CI cancels a run when a newer push starts
one, so most commits never get a verdict. Since v0.6.0 shipped, 484 pushes reached
master:

- 272 push runs (56%) were cancelled before finishing;
- 201 were red;
- 10 were green;
- 1 was still running at the data cutoff.

All nine green runs before the fix came on Nov 22–24. From **Nov 25 through Dec 5,
no New York day had a single green push run.** The next green run came on Dec 6
(`e2e9705a`, 16:23 UTC).

![Stacked columns of master push CI outcomes per New York day from Nov 22 to Dec 6. Green runs appear only on Nov 22, Nov 24 and Dec 6; a bracket marks 11 days in a row, Nov 25 to Dec 5, without one green push run. Cancelled runs are the largest share on most days](figures/fig2_master_push_ci_daily.png)

*Figure 2 ([SVG](figures/fig2_master_push_ci_daily.svg); table:
[`push_ci_daily.csv`](data/derived/push_ci_daily.csv)). **Was master ever green
between releases?** On Nov 22–24, yes. After that, no push run was green for 11
straight days. Gray columns are the commits that never got a verdict.*

> **Correction to the plan's snapshot.** At planning time, the plan counted "170
> failed, 228 cancelled, **0 green**" since v0.6.0. The complete export, paged by
> week to get past GitHub's 1,000-run listing cap, finds 9 green runs after v0.6.0.
> All 9 came on Nov 22–24. The zero holds from Nov 25 on.

The failures did not repeat; they rotated. Figure 3 counts, for each day, the release
gates and master push runs in which each test module or lint step failed:

- The meet_route tests failed in 161 runs from Nov 24 to Dec 5. Those runners had no
  pandoc.
- clippy failed in 158 runs, in lint and in macOS-only lint.
- Other modules broke for a few days each and were then fixed.
- The two macOS defects that green-master fixed, `native::ob` and `albums_sync`,
  appear at the far right.

![Heatmap of failing test modules, lint steps and infrastructure failures by New York day from Nov 5 to Dec 6. create::meet_route is dark from Nov 24 to Dec 5; clippy recurs across the month; albums tests cluster around Nov 11 to 17; native::ob and albums_sync appear only on macOS at the end; runner-never-acquired failures recur throughout](figures/fig3_failing_nodes_heatmap.png)

*Figure 3 ([SVG](figures/fig3_failing_nodes_heatmap.svg); table:
[`failing_groups_daily.csv`](data/derived/failing_groups_daily.csv)). **What broke,
and when?** Something different broke almost every day. The train needs every node
green on one SHA, so rotating breakage alone is enough to block it.*

### Cause 2: the bump push raced every other landing

Seven runs passed the whole gate and then lost the fast-forward push:

- Nov 8;
- Nov 19;
- Nov 20, twice;
- Nov 21, twice;
- Nov 24.

Each time, master had gained one or two commits during the gate. Those gates took
22–45 minutes. By December, the macOS job had grown, and the gate took about 60
minutes.

Figure 5 shows the chance that master stays untouched for a gate of length *w*:

- **From any moment** (Nov 5 – Dec 6, 1,067 pushes, median gap 22.5 minutes),
  master stays quiet for 60 minutes 34% of the time. For 75 minutes, it is 29%. This
  matches the plan's estimate, which was made from committer timestamps.
- **From the moments the train actually started**, the odds are much worse: 16% for
  a 60-minute gate and 11% for a 75-minute gate. Cause 3 explains why.

![Line chart of the probability that master stays quiet for a CI gate of w minutes, from 0 to 180 minutes. The any-moment curve falls to 34% at 60 minutes; the curve measured at the train's 64 real start times falls to 16% at 60 minutes. A shaded band marks measured green gate durations of 13 to 60 minutes, and seven triangles mark rejected bump pushes at gates of 22 to 45 minutes](figures/fig5_race_odds.png)

*Figure 5 ([SVG](figures/fig5_race_odds.svg); table:
[`race_odds.csv`](data/derived/race_odds.csv)). **How likely is a green gate to keep
its push?** With today's 60-minute gate, a scheduled run keeps it about one time in
six. Every observed rejection falls inside the measured gate band.*

Two measures are plotted:

- The any-moment curve is the share of time *t* with no push in (*t*, *t* + *w*].
- The train-start curve is the share of the 64 runs whose plan job saw no push for at
  least *w* minutes.

### Cause 3: GitHub fires the schedule hours late, into the busiest hours

The 08:17 and 10:47 UTC slots fall in master's quietest hours: 0.6–0.7 pushes per day
in those hours, against 2.4 per day at 17:00 UTC. But GitHub created the runs late:

- a median of **at least 8.2 hours** late;
- at most **19 hours** late;
- **more than 6 hours late for 92%** of the 61 scheduled runs.

55 of those 61 runs (90%) started between 15:00 and 22:59 UTC, master's busiest
landing hours. So the schedule cost the train its quiet window, and this is why the
train-start curve in Figure 5 sits so far below the any-moment curve.

![Dumbbell chart of every scheduled release.yml run, two rows per day. Each row runs from the cron slot (08:17 or 10:47 UTC) to the time GitHub created the run, mostly 15:00 to 21:00 UTC. A bar chart above shows master pushes per UTC hour, low around the slots and highest from 15:00 to 23:00 UTC. Median delay 8.2 hours, max 19.0 hours](figures/fig4_schedule_delay.png)

*Figure 4 ([SVG](figures/fig4_schedule_delay.svg); table:
[`schedule_delay.csv`](data/derived/schedule_delay.csv)). **When does a scheduled run
actually start?** Usually 6–11 hours after its slot (50 of 61 runs), in the hours
when master is busiest. GitHub does not record which cron entry fired a run. Runs are therefore
matched to slots in order with the least total delay, so every delay is a lower
bound.*

### Cause 4: macOS runner capacity and the job deadline

Eleven runs failed with no code fault:

- **6 never got a runner.** Four carry the annotation "The job was not acquired by
  Runner of type hosted even after multiple attempts", two of them on Dec 4. The
  other two waited without starting a step until the 45-minute deadline cancelled
  them.
- **5 macOS test jobs hit the 45-minute deadline.** These stopped after Nov 18, when
  `bb864f88` raised the macOS deadline to 90 minutes and `b73f4aad` cut the macOS
  debug info.

Runner capacity is outside our control. The right response is
`gh run rerun <run> --failed`, which keeps the planned SHA. A code change does not
help.

## What we fixed, and why

### Root causes and fix commits

| Commit                                 | What it fixed                                                                                                                                                                                                                                                                                                                                                                                                                                                                       | Evidence                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| -------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ba961817` test(ob)                    | `native::ob` lock-wait diagnostics (filed as `sase-1wm`). On loaded macOS runners, real `thread::sleep` overshoots, so the test counted 3 probes instead of 4 inside its 325 ms budget. The test now runs through `acquire_lock_waiting_with_clock` with a fake clock, while the lock contention stays real.                                                                                                                                                                        | Loop of 30 on macOS, before and after: 28 of 30 failed ([47651615560](https://github.com/bobs-org/bob-cli/actions/runs/47651615560)); 30 of 30 passed ([47655809142](https://github.com/bobs-org/bob-cli/actions/runs/47655809142)).                                                                                                                                                                                                                                             |
| `f0e1dbca` fix(vault-sync)             | `albums_sync` deletion test (filed as `sase-1wn`). **A real product bug.** bob installs notes with `hard_link` plus `unlink`, and vault sync had turned on `core.fsmonitor` on macOS. macOS FSEvents never reports deleting a file that was once hard-linked, so Git never saw the deletion. On the Mac, deleting a note bob had created was never synced. Vault sync now never enables fsmonitor, and it resets a value an earlier bob set.                                       | Trace run [47657959537](https://github.com/bobs-org/bob-cli/actions/runs/47657959537). Plain-git replay [47659659070](https://github.com/bobs-org/bob-cli/actions/runs/47659659070): the deletion was missed 20 of 20 times. Proof run [47661897652](https://github.com/bobs-org/bob-cli/actions/runs/47661897652): 0 failures in 90.                                                                                                                                            |
| `29654ba9` test(highlights)            | The 15 meet_route tests needed pandoc and xelatex. The fixture now supplies stubs, so the tests run on any runner. A prior agent landed this on Dec 5 (bead `bob-cli-sy`).                                                                                                                                                                                                                                                                                                          | The most-failed module disappears from Figure 3 on Dec 6.                                                                                                                                                                                                                                                                                                                                                                                                                        |
| `14d02c19` feat(release)               | The push race: merge-back (next section).                                                                                                                                                                                                                                                                                                                                                                                                                                           | 11 unit tests in `tools/release/test_integrate_bump.py`; a rehearsal with the pinned release-plz; and the v0.7.0 release itself.                                                                                                                                                                                                                                                                                                                                                 |

Both macOS "flakes" turned out to be near-deterministic on macOS runners. Neither was
fixed by hiding the test: no `#[ignore]`, no platform gate, and no wider timeout.

Acceptance came from release dry run
[47666049423](https://github.com/bobs-org/bob-cli/actions/runs/47666049423) on
`f0e1dbca`. It was green on lint, package, full Ubuntu, and macOS. Its guard said GO,
and its preview named `bob-obsidian` 0.6.0 → 0.7.0.

### The merge-back design

`decisions:release-bumps-merge-back` (accepted Dec 6) changes only the push step:

- Tag B, the exact CI-tested content plus release-plz's version and changelog edits.
- Integrate B into whatever master has become. If master has not moved, fast-forward.
  Otherwise, create a merge M whose first parent is the moved tip and whose second
  parent is B.
- On a conflict, rewritten history, or 5 exhausted attempts, fail closed. Nothing is
  tagged.

The new record retires only the fast-forward-only *Cost* of
`decisions:bob-cli-releases-ride-a-daily-train`. Every rule of the train still holds.

```mermaid
---
title: "Before: a raced push rejects the version bump (Nov 24)"
accTitle: "Fast-forward-only release on Nov 24, 2026"
accDescr: "The train planned 2b3817fe and ran a 42-minute CI gate. Commit 69e5fcb9 landed on master during the gate, so the release job's fast-forward push of the version bump was rejected and nothing was tagged."
config:
  gitGraph:
    mainBranchName: "master"
    showCommitLabel: true
    rotateCommitLabel: false
---
gitGraph TB:
  commit id: "2b3817fe planned SHA S"
  branch release
  checkout master
  commit id: "69e5fcb9 lands mid-gate"
  checkout release
  commit id: "bump B: push rejected" type: REVERSE
```

```mermaid
---
title: "After: the bump is tagged, then merged back (Dec 6)"
accTitle: "Merge-back release of v0.7.0 on Dec 6, 2026"
accDescr: "The train planned 73676be1 and ran the full CI gate. Commit e2e9705a landed on master 19 seconds after dispatch. The release job committed the version bump ce758da7 on the planned SHA, tagged it v0.7.0, and merged it into master as 3d82320a."
config:
  gitGraph:
    mainBranchName: "master"
    showCommitLabel: true
    rotateCommitLabel: false
---
gitGraph TB:
  commit id: "73676be1 planned SHA S"
  branch release
  checkout master
  commit id: "e2e9705a lands mid-gate"
  checkout release
  commit id: "ce758da7 bump B" tag: "v0.7.0"
  checkout master
  merge release id: "3d82320a merge-back M"
  commit id: "55c2f49f next landing"
```

*Figure 6 (Mermaid CLI 12.0.0; rendered:
[before](figures/fig6a_before_fast_forward.png), 518×238 px, fit 100%;
[after](figures/fig6b_after_merge_back.png), 495×338 px, fit 100%). **What changes
when master moves during the gate?** Before, the raced commit `69e5fcb9` made the
bump push fail, and nothing shipped. After, the bump `ce758da7` sits on the tested SHA
and is tagged `v0.7.0`. The merge `3d82320a` then carries it into master over the
raced `e2e9705a`. The tag never points at M, because M contains untested commits.*

**Why merge-back is safe with release-plz.** The pinned release-plz 0.3.173 source
was checked at tag `release-plz-v0.3.173`:

- `crates/release_plz_core/src/command/update/updater.rs`, `get_package_diff`: takes
  its release boundaries from the tag commit. It skips the tag commit and all of its
  ancestors, and follows every merge lineage. So a commit that raced in on the other
  side of M appears in the *next* changelog exactly once.
- `crates/release_plz_core/src/command/release.rs`, `create_git_tag_and_release`:
  tags `current_commit_hash()` through the GitHub API, on a path that supports a
  detached HEAD.

A scratch-repo rehearsal with the pinned binary confirmed the walk (bead
`bob-cli-us.2`, note 1). The update after the merge listed exactly the two raced
commits plus one new commit. Nothing from before the tag appeared, and there were no
duplicates.

**Alternatives rejected:**

- **Force the push.** This would erase raced commits from master, and force-pushing
  is ruled out.
- **Re-gate on the moved master.** Rebasing B and rerunning CI buys another
  60-minute window at the same 16–34% odds (Figure 5). Every retry costs another
  macOS hour, and the expected number of retries is several.
- **Freeze master during the gate.** This would need every SASE land agent to honor
  a lock. And because the schedule fires 2–19 hours late (Figure 4), the freeze would
  start at an unpredictable time.
- **More slots.** Each extra slot still meets the same odds in busy hours. GitHub's
  delays make a slot a request, not a time.
- **Ship by hand in quiet windows** (the planner's `ff_only` option). This leaves the
  race in place and needs a person to time each release. The reviewer chose
  merge-back.

**Costs.**

- Master gains an occasional bot merge commit. The first one is `3d82320a`.
- A raced commit that touches `Cargo.toml`, `Cargo.lock`, or `CHANGELOG.md` can still
  conflict. That drops the day, but safely.

## The release itself

![Job graph of release run 47672725238: plan in 13 seconds starts package (3 min 12 s), lint (8 min 2 s), Ubuntu tests (14 min 49 s) and macOS tests (59 min 33 s, the critical path); release (1 min 33 s) waits for all four, merges the bump back over one raced commit, tags v0.7.0 and publishes the Release; Linux binaries (8 min 34 s) and macOS binaries (18 min 39 s) build from the tag](figures/fig7_shipping_run.png)

*Figure 7 ([SVG](figures/fig7_shipping_run.svg); Mermaid CLI 12.0.0, 666×660 px, fit
98%; table: [`shipping_run_jobs.csv`](data/derived/shipping_run_jobs.csv)). **Where
did the v0.7.0 run spend its time?** Mostly in macOS tests: 59 of the 61 minutes
from dispatch to GitHub Release. The release job itself took 93 seconds, and its
integration step took 3 seconds.*

- **Run.**
  [47672725238](https://github.com/bobs-org/bob-cli/actions/runs/47672725238) was a
  `workflow_dispatch` with no inputs: the train's own manual trigger, with the same
  guard and gate.
  - Dispatch: 16:23:19 UTC.
  - GitHub Release published: 17:24:45 UTC (1 h 01 min).
  - Run complete: 17:43:30 UTC (1 h 20 min).
- **Integration.** The log reads `mode=merge`, `raced_commits=1`, first attempt. The
  raced commit was `e2e9705a`, "feat(projects)!: cancel a project's open work with it".
  It landed 19 seconds after dispatch and touched only `src/` and `tests/`, so there
  was no conflict. Under the old rule this release would have been lost.
- **Version and notes.**
  - `bob-obsidian` went from 0.6.0 to 0.7.0.
  - `bob-obsidian-assets` stayed at 0.1.0, because no commit matched its
    `release_commits` pattern.
  - The CHANGELOG `[0.7.0]` section has 184 Added, 75 Fixed, 27 Breaking, and 8
    Performance entries.
  - The GitHub Release body matches that section byte for byte after blank lines are
    trimmed.
- **Verification** (bead `bob-cli-us.3`, note 3):
  - The tag `v0.7.0` → `ce758da7`, whose parent is exactly the CI-tested `73676be1`.
  - That diff touches only the `Cargo.toml` version, the `Cargo.lock` package line,
    and `CHANGELOG.md`.
  - `git merge-base --is-ancestor v0.7.0 origin/master` passes.
  - Both archives are attached. In a fresh temporary directory, the Linux archive's
    `./bob --version` prints `bob 0.7.0`, and `./bob --help` exits 0.
  - `train_guard.py --explain` reports "skip: already released 2026-12-06".
  - The scheduled run at 17:07 UTC that day was a guard skip. It is the gray G in
    Figure 1.

## What remains

These are the `PROPOSED FOLLOW-UP:` notes from the phase beads, plus the plan's
candidates, ranked by how much each would have prevented this stall. The epic's land
agent turns them into task beads.

1. **Stop landing on a red master, and watch exact-SHA CI after each land** (plan
   candidate). This is cause 1 at its root. 56% of pushes since v0.6.0 never got a
   verdict, and nothing stopped a landing on top of a red tip.
   bob-mac-capture's lands already watch the exact-SHA run to green.
2. **Auto-retry runner-acquisition failures** (plan candidate). 41 runs across the
   train and push CI had a job that never got a runner (Figure 3). The rerun is
   always the same safe command: `gh run rerun <run> --failed`.
3. **Replace hard-link no-clobber installs with an atomic no-clobber rename**
   (`bob-cli-us.1`, note 3). Use `renamex_np(RENAME_EXCL)` on macOS and
   `renameat2(RENAME_NOREPLACE)` on Linux. Only after that can Git fsmonitor come back
   for the Mac-speed goal (`bob-cli-s9`).
4. **Make `integrate_bump.py` stdout honest under `--dry-run`** (`bob-cli-us.1`,
   note 6). Today a dry-run preview logs "pushed <sha>" for a push that never
   happened.
5. **Drop the doubled prefix in the merge subject** (`bob-cli-us.3`, note 4). Master
   got "chore(release): merge chore(release): v0.7.0 into master".
6. **Fix the stale `install_ui` live PTY transcript test** (`bob-cli-us.2`, note 2).
   It fails on a clean master in `just check-scripts`.

One finding is new in this report: the schedule's lateness (cause 3). With
merge-back, a late run no longer drops the release. But it still meets more raced
commits, and so more chances of a conflict on the release files. Dispatching the train
from a host cron at a quiet hour would restore the window the slots were chosen for.
That trade-off is recorded as a proposed follow-up on `bob-cli-us.4`.

## Method and data

Collection (`data/collect.py`, `gh` CLI) ran on 2026-12-06 with a cutoff of 18:00
UTC. It exported:

- every `release.yml` run since 2026-11-05 (64 runs), with jobs, steps, and runner
  annotations;
- every `ci.yml` push run on master (1,071 runs), with the jobs of every failed run
  (387);
- first-parent master history.

The 930 failed-job logs were parsed into failing nodes, and only the parsed nodes are
committed ([`failed_job_nodes.csv`](data/raw/failed_job_nodes.csv)). `data/derive.py`
builds every table in [`data/derived/`](data/derived/), including
[`stats.json`](data/derived/stats.json), which holds every number this report quotes.
`data/charts.py` draws Figures 1–5. `data/render_diagrams.sh` renders Figures 6–7.
`data/infographic.html` is the infographic. See [`data/README.md`](data/README.md)
for the regeneration steps.

Definitions and limits:

- **Days** are New York calendar days, because the train's guard counts releases per
  New York day.
- **CI red** means a ci job failed with steps.
  - **Runner never acquired** means a job has no steps and a "not acquired" or
    deadline annotation.
  - **Timed out** means a job was cancelled after 44 or more minutes, against that
    era's 45-minute deadline.
- **Failing nodes.** A test row is the test's module path, counted once per run.
  clippy rows count a run once if any gated lint fired. Logs can only show the
  failures they print, so a job that died early under-counts its nodes.
- **Schedule delay** is a lower bound, because of the order-preserving least-delay
  matching (Figure 4). One case shows why: the Dec 2 08:17:14 run matches its own
  slot, 14 seconds late. If it was instead the Dec 1 10:47 slot, it was 21.5 hours
  late.
- **Push times** are push CI run creation times, one per push. Committer timestamps
  give the same curve to within 0.01 at every *w*.

## Sources

- Plan: `plan:202612/ship_bob_cli_release_train.md`. Epic `bob-cli-us`. Phases
  `bob-cli-us.1` (green-master), `bob-cli-us.2` (train-race), `bob-cli-us.3` (ship),
  and `bob-cli-us.4` (this report). The phase bead notes supply the run IDs,
  durations, and verification quoted above.
- Decisions: `decisions:bob-cli-releases-ride-a-daily-train` (marked superseded in
  part) and `decisions:release-bumps-merge-back`. The train's original design is in
  `research:202610/crates_io_daily_release_train/crates_io_daily_release_train.md`.
- bob-cli commits: `ba961817`, `f0e1dbca`, `29654ba9`, `14d02c19`, `bb864f88`,
  `b73f4aad`, `ce758da7` (tag `v0.7.0`), and `3d82320a` (first merge-back).
- Docs updated by the train-race phase: `docs/develop/releases/`
  (how-the-release-train-works, reference, recover-a-failed-release).
- GitHub Actions data for `bobs-org/bob-cli`, Nov 5 – Dec 6, 2026, in
  [`data/raw/`](data/raw/).
