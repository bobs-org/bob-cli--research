---
title: "Prose notes ⇄ prose sections in Obsidian"
description: "How to turn a heading section into its own prose note and fold it back, with one key (Ctrl+Shift+E) or bob prose extract / inline."
date: 2026-11-29
---

# Prose notes ⇄ prose sections in Obsidian

> **TL;DR.** One key does both directions: **Ctrl+Shift+E**, then **Enter** to confirm.
>
> - **Section → note:** put the cursor anywhere inside a heading's section, press Ctrl+Shift+E. The section moves into a new prose note, and the heading keeps a one-link stub.
> - **Note → section:** put the cursor on that stub bullet or its heading (or at the top of the prose note, above its first heading), press Ctrl+Shift+E. The note's body goes back under the heading, and the note is trashed.
>
> Both directions show a diff preview first. Nothing is written until you press Enter. Each write is one git commit.

## 1. The round trip

```mermaid
---
title: "What does one round trip change?"
config:
  flowchart:
    rankSpacing: 40
    nodeSpacing: 20
    wrappingWidth: 260
---
flowchart TD
  subgraph SEC["Section form · one note"]
    H1["`**garden.md** · project<br/>## Soil plan<br/>body + ### Why compost`"]
  end
  subgraph NOTE["Note form · two notes"]
    H2["`**garden.md** · project<br/>## Soil plan<br/>- [[garden_soil_plan]] stub`"]
    P["`**garden_soil_plan.md** · prose<br/>body + ## Why compost`"]
    H2 <-->|"stub link down,<br/>parent: link up"| P
  end
  H1 ==>|"extract<br/>on the heading"| H2
  H2 -->|"inline<br/>on the stub"| H1
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class H1,H2 focus
  class P outcome
  style SEC fill:none,stroke:#3B78C2
  style NOTE fill:none,stroke:#2E7D4F
```

*Extract moves a heading's body into a new prose note and leaves the heading plus a one-link stub. Inline reverses it exactly. The heading line never changes.*

## 2. Before and after (real output)

I ran this on a throwaway vault with bob 0.6.0. The section is `## Soil plan` in the project note `garden.md`. Another note, `journal.md`, links to `[[garden#Why compost]]`.

<table>
<tr><th>Before: section form</th><th>After: note form</th></tr>
<tr><td valign="top">

**garden.md**
```markdown
## Soil plan

Raised beds get a 60/40 mix of
topsoil and compost.

### Why compost

It holds water and feeds the
soil life.

## Notes
```

**journal.md**
```markdown
See [[garden#Why compost]].
```

</td><td valign="top">

**garden.md** (the heading stays and gets a stub)
```markdown
## Soil plan

- [[garden_soil_plan|Soil plan]]

## Notes
```

**garden_soil_plan.md** (new)
```markdown
---
parent: "[[garden]]"
type: "[[prose]]"
created: 2026-11-29T07:34:15-0500
title: Soil plan
extracted_from: "[[garden]]"
extracted_heading: Soil plan
section_numbers: false
---

Raised beds get a 60/40 mix of
topsoil and compost.

## Why compost

It holds water and feeds the
soil life.
```

**journal.md** (link repaired)
```markdown
See [[garden_soil_plan#Why compost]].
```

</td></tr>
</table>

*(Lines are wrapped here to fit the table. bob keeps the body text exactly as written.)*

Three things to notice:

1. **Headings shift up a level.** `### Why compost` becomes `## Why compost`. Inline shifts them back down.
2. **Links are fixed across the vault.** Links into the moved text are rewritten to point at the new note, and inline points them back.
3. **Preview first, one commit after.** The preview ended with `counts: 3 notes, 1 link, layout 0, replaced 0` and `Preview only · rerun with -w to write`. The write made one commit: `bob prose extract: garden § Soil plan → garden_soil_plan`. The inline preview that followed showed `garden.md` and `journal.md` going back to their original text.

## 3. What Ctrl+Shift+E decides

