# Diagram proposals: Close a task when the task it waits on is finished

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/closed_after_links/closed_after_links__final.md
producer: bob-cli-195.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## waiting-task-checks

```yaml
anchor: |-
  means the other task is Done.
question: |-
  Would Bob finish the waiting task?
illustrates: |-
  Bob would check each link against the original task or its replacement, then check for prompts or unfinished work once every link is met.
caption: "Bob would follow replacements and finish the waiting task only when every target is Done and no prompts or unfinished work remain."
review: "509.488×790 px, fit 100.0%. Question and visual checks passed. Both status paths reach the all-links check and both hold reasons are clear. One layout and wording revision."
```

```mermaid
---
title: "Would Bob finish the waiting task?"
accDescr: "On a finish in Bob, check each closed after link against its original task or its replacement. All must be done and the waiting task must need no input and have no unfinished work."
config:
  layout: dagre
  flowchart:
    rankSpacing: 26
    nodeSpacing: 24
    wrappingWidth: 260
---
flowchart TD
  LINK["`**On completion in Bob**<br/>Check each “closed after” link`"]
  REPLACED{{"`**Linked task replaced?**`"}}
  NEW["`**Replacement**<br/>Use its status`"]
  ORIGINAL["`**Original task**<br/>Use its status`"]
  ALL{{"`**All targets Done?**`"}}
  WAIT["`**Leave open**<br/>Wait for the rest`"]
  SAFE{{"`**Input needed or<br/>work unfinished?**`"}}
  HOLD["`**Leave open**<br/>Show the reason`"]
  DONE["`**Finish together**<br/>Say what closed`"]
  LINK -.-> REPLACED
  REPLACED -.->|Yes| NEW
  REPLACED -.->|No| ORIGINAL
  NEW -.-> ALL
  ORIGINAL -.-> ALL
  ALL -.->|No| WAIT
  ALL -.->|Yes| SAFE
  SAFE -.->|Yes| HOLD
  SAFE -.->|No| DONE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class LINK,NEW,ORIGINAL,WAIT,HOLD focus
  class REPLACED,ALL,SAFE decision
  class DONE outcome
  class LINK,NEW,ORIGINAL,REPLACED,ALL,SAFE,WAIT,HOLD,DONE proposed
```

## new-report-links

```yaml
anchor: |-
  already writes the link when the reading task is created.
question: |-
  How would Bob link a new report?
illustrates: |-
  The proposed default gives work reports “closed after” while keeping question reports on plain links and leaving late arrivals open.
caption: "Bob would use a plain link for questions, warn about unsafe labels, and leave late reports open even with “closed after”."
review: "640.07×716 px, fit 100.0%. Question and visual checks passed. The plain-link paths, warning and late arrival are distinct. One layout and wording revision."
```

```mermaid
---
title: "How would Bob link a new report?"
accDescr: "Question reports and reports with no configured label get plain links. Unsafe labels fall back with a warning. With the proposed closed after setting, even a late work report arrives open."
config:
  layout: dagre
  flowchart:
    rankSpacing: 26
    nodeSpacing: 22
    wrappingWidth: 260
---
flowchart TD
  PLAIN{{"`**Question report or<br/>label unset?**`"}}
  NORMAL["`**Plain link**<br/>File the report`"]
  BAD{{"`**Invalid label or<br/>immediate close?**`"}}
  WARN["`**Plain link**<br/>File and warn`"]
  LABEL["`**Use the label**<br/>In this case, “closed after”`"]
  LATE{{"`**Work already closed?**`"}}
  OPEN["`**Report stays open**<br/>No automatic close`"]
  WAIT["`**Report starts open**<br/>Wait for the work`"]
  PLAIN -.->|Yes| NORMAL
  PLAIN -.->|No| BAD
  BAD -.->|Yes| WARN
  BAD -.->|No| LABEL
  LABEL -.-> LATE
  LATE -.->|Yes| OPEN
  LATE -.->|No| WAIT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class NORMAL,LABEL,OPEN,WAIT focus
  class PLAIN,BAD,LATE decision
  class WARN risk
  class PLAIN,NORMAL,BAD,WARN,LABEL,LATE,OPEN,WAIT proposed
```

## obsidian-call

```yaml
anchor: |-
  Check the links into the closed task
question: |-
  When would Obsidian call bob-cli?
illustrates: |-
  Obsidian would call Bob if the index is unavailable or a waiting link points to the closed task or any task it replaced.
caption: "Obsidian would skip the call only when a ready index rules out waiting links to the closed task and any task it replaced."
review: "605.494×694 px, fit 100.0%. Question and visual checks passed. Both routes to the call and the failure notice are easy to trace. One layout and wording revision."
```

```mermaid
---
title: "When would Obsidian call bob-cli?"
accDescr: "After a close Obsidian calls Bob if the index is unavailable or if any closed after link points to the closed task or a task it replaced. A failed call leaves the waiting task open."
config:
  layout: dagre
  flowchart:
    rankSpacing: 26
    nodeSpacing: 26
    wrappingWidth: 260
---
flowchart TD
  READY{{"`**Relation index ready?**`"}}
  CHECK["`**Check incoming links**<br/>Closed task and any it replaced`"]
  HIT{{"`**Any “closed after” links?**`"}}
  SKIP["`**Skip the call**<br/>No matching links`"]
  CALL["`**Save the note**<br/>Run bob task close-after`"]
  PLAN["`**Shared planner**<br/>Check waiting tasks`"]
  FAIL["`**Show a notice**<br/>Work stays closed<br/>Waiting task stays open`"]
  READY -.->|Yes| CHECK
  CHECK -.-> HIT
  HIT -.->|No| SKIP
  HIT -.->|Yes| CALL
  READY -.->|No| CALL
  CALL -.->|Succeeds| PLAN
  CALL -.->|Fails or missing| FAIL
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class CHECK,SKIP,CALL,PLAN focus
  class READY,HIT decision
  class FAIL risk
  class READY,CHECK,HIT,SKIP,CALL,PLAN,FAIL proposed
```
