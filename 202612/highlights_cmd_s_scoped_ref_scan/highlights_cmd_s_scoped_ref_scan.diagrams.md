# Diagram proposals: Highlights ⌘S freeze and slow `bob ref sync`: consolidated findings and recommended fix

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/highlights_cmd_s_scoped_ref_scan/highlights_cmd_s_scoped_ref_scan__final.md
producer: research.8a.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams; Puppeteer no-sandbox; SVG/PNG review passed"
```

## coordinated-write

```yaml
anchor: |-
  When any open PDF needs a marker write (e.g. a pending Obsidian
question: |-
  What keeps Highlights waiting during a coordinated marker write?
illustrates: |-
  When an open PDF needs a marker write, the coordinated handoff makes Highlights save and relinquish the file before bob finishes its accessor and Highlights reloads the tab.
caption: Coordinated marker writes force a save and reload; this is a plausible intermittent freeze mechanism, not a captured freeze trace.
review: "664.5x731 px, fit 98.2%; question, source and visual checks passed; 0 revisions"
```

```mermaid
---
title: "What happens during an open-PDF marker write?"
---
sequenceDiagram
  autonumber
  participant H as Highlights
  participant B as bob scan
  Note over H,B: Current save scan uses -a -w<br/>Reading hold is bypassed
  opt Open PDF needs a marker write
    B->>H: Request coordinated write
    H->>H: Save open PDF
    H-->>B: Relinquish file
    activate B
    Note over B: Inside coordinated accessor:<br/>double PDF parse, disk re-hashes,<br/>and note writes
    B-->>H: Complete coordinated write
    deactivate B
    H->>H: Reload tab on main thread
  end
```

## hold-and-flush

```yaml
anchor: |-
  With `-w` but without `-a`, a needed marker write while reading produces a clean
question: |-
  When will a proposed save scan delay note import, and what releases it?
illustrates: |-
  Keeping -w without -a holds the entire per-PDF sync, including note import, when a marker write is needed while reading; the proposed deactivate flush retries remembered paths.
caption: The proposed reading hold defers note import too; leaving Highlights triggers a targeted retry, with tick as the backstop.
review: "510.359x940 px, fit 95.0%; question, source and visual checks passed; 0 revisions"
```

```mermaid
---
title: "When does the proposed save scan defer note import?"
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 20
    wrappingWidth: 220
---
flowchart TD
  SCAN["`**Proposed save scan**<br/>Saved PDF; -w, no -a`"]
  NEED{{"`**Marker write while reading?**`"}}
  IMPORT["`**Import note**<br/>No marker-write hold`"]
  HOLD["`**editor_active hold**<br/>Entire PDF sync; note import too`"]
  PATHS["`**Remember held paths**<br/>Wait for Highlights deactivate`"]
  RETRY["`**Retry targeted scan**<br/>Remembered paths`"]
  SCAN -.->|Proposed check| NEED
  NEED -.->|No| IMPORT
  NEED -.->|Yes| HOLD
  HOLD -.->|Record paths| PATHS
  PATHS -.->|Highlights deactivates| RETRY
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class SCAN,PATHS focus
  class NEED,HOLD decision
  class IMPORT,RETRY outcome
  class SCAN,NEED,IMPORT,HOLD,PATHS,RETRY proposed
```

## parent-resolution

```yaml
anchor: |-
  Each call rebuilds the full parent-candidate list:
question: |-
  When does parent resolution do useful work?
illustrates: |-
  A lazy archive_source_open closure and a per-ScanContext candidate cache avoid parent resolution for non-reopen refs instead of rebuilding the whole-vault list for every archived PDF.
caption: Resolve archived-PDF parents only when tasks reopen, using candidates cached once per scan; today's eager work is usually unused.
review: "832.011x583 px, fit 78.5%; question, source and visual checks passed; 1 revision to reduce width and put today first"
```

```mermaid
---
title: "When is parent resolution needed for archived PDFs?"
config:
  layout: dagre
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 130
---
flowchart TD
  subgraph NEXT["Proposed: lazy resolution"]
    direction TB
    QNEW{{"`**Task reopening?**`"}}
    CACHE["`**Resolve parent**<br/>Reuse scan's candidate cache`"]
    NEWUSE["`**Use result**`"]
    SKIP["`**Skip resolution**`"]
    QNEW -.->|Yes| CACHE
    CACHE -.->|Compute when needed| NEWUSE
    QNEW -.->|No| SKIP
  end
  subgraph TODAY["Today: eager resolution"]
    direction TB
    LOAD["`**Resolve parent**<br/>Rebuild whole-vault candidates`"]
    QNOW{{"`**Task reopening?**`"}}
    USE["`**Use result**`"]
    WASTE["`**Unused result**<br/>Work already paid`"]
    LOAD -->|Compute result| QNOW
    QNOW -->|Yes| USE
    QNOW -->|No| WASTE
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class LOAD focus
  class QNOW,QNEW,WASTE decision
  class USE,CACHE,NEWUSE,SKIP outcome
  class QNEW,CACHE,NEWUSE,SKIP proposed
  style TODAY fill:none,stroke:#3B78C2
  style NEXT fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```
