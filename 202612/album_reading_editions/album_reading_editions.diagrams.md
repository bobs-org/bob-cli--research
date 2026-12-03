# Diagram proposals: Album notes as reference reading editions

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/album_reading_editions/album_reading_editions__final.md
producer: research.7f.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 1 of 1 Mermaid diagrams"
```

## publication-consistency

```yaml
anchor: |-
  from a fresh read set rather than shipping a mixed edition.
question: |-
  When do capture changes or missing PDF destinations prevent publication?
illustrates: |-
  Re-validating membership before publication and comparing PDF destinations against frozen membership make changed members retry from fresh reads and destination mismatches refuse publication.
caption: During capture, changed members trigger fresh reads; destination mismatches refuse publication. Both checks must pass.
review: "446.617x964 px, fit 92.6%; question and visual checks passed; 1 revision; two look rounds; both checks required without asserting their evaluation order; admission and other render errors outside scope"
```

```mermaid
---
title: "Proposed: when can an album edition publish?"
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 24
    wrappingWidth: 260
---
flowchart TD
  READ["`**Frozen read set**<br/>Read each member once`"]
  BUILD["`**Fields + body**<br/>Same frozen bytes`"]
  PDF["`**Rendered PDF**<br/>Record destinations`"]
  CHECK{{"`**Publication checks**<br/>Members + PDF destinations`"}}
  STOP["`**Refuse create**<br/>Report missing stems`"]
  READY["`**Publish edition**<br/>Both checks pass`"]
  READ -.->|"project"| BUILD
  BUILD -.->|"typeset"| PDF
  PDF -.->|"verify"| CHECK
  CHECK -.->|"Any member change:<br/>retry fresh reads"| READ
  CHECK -.->|"Destination mismatch"| STOP
  CHECK -.->|"Unchanged members<br/>and matching destinations"| READY
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class READ,BUILD,PDF,READY focus
  class CHECK decision
  class STOP risk
  class READ,BUILD,PDF,CHECK,STOP,READY proposed
```
