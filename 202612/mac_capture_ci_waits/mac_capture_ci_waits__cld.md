# Why Bob Mac Capture agents take 12 hours, and how to fix it

Researcher: cld. Task: bead `bob-cli-13a`. Data as of 2026-12-22 17:24 UTC. Times are UTC
unless marked.

## Answer

The agents are not waiting 12 hours for one CI run. They are waiting in line for a Mac,
losing their place, and lining up again.

A Mac Capture run needs about 18 minutes of work in the current layout. Since 06:00 today,
58% of our requests for a hosted arm64 Mac were cancelled without ever getting one. GitHub
says the pool is short of capacity and expects relief over January and February 2027. Three
things on our side turn that shortage into 12-hour agents:

1. **We ask for three Macs per run.** Since the split into parallel jobs, 1 of 19 runs got
   all its Macs on the first try. The old one-job layout managed 10 of 20.
2. **Our gate script throws away its place in line.** Of 13 recent gates that ended without
   a pass and whose logs explain why, 11 never reached a test verdict. The largest cause is
   API quota that the script itself uses up.
3. **Waits compound.** A slow gate gives master time to move. If the new commits touch the
   same files, the agent starts again.

**Recommendation, in order:**

1. Fix the gate script so it never gives up a queue place (small, certain).
2. Try the free Intel Macs, `macos-26-intel`, for the pre-landing gate. If the trial passes,
   move the gate there and keep arm64 testing on master (largest gain, needs a trial).
3. If the trial fails, go back to one Mac job per run.
4. Stop making each agent wait a second time after landing. Give that watch to one shared
   job. This reverses a choice Bryan approved, so it needs his decision.

**Two efforts already overlap this.** Epic `bob-cli-125.1` made the current layout and owns
the gate script; its last phase is still open. `sase-235` is planning a fix for the
`bob-cli-12c.1.2` stall now. Merge this work with theirs before anyone edits the script.

## What the three circled agents were doing

| Agent | CI waits | Time waiting | What happened |
| --- | --- | --- | --- |
| `bob-cli-12c.1` | 6 | 9.8 h, about 70% of its life | Passed twice and still has not landed |
| `bob-cli-129.1` | 9 | 8.8 h, about 65% | One landed change, then a repair that is still gating |
| `bob-cli-125.1` | 12 | 16.5 h across parallel phases | The epic meant to shorten CI waits |

`bob-cli-12c.1.2` shows the whole pattern. All six gates checked the same feature:

| Gate | Result | Minutes |
| --- | --- | --- |
| 1 | API quota ran out, reported as "gh is not authenticated" | 47 |
| 2 | Passed, but the change was gated again on a newer master | 51 |
| 3 | Passed after two missed runners, then master moved again | 129 |
| 4 | Suite outgrew the old 20-minute test limit | 59 |
| 5 | Both test shards passed; `package` missed three runners, then quota ran out | 120 |
| 6 | Both shards passed; `package` still has no Mac | 182 and counting |

