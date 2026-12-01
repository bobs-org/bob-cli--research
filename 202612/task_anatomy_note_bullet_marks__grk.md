# Complete the task-anatomy shape grammar: the disc is a note bullet

**Researcher:** grk · **Date:** 2026-12-01 · **Swarm suffix:** `__grk`
**Question:** How should Bob replace remaining default Obsidian discs under a task so that only note bullets keep the native bullet, and how should that land as a glossary term plus a task-anatomy decisions strand? Is the plan a good idea, and what should change?
**Peer reports:** not consulted (per swarm instructions).
**Input material:** screenshot `~/tmp/screenshots/20261201_101300.png`; `docs/task-requirements.md` §§3–4; `docs/task-tag-marks.md`; `docs/task-link-marks.md`; `src/native/task_children.rs`; `src/native/task_block_layout/`; `src/native/task_tidy/`; bob-ledger-tools drawer/req marks (`264-plugin-task-drawer-*.js`, `styles.css` req + drawer rules); block-id-prompt drawer twin; Bob Mac Capture `BlockDiffCard.drawerHeaderRow` / `RequirementMark`; glossary Task Drawer, Task Requirement, Task Link, Task Relation, Task Dependency Link, Work/Schedule/Rotten Log; decisions `capture-bullets-mirror-the-task-block`, `drawers-keep-their-names`, `task-reqs-are-met-with-their-task`, `task-deps-are-depends-on-links`, `task-log-entries-are-stamped-at-write`, `existing-task-links-carry-notes`, `consumption-keeps-notes-and-recorded-time`, `notebook-routes-write-notes`, `rotten-keeps-are-logged`; prior research `research:202611/task_reqs_display_redesign/task_reqs_display_redesign.md`.

Figures rendered with mermaid-cli 12.0.0 under the Highlights PDF config (DejaVu Sans, `securityLevel: strict`).

## Bottom line

**Yes — finish the shape grammar that Bob already wrote down.** The structural anatomy is shipped. The visual remainder is not. `docs/task-requirements.md` §4 already promises:

> a square for a task, a ring for a Task Link, a diamond for a requirement, a tray for a drawer, a **dot for a note**.

Today the default Obsidian disc still appears on log entries and can leak beside managed link widgets, so a note and a Schedule Log row scan as the same species. The screenshot Bryan attached is that collision.

**Recommended solution:** keep the native disc as the note-bullet glyph. Hide it on managed link lines and log headers so the source emoji (🪢 ⛓️ 🧱 🗓️ 🛠️ 🥀 ❌ 📬) occupies the marker slot. Give every log entry one quiet timeline tick. Leave req diamonds, drawer trays, task checkboxes, and nested-note discs alone.

**Do not** invent a unique CSS icon per log kind, per link kind, or per nested-note depth. Headers already have identity in the vault bytes. Entries already have dates and body emoji. The new work is to stop non-notes from wearing the note disc.

Ship this as a display-only anatomy forest in bob-ledger-tools (the drawer-mark pattern, extended), plus a `glossary:note-bullet` term and one composing decisions strand `task-block-has-zoned-anatomy` that records the species, the writer zones, the notes home, and the glyph remainder. Fold Reopen Log into the managed-log detector while there; it currently classifies as an ordinary authored child.

## Critique of the plan

The plan as stated: require that the only task sub-bullets using the default Obsidian disc are "note bullets" (bullets that can go in a drawer); note bullets may be top-level only when the task has no reqs; add a glossary term; add a decisions strand covering the whole anatomy, not only this glyph pass; lead a design that is intuitive, reliable, and beautiful.

**The idea is good.** It is the cheapest way to make a task's groups readable at a glance, and it rides work Bob already did:

- Capture already mirrors the task block (`decisions:capture-bullets-mirror-the-task-block`).
- Drawers already hide the native disc and paint a tray (`bob-task-drawer-render-v1`).
- Requirements already replace the checkbox with a diamond (`docs/task-requirements.md` §4).
- Tidy already knows the writer zones (`bob task tidy`, `task_block_layout`).
- The NOTES home is already a rule (`notes_drawer_birth = with_first_note`).

**The framing should shrink.** "Replace every other bullet with an appropriate symbol" invites a zoo. The test that produces a beautiful outline is narrower: **the default disc means "this can live in a drawer."** Everything else either already has a mark (checkbox, diamond, tray, source emoji, relation widget) or needs one shared family mark (log entries).

