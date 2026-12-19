# Flagged Bank Row Groups: Design Research & Architectural Critique

> **Task:** `^flagged-bank-row-groups` in `~/bob/bob.md`
> **Scope:** `bob-cli` (`src/native/bank/`, `src/native/collect_done/`, `docs/bank.md`) and `bob-plugins` (`bob-ledger-tools`, `bob-navigation-hotkeys`, `task-status-cycler`)
> **Date:** 2026-12-19

---

## 1. Executive Summary & Verdict

**Is this a good idea?** **Yes — unequivocally.** Real vault history proves the exact gap Bryan is trying to close:

- Across all of `~/bob/bank/2026-11.md` and `~/bob/bank/2026-12.md`, **bare `⚑` / `!!` has been used zero times**, even though `bank.md` documents it, `bob bank` parses it, `bob bank check` reports `bank_flagged`, and Live Preview paints a `⚑` chip. Bare `⚑` is currently a **dead-end ornament**: it leaves no trace in the `]s` morning GTD review or `dash.md`.
- Meanwhile, Bryan has had to improvise manual workarounds **three separate times in three weeks**:
  1. **Nov 25 (`bank/2026-11.md` → `done/kelly_done.md:10`):** Typed `— Ask Kelly?` onto 4 separate Amazon rows (`$84.24`, `$27.01`, `$41.94`, `$3.99`), then manually created `- [-] #task Ask Kelly about Amazon charges (see [[bank/2026-11]])!` in `kelly.md` — linking only the whole month file. Three days later he cancelled it (`I guess not...`).
  2. **Dec 2 (`bank/2026-12.md`):** Typed `— Ask Kelly?` onto 2 Amazon rows (`$35.80`, `$203.31`) and never created a task, leaving them buried in the statement.
  3. **Dec 16–17 (`bank/2026-12.md` → `kelly.md:26-32`):** The morning before creating `^flagged-bank-row-groups`, Bryan took a screenshot (`img/20261217_064253.png`), manually created `- [x] #task Ask Kelly about charges!` in `kelly.md`, and hand-typed three separate child lines over three minutes (`06:44`, `06:46`, `06:46`) copying dollar amounts from the statement (`$4.79`, `$24.02`, `$48.77`).

**The recommended approach:** Do **not** invent a sidecar group store, custom inline fields (`[flag::]`), or standalone tags. Instead, associate a flagged group and its task through **bidirectional Obsidian wikilinks** that match Bob's existing `[[subscriptions/<stem>|🔁]]` bank-row idiom and closed task-block anatomy:

1. **On each flagged bank row (`bank/YYYY-MM.md`):** insert `[[<home>#^<id>|⚑]]` in the canonical link/flag slot (before `— note` and before `^bank-<hex>`). The task's block ID *is* the group identity.
2. **In the destination task home (`cash.md` by default, switchable in one key to `kelly.md` or any area/project):** create a `NEW` open `#task` (no `[fresh::]` stamp, so it lands automatically in tomorrow's `]s` morning review `NEW` tier) with a `- **Flagged rows**` drawer listing each transaction as a full-context clickable link (`[[bank/2026-12#^bank-50e13897|Wed Dec 16 · $4.79 · Amazon Reta]] — Ask Kelly?`).
3. **One atomic writer (`bob bank flag`):** handles block-ID minting, canonical bank-row insertion, preimage checks, multi-file rollback, and round-trip verification in one fast, uncommitted guarded write (same tier as `bob bank ack`).
4. **Live read-time status derivation:** while the task is open, bank rows render a warm amber **`⚑ Ask Kelly…`** chip and count as active flags; the instant the task is marked `[x]` Done or `[-]` Cancelled, every linked bank row settles automatically to a quiet muted **`⚑ ✓`** / **`⚑ ✕`** audit mark with **zero writes back to `bank/YYYY-MM.md`**. Later, `bob task archive` and `Ctrl+Shift+M` already rewrite links in `bank/*.md` automatically.

---

## 2. Critique of the Original Plan & Justified Requirement Adjustments

Re-reading `^flagged-bank-row-groups` in `~/bob/bob.md`:

> - I should be able to flag one or more bank row transactions using a keymap to first mark them and then trigger the flag.
> - When the flag is triggered a new Bankroll flag task should be added and associated with the group somehow.
> - **The Goal:** Give me an easy and built-in way to flag transactions that look suspicious and put them on my radar (the new task will be flagged by my next morning GTD review at the latest) so I can talk to someone (like my wife or the bank, for example).

*(Terminology note: `"Bankroll flag task"` is almost certainly voice dictation of **"bank-row flag task"** — `bankroll` appears nowhere in the vault, `bob-cli`, or `bob-plugins`, and the preceding bullet says `"bank row transactions"`. All naming below uses "bank flag task" / "flagged bank rows".)*

The core goal is spot-on. However, implementing the two bullets literally without refinement would create six avoidable friction points and architectural traps. Below are **six justified adjustments** to the requirements:

| # | Original Assumption | Critique | Proposed Adjustment |
| --- | --- | --- | --- |
| **1** | Always mark first, then trigger flag. | Forces two separate keystrokes even for the common single-row suspicious charge (e.g., an unrecognized `$120` charge or a duplicate `$10.03` book). | **Make marking optional for 1 row.** Triggering Flag (`Alt+F` / command) flags **all staged rows if any are marked, else the visual selection if active, else the cursor row directly.** Keep `Alt+M` for composing arbitrary multi-row / cross-day / cross-month groups (plus `V` visual line selection and `N<Alt+M>` counts). |
| **2** | Editor-only marking workflow. | Bryan inspects almost all transactions inside the **Monday Category Card walk** (`]b` → `Ctrl+Enter`). Having to press `Esc`, mark the row, and re-open `Ctrl+Enter` breaks the 2-minute filing rhythm. | **Integrate `!` marking directly into the Category Card.** Pressing `!` toggles the row's staging mark and stays on the row so a category key still files and advances. At the end of the walk (or anytime via `Alt+F`), one keypress opens the Flag Card with every marked row loaded. |
| **3** | Always creates a task in one fixed money note (`cash.md`). | `bank.md` (`decisions:bank-hub-is-path-canonical-never-area`) cannot hold tasks and says money tasks live in `cash.md`. Yet **both** of Bryan's real suspicious-charge tasks (`2026-11-26` and `2026-12-17`) lived in **`kelly.md`**, not `cash.md`. | **Default destination to `cash.md`, with one-key home switching inside the Flag Card** (`Tab` cycles quick pills: `cash` + recent flag homes like `kelly` + full area/project picker). `bank.md` stays refused (`bank_holds_no_tasks`). |
| **4** | Always creates a *new* task. | On Dec 17, Bryan added three Amazon charges iteratively (`"Ask about $4.79 amazon charge too!"`). Spotting another suspicious charge two minutes or two days later shouldn't spawn duplicate "Ask Kelly" tasks. | **Support "Add to existing flag task" inside the Flag Card** whenever ≥ 1 open flag task exists. Appending adds the new row(s) to that task's `- **Flagged rows**` drawer and links those bank rows to the existing `^id` in one atomic write. |
| **5** | Static flag mark on bank rows. | Leaving bare `⚑` on rows forever creates permanent noise in `bob bank check` and the Month card (`N flagged`), unless Bryan manually cleans up `bank/YYYY-MM.md` or task-close hooks mutate bank statements. | **Derive open vs. resolved state at read time from the linked task.** Closing the task clears the active flag count and settles the row chip to a quiet `⚑ ✓` / `⚑ ✕` automatically — zero edits back to `bank/YYYY-MM.md`, full history preserved. |
| **6** | Unspecified interaction with `[ ]` / `[x]` acknowledgment. | Auto-ticking a waiting row `[ ]` → `[x]` on flag would silently acknowledge an uncategorized charge before Bryan knows what it is. | **Keep flagging strictly orthogonal to `[ ]` / `[x]`.** Flagging never changes a row's checkbox or `[cat::]` field; waiting rows stay waiting until filed or acked. |

---

## 3. Governing Decisions & Existing System Constraints

Before designing any schema or keymap, the existing Bob architecture imposes clear rules that this design must obey rather than fight:

- **`decisions:bank-hub-is-path-canonical-never-area`:** `bank.md` is an untyped hub (`parent: "[[cash]]"`) and never holds `#task` lines (`bank_holds_no_tasks`). Flag tasks live in valid task homes (`cash.md` default, or `kelly.md`, etc.).
- **`decisions:task-block-anatomy` & `decisions:drawers-keep-their-names`:** Task children belong to a closed 7-role registry (`subtask`, `req`, `drawer`, `managed link`, `wire`, `log`, `note`) arranged in six writer zones. Inventing a new managed row kind requires registry updates, shared vectors, and marks across `bob-cli`, `bob-plugins`, and Bob Mac Capture. Using a standard **Drawer** (`- **Flagged rows**`, Zone 5) is already 100% legal, renders with the outline tray icon, and survives `bob task tidy`, `bob task archive`, `Ctrl+Shift+M`, merge, and promotion.
- **`decisions:ready-is-freshness-gated` & `decisions:review-walk-is-tiered`:** An open Ready (`[ ]`) `#task` with **no `[fresh::]` stamp** is automatically classified as `NEW`, surfaces immediately on `dash.md`, and is visited in the `NEW` tier of the next `]s` morning GTD review (right after `PRE` chores). No review-queue hack is needed.
- **`decisions:task-lines-carry-birth-and-close-minutes`:** Bob-created tasks carry both `[created_at:: YYYY-MM-DDTHH:MM]` and `[created:: YYYY-MM-DD]`.
- **`decisions:q-and-ctrl-bracket-mirror-esc`:** The Flag Card modal must treat `Esc`, `Ctrl+[`, and `q` (outside text controls) identically as cancel.
- **`docs/bank.md` & `cli_rules.md`:**
  - Bank rows never carry `#task` (`bank_row_task` error).
  - Unknown inline fields on bank rows warn (`bank_field_unknown` — only `cat` and `acct` are valid).
  - `bob bank` never scans the full vault; reads must stay bounded (`bank.md`, `bank/*.md`, plus only explicitly referenced files, as with `subscriptions/`).
  - Interactive bank writes (`ensure`, `ack`) are fast guarded writes under the vault lock with **no Git commit** (`vault-sync` carries them), unlike batch/setup commits (`import`, `config update`).
  - CLI subcommands stay alphabetical (`ack`, `check`, `config`, `ensure`, **`flag`**, `import`, `list`, `report`, `subscriptions`), and every public long option has a short alias.

---

## 4. Data Model & Association Design

### 4.1 Comparing Four Association Architectures

| Criterion | A. Task-Only Links (no bank-row edit) | B. Bare `⚑` + `[flag:: id]` Field / Tag | **C. Bidirectional Wikilinks (`[[home#^id\|⚑]]`)** | D. `.bob/bank/flags.jsonl` Sidecar Store |
| --- | --- | --- | --- | --- |
| Visible in `bank/YYYY-MM.md` (and plugins-off) | No — easy to double-flag | Yes, but field text is noisy | **Yes — compact clickable `⚑` link** | Invisible without plugin/CLI |
| Click bank row ↔ task in native Obsidian | One-way only (task → row) | No (not a link) | **Native two-way click + hover preview** | No |
| Group identity without new schema | Implicit | Synthetic `[flag::]` (warns `bank_field_unknown`) | **Task `^block-id` IS group identity** | Synthetic sidecar ID |
| Survives `bob task archive` (`done/`) | Bank has no link | Breaks / requires custom migrator | **Automatic** (`collect_done/link_repair.rs` includes `bank/`) | Drifts on archive or hand edit |
| Survives `Ctrl+Shift+M` task move | Bank has no link | Breaks | **Automatic** (`250-task-move.js` rewrites external block links) | Drifts on move |
| Auto-resolves when task closes | N/A | No — stale `⚑` forever | **Yes — read-time status, zero bank writes** | Needs close hook / sync |
| Vault-scan cost for `bob bank` | Full vault scan required | Bank-only | **Bounded** (reads only the 1–3 linked task notes) | Bank-only |
| Fits existing `bob bank` idioms | No | Breaks `cat`/`acct` contract | **Mirrors `[[subscriptions/x\|🔁]]` and `[[eat/x\|🍽️]]`** | Duplicates Markdown truth |

**Verdict:** **Candidate C (Bidirectional Wikilinks)** dominates on every axis. It introduces **zero** new inline fields, **zero** new tags, **zero** sidecar state files, and **zero** new task-anatomy roles.

### 4.2 Exact Plain-Markdown Representation

#### Side 1 — Bank Month Note (`bank/2026-12.md`)

Compare the existing bank link grammar with the proposed flag link:

```markdown
- [x] $200.00 Claude [cat:: tech] [[subscriptions/claude|🔁]] ^bank-18f5393e
- [x] $25.00 Starbucks [cat:: coffee] [[eat/starbucks|🍽️]] ^bank-f3391299
- [x] $4.79 Amazon Reta [cat:: kids] [[kelly#^flag-ask-kelly-amazon|⚑]] — Ask Kelly? ^bank-50e13897
- [x] $48.77 Amazon Reta [cat:: groceries] [[kelly#^flag-ask-kelly-amazon|⚑]] ^bank-cc45c801
- [x] $24.02 Amazon Reta [cat:: groceries] [[kelly#^flag-ask-kelly-amazon|⚑]] ^bank-d1cbd02f
```

Canonical tail order becomes:

```text
- [ ] $AMOUNT Payee [cat:: k] [acct:: a] [[links]] [[home#^id|⚑]] — note ^bank-id
```

- **Why alias `|⚑`?** In Reading view and plugins-off Markdown, it renders as a single crisp clickable `⚑` — reusing the exact glyph `bank.md` already teaches (`Use ⚑ (or !!) for anything to look into`).
- **Why BEFORE `— note` and BEFORE `^bank-<hex>`?** In `241o-plugin-bank-marks-model.js` and `246a-plugin-bank-note-write.js`, wikilinks placed before `— note` never split the note prose run, so `noteEditable` stays `true` and Space-to-note in the Category Card keeps working seamlessly.
- **Upgrading legacy bare `⚑` / `!!`:** If a user manually typed `⚑` or `!!` on a row and later flags it through Bob, the writer replaces the bare token in place with `[[home#^id|⚑]]` so no double flag appears.
- **Canonical link path:** Use the vault-relative note stem without `.md` (e.g., `[[cash#^flag-…|⚑]]`, `[[kelly#^flag-…|⚑]]`, or `[[sub/proj#^flag-…|⚑]]` for nested notes). Both `bob-cli`'s `NoteIndex` and Obsidian resolve this unambiguously.

#### Side 2 — Destination Task Home (`kelly.md` or `cash.md`)

```markdown
- [ ] #task Ask Kelly about 3 Amazon charges ($77.58) [created_at:: 2026-12-18T16:30] [created:: 2026-12-18] ^flag-ask-kelly-amazon
	- **Flagged rows**
		- [[bank/2026-12#^bank-50e13897|Wed Dec 16 · $4.79 · Amazon Reta]] — Ask Kelly?
		- [[bank/2026-12#^bank-cc45c801|Wed Dec 16 · $48.77 · Amazon Reta]]
		- [[bank/2026-12#^bank-d1cbd02f|Wed Dec 16 · $24.02 · Amazon Reta]]
```

**Why a `- **Flagged rows**` Drawer (vs. loose notes vs. `- [ ]` requirements)?**

- **vs. `- [ ]` Requirements:** Under `decisions:task-reqs-are-met-with-their-task`, closing a task with pending requirements opens the Successor/Requirement audit card on every close and forces any loose notes into `- **Notes**`. That is valuable for genuine deliverables, but noisy when closing a routine 1-row or 3-row "Ask Kelly" check where every charge was fine. Meanwhile, if one charge out of three turns out to be fraud and needs a separate Wells Fargo dispute task, Bob's existing **`Ctrl+Shift+T` (Task Split)** already works on any drawer note bullet to split that single row into its own task!
- **vs. Loose note bullets:** Loose notes mix Bryan's later call/conversation notes directly into the transaction list, and appending more rows later via "Add to existing" becomes ambiguous. A dedicated `- **Flagged rows**` drawer (Zone 5) keeps Bryan's own prose notes cleanly separated (Zone 4 loose notes, or `- **Notes**` if he adds a req), gives "Add to existing" an exact deterministic append slot, and renders with Bob's existing outline tray mark.
- **Zero extra tags needed (`#bank_flag` omitted):** To discover open flag tasks for the "Add to existing" picker, `bob bank` simply collects the distinct `[[home#^id|⚑]]` targets already present in `bank/*.md` and checks which are still open — O(bank month notes), zero vault scan, zero tag clutter.
- **No `[fresh::]` stamp:** Omitting `[fresh::]` guarantees the new task lands in the `NEW` tier of tomorrow's `]s` morning GTD review and appears immediately in `dash.md`'s `NEW` bucket.
- **No spurious `LINKED FROM` mentions:** Verified in `src/native/task_relations/mentions.rs`: mentions only scan `#task` owners as sources. Because bank rows never carry `#task`, links from `bank/*.md` to `kelly.md` / `cash.md` never pollute the task's `🪢 LINKED FROM:` line.

### 4.3 Seven Hidden Codebase Traps Caught During Research

Deep inspection of both repositories surfaced **seven real pitfalls** that a high-level design would have missed:

1. **CRITICAL — Learned-Link Pollution in `bob bank import` (`src/native/bank/import_plan.rs:968-986`):**
   `Planner::filtered_learned` currently strips *only* `is_subscription_link` from `learned.links`. If Bryan flags an `Amazon Reta` row with `[[kelly#^flag-ask-kelly-amazon|⚑]]`, **every subsequent Amazon import would inherit `[[kelly#^flag-ask-kelly-amazon|⚑]]` as its learned merchant link!**
   *Fix:* Exclude any block link (`#^`) and any `|⚑` flag link in `filtered_learned` (only note-level merchant links like `[[eat/starbucks|🍽️]]` should ever be learned across future transactions).
2. **CRITICAL — Custom Block-ID Breakage on Typed Rows (`src/native/bank/month.rs:464-486`):**
   `plan_append_id` appends ` ^bank-<hex>` to the end of a matched typed row. If flagging minted a custom `^row-123` block ID on an unimported typed row, later import matching would produce `... ^row-123 ^bank-8f3a2c1d`, invalidating `^row-123` in Obsidian and breaking the task's link!
   *Fix:* Imported rows already have permanent `^bank-<hex>` IDs (`[[bank/2026-12#^bank-50e13897|…]]`). For the rare typed (ID-less) row, link to its day heading (`[[bank/2026-12#Wed Dec 16|Wed Dec 16 · $4.79 · Amazon Reta]]`) on the task side while still placing `[[home#^id|⚑]]` in the row's tail before `— note`. Neither side ever breaks when `^bank-<hex>` arrives later.
3. **CRITICAL — `grammar.rs` `flagged` Recognition (`src/native/bank/grammar.rs:318-360`):**
   `parse_row_tail` consumes `[[...]]` before checking for `⚑`, so `[[kelly#^flag-…|⚑]]` currently parses as a plain link with `flagged = false`.
   *Fix:* Parse wikilinks whose alias is `⚑` into `flag_links` (while keeping `links` backwards-compatible), and compute active `flagged` status from bare `⚑`/`!!` plus bounded target-note resolution of `flag_links`.
4. **Live Preview Double-Ring Collision (`bob-ledger-tools/src/284-plugin-task-link-marks.js:498-509`):**
   `task-link-marks` prepends a status circle `◯` in front of every `#^` link pointing to a `#task`, including lines in `bank/YYYY-MM.md`. Without coordination, `[[kelly#^flag-…|⚑]]` would paint both a leading `◯` ring *and* our Bank Flag Chip.
   *Fix:* Skip `|⚑` flag links on bank month rows inside `284-plugin-task-link-marks.js` and `285-plugin-task-link-marks-reading.js` while bank marks are enabled (the Flag Chip renders the task's status glyph cleanly inside the pill). When bank marks are toggled off, `task-link-marks` naturally restores the ring.
5. **MathJax `$` Cross-Line Pairing Outside `bank/`:**
   `bank/YYYY-MM.md` has `BankDollarWidget` protection against Obsidian MathJax pairing `$` signs across lines, whereas `cash.md` and `kelly.md` do not. Placing each amount inside a wikilink alias preceded by a space (`[[bank/2026-12#^bank-...|Wed Dec 16 · $4.79 · Amazon Reta]]`) keeps Obsidian's wikilink tokenizer ahead of MathJax and ensures no `$` can close an earlier `$`. In the task title, at most one `($77.58)` total appears.
6. **Vim `Esc` Must Never Wipe Staged Marks:**
   Vim users press `Esc` reflexively in Normal mode. Clearing multi-row staged marks on bare `Esc` in the editor would constantly destroy selections. Clearing belongs to an explicit action (`Alt+Shift+M`, the staging bar's `×` button, or `Bank: clear marked rows`). Inside the Flag Card modal, `Esc` / `Ctrl+[` / `q` cancels the modal **while preserving the staged marks** so Bryan can mark one more forgotten row and re-open immediately.
7. **Archive & Move Link Repair Verification:**
   Verified directly in source: `ALWAYS_EXCLUDED_NOTE_DIRECTORY_NAMES` (`src/native.rs:3-10`) does **not** exclude `bank/`, so `collect_done/link_repair.rs` already rewrites `[[kelly#^flag-…|⚑]]` → `[[done/kelly_done#^flag-…|⚑]]` in `bank/*.md` on archive; and `bob-navigation-hotkeys/src/250-task-move.js` (`rewriteTaskMoveBlockLinks`) already rewrites external block links on `Ctrl+Shift+M` moves while preserving aliases.

---

## 5. Keymap & Interaction Design

### 5.1 Conflict Audit Across Bryan's Setup

Audited against `~/bob/obsidian_vimrc.md`, `~/bob/.obsidian/hotkeys.json`, `bob-navigation-hotkeys`, `bob-ledger-tools`, `task-status-cycler`, `bob-chips`, `bob-command-mode`, and `bob-mail`:

- **Do NOT claim:**
  - Bare `m` / `f` in Vim Normal mode (Vim native mark `ma` and find-char `fa` motions).
  - Bare `Tab` in Vim Normal mode (`<Tab>` = `<C-i>`, Vim's jump-forward history, which Bryan actively relies on with `<C-o>`).
  - Bare `Space` on bank rows (`609-plugin-space-task-card.js` currently matches `[cat:: …]` via `parseBulletPropertyFields`).
  - `Ctrl+F` / `Ctrl+Shift+F` (Obsidian Find / Global Search).
  - Any `[a-z0-9]` key inside the Category Card (reserved for user-configured category hotkeys; `q` is cancel).
- **100% Free & Ergonomic:**
  - **`Alt+M`** — unclaimed anywhere in Obsidian, `bob-plugins`, or `hotkeys.json`; works in Normal, Visual, and Insert modes; mnemonic **M**ark; pairs naturally with `Alt+G`, `Alt+N`, `Alt+P`, `Alt+Z`, `Alt+F`.
  - **`Alt+F` on bank rows (contextual delegation)** — `Alt+F` currently stamps task freshness in `bob-navigation-hotkeys` and always refuses bank rows (which never carry `#task`). Delegating bank month rows from `bob-navigation-hotkeys` → `bob-ledger-tools` `api.bank v3` (`claimRowFlag`) mirrors **exact existing precedent**: `Ctrl+Enter` already delegates bank rows from `task-status-cycler` → `bob-ledger-tools` `api.bank v2` (`claimRowClose`), and `Cmd+Enter` delegates across plugins.
    - *Alternative if Bryan prefers keeping `Alt+F` strictly task-only:* bind `bob-ledger-tools:bank-flag-rows` to **`Alt+Shift+F`** (or `gm` / `gf` in `obsidian_vimrc.md` alongside `gb`/`gs`/`gy`). Supporting `api.bank v3` delegation *plus* a standalone palette command `Bank: flag rows` lets Bryan customize either way with zero code changes.
  - **`!` inside the Category Card** — unclaimed punctuation key that literally echoes `bank.md`'s ASCII flag spelling (`!!`), never collides with `[a-z0-9]` category hotkeys!

### 5.2 Complete Keymap Matrix

| Context | Key | Command / Action | Behavior |
| --- | --- | --- | --- |
| **Bank month editor** (Normal / Visual / Insert) | **`Alt+M`** | `Bank: mark row for flagging` | Toggles staging mark on cursor bank row; with Visual selection (`V`) toggles every touched bank row; with Vim count (`N<Alt+M>`) marks cursor + next `N` bank rows. Persists across days and month notes. |
| **Bank month editor** | **`Alt+F`** *(or `Alt+Shift+F` / `gf`)* | `Bank: flag rows` | Opens **Bank Flag Card** for all staged rows if ≥ 1 marked; otherwise for visual selection if active; otherwise directly for the cursor row (1-key fast path!). |
| **Bank month editor** | **`Alt+Shift+M`** *(or staging bar `×`)* | `Bank: clear marked rows` | Clears all staged marks across the session with a quiet notice. |
| **Category Card** (`Ctrl+Enter` Monday walk) | **`!`** | Toggle mark on current row | Stages/unstages current row (`⚑ marked (N)` in card header) and **stays on the row** so Bryan can file its category and keep walking. |
| **Category Card** | **`Alt+F`** *(or `?`)* | Flag now | Opens Bank Flag Card immediately (staged rows, including current row if none staged). |
| **Category Card End-of-Walk Summary** | **`Enter`** *(when marks > 0)* | Flag staged rows | Launches Bank Flag Card pre-loaded with every row marked during the walk. |
| **Bank Flag Card modal** | **`Enter`** | Commit flag (stay) | Runs `bob bank flag`, clears marks, stays in bank note, shows Notice with `[Open task]` and `[Undo]`. |
| **Bank Flag Card modal** | **`Shift+Enter`** | Commit flag & open | Commits and jumps directly to the new/updated task (`<C-o>` returns to bank row). |
| **Bank Flag Card modal** | **`Tab` / `Shift+Tab`** | Cycle destination home / fields | Moves cleanly between Title → Destination home pill (`cash`, recent `kelly`, other) → Optional note. |
| **Bank Flag Card modal** | **`Ctrl+Tab`** *(when open flags exist)* | Toggle New vs. Add to existing | Switches between creating a new task and appending to an existing open flag task. |
| **Bank Flag Card modal** | **`Esc` / `Ctrl+[` / `q`** *(outside inputs)* | Cancel | Closes card without writing; **keeps staged marks intact**. |

### 5.3 Workflow Convergence

```mermaid
---
title: "How do gestures reach the Bank Flag Card?"
accTitle: "Bank row flagging workflow"
accDescr: "Category-walk marking, Normal-mode Alt+M staging, and direct Alt+F all feed the Bank Flag Card and atomic bob bank flag write."
config:
  flowchart:
    rankSpacing: 28
    nodeSpacing: 20
    wrappingWidth: 210
---
flowchart TD
  WALK["`**Category walk**<br/>! stages row, keeps filing`"]
  MARK["`**Editor (Alt+M)**<br/>Stages across days/months`"]
  DIRECT["`**Direct (Alt+F)**<br/>Cursor row or visual range`"]
  STAGE{{"`**Rows staged?**`"}}
  USE_STAGED["`**Load staged group**<br/>Multi-row or cross-month`"]
  USE_CURSOR["`**Load cursor target**<br/>Single row or selection`"]
  CARD["`**Bank Flag Card**<br/>Title, home pill, new or append`"]
  COMMIT["`**bob bank flag**<br/>Atomic write, clears marks`"]
  STAY["`**Stay in bank note**<br/>Undo notice`"]
  JUMP["`**Open flag task**<br/>Jump to task home`"]

  WALK -->|"any entry"| STAGE
  MARK -->|"any entry"| STAGE
  DIRECT -->|"any entry"| STAGE
  STAGE -->|"Yes"| USE_STAGED
  STAGE -->|"No"| USE_CURSOR
  USE_STAGED --> CARD
  USE_CURSOR --> CARD
  CARD ==>|"Enter or Shift+Enter"| COMMIT
  COMMIT -->|"Enter"| STAY
  COMMIT -.->|"Shift+Enter"| JUMP

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class WALK,MARK,DIRECT,USE_STAGED,USE_CURSOR,CARD focus
  class STAGE decision
  class COMMIT,STAY,JUMP outcome
```

*Every entry point — `!` inside the Monday Category walk, `Alt+M` multi-row staging across days and months, and direct `Alt+F` on a single row or visual selection — converges on the same Bank Flag Card and one atomic `bob bank flag` write. (Verified render: `mmdc` 12.0.0, 811.8 × 1052 px, 80.4% PDF fit.)*

---

## 6. Visual Craft & UI Specification

Bob's bank UI is calm, statement-like, tabular, and restrained (`bob-ledger-tools/styles.css`): spending uses normal body ink, inflows use green, and attention/waiting/flag states use **warm amber (`--text-warning`)** — never alarm red — with glyphs and text always reinforcing color.

### 6.1 Surface-by-Surface Design

#### 1. Staged Rows in `bank/YYYY-MM.md` (Transient Session Marks)
- **Row styling:** Warm amber `2px` solid left rail (`var(--text-warning)`) + subtle `color-mix(in srgb, var(--text-warning) 7%, transparent)` row wash; overrides the `0.72` acknowledged opacity while marked so marked `[x]` rows read crisply.
- **Inline badge:** Compact amber-outlined pill **`⚑ staged`** (or **`⚑ 1/3`** when multiple rows are staged), injected cleanly via CodeMirror `Decoration.widget` with zero line-height change.

#### 2. Passive Staging Bar & Bank Walker Footer (Shown Only While Marks > 0)
- **Floating bottom-right pill** inside open `bank/YYYY-MM.md` leaves (mirrors Section Map's passive card aesthetic — never steals focus or cursor):
  ```text
  ┌──────────────────────────────────────────────────────────────────┐
  │  ⚑ 3 marked · $77.58  (2 days)       [ Alt+F Flag ]  [ × Clear ] │
  └──────────────────────────────────────────────────────────────────┘
  ```
  Clicking the count toggles a compact read-only list of the staged rows (essential when staged rows span `bank/2026-11.md` and `bank/2026-12.md`).
- **Bank Walker Footer (`125-bank-walker-footer.js`):** When family `b` is active and ≥ 1 row is staged, shows a warm amber **`⚑ 3 marked`** token beside the scope/meter; clicking opens the Flag Card.

#### 3. The Bank Flag Card Modal (`bob-key-card` Family)
```text
┌──────────────────────────────────────────────────────────────────────┐
│  ⚑ Flag 3 transactions                                      $77.58   │
│  ──────────────────────────────────────────────────────────────────  │
│  Wed Dec 16   $4.79   Amazon Reta — Ask Kelly?                   ×   │
│  Wed Dec 16  $48.77   Amazon Reta                                ×   │
│  Wed Dec 16  $24.02   Amazon Reta                                ×   │
│  ──────────────────────────────────────────────────────────────────  │
│  [ + New task ]   [ ↳ Add to existing (1) ]       ← only if open > 0 │
│                                                                      │
│  Title                                                               │
│  [ Ask Kelly about 3 Amazon Reta charges ($77.58)                 ]  │
│                                                                      │
│  Home   (● cash)   (● kelly)   [ Other… ]                            │
│                                                                      │
│  Note   [ Optional context… (supports [[ links)                   ]  │
│  ──────────────────────────────────────────────────────────────────  │
│  Creates NEW task in kelly.md · links 3 rows · enters ]s review      │
│  ↵ flag · ⇧↵ flag & open · ⇥ home · ⌃⇥ existing · esc cancel        │
└──────────────────────────────────────────────────────────────────────┘
```

**Smart default title rules (pre-selected so typing replaces instantly, or `Enter` accepts immediately):**
- **1 row, no note:** `Look into $48.77 Amazon Reta (Dec 16)`
- **1 row, with note (e.g., `Ask Kelly?`):** `Ask Kelly? — $48.77 Amazon Reta (Dec 16)`
- **N rows, single merchant:** `Look into 3 Amazon Reta charges ($77.58)` (or `Ask Kelly? — 3 Amazon Reta charges ($77.58)` if all noted rows share the same note)
- **N rows, mixed merchants:** `Look into 3 bank charges ($77.58)`
- **Amounts:** Tabular right-aligned (`font-variant-numeric: tabular-nums`); green `+` for pure inflows, body ink for outflows, explicit `net` when mixed.
- **Note field:** Attached to `nav.api.proseField` so `[[` and `((` wikilink completion work out of the box.

#### 4. Live State-Aware Flag Chips on Bank Rows (`241o` / `241p` / `241q`)
Replaces `[[home#^id|⚑]]` in Live Preview (off cursor line) and Reading View, following `BankSubscriptionChipWidget`'s exact visual architecture:

| Linked Task State | Chip Rendered on Bank Row | Row Visual Treatment | Tooltip & Click |
| --- | --- | --- | --- |
| **Open** (`[ ]`, `[*]`, `[/]`, `[?]`) | Warm amber pill: **`⚑ Ask Kelly…`** *(≤18 chars)* | Subtle amber accent beside chip (orthogonal to waiting left rail) | Title · status (`Ready (NEW)` / `Next` / `WIP` / `Blocked`) · `kelly.md` · `3 rows · $77.58` · Click opens task (`⌘`-click new tab) |
| **Done** (`[x]`, `[X]`, active or `done/`) | Quiet muted pill: **`⚑ ✓`** (`--text-faint`) | None — calm acknowledged statement look | `✓ Resolved · Ask Kelly… · Done 2026-12-17 · done/kelly_done.md` · Click views closed task |
| **Cancelled** (`[-]`, active or `done/`) | Quiet muted pill: **`⚑ ✕`** (`--text-faint`) | None | `✕ Cancelled · Ask Kelly… · 2026-12-17` · Click views closed task |
| **Missing target** | Dashed repair pill: **`⚑ missing?`** | Dashed warning border | `Flag task not found at cash#^… — run bob bank check` |
| **Bare manual `⚑` / `!!`** | Existing amber **`⚑`** pill | Amber chip | `Flagged without a task — click or press Alt+F to create one` |

#### 5. Month Card, Queue Card, and Category Card Polish
- **Month Card (`241m-plugin-bank-cards.js:378`):** Upgrade the currently inert `<span class="bob-bank-pill bob-bank-flagged">` into an interactive **button** matching `N waiting`: counts **active open** flagged rows, disables quietly at `0 flagged`, and clicks straight to the oldest active flagged row in that month.
- **Queue Card (`bank.md`):** Renders the compact live `⚑` chip on any flagged waiting row beside the subscription chip.
- **Category Card (`247-plugin-bank-category-card-ui.js`):** Header shows `⚑ marked (N)` when staged (or `⚑ Ask Kelly…` if already flagged); key strip adds `! mark`; end-of-walk summary offers **`↵ Flag N marked rows ($XX.XX)`** when marks remain staged.

---

## 7. CLI, Storage & Cross-Plugin Technical Contract

### 7.1 Why `bob bank flag` Should Own the Write

Flagging touches **2+ files atomically** (`cash.md`/`kelly.md` plus one or more `bank/YYYY-MM.md` notes), mints a collision-free `^block-id` (checking active + `done/` archives), inserts a canonical `#task` with `[created_at::]` / `[created::]` and a Zone-5 `- **Flagged rows**` drawer, verifies post-image bank row round-trip parsing, and rolls back every file on failure. Placing this planner and writer in **`bob-cli`** (`src/native/bank/flag.rs`):
- Preserves Bob's **single Rust authority** (no split-brain Markdown emitters between CLI and JS plugins).
- Works from **Obsidian**, **Command Mode** (with `-d` diff preview), and **terminal scripts**.
- Matches **`bob bank ack`**'s execution tier: guarded write under the shared vault lock, preimage verification, rollback on partial failure, **no Git commit** (`vault-sync` carries it) so interactive latency stays ~20–40ms.

### 7.2 `bob bank flag` CLI & JSON Contract (`cli_rules.md` Compliant)

Alphabetical subcommand order under `bob bank`: `ack`, `check`, `config`, `ensure`, **`flag`**, `import`, `list`, `report`, `subscriptions`.

```text
bob bank flag [ID...] [-a TASK] [-b DIR] [-d] [-f human|json] [-i FILE] [-n NOTE] [-r HOME] [-t TITLE]
```

Options (alphabetical, every long option has a short alias):
- `ID...`: Bank row IDs (`^bank-hex`, `bank-hex`, or `hex`) or `bank/YYYY-MM.md:LINE` selectors for typed ID-less rows.
- `-a, --append TASK`: Append rows to an existing open task (`home#^id`, e.g., `kelly#^flag-ask-kelly-amazon`) instead of creating a new task. Mutually exclusive with `-r` / `-t`.
- `-b, --bob-dir DIR`: Bob vault root.
- `-d, --dry-run`: Preview unified diffs without locking or writing.
- `-f, --format human|json`: Output format.
- `-i, --input FILE`: Guarded JSON envelope (`-` reads stdin) used by Obsidian to pass arbitrary titles/notes and exact per-row preimages (`path`, `line`, `line_text`, `bank_id`) safely off argv (mirrors `bob bank config update -i`).
- `-n, --note TEXT`: Optional context note written beneath the new task (Zone 4, above `- **Flagged rows**`).
- `-r, --route HOME`: Destination task home note (default: `bank.md`'s parent, i.e., `cash`, refusing `bank.md` and non-task homes like notebooks/albums/prose).
- `-t, --title TEXT`: Task title (optional in CLI — defaults to the same smart title rule if omitted).

**Exit codes:** `0` on success / dry-run preview; `2` on semantic/validation refusal (unknown ID, stale preimage, `bank_holds_no_tasks`, duplicate link to same task, closed append target); `1` on I/O or lock failure.

**Additive JSON updates across existing `bob bank` commands (`schema_version: 1`):**
- **`bob bank list`:** Add `-F, --flagged` option to list actively flagged rows (grouped by day or flag task).
- **Shared row JSON (`list`, `report`, `import`):** Keep `flagged: bool` (now `true` iff bare `⚑`/`!!` OR ≥ 1 open/missing `flag_tasks` entry) and add additive `flag_tasks: [{ target, path, id, status, title }]` (`[]` when none; `status` is `"open" | "done" | "cancelled" | "missing"`). Older plugins ignore the extra key byte-for-byte.
- **`bob bank check`:**
  - `bank_flagged` (`info`): emitted for bare `⚑` rows (hint: attach a task with `bob bank flag`) and actively open flag tasks. Resolved (`done`/`cancelled`) flag tasks emit nothing.
  - `bank_flag_task_missing` (`warning`): emitted when a `[[home#^id|⚑]]` link points to a missing note or missing block ID.

### 7.3 Obsidian Save, Reload & Guarded Undo Flow

1. Before calling `bob bank flag -i - -f json`, `bob-ledger-tools` flushes `view.save()` on any open Markdown leaves for the affected bank month notes and destination note.
2. `bob bank flag` returns `{ ok, task: { path, line, id, title }, rows_updated[], changes[], inverse_snapshots }`.
3. `bob-ledger-tools` clears the session marks, calls `apiBankInvalidate("flag")`, and paints a confirmation Notice:
   `⚑ Flagged 3 rows ($77.58) → kelly.md  [Open task]  [Undo]`
   Clicking **Undo** verifies current postimages on every touched file and restores exact preimages (identical to `bob task merge` and `bob task relate`'s guarded Undo).
4. `bob-navigation-hotkeys`'s existing reload-history guard (`182-reload-history.js`) keeps the disk reload out of the editor's undo stack.
5. **Cross-plugin `api.bank` v3:** Add `claimRowFlag(editor, view)`, `toggleRowFlagMark(editor, view)`, and `stagedFlagSummary()` alongside v2's `claimRowClose`, so `bob-navigation-hotkeys` can feature-detect and delegate `Alt+F` on bank month rows without hard coupling.
6. **Mobile:** Refuses cleanly with `"Bank flagging requires desktop bob"` (same boundary as `bob bank ack` and `bob bank config update`), while Live Preview/Reading flag chips still render read-only from Obsidian's metadata cache!

---

## 8. Phased Implementation Roadmap

| Phase | Repo | Scope | Verification & Tests |
| --- | --- | --- | --- |
| **Phase 1: Core CLI, Grammar & Safety Guards** | `bob-cli` | 1. Fix `import_plan.rs` `filtered_learned` to exclude `#^` and `|⚑` links.<br/>2. Extend `grammar.rs` to parse `[[home#^id\|⚑]]` flag links.<br/>3. Add bounded target-task resolution for `list`, `report`, `check` (`flag_tasks[]`, active `flagged`, `bank_flag_task_missing`, `list -F`).<br/>4. Implement `bob bank flag` (new + `--append`, typed-row day links, `-d`, `-i` JSON envelope, preimage guards, rollback). | Unit tests for grammar, learned-link exclusion (Amazon regression test), open/done/cancelled/missing resolution, multi-month atomic flag + rollback, typed-row day links, and `bob bank check` findings. |
| **Phase 2: Staging, Flag Card & Live Chips** | `bob-plugins` (`bob-ledger-tools`) | 1. Session mark store (cross-day, cross-month) + `Alt+M` / `Alt+Shift+M` / `Bank: flag rows`.<br/>2. Staged-row editor decorations + passive floating staging pill.<br/>3. `BankFlagCardModal` (smart title, home selector defaulting to `cash` + recent homes, New vs. Append switcher, `proseField` links, `Enter` / `Shift+Enter`, guarded Undo).<br/>4. State-aware Flag Chips in Live Preview & Reading (`241o`/`241p`/`241q`) + skip rule in `284`/`285` task-link-marks. | Node unit tests for staging model, smart titles, envelope builder, chip states (open/done/cancelled/missing), task-link-marks exclusion, and keyboard routing (`Esc`/`q`/`Ctrl+[`). |
| **Phase 3: Walk, Category Card & Dashboard Integration** | `bob-plugins` (`bob-ledger-tools`, `bob-navigation-hotkeys`) | 1. Category Card `!` mark toggle, `Alt+F` quick flag, and end-of-walk summary handoff.<br/>2. `api.bank` v3 + `Alt+F` delegation on bank rows in `bob-navigation-hotkeys`.<br/>3. Bank Walker Footer `⚑ N marked` token.<br/>4. Clickable Month Card `N flagged` pill + Queue Card `⚑` chips. | Category-card mark/walk tests, `api.bank` v3 feature-detection tests, walker-footer snapshot tests, and `npm run validate`. |
| **Phase 4: Docs & Live E2E Acceptance** | Both | Update `docs/bank.md`, `docs/guides/acknowledge-bank-transactions.md`, `docs/reference/cli/bank.md`, and `bob-plugins/docs/`. Run E2E smoke test on a temp vault covering flag → `]s` review → close → `bob task archive` link repair. | `just check`, `npm run docs:check`, full E2E archive round-trip test. |

---

## 9. Recommended Solution & Open Choices to Confirm

**Recommendation:** Build **Candidate C (Bidirectional Wikilinks)** backed by **`bob bank flag`**, **`Alt+M` / `Alt+F`** in the editor, **`!` inside the Category Card**, the **Bank Flag Card** (defaulting to `cash.md`, one-key switchable to `kelly.md` or any area/project, supporting both new tasks and appending to existing open flag tasks), and **live read-time Flag Chips** (`⚑ Title` → `⚑ ✓` / `⚑ ✕`).

It solves every friction point shown in Bryan's real November and December statements, eliminates the dead-end bare `⚑`, respects every governing Bob decision (`bank-hub-is-path-canonical-never-area`, `task-block-anatomy`, `ready-is-freshness-gated`, `q-and-ctrl-bracket-mirror-esc`), prevents the learned-link pollution bug in `bob bank import`, and keeps both Markdown notes clean and durable even with plugins disabled.

**Three small preference calls to confirm before implementation:**
1. **Trigger hotkey in the editor:** Confirm delegating **`Alt+F`** on bank rows (cleanest pair with `Alt+M`, mirrors `Ctrl+Enter` delegation) vs. using a standalone **`Alt+Shift+F`** (or `gm` / `gf` in `obsidian_vimrc.md`).
2. **Drawer title inside the flag task:** Confirm **`- **Flagged rows**`** vs. **`- **Transactions**`** (both are ordinary drawers; `Flagged rows` is slightly more explicit about *why* the rows are attached to the task).
3. **Default destination memory:** Always default to **`cash`** with `kelly` (and recent flag homes) one `Tab` away — recommended — or remember the last-used flag home across sessions? *(Recommending fixed `cash` default + recent chips so pressing `Enter` is always deterministic.)*
