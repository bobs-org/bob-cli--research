# Automatic Task Type Expansion in the Obsidian Type Selector

> **Research query:** How should the `^automatic-task-type-expansion` task in `~/bob/bob.md` be designed and implemented so that the feature is intuitive, reliable, and beautiful? Critique the plan—including whether it is a good idea or warrants a different approach—call out any justified requirement adjustments, and recommend a solution.

![Visual overview of automatic task type expansion in Obsidian's Task Card Type stage](obsidian_task_type_expansion_infographic.png)

## Bottom line

**Verdict: BUILD.**

Implement **[Armed Canonical Expansion with Unified Shadow-Literal Resolution, One-Key Peel, and Top-Anchored Hue Polish](#detailed-design-of-the-recommended-solution)** in Obsidian's **Task Card → Type stage** (`Space` → `t`), backed by a synchronous, zero-subprocess [pure JS mirror](#cross-repository-architecture-and-implementation-blueprint) in `bob-ledger-tools` (`api.themes`) over the already-cached `bob types list -a -f json` report and [pinned byte-for-byte](#figure-local-lookup-and-parity) to `bob-cli` via `tests/fixtures/pomodoro_themes/vectors.json`.

Every configured type in your 9-type catalog (`BUILD`, `CHORE`, `CLEAN`, `FIX`, `MEET`, `PLAN`, `READ`, `TEST`, `WRITE` with `capture.type_accelerators: { CHORE: c, CLEAN: l }`) already expands in one keystroke in Bob Mac Capture. Bringing that exact contract to Obsidian's Task Card Type stage requires **zero `bob-cli` JSON breaking changes** (installed `bob` already emits `configured_themes[]`, `themes[].hidden`, and active `themes[].accelerator`), fixes [five compounding filtering/ranking bugs](#five-root-causes-verified-in-source) uncovered in `bob-plugins`, and preserves `Enter` as the explicit confirmation gate before writing `[type:: ...]` and relocating live Pomodoro Task Links.

---

## Why the current picker fails

### Recorded frame and keystroke failure

In `~/bob/bob.md`, `^automatic-task-type-expansion` states:

> Add support for automatic task type expansion from Obsidian type selector!
> - For example, `l` should expand to `#CLEAN`. The user should still need to press Enter after that.

In the attached clip (`~/bob/vid/20261218_095201.mp4`, 11.63 s with embedded WebVTT keystrokes) on `sase.md` (where tasks inherit `BUILD` from area note `dev`, with no live link on the target task):

| Time | Key | What Obsidian's Task Card Type stage displayed | Why it failed |
| --- | --- | --- | --- |
| `02.41 s` | `t` | Stage opens: `Use default` (`BUILD from dev`) selected at row 0, then 6 `Today` rows (`PLAN`, `BUILD`, `READ`, `WRITE`, `FIX`, `MEET`) and 3 `Recent` rows (`CHORE`, `CLEAN`, `TEST`). | Pills show no shortcut underlines. |
| `04.38 s` | `l` | Input reads `l`. Visible rows: **`Use default` (selected, row 0)**, `PLAN`, `BUILD`, `CLEAN` (4th), **`L — New type` (5th)**. | Pressing `Enter` here would have **cleared the task's type override** to `BUILD` instead of choosing `CLEAN`. |
| `05.20 s` | `⌫` | Full 10-row list returns. | Manual recovery #1. |
| `06.25 s` | `c` | Input reads `c`. Visible rows: `CHORE` (selected), `CLEAN` (2nd), `C — New type` (3rd). | `c` highlighted `CHORE` only by static list order. |
| `07.30 s` | `⌫` | Full 10-row list returns. | Manual recovery #2. |
| `08.37 s` | `cl` | Input reads `cl`. Visible rows: `CLEAN` (selected), `CL — New type` (2nd). | Took 5 keys (`l`, `⌫`, `c`, `⌫`, `c`, `l`) before `Enter` could safely apply `CLEAN`. |
| `09.71 s` | `↵` | Stage closes; `[type:: CLEAN]` writes (`Type CLEAN` notice). | — |

### Catalog audit across all nine configured types

Auditing `~/.config/bob/config.yml` and `bob types list -a -f json` against the production stage logic exposes how widespread the mismatch is:

| Configured type | Color | Capture key | Source | Top row today on `sase.md` (`BUILD from dev`) | Target position today |
| --- | --- | --- | --- | --- | --- |
| `BUILD` | `yellow` | `b` | Unique prefix | `Use default **B**UILD from dev` | 2nd (broken) |
| `CHORE` | `magenta` | `c` | `type_accelerators` | `**C**HORE` (flips to `CLEAN` if `CLEAN` is in `Today`!) | 1st by luck (unstable) |
| `CLEAN` | `orange` | `l` | `type_accelerators` | `Use defau**l**t` (`PLAN`, `BUILD` also ahead) | **4th (broken)** |
| `FIX` | `red` | `f` | Unique prefix | `Use de**f**ault` | 2nd (broken) |
| `MEET` | `blue` | `m` | Unique prefix | `Use default BUILD fro**m** dev` | 2nd (broken) |
| `PLAN` | `auto` (exempt) | `p` | Unique prefix | `**P**LAN` | 1st by luck |
| `READ` | `green` | `r` | Unique prefix | `Use default BUILD f**r**om dev` (+ `**R**ecent` badges) | 2nd (broken) |
| `TEST` | `aqua` | `t` | Unique prefix | `Use defaul**t**` (+ all 6 `**T**oday` rows!) | **8th (broken)** |
| `WRITE` | `violet` | `w` | Unique prefix | `**W**RITE` | 1st by luck |

Varying `Today` vs. `Recent` membership across all $2^9 = 512$ daily states × 9 one-letter keys (`cdx` simulation on the production helpers) shows that **today's first-row highlight matches the expected type in only 1,152 / 4,608 cases (25.0%)** — notably, once `CLEAN` enters `Today` while `CHORE` remains in `Recent`, typing `c` selects `CLEAN` instead of `CHORE`. Resolving against [Bob's catalog rules](#shared-catalog-resolution-and-shortest-prefix-rules) matches **4,608 / 4,608 (100%)**, and agrees **56 / 56** with `bob capture-complete '#<query>'` across all 26 single letters and every distinct non-empty type prefix.

### Five root causes verified in source

1. **Subsequence filtering over UI prose (`bob-navigation-hotkeys/src/315-task-card-theme-stage.js:313`, `352-picker-task-card-theme-stage.js:222,350,395`).** `searchText` concatenates `"use default BUILD from dev"` on row 0 and `"${title} Today ${key}"` / `"${title} Recent ${key}"` on type rows, then runs `fuzzyMatchesText` (character subsequence scan) with **no result ranking**, leaving `Use default` pinned at row 0 whenever its prose contains the query letter.
2. **Double-filtering pipeline (`315-task-card-theme-stage.js:465` + `352-picker-task-card-theme-stage.js:222`).** `buildTaskCardThemeStageModel` first filters `Recent` through `api.historyRows({ query: trimmedQuery })` (which ranks exact/prefix then substring, but only within `Recent`, after `Today` rows were already emitted unranked), and `taskCardThemeStageItemsForQuery` then re-filters the combined array with `fuzzyMatchesText`.
3. **Claimed `accelerator` dropped during JSON decode (`bob-ledger-tools/src/279-plugin-pomodoro-theme-mirrors.js:599–622`).** `bob types list -a -f json` (`bob-cli/src/native/pomodoro_themes/cli.rs:312–320,396`) *already* emits `"accelerator": "c"` on `CHORE` and `"accelerator": "l"` on `CLEAN` (including on never-used configured types via `never_used_configured`), already suppressing hidden types, duplicates, and reserved clock-tag letters (`src/native/config/capture.rs:1267`). `pomodoroThemesDecodeReport` strips `entry.accelerator` via field whitelisting.
4. **No shortest-prefix derivation or pill underlines (`bob-plugins`).** `bob types list` emits explicit `capture.type_accelerators` claims; derived unique-prefix shortcuts (`b`, `f`, `m`, `p`, `r`, `t`, `w`) are computed in `bob-cli/src/native/capture_complete/auto_apply.rs:124–156,1015–1071`, and `renderTaskCardThemeStageItem` (`352:408–454`) paints plain pills without underlines.
5. **Missing closed-vocabulary gate on `New type` (`315-task-card-theme-stage.js:486–499`).** Both sibling Pomodoro pickers (`block-id-prompt/src/076-pomodoro-theme-picker.js:143` and `bob-navigation-hotkeys/src/165-pomodoro-theme-picker.js:148`) gate create rows on `navigationPomodoroMintableName(api, name)` (`api.isVocabularyName(name) !== false`, implementing `decisions:pomodoro-names-are-configured-types`). Task Card Type never received that gate, so every 1- or 2-letter query appends `L`, `C`, or `CL — New type`.

[The L-key comparison diagram](#figure-default-or-clean) contrasts today's path—losing the shortcut and matching the L in "default"—with the proposed path that would keep CLEAN's claim and preview only CLEAN.

<div id="figure-default-or-clean">

```mermaid
---
title: "Why would L pick CLEAN instead of Use default?"
accTitle: "The L key on the recorded task in sase.md"
accDescr: "Today's picker drops the shortcut and matches the letter in default. The proposal keeps the shortcut and previews CLEAN. Pressing Enter would therefore have different effects."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 24
    wrappingWidth: 235
---
flowchart TD
  subgraph NEW["Proposed on sase.md"]
    direction TB
    KEPT["`**Catalog decoder**<br/>Keeps the L shortcut`"]
    CLAIM["`**Matching**<br/>CLEAN claims L`"]
    CLEAN["`**Selection**<br/>Only CLEAN appears`"]
    APPLY["`**Task type**<br/>Apply CLEAN`"]
    KEPT -.->|L checks shortcuts| CLAIM
    CLAIM -.->|Claim wins| CLEAN
    CLEAN -.->|If Enter is pressed| APPLY
  end
  subgraph TODAY["Today on sase.md"]
    direction TB
    LOST["`**Catalog decoder**<br/>Drops the L shortcut`"]
    PROSE["`**Matching**<br/>L appears in default`"]
    DEFAULT["`**Selection**<br/>Use default wins`"]
    RESET["`**Task type**<br/>Inherit BUILD from dev`"]
    LOST -->|L searches row text| PROSE
    PROSE -->|Original order| DEFAULT
    DEFAULT -->|If Enter is pressed| RESET
  end
  style TODAY fill:none,stroke:#C0392B
  style NEW fill:none,stroke:#2E7D4F
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class LOST,PROSE,KEPT,CLAIM focus
  class DEFAULT,RESET risk
  class CLEAN,APPLY outcome
  class KEPT,CLAIM,CLEAN,APPLY proposed
```

_On the recorded task, Enter after L would restore inherited BUILD today and apply CLEAN under the proposal._

</div>

---

## Plan critique and requirement adjustments

### General critique

**Yes — both halves of your instinct are sound:**

1. **One vocabulary, one shortcut map.** A 9-type closed vocabulary should never ask you to remember `#l` in Mac Capture and `cl` in Obsidian, nor allow `c` or `l` to change meaning depending on which Pomodoro ran earlier today.
2. **Keeping `Enter` mandatory is essential.** Skipping `Enter` (1-key instant commit) would be actively harmful on this surface:
   - **Live Pomodoro link-relocation preview:** The Type stage computes a live ledger consequence in its subtitle (`link moves BUILD → CLEAN`, `running BUILD becomes CLEAN`, `new CLEAN Pomodoro below BUILD`, or `no live link · ledger unchanged`). Auto-committing on `l` would mutate the vault and move live ledger links before you could read the consequence.
   - **Multi-task batches (`3t` and Task Link batches):** A stray letter must never immediately rewrite multiple notes.
   - **Habitual `Enter` leak:** Every other Obsidian filter stage uses `type + Enter`. If `l` closed the modal immediately, a reflexive `Enter` 150 ms later would land in the Markdown editor behind the modal and split the task line.

Where a *literal* reading of *"expand `l` to `#CLEAN`"* needs refinement is in **field syntax** and **keystroke mechanics**: putting a `#` sigil into a bare type-name field breaks canonical validation and mismatches the `● CLEAN` pills, and naive string replacement without a [shadow-literal state machine](#unified-shadow-literal-keystroke-state-machine) breaks full-word typing (`fix` → `FIXix`), `cl` muscle memory (`c` → `CHORE`, then `l` → `CHOREl`), and `Backspace` (`CLEAN` → `CLEA` → re-expands forever).

### Explicit requirement adjustments

| ID | Original / Implicit Requirement | Adjusted Requirement | Justification |
| --- | --- | --- | --- |
| **ADJ-1** | "`l` should expand to `#CLEAN`" | Expand `<input>.value` to canonical **`CLEAN`** (no `#`), while **tolerantly stripping one optional leading `#`** if typed (`#l` → `CLEAN`). | `[type:: CLEAN]` stores bare `CLEAN` (Live Preview CSS renders the visual `#` badge on the task line), Type-stage pills render `● CLEAN`, and `taskCardThemeCanonicalName` (`315:14–27`) rejects `#`. Stripping an optional typed `#` forgives Capture muscle memory without polluting the field. |
| **ADJ-2** | Example names configured `l` → `CLEAN` | Auto-expand **both** claimed single-letter `capture.type_accelerators` (`l` → `CLEAN`, `c` → `CHORE`) **and** unique configured-type prefixes (`b`, `f`, `m`, `p`, `r`, `t`, `w`, plus multi-letter prefixes), obeying Bob's hidden-competitor and reserved clock/agent rules; **do not** type Capture title leads (`Remove`, `Buy`) or apply Capture's Return-block. | Expanding only explicit `type_accelerators` would leave 5 of the other 7 configured initials broken behind `Use default`. Title leads (`decisions:capture-type-expansion-types-the-lead`) belong only to new-task drafting, never to retyping an existing task. |
| **ADJ-3** | Simple text expansion | Drive live typing through a **unified shadow-literal buffer**: every typed letter appends to `literal` and re-evaluates Bob's expansion rule — absorbing full-word typing (`b-u-i-l-d` stays `BUILD`), **seamlessly redirecting** `c` (`CHORE`) + `l` → `CLEAN`, dropping cleanly to a filter list if a longer literal becomes ambiguous or unmatched, and peeling in **one `Backspace`** (`peelLiteral`) with re-expansion suppressed. | Satisfies both 1-key (`l ↵`) and 2-key (`cl ↵`) muscle memory at any typing speed, handles future prefix-sharing vocabularies without trapping the user, and makes `Backspace` undo the expansion in one keystroke. |
| **ADJ-4** | Filter/ranking unspecified | Replace double `historyRows(query)` + `fuzzyMatchesText` prose matching with **single-pass identity-only tiered ranking** (Claimed → Exact → Prefix → `Use default` prefix → Substring). Keep `selectedIndex = 0` when rows match; empty state (`"No matching types"`) ignores `Enter`. | Stops `"Today"`, `"Recent"`, and `"BUILD from dev"` prose from hijacking queries while keeping standard Obsidian picker ergonomics (`Enter` commits top ranked row) on ambiguous menus and pasted text. |
| **ADJ-5** | `New type` row always shown | Gate `New type` on **`navigationPomodoroMintableName(api, name)`** (`api.isVocabularyName(name) !== false`). | Removes bogus `L`, `C`, `CL — New type` rows in closed `types:` vaults (aligning `315` with `076` and `165` under `decisions:pomodoro-names-are-configured-types`) while preserving `"Brand New"` creation in open-vocabulary vaults and existing unit tests (`test-navigation-task-card-theme-edit.cjs:309`, `test-navigation-task-card-view.cjs:1028`). |
| **ADJ-6** | Cold-start cache unspecified | Persist the last-good decoded `bob themes list -a -f json` snapshot in `bob-ledger-tools` plugin data (mirroring `279c-plugin-task-tags-api.js`). | `bob-ledger-tools` debounces startup `bob themes` fetch by 3 s; persisting the last-good report gives 0 ms warm accelerators immediately on Obsidian launch and on mobile. |
| **ADJ-7** | "Obsidian type selector" | Scope v1 to **Task Card → Type stage** (`Space` → `t`, single, link, and counted batch targets), with reusable `api.themes` helpers ready for Area/Project Property Card `task_type` (`=` → `task_type`) as an optional Phase 2. Leave Pomodoro pickers and Themes Manager unchanged. | Pomodoro pickers (`Ctrl+Shift+Enter`, `Ctrl+Shift+M`) allow composite `BUILD + FIX` names, `=split` syntax, and open Today session collisions requiring separate rules; Themes Manager searches all 79 hidden/historical themes where auto-expansion would block admin search. |

---

## Predecessor disagreements and open questions

The three predecessor reports agreed on the **Build** verdict, the [root causes](#five-root-causes-verified-in-source), keeping `Enter` mandatory, avoiding per-keystroke CLI spawns, and [underlining accelerators inside pills](#visual-and-interaction-craft), but split sharply on **input rewriting vs. side-pill preview** and several edge cases. Primary codebase inspection resolves each one:

| Question / Disagreement | Predecessor Positions | Recommended Default (for `research.9q.plan`) | Evidence & Rationale |
| --- | --- | --- | --- |
| **Q1. Rewrite `<input>.value` to `CLEAN` vs. keep literal `l` + side badge `→ #CLEAN`?** | `cdx`: keep `l` in input, add `→ #CLEAN` pill, keep all fuzzy rows (`Use default`, `PLAN`, `BUILD`, `CLEAN`, `New L`) visible. `grk` & `gem`: rewrite input to `CLEAN` and collapse to the confirmed `● CLEAN` row. | **Rewrite `<input>.value` to `CLEAN` and collapse to `● CLEAN` while armed.** | `cdx` avoided rewriting `<input>` out of concern for `cl`, `fix`, undo, and paste. The unified shadow-literal state machine eliminates every one of those traps, directly fulfills *"expand"* at the caret where the user's eyes already rest, and clears away the distracting non-matching rows (`Use default`, `PLAN`, `BUILD`). |
| **Q2. Shadow-literal buffer (`gem`) vs. browser text-selection tail (`grk`)?** | `grk`: select untyped tail (`CL[EAN]`) in DOM; caret at end on `l`. `gem`: caret at end (`CLEAN\|`) backed by shadow `literal` state. | **Unified shadow-literal state machine (no DOM text-selection tricks) with `resolve(armed.literal + ch)` on every armed key.** | DOM selection breaks on non-prefix claims (`l` → `CLEAN\|` has no prefix tail, so `⌫` natively yields `CLEA` and `x` yields `CLEANx`) and flashes OS selection chrome. Furthermore, running `resolve(nextLiteral)` on *every* armed key handles future prefix-sharing vocabularies (e.g., `CHORE` with claimed `c` + hypothetical `CHAT`: `c` → `CHORE`, then `h` sees ambiguous `"ch"` and drops cleanly to `[CHORE, CHAT]`). |
| **Q3. Non-expanding query selection: `selectedIndex = -1` (`cdx`) vs. `selectedIndex = 0` (`grk`, `gem`)?** | `cdx`: no active row (`-1`) unless expansion proved one target; force `↓` before `Enter`. `grk` & `gem`: top ranked row (`0`) selected when rows exist. | **`selectedIndex = 0` when `visibleItems.length > 0`; `Enter` is a no-op when `visibleItems` is empty.** | `cdx` needed `-1` only because it kept `Use default` and `New L` in the list on unmatched letters. Once `Use default` prose hijacking and unconfigured `New type` rows are removed, unmatched letters yield `"No matching types"` (`Enter` does nothing via `200:361`), while genuine multi-row menus (`[CHORE, CLEAN]` after peeling `c`) keep standard Obsidian picker `Enter` behavior. |
| **Q4. Reserved Capture prefixes (`clock_tags`, `agent_tags`) and `q`?** | `cdx`: block `q == "q"`, ignore `clock_tags`. `grk`: neither. `gem`: mirror `clock_tags` + exact `agent_tags`, allow `q`, pin via `vectors.json`. | **Mirror `clock_tags::is_reserved_prefix` and `agent_tags::is_reserved_type_name` (pinned via `vectors.json`); do NOT block `q`.** | `bob-cli` already blocks `clock_tags` (`o`, `u`, ...) in `parse_type_accelerators_config` (`capture.rs:1267`) and `auto_apply.rs:141–145`, and Phase 2's Property Card `task_type` stage (`298ya:61`) has an `off` row that `o`/`of`/`off` reservation protects. Conversely, `decisions:q-and-ctrl-bracket-mirror-esc` and `docs/task-card.md:80` explicitly guarantee `q` types normally in focused `<input>` fields. |
| **Q5. `New type` row in closed vs. open vocabularies?** | `cdx`: always allow. `grk`: allow when `len >= 3` or contains space. `gem`: gate on `api.isVocabularyName(name)`. | **Gate `New type` on `navigationPomodoroMintableName(api, validated.name)` (`api.isVocabularyName !== false`).** | Matches `076:143` and `165:148` under `decisions:pomodoro-names-are-configured-types`: suppresses invalid `New type` rows in configured `types:` vaults while keeping `"Brand New"` working in open-vocabulary vaults and existing unit tests. |
| **Q6. Paste, IME composition, and mid-string cursor edits?** | `cdx` & `grk`: handle on `input` event. `gem`: arm only on live single-char `keydown` (caret at end, no IME/repeat/modifiers); paste/IME use `input` filter without auto-rewriting text. | **Arm expansion only on live single-character typing at end of input (no IME, no repeat, no Ctrl/Meta/Alt); paste and mid-caret edits disarm and run ranked filtering.** | Matches `decisions:capture-expands-unique-type-prefixes` (live typing expands; pasted text stays literal) while the fixed Tier 0–4 ranker still places `CLEAN` at row 0 if `"l"` or `"clean"` is pasted. During active IME composition (`isComposing` / `keyCode === 229`), suppress expansion, `Enter`, and `Ctrl+D`. |
| **Q7. Modal vertical jitter when rows collapse from 10 to 1?** | `cdx`: anchor top edge of Type modal so the search bar never jumps vertically. `grk` & `gem`: not addressed. | **Anchor `.bob-task-card-modal` top offset while Type stage is active.** | In `vid/20261218_095201.mp4`, flex-centered `.modal-container` shifts the input box vertically every time row count changes. Top-anchoring keeps the input bar and subtitle at a fixed eye line (matching `glossary:Capture Panel`). |
| **Q8. Multi-task batch (`3t`) consequence subtitle?** | `cdx`: noted `taskCardTypeConsequenceForSelection` (`352:119`) currently checks only `actionable[0]`. `grk` & `gem`: keep existing writer/preview. | **When `actionable.length > 1`, aggregate live-link counts across all actionable targets (e.g., `N live links relocate` or `no live links · ledger unchanged`), keeping exact single-task wording when `actionable.length === 1`.** | Small (~15-line) accuracy fix in `352:118–150` so batch cards never report `"no live link"` when a second target in the batch actually relocates a live Today link (`bob-plugins/docs/task-card.md:111`). |
| **Q9. Cross-repo `bob-cli` change vs. `bob-plugins`-only?** | `cdx` & `grk`: `bob-plugins`-only. `gem`: `bob-plugins` + pure helper extraction & `vectors.json` test pin in `bob-cli` (zero JSON change). | **Extend `pomodoro_themes/vectors.json` in `bob-cli` and copy byte-identically to `bob-plugins` (zero CLI/JSON contract change).** | `bob-plugins` works immediately against the already-installed `bob` binary (no release-train wait), while `vectors.json` prevents future drift between Rust `capture_complete` and JS `api.themes`, following the established `pomodoro_themes` mirror discipline. |
| **Q10. SASE decision record?** | `grk` & `gem`: add a decision record for Obsidian Type-stage expansion. | **Record one focused decision (`task-card-type-expands-configured-types`) via `/sase_memory_write` during implementation.** | Existing `decisions:capture-expands-unique-type-prefixes` and `decisions:type-accelerators-claim-one-letter` scope themselves to Capture and Mac Capture; recording the Task Card Type surface documents the shared catalog rule, shadow-literal redirect, closed-vocabulary `New type` gate, and explicit `Enter` commit. |

---

## Detailed design of the recommended solution

### Shared catalog resolution and shortest-prefix rules

Given the decoded `api.themes.snapshot()` report (`configured_themes[]` joined by normalized key with `themes[].hidden` and `themes[].accelerator`):

1. **Activation gate:** Auto-expansion and per-row `accelerator` hints activate **only when `configured_themes` is a non-empty array**. Vaults without a configured `types:` block fall back cleanly to ranked filtering with `New type` enabled.
2. **Competitors & reservations:**
   - Every entry in `configured_themes` (including `hidden: true` entries, per `decisions:theme-hide-is-recent-only`) competes in prefix matching; hidden entries can never be the expansion target and receive no accelerator underline.
   - Non-claimed queries matching `clock_tags::is_reserved_prefix` (`o`, `of`, `off`, `on`, `offclock`, `off-clock`, `u`, ..., `untracked`) or exact `agent_tags::is_reserved_type_name` (`agent`, `agent_plan`, `agent_research`) never auto-expand or earn a derived prefix underline.
   - Defensive claim sanitization: accept `entry.accelerator` only when `entry.configured === true`, `entry.hidden !== true`, it is a single ASCII letter `[a-zA-Z]` present in `pomodoroThemeSelectorSlug(entry.name)`, not a reserved clock prefix, and not claimed by more than one active configured type (conflicted claims fail closed).
3. **`resolveConfiguredTypeExpansion(configured, rawQuery)`:**
   - Strip at most one leading `#`; reject empty strings or strings containing `+`, whitespace, `"`, `“`, `”`, or `\`. Lowercase ASCII letters.
   - **Step 1 — Claimed single letter:** If `query` is one ASCII letter matching an active non-hidden configured type's `accelerator`, return `{ key, name, kind: "claimed", accelerator: query }`.
   - **Step 2 — Claimed-letter block:** No other type can prefix-match a letter claimed in Step 1 (`decisions:type-accelerators-claim-one-letter`).
   - **Step 3 — Unique configured prefix:** Filter `configured` (including hidden entries) where `selectorSlug(entry.name).startsWith(slug)` or `normalizeKey(entry.key).startsWith(key)`. If **exactly one** entry matches, `entry.hidden !== true`, and `query` is neither a reserved clock prefix nor an exact reserved agent tag name, return `{ key: entry.key, name: entry.name, kind: "prefix", accelerator }`.
   - Otherwise return `null`.
4. **Per-row display shortcut (`configuredTypeAccelerator(target, configured)`):**
   - Return `target.accelerator` if present (`"c"` for `CHORE`, `"l"` for `CLEAN`); else return the shortest prefix of `selectorSlug(target.name)` (`1..=len`) for which `resolveConfiguredTypeExpansion` resolves to `target` (`"b"`, `"f"`, `"m"`, `"p"`, `"r"`, `"t"`, `"w"`).

[The shortcut-eligibility flowchart](#figure-shortcut-eligibility) maps the proposed decision branches, checking active letter claims first and then counting hidden types when deciding whether an unreserved prefix has one visible target.

<div id="figure-shortcut-eligibility">

```mermaid
---
title: "Which shortcuts would the proposed picker expand?"
accTitle: "Proposed shortcut rules for a configured catalog"
accDescr: "A valid claimed letter wins first. Other queries need an unreserved prefix with exactly one match, which must be visible. Any failed prefix check leaves the text as a filter."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 18
    wrappingWidth: 240
---
flowchart TD
  CLAIM{{"`**Active letter claim?**`"}}
  RESERVED{{"`**Clock prefix or**<br/>**exact agent tag?**`"}}
  SOLE{{"`**One prefix match?**<br/>Count hidden types too`"}}
  VISIBLE{{"`**Is that match visible?**`"}}
  LETTER["`**Preview claimed type**<br/>c selects CHORE`"]
  PREFIX["`**Preview unique match**<br/>cl selects CLEAN`"]
  FILTER["`**Keep filtering**<br/>Any failed prefix check`"]
  CLAIM -.->|Yes| LETTER
  CLAIM -.->|No| RESERVED
  RESERVED -.->|No| SOLE
  RESERVED -.->|Yes| FILTER
  SOLE -.->|One| VISIBLE
  SOLE -.->|None or several| FILTER
  VISIBLE -.->|Yes| PREFIX
  VISIBLE -.->|No| FILTER
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class FILTER focus
  class CLAIM,RESERVED,SOLE,VISIBLE decision
  class LETTER,PREFIX outcome
  class CLAIM,RESERVED,SOLE,VISIBLE,LETTER,PREFIX,FILTER proposed
```

_The picker accepts a claimed letter or an unreserved prefix whose sole match in the configured catalog is visible._

</div>

### Unified shadow-literal keystroke state machine

**Reader question:** How does the Type stage resolve each keystroke?

```mermaid
---
title: "How does the Type stage resolve each keystroke?"
accTitle: "Task Card Type stage keystroke resolution"
accDescr: "Each typed letter updates the shadow literal and checks Bob's claimed-letter and unique-prefix rules; Backspace peels without re-expanding, and Enter commits."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 210
---
flowchart TD
  FILTER["`**Filtering**<br/>Tiered identity rank`"]
  PROVE{{"`**Claimed or unique?**`"}}
  ARMED["`**Armed expansion**<br/>Input shows CLEAN`"]
  REPROVE{{"`**New literal unique?**`"}}
  SUPP["`**Suppressed filter**<br/>Shows literal, no loop`"]
  COMMIT["`**Guarded commit**<br/>Write type, move link`"]

  FILTER -->|"typed letter"| PROVE
  PROVE -->|"No or paste"| FILTER
  PROVE ==>|"Yes"| ARMED
  ARMED -->|"Enter"| COMMIT
  ARMED -->|"Backspace"| SUPP
  ARMED -->|"typed letter"| REPROVE
  REPROVE -->|"Yes (absorb or redirect)"| ARMED
  REPROVE -->|"No (ambiguous or miss)"| SUPP
  SUPP -->|"next letter"| PROVE

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class FILTER,ARMED,SUPP focus
  class PROVE,REPROVE decision
  class COMMIT outcome
```

*Caption: Every live typed letter updates the shadow literal and checks Bob's claimed-letter and unique-prefix rules, enabling full-word absorption, seamless `c` → `cl` → `CLEAN` redirects, and one-key Backspace peels while keeping Enter as the sole write trigger.*

The Type stage holds one small pure state object:
- `armed`: `null` or `{ targetKey, targetName, literal, peelLiteral }`
- `suppressedLiteral`: `null` or `string`

**Exact transition rules:**
1. **From `Filtering` or `Suppressed` on a live printable character `ch`** (caret collapsed at end of `inputEl`, no Ctrl/Meta/Alt, `!isComposing`, `!repeat`):
   - Let `nextLiteral = currentInput + ch`, and `cleanLiteral = nextLiteral.replace(/^#/, "")`.
   - Clear `suppressedLiteral` if `nextLiteral !== suppressedLiteral`.
   - If `cleanLiteral` resolves via `resolveConfiguredTypeExpansion` to `target`:
     - Enter `Armed` with `targetKey = target.key`, `targetName = target.name`, `literal = cleanLiteral`, `peelLiteral = cleanLiteral.slice(0, -1)` (so `"l"` and `"#l"` both get `peelLiteral = ""`, while `"do"` gets `peelLiteral = "d"`).
     - Set `inputEl.value = target.name` (caret at end), collapse `visibleItems` to the single matching row (`item.themeKey === target.key`), set `selectedIndex = 0`, and refresh subtitle + footer.
   - Otherwise let `inputEl.value = nextLiteral` filter normally.
2. **From `Armed` on a live printable character `ch`:**
   - Let `nextLiteral = armed.literal + ch`.
   - Re-run `resolveConfiguredTypeExpansion(configured, nextLiteral)`:
     - **Same target (`target.key === armed.targetKey`):** keep `inputEl.value = armed.targetName`, advance `armed.literal = nextLiteral`, and **preserve `armed.peelLiteral`** (so typing `b-u-i-l-d` stays `BUILD` and still peels back to `""` in one `Backspace`!).
     - **Different target (`target.key !== armed.targetKey`, e.g., `c` → `CHORE` followed by `l` → `nextLiteral = "cl"` → `CLEAN`):** redirect `inputEl.value = target.name`, set `armed = { targetKey: target.key, targetName: target.name, literal: nextLiteral, peelLiteral: armed.literal }` (so `c` then `l` then `⌫` peels to `"c"`!).
     - **No unique match (`null`, e.g., typo `l` then `x` → `"lx"`, or future prefix ambiguity `c` then `h` if `CHORE` and `CHAT` both exist):** disarm (`armed = null`), set `suppressedLiteral = nextLiteral`, set `inputEl.value = nextLiteral`, and run [ranked filtering](#single-pass-identity-ranker-when-not-armed) (`"lx"` shows `"No matching types"`; `"ch"` shows `[CHORE, CHAT]`).
3. **From `Armed` on `Backspace`:**
   - Intercept before `450-picker-keydown.js:293`'s empty-input return-to-card handler: restore `inputEl.value = armed.peelLiteral`, set `suppressedLiteral = armed.peelLiteral`, set `armed = null`, and re-render.
   - Thus `l` → `CLEAN` → `⌫` restores `""` (full 10-row list inside the Type stage), and a **second** `⌫` on `""` returns to the Task Card. `c` → `l` → `CLEAN` → `⌫` restores `"c"` with `[CHORE, CLEAN]` and does not re-expand to `CHORE`.
4. **Navigation, paste, async refresh, and commit:**
   - `Enter` (and `Ctrl+Enter` / `Cmd+Enter`) commits the selected row via existing `commitTaskCardThemeStageItem` / `applyTaskCardThemeChoice` (with generation & preimage guards).
   - `Ctrl+D` from any state clears to `Use default` as today.
   - `Escape` and `Ctrl+[` clear stage state and close without writing (`q` types into `inputEl`).
   - Paste (`input` event without live single-char `keydown`) or mid-string cursor edits disarm `armed` and filter literally.
   - Background `api.fetch()` revalidation while `armed` checks whether `armed.targetKey` still resolves and remains visible: if valid (including a `Recent` → `Today` badge promotion), keep `armed` intact; if invalidated on disk, disarm cleanly rather than silently shifting `Enter` to row 0.

### Single-pass identity ranker when not armed

Build stage rows from the full catalog (`taskCardThemeStageRecentRows(api, "", exclusions)` when configured) and rank non-empty queries strictly on type identity — never `"Today"`, `"Recent"`, or `"inherited from …"` prose:

| Tier | Match Condition | Example (`sase.md`) |
| --- | --- | --- |
| **Tier 0** | Claimed 1-letter `accelerator` match (`row.accelerator === q`) | Pasted `l` → `CLEAN` first; peeled `c` → `CHORE` first |
| **Tier 1** | Exact type `key` or `selectorSlug(name)` match | `plan` → `PLAN` |
| **Tier 2** | Type `key` or `selectorSlug(name)` prefix match | Peeled `c` → `CLEAN` second (right under `CHORE`) |
| **Tier 3** | `Use default` — **only** when `"default"` or `"use default"` starts with `q` | `d` or `def` surfaces `Use default`; `l`, `b`, `f`, `m`, `r`, `t` never do |
| **Tier 4** | Type `key` or `selectorSlug(name)` substring match | `ea` → `READ`, `CLEAN` |
| **Tier 5** | `New type` — emitted **only** when `navigationPomodoroMintableName(api, name)` allows it | Open-vocabulary `"Brand New"` |

Empty query (`""`) preserves today's exact layout: `Use default` (selected at row 0) → `inherited-unknown` → `Today` → `Recent`.

### Visual and interaction craft

```text
  Resting (t)                                  Armed after pressing l (t → l)
  ───────────────────────────────────────────  ───────────────────────────────────────────
  🎨 Type                                Back  🎨 Type                                Back
  Use default · BUILD from dev · no live link  Use default · BUILD from dev · no live link

  ┌─────────────────────────────────────────┐  ┌═════════════════════════════════════════┐
  │ ⌕  Type a type or shortcut              │  │ ⌕  CLEAN│                       l → ⌫   │
  └─────────────────────────────────────────┘  └═════════════════════════════════════════┘
                                                  (subtle warm orange border + 10% wash)
  ▌  Use default                         ↵
     BUILD from area note dev                  ▌  ● CL̲EAN                        Recent  ↵
     ● P̲LAN                           Today
     ● B̲UILD                  Today Default
     ● R̲EAD                           Today
     ...
     ● C̲HORE                         Recent
     ● CL̲EAN                         Recent
     ● T̲EST                          Recent

  ↵ Apply   ^D Use default   esc Close         ↵ Apply CLEAN  ⌫ Undo  ^D Default  esc Close
```

1. **In-pill accelerator underlines (`B̲UILD`, `C̲HORE`, `CL̲EAN`):**
   - Port `completionAcceleratorRange` (`bob-mac-capture/Sources/CaptureCore/CompletionRowContent.swift:1818–1835`) into `bob-plugins`: underline leading prefix characters (`0..<acc.length`) or, for a non-prefix 1-letter claim, its first case-insensitive occurrence (`L` in `CLEAN`) via `<span class="bob-cnp-acc">` inside `.bob-task-card-theme-option-name`.
   - Use `text-decoration: underline; text-underline-offset: 2px; text-decoration-thickness: 1.5px; text-decoration-color: color-mix(in srgb, currentColor 72%, transparent);`, composing character-by-character with `.bob-cnp-hl` query highlights so both Light and Dark themes stay crisp across all 8 `--bob-hue-*` slots and muted grey.
2. **Hue-tinted armed search bar & quiet peel badge:**
   - While armed, `.bob-cnp-search` gains `.is-type-expanded` and `data-type-hue="<hue|none>"`, tinting its border (`48%` mix) and background (`10%` light / `16%` dark mix) with the expanded type's existing `--bob-hue-<hue>` token (`styles.css:2871–2878`), paired with a non-editable trailing `l → ⌫` (or `cl → ⌫`) badge (`aria-hidden="true"`).
   - A restrained `160 ms` border confirmation pulse fires on expansion/redirect and disables under `@media (prefers-reduced-motion: reduce)`.
3. **Top-anchored modal stability (zero vertical jump):**
   - Add a stage class on `.bob-task-card-modal` while Type is open so collapsing from 10 rows to 1 confirmed row shrinks upward from the bottom edge rather than vertically re-centering the search box mid-gesture.
4. **Dynamic footer, subtitle, and accessibility:**
   - Armed footer updates to `↵ Apply CLEAN` · `⌫ Undo expansion` · `^D Use default` · `esc Close without writing`.
   - Subtitle updates immediately with `CLEAN`'s live Pomodoro link consequence.
   - Maintain W3C combobox/listbox semantics (`role="listbox"`, `aria-selected`, `aria-activedescendant` synced to the selected row ID, and shortcut announced in configured row `aria-label`).

---

## Cross-repository architecture and implementation blueprint

| Layer / Repo | Responsibility | Files to Change |
| --- | --- | --- |
| **`bob-cli`** *(catalog & parity authority — zero JSON schema break)* | Factor pure configured-type accelerator & prefix resolution helpers out of `capture_complete::auto_apply` so `capture_complete` and `pomodoro_themes` vector tests call one Rust implementation; extend `vectors.json` with a `type_expand` suite; record the SASE decision strand via `/sase_memory_write`. | `src/native/pomodoro_themes/` · `src/native/capture_complete/auto_apply.rs` · `tests/fixtures/pomodoro_themes/vectors.json` · `sase/memory/decisions/task-card-type-expands-configured-types.md` |
| **`bob-plugins` · `bob-ledger-tools`** *(decoded cache & 0 ms JS mirror)* | Preserve sanitized `accelerator` in `pomodoroThemesDecodeReport`; persist last-good `bob themes list -a -f json` snapshot in plugin data (like `279c-plugin-task-tags-api.js`); implement `pomodoroThemeResolveExpansion`, `pomodoroThemeRowAccelerator`, and `pomodoroThemeAcceleratorRange` pinned to `vectors.json`; expose additive `typeAccelerators()` and `resolveTypeExpansion(query)` on `api.themes` v1. | `plugins/bob-ledger-tools/src/279-plugin-pomodoro-theme-mirrors.js` · `279-plugin-pomodoro-themes.js` · `279-plugin-task-theme-api.js` · `scripts/fixtures/pomodoro_themes/vectors.json` · `scripts/test-ledger-tools-pomodoro-themes.cjs` |
| **`bob-plugins` · `bob-navigation-hotkeys`** *(Type stage state machine & UI)* | Add new fragment `315a-task-card-theme-expansion.js` in `src/fragments.json` (`352` is already 974 / 1,000 lines per `bob-plugins/AGENTS.md`!); replace double prose filtering with `rankTaskCardThemeItems`; gate `New type` on `navigationPomodoroMintableName`; wire shadow-literal expansion, peel, batch consequence aggregation, underlines, hue-tinted search bar, top-anchored modal class, and docs; rebuild and deploy with `bob plugins sync`. | `plugins/bob-navigation-hotkeys/src/fragments.json` · `315a-task-card-theme-expansion.js` (new) · `315-task-card-theme-stage.js` · `352-picker-task-card-theme-stage.js` · `plugins/bob-navigation-hotkeys/styles.css` · `docs/task-card.md` · `scripts/test-navigation-task-card-theme-edit.cjs` · `scripts/test-navigation-task-card-view.cjs` |

### Required verification gates for implementation

1. **Cross-repo parity (`bob-cli` + `bob-plugins`):** `cargo test` and `test-ledger-tools-pomodoro-themes.cjs` both pass against byte-identical `vectors.json` (`type_expand` covering all 9 live types, claimed letters `c`/`l`, hidden configured competitors, duplicate/invalid claims, reserved `clock_tags` prefixes `o`/`of`/`off`/`on`/`u`, exact `agent_tags` names, `#` tolerance, and empty/unconfigured catalogs).
2. **State-machine & modal tests (`bob-plugins`):** `npm run build`, `npm test`, and `npm run docs:check` verify:
   - All 9 single-letter shortcuts (`b`, `c`, `l`, `f`, `m`, `p`, `r`, `t`, `w`) across `Today`/`Recent` permutations (including `CLEAN` in `Today` + `CHORE` in `Recent`: `c` still expands `CHORE`, `l` expands `CLEAN`).
   - Full-word absorption (`b-u-i-l-d ↵`), seamless redirect (`c-l ↵` → `CLEAN`, `c-l-e-a-n ↵` → `CLEAN`), future-ambiguity drop (`CHORE` + `CHAT` on `c-h` → 2-row menu), typo un-expansion (`l-x` → `"lx"`, 0 rows, `Enter` writes nothing), `#l ↵` tolerance, 1-key `Backspace` peel (`l ⌫` → `""`, `l ⌫ ⌫` → Task Card, `c l ⌫` → `"c"` without re-expanding), paste literal ranking, IME composition guard, async fetch revalidation, `Ctrl+D`, `Esc`/`Ctrl+[`, `q` typing in input, open-vocabulary `"Brand New"` preservation, closed-vocabulary `New type` suppression, and batch live-link consequence summary.
   - Zero vault/editor writes prior to `Enter` or `Ctrl+D`, and single latched commit on rapid `Enter Enter`.
3. **Vault deployment:** Run `bob plugins sync` (following `bob-plugins/AGENTS.md` overwrite-protection rules) so `~/bob/` receives the updated `bob-ledger-tools` and `bob-navigation-hotkeys` builds.

[The local-lookup and parity diagram](#figure-local-lookup-and-parity) separates the proposed cached-catalog runtime path from the parallel Rust and JavaScript test paths checking shortcut rules against identical `vectors.json` cases.

<div id="figure-local-lookup-and-parity">

```mermaid
---
title: "How would local shortcuts stay in sync with Bob?"
accTitle: "Proposed catalog and shared test data paths"
accDescr: "Obsidian resolves keystrokes from a cached catalog. Bob's Rust and JavaScript tests use byte-identical expansion cases to check the same rules."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 12
    wrappingWidth: 210
---
flowchart TB
  subgraph CHECKS["Proposed tests"]
    direction TB
    VECTORS["`**bob-cli**<br/>Cases in vectors.json`"]
    RUST["`**Rust tests**<br/>Capture rules`"]
    PLUGIN["`**JavaScript tests**<br/>Local resolver`"]
    VECTORS -.->|Original file| RUST
    VECTORS -.->|Identical copy| PLUGIN
  end
  subgraph LIVE["Proposed runtime"]
    direction TB
    REPORT["`**bob-cli**<br/>Catalog and claims`"]
    CACHE["`**bob-ledger-tools**<br/>Last good catalog`"]
    JS["`**Local resolver**<br/>JavaScript lookup`"]
    STAGE["`**Task Card**<br/>Type preview`"]
    REPORT -.->|Decode and save| CACHE
    CACHE -.->|On typed input| JS
    JS -.->|Resolved type| STAGE
  end
  style CHECKS fill:none,stroke:#2E7D4F
  style LIVE fill:none,stroke:#3B78C2
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class CACHE,JS,STAGE focus
  class REPORT,VECTORS muted
  class RUST,PLUGIN outcome
  class CACHE,JS,STAGE,VECTORS,RUST,PLUGIN proposed
```

_Obsidian would resolve keystrokes locally, with identical test cases checking that JavaScript and Rust agree._

</div>

---

## Report metadata and governing decisions

- **Report:** Consolidated decision & design report · 18 December 2026
- **Target task:** `~/bob/bob.md#^automatic-task-type-expansion` · **Screencast:** `~/bob/vid/20261218_095201.mp4` (11.63 s, embedded WebVTT keystrokes)
- **Predecessor reports:** `obsidian_task_type_expansion__cdx.md`, `obsidian_task_type_expansion__grk.md`, `obsidian_task_type_expansion__gem.md`
- **Governing decisions:** `decisions:type-accelerators-claim-one-letter`, `decisions:capture-expands-unique-type-prefixes`, `decisions:capture-type-expansion-types-the-lead`, `decisions:theme-hide-is-recent-only`, `decisions:pomodoro-names-are-configured-types`, `decisions:open-pomodoro-names-follow-task-links`, `decisions:q-and-ctrl-bracket-mirror-esc`, `decisions:task-card-tags-toggle-catalog`
- **Mermaid renderer:** `@mermaid-js/mermaid-cli@12.0.0` (PDF-mirroring strict neutral config; Figure 1 measured at `792.5×910 px`, fit `82.4%`, PNG visually inspected)
