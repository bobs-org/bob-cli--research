# Diagram proposals: Capture panel version identity

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/capture_panel_version_identity/capture_panel_version_identity__final.md
producer: research.97.image
check: "mmdc 12.0.0 (Puppeteer --no-sandbox) with the PDF-mirroring config rendered 2 of 2 Mermaid diagrams"
```

## stamp-placement

```yaml
anchor: |-
  read must live in the bin unit, *not* in `src/runner.rs`
question: |-
  Which compile-time stamp placement keeps commit-only rebuilds small?
illustrates: |-
  An option_env! read in the bin unit recompiles only that unit, while library placement or build-script output recreates the library rebuild cost.
caption: Read the stamp only in the bob binary; library or build-script placement brings library rebuilds back.
review: "670.859x588 px, fit 97.3%; question and visual checks passed; 0 revisions"
```

```mermaid
---
title: "Which stamp placement keeps rebuilds small?"
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 16
    wrappingWidth: 180
---
flowchart TD
  PLACE{{"`**Where is stamp read?**`"}}
  BIN["`**Proposed: main.rs**<br/>Bin-only option_env!`"]
  LIB["`**Library env!**<br/>Placement trap`"]
  SCRIPT["`**Git-aware build.rs**<br/>Rejected approach`"]
  SMALL["`**Only bob binary**<br/>Recompiles`"]
  AGAIN["`**Library rebuild**<br/>Cost returns`"]
  PACKAGE["`**Whole package**<br/>Library + four binaries`"]
  PLACE -.->|"proposed: bin unit"| BIN
  PLACE -->|"library unit"| LIB
  PLACE -->|"build script"| SCRIPT
  BIN -.->|"changed stamp invalidates"| SMALL
  LIB -->|"changed stamp invalidates"| AGAIN
  SCRIPT -->|"changed output invalidates"| PACKAGE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class PLACE decision
  class BIN,SMALL outcome
  class BIN,SMALL proposed
  class LIB,SCRIPT,AGAIN,PACKAGE risk
```

## app-lifetime

```yaml
anchor: |-
  a newer bundle replaces it on disk (restart picks up the new one).
question: |-
  What should the Mac app report after its bundle is replaced while it is running?
illustrates: |-
  The app keeps the identity read from Bundle.main for its process lifetime, so replacing the bundle on disk changes the reported build only after restart.
caption: The running app keeps its launch-time identity; a replacement bundle supplies a new identity only after restart.
review: "763x718 px, fit 85.6%; question and visual checks passed; 0 revisions"
```

```mermaid
---
title: "Proposed: which build does the running app name?"
config:
  sequence:
    actorMargin: 22
    diagramMarginX: 8
    messageMargin: 26
    noteMargin: 8
    width: 170
---
sequenceDiagram
  autonumber
  participant B as Bundle on disk
  participant A as Mac app process
  participant U as Title and Settings
  A->>B: At launch: read BobDisplayVersion
  B-->>A: Current build identity
  A->>U: Present current build
  opt Bundle replaced while app runs
    Note over B: New build on disk
    A->>U: Still present running build
  end
  opt After replacement, if app restarts
    A->>B: At launch: read BobDisplayVersion
    B-->>A: New build identity
    A->>U: Present new build
  end
```
