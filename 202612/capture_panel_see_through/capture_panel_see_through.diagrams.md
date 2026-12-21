# Diagram proposals: Capture Panel See-Through: Frost Always, Peek On Demand

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/capture_panel_see_through/capture_panel_see_through__final.md
producer: research.9z.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## peek-without-frost

```yaml
anchor: |-
  caption notes when macOS Reduce Transparency wins
question: |-
  Can I still use Peek when the capture panel has an opaque background?
illustrates: |-
  Either resting background allows the Option gesture when Peek is enabled, and Reduce Motion determines whether the change is instant.
caption: Reduce Transparency keeps the resting panel opaque, while Reduce Motion makes an enabled Peek gesture switch instantly.
review: "524.498×940 px, fit 95.0%. Both backgrounds lead to the same Peek control. Question and visual checks passed after 2 revisions."
```

```mermaid
---
title: "Does the proposed Peek gesture require Frost?"
accTitle: "Proposed independent controls for Frost and Peek"
accDescr: "Disabling translucency or enabling Reduce Transparency gives an opaque panel. Either background supports Hold Option to peek. Reduce Motion removes the fade."
config:
  layout: dagre
  flowchart:
    rankSpacing: 42
    nodeSpacing: 20
    wrappingWidth: 260
---
flowchart TD
  T{{"`**Translucent background enabled?**`"}}
  RT{{"`**Reduce Transparency on?**`"}}
  O["`**Opaque**<br/>Solid background`"]
  F["`**Frost**<br/>Blurred page`"]
  P{{"`**Peek enabled?**`"}}
  D["`**Peek off**<br/>Panel stays readable`"]
  RM{{"`**Reduce Motion on?**`"}}
  I["`**Peek**<br/>Instant switch`"]
  A["`**Peek**<br/>Short fade`"]
  T -.->|No| O
  T -.->|Yes| RT
  RT -.->|Yes| O
  RT -.->|No| F
  O -.->|Option held alone| P
  F -.->|Option held alone| P
  P -.->|No| D
  P -.->|Yes| RM
  RM -.->|Yes| I
  RM -.->|No| A
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class T,RT,P,RM decision
  class I,A outcome
  class O,F,D muted
  class T,RT,P,RM,F,I,A,O,D proposed
```

## backdrop-placement

```yaml
anchor: |-
  backdrop as a SwiftUI background representable at the root of `CapturePanelView`
question: |-
  Where can Frost sit without moving the editor?
illustrates: |-
  The proposed backdrop sits behind the text wells at the SwiftUI root while NSHostingView remains the content view that sizes the panel.
caption: Adding Frost behind the SwiftUI content keeps the hosting view in charge of sizing and preserves the editor’s position.
review: "656.152×654 px, fit 99.5%. The matching layers line up and the new background branch is clear. Question and visual checks passed after 2 revisions."
```

```mermaid
---
title: "Where does Frost fit in the capture panel?"
accTitle: "Current and proposed capture panel layers"
accDescr: "Both windows use NSHostingView directly as their content view. The proposed clear window adds a SwiftUI background at the root behind the same text wells."
config:
  layout: dagre
  flowchart:
    rankSpacing: 32
    nodeSpacing: 18
    wrappingWidth: 260
---
flowchart TB
  subgraph NEXT["Proposed Frost"]
    direction TB
    W2["`**NSPanel**<br/>Clear background`"]
    H2["`**NSHostingView**<br/>Sizes to content`"]
    V2["`**CapturePanelView**<br/>SwiftUI root`"]
    C2["`**Material wells**<br/>Hold the text`"]
    B["`**Backdrop**<br/>Blurs the page`"]
    W2 -.->|contentView| H2
    H2 -.->|hosts| V2
    V2 -.->|content| C2
    V2 -.->|background| B
  end
  subgraph NOW["Today"]
    direction TB
    W["`**NSPanel**<br/>Opaque background`"]
    H["`**NSHostingView**<br/>Sizes to content`"]
    V["`**CapturePanelView**<br/>SwiftUI root`"]
    C["`**Material wells**<br/>Hold the text`"]
    W -->|contentView| H
    H -->|hosts| V
    V -->|content| C
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class W,V,V2,C,C2 muted
  class H,H2 focus
  class W2,B outcome
  class W2,H2,V2,C2,B proposed
  style NOW fill:none,stroke:#6B7280
  style NEXT fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

## frost-release-checks

```yaml
anchor: |-
  the left/right colored-block discrimination test
question: |-
  Which failures could block Frost even if the draft stays readable?
illustrates: |-
  Even within both performance limits, Frost fails Mac acceptance if users lose track of the colored block or make new selection errors.
caption: A lost color cue, new selection errors, slow opening, or a benchmark regression over 20% would each block Frost.
review: "780.75×454 px, fit 83.6%. All four thresholds or failure conditions lead unambiguously to the same decision. Question and visual checks passed after 1 revision."
```

```mermaid
---
title: "Which failures could block the proposed Frost design?"
accTitle: "Four independent reasons to withhold Frost"
accDescr: "The Mac acceptance tests must preserve color location and selection accuracy. Opening the panel must also meet the 60 millisecond budget at the 95th percentile, and benchmark regression must stay at or below 20 percent."
config:
  flowchart:
    rankSpacing: 42
    nodeSpacing: 14
    wrappingWidth: 260
---
flowchart TD
  B["`**Colored block**<br/>Behind Frost`"]
  S["`**Typing**<br/>Dense pages`"]
  T["`**Hotkey to panel**<br/>95th percentile`"]
  R["`**Benchmark**<br/>Before and after`"]
  V["`**Mac acceptance**<br/>Failed visual or typing test`"]
  P["`**Performance**<br/>Exceeded a limit`"]
  H["`**Do not ship Frost**<br/>One failed check is enough`"]
  B -.->|"Cannot tell<br/>left from right"| V
  S -.->|"New selection<br/>errors"| V
  T -.->|"Over 60 ms"| P
  R -.->|"Regression<br/>over 20%"| P
  V -.-> H
  P -.-> H
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class B,S,T,R focus
  class V,P,H risk
  class B,S,T,R,V,P,H proposed
```
