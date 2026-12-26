# Linking a task into today when an agent gets it

Researcher `cld`, 2026-12-26. Brief: bead `bob-cli-183`.

Read at bob-cli `d345828de`, bob-plugins `10bf9738`, bob-mac-capture `f2ee9c51`, sase-bob `eafaa87`.
Everything marked **proposed** does not exist yet.

## Short answer

**Build it, with one change: link at two moments, not one.**

1. **When you arm a task** in Mac Capture or on the Task Card, Bob links it into today in the same write.
2. **When an agent picks a task up**, Bob checks again and adds the link if today has none. This covers
   what no gesture sees: Keep notes from your phone, a hand-typed `#agent`, `#bob(...)`, a redo, and a
   Blocked task that launches days after you tagged it.

One rule covers both: **Bob links a task into a day at most once. If you remove the link, it stays removed.**

Moment 2 is the more important half and the smaller one to build. Build it first.

For requirement 1, use one card that asks only for what is missing: a home, a block ID, or both. The ID
comes pre-filled, so the usual cost is one extra Return.

Three traps to avoid:

- **Do not reuse the `@route+id!` link on a Blocked task.** It clears the hold and could start the agent early.
- **`Ctrl+Shift+Enter` is a toggle.** Your habit of linking after tagging would start *removing* links.
- **A link is a plan, not a time record.** This feature fixes missing links. It does not log minutes.

## Is it a good idea?

Yes, but the gap it closes is not quite the one described.

I compared every agent pickup in `bob agents` with that day's `## Pomodoros` section, using read-only
`bob` commands. There were 138 task-days on 10 days between Dec 15 and Dec 26.

| Agent tasks on the day they were picked up | Count |
| --- | ---: |
| Linked somewhere in that day's ledger | 123 (89%) |
| Not linked | 15 (11%) |
| Not linked, leaving out one project's 7 acceptance drills | 8 of 131 (6%) |

So a link is already there about nine times in ten. That changes the case for the feature:

- **The larger gain is effort.** The ledger holds about 12 agent-task links per active day. Most of those
  become automatic.
- **"If necessary" is the normal case.** The common result must be a silent no-op, not a second link.
- **Some misses never touch Capture.** I could still read 5 of the 8. Two came from Google Keep. A
  Capture-only build would leave those exactly as they are.
- **The daily budget is safe.** Today's plan was at 12 of 13 links when I looked. One or two extra links
  on a busy day will sometimes pass the cap, but this will not flood the plan.

**A link does not mean the work was logged.** On the 9 complete days (114 task-days):

| Where the link was at the end of the day | Count |
| --- | ---: |
| Under at least one closed Pomodoro, so it has recorded time | 75 (66%) |
| Only under open Pomodoros, so it has no time | 27 (24%) |
| Missing | 12 (11%) |

Dec 24 and 25 account for 13 of those 27. If the goal is honest time, closing sessions matters more than
adding links. I would leave that out here and look again once links are automatic.

*Limits:* I matched on block ID in the final state of each ledger. I cannot see when a link was added, or
whether a typed `:` or `Ctrl+Shift+Enter` made it.

## What the code already gives us

| Piece | Where | Use |
| --- | --- | --- |
| "Newly arms" detector | `src/native/task_todos/confirm.rs:147`, vectors `TR1`–`TR28` | Already tells a new `#agent` from a move, a repeat, or a recipe edit. It is the trigger for moment 1 |
| Placement by type | `src/native/pomodoro_themes/routing.rs:295` | Picks the Pomodoro. `never_running` keeps unattended links out of a running session |
| Snooze wake | `src/native/snooze/plan.rs:376` | Unattended daily-note writer with the same needs: never edits a task line, never refuses over the cap |
| `bob tick` readiness gate | `docs/tick.md` | Waits until today's note exists and has `## Pomodoros` |
| Inbox routing | `src/native/capture/inbox_route.rs:139`, `--inbox-route` | Moves an inbox task inside the same atomic write |
| **File under** card | `ref_parent_required`, with `insert_at` offsets | Return opens a home picker without inboxes, then adds ` @route` to the draft |
| Add block ID prompt | `block_id_suggestions` | Pre-filled, checked for collisions, Tab cycles |

The feature is mostly a new combination of these. Only the pickup check and one card are new.

## Critique of the request

### "Tagged" and "launched" are different moments

The note says to link when the tag is added. The goal says "when I launch an agent". They differ often
enough to matter:

| Case | Tag time | Launch time |
| --- | --- | --- |
| `##` note in Keep | Written on athena. Capture and Obsidian see nothing | A later pickup |
| `#bob(...)`, `sase bob bind`, a redo | No tag at all | The pickup |
| Blocked task | Days early. Dispatch refuses until it is unblocked | The real day |
| Tagged at 23:58 | Yesterday | Today |
| Tag taken back before pickup | You planned it | Never happens |

Linking only at tag time misses the first three rows. Linking only at launch leaves you waiting for minutes
with no preview of where the link goes. Doing both costs one shared planner and gives instant feedback plus
full coverage.

### A Blocked task must stay blocked

This is the most dangerous shortcut. In a throwaway vault, `@work+later!` on a task scheduled for Jan 5
printed `set Next` and `removed future schedule`. Capture's `!` also drops open prerequisites
(`decisions:capture-link-drops-blocking-deps`).

Tagging a Blocked task means "run this once it is unblocked". If arming went through that path, it would
clear the hold and the agent could start at once. Blocked tasks also may not hold a link under today's open
Pomodoros (`decisions:projects-block-from-prj-line`).

So arming a Blocked task writes the tag only and says so. Moment 2 links it on the day it runs.

### The habit that would turn against you

`Ctrl+Shift+Enter` links an unlinked task and **unlinks** a linked one. Today you tag, then link. After this
ships, the second step would remove what Bob just added, and the remove-once rule would keep it removed.

**Proposed:** while a task still carries `#agent` and is linked today, `Ctrl+Shift+Enter` opens the existing
picker on its current Pomodoro instead of unlinking. Return keeps it, choosing another moves it, and
Backspace unlinks. Once the agent picks the task up, the key works as it does now. This must ship together
with moment 1.

### Requirement 1 is right, with a better reason than tidiness

- **Home.** Dispatch finds the project, the breadcrumb, and any inherited `agent_instructions` through the
  parent chain. An inbox task usually has none, so today it fails later with a `no_route` row. None of the 152
  agent notes belongs to an inbox task, so this guard prevents a problem rather than fixing a common one.
- **Block ID.** This is about quality, not safety. Dispatch already gives an ID to a task without one, but
  the name ends up in the link, the bead, and the daily note. A name you glanced at reads better.
- **Existing tasks nearly always pass.** `%o:agent` on an existing task needs `@route+id`, so that task
  already has an ID, and the picker asks when it does not. The ID question is really about **new** tasks.

"Move it before adding the tag" needs no ordering on disk. Capture writes the whole batch or nothing, so no
sync can ever see a tagged task still in an inbox.

## Changes to the requirements

| # | Change | Why |
| --- | --- | --- |
| A1 | Link at arming **and** at pickup | Tag-only misses Keep, `#bob`, redo, and Blocked tasks |
| A2 | Never link or unblock a Blocked task at arming | It could launch the agent early |
| A3 | At most one automatic link per task per day | Otherwise Bob fights you when you remove one |
| A4 | A link in a **closed** Pomodoro or a Snoozed row today already counts | The day has it. Today's `!` would add a second link |
| A5 | Requirement 1 covers every capture that newly arms a task, not only the text `%o:agent` | A typed `#agent` or a template arms it too |
| A6 | The same check runs on the Task Card's Tags and Agent stages | Same act, same rule. The inbox question is already there |
| A7 | While arming, the inbox card has no "keep in inbox" choice | It would break the rule being added |
| A8 | Linking never blocks arming | No daily note yet, or a plan over its cap, gives a notice and not a refusal |
| A9 | Keep and hand-typed tags are not stopped | Keep already sets a home and an ID, and typing cannot be intercepted cleanly |

A6 is the one real addition in scope. If you want to stay with the letter of the request, drop A6 and
keep the rest.

## The design

### One planner, two callers (proposed)

bob-cli owns one pure planner. It takes the final notes and returns one outcome per task:

| Outcome | When | What you see |
| --- | --- | --- |
| `linked` | Open, not Blocked, not in today yet | `🍅 links under FIX` |
| `present` | Linked in an open or closed Pomodoro, or snoozed for later today | `🍅 already under FIX` or `⏰ later today · 15:30` |
| `blocked` | Blocked | `🍅 links in when the agent starts` |
| `deferred` | No daily note yet, or its ledger cannot be read | `🍅 links in once today's note is ready` |
| `settled` | Bob linked it today and you removed it | Nothing |

