# Diagram proposals: Why Bob Feels Slow in Obsidian on the MacBook — Consolidated Findings

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202611/bob_obsidian_mac_latency/bob_obsidian_mac_latency__final.md
producer: research.6v.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 2 of 2 Mermaid diagrams"
```

## incremental-cache

```yaml
anchor: |-
  One content-keyed `(path, mtime_ns, size)` store of parsed per-note
question: |-
  What would a shared incremental cache avoid redoing?
illustrates: |-
  A shared incremental vault cache would stat the vault and re-parse only changed notes, letting unchanged notes reuse parsed per-note facts.
caption: "The proposed cache still stats the vault; each note either reuses unchanged facts or takes the read-and-parse branch."
review: "810.125×767 px, fit 80.6%; question, source trace and visual checks passed; 1 visual revision"
```

```mermaid
---
title: "What would a shared cache avoid redoing?"
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 16
    wrappingWidth: 180
---
flowchart TB
  subgraph PROP["Proposed · shared cache"]
    direction TB
    PSCAN["`**Vault scan**<br/>Stat note metadata`"]
    CHANGED{{"`**Note changed?**`"}}
    PPARSE["`**Parse notes**<br/>Read changed files`"]
    PCACHE["`**Cached facts**<br/>Reuse unchanged entries`"]
    PFACT["`**Parsed facts**<br/>Changed or cached`"]
    PSCAN -.->|compare cache key| CHANGED
    CHANGED -.->|Yes| PPARSE
    CHANGED -.->|No| PCACHE
    PPARSE -.->|produce| PFACT
    PCACHE -.->|reuse| PFACT
  end
  subgraph TODAY["Today · uncached commands"]
    direction TB
    TSCAN["`**Vault scan**<br/>Enumerate notes`"]
    TPARSE["`**Parse notes**<br/>Read every file`"]
    TFACT["`**Parsed facts**<br/>Rebuilt each invocation`"]
    TSCAN -->|read all| TPARSE
    TPARSE -->|produce| TFACT
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class TSCAN,TPARSE,TFACT focus
  class PSCAN,PPARSE,PCACHE,PFACT outcome
  class CHANGED decision
  class PSCAN,PPARSE,PCACHE,PFACT,CHANGED proposed
  style TODAY fill:none,stroke:#3B78C2
  style PROP fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

## lock-contention

```yaml
anchor: |-
  LaunchAgent holds `bob_sync.lock` for its whole cycle
question: |-
  How can vault sync delay reconciliation?
illustrates: |-
  Vault-sync holds bob_sync.lock across its git cycle and network calls, so an overlapping reconcile can back off before acquiring the lock and scanning.
caption: "When sync holds the shared lock, reconcile backs off; after acquiring it, reconcile scans under the lock. Illustrative overlap, not scaled timing."
review: "675×754 px, fit 96.7%; question, source trace and visual checks passed; 0 revisions"
```

```mermaid
---
title: "How can vault sync delay reconciliation?"
config:
  sequence:
    actorMargin: 25
    noteMargin: 8
    messageMargin: 25
    diagramMarginX: 8
---
sequenceDiagram
  autonumber
  participant S as Vault sync
  participant L as Shared lock
  participant R as Reconcile
  S->>L: Acquire bob_sync.lock
  L-->>S: Acquired
  Note over S,L: Held across the git cycle,<br/>including network ls-remote
  R->>L: Try to acquire during sync
  L-->>R: Busy
  Note over R: Jittered retries<br/>Ceilings: 2–30 s<br/>Wait budget: up to 120 s
  S->>L: Release after git cycle
  R->>L: Retry
  L-->>R: Acquired
  R->>R: Scan while holding lock
```
