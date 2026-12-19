# Flagged Bank Row Groups: Consolidated Design for `bob#^flagged-bank-row-groups`

> **Research query:** How should the `^flagged-bank-row-groups` task in `~/bob/bob.md` be designed and implemented so the feature is intuitive, reliable, and beautiful? Critique the plan overall—whether it is a good idea or calls for a different approach—explicitly call out any justified requirement adjustments, and recommend a solution.

![Infographic overview of the Flagged Bank Row Groups design for marking, flagging, and reviewing bank transactions](flagged_bank_row_groups_infographic.png)

## Bottom line

**Verdict: Build.**

Real vault evidence proves both the need and the exact failure mode of today's static flag glyph:

- Across all **143 bank rows** in `~/bob/bank/2026-11.md` and `~/bob/bank/2026-12.md`, every row already carries a unique 8-hex `^bank-<hex>` ID, **16 rows across 7 sets** share identical `(day, account, signed cents, payee)` tuples (ruling out fuzzy matching), and **zero rows use bare `⚑` or `!!`**. Although `docs/bank.md` defines `⚑`, `bob bank check` emits `bank_flagged`, and Live Preview paints a flag chip, bare `⚑` is a dead-end statement ornament — the morning `]s` GTD review never reads bank statements.
- Meanwhile, Bryan improvised manual workarounds **three times in three weeks** (Nov 25, Dec 2, and Dec 16–17): typing `— Ask Kelly?` onto individual statement rows, leaving two rows buried without a task, linking an entire month note from a hand-typed task, and finally taking a screenshot and hand-copying three dollar amounts into `kelly.md` over three minutes the morning before filing `^flagged-bank-row-groups`.
- `"Bankroll flag task"` in the task prompt is voice dictation for **"bank-row flag task"** (`bankroll` appears nowhere in the vault, `bob-cli`, or `bob-plugins`). No new task type, tag, sidecar store, or `]s` review tier should be created.

**Recommended design in one paragraph:**

