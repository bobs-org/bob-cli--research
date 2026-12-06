# A "Waiting" status for Bob tasks: worth adding, but not as a mirror of Today

*Research for `bob#^waitng-status` ("Add new 'waitng for' status!", created 2026-12-06).
Researcher: cld. Date: 2026-12-06.*

## TL;DR

- **Yes, add Waiting.** The vault's own logs make the case. Of the 41 WIP Rotten Log
  keeps that give a reason, **30 (73%) say the task is waiting**: 26 on an agent or epic
  ("athena agent running", "Waiting on bob-cli-o6 to finish!") and 4 on time passing ("give
  it a day"). All 7 live WIP tasks are unlinked today. Five of them were parked this
  morning with the work note "athena agent".
- **Things have changed since you cancelled the "submitted" status on 2026-09-30** ("WIP
  status should fill this role"). WIP did fill that role until November. Then the daily
  PENDING walk (`pending_interval: 1`) and the decay ladder (`pending_keeps: 2`) began
  asking about parked agent work every morning. The ladder then pushed it WIP → Next,
  which says the wrong thing.
- **Keep the half of your rule that says "never Waiting and active."** It is cheap and
  matches existing behaviour: linking already raises Ready to Next, and in the same way
  linking a Waiting task should raise it to WIP.
- **Change the other half, "never WIP and inactive."** Enforce it at the moments you act
  (park, unlink, morning review). Reconcile should not flip the checkbox automatically. An
  automatic flip would turn the checkbox into a copy of Today, rewritten on every unlink
  and at every midnight. The vault already rejected that design twice (the `#today` tag
  and the written ◐ mark). It would also label your "my move" tasks as Waiting. Those are
  27% of your reasoned WIP keeps, mostly "Need to verify this still."
- **Recommendation:** add a sticky, user-set `[w]` Waiting lane (Tasks type `ON_HOLD`).
  The existing `x*` park close writes it. Unlinking a WIP task asks "Waiting or Next?" A
  direct link raises it back to WIP. It gets its own review tier and interval, its own
  stale-wait step to Next instead of WIP decay, its own cap, chip and task group. The
  user-facing "PENDING" label becomes "WIP".
- **Do it as an epic, not one session.** A new open checkbox symbol touches about 128
  raw status-symbol matches in 67 non-test Rust files and about 168 in 76 bob-plugins
  source files. That includes allowlists such as Gmail's
  `OPEN_STATUSES = [' ', '*', '/', '?']` that would silently ignore a `[w]` task. Phase 1
  is an audit and one shared status classifier.

## 1. What you asked for, restated

The task line and its one requirement:

> `- [*] #task Add new "waitng for" status!` ^waitng-status
> `- [ ] A task should either be able to be WIP and active (has an active task link in
> today's daily file) or Waiting, never Waiting and active or WIP and inactive.`

"Active" here means what Bob already calls **Today**: a dedicated Task Link under one of
today's **open** Pomodoros, either running or a planned `()` placeholder
(`decisions:today-is-read-from-the-ledger`). Read literally, the requirement makes WIP and
Waiting two halves of one "started" state, split by whether the task is in Today:

| | active (in Today) | inactive |
|---|---|---|
| **WIP `[/]`** | allowed | **forbidden** |
| **Waiting (new)** | **forbidden** | allowed |

## 2. What exists today (verified)

**Statuses** (vault Tasks config, `.obsidian/plugins/obsidian-tasks-plugin/data.json`):

| Symbol | Name | Tasks type | Bob meaning |
|---|---|---|---|
| `[ ]` | Todo | TODO | Ready |
| `[*]` | Next | ON_HOLD | sticky committed lane |
| `[/]` | In Progress | IN_PROGRESS | sticky lane, called **PENDING** in dash and chips and **WIP** in the decay ladder and Rotten Logs |
| `[?]` | Blocked | ON_HOLD | derived from open deps or a future `scheduled`; overrides every lane |
| `[-]` / `[x]` | Canceled / Done | CANCELLED / DONE | |

**Vault census** (open `#task` rows outside `done/`, `_templates`, `_conflicts`, `.bob`,
`ref/`, `lib/`): Ready 48, Next 17, **WIP 7**, Blocked **556**. With 556 rows, Blocked is
far too crowded to hold waiting items. You would lose track of them there.

**The 7 WIP tasks are all inactive.** None is linked under today's open Pomodoros. Five
were created and parked this morning (`^worked-gap-time`, `^fix-alt-j`,
`^fix-project-cancel`, `^security-information-apollo`, `^fix-hijack-escalate`). Each has
a 🍅 link under a closed 07:55–08:25 Pomodoro, the child note "athena agent", and a
matching 08:15 Work Log entry. That pattern fits the `x * athena agent` park close.

**Parking already exists as a close outcome, and the docs say it stands in for Waiting.**
`docs/capture.md`:

> Parking is a close outcome, not a new task status: `[/]` keeps its In Progress name,
> and the existing sticky-lane PENDING behavior provides the waiting place.

**Prior decisions that rejected Waiting:**

- `decisions:task-lanes-are-sticky` rejected "A Submitted/Waiting status. Bryan cancelled
  it; WIP fills the role." The research behind it called Pending "GTD's Waiting-For list
  plus WIP" (`research:202609/retire_now_sticky_lanes_ledger_today`).
- `decisions:gmail-reply-wait-is-a-tagged-hold` rejected "A `[w]` waiting checkbox"
  **for Gmail replies**, because Blocked already handles a wait that has a date.
- `decisions:task-status-is-derived` **reopens when** "a status is needed that no ledger,
  dependency, or schedule input can express." Waiting on an agent or a person, with no
  date and no vault task to depend on, is exactly that kind of status.

**What changed since the 2026-09-30 cancellation** (`done/bob_done.md`, `^submitted-status`,
reason "No need for this. WIP status should fill this role."):

- The tiered walk now visits WIP daily (`freshness.pending_interval: 1`).
- The decay ladder (`decisions:task-decay-is-one-ladder`, `freshness.decay.pending_keeps: 2`)
  turns the third due keep into a "WIP → Next" card.

Parking agent work in WIP used to be quiet. It now produces a daily question, and after
two keeps the card proposes a demotion that is false, because the work is in progress,
just not by you.

## 3. Evidence: what your WIP keeps actually say

All unique WIP Rotten Log entries in the vault: 72 in total. 27 are 🤷 (no reason), 4 are
decay steps, and **41 give a reason**. I classified those 41 by hand:

| Reason class | Count | Examples (verbatim) |
|---|---:|---|
| **Waiting on an agent or epic** | **26** | "athena agent running" · "Waiting on bob-cli-o6 to finish!" · "Still waiting on bob-cli-ms!" · "`bob-cli-ir` epic is running on athena" · "Agent is E2E testing now!" · "Just restarted stranded phase bead agent." |
| **Waiting on time or the world** | **4** | "Let's give it a day to make sure these are fixed." · "I'll close this once I've had a successful bank acknowledgement." |
| **My move (verify, fix, continue)** | **11** | "Need to verify this still." (×3) · "Still need to verify!" · "still mid-refactor" · "Need to fix issue shown in …" |

So about **three quarters** of the "why is this still WIP?" answers mean "it isn't my
move". About a **quarter** mean "it's my move, just not right now".

That split is the crux of my critique. A Waiting status pays off for the 73%. A rule that
sends every inactive WIP task to Waiting would mislabel the 27%. GTD's own guidance says
the Waiting For list holds things someone or something else owes you, and it is not a
catch-all for paused work. GTD also only works if waits are reviewed and followed up
([GTD Weekly Review checklist](https://gettingthingsdone.com/wp-content/uploads/2014/10/Weekly_Review_Checklist.pdf);
["Waiting For" advice](https://gettingthingsdone.com/2011/01/waiting-for-advice/)).

## 4. Critique of the plan as written

1. **The underlying idea is right.** Today `[/]` means two different things: "I'm on it
   today" and "it's out with an agent or a person". Splitting them makes the WIP lane
   honest, lets the morning walk skip things you can't act on, and shows at a glance
   which in-flight items need you.

2. **"Never Waiting and active" is good and cheap.** It is the same kind of rule as
   `task-lanes-are-sticky` claim 1, where linking raises a task's lane. Reconcile already
   promotes directly linked tasks. Adding "a directly linked `[w]` becomes `[/]`" is one
   more case in an existing writer.

3. **"Never WIP and inactive," enforced by derivation, is the part to change:**
   - **It copies the ledger onto task lines.** `today-is-read-from-the-ledger` rejected a
     hooks-managed `#today` tag as "a second copy of the ledger rewritten on task lines
     every 15 minutes, with churn, races, and staleness". `docs/plan.md` rejected writing
     the ◐ mark for the same reason. Deriving WIP/Waiting from links is the same design
     with a checkbox instead of a tag, and reconcile runs on several hosts.
   - **Midnight would flip the whole lane.** Links under yesterday's Pomodoros are never
     "today's open Pomodoros". At the first reconcile after a new day starts, every WIP
     task would become Waiting, and you would have to re-link each one to get it back.
   - **It mislabels the "my move" quarter**, as shown in §3.
   - **It contradicts the core of sticky lanes:** "Removing a link never changes the
     lane." That is a deliberate protection, and an automatic flip would weaken it for
     every gesture that removes a link.

4. **The plan does not say how Waiting items come back.** Without a review cadence and a
   staleness rule, Waiting becomes a black hole, which is GTD's classic failure ("follow-ups
   not done"). The requirement needs a resurfacing rule.

5. **It does not say how Waiting relates to the rest of the system:** Blocked, the decay
   ladder, lane caps, the `]w` lane walk and `w` mark, status groups and badge rows,
   dependency promotion rank, snooze, the Gmail `#awaiting_reply` hold, and Mac Capture.
   Each one needs an explicit rule (§6).

6. **The naming will collide.** The `[/]` lane already has three names: In Progress
   (Tasks), PENDING (dash and chips), and WIP (decay ladder and Rotten Logs). Adding
   "WAITING" next to "PENDING", two near-synonyms, will confuse you on every chip row.

7. **The cost is easy to underestimate.** Rust has no single status classifier. I count
   about 128 raw lane-symbol matches in 67 non-test Rust files, plus about a dozen
   separate `is_open*` helpers:
   - Some are "not closed" checks (`!matches!(s, 'x'|'X'|'-')`). These would accept `[w]`.
   - Some are allowlists. Gmail's `OPEN_STATUSES = [' ', '*', '/', '?']`, used by the
     watch scan, mail close and reopen, would silently ignore a Waiting task.

   bob-plugins has about 168 similar matches across 76 source files (cycler, nav walk,
   ledger-tools dash, chips and footers, link marks), plus the `task-statuses.css`
   snippet and Mac Capture's rendering. This is a cross-repo epic.

## 5. Options considered

| Option | What it is | Verdict |
|---|---|---|
| **A. Literal derived Waiting** | Reconcile flips `[/]`↔`[w]` based on whether today's open Pomodoros link the task | **Reject.** Copies Today onto task lines (churn and races), flips the whole lane at midnight, mislabels "my move", breaks "unlinking never changes the lane". |
| **B. Read-time "idle WIP" view, no new symbol** | Dash, walk and caps treat unlinked `[/]` as WAITING at read time | **Fallback only.** Cheapest option and fits ledger-today, but it still labels "my move" as waiting, the note checkbox can't show it, and there is no way to say "their move". |
| **C. `#waiting` tag on `[/]`** | A tag on top of WIP, like `#awaiting_reply` | **Reject.** The checkbox says WIP while the lane says something else, and every surface still has to branch on the tag. Tags in this vault are mostly user-owned. |
| **D. Defer with `[scheduled::]`** (Blocked) | Treat a wait as a future-dated block | **Reject for agent waits.** Lanes don't survive Blocked: recovery returns the task to Ready and loses "in flight", and the item is buried among 556 Blocked rows. Still right for **dated** waits such as Gmail replies. |
| **E. Sticky, user-set `[w]` lane; links raise it to WIP** | Explicit gestures put a task in Waiting; a direct link raises it to `[/]`; leaving WIP always asks "Waiting or Next?" | **Recommend.** Keeps your invariant in effect, enforced where you act; reuses `x*` park; gives Waiting its own cadence and staleness rule. |

## 6. Recommended design (Option E)

![How does a task move between Next, WIP, and Waiting? A state diagram: Next goes to WIP when worked (=x close, Alt+[); WIP goes back to Next when unlinked as my move (or Alt+[); WIP goes to Waiting when parked (x*) or unlinked as their move; Waiting returns to WIP automatically when linked again today; Waiting goes to Next via the stale-wait card (chase it); WIP and Waiting both go to Done.](waiting_status_lane__cld_lifecycle.png)

*Linking is the only way back into WIP from Waiting, and it happens automatically. A WIP
task that loses its last live link is always asked whether it is Waiting (their move) or
Next (my move). Nothing changes status silently.*

```mermaid
---
title: "How does a task move between Next, WIP, and Waiting?"
accTitle: "Recommended WIP and Waiting lifecycle"
accDescr: "Linking makes a Waiting task WIP; losing the last live link asks whether a WIP task is Waiting or Next; stale waits step to Next."
---
stateDiagram-v2
  direction TB
  state "Next [*] — committed, my move" as NEXT
  state "WIP [/] — linked under an open Pomodoro today" as WIP
  state "Waiting [w] — their move, not linked (proposed)" as WAIT
  state "Done [x]" as DONE
  NEXT --> WIP: worked (=x close, Alt+[)
  WIP --> NEXT: unlinked, my move (or Alt+[)
  WIP --> WAIT: parked (x*) or unlinked, their move
  WAIT --> WIP: linked again today (automatic)
  WAIT --> NEXT: stale-wait card, chase it
  WAIT --> DONE: received, close it
  WIP --> DONE: completed
```

### 6.1 The status itself

- **Symbol `[w]`**, Tasks name **Waiting**, type **`ON_HOLD`**, next symbol `x`.
  - Use `ON_HOLD`, not `IN_PROGRESS`, so that the dash's `status.type is IN_PROGRESS` WIP
    block and every IN_PROGRESS consumer keep meaning "active WIP".
  - `ON_HOLD` is already used for Next and Blocked, so Tasks treats Waiting as open.
  - `w` doesn't clash with your custom `task-statuses.css` (no theme alternate-checkbox
    set is in use). It also fits that Waiting joins the `w` lane walk family (§6.5).
- **Blocked still overrides it.** Lanes don't survive Blocked, the same as today.
- **Dependency promotion leaves `[w]` alone.** Only a direct live link counts as active.
  The monotonic `[ ] < [*] < [/]` rank stays as it is.

### 6.2 Ways into Waiting (all explicit)

1. **`x*` park writes `[w]`** when the parked task has no other live link today.
   - This is your existing gesture, and the close's Work Log text ("athena agent")
     becomes the reason for the wait.
   - Plain `x` / `x<N>` (carried into the next placeholder) still writes `[/]`, because
     the task is still active.
2. **Unlinking a WIP task's last live link in Obsidian** (Ctrl+Shift+Enter on a `[/]`
   task or its link) opens the existing Work-summary prompt with two exits:
   - **Enter → Waiting**, with the summary logged as the wait note.
   - **an alternate key → Next** ("my move").

   Esc cancels. This is where "never WIP and inactive" is enforced.

   Capture unlinks can't prompt: `@route+id!`, and a `~K` drop that happens to name a
   `[/]` task. Those leave a brief WIP-inactive state, which the morning walk resolves.
   An optional capture spelling for "unlink to Waiting" can come later if you use those
   paths on WIP tasks often.
3. **Morning walk**: on a due WIP row that isn't linked today, add a **Waiting** answer
   (key to be chosen; it must not collide with existing walk keys).

### 6.3 Ways out of Waiting

- **Any direct link** raises `[w]` → `[/]`: capture `@route:id`, Ctrl+Shift+Enter, the
  picker, or a snooze wake (which links the task). Writers apply this immediately, and
  `bob task reconcile` makes the final call, the same split the docs use for Next promotion.
- **Close** with Done or Cancel, as usual ("received").
- **Stale-wait card → Next**: see §6.4.
- **Snooze** works unchanged. A snoozed task is "not Today" by definition, so a Waiting
  task can be snoozed ("check at 15:30"). At wake it is linked and becomes WIP.

### 6.4 Review, staleness and decay

- **New WAITING walk tier** after NEXT:
  PRE → NEW → PROJECTS → WIP → NEXT → **WAITING** → RECURRING → TICKLER → ROTTEN → POST,
  with `freshness.waiting_interval`. I suggest **2** days: your waits are mostly agent runs
  lasting hours to days. `false` takes the lane out of the walk.
- **Alt+F on a Waiting row** = "still waiting". It stamps the task, asks for an optional
  reason, and logs to the Rotten Log as `kept N× in Waiting`.
- **Waiting gets a stale-wait rung instead of WIP decay.** After `decay.waiting_keeps`
  (suggest 3), the next due keep opens the card: **Enter → Next ("chase it")**, Alt+F
  stays, D drops. This follows GTD: a stale wait turns into your own next action, a
  follow-up.
- **Plain Alt+F on an inactive WIP row should refuse** with a short teaching notice:
  "WIP must be in Today: link it, wait it, or step to Next". That puts your invariant into
  effect at the first review of the day. Today-linked WIP keeps already stamp quietly, so
  in practice the **WIP rung of the decay ladder drops out** and `pending_keeps` is no
  longer needed. This **amends** `task-decay-is-one-ladder`.

### 6.5 Surfaces

- **Lane caps and the `w` mark:**
  - add `plan.max_waiting` (suggest 10, roughly your swarm's daily parallelism);
  - add a `waiting` lane to the `]w` lane walk and to the `w` excess sum;
  - add a WAITING chip.

  The cap keeps Waiting honest: it is for real external waits, not a place to put paused
  work.
- **Dash:** add a WAITING section after NEXT, and rename the user-facing **PENDING → WIP**
  everywhere (chips, dash, notices). The decay ladder and Rotten Logs already say WIP.
  Machine keys (`pending`, `pending_interval`, `max_pending`) can stay as compatible
  aliases.
- **Status groups in area and project notes:** add a **`Waiting`** group between
  `Next & In Progress` and `Blocked`, plus a fifth badge chip. This changes the badge-row
  grammar, so every host that runs reconcile must be upgraded together. The docs already
  carry that caveat for group changes.
- **Task Link marks and CSS:** give `[w]` its own ring glyph and hue in
  `task-statuses.css` and the link-mark ring family.
- **Mac Capture:** it is a thin client, so new lane names in Bob's JSON only need
  rendering on the Mac side. Treat any change to an exhaustive enum in the JSON as a
  contract break and mark the commit `!` (`decisions:mac-capture-is-a-thin-client`).

### 6.6 Deliberately out of scope for v1

- **Gmail `#awaiting_reply` holds stay Blocked holds.** That decision still holds for
  dated waits. Its reopen condition is "lanes must survive a Gmail hold." If you later
  want reply waits to keep their lane, migrate them to `[w]`. That needs a non-blocking
  follow-up date, which v1 doesn't add.
- **No follow-up date field in v1.** `waiting_interval` plus snooze covers it. Reopen this
  if you find yourself wanting "check on this Friday".
- **SASE hand-off (v2, high value).** 26 of 41 waits were agents. Two commands would
  replace polling with events:
  - `bob task wait <ref> --note …` for agents to call when they launch;
  - `bob task wake <ref>` for SASE to call when an epic lands, which moves the task to
    Next with "landed: verify".

  This needs a sase→bob contract, so it is a second epic.

## 7. Requirement adjustments (called out)

| # | Original | Adjusted | Why |
|---|---|---|---|
| R1 | Never Waiting and active | **Kept.** A direct live link raises `[w]` → `[/]` in writers and reconcile. | Same shape as "linking raises Ready → Next". |
| R2 | Never WIP and inactive | **Kept, enforced at gestures and review, not derived.** Losing the last live link asks Waiting or Next. The morning walk refuses a plain keep on an inactive WIP row. Reconcile never flips `[/]` → `[w]`. | Avoids copying Today onto task lines and flipping the whole lane at midnight, and avoids mislabelling the 27% "my move" tasks. |
| R3 | *(new)* "Inactive" splits by whose move it is | Waiting = **their** move (agent, person, time). Paused **my-move** work goes to **Next**. | GTD's Waiting For scope; 11 of 41 WIP keeps were "verify/fix". |
| R4 | *(new)* Waiting must resurface | WAITING walk tier, `waiting_interval` (2), stale-wait card → Next after `waiting_keeps` (3). | Prevents the black hole. |
| R5 | *(new)* `x*` park writes Waiting | When no other live link remains today. | This is your current gesture. The docs already call it "the waiting place". |
| R6 | *(new)* User-facing "PENDING" → "WIP" | Machine keys unchanged. | "PENDING" next to "WAITING" will confuse. |
| R7 | *(new)* Phase 1 is a status-classifier audit | One Rust classifier plus a JS twin; convert the allowlists; add a guard test. | ~140 files hard-code status symbols; allowlists would silently ignore `[w]`. |

## 8. Decisions this touches

Read before planning; a new decision record is needed:

- `decisions:task-lanes-are-sticky`: supersede the rejected alternative "A
  Submitted/Waiting status", and add the WIP exception to "removing a link never changes
  the lane" (the exception is a prompt, not a silent change).
- `decisions:task-decay-is-one-ladder`: the WIP rung is replaced by the Waiting
  stale-wait rung.
- `decisions:recurring-occurrences-walk-when-due` and `decisions:review-walk-is-tiered`:
  new WAITING tier and schema bump.
- `decisions:task-status-is-derived`: its reopen condition is met. Blocked stays derived
  and overrides Waiting.
- `decisions:today-is-read-from-the-ledger`: unchanged, and that is the reason to reject
  Option A.
- `decisions:gmail-reply-wait-is-a-tagged-hold`: unchanged for v1.
- `decisions:w-count-reads-lane-excess` and `decisions:note-ready-cap-counts-the-lane`:
  add the Waiting lane to the excess sum.
- `decisions:bob-cli-releases-ride-a-daily-train`: mark JSON or CLI contract changes with
  `!`, and don't touch versions or CHANGELOG.

## 9. Recommended solution

**Build Option E as a three-phase epic, and get relief now from config:**

0. **Today, no code:** set `freshness.decay.pending_keeps: false`. The WIP walk still
   counts and logs keeps but stops opening "WIP → Next" cards on agent work. This is
   stopgap relief while the epic lands.
1. **Phase 1, status-classifier audit (bob-cli and bob-plugins):**
   - one `TaskStatus` / lane classifier in Rust and its JS twin in the ledger-tools API;
   - convert every allowlist (Gmail `OPEN_STATUSES` first);
   - add a guard test that fails on new raw lane-symbol literals outside the classifier;
   - add `[w]` Waiting (`ON_HOLD`, next `x`) to the vault Tasks config and
     `task-statuses.css`.

   No behaviour change yet.
2. **Phase 2, semantics in bob-cli:**
   - reconcile raises a linked `[w]` → `[/]` and leaves `[w]` out of dependency promotion;
   - `x*` park writes `[w]`;
   - freshness `Lane::Waiting` and `Tier::Waiting` with `waiting_interval`;
   - decay `waiting_keeps` with the stale-wait rung → Next, and the WIP rung retired;
   - `plan.max_waiting`, the `]w` / `w` excess, and the dash WAITING section;
   - the `Waiting` status group with a five-chip badge row;
   - additive JSON fields;
   - a new decision record.
3. **Phase 3, gestures and surfaces (bob-plugins, Mac Capture):**
   - the unlink prompt with Waiting/Next exits;
   - the walk's Waiting answer and the refusal of plain Alt+F on inactive WIP;
   - the `[w]` link-mark ring;
   - the PENDING → WIP relabel;
   - Mac lane rendering.

   Migrate the 7 current WIP tasks through the first morning walk, not a bulk script: 5
   are agent waits and become `[w]`; the rest are your call.
4. **Later (v2):** `bob task wait` / `bob task wake` and SASE epic-landing hooks. Revisit
   the Gmail hold migration only if you want reply waits to keep their lane.

**Bottom line:** the task is worth doing, and your instinct is right that "in flight with
someone else" and "on my desk today" are different states. Make Waiting a lane you put
tasks into on purpose, and let links pull it back into WIP automatically. Don't derive
Waiting from the absence of a link.
