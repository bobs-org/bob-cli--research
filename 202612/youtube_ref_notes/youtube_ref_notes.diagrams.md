# Diagram proposals: YouTube Video References (`^youtube-ref-notes`) — Consolidated Architecture, Critique, and Design

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/youtube_ref_notes/youtube_ref_notes__final.md
producer: research.9t.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## video-library

```yaml
anchor: |-
  already treats a reference as one canonical work backed by one parented reading task
question: |-
  What would a PDF-backed reference add to a bare YouTube link?
illustrates: |-
  The proposed reference note would embed the reading task from its parent and use the dossier PDF for annotation in Highlights and previews in Bob Refs.
caption: "Today the link becomes a plain task. The proposal pairs a reading task with a PDF readers can annotate and preview."
review: "673.133×685 px, fit 97.0%, comparison and visual checks passed, aligned branches with clear labels and arrows, 1 revision"
```

```mermaid
---
title: "What changes for a bare YouTube link?"
config:
  flowchart:
    nodeSpacing: 12
    rankSpacing: 18
    wrappingWidth: 184
---
flowchart TB
  subgraph PLAN["Proposed"]
    direction TB
    NEW["`**YouTube link**<br/>Single video`"]
    REF["`**Reference note**<br/>One per video ID`"]
    TASK["`**Reading task**<br/>In parent note`"]
    PDF["`**Dossier PDF**<br/>Highlights notes`"]
    REFS["`**Bob Refs**<br/>Page 1 thumbnail`"]
    NEW -.->|filed as| REF
    REF -.->|embeds| TASK
    REF -.->|backed by| PDF
    PDF -.->|preview in| REFS
  end
  subgraph NOW["Today"]
    direction TB
    OLD["`**YouTube link**<br/>Single video`"]
    PLAIN["`**Plain task**<br/>No Ref Card`"]
    OLD -->|captured as| PLAIN
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class OLD,NEW,REF focus
  class PLAIN muted
  class TASK,PDF,REFS outcome
  class NEW,REF,TASK,PDF,REFS proposed
  style NOW fill:none,stroke:#6B7280
  style PLAN fill:none,stroke:#2E7D4F
```

## repeat-video-share

```yaml
anchor: |-
  First capture owns the reference
question: |-
  When someone shares a saved video again, what happens to an errand or a new timestamp?
illustrates: |-
  Interactive capture would offer a timed link, while Google Keep import would check unverified titles and distinguish errands and new timestamps from exact replays.
caption: "After a successful title lookup, Keep import would skip exact replays and preserve custom instructions or a new timestamp as ordinary tasks."
review: "749.321×784 px, fit 87.1%, repeat-share question and visual checks passed, labelled branches with no crossings, 1 revision"
```

```mermaid
---
title: "How would Bob handle a repeat video share?"
config:
  flowchart:
    nodeSpacing: 14
    rankSpacing: 20
    wrappingWidth: 220
---
flowchart TD
  VIA{{"`**Which input?**`"}}
  LINK["`**Already in library**<br/>Offer a timed link`"]
  CHECK{{"`**Matches YouTube title?**`"}}
  ERRAND["`**Ordinary task**<br/>Original title and URL`"]
  TIME{{"`**What changed?**`"}}
  SAME["`**Exact replay**<br/>Journal skips duplicate`"]
  MOMENT["`**Ordinary task**<br/>Note link + timed URL`"]
  VIA -.->|"Capture or create<br/>with new timestamp"| LINK
  VIA -.->|"Google Keep<br/>unverified title"| CHECK
  CHECK -.->|No| ERRAND
  CHECK -.->|Yes| TIME
  TIME -.->|"Nothing"| SAME
  TIME -.->|"New timestamp<br/>after 0:00"| MOMENT
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class VIA,CHECK,TIME decision
  class LINK,ERRAND,MOMENT outcome
  class SAME muted
  class VIA,CHECK,TIME,LINK,ERRAND,SAME,MOMENT proposed
```

## saved-video-time

```yaml
anchor: |-
  while letting the Ref Card and PDF offer both
question: |-
  How would Bob remember a shared moment without creating a second reference?
illustrates: |-
  The canonical source URL would identify the video and open it from Bob Refs, while the saved time would set the Watch and Copy moment defaults.
caption: "A link shared at 1:23 would keep one library entry and store 83 seconds separately for Watch and Copy moment."
review: "762.25×518 px, fit 85.6%, timestamp question and visual checks passed, two distinct paths with clear arrowheads, 1 revision"
```

```mermaid
---
title: "How would Bob keep the video and its timestamp separate?"
config:
  flowchart:
    nodeSpacing: 12
    rankSpacing: 26
    wrappingWidth: 178
---
flowchart TD
  SHARE["`**YouTube link**<br/>Shared at 1:23`"]
  SOURCE["`**Source URL**<br/>Video ID only`"]
  OFFSET["`**Saved time**<br/>83 seconds`"]
  KEY["`**Library entry**<br/>One per video`"]
  MAC["`**Bob Refs**<br/>W opens source`"]
  CARD["`**Ref Card**<br/>Watch · 1:23<br/>From start`"]
  COPY["`**Copy moment**<br/>Time set to 1:23`"]
  SHARE -.->|strip timestamp| SOURCE
  SHARE -.->|save timestamp| OFFSET
  SOURCE -.->|identifies| KEY
  SOURCE -.->|used by| MAC
  OFFSET -.->|sets start time| CARD
  OFFSET -.->|prefills| COPY
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class SHARE,SOURCE,OFFSET focus
  class KEY,MAC,CARD,COPY outcome
  class SHARE,SOURCE,OFFSET,KEY,MAC,CARD,COPY proposed
```
