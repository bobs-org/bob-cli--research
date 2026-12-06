# Diagram proposals: Specifying subtracks in the property card editor

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/subtrack_outline_editing/subtrack_outline_editing__final.md
producer: research.85.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 1 of 1 Mermaid diagrams; broken-source negative check passed"
```

## proposed-parent-picker

```yaml
anchor: |-
  Enter picks the highlight and keeps you in
question: |-
  How does the proposed Parent picker return a selected parent to the draft?
illustrates: |-
  The rebuilt Parent picker preserves the caret while filtering and returns the chosen parent to the stage with the preview painted.
caption: "The proposed picker returns selections to the draft with a preview; digit codes work only with an empty filter."
review: "595.701x772.406 px, fit 100%; question, source, anchor, and visual checks passed; 1 visual revision; 1 batch check round"
```

```mermaid
---
title: "Proposed Parent picker: keep the draft alive"
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 190
---
flowchart TD
  subgraph STAGE["Choice stage · proposed"]
    DRAFT["`**Parent row**<br/>Destination and landing slot`"]
    PREVIEW["`**Updated draft**<br/>Parent and preview painted`"]
  end
  subgraph PICKER["Parent picker · proposed"]
    FILTER["`**Live filter**<br/>Caret stays put`"]
    LIST["`**Candidate highlight**<br/>↑ / ↓ or Ctrl+N/P`"]
    FILTER -.->|"filter labels, keys,<br/>ancestor crumbs"| LIST
  end
  DRAFT -.->|"p / Change… opens"| FILTER
  LIST -.->|"Enter picks; digit picks<br/>only with empty filter"| PREVIEW
  FILTER -.->|"Esc closes picker"| DRAFT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class DRAFT,FILTER,LIST focus
  class PREVIEW outcome
  class DRAFT,FILTER,LIST,PREVIEW proposed
  style STAGE fill:none,stroke:#3B78C2
  style PICKER fill:none,stroke:#3B78C2
```
