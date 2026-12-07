# Work `^mv-v1-draft-to-prj`? Yes — but seed the tasks before you press the hotkey

> **Research query:** Is working the `^mv-v1-draft-to-prj` task in `~/bob/sase_blog.md` a
> good idea, and what is the best way to structure this new project into tasks?

![Infographic: SASE blog v1 as a child project — why a child project, why scope comes first, the decide, speak, finish phases, the one-sitting promotion steps, and how to protect the finish line](sase_blog_v1_project_structure_infographic.png)

## Bottom line

**Yes — all five researchers endorse a leaf child project, and so do I. But the hotkey
is the last 10% of the task.** `^v1-draft` has no requirement children today, so
pressing `Ctrl+Shift+Alt+N` now would mint an empty `## Tasks` section — a new
container with none of the uncertainty resolved. Spend one sitting doing the move
properly (see the [execution checklist](#execution-checklist-for-one-sitting)), in this
order:

1. **Seed ~8 requirements under `^v1-draft`** (`Ctrl+]`). Promotion converts outer
   requirements into real `## Tasks` rows losslessly (`docs/projects.md` §"Promotion
   moves the boundary one level").
2. **Close `^mv-v1-draft-to-prj` right before promoting.** Promotion *carries* the
   source's Depends-On line onto the new `^prj` ([verified below](#verified-mechanics)),
   and a carried open prerequisite blocks the whole project — every resident gets
   `#prj_is_blocked` and a Blocked project offers no successors.
3. **Promote, run the post-checks, and start the anchor pass in the same sitting** —
   the strongest guard against this becoming the fourth planning loop.

The real risk is not the project; it is the grain of the tasks inside it. Every past
batch that created prose tasks *before* deciding scope died: 7 of 7 zero-draft section
tasks cancelled, then all 35 per-record tasks in `sase_blog_drafts` cancelled on
Dec 6. The one batch shaped as bounded conversions (`sase_blog_annotations`, 17 tasks)
finished in 2 days. Across the vault, your 52 completed projects have a **median of 4
tasks**; your largest cancelled project is `sase_blog_drafts` with 36. So: section-group
tasks, never per-record tasks, and dictation tasks minted only after triage says what
survives (see [the task structure](#the-task-structure)).

## What the move actually changes

```mermaid
---
title: "What does working ^mv-v1-draft-to-prj change?"
accTitle: "Dependency graph before and after promoting v1-draft to a project"
accDescr: "Today the PLAN task blocks v1-draft, one blocked checkbox that blocks intro-v1, the SASE paper reference, and the launch and pre-blog projects. After promotion, a leaf project named sase_blog_v1_draft holds the drafting tasks and the intro; launch and pre-blog wait on its prj line; the paper reference is detached."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 14
    wrappingWidth: 185
---
flowchart TD
  subgraph TODAY["Today: one Blocked checkbox inside sase_blog"]
    MV["`**^mv-v1-draft-to-prj**<br/>PLAN task, Next`"]
    V1["`**^v1-draft**<br/>One checkbox, Blocked`"]
    DOWN["`**launch + pre-blog**<br/>32 tasks wait on it`"]
    INTRO["`**^intro-v1 bug**<br/>Launch unblocks before intro`"]
    PAPER["`**SASE paper ref bug**<br/>Circular block`"]
    MV -->|"blocks"| V1
    V1 -->|"blocks"| DOWN
    V1 -->|"blocks"| INTRO
    V1 -->|"blocks"| PAPER
  end
  subgraph AFTER["After: leaf project sase_blog_v1_draft"]
    PRJ["`**^prj + sitting tasks**<br/>Ready cap 5, keep-moving offers`"]
    INTRO2["`**^intro-v1 moved inside**<br/>Written last, before ^prj closes`"]
    DOWN2["`**launch + pre-blog**<br/>Wait on the finished v1`"]
    PAPER2["`**SASE paper ref**<br/>Detached, read anytime`"]
    PRJ -->|"contains"| INTRO2
    PRJ ==>|"^prj blocks"| DOWN2
  end
  TODAY -.->|"seed requirements, close PLAN task, promote"| AFTER
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class MV,V1,DOWN focus
  class INTRO,PAPER risk
  class PRJ,INTRO2,DOWN2,PAPER2 outcome
  class PRJ proposed
  class INTRO2 proposed
  style TODAY fill:none,stroke:#6B7280
  style AFTER fill:none,stroke:#2E7D4F
```

*Figure 1. One PLAN task gates the whole essay: `^v1-draft` blocks 32 open launch and
pre-blog tasks, and it carries two dependency bugs worth fixing during the move —
`^intro-v1` sits outside the milestone (launch would unblock before the intro exists)
and the Hassan SASE paper is circularly blocked on the draft that cites it. After
promotion the paper node is deliberately edge-free: its dependency is dropped.
Rendered 781 × 1140 px, fit 78.3%, Mermaid CLI 12.0.0 under the Highlights PDF config.*

### Verified mechanics

Verified against bob-cli `docs/projects.md` and bob-plugins
`667-plugin-project-promotion.js` and `111-project-seed-reqs.js`:

- `Ctrl+Shift+Alt+N` on `^v1-draft` creates `sase_blog_v1_draft.md` with
  `parent: "[[sase_blog]]"` — a **leaf** project, since `sase_blog` keeps
  `root: true`. Leaf projects fire keep-moving successor offers when you close a
  sitting's last Task Link; the root `sase_blog` never does. Time still rolls up to
  `sase_blog`, and the leaf gets its own 5-task Ready cap
  (`decisions:note-ready-cap-counts-the-lane`).
- Outer requirements become open `## Tasks` rows; nested requirements stay
  requirements. A task with **no** requirements promotes to an *empty* `## Tasks`.
- The managed **Depends-On line moves onto `^prj`** (gem's report claimed it is
  stripped; the doc contract at `docs/projects.md` and the plugin's own §22 comment —
  "promotion preserves Depends-On" — say otherwise). Hence: close the PLAN task first
  and prune the stale closed links (`done` entries, cancelled `sase_blog_drafts#^prj`)
  so the project seeds Ready, not Blocked (`decisions:projects-block-from-prj-line`).
- Inbound `#^v1-draft` links are rewritten to `sase_blog_v1_draft#^prj`, so launch,
  pre-blog, `^intro-v1`, and the paper ref re-point automatically.
- The generated `🧱 BLOCKS:` mirror child is **not** filtered by the forward seed
  (gem's find, confirmed in source: only dependency lines are excluded from the child
  conversion), so a stale copy lands in the new note's `## Notes`. Delete that one line
  after promoting.
- The same hotkey on `^prj` reverses the whole move, so the experiment is cheap.

## The task structure

**Decide, then speak, then finish.**

```mermaid
---
title: "What goes in the new project, and in what order?"
accTitle: "Three-phase task structure for sase_blog_v1_draft"
accDescr: "Phase 1 decides: an anchor pass then four section-group sweeps covering all 73 records. A spine-gate task locks the essay order and mints the surviving dictation tasks. Phase 2 speaks: grouped dictations in energy order with a mid-point checkpoint. Phase 3 finishes: read-aloud rewrite, intro written last, agent verification, then closing the prj line unblocks launch and pre-blog."
config:
  flowchart:
    rankSpacing: 10
    nodeSpacing: 12
    wrappingWidth: 148
---
flowchart TD
  subgraph DECIDE["Phase 1 · Decide — no prose, ~6 sittings"]
    direction LR
    AP["`**Anchor pass**<br/>~15 anchors + worked example`"]
    SW["`**4 section sweeps**<br/>73 records: fold, later, cut`"]
    AP --> SW
  end
  GATE{{"`**Spine gate**<br/>Lock order, mint dictation tasks`"}}
  subgraph SPEAK["Phase 2 · Speak — ~8 sittings"]
    direction LR
    D1["`**Dictate groups 1-2**<br/>Energy order, 4-part beats`"]
    CP{{"`**Checkpoint**<br/>Re-weigh anchors`"}}
    D2["`**Dictate groups 3-4**<br/>Flip records to placed`"]
    D1 --> CP --> D2
  end
  subgraph FINISH["Phase 3 · Finish — ~4 sittings"]
    direction LR
    RW["`**Read-aloud rewrite**<br/>Whole body`"]
    IN["`**Intro, written last**<br/>Moved-in ^intro-v1`"]
    VER["`**Agent verify lane**<br/>Checks only, no prose`"]
    PRJ["`**Close ^prj**<br/>Unblocks launch + pre-blog`"]
    RW --> IN --> VER ==> PRJ
  end
  DECIDE -->|"no seed left"| GATE
  GATE -.->|"mints survivors"| SPEAK
  SPEAK -->|"all placed"| FINISH
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class AP,SW,RW,IN,VER focus
  class D1,D2 focus
  class D1 proposed
  class D2 proposed
  class GATE,CP decision
  class PRJ outcome
  style DECIDE fill:none,stroke:#C77C02
  style SPEAK fill:none,stroke:#3B78C2
  style FINISH fill:none,stroke:#2E7D4F
```

*Figure 2. Roughly 18 sittings in three phases. Every arrow means "unblocks", and a
phase arrow means all of the phase's tasks must close. Dashed dictation tasks are
deliberately **not created today** — the spine gate mints only the groups that survive
triage, so no task ever asks for prose whose scope is undecided. The lane stays at or
under the 5-task Ready cap through every phase. Rendered 856 × 1109 px, fit 76.3%,
Mermaid CLI 12.0.0 under the Highlights PDF config.*

**Phase 1 — Decide (~6 sittings, zero prose).** First an anchor pass: mark the ~15
verdict-sheet anchors (9 pre-picked + the consensus adds such as
`agents_are_single_turn`, `plan_mode_is_a_gate`, `glossary_and_decisions_memory_webs`,
`the_machine_is_the_bottleneck`) and create the tracks/subtracks worked-example record
(the moved-in `^tracks-subtracks`). Anchors come first so that any sweep can name a
fold's host even when the host lives in another group. Then four balanced sweeps over
all 73 `seed` records (every one is still `seed`):

| Sweep | Album sections | Records |
| --- | --- | ---: |
| Framing & close | `intro`, `how_i_use_sase`, `not_ready`, `close` | 13 |
| Core pitch | `what`, `macros`, `the_agent_cli`, `memory` | 20 |
| Runtime | `turn`, `gate`, `tui` | 14 |
| Workbench & future | `plan`, `project`, `automation`, `future` | 26 |

Sweep rules: react to the triage ref's verdict sheet, one `bob records update` per
record, **every fold names a host note** (and moves `section:` if the host lives
elsewhere), a record torn between anchor and fold becomes a fold, and a fold with no
natural host becomes `later` or `cut` — do not blanket-fold the ten `future` records.
Done = no `seed` left in the group. [The fold-routing diagram](#figure-fold-host-routing)
traces the branch each fold candidate takes: no natural host means `later` or `cut`,
and a host in another section means moving `section:` as well.

<div id="figure-fold-host-routing">

```mermaid
---
title: "Proposed sweep rule: where does a fold go?"
accTitle: "Handling uncertain folds and missing or cross-section hosts"
accDescr: "An uncertain anchor-or-fold record is treated as a fold candidate. If there is no natural host it becomes later or cut. Otherwise name the host note, and move the section if the host is in another section."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 18
    wrappingWidth: 190
---
flowchart TD
  CANDIDATE["`**Fold candidate**<br/>Includes anchor-or-fold uncertainty`"]
  HOST{{"`**Natural host available?**`"}}
  SECTION{{"`**Host in another section?**`"}}
  DROP["`**Later or cut**<br/>No natural host`"]
  FOLD["`**Fold**<br/>Name the host note`"]
  MOVE["`**Fold**<br/>Name host; move section`"]
  CANDIDATE -.->|"check host"| HOST
  HOST -.->|"No"| DROP
  HOST -.->|"Yes"| SECTION
  SECTION -.->|"No"| FOLD
  SECTION -.->|"Yes"| MOVE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class CANDIDATE focus
  class HOST,SECTION decision
  class DROP,FOLD,MOVE outcome
  class CANDIDATE,HOST,SECTION,DROP,FOLD,MOVE proposed
```

_Treat anchor-or-fold uncertainty as fold; name its host, move section when needed, and use later or cut when no host fits._

</div>

**Spine gate (1 Blocked task, created now).** `bob albums sync`; read the anchor track
top to bottom; write the one-line thesis; re-sequence `sase_blog_contents.md` in
teaching order and dissolve headings with no anchors; then mint the surviving dictation
tasks (~4 flat tasks, no internal deps).

**Phase 2 — Speak (~8 sittings).** Grouped dictations in energy order, each anchor as
four beats (pain → SASE's answer → one episode → trade-off), gaps marked `[VERIFY: …]`,
covered records flipped to `placed` before leaving. One mid-point checkpoint re-weighs
anchors with `bob prose outline` word counts — the only planned re-deciding moment.

**Phase 3 — Finish (~4 sittings).** Read the whole body aloud and rewrite; then write
the intro last (pride paragraph, stats caveat, promise sentence, Getting Started link);
then one agent verification lane — resolve `[VERIFY]` tags against HEAD, re-derive the
stats, check terminology — with **no prose edits by agents**, ever. Closing the last
task surfaces `^prj`; closing `^prj` unblocks launch and pre-blog together.

**Finish line, as requirements under `^prj`** (never as dependencies — a `^prj` that
depends on its own residents deadlocks the project):

```markdown
- [ ] #task #prj Finish full v1 draft of blog post in [[sase_blog_contents]]! #hide ^prj
	- [ ] No seed, anchor, or fold records left in [[sase_blog_zettel]] (all placed, later, or cut)
	- [ ] Whole draft, including intro, read aloud end-to-end
	- [ ] Claims verified against HEAD or listed as [VERIFY] markers
```

Add one standing rule to the project note: **a new idea becomes a dated note on an
existing record, never a 74th seed.** The album freeze has already slipped twice.

## Where each existing `sase_blog` task goes

| Task | Action |
| --- | --- |
| `^mv-v1-draft-to-prj` | Close right before pressing the hotkey (see [mechanics above](#verified-mechanics)). |
| `^tasks-groups` | Close once the sweeps exist — they are its answer. |
| `^tracks-subtracks` | Move in (`Ctrl+Shift+M`); it is the worked-example half of the anchor pass. |
| `^mark-future-records` | Merge into the workbench & future sweep, softened to "triage, don't blanket-fold". |
| `^one-bob-e2e-feature` | Cancel as superseded — the tracks/subtracks decision already answers it. |
| `^managed-agent-record` | Cancel or park as a dated note on `interfaces`; your own work log doubts it. |
| `^intro-v1` | Move in as the Phase 3 intro task. **First replace its dependency** (now rewritten to the new `^prj`) with one on the read-aloud rewrite — a resident depending on its own `^prj` is a guaranteed deadlock. |
| `^ref-agentic-software-engineering` | Keep in `sase_blog`; drop its `^v1-draft` dependency (circular — the intro cites it). |
| `^ref-sase-blog-zettel-anchor-fold-triage`, `^ref-sase-blog-zettel-261206` | Keep in `sase_blog`; the verdict sheet is what the sweeps react to. |
| `^ref-beyond-the-agent-harness` | Keep in `sase_blog` as an optional citation read. |
| `## Notes`, Screenshots, Later Posts | Leave in `sase_blog`; they are evidence the sweeps attach to hosts, not tasks. |

## Execution checklist for one sitting

1. Seed the Phase 1 + gate + Phase 3 requirements under `^v1-draft` with `Ctrl+]`
   (anchor pass, 4 sweeps, spine gate, rewrite, agent lane — the gate and finish rows
   get their `DEPENDS ON` links after promotion with `Ctrl+Shift+B`).
2. Prune `^v1-draft`'s Depends-On line: remove the two `done/` links and the cancelled
   `sase_blog_drafts#^prj`.
3. Close `^mv-v1-draft-to-prj`, then press `Ctrl+Shift+Alt+N` on `^v1-draft`.
4. Post-checks (≈1 minute): new note has `parent: "[[sase_blog]]"` and **no
   `root: true`**; delete the stray `🧱 BLOCKS:` line from `## Notes`; confirm
   `sase_blog_launch#^prj` and `sase_pre_blog#^prj` show ⛓️ on the new `^prj`.
5. Move `^tracks-subtracks` and `^intro-v1` in with `Ctrl+Shift+M`, rewiring
   `^intro-v1`'s dependency first; drop the paper ref's dependency.
6. Add the three `^prj` requirements and the capture-freeze rule.
7. Close `^tasks-groups`; cancel `^one-bob-e2e-feature` and (probably)
   `^managed-agent-record`.
8. Start the anchor pass in the next Pomodoro. If a sitting later produces only labels
   and no verdicts or prose, shrink the scope — completed-task counts are not the
   measure; resolved uncertainty is.

## Where the five reports disagreed, and the resolution

| Dispute | Positions | Resolution |
| --- | --- | --- |
| Does promotion carry the Depends-On line? | cdx/cld/grk: carried · gem: stripped | **Carried** — verified in `docs/projects.md` and the plugin source. Close the PLAN task before promoting. |
| Promote today? | grk: triage first, promote later · others: now | **Promote in the same sitting as seeding.** grk's worry (empty `## Tasks`) is real but is fixed by seeding requirements, not by deferring; the sweeps *are* the triage, and today's daily intention wants them to exist. |
| Task grain | mus/grk: 5–6 · cdx: 6 · gem: 9 + 4 minted · cld: 15 | **~8 created now, ~4 dictations minted at the spine gate** (grk + gem convergence). The vault's median completed project is 4 tasks; the 36-task machine is the cancelled one. |
| Where does the intro live? | grk: parent, blocked on `^prj` · others: inside, written last | **Inside, written last** — leaving it outside recreates the launch-before-intro bug. |

## Research question and sources

**Research question:** Is working `sase_blog#^mv-v1-draft-to-prj` ("Move
`[[sase_blog#^v1-draft]]` to a project!") a good idea, and what is the best way to
structure the new project into tasks?

Consolidated from five independent reports (cdx, cld, grk, mus, gem) plus the lead's
own verification of the promotion mechanics against `docs/projects.md` and the
bob-plugins source.

- Vault (2026-12-07): `~/bob/sase_blog.md` (all 12 open tasks and both managed
  dependency lines), with `sase_blog_zettel`, `sase_blog_contents`,
  `sase_blog_drafts`, `sase_blog_annotations`, `sase_blog_launch`, `sase_pre_blog`,
  and `done/sase_blog_done` read across the five reports.
- bob-cli `docs/projects.md` (promotion contract, leaf projects, requirement
  promotion, reversal) at `532d6606`; bob-plugins
  `667-plugin-project-promotion.js`, `212-project-conversion.js`,
  `111-project-seed-reqs.js` (Depends-On preserved; BLOCKS mirror not filtered).
- Decisions roster plus `note-ready-cap-counts-the-lane`,
  `projects-block-from-prj-line`, `subprojects-inherit-project-blocking`,
  `project-cancel-takes-its-work`, `task-reqs-are-met-with-their-task`,
  `unblocked-tasks-are-offered`, `album-tracks-are-stored-projections`.
- The five researcher reports in this directory (`__cdx`, `__cld`, `__grk`, `__mus`,
  `__gem`), including cld's task-history evidence chart and gem's vault-wide project
  census.
