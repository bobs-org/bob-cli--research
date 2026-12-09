# Diagram proposals: Books as chaptered projects

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/books_as_chaptered_projects/books_as_chaptered_projects__final.md
producer: research.6c.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 2 of 2 Mermaid diagrams"
```

## overwrite-preserves-progress

```yaml
anchor: |-
  three paths inside the existing transaction:
question: |-
  What does overwrite change before versus after chapter progress?
illustrates: |-
  Overwrite promotes classic books, replaces untouched chapter sets, and preserves every chapter task once progress exists.
caption: Overwrite preserves chapter tasks once progress exists; classic books are promoted, untouched chapter sets can be replaced, and reruns adopt.
review: "792x610 px, fit 82.4%; question, source trace, labels, arrows and visual checks passed; 0 revisions"
```

```mermaid
---
title: "Proposed: how does overwrite preserve book progress?"
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 16
    wrappingWidth: 200
---
flowchart TD
  CLASSIC{{"`**Classic book?**`"}}
  PROGRESS{{"`**Any chapter progress?**`"}}
  PROMOTE["`**Promote reading task**<br/>Keep dates, relations; rewrite links`"]
  CREATE["`**Create chapter tasks**<br/>Re-project reference and catalogs`"]
  KEEP["`**Keep every chapter task**<br/>Refresh chapters.json; warn with diff`"]
  REPLACE["`**Replace chapter set**<br/>Untouched chapters only`"]
  CLASSIC -.->|"Yes"| PROMOTE
  PROMOTE -.->|"Then"| CREATE
  CLASSIC -.->|"No: existing book project"| PROGRESS
  PROGRESS -.->|"Yes"| KEEP
  PROGRESS -.->|"No"| REPLACE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class CLASSIC,PROGRESS decision
  class PROMOTE,CREATE,REPLACE focus
  class KEEP outcome
  class CLASSIC,PROGRESS,PROMOTE,CREATE,KEEP,REPLACE proposed
```

## pdf-outline-fallback

```yaml
anchor: |-
  Confidence requires ≥3 numbered entries at the chosen level.
question: |-
  How does PDF chapter discovery fail safely?
illustrates: |-
  PDF outlines need at least three numbered entries at the chosen level and at most 40 selected chapters; failed discovery keeps an empty project with authored-outline recovery.
caption: Uncertain PDF outlines leave a visible book task; an authored outline can supply the chapter chain.
review: "506.281x740 px, fit 100.0%; question, source trace, labels, arrows and visual checks passed; 1 revision to scope the figure to acceptance and recovery"
```

```mermaid
---
title: "Proposed: how does PDF chapter discovery fail safely?"
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 18
    wrappingWidth: 240
---
flowchart TD
  GATE{{"`**Usable PDF outline?**`"}}
  TASKS["`**Chapter tasks**<br/>Chain in reading order`"]
  EMPTY["`**Empty book project**<br/>Warn; keep book task visible`"]
  AUTHOR["`**Authored chapter file**<br/>-c FILE -f overwrite`"]
  GATE -.->|"Yes: at least 3 numbered<br/>and at most 40 selected"| TASKS
  GATE -.->|"No: missing, junk<br/>or outside limits"| EMPTY
  EMPTY -.->|"Optional recovery"| AUTHOR
  AUTHOR -.->|"Authored outline wins"| TASKS
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class AUTHOR focus
  class GATE,EMPTY decision
  class TASKS outcome
  class GATE,TASKS,EMPTY,AUTHOR proposed
```
