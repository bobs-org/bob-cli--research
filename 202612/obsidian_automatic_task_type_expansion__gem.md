# Automatic Task Type Expansion in the Obsidian Type Selector

**Target task:** `^automatic-task-type-expansion` in `~/bob/bob.md`
**Screencast analyzed:** `~/bob/vid/20261218_095201.mp4` (11.63 s, 2560×1546, embedded WebVTT keystrokes)
**Governing decisions:** `decisions:capture-expands-unique-type-prefixes`, `decisions:type-accelerators-claim-one-letter`, `decisions:theme-hide-is-recent-only`, `decisions:pomodoro-names-are-configured-types`, `decisions:q-and-ctrl-bracket-mirror-esc`, `decisions:open-pomodoro-names-follow-task-links`
**Mermaid renderer:** `@mermaid-js/mermaid-cli@12.0.0` (both figures rendered and visually inspected under PDF-mirroring config; fit scales 80.1% and 79.8%)

---

## Executive Summary

**Verdict: Yes — this is a genuinely high-value feature, and investigating it uncovered five compounding defects in today's Obsidian Task Card Type stage.** In your current 9-type vocabulary (`BUILD`, `CHORE`, `CLEAN`, `FIX`, `MEET`, `PLAN`, `READ`, `TEST`, `WRITE` with `capture.type_accelerators: { CHORE: c, CLEAN: l }`), every single type is a one-key expansion in Mac Capture, yet **6 out of 9 single-letter queries in Obsidian's Type selector fail to even select the intended type** because `Use default`'s prose detail (`"use default BUILD from dev"`) and `"Today"`/`"Recent"` badges match via subsequence search.

At the same time, taking the task's literal sentence (*"`l` should expand to `#CLEAN`. The user should still need to press Enter after that"*) at face value introduces subtle traps — notably the `#` sigil mismatch, Backspace peel loops, overtype collisions (`fix` → `FIXix`), and the `cl` claimed-letter trap (`c` → `CHORE`, then `l` → `CHOREl`).

**Recommended solution:** Ship **Armed Canonical Expansion with Shadow-Literal Overtype, Seamless Redirect, and One-Key Peel** for Obsidian's **Task Card Type stage** (`Space` → `t`), powered by a zero-latency pure JS mirror in `bob-ledger-tools` (`api.themes`) over the already-cached `bob types list -a -f json` report, pinned byte-for-byte to `bob-cli` via `pomodoro_themes/vectors.json`:

1. **Zero `bob-cli` JSON break — works on day 1 with your installed `bob`.** `bob types list -a -f json` *already* emits `configured_themes[]`, `themes[].hidden`, and active `themes[].accelerator` (`"c"` on `CHORE`, `"l"` on `CLEAN`). `bob-ledger-tools` currently drops `accelerator` when decoding the report. Preserving it and mirroring `bob-cli`'s exact configured-type uniqueness rule gives Obsidian 0 ms keystroke resolution with 100% Capture parity.
2. **Expand to canonical `CLEAN` (not `#CLEAN`), and require `Enter` to commit.** Keeping explicit `Enter` preserves the live Pomodoro relocation preview (`link moves BUILD → CLEAN`), protects multi-task batches, and prevents habitual `Enter` presses from leaking into the Markdown editor behind a closed modal.
3. **Eliminate every typing trap via a shadow literal buffer.** Typing `l` expands to `CLEAN`; typing `fix` or `build` absorbs remaining letters cleanly; typing `c` → `CHORE` followed by `l` **seamlessly redirects to `CLEAN`** (so both `l ↵` and `cl ↵` work); one `Backspace` peels the expansion back to the pre-trigger prefix with re-expansion suppressed.
4. **Make it unmistakably beautiful.** Underline every configured type's accelerator letter directly inside its hue-tinted pill (`B̲UILD`, `C̲HORE`, `C L̲EAN` — matching Mac Capture), softly tint the search bar with the expanded type's own Bob hue (`--bob-hue-<hue>`), show a quiet trailing undo cue, and adapt the footer dynamically (`↵ Apply CLEAN` · `⌫ Undo expansion`).

---

## 1. Ground Truth: What Happened in the Screencast & Why Today's Selector Fails

### 1.1 Frame-by-Frame Evidence (`~/bob/vid/20261218_095201.mp4`)

Extracting the embedded `mov_text` Keystrokes subtitle stream and inspecting the corresponding frames shows the exact failure on `sase.md` (where tasks inherit `BUILD` from area note `dev`):

| Time | Key | What Obsidian showed | Why it frustrated muscle memory |
|---|---|---|---|
| `00:01.0` | *(open)* | Task Card on `Rename @xxl to @xxlarge?!` (`[t] Type — [BUILD] from ● dev`) | — |
| `00:02.4` | `t` | Task Card Type stage opens: `Use default` (`BUILD from dev`) selected at row 0, followed by 6 `Today` rows (`PLAN`, `BUILD`, `READ`, `WRITE`, `FIX`, `MEET`) and 3 `Recent` rows (`CHORE`, `CLEAN`, `TEST`). | No accelerator cues on any pill. |
| `00:04.4` | `l` | Input reads `l`. Visible rows: **`Use default` (selected!)**, `PLAN`, `BUILD`, `CLEAN` (4th!), `L — New type` (5th!). | Muscle memory from Mac Capture (`CLEAN: l`) fired, but `Use defau**l**t` stayed selected and `CLEAN` landed 4th. |
| `00:05.2` | `⌫` | Input clears back to full list. | Forced manual recovery. |
| `00:06.2` | `c` | Input reads `c`. Visible rows: `CHORE` (selected), `CLEAN` (2nd), `C — New type` (3rd). | `c` picked `CHORE`, not `CLEAN`. |
| `00:07.3` | `⌫` | Input clears again. | — |
| `00:08.4` | `cl` | Input reads `cl`. Visible rows: `CLEAN` (selected), `CL — New type` (2nd). | Required 2 keys + 2 backspaces to reach `CLEAN`. |
| `00:09.7` | `↩︎` | Modal closes; task updates to `#CLEAN` (`Type CLEAN` notice). | — |

### 1.2 Audit on Your Live 9-Type Catalog

Inspecting `~/.config/bob/config.yml` (`types:` lines 377–386, `capture.type_accelerators:` lines 262–264) and live `bob types list -a -f json` reveals that **every single one of your 9 configured types has a unique one-letter accelerator in Capture**, yet **6 of those 9 letters currently fail to put the target at row 0** in Obsidian's Type stage on `sase.md`:

