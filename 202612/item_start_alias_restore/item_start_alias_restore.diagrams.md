# Diagram proposals: Restore `.` → `@` and `\` → `#` at an empty capture-item start

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/item_start_alias_restore/item_start_alias_restore__final.md
producer: research.68.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 1 of 1 Mermaid diagrams"
```

## empty-picker-restoration

```yaml
anchor: |-
  empty route list dismisses completion without restoring `.`. This is a pre-existing
question: |-
  After the proposed restore, which keys restore the typed opener, and where does Ctrl-[ fail?
illustrates: |-
  The pre-existing Ctrl-[ parity gap affects the empty route list, while Space/Escape restores both item-start opener keys and Ctrl-[ restores the backslash.
caption: "Space/Escape restores both opener keys; Ctrl-[ restores backslash but leaves @ in the route picker until the optional parity fix."
review: "694.516×526 px, fit 94.0%; reader question and visual checks passed; source trace checked; 0 revisions"
```

```mermaid
---
title: "After the proposed restore, which keys restore the opener?"
accTitle: "Empty picker restoration and the pre-existing Control bracket gap"
accDescr: "With the proposed mapping and existing Mac behavior, Space or Escape restores either typed key. Control bracket restores backslash from the type picker, but dismisses the route picker and leaves at-sign."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 20
    wrappingWidth: 220
---
flowchart TD
  subgraph ROUTE["Proposed dot-to-route mapping · existing Mac behavior"]
    direction LR
    R["`**Empty route picker**<br/>@ from dot`"]
    D["`**Dot restored**<br/>Literal .`"]
    G["`**Ctrl-[ gap**<br/>Dismissed; @ remains`"]
    R -->|"Space or Escape"| D
    R -->|"Ctrl-["| G
  end
  subgraph HASH["Proposed backslash-to-type mapping · existing Mac behavior"]
    direction LR
    H["`**Empty type picker**<br/># from backslash`"]
    B["`**Backslash restored**<br/>Literal #92;`"]
    H -->|"Space, Escape,<br/>or Ctrl-["| B
  end
  ROUTE ~~~ HASH
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class R,H focus
  class D,B outcome
  class G risk
  style ROUTE fill:none,stroke:#3B78C2
  style HASH fill:none,stroke:#3B78C2
```
