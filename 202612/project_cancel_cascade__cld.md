# Project cancel cascade: when a project is canceled, its open work goes with it

*Research for `bob#^fix-project-cancel` · researcher `cld` · 2026-12-06*

## TL;DR

**Yes, build it.** Today, canceling a `^prj` does more than nothing: the recovery
path *unblocks* residents whose only reason was the project and stamps
`[unblocked::]` on them, so canceled work comes back as **Ticklers in the next
morning review**. The vault also shows Bryan cancelling every resident by hand after
every project cancel. The fix should be small, exact, and reversible.

**Recommended rule, in one sentence:**

> Canceling a project cancels its open work with it, and each task says so; reopening
> the project brings that work back as it was, unless you have since given the task
> your own reason.

The recommended design:

1. **Scope.** Every open `#task` in the project note (the `^prj` excluded), plus
   every open descendant sub-project: its `^prj` and its residents, applied
   recursively. Closed tasks are never touched.
2. **The write is minimal and fully reversible.** Each task changes in exactly three
   places: the checkbox goes to `[-]`, `[cancelled:: date]` is added, and one Cancel
   Log entry is written, such as
   `*2026-12-08 09:14* — 📁 project canceled · [[sase_blog_drafts#^prj|sase_blog_drafts]]`.
   The only extras are a `· was Next` / `· was In Progress` tail when the task held a
   sticky lane, and removal of the now-false `#prj_is_blocked` tag. **No new tag, no
   new field, and no new managed row kind.**
3. **The Cancel Log entry is the marker.** A canceled task whose newest Cancel Log
   entry is Bob's untouched cascade entry belongs to the cascade. Every other canceled
   task is yours. This follows the gcal precedent (`is_bob_cancel_entry`).
4. **Restore is continuous and safe.** A task carrying an untouched cascade entry that
   names an open `^prj` is restored. The restore removes the entry, removes the
   header if it is now empty, removes `[cancelled::]`, and returns the task to its
   recorded lane (otherwise Ready), with Blocked re-derived. Nothing is left behind.
5. **Who writes.** The cancel and reopen *gestures* apply the cascade immediately, in
   one editor transaction (a single undo step for the note). **`bob projects sync`**
   is the backstop, not `bob task reconcile`, because it already owns the
   `^prj` ↔ `status:` lifecycle edge. Frontmatter `status:` doubles as the memory of
   what Bob has already acted on, so sync cascades only on the *edge*
   (non-canceled → canceled) and restores on every run. `bob task reconcile` runs right
   after it in `bob tick` and re-derives Blocked status and Pomodoro links as usual.
