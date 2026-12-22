# Task TODOs in Bob — Design Research, Critique, and Recommended Architecture

**Task:** `sase_bob.md#^tasks-todos` (`bob-cli-13l`)  
**Date:** 2026-12-22  
**Scope:** `bob-cli`, `bob-plugins` (`bob-ledger-tools`, `bob-navigation-hotkeys`, `bob-sase`), `bob-mac-capture`, and `sase-bob`

---

## 1. Executive Summary

**Verdict:** Adding first-class support for inline TODOs inside Bob tasks is a **strong, high-leverage idea** that fills a genuine gap in Bob's workflow — provided TODOs stay **derived, display/guard-only, and orthogonal to Bob's lanes and task anatomy**.

Today Bob distinguishes *work acceptance criteria* (requirements, `- [ ] …`, met with their task per `decisions:task-reqs-are-met-with-their-task`), *external blockers* (dependencies and future schedules, deriving `[?]` Blocked per `decisions:task-status-is-derived`), and *backlog confirmation* (freshness `NEW` / `ROTTEN` per `decisions:ready-is-freshness-gated`). It has no lightweight way to mark *"this task is still half-baked; Bryan has unresolved authoring placeholders inside it"* — especially before handing it off to an autonomous `#agent`. In `sase`'s TUI prompt composer, Bryan already iterated through seven commits (`5839250965`–`dc6ef5fade`) to a crisp, legible idiom for exactly this need: navy-on-gold `TODO:` markers, warm italic colon-terminated bodies, a `TODO N` count pill, and a pre-launch confirmation guard.

Bringing that idiom to Bob tasks creates a unified mental model across `sase` prompts and Bob tasks — while requiring five deliberate adaptations for Bob's long-lived, cross-linked Markdown vault:

1. **Require a trailing colon (`TODO:` or `TODO(scope):`)** rather than matching bare `TODO`, avoiding persistent false positives on ordinary prose *about* TODOs (including `sase_bob.md#^tasks-todos` itself!).
2. **Keep TODOs 100% derived from live task-block bytes** — never stored tags/fields, never derived `[?]` Blocked, and never a new `task_anatomy` row role or writer zone.
3. **Compose detection directly over `task_anatomy` + `taskMarkdownIndex`**, explicitly **including** a task's direct ` ```sase ` recipe fence while **excluding** ordinary code blocks, comments, wikilink targets, managed links/wires/logs, refusal rows, dropped requirements (`[-]`), checked checklists (`[x]`/`[-]`), closed tasks, and nested `#task` subtasks.
4. **Render TODOs on three coordinated surfaces** in Obsidian using `sase`'s navy-on-gold (`#00005F` on `#FFD700`) visual grammar adapted to Bob's theme hooks: inline highlights in task content and `sase` blocks, a clickable `TODO N` pill + subtle dashed gold left rail on open task lines, and a compact `TODO N` micro-pill after both prose task links and dedicated Pomodoro ledger Task Link rows — powered by a zero-startup-cost, demand-driven + live-editor `TaskTodoIndex`.
5. **Guard every `#agent` entry point consistently** — Task Card `g` (Tags), Task Card `d` (Delegate), `bob capture` (`%o:agent` across CLI and Mac Capture via a `mail_close`-style digest gate), plus an immediate inline warning for hand-typed `#agent` and a non-blocking `· ⚠ N TODOs` count in `sase-bob`'s `Launch <bead>?` gate.

---

## 2. Context: Lessons from `sase` and Empirical Evidence from Bryan's Vault

### 2.1 What `sase`'s Seven-Commit Evolution Established

Inspecting `sase`'s `src/sase/ace/tui/widgets/_todo_highlight.py`, `_prompt_input_bar_title.py`, `_prompt_input_bar_submission_actions.py`, `docs/reference/tui/prompt-input.md`, and the visual PNG snapshots (`prompt_todo_restored_dark_120x40.png`, `prompt_todo_restored_light_120x40.png`) reveals clear, battle-tested preferences from Bryan's own iteration history (`5839250965`, `ac9fb4081c`, `3543cd2a43`, `627b0b377c`, `6d6cf8e773`, `da207ba769`, `dc6ef5fade`):

- **Palette that survived six refinements:** Fluorescent highlights were rejected (`ac9fb4081c`). Bryan settled on `sase`'s running gold (`#FFD700`) with explicit **deep navy (`#00005F`)** bold foreground (`6d6cf8e773`) for headers and count pills (~11.5:1 contrast ratio, WCAG AAA in both light and dark themes), paired with a **foreground-only warm italic** annotation body (`text.blend(#FFD700, 0.30)`) with no background wash.
- **Colon-gated body styling (`627b0b377c`):** Only headers ending in `:` activate the warm italic body style; bare `TODO` / `TODO(owner)` never tint following prose.
- **Markdown list-item awareness (`da207ba769`):** When `- TODO:` is the first content of a dash-list item, the warm italic body flows cleanly through lazy/indented continuation lines, nested bullets, and paragraphs owned by that item, stopping at the sibling boundary while keeping structural `- ` dashes and literal code spans intact.
- **Literal-zone honesty (`da207ba769`):** Inline backtick code spans and fenced code blocks (closed or unclosed) are ignored by both highlighting and count; lowercase `todo` and non-boundary identifiers (`TODOS`, `TODO2`, `preTODO`) stay ordinary text.
- **Count pill + neutral confirmation (`dc6ef5fade`):** A matching navy-on-gold `TODO N` pill sits in the border title and vanishes the instant the last TODO is removed. Submitting an agent prompt with visible TODOs opens a neutral confirmation dialog defaulting to **Keep editing**; confirming launches the exact literal text unchanged, and cancelling preserves full state.

### 2.2 Ground Truth from Bryan's Live Bob Vault

Read-only `bob query` against `~/bob` shows how Bryan actually writes TODOs inside live tasks today — and immediately exposes a critical edge case:

1. **Loose note under a Blocked task:**
   ```markdown
   - [?] #task Add notification bar to top of capture app and ref panel!
     - TODO: describe what this would be used for!
     - 🗓️ **SCHEDULE LOG**
       - ...
   ```
2. **Note bullet inside a `**Notes**` drawer under a Next task:**
   ```markdown
   - [*] #task Add new `!!` capture syntax that allows me to clear the task links for all tasks that currently have agents assigned to them!
     - [ ] As a part of this change, we should add an excellent new glossary memory strand for "took panel".
     - **Notes**
       - When I say "clear the task links”, this should work similar to how the `x*` syntax works (just remove them).
       - TODO: good support for "took panel"
   ```
3. **Historical cancelled task (legacy syntax):**
   ```markdown
   - [-] #task 260214 240826#0W ID::close_project_checklist A @CHECKLIST meant to be used when closing a project
     - [ ] Move all project files to prj/ dir
     - @TODO: Finish this checklist | tick::2026-02-21
   ```
