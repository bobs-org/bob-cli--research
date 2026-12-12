# Diagram proposals: Ten verified bug task beads for one sequential fix epic

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/task_bead_bug_fix_epic/task_bead_bug_fix_epic__final.md
producer: research.6i.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## reconcile-notes

```yaml
anchor: |-
  with an authored child note was wholly deleted by `bob task reconcile`, which reported
question: |-
  How should reconcile treat canceled-task links with and without authored notes?
illustrates: |-
  Reconcile currently deletes the complete list-item subtree; the proposed behavior preserves authored child notes, converts their link to plain text, and removes note-less bullets.
caption: "Proposed reconciliation preserves authored notes and turns their link into plain text; bullets without authored notes are still removed."
review: "786.688x635 px, fit 83.0%; question, source, labels, arrows, and visual checks passed; 2 visual revisions"
```

```mermaid
---
title: "Reconcile: what survives a canceled-task link?"
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 16
    wrappingWidth: 170
---
flowchart TD
  subgraph FUTURE["Proposed: preserve authored notes"]
    direction TB
    P["`**Canceled-task link**<br/>Bullet to reconcile`"]
    Q{{"`**Has authored notes?**`"}}
    KEEP["`**Keep authored notes**<br/>Link becomes plain text`"]
    DROP["`**Remove bullet**<br/>No authored notes`"]
    P -.->|proposed check| Q
    Q -.->|Yes| KEEP
    Q -.->|No| DROP
  end
  subgraph TODAY["Today: whole-subtree deletion"]
    direction TB
    A["`**Canceled-task link**<br/>Bullet with authored notes`"]
    B["`**Delete whole bullet**<br/>Authored notes disappear`"]
    A -->|reconcile removes| B
  end
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class A,B risk
  class P,Q decision
  class KEEP,DROP outcome
  class P,Q,KEEP,DROP proposed
  style TODAY fill:none,stroke:#C0392B
  style FUTURE fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

## gmail-partial-failure

```yaml
anchor: |-
  `not_found` error — the healthy row vanished. cld reproduced the same blanking; grk
question: |-
  What should happen when one Gmail thread is unreadable but another is healthy?
illustrates: |-
  One unreadable saved thread currently hides the healthy row; the recommended partial-success contract keeps healthy rows plus explicit per-row failures and exits 0.
caption: "For per-thread unavailability, the proposed contract keeps healthy rows, reports explicit row failures, and exits 0 on partial success."
review: "794.031x887 px, fit 82.2%; question, source, labels, arrows, and visual checks passed; 1 visual revision"
```

```mermaid
---
title: "One unreadable Gmail thread: what survives?"
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 16
    wrappingWidth: 170
---
flowchart TD
  subgraph FUTURE["Proposed: isolate thread unavailability"]
    P["`**Saved threads**<br/>One healthy, one unreadable`"]
    Q{{"`**Can this thread load?**`"}}
    GOOD["`**Healthy row**<br/>Keep readable data`"]
    BAD["`**Explicit row failure**<br/>Never invent zero messages`"]
    RESULT["`**Partial success; exit 0**<br/>Healthy rows plus failures`"]
    P -.->|proposed per-thread check| Q
    Q -.->|Yes| GOOD
    Q -.->|No: thread unavailable| BAD
    GOOD -.->|include both result types| RESULT
    BAD -.->|include both result types| RESULT
  end
  subgraph TODAY["Today: the reproduced failure"]
    A["`**Saved threads**<br/>One healthy, one unreadable`"]
    B["`**Thread lookup fails**<br/>404 propagates from row loop`"]
    C["`**Global error; exit 1**<br/>Healthy row disappears`"]
    A -->|listing encounters| B
    B -->|aborts listing| C
  end
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class A,B,C risk
  class P,Q,BAD decision
  class GOOD,RESULT outcome
  class P,Q,GOOD,BAD,RESULT proposed
  style TODAY fill:none,stroke:#C0392B
  style FUTURE fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

## today-mark-repaint

```yaml
anchor: |-
  is why it makes the ten: the Tasks plugin (8.6.0) replaces each task's list item after
question: |-
  How does Tasks remove Bob's Today mark, and when should Bob repaint?
illustrates: |-
  Tasks replaces the list item after Bob paints it and the skip guard prevents repainting; manual repaint restored the mark, supporting the proposed repaint after Tasks renders.
caption: "The proposed fix repaints after Tasks renders; acceptance requires the existing real-Obsidian regression check."
review: "553.5x750 px, fit 100.0%; question, source, labels, arrows, and visual checks passed; 1 visual revision; 1 parse correction"
```

```mermaid
---
title: "Why is the Today mark lost?"
config:
  sequence:
    actorMargin: 24
    messageMargin: 20
    noteMargin: 8
    diagramMarginX: 10
    wrap: true
    width: 150
---
sequenceDiagram
  autonumber
  participant B as Bob mark painter
  participant T as Tasks plugin
  participant R as Reading-view task row
  B->>R: Paint Today mark
  T->>R: Replace list item, copy drops mark
  alt Today: skip guard excludes Tasks-rendered rows
    Note over B,R: Nothing repaints, mark stays missing
    B->>R: Manual repaint in the repro
    Note over R: Mark visible on<br/>all three<br/>expected rows
  else Proposed: repaint after Tasks renders
    B-->>R: Repaint Today mark
    Note over B,R: Acceptance: existing real-Obsidian check<br/>passes without being weakened
  end
```
