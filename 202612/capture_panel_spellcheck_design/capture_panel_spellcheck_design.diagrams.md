# Diagram proposals: Spellcheck for the Capture Panel: Final Recommendation

Proposals for the swarm linker. Each diagram restates only what the source report says.

```yaml
source: research:202612/capture_panel_spellcheck_design/capture_panel_spellcheck_design__final.md
producer: bob-cli-19k.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## return-key

```yaml
anchor: |-
  Holding Return must never fix and then capture.
question: |-
  When does Return capture, fix one word or leave the draft alone?
illustrates: |-
  The proposed fix strip separates capture from correction, checks that the draft and word still match, and ignores repeats after a fix.
caption: With the strip closed, Return captures. With it open, holding Return can apply one fix without capturing.
review: "697.645×748 px, fit 93.6%, question and visual checks passed, 2 revisions"
```

```mermaid
---
title: "Proposed spellcheck • What does Return do?"
accTitle: "Return in the proposed capture panel"
accDescr: "Return captures with the fix strip closed. An open strip needs a suggestion and unchanged text to apply one fix. Holding Return cannot then capture."
config:
  layout: dagre
  flowchart:
    rankSpacing: 40
    nodeSpacing: 14
    wrappingWidth: 260
---
flowchart TD
  OPEN{{"`**Fix strip open?**`"}}
  CAP["`**Capture as typed**<br/>Even with typos`"]
  HAS{{"`**Any suggestions?**`"}}
  CLOSE["`**Close the strip**<br/>No change to draft`"]
  SAME{{"`**Draft and word unchanged?**`"}}
  STOP["`**Skip the fix**<br/>Text has changed`"]
  FIX["`**Apply one fix**<br/>Close strip, restore caret`"]
  HOLD["`**Ignore repeats**<br/>Until Return is released`"]
  OPEN -.->|No| CAP
  OPEN -.->|Yes| HAS
  HAS -.->|Yes| SAME
  HAS -.->|No| CLOSE
  SAME -.->|No| STOP
  SAME -.->|Yes| FIX
  FIX -.->|Return held down| HOLD
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class OPEN,HAS,SAME decision
  class CAP,FIX outcome
  class CLOSE,STOP,HOLD muted
  class OPEN,HAS,SAME,CAP,FIX,CLOSE,STOP,HOLD proposed
```

## vault-word-guard

```yaml
anchor: |-
  still mark a vault word when macOS does not know it
question: |-
  When can a word found in at least three notes still count as a possible typo?
illustrates: |-
  The proposed guard checks whether macOS knows a vault word, how long it is and how closely the first suggestion matches it.
caption: The guard caught 28 of 36 listed misspellings but missed short words like “mapp” and two-edit errors like “refererence”.
review: "667.343×994 px, fit 89.8%, question and visual checks passed, 2 revisions"
```

```mermaid
---
title: "Proposed guard • Which vault words can still be flagged?"
accTitle: "How the proposed guard treats a common vault word"
accDescr: "A vault word unknown to macOS remains a possible typo only with at least six letters and a first suggestion one edit away that keeps the first letter."
config:
  layout: dagre
  flowchart:
    rankSpacing: 36
    nodeSpacing: 14
    wrappingWidth: 260
---
flowchart TD
  WORD["`**Vault word**<br/>In at least three notes`"]
  KNOWN{{"`**Does macOS know it?**`"}}
  LENGTH{{"`**At least six letters?**`"}}
  FIRST["`**First suggestion**<br/>Check once per word`"]
  EDIT{{"`**One edit away?**`"}}
  LETTER{{"`**Same first letter?**`"}}
  CLEAR["`**No spelling mark**<br/>Any of these cases`"]
  FLAG["`**Possible typo**<br/>All guard conditions met`"]
  WORD -.-> KNOWN
  KNOWN -.->|Yes| CLEAR
  KNOWN -.->|No| LENGTH
  LENGTH -.->|"No, as in “mapp”"| CLEAR
  LENGTH -.->|Yes| FIRST
  FIRST -.-> EDIT
  EDIT -.->|"No, as in “refererence”"| CLEAR
  EDIT -.->|Yes| LETTER
  LETTER -.->|No| CLEAR
  LETTER -.->|Yes| FLAG
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class KNOWN,LENGTH,EDIT,LETTER decision
  class WORD,FIRST,FLAG focus
  class CLEAR muted
  class WORD,KNOWN,LENGTH,FIRST,EDIT,LETTER,CLEAR,FLAG proposed
```

## spelling-repaint

```yaml
anchor: |-
  and the app repaints only if one is wrong.
question: |-
  How would the app handle saved, late or unavailable spelling results?
illustrates: |-
  The app would reuse saved answers with bob’s colors and repaint after a background check only if it finds a typo.
caption: Saving results by word keeps late answers from marking unrelated text. A slow or missing checker stays quiet.
review: "747.201×752 px, fit 87.4%, question and visual checks passed, 2 revisions"
```

```mermaid
---
title: "Proposed spellcheck • When does the app repaint?"
accTitle: "Spelling results and repaint timing in the proposed capture panel"
accDescr: "A missing word list disables spelling. The app reuses answers by word with the draft colors. New checks run in the background and trigger a repaint only for a typo."
config:
  layout: dagre
  flowchart:
    rankSpacing: 86
    nodeSpacing: 36
    wrappingWidth: 260
---
flowchart TD
  SENT{{"`**Did bob send<br/>spelling.words?**`"}}
  OFF["`**Older bob**<br/>Spelling off`"]
  SAVED{{"`**Result saved for this word?**`"}}
  EMPTY["`**Empty list**<br/>No checks`"]
  CHECK["`**Background check**<br/>Ask macOS`"]
  NOW["`**Use saved result**<br/>With bob’s colors`"]
  SLOW["`**No marks**<br/>No error`"]
  FINE["`**No repaint**<br/>Word is correct`"]
  WRONG["`**Repaint**<br/>Match by word`"]
  SENT -.->|No| OFF
  SENT -.->|Yes, with words| SAVED
  SENT -.->|Yes, empty| EMPTY
  SAVED -.->|No| CHECK
  SAVED -.->|Yes| NOW
  CHECK -.->|Slow or missing| SLOW
  CHECK -.->|Correct| FINE
  CHECK -.->|Wrong| WRONG
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class SENT,SAVED decision
  class CHECK,NOW,WRONG focus
  class OFF,EMPTY,SLOW,FINE muted
  class SENT,OFF,EMPTY,SAVED,NOW,CHECK,SLOW,FINE,WRONG proposed
```