**The top-level-notes rule is already shipped.** A req-owning task files loose notes into `- **Notes**`, born only when a note lands in it. A zero-req task keeps top-level note bullets as implicit Notes members. A `^prj` task files into the project note's `## Notes` section. This pass should not force a Notes header onto every task, and it should not scoop notes that already sit under a requirement.

I would take this approach rather than a heavier one (callouts, zone background washes, a `REQUIREMENTS` drawer, rewriting log emoji out of the vault). Previous req-display research already rejected extra containers. Stay in the outliner. Paint the marker slot.

### Adjustments to the requirements

Call these out as changes to the request as written.

**ADJ-1 — One log-entry glyph, not one per log.** Schedule, Work, Rotten, Cancel, and Reopen entries all wear the same muted timeline tick. The parent header already names the log; entry bodies already carry 🍅 🎲 🤷 🍂 ✉️. Unique entry icons would compete with that and fail the "quiet" rule in `docs/task-tag-marks.md`.

**ADJ-2 — Hide the disc on link and log headers; do not paint a second icon.** `🗓️ **SCHEDULE LOG**` and `🪢 **LINKED FROM:**` already have identity in source. CSS copies of those emoji would double-icon. The drawer tray exists because drawer titles have no leading emoji (`- **Notes**`). Logs and managed links do.

**ADJ-3 — Leave zero-req top-level notes as discs.** They are note bullets. After the first-req scoop they keep the same disc under the Notes tray. That continuity is the feature.

**ADJ-4 — Treat Reopen Log as a log.** `📬 **REOPEN LOG**` is missing from `ManagedLogKind`, `DRAWER_RESERVED_KEYS`, and `drawer_is_managed_line`. Today a classifier would call it authored — a fake note bullet. Include Cancel-under-req the same way: a log header anywhere in the task block, until a nested `#task` boundary.

**ADJ-5 — Nested notes keep the same disc.** A note under a req, a note in a drawer, a nested note under a note, and a top-level note on a zero-req task are one species. A smaller or faded nested disc would re-encode depth in the mark, which is the defect the diamond pass removed from requirements.

**ADJ-6 — Mac editor stays byte-honest.** Preview and cards may draw the tick from a Bob-annotated `kind`. The capture editor keeps native `- ` bytes, matching the native-chip direction of the req-display redesign. Swift does not infer anatomy (`decisions:mac-capture-is-a-thin-client`).

**ADJ-7 — Out of scope: Pomodoro Task Link children, Gcal description bullets, notebook-only outlines.** Those are different outlines. Notebooks already hold only note bullets, so the native disc is already correct there.

## What the screenshot shows today

![Current task anatomy in Live Preview](task_anatomy_note_bullet_marks__grk_assets/current-task-anatomy.png)

The attached task (`Rank each task link with a number starting at 1!`) is a complete anatomy specimen:

| Row | Species today | Marker today |
| --- | --- | --- |
| Task line | `#task` | native checkbox |
| Orphan gray disc above "linked from" | managed link line (`🪢 **LINKED FROM:**`) | **default disc leaked beside the widget** |
| Linked-from chips + dashed `+` | relation widget | custom chrome |
| `Every next task should be required…` | requirement | diamond (shipped) |
| `WIP task ranks should be optional…` | **note bullet under a req** | default disc (correct) |
| `Notes` | drawer header | tray (shipped) |
| `This should work well with…` | **note bullet in Notes** | default disc (correct) |
| `SCHEDULE LOG` | managed log header | source 🗓️; disc may still sit under the emoji |
| Dated schedule rows | **log entries** | **default disc (collision)** |
| `ROTTEN LOG` | managed log header | source 🥀 |
| Dated rotten rows | **log entries** | **default disc (collision)** |

The two collisions that fail the glance test are **log entries wearing the note disc**, and **a leftover disc on the LINKED FROM line**. Requirement diamonds and the Notes tray already work. The nested bullet under the diamond is a note, so it should keep the disc.

Drawer CSS already documents the caret-line contract this pass must reuse: hide `.cm-formatting-list .list-bullet`, paint `::before` with a mask, and on `.cm-active` restore the native hyphen so editing is honest (`styles.css` around the `bob-task-drawer-marks` rules).

## The grammar that is already committed

`docs/task-link-marks.md` and `docs/task-requirements.md` §4 share one rule: **identity by shape, state by fill.** The committed species marks:

