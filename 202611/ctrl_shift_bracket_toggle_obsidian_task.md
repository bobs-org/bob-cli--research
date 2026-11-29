# What `Ctrl+Shift+]` does in Obsidian

Research, 2026-11-29. Task Status Cycler 1.65.0 (bob-plugins `3ff1bbe8`; the vault
runs the same version).

**Short answer:** `Ctrl+Shift+]` runs **Toggle Obsidian task**
(`task-status-cycler:toggle-obsidian-task`). It switches the list item under the
cursor between a **plain bullet** and a **tracked `#task`**:

- **Promote** (plain bullet → task) adds a checkbox, `#task`, and `[created::today]`.
- **Demote** (task → plain bullet) removes the checkbox and `#task`. Everything else
  on the line stays.

Top-level `- ` items may also **move to another section** of the note. Sometimes a
section picker opens first so you can choose where the item goes.

Where it is bound:

- `~/bob/.obsidian/hotkeys.json` maps `Ctrl+Shift+]` to this command. The plugin
  does not set a default hotkey for it.
- In Vim normal mode the plugin also maps `<C-S-]>` and `<C-}>`. Both accept a
  count (see §4).

## 1. The line edit

```text
PROMOTE   - Buy milk ^abc123
     ──▶  - [ ] #task Buy milk [created::2026-11-29] ^abc123

DEMOTE    - [/] #task Draft memo [due::2026-12-01] [created::2026-11-01] ^m1
     ──▶  - Draft memo [due::2026-12-01] [created::2026-11-01] ^m1
```

These are real outputs from the plugin's own functions.

| | Promote (no `#task` yet) | Demote (has checkbox **and** `#task`) |
| --- | --- | --- |
| Checkbox | adds `[ ] `. An existing checkbox such as `[x]` keeps its state. | removed, whatever its status |
| `#task` tag | inserted right after the checkbox | every standalone `#task` removed |
| `[created::]` | added with today's date, just before any trailing `^block-id`, if the line has none | **kept** |
| Other fields (`[due::]`, `^id`, …) | kept | kept, with extra spaces collapsed |

It works on `-`, `*`, `+`, and numbered items, including indented and blockquoted
ones. On a paragraph or a heading the command is unavailable, so the key does
nothing.

## 2. Where the item ends up

```mermaid
---
title: "Where does the line go on Ctrl+Shift+]?"
accTitle: "Ctrl+Shift+] routing"
accDescr: "Three questions decide whether Toggle Obsidian task edits the line in place, opens a section picker, or moves the item to the next section."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 12
    padding: 6
    wrappingWidth: 150
---
flowchart TD
  T{{"`**Top-level - item?**`"}}
  D{{"`**Already #task?**`"}}
  HT{{"`**## Tasks exists?**`"}}
  IT{{"`**In ## Tasks?**`"}}
  IP["`**In place**<br/>only the line changes`"]
  PP["`**Picker**<br/>Enter → Tasks`"]
  DP["`**Picker**<br/>Tasks not offered`"]
  NS["`**Next section**<br/>after its last bullet`"]
  T -->|No| IP
  T -->|Yes| D
  D -->|"No<br/>promote"| HT
  D -->|"Yes<br/>demote"| IT
  HT -->|No| IP
  HT -->|Yes| PP
  IT -->|Yes| DP
  IT -->|No| NS
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class T,D,HT,IT decision
  class PP,DP focus
  class IP,NS outcome
```

*Only an unindented `- ` item can move. Promotion asks where to send it only when the
note has a `## Tasks` section. Demotion asks only when the task sits directly in
`## Tasks`. In every other case the item moves to the next section, or stays where it
is if no section follows.* Indented children always move with their item.

**Promotion picker.** `Tasks` is listed first, so pressing Enter on an empty filter
picks it:

| You choose | Result |
| --- | --- |
| `Tasks` (Enter) | The item becomes a task and is appended to the end of the `## Tasks` body. If it was already in `Tasks`, it is converted where it is. |
| Another existing section | The item moves there **and stays a plain bullet**. |
| A new name you type | A new `## <name>` section is created at the end of the note, and the plain bullet moves into it. |
| `Esc` | Nothing changes. |

When the move leaves the original section empty (unless that section is `Tasks`),
that section's heading is deleted.

**Demotion picker.** You can choose any heading except `Tasks`, or type a new one.
Typing `Tasks` is rejected with *"Tasks is not a valid destination."*

