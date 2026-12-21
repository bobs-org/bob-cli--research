# Diagram proposals: Quotes becomes a root album, and `mind` becomes an area

These proposals are for the swarm linker. Each figure restates the lead report.

```yaml
source: research:202612/quotes_album_and_mind_area/quotes_album_and_mind_area__final.md
producer: research.9x.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## theme-and-area

```yaml
anchor: |-
  the root-album default walks by `area` in outline order
question: |-
  How does one quote support both reading by theme and walking by area?
illustrates: |-
  The theme groups the full-text index and selects a chapter, while the independently
  chosen area groups the default walk and places the quote on its Area Card.
caption: "Choose a theme for reading and an area for finding the quote where you would use it."
review: "744×518 px, fit 87.7%. Both choices lead to distinct views. Labels and arrowheads are clear after 1 revision."
```

```mermaid
---
title: "How would readers browse the proposed Quotes album?"
accTitle: "Proposed theme and area navigation"
accDescr: "Choose both fields independently. Theme groups the index and reading chapters. Area determines the default walk and the matching Area Card row."
config:
  flowchart:
    rankSpacing: 28
    nodeSpacing: 16
---
flowchart TB
  REC["`**Quote record**<br/>Exact words`"]
  THEME["`**Theme**<br/>Four choices`"]
  AREA["`**Area**<br/>Chosen by hand`"]
  IDX["`**Album index**<br/>Full quote text`"]
  CHAP["`**Chapter**<br/>Quote callout`"]
  WALK["`**Default walk**<br/>Outline order`"]
  CARD["`**Area Card**<br/>Album slice`"]
  REC -.->|choose by content| THEME
  REC -.->|choose by use| AREA
  THEME -.->|groups| IDX
  THEME -.->|selects| CHAP
  AREA -.->|groups| WALK
  AREA -.->|selects| CARD
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class REC,THEME,AREA focus
  class REC,THEME,AREA proposed
  class IDX,CHAP,WALK,CARD outcome
  class IDX,CHAP,WALK,CARD proposed
```

## mind-link-targets

```yaml
anchor: |-
  Move the three zorg body bullets into a `legacy_mind` notebook
question: |-
  Which links need to change when the old bullets move out of `mind.md`?
illustrates: |-
  Both kinds of links reach `mind.md` today, but only the two Pareto links would
  follow the bullet into the `legacy_mind` notebook.
caption: "Keep note links pointed at `mind.md` and retarget the two Pareto links to the moved bullet in `legacy_mind`."
review: "834×421 px, fit 78.3%. Both targets are clear. Today and proposed read left to right with matching columns after 1 revision."
```

```mermaid
---
title: "Which links change if mind becomes an area?"
accTitle: "Link targets before and after the proposed move"
accDescr: "Both link types currently point into mind.md. Only the two Pareto links would follow the old bullets into the legacy_mind notebook."
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 12
---
flowchart TB
  subgraph PLAN["Proposed"]
    direction TB
    NN["`**Note links**<br/>Keep target`"]
    BB["`**Pareto links**<br/>Retarget both`"]
    MM["`**mind.md**<br/>Top-level area`"]
    LL["`**legacy_mind**<br/>Three old bullets`"]
    NN -.->|open note| MM
    BB -.->|open bullet| LL
  end
  subgraph TODAY["Today"]
    direction TB
    B["`**Pareto links**<br/>Two references`"]
    N["`**Note links**<br/>About 28`"]
    M["`**mind.md**<br/>Role with three bullets`"]
    B -->|open bullet| M
    N -->|open note| M
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class N,B,M focus
  class NN,BB,MM,LL outcome
  class NN,BB,MM,LL proposed
  style TODAY fill:none,stroke:#3B78C2
  style PLAN fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

## quote-migration-rollback

```yaml
anchor: |-
  Bulk capture is one transaction — a failure anywhere
question: |-
  What happens if bulk capture fails or the published migration needs a rollback?
illustrates: |-
  Bulk capture writes all records together, tricky commentary follows in separate
  updates, and rollback after publication requires saving any new records first.
caption: "A failed batch writes nothing, while rolling back a published migration requires saving any new records first."
review: "420.664×868 px, fit 100.0%. Failure and rollback paths are distinct. Branch labels and arrows are clear after 1 revision."
```

```mermaid
---
title: "What if the proposed quote migration fails?"
accTitle: "Bulk capture failure and rollback after publication"
accDescr: "A failed bulk capture writes nothing. Tricky commentary is added separately after creation. If a published migration needs rollback, save any new records first."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 24
    wrappingWidth: 260
---
flowchart TD
  CAP{{"`**Did bulk capture succeed?**`"}}
  FAIL["`**Batch failed**<br/>Nothing written`"]
  SAVE["`**Records created**<br/>One transaction`"]
  NOTE["`**Tricky commentary**<br/>Separate note updates`"]
  PUB["`**Publish**<br/>One reviewed change`"]
  KEEP["`**Save new records first**<br/>Revert only the migration`"]
  CAP -.->|No| FAIL
  CAP -.->|Yes| SAVE
  SAVE -.->|after creation| NOTE
  NOTE -.->|after checks| PUB
  PUB -.->|if rollback is needed| KEEP
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef proposed stroke-dasharray:5 3
  class CAP decision
  class CAP proposed
  class FAIL,KEEP risk
  class FAIL,KEEP proposed
  class SAVE,NOTE,PUB focus
  class SAVE,NOTE,PUB proposed
```
