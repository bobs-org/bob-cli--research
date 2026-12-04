# Diagram proposals: Track Card: finish the card you already shipped, make it own the page, then polish it

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/track_card/track_card__final.md
producer: research.7j.image
check: "mmdc 12.0.0 with the PDF-mirroring config and Puppeteer --no-sandbox rendered 2 of 2 Mermaid diagrams"
```

## local-first

```yaml
anchor: |-
  `album_tracks_v1` becomes a patch gate, not a mount gate
question: |-
  Can a cold report remove track identity?
illustrates: |-
  The proposed local-first model paints identity from the path, type, frontmatter, and stored header while the cached report patches state, ring positions, hue, Restore, and album context.
caption: "Proposed local-first painting keeps track identity when the cached report is cold and uses confirmed report data only to enrich the card."
review: "600.953x1000 px, fit 89.3%; question, source, and visual checks passed; 1 visual revision, 2 look rounds"
```

```mermaid
---
title: "Can a cold report remove track identity?"
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 16
    wrappingWidth: 260
---
flowchart TB
  subgraph TODAY["Today: report gates the model"]
    GATE{{"`**Report confirms track?**`"}}
    FULL["`**Full model**<br/>Gate passes`"]
    NULL["`**No card model**<br/>Gate fails`"]
    GATE -->|Yes: capability + album entry| FULL
    GATE -->|No: cold or stale report| NULL
  end
  subgraph LOCAL["Proposed: local identity mounts first"]
    IDENTITY["`**Identity painted**<br/>Path, type, frontmatter, stored header`"]
    REPORT{{"`**Report confirms track?**`"}}
    KEEP["`**Identity stays**<br/>Unknown state; no pill`"]
    PATCH["`**Report enriches card**<br/>State, rail, hue, Restore, totals`"]
    IDENTITY -.->|Then enrich| REPORT
    REPORT -.->|No| KEEP
    REPORT -.->|Yes| PATCH
  end
  TODAY ~~~ LOCAL
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class GATE,FULL focus
  class NULL risk
  class IDENTITY,REPORT,KEEP,PATCH outcome
  class IDENTITY,REPORT,KEEP,PATCH proposed
  style TODAY fill:none,stroke:#3B78C2
  style LOCAL fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

## header-fallback

```yaml
anchor: |-
  the first body lines still match the bob-generated shape
question: |-
  When may the stored walk line and track callout hide?
illustrates: |-
  The proposed ownership rule absorbs the stored walk line and track callout only while the card is mounted and the generated header shape matches under the current source fingerprint, with uncertain evidence failing open.
caption: "The proposed card hides the stored walk line and callout only after every check passes; any failed or uncertain check preserves them."
review: "711.769x832 px, fit 91.7%; question, source, and visual checks passed; 1 visual revision, 2 look rounds"
```

```mermaid
---
title: "When may the stored track header hide (proposed)?"
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 16
    wrappingWidth: 260
---
flowchart TD
  VIEW{{"`**Desktop card view?**<br/>Live Preview or Reading`"}}
  MOUNT{{"`**Card mounted?**`"}}
  HEADER{{"`**Header confirmed?**<br/>Shape + current fingerprint`"}}
  VISIBLE["`**Keep stored header visible**<br/>Any failed or uncertain check`"]
  ABSORB["`**Absorb stored header**<br/>Walk line + track callout`"]
  VIEW -.->|Yes| MOUNT
  VIEW -.->|No: source, mobile, embeds, hover, print| VISIBLE
  MOUNT -.->|Yes| HEADER
  MOUNT -.->|No| VISIBLE
  HEADER -.->|No: edited header or uncertain| VISIBLE
  HEADER -.->|Yes: body-only edits allowed| ABSORB
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class VIEW,MOUNT,HEADER decision
  class VISIBLE muted
  class ABSORB outcome
  class VIEW,MOUNT,HEADER,VISIBLE,ABSORB proposed
```
