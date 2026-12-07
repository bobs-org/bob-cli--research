# Give the SASE v1 draft a finish line

Independent research by **cdx** · 7 December 2026

**Yes—promote `^v1-draft` into one small project, provided the move also defines its writing tasks and completion criteria.** Keep the actual writing in `sase_blog_contents.md`. A new container alone will not resolve the uncertainty, and the canceled per-record workflow should stay retired.

Rename the next action: **“Define the v1 finish line, promote the task, and seed the writing work.”**

**What the existing notes tell us**

- The parent project already targets publication in your own voice; this move concerns the intermediate draft milestone. [Task snapshot][tasks]
- The manuscript has an authored opening, but **all 13 body headings still contain TODOs**. Its many links are source material, not finished sections. [Manuscript snapshot][manuscript]
- `sase_blog_drafts` and its **35 ordinary tasks are canceled**. Recreating its seven waves of per-record work would restore the approach you just retired. [Canceled workflow][old]
- Your latest annotation explicitly chooses **tracks/subtracks** for the worked example. Separately, `^one-bob-e2e-feature` still asks you to select a feature and is scheduled for December 10. Resolve those two tasks into one decision; do not restart selection automatically. [Annotation][annotation], [current tasks][tasks]

The source task has no requirements to promote. Bob’s promotion therefore creates an empty task section unless you deliberately supply the work. Promotion also carries its Depends-On line. [Promotion contract][promotion]

```mermaid
---
title: "Keep one manuscript; organize the work around it"
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 16
    wrappingWidth: 140
---
flowchart LR
  Z["`**Zettel album**<br/>Claims and evidence`"]
  P["`**V1 project**<br/>Section tasks`"]
  M["`**Manuscript**<br/>Existing prose note`"]
  Z -.->|select| P
  P -.->|write| M
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class Z muted
  class P focus
  class P proposed
  class M outcome
```

*Proposed writing flow: select material from the album, work in section-sized tasks, and put the prose in the existing manuscript. The draft project can be a child of `sase_blog`; the manuscript, album, and existing launch project can keep their current homes.*

Keeping a few tasks in the parent would be the cheapest alternative. I favor a child project because v1 already has a distinct milestone and downstream dependents. A project per section adds unnecessary bookkeeping.

The useful unit is **a readable answer to a reader’s question**. Google recommends defining audience and scope; Shape Up recommends independently finishable pieces refined through actual work. The six-task proposal below applies those principles to your essay. [Google][google], [Shape Up][scopes]

**Proposed finish line**

> `sase_blog_contents` is readable from opening to conclusion in my voice. Every retained section has prose; one concrete workflow illustrates the claims; substantive claims have evidence or explicit verification notes. Specific figure/citation placeholders are acceptable. No section consists only of TODOs or source links. Ready for editorial review.

Publication, final artwork, refreshed publish-day statistics, and product improvements remain later work. “Full v1” must include the introduction; otherwise name the milestone “body draft.”

```mermaid
---
title: "Proposed v1 work: three sections, then one whole draft"
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 16
    wrappingWidth: 165
---
flowchart TD
  A["`**A · Bound the draft**<br/>Reader, promise, outline`"]
  B["`**B · Explain SASE**<br/>Purpose and mechanisms`"]
  C["`**C · Show one case**<br/>Tracks and subtracks`"]
  D["`**D · State the costs**<br/>Limits, future, closing`"]
  E["`**E · Assemble the body**<br/>Transitions and evidence`"]
  F["`**F · Finish full v1**<br/>Opening and read-through`"]
  A -.-> B
  A -.-> C
  A -.-> D
  B -.-> E
  C -.-> E
  D -.-> E
  E -.-> F
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class A,B,C,D,E focus
  class F outcome
  class A,B,C,D,E,F proposed
```

*Dashed arrows point from proposed prerequisite to dependent. **All three** section tasks feed assembly and can otherwise proceed independently. Start with the worked example if its evidence is the largest uncertainty. These arrows connect tasks, not `^prj` to its children.*

| Task | Close it when… | Reuse existing work |
|---|---|---|
| **A. Fix the reader, promise, and outline** | One paragraph defines the reader and takeaway; retained sections and source claims have destinations. Start with a reader familiar with coding agents but new to SASE. | Absorb `^tasks-groups` and the promotion setup. |
| **B. Explain what SASE changes for me** | The overview and selected mechanism sections read as prose with concrete examples. Select only mechanisms needed to support the essay’s promise. | Existing “What is SASE?” material and relevant subsections. |
| **C. Tell the tracks/subtracks story** | One actual problem → human choices → agent work → verified result narrative is in the manuscript, with evidence links and a figure placeholder. | Expand `^tracks-subtracks`; reconcile `^one-bob-e2e-feature` and its scheduled date. |
| **D. Explain the costs and close the argument** | Limitations, a short future-work passage, and the conclusion say what you learned and what you want from readers. | Fold `^mark-future-records` into this work. |
| **E. Assemble and check the body** | Sections connect; duplicate explanations are removed; evidence gaps are specific; every retained body TODO is resolved. | One whole-body pass. |
| **F. Revise the opening and read full v1** | The opening promises what the body delivers; one uninterrupted read-through passes the finish line above. | Move/reuse `^intro-v1`, depending on E. |

