# Diagram proposals: Tags on the Task Card: the `%o` catalog gets its existing-task surface

Each proposal restates the lead report. The swarm linker decides which figures to publish and where to place them.

```yaml
source: research:202612/task_card_tags/task_card_tags__final.md
producer: research.6z.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 5 of 5 Mermaid diagrams"
```

## hide-and-review

```yaml
anchor: |-
  from the `]s` landing advances once **only** when the committed write demonstrably
question: |-
  When would adding #hide advance the review walk?
illustrates: |-
  The proposed picker checks who controls `#hide` and warns before Enter when saving it would move the review walk on.
caption: "In the proposal, the walk advances once only when adding `#hide` removes the current task from today’s review."
review: "730.292x960 px, fit 89.4%. Reader question and visual checks passed after 1 revision."
```

```mermaid
---
title: "When would adding #hide advance the review walk?"
accTitle: "When would adding #hide advance the review walk?"
accDescr: "The proposal blocks additions controlled by project sync. Only a saved change that removes the current review task moves the walk forward. Either a failed change or editing elsewhere leaves the walk in place."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 260
---
flowchart TD
  TASK{{"`**Which open task?**`"}}
  LOCK["`**Locked**<br/>Sync controls #hide`"]
  STRIP["`**Removal only**<br/>Sync strips #hide`"]
  HERE{{"`**Current review row?**`"}}
  SHOW["`**Before Enter**<br/>Show ‘walk moves on’`"]
  GONE{{"`**Did saving remove**<br/>**it from review?**`"}}
  STAY["`**Stay put**<br/>Either “No”`"]
  MOVE["`**Advance once**<br/>Continue the walk`"]
  TASK -.->|"Project row (^prj)"| LOCK
  TASK -.->|"Other eligible task"| HERE
  TASK -.->|"Ordinary task in<br/>a dated project"| STRIP
  HERE -.->|"Yes"| SHOW
  HERE -.->|"No"| STAY
  SHOW -.->|"Apply"| GONE
  GONE -.->|"Yes"| MOVE
  GONE -.->|"No"| STAY
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class TASK,HERE,GONE decision
  class LOCK,STRIP,STAY muted
  class SHOW,MOVE outcome
  class TASK,HERE,GONE,LOCK,STRIP,STAY,SHOW,MOVE proposed
```

## catalog-fallback

```yaml
anchor: |-
  with no snapshot at all the stage falls back to the five
question: |-
  Which tags would the card offer to add?
illustrates: |-
  The proposed card honors either a fresh or saved catalog, even an empty one, and offers five built-ins only when neither is available.
caption: "The proposed picker honors empty catalogs and offers five built-ins only when both live and saved catalogs are unavailable."
review: "601.763x736 px, fit 100.0%. Reader question and visual checks passed after 0 revisions."
```

```mermaid
---
title: "Which tags would the card offer to add?"
accTitle: "Which tags would the card offer to add?"
accDescr: "The proposed picker honors a valid empty catalog, including a saved one. Only a missing catalog with no saved snapshot triggers the five built-in tags."
config:
  flowchart:
    rankSpacing: 23
    nodeSpacing: 22
    wrappingWidth: 260
---
flowchart TD
  LIVE{{"`**Desktop catalog available?**`"}}
  CACHE{{"`**Saved catalog available?**`"}}
  LIST{{"`**Any listed tags?**`"}}
  BUILT["`**Five built-ins**<br/>Show fallback notice`"]
  EMPTY["`**No additions**<br/>Honor the empty list`"]
  OFFER["`**Offer listed tags**<br/>Keep catalog order`"]
  LIVE -.->|"Yes, use Bob’s result"| LIST
  LIVE -.->|"No, including mobile"| CACHE
  CACHE -.->|"Yes, use saved result"| LIST
  CACHE -.->|"No"| BUILT
  LIST -.->|"Yes"| OFFER
  LIST -.->|"No"| EMPTY
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class LIVE,CACHE,LIST decision
  class BUILT focus
  class OFFER,EMPTY outcome
  class LIVE,CACHE,LIST,BUILT,OFFER,EMPTY proposed
```

## inbox-edit-outcomes

```yaml
anchor: |-
  a saved edit is disclosed if a subsequent route fails.
question: |-
  What survives an interrupted inbox tag edit?
illustrates: |-
  The proposed inbox flow restores the draft on cancellation, refuses a stale write and discloses a saved edit if routing later fails.
caption: "The proposed card restores the draft on cancellation and reports any saved tag edit if routing later fails."
review: "721.998x538 px, fit 90.4%. Reader question and visual checks passed after 0 revisions."
```

```mermaid
---
title: "What survives an interrupted inbox tag edit?"
accTitle: "What survives an interrupted inbox tag edit?"
accDescr: "In the proposal, canceling routing restores the draft, a stale line blocks the write, and a later routing failure leaves the saved edit in place."
config:
  flowchart:
    rankSpacing: 23
    nodeSpacing: 22
    wrappingWidth: 260