| Species | Marker | Slot | Status |
| --- | --- | --- | --- |
| Task | square checkbox | checkbox | native |
| Task Link | status ring | in front of the wikilink | shipped |
| Requirement | diamond family (◇ ◆ slashed →) | checkbox | shipped |
| Drawer header | tray / dashed tray if empty | list marker | shipped |
| Note bullet | default disc | list marker | **promised, not reserved** |
| Managed link header | source emoji + chips | list marker | **disc still leaks** |
| Log header | source emoji | list marker | **disc still leaks** |
| Log entry | — | list marker | **missing; wears the note disc** |

This pass fills the last three rows. It does not reopen derived-met, true-case drawers, Depends-On as source of truth, or stamped logs.

## Species of a task child

Closed set, matching `TaskChildKind` in `src/native/task_children.rs` plus descendants the layout module does not currently name:

| Species | Structural test | Can it live in a drawer? | Marker |
| --- | --- | --- | --- |
| Nested `#task` | checkbox + whole-token `#task` | no — new ownership boundary | checkbox |
| Requirement | checkbox without `#task`, parent is task or req | no — drawers hold notes | diamond |
| Drawer header | direct child, whole title bold, key not reserved | no — it *is* the drawer | tray |
| Managed link line | DEPENDS ON, BLOCKS, SUB-PROJECTS, LINKS, LINKED FROM, MOVED | no — reserved | hide disc; emoji + widget |
| Managed log header | Cancel / Schedule / Work / Rotten / **Reopen** | no — reserved | hide disc; source emoji |
| Log entry | list item under a managed log header | no | timeline tick |
| **Note bullet** | remainder: plain list item under the task, a req, a drawer, or another note | **yes** | **default disc** |

"Link bullet" in the request maps to the managed link line. "Log bullet" maps to both the log header and its entries. Pomodoro Task Link bullets (`- [[note#^id]]` under a Pomodoro) are a different outline.

A checkbox inside a drawer is never a requirement (already in `glossary:task-drawer`). It keeps a native checkbox. Fenced lines, frontmatter, quotes, and nested `#task` subtrees are boundaries, as in `taskDrawerForest` and `classify_direct_children`.

## Writer zones

Order is a writer rule plus `bob task tidy`. It is not a validity rule (`docs/task-requirements.md` §3). Inside a zone, authored order is preserved.

| # | Zone | Members | Enforced on |
| --- | --- | --- | --- |
| 1 | Cancel Log | `❌ **CANCEL LOG**` and its entries | every open task |
| 2 | Managed links | DEPENDS ON, BLOCKS, SUB-PROJECTS, LINKS, LINKED FROM (MOVED frozen) | every open task |
| 3 | Requirements | each req with its whole subtree | req-owning tasks |
| 4 | Authored | loose note bullets and nested `#task` subtasks | zero-req: notes and drawers may interleave; req-owning: subtasks only, notes scooped |
| 5 | Drawers | `NOTES` first when present, then other drawers in authored order | req-owning: NOTES-first; zero-req: interleaved with notes |
| 6 | Logs | SCHEDULE, WORK, ROTTEN (recommend Reopen here) | every open task |

Depends-On is the first child except after a Cancel Log. New managed logs append as the last child. A req never gets its own Notes drawer; notes under a req stay under that req.

**Reader question:** Where does a new note bullet file?

**Caption:** A project task always files notes in the note's Notes section. A req-owning task files them in a Notes drawer born with the first note. A zero-req task keeps them as top-level note bullets, which are implicit Notes members.

![Note-bullet home](task_anatomy_note_bullet_marks__grk_assets/notes-home.svg)

Rendered size: 682.5 × 562 px; fit scale: 95.6%.

```mermaid
---
title: "Where does a new note bullet file?"
accTitle: "Note bullet home"
accDescr: "A project task always files notes in the note's Notes section. A req-owning task files them in a Notes drawer born with the first note. A zero-req task keeps them as top-level note bullets, which are implicit Notes members."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 14
    wrappingWidth: 220
---
flowchart TD
  Q1{{"`**Is it a ^prj task?**`"}}
  Q2{{"`**Does the task own a req?**`"}}
  PRJ["`**Project ## Notes**<br/>always, even with no req`"]
  DRAWER["`**Notes drawer**<br/>born with the first note`"]
  LOOSE["`**Top-level disc**<br/>implicit Notes member`"]
  Q1 -->|Yes| PRJ
  Q1 -->|No| Q2
  Q2 -->|Yes| DRAWER
  Q2 -->|No| LOOSE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class Q1,Q2 decision
  class PRJ,DRAWER,LOOSE outcome
