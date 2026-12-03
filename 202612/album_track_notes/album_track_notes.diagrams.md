# Diagram proposals: Album tracks: readable slices of an album, consolidated design

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/album_track_notes/album_track_notes__final.md
producer: research.7g.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 2 of 2 Mermaid diagrams; Puppeteer --no-sandbox; broken-source negative control rejected"
```

## rename-safe-edit-guard

```yaml
anchor: |-
  Obsidian's rename updater and bob's own link repair never look like hand edits
question: |-
  Why can a renamed link refresh safely while a hand-edited track is protected?
illustrates: |-
  The link-target-blind digest keeps Obsidian rename updates stale rather than edited, while human text edits are never overwritten.
caption: "Ignoring link targets keeps rename churn refreshable; human text edits mark a track edited and protect it from overwrite."
review: "486.172x716 px, fit 100.0%; question, source-trace, labels, arrowheads, crossings, and visual checks passed; 0 revisions"
```

```mermaid
---
title: "Proposed guard: rename or hand edit?"
accTitle: "Proposed link-blind digest guard"
accDescr: "Either kind of change is normalized. Ignoring link targets preserves the digest after a link-only rename; a human text change alters it and protects the edited track."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 20
    wrappingWidth: 200
---
flowchart TD
  RENAME["`**Link targets change**<br/>Rename or link repair`"]
  EDIT["`**Human text changes**<br/>Hand-edited track`"]
  NORMAL["`**Normalize either change**<br/>Ignore targets; keep text`"]
  MATCH{{"`**Digest still matches?**`"}}
  STALE["`**Stale, not edited**<br/>Rename can refresh`"]
  PROTECT["`**Edited**<br/>Never overwritten`"]
  RENAME -.->|normalize| NORMAL
  EDIT -.->|normalize| NORMAL
  NORMAL -.->|compare stored digest| MATCH
  MATCH -.->|Yes: link-only change| STALE
  MATCH -.->|No: text change| PROTECT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class RENAME,EDIT,NORMAL,STALE focus
  class MATCH decision
  class PROTECT risk
  class NORMAL,MATCH,STALE,PROTECT proposed
```

## edit-the-source

```yaml
anchor: |-
  `=` on a record H2 opens its Record Card editor
question: |-
  How does a reader get from a track to the original record or its editor?
illustrates: |-
  Album Card and Record Card value chips open tracks, whose heading actions and edit notice lead to the original record or its Record Card editor.
caption: "Value chips open tracks; heading actions and edit notices route readers to the original record or its Record Card editor."
review: "682.312x718 px, fit 95.7%; question, source-trace, labels, arrowheads, crossings, and visual checks passed; 0 revisions"
```

```mermaid
---
title: "Proposed: how do I edit from a track?"
accTitle: "Proposed source-edit routes from an album track"
accDescr: "Album and Record Card value chips open a track. A record heading opens its source, equals opens its Record Card editor, and an edit attempt shows a notice offering the source."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 18
    wrappingWidth: 180
---
flowchart TD
  ALBUM["`**Album Card**<br/>Tracks cabinet value chip`"]
  RECORD["`**Record Card**<br/>Value chip`"]
  TRACK["`**Track**<br/>Read compiled records`"]
  SOURCE["`**Original record**<br/>Editable source`"]
  EDITOR["`**Record Card editor**<br/>Edit source`"]
  NOTICE["`**Edit notice**<br/>Tracks are generated`"]
  ALBUM -.->|open track| TRACK
  RECORD -.->|open track| TRACK
  TRACK -.->|"H2 click / Enter:<br/>open matching section"| SOURCE
  TRACK -.->|"= at record H2"| EDITOR
  TRACK -.->|first edit key| NOTICE
  NOTICE -.->|Enter opens record| SOURCE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class ALBUM,RECORD,TRACK focus
  class NOTICE decision
  class SOURCE,EDITOR outcome
  class ALBUM,RECORD,TRACK,NOTICE,SOURCE,EDITOR proposed
```
