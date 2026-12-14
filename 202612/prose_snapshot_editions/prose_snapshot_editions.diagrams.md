# Diagram proposals: Prose note snapshots: archive the writing first, then file the reading edition

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/prose_snapshot_editions/prose_snapshot_editions__final.md
producer: research.6m.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 1 of 1 Mermaid diagrams"
```

## albums-integration-gates

```yaml
anchor: |-
  epic's phases): wire the cabinet registry entries **after xs.7** (Beats cabinet edits
question: |-
  Which snapshot work can proceed in parallel, and which Prose Albums milestones gate integration?
illustrates: |-
  Core work and new plugin fragments develop in parallel, while cabinet wiring, shortcut/deployment, and memory wait for xs.7, xs.10, and xs.13 respectively, with a Markdown-only checkpoint immediately before xs.13 retires the arrow lines.
caption: Develop in parallel; arrows mark integration prerequisites, including a Markdown-only checkpoint immediately before xs.13 retires arrow lines.
review: "843.281x799 px, fit 77.4%; question, visual, source-trace, and unique-anchor checks passed; 1 visual revision; dashed arrows mean must precede, with no ordering asserted between gate rows"
```

```mermaid
---
title: "Proposed snapshots: what must wait?"
accTitle: "Snapshot integration gates alongside the Prose Albums epic"
accDescr: "Core and new plugin fragments develop in parallel. Cabinet wiring waits for xs.7; shortcut and deployment wait for xs.10. A Markdown-only checkpoint precedes xs.13 arrow-line retirement, and memory settles afterward."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 14
    wrappingWidth: 150
    padding: 10
---
flowchart LR
  subgraph GATE13["Prose Albums epic · xs.13 gate"]
    direction LR
    KEEP["`**Markdown-only checkpoint**<br/>Blog draft`"]
    XS13["`**xs.13**<br/>Retire 71 arrow lines`"]
    MEMORY["`**Settle memory**<br/>Glossary + decisions`"]
    KEEP -.->|"just before"| XS13
    XS13 -.->|"before"| MEMORY
  end
  subgraph GATE10["Prose Albums epic · xs.10 gate"]
    direction LR
    XS10["`**xs.10**<br/>gb shortcut`"]
    DEPLOY["`**Add gs + deploy**<br/>bob plugins sync`"]
    XS10 -.->|"before"| DEPLOY
  end
  subgraph GATE7["Prose Albums epic · xs.7 gate"]
    direction LR
    XS7["`**xs.7**<br/>Beats cabinet`"]
    WIRE["`**Cabinet wiring**<br/>Shared registry entries`"]
    XS7 -.->|"before"| WIRE
  end
  WORK["`**Core + new plugins**<br/>Develop in parallel`"]
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class XS7,XS10,XS13 focus
  class WORK,WIRE,DEPLOY,KEEP,MEMORY outcome
  class WORK,WIRE,DEPLOY,KEEP,MEMORY proposed
  style GATE7 fill:none,stroke:#3B78C2
  style GATE10 fill:none,stroke:#3B78C2
  style GATE13 fill:none,stroke:#3B78C2
```