```

## Recommended glyphs

**Reader question:** What actually changes in the marker slot?

**Caption:** Notes already wear the default disc and keep it. The leftover disc on a managed link line is hidden, and each log entry swaps its disc for a timeline tick.

![Today versus proposed leftover discs](task_anatomy_note_bullet_marks__grk_assets/today-vs-proposed.svg)

Rendered size: 620 × 424 px; fit scale: 100.0%.

```mermaid
---
title: "What actually changes in the marker slot?"
accTitle: "Today versus proposed leftover discs"
accDescr: "Notes already wear the default disc and keep it. The leftover disc on a managed link line is hidden, and each log entry swaps its disc for a timeline tick."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 18
    wrappingWidth: 180
---
flowchart TB
  subgraph TODAY["Today"]
    direction LR
    LINK1["`**Link line**<br/>leftover disc`"]
    NOTE1["`**Note**<br/>default disc`"]
    ENTRY1["`**Log entry**<br/>default disc`"]
  end
  subgraph PROPOSED["Proposed"]
    direction LR
    LINK2["`**Link line**<br/>disc hidden`"]
    NOTE2["`**Note**<br/>default disc`"]
    ENTRY2["`**Log entry**<br/>timeline tick`"]
  end
  LINK1 -.-> LINK2
  NOTE1 --> NOTE2
  ENTRY1 -.-> ENTRY2
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class NOTE1,NOTE2 focus
  class LINK1,ENTRY1 risk
  class LINK2,ENTRY2 outcome
  class LINK2 proposed
  class ENTRY2 proposed
  style TODAY fill:none,stroke:#C0392B
  style PROPOSED fill:none,stroke:#2E7D4F
```

### Timeline tick (the only new drawing)

Same stroke family as the diamond, the tray, the hash, and the rings: viewBox `0 0 16 16`, `fill="none"`, `stroke="black"`, `stroke-width="1.75"`, round cap and join.

```text
path: M8 4.6v6.8
```

Painted at **0.55em** in the list-marker slot (drawer tray is 0.78em high, so headers stay louder than entries). Ink is muted text (`color-mix(in srgb, var(--text-muted) 75%, var(--text-normal))`), never type hue: logs are history. Done or cancelled owner: grayscale and 0.58 opacity, matching the drawer-header rule. Empty logs should not exist; writers already refuse empty drawers and do not create empty logs.

**Why a vertical tick.** It is not round (notes), not a square (tasks), not a diamond (reqs), not a tray (drawers). It reads as a hash mark on a timeline next to a leading date. A horizontal en-dash is the runner-up; a small clock or a per-log emoji is too loud.

### Header treatment

For `data-bob-anatomy="link"` and `data-bob-anatomy="log"`:

- Live Preview: the drawer hide rule — `.cm-formatting-list .list-bullet { opacity: 0 }`, no `::before` icon.
- Reading view: `li::marker { color: transparent }`, no `::before` icon.
- Active line: restore the native hyphen, same as drawers.
- Source emoji and relation/dependency widgets stay.

That deletes the orphan disc above "linked from" in the screenshot.

### Classifier

**Reader question:** Which marker does this task child wear?

**Caption:** A nested task keeps a checkbox, a requirement a diamond, a drawer header a tray, a link or log header hides the disc so its source emoji marks the row, a log entry wears a timeline tick, and every remaining plain bullet keeps the default disc as a note bullet.

![Task-child marker classifier](task_anatomy_note_bullet_marks__grk_assets/classifier.svg)

Rendered size: 814.2 × 1108 px; fit scale: 80.2%.

```mermaid
---
title: "Which marker does this task child wear?"
accTitle: "Task-child marker classifier"
accDescr: "A nested task keeps a checkbox, a requirement a diamond, a drawer header a tray, a link or log header hides the disc so its source emoji marks the row, a log entry wears a timeline tick, and every remaining plain bullet keeps the default disc as a note bullet."
config:
  flowchart:
    rankSpacing: 8
    nodeSpacing: 8
    wrappingWidth: 160
