# Diagram proposals: Local links in `bob ref create` PDFs: land or print as text

The swarm linker chooses which figures to place. Each proposal restates the source report.

```yaml
source: research:202612/ref_pdf_local_links/ref_pdf_local_links__final.md
producer: research.9j.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 4 of 4 Mermaid diagrams"
```

## pdf-link-checks

```yaml
anchor: |-
  After XeLaTeX and before filing/stamping, walk the fresh PDF's annotations
question: |-
  What would happen to a bad PDF action in production and in tests, and could removing every link pass?
illustrates: |-
  The proposed link gate would remove a bad action and warn in production, while tests would fail on either a bad action or missing expected links.
caption: A bad action would trigger a warning before filing, and tests would also catch a PDF that lost its expected links.
review: "590.583×318 px, fit 100.0%. Question and visual checks passed. Both failure conditions and the production path are distinct. 0 revisions."
```

```mermaid
---
title: "What would fail the proposed PDF link checks?"
accDescr: "In production, bob would strip a bad PDF action and warn before filing. In tests, either a bad action or the loss of expected links would cause failure."
config:
  flowchart:
    rankSpacing: 32
    nodeSpacing: 24
    wrappingWidth: 260
---
flowchart TD
  BAD["`**Bad PDF action**<br/>A relative URL survives`"]
  LOST["`**Expected links missing**<br/>Even if all actions are gone`"]
  STRIP["`**Remove the bad action**<br/>Warn and continue filing`"]
  FAIL["`**Test fails**<br/>Either finding is enough`"]
  BAD -.->|"In production"| STRIP
  BAD -.->|"In tests"| FAIL
  LOST -.->|"In tests"| FAIL
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef proposed stroke-dasharray:5 3
  class BAD,LOST,FAIL risk
  class STRIP focus
  class BAD,LOST,STRIP,FAIL proposed
```

## screenshot-in-the-catalog

```yaml
anchor: |-
  `code_catalog.lua` records only targets with a scheme (`is_uri_target`)
question: |-
  Why does the catalog miss the broken screenshot link, and how would the Copy card and PDF agree?
illustrates: |-
  The catalog skips the relative screenshot path that reaches the PDF today, but rewriting it before cataloging would give the Copy card and PDF the same Obsidian link.
caption: Rewriting the screenshot link before cataloging would let the Copy card and PDF point to the same saved PNG.
review: "659.438×505 px, fit 99.0%. Question and visual checks passed. Today and proposed align at each stage. 1 revision."
```

```mermaid
---
title: "Why does the catalog miss the broken PNG link?"
accDescr: "Today a relative PNG path skips the catalog but reaches the PDF. The proposed rewrite would give the catalog and the PDF the same Obsidian link."
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 18
    wrappingWidth: 240
---
flowchart TD
  subgraph NEXT["Proposed"]
    direction TB
    P2["`**Screenshot link**<br/>Link to the saved PNG`"]
    C2["`**Catalog**<br/>Records the Obsidian link`"]
    PDF2["`**PDF**<br/>Uses the same link`"]
    P2 -.->|"Catalog the links"| C2
    C2 -.->|"Render the PDF"| PDF2
  end
  subgraph NOW["Today"]
    direction TB
    P["`**Screenshot link**<br/>Keep the relative path`"]
    C["`**Catalog**<br/>Skips paths without a scheme`"]
    PDF["`**PDF**<br/>Click gives error −50`"]
    P -->|"Catalog the links"| C
    C -->|"Render the PDF"| PDF
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class P,P2 focus
  class C,PDF risk
  class C2,PDF2 outcome
  class P2,C2,PDF2 proposed
  style NOW fill:none,stroke:#C0392B
  style NEXT fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

## reference-after-rename

```yaml
anchor: |-
  At click time it finds the reference whose `source_markdown` contains
question: |-
  How would a reference link survive a rename, and what would open if lookup or PDF access failed?
illustrates: |-
  The proposed handler would try the stable source hash before the reference ID, with either match leading to the PDF or note and two misses triggering a notice.
caption: A stable source hash would survive renames, and either match would open the PDF in Highlights or fall back to the note.
review: "585.287×912 px, fit 97.9%. Question and visual checks passed. Both matches, the note fallback and the missing reference notice are legible. 1 revision."
```

```mermaid
---
title: "How would a reference link survive a rename?"
accDescr: "The proposed handler checks the stable source hash first and the reference ID second. Either match opens the PDF in Highlights on macOS or falls back to the note."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 16
    wrappingWidth: 250
---
flowchart TD
  LINK["`**Proposed reference link**<br/>Stable hash and fallback ID`"]
  HASH{{"`**Source hash matches?**`"}}
  ID{{"`**Reference ID matches?**`"}}
  MAC{{"`**PDF and macOS available?**`"}}
  MISS["`**Show notice**<br/>Reference not found`"]
  READ["`**Open PDF**<br/>In Highlights`"]
  NOTE["`**Open note**<br/>In Obsidian`"]
  LINK -.->|"On click"| HASH
  HASH -.->|"No"| ID
  HASH -.->|"Yes"| MAC
  ID -.->|"No"| MISS
  ID -.->|"Yes"| MAC
  MAC -.->|"Yes"| READ
  MAC -.->|"No"| NOTE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class HASH,ID,MAC decision
  class LINK,READ,NOTE outcome
  class MISS risk
  class LINK,HASH,ID,MAC,MISS,READ,NOTE proposed
```

## existing-pdf-repairs

```yaml
anchor: |-
  only after Bryan reads the audit and approves
question: |-
  When could an existing PDF change, and what would happen to an unrecoverable link?
illustrates: |-
  The proposed audit and default dry run would leave PDFs unchanged, while an approved coordinated write would replace recoverable addresses and remove unusable actions.
caption: Only an approved write would change existing PDFs, repairing recoverable links and leaving unrecoverable targets and false autolinks as plain text.
review: "600.556×936 px, fit 95.4%. Question and visual checks passed. The two no-write routes and both repair outcomes are clear. 1 revision."
```

```mermaid
---
title: "When could an existing PDF change?"
accDescr: "The proposed audit is read-only. Even after approval, relinking defaults to a dry run. Only a coordinated write can repair a destination or remove a bad action."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 16
    wrappingWidth: 240
---
flowchart TD
  AUDIT["`**Proposed audit**<br/>Read-only PDF check`"]
  OK{{"`**Did Bryan approve?**`"}}
  MODE{{"`**Dry run?**<br/>Default for relinking`"}}
  HOLD["`**PDFs unchanged**<br/>No writes`"]
  TARGET{{"`**Recoverable link?**`"}}
  FIX["`**Relink**<br/>Change only the address`"]
  DROP["`**Remove action**<br/>Leave the text in place`"]
  AUDIT -.->|"After review"| OK
  OK -.->|"No"| HOLD
  OK -.->|"Yes"| MODE
  MODE -.->|"Yes"| HOLD
  MODE -.->|"No, coordinated write"| TARGET
  TARGET -.->|"Yes"| FIX
  TARGET -.->|"No, or false autolink"| DROP
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef proposed stroke-dasharray:5 3
  class OK,MODE,TARGET decision
  class AUDIT,HOLD focus
  class FIX,DROP outcome
  class AUDIT,OK,MODE,HOLD,TARGET,FIX,DROP proposed
```
