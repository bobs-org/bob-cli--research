# Task relation label descriptions: critique, design, and recommendation

*Independent research report (`gem`) for bead `bob-cli-15m` (`bob.md#^relation-label-descs`), 2026-12-23.*

## Executive summary & verdict

**Verdict: Build — with six explicit adjustments (A1–A6) to the raw requirement.**

Requiring a short, plain-English description on every reusable task relation label is a **strong, well-timed idea**. A live census of Bryan's vault (`bob relations list -a -f json`) shows **527 labelled links across 17 labels**, of which **10 visible labels account for 98.7% (520/527) of all uses**. Those 10 labels cluster into tight semantic pairs whose configured effect badges are identical:

- **Three `complete_labels` (all `✓ completes · ⛓ moves dependents`):** `implemented by` (321), `verified by` (20), `extended by` (9)
- **Two `cancel_labels` (both `⊘ cancels · ⛓ moves dependents`) plus merge:** `superseded by` (76), `duplicate of` (8), alongside `merged into` (26, `⤵ merges`)
- **Three inert labels (all `Links only`):** `inspired by` (53), `notes from` (2), `idea for` (1) — where source→target directionality (`S — idea for → T` vs `S — inspired by → T`) is easy to invert

Effect pills tell you *what Bob will do to the task*; only a one-sentence boundary test tells Bryan — and SASE agents reading `bob relations -f json` / `capture-complete` — *which label qualifies*. This directly extends Bob's December 2026 "Described Catalogs" pattern (`decisions:album-choices-carry-descriptions`, `decisions:album-fields-carry-descriptions`, and `capture.tags` descriptions).

However, implementing `"requiring that all task relation labels have a description"` literally would break one-off `||` labels, risk damaging historical Markdown / reconcile, and bloat dense inline chips. The recommended solution pairs:

1. **Storage:** Extend the existing vault-synced per-host journal (`.bob/relations/<host>.jsonl`, `decisions:relation-label-prefs-live-in-per-host-journal`) with a `v: 1` `relation_label.describe` event, rather than splitting descriptions into `~/.config/bob/config.yml` or introducing a conflict-prone shared YAML file.
2. **Enforcement:** Require a description (1–140 chars, single-line plain text) whenever authoring a **brand-new visible label** or **unhiding an undescribed hidden label**. Keep plain links, `||` one-offs, and already-hidden legacy labels **exempt**; keep existing/hand-edited Markdown and `bob task reconcile` **non-blocking (warn + repair)**; give reserved `recurred from` / `recurred to` a built-in read-only description.
3. **Interactive UX:** Never dead-end interactive authoring. In both **Bob Mac Capture** (`RelationLabelPromptCard`) and **Obsidian** (`bob-navigation-hotkeys`), pressing `↵` on a brand-new visible label flows straight into an inline **Describe** mode inside the same card (with `⌃D` as an instant one-off escape hatch), and `⌃⇧D` edits any label's description in place.
4. **Two-tier display rule across all surfaces:** Full two-line rows (*label + mechanics on line 1, muted description directly beneath on line 2*) wherever the user **chooses, compares, or manages** labels; hover tooltips + `aria-description` (zero line-height change) on compact inline chips, picker badges, and preview rows.

---

## 1. Live vault census & current architecture facts

All facts below were verified directly against `bob-cli` (this checkout), `bob-plugins`, `bob-mac-capture`, `~/.config/bob/config.yml`, `~/bob/.bob/relations/*.jsonl`, and `bob relations list -a -f json` on 2026-12-23.

### 1.1 Live relation-label inventory (`bob relations list -a`)

| Category | Label | Links | Effect / Policy (`config.yml`) | Inverse | Notes |
| --- | --- | ---: | --- | --- | --- |
| Visible (effect) | `implemented by` | 321 | `complete_labels`, `dependents: move` | `implements` | 60.9% of all labelled links |
| Visible (effect) | `superseded by` | 76 | `cancel_labels`, `dependents: move` | `supersedes` | Same badge as `duplicate of` |
| Visible (inert) | `inspired by` | 53 | *(none — not in `config.yml`)* | `inspires` | Largest unconfigured label |
| Visible (effect) | `merged into` | 26 | `merge_labels` | `merged from` | Folds notes & cancels source |
| Visible (effect) | `verified by` | 20 | `complete_labels`, `dependents: move` | `verifies` | Same badge as `implemented by` |
| Visible (effect) | `extended by` | 9 | `complete_labels`, `dependents: move` | `extends` | Same badge as `implemented by` |
| Visible (effect) | `duplicate of` | 8 | `cancel_labels`, `dependents: move` | `duplicated by` | Same badge as `superseded by` |
| Visible (effect) | `starts after` | 4 | `successor_labels` | `starts before` | Soft successor offer |
| Visible (inert) | `notes from` | 2 | *(none — not in `config.yml`)* | — | Unconfigured |
| Visible (inert) | `idea for` | 1 | *(none — not in `config.yml`)* | — | Renamed 3× inline in Obsidian (`2026-10-29`) |
| Reserved chain | `recurred from` | 1 | System-reserved (`is_chain_label`) | `recurred to` | Hidden from suggestions; cannot carry effects |
| Hidden (6 legacy/one-off) | `A future notes integration maybe?`, `Obsoletes?`, `picks out good hard-drive`, `polishes`, `spec.md comment was inspired by`, `Verify by setting theme to WRITE` | 6 (1 each) | *(none)* | — | Explicitly hidden via `.bob/relations/*.jsonl` across Oct–Nov 2026 |

**Total:** 17 labels, 527 links; **10 visible labels** hold **520/527 (98.7%)** of all uses.

### 1.2 Verified codebase & compatibility findings

