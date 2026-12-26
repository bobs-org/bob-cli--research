# Diagram proposals: Link each report's reading task to the agent task that asked for it

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/link_reports_to_agent_tasks/link_reports_to_agent_tasks__final.md
producer: research.bob-cli-188.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## new-reading-tasks

```yaml
anchor: |-
  `Insert` branch, and only when `kind == ReadingTaskKind::Birth`.
question: |-
  When would Bob add a link to a reading task?
illustrates: |-
  The proposed rule requires both Insert and Birth because adoption and reopening each
  satisfy only one of those conditions.
caption: Bob would link a newly inserted reading task to its matched agent task once, leaving adopted and reopened tasks alone.
review: "641.814×650 px, fit 100.0%, question and visual checks passed, both tests and their exceptions are clear, no crossings, 1 revision"
```

```mermaid
---
title: "Which reading tasks would Bob link?"
accTitle: "Proposed test for adding a plain link"
accDescr: "With a valid agent target, Bob would add a plain link only when it inserts a reading task of kind Birth. Adoption and reopening each pass only one test."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 22
    wrappingWidth: 250
---
flowchart TD
  TARGET["`**Proposed rule**<br/>Valid agent task`"]
  INSERT{{"`**Inserting a reading task?**`"}}
  BIRTH{{"`**Is its kind Birth?**`"}}
  ADOPT["`**No link added**<br/>Adoption counts as Birth`"]
  REOPEN["`**No link added**<br/>Reopening counts as Insert`"]
  NEW["`**One plain link**<br/>First capture or reread`"]
  TARGET -.-> INSERT
  INSERT -.->|"No"| ADOPT
  INSERT -.->|"Yes"| BIRTH
  BIRTH -.->|"No"| REOPEN
  BIRTH -.->|"Yes"| NEW
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class TARGET,ADOPT,REOPEN muted
  class INSERT,BIRTH decision
  class NEW outcome
  class TARGET,ADOPT,REOPEN,INSERT,BIRTH,NEW proposed
```

## label-picker

```yaml
anchor: |-
  `Enter` at that point keeps the link plain.
question: |-
  Which key keeps the reading task open, and what does accepting the top suggestion do?
illustrates: |-
  Enter keeps the link plain, while Tab accepts today’s top suggestion, `implemented by`,
  closing the reading task and moving its open dependents to the agent task.
caption: In the label picker, Enter keeps the reading task open and Tab accepts the current suggestion to close it and move its open dependents.
review: "617.594×804 px, fit 100.0%, question and visual checks passed, both key paths and the two effects of the label are legible, 1 revision"
```

```mermaid
---
title: "Which key keeps the reading task open?"
accTitle: "Choosing a label for the proposed plain link"
accDescr: "Open Links with Ctrl+Shift+L and edit the label with Ctrl+Enter. Enter keeps the link plain. Tab accepts the current top suggestion, implemented by, which closes the reading task and moves its open dependents to the agent task."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 22
    wrappingWidth: 240
---
flowchart TD
  START["`**Proposed plain link**<br/>Reading task open`"]
  LINKS["`**Links**<br/>Agent task selected`"]
  PICK{{"`**Which label picker key?**`"}}
  PLAIN["`**Plain link**<br/>Reading task stays open`"]
  LABEL["`**Top suggestion today**<br/>implemented by`"]
  CLOSE["`**Reading task**<br/>Closes`"]
  MOVE["`**Open dependents**<br/>Move to the agent task`"]
  START -.->|"Ctrl+Shift+L"| LINKS
  LINKS -->|"Ctrl+Enter"| PICK
  PICK -->|"Enter"| PLAIN
  PICK -->|"Tab"| LABEL
  LABEL --> CLOSE
  LABEL --> MOVE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class START,LINKS,LABEL focus
  class START proposed
  class PICK decision
  class PLAIN,CLOSE,MOVE outcome
```

## filing-on-failure

```yaml
anchor: |-
  A malformed address exits 2 before any work.
question: |-
  Which task lookup or address failures would stop a new report from being filed?
illustrates: |-
  The proposed file hook logs lookup failures and Bob warns about missing targets or
  self-links, but only a malformed task address stops filing.
caption: Under the proposal, Bob rejects malformed addresses but still files the report after a timeout, a missing match or an attempted self-link.
review: "733.824×784 px, fit 89.0%, question and visual checks passed, stop, warning and lookup failure paths are distinct, arrows clear, 1 revision"
```

```mermaid
---
title: "When would the proposal block filing a report?"
accTitle: "Proposed fallback rules for a new report reading task"
accDescr: "The hook logs a failed lookup and files without a link. A malformed address stops Bob before filing. A missing target or self-link only causes a warning. A valid target gets one plain link."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 14
    wrappingWidth: 240
---
flowchart TD
  LOOKUP{{"`**Hook found task address?**`"}}
  SKIP["`**Hook logs why**<br/>File without a link`"]
  FORMAT{{"`**Valid address format?**`"}}
  STOP["`**Exit 2**<br/>No report filed`"]
  FOUND{{"`**Target exists and isn’t self?**`"}}
  WARN["`**Bob warns**<br/>File without a link`"]
  FILE["`**New reading task**<br/>File with one plain link`"]
  LOOKUP -.->|"No, including timeout"| SKIP
  LOOKUP -.->|"Yes"| FORMAT
  FORMAT -.->|"No"| STOP
  FORMAT -.->|"Yes<br/>Include queued changes"| FOUND
  FOUND -.->|"No, missing or self"| WARN
  FOUND -.->|"Yes"| FILE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class LOOKUP,FORMAT,FOUND decision
  class SKIP,WARN,FILE outcome
  class STOP risk
  class LOOKUP,SKIP,FORMAT,STOP,FOUND,WARN,FILE proposed
```
