# Diagram proposals: Digit route scopes — capture completion for albums, notebooks, and prose

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/capture_digit_route_scopes/capture_digit_route_scopes__final.md
producer: research.8u.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams; retained the smoke-tested Puppeteer no-sandbox flag"
```

## unique-scope-proof

```yaml
anchor: |-
  matching row counted across the scope's full pre-truncation domain, proved by
question: |-
  When may an eligible scoped query auto-expand, and when must the menu remain?
illustrates: |-
  Bob proves exactly one word-boundary match across the full pre-truncation domain and reparses the replacement to the selected destination with no new diagnostic before auto-apply.
caption: |-
  Eligible live queries in unique mode need one stem or `_`/`-` segment prefix and a valid destination; either failure leaves the menu.
review: |-
  575.297x786 px, fit 100.0%; question, source trace and visual checks passed; 1 revision to scope the figure to the proof
```

```mermaid
---
title: "Proposed: does this scoped match qualify for expansion?"
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 14
    wrappingWidth: 260
---
flowchart TD
  COUNT["`**Count stem/segment prefixes**<br/>Case-insensitive, full scope`"]
  ONE{{"`**Exactly one match?**`"}}
  PROOF{{"`**Valid replacement?**<br/>Selected destination; no new diagnostic`"}}
  APPLY["`**Auto-apply**<br/>Use Bob's proven replacement`"]
  MENU["`**Keep scoped menu**<br/>Choose with Tab or Return`"]
  COUNT -.->|Before truncation| ONE
  ONE -.->|Yes| PROOF
  ONE -.->|No| MENU
  PROOF -.->|Yes| APPLY
  PROOF -.->|No| MENU
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class ONE,PROOF decision
  class COUNT focus
  class APPLY,MENU outcome
```

## mac-scope-deferral

```yaml
anchor: |-
  answers route keystrokes from its cached
question: |-
  Why must a scope parse span make the Mac bypass its local route cache?
illustrates: |-
  A route_scope span makes cachedRouteCompletion defer to Bob so configured @1 receives album candidates instead of the local substring match for sase_blog_v1_draft.
caption: |-
  The proposed parse span redirects configured @1 from the Mac’s local substring filter to Bob’s album candidates; bare @1 never auto-expands.
review: |-
  681.594x745 px, fit 95.8%; question, source trace and visual checks passed; 0 revisions
```

```mermaid
---
title: "Why must the Mac see the scope parse span?"
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 16
    wrappingWidth: 200
---
flowchart TD
  subgraph TODAY["Today: @1 uses the cached route filter"]
    M0["`**Mac route completion**<br/>Query: @1`"]
    C0["`**Candidates**<br/>Local substring filter`"]
    R0["`**Result**<br/>sase_blog_v1_draft`"]
    M0 -->|Filters cached routes| C0
    C0 -->|Matches 1 in v1| R0
  end
  subgraph PROPOSED["Proposed: configured @1, grammar 44"]
    P1["`**Bob parse**<br/>Returns route_scope span`"]
    M1["`**Mac route completion**<br/>Bypasses local route cache`"]
    C1["`**Candidates**<br/>Bob filters to albums`"]
    R1["`**Result**<br/>Scoped menu; no bare-digit expansion`"]
    P1 -.->|Tells Mac to defer| M1
    M1 -.->|Requests Bob completion| C1
    C1 -.->|Returns album rows| R1
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class M0,C0,R0 muted
  class P1,M1,C1 focus
  class R1 outcome
  style TODAY fill:none,stroke:#6B7280
  style PROPOSED fill:none,stroke:#3B78C2
```

## notebook-overtype

```yaml
anchor: |-
  After an album expansion the record menu opens, and typed letters there
question: |-
  When should the app absorb remaining letters after expansion?
illustrates: |-
  Overtype absorbs remaining stem letters only for notebook prefix matches; album, prose and non-prefix boundary matches leave subsequent input unabsorbed.
caption: |-
  Only notebook matches at the stem start absorb remaining letters; album record queries, prose section queries and boundary matches remain unabsorbed.
review: |-
  792.374x634 px, fit 82.4%; question, source trace and visual checks passed; 0 revisions
```

```mermaid
---
title: "Proposed: when are remaining stem letters absorbed?"
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 200
---
flowchart TD
  MATCH{{"`**Matched at stem start?**`"}}
  KIND{{"`**Which route kind?**`"}}
  BOUNDARY["`**Segment-start match**<br/>No overtype absorption`"]
  NOTEBOOK["`**Notebook route finished**<br/>Absorb remaining stem letters`"]
  ALBUM["`**Album record menu opens**<br/>No overtype absorption`"]
  PROSE["`**Prose section menu opens**<br/>No overtype absorption`"]
  MATCH -.->|No: boundary segment only| BOUNDARY
  MATCH -.->|Yes| KIND
  KIND -.->|Notebook| NOTEBOOK
  KIND -.->|Album| ALBUM
  KIND -.->|Prose| PROSE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class MATCH,KIND decision
  class NOTEBOOK outcome
  class BOUNDARY,ALBUM,PROSE muted
```