```mermaid
---
title: "What does Ctrl+Shift+E do at my cursor?"
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 16
    wrappingWidth: 260
---
flowchart TD
  RUN["`**bob prose extract -l LINE**<br/>always tried first`"]
  Q1{{"`**Section eligible?**`"}}
  Q2{{"`**On a prose stub?**`"}}
  Q3{{"`**Above first heading?**`"}}
  EX["`**Extract preview**<br/>editable note name`"]
  IN1["`**Inline preview**<br/>for the linked note`"]
  IN2["`**Inline preview**<br/>for this prose note`"]
  NO["`**Refusal notice**<br/>bob's message and hint`"]
  RUN --> Q1
  Q1 -->|Yes| EX
  Q1 -->|No| Q2
  Q2 -->|"Yes · stub-section"| IN1
  Q2 -->|No| Q3
  Q3 -->|"Yes · prose note with parent"| IN2
  Q3 -->|No| NO
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class Q1,Q2,Q3 decision
  class EX,IN1,IN2 outcome
  class NO risk
```

*The plugin always tries extract first. It falls back to inline only when bob reports that the cursor is on a stub, or at the top of a prose note that has a parent. Otherwise it shows bob's reason.*

The preview modal shows bob's summary, link counts, findings, and a diff for each file. When extracting, you can rename the new note. Press **Enter** to confirm, or **Esc**, **q**, or **Ctrl+[** to cancel.

## 4. What can move, and what refuses

| | Works ✅ | Refuses ❌ |
|---|---|---|
| **Extract** (section → note) | Any authored heading section (`#` to `######`) in an **area, project, or prose note**. That includes paragraphs, lists, plain checkboxes, tables, quotes, code, and empty sections. | Bob-owned sections: `## Tasks` (and everything under it), Pomodoros, Events, Highlights, Snoozed, generated catalogs, and a project's `## Notes` home · sections with `#task` lines or `^prj`/`^ref` anchors · notebooks, refs, records, and daily notes · text above the first heading (add a heading first) · a footnote split across the cut |
| **Inline** (note → section) | A prose note whose parent has **exactly one** stub section linking to it | The note has child notes · it has frontmatter keys beyond bob's own (for example `tags:`) · there is no stub, or there is more than one · headings would go deeper than `######` · a block ID or footnote label clashes with one in the parent |

Every refusal comes with a message and a hint. bob never converts the surrounding note instead.

## 5. Good to know

- **Default name:** `<owner>_<slug of heading>`, saved next to the owner note so relative attachments still work. You can change it in the modal, or pass `-n STEM` on the CLI.
- **Numbering:** the new note gets `section_numbers: false`. To number it, use **Bob: Toggle section numbers**.
- **Undo:** run the opposite gesture, or `git revert` the single commit. A conversion is never half-applied.
- **Hand-made prose notes:** to inline a prose note that was never extracted, first write a stub (a heading with one bullet, `- [[that_note]]`) in its parent.
- **Not the same as "Convert note to prose note…":** that command turns a *whole* note into a prose note. No sections are involved.
- **Other ways in:** the command palette has **Extract section to prose note** and **Inline prose note into parent** for one direction only. Both are also rows in the Command Mode sheet. All of these need Obsidian desktop.

## 6. CLI equivalents

| Goal | Command |
|---|---|
| Preview extracting a section | `bob prose extract garden -s "Soil plan"` (or `-l LINE`) |
| Write it | `bob prose extract -w garden -s "Soil plan"` |
| Pick a nested heading | `-s "Soil plan#Why compost"` |
| Preview folding a note back | `bob prose inline garden_soil_plan` |
| Write it (trashes the note) | `bob prose inline -w garden_soil_plan` |

Add `-f json` to get the ProseConversion v1 response, `-o` to commit without vault sync, and `-e FINGERPRINT` to refuse if the plan changed since the preview.

## Sources

- bob-cli `docs/prose.md`, section "Prose sections: extract and inline" (commit `921a6f26`)
- bob-plugins `docs/bob-articles.md`, `plugins/bob-articles/src/030-plugin.js` (the `toggle-prose-section` command, Ctrl+Shift+E), `027-prose-conversion.js`, `045-prose-conversion-modal.js`, and the Command Mode rows in `plugins/bob-command-mode/src/160-sheet-rank.js` (commit `9350c152`)
- A live extract → inline round trip with `bob 0.6.0` in a throwaway git vault (deleted afterwards). The real vault was not touched.
