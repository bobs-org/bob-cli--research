# Diagram proposals: Linking Reference Notes and PDFs to SASE Agent Sidecar Pages

The swarm linker can place or omit these proposals. Each figure restates the source report.

```yaml
source: research:202612/ref_agent_sidecar_links/ref_agent_sidecar_links__final.md
producer: research.9n.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## queued-agent-credit

```yaml
anchor: |-
  This lets `bob ref scan` and `bob ref sync` round-trip both keys cleanly from the PDF page-1 marker
question: |-
  How would a queued PDF keep its agent credit?
illustrates: |-
  For both new and overwritten Markdown reports, Bob would display the credit in the title and store it in the page 1 marker for later scans.
caption: After the capture hook exits, Bob could still read the agent credit from the queued PDF’s page 1 marker.
review: "513.297×782 px, fit 100.0%, question answered by the marker path, clear labels and separate arrowheads, 1 revision"
```

```mermaid
---
title: "How would a queued PDF keep its agent credit?"
accDescr: "For either fresh Markdown or an overwrite, Bob would render the credit and store it in the PDF marker. A later scan reads the marker even after the hook exits."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 22
    wrappingWidth: 240
---
flowchart TD
  NEW["`**New Markdown report**<br/>Use supplied credit`"]
  OVER["`**Markdown overwrite**<br/>Replace or inherit credit`"]
  PAIR["`**Credit from either path**<br/>Name and optional URL`"]
  TITLE["`**Visible title badge**<br/>For the reader`"]
  MARK["`**Page 1 marker**<br/>For later intake`"]
  QUEUE["`**Queued PDF**<br/>Capture hook has exited`"]
  NOTE["`**Reference note**<br/>Credit in frontmatter`"]
  NEW -.-> PAIR
  OVER -.-> PAIR
  PAIR -.->|"Render in title"| TITLE
  PAIR -.->|"Store in PDF"| MARK
  MARK -.->|"If intake is delayed"| QUEUE
  QUEUE -.->|"Scan reads marker"| NOTE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class NEW,OVER,QUEUE muted
  class PAIR,MARK focus
  class TITLE,NOTE outcome
  class NEW,OVER,PAIR,TITLE,MARK,QUEUE,NOTE proposed
```

## stable-hook-batches

```yaml
anchor: |-
  whenever sidecar availability changes between initial dispatch and `reconcile_commit_file_hooks`
question: |-
  Why resolve the agent URL after the batch ID?
illustrates: |-
  Resolving the URL after hashing the captured events would keep the batch ID stable when hosting changes and preserve the matched run’s URL for replay.
caption: Keeping the URL out of the batch ID would prevent a change in hosting from triggering the same hook twice.
review: "688.953×505 px, fit 94.8%, side-by-side comparison answers the question, clear conditional labels and arrows, 0 revisions"
```

```mermaid
---
title: "Why resolve the agent URL after the batch ID?"
accDescr: "If hosting availability changes before reconciliation, hashing an event with the URL could trigger a duplicate hook. The proposal keeps the event stable and saves the URL with the matched run for replay."
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 24
    wrappingWidth: 245
---
flowchart TB
  subgraph RISK["Risk of hashing the URL"]
    direction TB
    WITH["`**Captured event**<br/>Includes the agent URL`"]
    DRIFT["`**Batch ID**<br/>May change for one commit`"]
    DUP["`**Reconciliation**<br/>May dispatch the hook twice`"]
    WITH -.->|"If hosting changes"| DRIFT
    DRIFT -.->|"If the ID differs"| DUP
  end
  subgraph SAFE["Proposed order"]
    direction TB
    WITHOUT["`**Captured event**<br/>Excludes the agent URL`"]
    STABLE["`**Batch ID**<br/>Stable across hosting changes`"]
    SAVED["`**Matched run**<br/>Saves resolved URL for replay`"]
    WITHOUT -.->|"Hash unchanged event"| STABLE
    STABLE -.->|"Then resolve locally"| SAVED
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class WITH,WITHOUT focus
  class DRIFT,DUP risk
  class STABLE,SAVED outcome
  class WITHOUT,STABLE,SAVED proposed
  style RISK fill:none,stroke:#C0392B
  style SAFE fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

## repeated-agent-url

```yaml
anchor: |-
  preventing an identical body citation on page 4 from falsely mapping to page 1
question: |-
  How would Bob match a repeated agent URL?
illustrates: |-
  When the title link and a page 4 citation share a URL, Bob would exclude the title link from numbering and skip it once during page lookup.
caption: Bob would number only the body citation and skip the title link during lookup, keeping the citation on page 4.
review: "531.375×670 px, fit 100.0%, parallel paths answer the question, readable labels and no crossings, 1 revision"
```

```mermaid
---
title: "How would Bob match a repeated agent URL?"
accDescr: "In the proposed PDF, the generated title link and an authored citation have the same URL. Only the citation is numbered. Skipping the title occurrence during page matching keeps the citation on page 4."
config:
  flowchart:
    rankSpacing: 25
    nodeSpacing: 26
    wrappingWidth: 225
---
flowchart TB
  URI["`**One agent URL**<br/>Two links in the PDF`"]
  PILL["`**Page 1**<br/>Generated title link`"]
  BODY["`**Page 4**<br/>Authored citation`"]
  OUT["`**Outside the catalog**<br/>No body link number`"]
  IN["`**In the catalog**<br/>Original body link number`"]
  PASS["`**Skip once**<br/>Ignore the title occurrence`"]
  KEEP["`**Keep page 4**<br/>Match the body citation`"]
  URI -.->|"In the title"| PILL
  URI -.->|"In the body"| BODY
  PILL -.->|"Numbering"| OUT
  BODY -.->|"Numbering"| IN
  OUT -.->|"Page lookup"| PASS
  IN -.->|"Page lookup"| KEEP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class URI,PILL,BODY focus
  class OUT,PASS muted
  class IN,KEEP outcome
  class PILL,BODY,OUT,IN,PASS,KEEP proposed
```
