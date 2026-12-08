---
title: "Can the capture panel change a note's parent?"
date: 2026-12-08
question: >-
  Is it possible to change an Obsidian note file's parent from the capture panel
  currently? If so, how? Does the recently added reference-note support exist, and how
  is it used?
---

# Can the capture panel change a note's parent?

## TL;DR

- **The capture panel itself has no "change parent" gesture.** You can't reparent a note
  of any kind from the capture draft. Its parent-related pickers only choose a parent
  when a note is created (for example, **File under** for a new bare-URL reference).
- **The reference-note feature is real and shipped yesterday** (epic `bob-cli-vg`,
  2026-12-07, in `bob 0.8.0`). Its home in the Mac app is the **Bob Refs** panel, not the
  capture panel. From the capture panel, press **Ctrl+Tab** to swap to Bob Refs, select
  the reference, and press **⇧⌘M** (**Change Parent**).
- **Other notes** (areas, projects, notebooks, albums, records): use Obsidian's
  **Ctrl+Shift+-** (*Change parent note*), which rewrites `parent:` directly.
- **Indirect capture-panel route (task-owned references only):** a capture **move**
  (`@note+ref-id > @dest`) of a reference's reading task now carries the reference note's
  `parent:` along with it. The panel's move card doesn't show that side effect yet.

## Which surface to use

```mermaid
---
title: "Where do I change this note's parent?"
accTitle: "Choosing a surface to change a note's parent"
accDescr: "Reference notes go through bob ref reparent from Bob Refs, Obsidian, or the terminal; other notes use Obsidian's Change parent picker. The capture panel has no direct gesture."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 18
    wrappingWidth: 260
---
flowchart TD
  Q1{{"`**Is it a ref/ note?**`"}}
  Q2{{"`**Where are you?**`"}}
  CP["`**Capture panel**<br/>no Change Parent gesture`"]
  REFS["`**Bob Refs › Change Parent**<br/>select ref, press ⇧⌘M`"]
  OBS["`**Obsidian on the ref note**<br/>Ctrl+Shift+- home picker`"]
  CLI["`**Terminal**<br/>bob ref reparent REF PARENT`"]
  ANY["`**Obsidian Change parent**<br/>Ctrl+Shift+- rewrites parent:`"]
  ENGINE["`**bob ref reparent**<br/>moves task, embed, parent:`"]
  Q1 -->|"Yes"| Q2
  Q1 -->|"No: area, project,<br/>notebook, album, record"| ANY
  Q2 -->|"Capture panel"| CP
  CP -->|"Ctrl+Tab switches"| REFS
  Q2 -->|"Obsidian"| OBS
  Q2 -->|"Terminal"| CLI
  REFS -->|"runs"| ENGINE
  OBS -->|"runs"| ENGINE
  CLI -->|"is"| ENGINE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class Q1,Q2 decision
  class REFS,OBS,CLI,ANY,ENGINE outcome
  class CP risk
```

*Every reference-note path ends in one command, `bob ref reparent`. Non-reference notes
use Obsidian's picker. The capture panel hands off to Bob Refs.*

| Surface | Gesture | Works on | What it does |
| --- | --- | --- | --- |
| **Capture panel** (Mac) | none | — | No reparent action; **Ctrl+Tab** swaps to Bob Refs with the draft kept |
| **Bob Refs** (Mac) | **⇧⌘M** or **⌘K › Change Parent…** | `ref/` notes | Destination picker → dry-run preview → **Return** applies → **⌘Z** moves back |
| **Obsidian, ref note** | **Ctrl+Shift+-**; Ref Card **Lives under** row; a YAML `parent:` edit then **Done** | `ref/` notes | Home picker or **Move the reading task to X?** prompt → `bob ref reparent` |
| **Obsidian, any other note** | **Ctrl+Shift+-** (*Change parent note*) | areas, projects, notebooks, albums, records | Rewrites only `parent:` (refuses cycles; one undo reverts) |
| **Terminal** | `bob ref reparent <REF> <PARENT>` (`-d` to preview; `-P <PARENT> <REF>...` for a batch) | `ref/` notes | The engine every reference gesture above calls |

## How to do it starting from the capture panel

```mermaid
---
title: "From the capture panel to a moved reference"
accTitle: "Change Parent flow starting from the capture panel"
accDescr: "Ctrl+Tab swaps to Bob Refs, Shift-Command-M opens Change Parent, each pick previews a dry run, Return applies, Command-Z offers a move back."
config:
  sequence:
    actorMargin: 28
    width: 120
    messageMargin: 26
---
sequenceDiagram
  autonumber
  actor You
  participant CP as Capture panel
  participant Refs as Bob Refs
  participant Bob as bob
  You->>CP: Ctrl+Tab
  CP->>Refs: swap (draft kept)
  You->>Refs: select reference, ⇧⌘M
  You->>Refs: pick destination
  Refs->>Bob: ref reparent -d
  Bob-->>Refs: preview from → to
  You->>Refs: Return
  Refs->>Bob: ref reparent -o
  Bob-->>Refs: Now lives under X
  Note over You,Refs: ⌘Z = move back
```

