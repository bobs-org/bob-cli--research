# Diagram proposals: Gmail Task Envelope: Consolidated Design for `^gmail-task-indicator`

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/gmail_task_envelope/gmail_task_envelope__final.md
producer: research.a5.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## reply-links

```yaml
anchor: |-
  one direct link-only plain child bullet resolving to
question: |-
  Which mail links can trigger a reply badge today and under the proposal?
illustrates: |-
  The proposed row badge and envelope share a reply test across all eligible mail links on the task row and its direct link-only children.
caption: The proposed badge and envelope both flag a qualifying reply from either the task row or a direct link-only child.
review: "754.402×673 px, fit 86.5%. Question and visual checks passed. First-link limit and both proposed link sources are legible, with both outputs visible. One revision."
```

```mermaid
---
title: "Which mail links can trigger a reply badge?"
accTitle: "Current and proposed links checked for replies"
accDescr: "Today the badge checks just the first mail link on a task row. The proposal checks eligible links on the row and on a direct link-only child bullet. A qualifying reply on any such link lights both the badge and the envelope."
config:
  flowchart:
    rankSpacing: 26
    nodeSpacing: 18
    wrappingWidth: 235
---
flowchart TB
  subgraph PLAN["Proposed for open tasks"]
    direction TB
    ALL["`**Task row**<br/>All eligible links`"]
    CHILD["`**Direct child**<br/>Plain link-only bullet`"]
    NOTE["`**Mail note**<br/>One clear match`"]
    ANY["`**Reply test**<br/>Check every linked thread`"]
    MARK["`**Row badge**<br/>Marks the reply`"]
    COUNT["`**Envelope**<br/>Counts the task once`"]
    ALL -.->|"Resolves to"| NOTE
    CHILD -.->|"Resolves to"| NOTE
    NOTE -.-> ANY
    ANY -.->|"If any qualifies"| MARK
    ANY -.->|"If any qualifies"| COUNT
  end
  subgraph TODAY["Today"]
    direction TB
    ROW["`**Task row**<br/>First mail link only`"]
    TEST["`**Reply test**<br/>Check that thread`"]
    BADGE["`**Row badge**<br/>Marks the reply`"]
    ROW --> TEST
    TEST -->|"If it qualifies"| BADGE
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class ROW,TEST,BADGE muted
  class ALL,CHILD,NOTE,ANY focus
  class MARK,COUNT outcome
  class ALL,CHILD,NOTE,ANY,MARK,COUNT proposed
  style TODAY fill:none,stroke:#6B7280
  style PLAN fill:none,stroke:#3B78C2,stroke-dasharray:5 3
```

## same-day-replies

```yaml
anchor: |-
  a reply arriving later the same day you confirmed a
question: |-
  Why can one same-day reply stay visible overnight while another goes unflagged?
illustrates: |-
  The proposed envelope keeps a resurfaced task visible after the reply badge clears at midnight, while an unheld Next or WIP task relies on its daily review.
caption: After midnight, the proposed envelope keeps a marked task visible as due again, while unmarked lane tasks rely on daily review.
review: "614.031×670 px, fit 100.0%. Question and visual checks passed. Both evening and morning outcomes are traceable in separate columns. One revision."
```

```mermaid
---
title: "What happens overnight to a same-day reply?"
accTitle: "Two replies after confirmation on the same day"
accDescr: "With today's unblock marker the proposed envelope shows news, then due again after midnight. An unheld Next or work-in-progress task gets no such marker, so the daily lane review covers it."
config:
  flowchart:
    rankSpacing: 32
    nodeSpacing: 32
    wrappingWidth: 260
---
flowchart TD
  MAIL["`**Counted reply**<br/>After confirmation the same day`"]
  TIE["`**Resurfaced task**<br/>Marked unblocked today`"]
  LANE["`**Next or work in progress**<br/>Sync skips the marker`"]
  NEWS["`**Reply badge visible**<br/>Proposed envelope shows news`"]
  DARK["`**No reply badge**<br/>Proposed envelope stays dark`"]
  DUE["`**Due again**<br/>Badge clears, task remains`"]
  WALK["`**Daily lane review**<br/>Covers the task`"]
  MAIL -->|"Reply with marker"| TIE
  MAIL -->|"Unheld lane task"| LANE
  TIE -.->|"That evening"| NEWS
  LANE -.->|"That day"| DARK
  NEWS -.->|"After midnight"| DUE
  DARK -.->|"Next review"| WALK
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class MAIL,TIE,LANE focus
  class NEWS,DUE outcome
  class DARK,WALK muted
  class NEWS,DARK,DUE proposed
```

## click-revalidation

```yaml
anchor: |-
  Revalidate the target against a fresh snapshot before every jump
question: |-
  How would a click reach the intended task if the vault changed?
illustrates: |-
  The proposed indicator rechecks the chosen target against a fresh snapshot on every click, including repeat clicks, and warns if the task changed or the note disappeared.
caption: The proposed indicator opens only an unchanged target and warns if the task moved, changed, or lost its note.
review: "660.25×540 px, fit 98.9%. Question and visual checks passed. All three click paths lead to one check with distinct success and failure outcomes. One revision."
```

```mermaid
---
title: "How would a click find the right Gmail task?"
accTitle: "Proposed navigation and recovery on a changed task"
accDescr: "The segment and whether the click is repeated select the target. Every jump rechecks the row. A changed task or missing note leads to a notice."
config:
  flowchart:
    rankSpacing: 30
    nodeSpacing: 22
    wrappingWidth: 230
---
flowchart TD
  NEWS["`**New or replied**<br/>Oldest first`"]
  DUE["`**Due again**<br/>First in review order`"]
  NEXT["`**Repeat click**<br/>Next task in segment`"]
  CHECK{{"`**What does rechecking show?**`"}}
  RETRY["`**Refresh and notify**<br/>Ask to try again`"]
  OPEN["`**Open note at row**<br/>Leave task unchanged`"]
  MISS["`**Show notice**<br/>Create nothing`"]
  NEWS -.->|"First click"| CHECK
  DUE -.->|"First click"| CHECK
  NEXT -.->|"Either segment"| CHECK
  CHECK -.->|"Moved or changed"| RETRY
  CHECK -.->|"Unchanged"| OPEN
  CHECK -.->|"Note missing"| MISS
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class NEWS,DUE,NEXT,OPEN focus
  class CHECK decision
  class RETRY,MISS risk
  class NEWS,DUE,NEXT,CHECK,RETRY,OPEN,MISS proposed
```
