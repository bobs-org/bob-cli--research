# Diagram proposals: Delegating Bob tasks to SASE agents

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/bob_task_agent_delegation/bob_task_agent_delegation__final.md
producer: research.9d.image
check: "mmdc 12.0.0 with --no-sandbox and the PDF-mirroring config rendered 2 of 2 Mermaid diagrams"
```

## result-review

```yaml
anchor: |-
  A `refs` entry is not proof the bytes are reachable here;
question: |-
  How do finalization or evidence-delivery failures affect human review?
illustrates: |-
  The projection distinguishes result recorded, evidence available on this machine, and accepted: failed finalization withholds review, and evidence delivery retries never rerun the agent.
caption: "A bead (SASE work item) can finish before evidence arrives; failed finalization blocks review, delivery retries preserve results, and Bryan alone accepts."
review: "491.781x942 px, fit 94.8%; question, source tracing, and PNG visual checks passed; 0 revisions. Either route into available evidence suffices; this depicts the successful human-review path, not an enforced availability gate."
```

```mermaid
---
title: "Proposed: when is work accepted?"
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 20
    wrappingWidth: 200
---
flowchart TD
  FINISHED["`**Worker finished**<br/>Acceptance still pending`"]
  WITHHELD["`**No review**<br/>Finalization failed`"]
  REVIEW["`**Ready to review**<br/>Checkbox stays [/]`"]
  REMOTE["`**Delivery pending**<br/>Uploading or remote-only`"]
  AVAILABLE["`**Evidence available**<br/>Reachable on this machine`"]
  ACCEPTED["`**Accepted**<br/>Bryan closes the task`"]
  FINISHED -.->|"finalization fails"| WITHHELD
  FINISHED -.->|"bead closes done"| REVIEW
  REVIEW -.->|"bytes not yet reachable"| REMOTE
  REVIEW -.->|"bytes reachable"| AVAILABLE
  REMOTE -.->|"retry delivery succeeds;<br/>never rerun worker"| AVAILABLE
  AVAILABLE -.->|"Bryan reviews and closes"| ACCEPTED
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class FINISHED,REVIEW focus
  class WITHHELD,REMOTE risk
  class AVAILABLE,ACCEPTED outcome
  class FINISHED,WITHHELD,REVIEW,REMOTE,AVAILABLE,ACCEPTED proposed
```

## withdrawal

```yaml
anchor: |-
  If Bryan completes or cancels the task first
question: |-
  What happens if Bryan completes, cancels, or detaches a task while an agent may be running?
illustrates: |-
  Completing or canceling the task closes an unclaimed bead but notes and flags a running agent, while removing the tag or wire stops new launches and projection without killing the worker.
caption: "Completion closes only unclaimed SASE work items; request removal preserves running work, and a deleted wire (the task’s agent link) stays deleted."
review: "699.477x636 px, fit 93.3%; question, source tracing, and PNG visual checks passed; 0 revisions. The non-running branch is scoped to unclaimed beads; the wire-only edge denotes a conditional effect, not implementation order."
```

```mermaid
---
title: "Proposed: what happens after withdrawal?"
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 20
    wrappingWidth: 180
---
flowchart TD
  CHANGE{{"`**What did Bryan change?**`"}}
  RUNNING{{"`**Worker running?**`"}}
  FLAG["`**Note + flag**<br/>Keep worker running`"]
  CLOSE["`**Close unclaimed bead**<br/>Add attributed note`"]
  DETACH["`**Detach request**<br/>Stop launches + projection;<br/>never kill worker`"]
  TOMBSTONE["`**Tombstone wire**<br/>Never recreate it`"]
  CHANGE -.->|"task completed<br/>or canceled"| RUNNING
  CHANGE -.->|"tag or wire<br/>removed"| DETACH
  RUNNING -.->|"Yes"| FLAG
  RUNNING -.->|"No: unclaimed"| CLOSE
  DETACH -.->|"if a wire was deleted"| TOMBSTONE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class CHANGE,RUNNING decision
  class FLAG,DETACH focus
  class CLOSE,TOMBSTONE outcome
  class CHANGE,RUNNING,FLAG,CLOSE,DETACH,TOMBSTONE proposed
```
