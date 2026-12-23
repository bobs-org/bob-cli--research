# Designing the `#QUESTION` Task Type Across Bob and SASE

**Bead:** `bob-cli-13r` (`bob.md#^question-tasks` · `bob ‹ dev ‹ root`)  
**Date:** 2026-12-22  
**Author:** Researcher `gem`  
**Scope:** `bob-cli`, `bob-plugins`, `bob-mac-capture`, `sase-bob`, `sase` / `sase-core`, and the Bob vault (`question.md`, `~/.config/bob/config.yml`)

---

## 1. Executive Summary & Verdict

**Verdict: Build — with 6 deliberate requirement adjustments.**

Bridging open `#QUESTION` tasks into the existing `question.md` Root Album solves a real, observable lifecycle split in Bryan's vault. Right now, a `question/` Record Note is an archival knowledge card (no lanes, no `]s` freshness review, no Pomodoro time tracking, no `#agent` dispatch), while a `#task` is ephemeral work whose answer disappears into `done/` after seven days. Making `#QUESTION` a special Task Type (`[type:: QUESTION]`, entered in two keystrokes as `#q` in capture) with a dedicated **Answer Bullet** and a close-time bridge into `question/` unifies inquiry and durable knowledge—and turns `#QUESTION #agent` (including `#research_swarm`) into an automated research-to-knowledge pipeline.

At the same time, inspecting the live vault (`question.md`, `question/legends.md`, `~/.config/bob/config.yml`) and all five repositories uncovered **seven sharp architectural tensions** that a literal implementation of the brief would hit. Addressing them up front via six explicit requirement adjustments turns a brittle bolt-on into a cohesive, idiomatic Bob feature:

