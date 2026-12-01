# Minimal-Prefix Task-Type Expansion & Custom Pomodoro Name Removal

**Date:** 2026-12-01  
**Context:** `^type-cmpl-in-one-key` (`~/bob/bob.md`), Capture Panel (`bob-mac-capture`), `bob-cli` (`GRAMMAR_REVISION = 40`), `bob-plugins`  
**Governing Decisions:** `decisions:mac-capture-is-a-thin-client`, `decisions:pomodoro-theme-is-one-component`, `decisions:capture-sigils-say-where-what-how`, `decisions:capture-reserves-clock-tags`, `decisions:capture-percent-o-writes-off`, `decisions:capture-task-directives-are-line-owned`, `decisions:gap-fill-tokens-pin-the-clock`, `decisions:named-clock-pins-record-their-placeholder`, `decisions:theme-hide-is-recent-only`, `decisions:open-pomodoro-names-follow-task-links`, `decisions:theme-hue-is-config-pin-exempt-area-hash`, `decisions:theme-prefs-live-in-per-host-journal`, `decisions:bare-start-fits-before-next-event`, `decisions:bob-cli-releases-ride-a-daily-train`

---

## Executive Summary & Verdict

1. **Is minimal-prefix auto-expansion a good idea?** **Yes — with targeted adjustments.** Your configured `types:` vocabulary has 7 types (`BUILD`, `CHORE`, `FIX`, `MEET`, `PLAN`, `READ`, `WRITE`), and every single one already has a unique 1-character prefix (`b`, `c`, `f`, `m`, `p`, `r`, `w`). Auto-expanding on the minimal unambiguous prefix turns your highest-frequency capture tags (`#f`, `=f`, `x=f`) from 2–4 keystrokes plus visual confirmation into a single deterministic keystroke.
2. **Should we disallow custom (unconfigured) Pomodoro names?** **Yes — scoped strictly to writes/creation/naming when `types:` is configured.** Disallowing custom Pomodoro names is not merely nice cleanup; it is **structurally coupled** with eager `=` / `x=` expansion. Today, `=f` and `x=f` allow arbitrary new names (`#"F"`), so auto-expanding `=f` → `=fix` would make custom names like `=finance` untypable, while keeping custom names open causes typos (`=f` when no `FIX` row exists today) to silently create `- [ ] (..) — F`. Empirically, you have already stopped using custom Pomodoro names: across **738 Pomodoros over the last 36 consecutive days (2026-10-28 through 2026-12-01)**, **0** used an unconfigured name or inventory label (last unconfigured name: 2026-10-19; last inventory label: 2026-09-29). Read-only history, unconfigured vaults, composites (`BUILD + FIX`), and `bob gcal sync` (`MEET`) must remain intact.
3. **What is the best implementation architecture?** **Put expansion in `bob capture-rewrite --cursor --expand-types` (new additive rule `expand_type_prefix`, `GRAMMAR_REVISION` 40 → 41) paired with Mac Capture's existing `CaptureTypeAheadHold` and native undo-grouped edits** (Option 2). Do **not** drive auto-expansion from `bob capture-complete` (70–160 ms debounced latency races fast typists, and live completion results include substring matches, child-task-link matches, and running-session filters that break uniqueness), and do **not** implement it locally in Swift (violates `decisions:mac-capture-is-a-thin-client` and cannot run the parser-backed `type_leads` gates).
4. **What requirement adjustments are justified?** Ten concrete refinements (**A1–A10**) fix real UX traps surfaced in the live code and probes — most notably: strict prefix-only matching (preventing `#o` → `CHORE`), reserved clock-tag competition (`#off`/`#on`), 2-step Backspace with `capture.type_leads`, multi-char prefix revert generalization, one-shot `Tab` focus-escape suppression, suffix overtype absorption on `=`/`x=` (and *not* on `#<type>` prose), and keeping quoted inputs (`#"`, `=#"`, `x=#"`) manual so composites like `=#"BUILD + FIX"` remain typable.

---

## 1. Empirical Baseline: Your Vault, Config & Latencies

### 1.1 Configured Types & Leads (`~/.config/bob/config.yml`)

| Configured Type | Hue | 1-Char Prefix | `capture.type_leads` | Last 36 Days (2026-10-28..12-01) |
|---|---|---|---|---|
| `BUILD` | `yellow` | `b` (unique) | `"Build"` | 205 |
| `CHORE` | `magenta` | `c` (unique) | *(none)* | 46 |
| `FIX` | `red` | `f` (unique) | `"Fix"` | 158 |
| `MEET` | `blue` | `m` (unique) | *(none)* | 72 |
| `PLAN` | `auto` | `p` (unique) | `"Plan"` | 131 |
| `READ` | `green` | `r` (unique) | `"Read"` | 57 |
| `WRITE` | `violet` | `w` (unique) | `"Write"` | 66 |
| *Composites* | — | — | — | 3 (`BUILD + FIX` ×2, `PLAN + BUILD` ×1) |
| *Unconfigured / Custom* | — | — | — | **0** |
| *Inventory labels* | — | — | — | **0** |
| **Total** | **7 types** | **100% 1-key unique** | **5/7 have leads** | **738 Pomodoros** |

Additional config settings:
- `plan.exempt: [PLAN]`, `plan.default_type: CHORE`, `plan.inventory_labels: [LATER, MISC, NEW FEATURES]`.
- `bob types list -a --format json` reports `configured: 7, known: 77, hidden: 71` — all 70 historical unconfigured names were already hidden on 2026-10-26/27 in `~/bob/.bob/themes/*.jsonl`.
- Across all 3,118 historical daily notes in `~/bob/202*/20*.md`: unconfigured Pomodoro names occurred 265 times historically (last on **2026-10-19**: `MEMORY`, `PUBLIC`, `BUGS`), and `inventory_labels` occurred 10 times ever (last on **2026-09-29**: `MISC`, `NEW FEATURES`, `LATER`). `_templates/daily.md` contains only `- [ ] () — PLAN`.

Two immediate consequences of this baseline:
1. **5 of your 7 types have `capture.type_leads` configured**, representing **617 of your 735 non-composite Pomodoros (84%)**. Any `#<type>` expansion design that ignores `type_leads` or breaks `TypeLeadPeel` Backspace will silently regress your daily workflow.
2. **Every configured type is 1-key unique today**, so `^type-cmpl-in-one-key`'s intuition holds cleanly — *provided* we keep `plan.inventory_labels` (`MISC` would collide with `MEET` on `m`!) out of the expansion vocabulary.

### 1.2 Measured `bob` Subprocess Latencies (5-Run Medians)

| Subcommand | Median | Min | Max | Notes |
|---|---:|---:|---:|---|
| `bob capture-rewrite -c 2 -f json -- '#f'` | **10.5 ms** | 9.8 ms | 12.4 ms | No vault scan; pure grammar + config |
| `bob capture-complete -c 2 -f json -- '#f'` | **20.3 ms** | 19.8 ms | 112.1 ms | Scans vault/theme usage + today's daily note |
| `bob capture-complete -c 2 -f json -- '=f'` | **19.9 ms** | 19.2 ms | 20.6 ms | Scans today's daily note + linked tasks |
| `bob capture-complete -c 3 -f json -- 'x=f'` | **19.6 ms** | 19.3 ms | 21.1 ms | Scans today's daily note + schedule |
| `bob capture-parse -f json -- '#f'` | **24.9 ms** | 23.1 ms | 111.4 ms | Full capture analysis + live preview |

In `bob-mac-capture`, `CapturePanelModel` also waits `debounceNanoseconds = 50_000_000` (50 ms; `CapturePanelModel.swift:1988`) before running `capture-parse` / `capture-complete`, whereas `startCaptureRewrite` fires **immediately without debounce** and can engage `CaptureTypeAheadHold` (200 ms deadline, 32-key buffer; `CapturePanelController.swift:304, 2927–3111`).