*Change Parent is one hop away. Each pick shows Bob's dry run, Return applies it
offline, and ⌘Z runs the reverse reparent.*

Details worth knowing (Bob Mac Capture `docs/refs.md` § Change Parent card):

- The picker ranks destinations as follows: children of the current parent, then its
  siblings, then last-used, then cache order. Typing filters the list.
- The preview shows from → to, whether the reading task moves or only `parent:` changes,
  repair or no-op, follow-ups that stay, warnings, or a refusal with a hint.
- Destinations are an area, an **open** project, or an inbox. Terminal projects and
  non-parents are refused (`terminal_project`, `not_a_parent`).
- The card appears only when the installed Bob's `__catalog` reports `ref-reparent`. The
  `bob 0.8.0` installed here does.

## What a reparent actually changes

A v2 reference "lives where its reading task lives" (`decisions:reference-parent-is-projected-eagerly`).
A reparent therefore writes three things together, in one guarded commit:

```text
 BEFORE                                   AFTER  bob ref reparent ref/papers/x.md research
 ─────────────────────────────────        ─────────────────────────────────────────────
 inbox.md                                 research.md
   - [ ] #ref [[x]] ... ^ref-x    ──────▶   - [ ] #ref [[x]] ... ^ref-x   (same id, links repaired)
 ref/papers/x.md                          ref/papers/x.md
   parent: "[[inbox]]"            ──────▶   parent: "[[research]]"
   ![[inbox#^ref-x]]  (managed embed) ──▶   ![[research#^ref-x]]
```

- **No live task** (closed v1 tracker, legacy, or zorg note): only `parent:` changes.
- **Closed task archived under `done/`:** the task is transplanted into the destination's
  archive under its close-month heading.
- **Hand-editing `parent:` no longer gets silently reverted.** The scan still restores
  `parent:` from the task, but it now reports the revert along with the
  `bob ref reparent` command that would have honored the edit.

## The indirect capture-panel route: move the reading task

As of `3fb73444`, every Bob writer that moves a reading task applies the shared
residence rule, and capture transfers are one of those writers. So you can type this in
the capture panel:

```text
@inbox+ref-x > @research
```

This moves the reading task into `research.md › Tasks`, and the reference note's
`parent:` and managed embed follow in the same write. The CLI prints
`📖 <Title> now lives under research`, and the JSON carries `ref_parents[]`.

Caveats, and why **Change Parent** is usually the better tool:

- **You must know the task's location and block id.** Transfer sources must be
  `@route+id`; the `@route+` picker helps you find them.
- **Task-owned references only.** About 63% of references have no live task, and this
  route can't move them.
- **The rule never refuses the move.** If the embed names another block, several open
  tasks claim the reference, or the destination isn't a root residence, the task still
  moves. `parent:` is left for the next scan to repair, and a warning is reported.
- **The Mac move card doesn't show the reference side effect.** Bob Mac Capture has no
  rendering for `ref_parents`, so the panel never shows the `📖 … now lives under` line,
  even though the write happens.

## Evidence

- Epic `bob-cli-vg` (*Reparent references through one shared residence rule*), closed
  2026-12-08. Its phases: `.1` residence rule, `.2` `bob ref reparent`, `.3` surfaces and
  scan reverts, `.4` archive transplant, `.5` JS twin (Ctrl+Shift+M), `.6` Obsidian
  gestures, `.7` Bob Refs Change Parent card.
- bob-cli commits: `3fb73444` (moved reading tasks drag the reference), `54e5f56f`
  (`bob ref reparent`), `4816230f` (archive transplant), `e0af0904` (scan reverts, props,
  capture-targets `parent` field); docs `docs/ref.md` § Moving a reference and
  `docs/task-move.md`.
- Bob Mac Capture: `docs/refs.md` § Change Parent card, `docs/keyboard.md` (Shift-Command-M),
  `Sources/RefsCore/RefsReparent*.swift`. `Sources/CaptureCore/CaptureRefFileUnder.swift`
  is the creation-time **File under** picker, not a reparent. `ref_parents` appears
  nowhere in `Sources/`.
- bob-plugins: `docs/bob-navigation-hotkeys.md` (Change parent note, Ctrl+Shift+-, and
  the reference home picker), `docs/ref-card.md` (Lives under row),
  `docs/property-editor.md` (YAML Done → **Move the reading task to X?**).
- Decision `decisions:reference-parent-is-projected-eagerly`; installed `bob 0.8.0`
  exposes `bob ref reparent` and the `ref-reparent` catalog entry.
