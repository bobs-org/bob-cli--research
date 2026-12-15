# Diagram proposals: Task birth and close minutes

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/task_birth_close_minutes/task_birth_close_minutes__final.md
producer: research.6r.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 1 of 1 Mermaid diagrams"
```

## tasks-parser-boundary

```yaml
anchor: |-
  unrecognized field blinds every recognized field to its *left*
question: |-
  Why must minute companions sit outside the Tasks date suffix?
illustrates: |-
  Bob-owned companions sit left of the entire Tasks suffix to preserve date parsing, while datetime values inside Tasks date fields stop parsing and recur as duplicate fields.
caption: "Left-side companions preserve Tasks date parsing; datetimes inside Tasks date fields hide earlier fields and accumulate duplicates during recurrence."
review: "823x685 px, fit 79.3%; reader question, labels, arrowheads, crossings, source trace, and visual checks passed; 1 revision across 2 look rounds; batch 1/1; broken-input rejection passed"
```

```mermaid
---
title: "Why keep minutes outside the Tasks date suffix?"
accTitle: "Rejected datetime fields versus proposed minute companions"
accDescr: "Putting a datetime in a Tasks date stops right-to-left parsing and duplicates unknown fields during recurrence. Proposed Bob companions sit left of the date-only Tasks suffix, preserving its parsing."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 175
---
flowchart TD
  subgraph BAD["Rejected: datetime in created"]
    DT["`**Datetime in created**<br/>Tasks cannot recognize it`"]
    STOP["`**Parser stops**<br/>Left-hand fields unread`"]
    BREAKS["`**Created sorting degrades**<br/>Reschedule editor breaks`"]
    CLONE["`**Recurrence copies unknown bytes**<br/>Duplicate fields accumulate`"]
    DT -->|"right-to-left parsing"| STOP
    STOP -->|"missing dates"| BREAKS
    DT -->|"next occurrences"| CLONE
  end
  subgraph SAFE["Proposed: minute companions"]
    PAIR["`**Minute companions**<br/>Left of Tasks date-only suffix`"]
    PARSE["`**Tasks reads its dates**<br/>Right-to-left parsing preserved`"]
    PAIR -.->|"keeps suffix recognizable"| PARSE
  end
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class DT,STOP,BREAKS,CLONE risk
  class PAIR focus
  class PAIR proposed
  class PARSE outcome
  class PARSE proposed
  style BAD fill:none,stroke:#C0392B
  style SAFE fill:none,stroke:#3B78C2,stroke-dasharray:5 3
```