4. **This very task (`sase_bob.md#^tasks-todos`), containing prose *about* TODOs:**
   ```markdown
   - [/] #task Add support to tasks for TODOs! [[agents/2026/bob-cli-13l|🤖 bob-cli-13l]]
     - [ ] We should be warned before adding the `#agent` tag to any task containing TODOs!
     - **Notes**
       - Any task containing a TODO should be treated (and rendered) differently!
       - One of the ways TODOs effect rendering is that it should be clear, when looking at a task link with TODOs, how many it has.
         - Another way is that TODOs should be highlighted appropriately.
       - See how we handle TODOs in the sase project for context and inspiration.
   ```

Look at Task 4: `- Any task containing a TODO should be treated (and rendered) differently!` contains a standalone uppercase `TODO` with no colon. In an ephemeral `sase` composer, one false positive is minor; in Bob, it would permanently stamp `TODO 1` onto `sase_bob.md#^tasks-todos` and every link pointing to it across the vault, and trigger `#agent` warnings whenever the task is tagged. Meanwhile, **100% of Bryan's real open TODO placeholders in `~/bob` already use `TODO:` with a colon**.

---

## 3. Critique of the Plan & Justified Adjustments to the Requirements

### 3.1 Overall Critique: Is This a Good Idea?

**Yes — with guardrails.** The core intuition is spot on:

- **High value at low authoring cost:** Typing `- TODO: specify edge case` takes zero ceremony, leaves clean plain Markdown when plugins are off, and works identically in Obsidian, Vim, mobile, and `bob capture`.
- **Directly protects autonomous `#agent` runs:** Unlike human work (where you notice a `TODO:` while reading the task), tagging `#agent` hands the task verbatim to `sase-bob` and an LLM worker (`src/bob_sase/prompt.py`). Catching unresolved TODOs *before* `#agent` lands prevents wasted runs and half-baked PRs.
- **Task-link counts solve a real planning blind spot:** Looking at today's `## Pomodoros` or a project's `LINKS:` / prose notes, knowing at a glance that `[[sase_bob#^capture-clear]]` still has `TODO 1` tells you immediately: *"that task needs spec work before I can delegate it or execute it smoothly."*

The risks are entirely architectural — over-engineering TODOs into task state, picking a noisy matcher, or breaking Obsidian render performance with cross-note disk reads. Below are **five justified adjustments** to the initial brief.

### 3.2 Explicit Adjustments to the Requirements

