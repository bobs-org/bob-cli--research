# Diagram proposals: Question tasks: answer first, file on Done

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/question_tasks_answer_then_file/question_tasks_answer_then_file__final.md
producer: research.bob-cli-13r.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 4 of 4 Mermaid diagrams"
```

## question-bead-receipt

```yaml
anchor: |-
  The delegated one matters because `bob` beads
question: |-
  When would a question bead need an answer receipt?
illustrates: |-
  The proposed sase-core check would cover ordinary closes, status updates and delegated closes, requiring an answer receipt only for a done return.
caption: On any of the three routes, the proposed check would refuse a done close without an answer receipt, even when a child epic lands.
review: "619.776x590 px, fit 100.0%; traced every close route and return outcome; question and visual checks passed; 2 revisions"
```

```mermaid
---
title: "When would a question bead need an answer receipt?"
accTitle: "Proposed answer check for question beads"
accDescr: "Any of three close routes would check the return in sase-core. Done requires a receipt. Partial and declined pass without one."
config:
  layout: dagre
  flowchart:
    rankSpacing: 48
    nodeSpacing: 28
    wrappingWidth: 240
---
flowchart TD
  A["`**Ordinary close**`"]
  B["`**Status update**<br/>Set to closed`"]
  C["`**Delegated close**<br/>Child epic lands`"]
  R{{"`**Return outcome?**`"}}
  P["`**Check passes**<br/>No answer required`"]
  Q{{"`**Receipt on return?**`"}}
  OK["`**Check passes**<br/>Receipt present`"]
  STOP["`**Close refused**<br/>Run sase bob answer`"]
  A -.-> R
  B -.-> R
  C -.-> R
  R -.->|"partial or declined"| P
  R -.->|"done"| Q
  Q -.->|"Yes"| OK
  Q -.->|"No"| STOP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class A,B,C,P,OK focus
  class R,Q decision
  class STOP risk
  class R,Q,P,OK,STOP proposed
```

## protect-question-type

```yaml
anchor: |-
  For question tasks, always use the second behavior.
question: |-
  Can naming a Pomodoro remove the question type?
illustrates: |-
  A new BUILD Pomodoro stripped the question type in capture, while the proposal would keep QUESTION on the task and warn for MEET.
caption: The proposal would preserve QUESTION when naming or renaming a Pomodoro, leaving only deliberate edits to the task able to change its type.
review: "784.938x587 px, fit 83.2%; compared the observed loss with both proposed naming outcomes; question and visual checks passed; 2 revisions"
```

```mermaid
---
title: "Can naming a Pomodoro remove the question type?"
accTitle: "Current and proposed handling of linked questions"
accDescr: "A new BUILD Pomodoro can retype a question today. Under the proposal, naming preserves QUESTION and Bob warns for MEET."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 14
    wrappingWidth: 200
---
flowchart TD
  subgraph NEXT["Proposed protection"]
    Q2["`**Linked task**<br/>Type QUESTION`"]
    M{{"`**Is it MEET?**`"}}
    WARN["`**Keep QUESTION**<br/>Bob warns`"]
    BOTH["`**Keep QUESTION**<br/>BUILD + QUESTION`"]
    Q2 -.->|"Name or rename<br/>the Pomodoro"| M
    M -.->|"Yes"| WARN
    M -.->|"No, for example BUILD"| BOTH
  end
  subgraph NOW["Today · observed in capture"]
    Q1["`**Linked task**<br/>Type QUESTION`"]
    LOST["`**Type becomes BUILD**<br/>Question type lost`"]
    Q1 -->|"Name a new<br/>BUILD Pomodoro"| LOST
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef proposed stroke-dasharray:5 3
  class Q1,Q2,WARN,BOTH focus
  class LOST risk
  class M decision
  class Q2,M,WARN,BOTH proposed
  style NOW fill:none,stroke:#C0392B
  style NEXT fill:none,stroke:#3B78C2,stroke-dasharray:5 3
```

## obsidian-close-retry

```yaml
anchor: |-
  Obsidian's existing close then runs unchanged.
question: |-
  What would an interrupted Obsidian close save?
illustrates: |-
  The proposed Obsidian flow separates Esc before filing from a failed close after Bob has written the topic, record, index and answer bullet together.
caption: Esc would write nothing, while a failed close after filing would leave the task open and linked so a retry updates the same record.
review: "541.863x890 px, fit 100.0%; followed Esc, success, failure and retry; question and visual checks passed; 1 revision"
```

```mermaid
---
title: "What would an interrupted Obsidian close save?"
accTitle: "Proposed Obsidian filing and retry behavior"
accDescr: "Escape before filing leaves the vault untouched. If closing fails after filing, the open task keeps its link and a retry updates the same record."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 26
    wrappingWidth: 250
---
flowchart TD
  FORM{{"`**All cards confirmed?**`"}}
  EARLY["`**Task stays open**<br/>Nothing written`"]
  SAVE["`**One write by Bob**<br/>Topic, record, index, bullet`"]
  CLOSE{{"`**Does the close succeed?**`"}}
  DONE["`**Done**<br/>Record linked`"]
  LATE["`**Task stays open**<br/>Record still linked`"]
  AGAIN["`**Same record**<br/>Bob updates it`"]
  FORM -.->|"No, Esc at any card"| EARLY
  FORM -.->|"Yes"| SAVE
  SAVE -.->|"Obsidian tries to close"| CLOSE
  CLOSE -.->|"Yes"| DONE
  CLOSE -.->|"No, close fails"| LATE
  LATE -.->|"Retry"| AGAIN
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class FORM,CLOSE decision
  class SAVE,EARLY,LATE focus
  class DONE,AGAIN outcome
  class FORM,EARLY,SAVE,CLOSE,DONE,LATE,AGAIN proposed
```

## record-identity

```yaml
anchor: |-
  Never adopt a record because its title matches.
question: |-
  Which record would the Answer Card use?
illustrates: |-
  The proposed Answer Card would show differences against a linked record and reveal the Title field when an unrelated record occupies the filename.
caption: Only a link would identify a record to update, and its current answer would take precedence if the task’s accepted answer differs.
review: "627.447x714 px, fit 100.0%; checked both ways to each outcome and the two conflict cases; question and visual checks passed; 1 revision"
```

```mermaid
---
title: "Which record would the Answer Card use?"
accTitle: "Proposed handling of linked records and name collisions"
accDescr: "A link identifies the record to update. If its answer differs, the card starts from the record. A filename taken by an unrelated record brings up the Title field."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 24
    wrappingWidth: 230
---
flowchart TD
  LINK{{"`**Record linked to task?**`"}}
  DIFF{{"`**Answers differ?**`"}}
  COPY["`**Prefill from record**<br/>Show the difference`"]
  UPDATE["`**On close**<br/>Update linked record`"]
  TAKEN{{"`**Filename taken?**`"}}
  FIELD["`**Show Title field**<br/>Keep other record intact`"]
  CREATE["`**On close**<br/>Create a new record`"]
  LINK -.->|"Yes"| DIFF
  LINK -.->|"No"| TAKEN
  DIFF -.->|"Yes"| COPY
  DIFF -.->|"No"| UPDATE
  COPY -.->|"Confirm"| UPDATE
  TAKEN -.->|"Yes"| FIELD
  TAKEN -.->|"No"| CREATE
  FIELD -.->|"Confirm"| CREATE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class LINK,DIFF,TAKEN decision
  class COPY,FIELD focus
  class UPDATE,CREATE outcome
  class LINK,DIFF,COPY,UPDATE,TAKEN,FIELD,CREATE proposed
```
