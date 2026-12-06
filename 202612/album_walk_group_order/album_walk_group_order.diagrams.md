# Diagram proposals: Within-group record order for album walks

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/album_walk_group_order/album_walk_group_order__final.md
producer: research.88.image
check: "mmdc 12.0.0 with --no-sandbox and the PDF-mirroring config rendered 1 of 1 Mermaid diagrams"
```

## plugin-custom-order-gate

```yaml
anchor: |-
  non-alphabetical walk line locks every Record Card rail into
question: |-
  Why does custom order trap the old plugin in syncing, and what does the proposed capability gate change?
illustrates: |-
  For an album authoring walk_order, the JS walk model's title-only comparison loops on stored custom neighbors, while the proposed plugin marks order unavailable without record_walk_order_v1 and otherwise applies list positions with the same title fallback as the command-line implementation.
caption: "Custom ordering traps the old plugin in sync retries; the proposed plugin gates on record_walk_order_v1 and matches the command-line title fallback."
review: "458x1110 px, fit 80.4%; question, source trace and visual checks passed; 1 revision, 2 look rounds; SVG/PNG used identical PDF config; broken-source negative check exited nonzero"
```

```mermaid
---
title: "Custom order: current loop and proposed gate"
accTitle: "Current sync loop and proposed capability gate"
accDescr: "For an album with custom walk order, the old plugin repeatedly compares title order against stored neighbors. The proposed plugin checks capability support and uses list ordering, or marks order unavailable."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 140
---
flowchart LR
  subgraph OLD["Current plugin"]
    direction TB
    CHECK["`**Title-only check**<br/>Stored custom neighbors`"]
    SYNCING["`**Syncing**<br/>Navigation disabled`"]
    RETRY["`**Sync request**<br/>Recheck title order`"]
    CHECK -->|"neighbors mismatch"| SYNCING
    SYNCING -->|"schedules"| RETRY
    RETRY -->|"rechecks"| CHECK
  end
  subgraph NEW["Proposed plugin"]
    direction TB
    GATE{{"`**Capability present?**`"}}
    UNAVAILABLE["`**Unavailable**<br/>No mismatch loop`"]
    ORDER["`**List ordering**<br/>Same fallback as CLI`"]
    GATE -.->|"No"| UNAVAILABLE
    GATE -.->|"Yes"| ORDER
  end
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class CHECK,SYNCING,RETRY risk
  class GATE,UNAVAILABLE decision
  class ORDER outcome
  class GATE,UNAVAILABLE,ORDER proposed
  style OLD fill:none,stroke:#C0392B
  style NEW fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```