| # | Original brief / implicit assumption | Recommended adjustment | Why it is justified |
|---|---|---|---|
| **A1** | Implicitly mirror `sase`'s regex (`TODO`, `TODO:`, `TODO(x)`, `TODO(x):`) | **Require a trailing colon: `TODO:` or `TODO(scope):`** (and exclude `#TODO:` tags via `(?<![\w#])`). | Eliminates false positives on long-lived vault prose mentioning "a TODO", "TODO pool", or "TODO lane" (proved by `sase_bob.md#^tasks-todos` itself), while matching 100% of Bryan's real task TODOs and preserving `sase`'s exact colon-terminated annotation model. *(Reversible in one regex if Bryan still prefers bare `TODO`.)* |
| **A2** | "Any task containing a TODO should be treated differently" could imply a Blocked status, tag, or new anatomy role | **Keep TODOs strictly derived and orthogonal** — no `#todo` tag, no `[todos:: N]` field, never derives `[?]` Blocked, never adds a `task_anatomy` role or writer zone. | Upholds `decisions:task-block-anatomy`, `decisions:task-status-is-derived`, `decisions:task-lanes-are-sticky`, and `decisions:ready-is-freshness-gated`. Crucially, tasks with TODOs **must remain plannable** into Today's Pomodoros so Bryan can work on clearing their TODOs. |
| **A3** | Standard Markdown literal rules would skip all fenced code blocks | **Include a task's direct ` ```sase ` recipe fence** as scannable TODO content (still excluding nested inline/fenced code inside the recipe), while excluding ordinary code fences, logs, managed links, wires, refusal rows, dropped reqs (`[-]`), checked checklists (`[x]`/`[-]`), closed tasks, and nested `#task` subtasks. | A direct ` ```sase ` fence (`decisions:task-owned-sase-blocks`) *is* the SASE prompt recipe for that task — writing `TODO: pick model` there is an unfinished agent prompt. Conversely, logs (`WORK LOG`, `CANCEL LOG`), dropped reqs, checked checklists, and nested subtasks are either history or owned by another task block. |
| **A4** | Requirement 1 focuses on warning before adding `#agent` (easy to interpret as only Task Card `g`) | **Guard all four `#agent` paths + add non-blocking dispatch defense-in-depth:** (1) Task Card `g` (Tags), (2) Task Card `d` (Delegate), (3) `bob capture` (`%o:agent` on new or existing tasks, CLI + Mac Capture), (4) inline visual warning when `#agent` is hand-typed in Obsidian, plus (5) surfacing `· ⚠ N TODOs` in `sase-bob`'s `Launch <bead>?` gate (never refusing by default, never leaking vault text). | Guarding only Task Card `g` leaves Delegate (`d`), `%o:agent` capture, and direct typing wide open. Making dispatch a hard refusal would contradict explicit "confirm anyway" overrides (e.g., running `#research_swarm` to resolve TODOs); surfacing the integer count in `launch_gate.py` catches hand-typed `#agent` without breaking overrides or `launch_gate.py`'s no-vault-text invariant. |
| **A5** | Scope of "treated differently" across other gestures (closing, walks, freshness) | **Do NOT add a close-task confirmation guard, new walk family, or freshness penalty in v1.** Explicitly defer close-guarding and managed-chip (`bob-dep-chip`) sub-badges to Phase 2. | Closing a task is Bryan declaring work done (same philosophy as `decisions:task-reqs-are-met-with-their-task`: requirements don't block close); adding a modal on `Ctrl+Enter` adds friction to routine closes. Walks (`docs/walks.md`) track scheduled/review/agent attention; unresolved TODOs on backlog tasks shouldn't turn `]s` or `]w` perpetually red. |

---

## 4. Authoritative Semantics: Grammar, Scope, and Conformance Vectors

Following `decisions:task-block-anatomy` and `docs/task-link-marks.md`, **bob-cli owns the pure Rust authority** (`src/native/task_todos.rs`) and its **shared conformance vectors** (`tests/fixtures/task_todos/vectors.json`). `bob-plugins` mirrors the pure core as a byte-identical JS twin and runs the same vectors verbatim.

### 4.1 Token Grammar

- **Header pattern:** `(?<![\w#])TODO(?:\([^()\n]+\))?:` (case-sensitive, uppercase `TODO` only).
  - Matches: `TODO:`, `TODO(bryan):`, `TODO(mobile layout):`, `- TODO: clarify X`, `(TODO: check API)`, `"TODO: quote"`.
  - Rejects: `todo:`, `Todo:`, `TODO` (bare, no colon), `TODO(owner)` (no colon), `TODOS:`, `TODO2:`, `preTODO:`, `#TODO:`, `#todo:`.
  - Rejects empty parens `TODO():` (requires `\([^()\n]+\)` with at least one non-whitespace char, or matching `sase`'s `[^()\n]+` — requiring `\S` inside `(...)` prevents `TODO(   ):`).
- **Header vs. body spans (for highlighting):**
  - `header`: exact matched `TODO:` or `TODO(scope):` token.
  - `body`: remainder of that line after `header` up to the next `TODO:` match on the same line or line end — **plus**, when a `note` bullet's first content (after its list marker and optional `*YYYY-MM-DD HH:MM* — ` note stamp!) is the exact `TODO:` header, the body continues across that bullet's Markdown subtree (lazy/indented continuation lines and nested sub-bullets/paragraphs) until the sibling/parent boundary, stopping before any nested `#task` subtask or excluded managed subtree.
  - Note-stamp awareness: if Bryan files `- TODO: check later` via capture into an existing task, Bob writes `- *2026-12-22 14:30* — TODO: check later` (`docs/task-anatomy.md`). Treating a `TODO:` immediately after a canonical note stamp lead as a bullet-leading `TODO:` ensures captured TODO notes receive the exact same clean subtree continuation as hand-typed `- TODO:` bullets!

### 4.2 Scope Within a Task Block

Every decision composes directly over `task_anatomy` (`src/native/task_anatomy.rs`) and `taskMarkdownIndex` (`080b-task-fences-twin.js`):

**Reader question:** What counts as an active TODO inside a Bob task block?  
**Caption:** Only colon-terminated `TODO:` or `TODO(scope):` markers outside literal zones inside an open task's own authored content or direct `sase` recipe fence count as active TODOs.

```mermaid
---
title: "What counts as an active TODO inside a Bob task block?"
accTitle: "Task TODO classification flow"
accDescr: "Four checks decide whether text in a task block counts as an active TODO: open task state, owned authored or sase-fence content, outside literal zones, and colon-terminated TODO syntax."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 200
---
flowchart TD
  Q1{{"`**Open task?**`"}}
  Q2{{"`**Owned content?**`"}}
  Q3{{"`**Not literal?**`"}}
  Q4{{"`**TODO: marker?**`"}}
  SKIP_CLOSED["`**Inactive**<br/>Count 0; faded`"]
  SKIP_OUT["`**Excluded row**<br/>Subtask, log, link, wire,<br/>dropped req, checked`"]
  SKIP_LIT["`**Literal zone**<br/>Code, comment, link`"]
  SKIP_PROSE["`**Plain prose**<br/>No highlight`"]
  ACTIVE["`**Active TODO**<br/>Highlight, count, guard`"]

  Q1 -->|"No"| SKIP_CLOSED
  Q1 -->|"Yes"| Q2
  Q2 -->|"No"| SKIP_OUT
  Q2 -->|"Title, open req,<br/>note, drawer, sase"| Q3
  Q3 -->|"No"| SKIP_LIT
  Q3 -->|"Yes"| Q4
  Q4 -->|"No: bare or<br/>lowercase"| SKIP_PROSE
  Q4 ==>|"TODO: or<br/>TODO(scope):"| ACTIVE

  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class Q1,Q2,Q3,Q4 decision
  class ACTIVE outcome
  class SKIP_CLOSED,SKIP_OUT,SKIP_LIT,SKIP_PROSE muted
```

| Region inside a `#task` block | Included in count & guard? | Highlighted in editor/Reading? | Rationale |
|---|---|---|---|
| **Task title line** (outside inline code, `%%…%%`, `[[…]]` link targets, `[k:: v]` fields) | Yes (open tasks) | Yes (muted if closed) | Inline TODOs in the task title are directly unresolved. Excluding `[[…]]` prevents a link to a note or alias containing `TODO:` from polluting the referencing task. |
| **Open requirement (`req`, `[ ]`)** & its nested notes/continuations | Yes | Yes | Active spec sent to `#agent` (`src/native/agents/requests/rows.rs`). |
| **Dropped / carried requirement (`[-]`, `[>]`)** & its subtree | **No** | Muted / none | Retired or moved away; not active spec. |
| **Note bullet (`note`)** — loose, under open req, or inside any drawer (`**Notes**`, custom drawers) + continuations | Yes | Yes | Primary home of task TODOs in `~/bob`. |
| **Unchecked checklist (`checklist`, `[ ]`)** inside notes/drawers | Yes | Yes | Active checklist note. |
| **Checked / cancelled checklist (`[x]`, `[X]`, `[-]`)** & its subtree | **No** | Muted / none | Checking off `- [x] TODO: pick name` is a natural, non-destructive way to resolve a checklist TODO. |
| **Direct ` ```sase ` recipe fence** (`sase-block`, valid or draft, outside nested inline/fenced code) | **Yes** | **Yes** (raw editor + `.bob-sase-card`) | The direct `sase` fence *is* the task's SASE prompt (`decisions:task-owned-sase-blocks`). |
| **Ordinary fenced code blocks** (` ``` `, ` ```py `, ` ~~~ `) & **inline code spans** (`` `TODO:` ``) | **No** | **No** | Literal code examples, matching `sase` `da207ba769`. |
| **Obsidian comments** (`%% … %%`, inline or multi-line) & **YAML frontmatter** | **No** | **No** | Hidden/non-content zones (`docs/task-link-marks.md` §3). |
| **Managed link lines** (`DEPENDS ON:`, `BLOCKS:`, `LINKS:`, `LINKED FROM:`, `MOVED:`, `Sub-projects:`) & **Gmail wires** | **No** | **No** | Cross-task / mail references; another task's title must not infect this task's count. |
| **Managed logs** (`CANCEL`, `SCHEDULE`, `WORK`, `ROTTEN`, `REOPEN` headers & all `log-entry` rows) | **No** | **No** | Append-only history; logging `"resolved TODO: X"` must never re-arm TODO state. |
| **Managed warning/refusal rows** (`- ⚠️ AGENT: …`, `- ⚠️ **GMAIL ROUTE:** …`) | **No** | **No** | System-generated diagnostics, never user intent. |
| **Nested `#task` subtask (`subtask`)** & its entire block | **No** (owned by the subtask) | Owned by subtask | Per `decisions:task-block-anatomy`, a nested `#task` starts a fresh block. No double-counting. |
| **Closed task (`[x]`, `[X]`, `[-]`)** | **0** | Faded monochrome (`opacity: 0.55`) | Matches `task-anatomy` closed fade and `task-link-agent-marks` TR1 (closed targets show no mark). |
| **`^prj` note's `## Notes` H2 section** | **No (v1)** | Plain note text (optional non-task highlight? No — keep task-scoped in v1) | Column-zero bullets in `## Notes` are not task-block children (`docs/task-anatomy.md`), and `^prj` lines never dispatch `#agent`. Keeps the block model 100% uniform. |

### 4.3 Proposed Conformance Vector Matrix (`TTD1`–`TTD16`)

`tests/fixtures/task_todos/vectors.json` should pin both Rust and JS twins on at least these cases:

| ID | Case | Expected `count` | Expected highlights |
|---|---|---|---|
| `TTD1` | `- [ ] #task Fix X` + child `- TODO: pick API` | `1` | header `TODO:`, body ` pick API` |
| `TTD2` | `- [ ] #task Fix X` + `- **Notes**` + `- TODO(bryan): check mobile` | `1` | header `TODO(bryan):`, body ` check mobile` |
| `TTD3` | `- [ ] #task Add support for TODOs!` + `- Any task containing a TODO…` | `0` | none (bare `TODO` and `TODOs` ignored) |
| `TTD4` | `- [ ] #task Fix X` + ``- Keep `TODO: literal` as code`` | `0` | none |
| `TTD5` | `- [ ] #task Fix X` + ordinary ` ```text\nTODO: example\n``` ` | `0` | none |
| `TTD6` | `- [ ] #task Fix X` + direct ` ```sase\n#plan\nTODO: pick model\n``` ` | `1` | header + body inside `sase` fence |
| `TTD7` | Direct ` ```sase ` containing `` `TODO: inline` `` | `0` | none (nested literal inside `sase`) |
| `TTD8` | `- TODO: parent` with indented continuation line + nested `- detail` + sibling `- normal` | `1` | body spans continuation + `- detail`, stops before `- normal` |
| `TTD9` | Captured stamped note `- *2026-12-22 14:30* — TODO: check` + nested child | `1` | header `TODO:`, body spans child |
| `TTD10` | `- [ ] #task Fix X` + `- 🛠️ **WORK LOG**` + `- *2026-12-22 14:30* — cleared TODO: X` | `0` | none (managed log excluded) |
| `TTD11` | `- [ ] #task Fix X` + `- 🪢 **LINKS:** [[a#^b\|TODO: alias]]` | `0` | none (managed link excluded) |
| `TTD12` | `- [ ] #task Fix X` + `- [-] dropped req TODO: old` + `- [ ] open req TODO: new` | `1` | only open req |
| `TTD13` | Drawer `- **Notes**` with `- [x] TODO: done` and `- [ ] TODO: open` | `1` | only unchecked checklist |
| `TTD14` | Parent `#task` + nested subtask `- [ ] #task Sub` + grandchild `- TODO: sub work` | parent `0`, sub `1` | owned strictly by subtask |
| `TTD15` | Closed task `- [x] #task Done` + `- TODO: leftover` | `0` | faded/inactive only |
| `TTD16` | Two markers on one line: `- TODO: a; TODO(ops): b` and `#TODO: tag` | `2` (tag ignored) | two headers + two non-overlapping bodies |

---

## 5. Visual & Interaction Design: Intuitive, Reliable, and Beautiful

### 5.1 Palette & Theme-Hook Contract

Per Bob's stylesheet contracts (`docs/task-tag-marks.md`, `docs/task-link-marks.md`, `docs/task-anatomy.md`), every color exposes an overridable CSS custom property on `body` / `.theme-light` / `.theme-dark`, never relying on color alone:

```css
body {
  --bob-todo-bg: #ffd700;        /* sase RUNNING_COLOR gold */
  --bob-todo-ink: #00005f;       /* sase deep navy — 11.5:1 contrast on #ffd700 */
  --bob-todo-accent: var(--bob-todo-bg);
}
.theme-dark {
  --bob-todo-chip-border: color-mix(in srgb, #ffd700 45%, transparent);
  --bob-todo-body-ink: color-mix(in srgb, var(--text-normal) 70%, #ffd700);
  --bob-todo-rail: color-mix(in srgb, #ffd700 72%, transparent);
}
.theme-light {
  /* Hairline keeps gold crisp on white and on Bob's pale yellow In Progress tint */
  --bob-todo-chip-border: color-mix(in srgb, #8a6400 32%, transparent);
  --bob-todo-body-ink: color-mix(in srgb, var(--text-normal) 68%, #b88200);
  --bob-todo-rail: color-mix(in srgb, #c99400 80%, transparent);
}
```

Why this palette works cleanly alongside **every** existing Bob hue (`docs/task-tag-marks.md`):
- **Red** (Blocked), **Green** (Next), **Orange** (Freshness/ROTTEN), **Teal** (`#task`), **Violet** (links/tags) are completely untouched.
- **Yellow** is used as a soft background line tint for In Progress (`[/]`) and a small half-ring (`◐`). Deep navy `#00005F` bold text inside a compact `#FFD700` gold capsule with a crisp ochre hairline reads instantly as **a distinct high-contrast badge**, never blending into the pale yellow lane wash.
- **Accessibility & print:** `forced-colors: active` falls back to `Canvas` / `CanvasText` with a `1px solid CanvasText` border (the word `TODO` + count still carry 100% of the meaning); `prefers-reduced-motion: reduce` disables hover transitions; `print-color-adjust: exact` preserves chips in PDF exports.

### 5.2 Surface 1 — Inline TODO Highlighting (Inside Tasks & `sase` Blocks)

- **Live Preview (`Decoration.mark`, never `Decoration.replace`):**
  - `.bob-todo-header`: `background-color: var(--bob-todo-bg); color: var(--bob-todo-ink); font-weight: 700; border-radius: 3px; padding: 0.03em 0.28em; box-shadow: inset 0 0 0 1px var(--bob-todo-chip-border);` — zero horizontal/vertical line-height shift (`line-height: inherit`), caret and Vim motions stay 100% native, copy-paste copies exact raw Markdown, and text selection remains clearly visible over the chip (`::selection` / `.cm-selectionLayer` precedence).
  - `.bob-todo-body`: `color: var(--bob-todo-body-ink); font-style: italic;` — foreground-only, matching `sase`. Nested inline code, links, tags, and structural bullet dashes keep their own styles on top of `.bob-todo-body`.
  - **Inside ` ```sase ` blocks:** Both raw Live Preview (via `bob-ledger-tools` / `bob-sase` `065-highlights.js`) and collapsed/card `.bob-sase-card` views highlight `TODO:` markers with the exact same `.bob-todo-header` / `.bob-todo-body` classes so `sase` recipe blocks look indistinguishable from `sase`'s own prompt composer!
- **Reading View:** A Markdown post-processor walks text nodes inside open task `li` subtrees (skipping `code`, `pre` other than `sase`, `a.internal-link`, and managed log/link `li` elements) and wraps matching `TODO:` headers and colon-terminated bodies with the same `.bob-todo-header` / `.bob-todo-body` spans.
- **Closed owners (`[x]`, `[X]`, `[-]`):** `.bob-todo-header` / `.bob-todo-body` under a closed task use `filter: grayscale(0.85); opacity: 0.52` (matching `docs/task-anatomy.md`'s closed-owner fade), so archives recede quietly.

### 5.3 Surface 2 — Task-Line Identity (Open Tasks Containing TODOs)

When an open task has `todoCount > 0` — whether its TODOs are on the title, buried 12 lines down in `**Notes**`, inside a ` ```sase ` block, or **hidden inside a folded subtree** — the task line itself visually signals its draft state:

```text
Normal open task with 2 TODOs:
┃ - [*] ⌗ Add new `!!` capture syntax ...   [TODO 2]   ▮▮   + Dec 18   ✓ today
^ dashed gold rail (2px)                    ^ clickable navy-on-gold pill

Open task hand-tagged #agent while still having 2 TODOs:
┃ - [ ] ⌗ Add notification bar ... #agent   [⚠ TODO 2]   + Dec 03
                                            ^ warning-ringed armed state
```

1. **Subtle dashed gold left rail (`2px dashed var(--bob-todo-rail)`):** Added via `Decoration.line` (Live Preview) and `data-bob-has-todos="true"` on `li.task-list-item` (Reading View). Because it is a *dashed* edge rail rather than a background wash, it composes cleanly on Ready, Next (green tint), In Progress (yellow tint), and Blocked (red tint) without colliding with any lane hue — visually reading as *"draft / incomplete spec"*.
2. **Task-line `TODO N` pill (`span.bob-task-todo-pill`):**
   - Placed as a quiet, tabular-nums inline capsule right after the task title/agent-chip and before trailing metadata marks (or at the end of the line's visible title run, matching `bob-agent-chip`'s inline-block `0.76em` geometry so line height never shifts).
   - Text: `TODO 1`, `TODO 2`, … (always showing the count, matching `sase`'s `TODO N` pill).
   - **Armed-with-`#agent` upgrade:** If the open task line carries an active `#agent` request tag (`#agent` outside code, without a bound agent link yet), the pill wears `data-bob-todo-agent-armed="true"`, prepending `⚠ ` with an orange/warning outline (`box-shadow: 0 0 0 1.5px var(--text-warning)`). Even if Bryan typed `#agent` directly in Vim or Obsidian without touching Task Card, the line immediately screams *"you armed an agent on a task with TODOs!"* during `sase-bob`'s `settle_seconds` window.
   - **Hover tooltip** (`aria-label` + `data-tooltip-position="top"`, `::` sanitized to `:` for Dataview):
     ```text
     2 open TODOs
     • Notes: good support for "took panel"
     • sase block: confirm model flag
     Click to jump to first TODO
     ```
   - **Click interaction (delightful, zero-write):** Primary click on the task-line `TODO N` pill unfolds the task (and enclosing drawer, if folded) and places the editor caret directly at the start of the first `TODO:` in that task block! (In Reading view, scrolls to the first `.bob-todo-header` inside the task.)
   - **Tasks / Dataview query rows (`dash.md`):** Also renders the `TODO N` pill via the Reading post-processor using `TaskTodoIndex` (resolved from the task row's source note + line/block ID), so draft tasks stand out even on dashboard views where children aren't shown!

### 5.4 Surface 3 — Task Link Count Badges (Prose Links & Pomodoro Ledger Rows)

This directly answers Bryan's note: *"it should be clear, when looking at a task link with TODOs, how many it has."*

```text
Prose task link (with status ring before, optional agent mark + TODO count after):
  Blocked on ◯ sase_bob > ^capture-clear [TODO 1] before Friday.
  Working on ◐ dev > ^tasks-todos 🤖· [TODO 2] right now.

Dedicated Pomodoro ledger Task Link row (today's ## Pomodoros):
  - 🍅 [[sase_bob#^capture-clear]] [TODO 1]
  - 🍅 [[dev#^tasks-todos]] 🤖· [TODO 2] [off-clock]
```

- **Exact widget placement (`side` ordering in `bob-ledger-tools`):**
  - Before link (`at`): Event link time pill → Status ring `bob-task-link-mark` (`side: 0`).
  - After link (`end`, before trailing ` #` on ledger rows): Agent robot+pip `bob-task-link-agent` (`side: -1`) → **NEW `bob-task-link-todo` (`side: 1`)** → Off-clock link chip `bob-off-clock-link-chip` (`side: 4`).
  - In Reading view: inserted immediately after the link (or its `del`/`s` wrapper, and after any adjacent `.bob-task-link-agent` host, before `.bob-off-clock-link-chip`).
- **Host & typography (`span.bob-task-link-todo`):**
  - Compact micro-pill: `display: inline-flex; align-items: center; padding: 0.05em 0.38em; margin-inline: 0.22em 0.08em; border-radius: 999px; font-family: var(--font-interface); font-size: 0.72em; font-weight: 700; font-variant-numeric: tabular-nums; line-height: 1; vertical-align: 0.06em; background: var(--bob-todo-bg); color: var(--bob-todo-ink); box-shadow: inset 0 0 0 1px var(--bob-todo-chip-border); user-select: none; cursor: default;`.
  - Why **`TODO 2`** instead of a bare `(2)` or `⚠ 2`? A bare number collides mentally with requirements, subtasks, or `🔑 2` frees counts; `⚠` reads like a broken link or sync error. `TODO 2` is ~3.4em wide, completely self-documenting on day one, identical to `sase`'s border capsule, and truthful in grayscale / forced colors.
- **Eligibility (mirrors `bob-task-link-agent-marks`):**
  - Renders on prose task links (Live Preview, Reading, embeds, popovers, query rows) **and** on dedicated Pomodoro ledger Task Link rows (`ledger_rows = show` — today's `## Pomodoros` is the primary workspace where Bryan scans linked tasks!).
  - Skips embeds (`![[…]]`), inline/fenced code, comments, frontmatter, managed edge rows (`DEPENDS ON:`, `LINKS:` — handled in Phase 2 inside `bob-dep-chip`), closed targets (`done` / `cancelled`), duplicate block IDs, and unresolved targets (truthful or neutral: never guesses, never shows a warning on non-task links).
  - Independent of **Toggle task link marks**; gated by its own **`Toggle task TODO marks`** command (`body.bob-task-todo-marks`, persisted data key `taskTodoMarks`, default on, synced to popouts — gating inline highlights, task-line pills, and task-link counts together).
- **Tooltip & click:**
  - `aria-label` + `data-tooltip-position="top"` (with `::` collapsed to `:`):
    ```text
    2 open TODOs on Add new `!!` capture syntax…
    • Notes: good support for "took panel"
    • sase block: confirm model flag
    Mod+click to open task
    ```
  - Plain click: places caret beside link in Live Preview (no-op in Reading); never writes or navigates accidentally.
  - `Mod+click`: opens the target task in a new tab (`workspace.openLinkText`), matching `bob-task-link-mark`.
- **Phase 2 (Managed edge chips):** Add an optional trailing `TODO N` sub-badge inside `.bob-dep-chip` (`150-dependency-element.js`, `153-relation-widget.js`) once `TaskTodoIndex` is live, so `DEPENDS ON:` and `LINKS:` chips also surface TODO counts cleanly.

---

## 6. Guarding `#agent` Across Every Entry Point (Requirement 1)

Every path that adds `#agent` to an open task checks the exact same `task_todos` detector. Confirming a warning always proceeds cleanly without altering the task's TODO text (matching `sase`'s `dc6ef5fade` contract).

### 6.1 Obsidian Task Card → Tags (`Space` → `g`)

`bob-navigation-hotkeys` (`317-task-card-tags-stage.js`, `318-task-card-tags-stage-model.js`, `354-picker-task-card-tags-stage.js`) **already** holds `target.noteText` and `target.line` for every target AND already implements `confirmArmed` (two-Enter confirmation, currently armed when adding `#agent` to ≥ 2 targets):

- Compute `todoSummary = scanTaskTodosAtLine(target.noteText, target.line)` for each target where the draft **adds** `#agent` (not when removing `#agent` or editing other tags while `#agent` was already present!).
- **Immediate footer warning clause** (visible as soon as `#agent` is toggled in the draft, before pressing `Enter`):
  - Single target: `⚠ 2 open TODOs in this task — review before delegating`
  - Batch: `⚠ 4 open TODOs across 2 tasks`
- **Extend `confirmArmed`:** Arm confirmation when `addAgentCount >= 2 || addAgentTodoTotal > 0`.
  - First `Enter` does **not** write; it sets `taskCardTagsConfirmNonce`, updates subtitle (`Task has 2 TODOs — press Enter again to add #agent`), updates footer hint (`↵ press again to confirm`), and shows a clear Notice naming the count (and combining cleanly when both batch ≥ 2 and TODOs apply: `Adds #agent to 3 tasks (2 have 4 TODOs) · press Enter again to confirm`).
  - Second `Enter` commits through the unchanged guarded write path; `Esc` / `q` / `Ctrl+[` / editing the draft disarms and writes nothing.

### 6.2 Obsidian Task Card → Delegate (`Space` → `d`)

`355-picker-task-card-delegate-stage.js` already holds `this.taskCardDelegateSource.contents`, has a live banner above the Do/Plan/Research rows, and already has a `this.taskCardDelegatePending` review/confirmation sub-stage:

- **Proactive banner warning** (shown immediately when opening `d` on a task with `todoCount > 0`):
  - Renders a gold/amber warning strip inside `.bob-task-card-delegate-banner`: `⚠ 2 open TODOs in this task` plus up to 2 truncated snippets (`• Notes: good support for "took panel"`, `• +1 more`) and a subtle hint (`Esc to edit task · e to edit sase block`).
- **Confirmation step on `1` / `2` / `3` / `Enter`:**
  - Choosing **Do**, **Plan**, or **Research** transitions into `taskCardDelegatePending` (`Arm #agent with 2 open TODOs?`), listing the TODO snippets (and the recipe `Before` / `After` diff if the preset also rewrites a recipe marker).
  - `Enter` confirms and writes `#agent` (+ preset recipe); `Esc` / `Backspace` returns cleanly to Delegate without writing.

### 6.3 Capture (`bob capture` CLI + Bob Mac Capture + Obsidian Capture Panel)

`bob capture` can add `#agent` in **two** ways:
1. **Tagging an existing task:** `@route+id %o:agent` (or `@route+id %o:agent` combined with a `sase` block edit) where the existing task already has TODOs (or the new `sase` block introduces one).
2. **Creating a new `#agent` task with TODOs:** `@route Fix parser %o:agent` with `TODO:` in its title, child bullet, or `sase` block.

`bob-cli` already has a proven, digest-guarded last-gate pattern for this exact shape: **`src/native/capture/mail_close.rs`** + **`CaptureMailCloseCardView.swift`** (`bob-mac-capture`). Mirror it cleanly:

- **Last-gate diff in `bob-cli` (`src/native/capture/agent_todo.rs`):** After staging all items in `CaptureBatchPlanner`, inspect every task that **newly gains `#agent`** (newly created `#agent` tasks, or open existing tasks transitioning from no-`#agent` to `#agent`). Run `task_todos::scan_task_at(...)` on the **post-write** staged block. Collect all guarded tasks with `todo_count > 0`.
- **Dry-run JSON (`bob capture --dry-run -f json`):** Emits an additive top-level `agent_todo` object (omitted when empty): `{ digest, total_todos, title, subtitle, consequence, tasks: [{ path, line, block_id, label, todo_count, snippets[] }] }`.
  - **Bob Mac Capture** renders a slim preview banner (`CaptureAgentTodoBanner`, mirroring `CaptureMailCloseBanner`): `⚠ Arms #agent on a task with 2 TODOs`.
- **Real commit without confirmation:**
  - Non-interactive / JSON / Mac Capture: refuses with exit code `2`, error code `agent_todo_confirmation_required`, and the same `agent_todo` payload (nothing written), unless `--confirm-agent-todos <digest>` matches the exact staged digest!
  - Interactive CLI TTY: prints the guarded task(s) and TODO snippets and prompts `Add #agent anyway? [y/N]` (default No), matching `sase`'s default-cancel confirmation.
  - **Bob Mac Capture:** On receiving `agent_todo_confirmation_required`, opens `CaptureAgentTodoCard` (mirroring `CaptureMailCloseCard` — `Y` confirms and resubmits with `--confirm-agent-todos <digest>`; `Esc` keeps the draft untouched!).

### 6.4 Raw Typing & `sase-bob` Dispatch Safety Net

What if Bryan bypasses Task Card and `bob capture` by typing `#agent` directly in Obsidian, Vim, or on mobile?

1. **In Obsidian:** Never pop an intrusive modal on keystrokes. Instead, the task line's `TODO N` pill immediately upgrades to the warning-ringed `⚠ TODO N` state the instant `#agent` appears on the line (Section 5.3).
2. **In `bob agents requests` (`schema_version: 3`, additive):** Add `todo_count: usize` to each request record (computed from the same `task_todos` authority during `bob agents requests`). Zero breaking schema change.
3. **In `sase-bob` (`scan.py`, `commands.py`, `launch_gate.py`):**
   - `sase bob preview` and `sase bob scan --dry-run` report `todo_count` as an informational warning (`warnings[]` / `todo_count`), **not** a hard refusal — so explicitly confirming a tagging warning always remains honest and usable (e.g., running `#research_swarm` on a draft task).
   - `launch_gate.py` appends `· ⚠ <N> TODOs` to the `Launch <bead>?` gate body when `todo_count > 0` (`→ bob-cli 🔒 · medium · ⚠ 2 TODOs`). Because this carries only an integer count and **zero vault text**, it strictly preserves `launch_gate.py`'s privacy invariant while giving Bryan one final check before launching a hand-tagged task!
   - Optional future knob: `bob_sase.dispatch.todo_policy: warn | refuse` (default `warn`) if Bryan ever wants strict dispatch refusal on unattended runs.

---

## 7. System Architecture & Performance Engineering

### 7.1 Cross-Repo Ownership

**Reader question:** Which repo owns TODO parsing, rendering, and `#agent` guards?  
**Caption:** `bob-cli` owns the single Rust parser, conformance vectors, capture guard, and request count; `bob-plugins` mirrors the parser for live rendering and Task Card guards; `bob-mac-capture` and `sase-bob` remain thin consumers of Bob JSON.

```mermaid
---
title: "Which repo owns TODO parsing, rendering, and #agent guards?"
accTitle: "Cross-repo ownership for Bob task TODOs"
accDescr: "bob-cli owns the authoritative Rust parser, shared vectors, capture guard, and request count; bob-plugins mirrors the parser for Obsidian rendering and Task Card guards; bob-mac-capture and sase-bob consume Bob JSON outputs."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 14
    wrappingWidth: 200
    subGraphTitleMargin:
      top: 6
      bottom: 8
---
flowchart TD
  subgraph CLI["bob-cli — Rust authority"]
    AUTH["`**task_todos parser**<br/>Shared vectors`"]
    CAP["`**Capture guard**<br/>Added #agent check`"]
    REQ["`**agents requests**<br/>todo_count field`"]
    AUTH --> CAP
    AUTH --> REQ
  end

  subgraph PLUGINS["bob-plugins — Obsidian JS twin"]
    TWIN["`**JS twin + TaskTodoIndex**<br/>Demand cache + live docs`"]
    OBS["`**Marks & Task Card**<br/>Highlights, counts, g & d guards`"]
    TWIN --> OBS
  end

  subgraph CONSUMERS["Thin clients & dispatch — proposed"]
    MACCARD["`**bob-mac-capture**<br/>Confirm card + badge`"]
    GATE["`**sase-bob bridge**<br/>Preview & launch gate`"]
  end

  AUTH ==>|"shared vectors"| TWIN
  CAP -.->|"capture JSON"| MACCARD
  REQ -.->|"todo_count"| GATE

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3

  class AUTH,CAP,REQ focus
  class TWIN,OBS outcome
  class MACCARD,GATE muted
  class MACCARD proposed
  class GATE proposed
  style CLI fill:none,stroke:#3B78C2
  style PLUGINS fill:none,stroke:#2E7D4F
  style CONSUMERS fill:none,stroke:#6B7280
```

### 7.2 Solving Cross-Note Task Link Counts Without Disk I/O or Startup Overhead (`TaskTodoIndex`)

This is the core engineering constraint in Obsidian:
- **Tasks plugin memo (`dependencyTasksIndex`)** stores only the single `#task` line (`originalMarkdown`), not child bullets or `sase` blocks.
- **Obsidian `metadataCache`** stores block positions, list-item markers, tags, and links, but **never stores child bullet text**.
- **Full-vault startup scan** is an anti-pattern: `171-relation-index-lifecycle.js` documents that scanning 6,795 notes takes ~1.3s even with a prefilter and previously caused a renderer OOM crash when mis-wired — and `relationIndexPrefilter` skips target notes that have no outgoing block links of their own.

**Recommended design — Three-Tier Demand-Driven `TaskTodoIndex` in `bob-ledger-tools`:**

1. **Tier 1 — Live Open Editor Documents (0 ms, unsaved-edit live):**
   - For any path currently open in *any* Obsidian Markdown editor pane (active note OR split pane!), read directly from `taskTodoModelForDoc(doc)`, cached per immutable CodeMirror `doc` via `editorDocumentIndex` (reusing the already-cached `taskMarkdownIndex` and `taskAnatomyForestForDoc`).
   - Result: editing a `TODO:` in a task updates every link to that task in the same note **and** in an open split-pane daily note on the **same frame**, before saving!
2. **Tier 2 — Bounded Demand-Driven `taskTodoFileCache` (O(1) sync read, ~0 ms startup):**
   - `Map<normalizedPath, { version, empty, byBlockId: Map<id, TaskTodoSummary>, byLine: Map<line, TaskTodoSummary> }>` (LRU capped at ~500 notes).
   - **On cache hit:** returns `{ count, snippets }` synchronously during Live Preview decoration build or Reading post-processing. Zero disk I/O in render!
   - **On cache miss:** returns `null` (neutral — renders no badge yet), adds `targetPath` to `waitedPaths`, and queues a deduplicated async `vault.cachedRead(file)`. When it resolves (~1–3 ms for a handful of visible linked notes), parse and store in cache; if `count > 0`, fire one coalesced `scheduleTaskLinkTodoMarksRefresh()` (~120 ms, mirroring `scheduleTaskLinkMarksRefresh`).
   - **Fast-path prefilter:** `if (!content.includes("TODO"))` immediately caches `{ empty: true }` in ~0.01 ms without touching `taskMarkdownIndex` or `taskAnatomyForest`. Over 98% of notes exit on that single substring check!
3. **Tier 3 — Zero-I/O Live Invalidation:**
   - `metadataCache.on("changed", (file, data) => ...)`: Obsidian passes the note's full `data` string directly! If `file.path` is in `taskTodoFileCache` or `waitedPaths`, re-parse `data` in memory (zero disk read!), diff previous vs. new per-block counts, and refresh visible/detached views **only if a count or snippet changed**.
   - `vault.on("modify" / "delete" / "rename")`: invalidate/update and refresh affected views.
   - Detached Reading-view reconciliation follows `285a-plugin-task-link-agent-marks-reading.js` (bounded `WeakRef` tracking, quiet updates off-screen so scrolled-back sections are never stale).

### 7.3 Performance Budgets

- **Obsidian Live Preview:** Visible-range scanning only; per-line `indexOf("TODO")` prefilter for inline highlights; per-line `#^` / `#%5E` prefilter reused from `taskLinkMarkDocModelFor` for task-link counts; never rebuilds link marks on selection-only updates. Target: `< 25 ms` on the synthetic 1,000-line / 2,000-link benchmark (`docs/task-link-marks.md`).
- **Capture keystroke lanes (`decisions:capture-keystrokes-have-latency-budgets`):** TODO detection runs **only** on `bob capture` commit/dry-run (for items gaining `#agent`), **never** on per-keystroke completion, so capture keystroke p95 latency cost is **0 ms**.

---

## 8. Alternatives Considered & Tradeoffs

| Dimension | Option A | Option B | Option C | Recommendation |
|---|---|---|---|---|
| **Storage model** | Stored `#todo` tag or `[todos:: N]` field written by hooks | Derived on demand from live task-block bytes | Hybrid (cache file under `.bob/`) | **Option B (Derived):** zero drift, zero vault noise, plugins-off = clean Markdown. |
| **Marker syntax** | Exact `sase` regex (bare `TODO` + `TODO:` + `TODO(x)` + `TODO(x):`) | Colon-required `TODO:` / `TODO(scope):` (excluding `#TODO:`) | Hybrid (colon-required inline, bare allowed at bullet start) | **Option B (Colon-required):** eliminates vault prose false positives (like `bob-cli-13l` itself) with one crisp, memorable rule. |
| **Task status / anatomy** | Derive `[?]` Blocked when TODOs exist, or add a `todo` anatomy role/zone | Orthogonal annotation layer over existing `task_anatomy` | New drawer `- **TODOs**` managed by Bob | **Option B (Orthogonal):** keeps TODOs plannable in Pomodoros and allows inline TODOs in titles, reqs, notes, drawers, and `sase` blocks alike. |
| **Cross-note link lookup** | Piggyback on `relationIndexFiles` full-vault scan | Demand-driven `TaskTodoIndex` + live open editors | Call `bob` subprocess from Obsidian | **Option B (`TaskTodoIndex`):** 0 ms startup, 0 subprocesses, live unsaved split-pane updates, works on mobile too. |
| **`sase-bob` dispatch behavior** | Hard refusal (`⚠️ AGENT: has TODOs`) | Ignore TODOs in dispatch completely | Warn at tagging + show `· ⚠ N TODOs` in `Launch <bead>?` gate (no default hard refusal) | **Option C:** honors deliberate overrides (e.g. `#research_swarm`), catches hand-typed `#agent`, leaks zero vault text. |
| **Task-link badge shape** | Bare gold dot / number `(2)` | Warning glyph `⚠ 2` | Compact navy-on-gold `TODO 2` micro-pill | **Option C (`TODO 2`):** unambiguous, self-documenting, matches `sase`, readable in grayscale & forced colors. |

---

## 9. Recommended Solution & Phased Implementation Roadmap

### Phase 1 — Core Authority & Shared Contract (`bob-cli`)
1. Add pure Rust module `src/native/task_todos.rs` composing `note_tasks::scan` + `task_anatomy` + `sase_blocks` + inline/fenced literal-zone scanning. Expose `scan_note_todos(contents, settings)` returning per-task `count`, `spans` (header + body offsets), and short `snippets` (with location labels like `title`, `req`, `Notes`, `sase block`).
2. Add authoritative shared vectors `tests/fixtures/task_todos/vectors.json` (`TTD1`–`TTD16+`) and Rust unit tests.
3. Add display & behavior spec doc `docs/task-todos.md` (following `docs/task-link-marks.md` and `docs/task-anatomy.md`).
4. Add `todo_count` (additive, schema v3) to `bob agents requests` (`src/native/agents/requests.rs`).
5. Add capture last-gate guard `src/native/capture/agent_todo.rs` (mirroring `mail_close.rs`: dry-run `agent_todo` payload, `agent_todo_confirmation_required` exit 2, `--confirm-agent-todos <digest>`, interactive CLI `[y/N]` prompt).

### Phase 2 — Obsidian Rendering, `TaskTodoIndex`, & Task Card Guards (`bob-plugins`)
1. Port `task_todos` verbatim to `bob-ledger-tools` JS twin (and shared copy in `bob-navigation-hotkeys` + `bob-sase`), verified against `tests/fixtures/task_todos/vectors.json`.
2. Build `TaskTodoIndex` (live open editors → bounded LRU `taskTodoFileCache` → async `vault.cachedRead` + zero-I/O `metadataCache.on("changed", (file, data))` + `content.includes("TODO")` fast path) and expose read-only `api.taskTodos` v1 on `bob-ledger-tools`.
3. Implement all three visual surfaces in `bob-ledger-tools` (+ `.bob-sase-card` token layering in `bob-sase`), gated by `Toggle task TODO marks` (`body.bob-task-todo-marks`, default on):
   - Inline `.bob-todo-header` / `.bob-todo-body` (Live Preview + Reading + `sase` blocks, faded on closed owners).
   - Task-line `.bob-task-todo-pill` (`TODO N`, armed `⚠ TODO N` when `#agent` is present, clickable jump-to-first-TODO, hover snippet tooltip) + subtle dashed gold left rail.
   - Task-link `.bob-task-link-todo` micro-pill (`TODO N`, `side: 1` after agent robot mark and before off-clock chip, on prose links + dedicated Pomodoro ledger rows + query rows, hover snippet tooltip, `Mod+click` open).
4. Wire `#agent` guards in `bob-navigation-hotkeys`:
   - Task Card `g` (Tags): warning consequence clause + `confirmArmed` two-Enter confirmation whenever any target gaining `#agent` has `todo_count > 0`.
   - Task Card `d` (Delegate): proactive warning strip in banner + `taskCardDelegatePending` confirmation step.
5. Add unit, conformance-vector, performance (1,000-line / 2,000-link), and look-e2e light/dark contrast tests, then `bob plugins sync`.

### Phase 3 — Thin-Client & Dispatch Polish (`bob-mac-capture` + `sase-bob`)
1. **`bob-mac-capture`:** Decode `agent_todo` from `bob capture` dry-run/refusal JSON; render slim preview banner (`CaptureAgentTodoBanner`) and confirmation sheet (`CaptureAgentTodoCard`, `Y` confirms with `--confirm-agent-todos <digest>`, `Esc` keeps draft); optionally render a compact `TODO N` capsule on Today's idle-agenda rows from additive `todo_count` in `bob capture-pomodoros --tasks -f json`.
2. **`sase-bob`:** Surface `todo_count` in `sase bob preview` and `sase bob scan --dry-run` warnings, and append `· ⚠ <N> TODOs` to `launch_gate.py`'s `Launch <bead>?` gate body (count only, zero vault text).
3. **`bob-plugins` Phase 2 polish:** Add compact trailing `TODO N` sub-badge inside managed edge chips (`.bob-dep-chip` on `DEPENDS ON:` / `BLOCKS:` / `LINKS:` / `LINKED FROM:` rows).

### Open Decisions for Bryan (Fast Sign-Off)

1. **Colon-required (`TODO:` / `TODO(scope):`) vs. bare `TODO`?**  
   *Recommendation:* **Colon-required** — eliminates false positives on prose about TODOs (like `sase_bob.md#^tasks-todos`) while matching 100% of your existing vault TODOs. Pick bare `TODO` only if you strongly prefer 100% regex identity with `sase`'s prompt composer over zero prose false positives.
2. **Task-line left rail (`2px dashed gold`) + `TODO N` pill, or pill alone?**  
   *Recommendation:* **Both** (pill carries the exact count and click-to-jump; subtle dashed gold rail makes draft tasks visually unmistakable while scrolling long project notes without colliding with lane tints).
3. **`sase-bob` dispatch behavior on hand-typed `#agent` with TODOs:**  
   *Recommendation:* **Warn-only + `· ⚠ N TODOs` in the Launch gate** (never hard-refuse by default so deliberate overrides and `#research_swarm` on draft tasks keep working).
