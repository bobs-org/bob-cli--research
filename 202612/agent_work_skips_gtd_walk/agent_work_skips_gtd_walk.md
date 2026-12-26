# Keep tasks an agent is working on out of the GTD walk

> **Research query:** What is the best way to fix sase-bob so that agent-assigned tasks don't appear under my GTD
> walk? Is the plan in my notes a good idea (keep `fresh` when an agent claims a task, and probably still remove it
> when the agent returns results or fails), or would you take a different approach? Cover the sase, bob-cli, and
> sase-bob repos, clearly call out any justified changes to the requirements, and end with a recommended solution.

![Infographic titled Skip tasks while agents work: under the proposed rule, the Dec 26 09:48 walk goes from 5 review stops to 0; a due pending task is skipped and counted while its agent is claimed, queued, or running and was seen today or yesterday; results, failures, and questions go to REVIEW, and stale or unreadable notes leave the task in PENDING; fresh stays unchanged, with 91 of 98 returns and failures ready for REVIEW once off Today and 7 stamped that day](agent_work_skips_gtd_walk_infographic.png)

## Bottom line

**Build it, but not with `fresh`.** You are right that these tasks should not be in the walk. But nothing removes
`fresh` when an agent claims a task, so [keeping it would change nothing](#what-actually-happens).

**Build this instead:** when Bob builds the `]s` walk, it skips a due `[/]` task
[while its agent is working](#recommended-solution). When the agent returns, fails, or asks you something, the task
walks again, in REVIEW. Bob reads this from the agent note each time and
[never adds or removes `fresh`](#removing-fresh-on-return-or-failure).

At 09:48 today your walk had 5 stops. All 5 were tasks with a queued or running agent, so all 5 would have
been skipped.

All four researchers reached this same design separately. They disagreed on the details, which are
[settled below](#where-the-reports-disagreed).

## What actually happens

| Step | Task line | In the walk? |
| --- | --- | --- |
| You capture a task linked to today's Pomodoro | `[*]`, no `fresh` | No, it is linked to Today |
| An agent claims it, often within a minute | `[/]`, still no `fresh` | No, still linked to Today |
| You close the Pomodoro with `x*` | unchanged | **Yes: "never confirmed"** |

`x*` does stamp `fresh`, but only on a task it moves from `[ ]` or `[*]` to `[/]`
(`apply_startable`, `src/native/capture_pomodoro_close/linked_tasks.rs:662`). The claim has already made that
move, so `x*` skips the task and its stamp. A task with no agent does get stamped, which makes it look as if
the claim removed the field.

Two researchers reproduced this in throwaway vaults. A stamp that was there before the claim was still there
after it. No code in sase or sase-bob mentions the field.

## Your two questions

### Keeping fresh on a claim

Should a claim keep `fresh`? Yes, and it already does. That is not enough, though: a `[/]` task is due again after
one day, so any run that passes midnight would be back in the walk the next morning.

### Removing fresh on return or failure

Should a return or failure remove `fresh`? **No. The task almost always comes back without that.** I checked the
task line at every return and failure since Dec 21:

| `fresh` when the agent returned or failed | Open tasks | What the walk does under this rule |
| --- | --- | --- |
| Not there | 83 | Shows it in REVIEW at once |
| From an earlier day | 8 | Shows it in REVIEW at once |
| Stamped that same day | 7 | Shows it the next day; `]a` shows it at once |

"At once" means as soon as the task is no longer linked to Today. So 91 of 98 (93%) need no change to `fresh`.

At least 3 of the other 7 were stamped that day because the walk asked you about a task whose agent was still
running, and you pressed keep. For example, you kept `^live-bob-task-bead-mirroring` at 06:08 today and its agent
returned at 06:26, so `]s` hid the result until tomorrow. This rule stops those prompts.
[The same-day keep diagram](#figure-same-day-keep) sets that keep beside the proposed skip, where `fresh` would stay
unchanged and a due task off Today could reach REVIEW that morning.

<div id="figure-same-day-keep">

```mermaid
---
title: "How can Keep delay a result in the GTD walk?"
accDescr: "For a due task off Today, compare the reported morning keep with the proposed skip for a recently seen running agent."
config:
  flowchart:
    rankSpacing: 26
    nodeSpacing: 26
    wrappingWidth: 240
---
flowchart TD
  subgraph NEW["Proposed · agent seen recently"]
    direction TB
    P1["`**06:08 · Agent running**<br/>Bob skips the prompt`"]
    P2["`**06:26 · Agent returns**<br/>Agent walk (]a) available`"]
    P3["`**GTD walk (]s)**<br/>REVIEW now`"]
    P1 -.->|"Leaves fresh unchanged"| P2
    P2 -.->|"Still due"| P3
  end
  subgraph NOW["Current walk"]
    direction TB
    C1["`**06:08 · Agent running**<br/>You choose Keep`"]
    C2["`**06:26 · Agent returns**<br/>Agent walk (]a) available`"]
    C3["`**GTD walk (]s)**<br/>REVIEW tomorrow`"]
    C1 -->|"Stamps fresh"| C2
    C2 -->|"Confirmed today"| C3
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class C1,P1,C2,P2 focus
  class C3 risk
  class P3 outcome
  class P1,P2,P3 proposed
  style NOW fill:none,stroke:#C0392B
  style NEW fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_Skipping the early prompt would bring the result to the GTD walk that morning while preserving immediate access through the agent walk._

</div>

Removing the field would also cost something:

- It records when *you* last confirmed the task. Removing it makes the row say "never confirmed".
- `decisions:review-is-read-from-the-agent` says a return never writes the task line. About 30 returns a day
  would edit lines you also edit.

## Recommended solution

Apply this to rows that are still in PENDING after GMAIL, the same place REVIEW is decided now. The first
match wins:

| Agents linked on the task's own line | Result |
| --- | --- |
| One waits on you: `needs_you`, `failed`, `review`, `review_thin` | REVIEW, as today |
| One has a missing or damaged note, or the `agents:` config is invalid | PENDING, as today |
| One is working: `claimed`, `queued`, or `running`, **and was last seen today or yesterday** | **Not in the walk** |
| Anything else: `held`, `declined`, `unknown`, `dropped`, `accepted`, replaced, sent back, or no agent | PENDING, as today |

"Last seen" is the later of `observed_at` and `state_since`, as a local date. If neither can be read, the
task stays in PENDING. [The last-seen diagram](#figure-last-seen) traces how Bob would pick the latest readable time on
each walk, and when a working agent's task would stay in PENDING.

<div id="figure-last-seen">

```mermaid
---
title: "When would Bob skip a due task in PENDING?"
accDescr: "On every walk, check the last readable agent time against local calendar dates. Either missing both times or falling outside today and yesterday keeps the due task in PENDING."
config:
  flowchart:
    nodeSpacing: 22
    rankSpacing: 12
    wrappingWidth: 260
---
flowchart TD
  TIMES["`**One working agent**<br/>observed_at and state_since`"]
  WHICH{{"`**Which times are readable?**`"}}
  LATER["`**Last seen**<br/>Use the later time`"]
  ONLY["`**Last seen**<br/>Use the readable time`"]
  DAY{{"`**Today or yesterday?**`"}}
  KEEP["`**PENDING**<br/>Keep the review stop`"]
  SKIP["`**Skip this task**<br/>Count it with agents`"]
  TIMES -.->|"On each walk"| WHICH
  WHICH -.->|"Both"| LATER
  WHICH -.->|"One"| ONLY
  WHICH -.->|"Neither"| KEEP
  LATER -.->|"Local date"| DAY
  ONLY -.->|"Local date"| DAY
  DAY -.->|"Yes"| SKIP
  DAY -.->|"No"| KEEP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class TIMES,LATER,ONLY focus
  class WHICH,DAY decision
  class KEEP,SKIP outcome
  class TIMES,WHICH,LATER,ONLY,DAY,SKIP proposed
```

_For one working agent, Bob would skip the task only if the latest readable time falls on today’s or yesterday’s local date._

</div>

A skipped task has no walk group and asks for no decay decision. **Nothing else changes:** its checkbox,
`fresh`, and keep count, the WIP badge and its limit, the dash sections, and `]a`. PRE, POST, PROJECTS,
RECURRING, NEXT, and email tasks with a new reply also walk as they do now.

### Show the skipped count

When the walk is empty, say `Nothing due for review · 5 with agents · ✓ 12 today`, and add the same number to
`bob freshness list`. Otherwise an empty walk could look like lost tasks.

### Why the time limit matters

Three of the four reports would hide a working task for as long as its note says it is working. Your own
history argues against that:

- `dev-1e` got stuck in `queued` on Dec 22 at 10:45, and its note still says so. You closed its task from the
  walk on Dec 25. Without a limit, the walk would not have shown it to you.
- I checked every working agent at 08:00 each morning since Dec 17, 35 checks in all. Agents seen today or
  yesterday made up 32. The other 3 were all `dev-1e`.
- "Today only" would be too strict. `^relation-label-descs` was last seen on Dec 24 and returned on Dec 25.

Two reports rejected limits because a 25-minute one would make tasks flicker in and out, and manual runs have
no `observed_at`. A limit in whole days avoids both problems: the walk already rebuilds when the date changes,
and `state_since` covers manual runs.

## Changes to your requirements

1. **Dropped:** "stop removing `fresh` on claim". [It is not removed](#what-actually-happens).
2. **Replaced:** "remove `fresh` on return or failure". The task comes back without it, except when you
   [confirmed it that same day](#removing-fresh-on-return-or-failure).
3. **Widened:** from `x*` to every way a task leaves Today, including `x~`, and to overnight runs.
4. **Added:** stuck runs [come back after two days](#why-the-time-limit-matters), `held` runs always walk, and the walk
   shows [how many tasks it skipped](#show-the-skipped-count).

## Options considered

| Option | `x*` | Overnight runs | Same-day returns in `]s` | Writes to task lines |
| --- | --- | --- | --- | --- |
| Your notes as written | Not fixed | Not fixed | Yes | Every return |
| Stamp `fresh` on claim | Fixed | Back next morning | Hidden until tomorrow | Every claim |
| Make `x*` stamp `[/]` tasks too | Fixed | Back next morning | Hidden until tomorrow | Every close |
| Skip while the note says working | Fixed | Fixed, but stuck runs vanish | Yes, 93% | None |
| **Skip while working and seen since yesterday** | **Fixed** | **Fixed** | **Yes, 93%** | **None** |

Stamping in `x*` is the smallest patch, but it works against your second point: the new stamp would hide a
result that arrives later that day.

## Where the reports disagreed

| Question | Decision | Why |
| --- | --- | --- |
| Limit for stuck runs (cld: yes; cdx, grk, gem: no) | **Yes, whole days** | The `dev-1e` history [above](#why-the-time-limit-matters) |
| Skip NEXT tasks too (grk) | **No** | A claim always moves the task to `[/]`. A `[*]` task with a working agent is one you moved back yourself, and there are none now |
| Treat a run you sent back as working (gem) | **No** | The one redo since Dec 16 was picked up in 1.3 minutes. If a redo gets stuck, `]a` ignores it, so `]s` is the only walk that shows it |
| A working agent beside an unreadable one | **Stays in PENDING** | This keeps today's rule: if Bob cannot tell, the task walks. All 8 open tasks with agents link only one |
| Raise the `bob freshness` JSON version (cdx: no; others: yes) | **Yes, 18 to 19, with `!`** | The last two walk regroupings did. I found no plugin check that needs exactly 18. `bob walks` stays at 1 |

One correction: cld listed `dev-1e` as a stuck run that exists now. Its note is still stuck, but its task
closed on Dec 25, so no open task is affected today.

## Implementation notes

### Changes by repo

| Repo | Change |
| --- | --- |
| bob-cli | In `walks/agents.rs`, `read_run` reports every non-waiting state as `Settled`; add a working answer that carries the last-seen time. Use it in `freshness/scan.rs:217` and `overlay_in_review` (`freshness/state.rs`). Add the skipped count. |
| bob-plugins | Same rule in `bob-ledger-tools` (`073`, `112`, `180c`), and `api.freshness.version` 16 to 17. Add the count to `buildReviewEmptyNotice` in `bob-navigation-hotkeys` (`480-review-jump-and-nav-api.js`). Then run `bob plugins sync`. |
| sase-bob, sase, Mac Capture | None. sase-bob already writes the states and `observed_at`, and Mac Capture shows Bob's counts. |

### Traps

1. **A return may not bring the task back in Obsidian.** `freshnessReviewAgentsMoved`
   (`112-freshness-in-review.js`) only rechecks rows now in PENDING or REVIEW. Mark skipped rows and include
   them. Compare the outcome, not the last-seen time, or every 10-minute heartbeat rebuilds the walk.
2. **The skip must also clear `decide`.** Both engines count decay decisions separately from walk groups.
3. **Do not cache "working" as yes or no.** `reviewLaneRow` remembers its answers, and this one can change at
   midnight. Keep the last-seen time there and compare dates when the walk is built.
4. **Leave `waiting_on_line` and `reviewLanePlacement` alone.** Task settling uses them to pick a task's
   section.
5. **At startup, tasks may show in PENDING for a moment** until agent notes load, as REVIEW tasks do now. That
   is fine.

[The skipped-task recheck diagram](#figure-skipped-task-recheck) traces how comparing outcomes would let Obsidian tell a
heartbeat, which leaves the walk unchanged, from a return or a hold, which would move the task.

<div id="figure-skipped-task-recheck">

```mermaid
---
title: "How would Obsidian catch a returning agent?"
accDescr: "The proposed check tracks skipped tasks outside the two visible groups. A heartbeat alone leaves the walk alone, but a return or a hold changes the task's group."
config:
  flowchart:
    nodeSpacing: 14
    rankSpacing: 24
    wrappingWidth: 255
