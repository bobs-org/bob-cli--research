# Put every task an agent picks up into today's note

> **Research query:** When an `#agent` tag is added to an Obsidian task, what is the best way to automatically pull a task link into today's daily file (if necessary), update every corresponding UX surface to make that clear, and have the capture panel's `%o:agent` prompt for a missing block ID, or for a move out of an inbox file, before it adds the tag? Is this a good idea, or would you take a different approach? Design it to be intuitive, reliable, and beautiful, clearly call out any justified changes to the requirements, and end with a recommended solution.

![Design proposal infographic titled Two checks, one daily link: 112 of 124 tasks already had a daily link when tagged, and tagging alone would have caught 3 of 12 gaps. Check one runs when you add #agent, where Capture asks for a missing home or block ID and Blocked tasks wait for pickup. Check two runs when an agent picks up the task, with your Mac checking every five minutes. Bob links once per task, per day.](agent_task_today_links_infographic.png)

## Bottom line

**Build it, but smaller, and link at two moments.** It is a good idea. You already do it by hand
[90% of the time](#what-your-vault-shows), usually in the same gesture, so the feature should
stay small and mostly catch what slips through.

1. **When you add `#agent`** through Bob, link the task into today in the [same action](#moment-1-in-capture).
2. **When an agent picks a task up**, [check again](#moment-2-at-pickup), and add the link if today has none.

The request describes the first moment. In Capture and on the Task Card, that alone would have linked 3 of the 12 tasks
you armed without a link. The other 9 came from your phone or were Blocked, and only the second moment covers those.

Requirement 1 is right as written: in Capture, no `#agent` without a home outside the inbox and a block ID. One
small card asks for whatever is missing.

All four researchers (cdx, cld, grk, and gem) said to build it. Their disagreements are [settled below](#where-the-reports-disagreed).

The [recommended solution](#recommended-solution) builds this in five steps, pickup check first. Alongside it are
[three questions, each with a default](#questions-with-defaults), and
[eight changes to your requirements](#changes-to-your-requirements).

## What your vault shows

The vault commits about once a minute, so its history shows whether the tag or the link came first. No report had
measured that. [How sure I am](#how-sure-i-am) says how these counts were made.

### Was a task linked when you armed it

124 tasks, Dec 15–26, nearly all since Dec 21, leaving out drills:

| At the moment `#agent` appeared | Tasks |
| --- | ---: |
| Already linked, or linked in the same commit | 112 (90%) |
| Not linked: the task was Blocked | 6 |
| Not linked: sent from your phone through Keep | 3 |
| Not linked: captured into `mac_inbox` | 2 |
| Not linked: you linked it by hand within 3 minutes | 1 |

### Was a task linked on the day of its pickup

138 pickups:

| By the end of the day | Pickups |
| --- | ---: |
| Linked | 123 (89%) |
| Drills | 7 |
| Linked, then the link went away | 4 |
| Never linked | 4 |

Of the last four, two came from Keep, one from `mac_inbox`, and one from the day your daily note was wiped.

### What follows from this

- **The gap is real but small:** about 4 missed tasks in 12 days. A large build would not pay for itself.
- **You rarely tag first and link later.** 95 of 105 new tasks got both at once, which is what `@note:id … %o:agent`
  does. The saving is about one character per task, not a second gesture.
- **Your misses don't come from tagging in Capture.** They come from the phone and the inbox.
- **You keep agents out of your running session.** 126 of 127 first links went under an untimed Pomodoro, although
  a timed one was open for 76 of the 126 arming events.
- **You arm Blocked tasks ahead of time.** 4 of the 6 launched later, and you had linked each of them by the end of
  its launch day. The other 2 have not launched.

### A link is not a time record

On the 9 complete days, 27 of 114 pickups (24%) ended the day only under open Pomodoros, with no
time recorded. That is a bigger hole in your log than the missing links, and this feature will not close it. See
[Follow-ups](#follow-ups).

## Changes to your requirements

| # | Change | Why |
| --- | --- | --- |
| A1 | Link at pickup as well as at tagging | Tagging alone misses Keep, `#bob(...)`, and Blocked tasks |
| A2 | A Blocked task gets the tag but no link, and Bob says so | Capture's normal link gesture (`!`) would remove its date or prerequisites, and the agent could [start early](#figure-blocked-schedule) |
| A3 | A link in a closed Pomodoro, or a snoozed row, already counts | The day already has it |
| A4 | Never link into a running session unless you name it | It matches what you do, and it keeps your session's minutes yours |
| A5 | Bob links a task at most once a day | Otherwise it would put back a link you removed |
| A6 | Linking never stops the tag | The pickup check catches it later |
| A7 | Requirement 1 covers a typed `#agent` too, not only `%o:agent` | Same act, same rule |
| A8 | The Task Card follows the rule, but without new prompts | See [Obsidian](#obsidian) |

Going over `plan.max_links` warns and still links. You were at 12 of 13 today, so you will see this.

## The design

### One planner in bob-cli

It takes the final notes and returns one outcome for each task:

| Outcome | When | What you see |
| --- | --- | --- |
| `linked` | Open, not Blocked, not in today yet | `🍅 links under FIX` |
| `present` | In any Pomodoro today, open or closed, or snoozed for later today | `🍅 already under FIX` or `⏰ later today · 15:30` |
| `blocked` | Blocked | `🍅 links in when the agent starts` |
| `deferred` | Today's note is missing or can't be read | `🍅 links in once today's note is ready` |
| `settled` | Bob linked it today and you removed it | Nothing |

**Where the link goes:** the first open untimed Pomodoro of the task's type, or a new one. Snooze wake already works
this way (`resolve_or_create_destination`, `src/native/snooze/plan.rs`, with `never_running: true`). It never has to
choose between two running sessions, so no picker is needed. If you type `@note:id`, a `#name`, or `=`, that wins.

**What else changes:** Ready becomes Next, as with any link. Bead `bob-cli-181` is settling when a link stamps
`fresh`. Follow its result and do not add a second rule.

### Moment 1 in Capture

Nothing changes when the task has a home and an ID, except one more preview line:

```text
@sase_bob^nightly-sync Fix the nightly sync %o:agent

  + [*] #task Fix the nightly sync #agent ^nightly-sync
  🍅 links under FIX                                   plan 11 → 12 of 13
```

If something is missing, the preview says so quietly, and Return opens the card:

```text
Fix the nightly sync %o:agent
  🤖 Needs a home and a name · ⏎ choose

┌ 🤖 Give this task a home ──────────────────────────────┐
│  Fix the nightly sync                                  │
│                                                        │
│  Home    sase▌                                         │
│        ❯ sase_bob        project · dev › sase          │
│          sase            project · dev                 │
│  Name    ^fix-nightly-sync              ⇥ next idea    │
│                                                        │
│  🍅 links under FIX · plan 11 → 12 of 13               │
│  ⏎ Capture    ⌃⏎ Capture and open    esc Back to draft │
└────────────────────────────────────────────────────────┘
```

This card should be rare: 2 of the 124 tasks were captured into an inbox. Adapt the existing **File under** card. Do
not build a new one.

- **Home first,** because a free ID depends on the note. Inboxes are never listed. The last home used is selected.
- **Only what is missing can be edited.** If just the ID is missing, the card is one filled-in field and one Return.
- **For a new task,** the answer goes into your draft as `@sase_bob^fix-nightly-sync`. The draft stays the truth,
  and Esc leaves it alone.
- **For a task already in an inbox,** use the current inbox card without its "keep" choice. The move, the tag, and
  the link are one write, so no sync sees a tagged task in an inbox.
- **The TODO card stays last.**

[The capture-home diagram](#figure-capture-home) separates the two proposed paths: a new task gets its home and block ID in
the draft, and an inbox task moves before it is tagged.

<div id="figure-capture-home">

```mermaid
---
title: "How would Capture give an agent task a home?"
accTitle: "Proposed Capture flow for a missing home"
accDescr: "Return opens a card for missing fields. A new task gets its home in the draft. An inbox task must move before the tag and any link are saved together."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 16
    wrappingWidth: 245
---
flowchart TD
  NEED["`**Capture preview**<br/>Home needed for #agent`"]
  TASK{{"`**Already in an inbox?**`"}}
  NEW["`**File under**<br/>Inboxes are excluded`"]
  EXIST["`**Inbox card**<br/>A move is required`"]
  ID["`**Block ID**<br/>Suggest one if missing`"]
  DRAFT["`**Update the draft**<br/>Use home and block ID`"]
  MOVE["`**One write**<br/>Move, then tag`"]
  PATH["`**Link if needed**<br/>Use the new path`"]
  ESC["`**Escape**<br/>Keep draft intact`"]
  NEED -.->|Return| TASK
  TASK -.->|No, new task| NEW
  TASK -.->|Yes| EXIST
  NEW -.->|Choose home| ID
  NEW -.->|Cancel| ESC
  ID -.->|Accept| DRAFT
  EXIST -.->|Submit with home and ID| MOVE
  MOVE -.->|In the same write| PATH
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class NEED,NEW,EXIST,ID focus
  class TASK decision
  class DRAFT,MOVE,PATH,ESC outcome
  class NEED,TASK,NEW,EXIST,ID,DRAFT,MOVE,PATH,ESC proposed
```

_Capture would give a new task a home in the draft and move an inbox task before tagging it and adding any needed link._

</div>

### Moment 2 at pickup

A new step in `bob tick`, which already runs on your Mac, looks at today's pickups and links any task that today
does not have. It runs right after `snooze`, every 5 minutes, and `tick.steps.agents: off` turns it off.

The step calls a new command, `bob agents today`. It lists today's pickups and their outcomes, `-w` writes the
links, and `-t` limits it to one task.

A small receipt file on the Mac, like the one snooze keeps, records what Bob has linked today. Capture writes to
it too, which is how [A5](#changes-to-your-requirements) works. It matters: on Dec 15 a link was removed 14 minutes before the agent picked the task
up, and without the receipt Bob would have put it back.
[The pickup-receipt diagram](#figure-pickup-receipt) traces how the proposed pickup check would use the receipt to tell
whether Bob had already linked a task that is missing from today's note.

<div id="figure-pickup-receipt">

```mermaid
---
title: "How would Bob handle a missing link at pickup?"
accTitle: "Proposed pickup check for an eligible task missing from today's note"
accDescr: "Either history leaves no link at pickup. A receipt tells Bob to respect a removal, while a task from Keep with no receipt gets a link."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 30
    wrappingWidth: 235
---
flowchart TD
  KEEP["`**Task from Keep**<br/>Never linked today`"]
  CAP["`**Capture adds a link**<br/>The Mac saves a receipt`"]
  DEL["`**You remove the link**<br/>The receipt remains`"]
  CHECK["`**Mac pickup check**<br/>No link in either case`"]
  SEEN{{"`**Receipt for this task today?**`"}}
  ADD["`**Add the link**<br/>Record it on the Mac`"]
  SKIP["`**Leave it out**<br/>Respect the removal`"]
  CAP -.->|Before pickup| DEL
  KEEP -.->|After pickup| CHECK
  DEL -.->|After pickup| CHECK
  CHECK -.-> SEEN
  SEEN -.->|No| ADD
  SEEN -.->|Yes| SKIP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class KEEP,CAP,DEL,CHECK focus
  class SEEN decision
  class ADD,SKIP outcome
  class CAP,CHECK,SEEN,ADD,SKIP proposed
```

_At pickup, Bob would link an eligible task from Keep and leave a deliberately removed link alone for the day._

</div>

Why not link inside the claim itself, as grk suggested? athena and apollo must not write your daily note
(`decisions:servers-queue-note-writes`). Adding the link to a queued claim would also make the claim wait whenever
today's note has changes that are not committed yet.

### Obsidian

The new Agent stage (`a`) landed today at 15:32, after cdx and gem had read the plugins. It is a better base than
the Delegate stage they describe.

| Surface | Change |
| --- | --- |
| Agent stage, **Writes** | One more line: `🍅 FIX · today`, or the outcome that applies |
| Agent stage and Tags, no block ID | Show the ID Bob will add in **Writes**, such as `^fix-login-redirect`. Enter accepts it, so there is no extra prompt |
| Agent stage and Tags, in an inbox | Dim `#agent` and say `Give it a home first · Ctrl+Shift+M` |
| Notices | `Armed for @athena · Plan · 🍅 FIX` |
| Take back (`x`) | Keeps the link and says `still linked under FIX` |

**How it writes.** The Task Card makes one edit to the task: the tag, the recipe, and Ready to Next. It then asks bob
to add the link with `bob agents today -w -t <task>`, which touches only the daily note. The Took card already
finishes this way. If that call fails, the pickup step covers it. On mobile, where bob is not available, only the
pickup step links.

**Why dim instead of prompting.** Today's inbox prompt writes the tag first and moves the task afterwards, which is
the order you asked to avoid. An inbox task also usually has no SASE project, so the Agent stage would report it as
Blocked anyway. No agent so far has worked on an inbox task.

### Other text to update

- The `#agent` entry in the Capture TAGS menu and `bob tags list`: `Hand to a SASE agent · links it into today`
- The tooltip on the `#agent` capsule: `Linked under FIX today` or `Links in when it starts`
- Docs: `capture.md` (Tags says today that a tag leaves Task Links alone), `agents.md`, `tick.md`,
  `task-tag-marks.md`, `json-capture.md`, the phone-launch guide, the plugin's `task-card.md`, and the Mac panel docs

The daily note needs no new mark, because the link is an ordinary Task Link. SASE and sase-bob need no changes.

### Contract for the Mac app

A dry run always succeeds and reports. A real run with something missing writes nothing and refuses with
`agent_home_required`, in the style of `ref_parent_required`:

```json
"agent_handoff": {
  "supported": true,
  "needs": [{"item": 1, "line": 1, "missing": ["home", "block_id"],
             "insert_at": 20, "block_id_suggestions": ["fix-nightly-sync"]}],
  "day_links": [{"task": "sase_bob.md#^nightly-sync", "outcome": "linked", "pomodoro": "FIX"}]
}
```

On the command line, the refusal prints the finished draft to run. Some drafts that work now will refuse, so this
ships as `feat(capture)!` with the next grammar revision. An older Mac app shows Bob's message and keeps the draft.

## Recommended solution

Build it in this order. Each step is useful on its own.

1. **[Pickup check](#moment-2-at-pickup)** (bob-cli): the planner, `bob agents today`, the receipt file, and the `tick` step. It covers every
   launch path, and it lets the later steps be simple.
2. **[Capture](#moment-1-in-capture)** (bob-cli): the link in the same write, and the home and ID rule.
3. **Mac Capture:** the card, the preview line, and the notice.
4. **[Obsidian](#obsidian):** the lines, the dimmed inbox state, and the call to bob.
5. **Decision record and docs,** with the steps they describe.

If you want less, ship steps 1 to 3. They meet everything you asked for except showing the behavior in Obsidian.

**How you check it.** Send yourself a Keep note tagged for an agent. Within about five minutes of the pickup reaching
your Mac, today's note has its link. Then capture `Try this %o:agent` with no home: the card asks, lists no inbox,
and the task never appears in `mac_inbox.md`.

### Questions with defaults

1. **On the Task Card, is dimming enough for inbox tasks?** Default: yes. If you often want to arm from the inbox, add
   the picker later, and make it move first and tag second.
2. **Should an armed task join a running session of the same type?** Default: no.
3. **Should taking back a request remove its link?** Default: no, because you may still plan to do the task.

### Follow-ups

Neither belongs in this build:

- **Agent work with no recorded time.** At the end of the day, show the agent tasks that are linked but have no time.
  This is the larger logging gap. Look at it again after a week of automatic links.
- **Closing without a time removes the link.** That erased 3 of the 4 links that went away: two cancelled tasks and one
  answered question. gem expects `bob agents accept` to do the same. I did not trace that path.

## Notes for the implementer

### Traps

- **Reusing the `!` link on a Blocked task.** In a throwaway vault, `@work+later!` on a task scheduled for Jan 5
  printed `removed future schedule`. Check for Blocked before calling any link code.
- **Adding the home after a recipe.** Everything after `%sase:` is raw recipe text. In `Fix it %o:agent %sase: #plan`,
  the home has to go before `%sase:`. File under adds it at the end of the line, so Bob must return a safe `insert_at`.
- **Drafts built from a template** have no safe place to add text. Say what to type instead.
- **Dating a pickup by `launched_at`.** It is rewritten when a run relaunches. `bob-cli-17w` was picked up at 10:06 and
  shows 10:44. Use the `picked up` entry in the agent note's timeline.
- **Linking before moving.** The inbox move runs after Capture's other edits (`apply_inbox_routes` in
  `capture/plan.rs`). Link after it, so the type and path come from the new home.
- **Finding which tasks were newly armed.** Reuse `newly_armed_tasks` in `task_todos/confirm.rs`, but do not go
  through its report, which stops early when no task has a TODO.
- **Adding work to every keystroke.** Only a settled preview with `#agent` may do more work
  (`decisions:capture-keystrokes-have-latency-budgets`).

[The blocked-schedule diagram](#figure-blocked-schedule) compares the ordinary link, which removed a future date in the
test, with the proposed check, which would keep that date and leave linking until pickup.

<div id="figure-blocked-schedule">

```mermaid
---
title: "Why check for Blocked before linking?"
accTitle: "Ordinary linking compared with the proposed agent tag for a scheduled task"
accDescr: "In a test, the ordinary link removed a future date. The proposal keeps the date, tags without linking and checks for a link only on later pickup."
config:
  flowchart:
    rankSpacing: 28
    nodeSpacing: 32
    wrappingWidth: 220
---
flowchart TD
  subgraph PROPOSAL["Proposed #agent behavior"]
    direction TB
    LATER["`**Scheduled task**<br/>Future date`"]
    HOLD["`**Tag without linking**<br/>Keep the date`"]
    CHECK["`**Pickup check**<br/>Link if still needed`"]
    LATER -.->|Blocked at tagging| HOLD
    HOLD -.->|If picked up later| CHECK
  end
  subgraph TEST["Ordinary link in a test"]
    direction TB
    NOW["`**Scheduled task**<br/>Future date`"]
    LOSS["`**Capture**<br/>Removes the future date`"]
    EARLY["`**Risk**<br/>Agent could start early`"]
    NOW -->|Use ! to link| LOSS
    LOSS -.->|If tagged for an agent| EARLY
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class NOW,LATER focus
  class LOSS,EARLY risk
  class HOLD,CHECK outcome
  class HOLD,CHECK proposed
  style TEST fill:none,stroke:#C0392B
  style PROPOSAL fill:none,stroke:#2E7D4F
```

_Checking for Blocked first would preserve the schedule and prevent an ordinary link from letting the agent start early._

</div>

### Tests to name in the plan

- A Blocked or future-dated task keeps its hold, its date, and its prerequisites.
- A link in a closed Pomodoro, or a snoozed row, adds nothing.
- A link you removed stays removed: after a second tick, after a redo that day, and when it was removed before pickup.
- An automatic link never lands in a running session.
- With no daily note, the tag is written, and the next pickup check links the task.
- An inbox task moves, gets its tag, and is linked by its new path, in one write. "Keep in inbox" is refused.
- A home and an ID added to a draft with a `%sase:` recipe leave the recipe unchanged.
- A task from Keep is linked by the first tick after its pickup.
- `%o:off`, `%o:hide`, and recipe-only edits still leave the daily note alone.
- An agent that tries to add `#agent` is still refused before any of these questions.

### Rules this touches

- **Needs a new decision record.** It partly supersedes `decisions:capture-tags-existing-tasks`,
  `decisions:capture-edits-sase-blocks`, and `decisions:capture-notes-carry-task-edits`, for a newly added `#agent`
  only. Use `/sase_memory_write`, which needs your approval.
- **Stays as it is.** `decisions:unblocked-tasks-are-offered` rejects automatic links for successors, where Bob would
  be guessing what you do next. Here you have already acted on the task.
- **Must be followed.** `decisions:servers-queue-note-writes`, `decisions:projects-block-from-prj-line`,
  `decisions:today-is-read-from-the-ledger`, `decisions:task-lanes-are-sticky`,
  `decisions:task-todos-ask-but-never-block`, and `decisions:mac-capture-is-a-thin-client`.
- **Coordinate with** `bob-cli-17y` (Agent stage) and `bob-cli-181` (`fresh` on link), both still open. Read
  `cli_rules.md` before adding the command.

## Where the reports disagreed

| Question | Reports | Settled as | Because |
| --- | --- | --- | --- |
| Link at pickup too? | Yes: cld, grk. No or later: cdx, gem | Yes | Nothing else covers 9 of the 12 unlinked tasks |
| Where does the pickup link run? | `bob tick`: cld. In the claim: grk. Note queue: gem, later | `bob tick` | No server writes, no slower claims, and an off switch |
| Join a running session of the same type? | Yes: cld, grk. No: cdx, gem | No | 126 of 127 links went under an untimed Pomodoro |
| Does a link in a closed Pomodoro count? | Yes: cdx, cld, grk. No: gem | Yes | Your goal is that the day has a record |
| Arm a Blocked task? | Yes, no link: cld, grk, gem. Refuse: cdx | Yes, no link | You did it 6 times, and 4 of those launched later |
| No daily note yet? | Refuse: cdx, grk. Tag anyway: cld, gem | Tag anyway | It never happened in 126 arming events, and the pickup step recovers |
| Snoozed task? | Leave: cld. Wake: gem. Ask: cdx | Leave it | It links itself at its time |
| Block ID missing on the command line? | Create it: grk. Refuse: cdx, cld, gem | Refuse, with the finished draft | You asked to be prompted |
| Change what `Ctrl+Shift+Enter` does on an armed task? | Yes: cld | No | You linked first on 16 of 19 existing tasks, and only once tagged first. The notice now names the link |

### Corrections to the reports

- **Link rates differ** (cdx 84%, gem 64%, cld 89%). I reproduced cld's 123 of 138 exactly. cdx left out archived
  notes. I could not reproduce gem's figure.
- **gem's "about 20 repeated double gestures a day" does not hold.** The tag and the link nearly always arrive
  together.
- **cdx's crash journal, review keys, and submission IDs are not needed.** With a pickup check, a missed link repairs
  itself.

## How sure I am

**Measured:** the two tables under [What your vault shows](#what-your-vault-shows) come from read-only git history of the
vault and from `bob agents list`. I matched tasks by block ID, and I checked by hand each task that was not linked. Links and tags are timed to the commit, about a
minute. The history is short, and the Agent stage is too new to appear in it, so arming from Obsidian may become more
common than it was.

**From cld's report, not re-measured:** the 27 of 114 pickups without recorded time. My own count, which includes
today, was 32 of 123.

**Read in the code:** the planner pieces, inbox routing, the note queue, `bob tick`, and the Agent stage, at bob-cli
`b63199ac0` and bob-plugins `cd6184a0`.

**Not tested:** `%o:agent` itself, because Bob refuses it from an agent. I also did not run anything on macOS, or
measure how long a pickup takes to reach your Mac.

## About this report

**Date:** 2026-12-26 · **Task:** `sase_bob.md#^auto-agent-task-link` (bead `bob-cli-183`)
**Merges:** the cdx, cld, grk, and gem reports in this folder, plus new measurements from the vault's git history
