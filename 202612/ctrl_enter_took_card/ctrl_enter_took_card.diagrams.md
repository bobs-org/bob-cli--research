# Diagram proposals: The Took card: closing a planned task records its past Pomodoro

Proposals for the swarm linker. Each diagram restates only what the source report says.

```yaml
source: research:202612/ctrl_enter_took_card/ctrl_enter_took_card__final.md
producer: research.9k.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 2 of 2 Mermaid diagrams"
```

## shared-plan

```yaml
anchor: |-
  a close knows exactly *what*.
question: |-
  Which parts of a shared plan enter history when one task closes?
illustrates: |-
  Reusing a named placeholder can pull sibling links and prose into the past session, while the proposed Took card moves only the chosen link and its child notes.
caption: The proposed close gives the finished task its own session and leaves other links and notes in the plan.
review: "838.875×397 px, fit 77.8%. Question and visual checks passed. One revision separated the two outcomes clearly at PDF size."
```

```mermaid
---
title: "What moves from a shared plan into history?"
accTitle: "Named placeholder reuse and the proposed Took card"
accDescr: "Reusing a named placeholder can take other links and prose into a past session. The proposed close moves just the selected link with its child notes."
config:
  flowchart:
    nodeSpacing: 10
    rankSpacing: 18
    wrappingWidth: 260
---
flowchart TB
  subgraph TOOK["Proposed · Close by task ID"]
    direction TB
    D["`**Task link**<br/>To close`"]
    E["`**Siblings**<br/>Links, prose`"]
    F["`**Past session**<br/>Link + its notes`"]
    G["`**Plan**<br/>Other items`"]
    D -.->|"enters"| F
    E -.->|"stay in"| G
  end
  subgraph NOW["Today · Reuse with x=NAME"]
    direction TB
    A["`**Task link**<br/>To close`"]
    B["`**Siblings**<br/>Links, prose`"]
    C["`**Past session**<br/>Both together`"]
    A -->|"enters"| C
    B -->|"can enter"| C
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class A,B,D,E focus
  class C risk
  class F,G outcome
  class D,E,F,G proposed
  style NOW fill:none,stroke:#C0392B
  style TOOK fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

## duration-choice

```yaml
anchor: |-
  No free 10m slot · try 5m or finish without time
question: |-
  When does one digit record time, when must I confirm, and what if the duration will not fit?
illustrates: |-
  The proposed card accepts a clean fit immediately, explains a trim or Gap Note before confirmation, and leaves the choice of another slot to the user.
caption: A clean slot takes one press. Trims and annotated gaps need confirmation. If nothing fits, shorten the session, close without time, or cancel.
review: "744×762 px, fit 87.7%. Question and visual checks passed. One revision shortened the labels so all four branches fit."
```

```mermaid
---
title: "Proposed Took card · When is one digit enough?"
accTitle: "How a duration key behaves on the proposed Took card"
accDescr: "Clean slots take one press. A trim or gap note needs confirmation. If no slot fits, try less time, close without a session or cancel."
config:
  flowchart:
    nodeSpacing: 10
    rankSpacing: 16
    wrappingWidth: 260
---
flowchart TD
  SLOT{{"`**Slot usable?**`"}}
  CLEAN{{"`**Clean fit?**`"}}
  ELSEWHERE{{"`**Fits elsewhere?**`"}}
  ONCE["`**One press**<br/>Record<br/>and close`"]
  WHY["`**First press**<br/>Show trim<br/>or gap note`"]
  AGAIN["`**Confirmed**<br/>Record<br/>and close`"]
  PICK["`**Other slots**<br/>Pick explicitly`"]
  NOFIT["`**Try less time**<br/>0 skips time<br/>Esc cancels`"]
  SLOT -.->|"Yes"| CLEAN
  SLOT -.->|"No"| ELSEWHERE
  CLEAN -.->|"Yes"| ONCE
  CLEAN -.->|"No"| WHY
  WHY -.->|"Repeat digit"| AGAIN
  ELSEWHERE -.->|"Yes"| PICK
  ELSEWHERE -.->|"No"| NOFIT
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class SLOT,CLEAN,ELSEWHERE decision
  class WHY,PICK,NOFIT focus
  class ONCE,AGAIN outcome
  class SLOT,CLEAN,ELSEWHERE,WHY,PICK,NOFIT,ONCE,AGAIN proposed
```
