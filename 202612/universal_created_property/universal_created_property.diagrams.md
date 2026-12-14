# Diagram proposals: One `created` property for notes and tasks

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/universal_created_property/universal_created_property__final.md
producer: research.99.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 1 of 1 Mermaid diagrams"
```

## conversion-card-routing

```yaml
anchor: |-
  **Prompts only when ≥2 actions are legal**: a single-cursor authored note under a
question: |-
  When does Ctrl+Shift+T prompt, bypass, or cancel?
illustrates: |-
  The proposed conversion card prompts only for eligible single-cursor notes or open requirements with at least two legal actions, preserves existing bypasses and Enter behavior, and cancels with zero writes.
caption: The proposed card appears only for eligible single-cursor choices; Enter preserves split or carry, and cancellation writes nothing.
review: "840.747×878 px, fit 77.6%; question, source-trace and visual checks passed; 0 visual revisions; 1 syntax correction; batch render and invalid-diagram control passed"
```

```mermaid
---
title: "Proposed Ctrl+Shift+T: prompt or bypass?"
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 16
    wrappingWidth: 180
---
flowchart TD
  ELIG{{"`**Eligible single cursor?**<br/>Note under task / open requirement`"}}
  LEGAL{{"`**Two or more<br/>legal actions?**`"}}
  BYPASS["`**Existing routing**<br/>Direct action, picker or refusal`"]
  DIRECT["`**Single legal action**<br/>Run directly`"]
  CARD["`**Proposed conversion card**<br/>Real planner previews`"]
  TASK["`**Task action**<br/>Note: split; requirement: carry`"]
  TOGGLE["`**Toggle note / requirement**<br/>Existing writer`"]
  CANCEL["`**Cancel**<br/>Zero writes; restore focus`"]
  ELIG -->|No| BYPASS
  ELIG -->|Yes| LEGAL
  LEGAL -->|No| DIRECT
  LEGAL -.->|Yes: proposed| CARD
  CARD -.->|Enter / t| TASK
  CARD -.->|r: requirement / n: note| TOGGLE
  CARD -.->|"Esc / q / Ctrl+["| CANCEL
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class ELIG,LEGAL decision
  class CARD focus
  class CARD proposed
  class BYPASS,DIRECT,TASK,TOGGLE,CANCEL outcome
```
