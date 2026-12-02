# Diagram proposals: `org.md` → `root.md`: the vault root and its Root Card

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/root_card/root_card__final.md
producer: research.7e.image
check: "mmdc 12.0.0 with Puppeteer --no-sandbox and the PDF-mirroring config rendered 1 of 1 Mermaid diagrams"
```

## rollout-dependencies

```yaml
anchor: |-
  one commit, one host, after the train lands everywhere
question: |-
  What must wait, and what can ship independently?
illustrates: |-
  The vault migration waits until the bob-cli train lands everywhere, the Root Card can ship any time, and the Areas re-root needs Bryan's explicit yes.
caption: The command-line release must reach every host before vault migration; plugin delivery is independent, and the Areas re-root requires explicit approval.
review: "718.531x817 px, fit 90.9%; question and visual checks passed; all nodes and edges traced to phases A-D and the section 4 resolution; 0 revisions"
```

```mermaid
---
title: "Proposed rollout: what must wait?"
accTitle: "Root Card rollout dependencies"
accDescr: "The vault migration follows the CLI release on every host. The plugin card may ship independently. The optional Areas re-root requires Bryan's explicit approval and is not required for v1."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 20
    wrappingWidth: 220
---
flowchart LR
  subgraph OPTIONAL["Optional D — v1 does not depend on it"]
    direction TB
    Q{{"`**Bryan approves re-root?**`"}}
    D["`**D · Areas re-root**<br/>Move six area parents`"]
    HOLD["`**Defer Phase D**<br/>Keep current area parents`"]
    Q -.->|"Explicit yes"| D
    Q -.->|"No approval"| HOLD
  end
  subgraph INDEPENDENT["Independent plugin delivery"]
    C["`**C · Root Card**<br/>May ship any time`"]
  end
  subgraph CORE["Core rollout — release before migration"]
    direction LR
    A["`**A · CLI release**<br/>Temporarily accept org or root`"]
    B["`**B · Vault migration**<br/>Rename and rewrite`"]
    A -.->|"Only after release<br/>reaches every host"| B
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class A,B,C focus
  class A,B,C proposed
  class Q decision
  class D,HOLD outcome
  class D,HOLD proposed
  style CORE fill:none,stroke:#3B78C2
  style INDEPENDENT fill:none,stroke:#3B78C2
  style OPTIONAL fill:none,stroke:#C77C02
```
