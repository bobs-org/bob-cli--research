# Configurable Dependency Hand-Off on Closing Relation Labels

**Date:** 2026-11-30
**Scope:** `bob-cli`, `bob-plugins` (`bob-ledger-tools`, `bob-navigation-hotkeys`, `task-status-cycler`, `block-id-prompt`), `bob-mac-capture`, and `~/.config/bob/config.yml`
**Governing decisions consulted:** `decisions:task-deps-are-depends-on-links`, `decisions:projects-block-from-prj-line`, `decisions:subprojects-inherit-project-blocking`, `decisions:unblocked-tasks-are-offered`, `decisions:unblocked-tasks-resurface-as-ticklers`, `decisions:task-lanes-are-sticky`, `decisions:relation-label-hide-is-suggestions-only`, `decisions:mac-capture-is-a-thin-client`, `decisions:task-log-entries-are-stamped-at-write`, `decisions:capture-link-drops-blocking-deps`

---

## Executive Summary

Adding configurable dependency hand-off to closing relation labels (`superseded by`, `verified by`, `implemented by`) is **a high-value, natural fit** for Bob's task graph. Today, committing `S verified by T` or `S superseded by T` closes `S` and **immediately unblocks** every open task `D` waiting on `S` — even when `T` is a brand-new, unfinished replacement or verification task. Meanwhile, `bob task merge` (`merged into`) already repoints open dependents from `S` to `T` (`src/native/task_merge/retirement.rs`), leaving a jarring inconsistency between `merged into` and the other closing labels — and `task_merge` currently erases `S`'s `🧱 **BLOCKS:**` line with zero historical trace on `S`.

This report critiques the initial proposal, calls out **seven concrete requirement adjustments**, evaluates four configuration schemas and five source-task provenance representations, and concludes with a unified end-to-end design:

