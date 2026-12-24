# Diagram proposals: Using `##` to launch agents from Google Keep

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/keep_double_hash_launch_trigger/keep_double_hash_launch_trigger__final.md
producer: research.bob-cli-15x.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 4 of 4 Mermaid diagrams"
```

## project-split

```yaml
anchor: |-
  `main_group` returns no group when every separated tag is also a label.
question: |-
  Why would replacing `#sase` with `##` alone lose both macros?
illustrates: |-
  When all four tags are also labels, grouping the separated tags leaves an empty recipe, while splitting at the first typed `#+sase` preserves both macros.
caption: "The proposed split keeps `#grill #plan` together even when both macros separate the project from the trigger."
review: "604.109x641 px, fit 100.0%. Question and visual checks passed after 2 revisions."
```

```mermaid
---
title: "Why would swapping #sase for ## lose the plan?"
accTitle: "Two ways to parse the same Keep note"
accDescr: "When all four tags are labels, changing the trigger alone gives an empty recipe. The proposed split keeps both macros."
config:
  flowchart:
    rankSpacing: 32
    nodeSpacing: 36
    wrappingWidth: 260
---
flowchart TD
  NOTE["`**Keep note**<br/>#+sase #grill #plan ##<br/>All four tags are labels`"]
  subgraph SWAP["Token swap only"]
    direction TB
    OLD["`**Boundary**<br/>No single tag group`"]
    TASK1["`**Task**<br/>The entire note`"]
    BLOCK1["`**Empty recipe**<br/>Work starts without planning`"]
    OLD -->|"Tags split by macros"| TASK1
    TASK1 -->|"No text left"| BLOCK1
  end
  subgraph SPLIT["Proposed split"]
    direction TB
    NEW["`**Boundary**<br/>First typed #+sase`"]
    TASK2["`**Task**<br/>Text before #+sase`"]
    BLOCK2["`**Recipe**<br/>#grill #plan`"]
    NEW -.->|"Split at the project"| TASK2
    TASK2 -.->|"Drop the final ##"| BLOCK2
  end
  NOTE --> SWAP
  NOTE -.-> SPLIT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class NOTE focus
  class OLD,TASK1,BLOCK1 risk
  class NEW,TASK2,BLOCK2 outcome
  class NEW,TASK2,BLOCK2 proposed
  style SWAP fill:none,stroke:#C0392B
  style SPLIT fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

## trigger-warnings

```yaml
anchor: |-
  With the `#` label on, nothing is unclear and the note launches.
question: |-
  Which warning can a Keep trigger label resolve?
illustrates: |-
  The proposed `#` or `##` label resolves an unclear typed trigger, while a word like `##grill` in the recipe still makes Bob ask.
caption: "A trigger label would settle launch intent, but Bob would still flag `##grill` in the recipe before starting anything."
review: "639.103x738 px, fit 100.0%. Question and visual checks passed after 1 revision."
```

```mermaid
---
title: "What can a Keep trigger label resolve?"
accTitle: "Proposed warnings for unclear triggers and malformed macros"
accDescr: "With an unclear double hash, Bob asks unless a trigger label is present. Even with a label, a malformed macro in the recipe still needs correction."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 22
    wrappingWidth: 260
---
flowchart TD
  TEXT["`**Unclear ##**<br/>Use ## instead of the old tag<br/>#+sase`"]
  CHIP{{"`**Label # or ##?**`"}}
  MARK["`**Title warning**<br/>Clarify the trigger`"]
  BAD{{"`**Recipe contains ##name?**`"}}
  FIX["`**Title warning**<br/>Correct the malformed macro`"]
  GO["`**Launch requested**<br/>The label settles intent`"]
  TEXT -.->|"Proposed check"| CHIP
  CHIP -.->|"No"| MARK
  CHIP -.->|"Yes"| BAD
  BAD -.->|"Yes, like ##grill"| FIX
  BAD -.->|"No"| GO
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class TEXT,CHIP,BAD decision
  class MARK,FIX risk
  class GO outcome
  class CHIP,BAD,MARK,FIX,GO proposed