In gate 5 every test was green about an hour before the quota ran out. In
[gate 6](https://github.com/bobs-org/bob-mac-capture/actions/runs/51082451609) every test is
green again. Both times the agent was left waiting on a 12-minute packaging job.

## Cause 1: GitHub is short of arm64 Macs

| Period | Mac jobs that ran | Median wait | 90th percentile | Never got a Mac |
| --- | --- | --- | --- | --- |
| 12-19 and 12-20 | 26 | 0.1 min | 0.1 min | 0% |
| 12-21 | 46 | 0.1 min | 10 min | 21% |
| 12-22, 00–06 | 24 | 5 min | 10 min | 17% |
| 12-22, 06–12 | 39 | 25 min | 55 min | 48% |
| 12-22, 12 onward | 33 | 33 min | 63 min | 61% |

Both repos are included. Missed jobs are not in the wait columns. They typically sat for
most of an hour before GitHub cancelled them.

- **GitHub's notice on the cancelled jobs** reads: "Due to capacity constraints, jobs
  targeting macOS arm64 runners may experience longer queue times."
- **GitHub's product manager for Actions** confirmed it on 12-13 in
  [discussion 211885](https://github.com/orgs/community/discussions/211885): more Macs are
  planned for January, and service should return to roughly normal in public repos over
  January and February. The status page shows no incident for it.
- **It is not our own five-job limit.** The Free plan allows
  [five macOS jobs at once](https://docs.github.com/en/actions/reference/limits). Jobs were
  queued for almost all of the last 684 minutes, but we had five running for only 12.

The shortage is uneven. In 20 large public projects, arm64 jobs in the same period mostly
started within seconds. I do not know how GitHub decides who waits.

## Cause 2: Splitting the run made the wait worse

Commit `4a612e40` split one 34-minute job into three parallel jobs of 16, 17 and 12 minutes.
That is right when Macs are free. When about half of requests fail, a run that needs three
Macs almost always loses at least one.

| Layout | First attempts where every job got a Mac | Simulated median to green | Simulated 80th percentile |
| --- | --- | --- | --- |
| One 35-min job | 10 of 20 | 104 min | 191 min |
| Two 24-min jobs | not run | 162 min | 264 min |
| Three jobs (now) | 1 of 19 | 193 min | 301 min |

The simulation draws waits and misses from the 125 real arm64 requests since 06:00 and
retries misses the way the gate does. It assumes draws are independent, so use the ranking
more than the exact minutes. The observed counts are partly confounded, because most
three-job runs came later in the day when Macs were scarcer. Between 06:00 and 12:00, when
both layouts ran, the miss rate per job was the same (47% and 50%). The harm comes from
needing three.

## Cause 3: The gate script gives up its place

I classified all 32 Mac Capture gates started since 18:00 New York time on 12-21, on both
hosts:

| How the gate ended | Gates | Minutes |
| --- | --- | --- |
| API quota ran out, misread as logged out | 6 | 377 |
| Gate's own deadline, spent mostly in the queue | 2 | 180 |
| Two-retry limit used up | 1 | 159 |
| Master moved, so the retry was refused | 1 | 42 |
| Missed runner reported as a CI failure (old script) | 1 | 15 |
| Test failure or test time limit | 2 | 90 |
| Passed | 7 | 558 |
| Still running | 5 | 461 |
| Log did not show a reason | 7 | 290 |

The first five rows cost 12.9 hours and produced no verdict. The defects, all in
`Scripts/macos-ci-check` (kept identical in bob-cli):

- **It exhausts the quota.** One poll makes three API requests, which I confirmed by
  tracing it. At the default 10 seconds that is 1,080 an hour per gate, so five gates exceed
  the account's 5,000.
- **It misreads the result.** `AUTH_MARKERS` contains `http 403`, and it is checked before
  the rate-limit case. The gate exits, deletes its branch, and cannot cancel its run, which
  keeps competing for Macs. Four agents have reported this; it is not fixed.
- **Its deadline counts queue time.** The default is 90 minutes in total. The two green
  three-job runs that phase `bob-cli-125.1.3` measured needed 130 and 133.
- **It cancels on the way out.** The next gate joins the back of the line, even for the same
  files.
- **It reruns green work.** With two or more missed jobs it reruns the whole workflow. Gate 6
  above repeated a green shard this way.

## Cause 4: Slow gates breed more gates

Pushes to master came a median of 68 minutes apart today. A green run took a median of 52
minutes from push to finish, and one in ten took over 140. Agents gate again when new commits touch their
files. They often do: 28 of the 83 commits since 12-16 changed `CapturePanelModel.swift`,
which is 32,212 lines long.

Landing then starts a second wait, because `--landed` must follow the new commit's own run
unless the files match exactly. `bob-cli-129.1.3` spent 154 minutes there after its gate had
passed.

## What to do

### 1. Make the gate keep its place (do first)

Change both copies of the script together:

- Recognise rate limits before login errors. Wait until the reset time in the refused
  response's headers, then carry on. Do not trust `gh api rate_limit`; it disagreed with the
  live headers by over 2,000 requests in my checks.
- Poll with one request, `runs/<id>/jobs`, sending `If-None-Match`. An unchanged reply is a
  `304`, which
  [does not count against the quota](https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api).
  I confirmed that this endpoint returns one. Poll every 60 seconds while queued.
- Use two clocks: a long one for the queue (for example six hours) and a short one that
  starts when a job gets a Mac.
- Retry missed runners until the queue clock ends, not twice. Use `gh run rerun --failed`,
  which phase `bob-cli-125.1.3` saw keep green jobs and pick up the missed ones.
- On giving up, leave the run alive. Let the next gate for the same files adopt it and rerun
  only what is missing.

None of this weakens a check. Every required job must still pass on the exact files.

### 2. Try Intel Macs for the pre-landing gate (largest gain)

`macos-26-intel` is a
[standard runner, free for public repos](https://docs.github.com/en/actions/reference/runners/github-hosted-runners),
with 4 cores and 14 GB against 3 cores and 7 GB on arm64. GitHub's shortage notice names
only arm64.

Evidence that it avoids the queue: I found 19 recent Intel macOS jobs in other public repos.
All got a Mac, and the longest wait was 1.2 minutes. The best comparison is
`circle-platforms/circle`, a project hit by the same shortage: 10 of its 15 arm64 jobs never
got a Mac, while all 3 Intel jobs started in seconds. This is a small sample, and only 3 of
the 19 used the exact `macos-26-intel` label.

**Trial:** push one `ci/**` branch with the three Mac jobs set to `macos-26-intel`. Adopt it
only if:

- five fresh runs pass, and the existing shard check shows the same test list as arm64;
- jobs get a Mac in under 5 minutes, including during the 12:00–18:00 UTC peak;
- a run finishes in about 30 minutes or less, with no new flaky tests.

**If it passes:** gate on Intel before landing. Keep the full arm64 suite on every master
push, grouped so that only the newest waiting push runs, as bob-cli already does. The
documentation images should still come from the arm64 run.

**Risk:** a fault that appears only on arm64 would be found after landing. I judge that
small. The code has no architecture-specific branches, and agents already build the bundle
and type-check the tests on Bryan's arm64 Mac before landing when it is online.

### 3. If the trial fails, return to one arm64 job

Build once, run shard 1 and then shard 2, then package, all on one Mac. Keep a separate
20-minute limit per shard, since the old single limit is what gate 4 above hit. The
simulation puts this at about half the current median. Split again when misses fall below
roughly 10%.

### 4. Watch master once, not once per agent (Bryan's decision)

Today every agent waits for its own landed commit. Instead, let an agent finish when its
gate has passed and it has landed after a conflict-free rebase and the fast local checks.
One scheduled job then follows master's arm64 runs, and files or updates a `ci` bead naming
the commits when one goes red.

This reverses the approved choice in `plan:202612/shorter_ci_waits.md`, which kept
`--landed` even after a clean rebase because a failure might go unwatched. The shared
watcher answers that concern, but a break could sit on master until it reports. Do not relax
the rule before the watcher exists.

## Expected result

| Stage | Typical wait per landed change |
| --- | --- |
| Today | Several gates of 50–180 min, plus a landed wait |
| After step 1 | One gate, still 1–5 h while Macs are short |
| After step 3 (one arm64 job) | One gate, about 1–3 h |
| After step 2 (Intel) | One gate, about 20–30 min if Intel speed is similar |
| After step 4 | No second wait |

These are estimates. The Intel figure depends on the trial, because I have no measurement of
this suite on Intel.

## Options I would not choose

- **More shards.** Each one adds another request that can miss.
- **Moving portable tests to Linux.** `CaptureCore` and `RefsCore` are 3,765 of 7,040 tests
  but only 83 of 1,126 seconds. The app tests take the rest and need a Mac.
- **Another arm64 label.** Reports say `macos-15` draws on the same pool, and Circle's
  misses were on `macos-15`.
- **Paid larger runners.** They need the Team plan and are
  [not free for public repos](https://docs.github.com/en/billing/reference/actions-runner-pricing).
  At $0.102 a minute a run costs about $3.50–4.60. At last week's 34 runs a day that is
  roughly $120–155 a day. Reasonable for one urgent change, not as the default.
- **Bryan's Mac as the runner.** It is an 8 GB M1 laptop that was on battery and under load
  when I checked, has no Xcode, and is offline with the lid shut. Both repos are public, so
  registering a runner would also let outside pull requests target it.
- **Waiting for GitHub.** January is a plan, not a promise, and the script defects would
  remain.

## Limits of this research

- The severe shortage covers about 12 hours of one day. The ranking of fixes holds if it
  eases, but the gains shrink.
- When GitHub reruns part of a workflow it copies finished jobs into the new attempt. I
  removed 36 such copies. Any recount must do the same or it will overstate concurrency and
  understate waits.
- Seven gates had no readable reason and are listed as such.
- I changed no code, started no CI runs, and did not test Intel.

## Method

GitHub Actions job records for all attempts since 12-16 in bob-mac-capture (222 runs) and
bob-cli's macOS workflows (51 runs); SASE monitor records and logs from apollo and athena;
the workflow, gate script and CI docs at `96bdece6`; shard reports from
[run 51065017264](https://github.com/bobs-org/bob-mac-capture/actions/runs/51065017264);
beads `bob-cli-125.1`, its phases, `bob-cli-12c.1.2`, `bob-cli-129.1` and `bob-cli-12d.1.4`;
and recent macOS jobs from 25 other public repositories.
