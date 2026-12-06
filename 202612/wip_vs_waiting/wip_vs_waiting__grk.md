# Waiting For is two jobs; only one of them wants a checkbox

> **Research query:** Help decide how to implement `bob.md` `^waitng-status` (“Add new waitng for status”: a task may be WIP and active, or Waiting, and never Waiting-and-active or WIP-and-inactive). Critique the plan. Call out justified requirement changes. End with a recommended solution.

## Bottom line

**Do not implement `^waitng-status` as written.** The one-line spec mixes a GTD Waiting-For list (waiting on a person, an LGTM, a reply) with a Kanban honesty rule (WIP means there is a live Task Link under today's open Pomodoros). Those jobs share a verb and almost no machinery.

The honesty rule is real. On 2026-12-06, `bob plan` reports **PENDING 7 / 13** and **TODAY 12**, and **every Today row is Next `[*]`**. All seven `[/]` tasks are inactive. Three of them on `bob.md` already carry `🛠️ **WORK LOG**` lines `athena agent`. Sticky Pending is doing the swarm-parking job `decisions:task-lanes-are-sticky` assigned it; the checkbox in the home note now reads as “I am working this” while the ledger says otherwise.

**Recommended product:** make WIP mean started-and-Today. Park started work that left Today as Next `[*]`, and keep the Work Log as the “work has begun / an agent has it” record. Use Blocked, `#awaiting_reply`, and `[scheduled::]` for people-waits. Leave snooze as later-today links. Close `^assigned-task-status` in favor of Work Log bullets.

A new `[>]` Waiting checkbox is justified only if the home-note checkbox must keep showing “started” after the last live link is gone. That is a derived face of the existing started bit, written by close/unlink/reconcile, type `ON_HOLD`. It is an epic that reopens `decisions:task-lanes-are-sticky`. It is not this afternoon's BUILD task.

## The request as written

From `~/bob/bob.md`, Next & In Progress, created 2026-12-06, currently `[*]` and linked under today's BUILD Pomodoro:

```bob-task
- [*] #task Add new "waitng for" status! [created::2026-12-06] ^waitng-status
	- [ ] A task should either be able to be WIP and active (has an active task link in today's daily file) or Waiting, never Waiting and active or WIP and inactive.
```

That is the entire spec: a typo in the title, one exclusivity bullet, no symbol, no capture token, no walk tier, no decay rung, no Blocked interaction, no Gmail interaction, no snooze interaction.

Read strictly, the exclusivity rule is about the **WIP / Waiting pair**:

- Allowed: WIP ∧ Today-linked; Waiting (which implies not Today-linked).
- Forbidden: Waiting ∧ Today-linked; WIP ∧ not Today-linked.
- Next may still be Today-linked. Today's twelve Today tasks already are.

“Active” in the bullet matches `decisions:today-is-read-from-the-ledger`: a dedicated Task Link under today's **open** Pomodoros. Closed session links are history. Snoozed rows in `## Snoozed` are not Today.

## Live census (2026-12-06)

| Meter | Value | Source |
| --- | --- | --- |
| TODAY | 12 | `bob plan -f json` |
| Today status mix | 12× Next `[*]`, 0× WIP `[/]` | `today_tasks[].status_symbol` |
| PENDING whole lane | 7 / 13 | `bob plan` `pending` |
| NEXT whole lane | 18 / 21 | `bob plan` `next` |
| On-clock links | 9 / 13 (2 off-clock) | `bob plan` `links` |
| PENDING walk due | 0 | `bob freshness` `pending_due` (all seven `[/]` rows carry `[fresh:: 2026-12-06]`) |

The seven In Progress tasks (`bob query --tasks 'status.type is IN_PROGRESS'`):

| Note | Block | What it actually is |
| --- | --- | --- |
| `bob_better_type_descs.md` | `^report-field-value-descs` | Longer-running WIP, `[keeps:: 1]` |
| `bob.md` | `^worked-gap-time` | Created today; Work Log “athena agent” |
| `bob.md` | `^fix-alt-j` | Created today; Work Log “athena agent” |
| `bob.md` | `^fix-project-cancel` | Created today; Work Log “athena agent” |
| `dev.md` | `^security-information-apollo` | Gmail Task, created today |
| `sase.md` | `^fix-hijack-escalate` | Created today |
| `sase.md` | `^plans-in-research-swarms` | Created 2026-12-04; `[keeps:: 1]` |

This is the exclusivity bug in the vault as it stands: **WIP currently means “started sometime,” and session close (`=x`) produces that state on purpose.** `capture_pomodoro_close` writes `[/]` on a worked Ready/Next task (`apply_startable`); the closed Pomodoro's links then become history, so the task is In Progress and not Today.

The September sticky-lanes research already named this cost: “`[/]` stops meaning worked recently” (`research:202609/retire_now_sticky_lanes_ledger_today`). Three months later the pile is 7 rather than 53, so this is an honesty problem, not an overflow problem.

## Current model

Bob has six checkboxes (`docs/concepts/tasks-and-lanes.md`, `docs/reference/vault-format.md`):

| Checkbox | Lane | Tasks type | Who writes it |
| --- | --- | --- | --- |
| `[ ]` | Ready | `TODO` | New work; Alt+N release |
| `[*]` | Next | `ON_HOLD` | Link of Ready, or Alt+N commit. Sticky. |
| `[/]` | Pending / WIP / In Progress | `IN_PROGRESS` | `=x` close, or Alt+[ / Alt+] on a linked task. Sticky. |
| `[?]` | Blocked | `ON_HOLD` | Derived: open Depends-On, future `scheduled`, or blocked project |
| `[x]` | Done | `DONE` | Complete |
| `[-]` | Cancelled | `CANCELLED` | Cancel |

Today is a **read-time set**, never a seventh checkbox. Dash PENDING already excludes Today (`docs/plan.md`); the CLI PENDING count includes Today. The morning walk excludes Today-linked rows from PENDING (`docs/freshness.md` §4; `decisions:review-walk-is-tiered`). So the PENDING walk and the dash PENDING section are already “inactive WIP.” The dishonest bit is the `[/]` mark on the task line in the area or project note.

Obsidian Tasks `data.json` custom statuses are exactly `/`, `*`, `?`, `-`. Adding a fifth is a vault-format change plus about 77 `customStatuses` / `IN_PROGRESS` fixtures in bob-cli.

```mermaid
---
title: "What does each checkbox currently mean?"
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 18
    wrappingWidth: 240
---
stateDiagram-v2
  state "Ready [ ]" as Ready
  state "Next [*]<br/>committed" as Next
  state "WIP [/]<br/>started, sticky" as Wip
  state "Blocked [?]<br/>derived overlay" as Blocked
  Ready --> Next: link under today
  Next --> Wip: =x close or Alt+]
  Wip --> Next: Alt+[ toggle
  Next --> Ready: Alt+N release
  Wip --> Ready: Alt+N release
  Ready --> Blocked: dep, schedule, or project
  Next --> Blocked: same
  Wip --> Blocked: same
  Blocked --> Ready: causes clear
  Blocked --> Next: causes clear and linked today
```

Caption: Linking promotes Ready to Next; `=x` sets WIP; unlinking leaves both sticky. Blocked overwrites the checkbox and recovery does not restore the previous lane.

## Governing decisions

Cite these as `decisions:<keyword>` before any plan that would change lanes.

| Decision | What it already chose | What Waiting would reopen |
| --- | --- | --- |
| `decisions:task-lanes-are-sticky` | Next and Pending are sticky. Unlink never lowers them. Bryan **cancelled a Submitted/Waiting status**; “WIP status should fill this role.” Swarm work parks in Pending. | Claim 3 (unlink never changes the lane) for WIP; the cancelled Waiting status |
| `decisions:task-status-is-derived` | Blocked is derived. Writers change inputs (links, deps, schedule). Reconcile has the last word. Partly superseded for Next/WIP. | A new authored checkbox that reconcile must also enforce against the ledger |
| `decisions:today-is-read-from-the-ledger` | Today is live Task Links under open Pomodoros. Never a tag or field on the task line. | Writing a Waiting checkbox from Today membership is a second copy of the ledger, the `#today` failure mode in miniature |
| `decisions:gmail-reply-wait-is-a-tagged-hold` | Gmail waits with exact `#awaiting_reply` plus one `[scheduled::]` nudge. **Rejected `[w]` waiting checkbox** because Blocked already covers a future date. | Reusing `[w]` or folding reply-holds into Waiting |
| `decisions:projects-block-from-prj-line` | Rejected `status: waiting` as a blocking reason. Status stays derived from the line. Blocked tasks keep no live Today links. | Waiting as a blocking reason; Waiting surviving Blocked |
| `decisions:task-decay-is-one-ladder` | Rungs are WIP → Next → Ready → P1…P4. Blocked is an overlay, never a rung. | A seventh rung, or Waiting sharing the WIP rung |
| `decisions:review-walk-is-tiered` | PRE → NEW → PROJECTS → PENDING → NEXT → RECURRING → TICKLER → ROTTEN → POST. Today-linked rows skip PENDING. | A WAITING tier, or PENDING retargeted at a new symbol |
| `decisions:w-count-reads-lane-excess` | Mac `w` is Σ excess over WIP + NEXT + READY caps. | A lane joining or leaving that sum |
| `decisions:unblocked-tasks-resurface-as-ticklers` | Blocked → Ready writes `[unblocked::]`. Recovery does not invent a lane. | Restoring Waiting after a hold lifts |
| `decisions:mac-capture-is-a-thin-client` | Mac renders what bob returns. | Any new status in capture JSON / idle agenda groups |

Primary evidence for the Waiting cancellation: `done/bob_done.md` `^submitted-status`, cancelled 2026-09-30, cancel log *“No need for this. WIP status should fill this role.”* The sticky-lanes final report treated Pending as “GTD's Waiting-For list plus WIP” and listed “a separate Submitted or Waiting status” among rejected alternatives (`research:202609/retire_now_sticky_lanes_ledger_today`).

## Sibling ideas already in the vault

These three open tasks and two shipped holds are the same design space. Shipping Waiting without them produces three new checkboxes in a month.

| Item | Status | Relationship |
| --- | --- | --- |
| `^assigned-task-status` (`[@]` for agent work) | Blocked, scheduled 2026-12-08 | Bryan's own note on 2026-10-27: “I'm not sure I love this one now. Maybe an agent log bullet would be better?” Work Logs already record `athena agent`. |
| `^snoozed-task-status` | Blocked, scheduled 2026-12-16 | Links `done/bob_done#^snoozed-tasks`; asks whether snooze should be a status; “Obsoletes?” `^assigned-task-status`. Snooze is already a same-day **link parking lot** (`docs/snooze.md`, glossary: Snoozed Task), not a checkbox. |
| Gmail `#awaiting_reply` | Shipped | People-wait for mail, as a tagged schedule hold, with `[w]` explicitly rejected. |
| Legacy `wait.md` / `wait_work.md` | Zorg conversion, ticks in Feb 2026 | GTD `@WAIT` lists (Kelly, LGTMs, chimney, gift cards) were **not** migrated into Bob `#task` rows. Bob replaced that list with Blocked, sticky WIP, and scheduled ticklers. |
| Bank “Waiting” and blocked-marks `waiting` paint | Shipped, different nouns | Bank waiting checkboxes are unacked rows. Blocked-marks `waiting` is the hollow family for deferred Blocked (`docs/blocked-marks.md`). A task lane named Waiting collides with both in speech. |

Bryan already annotated Allen on this exact failure mode in `lit/gtd.md`: *“if something you're 'Waiting For' is included on one of your action lists, you'll continually get bogged down by nonproductive rethinking”* (GTD ch. 7, p. 140). A Waiting **status on the same task you also pull into Today** cannot be that list. GTD Waiting For stays waiting while a separate next action (“nudge Kelly”) is what you do today.

```mermaid
---
title: "Which waiting job is this task?"
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 16
    wrappingWidth: 260
---
flowchart TD
  Q1{{"`**Who is the work waiting on?**`"}}
  Q2{{"`**Is it later today?**`"}}
  Q3{{"`**Must the home checkbox say started?**`"}}
  MAIL["`**Gmail hold**<br/>#awaiting_reply + scheduled`"]
  PEOPLE["`**Blocked tickler**<br/>scheduled nudge or Depends-On`"]
  SNOOZE["`**Snooze**<br/>## Snoozed link row`"]
  NEXT["`**Next [*]**<br/>unlink WIP, keep Work Log`"]
  DERIVE["`**Derived [>] Waiting**<br/>inactive face of started`"]
  Q1 -->|Gmail thread| MAIL
  Q1 -->|A person or LGTM| PEOPLE
  Q1 -->|Me, or an agent I started| Q2
  Q2 -->|Yes| SNOOZE
  Q2 -->|Another day or parked| Q3
  Q3 -->|No| NEXT
  Q3 -->|Yes| DERIVE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  class Q1,Q2,Q3 decision
  class MAIL,PEOPLE,SNOOZE,NEXT outcome
  class DERIVE focus
```

Caption: People-waits already have holds. Later-today already has snooze. Parked started work is Next plus a Work Log unless the home checkbox itself must keep saying started.

## Is this a good idea?

**The diagnosis is good. The prescribed new status is not, until the two jobs are split.**

What is right in the exclusivity bullet:

- WIP-with-no-Today-link is a lie the sticky-lanes cost table already accepted.
- Waiting-with-a-Today-link is also a lie: if it is on the ledger, you are working it.
- Agent-swarm parking is the actual traffic. That is why Pending exists.

What is wrong in “add a Waiting For status”:

1. **The name is GTD Waiting For; the rule is Kanban WIP-limit tightening.** GTD Waiting For is delegated work you review weekly, with a follow-up date, sitting off the next-action lists. The exclusivity rule is “started work is either on today's ledger or parked.” Using one checkbox for both makes it impossible to nudge a person today while the original item stays waiting.
2. **Pending already is the parked-WIP view.** Dash PENDING excludes Today. The PENDING walk excludes Today. Caps, chips, decay, and the Mac `w` mark already treat `[/]` as that lane. A new status that only renames inactive WIP pays an epic's cost for a label.
3. **WIP already fills this role, on purpose.** `^submitted-status` was cancelled the same week sticky lanes shipped, with that sentence in the cancel log. Reopening it needs a new decision record and a reason the 2026-09-30 reason is now false. “The checkbox looks like I am working it” is a reason. “I want GTD Waiting For” is a different reason, and Blocked plus `#awaiting_reply` already cover it.
4. **Session close is the writer that creates the lie.** `=x` → `[/]` → closed links fall out of Today. Any exclusivity rule has to specify that path. The current spec does not.
5. **A seventh checkbox is status inflation next to two other open status proposals** (`[@]` assigned, snoozed-as-status) and two shipped wait mechanisms.
6. **Reconcile-enforced exclusivity copies the ledger onto the task line.** That is the `#today` tag design `decisions:today-is-read-from-the-ledger` rejected: churn, races, missed runs, a machine-owned mark next to human-owned lanes.

WIP volume is the other way from September (53 → 7). Caps and the decay ladder are working. This is not an emergency.

## Critique of the plan in general

There is no plan. There is a Next task with one sub-bullet, created the same morning three other `bob.md` WIPs were handed to athena agents. Treating that as an implementation brief invents the missing 80%.

Gaps that would otherwise be filled in by whoever codes first:

- **Symbol and Tasks type.** Dashboard PENDING uses `status.type is IN_PROGRESS`; CLI PENDING uses `status.symbol is /` (`docs/plan.md`). A Waiting status typed `IN_PROGRESS` lands in the dash PENDING block. Typed `ON_HOLD` it joins Next and Blocked and disappears from that block. Symbol queries have to win everywhere.
- **How you enter Waiting.** Authored gesture vs automatic on last-link removal vs both.
- **How you leave Waiting.** Linking today → WIP is the exclusivity reading. Linking today → Next is the sticky-lanes reading. They disagree.
- **Alt+] on an unlinked task.** Today it can set `[/]` without a link, which the exclusivity rule forbids. The gesture must also link, or refuse.
- **Blocked.** Lanes do not survive `[?]`. Recovery returns Ready unless linked today. Waiting would share that loss unless Blocked becomes an overlay (explicitly rejected).
- **Decay.** Is Waiting the WIP rung, a new rung, or an overlay like Blocked? Today-linked WIP already skips the PENDING walk, so only inactive `[/]` decays. A derived Waiting lane inherits that for free if PENDING retargets at the new symbol.
- **Capture.** Link path allowlist is Ready, Blocked, Next, In Progress (`docs/capture.md`). Picker groups are `queued > in_progress > next`. `%s` / `%z` / `%p` are the how-family (`decisions:capture-task-directives-are-line-owned`). `%w` is free and would be a `feat!` grammar bump. Skip it in a first slice.
- **Mac.** Thin client: agenda groups, marks, and any new JSON field need a bob contract first (`decisions:mac-capture-is-a-thin-client`).
- **Naming collisions.** Bank waiting, blocked-marks `waiting` paint, Gmail “Waiting for reply” view, walker footer `WAITING` on the bank `b` walk.

