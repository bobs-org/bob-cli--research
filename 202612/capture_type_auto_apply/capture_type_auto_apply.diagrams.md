# Diagram proposals: Unique-prefix task-type expansion in the capture panel (`#`, `=`, `x=`)

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/capture_type_auto_apply/capture_type_auto_apply__final.md
producer: research.73.image
check: "mmdc 12.0.0 with Puppeteer --no-sandbox and the PDF-mirroring config rendered 2 of 2 Mermaid diagrams; the negative parse probe failed as expected"
```

## auto-apply-eligibility

```yaml
anchor: |-
  decoded query is a non-empty, unquoted, strict-or-completing prefix of **exactly one**
question: |-
  When may bob offer automatic expansion for an eligible typed prefix?
illustrates: |-
  The logical eligibility test shows that bob offers auto_apply only for one visible configured type with no contextual prefix blocker and a replacement that re-parses to the same field and type.
caption: For eligible typed prefixes, one visible configured match, no contextual conflict and a successful re-parse permit an auto_apply offer.
review: "754.78×1002 px, fit 86.5%; question, source trace, labels, arrows and visual checks passed; 1 revision, 2 look rounds."
```

```mermaid
---
title: "Proposed: when may bob offer auto_apply?"
config:
  flowchart:
    rankSpacing: 10
    nodeSpacing: 12
    wrappingWidth: 240
---
flowchart TD
  UNIQUE{{"`**One configured match?**<br/>Prefix only`"}}
  HIDDEN{{"`**Hidden type?**`"}}
  BLOCK{{"`**Conflicting prefix?**`"}}
  PARSE{{"`**Same field and type?**<br/>Re-parse replacement`"}}
  MENU["`**Keep the menu**<br/>No automatic expansion`"]
  OFFER["`**Offer auto_apply**<br/>Existing replacement, no lead`"]
  UNIQUE -.->|"Zero or multiple"| MENU
  UNIQUE -.->|"Exactly one"| HIDDEN
  HIDDEN -.->|"Yes"| MENU
  HIDDEN -.->|"No"| BLOCK
  BLOCK -.->|"#: clock tag<br/>= or x=: other Today name"| MENU
  BLOCK -.->|"No competing prefix"| PARSE
  PARSE -.->|"No"| MENU
  PARSE -.->|"Yes"| OFFER
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class UNIQUE,HIDDEN,BLOCK,PARSE decision
  class OFFER outcome
  class MENU muted
  class UNIQUE,HIDDEN,BLOCK,PARSE,OFFER,MENU proposed
```

## pending-return-safety

```yaml
anchor: |-
  draft, caret, and request generation still match, so stale results drop harmlessly;
question: |-
  How do stale responses and a pending Return avoid changing or submitting the wrong draft?
illustrates: |-
  Generation-tagged application drops stale responses, while the submit guard resolves or re-requests an in-flight expansion before a held Return can capture.
caption: Stale replies leave the draft intact; a held Return resolves expansion before capture, and expansion alone never submits.
review: "644.5×1008 px, fit 88.6%; question, source trace, labels, arrows and visual checks passed; 1 revision, 2 look rounds."
```

```mermaid
---
title: "Proposed: how is a fast Return kept safe?"
config:
  sequence:
    actorMargin: 30
    messageMargin: 22
    boxMargin: 7
    width: 135
    height: 45
    mirrorActors: false
---
sequenceDiagram
  autonumber
  participant T as Typist
  participant M as Mac capture panel
  participant B as bob
  T->>M: Type eligible =f
  M->>B: capture-complete<br/>No debounce
  opt Return while pending
    T->>M: Return
    M->>M: Hold submission
  end
  B-->>M: auto_apply response
  alt Draft, caret, generation match
    M->>M: Apply replacement<br/>Edit draft only
  else Response is stale
    M->>M: Drop response<br/>Preserve current draft
  end
  opt Return is held
    M->>M: Resolve or re-request<br/>before capture
    M->>B: capture resolved draft
  end
```
