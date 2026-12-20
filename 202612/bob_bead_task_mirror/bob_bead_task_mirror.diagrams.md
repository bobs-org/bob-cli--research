# Diagram proposals: Bob beads as faithful task mirrors — consolidated research (`sase_bob#^fix-sase-bob`)

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/bob_bead_task_mirror/bob_bead_task_mirror__final.md
producer: research.7d.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## missing-recording

```yaml
anchor: |-
  the now-empty note is replaced with the placeholder `·`
question: |-
  Why did the worker get a dot for the MP4 when a failed image export would have stopped the request?
illustrates: |-
  The comparison shows where bob-cli misses the recording and sase-bob erases it, alongside the proposed choice between attaching the MP4 and holding the draft.
caption: The proposed mirror would attach the recording or explain the hold. Today the bead can reach the worker with only a dot.
review: "777.714×564 px, fit 83.9%. Question and visual checks passed after 1 revision to align both paths side by side."
```

```mermaid
---
title: "Why did the bug recording become a dot?"
accDescr: "Today an image export failure stops the request, but an MP4 survives as text only until the bridge strips it. The proposed mirror attaches the recording or holds the draft."
config:
  layout: dagre
  flowchart:
    rankSpacing: 16
    nodeSpacing: 12
    wrappingWidth: 136
---
flowchart TB
  subgraph NOW["Today"]
    direction TB
    TYPE{{"`**Embed type?**`"}}
    FAIL["`**Hold**<br/>Export failed`"]
    MISS["`**bob-cli**<br/>Keeps raw text`"]
    STRIP["`**sase-bob**<br/>Erases embed`"]
    LOST["`**Bead created**<br/>Note is a dot`"]
    TYPE -.->|"Image fails"| FAIL
    TYPE -->|"MP4"| MISS
    MISS --> STRIP
    STRIP --> LOST
  end
  subgraph NEW["Proposed MP4 handling"]
    direction TB
    FOUND["`**bob-cli**<br/>Indexes MP4`"]
    IMPORT{{"`**Safe import?**`"}}
    OK["`**Bead created**<br/>video-1.mp4`"]
    HOLD["`**Draft held**<br/>Reason given`"]
    FOUND -.-> IMPORT
    IMPORT -.->|"Yes"| OK
    IMPORT -.->|"No"| HOLD
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class TYPE,MISS,STRIP,FOUND,IMPORT focus
  class FAIL,LOST,HOLD risk
  class OK outcome
  class FOUND,IMPORT,OK,HOLD proposed
  style NOW fill:none,stroke:#3B78C2
  style NEW fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

## attachment-visibility

```yaml
anchor: |-
  so a private bead store still yields private attachments
question: |-
  When could a mirror attachment go public automatically, stay private or be refused?
illustrates: |-
  The proposed rule for mirrors with standing owner authorization shows how hard refusals, store visibility and the text scan determine whether an attachment can go public.
caption: After safety checks, either verified media or text with a clean scan could publish automatically on a public store. Private attachments stay private.
review: "597.783×654 px, fit 100.0%. Question and visual checks passed after 1 revision to reduce label wrapping."
```

```mermaid
---
title: "When could a mirror attachment go public?"
accDescr: "Proposed rules for authorized mirrors. A hard refusal blocks the upload. Otherwise a private store keeps the attachment private, and a public store requires a clean scan for text."
config:
  layout: dagre
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 180
---
flowchart TD
  MIRROR["`**Proposed mirror**<br/>Authorized dispatch,<br/>claim or redo`"]
  CHECK{{"`**Hard refusal?**`"}}
  STOP["`**Block upload**<br/>Examples include<br/>mail and secrets`"]
  STORE{{"`**Bead store?**`"}}
  PRIVATE["`**Keep private**<br/>Match the bead`"]
  SCAN{{"`**Clean scan?**`"}}
  BLOCK["`**Block upload**<br/>No clean scan`"]
  PUBLIC["`**Publish**<br/>No approval gate`"]
  MIRROR -.-> CHECK
  CHECK -.->|"Yes"| STOP
  CHECK -.->|"No"| STORE
  STORE -.->|"Private"| PRIVATE
  STORE -.->|"Public, text"| SCAN
  STORE -.->|"Public, verified<br/>media"| PUBLIC
  SCAN -.->|"Yes"| PUBLIC
  SCAN -.->|"No or skipped"| BLOCK
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class CHECK,STORE,SCAN decision
  class MIRROR,PRIVATE,PUBLIC outcome
  class STOP,BLOCK risk
  class MIRROR,CHECK,STOP,STORE,PRIVATE,SCAN,BLOCK,PUBLIC proposed
```

## redact-or-hold

```yaml
anchor: |-
  Whatever the pipeline cannot mirror safely must become either a labelled placeholder
question: |-
  When would a labelled redaction suffice, and when would the mirror hold the draft?
illustrates: |-
  The proposed renderer can preserve display text for a redacted link, while missing snapshot fields and unresolved or unsupported local embeds require a hold.
caption: The proposal labels redacted link targets but holds the draft if required fields are missing or a local embed is unresolved or unsupported.
review: "621.035×624 px, fit 100.0%. Question and visual checks passed after 1 revision to shorten labels and tighten the branches."
```

```mermaid
---
title: "When would the proposed mirror hold a draft?"
accDescr: "The proposed renderer holds a draft when required fields are absent or a local embed cannot be resolved or supported. A redacted link destination instead gets a labelled placeholder."
config:
  layout: dagre
  flowchart:
    rankSpacing: 20
    nodeSpacing: 16
    wrappingWidth: 184
---
flowchart TD
  FIELDS{{"`**Required fields present?**`"}}
  OLD["`**Hold the draft**<br/>Bob lacks new fields`"]
  CASE{{"`**Which item?**`"}}
  LINK["`**Keep display text**<br/>Mark the redaction`"]
  FILE{{"`**Resolved and supported?**`"}}
  BAD["`**Hold the draft**<br/>Unresolved or<br/>unsupported file`"]
  VERIFY["`**Check the file**<br/>Verify by type`"]
  FIELDS -.->|"No"| OLD
  FIELDS -.->|"Yes"| CASE
  CASE -.->|"Redacted link target"| LINK
  CASE -.->|"Local embed"| FILE
  FILE -.->|"No"| BAD
  FILE -.->|"Yes"| VERIFY
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class FIELDS,CASE,FILE decision
  class LINK,VERIFY outcome
  class OLD,BAD risk
  class FIELDS,OLD,CASE,LINK,FILE,BAD,VERIFY proposed
```
