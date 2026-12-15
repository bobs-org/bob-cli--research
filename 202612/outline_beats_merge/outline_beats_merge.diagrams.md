# Diagram proposals: Merge Beats into the Outline cabinet — consolidated research

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/outline_beats_merge/outline_beats_merge__final.md
producer: research.6q.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 2 of 2 Mermaid diagrams"
```

## align-write-boundary

```yaml
anchor: |-
  preview by default; `-w/--write` applies one guarded envelope; `-f human|json`;
question: |-
  When can Align change album data, and how can that be avoided or undone?
illustrates: |-
  Align previews album-side operations, lets the user back out, guards the apply against stale data, and offers inverse operations for Undo.
caption: Proposed Align writes only confirmed, guard-accepted album operations; no-op and cancellation paths write nothing, and Undo restores changes without touching prose.
review: "683.607x986 px, fit 90.5%; reader question, labels, arrows, and source trace passed; 0 revisions"
```

```mermaid
---
title: "Proposed Align: when does album data change?"
accTitle: "Proposed Align preview, guarded apply, and undo"
accDescr: "With a resolved binding, no items or cancellation writes nothing. Enter applies selected operations only when the fingerprint guard passes. Undo restores album changes; prose remains untouched."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 18
    wrappingWidth: 180
---
flowchart TD
  ITEMS{{"`**Any align items?**`"}}
  ALIGNED["`**Already aligned**<br/>Write nothing`"]
  PREVIEW["`**Review preview**<br/>Choose row actions`"]
  CANCEL["`**Cancel**<br/>Write nothing`"]
  GUARD{{"`**Fingerprint unchanged?**`"}}
  REFUSE["`**Refuse stale preview**<br/>Write nothing`"]
  APPLY["`**Apply chosen operations**<br/>One album-only envelope`"]
  UNDO["`**Undo**<br/>Restore via inverse operations`"]
  ITEMS -.->|No| ALIGNED
  ITEMS -.->|Yes| PREVIEW
  PREVIEW -.->|"Esc / q / Ctrl+["| CANCEL
  PREVIEW -.->|Enter| GUARD
  GUARD -.->|No| REFUSE
  GUARD -.->|Yes| APPLY
  APPLY -.->|"u: undo"| UNDO
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class ITEMS,GUARD decision
  class PREVIEW focus
  class ALIGNED,CANCEL,REFUSE,APPLY,UNDO outcome
  class ITEMS,GUARD,PREVIEW,ALIGNED,CANCEL,REFUSE,APPLY,UNDO proposed
```

## cabinet-union

```yaml
anchor: |-
  Roughly 30 rows painting one 14-section spine twice, and
question: |-
  What duplication disappears when Beats joins Outline?
illustrates: |-
  The merged Outline cabinet combines the duplicated section spine with word counts, expandable beat coverage, the opening, and unmatched sections in one view.
caption: One proposed Outline cabinet combines word counts and beat coverage while keeping the opening and unmatched sections visible.
review: "658x814 px, fit 99.2%; reader question, boundaries, reading order, and source trace passed; 1 revision"
```

```mermaid
---
title: "What changes when Beats joins Outline?"
accTitle: "Today's duplicated cabinets and the proposed merged Outline"
accDescr: "Today Beats and Outline each display the section spine with different facts. The proposed Outline combines word counts and expandable beats, includes the opening, and shows unmatched sections. Boxes show view membership, not data flow."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 16
    wrappingWidth: 165
---
flowchart TB
  subgraph TODAY["Today — bound prose note"]
    direction LR
    subgraph BEATS["Beats cabinet"]
      direction TB
      B_SPINE["`**Section spine**<br/>Beat counts`"]
      B_INTRO["`**Opening**<br/>Beat counts`"]
      B_SPINE ~~~ B_INTRO
    end
    subgraph OLD_OUTLINE["Outline cabinet"]
      O_SPINE["`**Section spine**<br/>Word counts`"]
    end
    B_INTRO ~~~ O_SPINE
  end
  subgraph PROPOSED["Proposed — one Outline cabinet"]
    direction LR
    N_SPINE["`**Section spine**<br/>Words + expandable beats`"]
    N_INTRO["`**Opening**<br/>Words + beats`"]
    N_UNMATCHED["`**Unmatched sections**<br/>Post-only and album-only`"]
    N_SPINE ~~~ N_INTRO ~~~ N_UNMATCHED
  end
  TODAY ~~~ PROPOSED
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class B_SPINE,B_INTRO,O_SPINE focus
  class N_SPINE,N_INTRO,N_UNMATCHED outcome
  class N_SPINE,N_INTRO,N_UNMATCHED proposed
  style TODAY fill:none,stroke:#3B78C2
  style BEATS fill:none,stroke:#3B78C2
  style OLD_OUTLINE fill:none,stroke:#3B78C2
  style PROPOSED fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```
