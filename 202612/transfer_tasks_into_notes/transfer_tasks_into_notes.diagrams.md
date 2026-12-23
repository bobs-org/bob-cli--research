# Diagram proposals: Let `>` turn a task into a note

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/transfer_tasks_into_notes/transfer_tasks_into_notes__final.md
producer: research.bob-cli-152.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## repeat-merge

```yaml
anchor: |-
  It has no cancel log to mark a repeat
question: |-
  How would Bob prevent a second bullet if I repeat a merge?
illustrates: |-
  An ordinary merge leaves a cancel log, while a reading stays open and needs a check for a bullet linking the same reference in that section.
caption: "Either the ordinary task’s cancel log or an existing reference link in the target section tells Bob to leave the note unchanged."
review: "492.076×722 px, fit 100.0%. Both routes to unchanged are clear. Labels and arrows passed visual review after one revision."
```

```mermaid
---
title: "How would Bob prevent duplicate notes?"
accDescr: "An ordinary merge leaves a cancellation log. For readings, Bob would instead look for the reference in the destination section before adding a link."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 22
    wrappingWidth: 260
---
flowchart TD
  TYPE{{"`**Reading task?**<br/>Managed reference link`"}}
  MERGE["`**Ordinary merge**<br/>Copy title and notes`"]
  CANCEL["`**Cancel original**<br/>Link to new home`"]
  READING["`**Reading stays open**<br/>No cancellation log`"]
  EXISTS{{"`**Already linked**<br/>**in this section?**`"}}
  SAME["`**Unchanged**<br/>No second bullet`"]
  ADD["`**Add one link**<br/>Leave notes on task`"]
  TYPE -.->|No| MERGE
  TYPE -.->|Yes| READING
  MERGE -.-> CANCEL
  READING -.-> EXISTS
  CANCEL -.->|"Retry finds<br/>the cancel log"| SAME
  EXISTS -.->|Yes| SAME
  EXISTS -.->|No| ADD
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class MERGE,CANCEL,READING focus
  class TYPE,EXISTS decision
  class SAME,ADD outcome
  class TYPE,MERGE,CANCEL,READING,EXISTS,SAME,ADD proposed
```

## reading-status

```yaml
anchor: |-
  Apply this to **every** note destination, including today's `> @dev#section`
question: |-
  Why change what happens to a reading sent to an existing section?
illustrates: |-
  Today a section merge cancels the reading and reference sync marks it abandoned, while the proposed link would leave the reading open.
caption: "Adding a reference link would keep the reading open and prevent sync from marking it abandoned."
review: "534.422×457 px, fit 100.0%. The two columns show the effect on reading status. Labels and arrows passed visual review after one revision."
```

```mermaid
---
title: "What happens to a reading sent to @dev#section?"
accDescr: "Today the task is cancelled and reference sync marks the reading abandoned. A proposed link would leave the reading open."
config:
  flowchart:
    rankSpacing: 26
    nodeSpacing: 22
    wrappingWidth: 260
---
flowchart TD
  subgraph PLAN["Proposed"]
    P1["`**Section merge**<br/>Reading task`"]
    P2["`**Link only**<br/>One reference bullet`"]
    P3["`**Task stays open**<br/>Notes stay on task`"]
    P1 -.-> P2
    P2 -.->|Status unchanged| P3
  end
  subgraph NOW["Today"]
    N1["`**Section merge**<br/>Reading task`"]
    N2["`**Task cancelled**<br/>Without warning`"]
    N3["`**Reference**<br/>Marked abandoned`"]
    N1 --> N2
    N2 -->|Reference sync| N3
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class N1,P1 focus
  class N2,N3 risk
  class P2,P3 outcome
  class P1,P2,P3 proposed
  style NOW fill:none,stroke:#C0392B
  style PLAN fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

## record-parser-order

```yaml
anchor: |-
  both parsers check for a record before they check for `>`
question: |-
  Why can a transfer into a record look Ready, and what would the first fix do?
illustrates: |-
  Checking for a record first lets the transfer pass as note text, while checking for a transfer first would refuse the unsupported draft and still accept comparisons.
caption: "The proposed guard would refuse record transfers before they write anything while keeping comparisons such as `Rating > 5` as record text."
review: "736.312×515 px, fit 88.7%. The preview and refusal paths are distinct. Labels and arrows passed visual review after one revision."
```

```mermaid
---
title: "Why can a transfer into a record look Ready?"
accDescr: "The record parser treats the transfer as text. The proposed guard would recognize and refuse the transfer before record support ships, while preserving comparisons in record text."
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 12
    wrappingWidth: 260
---
flowchart TD
  subgraph GUARD["Proposed guard · Transfer first"]
    P1{{"`**Transfer?**`"}}
    P2["`**Refuse transfer**<br/>Unsupported`"]
    P3["`**No write**<br/>Record intact`"]
    P4["`**Comparison**<br/>Rating > 5`"]
    P1 -.->|Yes| P2
    P2 -.-> P3
    P1 -.->|No| P4
  end
  subgraph NOW["Today"]
    N1["`**Record first**<br/>Transfer as text`"]
    N2["`**Ready**<br/>Even if task is missing`"]
    N3["`**Wrong text**<br/>Task untouched`"]
    N1 -->|Preview| N2
    N2 -->|If captured| N3
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class N1,P1 focus
  class N2,N3 risk
  class P2,P3,P4 outcome
  class P1,P2,P3,P4 proposed
  style NOW fill:none,stroke:#C0392B
  style GUARD fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```
