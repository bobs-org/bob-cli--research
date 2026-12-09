# Diagram proposals: Property-card `=` editor completeness: consolidated verdict and plan

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/property_card_editor_completeness/property_card_editor_completeness__final.md
producer: research.8q.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 2 of 2 Mermaid diagrams; pinned npx CLI with Puppeteer --no-sandbox; deliberately broken input exited nonzero"
```

## numbered-write-routing

```yaml
anchor: |-
  rendered only when `field.kind === "choices"` and `trackNumbersCapable`. Ops:
question: |-
  When may the numbered control emit an operation, and what does it preserve?
illustrates: |-
  The proposed numbered control is Choices-only and capability-gated, preserves untouched authored values exactly, and maps explicit toggles to field.set set/unset operations.
caption: Choices plus album_track_numbers_v1 gate the proposed control; untouched values preserve absence, false, or true, while toggles set true or unset.
review: "703.319x610 px, fit 92.8%; question and visual checks passed; no crossings, labels and arrowheads clear; all nodes and branches traced to report passages; 0 revisions"
```

```mermaid
---
title: "Proposed: when does numbered emit an operation?"
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 16
    wrappingWidth: 220
---
flowchart TD
  ELIGIBLE{{"`**Choices + capability?**<br/>Both required`"}}
  HIDDEN["`**No numbered control**<br/>No operation`"]
  ACTION{{"`**Numbered action?**`"}}
  KEEP["`**Untouched: no operation**<br/>Preserve absent / false / true`"]
  SET["`**field.set**<br/>Set numbered: true`"]
  UNSET["`**field.set**<br/>Unset numbered`"]
  ELIGIBLE -.->|No| HIDDEN
  ELIGIBLE -.->|Yes| ACTION
  ACTION -.->|Untouched| KEEP
  ACTION -.->|Toggle on| SET
  ACTION -.->|Toggle off| UNSET
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class ELIGIBLE,ACTION decision
  class SET,UNSET outcome
  class HIDDEN,KEEP muted
  class ELIGIBLE,ACTION,HIDDEN,KEEP,SET,UNSET proposed
```

## field-control-gating

```yaml
anchor: |-
  stage renders "Initial choices" rows regardless of the chosen kind (both
question: |-
  How does the repair stop offering controls that bob refuses?
illustrates: |-
  The proposed field-stage repair gates bounds to Number fields, hides Default on status, and restricts Initial choices to new Choices fields.
caption: "Proposed gating removes invalid controls: Number-only bounds, no status Default, and Choices-only Initial choices; blank bounds unset, and zero stays valid."
review: "803.031x485 px, fit 81.3%; question and visual checks passed; paired controls and replacement arrows clear; all nodes and arrows traced to report passages; 0 revisions"
```

```mermaid
---
title: "Proposed: show controls only where bob accepts them"
config:
  flowchart:
    rankSpacing: 30
    nodeSpacing: 24
    wrappingWidth: 220
---
flowchart LR
  subgraph TODAY["Today: field edit / field add"]
    direction TB
    B0["`**Minimum / Maximum**<br/>Six controls, every kind`"]
    D0["`**Default**<br/>Shown even on status`"]
    C0["`**Initial choices**<br/>Shown for every new kind`"]
  end
  subgraph PROPOSED["Proposed: field edit / field add"]
    direction TB
    B1["`**Minimum / Maximum**<br/>Number only; two optional inputs`"]
    D1["`**Default**<br/>Hidden on status`"]
    C1["`**Initial choices**<br/>New Choices fields only`"]
  end
  B0 -.->|proposed fix| B1
  D0 -.->|proposed fix| D1
  C0 -.->|proposed fix| C1
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class B0,D0,C0 risk
  class B1,D1,C1 outcome
  class B1,D1,C1 proposed
  style TODAY fill:none,stroke:#C0392B
  style PROPOSED fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```