1. **Putting `description:` inside existing `config.yml` effect lists breaks all old parsers.**
   - `bob-cli` (`src/native/config/relations.rs:318-334`), `bob-navigation-hotkeys` (`src/022-relations-close-labels.js:221-235`), and `task-status-cycler` (`src/089e-successor-relation-policy.js`) all reject unknown mapping keys inside `cancel_labels` / `complete_labels` / `merge_labels` / `successor_labels` and **skip the entire entry** (silently stripping its effect).
   - `bob-ledger-tools` (`src/320-plan-lane-and-config.js:483-486`) filters `relations.successor_labels` strictly by `typeof label === "string"`, so turning a string into a mapping breaks keep-moving marks on older plugin installs.
2. **Existing `.bob/relations/<host>.jsonl` journal architecture is already shared across all surfaces.**
   - Three small files exist in Bryan's vault today (`apollo.jsonl`, `kellys-macbook-pro-local.jsonl`, `kellys-mbp.jsonl`; ~2.1 KB total), synced via Git with `.bob/relations/*.jsonl merge=union`.
   - `bob-cli` (`src/native/relation_labels/journal.rs`, `src/native/pref_journal/mod.rs`) is the sole writer under `bob_sync.lock` (`O_APPEND`).
   - `bob-ledger-tools` (`src/147-relation-label-model.js`, `src/172-plugin-relation-labels.js`) already reads and folds `.bob/relations/*.jsonl` via `app.vault.adapter` (working on **both desktop and mobile Obsidian** — unlike `~/.config/bob/config.yml`, which relies on desktop-only Node `fs`) and watches vault events to publish `api.relationLabels`.
   - **Rollout trap verified:** Both `journal.rs:235` and `147-relation-label-model.js:139` treat an unrecognized `kind` in `.bob/relations/*.jsonl` as a malformed line and emit a bounded non-fatal warning (`skipping malformed relation journal line`, capped at 8). Older binaries still apply all `hide`/`unhide`/`rename` events cleanly, so upgrading hosts before writing the first `relation_label.describe` event keeps logs warning-free (identical to the all-hosts upgrade gate in `decisions:album-choices-carry-descriptions`).
3. **Subtle Rust/JS divergence found in journal-only keys (must be aligned by vectors):**
   - `src/native/relation_labels/mod.rs:113` (`add_journal_only_keys`) inserts *every* key present in `prefs.by_key` at `count: 0`, whereas `bob-ledger-tools/src/147-relation-label-model.js:75` inserts only keys where `pref.hidden === true`. Until now, those matched because only `hide`/`unhide` wrote keys. With `describe` allowing zero-use pre-defined labels, both sides must converge on the same rule (`pref.hidden === true || Boolean(pref.description)`) pinned by `tests/fixtures/relation_labels/vectors.json`.
4. **Subtle rename-fold trap found in `pref_journal::move_state_for_rename`:**
   - `src/native/pref_journal/mod.rs:285-296` moves the entire `KeyPref` struct only when `!by_key.contains_key(to)`. If `to` already had a `hide`/`unhide` event (with no description) while `from` carried a description, all-or-nothing move would drop `from`'s description. Relation rename must transfer `hidden` and `description` **independently per field**.
5. **Swift already decodes `description` on completion candidates:**
   - `CaptureCompletionCandidate` (`Sources/CaptureCore/CaptureModels.swift:12431, 13145`) already has `public let description: String?` decoding `"description"` (used by `record_field`, `record_value`, and `task_tag`). `RelationLabelSuggestion` in Rust (`src/native/capture_complete/model.rs:692`) does not serialize `description` yet, so adding `description: Option<String>` is 100% additive with zero field-name collision.
6. **Keybinding conflict avoided:**
   - `CaptureKeyCommandRouter.swift:1793-1865` binds `Ctrl+N`/`P` (nav), `Tab` (accept), `Ctrl+D` (hide/one-off), `Ctrl+H` (hidden list), `Ctrl+R` (rename), `~`/`=` (direction flip), and reserves `Ctrl+A`/`E` for native AppKit field line-edge editing. **`Ctrl+Shift+D`** is completely free in both Mac Capture and Obsidian (`handleRelationLabelKeydown` explicitly checks `event.shiftKey !== true` for `Ctrl+D`), mnemonic ("Describe"), and safe from all Emacs bindings and `decisions:q-and-ctrl-bracket-mirror-esc`.
7. **Terminology note (`docs/task-relations.md` §16 RV1):**
   - RV1 states *"Never use 'description' in code or contracts: bob already uses it for task text."* That rule meant: never name the **relation label itself** `description` (it is `label`). For explanatory metadata on vocabulary objects, Bob's established field name is `description` (`albums` fields/choices, `capture.tags`). On task-shaped JSON rows (`DependencyCandidate`, `RelationUpdateJson`), use `existing_label_description` / `label_description` so task text and label meaning never collide; clarify RV1 in `docs/task-relations.md`.

---

## 2. Critique of the plan & justified adjustments (A1–A6)

### What the plan gets right

- **Real semantic payoff on a small catalog.** With 10 visible labels driving 98.7% of links, writing 10 crisp one-line definitions eliminates recurring ambiguity among `implemented by` / `extended by` / `verified by`, `superseded by` / `duplicate of` / `merged into`, and `inspired by` / `notes from` / `idea for`.
- **Natural typo and drift firewall.** Requiring a description for brand-new visible labels stops casual one-off prose (`"Verify by setting theme to WRITE"`) and typos (`"impemented by"`) from silently polluting suggestions — without closing the vocabulary so tightly that Bryan has to edit dotfiles to add a legitimate label.
- **High leverage for SASE agents.** Agents reading `bob relations -f json` or `capture-complete` get canonical boundary definitions instead of guessing from bare 2-word names.

### Six justified adjustments to the requirements

