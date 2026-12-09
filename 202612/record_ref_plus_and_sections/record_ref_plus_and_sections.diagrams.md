# Diagram proposals: Record refs use `+stem` (alias `,`); `#` keeps record sections

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/record_ref_plus_and_sections/record_ref_plus_and_sections__final.md
producer: research.6d.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 2 of 2 Mermaid diagrams"
```

## section-selector-routing

```yaml
anchor: |-
  with nested bullets files them under the case-fold-matching
question: |-
  Where do proposed record section bullets file their children or refuse to write?
illustrates: |-
  Record section bullets distinguish hidden notes from existing or new H2 destinations and refuse malformed or ambiguous selectors.
caption: "Proposed section routing files children in one H2 or a hidden note; malformed or ambiguous selectors refuse. Either refusal branch suffices."
review: "793.658x832 px, fit 82.3%; question, source trace and visual checks passed; 0 revisions; branches classify outcomes, not parser execution order"
```

```mermaid
---
title: "Proposed: where do record section bullets go?"
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 190
---
flowchart TD
  SHAPE{{"`**Children, no trailing text?**`"}}
  HIDE{{"`**Unquoted #hide?**`"}}
  MATCH{{"`**Section name match?**`"}}
  REFUSE["`**Refuse**<br/>Do not file children`"]
  HIDDEN["`**Hidden note**<br/>Not an H2 section`"]
  EXIST["`**Existing H2**<br/>File nested bullets`"]
  CREATE["`**Create H2**<br/>File nested bullets`"]
  SHAPE -.->|"No: childless or trailing text"| REFUSE
  SHAPE -.->|"Yes"| HIDE
  HIDE -.->|"Yes"| HIDDEN
  HIDE -.->|"No: ordinary section name"| MATCH
  MATCH -.->|"Unique, case-fold match"| EXIST
  MATCH -.->|"Absent"| CREATE
  MATCH -.->|"Near-duplicate or ambiguous H2"| REFUSE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class SHAPE,HIDE,MATCH decision
  class HIDDEN,EXIST,CREATE outcome
  class REFUSE risk
  class SHAPE,HIDE,MATCH,HIDDEN,EXIST,CREATE,REFUSE proposed
```

## plain-note-section-escape

```yaml
anchor: |-
  A plain first-level note after a section group lands in `## Notes`, stamped
question: |-
  Where does a plain note following a section group land today and after the proposed fix?
illustrates: |-
  A plain first-level note after a section group moves from unstamped absorption into that section to a separate stamped entry in Notes.
caption: "Both inputs currently land in the selected H2; the proposed fix sends the following plain note to Notes with a stamp."
review: "854x421 px, fit 76.4%; question, source trace and visual checks passed; 2 layout revisions, 2 visual look rounds"
```

```mermaid
---
title: "Where does a note after a section group land?"
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 6
    wrappingWidth: 125
---
flowchart TB
  subgraph PROPOSED["Proposed fix"]
    direction TB
    GROUP2["`**Section group**<br/>Nested note`"]
    PLAIN2["`**Next plain note**<br/>Top-level bullet`"]
    H22["`**Selected H2**<br/>Nested note`"]
    NOTES["`**Notes H2**<br/>Plain note, stamped`"]
    GROUP2 -.->|"Files nested note"| H22
    PLAIN2 -.->|"Files separately"| NOTES
  end
  subgraph TODAY["Today: bob-cli-wb"]
    direction TB
    GROUP1["`**Section group**<br/>Nested note`"]
    PLAIN1["`**Next plain note**<br/>Top-level bullet`"]
    H21["`**Selected H2**<br/>Both notes`"]
    GROUP1 -->|"Files nested note"| H21
    PLAIN1 -->|"Absorbs unstamped"| H21
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class GROUP1,PLAIN1,GROUP2,PLAIN2 focus
  class H21 risk
  class H22,NOTES outcome
  class GROUP2,PLAIN2,H22,NOTES proposed
  style TODAY fill:none,stroke:#C0392B
  style PROPOSED fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

