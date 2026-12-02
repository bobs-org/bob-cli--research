# Diagram proposals: Capture Panel Latency: Consolidated Research and Recommended Plan

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/capture_panel_latency/capture_panel_latency__final.md
producer: research.7b.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams; smoke render used Puppeteer --no-sandbox; negative-parse check passed"
```

## session-gate

```yaml
anchor: |-
  suite on the Mac. If vault-scale lanes still miss their budgets **and** the remainder
question: |-
  When should capture gain a warm session?
illustrates: |-
  The Phase 3 gate escalates to a warm read-only session only when Mac p95 still misses after Phases 1–2 and per-process setup explains the remainder.
caption: After algorithm, cache, and panel fixes, only Mac 95th-percentile budget misses caused by per-process setup justify a warm read-only session.
review: "543.782×738 px, fit 100.0%; question, visual, and source-trace checks passed; 1 visual revision"
```

```mermaid
---
title: "When should capture gain a warm session?"
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 18
    wrappingWidth: 225
---
flowchart TD
  AGAIN["`**Re-measure Mac p95**<br/>After Phases 1–2`"]
  MISS{{"`**Budgets still missed?**`"}}
  SETUP{{"`**Is setup the cause?**`"}}
  STAY["`**No session escalation**<br/>Gate not met`"]
  SESSION["`**Proposed warm session**<br/>Read lanes only`"]
  AGAIN -->|evaluate| MISS
  MISS -->|No| STAY
  MISS -->|Yes| SETUP
  SETUP -->|No: algorithms or UI| STAY
  SETUP -.->|Yes: walk, stat, cache decode| SESSION
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class AGAIN focus
  class MISS,SETUP decision
  class STAY,SESSION outcome
  class SESSION proposed
```

## cache-livelock

```yaml
anchor: |-
  the consequence: parse p95 **1,703 ms**, max 2,477 ms, and the 17-kill/7.4 s
question: |-
  Why can typing after a commit prevent recovery?
illustrates: |-
  Commit-time cache deletion and kill-and-respawn interact so new keystrokes prevent the drawer cache from landing, while targeted invalidation and latest-wins scheduling remove those causes.
caption: After commit, repeated cancellation can prevent cache recovery; the proposal patches touched entries and preserves in-flight reads.
review: "775×601 px, fit 84.2%; question, visual, and source-trace checks passed; 1 visual revision"
```

```mermaid
---
title: "Why can typing after commit prevent recovery?"
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 24
    wrappingWidth: 195
---
flowchart TD
  subgraph FIX["Proposed: repair both causes"]
    direction TB
    PATCH["`**Capture commit**<br/>Patch or mark touched entries stale`"]
    LAZY["`**Next parse**<br/>Lazy load; serve stale snapshot`"]
    QUEUE["`**Newer draft**<br/>Keep newest pending; preserve in-flight read`"]
    PATCH -.->|next keystroke| LAZY
    LAZY -.->|typing during in-flight read| QUEUE
  end
  subgraph TODAY["Today: cache destruction and restart"]
    direction TB
    DELETE["`**Capture commit**<br/>Deletes whole caches`"]
    PARSE["`**Next parse**<br/>Rebuilds drawer catalog`"]
    KILL["`**Newer draft**<br/>Kills in-flight parse`"]
    DELETE -->|next keystroke| PARSE
    PARSE -->|typing before cache rewrite| KILL
    KILL -->|restart; cache still absent| PARSE
  end
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class DELETE,PARSE,KILL risk
  class PATCH,LAZY,QUEUE outcome
  class PATCH,LAZY,QUEUE proposed
  style TODAY fill:none,stroke:#C0392B
  style FIX fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

## session-boundary

```yaml
anchor: |-
  fallback to spawning. **Submit stays a fresh `bob capture`** behind its existing
question: |-
  How would a session preserve CLI behavior and submit safety?
illustrates: |-
  The proposed session handles read lanes with exact CLI stdout bytes and fallback to spawning, while submit stays a fresh bob capture behind its stale-preimage guards.
caption: The proposed session serves read lanes with CLI-equivalent bytes and spawning fallback; submit remains a fresh command with stale-preimage guards.
review: "544.910×716 px, fit 100.0%; question, visual, and source-trace checks passed; 1 visual revision"
```

```mermaid
---
title: "How would a session keep submit safe?"
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 18
    wrappingWidth: 210
---
flowchart TD
  ROUTE{{"`**Read or submit?**`"}}
  SESSION["`**Proposed bob session**<br/>Existing capture arguments`"]
  SPAWN["`**Spawn fallback**<br/>Existing command`"]
  RESULT["`**Mac read response**<br/>Exact CLI stdout bytes`"]
  SUBMIT["`**Fresh bob capture**<br/>Stale-preimage guards`"]
  ROUTE -.->|Read only| SESSION
  ROUTE -->|Submit| SUBMIT
  SESSION -.->|Read response| RESULT
  SESSION -.->|Fallback to spawning| SPAWN
  SPAWN -->|Read response| RESULT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class SESSION,SPAWN focus
  class ROUTE decision
  class RESULT,SUBMIT outcome
  class SESSION proposed
```
