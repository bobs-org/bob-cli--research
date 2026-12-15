# Creation timestamps for task requirements — design research

**Subject:** `~/bob/bob.md#^task-req-create-times` — *"Start adding creation timestamp to task reqs when it differs from the parent task's creation time!"*, its two sub-notes (*"The appropriate `+<create_datetime>` text should be rendered next to the task req"*; *"We already do something similar to this for note bullets"*), and its attached screencast (`~/bob/vid/20261215_122426.mp4`).

**Date:** 2026-12-15 · **Researcher:** `gem`

---

## Executive summary and verdict

**Verdict: Build — with five justified adjustments.**

Four hours after shipping task birth/close minutes (`bob-cli-y6`, `decisions:task-lines-carry-birth-and-close-minutes`) and cancelling `^universal-create-prop`, Bryan hit an immediate authoring asymmetry in Obsidian (`vid/20261215_122426.mp4`): leaving Insert mode (`⌃[`) on a newly typed note bullet immediately stamped `12:24 — foobar`, while leaving Insert mode on a newly typed task requirement right above it (`◇ foobar`) stamped nothing. Live vault git history confirms this is not a corner case: across 5,327 commits since 2026-11-20, **142 of 478 requirement additions (~30%) were added to already-existing tasks**, and **~98% of requirement authoring happens in Obsidian**.

The feature earns its keep — **requirements define scope, so knowing which criteria were added hours or days after a task was born (or after an agent already researched it) is even more useful than dating a follow-up note** — *provided* we avoid two traps: bloating requirement lines with redundant `[created::]` date fields that only exist for Obsidian Tasks, and spamming false `+1 min` timestamps on requirements typed in Obsidian right after pressing `O` to create a task.

**Recommended design in one paragraph:** Store a single optional inline field **`[created_at:: YYYY-MM-DDTHH:MM]`** at the trailing slot of a requirement line (directly before any trailing `^anchor`, never paired with `[created::]`), written only when Bob witnesses a new requirement created **outside its structural parent's birth session and exact birth minute** (with structural-parent inheritance down nested requirement chains and into child notes, plus an Obsidian continuous `O → ⌃[ → o` creation-session guard). Render it in Obsidian Live Preview and Reading View with the exact **`+ 12:24` / `+ yesterday` / `+ Dec 12`** task date mark (`span.bob-date-mark[data-field="created"]`), resting cleanly in muted ink on `met`/`moot`/`excluded`/`dropped` rows, with an enriched tooltip showing both exact timestamp and elapsed time since the task was created (`12m after the task was created`). Keep raw bytes out of every non-editor surface (Close Card, Carry/Promote titles, Mac Idle Agenda, agent snapshots) by parsing `created_at` in `task_reqs`, translate cleanly on `Ctrl+]` Note ↔ Req round-trips, and ship readers before writers.

---

## 1. Ground truth: what Bryan asked and demonstrated

Inspecting `~/bob/bob.md:40-45`, `~/bob/sase.md:125-135`, and the 17.3-second screen recording `~/bob/vid/20261215_122426.mp4` (frames + embedded Keystrokes WebVTT track) pins down the exact user expectation:

1. **The context (`2026-12-15`):**
   - At `08:12`, Bryan cancelled `^universal-create-prop` (`superseded by [[#^task-create-close-times]]`), deciding to keep note bullets on leading italic stamps (`*YYYY-MM-DD HH:MM* — body`) and `#task` lines on `[created_at:: YYYY-MM-DDTHH:MM]` beside `[created::YYYY-MM-DD]`.
   - At `08:15`, `^task-create-close-times` closed. Tasks now render `+ 12:12` at the trailing end of the task line (`docs/date-marks.md` §Minutes).
   - At `12:12`, Bryan created `sase.md#^coders-must-commit-or-var` with two requirements; at `12:21–12:22` he revised/added requirements; at `12:24` he recorded the screencast; at `12:27` he filed `^task-req-create-times`.
2. **What the screencast shows (`vid/20261215_122426.mp4`):**
   - On `^coders-must-commit-or-var` (whose headline renders `+ 12:12`), Bryan is on a freshly opened empty requirement line (`◇ |`, line 130).
   - `00:00.8–00:04.4`: He types `foobar`, presses `⌃[` (Vim Escape). Nothing happens: the line stays `◇ foobar`.
   - `00:05.1–00:10.8`: He presses `⌃⇧K` then `⌃⇧O` (opening a note bullet in `- **Notes**`), types `foobar`, and presses `⌃[`. The instant he leaves Insert mode, `task-status-cycler`'s `openLineScaffold` (`141-plugin-open-line.js:236-262`) stamps `*2026-12-15 12:24* — `, which Live Preview renders as `• 12:24 — foobar`.
   - `00:12–00:16`: He hovers his mouse pointer **at the trailing end of `◇ foobar`** — directly below the task headline's `+ 12:12` — visually pointing to where `+ 12:24` should have appeared.

---

## 2. Critique of the plan in general

### Why this is a genuinely good idea

