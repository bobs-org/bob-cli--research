# Diagram proposals: Cabinet keymaps: `-0` for Properties and a bidirectional `--` ladder

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202611/cabinet_dash_prefix_ladder/cabinet_dash_prefix_ladder__final.md
producer: research.6x.image
check: "mmdc 12.0.0 with --no-sandbox and the PDF-mirroring config rendered 2 of 2 Mermaid diagrams"
```

## preview-promise

```yaml
anchor: |-
  One pure function computes the next `--` action from a validated
question: |-
  How does the proposal keep execution faithful to the preview if cabinets change?
illustrates: |-
  The first `-` shows the resolver's next action, and `--` executes only a matching recomputed plan or refuses with the existing change notice.
caption: Recomputed plans execute only when they match the preview; a mismatch disarms the pick and asks the user to retry.
review: "623x890 px, fit 100%; question, source-trace, and visual checks passed; 1 visual revision round"
```

```mermaid
---
title: "Proposed: act as previewed"
accTitle: "Cabinet preview and execution agreement"
accDescr: "The first minus shows a plan. The second minus recomputes it. A match executes the shown action; a mismatch disarms and asks the user to press minus again."
config:
  sequence:
    actorMargin: 18
    diagramMarginX: 12
    diagramMarginY: 12
    messageMargin: 20
    mirrorActors: false
    width: 120
    wrap: true
---
sequenceDiagram
  autonumber
  participant U as User
  participant H as Cabinet pick
  participant R as Pure resolver
  participant P as Card + footer
  U->>H: First minus: arm
  H->>R: Plan from validated snapshot
  R-->>H: Next action
  H-->>P: Show promised action
  U->>H: Second minus: step
  H->>R: Recompute from current snapshot
  R-->>H: Current plan
  alt Plan matches preview
    H-->>H: Execute shown action and disarm
  else Plan differs
    H-->>H: Consume key and disarm
    H-->>U: Cabinets changed —<br/>press - again
  end
```

## heading-observation

```yaml
anchor: |-
  On each arm, compare `seen` with the currently open rungs:
question: |-
  How do manual changes steer or invalidate the remembered heading?
illustrates: |-
  On each arm, comparison with the previously observed rungs chooses up, down, or the stored heading, while changed membership invalidates the memory.
caption: Observed opens steer up, closes steer down, and membership changes invalidate memory; Properties never steers.
review: "632.339x830 px, fit 100%; question, source-trace, and visual checks passed; 0 revisions"
```

```mermaid
---
title: "Proposed: how do changes steer the heading?"
accTitle: "Cabinet heading observation and invalidation"
accDescr: "Changed rung membership invalidates memory. Otherwise newly opened rungs steer up, newly closed rungs steer down, and both or neither keep the stored heading. Properties changes never steer."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 18
    wrappingWidth: 180
---
flowchart TD
  ARM["`**On each arm**<br/>Observe rungs, excluding Properties`"]
  MEMBERS{{"`**Rung membership changed?**`"}}
  RESET["`**Invalidate memory**<br/>Next -- uses arrangement`"]
  DIFF{{"`**Open-state changes since observation?**`"}}
  UP["`**Head up**<br/>Only new opens`"]
  DOWN["`**Head down**<br/>Only new closes`"]
  KEEP["`**Keep heading**<br/>Both or neither`"]
  ARM -.->|Check membership| MEMBERS
  MEMBERS -.->|Yes| RESET
  MEMBERS -.->|No| DIFF
  DIFF -.->|Only opens| UP
  DIFF -.->|Only closes| DOWN
  DIFF -.->|Both or neither| KEEP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class ARM focus
  class MEMBERS,DIFF decision
  class RESET,UP,DOWN,KEEP outcome
  class ARM,MEMBERS,DIFF,RESET,UP,DOWN,KEEP proposed
```
