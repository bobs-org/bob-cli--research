# Diagram proposals: Task TODOs in Bob — consolidated design research

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/task_todos/task_todos__final.md
producer: research.bob-cli-13l.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## handoff-warnings

```yaml
anchor: |-
  For an unattended path with no way to ask
question: |-
  When could Bob pause a handoff with TODOs?
illustrates: |-
  The proposal shows where Bob can ask before adding `#agent`, when an unattended write must wait because Bob cannot ask, and how typed or synced tags reach the same count-only launch prompt.
caption: "Bob could pause its own write, and either a confirmed write or a typed or synced tag would let dispatch proceed."
review: "723.419×890 px, fit 90.2%, question answered by all three paths, clear convergence and labels, visual check passed after 1 revision"
```

```mermaid
---
title: "When could Bob pause a handoff with TODOs?"
accTitle: "Proposed handling of new agent tags on tasks with TODOs"
accDescr: "An interactive Bob write asks first. An unattended writer that cannot ask holds the operation. Typed or synced tags trigger a warning after the edit. Either route to a tagged task lets dispatch continue."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 18
    wrappingWidth: 240
---
flowchart TD
  WHERE{{"`**Who adds #agent?**`"}}
  ASK{{"`**Can Bob ask first?**`"}}
  CARD["`**One confirmation card**<br/>Before the write`"]
  HOLD["`**Hold this operation**<br/>Explain how to proceed`"]
  TYPED["`**Tag already added**<br/>Warning pill, no dialog`"]
  REQUEST["`**Agent request**<br/>TODO count and excerpts`"]
  GATE["`**Launch prompt**<br/>No task excerpts`"]
  WHERE -.->|"Bob"| ASK
  WHERE -.->|"Typing or sync"| TYPED
  ASK -.->|"No"| HOLD
  ASK -.->|"Yes"| CARD
  CARD -.->|"After a confirmed write"| REQUEST
  TYPED -.->|"No confirmation"| REQUEST
  REQUEST -.->|"Pass only the count"| GATE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class WHERE,ASK decision
  class CARD,TYPED,REQUEST,GATE focus
  class HOLD risk
  class WHERE,ASK,CARD,HOLD,TYPED,REQUEST,GATE proposed
```

## capture-approval

```yaml
anchor: |-
  The Mac renders the banner and card from bob's JSON only
question: |-
  Would a changed TODO invalidate approval?
illustrates: |-
  Mac Capture would return the preview digest with the confirmed request so Bob could detect a changed marker even when the TODO count stays the same.
caption: "Replacing one TODO with another would invalidate the original approval and leave the task untouched."
review: "737×626 px, fit 88.6%, both outcomes visible, messages and arrowheads clear, visual check passed after 1 revision"
```

```mermaid
---
title: "Would a changed TODO invalidate approval?"
accTitle: "Proposed Mac Capture approval check"
accDescr: "Mac Capture resubmits a confirmed request with the preview digest. If a marker changes, even at the same count, Bob refuses the write."
config:
  sequence:
    actorMargin: 36
    messageMargin: 24
    mirrorActors: false
---
sequenceDiagram
  autonumber
  participant U as User
  participant M as Mac Capture
  participant B as Bob CLI
  M-->>B: Preview the agent tag
  B-->>M: TODO counts, excerpts<br/>and approval digest
  M-->>U: One confirmation card
  U-->>M: Confirm with Y
  M-->>B: Resubmit once<br/>with the digest
  alt Digest matches
    Note over B: Write the task<br/>as approved
  else Same count, changed marker
    B-->>M: Digest mismatch<br/>Exit 1, no write
  end
```

## linked-task-count

```yaml
anchor: |-
  the link resolver only proves the target line
question: |-
  Which TODO count should a task link use?
illustrates: |-
  The proposed index would prefer unsaved editor text, then a matching cached count, and hide the pill during a shared read whose result may be stale.
caption: "A link would use live text first, reuse a matching count next, and show no badge while the count is unknown."
review: "679.83×912 px, fit 96.0%, priority and stale-result paths clear, all branches legible, visual check passed after 1 revision"
```

```mermaid
---
title: "Which TODO count should a task link use?"
accTitle: "Proposed lookup for a task link across notes"
accDescr: "Prefer live editor text, then a valid cached count. With neither available, hide the badge during the shared read, discard stale results and cache completed current counts, including zero."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 235
---
flowchart TD
  OPEN{{"`**Open in editor?**`"}}
  LIVE["`**Use live text**<br/>Include unsaved edits`"]
  HIT{{"`**Cache matches?**`"}}
  CACHE["`**Use cached count**<br/>Path, revision, settings`"]
  READ["`**Hide the badge**<br/>Share one note read`"]
  CURRENT{{"`**Still current?**`"}}
  DROP["`**Stale result**<br/>Discard it`"]
  STORE["`**Cache the count**<br/>Even if zero`"]
  OPEN -.->|"Yes"| LIVE
  OPEN -.->|"No"| HIT
  HIT -.->|"Yes"| CACHE
  HIT -.->|"No"| READ
  READ -.->|"When the scan ends"| CURRENT
  CURRENT -.->|"Yes"| STORE
  CURRENT -.->|"No"| DROP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class OPEN,HIT,CURRENT decision
  class READ,DROP focus
  class LIVE,CACHE,STORE outcome
  class OPEN,LIVE,HIT,CACHE,READ,CURRENT,DROP,STORE proposed
```
