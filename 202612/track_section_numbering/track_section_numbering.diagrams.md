# Diagram proposals: Numbered sections on generated track and subtrack pages

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/track_section_numbering/track_section_numbering__final.md
producer: research.86.image
check: "mmdc 12.0.0 (pinned npx; Puppeteer --no-sandbox) with the PDF-mirroring config rendered 2 of 2 Mermaid diagrams"
```

## field-opt-in-safety

```yaml
anchor: |-
  With a field key, an old bob rejects the schema and
question: |-
  Why is a field-level opt-in safer on older hosts?
illustrates: |-
  The field-level opt-in holds an old host's track writes until upgrade, while an ignored album-level key causes unnumbered rewrites and cross-host ping-pong.
caption: "An unknown field key holds track writes until upgrade; an unknown album key permits cross-host numbering churn."
review: "516.664x740 px, fit 100.0%; question, source-trace, and visual checks passed; 1 revision"
```

```mermaid
---
title: "How does an old host handle the opt-in?"
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 24
    wrappingWidth: 220
---
flowchart TD
  KEY{{"`**Unknown key location?**`"}}
  IGNORE["`**Ignored key**<br/>Old host reads selectively`"]
  REJECT["`**Rejected schema**<br/>Old host fails closed`"]
  REWRITE["`**Unnumbered rewrites**<br/>Old host rewrites nightly`"]
  HOLD["`**Track writes held**<br/>Until the host upgrades`"]
  CHURN["`**Cross-host ping-pong**<br/>Numbered and unnumbered pages`"]
  KEY -->|"Album level: rejected option"| IGNORE
  KEY -.->|"Field level: proposed"| REJECT
  IGNORE -->|"permits"| REWRITE
  REWRITE -->|"causes"| CHURN
  REJECT -.->|"holds track writes"| HOLD
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class KEY decision
  class IGNORE,REWRITE,CHURN risk
  class REJECT,HOLD outcome
  class REJECT,HOLD proposed
```

## signed-page-refresh

```yaml
anchor: |-
  when the trailer version equals `TRACK_VERSION` *and* the link-blind digest verifies
question: |-
  Why does keeping TRACK_VERSION at 1 allow safe refreshes?
illustrates: |-
  Keeping TRACK_VERSION at 1 lets valid v1 pages classify Stale for the numbering refresh, while version mismatches or failed digest checks protect pages as Edited.
caption: "For signed v1 pages needing numbering, keeping version 1 permits refresh only when the digest verifies; either failed check protects the page."
review: "575.429x786 px, fit 100.0%; question, source-trace, and visual checks passed; 0 revisions"
```

```mermaid
---
title: "Why keep TRACK_VERSION at 1?"
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 22
    wrappingWidth: 220
---
flowchart TD
  PAGE["`**Existing signed v1 page**<br/>Numbering changes expected bytes`"]
  VERSION{{"`**Trailer version matches?**`"}}
  DIGEST{{"`**Own-content digest verifies?**`"}}
  STALE["`**Stale**<br/>Safe to rewrite`"]
  EDITED["`**Edited**<br/>Protected from rewriting`"]
  PAGE -->|"check signed page"| VERSION
  VERSION -->|"Yes: keep version 1"| DIGEST
  VERSION -->|"No: bump would reject v1"| EDITED
  DIGEST -->|"Yes"| STALE
  DIGEST -->|"No"| EDITED
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class PAGE,VERSION,DIGEST decision
  class STALE outcome
  class EDITED risk
```
