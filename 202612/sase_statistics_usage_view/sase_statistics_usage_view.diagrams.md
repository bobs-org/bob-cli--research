# Diagram proposals: Statistics → Usage View & `sase stats usage`: Consolidated Design, Critique, and Architecture

Proposals for the swarm linker. Each diagram restates only what the source report says.

```yaml
source: research:202612/sase_statistics_usage_view/sase_statistics_usage_view__final.md
producer: research.74.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## window-sampling

```yaml
anchor: |-
  for incoming windows that were actually inserted or replaced in
question: |-
  When does an accepted update produce a new usage history sample?
illustrates: |-
  The proposed recorder checks each window separately, so an error or an untouched window gets no new reading even when the update is accepted.
caption: "With recording enabled, the proposed recorder keeps a merge winner’s first reading, significant changes, and 15-minute heartbeats."
review: "760.133×768 px, fit 85.9%, question and visual checks passed, three alternative triggers converge without crossing, 1 revision"
```

```mermaid
---
title: "Which readings would Usage save?"
accTitle: "Proposed sampling rule for an accepted usage update"
accDescr: "With history enabled, an incoming window must win the merge. After unlock, any one of three triggers qualifies it. Errors and cached siblings do not create readings."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 14
    wrappingWidth: 265
---
flowchart TD
  UPDATE["`**Accepted update**<br/>Check each window`"]
  WON{{"`**Window added or replaced?**`"}}
  MISS["`**No new reading**<br/>Error or untouched window`"]
  TEST["`**After releasing the lock**<br/>Check for any trigger`"]
  FIRST["`**First point**<br/>New series`"]
  CHANGE["`**Any of these changes**<br/>Usage shifts by at least<br/>0.05 percentage points<br/>Reset shifts by over 60 seconds<br/>State or overage changes`"]
  TIME["`**Heartbeat**<br/>At least 15 minutes<br/>since last sample`"]
  SAVE["`**Save a sample**<br/>Any one trigger suffices`"]
  UPDATE -.-> WON
  WON -.->|No| MISS
  WON -.->|Yes| TEST
  TEST -.-> FIRST
  TEST -.-> CHANGE
  TEST -.-> TIME
  FIRST -.-> SAVE
  CHANGE -.-> SAVE
  TIME -.-> SAVE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class UPDATE,MISS,TEST focus
  class WON,FIRST,CHANGE,TIME decision
  class SAVE outcome
  class WON,MISS,TEST,FIRST,CHANGE,TIME,SAVE proposed
```

## runout-evidence

```yaml
anchor: |-
  When `resets_at` is in the future and at least
question: |-
  When can Usage estimate time to exhaustion, and what can it show for a past date?
illustrates: |-
  The proposed query checks the reset time and elapsed cycle time before projecting runout, while a historical reset needs a follow-up reading to show recovery.
caption: "Live estimates need a future reset and sufficient elapsed time, while historical reports need an observed reading to confirm recovery."
review: "818.533×928 px, fit 79.8%, question and visual checks passed, both live checks and the historical branch are legible, 0 revisions"
```

```mermaid
---
title: "When would Usage estimate time to exhaustion?"
accTitle: "Proposed rules for live projections and historical evidence"
accDescr: "Live ranges need a known future reset and enough time in the current cycle. Historical ranges report the last and peak usage and require an observed reading for reset follow-up."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 14
    wrappingWidth: 245
---
flowchart TD
  LIVE{{"`**Range ends now?**`"}}
  PAST["`**Historical range**<br/>Last and peak usage<br/>No live projection`"]
  SEEN{{"`**Reading at or after reset?**`"}}
  FOUND["`**Reset follow-up**<br/>First such reading`"]
  NONE["`**No follow-up**<br/>Never infer recovery`"]
  RESET{{"`**Known future reset?**`"}}
  TIME{{"`**Both thresholds met?**<br/>1 hour and 5%<br/>of cycle elapsed`"}}
  WAIT["`**Withhold projection**<br/>Either test failed`"]
  SHOW["`**Estimate runout**<br/>Blend cycle and<br/>trailing 24-hour rates`"]
  LIVE -.->|No| PAST
  LIVE -.->|Yes| RESET
  PAST -.-> SEEN
  SEEN -.->|Yes| FOUND
  SEEN -.->|No| NONE
  RESET -.->|Yes| TIME
  RESET -.->|No| WAIT
  TIME -.->|No| WAIT
  TIME -.->|Yes| SHOW
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class LIVE,RESET,TIME,SEEN decision
  class PAST,NONE,WAIT muted
  class FOUND,SHOW outcome
  class LIVE,PAST,SEEN,FOUND,NONE,RESET,TIME,WAIT,SHOW proposed
```

## inspect-short-window

```yaml
anchor: |-
  third-party 5h window exhausted during the week
question: |-
  How can I inspect Agy’s five-hour limit when its weekly allowance still looks healthy?
illustrates: |-
  From Agy’s warning in the proposed overview, g compares all windows and Enter opens Agy’s peak usage and recovery times.
caption: "When a five-hour limit runs out despite ample weekly capacity, g compares windows and Enter opens the provider’s details."
review: "494.281×942 px, fit 94.8%, question and visual checks passed, both key paths and the six-hour condition are distinct, 1 revision"
```

```mermaid
---
title: "How would you inspect Agy’s five-hour limit?"
accTitle: "Two proposed ways to investigate a secondary allowance"
accDescr: "Agy has 79 percent left on its Gemini weekly plan, yet the third-party five-hour window hit zero. Press g to compare all windows or Enter on Agy to focus on its peak."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 22
    wrappingWidth: 260
---
flowchart TD
  AGY["`**Agy in Primary**<br/>Gemini weekly · 79% left`"]
  WARN["`**Third-party warning**<br/>Five-hour limit hit 0% left`"]
  ALL["`**All Windows**<br/>Compare limits<br/>across providers`"]
  ZOOM["`**Agy details**<br/>Window with highest peak`"]
  SHORT["`**Five-hour window**<br/>Each bar shows a<br/>six-hour peak`"]
  DAY["`**24-hour range**<br/>Inspect individual cycles`"]
  DETAIL["`**Focused chart**<br/>Dip and recovery times`"]
  AGY -.->|Also shows| WARN
  WARN -.->|Press g| ALL
  WARN -.->|Press Enter on Agy| ZOOM
  ALL -.->|On the six-hour grid| SHORT
  SHORT -.->|Use t to select 24h| DAY
  ZOOM -.-> DETAIL
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class AGY,ALL,ZOOM focus
  class WARN,SHORT decision
  class DAY,DETAIL outcome
  class AGY,WARN,ALL,ZOOM,SHORT,DAY,DETAIL proposed
```
