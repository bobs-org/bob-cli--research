# Diagram proposals: Tracking every noteworthy gap in Gaps

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/unnoted_gap_inventory/unnoted_gap_inventory__final.md
producer: research.84.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 1 of 1 Mermaid diagrams"
```

## inventory-survives-client-failure

```yaml
anchor: |-
  survives every client failure, renders with zero new widget machinery, and implements
question: |-
  Which proposed inventory survives a client failure?
illustrates: |-
  Stored empty bullets survive every client failure and remain visible everywhere plain text is, while the painted inventory depends on the client and stats cache.
caption: Stored pin-only rows preserve inventory through client failures; painted rows depend on client rendering. Storage remains subject to approval.
review: "780.734x611 px, fit 83.6%; question, source trace, labels, arrowheads, reading direction and visual checks passed; 1 revision; batch and negative parse checks passed"
```

```mermaid
---
title: "Which proposed inventory survives a client failure?"
accTitle: "Painted versus stored unnoted-gap inventory"
accDescr: "Painted rows require a working client and cache. Proposed stored pin-only rows remain in the daily note through client failures; adopting storage requires approval."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 140
---
flowchart TB
  subgraph PAINT["Painted proposal (fallback)"]
    P["`**Unnoted gap**<br/>Read from ledger`"]
    PC{{"`**Client/cache works?**`"}}
    PA["`**Visible rows**<br/>Live Preview / Reading`"]
    PF["`**No inventory**<br/>Client/cache unavailable`"]
    P -.->|"derive at read time"| PC
    PC -.->|"Yes"| PA
    PC -.->|"No"| PF
  end
  subgraph STORE["Stored proposal (approval needed)"]
    S["`**Unnoted gap**<br/>Read from ledger`"]
    SF["`**Pin-only file rows**<br/>Real buffer lines`"]
    SA["`**Inventory remains**<br/>Vim · Source<br/>mobile · git`"]
    S -.->|"existing atomic write"| SF
    SF -.->|"even if client fails"| SA
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class P,PC,S focus
  class PA,PF muted
  class SF,SA outcome
  class P,PC,PA,PF,S,SF,SA proposed
  style PAINT fill:none,stroke:#3B78C2
  style STORE fill:none,stroke:#2E7D4F
```