---

## 2. Critique of the Proposal & Justified Requirement Adjustments

### 2.1 Why the Proposal Is Fundamentally Sound

- **High leverage on daily ergonomics:** Prefixing a task with `#f` or starting/logging a Pomodoro with `=f` / `x=f` happens dozens of times per day. Eliminating the `Tab`/`Return` confirmation step (and avoiding a popup flicker for unambiguous keys) makes capture feel instantaneous.
- **Resolves a real policy asymmetry:** Today, `#<type>` already rejects unconfigured names with `type_not_configured` (`resolve_accepted_type_name` in `src/native/capture_language/type_marker.rs:1016`), whereas Pomodoro names (`=`, `x=`, `capture-pomodoro-name`, `bob ref today -p`) still allow arbitrary unconfigured names with a soft `theme_not_configured` warning (`src/native/capture/budget.rs:138`). Closing Pomodoro creation to configured `types:` makes `decisions:pomodoro-theme-is-one-component` symmetric across tasks and Pomodoros.
- **Strong coupling between the two halves:** Without closing custom Pomodoro names, eager `=f` → `=fix` expansion is actively harmful: typing a custom name like `=finance` or `=foo` would expand on `f` into `=fixinance` / `=fixoo`. Conversely, once Pomodoro names must come from `types:`, auto-expanding `=f` → `=fix` has zero ambiguity and eliminates the trap where `bob capture '=f'` silently creates a Pomodoro named `F`.

### 2.2 Hidden UX Traps & Edge Cases Uncovered

Inspecting `bob-cli`, `bob-mac-capture`, `bob-plugins`, and probing live CLI output surfaced **seven non-obvious failure modes** that a naive implementation would hit:

#### Trap 1: Substring Matches Inside `capture-complete` (`#o` → `CHORE`)
Live probe of `bob capture-complete -c 2 -f json -- '#o'` returns **exactly one** configured candidate (`CHORE`), because `capture-complete` falls back to substring matching (`match_rank == 2`). The same happens for `#n` → `PLAN`, `#u` → `BUILD`, `#h` → `CHORE`, `#x` → `FIX`. Auto-expanding on "1 candidate in `capture-complete`" would turn a typo like `#o` (user intending `#off`!) directly into `#chore `. **Uniqueness MUST be strictly prefix-only (`starts_with`) on normalized configured keys.**

#### Trap 2: Reserved Clock Tags (`#off`, `#on`, `#offclock`, `#off-clock`, `#untracked`)
Per `decisions:capture-reserves-clock-tags` and `decisions:capture-percent-o-writes-off`, clock tags share the exact `#` edge grammar with `#<type>`, and `#on` has no `%` directive alternative. While none of your current 7 types start with `o` or `u`, adding a future type like `OPS` or `UPKEEP` would silently hijack `#o` / `#u` before the user could type `#off` or `#on` unless reserved clock-tag slugs compete as prefixes in `#<type>` context. Including reserved clock tags as non-expanding competitors costs zero keystrokes for your current 7 types and future-proofs `#off` / `#on`.

#### Trap 3: `capture.type_leads` (84% of Your Pomodoros) & 2-Step Backspace
`CapturePanelModel.swift:15431–15468` (`applyTaskTypeLeadReplacement`) already inserts a leading task type and its lead in **two distinct native undo edits** (`d0 = "#fix "`, `d1 = "#fix Fix "`) and arms `typeLeadPeel` (`CapturePanelModel.swift:1946, 4026–4035`), which sits **first in the `.deleteBackward` chain** (`CapturePanelController.swift:2217–2245, 2370`).
- If auto-expansion skipped `type_leads`, 5 of your 7 configured leads (`Build`, `Fix`, `Plan`, `Read`, `Write`) would become dead code whenever you type `#f` instead of opening the menu.
- If auto-expansion inserts the lead (`#f` → `#fix Fix `) and a single Backspace wiped both `"Fix "` AND `"fix "` back to `#`, you could no longer peel just the lead when writing a title that doesn't start with `"Fix "` (e.g., `#fix Broken parser` → peel `"Fix "` with 1 Backspace, keep `#fix `).
- **Clean resolution:** Keep the existing 2-edit insertion and make Backspace **2-step when a lead was inserted**:
  1. 1st Backspace peels `"Fix "` → `#fix ` (existing `deleteTypeLeadInEditableTextView`), **keeping the type-expansion revert arm alive for `#fix `**.
  2. 2nd Backspace reverts `#fix ` → `#` and reopens task-type completion.
  - For lead-less expansions (`#c` → `#chore `, trailing `Buy milk #f` → `Buy milk #fix`, `=f` → `=fix`, `x=f` → `x=fix`), **1st Backspace** reverts immediately.

#### Trap 4: Multi-Character Minimal Prefix Generalization
For a 1-char trigger (`#f` → `#fix `), reverting to "bare `#`" and reverting to "trigger minus the last typed character" are identical (`#`). For a multi-char minimal prefix — e.g. if you later add `BUG` alongside `BUILD`, so `#b` and `#bu` are ambiguous and `#bui` expands to `#build ` — reverting all the way to `#` throws away `bu`, whereas reverting to `#bu` (one character shorter than the expanding trigger) preserves the shared prefix, reopens the filtered menu (`BUILD`, `BUG`) so pressing `g` immediately gives `#bug `, and **by definition can never re-trigger auto-expansion** (since `#bu` is non-unique).

#### Trap 5: Muscle-Memory Overtyping & the `Tab` Focus-Escape Trap
Once `#f`, `=f`, or `x=f` auto-expands on the first letter, ingrained habits ("type `#fix⇥`", "type `=fix⏎`", "type `#f␣`") will fire for weeks:
1. **`Tab` focus-escape trap (`CapturePanelController.swift:1646–1661`):** When the completion menu is closed, `applyTabEditorAssist` returns `false`, letting AppKit interpret `Tab` as **next-key-view focus traversal** — ejecting focus out of the text editor! If you type `#f⇥` or `=f⇥` out of muscle memory after `#f` already expanded and closed the menu, you would lose editor focus. **Fix:** Arm a one-shot untouched post-expansion `Tab` absorber that consumes a single immediate `Tab` as a no-op (keeping focus in the editor).
2. **Letter overtyping (`=fix` vs `#fix `):**
   - On `=` / `x=` / `@r:id#` / `@r:id=` (`=b` → `=build`), **no ASCII letter can legally follow the Pomodoro name** (only digits for count like `=build2`, `~`/`-` for clock like `x=build~0930`, whitespace, or Return). Therefore, absorbing the remaining suffix letters (`u`, `i`, `l`, `d`, case-insensitively, one character at a time while untouched) turns muscle-memory `=build⏎` into `=build⏎` instead of `=builduild⏎` — with **zero false positives**!
   - On `#<type>` (`#c` → `#chore `, `#f` → `#fix Fix `), **prose starts immediately** (`#chore Handle...`, `#fix Issue...`, `#build Update...`). Absorbing letters `h`, `i`, `u` would **silently eat the first letter of the user's task title**! Therefore, **NEVER absorb letters on `#<type>`**; at most absorb **one redundant immediate `Space`** when `#<type>` already inserted a trailing space (so `#f␣` doesn't produce double spaces `#fix  `).