Would I take a different approach? **Yes: tighten WIP to Today, park the rest as Next, and keep people-waits on the holds that already exist.** That is the smallest change that makes the exclusivity bullet true without a seventh checkbox.

## Requirement adjustments

Justified changes to `^waitng-status`. Each is a recommendation, not a silent rewrite of the task.

| # | As written | Adjustment | Why |
| --- | --- | --- | --- |
| **A1** | Title “waitng for” | Rename the block id and title to **Waiting** once the job is chosen; keep `^waitng-status` as a historical alias if anything already links it | Typo. “Waiting For” in the GTD sense is a different product. |
| **A2** | One status covering people-waits and parked WIP | Split the jobs. This task owns **WIP iff Today-linked**. People-waits stay Blocked / `#awaiting_reply` / `[scheduled::]` | Gmail already rejected `[w]`. GTD Waiting For on an action checkbox causes the rethinking Bryan highlighted in `lit/gtd.md`. |
| **A3** | New authored checkbox | Prefer **no new checkbox**: last live-link removal and `=x` that leaves no live link write Next `[*]`; Work Log keeps “started” / “athena agent” | Next already means committed-not-today (`decisions:today-is-read-from-the-ledger`). Work Logs already exist on the three agent WIPs. |
| **A4** | If a checkbox is required for started-parked | Derived `[>]` Waiting, Tasks type `ON_HOLD`, written by close/unlink/reconcile from the started bit ∧ ¬Today | Type `IN_PROGRESS` would be swallowed by dash PENDING. Symbol `w` was rejected for Gmail. `@` is claimed by `^assigned-task-status`. |
| **A5** | Unspecified close path | `=x` still sets started; if the worked task has no remaining live Today link after the close, the checkbox is Next (A3) or Waiting (A4), never leftover `[/]` | Close is the writer that currently creates inactive WIP. |
| **A6** | Unspecified link path | Linking Waiting/Next does **not** by itself set WIP. `=x` or Alt+] on a **Today-linked** task sets WIP. Alt+] without a live link refuses | Matches “WIP and active.” Next remains the committed Today lane (today: 12/12). |
| **A7** | Unspecified Blocked | Blocked still overrides. Recovery still recomputes; it does not restore Waiting. No hidden previous-status field | `decisions:projects-block-from-prj-line` and the Blocked overlay rejection. |
| **A8** | Unspecified decay/walk/caps | PENDING walk, `pending_interval`, `pending_keeps`, PENDING cap, and dash PENDING follow **parked started work** (today: the seven `[/]` rows). Today-WIP lives in TODAY and the link cap only | Today-linked rows already skip PENDING. Caps should stop double-counting them. |
| **A9** | Unspecified siblings | Close `^assigned-task-status` as Work Log. Keep snooze as `## Snoozed`. Do not migrate `#awaiting_reply` | Three status proposals in one month is inflation. Bryan already preferred an agent log bullet. |
| **A10** | Implement from this Next item | Author a plan that cites `decisions:task-lanes-are-sticky` and writes a superseding decision **before** code. First slice is reconcile + close + unlink. Capture `%w` and Mac chrome later | Surface is vault-format + hooks + cycler + dash queries + freshness schema + plan caps + `w` excess + ~77 fixtures. Likely `feat!`. |

