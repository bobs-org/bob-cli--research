# Diagram proposals: `%o:<tag>` — one capture directive for the task-tag family

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/percent_o_tag_family/percent_o_tag_family__final.md
producer: research.6u.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## shared-tag-policy

```yaml
anchor: |-
  One `task_tag_policy.rs` replaces `offclock_policy.rs` + `agent_request_policy.rs`
question: |-
  What work would one tag directive take over from the two existing implementations?
illustrates: |-
  The proposed Tag row, policy and write would replace separate Off-clock and Agent paths at each step.
caption: Under grammar 50, Bob would check all requested tags together and append them after the title in typed order.
review: "632×505 px, fit 100.0%. Question and visual checks passed after 1 revision."
```

```mermaid
---
title: "How would one tag directive replace two?"
accTitle: "Current code and proposed shared tag policy"
accDescr: "The current Off-clock and Agent rows have separate policies and writes. Grammar 50 proposes a single Tag row, one policy and one write in typed order."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 20
    wrappingWidth: 230
---
flowchart TB
  subgraph NEXT["Proposed · grammar 50"]
    direction TB
    TAG["`**Tag row**<br/>%o:`"]
    POLICY["`**Policy**<br/>All tag checks`"]
    WRITE["`**Write**<br/>Tags in order`"]
    TAG -.->|uses| POLICY
    POLICY -.->|if valid| WRITE
  end
  subgraph CURRENT["Current code · %a unreleased"]
    direction TB
    OFF["`**Off-clock row**<br/>%o`"]
    AG["`**Agent row**<br/>%a`"]
    OP["`**Policy**<br/>Clock checks`"]
    AP["`**Policy**<br/>Agent checks`"]
    OW["`**Write**<br/>#off`"]
    AW["`**Write**<br/>#agent`"]
    OFF -->|uses| OP
    AG -->|uses| AP
    OP -->|if valid| OW
    AP -->|if valid| AW
  end
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef proposed stroke-dasharray:5 3
  class OFF,AG,OP,AP,OW,AW muted
  class TAG,POLICY,WRITE focus
  class TAG,POLICY,WRITE proposed
  style CURRENT fill:none,stroke:#6B7280
  style NEXT fill:none,stroke:#3B78C2,stroke-dasharray:5 3
```

## hidden-tag-matches

```yaml
anchor: |-
  they compete for uniqueness but are never an expansion target.
question: |-
  How can a tag prevent a unique match even when I cannot select it?
illustrates: |-
  Unlisted built-ins and disabled rows would both compete for a unique prefix, even though only visible, enabled rows could expand.
caption: Bob would check uniqueness across the full catalog, including hidden built-ins and disabled rows.
review: "555.04×850 px, fit 100.0%. Question and visual checks passed after 1 revision."
```

```mermaid
---
title: "Which %o: matches could Bob expand?"
accTitle: "Proposed tag expansion eligibility"
accDescr: "All catalog matches count for uniqueness. An unlisted built-in still parses in full. A disabled row shows its reason. Only visible enabled rows can be expansion targets."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 18
    wrappingWidth: 230
---
flowchart TD
  ALL["`**Proposed catalog**<br/>All matches count for uniqueness`"]
  LIST{{"`**Listed in the menu?**`"}}
  ABLE{{"`**Row enabled?**`"}}
  HIDDEN["`**Unlisted built-in**<br/>Still parses in full`"]
  DIS["`**Disabled row**<br/>Shows the reason`"]
  BLOCK["`**Either counts**<br/>Neither can expand`"]
  CAND["`**May expand**<br/>If all checks pass`"]
  ALL -.->|for each match| LIST
  LIST -.->|No| HIDDEN
  LIST -.->|Yes| ABLE
  ABLE -.->|No| DIS
  ABLE -.->|Yes| CAND
  HIDDEN -.-> BLOCK
  DIS -.-> BLOCK
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class ALL,HIDDEN,DIS,BLOCK focus
  class LIST,ABLE decision
  class CAND outcome
  class ALL,HIDDEN,DIS,BLOCK,LIST,ABLE,CAND proposed
```

## after-tag-expansion

```yaml
anchor: |-
  Backspace peels and reopens the menu
question: |-
  How can I keep typing or undo a tag expansion without submitting the task?
illustrates: |-
  After `%o:a` expands to `%o:agent`, typing `_p` would extend the tag, Backspace would reopen the menu and Undo would restore the query.
caption: The proposed Mac shortcut leaves the draft open, and neither Backspace nor Undo triggers another expansion.
review: "504×470 px, fit 100.0%. Question and visual checks passed after 1 revision."
```

```mermaid
---
title: "What can you do after %o:a expands?"
accTitle: "Proposed Mac editor behavior after expanding a tag"
accDescr: "With the default shortcuts, expansion leaves the draft open. Continue typing to reach agent_plan, press Backspace to reopen the menu or undo to restore the query. Neither correction expands again."
---
stateDiagram-v2
  direction TB
  state "Typed query<br/>%o:a" as QUERY
  state "Proposed draft<br/>%o:agent" as FULL
  state "Longer tag<br/>%o:agent_plan" as PLAN
  state "Menu reopens<br/>No autofill" as PEEL
  state "%o:a restored<br/>No autofill" as UNDO
  QUERY --> FULL : Shortcut “a”
  FULL --> PLAN : Type _p
  FULL --> PEEL : Backspace
  FULL --> UNDO : Undo
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class QUERY muted
  class FULL focus
  class PLAN,PEEL,UNDO outcome
  class QUERY,FULL,PLAN,PEEL,UNDO proposed
```
