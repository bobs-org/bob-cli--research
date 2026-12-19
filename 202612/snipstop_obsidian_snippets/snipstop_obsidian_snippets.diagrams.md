# Diagram proposals: Snipstop Snippets in Obsidian: Consolidated Critique, Architecture, and UX Design

The swarm linker decides which proposals to publish. Each diagram restates only what the source report says.

```yaml
source: research:202612/snipstop_obsidian_snippets/snipstop_obsidian_snippets__final.md
producer: research.7a.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 4 of 4 Mermaid diagrams"
```

## tab-inside-a-field

```yaml
anchor: |-
  with a collapsed caret *inside* a Snipstop field expands `d0` to today's date
question: |-
  Why does Tab advance past selected `ta` but expand `d0` typed inside a field?
illustrates: |-
  Bob Ledger Tools yields to Bob Snippets for selected text, while a date expansion at a caret causes Bob Snippets to update the outer field positions.
caption: "In the proposal, Tab advances past selected `ta`, while `d0` at the caret expands to today’s date and remaps the outer fields."
review: "498.461×516 px, fit 100.0%, question and visual checks passed, 0 revisions"
```

```mermaid
---
title: "How would Tab work inside a Snipstop field?"
accTitle: "How would Tab work inside a Snipstop field?"
accDescr: "In the proposal Bob Ledger Tools yields on a selected default. After d0 at a caret it expands the date and Bob Snippets remaps the outer fields."
config:
  flowchart:
    rankSpacing: 28
    nodeSpacing: 40
    wrappingWidth: 250
---
flowchart TD
  KEY{{"`**What does Tab see?**`"}}
  SKIP["`**Bob Ledger Tools**<br/>Skips selected text`"]
  DATE["`**Bob Ledger Tools**<br/>Inserts today’s date`"]
  NEXT["`**Bob Snippets**<br/>Advances or exits`"]
  MAP["`**Bob Snippets**<br/>Updates outer field positions`"]
  KEY -.->|"Default ta selected"| SKIP
  KEY -.->|"Caret after d0"| DATE
  SKIP -.->|"Tab passes through"| NEXT
  DATE -.->|"Text changes"| MAP
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class KEY decision
  class SKIP,DATE focus
  class NEXT,MAP outcome
  class KEY,SKIP,DATE,NEXT,MAP proposed
```

## catalog-failures

```yaml
anchor: |-
  failed strict checks or malformed exports retain the last-good snapshot
question: |-
  Which snippets would remain available after a missing file, a failed reload or an unresolved token?
illustrates: |-
  The proposed loader distinguishes a missing executable or catalog from a failed reload and from unresolved tokens in individual entries.
caption: "The proposal keeps the last valid catalog after a failed reload and skips individual unresolved entries in an otherwise valid export."
review: "623.231×736 px, fit 100.0%, question and visual checks passed, 1 revision"
```

```mermaid
---
title: "What would stay available after a catalog reload?"
accTitle: "What would stay available after a catalog reload?"
accDescr: "The proposed plugin falls back to the em dash if Snipstop or its catalog is missing. Invalid reloads preserve the previous snapshot. In valid exports it skips only entries with unresolved variables or calls."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 14
    wrappingWidth: 250
---
flowchart TD
  FOUND{{"`**Snipstop and file found?**`"}}
  VALID{{"`**Check and export valid?**`"}}
  ENTRY{{"`**Unresolved tokens?**`"}}
  DASH["`**Em dash fallback**<br/>If direct Tab is on`"]
  STALE["`**Stale catalog**<br/>Keep last good copy`"]
  SKIP["`**Skip this entry**<br/>Record only the count`"]
  KEEP["`**Include this entry**<br/>Index for lookup`"]
  FOUND -.->|"No"| DASH
  FOUND -.->|"Yes, run strict check"| VALID
  VALID -.->|"Yes, per entry"| ENTRY
  VALID -.->|"No"| STALE
  ENTRY -.->|"Yes, variable or call"| SKIP
  ENTRY -.->|"No"| KEEP
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class FOUND,VALID,ENTRY decision
  class STALE,SKIP risk
  class DASH,KEEP outcome
  class FOUND,VALID,ENTRY,STALE,SKIP,DASH,KEEP proposed
```