| ID | Adjustment | Rationale |
| --- | --- | --- |
| **A1** | **Exempt plain links, `||` one-offs, and already-hidden legacy labels.** Gate **unhiding** an undescribed hidden label so it requires a description first. | Bryan's 6 hidden labels are self-describing one-off notes created under RV6 (`decisions:relation-label-hide-is-suggestions-only`). Requiring meta-descriptions on `||` destroys the one-off workflow. Gating `unhide` closes the loophole where a `||` label is unhidden undescribed into the visible catalog. |
| **A2** | **Enforce at authoring time for brand-new visible labels; warn (never error) on legacy/hand-edited vault Markdown and `bob task reconcile`.** | Mirrors `decisions:album-choices-carry-descriptions` & `decisions:album-fields-carry-descriptions`. Hand-edited `LINKS:` lines, `done/` archives, chips, and reconcile must never fail over missing prose. Backfilling the 10 live visible labels at rollout gives 0 legacy warnings from day one. |
| **A3** | **Give reserved chain labels (`recurred from` / `recurred to`) built-in read-only descriptions.** | Bob writes `recurred from` automatically and forbids configuring it. Built-in descriptions guarantee 100% coverage in `bob relations -a` and on chain chips without user maintenance. |
| **A4** | **Two-tier UX display rule instead of dumping prose inline everywhere.** | Rendering full sentences inline on compact `LINKS:` / `LINKED FROM:` chips or narrow Task Card summaries would violate §10 LC10 (*"Chips never change line height"*) and drown task titles in repeated boilerplate. Show full descriptions directly beneath labels on **chooser/manager/CLI** surfaces; show rich **hover tooltips + `aria-description`** on compact **pills/badges/previews**. |
| **A5** | **Single-line plain text, 1–140 chars, explanatory metadata only; keep chooser search label-only.** | Matches `albums::DESCRIPTION_LIMIT` (140 chars). Descriptions never alter behavior, link bytes, or matching (searching descriptions in the fast chooser would light up every row on common words like `"task"` or `"target"`). The 10-row Obsidian Manager modal may filter by description. |
| **A6** | **One canonical description per label (S → T perspective), no separate inverse description.** | Doubling authoring effort for inverses adds friction without clarity. On `LINKED FROM` inverse pills (e.g. `implements`), the tooltip bridges direction explicitly: `implements (inverse of “implemented by”) — <description>`. On `bob relations rename --reverse`, preview warns to review S→T phrasing. |

```mermaid
---
title: "When does a relation label require a description?"
accTitle: "Relation label description enforcement flow"
accDescr: "Decision tree routing plain links, one-offs, existing labels, and new visible labels across interactive UIs and CLI."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 215
---
flowchart TD
  Q1{{"`**Labelled?**`"}}
  PLAIN["`**Plain link**<br/>No description`"]
  Q2{{"`**One-off or hidden?**`"}}
  EXEMPT["`**Exempt**<br/>Commits as-is`"]
  Q3{{"`**In catalog?**`"}}
  Q4{{"`**Described?**`"}}
  OK["`**Commit**<br/>Shown on all UX`"]
  WARN["`**Commit + warn**<br/>Legacy gap`"]
  Q5{{"`**Interactive UI?**`"}}
  INLINE["`**Describe (proposed)**<br/>Save, or Ctrl+D one-off`"]
  REFUSE["`**Refuse**<br/>Teach describe or ||`"]

  Q1 -->|No| PLAIN
  Q1 -->|Yes| Q2
  Q2 -->|Yes| EXEMPT
  Q2 -->|No| Q3
  Q3 -->|Yes| Q4
  Q4 -->|Yes| OK
  Q4 -->|No| WARN
  Q3 -->|New| Q5
  Q5 -->|Mac / Obsidian| INLINE
  Q5 -->|CLI / raw draft| REFUSE
  INLINE -.->|"save"| OK
  INLINE -.->|"Ctrl+D"| EXEMPT

  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3

  class Q1,Q2,Q3,Q4,Q5 decision
  class PLAIN,EXEMPT,OK outcome
  class WARN,REFUSE risk
  class INLINE outcome
  class INLINE proposed
```
*Figure 1 (verified with `@mermaid-js/mermaid-cli@12.0.0`, 780 × 1110 px, 80.4% PDF fit): Plain links and one-offs/hidden labels stay frictionless; existing undescribed labels warn without breaking; brand-new visible labels open an inline Describe step in interactive UIs (with a `Ctrl+D` escape to one-off) and refuse with actionable copy on the CLI.*

---

## 3. Architectural options compared (storage & source of truth)

Because relation labels today span **two** stores — behavioral effects in `~/.config/bob/config.yml` and vocabulary preferences (`hide`/`unhide`/`rename`) in vault-synced `.bob/relations/<host>.jsonl` — storage placement is the load-bearing architectural decision.