1. **Scope-creep visibility is high-leverage.** Requirements are acceptance criteria. On tasks that live across days or get picked up by SASE agents (e.g., `bob.md#^o-tag-directive`, born at `07:05`, three requirements added at `08:47–08:51`, researched at `09:07`), knowing whether a requirement predates or postdates a research/plan run in `🛠️ WORK LOG` answers a real operational question in one glance.
2. **Backed by actual usage volume.** A live vault census (4,674 open notes, 634 open tasks, 22 open req-owning tasks with 42 open reqs) plus 5,327 vault git commits since 2026-11-20 shows:
   - **478 requirement additions** across 305 commits (`336` alongside new tasks; **`142` (~30%) added to existing tasks**).
   - **~98% authored in Obsidian** (`470` via Obsidian/vault-sync commits, `2` via `bob task`, `6` via merges; capture supports existing-task reqs too and must stay in parity).
   - **Zero pre-existing inline fields, anchors, or note stamps** on the 42 live open requirements today — meaning rollout starts on a completely clean slate with zero legacy field collisions.
3. **Eliminates a jarring interaction cliff.** `task-status-cycler` already arms an `openLineScaffold` with `kind: "req"` on `o`/`O`, prunes it if left empty, and stamps `kind: "note"` on insert-leave — it simply falls through and does nothing for non-empty `kind: "req"` (`141-plugin-open-line.js:236-283`).

### Honest risks and pitfalls to guard against

1. **The Obsidian `O → ⌃[ → o` minute-rollover trap (largest UX risk).**
   - In Bob Mac Capture, a task and its initial requirements are typed in one draft and share one clock sample.
   - In Obsidian, pressing `O` stamps `[created_at:: M]` on the `#task` line *when `O` is pressed* (`199b-open-line-plan.js:27-32`). Median requirement length in the live vault is **92 characters** (p90 **153**, max **278**). Typing a detailed task title, pressing `⌃[` (which flushes and disarms the `task` scaffold), and immediately pressing `o` to type 2–3 initial requirements routinely crosses a minute boundary — we literally observed this in today's vault git log on `sase.md#^bob` (task created at `09:26`, first requirement committed at `09:27–09:28`).
   - Naive strict comparison (`write_minute != owner.created_at`) without bridging `O → ⌃[ → o` would stamp `+ 09:27`, `+ 09:27`, `+ 09:28` on every initial requirement of an Obsidian-authored task, inverting the feature from *"highlight late additions"* into *"visual noise on every fresh task."*
2. **Crossing the fieldless-requirement boundary (`decisions:task-reqs-are-met-with-their-task`).**
   - `docs/task-requirements.md` §1 and `docs/task-instants.md` §Never on explicitly forbid inline fields on requirements (and `task-reqs-are-met-with-their-task` lists *"reqs need their own fields"* as a reopen trigger).
   - Reopening that boundary is justified **only if** we keep the rule narrow and non-slippery: passive birth provenance (`created_at`) is the *sole* field allowed on a requirement. A requirement still never carries `#task`, `[created::]`, `[closed_at::]`, lanes, freshness, priority, schedules, or dependencies.
3. **Raw source weight in plain Markdown / mobile / GitHub.**
   - `[created_at:: 2026-12-15T12:24]` adds 32 bytes to late requirements (~30% of reqs). That is acceptable at 32 bytes, whereas a paired `[created_at:: ...] [created::...]` (55 bytes) would bloat 92-character lines unnecessarily.
4. **Silent raw-field leaks across downstream readers.**
   - Today `clean_req_text` (`src/native/task_reqs.rs:346` and its 4 JS twins) strips only trailing `^anchor`; `capture_pomodoros_agenda.rs:1911-1918` passes raw req `body` straight to Bob Mac Capture's Idle Agenda; `agents/requests.rs:1173` copies `node.text`; and `111-project-seed-reqs.js:73-83` appends `[created:: today]` without stripping a pre-existing `[created_at::]` if `bob-ledger-tools` is absent. All four would leak ugly or mismatched `[created_at:: ...]` bytes unless handled upfront.

---

## 3. Justified adjustments to the requirements

| Requirement as filed | Justified adjustment | Why |
| --- | --- | --- |
| *"Start adding creation timestamp to task reqs"* | **Store standalone `[created_at:: YYYY-MM-DDTHH:MM]`** (before any trailing `^anchor`); **never write `[created::]`** on a req. | Reqs lack `#task` and are never parsed by Obsidian Tasks. Standalone `created_at` saves 23 chars/line, makes date-mismatch bugs impossible, keeps `created` date-only vault-wide, and parses natively as `DateTime` in Dataview and `bob query`. |
| *"when it differs from the parent task's creation time"* | **Compare against the structural parent's effective birth minute** (parent req's valid `created_at`, walking up to owner task's valid `created_at`), **plus** a continuous `O → ⌃[ → o` creation-session exemption in Obsidian. | Prevents redundant `+ 12:24` stamps on child reqs authored inside a late depth-1 req, aligns child notes under late reqs, and eliminates false `+1 min` stamps when authoring a new task and its first reqs in Obsidian. Legacy tasks without `created_at` fail open to stamping (matching `note_stamp.rs`). |
| *"The appropriate `+<create_datetime>` text should be rendered next to the task req"* | **Reuse the exact task `created` date-mark grammar:** `+ HH:MM` today (`+ 12:24`), `+ yesterday` / `+ Dec 12` / `+ Dec 12, 2025` on other days, with exact datetime **and elapsed time since task birth** in the hover tooltip. | Matches task lines (`+ 12:12`) and note stamps (`12:24 —` / `Dec 8 —`). Showing full datetimes on older days bloats wrapped lines and breaks visual parity across the task block. |
| *"We already do something similar to this for note bullets"* | **Mirror the trigger, gate, and history-isolation mechanics — NOT the leading italic storage syntax.** Also wire the `- [ ` typing assist (`199a-req-typing.js`) and lossless `Ctrl+]` Note ↔ Req translation. | Trailing `+ 12:24` keeps the left reading column of requirements aligned and matches the video cursor position. Wiring `- [ ` and `Ctrl+]` closes the two biggest Obsidian authoring gaps that note-only scaffolding misses. |
| *(unstated)* Legacy history, Carry/Promote, raw edits | **No backfill; Carry & Promote drop the req's `created_at` and birth the new `#task` at gesture time; raw edits outside `o`/`O`/`- [ `/capture stay unstamped.** | Preserves the witness rule (`decisions:task-lines-carry-birth-and-close-minutes`), Stats "Created" accuracy, and `docs/task-requirements.md` §6 ("the new task is born today and inherits nothing"). |

