# Diagram proposals: Automatic Task Type Expansion in the Obsidian Type Selector

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/obsidian_task_type_expansion/obsidian_task_type_expansion__final.md
producer: research.9q.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## shortcut-eligibility

```yaml
anchor: |-
  hidden entries can never be the expansion target and receive no accelerator underline
question: |-
  When does a typed shortcut expand, and when does it stay a filter?
illustrates: |-
  The proposed picker checks active letter claims first, then counts even hidden types when deciding whether an unreserved prefix has a single visible target.
caption: "The picker accepts a claimed letter or an unreserved prefix whose sole match in the configured catalog is visible."
review: "578.401×982 px, fit 90.9%. Question and visual checks passed after 1 revision to shorten the decision path."
```

```mermaid
---
title: "Which shortcuts would the proposed picker expand?"
accTitle: "Proposed shortcut rules for a configured catalog"
accDescr: "A valid claimed letter wins first. Other queries need an unreserved prefix with exactly one match, which must be visible. Any failed prefix check leaves the text as a filter."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 18
    wrappingWidth: 240
---
flowchart TD
  CLAIM{{"`**Active letter claim?**`"}}
  RESERVED{{"`**Clock prefix or**<br/>**exact agent tag?**`"}}
  SOLE{{"`**One prefix match?**<br/>Count hidden types too`"}}
  VISIBLE{{"`**Is that match visible?**`"}}
  LETTER["`**Preview claimed type**<br/>c selects CHORE`"]
  PREFIX["`**Preview unique match**<br/>cl selects CLEAN`"]
  FILTER["`**Keep filtering**<br/>Any failed prefix check`"]
  CLAIM -.->|Yes| LETTER
  CLAIM -.->|No| RESERVED
  RESERVED -.->|No| SOLE
  RESERVED -.->|Yes| FILTER
  SOLE -.->|One| VISIBLE
  SOLE -.->|None or several| FILTER
  VISIBLE -.->|Yes| PREFIX
  VISIBLE -.->|No| FILTER
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class FILTER focus
  class CLAIM,RESERVED,SOLE,VISIBLE decision
  class LETTER,PREFIX outcome
  class CLAIM,RESERVED,SOLE,VISIBLE,LETTER,PREFIX,FILTER proposed
```

## default-or-clean

```yaml
anchor: |-
  leaving `Use default` pinned at row 0 whenever its prose contains the query letter.
question: |-
  Why does L select Use default today, and how would the proposed picker select CLEAN?
illustrates: |-
  The current picker matches the L in “default” after losing the shortcut, while the proposed picker keeps CLEAN’s claim and previews only CLEAN.
caption: "On the recorded task, Enter after L would restore inherited BUILD today and apply CLEAN under the proposal."
review: "563.391×649 px, fit 100.0%. Question and visual checks passed after 1 revision to put today’s behavior on the left."
```

```mermaid
---
title: "Why would L pick CLEAN instead of Use default?"
accTitle: "The L key on the recorded task in sase.md"
accDescr: "Today's picker drops the shortcut and matches the letter in default. The proposal keeps the shortcut and previews CLEAN. Pressing Enter would therefore have different effects."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 24
    wrappingWidth: 235
---
flowchart TD
  subgraph NEW["Proposed on sase.md"]
    direction TB
    KEPT["`**Catalog decoder**<br/>Keeps the L shortcut`"]
    CLAIM["`**Matching**<br/>CLEAN claims L`"]
    CLEAN["`**Selection**<br/>Only CLEAN appears`"]
    APPLY["`**Task type**<br/>Apply CLEAN`"]
    KEPT -.->|L checks shortcuts| CLAIM
    CLAIM -.->|Claim wins| CLEAN
    CLEAN -.->|If Enter is pressed| APPLY
  end
  subgraph TODAY["Today on sase.md"]
    direction TB
    LOST["`**Catalog decoder**<br/>Drops the L shortcut`"]
    PROSE["`**Matching**<br/>L appears in default`"]
    DEFAULT["`**Selection**<br/>Use default wins`"]
    RESET["`**Task type**<br/>Inherit BUILD from dev`"]
    LOST -->|L searches row text| PROSE
    PROSE -->|Original order| DEFAULT
    DEFAULT -->|If Enter is pressed| RESET
  end
  style TODAY fill:none,stroke:#C0392B
  style NEW fill:none,stroke:#2E7D4F
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class LOST,PROSE,KEPT,CLAIM focus
  class DEFAULT,RESET risk
  class CLEAN,APPLY outcome
  class KEPT,CLAIM,CLEAN,APPLY proposed
```

## local-lookup-and-parity

```yaml
anchor: |-
  `cargo test` and `test-ledger-tools-pomodoro-themes.cjs` both pass against byte-identical `vectors.json`
question: |-
  How can Obsidian resolve shortcuts locally and still follow Bob’s Capture rules?
illustrates: |-
  The proposed picker reads the cached catalog while Rust and JavaScript tests check their shortcut rules against identical examples.
caption: "Obsidian would resolve keystrokes locally, with identical test cases checking that JavaScript and Rust agree."
review: "713.375×649 px, fit 91.5%. Question and visual checks passed after 1 revision to narrow the two paths."
```

```mermaid
---
title: "How would local shortcuts stay in sync with Bob?"
accTitle: "Proposed catalog and shared test data paths"
accDescr: "Obsidian resolves keystrokes from a cached catalog. Bob's Rust and JavaScript tests use byte-identical expansion cases to check the same rules."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 12
    wrappingWidth: 210
---
flowchart TB
  subgraph CHECKS["Proposed tests"]
    direction TB
    VECTORS["`**bob-cli**<br/>Cases in vectors.json`"]
    RUST["`**Rust tests**<br/>Capture rules`"]
    PLUGIN["`**JavaScript tests**<br/>Local resolver`"]
    VECTORS -.->|Original file| RUST
    VECTORS -.->|Identical copy| PLUGIN
  end
  subgraph LIVE["Proposed runtime"]
    direction TB
    REPORT["`**bob-cli**<br/>Catalog and claims`"]
    CACHE["`**bob-ledger-tools**<br/>Last good catalog`"]
    JS["`**Local resolver**<br/>JavaScript lookup`"]
    STAGE["`**Task Card**<br/>Type preview`"]
    REPORT -.->|Decode and save| CACHE
    CACHE -.->|On typed input| JS
    JS -.->|Resolved type| STAGE
  end
  style CHECKS fill:none,stroke:#2E7D4F
  style LIVE fill:none,stroke:#3B78C2
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class CACHE,JS,STAGE focus
  class REPORT,VECTORS muted
  class RUST,PLUGIN outcome
  class CACHE,JS,STAGE,VECTORS,RUST,PLUGIN proposed
```
