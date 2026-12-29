# The most useful feature beads agents proposed this week

2026-12-29 · bead `bob-cli-1ai`

> **Question:** Which feature task beads that agents proposed in the last 7 days are the most useful, and which should
> you consider working on? (`bob-cli` beads only.)

## Short answer

- **Start with `bob-cli-17a`.** It is small, and on your Mac it would cut a check of about 133 seconds to about
  1 second.
- **Then `bob-cli-16e` and `bob-cli-19w`.** You asked for the first in a plan review. The second closes a silent trap:
  a task link that says "depends on" but blocks nothing.
- **Eight of the 32 proposals leave nothing to build now.** One was delivered, one looks finished, and the rest are
  covered, waiting, or against an earlier decision.

```mermaid
---
title: "Which of the 32 proposals should you work on?"
accTitle: "How 32 proposed feature beads became a list of eight"
accDescr: "Of 32 feature beads that agents proposed, eight are set aside because there is nothing to build now, and sixteen have a narrower benefit. The other eight are ranked: two can start now, two overlap work in progress, and four can wait for room."
config:
  layout: dagre
  flowchart:
    rankSpacing: 80
    nodeSpacing: 18
    wrappingWidth: 260
---
flowchart TD
  ALL["`**32 proposals**<br/>filed by agents in 7 days`"]
  ASIDE["`**8 set aside**<br/>nothing to build now`"]
  TOP["`**8 ranked**<br/>best evidence and benefit`"]
  LOW["`**16 lower**<br/>narrower benefit`"]
  NOW["`**Start now**<br/>1 · 17a plugin check<br/>3 · 19w label guard`"]
  WAIT["`**Check active work first**<br/>2 · 16e decay card<br/>6 · 16f REVIEW list`"]
  ROOM["`**When there is room**<br/>4 · 14a Mac tests<br/>5 · 17m agent launch<br/>7 · 15r bead titles<br/>8 · 19h private runs`"]
  ALL --> ASIDE
  ALL ==> TOP
  ALL --> LOW
  TOP --> NOW
  TOP --> WAIT
  TOP --> ROOM
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class ALL,TOP focus
  class NOW,WAIT,ROOM outcome
  class ASIDE,LOW muted
```

*Eight proposals make the list. Two of them overlap work that agents are doing now, so check that work first.*

## What the numbers say

I measured the two proposals that promise faster agents.

![Bar charts. Checking 1,664 plugin files takes about 133 seconds with one process per file and 1.3 seconds in one process. Tests take 21.4 minutes of a passing Mac run. Of 88 finished Mac CI runs, 51 passed, 25 failed in the tests, 11 never got a machine, and 1 failed in the build.](most_useful_agent_feature_beads_evidence.png)

*The plugin check wastes almost all of its time starting processes. On the Mac, tests are both the slowest step and the
most common failure.*

- **Plugin check:** I timed 120 of the 1,664 files and scaled up. The one-process time covers all of them. The Mac was
  busy, so expect less on a quiet machine: the bead's own reading on apollo was 84 seconds.
- **Mac CI:** a passing run takes 43 minutes in the median. I did not separate flaky failures from real ones, but two
  flaky tests in that suite already have five and three extra reports (`bob-cli-16x`, `bob-cli-171`).

## Set these eight aside

| Bead | Why |
| --- | --- |
| `16d` REVIEW group in the morning walk | Delivered by `bob-cli-16k.1` |
| `15a` Turn on the note queue | Looks done: on since 25 December. One held change remains, and it loops ([`bob-cli-1aj`][1aj], a new bug) |
| `15f` TODO marks in capture previews | Epic `bob-cli-15n` is already building it |
| `187` Read review landing times on the Mac | Only a reading, and its wake date has passed. It tells you whether `bob-cli-184` matters |
| `1ae` `%sase:auto` machine choice | Goes against two decisions: work never moves by itself, and free room never decides |
| `19g` Add daily and weekly review tasks on a schedule | Its plan says to wait until task chips earn trust. They landed on 28 December |
| `17n` Review ignored bead changes | Due in mid January |
| `18h` Drop the lane section switch | Due 9 January, after two weeks of use |

## The other sixteen

These are sound, but help less often.

- **Mac checks:** `14c` recovery advice when a run gets no machine, `14b` stricter lint, `14d` parallel script tests,
  `18r` VoiceOver tests. `14c` is the best of this group: 11 of 88 runs never got a machine.
- **Questions:** `14x` clicks in query results, `14y` mobile, `14z` closing beads you answer yourself.
- **Convenience:** `18m` Task Card on closed links, `169` destination menu, `14n` recipe fences, `15b` snippet merges,
  `1ad` disk and dispatch warnings.
- **Upkeep:** `14m` shared fixture check, `16r` double vault read, `17f` old lock removal, `18i` newer Rust.

## How I judged

I read all 32 feature beads created from 22 to 29 December; agents filed every one. I ranked them by how often the
problem hits you or your agents, how strong the evidence is, whether you already asked for it, and size. I looked
in current code and recent commits and found none of the top eight built. The order is my judgment, and only ranks 1
and 4 rest on new timings.

## Ranked list

| # | Bead | What you get | Why it ranks here | Size | First |
| ---: | --- | --- | --- | --- | --- |
| **1** | [`bob-cli-17a`][17a] | Plugin checks one to two minutes shorter | Measured here, simple, and two earlier agents hit it too | S | Nothing |
| **2** | [`bob-cli-16e`][16e] | The decay card stops offering to step down work that waits on **you** | You chose it over the default. On 24 December, 41 of 54 in-progress tasks were waiting on you | L | Check `bob-cli-17u`, which also changes when agent tasks come due |
| **3** | [`bob-cli-19w`][19w] | Bob refuses "depends on" and similar words as link labels | Today the label looks like a dependency and blocks nothing. You considered such a label yourself in `bob-cli-19t` | M | Nothing |
| **4** | [`bob-cli-14a`][14a] | Faster Mac test runs, and fewer timing failures if its fixed sleeps go | Tests are about half of a passing run, and 25 of 88 runs failed in them | L | Nothing |
| **5** | [`bob-cli-17m`][17m] | Every agent starts sooner | A launch took 95 seconds in the median, and the slowest tenth almost 5 minutes (athena, 19 to 25 December) | L | Work is in the `sase` repo |
| **6** | [`bob-cli-16f`][16f] | The REVIEW badge opens a grouped list with each agent's result | You chose it, but `]a` and the dashboard already cover part of it | L | Wait for `bob-cli-16m`, which may cover more |
| **7** | [`bob-cli-15r`][15r] | Readable bead titles for tasks from Google Keep | 5 of this week's 69 Bob task beads carry the long link, also on public pages | M | Nothing |
| **8** | [`bob-cli-19h`][19h] | A way to keep one agent run out of a public repo | Rarely needed, but a leak cannot be undone | L | Work is in the `sase` repo |

**If you pick only three, take 1, 2, and 3.**

[17a]: https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-17a/README.md
[16e]: https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-16e/README.md
[19w]: https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-19w/README.md
[14a]: https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-14a/README.md
[17m]: https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-17m/README.md
[16f]: https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-16f/README.md
[15r]: https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-15r/README.md
[19h]: https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-19h/README.md
[1aj]: https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-1aj/README.md
