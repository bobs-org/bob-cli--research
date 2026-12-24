# Diagram proposals: Relation labels that explain themselves

Proposals for the swarm linker. Each diagram restates only what the source report says.

```yaml
source: research:202612/described_relation_labels/described_relation_labels__final.md
producer: research.bob-cli-15m.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## missing-description

```yaml
anchor: |-
  the two apps ask instead of failing
question: |-
  What happens when I enter a new reusable label without a description in an app or a command?
illustrates: |-
  For the same new label, the desktop card would ask for a sentence and save it immediately, while a phone would flag the label and a direct command would refuse it.
caption: Under the proposal, desktop apps would ask, Obsidian on a phone would flag the label, and the two commands would refuse it.
review: "657.672×828 px, fit 99.3%, question and visual checks passed, 0 revisions"
```

```mermaid
---
title: "Who would ask for a label description?"
accTitle: "Proposed handling of a new reusable label with no description"
accDescr: "The two commands would refuse it, the phone would let it through with a flag, and the desktop apps would offer a prompt. Saving there would outlast the draft."
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 16
    wrappingWidth: 230
---
flowchart TD
  NEW["`**New reusable label**<br/>No description yet`"]
  PLACE{{"`**Where is it entered?**`"}}
  STOP["`**Refuse the write**<br/>Describe or use once`"]
  ASK["`**Ask in the card**<br/>What does it mean?`"]
  PASS["`**Allow the label**<br/>Flag missing text`"]
  ONCE["`**Use once**<br/>Skip the sentence`"]
  SAVE["`**Save immediately**<br/>Insert the label`"]
  BACK["`**Go back**<br/>Keep the draft`"]
  KEEP["`**Label stays defined**<br/>Still unused`"]
  NEW -.-> PLACE
  PLACE -.->|"bob capture or<br/>bob task relate"| STOP
  PLACE -.->|"Mac capture or<br/>desktop Obsidian"| ASK
  PLACE -.->|"Obsidian<br/>on a phone"| PASS
  ASK -.->|"Ctrl+D"| ONCE
  ASK -.->|"Return with text"| SAVE
  ASK -.->|"Esc"| BACK
  SAVE -.->|"If draft is discarded"| KEEP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class NEW,ASK,PASS,ONCE,SAVE,BACK,KEEP focus
  class PLACE decision
  class STOP risk
  class NEW,PLACE,STOP,ASK,PASS,ONCE,SAVE,BACK,KEEP proposed
```

## older-versions

```yaml
anchor: |-
  An unknown key makes today's parsers skip the whole entry
question: |-
  What would an older version of bob skip if a description appeared in config.yml or in the label journal?
illustrates: |-
  Older versions of bob would skip an entire label entry containing an unknown config key, whereas the proposed journal would let them skip just the new event.
caption: The proposed journal preserves label effects on older machines, though they would report the new event as a malformed line.
review: "541.219×516 px, fit 100.0%, question and visual checks passed, 0 revisions"
```

```mermaid
---
title: "What would older versions of bob skip?"
accTitle: "The risk of adding label descriptions before every machine is upgraded"
accDescr: "In config.yml an unknown key would cost the label its effect. In the proposed journal an older version would skip the event and report a malformed line."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 32
    wrappingWidth: 245
---
flowchart TD
  WHERE{{"`**Where is the description?**`"}}
  CONFIG["`**Unknown key**<br/>Skip the entire label entry`"]
  JOURNAL["`**Unknown event**<br/>Skip only that event`"]
  LOST["`**implemented by**<br/>Stops completing tasks`"]
  WARN["`**Malformed line reported**<br/>Configured effects still work`"]
  WHERE -.->|"If added to config.yml"| CONFIG
  WHERE -.->|"Proposed journal event"| JOURNAL
  CONFIG -.->|"Effect lost"| LOST
  JOURNAL -.->|"Effect kept"| WARN
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class WHERE decision
  class CONFIG,LOST risk
  class JOURNAL,WARN focus
  class JOURNAL,WARN proposed
```

## rename-description

```yaml
anchor: |-
  Ask for new text if the target has none.
question: |-
  Which sentence survives when a described label is renamed or reversed?
illustrates: |-
  When the new name lacks a sentence, bob would transfer the old text for an ordinary rename and ask for fresh text for a reversal.
caption: The proposed rename always clears the old name’s text and transfers it only if the direction stays the same and the destination lacks text.
review: "631.053×786 px, fit 100.0%, question and visual checks passed, 0 revisions"
```

```mermaid
---
title: "Which description survives a rename?"
accTitle: "Proposed rename rules for a label that already has a description"
accDescr: "The new name keeps its own text if present. Otherwise a reversal needs fresh text and an ordinary rename transfers the sentence. In every case clear the old name's description."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 20
    wrappingWidth: 240
---
flowchart TD
  START["`**Proposed rename**<br/>Old label has a description`"]
  HAS{{"`**New name already described?**`"}}
  FLIP{{"`**Direction reversed?**`"}}
  RETAIN["`**Keep**<br/>New name’s own text`"]
  FRESH["`**Ask**<br/>Get a new sentence`"]
  MOVE["`**Transfer**<br/>Use the old sentence`"]
  CLEAR["`**In every case**<br/>Clear the old name’s text`"]
  START -.-> HAS
  HAS -.->|Yes| RETAIN
  HAS -.->|No| FLIP
  FLIP -.->|Yes| FRESH
  FLIP -.->|No| MOVE
  RETAIN -.-> CLEAR
  FRESH -.-> CLEAR
  MOVE -.-> CLEAR
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class START,CLEAR focus
  class HAS,FLIP decision
  class RETAIN,FRESH,MOVE outcome
  class START,HAS,FLIP,RETAIN,FRESH,MOVE,CLEAR proposed
```
