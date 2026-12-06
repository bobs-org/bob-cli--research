# Project cancel takes its work: consolidated design for `bob#^fix-project-cancel`

> **Research query:** How should Bob fix project task cancellations so that canceling a
> project also cancels its child tasks at the same time (the `^fix-project-cancel` task in
> `~/bob/bob.md`), designed to be intuitive, reliable, and beautiful? Critique the plan —
> is it a good idea, and would a different approach be better? — call out any justified
> requirement adjustments, and end with a recommended solution.

![Project cancel takes its work infographic: today, canceling sase_blog_drafts sends 4 of its 35 open tasks back to Ready and leaves 31 Blocked; the proposal cancels the open subtree of residents and descendant sub-projects, gives every task a Cancel Log entry saying why, and restores untouched, date-matched cascade entries when the project reopens; the cascade fires once, applied immediately by the gesture with projects sync as the backstop](project_cancel_takes_its_work_infographic.png)

## Bottom line

**Build it — this is a bug fix, not a feature.** All five researchers independently
confirmed that canceling a `^prj` today does [the *opposite* of what it should](#what-happens-today):
recovery strips `#prj_is_blocked` and **unblocks** residents whose only reason was
the project, stamping `[unblocked::]` so dead work resurfaces as Ticklers in the next
morning review. For `sase_blog_drafts` that means 4 draft tasks flood Ready while the
other 31 sit Blocked forever on prerequisites inside a dead project. The vault shows
Bryan has hand-canceled every resident after every project cancel to date (8 canceled
projects, 0 open residents left in any of them).

**Recommended rule, in one sentence:**

> Canceling a project cancels its open work with it, and each task says so; reopening
> the project brings that work back as it was, unless you have since given the task
> your own reason.

The consolidated design (full detail in [the recommended design](#recommended-design)):

1. **[Scope](#membership):** every open `#task` in the project note plus every open descendant
   sub-project (`^prj` and residents, recursively via scalar `parent:` links). Closed
   tasks, requirements, `[root::]` attribution, transcluded targets, and external
   dependents are never cascade-canceled.
2. **[Write](#the-write):** per task, exactly `[-]` + `[cancelled:: date]` + one Bob-owned Cancel
   Log entry — `*STAMP* — 📁 project canceled · [[NOTE#^prj|NOTE]]`, with an optional
   `· was Next` / `· was In Progress` tail. One shared stamp per gesture. No new tag,
   field, or managed row kind.
3. **[Restore](#restore):** continuous and safe. A `[-]` task whose **newest** Cancel Log entry is
   Bob's untouched cascade entry naming an **open** `^prj` (and whose `[cancelled::]`
   date matches the entry stamp) is restored: entry removed, empty header removed,
   `[cancelled::]` removed, recorded lane (else Ready) back, Blocked re-derived in the
   same pass, **no `[unblocked::]` writes**. Nothing is left behind.
4. **[Who writes](#who-writes-what):** the cancel and reopen *gestures* apply it immediately in one
   transaction (and pre-write frontmatter `status:`); **`bob projects sync`** is the
   backstop on the `^prj` ↔ `status:` lifecycle edge, with `bob task reconcile`
   re-deriving Blocked and consuming links right after it in the same `bob tick`.
5. **[Semantics](#forward-semantics):** the forward cascade **fires once** on the cancel edge (the house
   cancel-label rule CL1); restore is a continuous invariant on unambiguous machine
   state. A child you rescue by hand stays open.
6. **Why is visible three times:** the reason-stage preview ("takes 35 open tasks with
   it · reopen restores them"), the completion notice, and each task's own entry.

This is a [`!` contract break](#requirement-adjustments): `docs/projects.md:1317` currently promises "Open
residents stay open" for cancel, and this change inverts that documented behavior.

## The request, verified

`~/bob/bob.md` `^fix-project-cancel` (currently Next, `[*]`, blocks
`sase_blog_drafts#^prj`):

> Fix project cancellations so all child tasks are marked as canceled at the same time!
> - Cancel `[[sase_blog_drafts#^prj]]` to verify this change!
> - These task cancellations should be auto-reversed (by `bob task reconcile`?) if the
>   `^prj` task is re-opened! They should not leave a cancel log bullet behind in this
>   case.
> - We should make it very clear to the user why each child task was canceled (because
>   its project was canceled)!

The reversal and explanation bullets make this substantially more than a bulk status
edit: reopening must be a durable product behavior that survives restarts, other
machines, and hand edits — not an undo stack.

## What happens today

All five reports agree; lead re-verified.

- **The contract is explicit.** `docs/projects.md:1317`: cancel of `^prj` maps to
  `status: canceled`; "Open residents stay open; recovery unblocks residents that were
  blocked only by the project, with no successor offers." The same sentence exists for
  complete (`:1323`) — correct there, wrong for cancel.
- **The mechanism:** `src/native/task_cancel/recovery.rs` seeds `cancelled_projects`
  and `src/native/task_complete/successors.rs` emits
  `VerdictKind::Recover("cancelled_project")`, reusing the *Done* recovery path
  verbatim. Done-recovery frees work; cancel should end it. Tests
  `cancelled_project_without_id_recovers_only_eligible_residents` and
  `cancelling_a_project_does_not_reconcile_its_descendant_tree`
  (`src/native/task_cancel/tests.rs:834,883`) lock in today's behavior, and the
  plugin cycler (`088-project-blocking.js`) and all cancel previews ("· its N open
  tasks stay open") encode the same assumption.
- **Concrete harm on the named example.** `sase_blog_drafts.md` has a Blocked `^prj`
  (4 prerequisites, including this very fix) and 35 open residents, all
  `[?] #prj_is_blocked`. Canceling today: the 4 residents with no own Depends-On
  recover to Ready + `[unblocked::]` and land as Ticklers in tomorrow's walk; the
  31 wave-chained ones stay `[?]` forever, blocked on open residents of a dead
  project. `bob plan` already lints this orphan state
  (`note_ready_in_terminal_project`, `docs/plan.md:132`) because it already happens.
- **Bryan's manual workaround is the spec.** Every one of the vault's 8 canceled
  projects had its residents hand-canceled, usually same-day; a few residents got
  their *own* reasons first (e.g. `sase_back_policy#^read`: "Too old at this point.").
  The design must automate the bulk sweep while preserving those individual verdicts.
- **Scale:** 104 project notes (44 active), trees up to 3 levels deep
  (`sase_blog` → `sase_pre_blog` → …), largest actives at 85 (`bob`) and 84 (`sase`)
  open residents with 4 and 23 open subprojects. Blast-radius preview is not optional.

[The today-versus-proposed diagram](#figure-today-proposed) contrasts today's split of the `sase_blog_drafts` residents — 4 recovered to Ready, 31 left Blocked — with the proposal canceling both groups together.

<div id="figure-today-proposed">

```mermaid
---
title: "What happens to the 35 draft tasks?"
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 18
    wrappingWidth: 160
---
flowchart TD
  subgraph PROPOSAL["Proposed behavior"]
    PC["`**Cancel project**<br/>sase_blog_drafts`"]
    ALL["`**35 residents**<br/>Canceled together`"]
    PC -.->|"Both groups included"| ALL
  end
  subgraph TODAY["Today — research snapshot"]
    TC["`**Cancel project**<br/>sase_blog_drafts`"]
    FOUR["`**4 residents**<br/>Ready; next-day Ticklers`"]
    REST["`**31 residents**<br/>Remain Blocked`"]
    TC -->|"No own dependencies"| FOUR
    TC -->|"Wave-chained dependencies"| REST
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class TC,PC focus
  class FOUR,REST risk
  class ALL outcome
  class PC,ALL proposed
  style TODAY fill:none,stroke:#C0392B
  style PROPOSAL fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_In the research snapshot, cancel frees four drafts and strands 31; the proposal cancels all 35 residents together._

</div>

## Recommended design

### Membership

A task cancels with project **P** when, at the moment P's `^prj` becomes `[-]`, it is:

- an **open** `#task` (`[ ]`, `[*]`, `[/]`, `[?]`) resident in P's note at any nesting
  depth, excluding the `^prj` line itself (hidden `#hide` rows and rows with their own
  `dependsOn`/future `scheduled` included — cancel overrides blocking; the fields stay
  on the line so restore is faithful); **or**
- the open `^prj` of a descendant project of P (scalar `parent:` resolution), or an
  open resident of such a descendant, recursively.

Never cascade-canceled: already-closed rows (`[x]`, `[-]` — their verdicts stand),
requirement checkboxes (moot with their owner,
`decisions:task-reqs-are-met-with-their-task`), note bullets and drawers, transcluded
targets (only the wrapper line is a resident), Event Tasks, tasks elsewhere with
`[root:: P]` (reporting-only), and **external dependents** — a task in another note
that depended on a cascade target recovers (unblocks) exactly as any cancel recovers
dependents today, with no successor offers, and its `dependsOn` bytes stay so a later
restore re-blocks it.

### The write

Per canceled task, and nothing else: checkbox → `[-]`; `[cancelled:: date]` upserted
before the trailing `^id` (existing writer semantics); one Cancel Log entry created or
prepended under the existing placement rules. Plus two existing side effects: strip
`#prj_is_blocked` (false once nothing is open; restore re-derives it) and prune the
task's live links from today's open Pomodoros — preserving authored child notes and
recorded closed-session time (`decisions:consumption-keeps-notes-and-recorded-time`;
cdx and gem both flag `task_status_hooks/structure.rs:211–241` for a
preservation fix here).

Entry grammar (Bob-owned, exact; `📁` leads no other log entry in the vault today):

```text
*STAMP* — 📁 project canceled · [[NOTE#^prj|NOTE]]                  (a resident)
*STAMP* — 📁 parent project canceled · [[PARENT#^prj|PARENT]]       (a sub-project's ^prj)
… optionally followed by  · was Next   or   · was In Progress
```

`NOTE` must resolve to the task's own note (residents) or its note's parent project
(a sub-`^prj`); a hand-moved task whose entry disagrees is no longer pristine and is
left alone. One gesture shares one stamp across all its entries
(`decisions:task-log-entries-are-stamped-at-write`). The human reason lives once, on
the `^prj`'s own Cancel Log, one click away through every child's entry link. The
entry text becomes a machine contract: rewording it later needs a migration that
tolerates the old shape.

### Restore

> A `[-]` task is restored when its newest Cancel Log entry is an untouched cascade
> entry whose link resolves to an **open** `^prj` and whose `[cancelled::]` date
> equals the entry's stamp date.

Restore removes the entry (and the `❌ CANCEL LOG` header if now empty), removes
`[cancelled::]`, sets the recorded lane (else Ready), and re-derives Blocked —
re-adding `#prj_is_blocked` when the reopened project is itself still blocked — in
the same write, with **no `[unblocked::]` stamps** (no Tickler flood; gem's census
shows why this matters at 35–85 tasks). `[fresh::]`, `[keeps::]`, and all other
fields stay put, so long-stale restored tasks correctly resurface as ROTTEN in review
— reopening is a fresh commitment. Trees restore top-down in one pass: reopening P
restores each sub-`^prj` naming P, which is then open, so its residents qualify in
the same pass; reopening only a sub-project restores only its own subtree.
Properties: exact round trip (cancel → reopen is byte-identical apart from re-derived
blocking; removed Pomodoro links are not rebuilt — restoration never replans your
day, cdx); your words win; Done is not open (a canceled `^prj` later flipped to `[x]`
restores nothing); idempotent (second cancel or second restore plans nothing); and
pre-existing log history on a task that had been canceled and reopened before is
preserved — only the cascade's own entry is ever removed (mus). [The owner-chain diagram](#figure-owner-chain) shows why trees restore top-down: each pristine, date-matched entry names its immediate owner, so an independently canceled sub-project and its residents stay closed.

<div id="figure-owner-chain">

```mermaid
---
title: "Proposed: why does only the cascade branch reopen?"
config:
  flowchart:
    rankSpacing: 28
    nodeSpacing: 28
    wrappingWidth: 200
---
flowchart TD
  ROOT["`**Reopened ancestor**<br/>Its project task is open`"]
  CHILD["`**Cascade-owned sub-project**<br/>Restores first`"]
  RES["`**Eligible residents**<br/>Restore once their owner opens`"]
  CLOSED["`**Independently canceled sub-project**<br/>Stays closed`"]
  KEPT["`**Canceled residents**<br/>Stay canceled`"]
  ROOT -.->|"Pristine, date-matched entry<br/>names ancestor: restore"| CHILD
  CHILD -.->|"Pristine, date-matched entries<br/>name sub-project: restore"| RES
  ROOT -.->|"Own cancellation:<br/>leave closed"| CLOSED
  CLOSED -.->|"Owner closed:<br/>do not restore"| KEPT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class ROOT focus
  class CHILD,RES outcome
  class CLOSED,KEPT muted
  class ROOT,CHILD,RES,CLOSED,KEPT proposed
```

_Restoration follows immediate project ownership top-down; independently canceled branches remain closed._

</div>

### Who writes what

| Path | Cascade | Restore |
| --- | --- | --- |
| Task Card `x` on `^prj` (single, counted, Task Link sessions); decay Drop; picker ⊘ | immediate, same transaction (+ `status:` pre-write); descendant notes via preimage-checked vault writes | — |
| Alt+[ cycle into Cancelled | immediate | — |
| Alt+] out of Cancelled; Ctrl+Z | — | immediate (same-note via editor undo; descendant notes via backstop) |
| Cancel labels: relation writer, `bob capture ~`, `bob task relate` | immediate via the shared cancel chokepoint (`plan_task_cancel` / `planTaskCancelBatch`) | — |
| Hand edit, Tasks checkbox, mobile, older builds | `bob projects sync` on the status edge (≤ 15 min) | `bob projects sync`, every run |

One pure Rust planner (`src/native/project_cancel/`, beside `task_cancel/`) is the
authority; a JS twin in bob-plugins is kept in lock-step by shared vectors
(`tests/fixtures/project_cancel/vectors.json`), the same discipline as
`task_cancel/vectors.json`. Mac Capture renders bob's dry-run preview and counts; no
client-side graph logic (`decisions:mac-capture-is-a-thin-client`).

### The lifecycle in one picture

```mermaid
---
title: "Which canceled tasks come back when the project reopens?"
accTitle: "Project cancel cascade lifecycle of one resident task"
accDescr: "An open resident becomes canceled-with-project when its project is canceled and returns when the project reopens; a task you cancel yourself, or whose cascade entry you edit, stays canceled."
---
stateDiagram-v2
  direction TB
  state "Open resident<br/>Ready, Next, In Progress, or Blocked" as OPEN
  state "Canceled with its project<br/>Bob's untouched cascade entry on top" as WITH
  state "Canceled by you<br/>your own reason, or the entry edited" as OWN
  OPEN --> WITH: project canceled<br/>(the gesture, or projects sync on the edge)
  WITH --> OPEN: project open again<br/>(the gesture, or any projects sync run)
  OPEN --> OWN: you cancel it yourself
  WITH --> OWN: you edit or add a Cancel Log entry
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class OPEN focus
  class WITH outcome
  class OWN muted
```

*Only a task Bob canceled with its project, whose entry you have not touched, returns
when the project reopens; anything you canceled or annotated yourself stays
canceled.* (Carried from the `__cld` report; re-rendered with mermaid-cli 12.0.0
under the Highlights PDF config: 568.8 × 758 px, fit 100%.)

### Interaction: quiet, explicit, proportional

**Before** — the existing Task Card reason stage is the review point (no second
generic modal, cdx/NN-g "visible exit + undo"):

```text
Project → Cancelled · takes 35 open tasks with it · reopen restores them · asks why
Project → Cancelled · takes 35 open tasks · 2 In Progress · reopen restores them · asks why
Project → Cancelled · takes 41 tasks across 2 sub-projects — ↵ again to confirm
```

In Progress / Next counts are always called out (those are commitments). The
second-↵ arms when the cascade crosses into sub-project notes (not reachable by this
editor's Ctrl+Z) or exceeds a size threshold (~15 open tasks, gem), so `bob.md`'s 85
tasks can never go on a reflex keypress. Amber caveats appear only when applicable:
open Gmail tasks (the existing `confirmMailCloseForPlugin` runs before writing —
`bob gmail sync` archives threads whose linking tasks all close), and `#ref` tasks
that will map to `status: abandoned` on the next ref scan. Counts come from the
authoritative plan, never recomputed in the UI.

**During** — the notice:

```text
⊘ Cancelled sase_blog_drafts · 35 tasks with it · Alt+] on ^prj restores them
↺ Reopened sase_blog_drafts · 35 tasks restored · 31 still Blocked
```

**After** — every task carries its own entry, readable out of context; the note's
status chips flip to `🟢 36 done/canceled`; the `^prj` Cancel Log holds the one
human-authored why. Under the anatomy marks the 35 entries render as one quiet column
of the same dimmed sentence. Optional phase-3 polish: group cascaded cancels under
their project in the period brief's *Dropped* list and count them separately in Stats
(`dropped_with_project`).

### Edge cases (merged matrix)

| Case | Behavior |
| --- | --- |
| `^prj` is `[?]` (own deps/date), like `sase_blog_drafts` today | Cascades normally; nothing recovers into Ready |
| Already `[x]` / hand-`[-]` rows (incl. pre-cancel individual verdicts) | Untouched on cancel; untouched on restore |
| External dependent of `^prj` or of a resident (`sase_blog#^v1-draft`) | Recovers (unblocks) as today, no offers; re-blocks on restore via surviving `dependsOn` |
| Nested `#task` under a resident | A resident in its own right: own entry |
| Transclusion wrapper | Wrapper cancels; embedded task untouched |
| Recurring resident | Canceled in place, no next occurrence; restored as the same occurrence |
| Gmail-wired resident | One Mail Close Card for the whole cascade; `n` aborts the gesture; `gmail/sync/reopen_plan.rs` must not resurrect a cascade-canceled task while its `^prj` stays canceled (gem) |
| In Progress / live Pomodoro links | `· was In Progress` tail; today's link pruned with authored notes preserved; lane returns on restore, the link does not |
| Hand-rescue of one child while project canceled | Respected (fires once); managed reopen also removes the cascade entry; lint nags to move it out |
| Cancel → reopen → cancel again | Second cascade sweeps whatever is open; older history stays |
| Canceled `^prj` flipped to `[x]` | No restore; residents stay canceled |
| Hand re-cancel (no reason) after a hand-rescue, then project reopens | Stays canceled — the `[cancelled::]` date ≠ stale entry stamp (lead refinement, [Marker](#marker)) |
| Task moved out of / into a canceled project | Move out: ordinary move, entry travels as history (no longer pristine once the note disagrees); move in: refused, as capture already refuses terminal routes |
| Duplicate `^prj`, parent cycle, depth > 16 in the affected component | Managed gesture refuses with an actionable message; never a truncated "success" (cdx) |
| Merge of an open `^prj` with open residents | Out of scope: refuse ("cancel the project first") or compose through the planner — must not keep today's unblock (grk) |
| Nightly archive after a late hand reopen | Archive skips rows with a pristine cascade entry (grk); while canceled, the finished-project skip already holds the whole note |

## Requirement adjustments

Explicitly called out:

| # | Original | Adjusted | Why |
| --- | --- | --- | --- |
| R1 | "all child tasks" | Open residents **plus descendant sub-projects** (their `^prj` and residents, recursively); closed rows, reqs, `[root::]`, transclusion targets, external dependents excluded | The blocking cascade's tree; a canceled parent with live children is the same bug one level down (4 of 5 reports) |
| R2 | auto-reverse "by `bob task reconcile`?" | **Reopen gesture immediately; `bob projects sync` as the [backstop](#backstop)**; reconcile follows in the same tick re-deriving Blocked | Sync owns the `^prj` ↔ `status:` edge and its frontmatter is the durable edge memory; reconcile cannot see the edge after sync flips it (verified tick order) |
| R3 | "should not leave a cancel log bullet behind" | Kept, **for untouched cascade entries only**, with the stamp-date guard; your own or edited entries survive, and pre-existing log history is never deleted | Your words win (gcal precedent, verified); prevents erasing a real decision |
| R4 | *(implicit)* | Restore preserves Next / In Progress via the `· was …` tail | `task-lanes-are-sticky`: only release lowers a lane; blocked-recovery precedent does not apply to live lanes ([recurring residents and lanes](#recurring-residents-and-lanes)) |
| R5 | "very clear why" | Clear at three moments: reason-stage preview (with In Progress and sub-project counts), notice, per-task entry; optional grouped *Dropped* rows later | Clarity before the act prevents surprise; the entry explains it forever after, on every surface |
| R6 | *(implicit)* | Forward cascade **fires once**; a hand-rescued child stays open | House cancel rule CL1 (verified); no fights with the user |
| R7 | *(not asked)* | Completing a project (`[x]`) does **not** cascade — unchanged | Done asserts work happened; auto-closing leftovers would falsify history (all 5). A "cancel leftovers as moot?" offer on Done close is a possible follow-up |
| R8 | "Cancel `sase_blog_drafts` to verify" | Fixture first, live last: build on a scratch project with the same topology, run the suites, then perform the live cancel as the [**acceptance test**](#acceptance-verification) after the writers land | The live note is 36 task lines of real state with no restore path until the feature exists (mus; grk concurs) |
| R9 | *(process)* | Mark the release `!` and write a new decision record (e.g. `project-cancel-takes-its-work`); split PDT4 into done/canceled halves in `docs/task-dependencies.md` | `docs/projects.md:1317` documents the opposite behavior today; inverting a documented contract is a break (grk; overrides cld's additive-only reading). Decisions are immutable — new record, not an edit |

## The five contested design forks and how each resolves

The reports agree on the goal and on most exclusions, but split on five real forks.
Votes and resolutions:

| Fork | cdx | cld | grk | mus | gem | **Resolution** |
| --- | --- | --- | --- | --- | --- | --- |
| Per-child marker | new managed provenance row | Cancel Log entry | `#prj_is_canceled` tag + rendered kicker | Cancel Log entry | `#prj_is_canceled` tag + pill/tooltip | **Cancel Log entry** |
| Sub-project cascade | yes | yes | yes | no (same-note only) | yes | **yes, recursive** |
| Forward semantics | state + explicit "keep cancelled" | event (fires once) | state (reconcile heals) | event + reconcile healer | state (reconcile enforces) | **event (fires once)** |
| Backstop owner | reconcile (shared planner) | `bob projects sync` | reconcile | reconcile | reconcile keyed on `^prj` line | **`bob projects sync`** |
| Recurring residents | refuse if unsupported | cancel in place | skip + warn | skip + warn | cancel in place | **cancel in place** |
| Lane round trip | saved status restored | `· was Next` tail | derived rank only | derived rank (flagged) | derived rank only | **tail; lanes survive** |

### Marker

**The Cancel Log entry *is* the provenance** (cld, mus — over tag and managed row).

The tag camp (grk, gem) proposes `#prj_is_canceled` as an exact twin of
`#prj_is_blocked`: atomic detection, no log-deletion semantics, reuse of the chevron
visual grammar. The strongest objections to the log-entry marker were (a) "logs are
append-only person history; deleting them is an exception" and (b) text-match
fragility.

Lead verification settles both. (a) is factually weakened in-house:
`src/native/gcal/lifecycle.rs` already recognizes Bob-owned Cancel Log entries by
exact shape (`is_bob_cancel_entry`) and **treats all-Bob cancel logs as removable
machine content** (`bob_cancel_log_exclusion` → `departed_row_removable`), while
keeping any hand-touched entry sacrosanct (`bob_cancelled_with_hand_entry_is_kept`).
Bob-authored entries are Bob's to remove; person-authored ones are history. (b) is a
feature, not a bug: an edited entry means *you* took ownership, and the task correctly
stays canceled on reopen ("your words win", the gcal precedent).

What tips it decisively:

- **Requirement 3 is satisfied in plain text everywhere.** "📁 project canceled ·
  sase_blog_drafts" is readable in raw Markdown, mobile, plugins-off, grep, Dataview,
  Tasks queries, and `done/` — with zero rendering support. The tag needs a plugin
  kicker/pill to say why, and in a sub-project note the bare tag cannot name *which*
  ancestor project caused the cancel; the entry's link can.
- **Requirement 2's wording presumes log bullets exist** ("should not leave a cancel
  log bullet behind *in this case*") — the ask is clean reversal of a normal-looking
  cancel, which is exactly what entry-removal delivers.
- **The lane tail is free** ([recurring residents and lanes](#recurring-residents-and-lanes)), where the tag would need a new field.
- **No new machine token.** Every reader, twin, CSS rule, and anatomy classifier
  would have to learn `#prj_is_canceled`; the Cancel Log row kind already exists
  (`decisions:task-block-anatomy` registry unchanged).

cdx's managed provenance row (`⊘ PROJECT CANCELED:` + versioned grammar) is the most
powerful option and the right call *if* byte-exact round trips of every datum were
required — but it is a concrete addition to a deliberately closed anatomy registry
(classifier, vectors, glyph, structural-writer support) for information the entry
grammar carries at a fraction of the cost. Rejected as over-engineered for v1; its
state-transition table and failure-mode analysis are adopted into [Requirement adjustments](#requirement-adjustments) and the
[Implementation sketch](#implementation-sketch).

**Lead refinement (new):** the pristine check must also require the row's
`[cancelled::]` date to equal the entry's stamp date. This closes a hole all five
reports missed: cancel project → hand-rescue a child → later hand-cancel it *without
a reason* → the stale pristine cascade entry is still newest, and a project reopen
would wrongly resurrect a task you canceled yourself. With the date guard, the
re-cancel's fresh `[cancelled::]` date disagrees with the old stamp and the task
stays yours.

### Sub-project scope

**Residents plus descendant sub-projects** (4 of 5 — over same-note only).

mus's same-note-only scope leaves the identical contradiction one level down: a
canceled `sase_pre_blog` with a live `sase_better_plans` underneath. Blocking already
walks the scalar `parent:` tree (`decisions:subprojects-inherit-project-blocking`);
cancel follows the same resolved-parent rule, bounded and cycle-checked. Boundaries
all reports agree on: already-Done and independently-canceled sub-projects are never
touched or claimed (so reopening an ancestor never resurrects a branch you dropped
separately — the immediate-owner entry naming composes this for free, since each
entry names the `^prj` of its own note, and a closed owner restores nothing).
Ambiguous ownership — duplicate `^prj`, unresolved parent, depth overflow — must
produce a refusal for the managed gesture, never a silently truncated cascade (cdx).

### Forward semantics

**The cascade fires once** (cld — over continuous enforcement).

This is the deepest fork. grk and gem make "canceled project ⇒ no open residents" a
reconcile-enforced state, mirroring `#prj_is_blocked`; cld makes the cascade an event.
The house has already ruled on exactly this question for cancels — verified at
`docs/task-relations.md:1287,1619,2485`:

> It **fires once, at commit.** It is never a state that reconcile enforces. A
> reopened source stays open.

Blocking is a *derived fact* and is rightly enforced; a cancel is a *decision*.
Continuous enforcement fights the one legitimate escape hatch — rescuing a single
task inside a canceled project — by re-canceling it within 15 minutes of a hand
reopen. Under fires-once, the rescue is respected, the existing
`note_ready_in_terminal_project` lint nags until the task is moved out
(Ctrl+Shift+M), capture already refuses terminal projects as routes
(`docs/capture.md:2203–2244`), and a task hand-*added* to a canceled note is never
destructively auto-canceled. The **restore** side is safely continuous because the
pristine entry is unambiguous machine state — the asymmetry is intentional: cancel is
a decision, "canceled-with-an-open-project" is a contradiction the machine owns.

A managed reopen (Alt+]) of a cascade-canceled child while the project stays canceled
is allowed and also removes Bob's cascade entry (it is Bob's own residue), with a
nudge: `Reopened inside a canceled project · move it out (Ctrl+Shift+M) or reopen
[[note#^prj]]`. (grk/gem would refuse this gesture outright, mirroring blocked
residents — noted as an [open question for Bryan](#open-questions-for-bryan).)

### Backstop

**`bob projects sync`, not `bob task reconcile`** (cld — adjusting the task's own guess).

Event semantics need durable *edge memory*, and sync already has it:
`PrjTask::target_status` (`src/native/projects/model.rs:274`, verified) compares the
`^prj` checkbox with frontmatter `status:` and emits transitions with reasons
"`^prj task canceled`" / "`^prj task opened`". Frontmatter `status` is in effect
Bob's memory of the last lifecycle state it acted on, so sync cascades exactly on the
non-canceled → canceled edge and runs the restore invariant on every pass. The tick
order (verified in `src/native/tick/catalog.rs`: … → `projects` → `tasks` → `tidy`)
means reconcile runs immediately after and re-derives Blocked, consumes Pomodoro
links to newly canceled tasks, and recovers external dependents in the same tick.
Reconcile could not own the edge: by the time it runs, sync has already flipped
`status:`. gem's correct warning — that gating cascade on frontmatter would hide
raw/mobile cancels from reconcile — is moot once sync owns the cascade, because the
frontmatter lag *is* the edge detector. To close the race, the gestures pre-write
`status: canceled` / `status: wip` in the same transaction, exactly as close gestures
already pre-apply sync's `#hide` result. [The sync edge-memory diagram](#figure-edge-memory) traces one sync pass comparing the `^prj` checkbox with frontmatter `status:`: only a new cancel edge cascades, and both branches then check the restore invariant.

<div id="figure-edge-memory">

```mermaid
---
title: "Proposed: how does sync cascade only once?"
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 20
    wrappingWidth: 210
---
flowchart TD
  READ["`**Projects sync**<br/>Compare checkbox and frontmatter status`"]
  EDGE{{"`**New cancel edge?**`"}}
  CANCEL["`**Cascade open work**<br/>Set status to canceled`"]
  SKIP["`**No forward sweep**<br/>Rescued children stay open`"]
  RESTORE["`**Restore eligible tasks**<br/>Check on every sync run`"]
  READ -.->|"Detect transition"| EDGE
  EDGE -.->|"Checkbox canceled;<br/>status was not canceled"| CANCEL
  EDGE -.->|"No new cancel edge"| SKIP
  CANCEL -.->|"Then"| RESTORE
  SKIP -.->|"Then"| RESTORE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class READ,CANCEL,SKIP focus
  class EDGE decision
  class RESTORE outcome
  class READ,EDGE,CANCEL,SKIP,RESTORE proposed
```

_Sync cascades only on a new cancellation edge; either branch still checks for eligible restoration._

</div>

One archive guard survives from grk: `bob task archive` must skip any row whose
newest Cancel Log entry is a pristine cascade entry, so a late-night hand reopen of
`^prj` can never let nightly archive sweep still-`[-]` children into `done/` before
the next sync restores them. (While the project stays canceled, the existing
finished-project skip — `project_is_finished`, `src/native/projects/scan.rs:28` —
already keeps the whole note in place, which removes the hardest reliability problem:
restore never reaches into `done/`.)

### Recurring residents and lanes

**Recurring: cancel in place, no next occurrence** (cld, gem — over skip-and-warn).
Single-task cancel refuses recurring rows because canceling one occurrence is
ambiguous; canceling the project is not — the series dies with it. Skipping would
recreate the orphan bug (open work inside a canceled project). Restore brings back
the same occurrence. (Vault currently has 0 recurring tasks in active projects, so
stakes are low either way.)

**Lanes: preserved via the entry tail** (cld, cdx — over derived-rank-only). The
derived-rank camp cites blocked recovery, but lead verification shows the cases
differ: a task entering Blocked already loses its lane, and
`docs/task-status-hooks.md:690` says no hidden previous-status field is stored — so
blocked recovery to derived rank drops nothing that was still held. Cascade-cancel
takes a *live* Next/In Progress lane; a round trip returning it to Ready would be
automation lowering a lane, exactly what `decisions:task-lanes-are-sticky` forbids
("only release lowers Next or Pending to Ready"). The `· was In Progress` tail is
visible history, not hidden lineage, so it does not reintroduce what sticky-lanes
rejected. Ready and Blocked are not recorded: Ready is the default, Blocked is
re-derived.

## Implementation sketch

**Phase 0 — contract.** New decision record via `/sase_memory_write`; update
`docs/projects.md` § Cancelling a task (replace "Open residents stay open" on the
cancel side only), `docs/task-status-hooks.md`, `docs/task-dependencies.md` (PDT4
split), `docs/task-relations.md` §17 copy, `docs/task-archive.md`,
`docs/task-anatomy.md` (recognized entry shape). Shared vectors: cancel, restore,
edited entry, stamp-date guard, lane tails, sub-project tree, wrapper, recurring,
hand-moved task, idempotency.

**Phase 1 — bob-cli (authority + backstop).**
`src/native/project_cancel/{plan,entry,restore}.rs` as pure planners over note
snapshots; wire into `bob projects sync` (cancel edge → cascade; every run → restore)
inside its existing per-note postimage and commit, with additive JSON events
(`cascade_canceled` / `cascade_restored` with counts and paths) and a cascade block
in `bob capture --dry-run` for the Mac preview; wire into the Rust cancel chokepoint
(`task_cancel::plan_task_cancel`) so capture cancel labels, `bob task relate`, and
offer verdicts cascade in the same all-or-nothing guarded write; retire
`VerdictKind::Recover("cancelled_project")` for residents (keep it for external
dependents); flip the two locked-in tests; add the archive pristine-entry skip and
the gmail reopen guard. Preflight the full scope (including unchanged parent notes),
replan on drift, and never report success before the complete planned state is
installed — the staged writer reports partial application honestly rather than
advertising cross-file atomicity it does not have (cdx).

**Phase 2 — bob-plugins (immediacy + copy).** JS twin + vectors. Task Card `x`:
reason-stage preview, same-transaction cascade + `status:` pre-write, descendant
notes via the subtree writer, notice. Cycler: Alt+[ into Cancelled cascades; Alt+]
out of Cancelled restores (replacing `planProjectResidentRecoveryEdits` on the cancel
path); fix the local-fallback bug gem found (`050-picker-and-links.js` fails to strip
`[cancelled::]` on reopen). Then the remaining chokepoint callers (relation writer,
decay Drop, picker ⊘) and `bob plugins sync`.

**Phase 3 — polish.** Period-brief/Stats grouping; Mac preview copy from the dry-run
block.

Phase 1 alone fixes the bug for every writer within one tick; Phase 2 delivers "at
the same time".

## Acceptance verification

Verification on `sase_blog_drafts` (acceptance, after the writers land):

1. Task Card `x` on `^prj` → stage reads "takes 35 open tasks with it · reopen
   restores them".
2. After ↵: 36 `[-]` lines sharing one stamp; 35 cascade entries; no
   `#prj_is_blocked`; **no `[unblocked::]` writes**; `status: canceled`;
   `sase_blog#^v1-draft` recovers; tomorrow's walk has no drafts Ticklers.
3. Ctrl+Z → byte-identical pre-cancel note.
4. Cancel again, Alt+] on `^prj` → all 35 restored with no log residue; 31 re-Blocked
   by the wave chain; the 4 heads return `[?] #prj_is_blocked` while the `^prj`'s own
   prerequisites remain open, else Ready.
5. Hand-edit `[-]` on `^prj`, run `bob tick` → same result as step 2 via sync.
6. Prepend a reason to one cascaded task, reopen `^prj` → that task stays canceled.
7. `bob task reconcile --dry-run` and a second sync run report nothing (idempotent).

Do not hard-code the count 35: it is an observation at research time, not a constant.

## Open questions for Bryan

1. **Rescue gesture:** allow Alt+] on a cascade-canceled child (recommended,
   fires-once spirit, with the move-out nudge) — or refuse it like a blocked
   resident, as grk/gem prefer?
2. **Entry wording:** `📁 project canceled · [[X#^prj|X]]` is the pick; alternatives:
   `📁 canceled with [[X#^prj|X]]`, or no emoji.
3. **Lane tails:** OK to show `· was In Progress` in the entry, or restore to Ready
   and accept the lane drop?
4. **Done-with-leftovers offer (R7):** file as a follow-up, or drop?

## Costs and what would reopen this

**Costs.** One more Rust/JS twin pair held together by vectors. `bob projects sync`
becomes a checkbox writer (today: schedules, `#hide`, frontmatter), shifting a
documented boundary. The entry text is a machine contract. A gesture cancel and a
later restore differ from the pre-cancel state by today's pruned Pomodoro links —
documented, and true of any cancel. Canceling a mega-project writes up to ~2 log
lines per task across multiple files; accepted as the durable record of a big
decision (the tag option trades this churn for a new vault-wide machine token —
reopen the marker choice if note bloat proves worse than expected in practice).

**Reopen when:** Bryan wants per-task triage at cancel time (keep/move/cancel each
resident); rescue-in-place proves common enough that fires-once feels wrong; projects
gain multiple parents; or Done projects need a leftovers sweep (R7).

## About this report

*Consolidated from five independent research reports (`__cdx`, `__cld`, `__grk`,
`__mus`, `__gem`, in this directory) plus the lead's own source verification ·
2026-12-06. Code claims re-verified against bob-cli `14d02c19` in this workspace.*

*Report provenance: `__cdx` (reversible inherited state, invariants, failure modes),
`__cld` (Cancel Log marker, projects-sync backstop, fires-once, vault archaeology),
`__grk` (tag alternative, archive window, PDT4 split, `!` call), `__mus` (same-note
conservatism, fixture-first verification, log-history preservation), `__gem`
(`#prj_is_blocked` twin architecture, vault census, blast-radius guards, Gmail/ref
edge cases, cycler fallback bug). Lead verification this turn: CL1 at
`docs/task-relations.md:1287,1619,2485`; gcal Bob-entry recognition and removability
in `src/native/gcal/lifecycle.rs`; lane-recovery rules at
`docs/task-status-hooks.md:682–692`; tick order in `src/native/tick/catalog.rs`; sync
edge model at `src/native/projects/model.rs:274`; docs contract at
`docs/projects.md:1317,1323`; locked-in tests at `src/native/task_cancel/tests.rs:834,883`;
archive skip at `src/native/projects/scan.rs:28`; lint at `docs/plan.md:132`; capture
route refusal at `docs/capture.md:2203–2244`; the live task block in `~/bob/bob.md`.*