1. **Trigger on Complete (`[x]`) only — never on Cancel (`[-]`) or merge retirement.**
2. **Default to "Save to Questions", with a deliberate secondary "Close without saving to Questions" hatch** (mirroring the Took Card's `0` option) so throwaway lookups do not pollute the curated `question/` album.
3. **Make closing idempotent and reopen-safe:** if a Question Task already links `question/<stem>.md`, re-closing defaults to updating that record instead of duplicating or failing on `record_exists`.
4. **Separate the short record `title` (filename stem) from the full `ask` sentence** — matching live `question/legends.md` (`title: Legends`, `ask: how would Paperclip implement...`) and preventing verbatim duplication in `question.md`'s `index_facets: [ask, answer]`.
5. **Honor `question.md`'s `always_sets: [area]` and `record_area_inbox_forbidden` rules** when creating a new topic inline, auto-filling `area` from the task's root area and prompting for a non-inbox area only when closing from an inbox note.
6. **Cover `bob agents accept` (Obsidian Agent Card "Accept & close") and Pomodoro `x` closes** alongside `Ctrl+Enter` and Capture Panel `!note:id`, so reviewing an agent-answered Question Task never bypasses record creation.

For **Requirement 3 (agent answering & close enforcement)**, the cleanest cross-repo architecture is a unified **`sase bob answer`** command backed by **`bob question answer`** (single vault writer) and a tiny, Bob-agnostic **`close_required_fields`** check in `sase-core` / `sase`. That enforces answering before `sase bead close` (and `/sase_final`) without coupling `sase-core` to `bob-cli` or `~/bob`, writes the Answer Bullet immediately on vault hosts, and falls back to `sase-bob` harvest materialization on remote/vault-less hosts.

### Governing Decisions Consulted

This design was checked against the `decisions` memory web (`sase memory read roster:decisions`):

| Decision | How It Governs This Design |
| --- | --- |
| `decisions:task-block-anatomy` & `decisions:task-owned-sase-blocks` | The task-child role registry is closed; the new Answer Bullet requires a registered role, writer zone, shared TA vectors, and a monochrome `16×16` stroke glyph; only plain note bullets keep Obsidian's default dot. |
| `decisions:pomodoro-names-are-configured-types` & `decisions:capture-sigils-say-where-what-how` | Free-standing `#<type>` assigns a Task Type (`[type:: QUESTION]`) and `types:` governs mintable Pomodoro names; `#q` expands immediately because no configured type starts with `Q`. |
| `decisions:capture-expands-unique-type-prefixes` & `decisions:capture-type-expansion-types-the-lead` | Typing `#q` auto-expands to `#question` on the first character without needing a type accelerator. |
| `decisions:capture-percent-o-tags-tasks` | Bob-owned structural markers never enter `%o:` tag catalogs; using Task Type avoids inventing a conflicting tag. |
| `decisions:closing-a-planned-task-asks-how-long-it-took` | Ask-first, write-last close gating; sequence Question Close Card before Took Card; `Esc`/`q`/`Ctrl+[` writes nothing; mobile exempt in v1. |
| `decisions:unblocked-tasks-are-offered` & `decisions:answering-advances-the-walk` | Managed Done keeps recovery automatic and offers successors explicitly; canceling on a `]s` walk landing leaves the task open and parked, confirming advances once. |
| `decisions:q-and-ctrl-bracket-mirror-esc` | `Esc`, `Ctrl+[`, and non-text-focus `q` cancel the Question Close Card cleanly. |
| `decisions:mac-capture-is-a-thin-client` & `decisions:capture-keystrokes-have-latency-budgets` | `bob-cli` computes the `question_close` payload lazily only when a draft closes a Question Task; Bob Mac Capture only decodes, renders, and re-dispatches. |
| `decisions:root-albums-hang-from-vault-root` & `decisions:album-choice-field-rules` | `question.md` is a Root Album whose `topic` choice field has `always_sets: ["area"]` and refuses inbox areas (`record_area_inbox_forbidden`). |
| `decisions:album-tracks-are-stored-projections` | Record creation updates `question.md`'s `[!records]` index atomically; `question/tracks/topic/<topic>.md` refreshes lazily via `bob albums sync`, never synchronously inside capture/close. |
| `decisions:card-editors-cover-authored-type-fields` | Adding optional `task` (`values: link`) to `question.md`'s schema gets Record Card `=` editor coverage out of the box. |
| `decisions:flagged-bank-rows-link-to-flag-tasks` | Precedent for bidirectional task-to-object links, bounded `O(1)` resolution, and avoiding vault-wide rescans. |
| `decisions:bob-cli-releases-ride-a-daily-train` | `bob-cli` ships first via the daily train; JSON contracts across `bob-plugins`, `bob-mac-capture`, and `sase-bob` must grow additively with capability gating. |

---

## 2. Critique of the Plan & Justified Requirement Adjustments

### 2.1 Is This a Good Idea?

**Yes — with high leverage.** Inspecting Bryan's live vault shows the gap is already real, not hypothetical:

- `question.md` already exists as a Root Album (`parent: "[[root]]"`, `emoji: ❓`, `walk_by: topic`, `index_facets: ["ask", "answer"]`) with schema fields `topic` (required choices, `always_sets: ["area"]`), `area` (required `values: area`), `ask` (required text), and `answer` (optional text).
- Its sole existing record, `question/legends.md`, has `answer: —` (empty) and an inbound link from `gkeep_inbox.md`. Bryan captured a question in his task inbox, manually created a `question/` record, and now the unanswered record sits outside `]s` freshness review, outside Pomodoro planning, and outside `#agent` dispatch.
- Meanwhile, SASE's `#agent` dispatch and `#research_swarm` macros are built around `#task` lines (`bob agents requests`). Promoting questions to a first-class Task Type lets Bryan capture a question in 2 seconds (`#q How does X work? @dev`), optionally hand it to an agent (`%o:agent`), track time in `— QUESTION` Pomodoros, read a crisp synthesized Answer Bullet directly under the question, and promote the resolved Q&A into `question/` with zero copy-paste.

### 2.2 Seven Critiques & Architectural Tensions

1. **Ambiguity between "Task Type" and "Special Task Species Tag".**
   In Bob's glossary (`glossary:task-type`), ALL-CAPS `QUESTION` is a **Task Type** (`[type:: QUESTION]`, entered as `#q`/`#question`), whereas `#ref`, `#chapter`, `#prj`, and `#gtd` are lowercase **structural tags**. Using `[type:: QUESTION]` gives instant `#q` capture expansion, automatic `— QUESTION` Pomodoros, Stats tracking, and `offclock_types` inheritance—at the cost that Task Types are mutable (e.g., via Pomodoro rename) and all 8 palette slots in `~/.config/bob/config.yml` are currently occupied. Guarding `plan.question_type` in `bob types rename` (mirroring `plan.reading_type`) and sharing one hue slot (or taking `orange` if `CLEAN` retires after its 2027-01-08 trial) resolves both cleanly.
2. **"Closed" includes Cancelled (`[-]`), which must not demand an answer.**
   In Bob (`docs/mail-close-card.md`), "close" covers both Complete (`[x]`/`[X]`) and Cancel (`[-]`). Forcing an answer and a `question/` record when cancelling an irrelevant, duplicate, or merged-away question would turn cleanup into friction.
3. **Strict "always create a record" risks polluting a curated album.**
   `question.md`'s summary is *"Questions worth asking and the best answers so far, organized by topic."* Ephemeral operational questions (e.g., *"What port is staging Postgres on?"* or *"Does Costco close at 6 on Sunday?"*) benefit from `#QUESTION` + Answer Bullet + `#agent`, yet do not belong permanently in `question/`. Without an explicit opt-out, Bryan would either pollute `question/` or cancel answered questions.
4. **`question/legends.md` proves `title` ≠ `ask`.**
   In `question/legends.md`, `title` is `Legends` (stem `question/legends.md`) while `ask` is the full question (`how would Paperclip implement something like sase's recently implemented Legends?`). Blindly copying the task title into both `title` and `ask` produces 80-character filenames and duplicates the full question twice on every row of `question.md`'s `[!records]` index (`index_facets: [ask, answer]`).
5. **Creating a new topic cannot be a bare text string.**
   `question.md` declares `topic.always_sets: ["area"]` and `parent: "[[root]]"`. `src/native/records/schema.rs` strictly refuses any `topic` choice without `rules.set.area`, and `src/native/records/area.rs` refuses inbox areas (`record_area_inbox_forbidden`). Any inline topic creator MUST supply `rules.set.area` (and an explicit `description` or `null` per `decisions:album-choices-carry-descriptions`).
6. **`bob task archive` silently breaks frontmatter links.**
   Per `docs/task-archive.md`, `bob task archive` rewrites body wikilinks vault-wide when moving closed tasks to `done/` after 7 days, but **never rewrites YAML frontmatter** except for bound `agents/` notes. Storing the record's backlink in YAML `task:` without adding the same `O(1)` archive/move/restore repair would break every Question Record's backlink one week after closing.
7. **`bob agents accept` and `sase-core` close enforcement have hidden boundaries.**
   - **Hidden close surface:** When an agent answers a `#QUESTION #agent` task, Bryan will naturally click **Accept & close** on the Obsidian Agent Card (`bob agents accept` in `src/native/agents/accept.rs`). If `accept` completes the task directly without a question-close guard, it silently bypasses Requirement 2.
   - **Layering boundary:** `sase bead close` runs in Rust inside `sase-core`, which knows nothing about `bob-cli` or `~/bob`. Enforcing Requirement 3 by shelling out to `bob` from `sase-core` would violate repo boundaries and break on remote/sandboxed agents. Storing the agent's answer on the `bob` bead via `sase bob answer` and gating `done` closes with a generic `close_required_fields` check in `sase-core` enforces the rule cleanly everywhere.

### 2.3 Summary of Proposed Requirement Adjustments

| # | Original Brief Requirement | Proposed Adjustment | Justification |
| --- | --- | --- | --- |
| **A1** | "When a question task is closed... a new record note should be automatically added" | Scope record creation & prompting to **Complete (`[x]`)** only; **Cancel (`[-]`)** and merge-retirement closes remain unprompted and create no record. | Cancelled/duplicate questions have no answer worth archiving; matches Mail Close merge exemptions. |
| **A2** | "require that the user provide an answer and select/create a topic when closing" | Make **Save to Questions** (requiring Answer + Topic) the primary action, and add a deliberate secondary **"Close without saving to Questions"** action (never bare `Enter`). | Prevents throwaway lookups from polluting `question/` while keeping the default path fast and deliberate (same philosophy as Took Card's `0`). |
| **A3** | "a new record note should be automatically added" | If the task already links `question/<stem>.md` (reopen/re-close or pre-created record), default the Close Card to **Update existing record** instead of creating a duplicate. | Prevents `record_exists` errors or duplicate notes on reopen/re-close; supports pre-created unanswered records like `question/legends.md`. |
| **A4** | (Implicit: record fields from task + answer + topic) | Expose an auto-suggested, editable short **Record Title** (derived from non-random `^block-id` or trimmed `ask`) distinct from `ask`, plus auto-derived **Area** when creating a new topic (prompted only if task resides in an inbox). | Matches `question/legends.md` (`title` vs `ask`), avoids 80-char filenames and duplicate index rows, and satisfies `always_sets: [area]` + `record_area_inbox_forbidden`. |
| **A5** | "(from Obsidian or the capture panel)" | Also guard **Obsidian Agent Card `Accept & close` (`bob agents accept`)**, **Obsidian checkbox clicks**, and **Capture Pomodoro `x` closes** through the same `bob` question-close contract. | Prevents the most common agent-review and timed-session close paths from bypassing record creation. |
| **A6** | "Agents should be required to answer question tasks before they close corresponding bob task beads" | Enforce on `resolution == done` closes only (allowing `canceled`/`superseded`/`declined` when a question is unanswerable), via bead-local `close_required_fields` + `sase bob answer` (with `sase-bob` harvest materializing answers on remote hosts). | Avoids forcing agents to fabricate fake answers on unanswerable tasks, keeps `sase-core` Bob-agnostic, and works across multi-machine setups. |

---

## 3. Ground-Truth Findings From the Vault & Codebases

### 3.1 Live Vault State (`question.md`, `question/legends.md`, `~/.config/bob/config.yml`)

- **`question.md`** (`bob props show question.md`):
  - Root Album (`parent: "[[root]]"`, `type: "[[album]]"`, `emoji: ❓`, `walk_by: topic`, `index_facets: ["ask", "answer"]`).
  - `record.dated_notes: true`, `record.noun: question`, `record.label: Question`.
  - Declared fields:
    - `topic` (`choices`, required, `always_sets: ["area"]`; currently 1 choice: `paperclip` → `📎 Paperclip`, `rules.set.area: "[[dev]]"`).
    - `area` (`values: area`, required).
    - `ask` (`text`, required) — *"The exact question to answer or revisit, phrased as a clear standalone question."*
    - `answer` (`text`, optional) — *"The current best answer in brief; leave empty until the question is resolved."*
  - Notably **does not yet declare a `task` link field**. Adding `task` (`values: link`, optional) is additive, passes `FieldKind::Link` validation (`normalize_link` in `src/native/records/schema.rs` accepts `"[[bob#^q-legends]]"`), keeps `question/legends.md` valid, and leaves `index_facets` untouched.
- **Configured `types:`** (`~/.config/bob/config.yml`):
  - Currently 9 configured types: `BUILD` (yellow), `CHORE` (magenta, accel `c`), `CLEAN` (orange, accel `l`, trial until ~2027-01-08), `FIX` (red), `MEET` (blue), `PLAN` (`auto`/exempt muted), `READ` (green), `TEST` (aqua), `WRITE` (violet).
  - **Zero types start with `Q`**, so adding `QUESTION` makes `#q` expand to `#question` on the first keystroke in Bob Mac Capture (`decisions:capture-expands-unique-type-prefixes`).
  - All 8 palette slots are taken; Bryan's own config comment notes *"so the next colored type shares a hue."*
- **Agent signing** (`~/.config/bob/config.yml` + `src/native/agent_signature.rs` + `src/native/note_stamp.rs`):
  - `agent.name_env: [SASE_AGENT_NAME, AI_AGENT]` is already configured, producing host-qualified signatures like `*2026-12-22 19:20 · 🤖 athena.bob-cli-9a* — …`.

### 3.2 Codebase Touchpoints Verified Across All 5 Repos

| Repository | Verified Existing Mechanisms to Reuse / Extend |
| --- | --- |
| **`bob-cli`** | `src/native/task_anatomy.rs` & `task_children.rs` & `task_block_layout.rs` (7 zones, closed roles, `bob task tidy`); `src/native/task_theme.rs` & `pomodoro_themes/` (`plan.reading_type` precedent); `src/native/capture/mail_close.rs` (post-plan close-guard diff + `--mail-close` digest refusal pattern); `src/native/records/{plan,render,schema}.rs` & `albums/update` (`choice.add` with `rules.set`); `src/native/agents/{accept,actor,requests/parts}.rs` (schema 3 `flags`, `accept` refusal guards, human-only actor check); `src/native/collect_done/link_repair.rs` (bound agent-note frontmatter `task:` repair). |
| **`bob-plugins`** | `task-status-cycler/src/{160-plugin-completion,164-plugin-completion-took,187-mail-close-guard}.js` (Ctrl+Enter close chain, Mail Close → Took → Tasks write → Successor Picker → `]s` walk); `bob-ledger-tools/src/{264-plugin-task-anatomy-model,264-plugin-task-anatomy-marks,271l-plugin-agent-card,242i-plugin-record-sheet-model}.js` (Task Anatomy JS twin, Agent Card `Accept & close`, Record Card `=` editor). |
| **`bob-mac-capture`** | `CapturePanelModel.swift` submit pipeline (`moveChoice` → `mailClose` → `took` → `pullIn` → `inboxRoute`); `CaptureMailCloseCardView.swift` & `CaptureTookCardView.swift` (in-panel card design & keyboard contracts); `BlockIDRules.swift` (thin-client rule). |
| **`sase-bob`** | `src/bob_sase/task_types.py` (`bob` bead spec & `close` policy); `src/bob_sase/draft.py` & `prompt.py` (worker contract & `#bob` prompt rendering); `src/bob_sase/mirror.py` (task mirror + `leaks_links` privacy check); `src/bob_sase/enforcement.py` & `harvest.py` (capability detection + terminal state verification); `src/bob_sase/cli.py` (`sase bob …` command group); `src/bob_sase/bob_client.py` (typed `bob` CLI wrapper). |
| **`sase` / `sase-core`** | `src/sase/task_types/fields.py` (`close_requires_return_for_slug`, `close_on_delegated_child_for_slug`); `src/sase/bead/_project_mutations_lifecycle.py` & `src/sase/core/_bead_mutation_lifecycle.py` (`bead_close` Rust binding); `src/sase/workflows/commit/bead_hooks.py` (`bead_close_facts` used by `/sase_final`). |

---

## 4. Detailed Design: Intuitive, Reliable, and Beautiful

### 4.1 Identity & Configuration: Why `[type:: QUESTION]` Wins

| Criterion | **Recommended:** Configured Task Type (`[type:: QUESTION]`, `#q`) | Alternative: Structural Tag (`#question`, like `#ref`) |
| --- | --- | --- |
| Capture ergonomics | `#q How does X work? @dev` — **2 keystrokes**, instant unique-prefix expansion, matches `#QUESTION` verbatim. | Conflicts with free `#` = type (`decisions:capture-sigils-say-where-what-how`); would need `%o:question` (disallowed for Bob-owned tags) or a new sigil. |
| Pomodoro & Stats | Automatically places into `— QUESTION` Pomodoros; tracked in `bob stats` and `offclock_types`. | Still needs `plan.question_type: QUESTION` anyway, or falls back to `CHORE`/`BUILD`. |
| Note-level default | A project/area note with `task_type: QUESTION` (e.g. interview prep) makes every task inside it a Question Task automatically. | Must repeat `#question` on every single task line. |
| Rename safety | Guarded via `question.type` / `plan.question_type` check in `bob types rename` (exact `plan.reading_type` pattern). | Independent of `bob types rename`. |

**Definition of a Question Task:** An open or closed `#task` whose **effective Task Type** (PT13 precedence: explicit `[type:: QUESTION]` → note `task_type:` → `plan.default_type`) resolves to the configured question type (default `QUESTION`), excluding `^prj` project tasks, recurring tasks, Event Tasks, and `#gtd` `#pre`/`#post` checklist rows.

**Config surface** (optional in `~/.config/bob/config.yml`, safe on older `bob` builds):

```yaml
types:
  # ... existing types ...
  QUESTION: aqua  # or orange if CLEAN retires; shares palette slot cleanly

question:
  type: QUESTION   # default: QUESTION; `off` disables special Question Task behavior
  album: question  # default: question (root album stem)
```

- **No `type_leads` entry recommended for `QUESTION`:** unlike `FIX` ("Fix ") or `READ` ("Read "), natural questions open with varied interrogatives (*How*, *Why*, *What*, *Does*, *Should*), so `#q` expanding to `#question ` with no forced lead word feels faster and cleaner.
- **Guard on `bob types rename`:** if `OLD` matches `question.type`, refuse with `config_reference` (matching `plan.reading_type`'s existing rule in `docs/task-types.md` PT10).

---

### 4.2 The Special Answer Bullet: Anatomy, Markdown, and Visual Polish

#### Candidate Comparison

| Shape | Raw Markdown Example | Verdict |
| --- | --- | --- |
| **A. Dedicated `answer` anatomy role (Recommended)** | `- 💡 **ANSWER:** Store specs as YAML registries.`<br>`  - *2026-12-22 19:20 · 🤖 athena.bob-cli-9a* — See docs/legends.md` | **Best.** Sits directly under the question (Zone 4), separates brief `answer:` scalar from nested `## Notes` details, never scooped into `Notes`, readable without plugins, gets a distinct calm mark. |
| **B. `- **Answer**` drawer** | `- **Answer**`<br>`  - Store specs as YAML registries.` | **Rejected.** Sorted below `- **Notes**` in Zone 6; visually indistinguishable from generic drawers; cannot separate one-line brief answer from supporting details. |
| **C. Inline `[answer:: …]` field** | `- [ ] #task … [answer:: …] [type:: QUESTION]` | **Rejected.** Clutters task lines, breaks on `]`/`::`, cannot carry nested citations/details, contradicts the brief's "answer bullet" note. |

#### Canonical Markdown & Grammar

```markdown
- [/] #task How would Paperclip implement something like SASE's Legends? [[agents/2026/bob-cli-9a|🤖 bob-cli-9a]] [type:: QUESTION] ^q-legends
	- 💡 **ANSWER:** Store legend specs as declarative YAML registries evaluated at render time.
		- *2026-12-22 19:20 · 🤖 athena.bob-cli-9a* — See `paperclip/docs/legends.md` and `sase/src/sase/legends/`
		- Trade-off: requires a schema version bump on the export wire.
	- **Notes**
		- Came up during Paperclip interview prep.
	- 🛠️ **WORK LOG**
		- *2026-12-22 19:06* — 🤖 bob-cli-9a picked up
```

- **Recognition rule (`task_children.rs` + JS twin):** A depth-1 list child whose body starts with `💡 **ANSWER:**` or emoji-less `**ANSWER:**` (ASCII case-insensitive `answer:`, with at least one space and non-empty brief answer text, or empty if hand-authored in progress). Because `**ANSWER:**` has a trailing colon inside bold plus body text, it never collides with a `- **Answer**` drawer; we also reserve `ANSWER` in `capture_drawers::is_reserved_drawer_key`.
- **Single-owner invariant (like `sase-block`):** A task owns at most one direct `answer` bullet. Writing a new answer via CLI or the Close Card replaces the canonical `ANSWER:` line in place (preserving or replacing detail children explicitly) so retries never create duplicate answer lines.
- **Writer zone (`task_block_layout.rs`):** Direct children now sit in **8 zones**:
  1. Cancel Log → 2. Managed links → 3. SASE block → **4. Answer** → 5. Requirements → 6. Authored (notes, wires, subtasks) → 7. Drawers (`Notes` first) → 8. Logs.
  Placing **Answer** right above Requirements and Authored notes puts the answer immediately beneath the question—never buried under checklists or logs—and guarantees first-req scoop and `bob task tidy` **never** sweep it into `- **Notes**`.
- **Anatomy role & sub-bullets:**
  - Depth-1 line gets `role: "answer"`, `kind: null`, `owner_state: open|done|cancelled`.
  - Nested children under `answer` (depth ≥ 2) classify as ordinary `note` bullets (keeping native dots for clean detail lists; checkboxes inside them are `checklist`, never requirements).
  - Add authoritative `TA` vectors in `tests/fixtures/task_anatomy/vectors.json` (and `RL`/`RW` vectors in `tests/fixtures/task_reqs/`) copied byte-for-byte into `bob-plugins`.
- **Transfer rules:** `move`, `archive`, and `restore` carry the Answer bullet and its children byte-for-byte; `split` refuses it (`split_managed_line`); `merge` adopts one source answer into an unanswered target, coalesces identical answers, and refuses distinct conflicting answers (`merge_answer_conflict`, mirroring `merge_sase_block_conflict`).

#### Visual Design in Obsidian & Bob Mac Capture (Following `docs/task-anatomy.md`)

- **Glyph:** One monochrome `16×16` stroke lightbulb in Bob's shared stroke family (`fill="none"`, `stroke="black"`, `stroke-width="1.75"`, round caps and joins) rendered in the `0.95em` marker slot:
  - Proposed path: `M5.6 10.2a4.2 4.2 0 1 1 4.8 0c-.6.5-.9 1.1-.9 1.8H6.5c0-.7-.3-1.3-.9-1.8Z M6.4 13.8h3.2`
- **One identity per row:** On non-caret lines, hide the inline `💡 ` emoji at rest once the slot glyph shows it. Reveal exact Markdown (`- 💡 **ANSWER:** …`) on the caret line, in Source mode, and when `Toggle task anatomy marks` is off.
- **Actionable visual hierarchy:** Unlike muted archive logs, the Answer is the **payoff** of a Question Task:
  - Render `**ANSWER:**` at rest as a crisp, compact inline pill/eyebrow (`ANSWER`, `0.74em`, weight `600`, tracked `0.05em`, soft emerald tint matching Bob's PT6 `green` pill at 14% light / 22% dark, subtle `4px` radius, no loud border).
  - Keep the answer prose in **full primary text ink** (`--text-normal`), never muted log ink.
  - When the owner task is closed (`[x]` or `[-]`), apply the standard closed-owner fade (`grayscale(1)`, opacity `0.58`) so completed blocks recede harmoniously in both live notes and `done/` archives.
- **In Bob Mac Capture (`TaskBlockView.swift`):** Render Bob-classified `answer` rows with the same lightbulb SF Symbol / stroke glyph and calm green `ANSWER` pill in capture previews and idle agenda task previews.

---

### 4.3 Bidirectional Linking & Archive Durability

```markdown
<!-- On the closed task in bob.md (and later in done/bob_done.md): -->
- [x] #task How would Paperclip implement something like SASE's Legends? [[question/legends|❓ Legends]] [[agents/2026/bob-cli-9a|🤖 bob-cli-9a]] [type:: QUESTION] [closed_at:: 2026-12-22 19:25] ✅ 2026-12-22 ^q-legends
	- 💡 **ANSWER:** Store legend specs as declarative YAML registries evaluated at render time.
		- *2026-12-22 19:20 · 🤖 athena.bob-cli-9a* — See `paperclip/docs/legends.md`
```

```markdown
---
parent: "[[question]]"
type: "[[record]]"
title: Legends
created: 2026-12-22T19:25:00-0500
topic: paperclip
area: "[[dev]]"
ask: "How would Paperclip implement something like SASE's Legends?"
answer: "Store legend specs as declarative YAML registries evaluated at render time."
task: "[[bob#^q-legends]]"
---
[[question|↑ Questions]]

## Notes

- *2026-12-22 19:20 · 🤖 athena.bob-cli-9a* — See `paperclip/docs/legends.md`
```

**Why this bidirectional shape is rock-solid:**

1. **Task → Record (`[[question/<stem>|❓ <Title>]]` on the task line):**
   - Placed directly before trailing metadata/agent links/`^id`, so it stays visible even when the task block is folded and in `done/` archives.
   - Treated like an agent link for title stripping (`src/native/agents/links.rs` and `014a-agent-links-twin.js`) so `❓ Legends` never pollutes related-task titles or block-ID minting.
   - Styled in Obsidian (`bob-ledger-tools`) as a quiet, clickable pill chip (`❓ Legends`) matching the visual restraint of agent chips.
2. **Record → Task (`task: "[[<note>#^<id>]]"` in frontmatter):**
   - Declared in `question.md` as an optional `values: link` field (`label: Task`, `description: "The Bob task that originated this question, if any."`).
   - Renders cleanly inside the Obsidian **Record Card** (`242i-plugin-record-sheet-model.js`) as a clickable link row and on **Album Track** meta lines (`question/tracks/topic/<topic>.md`).
   - Optional so manually captured `@question/` records stay 100% valid with zero warnings.
   - Closing mints a stable `^block-id` on the task if absent (same helper as `bob agents bind`) before writing `task:`.
3. **Surviving `bob task archive`, `bob task move`, and `bob task restore` (`O(1)` link repair):**
   - Extend `src/native/collect_done/link_repair.rs`, `src/native/task_move/`, and `bob task restore` with the exact same `O(1)` frontmatter exception already shipped for bound agent notes (`docs/task-archive.md#link-repair`): whenever a moved/archived/restored task line carries `[[<question_album>/<stem>|…]]`, update that record's `task:` frontmatter scalar to `"[[<new-path>#^<final-id>]]"` (including any archive collision suffix like `^q-legends-1`) in the same guarded transaction. A missing or broken record note emits a warning, never blocks archiving.
4. **Reopen & Re-close semantics:**
   - Reopening a closed Question Task (`[x]` → `[ ]`) **never deletes** `question/<stem>.md` (records are durable knowledge). The `[[question/<stem>|❓ <Title>]]` link stays on the task line.
   - Re-completing that task detects the existing link and switches the Question Close Card into **Update mode** (`Update question/legends.md`, pre-filling its current `topic` and `title` and updating `answer:` + any new answer sub-bullets).

---

### 4.4 End-to-End Lifecycle & Close-Time UX

#### Lifecycle Architecture

```mermaid
---
title: "How does a #QUESTION task reach the Questions album?"
accTitle: "Question task lifecycle across Bob and SASE"
accDescr: "A captured QUESTION task is answered either by a human or by a gated SASE agent via sase bob answer, then closed through the Question Close Card into one atomic bob write that creates and links a question record."
config:
  layout: dagre
  flowchart:
    rankSpacing: 28
    nodeSpacing: 24
    wrappingWidth: 260
---
flowchart TD
  CAP["`**Capture task**<br/>#q sets [type:: QUESTION]`"]
  MODE{{"`**Delegated (#agent)?**`"}}
  BEAD["`**Draft bob bead**<br/>Stamps close-required answer`"]
  ANS["`**sase bob answer**<br/>Writes bead + ANSWER bullet`"]
  GATE{{"`**Answer recorded?**`"}}
  REV["`**Agent in review**<br/>ANSWER bullet ready`"]
  HUM["`**Human investigates**<br/>Optional ANSWER bullet`"]
  CARD["`**Question Close Card**<br/>Obsidian, Mac Capture, Agent Card`"]
  REC["`**Atomic bob write**<br/>Topic, question/stem.md, links, done`"]

  CAP --> MODE
  MODE -->|Yes| BEAD
  MODE -->|No| HUM
  BEAD --> GATE
  GATE -->|"Missing: close refused"| ANS
  ANS --> GATE
  GATE -->|"Recorded: close allowed"| REV
  REV -->|"Ctrl+Enter or Accept"| CARD
  HUM -->|"Ctrl+Enter or ! / x"| CARD
  CARD ==>|"Confirm (any path)"| REC

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class CAP,BEAD,ANS,REV,HUM,CARD focus
  class MODE,GATE decision
  class REC outcome
```

*Caption (Figure 1): Both human-answered and `#agent`-delegated `#QUESTION` tasks converge on the Question Close Card, which commits the topic update, `question/<stem>.md`, bidirectional links, and task completion in one atomic `bob` write.*

#### Close-Time Gate Sequencing

```mermaid
---
title: "In what order do close-time gates run on a Question Task?"
accTitle: "Question task close gate sequence"
accDescr: "Canceling bypasses the Question Close Card; completing runs Mail Close if Gmail-bound, then Question Close Card, then Took Card if planned, before committing atomically and running successors and review walk."
config:
  layout: dagre
  flowchart:
    rankSpacing: 28
    nodeSpacing: 26
    wrappingWidth: 240
---
flowchart TD
  VERB{{"`**Complete or Cancel?**`"}}
  CANCEL["`**Standard cancel**<br/>No record created`"]
  MAIL{{"`**Also Gmail Task?**`"}}
  MAILC["`**Mail Close Card**<br/>y confirms; else abort`"]
  QCARD["`**Question Close Card**<br/>Answer, Topic (+Area if new), Title`"]
  TOOK{{"`**Planned untimed?**`"}}
  TOOKC["`**Took Card**<br/>Pick minutes or 0`"]
  COMMIT["`**Atomic bob write**<br/>Done, record, links, successors, ]s`"]

  VERB -->|"Cancel [-]"| CANCEL
  VERB -->|"Complete [x]"| MAIL
  MAIL -->|Yes| MAILC
  MAIL -->|No| QCARD
  MAILC -->|y| QCARD
  QCARD -->|"Save record"| TOOK
  QCARD -.->|"Explicit skip"| TOOK
  TOOK -->|Yes| TOOKC
  TOOK -->|No| COMMIT
  TOOKC -->|Accept| COMMIT

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class MAILC,QCARD,TOOKC focus
  class VERB,MAIL,TOOK decision
  class CANCEL,COMMIT outcome
```

*Caption (Figure 2): Ask-first, write-last close sequencing ensures cancelling skips record creation, Gmail guards run first, Question Close Card runs before Took Card so an `Esc` never wastes a duration choice, and all vault writes happen in one atomic commit.*

#### Designing the Question Close Card (Obsidian Modal + Bob Mac Capture Panel)

```text
╭───────────────────────────────────────────────────────────────────╮
│  ❓  Save to Questions                               bob.md · dev │
│      "How would Paperclip implement something like SASE's Legends?"│
│                                                                   │
│  Answer *                                        (from 🤖 bob-9a) │
│  ┌─────────────────────────────────────────────────────────────┐  │
│  │ Store legend specs as declarative YAML registries evaluated │  │
│  │ at render time.                                             │  │
│  └─────────────────────────────────────────────────────────────┘  │
│                                                                   │
│  Topic *                                                          │
│  ┌─────────────────────────────────────────────────────────────┐  │
│  │ 🔍 paperclip                                                │  │
│  ├─────────────────────────────────────────────────────────────┤  │
│  │ ▸ 📎 Paperclip          dev · 1 question              [↵]   │  │
│  │   + Create topic "Paperclip"  → area: dev                   │  │
│  └─────────────────────────────────────────────────────────────┘  │
│                                                                   │
│  Record title   [ Legends                  ]   question/legends.md│
│  [ ] Include 1 task note   (2 answer details included)            │
│                                                                   │
│  [Skip record ⌥↵]                      [Cancel]  [Save & Close ⌘↵]│
│  ↵ picks topic · ⌘↵ saves · ⌥↵ closes without record · esc keeps  │
╰───────────────────────────────────────────────────────────────────╯
```

**Why this card feels effortless and beautiful:**

- **Zero wasted keystrokes (smart focus):**
  - If an `- 💡 **ANSWER:**` bullet already exists (e.g., written by a SASE agent or drafted earlier by Bryan), Answer is pre-filled and tagged `(from 🤖 <agent>)` when signed, and **focus opens directly in the Topic combobox**. Selecting a topic with `Enter` immediately focuses or enables one-key `⌘↵` / `⌃↵` commit—closing an agent-answered question in **2–3 keystrokes**.
  - If no Answer bullet exists yet, focus opens in **Answer**, and `Tab` jumps straight to **Topic**.
- **Area-aware Topic ranking:** Bob knows the task's root area (`bob.md` → `dev`). Topics whose `rules.set.area` matches the task's area sort first, ahead of other areas, then by record count / recency.
- **Inline "+ Create topic" without nested modals:** Typing a non-matching topic name shows `+ Create topic "<Name>"` at the bottom of the dropdown. Selecting it expands a compact 3-field inline drawer inside the same card:
  - **Emoji** (optional, e.g. `🦀`) + **Label** (pre-filled from typed query)
  - **Area** (pre-selected from the task's root area `[[dev]]`; automatically focused with a fuzzy non-inbox area picker ONLY when the task resides in an inbox note like `mac_inbox.md`, preventing `record_area_inbox_forbidden`)
  - **Description** (optional one-liner; serialized as `null` when blank to honor `decisions:album-choices-carry-descriptions`)
- **Concise Record Title without blocking fast closes:** Auto-suggested by: (1) humanizing a non-random human `^block-id` (e.g., `^q-legends` → `Legends`, stripping a leading `q-` prefix if present and ignoring `^z-YYMMDD-xx` auto IDs), else (2) trimming leading filler/trailing `?` from `ask` (capped cleanly at ~60 chars). Shows the live `question/<stem>.md` badge beside it (highlighting collisions immediately if another record already claims that stem).
- **Detail & Notes policy:** Nested bullets under `- 💡 **ANSWER:**` are **always** copied into the new record's `## Notes` (preserving dated/agent-signed leads!). Separate task notes (`- **Notes**` / loose notes) stay opt-in via a single `[ ] Include N task note(s)` checkbox (default off, so GTD scratchpad notes like *"ask Dave tomorrow"* don't leak into the clean Q&A archive unless Bryan wants them).
- **Keyboard & accessibility parity:** Follows `decisions:q-and-ctrl-bracket-mirror-esc` (`Esc` and `Ctrl+[` always cancel; `q` cancels when focus is outside text inputs, types normally inside text controls), `role="dialog"`, `aria-modal="true"`, theme variables only (legible in light and dark), and `0` writes on cancel.
- **Multi-question batch close (e.g. `x` closing 2 Question Tasks at once):** For 1 task (99% of cases), renders the single card above. For `N > 1` tasks in one capture batch, shows a compact `Question 1 of N` stepper bar at the top; committing all `N` submits one atomic `bob capture` transaction.
- **Surface parity:**
  - **Obsidian `Ctrl+Enter` & checkbox click (`task-status-cycler`):** Saves active view (guarding divergent views like `164-plugin-completion-took.js`), calls `bob question prepare` → opens Question Close Card → if Took-eligible, opens Took Card → runs ONE atomic `bob question close` (with `-T` if answered) → runs Successor Offer Picker → advances `]s` review walk once with a single calm toast (`❓ Saved to Questions · 📎 Paperclip → Legends`). Mobile Obsidian (no `bob` binary) stays exempt with a calm notice, mirroring Took Card v1.
  - **Obsidian Agent Card (`bob-ledger-tools`, `271l-plugin-agent-card.js`):** Clicking **Accept & close** on a Question Task opens the same Question Close Card (pre-filled with the agent's Answer Bullet) and executes `bob agents accept -a <stem> --question-close -` in one atomic vault-lock transaction.
  - **Bob Mac Capture (`CapturePanelModel.swift`):** Thin client (`decisions:mac-capture-is-a-thin-client`). `bob capture --dry-run -f json` lazily appends top-level `question_close` ONLY when a draft closes ≥ 1 open Question Task (zero latency cost on non-question keystrokes!). On Return, Mac Capture opens a native SwiftUI `CaptureQuestionCloseCardView` matching `CaptureTookCardView`, then re-dispatches ONE `bob capture --question-close -` (alongside `-T` / `-p` if applicable).

---

### 4.5 CLI Contracts & Atomic Vault Writes (`bob-cli`)

Following `sase/memory/cli_rules.md` (alphabetical options, every public long option gets a short alias, never nest under `bob capture`, `bob task <verb>` reserved for vault-wide rewrites):

#### 1. New `bob question` noun (in `Tasks and projects` section of `bob --help`)

| Command | Purpose & Flags |
| --- | --- |
| `bob question answer <LOCATOR> <ANSWER>` | Writes/updates the `- 💡 **ANSWER:**` bullet on an open Question Task (used by both humans and `sase bob answer`). Flags: `-b/--bob-dir`, `-d/--detail <TEXT>` (repeatable; nested bullets under Answer), `-D/--detail-file <PATH\|->`, `-e/--expect <DIGEST>`, `-f/--format human\|json`, `-R/--replace-details` (replace vs append details; default replace on explicit `-d`, keep if omitted), `-n/--dry-run`. Signs nested provenance automatically via `agent_signature` when invoked by an agent; passes agent text through the **inert boundary**; protects `sase` blocks; never closes the task. |
| `bob question prepare <LOCATOR>` | Read-only JSON/human inspection for Obsidian & clients: returns the exact `question_close` payload (`album_fingerprint`, `topics[]`, `areas[]`, `ask`, `suggested_title`, `suggested_stem`, `existing_answer`, `existing_answer_details`, `existing_record`, `default_area`, `is_inbox`, `task_note_count`). |
| `bob question close <LOCATOR>` | Atomic vault-lock close for a single Question Task (used by Obsidian `Ctrl+Enter` and CLI). Accepts `--payload <FILE\|->` (or individual flags `-a/--answer`, `-t/--topic`, `-T/--took`, `-i/--title`, `-S/--skip-record`, `-N/--include-notes`, `-C/--mail-close`). Performs topic `choice.add` (when `new_topic` supplied) → record create/update + index rebuild → block-id mint + Answer bullet sync + `[[question/<stem>\|❓ <Title>]]` link + task complete + optional `-T` Took settlement in **one** guarded transaction with full preimage checks and rollback. |

#### 2. Additive extensions to existing `bob` commands

- **`bob capture`:**
  - Dry-run JSON (`-f json`) emits optional top-level `question_close` whenever any staged open→closed transition completes a Question Task (exempting cancels, merge retirements, and tasks created+closed in the same draft—exact `mail_close.rs` filter).
  - Real run without `-Q/--question-close <FILE\|->` refuses with exit `1`, code `question_close_confirmation_required` (or `question_close_confirmation_mismatch` if digest drifted), writing zero bytes and printing a human-readable summary + `question_close` JSON payload.
  - Real run with `-Q/--question-close <FILE\|->` validates digest + album fingerprint, then executes topic creation, record creation/update, bidirectional linking, Answer bullet sync, and task completion in the capture batch's single atomic commit.
- **`bob agents accept`:**
  - Refuses completing an open Question Task with `question_close_confirmation_required` unless `-Q/--question-close <FILE\|->` is passed (same guard pattern as `mail_close_confirmation_required` in `src/native/agents/accept.rs`).
- **`bob agents requests` (additive inside `schema_version: 3`):**
  - Adds `flags.question: bool`, `effective_type: string | null`, and `snapshot.answer: { text: string, details: [{ stamp, signer, text }] } | null`. Older `sase-bob` ignores unknown fields cleanly.

---

### 4.6 Agent Answering & Bead-Close Enforcement (`sase-bob` + `sase` / `sase-core`)

#### Comparing Enforcement Architectures

| Approach | How It Works | Verdict |
| --- | --- | --- |
| **1. `sase bead close` shells out to `bob` to inspect the vault** | `sase-core` invokes `bob` on close. | **Rejected.** Couples `sase-core` to `bob-cli` and `~/bob`, breaks on remote/sandboxed agents without vault access, and races with `vault-sync`. |
| **2. Prompt instruction + post-hoc `sase-bob` harvest check only** | No pre-close gate; harvest marks `failed` after bead already closed. | **Insufficient.** Fails Requirement 3 ("required to answer **before** they close"); agent finishes and exits before discovering it forgot. |
| **3. Unified `sase bob answer` + generic `close_required_fields` in `sase-core` + harvest fallback (Recommended)** | `sase bob answer` writes both the bead's `question_answer` field and (when on a vault host) the Bob task's Answer Bullet immediately; `sase-core` blocks `done` closes while `close_required_fields` are unset; harvest materializes remote answers into the vault before `review`. | **Best.** Airtight pre-close enforcement, zero Bob coupling in `sase-core`, immediate vault visibility on vault hosts, seamless remote-agent support, works for `#research_swarm` and `#bob(...)` binds. |

#### Exact Agent Ergonomics (`sase bob answer`)

```bash
# Inside a dispatched `bob` bead session (auto-resolves assigned bead + locator, or pass explicit ID):
sase bob answer bob-cli-9a \
  "Store legend specs as declarative YAML registries evaluated at render time." \
  -d "See paperclip/docs/legends.md and sase/src/sase/legends/" \
  -d "Trade-off: requires a schema version bump on the export wire."

# Works with @file for multi-line details or long answers, and with a Bob locator for #bob(...) manual binds:
sase bob answer bob:q-legends "Short answer..." -D @/path/to/details.txt
```

**What `sase bob answer` does step by step:**
1. Resolves target: accepts a `bob` bead ID (defaulting to the current agent's assigned `bob` bead if omitted) or a Bob task locator (for `#bob(...)` manual binds without a bead).
2. Validates inputs: non-empty single-line brief answer (recommended soft cap ~280 chars so it stays crisp in YAML `answer:` and `index_facets`), optional detail bullets; runs `leaks_links` privacy hygiene if the bead store is public (`🌐`).
3. **When targeting a `bob` bead:** writes `question_answer` (and `question_answer_details`, if supplied) to the open bead via `sase`'s locked mutation layer (idempotent: rerunning replaces the answer cleanly while the bead is open; immutable once closed).
4. **When `bob` + vault are accessible on this host (and the task is locally writable):** immediately runs `bob question answer <locator> "<answer>" [-d ...]` so the `- 💡 **ANSWER:**` bullet appears in Obsidian right away—signed automatically with `SASE_AGENT_NAME`. If `bob` or the vault is absent (remote/sandbox host), records `vault_write: "deferred_to_harvest"` and exits `0`—then `sase-bob` harvest materializes the Answer Bullet on the owning writer host before moving the Agent Note to `review`.

#### Minimal, Bob-Agnostic `sase` / `sase-core` Extension

- Extend `TaskTypeSpecWire` (`sase/src/sase/task_types/`) with two small generic capabilities:
  1. Field attribute `writable_until_close: true` (allows `sase bead update` / `sase_api.set_task_type_fields` to set or update that field on an open/in-progress bead; frozen once closed).
  2. Per-bead stamp `close_required_fields: list[str]` (stamped at create time just like `close_requires_return` and `close_on_delegated_child`), checked inside `sase-core`'s `bead_close` and `sase/src/sase/workflows/commit/bead_hooks.py` (`bead_close_facts`) **only when `resolution == done`**.
- When `sase bead close <bead>` (or `/sase_final` with `bead_action: "close"`) runs with `resolution == done` and `question_answer` is missing, `sase-core` refuses with `close_requires_field` and prints the field's teaching hint (`"Run sase bob answer <id> '<brief answer>' before closing this question task bead."`).
- If the agent genuinely cannot answer the question, it can close with `outcome: declined` (`sase bead return -o declined …`) or `-R canceled` without fabricating a bogus answer.
- **Capability detection in `sase-bob`:** Following `detect_enforcement_support()` in `enforcement.py`, `sase-bob` feature-detects `close_required_fields` in the installed `sase`; on older `sase` builds, it still injects the prompt instructions and enforces via harvest (`review_thin` / `failed · question unanswered`).
- **`#research_swarm` synergy:** On a Question Task carrying `#research_swarm`, `draft.py` tells the bead owner (`.final`, `.linker`, or `.plan`) to distill the canonical research report into `sase bob answer <bead> "<concise answer>" -d "Full report: research:<YYYYMM>/<name>/<name>.md"` before recording `sase bead return` and closing. Because `sase bead close` enforces `question_answer`, no research swarm can close a Question Task bead without leaving Bryan a crisp Answer Bullet!
- **Redo synergy:** `mirror.py` includes any existing `snapshot.answer` in the `bob_task` mirror so a Redo agent sees the previous answer alongside Bryan's `Feedback` section.

---

### 4.7 Draft Glossary Entry (Requirement 1) & Decision Record

Proposed content for `sase/memory/glossary/question-task.md` (created via `/sase_memory_write` during implementation):

```markdown
---
title: Question Task
aliases: [question task, "#QUESTION"]
summary: A `#task` whose effective [[task-type]] is `QUESTION`, supporting a dedicated Answer Bullet and closing into a bidirectionally linked `question/` [[record-note]].
---

A `#task` whose effective [[task-type]] resolves to `QUESTION` (configurable via
`question.type`, default `QUESTION`), excluding `^prj` [[project-task]]s, recurring
tasks, [[event-task]]s, and `#gtd` checklist rows. In [[capture]], `#q` expands
directly to `#question` and sets `[type:: QUESTION]`, placing planned sessions under
`— QUESTION` [[pomodoro]]s.

A Question Task owns at most one direct **Answer Bullet** (`- 💡 **ANSWER:** <brief>`
in Zone 4 of the task block, above requirements and [[note-bullet]]s, with optional
nested detail bullets beneath it). In Obsidian and Bob Mac Capture it wears a
monochrome lightbulb glyph and a subtle `ANSWER` badge; raw Markdown stays plain and
honest. Humans and agents write or update it through `bob question answer` (or
`sase bob answer`, which also satisfies the pre-close `question_answer` requirement on
dispatched `bob` task beads).

Completing (`[x]`) a Question Task from Obsidian (`Ctrl+Enter`, checkbox click, or the
Agent Card's Accept & close) or the [[capture-panel]] (`!note:id` or `x`) opens the
Question Close Card, pre-filled with any existing Answer Bullet, to confirm the answer,
pick or create a `topic` (honoring the `question` [[root-album]]'s `always_sets: [area]`
rule), and atomically create or update a `question/<stem>.md` [[record-note]]. The
closed task line links `[[question/<stem>|❓ <Title>]]` and the record's frontmatter
`task:` links `[[<note>#^<id>]]`, kept intact across `bob task archive`, `move`, and
`restore`. Cancelling (`[-]`) skips record creation, and an explicit secondary action
allows completing ephemeral questions without adding a record.
```

Also record one accepted decision strand (`decisions:question-tasks-close-into-question-records`) locking the identity rule (`[type:: QUESTION]`), Zone 4 Answer Bullet role, Complete-only + skip-hatch policy, `O(1)` archive link repair, and `sase bob answer` + `close_required_fields` enforcement.

---

## 5. Recommended Solution & Phased Implementation Roadmap

### Recommended Solution Summary

Adopt **`[type:: QUESTION]`** as the Question Task identity, add a registered **Zone 4 `answer` role** (`- 💡 **ANSWER:** …`) to Bob's task anatomy, bridge **Complete (`[x]`)** across Obsidian (`Ctrl+Enter`, checkbox click, Agent Card `Accept & close`) and Bob Mac Capture (`!note:id`, `x`) through one **Question Close Card** backed by one atomic `bob` write into `question/<stem>.md` with bidirectional links repaired across `archive`/`move`/`restore`, and ship **`sase bob answer`** gated by generic **`close_required_fields`** in `sase-core` so no agent can close a Question Task `bob` bead `done` without answering it.

### Phased Rollout Order (Respecting Release Train & Cross-Repo Contracts)

| Phase | Repo(s) | Deliverables | Key Verification |
| --- | --- | --- | --- |
| **1. Core Model, Anatomy & Writers** | `bob-cli` | `question:` config + `bob types rename` guard; `TaskChildKind::Answer` / `AnatomyRole::Answer` in Zone 4 + shared `TA`/`RL`/`RW` vectors; `bob question answer\|prepare\|close`; `bob capture` `question_close` dry-run/refusal + `-Q`; `bob agents accept -Q` guard; additive `bob agents requests` `flags.question`, `effective_type`, `snapshot.answer`; `O(1)` frontmatter `task:` repair in `collect_done`, `task_move`, `task_restore`; `tidy`/`split`/`merge` support; `glossary:question-task` + decision record. | Rust unit/integration/CLI tests; `just check`; ships via daily train (`decisions:bob-cli-releases-ride-a-daily-train`). |
| **2. Vault Setup** | Bob vault & `~/.config/bob/config.yml` (human/chezmoi) | Add `QUESTION: <hue>` under `types:` in `config.yml`; add optional `task` (`values: link`) field to `question.md` via `bob albums update question`. | `bob albums check`, `bob records check`, `bob types`. |
| **3. Bead Close Gate** | `sase-core`, `sase` | Generic `writable_until_close` task-type fields + `close_required_fields` checked on `resolution == done` in `bead_close` and `bead_close_facts` (`/sase_final`); bump `sase-core-revision.txt` pin. | `sase-core` Rust tests + `sase` pytest suite. |
| **4. Agent Loop & CLI** | `sase-bob` | `sase bob answer` command + skill/prompt instructions (direct, plan, `#research_swarm`, `#bob(...)`); `question_task` / `question_answer` / `question_answer_details` fields on `bob` bead spec + `close_required_fields` opt-in; redo answer mirroring in `mirror.py`; cross-machine answer materialization in `harvest.py`. | `sase-bob` `just check` + fake-bob & real-sase E2E tests. |
| **5. Obsidian UX** | `bob-plugins` | Sync `TA` vectors; lightbulb glyph + `ANSWER` badge in `bob-ledger-tools`; clickable `❓ Title` chip + title stripping; Question Close Card modal wired into `task-status-cycler` (`Ctrl+Enter` / checkbox click, sequenced Mail → Question → Took → Successor → `]s` walk) and `bob-ledger-tools` Agent Card (`Accept & close`). | `npm run validate`, `npm test`, look-e2e glyph/contrast assertions, `bob plugins sync`. |
| **6. Mac Capture UX** | `bob-mac-capture` | Decode additive `question_close` payload; native SwiftUI `CaptureQuestionCloseCardView` (Answer pre-fill, area-ranked Topic picker, inline `+ Create topic` with Area auto-fill/inbox prompt, Title + stem preview, Skip-record hatch); re-dispatch via `--question-close -`; render `answer` rows in `TaskBlockView`; bench capture latency. | `just portable-check`, `Scripts/macos-ci-check`, latency bench before/after (`decisions:capture-keystrokes-have-latency-budgets`), `Scripts/macos-ci-check --landed`. |

### Four Quick Decisions for Bryan Before Planning

1. **Palette hue for `QUESTION` in `config.yml`:** Share an existing slot now (e.g., `aqua` or `blue` or `violet`), or wait/reuse `orange` if `CLEAN` retires after ~2027-01-08? (Recommended: share `aqua` or `violet` now—trivial to re-color later via `config.yml`.)
2. **Escape hatch on Complete (`[x]`):** Confirm **A2**—primary action saves to `question/`, with a deliberate secondary `⌥↵` "Close without saving to Questions" option for ephemeral lookups (vs. strictly forbidding completion without a record).
3. **Copying task notes into the new record:** Confirm **Answer sub-bullets always copied; separate task `- **Notes**` opt-in via a `[ ] Include N task notes` checkbox (default off)** vs. default on.
4. **CLI verb shape in `bob-cli`:** Confirm `bob question answer|prepare|close` (clean grouped noun matching `bob snooze`, `bob records`, `bob agents`) + `sase bob answer` for agents.