---
flowchart TD
  SAVED{{"`**Tag edit already saved?**`"}}
  WHY{{"`**What stopped the save?**`"}}
  CANCEL["`**Restore the draft**<br/>Leave the task unchanged`"]
  STALE["`**Refuse the write**<br/>Show stale line notice`"]
  KEPT["`**Keep the edit**<br/>Report that tags were saved`"]
  SAVED -.->|"No"| WHY
  SAVED -.->|"Yes, routing then failed"| KEPT
  WHY -.->|"Routing canceled"| CANCEL
  WHY -.->|"Task line changed"| STALE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef proposed stroke-dasharray:5 3
  class SAVED,WHY decision
  class STALE risk
  class CANCEL,KEPT focus
  class SAVED,WHY,STALE,CANCEL,KEPT proposed
```

## tag-text

```yaml
anchor: |-
  appear in a read-only "also on this line" strip so the card never
question: |-
  How would the card treat text that looks like a tag?
illustrates: |-
  The proposed picker distinguishes protected text, Bob-owned tags, foreign tags and catalog tags already on the line, including unlisted ones.
caption: "The proposed card leaves protected text intact and lets users remove even unlisted catalog tags when writer rules allow."
review: "650.085x760 px, fit 100.0%. Reader question and visual checks passed after 1 revision."
```

```mermaid
---
title: "How would the card treat text that looks like a tag?"
accTitle: "How would the card treat text that looks like a tag?"
accDescr: "In the proposal, link labels, code and fields protect tag lookalikes. Bob-owned tags have no row, foreign tags are read-only, and a catalog tag on the line can still be removed when unlisted, subject to writer rules."
config:
  flowchart:
    rankSpacing: 15
    nodeSpacing: 14
    wrappingWidth: 260
---
flowchart TD
  SPAN{{"`**Inside a link,**<br/>**code or field?**`"}}
  KEEP["`**Protected text**<br/>Leave intact`"]
  KIND{{"`**Which kind of tag?**`"}}
  OWN["`**No row**<br/>#task`"]
  FOREIGN["`**Read-only strip**<br/>#gtd`"]
  LIST{{"`**Listed by Bob?**`"}}
  TOGGLE["`**Toggle row**<br/>If allowed`"]
  REMOVE["`**Removal row**<br/>If allowed`"]
  SPAN -.->|"Yes"| KEEP
  SPAN -.->|"No"| KIND
  KIND -.->|"Bob-owned"| OWN
  KIND -.->|"Catalog tag"| LIST
  KIND -.->|"Foreign"| FOREIGN
  LIST -.->|"Yes"| TOGGLE
  LIST -.->|"No, but present"| REMOVE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef proposed stroke-dasharray:5 3
  class SPAN,KIND,LIST decision
  class KEEP,OWN,FOREIGN muted
  class TOGGLE,REMOVE focus
  class SPAN,KIND,LIST,KEEP,OWN,FOREIGN,TOGGLE,REMOVE proposed
```

## clock-swap

```yaml
anchor: |-
  re-pressing a swapped-in row clears the group, it does not resurrect
question: |-
  What if you select #on twice while replacing #off?
illustrates: |-
  The proposed Tags picker shows how selecting `#on` again clears the draft’s clock group while Back preserves the original `#off`.
caption: "In the proposed picker, selecting `#on` twice and pressing Enter clears the clock tag, while Back keeps `#off`."
review: "558.908x670 px, fit 100.0%. Reader question and visual checks passed after 0 revisions."
```

```mermaid
---
title: "What if you select #on twice while replacing #off?"
accTitle: "What if you select #on twice while replacing #off?"
accDescr: "In the proposal the first selection stages #on, the second clears the clock group. Enter saves the draft at either point. Back discards either draft and preserves the original #off."
config:
  flowchart:
    rankSpacing: 23
    nodeSpacing: 22
    wrappingWidth: 260
---
flowchart TD
  ORIGINAL["`**Original task**<br/>Explicit #off`"]
  SWAP["`**First draft**<br/>#on replaces #off`"]
  CLEAR["`**Second draft**<br/>No explicit clock tag`"]
  ON["`**Save #on**<br/>Replace #off`"]
  NONE["`**Remove #off**<br/>Save no clock tag`"]
  BACK["`**Keep #off**<br/>Discard either draft`"]
  ORIGINAL -.->|"Select #on"| SWAP
  SWAP -.->|"Enter"| ON
  SWAP -.->|"Select #on again"| CLEAR
  SWAP -.->|"Back"| BACK
  CLEAR -.->|"Enter"| NONE
  CLEAR -.->|"Back"| BACK
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class SWAP,CLEAR focus
  class ORIGINAL,BACK muted
  class ON,NONE outcome
  class SWAP,CLEAR,ORIGINAL,BACK,ON,NONE proposed
```