## Alternatives

**Alt 0 — Display-only parked mark (smallest experiment).** Keep `[/]`. Paint inactive WIP with a parked glyph, the way snooze paints `⏰` and Today paints 🍅. Dash PENDING already lists them. Confirms whether honesty-in-the-home-note is even the itch. Does not satisfy a new status, and leaves Alt+] able to create unlinked WIP.

**Alt 1 — WIP iff Today-linked; else Next (recommended).** Unlink of the last live link, and `=x` with no remaining live link, write `[*]`. Alt+] without a live link refuses. Started history lives in the Work Log and 🍅 history under closed Pomodoros. No Tasks config change. Reopens sticky-lanes claim 3 for WIP only. Next's cap is 21 with 18 used; folding seven parked WIPs would land around 25 and trip `next_cap_exceeded` until a few are released. That pressure is the point of sticky lanes.

**Alt 2 — Derived `[>]` Waiting (only if Alt 1 loses “started” in the home note).** Started remains sticky. Reconcile/close/unlink write `[/]` when started ∧ Today-linked, `[>]` when started ∧ ¬Today-linked. PENDING retargets at `>`. Type `ON_HOLD`. Same exclusivity, more surface. Needs a new decision that supersedes the 2026-09-30 Waiting cancellation.

**Alt 3 — Authored seventh sticky lane.** A wait keymap, a capture token, a walk tier, a cap, a decay story, and a hand-edit that reconcile must not clobber. This is the spec as a naive reader would implement it. It recreates `#today`-style drift and status inflation.

