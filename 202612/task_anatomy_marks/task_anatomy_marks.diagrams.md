# Diagram proposals: Task anatomy marks: only note bullets wear the dot

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/task_anatomy_marks/task_anatomy_marks__final.md
producer: research.71.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 1 of 1 Mermaid diagrams; Puppeteer --no-sandbox; negative parser check passed"
```

## classifier-scoop-failures

```yaml
anchor: |-
  A direct link-only `- [[mail/…]]` wire bullet classifies as `Authored`, and
question: |-
  Why must REOPEN LOG and Gmail wire classification be fixed before the new marks?
illustrates: |-
  REOPEN LOG and a direct link-only Gmail wire bullet share the Authored scoop gap, while the proposed registry fix and scoop guard keep managed history out of Notes and preserve direct-child thread watch.
caption: On tasks with requirements, classification fixes prevent Notes from swallowing managed history or the direct Gmail wire that keeps thread watch connected.
review: "618x1000 px, fit 89.3%; question, source trace, labels, arrowheads, branching, and visual checks passed; 1 revision; unique 11-word body-list anchor"
```

```mermaid
---
title: "Why must the task classifier be fixed first?"
accTitle: "Two classifier gaps and their proposed fixes"
accDescr: "On tasks with requirements, REOPEN LOG and Gmail wire bullets are classified as authored and scooped into Notes. Explicit log recognition and a wire scoop guard would prevent that shared failure; the wire must remain a direct child for Gmail watch."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 20
    wrappingWidth: 220
---
flowchart TD
  subgraph TODAY["Today: on tasks with requirements"]
    direction TB
    LOG0["`**REOPEN LOG**<br/>Managed history header`"]
    WIRE0["`**Gmail wire**<br/>Direct link-only bullet`"]
    NOTES["`**Authored fallback**<br/>Tidy scoops either into Notes`"]
    HISTORY0["`**Managed history misplaced**<br/>Filed as a note`"]
    WATCH0["`**Thread watch disconnected**<br/>Wire no longer direct`"]
    LOG0 -->|classified as authored| NOTES
    WIRE0 -->|classified as authored| NOTES
    NOTES -->|log case| HISTORY0
    NOTES -->|wire case| WATCH0
  end
  subgraph FIX["Proposed: recognize and protect each kind"]
    direction TB
    LOG1["`**REOPEN LOG**<br/>Managed history header`"]
    WIRE1["`**Gmail wire**<br/>Direct link-only bullet`"]
    HISTORY1["`**Managed log recognized**<br/>Kept outside Notes`"]
    WATCH1["`**Thread watch preserved**<br/>Wire stays direct`"]
    LOG1 -.->|explicit log registry| HISTORY1
    WIRE1 -.->|wire scoop guard| WATCH1
  end
  HISTORY0 ~~~ LOG1
  WATCH0 ~~~ WIRE1
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class LOG0,WIRE0,LOG1,WIRE1 focus
  class NOTES,HISTORY0,WATCH0 risk
  class HISTORY1,WATCH1 outcome
  class LOG1,WIRE1,HISTORY1,WATCH1 proposed
  style TODAY fill:none,stroke:#C0392B
  style FIX fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```
