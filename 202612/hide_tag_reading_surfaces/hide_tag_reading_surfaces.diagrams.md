# Diagram proposals: Hiding `#hide` note bullets from tracks and reading editions

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/hide_tag_reading_surfaces/hide_tag_reading_surfaces__final.md
producer: research.8n.image
check: "mmdc 12.0.0 with Puppeteer's --no-sandbox flag and the PDF-mirroring config rendered 1 of 1 Mermaid diagrams"
```

## pdf-omission-count-gate

```yaml
anchor: |-
  renders only inside `if is_meta_list(stats)`, and `is_meta_list` returns false for
question: |-
  Why can a PDF silently lose an omission count?
illustrates: |-
  Empty `bob-stats` suppresses the `bob-omitted` masthead, and the proposed `note.lua` fix lets already-assembled omission text render independently of stats.
caption: Render omission counts independently of stats so an empty stats list cannot silently suppress the PDF masthead count.
review: "778.281 x 611 px, fit 83.9%; reader question, labels, arrowheads, source trace and visual checks passed; 1 layout revision; 2 look rounds; no parse fixes"
```

```mermaid
---
title: "Why can a PDF silently lose an omission count?"
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 18
    wrappingWidth: 180
---
flowchart TB
  subgraph FIX["Proposed fix: render independently"]
    B["`**Omitted text**<br/>Count already assembled`"]
    KEEP["`**PDF masthead**<br/>Count printed without stats`"]
    B -.->|"proposed: no stats gate"| KEEP
  end
  subgraph CURRENT["Current: stats control omission text"]
    A["`**Omitted text**<br/>Count already assembled`"]
    Q{{"`**Stats list nonempty?**`"}}
    SHOW["`**PDF masthead**<br/>Count printed`"]
    LOST["`**PDF masthead**<br/>Count silently lost`"]
    A -->|"render gate"| Q
    Q -->|"Yes"| SHOW
    Q -->|"No"| LOST
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class A,B,SHOW,KEEP focus
  class Q decision
  class LOST risk
  class B,KEEP proposed
  style CURRENT fill:none,stroke:#3B78C2
  style FIX fill:none,stroke:#3B78C2,stroke-dasharray:5 3
```
