# Diagram proposals: Launching SASE agents from Google Keep notes

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/keep_notes_launch_agents/keep_notes_launch_agents__final.md
producer: research.bob-cli-15g.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## project-routing

```yaml
anchor: |-
  An unknown name goes to the inbox with a warning row
question: |-
  When does an unknown project send a note to the inbox, and when does it stay in Keep?
illustrates: |-
  An unknown project goes to the inbox with a warning on manual pull, while automatic sync flags the Keep title and waits for a correction.
caption: "For unshared, unpinned notes quiet for two minutes, unknown projects go to the inbox on pull but await correction in Keep on sync."
review: "754.953×762 px, fit 86.5%; question and visual checks passed; 1 revision"
```

```mermaid
---
title: "How would Bob route a new Keep note with #+project?"
accTitle: "Manual and automatic routing for new Keep notes"
accDescr: "A missing SASE tag or disabled sync means manual pull. An unknown project goes to the inbox on pull but waits for correction in automatic sync."
config:
  flowchart:
    rankSpacing: 17
    nodeSpacing: 12
    wrappingWidth: 240
---
flowchart TD
  NOTE["`**Proposed routing**<br/>Grouped tags or Keep labels`"]
  TAG{{"`**#sase and sync enabled?**`"}}
  PULL["`**Manual pull**<br/>Run bob gkeep pull`"]
  SYNC["`**Automatic sync**<br/>Every five minutes on athena`"]
  MP{{"`**Known project?**`"}}
  AP{{"`**Known project?**`"}}
  INBOX["`**Inbox**<br/>Warn on pull`"]
  FILE["`**Project note**<br/>Ordinary task`"]
  TASK["`**Project note**<br/>Queue for agent`"]
  HOLD["`**Keep**<br/>Flag the title`"]
  NOTE -.-> TAG
  TAG -.->|"No #sase or sync off"| PULL
  TAG -.->|"Yes to both"| SYNC
  PULL -.-> MP
  SYNC -.-> AP
  MP -.->|No| INBOX
  MP -.->|Yes| FILE
  AP -.->|Yes| TASK
  AP -.->|No| HOLD
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class NOTE,PULL,SYNC focus
  class TAG,MP,AP,HOLD,INBOX decision
  class FILE,TASK outcome
  class NOTE,TAG,PULL,SYNC,MP,AP,INBOX,FILE,TASK,HOLD proposed
```

## launch-receipt

```yaml
anchor: |-
  either the vault has not synced or the note is a copy.
question: |-
  When would pull hold a note marked as launched, archive it, or file a revision?
illustrates: |-
  Bob holds a marked note without a receipt and otherwise ignores its own title mark to tell a real edit from an unchanged note.
caption: "With a receipt, pull archives an unchanged note and saves edits beside the original task without requesting another agent."
review: "582.574×762 px, fit 100.0%; question and visual checks passed; 1 revision"
```

```mermaid
---
title: "How would pull handle a launch mark in Keep?"
accTitle: "Proposed check for Keep notes with a launch mark"
accDescr: "A missing receipt holds the note. With a receipt Bob ignores its own mark, archives an unchanged note, and saves edits separately without asking for another agent."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 18
    wrappingWidth: 245
---
flowchart TD
  NOTE["`**Proposed pull check**<br/>Keep title shows a launch`"]
  FOUND{{"`**Receipt available?**`"}}
  HOLD["`**Hold in Keep**<br/>Copy or sync delay?`"]
  CHECK["`**Compare with receipt**<br/>Ignore Bob’s title mark`"]
  EDIT{{"`**Content changed?**`"}}
  SAME["`**Archive in Keep**<br/>Skip import`"]
  NEW["`**File a revised task**<br/>No new agent request`"]
  NOTE -.-> FOUND
  FOUND -.->|No| HOLD
  FOUND -.->|Yes| CHECK
  CHECK -.-> EDIT
  EDIT -.->|No| SAME
  EDIT -.->|Yes| NEW
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class NOTE,CHECK focus
  class FOUND,EDIT,HOLD decision
  class SAME,NEW outcome
  class NOTE,FOUND,HOLD,CHECK,EDIT,SAME,NEW proposed
```

## apollo-launch

```yaml
anchor: |-
  from the agent note, which reaches athena by sync for apollo tasks.
question: |-
  If apollo runs the agent, who updates the Keep title?
illustrates: |-
  For a tailnet request on apollo, athena files the task in `dev.md` and reads the synced agent note to mark the first launch in Keep.
caption: "In the proposed handoff, apollo runs the agent and athena adds the agent’s name, start time and `@apollo` to the Keep title."
review: "743.5×681 px, fit 87.8%; question and visual checks passed; 1 revision"
```

```mermaid
---
title: "Who would update Keep for an apollo launch?"
accTitle: "Proposed handoff from athena to apollo"
accDescr: "Only athena hands the Keep note to Obsidian. The agent runs on apollo, and athena uses the synced agent note for the first launch mark."
config:
  sequence:
    actorMargin: 22
    width: 118
    height: 46
    messageMargin: 27
    mirrorActors: false
---
sequenceDiagram
  autonumber
  participant K as Google Keep
  participant A as athena
  participant V as Obsidian
  participant P as apollo
  A-->>K: Check every<br/>five minutes
  K-->>A: tailnet request<br/>for apollo
  A-->>V: File agent task<br/>in dev.md
  Note over A,V: Mac pull skips this<br/>note during handoff.
  A-->>K: Mark title<br/>as queued
  V-->>P: Task requests<br/>an agent
  Note over P: Agent starts
  P-->>A: Sync agent note with<br/>name and start time
  A-->>K: Mark title with name,<br/>time and @apollo
```
