# Should `^mv-v1-draft-to-prj` become a project? How to structure it?

**Query:** Is working the `sase_blog__mv-v1-draft-to-prj` task a good idea, and what is the best way to structure the new project into tasks?
**Verdict:** Yes — do it, but keep it small. A 4–6 task leaf project that assembles v1 from the already-triaged album. Do not rebuild the canceled `sase_blog_drafts` wave machine.
**Scope:** `~/bob/sase_blog.md` (`^mv-v1-draft-to-prj`, `^v1-draft`), `sase_blog_contents.md`, `sase_blog_drafts.md` (canceled), `sase_blog_launch.md`, `sase_pre_blog.md`; `docs/projects.md`; `decisions:project-cancel-takes-its-work`, `decisions:projects-block-from-prj-line`, `decisions:subprojects-inherit-project-blocking`, `decisions:task-block-anatomy`.

## What the task actually is

One line in `~/bob/sase_blog.md`:

- `[*] #task Move [[sase_blog#^v1-draft]] to a project! [type:: PLAN] [id:: sase_blog__mv-v1-draft-to-prj] ^mv-v1-draft-to-prj` — it `BLOCKS: [[#^v1-draft]]`.

And `^v1-draft` ("Finish full v1 draft of blog post!") is `[?]` Blocked on four things: two done notes, the canceled `sase_blog_drafts__prj`, and this task. So `^v1-draft` cannot leave Blocked until the new project exists — this task is on the critical path to all 10 `sase_blog_launch` tasks and all 20 `sase_pre_blog` tasks, which both `DEPENDS ON: [[sase_blog#^v1-draft]]`.

The December swarm consensus (lead-verified `sase_blog_zettel_anchor_fold_triage__final.md`) already did the hard thinking: ~14–16 anchors × ~200 words + ~30 folds × ~35 words ≈ 4,500–5,500 words; Future Work earns zero beats; six July-claims are spent; `sase_blog_contents.md` needs a thesis line and pedagogy order. The new project is assembly, not discovery.

## Why v1-draft deserves a project (and what could go wrong)

```mermaid
---
title: "Why is v1-draft stuck behind a project-creation task?"
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 14
    wrappingWidth: 260
---
flowchart TD
  MV["**mv-v1-draft-to-prj**<br/>PLAN task, Next"]
  V1["**v1-draft**<br/>Finish full v1, Blocked"]
  LAUNCH["**sase_blog_launch**<br/>10 tasks, all Blocked"]
  PRE["**sase_pre_blog**<br/>20 tasks, all Blocked"]
  DRAFTS["**sase_blog_drafts**<br/>Canceled, 35 tasks"]
  MV -->|"blocks"| V1
  DRAFTS -.->|"canceled dependency<br/>still listed"| V1
  V1 -->|"blocks"| LAUNCH
  V1 -->|"blocks"| PRE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class MV focus
  class V1 outcome
  class LAUNCH,PRE muted
  class DRAFTS muted
```

*Caption: One PLAN task gates the whole essay — v1-draft blocks 30 launch and pre-blog tasks, so creating the project unblocks the bottleneck.*

| Option | When it wins | Cost |
|---|---|---|
| Keep one `^v1-draft` task | v1 is one sitting of prose | No WIP lane; 30 blocked tasks hinge on one checkbox |
| **New leaf project (recommended)** | Multi-session assembly with clear done criteria | One more note; must keep it to 4–6 tasks |
| Sub-projects per section | Sections need parallel owners | Overkill for one author; inherits blocking (`decisions:subprojects-inherit-project-blocking`) |

A project buys: its own Next/WIP lane, a `^prj` completion criterion instead of a vague checkbox, and cancel safety (`decisions:project-cancel-takes-its-work` — cancel takes residents with a `📁 project canceled` log row and restores them on reopen). The failure mode to avoid is repeating `sase_blog_drafts`: 35 tasks in wave-1→wave-7 chains, all canceled at once on 2026-12-06. That machine drafted per-record; v1 needs per-spine assembly.

Two mechanics to respect (`docs/projects.md`, `decisions:projects-block-from-prj-line`, `decisions:task-block-anatomy`):