#### Trap 6: `=` vs `=#` vs `x=` Asymmetry, Child-Task Search, & Live Running-Session Quirk
Three discoveries from live `bob capture-complete` probes:
1. **Child-task-link search pollutes `=f`:** Live probe of `bob capture-complete -c 2 -f json -- '=f'` returned **three** candidates: `FIX`, `#"F"`, **and `CHORE`** (with `match_count: 1`, `child_count: 2`) because one of today's tasks linked under `CHORE` contains the letter `f`! Even after removing `#"F"`, `capture-complete '=f'` still returns 2 candidates. Computing prefix uniqueness from **static configured `types:`** solves this cleanly, *with one explicit trade-off to acknowledge*: typing `=foo` to search today's Pomodoros by a linked child task's word will expand on `=f` instead of searching. To browse today's Pomodoros and their linked tasks by text, the user types `=#` (or hits Backspace if they want bare `=`) — a minor trade-off since every Pomodoro has a configured type and picking by type is now 1 keystroke.
2. **Running-session filter hides `FIX` on `x=fix`:** While `FIX` is currently running, `bob capture-complete 'x=fix'` returns **0 candidates** (filtering out running sessions), even though logging a past clock-pinned `x=fix~0930` is legal per `decisions:named-clock-pins-record-their-placeholder`. Static config-based expansion handles `x=f` → `x=fix` → `-0930` (`x=fix~0930`) seamlessly regardless of what is currently running.
3. **Bare `=` has no completion menu by design:** Typing bare `=` returns `context: null` so `=⏎` immediately starts the next planned Pomodoro with a live preview (whereas `=#` opens `pomodoro_start_name`, and bare `x=` opens `pomodoro_past_name`). Therefore:
   - `=f` → `=fix` → Backspace reverts to bare `=` (and asking Bob for completion at `=` naturally keeps the menu closed so `=⏎` still works, while typing `b` gives `=build` and typing `#` opens the menu).
   - `=#f` → `=fix` → Backspace reverts to `=#` and reopens `pomodoro_start_name`.
   - `x=f` → `x=fix` → Backspace reverts to `x=` and reopens `pomodoro_past_name`.

#### Trap 7: Fast Sigil-Alias Chords (`\f`, `Buy milk /f`), Quotes, Composites, & Trailing `#`
- **Fast `\f` and `Buy milk /f` race:** In `CapturePanelModel.swift:21552–21591`, `isMeaningChangingAlias` currently returns `false` for `\` and `/`. If you fast-chord `\f` (15–30 ms between keys), `f` arrives before `\` → `#` completes and cancels the rewrite, leaving literal `\f`. Extending `holdInputUntilRewrite: true` narrowly to `\` / `/` at valid hash-alias edges lets `CaptureTypeAheadHold` buffer `f`, apply `\` → `#`, and replay `f` into `expand_type_prefix` → `#fix ` (while fast `\\` still replays onto `#` and hits `hashAliasLiteralArm` → literal `\`).
- **Quoted composites (`=#"BUILD + FIX"`):** Live dry-run confirmed `=build+fix` produces an unconfigured literal `BUILD+FIX` (no spaces around `+`), whereas a real composite requires quotes: `=#"BUILD + FIX"`. **Suppressing auto-expansion inside quotes (`#"`, `=#"`, `x=#"`)** guarantees composites and manual multi-word entry remain cleanly typable without fighting auto-expansion.
- **Trailing `#<type>` (`Buy milk #f` → `Buy milk #fix`):** Matches `src/native/capture_complete/task_types.rs:647–653` — no trailing space (and no extra space when whitespace already follows, e.g., `#f Buy milk` → `#fix Buy milk`), with completion kept closed so `Return` submits immediately.
- **Prefix-of-another-type vocabularies (`PLAN` + `PLANNING`):** If a user configures both `PLAN` and `PLANNING`, typing `#plan` still matches 2 configured prefixes (`plan`, `planning`) and **must not** auto-expand; the user either finishes with `Space`/`Tab` (accepting `PLAN`) or types `n` (`#plann` → `#planning `).
- **Hidden configured types (`decisions:theme-hide-is-recent-only`):** Uniqueness must be computed over **all** configured types regardless of hidden state so hidden configured types remain typable and behavior stays purely config-driven.

### 2.3 Summary of Justified Requirement Adjustments (A1–A10)

| ID | Original Requirement / Assumption | Recommended Adjustment | Why Justified |
|---|---|---|---|
| **A1** | Expand when unique match in task-type completion | **Strictly prefix-only** uniqueness against `types:` keys (never substring) | Prevents `#o` → `CHORE`, `#n` → `PLAN`, `#u` → `BUILD` false expansions |
| **A2** | Compete only against configured `types:` | In `#<type>` only, include **reserved clock-tag names** (`off`, `on`, `offclock`, `off-clock`, `untracked`) as non-expanding prefix competitors | Preserves `decisions:capture-reserves-clock-tags` (`#on` has no `%` directive); 0 cost for your 7 types |
| **A3** | `#f` → `#fix ` and 1 Backspace → `#` | Preserve **`capture.type_leads`** (`#f` → `#fix Fix `) with **2-step Backspace**: 1st peels `"Fix "` → `#fix `, 2nd reverts `#fix ` → `#` + menu | 5/7 of your types have leads (84% of usage); integrates cleanly with existing `TypeLeadPeel` |
| **A4** | Backspace reverts to bare `#` | Revert to **trigger minus last typed char** (`#` for `#f`, `#bu` for `#bui`) and reopen completion | Identical to `#` for 1-char triggers; generalizes cleanly to multi-char prefixes without re-expansion loops |
| **A5** | No special post-expansion key handling | Consume 1 untouched **`Tab`** as no-op; absorb remaining **suffix letters on `=`/`x=`/`@r:id#` only** (never letters on `#<type>`); absorb 1 redundant `Space` on trailing-space `#<type>` | Prevents `Tab` from ejecting editor focus (`applyTabEditorAssist`) and absorbs `=fix` / `#f␣` muscle memory without eating prose |
| **A6** | `=` and `x=` both reopen completion on Backspace | Static config-only uniqueness; Backspace reverts `=f`→`=`, `=#f`→`=#` (menu), `x=f`→`x=` (menu) | Avoids child-task-link (`CHORE`) & running-session (`x=fix`) interference; preserves bare `=⏎` live preview |
| **A7** | Trailing space on `#<type>`, no space on `=`/`x=` | Follow `task_types.rs:647–653`: trailing space ONLY on leading `#<type>` not already followed by whitespace; **no space** on trailing `Buy milk #f` → `Buy milk #fix` | Matches existing completion contract and lets `Buy milk #f⏎` submit cleanly |
| **A8** | Always expand unique prefixes | **Never** auto-expand inside quotes (`#"`, `=#"`, `x=#"`), escapes (`\#`), templates (`%t`), paste, or mid-token edits; ignore `hidden` state; no expand when matched key is a prefix of another configured type | Preserves composite `=#"BUILD + FIX"`, manual escape hatch, hidden types, and `PLAN`/`PLANNING` vocabularies |
| **A9** | Scope limited to `#`, `=`, `x=` | Also expand **`@r:id#`, `@r:id=`, `^r:id#`, `^r:id=`** (`PomodoroName`, no trailing space) and hold input narrowly on `\`/`/` hash aliases; **exclude** `=/` and `=*` | Same code path (`CompletionContext::PomodoroName`), fixes fast `\f` / `/f` race; `=/` and `=*` pick only today's open rows |
| **A10** | Disallow custom Pomodoro names broadly | Enforce **only on writes/creation/naming when `types:` is configured**; preserve read-only history, unconfigured vaults, composites, and `gcal` `MEET`; retire creation of `plan.inventory_labels`; tighten CLI `select_named` to exact match | Protects 265 historical entries and unconfigured vaults while eliminating `=f` → `F` silent creation |

---

## 3. Part 1: Disallowing Custom Pomodoro Names (Impact Audit)

### 3.1 Proposed Policy Boundary

When `types:` is configured in `~/.config/bob/config.yml` (matching `#<type>`'s existing `resolve_accepted_type_name` rule):

