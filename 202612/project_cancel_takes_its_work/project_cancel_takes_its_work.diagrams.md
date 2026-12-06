# Diagram proposals: Project cancel takes its work

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/project_cancel_takes_its_work/project_cancel_takes_its_work__final.md
producer: research.81.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams; pinned npx CLI with Puppeteer --no-sandbox"
```

## edge-memory

```yaml
anchor: |-
  Bob's memory of the last lifecycle state it acted on, so sync cascades
question: |-
  How does projects sync detect one cancellation without repeating the cascade?
illustrates: |-
  Projects sync compares the project checkbox with frontmatter status to detect the cancel edge, while either outcome still checks the restore invariant on every pass.
caption: "Sync cascades only on a new cancellation edge; either branch still checks for eligible restoration."
review: "508.594×764 px, fit 100.0%; question, source trace, labels, arrowheads, routing, and visual checks passed; 0 revisions"
```

```mermaid
---
title: "Proposed: how does sync cascade only once?"
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 20
    wrappingWidth: 210
---
flowchart TD
  READ["`**Projects sync**<br/>Compare checkbox and frontmatter status`"]
  EDGE{{"`**New cancel edge?**`"}}
  CANCEL["`**Cascade open work**<br/>Set status to canceled`"]
  SKIP["`**No forward sweep**<br/>Rescued children stay open`"]
  RESTORE["`**Restore eligible tasks**<br/>Check on every sync run`"]
  READ -.->|"Detect transition"| EDGE
  EDGE -.->|"Checkbox canceled;<br/>status was not canceled"| CANCEL
  EDGE -.->|"No new cancel edge"| SKIP
  CANCEL -.->|"Then"| RESTORE
  SKIP -.->|"Then"| RESTORE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class READ,CANCEL,SKIP focus
  class EDGE decision
  class RESTORE outcome
  class READ,EDGE,CANCEL,SKIP,RESTORE proposed
```

## today-proposed

```yaml
anchor: |-
  Canceling today: the 4 residents with no own Depends-On
question: |-
  What happens to the 35 draft tasks today versus under the proposal?
illustrates: |-
  Canceling sase_blog_drafts today frees four residents into Ready and leaves 31 Blocked, whereas the proposal cancels both groups together.
caption: "In the research snapshot, cancel frees four drafts and strands 31; the proposal cancels all 35 residents together."
review: "754.195×445 px, fit 86.6%; question, source trace, labels, arrowheads, routing, and visual checks passed; 1 revision to place Today before Proposed"
```

```mermaid
---
title: "What happens to the 35 draft tasks?"
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 18
    wrappingWidth: 160
---
flowchart TD
  subgraph PROPOSAL["Proposed behavior"]
    PC["`**Cancel project**<br/>sase_blog_drafts`"]
    ALL["`**35 residents**<br/>Canceled together`"]
    PC -.->|"Both groups included"| ALL
  end
  subgraph TODAY["Today — research snapshot"]
    TC["`**Cancel project**<br/>sase_blog_drafts`"]
    FOUR["`**4 residents**<br/>Ready; next-day Ticklers`"]
    REST["`**31 residents**<br/>Remain Blocked`"]
    TC -->|"No own dependencies"| FOUR
    TC -->|"Wave-chained dependencies"| REST
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class TC,PC focus
  class FOUR,REST risk
  class ALL outcome
  class PC,ALL proposed
  style TODAY fill:none,stroke:#C0392B
  style PROPOSAL fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

## owner-chain

```yaml
anchor: |-
  Trees restore top-down in one pass: reopening P
question: |-
  Why does reopening an ancestor restore its cascade branch but leave an independently canceled branch closed?
illustrates: |-
  Trees restore top-down because each pristine, date-matched cascade entry names its immediate project owner, while an independently canceled owner restores nothing.
caption: "Restoration follows immediate project ownership top-down; independently canceled branches remain closed."
review: "520×662 px, fit 100.0%; question, source trace, labels, arrowheads, routing, and visual checks passed; 0 revisions"
```

```mermaid
---
title: "Proposed: why does only the cascade branch reopen?"
config:
  flowchart:
    rankSpacing: 28
    nodeSpacing: 28
    wrappingWidth: 200
---
flowchart TD
  ROOT["`**Reopened ancestor**<br/>Its project task is open`"]
  CHILD["`**Cascade-owned sub-project**<br/>Restores first`"]
  RES["`**Eligible residents**<br/>Restore once their owner opens`"]
  CLOSED["`**Independently canceled sub-project**<br/>Stays closed`"]
  KEPT["`**Canceled residents**<br/>Stay canceled`"]
  ROOT -.->|"Pristine, date-matched entry<br/>names ancestor: restore"| CHILD
  CHILD -.->|"Pristine, date-matched entries<br/>name sub-project: restore"| RES
  ROOT -.->|"Own cancellation:<br/>leave closed"| CLOSED
  CLOSED -.->|"Owner closed:<br/>do not restore"| KEPT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class ROOT focus
  class CHILD,RES outcome
  class CLOSED,KEPT muted
  class ROOT,CHILD,RES,CLOSED,KEPT proposed
```
