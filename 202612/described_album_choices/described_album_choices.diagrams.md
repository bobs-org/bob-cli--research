# Diagram proposals: Described album choices: consolidated research and recommendation

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/described_album_choices/described_album_choices__final.md
producer: research.7y.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 2 of 2 Mermaid diagrams; Puppeteer --no-sandbox; broken-input rejection verified"
```

## authoring-and-legacy

```yaml
anchor: |-
  Undo needs it, because the inverse of removing an
question: |-
  How can descriptions be required without breaking legacy reads or Undo?
illustrates: |-
  Normal choice.add requires a description, explicit null permits legacy Undo, and missing descriptions only warn on read, keeping capture and sync usable.
caption: Normal additions require descriptions; either legacy gaps or explicit-null Undo produce warnings on read while capture and sync remain usable.
review: "801.375x764 px, fit 81.5%; question, labels, arrowheads, crossings, reading direction, and source checks passed; 1 revision, 2 visual checks"
```

```mermaid
---
title: "Proposed: descriptions, legacy reads, and Undo"
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 140
---
flowchart TD
  ADD["`**Add a choice**<br/>Authoring operation`"]
  PAYLOAD{{"`**Description?**`"}}
  VALID["`**Accept**<br/>Described choice`"]
  REFUSE["`**Refuse**<br/>Missing description`"]
  OPT["`**Allow null**<br/>Restore legacy choice`"]
  LEGACY["`**Legacy gap**<br/>No description`"]
  WARN["`**Warn only**<br/>Capture and sync still work`"]
  ADD -.->|"proposed validation"| PAYLOAD
  PAYLOAD -.->|"valid sentence"| VALID
  PAYLOAD -.->|"key omitted"| REFUSE
  PAYLOAD -.->|"explicit null"| OPT
  OPT -.->|"on read"| WARN
  LEGACY -.->|"on read"| WARN
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class PAYLOAD,REFUSE decision
  class VALID,OPT,WARN outcome
  class ADD,LEGACY muted
  class ADD,PAYLOAD,VALID,REFUSE,OPT,LEGACY,WARN proposed
```

## mac-choice-paths

```yaml
anchor: |-
  For a **Choices** field with its value menu open, replace the Record Card's horizontal
question: |-
  Why must both Mac choice paths change?
illustrates: |-
  The Record Card's valueScroller ignores detail today, so the proposal replaces its strip with two-line choices while placing fallback descriptions on the wrapping third line.
caption: The primary Mac Record Card needs two-line choices; the generic fallback needs descriptions on its existing wrapping third line.
review: "498x932 px, fit 95.8%; question, labels, arrowheads, crossings, reading direction, and source checks passed; 1 revision, 2 visual checks"
```

```mermaid
---
title: "Why must both Mac choice paths change?"
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 160
---
flowchart LR
  subgraph TODAY["Today"]
    direction TB
    TDATA["`**Choice completion**<br/>Label and breadcrumb`"]
    TCARD["`**Record Card**<br/>One-line strip ignores breadcrumb`"]
    TFALL["`**Fallback row**<br/>Label and breadcrumb`"]
    TDATA -->|"Record Card shown"| TCARD
    TDATA -->|"fallback only"| TFALL
  end
  subgraph PROPOSAL["Proposed"]
    direction TB
    PDATA["`**Choice completion**<br/>Add description`"]
    PCARD["`**Record Card**<br/>Two-line choices; breadcrumb when filtering`"]
    PFALL["`**Fallback row**<br/>Description wraps on third line`"]
    PDATA -.->|"Record Card shown"| PCARD
    PDATA -.->|"fallback only"| PFALL
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class TDATA,PDATA focus
  class TCARD,TFALL muted
  class PCARD,PFALL outcome
  class PDATA,PCARD,PFALL proposed
  style TODAY fill:none,stroke:#6B7280
  style PROPOSAL fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```