---
flowchart TD
  Q1{{"`**Nested task?**`"}}
  Q2{{"`**Requirement?**`"}}
  Q3{{"`**Drawer?**`"}}
  Q4{{"`**Link or log?**`"}}
  Q5{{"`**Under a log?**`"}}
  TASK["`**Checkbox**`"]
  REQ["`**Diamond**`"]
  DRAWER["`**Tray**`"]
  HEADER["`**Hide disc**`"]
  ENTRY["`**Tick**`"]
  NOTE["`**Default disc**`"]
  Q1 -->|Yes| TASK
  Q1 -->|No| Q2
  Q2 -->|Yes| REQ
  Q2 -->|No| Q3
  Q3 -->|Yes| DRAWER
  Q3 -->|No| Q4
  Q4 -->|Yes| HEADER
  Q4 -->|No| Q5
  Q5 -->|Yes| ENTRY
  Q5 -->|No| NOTE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  class Q1,Q2,Q3,Q4,Q5 decision
  class TASK,REQ,DRAWER,HEADER,ENTRY outcome
  class NOTE focus
```

The last "no" is the definition of a note bullet. That is the reliability property: notes are the unmarked remainder of a closed classifier, never a heuristic over prose.

## Implementation

Display-only. Markdown is never rewritten. Plugin-off, source mode, GitHub, and `done/` keep ordinary `- ` discs, diamonds-as-checkboxes, and log emoji.

### One forest

Extend the drawer forest rather than adding a parallel recognizer.

1. Walk every `#task` line the way `taskDrawerForest` does (frontmatter, fences, quoted lines skipped).
2. For each list item in the block until a nested `#task` boundary, classify with the copied drawer twin + req recognizer + managed-link/log parsers.
3. Line decorations (Live Preview) and `li` attributes (Reading view):

   `data-bob-anatomy="subtask|req|drawer|link|log|log-entry|note"`

   Reqs and drawers already set `data-bob-req` / `data-bob-drawer`. Keep those; anatomy is the umbrella attribute for CSS that targets the list marker.
4. CSS:
   - `note`: no-op (native disc).
   - `drawer` / `req`: existing rules.
   - `link`, `log`: hide disc only.
   - `log-entry`: hide disc, paint the tick via `::before` (LP) / `li::before` (Reading).
5. Caret-line reveal for every replaced marker.
6. One session toggle. Fold `toggle-task-drawer-marks` into `toggle-task-anatomy-marks` (default on), and keep the old command id as an alias so existing palettes do not break.
7. Tests: extend `plugins/bob-ledger-tools/scripts/test-ledger-tools-task-tag-marks.cjs` with an anatomy forest vector that includes the screenshot shape (req + nested note + Notes drawer + two logs + LINKED FROM), a Reopen Log, a Cancel Log under a dropped req, a fenced fake, and a nested `#task`.

Rust should grow `ManagedLogKind::Reopen` and add `REOPEN LOG` to reserved drawer keys so tidy, capture, and the JS twin agree. Placement: log zone, after Rotten, unless Bryan prefers it beside Cancel (open question below).

### Surfaces

| Surface | Draw |
| --- | --- |
| Obsidian Live Preview + Reading | anatomy forest + CSS |
| Obsidian source mode | native Markdown |
| Bob Mac Capture editor | native `- ` bytes |
| Mac preview / cards | Bob-annotated `kind` on the line; Swift draws tick / hides disc only when present |
| CLI, close card, notices | no change; they already speak in words |
| Notebooks | unchanged; they are all note bullets |

Capture-parse can add an additive `kind` on preview block lines (`note`, `log_entry`, `log`, `link`, existing `req` / `drawer`). Older Mac clients ignore it (`decodeIfPresent`). That is a display field, not a grammar bump.

### Reliability rules

- Same twins as tidy. If `recognize_drawer_header` says no, it is not a drawer.
- Nested `#task` starts a new block. Do not paint the parent's anatomy onto a subtask's children.
- A malformed `**LINKS**` without the emoji still matches the managed-line regex already in the twin.
- `**SCHEDULE LOG**` is reserved, so it never becomes a drawer tray. Hide its disc; leave 🗓️ if present, leave the bold title if the emoji was omitted.
- Collapsed drawers may keep the ` · N` count. Collapsed logs may gain the same count later; not required for v1.

## Glossary draft: Note Bullet

New strand `glossary:note-bullet`. This is the term the request asked to be excellent. Docs already say "plain note bullet" in `docs/reference/plugins/block-id-prompt.md` and "note bullets" in `docs/notebooks.md`; they have no canonical definition.

Recommended body:

