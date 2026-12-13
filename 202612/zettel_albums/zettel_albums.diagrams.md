# Diagram proposals: Zettel Albums, consolidated: bind the album to the prose, never generate the prose

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/zettel_albums/zettel_albums__final.md
producer: research.6k.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 2 of 2 Mermaid diagrams"
```

## role-preservation

```yaml
anchor: |-
  reports split status from role. The split wins
question: |-
  Why must role survive a change to placed?
illustrates: |-
  Splitting status from role preserves the anchor/fold structure when a record is marked placed.
caption: Separating role from lifecycle lets marking a record placed preserve its anchor/fold role.
review: "545.234x409 px, fit 100%; question and visual checks passed; 1 revision"
```

```mermaid
---
title: "Why separate role from status?"
accTitle: "Current role loss and proposed role preservation"
accDescr: "Today marking anchor or fold status placed erases the role. The proposed separate role field preserves it across that status change."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 18
    wrappingWidth: 190
---
flowchart LR
  subgraph TODAY["Today: role stored in status"]
    direction TB
    OLD["`**Before placing**<br/>status: anchor or fold`"]
    LOST["`**After placing**<br/>status: placed<br/>role lost`"]
    OLD -->|"mark placed"| LOST
  end
  subgraph PROP["Proposed: separate role field"]
    direction TB
    NEW["`**Before placing**<br/>status: to_write<br/>role: anchor or fold`"]
    KEPT["`**After placing**<br/>status: placed<br/>role: anchor or fold`"]
    NEW -.->|"mark placed"| KEPT
  end
  TODAY ~~~ PROP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class OLD,NEW focus
  class LOST risk
  class KEPT outcome
  class NEW,KEPT proposed
  style TODAY fill:none,stroke:#C0392B
  style PROP fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

## anchor-fold-safety

```yaml
anchor: |-
  re-sectioning an anchor that carries active folds previews the exact affected folds
question: |-
  How do anchor actions affect their active folds?
illustrates: |-
  Marking an anchor placed does not cascade to its folds, while cutting, deferring, or re-sectioning previews affected folds and offers explicit resolution choices.
caption: Placing an anchor leaves fold statuses unchanged; cutting, deferring, or re-sectioning previews active folds and offers explicit resolution choices.
review: "584.5x588 px, fit 100%; question and visual checks passed; 1 revision"
```

```mermaid
---
title: "Proposed: how do anchor actions affect active folds?"
accTitle: "Placing versus structural changes to an anchor carrying active folds"
accDescr: "Marking the anchor placed leaves folds unchanged. Cutting, deferring, or re-sectioning previews affected folds and offers move together, re-host, or cut too."
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 12
    wrappingWidth: 155
---
flowchart TD
  ACTION{{"`**Which anchor action?**`"}}
  KEEP["`**Mark anchor placed**<br/>Fold statuses unchanged`"]
  PREVIEW["`**Preview affected folds**<br/>Choose a resolution`"]
  MOVE["`**Move together**`"]
  HOST["`**Re-host folds**`"]
  CUT["`**Cut folds too**`"]
  ACTION -.->|"Place"| KEEP
  ACTION -.->|"Cut, defer,<br/>or re-section"| PREVIEW
  PREVIEW -.->|"Option"| MOVE
  PREVIEW -.->|"Option"| HOST
  PREVIEW -.->|"Option"| CUT
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class ACTION decision
  class PREVIEW focus
  class KEEP,MOVE,HOST,CUT outcome
  class ACTION,PREVIEW,KEEP,MOVE,HOST,CUT proposed
```