---

## 4. Storage format analysis

Four storage candidates were evaluated against Obsidian Tasks 8.6.0, Obsidian Dataview, `bob query` (`src/native/dataview/index.rs:584-586`), `bob-ledger-tools` date marks (`136-date-marks.js`, `styles.css:2215`), and raw Markdown legibility:

| Criterion | A. Standalone `[created_at:: YYYY-MM-DDTHH:MM]` *(Recommended)* | B. Paired `[created_at:: …] [created::…]` | C. Datetime `[created:: YYYY-MM-DDTHH:MM]` | D. Leading italic `*YYYY-MM-DD HH:MM* — ` |
| --- | --- | --- | --- | --- |
| Raw bytes added | **+32 chars** | +55 chars | +29 chars | +22 chars |
| Visual placement | **Trailing `+ 12:24`** (aligned prose left edge) | Trailing `+ 12:24` | Trailing `+ 12:24` | Leading `12:24 —` (jagged left edge; contradicts prompt & video) |
| Dataview / `bob query` type | **Pure `DateTime`** everywhere (`created` stays `Date`) | Clean types, redundant field | **Mixed `Date`/`DateTime` under `created`** | Not an inline field |
| Safe if `#task` added by hand | **Yes** (never blinds Tasks; flags as repair pill until `[created::]` added) | Yes | **No** (triggers Tasks `extractField` parser cliff) | Yes |
| Date-mismatch failure mode | **Impossible** (single field) | Possible (`task_time_mismatch`) | Impossible | Impossible |
| Reading View rendering | **Direct replacement** (no hidden `.bob-date-instant` carrier needed) | Needs carrier + fold machinery | Conflicts with DN7 (datetime `created` is a repair pill) | Stamp wrapper |
| Repair flag integration | **Zero CSS changes** (`styles.css:2215` already flags invalid `created_at` and skips `data-bob-date-instants~="created_at"`) | Needs pair attribute | Breaks DN7 task repair flag | None |

**Why Option A wins decisively:** On `#task` lines, `[created:: YYYY-MM-DD]` exists *only* as a compatibility tax for Obsidian Tasks (`decisions:task-lines-carry-birth-and-close-minutes`). Requirements are never parsed by Obsidian Tasks, so paying a 23-character redundant-field tax — plus creating a date-mismatch state and needing hidden DOM carriers in Reading View — buys nothing. Meanwhile Option C violates both `docs/task-instants.md` ("`[created::]` stays `YYYY-MM-DD` forever") and Bryan's cancellation of `^universal-create-prop` (`bob.md:770`). Standalone `[created_at:: YYYY-MM-DDTHH:MM]` reuses the exact 16-byte local wall-clock grammar (where `T00:00` is real midnight, never an unknown-time sentinel), preserves a clean vault-wide type invariant (`created` = `Date`, `created_at` = `DateTime`), and drops straight into the existing Live Preview repair-flag selector (`styles.css:2215`).

### Exact line grammar and validity contract

```markdown
- [ ] Agents should support opt-out [created_at:: 2026-12-15T12:24]
- [ ] Agents should support opt-out [created_at:: 2026-12-15T12:24] ^opt-out
- [-] Old requirement [created_at:: 2026-12-15T12:24]
```

A requirement line's `created_at` is **valid** iff all six hold:

1. **Requirement role:** The line is recognized as a requirement by `task_reqs` / `taskReqForest` (outside frontmatter, code fences, and quotes).
2. **Code masking & single occurrence:** After `mask_inline_code`, `(^|[^A-Za-z0-9_-])created_at\s*::` matches **exact count 1** (so prose like `` `[created_at:: 2026-12-15T12:24]` `` never interferes).
3. **Canonical field:** `[created_at:: YYYY-MM-DDTHH:MM]` or `(created_at:: YYYY-MM-DDTHH:MM)` with matching brackets, lowercase key touching `::`, ASCII spaces only, and a strict 16-byte calendar minute (`parse_strict_local_minute`). Writers always emit `[created_at:: YYYY-MM-DDTHH:MM]`.
4. **Trailing placement:** Nothing follows the field except optional whitespace and at most one trailing `^anchor`. A `created_at` embedded mid-sentence or placed *after* `^anchor` is `req_time_misplaced` (repair pill in Live Preview; repaired on open tasks by `bob task tidy`).
5. **No conflicting `created` partner:** If the req line also carries a gated `created::` occurrence, `created_at` is refused (`req_time_conflict`) so Bob never renders two `+` marks on one requirement.
6. **No `closed_at`:** A requirement is met or moot with its owner (`decisions:task-reqs-are-met-with-their-task`); `[closed_at::]` on a req remains invalid (`task_time_misplaced`, repair pill, dropped on open tasks by `bob task tidy`).

