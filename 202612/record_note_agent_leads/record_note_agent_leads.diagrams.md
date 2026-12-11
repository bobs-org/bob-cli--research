# Diagram proposals: Agent names in record note leads — consolidated research

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:202612/record_note_agent_leads/record_note_agent_leads__final.md
producer: research.91.image
check: "mmdc 12.0.0 with the PDF-mirroring config and Puppeteer --no-sandbox rendered 1 of 1 Mermaid diagrams"
```

## signed-lead-compatibility

```yaml
anchor: |-
  **Two external readers parse this lead** — this was the swarm's one hard factual
question: |-
  How do signed leads behave across the three readers today and after the proposed extensions?
illustrates: |-
  Accepting the optional actor preserves canonical notes, Links-cabinet neighbour dates and snippets, and muted Mac previews with VoiceOver text.
caption: Accepting signed leads preserves canonical notes, neighbour dates, clean snippets, and accessible Mac previews.
review: "851.312x715.031 px, fit 76.7%; question and visual checks passed; 2 look rounds, 1 layout revision tried; original retained for clearer group titles"
```

```mermaid
---
title: "How do signed leads behave across readers?"
accTitle: "Signed lead compatibility, today and proposed"
accDescr: "Three parser extensions prevent Bob from adding a second timestamp, preserve neighbour dates and clean snippets in the Links cabinet, and restore muted leads with spoken actors in Mac previews. Dashed arrows mean proposed parser extensions."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 18
    wrappingWidth: 200
---
flowchart TD
  subgraph TODAY["Today: signed leads reach existing readers"]
    direction LR
    BOB_OLD["`**Bob**<br/>Adds second timestamp`"]
    LINKS_OLD["`**Links cabinet**<br/>Loses dates; exposes lead`"]
    MAC_OLD["`**Mac preview**<br/>Renders verbatim`"]
  end
  subgraph NEXT["Proposed: readers accept the optional actor"]
    direction LR
    BOB_NEW["`**Bob**<br/>Preserves completed note`"]
    LINKS_NEW["`**Links cabinet**<br/>Keeps dates; strips lead`"]
    MAC_NEW["`**Mac preview**<br/>Muted lead; actor read aloud`"]
  end
  BOB_OLD -.->|extend parser| BOB_NEW
  LINKS_OLD -.->|extend parser| LINKS_NEW
  MAC_OLD -.->|extend parser| MAC_NEW
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class BOB_OLD,LINKS_OLD,MAC_OLD risk
  class BOB_NEW,LINKS_NEW,MAC_NEW outcome
  class BOB_NEW,LINKS_NEW,MAC_NEW proposed
  style TODAY fill:none,stroke:#C0392B
  style NEXT fill:none,stroke:#2E7D4F
```
