# Diagram proposals: Gap Time: tracking the untracked time between the first and last Pomodoro

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202611/gap_time_tracking/gap_time_tracking__final.md
producer: research.6u.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 2 of 2 Mermaid diagrams"
```

## fill-repair

```yaml
anchor: |-
  segment numbers renumber newest-first whenever a session closes
question: |-
  What do clock-pinned whole-gap fills fix?
illustrates: |-
  Clock-pinned fills bind the start time, and whole-gap picker rows supply the full count, addressing moving segment numbers and partial fills.
caption: "Clock-pinned whole-gap fills bind the start and duration, avoiding shifting segment positions and the default partial fill."
review: "834×541 px, fit 78.3%; question, source trace, labels, arrowheads and visual checks passed; 1 revisions"
```

```mermaid
---
title: "What do clock-pinned whole-gap fills fix?"
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 10
    wrappingWidth: 120
---
flowchart TB
  subgraph TODAY["Today"]
    direction TB
    TOKEN["`**Start**<br/>Copied ~n position`"]
    SHIFT["`**Start**<br/>May target another gap`"]
    OMIT["`**Duration**<br/>Count omitted`"]
    SHORT["`**Duration**<br/>25m of an 85m gap`"]
    TOKEN -->|"session closes"| SHIFT
    OMIT -->|"default limit"| SHORT
  end
  subgraph PROPOSAL["Proposed whole-gap picker"]
    direction TB
    PICK["`**Whole gap**<br/>One accept`"]
    PIN["`**Fill token**<br/>x=17~1130`"]
    START["`**Start**<br/>11:30`"]
    FULL["`**Duration**<br/>85 minutes`"]
    PICK -.->|"supplies"| PIN
    PIN -.->|"pins start"| START
    PIN -.->|"full count"| FULL
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class TOKEN,SHIFT,OMIT,SHORT muted
  class PICK,PIN focus
  class START,FULL outcome
  class PICK,PIN,START,FULL proposed
  style TODAY fill:none,stroke:#6B7280
  style PROPOSAL fill:none,stroke:#3B78C2,stroke-dasharray:5 3
```

## capture-fallbacks

```yaml
anchor: |-
  in the fit planner without moving the eye line
question: |-
  How does the proposed capture ribbon handle old versions and tight space?
illustrates: |-
  Older bob supplies no ribbon row, older Mac versions ignore the new key, and the full ribbon folds to compact text without moving the eye line.
caption: "Older versions omit or ignore the ribbon; supported clients fold it to compact text when space is tight, keeping the eye line fixed."
review: "698.79×760 px, fit 93.4%; question, source trace, labels, arrowheads and visual checks passed; 0 revisions"
```

```mermaid
---
title: "Proposed ribbon: what if versions or space differ?"
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 16
    wrappingWidth: 180
---
flowchart TD
  CLIENT{{"`**Client supports day_span?**`"}}
  DATA{{"`**day_span supplied?**`"}}
  FIT{{"`**Full ribbon fits?**`"}}
  IGNORE["`**Older Mac**<br/>Ignores the new key`"]
  ABSENT["`**Older bob**<br/>No ribbon row`"]
  FULL["`**Full ribbon**<br/>Keep fixed eye line`"]
  COMPACT["`**Compact text**<br/>Keep fixed eye line`"]
  CLIENT -.->|"No"| IGNORE
  CLIENT -.->|"Yes"| DATA
  DATA -.->|"No"| ABSENT
  DATA -.->|"Yes"| FIT
  FIT -.->|"Yes"| FULL
  FIT -.->|"No"| COMPACT
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class CLIENT,DATA,FIT decision
  class IGNORE,ABSENT muted
  class FULL,COMPACT outcome
  class CLIENT,DATA,FIT,IGNORE,ABSENT,FULL,COMPACT proposed
```
