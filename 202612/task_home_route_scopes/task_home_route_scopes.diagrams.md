# Diagram proposals: Capture type filters `@4`–`@7`: four task-home route scopes

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/task_home_route_scopes/task_home_route_scopes__final.md
producer: research.8w.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams; Puppeteer --no-sandbox"
```

## scope-resolution

```yaml
anchor: |-
  inserts the ordinary bare route `stem` with no continuation
question: |-
  When does a scoped query become an ordinary route, and what happens if it is submitted unresolved?
illustrates: |-
  Either row acceptance or opt-in full-domain unique expansion turns a home scope into an ordinary route, while submitting an unresolved scope refuses every write.
caption: "Either selection or eligible unique expansion removes the scope; submitting unresolved blocks every write, including the rest of a batch."
review: "578.072x940 px, fit 95.0%; question, source and visual checks passed; 0 revisions"
```

```mermaid
---
title: "How do proposed home scopes resolve?"
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 190
---
flowchart TD
  QUERY["`**Scoped query**<br/>Filter still present`"]
  BARE{{"`**Bare digit?**`"}}
  UNIQUE{{"`**Unique expansion eligible?**`"}}
  MENU["`**Menu or empty state**<br/>No automatic expansion`"]
  ROUTE["`**Ordinary route**<br/>Filter removed`"]
  REFUSE["`**Refuse draft**<br/>Zero writes, including batches`"]
  QUERY -.->|Continue editing| BARE
  BARE -.->|Yes: never expand| MENU
  BARE -.->|No: query text| UNIQUE
  UNIQUE -.->|No| MENU
  UNIQUE -.->|Yes: opt-in, full-domain uniqueness| ROUTE
  MENU -.->|Accept a row| ROUTE
  QUERY -.->|Submit unresolved| REFUSE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class QUERY,MENU focus
  class BARE,UNIQUE,REFUSE decision
  class ROUTE outcome
```

## segment-overtype

```yaml
anchor: |-
  `@4monitor` expands at `@4mon` to `@sase_monitor` and the leftover `itor` appends,
question: |-
  How does the proposed overtype rule prevent a fast-typed segment match from creating the wrong note?
illustrates: |-
  The proposed continuation-less overtype rule absorbs the remaining itor after @4mon expands to @sase_monitor, preventing the misspelled route that would silently create a new note.
caption: "For continuation-less segment matches, case-insensitive character-equality absorption preserves the selected route; differing characters remain authored text."
review: "649.625x529 px, fit 100.0%; question, source and visual checks passed; 1 revision"
```

```mermaid
---
title: "How does proposed overtype protect fast typing?"
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 20
    wrappingWidth: 190
---
flowchart TD
  subgraph PROPOSAL["Proposed: continuation-less row"]
    D["`**Expansion at @4mon**<br/>@sase_monitor`"]
    E["`**Remaining itor**<br/>Matching characters absorbed`"]
    F["`**Route preserved**<br/>@sase_monitor`"]
    D -.->|Typing continues| E
    E -.->|No duplicate suffix| F
  end
  subgraph TODAY["New scope: without segment protection"]
    A["`**Expansion at @4mon**<br/>@sase_monitor`"]
    B["`**Remaining itor**<br/>Appended to route`"]
    C["`**New note**<br/>sase_monitoritor.md`"]
    A -->|Typing continues| B
    B -->|Capture silently creates| C
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class A,D focus
  class B,C risk
  class E,F outcome
  class D,E,F proposed
  style TODAY fill:none,stroke:#C0392B
  style PROPOSAL fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

## safe-enablement

```yaml
anchor: |-
  An older bob reads `4: leaf` as
question: |-
  What must pass before mappings are enabled, and what failure does that gate prevent?
illustrates: |-
  Per-host capability probes gate enablement because an older bob skips unknown kinds, leaves the digit unreserved, and can treat @4foo as an ordinary route that creates a note.
caption: "Enable mappings after every host proves the expected kind, label, and unresolved-draft refusal; older binaries can otherwise mint 4foo.md."
review: "470.219x964 px, fit 92.6%; question, source and visual checks passed; 1 revision"
```

```mermaid
---
title: "Proposed gate for enabling digits 4–7"
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 16
    wrappingWidth: 220
---
flowchart TD
  PROBE["`**Probe released bob**<br/>Each host’s resolved executable`"]
  CHECK{{"`**Kind, label, refusal pass?**`"}}
  ENABLE["`**Enable mappings**<br/>Digits 4–7`"]
  HOLD["`**Do not enable**<br/>A host has not passed`"]
  SKIP["`**Unknown kinds skipped**<br/>Digit stays unreserved`"]
  MINT["`**Ordinary @4foo**<br/>Can create 4foo.md`"]
  PROBE -.->|"Temporary config<br/>+ fixture vault"| CHECK
  CHECK -.->|All hosts: yes| ENABLE
  CHECK -.->|Any host: no| HOLD
  HOLD -->|"If older bob gets<br/>new mappings anyway"| SKIP
  SKIP -->|Ordinary route fallback| MINT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class PROBE focus
  class ENABLE outcome
  class CHECK,HOLD,SKIP,MINT risk
```
