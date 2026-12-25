# Diagram proposals: Let Ctrl+Shift+M file a task as a note

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/ctrl_shift_m_send_task/ctrl_shift_m_send_task__final.md
producer: research.bob-cli-16l.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## note-and-heading

```yaml
anchor: |-
  An exact name wins over the highlight, so `dev#` always means `dev`.
question: |-
  Which note does `#` open, and what choices appear when the heading is a near miss?
illustrates: |-
  The proposed picker uses the current, named or highlighted note and offers both
  Future Work and the exact text when you type `futur` as a near miss.
caption: |-
  Whichever note opens, the picker puts an existing close match above the exact text you typed.
review: "662.062×652 px, fit 98.6%. The three routes and both examples answer the question. Labels and arrows clear. 0 revisions."
```

```mermaid
---
title: "Proposed picker · Where does # look for headings?"
accTitle: "How the proposed picker chooses a note and offers headings"
accDescr: "An empty query means this note. An exact name wins over the highlighted note. Inside the selected note, suggestions and near matches help avoid duplicate headings."
config:
  flowchart:
    rankSpacing: 32
    nodeSpacing: 20
    wrappingWidth: 230
---
flowchart TD
  INPUT{{"`**What comes before #?**`"}}
  HERE["`**This note**<br/>For example, #ideas`"]
  NAMED["`**Named note**<br/>Overrides highlight`"]
  ROW["`**Highlighted note**<br/>Use selected row`"]
  SECTIONS["`**Section picker**<br/>Inside the chosen note`"]
  SUGGEST["`**Suggest headings**<br/>Future Work and Notes`"]
  BOTH["`**Offer both rows**<br/>Future Work first<br/>Exact futur second`"]
  INPUT -.->|"Nothing"| HERE
  INPUT -.->|"Exact name"| NAMED
  INPUT -.->|"Other text"| ROW
  HERE -.-> SECTIONS
  NAMED -.-> SECTIONS
  ROW -.-> SECTIONS
  SECTIONS -.->|"No sections"| SUGGEST
  SECTIONS -.->|"Near miss on futur"| BOTH
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class INPUT decision
  class HERE,NAMED,ROW,SECTIONS focus
  class SUGGEST,BOTH outcome
  class INPUT,HERE,NAMED,ROW,SECTIONS,SUGGEST,BOTH proposed
```

## undo-today-link

```yaml
anchor: |-
  Undo restores every changed file exactly, or refuses and names the file that changed since.
question: |-
  How could Undo restore a removed Today link without overwriting later edits?
illustrates: |-
  The proposed Undo covers every file the merge changed, including Today, and
  names the file blocking a restore if someone edited it afterward.
caption: |-
  The proposed Undo would recover the Today link that Ctrl+Shift+L misses, unless a later edit blocks the entire restore.
review: "697.578×587 px, fit 93.6%. The comparison shows the missing link and both restore outcomes. Clear labels and branches after 1 revision."
```

```mermaid
---
title: "Can Undo bring back a removed Today link?"
accTitle: "Current and proposed Undo after a merge removes a Today link"
accDescr: "Ctrl+Shift+L saves only the source and target. The proposal covers all changed files and refuses restoration if any have changed since the merge."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 12
    wrappingWidth: 210
---
flowchart TD
  subgraph PLAN["Proposed Undo"]
    ALL["`**Saved for Undo**<br/>Every changed file`"]
    EDIT{{"`**Any of them edited?**`"}}
    REFUSE["`**Refuse Undo**<br/>Name the file<br/>that changed`"]
    RESTORE["`**Restore all files**<br/>Bring back the<br/>Today link`"]
    ALL -.->|"Undo"| EDIT
    EDIT -.->|"Yes"| REFUSE
    EDIT -.->|"No"| RESTORE
  end
  subgraph CURRENT["Current Ctrl+Shift+L"]
    OLD["`**Saved for Undo**<br/>Only the source<br/>and target`"]
    LOST["`**Today link**<br/>Still missing`"]
    OLD -->|"Undo"| LOST
  end
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class OLD,ALL,EDIT decision
  class RESTORE outcome
  class LOST,REFUSE risk
  class ALL,EDIT,REFUSE,RESTORE proposed
  style CURRENT fill:none,stroke:#C0392B
  style PLAN fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

## enter-to-file

```yaml
anchor: |-
  preview arrives, the picker says "Checking…", then files the task only if nothing above applies.
question: |-
  When would Enter wait, refuse, ask again or file the task?
illustrates: |-
  The proposed picker would check the preview before filing, explain refusals in place
  and ask again only for batches, extra effects or a replacement offer in Today.
caption: |-
  A late preview adds a wait, but only batches, extra effects or a replacement offer in Today require a second Enter.
review: "612.58×1160 px, fit 77.0%. Both preview paths and the confirmation triggers read clearly. 1 revision tried. Original retained for clearer arrowheads."
```

```mermaid
---
title: "Proposed filing · When does Enter ask again?"
accTitle: "Preview, refusal and confirmation for filing a task"
accDescr: "Enter waits if needed. A refusal leaves the picker open. Otherwise, any of three triggers requires confirmation before filing. Enter during filing has no effect."
config:
  flowchart:
    rankSpacing: 25
    nodeSpacing: 25
    wrappingWidth: 230
---
flowchart TD
  READY{{"`**Preview ready on Enter?**`"}}
  WAIT["`**Checking…**<br/>Wait for the preview`"]
  REFUSE{{"`**Does Bob refuse?**`"}}
  STOP["`**Picker stays open**<br/>Explain why, write nothing`"]
  CASE{{"`**Which filing applies?**`"}}
  ASK["`**Confirm filing**<br/>Ask once more`"]
  WRITE["`**Filing…**<br/>Ignore further Enter presses`"]
  READY -.->|"No"| WAIT
  READY -.->|"Yes"| REFUSE
  WAIT -.->|"Preview arrives"| REFUSE
  REFUSE -.->|"Yes"| STOP
  REFUSE -.->|"No"| CASE
  CASE -.->|"Multiple tasks,<br/>extra effect or<br/>replacement offer in Today"| ASK
  CASE -.->|"One task with no<br/>extra effect or offer"| WRITE
  ASK -.->|"Enter again"| WRITE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class READY,REFUSE,CASE,WAIT,ASK decision
  class WRITE outcome
  class STOP risk
  class READY,WAIT,REFUSE,STOP,CASE,ASK,WRITE proposed
```
