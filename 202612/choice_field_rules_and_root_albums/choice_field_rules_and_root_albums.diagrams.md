# Diagram proposals: Choice-Field Rules and Root Albums — Consolidated Design & Architecture Report

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/choice_field_rules_and_root_albums/choice_field_rules_and_root_albums__final.md
producer: research.9r.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## missing-role

```yaml
anchor: |-
  `capture-complete -n` immediately closes the `prose_role_required` blind spot
question: |-
  When does capture catch a missing role?
illustrates: |-
  The proposed picker asks for Role as soon as a writer chooses “To write”, while the current picker offers no suggestion before the dry run fails.
caption: "Choosing “To write” would prompt for Role during capture, and choosing Fold would prompt for Placement if it’s missing."
review: "474.438×649 px, fit 100.0%. Question and visual checks passed. Side-by-side paths show when the prompt appears. Labels and arrows are clear. 1 revision."
```

```mermaid
---
title: "When does capture catch a missing role?"
accTitle: "When does capture catch a missing role?"
accDescr: "A To write draft gets no role prompt today and fails a dry run. The proposed picker prompts for Role and, for Fold, for missing Placement."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 22
    wrappingWidth: 250
---
flowchart TB
  subgraph NEXT["Proposed"]
    direction TB
    D2["`**To write**<br/>Role missing`"]
    P2["`**Field planner**<br/>Role required`"]
    C2["`**Picker**<br/>Choose a role`"]
    F2["`**Placement**<br/>Prompt if empty`"]
    D2 -.->|Evaluate choice| P2
    P2 -.->|Ask for next field| C2
    C2 -.->|Choose Fold| F2
  end
  subgraph NOW["Today"]
    direction TB
    D1["`**To write**<br/>Role missing`"]
    P1["`**Parser**<br/>Nothing missing`"]
    C1["`**Picker**<br/>No suggestions`"]
    F1["`**Dry run fails**<br/>Role required`"]
    D1 -->|Parse draft| P1
    P1 -->|Ask for next field| C1
    C1 -.->|Try dry run| F1
  end
  style NOW fill:none,stroke:#3B78C2,stroke-width:1.5px
  style NEXT fill:none,stroke:#2E7D4F,stroke-width:1.5px,stroke-dasharray:5 3
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class D1,P1,C1,D2 focus
  class F1 risk
  class P2,C2,F2 outcome
  class D2,P2,C2,F2 proposed
```

## locked-area

```yaml
anchor: |-
  pressing `Enter` on that row jumps focus to `Topic`
question: |-
  How can I change a locked Area?
illustrates: |-
  The proposed Record Card routes either Enter on a locked Area or a refused direct edit to Topic, where one change can update both fields.
caption: "On the proposed Record Card, changing Topic updates its locked Area in the same save, and one Undo restores both."
review: "387.031×846 px, fit 100.0%. Question and visual checks passed. Both routes to Topic and the paired Undo are legible. 0 revisions."
```

```mermaid
---
title: "How can I change a locked Area?"
accTitle: "How can I change a locked Area?"
accDescr: "Either pressing Enter on the locked Area or a refused direct edit leads to Topic. Changing Topic alone updates both fields in one undoable write."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 24
    wrappingWidth: 280
---
flowchart TD
  ROW["`**Proposed Record Card**<br/>Area locked by Topic`"]
  BLOCK["`**Edit refused**<br/>Area stays locked`"]
  SOURCE["`**Topic**<br/>Edit the controlling choice`"]
  SAVE["`**One save**<br/>Topic and Area change together`"]
  REVERT["`**One Undo**<br/>Both prior values return`"]
  ROW -.->|Edit or clear Area| BLOCK
  ROW -.->|Press Enter on Area| SOURCE
  BLOCK -.->|Focus returns to Topic| SOURCE
  SOURCE -.->|Change Topic only| SAVE
  SAVE -.->|Press u| REVERT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class ROW,SOURCE focus
  class BLOCK risk
  class SAVE,REVERT outcome
  class ROW,BLOCK,SOURCE,SAVE,REVERT proposed
```

## area-row

```yaml
anchor: |-
  cold reports omit slice rows rather than painting fake zeros
question: |-
  When does a root album appear on an Area Card?
illustrates: |-
  The proposed Area Card shows a root album only for confirmed direct matches and offers separate links to the album and its first local record.
caption: "The proposed card hides the shared row if the report is unavailable or the area has no direct matches."
review: "556.408×738 px, fit 100.0%. Question and visual checks passed. Both omission paths and both click destinations are clear. 1 revision."
```

```mermaid
---
title: "When does a root album appear on an Area Card?"
accTitle: "When does a root album appear on an Area Card?"
accDescr: "Either an unavailable report or no matching records hides the row. Otherwise the title opens the album and the count or lead chip opens the first local record."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 28
    wrappingWidth: 250
---
flowchart TD
  REPORT{{"`**Album report available?**`"}}
  MATCH{{"`**Any direct area matches?**`"}}
  OMIT["`**Omit shared row**<br/>No zero count`"]
  ROW["`**Proposed ROOT row**<br/>Local count and total`"]
  ALBUM["`**Album note**<br/>Entire collection`"]
  RECORD["`**First local record**<br/>In walk order`"]
  REPORT -.->|No| OMIT
  REPORT -.->|Yes| MATCH
  MATCH -.->|No| OMIT
  MATCH -.->|Yes, even without owned albums| ROW
  ROW -.->|Click title| ALBUM
  ROW -.->|Click count or chip| RECORD
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class REPORT,MATCH decision
  class OMIT muted
  class ROW,ALBUM,RECORD outcome
  class REPORT,MATCH,OMIT,ROW,ALBUM,RECORD proposed
```
