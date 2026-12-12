# Diagram proposals: Rendering indented paragraphs in prose notes

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/prose_paragraph_indent_rendering/prose_paragraph_indent_rendering__final.md
producer: research.6e.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 2 of 2 Mermaid diagrams"
```

## paragraph-context

```yaml
anchor: |-
  Trail-only blocks, footnote definitions, and comments
question: |-
  What changes or preserves the next body paragraph's indent?
illustrates: |-
  The classifier walks blocks with previous-block context, treating trail-only blocks, footnote definitions and comments as transparent when deciding whether the next body paragraph is flush or indented.
caption: Body paragraphs advance context; headings, callouts, lists and code reset it; transparent trail-only blocks, footnote definitions and comments preserve it.
review: "675.195x492 px, fit 96.7%; question, source trace and visual checks passed; 1 revision, 2 look rounds"
```

```mermaid
---
title: "Proposed: context for eligible body paragraphs"
---
stateDiagram-v2
  direction TB
  state "Flush next<br/>body paragraph" as FLUSH
  state "Indent next<br/>body paragraph" as INDENT
  [*] --> FLUSH: Note start
  FLUSH --> INDENT: Body paragraph / flush
  INDENT --> INDENT: Body paragraph / indent
  INDENT --> FLUSH: Heading, callout, list or code
  FLUSH --> FLUSH: Transparent block
  INDENT --> INDENT: Transparent block
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class FLUSH focus
  class INDENT outcome
  class FLUSH proposed
  class INDENT proposed
```

## source-derived-rendering

```yaml
anchor: |-
  Do **not** keep cross-callback "previous paragraph" state
question: |-
  How do both views derive indentation without relying on render order?
illustrates: |-
  Live Preview classifies the document buffer and Reading view classifies section source with its line range, so neither relies on render order and missing section info leaves Reading view flush.
caption: Both views derive paragraph roles from source; Reading view leaves paragraphs flush when section information is unavailable.
review: "811.719x683 px, fit 80.4%; question, source trace and visual checks passed; 0 revisions, 1 look round"
```

```mermaid
---
title: "Proposed: how do both views get context?"
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 170
---
flowchart TB
  subgraph LP["Live Preview · Bob Prose plugin"]
    BUFFER["`**Document buffer**<br/>Current source text`"]
    LPROLES["`**Paragraph classifier**<br/>Document-wide context`"]
    LPAINT["`**Line decorations**<br/>Indent and joined marker`"]
    BUFFER -.->|"Classify on construction,<br/>edits or gate changes"| LPROLES
    LPROLES -.->|"Apply line roles"| LPAINT
  end
  subgraph RV["Reading view · Bob Prose plugin"]
    INFO{{"`**Source section available?**`"}}
    RPROLES["`**Paragraph classifier**<br/>Section source and line range`"]
    RPAINT["`**Paragraph class**<br/>Indent eligible paragraphs`"]
    FLUSH["`**Leave flush**<br/>Missing source context`"]
    INFO -.->|"Yes: classify source,<br/>memoize on text"| RPROLES
    RPROLES -.->|"Tag paragraph elements"| RPAINT
    INFO -.->|"No"| FLUSH
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class BUFFER,LPROLES,RPROLES focus
  class INFO decision
  class LPAINT,RPAINT,FLUSH outcome
  class BUFFER,LPROLES,RPROLES,INFO,LPAINT,RPAINT,FLUSH proposed
  style LP fill:none,stroke:#3B78C2
  style RV fill:none,stroke:#3B78C2
```
