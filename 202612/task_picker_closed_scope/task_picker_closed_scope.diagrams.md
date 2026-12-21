# Diagram proposals: Open by Default, Closed on `⌘X`: One Scope Contract for Every Bob Task Picker

These proposals are for the swarm linker. Each diagram restates only what the source report says.

```yaml
source: research:202612/task_picker_closed_scope/task_picker_closed_scope__final.md
producer: research.9y.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## draft-link-miss

```yaml
anchor: |-
  merging closed rows into the Open snapshot on any filter miss
question: |-
  What happens when a Mac draft link search misses and the user backspaces?
illustrates: |-
  Mac Capture currently keeps history in Open after a miss and a backspace, while the proposal would keep the search in Open until the user chooses Show Closed.
caption: With history available, backspacing after a miss would search only open tasks, while Show Closed would reuse the query for history.
review: "719.484×541 px, fit 90.7%. Question and visual checks passed. Both backspace paths and the explicit switch are legible. 1 revision."
```

```mermaid
---
title: "What if a draft task link has no open matches?"
accTitle: "A missed Open search in Mac Capture's draft task picker"
accDescr: "Today a miss mixes in history even after backspacing. The proposal keeps the search open-only unless the user chooses Show Closed."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 16
    wrappingWidth: 240
---
flowchart TD
  subgraph NEXT["Proposed · Mac Capture"]
    direction TB
    D["`**Open search**<br/>No matches`"]
    E["`**Empty results**<br/>No history fetch`"]
    F["`**Open only**<br/>Recheck query`"]
    G["`**Closed only**<br/>Same query`"]
    D -.->|"on a miss"| E
    E -.->|"backspace"| F
    E -.->|"Show Closed"| G
  end
  subgraph NOW["Today · Mac Capture"]
    direction TB
    A["`**Open search**<br/>No matches`"]
    B["`**Automatic fetch**<br/>History joins Open`"]
    C["`**Mixed results**<br/>Open and closed tasks`"]
    A -->|"on a miss"| B
    B -->|"backspace"| C
  end
  style NOW fill:none,stroke:#C0392B
  style NEXT fill:none,stroke:#2E7D4F
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class A,D focus
  class B,C risk
  class E,F,G outcome
  class D,E,F,G proposed
```

## linked-from-filter

```yaml
anchor: |-
  every editable Done/Cancelled task in a living note has already been dropped
question: |-
  Why does Linked From lose every editable closed source, and which sources would survive the fix?
illustrates: |-
  The first Linked From filter discards editable closed tasks before the Closed filter runs, while the proposed fix would offer them and allow missing block IDs.
caption: Linked From would offer closed tasks in editable living notes, omit archives and daily notes, and allow Mac Capture to add missing block IDs.
review: "763.766×683 px, fit 85.5%. Question and visual checks passed. The two filters, eligibility branches and missing ID path are clear. 1 revision."
```

```mermaid
---
title: "Why does Linked From lose editable closed tasks?"
accTitle: "Current and proposed Linked From filters for closed tasks"
accDescr: "The current first filter drops editable closed tasks. The proposed filter keeps them in living notes and allows Mac Capture to add a missing block ID."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 16
    wrappingWidth: 240
---
flowchart TD
  subgraph PLAN["Proposed · bob-cli and Mac Capture"]
    direction TB
    D["`**Closed sources**<br/>Done or Cancelled`"]
    Q{{"`**Editable living note?**`"}}
    N["`**Omit**<br/>Archives and<br/>daily notes`"]
    Y["`**Offer task**<br/>Selectable source`"]
    I["`**Add block ID**<br/>Allow closed tasks`"]
    D -.-> Q
    Q -.->|"No"| N
    Q -.->|"Yes"| Y
    Y -.->|"accepted without ID"| I
  end
  subgraph TODAY["Today · bob-cli"]
    direction TB
    A["`**First filter**<br/>Keep open editable tasks<br/>or read-only sources`"]
    B["`**Closed filter**<br/>Keep closed or archived`"]
    C["`**Vault audit**<br/>5,308 disabled<br/>0 selectable`"]
    A -->|"editable closed<br/>tasks lost"| B
    B -->|"only read-only rows"| C
  end
  style TODAY fill:none,stroke:#C0392B
  style PLAN fill:none,stroke:#2E7D4F
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class Q decision
  class A,B,C risk
  class D,N,Y,I outcome
  class D,Q,N,Y,I proposed
```

## closed-request

```yaml
anchor: |-
  The first `Open → Closed` press runs one latest-wins `-C` subprocess
question: |-
  What would Mac Capture do if the Closed list were cached, the request were interrupted or the load failed?
illustrates: |-
  Mac Capture would reuse a session snapshot or keep Open rows visible during a fetch, with separate outcomes for cancellation, success, failure and older Bob versions.
caption: A cached switch would be immediate, while an interrupted or failed first load would leave Open results in place.
review: "753.016×632 px, fit 86.7%. Question and visual checks passed. The cache branch and four fetch outcomes have distinct labels and arrowheads. 1 revision."
```

```mermaid
---
title: "How would Mac Capture load closed tasks?"
accTitle: "Proposed session cache and recovery paths in Mac Capture"
accDescr: "A cached list needs no process. During a first load, existing rows stay visible but cannot be activated. A second toggle supersedes the request. Failure offers retry or an update."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 12
    wrappingWidth: 230
---
flowchart TD
  Q{{"`**Closed list cached<br/>this session?**`"}}
  A["`**Show Closed**<br/>No new process`"]
  B["`**Fetch closed tasks**<br/>Show existing rows<br/>Pause activation`"]
  C["`**Keep Open**<br/>Cancel or<br/>supersede fetch`"]
  D["`**Show Closed**<br/>Cache list`"]
  E["`**Keep Open**<br/>Offer Retry`"]
  F["`**Keep Open**<br/>Prompt update`"]
  Q -.->|"Yes"| A
  Q -.->|"No"| B
  B -.->|"toggle again"| C
  B -.->|"latest request<br/>succeeds"| D
  B -.->|"load fails"| E
  B -.->|"older Bob"| F
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class Q decision
  class A,B,C,D focus
  class E,F risk
  class Q,A,B,C,D,E,F proposed
```