---

## 5. The gating and parent-inheritance model

One clean two-layer rule governs every writer in both `bob-cli` and `bob-plugins`:

```mermaid
---
title: "When does Bob stamp a new task requirement?"
accTitle: "Task requirement birth-minute gating decision tree"
accDescr: "Checks whether a requirement already carries created_at, was authored in its parent's creation session, or matches its structural parent's effective birth minute before stamping created_at."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 18
    wrappingWidth: 240
---
flowchart TD
  Q1{{"`**Already carries created_at?**`"}}
  Q2{{"`**Born in parent session?**`"}}
  RESOLVE["`**Resolve structural parent**<br/>Parent req created_at, else task created_at`"]
  Q3{{"`**Write minute equals parent?**`"}}
  KEEP["`**Leave untouched**<br/>Keep existing bytes`"]
  OMIT["`**Leave unstamped**<br/>Inherits parent birth time`"]
  STAMP["`**Stamp created_at**<br/>Before trailing anchor`"]

  Q1 -->|Yes| KEEP
  Q1 -->|No| Q2
  Q2 -->|"Yes (same draft or O→o)"| OMIT
  Q2 -->|No| RESOLVE
  RESOLVE -->|"Parent minute or unknown"| Q3
  Q3 -->|"Yes (exact minute)"| OMIT
  Q3 -->|"No or unknown"| STAMP

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class Q1,Q2,Q3 decision
  class RESOLVE focus
  class KEEP,OMIT,STAMP outcome
```

*Figure 1 — Either exemption (authored in the parent's creation session, or exact minute equality with the structural parent's effective birth minute) leaves the requirement unstamped; otherwise Bob writes `[created_at:: YYYY-MM-DDTHH:MM]` before any trailing `^anchor`.*

### Why both layers matter

1. **Layer 1 — Structural-parent inheritance (pure, shared via vectors):**
   - A requirement's **effective birth minute** is its own valid `created_at`, else its parent requirement's effective birth minute, else its owning `#task` line's valid `created_at` (else `None`).
   - Adding a nested requirement subtree to an existing task at `12:24` stamps **only the new subtree's root** (`+ 12:24`), leaving children written with it clean and unrepetitive. Adding another sub-requirement beneath that root later at `14:05` compares against `12:24` and stamps `+ 14:05`.
   - **Bonus synergy for child notes under late reqs:** Updating `openLineNoteBirthMinute` (`199b-open-line-plan.js:892`) to resolve the structural parent's effective birth minute (parent req's valid `created_at`, else owner task's valid `created_at`) means a note added under a `+ 12:24` req during minute `12:24` won't redundantly print `12:24 —` right beneath `+ 12:24`, while a note added at `13:00` still stamps `13:00 —`.
   - **Legacy tasks without `created_at`:** 19 of 22 live req-owning tasks today have only date-only `[created:: YYYY-MM-DD]`. Their effective birth minute is `None`, so new requirements added to them are stamped (failing open to stamping, identical to `note_stamp.rs:103-114`).
2. **Layer 2 — Written-with-parent session exemption (fixes the Obsidian `O → ⌃[ → o` gap):**
   - In `bob capture`, tasks and requirements created in the same draft (including a later `@route+id [ ] ...` item targeting a task created earlier in the same batch, via `planner.task_was_created`) are already exempt.
   - In Obsidian (`task-status-cycler`), when `O` creates and settles a non-empty `#task` line, record an ephemeral `recentCreatedTask = { path, lineIndex, taskDigest, touchedAt }`. While the user immediately opens consecutive requirements on that task via `o` (or `- [ `), mark those scaffolds `creationReq = true` (unstamped) and refresh `touchedAt`. Clear `recentCreatedTask` immediately on blur, leaf/file switch, cursor exit from the task block, any non-creation command, or **2 minutes of idle time**.
   - This keeps the pure byte gate strictly exact-minute (`decisions:task-lines-carry-birth-and-close-minutes`) with zero loose grace windows, while making authoring a 3-requirement task over 90 seconds in Obsidian feel effortless and clean.

---

## 6. Visual and interaction design

To make the feature feel native, quiet, and genuinely beautiful in Obsidian:

```text
[■] • 🍅 Start requiring that certain agents always commit! + 12:12 ^coders-must-commit-or-var
  ◇ Agents should be given the ability to opt-out for specific epic phases!
    • This could be used for verification-only phases.
  ◇ Agents that are expected to commit should prefer to fix issues themselves + 12:21
  ◇ Add explicit variable fallback when no commit is warranted + 12:24
  ▤ Notes
    • I think a finalizer could probably be used for this?
    • 12:24 — Check handoff finalizer ordering
```

