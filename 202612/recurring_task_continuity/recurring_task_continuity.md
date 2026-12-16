# Recurring tasks: one spawn writer, the recipe travels, last time is one hop away

> **Research query:** How should the `^better-recur` task in `~/bob/bob.md` be designed
> and implemented so the feature is intuitive, reliable, and beautiful? Critique the
> plan — is it a good idea, and would a different approach be better? — clearly call out
> any justified adjustments to its requirements, and end with a recommended solution.

![Infographic: Bob writes the next recurring task in one write with one undo. The recipe (standing steps, template, repeat rule) travels to the next occurrence, while the record (notes, schedule log, #once steps) stays on the closed one, linked by "recurred from" even after archiving. 14 of 24 open recurring tasks have titles over 160 characters. Skip this occurrence keeps the series going; Stop repeating ends it.](recurring_task_continuity_infographic.png)

## Bottom line

**Build it.** All five researchers independently reached "build," and the lead's own
verification confirms every load-bearing fact. The disagreements are design-level, and
this report [resolves each one](#the-contested-calls-resolved) with a recommended
default so the plan can proceed without blocking on Bryan.

The recommended shape, in one paragraph: **[Bob takes ownership of writing the next
occurrence](#who-writes-the-spawn)** (a pure Rust recurrence planner in bob-cli,
mirrored by a byte-identical JS twin in bob-plugins under shared conformance vectors),
while the on-disk format stays 100% Obsidian Tasks `[repeat:: …]` Dataview syntax. At
every managed close, one planner [splits the task block by its existing anatomy
roles](#what-carries-forward) — **the recipe (requirements and named drawers) moves to
the new occurrence; the record (notes, logs, wires, links) stays with the closed one** —
mints an immutable dated occurrence ID, writes a [`recurred from`
relation](#the-chain) back to the last occurrence worth reading, and commits everything
in **one write with one undo**. Obsidian Tasks remains installed for queries and as the
degraded raw-click path, which a [strict hooks backstop](#the-raw-click-backstop)
repairs when provable and reports when not.

## The request

*Consolidated research for `~/bob/bob.md#^better-recur` (including the merged
`^recur-task-anatomy`) · lead synthesis of five independent reports — cdx, cld, grk,
mus, gem — plus the lead's own verification · 2026-12-16*

```markdown
- [/] #task Add much better support for recurring tasks! [fresh:: 2026-12-16] [created::2026-11-20] [priority:: medium] ^better-recur
	- [ ] Auto-link to previously completed task!
	- [ ] Preserve task anatomy for recurring tasks! [💡](…Keep…)
	- **Notes**
		- *2026-12-16 08:33* — Support for pinned sub-bullets has been delegated to [[bob#^recur-task-anatomy]] (merged back into this task)!
		- *2026-12-16 09:16* — The swarm that implements this should think hard about what other functionality recurring tasks are missing and implement any objectively useful functionality it thinks of.
```

Two researchers checked the linked Google Keep source independently (cdx via
`bob gkeep list`, grk via the import JSON): it is title-only, with no body. "Pinned
sub-bullets" therefore has no further specification beyond this task; the section
[What carries forward](#what-carries-forward) proposes a concrete meaning and flags it
as a requirement adjustment. Prior research already parked work here: the requirements
design deferred per-occurrence reqs on recurring owners to this task
(`research:202611/task_reqs_design/task_reqs_design__final.md` §5.5 row A13), and the
micro-tasks research deferred checklist reset the same way
(`research:202611/explicit_micro_tasks/explicit_micro_tasks__final.md` §7.3).

## What is broken today

Every finding in this section is verified.

### Obsidian Tasks is a single-line rewriter

Verified against the installed plugin (`manifest.json` 8.7.0, `data.json`:
`taskFormat: dataview`, `recurrenceOnNextLine: false` so the spawn goes **above**,
`removeScheduledDateOnRecurrence: false`) and the upstream source at tag 8.7.0:

- `createNextOccurrence` spreads the parsed task, advances dates (reference priority
  `due > scheduled > start`, shifting each present date by its day delta), and clears
  exactly `blockLink`, `id`, `dependsOn`, and the done/cancelled dates. **Unknown
  inline fields inside the description are cloned verbatim** — the live leak is
  `dev.md:189`, which still carries `[fresh:: 2026-10-01]` on a task scheduled for
  2027. This cloning is why `decisions:task-lines-carry-birth-and-close-minutes` had
  to make recurring births date-only.
- **Tasks spawns only on a DONE-typed status.** Cancelling to `[-]` never spawns.
- Children are not part of the Task object. With spawn-above order, every child stays
  glued to the closed line, and `bob task archive` later sweeps the whole block into
  `done/`. Upstream has no plans to change this (issue #2519, closed not-planned).
- Status table caveat: under Bryan's config, `[?]` (Blocked) **toggles to `[ ]`**, not
  Done, while `[ ]`/`[/]`/`[*]` toggle to `x`. Any design that routes through Tasks'
  toggle API must normalize first; a Bob-owned planner computes the spawn status
  itself (`[?]` when the next date is future, else `[ ]`) and avoids the caveat
  entirely.

[The steps-after-completion diagram](#figure-steps-after-completion) traces both paths
to the archive: Tasks leaves steps and notes on the closed task, while Bob would move
steps forward and keep notes one link away.

<div id="figure-steps-after-completion">

```mermaid
---
title: "Where do the steps go when a recurring task closes?"
accTitle: "Today's close compared with Bob's proposed close"
accDescr: "For a task with standing steps and notes, Tasks leaves both on the closed row. Bob would move the steps to the next task and link back to the notes, even after archiving."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 26
    wrappingWidth: 255
---
flowchart TB
  subgraph BOB["Proposed · Bob"]
    direction TB
    P["`**Open task**<br/>Standing steps and notes`"]
    PC["`**Next task**<br/>Standing steps<br/><br/>**Closed task**<br/>Notes`"]
    PA["`**Archived record**<br/>Notes<br/>Link back still works`"]
    P -.->|"Bob moves the steps"| PC
    PC -.->|"Archive closed task"| PA
  end
  subgraph TODAY["Today · Obsidian Tasks"]
    direction TB
    T["`**Open task**<br/>Standing steps and notes`"]
    TC["`**Next task**<br/>No steps<br/><br/>**Closed task**<br/>Steps and notes`"]
    TA["`**Archived record**<br/>Steps and notes<br/>No link back`"]
    T -->|"Tasks clones one line"| TC
    TC -->|"Archive closed task"| TA
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class T,P focus
  class TC,TA risk
  class PC,PA outcome
  class P,PC,PA proposed
  style TODAY fill:none,stroke:#C0392B
  style BOB fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_Bob would move standing steps to the next task and keep a working link to the notes after archiving._

</div>

### The vault census

Independently reproduced by four researchers and the lead.

| Measure | Value |
| --- | --- |
| Open recurring `#task` rows | **24** (21 `gtd_daily.md`, 2 `recur.md`, 1 `dev.md`; +2 stale `_conflicts/` copies) |
| …with any child line / with a `^id` | **0 / 0** |
| Closed recurring `#task` rows | **~1,580** (~96% daily `#gtd` `#pre`/`#post` checklist chores) |
| …with any child line | **3** — two are exactly the kind of note worth seeing next time ("Kelly did this a few weeks ago!") |
| Recurring closes per day (Nov–Dec 2026) | **~11.7** (538 over 46 days) |
| Distinct `[repeat::]` rules ever written | **11–12**, all inside standard Tasks English grammar; `every day when done` dominates (~1,550) |
| Open titles over 160 characters | **14 of 24** (max 470) — Morning review, Bank, Quarterly review, Email Jenika… |

The consequence is behavioral: because nothing under a recurring task survives
completion, Bryan has stopped putting anything there, and the procedure, `copy[…]`
templates, and `run:` chips are crammed into 300–470-character titles. The recipe has
nowhere to live; the history is an unlinked stack of bare `[x]` clones.

### Reliability gaps

All verified by the lead in both repos.

| # | Gap | Evidence |
| --- | --- | --- |
| **R1** | **Link-based closes silently end a series.** `rewriteTaskLineForLocalFallback` (task-status-cycler `050-picker-and-links.js`) writes `[x]` + close fields with no recurring guard and never spawns; the transcluded/Pomodoro-link path (`190-plugin-targets.js` ~507, `161`, `170`) routes through it. On the Rust side the recurring guards in `task_complete/tree.rs` (lines 517, 636) are gated on `RootPolicy::Explicit`, so **implicit embedded closes bypass them**: cdx reproduced `x!1` with a linked `[[sample#^weekly]]` flipping `*`→`x` in a `bob capture -d` preview with no warning and no spawn. The walk's own RECURRING notice teaches Ctrl+Shift+Enter, which sets up exactly this trap. |
| **R2** | **Cancel ends the series while the copy says otherwise.** Four nav refusals claim "cancelled with Obsidian Tasks so the next occurrence is handled" (`bob-navigation-hotkeys` `040`/`240`/`241`/`540`); Tasks never spawns on `[-]`; Alt+] cycling to `-` quietly kills the chore; there is no honest skip. |
| **R3** | **ID minting is note-local and will collide in `done/`.** `mint_block_id` (`capture_block_ids.rs:1017`) dedupes only against a caller-supplied note-local set; after archive moves `^pay-kelly` out, the next mint reuses it, producing `duplicate_block_id_in_done` and ambiguous inbound links. Latent today (no recurring row has an ID); any chain feature triggers it, so the fix must ship with this work. |
| **R4** | **A recurring close takes several undos.** The Tasks command write, the `closed_at` follow-up (`199f-tasks-command-instants.js`), freshness, and settle are separate undo steps; bolting a carry on as another follow-up would make it worse. |

Beyond the bugs, gem's audit catalogued **14+ deliberate refusal sites** — capture `!`
and Mac Capture `!`, Pomodoro `=x` close, Task Card cancel, relation
complete/cancel labels, merge, restore, the requirements close card — all saying some
version of "complete it in Obsidian so Tasks writes the next one."

## Critique and alternative approaches

*Is this a good idea? Would we take a different approach?*

**It is a good idea, and the right version of it is larger than the two bullets.** The
two checkboxes are symptoms of one architectural fact: nobody on Bob's side owns the
spawn, so every surface either patches after Tasks or refuses. Recurring tasks are
Bob's most frequent closes (~12/day) and the only tasks that cannot hold structure —
the current design punishes exactly the tasks Bryan invests the most structure in.

Taken literally, both bullets go wrong, so we adjust them
([Adjusted requirements](#adjusted-requirements)): "preserve task anatomy" as
copy-everything would smear logs, Gmail wires, and satisfied dependencies across
occurrences forever; "auto-link to previously completed task" applied uniformly would
mint ~4,300 IDs and link rows a year, 99.8% of them pointing at bare lines with nothing
to read.

Approaches we examined and would **not** take: waiting for upstream children support
(not planned); flipping `recurrenceOnNextLine` so children follow the new line for
free (unmanaged closes would smear the record forward, and repair could no longer
tell old rows from new); a hidden series/template object à la Things 3 (a second
place to maintain text and a new sync identity — with the open occurrence as the
template, editing the open row *is* editing the series); folding this into successor
offers (successors point forward to unblocked work; this chain points backward to
history); and folding in `^forever-tasks` (intraday counters are a different engine).

## Adjusted requirements

Every change is called out below.

| # | Original | Adjusted requirement | Justification |
| --- | --- | --- | --- |
| **A1** | *(implicit)* Tasks spawns, Bob patches | **Bob owns the recurring spawn** on every managed path; Tasks grammar stays verbatim on disk; unparseable or undated rules refuse loudly | [Who writes the spawn](#who-writes-the-spawn); post-processing cannot fix R1 or unlock CLI/Mac |
| **A2** | "Preserve task anatomy" / "pinned sub-bullets" | **The recipe travels, the record stays, routed by existing anatomy roles; `#once` opts a req or drawer out.** No per-line pin marker in v1 | [What carries forward](#what-carries-forward); copy-everything smears history; per-line pins tax the dominant case |
| **A3** | "Auto-link to previously completed task" | **Chain non-checklist spawns always; checklist spawns only with a record or explicit `^id`.** Inert relation `recurred from`, never a dependency, Task Link, or successor | [The chain](#the-chain); ~4,300 bare links/year otherwise |
| **A4** | *(new)* | **No close path may end a series or lose its steps silently**: link-based and embedded closes route through the planner; the Rust `RootPolicy::Explicit` guard gaps and the JS local fallback are closed | Fixes R1 — the most expensive failure in the feature's domain |
| **A5** | *(new)* | **Honest cancel**: Skip vs Stop gestures; refusing cycle-to-`-`; corrected copy in the four nav sites | Fixes R2 |
| **A6** | *(new)* | **Occurrence-dated, archive-aware IDs** for every mint on a recurring line | Fixes R3, which the chain would otherwise trigger |
| **A7** | *(new)* | **One write, one undo; a managed reopen reverses a pristine carry** (recipe returns, spawn and new chain entry go, minted ID stays) | Fixes R4 and protects the recipe from the delete-the-spawn idiom |
| **A8** | *(new)* | **Merge into a recurring task's req zone refuses** with a hint to target `#notes` | A merged one-off would recur forever under A2 (`!` break: new refusal code) |

## The contested calls resolved

The five reports split three ways on architecture and four ways on pinning. These are
the lead's resolutions with reasoning; each is also an answer the planning agent can
treat as the default.

### Who writes the spawn

**Bob owns it** (grk, gem position).

| Option | Backers | Fatal drawback |
| --- | --- | --- |
| **A. Tasks writes, Bob heals after** (post-save observer pairs the two lines, copies the template, adds the backlink) | mus | The healer cannot fix R1 at all — link-based closes never reach Tasks, so "healing" them means spawning, which makes Bob a spawner anyway. Healing is a second write (worse R4), asynchronous (the new occurrence is bare until it runs), and pairing by adjacency after the fact cannot reliably distinguish a paste, a sync replay, or an undo. CLI/Mac stay refused. |
| **B. Tasks computes in memory, Bob writes** (`apiV1.executeToggleTaskDoneCommand(line, path)` returns the pair; Bob composes one write) | cdx, cld | No date-math fork, which is real. But the API exists only inside Obsidian, so `bob capture !`, Mac Capture `!`, and the Rust `=x` Pomodoro close **stay refused forever** (`decisions:mac-capture-is-a-thin-client` requires spawn bytes to come from bob). It is also a version-sensitive adapter with the `[?]`→`[ ]` toggle caveat, needing its own parity testing — the "no fork" advantage is weaker than it looks. |
| **C. Bob-native recurrence engine** (pure Rust authority + JS twin, Tasks grammar verbatim on disk) | grk, gem | Must reimplement and keep parity with Tasks' date math. |

**Resolution: C.** The deciding facts:

1. Only a bob-side engine unlocks every surface — capture `!`, Mac, `=x`, Task Card —
   and fixes R1 at its root rather than per-path. Bryan's 09:16 note explicitly asks
   for the broader functionality, and the Mac thin-client decision makes B a dead end
   for half the surfaces.
2. The parity burden is small and boundable. The entire vault history speaks 11–12
   rules, all inside Tasks' documented English grammar. The engine implements the
   documented grammar (dailies/weekdays/weekly lists, monthly/yearly ordinals with
   Tasks' exact month-end and leap clamping, `when done`), is pure
   (`NaiveDate` in, lines out), and is pinned by golden fixtures generated from Tasks'
   own `Recurrence.next()` at 8.7.0. **Anything unparseable refuses loudly with the
   rule named — never guesses, never silently completes.** An undated recurring row
   refuses the same way (it already has a `recurring_undated` lint).
3. No double-spawn on managed paths: Bob writes `[x]` directly and never invokes a
   Tasks command, and a direct byte write does not trigger Tasks — that is precisely
   why the CLI refuses today. Raw checkbox clicks still make Tasks line-clone; that
   degraded path exists under **every** option and gets the same backstop
   ([The raw-click backstop](#the-raw-click-backstop)).
4. This is Bob's proven pattern (one Rust authority, JSON conformance vectors, pure JS
   twins byte-for-byte), the same shape as the anatomy classifier and close-field
   twins. The JS twin also gives zero-latency synchronous planning on Ctrl+Enter and
   works on mobile without a bob binary.

What survives from the losing options: mus's idempotent pair-matching logic becomes
the raw-click backstop; cld's Phase-0 parity spike becomes the engine's fixture
generator; the Tasks in-memory API remains available as a dev-time cross-check oracle,
never a runtime dependency.

```mermaid
---
title: "Which close paths reach Bob's one spawn planner?"
accTitle: "Recurring close path convergence"
accDescr: "Managed Obsidian closes, link-based closes, and capture or CLI or Mac closes all converge on one Bob recurrence planner that writes close, spawn, carry, and chain link in one transaction; raw Tasks clicks still line-clone and are repaired by a strict backstop or reported."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 10
    wrappingWidth: 140
---
flowchart TD
  OBS["`**Obsidian Done**<br/>Ctrl+Enter, walk`"]
  LINKED["`**Link-based Done**<br/>Pomodoro, transclusion`"]
  CLI["`**Capture, CLI, Mac**<br/>refused today`"]
  RAW["`**Raw Tasks click**<br/>checkbox, modal`"]
  PLAN["`**Bob recurrence planner**<br/>Rust authority, JS twin`"]
  WRITE["`**One atomic write**<br/>close, spawn, carry, chain`"]
  TASKS["`**Tasks line clone**<br/>children stranded`"]
  PAIR{{"`**Provable pair?**`"}}
  LINT["`**Report, never guess**<br/>stranded-recipe lint`"]
  OBS ==> PLAN
  LINKED -.->|"bug fix"| PLAN
  CLI -.->|"unlocked"| PLAN
  PLAN --> WRITE
  RAW --> TASKS
  TASKS -->|"hooks"| PAIR
  PAIR -.->|"yes: repair"| PLAN
  PAIR -->|"no"| LINT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class PLAN,WRITE focus
  class PAIR decision
  class LINT risk
  class PLAN proposed
  class WRITE proposed
  class PAIR proposed
  class LINT proposed
```

*Figure 1. Every managed close — Obsidian gestures, the link-based closes that
silently kill a series today, and the capture/CLI/Mac surfaces that refuse today —
converges on one Bob recurrence planner (dashed = proposed) that writes the close, the
spawn, the carried recipe, and the chain link in a single transaction; a raw Tasks
click still line-clones and is repaired by the strict hooks backstop only when the
pair is provable, otherwise reported. Converging arrows mean "any path." Rendered with
mermaid-cli 12.0.0 under the PDF config: 845.7 × 1002 px, 77.2% fit.*

### What carries forward

**Role-based move, no pin marker in v1** (gem/cld position).

The pinning proposals ranged from explicit per-line `📌` (cdx, mus), through `#pin` by
species (grk) and a dedicated `**Pinned**` drawer (cld), to a fully implicit role
split with a `#once` opt-out (gem). **Resolution: the implicit role split.** Bob's
anatomy classifier (`decisions:task-block-anatomy`) already knows which rows describe
the chore and which describe one sitting; making Bryan pin each step would put
ceremony on the dominant case (a checklist), and the census shows all usage is
prospective — there is nothing existing to annotate. This is a deliberate
reinterpretation of "pinned sub-bullets," called out as adjustment **A2** in
[Adjusted requirements](#adjusted-requirements): the role is the pin. A per-line pin
gesture can be added additively later if Bryan repeatedly wants a single standing
sentence outside any drawer (the reopen trigger).

| Role (existing classifier) | At completion | Why |
| --- | --- | --- |
| Requirement subtree, untouched `[ ]` | **moves** to the new occurrence | Steps are the recipe; met-is-derived means an untouched req under a Done owner carries no occurrence information (`decisions:task-reqs-are-met-with-their-task`) |
| Requirement with drop `[-]` / carry `[>]` | stub **stays** as record; fresh `[ ]` copy **moves** | "Skipped this time" is the audit-worthy delta; deleting the line is how a step leaves the recipe permanently |
| Requirement tagged `#once` | **stays**, whatever its state | Explicit one-off ("Include holiday bonus"); must not haunt January |
| Named drawer (`**Template**`, `**Runbook**`, `**Info**`, …) | **moves** (unless `#once`) | Deliberate standing reference sections; names stay verbatim (`decisions:drawers-keep-their-names`) |
| `**Notes**` drawer and loose notes | **stay** | The occurrence's journal — exactly what the three real historical child-bearing closes were |
| Open nested `#task` subtask | **moves** (with notice) | Live work; also avoids the archive's `open_subtask` hold |
| Closed subtasks, Gmail wires, `DEPENDS ON`/`BLOCKS`/`MOVED`/`LINKED FROM`, other `LINKS`, all five logs | **stay** | Per-occurrence history; a copied wire re-watches an old thread, a copied satisfied dependency re-blocks the chore |

**Move, not copy** (gem/cld over cdx/mus/grk): copying the recipe onto every closed
daily row would add ~20,000 boilerplate lines a year to `done/gtd_daily_done.md` and
mint a `(💬 mentions)` mirror per occurrence for every step that links another note.
The closed record stays a lean delta — its notes, logs, stubs, and `#once` reqs — and
the one-write undo plus the reopen reversal ([Undo and recovery](#undo-and-recovery))
covers the accidental-close risk cdx worried about. Copy hygiene: moved rows keep their
IDs; reset copies drop IDs and req birth minutes; carried rows land in tidy zone order.

### The chain

**A `recurred from` relation, dated immutable IDs, scoped linking.**

**Representation.** cdx and grk proposed a new frozen managed-line kind
(`⟲ PREVIOUS:` / `🔁 LAST TIME:`); cld, gem, and mus proposed a relation label.
**Resolution: relation** — `🪢 **LINKS:** recurred from [[…#^id]]` with named inverse
`recurred to`. The anatomy registry is closed, so a new managed kind costs a registry
entry, shared vectors in Rust and every twin, and a glyph; the relation reuses archive
link repair, the reconcile-owned `LINKED FROM` mirror, chips, and inverse machinery
for free, and "relations are history" is already the house rule. cdx's legitimate
worries are handled narrowly: the label gets no commit effect, is never a Pomodoro
Task Link or dependency, and is hidden from the relation picker's default suggestions.

**IDs (fixes R3).** The closed occurrence **keeps its ID immutably**; moving an ID
forward would repoint today's struck Pomodoro links at next month's open task and
block dependents forever (gem's table was decisive here, and no researcher disagreed
with immutability). Every ID Bob mints on a recurring line is occurrence-dated —
`^<stem>-YYYYMMDD` (e.g. `^pay-kelly-salary-20261201`), stem-stripped so suffixes
never accumulate, deduplicated against **the note and its paired `done/` archive**
(`-2`, `-3` on collision). Minting is silent, inside the same close edit — an explicit,
documented exception to interactive ID confirmation, like mention IDs.

**Scope.** cdx and grk linked every spawn; cld linked only occurrences that left a
record; gem linked non-checklist tasks plus opt-in checklists. **Resolution: link when
the task is non-checklist, or when a checklist occurrence left a record (or carries an
explicit `^id`).** Non-checklist chores (~40 closes/year) get an unconditional,
predictable chain — Bryan's literal ask. Daily `Brush teeth` rows stay single bare
lines — no ID, no link row, no archive bloat — except the day one left a note, which
is exactly the day worth finding again. Config escape hatch `recur.auto_link:
smart | all | non_checklist | off` (default `smart`, the rule above).
[The smart-linking diagram](#figure-smart-history-links) traces which closes earn a link
back and whether the closed task keeps its existing ID or gets a dated, archive-checked
one.

<div id="figure-smart-history-links">

```mermaid
---
title: "When would a recurring task link back?"
accTitle: "Proposed smart linking for recurring tasks"
accDescr: "A checklist row needs a record or explicit ID to qualify. Other tasks always qualify. Either route uses the closed task's existing ID or an archive-checked dated ID. Both link directions are repaired on archive."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 22
    wrappingWidth: 240
---
flowchart TD
  A{{"`**Checklist task?**`"}}
  B{{"`**Record or explicit ID?**`"}}
  C{{"`**Closed task has ID?**`"}}
  D["`**Bare checklist row**<br/>No ID or link`"]
  E["`**Keep existing ID**<br/>On the closed task`"]
  F["`**Mint dated ID**<br/>Check note and archive`"]
  G["`**Next task links back**<br/>Archive repairs both directions`"]
  A -.->|"Yes"| B
  A -.->|"No"| C
  B -.->|"No"| D
  B -.->|"Yes"| C
  C -.->|"Yes"| E
  C -.->|"No"| F
  E -.-> G
  F -.-> G
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class A,B,C decision
  class E,F focus
  class D,G outcome
  class A,B,C,D,E,F,G proposed
```

_Only bare checklist rows would skip the history link under the smart default, and either incoming path suffices at each join._

</div>

**Display.** Every occurrence of a chore has the same title, so the chip is
date-anchored, not title-anchored: `↗ recurred from [✓ Dec 1]` (or `[⊘ Dec 1 ·
skipped]`), hover showing the close minute and the newest note; the mirror side reads
`↙ recurred to [? Jan 1]`. Clicking jumps to the record even after archive. With
plugins off it is a plain aliased block link.

### The smaller calls

- **Birth minutes on the spawn: stay date-only.** grk proposed stamping `created_at`
  on the spawn once Bob writes it; gem and cdx kept it date-only. The decision record
  (`decisions:task-lines-carry-birth-and-close-minutes`) is explicit that recurring
  births are date-only, and the reason does not fully die: a later raw-click Tasks
  spawn would clone the companion as a lie. Keep date-only in v1; revisit with a
  superseding decision record once the backstop has proven itself. `closed_at` on the
  closed row continues exactly as today, now inside the single transaction.
- **Cancel: Skip vs Stop, explicitly.** grk's "cancel of this sitting spawns the
  next" is rejected — it contradicts the accepted walk decision (cancel-through-Tasks
  is a legitimate series exit) and silently changes semantics. Instead (gem): Task
  Card `x` on a recurring row opens a two-mode stage — **Skip this occurrence**
  (default: `[-]` + Cancel Log reason, recipe carries, next occurrence spawns, chip
  shows `⊘ skipped`) and **Stop repeating** (`[-]` + `🛑 series ended` log, no spawn,
  anatomy stays as final record). A bare Alt+] cycle to `-` on a recurring row
  **refuses** with a notice naming the two gestures, and the four misleading notices
  get honest copy (fixes R2).
- **Requirements close card: stays skipped on recurring owners in v1** (grk, cdx over
  gem). Reqs travel automatically and met-is-derived; drop/carry can be authored on
  the row before closing. The 21 daily rows keep their zero-friction Ctrl+Enter
  unconditionally. gem's recurring-aware close card is a follow-up, not v1.
- **Checklists and the walk: unchanged.** PRE/POST rows carry the same way but keep
  their groups, `decisions:ctrl-enter-leaves-pre`, the RECURRING tier, and no
  stamping (`decisions:recurring-occurrences-walk-when-due`). The spawn is never an
  implicit Pomodoro pick, and the chain is never a successor offer
  (`decisions:unblocked-tasks-are-offered` is untouched — it governs forward links to
  unblocked work; this is an inert backward history edge).

## Design essentials the plan should carry

### Spawn line rules

Closing N → spawning N+1.

N keeps: status `[x]`/`[-]`, all dates as executed, `[completion::]`/`[cancelled::]`,
witnessed `[closed_at::]`, its `^id`, `[id::]`/`[dependsOn::]` (dependents unblock
through existing recovery). N+1 gets: `[?]` if the next earliest date is future else
`[ ]`; dates shifted by the engine (reference `due > scheduled > start`;
`when done` based on the gesture clock); `[created:: today]` (date-only,
[The smaller calls](#the-smaller-calls)); `[repeat::]`, tags, `[type::]`,
`[priority::]` preserved verbatim; **stripped**: `fresh`, `keeps`, `unblocked`,
`created_at`, `closed_at`, `completion`, `cancelled`, `id`, `dependsOn`,
`#prj_is_blocked`, `#awaiting_reply` (fixes the `dev.md:189`-class leaks at the
source). Spawn lands **above** the closed row, matching today's order and the freshness
CL10 assumption. Settle, successor offers, link retirement, and walk advancement run
once, exactly as today.

### Worked example

This is gem's example, on the real `recur.md` Jenika task.

One close turns a 280-character title-wall workflow into: an open Jan 15 occurrence
carrying the two standing reqs, the `**Template**` drawer (Gmail thread + copy chip),
and `🪢 LINKS: recurred from [[#^jenika-meds-20261218]]`; and a closed Dec 18 record
keeping the `#once` req, the Notes entry ("Sent at 9am; asked for 90-day option"), the
Schedule Log, and its mirror `LINKED FROM … (recurred from)`. Seven days later the
archive moves the record to `done/recur_done.md` and repairs both link sides with
zero changes to `bob task archive`. See `recurring_task_continuity__gem.md` §3.2 for
the full before/after bytes.

### Undo and recovery

Immediate Ctrl+Z restores the exact original block (one transaction, including the
absence of a newly minted ID where none was needed). A managed reopen on the closed
row reverses a **pristine** carry in one write; if the spawn was edited, Bob leaves it
and says so. A repeated key on the same snapshot, a changed buffer, or a duplicate ID
must never produce a second spawn (per-gesture guard, compare-and-replace). After
sync, duplicate heads, cycles, and invalid targets surface as diagnostics — never
auto-deleted. Cross-note closes go through preimage-checked `vault.process`; a refused
recurring plan returns a distinct handled failure so no caller falls through to the
local checkbox writer. [The undo-or-reopen diagram](#figure-undo-or-reopen) separates
the two recovery gestures: Ctrl+Z restores the exact block, while a managed reopen
branches on whether the spawn was edited.

<div id="figure-undo-or-reopen">

```mermaid
---
title: "How would Bob undo or reopen a recurring task?"
accTitle: "Proposed recovery after a recurring task closes"
accDescr: "Immediate undo restores the exact original. A managed reopen leaves an edited next task intact and says so. Otherwise it reverses the move, removing the new task and link but keeping any minted ID."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 20
    wrappingWidth: 240
---
flowchart TD
  Q{{"`**Which recovery action?**`"}}
  Z["`**Restore original block**<br/>Remove any new ID`"]
  EDIT{{"`**Next task edited?**`"}}
  KEEP["`**Keep edited task**<br/>Notify the user`"]
  BACK["`**Reverse in one write**<br/>Return the recipe<br/>Remove next task and link<br/>Keep any new ID`"]
  Q -.->|"Immediate Ctrl+Z"| Z
  Q -.->|"Managed reopen"| EDIT
  EDIT -.->|"Yes"| KEEP
  EDIT -.->|"No, still pristine"| BACK
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class Q,EDIT decision
  class KEEP focus
  class Z,BACK outcome
  class Q,Z,EDIT,KEEP,BACK proposed
```

_Undo would restore the original block, while reopening would return the recipe only if the next task remained untouched._

</div>

### The raw-click backstop

Strict and idempotent.

During the 15-minute hooks, Bob repairs an unmanaged Tasks spawn **only** when the
pair is provable: adjacent lines at the same indent, matching rule and normalized
description, spawn `created` equal to record `completion`, spawn bare of recipe rows
while the record still holds them. It then applies the same planner (move the recipe,
mint the dated ID, write the chain per scope). Anything else becomes a
`recurring_recipe_stranded` finding in tidy/health naming both lines — report, never
guess. Companion lints: `recurring_invalid_rule` (rule Bob cannot parse — catches
surprises before close time) and `recurring_stale_fields` (leaked
`fresh`/`keeps`/`unblocked`/`created_at`, flagging `dev.md:189` on day one); tidy
learns to strip the leaked fields.

### Beauty

Calm, monochrome, high-signal, per the existing mark grammar: short titles again once
chips and steps become children; the date-anchored chain chip beside the existing
recurrence mark in the same quiet ink; a small repeat notch on traveling drawers'
tray marks and a muted `once` pill for `#once` (display-only, bytes unchanged,
caret-reveal, fine with plugins off); one-line close notice in the walk's tone —
`Done · next Fri, Jan 1 — 2 steps and Template came along · ↩ Dec 1 kept 1 note`; a
bare chore shows only `Done · next tomorrow`. Task Card header gains
`↻ monthly · 1st · next Jan 1 · last ✓ Dec 1`, computed live from the relation index.

### What else ships

Per Bryan's 09:16 "think hard" note:

- **Task Card `r` (Repeat stage)** — `r` is unbound today; presets, shorthand
  (`28d`, `30d!`, `mon,fri`, full Tasks English), live next-3-runs preview, `when
  done` toggle with plain-English subtext, Ctrl+D to stop repeating. Phase 2.
- **Capture `%r<spec>`** — line-owned directive sharing the same shorthand parser;
  Mac gets it through the existing JSON wire with zero Swift grammar
  (`decisions:capture-task-directives-are-line-owned`,
  `decisions:mac-capture-is-a-thin-client`). Phase 3.
- **Overdue fixed-cadence catch-up** — when the computed next date is still past,
  offer "step once" (default, deterministic) vs "fast-forward past missed runs" with
  the skipped dates named. Softens the walk decision's known cost without touching
  walk rules. Phase 2–3.
- **One-time title rewrite** — offer an agent-assisted, reviewed unpack of the 14
  long titles into title + reqs + drawers. Never automatic; no migration is required
  (zero recurring rows have children today).

## Out of scope

Say so in the plan so the epic does not accrete.

`^forever-tasks` (intraday counters); a series master object or `[series::]` field;
streak counters as stored fields (derivable from the chain later); nested recurrence
(a subtask with its own `repeat` under a recurring parent → copy the shell without
the rule + lint); teaching Tasks to copy children; vault-wide automatic title
rewriting; `#awaiting_reply` holds on recurring lines (flag for the Gmail owner);
mobile/third-party raw edits beyond the backstop.

## Open questions with recommended defaults

1. **Spawn ownership** → **Bob-native engine**
   ([Who writes the spawn](#who-writes-the-spawn)). Fallback if Bryan overrules:
   option B (Tasks-in-memory) covers Obsidian-only surfaces; keep the refusals
   elsewhere.
2. **[What travels](#what-carries-forward)** → **reqs + all named drawers except
   Notes, `#once` opt-out**. Alternative: only a `**Pinned**` drawer travels (cld) —
   choose this if implicit drawer travel ever surprises.
3. **Move vs copy of the recipe** → **move**; closed records stay lean deltas.
4. **[Link scope](#the-chain)** → **`smart`** (non-checklist always; checklist with
   record or explicit `^id`); configurable.
5. **Relation label** → **`recurred from` / `recurred to`** (matches the two-word
   relation style; `repeats` reads ambiguously, `previous` collides with ordinary
   speech).
6. **ID format** → **`^<stem>-YYYYMMDD`**, stem-stripped, archive-aware dedupe.
7. **Skip/Stop in the main epic** → **yes** (phase 2); until then cancel paths refuse
   with honest copy (phase 1).
8. **Birth minute on the spawn** → **date-only stands**; revisit via a superseding
   decision record after the backstop proves itself.
9. **Close card on recurring owners** → **stays skipped in v1**.
10. **Phasing** → core engine + carry + chain + R1–R4 fixes as one epic
    (phases 0–2); backstop + lints + `%r` trail immediately (phase 3); title rewrite
    last and manual.

## Phased roadmap

- **Phase 0 — parity spike (hours).** Generate golden vectors from Tasks 8.7.0's own
  `Recurrence.next()` and the installed `set-status-symbol-to-x` behavior for the
  11–12 live rules plus documented edges (month-end clamp-and-stick vs skip, leap
  days, `when done` early/late, multi-date offsets, both insertion orders). Freeze as
  `tests/fixtures/task_recur/vectors.json`.
- **Phase 1 — bob-cli.** `src/native/task_recur/` (`rule.rs` date engine, `spawn.rs`
  block planner over `task_anatomy`); occurrence-dated archive-aware minting;
  `recurred from`/`recurred to` inverse pair; unlock `capture/task_complete.rs`,
  `capture_completable_tasks.rs`, `task_complete/tree.rs` (close the
  `RootPolicy::Explicit` guard gaps), relation complete labels; A8 merge refusal;
  `docs/recurring-tasks.md` contract page. Changed public capture outcomes and the
  new refusal code are compatibility decisions — mark `!` per the release train; no
  version or CHANGELOG edits.
- **Phase 2 — bob-plugins (then `bob plugins sync`).** JS twin on shared vectors
  (ledger-tools api, e.g. `api.taskRecur` v1); cycler switches managed, link-based,
  and transcluded recurring closes to one atomic transaction composed with settle;
  reopen reversal; honest cancel copy + Skip/Stop stage; date-anchored chips and
  anatomy marks; Task Card `r`; catch-up choice. Mac inherits completion via bob's
  JSON; watch the exact-SHA macOS CI run if any capture contract shifts.
- **Phase 3 — backstop + capture.** Strict-pair hooks repair;
  `recurring_recipe_stranded`, `recurring_invalid_rule`, `recurring_stale_fields`
  lints; tidy field-stripping; Capture `%r` (CLI + thin Mac).
- **Phase 4 — optional.** Reviewed title unpack; `bob task history <ref>` chain walk;
  recurring-aware close card if wanted after living with it.

**Pilot bar** (cdx): run a week on three real shapes — one bare daily PRE, one
chip-heavy review, one overdue fixed-date chore — with zero mistaken history links,
duplicate heads, lost next tasks, or retyped instructions.

**Memory work for the implementing epic** (via `/sase_memory_write`): one new
decision record (Bob owns the recurring spawn: writer, recipe/record split, chain
label and scope, Skip/Stop, dated IDs) citing `decisions:task-block-anatomy`,
`decisions:task-reqs-are-met-with-their-task`, `decisions:drawers-keep-their-names`,
`decisions:recurring-occurrences-walk-when-due`,
`decisions:task-lines-carry-birth-and-close-minutes`,
`decisions:unblocked-tasks-are-offered`, `decisions:mac-capture-is-a-thin-client`,
`decisions:capture-task-directives-are-line-owned`; plus glossary terms for the
recipe/record/chain vocabulary.

## Evidence

Lead verification this session: installed Tasks 8.7.0 `manifest.json`/`data.json`
(status table, `recurrenceOnNextLine`, API presence in `main.js`); bob-cli @
`93eeda0d` (`task_complete/mod.rs:69`, `tree.rs:168/178/517/636`,
`capture_block_ids.rs:1017`); bob-plugins @ master
(`task-status-cycler/src/050-picker-and-links.js` `rewriteTaskLineForLocalFallback`,
`190-plugin-targets.js` transcluded route); independent vault census (24 open —
21/2/1 — zero children, zero IDs, ~1,580 closed); decisions roster plus the six
strands above.

Source reports in this directory, each with its own full evidence index:
`recurring_task_continuity__cdx.md` (interaction design, in-memory pair mechanics,
capture loss-path reproduction, acceptance tests),
`recurring_task_continuity__cld.md` (census depth, R1–R4, recipe/record frame,
backstop pairing rules, reopen reversal),
`recurring_task_continuity__grk.md` (Bob-owns-spawn case, product-pattern survey,
decision ledger),
`recurring_task_continuity__mus.md` (single-spawner risk analysis, idempotency bar,
refusal-site inventory),
`recurring_task_continuity__gem.md` (refusal audit, disposition matrix, ID
immutability analysis, lifecycle gestures, worked example). Prior research:
`research:202611/task_reqs_design/task_reqs_design__final.md`,
`research:202611/explicit_micro_tasks/explicit_micro_tasks__final.md`.
