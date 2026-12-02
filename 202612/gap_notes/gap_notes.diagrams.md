# Diagram proposals: Gap Notes: consolidated design research

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/gap_notes/gap_notes__final.md
producer: research.7c.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 2 of 2 Mermaid diagrams; Puppeteer --no-sandbox; broken-diagram negative control passed"
```

## stale-card-save

```yaml
anchor: |-
  interval is frozen at offer time; the pin is re-resolved at write time and refuses
question: |-
  What happens if a session covers the pin while the Mac note card is open?
illustrates: |-
  The displayed interval is frozen at offer time, but the pin re-resolves at write time; a newly covered pin refuses inline with the draft preserved.
caption: Saving rechecks the pin; if a session now covers it, no note is written and the Mac card preserves the draft.
review: "672.5x807 px, fit 97.1%; question, source trace, labels, arrowheads, reading direction, and visual checks passed; 1 visual revision, 1 parse repair"
```

```mermaid
---
title: "Proposed: recheck a gap pin"
accTitle: "Gap note draft revalidation"
accDescr: "The session has already committed. The card keeps its displayed interval, but saving re-resolves the pin. A valid pin saves; a covered pin refuses without a write and preserves the draft."
config:
  sequence:
    mirrorActors: false
    messageMargin: 28
---
sequenceDiagram
  autonumber
  participant CARD as Mac note card
  participant BOB as bob
  Note over CARD,BOB: Original session write already committed
  BOB-->>CARD: Offer a gap and clock pin
  Note over CARD: Display interval frozen at offer time
  Note over CARD,BOB: Ledger may change while card is open
  CARD->>BOB: Save the note draft at its pin
  BOB->>BOB: Re-resolve pin at write time
  alt Pin still valid
    BOB->>BOB: Write note atomically
    BOB-->>CARD: Note saved
  else Pin is now covered by a session
    BOB-->>CARD: Refuse with nearest stretches
    Note over BOB: No note write
    Note over CARD: Inline refusal<br/>Keep draft
  end
```

## saved-note-edits

```yaml
anchor: |-
  Later fill or edit covers a pin → note kept, `covered`, muted, never
question: |-
  What happens to saved gap notes when ledger edits split, merge, or cover their gaps?
illustrates: |-
  A split keeps the note on the pin's piece, a merge lets both pins partition the gap, and a covered pin keeps its note muted.
caption: Splits keep notes with their pins; merges retain both pins; covered notes stay muted, never moved or deleted.
review: "743.031x342 px, fit 87.9%; question, source trace, labels, arrowheads, alternative-edit paths, and visual checks passed; 0 visual revisions"
```

```mermaid
---
title: "Proposed: how do saved notes survive ledger edits?"
accTitle: "Saved gap notes after split, merge, and cover"
accDescr: "A saved note follows the piece containing its pin after a split. When two noted gaps merge, both pins partition the merged gap. A covered pin is retained and muted, never moved or deleted."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 16
    wrappingWidth: 200
---
flowchart TD
  SAVED["`**Saved gap notes**<br/>Pins attach to gaps`"]
  SPLIT["`**Gap split**<br/>Pin's piece keeps note`"]
  MERGED["`**Gaps merged**<br/>Both pins partition gap`"]
  COVERED["`**Pin covered**<br/>Keep note; show muted`"]
  SAVED -.->|"Fill splits gap;<br/>pin stays uncovered"| SPLIT
  SAVED -.->|"Session deleted;<br/>noted gaps merge"| MERGED
  SAVED -.->|"Fill or edit<br/>covers pin"| COVERED
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class SAVED focus
  class SPLIT,MERGED outcome
  class COVERED muted
  class SAVED,SPLIT,MERGED,COVERED proposed
```