**Alt 4 — GTD Waiting For as a tagged hold.** `#waiting` plus `[scheduled::]` plus a person in the description, copied from `#awaiting_reply`. Right for Kelly / LGTM / chimney. Wrong for agent parking. Does not implement the exclusivity bullet.

**Alt 5 — Person as a Depends-On target.** A real `#task` for “Kelly calls the chimney sweep,” and the original stays Blocked until it closes. Heavy for “waiting on an LGTM,” correct when the other person has a trackable action.

## Recommended solution

**Ship Alt 1, and treat Alt 2 as a follow-up only if the home-note checkbox still feels wrong after a week of parked work sitting in Next.**

Do this, in order:

1. **Rewrite `^waitng-status` around exclusivity, not around GTD Waiting For.** The task becomes: WIP exists only while the task has a live Task Link under today's open Pomodoros; `=x` and Alt+] are the writers that create it; losing the last live link writes Next; Alt+] with no live link refuses.
2. **Leave people-waits on the holds that already exist.** Gmail keeps `#awaiting_reply`. Other people-waits get a scheduled tickler or a Depends-On target. Revive `wait.md` as a Bob `#task` note only if a weekly Waiting-For review is still wanted after that; do not encode it as a checkbox type.
3. **Close `^assigned-task-status`.** Agent ownership is a Work Log line. The three in-flight `bob.md` agent WIPs already demonstrate it.
4. **Leave snooze as later-today Task Links.** Same-day clock parking is not a lane (`docs/snooze.md`).
5. **Write a new decision** that amends `decisions:task-lanes-are-sticky` claim 3 for WIP: removing the last live Today link lowers `[/]` to `[*]`. Next stays sticky. Release (Alt+N) remains the only path to Ready. Blocked still overrides.
6. **Retarget PENDING meters at remaining `[/]`**, which under this rule are Today-linked started tasks (today: zero). The seven current inactive WIPs become Next and show up in the NEXT walk tomorrow unless released. Expect a one-time NEXT cap bump or a short triage.
7. **Do not add capture grammar or a Mac-only status in the first slice.** Close, unlink, Alt+], and reconcile are the writers. Mac follows bob JSON.
8. **Park Alt 2 (`[>]`) behind a week of living with Alt 1.** If Next-with-a-Work-Log is enough, stop. If the home note must keep saying started, then Alt 2 is the derived Waiting status: symbol `>`, type `ON_HOLD`, PENDING walk and cap move to `>`, WIP `[/]` is Today-only, same exclusivity, new decision, `feat!` Tasks config.

