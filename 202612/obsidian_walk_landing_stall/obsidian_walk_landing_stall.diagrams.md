# Diagram proposals: Why the morning review walk stalls when it changes notes, and what to fix

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/obsidian_walk_landing_stall/obsidian_walk_landing_stall__final.md
producer: research.bob-cli-17p.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## answer-before-switch

```yaml
anchor: |-
  The walk then saves the note, reads it back and reads the next one before opening it
question: |-
  Why can one answer delay the next note before it opens?
illustrates: |-
  A single write falls short of the two-note threshold, so card repaints delay the save and both reads before the switch forces another refresh.
caption: The answer starts repaints before the next note opens, and opening that note triggers another refresh.
review: "724.5×822 px, fit 90.1%, question and visual checks passed, both refreshes and the guarded reads are clear, 1 revision"
```

```mermaid
---
title: "Why can one answer delay a note switch?"
config:
  sequence:
    actorMargin: 34
    diagramMarginX: 12
    messageMargin: 30
    mirrorActors: false
---
sequenceDiagram
  autonumber
  participant W as Review walk
  participant R as Reports
  participant C as Property cards
  Note over W,C: Bob defers refreshes only if two different notes change within 100 ms.
  W->>R: Write to one note<br/>Four reports go stale
  R->>C: Notify immediately
  C->>C: Repaint every tab
  Note over W,C: The save and both reads wait behind repaints.
  W->>W: Save and read back<br/>the current note
  W->>W: Read the next note
  W->>R: Opening that note<br/>forces a refresh
  R->>C: Notify at the start<br/>and finish
  C->>C: Repaint even if<br/>nothing changed
```

## repaint-visible-tabs

```yaml
anchor: |-
  Mark hidden editors as needing a repaint, and do it when the tab is shown.
question: |-
  Which tabs repaint when a report returns today and under the proposal?
illustrates: |-
  The proposal would check for a change in content or error state before checking which editors are visible and marking hidden tabs for repaint.
caption: When content or error state changes, the proposal would repaint visible editors immediately and hidden tabs when they return to view.
review: "772.734×837 px, fit 84.5%, question and visual checks passed, both decisions and all three outcomes are readable, 2 revisions"
```

```mermaid
---
title: "Which tabs repaint when a report returns?"
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 12
    wrappingWidth: 260
---
flowchart TD
  subgraph NEXT["Proposed"]
    B["`**Report returns**`"]
    CH{{"`**Content or error**<br/>**state changed?**`"}}
    SAME["`**Stay quiet**<br/>No repaint`"]
    ALERT["`**Notify**<br/>For each editor`"]
    VIS{{"`**Editor visible?**`"}}
    SHOW["`**Repaint now**<br/>Include visible<br/>splits`"]
    LATER["`**Mark tab**<br/>Repaint when<br/>shown`"]
    B -.-> CH
    CH -.->|No| SAME
    CH -.->|Yes| ALERT
    ALERT -.-> VIS
    VIS -.->|Yes| SHOW
    VIS -.->|No| LATER
  end
  subgraph NOW["Today"]
    A["`**Report returns**`"]
    ALL["`**Notify**<br/>Every time`"]
    ALLTABS["`**Repaint**<br/>All open tabs`"]
    A --> ALL --> ALLTABS
  end
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class A,ALL,ALLTABS,B,ALERT focus
  class CH,VIS decision
  class SAME,SHOW,LATER outcome
  class B,CH,SAME,ALERT,VIS,SHOW,LATER proposed
  style NOW fill:none,stroke:#3B78C2
  style NEXT fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

## hold-and-lock

```yaml
anchor: |-
  Tie the lock to the landing instead of a 3 s timer
question: |-
  What releases the proposed refresh hold and the walk lock during a slow switch?
illustrates: |-
  The proposed refresh hold ends after the next note paints or at 2.5 seconds, while the walk lock follows the landing with its own timeout.
caption: The proposed hold lasts at most 2.5 seconds, while the walk unlocks on success, failure, cancellation or a separate timeout.
review: "865.125×553 px, fit 75.5%, question and visual checks passed, each fallback leads to its own release, 2 revisions"
```

```mermaid
---
title: "What releases each proposed safeguard?"
config:
  flowchart:
    rankSpacing: 28
    nodeSpacing: 12
    wrappingWidth: 260
---
flowchart TD
  subgraph WALK["Proposed walk lock"]
    L["`**Switch in progress**<br/>Keep the walk locked`"]
    FIN["`**Landing ends**<br/>Success, failure<br/>or cancellation`"]
    OUT["`**Bounded**<br/>**timeout**`"]
    U["`**Unlock walk**<br/>On either event`"]
    L -.->|On completion| FIN
    L -.->|Fallback| OUT
    FIN -.-> U
    OUT -.-> U
  end
  subgraph REFRESH["Proposed refresh hold"]
    H["`**Answer commits**<br/>Hold background refreshes`"]
    P["`**Next note**<br/>**paints**`"]
    LIM["`**Time limit**<br/>2.5 s`"]
    R["`**Release hold**<br/>On either event`"]
    H -.->|On paint| P
    H -.->|Fallback| LIM
    P -.-> R
    LIM -.-> R
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class H,L focus
  class P,LIM,FIN,OUT decision
  class R,U outcome
  class H,P,LIM,R,L,FIN,OUT,U proposed
  style REFRESH fill:none,stroke:#3B78C2,stroke-dasharray:5 3
  style WALK fill:none,stroke:#3B78C2,stroke-dasharray:5 3
```