Keep the two-beat mental model ([**mark → flag**](#interaction-and-keymap-contract)), make single-row flagging one keystroke when nothing is marked, and connect the statement rows and their follow-up conversation with [**bidirectional Obsidian wikilinks**](#plain-markdown-storage-contract) owned by one atomic guarded writer ([`bob bank flag`](#bank-flag-cli-command)). Marking (`Alt+M` in the editor across days/months, or `!` inside the Monday `Ctrl+Enter` Category Card walk without leaving the filing flow) toggles rows in an **in-memory session basket**. Triggering Flag (`Alt+F` on bank notes, delegated via `api.bank` v3) opens a compact [**Bank Flag Card**](#visual-craft-and-surface-behavior) with an editable smart title, a one-key destination pill defaulting to **`cash.md`** (`Tab` switches to `kelly.md` or any area/project), an optional context note, and a **`+ New task` / `↳ Add to existing`** toggle when open flag tasks already exist. Pressing `Enter` runs `bob bank flag`: it inserts `[[<home>#^<flag-id>|⚑]]` into each row's link cluster before `— note` and `^bank-<hex>`, and writes one ordinary, **unstamped** Ready `[ ] #task` with a Zone-5 **`- **Flagged rows**`** drawer linking every transaction (`[[bank/YYYY-MM#^bank-<hex>|Day · $Amount · Payee]]`). Because the task carries no `[fresh::]` stamp, it enters the `NEW` commitment tier automatically — guaranteed to surface by the next morning `]s` review at the latest. When the task is later marked `[x]` Done or `[-]` Cancelled, readers derive resolved state at read time (`⚑ Ask…` → quiet `⚑ ✓` / `⚑ ✕`) with **zero rewrites back to `bank/YYYY-MM.md`**, while `Ctrl+Shift+M` task moves and `bob task archive` repair the row links automatically.

## Critique of the Original Sketch and Requirement Adjustments

The task `^flagged-bank-row-groups` in `~/bob/bob.md` asks for:

1. A keymap to mark one or more bank row transactions and a second trigger to flag them.
2. Creating a new bank-row flag task associated with the group when triggered.
3. Putting suspicious transactions reliably on the radar by the next morning GTD review at the latest, to ask someone (such as Kelly or the bank).

### Is This a Good Idea or Should We Take a Different Approach

**The core idea is spot-on.** The unit of follow-up work is one *conversation* ("Ask Kelly about these 3 charges" or "Call Wells Fargo about duplicate café charge"), not three separate rotting tasks and not an orange glyph hidden inside `bank/2026-12.md`.

All three reports evaluated and rejected alternative macro-approaches:

- **Standing "check flagged rows" recurring task:** Fires on mornings when nothing is suspicious and lacks per-conversation closure or notes.
- **New `]s` review tier over flagged bank rows:** Violates the structural `]s` tier contract (`decisions:review-walk-is-tiered`); bank rows are non-tasks (`bank_row_task` error) and cannot hold conversation notes, waiting holds, or lane state.
- **One task per flagged row:** Turns three questionable charges from one merchant into triple review clutter.
- **Hidden `.bob/bank/flags.jsonl` sidecar or `[flag:: id]` inline field:** Duplicates Markdown truth, breaks `bank_field_unknown` (`cat` and `acct` are the only legal bank row fields), goes invisible with plugins disabled, and drifts across `Ctrl+Shift+M` moves and `bob task archive`.

### Justified Adjustments to the Requirements

Implementing the two bullets literally without refinement would create seven avoidable UX and architectural traps. Each adjustment below is deliberate and called out for approval:

| # | Literal Reading of Prompt | Critique | Justified Adjustment |
| --- | --- | --- | --- |
| **1** | Always mark first, then trigger flag. | Requires two gestures even for the common single suspicious charge. | **1-row fast path:** With an empty basket, `Alt+F` opens the Bank Flag Card directly for the cursor row (or active visual selection). With ≥ 1 row marked, `Alt+F` opens the exact marked basket (never silently adding the cursor row). |
| **2** | Trigger creates the task immediately with no confirmation. | An accidental mark in an earlier month would silently create a `NEW` task across multiple files. | **Compact confirm card (`Bank Flag Card`):** Shows the exact rows, separate inflow/outflow subtotals, pre-selected smart title, destination pill, and optional note. `Enter` commits immediately; `Esc` / `Ctrl+[` / `q` cancels while keeping marks intact (`decisions:q-and-ctrl-bracket-mirror-esc`). |
| **3** | Editor-only marking keymap. | Most rows are inspected inside the Monday `Ctrl+Enter` Category Card walk; backing out to mark breaks filing flow. | **Mark inside the Category Card (`!`):** Pressing `!` stages/unstages the current row *without advancing*, so one category hotkey still files it; the end-of-walk summary (or `Alt+F` anytime) hands the marked set straight to the Flag Card. |
| **4** | Fixed `"Bankroll flag task"` type or `bank.md` home. | `bank.md` is untyped and taskless (`decisions:bank-hub-is-path-canonical-never-area`), and both real historical inquiry tasks lived in `kelly.md`, not `cash.md`. | **Ordinary `#task` defaulting to `cash.md`, one-key switchable to `kelly.md` or any area/project:** No new task type or tag; `Tab` cycles `cash`, recent flag homes (`kelly`), and an area/project picker; `@bank` and daily notes stay refused. |
| **5** | Always creates a *new* task. | Vault history shows charges added iteratively minutes or days apart ("Ask about $4.79 charge too!"). | **Support `Add to existing` (`bob bank flag -a`):** When ≥ 1 open flag task exists, `Ctrl+Tab` in the Flag Card switches to appending rows to an open inquiry task ([re-queuing a stamped Ready task into `NEW`](#figure-morning-review)). |
| **6** | Unspecified interaction with `[ ]` / `[x]` acknowledgment. | Auto-ticking `[ ]` → `[x]` on flag would acknowledge an unrecognized charge; auto-unticking `[x]` → `[ ]` would reopen already-filed rows (all 143 vault rows are `[x]`). | **Strict orthogonality:** Marking and flagging never mutate `[ ]` / `[x]` or `[cat::]`. Waiting, filed, marked, and flagged states compose independently. |
| **7** | Static `⚑` flag state on bank rows. | Either leaves permanent `bank_flagged` noise after the conversation ends, or requires fragile task-close hooks to rewrite historical bank statements. | **Read-time status derivation over persistent `[[<home>#^<id>\|⚑]]` links:** Closing or cancelling the task settles the row's active flag count and chip (`⚑ Ask…` → `⚑ ✓` / `⚑ ✕`) automatically at read time with **zero writes back to `bank/YYYY-MM.md`**. |

## Resolving the Nine Design Forks Across Reports

*Consolidated from three independent research reports (`__cdx`, `__grk`, `__gem`, in this directory) plus lead codebase and vault verification · 2026-12-19. Code claims verified against `bob-cli` and `bob-plugins` in this workspace.*

The three predecessor reports agreed on the **Build** verdict, the session-basket model, `NEW` review delivery via an unstamped task, and Zone-5 drawer anatomy, but diverged on nine concrete design forks. Lead verification against `bob-cli` and `bob-plugins` resolves each fork below:

| Fork | `cdx` | `grk` | `gem` | **Consolidated Resolution** |
| --- | --- | --- | --- | --- |
| **1. Link direction & close lifecycle** | Task-only links (`bank/*.md` untouched; CLI scans vault tasks) | Bidirectional `[[cash#^id\|inquiry+]] ⚑`; task close/reopen rewrites `bank/*.md` | Bidirectional `[[home#^id\|⚑]]`; read-time status (`⚑ Title` → `⚑ ✓`/`✕`), zero close writes | **Bidirectional `[[home#^id\|⚑]]` + read-time status (`gem`)** |
| **2. Task destination** | Fixed `cash.md` only | Fixed `cash.md` only | `cash.md` default + 1-key pill switch (`kelly`, picker) | **`cash.md` default + 1-key switch (`gem`)** |
| **3. Keymaps** | `Ctrl+M` / `Ctrl+Alt+M` | `gm` / `gF` (`obsidian_vimrc.md`) | `Alt+M` / delegated `Alt+F` + `!` in Category Card | **`Alt+M` / delegated `Alt+F` + Category Card `!` (`gem` + lead macOS `event.code` fix)** |
| **4. Append to existing task** | Defer from v1 | Support (`-i`); clear Ready `[fresh::]`/`[keeps::]` on append | Support (`-a`); `Ctrl+Tab` mode toggle in card | **Support `-a` (`gem`) + Ready freshness reset & unedited-title update (`grk`)** |
| **5. Write transaction tier** | Scoped Git commit + pre/post `vault-sync` + request-ID receipt | Atomic CLI write (`bob bank flag`) | Uncommitted guarded write (`write_staged_files_guarded`, like `ack`) + Notice `[Undo]` | **Uncommitted guarded write like `bob bank ack` + preimages + guarded `[Undo]` (`gem` + `cdx` preimage rigor)** |
| **6. Unimported typed rows (no `^bank-hex`)** | Refuse exact group; separate capture draft to day heading | Refuse (`No bank id yet`) | Allow via line preimage; task links to day heading (`bank/YYYY-MM#Day`) | **Allow day-heading link fallback via `-i` preimage; never mint row IDs (`gem`)** |
| **7. Drawer name & link alias** | `- **Bank rows**` with minimal `Dec 18 · 1` alias | `- **Charges**` with `$amount` outside wikilink | `- **Flagged rows**` with `Day · $Amount · Payee` inside wikilink alias | **`- **Flagged rows**` + full context inside wikilink alias (`gem`)** |
| **8. Mixed inflow/outflow subtotals** | Separate `Selected debits` & `Selected credits`; never net | Separate `$X out · $Y in`; never net | Net when mixed | **Never net mixed rows: show `$X.XX out · +$Y.YY in` (`cdx` & `grk`)** |
| **9. Status-bar & staging feedback** | Inline month banner + Category Card count | `b` Walker Footer hint + off-family `b` selector dot | Floating bottom-right pill + `b` footer token (`b` dot untouched) | **Floating pill + gutter rail + `b` footer token; keep `b` dot strictly `bob walks` (`gem` + lead decision check)** |

### Key Evidence Behind the Resolutions

1. **Why bidirectional `[[<home>#^<id>|⚑]]` with read-time resolution beats task-only links (`cdx`) and close-time stripping (`grk`):**
   - `docs/bank.md` mandates bounded scans: *"The scan reads `bank.md` and `bank/*.md` only. It never scans the whole vault."* Task-only links (`cdx`) force `bob bank` to scan every task note in the vault to discover which bank rows have open follow-ups, and leave raw `bank/YYYY-MM.md` completely blank with plugins disabled. With `[[<home>#^<id>|⚑]]` on the row, `bob bank` reads `bank.md`, `bank/*.md`, and **only the 1–3 unique target notes** (including `done/...` archives) named by `|⚑` links — strictly `O(referenced notes)` with zero vault scan.
   - Close-time stripping (`grk`) breaks whenever a task is completed via raw Vim `rx`, mobile tap, or a project-cancel cascade (`decisions:project-cancel-takes-its-work`), and erases the permanent audit link between a statement charge and the resolved conversation. Read-time status derivation settles every row instantly on *any* task close path with zero bank-statement edits, while `src/native/collect_done/link_repair.rs` (`ALWAYS_EXCLUDED_NOTE_DIRECTORY_NAMES` in `src/native.rs:3-10` does **not** exclude `bank/`) and `bob-navigation-hotkeys/src/250-task-move.js` (`rewriteTaskMoveBlockLinks`) already rewrite `[[kelly#^flag-…|⚑]]` → `[[done/kelly_done#^flag-…|⚑]]` automatically on archive and move.
   - Hand-typed bare `⚑` / `!!` remain legal taskless margin marks; flagging a row that already carries bare `⚑` or `!!` upgrades that bare glyph in place to `[[<home>#^<id>|⚑]]` so no double flag is left behind.

2. **Why `Alt+M`, delegated `Alt+F`, and Category Card `!` win (with a lead-verified [macOS & capture-phase requirement](#obsidian-keymap-and-rendering-safeguards)):**
   - `Ctrl+M` (`cdx`) collides with `<CR>` in Vim/terminal muscle memory and collapses to `Mod+m` in `247-plugin-bank-category-card-ui.js:64`. `gm` / `gF` (`grk`) only exist in `obsidian_vimrc.md` Normal mode — unusable in Visual-line selection, non-Vim contexts, or inside the Category Card modal (where `[a-z0-9]` are category hotkeys and `q` is reserved by `decisions:q-and-ctrl-bracket-mirror-esc`).
   - **Lead source verification (`540-plugin-decay-picker-and-cancel.js:330-404` & `520-plugin-lane-links-and-review.js:337-460`):** `bob-navigation-hotkeys` *already* intercepts `Alt+F` in the `window`/`document` `keydown` **capture phase** (matching `event.code === "KeyF"` so macOS `Option+F` → `ƒ` works!) and routes to `refreshTaskFreshness`, which currently falls through on bank rows to `new Notice("Cursor is not on a task or Task Link")`. Adding a 6-line `api.bank` v3 `claimRowFlag(editor, view)` delegation there (only when `advance === false`, leaving `Ctrl+Alt+F` untouched, and running *after* `isObsidianTaskAtLine` / `parseLinkPickerTaskLink`) mirrors `task-status-cycler`'s exact `api.bank` v2 `claimRowClose` delegation for `Ctrl+Enter` (`192-bank-row-guard.js:250`).
   - Likewise, `Alt+M` and `Alt+Shift+M` must match `event.code === "KeyM"` when `event.altKey && !event.ctrlKey && !event.metaKey` (and `bankCategoryUiEventKey` in `247-plugin-bank-category-card-ui.js:58` must recognize `Alt+F` / `Alt+M` via `event.code` *before* its `Mod+${event.key}` fallback) so macOS `Option+M` never inserts `µ` into the editor.

3. **Why `- **Flagged rows**` puts `$amount` inside the wikilink alias and never nets mixed signs:**
   - Outside `bank/YYYY-MM.md` (which is protected by `BankDollarWidget`), Obsidian's MathJax parser pairs bare `$` characters across adjacent lines in `cash.md` and `kelly.md`. Placing `$4.79` *inside* `[[bank/2026-12#^bank-50e13897|Wed Dec 16 · $4.79 · Amazon Reta]]` keeps Obsidian's wikilink tokenizer ahead of MathJax while giving Bryan full context during morning `]s` review without clicking every link (`gem`).
   - Conversely, `cdx` and `grk` are right against `gem` on mixed-sign groups: a `$40.00` charge paired with a `+$12.00` partial refund (or `+$40.00` reversal) must render **`$40.00 out · +$12.00 in`**, never `$28.00 net` or `$0.00`.

4. **Why the off-family `b` dot in `[[ s w n b ]]` must stay untouched:**
   - Lead check against `glossary:walker-footer` and `decisions:idle-capture-mirrors-walk-attention`: the off-family `b` dot on the walker selector strictly reflects `bob walks` (`waiting rows > 0`). Overloading it for transient in-memory marks (`grk`) would violate that contract. Instead, a passive bottom-right staging pill in open bank notes (`gem`) keeps cross-month marks visible regardless of which walk family is active, while the `b` Walker Footer shows `⚑ N marked · Alt+F flag` in its own hint slot when `b` is selected.

## Recommended End-to-End Design

### Interaction and Keymap Contract

```mermaid
---
title: "How do suspicious bank rows reach morning review?"
accTitle: "Bank row marking, flagging, and review flow"
accDescr: "Category Card marking, editor marking, and direct Alt+F converge on the Bank Flag Card, which runs bob bank flag to link rows and create an unstamped NEW task."
config:
  layout: dagre
  flowchart:
    rankSpacing: 22
    nodeSpacing: 14
    wrappingWidth: 220
---
flowchart TD
  CAT["`**Category Card (!)**<br/>Stage row, keep filing`"]
  EDIT["`**Editor (Alt+M)**<br/>Stage across days or months`"]
  TRIG["`**Trigger (Alt+F)**<br/>Open Bank Flag Card`"]
  Q1{{"`**Any rows staged?**`"}}
  GRP["`**Load staged basket**<br/>All marked rows`"]
  ONE["`**Load cursor target**<br/>Current row or selection`"]
  CARD["`**Bank Flag Card**<br/>Title, home, new or append`"]
  WRITE["`**bob bank flag**<br/>Atomic write, clear marks`"]
  REV["`**Morning ]s review**<br/>Unstamped task enters NEW`"]
  DONE["`**Close or cancel task**<br/>Row chip settles to ✓ or ✕`"]

  CAT -->|"stages in memory"| TRIG
  EDIT -->|"stages in memory"| TRIG
  TRIG -->|"invokes"| Q1
  Q1 -->|Yes| GRP
  Q1 -->|No| ONE
  GRP --> CARD
  ONE --> CARD
  CARD ==>|"Enter commits"| WRITE
  WRITE -->|"no fresh stamp"| REV
  REV -.->|"zero bank rewrites"| DONE

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class CAT,EDIT,TRIG,GRP,ONE,CARD focus
  class Q1 decision
  class WRITE,REV,DONE outcome
```

*Caption:* Category Card marking (`!`), editor marking (`Alt+M`), and direct single-row flagging (`Alt+F`) all feed one Bank Flag Card and atomic `bob bank flag` write; omitting `[fresh::]` delivers the task to `NEW` in the morning `]s` review, and closing the task settles bank-row chips at read time with zero statement rewrites. *(Verified render: Mermaid CLI 12.0.0, 491.8 × 1010 px, 88.4% PDF fit.)*

| Surface | Gesture | Registered Command / Action | Exact Behavior |
| --- | --- | --- | --- |
| **Bank month editor** (`bank/YYYY-MM.md`, Normal / Visual / Insert) | **`Alt+M`** | `Bank: mark row for flagging` | Toggles cursor row in the per-session in-memory basket (no subprocess, no vault write). With Visual selection (`V`), toggles all selected bank rows; with Vim count (`N<Alt+M>`), marks cursor + next `N - 1` bank rows. Persists across tabs, days, and month notes. |
| **Bank notes** (`bank/YYYY-MM.md` or `bank.md`) | **`Alt+F`** *(delegated via `api.bank` v3, plus rebindable palette command)* | `Bank: flag rows` | If ≥ 1 row is staged, opens **Bank Flag Card** with the staged basket (even if cursor is currently on a heading or `bank.md`). If 0 rows are staged, loads the active Visual selection or the single bank row at cursor. |
| **Bank month editor** | **`Alt+Shift+M`** *(or pill `×`)* | `Bank: clear marked rows` | Clears all session marks with a quiet status notice. Bare `Esc` in the editor **never** clears marks (Vim Normal-mode safety). |
| **Category Card** (`Ctrl+Enter` walk) | **`!`** | Toggle mark on card row | Toggles current row in the session basket, updates card header (`⚑ 2 marked`), and **stays on the row** so a category letter still files and advances. |
| **Category Card** | **`Alt+F`** | Flag now from card | Opens Bank Flag Card as an in-card stage / modal over the staged set (or current card row if none staged), returning cleanly to filing afterward. |
| **Category Card End-of-Walk Summary** | **`Enter`** *(when marks > 0)* | Review marked rows | Opens Bank Flag Card pre-loaded with every row marked during the filing walk. |
| **Bank Flag Card** | **`Enter`** / **`Shift+Enter`** | Commit & stay / Commit & open | Runs `bob bank flag`, clears committed marks, stays at the current row with `[Open task]` + `[Undo]` Notice (`Enter`), or jumps to the task while recording a `<C-o>` return jump (`Shift+Enter`). |
| **Bank Flag Card** | **`Tab` / `Shift+Tab`** | Cycle fields & home pills | Moves focus cleanly: Title (pre-selected) → Destination pills (`cash`, `kelly` / recent flag homes, `Other…`) → Optional Note (`proseField` with `[[` completion) → Row remove (`×`) buttons. |
| **Bank Flag Card** | **`Ctrl+Tab`** *(when open flags > 0)* | Toggle `+ New task` / `↳ Add to existing` | Switches between creating a new flag task and appending to a chosen open flag task. |
| **Bank Flag Card** | **`Esc` / `Ctrl+[` / `q`** *(outside text inputs)* | Cancel layer | Closes the card with zero vault writes and **preserves all staged marks and draft title** (`decisions:q-and-ctrl-bracket-mirror-esc`). `q` types normally inside Title/Note text inputs; `Ctrl+[` always backs out. |

### Plain-Markdown Storage Contract

#### Bank Month Note

Side 1 (`bank/YYYY-MM.md`):

```markdown
- [x] $4.79 Amazon Reta [cat:: kids] [[kelly#^flag-ask-kelly-amazon|⚑]] — Ask Kelly? ^bank-50e13897
- [x] $48.77 Amazon Reta [cat:: groceries] [[kelly#^flag-ask-kelly-amazon|⚑]] ^bank-cc45c801
- [ ] $24.02 Amazon Reta [[kelly#^flag-ask-kelly-amazon|⚑]] ^bank-d1cbd02f
```

- **Canonical tail placement:** `- [ ] $AMOUNT Payee [cat:: k] [acct:: a] [[links]] [[<home>#^<flag-id>|⚑]] — note ^bank-id`.
- Placing `[[<home>#^<flag-id>|⚑]]` in the wikilink cluster *before* `— note` preserves `noteEditable === true` in `241o-plugin-bank-marks-model.js` and `246a-plugin-bank-note-write.js`, so Space-to-note on the Category Card continues working without splitting the note span.
- Every other byte on the row — `[ ]` vs. `[x]`, bold/sign/amount, payee, `[cat::]`, `[acct::]`, subscription/restaurant links, `— note`, trailing `^bank-<hex>`, and indented child bullets — stays byte-identical (`docs/bank.md` Ownership). If the row previously had a bare `⚑` or `!!`, that token is upgraded in place to `[[<home>#^<flag-id>|⚑]]`.

#### Destination Task Home

Side 2 (`cash.md` default, or `kelly.md`, etc.):

```markdown
- [ ] #task Ask Kelly about 3 Amazon Reta charges ($77.58) [created_at:: 2026-12-19T09:10] [created::2026-12-19] ^flag-a8c31f20
	- Check whether Friday's order split into three shipments
	- **Flagged rows**
		- [[bank/2026-12#^bank-50e13897|Wed Dec 16 · $4.79 · Amazon Reta]] — Ask Kelly?
		- [[bank/2026-12#^bank-cc45c801|Wed Dec 16 · $48.77 · Amazon Reta]]
		- [[bank/2026-12#^bank-d1cbd02f|Wed Dec 16 · $24.02 · Amazon Reta]]
```

- **Task line & review guarantee:** Inserted at the top of the open `## Tasks` Ready section in the destination area/project note using Bob's shared task birth helpers (`[created_at::]` + `[created::]` per `decisions:task-lines-carry-birth-and-close-minutes`, canonical layout via `canonicalize_new_task_block`). No `[fresh::]`, no `[scheduled::]`, no `#hide`, no Today link, and no materialized inherited `#off` (`decisions:off-clock-follows-tag-then-note-default`). Because it is an unstamped open `[ ] #task` in an area/project note, `bob freshness` immediately places it in the uncapped `NEW` commitment tier (`decisions:ready-is-freshness-gated`, `decisions:review-walk-is-tiered`, `decisions:recurring-occurrences-walk-when-due`).
- **Task block ID:** Collision-checked `^flag-<8-hex>` (verified unique across active vault notes and `done/` archives).
- **Anatomy compliance (`decisions:task-block-anatomy`, `decisions:drawers-keep-their-names`):** Optional context note sits in **Zone 4** (loose note bullet, unstamped in its birth minute, directly *above* non-`Notes` drawers); `- **Flagged rows**` sits in **Zone 5** (ordinary drawer holding plain link-led note bullets, ordered chronologically oldest-first with marking-order tie-break). If one charge in a 3-row group later needs its own bank-dispute lifecycle, Bob's existing `Ctrl+Shift+T` (Task Split) already splits any drawer note bullet into a standalone task.
- **Privacy boundary:** Only sanitized vault row fields (`date`, formatted `cents`, `payee`, and user-authored `note`) enter generated titles and link aliases — never raw QFX `MEMO`/`NAME` strings, account numbers, or `FITID`s.
- **Typed rows without `^bank-<hex>`:** On the rare unimported typed row, `[[<home>#^<flag-id>|⚑]]` still writes to the row tail (preserved when `bob bank import` later runs `plan_append_id`), while the drawer bullet links to the canonical [day heading](#figure-row-or-day) (`[[bank/2026-12#Wed Dec 16|Wed Dec 16 · $12.50 · Corner Cafe]] — awaiting import`).
- **Append semantics ([`-a <home#^id>`](#bank-flag-cli-command)):** Appends new bullet(s) into `- **Flagged rows**` (refusing rows already linked to that task). If the task's title still matches the deterministic generated title of its prior rows, updates the count/amount in the title; hand-edited titles stay untouched. If the target task is Ready (`[ ]`), unscheduled, and already stamped `[fresh::]`, strips `[fresh::]` and `[keeps::]` so the updated conversation re-enters `NEW`; `Next` (`[*]`) and `In Progress` (`[/]`) tasks keep their sticky lanes (`decisions:task-lanes-are-sticky`).

[The morning-review routing diagram](#figure-morning-review) traces the proposed branching between new tasks and appends, showing which lanes stay intact, which reach `NEW`, and what blocks an append.

<div id="figure-morning-review">

```mermaid
---
title: "When would a flag task enter NEW?"
accTitle: "When would a flag task enter NEW?"
accDescr: "In the proposed design, a new task enters morning review. An expanded Ready task can re-enter NEW, while Next and In Progress tasks keep their lanes."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 245
---
flowchart TD
  MODE{{"`**New task or append?**`"}}
  BIRTH["`**New Ready task**<br/>No freshness stamp`"]
  BLOCK{{"`**Task closed or link exists?**`"}}
  STOP["`**Append refused**<br/>Nothing changes`"]
  LANE{{"`**Which task state?**`"}}
  CLEAR["`**Reset review**<br/>Clear freshness and keeps`"]
  STAY["`**Stay in lane**<br/>Add the rows`"]
  NEW["`**NEW**<br/>Morning review`"]
  MODE -.->|"New"| BIRTH
  MODE -.->|"Append"| BLOCK
  BLOCK -.->|"Yes"| STOP
  BLOCK -.->|"No"| LANE
  LANE -.->|"Ready, stamped<br/>and unscheduled"| CLEAR
  LANE -.->|"Next or<br/>In Progress"| STAY
  BIRTH -.->|"Enters"| NEW
  CLEAR -.->|"Re-enters"| NEW
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class MODE,BLOCK,LANE decision
  class STOP,STAY muted
  class BIRTH,CLEAR,NEW outcome
  class MODE,BLOCK,LANE,STOP,STAY,BIRTH,CLEAR,NEW proposed
```

_New tasks enter NEW, and adding rows to a stamped, unscheduled Ready task returns it to that morning review queue._

</div>

### Visual Craft and Surface Behavior

Bob's bank aesthetic is calm, statement-like, and tabular (`bob-ledger-tools/styles.css`): outflows wear neutral body ink, inflows wear green `+`, and attention/waiting/flag states wear **warm amber (`--text-warning`)** — never alarm red — with text and shape always carrying meaning alongside color.

1. **Staged Rows in `bank/YYYY-MM.md` (Transient Session Basket):**
   - **2px warm amber left gutter rail** + subtle `7%` `--text-warning` wash, overriding the `0.72` acknowledged row opacity while marked so `[x]` rows read crisply.
   - **Cursor-line permanence:** Unlike amount/category chips (which reveal raw Markdown on the active cursor line), the gutter rail **must stay visible on the cursor line** so pressing `Alt+M` gives instant visual confirmation under the caret.
   - **Inline ordinal pill** (off cursor line): `⚑ staged` for 1 mark, or `⚑ 1/3`, `⚑ 2/3`, `⚑ 3/3` in marking order to disambiguate identical same-day charges.

2. **Passive Floating Staging Pill & Walker Footer (Shown Only When Marks > 0):**
   - Inside open `bank/YYYY-MM.md` and `bank.md` leaves, a compact bottom-right floating bar (matching Section Map's non-focus-stealing surface):
     `⚑ 3 marked · $77.58 out (2 months)   [ Alt+F Flag ]  [ × ]`
     Clicking the count expands/collapses the staged row list so marks from another month are never hidden surprises.
   - When walker family `b` is active in the status bar (`125-bank-walker-footer.js`), the hint slot shows `⚑ 3 marked · Alt+F flag`. The `[[ s w n b ]]` selector's off-family `b` dot remains strictly `waiting > 0`.

3. **The Bank Flag Card (`bob-key-card` Family):**
   ```text
   ┌──────────────────────────────────────────────────────────────────────┐
   │  ⚑ Flag for follow-up                         3 rows · $77.58 out    │
   │  ──────────────────────────────────────────────────────────────────  │
   │  ①  Wed Dec 16    $4.79   Amazon Reta — Ask Kelly?    Checking   ×   │
   │  ②  Wed Dec 16   $48.77   Amazon Reta                 Checking   ×   │
   │  ③  Wed Dec 16   $24.02   Amazon Reta                 Checking   ×   │
   │  ──────────────────────────────────────────────────────────────────  │
   │  Mode    (● + New task)   (○ ↳ Add to existing · 1)                  │
   │  Title   [ Ask Kelly? — 3 Amazon Reta charges ($77.58)            ]  │
   │  Home    (● cash)   (○ kelly)   [ Other… ]     → NEW in ]s review    │
   │  Note    [ Optional context… (supports [[ links)                  ]  │
   │  ──────────────────────────────────────────────────────────────────  │
   │  ↵ flag · ⇧↵ flag & open · ⇥ home · ⌃⇥ existing · esc keep marks     │
   └──────────────────────────────────────────────────────────────────────┘
   ```
   - **Smart pre-selected default titles** (typing replaces immediately; `Enter` accepts):
     - *1 row, no note:* `Look into $48.77 Amazon Reta (Dec 16)`
     - *1 row, with row note `Ask Kelly?`:* `Ask Kelly? — $48.77 Amazon Reta (Dec 16)`
     - *N rows, single payee:* `Look into 3 Amazon Reta charges ($77.58)` (prefixed with shared row note if all noted rows share one note; uses `deposits` for pure inflows and `$40.00 out, +$12.00 in` for mixed signs — never netted)
     - *N rows, mixed payees:* `Look into 3 bank transactions ($77.58)`
   - Removing rows via `×` updates the header and generated title live (unless the user already edited the title); removing the last row disables submit without silently falling back to the cursor row.

4. **State-Aware Live Flag Chips on Bank Rows (`241o` / `241p` / `241q`):**
   Replaces `[[<home>#^<id>|⚑]]` in Live Preview (off cursor line) and Reading View, modeled directly on `BankSubscriptionChipWidget`:

   | Target Task State | Rendered Bank-Row Chip | Visual Weight | Tooltip & Click Action |
   | --- | --- | --- | --- |
   | **Open** (`[ ]`, `[*]`, `[/]`, `[?]`) | **`⚑ Ask Kelly…`** *(≤ 18 chars)* | Warm amber pill (`--text-warning`) | Full title · lane/freshness (`Ready · NEW`) · `<home>.md` · `3 rows · $77.58` · Click jumps to task (`⌘`-click new tab) |
   | **Done** (`[x]` / `[X]`, active or `done/`) | **`⚑ ✓`** | Quiet muted pill (`--text-faint`) | `✓ Resolved · <title> · <home>` · Click opens resolved task history |
   | **Cancelled** (`[-]`, active or `done/`) | **`⚑ ✕`** | Quiet muted pill (`--text-faint`) | `✕ Cancelled · <title> · <home>` · Click opens cancelled task history |
   | **Missing target** | **`⚑ missing?`** | Dashed warning pill | `Flag task not found at <home>#^<id> — run bob bank check` |
   | **Bare manual `⚑` / `!!`** | **`⚑`** | Amber glyph pill | `Manual flag (no task) — press Alt+F to create a follow-up task` |

5. **Month Card & Queue Card Integration:**
   - **Month Card (`241m-plugin-bank-cards.js`):** Turn the static `N flagged` pill into an interactive button (matching `N waiting`) counting **actively flagged** rows (bare `⚑`/`!!` + open/missing flag tasks); clicking jumps to the oldest active flagged row in that month.
   - **Queue Card (`bank.md`):** Displays the compact live flag chip beside subscription chips on waiting rows.

### CLI and Cross-Plugin Technical Contract

#### Bank Flag CLI Command

`bob bank flag` (`cli_rules.md` compliant) is placed alphabetically under `bob bank` (`ack`, `check`, `config`, `ensure`, **`flag`**, `import`, `list`, `report`, `subscriptions`); every public long option has a short alias:

```text
bob bank flag [ID...] [-a TASK] [-b DIR] [-d] [-f human|json] [-i FILE] [-n NOTE] [-r HOME] [-t TITLE]
```

- `ID...`: Bank row IDs (`^bank-hex`, `bank-hex`, or `hex`) or `bank/YYYY-MM.md:LINE` selectors for typed ID-less rows.
- `-a, --append TASK`: Append rows to an existing open task (`<home>#^<id>`). Mutually exclusive with `-r` and `-t`.
- `-b, --bob-dir DIR`: Vault root override.
- `-d, --dry-run`: Pure planner unified-diff preview; no lock, no file writes.
- `-f, --format human|json`: Output format.
- `-i, --input FILE`: Versioned JSON request envelope (`-` reads stdin) used by Obsidian to pass free-text title/note and exact per-row preimages (`path`, `line`, `line_text`, `bank_id`) plus optional destination `expect` hash off `argv`.
- `-n, --note TEXT`: Optional context note bullet (Zone 4).
- `-r, --route HOME`: Destination task home (default: `bank.md` `parent` target, `cash`; refuses `bank.md` with `bank_holds_no_tasks`, daily notes, notebooks, albums, prose, and `root.md`).
- `-t, --title TEXT`: Explicit task title (sanitized single-line; rejects injected newlines, `#hide`, inline fields, or trailing block IDs; defaults to smart title generator when omitted).
- **Exit codes:** `0` success / dry-run; `2` semantic or preimage refusal (unknown/duplicate bank ID, stale preimage, invalid route, closed append target, already linked to target task — changes zero bytes); `1` runtime/lock/I/O error.
- **Transaction tier:** Guarded multi-file write via `write_staged_files_guarded` under the shared vault lock (identical to `bob bank ack`), with post-parse round-trip verification of both the destination task block and every touched bank month note, plus [automatic rollback on failure](#figure-guarded-flag-write). No slow Git commit or network sync on interactive apply (`vault-sync` carries it).

#### Obsidian Save and Reload With Guarded Undo

1. Flush `view.save()` on open Markdown editors for any touched bank month notes and destination note before spawning `bob bank flag -i - -f json`; detect divergent panes cleanly.
2. Clear session marks on `ok: true`, suppress editor undo pollution via `182-reload-history.js`, call `apiBankInvalidate("flag")`, and show:
   `⚑ Flagged 3 rows ($77.58 out) → kelly.md   [Open task]  [Undo]`
   `[Undo]` verifies current postimages on every touched file and restores exact preimages (matching `bob task merge` / `bob task relate`).
3. Extend `bob-ledger-tools` `api.bank` to `version: 3` with `claimRowFlag(editor, view)`, `toggleRowFlagMark(editor, view)`, and `stagedFlagSummary()`.
4. Mobile refuses write commands cleanly (`"Bank flagging requires desktop bob"`), while Reading/Live Preview flag chips render read-only from `metadataCache`.

[The guarded-write lifecycle diagram](#figure-guarded-flag-write) maps the proposed sequence from preimage checks and vault-locked verification through automatic rollback on failure or postimage-checked `[Undo]` after success.

<div id="figure-guarded-flag-write">

```mermaid
---
title: "How would Bob protect edits during flagging?"
accTitle: "How would Bob protect edits during flagging?"
accDescr: "The proposal checks saved rows, rolls back a failed write, and offers Undo after success. Undo checks every touched file before restoring earlier contents."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 245
---
flowchart TD
  CHECK{{"`**Row text unchanged?**`"}}
  REFUSE["`**Refuse stale request**<br/>No flag edits`"]
  WRITE["`**Write under vault lock**<br/>Task and statement together`"]
  VERIFY{{"`**All edits verified?**`"}}
  ROLL["`**Automatic rollback**<br/>Restore original files`"]
  OK["`**Success**<br/>Clear marks and offer Undo`"]
  GUARD["`**Check all touched files**<br/>Compare with saved versions`"]
  RESTORE["`**Undo**<br/>Restore original files`"]
  CHECK -.->|"No"| REFUSE
  CHECK -.->|"Yes"| WRITE
  WRITE -.->|"Verify all edited notes"| VERIFY
  VERIFY -.->|"No"| ROLL
  VERIFY -.->|"Yes"| OK
  OK -.->|"If Undo is chosen"| GUARD
  GUARD -.->|"All files match"| RESTORE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class CHECK,VERIFY decision
  class WRITE,OK,GUARD,RESTORE outcome
  class REFUSE,ROLL risk
  class CHECK,VERIFY,WRITE,OK,GUARD,RESTORE,REFUSE,ROLL proposed
```

_After the editor saves open notes, Bob would reject stale requests, roll back failed writes, and check every file before Undo._

</div>

#### Additive Read and Lint Contracts

- **Shared row JSON (`list`, `report`, `import`, preserving `schema_version: 1`):**
  - Add `flag_tasks: [{ target, path, id, status, title }]` (`[]` when none; `status` is `"open" | "done" | "cancelled" | "missing"`), resolved by reading **only** the distinct target note paths referenced by `|⚑` links across `bank/*.md` (supporting both active notes and `done/...` archive paths).
  - Keep `flagged: bool` = `true` iff the row has bare `⚑`/`!!` **or** ≥ 1 `flag_tasks` entry with `status` in `{"open", "missing"}` (so resolved `"done"` / `"cancelled"` inquiries automatically clear active flag counts in `report` and Month Cards!).
- **`bob bank list -F, --flagged`:** Lists actively flagged rows oldest-first across months (analogous to default waiting queue and `-a` all rows).
- **`bob bank check`:**
  - `bank_flagged` (`info`): Emitted for bare `⚑`/`!!` rows and open `flag_tasks` (omitted once `"done"` or `"cancelled"`).
  - `bank_flag_task_missing` (`warning`): Emitted when `[[<home>#^<id>|⚑]]` cannot resolve its target note or `#^<id>` block.
  - `docs/bank.md` **Ownership** section updated to document `bob bank flag` alongside `ack` and `import` ID-append as the third bounded machine edit on bank rows.

## Nine Codebase Traps and Mandatory Safeguards

Planning (`research.9s.plan`) must account for these nine verified codebase traps:

### Bank Data and CLI Safeguards

1. **Learned-link pollution in `bob bank import` (`src/native/bank/import_plan.rs:970-989`):** `Planner::filtered_learned` currently strips only `is_subscription_link`. Without updating `filtered_learned` to also exclude block links (`#^`) and `|⚑` flag links, flagging one Amazon row would copy `[[kelly#^flag-…|⚑]]` onto every future Amazon import.
2. **Parser `|⚑` recognition (`src/native/bank/grammar.rs:375-395` & `241o-plugin-bank-marks-model.js:90-108`):** Both Rust `parse_row_tail` and JS `bankParseRowTail` consume `[[...]]` before checking for `⚑`. Extract `|⚑` wikilinks into `flag_links` while keeping `links` backwards-compatible and placing insertions before `— note` so `noteEditable` stays `true`.
3. **Bounded `done/` archive resolution without vault scans:** After `bob task archive` rewrites `[[kelly#^flag-…|⚑]]` → `[[done/kelly_done#^flag-…|⚑]]`, `bob bank`'s target-task resolver must resolve direct vault-relative `<target>.md` paths first (including `done/*_done.md`) via `O(1)` file reads, invoking `NoteIndex` stem lookup only when a short stem has no direct `<target>.md` file.
4. **Duplicate `^bank-<hex>` ID map overwrite (`src/native/bank/ack.rs:54-58`):** `ack::plan_ack` indexes rows with a single-value `HashMap`, silently dropping duplicate IDs. `bob bank flag` must index `normalized_id -> Vec<&BankRow>` and refuse with `bank_id_duplicate` (exit 2) if an ID resolves to > 1 row across `bank/*.md`, and reconcile JS's case-insensitive `BANK_ACK_ID_RE` against Rust's lowercase `bank-` prefix rule.
5. **Typed-row ID append safety (`src/native/bank/month.rs:462-482`):** `plan_append_id` appends ` ^bank-<hex>` to the end of a matched typed row. Never mint a synthetic trailing block ID on an unimported bank row; use a day-heading link on the task drawer bullet instead.

[The row-target resolution diagram](#figure-row-or-day) traces the proposed branches for unique row-ID links, day-heading links on verified typed rows, and refusals on unknown or duplicate IDs or stale text.

<div id="figure-row-or-day">

```mermaid
---
title: "Where would a bank flag task link back?"
accTitle: "Where would a bank flag task link back?"
accDescr: "The proposed task links to a unique bank row by ID or to its day heading for a verified typed row. Stale text and ambiguous or unknown IDs stop the write."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 16
    wrappingWidth: 210
---
flowchart TD
  SEL{{"`**How is the row identified?**`"}}
  ID{{"`**How many ID matches?**`"}}
  LINE{{"`**Row text unchanged?**`"}}
  ROW["`**Link to row**<br/>Use its block ID`"]
  DAY["`**Link to day heading**<br/>No new ID`"]
  STOP["`**Refuse the write**<br/>No files change`"]
  SEL -.->|"Bank row ID"| ID
  SEL -.->|"Typed row without ID<br/>Use file and line"| LINE
  ID -.->|"One"| ROW
  ID -.->|"None or several"| STOP
  LINE -.->|"No, stale text"| STOP
  LINE -.->|"Yes"| DAY
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class SEL,ID,LINE decision
  class ROW,DAY outcome
  class STOP risk
  class SEL,ID,LINE,ROW,DAY,STOP proposed
```

_A unique ID points to the exact row, while a verified row awaiting import gets a day link without a new ID._

</div>

### Obsidian Keymap and Rendering Safeguards

1. **Capture-phase `Alt+F` interception in `bob-navigation-hotkeys` (`540-plugin-decay-picker-and-cancel.js:330-404` & `520-plugin-lane-links-and-review.js:458`):** `bob-navigation-hotkeys` intercepts `Alt+F` on `window`/`document` in capture phase before normal Obsidian hotkeys fire. `refreshTaskFreshness` (when `advance === false`) must delegate non-task lines in `bank/YYYY-MM.md` and `bank.md` to `api.bank.claimRowFlag(editor, view)` before emitting `"Cursor is not on a task or Task Link"`.
2. **macOS `Option`-key character translation & `Mod+` collapse (`247-plugin-bank-category-card-ui.js:58-67`):** On macOS, `Option+M` produces `event.key = "µ"` (`event.code = "KeyM"`) and `Option+F` produces `"ƒ"` (`event.code = "KeyF"`), while `bankCategoryUiEventKey` collapses any single-char modified key to `Mod+${event.key}`. Match physical `event.code` (`KeyM`, `KeyF`) with exact modifier checks (`altKey && !ctrlKey && !metaKey`) in both the editor key handler and `bankCategoryUiEventKey`.
3. **Live Preview double-ring collision (`284-plugin-task-link-marks.js:498-535` & `285-plugin-task-link-marks-reading.js`):** `task-link-marks` prepends a task-status circle `◯` onto every `#^` task block link, including lines in `bank/YYYY-MM.md`. Skip `|⚑` links on bank month rows while bank marks are enabled so rows render one clean Flag Chip instead of `◯` + chip (falling back to `◯` when `Toggle bank marks` is off).
4. **MathJax `$` pairing in task homes:** Keep dollar amounts inside wikilink aliases (`[[bank/2026-12#^bank-...|Wed Dec 16 · $4.79 · Payee]]`) and emit at most one total in the task title so MathJax never pairs `$` across bullets in `cash.md` or `kelly.md`.

## Open Questions and Recommended Defaults

Every preference call below has a concrete recommended default so `research.9s.plan` can produce an executable implementation plan immediately:

| Open Question | Options Considered | **Recommended Default for Plan** | Why |
| --- | --- | --- | --- |
| **1. Primary editor trigger key** | A. `Alt+F` on bank notes via `api.bank` v3 delegation + palette command<br/>B. Standalone `Alt+Shift+F` only<br/>C. `gm` / `gF` in `obsidian_vimrc.md` | **Option A: `Alt+F` delegated on bank notes** (with `Alt+M` to mark, `Alt+Shift+M` to clear, `!` in Category Card, and rebindable palette commands) | Pairs mnemonically with `Alt+M`, reuses `bob-navigation-hotkeys`'s existing macOS-safe `KeyF` capture listener on lines where `Alt+F` currently errors, and follows `Ctrl+Enter`'s `api.bank` v2 precedent. |
| **2. Drawer title on the flag task** | A. `- **Flagged rows**`<br/>B. `- **Bank rows**`<br/>C. `- **Charges**` | **Option A: `- **Flagged rows**`** | Accurate for inflows, refunds, and fees (unlike `Charges`) and states *why* the rows are attached (unlike generic `Bank rows`). |
| **3. Default destination home memory** | A. Always default to `cash` (`bank.md`'s parent), with `kelly` & recent flag homes one `Tab` away<br/>B. Remember last-used destination across sessions | **Option A: Fixed `cash` default + recent-home quick pills (`kelly` pinned when present)** | Pressing `Enter` immediately is always deterministic (`decisions:bank-hub-is-path-canonical-never-area`), while `kelly.md` stays one `Tab` press away. |
| **4. Default mode when open flag tasks exist** | A. Default to `+ New task` (`Ctrl+Tab` switches to `↳ Add to existing`)<br/>B. Default to `Add to existing` whenever any inquiry is open | **Option A: Default to `+ New task`** (`Ctrl+Tab` to append) | Prevents accidentally merging a new Wells Fargo dispute into an unrelated open "Ask Kelly" task on fast `Enter`. |
| **5. Overlapping row already in an open inquiry** | A. Warn on the row in the Flag Card; refuse duplicate link to the *same* task, allow creating a separate second inquiry only if confirmed<br/>B. Hard-refuse marking any already-flagged row | **Option A: Refuse duplicate link to the same task; warn in Flag Card when a row already has an open inquiry (offering `Open existing` or `Remove from basket`)** | Prevents accidental double-flagging while never trapping a row if two separate follow-ups (e.g., ask Kelly *and* call bank) are genuinely needed. |
| **6. Bare manual `⚑` / `!!` rows** | A. Keep valid as taskless manual annotations; upgrade in place to `[[home#^id\|⚑]]` only when explicitly flagged<br/>B. Auto-sweep all bare `⚑` rows into tasks | **Option A: Preserve bare `⚑` / `!!` until explicitly flagged** | Zero bare flags exist today, and hand-typed margin glyphs should never turn into commitments without user confirmation. |

## Recommended Implementation Slices and Acceptance Gates

1. **Slice 1 — Rust Core, Grammar, Import Guard & CLI (`bob-cli`):**
   - Fix `import_plan.rs` [`filtered_learned`](#bank-data-and-cli-safeguards) to exclude `#^` block links and `|⚑` flag links (with an Amazon repeat-import regression test).
   - Extend `bank/grammar.rs` for `|⚑` `flag_links`, add bounded target-task status resolution (`open`, `done`, `cancelled`, `missing` across active notes and `done/`), add `flag_tasks[]` + active `flagged` semantics to row JSON, add `bob bank list -F/--flagged`, and add `bank_flag_task_missing` to `bob bank check`.
   - Implement [`bob bank flag`](#bank-flag-cli-command) (`src/native/bank/flag.rs` + `cli.rs`) supporting new tasks, `-a/--append` (with Ready `[fresh::]`/`[keeps::]` reset and unedited-title update), typed-row day-heading links, duplicate-ID list refusal, `-d` unified diffs, `-i` preimage JSON envelope, round-trip re-parse verification, and `write_staged_files_guarded` atomic rollback.
2. **Slice 2 — Session Basket, Bank Flag Card & Live Flag Chips (`bob-ledger-tools`):**
   - Per-session mark store (keyed by normalized `bank_id` or `path + line_text` for typed rows, surviving category/note edits), `Alt+M` / `Alt+Shift+M` with `event.code === "KeyM"`, cursor-persistent amber gutter rail + ordinal pills, and floating bottom-right staging bar.
   - [`BankFlagCardModal`](#visual-craft-and-surface-behavior) (`bob-key-card` shell, non-netted smart titles, `cash` + recent `kelly` + picker pills, `+ New` / `↳ Add to existing`, `proseField` note input, `Esc` / `Ctrl+[` / `q` close parity, editor save-flush, `182-reload-history.js` guard, and [postimage-verified `[Undo]` Notice](#obsidian-save-and-reload-with-guarded-undo)).
   - State-aware `BankFlagChipWidget` in Live Preview and Reading (`241o`/`241p`/`241q`) + `|⚑` exclusion in `284`/`285` `task-link-marks`.
3. **Slice 3 — Category Card, `api.bank` v3 Delegation & Cards (`bob-ledger-tools`, `bob-navigation-hotkeys`):**
   - Category Card `!` mark toggle (with `event.code`-aware `Alt+F` in `bankCategoryUiEventKey`) and end-of-walk summary handoff.
   - `api.bank` v3 (`claimRowFlag`, `toggleRowFlagMark`, `stagedFlagSummary`) + [`Alt+F` bank-note delegation](#obsidian-keymap-and-rendering-safeguards) in `bob-navigation-hotkeys` (`520-plugin-lane-links-and-review.js`).
   - Interactive Month Card `N flagged` button, Queue Card chips, and `b` Walker Footer `⚑ N marked` hint token.
4. **Slice 4 — Documentation & End-to-End Verification (`bob-cli` & `bob-plugins`):**
   - Update `docs/bank.md` (Commands, Row grammar, Ownership, Findings, JSON), `docs/guides/acknowledge-bank-transactions.md`, generated CLI reference (`just docs-gen`), and `bob-plugins/docs/` (`npm run docs:check`), plus a decision record via `/sase_memory_write` if requested during planning.
   - **End-to-end release gates:**
     1. *Multi-month & identical-row group:* Mark two identical same-day charges (one `[x]`, one `[ ]`) plus one prior-month charge across editor and Category Card `!`; file one row after marking; commit via `Alt+F` → `Enter` into `kelly.md`; verify `bob freshness list -f json` reports `tier: "new"`, row checkboxes/categories/notes/journal stay byte-identical, and a subsequent simulated QFX import for the same merchant inherits **no** `|⚑` link.
     2. *Lifecycle & archive:* Complete `[x]` and cancel `[-]` flag tasks; verify `bob bank report` active `flagged` drops to `0` with zero writes to `bank/YYYY-MM.md`, chips settle to `⚑ ✓` / `⚑ ✕`, and `bob task archive` + `Ctrl+Shift+M` rewrite `[[…#^flag-…|⚑]]` cleanly while keeping status resolved.
     3. *Safety & platform parity:* Test duplicate `^bank-` IDs, 12-hex IDs, typed ID-less rows, dirty/divergent editor panes, `[Undo]` preimage restore, Vim Normal/Visual/Insert modes, macOS `Option+M`/`Option+F` (`event.code` `KeyM`/`KeyF`), category hotkey `m`/`f` non-collision, and `Esc`/`Ctrl+[`/`q` modal layering.