1. **Exact visual sibling of task `+` marks:**
   - Reuse `span.bob-date-mark[data-field="created"]` (`+` 16×16 stroke-1.9 mask, `0.8em` interface font, `tabular-nums`, weight `550`, quiet `--text-muted` ink at `0.7` opacity, `1.0` opacity + 10% capsule on hover, `0.3em` folded leading space via `data-fold-space="true"`).
   - **Label grammar:** `+ HH:MM` on Δ 0 (`+ 12:24`, real midnight `+ 00:00`), `+ yesterday` on Δ −1, `+ Dec 12` same year, `+ Dec 12, 2025` across years. Midnight rollover (`relabelRenderedDateMarks`, `266-plugin-date-marks.js:790`) updates rendered marks in place automatically.
2. **State-aware resting CSS (must cover derived states, not just `[data-task]`):**
   - Existing closed-task resting rules (`styles.css:2184-2199`) match `[data-task="x"|"X"|"-"]`. Derived **Met** (owner done), **Moot** (owner cancelled), and **Excluded** (ancestor dropped/carried) requirements keep `data-task=" "` in the DOM — their state lives on `[data-bob-req-state]`.
   - Add resting rules for `.HyperMD-task-line[data-bob-req="true"]:is([data-bob-req-state="met"], [data-bob-req-state="moot"], [data-bob-req-state="excluded"], [data-bob-req-state="dropped"]) .bob-date-mark[data-when]` (and the matching `li.task-list-item` selector): `--bob-date-ink: var(--text-faint, var(--text-muted)); opacity: 0.75; text-decoration: none;` so the timestamp quiets proportionally with finished/dropped requirements and **never gets slashed through** on dropped rows.
