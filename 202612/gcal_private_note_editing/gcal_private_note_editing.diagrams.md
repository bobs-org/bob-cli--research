# Diagram proposals: Edit private event notes from `bob gcal`: consolidated design

These proposals restate the source report. The swarm linker decides which figures to publish and where to place them.

```yaml
source: research:202612/gcal_private_note_editing/gcal_private_note_editing__final.md
producer: research.9v.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## route-warning

```yaml
anchor: |-
  fire only when the note has no `@route` yet
question: |-
  When would Bob suggest changing `love` to `@love`?
illustrates: |-
  The proposed check would distinguish `love` and `love -30 Drive` from ordinary prose like `love you`, then ask or warn according to the output mode.
caption: "For a likely missing `@`, Bob would ask before saving in a terminal and only warn in JSON or outside a terminal."
review: "637.781x896 px, fit 99.6%. Question and visual checks passed. The two prose paths and both output modes are distinct. 1 revision."
```

```mermaid
---
title: "When would Bob suggest @love?"
accTitle: "Proposed route check for private event notes"
accDescr: "A word that does not resolve that day or that starts ordinary prose stays text in either case. With no route in the note, love must resolve for that day and stand alone or precede a directive. Bob would ask in the terminal and only warn in JSON or outside a terminal."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 22
    wrappingWidth: 250
---
flowchart TD
  NOTE["`**Proposed check**<br/>Line starts with love<br/>Note has no @route`"]
  VALID{{"`**Route on that day?**`"}}
  NEXT{{"`**What follows love?**`"}}
  SKIP["`**Keep as prose**<br/>No route suggestion`"]
  MODE{{"`**Which output mode?**`"}}
  ASK["`**Ask before saving**<br/>Save as @love? [Y/n/e]`"]
  WARN["`**Warn only**<br/>Keep the original text`"]
  NOTE -.-> VALID
  VALID -.->|Yes| NEXT
  VALID -.->|No| SKIP
  NEXT -.->|"Prose, as in love you"| SKIP
  NEXT -.->|"Nothing or a directive<br/>like -30 in love -30 Drive"| MODE
  MODE -.->|"Interactive terminal"| ASK
  MODE -.->|"JSON or no terminal"| WARN
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class NOTE,SKIP focus
  class VALID,NEXT,MODE decision
  class ASK,WARN outcome
  class NOTE,VALID,NEXT,SKIP,MODE,ASK,WARN proposed
```

## local-edit-guards

```yaml
anchor: |-
  before an append, reload and compare the winning scope
question: |-
  How would Bob protect a local edit if the journal is unreadable or another writer changes the note?
illustrates: |-
  The proposed local checks would block edits on read errors, skip unchanged drafts and preserve a nonempty draft when the selected scope’s record has changed.
caption: "Before appending a changed, nonempty draft, Bob would recheck the local record and keep the draft if another edit intervened."
review: "723.547x784 px, fit 90.2%. Question and visual checks passed. Read errors, unchanged drafts and conflicts have separate exits. 1 revision."
```

```mermaid
---
title: "How would Bob protect a local note edit?"
accTitle: "Proposed safeguards for a nonempty edit"
accDescr: "A read error blocks editing. An unchanged draft writes nothing. A changed nonempty draft is checked against the current record for its scope, and a conflict preserves the draft."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 20
    wrappingWidth: 250
---
flowchart TD
  READ{{"`**Journal readable?**`"}}
  STOP["`**Block the edit**<br/>Report the read error`"]
  DIFF{{"`**Draft changed?**`"}}
  SAME["`**No write**<br/>Leave note untouched`"]
  MATCH{{"`**Record matches original?**`"}}
  SAVE["`**Can append**<br/>Record still current`"]
  KEEP["`**Keep draft**<br/>Offer fresh context<br/>on reopen`"]
  READ -.->|No| STOP
  READ -.->|"Yes, edit selected scope"| DIFF
  DIFF -.->|No| SAME
  DIFF -.->|"Yes, nonempty draft<br/>Recheck stored record"| MATCH
  MATCH -.->|Yes| SAVE
  MATCH -.->|"No, conflict"| KEEP
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class READ,DIFF,MATCH decision
  class SAME,SAVE focus
  class STOP,KEEP risk
  class READ,STOP,DIFF,SAME,MATCH,SAVE,KEEP proposed
```

## recurring-note-scope

```yaml
anchor: |-
  default to that scope without prompting
question: |-
  When would Bob ask whether to edit one occurrence or the entire series?
illustrates: |-
  The proposed picker would keep the selected occurrence and use an explicit scope or the only scope with a note before asking the user to choose.
caption: "Without `-s`, Bob would ask only when both scopes or neither hold notes, with This event as the default."
review: "630.674x674 px, fit 100.0%. Question and visual checks passed. Both ways to skip the prompt and the default are visible. 1 revision."
```

```mermaid
---
title: "Which note would open for a recurring event?"
accTitle: "Proposed scope selection for one picked occurrence"
accDescr: "Keep the picked occurrence. An explicit scope wins, then a single scope holding a note. If both or neither hold notes Bob would ask with This event as the default."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 22
    wrappingWidth: 250
---
flowchart TD
  PICK["`**Proposed picker**<br/>Keep the chosen occurrence`"]
  FLAG{{"`**Scope specified with -s?**`"}}
  FIXED["`**Use specified scope**<br/>Skip the prompt`"]
  NOTES{{"`**Which scopes have notes?**`"}}
  ONE["`**Use that scope**<br/>Skip the prompt`"]
  ASK["`**Ask which scope**<br/>This event (default)<br/>or All events`"]
  PICK -.-> FLAG
  FLAG -.->|Yes| FIXED
  FLAG -.->|No| NOTES
  NOTES -.->|"Exactly one"| ONE
  NOTES -.->|"Both or neither"| ASK
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class PICK focus
  class FLAG,NOTES decision
  class FIXED,ONE,ASK outcome
  class PICK,FLAG,FIXED,NOTES,ONE,ASK proposed
```
