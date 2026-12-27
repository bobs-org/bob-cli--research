# Diagram proposals: Name any row under a task, and keep that name for life

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/nested_block_ids/nested_block_ids__final.md
producer: research.bob-cli-18w.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## block-id-clashes

```yaml
anchor: |-
  a single "IDs in use" check, ignoring case, shared by capture, split, and demote.
question: |-
  When would Bob keep a block ID, reject it or add a suffix?
illustrates: |-
  The proposed check ignores case within a note and distinguishes a new ID in capture from one that moves with a requirement or task.
caption: Bob would reject a duplicate during capture and add a suffix only when a move encounters a clash in another note.
review: "768.857x546 px, fit 84.9%. Question and visual checks passed. Traced capture and both move branches. Labels and arrowheads are clear. 1 revision."
```

```mermaid
---
title: "How would Bob handle block IDs?"
accDescr: "Proposed rules for capture and for moving a named row. All name checks ignore case and are scoped to one note."
config:
  layout: dagre
  flowchart:
    rankSpacing: 18
    nodeSpacing: 12
    wrappingWidth: 260
---
flowchart TD
  OP{{"`**Which operation?**`"}}
  NEW{{"`**ID already used?**`"}}
  MOVE{{"`**Changing notes?**`"}}
  USED{{"`**ID in use?**`"}}
  STOP["`**No write**<br/>Offer free ID`"]
  SAVE["`**Name row**<br/>Use given ID`"]
  SAME["`**Keep ID**<br/>Links stay`"]
  SUFFIX["`**Add suffix**<br/>Repair links`"]
  FREE["`**Keep ID**<br/>Repair links`"]
  OP -.->|Capture| NEW
  OP -.->|Promote or demote| MOVE
  NEW -.->|Yes| STOP
  NEW -.->|No| SAVE
  MOVE -.->|No| SAME
  MOVE -.->|Yes| USED
  USED -.->|Yes| SUFFIX
  USED -.->|No| FREE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class OP,NEW,MOVE,USED decision
  class SAVE,SAME,SUFFIX,FREE outcome
  class STOP risk
  class OP,NEW,MOVE,USED,SAVE,SAME,SUFFIX,FREE,STOP proposed
```

## same-link-two-targets

```yaml
anchor: |-
  the cancelled task, which keeps the ID and all the links.
question: |-
  Where does the original link land after a merge versus the proposed demotion?
illustrates: |-
  Following the same link in both cases shows how merge leaves the ID on the cancelled task while demote would restore it to the requirement.
caption: After a merge, either link opens the cancelled task, while demoting within the same note would restore the original link to the requirement.
review: "736.117x348 px, fit 88.7%. Question and visual checks passed. Followed both links to the cancelled task and the proposed link to the restored row. Labels and targets align. 1 revision."
```

```mermaid
---
title: "Where does the same link land?"
accDescr: "After a merge the carried row and an existing link both open the cancelled task. Demote would restore the requirement in place of the carried row."
config:
  layout: dagre
  flowchart:
    rankSpacing: 32
    nodeSpacing: 20
    wrappingWidth: 260
---
flowchart TB
  subgraph FUTURE["Proposed demote"]
    direction TB
    LINK["`**Existing link**<br/>[[db#^empty-input]]`"]
    REQ["`**Restored requirement**<br/>In the carried row’s place`"]
    LINK -.->|would open| REQ
  end
  subgraph NOW["Merge today"]
    direction TB
    OLD["`**Existing link**<br/>[[db#^empty-input]]`"]
    STUB["`**Carried row**<br/>Under the task`"]
    TASK["`**Cancelled task**<br/>Keeps ^empty-input`"]
    OLD -->|opens| TASK
    STUB -->|opens| TASK
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class OLD,STUB,LINK focus
  class TASK risk
  class REQ outcome
  class LINK,REQ proposed
  style NOW fill:none,stroke:#C0392B
  style FUTURE fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

## bring-back-and-send

```yaml
anchor: |-
  For a task that never was a requirement, use the existing Send card
question: |-
  What would Enter do on the Bring back and Send cards in Obsidian?
illustrates: |-
  The two previews show how Enter would bring a requirement back from its carried row while Send would keep merging on Enter and explain any refusal to demote.
caption: Enter would restore an eligible requirement on Bring back and still merge on Send, where Option+Enter would demote.
review: "769.021x388 px, fit 84.9%. Question and visual checks passed. Checked both Enter paths, Esc and the eligibility fork. Shortcuts and arrows read clearly. 1 revision."
```

```mermaid
---
title: "What would Enter do on each card?"
accDescr: "Bring back restores a requirement on Enter. Send still merges on Enter, with Option plus Enter reserved for eligible demotions."
config:
  layout: dagre
  flowchart:
    rankSpacing: 18
    nodeSpacing: 12
    wrappingWidth: 260
---
flowchart TD
  BACK["`**Proposed Bring back**<br/>Ctrl+Shift+T on a carried row`"]
  SEND["`**Send**<br/>Ctrl+Shift+M then +`"]
  KEEP["`**Keep task**<br/>No change`"]
  RETURN["`**Requirement**<br/>Back in place`"]
  MERGE["`**Merge**<br/>Retire task`"]
  OK{{"`**Eligible?**`"}}
  REQ["`**Demote**<br/>To requirement`"]
  BLOCK["`**Refuse**<br/>Explain why`"]
  BACK -.->|Esc| KEEP
  BACK -.->|Enter| RETURN
  SEND -->|Enter| MERGE
  SEND -.->|Demote option| OK
  OK -.->|"Yes · Option+Enter"| REQ
  OK -.->|No| BLOCK
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class BACK,SEND,KEEP,MERGE focus
  class OK,BLOCK decision
  class RETURN,REQ outcome
  class BACK,KEEP,RETURN,OK,REQ,BLOCK proposed
```
