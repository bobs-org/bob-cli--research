# Diagram proposals: Adding Snipstop snippets from the capture panel — consolidated research

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/capture_panel_snippet_authoring/capture_panel_snippet_authoring__final.md
producer: research.bob-cli-13n.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## partial-save-recovery

```yaml
anchor: |-
  if the source already holds the identical trigger+body
question: |-
  How would Snipstop recover from a failed apply?
illustrates: |-
  The proposed save checks for chezmoi before writing and lets an identical retry resume at the apply step before Capture verifies the refreshed catalog.
caption: "An identical retry would resume the failed apply without treating the saved trigger and text as a duplicate."
review: "678.894×1006 px, fit 88.7%. Question and visual checks passed after 1 revision. The retry returns to Apply and the receipt follows verification."
```

```mermaid
---
title: "How would Snipstop recover from a failed apply?"
accTitle: "Proposed local save and retry"
accDescr: "A missing chezmoi prevents a write. If applying fails after a write, retrying the same trigger and text completes the apply. Capture verifies the refreshed entry before reporting success."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 22
    wrappingWidth: 235
---
flowchart TD
  FIND{{"`**Found chezmoi?**`"}}
  STOP["`**Stop**<br/>Write nothing`"]
  WRITE["`**New snippet**<br/>Write the source file`"]
  APPLY["`**Apply**<br/>Only snippets.yml`"]
  PART["`**Partial save**<br/>Source saved, apply failed`"]
  RELOAD["`**Capture**<br/>Refresh the catalog`"]
  CHECK{{"`**Entry and revision match?**`"}}
  OLD["`**Verification failed**<br/>Keep last good catalog`"]
  LIVE["`**Verified**<br/>Show the saved receipt`"]
  FIND -.->|No| STOP
  FIND -.->|Yes| WRITE
  WRITE -.-> APPLY
  APPLY -.->|Failed| PART
  PART -.->|"Retry identical<br/>trigger and text"| APPLY
  APPLY -.->|Applied| RELOAD
  RELOAD -.-> CHECK
  CHECK -.->|No| OLD
  CHECK -.->|Yes| LIVE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class FIND,CHECK decision
  class STOP,PART,OLD risk
  class LIVE outcome
  class FIND,STOP,WRITE,APPLY,PART,RELOAD,CHECK,OLD,LIVE proposed
```

## snippet-card-return

```yaml
anchor: |-
  The card closes back to its origin with a one-line receipt
question: |-
  Where would the snippet card return you?
illustrates: |-
  The proposed card focuses Trigger for a selected phrase and Text for a picker query, then returns to the original surface on save or cancellation.
caption: "Both routes preserve the draft on save, and only a later Return in the picker inserts the snippet at the saved caret."
review: "657.141×771 px, fit 99.3%. Question and visual checks passed after 1 revision. Both routes, Escape paths and the separate insertion gesture are legible."
```

```mermaid
---
title: "Where would the snippet card return you?"
accTitle: "Proposed editor and picker routes"
accDescr: "The editor supplies the selected text and focuses Trigger. The picker supplies the trigger and focuses Text. Escape restores either origin. A picker save selects the new row, and only a later Return inserts it."
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 14
    wrappingWidth: 185
---
flowchart TD
  subgraph EDITOR["From the editor"]
    E["`**Selected phrase**<br/>Press Ctrl+G,<br/>then T`"]
    ET["`**Trigger focused**<br/>Selection fills Text`"]
    E -.->|Open card| ET
  end
  subgraph PICKER["From the insert picker"]
    P["`**New snippet row**<br/>Valid trigger,<br/>no matches`"]
    PT["`**Text focused**<br/>Query fills Trigger`"]
    P -.->|Return opens card| PT
  end
  ES["`**Back in editor**<br/>Draft and selection<br/>unchanged`"]
  CANCEL["`**Restore origin**<br/>Prior selection or<br/>picker query and row`"]
  PS["`**Back in picker**<br/>Query restored,<br/>new row selected`"]
  INSERT["`**Insert snippet**<br/>At the saved caret`"]
  ET -.->|Save| ES
  ET -.->|Esc| CANCEL
  PT -.->|Esc| CANCEL
  PT -.->|Save| PS
  PS -.->|Return| INSERT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class E,P,ET,PT focus
  class ES,PS,INSERT outcome
  class CANCEL muted
  class E,P,ET,PT,ES,PS,INSERT,CANCEL proposed
  style EDITOR fill:none,stroke:#3B78C2
  style PICKER fill:none,stroke:#3B78C2
```

## trigger-conflicts

```yaml
anchor: |-
  compared across canonical triggers **and** generated aliases
question: |-
  How would Capture handle a taken trigger?
illustrates: |-
  The proposed card checks both scopes and distinguishes a generated alias requiring a new trigger from an existing snippet that Command+E can load for editing.
caption: "An alias conflict requires a new trigger, while updating an existing snippet requires Command+E to load its text before Return."
review: "571.938×804 px, fit 100.0%. Question and visual checks passed after 1 revision. Alias and trigger branches are distinct and both Return actions are clear."
```

```mermaid
---
title: "How would Capture handle a taken trigger?"
accTitle: "Proposed handling of two snippet conflicts"
accDescr: "Capture checks both scopes. A generated alias calls for a different trigger. For an existing trigger, Return cannot replace the snippet until Command E loads it for editing."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 18
    wrappingWidth: 210
---
flowchart TD
  BOTH["`**Check both scopes**<br/>Global and SASE`"]
  KIND{{"`**What matched?**`"}}
  ALIAS["`**Fu is an alias for fu**<br/>Pick a new trigger`"]
  TAKEN["`**Existing trigger**<br/>Show its expansion`"]
  BLOCK["`**No overwrite**<br/>Return does nothing`"]
  EDIT["`**Edit snippet**<br/>Load its existing text`"]
  UPDATE["`**Guarded update**<br/>Verify the digest`"]
  BOTH -.-> KIND
  KIND -.->|Generated alias| ALIAS
  KIND -.->|Trigger| TAKEN
  TAKEN -.->|Return| BLOCK
  TAKEN -.->|Command+E| EDIT
  EDIT -.->|Return| UPDATE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class BOTH,TAKEN,EDIT focus
  class KIND,BLOCK decision
  class ALIAS,UPDATE outcome
  class BOTH,KIND,ALIAS,TAKEN,BLOCK,EDIT,UPDATE proposed
```
