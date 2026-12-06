# Diagram proposals: SASE blog zettel: consolidated anchor/fold triage critique

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/sase_blog_zettel_anchor_fold_triage/sase_blog_zettel_anchor_fold_triage__final.md
producer: research.87.image
check: "mmdc 12.0.0 with the PDF-mirroring config and Puppeteer --no-sandbox rendered 1 of 1 Mermaid diagrams; invalid-source control exited nonzero"
```

## evidence-timing

```yaml
anchor: |-
  only claims whose truth determines the argument
question: |-
  What must be resolved before dictating a beat?
illustrates: |-
  Claim-changing pre-blog tasks and claims whose truth determines the argument block dictation of their affected beats, while other gaps can travel as [VERIFY] markers to pre-publish verification.
caption: "Either argument-critical uncertainty or a claim-changing task blocks its affected beat; other gaps can reach pre-publication checks as [VERIFY] markers."
review: "612.46x764 px, fit 100%; reader question, labels, arrows, source trace and PNG visual checks passed; 0 revisions; unique seven-word body anchor"
```

```mermaid
---
title: "What must be resolved before dictating a beat?"
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 20
    wrappingWidth: 220
---
flowchart TD
  Q{{"`**Does truth determine the argument?**`"}}
  TASKS["`**Claim-changing tasks**<br/>Jobs, evals, security audit`"]
  FIX["`**Resolve the claim**<br/>Before its affected beat`"]
  DRAFT["`**Dictate the beat**<br/>Mark remaining gaps [VERIFY]`"]
  CHECK["`**Pre-publication checks**<br/>Recheck counts and quoted evidence`"]
  Q -->|Yes| FIX
  TASKS -->|Only their affected beats| FIX
  Q -->|No| DRAFT
  FIX -->|Once settled| DRAFT
  DRAFT -->|Before publication| CHECK
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class Q,TASKS decision
  class FIX,DRAFT focus
  class CHECK outcome
```