```markdown
---
keyword: Note Bullet
aliases:
  - note
  - loose note
  - drawer note
  - drawer entry
summary:
  "A plain list item that belongs to a task as authored notes: it can live in
  a drawer, and the default Obsidian disc is its only marker."
---

# Note Bullet

aka note, loose note, drawer note, drawer entry

A plain (non-checkbox) list item that belongs to a `#task` as authored
work notes. It is the unmarked remainder of that task's child classifier:
every list item under the task, under a [[task-requirement]], under a
[[task-drawer]], or under another note bullet that is none of a
requirement, a nested `#task` subtask, a drawer header, a managed link
line (DEPENDS ON, BLOCKS, SUB-PROJECTS, LINKS, LINKED FROM, MOVED), a
managed log header (Cancel, Schedule, Work, Rotten, Reopen), or a log
entry.

**Home.** On a task that owns no requirements, a note bullet may be a
direct child — an implicit member of Notes. On a task that owns any
requirement, Bob files those *direct* notes into a `- **Notes**`
[[task-drawer]], born only when a note lands in it
(`notes_drawer_birth = with_first_note`). Notes attached to a requirement
stay under that requirement; a req never gets its own Notes drawer.
Nested bullets under a note bullet are still note bullets. On a `^prj`
task the home is the project note's `## Notes` section, even before the
project task owns a requirement.

**What it may carry.** Prose, wikilinks, [[copy-chip]]s, a trailing `^id`
(the block-id prompt names a note bullet the way it names a task), and
nested note bullets. It never carries `#task`, a checkbox, or a
`created` field.

**Capture.** Every first-level authored bullet that is not a drawer
header or a `- [ ]` requirement is one note, with its nested bullets
([[decisions:capture-bullets-mirror-the-task-block]],
[[decisions:existing-task-links-carry-notes]]). A [[notebook]] holds only
note bullets and never a checkbox
([[decisions:notebook-routes-write-notes]]). Ctrl+] toggles a leaf note
bullet with a requirement.

**Display.** The default Obsidian disc is reserved for note bullets.
Plugin-off, a note bullet is an ordinary Markdown list item.

Not a [[notebook]] (a whole note made of note bullets), not an
[[annotation-section]], not a Gmail or Gcal description bullet, and not
a Pomodoro [[task-link]] child.
```

Also add a one-line pointer from `glossary:task-drawer` ("its entries are note bullets") and from `glossary:task-requirement` ("it may have child note bullets"). Those are edits, not new terms.

## Decisions strand draft: A Task Block Has Zoned Anatomy

This is the record that has to be right. It is a **composing** strand: it does not supersede the eight decisions that created the pieces. Future agents changing capture, tidy, or rendering should read this first, then the cited strands for why each piece won.

Recommended frontmatter and body:

```markdown
---
keyword: A Task Block Has Zoned Anatomy
aliases:
  - task anatomy
  - zoned anatomy
  - task-block-has-zoned-anatomy
  - note bullet disc
summary:
  "A #task line owns a closed set of child species in writer zones; the
  default Obsidian disc is reserved for note bullets."
metadata:
  status: accepted
  decided: 2026-12-01
---

**Applies to.** bob-cli, bob-plugins, Bob Mac Capture, and the vault.

**Claim.** A `#task` line owns a zoned outline. **Species** is what a
child is. **Zone** is where writers put it. **Glyph** is display-only
identity in the marker slot. The default Obsidian disc is reserved for
[[glossary:note-bullet]]s.

Species, closed:

1. Nested `#task` — a subtask, own ownership boundary, native checkbox.
2. [[glossary:task-requirement]] — non-`#task` checkbox child of the
   task or of another req, diamond mark, met with its owner
   ([[decisions:task-reqs-are-met-with-their-task]]).
3. Drawer header — direct bold-title child, reserved keys excluded,
   tray mark, nonempty by construction
   ([[decisions:drawers-keep-their-names]]).
4. Managed link line — one DEPENDS ON, BLOCKS, SUB-PROJECTS, LINKS,
   LINKED FROM, or frozen MOVED line; source emoji plus chips; native
   disc hidden ([[decisions:task-deps-are-depends-on-links]]).
5. Managed log header — Cancel, Schedule, Work, Rotten, Reopen; source
   emoji; native disc hidden.
6. Log entry — child of a managed log header, stamped at write
   ([[decisions:task-log-entries-are-stamped-at-write]]), timeline tick.
7. Note bullet — the remainder; default disc; eligible for a drawer.

Writer zones, in order, for open tasks (tidy repairs; order is not a
validity rule):

