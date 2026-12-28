# Diagram proposals: Machine capacity at a glance: Obsidian and the Mac menu bar

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/machine_capacity_at_a_glance/machine_capacity_at_a_glance__final.md
producer: bob-cli-19n.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## capacity-access

```yaml
anchor: |-
  this route also accepts an exact, configured Tailscale login.
question: |-
  When would Bob need paired tokens?
illustrates: |-
  The proposed test checks the Mac’s Tailscale login on all three gateways before choosing between exact login checks and pairing Bob with each gateway.
caption: If any gateway misses the expected login during testing, Bob would pair with each gateway and store the tokens on the Mac.
review: "606.527×938 px, fit 95.2%. Both setup branches and the per-request check are clear, with no overlapping arrows or labels. 1 revision."
```

```mermaid
---
title: "When would Bob need paired tokens?"
accTitle: "Proposed access to machine capacity"
accDescr: "First check the Mac login on all three gateways. If the test fails, pair Bob with each gateway. If it passes, allow a capacity read without a token only for the configured Tailscale login."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 18
    wrappingWidth: 260
---
flowchart TD
  PROBE["`**Proposed test from the Mac**<br/>Include its own gateway`"]
  ALL{{"`**Expected login on all three?**`"}}
  PAIR["`**Fallback**<br/>Pair Bob once per gateway`"]
  TOKENS["`**Store tokens**<br/>On the Mac`"]
  READ["`**Proposed capacity read**<br/>Without a token`"]
  MATCH{{"`**Exact login match?**`"}}
  ALLOW["`**Allow read**<br/>Capacity only`"]
  DENY["`**Refuse read**<br/>Audit the refusal`"]
  PROBE -.->|"check Tailscale login"| ALL
  ALL -.->|"No"| PAIR
  PAIR -.-> TOKENS
  ALL -.->|"Yes"| READ
  READ -.->|"check configured login"| MATCH
  MATCH -.->|"Yes"| ALLOW
  MATCH -.->|"No or absent"| DENY
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class PROBE,READ,PAIR,TOKENS,ALLOW focus
  class ALL,MATCH decision
  class DENY risk
  class PROBE,READ,ALL,PAIR,TOKENS,MATCH,ALLOW,DENY proposed
```

## capacity-rescans

```yaml
anchor: |-
  The gateway only reads it, so a request never starts a scan or Python.
question: |-
  What triggers a capacity rescan?
illustrates: |-
  The proposed scheduler checks for changed runner slots and enforces a minimum interval between rescans while the gateway serves the capacity file independently.
caption: SASE would publish every 15 seconds but rescan only after runner slots change and at least 30 seconds have passed since the last scan.
review: "704.917×885 px, fit 92.6%. Both rescan conditions and the independent read path are legible. Arrows and labels are clear. 1 revision."
```

```mermaid
---
title: "What triggers a capacity rescan?"
accTitle: "Proposed rescan policy in SASE"
accDescr: "The scheduler publishes every 15 seconds. It rescans only when runner slots change and at least 30 seconds have passed since a rescan. The gateway only reads the file."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 14
    wrappingWidth: 210
---
flowchart TB
  subgraph PUB["Scheduler · Proposed check"]
    TICK["`**Runner capacity**<br/>Every 15 seconds`"]
    CHANGED{{"`**Slots changed?**`"}}
    TIME{{"`**Last scan at least<br/>30 seconds ago?**`"}}
    SCAN["`**Rescan records**`"]
    SKIP["`**Skip rescan**`"]
    FILE["`**Write capacity file**<br/>After either path`"]
    TICK -.-> CHANGED
    CHANGED -.->|"Yes"| TIME
    CHANGED -.->|"No"| SKIP
    TIME -.->|"Yes"| SCAN
    TIME -.->|"No"| SKIP
    SCAN -.-> FILE
    SKIP -.-> FILE
  end
  subgraph READ["Gateway · Proposed read"]
    REQ["`**Bob asks**<br/>for capacity`"]
    GET["`**Read file**<br/>No scan or Python`"]
    REPLY["`**Return reading**<br/>Include its age`"]
    REQ -.-> GET
    GET -.-> REPLY
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class TICK,SCAN,SKIP,REQ,GET focus
  class CHANGED,TIME decision
  class FILE,REPLY outcome
  class TICK,CHANGED,TIME,SCAN,SKIP,FILE,REQ,GET,REPLY proposed
  style PUB fill:none,stroke:#3B78C2
  style READ fill:none,stroke:#3B78C2
```

## reading-expiry

```yaml
anchor: |-
  Each row carries a `stale_at` time, so an app can switch to `–` even if bob stops working.
question: |-
  When does the app show a dash?
illustrates: |-
  The proposed exchange shows how a missing gateway reply affects one row and how the app can retire an old reading even if Bob stops.
caption: A missing reply affects only its machine, and each row’s expiry time lets the app hide readings older than three minutes.
review: "645.5×706 px, fit 100.0%. The two failure cases are distinct. Labels, arrows and notes fit cleanly. 2 revisions."
```

```mermaid
---
title: "When does the app show a dash?"
accTitle: "Proposed handling of a missing or expired capacity reading"
accDescr: "Bob asks for capacity in parallel. If one gateway does not answer, only that row shows a dash. If a reading arrives, the app receives an expiry time and can hide that reading even if Bob stops."
config:
  sequence:
    actorMargin: 52
    width: 130
    messageMargin: 30
    mirrorActors: false
    diagramMarginX: 18
    diagramMarginY: 15
---
sequenceDiagram
  autonumber
  participant A as App
  participant B as Bob
  participant G as One gateway
  Note over A,G: Proposed capacity check for one machine
  A-->>B: Ask for capacity
  B-->>G: Ask all gateways<br/>in parallel<br/>2-second limit
  alt No reply
    B-->>A: This row alone<br/>is unavailable
    Note over A,G: The app shows a dash without a gauge for that row.
  else Valid reading
    G-->>B: Count and age<br/>by gateway clock
    B-->>A: Count and expiry<br/>for this row
    Note over A,G: Once the reading is over 3 minutes old, the app<br/>can show a dash even if Bob has stopped.
  end
```