3. **Contextual tooltip with elapsed lead time:**
   - Line 1: `Added Tue, Dec 15 at 12:24 · today` (distinct from a `#task`'s `Created …`, clarifying it was added to the task).
   - Line 2 *(when the owning `#task` has a valid `created_at` ≤ the req's `created_at`)*: `{lead} after the task was created` — e.g., **`12m after the task was created`** or **`3d 2h after the task was created`** — reusing `dateMarkLeadText` (`136a-date-mark-minutes.js:84`) verbatim! Stored in `data-lead` so midnight rollover preserves it. Never contains `::`.
   - Keyboard & touch accessibility: rendered req marks carry `tabindex="0"` and inherit `setupDateMarkInspection()` (`266c-plugin-date-mark-instants-rendered.js:267`) automatically because they set `data-rendered="true"` and `data-time="HH:MM"`.
4. **Instant snap-to-mark on `⌃[` in Obsidian:**
   - When `flushOpenLineScaffold` appends ` [created_at:: 2026-12-15T12:24]` at the end of `foobar` (before any `^anchor`) as one `isolateHistory("full")` transaction (`userEvent: "bob.reqStamp"`), the Vim Normal-mode cursor sits on `'r'` (strictly left of the space run). `dateMarkSelectionFold` (`136-date-marks.js:184`) immediately folds the field, so the user sees `◇ foobar` snap smoothly to `◇ foobar + 12:24` on `⌃[` — matching the crisp feedback of note bullets, with one `u` undoing only the stamp if ever unwanted.
   - Moving the caret onto `+ 12:24` or clicking it reveals `[created_at:: 2026-12-15T12:24]` for direct editing; malformed edits lose the widget and immediately light up the existing orange dashed repair border (`styles.css:2215`).

---

## 7. Complete lifecycle, writer matrix, and edge cases

Every writer, mutation, and reader across the three repos:

| Surface / Gesture | Behavior for req `[created_at::]` | Notes & subtle traps caught |
| --- | --- | --- |
| **Obsidian `o` / `O` on task or req** (`task-status-cycler`) | Arm `kind: "req"` scaffold with `surroundings` (`prefix`, `suffix`) and `creationReq`. On `vim-mode-change` (insert-leave), `blur`, or leaf change (after empty prune), walk every non-empty req in `[middleStart, middleEnd)` top-down through `taskReqForest`, stamping each whose write minute ≠ structural parent's effective birth minute (propagating newly stamped parents to children typed in the same insert session!). | Do **not** filter by `leadingWhitespace === indent` (unlike notes), because pressing `<Tab>` in Insert mode to add a nested req under an existing req changes indent; structural-parent resolution handles both nested new reqs (unstamped under just-stamped parent) and late child reqs under existing reqs (stamped!). |
| **Obsidian `- [ ` typing assist** (`199a-req-typing.js`) | When `- [ ` expands to `- [ ] ` (including depth-1 rehoming into the reqs zone), upgrade any armed `note` scaffold to `req` (refreshing `surroundings` post-rehome) or arm a fresh `req` scaffold. | Without this, typing `- [ ` on a blank bullet under a task silently bypasses stamping. |
| **Obsidian `Ctrl+]` Note ↔ Req** (`toggle_note_req` in Rust + JS twin) | **Note → Req:** if the note has a canonical unsigned minute lead `*YYYY-MM-DD HH:MM* — body` with time ≠ `00:00`, translate it to trailing `[created_at:: YYYY-MM-DDTHH:MM]` (omitted if it equals the structural parent's effective birth minute). Unstamped, backdated (`00:00`), or agent-signed (`· 🤖 NAME`) notes keep their bytes (never invent time or lose provenance). **Req → Note:** if the req has a valid `created_at`, strip it and prepend `*YYYY-MM-DD HH:MM* — ` (omitted if equal to structural parent's effective birth minute). | Makes `Ctrl+]` twice a **lossless round-trip** and eliminates today's quirk where `Ctrl+]` on a stamped note produces `- [ ] *2026-12-15 12:24* — text`. |
| **`bob capture` (CLI, Mac, agents)** | New-task / new-project reqs stay unstamped. Existing-task reqs (`@route+id [ ] …`, `@route+id` req bullets, `@route:id` req bullets) go through `plan_insert_reqs_capture` (`src/native/capture/sub_bullet.rs:300`), which already resolves `parent_preimage` — stamp depth-1 roots with the draft's one clock sample unless same-draft (`planner.task_was_created`) or `draft_minute == task_birth_minute(parent_preimage)`. Nested reqs in the same capture block inherit the new root's birth minute (unstamped). Agent captures write plain `[created_at:: M]` (no `🤖` inside the timestamp). | Zero work on keystroke-path `capture-parse` / `capture-complete`; <10µs on `capture --dry-run` / commit (well within `decisions:capture-keystrokes-have-latency-budgets`). |
| **Drop (`Alt+[`) & Restore (`Alt+]`)** | Preserve `[created_at::]` verbatim. | Cancel Log records when dropped; `created_at` preserves when added. |
| **Carry (`Ctrl+Shift+T` / Close Card)** | Strip req's `created_at` (already done by `SPLIT_INLINE_FIELD_RE` in `task_split/plan.rs:51` and `256-task-split-plan.js:607`); new `#task` is born at carry gesture's minute (`docs/task-requirements.md` §6). Descendant reqs travel with their own `created_at` intact. | Stub (`- [>] [[#^id\|Alias]]`) carries no `created_at`. |
| **Project Promotion (`bob projects promote`)** | Outer req becomes `## Tasks` row born at promotion's minute. **`111-project-seed-reqs.js:64-83` must explicitly strip req `created_at`** before appending `[created:: today]` + witnessed `[created_at:: M]`, so a missing `bob-ledger-tools` API can never leave a mismatched `created_at`. Nested reqs keep their `created_at`. | Catches a real latent mismatch bug in `111-project-seed-reqs.js`. |
| **Task Merge & Task Move** | Move/merge req lines byte-for-byte (never re-stamp). | Preserves original creation history. |
| **`bob task tidy`** | On **open** tasks only, repair misplaced or same-minute-duplicate req `created_at` into canonical trailing position and drop malformed / conflicting / `closed_at` fields on reqs (updating `content_preserved` in `task_tidy/mod.rs:249`). Closed tasks and `done/` are never touched. | Keeps vault self-healing via `bob tick` without rewriting history. |
| **Downstream text & JSON readers** | `clean_req_text` (`src/native/task_reqs.rs:346` + 4 JS twins) strips a valid trailing `created_at` and populates `ReqNode.created_at`. `ReqLineJson` (`task_reqs.rs:184`) and `SnapshotReq` (`agents/requests.rs:1168`) add optional `created_at: Option<String>` (`skip_serializing_if = "Option::is_none"`). `capture_pomodoros_agenda.rs:1911` strips valid `created_at` from req `AgendaLine.text`. | Prevents raw `[created_at:: …]` leaks in Close Card rows, Excluded tooltips, Mac Idle Agenda, and agent snapshots, while staying 100% additive and backwards-compatible for `bob-mac-capture`. |

---

## 8. Cross-surface architecture and rollout plan

```mermaid
---
title: "How does requirement creation time flow across Bob?"
accTitle: "Cross-surface ownership of requirement creation timestamps"
accDescr: "bob-cli owns the grammar, vectors, capture writer, and clean JSON text; bob-plugins mirrors the vectors for Obsidian authoring and display; bob-mac-capture optionally renders an agenda badge from Bob's additive JSON."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 18
    wrappingWidth: 220
---
flowchart TB
  subgraph CLI["bob-cli (authority)"]
    direction TB
    CONTRACT["`**Req instant contract**<br/>Grammar, vectors, tidy`"]
    CAPTURE["`**Capture & carry**<br/>Stamp late reqs; strip on carry`"]
    JSON["`**Clean JSON & text**<br/>ReqNode, agenda, close card`"]
    CONTRACT -->|validates| CAPTURE
    CONTRACT -->|parses| JSON
  end

  subgraph PLUGINS["bob-plugins (Obsidian)"]
    direction TB
    AUTHOR["`**Authoring writers**<br/>o/O, - [ , Ctrl+] round-trip`"]
    MARKS["`**Date marks & CSS**<br/>+ HH:MM mark, hover lead, repair`"]
    AUTHOR -->|writes Markdown| MARKS
  end

  subgraph MAC["bob-mac-capture (thin client)"]
    PREVIEW["`**Diff preview & agenda**<br/>Raw diff; clean agenda badge`"]
  end

  CONTRACT -->|copied vectors| PLUGINS
  JSON -.->|"optional badge<br/>(additive JSON)"| PREVIEW

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class CONTRACT,CAPTURE,JSON focus
  class AUTHOR,MARKS outcome
  class PREVIEW muted
  class PREVIEW proposed
  style CLI fill:none,stroke:#3B78C2
  style PLUGINS fill:none,stroke:#2E7D4F
  style MAC fill:none,stroke:#6B7280
```

*Figure 2 — `bob-cli` is the single authority for req-instant parsing, vectors, and clean JSON; `bob-plugins` mirrors the vectors for Obsidian writers and date marks; `bob-mac-capture` needs no breaking changes and can adopt an agenda badge optionally.*

### Recommended phased rollout (readers before writers)

1. **Phase 1 — Contract, vectors, and Rust readers (`bob-cli`):**
   - Add `req_instant` resolver, `place_req_created_at`, and `stamp_req_birth` alongside `src/native/task_instants.rs` (plus shared vector suite `tests/fixtures/task_instants/req_vectors.json` covering validity, code masking, trailing `^anchor`, structural-parent inheritance, and `Ctrl+]` translation).
   - Update `task_reqs.rs` (`ReqNode.created_at`, `clean_req_text`, additive `ReqLineJson.created_at`), `capture_pomodoros_agenda.rs` (strip valid `created_at` from req `AgendaLine.text`), `agents/requests.rs` (`SnapshotReq.created_at`), `task_block_layout/writers.rs` (`toggle_note_req` round-trip), and `task_tidy/mod.rs` (repair open-task req instants).
   - Document in `docs/task-instants.md`, `docs/task-requirements.md`, and `docs/date-marks.md`, and write a new decision record (`decisions:task-reqs-carry-birth-minutes`) partly superseding `decisions:task-lines-carry-birth-and-close-minutes` and `decisions:task-reqs-are-met-with-their-task`.
2. **Phase 2 — Obsidian display and reader twins (`bob-plugins`):**
   - Copy vectors and port `reqInstant` / `clean_req_text` into `bob-ledger-tools` (plus the 3 other `task-reqs-twin` copies) and `111-project-seed-reqs.js` (strip req `created_at` on promotion).
   - Extend `bob-ledger-tools` Live Preview (`266b-plugin-date-mark-instants.js`) and Reading View (`266c-plugin-date-mark-instants-rendered.js`) to render standalone valid req `[created_at:: YYYY-MM-DDTHH:MM]` as `+ HH:MM` / `+ yesterday` / `+ Dec 12` with the `Added …` + `{lead} after the task was created` tooltip, `data-bob-date-instants="created_at"`, midnight rollover, and resting/no-strike CSS on `met`/`moot`/`excluded`/`dropped` rows.
3. **Phase 3 — Writers (`bob-cli` capture + `bob-plugins` Obsidian authoring):**
   - Wire `plan_insert_reqs_capture` in `bob-cli` to stamp existing-task capture reqs (recording before/after capture latency benchmarks per `decisions:capture-keystrokes-have-latency-budgets`).
   - Wire `task-status-cycler` (`141-plugin-open-line.js`, `199b-open-line-plan.js`, `199a-req-typing.js`, `199-req-toggle.js`): `kind: "req"` scaffold stamping on insert-leave/blur/leaf-change (with `isolateHistory("full")`, `recentCreatedTask` continuous `O → ⌃[ → o` exemption, structural-parent inheritance for both reqs and child notes, `- [ ` scaffold upgrade, and `Ctrl+]` Note ↔ Req translation).
4. **Phase 4 *(Optional, independent)* — Bob Mac Capture agenda polish (`bob-mac-capture`):**
   - Decode optional `created_at` on `CaptureRequirementAnnotation` and render a quiet `+ 12:24` / `+ Dec 12` trailing badge in `CaptureAgendaView` (gated by `Scripts/macos-ci-check` and exact-SHA macOS CI watch). `BlockDiffCard` continues showing verbatim tinted bytes as designed.

### Key acceptance criteria

- Typing a req on an existing task via `o` → `foobar` → `⌃[` (at `12:24` under a `12:12` task) immediately renders `◇ foobar + 12:24`, stores `- [ ] foobar [created_at:: 2026-12-15T12:24]`, and one `u` undoes only the stamp.
- Creating a new task with `O` at `12:12:50`, hitting `⌃[` at `12:13:05`, and immediately adding 2 reqs via `o` leaves both initial reqs unstamped; leaving the task and adding a 3rd req at `12:20` stamps `+ 12:20`.
- Capturing `@bob+id [ ] Late req` (with nested `- [ ] Child req`) stamps only `Late req`; capturing `@bob New task` with req bullets stamps neither.
- Hovering `+ 12:24` shows `Added Tue, Dec 15 at 12:24 · today` and `12m after the task was created`; after midnight it relabels in place to `+ yesterday` without reload.
- Pressing `Ctrl+]` on `- *2026-12-15 12:24* — Check X` converts it to `- [ ] Check X [created_at:: 2026-12-15T12:24]`; pressing `Ctrl+]` again restores `- *2026-12-15 12:24* — Check X`.
- Carrying (`Ctrl+Shift+T`) or promoting (`bob projects promote`) a late req births a clean `#task` at the gesture's minute with no leaked or mismatched `created_at`.
- Close Card, Mac Idle Agenda, and `bob agents` snapshots never leak raw `[created_at:: …]` bytes; a malformed `[created_at:: nope]` on a req lights up the orange dashed repair pill and is cleaned on open tasks by `bob task tidy`.

---

## 9. Open questions with recommended defaults

1. **Tooltip verb on requirement `+` marks?** → **`Added`** (e.g., `Added Tue, Dec 15 at 12:24 · today` + `12m after the task was created`). Alternative: `Created` for strict parity with `#task` tooltips.
2. **Idle cap on Obsidian's `O → ⌃[ → o` creation session?** → **2 minutes** since the last finished line in that unbroken creation session (also cleared immediately on blur, tab switch, or leaving the task block). Alternative: pure single-minute equality with no `O → ⌃[ → o` bridge (simpler code, but produces noisy `+1 min` stamps on Obsidian-authored tasks).
3. **Also update child notes under a late req to inherit the req's `created_at`?** → **Yes** (one unified structural-parent birth rule for both sub-reqs and child notes). Alternative: keep child notes comparing against the owner `#task`'s `created_at` (causes redundant `12:24 —` notes right beneath `+ 12:24` reqs).
4. **Ship the Mac Idle Agenda `+ 12:24` badge in the same epic or as a follow-up?** → **Optional Phase 4 follow-up.** Phase 1 already strips raw `[created_at:: …]` from `AgendaLine.text`, so the Mac app stays completely clean on day one without blocking Obsidian/CLI rollout on macOS CI.

---

## 10. Provenance and evidence

- **Task & media:** `~/bob/bob.md:40-45` (`^task-req-create-times`), `~/bob/bob.md:50-56,735-771` (`^o-tag-directive`, `^task-create-close-times`, cancelled `^universal-create-prop`), `~/bob/sase.md:125-140` (`^coders-must-commit-or-var`, `^bob`), and `~/bob/vid/20261215_122426.mp4` (probed via `ffprobe`, Keystrokes WebVTT extracted, 9 timestamped frames visually inspected).
- **Repositories inspected:**
  - `bob-cli` at `5b33adc4`: `docs/task-instants.md`, `docs/task-requirements.md`, `docs/task-anatomy.md`, `docs/date-marks.md`, `docs/capture.md`, `src/native/task_instants.rs`, `src/native/note_stamp.rs`, `src/native/task_reqs.rs`, `src/native/task_block_layout.rs`, `src/native/task_block_layout/writers.rs`, `src/native/task_split/plan.rs`, `src/native/task_split/carry.rs`, `src/native/capture/plan.rs`, `src/native/capture/sub_bullet.rs`, `src/native/capture/block_diff.rs`, `src/native/capture_pomodoros_agenda.rs`, `src/native/task_complete/req_close.rs`, `src/native/task_merge/payload.rs`, `src/native/task_tidy/mod.rs`, `src/native/agents/requests.rs`, `src/native/dataview/index.rs`.
  - `bob-plugins` at `f898107a`: `task-status-cycler/src/{023-task-instant-writers-twin,140-plugin-vim,141-plugin-open-line,199-req-toggle,199a-req-typing,199b-open-line-plan,199d-open-note-key-plan}.js`, `bob-ledger-tools/src/{081-task-instants,136-date-marks,136a-date-mark-minutes,136b-date-mark-instant-carriers,136-stamp-marks,139-task-reqs,264-plugin-task-reqs,266-plugin-date-marks,266b-plugin-date-mark-instants,266c-plugin-date-mark-instants-rendered}.js`, `bob-ledger-tools/styles.css:2072-2340,8802-8959`, `bob-navigation-hotkeys/src/{100-yank-and-paths,111-project-seed-reqs,212-project-conversion}.js`.
  - `bob-mac-capture` at `41d71db8`: `Sources/BobMacCapture/{BlockDiffCard,CaptureAgendaView}.swift`, `Sources/CaptureCore/CaptureRequirementMark.swift`.
- **Live vault telemetry (`~/bob`, 2026-12-15):** Read-only scan of 4,674 open notes (634 open tasks, 22 open req-owning tasks, 42 open reqs, median 92 chars / p90 153 / max 278, 0 existing req fields/anchors/stamps) and 5,327 git commits since 2026-11-20 (305 req commits, 336 birth reqs, 142 existing-task reqs).
- **Audited memory & artifact reads:** `roster:decisions` (126 records); `decisions:task-lines-carry-birth-and-close-minutes`, `decisions:task-reqs-are-met-with-their-task`, `decisions:task-block-anatomy`, `decisions:capture-bullets-mirror-the-task-block`, `decisions:task-log-entries-are-stamped-at-write`, `decisions:existing-task-links-carry-notes`; glossary terms `req`, `drawer`, `freshness`, `decay`, `note-bullet`; prior artifacts `research:202612/task_birth_close_minutes/task_birth_close_minutes__final.md` and `research:202612/universal_created_property/universal_created_property.md`.
- **Mermaid figures rendered and visually verified (`@mermaid-js/mermaid-cli` 12.0.0, PDF-mirroring config):** Figure 1 (`682.3 × 1008 px`, fit `88.6%`), Figure 2 (`757 × 874 px`, fit `86.2%`).
