# Diagram proposals: Agent status-recommendation notes on every SASE blog zettel

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/sase_blog_zettel_rec_note_pass/sase_blog_zettel_rec_note_pass__final.md
producer: research.8f.image
check: "mmdc 12.0.0 with Puppeteer --no-sandbox and the PDF-mirroring config rendered 1 of 1 Mermaid diagrams"
```

## resumable-note-writes

```yaml
anchor: |-
  Stop on first error; the marker grep makes
question: |-
  How does the proposed pass avoid duplicate notes and stop safely?
illustrates: |-
  The marker makes reruns resumable: each write rechecks Notes and the marker, skips an identical recommendation, and stops on a conflict or first error.
caption: "In the proposed loop, alternative branches skip identical notes, append new ones, or stop on conflicts and errors; every remaining record is rechecked."
review: "824.469x584 px, fit 79.2%; reader question, labels, arrowheads, crossings, direction, and source trace checked from PNG; 0 revisions; batch passed 1 of 1; broken-input rejection passed"
```

```mermaid
---
title: "How does the proposed pass avoid duplicate notes?"
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 24
    wrappingWidth: 220
---
flowchart TD
  CHECK{{"`**Record still safe?**`"}}
  APPEND["`**Append recommendation**<br/>One record call`"]
  SKIP["`**Skip identical note**`"]
  STOP["`**Stop and report**<br/>Conflict or error`"]
  NEXT["`**Continue the loop**<br/>Remaining records`"]
  CHECK -.->|"Notes unchanged;<br/>marker absent"| APPEND
  CHECK -.->|"Notes unchanged;<br/>marker identical"| SKIP
  CHECK -.->|"Notes changed or<br/>marker differs"| STOP
  APPEND -.->|"Write fails"| STOP
  APPEND -.->|"Write succeeds"| NEXT
  SKIP -.->|"Already applied"| NEXT
  NEXT -.->|"Next record"| CHECK
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class CHECK decision
  class APPEND,SKIP,NEXT focus
  class STOP risk
  class CHECK,APPEND,SKIP,STOP,NEXT proposed
```
