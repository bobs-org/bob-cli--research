# Why `bob-mac-capture` Agents Wait 6–14 Hours on CI — Root-Cause Analysis and Architecture Recommendations

> **Bead:** `bob-cli-13a` (`bob.md#^mac-ci-waiting-agents`) · **Measured:** 2026-12-22 (00:00–17:35 UTC)  
> **Scope:** `bobs-org/bob-mac-capture`, `bobs-org/bob-cli`, `Scripts/macos-ci-check`, GitHub Actions macOS runners, and SASE agent CI-wait policy.

## Executive Summary

Agents working on `bob-mac-capture` are taking **6 to 14 hours** (`bob-cli-12c.1`: 12h36m / 13h17m; `bob-cli-129.1`: 4h17m / 13h19m; `bob-cli-125.1`: 5h08m / 14h53m; `bob-cli-11y.land`: 7.84h+; `bob-cli-12d.1.4`: 6.02h+) to verify changes whose underlying Swift build and test suite takes **~33 minutes** of compute.

Forensic analysis of 208 deduplicated GitHub Actions macOS job attempts across `bobs-org` on 2026-12-22, live monitor histories, `Scripts/macos-ci-check`, and shard test reports reveals **not one bug, but a 6-layer multiplicative failure stack** where an external GitHub capacity crunch interacts with five self-inflicted amplifiers:

1. **External supply shock (primary queue driver):** GitHub's free/standard `macos-26-arm64` pool (which `macos-latest` also resolves to as of mid-2026) is globally congested (`"Due to capacity constraints, jobs targeting macOS arm64 runners may experience longer queue times"`), cancelling **42%–56%** of individual macOS jobs after 30–60 minutes without ever assigning a runner. `bobs-org`'s Free-plan 5-slot cap was **not** the bottleneck (averaging **2.23 / 5** running jobs across 1,050 minutes and hitting 5/5 in only **1.0%** of minutes).
2. **Three-job sharding (`4a612e40`) catastrophically backfired under runner scarcity:** Splitting `bob-mac-capture` from 1 `macos-26` job into **3** independent `macos-26` jobs (`test (1/2)`, `test (2/2)`, `package`) dropped first-attempt run survival from $p \approx 58\%$ to **$p^3 \approx 8.7\%$** (`44/79` post-split jobs missed a runner on Dec 22), increased total macOS compute from **33.0 to 42–48 runner-minutes** via 3 separate cold Swift builds with zero caching, and **nearly doubled** median green precommit wall time from **76m23s** to **133m22s**.
3. **Four compounding bugs in `Scripts/macos-ci-check`:** (a) when 2+ jobs miss a runner, `rerun()` runs bare `gh run rerun <id>` instead of `--failed`, **throwing away already-passed 15-minute shards** and re-queuing all 3 jobs; (b) `AUTH_MARKERS` matches `"http 403"` before `TRANSIENT_MARKERS`, so exhausting Bryan's shared 5,000/hr GitHub REST quota (accelerated by 10s unconditional `gh run view` polling across `athena` + `apollo`) kills every live watcher simultaneously as `"gh is not authenticated"` and leaves orphaned runs clogging the queue; (c) the 90-minute `BOB_MACOS_CI_TOTAL_SECONDS` deadline ticks while queued and kills healthy in-progress runs minutes before completion; and (d) cleanup deletes `ci/precommit/*` on exit 2, discarding partial progress.
4. **4× CI run multiplication & rebase-and-recheck livelock:** On Dec 22, `bob-mac-capture` ran **48 `ci/precommit/*` runs + 16 `master` runs = 64 CI runs for 16 landed commits** (**76.3%** of all `bobs-org` macOS compute). Requiring exact-tree-SHA verification both before landing and via `--landed` causes parallel agents to repeatedly invalidate each other's 2-hour green runs on conflict-free rebases (even for docs-only commits like `16cfba19`), while `ci.yml` lacks both `master` concurrency coalescing and path filters.
5. **Unoptimized single-core Swift tests and cold builds:** `BobMacCaptureTests` accounts for **92.8%** of all test time (**1,026.3s / 17.10 min**) running serially on 1 core of a 3-core runner, driven by a 7,851-line Bash `Tests/Fixtures/fake-bob` (spawning `bash` + `python3` across 116 test files) and **466 `Task.sleep` + 48 `RunLoop.run`** waits, while `package` wastes **97s** running pure-Python tests on `macos-26` and rebuilds `BobMacCapture` cold in release mode (**440s**).
6. **Cross-repo contention from `bob-cli`:** `bob-cli`'s `macos.yml`, `mac-build.yml`, and `release.yml` all target `macos-latest` → `macos-26-arm64`, consuming another **553 macOS runner-minutes** (23.7% of org total) on the same congested pool without runner-miss retries on `macos.yml` (failing 3 of 9 master pushes and Release run `51101403344`).

### Recommended Solution (Two-Stage, Zero Coverage Loss)

- **Stage 1 — Immediate Software & Workflow Fixes ($0, ship today, cuts waits ~3–6× immediately):**
  1. Repair all four `Scripts/macos-ci-check` bugs in both repos: switch polling to conditional REST `ETag` / `If-None-Match` (`304 Not Modified`, empirically verified **0** quota cost), classify rate-limit 403s before auth using the response's own `X-RateLimit-Reset`, use `gh run rerun <id> --failed` for 2+ missed jobs, and separate queue deadline from active-execution deadline.
  2. Collapse `bob-mac-capture/ci.yml` from **3** `macos-26` jobs back to **1 `macos-26` job + 1 `ubuntu-latest` pre-check job**: move pure-Python `Check scripts` (97s) and path filtering to Ubuntu, keep **1** `swift build --build-tests`, run **2–3 test shards concurrently inside that single 3-core `macos-26` VM** (after isolating 2 shared-state test files), and add `concurrency:` coalescing on `master`. First-attempt acquisition rises **6.7×** ($8.7\% \to 58\%$), macOS compute drops **>50%** (42–48m → ~20–22m), and docs-only commits finish in <1 min on Ubuntu.
  3. Break the rebase livelock (`bob-cli-ti`): keep a green precommit gate valid across conflict-free rebases onto non-overlapping commits, and skip re-running identical-tree `master` Swift tests (or run only the fast bundle-stamp check when a recent precommit run already verified the exact tree).
  4. Pin `bob-cli/macos.yml` to `macos-15` (if compatible; avoids `macos-26` congestion while preserving arm64 macOS coverage) and add runner-miss retries so master and the daily release train (`decisions:bob-cli-releases-ride-a-daily-train`) stop failing on missing runners.