6. **Bryan sees why at three moments:** the reason stage previews it ("takes 35 open
   tasks with it · reopen restores them"), the notice confirms it, and every task
   carries its own entry.

Requirement adjustments (details in [§7](#7-requirement-adjustments-called-out)):
sub-projects are included; reversal is owned by the gesture plus `bob projects sync`
rather than reconcile; sticky lanes survive the round trip; only *untouched* cascade
cancels come back; a child reopened by hand stays open (the cascade fires once, like
cancel labels); completing a project (`[x]`) stays out of scope.

---

## 1. What happens today

### 1.1 The contract

`docs/projects.md` (§ Cancelling a task, lines 1314–1319) states that canceling a
`^prj` leaves its work open:

> A cancel-label commit on a `^prj` cancels that lifecycle task the same way Task Card
> `x` does … **Open residents stay open; recovery unblocks residents that were blocked
> only by the project, with no successor offers.**

`docs/task-status-hooks.md` (lines 719–736) describes the same behavior for the
cycler: "Cycling `^prj` to Cancelled recovers the same way even though the note is then
no longer `project(T)`." The recovery strips `#prj_is_blocked` and writes
`[unblocked::]` when the WRITE rule applies
(`plugins/task-status-cycler/src/088-project-blocking.js`,
`planProjectResidentRecoveryEdits`). Under
`decisions:unblocked-tasks-resurface-as-ticklers`, every one of those recovered tasks is
a **TICKLER in the next morning's walk**.

### 1.2 What would happen to `sase_blog_drafts` today

`~/bob/sase_blog_drafts.md` is the project this fix will be verified on. It holds
**35 open residents**, all `[?]` and all tagged `#prj_is_blocked`:

- **4 have no Depends-On line**: `^what-came-before`, `^recursive-sase-improvement`,
  `^sase-is-many-abstractions`, and `^why-a-tui`. Canceling the `^prj` today
  *recovers* all four to Ready `[ ]`, and tomorrow's ]s walk lands on them as
  Ticklers. That is the opposite of what the cancel means.
- **31 depend on the Wave chain** (`^wave-1` → … → `^wave-7`). They stay `[?]`
  **forever**: their prerequisites are open residents of a dead project that will never
  close. They clutter `blocked.md` and the note without ever surfacing.
- Once the four Ready rows exist, `bob plan` lints `note_ready_in_terminal_project` (a
  done or canceled project still holds counted Ready tasks; `docs/plan.md:132`). The
  lint exists because this orphan state already happens.

### 1.3 What Bryan has done by hand

In every canceled project in the vault, the residents were cleaned up by hand:

| Project | `^prj` canceled | Residents |
| --- | --- | --- |
| `sase_blog_blockers` | 2026-08-09 | 5 transclusion wrappers canceled the same day, no reasons |
| `sase_back_policy` | 2026-10-19 | `^read` canceled the same day: "Too old at this point." |
| `sase_bug_bash` | 2026-10-13 | `^e2e-playbook` canceled the same day with its own reason; others earlier |
| 5 others | — | 0 open residents remain |

There are 8 canceled `^prj` notes and **0 open residents left in any of them**. The
cascade is what Bryan already does manually, so automating it is safe. The data also
holds a design lesson: **some residents get their own reason before the project goes.**
The design must keep those individual verdicts, which it does: they are already closed,
so the cascade skips them and the restore never touches them.

### 1.4 How big the blast radius can be

There are 111 project notes, at least 30 of them sub-projects (`sase` and `bob` are
large parents), and 726 open `#task` lines in project notes. Canceling `sase_blog`
would reach `sase_pre_blog` and any other children. Canceling `sase` itself would
reach about 25 sub-projects. The preview and reversibility below exist for that case.

---

## 2. Governing decisions and constraints

I read the decisions roster first, per `decisions:decision-rules-are-read-at-planning-time`.

| Decision | What it requires of this design |
| --- | --- |
| `decisions:projects-block-from-prj-line` | The `^prj` line is the project's interaction point; machine facts about residents are stored where engines can read them, not render-only. |
| `decisions:subprojects-inherit-project-blocking` | Precedent for a **tree cascade**: the Task Card applies and reverses it in the same write; other writers leave the rest to a backstop. Restoring should mirror that split. |
| `decisions:task-lanes-are-sticky` | "Only **release** lowers Next or Pending to Ready." A cancel → restore round trip that drops `[*]`/`[/]` to `[ ]` would be automation lowering a lane, so **the lane must be recorded**. |
| `decisions:task-log-entries-are-stamped-at-write` | Cancel Log entries lead with `*YYYY-MM-DD HH:MM*`; **one gesture shares one stamp across all its logs**, so all 35 entries share one minute. |
| `decisions:task-block-anatomy` | The Cancel Log is zone 1 ("the verdict reads first"); the registry of row roles is closed. A new tag or field would be another machine token; **a Cancel Log row needs no registry change.** |
| `decisions:bob-gcal-is-read-only-and-proposes-once` | Precedent for reversible machine cancels: gcal "cancels only untouched tasks", and `src/native/gcal/lifecycle.rs:496–560` recognizes Bob-owned Cancel Log entries by exact shape. |
| `decisions:unblocked-tasks-are-offered` | Recovery stays automatic, offers stay explicit. A cancel never offers (`task-status-hooks.md:736`), which stays true. |
| `decisions:mac-capture-is-a-thin-client` | Any capture path that cancels a `^prj` (cancel labels `~superseded by`) must report the cascade in **bob's** preview; the Mac only renders it. |
| `decisions:bob-cli-releases-ride-a-daily-train` | No version or CHANGELOG edits. The JSON additions below are additive, so no `!`. |

Two non-decision contracts also matter:

- **Cancel labels fire once** (`docs/task-relations.md` §17 CL1): "It is never a state
  that reconcile enforces. A reopened source stays open." This is the house rule for
  how a cancel behaves over time, and it argues **against** a continuously enforced
  cancel cascade (see option C).
- **Archive skips finished projects** (`docs/task-archive.md` § Eligibility): "A project
  is finished when its `^prj` line is closed … Remaining closed tasks on that note stay
  put." **Cascade-canceled tasks therefore never leave the note while the project is
  canceled**, so a restore never has to reach into `done/`. This removes the hardest
  reliability problem.

---

## 3. Is this a good idea? A critique of the request

**The goal is right.** A canceled project with open tasks contradicts itself, and
today Bob resolves it in the worst direction (§1.2). Three things in the task bullets
are worth sharpening:

1. **"All child tasks."** "Child" is ambiguous. Read as *residents of the note*, it
   misses sub-projects. A canceled `sase_dir_xprompts` with a live
   `sase_dir_xprompts_artifact` underneath is the same contradiction one level down,
   and Bob already treats descendants as part of the project for blocking. Read as
   "everything with `[root:: X]`", it is too broad: `[root::]` is reporting-only
   (`glossary:root-parent`). **Residence plus descendant project notes is the right
   scope.**
2. **"Auto-reversed (by `bob task reconcile`?)."** Reversal is the right call, but the
   owner should differ. The immediate path is the reopen gesture itself (Alt+] on the
   `^prj`, or Ctrl+Z). The backstop should be `bob projects sync`, which already turns
   `^prj` state into `status:` and has the edge information (§6.6). Reconcile is the
   owner of *derived* state, and a cancel is a decision, not a derivation. In `bob
   tick`, `projects` runs immediately before `tasks`, so reconcile still tidies up in
   the same pass.
3. **"No cancel log bullet left behind."** Right, but only for tasks Bob canceled and
   you have not since touched. If you add your own reason to a cascade-canceled task,
   it is now *your* cancel and must survive a project reopen. Precedents: gcal ("your
   edits win") and `bob_cancelled_with_hand_entry_is_kept`.

**One thing missing from the request: lanes.** If a resident was In Progress, a
round trip that returns it to Ready breaks `task-lanes-are-sticky`. The entry must
record the lane, and it is useful history anyway ("was In Progress").

**One thing to resist: making it a state.** It is tempting to say "a canceled
project's residents are always canceled" and let reconcile enforce it like
`#prj_is_blocked`. That fights the user: reopen one child by hand to rescue it, and
fifteen minutes later reconcile cancels it again. Bob's cancel labels already chose
*fires once* for exactly this reason. Restoring can safely be continuous, because the
cascade entry is unambiguous machine state; cancelling should not be.

---

## 4. Options considered

| | Option | Verdict |
| --- | --- | --- |
| A | **Status quo + counted cancel.** Bryan uses `N<Ctrl+Shift+P>` → `x` on the residents. | ✗ Tedious, misses sub-projects, no reversal, and still writes 35 hand reasons or none. It is what Bryan does today (§1.3). |
| B | **Virtual cancel.** Leave residents `[ ]`; every reader treats residents of a canceled project as canceled. | ✗ Checkboxes lie. Tasks/Dataview queries, `blocked.md`, and the plugin readers all need the rule. `projects-block-from-prj-line` already rejected render-only state for this reason ("`blocked.md` and JS paths need a stored token"). |
| C | **Continuously derived cancel** (reconcile enforces "canceled project ⇒ no open residents", with a `#prj_is_canceled` tag). | ✗ Fights rescue-in-place, contradicts cancel-label CL1 ("never a state that reconcile enforces"), adds a tag that substring-matches `#prj`, and holds two copies of the state (tag + log). |
| D | **Cascade on the cancel edge; restore keyed on Bob's own Cancel Log entry.** Gestures apply both immediately; `bob projects sync` backs up both. | ✓ **Recommended.** Event semantics where the user acts, invariant semantics where the machine owns the state; no new token kinds. |
| E | **Archive or delete residents immediately.** | ✗ Destroys context and cannot be cleanly reversed. Archive already skips finished projects on purpose. |
| F | **A per-task triage card** (cancel / keep / move each resident). | ✗ for v1. It turns a one-key decision into a 35-row form. The existing escape hatches cover it: cancel individual tasks with reasons *before* canceling the project, or move survivors out with Ctrl+Shift+M. |

Inside D, I also rejected these markers:

- **An inline field** (`[cancelledWith:: sase_blog_drafts__prj]`). It is machine-robust
  but unreadable, depends on `[id::]` existing, and adds a second channel for "why"
  next to the Cancel Log.
- **A machine tail on the `^prj`'s own entry** ("… · 35 tasks canceled with it"). It
  mixes Bob text into Bryan's reason, so the entry no longer has a single owner. The
  notice and the note's `### Done & Canceled` group already carry that count.
- **Naming the originating project** in descendant entries (every task in a
  sub-project says "sase_blog"). With that, reopening only the sub-project would not
  restore its residents. Naming the **immediate owner** composes: each entry names the
  `^prj` of the note it lives in, or the parent's `^prj` for a sub-project's own
  `^prj` line, and restore runs top-down.

---

## 5. The recommended design

### 5.1 Who is a "child"

A task is canceled with project **P** when, at the moment P's `^prj` becomes `[-]`:

- it is an **open** `#task` (`[ ]`, `[*]`, `[/]`, `[?]`) resident in P's note, at any
  nesting depth (nested subtasks included), and it is not the `^prj`; **or**
- it is the open `^prj` of a **descendant project** of P (resolved by the same scalar
  `parent:` rule as `subprojects-inherit-project-blocking`), or an open resident of
  such a descendant. This applies recursively.

It is **not**:

- an already-closed task (`[x]`, `[-]`). Its verdict stands, and its own reason is kept;
- a task elsewhere with `[root:: P]` (reporting-only);
- the *target* of a transclusion wrapper (`- [ ] #task ![[other#^x]]`). Only the wrapper
  line is a resident; the embedded task belongs to its own project;
- a requirement or a note bullet (reqs are "met or moot with their owner",
  `decisions:task-reqs-are-met-with-their-task`);
- an Event Task (Event Tasks live in daily notes).

**Recurring residents** (7 in the vault today) are canceled directly as `[-]`, without
going through Obsidian Tasks. The project's end is the series' end, so no next
occurrence is spawned. A restore brings back the same occurrence.

### 5.2 The write: exactly what changes

Per canceled task, **and nothing else**:

1. checkbox → `[-]`;
2. `[cancelled:: YYYY-MM-DD]` upserted before the trailing `^id`, exactly as the
   existing cancel writer does (`docs/projects.md:1306–1312`);
3. one Cancel Log entry, with the log created as first child or the entry prepended to
   an existing log. The writer and placement rules are unchanged from
   `docs/projects.md:1334–1343`.

The only exceptions are **removing `#prj_is_blocked`** (a derived fact about *open*
residents that is false once the project is canceled; restore re-derives it) and the
Pomodoro link cleanup that every cancel already performs.

**Entry grammar** (Bob-owned, exact, matching the existing emoji-lead log style of
`🎲 P0 → P1 · …`, `🍂 Next → Ready · …`, `📥 merged into [[…]]`):

```text
*STAMP* — 📁 project canceled · [[NOTE#^prj|NOTE]]                  (a resident)
*STAMP* — 📁 parent project canceled · [[PARENT#^prj|PARENT]]       (a sub-project's ^prj)
… optionally followed by  · was Next   or   · was In Progress
```

- `NOTE` must resolve to the task's **own** note (for residents) or its note's
  **parent project** (for a `^prj`). If the task is hand-moved and the two disagree,
  the entry is no longer "pristine" and Bob leaves it alone.
- The lane tail appears **only** for the two sticky lanes. Ready and Blocked are not
  recorded: Ready is the default, and Blocked is re-derived.
- `📁` is not used as a log lead anywhere in the vault today, so it is unambiguous.
- One gesture shares **one stamp**: all 35 entries carry the same minute.

**`sase_blog_drafts` after canceling the project** (one resident shown, with stamp
2026-12-08 09:14; the `^prj` reason is illustrative):

```markdown
---
parent: "[[sase_blog]]"
type: "[[project]]"
status: canceled
---

- [-] #task #prj Cut or draft all records in the [[sase_blog_zettel]] album! [fresh:: 2026-12-06] #hide  [created:: 2026-11-20] [id:: sase_blog_drafts__prj] [dependsOn:: …] [cancelled:: 2026-12-08] ^prj
	- ❌ **CANCEL LOG**
		- *2026-12-08 09:14* — Folded into the v1 draft plan
	- ⛓️ **DEPENDS ON:** …

### Done & Canceled

- [-] #task Draft or cut [[sase_blog_zettel/why_a_tui|Why a TUI?]]! [fresh:: 2026-12-02] [keeps:: 1] [unblocked:: 2026-12-06] [created::2026-11-23] [id:: sase_blog_drafts__why-a-tui] [cancelled:: 2026-12-08] ^why-a-tui
	- ❌ **CANCEL LOG**
		- *2026-12-08 09:14* — 📁 project canceled · [[sase_blog_drafts#^prj|sase_blog_drafts]]
	- 🧱 **BLOCKS:** [[#^wave-1]]
	- 🥀 **ROTTEN LOG**
		- …
```

Under the anatomy marks, the header becomes the quiet ⊘ stroke glyph, the entry a faint
timeline tick, and the whole canceled block dims (`docs/task-anatomy.md`). Thirty-five
entries read as one quiet column of the same sentence, not as noise.

### 5.3 Making "why" obvious: before, during, after

**Before (the Task Card reason stage).** Pressing `x` on a `^prj` changes the stage
subtitle from today's `Blocked → Cancelled · asks why` to a consequence line in the
existing copy grammar (`230-schedule-review.js`, `305-relation-stage-copy.js`):

```text
Project → Cancelled · takes 35 open tasks with it · reopen restores them · asks why
Project → Cancelled · takes 35 open tasks · 2 In Progress · reopen restores them · asks why
Project → Cancelled · takes 41 tasks across 2 sub-projects — ↵ again to confirm
```

- Same-note only: the reason stage *is* the confirmation (`x`, then ↵). No extra press,
  because Alt+] on the `^prj` restores everything.
- Calling out **In Progress / Next** counts is the one place where surprise is costly:
  those are commitments.
- When the cascade **crosses into sub-project notes**, the stage borrows the existing
  `↵ again to confirm` rule from `relationCloseConfirmBanner`, because those notes are
  not visible from where you stand and a Ctrl+Z in this editor will not reach them
  (the backstop will, see §5.4).
- The Alt+[ cycle into Cancelled has no stage. It cascades and reports through the
  notice.

**During (the notice).**

```text
⊘ Cancelled sase_blog_drafts · 35 tasks with it · Alt+] on ^prj restores them
↺ Reopened sase_blog_drafts · 35 tasks restored · 31 still Blocked
```

**After (the note, queries, done/).** Every task carries its own entry, readable
out of context, for example in a Tasks query result or a weekly review:
"📁 project canceled · sase_blog_drafts". One click on the link reaches the `^prj`
and its reason.

**Optional polish (phase 3).** `bob stats`'s `dropped` metric (`docs/stats.md:210`) and
the period brief's *Dropped* list (`docs/periods.md:933`) will show a spike of 35. I
recommend grouping cascaded cancels under their project in the brief
("sase_blog_drafts — canceled with 35 tasks") and counting them separately in Stats
(`dropped_with_project`). Both are readers of the same entry grammar.

### 5.4 Restore: the reversal rule

> A `[-]` task is **restored** when its **newest** Cancel Log entry is an untouched
> cascade entry (§5.2 grammar, exact) whose link resolves to a `^prj` that is **open**.

Restore removes the entry, removes the `❌ CANCEL LOG` header if the log is now empty,
removes `[cancelled::]`, and sets the checkbox to the **recorded lane** (Next /
In Progress) or else Ready, with **Blocked re-derived** in the same write. That uses
the same derived-rank table as recovery (`task-status-hooks.md:760–778`), and it
re-adds `#prj_is_blocked` when the reopened project is itself blocked.
`[fresh::]`, `[keeps::]`, and every other field stay as they were.

Properties this gives:

- **Exact round trip.** Cancel then reopen leaves each task byte-identical to its
  pre-cancel state, apart from re-derived Blocked status and the `#prj_is_blocked` tag
  (identical when the blocking facts have not changed). Today's Pomodoro links removed
  by the cancel are not restored. That is a documented limitation, and the same is true
  of any cancel.
- **Your words win.** Prepend your own entry, or edit the cascade entry, and the task is
  yours: it stays canceled when the project reopens. Tasks canceled before the project
  (the `^e2e-playbook` pattern) are never involved.
- **Self-healing after Ctrl+Z.** An editor undo reverts the project note in one step.
  Sub-project notes written through the vault are not covered by Ctrl+Z, but their
  entries now name an open `^prj`, so the next `bob projects sync` restores them. No
  special undo code is needed.
- **Top-down for trees.** Reopening P restores each sub-project `^prj` whose entry names
  P; that `^prj` is now open, so its residents qualify in the same pass. Reopening only a
  sub-project restores only its residents.
- **Done is not open.** If a canceled `^prj` is later flipped to `[x]`, the entries name
  a closed `^prj` and nothing comes back.

### 5.5 The cascade itself fires once

The forward cascade is an **event**, matching cancel-label CL1. It fires when the `^prj`
*becomes* canceled, and never again:

- Reopening one child by hand while the project stays canceled is respected; nothing
  re-cancels it. `bob plan`'s existing `note_ready_in_terminal_project` lint keeps
  nudging you to move it out (Ctrl+Shift+M), which is the clean way to rescue a task.
- Capture already refuses terminal projects as routes (`docs/capture.md:2203–2244`), so
  no new work arrives in a canceled project through capture.

### 5.6 Who writes what, and when

| Path | Cancel cascade | Restore |
| --- | --- | --- |
| Task Card `x` on a `^prj` (single, counted, Task Link sessions) | immediate, same editor transaction as the `^prj` write; descendant notes through preimage-checked vault writes (the `218-plugin-project-subtree.js` pattern) | — |
| Alt+[ / Alt+] into Cancelled (`task-status-cycler`) | immediate | — |
| Alt+] out of Cancelled; Ctrl+Z | — | immediate (Ctrl+Z: same-note via the editor's undo; descendant notes via backstop) |
| Cancel labels: nav relation writer, `bob capture ~`, `bob task relate` | immediate in the shared cancel chokepoint (`src/native/task_cancel/`, plugin `planTaskCancelBatch`) | — |
| Decay Drop, successor-picker ⊘ verdict | immediate via the same chokepoint (phase 2) | — |
| Hand edit, Tasks checkbox click, older plugin builds | **`bob projects sync`** on the next tick (≤ 15 min) | **`bob projects sync`** on the next tick |

**Why `bob projects sync` is the backstop rather than `bob task reconcile`.**
`src/native/projects/model.rs` already models the transition: `PrjTask::target_status`
compares the `^prj` checkbox with frontmatter `status:` and emits `Canceled` /
`Wip` with reasons "`^prj task canceled`" / "`^prj task opened`". Frontmatter `status`
is in effect **Bob's memory of the last lifecycle state it acted on**:

- `status` not `canceled` and `^prj` is `[-]` → **cancel edge**: cascade, then write
  `status: canceled` (as today).
- every run: **restore pass** for every open project (§5.4 is an invariant on
  machine-owned state, so it is safe to run continuously).

`bob tick` runs `projects` (step 6) directly before `tasks` (step 7), so reconcile then
consumes Pomodoro links to the newly canceled tasks, recovers external dependents of
canceled residents, and re-derives Blocked on restored ones, all in the same tick.
Reconcile could not own the edge: by the time it runs, sync has already flipped
`status:`.

**Closing the race.** The gestures also write `status: canceled` / `status: wip` into
the same note in the same transaction, exactly what sync would write. Close gestures
already pre-apply sync's `#hide` result ("Sync agrees with that state: a later run
reports no change", `docs/projects.md` § Sync Rules). Without this, a child rescued in
the minutes after a gesture cancel would be canceled again by sync on the edge.

**One planner, two twins.** The cascade/restore planner lives in Rust
(`src/native/project_cancel/`, next to `task_cancel/`) as the authority, with a JS twin
in `bob-navigation-hotkeys` kept in lock-step by **shared vectors**
(`tests/fixtures/project_cancel/vectors.json`, copied into the plugin fixtures, as
`task_cancel/vectors.json` and `task_anatomy/vectors.json` already are). The twin is
needed because plugin cancels write through the open editor for one-step undo
(`540-plugin-decay-picker-and-cancel.js`, `applyTaskCancelFromEditor`).

### 5.7 The lifecycle in one picture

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
when the project reopens; anything you canceled or annotated yourself stays canceled.*
(Rendered with mermaid-cli 12.0.0: 569 × 758 px, 100% fit.)

### 5.8 Edge cases

| Case | Behavior |
| --- | --- |
| `^prj` is `[?]` (own deps or date), e.g. `sase_blog_drafts` today | Cascade normally. Canceling clears the project's reason; nothing recovers into Ready. |
| `^prj` inherits Blocked (`#prj_is_blocked` on the `^prj`) | Alt+[ refuses to cycle it (existing rule); Task Card `x` works and cascades. |
| Resident blocks a task in another note | That dependent recovers (a canceled prerequisite does not block); recovery only, **no offers**, as for any cancel today. |
| The `^prj` itself blocks something (`sase_blog#^v1-draft`) | Unchanged: it recovers. |
| Gmail-wired resident | One Mail Close Card for the whole cascade (the existing `confirmMailCloseForPlugin` already takes the planned target list); `n` aborts the entire gesture. |
| Resident In Progress or linked in today's Pomodoros | Canceled with `· was In Progress`; today's link removed by the existing canceled-reference cleanup; the lane comes back on restore, the link does not. |
| Nested subtask under a resident | A resident in its own right: its own entry. |
| Transclusion wrapper resident | Wrapper canceled; the embedded task untouched. |
| Recurring resident | Canceled without a next occurrence; restored as the same occurrence. |
| Project reopened weeks later | Restored Ready tasks keep their old `[fresh::]`, so stale ones return as ROTTEN. That is intended: reopening is a fresh commitment and the review re-asks. |
| Cancel, reopen, cancel again | Second cancel cascades whatever is open; earlier history (older entries) stays. |
| Canceled `^prj` hand-flipped to `[x]` | No restore (§5.4); project shows done; residents stay canceled. |
| `^prj` with no residents | Nothing extra written; copy omits the "takes N" clause. |

---

## 6. Rejected-by-design details worth recording

- **No new tag** (`#prj_is_canceled`). It would double-store state (tag + log),
  substring-match `#prj` in Tasks/Dataview (the cost `projects-block-from-prj-line`
  already pays once), and add a token that every plugin twin has to learn.
- **No continuous forward enforcement** (option C). See §3 and cancel-label CL1.
- **No in-memory receipt** (the successor-offer "take back" pattern). It would not
  survive Obsidian reloads, other hosts, or hand edits. The on-disk entry is the receipt.
- **No new `bob` subcommand.** The behavior attaches to existing gestures and `bob
  projects sync`; `cli_rules.md` gets no new surface. JSON changes are additive event
  kinds on `bob projects sync -f json` (e.g. `cascade_canceled`, `cascade_restored`
  with counts and paths) and an additive cascade block in `bob capture --dry-run` for
  the Mac preview. No `!`.

---

## 7. Requirement adjustments (called out)

| # | Original | Adjusted | Why |
| --- | --- | --- | --- |
| R1 | "all child tasks" | **Open residents + descendant sub-projects (their `^prj` and residents), recursively.** Closed tasks, `[root::]`-attributed tasks, transcluded targets, reqs excluded. | Matches the blocking cascade's tree; a canceled parent with live children is the same bug one level down. |
| R2 | reversal "by `bob task reconcile`?" | **Reopen gesture immediately; `bob projects sync` as the backstop**; reconcile follows in the same tick. | Sync owns the `^prj` ↔ `status:` edge; reconcile cannot see the edge after sync flips it. |
| R3 | "should not leave a cancel log bullet behind" | Kept, **for untouched cascade entries only.** A task with your own entry, or an edited cascade entry, stays canceled. | Your words win (gcal precedent); prevents erasing a real decision. |
| R4 | *(implicit)* | **Restore preserves Next / In Progress** via a `· was …` tail on the entry. | `task-lanes-are-sticky`: only release lowers a lane. |
| R5 | "make it very clear why" | Clear at **three moments**: reason-stage preview, notice, per-task entry. Optional phase 3: grouped Dropped rows in periods/Stats. | Clarity before the act prevents surprise; per-task entries explain it afterwards. |
| R6 | *(implicit)* | The forward cascade **fires once**; a child reopened by hand stays open. | Cancel-label CL1; no fights with the user. |
| R7 | *(not asked)* | Completing a project (`[x]`) **does not** cascade. File as a separate follow-up if wanted (e.g. "N open tasks remain — cancel them as moot?" on the Done close). | Different semantics; keep this change small. |

---

## 8. Implementation sketch

**Phase 0: contract.** A new decision record (suggested keyword
`project-cancel-takes-its-work`) through `/sase_memory_write`; update
`docs/projects.md` § Cancelling a task (replace "Open residents stay open"),
`docs/task-status-hooks.md` (cycling `^prj` to Cancelled), `docs/task-dependencies.md`
§13 (cancel no longer recovers residents), `docs/task-anatomy.md` (note the
recognized entry shape: a row, not a role), plugin `task-card.md` /
`task-status-cycler.md`. Possibly a glossary strand ("Project Cancel Cascade"). Shared
vectors: cancel, restore, edited entry, lane tails, sub-project tree, wrapper, recurring,
hand-moved task.

**Phase 1: bob-cli (authority + backstop).**
`src/native/project_cancel/{plan,entry,restore}.rs`: pure planners over note snapshots
(entry format/parse could sit beside `task_cancel/line.rs`). Wire into
`bob projects sync` (cancel edge → cascade; every run → restore) inside its existing
per-note combined postimage and single commit; additive events and JSON. Wire into the
Rust cancel chokepoint (`task_cancel::plan_task_cancel`) so capture cancel labels,
`bob task relate`, and capture offer verdicts cascade in the same all-or-nothing write
and report it in `--dry-run`.

**Phase 2: bob-plugins (immediacy + copy).** JS twin + vectors in
`bob-navigation-hotkeys`. Task Card `x`: reason-stage preview, same-transaction cascade
+ `status:` write, descendant notes via the subtree writer, notice. `task-status-cycler`:
Alt+[ into Cancelled cascades; Alt+] out of Cancelled restores (replacing the current
`planProjectResidentRecoveryEdits` behavior on cancel). Then the remaining chokepoint
callers: relation cancel writer, decay Drop, successor-picker ⊘. Then `bob plugins sync`.

**Phase 3: polish.** Period brief / Stats grouping (§5.3); Mac preview copy from bob's
dry-run block.

Phase 1 alone already fixes the bug for every writer within one tick. Phase 2 is what
makes it happen "at the same time".

## 9. Verification on `sase_blog_drafts`

The `^fix-project-cancel` task already has the req "Cancel `[[sase_blog_drafts#^prj]]`
to verify this change!". Expected results:

1. Task Card `x` on the `^prj` → stage reads "takes 35 open tasks with it · reopen
   restores them".
2. After ↵: 36 `[-]` lines sharing **one stamp**; 35 cascade entries; no
   `#prj_is_blocked` left; **no `[unblocked::]` writes**; `status: canceled`;
   `sase_blog#^v1-draft` recovers as before. Tomorrow's walk has **no** drafts
   Ticklers.
3. Ctrl+Z → the note is byte-identical to its pre-cancel state.
4. Cancel again, then Alt+] on the `^prj` → all 35 restored, 31 re-Blocked by the Wave
   chain, no Cancel Logs left. If the `^prj` still waits on its own Depends-On
   targets, the 4 heads return to `[?]` with `#prj_is_blocked`; otherwise they return
   to Ready.
5. Hand-edit `[-]` on the `^prj` and run `bob tick projects` → same result as step 2,
   with sync's stamp.
6. Prepend a reason to one cascaded task, reopen the `^prj` → that task stays canceled.

## 10. Costs and what would reopen this

**Costs.** One more JS/Rust twin pair to keep aligned by vectors. `bob projects sync`
becomes a checkbox writer (today it writes only schedules, `#hide`, and frontmatter),
which shifts the docs boundary "sync writes no checkbox markers". The gesture writes
`status:` the way close gestures already pre-apply `#hide`. Entry text is now a
machine contract: rewording it later needs a migration that tolerates the old shape.
A gesture cancel and a later restore can differ from the original by today's Pomodoro
links.

**Reopen when.** Bryan wants a per-task triage at project cancel (option F); a resident
legitimately needs to stay open inside a canceled project often enough that
"fires once" becomes "never"; projects get multiple parents; or Done projects need the
same sweep (R7).

## 11. Open questions for Bryan

1. **Sub-projects on by default?** I recommend yes (R1), with the second-↵ confirmation
   only when the cascade crosses notes.
2. **Entry wording.** `📁 project canceled · [[X#^prj|X]]` is my pick. Alternatives:
   `📁 canceled with [[X#^prj|X]]`, or no emoji.
3. **Lane tails.** OK to show `· was In Progress` in the entry, or would you rather
   restore to Ready and accept the lane drop?
4. **Completing a project with open residents (R7).** Follow-up bead, or leave it?

---

## Recommended solution

Implement **option D**:

- **Cancel:** when a `^prj` becomes `[-]`, cancel every open resident and every open
  descendant sub-project (`^prj` and residents), each with one Bob-owned Cancel Log
  entry `📁 project canceled · [[X#^prj|X]]` (plus `· was Next` / `· was In Progress`
  when needed) and one shared stamp. The gestures (Task Card `x`, Alt+[, cancel labels,
  then decay Drop and picker ⊘) do it in the same write as the `^prj`, previewed in the
  reason stage. `bob projects sync` does it on the frontmatter `status:` edge for
  every other writer.
- **Restore:** a `[-]` task whose newest Cancel Log entry is that untouched entry and
  names an open `^prj` returns to its recorded lane (otherwise Ready, re-blocked as
  derived), with the entry, any emptied header, and `[cancelled::]` removed. The reopen
  gesture does it immediately; `bob projects sync` does it on every run.
- **Never:** no new tag or field, no continuous forward enforcement, no reconcile
  ownership of the decision, and no touching tasks you closed yourself.

The result is one sentence Bryan can predict, an exact undo, and a canceled project
note that reads as one coherent decision instead of 35 stray rows.
