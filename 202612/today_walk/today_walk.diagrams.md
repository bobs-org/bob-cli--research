# Diagram proposals: Today Walk (`]t`) in Obsidian — Consolidated Design Research & Architecture

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/today_walk/today_walk__final.md
producer: research.9u.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## daily-note-route

```yaml
anchor: |-
  retain their reverse-direction jump back to the daily note
question: |-
  How would Today Walk change the route between planned tasks in different notes?
illustrates: |-
  The proposed task keys connect definitions in their home notes directly, while Mod+click keeps the return route to the daily note.
caption: "With Today Walk, `]t` and `[t` would step between planned tasks, and Mod+click on the tomato mark would still open the daily note."
review: "545.562×565 px, fit 100.0%. Question and visual checks passed after 1 revision to separate the direction labels and put the current route first."
```

```mermaid
---
title: "How would Today Walk connect tasks?"
accTitle: "The daily note route and the proposed Today Walk"
accDescr: "The current route goes through the daily note. The proposed keys move directly between planned tasks. Mod+click still returns to the plan."
config:
  flowchart:
    rankSpacing: 26
    nodeSpacing: 52
    wrappingWidth: 235
---
flowchart TD
  subgraph WALK["Proposed Today Walk"]
    direction TB
    D["`**Current task**<br/>In its home note`"]
    E["`**Next planned task**<br/>In its home note`"]
    F["`**Daily note**<br/>Today's Pomodoros`"]
    D -.->|"]t<br/>next"| E
    E -.->|"[t<br/>back"| D
    E -.->|"Optional Mod+click"| F
  end
  subgraph NOW["Current daily note route"]
    direction TB
    A["`**Current task**<br/>In its home note`"]
    B["`**Daily note**<br/>Today's Pomodoros`"]
    C["`**Next planned task**<br/>In its home note`"]
    A -->|"Mod+click the mark"| B
    B -->|"Open next task link"| C
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class A,D focus
  class C,E outcome
  class B,F muted
  class D,E,F proposed
  style NOW fill:none,stroke:#6B7280
  style WALK fill:none,stroke:#3B78C2,stroke-dasharray:5 3
```

## first-link-ownership

```yaml
anchor: |-
  sorts `running` entries ahead of earlier queued entries
question: |-
  Which Pomodoro owns a task linked first in a queued session and again in a running session?
illustrates: |-
  The proposed walk uses the first valid link in ledger order for grouping, while Mod+click prefers the running link for the return jump.
caption: "The earlier queued Pomodoro would own the task’s single walk stop, even when Mod+click opens its later running link."
review: "570.203×494 px, fit 100.0%. Question and visual checks passed. The ledger and running-first paths have distinct labels and endpoints. 0 revisions."
```

```mermaid
---
title: "Which Pomodoro gets a task linked twice?"
accTitle: "Grouping a task and jumping back to its link"
accDescr: "An earlier queued link gives the task its only place in the proposed walk. Mod+click on the task mark still prefers the later running link."
config:
  flowchart:
    rankSpacing: 31
    nodeSpacing: 34
    wrappingWidth: 260
---
flowchart TD
  PAIR["`**One task, two links**<br/>Queued link above running link`"]
  ORDER["`**Ledger order**<br/>Use the first valid link`"]
  SORT["`**Running first**<br/>Prefer the active session`"]
  OWNER["`**Earlier queued Pomodoro**<br/>Owns the only walk stop`"]
  RETURN["`**Later running Pomodoro**<br/>Opens at its Task Link`"]
  PAIR -.->|"Proposed Today Walk"| ORDER
  PAIR -->|"Existing Mod+click"| SORT
  ORDER -.->|"Groups the task"| OWNER
  SORT -->|"Jumps back"| RETURN
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class PAIR focus
  class SORT,RETURN muted
  class ORDER,OWNER outcome
  class ORDER,OWNER proposed
```

## duplicate-block-id

```yaml
anchor: |-
  if edited into ambiguity before landing, `resolveLine` rejects and retries once cleanly.
question: |-
  How would Today Walk handle a duplicate block ID found in the queue or introduced during a jump?
illustrates: |-
  The proposed queue checks catch duplicate IDs even on plain bullets, and a second check protects the landing before the walk saves its position.
caption: "The walk would skip known duplicates, retry once if an edit creates ambiguity and save its position after a successful landing settles."
review: "678.322×738 px, fit 96.2%. Question and visual checks passed. Both decisions show the failure path and distinguish skipping from retrying. 0 revisions."
```

```mermaid
---
title: "How would Today Walk handle a duplicate block ID?"
accTitle: "Proposed checks before and during a jump"
accDescr: "Check the task list and editor or metadata for duplicate IDs. Skip known duplicates. If a new conflict appears at landing, reject that attempt and retry once. Save the position after a successful landing settles."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 250
---
flowchart TD
  QUEUE["`**Proposed queue check**<br/>Tasks plus editor or metadata`"]
  DUP{{"`**Duplicate block ID?**`"}}
  SKIP["`**Skip the target**<br/>Count one unresolved link`"]
  VERIFY{{"`**Still unique at landing?**`"}}
  RETRY["`**Reject stale target**<br/>Retry once`"]
  SAVE["`**After landing settles**<br/>Save the walk position`"]
  QUEUE -.->|"Check the target note"| DUP
  DUP -.->|"Yes, even a plain bullet"| SKIP
  DUP -.->|"No, recheck the line"| VERIFY
  VERIFY -.->|"No, an edit created a duplicate"| RETRY
  VERIFY -.->|"Yes, land on the task"| SAVE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef proposed stroke-dasharray:5 3
  class QUEUE,SAVE focus
  class DUP,VERIFY decision
  class SKIP,RETRY risk
  class QUEUE,DUP,SKIP,VERIFY,RETRY,SAVE proposed
```
