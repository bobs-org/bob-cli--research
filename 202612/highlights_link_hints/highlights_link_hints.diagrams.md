# Diagram proposals: Link Hints (`f` / `F`) and Background Chrome Tabs for Highlights

These proposals restate the source report. The swarm linker decides which figures to publish and where to place them.

```yaml
source: research:202612/highlights_link_hints/highlights_link_hints__final.md
producer: research.9o.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## link-placement

```yaml
anchor: |-
  Immediately before dispatching a matched hint, re-read `AXDocument`
question: |-
  How does the proposal place a badge and catch a page that moved before selection?
illustrates: |-
  The proposed overlay combines Accessibility frames with PDFKit link bounds, discards clipped slivers and checks the page again before following a match.
caption: "A link needs at least 6 by 5 visible points for a badge, and movement over 2 points cancels a match."
review: "563.902×882 px, fit 100.0%. Reader question and visual checks passed after 2 revisions."
```

```mermaid
---
title: "Proposed link hints — when is a match safe?"
accTitle: "Proposed placement and final check for an eligible link"
accDescr: "Both the page frame and the rotated PDF link bounds are required. Small fragments drop out. A second geometry check can still stop a matched hint."
config:
  layout: dagre
  flowchart:
    rankSpacing: 44
    nodeSpacing: 16
    wrappingWidth: 260
---
flowchart TD
  AX["`**Accessibility**<br/>Page and viewport frames`"]
  PDF["`**PDFKit**<br/>Crop, rotation, link bounds`"]
  MAP["`**Combine both inputs**<br/>Project link and clip to view`"]
  SIZE{{"`**At least 6 × 5 pt visible?**`"}}
  DROP["`**Discard**<br/>Too little is visible`"]
  DRAW["`**Show badge**<br/>Save the current frames`"]
  MOVE{{"`**Page moved over 2 pt?**`"}}
  STOP["`**Cancel**<br/>Page moved · press f again`"]
  OPEN["`**Fresh match**<br/>Follow link once`"]
  AX -.->|"screen geometry"| MAP
  PDF -.->|"page geometry"| MAP
  MAP -.->|"visible area"| SIZE
  SIZE -.->|"No"| DROP
  SIZE -.->|"Yes"| DRAW
  DRAW -.->|"recheck on match"| MOVE
  MOVE -.->|"Yes"| STOP
  MOVE -.->|"No, still fresh"| OPEN
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class AX,PDF,MAP,DRAW,OPEN focus
  class SIZE,MOVE decision
  class DROP,STOP risk
  class AX,PDF,MAP,SIZE,DROP,DRAW,MOVE,STOP,OPEN proposed
```

## page-five

```yaml
anchor: |-
  five blue underlined web links are visible
question: |-
  How would opening the third link on page 5 change with a normal Chrome window open?
illustrates: |-
  The recorded mouse click brings Chrome forward, while the proposed F then D gesture adds a background tab and restores the original selection.
caption: "With a normal Chrome window open, F then D would keep Highlights in front and preserve the selected Chrome tab."
review: "580.703×501 px, fit 100.0%. Reader question and visual checks passed after 1 revision."
```

```mermaid
---
title: "What changes with a normal Chrome window?"
accTitle: "The recorded click and the proposed background tab"
accDescr: "Compare the recorded attempt to open the third link with the proposed F then D gesture. The proposal keeps Highlights in front and restores Chrome’s selected tab."
config:
  layout: dagre
  flowchart:
    rankSpacing: 24
    nodeSpacing: 26
    wrappingWidth: 252
---
flowchart TD
  subgraph TODAY["Recorded on page 5"]
    direction TB
    KEY["`**Keyboard**<br/>Two F presses do nothing`"]
    LINK["`**Third link**<br/>Click the link`"]
    APP["`**Reading interrupted**<br/>Chrome in front,<br/>active tab changed`"]
    KEY -->|"switch to mouse"| LINK
    LINK -->|"opens in foreground"| APP
  end
  subgraph PLAN["Proposed on page 5"]
    direction TB
    HINT["`**Keyboard**<br/>F shows five web hints`"]
    PICK["`**Third link**<br/>Type D`"]
    KEEP["`**Reading continues**<br/>Highlights in front,<br/>original tab restored`"]
    HINT -.->|"stay on keyboard"| PICK
    PICK -.->|"adds a background tab"| KEEP
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class KEY,LINK,HINT,PICK focus
  class APP risk
  class KEEP outcome
  class HINT,PICK,KEEP proposed
  style TODAY fill:none,stroke:#C0392B
  style PLAN fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

## hint-key-focus

```yaml
anchor: |-
  Install a zero-chrome `HighlightsHintKeyView: NSView` inside the panel
question: |-
  Why would Hammerspoon yield the g key while Highlights stays in front?
illustrates: |-
  The proposed panel exposes its focused view so Hammerspoon sees Bob Mac Capture as the owner and skips its fallback to Highlights.
caption: "An accessible first responder would let g select its badge while Highlights stays in front."
review: "556.633×692 px, fit 100.0%. Reader question and visual checks passed after 1 revision."
```

```mermaid
---
title: "Who gets g while Highlights stays in front?"
accTitle: "Hammerspoon focus fallback and proposed link hint responder"
accDescr: "Missing system focus makes Hammerspoon check Highlights itself. If the proposed panel exposes its focused view, Hammerspoon instead sees Bob Mac Capture and yields g."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 26
    wrappingWidth: 245
---
flowchart TD
  OWN{{"`**System-wide focus?**`"}}
  FALL["`**Hammerspoon fallback**<br/>Read focus from Highlights`"]
  GRAB["`**Shortcut conflict**<br/>Hammerspoon can intercept g`"]
  VIEW["`**Proposed hint panel**<br/>Accessible view has focus`"]
  BOB["`**View owner**<br/>Bob Mac Capture`"]
  YIELD["`**Hammerspoon yields**<br/>g selects the G badge`"]
  OWN -->|"No focused element"| FALL
  OWN -.->|"Panel’s first responder"| VIEW
  FALL -->|"if Highlights owns focus"| GRAB
  VIEW -.->|"check the owner"| BOB
  BOB -.->|"outside Highlights"| YIELD
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class OWN,FALL,VIEW,BOB focus
  class GRAB risk
  class YIELD outcome
  class VIEW,BOB,YIELD proposed
```
