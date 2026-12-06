# Diagram proposals: WIP vs Waiting

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/wip_vs_waiting/wip_vs_waiting__final.md
producer: research.82.image
check: "mmdc 12.0.0 with the PDF-mirroring config and Puppeteer --no-sandbox rendered 1 of 1 Mermaid diagrams"
```

## proposed-waiting-lifecycle

```yaml
anchor: |-
  only by explicit gestures (`x*` park when no live link remains; an unlink prompt
question: |-
  If escalation is justified, how would tasks enter and leave a stored waiting lane?
illustrates: |-
  Any of three explicit gestures may enter the proposed sticky Waiting lane; the unlink prompt also offers Next, while a direct link returns Waiting to started and a stale wait steps to Next.
caption: Explicit gestures enter proposed Waiting; direct links resume Started, stale waits step to Next, and unlinking also offers Next.
review: "711.6x540 px, fit 91.7%; question, source trace, arrows, labels, and visual checks passed; 1 visual revision; batch rendered 1 of 1; deliberately broken source rejected"
```

```mermaid
---
title: "Proposed waiting lane: entry and exit"
accTitle: "Conditional stored waiting lane lifecycle"
accDescr: "Any of three explicit gestures may enter Waiting. An unlink prompt may instead choose Next. Any direct link returns Waiting to Started; a stale wait steps down to Next."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 18
    wrappingWidth: 170
---
flowchart TD
  PARK["`**Park close**<br/>No live link remains`"]
  UNLINK{{"`**Unlink: choose a lane**`"}}
  WALK["`**Walk answer**<br/>Choose Waiting`"]
  WAIT["`**Waiting [w]**<br/>Sticky user-set lane`"]
  STARTED["`**Started [/]**<br/>Directly linked`"]
  NEXT["`**Next [*]**<br/>Next-action lane`"]
  PARK -.->|"enter"| WAIT
  UNLINK -.->|"Waiting"| WAIT
  WALK -.->|"enter"| WAIT
  UNLINK -.->|"Next"| NEXT
  WAIT -.->|"any direct link"| STARTED
  WAIT -.->|"stale wait: chase it"| NEXT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class PARK,WALK focus
  class UNLINK decision
  class WAIT,STARTED,NEXT outcome
  class PARK,UNLINK,WALK,WAIT,STARTED,NEXT proposed
```
