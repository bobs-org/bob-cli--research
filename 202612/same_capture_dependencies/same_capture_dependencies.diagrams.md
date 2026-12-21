# Diagram proposals: Same-Capture Dependencies: Draft-Aware Pickers, `&-`, and `&^id`

These proposals are for the swarm linker. Each diagram restates only what the source report says.

```yaml
source: research:202612/same_capture_dependencies/same_capture_dependencies__final.md
producer: research.7f.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## references-after-edits

```yaml
anchor: |-
  If item `i - 1` does not exist or is not a single addressable task item
question: |-
  After an edit, which task does a reference follow, and when does capture stop?
illustrates: |-
  The proposed `&-` follows the immediately preceding item, while `&^id` follows one named draft task even if it moves.
caption: "The proposed `&-` never skips an item, and `&^id` never falls back to the vault if the draft lacks a unique match."
review: "759.031×516 px, fit 86.0%. Question and visual checks passed. Both edit cases and refusal paths are legible. 1 revision."
```

```mermaid
---
title: "What does a draft reference follow after an edit?"
accTitle: "Proposed draft references after edits"
accDescr: "The dash follows the immediately preceding item if it is one task. A caret and ID follow a unique draft task even if it moves. Either failed check stops capture."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 12
    wrappingWidth: 258
---
flowchart TD
  REL["`**Proposed &-**<br/>Insert or remove a step`"]
  ABS["`**Proposed &^id**<br/>Move or delete a task`"]
  NEAR{{"`**One task directly above?**`"}}
  MATCH{{"`**One draft match?**`"}}
  TAKEN["`**Use that task**<br/>Chain adjusts`"]
  STOP["`**Stop capture**<br/>Never skip`"]
  FAIL["`**Stop capture**<br/>No vault fallback`"]
  PIN["`**Follow the ID**<br/>In either order`"]
  REL -.->|"check position"| NEAR
  ABS -.->|"check ID"| MATCH
  NEAR -.->|"Yes"| TAKEN
  NEAR -.->|"No"| STOP
  MATCH -.->|"None or several"| FAIL
  MATCH -.->|"Exactly one"| PIN
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class REL,ABS,NEAR,MATCH decision
  class TAKEN,PIN outcome
  class STOP,FAIL risk
  class REL,ABS,NEAR,MATCH,TAKEN,PIN,STOP,FAIL proposed
```

## blocked-link-preview

```yaml
anchor: |-
  beside each item's destination, and display **final settled checkboxes**
question: |-
  When a blocked task requests a Pomodoro link, does the preview show its prerequisite moving to Next?
illustrates: |-
  The proposed refresh makes the first preview match the staged note when a later blocked task promotes its prerequisite to Next.
caption: "Impl stays blocked and unlinked in both cases. The proposed preview shows Design as Next with its BLOCKS line."
review: "651.25×673 px, fit 100.0%. Question and visual checks passed. The two columns align and the final cards show the difference. 1 revision."
```

```mermaid
---
title: "Does the preview show the promotion to Next?"
accTitle: "A blocked task requests a Pomodoro link"
accDescr: "Impl depends on Design. In both cases Impl stays unlinked and Design becomes Next. Today the first preview still shows Ready. The proposed refresh shows Next and the BLOCKS line."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 22
    wrappingWidth: 246
---
flowchart TD
  subgraph PLAN["Proposed · Draft reference"]
    direction TB
    PREQ["`**Draft**<br/>Design<br/>Impl :impl &-`"]
    PGUARD["`**Impl depends on Design**<br/>Blocked and unlinked`"]
    PNOTE["`**Design in staged note**<br/>Ready becomes Next`"]
    PCARD["`**Design in preview**<br/>Next, BLOCKS shown`"]
    PREQ -.->|"request Pomodoro link"| PGUARD
    PGUARD -.->|"promote prerequisite"| PNOTE
    PNOTE -.->|"refresh preview"| PCARD
  end
  subgraph NOW["Today · Explicit note reference"]
    direction TB
    NREQ["`**Draft**<br/>Design ^d<br/>Impl :i &bob:d`"]
    NGUARD["`**Impl depends on Design**<br/>Blocked and unlinked`"]
    NNOTE["`**Design in staged note**<br/>Ready becomes Next`"]
    NCARD["`**Design in preview**<br/>Ready, BLOCKS missing`"]
    NREQ -->|"request Pomodoro link"| NGUARD
    NGUARD -->|"promote prerequisite"| NNOTE
    NNOTE -->|"preview stays stale"| NCARD
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class NREQ,NGUARD,NNOTE,PREQ,PGUARD,PNOTE focus
  class NCARD risk
  class PCARD outcome
  class PREQ,PGUARD,PNOTE,PCARD proposed
  style NOW fill:none,stroke:#3B78C2
  style PLAN fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

## picker-client-support

```yaml
anchor: |-
  that any single-replacement client or shell completion can apply safely
question: |-
  Which dependency suggestions can each client safely apply?
illustrates: |-
  The proposed picker limits older clients to single edits for explicit draft queries and withholds paired edits on unexpanded templates even when clients opt in.
caption: "Only clients passing `--draft-candidates` can offer edits to both lines, and unexpanded templates still exclude those picks."
review: "818.109×586 px, fit 79.8%. Question and visual checks passed. All four outcomes and the opt-in flag are readable. 1 revision."
```

```mermaid
---
title: "Which edits can the proposed picker offer?"
accTitle: "Proposed completion rules for different clients"
accDescr: "Without the draft candidates flag, bare ampersand offers no draft rows and an explicit draft query offers single edits only. Clients that opt in may offer verified two-edit picks except on unexpanded templates."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 14
    wrappingWidth: 226
---
flowchart TD
  FLAG{{"`**Client opts in?**<br/>--draft-candidates`"}}
  QUERY{{"`**Which query?**`"}}
  TEMP{{"`**Unexpanded template?**<br/>%t`"}}
  NONE["`**Vault only**<br/>Omit draft rows`"]
  ONE["`**One edit only**<br/>&- or named &^id`"]
  SKIP["`**Template draft**<br/>No paired edits`"]
  FULL["`**Draft rows first**<br/>Can edit both lines`"]
  FLAG -.->|"No · older app or shell"| QUERY
  FLAG -.->|"Yes · updated Mac app"| TEMP
  QUERY -.->|"Bare &"| NONE
  QUERY -.->|"Explicit &^"| ONE
  TEMP -.->|"Yes"| SKIP
  TEMP -.->|"No"| FULL
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class FLAG,QUERY,TEMP decision
  class NONE,ONE,SKIP muted
  class FULL outcome
  class FLAG,QUERY,TEMP,NONE,ONE,SKIP,FULL proposed
```