| Category | Proposed Behavior | Rationale |
|---|---|---|
| **Creating / naming a Pomodoro via capture** (`=`, `x=`, `=#"..."`, `x=#"..."`, `@r:id#name`, `@r:id=name`, `^r:id#name`, `^r:id=name`, `bob ref today -p`) | **Hard error: `type_not_configured`** (same error code & near-name suggestion UX as `#foo`) | Symmetric with `#<type>`; prevents silent typo buckets like `F` |
| **Renaming a Pomodoro entry** (`bob capture-pomodoro-name`) | **Hard error: `type_not_configured`** for unconfigured target | Closes the Obsidian rename/set-theme bypass |
| **Composite Pomodoros** (`BUILD + FIX`, `PLAN + BUILD`) | **Allowed** when every `+`-separated component is a configured type (via `split_components`) | 3 composites used in the last 36 days; matches `decisions:pomodoro-theme-is-one-component` |
| **`bob types rename OLD NEW` & `bob types split OLD -m ...`** | Allow unconfigured `OLD` (historical source); **refuse** unconfigured `NEW`/target | Users must still be able to migrate old unconfigured history onto configured types |
| **`plan.inventory_labels` (`LATER`, `MISC`, `NEW FEATURES`)** | **Refuse creating new** Pomodoros with inventory labels when `types:` is configured; **retain read-only** classification in `bob plan` lints | Unused since 2026-09-29 (10 uses ever); avoids `MISC` colliding with `MEET` on `m` |
| **`bob gcal sync` (`MEET`)** | **Exempt / system-allowed** even if a user omits `MEET` from `types:` | Calendar sync must not fail due to theme config |
| **Vaults with empty/no `types:` config** | **Unchanged** (open vocabulary allowed) | Preserves documented PT12 contract in `docs/task-types.md` |
| **Read-only commands & historical notes** (`bob stats`, `bob types list`, `bob plan` lints, `bob task reconcile`, `bob-ledger-tools` pills) | **Unchanged** (continue reading 265 historical unconfigured entries and rendering `theme_not_configured` plan lints) | Never breaks old daily notes or historical reporting |

### 3.2 Complete Write-Path & UI Audit Across All 3 Repos

| Repo | File & Symbol | Current Behavior | Required Change |
|---|---|---|---|
| `bob-cli` | `src/native/capture/pomodoro_start.rs`, `pomodoro_past.rs`, `pomodoro_insert.rs` | Allow creating unconfigured Pomodoro; emit `theme_not_configured` warning via `capture/budget.rs:138` (`append_unconfigured_theme_warnings`) | Validate every component with `resolve_accepted_type_name` (when `types:` configured); return `CaptureError::usage_code(..., "type_not_configured")` before writing |
| `bob-cli` | `src/native/capture_pomodoros.rs:817, 1089` (`select_named_literal`, `select_named`) | Whole-slug → prefix match against today's rows → create new unconfigured | See §3.3 on prefix matching vs exact matching |
| `bob-cli` | `src/native/capture_pomodoro_name.rs:541` | Renames Pomodoro to any string, emits `theme_not_configured` warning | Refuse unconfigured target components with `type_not_configured` when `types:` configured |
| `bob-cli` | `src/native/pomodoro_themes/rename.rs:789`, `split.rs:926` | Warns `theme_not_configured` on target | Refuse unconfigured target (`NEW` / split target) when `types:` configured; keep allowing unconfigured `OLD` |
| `bob-cli` | `src/native/ref_library/today.rs:14, 74–79` | Delegates `-p NAME` to `link_existing_task` (creates if missing) | Automatically enforced via shared capture layer; update help text & tests |
| `bob-cli` | `src/native/capture_complete/pomodoros.rs` | Synthesizes `creates_pomodoro: true`, `configured: false` candidate (`#"F"`) | Stop offering unconfigured create candidates when `types:` is configured (optionally surface `refused: "type_not_configured"` on explicit unknown query, matching `task_types.rs:656`) |
| `bob-cli` | `src/native/capture_parse.rs` | Shows soft `theme_not_configured` warning in live preview | Emit blocking `type_not_configured` diagnostic on unconfigured `=` / `x=` / `@r:id#` names (matching `#foo`) |
| `bob-cli` | `src/native/plan_budget/mod.rs:45, 299, 330` | Read-only plan lints for unconfigured themes | **Keep as-is** (read-only lint for historical/hand-edited notes) |
| `bob-mac-capture` | `Sources/CaptureCore/CaptureUnconfiguredThemePresentation.swift`, `CaptureCompletionMenu.swift` | Renders "unconfigured / will create" badge & warning for Pomodoro rows | Keep graceful fallback for older `bob` versions; new `bob` no longer emits unconfigured create rows |
| `bob-plugins` | `plugins/block-id-prompt/src/076-pomodoro-theme-picker.js:699`, `plugins/bob-navigation-hotkeys/src/165-pomodoro-theme-picker.js:322`, `201-pomodoro-theme-picker-rows.js:74` | Offers `row.unconfigured = true` / `candidate.unconfigured = true` custom-name rows when typing an unknown name | When `report.configured_themes` is non-empty, refuse/suppress creating or renaming to unconfigured single names (still allow selecting/building valid composites from configured components) |

### 3.3 Subtle CLI Trade-Off: Commit-Time Prefix Matching in `select_named`

Today, `bob capture '=f'` does something subtly inconsistent depending on today's schedule:
- If today already has an open `FIX` Pomodoro, `select_named` (`src/native/capture_pomodoros.rs:1089`) prefix-matches `f` → `FIX`.
- If today does **not** have a `FIX` Pomodoro yet, `select_named` creates a brand-new unconfigured Pomodoro literally named `F`!

Once custom Pomodoro names are disallowed, we face a clean binary choice for CLI commit-time matching (`bob capture '=f'`, `bob capture 'x=f'`, `bob ref today -p f`):

- **Option A (Recommended — Strict Exact Match when `types:` is configured):** Retire prefix matching on commit when `types:` is configured; require the full configured type slug (`=fix`, `x=fix`), identical to `#<type>` (`bob capture 'Buy milk #f'` already fails with `type_not_configured` + suggestion `did you mean #fix?`).
  - *Pros:* 100% consistent regardless of whether `FIX` happens to exist on today's daily note; matches `decisions:capture-sigils-say-where-what-how`; avoids accidental prefix hits in scripts or when adding a new type (`FIX` + `FINANCE`); interactive users in Mac Capture still type 1 key (`=f` → `=fix`).
  - *Cons:* Breaking change for anyone typing `bob capture '=f'` directly in a shell without completion.
- **Option B (Keep Prefix Matching Against Configured Types or Today's Rows):** Allow `=f` on the CLI to resolve uniquely against configured `types:` (or today's rows) and reject ambiguous/unknown prefixes.
  - *Pros:* Shell `bob capture '=f'` stays 1 character.
  - *Cons:* Diverges from `#<type>` (where `#f` is rejected on CLI commit), and makes script/CLI commands brittle when a second type sharing that prefix is later added to `config.yml`.

**Recommendation:** Choose **Option A** (strict exact match on commit, matching `#<type>`). Per `decisions:bob-cli-releases-ride-a-daily-train`, mark the commit with `!` (e.g., `feat(capture)!: disallow unconfigured pomodoro names when types are configured`) because closing unconfigured Pomodoro creation and retiring commit-time prefix fallback are intentional CLI/JSON contract breaks.

---

## 4. Part 2: Architectural Comparison for Minimal-Prefix Expansion

Three candidate architectures exist for turning `#f` → `#fix ` and `=f` / `x=f` → `=fix` / `x=fix` inside the Capture Panel.

