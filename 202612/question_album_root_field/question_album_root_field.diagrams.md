# Diagram proposals: Question album: file each answer under its task's root

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/question_album_root_field/question_album_root_field__final.md
producer: research.bob-cli-15o.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## question-root

```yaml
anchor: |-
  the root you name, then the root the record already has
question: |-
  Which root wins when filing or refiling a question, and when would Bob ask?
illustrates: |-
  Bob would check for an override and a saved root before consulting the task, then ask if the task has no usable root.
caption: "A valid filing override would win, followed by the saved root and then the task’s root parent."
review: "659.306×848 px, fit 99.0%. The priority and inbox branches answer the question with clear labels and arrows. 1 revision."
```

```mermaid
---
title: "Which root would a question record use?"
accDescr: "The proposal gives an explicit choice priority over a saved root, then uses the task's root parent. An inbox or missing task root prompts a choice."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 260
---
flowchart TD
  NAMED{{"`**Root named at filing?**`"}}
  CHOICE["`**Use named root**<br/>Must be valid`"]
  SAVED{{"`**Root on record?**`"}}
  KEEP["`**Keep saved root**<br/>Even if task moved`"]
  TASK["`**Find task’s root parent**<br/>Honor its root field`"]
  USABLE{{"`**Usable task root?**`"}}
  USE["`**Save task root**<br/>Area or root project`"]
  ASK["`**Ask for a root**<br/>Explain why`"]
  NAMED -.->|"Yes"| CHOICE
  NAMED -.->|"No"| SAVED
  SAVED -.->|"Yes"| KEEP
  SAVED -.->|"No"| TASK
  TASK -.-> USABLE
  USABLE -.->|"Yes"| USE
  USABLE -.->|"No, inbox or missing"| ASK
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class NAMED,SAVED,USABLE decision
  class TASK,ASK focus
  class CHOICE,KEEP,USE outcome
  class NAMED,SAVED,USABLE,TASK,ASK,CHOICE,KEEP,USE proposed
```

## mac-return

```yaml
anchor: |-
  for a bare close, stop there and ask for a second Return.
question: |-
  What happens to a complete bare close today, and when would Mac Capture need a second Return?
illustrates: |-
  Mac Capture would replace today’s refusal with a check that the answer preview was already on screen when you pressed Return.
caption: "For a complete `!note:id` close on Mac, an early Return would show the answer and a second Return would file it."
review: "640.385×743 px, fit 100.0%. Both timings are clear, with Today on the left and visible arrowheads on both filing paths. 1 revision."
```

```mermaid
---
title: "When would Return file an answer on Mac?"
accDescr: "Today a bare close fails even with a complete form. Under the proposal, Return must follow a visible answer preview. Either timing leads to a single record and Done together."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 250
---
flowchart TD
  subgraph PLAN["Proposed"]
    P["`**Bare close**<br/>Form complete`"]
    SEEN{{"`**Answer already visible?**`"}}
    WAIT["`**Show the preview**<br/>Wait for confirmation`"]
    SAVE["`**File and close**<br/>Record and Done together`"]
    P -.->|"Return"| SEEN
    SEEN -.->|"Yes"| SAVE
    SEEN -.->|"No"| WAIT
    WAIT -.->|"Second Return"| SAVE
  end
  subgraph NOW["Today"]
    T["`**Bare close**<br/>Form complete`"]
    REFUSE["`**Filing refused**<br/>Nothing to edit`"]
    T -->|"Return"| REFUSE
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class T,P focus
  class REFUSE,SEEN,WAIT decision
  class SAVE outcome
  class P,SEEN,WAIT,SAVE proposed
  style NOW fill:none,stroke:#3B78C2
  style PLAN fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

## album-switch

```yaml
anchor: |-
  Supporting both schemas would avoid the gap,
question: |-
  When could the proposed album switch interrupt filing, and how could the pause be avoided?
illustrates: |-
  Old hosts would reject the new field, while hosts running the new question code against the old album would refuse to file unless both schemas were supported.
caption: "Once every host supports root, switching the question code and the preapproved album back to back would limit the filing pause."
review: "713.502×650 px, fit 91.5%. Both compatibility risks and the alternative are clear, with distinct branches and readable labels. 1 revision."
```

```mermaid
---
title: "Could the proposed album switch block filing?"
accDescr: "They reject the new field. Once every host supports root, the proposed change briefly blocks filing while the album is still old. Supporting both schemas avoids the pause."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 12
    wrappingWidth: 255
---
flowchart TD
  READY{{"`**All hosts support root?**`"}}
  BLOCK["`**Update old hosts**<br/>They reject the new field`"]
  PAUSE{{"`**Can filing pause briefly?**`"}}
  NEXT["`**Proposed rollout**<br/>New code, old album`"]
  GAP["`**Filing blocked until switch**<br/>Questions stay open`"]
  BOTH["`**Alternative**<br/>Support both schemas`"]
  OPEN["`**No filing pause**<br/>Retain topic code and tests`"]
  READY -.->|"No"| BLOCK
  READY -.->|"Yes"| PAUSE
  PAUSE -.->|"Yes"| NEXT
  PAUSE -.->|"No"| BOTH
  NEXT -.-> GAP
  BOTH -.-> OPEN
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class READY,PAUSE decision
  class NEXT,BOTH,OPEN focus
  class GAP,BLOCK risk
  class READY,PAUSE,NEXT,BOTH,OPEN,GAP,BLOCK proposed
```
