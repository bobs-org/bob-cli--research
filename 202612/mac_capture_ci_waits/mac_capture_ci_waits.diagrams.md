# Diagram proposals: Eliminating Multi-Hour `bob-mac-capture` CI Agent Waits Without Weakening Verification

These proposals restate the lead report for the swarm linker, which decides where to place each figure or whether to omit it.

```yaml
source: research:202612/mac_capture_ci_waits/mac_capture_ci_waits__final.md
producer: research.bob-cli-13a.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## one-mac-checks

```yaml
anchor: |-
  format failure still skips `Bundle` without hiding test failures, shard 1 failure still runs shard 2
question: |-
  If the first test group fails on one Mac, which checks can still run?
illustrates: |-
  The proposed Mac job would check formatting after either test outcome, combine fixtures only if both groups pass, and build the bundle only if formatting passes.
caption: "Unless the job is cancelled, a failed first test group would still allow the second group and formatting checks to run."
review: "546.625×1002 px, fit 89.1%. Question and visual checks passed. The failure path reaches formatting, and the two packaging outcomes are distinct. 1 revision."
```

```mermaid
---
title: "Proposed Mac job — what if a test fails?"
accTitle: "Proposed test and packaging rules for one Mac job"
accDescr: "After a successful build, an uncancelled job runs both test groups. Only two passes allow fixture combination. Formatting runs either way and controls packaging."
config:
  flowchart:
    rankSpacing: 10
    nodeSpacing: 24
    wrappingWidth: 262
---
flowchart TD
  ONE["`**First test group**<br/>After a successful build`"]
  TWO["`**Second test group**<br/>Separate 20-minute limit`"]
  BOTH{{"`**Did both groups pass?**`"}}
  CHECK["`**Check both groups**<br/>Combine test fixtures`"]
  SKIP["`**Skip combined check**<br/>Test failure stands`"]
  LINT{{"`**Does formatting pass?**`"}}
  RELEASE["`**Build the bundle**<br/>Verify, launch, install, reinstall`"]
  BLOCK["`**Skip the bundle**<br/>Test results stay visible`"]
  ONE -.->|"Pass or fail"| TWO
  TWO -.-> BOTH
  BOTH -.->|"Yes"| CHECK
  BOTH -.->|"No"| SKIP
  CHECK -.->|"Pass or fail"| LINT
  SKIP -.->|"Check anyway"| LINT
  LINT -.->|"Yes"| RELEASE
  LINT -.->|"No"| BLOCK
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class ONE,TWO,CHECK,RELEASE focus
  class BOTH,LINT decision
  class SKIP,BLOCK risk
  class ONE,TWO,BOTH,CHECK,SKIP,LINT,RELEASE,BLOCK proposed
```

## rate-limit-or-denial

```yaml
anchor: |-
  Parse `X-RateLimit-Reset` and `Retry-After` directly from the failing `gh api -i` response headers
question: |-
  When should a GitHub 403 stop the watcher, and when should it wait?
illustrates: |-
  Checking rate limits first would let the watcher keep the branch and resume the same run after a quota reset, avoiding a competing run.
caption: "The proposed watcher would stop on denied access and wait within its queue budget when GitHub reports a rate limit."
review: "748.891×659 px, fit 87.2%. Question and visual checks passed. The two columns separate the orphaned run from the proposed stop and resume paths. 1 revision."
```

```mermaid
---
title: "When should a GitHub 403 stop a CI watcher?"
accTitle: "Rate limits and permission failures in Mac CI"
accDescr: "Today a rate limit looks like lost access. The proposed watcher would first identify throttling, wait using the response headers and resume the same run. A permission denial still stops the watcher."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 12
    wrappingWidth: 236
---
flowchart TD
  subgraph PLAN["Proposed"]
    E["`**GitHub 403**<br/>Check quota first`"]
    Q{{"`**Rate limit?**`"}}
    W["`**Wait for reset**<br/>Use reset headers`"]
    R["`**Resume watching**<br/>Keep the branch`"]
    F["`**Stop**<br/>Permission error`"]
    E -.-> Q
    Q -.->|"Yes"| W
    W -.->|"Within wait limit"| R
    Q -.->|"No, access denied"| F
  end
  subgraph NOW["Today"]
    A["`**GitHub 403**<br/>Rate limit reached`"]
    B["`**False login error**<br/>Watcher exits`"]
    C["`**Branch deleted**<br/>Run still queued`"]
    D["`**New run competes**<br/>Both need Macs`"]
    A -->|"Checks login first"| B
    B -.->|"Cancellation fails"| C
    C -->|"Agent tries again"| D
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef proposed stroke-dasharray:5 3
  class A,E,W,R focus
  class Q decision
  class B,C,D,F risk
  class E,Q,W,R,F proposed
  style NOW fill:none,stroke:#C0392B
  style PLAN fill:none,stroke:#3B78C2,stroke-dasharray:5 3
```

## partial-retry

```yaml
anchor: |-
  it calls bare `gh run rerun <run_id>` with `partial=False`
question: |-
  When two jobs miss Mac runners, must the passing test group run again?
illustrates: |-
  A partial rerun of #1734 would keep the first test group’s pass and retry only the second group and packaging if GitHub accepts `--failed`.
caption: "Run #1734 discarded a passing test group, while the proposal would repeat it only if the partial retry was unavailable."
review: "709.203×587 px, fit 92.0%. Question and visual checks passed. The observed rerun, retained pass and full fallback can each be followed without crossings. 1 revision."
```

```mermaid
---
title: "Must a passing test group run again?"
accTitle: "Two missed Mac runners in run 1734"
accDescr: "Test group one passed while the second group and packaging missed runners. The proposed partial retry preserves the passing group, with a full rerun as fallback."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 12
    wrappingWidth: 235
---
flowchart TD
  subgraph PLAN["Proposed retry for #1734"]
    P["`**Group 1 passed**<br/>Two jobs lacked Macs`"]
    Q{{"`**Partial retry accepted?**`"}}
    R["`**Keep group 1**<br/>Retry group 2<br/>and packaging`"]
    S["`**Full rerun**<br/>All three jobs`"]
    P -.->|"Request --failed"| Q
    Q -.->|"Yes"| R
    Q -.->|"No, use fallback"| S
  end
  subgraph NOW["Run #1734 as observed"]
    A["`**Group 1 passed**<br/>Two jobs lacked Macs`"]
    B["`**Full rerun**<br/>All three jobs`"]
    C["`**Group 1 repeats**<br/>Pass discarded`"]
    A -->|"Retry everything"| B
    B --> C
  end
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef proposed stroke-dasharray:5 3
  class A,P,R outcome
  class B,C,S risk
  class Q decision
  class P,Q,R,S proposed
  style NOW fill:none,stroke:#C0392B
  style PLAN fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```