---
flowchart TD
  SKIP["`**Skipped task**<br/>Outside PENDING and REVIEW`"]
  TRACK["`**Proposed recheck**<br/>Check skipped tasks too`"]
  Q{{"`**Did placement change?**`"}}
  STAY["`**Still skipped**<br/>Keep the current walk`"]
  REVIEW["`**REVIEW**<br/>Show the result`"]
  PENDING["`**PENDING**<br/>Show the held task`"]
  SKIP -.->|"Agent note changes"| TRACK
  TRACK -.->|"Compare outcomes"| Q
  Q -.->|"No · heartbeat only"| STAY
  Q -.->|"Yes · agent returns"| REVIEW
  Q -.->|"Yes · agent held"| PENDING
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class SKIP,TRACK,STAY focus
  class Q decision
  class REVIEW,PENDING outcome
  class SKIP,TRACK,Q,STAY proposed
```

_A heartbeat alone would leave the task skipped, while a return would restore REVIEW and a hold would restore PENDING._

</div>

### Rules and docs to update

- A new decision record. It partly replaces claim 2 of `decisions:review-walks-in-its-own-group`, which says
  the overlay never changes what is due or the total. Memory edits need your approval through
  `/sase_memory_write`, so the plan should ask for it. The Task Freshness glossary entry needs the same update.
- `docs/freshness.md` §4 and `docs/walks.md`.

### Tests

- Shared vectors, mirrored in both repos: change IR2, IR10, and IR16. Add cases for last seen today, yesterday,
  and two days ago; no readable time; waiting beside working; unreadable beside working; and a skipped task
  with enough keeps to ask for a decay decision.
- `turning_the_overlay_off_only_returns_rows_to_pending` (`freshness/in_review_tests.rs`) must allow for
  skipped rows. `docs/walks.md` case S10 drops from 4 stops to 3.
- In the plugin, change only the agent note: running, then review, then running, then held. The walk, footer,
  and counts should follow without a reload.

### How you can check it

Close a Pomodoro with `x*` while its agent is running, then press `]s`. The task should not appear. When the agent
returns, it should appear in REVIEW.

## Open questions, with defaults

1. **Is `]a` enough when you confirm a task and its agent returns the same day?** Default: yes. It happened 7
   times in 98, and this rule should make it rarer. Showing it in `]s` would need a time on the stamp, not just
   a date.
2. **Should `x*` also stamp `[/]` tasks that have no agent?** They reach the walk through the same gap.
   Default: yes, as a separate task that leaves out tasks with a working agent.
3. **Should [the skipped count](#show-the-skipped-count) ship in the first version?** Default: yes. It is the easiest
   part to drop.

## How sure I am

- **Checked directly:** the `x*` code path, today's queue and agent states, [the plugin recheck trap](#traps), and the
  counts above. Those join the review journal, agent-note history, and task lines in the vault's git history.
- **Checked by the other researchers:** the throwaway-vault runs (cdx and cld).
- **Not built:** the rule itself. "5 to 0" comes from applying it by hand to the queue Bob reported.
- **Limits:** the return counts cover six days, Dec 21 to 26, and only one stuck run turned up.

## About this report

- **Date:** 2026-12-26
- **Task:** `sase_bob.md#^fix-sase-bob-task-freshness` (bead `bob-cli-17u`)
- **Merges:** the cdx, cld, grk, and gem reports in this folder, plus new measurements from the vault's history