1. **Configuration schema — replace four flat lists with a unified `relations.labels` map** (matching Bob's `types:` idiom in `src/native/config/themes.rs`), keeping legacy `*_labels` lists working during migration and naming the option **`transfer_dependents: true`** (unambiguous about downstream dependents vs. upstream prerequisites).
2. **Source-task provenance — introduce a dedicated historical managed link line: `🧱 **HANDED OFF:** [[D1]] • [[D2]] → [[T]]`**, placed in Zone 2 (`ManagedLinks`) right after `🧱 **BLOCKS:**` and before `🪢 **LINKS:**`. It reads as plain English with plugins off, avoids polluting `D`'s `LINKED FROM` with spurious `(💬 mentions)` (M2), handles the mixed *"freed `T`, handed off `D`"* case truthfully without breaking frozen `🧱 was blocking` (`✓ freed N`), survives task reopens and `done/` archiving cleanly, and renders in Obsidian using the existing `bob-dep-row` / `bob-dep-chip` family.
3. **Engine & rollout — extract one shared pure Rust hand-off engine** (`src/native/task_dependencies/handoff.rs`) serving `relations_cancel`, `relations_complete`, and `task_merge`, paired with a **pure-JS twin in `bob-navigation-hotkeys`** pinned by shared JSON conformance vectors (matching §17 CL8 and §18 CP8, preserving mobile support, native `Ctrl+Z`, req-close audit, mail-close confirmation, and `]s` walk advancement).

---

## 1. Critique of the Plan & Justified Adjustments

### Is this a good idea?

**Yes — with high conviction.** It fixes a genuine daily failure mode in Bob's dependency model:

- **With `superseded by` (cancel):** Cancelling `Implement OAuth v1` in favor of open `Implement OAuth v2` currently unblocks `Deploy auth flow` and stamps `[unblocked:: today]` on it, pushing a prematurely unblocked task into tomorrow's `TICKLER` walk.
- **With `verified by` (complete):** As `docs/task-relations.md` §18 CP5 already observes, *"`verified by` usually points at an open verification task."* Completing `Fix login bug` via `verified by` `Verify fix in prod` currently unblocks `Ship release v2` before verification has run.
- **With `implemented by` (complete):** Completing a spec, RFC, or tracking task `S` via `New implementation ~~spec:id|"implemented by"` currently unblocks downstream release/docs tasks while the implementation task `T` has not even started.
- **Why per-label configuration beats always-on:** Not every closing label implies that `T` inherits `S`'s downstream obligation. Labels like `followed up by` (if placed in `complete_labels`, where `T` is optional polish after `S` is genuinely done) or `abandoned for` (`cancel_labels`, where `S` was dropped for an unrelated priority) would **falsely block** `D` if hand-off were unconditional. Making hand-off opt-in per label is the right call.

### Seven Justified Adjustments to the Initial Requirements

Each adjustment below refines or narrows an implicit ambiguity in the prompt:

| # | Adjustment | Why it is justified |
| --- | --- | --- |
| **A1** | **Hand off *downstream open dependents* (`D → S`), never *upstream prerequisites* (`S → P`); name the flag `transfer_dependents`** | "Dependencies on the source task" is clear in English, but `transfer_deps` in YAML invites confusion six months later between `DEPENDS ON` (prerequisites) and `BLOCKS` (dependents). On `verified by` / `implemented by`, `S` is Done so its prerequisites are already satisfied; on `superseded by`, `T` is often a *different* approach chosen to avoid `S`'s old blocker `P`. Leave `S`'s own `DEPENDS ON` on `S` as history, strip `S` from `P`'s `BLOCKS`, and emit `task_merge`'s calm `prerequisites_left[]` heads-up when `S` still had open prerequisites. |
| **A2** | **Gate hand-off on an *open* target `T` (skip when `T` is already closed or archived)** | Unlike `task_merge` (which refuses closed targets), `cancel_labels` and `complete_labels` explicitly allow closed or `done/`-archived targets (`docs/task-relations.md` CL5 / CP5) — for instance, linking an old forgotten task `S` as `implemented by` an already-shipped PR in `done/`. Rewriting `D` to point at an already-closed `T` would not keep `D` blocked and would mutate `D` pointlessly. When `T` is already closed, skip hand-off, let normal recovery unblock `D`, and show a muted caveat (`“T” is already Done — dependents unblock as usual`). |
| **A3** | **Never repoint `T` when `T` itself depends on `S` (MG6 self-exclusion)** | Extremely common with `verified by`: `Verify fix` (`T`) waits on `Fix bug` (`S`), while `Ship v2` (`D`) also waits on `S`. Repointing `T → T` would be a self-dependency. Leaving `T → S` untouched lets closing `S` **unblock `T`** (and offer `T` as a successor on complete!) while handing `D` off to `T`. |
| **A4** | **Consider enabling `duplicate of` alongside the first three labels** | If `S` has 0 dependents (the common case when catching a new duplicate), hand-off is a silent no-op. If `S` *does* have a dependent `D` and the canonical task `T` is still open, cancelling `S duplicate of T` without hand-off silently drops a live dependency. If `T` is already closed, A2 unblocks `D` normally. The only reason to leave `duplicate of` off is if Bryan deliberately wants duplicates to unblock dependents for manual review. |
| **A5** | **Support multi-target commits (`S implemented by T1` + `T2`) cleanly** | Unlike `merge_labels` (which refuses >1 target to avoid duplicating copied notes), dependency hand-off is a pure set replacement (`S` → `{open T_i}`). Replacing `[[S]]` with `[[T1]] • [[T2]]` on `D`'s `DEPENDS ON` handles the real-world *"spec split into two implementation tasks"* workflow cleanly, with zero extra complexity. |
| **A6** | **Auto-mint missing `^block-id` on open dependents `D`** | `src/native/task_merge/retirement.rs` currently refuses (`merge_dependent_missing_id`) when an open dependent lacks a `^block-id`. Because `bob` already mints dependent IDs cleanly for `BLOCKS` (`docs/task-dependencies.md` §14.4), auto-minting inside the staged write prevents surprise refusals during a close gesture (and upgrades `task_merge` too). |
| **A7** | **Adopt the same `🧱 **HANDED OFF:**` source record in `task_merge` (`merged into`)** | Currently `task_merge` calls `remove_blocks_entry` on `S`, silently erasing `S`'s `BLOCKS` line and leaving zero trace on `S` of which dependents moved to `T`. Sharing both the engine and `🧱 **HANDED OFF:**` makes every retiring relation in Bob (`merged into`, `superseded by`, `implemented by`, `verified by`) visually and structurally uniform. |

```mermaid
---
title: "How does dependency hand-off reshape the task graph?"
accTitle: "Task dependency graph before and after relation hand-off"
accDescr: "Compares dependencies before and after closing source S with verified by T when both target T and dependent D waited on S."
config:
  layout: dagre
  flowchart:
    rankSpacing: 14
    nodeSpacing: 14
    wrappingWidth: 200
---
flowchart LR
  subgraph BEFORE["Before commit"]
    direction TB
    BD["`**Dependent D**<br/>Blocked · waits on S`"]
    BT["`**Target T**<br/>Blocked · waits on S`"]
    BS["`**Source S**<br/>Open · blocks T and D`"]
    BD -->|"DEPENDS ON"| BS
    BT -->|"DEPENDS ON"| BS
  end
  subgraph AFTER["After S verified by T"]
    direction TB
    AD["`**Dependent D**<br/>Blocked · waits on T`"]
    AT["`**Target T**<br/>Ready · freed; blocks D`"]
    AS["`**Source S**<br/>Done · HANDED OFF<br/>D → T`"]
    AD ==>|"repointed<br/>DEPENDS ON"| AT
    AS -.->|"verified by<br/>LINKS"| AT
    AT -.->|"kept history<br/>freed"| AS
  end
  BEFORE -->|"commit"| AFTER
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class BS,BD,BT focus
  class AT,AD outcome
  class AS muted
  style BEFORE fill:none,stroke:#3B78C2
  style AFTER fill:none,stroke:#2E7D4F
```

*Figure 1: Handing off open dependents onto open target T before source S closes keeps downstream task D blocked on T without a transient unblock, frees T itself if T waited on S, and leaves an explicit `HANDED OFF` record on S.*

---

## 2. Configuration Schema Analysis

### Where `relations:` stands today

`src/native/config/relations.rs`, `bob-plugins/plugins/bob-navigation-hotkeys/src/022-relations-close-labels.js`, and `bob-plugins/plugins/task-status-cycler/src/089e-successor-relation-policy.js` all parse four parallel flat string lists under `relations:`:

```yaml
relations:
  cancel_labels: [duplicate of, superseded by]
  complete_labels: [implemented by, verified by]
  successor_labels: [starts after]
  merge_labels: [merged into]
```

Because each label may carry at most one primary effect, all three parsers maintain a 4-way cross-list overlap check (`overlapping_effect_keys`) that drops any duplicated key from every list with a warning. Adding a per-label boolean modifier (`transfer_dependents`) exposes the limit of the flat-list shape.

### Comparing the four schema candidates

#### Option A: Mixed string / object items inside `cancel_labels` and `complete_labels` (prompt's sketch)

```yaml
relations:
  cancel_labels:
    - duplicate of
    - label: superseded by
      transfer_dependents: true
  complete_labels:
    - label: implemented by
      transfer_dependents: true
    - label: verified by
      transfer_dependents: true
```

- **Strengths:** Backward-compatible for existing string entries; single declaration per label; impossible to attach `transfer_dependents` to a non-closing label; extensible for future close-label options.
- **Hidden landmine (critical):** Today, **three separate parsers** (`bob-cli`, `bob-navigation-hotkeys`, and `task-status-cycler`) reject non-string items inside `cancel_labels` / `complete_labels` (`expected a relation label string` — explicitly pinned in `tests/fixtures/task_cancel/vectors.json`). Because `config.yml` syncs via chezmoi across hosts while `bob-cli` rides a daily release train and plugins deploy separately, **any un-upgraded host or plugin reading `{ label: "superseded by", transfer_dependents: true }` silently drops `"superseded by"`, `"implemented by"`, and `"verified by"` completely**, disabling their cancel/complete behavior!
- **Ergonomic drag:** Once 3 of 4 closing labels are objects, a YAML sequence of `- label: ...` dicts becomes bulky and harder to scan than a keyed map, while the 4-list overlap machinery still remains.

#### Option B: Separate parallel list `relations.transfer_dependents_labels`

```yaml
relations:
  cancel_labels: [duplicate of, superseded by]
  complete_labels: [implemented by, verified by]
  transfer_dependents_labels:
    - superseded by
    - implemented by
    - verified by
```

- **Strengths:** Zero breaking change for older hosts (unknown keys in `relations:` are ignored everywhere); trivial parser reuse.
- **Fatal flaws:**
  1. **Splits one label across two lists** (DRY violation + drift on `bob relations rename` or removal from `cancel_labels`/`complete_labels`).
  2. **Inverts the core rule of `relations:`:** Users learned that putting a label in two `*_labels` lists is an error that disables it; `transfer_dependents_labels` would be the one `*_labels` list that *must* overlap `cancel_labels` or `complete_labels` (and warns if it doesn't).
  3. **Dead end for extensibility:** A future modifier (e.g. `offer_target: true` to mirror `task_merge`'s Pomodoro hand-off offer) would require yet another parallel list.

#### Option C (Recommended): Unified declarative `relations.labels` map (modeled on `types:`)

Look at `src/native/config/themes.rs` — when Bob's task types grew per-type properties (colors), Bob cleanly graduated to a keyed YAML map (`types: { DEV: blue, MEET: auto }`) with scalar shorthand and clean conflict rules against the legacy `themes:` key. Applying that exact idiom to `relations:` yields:

```yaml
relations:
  # linked_from_lines: true
  # linked_from_mentions: true
  labels:
    duplicate of: cancel
    superseded by:  { effect: cancel,   transfer_dependents: true }
    implemented by: { effect: complete, transfer_dependents: true }
    verified by:    { effect: complete, transfer_dependents: true }
    starts after:   successor
    merged into:    merge
```

(Multi-line block mapping syntax is equally valid: `superseded by:\n  effect: cancel\n  transfer_dependents: true`.)

- **Strengths:**
  1. **Eliminates cross-list overlaps by construction:** Every label appears at most once as a map key (normalized key collisions warn and drop that single label, matching `types:` and Bob's fail-safe policy).
  2. **One label = one complete rule:** Scanning `config.yml` tells you immediately what every configured label does.
  3. **Scales cleanly to future per-label options** (`offer_target`, custom `inverse`, etc.) across *all* label kinds without adding new top-level lists or mixed-type arrays.
  4. **Preserves ordering for `merge`:** Both `serde_yaml::Mapping` and JS `Object.keys` preserve insertion order for string keys, so the first `effect: merge` label remains the label `>` and `bob task merge` write.
  5. **Clean legacy migration:** Keep `cancel_labels` / `complete_labels` / `successor_labels` / `merge_labels` working as deprecated aliases when `relations.labels` is absent. If both `relations.labels` and any legacy `*_labels` key are set, emit one clear warning and ignore the legacy lists (preserving Bob's rule that relation-config issues warn and degrade safely rather than throwing `ConfigError`). Deploy `bob-cli` + `bob-plugins` first, then migrate `chezmoi`'s `config.yml` in one clean commit — zero silent breakage during rollout.
  6. **Tighter validation:**
     - `effect` must be one of `cancel`, `complete`, `successor`, `merge` (invalid → warn & skip entry).
     - `transfer_dependents` must be a boolean (default `false`); setting `transfer_dependents: true` on `successor` warns (`transfer_dependents only applies to cancel and complete labels; ignoring`); on `merge`, setting `transfer_dependents: false` warns (`merge labels always transfer dependents`), while `true` or omitted is accepted cleanly.
     - Unknown keys inside a label's mapping warn (`unknown option "transfer_deps" on relations.labels."verified by"; ignoring`) so typos never fail silently!
- **Trade-off:** Touches `relations.rs`, `022-relations-close-labels.js`, `089e-successor-relation-policy.js`, `bob relations rename` warning copy, and docs — slightly larger initial footprint than Option A, in exchange for retiring the 4-list model permanently before it fragments further.

#### Schema comparison summary

| Criterion | A: Mixed `cancel_labels` / `complete_labels` | B: `transfer_dependents_labels` | C: `relations.labels` map (Rec.) |
| --- | --- | --- | --- |
| Single declaration per label | Yes | No (duplicated) | **Yes** |
| Prevents cross-effect overlap by construction | No (still 4 lists) | Worse (4 excl. + 1 incl.) | **Yes** |
| Prevents typos silently failing | Needs extra key checks | N/A | **Yes (unknown-key warning)** |
| Rolling-upgrade safety | **Hazard** (old parsers drop objects) | Safe | **Safe when phased** (legacy lists stay valid until switch) |
| Visual clarity in `config.yml` | Clunky at 3+ objects | Split across lists | **Crisp, scannable** |
| Future extensibility | Close labels only | Poor | **All label kinds** |
| Idiom match in Bob | Novel | Legacy `*_labels` | **Matches `types:` (`themes.rs`)** |

*Runner-up note:* If Bryan strongly prefers keeping `successor_labels` and `merge_labels` untouched right now, **Option A** is the clear second choice — provided `bob-cli`, `bob-navigation-hotkeys`, and `task-status-cycler` all ship and deploy to every host **before** `chezmoi` writes any mapping entry into `cancel_labels` / `complete_labels`.

---

## 3. Source-Task Provenance: Making It Crystal Clear & Beautiful

The prompt highlights a key UX requirement:
> *"We should make it very clear on the complete/canceled source task which dependencies were moved to the destination task... Make sure you design this feature so it is intuitive, reliable, and (last but not least) beautiful!"*

### Six non-negotiable technical constraints

Any representation written onto closed source `S` must satisfy all six Bob invariants:

1. **No spurious `(💬 mentions)` (M2/M7 in `docs/task-relations.md` §19.2):** Once `D`'s dependency moves from `S` to `T`, no dependency joins `(S, D)` anymore. Under M7, any block link `[[#^d]]` placed in `S`'s plain notes, drawers, or `CANCEL LOG` / `WORK LOG` / `SCHEDULE LOG` / `ROTTEN LOG` would cause `scan_mentions` to inject a bogus `[[S]] (💬 mentions)` onto `D`'s `LINKED FROM` line! Only Zone 2 edge lines excluded by M2 stay mention-free.
2. **No false `✓ freed N` on frozen `🧱 **BLOCKS:**`:** In `bob-ledger-tools/src/141-blocks-model.js` (lines 553–566), a frozen `🧱 **BLOCKS:**` line on a closed task renders as `🧱 was blocking … ✓ freed N`. Leaving moved dependents on `BLOCKS` would actively lie — those dependents are still `[?]` Blocked, waiting on `T`.
3. **Must handle the mixed case truthfully:** When `T` itself waited on `S` and `D1, D2` also waited on `S`, closing `S` **freed `T`** and **handed off `D1, D2` to `T`**. Both facts must be visible without colliding.
4. **Reopen safety:** If Bryan later reopens `S` (`Alt+[` / `Alt+]`), `reconcile_blocks_lines` owns `BLOCKS` on open tasks and deletes entries that no longer wait on `S`. Historical hand-off records must not live inside a line that `reconcile_blocks_lines` overwrites.
5. **Self-contained without config:** `S` may have multiple `LINKS` entries (`follow-up of`, `superseded by`), or `config.yml` may change later. The destination `T` must be stored explicitly on `S`, never guessed at render time from `LINKS` + `config.yml`.
6. **Archive & plugins-off legibility:** Standard canonical wiki block links rebase automatically during `bob task archive` (`collect_done`) and `bob task move`, and the raw Markdown must read naturally as plain English with all plugins disabled.

### Evaluating the five representation options

| Option | Raw Markdown on `S` | Verdict | Why |
| --- | --- | --- | --- |
| **1. Dedicated `🧱 **HANDED OFF:**` line (Rec.)** | `- 🧱 **HANDED OFF:** [[#^d1]] • [[docs#^d2]] → [[#^t]]` | **Recommended** | Satisfies all 6 constraints; Zone 2 prominence; clean mixed case; first-class live chips; reopen-safe; reads like English with plugins off. |
| **2. Annotate `🧱 **BLOCKS:**` in-place** | `- 🧱 **BLOCKS:** [[#^d1]] (→ [[#^t]]) • [[#^d2]] (→ [[#^t]])` | Reject | Breaks `BLOCKS` grammar (`BK14` malformed in older builds); repeats `(→ [[#^t]])` on every item; wiped by `reconcile_blocks_lines` if `S` reopens; conflates regenerable mirror with immutable history. |
| **3. Sub-bullet under `🪢 **LINKS:**`** | `- 🪢 **LINKS:** verified by [[#^t]]`<br>`  - moved [[#^d1]]` | Reject | Ambiguous when `LINKS` has >1 entry; orphaned/lost if the user unlinks `LINKS`; breaks the convention that managed link lines have no children; awkward in Live Preview widget replacement. |
| **4. `❌ **CANCEL LOG**` or new `DEPENDENCY LOG`** | `- 🧱 **DEPENDENCY LOG**`<br>`  - *2026-11-30 10:15* — ...` | Reject | `CANCEL LOG` cannot exist on Done `[x]` tasks (`CP4`) and triggers M2 text mentions; a Zone 6 log adds 2 lines buried at the bottom of the task block below notes/drawers/Work Log, invisible at a glance. |
| **5. Inline note on `🪢 **LINKS:**`** | `- 🪢 **LINKS:** verified by [[#^t]] (moved [[#^d1]])` | Reject | Violates `LINKS` parser (`block_link_spans` parses `[[#^d1]]` as a second relation target!). |

### Recommended Source-Task Representation: `🧱 **HANDED OFF:**`

#### Raw Markdown grammar (plugins off, Vim, `git diff`, archive)

```text
<indent>- 🧱 **HANDED OFF:** <dependent-link> [• <dependent-link> …] → <target-link> [• <target-link> …]
```

- **Emoji & label:** Single-code-point `🧱` (`U+1F9F1`, no VS16 variation-selector quirks — the same downstream-dependency family glyph as `🧱 **BLOCKS:**`), space, `**HANDED OFF:**`, space.
- **Left of `→` (`U+2192`):** Canonical block links to the dependents that moved, joined by `•` (`U+2022`), sorted in canonical BK21 order (same-note `[[#^id]]` first, then cross-note). No aliases, embeds, or strikes.
- **Right of `→`:** Canonical block link(s) to the destination target task(s) `T` (single target `[[#^t]]` in 99% of cases; `[[#^t1]] • [[#^t2]]` for multi-target commits).
- **Slot:** Zone 2 (`ManagedLinks` in `src/native/task_block_layout.rs`), immediately after `🧱 **BLOCKS:**` when present (else in the `BLOCKS` slot), and before `🪢 **LINKS:**`:
  ```markdown
  - [x] #task Fix login bug [completion:: 2026-11-30] [id:: dev__fix-login] ^fix-login
    - ⛓️ **DEPENDS ON:** [[#^repro-bug]]
    - 🧱 **BLOCKS:** [[#^verify-login]]
    - 🧱 **HANDED OFF:** [[#^ship-v2]] • [[docs#^announce]] → [[#^verify-login]]
    - 🪢 **LINKS:** verified by [[#^verify-login]]
  ```
- **When `S` had no non-transferred dependents** (the typical case where `T` did not wait on `S`): `S`'s `🧱 **BLOCKS:**` line is emptied and removed, leaving `🧱 **HANDED OFF:**` cleanly in its place right above `🪢 **LINKS:**`:
  ```markdown
  - [-] #task Implement OAuth v1 [cancelled:: 2026-11-30] [id:: dev__oauth-v1] ^oauth-v1
    - 🧱 **HANDED OFF:** [[#^deploy-auth]] • [[docs#^auth-guide]] → [[#^oauth-v2]]
    - 🪢 **LINKS:** superseded by [[#^oauth-v2]]
  ```
- **When 0 dependents moved** (or `T` was already closed): **no `HANDED OFF` line is written.** Zero clutter.
- **Reopen + re-close behavior:** `reconcile_blocks_lines` never touches `HANDED OFF`. If `S` is reopened, gains a new dependent `D3`, and is closed again with the same `T`, merge `D3` into the existing `HANDED OFF` line for `T` (deduplicated, BK21 sorted); if closed with a different `T2`, insert a second `HANDED OFF` line right below the first.
- **Reader tolerance:** Accept optional/missing emoji, `->` or `→`, `·`/`,` separators; writer always emits canonical `🧱 **HANDED OFF:** … → …`. Excluded from `is_dependency_line`, `is_blocks_line`, `is_relation_line`, Task Link / Pomodoro scanners, tree-close, and text mentions (M2). Included in `ManagedLinkKind::HandedOff` (`task_children.rs`), `is_managed_link_line`, and `collect_done` / `task_move` link rebasing.

#### Obsidian live-chip rendering (`bob-ledger-tools`)

Rendered in Live Preview and Reading view by reusing the exact `bob-dep-row` / `bob-dep-chip` / `bob-relation-arrow` DOM and CSS tokens (zero new palette, constant line height, toggled alongside `DEPENDS ON` / `BLOCKS` / `LINKS` by `toggle-dependency-chips`):

**Clean hand-off (`superseded by`, `implemented by`, `verified by`, `merged into`):**
```text
[-] Implement OAuth v1
    🧱 handed off  ( ? Deploy auth )  ( ? Auth guide ↗ docs )  →  ( ○ Implement OAuth v2 )   2 moved
    🪢 links to    superseded by →  ( ○ Implement OAuth v2 )
```

**Mixed case (`T` itself waited on `S` and was freed; `D1` and `D2` were handed off to `T`):**
```text
[x] Fix login bug
    🧱 was blocking  ( ○ Verify login fix )                                                  ✓ freed 1
    🧱 handed off    ( ? Ship release v2 )  ( ? Announce fix ↗ docs )  →  ( ○ Verify login )  2 moved
    🪢 links to      verified by →  ( ○ Verify login fix )
```

**Visual & interactive details:**
- **Muted historical tone:** Uses `.bob-dep-row.bob-blocks-row.bob-handoff-row.is-frozen` (`opacity: 0.68`, matching frozen `🧱 was blocking`), with no `＋`/`×` editing controls and no `🔑` badges.
- **Live status boxes on every chip:** Both the moved dependents and the destination chip `T` resolve live against the Tasks memo! Later, when `Verify login fix` completes and `Ship release v2` unblocks and finishes, glancing back at `Fix login bug` shows `( ✓ Ship release v2 ) ( ✓ Announce fix ) → ( ✓ Verify login fix )` automatically — never dashed-stale, because the hand-off is immutable history.
- **Clickable & keyboard-accessible:** Every chip (both moved dependents and destination `T`) supports click / Mod-click / Enter to jump, plus native Obsidian hover preview.
- **Informative tooltips:**
  - Row tooltip: `Dependencies handed off when this task closed · click any chip to open`
  - Moved-dependent chip tooltip: `"Ship release v2" — dev.md — Blocked · handed off to "Verify login fix"` (adds `· still waiting on it` when `D`'s live `dependsOn` still includes `T`).
  - Destination chip tooltip: `"Verify login fix" — dev.md — Ready · received 2 handed-off dependencies`
- **Dense rows:** Wraps cleanly between chips (never mid-chip); when a line moves 4+ dependents, wraps before `→` cleanly or keeps the trailing tabular summary (`N moved`) right-aligned in `.bob-dep-summary`.
- **Cursor gestures on raw line:** `Ctrl+Enter` / `Alt+]` / `Alt+[` act root-only on the link under the cursor without reformatting the row (matching `BLOCKS` / `LINKS`), and `Ctrl+Shift+P` opens the owning task's Task Card.

---

## 4. End-to-End UX Across Every Surface

Following Bob's authoring-indication style (`docs/task-relations.md` CL6 / CP6 / ML7: *"Name the task, change the verb, use the glyph, stay calm"*):

### Canonical copy & visual cues

| Surface | Context | Copy / Presentation |
| --- | --- | --- |
| **Label suggestion meta (nav)** | Cancel / complete with `transfer_dependents` | `⊘ cancels · ↪ deps` / `✓ completes · ↪ deps` |
| **Label capsule (Mac)** | Same | Existing `circle.slash cancels` / `checkmark.circle completes` capsule + muted `↪ deps` badge |
| **`bob relations list`** | Human row | `⊘ cancels source · hands off deps` / `✓ completes source · hands off deps` |
| **Nav consequence strip** | `T` open, 1 dependent `D` | `✓ Completes “S” · 🧱 hands off “D” to “T”` |
| **Nav consequence strip** | `T` open, `N ≥ 2` dependents | `✓ Completes “S” · 🧱 hands off N dependents to “T”` |
| **Nav consequence strip** | Mixed (`T` waits on `S` + `N` others) | `✓ Completes “S” · frees “T” · 🧱 hands off N dependent(s) to “T”` |
| **Nav consequence strip** | `T` already closed | `✓ Completes “S” · “T” is Done — unblocks N dependent(s) as usual` (amber caveat) |
| **Nav consequence strip** | Cycle detected | `⟲ “D” would wait on “T”, which already waits on it` (red, row disabled) |
| **Nav Return hint** | ≥1 dependent will move | `↵ complete & hand off` / `↵ cancel & hand off` (0 dependents keeps `↵ link & complete` / `↵ link & cancel`) |
| **Nav result notice** | 1 / N moved | `🪢 S — verified by → T · ✓ done · 🧱 handed off “D” → “T”` (or `handed off N dependents → “T”`) |
| **Capture CLI / Mac preview** | Under the `✓` / `⊘` row | `🧱 handed off 2 dependents → “T”` (`would hand off` in `--dry-run`), followed by `⛓ “D”  now waits on “T”` (`would wait on`) |
| **Capture / Mac warning** | `S` had open prerequisites `P` left behind | `⚠ “S” waited on “P”; “T” does not · add &note:id` |
| **Rename warning** | `bob relations rename` touching configured key | `“{label}” is configured in config.yml — update relations.labels` (or legacy key name if loaded from legacy list) |

### Keeping `capture-complete` fast (Zero Vault Scans!)

`docs/task-relations.md` CL7 / CP7 enforces that `capture-complete` **never scans the vault** (one file read for `S`, one for `T`). Because `capture-complete` already reads `S`'s note file, it can inspect `S`'s `🧱 **BLOCKS:**` child line at **O(1) single-file cost**:

- If `T` is closed (known from the 1-file read of `T`), `relation_cancel` / `relation_complete` immediately surfaces the amber caveat (`“T” is already Done — dependents unblock as usual`).
- If `T` is open and `S` has a `BLOCKS` line listing `k` entries (excluding `T`), `capture-complete` shows `· hands off k dependent(s) to “T”` instantly while typing. If `S` has no `BLOCKS` line (e.g., `blocks_lines: false`), it shows `· hands off any dependents to “T”`.
- Once the token settles, **Mac Capture's live `--dry-run` preview** (`bob capture --dry-run`) runs the authoritative full-vault `DEPENDS ON` scan and displays every moved dependent by title (and any cycle refusal!) before the user submits.
- In **Obsidian**, `bob-ledger-tools` already maintains the live in-memory reverse dependency index (`blocksDependentsIndex(memo)`), so the consequence strip and cycle guard in the Links / Linked-from stage are exact and instant before Return.

### Additive JSON contract (`schema_version` stays `1`)

All new fields are strictly additive and omitted when false/empty so existing callers stay byte-identical:

- **`capture-complete` (`relation_label`) & `capture-parse` & `bob relations list`:**
  - Row / span gains `transfers_dependents: true` when enabled.
  - `relation_cancel` / `relation_complete` gains optional `transfers_dependents: true` and `target_closed: true` (when `T` is closed).
- **`capture` (`--dry-run` and commit), inside `relation_cancels[]` and `relation_completes[]`:**
  - `handoff`: `{ targets: [{path, block_id, text}], dependents: [{path, line, block_id, text}], skipped_reason?: "target_closed", skipped_readonly?: [...], absorbed_plain_links?: [...], prerequisites_left?: [...], minted_dependent_block_ids?: [...], message }`.
  - Refusal codes: `relation_handoff_dependency_cycle`, `relation_handoff_unencodable_target`.

---

## 5. Reliability, Semantics & Edge-Case Matrix

### The commit-time decision flow

Like cancel and complete labels (`CL1`, `CP1`), dependency hand-off **fires once, at commit** — never on reconcile, `bob relations rename`, hand-edits of `LINKS`, unlink, relabel-away, or an `Unchanged` re-add.

```mermaid
---
title: "When does a closing relation hand off dependents?"
accTitle: "Dependency hand-off decision flow"
accDescr: "Four checks decide whether committing a closing relation label links only, skips hand-off, refuses a cycle, or repoints dependents before closing S."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 200
---
flowchart TD
  Q1{{"`**Closes open S?**`"}}
  Q2{{"`**Target T open?**`"}}
  Q3{{"`**Dependents D ≠ T?**`"}}
  Q4{{"`**Cycle-free?**`"}}
  NOOP["`**Link only**<br/>Closed or unchanged`"]
  FALLBACK["`**Skip hand-off**<br/>Unblock D normally`"]
  CLOSE_ONLY["`**Normal close**<br/>No HANDED OFF row`"]
  REFUSE["`**Refuse atomically**<br/>Zero writes`"]
  EXEC["`**Hand off, then close**<br/>Repoint D → T; write<br/>HANDED OFF on S`"]
  Q1 -->|No| NOOP
  Q1 -->|Yes| Q2
  Q2 -->|No| FALLBACK
  Q2 -->|Yes| Q3
  Q3 -->|No| CLOSE_ONLY
  Q3 -->|Yes| Q4
  Q4 -->|No| REFUSE
  Q4 ==>|Yes| EXEC
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class Q1,Q2,Q3,Q4 decision
  class EXEC outcome
  class REFUSE risk
```

*Figure 2: Dependency hand-off fires once at commit only when an open source closes into at least one open target without creating a cycle; closed targets fall back to ordinary unblock recovery.*

### Exhaustive edge-case rules

| Edge case | Required behavior |
| --- | --- |
| **Order of staged mutations (MG9)** | Repoint every `D → T`, stamp `T`'s `[id::]`, absorb plain links, update `BLOCKS`, and write `HANDED OFF` on `S` **before** running close/cancel recovery on `S`. Guarantees **zero transient unblocks**, zero spurious `[unblocked:: today]` stamps, and zero spurious successor offers for moved `D`. |
| **`T` itself depends on `S` (MG6)** | Exclude `T` from the repoint set. `T`'s `DEPENDS ON: [[S]]` remains, `S`'s `BLOCKS` keeps `[[T]]` (freezing as `🧱 was blocking (T) ✓ freed 1`), and closing `S` recovers `T` (offering `T` as a successor on complete!). |
| **`D` already depends on both `S` and `T`** | Deduplicate `D`'s `DEPENDS ON` and `[dependsOn::]` to one canonical `[[T]]` link (preserving link order). Still list `D` in `S`'s `HANDED OFF` (since `D`'s link to `S` was folded into `T`). |
| **Cycle (`T` already reaches `D`, directly or transitively)** | Validate the full proposed batch graph via `merge_dependency_edges` (which includes explicit `DEPENDS ON`, `^prj` project dependencies, and implicit resident → `^prj` edges). Refuse atomically before any write (`relation_handoff_dependency_cycle`). |
| **`D` is a `^prj` whose project (or subproject) contains `T`** | Caught automatically by `merge_dependency_edges` (resident `T → ^prj(D)` + proposed `^prj(D) → T` forms a cycle). Refused atomically. |
| **`S` is a `^prj` Project Task** | Explicit open dependents whose `DEPENDS ON` names `[[proj#^prj]]` **are** handed off to `T`. Implicit residents of `S`'s project note (tagged `#prj_is_blocked`, no `DEPENDS ON` link) are **not** repointed; they stay open and lose `#prj_is_blocked` per existing `^prj` close rules. |
| **Plain `LINKS` between `D` and `T` (§22 / MG21)** | Repointing joins `(D, T)` with a dependency, so any unlabelled `🪢 LINKS` entry between `D` and `T` (in either direction) is absorbed in the same commit (and its `LINKED FROM` mirror updated). Labelled relations stay untouched. `bob task reconcile` stays a strict no-op. |
| **Closed dependents (`[x]` / `[-]`) referencing `S`** | Never touched. Closed tasks keep historical `DEPENDS ON: [[S]]`. |
| **Open dependent `D` in previous daily note (read-only)** | Never mutate the previous daily note; warn, skip `D`, and omit `D` from `S`'s `HANDED OFF` line. |
| **Malformed `DEPENDS ON` on `D` (R10)** | Preserve untouched conservatively and warn (never corrupt malformed lines). Unresolved links alongside `[[S]]` stay verbatim with R4 `[dependsOn::]` breadcrumbs kept. |
| **Open dependent `D` has no `^block-id`** | Mint `^block-id` via `mint_block_id` inside the staged write so `T`'s `BLOCKS` and `S`'s `HANDED OFF` always emit valid links. |
| **New target `T` created by `~~` (`New task ~~old:s\|"superseded by"`)** | `plan_item_relations` runs *after* `T` and any `&`/`*` on `T` are staged (`src/native/capture/plan.rs` lines 5248 & 6878). Cycle checks automatically see `&` edges on the new `T`! |
| **Multi-item bulk capture chain (`v1 → v2 → v3`)** | Because `CaptureBatchPlanner` layers staged overlays sequentially across items, Item 2 observes `D → v2` from Item 1 and hands `D` off to `v3`, leaving an intact relay history on both `v1` and `v2`. |
| **Unreconciled open `D` with non-`[?]` checkbox** | If an open `D` somehow carried `[ ]`/`[*]`/`[/]` while listing `[[S]]` in `DEPENDS ON`, keeping `D` blocked (`[?]`) or letting reconcile enforce it: better to set `[?]` if `D` was `[ ]` (and leave `[*]`/`[/]` consumption to existing rules or reconcile) so `reconcile` stays a no-op. |
| **`S` is reopened or relation is unlinked / relabelled away** | Never un-transfers `D` back to `S` and never deletes `S`'s `HANDED OFF` line (matches `CL1` / `CP1` / `ML1`). |
| **`starts after` (`successor_labels`) pointing at `S`** | Untouched (relations are not dependencies). On `complete_labels`, `starts after` sources still join normal successor offers; on `cancel_labels`, emit `task_merge`'s `successors_orphaned[]` heads-up if any exist. |
| **Target `T`'s lane, schedule, priority, freshness** | Unchanged (`decisions:task-lanes-are-sticky` — `T` owns its own metadata; Bob never auto-links `T` into a Pomodoro). |
| **File write order (crash safety)** | Stage & write destination `T`'s note → dependents `D`'s notes → daily note → source `S`'s note **last** (matches `docs/task-merge.md` §7). A partial failure leaves `S` open and recoverable, never silently dropping a dependency. |

---

## 6. Cross-Repo Architecture: Rust Engine + Obsidian Strategy

### Shared Rust engine (`bob-cli`)

Extract the dependency-repointing core currently embedded in `src/native/task_merge/retirement.rs` (`find_open_dependents`, `validate_repoint_cycles`, `repoint_dependents`, `absorb_plain_links_between`, `stamp_target_dependency_id`, `add_blocks_entry`, `remove_blocks_entry`, `remove_cancelled_prerequisite_mirrors`, `source_prerequisites`) into a dedicated pure module:

- **`src/native/task_dependencies/handoff.rs`**
  - Line parser, formatter, and slot planner for `🧱 **HANDED OFF:**`.
  - Pure `plan_dependency_handoff(snapshot, request, context)` operating on `&BTreeMap<PathBuf, String>` with zero filesystem I/O.
  - Consumed by **all three** callers:
    1. `src/native/capture/relations_cancel.rs` (before `plan_task_cancel`)
    2. `src/native/capture/relations_complete.rs` (before `complete_existing_task`)
    3. `src/native/task_merge/retirement.rs` (replacing its private copy and gaining `🧱 **HANDED OFF:**` provenance on `S`!)
- Note one subtle capture detail: today `relations_cancel.rs` and `relations_complete.rs` build a recovery snapshot on demand (`staged_snapshot_for_recovery`) while `relations_merge.rs` calls `load_staged_snapshot(planner, bob_dir)` (which registers merge read guards on `CaptureBatchPlanner`). When a cancel or complete commit has a `transfer_dependents` edge on an open source and open target, it should load the same guarded staged snapshot so preimage checks cover every scanned note (guaranteeing no concurrent edit sneaks a new dependent or cycle in between scan and commit!).

### Obsidian (`bob-navigation-hotkeys`): Pure-JS twin vs. `bob` CLI subprocess?

This is the sharpest architectural trade-off in the project, because `bob-plugins` already uses **both** patterns for relation effects:
- `cancel_labels` (§17 CL8) and `complete_labels` (§18 CP8) run **pure JS** inside `594-plugin-relation-edit.js` (pinned by shared JSON vectors from `bob-cli`).
- `merge_labels` (§21 ML8) shells out to **`bob task merge`** via `bob-ledger-tools` `api.taskMerge` (desktop-only, saving open editors first).

Which pattern fits dependency hand-off?

| Dimension | Strategy 1: Pure-JS twin in `bob-navigation-hotkeys` (Rec.) | Strategy 2: Delegate to new `bob` CLI subprocess (like `merge_labels`) |
| --- | --- | --- |
| **Why `merge_labels` needed CLI** | Merging copies arbitrary Markdown subtrees (tables, fences, continuation prose, req-depth rebasing, anchor stripping, drawer/section resolution) — ~2,500 lines of complex AST work that already existed as `bob task merge`. | Dependency hand-off ONLY edits `DEPENDS ON`, `BLOCKS`, `HANDED OFF`, and plain `LINKS` — **all of which `bob-navigation-hotkeys` already parses, cycle-checks (`findDependencyStageCycle` + `^prj` edges), and writes in JS!** |
| **Complete-label integrations** | Preserves **Mail Close confirmation** (`confirmMailCloseForPlugin`), **Req Close Audit** (`captureReqCloseOwners`), **Successor Offer Picker** (`finalizeClosedTasks`), and **`]s` Walk advancement** natively inside `594-plugin-relation-edit.js`! | Would force re-bridging mail-close, req-close audit, successor offers, and walk advancement across a CLI boundary — or splitting close from hand-off (breaking atomicity!). |
| **Desktop & Mobile** | Works on **Desktop and Mobile**. | Desktop-only when dependents exist. |
| **Editor UX & Latency** | Instant (~5ms in-memory); preserves unsaved buffers and native same-note `Ctrl+Z` Undo. | Must save all open affected editors before spawning `bob`; ~150ms latency; Undo-notice rollback instead of `Ctrl+Z`. |
| **Code duplication & drift risk** | ~250–350 lines of JS planner, mitigated by **shared conformance vectors** (`tests/fixtures/relation_handoff/vectors.json`, copied byte-for-byte into `bob-plugins`, identical to CL8 / CP8 / SU7!). | Single Rust engine (zero JS planner duplication). |

**Recommendation: Strategy 1 (Pure-JS twin in `bob-navigation-hotkeys`, pinned by shared `tests/fixtures/relation_handoff/vectors.json`).** Dependency hand-off reuses nav's existing dependency/BLOCKS/tie/cycle infrastructure cleanly, stays ~300 lines, and avoids dismantling `complete_labels`'s deep integration with `task-status-cycler`, req audit, mail close, and mobile. For cross-note writes in Obsidian, write `T` and dependent `D` notes **before** `S`'s note (matching destination-before-source safety); if a dependent write hits a preimage mismatch, refuse before closing `S` and prompt to retry!

---

## 7. Recommended Solution & Phased Rollout Plan

### Final Recommended Design (At a Glance)

1. **Config (`~/.config/bob/config.yml`):** Introduce `relations.labels` with scalar shorthand and per-label `transfer_dependents: true` (keeping legacy `*_labels` lists working as deprecated aliases until migrated):
   ```yaml
   relations:
     labels:
       duplicate of:   cancel  # or { effect: cancel, transfer_dependents: true }
       superseded by:  { effect: cancel,   transfer_dependents: true }
       implemented by: { effect: complete, transfer_dependents: true }
       verified by:    { effect: complete, transfer_dependents: true }
       starts after:   successor
       merged into:    merge
   ```
2. **Semantics:** Commit-time only, open source `S` → open target(s) `T`, downstream open dependents `D ≠ T` only, auto-mint missing `D` block IDs, full-graph cycle check (`^prj` aware), plain-link absorption (§22), repoint before close (zero transient unblock), open-target gate (closed `T` skips hand-off and lets normal recovery unblock `D`), `prerequisites_left[]` heads-up when `S` had open prerequisites.
3. **Source-task record:** Dedicated Zone 2 managed line `- 🧱 **HANDED OFF:** [[D1]] • [[D2]] → [[T]]` (M2 mention-excluded, reopen-immutable, archive-rebased, also adopted by `task_merge`), paired with muted historical live chips in `bob-ledger-tools` (`🧱 handed off (D1) (D2) → (T)  2 moved`) that sit cleanly below frozen `🧱 was blocking … ✓ freed 1` in mixed cases.
4. **Architecture:** Shared pure Rust engine (`src/native/task_dependencies/handoff.rs`) serving capture cancel, capture complete, and `task_merge`; pure-JS twin in `bob-navigation-hotkeys`; thin-client cues in `bob-mac-capture`; all pinned by `tests/fixtures/relation_handoff/vectors.json`.

### Phased Rollout (Guards & Chips Before Writers)

Following Bob's established rollout rule (`docs/task-dependencies.md` §14.12):

1. **Phase 1 — Contract, guards & chips (zero writers emit `HANDED OFF` yet):**
   - Pin grammar, semantics, copy, and HO vectors in `docs/task-relations.md` (§23) and `docs/task-dependencies.md` (§2.4 MC table).
   - Add `HANDED OFF` recognisers + M2 mention exclusion in `bob-cli` (`task_dependencies`, `task_children`, `task_block_layout`, `task_relations/mentions`, `task_relations/format`, `task_split`) and `bob-plugins` (`bob-ledger-tools`, `bob-navigation-hotkeys`, `task-status-cycler`, `block-id-prompt`).
   - Ship `bob-ledger-tools` Live Preview & Reading view `🧱 handed off` chips.
2. **Phase 2 — Config schema, shared Rust engine & Capture (`bob-cli` + `bob-mac-capture`):**
   - Implement `relations.labels` parser (with legacy `*_labels` compatibility) in `bob-cli`, `bob-navigation-hotkeys`, and `task-status-cycler`.
   - Extract `src/native/task_dependencies/handoff.rs` and wire into `relations_cancel`, `relations_complete`, and `task_merge` (giving `merged into` `🧱 **HANDED OFF:**` too).
   - Add additive JSON fields to `capture`, `capture-complete`, `capture-parse`, and `bob relations list`, plus `bob-mac-capture` badges and preview rows.
3. **Phase 3 — Obsidian commit & cues (`bob-plugins`):**
   - Implement the pure-JS hand-off planner in `bob-navigation-hotkeys` pinned against `tests/fixtures/relation_handoff/vectors.json`, wire into `594-plugin-relation-edit.js` (writing `T` and `D` notes before `S`), and add live consequence-strip / cycle-guard / Return-hint / notice copy.
4. **Phase 4 — Enable in `chezmoi`:**
   - Once `bob-cli` and `bob-plugins` are deployed across hosts, switch `home/dot_config/bob/config.yml` to `relations.labels` with `transfer_dependents: true` on `superseded by`, `implemented by`, and `verified by` (and optionally `duplicate of`).

### Two Open Questions for Bryan Before Planning

1. **Should `duplicate of` also carry `transfer_dependents: true`?** (Recommended yes, since 0-dep duplicates remain completely silent while duplicates that *do* block another task stop silently dropping dependencies — and closed canonical targets still unblock normally.)
2. **Config preference: `relations.labels` map (recommended) vs. mixed string/object entries inside `cancel_labels`/`complete_labels`?** And if `relations.labels`, confirm `transfer_dependents` vs. `transfer_deps` as the exact key name.