| Configured type | Color | Capture accelerator | Source of accelerator | Today in Obsidian (`sase.md`, default `BUILD from dev`) | Target rank today |
|---|---|---|---|---|---|
| `BUILD` | `yellow` | `b` | Unique prefix | `Use default **B**UILD from dev` stays row 0 | 2nd (broken) |
| `CHORE` | `magenta` | `c` | `type_accelerators` | `**C**HORE` row 0 (`CLEAN`, `C` below) | 1st (by luck) |
| `CLEAN` | `orange` | `l` | `type_accelerators` | `Use defau**l**t` row 0; `PLAN`, `BUILD` ahead | **4th (broken)** |
| `FIX` | `red` | `f` | Unique prefix | `Use de**f**ault` stays row 0 | 2nd (broken) |
| `MEET` | `blue` | `m` | Unique prefix | `Use default BUILD fro**m** dev` stays row 0 | 2nd (broken) |
| `PLAN` | `auto` (exempt) | `p` | Unique prefix | `**P**LAN` row 0 | 1st (by luck) |
| `READ` | `green` | `r` | Unique prefix | `Use default BUILD f**r**om dev` row 0; all `**R**ecent` rows match | 2nd (broken) |
| `TEST` | `aqua` | `t` | Unique prefix | `Use defaul**t**` row 0; all 6 `**T**oday` rows match | **8th (broken!)** |
| `WRITE` | `violet` | `w` | Unique prefix | `**W**RITE` row 0 | 1st (by luck) |

### 1.3 Five Root Causes in the Current Codebase

1. **Subsequence matching over detail prose (`bob-plugins`).**
   `315-task-card-theme-stage.js:313` sets `searchText` to:
   - `use default ${row.detail}` for `Use default` (including `"from"` and the inherited type/note name)
   - `${row.title} ${row.detail} ${row.key}` for type rows (including `"Today"` and `"Recent"`)
   And `352-picker-task-card-theme-stage.js:222` filters with `fuzzyMatchesText(item.searchText, normalizedQuery)` (a character-by-character subsequence matcher in `210-rename-and-line-context.js:133–150`). That is why `t` matches `"Today"` on 6 unrelated rows and `"default"` on row 0, burying `TEST` at position 8.
2. **Zero result ranking (`bob-plugins`).**
   `taskCardThemeStageItemsForQuery` only calls `.filter(...)`; it never ranks claimed accelerator → exact → prefix → substring, leaving static insertion order (`Use default` → `Today` → `Recent` → `New`).
3. **`accelerator` is silently dropped during JSON decode (`bob-plugins`).**
   `bob types list -a -f json` (`src/native/pomodoro_themes/cli.rs:312–320`) *already* emits `"accelerator": "l"` on `CLEAN` and `"accelerator": "c"` on `CHORE` (skipping hidden types, duplicates, and reserved clock-tag prefixes). However, `pomodoroThemesDecodeReport` (`bob-ledger-tools/src/279-plugin-pomodoro-theme-mirrors.js:599–622`) whitelists fields and strips `entry.accelerator` (and `entry.lead`) before caching the report.
4. **No derived shortest unique prefix or visual cue (`bob-plugins`).**
   `bob types list` only emits explicitly configured `capture.type_accelerators`, leaving derived single-letter prefixes (`b`, `f`, `m`, `p`, `r`, `t`, `w`) computed only inside `bob-cli/src/native/capture_complete/auto_apply.rs`. Meanwhile, `renderTaskCardThemeStageItem` (`352-picker-task-card-theme-stage.js:408–454`) paints plain pills with no accelerator underline.
5. **Unconfigured `New type` noise (`bob-plugins`).**
   Unlike `block-id-prompt/src/076-pomodoro-theme-picker.js:648–651` and `bob-navigation-hotkeys/src/165-pomodoro-theme-picker.js:349–352` (which both gate `New` rows on `api.isVocabularyName(name)`), `buildTaskCardThemeStageModel` (`315-task-card-theme-stage.js:486–499`) always appends a `New type` row (`L`, `C`, `CL`) even when a closed `types:` vocabulary is configured.

---

## 2. Critique of the Plan & Justified Requirement Adjustments

### 2.1 General Critique: Is This a Good Idea?

**Yes — with two important design caveats.**

What the original proposal gets **100% right**:
- **Cross-surface muscle memory matters.** You already use `l`, `c`, `b`, `f`, `m`, `p`, `r`, `t`, `w` in Mac Capture dozens of times a day. Having Obsidian's Type selector ignore `capture.type_accelerators` and unique prefixes creates constant cognitive friction (as `vid/20261218_095201.mp4` visibly demonstrates).
- **Requiring `Enter` after expansion is the right design.** Instant one-key commit (without `Enter`) would be a regression here for four reasons:
  1. The Type stage computes and displays a **live Pomodoro link-relocation consequence** in the header subtitle (`link moves BUILD → CLEAN`, `running BUILD becomes CLEAN`, `new CLEAN Pomodoro below BUILD`, or `no live link · ledger unchanged`). Skipping `Enter` makes that preview unreadable.
  2. Task Card Type works on **counted batches (`3t`) and Task Link batches** across multiple notes; a single stray letter should never immediately mutate multiple files and the daily ledger.
  3. If a future vocabulary addition creates an ambiguous prefix (e.g., adding `DOCS` alongside `DEV`), instant-commit pickers become inconsistent (1 key commits some types, 2+Enter commits others), whereas expand-then-Enter stays uniform.
  4. **Habitual `Enter` leak:** Users conditioned to `type + Enter` across every Obsidian filter modal would press `l` then `Enter`; if `l` had already closed the modal, `Enter` would fire inside the Markdown editor behind it and split the active task line!

Where the literal wording needs **careful refinement**:
- Treating `#CLEAN` literally in the filter box fights the selector's own grammar and UI.
- Implementing naive text substitution without an armed expansion state machine (`overtype`, `redirect`, `peel`, `suppression`) makes normal typing habits (`fix`, `cl`, `Backspace`) dramatically *worse* than today.
- Applying expansion without fixing the underlying filter/ranker leaves non-expanded queries (ambiguous prefixes, post-peel queries, unconfigured vaults) broken.

### 2.2 Explicit Requirement Adjustments

