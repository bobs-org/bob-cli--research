# WIP vs Waiting: what to build for `^waitng-status`

> **Research query:** Is working the `^waitng-status` task in `~/bob/bob.md` a good,
> well-thought-out idea, and what is the best way to implement it? Critique the plan,
> say whether a different approach would be better, make any justified requirement
> adjustments with each one clearly called out, and end with a recommended solution.

![Infographic summarizing WIP vs Waiting: the recommended v1 read-time WIP and Parked split of started tasks, the evidence that the need is real, what to preserve, why not to add a new checkbox now, and the triggers for reopening a stored waiting lane](wip_vs_waiting_infographic.png)

## Bottom line

**The itch is real and well-evidenced, but do not implement it as a new stored
checkbox, and do not let any automation flip a checkbox based on Today membership.**
All five researchers independently reached the first conclusion from different
directions, and [the second is unanimous](#where-the-researchers-agreed). The
requirement bullet defines Waiting as a pure function of state Bob already has —
started (`[/]`) and not linked under today's open Pomodoros — so a second stored
symbol would carry zero new information while copying the ledger onto task lines, the
exact design `decisions:today-is-read-from-the-ledger` retired with `#now` and the
`#today` tag.

**Recommended solution (phased):**

1. **[v1 — read-time split, no vault-format change](#parked-marks-and-one-vocabulary).**
   Keep `[/]` as the only stored started lane. In display, a `[/]` task linked under
   today's open Pomodoros is **WIP** (solid mark, 🍅); an off-Today `[/]` task is
   **Parked** (hollow mark, with a hover tooltip surfacing its latest Work Log note,
   e.g. `Parked · athena agent`); a snoozed `[/]` task keeps its existing Later/⏰
   treatment. Unify the current three-way `In Progress / WIP / PENDING` label drift to
   this two-name rule as copy-only changes; machine keys, JSON fields, and the Tasks
   config stay untouched.
2. **People-waits stay where they are.** Gmail keeps `#awaiting_reply` + nudge;
   other person- or date-waits keep Blocked ticklers (`Depends-On`, `[scheduled::]`).
   Do not route agent parking through Blocked.
3. **Escalate to a stored `[w]` lane only behind explicit triggers**
   ([listed below](#escalation-path)). If triggered, build
   [cld's explicit-gesture design](#figure-proposed-waiting-lifecycle) as a
   cross-repo epic, with a shared status-classifier audit as its mandatory first
   phase.
4. **[Fold the sibling status proposals into this decision](#fold-the-sibling-proposals-in)**:
   `^assigned-task-status` (`[@]`) is covered by the Work Log tooltip (matching
   Bryan's own 2026-10-27 doubt), and `^snoozed-task-status` stays a section + marks,
   not a status.

The requirement is adjusted — the stored-status ask and the "never WIP and inactive"
stored rule are both changed — and every adjustment is called out in
[the requirement adjustments](#requirement-adjustments-explicitly-called-out).

## What the task precisely asks

**Question:** `~/bob/bob.md:65` asks to add a new "waitng for" status with one
requirement: *"A task should either be able to be WIP and active (has an active task
link in today's daily file) or Waiting, never Waiting and active or WIP and
inactive."* Is this a good idea, and what is the best implementation?

```markdown
- [*] #task Add new "waitng for" status! [created::2026-12-06] ^waitng-status
	- [ ] A task should either be able to be WIP and active (has an active task link in today's daily file) or Waiting, never Waiting and active or WIP and inactive.
```

"Active" matches Bob's existing **Today** definition exactly
(`decisions:today-is-read-from-the-ledger`): a dedicated Task Link under one of
today's **open** Pomodoros. Closed 🍅 lines are history; snoozed rows are not Today.
The bullet makes WIP and Waiting two halves of one started state split by Today
membership — a total function of existing state (gem's "zero-bit theorem"). Nothing
else is specified: no symbol, no entry/exit gestures, no review cadence, no Blocked
or snooze interaction, no migration. The title's GTD phrase ("waiting for") and the
bullet's rule are two different products (grk): a Waiting-For list tracks things
*someone else* owes you; the bullet is a Kanban honesty rule about today's plan.

## Verified evidence

The five reports converged on the facts below; the lead re-verified the starred
items directly.

### How the started lane is used today

**The vault today (2026-12-06).** Ready 48 · Next ~18 (12 of them Today — every
Today row is `[*]`) · **`[/]` 7, all off-Today** · Blocked 556. `bob plan`: PENDING
7/13, NEXT 18/21, TODAY 12. Five of the seven `[/]` rows were parked this morning
with `x*` closes and the Work Log note "athena agent"; the other two are
`apollo research` waits from earlier days.

**It is almost always agent parking (gem, longitudinal).** Over 2026-11-20 →
2026-12-06, 158 of 178 transitions into `[/]` (88.8%) landed off-Today immediately
(`x*` park); ~91% of Oct–Dec Work Log entries record delegated agent/async work.

**But a meaningful minority is paused self-work (cld; lead-verified\*).** Of 66
unique "kept in WIP" Rotten Log entries vault-wide, 27 give no reason; of the
reasoned remainder, roughly two-thirds to three-quarters are external waits
("athena agent running", "Waiting on bob-cli-o6 to finish!") and the rest are
"my move" ("Need to verify this still.", "still mid-refactor"). Any design that
labels *all* off-Today started work "Waiting" misdescribes that minority.

**The daily WIP walk is the agent-completion sweep (gem; lead-verified\* from
`.bob/stats/review/*.jsonl`).** Since Nov 1: 430 pending-tier answers — **63%
`done`**, 18% `keep`, 18% `today`. Bryan closes finished agent work *in* this walk.
Decay, by contrast, barely fires: only 3–4 `WIP → Next` steps ever, against
`pending_keeps: 2`, because `[/]` turns over in 0–2 days. So the review mechanism is
working, and removing parked work from daily review (e.g. by burying it in Blocked)
would break the sweep that closes it.

### Prior art and reopen conditions

**Prior art is consistently against a new checkbox.** Bryan cancelled a
Submitted/Waiting status on 2026-09-30 ("No need for this. WIP status should fill
this role", `done/bob_done.md` `^submitted-status`); `[B]` Blocked was retired
unused; `[^]` verify and `[&]` statuses were cancelled; `[@]` assigned is doubted by
Bryan's own note. `decisions:task-lanes-are-sticky` lists "A Submitted/Waiting
status" as a rejected alternative and R12 pins `[/]`'s "In Progress" name and
IN_PROGRESS type; `decisions:gmail-reply-wait-is-a-tagged-hold` explicitly rejected
a `[w]` checkbox for reply waits; `docs/capture.md:5943`\* states "Parking is a
close outcome, not a new task status: `[/]` keeps its In Progress name, and the
existing sticky-lane PENDING behavior provides the waiting place."

**Two reopen conditions exist, though (cld; lead-verified\*).**
`decisions:task-status-is-derived` reopens when "a status is needed that no ledger,
dependency, or schedule input can express" — an undated agent wait is arguably that —
and `decisions:task-decay-is-one-ladder` reopens when "WIP grace proves too short
for agent epics". Reconsideration is legitimate; it is just not free.

### Blast radius and naming drift

**A new symbol is a cross-repo epic.** Counting methods differ (cld: ~128 raw
status-symbol matches in 67 non-test Rust files + ~168 in 76 bob-plugins files;
gem: 88 + 93 + 45 Swift files), but the conclusion is shared and the lead verified
the sharpest hazards\*: Gmail's `OPEN_STATUSES = [' ', '*', '/', '?']`
(`src/native/gmail/sync/scan.rs:36`) would silently ignore a `[w]` task in watch,
reopen, and archive logic, and `freshness::state::lane_for_row`
(`src/native/freshness/state.rs:160`) maps only `/` and `*` to walk lanes — an
ON_HOLD-typed `[w]` would **drop out of the review walk entirely** unless every
consumer is taught about it. There is no single status classifier today.

**The naming mess is real (gem; lead-verified\*).** One lane wears three names:
"In Progress" (Tasks config, status groups, capture), "PENDING" (dash, `bob plan`
chips, `max_pending`), "WIP" (`bob walks` labels at `src/native/walks/mod.rs:176`,
decay ladder, Rotten Logs) — the walker footer ships a `WIP = PENDING` legend to
translate Bob to itself. And "Waiting" is already taken three times over\*: the
blocked-marks `waiting` paint family (`docs/blocked-marks.md`), the
`projects.base#🚀 Active & Waiting` Base, and bank "Waiting" rows (plus SASE's
`%wait` directive in Bryan's speech).

## Where the researchers agreed

- The distinction between "on today's plan" and "started, parked elsewhere" is real
  and worth surfacing (5/5).
- A reconcile-enforced stored flip of the checkbox from Today membership is wrong:
  it mirrors the ledger onto task lines, makes midnight a lifecycle event (every
  linked `[/]` would flip when yesterday's Pomodoros stop being today's), churns git,
  races hand edits between reconcile runs, and breaks sticky-lane claim 3 (5/5).
- "Never Waiting and active" is the sound half of the invariant: whatever shape
  Waiting takes, a live Today link must defeat it (5/5 — in a projection it holds by
  construction; in a stored lane, linking raises `[w] → [/]`, the same shape as
  Ready → Next promotion).
- Gmail and dated people-waits stay on the existing holds (5/5).
- Any stored symbol requires a status-classifier audit across repos first (explicit
  in cld and gem, implied by cdx's and grk's cost analyses).

## Where they disagreed and how the lead adjudicated

### Store now vs project now

cld alone recommends building the stored `[w]` lane now; cdx and gem recommend a
read-time projection; grk recommends changing stored semantics differently
([below](#demoting-started-work-on-unlink)); mus recommends a tag.
**Adjudication: project now, store only behind triggers.** The zero-bit argument
holds for the requirement as written; the projection is reversible in a session while
a stored symbol costs a 3-repo epic plus migration; and cld's best evidence —
repetitive "athena agent" keep reasons — is substantially answered by showing the
Work Log note on the row itself. cld's design is not discarded: it is the escalation
shape ([escalation path](#escalation-path)).

### Demoting started work on unlink

**grk's Alt 1 (unlink/close demotes `[/]` → `[*]`).** Rejected as v1. It makes the
raw checkbox honest but erases the started/parked bit the data shows Bryan uses —
the pending walk tier (63% done-rate completion sweep) reviews started work apart
from unstarted Next — would push 7 parked rows into a Next lane already at 18/21,
and contradicts the documented parking contract. grk's lasting contributions stand:
the two-jobs framing, the sibling-task inventory, and Bryan's own GTD annotation
(`lit/gtd.md`: a Waiting-For item on an action list causes "nonproductive
rethinking") which warns against *naming* the mixed parked lane "Waiting".

### Waiting overlay on Blocked

**mus's `#waiting` Blocked overlay.** Rejected for agent parking: it buries waits
among 556 Blocked rows, loses the lane on recovery (Blocked recovers to Ready), and
removes them from the daily sweep that closes 63% of them. It remains the **right
future shape for genuine people-waits** — it generalizes the shipped Gmail hold —
but current volume is ~0 (zero `#awaiting_reply` rows today; ~5 of 664 Work Log
entries are external human waits), so defer it until lost follow-ups actually occur.

### Naming

gem says rename PENDING → WAITING; cld says rename PENDING → WIP and reserve WAITING
for the new lane; cdx says keep "Pending" and never say "Waiting" for this lane.
**Adjudication (lead's own, called out): label Today-linked `[/]` "WIP" and
off-Today `[/]` "Parked".** "Parked" is already Bob's word for the gesture that
creates 89% of these rows (`x*`, docs/capture.md), it is honest for both "their move"
and "my move" rows where "Waiting" mislabels the my-move minority, and it collides
with nothing. "Waiting" stays reserved for a future explicit lane. Machine keys
(`pending`, `max_pending`, `pending_interval`, JSON `in_progress`) never change; if
the copy-only rename proves too churny for a surface, cdx's "keep Pending, add a
gloss" is the fallback.

### Snoozed rows

gem would render snoozed `[/]` as Waiting; cdx/cld keep the existing Later/⏰
treatment. **Adjudication: cdx/cld win** — a task deliberately scheduled for 15:30
today is planned today, and the snooze contract already has its own presentation and
wake path.

### Decay and config stopgap

cld proposes `pending_keeps: false` today. Lead-verified data shows decay cards
almost never fire on WIP, so this buys little; skip it, and rely on the decay
decision's own reopen clause if agent epics ever outgrow WIP grace. (Blank-Enter
keeps already stamp without typing a reason.)

## Recommended solution

```mermaid
---
title: "Where does each kind of waiting live?"
accTitle: "Routing waits to existing mechanisms and the read-time split"
accDescr: "A started task keeps the stored slash checkbox; today's ledger splits its display into WIP and Parked; Gmail, people, and dated waits stay on derived Blocked holds; a stored waiting lane is only a proposed escalation."
config:
  flowchart:
    rankSpacing: 13
    nodeSpacing: 14
    wrappingWidth: 170
---
flowchart TD
  Q1{{"`**Waiting on whom?**`"}}
  Q2{{"`**On today's ledger?**`"}}
  MAIL["`**Gmail hold**<br/>tag + nudge date`"]
  HOLD["`**Blocked tickler**<br/>Depends-On or date`"]
  SNOOZE["`**Snoozed row**<br/>later-today link`"]
  WIPD["`**WIP display**<br/>solid mark, Today`"]
  PARK["`**Parked display**<br/>hollow mark, tooltip`"]
  LANE["`**Stored waiting lane**<br/>own walk tier, cap`"]
  Q1 -->|"Gmail thread"| MAIL
  Q1 -->|"person or date"| HOLD
  Q1 -->|"me or my agents"| Q2
  Q2 -->|"yes"| WIPD
  Q2 -->|"snoozed"| SNOOZE
  Q2 -->|"no"| PARK
  PARK -.->|"only if<br/>triggers fire"| LANE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class Q1,Q2 decision
  class MAIL,HOLD,SNOOZE,WIPD,PARK outcome
  class LANE muted
  class LANE proposed
```

*Caption: Every wait already has a home except "me or my agents, off today's plan" —
that case keeps its stored `[/]` and gains only a read-time Parked display; the
stored waiting lane (dashed) is built only if the
[escalation-path triggers](#escalation-path) fire. (Render verified with Mermaid CLI
12.0.0 under the PDF config: 827 × 802 px, fit 78.9%.)*

### Parked marks and one vocabulary

**v1 — bob-plugins + copy.** Follow the shipped blocked-marks/today-marks
architecture (gem's blueprint, cdx's boundaries):

- **Classifier (read-time, pure):** on `#task` rows with stored `/`, when
  `todayCache` is ready — Today-linked ⇒ WIP (existing solid mark + 🍅); snoozed ⇒
  existing Later/⏰ treatment; otherwise ⇒ Parked (hollow amber mark, quieter tint).
  While the cache is cold or just after midnight, omit the mark (truthful-or-neutral)
  rather than guessing.
- **Tooltip:** `Parked · <latest Work Log note>` (e.g. `Parked · athena agent`),
  else `Parked · off today's plan` — this is what makes `[@]` assigned unnecessary.
- **Copy unification to the WIP/Parked rule:** dash `### PENDING Tasks` section and
  chips, `bob plan` chip labels, `bob walks` labels, walker footers (delete the
  `WIP = PENDING` legend), decay-card and `x*` close-preview copy
  (`Parked → stays started`). Copy only: `status_symbol`, JSON keys, config keys,
  Tasks `data.json`, and `### Next & In Progress` group headings are unchanged; no
  `!` release; old CLI / new plugin combinations keep working.
- **Semantics untouched:** whole-lane vs dashboard-section count duality, review
  tiers and intervals, decay ladder, caps, snooze, Blocked derivation, park close.
  Midnight changes pixels, never bytes.
- **Mac Capture:** render Bob-provided labels only (thin client); fix the naming
  variation cdx found (`CapturePullInChoice` says Pending where
  `CaptureTogglePresentation` says In Progress); exact-SHA macOS CI gate applies.
- **Docs + decision record:** update plan/capture/freshness/tasks-and-lanes docs;
  write one decision (e.g. `parked-is-off-today-started-work`) recording the
  display-only split, the naming rule, and the [escalation-path](#escalation-path)
  reopen triggers.
- **Acceptance spot-checks (from cdx):** off-clock links count as Today; duplicate
  aliases dedupe; `x*` preserves `[/]` and history; same-day snooze shows Later, not
  Parked; cold caches show neutral, not mass-Parked; Blocked overrides the display;
  midnight rewrites no bytes, keeps, or logs.

### No change for people-waits

Gmail reply waits keep the tagged hold; person/date waits keep Blocked ticklers or
a real Depends-On task. Revisit mus's generalized `#waiting` overlay only if real
follow-ups start getting lost — that evidence does not exist today.

### Fold the sibling proposals in

Close `^assigned-task-status` (the tooltip is the agent log Bryan already preferred)
and keep `^snoozed-task-status` as marks/sections rather than a status; rewrite
`^waitng-status` itself (fix the typo) to point at this design so the three
proposals do not ship as three checkboxes.

### Escalation path

**Stored `[w]`, only on evidence.** Reopen triggers (set them in the decision record
up front):

1. Real external waits lose follow-ups that the daily walk and tooltips miss.
2. Parked "their move" vs "my move" needs different review cadence, caps, or decay
   — i.e. the stored bit would change behavior, not just display.
3. SASE automation wants a machine-writable wait state
   (`bob task wait <ref>` / `bob task wake <ref>` on epic landing — cld's v2, the
   highest-value future piece).
4. After 2–4 weeks the raw-Markdown checkbox (phones, grep, plugins-off) still
   lies in a way that bites.

If triggered, build **cld's Option E**, which all of cdx/grk/gem's stored-shape
analyses are compatible with: sticky user-set `[w]` (Tasks type ON_HOLD), entered
only by explicit gestures (`x*` park when no live link remains; an unlink prompt
offering Waiting-or-Next; a walk answer), exited by any direct link (`[w] → [/]`,
reconcile confirming), with its own WAITING walk tier, cap, and a stale-wait step
to Next ("chase it") instead of WIP decay. **Phase 1 is mandatory regardless of
shape:** one shared Rust status classifier plus its JS twin, every allowlist
converted (Gmail `OPEN_STATUSES` first), and a guard test against new raw symbol
literals — worth filing as an independent hardening task even if `[w]` never ships.
New decision records must supersede the sticky-lanes rejected alternative and amend
the decay ladder; both records' reopen clauses already anticipate this.
[The proposed waiting-lane lifecycle diagram](#figure-proposed-waiting-lifecycle)
traces the three explicit entry gestures, the unlink prompt's Next branch, and both
exits: a direct link to `[/]` or a stale-wait step to Next.

<div id="figure-proposed-waiting-lifecycle">

```mermaid
---
title: "Proposed waiting lane: entry and exit"
accTitle: "Conditional stored waiting lane lifecycle"
accDescr: "Any of three explicit gestures may enter Waiting. An unlink prompt may instead choose Next. Any direct link returns Waiting to Started; a stale wait steps down to Next."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 18
    wrappingWidth: 170
---
flowchart TD
  PARK["`**Park close**<br/>No live link remains`"]
  UNLINK{{"`**Unlink: choose a lane**`"}}
  WALK["`**Walk answer**<br/>Choose Waiting`"]
  WAIT["`**Waiting [w]**<br/>Sticky user-set lane`"]
  STARTED["`**Started [/]**<br/>Directly linked`"]
  NEXT["`**Next [*]**<br/>Next-action lane`"]
  PARK -.->|"enter"| WAIT
  UNLINK -.->|"Waiting"| WAIT
  WALK -.->|"enter"| WAIT
  UNLINK -.->|"Next"| NEXT
  WAIT -.->|"any direct link"| STARTED
  WAIT -.->|"stale wait: chase it"| NEXT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class PARK,WALK focus
  class UNLINK decision
  class WAIT,STARTED,NEXT outcome
  class PARK,UNLINK,WALK,WAIT,STARTED,NEXT proposed
```

_Explicit gestures enter proposed Waiting; direct links resume Started, stale waits step to Next, and unlinking also offers Next._

</div>

## Requirement adjustments explicitly called out

| # | As written | Adjusted to | Why |
| --- | --- | --- | --- |
| A1 | "waitng for" | "Waiting" / "Parked"; fix the typo in any derived names | Typo; and the GTD term is reserved ([naming](#naming)). |
| A2 | New stored status | **No new checkbox in v1**; read-time WIP/Parked projection on `[/]` | Zero-bit theorem; decision precedent; 3-repo blast radius; reversibility. |
| A3 | "never WIP and inactive" as a stored rule | Holds at display time only; stored `[/]` stays sticky | Sticky lanes protect dropped work; midnight/hand-edit churn; mislabels my-move rows. |
| A4 | "never Waiting and active" | **Kept** — by construction in v1; link raises `[w] → [/]` in any future stored lane | Sound half; matches existing link-promotion shape. |
| A5 | "active task link in today's daily file" | Strictly the canonical Today set: open Pomodoros, off-clock counts, dedup by resolved identity, closed/struck links excluded | One Today definition (`decisions:today-is-read-from-the-ledger`). |
| A6 | *(unspecified)* snooze | Snoozed `[/]` is Later, never Parked | Planned-today work deliberately scheduled for later. |
| A7 | *(unspecified)* people-waits | Out of scope; existing holds | Volume ≈ 0; Gmail decision already rejected `[w]` there. |
| A8 | *(unspecified)* review/decay/caps | Unchanged in v1 | The daily walk is the working completion sweep (63% done). |
| A9 | *(implied)* one task | Split: v1 display epic now; classifier audit as hardening; stored `[w]` + SASE wake as a separate, trigger-gated epic | Keeps the daily-train release safe and each change reviewable. |

## Open questions for Bryan

1. Is the itch the **home-note checkbox** itself, or the **views**? v1 fixes views
   and area/project notes via marks; raw Markdown still says `[/]`. If the raw
   checkbox is the itch, that is [trigger 4](#escalation-path) and leads to `[w]`
   sooner.
2. Does "Parked" read right to you, or do you prefer keeping "Pending"? (The one
   word we recommend *against* is "Waiting" for the mixed lane.)
3. Confirm `^assigned-task-status` can close in favor of Work Log + tooltip, per
   your own 2026-10-27 note.
4. How soon do you want `bob task wait`/`wake` SASE automation? If "soon", it may
   justify going to the stored lane in one step rather than two.

## Provenance

**Date:** 2026-12-06 · **Lead consolidation** of five independent research reports
(cdx, cld, grk, mus, gem — siblings in this directory) plus the lead's own
verification against the vault, the review journal, the decision web, and bob-cli
source.

Inputs: the five sibling reports (read via `sase artifact read`); decisions read via
audited `sase memory read` (`task-lanes-are-sticky`, `task-status-is-derived`,
`gmail-reply-wait-is-a-tagged-hold`, `today-is-read-from-the-ledger`,
`task-decay-is-one-ladder`, plus the full roster). Lead verification
(\* [above](#verified-evidence)) on 2026-12-06 against: `~/bob/bob.md`,
`~/bob/done/bob_done.md`, `~/bob/.bob/stats/review/*.jsonl` (591 pending-tier
answers re-tallied), vault-wide Rotten Log grep (66 unique WIP keeps reclassified),
`~/.config/bob/config.yml`, `~/bob/dash_projects.md`, `~/bob/sase.md`, and bob-cli
`master` @ `ed67c2c4`: `src/native/gmail/sync/scan.rs:36`,
`src/native/freshness/state.rs:160`, `src/native/walks/mod.rs:176`,
`docs/capture.md:5943`, `docs/plan.md`, `docs/blocked-marks.md`. Residual limits:
the Next-lane census differs by one between reports (17 vs 18, not load-bearing),
and no interactive Obsidian usability test was run — the
[naming recommendation](#naming) is the lead's judgment call, flagged as such.
