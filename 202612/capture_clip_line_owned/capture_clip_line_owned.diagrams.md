# Diagram proposals: `%c` in many more contexts: make the clip line-owned

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/capture_clip_line_owned/capture_clip_line_owned__final.md
producer: research.72.image
check: "mmdc 12.0.0 with the PDF-mirroring config and Puppeteer no-sandbox rendered 1 of 1 Mermaid diagrams"
```

## placement-preview-ownership

```yaml
anchor: |-
  stitches its preview as `task_line` + children + `clip.lines`, which cannot express a
question: |-
  Why must Bob's placement model and the Mac preview change together?
illustrates: |-
  Keeping each clip's line anchor in Bob and passing exact preview_rows to the Mac makes a new-task child clip's preview agree with the committed block.
caption: For new-task child clips, Bob preserves the line anchor and supplies exact preview rows so the Mac displays the nesting Bob writes.
review: "621.6×673 px, fit 100%; question, source-trace and visual checks passed; 1 visual revision; batch parse passed; unique anchor confirmed"
```

```mermaid
---
title: "Why must placement and preview change together?"
accTitle: "Current versus proposed clip ownership"
accDescr: "Today Bob loses the clip line and the Mac reconstructs the preview. The proposal keeps the anchor in Bob and sends exact preview rows to the Mac. Each column follows the clip representation from draft to preview."
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 24
    wrappingWidth: 225
---
flowchart TB
  subgraph PROPOSAL["Proposed: line-owned clips"]
    direction TB
    PDRAFT["`**New-task draft**<br/>Child-line %c`"]
    PBOB["`**Bob placement**<br/>Keeps the line anchor`"]
    PWIRE["`**Bob output**<br/>Exact preview rows`"]
    PMAC["`**Mac preview**<br/>Renders supplied rows`"]
    PDRAFT -.->|"Retains the clip site"| PBOB
    PBOB -.->|"Assembles at the anchor"| PWIRE
    PWIRE -.->|"Mac uses exact rows"| PMAC
  end
  subgraph TODAY["Today"]
    direction TB
    TDRAFT["`**New-task draft**<br/>Child-line %c`"]
    TBOB["`**Bob placement**<br/>One item-wide clip`"]
    TWIRE["`**Bob output**<br/>Separate clip.lines`"]
    TMAC["`**Mac preview**<br/>Stitches parent, children, clip`"]
    TDRAFT -->|"Hoists; discards line"| TBOB
    TBOB -->|"Emits parent-level clip"| TWIRE
    TWIRE -->|"Mac reconstructs rows"| TMAC
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class TDRAFT,PDRAFT focus
  class TBOB,TWIRE,TMAC risk
  class PBOB,PWIRE,PMAC outcome
  class PDRAFT,PBOB,PWIRE,PMAC proposed
  style TODAY fill:none,stroke:#C0392B
  style PROPOSAL fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```
