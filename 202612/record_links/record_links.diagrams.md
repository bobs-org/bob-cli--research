# Diagram proposals: Record-to-record links

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/record_links/record_links__final.md
producer: research.6b.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 2 of 2 Mermaid diagrams; pinned npx CLI, no Puppeteer override; SVG and PNG visual checks passed"
```

## capture-to-inbound

```yaml
anchor: |-
  a capture commit on A repaints a mounted card for B
question: |-
  Who resolves a captured link, and how does the target card gain an inbound row?
illustrates: |-
  bob-cli resolves the compact capture token and writes an ordinary titled wikilink, while the target record card derives its inbound row from Obsidian metadata.
caption: |-
  In the proposed successful path, bob-cli writes the wikilink; Obsidian metadata drives the target card’s inbound row without another vault writer.
review: "782x760 px, fit 83.5%; question, labels, arrows and source checks passed; 1 visual revision, 2 look rounds; 1 parse repair"
```

```mermaid
---
title: "Proposed: from capture to an inbound row"
config:
  sequence:
    actorMargin: 20
    width: 130
    mirrorActors: false
    messageMargin: 24
---
sequenceDiagram
  autonumber
  participant UI as Capture panel
  participant CLI as bob-cli
  participant STORE as Vault + cache
  participant CARD as Target record card
  UI-->>CLI: Request record<br/>completion
  CLI-->>UI: Return compact<br/>hash + stem token
  Note over UI: User explicitly<br/>accepts a row
  UI-->>CLI: Submit draft with<br/>hash + stem token
  CLI-->>CLI: Resolve using one<br/>current album snapshot
  CLI-->>STORE: Write ordinary<br/>titled wikilink
  STORE-->>CARD: Metadata-cache<br/>change event
  CARD-->>CARD: Derive same-album links<br/>repaint inbound row
  Note over CARD: No vault writes<br/>No bob subprocess
```

## record-hash-resolution

```yaml
anchor: |-
  it resolves if a stem matches, otherwise stays literal.
question: |-
  When does a record-note hash resolve, refuse, or remain literal?
illustrates: |-
  For eligible unprotected bare tokens other than #hide, case-insensitive stem matching resolves sibling records, refuses self and unknown refs, and leaves unmatched all-digit tokens literal.
caption: |-
  For eligible, unprotected, slash-free tokens other than #hide, exact stems link; self/unknown refs refuse; unmatched all-digit hashes remain literal.
review: "816x834 px, fit 80.0%; question, labels, branches and source checks passed; 1 visual revision, 2 look rounds; no parse repairs"
```

```mermaid
---
title: "Proposed: resolve, refuse, or keep literal?"
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 140
---
flowchart TD
  MATCH{{"`**Exact stem match?**<br/>Case-insensitive`"}}
  SELF{{"`**Current record?**`"}}
  DIGITS{{"`**All digits?**`"}}
  LINK["`**Resolve link**<br/>Write titled wikilink`"]
  SELFERR["`**Refuse self**<br/>No partial writes`"]
  LITERAL["`**Keep literal**<br/>Unmatched digits`"]
  UNKNOWN["`**Refuse unknown**<br/>No partial writes`"]
  REWRITE["`**Offer rewrites**<br/>Suggest or escape text`"]
  MATCH -.->|Yes| SELF
  MATCH -.->|No| DIGITS
  SELF -.->|No| LINK
  SELF -.->|Yes| SELFERR
  DIGITS -.->|Yes| LITERAL
  DIGITS -.->|No| UNKNOWN
  UNKNOWN -.->|Offer| REWRITE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class MATCH,SELF,DIGITS decision
  class LINK,LITERAL,REWRITE outcome
  class SELFERR,UNKNOWN risk
  class MATCH,SELF,DIGITS,LINK,LITERAL,REWRITE,SELFERR,UNKNOWN proposed
```