| # | Original / Implicit Requirement | Recommended Adjustment | Justification |
|---|---|---|---|
| **ADJ-1** | "`l` should expand to `#CLEAN`" | Expand the input text to canonical **`CLEAN`** (no `#`), while **tolerantly stripping an optional leading `#`** if typed (`#l` → `CLEAN`, `#clean` → `CLEAN`). | Every row in the Type stage renders `● CLEAN` (no `#`); `taskCardThemeCanonicalName` rejects `#`; `[type:: CLEAN]` stores `CLEAN` (Live Preview CSS adds the visual `#`). Putting literal `#CLEAN` into the input breaks editing and mismatches row pills, whereas stripping an optional typed `#` still honors Mac Capture reflex typing. |
| **ADJ-2** | Example shows configured accelerator `l` → `CLEAN` | Expand **both** claimed `capture.type_accelerators` letters **and** unique configured-type prefixes (`b`, `f`, `m`, `p`, `r`, `t`, `w`, plus multi-char unique prefixes like `do`/`de` if a prefix ever collides), matching `decisions:capture-expands-unique-type-prefixes` + `decisions:type-accelerators-claim-one-letter`. | Expanding only explicit `capture.type_accelerators` would make `l` and `c` work while `b`, `f`, `m`, `r`, `t` still broke on `Use default`! Full Capture parity means one mental model across both apps. |
| **ADJ-3** | Simple text swap on match | Add a **shadow literal buffer** while armed: absorb matching overtype characters (`f`→`FIX`, then `i`,`x` absorb) AND **seamlessly redirect** when the combined literal proves a different configured type (`c`→`CHORE`, then `l` makes literal `"cl"` → redirects to `CLEAN`!). On a literal miss (`c` then `x`), un-expand cleanly to `"cx"`. | Unlike Mac Capture's `#` (where title text follows the type), Obsidian's Type stage has *no* title after the type. Without overtype absorption, typing `fix` produces `FIXix` (0 matches). Without redirect, typing `cl` (your exact gesture at `00:08.4` in the video!) produces `CHOREl`. Shadow-literal redirect turns a known Mac Capture cost (`decisions:type-accelerators-claim-one-letter`) into a zero-friction win in Obsidian. |
| **ADJ-4** | Filter behavior unspecified | **Fix the filter & ranker:** match type rows on name/key/slug/accelerator only (never `"Today"`/`"Recent"`/`"inherited from"` prose), rank claimed accelerator → exact → prefix → substring, and match `Use default` on non-empty queries only by prefix of `"default"` / `"use default"`, ranked below claimed/exact/prefix type matches. | Guarantees sane behavior for ambiguous prefixes, post-peel suppressed queries, pasted text, and vaults without a configured `types:` block. `Use default` remains row 0 on empty query and one chord away via `Ctrl+D`. |
| **ADJ-5** | `New type` row unchanged | When a configured `types:` vocabulary is active (`api.isVocabularyName`), **omit the unconfigured `New type` row** (`L`, `C`, `CL`) from the Task Card Type stage (keeping it when `types:` is unset). | Eliminates visual noise seen in `vid/20261218_095201.mp4` (`L`, `C`, `CL — New type`), prevents accidental writes of `[type:: CL]` that `bob plan`/`capture`/`reconcile` refuse as `type_not_configured`, and matches `block-id-prompt` + `PomodoroBulletMovePickerModal`. *(Alternative: if you ever want an explicit escape hatch in Obsidian, render it disabled with `similarTo` hints like Mac Capture rather than selectable.)* |
| **ADJ-6** | Cache warm-up unspecified | Persist the last-good `bob themes list -a -f json` report in `bob-ledger-tools` plugin data (mirroring `279c-plugin-task-tags-api.js` for `bob tags`). | `bob-ledger-tools` currently debounces startup fetch by 3 s (`170-plugin-lifecycle.js:720`). Persisting the last-good report gives instant cold-start accelerators on desktop and last-synced accelerators on mobile. |
| **ADJ-7** | Scope: "Obsidian type selector" | **Scope v1 to the Task Card Type stage (`Space` → `t`)**, expose reusable helpers on `api.themes`, and defer Property Card `task_type` (Phase 2) and Pomodoro pickers (Phase 3, opt-in) with Themes Manager explicitly out of scope. | See Section 3.3 for the full 5-surface audit — Pomodoro pickers have Today-entry collisions and composite `+` / `=split` syntax that warrant separate rules, while Task Card Type is the exact daily bottleneck. |

---

## 3. Alternatives Analysis

### 3.1 Interaction Model Alternatives

| Dimension | Option A1: Naive Text Swap | Option A2: Instant 1-Key Commit (No Enter) | Option A3: Ranked Highlight Only (No Input Rewrite) | **Option A4 (Recommended): Armed Canonical Expansion + Shadow Literal** |
|---|---|---|---|---|
| **Keystrokes (`t` → `l` → `↵`)** | 2 keys inside stage | 1 key inside stage | 2 keys inside stage | **2 keys inside stage** |
| **Live-link relocation preview** | Visible | **Lost** (commits immediately) | Visible | **Visible** (row + subtitle update immediately) |
| **Typing `fix` or `build` by habit** | Breaks (`FIXix` → empty) | Wrong/premature commit + leaked `i`,`x` in editor! | Works naturally | **Works naturally** (overtype absorbs `ix`/`uild`) |
| **Typing `cl` / `clean` by habit** | Breaks (`CHOREl` → empty) | Commits `CHORE`, leaks `l` into editor! | Works naturally | **Works naturally** (`c`→`CHORE`→`cl`→`CLEAN` redirect!) |
| **Pressing `Backspace` after `l`** | Trap (`CLEA` re-expands or takes 5 Backspaces) | Already committed | Deletes `l` → `""` | **1 Backspace peels** to pre-trigger prefix (suppressed) |
| **Ambiguity signal (`d` with `DOCS`+`DEV`)** | Input stays `d` | Inconsistent (1-key vs 2+Enter) | **Weak** (still highlights row 0, looks identical to unique hit) | **Unmistakable** (input stays `d` on ambiguity; expands + tints only on proved unique/claimed match) |
| **Visual confirmation at input caret** | Text changes | Modal vanishes | Eyes must scan down to row 0 | **Immediate** (input shows `CLEAN`, hue border tints, list focuses `● CLEAN`, footer says `↵ Apply CLEAN`) |
| **Implementation complexity** | Low (buggy) | Low (unsafe) | Lowest (~60 lines) | Moderate (~140 lines pure state machine, 100% unit-testable) |

