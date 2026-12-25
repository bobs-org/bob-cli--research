# Diagram proposals: Ctrl+Enter on a task in review: show the agent's work, then close

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/ctrl_enter_review_card/ctrl_enter_review_card__final.md
producer: research.bob-cli-16m.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## accept-after-close

```yaml
anchor: |-
  It updates the agent note and never reads or writes the task.
question: |-
  After Enter on returned work, what can still prevent acceptance?
illustrates: |-
  The proposed card asks again if the task or run changed, skips acceptance on cancellation and keeps the task closed if the note update fails.
caption: "With actions enabled, Bob marks a matching run accepted only after the task closes, and a failed update never reopens it."
review: "642.465×938 px, fit 95.2%, question and visual checks passed, followed both checks and the two update outcomes, 1 revision"
```

```mermaid
---
title: "When would the card accept returned work?"
accTitle: "Proposed close and acceptance checks"
accDescr: "For a matching returned run with actions on, changed data triggers another review. A canceled close skips acceptance. A failed note update leaves the task closed."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 20
    wrappingWidth: 260
---
flowchart TD
  REVIEW["`**Proposed review**<br/>Enter on returned work`"]
  CHANGED{{"`**Line, run or state changed?**`"}}
  AGAIN["`**Redraw the card**<br/>Ask again`"]
  CLOSE["`**Normal close**<br/>Keep any task prompts`"]
  DONE{{"`**Did the task close?**`"}}
  SKIP["`**No acceptance**<br/>Close canceled`"]
  NOTE["`**Agent note only**<br/>Record acceptance`"]
  OK["`**Run accepted**<br/>Task stays closed`"]
  NOTICE["`**Show a notice**<br/>Task stays closed`"]
  REVIEW -.-> CHANGED
  CHANGED -.->|Yes| AGAIN
  CHANGED -.->|No| CLOSE
  CLOSE -.-> DONE
  DONE -.->|No| SKIP
  DONE -.->|Yes| NOTE
  NOTE -.->|Update succeeds| OK
  NOTE -.->|Update fails| NOTICE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class REVIEW,CLOSE,AGAIN,NOTE,SKIP,NOTICE focus
  class CHANGED,DONE decision
  class OK outcome
  class REVIEW,CHANGED,AGAIN,CLOSE,DONE,SKIP,NOTE,OK,NOTICE proposed
```

## review-fallback

```yaml
anchor: |-
  on desktop, when Ctrl+Enter would close an open task
question: |-
  When would desktop Ctrl+Enter skip the Agent Card, and what if the card fails after opening?
illustrates: |-
  The proposed desktop shortcut falls back to the usual close if it finds no waiting agent or cannot open the card, but a later failure still requires a key press.
caption: "Once the Agent Card appears, a failure cannot close the task on its own."
review: "603.999×914 px, fit 97.7%, question and visual checks passed, traced both fallback paths and the visible card boundary, 1 revision"
```

```mermaid
---
title: "When would Ctrl+Enter skip the Agent Card?"
accTitle: "Proposed fallback for a desktop task close"
accDescr: "For an open task or a link to it, no waiting agent in memory or a failure to open the card leads to the normal close. Once the card appears, even a failure cannot close the task by itself."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 20
    wrappingWidth: 260
---
flowchart TD
  KEY["`**Proposed desktop close**<br/>Open task or Task Link`"]
  FOUND{{"`**Waiting agent found?**`"}}
  OPEN{{"`**Does the card appear?**`"}}
  NORMAL["`**Normal close**<br/>Either path skips review`"]
  CARD["`**Agent Card visible**<br/>Nothing written yet`"]
  CANCEL["`**Task stays open**<br/>Nothing changes`"]
  LATE["`**No automatic close**<br/>A key press is required`"]
  KEY -.->|Check task line in memory| FOUND
  FOUND -.->|"No match or<br/>unusable note"| NORMAL
  FOUND -.->|Yes| OPEN
  OPEN -.->|Fails to open| NORMAL
  OPEN -.->|Yes| CARD
  CARD -.->|Esc| CANCEL
  CARD -.->|Card fails later| LATE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class KEY,CARD focus
  class FOUND,OPEN decision
  class NORMAL,CANCEL,LATE outcome
  class KEY,FOUND,OPEN,NORMAL,CARD,CANCEL,LATE proposed
```

## runtime-comparison

```yaml
anchor: |-
  SASE reports the start of the *last* turn only.
question: |-
  Why does the card show only 20 minutes for bob-cli-15y?
illustrates: |-
  The comparison shows how the proposed card would use the full timeline to separate time running from time awaiting an answer on the same run.
caption: "Today’s card measures from the last turn, while the full timeline shows 1h 46m running and 6h 25m waiting for an answer."
review: "678.875×397 px, fit 96.2%, question and visual checks passed, matched all three durations and checked left-to-right reading, 1 revision"
```

```mermaid
---
title: "Why does bob-cli-15y show only 20 minutes?"
accTitle: "One run measured two ways"
accDescr: "The current card measures from the last turn's start. The proposed card uses the full timeline to distinguish one hour and 46 minutes running from six hours and 25 minutes waiting for an answer."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 18
    wrappingWidth: 260
---
flowchart TD
  subgraph PROPOSAL["Proposed"]
    direction TB
    FULL["`**Time source**<br/>Full run timeline`"]
    RUN["`**Running**<br/>1h 46m elapsed`"]
    WAIT["`**Needs you**<br/>6h 25m waiting`"]
    FULL -.->|Running| RUN
    FULL -.->|Awaiting an answer| WAIT
  end
  subgraph TODAY["Today"]
    direction TB
    START["`**Time source**<br/>Last turn’s start`"]
    SINGLE["`**Agent Card**<br/>20 minutes`"]
    START -->|Until the run ends| SINGLE
  end
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class START,SINGLE muted
  class FULL,WAIT focus
  class RUN outcome
  class FULL,RUN,WAIT proposed
  style TODAY fill:none,stroke:#6B7280
  style PROPOSAL fill:none,stroke:#3B78C2,stroke-dasharray:5 3
```
