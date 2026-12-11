# Diagram proposals: Cmd-P scope filter for Bob Refs — consolidated research

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/refs_cmd_p_project_filter/refs_cmd_p_project_filter__final.md
producer: research.8y.image
check: "mmdc 12.0.0 with --no-sandbox and the PDF-mirroring config rendered 2 of 2 Mermaid diagrams"
```

## picker-return

```yaml
anchor: |-
  Typing a query selects the best-matching real row; Return with zero matches does
question: |-
  What does Return do before manual navigation in the picker?
illustrates: |-
  An empty picker query preselects All, so Return clears an active scope or closes unchanged; a typed query selects the best-matching real row, and Return with zero matches does nothing.
caption: Default selection makes Return clear an active scope, close unchanged, choose the best match, or do nothing when no match exists.
review: "787.547x586 px, fit 82.9%; question, source trace, and visual checks passed; 1 revision"
```

```mermaid
---
title: "Proposed: Return before manual picker navigation"
accTitle: "Return before manual picker navigation"
accDescr: "Alternative branches show how an empty query, active scope, and real matches control Return. This is the automatic selection behavior before manual navigation."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 12
    wrappingWidth: 160
---
flowchart TD
  EMPTY{{"`**Picker query empty?**`"}}
  ACTIVE{{"`**Scope active?**`"}}
  MATCH{{"`**Any real matches?**`"}}
  CLEAR["`**All**<br/>Clear scope; close`"]
  CLOSE["`**All**<br/>Close unchanged`"]
  COMMIT["`**Best match**<br/>Commit route`"]
  KEEP["`**No match**<br/>Do nothing`"]
  EMPTY -.->|Yes| ACTIVE
  EMPTY -.->|No| MATCH
  ACTIVE -.->|Yes| CLEAR
  ACTIVE -.->|No| CLOSE
  MATCH -.->|Yes| COMMIT
  MATCH -.->|No| KEEP
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class EMPTY,ACTIVE,MATCH decision
  class CLEAR,CLOSE,COMMIT outcome
  class KEEP muted
  class EMPTY,ACTIVE,MATCH,CLEAR,CLOSE,COMMIT,KEEP proposed
```

## tabs-identity

```yaml
anchor: |-
  against the full library *before* filtering so filtering can never turn a collision
question: |-
  How does Tabs avoid false unique matches under an active scope?
illustrates: |-
  Matching runs against the full library before filtering, so an active scope shows only tabs unambiguously matched to an admitted ref and cannot turn a collision into a false unique match.
caption: Resolve tab identity before filtering; an active scope shows only unambiguous matches to admitted references.
review: "539.866x738 px, fit 100.0%; question, source trace, and visual checks passed; 0 revisions"
```

```mermaid
---
title: "Proposed: which tabs survive an active scope?"
accTitle: "Resolve tab identity before scope filtering"
accDescr: "Match each tab against the full library first. Under an active scope, only unambiguous matches to admitted references survive. Filtering cannot manufacture a unique match."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 200
---
flowchart TD
  FULL["`**Match each tab**<br/>Use the full library`"]
  UNIQUE{{"`**Unambiguous reference match?**`"}}
  ADMIT{{"`**Matched reference admitted?**`"}}
  SHOW["`**Show tab**`"]
  HIDE["`**Exclude tab**`"]
  FULL -.->|Resolve identity first| UNIQUE
  UNIQUE -.->|Yes| ADMIT
  UNIQUE -.->|Collision or unmatched| HIDE
  ADMIT -.->|Yes| SHOW
  ADMIT -.->|No| HIDE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class UNIQUE,ADMIT decision
  class SHOW outcome
  class FULL,HIDE muted
  class FULL,UNIQUE,ADMIT,SHOW,HIDE proposed
```
