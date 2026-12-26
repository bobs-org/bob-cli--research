# Why the morning review walk stalls when it changes notes, and what to fix

> **Research query:** What are the root causes of Obsidian's slow performance when
> changing files, which slows down the morning GTD review walk that is supposed to be
> blazing fast, and how can they be fixed?

![Infographic: a task edit or note switch makes Bob repaint cards in every open tab, so the next note waits; the proposed fix opens the next note first and redraws only visible cards that changed](obsidian_walk_landing_stall_infographic.png)

## Bottom line

**Verdict: build.**

**Every task edit and every note switch makes `bob-ledger-tools` mark its reports out of
date and repaint property cards in every open tab.** The review walk writes the answered
note just before it opens the next one, so the next note
[waits in line behind those repaints](#root-causes-in-order).

Build six changes, all in bob-plugins:

1. [Hold background refreshes](#hold-refreshes-during-a-landing) until the walk has
   landed.
2. [Recheck reports quietly](#recheck-reports-quietly): keep the old content up, and
   repaint only if it changed.
3. [Repaint only the tabs you can see](#repaint-only-visible-tabs).
4. [Make the inbox-note check constant time](#make-the-inbox-check-constant-time).
5. [Keep the walk locked](#keep-the-lock-until-the-landing-finishes) until the landing
   finishes.
6. [Add a multi-tab regression test](#test-it-and-check-it-on-the-mac) and check the
   result on the Mac.

In a scratch copy of the vault on athena, prototypes of changes 1 to 4 cut the time from
Alt+P to the next note from 3.7 s to 0.54 s ([cld](#scope-and-sources)).

**One thing is not settled.** [The recording](#what-the-recording-shows) shows about 10 s,
and this work costs far less on the Mac today: 0.16 to 0.38 s per refresh round. The cause
is visible in the recording, but something multiplied it that morning.
[Memory pressure](#something-made-all-of-this-slower-that-morning) is the likely
multiplier and is unproven. The Mac check in
[change 6](#test-it-and-check-it-on-the-mac) is there to catch it.

## What the recording shows

There is one keypress, Alt+P, and five tabs are open. `cash` replaces `body` in tab 5.

| Time | What happens |
|---:|---|
| 1.2 s | The roll is written and its notice appears |
| 2.5 s | The `⚠ 1` badge on the `body` card disappears |
| 5.0 s | The badge returns |
| 6.6 s | The badge disappears again |
| 9.7 s | The badge returns |
| 11.2 s | `cash` opens, about 9.9 s after the roll |

**The badge shows when the areas report is out of date.** The card hides report-backed
issues while that report is marked stale (`249f-plugin-home-card-live.js:28-34`), and
`body` has exactly one such issue. So the clip shows the card losing and regaining its
report twice before any note switch happened. The write alone was enough to start it.

**The delay is queueing in Obsidian, not a slow `bob`.** Each stale period lasted 2.4 to
3.1 s. On the Mac, the debounce plus `bob areas list` should take about 0.5 s. The rest
fits a finished result waiting for its turn on a busy main thread. cld traced the same
queueing on athena: the thread was idle for 5 ms of a 4.5 s landing.

## Root causes in order

Paths are under `plugins/bob-ledger-tools/src/` unless noted.

### The answer's own write starts the repaints

- Each write marks the albums, projects, areas and notebooks reports stale and notifies
  their subscribers at once (for areas, `241ag-plugin-areas-data-service.js:144-152`).
  Albums, projects and notebooks do this for nearly any note in the vault.
- The walk then saves the note, reads it back and reads the next one before opening it
  (`bob-navigation-hotkeys/src/475-leaf-switch-guard.js:82-102`). Each step waits behind
  the repaints.
- A coordinator that postpones this work already exists. It starts only when two different
  notes change within 100 ms (`169-plugin-burst-refresh.js`), and an answer usually
  changes one.

[The answer-to-switch sequence diagram](#figure-answer-before-switch) follows a single
write, short of the two-note threshold, through the delayed save and both reads to the
refresh the switch forces.

<div id="figure-answer-before-switch">

```mermaid
---
title: "Why can one answer delay a note switch?"
config:
  sequence:
    actorMargin: 34
    diagramMarginX: 12
    messageMargin: 30
    mirrorActors: false
---
sequenceDiagram
  autonumber
  participant W as Review walk
  participant R as Reports
  participant C as Property cards
  Note over W,C: Bob defers refreshes only if two different notes change within 100 ms.
  W->>R: Write to one note<br/>Four reports go stale
  R->>C: Notify immediately
  C->>C: Repaint every tab
  Note over W,C: The save and both reads wait behind repaints.
  W->>W: Save and read back<br/>the current note
  W->>W: Read the next note
  W->>R: Opening that note<br/>forces a refresh
  R->>C: Notify at the start<br/>and finish
  C->>C: Repaint even if<br/>nothing changed
```

_The answer starts repaints before the next note opens, and opening that note triggers another refresh._

</div>

### Every note switch forces the same refresh

Five services refetch on `file-open` and `active-leaf-change`, even when nothing changed.
That is 7 to 8 `bob` processes per switch. The handlers date from 9 to 15 November. **Open
bead `bob-cli-ri` has described this since 27 November**, and a note added on 7 December
covers the write path too. No report mentioned it.

### Unchanged reports still repaint everything

A refresh notifies when it starts and again when it finishes. In one cld run, 207 of 213
notifications carried the same content as the one before.

### Hidden tabs are repainted too

`240d-plugin-property-card-host-editor.js:95` updates every open Markdown editor for each
card type. With five tabs, four in five updates went to tabs nobody could see (cld). cdx
found the same fan-out separately: 1, 4 and 8 tabs gave 6, 24 and 48 updates.

### The inbox check scans the vault

`isInboxNotePath` (`bob-navigation-hotkeys/src/655-plugin-inbox-route.js:559`) searches
about 7,900 notes twice per call. Card rendering calls it 265 to 370 times per gesture
(cld). At today's 1.3 to 2.7 ms per call on the Mac, that is roughly 0.35 to 1 s.

### Something made all of this slower that morning

**Likely, not proven.**

- The Mac has 8 GB. cld found 6.2 of 7.2 GB of swap in use, and Obsidian's renderer at
  2.4 GB with 1.9 GB of it compressed.
- The Mac hibernated overnight at 1% battery and woke at 04:39, two hours before the clip.
- Obsidian's page was reloaded at about 07:00, after the clip. My timings come from that
  fresh session, with three tabs open.
- cld timed the inbox check at 3 to 19 ms per call on this Mac. I got 1.3 to 2.7 ms.

## What to build

### Hold refreshes during a landing

**Change 1.**

- Give the coordinator an explicit hold that returns a release function.
- Take it when an answer commits, and in `landOnWalkEntry` (`541-walk-landing.js:8`),
  which the review, lane, today, agent and bank walks share.
- Release it after the next note paints, with a hard limit of 2.5 s.
- Card refreshes already join the coordinator while it is active. Report notifications
  and refetches do not, so they must check the hold themselves.

On its own, the hold only moves the work to just after the landing, where it can block the
next key. It needs [change 2](#recheck-reports-quietly).

### Recheck reports quietly

**Change 2.**

- **On a switch:** stop forcing. Refetch only if a write made the report out of date, or
  if it is older than a set age. Bank data can change outside the vault, so it needs the
  age rule.
- **On a write:** still mark the report as needing a refresh, but do not notify. Refetch
  once, 1 s after the last write, and never during a hold.
- **While checking:** keep showing the last good report. Show "stale" only after a failure.
- **When the result arrives:** notify only if the content or error state changed. Albums
  already compares raw output, so copy that to the other three.

Do **not** skip writes just because the frontmatter is unchanged, as gem suggested. The
projects and areas reports contain task counts (`tasks.open`, `tasks.today`,
`today.subtree`), so those cards would show wrong numbers.

`scripts/test-ledger-tools-albums-data.cjs:676` asserts that an identical result still
notifies. That test must change on purpose.

### Repaint only visible tabs

**Change 3.** Mark hidden editors as needing a repaint, and do it when the tab is shown.
Visible splits count as visible. The prototype skipped hidden tabs but never caught them
up, so the catch-up needs its own tests.
[The repaint-path diagram](#figure-repaint-visible-tabs) shows the proposed order: a check
for changed content or error state would come first, then the visibility check that marks
hidden tabs.

<div id="figure-repaint-visible-tabs">

```mermaid
---
title: "Which tabs repaint when a report returns?"
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 12
    wrappingWidth: 260
---
flowchart TD
  subgraph NEXT["Proposed"]
    B["`**Report returns**`"]
    CH{{"`**Content or error**<br/>**state changed?**`"}}
    SAME["`**Stay quiet**<br/>No repaint`"]
    ALERT["`**Notify**<br/>For each editor`"]
    VIS{{"`**Editor visible?**`"}}
    SHOW["`**Repaint now**<br/>Include visible<br/>splits`"]
    LATER["`**Mark tab**<br/>Repaint when<br/>shown`"]
    B -.-> CH
    CH -.->|No| SAME
    CH -.->|Yes| ALERT
    ALERT -.-> VIS
    VIS -.->|Yes| SHOW
    VIS -.->|No| LATER
  end
  subgraph NOW["Today"]
    A["`**Report returns**`"]
    ALL["`**Notify**<br/>Every time`"]
    ALLTABS["`**Repaint**<br/>All open tabs`"]
    A --> ALL --> ALLTABS
  end
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class A,ALL,ALLTABS,B,ALERT focus
  class CH,VIS decision
  class SAME,SHOW,LATER outcome
  class B,CH,SAME,ALERT,VIS,SHOW,LATER proposed
  style NOW fill:none,stroke:#3B78C2
  style NEXT fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_When content or error state changes, the proposal would repaint visible editors immediately and hidden tabs when they return to view._

</div>

### Make the inbox check constant time

**Change 4.** Use `getAbstractFileByPath` for both lookups. Keep today's path
normalization and the `parent` field rule.

### Keep the lock until the landing finishes

**Change 5.** Tie the lock to the landing instead of a 3 s timer
(`bob-navigation-hotkeys/src/536-plugin-review-advance.js:14`). Release it on success,
failure, cancel or a bounded timeout. Making the timer longer would leave the same race.
[The safeguard-release diagram](#figure-hold-and-lock) separates the two proposed
releases: the hold would end at paint or 2.5 s, while the lock would follow the landing or
its own timeout.

<div id="figure-hold-and-lock">

```mermaid
---
title: "What releases each proposed safeguard?"
config:
  flowchart:
    rankSpacing: 28
    nodeSpacing: 12
    wrappingWidth: 260
---
flowchart TD
  subgraph WALK["Proposed walk lock"]
    L["`**Switch in progress**<br/>Keep the walk locked`"]
    FIN["`**Landing ends**<br/>Success, failure<br/>or cancellation`"]
    OUT["`**Bounded**<br/>**timeout**`"]
    U["`**Unlock walk**<br/>On either event`"]
    L -.->|On completion| FIN
    L -.->|Fallback| OUT
    FIN -.-> U
    OUT -.-> U
  end
  subgraph REFRESH["Proposed refresh hold"]
    H["`**Answer commits**<br/>Hold background refreshes`"]
    P["`**Next note**<br/>**paints**`"]
    LIM["`**Time limit**<br/>2.5 s`"]
    R["`**Release hold**<br/>On either event`"]
    H -.->|On paint| P
    H -.->|Fallback| LIM
    P -.-> R
    LIM -.-> R
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class H,L focus
  class P,LIM,FIN,OUT decision
  class R,U outcome
  class H,P,LIM,R,L,FIN,OUT,U proposed
  style REFRESH fill:none,stroke:#3B78C2,stroke-dasharray:5 3
  style WALK fill:none,stroke:#3B78C2,stroke-dasharray:5 3
```

_The proposed hold lasts at most 2.5 seconds, while the walk unlocks on success, failure, cancellation or a separate timeout._

</div>

### Test it and check it on the Mac

**Change 6.** Add a test with five tabs open that checks counts, which are steadier than
times:

- no `bob` process on a switch when nothing changed
- no repaint when a report comes back identical
- no update to a hidden editor
- no refresh job between an answer's write and its landing
- correct task counts on project and area cards after an edit

Then time ten Alt+P answers on the Mac that lead to other notes, once in a fresh session
and once in a session left open overnight.

## What not to build now

- **Loosening the save-before-switch guard (gem).** It was added on 28 October under
  `bob-cli-do.2` to stop one note's text overwriting another. In cld's runs,
  landings that got through before the repaints took about 0.3 s with the guard on.
- **Freshness rework, link-index gating and faster blocked-task checks (cdx, grk, gem).**
  These are real but small, about 0.1 s or less each. Take them up only if the
  [Mac check](#test-it-and-check-it-on-the-mac) still shows them. The best first pick is
  cdx's: a footer that is keeping its old display should not trigger a full rebuild
  (`240-plugin-freshness-status.js:407-499`).
- **A quicker path for Alt+P itself (gem).** The clip shows about 1.2 s between the key
  and the write. No one has measured where that goes on the Mac. Measure it in the Mac
  check, because it may be the largest delay left.
- **A faster `bob albums list`.** It takes 1.0 s on the Mac and 2.6 s on apollo, but it
  does not block Obsidian. It deserves its own task.

## How Bryan can check it

Open the same five tabs, start the walk, and press Alt+P on ten rows whose next row is in
another note. The next note should appear almost as soon as the roll notice does, and the
`⚠ 1` badge on `body` should stay put.

Until this ships, reloading Obsidian and closing spare tabs before the review may help. The
tab effect is measured on athena; the reload is a guess from the
[fresh-session timings](#something-made-all-of-this-slower-that-morning).

## Decisions this must respect

- `decisions:answering-advances-the-walk`: one answer, one advance, one landing notice.
- `decisions:ready-is-freshness-gated`: READY counts stay correct.
- `decisions:cabinets-absorb-catalogs-at-render-time`: stored catalog text is untouched.
- `decisions:hidden-walk-marks-refresh-on-show` covers Mac Capture only. It is a useful
  precedent for [change 3](#repaint-only-visible-tabs), not a rule for it.

## Open questions, with defaults

| Question | Default |
|---|---|
| What is fast enough? | Median under 0.5 s and worst under 1 s, from the roll notice to the next note. This is a proposal, not an existing budget. |
| How old may bank data get before a switch refetches it? | 5 minutes. Window focus still refreshes it. |
| Should `bob-cli-ri` be closed by this work? | Yes. Link it in the plan and close it when change 2 lands. |
| Should failure backoff (`bob-cli-p2`) be included? | No. It touches the same code but is a separate problem. |
| Should a speed budget become a recorded decision? | Not yet. Ship the count tests first and decide after the Mac numbers. |
| What if the overnight session is still slow? | Keep the fixes and open a separate memory investigation. |

## Where the reports disagreed

I ran [these checks](#how-the-new-measurements-were-made) on the Mac, in Obsidian's live
session, without editing notes or switching tabs.

| Claim | Result |
|---|---|
| Two freshness rebuilds cause the 9 s wait (grk) | **No.** A full rebuild takes 51 to 107 ms on the Mac, for 7,000 tasks in 702 notes. |
| `bob` processes starve the Mac (gem) | **No.** All seven finish in about 1.1 s, and the main thread never paused for more than 6 ms. They matter because of the repaints they trigger. |
| 6,146 link lookups cost 100 to 300 ms (gem) | **No.** 2,926 lookups took 0.5 to 1.6 ms. |
| `cash` was already open in another tab (gem) | **No.** It replaced `body` in the same tab, so the save guard did run. |
| Forced refreshes and repaints dominate (cld) | **Best supported.** cld removed plugins one at a time in real Obsidian, and the badge shows the same cycle on the Mac. |
| The walk lock can expire during a landing (cdx, cld) | **Yes.** cdx reproduced it: the lock frees at 3.0 s while the first landing is still running. |

## Limits

- No one has traced this gesture on the Mac. The before and after times come from athena.
- The fixes were prototyped as switches in a scratch copy, with few samples per setup. The
  quiet handling of writes in [change 2](#recheck-reports-quietly) is new here and has not
  been prototyped.
- My Mac refresh timing is two runs, with Obsidian in the background.
- macOS flagged Obsidian for heavy disk writes twice on 22 December, once for 8.6 GB in
  about three hours. I did not find the cause or link it to this stall. It deserves its own
  task.

## How the new measurements were made

All Mac checks used `obsidian eval` or plain `bob` read commands.

- **Freshness rebuild:** five full rebuilds on a stand-in object with copied caches, so
  nothing was written to the live plugin.
- **Refresh round:** I called the five refresh methods that a note switch calls, then
  recorded main-thread pauses for 8 s. The two runs blocked 162 and 376 ms. A 3 s control
  before each blocked 0 ms.
- **Process burst:** the seven `bob` commands ran together from a shell while Obsidian's
  main thread was sampled for 6 s.
- **Badge:** average colour of the badge area in all 443 frames of `video-1.mp4`.

A passive recorder also ran for under 5 minutes. It caught no note switches, and it has
been removed.

## Scope and sources

Consolidated report for bead `bob-cli-17p`, 2026-12-26. It merges four independent
reports (cdx, cld, grk, gem) with new measurements on the Mac. Code is bob-plugins
`fb6fde07`. The Mac's deployed bundles match that commit by hash, and they were installed
the evening before the recording.

- `obsidian_walk_landing_stall__cld.md`: real-Obsidian traces, plugin removal and
  prototype timings.
- `obsidian_walk_landing_stall__cdx.md`: frame timings, lock race, footer rebuild and
  repaint fan-out, with a runnable probe.
- `obsidian_walk_landing_stall__gem.md`: listener inventory, command timings on apollo and
  the write-path invalidation.
- `obsidian_walk_landing_stall__grk.md`: code walk of the freshness and leaf-switch paths.
- Beads `bob-cli-ri`, `bob-cli-p2`, `bob-cli-do.2` and `bob-cli-s9`.