**Why A4 beats A3 (the strongest runner-up):**
A3 (fix the filter/ranker so `l` highlights `CLEAN` at row 0 without touching the input text) is genuinely tempting because it needs zero state machine and takes the exact same 2 keystrokes (`l` → `Enter`). However, A4 wins on **visual clarity and cross-surface honesty**:
1. With A3, pressing a single letter *always* highlights row 0 — whether that letter is a proved accelerator (`l` → `CLEAN`) or an ambiguous prefix (`d` matching `DOCS` and `DEV` where `DOCS` merely happened to sort first). With A4, expansion *itself* is the proof: if your input turns into a hue-tinted `CLEAN`, you know with 100% certainty before pressing `Enter` that Bob proved a unique target.
2. Your gaze is already on the input box while typing. Seeing `l` snap into `CLEAN` (with CLEAN's orange hue tint) matches your Mac Capture reflex directly.
3. Because the shadow-literal state machine is ~140 lines of pure, side-effect-free JavaScript (directly modeled on the sibling `318-task-card-tags-stage-model.js` already shipped in the same plugin!), it achieves A3's resilience on `fix`, `cl`, and `Backspace` without sacrificing A4's clarity.

### 3.2 Architecture Alternatives (Where Accelerators Live)

| Aspect | **Option B1 (Recommended): Cached `bob types list` + Pure JS Mirror + Shared `vectors.json`** | Option B2: Add Derived `effective_accelerator` Field to `bob types list` JSON | Option B3: Spawn `bob capture-complete` Per Keystroke |
|---|---|---|---|
| **Keystroke latency** | **0 ms (synchronous)** | 0 ms (still needs JS query matcher for multi-char queries) | 15–50 ms async per key + stale-response races |
| **Works on installed `bob` today?** | **Yes** (`themes[].accelerator` already ships!) | Needs `bob-cli` daily release train first | Yes, but needs draft synthesis (`#l`) |
| **Parity with `bob-cli` & Mac Capture** | **Pinned byte-for-byte** via `pomodoro_themes/vectors.json` (same pattern as hue/fold/rank/suggest/relocate) | Pinned via JSON + vectors | Direct Rust call |
| **Works offline / mobile / cold start** | **Yes** (with persisted `api.themes` cache) | Desktop only unless mirrored | Desktop only |
| **Architectural fit** | Matches `bob-ledger-tools` `api.themes` (`279-plugin-pomodoro-theme-mirrors.js`) and `bob-navigation-hotkeys` Task Card stages | Small additive JSON field (`bob types list` human format unchanged) | Violates Obsidian's sync modal architecture; `decisions:mac-capture-is-a-thin-client` governs Mac Capture, not `bob-plugins` |

**Recommendation:** Choose **B1** (with a clean `bob-cli` refactor extracting `configured_type_accelerator` / `resolve_configured_type_query` into `src/native/pomodoro_themes/` so `capture_complete::auto_apply` and the shared `vectors.json` test suite call the exact same Rust functions). Optionally, if you later want `bob types list -f json` to also report derived accelerators for external CLI scripts (mirroring `bob tags -f json`), adding an additive `effective_accelerator` field is completely compatible with B1.

### 3.3 Scope Across All Five Obsidian Type Surfaces

A full inventory of `bob-plugins` turned up five surfaces where users pick or browse types:

| Surface | Plugin / Files | Domain | Recommended Scope |
|---|---|---|---|
| **1. Task Card Type stage** (`Space` → `t`) | `bob-navigation-hotkeys` (`315`, `352`) | Single configured type + `Use default` (`Ctrl+D`) | **v1 (Primary target — exact screencast surface)** |
| **2. Area/Project Property Card `task_type` stage** (`=` → `task_type`) | `bob-ledger-tools` (`298ya`) | Single configured type + `Inherit` + `off` | **Phase 2 (easy win):** lives inside `bob-ledger-tools`, already next to `color`'s one-letter hue accelerators; only watch `off` (already safe because `o` is a reserved clock-tag prefix!). |
| **3. Link to Today Pomodoro picker** (`Ctrl+Shift+Enter`) | `block-id-prompt` (`076`, `085`) | Open Today entries (may be composite `BUILD + FIX`, may have duplicate names) + Recent + Create | **Phase 3 (separate design if desired):** requires Today-name blocker rules (like `auto_apply.rs:236–248`) and must not break composite `BUILD + FIX` typing or `Shift+Enter` create. |
| **4. Move/Merge/Rename Pomodoro pickers** (`Ctrl+Shift+M` on ledger) | `bob-navigation-hotkeys` (`160`, `165`, `200`) | Same as #3 + `=` / `=NAME` split syntax | **Phase 3 (with #3):** must stay disabled on `=` split prefixes and obey Today-name blockers. |
| **5. Pomodoro Themes Manager** | `bob-navigation-hotkeys` (`202`) | Admin search over 79 historical + hidden themes | **Out of scope:** expanding `c` → `CHORE` would actively interfere with searching hidden historical themes like `CLEANUP` or `CAPTURE`. |

---

## 4. Detailed Design of the Recommended Solution

### 4.1 Exact Matching & Accelerator Rules (Shared with `bob-cli`)

Given the active configured vocabulary from `api.themes.snapshot()` (`configured_themes` joined with `themes[].hidden` and `themes[].accelerator` — active claimed `capture.type_accelerators` letters):

1. **Precondition:** Expansion and accelerators are active **only when `configured_themes` is a non-empty list** (configured `types:` vocabulary). Without `types:`, no row carries an accelerator and typing stays pure ranked filtering.
2. **Hidden competitors (`decisions:theme-hide-is-recent-only`):** Hidden configured types still compete against prefixes (a hidden `BLOG` blocks `b` for `BUILD`), can never be the expansion target, and carry no accelerator.
3. **Reserved capture prefixes (for 100% Capture parity):** A non-claimed query matching `clock_tags::is_reserved_prefix` (`o`, `of`, `off`, `on`, `offclock`, `off-clock`, `u`, `un`, ..., `untracked`) or exact `agent_tags::is_reserved_type_name` (`agent`, `agent_plan`, `agent_research`) does not auto-expand or earn a derived accelerator, guaranteeing that every Obsidian shortcut matches Mac Capture `#` identically.
4. **Query resolution (`resolveConfiguredTypeExpansion(configured, rawQuery)`):**
   - Strip an optional single leading `#` (ADJ-1 tolerance: `#l` → `l`). Reject empty queries, queries containing `+`, whitespace, quotes (`"`, `“`, `”`), or `\`.
   - **Step 1 (Claimed accelerator):** If `query` is one ASCII letter (`[a-zA-Z]`) matching a non-hidden configured type's claimed `accelerator`, return `{ target, kind: "claimed", overtype }` (where `overtype` is the remainder of `selectorSlug(target.name)` if `target` starts with that letter — e.g. `"hore"` for `CHORE` on `c`, or `""` for `CLEAN` on `l`).
   - **Step 2 (Claimed-letter block):** If `query` is a single ASCII letter claimed by *any* non-hidden configured type (already handled in Step 1), no other type can prefix-match it.
   - **Step 3 (Unique configured prefix):** Collect all configured types (including hidden ones as competitors!) whose `selectorSlug(name)` or `normalizeKey(key)` starts with `query`. If **exactly one** matches, it is **not hidden**, and `query` is not a reserved clock prefix or exact reserved agent name, return `{ target, kind: "prefix", overtype }` where `overtype` is the remaining characters of `selectorSlug(target.name)` after the prefix.
   - Otherwise return `null` (ambiguous or no match — stay in Filtering mode).
5. **Per-row display accelerator (`configuredTypeAccelerator(target, configured)`):**
   - Hidden or unconfigured rows: `null`.
   - If `target.accelerator` (claimed letter) is present: return it (`"c"` for `CHORE`, `"l"` for `CLEAN`).
   - Otherwise walk increasing prefixes of `selectorSlug(target.name)` (`1..=len`) and return the shortest prefix for which `resolveConfiguredTypeExpansion` resolves to `target` (`"b"` for `BUILD`, `"f"` for `FIX`, `"m"` for `MEET`, `"p"` for `PLAN`, `"r"` for `READ`, `"t"` for `TEST`, `"w"` for `WRITE`; or `"do"`/`"de"` if `DOCS`+`DEV` coexist).

### 4.2 Keystroke State Machine

The Task Card Type stage holds one small immutable state object `typeExpansionState`:
- `armed`: `null` or `{ targetKey, targetName, triggerQuery, peelLiteral, literal, overtype }`
- `suppressedLiteral`: `null` or string (the exact literal string restored by a peel or literal miss that must not immediately re-expand)

```mermaid
---
title: "How does Type selector expansion handle keystrokes?"
accTitle: "Obsidian Type selector expansion state machine"
accDescr: "Transitions between Filtering, Armed expansion, Suppressed filter, and Commit on live typing, overtype, redirect, Backspace peel, and Enter."
config:
  flowchart:
    rankSpacing: 34
    nodeSpacing: 24
    wrappingWidth: 220
---
flowchart TD
  FILTER["`**Filtering**<br/>Literal query ranks rows`"]
  EXPAND{{"`**Unique or claimed?**`"}}
  ARMED["`**Armed expansion**<br/>Input holds canonical name`"]
  KEY{{"`**Next key?**`"}}
  LITERAL{{"`**Combined literal?**`"}}
  SUPP["`**Suppressed filter**<br/>Peel prefix or miss`"]
  COMMIT["`**Commit type**<br/>Write field and relocate link`"]

  FILTER -->|"typed char"| EXPAND
  EXPAND -->|"No or pasted"| FILTER
  EXPAND ==>|"Yes"| ARMED
  ARMED --> KEY
  KEY -->|"Enter"| COMMIT
  KEY -->|"Backspace"| SUPP
  KEY -->|"overtype char"| ARMED
  KEY -->|"other char"| LITERAL
  LITERAL -->|"unique prefix<br/>(c then l → CLEAN)"| ARMED
  LITERAL -->|"no match"| SUPP
  SUPP -->|"next char"| EXPAND

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class FILTER,ARMED,SUPP focus
  class EXPAND,KEY,LITERAL decision
  class COMMIT outcome
```

*Caption: Typing a unique prefix or claimed accelerator enters an armed expanded state that absorbs overtype letters, redirects across claimed letters like `c`→`cl`→`CLEAN`, and peels cleanly on one Backspace while requiring Enter to commit.*

#### Concrete Keystroke Traces (Verified Against Edge Cases)

| Scenario | User keys | `input.value` | `armed.literal` / `peelLiteral` | Highlighted row | Outcome |
|---|---|---|---|---|---|
| **Claimed 1-key** | `l` → `↵` | `CLEAN` | `"l"` / `""` | `● CLEAN` | Commits `CLEAN` |
| **Unique prefix** | `t` → `↵` | `TEST` | `"t"` / `""` | `● TEST` | Commits `TEST` |
| **Full word habit** | `b` `u` `i` `l` `d` → `↵` | `BUILD` (stays `BUILD` as `uild` absorb) | `"build"` / `""` | `● BUILD` | Commits `BUILD` (clears override if inherited) |
| **Claimed-letter redirect** | `c` `l` → `↵` | `CHORE` → **`CLEAN`** | `"c"` → `"cl"` / `"c"` | `● CHORE` → **`● CLEAN`** | Seamless redirect; commits `CLEAN` |
| **Mac Capture habit** | `#` `l` → `↵` | `#` → `CLEAN` | `"#l"` / `"#"` (peels to `""` if stripped) | `● CLEAN` | Tolerant leading `#`; commits `CLEAN` |
| **1-key peel** | `l` → `⌫` | `CLEAN` → `""` | disarmed (`suppressed: ""`) | `Use default` (full list) | 1st `⌫` clears expansion; 2nd `⌫` returns to Task Card |
| **2-key peel (ambiguous `d`)** | `d` `o` → `⌫` | `d` → `DOCS` → `d` | disarmed (`suppressed: "d"`) | `DOCS` (above `DEV`) | Back in `d` disambiguation list; typing `e` expands `DEV` |
| **Peel after redirect** | `c` `l` → `⌫` | `CHORE` → `CLEAN` → `c` | disarmed (`suppressed: "c"`) | `CHORE` (above `CLEAN`) | Lets user pick `CHORE` or `CLEAN` without loop |
| **Typo / non-match** | `l` `x` | `CLEAN` → `lx` | disarmed (`suppressed: "lx"`) | *(empty)* | Never produces bogus `CLEANx` |
| **Paste (`Cmd+V`)** | paste `l` | `l` (no expansion) | `null` | `● CLEAN` (rank 0!) | Paste never mutates input; ranked filter still puts `CLEAN` first |
| **IME / Repeat / Mid-caret** | IME compose, key repeat, or editing mid-string | Native edit | disarmed | Filtered normally | Never fights IME or manual cursor edits |
| **Async catalog refresh** | `api.fetch()` finishes mid-typing | Unchanged | Unchanged | Underlines repaint | Background fetch never hijacks the input box |
| **Escape / `Ctrl+[` / `q`** | `Esc` or `Ctrl+[` | Discarded | Cleared | — | Closes without writing; `q` types normally in `<input>` (`decisions:q-and-ctrl-bracket-mirror-esc`) |
| **`Ctrl+D`** | `Ctrl+D` from any state | — | Cleared | — | Clears to `Use default` as today |

**Subtle detail on `peelLiteral`:** Notice `peelLiteral` is captured from the *expanding trigger query* (`triggerQuery.slice(0, -1)`), NOT from absorbed overtype letters. So `b` `u` `i` `l` `d` → `⌫` peels straight back to `""` in one Backspace instead of stranding you at `"buil"`! (And for tolerant `#l`, peeling strips `#l` back to `""` rather than leaving a dangling `#`.)

### 4.3 Ranking Rule (When Not Armed or Showing Multiple Rows)

Replace `fuzzyMatchesText` on `searchText` with a dedicated pure ranker `rankTaskCardThemeItems(items, rawQuery, api)`:

- Strip an optional leading `#` and normalize with `taskCardThemeNormalizeKey` / `pomodoroThemeSelectorSlug`.
- **Empty query (`""`):** preserve today's exact order (`Use default` → `inherited-unknown` → `Today` → `Recent`), with `selectedIndex = 0` (`Use default`).
- **Non-empty query:** score each row cleanly by identity only (never `"Today"`, `"Recent"`, or `"inherited from …"` prose):
  - **Tier 0:** Claimed `capture.type_accelerators` exact 1-letter match (`l` → `CLEAN`, `c` → `CHORE`)
  - **Tier 1:** Exact type name / key / slug match
  - **Tier 2:** Type name / key / slug prefix match (`cl` → `CLEAN`, `b` → `BUILD`)
  - **Tier 3:** `Use default` row — matches *only* if `"default"` or `"use default"` starts with the query (so `d`, `def`, `use` find `Use default`, while `l`, `f`, `t`, `r`, `m`, `b` never hijack it!)
  - **Tier 4:** Type name / key / slug substring match (`ea` → `CLEAN`, `READ`)
  - **Tier 5:** `New type` row (only emitted when no `types:` vocabulary is configured)
  - Ties within a tier preserve today's `Today` before `Recent`, then recency / config order.

### 4.4 Visual & Interaction Craft ("Intuitive, Reliable, and Beautiful")

Today's Task Card Type stage (`frame_04.png`) already has crisp hue-tinted rounded pills (`bob-task-card-theme-option-pill`), color swatches, `Today`/`Recent`/`Default` badges, and a dynamic consequence subtitle. Four restrained, cohesive refinements make expansion feel effortless and genuinely delightful:

1. **In-Pill Accelerator Underlines (Visual Parity with Mac Capture)**
   - Mirror `completionAcceleratorRange` (`bob-mac-capture/Sources/CaptureCore/CompletionRowContent.swift:1818–1835`): underline the accelerator substring inside `.bob-task-card-theme-option-name` using a dedicated `<span class="bob-cnp-acc">` span:
     - Prefix accelerators underline their leading characters (`B̲UILD`, `F̲IX`, `T̲EST`, `D̲O̲CS`).
     - Non-prefix claimed accelerators underline their first occurrence in the name (`C L̲EAN`).
   - Styling: `text-decoration-line: underline; text-underline-offset: 2px; text-decoration-thickness: 1.5px; text-decoration-color: color-mix(in srgb, currentColor 72%, transparent);` — legible on every hue pill in both Light and Dark Obsidian themes without fighting `.bob-cnp-hl` accent query highlights.
   - Compose highlight + underline character-by-character (exact JS equivalent of `emphasizedCompletionName` in `CaptureTaskTypeMenuView.swift:195–227`) so ambiguous queries like `d` on `DOCS`/`DEV` render `**D̲**O̲CS` and `**D̲**E̲V` cleanly!
   - Why underline-in-pill beats a left `<kbd>` column here: unlike the Tags stage (which has checkbox wells and multi-word descriptions), Type rows are compact single-word pills stacked beneath `Use default`. Underlining inside the pill preserves alignment, avoids empty spacer gaps on `Use default`, and matches Mac Capture 1-for-1.

2. **Hue-Tinted Armed Search Bar & Quiet Trailing Cue**
   - When `typeExpansionState.armed` is active for `CLEAN` (orange):
     - `.bob-cnp-search` receives `.is-type-expanded` and `data-type-hue="orange"` (reusing the existing `--bob-hue-<hue>` CSS custom properties from `styles.css:2871–2878`!).
     - The search box focus ring and subtle 10% background wash shift to the expanded type's own hue — so pressing `l` bathes the search bar in CLEAN's warm orange, `f` in FIX's crisp red, `b` in BUILD's yellow, `p` in PLAN's calm muted neutral.
     - On the right edge of `.bob-cnp-search` (non-editable, `aria-hidden="true"`), a quiet pill appears: `l →` paired with a faint `⌫` glyph (or for a redirect, `cl → ⌫`). It communicates *both* how you got here and that one `Backspace` undoes it — zero clutter when resting.
     - A brief, restrained `160ms` confirmation pulse (`@keyframes bob-type-expand-flash`) fires on expansion/redirect, disabled automatically under `@media (prefers-reduced-motion: reduce)`.

3. **Dynamic Footer Hints & Consequence Line**
   - Resting state: `↵ Apply` · `^D Use default` · `esc Close without writing`
   - Armed expanded state: **`↵ Apply CLEAN`** · **`⌫ Undo expansion`** · `^D Use default` · `esc Close without writing`
   - Placeholder text updates from `Type a type name or filter` to `Type a type or accelerator` (mirroring the sibling Tags stage's `Filter tags or type an accelerator`).
   - The existing header consequence line (`no live link · ledger unchanged` or `link moves BUILD → CLEAN`) updates immediately on expansion because `CLEAN` is now the selected row.

4. **Accessibility**
   - Each configured row's `aria-label` includes its shortcut when available (e.g., `"CLEAN, Recent, press l to expand"`).
   - Color is never the sole indicator: the input value itself (`CLEAN`), the trailing `l → ⌫` cue, the single highlighted row, and the `↵ Apply CLEAN` footer all convey the armed state independently of hue.

---

## 5. Cross-Repo Architecture & Implementation Plan

```mermaid
---
title: "Which layer owns accelerators and live expansion?"
accTitle: "Cross-repo ownership for Obsidian type expansion"
accDescr: "bob-cli owns config parsing, types JSON, and parity vectors; bob-ledger-tools decodes and caches the catalog with a pure JS mirror; bob-navigation-hotkeys runs the keystroke machine and renders pills."
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 16
    wrappingWidth: 280
---
flowchart TB
  subgraph BOB["bob-cli (source of truth)"]
    direction LR
    CFG["`**Config + catalog**<br/>types, type_accelerators`"]
    JSON["`**bob types list -a -f json**<br/>Active claimed letters`"]
    VEC["`**Shared vectors**<br/>vectors.json parity pin`"]
    CFG --> JSON
    CFG --> VEC
  end

  subgraph LEDGER["bob-ledger-tools (api.themes)"]
    direction LR
    DEC["`**Decoder + cache**<br/>Keeps accelerator field`"]
    MIR["`**Pure JS mirror**<br/>Shortest prefix + match`"]
    DEC --> MIR
  end

  subgraph NAV["bob-navigation-hotkeys (Task Card Type)"]
    direction LR
    ENG["`**Keystroke state machine**<br/>Expand, overtype, redirect, peel`"]
    UI["`**Type stage UI**<br/>Underlined pills, hue bar`"]
    ENG --> UI
  end

  JSON -->|"cached desktop fetch"| DEC
  VEC -.->|"byte-identical test pin"| MIR
  MIR -->|"0 ms sync lookup"| ENG

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class CFG,JSON,VEC muted
  class DEC,MIR focus
  class ENG,UI outcome
  style BOB fill:none,stroke:#6B7280
  style LEDGER fill:none,stroke:#3B78C2
  style NAV fill:none,stroke:#2E7D4F
```

*Caption: Bob owns config parsing, `bob types list` JSON, and the shared vector suite; Ledger Tools decodes and caches the catalog with a parity-tested JS mirror; Navigation Hotkeys runs zero-latency expansion and renders the visual affordances.*

### 5.1 File-by-File Plan

#### A. `bob-cli` (Parity & Shared Vectors — Zero JSON Breaking Change)
1. **Factor pure catalog-level expansion helpers** (`src/native/pomodoro_themes/` + `src/native/capture_complete/auto_apply.rs`):
   - Extract `ConfiguredType`, `accelerator_target`, `unique_type`, `claimed_by_other`, and task-type `shortest_prefix` / `overtype_suffix` so `capture_complete::auto_apply` and `pomodoro_themes` tests share one implementation (no behavioral change to Capture or `bob types list` JSON!).
2. **Add `type_expand` section to `tests/fixtures/pomodoro_themes/vectors.json`** and Rust vector tests in `src/native/pomodoro_themes/tests.rs`:
   - Covers: claimed letters (`c`→`CHORE`, `l`→`CLEAN`), unique 1-char and 2-char prefixes, ambiguous prefixes, hidden configured competitors, claimed letter blocking another type's prefix, reserved clock prefixes (`o`/`of`/`on`/`u`), exact reserved agent names (`agent`), leading/case normalization, `overtype` remainders, and unconfigured vocabulary (`null`).
3. **Decision record update** (during implementation via `/sase_memory_write`):
   - Either add a focused decision record (`obsidian-type-selector-expands-types`) or extend `decisions:capture-expands-unique-type-prefixes` / `decisions:type-accelerators-claim-one-letter` to note that Obsidian's Task Card Type stage shares Bob's configured-type expansion contract with shadow-literal redirect and explicit Enter commit.

#### B. `bob-plugins` — `bob-ledger-tools` (Catalog Decode, Persistence, & Pure Mirror)
1. **`plugins/bob-ledger-tools/src/279-plugin-pomodoro-theme-mirrors.js`:**
   - Preserve `accelerator` (single lowercase ASCII letter or `null`) in `pomodoroThemesDecodeReport` (`sanitizeTheme`, lines 599–622).
   - Add pure JS mirrors pinned to `vectors.json`:
     - `pomodoroThemeConfiguredEntries(report)` (joins `configured_themes` with `themes[].hidden` and `themes[].accelerator`)
     - `pomodoroThemeResolveExpansion(configured, query)` (claimed accelerator → unique prefix → `overtype`)
     - `pomodoroThemeRowAccelerator(target, configured)` (claimed letter else shortest unique prefix)
     - `pomodoroThemeAcceleratorRange(name, accelerator)` (character range for underline rendering)
2. **`plugins/bob-ledger-tools/src/279-plugin-pomodoro-themes.js` & `279-plugin-task-theme-api.js`:**
   - Persist last-good decoded `bob themes list -a -f json` snapshot in plugin data (mirroring `279c-plugin-task-tags-api.js`) so cold-start and mobile sessions start warm.
   - Expose additive read-only methods on `api.themes` v1 (keeps `version: 1`, fully backwards-compatible):
     - `typeAccelerators()` → `Map<key, string>` (or plain object `{ [key]: accelerator }`)
     - `resolveTypeExpansion(query)` → `{ key, name, kind, accelerator, overtype } | null`
3. **Byte-identical vector copy + Node parity tests:**
   - Copy `tests/fixtures/pomodoro_themes/vectors.json` into `bob-plugins/plugins/bob-ledger-tools/scripts/fixtures/pomodoro_themes/vectors.json` and add `type_expand` assertions to `scripts/test-ledger-tools-pomodoro-themes.cjs`.

#### C. `bob-plugins` — `bob-navigation-hotkeys` (Task Card Type Stage)
*(Note: `315-task-card-theme-stage.js` is 664 lines and `352-picker-task-card-theme-stage.js` is 974 lines — close to the 1000-line per-fragment cap in `bob-plugins/AGENTS.md`! Put the pure expansion state machine & ranker in a new fragment `315a-task-card-theme-expansion.js` listed in `src/fragments.json` so every fragment stays comfortably under 1000 lines.)*

1. **New pure fragment `plugins/bob-navigation-hotkeys/src/315a-task-card-theme-expansion.js`:**
   - Pure ranker (`rankTaskCardThemeItems`) fixing the `Use default` / `"Today"` / `"Recent"` prose-matching bug.
   - Pure state machine (`taskCardTypeApplyTypedChar`, `taskCardTypeApplyBackspace`, `taskCardTypeApplyRawInput`, `taskCardTypeResetExpansion`) implementing armed expansion, overtype absorption, shadow-literal redirect (`c`→`cl`→`CLEAN`), literal-miss un-expansion, and one-key Backspace peel with suppression.
   - Helper `appendHighlightedWithAccelerator(el, text, query, acceleratorRange)` combining `.bob-cnp-hl` and `.bob-cnp-acc`.
2. **`plugins/bob-navigation-hotkeys/src/315-task-card-theme-stage.js`:**
   - Attach per-row `accelerator` from `api.themes.typeAccelerators()` onto `Today` and `Recent` rows.
   - Gate the `New type` fallback row on `api.isVocabularyName(validated.name)` (ADJ-5) so closed vocabularies stop showing `L`, `C`, `CL — New type`.
3. **`plugins/bob-navigation-hotkeys/src/352-picker-task-card-theme-stage.js`:**
   - Wire single-char live `keydown` (ignoring IME, repeat, modifiers, non-collapsed / mid-string carets) and `Backspace` peel before `450-picker-keydown.js:293`'s empty-input return-to-card handler.
   - Keep `input` listener for paste / non-character edits: disarms expansion cleanly and runs the fixed ranked filter.
   - Render underlined pills via `appendHighlightedWithAccelerator`, update `.bob-cnp-search` `.is-type-expanded` + `data-type-hue` + trailing `l → ⌫` cue, and refresh dynamic footer hints (`↵ Apply CLEAN` · `⌫ Undo expansion`).
   - Clear all expansion state in `clearTaskCardThemeStage()`.
4. **`plugins/bob-navigation-hotkeys/styles.css`:**
   - Add `.bob-cnp-acc` underline rule, `.bob-cnp-search.is-type-expanded` hue border/tint rules across the 8 `--bob-hue-*` slots + muted, `.bob-cnp-expand-cue` trailing badge, and reduced-motion-safe 160 ms expansion pulse.
5. **Docs & build:**
   - Update `bob-plugins/docs/task-card.md` (`t` row in keymap table).
   - Run `npm run build`, `npm test`, `npm run docs:check`, and `bob plugins sync`.

### 5.2 Verification & Acceptance Matrix

- **Unit & Parity Tests:**
  - `cargo test` in `bob-cli` verifying `vectors.json`'s new `type_expand` section against the shared Rust resolver and confirming zero regression in `capture_complete` tests.
  - `npm test` in `bob-plugins`:
    - `test-ledger-tools-pomodoro-themes.cjs`: byte-identical `vectors.json` parity, `accelerator` preservation in `pomodoroThemesDecodeReport`, persisted cache warm-start.
    - `test-navigation-task-card-theme-edit.cjs` (plus new `test-navigation-task-card-theme-expansion.cjs`): full matrix of traces from Section 4.2 (`l ↵`, `t ↵`, `b-u-i-l-d ↵`, `c-l ↵`, `c-h-o-r-e ↵`, `#l ↵`, `l ⌫`, `l ⌫ ⌫`, `c l ⌫`, `d o ⌫`, `l x`, paste, IME, mid-caret edit, async fetch arrival, hidden competitor, unconfigured vault, `Ctrl+D`, `Esc`/`Ctrl+[`/`q`, and live-link relocation preview update on expansion).
- **Manual Acceptance on Your Live Vault (`~/bob`):**
  1. Open Task Card on a task in `sase.md` → press `t` → confirm every one of the 9 pills shows its exact Mac Capture underline (`P̲LAN`, `B̲UILD`, `R̲EAD`, `W̲RITE`, `F̲IX`, `M̲EET`, `C̲HORE`, `C L̲EAN`, `T̲EST`).
  2. Press `l` → confirm input becomes `CLEAN`, search bar tints warm orange with `l → ⌫`, only `● CLEAN` is selected, footer reads `↵ Apply CLEAN · ⌫ Undo expansion`, live-link consequence updates, and **nothing writes until `Enter`**.
  3. Press `⌫` → confirm input clears to `""` and the full 10-row list returns (staying inside Type stage); press `⌫` again → returns to Task Card.
  4. Press `t`, type `cl` → confirm `c` expands `CHORE` and `l` seamlessly redirects to `CLEAN`; press `Enter` → commits `CLEAN`.
  5. Repeat single-letter check for all 9 keys (`b`, `c`, `l`, `f`, `m`, `p`, `r`, `t`, `w`) and verify `Ctrl+D` still clears to `Use default`.

---

## 6. Recommended Solution Summary

Implement **Option A4 + Option B1** in a single cohesive two-repo change (deployable to Obsidian immediately via `bob plugins sync`, with `bob-cli` contributing the shared `vectors.json` parity pin and zero JSON contract break):

1. **Decode and mirror Bob's accelerators in `bob-ledger-tools` (`api.themes`)**, persisting the last-good `bob themes list -a -f json` snapshot and pinning the exact claimed-letter + unique-prefix algorithm to `bob-cli` via `vectors.json`.
2. **Replace `fuzzyMatchesText`-on-prose with identity-only tiered ranking** in the Task Card Type stage, and suppress unconfigured `New type` rows when a `types:` vocabulary is configured.
3. **Add the armed canonical expansion state machine (`315a-task-card-theme-expansion.js`)** with overtype absorption, seamless `c`→`cl`→`CLEAN` redirect, one-key Backspace peel with suppression, tolerant leading `#`, and explicit `Enter` commit.
4. **Polish the UI to match Mac Capture and Obsidian's Task Card craft:** in-pill accelerator underlines (`C L̲EAN`), hue-tinted armed search bar with quiet `l → ⌫` cue, reduced-motion-aware micro-pulse, and dynamic `↵ Apply CLEAN` footer hints.
5. **Follow up (optional Phase 2):** reuse the exact same `api.themes` expansion helper in the Area/Project Property Card's `task_type` stage (`298ya-plugin-property-editor-policy-stages.js`).
