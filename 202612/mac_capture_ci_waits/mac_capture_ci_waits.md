# Eliminating Multi-Hour `bob-mac-capture` CI Agent Waits Without Weakening Verification

> **Research query:** Why do these agents, and seemingly any agent that works on `bob-mac-capture`, take so long to complete, how should the underlying issue be resolved, and what is the best way to make them finish faster without sacrificing reliability? Waiting for CI to go green might be necessary, but it should not take 12 hours.

![Infographic on why Mac CI takes hours: 33–36 minutes of work on one Mac against 6–14 hours of agent waiting across runs; 93 of 189 Mac job attempts cancelled before any step ran; median push-to-green time of 76m 23s with one Mac job and 133m 22s with three; and a proposed fix that builds once on one Mac, waits out rate limits, retries only missed jobs first, and verifies the push after a clean rebase.](mac_capture_ci_waits_infographic.png)

## Bottom line

**Verdict: BUILD.** Build a zero-coverage-loss fix in three immediate implementation phases (plus one follow-up test-speed phase). Every existing XCTest case (7,018+), format check, release bundle/plist/signature verification, LaunchServices `launch-complete` signpost check, and temp-`HOME` install/reinstall turnover check stays mandatory.

[Phase 1](#phase-1-hardens-the-ci-gate-script) hardens `Scripts/macos-ci-check` in both repositories and ships first. [Phase 2](#phase-2-moves-to-one-mac-job) consolidates `bob-mac-capture` to one Mac job and trials `macos-26-intel` for precommit. [Phase 3](#phase-3-breaks-the-rebase-livelock) breaks the pre-landing rebase livelock and hardens `bob-cli/macos.yml`. [Phase 4](#phase-4-cuts-test-runtime) is the follow-up that cuts `BobMacCaptureTests` runtime.

Agents are **not** waiting 12 hours on a single slow Swift build. Actual `bob-mac-capture` execution takes **~33–36 minutes** on one hosted Apple silicon Mac (or **~18 minutes** wall / **43–48 runner-minutes** across three Macs). Agents spend **6 to 14 hours** in `WATCHING CI` because a global GitHub `macos-26` arm64 runner shortage (42%–61% per-job acquisition cancellation rate on 2026-12-22) is being multiplied by three self-inflicted feedback loops:

1. **Three-Mac sharding (`4a612e40`) dropped first-attempt run survival from ~50–58% ($p$) to ~5–9% ($p^3$: 1/15 to 1/19)**, added a duplicate 6–7 minute cold Swift compile, and pushed median green precommit wall time from **76m23s to 133m22s** (normal pre-shortage baseline: **33.9m**). See [three-job sharding](#three-job-sharding).
2. **Five defects in `Scripts/macos-ci-check`** (kept byte-identical in `bob-cli/scripts/dev/macos-ci-check`) burn the shared 5,000/hr GitHub REST quota (~720–1,080 requests/hr/watcher), misclassify HTTP 403 rate-limit responses as `"gh is not authenticated"`, delete `ci/precommit/*` refs while leaving uncancelled orphaned runs in GitHub's queue, discard already-passed test shards via bare `gh run rerun` whenever 2+ jobs miss a runner, and kill healthy active runs when the single 90-minute clock expires after a 60-minute queue wait. See [the gate script defects](#defects-in-the-ci-gate-script).
3. **A pre-landing rebase livelock** traps passing agents: `master` pushes arrive every ~68 minutes while green gates take 52–204 minutes, and because `bob-mac-capture/AGENTS.md` lacks `bob-cli-ti`'s clean-rebase rule, agents repeatedly re-run full pre-landing `ci/precommit/*` checks after conflict-free rebases (`bob-cli-12c.1.2` passed pre-landing CI twice and still spent 9.8h across 6 gates without landing). See [run multiplication and rebase re-gates](#run-multiplication-and-rebase-re-gates).

After Phases 1–3, the typical wait per landed change is expected to fall from **3–12+ hours** to **~45–95 min** during the runner crunch (**~35 min** normally) if `macos-26` arm64 is kept, or to **~22–35 min** precommit plus the coalesced arm64 `--landed` watch if the `macos-26-intel` trial passes. [The impact table](#expected-impact-by-stage) covers every stage. The open choices, each with a recommended default, are in [open questions](#open-questions-and-recommended-defaults).

## Where the agents lost time

This covers what Bryan circled (`image-1.png`, ~17:07 UTC on `athena`) and the concurrent `apollo` lanes.

The two clocks on each grouped TUI row show active lane wait vs. total epic elapsed time — not single GitHub Actions runs:

| Circled / Active Row | Host | Displayed / Measured Wait | CI Monitors | Forensic Trace |
| :------- | :---- | :------- | ----: | :------------------------ |
| `bob-cli-12c.1` (phase `.2`, Ctrl-F Go To) | `athena` | `12h36m / 13h17m` (**~9.6–9.8h** in CI waits) | 6 | Gate 1: HTTP 403 quota misread as auth failure (47m). **Gates 2 & 3: PASSED** (51m, 129m), but `master` moved each time and agent re-gated instead of rebasing cleanly and pushing. Gate 4: hit 20m shard watchdog (59m). Gate 5 (`#1726` / `51052317445`): both test shards green, `package` missed twice, then 403 quota abort deleted branch (120m). Gate 6 (`#1734` / `51082451609`): bare `gh run rerun` discarded green shard 1 after shard 2 + `package` missed (182m+). |
| `bob-cli-129.1` (`.3` + `.land`, Today mark) | `athena` | `4h17m / 13h19m` (**~8.8h** in CI waits) | 9 | Phase `.3` spent 6.5h across 7 monitors (403 abort on `#1706`, real failure, green `#1709`, rebase onto 3 intervening `master` commits, then 158m 3-attempt `--landed` run `#1718`). `.land` spent 2.3h across 2 monitors on identical tree `b4e9592f63e5` after `#1738` was killed 3m before attempt 2 could run by the 90m total cap, forcing `#1740` (270m cap). |
| `bob-cli-125.1` (phase `.6`, CI timings) | `athena` | `5h08m / 14h53m` (**16.5h** across phases) | 12 | Phase `.6` monitor `2jhtvm2d4dpm` waited 18,242s (5.1h) passively collecting 5 green post-split runs across both repos and timed out with only 4 green samples. |
| `bob-cli-11y.land` | `apollo` | **7.84h+** (active at 17:35Z) | 4 | `51004333362` killed by 90m cap after 59m queued + 32m running (~5m short of green); `51027898052` **PASSED** (143.6m) then invalidated by non-Swift `master` commits (`4a612e40`, `16cfba19`); `51060671461` aborted on 403 rate limit; 4th run queued 2.6h+ under a 6h override. |
| `bob-cli-12d.1.4` & `.land` | `apollo` | **6.02h+** (`.4`) / **12.5h** (`.land`) | 4 | `51032513757` missed all 3 attempts (159m); `51065017264` aborted on 403 and deleted its branch, then **finished green at 204m** after the agent moved on; landed run `51111239483` passed shard 1 and threw it away via bare `gh run rerun` when shard 2 + `package` missed. |

## Why 33 minutes of compute became 6 to 14 hours

The failure mechanism has five layers, and they multiply. The diagram shows the loops; the sections below take the layers in turn.

```mermaid
---
title: "Why does an 18-35 minute Mac suite take 6 to 14 hours?"
accTitle: "Three retry loops multiplying Mac Capture CI waits"
accDescr: "Flowchart showing how 403 rate-limit or 90-minute aborts, 3-job arm64 runner misses with whole-run reruns, and pre-landing rebase repeats loop back into new waits."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 18
    wrappingWidth: 170
---
flowchart TD
  PUSH["`**Push precommit ref**<br/>3 macos-26 jobs`"]
  QUEUE["`**arm64 runner queue**<br/>42-61% miss per job`"]
  ABORT["`**403 bug or 90m cap**<br/>Deletes ref; orphans run`"]
  Q1{{"`**All 3 get Macs?**`"}}
  RERUN["`**Retry / bare rerun**<br/>2+ misses drop green`"]
  Q2{{"`**Master moved?**`"}}
  REBASE["`**Rebase re-gates**<br/>Drops green check`"]
  LAND["`**Master + --landed**<br/>3 more macos-26 jobs`"]

  PUSH ==> QUEUE
  QUEUE -.->|"quota / 90m"| ABORT
  ABORT -->|"new turn"| PUSH
  QUEUE --> Q1
  Q1 -->|"No (91%)"| RERUN
  RERUN -->|"re-queue"| QUEUE
  Q1 -->|"Yes (9%)"| Q2
  Q2 -->|"No"| LAND
  Q2 -->|"Yes"| REBASE
  REBASE -->|"new tree"| PUSH

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class PUSH,LAND focus
  class Q1,Q2 decision
  class QUEUE,ABORT,RERUN,REBASE risk
```

*Three compounding feedback loops — $p^3$ runner-acquisition misses exacerbated by whole-workflow reruns, HTTP 403 / 90-minute gate aborts, and pre-landing rebase re-gates — turn a 33-minute Swift test suite into multi-hour livelocks.*

### GitHub arm64 runner shortage

**External supply shock on GitHub's `macos-26-arm64` pool (NOT `bobs-org`'s 5-runner cap):**

- Across **208 deduplicated macOS job attempts** (`103` runs, `2,336` runner-minutes) in `bobs-org` on 2026-12-22 (`00:00–17:30Z`), **93 of 189 resolved attempts (49.2%)** were cancelled with **zero steps executed**, escalating to **58%–61%** after `12:00Z`. Median wait before GitHub cancelled an unacquired job was **58–62 minutes** (range `31.8–94.0m`), invalidating the 15-minute assumption in `docs/develop/ci.md`.
- Active running macOS concurrency across `bobs-org` averaged **2.23 / 5 slots** (`2.7 / 5` during `06:00–17:20Z`) and reached the Free-plan 5-slot cap in only **1.0%–2.0% of minutes** (~11–12 minutes all day). At `17:32Z`, 17 macOS jobs sat queued while only 1 ran.
- Cancelled jobs carry GitHub's capacity notice (`"Due to capacity constraints, jobs targeting macOS arm64 runners may experience longer queue times"`). GitHub's Actions PM confirmed in `orgs/community/discussions/211885` (2026-12-13) that public arm64 Mac capacity is saturated, with hardware additions planned over **January–February 2027**. Because `macos-latest` also maps to `macos-26-arm64`, upgrading `bobs-org` to GitHub Team while keeping standard `macos-26` runners would **not** relieve the queue (Team has the same 5-slot standard macOS cap and shares the same standard arm64 pool).

### Three-job sharding

**Three-job sharding (`4a612e40`) inverted queue math and wasted compute:**

| Metric (2026-12-22 empirical + joint-outcome comparison) | 1-Mac Layout (before `4a612e40`) | 3-Mac Layout (`test 1/2`, `test 2/2`, `package`) | Impact |
| :--- | :---: | :---: | :--- |
| Mac allocations required per workflow run | **1** | **3** | **3×** allocation exposure |
| Total Mac runner-minutes per clean green run | **33.0–35.3m** | **42.9–48.0m** (`15.9 + 17.4 + 11.9m`) | **+27–45%** compute (duplicate 6–7m cold build) |
| First-attempt runs where all Mac jobs acquired a runner | **10 / 20** (`50%`) to **18 / 31** (`58.1%`) | **1 / 15** (`6.7%`) to **1 / 19** (`5.3%`; $0.443^3 = 8.7\%$) | **~6–9× lower** attempt-1 completion |
| Median push-to-green precommit wall time (Dec 22) | **76m 23s** (pre-Dec 22: **33.9m**, 39 runs) | **133m 22s** (`130m09s–203m56s`) | **+75% slower** (nearly 2× worse) |

### Defects in the CI gate script

**Five compounding bugs in `Scripts/macos-ci-check` (caused 11 of 13 non-passing classified gates / 12.9 wasted hours with no test verdict):**

- **HTTP 403 rate-limit misclassified as auth failure (`lines 176–185`, `615–627`):** `AUTH_MARKERS` includes `"http 403"` and `classify_gh_error()` evaluates `AUTH_MARKERS` before `TRANSIENT_MARKERS`. When primary/secondary REST quota runs out, every live watcher exits `2` (`"gh is not authenticated"`), fails to cancel its run (also 403), and deletes `refs/heads/ci/precommit/<id>` — leaving orphaned queued runs competing for Macs while follow-up turns push fresh runs.
- **10-second unconditional polling storm + `/rate_limit` header mismatch (`line 272`, `1138`):** HTTP tracing of `gh run view --json ...,jobs` (`gh 2.96.0`) confirmed **3 GETs per poll = 1,080 requests/hr/watcher** at the 10s default, exhausting Bryan's single 5,000/hr user token across `athena` + `apollo` whenever 4–5 watchers overlap. Empirically verified API trap: `gh api rate_limit` reported `4,365–4,988` remaining while live `/repos/.../actions/runs/...` headers reported `3,479` used or `403 API rate limit exceeded`; backoff **must** read `X-RateLimit-Reset` / `Retry-After` from the failing response headers, never `/rate_limit`. Conversely, `If-None-Match: <etag>` on `/runs/<id>` and `/runs/<id>/jobs` returns `304 Not Modified` with **`+0` increment to `X-RateLimit-Used`**.
- **Bare `gh run rerun` discards green shards when 2+ jobs miss (`lines 1456–1460`):** `rerun()` uses `--job <id>` only when `len(missed) == 1`; for `len(missed) >= 2` (58.6% of first attempts at $p = 0.443$), it calls bare `gh run rerun <run_id>` with `partial=False`, discarding already-passed 15–17m shards (`#1734`, `51111239483`). Phase `bob-cli-125.1.3` empirically verified on Run `50987190319` that `gh run rerun <run_id> --failed` selects zero-step cancelled runner-missed jobs while keeping green siblings.
- **Single 90-minute deadline counts queue wait (`line 269`):** `BOB_MACOS_CI_TOTAL_SECONDS=5400` ticks while queued, killing healthy executing runs minutes before completion (`51004333362`, `#1738`) and driving agents to ad-hoc inflate `BOB_MACOS_CI_TOTAL_SECONDS` to `14400–21600s` (4–6h), which prolongs 10s polling storms.
- **No in-flight same-tree join and destructive cleanup on uncancelled runs (`lines 1525–1585`, `1775–1808`):** `find_green_tree()` checks only completed `conclusion == "success"` runs, so `--landed` or a retried watcher pushes/follows a duplicate run instead of joining an already-queued or `in_progress` run of the exact same `tree_id`. And `clean_up()` deletes `ci/precommit/<id>` even when `cancel_run()` failed.

[The partial-retry diagram](#figure-partial-retry) follows run `#1734` both ways: as observed, and as proposed, where `--failed`, if GitHub accepts it, would keep shard 1's pass.

<div id="figure-partial-retry">

```mermaid
---
title: "Must a passing test group run again?"
accTitle: "Two missed Mac runners in run 1734"
accDescr: "Test group one passed while the second group and packaging missed runners. The proposed partial retry preserves the passing group, with a full rerun as fallback."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 12
    wrappingWidth: 235
---
flowchart TD
  subgraph PLAN["Proposed retry for #1734"]
    P["`**Group 1 passed**<br/>Two jobs lacked Macs`"]
    Q{{"`**Partial retry accepted?**`"}}
    R["`**Keep group 1**<br/>Retry group 2<br/>and packaging`"]
    S["`**Full rerun**<br/>All three jobs`"]
    P -.->|"Request --failed"| Q
    Q -.->|"Yes"| R
    Q -.->|"No, use fallback"| S
  end
  subgraph NOW["Run #1734 as observed"]
    A["`**Group 1 passed**<br/>Two jobs lacked Macs`"]
    B["`**Full rerun**<br/>All three jobs`"]
    C["`**Group 1 repeats**<br/>Pass discarded`"]
    A -->|"Retry everything"| B
    B --> C
  end
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef proposed stroke-dasharray:5 3
  class A,P,R outcome
  class B,C,S risk
  class Q decision
  class P,Q,R,S proposed
  style NOW fill:none,stroke:#C0392B
  style PLAN fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_Run #1734 discarded a passing test group, while the proposal would repeat it only if the partial retry was unavailable._

</div>

### Run multiplication and rebase re-gates

**4.0× run multiplication (`64` runs for `16` landed commits; `76.3%` of org Mac minutes):**

- `bob-mac-capture/ci.yml` lacks `concurrency:` coalescing on `master` (queuing `#1741` and `#1742` simultaneously).
- Docs-only commits (`16cfba19`, `ddd17efb`) triggered full 3-job Mac runs (42 Mac-min / 69m wall on `#1727`).
- Because `AGENTS.md` does not state that a green pre-landing check survives a conflict-free rebase (`bob-cli-ti`), agents re-run pre-landing `ci/precommit/*` gates whenever `master` advances (even on disjoint files or docs; 28 of 83 recent commits touched 32,212-line `CapturePanelModel.swift`, and clean rebases still change root `tree_id`).

### Serial tests and bob-cli contention

**Serial single-core `BobMacCaptureTests` & cross-repo `bob-cli` contention:**

- Profiling all 7,018 tests in Run `#1727` (`51054118440`) shows `BobMacCaptureTests` (`3,251` tests) takes **1,026.3s (17.1m = 92.8% of test time)** serially on 1 core (`CaptureCoreTests` 3,112 tests = 57.3s; `RefsCoreTests` 639 tests = 22.3s, both already tested on Linux), dominated by spawning 7,851-line Bash `Tests/Fixtures/fake-bob` (+ `python3`) across 116 test files and **466 `Task.sleep` + 48 `RunLoop.run`** delays (`RefsPanelModelTests` 64.1s, `CapturePanelModelTests` 49.4s, `CaptureTookHostedPanelTests` 46.5s across 15 tests, `CapturePanelTitleLayoutTests` 17.34s in 1 test). Meanwhile `package` spends **97s** running pure-Python `Scripts/test_*.py` on `macos-26`.
- `bob-cli` consumed **553 Mac runner-minutes (23.7% of org total)** across `macos.yml`, `mac-build.yml`, and `release.yml`. Unlike `mac-build.yml`, `bob-cli/macos.yml` has no runner-miss retry job, causing **3 of 9 `master` pushes** and scheduled **Release run `51101403344`** to fail purely from unacquired runners.

## Recommended architecture and roadmap

Before editing, check [coordination with in-flight work](#coordination-with-in-flight-work). The diagram shows the proposed path from a change to a landed commit.

```mermaid
---
title: "How should a Mac Capture change pass CI and land?"
accTitle: "Proposed one-Mac pre-landing and clean-rebase landing flow"
accDescr: "Top-to-bottom flowchart showing tree reuse or in-flight join, one-Mac precommit gate with ETag 304 polling and --failed reruns, and direct landing after a conflict-free rebase."
config:
  layout: dagre
  flowchart:
    rankSpacing: 20
    nodeSpacing: 20
    wrappingWidth: 200
---
flowchart TD
  JOIN{{"`**Same tree active/green?**`"}}
  ATTACH["`**Reuse or join run**<br/>No duplicate push`"]
  GATE["`**1-Mac precommit gate**<br/>1 build + 2 shards + package`"]
  POLL["`**ETag 304 + --failed**<br/>4h queue / 90m run clocks`"]
  REB{{"`**Clean rebase on master?**`"}}
  RETEST["`**Re-gate merged tree**<br/>Only on Swift conflict`"]
  MASTER["`**Push master + --landed**<br/>Coalesced macos-26 arm64`"]

  JOIN -->|"Yes"| ATTACH
  JOIN -->|"No"| GATE
  GATE ==> POLL
  ATTACH --> REB
  POLL -->|"green"| REB
  REB -.->|"Yes + local checks"| MASTER
  REB -->|"No (Swift conflict)"| RETEST

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class JOIN,REB decision
  class ATTACH,GATE,POLL,RETEST focus
  class MASTER outcome
  class GATE proposed
  class POLL proposed
```

*Consolidating to one Mac allocation per run, polling via zero-quota `ETag` `304` requests with `--failed` partial reruns, and landing directly into `--landed` after a conflict-free rebase removes all three retry loops while preserving every macOS test and bundle check.*

### Phase 1 hardens the CI gate script

**Harden `Scripts/macos-ci-check` in both repositories (ship first).** Keep `bob-mac-capture/Scripts/macos-ci-check` and `bob-cli/scripts/dev/macos-ci-check` byte-identical (`cmp`) and extend both offline `test_macos_ci_check.py` suites with deterministic clock fixtures:

1. **Classify rate limits before auth (`classify_gh_error`):** Match `"api rate limit exceeded"`, `"secondary rate limit"`, `"exceeded a secondary rate limit"`, and HTTP `429` **before** `AUTH_MARKERS`'s `"http 403"`. Parse `X-RateLimit-Reset` and `Retry-After` directly from the failing `gh api -i` response headers (never `gh api rate_limit`), sleep until reset + jitter within the remaining queue budget, and resume without cancelling or deleting the branch. Keep genuine `401` / `"bad credentials"` / permission `403` errors terminal.
2. **Conditional `ETag` polling + adaptive jittered cadence:** Replace 10s `gh run view --json ...,jobs` (3 GETs/poll) with `gh api -i` requests carrying `If-None-Match: <etag>` against `/repos/<repo>/actions/runs/<id>` (and `/runs/<id>/jobs` when changed or checking job progress). `304 Not Modified` costs **0** REST quota. Default cadence: **45s (±20% jitter)** while `queued`, **15s (±20% jitter)** while `in_progress`, cutting API usage from ~1,080 to **<25 requests/hr/watcher**. Preserve per-poll SHA/branch/event identity and attempt checks.
3. **Preserve green jobs on multi-job runner misses (`rerun`):** When `len(missed) >= 2`, try `(True, [track.run_id, "--failed"])` (`partial=True`, retaining `kept_jobs` and checking `fresh_names` start times against copied rerun siblings) before falling back to a whole-workflow rerun. Keep `["--job", id]` for `len(missed) == 1`.
4. **Separate queue clock from execution clock + raise runner-miss retries:** Split `BOB_MACOS_CI_TOTAL_SECONDS` into `BOB_MACOS_CI_QUEUE_SECONDS` (default `14400` / 4h total wait for runner acquisition across retries) and `BOB_MACOS_CI_RUN_SECONDS` (default `5400` / 90m once at least one required macOS job enters `in_progress`; keep `BOB_MACOS_CI_TOTAL_SECONDS` as a backward-compatible override floor if set higher). Raise confirmed-runner-miss `MAX_RETRIES` from `2` to `4`. Document `--timeout 250m` on `sase monitor start` so agents stop ad-hoc inventing 6h overrides.
5. **Join in-flight same-tree runs & guard ref cleanup:** Extend pre-push and `--landed` tree lookup so if a same-repo push run (`ci/precommit/*` or `master`) with identical `head_commit.tree_id` is already `queued` or `in_progress` (with no later real failure), `macos-ci-check` attaches to and follows that run instead of pushing a duplicate snapshot. In `clean_up()`, if `cancel_run()` fails for an unfinished run, keep the remote ref, print the run ID and recovery command, and exit `2` so a follow-up turn can re-attach rather than orphaning an uncancelled run.

[The rate-limit path diagram](#figure-rate-limit-or-denial) contrasts today's path, where a competing run starts, with the proposed one, where checking rate limits first would keep the branch and resume the same run.

<div id="figure-rate-limit-or-denial">

```mermaid
---
title: "When should a GitHub 403 stop a CI watcher?"
accTitle: "Rate limits and permission failures in Mac CI"
accDescr: "Today a rate limit looks like lost access. The proposed watcher would first identify throttling, wait using the response headers and resume the same run. A permission denial still stops the watcher."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 12
    wrappingWidth: 236
---
flowchart TD
  subgraph PLAN["Proposed"]
    E["`**GitHub 403**<br/>Check quota first`"]
    Q{{"`**Rate limit?**`"}}
    W["`**Wait for reset**<br/>Use reset headers`"]
    R["`**Resume watching**<br/>Keep the branch`"]
    F["`**Stop**<br/>Permission error`"]
    E -.-> Q
    Q -.->|"Yes"| W
    W -.->|"Within wait limit"| R
    Q -.->|"No, access denied"| F
  end
  subgraph NOW["Today"]
    A["`**GitHub 403**<br/>Rate limit reached`"]
    B["`**False login error**<br/>Watcher exits`"]
    C["`**Branch deleted**<br/>Run still queued`"]
    D["`**New run competes**<br/>Both need Macs`"]
    A -->|"Checks login first"| B
    B -.->|"Cancellation fails"| C
    C -->|"Agent tries again"| D
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef proposed stroke-dasharray:5 3
  class A,E,W,R focus
  class Q decision
  class B,C,D,F risk
  class E,Q,W,R,F proposed
  style NOW fill:none,stroke:#C0392B
  style PLAN fill:none,stroke:#3B78C2,stroke-dasharray:5 3
```

_The proposed watcher would stop on denied access and wait within its queue budget when GitHub reports a rate limit._

</div>

### Phase 2 moves to one Mac job

**Consolidate `bob-mac-capture` to 1 Mac job and trial `macos-26-intel` precommit.** Update `bob-mac-capture/.github/workflows/ci.yml`, `.github/ci-gate.json`, and `docs/develop/ci.md` in one commit (probed on a `ci/**` branch first):

The reasoning is in [Mac jobs per run](#mac-jobs-per-run) and [runner image and architecture](#runner-image-and-architecture).

1. **Fast `scripts` job on `ubuntu-latest` (~1m):** Runs the 5 offline Python script suites (`Scripts/test_*.py`, saving 97s of Mac runner time).
2. **Single `macos` job (~35–37m on arm64, 1 runner allocation):**
   - Full checkout (`fetch-depth: 0` for `Scripts/build-version`).
   - `Show toolchain` (macOS 26+ SDK check) → single `Build` (`id: build`, `./Scripts/xcode-swift.sh build --build-tests`, compiling all executables + test bundles once).
   - `Test (1/2)` (`if: steps.build.outcome == 'success'`) and `Test (2/2)` (`if: always() && !cancelled() && steps.build.outcome == 'success'`), each invoking `Scripts/ci-test-shards run {1|2}` (`--skip-build`) with its own 20-minute watchdog, distinct `--output` and `--hang-samples` directories, and failure sample uploads.
   - `Check shards` (`if: steps.test_1.outcome == 'success' && steps.test_2.outcome == 'success'`): runs `Scripts/ci-test-shards check` + `combine` locally on the same runner (eliminating artifact round-trip latency before verification) and uploads `render-fixtures` (14-day retention for `Scripts/docs_media.py`).
   - `Lint Swift formatting` (`id: lint`, `if: always() && !cancelled()`) followed by `Bundle`, `Verify plist and signature`, `Launch smoke test` (+ diagnostics upload on failure), and `Install and reinstall` (all `if: always() && !cancelled() && steps.lint.outcome == 'success'`).
3. **Coalesce `master` pushes only (matching `bob-cli/macos.yml`):**

   ```yaml
   concurrency:
     group: ci-${{ github.event_name == 'push' && github.ref == 'refs/heads/master' && 'master' || github.run_id }}
     cancel-in-progress: false
   ```

4. **Bounded `ci/**` trial of `macos-26-intel` for pre-landing checks:**
   - On a `ci/**` probe branch, test `runs-on: ${{ (github.event_name == 'push' && github.ref == 'refs/heads/master') && 'macos-26' || 'macos-26-intel' }}` across **5 fresh runs** (including `12:00–18:00Z` peak).
   - **Adoption bar:** All 5 runs pass every required step (`discovered` test count matches arm64, launch signpost and install/reinstall pass, zero new flakes), runner queue wait is **<5 minutes**, and total job wall time is **<=35 minutes**.
   - **If passed:** Precommit `ci/**` and PR runs use uncongested `macos-26-intel` (**~20–35m end-to-end, $0**), while `master` pushes stay on `macos-26` arm64 (coalesced) for native Apple silicon coverage and `render-fixtures` generation.
   - **If failed:** Keep `runs-on: macos-26` unconditionally on the new 1-job layout (still ~6× higher attempt-1 survival and ~2× faster median time than the 3-job split during arm64 shortages).

### Phase 3 breaks the rebase livelock

**Break the pre-landing rebase livelock (`bob-cli-ti`) and harden `bob-cli/macos.yml`.** The reasoning is in [rebase and landed-check policy](#rebase-and-landed-check-policy) and [docs-only path filtering](#docs-only-path-filtering).

1. **Fulfill and close `bob-cli-ti` in `bob-mac-capture/AGENTS.md` (and `bob-cli/sase/sase.yml` via `/sase_memory_write` + `sase memory init` if needed):**
   - State explicitly under `## After you push`: when a pre-landing `Scripts/macos-ci-check` has passed and `origin/master` advances during the wait, **do not run a second pre-landing `Scripts/macos-ci-check` after a conflict-free `git rebase origin/master`**. Run `just portable-check` (and best-effort Mac scratch `bundle.sh` + `just typecheck-tests` if online), push to `master`, and run `Scripts/macos-ci-check --landed` via `/sase_monitor`. Re-run pre-landing `Scripts/macos-ci-check` only when resolving a Swift merge conflict or adapting to a changed Swift/JSON contract on `master`.
   - Clarify that docs-only commits (`docs/**`, `*.md`, `AGENTS.md`, verified via `git diff --name-only origin/master` + `just docs-check`) need no pre-landing `Scripts/macos-ci-check`; if `ci.yml` adds `paths-ignore` for docs-only `master` pushes, teach `macos-ci-check --landed` to recognize the identical docs-only path set first so it never exits `2` on a missing workflow run.
2. **Add `mac-build.yml`'s confirmed-runner-miss `retry` job to `bob-cli/.github/workflows/macos.yml`:**
   - When `unit` or `integration` on `master` ends cancelled with zero steps and GitHub's hosted-runner acquisition annotation, automatically re-dispatch/retry up to 3 times (matching `mac-build.yml`), preventing false-red `master` runs and protecting the daily `release.yml` train (`decisions:bob-cli-releases-ride-a-daily-train`). Keep `bob-cli` on Apple silicon (`macos-latest` / `macos-26`).

### Phase 4 cuts test runtime

**Cut `BobMacCaptureTests` runtime 3–5× (follow-up, or a separate epic if needed).** Once Phases 1–3 stop queue multiplication, shrink the 17.1-minute test step itself with zero coverage loss:

1. **In-process / compiled Swift fixture seam for `fake-bob`:** Put a `BobProcessRunning` protocol behind `BobProcessClient` so model/panel unit tests (`RefsPanelModelTests`, `CapturePanelModelTests`, `CaptureTookHostedPanelTests`, etc.) use a fast in-process or compiled Swift fixture router (~0.01–2ms vs. ~80–150ms per 7,851-line `bash` + `python3` fork), while `BobProcessClientTests` and hosted smoke tests continue exercising real `Process` spawning, pipes, timeouts, and cancellation.
2. **Replace fixed `Task.sleep` / `RunLoop.run` waits in top-10 slowest test suites** (`RefsPanelModelTests` 64s, `CapturePanelModelTests` 49s, `CaptureTookHostedPanelTests` 46.5s, `RefsLibraryTests` 43.8s, `CapturePanelTitleLayoutTests` 17.3s in one test) with injected test clocks / event-driven expectations.
3. **PID-scoped 2-worker intra-VM `xctest` parallelism:** Scope `Scripts/ci-test-shards` `stop_hung()` to its spawned `xctest` child PID tree, isolate `CaptureFileUnderPanelTests.swift` (`UserDefaults(suiteName:)`), serialize the 4 WindowServer/DistributedNotification classes (~5s tail), and benchmark 2 concurrent `xcrun xctest` workers against `.build/debug/BobMacCapturePackageTests.xctest` on a `ci/**` branch (verifying peak memory stays safely under 7 GB on arm64).

## Expected impact and acceptance checks

### Expected impact by stage

| Stage | Attempt-1 Runner Survival (during 50% arm64 crunch) | Typical Wait per Landed Change | REST Calls / Watcher-Hr |
| :--- | :---: | :---: | :---: |
| **Today (3-job split + unpatched gate)** | **~5–9%** (`1/15`–`1/19`) | **3–12+ hours** (multiple precommit gates + `--landed`) | ~720–1,080 (trips 403) |
| **Phases 1–3 (if `macos-26` arm64 kept)** | **~50–58%** (1 Mac job) | **~45–95 min** during crunch; **~35 min** normal (1 precommit + clean land) | **<25** (`ETag` `304`) |
| **Phases 1–3 (if `macos-26-intel` trial passes)** | **>95%** (uncongested x64 precommit) | **~22–35 min** precommit (+ coalesced arm64 `--landed` watch) | **<25** (`ETag` `304`) |
| **+ Phase 4 (fast `BobMacCaptureTests`)** | **>95%** (or ~55% arm64) | **~12–18 min** hosted (or **2–5 min** on optional Tailnet M4 mini) | **<15** |

### Acceptance checks

These are the acceptance checks for the implementation epic:

1. Offline `just check-scripts` passes in both `bob-mac-capture` and `bob-cli`, and `cmp Scripts/macos-ci-check ../bob-cli/scripts/dev/macos-ci-check` exits `0`, covering: rate-limit 403 vs. real auth 403, `304 Not Modified` ETag caching, 2-miss `--failed` partial rerun keeping green siblings, copied rerun sibling timestamp rejection, split queue/run clocks, in-flight same-tree join, uncancelled-run ref preservation, and negative coverage-gap rejection.
2. Live `ci/**` validation proves all 7,018+ discovered XCTest cases execute exactly once (`0` dropped/duplicated), format failure still skips `Bundle` without hiding test failures, shard 1 failure still runs shard 2, and `render-fixtures`, `launch-complete`, and temp-`HOME` install/reinstall turnover all succeed.
3. Across the next 10 ordinary `bob-mac-capture` landings: `0` rate-limit `"gh is not authenticated"` aborts, `<=1.5` precommit CI runs per landed commit (down from `3.0` precommit / `4.0` total), and documented before/after medians in `docs/develop/ci.md`.

[The one-Mac check-order diagram](#figure-one-mac-checks) traces what would still run after a failed test group: formatting would be checked either way, and the bundle built only if formatting passes.

<div id="figure-one-mac-checks">

```mermaid
---
title: "Proposed Mac job — what if a test fails?"
accTitle: "Proposed test and packaging rules for one Mac job"
accDescr: "After a successful build, an uncancelled job runs both test groups. Only two passes allow fixture combination. Formatting runs either way and controls packaging."
config:
  flowchart:
    rankSpacing: 10
    nodeSpacing: 24
    wrappingWidth: 262
---
flowchart TD
  ONE["`**First test group**<br/>After a successful build`"]
  TWO["`**Second test group**<br/>Separate 20-minute limit`"]
  BOTH{{"`**Did both groups pass?**`"}}
  CHECK["`**Check both groups**<br/>Combine test fixtures`"]
  SKIP["`**Skip combined check**<br/>Test failure stands`"]
  LINT{{"`**Does formatting pass?**`"}}
  RELEASE["`**Build the bundle**<br/>Verify, launch, install, reinstall`"]
  BLOCK["`**Skip the bundle**<br/>Test results stay visible`"]
  ONE -.->|"Pass or fail"| TWO
  TWO -.-> BOTH
  BOTH -.->|"Yes"| CHECK
  BOTH -.->|"No"| SKIP
  CHECK -.->|"Pass or fail"| LINT
  SKIP -.->|"Check anyway"| LINT
  LINT -.->|"Yes"| RELEASE
  LINT -.->|"No"| BLOCK
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class ONE,TWO,CHECK,RELEASE focus
  class BOTH,LINT decision
  class SKIP,BLOCK risk
  class ONE,TWO,BOTH,CHECK,SKIP,LINT,RELEASE,BLOCK proposed
```

_Unless the job is cancelled, a failed first test group would still allow the second group and formatting checks to run._

</div>

## Open questions and recommended defaults

These defaults are for `research.bob-cli-13a.plan`.

1. **Use `macos-26-intel` for pre-landing `ci/**` gates while keeping `master` on `macos-26` arm64?**
   - **Recommended default: Yes, contingent on the 5-run `ci/**` validation gate in [Phase 2](#phase-2-moves-to-one-mac-job).** It is free, uses official GitHub-hosted macOS 26 + Xcode 26 images (4 cores / 14 GB RAM), avoids the congested arm64 pool today, and keeps native arm64 coverage + `render-fixtures` provenance on `master` (plus arm64 scratch compilation on Bryan's Mac when online). Note that macOS 26 is Apple's final Intel release, so keep the runner label trivial to flip back to `macos-26` once GitHub's Q1 2027 arm64 capacity lands.
2. **Keep per-agent `Scripts/macos-ci-check --landed` watches after landing, or replace `--landed` with one shared `master` CI watcher?**
   - **Recommended default: Keep `--landed` in this plan (`landed_check = tree`, matching Bryan's explicit decision on `bob-cli-125.1` today).** [Phase 3](#phase-3-breaks-the-rebase-livelock)'s clean-rebase rule (`bob-cli-ti`) plus 1-job consolidation already eliminates the multi-gate pre-landing loop without risking unwatched `master` breakage. Only drop per-agent `--landed` on clean rebases in a separate follow-up if Bryan approves building a scheduled `master` CI watcher that files/updates a `ci` bead on red runs.
3. **Scope of the immediate implementation epic: Phases 1–3 only, or include [Phase 4](#phase-4-cuts-test-runtime) (`fake-bob` in-process protocol + test sleep removal)?**
   - **Recommended default: Ship Phases 1–3 in this epic immediately, and file Phase 4 as a separate follow-up task/epic via `/sase_new_task`.** Phases 1–3 are small, low-risk CI/gate/policy edits that directly eliminate the 6–14h queue livelock today; refactoring 116 `fake-bob` test files and 466 `Task.sleep` calls is valuable compute optimization (~17m → ~4m) that should not delay landing the queue fixes.
4. **Provision paid or dedicated macOS hardware now (GitHub Team + `macos-26-xlarge` at $0.102/min, third-party M4 Pro runners, or a dedicated $599–$799 Tailnet M4 Mac mini)?**
   - **Recommended default: Not yet ($0 hosted path first).** Do **not** use Bryan's 8 GB M1 laptop (no Xcode/`XCTest`, swaps at 8 GB, offline when closed) and **never** register private hardware as a GitHub Actions self-hosted runner on public `bobs-org` repos. Measure Phases 1–3 first; if hosted waits still exceed ~30 minutes consistently, the best dedicated upgrade is an **always-on 16–24 GB M4 Mac mini on Tailnet invoked directly by `Scripts/macos-ci-check` over Tailscale SSH** in an ephemeral clean worktree or Tart VM (0% misses, ~2–5m runs, public-repo safe, keeping coalesced GitHub `master` CI as an async public backstop), with `macos-26-xlarge` reserved only as a temporary paid cloud toggle during acute GitHub outages.
5. **How to handle overlapping plan-mode bead `sase-235`?**
   - **Recommended default: Treat `bob-cli-13a`'s plan as the single implementation vehicle for `Scripts/macos-ci-check` and `bob-mac-capture` CI.** Before editing `Scripts/macos-ci-check`, check whether `sase-235` has landed or staged any plan; fold any non-duplicate detail in and decline/close the duplicate rather than running two concurrent script-editing epics. See [coordination with in-flight work](#coordination-with-in-flight-work).

## How researcher disagreements were resolved

The labels `cdx`, `cld`, `grk`, and `gem` are the four swarm drafts listed under [research inputs](#research-inputs-and-governing-decisions). The resolutions also record traps caught in the primary audit.

### Mac jobs per run

Design question: **Mac jobs per `bob-mac-capture` run**

Conflicting proposals: **1 Mac job** (`cdx`, `cld`, `gem`) vs. **2 Mac jobs** (`grk`, worried red format lint would hide shard failures under `if: always()`)

Resolution and primary evidence: **Use 1 Mac job + 1 `ubuntu-latest` job.** Primary audit of `Scripts/macos-ci-check` (`real_failures()` lines 815–829, `coverage_gaps()` lines 832–848) confirms step-level outcomes are evaluated independently. Running `Build` (`id: build`), `Test (1/2)` (`if: steps.build.outcome == 'success'`), `Test (2/2)` (`if: always() && !cancelled() && steps.build.outcome == 'success'`), `Lint Swift formatting` (`id: lint`, `if: always() && !cancelled()`), and `Bundle`..`Install` (`if: always() && !cancelled() && steps.lint.outcome == 'success'`) inside **1 Mac job** preserves full shard/lint isolation, cuts Mac compute from ~45m to ~36m, and **doubles** attempt-1 survival vs. 2 jobs ($p = 50\%$ vs. $p^2 = 25\%$ at 50% miss rate; **5.7×** better than 3 jobs).

### Shard execution inside one VM

Design question: **Intra-VM shard execution**

Conflicting proposals: **Sequential shards 1 & 2** (`cdx`, `cld`) vs. **2–3 concurrent `swift test` workers in Phase 1** (`gem`)

Resolution and primary evidence: **Ship sequential shards in Phase 1; gate intra-VM parallel `xctest` to Phase 4.** Primary inspection of `Scripts/ci-test-shards` line 177 confirms `cdx`'s catch: `stop_hung()` runs global `pgrep -x xctest` / `pkill -x xctest` across the VM. Concurrent `swift test --skip-build` processes also contend on SwiftPM's `.build` lock and `BOB_MAC_CAPTURE_RENDER_DIR`. Unlocking 2 parallel workers directly via `xcrun xctest` (~9m saved) is clean **only after** PID-scoping `stop_hung`, isolating `CaptureFileUnderPanelTests.swift` (`UserDefaults(suiteName:)`), and serializing 4 WindowServer/DistributedNotification classes.

### Runner image and architecture

Design question: **Hosted runner image / architecture**

Conflicting proposals: **`macos-26-intel` precommit trial + arm64 `master`** (`cld`) vs. **`macos-26` arm64** (`cdx`, `grk`) vs. **`macos-15` for `bob-cli`** (`gem`)

Resolution and primary evidence: **Trial `macos-26-intel` on `ci/**` for `bob-mac-capture` precommit while keeping `master` (and `bob-cli`) on arm64; reject `macos-15` swap.** Verified in GitHub's runner reference (`macos-26-intel` is a free standard public-repo runner with **4 cores / 14 GB RAM**, macOS 26 + Xcode 26) and full codebase grep (`bob-mac-capture` has **zero** `arm64`/`#if arch` code and CI uses Bash/Python `fake-bob`, never a `bob` binary). `cld`'s 19-job public sample showed 0% Intel misses (max 1.2m queue) vs. 10/15 misses on `macos-15` arm64 (`macos-15` shares GitHub's congested arm64 host pool, refuting `gem`'s `macos-15` relief claim). Keep `master` on `macos-26` arm64 for arm64 coverage and `render-fixtures` subpixel fidelity, and keep `bob-cli` on arm64 per `plan:202612/shorter_ci_waits.md` and `decisions:mac-bob-comes-from-ci-builds`.

### Queue admission and concurrency

Design question: **Queue admission & `concurrency:`**

Conflicting proposals: **Global single-flight `concurrency:` + instant busy-exit `2`** (`grk`) vs. **optional cross-host landing lease** (`cdx`) vs. **`master`-only coalescing + in-flight same-tree join** (`gem` + `cdx`/`grk` join)

Resolution and primary evidence: **Use `master`-only `concurrency:` coalescing + in-flight same-tree join; reject global `concurrency:` and busy-exit.** Putting `ci/precommit/*` and `master` in one GitHub `concurrency:` group (`cancel-in-progress: false`) causes GitHub to **cancel older pending precommit runs** whenever a 3rd push arrives! And exiting `2` when another run is active wastes SASE LLM wake-up turns while forfeiting parallel queue progression when `bobs-org` uses only 2.23/5 slots. Defer `cdx`'s cross-host lease unless post-Phase-3 rebase waste still recurs.

### Rebase and landed-check policy

Design question: **Rebase & `--landed` policy**

Conflicting proposals: **Adopt `bob-cli-ti` clean-rebase validity** (`gem`) vs. **shared `master` watcher replacing `--landed`** (`cld`) vs. **strict `--landed` tree match** (`cdx`, `grk`)

Resolution and primary evidence: **Adopt `bob-cli-ti` for pre-landing now (100% compatible with Bryan's `landed_check = tree`); defer dropping `--landed` unless Bryan wants a shared watcher.** Separating pre-landing from post-landing resolves the apparent conflict: after a green pre-landing `macos-ci-check` and a conflict-free `git rebase origin/master` (+ `just portable-check` and best-effort Mac scratch check), **do not run a second `ci/precommit/*` check** — push directly to `master` and run `macos-ci-check --landed`. Because `--landed` watches `master`'s run whenever the rebased tree is new, zero commits go unwatched (`landed_check = tree` holds) while breaking the infinite pre-landing loop.

### Docs-only path filtering

Design question: **Docs-only path filtering**

Conflicting proposals: **Skip `macos` job in `ci.yml` via `needs_mac` output** (`gem`)

Resolution and primary evidence: **Primary-audit trap caught:** `Scripts/macos-ci-check`'s `coverage_gaps()` (`lines 832–848`) exits `2` (`required coverage is missing`) if any job/step in `.github/ci-gate.json` is `skipped`! Do **not** skip the `macos` job inside `ci.yml` without updating `macos-ci-check`. Instead, keep `ci.yml` jobs unconditional and scope `AGENTS.md` (plus an optional explicit docs-only check in `macos-ci-check` against `HEAD~1` / `origin/master` for `docs/**`, `*.md`, `AGENTS.md`) so docs-only commits gate on `just docs-check` + `just check-scripts` without running `macos-ci-check`.

## Coordination with in-flight work

Three pieces of in-flight work overlap with this one:

- **`bob-cli-125.1` (`plan:202612/shorter_ci_waits.md`):** All six implementation phases (`125.1.1`–`125.1.6`) are now **CLOSED** (`5165cc58` on `bob-mac-capture/master` explicitly records *"The target of about 17 minutes per check was missed"* — `133m22s` vs `76m23s`), and the epic sits at `bob-cli-125.1.land`. Rebase onto `5165cc58`+ before editing.
- **`sase-235` (`sase` project, visible in `image-1.png`):** Filed 24 minutes before `bob-cli-13a` in plan-only mode to investigate `bob-cli-12c.1.2`'s stall. Fold/supersede any overlapping `Scripts/macos-ci-check` proposal from `sase-235` into `bob-cli-13a`'s epic so only one plan edits the shared gate script.
- **`bob-cli-ti` (`[READY]` in `bob-cli`):** Deferred earlier only because `ci/precommit/*` runs were active; fulfill and close it in [Phase 3](#phase-3-breaks-the-rebase-livelock) while preserving Bryan's `landed_check = tree` decision from `bob-cli-125.1`.

## Research inputs and governing decisions

- **Bead:** `bob-cli-13a` (`bob.md#^mac-ci-waiting-agents`) · **Consolidated:** 2026-12-22 UTC
- **Swarm inputs:** `mac_capture_ci_waits__cdx.md`, `mac_capture_ci_waits__cld.md`, `mac_capture_ci_waits__grk.md`, `mac_capture_ci_waits__gem.md`, plus lead primary verification across `bob-mac-capture@5165cc58`, `bob-cli@5d634999a`, `plan:202612/shorter_ci_waits.md` (`bob-cli-125.1`), `bob-cli-ti`, `bob-cli-wf`, and `sase-235`.
- **Governing decisions:** `decisions:mac-capture-is-a-thin-client`, `decisions:mac-bob-comes-from-ci-builds`, `decisions:bob-cli-releases-ride-a-daily-train`, `decisions:release-bumps-merge-back`, `decisions:capture-keystrokes-have-latency-budgets`.
