# Diagram proposals: Ranked task beads for one sequential fix train (consolidated)

These proposals are for the swarm linker. Each figure restates the lead report.

```yaml
source: research:202612/ranked_beads_fix_train/ranked_beads_fix_train__final.md
producer: research.61.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## checks-first

```yaml
anchor: |-
  Gate integrity wins: `wx` means a later phase's green
question: |-
  Why repair the checks before tackling data loss?
illustrates: |-
  A plugin docs check can cause local checks to run master code, while a prose property test can fail on either of two saved seeds.
caption: The proposal tackles misleading passes and seed-dependent failures first so later phases can trust their checks.
review: "817.719×566 px, fit 79.8%. Question and visual checks passed. Both risks and the interim step are readable with distinct arrows. 1 revision."
```

```mermaid
---
title: "Why repair the checks before tackling data loss?"
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 14
    wrappingWidth: 260
---
flowchart TD
  DOC["`**Plugin docs check**<br/>Builds cached bob-cli in<br/>the caller’s target directory`"]
  TEST["`**Prose property test**<br/>Two saved seeds<br/>reproduce a failure`"]
  PASS["`**Misleading pass**<br/>just check may test master<br/>instead of local changes`"]
  FAIL["`**Intermittent failure**<br/>The seed can determine<br/>whether just check fails`"]
  TEMP["`**Interim step**<br/>Touch edited bob-cli source<br/>before the final just check`"]
  ONE["`**Proposed phase 1**<br/>Isolate each build and<br/>protect docs output`"]
  TWO["`**Proposed phase 2**<br/>Replay both seeds, fix the<br/>cause and commit the seeds`"]
  DOC -->|"can cause"| PASS
  TEST -->|"can cause"| FAIL
  PASS -->|"until phase 1 lands"| TEMP
  PASS -.->|"proposed fix"| ONE
  FAIL -.->|"proposed fix"| TWO
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class DOC,TEST,TEMP focus
  class PASS,FAIL risk
  class ONE,TWO outcome
  class ONE,TWO proposed
```

## closure-evidence

```yaml
anchor: |-
  Leave declined, partial, or unverified work open with a note on what is missing.
question: |-
  What evidence lets the epic lander close a task bead?
illustrates: |-
  The lander pairs each fix with its failing baseline, rechecks approved stale candidates on the landing commit and requires separate performance evidence for the viewport pair.
caption: Under the proposal, the lander applies one evidence rule per bead and records what is missing for declined or unverified work.
review: "799.75×788 px, fit 81.6%. Question and visual checks passed. Each evidence path and both closure outcomes are clear with no crossings. 1 revision."
```

```mermaid
---
title: "When may the epic lander close a task bead?"
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 13
    wrappingWidth: 260
---
flowchart TD
  FIX["`**Planned fix**<br/>Worker shows failure<br/>on the parent commit`"]
  STALE["`**12 stale candidates**<br/>Reviewer approval<br/>required`"]
  VIEW["`**Viewport pair**<br/>Phase 9 helper must<br/>fix the viewport test`"]
  VERIFY["`**Integrated checks**<br/>Tie fix commit to passing<br/>command and result`"]
  RERUN["`**Landing commit**<br/>Rerun the check and<br/>quote the passing result`"]
  LOAD["`**Full suite under load**<br/>Pass three times in a row<br/>and fail on a 3× slowdown`"]
  Q{{"`**Proof complete<br/>for this bead?**`"}}
  CLOSE["`**Eligible to close**<br/>Cite evidence for<br/>this bead individually`"]
  OPEN["`**Leave open**<br/>Note what is missing`"]
  FIX -.->|"lander verifies"| VERIFY
  STALE -.->|"if approved"| RERUN
  VIEW -.->|"require both results"| LOAD
  VERIFY -.->|"planned fix"| Q
  RERUN -.->|"stale candidate"| Q
  LOAD -.->|"ej or rh"| Q
  Q -.->|"Yes"| CLOSE
  Q -.->|"No or declined"| OPEN
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class FIX,STALE,VIEW,VERIFY,RERUN,LOAD focus
  class Q,OPEN decision
  class CLOSE outcome
  class FIX,STALE,VIEW,VERIFY,RERUN,LOAD,Q,CLOSE,OPEN proposed
```

## reconcile-text

```yaml
anchor: |-
  strike the duplicate link in place, preserving the sentence,
question: |-
  Which text would reconciliation preserve?
illustrates: |-
  Phase 3 would distinguish mixed lines from dedicated duplicate rows and treat nonblank indented text under canceled or blocked links as authored notes.
caption: The proposed rules preserve mixed lines and nonblank continuations while allowing deletion of dedicated duplicate rows and blank-only subtrees.
review: "564.734×856 px, fit 100.0%. Question and visual checks passed. The two decisions are separate and all four branch labels are clear. 1 revision."
```

```mermaid
---
title: "Proposed rules for preserving daily notes"
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 12
    wrappingWidth: 260
---
flowchart LR
  subgraph DUP["Duplicate completed link"]
    direction TB
    A{{"`**Dedicated link-only row?**`"}}
    KEEP["`**Strike only the link**<br/>Keep prose, other links<br/>and children`"]
    DELETE["`**Delete the row**<br/>Count the actual deletion`"]
    A -.->|"No"| KEEP
    A -.->|"Yes"| DELETE
  end
  subgraph NOTES["Text under a canceled or blocked link"]
    direction TB
    B{{"`**Any nonblank<br/>indented text?**`"}}
    SAVE["`**Keep the text**<br/>Count it as a note`"]
    PRUNE["`**Remove the subtree**<br/>It contains only blanks`"]
    B -.->|"Yes"| SAVE
    B -.->|"No, blank only"| PRUNE
  end
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class A,B decision
  class KEEP,SAVE outcome
  class DELETE,PRUNE muted
  class A,B,KEEP,DELETE,SAVE,PRUNE proposed
  style DUP fill:none,stroke:#6B7280
  style NOTES fill:none,stroke:#6B7280
```
