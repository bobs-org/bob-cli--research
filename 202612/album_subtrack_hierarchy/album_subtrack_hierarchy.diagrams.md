# Diagram proposals: Album subtracks: a choice outline with chapter pages

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/album_subtrack_hierarchy/album_subtrack_hierarchy__final.md
producer: research.7r.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams; PNG review used the same config and --no-sandbox; broken-input check exited nonzero"
```

## old-client-safety

```yaml
anchor: |-
  An old bob reading a mapping-form choice rejects the schema,
question: |-
  Why does mapping-form hierarchy fail safely on an old bob?
illustrates: |-
  Mapping-form choices make old bob hold the album and refuse capture, while an ignored top-level outline key would recreate flat pages.
caption: "Mapping-form choices make old clients hold the album instead of flattening it; upgrade every host before writing parent pointers."
review: "656×577 px, fit 99.5%; question, source trace, and visual checks passed; 0 revisions"
```

```mermaid
---
title: "Why does the schema form matter on old clients?"
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 18
    wrappingWidth: 220
---
flowchart TD
  subgraph CHOICE["Proposed: hierarchy on the choice"]
    direction TB
    MAP["`**Mapping-form choice**<br/>Label and parent together`"]
    REJECT["`**Schema rejected**<br/>Old parser requires string labels`"]
    HOLD["`**Album held**<br/>Capture refused`"]
    MAP -.->|"old bob parses"| REJECT
    REJECT -->|"blocks album use"| HOLD
  end
  subgraph TOP["Rejected: top-level outline key"]
    direction TB
    KEY["`**Top-level outline key**<br/>Hierarchy outside the choice`"]
    IGNORE["`**Key ignored**<br/>Old parser skips unknown keys`"]
    FLAT["`**Flat pages recreated**<br/>Nested pages deleted each sync`"]
    KEY -.->|"old bob parses"| IGNORE
    IGNORE -->|"syncs as flat"| FLAT
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class MAP focus
  class MAP proposed
  class REJECT,HOLD outcome
  class KEY,IGNORE,FLAT risk
  style CHOICE fill:none,stroke:#3B78C2
  style TOP fill:none,stroke:#C0392B
```

## sibling-reading

```yaml
anchor: |-
  ring would instead re-read content: `what.md` (45 zettels including macros) followed
question: |-
  Why walk siblings after a chapter rather than all tracks?
illustrates: |-
  The root sibling ring continues to the next chapter, while whole-field pre-order would reread the Macros records already in what.md.
caption: "In this next-page excerpt, sibling navigation continues the post; whole-field navigation rereads six Macros zettels already in the chapter."
review: "656×385 px, fit 99.5%; question, source trace, and visual checks passed; 0 revisions"
```

```mermaid
---
title: "Why skip descendants after reading a chapter?"
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 20
    wrappingWidth: 220
---
flowchart TD
  subgraph SIBLINGS["Proposed: next root sibling"]
    direction TB
    PWHAT["`**What is SASE?**<br/>45 zettels, including Macros`"]
    PHOW["`**How I use SASE**<br/>Next chapter`"]
    PWHAT -.->|"next with ]n"| PHOW
  end
  subgraph FIELD["Rejected: next in whole-field order"]
    direction TB
    RWHAT["`**What is SASE?**<br/>45 zettels, including Macros`"]
    RMACROS["`**Macros**<br/>The same 6 zettels again`"]
    RWHAT -.->|"next with ]n"| RMACROS
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class PWHAT,RWHAT focus
  class PHOW outcome
  class RMACROS risk
  class PWHAT,PHOW proposed
  style SIBLINGS fill:none,stroke:#3B78C2
  style FIELD fill:none,stroke:#C0392B
```

## guarded-reparent

```yaml
anchor: |-
  pages never move — they stay as `album_track_orphan` until Bryan deals with them.
question: |-
  What protects existing track files during a reparent?
illustrates: |-
  Invalid outlines hold the field’s tracks, hand-edited old pages stay as orphans, and bob-written old pages move through guarded create and delete.
caption: "Invalid outlines hold tracks; edited old pages remain orphans; bob-written old pages move through a guarded sync transaction."
review: "725.326×588 px, fit 90.0%; question, source trace, and visual checks passed; 1 wording revision"
```

```mermaid
---
title: "What protects track files during a proposed reparent?"
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 18
    wrappingWidth: 220
---
flowchart TD
  VALID{{"`**Valid parent outline?**`"}}
  HOLD["`**Hold this field's tracks**<br/>Other fields and albums stay live`"]
  EDITED{{"`**Old page hand-edited?**`"}}
  ORPHAN["`**Keep old page**<br/>Retain as album_track_orphan`"]
  MOVE["`**Guarded sync transaction**<br/>Create new; guard old-path deletion`"]
  VALID -.->|"No"| HOLD
  VALID -.->|"Yes"| EDITED
  EDITED -.->|"Yes"| ORPHAN
  EDITED -.->|"No: bob-written"| MOVE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class VALID,EDITED decision
  class HOLD,ORPHAN muted
  class MOVE outcome
  class VALID,EDITED,HOLD,ORPHAN,MOVE proposed
```