1. Cancel Log (first child when present).
2. Managed links (Depends-On first inside the zone except after Cancel).
3. Requirements, each with its subtree.
4. Authored: loose notes and nested subtasks. On a req-owning task,
   loose *direct* notes file into Notes; nested-req notes stay put.
5. Drawers, Notes first when present.
6. Schedule, Work, Rotten logs, then Reopen.

Notes home: zero-req non-project tasks keep top-level note bullets
(implicit Notes members) and may interleave them with drawers; a
req-owning task files direct notes into `- **Notes**`, born only with
the first note; a `^prj` task always uses the project note's
`## Notes` section. Capture drafts read like this outline
([[decisions:capture-bullets-mirror-the-task-block]]). Consuming a
Task Link keeps authored notes
([[decisions:consumption-keeps-notes-and-recorded-time]]). A notebook
holds only note bullets ([[decisions:notebook-routes-write-notes]]).

Glyphs never write bytes. Cursor on a replaced marker reveals the
native `-`. Plugin-off is ordinary Markdown. Ink never encodes
anatomy species: type hue may tint live work (task hash, req diamond,
drawer tray); log ticks stay muted.

**Why.** Anatomy currently lives across eight decisions plus
`docs/task-requirements.md` §3. Agents reassembling it miss Reopen
Log, leak a disc beside LINKED FROM, and paint log entries as notes —
the glance failure on Bryan's 2026-12-01 screenshot. Completing the
already-written shape grammar (square / ring / diamond / tray / disc)
is cheaper than new containers, and reserving the disc for notes is
the one new visual rule that makes the groups pop.

The historical choices this map records, each of which beat a serious
alternative:

- **Capture mirrors the block**, so a first-level bullet *is* the
  child it writes, rather than a second grammar for notes.
- **Drawers are bold titles**, rather than ALL-CAPS or a `##` heading
  inside the task.
- **Requirements are checkbox children**, rather than a REQUIREMENTS
  drawer, a `[req::]` field, stored hash runs, or nested `#task`
  subtasks used as criteria.
- **Notes go to Notes once a req exists**, rather than remaining
  interleaved with criteria, and the header is born with the first
  note so drawers stay nonempty.
- **Dependencies live on one Depends-On line**, rather than one
  bullet per prerequisite or fields on the task line.
- **Logs are stamped history children**, rather than a journal store,
  a lifetime field, or a REVIEW LOG structure.
- **Work vs Rotten vs Schedule stay separate logs**, rather than one
  combined history (WIP keeps go to Rotten; freshness never writes
  Work).
- **Relations are LINKS / LINKED FROM lines**, rather than mixing
  them with Pomodoro Task Links.
- **Display marks are CSS in the existing slot**, rather than
  rewriting vault bytes or wrapping zones in callouts.

Rejected alternatives for *this* record:

- **A unique CSS icon per log-entry kind.** Headers already identify
  the log; entry bodies already carry event emoji.
- **CSS copies of 🗓️ 🛠️ 🥀 🪢 ⛓️.** Double-icon against source
  identity.
- **Forcing a Notes drawer on every task.** Zero-req top-level discs
  *are* implicit Notes members; a header with no notes breaks the
  nonempty-drawer contract.
- **A smaller disc for nested notes.** Depth belongs to indent, as
  with requirements.
- **Zone background washes or callout wrappers.** They fight Live
  Preview caret reveal and the outliner.
- **Rewriting log or link emoji out of the vault.** Identity stays in
  bytes; CSS only hides the leftover disc.

**Cost.** One anatomy forest to keep in sync with the drawer and req
twins; Reopen Log must join the managed-log detector; Mac preview
needs an additive `kind` to match; mixed history of ticks (plugin on)
and discs (plugin off, GitHub, source mode).

**Reopens when.** Bryan wants a Notes header on every task; unique
glyphs per log kind; notes that look different from notebook bullets;
or a store for logs outside the task block.

