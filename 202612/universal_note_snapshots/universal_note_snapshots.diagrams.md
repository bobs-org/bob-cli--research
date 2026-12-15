# Diagram proposals: Universal note snapshots: one archive-first engine for every note Bob prints

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/universal_note_snapshots/universal_note_snapshots__final.md
producer: research.6v.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## print-retry

```yaml
anchor: |-
  Multi-file keeps read the source set twice until digests agree
question: |-
  What survives a failed album print, and which files does a retry use?
illustrates: |-
  The proposed retry returns to the kept files and member list, while the two checks catch changing sources before publication and a digest mismatch before filing.
caption: "The proposed snapshot would survive a print failure, and a retry would use the same files and album membership even after edits."
review: "693.18×934 px, fit 94.2%. Question and visual checks passed. The retry arrow returns to the saved inputs and both rejection paths are clear. One revision."
```

```mermaid
---
title: "What would survive a failed album print?"
accTitle: "Proposed album snapshot and retry"
accDescr: "Unstable sources prevent a keep. A failed print leaves the verified version available. A retry uses that version's files and member list, and filing requires a matching digest."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 22
    wrappingWidth: 240
---
flowchart TD
  READ{{"`**Two matching reads?**<br/>Album source hashes`"}}
  STOP["`**Nothing kept**<br/>Sources still changing`"]
  KEEP["`**Version kept**<br/>Verified, write-once files`"]
  RENDER["`**Render the copy**<br/>Kept files and member list`"]
  FAIL["`**Retry available**<br/>Version stays saved`"]
  CHECK{{"`**Matches saved digest?**`"}}
  BLOCK["`**Digest mismatch**<br/>Do not file`"]
  COPY["`**Reading copy**<br/>Ready to file`"]
  READ -.->|"No, even after retries"| STOP
  READ -.->|"Yes"| KEEP
  KEEP -.->|"Print requested"| RENDER
  RENDER -.->|"Print fails"| FAIL
  FAIL -.->|"Retry even after edits"| RENDER
  RENDER -.->|"Hash the sources used"| CHECK
  CHECK -.->|"No"| BLOCK
  CHECK -.->|"Yes"| COPY
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class READ,CHECK decision
  class KEEP,RENDER,COPY outcome
  class STOP,FAIL,BLOCK risk
  class READ,STOP,KEEP,RENDER,FAIL,CHECK,BLOCK,COPY proposed
```

## close-track-copy

```yaml
anchor: |-
  an unchanged target must not mint a fresh reading.
question: |-
  Why can Close get its first reading copy at v6 and skip a new one at v7?
illustrates: |-
  The proposed track sheet distinguishes a first print of Close at an existing album version from an unrelated edit that changes only the album digest.
caption: "Close could get its first copy at v6 and skip another at v7 when the hashes of its records still match."
review: "581.594×505 px, fit 100.0%. Question and visual checks passed. The two cases read left to right, with aligned outcomes and legible edge labels. One revision."
```

```mermaid
---
title: "When would the Close track get a new copy?"
accTitle: "Proposed printing rules for the Close track"
accDescr: "A first print of Close can join an existing album version. After a sibling edit, the album gets a new version but unchanged Close files do not trigger a fresh copy."
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 24
    wrappingWidth: 235
---
flowchart TB
  subgraph NEXT["New album version"]
    direction TB
    EDIT["`**After printing Close**<br/>Edit outside the track`"]
    VER["`**Album v7**<br/>Album digest changed`"]
    SAMECOPY["`**Close unchanged**<br/>No new reading copy`"]
    EDIT -.->|"Keep the album"| VER
    VER -.->|"Close hashes match v6"| SAMECOPY
  end
  subgraph SAME["Same album version"]
    direction TB
    ALB["`**Album v6**<br/>Only the album printed`"]
    FIRST["`**Close track**<br/>First print requested`"]
    NEW["`**New Close copy**<br/>Joins v6`"]
    ALB -.->|"Request another target"| FIRST
    FIRST -.->|"Print from v6"| NEW
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class ALB,FIRST,EDIT,VER focus
  class NEW,SAMECOPY outcome
  class ALB,FIRST,EDIT,VER,NEW,SAMECOPY proposed
  style SAME fill:none,stroke:#3B78C2
  style NEXT fill:none,stroke:#3B78C2
```

## cabinet-shortcuts

```yaml
anchor: |-
  the Snapshots cabinet would become `-1` on Area/Project cards
question: |-
  Where can Snapshots appear on a project card without changing its shortcuts?
illustrates: |-
  The two stacks show why rank 58 would give Snapshots the first shortcut and why placing it above Areas would preserve existing keys.
caption: "Bob numbers cabinets upward from Properties, so placing Snapshots at the top would preserve `-1` and the default `--` target on project cards."
review: "535.422×409 px, fit 100.0%. Question and visual checks passed. Both stacks share a baseline and the two shortcuts read distinctly. One revision."
```

```mermaid
---
title: "Where should Snapshots sit on a project card?"
accTitle: "Project cabinet shortcuts with snapshot history"
accDescr: "Cabinet numbering starts above Properties and works upward. At rank 58, Snapshots would take the first shortcut. The proposed top position preserves existing keys."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 22
    wrappingWidth: 230
---
flowchart TB
  subgraph TOP["Proposed top placement"]
    direction TB
    UPPER["`**Snapshots**<br/>Above Areas`"]
    STABLE["`**Existing cabinets**<br/>Keep -1 and --`"]
    FLOOR["`**Properties**<br/>Bottom of stack`"]
    UPPER ~~~ STABLE ~~~ FLOOR
  end
  subgraph RANK["If mounted at rank 58"]
    direction TB
    OLD["`**Existing cabinets**<br/>Numbered keys shift`"]
    LOWER["`**Snapshots**<br/>Takes -1 and --`"]
    BASE["`**Properties**<br/>Bottom of stack`"]
    OLD ~~~ LOWER ~~~ BASE
  end
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class OLD,LOWER risk
  class UPPER,STABLE outcome
  class BASE,FLOOR muted
  class UPPER,STABLE,FLOOR proposed
  style RANK fill:none,stroke:#C0392B
  style TOP fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```
