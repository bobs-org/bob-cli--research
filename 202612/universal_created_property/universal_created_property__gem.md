---
title: "Universal Creation Property & Ctrl+Shift+T Transform Card (^universal-create-prop)"
date: 2026-12-14
author: researcher gem
task: "[[bob#^universal-create-prop]]"
---

# Universal Creation Property & `Ctrl+Shift+T` Transform Card (`^universal-create-prop`)

## Executive Summary & Verdict

**Verdict: The core direction of `^universal-create-prop` is genuinely strong, and now is the ideal moment to land it — with five targeted requirement adjustments.**

Moving task follow-up note timestamps off leading italic prose (`*YYYY-MM-DD HH:MM* — body`) and onto the trailing Dataview inline property **`[created:: ...]`** solves four real problems that surfaced immediately after `^note-bullet-datetimes` and `^datetime-shorthands` landed on December 13, 2026:

1. **Ragged visual alignment & log confusion.** Leading `16:39 — ` timestamps push follow-up notes right relative to creation-time notes and mimic append-only task logs (`WORK LOG`, `ROTTEN LOG`), whereas a trailing quiet `+ 16:39` keeps every note's prose left-aligned at the exact same column.
2. **Conversion & split friction.** Because `*YYYY-MM-DD HH:MM* — ` sat at the start of prose, four plugins (`bob-ledger-tools`, `bob-navigation-hotkeys`, `task-status-cycler`, `block-id-prompt`) had to carry four byte-identical copies of `note-stamp-twin.js` solely to strip leading stamps on splits, promotions, and block-ID minting. Trailing inline fields are already ignored by title/alias/block-ID cleaners.
3. **One mental model across tasks, task notes, and notebooks.** Tasks (`5,521` lines in the vault) and notebook/section bullets (`208` lines) already use `[created:: ...]`. Only **2 live task notes** in the entire vault currently carry the Dec 13 leading italic stamp (`bob.md:67` and `bob.md:77`), making the switch nearly zero-migration.
4. **Agent readability.** Cancelling `^revert-datetime-notes` affirmed the real requirement: agents and humans need machine-readable note recency. An ISO-8601 inline field (`[created:: 2026-12-14T08:30]`) is strictly cleaner for agents, Dataview, and `bob` than italic text prefixes.

**However, implementing the raw task literally hits two hard reliability traps:**

1. **The Obsidian Tasks right-to-left parser cliff.** Direct inspection of `~/bob/.obsidian/plugins/obsidian-tasks-plugin/main.js` proves that `obsidian-tasks-plugin` parses Dataview task fields strictly right-to-left (`Uo.deserialize`) and **aborts at the first unrecognized field**, while matching only `created:: *(\d{4}-\d{2}-\d{2})` and serializing `id`, `dependsOn`, `priority`, and `repeat` *before* `created`. Renaming `created` to `create`, **or** putting `HH:MM` inside `#task` lines' `[created:: ...]` today, silently blinds Obsidian Tasks to `[priority::]`, `[id::]`, `[dependsOn::]`, and `[repeat::]` to its left, causes duplicate `[created::]` fields when Tasks clones recurring tasks (`setCreatedDate: true`), breaks `dash.md`'s `sort by created`, and leaks text into `short mode` queries (`rotten.md`, `crowded.md`, `blocked.md`).
2. **Dropping Split on note bullets.** Taking *"or just convert to a task req if already a note bullet"* literally as a promptless note→req toggle would destroy `Ctrl+Shift+T`'s ability to split a loose note or `Future Work` drawer bullet out into its own `#task`.

### Recommended Solution (At a Glance)

