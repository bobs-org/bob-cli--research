# Diagram proposals: Requirement birth minutes — consolidated design research

The swarm linker decides which proposals to publish. Each diagram restates only what
the source report says.

```yaml
source: research:202612/req_birth_minutes/req_birth_minutes__final.md
producer: research.9f.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## nested-requirements

```yaml
anchor: |-
  adding a nested subtree later stamps only
question: |-
  Which minute would Bob use for a nested requirement, and when would the child stay plain?
illustrates: |-
  For a child added separately outside the creation session, Bob would use the nearest valid requirement minute or fall back to the owner task.
caption: "Children written with their parent would stay plain, while separate witnessed additions would get a timestamp if the reference minute differs or is unknown."
review: "648.324×936 px, fit 95.4%. Question and visual checks passed for inheritance, both reference paths and the unknown case. 1 revision."
```

```mermaid
---
title: "When would a nested requirement get a time?"
accTitle: "Proposed minute rule for a new nested requirement"
accDescr: "Outside the creation session, children written with a parent stay plain. For a separate addition, use the nearest valid requirement minute or fall back to the task. A different or unknown minute means record the addition."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 260
---
flowchart TD
  CHILD{{"`**Written with its parent?**`"}}
  INHERIT["`**Plain child**<br/>Inherits parent time`"]
  ANCESTOR{{"`**Any ancestor requirement<br/>with a valid time?**`"}}
  PARENT["`**Nearest such ancestor**<br/>Use its valid minute`"]
  TASK["`**Owner task**<br/>Use its minute if valid`"]
  SAME{{"`**Same date and minute?**`"}}
  PLAIN["`**Leave plain**<br/>The minutes match`"]
  WRITE["`**Record once**<br/>Save the addition time`"]
  CHILD -.->|Yes| INHERIT
  CHILD -.->|No| ANCESTOR
  ANCESTOR -.->|Yes| PARENT
  ANCESTOR -.->|No| TASK
  PARENT -.->|Compare to addition| SAME
  TASK -.->|Compare to addition| SAME
  SAME -.->|Yes| PLAIN
  SAME -.->|No or unknown| WRITE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class CHILD,ANCESTOR,SAME decision
  class INHERIT,PLAIN,PARENT,TASK muted
  class WRITE outcome
  class CHILD,ANCESTOR,SAME,INHERIT,PLAIN,PARENT,TASK,WRITE proposed
```

## carry-row-keys

```yaml
anchor: |-
  gets two different row keys, and close-card carry fails
question: |-
  Why can carrying a stamped requirement fail, and how would the close card and carry agree on its row key?
illustrates: |-
  The close card keeps the note stamp when hashing a requirement and carry strips it, so the proposed fix gives both the same clean text.
caption: "Hashing the same clean text would fix carry into a new task while the exact owner check would still reject stale cards."
review: "860×577 px, fit 75.9%. Question and visual checks passed for both hash inputs, the failure and the proposed shared text. 1 revision."
```

```mermaid
---
title: "Why can carrying a stamped requirement fail?"
accTitle: "Row identity today and under the proposed fix"
accDescr: "Today the close card includes a note stamp while carry strips it. Together these hashes disagree. The proposed fix shares clean text between both operations while retaining an exact owner check."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 12
    wrappingWidth: 240
---
flowchart TB
  subgraph FIX["Proposed fix"]
    direction TB
    ROW2["`**Stamped requirement**<br/>Converted from a note`"]
    CLEAN["`**Shared text**<br/>Strip anchor, valid time,<br/>then note stamp`"]
    CLOSE2["`**Close card**<br/>Same key`"]
    CARRY2["`**Carry**<br/>Same key`"]
    ROW2 -.->|Extract text| CLEAN
    CLEAN -.->|Hash| CLOSE2
    CLEAN -.->|Hash| CARRY2
  end
  subgraph TODAY["Today"]
    direction TB
    ROW["`**Stamped requirement**<br/>Converted from a note`"]
    CLOSE["`**Close card**<br/>Keeps stamp`"]
    CARRY["`**Carry**<br/>Strips stamp`"]
    FAIL["`**Row keys differ**<br/>Carry fails`"]
    ROW -->|Read by| CARRY
    ROW -->|Read by| CLOSE
    CARRY -->|Hashes| FAIL
    CLOSE -->|Hashes| FAIL
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class ROW,ROW2,CLOSE,CARRY focus
  class FAIL risk
  class CLEAN,CLOSE2,CARRY2 outcome
  class ROW2,CLEAN,CLOSE2,CARRY2 proposed
  style TODAY fill:none,stroke:#3B78C2
  style FIX fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

## creation-session

```yaml
anchor: |-
  after `O` settles a new task, consecutive req scaffolds
question: |-
  What keeps an Obsidian creation session open across a minute change, and what ends it?
illustrates: |-
  Consecutive requirement scaffolds on the same new task would stay exempt across a minute change until an interruption restores the exact-minute rule.
caption: "Leaving the task block would end the exemption immediately, while the proposed two-minute limit would apply only to idle time."
review: "590.312×738 px, fit 100.0%. Question and visual checks passed for the continuing session, both exit paths and the next addition. 1 revision."
```

```mermaid
---
title: "What would end an Obsidian creation session?"
accTitle: "Proposed Obsidian creation session"
accDescr: "After a task settles, consecutive requirement scaffolds on that task stay exempt even across a minute boundary. Any listed interruption ends the session, so subsequent additions face the exact-minute test."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 12
    wrappingWidth: 260
---
flowchart TD
  TASK["`**New task**<br/>Open with O`"]
  OPEN["`**Proposed session**<br/>Initial requirements stay plain`"]
  MORE["`**Next requirement**<br/>Press o on this task`"]
  CLEAR["`**Session ends**<br/>Any interruption listed`"]
  LATER["`**Later additions**<br/>Apply the exact-minute rule`"]
  TASK -.->|"Settle with Ctrl+["| OPEN
  OPEN -.->|Continue| MORE
  MORE -.->|"Still plain if the<br/>minute changes"| OPEN
  OPEN -.->|"Lose focus, switch<br/>pane or file, or<br/>leave the task block"| CLEAR
  OPEN -.->|"Non-creation<br/>command or about<br/>two minutes idle"| CLEAR
  CLEAR -.->|Next requirement| LATER
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class TASK,OPEN,MORE focus
  class CLEAR muted
  class LATER outcome
  class TASK,OPEN,MORE,CLEAR,LATER proposed
```