| Dimension | Option A: Per-host vault journal (`.bob/relations/<host>.jsonl`) — **Recommended** | Option B: `~/.config/bob/config.yml` (sibling `relations.descriptions:` or unified `relations.labels:`) | Option C: Single vault YAML file (`.bob/relations/labels.yml` or vault note) |
| --- | --- | --- | --- |
| **Inline authoring from Mac Capture & Obsidian** | **Yes.** `bob relations describe` writes under `bob_sync.lock`, matching `hide`/`unhide`/`rename`. Zero context switch to dotfiles. | **No.** Bob never programmatically edits `~/.config/bob/config.yml`; every new label or tweak requires terminal + editor + dotfiles sync. | Possible via `bob`, but creates a brand-new writer/sync mechanism outside `pref_journal`. |
| **Multi-host sync & mobile Obsidian** | **Automatic** via `bob vault-sync` (`merge=union`, zero conflicts). Mobile Obsidian reads `.bob/relations/*.jsonl` via `vault.adapter`. | Manual dotfiles sync across Mac/apollo/athena. **Mobile Obsidian has no `config.yml`** (Node `fs` unavailable). | Vault-synced, **but single shared file has Git merge conflicts** across concurrent hosts (explicitly rejected in `decisions:relation-label-prefs-live-in-per-host-journal`). |
| **`bob relations rename` / `Ctrl+R`** | **Atomic & automatic.** Journal fold transfers description `OLD → NEW` in the same revertable commit. | **Drifts silently** until manually edited in `config.yml`; rename can only print a warning. | Requires custom rewrite inside rename transaction. |
| **Co-location with effects** | Split: effects in `config.yml`, catalog metadata (hide/rename/describe) in `.bob/relations/`. | Co-located in `config.yml` (though still cannot nest inside existing `cancel_labels` etc. without breaking old parsers — requires a sibling key or migration). | Still split from `config.yml` effects. |
| **Rollout compatibility** | Old hosts emit a bounded non-fatal warning on unknown JSONL `kind` until upgraded; **zero data or effect loss**. Standard upgrade-before-backfill gate. | Sibling key silently ignored by old hosts (no warning noise). | Ignored by old hosts, but adds a new file format to `.gitignore`/`.gitattributes` and `bob-ledger-tools`. |
| **Keystroke latency** | **~0 ms delta:** `Catalog::load` already reads `.bob/relations/*.jsonl` (2.1 KB → ~4 KB). `capture-parse` untouched. | Similar read cost in `bob`, plus extra JS YAML parsing in `bob-ledger-tools`. | Extra file read + YAML parse in both Rust and JS. |
| **Alignment with decisions** | Direct native extension of `decisions:relation-label-prefs-live-in-per-host-journal`. | Mirrors `types:` (`decisions:pomodoro-names-are-configured-types`) and `capture.tags`, trading away interactive authoring. | Reopens `decisions:relation-label-prefs-live-in-per-host-journal`. |

**Why Option A wins:** Bryan has already built a complete, first-class inline vocabulary workflow across Obsidian (`RelationLabelManagerModal`, `Ctrl+D`, `Ctrl+R`) and Mac Capture (`RelationLabelPromptCard`, `Ctrl+D`, `Ctrl+R`, `||`), backed by `.bob/relations/<host>.jsonl` — and proved in `bob`'s own journal history that he creates, refines, and renames relation labels *at the point of use*. Option A keeps **one** writable source of truth for vocabulary metadata, reaches mobile Obsidian automatically, stays atomic across `rename` / `git revert`, and avoids merge conflicts.

**When to choose Option B instead (explicit reopen condition):** Choose Option B (`relations.descriptions:` or a unified `relations.labels:` in `config.yml`, closing the visible vocabulary like `types:`) **only if** Bryan actively prefers terminal-only, dotfiles-managed curation for relation labels and does *not* want inline authoring in Mac Capture or Obsidian, and is fine with mobile Obsidian showing no relation descriptions. (Do **not** do a hybrid of both `config.yml` and journal — two writable/overriding sources of truth create confusing precedence bugs.)

```mermaid
---
title: "Where do descriptions live and reach every surface?"
accTitle: "Relation label description storage and surface dataflow"
accDescr: "Per-host vault journal stores descriptions, synced via Git to bob-cli, Mac Capture, and Obsidian desktop and mobile."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 230
---
flowchart TB
  subgraph VAULT["Vault Git Repo (synced across hosts)"]
    direction LR
    JRN["`**Per-host journal**<br/>.bob/relations/host.jsonl`"]
    NOTES["`**Task notes**<br/>LINKS lines`"]
  end

  subgraph CLI["bob-cli (sole journal writer)"]
    direction LR
    CAT["`**Catalog**<br/>Scan + fold + built-ins`"]
    WR["`**Writers (proposed describe)**<br/>describe, unhide, rename`"]
  end

  subgraph CLIENTS["Clients"]
    direction LR
    OBS["`**Obsidian (desktop + mobile)**<br/>api.relationLabels + pills + stage`"]
    MAC["`**Mac Capture**<br/>2-line card + Describe mode`"]
  end

  JRN -->|"fold"| CAT
  NOTES -->|"scan"| CAT
  WR -->|"O_APPEND"| JRN
  CAT -->|"capture-complete JSON"| MAC
  MAC -.->|"proposed describe call"| WR
  JRN -->|"vault.adapter"| OBS
  OBS -.->|"proposed desktop spawn"| WR

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3

  class JRN,CAT,WR focus
  class WR proposed
  class MAC,OBS outcome
  class NOTES muted
  style VAULT fill:none,stroke:#3B78C2
  style CLI fill:none,stroke:#3B78C2
  style CLIENTS fill:none,stroke:#2E7D4F
```
*Figure 2 (verified with `@mermaid-js/mermaid-cli@12.0.0`, 817 × 1061 px, 79.9% PDF fit): `.bob/relations/<host>.jsonl` remains the single synced source of truth for vocabulary metadata; `bob-cli` is the sole writer, serving Mac Capture over JSON while Obsidian reads the journal directly via `vault.adapter` (working on both desktop and mobile).*

---

## 4. Data model, CLI, and protocol specification

### 4.1 Journal event & fold rules (`.bob/relations/<host>.jsonl`)

Add one `v: 1` event kind alongside `relation_label.hide`, `relation_label.unhide`, and `relation_label.rename`:

```json
{"v":1,"ts":"2026-12-23T22:15:00-05:00","host":"mac","kind":"relation_label.describe","key":"implemented by","name":"implemented by","description":"Target task built the work requested by the source task","via":"bob-cli"}
```

**Description validation (shared helper in Rust + JS vectors):**
- Trim leading/trailing whitespace and collapse internal horizontal whitespace runs to a single space.
- Reject empty text, control characters (including `\n`, `\r`, `\t`), Unicode line/paragraph separators (`U+2028`, `U+2029`), and strings exceeding **140 Unicode scalar values** (matching `albums::DESCRIPTION_LIMIT`).
- Store plain text verbatim (no Markdown parsing or interpolation).

