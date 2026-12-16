# Diagram proposals: Recurring tasks: one spawn writer, the recipe travels, last time is one hop away

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/recurring_task_continuity/recurring_task_continuity__final.md
producer: research.9h.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## steps-after-completion

```yaml
anchor: |-
  Children are not part of the Task object.
question: |-
  How would Bob change where steps and notes end up after a recurring task closes and moves to the archive?
illustrates: |-
  Obsidian Tasks leaves the steps and notes together on the closed task, while Bob would move the steps forward and keep the archived notes one link away.
caption: "Bob would move standing steps to the next task and keep a working link to the notes after archiving."
review: "623.938x601 px, fit 100.0%. Both columns show where steps and notes end up. Labels and arrows clear, no crossings. 1 revision for reading order."
```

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

## smart-history-links

```yaml
anchor: |-
  the task is non-checklist, or when a checklist occurrence left a record
question: |-
  When would the next task link back, and how would it keep the same target after archiving?
illustrates: |-
  Under the proposed smart rule, every non-checklist task and any checklist task with a record or explicit block identifier (ID) would link back to the closed occurrence by its stable ID.
caption: "Only bare checklist rows would skip the history link under the smart default, and either incoming path suffices at each join."
review: "616.529x872 px, fit 100.0%. Checked both eligibility routes, the bare row and both ID paths through archive. No crossings or clipped labels. 1 revision to shorten the archive branch."
```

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

## undo-or-reopen

```yaml
anchor: |-
  if the spawn was edited, Bob leaves it
question: |-
  What would immediate undo restore, and what would reopening preserve if the next task had changed?
illustrates: |-
  Immediate undo would restore the original block exactly, while reopening would preserve an edited next task or reverse an untouched move and retain any newly minted ID.
caption: "Undo would restore the original block, while reopening would return the recipe only if the next task remained untouched."
review: "658.388x586 px, fit 99.2%. The undo, pristine and edited outcomes are distinct. Labels and arrowheads clear, no crossings. 0 revisions."
```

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
