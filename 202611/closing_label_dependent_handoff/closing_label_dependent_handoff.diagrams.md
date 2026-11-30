# Diagram proposals: Closing labels that move dependents: consolidated design

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202611/closing_label_dependent_handoff/closing_label_dependent_handoff__final.md
producer: research.6y.image
check: "mmdc 12.0.0 with --no-sandbox and the PDF-mirroring config rendered 2 of 2 Mermaid diagrams"
```

## config-fallback

```yaml
anchor: |-
  A bad mapping entry is **skipped whole**, with a precise warning
question: |-
  How do invalid mappings and old clients fail safely?
illustrates: |-
  The proposed parser skips bad mapping entries whole toward link-only, and old parsers also make mappings link-only, preventing a silent close-and-free.
caption: "Either invalidity or an old parser yields link-only; only a supported, valid mapping enables a moving close."
review: "484.422×698 px, fit 100.0%; question, source tracing and visual checks passed; 0 revisions"
```

```mermaid
---
title: "Proposed: can this mapping enable a moving close?"
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 18
    wrappingWidth: 220
---
flowchart TD
  ENTRY["`**Mapping entry**<br/>Intends to move dependents`"]
  SUPPORT{{"`**Parser supports mappings?**`"}}
  VALID{{"`**Entire entry valid?**`"}}
  LINK["`**Link only**<br/>Skip mapping; warn`"]
  CLOSE["`**Moving close enabled**<br/>On an explicit gesture`"]
  ENTRY -.-> SUPPORT
  SUPPORT -->|"No: old parser"| LINK
  SUPPORT -.->|"Yes: updated parser"| VALID
  VALID -.->|"No"| LINK
  VALID -.->|"Yes"| CLOSE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class SUPPORT,VALID decision
  class ENTRY,LINK muted
  class CLOSE outcome
  class VALID,CLOSE proposed
```

## obsidian-dispatch

```yaml
anchor: |-
  when the planned close moves ≥ 1 dependent, nav previews and commits
question: |-
  With a capable backend, when does Obsidian delegate a close to Rust?
illustrates: |-
  With a capable backend, Obsidian delegates a planned close that moves at least one dependent through bob task relate to the shared Rust planner; zero-move closes retain the existing JS path and mobile refuses moving labels.
caption: "With a capable backend, desktop moves use Rust; zero-move closes retain JavaScript, and mobile refuses moving labels."
review: "661.706×898 px, fit 98.7%; question, source tracing and visual checks passed; 0 revisions"
```

```mermaid
---
title: "Proposed: when does Obsidian delegate a close?"
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 16
    wrappingWidth: 200
---
flowchart TD
  NAV["`**Moving-label close**<br/>Obsidian; capable backend`"]
  MOBILE{{"`**On mobile?**`"}}
  REFUSE["`**Refuse moving label**<br/>Desktop app required`"]
  MOVES{{"`**Any dependents will move?**`"}}
  JS["`**Existing JavaScript path**<br/>Cancel or complete`"]
  RELATE["`**bob task relate**<br/>Preview and commit`"]
  RUST["`**Shared Rust planner**<br/>Plan dependent rewrites`"]
  NAV -.-> MOBILE
  MOBILE -.->|"Yes"| REFUSE
  MOBILE -.->|"No: desktop"| MOVES
  MOVES -.->|"No: zero"| JS
  MOVES -.->|"Yes: at least one"| RELATE
  RELATE -.->|"uses"| RUST
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class NAV,RELATE,RUST focus
  class MOBILE,MOVES decision
  class REFUSE,JS muted
  class MOBILE,MOVES,REFUSE,RELATE,RUST proposed
```
