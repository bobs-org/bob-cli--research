# Diagram proposals: One machine owns every Bob agent task: the consolidated `^on-apollo` design

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/agent_machine_routing/agent_machine_routing__final.md
producer: research.a1.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## reservation-change

```yaml
anchor: |-
  pins the owner and **drops** (not holds) a request whose machine changes before
question: |-
  Why drop a reservation when a task changes machines?
illustrates: |-
  The proposed rule makes athena drop its reservation because a hold would end in revocation and send the drafted bead to TaskTriage as ready.
caption: When the target changes to apollo before launch, dropping athena’s reservation prevents the same work from entering the queue twice.
review: "525.062×670 px, fit 100.0%. Question and visual checks passed after 1 revision. The proposed and rejected paths show where the duplicate would arise."
```

```mermaid
---
title: "Why drop a reservation when a task changes machines?"
accTitle: "Proposed response to a machine change before launch"
accDescr: "After athena reserves a request, changing its target to apollo makes athena drop the reservation. A hold instead would send duplicate work to TaskTriage."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 24
    wrappingWidth: 250
---
flowchart TD
  PIN["`**Task reservation**<br/>athena is the owner`"]
  MOVE["`**Target changes to apollo**<br/>The recipe stays the same`"]
  DROP["`**Drop the reservation**<br/>athena avoids a duplicate`"]
  HOLD["`**Hold the request**<br/>Revocation follows`"]
  DUP["`**TaskTriage gets the draft**<br/>This duplicates the work`"]
  PIN -.->|"Before launch"| MOVE
  MOVE -.->|"Proposed action"| DROP
  MOVE -.->|"Rejected alternative"| HOLD
  HOLD -.->|"Draft marked ready"| DUP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class PIN,MOVE focus
  class DROP outcome
  class HOLD,DUP risk
  class PIN,MOVE,DROP proposed
```

## apollo-smoke-test

```yaml
anchor: |-
  menu exists, and the gestures can never outrun the classifier.
question: |-
  When can the proposed machine menu ship?
illustrates: |-
  The proposed rollout checks requests v3 and starts intake before the first apollo task so a hand-typed task can verify the execution host before capture ships.
caption: Once Bob and sase-bob agree on request schema v3, verify that a hand-typed task returns apollo’s hostname before shipping the menu.
review: "671.576×912 px, fit 97.2%. Question and visual checks passed after 1 revision. The mismatch, skipped tags and hostname test have distinct outcomes."
```

```mermaid
---
title: "When can the proposed machine menu ship?"
accTitle: "Testing local execution on apollo before exposing capture controls"
accDescr: "The request schema must match. Start intake before adding the first task, since existing tags are skipped. Confirm the hostname on a hand-written task before shipping the menu."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 16
    wrappingWidth: 240
---
flowchart TD
  V{{"`**Both use requests v3?**`"}}
  STOP["`**Version mismatch**<br/>Intake refuses requests`"]
  BASE{{"`**Intake before first task?**`"}}
  TAG["`**Existing tags skipped**<br/>Tag the task again`"]
  TEST["`**Type an @apollo task**<br/>Report hostname only`"]
  RESULT{{"`**Hostname is apollo?**`"}}
  WAIT["`**Execution unproven**<br/>Delay the menu`"]
  OK["`**Smoke test passed**<br/>Menu can follow`"]
  V -.->|"No"| STOP
  V -.->|"Yes"| BASE
  BASE -.->|"Yes, on apollo"| TEST
  BASE -.->|"No, already tagged"| TAG
  TEST -.->|"Check the result"| RESULT
  RESULT -.->|"No or untested"| WAIT
  RESULT -.->|"Yes"| OK
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class V,BASE,RESULT,TEST decision
  class STOP,TAG,WAIT risk
  class OK outcome
  class V,BASE,RESULT,TEST,STOP,TAG,WAIT,OK proposed
```

## machine-name-safeguards

```yaml
anchor: |-
  today a glued `%sase:x` is payload (verified).
question: |-
  How would Bob catch a misread machine name?
illustrates: |-
  Grammar 54 would separate configured names from recipe text and refuse typos, while the default host would hold ambiguous armed requests for review during rollout.
caption: The proposal catches typos during capture and flags armed recipes that begin with a configured machine name during rollout.
review: "810.695×595 px, fit 80.5%. Question and visual checks passed after 1 revision. The old payload, proposed target and misspelling are legible side by side."
```

```mermaid
---
title: "How would Bob catch a misread machine name?"
accTitle: "Today’s grammar and the proposed rollout safeguards"
accDescr: "Today the name apollo becomes recipe text. During rollout, the default host holds armed requests that start their recipe with a machine name. With grammar 54, Bob accepts configured names and refuses typos."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 16
    wrappingWidth: 240
---
flowchart TD
  subgraph NEW["Proposed · grammar 54"]
    C["`**Capture**<br/>%sase:apollo #plan`"]
    D["`**Saved recipe**<br/>#plan`"]
    T["`**Capture with a typo**<br/>%sase:apolo #plan`"]
    R["`**Capture refused**<br/>Bob suggests apollo`"]
    C -.->|"Sets target to apollo"| D
    T -.->|"Unknown name"| R
  end
  subgraph OLD["Today · grammar 53"]
    A["`**Capture**<br/>%sase:apollo #plan`"]
    B["`**Saved recipe**<br/>apollo #plan`"]
    A -->|"Keeps apollo as text"| B
  end
  REVIEW["`**Proposed rollout check**<br/>Default host pauses for review`"]
  B -.->|"If armed during rollout<br/>and apollo is configured"| REVIEW
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class A,B,C,T focus
  class D outcome
  class R,REVIEW risk
  class C,D,T,R,REVIEW proposed
  style OLD fill:none,stroke:#3B78C2
  style NEW fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```