**Evidence.** `docs/task-requirements.md` §3 (zones, NOTES home) and
§4 (shape grammar); `src/native/task_children.rs`; `bob task tidy`;
bob-ledger-tools drawer and req marks; screenshot
`20261201_101300.png`; this research.
```

Cite from the strand, do not supersede: `capture-bullets-mirror-the-task-block`, `drawers-keep-their-names`, `task-reqs-are-met-with-their-task`, `task-deps-are-depends-on-links`, `task-log-entries-are-stamped-at-write`, `existing-task-links-carry-notes`, `consumption-keeps-notes-and-recorded-time`, `notebook-routes-write-notes`, `rotten-keeps-are-logged`, `task-decay-is-one-ladder`.

Update `docs/task-requirements.md` §4 shape grammar to name the tick and the hidden-disc header rule once the CSS ships. That is documentation of this decision, not a second decision.

## Recommended solution

A small display epic, after memory drafts are accepted:

1. **Classifier + Reopen Log in bob-cli** (`ManagedLogKind::Reopen`, reserved key, JS twin copy). Additive `kind` on capture-parse preview lines.
2. **Obsidian anatomy marks** in bob-ledger-tools: forest, CSS hide-disc + tick, caret reveal, toggle alias, vectors in `test-ledger-tools-task-tag-marks.cjs`. Fix the LINKED FROM leftover disc in the same pass.
3. **Mac preview/cards** draw from annotated `kind` only. Editor unchanged.
4. **Memory** via `/sase_memory_write`: `glossary:note-bullet`, `decisions:task-block-has-zoned-anatomy`, one-line pointers on Task Drawer and Task Requirement. Then `docs/task-requirements.md` §4 and `docs/task-tag-marks.md` (or a short anatomy section next to it).

### Acceptance

- On the screenshot task, with plugins on: no default disc on LINKED FROM, Schedule Log, Rotten Log, or any log entry; discs remain on the req's nested note and the Notes drawer note; diamond and Notes tray unchanged.
- A zero-req task's top-level notes still use the disc and still have no Notes header until a req appears.
- Nested notes under notes keep the same disc.
- Caret on a log entry or drawer header reveals `-`.
- Toggle restores native discs instantly.
- Plugin-off and source mode unchanged.
- Reopen Log and Cancel-under-req classify as log, never as note.
- Existing RQ/RL/RW semantic vectors untouched.

### What I would not do

I would not wrap zones in callouts, tint whole subtrees, give Notes a special tray, fade nested notes, or hide source emoji. I would not treat this as a capture-grammar change. I would not block on Mac editor overlays.

## Open questions for Bryan

1. **Timeline tick vs horizontal en-dash** for log entries? Tick recommended.
2. **Reopen Log zone:** after Rotten (recommended) or beside Cancel?
3. **Fold drawer-marks into anatomy-marks** with a command alias (recommended), or keep two toggles?
4. **Mac preview `kind` in this epic**, or Obsidian-first and Mac in a follow-up? Obsidian is where the screenshot lives; I would ship it first and add Mac in the same epic if the wire field is cheap.
5. **Approve the glossary + composing anatomy strand** as drafted?

## About this report

Independent design research for the 2026-12-01 task-anatomy swarm (`__grk`). Peer reports were not read.

**Evidence, verified in tree:**

- bob-cli `125ba7fc` — `src/native/task_children.rs` (`TaskChildKind`, `ManagedLogKind` without Reopen); `src/native/task_block_layout/` zones; `src/native/task_tidy/command.rs` tidy help text; `src/native/capture/sub_bullet.rs` `MANAGED_TASK_LOG_LABELS`; `src/native/gmail/sync/reopen_plan.rs` `📬 **REOPEN LOG**`.
- bob-plugins `d507182a` — `plugins/block-id-prompt/src/164a-task-drawers-twin.js` reserved keys and `drawer_is_managed_line` (Cancel / Schedule / Work / Rotten; no Reopen); `plugins/bob-ledger-tools/src/264-plugin-task-drawer-marks.js` + `264-plugin-task-drawer-model.js`; `styles.css` req diamonds (~8298) and drawer trays (~8474); `.bob-dep-row` chips (~1304); relation render hiding source glyphs (`282-plugin-relation-render.js`).
- bob-mac-capture `bab65923` — `BlockDiffCard.drawerHeaderRow` uses SF Symbol `tray`; `RequirementMark` for reqs; protocol `copy.glyph: "requirement"` / `req: {depth, state}`.
- Memory: `glossary:task-drawer`, `glossary:task-requirement`, `glossary:task-relation`, `glossary:work-log`, `glossary:rotten-log`, `glossary:schedule-log`; decisions listed in the header.
- Prior research: `research:202611/task_reqs_display_redesign/task_reqs_display_redesign.md` (shape grammar: square / ring / diamond / dot).
- Screenshot: `task_anatomy_note_bullet_marks__grk_assets/current-task-anatomy.png` (copy of `~/tmp/screenshots/20261201_101300.png`).

Figures: mermaid-cli 12.0.0, measured fit ≥ 75% under the Highlights PDF box (652.8 × 892.8 px).
