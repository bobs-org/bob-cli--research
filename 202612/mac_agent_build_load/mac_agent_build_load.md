# Keeping agent Swift builds from slowing your MacBook

Researched 2026-12-30 for bead `bob-cli-1b6`. Times are New York time.

## Answer

**Let agents use the MacBook only when you are not, and only for a type-check.** When you
are using it, they should skip it and let GitHub's Macs compile the change, as they already
do when the MacBook is offline.

This should not slow agents down. The release bundle they build on your Mac is most of
their wait, and GitHub builds the same bundle again before anything lands.

One other cause is not an agent: updating SASE on the MacBook compiles Rust there. It was
the longest build running when you filed this.

## What is slowing the MacBook

![Timeline of December 30. Your SASE update compiled Rust from 7:06 and was still running at 7:47. Two agent type-checks ran side by side from about 7:24 to 7:34. You filed the task at 7:37.](evening_timeline.svg)

- **The rule asks for it.** `AGENTS.md` in bob-mac-capture tells every agent that changes Mac
  code to copy the repo to your Mac, build a release bundle, type-check the tests, and
  delete the copy. Each new copy starts cold.
- **Nothing limits it.** There is no lock and no check for whether you are at the keyboard.
  On December 30, 23 different build folders were used.
- **The Mac has no room to spare.** It is an 8 GB M1. While I looked, it was on battery with
  9.4 of 10.2 GB of swap in use.
- **Low priority alone is not enough.** Agent B above already ran under `nice`. That shares
  the processor more politely but does not free memory.

## What the Mac check costs and catches

| Step on the MacBook | Typical time | Does GitHub repeat it? |
| --- | --- | --- |
| Release bundle | 6.0 min | Yes, and it also launches and installs the app |
| Debug build for the type-check | 1.8 min | Yes |

The type-check is worth keeping. In 20 of 95 agent sessions it caught an error in Mac-only
code. Without it, each of those errors costs a failed GitHub run, which took about 28 minutes
to report in the two recent cases.

![Average agent minutes per session. Type-check and release bundle: 17.5, measured. Type-check only: 6.3, measured. No Mac check: 7.7, estimated. No Mac check with faster CI failure: 4.6, estimated.](agent_minutes.svg)

The two measured groups did different work, so trust the direction more than the exact gap.
The estimates assume GitHub's Macs are as available as they were this week.

## Recommended change

Put the Mac step in one script, and have `AGENTS.md` allow only that script:

```mermaid
---
title: "When may an agent use the MacBook?"
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 40
    wrappingWidth: 260
---
flowchart TD
  Q1{{"`**Used in the last 10 min?**`"}}
  Q2{{"`**Running on battery?**`"}}
  Q3{{"`**Another agent building?**`"}}
  RUN["`**Type-check only**<br/>Reused folder, low priority`"]
  SKIP["`**Skip the Mac**<br/>GitHub compiles it instead`"]
  Q1 -->|No| Q2
  Q2 -->|No| Q3
  Q3 -->|No| RUN
  Q1 -->|Yes| SKIP
  Q2 -->|Yes| SKIP
  Q3 -->|Yes| SKIP
  RUN -.->|"You come back:<br/>stop the build"| SKIP
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class Q1,Q2,Q3 decision
  class RUN outcome
  class SKIP muted
```

*An agent uses the MacBook only when you are away, it is plugged in, and no other agent is
building. Every other case falls back to GitHub.*

In order of value:

1. **Drop the release bundle from the Mac step.** This is a one-line rule change you can make
   today. It removes about three quarters of the build time.
2. **Add the script** with the three checks above. macOS reports idle time and power state
   over SSH, so both checks are cheap. If you come back during a build, the script stops it.
   At most a few minutes of work is lost.
3. **Report compile failures sooner.** `Scripts/macos-ci-check` waits for the whole job even
   after the build step has failed. Stopping there would save about 11 minutes per failure.

Do not use swap as a fourth check. Yours stays high after days of uptime, so agents would
almost never get the Mac.

**Fastest fix:** if you want relief before the script exists, tell agents to skip the MacBook
entirely. At this week's GitHub speeds that costs them little.

**Main risk:** GitHub ran short of Macs on December 22, and some runs waited for hours. If
that returns, each error missed locally costs much more. This week the wait for a Mac was a
median of 5 minutes, though 6 of 62 runs never got one.

## If you also want faster agents: a Mac mini

A Mac mini as an always-on build machine would take this work off your laptop completely.

- **Cost:** the current M6 model with 16 GB starts at
  [$899](https://www.thurrott.com/apple/340688/apple-announces-new-mac-mini-with-m6-and-m5-pro-chips-starting-at-899).
- **Extra gain:** with full Xcode it could run the real tests too. A green GitHub job takes
  about 40 minutes, so this is where agents could save the most time.
- **Setup:** reach it over SSH, as agents reach your MacBook now. Do not register it as a
  GitHub runner, because the repo is public and outside pull requests could target it.

I would make the script change first, then buy one only if GitHub waits still hurt. I have
not measured how fast this project builds on an M6.

## Options I would not choose

| Option | Why not |
| --- | --- |
| Only lower the priority (`nice`, `taskpolicy -b`) | Memory stays full. `-b` also limits work to the slow cores, and [one test ran about 15 times slower](https://eclecticlight.co/2025/09/10/command-tools-threads-and-qos/) that way |
| Type-check on athena with Apple's SDK | [Apple's licence](https://www.apple.com/legal/sla/docs/xcode.pdf) forbids it on non-Apple hardware (sections 2.5 and 2.7) |
| Rent a cloud Mac | [Scaleway's M4](https://scaleway.com/en/mac-mini-m4/) is listed at about €149 a month, so buying is cheaper within a year |

## The SASE update is a separate problem

Your SASE update started compiling `sase-core` at 7:06 and was still going 41 minutes later,
at two to three processor cores. Changing the agents will not fix that. bob had the same
problem, and the fix was to install a copy built by GitHub
(`decisions:mac-bob-comes-from-ci-builds`). The same approach should suit `sase-core`.

## Decisions for you

1. Drop the release bundle from the Mac step now? I recommend yes.
2. Build the script? I recommend yes, with a 10-minute idle limit.
3. Buy a Mac mini? I recommend waiting to see how GitHub's waits look in January.

## Limits

- I did not run test builds on your Mac, because you were using it. How much memory a Swift
  build needs there is unknown.
- Error counts are a minimum. Some agents filter their build output.
- I could not see how often the MacBook is idle, so I cannot say how often agents would skip
  it. About 65% of the checks ran between 8 AM and midnight.
- The two failed GitHub runs are a very small sample.

## Method

- **Agent sessions:** December transcripts from Claude and Codex on apollo and athena. 200
  commands in 95 sessions returned a Mac build result. Waiting times come from the 90 Claude
  sessions, because Codex logs do not record them reliably.
- **Build folders:** lock files that Swift leaves in the Mac's temporary folders. macOS
  deletes old ones, so counts before December 30 would be too low.
- **GitHub:** the 62 bob-mac-capture runs that finished from December 27 to 30. The two compile failures
  are [December 28](https://github.com/bobs-org/bob-mac-capture/actions/runs/52404245272) and
  [December 30](https://github.com/bobs-org/bob-mac-capture/actions/runs/52864914501).
- **Estimates:** 26 failed checks across 95 sessions, times 28 minutes to report a failure
  now, or 17 minutes if the script stopped at the failed build.
- **Earlier research:** `research:202612/mac_capture_ci_waits/mac_capture_ci_waits__final.md`
  and `research:202612/mac_install_compile_time/mac_install_compile_time.md`.
