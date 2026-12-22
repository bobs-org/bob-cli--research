# Mac CI agents sit for hours because the runner queue is stampeded

Researcher: `grk`. Independent swarm report. Do not treat this as the synthesis.

- **Question:** Why do agents that touch Bob Mac Capture stay out for many hours (Bryan's note: CI should not take 12 hours to go green), and what makes them finish sooner without dropping the macOS gate?
- **Vault task:** `bob.md#^mac-ci-waiting-agents`, bead `bob-cli-13a`. Screenshot `image-1.png` (attachment sha256 `2b39e8a3…a2987`) shows the Agents panel with several `bob-cli` rows in `WATCHING CI` for many hours.
- **Evidence window:** 2026-12-21 21:05 UTC through 2026-12-22 17:35 UTC. GitHub Actions on `bobs-org/bob-mac-capture` (80 newest runs) and `bobs-org/bob-cli` (`macos.yml`, Mac build). SASE monitors for `Scripts/macos-ci-check` (220 historical, 3 still running at sample time). Gate source `Scripts/macos-ci-check`, workflow `.github/workflows/ci.yml`, `.github/ci-gate.json`.
- **Decisions read:** `decisions:mac-capture-is-a-thin-client` (the Mac half is gated by macOS CI because agent hosts have no Swift toolchain; that gate stays). `decisions:mac-bob-comes-from-ci-builds` (bob-cli's Mac binary also comes from a macOS runner, so the same account pool is already shared).
- **Peer reports:** not consulted.

## Bottom line

CI is not a 12-hour test suite. Once a `macos-26` runner is actually acquired, a Bob Mac Capture job finishes in about 12–18 minutes. The 12-hour agent is a queue livelock:

1. Each precommit check asks for **three** `macos-26` jobs, and `ci.yml` has **no concurrency group**. bob-cli's own docs say the account runs **five** macOS jobs at once, shared with bob-mac-capture (`docs/develop/ci.md`, "Measured GitHub job times").
2. Several agents each push a `ci/precommit/*` ref and then poll `gh` until a deadline. On 2026-12-22 that peaked at **8 workflow runs in flight**. Most of the day had five or more.
3. The default gate budget is 90 minutes (`BOB_MACOS_CI_TOTAL_SECONDS=5400`). A run still queued at that mark exits `2`. Agents have answered by raising the budget to **4–6 hours** and pushing **another** snapshot. That adds three more jobs and keeps the pool full.
4. Those long polls share one GitHub user token. The gate then sees `HTTP 403: API rate limit exceeded`, classifies **any** HTTP 403 as "gh is not authenticated", exits `2`, and often **fails to cancel** the run. The branch is deleted anyway. The orphaned run keeps its place in the queue, and the agent starts a new one. One of those abandoned runs later went green (`51065017264`, 204 minutes wall, success) after the agent had already given up.
5. Other phases wait on the landing, not on CI directly. `bob-cli-12d.1.3` sat **4.71 hours** for `bob-cli-11y.land` to land one file. `bob-cli-12d.1.land` has been waiting since 00:08 EST (about 12.5 hours by 17:40 UTC). That is the "12 hours" on the panel: a chain of queued checks, rate-limit aborts, and agents blocked on the chain. It is not one Actions job compiling for 12 hours.

Do not raise the timeout again. That is the move that made today worse. Keep every required test, launch, and install check. Change the shape of the wait:

- At most **one** bob-mac-capture workflow in flight. A busy pool returns in a second with "busy" and does **not** push. Waiters sleep with monitor weight 0 and retry the same command. They do not poll `gh` themselves.
- If a run of **this tree** is already queued or running, follow that run. Never push a second snapshot for it.
- Treat a primary rate-limit 403 as a backoff, not as an auth failure, and do not delete the branch when cancel did not succeed.
- Ask for **two** `macos-26` jobs per run (both test shards in one job, `package` separate), not three. `check` stays on Ubuntu. A red format lint must still not hide the tests.
- Leave `BOB_MACOS_CI_TOTAL_SECONDS` at 5400 and the monitor at the documented `--timeout 95m`. The 90 minutes then cover one run that is actually executing, not a 6-hour poll of a queue the agent itself is lengthening.

A single change on an idle pool is then one runner wait plus about 45 minutes of work. Four different trees run one after another, so the last of them waits a few hours in a weight-0 sleep instead of all four sitting in `WATCHING CI` for 6–12 hours and invalidating each other. Same tree still returns immediately through the existing green-tree reuse. Nothing in `decisions:mac-capture-is-a-thin-client` is waived: a phase still cannot close on an unverified macOS build, and the Mac scratch typecheck stays extra, not a substitute (the Mac has no XCTest).

## What the agents are actually doing

`AGENTS.md` in bob-mac-capture tells agents to run `Scripts/macos-ci-check` before landing Swift and `Scripts/macos-ci-check --landed` after the push, both through `/sase_monitor`, with a timeout longer than 90 minutes (the docs' example is `--timeout 95m`). The gate's own deadlines match that: 90 minutes total, 5 minutes to discover the run, a poll every 10 seconds, at most two reruns when GitHub's annotation says the job was "not acquired by runner of type hosted".

The live commands do not follow that example. At 17:35 UTC three monitors were still `WATCHING CI`:

| Monitor | Since (UTC) | Command | What the log showed |
| --- | --- | --- | --- |
| `yvxrsb` `bob-cli-11y.land` | 14:41 | `BOB_MACOS_CI_TOTAL_SECONDS=21600` (6 h) `Scripts/macos-ci-check`, monitor timeout 23400 s | Still printing `ci.yml: queued` at **9381 s** (2.6 h), then `in_progress`. At 10123 s it still had **3.2 h of budget left**. |
| `gcr9f2` `bob-cli-12v` | 14:35 | `/tmp/bobcap13/verify.sh`, monitor timeout 14400 s | Runs `macos-ci-check` with a 3 h budget **and** a scratch compile on the Mac. Both must pass. |
| `ywe1ff` `bob-cli-12d.1.4` | 16:34 | `BOB_MACOS_CI_TOTAL_SECONDS=21600 … macos-ci-check --landed`, monitor timeout 22200 s | Following the master push. That run's three `macos-26` jobs were still queued with no runner. |

Earlier the same day, the same epics had already burned the shorter budgets while queued:

- `d17b07` (`bob-cli-12d.1.4`, budget 14400 s) logged `ci.yml: queued (7465s elapsed, 6930s left)` and exited `2` after **2.65 h**. The run never left the queue during the retained log.
- `bwcma8` (`bob-cli-11y.land`, budget 14400 s) was still queued at **4630 s**, then hit the rate limit (below) and exited `2` after **1.29 h**.
- `smce4b` (budget 21600 s) was queued at **3323 s**, took the same 403 path, exited `2` after **0.93 h**, and deleted `ci/precommit/3c9c2a2c…`. Run `51065017264` for that snapshot later **succeeded** (wall 204 min). The agent had already moved on.
- `87hrf4` did finish green, in **2.39 h**, with a 4 h budget. The next attempt's reason was that upstream Swift had moved during that wait, so the green tree no longer matched and the epic queued again.

`bob-cli-11y.land` has been in this loop since 02:50 EST: 1.50 h exit `2`, 2.39 h exit `0`, 1.29 h exit `2`, then the 6 h attempt above. `bob-cli-12d.1.3` spent 4.71 h in `WAITED 11y.land` (`swrbv2`, timeout 86400 s) polling until a string landed on `origin/master`. The parent `bob-cli-12d.1.land` has been waiting on its phases since 00:08 EST.

Across all 220 `macos-ci-check` monitors the historical median elapsed time is about **0** (reuse, or a fast red). The 2026-12-22 terminal checks are the break: median **1.30 h**, max **2.65 h**, and the ones still running are aimed at 4–6 h. Exit codes of the 218 finished checks: 50 green, 139 real CI failures (`1`), 17 "could not verify" (`2`). The 12-hour behavior is the new `2`-and-retry loop, not the usual red test.

## The runs themselves are short

Eighty newest `bobs-org/bob-mac-capture` runs, all `push`: **58** `ci/precommit/*`, **22** `master`. Of the 73 completed: 30 success, 36 failure, 7 cancelled. Seven more were still queued or in progress at 17:30 UTC, aged **55–182 minutes**. Peak concurrent workflow runs today: **8**, at 07:54 UTC. About **619 minutes** had at least five runs in flight, **478 minutes** had at least six.

Run-level "queue" averages are the wrong summary (GitHub often sets `startedAt` when the run object is created, so the median queue looks like 0). Job-level times are the real ones.

Completed jobs that named a runner:

| Run | Job | On a runner | Runner time |
| --- | --- | --- | --- |
| `50987190319` | `test (1/2)` | 06:20–06:36 | 15.3 min |
| `50987190319` | `package` | 06:38–06:50 | 11.7 min |
| `51065017264` | `test (1/2)` | 13:19–13:34 | 14.2 min |
| `51065017264` | `test (2/2)` | 13:50–14:07 | 17.2 min |
| `51065017264` | `package` | 16:18–16:30 | 11.9 min |
| `51082451609` | `test (1/2)` | 16:16–16:32 | 15.8 min |
| `51082451609` | `test (2/2)` | 16:57–17:16 | 18.4 min |

`check` on `ubuntu-latest` took well under a minute when it ran. The slow part is the gap **between** those jobs. On `51065017264` the three macOS jobs never overlapped: shard 2 started 16 minutes after shard 1 finished, and `package` started **two hours** after shard 2. Wall clock for that successful run was **204 minutes**, of which about 43 minutes was a runner doing work.

Jobs that never got a runner are cancelled with an empty `runner_name`. Examples from this window:

- Run `50915890395` (2026-12-21): its only job was cancelled at exactly **15.0 minutes**. A cluster of that evening's runs complete in 15.0 minutes with conclusion `failure`. That matches the gate's runner-miss rule (GitHub cancels a hosted job that nobody picks up; the docs say "about 15 minutes").
- Run `50987190319`: shard 2 was created at 10:46, cancelled at 11:33 (**48 minutes**, no runner), after shard 1 and `package` had already passed. Workflow wall **326 minutes**, conclusion `failure`. `check` was skipped.
- Run `51085973195`: `package` cancelled after 53 minutes and `test (2/2)` after 60 minutes, both with no runner; `test (1/2)` finally got a runner at 17:21.
- Master run `51111239483` (the push `ywe1ff` is following, created 16:34): at 17:30 all three `macos-26` jobs were queued and unnamed.
- bob-cli `macos.yml` run `51092541101` (`macos-latest`, not `macos-26`): `unit` and `integration` both cancelled after **~45 minutes with no runner**. The five-runner cap is shared. Capture is not waiting in a private queue.

So a healthy check, if it were the only one, is about **45 minutes** when the two shards and `package` have to take turns on one runner, or about **20 minutes** if three runners are actually free. Today's agents waited several times that because the jobs were waiting for each other and for everyone else's jobs.

## Why the gate turns a full queue into a longer queue

`Scripts/macos-ci-check` does the right thing for a single quiet check. It reuses a green run of the same git tree from the last 24 hours, pushes a throwaway `ci/precommit/<id>` only when it has to, retries a confirmed runner miss at most twice, and stops at 90 minutes. Three behaviors become harmful together once several agents do this at once.

**Every distinct dirty tree pushes.** Reuse only hits when the tree already went green. Agents on different features, or the same feature rebased onto Swift that landed during the wait, each push. `11y.land` did exactly that after its 2.39 h green run: upstream had moved, so the next check was a new tree at the back of the queue. With an hours-long queue, master moves before you can land, so the green result is stale and the cycle restarts. That is the livelock. It goes away only if one check finishes before the next Swift land, which means the pool cannot hold eight runs.

**HTTP 403 is treated as "not logged in".** `classify_gh_error` maps any stderr containing `http 403` to `auth`, and `gh_json` then raises `Unrun("gh is not authenticated…")`. A primary rate limit is also HTTP 403. The retained tails:

```text
macos-ci-check: ci.yml: queued (4630s elapsed, 9766s left)
macos-ci-check: gh is not authenticated for this repository; run gh auth login
macos-ci-check: could not cancel run 51060671461: HTTP 403: API rate limit exceeded for user ID 12310550. …
macos-ci-check: deleted remote branch ci/precommit/5dce6e1c1149e458292beec830039156
```

`smce4b` is the same pattern for run `51065017264`, which later succeeded. `gh` was authenticated the whole time (this investigation listed runs with the same account a few minutes later). The poll interval is 10 seconds, and each loop lists runs and views the run. Three agents doing that for hours, plus the rest of `gh` on the box, cross 5000 requests/hour for user `12310550`. Raising the budget from 90 minutes to 6 hours is what makes the poll long enough to trip the limit. Cleanup then cannot cancel, but still deletes the ref. The run remains in GitHub's queue. The follow-up agent pushes again.

**`--landed` does not attach to an unfinished same-tree run.** It returns immediately when some completed run of the same tree is already green (and says so: the match does not cover the landed commit's bundle stamp). If the only same-tree run is still queued, `reuse_green_tree` fails and the gate follows the master push, which is another three `macos-26` jobs. `ywe1ff` is that second wait. The stamp really does depend on the commit id (`Scripts/build-version`), so master cannot skip the stamp. It does not follow that master must re-run both test shards whenever a precommit of those files already passed.

**There is no workflow concurrency on capture, and bob-cli only half-serializes.** `bob-mac-capture/.github/workflows/ci.yml` has no `concurrency:` key. `bob-cli/.github/workflows/macos.yml` groups direct master pushes together and gives every other run its own group (`github.run_id`), on purpose, so a busy master skips intermediate SHAs but a `ci/**` push does not. Those `ci/unit`, `ci/full`, and `ci/release` runs (including `bob-cli-125.1.4` this morning) each want two `macos-latest` jobs. `mac-build.yml` is already a single group. Capture is the unbounded one: three jobs, every precommit, no group.

## What to change

Keep the verdict the gate already has: exit `0` only when every required step passed, exit `1` on a real failure, exit `2` when the run was not verified. Keep runner-miss retries inside that one run. Keep the Mac scratch typecheck as a best-effort extra. Do not close a phase while the macOS build is unverified.

### 1. One capture run at a time, and do not push into a busy pool

In `Scripts/macos-ci-check`, before `push_snapshot`:

- If a `ci.yml` run of **this tree** is queued or in progress, follow it. Push nothing. This is the existing reuse rule extended to runs that have not finished. `--landed` uses the same follow, so a master wait does not start a second three-job run while the precommit of those files is already in queue.
- If any **other** `ci.yml` run is queued or in progress, exit `2` immediately with a one-line reason (`macOS pool busy`, plus the run URL). Do not push, do not poll, do not cancel the other agent's run.
- On that busy exit, the agent sleeps with `sase monitor start -w 0` (a pure wait, the status pair `WATCHING CI` / `WATCHED CI`) and the follow-up runs the **same** `macos-ci-check` again, without `--fresh` and without a bigger `BOB_MACOS_CI_TOTAL_SECONDS`. Weight 0 matters: today's waiters hold a normal agent slot for hours while they poll.

Add the matching GitHub `concurrency` group on the capture workflow (`cancel-in-progress: false`) so a push that races the check still cannot place three extra jobs. The fast busy-exit is what keeps the 90-minute budget honest: the clock starts when this run is the one running, not while it sits behind eight others. A concurrency queue alone is not enough. The back of that queue would still blow a 90-minute budget, the agent would exit `2`, cancel, and lose its place.

### 2. Two macOS jobs, not three

Put both test shards in one `macos-26` job, sequentially, and leave `package` as the other `macos-26` job. `check` stays on `ubuntu-latest`. Update `.github/ci-gate.json` in the same commit (the gate refuses a drift).

Why not one job: a red Swift-format lint is specified to skip the rest of `package` and **not** the test shards. One job would hide a test result behind a lint failure unless every later step used `if: always()`, which makes the gate's "required step" rules harder to read. Two jobs keep that split and cut one queue ticket. Measured shard plus package time is about 15 + 17 + 12 minutes. On one free runner that is ~45 minutes of work after a single wait, instead of three separate waits that today stretch the same work past three hours.

Do not drop tests, the launch signpost, or the install/reinstall check to buy that time.

### 3. A rate-limit 403 is a backoff

In `classify_gh_error`, match `api rate limit exceeded` (and HTTP 429) **before** the generic `http 403` auth marker. Sleep until the reset, inside the existing deadline, and keep the run. Do not print "run gh auth login" for it.

In cleanup: if cancel did not succeed, do not delete the ref. Print the run id and the cancel command, and exit `2`. The follow-up's job is to re-attach, not to push `ci/precommit/<new id>`.

Raise the default poll from 10 seconds to 30 only while the run is queued. Ten seconds is fine once jobs are `in_progress` and the interesting event is a failure. The rate limit was tripped by queued polls, not by the test logs.

### 4. Stop the agent-side budget inflation

`AGENTS.md` and `docs/develop/ci.md` already say `--timeout 95m` and the 5400-second default. The live overrides (`14400`, `21600`, monitor timeouts `22200` and `23400`, and `12v`'s 10800 inside `verify.sh`) should be treated as a bug in the follow-up prompt, not as a tuning knob. A follow-up that sees exit `2` with `queued` or `rate limit` in the log must not export a larger `BOB_MACOS_CI_TOTAL_SECONDS`. It waits (weight 0) and retries the default command.

Same rule for bob-cli's `scripts/dev/macos-ci-check` if an agent is gating `macos.yml` the same way. Those jobs share the five runners. Capture is the larger leak; bob-cli `ci/**` runs with a per-run concurrency group are the smaller one. Do not "fix" bob-cli by giving every macOS lane its own private runner cap the account does not have.

### What not to do

- Do not skip `macos-ci-check` or close the phase on the Mac scratch typecheck. `decisions:mac-capture-is-a-thin-client` puts the macOS proof on CI because the agent machines have no toolchain, and the Mac's Command Line Tools cannot run XCTest. `verify.sh` already runs that scratch compile beside CI; it does not replace it.
- Do not move the suite onto Bryan's 8 GB Mac. That machine cannot compile `bob`, and it is the wrong place for a required gate. A self-hosted `macos-26` runner is worth revisiting only if a single-flight capture queue still spends most of its time in "not acquired by runner".
- Do not cancel another agent's in-progress run to jump the queue (`cancel-in-progress: true`). That drops a tree that was about to finish and makes its agent push again.
- Do not split `package`'s stamp check off the suite until the two-job shape is in. The stamp is real (`--landed` says so), but it is a minutes-long tail, not the 12-hour problem. After the pool is single-flight, a green precommit makes `--landed` return on the same tree, and the master run only has to confirm the stamp. Doing that split first, while eight precommits are queued, saves nothing.

## How to tell it worked

On a day when more than one mac-capture agent is landing:

- `gh run list --repo bobs-org/bob-mac-capture` shows at most one `ci.yml` run queued or in progress. A second agent's monitor is a weight-0 sleep, not a second `macos-ci-check` with `BOB_MACOS_CI_TOTAL_SECONDS` above 5400.
- A job that got a runner still finishes in the 12–18 minute band above. The workflow wall for a check that started on an idle pool stays under about an hour, not past three.
- A rate-limit response does not log `gh is not authenticated`, does not delete `ci/precommit/*` while cancel failed, and the same run id is the one the follow-up waits on.
- `bob-cli-12d.1.land`'s pattern (a phase blocked for hours on another phase that is itself blocked on a queued macOS run) gets shorter because the dependency finishes, not because anyone stopped waiting for CI.

The screenshot's multi-hour `WATCHING CI` rows should become either a short `WATCHING CI` for the one running check, or a weight-0 wait behind it. A 12-hour row after this change would mean a job was genuinely queued behind a hosted-runner outage, which the gate should then report as exit `2` with the run URL, once, rather than as a stack of new snapshots.
