# Needs review: give returned agent work its own lane

> **Research query:** What is the best way to implement Bob's new "needs review" Obsidian task status
> (`sase_bob.md#^needs-review-task-status`) so that it is intuitive, reliable, and beautiful? Critique the
> plan in general: is it a good idea, or would you take a different approach? Make any adjustments to the
> requirements that are justified, call them out clearly, and end with a recommended solution.

![Design proposal infographic titled Needs review, give returned agent work its own lane: on 24 December 2026, the 49 PENDING tasks outside Today split into 39 waiting on you and 10 still pending; the badges read TODAY 4/13, REVIEW 39/8 in red, and PENDING 10/13; Bob would read the agent note to decide and leave the task line intact](needs_review_lane_infographic.png)

## Bottom line

**Build it, with one change: make "needs review" a lane that Bob reads from the agent note, not a new
checkbox symbol that agents write on the task.**

- You get [the `REVIEW 39/8` badge](#the-badge) between TODAY and PENDING, with the color steps and the limit
  of 8.
- Returned tasks look different in Obsidian: [a blue row](#the-row) with an eye in the checkbox.
- A task [enters REVIEW](#the-rule) when its agent returns, and leaves when you accept, drop, redo, or close
  it.
- The task line is never written, so there is nothing to queue and nothing to conflict.

**What you give up:** the raw Markdown still says `[/]`, and you can't mark a task "needs review" by hand.
If either matters to you, say so when you review the plan. The [fallback](#if-you-want-the-checkbox-itself-to-change)
covers the first.

Three of the four reports [merged here](#evidence-and-limits) (cdx, grk, gem) recommend a stored checkbox. I
side with cld, because the main argument for storing it turned out to be wrong
([below](#why-not-a-stored-checkbox)).

## Is this a good idea?

Yes. PENDING mixes work that is moving with work that is stuck on you. I recounted at about 10:45 today
(2026-12-24):

| Tasks at `[/]` | All | Outside Today (what the badge counts) |
| --- | ---: | ---: |
| Agent returned or failed, waiting on you | 41 | **39** |
| Agent running or queued | 9 | 6 |
| No agent | 4 | 4 |
| **Total** | **54** | **49** (shown as `PENDING 49/13`) |

After the split, PENDING drops to a healthy 10/13 and REVIEW shows the real backlog. The advice also
becomes right. Today's warning says to release tasks with Alt+N, which would hide finished work.

**The badge will not shrink the pile.** Agents returned 28 and 30 tasks for the first time on December 22
and 23. At that rate, staying under 8 means a result waits less than about 7 hours on average. Expect red
on most mornings. If it is still red nearly every day after two weeks, change the limit or the review
habit.

## Changes to your requirements

| You asked for | Recommendation | Why |
| --- | --- | --- |
| A new Obsidian task status | **Changed:** a lane with its own row style | Same view, with no second copy to keep in step |
| Switch the task when its agent returns | **Changed:** nothing is written; membership follows the agent note | Also stays right after redo, drop, and accept |
| "Always from in-progress, right?" | **Yes today:** all 41 are `[/]` | A task can still be blocked or released mid-run. It then stays in its own lane, and `]a` still finds it |
| Queue the changes | **Not needed** | There is no task write to queue |
| Same freshness interval as WIP | **Kept** | |
| Own badge, color steps, limit of 8 | **Kept** | |
| Between TODAY and PENDING | **Kept**; the SNOOZED badge stays next to TODAY | |
| *(not stated)* | **Added:** PENDING stops counting returned work | Otherwise the same 39 tasks are red twice |
| *(not stated)* | **Added:** failed runs and agent questions count too | They also wait on you, and the badge then matches `]a` |

## Why not a stored checkbox

### The dashboard can already do this without one

cdx, grk, and gem all say a Tasks query can't see the agent note, so PENDING would keep listing returned
work. But the PENDING block in `dash.md` already asks the plugin about facts that are not on the task line:

```text
filter by function globalThis.app?.plugins?.plugins?.["bob-ledger-tools"]?.api?.isToday?.(task) !== true
```

An `isInReview` filter works the same way. The rule behind it exists too: the `a` walk already decides
which agents wait on you, in both Rust and JavaScript, with shared test vectors.

### Writing it would hit the lines you edit most

Each return would be one more server write to a task line, about 30 a day, and your morning review stamps
those same lines. This morning's one conflict was that kind of race. Athena claimed `^q-area-to-root` 22
seconds before the Mac synced your edit to the same line, and your edit was set aside.

### The queue is not a ready answer

`notes.servers` is still commented out in chezmoi, and the queue has never delivered a change. A queued
change is also held as a conflict if the task was edited first, and that check covers the checkbox and the
`[fresh::]` stamp. cld says [turning the queue on](#worth-doing-separately) would have avoided
[this morning's conflict](#writing-it-would-hit-the-lines-you-edit-most). It would not. It would have kept
your version of the line, which is still better.
[The claim-conflict diagram](#figure-claim-conflict) contrasts this morning's claim, which set your edit
aside, with a queued claim, which would have been held while your version stayed on the task.

<div id="figure-claim-conflict">

```mermaid
---
title: "Whose edit survives a claim conflict?"
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 26
    wrappingWidth: 245
---
flowchart TD
  subgraph QUEUE["If the claim were queued"]
    D["`**Athena’s claim**<br/>Queued for the task`"]
    E["`**Conflict**<br/>Queued claim held`"]
    F["`**Your edit**<br/>Would stay on the task`"]
    D -.->|If you edited the task first| E
    E -.-> F
  end
  subgraph NOW["Observed · Direct write"]
    A["`**Athena’s claim**<br/>Writes the task line`"]
    B["`**Mac sync**<br/>Your edit to that line`"]
    C["`**Your edit**<br/>Set aside as a conflict`"]
    A -->|22 seconds later| B
    B --> C
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class A,B,D focus
  class C,E risk
  class F outcome
  class D,E,F proposed
  style NOW fill:none,stroke:#3B78C2
  style QUEUE fill:none,stroke:#3B78C2,stroke-dasharray:5 3
```

_Queuing the claim would have preserved your edit even though the conflict would still have occurred._

</div>

### A new symbol fails silently

Many places spell out the open checkboxes by hand, as in `' ' | '*' | '/' | '?'`. A
[narrow search](#evidence-and-limits) finds 64 such lines in bob-cli and 74 in bob-plugins. Any list that
misses the new symbol drops the task without an error. The `a` walk itself is one of them.

### You have chosen this way before

`decisions:today-is-read-from-the-ledger` rejected a stored `#today` tag as "a second copy" with "churn,
races, and staleness". `decisions:task-lanes-are-sticky` records that you cancelled a Submitted status.

### The lane is also the cheaper first step

If you later want [the symbol](#if-you-want-the-checkbox-itself-to-change), the badge, limit, and dashboard
section all stay, and only the membership test changes.

## Recommended design

### The rule

> A task is in **REVIEW** when it is `[/]`, visible in its lane, and links an agent that waits on you by the
> `a` walk's rule. Every other visible `[/]` task is **PENDING**.

- "Waits on you" means `review`, `review_thin`, `failed`, or `needs_you`. Runs you sent back with redo and
  runs replaced by a newer one don't count.
- REVIEW + PENDING always equals the old PENDING. This is the key test.
- If Bob can't read the agent note yet, the task stays listed under PENDING, so no row ever disappears.

[The review-routing diagram](#figure-review-routing) puts the proposed checks in order: a row stays in
PENDING while agent notes are indexed, and then Bob asks whether any linked run still waits on you.

<div id="figure-review-routing">

```mermaid
---
title: "How would Bob split the PENDING list?"
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 22
    wrappingWidth: 248
---
flowchart TD
  TASK["`**Visible in-progress task**<br/>Outside Today`"]
  LOAD{{"`**Agent notes indexed?**`"}}
  TEMP["`**PENDING while loading**<br/>Both badges show dashes`"]
  LINKS["`**Check linked runs**<br/>Skip runs sent back<br/>or replaced`"]
  WAITS{{"`**Any run waiting on you?**`"}}
  REV["`**REVIEW**<br/>Result, failure or question`"]
  PEN["`**PENDING**<br/>No qualifying run`"]
  TASK -.-> LOAD
  LOAD -.->|No| TEMP
  LOAD -.->|Yes| LINKS
  LINKS -.-> WAITS
  WAITS -.->|Yes| REV
  WAITS -.->|No| PEN
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class TASK,TEMP,PEN muted
  class LOAD,WAITS decision
  class LINKS,REV focus
  class LOAD,TEMP,LINKS,WAITS,REV,PEN proposed
```

_While agent notes load, both badges show dashes and the row stays in PENDING until a waiting run qualifies it for REVIEW._

</div>

### The badge

```text
[TODAY 4/13] [REVIEW 39/8] [PENDING 10/13] [NEXT 15/21] [READY 22/34]
[CROWDED 3↗]
```

- **Color:** the existing seven steps. With a limit of 8: 0 grey, 1–3 blue, 4 green, 5–6 yellow, 7 orange,
  8 magenta, 9 or more red.
- **Limit:** `plan.max_review`, built-in default 8, also set to 8 in chezmoi. It warns and never blocks a
  launch.
- **Warning line:** `REVIEW has 39/8 tasks; walk them with ]a`.
- **Tooltip:** `39 waiting on you: 38 to review · 1 failed. 2 more in TODAY.`
- **Click:** opens `dash#REVIEW Tasks`, like the other badges.
- **Loading:** REVIEW and PENDING both show `–` until the agent notes are indexed. This avoids a flash of
  `PENDING 49/13`.
- **Fit:** the row is full today. From your screenshot, the five task badges should just fit on one line
  once CROWDED moves to the next. The spare room is only about 14 of 967 pixels, so trim the badge padding
  slightly and check it with a screenshot.

### The row

Use a blue accent and tint with a small eye in the checkbox. The agent chip beside it still says which
kind: `✓ review · 2`, `✕ failed`, or `? Needs you`. gem suggests purple as unclaimed, but the SNOOZED badge
and your theme accent already use it.

### Walks and freshness

- **Freshness:** the rows are still `[/]`, so the 1-day WIP interval applies with no new setting.
- **`]a` belongs to REVIEW.** Its behavior does not change.
- **`w` counts only the smaller PENDING.** Adding REVIEW to `w`, as gem suggests, would light two marks for
  the same tasks. With today's numbers `w` goes quiet, which is correct.
- **`]s` is unchanged:** returned tasks stay in its PENDING group.

## What to build

No change is needed in sase, sase-bob, or the agent commands. I checked the return path in both repos:
sase-bob already reports every return to the agent note through `bob agents update`.

1. **bob-cli**
   - Add `plan.max_review`, and share the `a` walk's test (`waiting_link` in `src/native/walks/agents.rs`).
   - Split the lane in `plan_budget/mod.rs` and in `lanes_family` in `walks/mod.rs`.
   - Update `docs/plan.md` and `docs/walks.md`.
   - The JSON `pending` count changes meaning, so mark the commit `!`.
   - `bob plan` counts whole lanes, Today included, so it will read `REVIEW 41/8 · PENDING 13/13`.
2. **bob-plugins (ledger-tools)**
   - Split `dashboardLaneSectionVisible` in `070-ready-and-review.js`. The badge and the `]w` queue both use it.
   - Add the badge, `api.isInReview(task)`, and the row style. Update the PENDING counts in the
     navigation notices.
   - **Repaint on return.** No report settled this. `agentWalkInvalidate` refreshes only the status bar, so
     a return alone would leave the badges and dashboard lists stale. When membership changes, also fire
     `TODAY_RELOAD_EVENT` and `schedulePlanBlockRerender()`, as the Today cache does in
     `290-plugin-today-and-location.js`.
   - **Style the checkbox as well as the line.** `task-statuses.css` sets its color variables on both, so
     overriding only the line leaves a yellow `/`. `264-plugin-task-reqs.js` shows how to tag a line.
3. **chezmoi:** add `max_review: 8`.
4. **`dash.md`, by Bryan,** since agents may not edit the vault. The plan should supply the exact text:
   - Add `isInReview?.(task) !== true` to the PENDING block.
   - Add a `### REVIEW Tasks` block above it: a copy of PENDING with `=== true`.
   - Add REVIEW to the Work badge row. Its script names the `pending` and `next` lanes in several places, so
     this is more than the one-line edit cld describes.
5. **Decision record:** REVIEW is a read-time lane. It partly supersedes `decisions:task-lanes-are-sticky`
   and narrows WIP in `decisions:w-count-reads-lane-excess`. It keeps
   `decisions:agent-walk-counts-waiting-tasks` as the one rule.

### Landing order

bob-cli and bob-plugins can land separately, but land them close together so `bob plan` and Obsidian agree.
Paste the `dash.md` edit the day the plugin ships. Until then the dashboard lists 49 tasks under a badge
that says 10.

### Tests that matter

- REVIEW + PENDING equals the old PENDING, in both engines.
- The existing `a` vectors (A1–A16) give the same answer for REVIEW.
- A return, and then a redo, moves the task and repaints the badge and dashboard with no task-note change.
- An unindexed agent note shows `–` on the badges and keeps its row under PENDING.
- The badge row fits at the width in the screenshot, in light and dark themes.

## Open questions, with defaults

| Question | Default |
| --- | --- |
| Do failed runs count as REVIEW? | **Yes.** gem and cdx say no, but they wait on you and `]a` already includes them |
| Do declined or unknown runs count? | **No.** grk says yes, but you already answered no for declined runs in the agent-walk plan |
| Should `]s` get its own REVIEW group? | **Not now.** Add it if meeting these rows in both `]s` and `]a` annoys you |
| Should decay skip REVIEW rows? | **Not now.** It only offers a step down after two keeps, and the oldest waiting task today is two days old |
| Should the badge open a custom list (cdx)? | **No.** The dashboard section and `]a` already cover it |

## If you want the checkbox itself to change

Choose this if you often read tasks where the plugins don't run, and `[/]` misleads you there. Have the
**Mac's reconcile** write the symbol from the agent note, the way it already derives Blocked. That keeps one
writer and needs no queue. Do not have servers write it on each return.
[The checkbox-fallback diagram](#figure-checkbox-fallback) shows which answers would keep `[/]` on agent work
and which single path would lead to the Mac writing a symbol.

<div id="figure-checkbox-fallback">

```mermaid
---
title: "When would a stored checkbox help?"
config:
  flowchart:
    rankSpacing: 10
    nodeSpacing: 15
    wrappingWidth: 250
---
flowchart TD
  AGENT{{"`**Agent involved?**`"}}
  MANUAL["`**Manual work**<br/>Prefer a plain tag`"]
  OFTEN{{"`**Often read<br/>without plugins?**`"}}
  MISLEAD{{"`**Is [/] misleading there?**`"}}
  READ["`**Keep [/]**<br/>Bob reads the agent note`"]
  PREP["`**Shared status test**<br/>One per repository`"]
  MAC["`**Only the Mac writes [R]**<br/>Reconcile reads the agent note`"]
  AGENT -.->|No| MANUAL
  AGENT -.->|Yes| OFTEN
  OFTEN -.->|No| READ
  OFTEN -.->|Yes| MISLEAD
  MISLEAD -.->|No| READ
  MISLEAD -.->|Yes, consider fallback| PREP
  PREP -.-> MAC
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class MANUAL,PREP,MAC muted
  class AGENT,OFTEN,MISLEAD decision
  class READ focus
  class AGENT,MANUAL,OFTEN,MISLEAD,READ,PREP,MAC proposed
```

_Consider letting only the Mac write `[R]` if you often read agent tasks without plugins and find `[/]` misleading there._

</div>

- Use `[R]`, named "Needs Review", with type `ON_HOLD`. An `IN_PROGRESS` type would leak back into PENDING.
- First, replace [the hand-written symbol lists](#a-new-symbol-fails-silently) with one shared status test per
  repo. The [waiting-status study](../wip_vs_waiting/wip_vs_waiting__final.md) set the same condition.
- A symbol you set by hand would be undone. For work no agent touched, a plain tag is cheaper.

## Worth doing separately

- **Turn on the note queue** with the steps in bob-cli's `docs/vault-git-sync.md`. It won't prevent
  every claim conflict, but it keeps your version of the line when one happens.
- **Settle agents when you close a task by hand.** 22 closed tasks still link an agent marked `review`.
  REVIEW ignores them, but counts of agent notes are too high.

## Evidence and limits

- **Date:** 2026-12-24.
- **Task:** `sase_bob.md#^needs-review-task-status` (bead `bob-cli-15t`).
- **Merges:** the cdx, cld, grk, and gem reports in this directory, plus my own checks.
- **Code read:** bob-cli `ee3c154d4`, bob-plugins `4cf76845`, sase-bob `f4851c6`, sase `33a76fdca9`, and
  current chezmoi. I did not open bob-mac-capture. cld expects no change there, so confirm it with a decoder
  test.
- **Live data, read only, from apollo:** `bob walks`, `bob plan`, `bob vault-sync status`, a scan of task
  lines and agent notes, and the conflict journal.
- **How counts differ:** the reports say 38 or 39 returned tasks because they sampled at different times,
  and some leave out the failed run.
- **Symbol counts** come from a one-line text search, so treat them as a rough size. cld's broader search
  found more.
- **Not tested:** I ran no plugin code. The badge fit is calculated from your screenshot, and the row style
  has no mockup yet.

## Recommended solution

**Ship the read-time REVIEW lane:** the badge with a limit of 8, PENDING narrowed to work that is still
moving, the blue row style, and [the matching `dash.md` section](#what-to-build). Leave the task line alone.
Revisit [a stored `[R]`](#if-you-want-the-checkbox-itself-to-change) only if the raw `[/]` actually misleads
you.