| | Arming | Pickup |
| --- | --- | --- |
| Who asked | You, just now | Often nobody at the keyboard |
| Where the link goes | Exactly where `@route+id!` would put it, including a running session of the same type | Never in a running session, like snooze wake |
| Task line | Ready becomes Next, in the same write as the tag | Not touched |
| Written by | The capture, or the Task Card gesture | A new `bob tick` step on the machine that runs `tick` |

Why the two columns differ:

- **Running session.** Closing a session splits its minutes across its links. A task that launched by itself
  should not take a share of what you were doing.
- **Same write.** Dispatch waits for a tagged task to settle, and any edit to its line restarts that wait. A
  separate link step can delay the launch. One write cannot.

### Why the pickup check belongs in `bob tick`

- **Not on the servers.** athena and apollo must not write your daily note while you edit it on the Mac. This
  is the problem `decisions:servers-queue-note-writes` solved for claims.
- **Not inside the claim.** The enrolled machine already refuses to apply a queued change when a note it
  touches has unsaved work in progress. Today's note is the one you edit most, so adding it would delay claims.
- **Not in `bob task reconcile`.** A rule of the form "this link must exist" would put back links you removed.

The step reads runs picked up today and skips those it has handled. It keeps that list in local state, keyed by
day and task, and Capture on the same Mac writes to the same list. That gives the at-most-once rule without a
new field in any note. It also gives an off switch for free: `tick.steps.agents: off`.

With a 5-minute cadence, a phone launch shows up within about five minutes of the pickup syncing. A pickup
from an earlier day is skipped, because past days are history.

**Known limit:** the Task Card runs in Obsidian and shares that list only if it writes through bob. If you
remove a link in the short gap between arming and pickup, the check could add it back once.

### Capture: one card, only the missing parts (proposed)

Typing stays as it is. A quiet line under the preview says what Return will do:

```text
Fix the nightly sync %o:agent

  - [*] #task Fix the nightly sync #agent
  🤖 Needs a home and a name · ⏎ choose
```

Return opens the card:

```text
🤖  Give this task a home before an agent gets it
    Fix the nightly sync

    Home    sase▌
          ❯ sase_bob        project · dev › sase
            sase            project · dev
            dev             area
    Name    ^fix-nightly-sync                 ⇥ next suggestion

    🍅 Links under FIX · plan 12 → 13 of 13

    ⏎ Next      ⌃⏎ Capture and open      esc Back to draft
```

- **Home comes first,** because a free ID depends on the note. Inboxes are never listed. The last home used
  is highlighted.
- **A part that is already settled is one dim line.** With only the ID missing, the card is one filled-in field
  and one Return.
- **For a new task, the choice goes into the draft** as ` @sase_bob^fix-nightly-sync`, as File under does
  now. The draft stays the truth, and Esc leaves it untouched.
- **For an existing inbox task,** the card is the current Inbox routing card without its keep choice.
- **TODOs come last.** If the task also has TODOs, that card follows, so there are never two questions at once.

After the home is set, or when it was there from the start, there is no card at all:

```text
@sase_bob+nightly-sync %o:agent

  - [ ] → [*] #task Fix the nightly sync #agent
  🍅 links under FIX · this task                plan 12 → 13 of 13
```

### Contract for clients (proposed)

A dry run always succeeds and reports. A real run with something missing writes nothing and refuses with
`agent_home_required`, in the style of `ref_parent_required`:

```json
"agent_handoff": {
  "supported": true,
  "needs": [{"item": 1, "line": 1, "kind": "new_task",
             "missing": ["home", "block_id"], "insert_at": 20,
             "block_id_suggestions": ["fix-nightly-sync"]}],
  "day_links": [{"task": "sase_bob.md#^nightly-sync", "outcome": "linked",
                 "destination": {"name": "FIX", "role": "next_up"}}]
}
```

On the command line, the refusal prints the finished draft to run. The Mac app stays a thin client: it
renders these fields and decides nothing. No new syntax is needed, but some drafts that worked will now
refuse, so this ships as `feat(capture)!`. An older Mac app shows Bob's message and keeps the draft.

### Every surface that changes

