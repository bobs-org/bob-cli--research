# Diagram proposals: Put every task an agent picks up into today's note

Proposals for the swarm linker. Each diagram restates only what the source report says.

```yaml
source: research:202612/agent_task_today_links/agent_task_today_links__final.md
producer: research.bob-cli-183.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## pickup-receipt

```yaml
anchor: |-
  records what Bob has linked today
question: |-
  How would Bob handle a missing link at pickup?
illustrates: |-
  The proposed pickup check would use the Mac’s receipt to tell whether Bob had already linked a task that is missing from today’s note.
caption: "At pickup, Bob would link an eligible task from Keep and leave a deliberately removed link alone for the day."
review: "464.582×828 px, fit 100.0%, question and visual checks passed, both histories lead to the correct decision, arrows clear, 0 revisions"
```

```mermaid
---
title: "How would Bob handle a missing link at pickup?"
accTitle: "Proposed pickup check for an eligible task missing from today's note"
accDescr: "Either history leaves no link at pickup. A receipt tells Bob to respect a removal, while a task from Keep with no receipt gets a link."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 30
    wrappingWidth: 235
---
flowchart TD
  KEEP["`**Task from Keep**<br/>Never linked today`"]
  CAP["`**Capture adds a link**<br/>The Mac saves a receipt`"]
  DEL["`**You remove the link**<br/>The receipt remains`"]
  CHECK["`**Mac pickup check**<br/>No link in either case`"]
  SEEN{{"`**Receipt for this task today?**`"}}
  ADD["`**Add the link**<br/>Record it on the Mac`"]
  SKIP["`**Leave it out**<br/>Respect the removal`"]
  CAP -.->|Before pickup| DEL
  KEEP -.->|After pickup| CHECK
  DEL -.->|After pickup| CHECK
  CHECK -.-> SEEN
  SEEN -.->|No| ADD
  SEEN -.->|Yes| SKIP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class KEEP,CAP,DEL,CHECK focus
  class SEEN decision
  class ADD,SKIP outcome
  class CAP,CHECK,SEEN,ADD,SKIP proposed
```

## capture-home

```yaml
anchor: |-
  use the current inbox card without its "keep" choice
question: |-
  How would Capture give an agent task a home?
illustrates: |-
  The proposed Capture card would put a new task’s home and block ID in the draft and require an existing inbox task to move before tagging.
caption: "Capture would give a new task a home in the draft and move an inbox task before tagging it and adding any needed link."
review: "654.794×892 px, fit 99.7%, question and visual checks passed, new task, cancellation and move paths are distinct, 1 revision"
```

```mermaid
---
title: "How would Capture give an agent task a home?"
accTitle: "Proposed Capture flow for a missing home"
accDescr: "Return opens a card for missing fields. A new task gets its home in the draft. An inbox task must move before the tag and any link are saved together."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 16
    wrappingWidth: 245
---
flowchart TD
  NEED["`**Capture preview**<br/>Home needed for #agent`"]
  TASK{{"`**Already in an inbox?**`"}}
  NEW["`**File under**<br/>Inboxes are excluded`"]
  EXIST["`**Inbox card**<br/>A move is required`"]
  ID["`**Block ID**<br/>Suggest one if missing`"]
  DRAFT["`**Update the draft**<br/>Use home and block ID`"]
  MOVE["`**One write**<br/>Move, then tag`"]
  PATH["`**Link if needed**<br/>Use the new path`"]
  ESC["`**Escape**<br/>Keep draft intact`"]
  NEED -.->|Return| TASK
  TASK -.->|No, new task| NEW
  TASK -.->|Yes| EXIST
  NEW -.->|Choose home| ID
  NEW -.->|Cancel| ESC
  ID -.->|Accept| DRAFT
  EXIST -.->|Submit with home and ID| MOVE
  MOVE -.->|In the same write| PATH
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class NEED,NEW,EXIST,ID focus
  class TASK decision
  class DRAFT,MOVE,PATH,ESC outcome
  class NEED,TASK,NEW,EXIST,ID,DRAFT,MOVE,PATH,ESC proposed
```

## blocked-schedule

```yaml
anchor: |-
  Check for Blocked before calling any link code.
question: |-
  Why check for Blocked before linking?
illustrates: |-
  The ordinary link removed a future date in a test, while the proposed check would keep that date and defer linking until pickup.
caption: "Checking for Blocked first would preserve the schedule and prevent an ordinary link from letting the agent start early."
review: "588.031×505 px, fit 100.0%, question and visual checks passed, tested effect and conditional risk distinct from proposal, 1 revision"
```

```mermaid
---
title: "Why check for Blocked before linking?"
accTitle: "Ordinary linking compared with the proposed agent tag for a scheduled task"
accDescr: "In a test, the ordinary link removed a future date. The proposal keeps the date, tags without linking and checks for a link only on later pickup."
config:
  flowchart:
    rankSpacing: 28
    nodeSpacing: 32
    wrappingWidth: 220
---
flowchart TD
  subgraph PROPOSAL["Proposed #agent behavior"]
    direction TB
    LATER["`**Scheduled task**<br/>Future date`"]
    HOLD["`**Tag without linking**<br/>Keep the date`"]
    CHECK["`**Pickup check**<br/>Link if still needed`"]
    LATER -.->|Blocked at tagging| HOLD
    HOLD -.->|If picked up later| CHECK
  end
  subgraph TEST["Ordinary link in a test"]
    direction TB
    NOW["`**Scheduled task**<br/>Future date`"]
    LOSS["`**Capture**<br/>Removes the future date`"]
    EARLY["`**Risk**<br/>Agent could start early`"]
    NOW -->|Use ! to link| LOSS
    LOSS -.->|If tagged for an agent| EARLY
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class NOW,LATER focus
  class LOSS,EARLY risk
  class HOLD,CHECK outcome
  class HOLD,CHECK proposed
  style TEST fill:none,stroke:#C0392B
  style PROPOSAL fill:none,stroke:#2E7D4F
```
