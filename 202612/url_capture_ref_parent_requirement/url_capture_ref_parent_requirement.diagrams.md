# Diagram proposals: Require a parent for URL reference captures

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/url_capture_ref_parent_requirement/url_capture_ref_parent_requirement__final.md
producer: research.8t.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 2 of 2 Mermaid diagrams; retained Puppeteer --no-sandbox after the smoke test"
```

## duplicate-order

```yaml
anchor: |-
  a route on a *later duplicate* of the same URL does not
question: |-
  Why does a route on a later duplicate not repair a bare first URL?
illustrates: |-
  The check must bind to the item that actually queues, so a route on a later duplicate does not repair the earlier job-producing item.
caption: "For a new queueable URL, routing its first occurrence passes the parent rule; routing only a later duplicate leaves the batch refused."
review: "675.859×553 px, fit 96.6%; question, source trace, and visual checks passed; 0 visual revisions"
```

```mermaid
---
title: "Proposed: why does duplicate URL order matter?"
accTitle: "The job-producing URL must name its parent"
accDescr: "For a new queueable URL repeated twice, routing only the second occurrence leaves the first job without a named parent and the batch refuses. Routing the first lets the parent rule pass."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 20
    wrappingWidth: 230
---
flowchart TD
  subgraph BARE["Bare URL first"]
    direction TB
    B1["`**Same new URL twice**<br/>1: URL<br/>2: URL @route`"]
    B2["`**First item: default parent**<br/>Second item: duplicate`"]
    B3["`**Whole batch refuses**<br/>Nothing written`"]
    B1 -.->|"planner classifies"| B2
    B2 -.->|"named parent missing"| B3
  end
  subgraph ROUTED["Routed URL first"]
    direction TB
    R1["`**Same new URL twice**<br/>1: URL @route<br/>2: URL`"]
    R2["`**First item: explicit parent**<br/>Second item: duplicate`"]
    R3["`**Parent rule passes**<br/>First item queues`"]
    R1 -.->|"planner classifies"| R2
    R2 -.->|"named parent present"| R3
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class B1,B2,R1,R2 focus
  class B3 risk
  class R3 outcome
  class B1,B2,B3,R1,R2,R3 proposed
  style BARE fill:none,stroke:#3B78C2
  style ROUTED fill:none,stroke:#3B78C2
```

## refusal-recovery

```yaml
anchor: |-
  today's auto-open requires a dry run that *succeeded*
question: |-
  Why does the Mac picker need to ship before bob enforces the new parent rule?
illustrates: |-
  Today’s auto-open requires a successful queued dry run, while updated Mac opens the Route Picker Card from a ref_parent_required refusal and keeps the draft on Esc.
caption: "Mac ships first so a new bob refusal opens a parent choice; old Mac instead shows a coded refusal without its picker."
review: "819.973×691 px, fit 79.6%; question, source trace, and visual checks passed; 2 layout revisions"
```

```mermaid
---
title: "Proposed parent refusal: can Mac recover?"
accTitle: "Why the Mac picker ships before the new bob rule"
accDescr: "Old Mac needs a successful queued dry run to open its picker, so a new bob refusal leaves a visible error. Updated Mac opens the route picker from the refusal, preserves the draft on Escape, and asks again on submit."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 170
---
flowchart TD
  REF["`**bob refuses**<br/>Reference parent required`"]
  subgraph OLD["Current Mac + proposed bob"]
    direction TB
    TRIGGER["`**File under stays closed**<br/>Trigger needs successful dry run`"]
    ERROR["`**Visible coded refusal**<br/>No silent inbox capture`"]
    TRIGGER -.->|"shows refusal"| ERROR
  end
  subgraph NEW["Updated Mac + proposed bob"]
    direction TB
    CARD["`**Route Picker Card**<br/>Refusal opens a choice`"]
    ROUTE["`**Named parent added**<br/>Canonical @route`"]
    DRAFT["`**Draft preserved**<br/>Parent still missing`"]
    CARD -.->|"accept route"| ROUTE
    CARD -.->|"Esc"| DRAFT
  end
  REF -.->|"current Mac"| OLD
  REF -.->|"updated Mac"| NEW
  DRAFT -.->|"submit again"| REF
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class REF,TRIGGER,ERROR risk
  class CARD,DRAFT focus
  class ROUTE outcome
  class REF,TRIGGER,ERROR,CARD,DRAFT,ROUTE proposed
  style OLD fill:none,stroke:#C0392B
  style NEW fill:none,stroke:#3B78C2
```
