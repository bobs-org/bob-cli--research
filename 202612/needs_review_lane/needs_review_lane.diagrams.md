# Diagram proposals: Needs review: give returned agent work its own lane

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/needs_review_lane/needs_review_lane__final.md
producer: research.bob-cli-15t.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## review-routing

```yaml
anchor: |-
  If Bob can't read the agent note yet, the task stays listed under PENDING
question: |-
  How would Bob split the PENDING list?
illustrates: |-
  The proposed split keeps the row in PENDING during indexing and then checks whether any linked run still waits on you.
caption: "While agent notes load, both badges show dashes and the row stays in PENDING until a waiting run qualifies it for REVIEW."
review: "599.484×786 px, fit 100.0%. Question and visual checks passed. Loading and both indexed outcomes are clear. 1 revision."
```

```mermaid
---
title: "How would Bob split the PENDING list?"
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 22
    wrappingWidth: 248
---
flowchart TD
  TASK["`**Visible in-progress task**<br/>Outside Today`"]
  LOAD{{"`**Agent notes indexed?**`"}}
  TEMP["`**PENDING while loading**<br/>Both badges show dashes`"]
  LINKS["`**Check linked runs**<br/>Skip runs sent back<br/>or replaced`"]
  WAITS{{"`**Any run waiting on you?**`"}}
  REV["`**REVIEW**<br/>Result, failure or question`"]
  PEN["`**PENDING**<br/>No qualifying run`"]
  TASK -.-> LOAD
  LOAD -.->|No| TEMP
  LOAD -.->|Yes| LINKS
  LINKS -.-> WAITS
  WAITS -.->|Yes| REV
  WAITS -.->|No| PEN
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class TASK,TEMP,PEN muted
  class LOAD,WAITS decision
  class LINKS,REV focus
  class LOAD,TEMP,LINKS,WAITS,REV,PEN proposed
```

## claim-conflict

```yaml
anchor: |-
  A queued change is also held as a conflict if the task was edited first
question: |-
  Whose edit survives a claim conflict?
illustrates: |-
  The observed claim set your edit aside, while a queued claim would have left your version on the task and held the claim as a conflict.
caption: "Queuing the claim would have preserved your edit even though the conflict would still have occurred."
review: "574.984×481 px, fit 100.0%. Question and visual checks passed. The observed race and hypothetical queue outcomes are distinct. 1 revision."
```

```mermaid
---
title: "Whose edit survives a claim conflict?"
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 26
    wrappingWidth: 245
---
flowchart TD
  subgraph QUEUE["If the claim were queued"]
    D["`**Athena’s claim**<br/>Queued for the task`"]
    E["`**Conflict**<br/>Queued claim held`"]
    F["`**Your edit**<br/>Would stay on the task`"]
    D -.->|If you edited the task first| E
    E -.-> F
  end
  subgraph NOW["Observed · Direct write"]
    A["`**Athena’s claim**<br/>Writes the task line`"]
    B["`**Mac sync**<br/>Your edit to that line`"]
    C["`**Your edit**<br/>Set aside as a conflict`"]
    A -->|22 seconds later| B
    B --> C
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class A,B,D focus
  class C,E risk
  class F outcome
  class D,E,F proposed
  style NOW fill:none,stroke:#3B78C2
  style QUEUE fill:none,stroke:#3B78C2,stroke-dasharray:5 3
```

## checkbox-fallback

```yaml
anchor: |-
  Choose this if you often read tasks where the plugins don't run
question: |-
  When would a stored checkbox help?
illustrates: |-
  For agent work, the proposal keeps `[/]` if you seldom read tasks without plugins or if the slash is clear to you there.
caption: "Consider letting only the Mac write `[R]` if you often read agent tasks without plugins and find `[/]` misleading there."
review: "661.322×872 px, fit 98.7%. Question and visual checks passed. Both routes to the default and the conditional fallback are legible. 1 revision."
```

```mermaid
---
title: "When would a stored checkbox help?"
config:
  flowchart:
    rankSpacing: 10
    nodeSpacing: 15
    wrappingWidth: 250
---
flowchart TD
  AGENT{{"`**Agent involved?**`"}}
  MANUAL["`**Manual work**<br/>Prefer a plain tag`"]
  OFTEN{{"`**Often read<br/>without plugins?**`"}}
  MISLEAD{{"`**Is [/] misleading there?**`"}}
  READ["`**Keep [/]**<br/>Bob reads the agent note`"]
  PREP["`**Shared status test**<br/>One per repository`"]
  MAC["`**Only the Mac writes [R]**<br/>Reconcile reads the agent note`"]
  AGENT -.->|No| MANUAL
  AGENT -.->|Yes| OFTEN
  OFTEN -.->|No| READ
  OFTEN -.->|Yes| MISLEAD
  MISLEAD -.->|No| READ
  MISLEAD -.->|Yes, consider fallback| PREP
  PREP -.-> MAC
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class MANUAL,PREP,MAC muted
  class AGENT,OFTEN,MISLEAD decision
  class READ focus
  class AGENT,MANUAL,OFTEN,MISLEAD,READ,PREP,MAC proposed
```
