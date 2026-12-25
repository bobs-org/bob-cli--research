# Diagram proposals: Keep a Bob task's bead current, and start its agent sooner

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/bob_task_live_updates/bob_task_live_updates__final.md
producer: research.bob-cli-16u.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## queued-claim

```yaml
anchor: |-
  Only the full-text comparison goes, and only for claims
question: |-
  Can the Mac add an agent link after an edit?
illustrates: |-
  The Mac would still require matching text for a new block ID, while a queued claim could land on edited text if all task and request checks pass.
caption: The Mac would keep the edit and add only the agent link when every task and request check passes.
review: "600.09×858 px, fit 100.0%. Question and visual checks passed. Task identity, ownership and both claim outcomes are clear. 1 revision."
```

```mermaid
---
title: "Can the Mac add an agent link after an edit?"
accTitle: "Proposed rules for queued changes to edited tasks"
accDescr: "A new block ID still requires a text match. For a claim, the Mac would add only the link if every task and request check passes. Otherwise it would hold the claim as a conflict."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 22
    wrappingWidth: 260
---
flowchart TD
  KIND{{"`**What is queued?**`"}}
  STRICT["`**Keep the strict check**<br/>Text must match`"]
  CHECKS["`**Task**<br/>Unique block ID<br/>Task still open<br/>Same owning machine<br/><br/>**Request**<br/>No competing agent link<br/>Agent note matches request`"]
  PASS{{"`**All checks pass?**`"}}
  LINK["`**Add only the link**<br/>Keep the edited text`"]
  HOLD["`**Hold the claim**<br/>Show a conflict`"]
  KIND -->|"New block ID"| STRICT
  KIND -.->|"Agent claim (proposed)"| CHECKS
  CHECKS -.->|"Check both"| PASS
  PASS -.->|"Yes"| LINK
  PASS -.->|"No"| HOLD
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class KIND,PASS decision
  class LINK outcome
  class HOLD risk
  class CHECKS,PASS,LINK,HOLD proposed
```

## requirement-reminder

```yaml
anchor: |-
  the launch is submitted, it skips the note.
question: |-
  Would a requirement edit remind the agent?
illustrates: |-
  Before review, a requirement edit could fail the privacy check, update the bead silently before launch submission, or add a single reminder note after submission.
caption: Once a launch is submitted, the change note would trigger one reminder and the agent would have to read the bead before finishing.
review: "633.017×810 px, fit 100.0%. Question and visual checks passed. The blocked, silent and reminder paths are distinct. 1 revision."
```

```mermaid
---
title: "Would a requirement edit remind the agent?"
accTitle: "Proposed updates to a Bob task before review"
accDescr: "A failed privacy check blocks the update. Before launch submission the bridge only replaces the text. After submission one note reminds the agent after its next command."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 22
    wrappingWidth: 260
---
flowchart TD
  PRIV{{"`**Privacy check passes?**`"}}
  STOP["`**Bead unchanged**<br/>Chip shows “not sent”`"]
  SENT{{"`**Launch submitted?**`"}}
  QUIET["`**Update text silently**<br/>Skip the note`"]
  BOTH["`**One commit**<br/>Update text silently<br/>Add one change note`"]
  NOTICE["`**One reminder**<br/>After the next command<br/>The agent must read the<br/>bead before finishing`"]
  PRIV -.->|"No"| STOP
  PRIV -.->|"Yes"| SENT
  SENT -.->|"No"| QUIET
  SENT -.->|"Yes"| BOTH
  BOTH -.->|"Publish changes<br/>after pushing"| NOTICE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class PRIV,SENT decision
  class STOP risk
  class QUIET,BOTH outcome
  class PRIV,STOP,SENT,QUIET,BOTH proposed
```

## harvest-lock

```yaml
anchor: |-
  tags wait behind harvest for the same lock, so this fix also speeds up starts.
question: |-
  Why would new tags wait less for harvest?
illustrates: |-
  Harvest reports agent results back to Bob, and the proposed changes would cut repeated store and index reads and release the shared lock between agents.
caption: Harvest would reuse each project’s bead store and release the ledger lock between agents so the job for new tags could run sooner.
review: "597.516×409 px, fit 100.0%. Question and visual checks passed. Aligned columns show the repeated work and when new tags can proceed. 1 revision."
```

```mermaid
---
title: "Why would new tags wait less for harvest?"
accTitle: "How reporting agent results affects new tags"
accDescr: "Harvest currently repeats store and index work and makes new tags wait for a shared lock. The proposal reuses each project store and the index and releases the lock between agents."
config:
  flowchart:
    rankSpacing: 32
    nodeSpacing: 24
    wrappingWidth: 260
---
flowchart TB
  subgraph NEXT["Proposed"]
    direction TB
    P["`**Harvest**<br/>Open store per project<br/>Read index once per run`"]
    F["`**New tags**<br/>Short job can proceed`"]
    P -.->|"Releases the ledger lock<br/>between agents"| F
  end
  subgraph NOW["Today"]
    direction TB
    N["`**Harvest**<br/>Open store per live run<br/>Read index per agent`"]
    T["`**New tags**<br/>Wait behind harvest`"]
    N -->|"Holds the ledger lock<br/>during harvest"| T
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class N,P focus
  class T muted
  class F outcome
  class P,F proposed
  style NOW fill:none,stroke:#6B7280
  style NEXT fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```