- A blocked `^prj` blocks every resident with `#prj_is_blocked`. Keep the new `^prj` dependency-free so the assembly work stays Next, not Blocked.
- Each task block has one anatomy — subtasks, reqs, drawers, managed `DEPENDS ON:` / `LINKS:` lines, logs, notes. Put per-task checklists in reqs (met with their task), prose in notes, never a second `## Tasks` hack.

## Recommended structure: 5 tasks, spine order, intro last

```mermaid
---
title: "What should the v1-draft project contain?"
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 260
---
flowchart TD
  P["**v1-draft project**<br/>Assemble v1 from triaged album"]
  T1["**1 triage sweep**<br/>Anchor Fold Later Cut"]
  T2["**2 spine**<br/>Thesis plus pedagogy order"]
  T3["**3 body draft**<br/>Anchors plus folds"]
  T4["**4 intro last**<br/>Pride plus stats plus promise"]
  T5["**5 full read**<br/>Phone pass plus preview"]
  P --> T1
  T1 -->|"unblocks"| T2
  T2 -->|"unblocks"| T3
  T3 -->|"unblocks"| T4
  T4 -->|"unblocks"| T5
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class P focus
  class T1,T2 decision
  class T3,T4,T5 outcome
```

*Caption: Five sequential tasks turn the triaged album into a readable v1 — triage first, spine second, intro last.*

1. **Triage sweep (one sitting, zero prose).** Mark the 9 pre-picked anchors + 4 consensus adds (`agents_are_single_turn`, `plan_mode_is_a_gate`, `glossary_and_decisions_memory_webs`, `the_machine_is_the_bottleneck`) first, sweep by section, host-note every fold, then one `bob albums sync`. This is the swarm's agreed procedure — don't re-debate it.
2. **Spine.** Add the missing one-line thesis to `sase_blog_contents.md`, re-sequence by pedagogy (not `walk_by: section` alphabet), link or drop the 6 unlinked Dec 5–6 records. Done = `anchor.md` track reads top-to-bottom as one essay.
3. **Body draft.** Expand anchors (~200 words each), fold lines (~35 words), freeze capture (new ideas become dated `## Notes` bullets, never a 73rd seed), cut Future Work beats and the spent July claims.
4. **Intro last (`^intro-v1` exists for this).** Pride paragraph + stats caveat (re-derive 2026-12-04 counts) + promise sentence + Getting Started link. Writing it last is already the plan — keep it that way.
5. **Full read.** `just blog-preview`, phone read, fix confusing bits. Done = `^v1-draft` closable, which unblocks launch + pre-blog.

Absorb, don't duplicate: three Next tasks already exist (`^tasks-groups`, `^mark-future-records`, `^tracks-subtracks`, all unblocked since `^re-parent-bob-ref` closed). Fold their intent into tasks 1–2 above or close them as superseded — otherwise two systems will schedule the same work.

## Guardrails

- **Keep it a leaf.** No child projects. Children inherit blocking and double the lane bookkeeping for one author.
- **Keep `^prj` clean.** No `dependsOn`, no future `scheduled::` on the new `^prj` — or the whole project parks in Blocked on day one.
- **Cap at ~6 tasks.** If the list grows past 6, you are rebuilding waves. Split by spine order (sections 1–3 → How-I-use → Why-not-ready), never by per-record micro-tasks.
- **Retire the stale edge.** `^v1-draft` still lists canceled `sase_blog_drafts__prj` as a dependency. Clear it when the new project lands so the old machine can't hold v1 Blocked.
- **Polls are dead.** Bryan's own Dec-6 annotation killed `type:poll` asks (`out_of_tokens` promises issues that don't exist). Don't schedule poll/GitHub-Discussions work inside v1.

## Next steps

- [ ] Create the leaf project note (capture `@route` or `bob projects` flow), `^prj` = "v1 of the SASE post reads end-to-end."
- [ ] Move `^v1-draft`'s real scope into the 5 tasks above; link `^intro-v1` under task 4.
- [ ] Drop the canceled-drafts dependency from `^v1-draft`; triage or supersede the three overlapping Next tasks.
- [ ] Run the triage sweep in one sitting, then spine, then prose — intro last.
