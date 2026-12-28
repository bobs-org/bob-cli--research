# A standing task for releases: what should you set up?

2026-12-27 · bead `bob-cli-196`

> **Question:** What should I do to create a standing task for daily or weekly releases? And can you set up Gmail
> filters now?

## Short answer

- **You can't create one yet, and you don't need a separate project for it.** `sase-26h` started designing standing
  tasks tonight, and releases are already on its list. Give it the [note below](#what-to-do).
- **Make two, one per package.** bob-cli already ships by itself and needs an agent only when it gets stuck. sase needs
  an agent for every release.
- **bob-cli: keep trying daily, and start an agent after 4 days without a release. sase: weekly.**
- **Start an agent on `bob-cli-14e` now.** That one Mac test has been stopping bob-cli releases, and nobody is working
  on it.
- **Gmail: yes, I can now.** [Details below](#gmail-filters).

## How the two would work

```mermaid
---
title: "Who ships each release, and when does an agent start?"
accTitle: "Two standing release tasks"
accDescr: "bob-cli has a train that tries twice a day by itself. A daily check starts an agent only when no version has shipped for four days, and that agent fixes what blocks the train. sase has no automatic release yet. When no version has shipped for eight days, an agent freezes and rehearses one commit, Bryan approves, and the release workflow publishes. Both runs end by linking the new version, and the standing task stays open."
config:
  layout: dagre
  flowchart:
    rankSpacing: 26
    nodeSpacing: 26
    wrappingWidth: 260
---
flowchart TD
  B0["`**bob-cli**<br/>a train tries twice a day`"]
  S0["`**sase**<br/>no automatic release yet`"]
  B1{{"`**Released in the<br/>last 4 days?**`"}}
  S1{{"`**Released in the<br/>last 8 days?**`"}}
  B2["`**Agent clears the way**<br/>fixes all blockers on master`"]
  Z["`**No agent**<br/>check again tomorrow`"]
  S2["`**Agent prepares it**<br/>freezes and tests one commit`"]
  B3["`**The train ships it**<br/>on its next try`"]
  S3["`**You approve it**<br/>then release.yml publishes`"]
  P["`**Link the new version**<br/>the standing task stays open`"]
  B0 --> B1
  S0 --> S1
  B1 ==>|"no"| B2
  B1 -->|"yes"| Z
  S1 -->|"yes"| Z
  S1 ==>|"no"| S2
  B2 ==> B3
  S2 ==> S3
  B3 ==> P
  S3 ==> P
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class B2,S2 focus
  class B1,S1,S3 decision
  class B3,P,Z outcome
```

*A script asks the question once a day. An agent starts only on "no", and only if the last run has finished.*

| | bob-cli | sase |
| --- | --- | --- |
| **What should stay true** | A version came out in the last **4 days**, or nothing is waiting | A version came out in the last **8 days**, or nothing is waiting |
| **What counts as out** | A GitHub Release | A version on PyPI |
| **Who publishes** | The release train. The agent never does | `release.yml`, after you approve |
| **When to turn it on** | As soon as standing tasks exist | After 0.20.0 and one more release made with `release_cut`, the script `sase-264.1` is building |
| **Tonight** | **Overdue:** 11 days, 226 changes waiting | **Overdue:** 63 days, 1,019 changes waiting |

The last row comes from a [draft of the check](release_overdue.py) that I ran on live data. It only reads. If it can't
get an answer, it starts nothing.

## Why 4 days for bob-cli

![Calendar of the bob-cli release train from October 21 to December 27. It shipped on 11 days. On 38 days our code or checks failed, and on 19 something else went wrong. A check with a 4-day limit would have started an agent five times: November 1, 12 and 27, and December 12 and 21.](train_calendar.png)

*Releases don't fail one day at a time. They stop for one to two weeks. A 4-day limit starts one agent per stall: five
in ten weeks.*

*"Something else" is no free Mac or a job that timed out (12 days), the release step itself (5), or no run at all (2).*

## Daily or weekly?

**Try daily, promise weekly or better.**

- **Nobody is waiting for a daily version.** Each bob-cli release has 2 to 4 downloads. sase has about 500 a month.
- **Daily tries still matter for bob-cli.** The train shipped on 11 of 68 days, so one try a week would usually miss.
- **sase stays weekly.** You approved that in `sase-264.1`, because each release uses up limited PyPI space.

## What is blocking bob-cli right now

| Blocker | State |
| --- | --- |
| **One Mac-only test** (`bob-cli-14e`) | Filed December 23 and confirmed by four more agents, but not started. It was the only failure in the last train run |
| **A test file in the package** | New since 5:06 PM today. The fix is one line, and it is noted on `bob-cli-18w.1` |
| **Package size** (`bob-cli-197`, which I filed) | 0.3 MiB below the limit. At the current pace it goes over in about 2 to 6 days |
| **No free Mac at GitHub** (`bob-cli-13f`) | Comes and goes. It was the only problem on December 22 |

This table is the best argument for a standing task. The Mac test isn't a mystery. It has no owner, because no task says
"get a release out".

## What to do

1. **Unblock bob-cli now:** `sase bead work bob-cli-14e`.
2. **Add this note to your `^recurring-task-beads` task.** `sase-26h` has no plan yet, so it can still use it:

   > Releases are two standing tasks. **bob-cli:** a version came out in the last 4 days, or nothing is waiting. The
   > train keeps publishing, and a run only fixes what blocks it. **sase:** the same with 8 days. A run uses
   > `release_cut`, and I approve the publish. Turn sase on after 0.20.0 and one more release. See
   > research:202612/standing_release_task/standing_release_task.md.

3. **When its plan arrives, look for three things:** one run at a time, a pause after two failed runs, and a run that
   counts as done only when a new version is out.
4. **Turn on bob-cli first.** If it is still stuck that day, the first run starts at once, which is a good test.

**Could you build one today from existing parts?** Nearly: a normal bead plus a daily job that runs
`sase bob add <bead> --keep --agent`. I would wait. A `+1` from any agent would send a normal bead to triage, and nobody
has tried that command from a scheduled job.

### What a bob-cli run should be told

```text
bob-cli has not released in 4 days. Get the next version out.
1. Open the newest Release run and list everything that blocks it, not only the first failure.
2. Check for an open bead on each blocker before you fix it.
3. Fix it on master. Never skip a test, or edit the version, CHANGELOG.md or a tag.
4. If the only problem was a missing Mac, rerun the failed jobs once.
5. You are done when a new version is out. Link its GitHub Release.
```

## Your calls

| Question | Default |
| --- | --- |
| May a run restart a train that failed only because no Mac was free? A rerun can publish a version. | **Yes.** The same checks still decide |
| Should "public" mean crates.io for bob-cli? It has never been published there. | **Not yet.** Versions there are permanent, and you must do the first one by hand. Wait for a month without a stall |
| May sase publish without asking you? | **Decide after two supervised releases** |

## Gmail filters

**Yes. Agents can now change your Gmail filters.** I checked the new access on apollo, and `fleet-4a` reports it working
on all three machines. No filter adds the `bob` label yet, and I didn't add one, because you asked whether I could.

The order from the [last report](../gmail_label_filters/gmail_label_filters.md) still holds:

1. Fix `bob-cli-191` first. It is still open, and without it "Resolved" emails reopen closed tasks.
2. Then ask an agent to add the two machine-alert filters.
3. Keep CI failures out of Gmail. A standing task per repo should read CI directly.

## How sure am I?

- **Measured:** every train run and release since October 21, tonight's CI failures, download counts, and package size.
- **Replayed, not proven:** the five starts assume one check a day at 9 AM. They show when an agent would have started,
  not that it would have fixed the problem.
- **4 days is fitted to this history.** With 3 days there are six starts, one of them just before a release that shipped
  by itself.
- **Estimated:** the package limit. The package grew about 60 KB a day since December 24 and 130 KB a day since
  December 22.
- **Not tested:** the check as a scheduled job, and the instructions for a run.
- **Day colors** use the last try of each day, in New York time.

## Sources

- **bob-cli** at `7aece5868`: [`release.yml`](https://github.com/bobs-org/bob-cli/blob/7aece5868/.github/workflows/release.yml),
  [recovery guide](https://github.com/bobs-org/bob-cli/blob/7aece5868/docs/develop/releases/recover-a-failed-release.md),
  [latest train run](https://github.com/bobs-org/bob-cli/actions/runs/52142539287),
  [package check](https://github.com/bobs-org/bob-cli/actions/runs/52220761535)
- **Decisions:** `decisions:bob-cli-releases-ride-a-daily-train`, `decisions:release-bumps-merge-back`
- **Design of standing tasks:**
  [Standing tasks for agents that routines start](https://github.com/bbugyi200/dev--research/blob/main/202612/standing_tasks_for_routine_agents.md)
- **sase releases:**
  [Ship from a frozen commit](https://github.com/sase-org/sase--research/blob/main/202612/sase_release_train_frozen_commit/sase_release_train_frozen_commit__final.md),
  [Nightly release agent](https://github.com/sase-org/sase--research/blob/main/202612/nightly_release_agent/nightly_release_agent.md)
- **Downloads:** GitHub Releases API and [pypistats.org](https://pypistats.org/packages/sase), December 27