## vim-left-boundary

```yaml
anchor: |-
  steps the cursor 1 character left
question: |-
  Why would Esc pause the session even if Vim moves the cursor just outside the snippet?
illustrates: |-
  The proposed one-character margin keeps the session paused when Vim steps left from the snippet start on the same line.
caption: "With one character of grace on the same line, Esc at the snippet start can enter Normal mode without losing the fields."
review: "510.375×694 px, fit 100.0%, question and visual checks passed, 0 revisions"
```

```mermaid
---
title: "Why allow one character of grace in Vim?"
accTitle: "Why allow one character of grace in Vim?"
accDescr: "At the snippet start, Escape can move the cursor one character left on the same line. Without grace the session would clear. The proposal counts that position as inside and shows a dimmed status indicator."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 44
    wrappingWidth: 250
---
flowchart TD
  FIRST["`**Vim Insert mode**<br/>First field at snippet start`"]
  STEP["`**Vim Normal mode**<br/>One character before snippet`"]
  OUT["`**Outside the snippet**<br/>Session would clear early`"]
  IN["`**Still inside**<br/>Session pauses instead`"]
  HINT["`**Dimmed status**<br/>Esc clear`"]
  FIRST -->|"Esc steps left on this line"| STEP
  STEP -.->|"Without grace"| OUT
  STEP -.->|"Proposed one-character grace"| IN
  IN -.->|"Shows"| HINT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class FIRST,STEP focus
  class OUT risk
  class IN,HINT outcome
  class IN,HINT proposed
```

## picker-destination

```yaml
anchor: |-
  revalidates that the target note and range are still intact
question: |-
  When would the picker refuse a picker-only snippet, and where would it insert one safely?
illustrates: |-
  The proposed picker accepts triggers excluded from direct Tab but still checks the original note, saved range, code fences and frontmatter before editing.
caption: "Even picker-only snippets need a safe, unchanged destination before they can replace a selection or appear at the saved caret."
review: "600.137×912 px, fit 97.9%, question and visual checks passed, 1 revision"
```

```mermaid
---
title: "When would the picker refuse to insert text?"
accTitle: "When would the picker refuse to insert text?"
accDescr: "Choosing h or x bypasses direct Tab restrictions. A changed note prevents insertion. Structural protections still apply before an explicit selection is replaced or text is inserted at the saved caret."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 250
---
flowchart TD
  PICK["`**Picker-only snippets**<br/>Choose h or x`"]
  TARGET{{"`**Note and range intact?**`"}}
  STRUCT{{"`**Fence or frontmatter?**`"}}
  SEL{{"`**Selection saved?**`"}}
  CHANGED["`**Refuse insertion**<br/>Show inline message`"]
  STOP["`**Protected text**<br/>Block insertion`"]
  REPLACE["`**Replace text**<br/>Use saved range`"]
  INSERT["`**Insert text**<br/>Use saved caret`"]
  PICK -.->|"Enter, Tab or click"| TARGET
  TARGET -.->|"No, note changed"| CHANGED
  TARGET -.->|"Yes"| STRUCT
  STRUCT -.->|"No"| SEL
  STRUCT -.->|"Yes"| STOP
  SEL -.->|"Yes"| REPLACE
  SEL -.->|"No"| INSERT
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class TARGET,STRUCT,SEL decision
  class PICK,REPLACE,INSERT outcome
  class CHANGED,STOP risk
  class TARGET,STRUCT,SEL,PICK,REPLACE,INSERT,CHANGED,STOP proposed
```
