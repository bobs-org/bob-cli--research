# Diagram proposals: Cabinet open thresholds by cardinality, plus a child-Prose cabinet

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202611/cabinet_thresholds_and_prose_children/cabinet_thresholds_and_prose_children__final.md
producer: research.6r.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams; Puppeteer --no-sandbox; malformed-diagram rejection verified"
```

## session-stability

```yaml
anchor: |-
  constants; with counts it becomes the design's main hazard: a capture adds the sixth
question: |-
  What happens when capture adds a sixth notebook during reading?
illustrates: |-
  A capture adding the sixth notebook leaves the proposed latched cabinet open this session, while re-evaluating on every paint would slam it shut.
caption: "With open_up_to: 5 and unchanged config, the proposed automatic default survives a sixth notebook; the next session starts closed."
review: "558.141×505 px, fit 100%; question, source-trace, and visual checks passed; 0 revisions"
```

```mermaid
---
title: "What if a sixth notebook arrives mid-read?"
accDescr: "Comparison of the rejected count-rule extension without a latch and the proposed session latch. The latter keeps an open cabinet stable until the next session."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 28
    wrappingWidth: 210
---
flowchart TB
  subgraph NO_LATCH["Count rule without latch (rejected)"]
    direction TB
    A["`**Five notebooks**<br/>Starts open`"]
    B["`**Six notebooks**<br/>Would snap closed`"]
    A -.->|"capture and repaint"| B
  end
  subgraph LATCH["Proposed session latch"]
    direction TB
    C["`**Five notebooks**<br/>Starts open`"]
    D["`**Six notebooks**<br/>Stays open`"]
    E["`**Six notebooks**<br/>Starts closed`"]
    C -.->|"capture and repaint"| D
    D -.->|"next session"| E
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class A,C focus
  class B risk
  class D,E outcome
  class C,D,E proposed
  style NO_LATCH fill:none,stroke:#C0392B
  style LATCH fill:none,stroke:#2E7D4F
```

## prose-readiness

```yaml
anchor: |-
  `navGroupsTreeTablesFresh()` is false, call `navGroupsTreeScheduleWarm()` and return
question: |-
  When does the proposed Prose cabinet appear, and when is its body built?
illustrates: |-
  The proposed cache-only provider keeps the cabinet absent while cold or empty, then uses one direct-child snapshot for the count and lazy body.
caption: "A cold or empty index yields no Prose cabinet; a nonempty direct-child snapshot supplies its header and lazy body."
review: "651.924×762 px, fit 100%; question, source-trace, and visual checks passed; 0 revisions"
```

```mermaid
---
title: "When does the proposed Prose cabinet appear?"
accDescr: "A cold index schedules warming without a cabinet. A fresh empty ring also yields no cabinet. A nonempty direct-child snapshot supplies the header and, lazily, the body."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 18
    wrappingWidth: 220
---
flowchart TD
  FRESH{{"`**Tree index fresh?**`"}}
  WARM["`**Schedule warming**<br/>Cabinet absent`"]
  CHILDREN{{"`**Prose children present?**`"}}
  EMPTY["`**Empty ring**<br/>Cabinet absent`"]
  HEADER["`**Child snapshot**<br/>Header count and summary`"]
  BODY["`**Lazy body**<br/>Same snapshot's rows`"]
  FRESH -.->|"No"| WARM
  FRESH -.->|"Yes: read direct-child ring"| CHILDREN
  CHILDREN -.->|"No"| EMPTY
  CHILDREN -.->|"Yes"| HEADER
  HEADER -.->|"when body is opened"| BODY
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class FRESH,CHILDREN decision
  class WARM,EMPTY focus
  class HEADER,BODY outcome
  class FRESH,CHILDREN,WARM,EMPTY,HEADER,BODY proposed
```

## outline-router

```yaml
anchor: |-
  returns `false`. The fold-registration branch is gated on `role === "config"` and
question: |-
  Why does Outline's semantic toggle fail today?
illustrates: |-
  Outline is content-role with no provider, so the semantic router returns false while the delegated-fold branch is gated on config-role kinds.
caption: "Outline has a delegated fold but a content role; the semantic router demands a provider it does not have."
review: "551.594×692 px, fit 100%; question, source-trace, and visual checks passed; 0 revisions"
```

```mermaid
---
title: "Why does Outline's semantic toggle fail today?"
accDescr: "Outline has a content role and a delegated fold. The semantic router requires a provider for content kinds, but Outline has none. The delegated-fold branch is gated on config role."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 24
    wrappingWidth: 230
---
flowchart TD
  OUTLINE["`**Outline toggle**<br/>Content role, delegated fold`"]
  ROLE{{"`**Cabinet role?**`"}}
  PROVIDER["`**Content branch**<br/>Registered provider required`"]
  DELEGATED["`**Delegated-fold branch**<br/>Not reached by Outline`"]
  FAIL["`**Returns false**<br/>Outline does not toggle`"]
  OUTLINE -->|"semantic routing"| ROLE
  ROLE -->|"Content: Outline"| PROVIDER
  ROLE -->|"Config kinds only"| DELEGATED
  PROVIDER -->|"Outline has no provider"| FAIL
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class OUTLINE,PROVIDER,DELEGATED focus
  class ROLE decision
  class FAIL risk
```
