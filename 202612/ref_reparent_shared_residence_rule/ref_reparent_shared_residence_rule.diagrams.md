# Diagram proposals: Reparenting references: one shared residence rule, every surface

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/ref_reparent_shared_residence_rule/ref_reparent_shared_residence_rule__final.md
producer: research.8b.image
check: "mmdc 12.0.0 with Puppeteer --no-sandbox and the PDF-mirroring config rendered 2 of 2 Mermaid diagrams"
```

## safe-parent-projection

```yaml
anchor: |-
  embed confirms the relationship. On disagreement or multiple open claimants, make
question: |-
  When may a task move update the reference parent?
illustrates: |-
  The residence rule requires reading-task markers, embed confirmation without multiple open claimants, and an index-recognized residence; the figure separates ignored tasks from either evidence or residence failure that warns without a frontmatter edit.
caption: Only confirmed reading tasks at indexed residences project parent; either conflicting evidence or an unrecognized residence warns without a frontmatter edit.
review: "784x856 px, fit 83.3%; question, source trace, labels, arrows, and visual checks passed; 0 visual revisions"
```

```mermaid
---
title: "Proposed: when may a task move update parent?"
accTitle: "Reference-parent projection safety checks"
accDescr: "Only reading-task markers, a confirming managed embed without competing open claimants, and an indexed residence permit parent projection. Either evidence disagreement or an unrecognized residence warns without editing parent."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 220
---
flowchart TD
  MARKERS{{"`**Reading-task markers present?**<br/>#ref · ^ref-… · ref/ link`"}}
  CONFIRM{{"`**Embed confirms; no open rivals?**`"}}
  INDEX{{"`**Residence recognized by index?**`"}}
  SKIP["`**No reference-parent update**<br/>Ordinary or follow-up task`"]
  WARN["`**Warn; leave parent unchanged**<br/>Scan remains backstop`"]
  APPLY["`**Project parent**<br/>Heal managed embed if needed`"]
  MARKERS -.->|"No"| SKIP
  MARKERS -.->|"Yes"| CONFIRM
  CONFIRM -.->|"No"| WARN
  CONFIRM -.->|"Yes"| INDEX
  INDEX -.->|"No"| WARN
  INDEX -.->|"Yes"| APPLY
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class MARKERS,CONFIRM,INDEX,WARN decision
  class SKIP muted
  class APPLY outcome
  class MARKERS,CONFIRM,INDEX,WARN,SKIP,APPLY proposed
```

## committed-before-sync

```yaml
anchor: |-
  client refreshes instead of inviting a duplicate move
question: |-
  When can synchronization fail after a reparent is committed?
illustrates: |-
  The online transaction commits guarded writes before post-sync; the figure shows why applied/committed-vs-sync-failure reporting lets a client refresh instead of inviting a duplicate move.
caption: Online post-sync can fail after reparent commits; report both states so the client refreshes instead of duplicating the move.
review: "754x759 px, fit 86.6%; question, source trace, labels, arrows, and visual checks passed; 0 visual revisions; 1 parse fix"
```

```mermaid
---
title: "Proposed: a reparent can commit before sync fails"
accTitle: "Committed reparent with failed post-sync"
accDescr: "The online command pre-syncs, plans guarded writes, applies and commits the move, then post-syncs. A post-sync failure is reported separately from the successful commit so the client refreshes instead of duplicating the move."
config:
  sequence:
    actorMargin: 20
    width: 110
    diagramMarginX: 8
    messageMargin: 24
---
sequenceDiagram
  autonumber
  participant C as Client
  participant B as bob ref reparent
  participant V as Local vault
  participant S as Vault sync
  C->>B: Reparent reference
  B->>S: Pre-sync
  S-->>B: Synced snapshot
  B->>B: Plan from synced snapshot
  B->>V: Guarded writes:<br/>destination first, source last
  B->>V: One scoped commit
  B->>S: Post-sync
  S-->>B: Sync fails
  B-->>C: Report committed move<br/>and sync failure
  Note over C,B: Refresh client snapshot<br/>rather than repeating the move
```