**Fold rules (exact parity between `journal.rs` and `147-relation-label-model.js`, pinned in `tests/fixtures/relation_labels/vectors.json`):**
- `KeyPref` stores `{ hidden: Option<bool>, description: Option<String>, name: String }`.
- `relation_label.describe`: sets `slot.description = Some(desc)` and updates `slot.name` if non-empty; leaves `slot.hidden` untouched.
- `relation_label.hide` / `unhide`: sets `slot.hidden = Some(true | false)` and updates `slot.name` if non-empty; **preserves** `slot.description`.
- `relation_label.rename` (`from` → `to`):
  - If `from == to` (case-only rename): updates `slot.name` if `to_name` is non-empty; preserves both `hidden` and `description`.
  - If `from != to`: transfers `hidden` to `to` if `to.hidden` is `None`; transfers `description` to `to` if `to.description` is `None` (independent field-level transfer!); updates `to.name` if `to` had no prior state; removes `from`.
- **Journal-only catalog keys:** Both Rust `Catalog::add_journal_only_keys` and JS `relationLabelCatalogRows` materialize any journal key with `count: 0` when `pref.hidden == Some(true) || pref.description.is_some()`. Thus a label pre-defined via `bob relations describe` (or described inline before discarding a draft) immediately appears in suggestions.
- **Built-in system descriptions:** `recurred from` → `"Previous occurrence in this recurring task's chain"`; `recurred to` → `"Next occurrence in this recurring task's chain"`. `bob relations describe` refuses both with `reserved_label` (and refuses `💬...` with `💬 is reserved for text mentions`).

### 4.2 CLI commands & contracts (`cli_rules.md` compliant)

Subcommands under `bob relations` (alphabetical): **`describe`**, `hide`, `list` (default), `rename`, `unhide`.