That sequence makes the exclusivity bullet true, keeps GTD Waiting For off the action lists, avoids a seventh checkbox until there is proof one is needed, and treats the September cancellation as something we reopen with evidence rather than something we ignore.

If Bryan's intent really is GTD Waiting For (Kelly, LGTMs, replies) and the exclusivity bullet was only a consistency note, **skip the checkbox entirely and extend the Gmail hold pattern** (`#waiting` + nudge date + person). That is a small tagged-hold epic, and it should not share a task id with “WIP must be Today-linked.”

## Implementation sketch for Alt 1 (the first slice)

Writers, all existing:

- `capture_pomodoro_close::apply_startable` already sets `[/]` from ` ` or `*`. After the close plan's live-link set is known, if the task is not in that set, write `[*]` instead (or write `[/]` and immediately demote). Carried-into-the-next-placeholder tasks stay `[/]` and Today.
- Ctrl+Shift+Enter unlink of the last live link: if checkbox is `[/]`, write `[*]` (Today's unlink already must not release; this is the one new demotion).
- `bob task reconcile`: if symbol is `/` and the task is not in today's live-link set, write `*`. Inverse: never invent `[/]` from a link (linking still leaves Next alone).
- Nav Alt+] : require a live Today link, else refuse with teaching copy. Alt+[ on Today-linked WIP stays the Next toggle.

Tests to add, not a new crate:

- Close with carry → `[/]` and Today.
- Close without carry → `[*]`, Work Log still written.
- Unlink last live WIP link → `[*]`.
- Reconcile idempotence on a `[/]` with no live link.
- Alt+] unlinked refuses.
- Blocked still consumes live links and overwrites both.

