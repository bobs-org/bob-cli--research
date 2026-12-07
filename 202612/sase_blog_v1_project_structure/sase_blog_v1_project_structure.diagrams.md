# Diagram proposals: Work `^mv-v1-draft-to-prj`? Yes — but seed the tasks before you press the hotkey

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/sase_blog_v1_project_structure/sase_blog_v1_project_structure__final.md
producer: research.8e.image
check: "mmdc 12.0.0 (Puppeteer --no-sandbox) with the PDF-mirroring config rendered 1 of 1 Mermaid diagrams"
```

## fold-host-routing

```yaml
anchor: |-
  a record torn between anchor and fold becomes a fold
question: |-
  How should uncertain folds and missing or cross-section hosts be handled?
illustrates: |-
  Every fold names a host note and moves section if the host lives elsewhere; a fold
  with no natural host becomes later or cut.
caption: Treat anchor-or-fold uncertainty as fold; name its host, move section when needed, and use later or cut when no host fits.
review: "590.699x810 px, fit 100.0%; source trace, question and visual checks passed; 0 revisions"
```

```mermaid
---
title: "Proposed sweep rule: where does a fold go?"
accTitle: "Handling uncertain folds and missing or cross-section hosts"
accDescr: "An uncertain anchor-or-fold record is treated as a fold candidate. If there is no natural host it becomes later or cut. Otherwise name the host note, and move the section if the host is in another section."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 18
    wrappingWidth: 190
---
flowchart TD
  CANDIDATE["`**Fold candidate**<br/>Includes anchor-or-fold uncertainty`"]
  HOST{{"`**Natural host available?**`"}}
  SECTION{{"`**Host in another section?**`"}}
  DROP["`**Later or cut**<br/>No natural host`"]
  FOLD["`**Fold**<br/>Name the host note`"]
  MOVE["`**Fold**<br/>Name host; move section`"]
  CANDIDATE -.->|"check host"| HOST
  HOST -.->|"No"| DROP
  HOST -.->|"Yes"| SECTION
  SECTION -.->|"No"| FOLD
  SECTION -.->|"Yes"| MOVE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class CANDIDATE focus
  class HOST,SECTION decision
  class DROP,FOLD,MOVE outcome
  class CANDIDATE,HOST,SECTION,DROP,FOLD,MOVE proposed
```