- **Stage 2 — Fast Tests + Escape GitHub's Free `macos-26` Pool (cuts end-to-end verification to 3–8 minutes permanently):**
  1. Accelerate `BobMacCaptureTests` (3–5× faster via compiled/in-process `fake-bob` replacement and event-driven waits replacing fixed `Task.sleep`/`RunLoop.run` delays) and evaluate deterministic-mtime `.build` caching.
  2. Move `bob-mac-capture` off GitHub's congested free `macos-26` pool via Bryan's preferred supply option:
     - **Recommended long-term (fastest, 0% misses, public-repo-safe, lowest 1-year TCO):** Dedicated **always-on M4 Mac mini (16–24 GB RAM, 10-core, $599–$799 one-time)** on Bryan's Tailnet with Xcode 26 + clean worktree/Tart ephemeral execution invoked directly by `Scripts/macos-ci-check` over Tailscale SSH (**2–5 min** end-to-end, warm `.build` cache, zero GitHub queue/quota exposure, never registered as a public GitHub Actions runner; keep GitHub Actions `master` CI as an async public backstop).
     - **Recommended zero-hardware cloud alternative (fastest to deploy, ~$25–$60/mo after Stage 1):** Either **GitHub Team + `macos-26-xlarge`** ($0.102/min, 5-core M2 Pro, 14 GB RAM, dedicated paid pool, keeps repo public with zero security change) **or** make `bob-mac-capture` private (or push precommit snapshots to a private CI mirror) and use **WarpBuild / Blacksmith M4 Pro 6-core** ($0.08/min, ~3–6 min runs, bypasses GitHub's 5-macOS concurrency cap).

---

## 1. Observed Symptoms & Empirical Baseline

### 1.1 Stuck Agents from Screenshot & Live Systems (2026-12-22)

Bryan's screenshot (`image-1.png` on `bob-cli-13a`) captured three `@epic` lanes on `athena` simultaneously stalled in `WATCHING CI`, while `apollo` had three more lanes in the exact same state:

| Agent / Epic | Host | Elapsed in `WATCHING CI` / Total | CI Monitors | What Actually Happened |
| :--- | :--- | :--- | ---: | :--- |
| `bob-cli-12c.1` (`.2`) | `athena` | **12h36m** / 13h17m | Multi-turn (`--1`..`--5`+) | Flaky `CaptureCopyTextSequenceTests`, repeated runner misses, API 403 wiped Run `51052317445` after **both test shards had already passed** (`bob-cli-12c.1.2` note #2). |
| `bob-cli-129.1` (`.land`) | `athena` | **4h17m** / 13h19m | Multi-turn | Phase `.3` hit API 403 on Run `50989214950` and needed 3 attempts on master Run `51025867326`; landing tale then waited hours again for `macos-26` CI. |
| `bob-cli-125.1` (`.6`) | `athena` | **5h08m** / 14h53m | Passive watch | Epic *intended* to shorten CI waits; phase `.6` waited 5+ hours just to observe 5 green post-split runs on `bob-mac-capture` and only got **4** (`bob-cli-125.1.6` note #3). |
| `bob-cli-11y.land` | `apollo` | **7.84h+** (still running) | 4 monitors | Run `51004333362` killed by 90m deadline 5m before finishing; Run `51027898052` **PASSED** (143.6m) then discarded after non-Swift master move (`4a612e40`/`16cfba19`); Run `51060671461` killed by API 403; Run 4 (`yvxrsb4vq7k0`) still queued after 159m. |
| `bob-cli-12d.1.4` | `apollo` | **6.02h+** (still running) | 4 monitors | Gate 1 (`51032513757`): 3 attempts, 0 runners (159m); Gate 2 (`51065017264`): API 403 then manual `package` watch passed (154m); rebased onto disjoint commit `73bb5e6f` (changing tree SHA); landed Run `51111239483` passed `test (1/2)`, missed `test (2/2)` & `package`, and `macos-ci-check` threw away `test (1/2)` with bare `gh run rerun`. |
| `bob-cli-122.10` | `apollo` | **4.29h** | 4 monitors | Two exit-2 retries before two green passes. |

### 1.2 Org-Wide macOS Runner Consumption (`bobs-org`, 2026-12-22 00:00–17:30 UTC)

Deduplicating copied sibling jobs across workflow run attempts (`repos/<repo>/actions/runs/<id>/attempts/<n>/jobs`) across every active `bobs-org` repository over 17.5 hours gives the exact org-wide macOS footprint:

| Repo / Workflow (Branch) | Runs | Unique Mac Job Attempts | Actually Ran | 0-Step Cancelled | Still Active | Runner-Minutes Consumed | Queue-Minutes (Ran Jobs Only) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `bob-mac-capture / CI (ci/*)` | 48 | 130 | 57 | 65 | 8 | **1,300 m** (55.7%) | 1,446 m |
| `bob-mac-capture / CI (master)` | 16 | 34 | 18 | 10 | 6 | **482 m** (20.6%) | 381 m |
| `bob-cli / macOS (master)` | 10 | 14 | 7 | 5 | 2 | 203 m (8.7%) | 181 m |
| `bob-cli / Mac build (master)` | 23 | 18 | 7 | 8 | 0 | 158 m (6.8%) | 165 m |
| `bob-cli / macOS (ci/*)` | 4 | 8 | 4 | 4 | 0 | 116 m (5.0%) | 108 m |
| `bob-cli / Release (ci/* + master)` | 2 | 4 | 3 | 1 | 0 | 76 m (3.3%) | 95 m |
| **Total (`bobs-org`)** | **103** | **208** | **96** | **93** | **16** | **2,336 m (38.9 h)** | **2,376 m (39.6 h)** |

Key structural facts from this table:
- **`bob-mac-capture` drives 76.3% of all macOS runner-minutes** and **78.8%** of all macOS job attempts across `bobs-org`.
- **44.7% of all attempts (49.2% of resolved attempts)** were cancelled with **zero steps executed**.
- **4.0 CI runs per landed commit:** 16 commits landed on `bob-mac-capture/master` while 48 `ci/precommit/*` + 16 `master` = 64 workflow runs fired.

### 1.3 Account Concurrency Cap vs. Global GitHub Pool Exhaustion

Minute-by-minute active-job reconstruction over all 1,050 minutes of 2026-12-22 (`00:00Z`–`17:30Z`) against `bobs-org`'s GitHub Free plan (`plan.name: "free"`, hard cap **5 concurrent macOS jobs**):

| Concurrent Running macOS Jobs | Minutes | Share of Day |
| :---: | ---: | ---: |
| 0 | 68 | 6.5% |
| 1 | 197 | 18.8% |
| 2 | 350 | 33.3% |
| 3 | 311 | 29.6% |
| 4 | 113 | 10.8% |
| **5 (at org cap)** | **11** | **1.0%** |

- **Mean concurrency:** **2.23 / 5 slots** (consistent with `bob-cli-125.1.6` note #3's independent 2.7/5 measurement over the busier 06:00–17:20Z window).
- Live snapshot at 17:32Z: **17 active/queued macOS jobs** across `bob-mac-capture` (7 runs) and `bob-cli` (1 run), yet **only 1** was actually running while the rest sat queued with GitHub's annotation:
  > `Due to capacity constraints, jobs targeting macOS arm64 runners may experience longer queue times.`  
  > `The job was not acquired by Runner of type hosted even after multiple attempts.`
- **Critical implication:** Upgrading `bobs-org` to **GitHub Team** while staying on standard `macos-26` would fix **nothing** — both Free and Team cap macOS at **5** concurrent jobs and share the exact same congested standard `macos-26-arm64` MacCloud pool.

---

## 2. The Six-Layer Multiplicative Failure Stack

```mermaid
---
title: "Why does a 33-minute Mac suite take 6 to 14 hours?"
accTitle: "Multiplicative failure loops in Mac Capture CI"
accDescr: "Shows how congested macos-26 runners, three-job sharding, macos-ci-check bugs, and rebase invalidation compound into multi-hour waits."
config:
  layout: dagre
  flowchart:
    rankSpacing: 22
    nodeSpacing: 24
    wrappingWidth: 195
---
flowchart TD
  PUSH["`**Push snapshot**<br/>3 macos-26 jobs`"]
  POOL["`**Congested pool**<br/>42-56% miss / job`"]
  FAIL["`**403 or 90m kill**<br/>Aborts gate; new turn`"]
  P3{{"`**All 3 acquire?**`"}}
  RERUN["`**Whole-run rerun**<br/>Drops green shard`"]
  PASS["`**Green precommit**<br/>Master moves in queue`"]
  REBASE["`**Exact-tree rebase**<br/>Repeat + --landed`"]

  PUSH ==> POOL
  POOL -.->|"quota / timeout"| FAIL
  FAIL -->|"re-push"| PUSH
  POOL --> P3
  P3 -->|"No (91%)"| RERUN
  RERUN -->|"re-queue 3"| POOL
  P3 -->|"Yes (9%)"| PASS
  PASS -->|"SHA changed"| REBASE
  REBASE -->|"re-check"| PUSH

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class PUSH,PASS focus
  class P3 decision
  class POOL,RERUN,FAIL,REBASE risk
```

*Three compounding retry loops — $p^3$ runner-acquisition misses plus whole-run reruns, 403/90m gate aborts, and exact-tree rebase invalidations — multiply a 33-minute test suite into 6 to 14 hour agent runs.*

### Layer 1: Global `macos-26-arm64` Runner Scarcity
Both `bob-mac-capture` (`runs-on: macos-26`) and `bob-cli` (`runs-on: macos-latest`) resolve to the exact same GitHub image (`Image: macos-26-arm64`, macOS 26.7.3, Xcode 26.6, Swift 6.3.3, 3-core M1, 7 GB RAM). Because `macos-latest` transitioned to `macos-26` in mid-2026, all default public macOS CI traffic lands on this pool. Under load, GitHub cancels individual jobs after ~15–60 minutes of queuing without assigning a runner.

### Layer 2: Why the 3-Job Split (`4a612e40`) Made Wall Time 1.75× Worse
Epic `bob-cli-125.1` (`plan:202612/shorter_ci_waits.md`, phase `.3`) split `bob-mac-capture/.github/workflows/ci.yml` into three parallel `macos-26` jobs (`test (1/2)`, `test (2/2)`, `package`) to cut ideal execution time from ~33m to ~17m. Under real runner scarcity, the split backfired on every metric:

| Metric | Old 1-Job Layout (`macOS 26 SwiftPM`) | New 3-Job Layout (`4a612e40`) | Net Impact |
| :--- | :--- | :--- | :--- |
| Concurrent `macos-26` slots needed per run | **1** | **3** (60% of entire org cap) | **3× slot pressure** |
| Total macOS compute per passing run | **33.0 min** (Run `51060269804`) | **42.0–48.0 min** (Run `51054118440`: 13.6 + 17.6 + 10.8m) | **+27–45% more compute** (3 cold Swift builds!) |
| Confirmed per-job runner-miss rate (Dec 22) | 13 / 31 (**41.9%**) | 44 / 79 (**55.7%**: `1/2` 45.8%, `2/2` 51.9%, `pkg` 67.9%) | Worse per job |
| Attempt-1 full-run acquisition probability | $p = \mathbf{58.1\%}$ | $p^3 = 0.443^3 = \mathbf{8.7\%}$ | **6.7× less likely to succeed on attempt 1** |
| Median green precommit wall time (Dec 22) | **76m 23s** (8 runs; normal days 33.9m) | **133m 22s** (3 runs; target was 17m) | **+75% slower (nearly 2× worse!)** |

With 3 independent jobs and $p = 0.443$, the probability that **at least 2 jobs miss** on attempt 1 is $3p(1-p)^2 + (1-p)^3 = \mathbf{58.6\%}$ — directly triggering Layer 3's worst bug.

### Layer 3: Four Compounding Bugs in `Scripts/macos-ci-check`

Both `bob-mac-capture/Scripts/macos-ci-check` and `bob-cli/scripts/dev/macos-ci-check` (kept byte-identical) contain four bugs that turn transient runner/API hiccups into multi-hour restarts:

1. **Whole-workflow rerun discards already-green jobs (`Scripts/macos-ci-check`, lines 1495–1497):**
   ```python
   requests: list[tuple[bool, list[str]]] = [(False, [track.run_id])]
   if len(missed) == 1:
       requests.insert(0, (True, ["--job", text_of(missed[0], "databaseId")]))
   ```
   When 2 or more jobs miss a runner, `len(missed) != 1`, so `macos-ci-check` executes bare `gh run rerun <run_id>` (without `--failed`). Observed live on `bob-cli-12d.1.4` Run `51111239483`: `test (1/2)` had **already passed** (14.8m of macOS compute), `test (2/2)` and `package` missed runners, and `macos-ci-check` ran `gh run rerun 51111239483` — discarding `test (1/2)` and re-queuing all 3 `macos-26` jobs back to $p^3 = 8.7\%$. Yet `bob-cli-125.1.3` note #5 empirically confirmed on Run `50987190319` (attempts 2, 3, 5, 6) that **`gh run rerun <run_id> --failed` selects runner-missed cancelled jobs while preserving green siblings**.

2. **HTTP 403 rate-limit exhaustion misclassified as auth failure + 10s unconditional polling storm (`lines 176–185`, `615–627`, `272`):**
   - `AUTH_MARKERS` includes `"http 403"` and `classify_gh_error()` checks `AUTH_MARKERS` before `TRANSIENT_MARKERS`.
   - Every live watcher calls `gh run view --json ...,jobs` every **10 seconds** (`BOB_MACOS_CI_POLL_SECONDS=10`), spending **2 REST calls per poll = 720 calls/hr per watcher** against Bryan's single shared 5,000/hr OAuth quota across `athena` + `apollo` + SASE tooling. Live observation during this investigation showed real consumption at **~70 REST calls/min (~4,200/hr)**, pushing quota to zero every hour.
   - **Subtle GitHub API gotcha confirmed empirically:** `gh api rate_limit` returned `used=635, reset=1797961920` while `gh api -i repos/bobs-org/bob-mac-capture/actions/runs/51054118440` and `gh api -i user` simultaneously returned `used=3473..3479, reset=1797962692` — matching `bob-cli-125.1.3` note #2's observation that `/rate_limit` reported 4,988 left while every real API call returned `403 API rate limit exceeded`. Recovery **must** parse `X-RateLimit-Reset` / `Retry-After` from the failing 403 response itself, never `/rate_limit`.
   - When quota hits 0, **every active `macos-ci-check` exits 2 simultaneously** (`"gh is not authenticated"`), **fails to cancel its own queued run** (also 403), leaves orphaned `ci/precommit/*` runs clogging the macOS pool, and triggers follow-up agent turns that push *new* runs.
   - **Empirically verified fix:** Both `/repos/.../actions/runs/{id}` and `/repos/.../actions/runs/{id}/jobs` return weak `ETag`s (`W/"..."`). Sending `If-None-Match: <etag>` returned `HTTP/2.0 304 Not Modified` with **`+0` increment to `X-RateLimit-Used`** (`3479 -> 3479 -> 3479`). Switching to conditional ETag polling + 30s queued / 15s running cadence cuts REST quota usage by **>95%** (720 → ~10 calls/hr per watcher).

3. **90-minute total deadline counts queue time and kills healthy in-progress runs (`line 269`):**
   `BOB_MACOS_CI_TOTAL_SECONDS=5400` starts at push time. Run `51004333362` (`bob-cli-11y.land`) queued 59 minutes, ran 32 minutes of a 37-minute job, and was **cancelled by its own `macos-ci-check` 5 minutes before finishing**, wasting 90 minutes and forcing a full rerun. Agents now ad-hoc override `BOB_MACOS_CI_TOTAL_SECONDS=14400` or `21600`.

4. **Destructive cleanup throws away partial progress on exit 2 (`clean_up()`, `lines 1775–1808`):**
   When `MAX_RETRIES = 2` exhausts with 2 of 3 jobs already green (e.g., Run `51083552723` after 166.8m; Run `51052317445` after 137.6m), `macos-ci-check` cancels the run and deletes `refs/heads/ci/precommit/<id>`. The next agent turn cannot retry the one missing job; it must push a fresh snapshot and restart all 3 jobs from scratch.

### Layer 4: Policy & Workflow Multiplication (Double-CI + Rebase Livelock)
- **No `concurrency:` group on `bob-mac-capture/ci.yml`:** Unlike `bob-cli/macos.yml`, `bob-mac-capture` never coalesces superseded `master` pushes (at 17:32Z, master runs `#1741` and `#1742` were queued simultaneously).
- **No path filtering:** Docs-only commits (`16cfba19 docs(agents): ...`, `ddd17efb docs(pickers): ...`) trigger all 3 `macos-26` jobs — Run `#1727` (`16cfba19`) burned **42.0 macOS runner-minutes** and **69.2 minutes** wall time compiling and testing unchanged Swift!
- **Precommit + `--landed` duplication:** Even when a `ci/precommit/*` run passes and `master` has not moved, pushing to `master` **still triggers a full 3-job `ci.yml` run** on GitHub Actions (clogging the pool for every other agent), and agents' `--next` prompts still check master's `package` job because `--landed` warns *"only the files matched: this does not verify the landed commit's bundle stamp"*.
- **Rebase-and-recheck livelock:** While an agent waits 2+ hours for precommit CI, another agent lands on `master`. Rebasing changes the git tree SHA — even when zero Swift files overlap (or `master` only changed docs/CI, as on `bob-cli-11y.land` after `4a612e40` + `16cfba19`, and `bob-cli-12d.1.4` after `73bb5e6f`). Because `AGENTS.md` / `sase/sase.yml` only waives `--landed` on an **exact tree SHA match** (and `bob-cli-ti`'s clean-rebase validity rule was never merged), waiting agents repeatedly re-enter the 2-hour queue.

### Layer 5: Unoptimized Serial Swift Tests & Cold Builds Inside `bob-mac-capture`

Profiling all 7,018 tests from Run `#1727` (`51054118440`, `test-shard-1/report.json` + `test-shard-2/report.json`) and step timings:

| Step / Test Module | Duration (Run `51054118440`) | Share / Root Cause |
| :--- | ---: | :--- |
| `package / Check scripts` | **97.0s** (1.6m) | 100% pure Python (`Scripts/test_*.py`); zero reason to occupy a `macos-26` runner. |
| `package / Lint Swift formatting` | **40.0s** (0.7m) | `swift format lint`; already runs on Linux in `just portable-check`. |
| `package / Bundle` | **440.0s** (7.3m) | Cold `-c release` (WMO) build of `BobMacCapture` (110k LOC + 98k LOC core); zero build cache. |
| `package / Install and reinstall` | **45.0s** (0.8m) | Builds `BobMacCaptureInstallHelper` (release) + 3 staged installs/relaunch checks. |
| `test (1/2) / Build` | **281.0s** (4.7m) | Cold debug build of all products + 4 test targets (416k LOC Swift total). |
| `test (2/2) / Build` | **419.0s** (7.0m) | **100% duplicate** cold debug build of the exact same targets on a 2nd Mac VM. |
| **`BobMacCaptureTests` (3,251 tests)** | **1,026.3s (17.10m)** | **92.8% of all test time**, run **serially on 1 core** of a 3-core runner! |
| `CaptureCoreTests` (3,112 tests) | 57.3s (0.96m) | Portable; fast (already runs on Linux). |
| `RefsCoreTests` (639 tests) | 22.3s (0.37m) | Portable; fast (already runs on Linux). |
| `BobMacCaptureInstallHelperTests` (16) | 0.0s | Negligible. |

**Why `BobMacCaptureTests` burns 17.1 minutes on 1 core:**
1. **Single-core serial execution:** `Scripts/ci-test-shards` runs one serial `swift test --skip-build --filter ...` process per VM, leaving 2 of the 3 M1 cores idle. Our static isolation audit across all 207 files (116,556 LOC) of `BobMacCaptureTests` shows **intra-runner multi-process parallelism is nearly free to unlock**:
   - `NSPasteboard.general`: **0** hits; `NSApp.activate` / `frontmostApplication` / `CGWindowList` / `AXUIElement`: **0** hits; `HotKeyRegistryTests`: already uses `FakeHotKeyRegistrar` (no real Carbon hotkeys); `/tmp/...` strings: dummy fixture paths, not shared temp files.
   - Only **2 shared-state files** need isolation: `CaptureFileUnderPanelTests.swift` (5 `UserDefaults.standard` calls → switch to `UserDefaults(suiteName:)` like `CapturePanelTitleLayoutTests`) and `SnoozeWakePresenceSourceTests.swift` (3 `DistributedNotificationCenter.default()` calls → isolate or run in a 5s serial tail alongside the 3 `isKeyWindow`/`makeKeyAndOrderFront` files: `RefsInspectorScrollTests.swift`, `SettingsScrollContainerTests.swift`, `SaseDirectiveExpansionTests.swift`).
2. **7,851-line Bash `Tests/Fixtures/fake-bob` (304 KB, referenced in 116 test files):** Forks `bash` (and in 14 code paths, `python3`) on every simulated `bob` call (~50–150ms per spawn on macOS).
3. **466 `Task.sleep(...)` + 48 `RunLoop.run(...)` wall-clock waits:** Including 123× 20ms `waitUntil` polling loops, 40× 100ms, 34× 500ms, 32× 200ms, 28× 300ms, 26× 400ms, 9× 1.2s, 7× 1.5s, and 4× 2.5s. Top offenders from `report.json`:
   - `RefsPanelModelTests`: **64.1s** (217 tests, 44 `Task.sleep` calls)
   - `CapturePanelModelTests`: **49.4s** (300 tests)
   - `CaptureTookHostedPanelTests`: **46.5s** (**15 tests = 3.10s/test!**)
   - `RefsLibraryTests`: **43.8s** (52 tests, 13 `Task.sleep` calls)
   - `CaptureSeparatorToggleTests`: **29.4s** (82 tests, 28 `Task.sleep` calls)
   - `CaptureAliasTipPanelTests`: **28.6s** (29 tests)
   - `SaseShortcutHostedTests`: **28.4s** (15 tests = 1.89s/test)
   - `CapturePanelTitleLayoutTests`: **17.34s in 1 single test** (`testTitleGeometryAndMetricsInEveryState` calls `settlePanel` 36+ times, spinning `RunLoop.current.run(until: +0.05..0.1s)` in a loop).

### Layer 6: Cross-Repo Contention From `bob-cli`
`bob-cli` targets `runs-on: macos-latest` → `macos-26-arm64` in `macos.yml` (2 jobs × 27–31m = ~58m), `mac-build.yml` (1 job × 21m, with auto-retry), and `release.yml` (2 jobs × 28m). On Dec 22, `bob-cli` consumed **553 macOS runner-minutes** (23.7% of org total) on the exact same congested `macos-26-arm64` pool. Furthermore, `bob-cli/macos.yml` lacks `mac-build.yml`'s runner-miss retry job, causing **3 of 9 master pushes** (`51029130133`, `51060897052`, `51092541101`) and **today's scheduled Release train (`51101403344`)** to fail purely from missing hosted runners.

---

## 3. Solution Architecture: Making Agents Fast Without Sacrificing Reliability

Every recommendation below preserves **100% of test, lint, bundle, launch-signpost, and install-reinstall coverage** — no test is skipped, weakened, or deleted.

```mermaid
---
title: "How does the proposed pipeline cut Mac wait times?"
accTitle: "Current 3-job workflow versus proposed 1-job fast path"
accDescr: "Side-by-side comparison of today's 3-runner double-run pipeline against the proposed 1-runner parallel job with ETag polling and optional dedicated M4 runner."
config:
  layout: dagre
  flowchart:
    rankSpacing: 18
    nodeSpacing: 16
    wrappingWidth: 220
---
flowchart LR
  subgraph TODAY["Today (42-48 Mac-min x 4 runs/commit)"]
    direction TB
    T1["`**Precommit snapshot**<br/>3 cold macos-26 jobs`"]
    T2["`**10s polling & reruns**<br/>Hits 403 & drops green jobs`"]
    T3["`**Rebase + master CI**<br/>3 more macos-26 jobs`"]
    T4["`**133m median precommit**<br/>6 to 14h agent cycles`"]
    T1 --> T2 --> T3 --> T4
  end
  subgraph NEXT["Proposed (1 Mac job + fast runner path)"]
    direction TB
    N1["`**Ubuntu pre-check (2m)**<br/>Python tests + path filter`"]
    N2["`**1 Mac job (parallel)**<br/>1 build + 2-3 shards + bundle`"]
    N3["`**ETag 304 + --failed**<br/>0 quota cost; keeps green`"]
    N4["`**15-22m hosted; 3-6m M4**<br/>Clean rebase keeps gate`"]
    N1 -.->|"Swift changed"| N2
    N2 --> N3 --> N4
  end
  TODAY ~~~ NEXT

  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class T1,T2,T3,T4 risk
  class N1,N2,N3 focus
  class N4 outcome
  class N1 proposed
  class N2 proposed
  class N3 proposed
  style TODAY fill:none,stroke:#C0392B
  style NEXT fill:none,stroke:#2E7D4F
```

*Collapsing three Mac jobs into one parallel-shard Mac job behind an Ubuntu pre-check, fixing `macos-ci-check` polling/reruns, and optionally moving off GitHub's free `macos-26` pool cuts agent waits from hours to minutes with zero coverage loss.*

### 3.1 Stage 1 — Immediate Software, Workflow & Policy Fixes ($0, Ship Immediately)

These fixes are valuable under **every** runner architecture (GitHub Free, paid cloud runners, or local M4 Mac mini) and should land first so they stop the bleeding today:

1. **Harden `Scripts/macos-ci-check` (and byte-identical `bob-cli/scripts/dev/macos-ci-check`):**
   - **Conditional `ETag` polling + adaptive interval:** Poll `/repos/<repo>/actions/runs/<id>` via `gh api -i` with `If-None-Match: <etag>`. On `304 Not Modified`, spend **0** REST quota and skip `/jobs`. Fetch `/jobs` (also with `If-None-Match`) only when the run changes. Default poll cadence: **30s while `queued`**, **15s while `in_progress`**. Add random ±20% jitter so concurrent agents don't synchronize bursts.
   - **Rate-limit 403 classification before auth:** In `classify_gh_error()`, detect `"api rate limit exceeded"` and `"secondary rate limit"` **before** `AUTH_MARKERS`. Parse `X-RateLimit-Reset` or `Retry-After` from the failing response headers (never `/rate_limit`), sleep until reset + jitter (capped by deadline), and retry cleanly.
   - **Partial rerun for 2+ missed jobs:** Replace bare `gh run rerun <run_id>` with `gh run rerun <run_id> --failed` whenever `len(missed) >= 2` (keeping `--job <id>` for `len(missed) == 1`). Fall back to whole-run rerun only if GitHub refuses `--failed`. Never discard green shards.
   - **Decouple queue deadline from execution deadline:** Introduce `BOB_MACOS_CI_QUEUE_SECONDS` (default `14400` / 4h) and `BOB_MACOS_CI_RUN_SECONDS` (default `5400` / 90m counted from when the first required job leaves `queued`). Never cancel an actively progressing run solely because it sat in the queue.
   - **Preserve partial progress & raise retry cap for runner misses:** Raise `MAX_RETRIES` from `2` to `5` (runner misses consume 0 compute and cost nothing to retry) and add `--resume <run_id>` (or skip deleting `ci/precommit/*` when some jobs already passed and exit is due solely to runner unavailability) so follow-up turns resume instead of restarting from scratch.

2. **Collapse `bob-mac-capture/.github/workflows/ci.yml` from 3 `macos-26` Jobs to 1 `macos-26` Job + 1 `ubuntu-latest` Job:**
   - **Job 1 — `scripts` (`ubuntu-latest`, ~1–2 min):** Runs `just check-scripts` (all 5 Python suites + `bash -n`, currently wasting 97s on `macos-26`), `Swift format lint` (or keep 40s on macOS if Swift 6 setup on Ubuntu exceeds 40s), and a path classifier (`dorny/paths-filter` or `git diff`) outputting `needs_mac: true|false` (false when only `docs/**`, `AGENTS.md`, `*.md`, or `Scripts/docs*` changed).
   - **Job 2 — `macos` (`macos-26`, 1 VM, ~19–22 min execution):** Skipped when `needs_mac == 'false'` (docs-only commits go green in **~1.5 min** on Ubuntu with **0** macOS compute!). Otherwise:
     1. Single `Scripts/xcode-swift.sh build --build-tests` (**~5m**, eliminating the 7m duplicate compile).
     2. Run **2–3 test shards concurrently on the same 3-core `macos-26` runner** using an updated `Scripts/ci-test-shards run-parallel --workers 2` (or `3`), after fixing `CaptureFileUnderPanelTests.swift` (`UserDefaults(suiteName:)`) and running the 4 WindowServer/DistributedNotification test classes in a ~5s serial tail. Keep the exact completeness proof (`discovered == union(ran)` with zero overlap/omissions) and per-worker 20-min watchdog + hang sampling + combined `render-fixtures` upload. Cuts test wall time from 18.8m serial to **~7–9m on ONE VM**!
     3. Run `Bundle` (`Scripts/bundle.sh --identity "-"`), `Verify plist and signature`, `Launch smoke test`, and `Install and reinstall` in the same job (**~7.5m**).
   - **Add `concurrency:` coalescing on `master`:**
     ```yaml
     concurrency:
       group: ci-${{ github.event_name == 'push' && github.ref == 'refs/heads/master' && 'master' || github.run_id }}
       cancel-in-progress: false
     ```
     Matches `bob-cli/macos.yml`: an active master run finishes, superseded waiting master runs coalesce to the newest tip, and `ci/precommit/*` runs never cancel each other.
   - **Update `.github/ci-gate.json` in the same commit** so `macos-ci-check` enforces the 1-Mac-job + 1-Ubuntu-job layout cleanly.

3. **Eliminate Double-Testing & the Rebase-and-Recheck Livelock (Policy + `AGENTS.md` + `sase/sase.yml`):**
   - **Adopt clean-rebase precommit validity (`bob-cli-ti`):** Update `bob-mac-capture/AGENTS.md` and `bob-cli/sase/sase.yml` so a green precommit `Scripts/macos-ci-check` **remains valid across a conflict-free rebase onto non-overlapping commits** (or non-Swift master commits). After rebasing cleanly, verify locally (`portable-check`, Mac scratch `bundle.sh` + `typecheck-tests`), push to `master`, and let `--landed` verify `master` — **never** re-enter a second precommit CI loop unless a Swift conflict was resolved or a shared Swift contract changed.
   - **Avoid wasted `master` test runs for already-verified trees:** When a `master` commit's git tree SHA already passed a `ci/precommit/*` run within 24 hours, `master`'s `macos` job can still run the fast `Bundle` + `Verify plist and signature` + `Launch smoke test` + `Install and reinstall` (~8m, certifying the landed `BobDisplayVersion`/`BobGitCommit`/`CFBundleVersion` stamp) while skipping redundant re-execution of the 7,018 tests (or skip nothing once Stage 2 brings total execution down to 3–6 minutes!).
   - **Keep `--landed` non-blocking when `master` tree matches:** Clarify in agent prompts and `AGENTS.md` that when `--landed` reports a verified file match, agents do **not** manually spawn a second monitor for `master`'s `package` job unless they edited `Scripts/build-version`, `Resources/Info.plist`, `Scripts/bundle.sh`, or `Scripts/install.sh` (master CI runs asynchronously as a backstop).

4. **Relieve `bob-cli` Contention on `macos-26-arm64`:**
   - **Pin `bob-cli/macos.yml` (and verify `mac-build.yml` deployment target) to `macos-15`:** `bob-cli` is a Rust CLI with no macOS 26 SDK requirement; moving it off `macos-latest` (`macos-26-arm64`) onto `macos-15` immediately shifts **553 macOS runner-minutes/day** onto a less congested Apple Silicon image while keeping full Apple Silicon macOS test coverage. (Verify `Swatinem/rust-cache` keys and Bash 5 install on a `ci/**` probe first.)
   - **Add runner-miss `retry` to `bob-cli/macos.yml`:** Copy `mac-build.yml`'s confirmed-runner-miss retry pattern (bounded to 3–4 attempts on `master`), eliminating the 3/9 false-red master runs and protecting the daily release train (`decisions:bob-cli-releases-ride-a-daily-train`).

### 3.2 Stage 2A — Cut `bob-mac-capture` Execution Time 3–5× (Zero Coverage Loss)

Even before changing runners, three high-leverage engineering improvements shrink total macOS compute from **~21 min (Stage 1) → ~6–10 min**:

1. **Replace `Tests/Fixtures/fake-bob` (7,851-line Bash script) with an in-process stub + compiled helper:**
   - Introduce a `BobProcessRunning` protocol behind `BobProcessClient` so model/panel tests (`RefsPanelModelTests`, `CapturePanelModelTests`, `CaptureTookHostedPanelTests`, etc.) invoke an **in-process Swift fixture router** (~0.01ms vs ~100ms per `bash` + `python3` fork).
   - Keep `BobProcessClientTests` (and a small hosted smoke subset) exercising real `Process` spawning so subprocess/pipe/cancellation/stderr semantics remain 100% covered.
   - Where a real executable path is still needed, compile a small Swift fixture helper target in SwiftPM (starts in ~2ms vs ~80–150ms for 7,851-line bash + python3).
2. **Eliminate arbitrary `Task.sleep` and `RunLoop.run` sleeps in `BobMacCaptureTests`:**
   - Replace the 123× 20ms polling `waitUntil` copies with a shared async condition-observation helper (or 1–2ms backoff) and inject a zero-delay test clock/debounce into `CapturePanelModel`, `RefsPanelModel`, and `CapturePanelTitleLayoutTests` (`settlePanel` alone causes 17.34s in one test).
   - Expected test CPU reduction: **1,026s → ~200–350s** (**~1.5–2.5 min** across 2–3 parallel workers on M1, **<1 min** on M4!).
3. **SwiftPM `.build` caching with deterministic mtimes:**
   - `bob-mac-capture/Package.swift` has **zero external dependencies**, and `shorter_ci_waits.md` skipped `.build` caching only because `actions/checkout` resets mtimes to `now()`.
   - Restoring git-commit mtimes (`git-restore-mtime` before `swift build`, touching only files changed relative to the cached base commit) + `actions/cache` on `.build` (saved only on `master` so scratch branches never evict `master`'s cache, matching `bob-cli/ci.yml`'s `save-if`) avoids recompiling unchanged targets (`CaptureCore` 79k LOC, `RefsCore` 20k LOC, and ~200 unchanged test files) on single-feature diffs. Validate incrementally on a `ci/**` branch to confirm llbuild cache hit rate before keeping.

### 3.3 Stage 2B — Escape GitHub's Congested Free `macos-26` Pool (Supply-Side Comparison)

Stage 1 cuts expected wall time dramatically, **but cannot eliminate GitHub's upstream MacCloud `macos-26` capacity crunches** (a single job still faces ~20–42% acquisition misses and 15–50 min queues whenever GitHub's global free pool saturates). Below is the complete, honest comparison of the four supply-side architectures — evaluated **after Stage 1** (~16–20 commits/day × ~15–20m on M1, or ~4–7m on M4 Pro):

| Option | Hardware & Pool | Expected End-to-End Gate Time (after Stage 1 / +2A) | Miss Rate | Public-Repo Security | Cost | Key Trade-offs |
| :--- | :--- | :--- | :---: | :--- | :--- | :--- |
| **Option 1: Stay on GitHub Free `macos-26`** | 3-core M1, 7 GB (shared free pool; 5 org cap) | **25–65m** (crunch) / **20–25m** (normal); **12–20m** after 2A | 20–42% during crunches (1 job vs 3 = 6.7× better) | Safe (ephemeral GitHub-hosted) | **$0** | Zero cost, zero ops; still exposed to global Azure MacCloud outages & multi-hour spikes. |
| **Option 2: GitHub Team + `macos-26-xlarge`** | 5-core M2 Pro, 14 GB (dedicated paid pool; still **5** macOS org cap!) | **12–16m** (cold) / **6–9m** (after 2A); ~1–3m queue | Near 0% (dedicated pool) | **Safe on public repos** (GitHub-hosted; no self-hosted exposure) | $4/mo Team + **$0.102/min** → **~$35–$85/mo** (~15m × 16/day × 22d = 5,280m? Note: at 15m × 15 runs/day = 225m/day = $23/day if run on *every* commit; **~$60–$180/mo** after Stage 2A's 5m runs!) | 1-line YAML change (`runs-on: macos-26-xlarge`); keeps repo public. Still bounded by 5 concurrent macOS jobs and per-minute billing scales with agent velocity! |
| **Option 3: Third-Party Managed macOS Runners (WarpBuild / Blacksmith / Cirrus)** | M4 Pro 6-core / 14 GB (WarpBuild/Blacksmith) or 4-core / 16 GB (Cirrus) | **5–8m** (cold) / **3–5m** (after 2A); ~10–30s queue | **~0%** (bypasses GitHub's 5-macOS cap!) | **Must NOT expose to untrusted public PRs!** Make `bob-mac-capture` private **or** run precommit on a private CI mirror repo. | WarpBuild/Blacksmith: **$0.08/min** (~$50–$120/mo after 2A); **Cirrus Runners: $150/mo flat unlimited** per 4-core M4 Pro runner ($300/mo for 2). | Huge speedup (M4 Pro + persistent cache + zero 5-job cap). Cirrus flat rate caps spend even at high agent volume. Requires private repo or private CI mirror for security. |
| **Option 4: Dedicated Local/Tailnet M4 Mac mini + Direct SSH / Tart Gate** *(Recommended End-State)* | **M4 Mac mini** (10-core CPU, 16–24 GB RAM, 512 GB SSD) on Bryan's Tailnet with Xcode 26 | **3–6m** (Stage 1) / **1.5–3m** (Stage 2A, warm `.build` + 4–6 parallel workers!); **0s queue** | **0%** (zero GitHub dependency!) | **100% safe with public repos!** Invoked directly by `Scripts/macos-ci-check` over Tailscale SSH (never registered as a GitHub Actions self-hosted runner!). | **$599 (16 GB) – $799 (24 GB) one-time** (~$0/mo ongoing; pays for itself in 4–5 months vs Cirrus/GitHub paid minutes). | Eliminates GitHub queues, runner misses, API quota, and per-minute cloud bills permanently. Also unlocks fast local `bob-cli` macOS builds/tests (off Bryan's 8 GB MacBook!). GitHub Actions `master` CI stays as an async public verification backstop. |

> **Why Bryan's existing `mac` laptop cannot serve as Option 4:** Prior research (`research:202612/mac_install_compile_time/mac_install_compile_time.md`) established that Bryan's existing MacBook has **8 GB RAM**, runs Obsidian interactively, only has Command Line Tools (no full Xcode / `XCTest`), and sleeps/goes offline. A dedicated always-on 16–24 GB M4 Mac mini avoids all four constraints.

#### How Option 4 Works Without Sacrificing Clean-Room Reliability
A common concern with local/SSH build machines is dirty-state drift ("works on my Mac mini, fails on clean CI"). Two clean mechanisms preserve clean-room fidelity:
1. **Tart ephemeral macOS 26 VMs** (open-source by Cirrus Labs, native Apple Virtualization.framework) **or** locked per-job clean git worktrees (`git archive` into a fresh temp dir + read-only shared `.build` seed copy) — every `Scripts/macos-ci-check` invocation starts from a verified clean tree, runs the full `xcode-swift.sh build --build-tests` + parallel `ci-test-shards` + `bundle.sh` + launch signpost + temp-`HOME` `install.sh` suite, and tears down cleanly.
2. **GitHub Actions `master` CI remains enabled as an asynchronous public audit/backstop** (1 coalesced `macos-26` job), catching any environment drift without blocking every agent turn for hours. Agents pass precommit on the Mac mini in **2–5 minutes**, land on `master`, and close without waiting on GitHub's congested `macos-26` queue (with `Scripts/macos-ci-check --github` always available as an override for release/workflow changes).

---

## 4. Concrete Action Plan & Decision Points for Bryan

### Phase 1 — Immediate Relief (Zero $, Land Now)
1. **Fix `Scripts/macos-ci-check` (both `bob-mac-capture` and `bob-cli`, keep byte-identical + unit tests):**
   - Switch status polling to `gh api -i` with `If-None-Match` ETag caching (`304 Not Modified` = 0 quota) and adaptive 30s queued / 15s running cadence with jitter.
   - Classify rate-limit 403s (`API rate limit exceeded`, `secondary rate limit`) before `AUTH_MARKERS`, sleeping until the response's `X-RateLimit-Reset` / `Retry-After`.
   - Use `gh run rerun <run_id> --failed` when 2+ jobs miss a runner (keep `--job` for 1 miss).
   - Separate `BOB_MACOS_CI_QUEUE_SECONDS` (default 14400s) from `BOB_MACOS_CI_RUN_SECONDS` (default 5400s from first job start).
   - Raise runner-miss `MAX_RETRIES` to 5 and add `--resume <run_id>` so partial green jobs are never thrown away.
2. **Collapse `bob-mac-capture/.github/workflows/ci.yml` + `.github/ci-gate.json`:**
   - Add `scripts` job on `ubuntu-latest` (`just check-scripts` + path filter `needs_mac`).
   - Collapse `test (1/2)`, `test (2/2)`, `package` into **one `macos-26` job** running 1 build + 2–3 parallel `Scripts/ci-test-shards` workers (after isolating `CaptureFileUnderPanelTests.swift` and serializing the 4 WindowServer/DistributedNotification classes) + `Bundle` + `Verify` + `Launch smoke test` + `Install and reinstall`.
   - Add `master` `concurrency:` coalescing (`cancel-in-progress: false`).
3. **Update `bob-mac-capture/AGENTS.md` and `bob-cli/sase/sase.yml` (regenerate via `sase memory init`):**
   - Adopt `bob-cli-ti`: a green precommit gate survives conflict-free rebases onto non-overlapping commits; stop forcing repeat precommit runs when `master` advances on disjoint/docs files.
   - Clarify that a verified tree match on `--landed` ends the wait without a manual second `package` watch unless bundle-stamp scripts changed.
4. **Update `bob-cli/.github/workflows/macos.yml`:**
   - Probe moving `macos-latest` → `macos-15` on a `ci/**` branch; land if green and faster to acquire.
   - Add `mac-build.yml`'s runner-miss `retry` job so `master` pushes and the daily `release.yml` train (`decisions:bob-cli-releases-ride-a-daily-train`) recover automatically from missing runners.

### Phase 2 — Speed Up the Suite & Choose Runner Supply
5. **Optimize `BobMacCaptureTests` & build caching:**
   - Introduce `BobProcessRunning` protocol / compiled fixture helper to replace the 7,851-line Bash `fake-bob` in unit/model tests (keeping subprocess coverage in `BobProcessClientTests`).
   - Replace fixed `Task.sleep` / `RunLoop.run` waits in top-10 slowest test classes (`RefsPanelModelTests`, `CapturePanelModelTests`, `CaptureTookHostedPanelTests`, `RefsLibraryTests`, `CapturePanelTitleLayoutTests`, etc.).
   - Benchmark `git-restore-mtime` + `actions/cache` for `.build` on a `ci/**` probe.
6. **Supply decision for Bryan (choose one to permanently eliminate GitHub free-pool queues):**
   - **Choice A (Recommended long-term):** Add a dedicated **M4 Mac mini (16–24 GB)** on Tailnet as a clean-tree/Tart SSH target for `Scripts/macos-ci-check`, keeping GitHub `master` CI as an async public backstop (**2–5 min gates, $599–$799 once, 0% misses, public-repo safe**).
   - **Choice B (Zero hardware, fastest to flip on):** Switch `bob-mac-capture` to **Cirrus Runners** ($150/mo flat M4 Pro) or **WarpBuild/Blacksmith** ($0.08/min M4 Pro) via a private repo or private CI mirror (**3–6 min gates, 0% misses**), **or** **GitHub Team + `macos-26-xlarge`** ($0.102/min, keeps repo public, **6–15 min gates**).
   - **Choice C (Zero spend):** Stay on GitHub Free `macos-26` with Phase 1 + Phase 2 test optimizations (**~15–25m normal, ~25–55m during crunches**, down from 133m–12h).

### Verification Metrics (Before vs. After)
Measure over at least 10 consecutive `bob-mac-capture` commits after Phase 1 and Phase 2:
- **Median precommit wall time:** `133m22s` (Dec 22 baseline) → target **`<25m`** (Phase 1 on GitHub Free) / **`<6m`** (Phase 2 on M4).
- **Attempt-1 runner-acquisition survival:** `8.7%` (Dec 22 3-job baseline) → target **`>55%`** (Phase 1 on GitHub Free) / **`~100%`** (Phase 2 off free pool).
- **GitHub REST API calls per active watcher-hour:** `~720/hr` → target **`<20/hr`** (0 rate-limit aborts).
- **CI runs per landed commit:** `4.0` (48 precommit + 16 master for 16 commits) → target **`<=1.5`**.
- **Test coverage parity:** All 7,018+ discovered XCTest cases still execute once per gate (`0` skipped/dropped), plus full release bundle, signature, launch signpost, and install/reinstall checks.

---

## 5. Evidence & References

- **Governing decisions consulted (`sase memory read roster:decisions`):** `decisions:bob-cli-releases-ride-a-daily-train`, `decisions:release-bumps-merge-back`, `decisions:mac-bob-comes-from-ci-builds`, `decisions:mac-capture-is-a-thin-client`, `decisions:capture-keystrokes-have-latency-budgets`.
- **Prior plans & research:** `plan:202612/shorter_ci_waits.md` (`bob-cli-125.1`), `research:202612/mac_install_compile_time/mac_install_compile_time.md`, `bob-cli-ti`, `bob-cli-wf`, `bob-cli-125.1` notes #1–#6, `bob-cli-125.1.3` notes #1–#5, `bob-cli-125.1.6` notes #1–#6, `bob-cli-12c.1.2` notes #1–#2, `bob-cli-12d.1.4` notes #1–#5, `bob-cli-129.1` notes #1–#3.
- **Key source files inspected:** `bob-mac-capture/.github/workflows/ci.yml`, `bob-mac-capture/.github/ci-gate.json`, `bob-mac-capture/Scripts/macos-ci-check`, `bob-mac-capture/Scripts/ci-test-shards`, `bob-mac-capture/Scripts/bundle.sh`, `bob-mac-capture/Scripts/install.sh`, `bob-mac-capture/Tests/Fixtures/fake-bob`, `bob-mac-capture/AGENTS.md`, `bob-cli/.github/workflows/macos.yml`, `bob-cli/.github/workflows/mac-build.yml`, `bob-cli/sase/sase.yml`.
- **Key GitHub Actions runs cited:** `bob-mac-capture` `#1724` (`51051337754`), `#1726` (`51052317445`), `#1727` (`51054118440`), `#1728` (`51060269804`), `#1729` (`51060671461`), `#1730` (`51065017264`), `#1733` (`51076292749`), `#1735` (`51083552723`), `#1741` (`51111239483`), `50987190319`, `50988998085`, `50989214950`, `50996405169`, `51004333362`, `51023408894`, `51025867326`, `51027898052`, `51032513757`; `bob-cli` `#135` (`51101403344`), `#11` (`51060897052`), `#12` (`51076105352`), `#13` (`51092541101`).
- **Mermaid verification:** Both figures rendered cleanly via `@mermaid-js/mermaid-cli@12.0.0` using the PDF-mirroring strict config (`fig1`: 825.8×608 px, fit **79.0%**; `fig2`: 691.7×598 px, fit **94.4%**) and visually inspected as PNGs.