| Surface | Change |
| --- | --- |
| Capture TAGS menu, `bob tags list` | `#agent` reads `Hand to a SASE agent · links it into today` |
| Capture preview and success notice | The 🍅 line above, and `Armed · 🍅 FIX` |
| Task Card, Agent stage | Asks for a home or a block ID first if either is missing (A6). **Writes** gains a third line: `🍅 FIX · today` |
| Task Card, Tags stage | The same checks, and the same line under the staged change |
| Task Card notice | `Armed for @athena · Plan · 🍅 FIX` |
| Task Card, take back (`x`) | `Request taken back · still linked under FIX`. The link stays, because you may still plan to do it |
| `#agent` capsule tooltip | Adds `Linked under FIX today` or `Links in when it starts` |
| `Ctrl+Shift+Enter` | The armed-task behaviour above |
| Today's note | No new mark. It is an ordinary Task Link, so the ledger, TODAY badge, and `t` walk already count it |
| `bob agents today` (new) | Today's runs with their link outcome. `-w` writes, and `tick` calls it |
| Docs | `agents.md`, `capture.md` (Tags, Inbox routing), `tick.md`, `task-tag-marks.md`, `task-card.md`, the phone-launch guide |

SASE core and sase-bob need no code change. Pickups already reach Bob through `bob agents bind`.

### Decisions to update

Implementing this contradicts text that is currently a rule, so it needs a new record:

- It supersedes in part `capture-tags-existing-tasks`, `capture-edits-sase-blocks`, and
  `capture-notes-carry-task-edits`. All say, or build on, a tag edit leaving the lane and daily ledger alone.
- It should explain why `unblocked-tasks-are-offered` still stands. That record rejects automatic links for
  **successors**, where Bob would be guessing what you do next. Here you have already acted on the task.
- The original delegation research chose "no Today linkage"
  (`research:202612/bob_task_agent_delegation/bob_task_agent_delegation__final.md`). This reverses it, now
  with evidence that you link these tasks anyway.

## Other approaches

| Approach | Verdict |
| --- | --- |
| Link only when the tag is added, as written | Misses Keep, `#bob`, redo, and Blocked tasks |
| Link only at pickup | **Best small version.** One component, every launch covered. But no preview, a wait of minutes, and the first link of a tagged task is invisible at the time you act |
| Reconcile keeps the link present | Puts back links you removed |
| A separate "Agents today" list, computed when shown | Writes nothing, but it is not in the ledger, so it earns no time, no TODAY count, and no `t` stop |
| Treat `@note^id %o:agent` as `@note:id %o:agent` | Very cheap. Covers new tasks in Capture only |
| Record a finished 5-minute Pomodoro per launch | Invents time |
| Create the block ID without asking | One Return fewer, but you asked to see it, and the name lasts |

## Tests the plan should name


- A Blocked or future-scheduled task keeps its hold, prerequisites, and date.
- A link in a closed Pomodoro or a Snoozed row adds nothing.
- A link you removed is not added back by a second run or a redo that day.
- An unattended link never lands in a running session.
- A missing daily note, or a plan over its cap, never stops the tag.
- An inbox task moves, gets its tag, and is linked by its **new** path, all in one write.
- A signed agent is still refused before any of these questions.
- The settled preview stays within its 150 ms budget, with bench numbers before and after
  (`decisions:capture-keystrokes-have-latency-budgets`).

## What I did not check

- I did not run `%o:agent` itself. Bob refuses `#agent` from an agent, even in a dry run, and I did not work
  around that. Its behaviour here comes from the docs, code, and the same draft with `%o:hide`.
- I did not measure how long a pickup takes to reach the Mac, or run anything on macOS.
- `docs/task-link-marks.md` and the plugin's agent-chip vectors describe different defaults for marks on ledger
  rows, so I did not promise a 🤖 mark there. Check it before writing the docs.

## Questions for you

1. **Should the Task Card enforce requirement 1 too (A6)?** I assume yes.
2. **May an armed task join a running session of the same type?** I assume yes, because that is what `!` does.
3. **Should taking back a request also remove its link?** I assume no.

## Recommended solution

Build the two-moment design, in this order. Each step is useful alone.

1. **Pickup check.** The planner, `bob agents today`, and the `tick` step. bob-cli only. This closes the
   coverage gap for every launch path.
2. **Capture.** The `agent_handoff` report and refusal, the link in the same write, and the home rule for new
   and existing tasks.
3. **Mac Capture.** The card, the preview line, and the notice.
4. **Obsidian.** The Task Card lines and checks, the tooltip, and the `Ctrl+Shift+Enter` change, together. Have
   the plugin ask bob to write the link, as Send task to… does, so the placement rules are not written again.
5. **Decision record and docs,** alongside the steps they describe.

If you want to try it cheaply, ship step 1 and live with it for a week. If minutes of delay turn out not to
bother you, steps 2 to 4 shrink to requirement 1 plus better wording.