```

## plan-label

```yaml
anchor: |-
  A `plan` label on a note with `#research_swarm` makes
question: |-
  How would a Keep label named `plan` affect a launch request?
illustrates: |-
  Bob would keep a typed `#plan` or add it after any leading `+project`, and either way SASE refuses a recipe containing both `#plan` and `#research_swarm`.
caption: "Under the proposal, either route includes `#plan` without adding a duplicate, and pairing it with `#research_swarm` stops the launch."
review: "544.562x674 px, fit 100.0%. Question and visual checks passed after 1 revision."
```

```mermaid
---
title: "What would a Keep label named plan do?"
accTitle: "Proposed handling of a Keep label named plan"
accDescr: "Bob would keep an existing #plan or add it. Either way, SASE refuses a recipe that pairs #plan with #research_swarm."
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 24
    wrappingWidth: 260
---
flowchart TD
  HAS{{"`**Recipe contains #plan?**`"}}
  KEEP["`**Keep #plan**<br/>Avoid a duplicate`"]
  ADD["`**Add #plan first**<br/>After any leading +project`"]
  DISPATCH{{"`**Recipe includes #research_swarm?**`"}}
  BLOCK["`**SASE refuses the recipe**<br/>No agent starts`"]
  PLAN["`**Planning requested**<br/>The recipe includes #plan`"]
  HAS -.->|"Yes"| KEEP
  HAS -.->|"No"| ADD
  KEEP -.-> DISPATCH
  ADD -.-> DISPATCH
  DISPATCH -.->|"Yes, conflict"| BLOCK
  DISPATCH -->|"No"| PLAN
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class HAS,DISPATCH decision
  class KEEP,ADD,PLAN outcome
  class BLOCK risk
  class HAS,KEEP,ADD proposed
```

## label-wait

```yaml
anchor: |-
  If step 1 fails even with `updated`, launch a note armed by a label only after two runs
question: |-
  What if the two-minute wait misses a label edit even with `updated`?
illustrates: |-
  If the private phone preview reaches the nonexistent project immediately, the proposed fallback requires matching labels on two consecutive runs for label-only triggers.
caption: "If the preview misses the edit, waiting for matching labels on two consecutive runs would add about five minutes for label-only triggers."
review: "483.117x940 px, fit 95.0%. Question and visual checks passed after 2 revisions."
```

```mermaid
---
title: "What if Keep’s timestamps miss a label edit?"
accTitle: "Phone test for the proposed two-minute wait"
accDescr: "After the upgrade, a private note with a nonexistent project tests the later of two timestamps. If the preview misses the edit, the fallback requires identical labels on consecutive runs."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 30
    wrappingWidth: 260
---
flowchart TD
  CLOCK["`**Proposed two-minute wait**<br/>Later of userEdited and updated`"]
  NOTE["`**Private untagged note**<br/>Wait three minutes`"]
  EDIT["`**Add labels # and +nosuch**<br/>Preview immediately on athena`"]
  RESULT{{"`**Preview result?**`"}}
  OK["`**Edit detected**<br/>Two-minute wait applies`"]
  MISSED["`**Edit missed**<br/>The wait failed`"]
  BACKUP["`**Require matching labels**<br/>Two consecutive runs`"]
  CLOCK -.->|"Post-upgrade test"| NOTE
  NOTE -.-> EDIT
  EDIT -.-> RESULT
  RESULT -.->|"Edited in the last<br/>2 minutes"| OK
  RESULT -.->|"No project “nosuch”"| MISSED
  MISSED -.->|"Label-only fallback"| BACKUP
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class CLOCK,NOTE,EDIT,RESULT decision
  class OK,BACKUP outcome
  class MISSED risk
  class CLOCK,NOTE,EDIT,RESULT,OK,MISSED,BACKUP proposed
```