1. **`bob relations describe LABEL DESCRIPTION`**
   - Options (alphabetical, every public long option has a short alias): `-b/--bob-dir DIR`, `-f/--format human|json`, `-h/--help`; hidden internal `--via CLIENT`.
   - Accepts **both existing and brand-new valid labels directly** (no `--allow-unused` needed — pre-defining a label before capture is a primary workflow!).
   - Rejects unchanged identical descriptions with `unchanged` (or succeeds idempotently? Prefer `unchanged` for parity with `hide`/`unhide`, while interactive UIs skip spawning if text didn't change).
   - Appends one `relation_label.describe` under `bob_sync.lock` (3 s wait).
   - Human output: `🪢 Described “implemented by” — Target task built the work requested by the source task`.
   - Register `relations-describe` in `bob __catalog` (`src/native/catalog/table.rs`, `invalidates: &["relations"]`) for Obsidian Command Mode (`:`).

2. **`bob relations unhide LABEL… [-d/--description TEXT]`**
   - If every target label already has a description: behaves identically to today.
   - If a target label has **no description**:
     - With `-d/--description TEXT` (valid single-label unhide): validates description and appends `relation_label.describe` followed by `relation_label.unhide` under one `bob_sync.lock` acquisition.
     - Without `-d`: refuses with `code: "relation_label_description_required"` and message: `“polishes” has no description — unhide it with: bob relations unhide polishes -d "<one-line description>"`.

3. **`bob relations [list]` (adds `-u/--undescribed`)**
   - Human header adds amber `· N undescribed` when `counts.undescribed > 0`.
   - Human rows display the description neatly indented on a muted second line directly beneath the label; undescribed visible rows show an amber `⚠ missing description · bob relations describe "<name>" "<desc>"` cue; hidden rows without descriptions stay single-line.
   - JSON (additive, `schema_version` stays `1`):
     - `counts.undescribed` (omitted when 0)
     - `labels[].description` (omitted when `None`)
     - `labels[].missing_description` (omitted when `false`; true only for visible non-reserved labels without a description)
     - `warnings[]` adds a bounded summary when `undescribed > 0`.

4. **`bob relations rename OLD NEW [-D/--description TEXT]`**
   - Preview (`human` + `json`) gains a `description` summary block (`{before, after, action: "kept"|"moved"|"target_kept"|"updated"|"none", note}`), mirroring `state` and `inverse`.
   - With `-r/--reverse` and no `-D`: when a description moves from `OLD` to `NEW`, emits a clear warning: `description moved from “OLD” — check that its S → T phrasing still fits the reversed direction`.
   - With `-D/--description TEXT`: appends `relation_label.describe` on `NEW` inside the same rename commit.

5. **`bob capture`, `bob task relate`, and `bob capture-complete` (additive JSON, zero `capture-parse` impact)**
   - **`capture-complete` (`relation_label`):**
     - `RelationLabelSuggestion` gains additive `description?: string` and `needs_description?: bool` (`true` when a typed non-one-off label is brand-new and undescribed, so interactive cards know to enter inline Describe mode!).
     - Zsh shell completion (`src/native/capture_complete/shell.rs`) appends ` — <description>` in the completion description column.
   - **`capture-complete` (`relation_to` / `relation_from`):**
     - `DependencyCandidate` gains additive `existing_label_description?: string` when `existing_label` is described.
   - **`capture` / `--dry-run`:**
     - `RelationUpdateJson` gains additive `label_description?: string`.
     - **Authoring gate (enabled in Phase 4, marked `!`):** When a non-one-off (`|label`, not `||label`) relation uses a brand-new label absent from the vault catalog and journal, refuse with structured error `code: "relation_label_description_required"`, `label: "<canonical>"`, and message:
       `relation label “<label>” has no description — describe it with \`bob relations describe "<label>" "<one-line description>"\` or use \`||"<label>"\` for a one-off`
     - When reusing an existing legacy visible label that lacks a description, succeed with non-fatal warning `code: "undescribed_relation_label"`.
   - **`bob task relate -l LABEL`:** Shares the exact same authoring gate and warning helper.
   - **`capture-parse`:** Completely untouched (0 ms latency regression on the per-keystroke parse lane; `decisions:capture-keystrokes-have-latency-budgets`).

---

## 5. UX design across every surface

**One universal typographic principle (from `described_album_choices`):**
- **Tier 1 (choosers, managers, CLI):** *Label + mechanics on Line 1; plain-English meaning directly beneath on Line 2, one step quieter.* Never mix link counts, inverse arrows, or effect pills onto the prose line.
- **Tier 2 (inline chips, picker badges, Task Card summaries, live capture preview):** Keep compact inline geometry byte-for-byte intact (*zero line-height growth*) and expose the full meaning via **hover tooltip + `aria-description`**.

### 5.1 Bob Mac Capture — `RelationLabelPromptCard` (Hero Surface #1)

**Choose mode** (upgrading `CapturePanelView.swift:3578-3880`, matching `RecordCardView`'s `48 pt` described-row geometry):

```text
┌────────────────────────────────────────────────────────────────────────────┐
│ 🪢 Relation                               [~ flips]  [◌ 6 hidden ⌃H]      │
│ ✓ “Fix flaky retries” — [implemented by] → “Ship capture v2”              │
│ ┌──────────────────────────────────────────────────────────────┬─────────┐ │
│ │ Search or name a relation                                    │ 321 lks │ │
│ └──────────────────────────────────────────────────────────────┴─────────┘ │
│ ┌────────────────────────────────────────────────────────────────────────┐ │
│ │▸ implemented by  ⇄ implements    321 links [✓ completes] [⛓ moves] [⇥]│ │
│ │  Target task built the work requested by the source task               │ │
│ ├────────────────────────────────────────────────────────────────────────┤ │
│ │  superseded by   ⇄ supersedes     76 links [⊘ cancels]   [⛓ moves]     │ │
│ │  Target task replaces this older plan or approach with a newer one     │ │
│ ├────────────────────────────────────────────────────────────────────────┤ │
│ │  inspired by     ⇄ inspires       53 links                             │ │
│ │  Source task grew out of an idea or insight from the target task       │ │
│ ├────────────────────────────────────────────────────────────────────────┤ │
│ │  merged into     ⇄ merged from    26 links [⤵ merges]                  │ │
│ │  Source task's notes fold into the broader target task and source ends │ │
│ └────────────────────────────────────────────────────────────────────────┘ │
│ Inserts |"implemented by"                                                  │
│ ✓ Completes “Fix flaky retries” · moves 2 dependents to “Ship capture v2” │
│ [⇥] accept  [⌃D] hide  [⌃⇧D] describe  [⌃H] hidden  [⌃R] rename           │
│                                                    [ Cancel ]  [ Insert ]  │
└────────────────────────────────────────────────────────────────────────────┘
```

- **Row geometry:** Two-line rows (`~48 pt` height), scroll viewport raised from `156 pt` to **`240 pt`** (~5 visible rows, matching `RecordCardView`'s 5-row choice viewport). Description in `.caption`, `.foregroundStyle(.secondary)`, `.lineLimit(2)`.
- **Hidden / one-off rows without descriptions** stay compact single-line rows (no empty gap, no nag). Legacy visible rows missing a description show a calm amber caption: `Missing description · ⌃⇧D to add`.
- **Typing a brand-new visible label** (`follow-up of`): badge reads `new`; hint reads `New visible relation · ↩ to describe & insert · ⌃D make one-off`.
- **Inline Describe mode (`prompt.describe: CaptureRelationDescribeState?` — sibling to `prompt.rename`):**
  - Entered automatically on `↵` for a brand-new visible label, on `⌃⇧D` for any existing row, or on `⌃D` when unhiding an undescribed hidden row.
  - Keeps the live sentence (`“Fix flaky retries” — [follow-up of] → “Ship capture v2”`) visible above the field so Bryan sees S and T while writing the sentence.
  - Single-line text field (pre-filled & selected-all when editing an existing description), subtle character counter pill (`112/140`) once past 100 chars.
  - `~` and `=` type literally inside Describe mode (matching Rename mode under `decisions:relation-equals-alias-and-flips`); `Esc` and `Ctrl+[` return cleanly to Choose mode (`decisions:q-and-ctrl-bracket-mirror-esc`).
  - When creating a new label, footer offers **`[↩] save & insert · [⌃D] make one-off · [esc] back`** — pressing `⌃D` abandons Describe mode, switches `oneOff = true`, and inserts `||"follow-up of"` immediately!
  - Saving runs `bob relations describe "<label>" "<desc>" --via bob-mac-capture -f json`, patches the in-card catalog, and inserts `|"<label>"` (so the draft stays clean — no ugly inline description syntax in capture drafts!).

### 5.2 Bob Mac Capture — Secondary Surfaces

- **Generic `CompletionRow` fallback (`CompletionRowContent.swift` `.relationLabel`):** Set `detailText = candidate.description` (wrapping third line, matching `.recordField` and `.recordValue`) and append description to `accessibilityHint`.
- **Relation task picker (`DependencyPickerPresentation.swift`):** Attach `.help(...)` tooltip with `existing_label_description` to the `Already linked · <label>` badge.
- **Live capture preview (`CaptureRelationshipPresentation.swift`):** Keep `🪢 links to “...” · implemented by` crisp and single-line; attach `.help("implemented by — <description>")` from `RelationUpdateJson.label_description`.
- **Raw-draft error recovery:** If Bryan hand-types `~bob:fix|brand new` directly in the capture editor (bypassing the card), `bob capture --dry-run` returns `relation_label_description_required`; the Capture Panel error bar renders inline **`Describe “brand new”`** and **`Use || one-off`** buttons so raw drafts never dead-end.

### 5.3 Obsidian — Relation-label stage & Manager (`bob-navigation-hotkeys`) (Hero Surface #2)

- **Relation-label chooser stage (`426-picker-relation-stage.js` & `428-picker-relation-label-vocabulary.js`):**
  - Line 1 (`.bob-cnp-relation-label-head` flex row): highlighted label + muted `⇄ inverse` on the left; compact `321×` + effect pill (`✓ completes`, `⛓ moves`, `⊘ cancels`, `⤵ merges`, `🪢 offers`) right-aligned on the same line.
  - Line 2 (`.bob-cnp-relation-label-desc`, styled like `.bob-record-card-choice-desc` from `e7a32914`): muted description (`var(--text-muted)`, `var(--font-ui-smaller)`, 2-line clamp).
  - Legacy undescribed visible rows show amber `Missing description · ⌃⇧D to add`.
  - **Inline Describe stage (`stage === "relation-label-describe"`):** Mirrors Mac Capture's Describe mode (`↵` on brand-new visible label, `⌃⇧D` on existing row, `⌃D` unhide on undescribed hidden row). Shows live sentence `S — <label> → T`, char counter, `⌃D make one-off` escape when new. Calls `api.relationLabels.describe(label, desc, { via: "bob-navigation-hotkeys" })` on desktop; on mobile displays a clear notice offering `⌃D` one-off instead.
  - Footer adds `{ keys: ["⌃⇧D"], label: "describe" }`.
- **Relation Label Manager (`Bob: Relation labels`, `429-relation-label-management.js`):**
  - Subtitle shows `10 visible · 6 hidden` plus amber `· N missing descriptions` when `N > 0`.
  - Every manager row shows the label + count/effects/inverse on Line 1 and its description (or amber `⚠ Missing description` cue) on Line 2. Search filters label, key, inverse, **and description**.
  - `RelationLabelActionModal` adds **`Describe <label>` (`d`)** beside `Rename (r)` and `Hide / Unhide (h)`.
  - Selecting `Unhide (h)` on an undescribed hidden label opens `RelationLabelDescribeModal` with `unhideAfterSave: true` so one save describes and unhides atomically.

### 5.4 Obsidian — Inline chips & compact badges (`bob-ledger-tools`, `bob-navigation-hotkeys`, `task-status-cycler`)

- **Inline `LINKS` & `LINKED FROM` pills (`.bob-relation-pill` in Live Preview & Reading View, `146-relation-chip-model.js` & `282-plugin-relation-render.js`):**
  - Zero line-height change (honoring §10 LC10).
  - `bob-ledger-tools` enriches each relation chip with `labelDescription` from `relationLabelsPrefs()` (or built-in `recurred from`/`recurred to`).
  - Adds subtle `cursor: help` + dotted underline **on hover only** (silent at rest), plus `title` and `aria-description`:
    - `LINKS`: `implemented by — Target task built the work requested by the source task`
    - `LINKED FROM` (inverted): `implements (inverse of “implemented by”) — Target task built the work requested by the source task`
    - `LINKED FROM` (uninverted): `notes from — Source draws background context or notes directly from the target task`
  - Subscribe chip refresh (`scheduleDependencyChipsRefresh()`) to `api.relationLabels.onChange` so description edits repaint open notes live.
- **Links to / Linked from task picker CURRENT rows (`410-picker-filter-and-render.js:617` & `306-tie-stage-visibility.js`):** Set `title` on `.bob-cnp-relation-label` to `<label> — <description>`.
- **Task Card `Links to…` / `Linked from…` summary rows (`312-task-card-relations.js`):** Hover tooltip surfaces the first link's label description when present.
- **Successor Offer modal (`task-status-cycler`):** Group header for successor labels (`starts after`) carries its description as a subtle muted caption / tooltip.

---

## 6. Draft backfill copy for Bryan's 10 live visible labels

Because the live vault has only **10 visible relation labels**, backfilling every one of them at rollout leaves zero legacy warnings from day one. Draft copy below uses explicit **source / target** phrasing so it reads cleanly from both `LINKS` and `LINKED FROM` (all ≤ 140 chars, ready for Bryan's wording review before apply):

| Label | Uses | Proposed description (≤ 140 chars) |
| --- | ---: | --- |
| `implemented by` | 321 | Target task built the work requested by the source task |
| `superseded by` | 76 | Target task replaces this older plan or approach with a newer direction |
| `inspired by` | 53 | Source task grew out of an idea or insight from the target task |
| `merged into` | 26 | Source task's notes fold into the broader target task and the source retires |
| `verified by` | 20 | Target task tested, checked, or confirmed the source task's outcome |
| `extended by` | 9 | Target task carried the source work further or widened its original scope |
| `duplicate of` | 8 | Source task tracks the same work already captured by the target task |
| `starts after` | 4 | Soft sequence: offer source when target parks or finishes, without blocking |
| `notes from` | 2 | Source task draws background context or notes directly from the target task |
| `idea for` | 1 | Source task captures a proposed idea or improvement aimed at the target task |

*(Built-in, read-only: `recurred from` → "Previous occurrence in this recurring task's chain". Exempt: the 6 hidden labels remain undescribed unless unhidden.)*

---

## 7. Phased implementation, latency budget & rollout plan

### Sequencing (zero breakage across multi-host setups)

1. **Phase 1 — `bob-cli`: journal schema, `describe` CLI, additive JSON, shared vectors (warning-only)**
   - Add `relation_label.describe` to `src/native/relation_labels/journal.rs`, field-level rename transfer, built-in `recurred from`/`recurred to` descriptions, and aligned `add_journal_only_keys`.
   - Ship `bob relations describe`, `-d/--description` on `bob relations unhide`, `-D/--description` on `bob relations rename`, `-u/--undescribed` and description rendering on `bob relations list`, and `bob __catalog` entry.
   - Emit additive `description` / `needs_description` / `existing_label_description` / `label_description` across `capture-complete` (JSON + zsh) and `capture` / `task relate` (still warning-only in Phase 1).
   - Pin all fold, rename, validation, and journal-only-key rules in `tests/fixtures/relation_labels/vectors.json`.
   - Record before/after `bench_capture` on the `capture-complete` `relation_label` lane (`decisions:capture-keystrokes-have-latency-budgets`). Expected delta: ~700 bytes payload, < 0.2 ms (zero change to `capture-parse`).

2. **Phase 2 — `bob-plugins`: Obsidian read, tooltips, 2-line chooser, inline Describe & Manager**
   - Copy `tests/fixtures/relation_labels/vectors.json` byte-for-byte into `bob-ledger-tools`.
   - Extend `147-relation-label-model.js` and `172-plugin-relation-labels.js` (`api.relationLabels.describe`, `description` on `rows()`, chip refresh on `onChange`).
   - Paint Tier 2 hover tooltips + `aria-description` on `.bob-relation-pill` (Live Preview & Reading View), picker badges, Task Card summary rows, and successor offer headers.
   - Upgrade `bob-navigation-hotkeys`: two-line chooser rows (`426-picker-relation-stage.js`), inline `relation-label-describe` stage (`↵` on new, `⌃⇧D` edit, `⌃D` undescribed unhide), and `RelationLabelManagerModal` / `RelationLabelActionModal` (`d`) / `RelationLabelDescribeModal`.
   - Run `npm run validate` and deploy via `bob plugins sync`.

3. **Phase 3 — `bob-mac-capture`: two-line relation card, inline Describe mode, tooltips**
   - Decode additive `description`, `needs_description`, `existing_label_description`, `label_description`, and `relation_label_description_required` via `decodeIfPresent`.
   - Upgrade `RelationLabelPromptCard` to two-line rows (`240 pt` viewport), add `CaptureRelationDescribeState` mode and `⌃⇧D` routing in `CaptureKeyCommandRouter.swift`, wire `CompletionRowContent` `.relationLabel` `detailText`, hover `.help(...)` tooltips, and raw-draft `[Describe]` / `[Use || one-off]` error recovery actions.
   - Verify with `just portable-check`, Mac scratch build, `Scripts/macos-ci-check`, and `Scripts/macos-ci-check --landed`.

4. **All-hosts upgrade gate**
   - Confirm updated `bob`, `bob-plugins`, and `bob-mac-capture` are installed on Mac, apollo, and athena before writing the first `relation_label.describe` journal line (avoids old-binary `"skipping malformed relation journal line"` warnings).

5. **Phase 4 — Live backfill (10 labels) + enable authoring enforcement (`!`)**
   - Review/confirm the 10 descriptions with Bryan; apply via `bob relations describe`.
   - Land the `bob-cli` authoring enforcement commit (`feat(relations)!: require descriptions for new visible relation labels` — `decisions:bob-cli-releases-ride-a-daily-train`) turning `relation_label_description_required` into a refusal on brand-new visible labels in `bob capture` / `bob task relate` and on undescribed `bob relations unhide`.
   - Update `docs/task-relations.md` (§16 RV1/RV2/RV3/RV7/RV8/RV11), `docs/capture.md`, and plugin/Mac Capture docs, plus record an accepted decision record in `sase/memory/decisions/` once shipped.

---

## 8. Recommended solution (concise summary)

1. **Adopt the journal-owned architecture (Option A):** Store relation label descriptions as `relation_label.describe` events in `.bob/relations/<host>.jsonl` (`bob-cli` as sole writer), giving atomic rename preservation, automatic Git sync, mobile Obsidian support, and zero-friction inline UI authoring.
2. **Adopt adjustments A1–A6:** Require 1–140 char single-line plain-text descriptions on all **new visible labels** and **unhides of undescribed labels**; keep plain links, `||` one-offs, and hidden legacy labels exempt; keep historical notes/reconcile warning-only; give `recurred from`/`recurred to` built-in read-only descriptions.
3. **Ship the two-tier UX across all surfaces:** Crisp two-line rows + inline Describe sub-mode (`↵` on new, `⌃⇧D` to edit, `⌃D` escape to one-off) in Mac Capture's `RelationLabelPromptCard`, Obsidian's relation-label stage, Obsidian's `RelationLabelManagerModal`, and `bob relations`; zero-height-change hover tooltips + `aria-description` on inline `.bob-relation-pill` chips, picker badges, Task Card summaries, and capture preview rows.
4. **Roll out cleanly in four phases:** `bob-cli` read/write (warning-only) → `bob-plugins` → `bob-mac-capture` → all-hosts upgrade gate → backfill all 10 live visible labels & flip CLI enforcement on.

---

## Governing decisions & evidence cited

- `decisions:relation-label-prefs-live-in-per-host-journal`
- `decisions:relation-label-hide-is-suggestions-only`
- `decisions:relation-card-tab-accepts-ctrl-d-hides`
- `decisions:relation-equals-alias-and-flips`
- `decisions:relation-label-rename-rewrites-history`
- `decisions:album-choices-carry-descriptions`
- `decisions:album-fields-carry-descriptions`
- `decisions:mac-capture-is-a-thin-client`
- `decisions:capture-keystrokes-have-latency-budgets`
- `decisions:q-and-ctrl-bracket-mirror-esc`
- `decisions:bob-cli-releases-ride-a-daily-train`
- `decisions:pomodoro-names-are-configured-types` (contrasting closed-config precedent)
- `research:202612/described_album_choices/described_album_choices__final.md`
- `docs/task-relations.md` (§1–§16), `src/native/config/relations.rs`, `src/native/relation_labels/{mod,journal,cli,write,rename,scan}.rs`, `src/native/pref_journal/mod.rs`, `src/native/capture_complete/{model,candidates,engine,render,shell}.rs`, `src/native/task_relate.rs`
- `bob-plugins`: `bob-ledger-tools/src/{146,147,153,172,278,282,320}-*.js`, `bob-navigation-hotkeys/src/{021,022,305,312,410,426,426b,428,429}-*.js`, `task-status-cycler/src/089e-successor-relation-policy.js`
- `bob-mac-capture`: `Sources/BobMacCapture/{CapturePanelView,CapturePanelModel,CaptureKeyCommandRouter,RelationLabelField,RecordCardView}.swift`, `Sources/CaptureCore/{CaptureModels,CompletionRowContent,CaptureRelationshipPresentation,DependencyPickerPresentation}.swift`