- **Keep `[created:: ...]` as the single universal property key** (reject `create`):
  - **`#task` lines** keep **`[created::YYYY-MM-DD]`** (100% Obsidian Tasks-safe today; upgrades cleanly to datetime in place if `^task-props-use-time` later retires Tasks' date ownership).
  - **Task follow-up notes & notebook bullets** write **`[created:: YYYY-MM-DDTHH:MM]`** (native ISO-8601 `DateTime` in Obsidian Dataview; backdated date-only notes write `[created:: YYYY-MM-DD]`, eliminating the `00:00` sentinel hack).
  - **Agent-signed task notes** store provenance in a clean companion field **`[by:: host.agent]`**, never polluting the ISO datetime inside `[created::]`.
  - **Append-only timelines** (task logs under `decisions:task-log-entries-are-stamped-at-write` and `dated_notes: true` record journals) stay on leading italic stamps where chronological columns belong.
- **Render `[created:: ...]` with one unified `+` date-mark family** in `bob-ledger-tools`: `+ 16:39` (today, timed), `+ today` (today, date-only), `+ yesterday`, `+ Dec 8`, `+ Jul 7, 2025`, with exact datetime in the hover tooltip, quiet note opacity (`0.62`), and truthful Tasks-compatibility repair flags on `#task` lines.
- **Rework `Ctrl+Shift+T` into a compact, keyboard-first Transform Action Card** (modelled on `FreshnessDecayCardModal` / `CopyCardModal` — no search box) that prompts **only when ≥ 2 legal transformations exist** (open requirement or convertible task note), with invariant target-kind accelerators (**`t`** Task, **`r`** Requirement, **`n`** Note; `Esc`/`q`/`Ctrl+[` cancel), honest live consequence subtitles, zero-ceremony bypasses for single-action / batch / picker / Close-Card contexts, and **`Ctrl+]` retained** as the 1-keystroke direct note ↔ requirement toggle.

---

## Grounded Context: Vault Census & Governing Decisions

### Vault Empirical Census (`~/bob/`, measured 2026-12-14)

| Category | Stored Form Today | Live Vault | `done/` Archive | Total |
| --- | --- | ---: | ---: | ---: |
| `#task` lines | `[created::YYYY-MM-DD]` (1,027 no-space / 341 spaced live) | 1,179 | 4,342 | 5,521 |
| Notebook bullets | `[created::YYYY-MM-DD]` | 13 | 0 | 13 |
| Other bullets (section/legacy notes) | `[created::YYYY-MM-DD]` | 176 | 19 | 195 |
| Task follow-up notes (since Dec 13) | `*YYYY-MM-DD HH:MM* — body` | **2** | 0 | **2** |
| `dated_notes: true` record notes | `*YYYY-MM-DD HH:MM* — body` | 485 | 0 | 485 |
| Generated album track mirrors | `*YYYY-MM-DD HH:MM* — body` | 1,109 | 0 | 1,109 |
| Task log entries (Work/Rotten/Schedule/Cancel/Reopen) | `*YYYY-MM-DD HH:MM* — body` | 260 | 534 | 794 |
| Existing `[create::]`, `[by::]`, `[agent::]` fields | *(none)* | 0 | 0 | 0 |

Active ` ```tasks ` query blocks in `~/bob/` powered by `obsidian-tasks-plugin` (`taskFormat: "dataview"`, `setCreatedDate: true`):
- `dash.md` (5 blocks; line 993 `PENDING Tasks` explicitly runs **`sort by created`**; `NEXT Tasks` runs `sort by priority`)
- `rotten.md` (2 blocks, both `short mode`)
- `crowded.md` (1 block, `short mode`)
- `blocked.md` (8 blocks, all `short mode`, relying on `is blocked`, `is recurring`, `scheduled`, `tags`)
- Active ` ```dataview ` / `dataviewjs` blocks referencing `created`: **0**.

### Governing Architecture Decisions & Related Tasks

- **`decisions:task-block-anatomy`**: Every list line under `#task` has one closed role; only note bullets wear Obsidian's default dot; logs are distinct archive rows.
- **`decisions:task-reqs-are-met-with-their-task`**: A requirement (`- [ ] text` without `#task`) never carries `#task`, `[created::]`, lane, freshness, priority, schedule, or dependencies.
- **`decisions:task-log-entries-are-stamped-at-write`**: Task logs (`WORK LOG`, `ROTTEN LOG`, `SCHEDULE LOG`, `CANCEL LOG`, `REOPEN LOG`) lead with `*YYYY-MM-DD HH:MM* — ` (and Schedule transitions `*STAMP · FROM → TO*`).
- **`decisions:notebook-routes-write-notes`**: Notebooks hold only note bullets; top-level notes carry `[created::]` and sub-notes stay unstamped.
- **`decisions:q-and-ctrl-bracket-mirror-esc`**: Every Bob modal/card that `Esc` closes must also close on `q` and `Ctrl+[` (with `q` typing only in text inputs).
- **Related tasks in `~/bob/bob.md`**:
  - `^note-bullet-datetimes` (done Dec 14) & `^datetime-shorthands` (done Dec 14) & `^revert-datetime-notes` (cancelled Dec 14 because note recency helps agents).
  - `^task-props-use-time` (open P2: *"Migrate task properties that use a date value to use times instead"*) — the right dedicated home for deciding whether/when `#task` lines retire `obsidian-tasks-plugin` date ownership.
  - `^no-more-ctrl-shift-bracket` (open P2: *"Get rid of `<ctrl+shift+]>` in favor of just `<ctrl+]>`"*) — naturally synergizes with `Ctrl+Shift+T` becoming the universal Transform front door.

---

## Critique of the Original Plan (Five Hard Findings)

### Finding 1: The Obsidian Tasks Right-to-Left Parser Cliff (Hard Constraint)

Inspecting `~/bob/.obsidian/plugins/obsidian-tasks-plugin/main.js` exposes three interlocking behaviors that make putting a non-`YYYY-MM-DD` creation value (or a new key `create`) onto `#task` lines genuinely hazardous while `obsidian-tasks-plugin` remains active:

1. **Strict 10-character regex anchored to the closing bracket:**
   ```javascript
   // obsidian-tasks-plugin/main.js (DataviewTaskSerializer XT)
   createdDateSymbol: "created::",
   createdDateRegex: zi(/created:: *(\d{4}-\d{2}-\d{2})/)
   // where zi(r) wraps r in (?:[|\() *<r> *[)\]] *(?: *,)?$
   ```
   Neither `[create:: ...]` nor `[created:: 2026-12-14T08:30]` matches `createdDateRegex`.
2. **Right-to-left parsing aborts on the first unrecognized field (`Uo.deserialize`):**
   `Uo.deserialize` runs a `do { ... } while (n.matched)` loop stripping recognized fields from the end of the line (`$`). Worse, `obsidian-tasks-plugin`'s own canonical serialization order (`Jl`) puts **`id`, `dependsOn`, `priority`, `recurrenceRule`, and `onCompletion` BEFORE `createdDate`** (which is why live tasks like `bob.md:196` and `bob.md:726` already have `[id:: ...]` and `[priority:: high]` to the left of `[created:: ...]`). If `[create:: ...]` or `[created:: 2026-12-14T08:30]` sits to the right of `[priority::]`, `[id::]`, `[dependsOn::]`, or `[repeat::]`, Obsidian Tasks **stops scanning there** and swallows those fields into `task.description` — silently breaking `sort by priority` in `dash.md`, `is blocked` and `is recurring` in `blocked.md`, and recurring-task completion!
3. **Recurring-task duplication bug (`setCreatedDate: true`):**
   `task-status-cycler` delegates recurring task completion (`[repeat::]`) to `obsidian-tasks-plugin:set-status-symbol-to-x` (`010-core.js:4`, `160-plugin-completion.js:288`). Because `obsidian-tasks-plugin/data.json` sets `"setCreatedDate": true`:
   - If a recurring task carries `[created:: 2026-12-14T08:30]` (or `[create:: ...]`), Tasks leaves it inside `task.description`, clones that description verbatim into the next occurrence, **and** appends a fresh `[created:: 2026-12-15]` — producing duplicate creation fields (and dashed-orange repair pills) on every single recurrence!
   - Even with `setCreatedDate: false`, Tasks still copies the unrecognized `[created:: 2026-12-14T08:30]` verbatim into every future occurrence forever.
4. **Query & `short mode` regressions:**
   - `dash.md:993` (`sort by created` in `PENDING Tasks`) treats every task without a Tasks-valid `[created:: YYYY-MM-DD]` as `null`.
   - `rotten.md`, `crowded.md`, and `blocked.md` run `short mode`, which relies on Tasks stripping `created` into `span.task-created` so CSS collapses it to a single `+` glyph. An unrecognized field leaks straight into `span.task-description`.

> **Key takeaway:** As long as `obsidian-tasks-plugin` powers `dash.md`, `rotten.md`, `crowded.md`, `blocked.md`, and recurring completions, keeping `[created::YYYY-MM-DD]` on `#task` lines is not legacy timidity — it is a hard reliability invariant.

### Finding 2: Renaming `created` → `create` Solves Nothing and Splits the Vault

Bryan wrote ``(`create`?)`` tentatively. Renaming `created` to `create` is strictly dominated by keeping **`created`**:
- **Zero Tasks benefit:** `create` triggers the exact same Obsidian Tasks parser cliff, `short mode` leak, `dash.md` sort break, and `setCreatedDate: true` collision as a timed `created`.
- **High split-brain cost:** `5,521` tasks, `208` bullets, every frontmatter `created:` property, `bob stats`, `bob freshness`, `bob query`, `bob notebooks`, `bob gkeep`, `freshness/placement.rs`, `task-settle`, `bob-ledger-tools`, and `bob-navigation-hotkeys` already standardize on `created`. Introducing `create` either creates a permanent dual-key schema or forces a noisy 5,729-line rewrite across `done/` archives (which Bob treats as immutable history).
- **Backward compatibility for free:** Under `created`, every existing `[created::2026-10-01]` line is already a valid date-only value of the unified property.

### Finding 3: Dataview Requires ISO `T` (`YYYY-MM-DDTHH:MM`), Not Space

Direct inspection of `~/bob/.obsidian/plugins/dataview/main.js` (`date: q => ... string("T") ...`) confirms that Obsidian Dataview parses inline datetimes as native Luxon `DateTime` objects **only with a `T` separator** (`2026-12-14T08:30`). A space (`2026-12-14 08:30`) degrades to an opaque plain string, breaking Dataview comparisons and formatting.

Using **`[created:: YYYY-MM-DDTHH:MM]`** (while readers also accept space-separated `YYYY-MM-DD HH:MM` defensively) delivers four concrete wins:
1. Native `DateTime` typing in Dataview and `bob query`.
2. Matches Bob's existing YAML frontmatter `created: 2026-11-09T09:14:00-05:00`.
3. Eliminates the `00:00` sentinel hack (`docs/date-marks.md:282`): a date-only backdate (`2026-12-01: Talked to Bob`) simply writes **`[created:: 2026-12-01]`**, while a timed backdate (`2026-12-01 18:30: Dinner`) writes **`[created:: 2026-12-01T18:30]`**. Midnight `00:00` no longer has to pretend to mean "unknown time".
4. Single whitespace-free value token (cleaner Vim `W` / grep / diff behavior), while Obsidian renders it cleanly as `+ 08:30` / `+ Dec 1` so users never stare at the `T`.

### Finding 4: Scope Boundaries — Not Every Bullet Should Change

"All note bullets" needs four explicit boundary decisions to stay intuitive and reliable:

1. **Keep task logs (`WORK LOG`, `ROTTEN LOG`, `SCHEDULE LOG`, `CANCEL LOG`, `REOPEN LOG`) on leading italic stamps.** Logs are chronological audit timelines (`decisions:task-log-entries-are-stamped-at-write`), not note bullets, and Schedule Log rows carry transition arrows (`*06:55 · Dec 11 → Thu*`). Keeping logs left-stamped actually *strengthens* the visual contrast between authored notes (trailing `+ 16:39`) and machine/audit logs (leading `| 16:23 — ...`).
2. **Keep `dated_notes: true` record notes on leading italic stamps (for now).** Record notes (`485` live bullets + `1,109` generated album track projections) are visit/evolution journals that compile directly into album tracks (`tracks/*.md`) and Highlights PDF reading editions, where raw `[created:: 2026-12-08T19:17]` syntax would leak into prose exports unless every track/PDF renderer strips and reformats it. Leaving `dated_notes: true` record journals on leading italic stamps avoids churning 1,594 vault lines and lets Bryan live with `[created::]` on task notes and notebooks first.
3. **Keep creation-time task notes and nested sub-bullets unstamped.** A task created in one capture draft already stamps `[created::]` on its `#task` line; repeating identical timestamps on every initial bullet adds visual clutter without adding information (preserving `^note-bullet-datetimes`'s explicit *"(i.e. not at creation)"* rule). Nested bullets beneath a note belong to that note and stay unstamped (matching notebooks, records, and task notes today).
4. **Separate agent signatures cleanly into `[by:: host.agent]`.** Today, agent-captured task notes write `*2026-12-13 15:02 · 🤖 athena.foo* — body` (`docs/records.md:1450`). Embedding `· 🤖 athena.foo` inside `[created:: ...]` would break ISO-8601 and Dataview `DateTime` parsing. A dedicated sibling inline field **`[by:: athena.foo]`** (zero collisions in the vault today) keeps `created` purely temporal and `by` purely provenance, renders as a quiet `🤖 athena.foo` mark right beside `+ 15:02`, and reveals independently on cursor.

### Finding 5: `Ctrl+Shift+T` Must Not Lose Note-Bullet Splitting

Look carefully at the sub-requirement:
> `<ctrl+shift+t> keymap should be re-worked to prompt for action (e.g. split out task or convert to note, or just convert to a task req if already a note bullet)!`

If `Ctrl+Shift+T` on a note bullet bypassed the prompt and unconditionally converted it into a requirement:
- **Splitting a loose note or a `Future Work` drawer bullet into its own `#task` would break.** You would have to press `Ctrl+Shift+T` twice (note → req → carry), which leaves a `[>]` carried-req stub instead of a clean `- [[#^id|Alias]]` stub *and* triggers an unwanted first-req scoop that wraps remaining loose notes into `- **Notes**`.
- **Section bullets** (column-0 bullets under `## Ideas` or `^prj` `## Notes`) and **nested notes under another note** cannot legally become requirements at all (`req_parent` refusal); their only legal action is Split.

The right design makes `Ctrl+Shift+T` a **context-aware Transform Action Card** that prompts **whenever ≥ 2 transformations are legal** (open requirement → Split or Convert to note; convertible task note → Convert to requirement or Split) and **runs directly when only 1 action applies** (section bullet, nested note, batch count/visual, Close Card), while **keeping `Ctrl+]`** intact as the 1-keystroke direct note ↔ requirement flip.

---

## Comparison of Storage Options

| Dimension | Option A: `[create:: YYYY-MM-DD HH:MM]` everywhere *(Literal)* | Option B: `[created:: YYYY-MM-DDTHH:MM]` on `#task` AND notes | **Option C (Recommended): Unified `[created:: ...]` — `YYYY-MM-DD` on `#task`, `YYYY-MM-DDTHH:MM` on notes** |
| --- | --- | --- | --- |
| Single property key across tasks, task notes, notebooks | Breaks parity with 5,729 historical `[created::]` lines | Yes (`created`) | **Yes (`created`)** |
| Obsidian Tasks `Uo.deserialize` safety | **Broken** right of any Tasks key; `createdDate = null` | **Broken** unless moved left of all Tasks keys + linted | **100% safe** in any Tasks field order |
| Recurring task completion (`setCreatedDate: true`) | **Corrupts** (clones `[create::]` + appends `[created::]`) | **Corrupts** (clones timed `[created::]` + appends date-only `[created::]`) | **100% safe** |
| `dash.md` `sort by created` & `short mode` (`rotten`/`crowded`/`blocked`) | **Broken** (needs JS sort + CSS description hacks) | **Broken** (needs JS sort + CSS description hacks) | **100% works out of the box** |
| Dataview native `Date` / `DateTime` | Plain string (space separator) | Native `DateTime` everywhere | **Native `Date` on tasks, native `DateTime` on notes** |
| Backdated date-only notes | Needs `00:00` sentinel | Clean `[created:: YYYY-MM-DD]` | **Clean `[created:: YYYY-MM-DD]`** |
| Vault migration | 5,729 lines (or permanent dual-key split) | 2 live task notes + `obsidian-tasks-plugin/data.json` + `dash.md` + 40+ capture fixtures | **Only 2 live task notes** (`bob.md:67`, `bob.md:77`) |
| Path to future `#task` datetimes (`^task-props-use-time`) | Awkward (wrong key) | Paid upfront with Tasks friction | **Clean 1-switch upgrade** (same key, parser, and `+` renderer already handle datetimes!) |

> **What if you still want Option B (`HH:MM` on `#task` lines too)?**
> Option B is viable *only* if you explicitly choose to bundle `^task-props-use-time` into this effort and accept four mandatory guardrails: (1) set `setCreatedDate: false` in `obsidian-tasks-plugin/data.json` and teach `task-status-cycler` to rewrite `[created::]` on recurring completion so Tasks doesn't clone the old timestamp forever; (2) remove `"created"` from `TASKS_KEYS` in `freshness/placement.rs` and `080-freshness-placement.js` so every writer places `[created::]` strictly *before* `[priority::]`/`[scheduled::]`/`[id::]`/`[dependsOn::]`/`[repeat::]`, plus a lint catching misplaced `[created::]`; (3) replace `sort by created` in `dash.md:993` with a `bob-ledger-tools` JS sort function; and (4) add CSS in `bob-ledger-tools` to collapse `.tasks-layout-short-mode .task-description .bob-date-mark[data-field="created"]` to a bare `+`. Unless same-day minute ordering of tasks is urgent today, **Option C delivers ~95% of the win with zero Obsidian Tasks fragility.**

---

## Clearly Called-Out Requirement Adjustments

| # | Original Requirement (`^universal-create-prop`) | Proposed Adjustment | Justification |
| --- | --- | --- | --- |
| **A1** | Property named ``(`create`?)`` | **Keep `created` (`[created:: ...]`)** | Avoids dual-key split across 5,729 vault lines and frontmatter `created:`; `create` provides zero Obsidian Tasks compatibility benefit. |
| **A2** | Tasks AND note bullets both carry a creation datetime | **Keep `#task` lines date-only (`YYYY-MM-DD`); give task notes & notebook bullets minute precision (`YYYY-MM-DDTHH:MM`)** | Avoids Obsidian Tasks' right-to-left parser cliff, recurring-task duplication, `dash.md` sort break, and `short mode` leaks; keeps `^task-props-use-time` cleanly decoupled while sharing one key, parser, and `+` mark family. |
| **A3** | *"All note bullets"* | **Scope to task follow-up notes (added after task creation) + top-level notebook bullets; keep creation-time task notes, nested sub-bullets, task logs, and `dated_notes: true` record journals as-is** | Creation-time notes inherit the task's date without clutter; task logs and dated record journals are chronological timelines (1,594 record/track lines + PDF editions) where leading stamps belong. |
| **A4** | *(Unspecified)* Agent signatures on task notes | **Store agent provenance in `[by:: host.agent]` alongside `[created:: YYYY-MM-DDTHH:MM]`** | Preserves ISO-8601 & Dataview `DateTime` validity on `created`, keeps concerns cleanly separated, and renders as a quiet `🤖 host.agent` mark beside `+ 15:02`. |
| **A5** | `Ctrl+Shift+T` *"or just convert to a task req if already a note bullet"* | **Prompt on convertible task notes with BOTH `r` Convert to requirement (default `Enter`) and `t` Split into task; bypass prompt on single-action contexts, batches, pickers, and Close Card; keep `Ctrl+]` direct** | Prevents losing single-bullet task splitting on loose notes and `Future Work` drawer entries while making note → req just `Ctrl+Shift+T` → `Enter` (and `Ctrl+]` stays 1-keystroke). |

---

## Detailed Design: Intuitive, Reliable, Beautiful

### Part 1: Storage, Grammar, and Writer Architecture

```mermaid
---
title: "How do Bob list rows store creation time today vs. proposed?"
accTitle: "Creation metadata storage today versus proposed"
accDescr: "Compares today's three split storage formats against the proposed unified created inline field for tasks, task notes, and notebooks while keeping task logs and dated record journals on leading italic stamps."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 12
    wrappingWidth: 260
---
flowchart LR
  subgraph TODAY["Today (3 conventions)"]
    direction TB
    T_TASK["`**Tasks (#task)**<br/>created:: YYYY-MM-DD`"]
    T_NB["`**Notebook bullets**<br/>created:: YYYY-MM-DD`"]
    T_TNOTE["`**Task follow-up notes**<br/>Leading italic datetime`"]
    T_REC["`**Dated record notes**<br/>Leading italic datetime`"]
    T_LOG["`**Task log entries**<br/>Leading italic datetime`"]
  end
  subgraph PROP["Proposed (unified created + journals)"]
    direction TB
    P_TASK["`**Tasks (#task)**<br/>created:: YYYY-MM-DD`"]
    P_NB["`**Notebook bullets**<br/>created:: YYYY-MM-DDTHH:MM`"]
    P_TNOTE["`**Task follow-up notes**<br/>created:: YYYY-MM-DDTHH:MM<br/>optional by:: host.agent`"]
    P_REC["`**Dated record notes**<br/>Keep italic timeline lead`"]
    P_LOG["`**Task log entries**<br/>Keep italic timeline lead`"]
  end
  T_TASK -->|"unchanged"| P_TASK
  T_NB -.->|"add minute"| P_NB
  T_TNOTE ==>|"move to<br/>trailing mark"| P_TNOTE
  T_REC -->|"unchanged"| P_REC
  T_LOG -->|"unchanged"| P_LOG
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class T_TASK,T_NB,T_TNOTE focus
  class P_TASK,P_NB,P_TNOTE outcome
  class P_NB proposed
  class P_TNOTE proposed
  class T_REC,T_LOG,P_REC,P_LOG muted
  style TODAY fill:none,stroke:#3B78C2
  style PROP fill:none,stroke:#2E7D4F
```

*Caption: Moving task follow-up notes onto `[created:: YYYY-MM-DDTHH:MM]` unifies tasks, task notes, and notebooks under one trailing property and `+` mark family while leaving append-only task logs and dated record journals on leading italic stamps.*

#### Canonical Stored Syntax & Placement Rules

1. **Canonical value forms for `[created:: ...]`:**
   - **Date-only**: `[created:: YYYY-MM-DD]` (or `[created::YYYY-MM-DD]`) — emitted on `#task` lines and on date-only backdated notes (`2026-12-01: Talked to Bob`).
   - **Minute-precision**: `[created:: YYYY-MM-DDTHH:MM]` — emitted on task follow-up notes (added to an existing task or `^prj` `## Notes` section) and top-level notebook bullets (`bob capture @nb`, `bob capture @parent^id@ %n`, and Obsidian `o`/`O` settle in notebooks).
   - **Tolerant readers**: All Rust and JS readers accept `[created:: VALUE]` and `(created:: VALUE)`, optional ASCII spaces around `VALUE`, and either `T` or a single space between `YYYY-MM-DD` and `HH:MM` (validating real calendar dates `01–12`/`01–31` and `00:00–23:59`).
2. **Position on a note bullet:**
   - Always trailing, **before** any trailing `^block-id`:
     - Plain note: `- Check schema edge cases [created:: 2026-12-14T08:30]`
     - Named note: `- Check schema edge cases [created:: 2026-12-14T08:30] ^schema-edge`
     - Agent-signed note: `- Verified sync parity [created:: 2026-12-14T08:30] [by:: athena.foo]`
     - Agent-signed + named: `- Verified sync parity [created:: 2026-12-14T08:30] [by:: athena.foo] ^sync-parity`
3. **Backdating shorthand (preserved & cleaner):**
   - Typing `2026-12-01: Talked to Bob` on a task follow-up note or notebook bullet (in `bob capture` or Obsidian `o`/`O`/`Ctrl+Shift+O` settle) rewrites to `- Talked to Bob [created:: 2026-12-01]` (no synthetic `00:00`!).
   - Typing `2026-12-01 18:30: Dinner` rewrites to `- Dinner [created:: 2026-12-01T18:30]`.
   - A line that already carries a valid `[created:: ...]` field is kept verbatim (never double-stamped, never re-signed by an agent).
4. **Obsidian settle-stamping (`task-status-cycler`):**
   - When leaving insert mode (or blurring/switching leaf) after opening a task follow-up note with `o`, `O`, or `Ctrl+Shift+O` — **and now also top-level bullets in `type: "[[notebook]]"` notes!** — `planOpenLineNoteStamp` appends ` [created:: YYYY-MM-DDTHH:MM]` (inserted before any trailing `^id`) as **one isolated CodeMirror 6 transaction** (`isolateHistory.of("full")`, `userEvent: "bob.noteStamp"`). One `u` / `Cmd+Z` removes only the stamp, keeping the typed prose intact.
   - Creation-time notes (opened with `Ctrl+Shift+O` right after opening a new task scaffold, before leaving insert mode) keep `scaffold.creationNote = true` and stay unstamped.
   - Gmail wire bullets, empty bullets, checkboxes/reqs, and nested sub-bullets stay unstamped.
5. **What happens to `note_stamp.rs` and the 4-copy `note-stamp-twin.js`?**
   - `src/native/note_stamp.rs` stays in `bob-cli` for `dated_notes: true` record notes (which still use leading italic stamps).
   - For task notes, **stripping inline `[created:: ...]` and `[by:: ...]` is already standard inline-field cleanup** (reusing `task_fields` in Rust and inline-field strippers in JS), removing the need for task-note lead-stripping in `task-status-cycler`, `block-id-prompt`, and `bob-navigation-hotkeys` (legacy `*STAMP* — ` stripping can remain as a tiny read-only fallback for any older notes until pruned).

---

### Part 2: Visual Design & Obsidian Rendering (`bob-ledger-tools`)

#### Before vs. After in Obsidian Live Preview / Reading View

**Before (today — jagged prose column, log-like leading timestamps):**
```text
[/] # 🍅 Zettel Albums  🕒 today  + yesterday  ^zettel-albums
  ◇ Our first use-case for this functionality should be sase_blog_zettel!
  ◇ A status choice field should be assumed for zettel albums.
  ⊟ Notes
    • Zettel albums are meant to add an explicit integration with zettel notes!
    • I'm unsure about all of this, in particular the name "zettel album".
    • 16:39 — The research swarm that implements this should think hard!
    • 15:02 · 🤖 athena.foo — Verified choice-parent nesting rules.
  🔧 WORK LOG
    | 16:23 — Refined task
```

**After (unified trailing `+` mark — razor-clean prose edge, unmistakable note vs. log separation):**
```text
[/] # 🍅 Zettel Albums  🕒 today  + yesterday  ^zettel-albums
  ◇ Our first use-case for this functionality should be sase_blog_zettel!
  ◇ A status choice field should be assumed for zettel albums.
  ⊟ Notes
    • Zettel albums are meant to add an explicit integration with zettel notes!
    • I'm unsure about all of this, in particular the name "zettel album".
    • The research swarm that implements this should think hard!  + 16:39
    • Verified choice-parent nesting rules.  + 15:02  🤖 athena.foo
  🔧 WORK LOG
    | 16:23 — Refined task
```

#### Unified `created` Mark Contract (Extension to `docs/date-marks.md`)

1. **Glyph & typography:** Reuses the exact `.bob-date-mark[data-field="created"]` monochrome plus mask (`--bob-date-glyph-created`, `16×16`, `stroke-width: 1.9`, `1.08em` square, `0.8em` `--font-interface`, `tabular-nums`, `font-weight: 550`, `vertical-align: 0.05em`).
2. **Label grammar (one rule across date-only and datetime values):**

| Stored Value (evaluated on `2026-12-14`) | Visible Mark | Hover Tooltip (`aria-label`) |
| --- | --- | --- |
| `[created:: 2026-12-14T16:39]` | `+ 16:39` | `Created Mon, Dec 14 at 16:39 · today` |
| `[created:: 2026-12-14]` | `+ today` | `Created Mon, Dec 14 · today` |
| `[created:: 2026-12-13T16:39]` | `+ yesterday` | `Created Sun, Dec 13 at 16:39 · yesterday` |
| `[created:: 2026-12-08T20:22]` | `+ Dec 8` | `Created Tue, Dec 8 at 20:22 · 6 days ago` |
| `[created:: 2025-07-07T09:15]` | `+ Jul 7, 2025` | `Created Mon, Jul 7, 2025 at 09:15 · 525 days ago` |
| `[created:: 2026-12-14T00:00]` *(true midnight)* | `+ 00:00` | `Created Mon, Dec 14 at 00:00 · today` |

3. **Subtle visual hierarchy (quietest on notes, fading inside closed tasks):**
   - `#task` headline: existing `opacity: 0.7`, `--text-muted` (hover → `1.0` + 10% `currentColor` capsule wash).
   - Non-task note bullet / notebook bullet: **`opacity: 0.62`** at rest (a touch quieter than the task headline so prose words dominate effortlessly; hover → `1.0` + 10% capsule wash).
   - Inside a closed task (`li.task-list-item[data-task="x|X|-"]` or `.HyperMD-task-line[data-task="x|X|-"]`): inherits existing resting `--text-faint` tone.
4. **Companion `[by:: host.agent]` mark:**
   - Valid agent identifier matching `is_valid_agent_name` (`[A-Za-z0-9][A-Za-z0-9._@+-]{0,63}`, at least one letter).
   - Renders via the same `dateMarks` Live Preview / Reading View pass (no extra extension, shares `Toggle task date marks` and `dateMarksRefresh`) as a compact monochrome pill `span.bob-by-mark`: quiet robot silhouette mask (or monochrome `🤖` glyph at `0.8em`, `opacity: 0.62`, `--text-muted`) + `host.agent` in `0.78em` interface font; tooltip: `Written by host.agent`; cursor/click reveals `[by:: host.agent]`.
5. **Truthful Repair Flag (critical reliability detail!):**
   - `dateMarkCanonicalFields(text, { allowCreatedDatetime })` passes `allowCreatedDatetime: !isTaskLine`!
   - On **non-task lines** (task notes, notebook bullets, paragraphs): `[created:: 2026-12-14T16:39]` (and space form) renders cleanly as `+ 16:39` — never flagged.
   - On **`#task` lines**: only `YYYY-MM-DD` qualifies; a hand-typed datetime `[created:: 2026-12-14T16:39]` on a `#task` line stays an orange dashed repair pill, truthfully warning that `obsidian-tasks-plugin` cannot parse a datetime on a `#task` line!
6. **Midnight rollover, folding, and copy behavior:**
   - Existing `refreshDateMarksForRollover(now)` relabels `+ 16:39` → `+ yesterday` at midnight in Live Preview and Reading view without reload.
   - Whitespace-run folding (`dateMarkSelectionFold`) keeps uniform `0.3em` spacing and never traps the cursor.
   - `Toggle task date marks` reveals raw `[created:: 2026-12-14T16:39]` and `[by:: host.agent]` pills at once.

---

### Part 3: Reworked `Ctrl+Shift+T` — The Transform Action Card (`bob-navigation-hotkeys`)

#### Routing Decision Flow

```mermaid
---
title: "When does Ctrl+Shift+T prompt vs. run directly?"
accTitle: "Ctrl+Shift+T transform routing decision flow"
accDescr: "Three decisions route Ctrl+Shift+T to existing batch split or picker, the Transform Req card, the Transform Note card, or direct split and refusal."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 200
---
flowchart TD
  Q1{{"`**Batch, task, or drawer?**`"}}
  Q2{{"`**Open requirement?**`"}}
  Q3{{"`**Convertible note?**`"}}
  EXIST["`**Split or Picker**<br/>Batch, task, drawer`"]
  CARD_REQ["`**Transform Req**<br/>t Split · n To note`"]
  CARD_NOTE["`**Transform Note**<br/>r To req · t Split`"]
  OTHER["`**Direct Split / Refuse**<br/>Section splits; else notice`"]
  Q1 -->|Yes| EXIST
  Q1 -->|No| Q2
  Q2 -->|Yes| CARD_REQ
  Q2 -->|No| Q3
  Q3 -->|Yes| CARD_NOTE
  Q3 -->|No| OTHER
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class Q1,Q2,Q3 decision
  class EXIST,OTHER focus
  class CARD_REQ,CARD_NOTE outcome
  class CARD_REQ proposed
  class CARD_NOTE proposed
```

*Caption: `Ctrl+Shift+T` opens the compact Transform card only when at least two legal actions apply (an open requirement or a convertible task note), keeping batch splits, pickers, single-action lines, and refusals zero-ceremony.*

#### Visual Design of the Transform Card

Modelled directly on Bob's compact `Modal` cards (`FreshnessDecayCardModal` and `CopyCardModal`) — **no filter input box**, crisp header with cleaned bullet excerpt, two action rows with keycap badges, honest live consequence subtitles computed from the real planners (`planSplitBullets` / `taskReqToggle`) before any write, and a muted key-hint footer:

**On an open requirement (`- [ ] Handles Windows CRLF line endings`):**
```text
┌──────────────────────────────────────────────────────────┐
│  ⇄  Transform requirement                                │
│     “Handles Windows CRLF line endings”                  │
├──────────────────────────────────────────────────────────┤
│  t   Split into task                            [Enter]  │
│      Carry branch below owner · leaves → stub            │
│                                                          │
│  n   Convert to note                                     │
│      Move into Notes drawer                              │
├──────────────────────────────────────────────────────────┤
│  t task  ·  n note  ·  ↵ run  ·  j/k move  ·  esc close  │
└──────────────────────────────────────────────────────────┘
```
*(When the requirement has nested requirements, the `n` row stays visible in a muted disabled state with the honest explanation `Has 2 nested requirements — split or convert them first`, rather than silently failing or disappearing.)*

**On a convertible task note (`- Check CRLF survival [created:: 2026-12-14T08:30]`):**
```text
┌──────────────────────────────────────────────────────────┐
│  ⇄  Transform note                                       │
│     “Check CRLF survival”                                │
├──────────────────────────────────────────────────────────┤
│  r   Convert to requirement                     [Enter]  │
│      Move to reqs zone · files 2 loose notes under Notes │
│                                                          │
│  t   Split into task                                     │
│      New task below owner · leaves link stub             │
├──────────────────────────────────────────────────────────┤
│  r req  ·  t task  ·  ↵ run  ·  j/k move  ·  esc close   │
└──────────────────────────────────────────────────────────┘
```

#### Interaction & Keybinding Grammar

- **Invariant target-kind accelerators across every context:**
  - **`t`** → **Task** (Split / carry into its own `#task`)
  - **`r`** → **Requirement** (Convert note bullet into a task requirement)
  - **`n`** → **Note** (Convert requirement into a note bullet)
- **Navigation & confirm:** `j`/`k`, `↓`/`↑`, `Ctrl+N`/`Ctrl+P` move highlight; `Enter` runs the highlighted enabled action; mouse click runs any enabled row.
- **Cancel:** `Esc`, `q`, or `Ctrl+[` closes with zero writes (strictly honoring `decisions:q-and-ctrl-bracket-mirror-esc`).
- **Context matrix:**

| Context | `Ctrl+Shift+T` Behavior | Fast Path / Bypass |
| --- | --- | --- |
| Open requirement (leaf) | **Transform Req Card**: `t` Split into task (default `Enter`), `n` Convert to note | `Ctrl+]` remains 1-keystroke req → note |
| Open requirement (has nested reqs) | **Transform Req Card**: `t` Split into task (default `Enter`), `n` Convert to note *(disabled with inline reason)* | Or direct Split if Bryan prefers never showing a 1-enabled card — showing the disabled `n` row teaches *why* convert is unavailable |
| Loose task note / drawer entry / req-child note | **Transform Note Card**: `r` Convert to requirement (default `Enter`), `t` Split into task | `Ctrl+]` remains 1-keystroke note → req |
| Section bullet (`## Ideas`, `^prj` `## Notes`) | **Direct Split** (only 1 legal action; no prompt) | 1 keystroke |
| Nested note under another note (depth ≥ 2) | **Direct Split** of owning note (`SP2`; cannot become a req) | 1 keystroke |
| Task headline (`#task`) or drawer header | **Existing `TaskSplitPickerModal`** (Tab-mark child bullets) | Unchanged |
| Counted (`N<Ctrl+Shift+T>`) or Visual selection | **Direct batch Split** (no prompt) | Unchanged |
| Inside Close Card (`SuccessorOfferPickerModal`) | **Direct Carry** (`206g-successor-picker-requirements.js:8`) | Unchanged (never opens nested modal!) |
| Dropped `[-]` / Carried `[>]` req, managed line, log, Pomodoro | **Immediate teaching notice** (no modal) | Unchanged |

#### Metadata & Undo Semantics Across All 4 Conversions

| Transformation | What happens to `[created:: ...]` & `[by:: ...]` | Undo & Stale Safety |
| --- | --- | --- |
| **Note → Requirement** (`r` / `Ctrl+]`) | **Strips** `[created:: ...]` and `[by:: ...]` cleanly (per `decisions:task-reqs-are-met-with-their-task`: reqs carry no `[created::]`). Keeps `^anchor` and nested children. | 1 editor transaction (1 `Ctrl+Z` restores original note + timestamp byte-for-byte). Stale-checked against snapshot. |
| **Requirement → Note** (`n` / `Ctrl+]`) | **Leaves unstamped** (honest bytes: the req was not authored at conversion time; matches move/merge/scoop byte-preservation in `docs/capture.md:8281`). | 1 editor transaction. Stale-checked against snapshot. |
| **Note → Task split** (`t`) | **Strips** note's `[created:: ...]` and `[by:: ...]` from new task title, stub alias, and minted block ID. New `#task` receives **`[created:: today]`** (accurate task-creation date for `bob stats` and `bob freshness`). Plain stub `- [[#^id|Alias]]` stays clean. | Same-note: 1 editor transaction; cross-note (daily note): guarded Undo notice. |
| **Requirement → Task carry** (`t`) | New `#task` receives **`[created:: today]`**; `[>] [[#^id|Alias]]` stub stays clean; nested branch rebased via `task_block_layout`. | Same-note: 1 editor transaction; cross-note: guarded Undo notice. |

> **Future synergy with `^no-more-ctrl-shift-bracket`:** Once `Ctrl+Shift+T` owns the Transform Card, a later small follow-up for `^no-more-ctrl-shift-bracket` can optionally add a `Convert task to bullet (n)` action when `Ctrl+Shift+T` is pressed on a childless `#task` (or on a plain bullet outside a task), letting `Ctrl+Shift+]` retire cleanly without losing task demotion/promotion.

---

## Implementation Blueprint & Rollout Order

Everything cleanly layers into 5 testable phases across `bob-cli` and `bob-plugins` (`bob-mac-capture` is a thin client per `decisions:mac-capture-is-a-thin-client` and needs only preview fixture updates if any capture JSON strings change):

### Phase 1: `bob-cli` — Shared Inline Creation Helper, Readers, & Writers
1. **Shared `[created::]` & `[by::]` parser/writer helper** (new module `src/native/created_field.rs` or extension of `src/native/task_fields.rs`):
   - Parses date-only (`YYYY-MM-DD`) and minute-precision (`YYYY-MM-DDTHH:MM` and `YYYY-MM-DD HH:MM`), validating strict calendar dates and `00:00–23:59`.
   - Emits `[created:: YYYY-MM-DDTHH:MM]` (and `[created:: YYYY-MM-DD]` for date-only backdates), plus optional `[by:: host.agent]`, always inserted before any trailing `^block-id`.
   - Strips `[created:: ...]` and `[by:: ...]` cleanly for title/alias/block-ID derivation.
2. **Task follow-up note capture** (`src/native/capture/sub_bullet.rs`, `src/native/capture/plan.rs`, `src/native/capture/project_note.rs`):
   - Replace leading `*STAMP* — ` emission on task follow-up notes and `^prj` `## Notes` with trailing `[created:: YYYY-MM-DDTHH:MM]` (+ `[by:: host.agent]` when signed).
   - Date-colon backdates (`YYYY-MM-DD: body` → `[created:: YYYY-MM-DD]`; `YYYY-MM-DD HH:MM: body` → `[created:: YYYY-MM-DDTHH:MM]`).
3. **Notebook capture & scan** (`src/native/capture/notebook_note.rs`, `src/native/capture/notebook_create.rs`, `src/native/capture/notebook_bullets.rs`, `src/native/notebooks/scan.rs`):
   - Emit `[created:: YYYY-MM-DDTHH:MM]` on top-level notebook notes (date-colon backdates supported too).
   - `notebooks/scan.rs` already slices the 10-char `YYYY-MM-DD` prefix; add tests pinning `T` datetime values and strict calendar validation.
4. **Requirement toggle & Task Split** (`src/native/task_block_layout/writers.rs`, `src/native/task_split/plan.rs`, `src/native/highlights_ref/overwrite/book.rs`):
   - `toggle_note_req` (`note_to_req`) strips `[created:: ...]` and `[by:: ...]` when promoting a note bullet to a requirement (pinned in shared RW vectors).
   - `task_split/plan.rs` strips `[created:: ...]` and `[by:: ...]` from split titles, stub aliases, and minted block IDs (pinned in shared SP vectors; keep legacy leading-stamp stripping as a harmless fallback).
5. **Docs & shared vectors**: Update `docs/date-marks.md`, `docs/capture.md`, `docs/notebooks.md`, `docs/task-requirements.md`, `docs/task-split.md`, `docs/reference/vault-format.md`, and `sase/memory/glossary/note-bullet.md` (via `/sase_memory_write`).

### Phase 2: `bob-plugins` (`bob-ledger-tools`) — Unified `+` Date Marks & `[by::]` Marks
1. **`136-date-marks.js` & `266-plugin-date-marks.js`**:
   - Extend `dateMarkCanonicalFields(text, options)` to accept `YYYY-MM-DDTHH:MM` (and space form) on `created` when `options.allowCreatedDatetime` is true (`!isTaskLine`).
   - Extend `dateMarkModel` / `dateMarkLabel` / tooltip: today + time → `16:39` (`Created Mon, Dec 14 at 16:39 · today`); today + date-only → `today`; other days reuse existing grammar with `at HH:MM` in tooltip.
   - Add quiet `[by:: host.agent]` mark rendering (`.bob-by-mark`) in the same ViewPlugin & Reading View post-processor, gated by `body.bob-date-marks`.
2. **`styles.css`**:
   - Add note-bullet quiet opacity (`0.62`) for `.bob-date-mark[data-field="created"]` outside `.HyperMD-task-line` / `li.task-list-item` headline, plus `.bob-by-mark` quiet styling and forced-colors / reduced-motion support.
   - Keep `bob-date-marks` repair flag truthful: non-task datetime `[created::]` is replaced by the mark and never flagged; `#task` datetime `[created::]` stays flagged in dashed orange.
3. **Tests**: Extend `scripts/test-ledger-tools-stamp-marks.cjs` and date-marks conformance vectors (`DM` / `DN` / `RO`), plus Playwright look-e2e confirming light/dark contrast and alignment.

### Phase 3: `bob-plugins` (`task-status-cycler` & `block-id-prompt`) — Settle Stamping & Twin Sync
1. **`task-status-cycler/src/199b-open-line-plan.js` & `141-plugin-open-line.js`**:
   - Update `openLineNoteStampChange` to append ` [created:: YYYY-MM-DDTHH:MM]` (or `[created:: YYYY-MM-DD]` for date-colon backdates) before any trailing `^block-id`, in the same isolated CM6 transaction (`userEvent: "bob.noteStamp"`).
   - Extend settle eligibility to top-level bullets in `type: "[[notebook]]"` notes as well as task notes and `^prj` `## Notes` bullets.
2. **Sync RW twin** (`task-status-cycler/src/198-task-reqs-writers-twin.js` & `bob-navigation-hotkeys/src/698-task-reqs-writers-twin.js`):
   - Mirror `note_to_req` stripping `[created:: ...]` and `[by:: ...]` against the updated Rust RW vectors.
3. **`block-id-prompt` & `task-status-cycler/src/030-task-toggles.js`**:
   - Already strip `[...::...]` in block-ID naming (`015-prompt-block-id-naming.js:153`); ensure `Ctrl+Shift+]` promotion (`030-task-toggles.js`) updates a timed `[created:: YYYY-MM-DDTHH:MM]` on a promoted note to date-only `[created:: YYYY-MM-DD]` so promoted `#task` lines stay Tasks-safe!

### Phase 4: `bob-plugins` (`bob-navigation-hotkeys`) — `Ctrl+Shift+T` Transform Card
1. **Pure model** (new fragment e.g. `653a-transform-card-model.js`):
   - Classifies single-line cursor context and computes exact action rows (`id`, `key`, `title`, `detail`, `enabled`, `disabledReason`, `isDefault`) from `planSplitBullets` and `taskReqToggle` (already bundled at `698-task-reqs-writers-twin.js`!).
   - Returns `{ mode: "card", kind, excerpt, actions }` only when ≥ 2 actions apply (open req or convertible task note); otherwise returns direct pass-through (`batch`, `picker`, `direct-split`, `refuse`).
2. **Compact modal** (new fragment e.g. `653b-transform-card-modal.js`):
   - Subclasses `Modal` (matching `FreshnessDecayCardModal` / `CopyCardModal` styling, zero search input).
   - Handles `t`/`r`/`n`, `j`/`k`/`↑`/`↓`/`Ctrl+N`/`Ctrl+P`, `Enter`, and `Esc`/`q`/`Ctrl+[` (`decisions:q-and-ctrl-bracket-mirror-esc`).
   - Re-checks `editor.getValue() === snapshot` before executing; applies `taskReqToggle` in one editor transaction (landing cursor on the moved bullet + showing the `◇ First requirement` notice when scooping!) or delegates to `splitRequirementCarry` / `applyTaskSplitSameNote` / `applyTaskSplitCrossNote`.
3. **Wire into `653-plugin-task-split.js`** (command name updated to *"Transform bullet (split / req / note)"*, same `Ctrl+Shift+T` chord) and update `257-task-split-apply.js` / `259-task-split-req-carry.js` against the updated SP vectors.
4. **Tests**: Unit tests for every Transform Card routing case, disabled-nested-req row, stale guard, `q`/`Ctrl+[`/`Esc`, single-undo note↔req conversion, and Close Card isolation (`Ctrl+Shift+T` inside `SuccessorOfferPickerModal` still carries directly).

### Phase 5: Deploy & Tiny Vault Cleanup
1. Build & validate `bob-plugins` (`npm run validate`), run `bob plugins sync`.
2. Migrate the **2** live italic-stamped task notes in `~/bob/bob.md` (`lines 67 and 77`) from `*2026-12-13 17:xx* — ...` to trailing `[created:: 2026-12-13T17:xx]`.
3. Update `bob-mac-capture` fixtures if any capture preview fixture snapshots task-note output, and verify macOS CI green.

---

## Live Verification Checklist (In Obsidian)

- [ ] A task note added via `bob capture @bob+id` or `o`/`O`/`Ctrl+Shift+O` lands with trailing `[created:: YYYY-MM-DDTHH:MM]` (before `^id`) and renders as quiet `+ 16:39` aligned flush with creation-time sibling notes.
- [ ] Hovering `+ 16:39` shows `Created Mon, Dec 14 at 16:39 · today`; moving the cursor into it reveals `[created:: 2026-12-14T16:39]`; one `u` after `o` settle removes only the stamp.
- [ ] An agent-captured task note lands with `[created:: YYYY-MM-DDTHH:MM] [by:: host.agent]` and renders quietly without corrupting `created` in Dataview.
- [ ] A backdated `2026-12-01: Talked to Bob` note writes `[created:: 2026-12-01]` (no `00:00`) and renders as `+ Dec 1`.
- [ ] Top-level notebook bullets created via capture or Obsidian `o`/`O` carry `[created:: YYYY-MM-DDTHH:MM]` and keep Notebook Card `last_note` readouts working.
- [ ] `#task` lines keep `[created::YYYY-MM-DD]`: `dash.md` `PENDING Tasks` sorts cleanly, `rotten.md`/`crowded.md`/`blocked.md` `short mode` stays compact, recurring tasks complete without duplicate `[created::]` fields, and a hand-typed datetime on a `#task` line shows the honest orange repair pill.
- [ ] `Ctrl+Shift+T` on an open requirement opens the Transform Req card (`t` Split [Enter], `n` Convert to note); on a req with nested reqs, `n` shows disabled with reason.
- [ ] `Ctrl+Shift+T` on a convertible task note opens the Transform Note card (`r` Convert to requirement [Enter], `t` Split into task); converting note → req strips `[created::]` cleanly in one `Ctrl+Z` undo.
- [ ] `Ctrl+Shift+T` on a section bullet, nested note, counted batch, visual selection, task headline, drawer header, or inside the Close Card skips the Transform card and performs its existing direct action.
- [ ] `q`, `Ctrl+[`, and `Esc` all cancel the Transform card without writing; `Ctrl+]` still toggles note ↔ req in one keystroke.