If B proves too large, split it after drafting one section—for example, into coordination and memory/workbench. Adapt to discovered work; completed-task counts alone do not measure remaining uncertainty. [Shape Up: Show Progress][progress]

The album already defines Anchor as a 100–300-word passage, Fold as 1–3 sentences inside a named anchor, and Placed as covered by manuscript prose. Apply those rules *inside* section tasks. **Every Fold needs a host**; use Later or Cut where it has none. [Album contract][album]

**Three dependency repairs matter more than the file move**

1. **Retire old prerequisites.** The draft lists the canceled drafts project and two canceled historical tasks. Its promotion chore is open; reference re-parenting is already done. Carry forward genuine prerequisites only. Keep the promotion chore in the parent and finish it after setup. [Tasks][tasks], [history][history]
2. **Rewire the intro before moving it.** Replace its dependency on full v1 with E, the assembled body. Bob refuses moving a task that depends on its destination’s `^prj`. Also never make that `^prj` depend on resident/descendant tasks: project blocking propagates into its work. Use the written completion criteria instead. [Move contract][move], [project blocking][blocking]
3. **Check the downstream boundary.** Ensure launch/pre-blog links follow the new milestone. V1 unlocks their review; publication still needs its own checks. Reassess the broad pre-blog backlog against actual publication needs then. [Launch][launch], [pre-blog][preblog]

Make independently finishable work a real task. Use requirement children for acceptance criteria such as “contains one concrete example”: Bob requirements are met with their owner and cannot be checked off independently. [Requirement contract][requirements]

**First-session experiment:** complete A and setup in one session; write a rough tracks/subtracks passage in the next. If the result is only more labels or research, shrink the scope. Agents can gather evidence and critique gaps; retain authorship of the argument and voice.

*Evidence and limits:* vault snapshot `6ca6e6f1`, Bob queries/annotations, bob-cli `532d6606`, and public guidance checked December 7. This evaluates workflow, not every SASE feature claim or blogging’s priority against other commitments. No vault edits or peer-report consultation. Figures rendered and visually checked with Mermaid CLI 12.0.0.

[tasks]: https://github.com/bobs-org/bob/blob/6ca6e6f1edd182442ec41f02b6218181ef441d93/sase_blog.md
[manuscript]: https://github.com/bobs-org/bob/blob/6ca6e6f1edd182442ec41f02b6218181ef441d93/sase_blog_contents.md
[old]: https://github.com/bobs-org/bob/blob/6ca6e6f1edd182442ec41f02b6218181ef441d93/sase_blog_drafts.md
[annotation]: https://github.com/bobs-org/bob/blob/6ca6e6f1edd182442ec41f02b6218181ef441d93/ref/chat/sase_blog_zettel_anchor_fold_triage.md
[album]: https://github.com/bobs-org/bob/blob/6ca6e6f1edd182442ec41f02b6218181ef441d93/sase_blog_zettel.md
[history]: https://github.com/bobs-org/bob/blob/6ca6e6f1edd182442ec41f02b6218181ef441d93/done/sase_blog_done.md
[launch]: https://github.com/bobs-org/bob/blob/6ca6e6f1edd182442ec41f02b6218181ef441d93/sase_blog_launch.md
[preblog]: https://github.com/bobs-org/bob/blob/6ca6e6f1edd182442ec41f02b6218181ef441d93/sase_pre_blog.md
[promotion]: https://github.com/bobs-org/bob-cli/blob/532d660633bed46e089d1bec68f618d12814078d/docs/projects.md#promotion-successors
[move]: https://github.com/bobs-org/bob-cli/blob/532d660633bed46e089d1bec68f618d12814078d/docs/task-move.md#refusals-and-placement
[blocking]: https://github.com/bobs-org/bob-cli/blob/532d660633bed46e089d1bec68f618d12814078d/docs/task-dependencies.md
[requirements]: https://github.com/bobs-org/bob-cli/blob/532d660633bed46e089d1bec68f618d12814078d/docs/task-requirements.md
[google]: https://developers.google.com/tech-writing/one/documents
[scopes]: https://basecamp.com/shapeup/3.3-chapter-12
[progress]: https://basecamp.com/shapeup/3.4-chapter-13
