# Diagram proposals: Capture `%f` and the `%` how-family

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202611/capture_percent_how_family/capture_percent_how_family__final.md
producer: research.6t.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 2 of 2 Mermaid diagrams; pinned CLI with Puppeteer --no-sandbox"
```

## legacy-retirement-routing

```yaml
anchor: |-
  Retired spellings are recognized **only in their formerly valid positions** and report
question: |-
  Which old spellings trigger teaching errors, and which text stays prose?
illustrates: |-
  For the shown unescaped schedule, snooze, and dollar forms, former marker position and the configured priority range select teaching errors or literal prose through alternative routes.
caption: Proposed retirement protects old marker positions with teaching errors while releasing larger dollar amounts and decimals to prose.
review: "667.08x880 px, fit 97.9%; question, visual, and source checks passed; 0 visual revisions; excludes never-valid bare s: and other malformed forms"
```

```mermaid
---
title: "Proposed: how are old markers retired?"
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 18
    wrappingWidth: 200
---
flowchart TD
  POS{{"`**Formerly valid position?**`"}}
  FORM{{"`**Which old form?**`"}}
  RANGE{{"`**Bare or configured level?**`"}}
  PROSE["`**Literal prose**<br/>Preserve the text`"]
  ERROR["`**Teaching error**<br/>Offer canonical % rewrite`"]
  POS -.->|"No: outside old marker position"| PROSE
  POS -.->|"Yes: trailing marker region"| FORM
  FORM -.->|"s:N or z:when"| ERROR
  FORM -.->|"Dollar token"| RANGE
  RANGE -.->|"Yes: bare $ or configured $N"| ERROR
  RANGE -.->|"Above range or decimal"| PROSE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class POS,FORM,RANGE decision
  class PROSE outcome
  class ERROR risk
  class POS,FORM,RANGE,PROSE,ERROR proposed
```

## mac-completion-exchange

```yaml
anchor: |-
  Accepting `%f`/`%s`/`%p` inserts the already-valid default token with a continuation
question: |-
  How can two-stage task completion work without Swift grammar changes?
illustrates: |-
  The existing Mac continuation path re-requests bob's directive rows after inserting a valid default, while incomplete %z opens the time picker with full-token replacements.
caption: Proposed task completion keeps the existing Mac protocol; bob supplies directive rows and live details for valid defaults and incomplete snooze tokens.
review: "655.5x803 px, fit 99.6%; question, visual, and source checks passed; 1 visual revision; one sequence-label parse correction before visual review"
```

```mermaid
---
title: "Proposed Mac completion"
config:
  sequence:
    actorMargin: 40
    width: 165
    messageMargin: 18
    mirrorActors: false
    wrap: true
---
sequenceDiagram
  autonumber
  participant MAC as Mac capture panel
  participant BOB as Bob CLI
  MAC->>BOB: capture-complete for bare %
  BOB-->>MAC: directive rows, with continuation support
  Note over MAC: On accepting a task directive
  alt %f, %s or %p
    MAC->>MAC: Insert valid default and<br/>move continuation cursor
  else %z
    MAC->>MAC: Insert incomplete %z with<br/>no trailing space
  end
  MAC->>BOB: capture-complete at the token cursor
  Note over BOB: Route %z partials to time candidates
  BOB-->>MAC: directive rows:<br/>full-token replacements + live details
```

