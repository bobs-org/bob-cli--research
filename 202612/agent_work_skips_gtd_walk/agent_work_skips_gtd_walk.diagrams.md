# Diagram proposals: Keep tasks an agent is working on out of the GTD walk

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/agent_work_skips_gtd_walk/agent_work_skips_gtd_walk__final.md
producer: research.bob-cli-17u.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## last-seen

```yaml
anchor: |-
  "Last seen" is the later of `observed_at` and `state_since`, as a local date.
question: |-
  How would Bob distinguish an overnight run from a stuck one when a timestamp is missing?
illustrates: |-
  Bob would use the latest readable agent time on each walk, keeping the task in PENDING if neither time is readable or the agent was last seen before yesterday.
caption: For one working agent, Bob would skip the task only if the latest readable time falls on today’s or yesterday’s local date.
review: "496.03×890 px, fit 100.0%; question and visual checks passed; 1 revision"
```

```mermaid
---
title: "When would Bob skip a due task in PENDING?"
accDescr: "On every walk, check the last readable agent time against local calendar dates. Either missing both times or falling outside today and yesterday keeps the due task in PENDING."
config:
  flowchart:
    nodeSpacing: 22
    rankSpacing: 12
    wrappingWidth: 260
---
flowchart TD
  TIMES["`**One working agent**<br/>observed_at and state_since`"]
  WHICH{{"`**Which times are readable?**`"}}
  LATER["`**Last seen**<br/>Use the later time`"]
  ONLY["`**Last seen**<br/>Use the readable time`"]
  DAY{{"`**Today or yesterday?**`"}}
  KEEP["`**PENDING**<br/>Keep the review stop`"]
  SKIP["`**Skip this task**<br/>Count it with agents`"]
  TIMES -.->|"On each walk"| WHICH
  WHICH -.->|"Both"| LATER
  WHICH -.->|"One"| ONLY
  WHICH -.->|"Neither"| KEEP
  LATER -.->|"Local date"| DAY
  ONLY -.->|"Local date"| DAY
  DAY -.->|"Yes"| SKIP
  DAY -.->|"No"| KEEP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class TIMES,LATER,ONLY focus
  class WHICH,DAY decision
  class KEEP,SKIP outcome
  class TIMES,WHICH,LATER,ONLY,DAY,SKIP proposed
```

## same-day-keep

```yaml
anchor: |-
  at 06:08 today and its agent returned at 06:26
question: |-
  How could choosing Keep at 06:08 delay a result that arrived at 06:26?
illustrates: |-
  For a due task off Today, skipping the morning prompt would leave `fresh` unchanged so the result could reach REVIEW that morning.
caption: Skipping the early prompt would bring the result to the GTD walk that morning while preserving immediate access through the agent walk.
review: "615.938×505 px, fit 100.0%; question and visual checks passed; 1 revision"
```

```mermaid
---
title: "How can Keep delay a result in the GTD walk?"
accDescr: "For a due task off Today, compare the reported morning keep with the proposed skip for a recently seen running agent."
config:
  flowchart:
    rankSpacing: 26
    nodeSpacing: 26
    wrappingWidth: 240
---
flowchart TD
  subgraph NEW["Proposed · agent seen recently"]
    direction TB
    P1["`**06:08 · Agent running**<br/>Bob skips the prompt`"]
    P2["`**06:26 · Agent returns**<br/>Agent walk (]a) available`"]
    P3["`**GTD walk (]s)**<br/>REVIEW now`"]
    P1 -.->|"Leaves fresh unchanged"| P2
    P2 -.->|"Still due"| P3
  end
  subgraph NOW["Current walk"]
    direction TB
    C1["`**06:08 · Agent running**<br/>You choose Keep`"]
    C2["`**06:26 · Agent returns**<br/>Agent walk (]a) available`"]
    C3["`**GTD walk (]s)**<br/>REVIEW tomorrow`"]
    C1 -->|"Stamps fresh"| C2
    C2 -->|"Confirmed today"| C3
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class C1,P1,C2,P2 focus
  class C3 risk
  class P3 outcome
  class P1,P2,P3 proposed
  style NOW fill:none,stroke:#C0392B
  style NEW fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

## skipped-task-recheck

```yaml
anchor: |-
  only rechecks rows now in PENDING or REVIEW.
question: |-
  How would Obsidian notice a return without rebuilding the walk on every heartbeat?
illustrates: |-
  Rechecking skipped tasks would let Obsidian distinguish a heartbeat that leaves the walk unchanged from a return to REVIEW or a hold that restores PENDING.
caption: A heartbeat alone would leave the task skipped, while a return would restore REVIEW and a hold would restore PENDING.
review: "645.203×692 px, fit 100.0%; question and visual checks passed; 1 revision"
```

```mermaid
---
title: "How would Obsidian catch a returning agent?"
accDescr: "The proposed check tracks skipped tasks outside the two visible groups. A heartbeat alone leaves the walk alone, but a return or a hold changes the task's group."
config:
  flowchart:
    nodeSpacing: 14
    rankSpacing: 24
    wrappingWidth: 255
---
flowchart TD
  SKIP["`**Skipped task**<br/>Outside PENDING and REVIEW`"]
  TRACK["`**Proposed recheck**<br/>Check skipped tasks too`"]
  Q{{"`**Did placement change?**`"}}
  STAY["`**Still skipped**<br/>Keep the current walk`"]
  REVIEW["`**REVIEW**<br/>Show the result`"]
  PENDING["`**PENDING**<br/>Show the held task`"]
  SKIP -.->|"Agent note changes"| TRACK
  TRACK -.->|"Compare outcomes"| Q
  Q -.->|"No · heartbeat only"| STAY
  Q -.->|"Yes · agent returns"| REVIEW
  Q -.->|"Yes · agent held"| PENDING
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class SKIP,TRACK,STAY focus
  class Q decision
  class REVIEW,PENDING outcome
  class SKIP,TRACK,Q,STAY proposed
```