Docs: `docs/concepts/tasks-and-lanes.md` state diagram, `docs/task-status-hooks.md` sticky exception, `docs/reference/vault-format.md` writer column for `[/]`, `docs/plan.md` PENDING whole-lane definition.

This slice stays inside bob-cli + bob-plugins cycler/nav. It does not touch Tasks `data.json`. Mac idle agenda keeps using bob's groups.

## Cost if Alt 2 is later chosen

A derived `[>]` Waiting status touches:

- Vault Tasks `customStatuses` (fourth custom status today; fifth after this).
- `docs/reference/vault-format.md` lane table and every concept page that lists six checkboxes.
- Reconcile, capture link allowlist, capture picker groups, cycler, Task Card lane row.
- Dash PENDING query (must switch from `status.type is IN_PROGRESS` to a symbol query).
- Freshness schema / PENDING tier membership / decay WIP rung sharing.
- `bob plan` pending predicate and `w` excess (`decisions:w-count-reads-lane-excess` reopens).
- On the order of 77 bob-cli files that already mention `customStatuses` or `IN_PROGRESS`.
- bob-plugins marks, and any Mac rendering of a new `status_symbol`.

That is a `feat!` epic across bob-cli, bob-plugins, and possibly bob-mac-capture. It is not a single Next item on a BUILD Pomodoro.

