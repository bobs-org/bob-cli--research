# Diagram proposals: Task templates, and a task chip that adds their tasks

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/task_templates_and_task_chips/task_templates_and_task_chips__final.md
producer: research.bob-cli-18s.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## summary-save-test

```yaml
anchor: |-
  **Capture one summary task by hand** and see whether the worker saves its draft.
question: |-
  What has to work before the period chores can move, and what can still ship if the worker refuses?
illustrates: |-
  The proposed trial shows when the first two chores can move and how a worker’s refusal leaves a choice between a narrow exception and keeping copy chips.
caption: "If the worker refuses to save, allow only the draft command named in the recipe or leave the period chores on copy chips."
review: "639.388x922 px, fit 96.8%. Question and visual checks passed. Save, refusal and fallback paths were legible. No arrow crossings. 1 revision."
```

```mermaid
---
title: "Proposed test for migrating review chores"
accDescr: "Proposed migration test. A private project and a successful summary save allow the first chores to move. A refusal requires a narrow exception or a fallback to copy chips."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 22
    wrappingWidth: 260
---
flowchart TD
  SAFE["`**Set up private gtd**<br/>Verify private beads and agents repos`"]
  ROUTE["`**Restrict gtd_daily**<br/>Block public routes`"]
  TEST["`**Capture one summary**<br/>Test by hand`"]
  SAVED{{"`**Does the worker save?**`"}}
  MOVE["`**Migrate in stages**<br/>Day and week first`"]
  EXCEPT{{"`**Allow a narrow exception?**`"}}
  LIMIT["`**Allow bob periods draft**<br/>only as the recipe specifies`"]
  KEEP["`**Keep copy chips**<br/>Build templates for<br/>tasks without agents`"]
  SAFE -.-> ROUTE
  ROUTE -.-> TEST
  TEST -.-> SAVED
  SAVED -.->|Yes| MOVE
  SAVED -.->|Worker refuses| EXCEPT
  EXCEPT -.->|Yes| LIMIT
  EXCEPT -.->|No| KEEP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class SAVED,EXCEPT decision
  class SAFE,ROUTE,TEST focus
  class MOVE,LIMIT,KEEP outcome
  class SAFE,ROUTE,TEST,MOVE,LIMIT,KEEP proposed
```

## day-before-week

```yaml
anchor: |-
  The week template asks for that week's Sunday, not "yesterday".
question: |-
  Why does the week template add one task on Monday and two on Tuesday after a fresh day summary?
illustrates: |-
  With no prior tasks and the new day summary still open, the proposed week template reuses Sunday’s task on Monday and adds it on Tuesday.
caption: "In either case the review waits for Sunday’s summary, and pressing the chip again opens the review."
review: "560.734x892 px, fit 100.0%. Question and visual checks passed. Both weekday branches and the repeat action were legible. No arrow crossings. 1 revision."
```

```mermaid
---
title: "Proposed overlap of day and week templates"
accDescr: "Starting with no prior tasks and leaving the new day task open, Monday gives both templates the same Sunday. On Tuesday the day task covers Monday. The weekly review waits for Sunday either way."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 30
    wrappingWidth: 260
---
flowchart TD
  FIRST["`**Neither task exists**<br/>Add yesterday’s summary`"]
  DAY{{"`**Which day is it?**`"}}
  SUN["`**Yesterday was Sunday**<br/>Sunday’s task is open`"]
  MON["`**Yesterday was Monday**<br/>Sunday’s task is missing`"]
  REUSE["`**Add only the review**<br/>Wait for the open summary`"]
  BOTH["`**Add both tasks**<br/>Wait for Sunday’s summary`"]
  OPEN["`**Open the weekly review**<br/>Add nothing`"]
  FIRST -.->|"Press Week review while<br/>the day task is open"| DAY
  DAY -.->|Monday| SUN
  DAY -.->|Tuesday| MON
  SUN -.->|"Same dated ID"| REUSE
  MON -.->|"Different dated IDs"| BOTH
  REUSE -.->|"Press again"| OPEN
  BOTH -.->|"Press again"| OPEN
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class FIRST,SUN,MON focus
  class DAY decision
  class REUSE,BOTH,OPEN outcome
  class FIRST,SUN,MON,REUSE,BOTH,OPEN proposed
```

## weekly-prompt

```yaml
anchor: |-
  a chip names a template and never holds task text.
question: |-
  What changes when the two weekly chores stop carrying separate prompts?
illustrates: |-
  The two weekly chores currently carry different copies of the prompt, while the proposed task chips both name the same template in Bob’s config.
caption: "Either chip would use one shared recipe, keeping the agent’s instructions out of the synced note."
review: "429.203x680 px, fit 100.0%. Question and visual checks passed. The same two chores align across both views. The two prompt copies and single recipe are clear. 1 revision."
```

```mermaid
---
title: "Where does the weekly prompt live?"
accDescr: "The two copy chips each carry a prompt. Under the proposal either task chip would name the same week-review template in Bob’s config, which supplies the agent recipe."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 16
    wrappingWidth: 260
---
flowchart TD
  subgraph NOW["Today · Copy chips in the note"]
    direction TB
    A["`**Start draft**`"]
    B["`**Weekly review**`"]
    X["`**Prompt copy**<br/>Model specified`"]
    Y["`**Prompt copy**<br/>Model omitted`"]
    A -->|holds| X
    B -->|holds| Y
  end
  subgraph NEXT["Proposed · Either task chip"]
    direction TB
    D["`**Weekly review**`"]
    C["`**Start draft**`"]
    T["`**week-review template**<br/>Recipe in Bob’s config`"]
    D -.->|names| T
    C -.->|names| T
  end
  NOW ~~~ NEXT
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class A,B,X,Y muted
  class C,D focus
  class T outcome
  class C,D,T proposed
  style NOW fill:none,stroke:#6B7280
  style NEXT fill:none,stroke:#3B78C2
```