### Option 1: Auto-Accept Inside the `bob capture-complete` Pipeline
When `capture-complete` returns a single candidate for `task_type` / `pomodoro_start_name` / `pomodoro_past_name`, automatically invoke `applySelectedCompletionReplacement`.

- **Why this fails in practice:**
  1. **Unfixable fast-typing race:** `CapturePanelModel` debounces analysis by **50 ms** (`CapturePanelModel.swift:1988`) plus ~20 ms `capture-complete` (up to 112 ms tail) = **70–160 ms** total latency. At normal touch-typing speeds (60–110 WPM, ~90–150 ms per key; opposite-hand bigrams like `#c` + `T`, `=f` + `2`, `=f` + `⏎`, `x=f` + `-` in 20–50 ms), the next key arrives *before* `capture-complete` even starts, canceling the request or landing before expansion (`=f2` never expands or becomes `=2fix`, `#c Take` becomes `#c Take` and fails to parse).
  2. **Wrong matching semantics:** `capture-complete` includes substring matches (`#o` → `CHORE`), child-task-link matches (`=f` → `FIX` + `CHORE`), and running-session exclusions (`x=fix` → 0 candidates while `FIX` runs).
  3. **Lifecycle hazards:** `capture-complete` runs on caret motion, paste, undo, and Backspace — making it dangerously easy to re-expand right after the user backspaced or moved the caret into an existing token.

### Option 2 (RECOMMENDED): `bob capture-rewrite --cursor --expand-types` + `CaptureTypeAheadHold`
Add a dedicated, opt-in rewrite rule `expand_type_prefix` to `bob capture-rewrite` (`src/native/capture_language/rewrite.rs`), driven by Mac Capture's existing un-debounced rewrite lane and `CaptureTypeAheadHold`.

- **Why this fits the architecture cleanly:**
  1. **Zero debounce, ~10 ms latency, zero vault I/O:** `capture-rewrite` runs synchronously on edit without the 50 ms debounce and reads **only** `~/.config/bob/config.yml` (`load_theme_sources()` + `load_type_leads_config()`, plus bounded notebook/record route policy only if a leading `#<type>` with a configured lead sits on an `@route` / `@@route` draft). Median round-trip is **~10.5 ms**.
  2. **Fast-typing safety already built in:** `CapturePanelController` already implements `CaptureTypeAheadHold<NSEvent>` (`CapturePanelController.swift:304, 2927–3111`, 200 ms safety deadline, 32-key buffer) for `expand_req_marker` (`- [ `), `expand_drawer_marker` (`- *`), and meaning-changing sigil aliases (`xx`, `xs`, `-`, `.`). Keystrokes typed 15 ms after `#f`, `=f`, or `x=f` (`Take`, `2`, `-0930`, `⏎`, `⌫`) queue and replay in exact order *after* the expansion applies natively — and even chain across consecutive rewrites (`\f` → `#` → `#fix Fix `, `x=f-0930` → `x=fix` → `x=fix~0930`).
  3. **Preserves `decisions:mac-capture-is-a-thin-client`:** `expand_type_prefix` lives directly inside `src/native/capture_language/rewrite.rs` and calls `super::completion::completion_field_at_with(...)` (`completion.rs:2270`). It shares 100% of Bob's canonical grammar (headings, drawers, escapes, quotes, multi-item lines, leading vs trailing `#`, `=` count prefixes, `x=` prefixes, `@route:id#`, templates) and can run Bob's exact 4-gate `type_leads` parser probe.
  4. **Zero noise during prose typing:** A tiny client lexical preflight triggers `capture-rewrite --expand-types` *only* when the user types an ASCII alphanumeric/hyphen character while immediately following `#`, `=`, `x=`, or `@r:id#`/`=` — **zero extra subprocesses** during ordinary task prose.
  5. **Clean version-skew story:** Gating the rule behind `--expand-types` guarantees older Mac Capture binaries never receive an unknown rewrite rule (critical because older Mac Capture already invokes `capture-rewrite` on typed `x` and `s` at `CapturePanelModel.swift:4073` and falls back to non-native `setPlainDraft` on unrecognized rules at lines `22059–22088`).

### Option 3: Local Swift Expansion Using Cached `configuredThemes`
Have `CapturePanelModel` run prefix matching directly in Swift using its cached `configuredThemes` array (`CapturePanelModel.swift:786`).

- **Why not chosen:**
  1. **Directly violates `decisions:mac-capture-is-a-thin-client`:** Mac Capture would have to re-implement `#` grammar (task edge vs prose `#123` vs markdown heading `## ` vs drawer `**` vs escaped `\#` vs quoted `#"..."` vs `%t` templates vs multi-item bulk lines) and `=` / `x=` / `@r:id#` grammar in Swift, creating permanent drift risk across `GRAMMAR_REVISION` updates.
  2. **Cannot run `type_leads` gates:** `bob-cli`'s `task_type_lead_for_replacement` verifies 4 parser/route/subject gates (new task, empty body, not a notebook/record-note capture, configured lead present) that Swift does not have locally.
  3. **Staleness:** Cached `configuredThemes` only refreshes on `capture-parse` / prompt updates; editing `~/.config/bob/config.yml` mid-session would desync local expansion from Bob.

### Comparison Matrix

| Criterion | Option 1: `capture-complete` | Option 2: `capture-rewrite` + Hold (**Recommended**) | Option 3: Local Swift |
|---|---|---|---|
| Typical latency | 70–160 ms (50 ms debounce + scan) | **~10.5 ms** (no debounce, no vault scan) | < 1 ms |
| Fast-typist safety (`=f2`, `x=f-0930`, `#c Take`) | Broken (races & cancels) | **Guaranteed** (`CaptureTypeAheadHold`) | Guaranteed |
| `decisions:mac-capture-is-a-thin-client` | Compliant | **Compliant** (single grammar authority) | **Violates** |
| Exact `type_leads` 4-gate support | Yes | **Yes** | No |
| Immune to substring / child-link / running-session quirks | **No** | **Yes** | Yes |
| Safe on Backspace / caret move / paste | Hard (must guard every path) | **Natural** (only fires on typed char intent) | Natural |
| Safe across `bob` / Mac Capture version skew | Moderate | **100% safe** (`--expand-types` opt-in) | Moderate |

---

## 5. Recommended Solution: Detailed Design Specification

### 5.1 Eligibility & Minimal-Prefix Matching Algorithm (`bob-cli`)

Implemented as a pure, zero-filesystem function `expand_type_prefix(raw_text, cursor, policies)` inside `src/native/capture_language/rewrite.rs`, invoked **right after `expand_sigil_alias` (line 182) and before `absorb_bare_declaration` (line 184)** when `policies.type_prefix_policy` is `Some(...)`:

1. **Preconditions (early return `None` if any fail):**
   - `types:` config is empty (unconfigured vault) → return `None`.
   - Template directive (`%t`) → already short-circuited at `rewrite.rs:138`.
   - Call `super::completion::completion_field_at_with(raw_text, cursor, policies.completion)` (`completion.rs:2270`).
   - Require `field.context` in:
     - `CompletionContext::TaskType { leading, .. }`
     - `CompletionContext::PomodoroStartName { .. }`
     - `CompletionContext::PomodoroPastName { .. }`
     - `CompletionContext::PomodoroName { .. }` (`@r:id#`, `@r:id=`, `^r:id#`, `^r:id=`)
     - *(Explicitly excluded: `PomodoroStartOverride` (`=/`, `=*`), headings, sections, routes, links.)*
   - **Caret must be at end of token:** `cursor == field.replacement.1` (prevents mid-token edits from unexpectedly exploding text behind the caret).
   - **Not quoted & not empty:** Raw slice `raw_text[field.replacement.0..field.replacement.1]` must NOT contain `"` (preserves `#"..."`, `=#"BUILD + FIX"`, `x=#"..."`), and extracted `query` must be non-empty (`!query.is_empty()`).
   - **Exclude trailing-digit edits on `=`/`x=`:** If the character immediately before `cursor` is a digit while the query already ended with a valid type (e.g., `=fix2` or `x=fix2`), `completion_field_at_with` splits trailing count digits; verify the cursor sits at the end of the **name portion** specifically, not the trailing count digit.