**Demotion outside `## Tasks`.** No picker opens. The plain bullet moves to the next
heading's section and lands after that section's last top-level bullet. The original
section stays, even if it is now empty.

This is the picker for the §3 note:

```text
┌ ☰ Move bullet to section ─────────────────────────────┐
│ Choose an existing section or type a new heading name. │
│ [ Filter or type a new section                       ] │
│ ▸ Tasks                                  H2 · line 7   │
│   Note                                   H1 · line 1   │
│   Later                                  H2 · line 11  │
│  ↑↓ Navigate   ^N ^P Move   ↵ Move   esc Cancel        │
└────────────────────────────────────────────────────────┘
```

If the note changes while the picker is open, nothing is written. A notice asks you
to retry instead.

## 3. Worked example: promoting with Enter

```text
BEFORE (cursor on "Idea one")          AFTER  Ctrl+Shift+]  then  Enter
─────────────────────────────          ─────────────────────────────────────────────
# Note                                 # Note

## Ideas                               ## Tasks
                                       
- Idea one          ◀ cursor           - [ ] #task Existing [created::2026-11-01]
                                       - [ ] #task Idea one [created::2026-11-29]
## Tasks
                                       ## Later
- [ ] #task Existing [created::…]
                                       - someday
## Later

- someday
```

`## Ideas` was left empty, so it was removed.

## 4. Counts in Vim: `N<Ctrl+Shift+]>`

A count toggles the cursor item **plus the next N sibling items**. For example,
`3<C-S-]>` toggles 4 items.

- **What counts as a sibling:** items at the same indent. Their children move along
  but do not use up the count, and neither do blank lines. Counting stops at a heading
  or at a less-indented line.
- **Direction:** the cursor item decides it. When the cursor item is promoted, items
  that are already tasks are skipped, and the reverse when it is demoted.
- **Picker:** at most one opens, titled *"Move N bullets to section"*. The whole group
  goes to the section you choose.

## 5. When it refuses

| Cursor on | What happens |
| --- | --- |
| Bank row | Notice: *Bank row · not a task status* |
| Task requirement line | Notice: *Requirements have no lane or schedule — Ctrl+Shift+T makes it a task* |
| Managed task child (log, cancel-log, or managed-links zone) | Notice: *Managed line · not a task* |
| Top-level `#task` row whose next section is `## Pomodoros` (an Event Task) | Notice: *Task rows stay out of the Pomodoros ledger. Keep this row in Events.* |
| Paragraph, heading, or blank line | Command unavailable; the key does nothing |

## 6. Similar `]` keys

| Key | Command | Effect |
| --- | --- | --- |
| `Ctrl+Shift+]` | Toggle Obsidian task | bullet ⇄ `#task` (this report) |
| `Ctrl+]` | Toggle task checkbox marker | toggles a note or requirement under a task |
| `Alt+]` / `Alt+[` | Cycle task status | moves the status forward or backward |
| `Ctrl+Alt+]` | Toggle Pomodoro placeholder | handles empty Pomodoro placeholders and sub-bullets |

## Sources

- Binding: `~/bob/.obsidian/hotkeys.json` (`task-status-cycler:toggle-obsidian-task`
  → `Ctrl`+`Shift`+`]`).
- bob-plugins `plugins/task-status-cycler/src/`:
  - `110-plugin-lifecycle.js`: command registration
  - `030-task-toggles.js`: line rewrite
  - `050-picker-and-links.js`: routing and picker model
  - `040-sections.js`: insertion points, removal of emptied sections, picker strings,
    Pomodoros guard
  - `055-obsidian-task-toggle-ranges.js`: counts
  - `140-plugin-vim.js`, `160-plugin-completion.js`: Vim maps, count handling
  - `180-plugin-editor-edits.js`, `199b-open-line-plan.js`: refusal guards
  - `100-editor-and-modal.js`: picker UI
- bob-plugins `docs/task-status-cycler.md` and
  `scripts/test-task-status-cycler-counted-toggle.cjs` (a count of 3 gives 4 items).
- bob-cli `docs/task-tag-marks.md`: the `#task` tooltip advertises
  *"Ctrl+Shift+] to demote to a bullet"*.
- bob-cli `docs/freshness.md`: promoting is creation, so it does not add a freshness
  stamp.
- §§1–3 examples come from running the plugin's pure functions on sample notes
  through `scripts/task-status-cycler-harness.cjs`. The figure was rendered with
  Mermaid CLI 12.0.0 at 816 × 784 px (80% fit).