## Open questions for Bryan

1. **Is the itch checkbox honesty, or a GTD Waiting-For list?** If honesty, Alt 1. If Kelly/LGTM, tagged hold. If both, two tasks.
2. **May parked agent work sit in Next?** The Work Log already says `athena agent`. If the home checkbox must keep saying started, that is Alt 2.
3. **Confirm `^assigned-task-status` dies** in favor of Work Log bullets, matching the 2026-10-27 note on that task.
4. **Confirm snooze stays a section, not a status**, so `^snoozed-task-status` can close or narrow to marks-only.

## Sources

- Vault task: `~/bob/bob.md` `^waitng-status`, `^assigned-task-status`, `^snoozed-task-status`; `~/bob/done/bob_done.md` `^submitted-status`.
- Legacy GTD lists: `~/bob/wait.md`, `~/bob/wait_work.md`; annotation `~/bob/lit/gtd.md` (`^z-240824-2u`).
- Live meters: `bob plan -f json` and `bob query --tasks 'status.type is IN_PROGRESS'` on 2026-12-06; `bob freshness -f json` schema 16.
- Decisions: `task-lanes-are-sticky`, `task-status-is-derived`, `today-is-read-from-the-ledger`, `gmail-reply-wait-is-a-tagged-hold`, `projects-block-from-prj-line`, `task-decay-is-one-ladder`, `review-walk-is-tiered`, `w-count-reads-lane-excess`, `unblocked-tasks-resurface-as-ticklers`, `mac-capture-is-a-thin-client`, `capture-task-directives-are-line-owned`.
- Prior research: `research:202609/retire_now_sticky_lanes_ledger_today` (Pending as Waiting-For plus WIP; Waiting status rejected).
- Contracts: `docs/concepts/tasks-and-lanes.md`, `docs/reference/vault-format.md`, `docs/task-status-hooks.md`, `docs/plan.md`, `docs/freshness.md`, `docs/snooze.md`, `docs/capture.md` link allowlist, `docs/blocked-marks.md` waiting paint family.
- Close writer: `src/native/capture_pomodoro_close/linked_tasks.rs` `apply_startable`.
- Tasks registry: `~/bob/.obsidian/plugins/obsidian-tasks-plugin/data.json` `customStatuses`.