2. **Strict Prefix Uniqueness Check:**
   - Normalize `q = normalize_component(query)` (ASCII lowercase, whitespace-collapsed). Require `!q.is_empty()`.
   - Collect all **configured** types from `types:` (ignoring `hidden` status per `decisions:theme-hide-is-recent-only`; excluding `plan.inventory_labels`) whose normalized key `k.starts_with(&q)`.
   - Require **exactly 1** configured match `(key, name)`.
   - **Already complete guard:** If `q == key` and no formatting change is needed (e.g., user pasted or somehow arrived at `#fix ` or `=fix`), return `None`. *(Note: for `#<type>`, if user typed the final char of `#fix` without a space and `key == "fix"` is unique — e.g. in a vocabulary with `FIX` and `FIN` where `#fi` was ambiguous and `#fix` is the 3rd char — `q == key` DOES expand `#fix` → `#fix ` + optional lead because the trailing space / lead hasn't been inserted yet! On `=`/`x=`, if the text already equals `key` with no replacement change, return `None`.)*
   - **Reserved clock-tag competitor check (`TaskType` only):** If any reserved clock-tag slug (`"off"`, `"on"`, `"offclock"`, `"off-clock"`, `"untracked"`) satisfies `tag.starts_with(&q)`, return `None` (not unique!).
   - **Strict-prefix-of-another-type safety:** Automatically guaranteed by the `k.starts_with(&q)` count == 1 rule! If both `PLAN` and `PLANNING` exist, `q = "plan"` matches 2 keys (`plan`, `planning`) → does NOT expand; `q = "plann"` matches 1 key (`planning`) → expands to `#planning `.
3. **Replacement & Trailing-Space Formatting:**
   - **`TaskType`:** Reuse `type_marker::replacement_for(&name, &key)` (produces `#fix` or `#"DEEP WORK"`). Append `' '` **if and only if** `leading && !next_is_whitespace` (matching `src/native/capture_complete/task_types.rs:647–653`).
   - **`PomodoroStartName` / `PomodoroPastName` / `PomodoroName`:**
     - Single-word slug: `key` (lowercase, e.g., `fix`) with **no trailing space**.
     - Multi-word configured type (contains whitespace, e.g. `DEEP WORK`): `#"DEEP WORK"` (for `=`, `x=`, `@r:id=`) or `"DEEP WORK"` (when `#` prefix is already part of `=#` or `@r:id#`) — reusing the exact formatter in `src/native/capture_complete/pomodoros.rs`, with **no trailing space**.
     - Notice for `=#f`: `field.replacement` covers `#f` (replacing `=#f` → `=fix`, matching current `capture-complete` behavior!), while `revert_replacement` restores `=#` so Backspace reopens the `=#` completion menu!
4. **Type Lead Attachment (`TaskType` only):**
   - Only when `leading == true` and `config.type_leads` has a configured lead for `name`, run the existing 4-gate `task_type_lead_for_replacement(...)` helper on the post-expansion draft `d0` (loading notebook/record route policy only if the draft contains `@` / `@@`).
   - Attach optional `lead: { text, insert_at, insertion, cursor_after }` to the rewrite response (identical shape to `TaskTypeCandidate.lead` in `capture-complete`).
5. **Revert & Overtype Metadata:**
   - Let `typed_len = query.len()` (at least 1 UTF-8 char). Let `shortened_query = drop_last_char(query)`.
   - `revert_range`: the byte span of the expanded token in `d0` (including the trailing space if `TaskType` inserted one, excluding any `lead`).
   - `revert_replacement`:
     - For `TaskType`: original prefix sigil (`#`) + `shortened_query` (e.g., `#f` → `#`; `#bui` → `#bu`).
     - For `PomodoroStartName` (`=f` vs `=#f` vs `=2f`):
       - `=f` → `revert_replacement = ""` (over the `fix` span, restoring `=`), `reopen_completion = false`.
       - `=#f` → `revert_replacement = "#"` (over the `fix` span, restoring `=#`), `reopen_completion = true`.
       - `=bui` (multi-char) → `revert_replacement = "bu"` (restoring `=bu`), `reopen_completion = true`.
     - For `PomodoroPastName` (`x=f`, `x=2f`): `revert_replacement = shortened_query` (restoring `x=` or `x=2` or `x=bu`), `reopen_completion = true`.
     - For `PomodoroName` (`@r:id#f`, `@r:id=f`): `revert_replacement = shortened_query` (restoring `@r:id#` or `@r:id=`), `reopen_completion = true`.
   - `overtype_suffix`:
     - `None` for `TaskType` (prose follows immediately; never swallow letters).
     - `Some(remaining_slug)` (e.g., `"ix"` for `=f` → `=fix`, `"uild"` for `=b` → `=build`, `None` if single-char slug or multi-word quoted) for `PomodoroStartName` / `PomodoroPastName` / `PomodoroName`.

### 5.2 Wire Contract (`bob-cli` ↔ `bob-mac-capture`)

- **Bump `GRAMMAR_REVISION`:** `40` → `41` (`src/native/capture_language/mod.rs:99`). Keep `schema_version: 1` (purely additive fields).
- **Explicit Opt-In CLI Flag:** `bob capture-rewrite --cursor <N> --expand-types -f json -- <draft>`.
  - Only when `--expand-types` is passed AND a cheap lexical preflight (`type_prefix_may_apply(raw_text, cursor)`) matches does `capture_rewrite.rs` load `load_theme_sources()` + `load_type_leads_config()` and populate `RewritePolicies.type_prefix_policy`.
  - **Why an explicit flag is mandatory:** Older `bob-mac-capture` builds ALREADY send `capture-rewrite` on typed `x` and `s` (`CapturePanelModel.swift:4073`) and fall through to non-native `setPlainDraft` for unknown rules (`CapturePanelModel.swift:22059–22088`). Without `--expand-types`, upgrading `bob-cli` ahead of `bob-mac-capture` on the daily release train would cause unknown `expand_type_prefix` replies on `#x` or `=s` to break undo and skip completion reopening.
- **Additive JSON Response Shape (`rule: "expand_type_prefix"`):**

```json
{
  "ok": true,
  "schema_version": 1,
  "grammar": 41,
  "input": "#f",
  "text": "#fix ",
  "cursor": 5,
  "changed": true,
  "rule": "expand_type_prefix",
  "edits": [
    { "range": { "start": 0, "end": 2 }, "replacement": "#fix " }
  ],
  "type_expansion": {
    "context": "task_type",
    "typed": "f",
    "expanded_slug": "fix",
    "name": "FIX",
    "trailing_space": true,
    "revert_range": { "start": 0, "end": 5 },
    "revert_replacement": "#",
    "revert_cursor": 1,
    "reopen_completion": true,
    "overtype_suffix": null,
    "lead": {
      "text": "Fix",
      "insert_at": 5,
      "insertion": "Fix ",
      "cursor_after": 9
    }
  },
  "notices": []
}
```

For `=f` → `=fix`:
- `text`: `"=fix"`, `cursor`: `4`, `edits`: `[{ "range": { "start": 1, "end": 2 }, "replacement": "fix" }]`
- `type_expansion`: `context: "pomodoro_start_name"`, `trailing_space: false`, `revert_range: {1, 4}`, `revert_replacement: ""`, `revert_cursor: 1`, `reopen_completion: false`, `overtype_suffix: "ix"`, `lead: null`.

### 5.3 Mac Capture Editor State Machine (`bob-mac-capture`)

#### 1. Narrow Lexical Preflight & Input Hold
- Add a lightweight `TypePrefixExpansionIntent` alongside `RequirementMarkerExpansionIntent` and `DrawerMarkerExpansionIntent` (`CapturePanelModel.swift:4414–4440`), recorded **only on single-character user typing** (never on paste, undo/redo, programmatic edits, or marked IME text) when:
  - `bobGrammarRevision >= 41`,
  - `typed` is a single ASCII alphanumeric or `-` character (`[A-Za-z0-9-]`),
  - Scanning backward on the current line through `[A-Za-z0-9-]*` hits one of: `#` (not preceded by `\` or `"`), `=` (at item start / after `x ` / after `x` / after `@route:id` or `^route:id`, optionally skipping leading count digits on `=`/`x=`), or `=#` (not `=#"`).
- When matched, `startCaptureRewrite(..., expandTypes: true, holdInputUntilRewrite: true)` spawns `bob capture-rewrite --cursor <N> --expand-types` and engages `CaptureTypeAheadHold` (~10.5 ms hold).
- Also extend `isMeaningChangingAlias` (`CapturePanelModel.swift:21552`) to return `true` for `\` at item start and `/` at item start or immediately after whitespace (not mid-word like `foo/bar` or `https://`), so fast opposite-hand chords `\f` and `Buy milk /f` hold `f` until `\`/`/` → `#` completes, then cleanly replay `f` into `expand_type_prefix`.

#### 2. Native 2-Edit Application (`applyTypePrefixExpansion`)
In `applyCaptureRewrite` (`CapturePanelModel.swift:22059`), add `response.rule == "expand_type_prefix"`:
1. Apply the primary native edit (`d0`: e.g. `#f` → `#fix ` or `=f` → `=fix`) via `applyNativeRewriteEdit`, setting `suppressedCompletionAcceptanceDraft = d0` and breaking undo coalescing (so Cmd-Z cleanly undoes to `#f` / `=f`).
2. If `type_expansion.lead` is present, apply the second native edit (`d1`: `#fix ` → `#fix Fix `) using the exact pattern in `applyTaskTypeLeadReplacement` (`CapturePanelModel.swift:15431–15468`), arming `typeLeadPeel` for `d1`.
3. Arm `typeExpansionRevert`:
   - Stores `{ postPeelDraft: d0, postPeelCaretUTF16, revertRangeUTF16, revertReplacement, revertCursorUTF8, reopenCompletion, armedWithLead: lead != nil }`.
   - Note that while `typeLeadPeel` is active on `d1`, `disarmTypeExpansionRevertIfStale` allows **either** `d1` (with `typeLeadPeel` still live) **or** `d0` (immediately after `typeLeadPeel` peeled `"Fix "`). Any other edit or caret move disarms it immediately!
4. Arm lightweight post-expansion untouched assists (disarmed on any caret move, non-matching edit, or dismissal):
   - `postExpansionTabAbsorb`: `{ draft, caretUTF16 }` — `applyTabEditorAssist` (`CapturePanelController.swift:1646`) checks this first; if matched, consumes `Tab` once, clears the arm, and returns `true` (preventing focus loss).
   - `postExpansionSpaceAbsorb`: armed ONLY when `trailing_space == true && lead == nil` (e.g., `#c` → `#chore `): one immediate typed `Space` at the exact caret is absorbed as a no-op (prevents `#chore  `).
   - `postExpansionOvertype`: armed ONLY when `overtype_suffix` is non-empty (`=` / `x=` / `@r:id#` / `@r:id=`): stores `{ draft, caretUTF16, remainingSuffix }`. If the user types the next character matching `remainingSuffix.first` (ASCII case-insensitive), consume that character as a no-op and advance `remainingSuffix` by 1 (while keeping `typeExpansionRevert` intact so `=fix` followed by Backspace still reverts!). Typing any other character (e.g., `2`, `-`, `~`, `⏎`, `⌫`) immediately disarms `postExpansionOvertype` and dispatches the key normally.
5. Call `scheduleAnalysis(cursorUTF8Offset: finalCursor, requestCompletion: false, trigger: .edit)` so live preview updates immediately while completion stays closed (letting `Return` submit right away!).

#### 3. Exact `.deleteBackward` Chain (`CapturePanelController.swift:2369–2397`)
Insert `revertTypeExpansionInEditableTextView` **immediately after** `deleteTypeLeadInEditableTextView`:
1. `deleteTypeLeadInEditableTextView` *(existing, line 2370)* — If `#fix Fix `, peels `"Fix "` → `#fix ` in one native edit and leaves `typeExpansionRevert` armed for `#fix `. Returns `true`.
2. `revertTypeExpansionInEditableTextView` *(NEW)* — If caret sits untouched on `typeExpansionRevert`'s `postPeelDraft` (`#fix `, `#chore `, `Buy milk #fix`, `#build `, `=fix`, `x=fix`), replaces `revertRangeUTF16` with `revertReplacement` (`#`, `#bu`, `=`, `=#`, `x=`) in one native edit, breaks undo coalescing, clears all post-expansion arms, and calls `scheduleAnalysis(cursorUTF8Offset: revertCursorUTF8, requestCompletion: arm.reopenCompletion, trigger: .edit)`. Returns `true`.
3. `deleteRequirementMarkerInEditableTextView` *(existing)*
4. `deleteDrawerMarkerInEditableTextView` *(existing)*
5. `deleteCloseTaskCommaInEditableTextView` *(existing)*
6. `deleteEmptyBulletRowInEditableTextView` *(existing)*

#### 4. Version-Skew Matrix

| `bob-cli` | `bob-mac-capture` | Behavior |
|---|---|---|
| Old (`grammar <= 40`) | Old | Unchanged |
| New (`grammar >= 41`) | Old | Safe: old client never passes `--expand-types`, so `expand_type_prefix` never fires; custom Pomodoro creation returns `type_not_configured` error/diagnostic cleanly |
| Old (`grammar <= 40`) | New | Safe: new client checks `bobGrammarRevision >= 41` and never passes `--expand-types` to older `bob` |
| New (`grammar >= 41`) | New | Full feature active |

---

## 6. End-to-End Behavior Matrix

Assuming your current `config.yml` (`BUILD`, `CHORE`, `FIX`, `MEET`, `PLAN`, `READ`, `WRITE`; leads on `BUILD`, `FIX`, `PLAN`, `READ`, `WRITE`):

| # | User Keystrokes | Resulting Draft & Caret (`\|`) | Completion Menu | Backspace(s) Immediately After |
|---|---|---|---|---|
| 1 | `#f` | `#fix Fix \|` | Closed | 1st ⌫ → `#fix \|` (closed); 2nd ⌫ → `#\|` (**reopens** `task_type`) |
| 2 | `#c` | `#chore \|` | Closed | 1st ⌫ → `#\|` (**reopens** `task_type`) |
| 3 | `#c` + `Space` + `Take trash` | `#chore Take trash\|` *(1 redundant Space absorbed)* | Closed | Normal edit |
| 4 | `#c` + `Handle mail` | `#chore Handle mail\|` *(`H` NOT absorbed!)* | Closed | Normal edit |
| 5 | `#f` + `Tab` + `crash` | `#fix Fix crash\|` *(`Tab` absorbed, focus stays!)* | Closed | Normal edit |
| 6 | `\f` *(fast 20 ms chord)* | `#fix Fix \|` *(hold chains `\`→`#` then `#f`→`#fix Fix `)* | Closed | 1st ⌫ → `#fix \|`; 2nd ⌫ → `#\|` (**reopens** `task_type`) |
| 7 | `Buy milk #f` | `Buy milk #fix\|` *(no trailing space, no lead)* | Closed (`⏎` submits) | 1st ⌫ → `Buy milk #\|` (**reopens** `task_type`) |
| 8 | `Buy milk /f` *(fast chord)* | `Buy milk #fix\|` | Closed | 1st ⌫ → `Buy milk #\|` (**reopens** `task_type`) |
| 9 | `#f` before ` Buy milk` | `#fix\| Buy milk` *(no double space)* | Closed | 1st ⌫ → `#\| Buy milk` (**reopens** `task_type`) |
| 10 | `=f` | `=fix\|` *(no trailing space)* | Closed (`⏎` submits) | 1st ⌫ → `=\|` *(closed; live preview for bare `=`)* |
| 11 | `=fix` *(muscle memory)* | `=fix\|` *(`i`,`x` absorbed by `overtype_suffix`)* | Closed (`⏎` submits) | 1st ⌫ → `=\|` |
| 12 | `=f2` *(fast chord)* | `=fix2\|` *(`2` buffered during hold, replays onto `=fix`)* | Closed (`⏎` submits) | Normal edit (`=fix\|`) |
| 13 | `=2f` | `=2fix\|` | Closed (`⏎` submits) | 1st ⌫ → `=2\|` |
| 14 | `=#f` | `=fix\|` | Closed | 1st ⌫ → `=#\|` (**reopens** `pomodoro_start_name`) |
| 15 | `x =f` | `x =fix\|` | Closed | 1st ⌫ → `x =\|` |
| 16 | `x=f` *(even while `FIX` runs!)* | `x=fix\|` *(static config, ignores running filter)* | Closed | 1st ⌫ → `x=\|` (**reopens** `pomodoro_past_name`) |
| 17 | `x=f-0930` *(fast chord)* | `x=fix~0930\|` *(chains `expand_type_prefix` → `-`→`~`)* | Closed | Normal edit |
| 18 | `@bob:foo#f` / `@bob:foo=f` | `@bob:foo#fix\|` / `@bob:foo=fix\|` | Closed | 1st ⌫ → `@bob:foo#\|` / `@bob:foo=\|` (**reopens** `pomodoro_name`) |
| 19 | `#o` | `#o\|` *(NO expand: substring-only + `#off`/`#on` prefix)* | Open (`CHORE` / clock) | Normal edit |
| 20 | `=#"b` or `#"f` or `\#f` | `=#"b\|` / `#"f\|` / `\#f\|` *(NO expand: quoted/escaped)* | Per grammar | Normal edit |
| 21 | `#bui` *(if `BUILD` + `BUG`)* | `#build Build \|` *(`#b`, `#bu` stayed open; `#bui` expanded)* | Closed | 1st ⌫ → `#build \|`; 2nd ⌫ → `#bu\|` (**reopens** filtered `[BUILD, BUG]`) |

---

## 7. Phased Implementation & Verification Roadmap

Because `bob-cli` ships on a daily release train (`decisions:bob-cli-releases-ride-a-daily-train`) and `bob-mac-capture` builds only via macOS GitHub Actions, land the work in four cleanly decoupled phases:

### Phase 1: `bob-cli` — Disallow Custom Pomodoro Names (`!` Breaking Change)
- Enforce `resolve_accepted_type_name` (component-wise for composites, exempting `bob gcal sync` `MEET` and unconfigured vaults) across `capture/pomodoro_start.rs`, `capture/pomodoro_past.rs`, `capture/pomodoro_insert.rs`, `capture_pomodoro_name.rs`, `pomodoro_themes/rename.rs` (target only), `pomodoro_themes/split.rs` (target only), and `capture_parse.rs` diagnostics.
- Retire commit-time prefix fallback in `select_named` when `types:` is configured (Option A); stop synthesizing `creates_pomodoro: true, configured: false` rows in `capture_complete/pomodoros.rs`.
- Keep read-only paths (`bob stats`, `bob types list`, `plan_budget/mod.rs` lints, `bob task reconcile`) reading historical unconfigured entries and `plan.inventory_labels` unchanged.
- Update `docs/task-types.md`, `docs/capture.md`, and add an accepted decision record documenting the closed Pomodoro-theme policy (referencing/updating `decisions:open-pomodoro-names-follow-task-links` as needed).
- Mark commit with `!`.

### Phase 2: `bob-cli` — `expand_type_prefix` in `capture-rewrite` (`GRAMMAR_REVISION` 40 → 41)
- Extract shared replacement & trailing-space formatting helper from `capture_complete/task_types.rs` into `capture_language/type_marker.rs`.
- Add `expand_type_prefix` to `capture_language/rewrite.rs` calling `completion_field_at_with`, implementing strict prefix uniqueness, reserved clock-tag competition, revert/overtype metadata, and optional `type_leads` probe.
- Add `--expand-types` CLI flag to `capture_rewrite.rs`, bump `GRAMMAR_REVISION` to `41`, and add exhaustive unit/CLI tests covering all 21 cases in §6 plus version-skew (without `--expand-types`, `rewrite_draft` never emits `expand_type_prefix`).

### Phase 3: `bob-mac-capture` — Preflight, Hold, Revert, & Assist Arms
- Add `TypePrefixExpansionIntent` lexical preflight and wire `--expand-types` when `bobGrammarRevision >= 41`, using `holdInputUntilRewrite: true`.
- Narrowly extend `isMeaningChangingAlias` to hold on `\` / `/` at valid hash-alias edges so `\f` and `Buy milk /f` never race.
- Implement `applyTypePrefixExpansion` (2-edit native undo with `typeLeadPeel`), `TypeExpansionRevertArm`, `revertTypeExpansionInEditableTextView` (2nd in `.deleteBackward` chain), and untouched post-expansion arms (`Tab` no-op, `=`/`x=`/`@r:id#` suffix overtype, trailing-space `#<type>` single-`Space` absorb).
- Update `docs/capture-panel.md` and `docs/keyboard.md`; gate with `scripts/dev/macos-ci-check` / exact-SHA macOS CI run.

### Phase 4: `bob-plugins` — Align Obsidian Pomodoro Pickers
- Update `plugins/block-id-prompt/src/076-pomodoro-theme-picker.js` and `plugins/bob-navigation-hotkeys/src/165-pomodoro-theme-picker.js` (+ `201-pomodoro-theme-picker-rows.js`) to suppress/refuse creating or renaming to unconfigured single Pomodoro names when `report.configured_themes` is non-empty, while keeping `bob-ledger-tools` historical pills read-only and intact.
- Deploy via `bob plugins sync`.

---

## 8. Open Decisions to Confirm Before Implementation

1. **CLI commit-time prefix matching (§3.3):** Confirm **Option A** (require exact configured slug `bob capture '=fix'` on the CLI, matching `#fix`, marked `!`) vs keeping prefix resolution on CLI commits.
2. **2-step Backspace with `capture.type_leads` (Adjustment A3):** Confirm that after `#f` → `#fix Fix `, 1st Backspace peels `"Fix "` → `#fix ` and 2nd Backspace reverts `#fix ` → `#` + menu (rather than reverting straight to `#` on 1 Backspace, which would lose single-key lead peeling).
3. **Scope of `=f` → `=fix` suffix overtype & `@r:id#` (Adjustments A5 & A9):** Confirm you want suffix-letter overtype absorption on `=`/`x=`/`@r:id#` (so muscle-memory `=fix⏎` still produces `=fix`) and expansion extended to `@route:id#` / `@route:id=`.
