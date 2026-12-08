# Diagram proposals: Your Next Productivity Book — Consolidated Recommendation

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/next_productivity_book/next_productivity_book__final.md
producer: research.8h.image
check: "mmdc 12.0.0 with --no-sandbox and the PDF-mirroring config rendered 1 of 1 Mermaid diagrams"
```

## project-admission

```yaml
anchor: |-
  commitments, an active list capped at ~3, nothing pulled
question: |-
  How would Slow Productivity change bob's project admission?
illustrates: |-
  A holding tank and an active list capped at about three would add project-level admission control beyond bob's existing task-row caps.
caption: Slow Productivity proposes keeping accepted commitments parked until one of about three active project slots opens, adding a project-level gate beyond task-row caps.
review: "709.906x623 px, fit 92.0%; question, source-trace, labels, arrows, and visual checks passed; 0 revisions; batch count and unique anchor verified"
```

```mermaid
---
title: "How would bob gate active projects?"
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 22
    wrappingWidth: 220
---
flowchart TD
  subgraph TODAY["Today: task limits"]
    direction LR
    ROWS["`**Task rows**<br/>Ready, Next/Pending, Today capped`"]
    NOW["`**Active projects**<br/>No concurrency cap`"]
  end
  subgraph PROPOSAL["Proposed: Slow Productivity project gate"]
    direction TB
    HOLD["`**Holding tank**<br/>Accepted commitments stay parked`"]
    SLOT{{"`**Active slot open?**`"}}
    ACTIVE["`**Active projects**<br/>Cap about three`"]
    HOLD -.->|"check before pulling"| SLOT
    SLOT -.->|"Yes: pull commitment"| ACTIVE
    SLOT -.->|"No: keep parked"| HOLD
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class ROWS,NOW,HOLD focus
  class SLOT decision
  class ACTIVE outcome
  class HOLD,SLOT,ACTIVE proposed
  style TODAY fill:none,stroke:#3B78C2
  style PROPOSAL fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```
