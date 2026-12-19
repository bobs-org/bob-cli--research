# Diagram proposals: Flagged Bank Row Groups: Consolidated Design for `bob#^flagged-bank-row-groups`

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/flagged_bank_row_groups/flagged_bank_row_groups__final.md
producer: research.9s.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## morning-review

```yaml
anchor: |-
  so the updated conversation re-enters `NEW`
question: |-
  When would a new or expanded flag task enter NEW for morning review?
illustrates: |-
  The proposed rules show which flag tasks enter NEW, which keep their lanes, and why a closed task or a duplicate link to that task blocks an append.
caption: New tasks enter NEW, and adding rows to a stamped, unscheduled Ready task returns it to that morning review queue.
review: "734.366×936 px, fit 88.9%. Both routes to NEW, refusal, and retained lanes were legible with no crossings. Question and visual checks passed after 1 revision."
```

```mermaid
---
title: "When would a flag task enter NEW?"
accTitle: "When would a flag task enter NEW?"
accDescr: "In the proposed design, a new task enters morning review. An expanded Ready task can re-enter NEW, while Next and In Progress tasks keep their lanes."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 245
---
flowchart TD
  MODE{{"`**New task or append?**`"}}
  BIRTH["`**New Ready task**<br/>No freshness stamp`"]
  BLOCK{{"`**Task closed or link exists?**`"}}
  STOP["`**Append refused**<br/>Nothing changes`"]
  LANE{{"`**Which task state?**`"}}
  CLEAR["`**Reset review**<br/>Clear freshness and keeps`"]
  STAY["`**Stay in lane**<br/>Add the rows`"]
  NEW["`**NEW**<br/>Morning review`"]
  MODE -.->|"New"| BIRTH
  MODE -.->|"Append"| BLOCK
  BLOCK -.->|"Yes"| STOP
  BLOCK -.->|"No"| LANE
  LANE -.->|"Ready, stamped<br/>and unscheduled"| CLEAR
  LANE -.->|"Next or<br/>In Progress"| STAY
  BIRTH -.->|"Enters"| NEW
  CLEAR -.->|"Re-enters"| NEW
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class MODE,BLOCK,LANE decision
  class STOP,STAY muted
  class BIRTH,CLEAR,NEW outcome
  class MODE,BLOCK,LANE,STOP,STAY,BIRTH,CLEAR,NEW proposed
```

## row-or-day

```yaml
anchor: |-
  Never mint a synthetic trailing block ID on an unimported bank row
question: |-
  When would the task link to a bank row, link to a day, or refuse the request?
illustrates: |-
  The proposed writer distinguishes a unique row ID from a verified typed row awaiting import and rejects unknown or duplicate IDs and stale row text.
caption: A unique ID points to the exact row, while a verified row awaiting import gets a day link without a new ID.
review: "671.002×610 px, fit 97.3%. Both ways to refuse the request and both link targets were clear with separate arrowheads. Question and visual checks passed after 1 revision."
```

```mermaid
---
title: "Where would a bank flag task link back?"
accTitle: "Where would a bank flag task link back?"
accDescr: "The proposed task links to a unique bank row by ID or to its day heading for a verified typed row. Stale text and ambiguous or unknown IDs stop the write."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 16
    wrappingWidth: 210
---
flowchart TD
  SEL{{"`**How is the row identified?**`"}}
  ID{{"`**How many ID matches?**`"}}
  LINE{{"`**Row text unchanged?**`"}}
  ROW["`**Link to row**<br/>Use its block ID`"]
  DAY["`**Link to day heading**<br/>No new ID`"]
  STOP["`**Refuse the write**<br/>No files change`"]
  SEL -.->|"Bank row ID"| ID
  SEL -.->|"Typed row without ID<br/>Use file and line"| LINE
  ID -.->|"One"| ROW
  ID -.->|"None or several"| STOP
  LINE -.->|"No, stale text"| STOP
  LINE -.->|"Yes"| DAY
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class SEL,ID,LINE decision
  class ROW,DAY outcome
  class STOP risk
  class SEL,ID,LINE,ROW,DAY,STOP proposed
```

## guarded-flag-write

```yaml
anchor: |-
  `[Undo]` verifies current postimages on every touched file and restores exact preimages
question: |-
  How would Bob protect edits if a flag request is stale, a write fails, or someone chooses Undo?
illustrates: |-
  The proposed writer refuses stale rows before editing, rolls back a failed write automatically, and checks every affected file before Undo restores the originals.
caption: After the editor saves open notes, Bob would reject stale requests, roll back failed writes, and check every file before Undo.
review: "674.5×1066 px, fit 83.8%. Refusal, automatic rollback, and optional Undo were distinct and the shorter layout cleared the fit threshold. Question and visual checks passed after 1 revision."
```

```mermaid
---
title: "How would Bob protect edits during flagging?"
accTitle: "How would Bob protect edits during flagging?"
accDescr: "The proposal checks saved rows, rolls back a failed write, and offers Undo after success. Undo checks every touched file before restoring earlier contents."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 245
---
flowchart TD
  CHECK{{"`**Row text unchanged?**`"}}
  REFUSE["`**Refuse stale request**<br/>No flag edits`"]
  WRITE["`**Write under vault lock**<br/>Task and statement together`"]
  VERIFY{{"`**All edits verified?**`"}}
  ROLL["`**Automatic rollback**<br/>Restore original files`"]
  OK["`**Success**<br/>Clear marks and offer Undo`"]
  GUARD["`**Check all touched files**<br/>Compare with saved versions`"]
  RESTORE["`**Undo**<br/>Restore original files`"]
  CHECK -.->|"No"| REFUSE
  CHECK -.->|"Yes"| WRITE
  WRITE -.->|"Verify all edited notes"| VERIFY
  VERIFY -.->|"No"| ROLL
  VERIFY -.->|"Yes"| OK
  OK -.->|"If Undo is chosen"| GUARD
  GUARD -.->|"All files match"| RESTORE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class CHECK,VERIFY decision
  class WRITE,OK,GUARD,RESTORE outcome
  class REFUSE,ROLL risk
  class CHECK,VERIFY,WRITE,OK,GUARD,RESTORE,REFUSE,ROLL proposed
```
